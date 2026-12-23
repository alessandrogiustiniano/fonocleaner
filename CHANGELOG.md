# Changelog

## 1.2

**New**
- **Health › Fake 24-bit**: now you can check for fake 24-bit files, 24-bit files whose audio has 16-bit resolution. It reads the sample values, so the result is certain, not a guess. **Back to 16-bit** rewrites them in the same format keeping every piece of metadata (tags, covers, DJ data, WAV/AIFF chunks such as INFO, bext, cue and Traktor data, FLAC application and cue sheet blocks): smaller files, same audio. It works on several files at once, using Parallel jobs.
- **Health › Missing tags** (quick check): files without title, artist or album, listed by folder with what's missing, so a large library doesn't give thousands of lines.

**Changed**
- **Normalize** keeps each file's bit depth (16 or 24).
- **Normalize stops when the disk is full** (Mac and Windows), with a clear message. The file being written is discarded, so nothing is left half-written: free some space and run it again.
- **Normalize keeps all metadata**, not only tags: WAV/AIFF chunks (bext, cue, Traktor data…) and FLAC application and cue sheet blocks stay as they were.
- **Convert keeps all metadata when the format stays the same** (WAV → WAV, AIFF → AIFF): bext, cue, Traktor data and markers. When the sample rate changes, markers, loops and the broadcast time reference are moved to the same point of the track. FLAC → FLAC at the same rate keeps application and cue sheet blocks. Between different formats only tags and artwork carry over, as before.
- **Faster check:** reading the library and looking for duplicates, fake stereo and fake 24-bit files use several files at once (Parallel jobs). The fake 24-bit search is about 3× faster, and each step of the check shows the time left. **Back to 16-bit** is about 40% faster: files not changed since the check are not analysed again, and FLAC files are written to disk once instead of about twice.
- **Guides inside the app:** the Readme and the audio guide open from the two icons at the bottom left. The dmg and the Windows zip now hold only the app and a short installation page with the steps to do before opening it.
- **New icon:** a neck brush with a walnut handle, seen slightly from above, on a light background. It reads well even at small sizes.
- **New look:** lighter background colours taken from the logo (linen by day, warm graphite by night); each section has its own colour, picked up by its buttons, choices and numbers. The home has four tiles, two per row, in the recommended order (Health, Order, Sound, then Quick run; arrow keys move between them, Enter opens one; the keyboard also works inside sections and Options: arrows move, Enter presses, Esc goes back, and in Options a small coloured bar marks the row you are on). Pages are a centred column instead of the full window. Each tool shows its name, one line on what it does, its buttons and **Options**; **How it works** opens inside the app with a few one-line steps. Options windows are as tall as they need to be, with names on the left and choices on the right, their own **How it works** and short hints only for the values (the rest appears when you hover). Every choice in Options is a row with its name on the left and the alternatives on the right (for example Originals: Separate folder / Overwrite). The main button of each tool is simply **Start**. Health checks are tiles with an icon, on or off with a click.
- **Windows, layout on scaled screens (125% and up):** the home tiles and the long names in Health are no longer cut off, and text sizes match the Mac version.
- Windows: the "Final step" box is gone. FonoCleaner no longer deletes the original folder: when it's done it opens the new tracks, and the originals are yours to delete.
- **Time left in Health** is steadier: FonoCleaner first counts the files that really need checking, then works out the time from those and their size.
- **Back to 16-bit, Normalize, Convert:** AIFF and WAV files whose metadata was written slightly wrong by other programs are now read correctly, tags included.
- When a job is done, the link in the folder box says what it opens (for example "Open the folder with the normalized tracks") and opens the right folder in every section.
- **Quick run** follows the recommended order: Health → Cleanup → Resample and convert → Normalize → Rename → Tags.
- **Tags and metadata:** the Tags tool is now called that, so it's clear it works on the metadata inside the files.
- **FLAC compression** for Normalize, Back to 16-bit and Fix: 8 (smaller files, default) or 5 (about a third faster). The sound is identical.
- **More elegant layout:** titles in a serif typeface (Baskerville), slightly larger logo and section titles, small text easier to read; the guides have the same layout and a contents line at the top; the audio guide explains bit depth, fake 24-bit files and sample rate.
- **Leftover temporary files** from a forced quit or a crash are removed by the next operation on the same folder.
- Error messages from the engines are shown in the app's language.
- The log no longer has the "errors only" box: errors are already counted and highlighted.
- The "not enough space" warning in Sound appears only under the copy option, only when a copy is actually made, and says what the space is for.
- Shorter descriptions for Broken files, Paths too long and Fake 24-bit.
- **Health, cleaner screen:** the progress bar appears right below the block it comes from (check results or Repairs), as in the other screens, with the time left, and comes into view by itself. While an item is being fixed the summary steps aside. Gone: the 100% bar after a check, the "Not checked" line and the repeated details in the check names. In the report, open sections can be collapsed with **Collapse**, and on Mac the section title stays at the top while you scroll.
- FLAC tags are copied exactly (same field names, upper/lower case and order) by Normalize, Convert and repairs.

