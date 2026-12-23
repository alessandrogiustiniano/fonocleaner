#!/bin/bash
###############################################################################
#  crea_dmg.sh  -  crea il .dmg distribuibile a partire dall'app compilata
#
#  USO:
#    1. compila l'app in Xcode (Product > Archive, oppure build Release)
#    2. esporta/copia l'app (FonoCleaner.app) in questa cartella
#    3. bash crea_dmg.sh
#
#  Produce: "FonoCleaner 1.2.dmg" con l'app + collegamento ad Applicazioni
#           + "Install EN-ITA.html": cosa fare prima di aprire l'app (bilingue).
#  Le guide d'uso sono dentro l'app (icone in basso a sinistra).
#  L'app dentro resta "FonoCleaner.app": cambia solo il nome del dmg.
###############################################################################
set -e
cd "$(dirname "$0")"

VERSIONE="1.2"     # <- per le prossime versioni cambia solo questo numero

# trova automaticamente l'unico .app nella cartella
APP="$(ls -d *.app 2>/dev/null | head -1)"
[ -z "$APP" ] && { echo "ERRORE: nessuna .app trovata in questa cartella."; echo "Compila l'app in Xcode e copiala qui."; exit 1; }
NAME="${APP%.app}"
DMG="${NAME} ${VERSIONE}.dmg"
VOL="${NAME} ${VERSIONE}"
STAGING="dmg_staging"

# cerca un file nelle risorse dell'app, poi in "Guide e risorse", poi nella cartella sopra
trova() {
  for d in "../Progetto Xcode/FonoCleaner/Resources" "../Guide e risorse" ".."; do
    [ -f "$d/$1" ] && { echo "$d/$1"; return 0; }
  done
  return 1
}

rm -rf "$STAGING" "$DMG"
mkdir -p "$STAGING"
cp -R "$APP" "$STAGING/"
ln -s /Applications "$STAGING/Applications"

# installazione (bilingue IT/EN): fuori dall'app perché spiega come aprirla la prima volta
mancanti=""
if f="$(trova INSTALLA.html)"; then cp "$f" "$STAGING/Install EN-ITA.html"; else mancanti="$mancanti INSTALLA.html"; fi

hdiutil create -volname "$VOL" -srcfolder "$STAGING" -ov -format UDZO "$DMG"
rm -rf "$STAGING"
echo ""
echo "FATTO: \"$DMG\" creato."
if [ -n "$mancanti" ]; then
  echo "ATTENZIONE: non ho trovato:$mancanti"
  echo "Rimettilo in \"Guide e risorse\" e rilancia lo script."
fi
