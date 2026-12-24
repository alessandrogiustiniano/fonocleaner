#!/bin/bash
###############################################################################
#  bootstrap.sh  -  prepara l'ambiente per FonoCleaner
#  Installa ciò che manca con Homebrew: ffmpeg (normalizzazione),
#  sox + mutagen (ricampionamento). Homebrew deve esserci già.
#
#  Stampa righe che la GUI legge:
#    STATUS <messaggio>      -> messaggio di stato da mostrare
#    NEED_NET                -> manca connessione
#    NEED_BREW               -> manca Homebrew: lo installa l'utente da brew.sh
#    FFMPEG <percorso>       -> ffmpeg pronto
#    FFPROBE <percorso>      -> ffprobe pronto
#    SOX <percorso>          -> sox pronto
#    PY <percorso>           -> python3 con mutagen pronto
#    OK                      -> tutto il necessario è pronto
#    ERR <messaggio>         -> errore
###############################################################################
export LC_ALL=C LANG=C

BREW_ARM="/opt/homebrew/bin/brew"
BREW_INTEL="/usr/local/bin/brew"

find_brew() {
  if [ -x "$BREW_ARM" ]; then echo "$BREW_ARM"; return; fi
  if [ -x "$BREW_INTEL" ]; then echo "$BREW_INTEL"; return; fi
  command -v brew 2>/dev/null
}

check_net() {
  if /usr/bin/curl -sI --max-time 8 https://github.com >/dev/null 2>&1; then return 0; fi
  return 1
}

# cerca un eseguibile nei percorsi noti + PATH
find_bin() {
  name="$1"
  for base in /opt/homebrew/bin /usr/local/bin; do
    [ -x "$base/$name" ] && { echo "$base/$name"; return; }
  done
  command -v "$name" 2>/dev/null
}

# python3 che abbia il modulo mutagen (restituisce il percorso o vuoto)
find_python_mutagen() {
  for py in /opt/homebrew/bin/python3 /usr/local/bin/python3 "$(command -v python3 2>/dev/null)"; do
    [ -n "$py" ] && [ -x "$py" ] || continue
    if "$py" -c "import mutagen" >/dev/null 2>&1; then echo "$py"; return; fi
  done
  echo ""
}

# -------------------------------------------------------------------
# 1) stato attuale
# -------------------------------------------------------------------
echo "STATUS Controllo strumenti già presenti..."
FFMPEG="$(find_bin ffmpeg)"
FFPROBE="$(find_bin ffprobe)"
SOX="$(find_bin sox)"
PYM="$(find_python_mutagen)"

manca=0
[ -z "$FFMPEG" ] && manca=1
[ -z "$FFPROBE" ] && manca=1
[ -z "$SOX" ] && manca=1
[ -z "$PYM" ] && manca=1

# se c'è già tutto, esci subito
if [ "$manca" = "0" ]; then
  echo "FFMPEG $FFMPEG"
  echo "FFPROBE $FFPROBE"
  echo "SOX $SOX"
  echo "PY $PYM"
  echo "STATUS Tutti gli strumenti sono già installati."
  echo "OK"
  exit 0
fi

# -------------------------------------------------------------------
# 2) serve installare qualcosa: controlla connessione
# -------------------------------------------------------------------
echo "STATUS Verifica connessione a internet..."
if ! check_net; then
  echo "NEED_NET"
  echo "ERR Serve una connessione a internet per installare i componenti."
  exit 1
fi

# Homebrew
BREW="$(find_brew)"
if [ -z "$BREW" ]; then
  # Homebrew lo installa l'utente dal sito ufficiale: l'app non chiede mai la password
  # del Mac e non esegue script scaricati da internet.
  echo "NEED_BREW"
  echo "ERR Manca Homebrew."
  exit 1
fi

echo "STATUS Aggiorno Homebrew..."
"$BREW" update 2>&1 | while IFS= read -r line; do echo "STATUS $line"; done

# ffmpeg
if [ -z "$FFMPEG" ] || [ -z "$FFPROBE" ]; then
  echo "STATUS Installo ffmpeg..."
  "$BREW" install ffmpeg 2>&1 | while IFS= read -r line; do echo "STATUS $line"; done
fi

# sox
if [ -z "$SOX" ]; then
  echo "STATUS Installo sox..."
  "$BREW" install sox 2>&1 | while IFS= read -r line; do echo "STATUS $line"; done
fi

# python3 + mutagen
if [ -z "$PYM" ]; then
  echo "STATUS Installo Python e il modulo mutagen..."
  # assicura un python3 (di solito c'è già su macOS / via brew)
  if [ -z "$(find_bin python3)" ]; then
    "$BREW" install python 2>&1 | while IFS= read -r line; do echo "STATUS $line"; done
  fi
  PY3="$(find_bin python3)"
  if [ -n "$PY3" ]; then
    # --break-system-packages serve sulle installazioni gestite (PEP 668)
    "$PY3" -m pip install --user --break-system-packages mutagen 2>&1 | while IFS= read -r line; do echo "STATUS $line"; done
    # le versioni vecchie di pip non conoscono quell'opzione
    if [ -z "$(find_python_mutagen)" ]; then
      "$PY3" -m pip install --user mutagen 2>&1 | while IFS= read -r line; do echo "STATUS $line"; done
    fi
  fi
fi

# -------------------------------------------------------------------
# 3) verifica finale
# -------------------------------------------------------------------
FFMPEG="$(find_bin ffmpeg)"
FFPROBE="$(find_bin ffprobe)"
SOX="$(find_bin sox)"
PYM="$(find_python_mutagen)"

mancanti=""
[ -z "$FFMPEG" ] && mancanti="$mancanti ffmpeg"
[ -z "$FFPROBE" ] && mancanti="$mancanti ffprobe"
[ -z "$SOX" ] && mancanti="$mancanti sox"
[ -z "$PYM" ] && mancanti="$mancanti mutagen"

if [ -n "$mancanti" ]; then
  echo "ERR Non installati:$mancanti"
  exit 1
fi

echo "FFMPEG $FFMPEG"
echo "FFPROBE $FFPROBE"
echo "SOX $SOX"
echo "PY $PYM"
echo "STATUS Tutto pronto."
echo "OK"
exit 0