**Fixed**
- **Health on Mac** skipped Fake stereo when Duplicates was not ticked.
- **English on Mac:** several buttons and log messages were still in Italian (Pause/Resume, the end-of-run summaries, quarantine, verify, quick run…).
- **Normalize on Mac:** some healthy files gave "FAIL measure" when their tags contained characters that are not valid UTF-8 (common in WAV files tagged by older programs). They are now measured normally.

## 1.1.1

**Fixed**
- **Normalize on Mac:** with very long file or folder names (common in classical music) it stopped after a few hundred files without any error. Now it processes every file, and if a run ever ends early it says so in the log.
- **Normalize on a copy** (Mac and Windows): files are written to a temporary file and renamed only when finished, so an interrupted run can no longer leave a cut-off file that the next run would skip as already done.

**Changed**
- New logo: the brush head is narrower and rounder, closer to a real neck duster.

## 1.1

**New**
- **Order › Tags**: keeps only the standard tags (title, artist, album, album artist, year, genre, track, disc, comment, grouping, composer, encoder, cover art) and removes the rest – URLs, online service IDs, ReplayGain, lyrics, custom fields. The audio is never touched.
  - BPM, key, label, catalog number and ISRC can be kept (on by default).
  - DJ software data saved in the files can be kept: cue points, beatgrids and energy from Serato, Traktor and Mixed In Key (on by default).
  - The marker of already normalized tracks always stays.
  - Removed tags can't be recovered, so the app asks before it starts.
- **Title Case in tags**: title, artist, album and album artist with the same rules as Rename (acronyms, Roman numerals and text in [brackets] are respected).
- Both options are saved in the preset and can run in Quick start.
- **Health remembers the files already checked**: a file that hasn't changed (same size and modification date) is not listened to again, so the deep check and Quick start are much faster from the second time. Broken files are always checked again. On by default; untick "Remember files already checked" to listen to everything again.
- **Ko-fi** link in the About window.

**Fixed**
- Tags: with "Keep DJ software data" on, Mixed In Key data (cue points, beatgrid, energy level) is now kept; the encoder and grouping fields always stay (Mixed In Key can write the energy in the grouping).
- Time remaining: the estimate is now steady and matches the progress bar. It counts down every second, ignores pauses and skipped files, and is translated in English. On Windows, Cleanup and Rename no longer show estimates that are far too long.

**Changed**
- Build instructions and guides updated; the Mac app reads its version number by itself.

## 1.0

First public release: Normalize, Resample and convert, Cleanup, Rename, Health (check, broken files, duplicates, Traktor data), Quick start, presets, Italian and English, dark and light theme.

---

## Novità

