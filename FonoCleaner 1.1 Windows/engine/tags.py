#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tags.py - FonoCleaner: pulizia e maiuscole dei tag (scheda Ordine › Tag).

Tre operazioni, anche insieme:
  pulisci   tiene solo i tag standard e toglie tutto il resto
            (URL, ID dei servizi online, ReplayGain, testi, campi
            personalizzati...).
  maiuscole titolo, artista, album e artista album con le stesse regole di
            Rinomina (Title Case che rispetta sigle e numeri: DJ, EP, II, 2nd...).
  commenti  (1.1) nei commenti lascia solo quello che scrive Mixed In Key
            (tonalità, energia, BPM): "10A - www.Beatport.com" diventa "10A",
            "www.Beatport.com" sparisce.

Sempre tenuti: titolo, artista, album, artista album, anno/data, genere,
numero di traccia e disco (con i totali), commento, raggruppamento (dove
Mixed In Key può scrivere l'energia), compositore, compilation, copertine,
encoder, e il marcatore dei brani normalizzati (FONOCLEANER_NORM).
Con --extra:  anche BPM, tonalità, etichetta, numero di catalogo, ISRC.
Con --dj:     anche i dati dei programmi DJ salvati nei tag
              (cue e beatgrid di Serato, dati di Traktor, cue point,
              beatgrid ed energia di Mixed In Key).

L'audio non viene mai toccato: cambiano solo i tag.

USO:
  tags.py --dir CARTELLA --ops "pulisci maiuscole commenti" [--extra] [--dj] [--dry-run]

Protocollo su stdout:
  TOTAL n
  PROGRESS k n
  TAG <tolti> <maiuscole> <percorso relativo>\t<nomi dei tag tolti, separati da virgola>[\t<commenti>]
      commenti = prima\x1fdopo, più d'uno separati da \x1e (dopo vuoto = commento tolto)
  FAIL <percorso relativo>
  DONE <file cambiati> <falliti>
"""
import argparse
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import emit, prune_dirs                      # noqa: E402
from rename import t_capitalizza                          # noqa: E402  (stesse regole di Rinomina)

try:
    import mutagen
    from mutagen.flac import FLAC
    from mutagen.id3 import ID3
    from mutagen.mp4 import MP4
except ImportError:
    mutagen = None

AUDIO = {".wav", ".aif", ".aiff", ".flac", ".m4a"}
MARCATORI = {"FONOCLEANER_NORM", "DIAPASON_NORM"}

# ── FLAC (commenti Vorbis) ───────────────────────────────────────────────────
V_BASE = {"TITLE", "ARTIST", "ALBUM", "ALBUMARTIST", "ALBUM ARTIST", "DATE", "YEAR",
          "GENRE", "TRACKNUMBER", "TRACKTOTAL", "TOTALTRACKS", "DISCNUMBER",
          "DISCTOTAL", "TOTALDISCS", "COMMENT", "DESCRIPTION", "COMPOSER", "COMPILATION",
          "ENCODER", "ENCODED_BY", "ENCODED-BY", "ENCODEDBY", "ENCODED BY", "ENCODERSETTINGS",
          "ENCODER SETTINGS", "GROUPING", "CONTENTGROUP"}
V_EXTRA = {"BPM", "INITIALKEY", "KEY", "LABEL", "ORGANIZATION", "PUBLISHER",
           "CATALOGNUMBER", "ISRC"}
V_CAP = {"TITLE", "ARTIST", "ALBUM", "ALBUMARTIST", "ALBUM ARTIST"}
V_DJ_PREFISSI = ("SERATO", "TRAKTOR", "MIXEDINKEY", "MIXED IN KEY", "MIK_", "MIK ")
# Mixed In Key e simili: cue point, beatgrid, energia (nomi uguali in FLAC, TXXX e MP4)
DJ_NOMI = {"CUEPOINTS", "CUE POINTS", "CUE_POINTS", "BEATGRID", "BEAT GRID", "BEAT_GRID",
           "ENERGYLEVEL", "ENERGY LEVEL", "ENERGY_LEVEL", "ENERGY"}


def dato_dj(nome):
    """True se il nome del campo è un dato dei programmi DJ (Serato, Traktor, Mixed In Key)."""
    n = (nome or "").strip().upper()
    return n in DJ_NOMI or n.startswith(V_DJ_PREFISSI)

# ── WAV / AIFF (frame ID3) ───────────────────────────────────────────────────
I_BASE = {"TIT2", "TPE1", "TALB", "TPE2", "TDRC", "TYER", "TDAT", "TCON", "TRCK",
          "TPOS", "COMM", "TCOM", "TCMP", "APIC", "TSSE", "TENC", "TIT1", "GRP1"}
I_BASE_TXXX = {"ENCODER", "ENCODED BY", "ENCODEDBY", "ENCODER SETTINGS"}
I_EXTRA = {"TBPM", "TKEY", "TPUB", "TSRC"}
I_EXTRA_TXXX = {"CATALOGNUMBER", "CATALOG NUMBER", "LABEL", "INITIALKEY", "KEY", "BPM", "ISRC"}
I_CAP = {"TIT2", "TPE1", "TALB", "TPE2"}

# ── ALAC / M4A (atomi MP4) ───────────────────────────────────────────────────
FF = "----:com.apple.iTunes:"
M_BASE = {"\xa9nam", "\xa9ART", "\xa9alb", "aART", "\xa9day", "\xa9gen", "trkn",
          "disk", "\xa9cmt", "\xa9wrt", "cpil", "covr", "\xa9too", "\xa9enc", "\xa9grp"}
M_BASE_FF = {"ENCODER", "ENCODED BY", "ENCODEDBY", "ENCODER SETTINGS"}
M_EXTRA = {"tmpo"}
M_EXTRA_FF = {"INITIALKEY", "KEY", "LABEL", "PUBLISHER", "CATALOGNUMBER", "ISRC"}
M_CAP = {"\xa9nam", "\xa9ART", "\xa9alb", "aART"}
M_DJ_PREFISSI = ("----:com.serato", "----:com.native-instruments", "----:com.mixedinkey")


# ── commenti di Mixed In Key (1.1) ─────────────────────────────────────────
# Mixed In Key scrive la tonalità in notazione Camelot (3A, 03A, 11B) o classica
# (Bbm, A#m, F; "All" se il brano non ne ha una), l'energia (7 o "Energy 7") e il
# tempo (126), da soli o uniti da " - ": 10A · Energy 7 · 7 · 10A - Energy 7 ·
# 10A - 7 · 10A - 126 · 10A - 126 - 7 · 126 - 10A - 7.
_CAM = r"(?:0?[1-9]|1[0-2])[ABab]"
_NOTA = r"[A-G][b#]?m?"
_EN = r"[Ee][Nn][Ee][Rr][Gg][Yy]\s*(?:10|[1-9])"
_NUM = r"(?:10|0?[1-9])"
_BPM = r"[4-9]\d(?:[.,]\d+)?|[12]\d\d(?:[.,]\d+)?"
_TON = rf"(?:{_CAM}|{_NOTA}|[Aa][Ll][Ll])"
_S = r"\s*-\s*"
_FORME = (rf"(?:{_BPM}){_S}{_TON}{_S}(?:{_EN}|{_NUM})", rf"{_TON}{_S}(?:{_BPM}){_S}(?:{_EN}|{_NUM})",
          rf"{_TON}{_S}{_EN}", rf"{_TON}{_S}(?:{_BPM})", rf"{_TON}{_S}{_NUM}", rf"(?:{_BPM}){_S}{_TON}",
          _EN, _TON, _NUM)
# tutto il commento è di Mixed In Key
MIK_INTERO = re.compile("(?:" + "|".join(_FORME) + ")")
# Mixed In Key può scrivere PRIMA del commento che c'era: "10A - www.Beatport.com"
MIK_INIZIO = re.compile("(" + "|".join(_FORME) + r")(?=\s*[\r\n]|\s*-\s)")
# Camelot ed "Energy N" non si confondono con altro: dopo può esserci anche solo uno spazio
MIK_SICURO = re.compile(rf"({_CAM}{_S}{_EN}|{_CAM}|{_EN})(?=\s)")


def commento_mik(s):
    """Quello che di Mixed In Key c'è nel commento ("" se non c'è niente)."""
    t = s.replace("\x00", "").strip()
    if MIK_INTERO.fullmatch(t):
        return t
    m = MIK_INIZIO.match(t) or MIK_SICURO.match(t)
    return m.group(1).strip() if m else ""


def filtra_commenti(vals, cambi):
    """Applica commento_mik a una lista di commenti. Ritorna la lista nuova (o None
    se non cambia niente) e aggiunge a `cambi` le coppie (prima, dopo)."""
    nuovi, cambiato = [], False
    for v in vals:
        v = str(v)
        if not v.strip("\x00 \t\r\n"):
            nuovi.append(v)                          # vuoto: non c'è niente da togliere
            continue
        d = commento_mik(v)
        if d == v.replace("\x00", "").strip():
            nuovi.append(v)
            continue
        cambiato = True
        if (v, d) not in cambi:
            cambi.append((v, d))
        if d and d not in nuovi:
            nuovi.append(d)
    return nuovi if cambiato else None


def commenti(m):
    """(1.1) Lascia nei commenti solo quello di Mixed In Key. Ritorna [(prima, dopo)]."""
    cambi = []
    t = m.tags
    if t is None:
        return cambi
    if isinstance(t, ID3):
        for chiave in list(t.keys()):
            fr = t[chiave]
            # i commenti tecnici di iTunes (iTunNORM, iTunSMPB…) non sono commenti veri
            if fr.FrameID != "COMM" or (fr.desc or "").startswith("iTun"):
                continue
            nuovi = filtra_commenti(list(fr.text), cambi)
            if nuovi is None:
                continue
            if nuovi:
                fr.text = nuovi
            else:
                del t[chiave]
        return cambi
    if isinstance(m, FLAC):
        viste = {}                                   # il nome com'è scritto nel file
        for k, _v in t:
            viste.setdefault(k.upper(), k)
        chiavi = [viste[k] for k in ("COMMENT", "DESCRIPTION", "COMMENTS") if k in viste]
    elif isinstance(m, MP4):
        chiavi = [k for k in ("\xa9cmt",) if k in t]
    else:
        return cambi
    for k in chiavi:
        nuovi = filtra_commenti(list(t[k]), cambi)
        if nuovi is None:
            continue
        if nuovi:
            t[k] = nuovi
        else:
            del t[k]
    return cambi


def _breve(s, n=160):
    """Una riga sola, senza i separatori del protocollo."""
    s = re.sub(r"[\x00-\x1f\s]+", " ", s).strip()
    return s if len(s) <= n else s[:n - 1] + "…"


def maiuscole(vals):
    """Applica le regole di Rinomina a una lista di valori di testo.
    Ritorna (nuovi_valori, cambiato)."""
    nuovi = [t_capitalizza(str(v)) for v in vals]
    return nuovi, nuovi != [str(v) for v in vals]


# ── FLAC ─────────────────────────────────────────────────────────────────────
def flac(m, pulisci, cap, extra, dj):
    tolti, ncap = [], 0
    t = m.tags
    if t is None:
        return tolti, ncap
    for k in list(t.keys()):
        K = k.upper()
        if pulisci:
            tieni = (K in V_BASE or K in MARCATORI
                     or (extra and K in V_EXTRA)
                     or (dj and dato_dj(K)))
            if not tieni:
                del t[k]
                tolti.append(K)
                continue
        if cap and K in V_CAP:
            nuovi, cambiato = maiuscole(list(t[k]))
            if cambiato:
                t[k] = nuovi
                ncap += 1
    return tolti, ncap


# ── WAV / AIFF ───────────────────────────────────────────────────────────────
def _tieni_id3(fr, extra, dj):
    fid = fr.FrameID
    if fid == "TXXX":
        d = (fr.desc or "").upper()
        if d in MARCATORI or d in I_BASE_TXXX:
            return True
        if extra and d in I_EXTRA_TXXX:
            return True
        return dj and dato_dj(d)
    if fid == "COMM":
        # i commenti tecnici di iTunes (iTunNORM, iTunSMPB...) non sono commenti veri
        return not (fr.desc or "").startswith("iTun")
    if fid in I_BASE:
        return True
    if extra and fid in I_EXTRA:
        return True
    if dj and fid == "GEOB":
        # oggetti binari: cue e beatgrid di Serato e di Mixed In Key; sono quasi
        # sempre dati DJ, quindi con la spunta DJ si tengono tutti
        return True
    if dj and fid == "PRIV":
        o = (fr.owner or "").upper()
        return "TRAKTOR" in o or "SERATO" in o or "MIXEDINKEY" in o or "MIXED IN KEY" in o
    return False


def id3(m, pulisci, cap, extra, dj):
    tolti, ncap = [], 0
    t = m.tags
    if t is None:
        return tolti, ncap
    for chiave in list(t.keys()):
        fr = t[chiave]
        if pulisci and not _tieni_id3(fr, extra, dj):
            del t[chiave]
            # "TXXX:SOURCE", "COMM:iTunNORM", "PRIV:WM/MediaClassPrimaryID": tipo e nome, senza i dati
            tolti.append(":".join(chiave.split(":")[:2]).rstrip(":"))
            continue
        if cap and fr.FrameID in I_CAP and getattr(fr, "text", None):
            nuovi, cambiato = maiuscole([str(x) for x in fr.text])
            if cambiato:
                fr.text = nuovi
                ncap += 1
    return tolti, ncap


# ── ALAC / M4A ───────────────────────────────────────────────────────────────
def mp4(m, pulisci, cap, extra, dj):
    tolti, ncap = [], 0
    t = m.tags
    if t is None:
        return tolti, ncap
    for k in list(t.keys()):
        if pulisci:
            if k.startswith("----:"):
                nome = k.split(":", 2)[-1].upper()          # "----:dominio:NOME"
                tieni = (nome in MARCATORI or nome in M_BASE_FF
                         or (extra and k.startswith(FF) and nome in M_EXTRA_FF)
                         or (dj and dato_dj(nome)))
            else:
                tieni = k in M_BASE or (extra and k in M_EXTRA)
            tieni = tieni or (dj and k.startswith(M_DJ_PREFISSI))
            if not tieni:
                del t[k]
                tolti.append(k[len(FF):] if k.startswith(FF) else k.replace("\xa9", "©"))
                continue
        if cap and k in M_CAP:
            nuovi, cambiato = maiuscole([str(x) for x in t[k]])
            if cambiato:
                t[k] = nuovi
                ncap += 1
    return tolti, ncap


def elenco(base):
    file = []
    for root, dirs, files in os.walk(base, topdown=True):
        prune_dirs(dirs)
        dirs.sort(key=str.lower)
        for fn in sorted(files, key=str.lower):
            if fn.startswith("."):
                continue
            if os.path.splitext(fn)[1].lower() in AUDIO:
                file.append(Path(root) / fn)
    return file


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--ops", default="")
    ap.add_argument("--extra", action="store_true")
    ap.add_argument("--dj", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    base = Path(args.dir)
    if not base.is_dir():
        emit("ERR cartella non trovata")
        return 1
    if mutagen is None:
        emit("ERR mutagen non disponibile")
        return 1
    ops = set(args.ops.split())
    pulisci, cap, comm = "pulisci" in ops, "maiuscole" in ops, "commenti" in ops
    if not (pulisci or cap or comm):
        emit("TOTAL 0")
        emit("DONE 0 0")
        return 0

    file = elenco(base)
    tot = len(file)
    emit(f"TOTAL {tot}")
    cambiati = falliti = 0
    for i, p in enumerate(file, 1):
        rel = os.path.relpath(str(p), str(base))
        try:
            m = mutagen.File(str(p))
        except Exception:
            m = None
        if m is None:
            emit(f"FAIL {rel}")
            falliti += 1
            emit(f"PROGRESS {i} {tot}")
            continue
        try:
            if isinstance(m, FLAC):
                tolti, ncap = flac(m, pulisci, cap, args.extra, args.dj)
            elif isinstance(m, MP4):
                tolti, ncap = mp4(m, pulisci, cap, args.extra, args.dj)
            elif m.tags is None or isinstance(m.tags, ID3):
                tolti, ncap = id3(m, pulisci, cap, args.extra, args.dj)
            else:
                tolti, ncap = [], 0
            cambi = commenti(m) if comm else []
            if tolti or ncap or cambi:
                if not args.dry_run:
                    if isinstance(m.tags, ID3):
                        ver = m.tags.version[1] if m.tags.version[1] in (3, 4) else 3
                        m.save(v2_version=ver)
                    else:
                        m.save()
                cambiati += 1
                coda = "\t" + "\x1e".join(_breve(a) + "\x1f" + _breve(b) for a, b in cambi) if cambi else ""
                emit(f"TAG {len(tolti)} {ncap} {rel}\t{', '.join(tolti)}{coda}")
        except Exception:
            emit(f"FAIL {rel}")
            falliti += 1
        emit(f"PROGRESS {i} {tot}")

    emit(f"DONE {cambiati} {falliti}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
