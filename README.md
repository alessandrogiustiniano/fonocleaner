# FonoCleaner

**Free, open-source app for Mac and Windows to care for lossless music libraries.**
App gratuita e open source per Mac e Windows per curare librerie musicali lossless. *(Italiano più sotto.)*

Current version: **1.1** – see [what's new](CHANGELOG.md).

---

## What it does

**Sound**
- **Normalize** – brings every track to the same perceived loudness (LUFS) without compression, with a true-peak ceiling. Tracks already normalized are skipped. Optional L/R balance fix.
- **Resample and convert** – from 96/192 kHz down to 48 or 44.1 kHz with SoX at very high quality, and between WAV, AIFF and FLAC. Tags and cover art are kept. It never converts upwards.

**Order**
- **Cleanup** – removes system junk (`.DS_Store`, `._` files, Thumbs.db…). Audio files are never touched.
- **Rename** – tidy, consistent file and folder names. With **Show details** the log lists every name before and after.
- **Tags and metadata** *(new in 1.1)* – keeps only the standard tags (title, artist, album, year, genre, track, comment, grouping, encoder, cover art…) and removes the rest; BPM, key, label and DJ data (Serato, Traktor, Mixed In Key cue points, beatgrids and energy) can be kept. It can also apply Title Case to title, artist and album with the same rules as Rename, and clean the comments keeping only what Mixed In Key writes (key, energy, BPM). **Preview** shows what would go, file by file. The audio is never touched.

**Health**
- **Check** – what needs fixing in your library. Files already checked and unchanged are not re-analyzed, so the next checks are much faster.
- **Duplicates and broken files** – finds them and can move them to a quarantine folder.
- **Fake 24-bit** – finds 24-bit files that hold 16-bit audio and can bring them back to 16-bit, freeing space *(new in 1.1)*.
- **Missing tags** – lists the folders with files that have no title, artist or album *(new in 1.1)*.

**Quick run** runs everything with your preset. **Show details** in every report lists what was done to each file *(new in 1.1)*. Presets can be saved, the app is in Italian and English, with a dark and a light theme, and works with the keyboard too.

**Your files:** Sound and Quick run work on a copy by default. Rename and Tags change the files in place, and removing tags always asks first. FonoCleaner never deletes your original folder.

## Download

Get the latest version from **[Releases](../../releases)**.

| | Requirements |
|---|---|
| **Mac** | macOS 13.5 or later, Intel or Apple Silicon |
| **Windows** | Windows 10 or 11 |

### First launch
- On first launch the app downloads its tools (ffmpeg, SoX, mutagen). An internet connection is needed once.
- **Mac:** the tools are installed with [Homebrew](https://brew.sh), which is free. If you don't have it, install it from its official site (10–20 minutes), then press **Retry** in the app. FonoCleaner never asks for your password.
- **Mac:** the app is not signed. The first time, open it with right-click → **Open**, or go to System Settings → Privacy & Security → **Open Anyway**. If it still won't open, run this in Terminal: `xattr -dr com.apple.quarantine "/Applications/FonoCleaner.app"`
- The guides (how to use it, understanding audio) are inside the app: icons at the bottom left.
- **Windows:** if SmartScreen appears, click **More info → Run anyway**.
- **Antivirus:** a few engines may flag the app with generic or AI-based detections (common for apps built with PyInstaller or that download tools on first launch). These are false positives: the source code is public. See the VirusTotal links in [Releases](../../releases).

## Support

FonoCleaner is free and always will be. If you like it, you can buy me a coffee:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/alessandrogiustiniano)

## Privacy

FonoCleaner collects no data. It goes online only on first launch, to download its tools.

## Build from source

- **Mac:** open `FonoCleaner 1.1/Progetto Xcode/FonoCleaner.xcodeproj` in Xcode, then Product → Archive. See `FonoCleaner 1.1/COME COMPILARE.txt`.
- **Windows:** run `FonoCleaner 1.1 Windows/compila.bat` (needs Python 3). See `LEGGIMI_PRIMA.txt`.

## License

FonoCleaner is free software under the **GNU GPL v3.0** – see [LICENSE](LICENSE).
It uses [FFmpeg](https://ffmpeg.org) (LGPL/GPL), [SoX](https://sourceforge.net/projects/sox/) (GPL) and [mutagen](https://github.com/quodlibet/mutagen) (GPL), each under its own license.

Provided as is, without warranty. Back up your files before changing the originals.

---

## In italiano

Versione attuale: **1.1** – [le novità](CHANGELOG.md).

**Suono**: normalizzazione del loudness (LUFS) senza compressione, con tetto true peak; ricampionamento da 96/192 kHz a 48 o 44.1 kHz con SoX e conversione tra WAV, AIFF e FLAC, tag e copertine compresi.
**Ordine**: pulizia dei file di sistema inutili, rinomina ordinata e **Tag e metadati**: tiene solo i tag standard e toglie il resto (si possono tenere BPM, tonalità, etichetta e i dati dei programmi DJ: Serato, Traktor, Mixed In Key), mette le maiuscole a titolo, artista e album con le regole di Rinomina e dalla 1.1 può lasciare nei commenti solo quello che scrive Mixed In Key; Anteprima mostra cosa toglierebbe. L'audio non viene mai toccato.
**Salute**: controllo della libreria, doppioni e file rotti; ricorda i file già controllati e ri-analizza solo quelli nuovi o cambiati; dalla 1.1 trova i falsi 24 bit e li riporta a 16 bit, e segnala le cartelle con tag mancanti.
**Avvio veloce**: fa tutto col tuo preset. In ogni resoconto, **Mostra dettagli** elenca cosa è stato fatto a ogni file. Italiano e inglese, tema scuro e chiaro; si usa anche da tastiera.

Suono e Avvio veloce di base lavorano su una copia. Rinomina e Tag cambiano i file sul posto; prima di togliere i tag l'app chiede sempre conferma. FonoCleaner non cancella mai la cartella originale.

**Scarica** l'ultima versione da **[Releases](../../releases)**.
Al primo avvio l'app scarica i suoi strumenti (serve internet una volta). Su Mac usa [Homebrew](https://brew.sh), gratuito: se non ce l'hai, installalo dal sito ufficiale e poi premi **Riprova** nell'app. FonoCleaner non chiede mai la password. L'app non è firmata: la prima volta aprila con clic destro → **Apri** (Mac) o **Ulteriori informazioni → Esegui comunque** (Windows); se sul Mac ancora non si apre, scrivi nel Terminale `xattr -dr com.apple.quarantine "/Applications/FonoCleaner.app"`. Le guide sono dentro l'app, icone in basso a sinistra.
Alcuni antivirus possono segnalare l'app con rilevamenti generici: sono falsi positivi, il codice è pubblico (link VirusTotal nelle [Releases](../../releases)).

FonoCleaner non raccoglie dati e va su internet solo al primo avvio, per scaricare i suoi strumenti.

FonoCleaner è gratis e lo resterà. Se ti va, offrimi un caffè su [Ko-fi](https://ko-fi.com/alessandrogiustiniano).