### 1.2
- **Nuovo: Salute › Falsi 24 bit.** Adesso si possono verificare i falsi 24 bit: file a 24 bit il cui audio ha la risoluzione di un 16 bit. Legge i valori dei campioni: il risultato è certo, non una stima. **Riporta a 16 bit** li riscrive nello stesso formato conservando tutti i metadati (tag, copertine, dati DJ, chunk WAV/AIFF come INFO, bext, cue e dati Traktor, blocchi FLAC application e cue sheet): file più leggeri, audio uguale. Lavora su più file insieme, secondo Processi paralleli.
- **Nuovo: Salute › Tag mancanti** (controllo rapido): file senza titolo, artista o album, elencati per cartella con i campi che mancano, così una libreria grande non dà migliaia di righe.
- **Normalizza** mantiene la profondità di ogni file (16 o 24 bit).
- **Normalizza si ferma a disco pieno** (Mac e Windows), con un messaggio chiaro. Il file in scrittura viene scartato, quindi niente resta a metà: libera spazio e rilancia.
- **Normalizza conserva tutti i metadati**, non solo i tag: chunk WAV/AIFF (bext, cue, dati Traktor…) e blocchi FLAC application e cue sheet restano com'erano.
- **Converti conserva tutti i metadati quando il formato resta lo stesso** (WAV → WAV, AIFF → AIFF): bext, cue, dati Traktor e marker. Se cambia la frequenza, marker, loop e riferimento temporale broadcast vengono spostati nello stesso punto del brano. FLAC → FLAC alla stessa frequenza conserva i blocchi application e cue sheet. Tra formati diversi passano solo tag e copertine, come prima.
- **Controllo più veloce:** la lettura della libreria e la ricerca di doppioni, falsi stereo e falsi 24 bit lavorano su più file insieme (Processi paralleli). La ricerca dei falsi 24 bit è circa 3 volte più veloce, e ogni fase del controllo mostra il tempo rimanente. **Riporta a 16 bit** è circa il 40% più veloce: i file non cambiati dal controllo non vengono ri-analizzati, e i FLAC si scrivono sul disco una volta sola invece di circa due.
- **Guide dentro l'app:** il Leggimi e la guida all'audio si aprono dalle due icone in basso a sinistra. Il dmg e lo zip Windows ora contengono solo l'app e una breve pagina di installazione con i passi da fare prima di aprirla.
- **Nuova icona:** un pennello da barbiere con manico in noce, visto leggermente dall'alto, su sfondo chiaro. Si legge bene anche piccola.
- **Nuovo aspetto:** fondi più chiari, con i colori del logo (lino di giorno, grafite calda di sera); ogni sezione ha il suo colore, ripreso da pulsanti, scelte e numeri. La home ha quattro riquadri, due per riga, nell'ordine consigliato (Salute, Ordine, Suono, poi Avvio veloce; le frecce si muovono tra i riquadri, Invio entra; la tastiera funziona anche nelle sezioni e nelle Opzioni: le frecce si muovono, Invio attiva, Esc torna indietro, e nelle Opzioni una barretta colorata segna la riga su cui sei). Le pagine sono una colonna centrata invece di tutta la finestra. Ogni strumento mostra il nome, una riga su cosa fa, i pulsanti e **Opzioni**; **Come funziona** si apre dentro l'app con pochi passi di una riga. Le finestre delle Opzioni sono alte quanto serve, con i nomi a sinistra e le scelte a destra, il loro **Come funziona** e suggerimenti brevi solo sui valori (il resto compare passandoci sopra). Ogni scelta nelle Opzioni è una riga con il nome a sinistra e le voci a destra (per esempio Originali: Cartella a parte / Sovrascrivi). Il pulsante principale di ogni strumento si chiama semplicemente **Avvia**. I controlli di Salute sono riquadri con un'icona, accesi o spenti con un clic.
- **Windows, impaginazione sugli schermi ingranditi (dal 125% in su):** i riquadri della home e i nomi lunghi in Salute non vengono più tagliati, e le grandezze dei testi sono quelle della versione Mac.
- Windows: tolto il riquadro "Passo finale". FonoCleaner non cancella più la cartella originale: a lavoro finito apre i brani nuovi, e gli originali li elimini tu.
- **Tempo rimanente in Salute** più stabile: FonoCleaner prima conta i file da analizzare davvero, poi calcola il tempo su quelli e sul loro peso.
- **Riporta a 16 bit, Normalizza, Converti:** gli AIFF e i WAV con i metadati scritti un po' male da altri programmi ora si leggono bene, tag compresi.
- A lavoro finito, il link nel riquadro della cartella dice cosa apre (per esempio "Apri la cartella con i brani normalizzati") e apre quella giusta in ogni sezione.
- **Avvio veloce** segue l'ordine consigliato: Salute → Pulizia → Ricampiona e converti → Normalizza → Rinomina → Tag.
- **Tag e metadati:** lo strumento Tag si chiama così, perché si capisca che lavora sui metadati dentro i file.
- **Compressione FLAC** per Normalizza, Riporta a 16 bit e Correggi: 8 (file più piccoli, di base) o 5 (circa un terzo più veloce). Il suono è identico.
- **Aspetto più elegante:** titoli in un carattere con grazie (Baskerville), logo e titoli delle sezioni un poco più grandi, testi piccoli più leggibili; le guide hanno la stessa impaginazione e un indice in alto; la guida all'audio spiega profondità in bit, falsi 24 bit e frequenza di campionamento.
- **File temporanei rimasti** da una chiusura forzata o da un blocco vengono tolti dall'operazione successiva sulla stessa cartella.
- I messaggi di errore dei motori compaiono nella lingua dell'app.
- **Registro:** tolta la spunta "solo errori"; gli errori sono già contati ed evidenziati.
- L'avviso "spazio insufficiente" in Suono compare solo sotto l'opzione della copia, solo quando la copia si crea davvero, e dice a cosa serve lo spazio.
- Descrizioni più brevi per File rotti, Percorsi troppo lunghi e Falsi 24 bit.
- **Salute, schermata più pulita:** la barra di avanzamento compare subito sotto il blocco da cui parte (risultati del controllo o Riparazioni), come nelle altre schede, con il tempo rimanente, e si porta in vista da sola. Mentre si sistema una voce il riepilogo si fa da parte. Tolti: la barra al 100% a controllo finito, la riga "Non controllati" e i dettagli ripetuti nei nomi dei controlli. Nel resoconto le sezioni aperte si richiudono con **Riduci**, e sul Mac il titolo della sezione resta in alto mentre scorri.
- I tag FLAC vengono copiati esattamente (stessi nomi dei campi, maiuscole e ordine) da Normalizza, Converti e dalle riparazioni.
- **Corretto (Mac):** Salute saltava i falsi stereo se non era spuntato anche Doppioni.
- **Inglese sul Mac:** diversi pulsanti e messaggi del registro erano ancora in italiano (Pausa/Riprendi, riepiloghi di fine lavoro, quarantena, verifica, avvio veloce…).
- **Corretto (Mac):** Normalizza dava "FAIL misura" su alcuni file sani con tag contenenti caratteri non validi in UTF-8 (frequente nei WAV taggati con programmi vecchi). Ora vengono misurati normalmente.

