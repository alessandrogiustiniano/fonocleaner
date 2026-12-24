"""
FonoCleaner 1.1 per Windows.

Home verticale (Suono · Ordine · Salute · Avvio veloce), preset salvabili,
registro sotto il blocco usato, Interrompi/Pausa, tastiera, italiano/inglese.

I motori (cartella engine/) girano come processi separati. Nell'exe compilato
l'app richiama sé stessa con  --engine <nome> ...  : così non serve Python
installato e non si apre nessuna finestra di terminale.
"""
import os
import sys
import json
import time
import queue
import shutil
import tempfile
import threading
import subprocess
from pathlib import Path

APP_VERSION = "1.1"
MOTORI = ("cleanup", "rename", "tags", "normalize", "convert", "scan", "health", "bootstrap")


def base_path() -> Path:
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    return Path(__file__).resolve().parent


ENGINE_DIR = base_path() / "engine"
CREATE_NO_WINDOW = 0x08000000


# ════════════════════════════════════════════════════════════════════════════
#  MODALITÀ MOTORE (l'exe lanciato con --engine): niente finestra, solo lavoro
# ════════════════════════════════════════════════════════════════════════════
def _stdout_utf8():
    """Nell'exe senza console sys.stdout può essere None: recupero il canale
    passato dall'app (pipe) e lo apro in UTF-8, così i nomi con accenti passano."""
    if sys.stdout is None and os.name == "nt":
        try:
            import ctypes
            import msvcrt
            h = ctypes.windll.kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
            fd = msvcrt.open_osfhandle(h, os.O_WRONLY)
            sys.stdout = open(fd, "w", encoding="utf-8", errors="replace", buffering=1)
        except Exception:
            sys.stdout = open(os.devnull, "w")
    elif sys.stdout is not None:
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
        except Exception:
            pass
    if sys.stderr is None:
        sys.stderr = sys.stdout


def run_engine(nome: str, argv: list) -> None:
    _stdout_utf8()
    if nome not in MOTORI:
        print(f"ERR motore sconosciuto: {nome}", flush=True)
        sys.exit(2)
    if os.name == "nt":
        # ogni ffmpeg/sox lanciato dai motori: niente finestre nere che lampeggiano
        _init = subprocess.Popen.__init__

        def _senza_finestra(self, *a, **k):
            k.setdefault("creationflags", CREATE_NO_WINDOW)
            _init(self, *a, **k)
        subprocess.Popen.__init__ = _senza_finestra
    sys.path.insert(0, str(ENGINE_DIR))
    import importlib
    mod = importlib.import_module(nome)
    sys.argv = [nome + ".py"] + list(argv)
    try:
        rc = mod.main()
    except SystemExit as e:
        rc = e.code
    sys.stdout.flush()
    sys.exit(rc or 0)


if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[1] == "--engine":
    run_engine(sys.argv[2], sys.argv[3:])


# ════════════════════════════════════════════════════════════════════════════
#  INTERFACCIA
# ════════════════════════════════════════════════════════════════════════════
import tkinter as tk                                   # noqa: E402
from passi import passi as _passi                       # noqa: E402  (1.1) testi di "Come funziona"
from tkinter import ttk, filedialog                    # noqa: E402
from strings import L                                  # noqa: E402

# palette (come la versione Mac): due temi.
# Il chiaro non è il negativo dello scuro: fondi avorio caldi, testo prugna quasi nero
# e gli stessi colori più profondi (i pastello su fondo chiaro non si leggerebbero).
TEMI = {
    "scuro": dict(BG="#262321", BG2="#1e1b19", CARD="#312d2a", CARD_HI="#3b3632", BORDER="#46403b", FG="#eee9e3", MUTED="#aba196", FAINT="#a0968c",
                  S_SUONO="#a8743f", S_ORDINE="#5e6ca3", S_SALUTE="#c8643a", S_AVVIO="#4f8079", ACCENT="#cfa679", AMBRA="#e0906f", BLU="#9fa7dc", ROSSO="#dc7f8a", VIOLA="#b4a3d9", VERDE="#5e9e95", SCURO="#1c1510", LOG_BG="#0e0c0a", LOG_FG="#bdb2a8"),
    "chiaro": dict(BG="#e7e0d6", BG2="#dcd3c6", CARD="#f6f2ec", CARD_HI="#ebe4da", BORDER="#d2c7b8", FG="#2b231d", MUTED="#6c6056", FAINT="#776c61",
                   S_SUONO="#8a5a30", S_ORDINE="#36446e", S_SALUTE="#b0502e", S_AVVIO="#2f5a55", ACCENT="#946639", AMBRA="#b85c3c", BLU="#5866b0", ROSSO="#b4536a", VIOLA="#7a63b0", VERDE="#3f7d74", SCURO="#fdfaf5", LOG_BG="#efe7dc", LOG_FG="#4d4239"),
}
# SCURO = testo sopra i pulsanti pieni di colore (scuro sul tema scuro, chiaro sul chiaro)
TEMA = "scuro"


def imposta_tema(nome):
    global TEMA
    TEMA = nome if nome in TEMI else "scuro"
    globals().update(TEMI[TEMA])


imposta_tema("scuro")

# Nitidezza su Windows: senza questo, con lo schermo al 125–200% Windows ingrandisce
# la finestra come un'immagine e tutto appare sfocato. Dichiaro l'app "DPI aware"
# e scalo io le misure in pixel (margini, caselle, icone) con il fattore S.
S = 1.0
if os.name == "nt":
    try:
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            ctypes.windll.user32.SetProcessDPIAware()
        try:
            dpi = ctypes.windll.user32.GetDpiForSystem()
        except Exception:
            hdc = ctypes.windll.user32.GetDC(0)
            dpi = ctypes.windll.gdi32.GetDeviceCaps(hdc, 88)
            ctypes.windll.user32.ReleaseDC(0, hdc)
        S = max(1.0, (dpi or 96) / 96.0)
    except Exception:
        S = 1.0


def px(n):
    return int(round(n * S))


def _scala_val(v):
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        return px(v)
    if isinstance(v, (tuple, list)) and all(isinstance(x, (int, float)) for x in v):
        return tuple(px(x) for x in v)
    return v


if S != 1.0:
    # margini e a-capo in pixel: li scalo tutti in un punto solo.
    # Quindi in padx, pady e wraplength si scrivono misure a scala 1, mai px(…).
    _CHIAVI_PX = ("padx", "pady", "ipadx", "ipady", "wraplength")
    _opzioni_orig = tk.Misc._options

    def _opzioni_scalate(self, cnf, kw=None):
        def fix(d):
            if isinstance(d, dict) and any(k in d for k in _CHIAVI_PX):
                d = dict(d)
                for k in _CHIAVI_PX:
                    if k in d:
                        d[k] = _scala_val(d[k])
            return d
        return _opzioni_orig(self, fix(cnf), fix(kw))

    tk.Misc._options = _opzioni_scalate

IS_WIN = os.name == "nt"
F_UI = "Segoe UI" if IS_WIN else "DejaVu Sans"
F_SERIF = "Georgia" if IS_WIN else "DejaVu Serif"   # (1.1) poi Baskerville, se c'è: vedi scegli_serif()
F_MONO = "Consolas" if IS_WIN else "DejaVu Sans Mono"


def logo_file():
    """logo.png (56 px, come in Teca) o la versione più grande adatta alla scala dello schermo."""
    for f, soglia in (("logo_200.png", 1.75), ("logo_150.png", 1.4), ("logo_125.png", 1.15)):
        if S >= soglia and (base_path() / f).exists():
            return base_path() / f
    return base_path() / "logo.png"


K = 1.0          # (1.1) solo i riquadri della home seguono la finestra (0,85–1,1), come in Teca
COL_SEZ = None   # (1.1) colore della sezione aperta: spunte, cursori e scelte lo riprendono


def _luce(hexcol):
    h = hexcol.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255


# (1.1) colori delle sezioni quando sono testo o contorno sul tema scuro: più chiari, per leggerli
_TESTO_SEZ = {"#a8743f": "#d1a06c", "#5e6ca3": "#9aa6d6", "#c8643a": "#e58f69", "#4f8079": "#86b5ae"}


def testo_sez(hexcol):
    return _TESTO_SEZ.get(hexcol, hexcol)


def su_colore(hexcol):
    """Testo leggibile sopra un fondo pieno di quel colore."""
    try:
        return "#ffffff" if _luce(hexcol) < 0.6 else SCURO
    except (ValueError, AttributeError):
        return "#ffffff"


# Le grandezze dei caratteri sono in pixel (numero negativo per Tk) e uguali ai punti del Mac:
# in punti, su Windows, uscirebbero un terzo più grandi. font(10) = 13, serif(13) = 16.
SERIF_FATT = 1.0      # quanto stringere il carattere dei titoli: vedi scegli_serif()


def font(size, weight="normal", fam=None):
    return (fam or F_UI, -max(10, int(round(size * 1.3 * S))), weight)


def serif(size, stile="normal"):
    """(1.1) Il carattere dei titoli, come in Teca (Mac): Baskerville se c'è,
    altrimenti Georgia, che c'è su ogni Windows."""
    return (F_SERIF, -max(11, int(round(size * 1.25 * SERIF_FATT * S))), stile)


def scegli_serif(root):
    """Sceglie il carattere dei titoli e lo porta alla larghezza del Baskerville del Mac:
    Georgia, a parità di misura, è circa il 10% più larga."""
    global F_SERIF, SERIF_FATT
    try:
        from tkinter import font as tkfont
        fam = set(tkfont.families(root))
        for nome in ("Baskerville Old Face", "Baskerville", "Georgia", "DejaVu Serif"):
            if nome in fam:
                F_SERIF = nome
                break
        f = tkfont.Font(root=root, family=F_SERIF, size=-100)
        larga = f.measure("Processi paralleli") + f.measure("Compressione FLAC")
        SERIF_FATT = min(max(1509 / larga, 0.82), 1.1)      # 1509 = la stessa scritta sul Mac
    except Exception:
        pass


def dati_dir() -> Path:
    base = os.environ.get("APPDATA") or str(Path.home() / ".config")
    d = Path(base) / "FonoCleaner"
    vecchia = Path(base) / "Diapason"          # nome precedente: porto con me i preset
    if not d.exists() and vecchia.is_dir():
        try:
            vecchia.rename(d)
        except OSError:
            pass
    d.mkdir(parents=True, exist_ok=True)
    return d


def copia_dir() -> Path:
    """(1.1) Copia di sicurezza dei dati, in un'altra cartella: se un programma di pulizia
    cancella quella principale, FonoCleaner li riprende da qui."""
    return Path(os.environ.get("LOCALAPPDATA") or str(Path.home() / ".local")) / "FonoCleaner-copia"


def scrivi_dato(nome, testo):
    """Scrive un file dei dati e la sua copia (prima a parte, poi al suo posto)."""
    for f in (dati_dir() / nome, copia_dir() / nome):
        try:
            f.parent.mkdir(parents=True, exist_ok=True)
            tmp = f.with_name(f.name + ".tmp")
            tmp.write_text(testo, encoding="utf-8")
            os.replace(tmp, f)
        except OSError:
            pass


def leggi_dato(nome, interpreta=str.strip):
    """Legge un file dei dati; se manca o è rovinato lo riprende dalla copia. None se non c'è."""
    for d in (dati_dir(), copia_dir()):
        try:
            testo = (d / nome).read_text(encoding="utf-8")
            valore = interpreta(testo)
        except (OSError, ValueError, TypeError):
            continue
        if d == copia_dir() or not (copia_dir() / nome).exists():
            scrivi_dato(nome, testo)            # rimetto a posto quello che manca
        return valore
    return None


def lingua_iniziale():
    """(1.1) Quella scelta l'ultima volta; la prima volta quella di Windows (italiano, altrimenti inglese)."""
    scelta = leggi_dato("lingua.txt")
    if scelta in ("it", "en"):
        return scelta
    try:
        if IS_WIN:
            import ctypes
            return "it" if ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF == 0x10 else "en"
        return "it" if os.environ.get("LANG", "").startswith("it") else "en"
    except Exception:
        return "en"


def carica_ignorati():
    """Voci del Controllo che l'utente ha scelto di ignorare."""
    return leggi_dato("controllo_ignora.json", lambda t: set(json.loads(t))) or set()


def salva_ignorati(s):
    scrivi_dato("controllo_ignora.json", json.dumps(sorted(s)))


def marcatore_norm(target, ceiling):
    """Come normtag.valore(): il tag FONOCLEANER_NORM per questo target."""
    return "%.1f LUFS %.1f dBTP" % (float(target), float(ceiling))


def apri_in_esplora(p: Path):
    try:
        if IS_WIN:
            os.startfile(str(p))  # noqa
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(p)])
        else:
            subprocess.Popen(["xdg-open", str(p)])
    except Exception:
        pass


def engine_cmd(nome: str, args: list) -> list:
    if getattr(sys, "frozen", False):
        return [sys.executable, "--engine", nome] + args
    py = sys.executable
    if IS_WIN and py.lower().endswith("pythonw.exe"):
        cand = py[:-len("pythonw.exe")] + "python.exe"
        if os.path.exists(cand):
            py = cand
    return [py, str(Path(__file__).resolve()), "--engine", nome] + args


class Runner:
    """Lancia un motore e gira le righe di output al thread della GUI."""

    def __init__(self, q: "queue.Queue"):
        self.q = q
        self.proc = None

    def start(self, nome, args, on_line, on_end):
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
        kw = dict(stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env=env)
        if IS_WIN:
            kw["creationflags"] = CREATE_NO_WINDOW
        try:
            self.proc = subprocess.Popen(engine_cmd(nome, args), **kw)
        except Exception as e:
            self.q.put((on_line, f"ERR impossibile avviare: {e}"))
            self.q.put((on_end, 1))
            return
        proc = self.proc

        def leggi():
            for raw in proc.stdout:
                self.q.put((on_line, raw.decode("utf-8", "replace").rstrip("\r\n")))
            proc.wait()
            self.q.put((on_end, proc.returncode))
        threading.Thread(target=leggi, daemon=True).start()

    def stop(self, proc=None):
        """Ferma il motore (o proprio quello dato, se nel frattempo ne è partito un altro)."""
        p = proc or self.proc
        if p is None or p.poll() is not None:
            return
        try:
            if IS_WIN:
                # anche ffmpeg e sox lanciati dal motore, che altrimenti resterebbero aperti
                r = subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], stdin=subprocess.DEVNULL,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                   creationflags=CREATE_NO_WINDOW, timeout=10)
                if r.returncode == 0:
                    return
        except Exception:
            pass
        try:
            p.terminate()
        except Exception:
            pass


# ── preset ──────────────────────────────────────────────────────────────────
# stessi campi della versione Mac
PRESET_DEFAULT = {
    "targetLUFS": -16.0, "ceiling": -1.0, "lrEnabled": False, "lrThreshold": 1.5,
    "normInplace": False, "resampleTarget": 48000, "resampleInplace": False,
    "convFormato": "same", "convBits": 0,          # Ricampiona e converti
    "convFlacLivello": 5.0,                        # compressione FLAC 0…8
    "normSaltaGia": True,                          # salta i brani già normalizzati
    "salFlac": 8,                                  # (1.1) FLAC di Riporta a 16 bit e Correggi (Salute)
    "renSpeciali": True, "renBackslash": True, "renUnderscore": True, "renSpazi": True,
    "renMarcatori": False, "renVirgola": False, "renCapCartelle": False, "renCapFile": False,
    "pulDotUnderscore": True, "pulDsStore": True, "pulNonAudio": False, "pulCustom": False,
    "pulExt": "", "pulCancella": False,
    # Ordine › Tag (1.1)
    "tagPulisci": False, "tagMaiuscole": False, "tagExtra": True, "tagDJ": True,
    "tagCommenti": False,        # (1.1) nei commenti lascia solo quello di Mixed In Key
    "mostraDettagli": False,     # (1.1) nei resoconti, cosa è stato fatto a ogni file
    "salDoppioni": True, "salRotti": True, "salRottiCancella": False,
    # voci del Controllo (Salute): le veloci accese, le lente e Traktor spente
    "ctlServizio": False, "ctlDaw": False, "ctlVuote": True, "ctlNonAudio": False, "ctlNomi": False,
    "ctlLunghi": True, "ctlDaNorm": False, "ctlLossy": True,
    "ctlTagManc": True,          # (1.1) file senza titolo, artista o album
    "ctlLoud": False, "ctlRotti": False, "ctlDop": False, "ctlMono": False,
    "ctlF24": False,             # (1.1) falso 24 bit
    "ctlMemoria": True,          # (1.1) non riascoltare i file già controllati e non cambiati
}


class Dettaglio(str):
    """(1.1) Riga del registro su un singolo file: si vede solo con "Mostra dettagli"."""


def num1(x, segno=False):
    """Un decimale, con il meno tipografico; `segno` aggiunge il + ai positivi."""
    v = round(x, 1)
    return ("−" if v < 0 else "+" if segno else "") + "%.1f" % abs(v)


class StimaTempo:
    """Stima del tempo rimanente (1.1, rifatta).
    - Conta i FILE finiti (differenza tra due PROGRESS), non le righe: i motori
      che avanzano a blocchi (Pulizia, Rinomina) non falsano più il ritmo.
    - Ritmo medio su tutto il lavoro fatto (tempo attivo / file elaborati):
      stabile e coerente con la barra, senza i salti della media sugli ultimi file.
    - I file saltati in un attimo (già fatti, già normalizzati, lossy) non
      contano nel ritmo; la quota di file "veri" ancora da fare è la più alta
      tra quella totale e quella recente (così una ripresa dopo un'interruzione
      non viene sottostimata).
    - Il tempo parte quando il motore ha finito di contare i file (TOTAL) e
      le pause non contano.
    - La scadenza viene smussata e scende da sola secondo per secondo."""
    VELOCI = ("saltato", "gia", "lossy")

    def __init__(self, ora=None):
        self._ora = ora or time.monotonic
        self.inizio = self._ora()
        self.partito = False
        self.ultimo_n = 0
        self.lavoro = 0
        self.salti = 0
        self.storia = []
        self.pausa_tot = 0.0
        self.pausa_da = None
        self.scadenza = None
        self.quota_da = None         # (1.1) inizio del lavoro vero, se il motore dice quanta parte ne ha fatta

    def parti(self):
        if not self.partito:
            self.partito = True
            self.inizio = self._ora()

    def pausa(self, on):
        now = self._ora()
        if on and self.pausa_da is None:
            self.pausa_da = now
        elif not on and self.pausa_da is not None:
            d = now - self.pausa_da
            self.pausa_tot += d
            if self.scadenza is not None:
                self.scadenza += d
            self.pausa_da = None

    def _attivo(self):
        now = self._ora()
        p = self.pausa_tot + ((now - self.pausa_da) if self.pausa_da is not None else 0)
        return now - self.inizio - p

    @staticmethod
    def quota(parti):
        """Parte di lavoro già fatta (0–1) secondo il motore, che la scrive come "w0.25": tiene
        conto di quanto pesa ogni file, quindi è più precisa del conto dei file."""
        try:
            return float(parti[-1][1:]) if parti and parti[-1].startswith("w") else None
        except ValueError:
            return None

    def passo(self, n, t, cat=None, quota=None):
        if quota is not None:
            self.ultimo_n = n
            att = self._attivo()
            if self.quota_da is None:
                self.quota_da, self.scadenza = (att, quota), None      # il ritmo si misura da qui
                return
            da, q0 = self.quota_da
            if quota >= 1:
                self.scadenza = None
            elif quota > q0 and att - da >= 10:
                nuova = self._ora() + (att - da) * (1 - quota) / (quota - q0)
                self.scadenza = nuova if self.scadenza is None else self.scadenza + 0.1 * (nuova - self.scadenza)
            return
        d = n - self.ultimo_n
        if d <= 0:
            return
        self.ultimo_n = n
        veloce = cat in self.VELOCI
        if veloce:
            self.salti += d
        else:
            self.lavoro += d
        self.storia = (self.storia + [not veloce] * min(d, 60))[-60:]
        att = self._attivo()
        if n >= t or self.lavoro < 3 or att < 10:
            return
        q_tot = self.lavoro / (self.lavoro + self.salti)
        q_rec = sum(self.storia) / len(self.storia)
        resto = (t - n) * max(q_tot, q_rec) * att / self.lavoro
        nuova = self._ora() + resto
        if self.scadenza is None:
            self.scadenza = nuova
        else:
            self.scadenza += 0.3 * (nuova - self.scadenza)

    def secondi(self):
        if self.scadenza is None or self.pausa_da is not None:
            return 0
        return max(0.0, self.scadenza - self._ora())


class PresetStore:
    @staticmethod
    def _interpreta(testo):
        # nei preset salvati prima il livello FLAC di Salute si chiamava flacLivello
        return [dict(PRESET_DEFAULT, **dict({"salFlac": p.get("flacLivello", 8)}, **p)) for p in json.loads(testo)
                if isinstance(p, dict) and not p.get("builtin")]

    def carica(self):
        std = dict(PRESET_DEFAULT, nome="Standard", builtin=True, id="standard")
        return [std] + (leggi_dato("presets.json", self._interpreta) or [])

    def salva(self, presets):
        utente = [p for p in presets if not p.get("builtin")]
        scrivi_dato("presets.json", json.dumps(utente, ensure_ascii=False, indent=1))

    def ultimo(self):
        return leggi_dato("ultimo_preset.txt") or ""

    def segna_ultimo(self, pid):
        scrivi_dato("ultimo_preset.txt", pid)


# ── pulsanti e controlli disegnati a mano (look scuro coerente) ─────────────
# voci tolte da Salute (21/11): restano spente anche se un vecchio preset le aveva accese
CTL_TOLTE = {"ctlServizio", "ctlDaw", "ctlNonAudio", "ctlNomi", "ctlDaNorm", "ctlLoud"}


class Bottone(tk.Label):
    def __init__(self, master, testo, comando, colore=None, testo_col=None,
                 piccolo=False, pieno=True, **kw):
        colore = colore or COL_SEZ or ACCENT
        testo_col = testo_col or su_colore(colore)
        if not pieno:
            colore = testo_sez(colore)       # solo contorno e testo
        self.colore, self.testo_col, self.pieno = colore, testo_col, pieno
        self.comando, self.attivo = comando, True
        # (1.1) come il pulsante grande di Teca: carattere dei titoli
        super().__init__(master, text=testo, cursor="hand2",
                         font=font(10, "bold") if piccolo else serif(13),
                         padx=12 if piccolo else 18, pady=4 if piccolo else 7, **kw)
        if not pieno and "highlightthickness" not in kw:
            self.config(highlightthickness=1, highlightbackground=colore)
        self._colora(False)
        self.bind("<Button-1>", lambda e: self.attivo and self.comando and self.comando())
        self.bind("<Enter>", lambda e: self._colora(True))
        self.bind("<Leave>", lambda e: self._colora(False))

    def _colora(self, hover):
        if not self.pieno and int(self.cget("highlightthickness") or 0):
            self.config(highlightbackground=self.colore if self.attivo else BORDER)
        if not self.attivo:
            # spento: grigio con testo chiaro, leggibile anche sul fondo scuro
            self.config(bg=CARD_HI if self.pieno else self.master["bg"], fg=MUTED, cursor="arrow")
            return
        if self.pieno:
            self.config(bg=_schiarisci(self.colore) if hover else self.colore, fg=self.testo_col, cursor="hand2")
        else:
            self.config(bg=CARD_HI if hover else self.master["bg"], fg=self.colore, cursor="hand2")

    def abilita(self, si=True):
        self.attivo = bool(si)
        self._colora(False)


def lega(widget, var, cb):
    """Collega cb ai cambi di var finché widget esiste; poi lo sgancia
    (i controlli vengono ricreati a ogni cambio di schermata)."""
    tid = var.trace_add("write", cb)

    def via(e):
        if e.widget is widget:
            try:
                var.trace_remove("write", tid)
            except (tk.TclError, ValueError):
                pass
    widget.bind("<Destroy>", via, add="+")


