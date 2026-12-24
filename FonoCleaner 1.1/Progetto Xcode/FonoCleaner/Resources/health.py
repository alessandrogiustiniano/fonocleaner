#!/usr/bin/env python3
"""
health.py - motore "Salute" di FonoCleaner.

Due funzioni:
  --mode doppioni : trova lo STESSO brano in più copie (anche formati/nomi diversi)
                    confrontando il CONTENUTO audio (impronta acustica via ffmpeg).
  --mode rotti    : trova file audio corrotti o troncati (ffmpeg non li decodifica).
  --mode mono     : trova il "falso stereo": file stereo con i due canali identici
                    (in realtà mono, pesano il doppio). Solo segnalazione.
  --mode f24      : (1.1) trova il "falso 24 bit": file a 24/32 bit il cui audio
                    ha la risoluzione di un 16 bit (16 bit con zeri in coda, oppure
                    16 bit a cui è stato applicato un guadagno). Vedi falso24().
  --mode f24-azione --lista FILE : riporta a 16 bit i file trovati (stesso formato,
                    tag e copertina conservati, sostituisce l'originale).
  --memoria FILE  : (1.1) memoria dei file già controllati. Un file che non è
                    cambiato (stesso peso e stessa data di modifica) non viene
                    riascoltato: si riusa il risultato salvato. Vale per file
                    sani (rotti), impronte (doppioni) e falso stereo (mono).
                    Con --ricontrolla ascolta tutto e aggiorna la memoria.
  --mode rotti-azione --lista FILE : quarantena/cancella/ripara i file rotti già trovati
                    (percorsi relativi, uno per riga) senza ricontrollarli.
                    Con --mode-azione ripara: riscrive il file saltando i pezzi
                    rovinati (lossless, stesso formato, tag e copertina conservati);
                    l'originale va in _ROTTI_quarantena.
                    Con --mode-azione sistema: ripara se si può, altrimenti
                    (file troncato, troppo audio perso) mette in quarantena.

USO:
  python3 health.py --mode doppioni --dir "CARTELLA" --ffmpeg PATH [--ffprobe PATH]
  python3 health.py --mode rotti    --dir "CARTELLA" --ffmpeg PATH [--ffprobe PATH]
                    [--mode-azione quarantena|cancella|nessuna]   (solo per 'rotti', default quarantena;
                    nessuna = solo controllo, non sposta niente)

PROTOCOLLO stdout (coerente con gli altri motori):
  TOTAL <n>
  PROGRESS <fatti> <totali> [gia] [wN]   wN = quota di lavoro già fatta (0–1), per il tempo rimanente
  PAIR <percorsoA> TAB <percorsoB> TAB <similarita%> (doppioni: una coppia trovata)
  BROKEN <percorso>                                  (rotti: file illeggibile)
  MOVED <percorso>                                   (rotti: spostato in quarantena)
  RIPARATO <secondi persi> <percorso>                (ripara: file riscritto, originale in quarantena)
  NONRIPARATO <motivo> | <percorso>                  (ripara: lasciato com'era)
  QUARANTENA <motivo> | <percorso>                   (sistema: non riparabile, spostato in quarantena)
  MONO <percorso>                                    (mono: canali identici)
  F24 <percorso>                                     (f24: falso 24 bit)
  A16 <MB prima> <MB dopo> <percorso>                (f24-azione: riportato a 16 bit)
  FAIL <motivo> | <percorso>                         (f24-azione: lasciato com'era)
  MEMO <n>                                           (file già controllati e non cambiati: non riascoltati)
  DONE <ok> <fail>
  ERR <messaggio>

Niente file di riepilogo: l'app mostra tutto a schermo. (principio: immediata, per DJ/audiofili)
"""
import argparse
import array
import errno
import math
import operator
import re
import os
import random
import struct
import subprocess
import sys
import shutil
from pathlib import Path

AUDIO_EXTS = (".wav", ".aif", ".aiff", ".flac", ".m4a", ".alac")
QUARANTINE_NAME = "_ROTTI_quarantena"
# cartelle di servizio di FonoCleaner da ignorare sempre durante la scansione
SKIP_DIRS = {"_ROTTI_quarantena", "_QUARANTENA_pulizia"}

# cartelle di sistema di Windows/macOS/Linux sui dischi esterni (cestino, chkdsk,
# indicizzazione): FonoCleaner non ci entra e non le rinomina mai
import re as _re
_SISTEMA = _re.compile(r"^(\$recycle\.bin|recycler|recycled|system volume information|"
                       r"found\.\d{3}|lost\+found|\$windows\.~bt|\$windows\.~ws|msocache)$", _re.I)


def di_sistema(nome):
    return bool(_SISTEMA.match(nome))
FP_BANDS = 32          # numero di finestre dell'impronta
FP_RATE = 8000         # frequenza di decodifica per l'impronta (bassa = veloce)


import threading
_EMIT_LOCK = threading.Lock()


def emit(s):
    with _EMIT_LOCK:                    # più file controllati insieme: righe intere
        sys.stdout.write(s + "\n")
        sys.stdout.flush()


LENTO_DOPO = 45.0      # secondi: oltre, scrivo nel registro quale file sto leggendo


def _limite(f):
    """Tetto di tempo per un file: dipende dal peso, non dalla durata scritta
    nell'intestazione (in un file rovinato può essere assurda). 5 MB/s è più
    lento di qualsiasi disco esterno; più 2 minuti di margine."""
    try:
        peso = f.stat().st_size
    except OSError:
        peso = 0
    return 120.0 + peso / 5e6


def _esegui(cmd, f, rel, timeout, **kw):
    """subprocess.run con tetto di tempo; se il file ci mette tanto lo segnala
    (riga LENTO) così si vede quale file sta leggendo."""
    avviso = threading.Timer(LENTO_DOPO, lambda: emit(f"LENTO {rel}"))
    avviso.daemon = True
    avviso.start()
    try:
        return subprocess.run(cmd, stdin=subprocess.DEVNULL, timeout=timeout, **kw)
    finally:
        avviso.cancel()


# ---------------- MEMORIA DEI FILE GIÀ CONTROLLATI (1.1) ----------------
import json
import time