### 1.1.1
- **Corretto Normalizza su Mac**: con nomi di file o cartelle molto lunghi (frequenti nella musica classica) si fermava dopo qualche centinaio di file senza errori. Ora li elabora tutti, e se un'elaborazione finisse prima del previsto lo scrive nel registro.
- **Corretto Normalizza su copia** (Mac e Windows): ogni file viene scritto su un temporaneo e rinominato solo a lavoro finito. Un'interruzione non può più lasciare un file troncato che la volta dopo verrebbe saltato come già fatto.
- **Nuovo logo**: il pelo del pennello è più stretto e più bombato, più vicino a un vero pennello da barbiere.

### 1.1
- **Ordine › Tag**: tiene solo i tag standard (titolo, artista, album, artista album, anno, genere, traccia, disco, commento, raggruppamento, compositore, encoder, copertina) e toglie il resto: URL, ID dei servizi online, ReplayGain, testi, campi personalizzati. L'audio non viene mai toccato.
  - Si possono tenere BPM, tonalità, etichetta, catalogo e ISRC (attivo di base).
  - Si possono tenere i dati dei programmi DJ salvati nei file: cue point, beatgrid ed energia di Serato, Traktor e Mixed In Key (attivo di base).
  - Il marcatore dei brani già normalizzati resta sempre.
  - I tag tolti non si possono recuperare: prima di partire l'app chiede conferma.
- **Maiuscole nei tag**: titolo, artista, album e artista album con le stesse regole di Rinomina.
- Entrambe le opzioni si salvano nel preset e possono girare nell'Avvio veloce.
- **Salute ricorda i file già controllati**: un file non cambiato (stesso peso e stessa data di modifica) non viene riascoltato, quindi dalla seconda volta il controllo approfondito e l'Avvio veloce sono molto più veloci. I file rotti si ricontrollano sempre. Attiva di base; togli la spunta "Ricorda i file già controllati" per riascoltare tutto.
- Link **Ko-fi** nella finestra Informazioni.
- **Corretto Tag**: con "Tieni i dati dei programmi DJ" ora restano i dati di Mixed In Key (cue point, beatgrid, livello di energia); i campi encoder e raggruppamento restano sempre (Mixed In Key può scrivere l'energia nel raggruppamento).
- **Corretto il tempo rimanente**: la stima è stabile e coerente con la barra, scende secondo per secondo, non conta le pause e i file saltati, ed è tradotta in inglese. Su Windows Pulizia e Rinomina non mostrano più stime molto più lunghe del vero.
- Istruzioni di compilazione e guide aggiornate; l'app Mac legge da sola il suo numero di versione.

### 1.0
Prima versione pubblica.