def icona_(master, tipo, colore, bg, lato=40, fondo=None):
    """Icone disegnate come forme (non simboli di testo): si vedono uguali
    su qualunque PC, anche se il carattere di sistema non ha quel simbolo."""
    lato = px(lato)
    c = tk.Canvas(master, width=lato, height=lato, bg=bg, highlightthickness=0, bd=0)
    if fondo:
        r = lato * 0.22
        _rett_tondo(c, 0, 0, lato, lato, r, fondo)
    s = lato / 40.0
    w = max(1.6, 2.6 * s)
    if tipo == "suono":
        pts = [(9, 20), (13, 20), (16, 11), (20, 29), (24, 15), (27, 24), (31, 20)]
        c.create_line(*[v * s for p in pts for v in p], fill=colore, width=w, capstyle="round", joinstyle="round")
    elif tipo == "ordine":
        c.create_text(20 * s, 20 * s, text="Aa", fill=colore, font=(F_UI, max(7, int(13 * s / S)), "bold"))   # i punti li scala già Tk
    elif tipo == "salute":
        c.create_line(20 * s, 11 * s, 20 * s, 29 * s, fill=colore, width=w * 1.5, capstyle="round")
        c.create_line(11 * s, 20 * s, 29 * s, 20 * s, fill=colore, width=w * 1.5, capstyle="round")
    elif tipo == "avvio":
        pts = [(22, 8), (12, 22), (19, 22), (17, 32), (28, 17), (21, 17), (23, 8)]
        c.create_polygon(*[v * s for p in pts for v in p], fill=colore, outline=colore, joinstyle="round")
    elif tipo == "casa":
        c.create_polygon(20 * s, 9 * s, 31 * s, 19 * s, 28 * s, 19 * s, 28 * s, 30 * s, 12 * s, 30 * s,
                         12 * s, 19 * s, 9 * s, 19 * s, fill=colore, outline=colore, joinstyle="round")
    elif tipo == "cartella":
        c.create_polygon(8 * s, 13 * s, 17 * s, 13 * s, 19 * s, 16 * s, 32 * s, 16 * s, 32 * s, 29 * s,
                         8 * s, 29 * s, fill=colore, outline=colore, joinstyle="round")
    elif tipo == "controllo":       # lente: controllo della libreria
        c.create_oval(10 * s, 10 * s, 25 * s, 25 * s, outline=colore, width=w)
        c.create_line(23.5 * s, 23.5 * s, 31 * s, 31 * s, fill=colore, width=w * 1.4, capstyle="round")
    elif tipo == "ok":
        c.create_oval(2 * s, 2 * s, 38 * s, 38 * s, fill=colore, outline=colore)
        c.create_line(12 * s, 21 * s, 18 * s, 27 * s, 29 * s, 14 * s, fill=SCURO, width=w * 1.3,
                      capstyle="round", joinstyle="round")
    # (1.1) icone dei controlli di Salute
    elif tipo == "c_cartella":      # cartella vuota (contorno)
        c.create_polygon(8 * s, 12 * s, 17 * s, 12 * s, 19.5 * s, 15 * s, 32 * s, 15 * s, 32 * s, 29 * s,
                         8 * s, 29 * s, fill="", outline=colore, width=w, joinstyle="round")
    elif tipo == "c_righello":      # righello: percorsi troppo lunghi
        c.create_rectangle(6 * s, 15 * s, 34 * s, 25 * s, outline=colore, width=w)
        for x in (11, 16, 21, 26, 31):
            c.create_line(x * s, 15 * s, x * s, (21 if x % 2 else 19) * s, fill=colore, width=w * 0.7)
    elif tipo == "c_nota":          # nota musicale: file lossy
        c.create_oval(10 * s, 23 * s, 18 * s, 30 * s, fill=colore, outline=colore)
        c.create_line(17.2 * s, 26 * s, 17.2 * s, 9 * s, 28 * s, 12 * s, 28 * s, 16 * s, 17.2 * s, 13 * s,
                      fill=colore, width=w, joinstyle="round")
    elif tipo == "c_tag":           # etichetta barrata: tag mancanti
        c.create_polygon(8 * s, 13 * s, 23 * s, 13 * s, 32 * s, 20 * s, 23 * s, 27 * s, 8 * s, 27 * s,
                         fill="", outline=colore, width=w, joinstyle="round")
        c.create_line(9 * s, 31 * s, 31 * s, 9 * s, fill=colore, width=w, capstyle="round")
    elif tipo == "c_avviso":        # triangolo: file rotti
        c.create_polygon(20 * s, 8 * s, 33 * s, 31 * s, 7 * s, 31 * s, fill="", outline=colore, width=w,
                         joinstyle="round")
        c.create_line(20 * s, 16 * s, 20 * s, 23 * s, fill=colore, width=w, capstyle="round")
        c.create_oval(18.6 * s, 26 * s, 21.4 * s, 28.8 * s, fill=colore, outline=colore)
    elif tipo == "c_doppi":         # due riquadri: doppioni
        c.create_rectangle(14 * s, 8 * s, 32 * s, 26 * s, outline=colore, width=w)
        c.create_rectangle(8 * s, 14 * s, 26 * s, 32 * s, outline=colore, width=w)
    elif tipo == "c_altop":         # altoparlante: falsi stereo
        c.create_polygon(8 * s, 16 * s, 13 * s, 16 * s, 20 * s, 10 * s, 20 * s, 30 * s, 13 * s, 24 * s,
                         8 * s, 24 * s, fill=colore, outline=colore, joinstyle="round")
        c.create_arc(18 * s, 13 * s, 30 * s, 27 * s, start=-45, extent=90, style="arc", outline=colore, width=w)
        c.create_arc(18 * s, 8 * s, 36 * s, 32 * s, start=-45, extent=90, style="arc", outline=colore, width=w)
    elif tipo == "c_onda":          # barre: falsi 24 bit
        for x, a in ((9, 5), (14, 10), (19, 14), (24, 8), (29, 11), (34, 4)):
            c.create_line((x - 2) * s, (20 - a) * s, (x - 2) * s, (20 + a) * s, fill=colore, width=w, capstyle="round")
    elif tipo == "punto":
        c.create_oval(lato * .25, lato * .25, lato * .75, lato * .75, fill=colore, outline=colore)
    elif tipo == "aiuto":           # cerchio con "?": Leggimi
        c.create_oval(7 * s, 7 * s, 33 * s, 33 * s, outline=colore, width=w)
        c.create_text(20 * s, 20.5 * s, text="?", fill=colore, font=(F_UI, max(6, int(11 * s / S)), "bold"))
    elif tipo == "libro":           # libro aperto: guida all'audio
        c.create_polygon(20 * s, 12 * s, 11 * s, 9 * s, 7 * s, 10 * s, 7 * s, 30 * s, 11 * s, 29 * s, 20 * s, 32 * s,
                         outline=colore, fill="", width=w, joinstyle="round")
        c.create_polygon(20 * s, 12 * s, 29 * s, 9 * s, 33 * s, 10 * s, 33 * s, 30 * s, 29 * s, 29 * s, 20 * s, 32 * s,
                         outline=colore, fill="", width=w, joinstyle="round")
    return c


def _rett_tondo(c, x0, y0, x1, y1, r, colore, contorno=None):
    """Rettangolo con angoli arrotondati su un Canvas."""
    pts = [x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r, x1, y1 - r, x1, y1,
           x1 - r, y1, x0 + r, y1, x0, y1, x0, y1 - r, x0, y0 + r, x0, y0]
    return c.create_polygon(pts, smooth=True, fill=colore, outline=contorno or colore)


def peso(b):
    """Byte in forma leggibile (come il Finder/Esplora file)."""
    b = float(b or 0)
    for u in ("B", "KB", "MB", "GB"):
        if b < 1000:
            return ("%.0f %s" if u in ("B", "KB") else "%.1f %s") % (b, u)
        b /= 1000
    return "%.2f TB" % b


def fuori_target(riga):
    """'DRY [norm] -9.3 LUFS, gain -6.70dB L=… : file' -> fuori target se il
    guadagno è di almeno 1 dB o serve la correzione L/R."""
    if " L=" in riga:
        return True
    i = riga.find("gain ")
    if i < 0:
        return True
    num = ""
    for ch in riga[i + 5:]:
        if ch in "-+.0123456789":
            num += ch
        else:
            break
    try:
        return abs(float(num)) >= 1.0
    except ValueError:
        return True