class Memoria:
    """File JSON nella cartella dati dell'app: per ogni file (percorso assoluto)
    peso, data di modifica e i risultati già trovati. Se peso o data cambiano,
    i risultati di quel file non valgono più. Si salva ogni tanto (così
    un'interruzione non fa perdere il lavoro) e alla fine.
    copia = seconda copia in un'altra cartella, aggiornata alla fine: se un programma di
    pulizia cancella la memoria (o il file si rovina) si riparte da lì."""
    VERSIONE = 1

    def __init__(self, percorso, ricontrolla=False, copia=""):
        self.percorso = percorso
        self.copia = copia if percorso else ""
        self.usa = bool(percorso) and not ricontrolla     # leggere i risultati salvati?
        self.dati = {}
        self._salvato = time.monotonic()
        self._cambiata = False
        self._scritta = False
        for p in (percorso, self.copia):
            if not p:
                continue
            try:
                with open(p, encoding="utf-8") as fh:
                    j = json.load(fh)
                if j.get("v") == self.VERSIONE and isinstance(j.get("file"), dict):
                    self.dati = j["file"]
                    self._cambiata = p != percorso        # ripresa dalla copia: la riscrivo al suo posto
                    break
            except (OSError, ValueError, AttributeError):
                pass

    @staticmethod
    def _chiave(f):
        return os.path.abspath(str(f))

    @staticmethod
    def _firma(f):
        try:
            st = os.stat(f)
            return st.st_size, st.st_mtime_ns
        except OSError:
            return None

    def voce(self, f, nuova=False):
        """Voce del file, svuotata se il file è cambiato. None se illeggibile."""
        firma = self._firma(f)
        if firma is None:
            return None
        k = self._chiave(f)
        v = self.dati.get(k)
        if nuova or not v or (v.get("s"), v.get("t")) != firma:
            v = {"s": firma[0], "t": firma[1]}
            self.dati[k] = v
            self._cambiata = True
        return v

    def leggi(self, f, campo):
        """Risultato salvato per il file, se la memoria è attiva e il file non è cambiato."""
        if not self.usa:
            return None
        v = self.voce(f)
        return None if v is None else v.get(campo)

    def scrivi(self, f, campo, valore):
        if not self.percorso:
            return
        v = self.voce(f)
        if v is None:
            return
        if valore is None:
            if campo in v:
                del v[campo]
                self._cambiata = True
        elif v.get(campo) != valore:
            v[campo] = valore
            self._cambiata = True
        if time.monotonic() - self._salvato > 20:
            self.salva()

    def pota(self, base, visti):
        """Toglie i file spariti da questa cartella (spostati, cancellati, rinominati)."""
        radice = os.path.join(os.path.abspath(str(base)), "")
        visti = {self._chiave(f) for f in visti}
        for k in [k for k in self.dati if k.startswith(radice) and k not in visti]:
            del self.dati[k]
            self._cambiata = True

    def salva(self):
        self._salvato = time.monotonic()
        if not self.percorso or not self._cambiata:
            return
        try:
            os.makedirs(os.path.dirname(self.percorso) or ".", exist_ok=True)
            tmp = self.percorso + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump({"v": self.VERSIONE, "file": self.dati}, fh, separators=(",", ":"))
            os.replace(tmp, self.percorso)
            self._cambiata = False
            self._scritta = True
        except OSError:
            pass

    def chiudi(self):
        """Ultimo salvataggio, e aggiorno la copia di sicurezza."""
        self.salva()
        if not self.copia or not os.path.isfile(self.percorso):
            return
        if self._scritta or not os.path.isfile(self.copia):
            try:
                os.makedirs(os.path.dirname(self.copia) or ".", exist_ok=True)
                shutil.copyfile(self.percorso, self.copia + ".tmp")
                os.replace(self.copia + ".tmp", self.copia)
            except OSError:
                pass


def _memoria(args):
    return Memoria(getattr(args, "memoria", "") or "", getattr(args, "ricontrolla", False),
                   getattr(args, "memoria_copia", "") or "")


def audio_files(base: Path):
    out = []
    for root, dirs, files in os.walk(base):
        # non entro nelle cartelle di servizio, nelle -NORM e in quelle nascoste (cestino…).
        # (1.1) conta solo ciò che sta DENTRO la cartella scelta: prima, scegliendo
        # proprio una cartella -NORM, i controlli lenti non trovavano nessun file
        dirs[:] = [d for d in dirs if not di_sistema(d) and d not in SKIP_DIRS
                   and not d.endswith("-NORM") and not d.startswith(".")]
        for fn in files:
            if fn.startswith("._"):
                continue
            if Path(fn).suffix.lower() in AUDIO_EXTS:
                out.append(Path(root) / fn)
    return out


# ---------------- IMPRONTA ACUSTICA ----------------
_SEGNO = bytes(0 if i < 128 else 1 for i in range(256))


def _uni(x):
    return x.bit_count() if hasattr(x, "bit_count") else bin(x).count("1")   # bit_count: Python 3.10+


def _somma_quadrati(seg):
    try:
        return math.sumprod(seg, seg)          # Python 3.12+
    except AttributeError:
        return sum(map(operator.mul, seg, seg))


