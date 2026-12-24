@echo off
REM ============================================================
REM  compila.bat - crea FonoCleaner.exe (da eseguire su Windows)
REM
REM  Prerequisito: Python 3 installato da python.org
REM  (durante l'installazione spunta "Add Python to PATH").
REM
REM  Doppio clic su questo file: installa PyInstaller + mutagen e
REM  produce  dist\FonoCleaner.exe  da distribuire.
REM  I motori sono DENTRO l'exe: a chi la usa non serve Python.
REM ============================================================
setlocal
cd /d "%~dp0"

echo.
echo === FonoCleaner 1.1 - compilazione per Windows ===
echo.

python --version >nul 2>&1
if errorlevel 1 (
  echo ERRORE: Python non trovato.
  echo Installa Python 3 da https://www.python.org/downloads/
  echo Ricordati di spuntare "Add Python to PATH" durante l'installazione.
  pause
  exit /b 1
)

echo Installo PyInstaller e mutagen...
python -m pip install --upgrade pip >nul
python -m pip install --upgrade pyinstaller mutagen
if errorlevel 1 (
  echo ERRORE durante l'installazione delle dipendenze.
  pause
  exit /b 1
)

if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist dist (
  echo ERRORE: chiudi FonoCleaner se e' aperto, poi rilancia compila.bat.
  pause
  exit /b 1
)
if exist FonoCleaner.spec del /q FonoCleaner.spec

echo.
echo Compilo FonoCleaner.exe (puo' richiedere qualche minuto)...
REM  --clean        : riparte da zero, senza avanzi delle compilazioni prima
REM  --onefile      : un unico .exe
REM  --windowed     : niente finestra nera del terminale
REM  --paths engine + --hidden-import : i motori finiscono dentro l'exe
REM  --collect-all mutagen : libreria per tag e copertine
python -m PyInstaller --clean --onefile --windowed --name FonoCleaner ^
  --noupx --version-file versione.txt --icon icona.ico --add-data "icona.ico;." --add-data "logo.png;." --add-data "logo_125.png;." --add-data "logo_150.png;." --add-data "logo_200.png;." --add-data "logo_info_*.png;." ^
  --add-data "Readme EN-ITA.html;." --add-data "Guide EN-ITA.html;." ^
  --paths engine ^
  --hidden-import cleanup --hidden-import rename --hidden-import tags --hidden-import normalize ^
  --hidden-import convert --hidden-import scan --hidden-import tagmap --hidden-import normtag ^
  --hidden-import health --hidden-import bootstrap --hidden-import common ^
  --collect-all mutagen ^
  --add-data "engine;engine" ^
  app.py

if errorlevel 1 (
  echo.
  echo ERRORE durante la compilazione.
  pause
  exit /b 1
)

echo.
REM Windows ricorda le icone dei file con lo stesso nome: le faccio rileggere
ie4uinit.exe -show >nul 2>&1

echo ============================================================
echo  FATTO! L'app e' in:  dist\FonoCleaner.exe
echo  Distribuiscila insieme a "Install EN-ITA.html" (le guide sono nell'exe).
echo  Al primo avvio scarica ffmpeg e sox (serve internet).
echo ============================================================
echo.
pause