def _schiarisci(hexcol, f=0.12):
    h = hexcol.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    r, g, b = (min(255, int(c + (255 - c) * f)) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


class Suggerimento:
    """(1.1) Spiegazione che compare passando sopra un elemento (come sul Mac),
    così le Opzioni restano corte; il dettaglio è nelle guide."""

    def __init__(self, widgets, testo):
        self.testo, self.fin, self._id = testo, None, None
        for w in widgets:
            w.bind("<Enter>", self._entra, add="+")
            w.bind("<Leave>", self._esci, add="+")
            w.bind("<Button-1>", self._esci, add="+")

    def _entra(self, e):
        if not self.testo:
            return
        self._esci(e)
        self._id = e.widget.after(550, lambda: self._mostra(e.widget))

    def _mostra(self, w):
        if self.fin or not w.winfo_exists():
            return
        x, y = w.winfo_pointerx() + 14, w.winfo_pointery() + 18
        self.fin = tk.Toplevel(w)
        self.fin.wm_overrideredirect(True)
        self.fin.configure(bg=BORDER)
        tk.Label(self.fin, text=self.testo, bg=CARD_HI, fg=FG, font=font(9), justify="left",
                 wraplength=340, padx=8, pady=5).pack(padx=1, pady=1)
        self.fin.geometry(f"+{x}+{y}")

    def _esci(self, e=None):
        if self._id and e is not None:
            try:
                e.widget.after_cancel(self._id)
            except Exception:
                pass
        self._id = None
        if self.fin is not None:
            try:
                self.fin.destroy()
            except tk.TclError:
                pass
            self.fin = None


class Spunta(tk.Frame):
    """Casella con titolo e suggerimento, tutta cliccabile."""

    def __init__(self, master, var, titolo, hint="", badge=None, on_change=None, colore=None, wrap=560):
        super().__init__(master, bg=master["bg"], cursor="hand2")
        self.var, self.colore = var, colore or COL_SEZ or ACCENT
        # casella disegnata (non un simbolo di testo)
        self.icona = tk.Canvas(self, width=px(17), height=px(17), bg=self["bg"], highlightthickness=0, bd=0)
        self.icona.grid(row=0, column=0, rowspan=2, sticky="n", padx=(0, 10), pady=(2, 0))
        riga = tk.Frame(self, bg=self["bg"])
        riga.grid(row=0, column=1, sticky="w")
        self.nome = tk.Label(riga, text=titolo, bg=self["bg"], fg=MUTED, font=font(11))
        self.nome.pack(side="left")
        if badge:
            t, c = badge
            tk.Label(riga, text=t, bg=CARD_HI, fg=c, font=font(8, "bold"), padx=5).pack(side="left", padx=6)
        # (1.1) la spiegazione compare passandoci sopra, non sotto il titolo
        parti = [self, self.icona, riga] + list(riga.winfo_children())
        for w in parti:
            w.bind("<Button-1>", self._clic)
        self.sugg = Suggerimento(parti, hint)
        lega(self, var, lambda *a: self._disegna())
        self.on_change = on_change
        self.opz_tasto = self._clic      # (1.1) Invio
        self._disegna()

    def _clic(self, _e=None):
        self.var.set(not self.var.get())
        if self.on_change:
            self.on_change()

    def _disegna(self):
        on = bool(self.var.get())
        c = self.icona
        c.delete("all")
        if on:
            _rett_tondo(c, 1, 1, 16, 16, 4, self.colore)
            c.create_line(4.5, 9, 7.5, 12, 13, 5.5, fill=su_colore(self.colore), width=2.2 * S,
                          capstyle="round", joinstyle="round")
        else:
            _rett_tondo(c, 1, 1, 16, 16, 4, self["bg"], FAINT)
        if S != 1.0:
            c.scale("all", 0, 0, S, S)


class Segmenti(tk.Frame):
    """(1.1) Poche voci affiancate: quella scelta è piena del colore della sezione."""

    def __init__(self, master, var, opzioni, on_change=None, colore=None, colori=None):
        super().__init__(master, bg=BG, highlightthickness=1, highlightbackground=BORDER)
        self.var, self.voci, self.on_change = var, [], on_change
        self.nome = getattr(master, "nome", None)       # (1.1) il nome della riga, per la tastiera
        self.colore = colore or COL_SEZ or ACCENT
        self.colori = colori or {}          # colore di una voce in particolare (es. Sovrascrivi = rosso)
        self.opz_tasto = lambda: self.sposta(1, giro=True)      # (1.1) Invio: voce dopo
        for valore, testo in opzioni:
            lb = tk.Label(self, text=testo, bg=BG, fg=FG, font=font(10), padx=11, pady=3, cursor="hand2")
            lb.pack(side="left", padx=1, pady=1)
            lb.bind("<Button-1>", lambda e, v=valore: self._scegli(v))
            self.voci.append((valore, lb))
        lega(self, var, lambda *a: self._disegna())
        self._disegna()

    def _scegli(self, v):
        self.var.set(v)
        if self.on_change:
            self.on_change()

    def _uguale(self, valore, cur):
        return (valore == cur) or (isinstance(valore, (int, float)) and not isinstance(valore, bool)
                                   and isinstance(cur, (int, float)) and float(valore) == float(cur))

    def sposta(self, di, giro=False):
        """(1.1) Da tastiera: voce accanto; con giro, dopo l'ultima si torna alla prima."""
        cur = self.var.get()
        i = next((n for n, (v, _lb) in enumerate(self.voci) if self._uguale(v, cur)), None)
        if i is None:
            return
        j = (i + di) % len(self.voci) if giro else min(max(i + di, 0), len(self.voci) - 1)
        if j != i:
            self._scegli(self.voci[j][0])

    def _disegna(self):
        try:
            cur = self.var.get()
        except tk.TclError:
            return
        for valore, lb in self.voci:
            on = self._uguale(valore, cur)
            col = self.colori.get(valore, self.colore)
            lb.config(bg=col if on else BG, fg=su_colore(col) if on else FG,
                      font=font(10, "bold") if on else font(10))


class ComeFunziona(tk.Frame):
    """(1.1) "Come funziona", come il "Come si fa" di Teca: pochi passi numerati, ognuno
    in meno di un rigo. Si apre e si chiude; all'apertura è sempre chiuso."""
    stato = {}           # chiave → aperto (caricato e salvato dall'app)
    salva = None

    def __init__(self, master, chiave, righe, titolo, colore=None, aperto_di_base=False):
        super().__init__(master, bg=master["bg"])
        self.chiave, self.righe = chiave, righe
        self.colore = colore or COL_SEZ or ACCENT
        self.aperto = ComeFunziona.stato.get(chiave, aperto_di_base)
        self.testa = tk.Label(self, bg=self["bg"], fg=MUTED, font=font(10), cursor="hand2", anchor="w")
        self.testa.pack(anchor="w")
        self.testa.bind("<Button-1>", lambda e: self.cambia())
        self.testa.bind("<Enter>", lambda e: self.testa.config(fg=FG))
        self.testa.bind("<Leave>", lambda e: self.testa.config(fg=MUTED))
        self.titolo = titolo
        self.corpo = tk.Frame(self, bg=self["bg"])
        for i, s in enumerate(righe, 1):
            r = tk.Frame(self.corpo, bg=self["bg"])
            r.pack(anchor="w", fill="x", pady=1)
            n = tk.Canvas(r, width=px(17), height=px(17), bg=self["bg"], highlightthickness=0, bd=0)
            n.create_oval(0, 0, px(17) - 1, px(17) - 1, fill=self.colore, outline=self.colore)
            n.create_text(px(17) / 2, px(17) / 2, text=str(i), fill=su_colore(self.colore), font=font(8, "bold"))
            n.pack(side="left", padx=(0, 9))
            tk.Label(r, text=s, bg=self["bg"], fg=MUTED, font=font(10), anchor="w", justify="left").pack(
                side="left", fill="x")
        self._disegna()

    def cambia(self):
        self.aperto = not self.aperto
        ComeFunziona.stato[self.chiave] = self.aperto
        if ComeFunziona.salva:
            ComeFunziona.salva()
        self._disegna()

    def _disegna(self):
        self.testa.config(text=("▾  " if self.aperto else "▸  ") + self.titolo)
        if self.aperto:
            self.corpo.pack(anchor="w", fill="x", pady=(6, 2))
        else:
            self.corpo.pack_forget()


class Scelta(tk.Frame):
    """Gruppo di opzioni esclusive (radio) disegnato a mano."""

    def __init__(self, master, var, opzioni, on_change=None, orizzontale=False):
        super().__init__(master, bg=master["bg"])
        self.var, self.voci, self.on_change = var, [], on_change
        for valore, testo in opzioni:
            riga = tk.Frame(self, bg=self["bg"], cursor="hand2")
            riga.pack(side="left" if orizzontale else "top", anchor="w", padx=(0, 22) if orizzontale else 0, pady=2)
            pallino = tk.Canvas(riga, width=px(16), height=px(16), bg=self["bg"], highlightthickness=0, bd=0)
            pallino.pack(side="left", padx=(0, 7))
            lb = tk.Label(riga, text=testo, bg=self["bg"], fg=FG, font=font(11), anchor="w")
            lb.pack(side="left")
            for w in (riga, pallino, lb):
                w.bind("<Button-1>", lambda e, v=valore: self._scegli(v))
            self.voci.append((valore, pallino, lb))
        lega(self, var, lambda *a: self._disegna())
        self._disegna()

    def _scegli(self, v):
        if self.on_change and self.on_change(v) is False:
            return
        self.var.set(v)

    def _disegna(self):
        for valore, pallino, lb in self.voci:
            on = self.var.get() == valore
            pallino.delete("all")
            pallino.create_oval(1, 1, 15, 15, outline=ACCENT if on else FAINT, width=1.5 * S)
            if on:
                pallino.create_oval(4.5, 4.5, 11.5, 11.5, fill=ACCENT, outline=ACCENT)
            if S != 1.0:
                pallino.scale("all", 0, 0, S, S)
            lb.config(fg=FG if on else MUTED)


class Cursore(tk.Frame):
    """Slider con nome, valore e suggerimento. (1.1) Nome a sinistra, come le altre righe delle Opzioni."""

    def __init__(self, master, var, nome, da, a, passo, fmt, hint="", on_change=None):
        super().__init__(master, bg=master["bg"])
        self.columnconfigure(1, weight=1)
        self.nome = tk.Label(self, text=nome, bg=self["bg"], fg=MUTED, font=serif(13), anchor="w")
        self.nome.grid(row=0, column=0, sticky="w")
        self.columnconfigure(0, minsize=px(200))
        self.val = tk.Label(self, bg=self["bg"], fg=testo_sez(COL_SEZ or ACCENT), font=font(11, "bold", F_MONO),
                            width=10, anchor="e")
        self.val.grid(row=0, column=2, sticky="e")
        self.fmt, self.var, self.passo, self.da, self.a = fmt, var, passo, da, a
        self.opz_tasto = lambda: None
        self.intero = isinstance(var, tk.IntVar)
        # il cursore lavora su una copia interna e scrive valori "a scatti"
        self.sv = tk.DoubleVar(value=float(var.get()))
        s = ttk.Scale(self, from_=da, to=a, orient="horizontal", variable=self.sv,
                      style="D.Horizontal.TScale", command=self._mosso)
        s.grid(row=0, column=1, sticky="ew", padx=(0, 8))
        if hint:
            tk.Label(self, text=hint, bg=self["bg"], fg=FAINT, font=font(9), justify="left",
                     wraplength=400).grid(row=1, column=1, columnspan=2, sticky="w", pady=(2, 0))
        lega(self, var, lambda *a: self._aggiorna(on_change))
        self._aggiorna(None)

    def sposta(self, di):
        """(1.1) Da tastiera: uno scatto a sinistra o a destra."""
        self.sv.set(min(max(float(self.var.get()) + di * self.passo, self.da), self.a))
        self._mosso(None)

    def _mosso(self, _v):
        v = round((self.sv.get() - self.da) / self.passo) * self.passo + self.da
        v = int(round(v)) if self.intero else round(v, 2)
        try:
            if float(self.var.get()) != float(v):
                self.var.set(v)
        except (tk.TclError, ValueError):
            self.var.set(v)

    def _aggiorna(self, cb):
        try:
            v = float(self.var.get())
        except (tk.TclError, ValueError):
            return
        self.val.config(text=self.fmt % v)
        if abs(self.sv.get() - v) > self.passo / 2:   # cambio da preset: sposto il cursore
            self.sv.set(v)
        if cb:
            cb()


# ════════════════════════════════════════════════════════════════════════════
class FonoCleaner(tk.Tk):
    HOME_DEST = ("salute", "ordine", "suono", "avvio")     # (1.1) l'ordine consigliato

    def __init__(self):
        super().__init__()
        scegli_serif(self)
        self.L = L(lingua_iniziale())
        self.q = queue.Queue()
        self.runner = Runner(self.q)
        self.boot_runner = Runner(self.q)
        self.preview_runner = Runner(self.q)
        self.ctl_runner = Runner(self.q)
        self.store = PresetStore()

        # stato
        self.schermata = "home"
        self.home_sel = 0
        self._invio_giu, self._invio_t, self._invio_id = False, 0.0, None
        self._da_tastiera = False
        self._righe, self._contorno = [], []
        self.fuoco = None            # (1.1) tastiera nelle sezioni: posizione dell'elemento scelto
        self.folder = None
        self.tools = {"ffmpeg": "", "ffprobe": "", "sox": ""}
        self.py_ok = False
        self.boot_running = True
        self.boot_msg = ""
        self.running = False
        self.is_dry = False
        self.op = None             # operazione che ha prodotto il registro
        self.log_lines = []
        self.fails = []
        self.done = self.total = 0
        self.cnt = {}
        self.eta = ""
        self.stima = StimaTempo()
        self.start_t = 0.0
        self.finished = False
        self.paused = False
        self.control_dir = None
        self.coppie = []
        self.rotti = []
        self.bloccate = []
        self.esito = None            # (1.1) cartella creata dall'ultima operazione di Suono, e testo del pulsante
        # Avvio veloce
        self.avvio_calcolo = False
        self.avvio_in_corso = False
        self.avvio_annullato = False
        self.avvio_copia = tk.BooleanVar(value=True)
        self.avvio_info = {}
        self.dialogo_aperto = False
        # Controllo libreria
        self.ctl_mostra_mono = False
        self.ctl_mostra_lunghi = False
        self.ctl_sezioni_aperte = set()      # Salute › Resoconto: sezioni aperte
        self.ctl_mostra_spazio = False       # Salute › Dove va lo spazio (chiuso di base)
        self.ctl_mostra_bins = False         # Salute › Quarantene e copie
        self.rip_esito = None                # Riparazioni: ultimo esito
        self.rip_in_corso = False
        self.traktor_trovati = None        # Riparazioni: WAV con dati Traktor (None = non cercati)
        self.traktor_in_corso = False
        self.ctl_running = False
        self.ctl_annullato = False
        self.ctl_fase = ""
        self.ctl_fasi = {}
        self.ctl_prog = 0.0
        self.ctl_dati = None
        self.ctl_msg = ""
        self.ctl_ignorati = carica_ignorati()

        # variabili delle impostazioni (= il preset)
        self.v = {}
        for k, d in PRESET_DEFAULT.items():
            if isinstance(d, bool):
                self.v[k] = tk.BooleanVar(value=d)
            elif isinstance(d, float):
                self.v[k] = tk.DoubleVar(value=d)
            elif isinstance(d, int):
                self.v[k] = tk.IntVar(value=d)
            else:
                self.v[k] = tk.StringVar(value=d)
        # spuntare o togliere una voce di Pulizia/Rinomina accende o spegne il pulsante
        for k in ("pulDotUnderscore", "pulDsStore", "pulNonAudio", "pulCustom", "renSpeciali", "renBackslash",
                  "renUnderscore", "renSpazi", "renMarcatori", "renVirgola", "renCapCartelle", "renCapFile",
                  "tagPulisci", "tagMaiuscole", "tagCommenti"):
            self.v[k].trace_add("write", lambda *a: self.after_idle(self.aggiorna_stato))
        # le voci "tieni anche…" dei Tag si vedono solo con "Tieni solo i tag standard"
        self.v["tagPulisci"].trace_add("write", lambda *a: self.after_idle(self._mostra_tag_extra))
        # le spunte del Controllo stanno nel preset
        self.ctl_loud, self.ctl_rotti = self.v["ctlLoud"], self.v["ctlRotti"]
        self.ctl_dop, self.ctl_mono = self.v["ctlDop"], self.v["ctlMono"]
        self.ctl_f24 = self.v["ctlF24"]
        cores = os.cpu_count() or 4
        self.cores = cores
        self.jobs = tk.IntVar(value=max(2, min(8, cores // 2)))
        self.rs_jobs = tk.IntVar(value=max(2, min(6, cores // 2)))
        self.ctl_jobs = tk.IntVar(value=max(2, min(8, cores // 2)))     # Salute › file rotti, come Normalizza

        self.presets = self.store.carica()
        self.preset_id = "standard"
        self.modificato = False
        ultimo = self.store.ultimo()
        p = next((p for p in self.presets if p["id"] == ultimo), self.presets[0])
        self.applica_preset(p)
        for var in self.v.values():
            var.trace_add("write", lambda *a: self.controlla_modifiche())
        for k in ("resampleTarget", "convFormato", "convBits"):
            self.v[k].trace_add("write", lambda *a: self._hint_freq())
        self.v["pulCancella"].trace_add("write", lambda *a: self._hint_pulizia())
        self.v["lrEnabled"].trace_add("write", lambda *a: self._hint_lr())

        self.title(f"FonoCleaner {APP_VERSION}")
        try:
            self.tk.call("tk", "scaling", S * 96 / 72)    # caratteri alla stessa scala delle misure
        except tk.TclError:
            pass
        imposta_tema(self._leggi_tema())
        self.geometry(f"{px(980)}x{px(780)}")
        self.minsize(px(900), px(600))
        self.bind("<Configure>", self._ridimensiona)      # (1.1) caratteri in proporzione alla finestra
        self.configure(bg=BG)
        try:
            ico = base_path() / "icona.ico"
            if ico.exists():
                self.iconbitmap(str(ico))
        except Exception:
            pass
        self._stile()
        self._testi_aiuto()
        self.costruisci()
        self.bind_all("<KeyPress>", self._tasto, add="+")
        self.bind_all("<KeyRelease>", self._tasto_su, add="+")
        self.bind_all("<ButtonPress-1>", self._clic_mouse, add="+")
        self.after(60, self._svuota_coda)
        self.after(200, self._boot)
        self.protocol("WM_DELETE_WINDOW", self.esci)

    # ── stile ttk (solo barra di avanzamento) ───────────────────────────────
    def _stile(self):
        s = ttk.Style(self)
        try:
            s.theme_use("clam")
        except tk.TclError:
            pass
        s.configure("D.Horizontal.TProgressbar", background=ACCENT, troughcolor=CARD_HI,
                    bordercolor=CARD, lightcolor=ACCENT, darkcolor=ACCENT, thickness=px(8))
        # cursori: manopola teal su binario scuro
        s.configure("D.Horizontal.TScale", background=ACCENT, troughcolor=CARD_HI,
                    bordercolor=CARD, lightcolor=ACCENT, darkcolor=ACCENT, sliderlength=px(16),
                    sliderthickness=px(16), troughrelief="flat", gripcount=0)
        s.map("D.Horizontal.TScale", background=[("active", _schiarisci(ACCENT, .2))])

    # ════════════════════════════════════════════════════════════════════════
    #  costruzione (rifatta da capo quando cambia lingua)
    # ════════════════════════════════════════════════════════════════════════
    def costruisci(self):
        self.ctl_msg = ""        # messaggio del Controllo: era nella lingua di prima
        for w in self.winfo_children():
            if not isinstance(w, tk.Toplevel):
                w.destroy()
        self.slot = {}
        self.wid = {}
        self._header()
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=22)
        self._statusbar()
        self._area_scorrevole()
        self.mostra()

    def _header(self):
        h = tk.Frame(self, bg=BG)
        h.pack(fill="x", padx=22, pady=(16, 12))
        # logo = la stessa immagine dell'icona dell'app (logo.png accanto a icona.ico)
        try:
            self._logo_img = tk.PhotoImage(file=str(logo_file()))
            tk.Label(h, image=self._logo_img, bg=BG, bd=0).pack(side="left")
        except Exception:
            # ripiego: le stesse barre verdi su fondo scuro, disegnate
            logo = tk.Canvas(h, width=46, height=46, bg=BG, highlightthickness=0)
            logo.pack(side="left")
            _rett_tondo(logo, 1, 1, 45, 45, 10, CARD, BORDER)
            for i in range(13):
                x = 11 + i * 2.5
                alt = 15 * (1 - ((i - 6) / 7) ** 2)
                logo.create_line(x, 29 - alt, x, 29 + alt, fill=ACCENT, width=1.4)
            for x in range(10, 43, 4):
                logo.create_line(x, 10, x + 2, 10, fill=MUTED)
        box = tk.Frame(h, bg=BG)
        box.pack(side="left", padx=13)
        riga = tk.Frame(box, bg=BG)
        riga.pack(anchor="w")
        tk.Label(riga, text="FonoCleaner", bg=BG, fg=FG, font=serif(24)).pack(side="left")
        tk.Label(riga, text=APP_VERSION, bg=BG, fg=MUTED, font=serif(13, "italic")).pack(side="left", padx=(9, 0), pady=(9, 0))
        # (1.1) la sezione aperta sta sulla riga del logo (la riempie mostra())
        self.hdr_sez = tk.Frame(h, bg=BG)
        self.hdr_sez.pack(side="left", padx=(6, 0))

        # chip lingua
        lingua = tk.Menubutton(h, text=(("IT" if self.L.lang == "it" else "EN") + "  ▾"),
                               bg=CARD, fg=FG, activebackground=CARD_HI, activeforeground=FG,
                               font=font(11, "bold"), relief="flat", padx=11, pady=8, cursor="hand2",
                               highlightthickness=1, highlightbackground=BORDER)
        m = tk.Menu(lingua, tearoff=0, bg=CARD, fg=FG, activebackground=BLU, activeforeground="white")
        m.add_command(label="Italiano", command=lambda: self.cambia_lingua("it"))
        m.add_command(label="English", command=lambda: self.cambia_lingua("en"))
        m.add_separator()
        m.add_command(label=self.L("about.menu"), command=self.informazioni)
        lingua.config(menu=m)
        lingua.pack(side="right")

        # chip preset
        self.preset_btn = tk.Menubutton(h, bg=CARD, fg=FG, activebackground=CARD_HI, activeforeground=FG,
                                        font=font(11, "bold"), relief="flat", padx=13, pady=8,
                                        cursor="hand2", highlightthickness=1, highlightbackground=BORDER,
                                        justify="left")
        self.preset_btn.pack(side="right", padx=10)
        self.preset_menu = tk.Menu(self.preset_btn, tearoff=0, bg=CARD, fg=FG,
                                   activebackground=BLU, activeforeground="white",
                                   postcommand=self._riempi_menu_preset)
        self.preset_btn.config(menu=self.preset_menu)
        self._aggiorna_chip_preset()
        # (1.1) pulsante Home, accanto al preset (lo riempie mostra())
        self.hdr_home = tk.Frame(h, bg=BG)
        self.hdr_home.pack(side="right")

    def _aggiorna_chip_preset(self):
        if not hasattr(self, "preset_btn") or not self.preset_btn.winfo_exists():
            return
        p = self.preset_attivo()
        segno = "  ●" if self.modificato else ""
        self.preset_btn.config(text=f"{self.L('preset.label').upper()}:  {p['nome']}{segno}  ▾",
                               fg=AMBRA if self.modificato else FG)

    def _riempi_menu_preset(self):
        m = self.preset_menu
        m.delete(0, "end")
        for p in self.presets:
            m.add_command(label=("✓  " if p["id"] == self.preset_id else "     ") + p["nome"],
                          command=lambda p=p: self.scegli_preset(p))
        m.add_separator()
        m.add_command(label=self.L("preset.nuovo") + "…", command=self.nuovo_preset)
        att = self.preset_attivo()
        if self.modificato and not att.get("builtin"):
            m.add_command(label=self.L("preset.salva"), command=self.salva_preset)
        if self.modificato:
            m.add_command(label=self.L("preset.salvaNuovo") + "…", command=self.nuovo_preset)
        if not att.get("builtin"):
            m.add_separator()
            m.add_command(label=f"{self.L('preset.elimina')} “{att['nome']}”", command=self.elimina_preset)

    def _statusbar(self):
        sb = tk.Frame(self, bg=BG2)
        sb.pack(side="bottom", fill="x")
        # guide (HTML dentro l'exe, bilingui): si aprono nel browser
        for i, (tipo, file, chiave) in enumerate((("aiuto", "Readme EN-ITA.html", "guida.leggimi"),
                                                   ("libro", "Guide EN-ITA.html", "guida.audio"))):
            ic = icona_(sb, tipo, FAINT, BG2, 18)
            ic.config(cursor="hand2")
            ic.pack(side="left", padx=((18 if i == 0 else 2), 0), pady=4)
            ic.bind("<Button-1>", lambda e, f=file: apri_in_esplora(base_path() / f))
            ic.bind("<Enter>", lambda e, k=chiave: self.status_lbl.config(text=self.L(k)))
            ic.bind("<Leave>", lambda e: self._aggiorna_status())
        self.status_dot = tk.Canvas(sb, width=px(10), height=px(10), bg=BG2, highlightthickness=0)
        self.status_dot.pack(side="left", padx=(12, 7), pady=8)
        self.status_lbl = tk.Label(sb, bg=BG2, fg=MUTED, font=font(10))
        self.status_lbl.pack(side="left")
        # tema: Dark · Light (quello attivo è evidenziato), a destra nella stessa riga
        sel = tk.Frame(sb, bg=CARD_HI, padx=2, pady=2)
        sel.pack(side="right", padx=(10, 22), pady=4)
        for nome, chiaro in (("☾ Dark", False), ("☀ Light", True)):
            attivo = (TEMA == "chiaro") == chiaro
            b = tk.Label(sel, text=nome, bg=BG2 if attivo else CARD_HI, fg=FG if attivo else FAINT,
                         font=font(9, "bold" if attivo else "normal"), padx=8, pady=1,
                         cursor="arrow" if attivo else "hand2")
            b.pack(side="left")
            if not attivo:
                b.bind("<Button-1>", lambda e: self.cambia_tema())
        tk.Label(sb, text="ffmpeg · sox · mutagen", bg=BG2, fg=FAINT, font=font(9)).pack(side="right", padx=(22, 0))
        self._aggiorna_status()

    def _aggiorna_status(self):
        if not hasattr(self, "status_lbl") or not self.status_lbl.winfo_exists():
            return
        if self.boot_running:
            col, txt = AMBRA, self.boot_msg or self.L("env.preparing")
        elif not self.env_ok():
            col, txt = ROSSO, self.L("tools.missing")
        else:
            col, txt = ACCENT, self.L("status.ready") + (" " + self.L("status.busy") if self.running else "")
        self.status_dot.delete("all")
        self.status_dot.create_oval(px(1), px(1), px(9), px(9), fill=col, outline=col)
        self.status_lbl.config(text=txt)

    def _area_scorrevole(self):
        wrap = tk.Frame(self, bg=BG)
        wrap.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(wrap, bg=BG, highlightthickness=0, bd=0)
        sb = tk.Scrollbar(wrap, orient="vertical", command=self.canvas.yview, width=12,
                          bg=BG, troughcolor=BG, activebackground=CARD_HI, relief="flat", bd=0)
        self.canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.body = tk.Frame(self.canvas, bg=BG)
        self._body_id = self.canvas.create_window(0, 0, window=self.body, anchor="nw")
        self.body.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(self._body_id, width=e.width))
        # rotellina: scorrimento morbido
        self.bind_all("<MouseWheel>", self._rotella, add="+")
        self.bind_all("<Button-4>", lambda e: self._scorri(-1), add="+")
        self.bind_all("<Button-5>", lambda e: self._scorri(1), add="+")

    def _rotella(self, e):
        if self.dialogo_aperto:
            return
        w = e.widget
        if isinstance(w, tk.Text):   # il registro scorre da solo
            return
        self._scorri(-1 if e.delta > 0 else 1, passi=max(1, abs(int(e.delta)) // 120))

    def _scorri(self, verso, passi=1):
        if self.dialogo_aperto:
            return
        self.canvas.yview_scroll(verso * 2 * passi, "units")

    # ════════════════════════════════════════════════════════════════════════
    #  schermate
    # ════════════════════════════════════════════════════════════════════════
    def mostra(self):
        for w in self.body.winfo_children():
            w.destroy()
        self.slot = {}
        self.wid = {}
        self._intestazione_sezione()
        inner = tk.Frame(self.body, bg=BG)
        inner.pack(fill="both", expand=True, padx=22, pady=18)
        self.inner = inner
        self._colonna()
        if self.schermata == "home":
            self._home(inner)
        else:
            if self._serve_env() and (self.boot_running or not self._env_per_schermata()):
                self._banner_env(inner)
            self._cartella(inner)
            getattr(self, "_p_" + self.schermata)(inner)
        self.canvas.yview_moveto(0)
        self.aggiorna_stato()
        if self.fuoco is not None:
            self.after_idle(self._mostra_fuoco)

    # ── tastiera nelle sezioni (1.1) ─────────────────────────────────────────
    def _voci_tasti(self):
        """I pulsanti della pagina, nell'ordine in cui si leggono: (widget, attivo, comando).
        Contano Bottone e gli elementi con l'attributo "tasto" (riquadri di Salute, "ignora")."""
        voci = []

        def cerca(w):
            for x in w.winfo_children():
                if not x.winfo_ismapped():
                    continue
                if isinstance(x, Bottone):
                    voci.append((x, x.attivo and x.comando is not None, x.comando))
                elif getattr(x, "tasto", None):
                    voci.append((x, True, x.tasto))
                else:
                    cerca(x)
        if self.schermata != "home" and getattr(self, "inner", None) and self.inner.winfo_exists():
            self.update_idletasks()
            cerca(self.inner)

        self._righe = self._in_righe(voci)
        voci = [v for g in self._righe for v in g]
        # si parte dal pulsante della cartella, ovunque si trovi nella riga
        if self.fuoco == "scegli":
            sc = self.wid.get("scegli")
            self.fuoco = next((i for i, v in enumerate(voci) if v[0] is sc), 0)
        return voci

    @staticmethod
    def _in_righe(voci):
        """Riga per riga dall'alto in basso, in ogni riga da sinistra a destra."""
        def alto(v):
            return v[0].winfo_rooty() + v[0].winfo_height() // 2
        righe = []
        for v in sorted(voci, key=alto):
            if righe and abs(alto(v) - alto(righe[-1][-1])) <= px(12):
                righe[-1].append(v)
            else:
                righe.append([v])
        return [sorted(g, key=lambda v: v[0].winfo_rootx()) for g in righe]

    @staticmethod
    def _vicino(righe, w, dx, dy):
        """Elemento raggiunto con una freccia, saltando quelli spenti: ← → restano nella riga,
        ↑ ↓ vanno alla riga accanto, sull'elemento più vicino in orizzontale. None se non c'è."""
        def centro(v):
            return v[0].winfo_rootx() + v[0].winfo_width() // 2
        qui = next(((r, k) for r, g in enumerate(righe) for k, v in enumerate(g) if v[0] is w), None)
        if qui is None:
            return next((v for g in righe for v in g if v[1]), None)      # niente di scelto: il primo
        r, k = qui
        if dx:
            g = righe[r]
            return next((g[i] for i in range(k + dx, len(g) if dx > 0 else -1, dx) if g[i][1]), None)
        x = centro(righe[r][k])
        for i in range(r + dy, len(righe) if dy > 0 else -1, dy):
            accese = [v for v in righe[i] if v[1]]
            if accese:
                return min(accese, key=lambda v: abs(centro(v) - x))
        return None

    def _contorna(self, w):
        """Il contorno chiaro dell'elemento scelto."""
        for lato in (dict(relx=0, rely=0, relwidth=1, height=2), dict(relx=0, rely=1, relwidth=1, height=2, anchor="sw"),
                     dict(relx=0, rely=0, relheight=1, width=2), dict(relx=1, rely=0, relheight=1, width=2, anchor="ne")):
            b = tk.Frame(w.master, bg=FG)
            b.place(in_=w, bordermode="outside", **lato)
            b.lift()
            self._contorno.append(b)

    def _togli_contorno(self):
        for b in getattr(self, "_contorno", []):
            try:
                b.destroy()
            except tk.TclError:
                pass
        self._contorno = []

    def _mostra_fuoco(self):
        """Contorna l'elemento scelto e lo porta in vista."""
        self._togli_contorno()
        voci = self._voci_tasti()
        if self.fuoco is None or not voci:
            return
        self.fuoco = min(self.fuoco, len(voci) - 1)
        w = voci[self.fuoco][0]
        self._contorna(w)
        # in vista
        alto = w.winfo_rooty() - self.body.winfo_rooty()
        basso = alto + w.winfo_height()
        tot, vis = max(1, self.body.winfo_height()), self.canvas.winfo_height()
        su = self.canvas.canvasy(0)
        m = px(24)
        if alto - m < su:
            self.canvas.yview_moveto(max(0, alto - m) / tot)
        elif basso + m > su + vis:
            self.canvas.yview_moveto((basso + m - vis) / tot)

    def _sposta_fuoco(self, dx, dy):
        """Falso se in quella direzione non c'è altro (su e giù: allora la pagina scorre)."""
        if self.fuoco is None and self._voci_tasti():
            self.fuoco = "scegli"              # niente di scelto: si parte dalla cartella
            self._mostra_fuoco()
            return True
        voci = self._voci_tasti()
        qui = voci[min(self.fuoco, len(voci) - 1)][0] if voci and self.fuoco is not None else None
        n = self._vicino(self._righe, qui, dx, dy)
        if n is None:
            return False
        self.fuoco = next(i for i, v in enumerate(voci) if v[0] is n[0])
        self._mostra_fuoco()
        return True

    @property
    def col_sez(self):
        """(1.1) Il colore della sezione aperta (come in Teca): pulsanti, numeri, scelte e spunte."""
        return {"suono": S_SUONO, "ordine": S_ORDINE, "salute": S_SALUTE, "avvio": S_AVVIO}.get(self.schermata, ACCENT)

    def _colonna(self):
        """(1.1) Colonna centrata e non più larga di così, come in Teca; il cursore e le scelte
        prendono il colore della sezione."""
        global COL_SEZ
        COL_SEZ = self.col_sez
        try:
            s = ttk.Style(self)
            s.configure("D.Horizontal.TScale", background=COL_SEZ)
            s.map("D.Horizontal.TScale", background=[("active", _schiarisci(COL_SEZ, .2))])
        except tk.TclError:
            pass
        inner = getattr(self, "inner", None)
        if inner is not None and inner.winfo_exists():
            w = self.canvas.winfo_width() if self.canvas.winfo_width() > 50 else self.winfo_width()
            pad = max(22, int((w / S - 860) / 2))        # w è in pixel veri, il margine lo scala Tk
            inner.pack_configure(padx=pad)

    def _testi_aiuto(self):
        """(1.1) I "Come funziona" sono chiusi a ogni avvio e a ogni cambio di schermata:
        lo stato vale solo finché resti nella stessa schermata (che si ridisegna spesso)."""
        ComeFunziona.stato = {}
        ComeFunziona.salva = None

    def _aiuto(self, f, chiave, aperto=False):
        """(1.1) Il "Come funziona" di uno strumento: passi brevi, si apre e si chiude."""
        cf = ComeFunziona(f, chiave, _passi(chiave, self.L.lang), self.L("ui.comefunziona"),
                          colore=self.col_sez, aperto_di_base=aperto)
        cf.pack(anchor="w", fill="x", pady=(2, 8))
        return cf

    def _intestazione_sezione(self):
        """(1.1) Titolo della sezione e pulsante Home sulla riga del logo."""
        for fr in (getattr(self, "hdr_sez", None), getattr(self, "hdr_home", None)):
            if fr is not None and fr.winfo_exists():
                for w in fr.winfo_children():
                    w.destroy()
        sez = {"suono": ("sez.suono", "suono", S_SUONO), "ordine": ("sez.ordine", "ordine", S_ORDINE),
               "salute": ("sez.salute", "salute", S_SALUTE), "avvio": ("sez.avvio", "avvio", S_AVVIO)}.get(self.schermata)
        if not sez or not getattr(self, "hdr_sez", None):
            return
        tk.Frame(self.hdr_sez, bg=BORDER, width=1, height=px(30)).pack(side="left", padx=(2, 12))
        icona_(self.hdr_sez, sez[1], "#ffffff", BG, 26, fondo=sez[2]).pack(side="left")
        tk.Label(self.hdr_sez, text=self.L(sez[0]), bg=BG, fg=FG, font=serif(19)).pack(side="left", padx=(8, 4))
        self._riga_home(self.hdr_home)
        # il pulsante Home ha la precedenza: se manca spazio si stringe il titolo
        self.hdr_sez.pack_forget()
        self.hdr_sez.pack(side="left", padx=(6, 0), fill="x", expand=True)

    def _ridimensiona(self, e):
        """(1.1) Caratteri in proporzione alla finestra, come in Teca (entro un minimo
        e un massimo). Ridisegno solo a lavoro fermo e senza finestre aperte."""
        if e.widget is not self:
            return
        if getattr(self, "_rid_id", None):
            self.after_cancel(self._rid_id)
        self._rid_id = self.after(300, self._applica_scala)

    def _applica_scala(self):
        global K
        self._rid_id = None
        w, h = self.winfo_width(), self.winfo_height()
        if w < 50 or h < 50:
            return
        k = min(max(min(w / px(1100), h / px(760)), 0.85), 1.1)
        k = round(k * 20) / 20
        self._colonna()
        if abs(k - K) < 0.01:
            return
        K = k
        if self.schermata == "home" and not getattr(self, "dialogo_aperto", False):
            self.mostra()

    def apri_guida(self, file, ancora):
        """Apre la guida al paragrafo giusto, nella lingua dell'app. Il browser perde
        il "#paragrafo" aprendo un file, quindi passo da una pagina ponte."""
        p = base_path() / file
        dest = p.as_uri() + "#" + ("en-" if self.L.lang == "en" else "it-") + ancora
        try:
            ponte = Path(tempfile.gettempdir()) / "fonocleaner-guida.html"
            ponte.write_text('<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" '
                             f'content="0; url={dest}"><a href="{dest}">FonoCleaner</a>', encoding="utf-8")
            apri_in_esplora(ponte)
        except OSError:
            apri_in_esplora(p)

    def vai(self, dove):
        if dove != self.schermata:
            self.fuoco = None
            self._togli_contorno()
            ComeFunziona.stato = {}          # (1.1) cambiando schermata i "Come funziona" si richiudono
        self.schermata = dove
        self.mostra()

    # ── home ────────────────────────────────────────────────────────────────
    def _home(self, f):
        # (1.1) riquadri come nella Panoramica di Teca, due per riga; sotto, come si usa l'app
        voci = [
            ("salute", "salute", S_SALUTE, "sez.salute", "sez.salute.sub"),
            ("ordine", "ordine", S_ORDINE, "sez.ordine", "sez.ordine.sub"),
            ("suono", "suono", S_SUONO, "sez.suono", "sez.suono.sub"),
            ("avvio", "avvio", S_AVVIO, "sez.avvio", "sez.avvio.sub"),
        ]
        self.home_cols = 2
        largo = px(int(640 * K))
        contenitore = tk.Frame(f, bg=BG)
        contenitore.pack(fill="x", pady=(10, 0))
        colonna = tk.Frame(contenitore, bg=BG)
        colonna.pack(anchor="center")
        griglia = tk.Frame(colonna, bg=BG)
        griglia.pack(anchor="w")
        for c in range(2):
            griglia.columnconfigure(c, weight=1, uniform="h", minsize=largo // 2)
        self.home_righe = []
        for i, (dest, ic, col, tt, s) in enumerate(voci):
            self.home_righe.append(self._riga_home_voce(griglia, i, 2, dest, ic, col, self.L(tt), self.L(s)))
        aiuto = tk.Frame(colonna, bg=BG)
        aiuto.pack(anchor="w", fill="x", padx=8, pady=(12, 0))
        ComeFunziona(aiuto, "home", _passi("home", self.L.lang), self.L("ui.comefunziona"),
                     colore=ACCENT).pack(anchor="w")
        self._evidenzia_home()

    def _riga_home_voce(self, f, idx, cols, dest, icona, col, titolo, sotto):
        fr = tk.Frame(f, bg=CARD, cursor="hand2", highlightthickness=max(1, int(round(S))), highlightbackground=BORDER)
        fr.grid(row=idx // cols, column=idx % cols, sticky="nsew", padx=int(6 * K), pady=int(6 * K))
        dentro = tk.Frame(fr, bg=CARD)
        dentro.pack(fill="both", expand=True, padx=int(13 * K), pady=int(12 * K))
        ic = icona_(dentro, icona, "#ffffff", CARD, int(30 * K), fondo=col)
        ic.pack(anchor="w")
        tk.Frame(dentro, bg=CARD, height=px(int(8 * K))).pack()
        tx = tk.Frame(dentro, bg=CARD)
        tx.pack(anchor="w", fill="x")
        tk.Label(tx, text=titolo, bg=CARD, fg=FG, font=serif(12.4 * K)).pack(anchor="w")
        tk.Label(tx, text=sotto, bg=CARD, fg=MUTED, font=font(9.6 * K), justify="left",
                 wraplength=int(260 * K)).pack(anchor="w", pady=(1, 0))
        for w in [fr, dentro, ic, tx] + list(tx.winfo_children()) + list(dentro.winfo_children()):
            w.bind("<Button-1>", lambda e, d=dest, i=idx: (setattr(self, "home_sel", i), self.vai(d)))
            w.bind("<Enter>", lambda e, i=idx: self._seleziona_home(i))
        return fr, col

    def _seleziona_home(self, i):
        self.home_sel = i
        self._evidenzia_home()

    def _evidenzia_home(self):
        if self.schermata != "home":
            return
        for i, (fr, col) in enumerate(getattr(self, "home_righe", [])):
            if fr.winfo_exists():
                fr.config(highlightbackground=(col if col != SCURO else FG) if i == self.home_sel else BORDER)

    # ── pezzi comuni dei pannelli ──────────────────────────────────────────
    def _riga_home(self, f):
        b = tk.Frame(f, bg=CARD, cursor="hand2", highlightthickness=1, highlightbackground=BORDER)
        b.pack(side="right")
        ic = icona_(b, "casa", FG, CARD, 22)
        ic.pack(side="left", padx=(8, 0), pady=6)
        tx = tk.Label(b, text=self.L("home.back"), bg=CARD, fg=FG, font=font(11, "bold"), padx=6)
        tx.pack(side="left", padx=(0, 4))
        for w in (b, ic, tx):     # tutta l'area è cliccabile, non solo il testo
            w.bind("<Button-1>", lambda e: self.vai("home"))
            w.bind("<Enter>", lambda e: [x.config(bg=CARD_HI) for x in (b, ic, tx)])
            w.bind("<Leave>", lambda e: [x.config(bg=CARD) for x in (b, ic, tx)])

    # ── strumenti (1.1): nome, cosa fa, "Come funziona", Opzioni; i pulsanti dentro ──
    def _strumento(self, f, titolo, sotto, guida, opzioni=None, pady=8):
        c = self._card(f, pady=pady)
        top = tk.Frame(c, bg=CARD)
        top.pack(fill="x", pady=(0, 6))
        sx = tk.Frame(top, bg=CARD)
        sx.pack(side="left", fill="x", expand=True)
        tk.Label(sx, text=titolo, bg=CARD, fg=FG, font=serif(13.6)).pack(anchor="w")
        tk.Label(sx, text=sotto, bg=CARD, fg=MUTED, font=font(10), justify="left",
                 wraplength=640).pack(anchor="w", pady=(2, 0))
        if opzioni:
            b = Bottone(top, self.L("ui.opzioni"), opzioni, colore=self.col_sez, pieno=False, piccolo=True)
            b.pack(side="right", anchor="n")
            self.wid.setdefault("opz_btn", []).append(b)
        self._aiuto(c, guida)
        return c

    def _link_guida(self, f, testo, file, ancora, bg):
        l = tk.Label(f, text="ⓘ  " + testo, bg=bg, fg=FAINT, font=font(10), cursor="hand2")
        l.pack(anchor="w")
        l.bind("<Button-1>", lambda e: self.apri_guida(file, ancora))
        l.bind("<Enter>", lambda e: l.config(fg=FG))
        l.bind("<Leave>", lambda e: l.config(fg=FAINT))
        return l

    def _opzioni(self, titolo, costruisci, valori=None):
        """(1.1) Le opzioni di uno strumento, in una finestra a parte."""
        if getattr(self, "dialogo_aperto", False):
            return
        d = tk.Toplevel(self)
        d.withdraw()
        d.configure(bg=BG)
        d.title(self.L("ui.opzioni.di", titolo))
        d.transient(self)
        d.resizable(False, False)
        self.dialogo_aperto = True
        box = tk.Frame(d, bg=BG)
        box.pack(fill="both", expand=True, padx=24, pady=(18, 6))
        testa = tk.Frame(box, bg=BG)
        testa.pack(anchor="w", pady=(0, 10))
        ic = {"suono": "suono", "ordine": "ordine", "salute": "salute"}.get(self.schermata, "avvio")
        icona_(testa, ic, "#ffffff", BG, 28, fondo=self.col_sez).pack(side="left")
        nomi = tk.Frame(testa, bg=BG)
        nomi.pack(side="left", padx=(10, 0))
        tk.Label(nomi, text=titolo, bg=BG, fg=FG, font=serif(17)).pack(anchor="w")
        tk.Label(nomi, text=self.L("ui.opzioni"), bg=BG, fg=MUTED, font=font(9)).pack(anchor="w")
        # (1.1) la finestra è alta quanto serve: si allunga quando apri "Come funziona"
        chiave = "opz." + getattr(costruisci, "__name__", "").replace("_opz_", "")
        ComeFunziona.stato.pop(chiave, None)          # (1.1) ogni volta che si apre, chiuso
        ComeFunziona(box, chiave, _passi(chiave, self.L.lang), self.L("ui.comefunziona"),
                     colore=self.col_sez).pack(anchor="w", fill="x", padx=4, pady=(0, 8))
        cc = tk.Frame(box, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
        cc.pack(fill="both", expand=True)
        dentro = tk.Frame(cc, bg=CARD, padx=18, pady=14)
        dentro.pack(fill="both", expand=True)
        tk.Frame(dentro, bg=CARD, width=px(540), height=1).pack()      # larghezza minima
        costruisci(dentro)
        piede = tk.Frame(d, bg=BG)
        piede.pack(fill="x", padx=24, pady=(6, 18))

        def chiudi(_e=None):
            self.dialogo_aperto = False
            try:
                d.grab_release()
            except tk.TclError:
                pass
            self._togli_contorno()
            d.destroy()
            self.focus_force()
            self.aggiorna_stato()
            if self.fuoco is not None:
                self.after_idle(self._mostra_fuoco)
        if valori:
            self._link_guida(piede, self.L("ui.valori"), valori[0], valori[1], BG).pack(side="left")
        Bottone(piede, self.L("ui.fatto"), chiudi, colore=self.col_sez).pack(side="right")
        d.protocol("WM_DELETE_WINDOW", chiudi)
        d.bind("<Escape>", chiudi)
        d.update_idletasks()
        x = self.winfo_rootx() + max(0, (self.winfo_width() - d.winfo_reqwidth()) // 2)
        y = self.winfo_rooty() + max(0, (self.winfo_height() - d.winfo_reqheight()) // 3)
        d.geometry(f"+{x}+{y}")
        d.deiconify()
        try:
            d.grab_set()
        except tk.TclError:
            pass
        d.focus_force()
        self._tastiera_opzioni(d, chiudi)

    @property
    def jobs_consigliati(self):
        return max(2, min(8, self.cores // 2))

    def _card(self, f, pady=8):
        c = tk.Frame(f, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
        c.pack(fill="x", pady=pady)
        d = tk.Frame(c, bg=CARD)
        d.pack(fill="x", padx=18, pady=15)
        return d

    def _titolo_card(self, f, testo, sotto=None):
        tk.Label(f, text=testo, bg=f["bg"], fg=FG, font=serif(14)).pack(anchor="w")
        if sotto:
            tk.Label(f, text=sotto, bg=f["bg"], fg=FAINT, font=font(10), justify="left",
                     wraplength=600).pack(anchor="w", pady=(2, 8))

    def _sezione(self, f, testo, icona, col):
        r = tk.Frame(f, bg=BG)
        r.pack(fill="x", pady=(10, 2))
        # (1.1) come in Teca: icona chiara in un quadratino del colore della sezione
        icona_(r, icona, "#ffffff", BG, 30, fondo=col).pack(side="left")
        tk.Label(r, text=testo, bg=BG, fg=FG, font=serif(19)).pack(side="left", padx=10)

    def _azioni(self, f, *bottoni):
        r = tk.Frame(f, bg=f["bg"])
        r.pack(fill="x", pady=(4, 2))
        out = []
        for testo, cmd, col, pieno in bottoni:
            b = Bottone(r, testo, cmd, colore=col, pieno=pieno)
            b.pack(side="left", padx=(0, 10))
            out.append(b)
        return out

    def _slot(self, f, *ops):
        s = tk.Frame(f, bg=BG)
        s.pack(fill="x")
        for o in ops:
            self.slot[o] = s
        return s

    def _serve_env(self):
        return self.schermata in ("suono", "salute", "avvio")

    def _env_per_schermata(self):
        if self.schermata == "salute":
            return self.py_ok and self.env_ok()
        return self.env_ok()

    def env_ok(self):
        return bool(self.tools["ffmpeg"] and self.tools["ffprobe"])

    def rs_ok(self):
        return bool(self.tools["sox"] and self.py_ok and self.env_ok())

    def _banner_env(self, f):
        c = self._card(f)
        c.master.config(highlightbackground=AMBRA)
        txt = self.boot_msg or self.L("env.preparing") if self.boot_running else self.L("tools.missing")
        tk.Label(c, text=txt, bg=CARD,
                 fg=AMBRA, font=font(11, "bold"), justify="left", wraplength=600).pack(anchor="w")
        tk.Label(c, text=self.L("boot.need_net"), bg=CARD, fg=FAINT, font=font(10)).pack(anchor="w")

    def _cartella(self, f):
        c = self._card(f)
        # (1.1) scelta la cartella, il riquadro è una riga sola: il titolo non serve più
        if not self.folder:
            tk.Label(c, text=self.L("folder.label"), bg=CARD, fg=FG, font=serif(14)).pack(anchor="w", pady=(0, 8))
        r = tk.Frame(c, bg=CARD)
        r.pack(fill="x")
        icona_(r, "cartella", self.col_sez, CARD, 30).pack(side="left")
        # pieno finché manca la cartella; poi solo contorno, così risalta "Avvia"
        b = Bottone(r, self.L("folder.cambia" if self.folder else "folder.choose"), self.scegli_cartella,
                    colore=self.col_sez, pieno=not self.folder, piccolo=True)
        b.pack(side="right")
        self.wid["scegli"] = b
        if self.folder:
            a = Bottone(r, self.L("folder.apri"), lambda: apri_in_esplora(self.folder),
                        colore=MUTED, pieno=False, piccolo=True)
            a.pack(side="right", padx=(0, 8))
            Suggerimento([a], self.L("folder.open"))
        testo = str(self.folder) if self.folder else self.L("folder.none")
        tk.Label(r, text=testo, bg=CARD, fg=FG if self.folder else FAINT, font=font(11),
                 anchor="w", justify="left", wraplength=470).pack(side="left", padx=10, fill="x", expand=True)
        if not self.folder:
            tk.Frame(c, bg=CARD, height=px(8)).pack()
            self._aiuto(c, "cartella.win")
        self.wid["esito"] = tk.Frame(c, bg=CARD)
        self._mostra_esito()

    def _mostra_esito(self):
        """(1.1) A lavoro finito, in Suono: apre la cartella con i brani normalizzati o convertiti."""
        f = self.wid.get("esito")
        if not f or not f.winfo_exists():
            return
        for w in f.winfo_children():
            w.destroy()
        f.pack_forget()
        if self.schermata != "suono" or self.running or not self.esito or not self.esito[0].is_dir():
            return
        dove, testo = self.esito
        f.pack(fill="x", pady=(10, 0))
        Bottone(f, self.L(testo), lambda: apri_in_esplora(dove), colore=self.col_sez,
                pieno=False, piccolo=True).pack(side="left")

    # ── CONTROLLO LIBRERIA (stile CleanMyMac) ───────────────────────────────
    def _p_salute(self, f):
        """Salute = controllo della libreria: i controlli come rettangoli da spuntare
        (la spiegazione compare in basso passandoci sopra), poi il resoconto."""
        c = self._strumento(f, self.L("ctl.label"), self.L("ctl.sotto"), "controllo",
                            lambda: self._opzioni(self.L("ctl.label"), self._opz_controllo))
        griglia = tk.Frame(c, bg=CARD)
        griglia.pack(fill="x", pady=(0, 6))
        for i in range(4):
            griglia.columnconfigure(i, weight=1, uniform="ctl")
        voci = [(self.v["ctlVuote"], "ctl.vuote", "ctl.vuote.d", False, "c_cartella"),
                (self.v["ctlLunghi"], "ctl.lunghi", "ctl.lunghi.d", False, "c_righello"),
                (self.v["ctlLossy"], "ctl.lossy", "ctl.lossy.d", False, "c_nota"),
                (self.v["ctlTagManc"], "ctl.tagmanc", "ctl.tagmanc.d", False, "c_tag"),
                (self.ctl_rotti, "ctl.chk.rotti", "ctl.chk.rotti.h", True, "c_avviso"),
                (self.ctl_dop, "ctl.chk.dop", "ctl.chk.dop.h", True, "c_doppi"),
                (self.ctl_mono, "ctl.chk.mono", "ctl.chk.mono.h", True, "c_altop"),
                (self.ctl_f24, "ctl.chk.f24", "ctl.chk.f24.h", True, "c_onda")]
        for i, (var, tt, dd, lento, ic) in enumerate(voci):
            self._tessera_ctl(griglia, var, self.L(tt), self.L(dd), lento, ic).grid(
                row=i // 4, column=i % 4, sticky="nsew", padx=3, pady=3)
        self.wid["ctl_stato"] = tk.Frame(c, bg=CARD)
        self.wid["ctl_stato"].pack(fill="x", pady=(6, 0))
        self.wid["ctl_ris"] = tk.Frame(f, bg=BG)
        self.wid["ctl_ris"].pack(fill="x")
        self._ctl_disegna()
        # coppie di doppioni trovate dal controllo (scegli tu quale tenere)
        self.wid["coppie"] = tk.Frame(f, bg=BG)
        self.wid["coppie"].pack(fill="x")
        self._mostra_coppie()
        # (1.1) avanzamento sotto il blocco da cui parte, come nelle altre schede:
        # qui le azioni dei risultati (Riporta a 16 bit, Correggi, Elimina…)
        self._slot(f, "salute")
        # 3. riparazioni: interventi sui file (i controlli non toccano niente)
        self.wid["rip"] = tk.Frame(f, bg=BG)
        self.wid["rip"].pack(fill="x")
        self._rip_disegna()
        self._slot(f, "salute_rip")      # e qui quelle delle Riparazioni (Traktor)

    def _tessera_ctl(self, f, var, titolo, desc, lento, icona="punto"):
        """(1.1) Un controllo: icona e nome, "lento" se ascolta ogni file. Clic = acceso/spento:
        acceso ha l'icona piena e il bordo colorato. Passandoci sopra, la spiegazione
        compare nella barra in basso."""
        fr = tk.Frame(f, bg=CARD, cursor="hand2", highlightthickness=1, highlightbackground=BORDER)
        riga = tk.Frame(fr, bg=CARD)
        riga.pack(fill="x", padx=8, pady=7)
        porta = tk.Frame(riga, bg=CARD)
        porta.pack(side="left")
        testi = tk.Frame(riga, bg=CARD)
        testi.pack(side="left", fill="x", expand=True, padx=(8, 0))
        tl = tk.Label(testi, text=titolo, bg=CARD, fg=FG, font=serif(11.6), justify="left", anchor="w")
        tl.pack(anchor="w", fill="x")
        fr.bind("<Configure>", lambda e: tl.config(wraplength=max(60, e.width / S - 52)), add="+")
        parti = [fr, riga, porta, testi, tl]
        lb = None
        if lento:
            lb = tk.Label(testi, text=self.L("ctl.tag.lento"), bg=CARD, fg=MUTED, font=font(9))
            lb.pack(anchor="w")
            parti.append(lb)
        stato = {"ic": None}

        def clic(_e=None):
            if not getattr(self, "ctl_running", False):
                var.set(not var.get())

        def disegna(*_a):
            if not fr.winfo_exists():
                return
            on = bool(var.get())
            sfondo = CARD_HI if on else CARD
            for w in (fr, riga, porta, testi, tl) + ((lb,) if lb else ()):
                w.config(bg=sfondo)
            fr.config(highlightbackground=self.col_sez if on else BORDER)
            tl.config(fg=FG if on else MUTED)
            if lb:
                lb.config(fg=MUTED)
            if stato["ic"] is not None:
                stato["ic"].destroy()
            ic = icona_(porta, icona, "#ffffff" if on else MUTED, sfondo, 24, fondo=self.col_sez if on else BORDER)
            ic.pack()
            ic.bind("<Button-1>", clic)
            ic.bind("<Enter>", lambda e: self.status_lbl.config(text=desc))
            ic.bind("<Leave>", lambda e: self._aggiorna_status())
            stato["ic"] = ic

        for w in parti:
            w.bind("<Button-1>", clic)
            w.bind("<Enter>", lambda e: self.status_lbl.config(text=desc))
            w.bind("<Leave>", lambda e: self._aggiorna_status())
        lega(fr, var, disegna)
        disegna()
        fr.tasto = clic
        return fr

    def _opz_controllo(self, c):
        # (1.1) memoria: i file già controllati e non cambiati non si ri-analizzano
        r, d = self._riga(c, "opz.memoria")
        Segmenti(d, self.v["ctlMemoria"], [(True, self.L("opz.salta")), (False, self.L("opz.ricontrolla"))]).pack(anchor="w")
        Suggerimento([r], self.L("ctl.memoria.h"))
        self._scelta_flac(c, "salFlac")
        Cursore(c, self.ctl_jobs, self.L("norm.jobs"), 1, max(4, self.cores), 1, "%.0f",
                self.L("ui.processi.h", self.jobs_consigliati)).pack(fill="x", pady=(0, 4))

    def _op_salute(self, inizio, motore, args, su_riga, alla_fine, da_riparazioni=False):
        """Le operazioni di Salute usano lo stesso riquadro di avanzamento delle
        altre schede (barra, registro, Interrompi), subito sotto il blocco da cui
        partono: i risultati del controllo o le Riparazioni."""
        if not self.folder or self.running:
            return
        self.ctl_msg = ""
        self.salute_da_rip = da_riparazioni
        self._inizia("salute", False)
        self.log(inizio)
        if self.schermata == "salute":
            self._ctl_risultati()        # il riepilogo sparisce mentre si lavora

        def riga(r):
            if r.startswith("PROGRESS "):
                self._progresso(r[9:])
            elif not self._riga_comune(r):
                su_riga(r)
            self._aggiorna_numeri()

        def fine(rc):
            alla_fine(rc)
            msg, self.ctl_msg = self.ctl_msg, ""
            self._fine(None, [msg])
            if self.schermata == "salute":
                self._ctl_disegna()
                self._ctl_risultati()
                self._rip_disegna()
        self.runner.start(motore, args, riga, fine)
        # (1.1) porto in vista il riquadro di avanzamento, se è fuori dallo schermo
        self.after(300, lambda: self._mostra_slot("salute_rip" if da_riparazioni else "salute"))

    def _mostra_slot(self, chiave):
        s = self.slot.get(chiave)
        if not s or not s.winfo_exists():
            return
        self.update_idletasks()
        alto = max(1, self.body.winfo_height())
        y0, y1 = s.winfo_y(), s.winfo_y() + s.winfo_height()
        vista = self.canvas.winfo_height()
        sopra = self.canvas.canvasy(0)
        if y0 < sopra or y1 > sopra + vista:
            self.canvas.yview_moveto(max(0.0, (y1 - vista + 20) / alto))

    def _apribile(self, c, titolo, attr):
        """Intestazione di una scheda che si apre e si chiude (attr = nome dello stato)."""
        aperto = getattr(self, attr)
        r = tk.Frame(c, bg=CARD, cursor="hand2")
        r.pack(fill="x")
        a = tk.Label(r, text=titolo, bg=CARD, fg=FG, font=serif(14), cursor="hand2")
        a.pack(side="left")
        b = tk.Label(r, text="−" if aperto else "+", bg=CARD, fg=FAINT, font=font(12, "bold"), cursor="hand2")
        b.pack(side="right")

        def gira(_e=None):
            setattr(self, attr, not getattr(self, attr))
            self._ctl_risultati()
        for w in (r, a, b):
            w.bind("<Button-1>", gira)

    def _rip_disegna(self):
        box = self.wid.get("rip")
        if not box or not box.winfo_exists():
            return
        for w in box.winfo_children():
            w.destroy()
        c = self._card(box)
        self._titolo_card(c, self.L("rip.label"), self.L("rip.desc"))
        self._aiuto(c, "riparazioni")
        bottoni = []

        def voce(titolo, desc, esito, col_esito, testo, cmd, colore):
            # (1.1) il nome e la spiegazione sono già nel titolo e nel "Come funziona"
            if esito:
                tk.Label(c, text=esito, bg=CARD, fg=col_esito, font=font(10, "bold"), justify="left",
                         wraplength=600).pack(anchor="w", pady=(4, 0))
            b = Bottone(c, testo, cmd, colore=colore)
            b.pack(anchor="w", pady=(10, 0))
            bottoni.append(b)

        n = self.traktor_trovati
        voce(self.L("ctl.traktor"), self.L("ctl.traktor.d"),
             None if n is None else (self.L("rip.traktor.trovati", n) if n else self.L("rip.traktor.nessuno")),
             AMBRA if n else ACCENT,
             self.L("ctl.correggi") if n else self.L("rip.cerca"),
             self.correggi_traktor if n else self.cerca_traktor, self.col_sez)
        self.wid["rip_btn"] = bottoni
        self.aggiorna_stato()

    def cerca_traktor(self):
        n = [None]                       # resta None se la ricerca viene interrotta

        def riga(r):
            if r.startswith("TRAKTOR "):
                try:
                    n[0] = int(r[8:])
                except ValueError:
                    pass
            elif r.startswith("TRAKFILE "):
                self.dettaglio(r[9:])

        def fine(_rc):
            self.traktor_trovati = n[0]
            self.ctl_msg = ("" if n[0] is None else
                            self.L("rip.traktor.trovati", n[0]) if n[0] else self.L("rip.traktor.nessuno"))
        self.traktor_trovati = None
        self._op_salute(self.L("ctl.traktor"), "scan", ["--dir", str(self.folder), "--solo-traktor"], riga, fine,
                        da_riparazioni=True)

    def _riga_ripara(self, r):
        """Righe comuni a Cerca e correggi e a Correggi (file già trovati)."""
        if r.startswith("BROKEN "):
            self.dettaglio(self.L("log.brokenfile", r[7:]))
        elif r.startswith("LENTO "):
            self.log(self.L("log.lento", r[6:]))
        elif r.startswith("RIPARATO "):
            q = r.split(" ", 2)
            if len(q) == 3:
                self.cnt["riparati"] = self.cnt.get("riparati", 0) + 1
                self.cnt.setdefault("sistemati", set()).add(q[2])
                self.dettaglio(self.L("rip.log.ok", q[1], q[2]))
        elif r.startswith("QUARANTENA "):
            q = r[11:].split(" | ", 1)
            if len(q) == 2:
                self.cnt["quar"] = self.cnt.get("quar", 0) + 1
                self.cnt.setdefault("sistemati", set()).add(q[1])
                self.dettaglio(self.L("rip.log.quar", self.motivo(q[0]), q[1]))
        elif r.startswith("NONRIPARATO "):
            q = r[12:].split(" | ", 1)
            if len(q) == 2:
                self.log(self.L("rip.log.no", self.motivo(q[0]), q[1]))

    def _fine_ripara(self, _rc):
        ok, quar = self.cnt.get("riparati", 0), self.cnt.get("quar", 0)
        sistemati = self.cnt.get("sistemati", set())
        rimasti = [x for x in self.rotti if x not in sistemati]      # anche se interrotto a metà
        self.rotti = rimasti
        if self.ctl_dati:
            self.ctl_dati["rotti"] = len(rimasti)
            self.ctl_dati["elenchi"]["rotti"] = list(rimasti)
        self.rip_esito = self.ctl_msg = (self.L("rip.fatto", ok, quar) if ok or quar or rimasti
                                         else self.L("rip.nessuno"))
        self._ctl_aggiorna_bins()

    def ripara_rotti(self):
        """Corregge i file rotti trovati dal controllo; gli originali in _ROTTI_quarantena."""
        if not self.folder or not self.rotti or self.running:
            return
        fd, lista = tempfile.mkstemp(suffix=".txt", prefix="fonocleaner_ripara_")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write("\n".join(self.rotti))

        def fine(rc):
            try:
                os.remove(lista)
            except OSError:
                pass
            self._fine_ripara(rc)
        self._op_salute(self.L("rip.rotti"), "health",
                        ["--mode", "rotti-azione", "--dir", str(self.folder), "--lista", lista,
                         "--ffmpeg", self.tools["ffmpeg"], "--ffprobe", self.tools["ffprobe"],
                         "--mode-azione", "sistema", "--flac", str(int(self.v["salFlac"].get()))], self._riga_ripara, fine)

    def riporta_a16(self):
        """(1.1) Riporta a 16 bit i falsi 24 bit trovati dal controllo: stesso
        formato, tag e copertina; l'originale è sostituito solo se la copia è sana."""
        trovati = (self.ctl_dati or {}).get("f24") or []
        if not self.folder or not trovati or self.running:
            return
        fd, lista = tempfile.mkstemp(suffix=".txt", prefix="fonocleaner_16bit_")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write("\n".join(trovati))
        conto = {"n": 0, "prima": 0.0, "dopo": 0.0}
        sistemati = set()

        def su_riga(r):
            if r.startswith("A16 "):
                q = r.split(" ", 3)
                if len(q) == 4:
                    conto["n"] += 1
                    sistemati.add(q[3])
                    try:
                        a, b = float(q[1]), float(q[2])
                    except ValueError:
                        a = b = 0.0
                    conto["prima"] += a
                    conto["dopo"] += b
                    self.dettaglio(f"{q[3]} · {peso(int(a * 1e6))} → {peso(int(b * 1e6))}")

        def fine(_rc):
            try:
                os.remove(lista)
            except OSError:
                pass
            rimasti = [x for x in trovati if x not in sistemati]      # anche se interrotto a metà
            if self.ctl_dati is not None:
                self.ctl_dati["f24"] = rimasti
            mb = max(0.0, conto["prima"] - conto["dopo"])
            self.ctl_msg = self.L("f24.fatto", conto["n"], peso(int(mb * 1e6)), len(rimasti))
        self._op_salute(self.L("f24.titolo"), "health",
                        ["--mode", "f24-azione", "--dir", str(self.folder), "--lista", lista,
                         "--ffmpeg", self.tools["ffmpeg"], "--ffprobe", self.tools["ffprobe"],
                         "--jobs", str(int(self.ctl_jobs.get()))] + self.memoria_args(), su_riga, fine)

    def _ctl_disegna(self):
        st = self.wid.get("ctl_stato")
        if not st or not st.winfo_exists():
            return
        for w in st.winfo_children():
            w.destroy()
        b = Bottone(st, self.L("act.avvia"), self.start_controllo, colore=self.col_sez)
        b.pack(anchor="w")
        b.abilita(self.folder is not None and not self.running and not self.ctl_running and self.py_ok)
        self.wid["ctl_btn"] = b
        self._ctl_risultati()

    def _ctl_avanza(self, fase=None, prog=None):
        if fase is not None:
            self.ctl_fase = fase
            w = self.wid.get("ctl_fase")
            if w and w.winfo_exists():
                w.config(text=fase)
        if prog is not None:
            self.ctl_prog = prog
            b = self.wid.get("ctl_bar")
            if b and b.winfo_exists():
                b["value"] = 1000 * prog
            c = self.wid.get("ctl_cont")
            if c and c.winfo_exists():
                c.config(text=f"{round(100 * prog)}%")

    def _ctl_prog_riga(self, r, fase, etichetta=None):
        """Avanza la barra dentro lo spazio della fase; con un'etichetta scrive
        anche il conteggio (es. "File rotti · 120 / 3400") così si vede che lavora."""
        da, a = self.ctl_fasi.get(fase, (0.0, 1.0))
        p = r.split()
        try:
            n, t = int(p[1]), int(p[2])
        except (ValueError, IndexError):
            return
        if t:
            # (1.1) tempo rimanente della fase: si riparte a ogni fase nuova;
            # i file presi dalla memoria ("gia") non contano nel ritmo
            if getattr(self, "_ctl_stima_fase", None) != fase:
                self._ctl_stima = StimaTempo()
                self._ctl_stima.parti()
                self._ctl_stima_fase = fase
            self._ctl_stima.passo(n, t, p[3] if len(p) > 3 else None, StimaTempo.quota(p))
            eta = self._fmt_eta(self._ctl_stima.secondi())
            testo = (f"{etichetta.rstrip('…').rstrip('.')} ({n} / {t} "
                     + ("file" if self.L.lang == "it" else "files") + ")"
                     + (f"  ·  {eta}" if eta else "")) if etichetta else None
            self._ctl_avanza(testo, da + (a - da) * n / t)

    def _ctl_calcola_fasi(self):
        """Spazio della barra per ogni fase, in proporzione a quanto pesa davvero:
        leggere le intestazioni è veloce, ascoltare ogni file (rotti, doppioni,
        falso stereo) è lento. Così la barra non corre e poi si ferma."""
        pesi = [("scan", 1)]
        if self.env_ok():
            pesi += [(k, w) for k, w, v in (("rotti", 8, self.ctl_rotti), ("dop", 4, self.ctl_dop),
                                            ("mono", 2, self.ctl_mono), ("f24", 2, self.ctl_f24)) if v.get()]
        tot = sum(w for _, w in pesi)
        fasi, da = {}, 0.0
        for k, w in pesi:
            fasi[k] = (da, da + w / tot)
            da += w / tot
        fine_scan = fasi["scan"][1]
        fasi.setdefault("nomi", (fine_scan, fine_scan))
        fasi.setdefault("loud", (fine_scan, fine_scan))
        self.ctl_fasi = fasi
        self._ctl_stima_fase = None          # (1.1) tempo rimanente: si riparte a ogni controllo

    def start_controllo(self):
        if not self.folder or self.running or self.ctl_running or not self.py_ok:
            return
        self.ctl_running, self.ctl_annullato = True, False
        self._ctl_calcola_fasi()
        self.ctl_fase, self.ctl_prog = self.L("ctl.fase.scan"), 0.0
        d = dict(audio=(0, 0), formati=[], ris=[], lossy=(0, 0), serv=[0, 0], nonaudio=(0, 0),
                 vuote=0, hires=(0, 0), pcm=(0, 0), ren=0, loud=None, rotti=None, dop=None,
                 danorm=(0, 0), normgia=0, bins=[], daw=(0, 0), mono=None, f24=None,
                 lunghi=[], lunghiN=0, elenchi={}, memo=0, tagN=0, tagCartN=0, tagCart=[])
        self.ctl_dati = None
        self._ctl_disegna()
        rt = int(self.v["resampleTarget"].get()) or 48000
        base = str(self.folder)

        def num(p, i):
            try:
                return int(p[i])
            except (ValueError, IndexError):
                return 0

        def riga_scan(r):
            p = r.split()
            if not p:
                return
            k = p[0]
            if k == "PROGRESS":
                self._ctl_prog_riga(r, "scan", self.L("ctl.fase.scan"))
            elif k == "AUDIO":
                d["audio"] = (num(p, 1), num(p, 2))
            elif k == "FMT" and len(p) >= 4:
                d["formati"].append((p[1], num(p, 2), num(p, 3)))
            elif k == "RES" and len(p) >= 5:
                d["ris"].append((num(p, 1), num(p, 2), num(p, 3), num(p, 4)))
            elif k == "LOSSY":
                d["lossy"] = (num(p, 1), num(p, 2))
            elif k == "JUNK" and len(p) >= 4:
                if p[1] == "nonaudio":
                    d["nonaudio"] = (num(p, 2), num(p, 3))
                elif p[1] == "daw":
                    d["daw"] = (num(p, 2), num(p, 3))
                else:
                    d["serv"][0] += num(p, 2)
                    d["serv"][1] += num(p, 3)
            elif k == "EMPTY":
                d["vuote"] = num(p, 1)
            elif k == "HIRES":
                d["hires"] = (num(p, 1), num(p, 3))
            elif k == "FLACSAVE":
                d["pcm"] = (num(p, 1), num(p, 3))
            elif k == "NORMDA":
                d["danorm"] = (num(p, 1), num(p, 2))
            elif k == "NORMGIA":
                d["normgia"] = num(p, 1)
            elif k == "TAGMANC":
                d["tagN"], d["tagCartN"] = num(p, 1), num(p, 2)
            elif k == "TAGCART":
                q = r.split(" ", 3)                  # "TAGCART n campi cartella" (spazi nella cartella)
                if len(q) == 4:
                    d["tagCart"].append((int(q[1]) if q[1].isdigit() else 0, q[2].split(","), q[3]))
            elif k == "LUNGHI":
                d["lunghiN"] = num(p, 1)
            elif k == "LUNGO":
                d["lunghi"].append(r[6:])
            elif k == "ELENCO" and len(p) >= 3:
                q = r.split(" ", 2)                  # "ELENCO tipo percorso" (spazi nel percorso)
                d["elenchi"].setdefault(q[1], []).append(q[2])
            elif k == "BIN":
                q = r.split(" ", 4)          # "BIN tipo n byte percorso" (spazi nel percorso)
                if len(q) == 5:
                    d["bins"].append((q[1], num(q, 2), num(q, 3), q[4]))

        def passo_nomi(_rc):
            if self.ctl_annullato:
                return self._ctl_fine(None)
            # le voci spente non compaiono nei risultati e non contano
            on = lambda k: k not in CTL_TOLTE and self.v[k].get()
            if not on("ctlServizio"):
                d["serv"] = [0, 0]
            if not on("ctlDaw"):
                d["daw"] = (0, 0)
            if not on("ctlVuote"):
                d["vuote"] = 0
            if not on("ctlNonAudio"):
                d["nonaudio"] = (0, 0)
            if not on("ctlLunghi"):
                d["lunghiN"], d["lunghi"] = 0, []
            if not on("ctlTagManc"):
                d["tagN"], d["tagCartN"], d["tagCart"] = 0, 0, []
            if not on("ctlDaNorm"):
                d["danorm"], d["normgia"] = (0, 0), 0
            if not on("ctlLossy"):
                d["lossy"] = (0, 0)
            ops = self.ops_rinomina()
            if not ops or not on("ctlNomi"):
                return passo_loud()
            self._ctl_avanza(self.L("ctl.fase.nomi"), self.ctl_fasi["nomi"][0])
            n = [0]

            def riga(r):
                if r.startswith("REN "):
                    n[0] += 1
                    if n[0] <= 500:
                        d["elenchi"].setdefault("nomi", []).append(r[4:])

            def fine(_rc):
                d["ren"] = n[0]
                passo_loud()
            self.ctl_runner.start("rename", ["--dir", base, "--ops", " ".join(ops), "--dry-run"], riga, fine)

        def passo_loud():
            if self.ctl_annullato:
                return self._ctl_fine(d)
            if "ctlLoud" in CTL_TOLTE or not (self.ctl_loud.get() and self.env_ok()):
                return passo_rotti()
            self._ctl_avanza(self.L("ctl.fase.loud"), self.ctl_fasi["loud"][0])
            n = [0]

            def riga(r):
                if r.startswith("DRY [norm]") and fuori_target(r):
                    n[0] += 1
                    if n[0] <= 500 and " : " in r:
                        misura, nome = r[len("DRY [norm] "):].split(" : ", 1)
                        d["elenchi"].setdefault("loud", []).append(f"{misura}  ·  {nome}")
                elif r.startswith("PROGRESS "):
                    self._ctl_prog_riga(r, "loud")

            def fine(_rc):
                d["loud"] = n[0]
                passo_rotti()
            args = ["--dir", base, "--target", "%.1f" % self.v["targetLUFS"].get(),
                    "--ceiling", "%.1f" % self.v["ceiling"].get(),
                    "--lr-mode", "correggi" if self.v["lrEnabled"].get() else "off",
                    "--lr-soglia", "%.1f" % self.v["lrThreshold"].get(), "--jobs", str(int(self.jobs.get())),
                    "--formati", "wav aif aiff flac m4a", "--salta-gia", "1",
                    "--ffmpeg", self.tools["ffmpeg"], "--ffprobe", self.tools["ffprobe"], "--dry-run"]
            self.ctl_runner.start("normalize", args, riga, fine)

        def passo_rotti():
            if self.ctl_annullato:
                return self._ctl_fine(d)
            if not (self.ctl_rotti.get() and self.env_ok()):
                return passo_dop()
            self._ctl_avanza(self.L("ctl.fase.rotti"), self.ctl_fasi["rotti"][0])
            n = [0]
            self.rotti = []

            def riga(r):
                self._ctl_memo(d, r)
                if r.startswith("BROKEN "):
                    n[0] += 1
                    self.rotti.append(r[7:])
                elif r.startswith("LENTO "):           # file lungo o disco lento: dico quale
                    self._ctl_avanza(self.L("log.lento", r[6:]))
                elif r.startswith("PROGRESS "):
                    self._ctl_prog_riga(r, "rotti", self.L("ctl.fase.rotti"))

            def fine(_rc):
                # interrotto senza trovarne: non si può dire che non ce ne siano
                d["rotti"] = n[0] or (None if self.ctl_annullato else 0)
                d["elenchi"]["rotti"] = list(self.rotti)
                passo_dop()
            self.ctl_runner.start("health", ["--mode", "rotti", "--dir", base, "--ffmpeg", self.tools["ffmpeg"],
                                             "--ffprobe", self.tools["ffprobe"], "--mode-azione", "nessuna", "--jobs", str(int(self.ctl_jobs.get()))]
                                  + self.memoria_args(), riga, fine)

        def passo_dop():
            if self.ctl_annullato:
                return self._ctl_fine(d)
            if not (self.ctl_dop.get() and self.env_ok()):
                return passo_mono()
            self._ctl_avanza(self.L("ctl.fase.dop"), self.ctl_fasi["dop"][0])
            n = [0]
            self.coppie = []

            def riga(r):
                self._ctl_memo(d, r)
                if r.startswith("PAIR "):
                    n[0] += 1
                    parti = r[5:].split("\t")
                    if len(parti) >= 3:
                        try:
                            sim = int(parti[2])
                        except ValueError:
                            sim = 0
                        self.coppie.append((parti[0], parti[1], sim))
                elif r.startswith("PROGRESS "):
                    self._ctl_prog_riga(r, "dop", self.L("ctl.fase.dop"))

            def fine(_rc):
                d["dop"] = n[0] or (None if self.ctl_annullato else 0)
                d["elenchi"]["doppioni"] = [f"{s}%  {a}  ⇆  {b}" for a, b, s in self.coppie]
                passo_mono()
            self.ctl_runner.start("health", ["--mode", "doppioni", "--dir", base, "--ffmpeg", self.tools["ffmpeg"],
                                             "--ffprobe", self.tools["ffprobe"], "--jobs", str(int(self.ctl_jobs.get()))]
                                  + self.memoria_args(), riga, fine)

        def passo_mono():
            if self.ctl_annullato:
                return self._ctl_fine(d)
            if not (self.ctl_mono.get() and self.env_ok()):
                return passo_f24()
            self._ctl_avanza(self.L("ctl.fase.mono"), self.ctl_fasi["mono"][0])
            lista = []

            def riga(r):
                self._ctl_memo(d, r)
                if r.startswith("MONO "):
                    lista.append(r[5:])
                elif r.startswith("PROGRESS "):
                    self._ctl_prog_riga(r, "mono", self.L("ctl.fase.mono"))

            def fine(_rc):
                d["mono"] = lista or (None if self.ctl_annullato else [])
                passo_f24()
            self.ctl_runner.start("health", ["--mode", "mono", "--dir", base, "--ffmpeg", self.tools["ffmpeg"],
                                             "--jobs", str(int(self.ctl_jobs.get()))]
                                  + self.memoria_args(), riga, fine)

        def passo_f24():
            """(1.1) Falso 24 bit: file a 24 bit con audio a 16 bit."""
            if self.ctl_annullato:
                return self._ctl_fine(d)
            if not (self.ctl_f24.get() and self.env_ok()):
                return self._ctl_fine(d)
            self._ctl_avanza(self.L("ctl.fase.f24"), self.ctl_fasi["f24"][0])
            lista = []

            def riga(r):
                self._ctl_memo(d, r)
                if r.startswith("F24 "):
                    lista.append(r[4:])
                elif r.startswith("PROGRESS "):
                    self._ctl_prog_riga(r, "f24", self.L("ctl.fase.f24"))

            def fine(_rc):
                d["f24"] = sorted(lista) or (None if self.ctl_annullato else [])
                self._ctl_fine(d)
            self.ctl_runner.start("health", ["--mode", "f24", "--dir", base, "--ffmpeg", self.tools["ffmpeg"],
                                             "--ffprobe", self.tools["ffprobe"], "--jobs", str(int(self.ctl_jobs.get()))]
                                  + self.memoria_args(), riga, fine)

        mark = marcatore_norm(self.v["targetLUFS"].get(), self.v["ceiling"].get())
        self.ctl_runner.start("scan", ["--dir", base, "--ffmpeg", self.tools["ffmpeg"], "--rate-target", str(rt),
                                       "--norm-valore", mark, "--jobs", str(int(self.ctl_jobs.get()))],
                              riga_scan, passo_nomi)

    def memoria_args(self):
        """(1.1) Memoria dei controlli (memoria_salute.json nella cartella dati).
        Spunta accesa: i file già controllati e non cambiati non si riascoltano.
        Spenta: si ascolta tutto e la memoria si aggiorna."""
        a = ["--memoria", str(dati_dir() / "memoria_salute.json"),
             "--memoria-copia", str(copia_dir() / "memoria_salute.json")]
        # (1.1) compressione FLAC per Riporta a 16 bit e Correggi (8 o 5)
        a += ["--flac", str(int(self.v["salFlac"].get()))]
        return a if self.v["ctlMemoria"].get() else a + ["--ricontrolla"]

    @staticmethod
    def _ctl_memo(d, r):
        """Riga "MEMO n": quanti file non sono stati riascoltati."""
        if r.startswith("MEMO "):
            try:
                d["memo"] = max(d.get("memo", 0), int(r[5:]))
            except ValueError:
                pass

    def _ctl_fine(self, dati):
        self.ctl_running = False
        self.ctl_prog = 1.0
        if dati is not None:
            self.ctl_dati = dati
        if self.schermata == "salute":
            self._ctl_disegna()
            self._mostra_coppie()

    def correggi_traktor(self):
        """Toglie dai WAV i dati che Traktor salva nel file (blocco NITR)."""
        if not self.folder or self.running:
            return
        if not self.chiedi(self.L("rip.conferma.titolo"), self.L("rip.conferma.testo", self.traktor_trovati or 0),
                           self.L("ctl.correggi"), self.L("confirm.no"), pericolo=True):
            return
        prima, fatti = self.traktor_trovati or 0, [0]

        def riga(r):
            if r.startswith("TRAKFILE "):
                fatti[0] += 1
                self.dettaglio(r[9:])

        def fine(_rc):
            ko = len(self.fails)
            self.traktor_trovati = max(ko, prima - fatti[0])     # se interrotto, quelli non ancora fatti
            self.ctl_msg = self.L("ctl.traktor.fatto", fatti[0], ko)
        self._op_salute(self.L("ctl.traktor"), "scan", ["--dir", str(self.folder), "--fix-traktor"], riga, fine,
                        da_riparazioni=True)

    def _ctl_aggiorna_bins(self):
        """Dopo un'azione rileggo quarantene e copie (veloce) e ridisegno."""
        bins = []

        def riga(r):
            if r.startswith("BIN "):
                q = r.split(" ", 4)
                if len(q) == 5:
                    try:
                        bins.append((q[1], int(q[2]), int(q[3]), q[4]))
                    except ValueError:
                        pass

        def fine(_rc):
            if self.ctl_dati:
                self.ctl_dati["bins"] = bins
            if self.schermata == "salute":
                self._ctl_disegna()
        self.ctl_runner.start("scan", ["--dir", str(self.folder), "--ffmpeg", ""], riga, fine)

    def stop_controllo(self):
        if self.ctl_running:
            self.ctl_annullato = True
            self.ctl_runner.stop()

    def elimina_vuote(self):
        if not self.folder or self.running:
            return
        n = [0]

        def riga(r):
            if r.startswith("EMPTYDIR "):
                n[0] += 1
                self.dettaglio(r[9:])

        def fine(_rc):
            if self.ctl_dati:
                self.ctl_dati["vuote"] = max(0, self.ctl_dati["vuote"] - n[0])
            self.ctl_msg = f"{self.L('ctl.vuote.fatto')} {n[0]}"
        self._op_salute(self.L("ctl.vuote"), "scan", ["--dir", str(self.folder), "--remove-empty"], riga, fine)

    def _da_sistemare(self, d):
        voci = (("servizio", d["serv"][0]), ("daw", d["daw"][0]), ("vuote", d["vuote"]), ("nomi", d["ren"]),
                ("danorm", d["danorm"][0]), ("loud", d["loud"] or 0), ("rotti", d["rotti"] or 0),
                ("doppioni", d["dop"] or 0), ("lunghi", d.get("lunghiN", 0)),
                ("tagmanc", d.get("tagCartN", 0)),
                ("f24", len(d.get("f24") or [])))
        return sum(1 for k, v in voci if v and k not in self.ctl_ignorati)

    def _ignora(self, voce):
        if voce:
            self.ctl_ignorati.add(voce)
        else:
            self.ctl_ignorati.clear()
        salva_ignorati(self.ctl_ignorati)
        self._ctl_disegna()

    def _ctl_risultati(self):
        box = self.wid.get("ctl_ris")
        if not box or not box.winfo_exists():
            return
        for w in box.winfo_children():
            w.destroy()
        d = self.ctl_dati
        if not d and not self.ctl_running:
            return
        # una sola scheda, come Ordine e Suono: avanzamento in alto, poi i risultati
        c = self._card(box)
        if self.ctl_running:
            # (1.1) la barra c'è solo mentre il controllo gira: a controllo finito
            # restano i risultati, senza una barra al 100% che ripete "finito"
            testa = tk.Frame(c, bg=CARD)
            testa.pack(fill="x")
            tk.Label(testa, text=self.L("prog.progress"), bg=CARD, fg=FG, font=serif(14)).pack(side="left")
            Bottone(testa, self.L("ctrl.interrompi"), self.stop_controllo, colore=ROSSO,
                    pieno=False, piccolo=True).pack(side="right", padx=4)
            cont = tk.Label(testa, text=f"{round(100 * self.ctl_prog)}%",
                            bg=CARD, fg=FG, font=font(11, "normal", F_MONO))
            cont.pack(side="right")
            self.wid["ctl_cont"] = cont
            bar = ttk.Progressbar(c, style="D.Horizontal.TProgressbar", maximum=1000)
            bar.pack(fill="x", pady=(10, 8))
            bar["value"] = 1000 * self.ctl_prog
            self.wid["ctl_bar"] = bar
            # a che punto è: una riga che cambia a ogni fase ("Leggo la libreria (120 / 3400 file)")
            fr = tk.Frame(c, bg=LOG_BG)
            fr.pack(fill="x")
            self.wid["ctl_fase"] = tk.Label(fr, text=self.ctl_fase, bg=LOG_BG, fg=LOG_FG,
                                            font=font(9, "normal", F_MONO), anchor="w", padx=10, pady=8)
            self.wid["ctl_fase"].pack(fill="x")
            return
        n = self._da_sistemare(d)
        # (1.1) mentre si sistema una voce dei risultati il riepilogo sparisce:
        # l'avanzamento è subito sotto e "N voci da guardare" sarebbe una ripetizione
        sistemando = self.running and self.op == "salute" and not getattr(self, "salute_da_rip", False)
        if not sistemando:
            top = tk.Frame(c, bg=CARD)
            top.pack(fill="x", pady=(4, 8))
            icona_(top, "ok" if n == 0 else "punto", ACCENT if n == 0 else AMBRA, CARD, 30).pack(side="left")
            tt = tk.Frame(top, bg=CARD)
            tt.pack(side="left", padx=10)
            tk.Label(tt, text=self.L("ctl.ok") if n == 0 else self.L("ctl.dasistemare", n), bg=CARD, fg=FG,
                     font=serif(16)).pack(anchor="w")
            tk.Label(tt, text=self.L("ctl.riassunto", d["audio"][0], peso(d["audio"][1])), bg=CARD, fg=MUTED,
                     font=font(10)).pack(anchor="w")

        ign = self.ctl_ignorati

        def riga(col, titolo, valore, azione=None, cmd=None, voce=None, desc=None, azione2=None, cmd2=None, dove=None):
            dove = dove or c
            if voce and voce in ign:
                return
            r = tk.Frame(dove, bg=CARD)
            r.pack(fill="x", pady=2)
            icona_(r, "punto", col, CARD, 14).pack(side="left", padx=(2, 10))
            if voce:
                x = tk.Label(r, text=self.L("ctl.ignora.breve"), bg=CARD, fg=FAINT, font=font(10), cursor="hand2")
                x.pack(side="right", padx=(8, 0))
                x.bind("<Button-1>", lambda e, v=voce: self._ignora(v))
                x.tasto = lambda v=voce: self._ignora(v)
            if azione:                       # stesso pulsante del resto dell'app
                b = Bottone(r, azione, cmd, colore=ACCENT)
                b.pack(side="right")
                b.abilita(not self.running)
            if azione2:
                b2 = Bottone(r, azione2, cmd2, colore=ACCENT)
                b2.pack(side="right", padx=(0, 6))
                b2.abilita(not self.running)
            tk.Label(r, text=valore, bg=CARD, fg=MUTED, font=font(11, "bold", F_MONO)).pack(side="right", padx=10)
            tk.Label(r, text=titolo, bg=CARD, fg=FG, font=font(11), anchor="w").pack(side="left")

        tl = "%.1f" % self.v["targetLUFS"].get()
        # riepilogo: una riga per voce. I pulsanti agiscono qui, solo per ciò che fa Salute
        if d["vuote"]:
            riga(AMBRA, self.L("ctl.vuote"), str(d["vuote"]), self.L("ctl.elimina"), self.elimina_vuote, "vuote")
        if d["lunghiN"]:
            riga(AMBRA, self.L("ctl.lunghi"), str(d["lunghiN"]), voce="lunghi")
        if d.get("tagCartN"):
            riga(AMBRA, self.L("ctl.tagmanc"), self.L("ctl.tagmanc.val", d["tagCartN"], d["tagN"]), voce="tagmanc")
        if d["rotti"]:
            riga(ROSSO, self.L("ctl.rotti"), str(d["rotti"]), self.L("ctl.correggi"), self.ripara_rotti, "rotti")
        if d["dop"]:
            riga(AMBRA, self.L("ctl.doppioni"), str(d["dop"]), voce="doppioni")
        if d["mono"]:
            riga(FAINT, self.L("ctl.mono"), str(len(d["mono"])), voce="mono")
        if d.get("f24"):
            riga(AMBRA, self.L("ctl.f24"), str(len(d["f24"])), self.L("ctl.a16"), self.riporta_a16, "f24",
                 desc=self.L("ctl.f24.d"))
        if d["lossy"][0]:
            riga(FAINT, self.L("ctl.lossy"), f"{d['lossy'][0]} · {peso(d['lossy'][1])}", voce="lossy")
        if ign:
            r = tk.Frame(c, bg=CARD)
            r.pack(anchor="w", pady=(6, 0))
            tk.Label(r, text=self.L("ctl.ignorate", len(ign)), bg=CARD, fg=FAINT, font=font(10)).pack(side="left")
            m = tk.Label(r, text=self.L("ctl.mostra"), bg=CARD, fg=BLU, font=font(10, "bold"), cursor="hand2")
            m.pack(side="left", padx=6)
            m.bind("<Button-1>", lambda e: self._ignora(None))
            m.tasto = lambda: self._ignora(None)
        # (1.1) tolta la riga "Non controllati: …": le spunte sopra lo dicono già
        if d.get("memo") and not sistemando:
            tk.Label(c, text=self.L("ctl.memo", d["memo"]), bg=CARD, fg=FAINT,
                     font=font(10), justify="left", wraplength=600).pack(anchor="w", pady=(4, 0))

        # resoconto: i file di ogni voce, in sezioni che si aprono e si chiudono
        el = d["elenchi"]
        sezioni = [("vuote", self.L("ctl.vuote"), d["vuote"], el.get("vuote", [])),
                   ("lunghi", self.L("ctl.lunghi"), d["lunghiN"], d["lunghi"]),
                   ("tagmanc", self.L("ctl.tagmanc"), d.get("tagCartN", 0),
                    [f"{c}  ·  " + self.L("ctl.tagmanc.riga", n, ", ".join(self.L("ctl.campo." + x) for x in campi))
                     for n, campi, c in d.get("tagCart", [])]),
                   ("rotti", self.L("ctl.rotti"), d["rotti"] or 0, el.get("rotti", [])),
                   ("doppioni", self.L("ctl.doppioni"), d["dop"] or 0, el.get("doppioni", [])),
                   ("mono", self.L("ctl.mono"), len(d["mono"] or []), d["mono"] or []),
                   ("f24", self.L("ctl.f24"), len(d.get("f24") or []), d.get("f24") or []),
                   ("lossy", self.L("ctl.lossy"), d["lossy"][0], el.get("lossy", []))]
        sezioni = [s for s in sezioni if s[2] and s[0] not in ign]
        if sezioni:
            rh = tk.Frame(c, bg=CARD)
            rh.pack(fill="x", pady=(10, 0))
            tk.Label(rh, text=self.L("ctl.resoconto"), bg=CARD, fg=FG,
                     font=serif(14)).pack(side="left")
            if self.ctl_sezioni_aperte:
                # (1.1) con una sezione aperta (anche di migliaia di righe) si richiude tutto da qui
                rid = tk.Label(rh, text="▴ " + self.L("ctl.riduci"), bg=CARD, fg=BLU,
                               font=font(10, "bold"), cursor="hand2")
                rid.pack(side="right")

                def riduci(_e=None):
                    self.ctl_sezioni_aperte.clear()
                    self._ctl_risultati()
                rid.bind("<Button-1>", riduci)
            fr = tk.Frame(c, bg=LOG_BG)
            fr.pack(fill="x", pady=(6, 0))
            txt = tk.Text(fr, height=14, bg=LOG_BG, fg=LOG_FG, font=font(9, "normal", F_MONO), relief="flat", bd=0,
                          wrap="none", padx=10, pady=8, cursor="arrow", highlightthickness=0)
            sy = tk.Scrollbar(fr, command=txt.yview, width=10, bg=BG, troughcolor=LOG_BG, relief="flat", bd=0)
            txt.configure(yscrollcommand=sy.set)
            sy.pack(side="right", fill="y")
            txt.pack(side="left", fill="both", expand=True)
            aperte = self.ctl_sezioni_aperte
            for chiave, titolo, nn, righe in sezioni:
                head = "h_" + chiave
                corpo = "b_" + chiave
                aperta = chiave in aperte
                txt.insert("end", ("[-] " if aperta else "[+] ") + f"{titolo}  ({nn})\n", (head,))
                for x in righe:
                    txt.insert("end", "    " + x + "\n", (corpo,))
                if nn > len(righe):
                    txt.insert("end", "    " + self.L("ctl.altri", nn - len(righe)) + "\n", (corpo,))
                txt.tag_configure(head, foreground=FG, font=font(9, "bold", F_MONO))
                txt.tag_configure(corpo, elide=not aperta)

                def apri(_e, k=chiave):
                    if k in self.ctl_sezioni_aperte:
                        self.ctl_sezioni_aperte.discard(k)
                    else:
                        self.ctl_sezioni_aperte.add(k)
                    self._ctl_risultati()
                txt.tag_bind(head, "<Button-1>", apri)
                txt.tag_bind(head, "<Enter>", lambda e: txt.configure(cursor="hand2"))
                txt.tag_bind(head, "<Leave>", lambda e: txt.configure(cursor="arrow"))
            txt.configure(state="disabled")

    # ── SUONO ───────────────────────────────────────────────────────────────
    def _p_suono(self, f):
        # (1.1) ogni strumento: nome, cosa fa, Come funziona, Opzioni e i pulsanti
        c = self._strumento(f, self.L("rs.label"), self.L("rs.sotto"), "ricampiona",
                            lambda: self._opzioni(self.L("rs.label"), self._opz_ricampiona,
                                                  ("Guide EN-ITA.html", "s3")))
        self.wid["rs_btn"] = self._azioni(c, (self.L("act.preview"), lambda: self.start_resample(True), self.col_sez, False),
                                          (self.L("act.avvia"), lambda: self.start_resample(False), self.col_sez, True))
        if not self.boot_running and not self.rs_ok():
            # spiego perché il pulsante è spento
            tk.Label(c, text=self.L("rs.nosox"), bg=CARD, fg=AMBRA, font=font(10), justify="left",
                     wraplength=600).pack(anchor="w", pady=(4, 0))
        self._slot(f, "ricampiona")

        c = self._strumento(f, self.L("norm.params"), self.L("norm.sotto"), "normalizza",
                            lambda: self._opzioni(self.L("norm.params"), self._opz_normalizza,
                                                  ("Guide EN-ITA.html", "s1")), pady=(16, 8))
        self.wid["nm_btn"] = self._azioni(c, (self.L("act.preview"), lambda: self.start_normalize(True), self.col_sez, False),
                                          (self.L("act.avvia"), lambda: self.start_normalize(False), self.col_sez, True))
        self._slot(f, "normalizza")

    def _titoletto(self, c, chiave):
        tk.Label(c, text=self.L(chiave), bg=CARD, fg=FG, font=serif(13)).pack(anchor="w", pady=(2, 4))

    def _riga(self, c, chiave, pady=(0, 10)):
        """(1.1) Riga delle Opzioni: nome a sinistra (colonna fissa), scelta a destra."""
        r = tk.Frame(c, bg=CARD)
        r.pack(fill="x", pady=pady)
        r.columnconfigure(0, minsize=px(200))
        nome = tk.Label(r, text=self.L(chiave), bg=CARD, fg=MUTED, font=serif(13), anchor="w")
        nome.grid(row=0, column=0, sticky="w")
        destra = tk.Frame(r, bg=CARD)
        destra.nome = nome
        destra.grid(row=0, column=1, sticky="w")
        return r, destra

    def _scelta_flac(self, c, chiave):
        """(1.1) Compressione FLAC di Salute (Riporta a 16 bit e Correggi): 8 o 5."""
        r, destra = self._riga(c, "flac.liv", pady=(0, 2))
        Segmenti(destra, self.v[chiave], [(8, self.L("flac.8")), (5, self.L("flac.5"))]).pack(anchor="w")
        tk.Label(r, text=self.L("flac.liv.h"), bg=CARD, fg=FAINT, font=font(9)).grid(row=1, column=1, sticky="w", pady=(2, 8))

    def _opz_ricampiona(self, c):
        r, d = self._riga(c, "rs.freq")
        Segmenti(d, self.v["resampleTarget"], [(48000, "48 kHz"), (44100, "44.1 kHz"), (0, self.L("cv.uguale"))]).pack(anchor="w")
        self.wid["rs_hint"] = Suggerimento([r], "")
        r, d = self._riga(c, "cv.formato")
        Segmenti(d, self.v["convFormato"], [("same", self.L("cv.uguale")), ("flac", "FLAC"), ("aiff", "AIFF"),
                                            ("wav", "WAV")]).pack(anchor="w")
        Suggerimento([r], self.L("cv.formato.h"))
        # compressione FLAC: anche con "Uguale", perché i FLAC ricampionati si riscrivono
        self.wid["flac_box"] = tk.Frame(c, bg=CARD)
        self.wid["flac_box"].pack(fill="x")
        r, d = self._riga(c, "cv.bit")
        Segmenti(d, self.v["convBits"], [(0, self.L("cv.uguale")), (24, "24 bit"), (16, "16 bit")]).pack(anchor="w")
        self.wid["bit_hint"] = Suggerimento([r], "")
        self.wid["cv_niente"] = tk.Label(c, bg=CARD, fg=AMBRA, font=font(10), justify="left", wraplength=560)
        self.wid["cv_niente"].pack(anchor="w", pady=(0, 6))
        self.wid["cv_linea"] = tk.Frame(c, bg=BORDER, height=1)       # l'avviso "niente da cambiare" sta qui sopra
        self.wid["cv_linea"].pack(fill="x", pady=(0, 10))
        self._hint_freq()
        self._riga_originali(c, "resampleInplace", "opz.rs.copia", "rs.inplace.off", "confirm.rs.body")
        Cursore(c, self.rs_jobs, self.L("norm.jobs"), 1, 8, 1, "%.0f",
                self.L("ui.processi.h", max(2, min(6, self.cores // 2)))).pack(fill="x", pady=(10, 4))

    def _opz_normalizza(self, c):
        # (1.1) ogni scelta è una riga: nome a sinistra, voci a destra, stesso carattere per tutte
        Cursore(c, self.v["targetLUFS"], self.L("norm.target"), -24, -9, 0.5, "%.1f LUFS",
                self.L("norm.target.h")).pack(fill="x", pady=(0, 10))
        Cursore(c, self.v["ceiling"], self.L("norm.ceiling"), -3, 0, 0.1, "%.1f dBTP",
                self.L("norm.ceiling.h")).pack(fill="x", pady=(0, 10))
        r, d = self._riga(c, "opz.lr")
        Segmenti(d, self.v["lrEnabled"], [(False, self.L("opz.lr.no")), (True, self.L("opz.lr.si"))]).pack(anchor="w")
        self.wid["lr"] = Suggerimento([r], self.L("norm.lr.on") if self.v["lrEnabled"].get() else self.L("norm.lr.off"))
        soglia = tk.Frame(c, bg=CARD)
        soglia.pack(fill="x")
        Cursore(soglia, self.v["lrThreshold"], self.L("norm.lrthr"), 0, 3, 0.1, "%.1f dB",
                self.L("norm.lrthr.hint")).pack(fill="x", pady=(0, 10))
        # (1.1) sopra il suono, sotto come lavora
        linea = tk.Frame(c, bg=BORDER, height=1)
        linea.pack(fill="x", pady=(0, 10))

        def mostra_soglia(*_a):          # la soglia serve solo se si corregge
            if not soglia.winfo_exists():
                return
            if self.v["lrEnabled"].get():
                soglia.pack(fill="x", before=linea)
            else:
                soglia.pack_forget()
        lega(soglia, self.v["lrEnabled"], mostra_soglia)
        mostra_soglia()
        r, d = self._riga(c, "opz.gia")
        Segmenti(d, self.v["normSaltaGia"], [(True, self.L("opz.salta")), (False, self.L("opz.rifai"))]).pack(anchor="w")
        Suggerimento([r], self.L("norm.gia.h"))
        self._riga_originali(c, "normInplace", "opz.norm.copia", "norm.inplace.off", "confirm.norm.body")
        Cursore(c, self.jobs, self.L("norm.jobs"), 1, max(4, self.cores), 1, "%.0f",
                self.L("ui.processi.h", self.jobs_consigliati)).pack(fill="x", pady=(10, 4))

    def _riga_originali(self, c, chiave, copia, aiuto, conferma):
        """(1.1) Originali: copia (di base) o Sovrascrivi, in rosso, che chiede conferma."""
        r, d = self._riga(c, "opz.orig", pady=(0, 2))
        Segmenti(d, self.v[chiave], [(False, self.L(copia)), (True, self.L("opz.sovrascrivi"))],
                 on_change=lambda: self._conferma_inplace(chiave, conferma), colori={True: ROSSO}).pack(anchor="w")
        Suggerimento([r], self.L(aiuto))
        avviso = tk.Label(r, bg=CARD, fg=ROSSO, font=font(9), justify="left", wraplength=380)

        def aggiorna(*_a):
            if avviso.winfo_exists():
                if self.v[chiave].get():
                    avviso.config(text=self.L("rs.inplace.on"))
                    avviso.grid(row=1, column=1, sticky="w", pady=(3, 0))
                else:
                    avviso.grid_remove()
        lega(avviso, self.v[chiave], aggiorna)
        aggiorna()

    def conv_suffisso(self):
        """Suffisso della cartella di uscita, uguale a quello di convert.py."""
        parti = []
        fmt = self.v["convFormato"].get()
        if fmt != "same":
            parti.append(fmt.upper())
        rt = int(self.v["resampleTarget"].get())
        if rt:
            parti.append("48k" if rt == 48000 else "441k")
        bits = int(self.v["convBits"].get())
        if bits:
            parti.append("%dbit" % bits)
        return "-".join(parti)

    def _hint_freq(self):
        wid = getattr(self, "wid", {})
        w = wid.get("rs_hint")
        if w:                              # il suggerimento segue la voce scelta, come sul Mac
            rt = int(self.v["resampleTarget"].get())
            w.testo = self.L("cv.freq.0" if rt == 0 else "rs.freq.48" if rt == 48000 else "rs.freq.441")
        w = wid.get("bit_hint")
        if w:
            w.testo = self.L("cv.bit.16" if int(self.v["convBits"].get()) == 16 else "cv.bit.h")
        w = wid.get("cv_niente")
        if w and w.winfo_exists():
            # (1.1) l'avviso occupa spazio solo quando serve
            if self.conv_suffisso():
                w.pack_forget()
            else:
                w.config(text=self.L("cv.niente"))
                dopo = wid.get("cv_linea")
                if dopo is not None and dopo.winfo_exists():
                    w.pack(anchor="w", pady=(0, 10), before=dopo)
                else:
                    w.pack(anchor="w", pady=(0, 6))
        box = wid.get("flac_box")
        if box and box.winfo_exists():
            vuoto = not box.winfo_children()
            serve = self.v["convFormato"].get() in ("flac", "same")
            if serve and vuoto:
                Cursore(box, self.v["convFlacLivello"], self.L("cv.flac"), 0, 8, 1, "%.0f",
                        self.L("cv.flac.h")).pack(fill="x", pady=(4, 6))
            elif not serve and not vuoto:
                for x in box.winfo_children():
                    x.destroy()
                box.config(height=1)
        if "rs_btn" in wid:
            self.aggiorna_stato()

    def _hint_lr(self):
        lr = getattr(self, "wid", {}).get("lr")      # (1.1) il suggerimento della riga L/R
        if isinstance(lr, Suggerimento):
            lr.testo = self.L("norm.lr.on") if self.v["lrEnabled"].get() else self.L("norm.lr.off")

    def _conferma_inplace(self, chiave, corpo):
        """Accendere "sovrascrivi gli originali" chiede conferma, come sul Mac."""
        if not self.v[chiave].get():
            return
        ok = self.chiedi(self.L("confirm.overwrite.title"), self.L(corpo),
                         self.L("confirm.yes"), self.L("confirm.no"), pericolo=True)
        if not ok:
            self.v[chiave].set(False)

    # ── ORDINE ──────────────────────────────────────────────────────────────
    def _p_ordine(self, f):
        # (1.1) Pulizia, Rinomina e Tag: nome, cosa fa, Opzioni e il pulsante
        c = self._strumento(f, self.L("str.pulizia"), self.L("cl.sotto"), "pulizia",
                            lambda: self._opzioni(self.L("str.pulizia"), self._opz_pulizia))
        self.wid["cl_btn"] = self._azioni(
            c, (self.L("cl.delete") if self.v["pulCancella"].get() else self.L("cl.quar"),
                lambda: self.start_cleanup(False), ROSSO if self.v["pulCancella"].get() else self.col_sez, True))
        self._slot(f, "pulizia")

        c = self._strumento(f, self.L("str.rinomina"), self.L("ren.sotto"), "rinomina",
                            lambda: self._opzioni(self.L("str.rinomina"), self._opz_rinomina), pady=(16, 8))
        self.wid["ren_btn"] = self._azioni(c, (self.L("act.apply"), lambda: self.start_rename(False), self.col_sez, True))
        self._slot(f, "rinomina")

        c = self._strumento(f, self.L("str.tag"), self.L("tag.sotto"), "tag",
                            lambda: self._opzioni(self.L("str.tag"), self._opz_tag), pady=(16, 8))
        # (1.1) i tag tolti non si recuperano: l'anteprima dice quali, file per file
        self.wid["tag_btn"] = self._azioni(c, (self.L("act.preview"), lambda: self.start_tags(True), self.col_sez, False),
                                           (self.L("act.apply"), self.chiedi_tag, self.col_sez, True))
        self._slot(f, "tag")

    def _opz_pulizia(self, c):
        self._titoletto(c, "cl.what")
        for k, tt, h in [("pulDotUnderscore", self.L("cl.dotunder"), self.L("cl.dotunder.h")),
                         ("pulDsStore", self.L("cl.dsstore"), self.L("cl.dsstore.h")),
                         ("pulNonAudio", self.L("cl.nonaudio"), self.L("cl.nonaudio.h")),
                         ("pulCustom", self.L("cl.custom"), self.L("cl.custom.h"))]:
            Spunta(c, self.v[k], tt, h).pack(fill="x", pady=4)
        e = tk.Entry(c, textvariable=self.v["pulExt"], bg=BG, fg=FG, insertbackground=FG, relief="flat",
                     font=font(11), highlightthickness=1, highlightbackground=BORDER, highlightcolor=BLU)
        Suggerimento([e], self.L("cl.custom.note"))
        r, d = self._riga(c, "cl.mode", pady=(8, 4))

        def mostra_estensioni(*_a):          # il campo serve solo con la spunta, come sul Mac
            if not e.winfo_exists():
                return
            if self.v["pulCustom"].get():
                e.pack(fill="x", padx=(28, 0), pady=(2, 10), ipady=4, before=r)
            else:
                e.pack_forget()
        lega(e, self.v["pulCustom"], mostra_estensioni)
        mostra_estensioni()
        Segmenti(d, self.v["pulCancella"], [(False, self.L("cl.mode.quar")), (True, self.L("cl.mode.del"))]).pack(anchor="w")
        Suggerimento([r], self.L("cl.mode.quar.h"))
        self.wid["cl_hint"] = tk.Label(c, bg=CARD, font=font(10), justify="left", wraplength=560)
        self.wid["cl_hint"].pack(anchor="w")
        self._hint_pulizia()

    def _opz_rinomina(self, c):
        self._titoletto(c, "ren.gruppo.car")
        for k, tt, h in [("renSpeciali", "ren.special", "ren.special.h"),
                         ("renBackslash", "ren.backslash", "ren.backslash.h"),
                         ("renUnderscore", "ren.underscore", "ren.underscore.h"),
                         ("renMarcatori", "ren.markers", "ren.markers.h"),
                         ("renVirgola", "ren.comma", "ren.comma.h"),
                         ("renSpazi", "ren.spaces", "ren.spaces.h")]:
            Spunta(c, self.v[k], self.L(tt), self.L(h)).pack(fill="x", pady=3)
        tk.Frame(c, bg=BORDER, height=1).pack(fill="x", pady=(10, 8))
        self._titoletto(c, "ren.gruppo.maiusc")
        for k, tt, h in [("renCapCartelle", "ren.capfold", "ren.capfold.h"),
                         ("renCapFile", "ren.capfile", "ren.capfile.h")]:
            Spunta(c, self.v[k], self.L(tt), self.L(h)).pack(fill="x", pady=3)

    def _opz_tag(self, c):
        # (1.1) a righe come Normalizza: nome a sinistra, voci a destra
        def riga(dove, chiave, var, no, si, aiuto):
            r, d = self._riga(dove, chiave)
            Segmenti(d, self.v[var], [(False, self.L(no)), (True, self.L(si))]).pack(anchor="w")
            Suggerimento([r], self.L(aiuto))
            return r
        riga(c, "opz.meta", "tagPulisci", "opz.meta.tutti", "opz.meta.std", "tag.pulisci.h")
        sub = tk.Frame(c, bg=CARD)
        riga(sub, "opz.meta.bpm", "tagExtra", "opz.togli", "opz.tieni", "tag.extra")
        riga(sub, "opz.meta.dj", "tagDJ", "opz.togli", "opz.tieni", "tag.dj.h")
        # (1.1) commenti: tutti, o solo quello che scrive Mixed In Key
        dopo = riga(c, "opz.commenti", "tagCommenti", "opz.tieni", "opz.commenti.mik", "tag.commenti.h")
        riga(c, "ren.gruppo.maiusc", "tagMaiuscole", "opz.lr.no", "opz.lr.si", "tag.maiuscole.h")
        self.wid["tag_sub"], self.wid["tag_mai"] = sub, dopo     # le due righe in più vanno prima
        self._mostra_tag_extra()

    def _mostra_tag_extra(self):
        sub, mai = self.wid.get("tag_sub"), self.wid.get("tag_mai")
        if not sub or not sub.winfo_exists():
            return
        if self.v["tagPulisci"].get():
            sub.pack(fill="x", before=mai)
        else:
            sub.pack_forget()

    def _hint_pulizia(self):
        w = getattr(self, "wid", {}).get("cl_hint")
        if w and w.winfo_exists():
            cancella = self.v["pulCancella"].get()
            # (1.1) resta solo l'avviso quando si cancella davvero
            w.config(text=self.L("cl.mode.del.h") if cancella else "", fg=AMBRA)
            b = self.wid.get("cl_btn")
            if b and b[0].winfo_exists():
                b[0].config(text=self.L("cl.delete") if cancella else self.L("cl.quar"))
                b[0].colore = ROSSO if cancella else self.col_sez
                b[0]._colora(False)

    # ── SALUTE ──────────────────────────────────────────────────────────────
    def _salute_click(self, quale):
        if self.running and self.op == quale:
            self.interrompi()
        elif not self.running:
            self.start_health(quale)

    def _mostra_coppie(self):
        f = self.wid.get("coppie")
        if not f or not f.winfo_exists():
            return
        for w in f.winfo_children():
            w.destroy()
        if not self.coppie:
            return
        c = self._card(f)
        tk.Label(c, text=f"{self.L('sal.coppie')} ({len(self.coppie)})", bg=CARD, fg=FG,
                 font=font(11, "bold")).pack(anchor="w", pady=(0, 6))
        for a, b, sim in self.coppie[:300]:
            r = tk.Frame(c, bg=CARD)
            r.pack(fill="x", pady=3)
            tk.Label(r, text=f"{sim}% — {a}", bg=CARD, fg=FG, font=font(10), anchor="w",
                     justify="left", wraplength=620).pack(anchor="w")
            tk.Label(r, text=f"↔ {b}", bg=CARD, fg=MUTED, font=font(10), anchor="w",
                     justify="left", wraplength=620).pack(anchor="w")
        tk.Label(c, text=self.L("sal.coppie.nota"), bg=CARD, fg=FAINT, font=font(10),
                 justify="left", wraplength=620).pack(anchor="w", pady=(8, 0))

    # ── AVVIO VELOCE ────────────────────────────────────────────────────────
    def _p_avvio(self, f):
        c = self._card(f)
        tk.Label(c, text=f"{self.L('avvio.usa')} “{self.preset_attivo()['nome']}”", bg=CARD, fg=testo_sez(self.col_sez),
                 font=font(11, "bold")).pack(anchor="w", pady=(0, 6))
        # (1.1) le fasi vere, nell'ordine in cui girano; quelle spente non compaiono
        fasi = [("salute", S_SALUTE, "sez.salute", self.v["salRotti"].get() or self.v["salDoppioni"].get()),
                ("ordine", S_ORDINE, "str.pulizia", bool(self._tipi_pulizia())),
                ("suono", S_SUONO, "rs.label", bool(self.conv_suffisso())),
                ("suono", S_SUONO, "norm.params", True),
                ("ordine", S_ORDINE, "str.rinomina", bool(self.ops_rinomina())),
                ("ordine", S_ORDINE, "str.tag", bool(self.ops_tag()))]
        for ic, col, k in [x[:3] for x in fasi if x[3]]:
            r = tk.Frame(c, bg=CARD)
            r.pack(anchor="w", pady=2)
            icona_(r, ic, "#ffffff", CARD, 22, fondo=col).pack(side="left", padx=(0, 8))
            tk.Label(r, text=self.L(k), bg=CARD, fg=FG, font=font(11)).pack(side="left")
        tk.Frame(c, bg=CARD, height=px(6)).pack()
        self._aiuto(c, "avvio")        # (1.1) dice anche che chiede conferma: niente riga a parte
        r = tk.Frame(c, bg=CARD)
        r.pack(fill="x", pady=(0, 4))
        if self.avvio_calcolo:
            tk.Label(r, text=self.L("avv.preparo"), bg=CARD, fg=MUTED, font=font(11)).pack(anchor="w")
        else:
            self.wid["avvio_btn"] = Bottone(r, self.L("avvio.vai"), self.prepara_avvio, colore=self.col_sez)
            self.wid["avvio_btn"].pack(anchor="w")
        self._slot(f, "avvio", "ricampiona", "normalizza", "pulizia", "rinomina", "tag", "doppioni", "rotti")

    # ════════════════════════════════════════════════════════════════════════
    #  stato dei pulsanti e riquadro di avanzamento
    # ════════════════════════════════════════════════════════════════════════
    def aggiorna_stato(self):
        cart = self.folder is not None
        libero = not self.running
        for b in self.wid.get("rs_btn", []):
            b.abilita(cart and libero and self.rs_ok() and bool(self.conv_suffisso()))
        if "ctl_btn" in self.wid and self.wid["ctl_btn"].winfo_exists():
            self.wid["ctl_btn"].abilita(cart and libero and self.py_ok and not self.ctl_running)
        for b in self.wid.get("nm_btn", []):
            b.abilita(cart and libero and self.env_ok())
        # Pulizia e Rinomina: spenti se non c'è niente di spuntato
        pul = any(self.v[k].get() for k in ("pulDotUnderscore", "pulDsStore", "pulNonAudio", "pulCustom"))
        for b in self.wid.get("cl_btn", []):
            if b.winfo_exists():
                b.abilita(cart and libero and pul)
        for b in self.wid.get("ren_btn", []):
            if b.winfo_exists():
                b.abilita(cart and libero and bool(self.ops_rinomina()))
        for b in self.wid.get("tag_btn", []):
            if b.winfo_exists():
                b.abilita(cart and libero and bool(self.ops_tag()))
        for b in self.wid.get("rip_btn", []):
            if b.winfo_exists():
                b.abilita(cart and libero and self.env_ok() and not self.ctl_running)
        if "scegli" in self.wid and self.wid["scegli"].winfo_exists():
            self.wid["scegli"].abilita(libero)
        if "avvio_btn" in self.wid and self.wid["avvio_btn"].winfo_exists():
            self.wid["avvio_btn"].abilita(cart and libero and self.env_ok())
        for quale, chiave, testo, col in [("doppioni", "dop_btn", "sal.cerca.doppioni", ACCENT),
                                          ("rotti", "rot_btn", "sal.cerca.rotti", AMBRA)]:
            b = self.wid.get(chiave)
            if not b or not b.winfo_exists():
                continue
            if self.running and self.op == quale:
                # solo il pulsante premuto diventa "Interrompi"
                b.config(text=self.L("sal.interrompi"))
                b.colore = ROSSO
                b.abilita(True)
            else:
                b.config(text=self.L(testo))
                b.colore = col
                b.abilita(cart and libero and self.env_ok())   # l'altro resta opaco
        self._hint_lr()
        self._pannello_avanzamento()
        self._aggiorna_status()

    def _pannello_avanzamento(self):
        for s in set(self.slot.values()):
            if s.winfo_exists():
                for w in s.winfo_children():
                    w.destroy()
        self.pw = None
        if not (self.running or self.finished) or self.op is None:
            return
        chiave = "salute_rip" if self.op == "salute" and getattr(self, "salute_da_rip", False) else self.op
        s = self.slot.get(chiave) or self.slot.get("avvio")
        if not s or not s.winfo_exists():
            return
        c = self._card(s)
        top = tk.Frame(c, bg=CARD)
        top.pack(fill="x")
        tk.Label(top, text=self.L("prog.preview") if self.is_dry else self.L("prog.progress"),
                 bg=CARD, fg=FG, font=serif(14)).pack(side="left")
        cont = tk.Label(top, bg=CARD, fg=FG, font=font(11, "normal", F_MONO))
        cont.pack(side="right")
        eta = tk.Label(top, bg=CARD, fg=AMBRA, font=font(10, "bold"))
        eta.pack(side="right", padx=10)
        if self.running:
            Bottone(top, self.L("ctrl.interrompi"), self.interrompi, colore=ROSSO,
                    pieno=False, piccolo=True).pack(side="right", padx=4)
            if self.op in ("normalizza", "ricampiona"):
                Bottone(top, self.L("ctrl.riprendi") if self.paused else self.L("ctrl.pausa"),
                        self.pausa, colore=AMBRA, pieno=False, piccolo=True).pack(side="right", padx=4)
        bar = ttk.Progressbar(c, style="D.Horizontal.TProgressbar", maximum=1000)
        bar.pack(fill="x", pady=(10, 6))
        chips = tk.Frame(c, bg=CARD)
        chips.pack(fill="x", pady=(2, 6))
        lr = tk.Frame(c, bg=CARD)
        lr.pack(fill="x")
        tk.Label(lr, text="LOG", bg=CARD, fg=FAINT, font=font(9, "bold")).pack(side="left")
        nerr = tk.Label(lr, bg=CARD, fg=AMBRA, font=font(9, "bold"))
        nerr.pack(side="left", padx=8)
        box = tk.Frame(c, bg=LOG_BG)
        box.pack(fill="both", pady=(6, 0))
        # (1.1) le righe lunghe vanno a capo rientrate, come sul Mac (prima si tagliavano)
        txt = tk.Text(box, height=10, bg=LOG_BG, fg=LOG_FG, font=font(9, "normal", F_MONO), relief="flat",
                      wrap="word", bd=0, padx=8, pady=6, insertbackground=FG, highlightthickness=0)
        sy = tk.Scrollbar(box, command=txt.yview, width=10, bg=BG, troughcolor=LOG_BG, relief="flat", bd=0)
        txt.configure(yscrollcommand=sy.set)
        sy.pack(side="right", fill="y")
        txt.pack(side="left", fill="both", expand=True)
        txt.tag_configure("fail", foreground=AMBRA)
        txt.tag_configure("riga", lmargin2=px(18))
        # (1.1) sotto il registro: file non riusciti a sinistra, "Mostra dettagli" a destra.
        # Nelle anteprime l'elenco dei file si vede sempre: la spunta non serve
        sotto = tk.Frame(c, bg=CARD)
        sotto.pack(fill="x", pady=(8, 0))
        if not self.is_dry:
            sp = Spunta(sotto, self.v["mostraDettagli"], self.L("det.mostra"), self.L("det.mostra.h"),
                        on_change=self._riempi_log, colore=self.col_sez)
            sp.config(padx=5, pady=2)
            sp.pack(side="right")
            sp.tasto = sp._clic
        warn = tk.Label(sotto, bg=CARD, fg=AMBRA, font=font(10))
        warn.pack(side="left")
        self.pw = dict(cont=cont, eta=eta, bar=bar, chips=chips, nerr=nerr, txt=txt, warn=warn)
        self._riempi_log()
        self._aggiorna_numeri()

    def _righe_log(self):
        """Le righe da mostrare: i dettagli solo con la spunta accesa."""
        if self.v["mostraDettagli"].get():
            return self.log_lines
        return [r for r in self.log_lines if not isinstance(r, Dettaglio)]

    def _riempi_log(self):
        if not self.pw:
            return
        t = self.pw["txt"]
        t.config(state="normal")
        t.delete("1.0", "end")
        for r in self._righe_log()[-3000:]:
            t.insert("end", r + "\n", ("riga", "fail") if self._riga_errore(r) else ("riga",))
        t.see("end")
        t.config(state="disabled")

    def _aggiungi_log_vista(self, riga):
        if not self.pw or (isinstance(riga, Dettaglio) and not self.v["mostraDettagli"].get()):
            return
        t = self.pw["txt"]
        if not t.winfo_exists():
            return
        t.config(state="normal")
        t.insert("end", riga + "\n", ("riga", "fail") if self._riga_errore(riga) else ("riga",))
        if int(t.index("end-1c").split(".")[0]) > 3000:
            t.delete("1.0", "500.0")
        t.see("end")
        t.config(state="disabled")

    def _aggiorna_numeri(self):
        if not self.pw or not self.pw["cont"].winfo_exists():
            return
        p = self.pw
        if self.op in ("rinomina", "pulizia"):     # avanzano per cartelle: percentuale
            p["cont"].config(text=f"{round(100 * self.done / self.total) if self.total else 0}%")
        elif self.op == "salute" and not self.total:
            p["cont"].config(text="")          # operazioni istantanee (es. Togli, Elimina)
        else:
            p["cont"].config(text=f"{self.done} / {self.total}")
        if self.running:
            self.eta = self._fmt_eta(self.stima.secondi())     # scende secondo per secondo
        p["eta"].config(text=self.eta if self.running else "")
        if self.total:
            p["bar"]["value"] = 1000 * self.done / self.total
        elif self.finished:
            p["bar"]["value"] = 1000
        for w in p["chips"].winfo_children():
            w.destroy()
        if not self.is_dry:
            for k, n, col in self._contatori():
                if n:
                    tk.Label(p["chips"], text=f"{n} {self.L(k)}", bg=CARD_HI, fg=col, font=font(10, "bold"),
                             padx=8, pady=2).pack(side="left", padx=(0, 6))
        p["nerr"].config(text=f"{len(self.fails)} {self.L('log.errors')}" if self.fails else "")
        p["warn"].config(text=f"{len(self.fails)} {self.L('warn.fails')}" if self.fails else "")

    def _contatori(self):
        c = self.cnt
        op = self.op
        if op == "normalizza":
            return [("cnt.raised", c.get("alzati", 0), ACCENT), ("cnt.lowered", c.get("abbassati", 0), ACCENT),
                    ("cnt.unchanged", c.get("copiati", 0), MUTED), ("cnt.lronly", c.get("lr", 0), AMBRA),
                    ("cnt.gia", c.get("gia", 0), ACCENT), ("cnt.skipped", c.get("saltati", 0), MUTED)]
        if op == "ricampiona":
            return [("cnt.resampled", c.get("conv", 0), ACCENT), ("cnt.unchanged", c.get("copiati", 0), MUTED),
                    ("cnt.skipped", c.get("saltati", 0), MUTED)]
        if op == "rinomina":
            return [("cnt.renamed", c.get("ren", 0), ACCENT)]
        if op == "tag":
            return [("cnt.tagged", c.get("tag", 0), ACCENT)]
        if op == "pulizia":
            return [("cnt.deleted" if self.v["pulCancella"].get() else "cnt.quarantined", c.get("ok", 0), ACCENT)]
        if op == "doppioni":
            return [("cnt.pairs", len(self.coppie), ACCENT)]
        if op in ("rotti", "salute"):
            return [("cnt.repaired", c.get("riparati", 0), ACCENT), ("cnt.quarantined", c.get("quar", 0), AMBRA)]
        return []

    # ════════════════════════════════════════════════════════════════════════
    #  esecuzione dei motori
    # ════════════════════════════════════════════════════════════════════════
    def log(self, riga):
        self.log_lines.append(riga)
        if len(self.log_lines) > 20000:         # librerie grandi: i primi a uscire sono i dettagli
            via, resto = 2000, []
            for r in self.log_lines:
                if via and isinstance(r, Dettaglio):
                    via -= 1
                else:
                    resto.append(r)
            self.log_lines = resto if len(resto) <= 20000 else resto[2000:]
        self._aggiungi_log_vista(riga)

    def dettaglio(self, riga):
        """(1.1) Riga su un singolo file: si vede solo con "Mostra dettagli". Nelle
        anteprime l'elenco dei file è il risultato, quindi si vede sempre."""
        self.log(riga if self.is_dry else Dettaglio(riga))

    # righe dei dettagli (1.1), uguali a quelle del Mac
    def _det_norm(self, cat, lufs, gain, sx, dx, file):
        """"−22.7 → −16.0 LUFS (+6.7 dB)" e, se serve, la correzione dei canali."""
        if cat == "gia":
            return f"{file} · {self.L('det.gia')}"
        if cat == "saltato":
            return f"{file} · {self.L('det.fatto')}"
        try:
            i, g, l, r = float(lufs), float(gain), float(sx), float(dx)
        except ValueError:
            return file
        if abs(g) >= 0.005:
            s = f"{file} · {num1(i)} → {num1(i + g)} LUFS ({num1(g, True)} dB)"
        else:
            s = f"{file} · {num1(i)} LUFS, {self.L('det.giusto')}"
        if abs(l) >= 0.05 or abs(r) >= 0.05:
            s += f" · L {num1(l, True)} dB, R {num1(r, True)} dB"
        return s

    def _ant_norm(self, riga):
        """Righe "DRY …" dell'anteprima di Normalizza, scritte come i dettagli."""
        testa, sep, file = riga.partition(" : ")
        p = testa.split()
        if not sep or not p:
            return riga
        if p[0] == "[gia]":
            return self._det_norm("gia", "-", "-", "-", "-", file)
        if len(p) < 2:
            return riga
        g, l, r = "0", "0", "0"
        for x in p:
            if x.endswith("dB"):
                g = x[:-2]
            elif x.startswith("L="):
                l = x[2:]
            elif x.startswith("R="):
                r = x[2:]
        return self._det_norm("norm", p[1], g, l, r, file)

    @staticmethod
    def _det_conv(riga):
        """"WAV 96 kHz 24 bit -> FLAC 48 kHz 24 bit : file"."""
        testa, sep, file = riga.partition(" : ")
        return f"{file} · {testa.replace(' -> ', ' → ')}" if sep else riga

    def _det_tag(self, corpo):
        """"<tolti> <maiuscole> <percorso>\\t<nomi tolti>[\\t<commenti: prima␟dopo␞…>]"."""
        campi = corpo.split("\t")
        p = campi[0].split(" ", 2)
        if len(p) != 3:
            return corpo
        nomi = campi[1] if len(campi) > 1 else ""
        try:
            tolti, cap = int(p[0]), int(p[1])
        except ValueError:
            tolti = cap = 0
        s = p[2]
        if tolti:
            s += " · " + (self.L("tag.log.tolto1") if tolti == 1 else self.L("tag.log.tolti", tolti))
            s += f" ({nomi})" if nomi else ""
        if cap:
            s += " · " + (self.L("tag.log.cap1") if cap == 1 else self.L("tag.log.cap", cap))
        for c in (campi[2].split("\x1e") if len(campi) > 2 else []):
            q = c.split("\x1f")
            if len(q) == 2:
                s += " · " + (self.L("tag.log.comm", q[0], q[1]) if q[1] else self.L("tag.log.comm.via", q[0]))
        return s

    def _inizia(self, op, dry):
        self.running, self.is_dry, self.op = True, dry, op
        self.finished, self.paused = False, False
        self.done = self.total = 0
        self.cnt, self.eta, self.start_t = {}, "", time.time()
        self.stima = StimaTempo()
        if op in ("normalizza", "ricampiona"):
            self.esito = None
            self._mostra_esito()
        if not self.avvio_in_corso:
            self.log_lines, self.fails = [], []
        self.aggiorna_stato()

    def _crea_controllo(self):
        self.control_dir = tempfile.mkdtemp(prefix="fonocleaner_ctrl_")
        return self.control_dir

    def _fine(self, then=None, messaggi=()):
        self.running = False
        self.finished = True
        self.paused = False
        self.eta = ""
        for m in messaggi:
            if m:
                self.log(m)
        if self.control_dir:
            shutil.rmtree(self.control_dir, ignore_errors=True)
            self.control_dir = None
        self.aggiorna_stato()
        self._mostra_esito()
        if then:
            self.after(50, then)

    def _progresso(self, resto):
        parti = resto.split()
        try:
            n, t = int(parti[0]), int(parti[1])
        except (ValueError, IndexError):
            return None
        self.done, self.total = n, t
        cat = parti[2] if len(parti) > 2 else None
        self.stima.passo(n, t, cat, StimaTempo.quota(parti))
        self.eta = self._fmt_eta(self.stima.secondi())
        return cat

    def _fmt_eta(self, s):
        if not s or s <= 0:
            return ""
        s = int(round(s))
        it = self.L.lang == "it"
        if s < 60:
            return f"~{max(1, s)} {'sec rimasti' if it else 'sec left'}"
        m = s // 60
        if m < 60:
            return f"~{m} min {'rimasti' if it else 'left'}"
        return f"~{m // 60} h {m % 60} min {'rimasti' if it else 'left'}"

    # (1.1) messaggi di errore dei motori nella lingua dell'app: i motori scrivono
    # un codice (PIENO_NORM, PIENO_16, INCOMPLETO) o un testo italiano fisso
    ERRORI_EN = {
        # primo avvio: preparazione degli strumenti
        "Scarico ffmpeg (ultima versione)...": "Downloading ffmpeg (latest version)...",
        "Estraggo ffmpeg...": "Extracting ffmpeg...",
        "Scarico sox...": "Downloading sox...",
        "Estraggo sox...": "Extracting sox...",
        "Installo mutagen...": "Installing mutagen...",
        "nessuna cartella": "no folder",
        "cartella non trovata": "folder not found",
        "impossibile entrare nella cartella": "can't open the folder",
        "non esiste": "doesn't exist",
        "elenco non trovato": "list not found",
        "percorso non valido": "invalid path",
        "mutagen non disponibile": "mutagen not available",
        "Manca il modulo mutagen (verrà installato dall'app).": "The mutagen module is missing (the app will install it).",
        "Niente da cambiare: scegli un formato, una frequenza o una profondità.":
            "Nothing to change: choose a format, a sample rate or a bit depth.",
        "ffmpeg scaricato ma non trovato nello zip.": "ffmpeg downloaded but not found in the zip.",
        "sox scaricato ma non trovato nello zip.": "sox downloaded but not found in the zip.",
        "mutagen non incluso nell'app: ricompila con compila.bat": "mutagen is not included in the app: rebuild with compila.bat",
    }
    PREFISSI_EN = (
        ("Download ffmpeg fallito:", "ffmpeg download failed:"),
        ("Download sox fallito:", "sox download failed:"),
        ("Installazione mutagen fallita:", "mutagen installation failed:"),
        ("motore sconosciuto:", "unknown engine:"),
        ("impossibile avviare:", "can't start:"),
    )

    # (1.1) i motivi scritti dai motori, nella lingua dell'app
    MOTIVI_EN = (
        ("non è un falso 24 bit", "not a fake 24-bit"),
        ("non leggibile", "unreadable"),
        ("formato non gestito", "unsupported format"),
        ("lettura troppo lenta", "reading too slow"),
        ("scrittura non riuscita", "couldn't write"),
        ("metadati non copiati", "metadata not copied"),
        ("tag non copiati", "tags not copied"),
        ("copia non uguale all'originale", "copy differs from the original"),
        ("non fatto (disco pieno)", "not done (disk full)"),
        ("disco pieno", "disk full"),
        ("non trovato", "not found"),
        ("formato non riparabile", "format can't be repaired"),
        ("non riparabile", "can't be repaired"),
        ("file rovinato: riparalo in Salute › File rotti", "damaged file: fix it in Health › Broken files"),
        ("verifica frequenza fallita", "sample rate check failed"),
        ("verifica bit fallita", "bit depth check failed"),
        ("verifica durata fallita", "length check failed"),
        ("troppo rovinato, ", "too damaged, "),
        (" s persi", " s lost"),
        (" invece di ", " instead of "),
    )
    INIZIO_EN = (
        ("disco pieno ", "disk full "),
        ("misura ", "measuring "),
        ("copia ", "copying "),
        ("scrittura ", "writing "),
        ("sostituzione ", "replacing "),
        ("illeggibile ", "unreadable "),
        ("esiste già ", "already exists: "),
    )

    def motivo(self, m):
        if self.L.lang == "en":
            for it, en in self.MOTIVI_EN:
                m = m.replace(it, en)
        return m

    def fallito(self, s):
        """Righe FAIL: "motivo | file" (Salute) o "tipo file (motivo)" (Normalizza e Converti)."""
        m, sep, file = s.partition(" | ")
        if sep and self.op in ("salute", "rotti"):
            return f"{file} · {self.motivo(m)}"
        if self.L.lang != "en" or self.op not in ("normalizza", "ricampiona"):
            return s
        for it, en in self.INIZIO_EN:
            if s.startswith(it):
                s = en + s[len(it):]
                break
        # il motivo è solo tra le parentesi in fondo: il nome del file non si tocca
        i = s.rfind(" (")
        return s[:i] + self.motivo(s[i:]) if s.endswith(")") and i >= 0 else s

    def _riga_errore(self, r):
        """Righe del registro da evidenziare: FAIL e messaggi di errore."""
        return r.startswith("FAIL") or r.startswith(self.L("log.error", "").rstrip())

    def traduci_motore(self, m):
        p = m.split(" ", 3)
        n = lambda i: int(p[i]) if len(p) > i and p[i].isdigit() else 0
        if p[0] == "PIENO_NORM":
            return self.L("err.pieno.norm", n(1), n(2))
        if p[0] == "PIENO_16":
            return self.L("err.pieno.16")
        if p[0] == "INCOMPLETO":
            return self.L("err.incompleto", n(1), n(2), p[3] if len(p) > 3 else "")
        if self.L.lang == "it":
            return m
        if m in self.ERRORI_EN:
            return self.ERRORI_EN[m]
        for it, en in self.PREFISSI_EN:
            if m.startswith(it):
                resto = m[len(it):].replace(". Controlla la connessione o l'antivirus, poi riapri l'app.",
                                            ". Check the connection or the antivirus, then reopen the app.")
                return en + resto
        if m.endswith(" non trovato"):
            return m[:-12] + " not found"
        return m

    def _riga_comune(self, riga):
        """Righe uguali per tutti i motori. True se gestita."""
        if riga.startswith("TOTAL "):
            self.stima.parti()                 # il tempo conta da quando i file sono contati
            try:
                self.total = int(riga[6:])
            except ValueError:
                pass
        elif riga.startswith("FAIL "):
            self.fails.append(riga[5:])
            self.log("FAIL: " + self.fallito(riga[5:]))
        elif riga.startswith("ERR "):
            self.log(self.L("log.error", self.traduci_motore(riga[4:])))
        elif riga.startswith("PULITI "):
            try:
                self.log(self.L("log.puliti", int(riga[7:])))
            except ValueError:
                pass
        elif riga.startswith("DONE"):
            p = riga.split()
            if len(p) >= 3:
                self.cnt["ok"], self.cnt["fail"] = int(p[1]), int(p[2])
        else:
            return False
        return True

    def _summary(self, riga):
        for tok in riga[8:].split():
            if "=" in tok:
                k, v = tok.split("=", 1)
                try:
                    self.cnt[k] = int(v)
                except ValueError:
                    pass

    # ── converti (ex ricampiona) ────────────────────────────────────────────
    def start_resample(self, dry, inplace=None, then=None):
        if not self.folder or self.running or not self.rs_ok():
            return False
        suff = self.conv_suffisso()
        if not suff:
            if not self.avvio_in_corso:
                self.log(self.L("cv.niente"))
            return False          # nell'Avvio veloce: fase saltata
        fmt = self.v["convFormato"].get()
        inplace = self.v["resampleInplace"].get() if inplace is None else inplace
        self._inizia("ricampiona", dry)
        self.log(self.L("log.start.rs.dry") if dry else self.L("log.start.rs", suff))
        args = ["--dir", str(self.folder), "--format", fmt,
                "--rate", str(int(self.v["resampleTarget"].get())),
                "--bits", str(int(self.v["convBits"].get())),
                "--inplace", "1" if inplace else "0",
                "--copy-unchanged", "0" if fmt == "same" else "1",
                "--flac-level", str(int(round(self.v["convFlacLivello"].get()))),
                "--jobs", str(int(self.rs_jobs.get())), "--control", self._crea_controllo(),
                "--sox", self.tools["sox"], "--ffmpeg", self.tools["ffmpeg"]]
        if dry:
            args.append("--dry-run")

        def riga(r):
            if self._riga_comune(r):
                pass
            elif r.startswith("PROGRESS "):
                self._progresso(r[9:])
            elif r.startswith("DRY "):
                self.dettaglio(self._det_conv(r[4:]))
            elif r.startswith("CONV "):            # (1.1) file convertito
                self.dettaglio(self._det_conv(r[5:]))
            elif r.startswith("COPIA "):           # (1.1) già a posto: copiato com'era
                self.dettaglio(r[6:] + " · " + self.L("det.copiato"))
            elif r.startswith("SKIP lossy "):
                self.log(self.L("cv.lossy") + " " + r[11:])
            elif r.startswith("SUMMARY "):
                self._summary(r)
            self._aggiorna_numeri()

        def fine(_rc):
            if dry:
                msg = [self.L("cv.anteprima.ok") + " " + str(self.cnt.get("conv", 0))]
            else:
                if not inplace:
                    self.esito = (Path(f"{self.folder}-{suff}"), "folder.openConv")
                dove = self.L("log.inplace.done", self.folder.name) if inplace else \
                    self.L("log.out", f"{self.folder.name}-{suff}")
                msg = [self.L("log.done", self.cnt.get("ok", 0), self.cnt.get("fail", 0)), dove]
            self._fine(then, msg)
        self.runner.start("convert", args, riga, fine)
        return True

    # ── normalizza ──────────────────────────────────────────────────────────
    def start_normalize(self, dry, inplace=None, then=None):
        if not self.folder or self.running or not self.env_ok():
            return False
        inplace = self.v["normInplace"].get() if inplace is None else inplace
        if not dry and not inplace and not self.avvio_in_corso and not self._spazio_ok_per(self.folder):
            if not self.chiedi(self.L("confirm.overwrite.title"), self._testo_spazio(self.folder),
                               self.L("confirm.yes"), self.L("confirm.no"), pericolo=True):
                return False
        self._inizia("normalizza", dry)
        self.log(self.L("log.start.norm.dry") if dry else self.L("log.start.norm"))
        args = ["--dir", str(self.folder), "--target", "%.1f" % self.v["targetLUFS"].get(),
                "--ceiling", "%.1f" % self.v["ceiling"].get(),
                "--lr-mode", "correggi" if self.v["lrEnabled"].get() else "off",
                "--lr-soglia", "%.1f" % self.v["lrThreshold"].get(), "--jobs", str(int(self.jobs.get())),
                "--formati", "wav aif aiff flac m4a", "--control", self._crea_controllo(),
                "--inplace", "1" if inplace else "0",
                "--salta-gia", "1" if self.v["normSaltaGia"].get() else "0",
                "--flac", "8",          # file più piccoli; il suono è identico
                "--ffmpeg", self.tools["ffmpeg"], "--ffprobe", self.tools["ffprobe"]]
        if dry:
            args.append("--dry-run")

        def riga(r):
            if self._riga_comune(r):
                pass
            elif r.startswith("PROGRESS "):
                cat = self._progresso(r[9:])
                if cat:
                    k = {"alzato": "alzati", "abbassato": "abbassati", "copiato": "copiati",
                         "lr": "lr", "saltato": "saltati", "gia": "gia"}.get(cat)
                    if k:
                        self.cnt[k] = self.cnt.get(k, 0) + 1
            elif r.startswith("GIA "):
                n = int(r[4:]) if r[4:].strip().isdigit() else 0
                if n:
                    self.log(self.L("log.gia", n, "%.1f" % self.v["targetLUFS"].get()))
            elif r.startswith("DRY "):
                self.dettaglio(self._ant_norm(r[4:]))
            elif r.startswith("FATTO "):
                # (1.1) "FATTO <cat> <lufs> <gain> <L> <R> <file>"
                q = r.split(" ", 6)
                if len(q) == 7:
                    self.dettaglio(self._det_norm(*q[1:]))
            elif r.startswith("SUMMARY "):
                self._summary(r)
            self._aggiorna_numeri()

        def fine(_rc):
            if dry:
                msg = [self.L("log.preview.done")]
            else:
                if not inplace:
                    self.esito = (Path(f"{self.folder}-NORM"), "folder.openNorm")
                dove = self.L("log.inplace.done", self.folder.name) if inplace else \
                    self.L("log.out", self.folder.name + "-NORM")
                det = [f"{n} {self.L(k)}" for k, n, _c in self._contatori() if n]
                msg = [self.L("log.done", self.cnt.get("ok", 0), self.cnt.get("fail", 0)), dove,
                       self.L("log.detail", ", ".join(det)) if det else ""]
            self._fine(then, msg)
        self.runner.start("normalize", args, riga, fine)
        return True

    def _testo_spazio(self, cartella):
        """(1.1) "Spazio insufficiente per la copia: servono X, liberi Y…"."""
        try:
            serve = sum(f.stat().st_size for f in Path(cartella).rglob("*") if f.is_file())
            liberi = shutil.disk_usage(Path(cartella).parent).free
            return self.L("spazio.copia.no", peso(serve), peso(liberi))
        except Exception:
            return self.L("avv.spazio.no")

    def _spazio_ok_per(self, cartella):
        try:
            serve = sum(f.stat().st_size for f in Path(cartella).rglob("*") if f.is_file())
            return serve < shutil.disk_usage(Path(cartella).parent).free
        except Exception:
            return True

    # ── pulizia ─────────────────────────────────────────────────────────────
    def _tipi_pulizia(self):
        t = []
        if self.v["pulDotUnderscore"].get():
            t.append("dotunderscore")
        if self.v["pulDsStore"].get():
            t.append("dsstore")
        if self.v["pulNonAudio"].get():
            t.append("nonaudio")
        if self.v["pulCustom"].get():
            t.append("custom")
        return t

    def start_cleanup(self, dry, then=None):
        if not self.folder or self.running:
            return False
        tipi = self._tipi_pulizia()
        if not tipi:
            if not self.avvio_in_corso:
                self.log_lines = [self.L("log.notypes")]
                self.op, self.finished = "pulizia", True
                self.aggiorna_stato()
            return False
        cancella = self.v["pulCancella"].get()
        self._inizia("pulizia", dry)
        self.bloccate = []
        self.log(self.L("log.start.cl.dry") if dry else self.L("log.start.cl"))
        args = ["--dir", str(self.folder), "--mode", "cancella" if cancella else "quarantena",
                "--tipi", " ".join(tipi)]
        if self.v["pulCustom"].get():
            args += ["--ext", self.v["pulExt"].get()]
        if dry:
            args.append("--dry-run")
        trovati = [0]

        def riga(r):
            if self._riga_comune(r):
                pass
            elif r.startswith("BLOCK "):
                self.bloccate.append(r[6:])
                self.log(self.L("log.blocked", r[6:]))
            elif r.startswith("HIT "):
                # "HIT <tipo> <percorso>": il file tolto (in anteprima, da togliere)
                q = r.split(" ", 2)
                if len(q) == 3:
                    self.dettaglio(q[2] + " · " + self.L("det.canc" if cancella else "det.quar"))
                    trovati[0] += 1
            elif r.startswith("PROGRESS "):
                self._progresso(r[9:])
            self._aggiorna_numeri()

        def fine(_rc):
            msg = [self.L("log.cl.preview", trovati[0]) if dry else
                   self.L("log.done", self.cnt.get("ok", 0), self.cnt.get("fail", 0))]
            if self.bloccate:
                msg.append(self.L("log.protected", " ".join("." + b for b in self.bloccate)))
            self._fine(then, msg)
        self.runner.start("cleanup", args, riga, fine)
        return True

    # ── rinomina ────────────────────────────────────────────────────────────
    def ops_rinomina(self):
        ops = []
        for k, op in [("renSpeciali", "speciali"), ("renBackslash", "backslash"), ("renUnderscore", "underscore"),
                      ("renMarcatori", "marcatori"), ("renVirgola", "virgola"), ("renSpazi", "spazi"),
                      ("renCapCartelle", "capcartelle"), ("renCapFile", "capfile")]:
            if self.v[k].get():
                ops.append(op)
        return ops

    def start_rename(self, dry, then=None):
        if not self.folder or self.running:
            return False
        ops = self.ops_rinomina()
        if not ops:
            if not self.avvio_in_corso:
                self.log_lines = [self.L("log.nosel")]
                self.op, self.finished = "rinomina", True
                self.aggiorna_stato()
            return False
        self._inizia("rinomina", dry)
        self.log(self.L("log.start.ren.dry") if dry else self.L("log.start.ren"))
        args = ["--dir", str(self.folder), "--ops", " ".join(ops)] + (["--dry-run"] if dry else [])

        nren = [0]

        def riga(r):
            if r.startswith("REN "):
                self.dettaglio(r[4:].replace(" => ", " → "))
                nren[0] += 1
                self.cnt["ren"] = nren[0]
            elif r.startswith("PROGRESS "):
                self._progresso(r[9:])
            elif r.startswith("REPORT "):
                self.log(r[7:])
            elif r.startswith("SKIP "):
                self.log(self.L("det.esiste", r[12:]) if r.startswith("SKIP esiste ") else self.L("log.skip", r[5:]))
            else:
                self._riga_comune(r)
            self._aggiorna_numeri()

        def fine(_rc):
            msg = [self.L("log.ren.preview", nren[0]) if dry else
                   self.L("log.done", self.cnt.get("ok", nren[0]), self.cnt.get("fail", 0))]
            self._fine(then, msg)
        self.runner.start("rename", args, riga, fine)
        return True

    # ── tag (1.1) ───────────────────────────────────────────────────────────
    def ops_tag(self):
        ops = []
        if self.v["tagPulisci"].get():
            ops.append("pulisci")
        if self.v["tagMaiuscole"].get():
            ops.append("maiuscole")
        if self.v["tagCommenti"].get():
            ops.append("commenti")
        return ops

    def _avvio_tag_testo(self):
        v = []
        if self.v["tagPulisci"].get():
            v.append(self.L("avv.tag.pulisci"))
        if self.v["tagCommenti"].get():
            v.append(self.L("avv.tag.commenti"))
        if self.v["tagMaiuscole"].get():
            v.append(self.L("avv.tag.maiuscole"))
        return (" · " + " + ".join(v)) if v else ""

    def chiedi_tag(self):
        """Togliere i tag non si può annullare: chiedo conferma."""
        tag, comm = self.v["tagPulisci"].get(), self.v["tagCommenti"].get()
        if (tag or comm) and not self.chiedi(
                self.L("tag.conferma.titolo" if tag else "tag.conferma.comm"), self.L("tag.conferma.testo"),
                self.L("tag.conferma.vai"), self.L("annulla"), pericolo=True):
            return
        self.start_tags(False)

    def start_tags(self, dry, then=None):
        if not self.folder or self.running:
            return False
        ops = self.ops_tag()
        if not ops:
            return False
        self._inizia("tag", dry)
        self.log("— " + self.L("tag.anteprima.log" if dry else "tag.titolo.log") + " —")
        args = ["--dir", str(self.folder), "--ops", " ".join(ops)]
        if self.v["tagExtra"].get():
            args.append("--extra")
        if self.v["tagDJ"].get():
            args.append("--dj")
        if dry:
            args.append("--dry-run")

        def riga(r):
            if r.startswith("TAG "):
                self.dettaglio(self._det_tag(r[4:]))
                self.cnt["tag"] = self.cnt.get("tag", 0) + 1
            elif r.startswith("PROGRESS "):
                self._progresso(r[9:])
            elif r.startswith("FAIL "):
                self.fails.append(r[5:])
                self.log("FAIL: " + r[5:] + " — " + self.L("tag.log.illeggibile"))
            else:
                self._riga_comune(r)
            self._aggiorna_numeri()

        def fine(_rc):
            self._fine(then, [self.L("tag.log.fine.dry" if dry else "tag.log.fine", self.cnt.get("ok", 0), self.total, self.cnt.get("fail", 0))])
        self.runner.start("tags", args, riga, fine)
        return True

    # ── salute ──────────────────────────────────────────────────────────────
    def start_health(self, quale, then=None):
        if not self.folder or self.running or not self.env_ok():
            return False
        self._inizia(quale, False)
        if quale == "doppioni":
            self.coppie = []
            self._mostra_coppie()
        else:
            self.rotti = []
        self.log(self.L("log.start.dop") if quale == "doppioni" else self.L("log.start.rot"))
        args = ["--mode", quale, "--dir", str(self.folder), "--ffmpeg", self.tools["ffmpeg"],
                "--ffprobe", self.tools["ffprobe"]]
        args += ["--jobs", str(int(self.ctl_jobs.get()))]
        if quale == "rotti":
            args += ["--mode-azione", "sistema"]     # come Salute › Correggi
        args += self.memoria_args()

        def riga(r):
            if self._riga_comune(r):
                pass
            elif r.startswith("PROGRESS "):
                self._progresso(r[9:])
            elif r.startswith("MEMO "):
                self.log(self.L("log.memo", int(r[5:]) if r[5:].strip().isdigit() else 0))
            elif r.startswith("PAIR "):
                parti = r[5:].split("\t")
                if len(parti) >= 3:
                    sim = int(parti[2]) if parti[2].isdigit() else 0
                    self.coppie.append((parti[0], parti[1], sim))
                    self.dettaglio(self.L("log.dup", sim, parti[0], parti[1]))
            elif r.startswith("BROKEN "):
                self.rotti.append(r[7:])
                self.dettaglio(self.L("log.brokenfile", r[7:]))
            else:
                self._riga_ripara(r)
            self._aggiorna_numeri()

        def fine(_rc):
            msg = self.L("log.pairs", len(self.coppie)) if quale == "doppioni" else self.L("log.broken", len(self.rotti))
            self._fine(then, [msg])
            self._mostra_coppie()
        self.runner.start("health", args, riga, fine)
        return True

    # ── interrompi / pausa ──────────────────────────────────────────────────
    def interrompi(self):
        if self.avvio_in_corso:
            self.avvio_annullato = True
        if not self.running:
            return
        if self.op in ("normalizza", "ricampiona") and self.control_dir:
            # stop morbido: il file in corso viene finito
            self._segnale("STOP")
            self.log(self.L("log.stopped"))
            self.after(1500, lambda p=self.runner.proc: self.runner.stop(p))
        else:
            self.runner.stop()
            self.log(self.L("log.stopped"))

    def _segnale(self, nome):
        """File di pausa o stop per il motore. Un programma di pulizia può aver svuotato la
        cartella temporanea mentre l'app lavorava: se serve la rifaccio."""
        try:
            Path(self.control_dir).mkdir(parents=True, exist_ok=True)
            Path(self.control_dir, nome).touch()
        except OSError:
            pass

    def pausa(self):
        if not self.running or not self.control_dir:
            return
        p = Path(self.control_dir, "PAUSE")
        if self.paused:
            p.unlink(missing_ok=True)
            self.paused = False
            self.stima.pausa(False)
            self.log(self.L("log.resumed"))
        else:
            self._segnale("PAUSE")
            self.paused = True
            self.stima.pausa(True)
            self.log(self.L("log.paused"))
        self._pannello_avanzamento()

    # ════════════════════════════════════════════════════════════════════════
    #  AVVIO VELOCE
    # ════════════════════════════════════════════════════════════════════════
    def nome_copia(self, orig: Path) -> Path:
        base = orig.name + " - FonoCleaner"
        dest, i = orig.parent / base, 2
        while dest.exists():
            dest, i = orig.parent / f"{base} {i}", i + 1
        return dest

    def prepara_avvio(self):
        """1° passo: conta cosa verrà fatto (senza toccare nulla), poi conferma."""
        if not self.folder or self.running:
            return
        self.avvio_calcolo = True
        self.mostra()
        base = self.folder
        audio_ext = {"wav", "aif", "aiff", "flac", "m4a"}
        p_dot, p_ds, p_non, p_cus = (self.v[k].get() for k in ("pulDotUnderscore", "pulDsStore", "pulNonAudio", "pulCustom"))
        cus = {e.strip(".").lower() for e in self.v["pulExt"].get().split()}

        def conta():
            audio = serv = byte = 0
            for root, dirs, files in os.walk(base):
                dirs[:] = [d for d in dirs if d not in ("_QUARANTENA_pulizia", "_ROTTI_quarantena")
                           and not d.endswith("-NORM")]
                for fn in files:
                    try:
                        byte += os.path.getsize(os.path.join(root, fn))
                    except OSError:
                        pass
                    ext = fn.rsplit(".", 1)[-1].lower() if "." in fn else ""
                    e_audio = ext in audio_ext and not fn.startswith("._")
                    audio += e_audio
                    if (p_dot and fn.startswith("._")) or (p_ds and fn == ".DS_Store") \
                            or (p_non and not e_audio and not fn.startswith(".")) \
                            or (p_cus and not e_audio and ext in cus):
                        serv += 1
            try:
                liberi = shutil.disk_usage(base.parent).free
            except Exception:
                liberi = 0
            self.q.put((self._conta_rinomine, (audio, serv, byte, liberi)))
        threading.Thread(target=conta, daemon=True).start()

    def _conta_rinomine(self, dati):
        audio, serv, byte, liberi = dati
        self.avvio_info = dict(audio=audio, serv=serv, byte=byte, liberi=liberi, ren=0)
        ops = self.ops_rinomina()
        if not ops:
            self._apri_conferma()
            return
        n = [0]

        def riga(r):
            if r.startswith("REN "):
                n[0] += 1

        def fine(_rc):
            self.avvio_info["ren"] = n[0]
            self._apri_conferma()
        self.preview_runner.start("rename", ["--dir", str(self.folder), "--ops", " ".join(ops), "--dry-run"], riga, fine)

    def _apri_conferma(self):
        self.avvio_calcolo = False
        self.mostra()
        info = self.avvio_info
        gb = lambda b: f"{b / 1e9:.1f} GB" if b >= 1e9 else f"{b / 1e6:.0f} MB"   # noqa: E731
        kHz = self.conv_suffisso().replace("-", " · ") or self.L("cv.nessuna")
        lufs = "%g" % round(self.v["targetLUFS"].get(), 1)       # anche i mezzi: -14.5
        salute = [self.L(k) for k, on in (("avv.salute.rot", self.v["salRotti"].get()),
                                          ("avv.salute.dop", self.v["salDoppioni"].get())) if on]

        d = tk.Toplevel(self, bg=BG)
        d.title(self.L("avv.titolo"))
        d.transient(self)
        d.resizable(False, False)
        self.dialogo_aperto = True
        box = tk.Frame(d, bg=BG)
        box.pack(fill="both", expand=True, padx=26, pady=22)
        tt = tk.Frame(box, bg=BG)
        tt.pack(anchor="w")
        icona_(tt, "avvio", ACCENT, BG, 26).pack(side="left")
        tk.Label(tt, text=self.L("avv.titolo"), bg=BG, fg=FG, font=serif(19)).pack(side="left", padx=6)
        tk.Label(box, text=self.folder.name, bg=BG, fg=FG, font=font(11, "bold")).pack(anchor="w", pady=(10, 0))
        tk.Label(box, text=f"{self.L('avvio.usa')} “{self.preset_attivo()['nome']}”", bg=BG, fg=MUTED,
                 font=font(10)).pack(anchor="w")
        rie = tk.Frame(box, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
        rie.pack(fill="x", pady=14)
        for ic, col, tit, testo in [
                ("salute", S_SALUTE, self.L("sez.salute"),
                 self.L("avv.salute", info["audio"], " + ".join(salute)) if salute else self.L("avv.salute.off")),
                ("ordine", S_ORDINE, self.L("sez.ordine"), self.L("avv.ordine", info["serv"], info["ren"]) + self._avvio_tag_testo()),
                ("suono", S_SUONO, self.L("sez.suono"), self.L("avv.suono", info["audio"], kHz, lufs))]:
            r = tk.Frame(rie, bg=CARD)
            r.pack(fill="x", padx=14, pady=7)
            icona_(r, ic, "#ffffff", CARD, 24, fondo=col).pack(side="left", anchor="n", padx=(0, 8))
            t = tk.Frame(r, bg=CARD)
            t.pack(side="left", fill="x")
            tk.Label(t, text=tit, bg=CARD, fg=FG, font=font(11, "bold")).pack(anchor="w")
            tk.Label(t, text=testo, bg=CARD, fg=MUTED, font=font(10), justify="left", wraplength=360).pack(anchor="w")

        tk.Label(box, text=self.L("avv.dove"), bg=BG, fg=MUTED, font=font(10, "bold")).pack(anchor="w")
        self.avvio_copia.set(True)
        Scelta(box, self.avvio_copia, [(True, self.L("avv.copia")), (False, self.L("avv.originali"))]).pack(anchor="w", pady=4)
        spiega = tk.Label(box, bg=BG, font=font(10), justify="left", wraplength=420)
        spiega.pack(anchor="w")
        spazio = tk.Label(box, bg=BG, font=font(10), justify="left")
        spazio.pack(anchor="w")
        bot = tk.Frame(box, bg=BG)
        bot.pack(fill="x", pady=(18, 0))
        vai = Bottone(bot, self.L("avvio.vai"), lambda: chiudi(True), colore=ACCENT)
        vai.pack(side="right")
        Bottone(bot, self.L("annulla"), lambda: chiudi(False), colore=MUTED, pieno=False).pack(side="right", padx=10)
        spazio_ok = info["liberi"] == 0 or info["byte"] < info["liberi"]

        def aggiorna(*_):
            if self.avvio_copia.get():
                spiega.config(text=self.L("avv.copia.desc", self.nome_copia(self.folder).name), fg=MUTED)
                testo = self.L("avv.spazio", gb(info["byte"]), gb(info["liberi"])) if info["liberi"] else ""
                if not spazio_ok:
                    testo += "\n" + self.L("avv.spazio.no")
                spazio.config(text=testo, fg=FAINT if spazio_ok else ROSSO)
                vai.abilita(spazio_ok)
            else:
                spiega.config(text=self.L("avv.originali.desc"), fg=AMBRA)
                spazio.config(text="")
                vai.abilita(True)
        lega(d, self.avvio_copia, aggiorna)
        aggiorna()

        def chiudi(parti):
            if parti and not vai.attivo:
                return
            self.dialogo_aperto = False
            try:
                d.grab_release()
            except tk.TclError:
                pass
            d.destroy()
            if parti:
                self.esegui_avvio()
        d.bind("<Return>", lambda e: chiudi(True))
        d.bind("<KP_Enter>", lambda e: chiudi(True))
        d.bind("<Escape>", lambda e: chiudi(False))
        d.protocol("WM_DELETE_WINDOW", lambda: chiudi(False))
        self._centra(d)
        d.grab_set()
        d.focus_set()

    def esegui_avvio(self):
        """Tutte le fasi lavorano sulla STESSA cartella (copia o originali):
        niente -48k / -NORM separati."""
        orig = self.folder
        self.log_lines, self.fails = [], []
        self.avvio_annullato = False
        self.avvio_in_corso = True
        self.op = "avvio"
        self.log(self.L("log.avvio.start"))

        def fine():
            self.avvio_in_corso = False
            self.running = False
            self.finished = True
            self.log(self.L("log.avvio.stop") if self.avvio_annullato else
                     self.L("log.avvio.done", self.folder.name if self.folder else ""))
            self.aggiorna_stato()

        def passo(fasi):
            if self.avvio_annullato or not fasi:
                fine()
                return
            prima, resto = fasi[0], fasi[1:]
            if not prima(lambda: passo(resto)):
                passo(resto)      # fase senza niente da fare: avanti

        # (1.1) l'ordine consigliato nella guida: Salute → Pulizia → Ricampiona e converti
        # → Normalizza → Rinomina → Tag
        fasi = [
            lambda then: self.v["salRotti"].get() and self.start_health("rotti", then=then),
            lambda then: self.v["salDoppioni"].get() and self.start_health("doppioni", then=then),
            lambda then: self.start_cleanup(False, then=then),
            lambda then: self.start_resample(False, inplace=True, then=then),
            lambda then: self.start_normalize(False, inplace=True, then=then),
            lambda then: self.start_rename(False, then=then),
            lambda then: self.start_tags(False, then=then),
        ]

        if not self.avvio_copia.get():
            passo(fasi)
            return
        dest = self.nome_copia(orig)
        self.log(self.L("log.copy", dest.name))
        self.running, self.finished = True, False
        self.aggiorna_stato()

        def copia():
            try:
                shutil.copytree(orig, dest)
                err = None
            except Exception as e:
                err = str(e)
            self.q.put((dopo_copia, err))

        def dopo_copia(err):
            self.running = False
            if err:
                self.log(self.L("log.copy.err", err))
                self.avvio_annullato = True
                fine()
                return
            self.folder = dest
            self.log(self.L("log.copy.ok"))
            if self.schermata != "home":
                self.mostra()
            passo(fasi)
        threading.Thread(target=copia, daemon=True).start()

    # ════════════════════════════════════════════════════════════════════════
    #  preset
    # ════════════════════════════════════════════════════════════════════════
    def preset_attivo(self):
        return next((p for p in self.presets if p["id"] == self.preset_id), self.presets[0])

    def stato_corrente(self):
        d = {}
        for k in PRESET_DEFAULT:
            d[k] = self.v[k].get()
        return d

    def applica_preset(self, p):
        self._applicando = True
        for k in PRESET_DEFAULT:
            self.v[k].set(p.get(k, PRESET_DEFAULT[k]))
        self._applicando = False
        self.preset_id = p["id"]
        self.modificato = False
        self.store.segna_ultimo(p["id"])

    def scegli_preset(self, p):
        self.applica_preset(p)
        self.mostra()
        self._aggiorna_chip_preset()

    def controlla_modifiche(self):
        if getattr(self, "_applicando", False):
            return
        att = self.preset_attivo()
        corr = self.stato_corrente()
        mod = any(_ugual(corr[k], att.get(k, PRESET_DEFAULT[k])) is False for k in PRESET_DEFAULT)
        if mod != self.modificato:
            self.modificato = mod
            self._aggiorna_chip_preset()

    def salva_preset(self):
        att = self.preset_attivo()
        if att.get("builtin"):
            return
        att.update(self.stato_corrente())
        self.store.salva(self.presets)
        self.modificato = False
        self._aggiorna_chip_preset()

    def nuovo_preset(self):
        nome = self.chiedi_testo(self.L("preset.nuovo"), "", self.L("preset.nome"),
                                 self.L("preset.crea"), self.L("annulla"))
        if nome is None:
            return
        p = dict(self.stato_corrente(), nome=nome.strip() or ("Senza nome" if self.L.lang == "it" else "Untitled"), builtin=False,
                 id="p%d" % int(time.time() * 1000))
        self.presets.append(p)
        self.store.salva(self.presets)
        self.applica_preset(p)
        self._aggiorna_chip_preset()
        if self.schermata == "avvio":
            self.mostra()

    def elimina_preset(self):
        att = self.preset_attivo()
        if att.get("builtin"):
            return
        self.presets = [p for p in self.presets if p["id"] != att["id"]]
        self.store.salva(self.presets)
        self.scegli_preset(self.presets[0])

    # ════════════════════════════════════════════════════════════════════════
    #  varie: cartella, lingua, tastiera, dialoghi, avvio strumenti
    # ════════════════════════════════════════════════════════════════════════
    def scegli_cartella(self):
        if self.running:
            return
        d = filedialog.askdirectory(parent=self, title=self.L("folder.pick.win"), mustexist=True)
        if d:
            self.folder = Path(d)
            self.op, self.finished, self.log_lines, self.fails = None, False, [], []
            self.coppie, self.rotti, self.esito = [], [], None
            self.ctl_dati, self.ctl_msg = None, ""
            self.mostra()

    def cambia_lingua(self, lang):
        self.L.set(lang)
        scrivi_dato("lingua.txt", self.L.lang)
        self.costruisci()

    # ── tema chiaro / scuro (ricordato tra un avvio e l'altro) ─────────────
    def _leggi_tema(self):
        return leggi_dato("tema.txt") or "scuro"

    def cambia_tema(self):
        imposta_tema("chiaro" if TEMA == "scuro" else "scuro")
        scrivi_dato("tema.txt", TEMA)
        self.configure(bg=BG)
        self._stile()
        self.costruisci()

    def _invio_ripetuto(self):
        """Tenendo premuto Invio il comando parte una volta sola. Il tempo serve perché le
        finestre di Windows (scelta della cartella) si tengono il rilascio del tasto."""
        ora = time.monotonic()
        ripetuto = self._invio_giu and ora - self._invio_t < 0.7
        self._invio_giu, self._invio_t = True, ora
        return ripetuto

    def _tastiera_opzioni(self, d, chiudi):
        """(1.1) Tasti nella finestra delle Opzioni: ↑ ↓ cambiano riga, ← → cambiano la scelta,
        Invio attiva (senza niente di scelto è "Fatto"), Esc chiude."""
        scelto = [None]

        def righe():
            voci = []

            def cerca(w):
                for x in w.winfo_children():
                    if x.winfo_ismapped():
                        if isinstance(x, Bottone):
                            voci.append((x, x.attivo, x.comando))
                        elif getattr(x, "opz_tasto", None):
                            voci.append((x, True, x.opz_tasto))
                        else:
                            cerca(x)
            d.update_idletasks()
            cerca(d)
            return self._in_righe(voci)

        def segna(w):
            self._togli_contorno()
            scelto[0] = w
            nome = getattr(w, "nome", None)
            # acceso solo il nome della riga scelta, gli altri attenuati
            for g in righe():
                for v in g:
                    n = getattr(v[0], "nome", None)
                    if n is not None:
                        n.config(fg=FG if n is nome else MUTED)
            if nome is not None:
                # barretta del colore della sezione, a sinistra della riga
                b = tk.Frame(d, bg=testo_sez(self.col_sez))
                b.place(in_=w if isinstance(w, Spunta) else nome, relx=0, x=-px(10), rely=0.5,
                        anchor="w", width=px(3), height=px(18), bordermode="outside")
                b.lift()
                self._contorno.append(b)
            elif w is not None:
                self._contorna(w)          # "Fatto"

        def su_giu(dy):
            n = self._vicino(righe(), scelto[0], 0, dy)
            d.focus_set()                      # esce da un campo di testo, se ci si stava scrivendo
            if n:
                segna(n[0])
            return "break"

        def lati(di):
            if isinstance(d.focus_get(), tk.Entry):
                return None
            if hasattr(scelto[0], "sposta"):
                scelto[0].sposta(di)
            return "break"

        def invio(_e):
            if self._invio_ripetuto():
                return "break"
            w = scelto[0]
            if w is None or isinstance(w, Bottone):
                chiudi()
            else:
                w.opz_tasto()
                if d.winfo_exists():
                    segna(w)
            return "break"

        d.bind("<Up>", lambda e: su_giu(-1))
        d.bind("<Down>", lambda e: su_giu(1))
        d.bind("<Left>", lambda e: lati(-1))
        d.bind("<Right>", lambda e: lati(1))
        d.bind("<Return>", invio)
        d.bind("<KP_Enter>", invio)
        d.bind("<ButtonPress-1>", lambda e: segna(None), add="+")
        if self._da_tastiera:
            su_giu(1)

    def _tasto(self, e):
        invio = e.keysym in ("Return", "KP_Enter")
        ripetuto = invio and self._invio_ripetuto()
        if self.dialogo_aperto:
            return
        # un tasto premuto in una finestra di dialogo che si è appena chiusa non è per la pagina
        try:
            if e.widget.winfo_toplevel() is not self:
                return
        except (AttributeError, tk.TclError):
            return
        w = self.focus_get()
        if isinstance(w, (tk.Entry, tk.Text)) and e.keysym in ("Left", "Right", "Up", "Down", "Return"):
            return
        # Ctrl / Alt. Su Windows 0x8 è Bloc Num, che è quasi sempre acceso: lì Alt è 0x20000
        if e.state & 0x4 or e.state & 0x20000 or (e.state & 0x8 and os.name != "nt"):
            return
        k = e.keysym
        if self.schermata == "home":
            n = len(self.HOME_DEST)
            c = max(1, getattr(self, "home_cols", 4))
            i = self.home_sel
            if k == "Left" and i % c > 0:
                self._seleziona_home(i - 1)
            elif k == "Right" and i % c < c - 1 and i + 1 < n:
                self._seleziona_home(i + 1)
            elif k == "Up" and i - c >= 0:
                self._seleziona_home(i - c)
            elif k == "Down" and i + c < n:
                self._seleziona_home(i + c)
            elif invio and not ripetuto:
                self.vai(self.HOME_DEST[i])
                self.fuoco = "scegli"          # si parte dalla cartella: Invio la sceglie
                self.after_idle(self._mostra_fuoco)
        elif k == "Escape":
            self.vai("home")
        elif k in ("Left", "Right"):
            self._sposta_fuoco(1 if k == "Right" else -1, 0)
        elif k in ("Up", "Down"):
            if not self._sposta_fuoco(0, 1 if k == "Down" else -1):    # in fondo (o in cima) scorre la pagina
                self._scorri(1 if k == "Down" else -1)
        elif invio and not ripetuto and self.fuoco is not None:
            voci = self._voci_tasti()
            if self.fuoco < len(voci) and voci[self.fuoco][1]:
                if voci[self.fuoco][0] is self.wid.get("scegli"):
                    self.fuoco = "scegli"      # scelta la cartella compare "Apri": resto su Cambia…
                    voci[next(i for i, v in enumerate(voci) if v[0] is self.wid["scegli"])][2]()
                    self.after_idle(self._mostra_fuoco)
                    return
                self._da_tastiera = True       # le Opzioni aperte così partono dalla prima riga
                voci[self.fuoco][2]()
                self._da_tastiera = False
                if not self.dialogo_aperto and self.schermata != "home":
                    self.after_idle(self._mostra_fuoco)

    def _tasto_su(self, e):
        """Invio rilasciato. Tenendolo premuto alcuni sistemi mandano rilasci finti: aspetto un attimo."""
        if e.keysym in ("Return", "KP_Enter"):
            if self._invio_id:
                self.after_cancel(self._invio_id)
            self._invio_id = self.after(60, lambda: setattr(self, "_invio_giu", False))

    def _clic_mouse(self, _e):
        """Col mouse il contorno della tastiera non serve più."""
        if self.fuoco is not None:
            self.fuoco = None
            self._togli_contorno()

    def _centra(self, win):
        win.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() - win.winfo_width()) // 2
        y = self.winfo_rooty() + (self.winfo_height() - win.winfo_height()) // 3
        win.geometry(f"+{max(0, x)}+{max(0, y)}")

    def informazioni(self):
        """Informazioni su FonoCleaner, come sul Mac."""
        import webbrowser
        d = tk.Toplevel(self, bg=BG)
        d.title(self.L("about.menu"))
        d.transient(self)
        d.resizable(False, False)
        self.dialogo_aperto = True
        box = tk.Frame(d, bg=BG)
        box.pack(padx=30, pady=28)
        largo = 450

        def testo(t, colore, f, sopra, cmd=None, lato="center"):
            lb = tk.Label(box, text=t, bg=BG, fg=colore, font=f, wraplength=largo, bd=0, padx=0, pady=0,
                          justify="left" if lato == "w" else "center")
            lb.pack(anchor=lato, pady=(sopra, 0))
            if cmd:
                lb.config(cursor="hand2")
                lb.bind("<Button-1>", lambda e: cmd())
        try:
            self._logo_info = self._logo_grande()
            tk.Label(box, image=self._logo_info, bg=BG, bd=0).pack()
        except Exception:
            pass
        testo("FonoCleaner", FG, serif(24), 8)
        testo(self.L("about.versione", APP_VERSION), MUTED, serif(13, "italic"), 2)
        testo(self.L("about.desc"), FG, font(11), 14)
        testo("Alessandro Giustiniano", FG, serif(14), 14)
        testo("alessandrogiustiniano@proton.me", FG, font(11), 2,
              lambda: webbrowser.open("mailto:alessandrogiustiniano@proton.me"))
        r = tk.Frame(box, bg=BG)
        r.pack(pady=(14, 0))
        for nome, cmd in ((self.L("about.guida"), lambda: apri_in_esplora(base_path() / "Readme EN-ITA.html")),
                          ("GitHub", lambda: webbrowser.open("https://github.com/alessandrogiustiniano/fonocleaner")),
                          ("Ko-fi", lambda: webbrowser.open("https://ko-fi.com/alessandrogiustiniano"))):
            Bottone(r, nome, cmd, colore=ACCENT, pieno=False, piccolo=True).pack(side="left", padx=5)
        tk.Frame(box, bg=BORDER, height=1, width=px(largo)).pack(fill="x", pady=(16, 4))
        for k in ("privacy", "terzi", "licenza", "kofi"):
            testo(self.L(f"about.{k}.t"), FG, serif(13), 10, lato="w")
            testo(self.L(f"about.{k}"), MUTED, font(10), 2, lato="w")

        def chiudi():
            self.dialogo_aperto = False
            d.destroy()
        d.bind("<Escape>", lambda e: chiudi())
        d.bind("<Return>", lambda e: chiudi())
        d.protocol("WM_DELETE_WINDOW", chiudi)
        self._centra(d)
        d.grab_set()
        d.focus_set()

    def _logo_grande(self):
        """Il logo dell'app per la finestra Informazioni, adatto alla scala dello schermo."""
        n = next(n for n, soglia in ((200, 1.75), (150, 1.4), (125, 1.15), (100, 0)) if S >= soglia)
        return tk.PhotoImage(file=str(base_path() / f"logo_info_{n}.png"))

    def chiedi(self, titolo, testo, si, no, pericolo=False):
        """Domanda sì/no con il look dell'app. Ritorna True/False."""
        sotto, gia = self.grab_current(), self.dialogo_aperto      # (1.1) le Opzioni, se sono aperte
        d = tk.Toplevel(self, bg=BG)
        d.title(titolo)
        d.transient(self)
        d.resizable(False, False)
        self.dialogo_aperto = True
        box = tk.Frame(d, bg=BG)
        box.pack(padx=26, pady=22)
        tk.Label(box, text=titolo, bg=BG, fg=FG, font=serif(17)).pack(anchor="w")
        tk.Label(box, text=testo, bg=BG, fg=MUTED, font=font(11), justify="left",
                 wraplength=420).pack(anchor="w", pady=(10, 18))
        esito = [False]

        def fine(v):
            esito[0] = v
            self.dialogo_aperto = gia
            d.destroy()
        r = tk.Frame(box, bg=BG)
        r.pack(fill="x")
        b_si = Bottone(r, si, lambda: fine(True), colore=ROSSO if pericolo else ACCENT, highlightthickness=2)
        b_si.pack(side="right")
        b_no = Bottone(r, no, lambda: fine(False), colore=MUTED, pieno=False, highlightthickness=2)
        b_no.pack(side="right", padx=10)
        scelta = [False]                 # (1.1) da tastiera si parte dal "no": le frecce cambiano, Invio conferma

        def segna(v):
            scelta[0] = v
            b_si.config(highlightbackground=FG if v else BG)
            b_no.config(highlightbackground=BORDER if v else FG)
        segna(False)
        for tasto in ("<Left>", "<Right>", "<Up>", "<Down>"):
            d.bind(tasto, lambda e: segna(not scelta[0]))
        d.bind("<Return>", lambda e: fine(scelta[0]))
        d.bind("<Escape>", lambda e: fine(False))
        d.protocol("WM_DELETE_WINDOW", lambda: fine(False))
        self._centra(d)
        d.grab_set()
        d.focus_set()
        self.wait_window(d)
        self.dialogo_aperto = gia
        if gia and sotto is not None and sotto.winfo_exists():
            sotto.grab_set()
            sotto.focus_force()
        return esito[0]

    def chiedi_testo(self, titolo, testo, etichetta, ok, annulla):
        d = tk.Toplevel(self, bg=BG)
        d.title(titolo)
        d.transient(self)
        d.resizable(False, False)
        self.dialogo_aperto = True
        box = tk.Frame(d, bg=BG)
        box.pack(padx=26, pady=22)
        tk.Label(box, text=titolo, bg=BG, fg=FG, font=serif(17)).pack(anchor="w")
        if testo:
            tk.Label(box, text=testo, bg=BG, fg=MUTED, font=font(11), justify="left",
                     wraplength=420).pack(anchor="w", pady=(10, 0))
        tk.Label(box, text=etichetta, bg=BG, fg=FG, font=font(11)).pack(anchor="w", pady=(12, 4))
        var = tk.StringVar()
        e = tk.Entry(box, textvariable=var, bg=CARD, fg=FG, insertbackground=FG, relief="flat",
                     font=font(11), width=34, highlightthickness=1, highlightbackground=BORDER, highlightcolor=BLU)
        e.pack(fill="x", ipady=5)
        esito = [None]

        def fine(v):
            esito[0] = v
            self.dialogo_aperto = False
            d.destroy()
        r = tk.Frame(box, bg=BG)
        r.pack(fill="x", pady=(18, 0))
        Bottone(r, ok, lambda: fine(var.get()), colore=ACCENT).pack(side="right")
        Bottone(r, annulla, lambda: fine(None), colore=MUTED, pieno=False).pack(side="right", padx=10)
        d.bind("<Return>", lambda ev: fine(var.get()))
        d.bind("<Escape>", lambda ev: fine(None))
        d.protocol("WM_DELETE_WINDOW", lambda: fine(None))
        self._centra(d)
        d.grab_set()
        e.focus_set()
        self.wait_window(d)
        self.dialogo_aperto = False
        return esito[0]

    def _boot(self):
        self.boot_running = True
        self.boot_msg = self.L("env.preparing")
        self._aggiorna_status()

        def riga(r):
            if r.startswith("FFMPEG "):
                self.tools["ffmpeg"] = r[7:].strip()
            elif r.startswith("FFPROBE "):
                self.tools["ffprobe"] = r[8:].strip()
            elif r.startswith("SOX "):
                self.tools["sox"] = r[4:].strip()
            elif r.startswith("PY "):
                self.py_ok = True
            elif r.startswith("BOOT "):
                self.boot_msg = self.traduci_motore(r[5:])
                self._aggiorna_status()
            elif r.startswith("ERR "):
                self.boot_msg = self.traduci_motore(r[4:])

        def fine(_rc):
            self.boot_running = False
            if self.schermata != "home":
                self.mostra()
            else:
                self.aggiorna_stato()
        self.boot_runner.start("bootstrap", [], riga, fine)

    def occupato(self):
        return self.running or self.ctl_running or self.avvio_in_corso

    def esci(self):
        """(1.1) Chiudendo durante un lavoro chiede conferma, poi ferma tutto."""
        if self.occupato():
            if self.dialogo_aperto or not self.chiedi(self.L("esci.titolo"), self.L("esci.testo"),
                                                      self.L("esci.si"), self.L("esci.no"), pericolo=True):
                return
        self.avvio_annullato = self.ctl_annullato = True
        if self.control_dir:
            self._segnale("STOP")
        for r in (self.runner, self.ctl_runner, self.preview_runner, self.boot_runner):
            r.stop()
        self._sveglio(False)
        self.destroy()

    def _sveglio(self, on):
        """(1.1) Mentre lavora il computer non va in sospensione da solo."""
        if on == getattr(self, "_tiene_sveglio", False):
            return
        self._tiene_sveglio = on
        if IS_WIN:
            try:
                import ctypes
                ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | (0x1 if on else 0))
            except Exception:
                pass

    def _svuota_coda(self):
        try:
            for _ in range(400):
                fn, arg = self.q.get_nowait()
                try:
                    fn(arg)
                except Exception as e:   # un errore nella GUI non deve bloccare la coda
                    print("errore GUI:", e, file=sys.stderr)
        except queue.Empty:
            pass
        self._sveglio(self.occupato())
        # (1.1) il tempo rimanente scende anche tra un file e l'altro
        sec = int(time.monotonic())
        if self.running and sec != getattr(self, "_eta_sec", None):
            self._eta_sec = sec
            try:
                if self.pw and self.pw["eta"].winfo_exists():
                    self.eta = self._fmt_eta(self.stima.secondi())
                    self.pw["eta"].config(text=self.eta)
            except Exception:
                pass
        self.after(50, self._svuota_coda)


def _ugual(a, b):
    if isinstance(a, float) or isinstance(b, float):
        try:
            return abs(float(a) - float(b)) < 1e-6
        except (TypeError, ValueError):
            return False
    if isinstance(a, list) or isinstance(b, list):
        return sorted(a or []) == sorted(b or [])
    return a == b


if __name__ == "__main__":
    FonoCleaner().mainloop()