def fingerprint(ffmpeg: str, f: Path):
    """
    Decodifica il file a PCM mono 16-bit a FP_RATE Hz e costruisce un'impronta:
    l'energia media (RMS) su FP_BANDS finestre temporali uguali, normalizzata.
    Due copie dello stesso brano (anche WAV vs FLAC, 44.1 vs 48 kHz) danno
    impronte quasi identiche perché il contenuto sonoro è lo stesso.
    Ritorna (durata_stimata, lista_di_FP_BANDS_float) oppure None se illeggibile.
    """
    cmd = [ffmpeg, "-v", "error", "-i", str(f),
           "-map", "a:0", "-ac", "1", "-ar", str(FP_RATE),
           "-f", "s16le", "-"]
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    except Exception:
        return None
    data = p.stdout
    if p.returncode != 0 or len(data) < 2 * FP_RATE:   # meno di ~1s: scarto
        return None
    n = len(data) // 2
    samples = array.array("h", data[:n * 2])
    if sys.byteorder != "little":
        samples.byteswap()
    segni = data[1:n * 2:2].translate(_SEGNO)   # 1 byte per campione: 0 se >= 0, 1 se < 0
    dur = n / FP_RATE
    band = max(1, n // FP_BANDS)
    rms = []    # inviluppo di volume per finestra
    zcr = []    # zero-crossing rate per finestra (indice di frequenza media)
    for b in range(FP_BANDS):
        seg = samples[b * band:(b + 1) * band]
        if not seg:
            rms.append(0.0); zcr.append(0.0)
            continue
        # stessi conti di prima, fatti da Python in C (molto più veloce)
        s = _somma_quadrati(seg)
        sg = segni[b * band:(b + 1) * band]
        crossings = _uni(int.from_bytes(sg[:-1], "big") ^ int.from_bytes(sg[1:], "big")) if len(sg) > 1 else 0
        rms.append((s / len(seg)) ** 0.5)
        zcr.append(crossings / len(seg))   # 0..1, proporzionale alla frequenza
    # normalizzo l'inviluppo di volume (il volume diverso non deve contare)
    m = max(rms) or 1.0
    rms = [x / m for x in rms]
    # zcr è già una grandezza relativa (0..1): non la rinormalizzo, così
    # distingue brani con contenuto in frequenza diverso.
    return dur, (rms, zcr)


def similar(fpA, fpB):
    """Similarità 0..1 tra due impronte (1 = identiche).
    Combina inviluppo di volume (rms) e contenuto in frequenza (zcr):
    due brani vanno considerati uguali solo se COINCIDONO su entrambi."""
    rmsA, zcrA = fpA
    rmsB, zcrB = fpB
    d_rms = sum(abs(a - b) for a, b in zip(rmsA, rmsB)) / len(rmsA)
    d_zcr = sum(abs(a - b) for a, b in zip(zcrA, zcrB)) / len(zcrA)
    sim_rms = max(0.0, 1.0 - d_rms)
    sim_zcr = max(0.0, 1.0 - min(1.0, d_zcr * 4))   # zcr pesato: piccole diff contano
    # entrambi devono essere alti: uso il minimo (AND logico "morbido")
    return min(sim_rms, sim_zcr)


class Quota:
    """(1.1) Quanta parte del lavoro vero è già fatta, da 0 a 1. Serve al tempo rimanente:
    i file non costano tutti uguale (peso) e quelli già in memoria non costano niente."""
    def __init__(self, pesi):
        self.tot, self.fatto = max(1.0, float(sum(pesi))), 0.0

    def passo(self, peso=0):
        self.fatto += peso
        return "w%.6f" % min(1.0, self.fatto / self.tot)


def _peso(f):
    """Per chi legge tutto il file il tempo dipende da quanto è grande."""
    try:
        return max(1, os.path.getsize(f))
    except OSError:
        return 1


def run_doppioni(args):
    base = Path(args.dir)
    files = audio_files(base)
    total = len(files)
    emit(f"TOTAL {total}")
    mem = _memoria(args)
    mem.pota(base, files)
    gia = [mem.leggi(f, "fp") for f in files]
    memo = sum(1 for g in gia if g)
    if memo:
        emit(f"MEMO {memo}")

    # calcolo le impronte (quelle dei file non cambiati sono in memoria)
    # più file insieme (come File rotti); l'ordine finale resta quello della cartella
    from concurrent.futures import ThreadPoolExecutor, as_completed
    ris = [None] * total
    done = 0
    for i, g in enumerate(gia):
        if g:
            ris[i] = (g[0], (g[1], g[2]))
            done += 1
            emit(f"PROGRESS {done} {total} gia")
    pesi = {i: _peso(files[i]) for i, g in enumerate(gia) if not g}
    quota = Quota(pesi.values())
    emit(f"PROGRESS {done} {total} gia {quota.passo()}")
    with ThreadPoolExecutor(max_workers=_quanti_insieme(args)) as ex:
        lavori = {ex.submit(fingerprint, args.ffmpeg, files[i]): i for i, g in enumerate(gia) if not g}
        for fut in as_completed(lavori):
            i = lavori[fut]
            try:
                r = fut.result()
            except Exception:
                r = None
            if r is not None:
                d0, (a0, b0) = r
                mem.scrivi(files[i], "fp", [round(d0, 3), [round(x, 5) for x in a0], [round(x, 5) for x in b0]])
            ris[i] = r
            done += 1
            emit(f"PROGRESS {done} {total} {quota.passo(pesi[i])}")
    fps = [(f, r[0], r[1]) for f, r in zip(files, ris) if r is not None]   # (path, durata, fp)
    mem.chiudi()

    # confronto a coppie: stessa durata (±2s) e impronta simile (>= soglia).
    # I brani sono in ordine di durata, così ognuno si confronta solo con i vicini:
    # con decine di migliaia di file confrontare tutti con tutti prendeva minuti.
    SOGLIA = 0.92
    ordine = sorted(range(len(fps)), key=lambda i: fps[i][1])
    somme = [(sum(p[0]) / len(p[0]), sum(p[1]) / len(p[1])) for _, _, p in fps]
    trovate = []
    for a, i in enumerate(ordine):
        _, di, pi = fps[i]
        ri, zi = somme[i]
        for b in range(a + 1, len(ordine)):
            j = ordine[b]
            _, dj, pj = fps[j]
            if dj - di > 2.0:               # da qui in poi sono tutti più lunghi
                break
            # se già le medie sono troppo diverse la somiglianza non può arrivare alla soglia
            if abs(ri - somme[j][0]) > 0.0801 or abs(zi - somme[j][1]) > 0.02001:
                continue
            s = similar(pi, pj)
            if s >= SOGLIA:
                trovate.append((min(i, j), max(i, j), s))
    trovate.sort()
    for i, j, s in trovate:                 # nell'ordine delle cartelle
        emit(f"PAIR {_rel(base, fps[i][0])}\t{_rel(base, fps[j][0])}\t{int(s * 100)}")
    coppie = len(trovate)

    emit(f"DONE {coppie} 0")
    return 0


# decoder di immagini (copertine): i loro messaggi non dicono niente sull'audio
_IMMAGINI = re.compile(r"^\[(mjpeg|mjpegb|png|apng|bmp|gif|tiff|webp|jpeg2000|jpegls|image2|qoi)\b", re.I)


def errori_audio(stderr):
    """Righe di errore che riguardano davvero l'audio."""
    return [r for r in (stderr or "").splitlines() if r.strip() and not _IMMAGINI.match(r.strip())]


ROTTI_MEMO_FLAC = "ok2"     # (1.1) i FLAC si ricontrollano una volta con l'impronta MD5


def _memo_sano(f):
    """Chiave della memoria per File rotti."""
    return ROTTI_MEMO_FLAC if f.suffix.lower() == ".flac" else "ok"


def _md5_flac(f):
    """(impronta MD5 scritta nel FLAC, formato in cui calcolarla), o (None, None)
    se il file non è un FLAC a 16 o 24 bit o non ce l'ha."""
    if f.suffix.lower() != ".flac":
        return None, None
    try:
        from mutagen.flac import FLAC
        i = FLAC(str(f)).info
        pcm = {16: "pcm_s16le", 24: "pcm_s24le"}.get(i.bits_per_sample)
        if pcm and i.md5_signature:
            return "%032x" % i.md5_signature, pcm
    except Exception:
        pass
    return None, None


def _file_sano(ffmpeg, ffprobe, f, rel=""):
    """Decodifica completa "a vuoto" dell'audio: False se il file è rotto o troncato.
    Solo l'AUDIO: la copertina non conta. Una copertina rovinata o strana
    (frequente nei download hi-res) fa scrivere errori al decoder delle
    immagini anche se l'audio è perfetto: quelle righe le ignoro.
    Oltre agli errori conto quanto audio esce davvero: se mancano pezzi
    rispetto alla durata scritta nel file (blocchi rovinati che ffmpeg salta
    in silenzio), il file è danneggiato anche se non dà errori.
    (1.1) I FLAC contengono l'impronta MD5 del loro audio: se quella dell'audio
    letto è diversa il file è rovinato, anche per un solo blocco (meno di 0,1 s),
    che ffmpeg salta senza dire niente."""
    dichiarati = (_probe(ffprobe, f) or {}).get("durata", 0.0)
    attesa, pcm = _md5_flac(f)
    uscita = ["-c:a", pcm, "-f", "md5"] if attesa else ["-f", "null"]
    cmd = [ffmpeg, "-nostdin", "-v", "error", "-i", str(f), "-map", "0:a:0", "-vn", "-sn", "-dn"] + uscita + [
           "-progress", "pipe:1", "-"]
    try:
        p = _esegui(cmd, f, rel, _limite(f), stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE, text=True, errors="replace")
    except Exception:
        return False                    # tetto superato o file illeggibile: rotto
    if p.returncode != 0 or errori_audio(p.stderr):
        return False
    usciti = 0.0
    for r in (p.stdout or "").splitlines():
        if attesa and r.startswith("MD5=") and r[4:].strip().lower() != attesa:
            return False
        if r.startswith("out_time_us="):
            try:
                usciti = max(usciti, int(r[12:]) / 1e6)
            except ValueError:
                pass
    # 0.5 s di margine: il tempo dell'ultimo blocco non viene contato
    return not (dichiarati and usciti and dichiarati - usciti > 0.5)


def _rel(base, f):
    try:
        return str(f.relative_to(base))
    except ValueError:
        return f.name


def _quanti_insieme(args=None):
    """File controllati in parallelo: lo sceglie l'utente in Salute (default
    calcolato sul computer, come in Normalizza); senza scelta metà dei core."""
    n = getattr(args, "jobs", 0) or 0
    return max(1, n if n > 0 else (os.cpu_count() or 2) // 2)


def run_rotti(args):
    from concurrent.futures import ThreadPoolExecutor, as_completed
    base = Path(args.dir)
    files = audio_files(base)
    total = len(files)
    emit(f"TOTAL {total}")
    mem = _memoria(args)
    mem.pota(base, files)
    # file già trovati sani e non cambiati: non li riascolto
    sani, da_fare = [], []
    for f in files:
        (sani if mem.leggi(f, _memo_sano(f)) else da_fare).append(f)
    if sani:
        emit(f"MEMO {len(sani)}")

    qdir = base / QUARANTINE_NAME
    rotti = 0
    spostati = 0
    done = len(sani)
    pesi = {f: _peso(f) for f in da_fare}
    quota = Quota(pesi.values())
    emit(f"PROGRESS {done} {total} gia {quota.passo()}")     # dalla memoria: non conta nel tempo rimanente
    with ThreadPoolExecutor(max_workers=_quanti_insieme(args)) as ex:
        lavori = {ex.submit(_file_sano, args.ffmpeg, args.ffprobe, f, _rel(base, f)): f for f in da_fare}
        for fut in as_completed(lavori):
            f = lavori[fut]
            try:
                ok = fut.result()
            except Exception:
                ok = False
            done += 1
            emit(f"PROGRESS {done} {total} {quota.passo(pesi[f])}")
            mem.scrivi(f, _memo_sano(f), True if ok else None)    # i rotti non si ricordano: si ricontrollano sempre
            if not ok:
                try:
                    rel = f.relative_to(base)
                except ValueError:
                    rel = f.name
                emit(f"BROKEN {rel}")
                rotti += 1
                if args.mode_azione == "nessuna":
                    pass                      # solo controllo (Controllo libreria)
                elif args.mode_azione == "sistema":
                    # come Salute › Correggi: ripara se mancano pochi secondi,
                    # altrimenti (troncato) in quarantena, reversibile
                    try:
                        fatto, x = ripara(base, str(rel), args.ffmpeg, args.ffprobe)
                        if fatto:
                            emit("RIPARATO %.1f %s" % (x, rel))
                        else:
                            _sposta_o_cancella(base, str(rel), "quarantena")
                            emit("QUARANTENA %s | %s" % (x, rel))
                        spostati += 1
                    except Exception as e:
                        emit("NONRIPARATO %s | %s" % (_motivo(e), rel))
                elif args.mode_azione == "cancella":
                    try:
                        f.unlink()
                        spostati += 1
                    except OSError:
                        pass
                else:
                    try:
                        dest = qdir / rel
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        shutil.move(str(f), str(dest))
                        emit(f"MOVED {rel}")
                        spostati += 1
                    except Exception:
                        pass

    mem.chiudi()
    emit(f"DONE {rotti} 0")
    return 0


def _motivo(e):
    return "disco pieno" if getattr(e, "errno", None) == errno.ENOSPC else "scrittura non riuscita"


def _sposta_o_cancella(base, rel, azione):
    f = base / rel
    if azione == "cancella":
        f.unlink()
    else:
        dest = base / QUARANTINE_NAME / rel
        i = 2
        while dest.exists():                # in quarantena non si sovrascrive mai niente
            dest = (base / QUARANTINE_NAME / rel).with_name("%s (%d)%s" % (Path(rel).stem, i, Path(rel).suffix))
            i += 1
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(f), str(dest))
        emit(f"MOVED {rel}")


# ── ripara ──────────────────────────────────────────────────────────────────
MAX_PERSI = 5.0      # oltre questi secondi persi il file è troppo rovinato: non lo tocco


def _probe(ffprobe, f):
    import json
    try:
        r = subprocess.run([ffprobe, "-v", "error", "-select_streams", "a:0", "-show_entries",
                        "stream=codec_name,sample_fmt,bits_per_raw_sample,bits_per_sample,duration"
                            ":format=duration", "-of", "json", str(f)],
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                           text=True, errors="replace", timeout=60)
    except Exception:
        return None                     # ffprobe bloccato su un file strano
    try:
        j = json.loads(r.stdout or "{}")
    except ValueError:
        return None
    s = (j.get("streams") or [{}])[0]
    def num(x):
        try:
            return float(x)
        except (TypeError, ValueError):
            return 0.0
    bits = int(num(s.get("bits_per_raw_sample")) or num(s.get("bits_per_sample")) or 0)
    return {"codec": s.get("codec_name", ""), "fmt": s.get("sample_fmt", ""), "bits": bits,
            "durata": num(s.get("duration")) or num((j.get("format") or {}).get("duration"))}


def _codifica(info):
    c, bits = info["codec"], info["bits"]
    if c == "flac":
        return ["-c:a", "flac", "-compression_level", str(FLAC_LIV)] + (
            ["-sample_fmt", "s16"] if bits == 16 else ["-sample_fmt", "s32", "-bits_per_raw_sample", str(bits or 24)])
    if c == "alac":
        return ["-c:a", "alac"] + (
            ["-sample_fmt", "s16p"] if bits == 16 else ["-sample_fmt", "s32p", "-bits_per_raw_sample", str(bits or 24)])
    if c.startswith("pcm_"):
        return ["-c:a", c]
    return None


def ripara(base, rel, ffmpeg, ffprobe):
    """Riscrive il file saltando i blocchi rovinati. Un buco in mezzo diventa
    silenzio (così il tempo resta giusto); un danno in fondo accorcia il brano.
    Ritorna (True, secondi persi) oppure (False, motivo)."""
    src = base / rel
    info = _probe(ffprobe, src)
    enc = _codifica(info) if info else None
    if not enc:
        return False, "formato non riparabile"
    fd, tmp = __import__("tempfile").mkstemp(suffix=src.suffix, prefix=".fonocleaner_rip_", dir=str(src.parent))
    os.close(fd)
    try:
        cmd = [ffmpeg, "-nostdin", "-hide_banner", "-nostats", "-v", "error", "-y", "-err_detect", "ignore_err",
               "-i", str(src), "-map", "0:a:0", "-vn", "-sn", "-dn",
               "-af", "aresample=async=1:min_hard_comp=0.001:first_pts=0",
               "-map_metadata", "-1"] + enc + [tmp]
        try:
            r = _esegui(cmd, src, rel, 2 * _limite(src), stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                        text=True, errors="replace")
        except subprocess.TimeoutExpired:
            return False, "lettura troppo lenta"
        if "No space left" in (r.stderr or ""):          # il file si può riparare: non va in quarantena
            raise OSError(errno.ENOSPC, "disco pieno")
        if not os.path.getsize(tmp):
            return False, "non leggibile"
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        if src.suffix.lower() == ".wav":
            try:
                import convert
                convert.wav_pcm_semplice(tmp)
            except Exception:
                pass
        try:
            import tagmap
            tagmap.copia(str(src), tmp)
        except Exception:
            pass                                        # i tag sono un di più
        # la copia deve essere pulita
        try:
            r = _esegui([ffmpeg, "-nostdin", "-v", "error", "-i", tmp, "-map", "0:a:0", "-f", "null", "-"],
                        src, rel, _limite(src), stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                        text=True, errors="replace")
        except subprocess.TimeoutExpired:
            return False, "lettura troppo lenta"
        if r.returncode != 0 or errori_audio(r.stderr):
            return False, "non riparabile"
        nuova = (_probe(ffprobe, tmp) or {}).get("durata", 0.0)
        persi = max(0.0, info["durata"] - nuova) if info["durata"] else 0.0
        if not nuova or persi > MAX_PERSI:
            return False, "troppo rovinato, %.0f s persi" % persi
        shutil.copystat(str(src), tmp)
        _sposta_o_cancella(base, rel, "quarantena")      # originale da parte (reversibile)
        os.replace(tmp, str(src))
        tmp = None
        return True, persi
    finally:
        if tmp and os.path.exists(tmp):
            os.remove(tmp)


def run_rotti_azione(args):
    """Agisce sui file rotti già trovati dal controllo (niente nuova scansione)."""
    base = Path(args.dir)
    try:
        righe = [r for r in Path(args.lista).read_text(encoding="utf-8").split("\n") if r.strip()]
    except OSError:
        emit("ERR elenco non trovato")
        return 1
    _pulisci_accanto(base, righe)
    emit(f"TOTAL {len(righe)}")
    ok = fail = 0
    for i, rel in enumerate(righe, 1):
        try:
            # niente percorsi fuori dalla cartella
            if (base / rel).resolve().relative_to(base.resolve()) and (base / rel).is_file():
                if args.mode_azione in ("ripara", "sistema"):
                    fatto, x = ripara(base, rel, args.ffmpeg, args.ffprobe)
                    if fatto:
                        emit("RIPARATO %.1f %s" % (x, rel))
                        ok += 1
                    elif args.mode_azione == "sistema":
                        # troppo rovinato (troncato): in quarantena, reversibile
                        _sposta_o_cancella(base, rel, "quarantena")
                        emit("QUARANTENA %s | %s" % (x, rel))
                        ok += 1
                    else:
                        emit("NONRIPARATO %s | %s" % (x, rel))
                        fail += 1
                    emit(f"PROGRESS {i} {len(righe)}")
                    continue
                _sposta_o_cancella(base, rel, args.mode_azione)
                ok += 1
            else:
                emit("NONRIPARATO non trovato | %s" % rel)
                fail += 1
        except Exception as e:
            emit("NONRIPARATO %s | %s" % (_motivo(e), rel))
            fail += 1
        emit(f"PROGRESS {i} {len(righe)}")
    emit(f"DONE {ok} {fail}")
    return 0


def run_mono(args):
    """Falso stereo: L e R identici. Decodifica fino a 90 s e misura il picco di L-R:
    se è nullo (sotto -90 dB) i canali sono uguali."""
    base = Path(args.dir)
    files = audio_files(base)
    emit(f"TOTAL {len(files)}")
    mem = _memoria(args)
    mem.pota(base, files)
    memo = sum(1 for f in files if mem.leggi(f, "m") is not None)
    if memo:
        emit(f"MEMO {memo}")
    def uno(f):
        """(è falso stereo, misurato davvero) — None se ffmpeg non l'ha letto."""
        try:
            p = subprocess.run([args.ffmpeg, "-hide_banner", "-nostats", "-t", "90", "-i", str(f),
                                "-map", "0:a:0", "-af", "pan=mono|c0=c0-c1,volumedetect", "-f", "null", "-"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, errors="replace")
            err = p.stderr or ""
            # prima traccia audio in ingresso (le copertine sono flussi video, da saltare)
            audio = [r for r in err.splitlines() if "Stream #0:" in r and "Audio:" in r]
            stereo = bool(audio) and ("stereo" in audio[0] or " 2 channels" in audio[0])
            picco = None
            for riga in err.splitlines():
                if "max_volume:" in riga:
                    v = riga.split("max_volume:")[1].strip().split()[0]
                    picco = float("-inf") if v == "-inf" else float(v)
            if p.returncode == 0:
                return bool(stereo and picco is not None and picco < -90)
        except Exception:
            pass
        return None

    from concurrent.futures import ThreadPoolExecutor, as_completed
    trovati = fatti = 0
    da_fare = []
    for f in files:
        gia = mem.leggi(f, "m")
        if gia is None:
            da_fare.append(f)
            continue
        if gia:                             # già controllato e non cambiato
            emit(f"MONO {_rel(base, f)}")
            trovati += 1
        fatti += 1
        emit(f"PROGRESS {fatti} {len(files)} gia")
    quota = Quota([1] * len(da_fare))              # al massimo 90 secondi per file: costano uguale
    emit(f"PROGRESS {fatti} {len(files)} gia {quota.passo()}")
    with ThreadPoolExecutor(max_workers=_quanti_insieme(args)) as ex:
        lavori = {ex.submit(uno, f): f for f in da_fare}
        for fut in as_completed(lavori):
            f = lavori[fut]
            r = fut.result()
            if r is not None:
                mem.scrivi(f, "m", r)
            if r:
                emit(f"MONO {_rel(base, f)}")
                trovati += 1
            fatti += 1
            emit(f"PROGRESS {fatti} {len(files)} {quota.passo(1)}")
    mem.chiudi()
    emit(f"DONE {trovati} 0")
    return 0


# ── falso 24 bit (1.1) ────────────────────────────────────────────────────
F24_SECONDI = 30        # audio letto per file: bastano per riconoscere il reticolo
F24_MEMO = "b2"         # chiave nella memoria dei controlli: cambiata quando cambia il criterio
F24_PASSO_MIN = 20.0    # sotto questo passo i campioni sono davvero più fini di 16 bit
                        # (un 16 bit dovrebbe essere abbassato di oltre 22 dB per scendere qui)


def _reticolo(valori):
    """Campioni di UN canale in unità di 24 bit. Se stanno tutti su una griglia
    regolare (multipli di un passo s, a meno dell'arrotondamento a 24 bit)
    ritorna (s, livelli usati = picco / s); se no None; "pochi" se il brano è
    quasi muto e non si può dire.
    - 16 bit con zeri in coda: s = 256 esatto.
    - 16 bit con un guadagno g (es. normalizzato e salvato a 24 bit): s = 256·g.
    - 24 bit vero: i valori occupano tutti i gradini, s ≈ 1."""
    v = sorted(set(valori))
    pos = [x for x in v if x > 0]
    if len(pos) < 50:
        return "pochi"
    picco = max(-v[0], v[-1])
    s = float(pos[0])
    if s < 2:
        return None
    sani = [x for x in pos if x < picco * 0.5]          # fuori i valori saturati
    if len(sani) < 50:
        return "pochi"
    for x in sani[:5000] + sani[-500:]:                 # affino il passo sui valori grandi
        k = round(x / s)
        if k > 0:
            s = x / k
    if s < F24_PASSO_MIN:
        return None
    # (1.1) passo potenza di 2 sotto 256 (16, 32, 64, 128): è una registrazione
    # vera a 17–20 bit salvata a 24, non un 16 bit. Riportarla a 16 bit
    # perderebbe risoluzione reale, soprattutto se è a volume basso.
    if s < 255.5 and abs(s - 2 ** round(math.log2(s))) < 0.01:
        return None
    fuori = sum(1 for x in sani if abs(x - round(x / s) * s) > 1.01)
    if fuori > len(sani) * 0.001:
        return None
    return s, picco / s


def falso24(ffmpeg, f, canali):
    """True se il file (a più di 16 bit) contiene in realtà audio a 16 bit.
    Legge F24_SECONDI di audio come interi a 32 bit e guarda i valori usati,
    canale per canale (Correggi L/R dà a ogni canale il suo guadagno)."""
    import array
    p = subprocess.run([ffmpeg, "-nostdin", "-v", "error", "-t", str(F24_SECONDI), "-i", str(f),
                        "-map", "0:a:0", "-f", "s32le", "-acodec", "pcm_s32le", "-"],
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                       timeout=_limite(f))
    if p.returncode != 0 or not p.stdout:
        return None
    a = array.array("i")
    a.frombytes(p.stdout[:len(p.stdout) // 4 * 4])
    if sys.byteorder == "big":
        a.byteswap()
    canali = max(1, canali)
    esiti = []
    for c in range(canali):
        # (1.1) prima guardo un pezzo corto: se già lì i valori diversi sono più di
        # 65.536 è un 24 bit vero (vale per tutto il file). È il caso più comune
        # e costa una frazione del calcolo completo, che resta per i casi dubbi.
        vero = False
        for quanti in (200_000, 800_000):
            if len(a) // canali > quanti and len(set(a[c:quanti * canali:canali])) > 65536:
                vero = True
                break
        if vero:
            return False
        valori = set(a[c::canali])
        # (1.1) un audio a 16 bit usa al massimo 65.536 valori diversi per canale:
        # oltre, è un 24 bit vero e non serve altro calcolo (il caso più comune,
        # e il più lento in Python: così il tempo resta quasi tutto a ffmpeg,
        # che lavora in parallelo)
        if len(valori) > 65536:
            return False
        r = _reticolo([x >> 8 for x in valori])
        if r is None:
            return False                                # almeno un canale è un 24 bit vero
        if r != "pochi":
            esiti.append(r)
    if not esiti:
        return None                                     # quasi muto: non si può dire
    return max(l for _, l in esiti) <= 32768.5


def _info_f24(ffprobe, f):
    """(candidato, canali): candidato se il file dichiara più di 16 bit.
    (1.1) Legge l'intestazione con mutagen (nello stesso processo, veloce);
    ffprobe solo se mutagen non c'è o non sa dirlo."""
    try:
        import mutagen
        m = mutagen.File(str(f))
        info = getattr(m, "info", None)
        bits = int(getattr(info, "bits_per_sample", 0) or 0)
        ch = int(getattr(info, "channels", 0) or 0)
        if bits and ch:
            cod = (getattr(info, "codec", "") or "").lower()
            if cod and cod not in ("alac",) and not cod.startswith("pcm") and m.__class__.__name__ == "MP4":
                return False, ch                        # AAC e simili: non lossless
            return bits > 16, ch
    except Exception:
        pass
    try:
        r = subprocess.run([ffprobe, "-v", "error", "-select_streams", "a:0", "-show_entries",
                            "stream=codec_name,sample_fmt,bits_per_raw_sample,bits_per_sample,channels",
                            "-of", "json", str(f)], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, text=True, errors="replace", timeout=60)
        s = (json.loads(r.stdout or "{}").get("streams") or [{}])[0]
    except Exception:
        return False, 0
    cod = s.get("codec_name", "")
    try:
        bits = int(s.get("bits_per_raw_sample") or 0) or int(s.get("bits_per_sample") or 0)
    except ValueError:
        bits = 0
    ch = int(s.get("channels") or 0)
    if cod in ("flac", "alac"):
        return bits > 16 or (bits == 0 and s.get("sample_fmt", "") in ("s32", "s32p")), ch
    if cod.startswith(("pcm_s24", "pcm_s32", "pcm_f32", "pcm_f64")):
        return True, ch
    return False, ch


def run_f24(args):
    from concurrent.futures import ThreadPoolExecutor, as_completed
    base = Path(args.dir)
    files = audio_files(base)
    emit(f"TOTAL {len(files)}")
    mem = _memoria(args)
    mem.pota(base, files)
    memo = sum(1 for f in files if mem.leggi(f, F24_MEMO) is not None)
    if memo:
        emit(f"MEMO {memo}")

    # (1.1) due passaggi, così il tempo rimanente è vero. Prima le intestazioni: dicono
    # quali file sono a 24 bit, cioè quanti sono da analizzare davvero (gli altri no).
    # Poi l'analisi, in ordine sparso: i 24 bit veri costano meno dei falsi e stanno
    # raggruppati per cartella; mescolandoli il ritmo è lo stesso dall'inizio alla fine.
    def intestazione(f):
        gia = mem.leggi(f, F24_MEMO)
        if gia is not None:
            return f, gia, 0, True
        cand, ch = _info_f24(args.ffprobe, f)
        return f, None if cand else False, ch, False

    def analizza(f, ch):
        try:
            return falso24(args.ffmpeg, f, ch)
        except Exception:
            return None

    trovati = fatti = 0
    da_fare = []
    with ThreadPoolExecutor(max_workers=_quanti_insieme(args)) as ex:
        for f, r, ch, memo in ex.map(intestazione, files):
            if r is None:
                da_fare.append((f, ch))
                continue
            if not memo:
                mem.scrivi(f, F24_MEMO, bool(r))
            if r:
                emit(f"F24 {_rel(base, f)}")
                trovati += 1
            fatti += 1
            emit(f"PROGRESS {fatti} {len(files)} gia")
        random.Random(1).shuffle(da_fare)
        quota = Quota([1] * len(da_fare))
        emit(f"PROGRESS {fatti} {len(files)} gia {quota.passo()}")
        lavori = {ex.submit(analizza, f, ch): f for f, ch in da_fare}
        for fut in as_completed(lavori):
            f, r = lavori[fut], fut.result()
            if r is not None:
                mem.scrivi(f, F24_MEMO, bool(r))
            if r:
                emit(f"F24 {_rel(base, f)}")
                trovati += 1
            fatti += 1
            emit(f"PROGRESS {fatti} {len(files)} {quota.passo(1)}")
    mem.chiudi()
    emit(f"DONE {trovati} 0")
    return 0


def _info_a16(ffprobe, f):
    """(1.1) Formato, bit e durata per Riporta a 16 bit. Con mutagen, nello stesso
    processo (un ffprobe per file in meno, conta su migliaia di file); ffprobe
    solo se mutagen non sa dirlo."""
    try:
        import mutagen
        m = mutagen.File(str(f))
        i = getattr(m, "info", None)
        nome = m.__class__.__name__ if m is not None else ""
        bits = int(getattr(i, "bits_per_sample", 0) or 0)
        durata = float(getattr(i, "length", 0) or 0)
        cod = {"FLAC": "flac", "WAVE": "pcm_", "AIFF": "pcm_"}.get(nome, "")
        if nome == "MP4" and (getattr(i, "codec", "") or "").lower() == "alac":
            cod = "alac"
        if cod and bits and durata:
            return {"codec": cod, "bits": bits, "durata": durata}
    except Exception:
        pass
    return _probe(ffprobe, f)


def a16(base, rel, ffmpeg, ffprobe, mem=None, lock=None):
    """Riscrive il file a 16 bit nello stesso formato (FLAC al livello 8),
    con tag e copertina. L'originale viene sostituito solo se la copia è sana
    e dura uguale. Ritorna (True, (byte prima, byte dopo)) o (False, motivo)."""
    src = base / rel
    info = _info_a16(ffprobe, src)
    if not info:
        return False, "non leggibile"
    # (1.1) doppio controllo: il file deve essere ancora un falso 24 bit.
    # Se la memoria dei controlli dice "falso 24 bit" e il file non è cambiato da
    # allora (stesso peso e stessa data, al nanosecondo), il controllo è già fatto:
    # non lo rifaccio. Altrimenti lo ripeto. Un 24 bit vero non si tocca mai.
    gia = None
    if mem is not None:
        with lock:
            gia = mem.leggi(src, F24_MEMO)
    if gia is not True:
        cand, ch = _info_f24(ffprobe, src)
        if not cand or falso24(ffmpeg, src, ch) is not True:
            return False, "non è un falso 24 bit"
    c, ext = info["codec"], src.suffix.lower()
    if c == "flac":
        enc = ["-c:a", "flac", "-compression_level", str(FLAC_LIV), "-sample_fmt", "s16"]
    elif c == "alac":
        enc = ["-c:a", "alac", "-sample_fmt", "s16p"]
    elif c.startswith("pcm_"):
        enc = ["-c:a", "pcm_s16le" if ext == ".wav" else "pcm_s16be"]
    else:
        return False, "formato non gestito"
    fd, tmp = __import__("tempfile").mkstemp(suffix=src.suffix, prefix=".fonocleaner_16_", dir=str(src.parent))
    os.close(fd)
    try:
        # niente dither: l'audio sta già su 65.536 livelli, l'arrotondamento
        # resta sotto -96 dBFS (con i file a 16 bit + zeri è esatto)
        def codifica(con_meta):
            # (1.1) FLAC: tag e copertine scritti da ffmpeg nello stesso passaggio, così
            # dopo li ritocco al loro posto (c'è spazio libero) invece di riscrivere
            # tutto il file per inserirli: su un disco lento è la parte che pesa di più.
            meta = (["-map", "0:v?", "-c:v", "copy", "-map_metadata", "0", "-sn", "-dn"] if con_meta
                    else ["-vn", "-sn", "-dn", "-map_metadata", "-1"])
            cmd = [ffmpeg, "-nostdin", "-hide_banner", "-nostats", "-v", "error", "-y",
                   "-i", str(src), "-map", "0:a:0"] + meta + ["-af", "aresample=osf=s16"] + enc + [tmp]
            return _esegui(cmd, src, rel, 2 * _limite(src), stdout=subprocess.DEVNULL,
                           stderr=subprocess.PIPE, text=True, errors="replace")
        try:
            r = codifica(c == "flac")
            if c == "flac" and (r.returncode != 0 or not os.path.getsize(tmp)) \
                    and "No space left" not in (r.stderr or ""):
                r = codifica(False)                 # copertina strana: senza, i tag li copio dopo
        except subprocess.TimeoutExpired:
            return False, "lettura troppo lenta"
        if r.returncode != 0 or not os.path.getsize(tmp):
            if "No space left" in (r.stderr or ""):
                return False, A16_PIENO
            return False, "scrittura non riuscita"
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        if ext == ".wav":
            try:
                import convert
                convert.wav_pcm_semplice(tmp)
            except Exception:
                pass
        # metadati: niente deve andare perso. Se la copia fallisce, l'originale resta.
        try:
            import tagmap
            if c.startswith("pcm_") and not tagmap.copia_chunk(str(src), tmp):
                return False, "metadati non copiati"
            if c == "flac":
                # (1.1) un solo salvataggio, al posto dei tag scritti da ffmpeg
                tagmap.copia_flac_esatta(str(src), tmp)
            elif not tagmap.copia(str(src), tmp):
                return False, "tag non copiati"
        except Exception as e:
            if isinstance(e, OSError) and e.errno == 28:
                return False, A16_PIENO
            return False, "metadati non copiati"
        nuova = _info_a16(ffprobe, tmp) or {}
        if nuova.get("bits") != 16 or abs(nuova.get("durata", 0) - info["durata"]) > 0.1:
            return False, "copia non uguale all'originale"
        prima = src.stat().st_size
        shutil.copystat(str(src), tmp)
        os.replace(tmp, str(src))
        tmp = None
        if mem is not None:
            with lock:
                mem.scrivi(src, F24_MEMO, False)        # ora è a 16 bit: il controllo non lo riascolta
        return True, (prima, src.stat().st_size)
    finally:
        if tmp and os.path.exists(tmp):
            os.remove(tmp)


A16_PIENO = "disco pieno"
FLAC_LIV = 8         # (1.1) compressione FLAC: 8 = file più piccoli, 5 = più veloce; il suono è identico


def _pulisci_accanto(base, righe):
    """(1.1) Temporanei orfani di un'interruzione, solo nelle cartelle dei file
    dell'elenco (niente giro di tutta la libreria)."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import common
        cartelle = sorted({str((base / r).parent) for r in righe})
        n = common.pulisci_temporanei(cartelle, ricorsivo=False)
        if n:
            emit(f"PULITI {n}")
    except Exception:
        pass


def run_f24_azione(args):
    """Riporta a 16 bit i file dell'elenco, più file insieme (Processi paralleli
    di Salute). Ogni file passa da una copia accanto all'originale: serve spazio
    libero per una copia per processo, anche se alla fine lo spazio aumenta.
    Al primo "disco pieno" non ne parte nessun altro."""
    from concurrent.futures import ThreadPoolExecutor
    base = Path(args.dir)
    try:
        righe = [r for r in Path(args.lista).read_text(encoding="utf-8").split("\n") if r.strip()]
    except OSError:
        emit("ERR elenco non trovato")
        return 1
    _pulisci_accanto(base, righe)
    mem = _memoria(args) if getattr(args, "memoria", "") else None
    tot = len(righe)
    emit(f"TOTAL {tot}")
    conto = {"ok": 0, "fail": 0, "fatti": 0}
    pesi = {r: _peso(base / r) for r in righe}
    quota = Quota(pesi.values())
    emit(f"PROGRESS 0 {tot} gia {quota.passo()}")
    lock = threading.Lock()
    pieno = threading.Event()

    def uno(rel):
        if pieno.is_set():
            esito, riga = False, "FAIL non fatto (disco pieno) | %s" % rel
        else:
            try:
                f = base / rel
                f.resolve().relative_to(base.resolve())      # niente percorsi fuori dalla cartella
                if not f.is_file():
                    raise FileNotFoundError
                fatto, x = a16(base, rel, args.ffmpeg, args.ffprobe, mem, lock)
                if fatto:
                    esito, riga = True, "A16 %.1f %.1f %s" % (x[0] / 1e6, x[1] / 1e6, rel)
                else:
                    if x == A16_PIENO:
                        pieno.set()
                    esito, riga = False, "FAIL %s | %s" % (x, rel)
            except Exception:
                esito, riga = False, "FAIL non trovato | %s" % rel
        with lock:
            conto["ok" if esito else "fail"] += 1
            conto["fatti"] += 1
            emit(riga)
            emit(f"PROGRESS {conto['fatti']} {tot} {quota.passo(pesi[rel])}")

    with ThreadPoolExecutor(max_workers=_quanti_insieme(args)) as ex:
        list(ex.map(uno, righe))
    if mem is not None:
        mem.chiudi()
    if pieno.is_set():
        emit("ERR PIENO_16")                # testo nella lingua dell'app
    emit(f"DONE {conto['ok']} {conto['fail']}")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", required=True,
                    choices=["doppioni", "rotti", "mono", "rotti-azione", "f24", "f24-azione"])
    ap.add_argument("--lista", default="")
    ap.add_argument("--dir", required=True)
    ap.add_argument("--ffmpeg", default="ffmpeg")
    ap.add_argument("--ffprobe", default="ffprobe")
    ap.add_argument("--mode-azione", dest="mode_azione", default="quarantena",
                    choices=["quarantena", "cancella", "nessuna", "ripara", "sistema"])
    ap.add_argument("--jobs", type=int, default=0)     # file controllati in parallelo
    ap.add_argument("--flac", type=int, default=8)     # (1.1) compressione FLAC delle riparazioni: 5 o 8
    ap.add_argument("--memoria", default="")            # (1.1) file della memoria dei controlli
    ap.add_argument("--memoria-copia", dest="memoria_copia", default="")    # (1.1) copia di sicurezza
    ap.add_argument("--ricontrolla", action="store_true")   # ascolta tutto, aggiorna la memoria
    args = ap.parse_args()
    global FLAC_LIV
    FLAC_LIV = 5 if args.flac == 5 else 8

    base = Path(args.dir)
    if not args.dir or not base.is_dir():
        emit("ERR cartella non trovata")
        return 1
    if not shutil.which(args.ffmpeg) and not os.path.isfile(args.ffmpeg):
        emit("ERR ffmpeg non trovato")
        return 1

    if args.mode == "doppioni":
        return run_doppioni(args)
    if args.mode == "mono":
        return run_mono(args)
    if args.mode == "f24":
        return run_f24(args)
    if args.mode == "f24-azione":
        return run_f24_azione(args)
    if args.mode == "rotti-azione":
        return run_rotti_azione(args)
    return run_rotti(args)


if __name__ == "__main__":
    raise SystemExit(main())
