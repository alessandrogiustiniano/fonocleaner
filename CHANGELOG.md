# Changelog

## 1.1

**New**
- **Order › Tags and metadata**: keeps only the standard tags (title, artist, album, album artist, year, genre, track, disc, comment, grouping, composer, encoder, cover art) and removes the rest: URLs, online service IDs, ReplayGain, lyrics, custom fields. BPM, key, label, catalog number, ISRC and DJ data (Serato, Traktor, Mixed In Key) can be kept. The audio is never touched.
  - **Comments: Mixed In Key only** keeps the key, energy and BPM that Mixed In Key writes in the comments and removes the rest: `10A - www.Beatport.com` becomes `10A`. Off by default.
  - **Title Case** for title, artist, album and album artist, with the same rules as Rename.
  - **Preview** shows what would change, file by file. Removed tags can't be recovered, so the app also asks before it starts.
- **Health › Fake 24-bit**: finds 24-bit files whose audio has 16-bit resolution, by reading the sample values. **Back to 16-bit** rewrites them in the same format with all their metadata: smaller files, same audio.
- **Health › Missing tags**: files without title, artist or album, listed by folder.
- **Health remembers the files already checked**: unchanged files are not analysed again, so the next checks are much faster.
- **Show details** in every report: what was done to each file. Saved in the preset.
- **How it works** in every tool and in its Options: a few short steps, inside the app.
- **Keyboard everywhere**: arrows move, Enter presses, Esc goes back.
- **Guides inside the app**: how to use it and understanding audio, from the two icons at the bottom left.

**Changed**
- **New look and new icon**: each section has its own colour, the settings are in **Options**, small text is easier to read.
- **Normalize** keeps each file's bit depth and all its metadata (WAV/AIFF chunks and FLAC blocks too), and stops with a clear message when the disk is full.
- **Convert** keeps all metadata when the format stays the same, and moves the markers to the right point when the sample rate changes.
- **FLAC compression** in Resample and convert and in Health, each with its own setting: smaller files or faster work. The sound is identical.
- **Broken files**: FLAC files are also compared with the checksum (MD5) they carry inside, so even tiny damage is found.
- **Faster checks**: several files at once, with a steady time left.
- **Quick run** follows the recommended order: Health → Cleanup → Resample and convert → Normalize → Rename → Tags.
- **Your presets and the memory of past checks have a safety copy**: if a cleaning app deletes them, FonoCleaner gets them back by itself.
- **Mac, first launch**: the app no longer asks for your password. If Homebrew is missing, it sends you to its official site.
- While it works the computer doesn't go to sleep, and closing the app asks first.
- When Normalize or Convert is done, one click opens the folder with the new tracks. FonoCleaner no longer deletes the original folder: that's up to you.

**Fixed**
- Normalize on Mac: with very long file or folder names it stopped early without an error; some healthy files gave "FAIL measure" because of unusual characters in their tags; the final count could be missing.
- An interrupted Normalize no longer leaves cut-off files, and leftover temporary files are removed by the next run.
- Silent tracks are left as they are.
- AIFF and WAV files with slightly wrong metadata are read correctly, tags included.
- Slow checks now work on a folder whose name ends in `-NORM`.
- The app starts in the computer's language and remembers the one you choose; messages and errors follow it.
- The Cleanup preview shows the right number of files.
- Stopping a fix halfway keeps the files still to be fixed in the list.
- Duplicates: the comparison is faster on very large libraries.
- Rename: very long names, and curly quotes on Windows.
- Windows: layout on scaled screens (125% and up).

## 1.0

First public release: Normalize, Resample and convert, Cleanup, Rename, Health (check, broken files, duplicates, Traktor data), Quick start, presets, Italian and English, dark and light theme.

---

## Novità

### 1.1
- **Nuovo: Ordine › Tag e metadati.** Tiene solo i tag standard (titolo, artista, album, artista album, anno, genere, traccia, disco, commento, raggruppamento, compositore, encoder, copertina) e toglie il resto: URL, ID dei servizi online, ReplayGain, testi, campi personalizzati. Si possono tenere BPM, tonalità, etichetta, catalogo, ISRC e i dati DJ (Serato, Traktor, Mixed In Key). L'audio non viene mai toccato.
  - **Commenti: Solo Mixed In Key** tiene tonalità, energia e BPM che Mixed In Key scrive nei commenti e toglie il resto: `10A - www.Beatport.com` diventa `10A`. Di base è spento.
  - **Maiuscole** per titolo, artista, album e artista album, con le stesse regole di Rinomina.
  - **Anteprima** mostra cosa cambierebbe, file per file. I tag tolti non si possono recuperare, quindi l'app chiede anche conferma.
- **Nuovo: Salute › Falsi 24 bit.** Trova i file a 24 bit il cui audio ha la risoluzione di un 16 bit, leggendo i valori dei campioni. **Riporta a 16 bit** li riscrive nello stesso formato con tutti i metadati: file più leggeri, audio uguale.
- **Nuovo: Salute › Tag mancanti.** File senza titolo, artista o album, elencati per cartella.
- **Salute ricorda i file già controllati**: quelli non cambiati non vengono ri-analizzati, quindi i controlli successivi sono molto più veloci.
- **Mostra dettagli** in ogni resoconto: cosa è stato fatto a ogni file. Si salva nel preset.
- **Come funziona** in ogni strumento e nelle sue Opzioni: pochi passi brevi, dentro l'app.
- **Tastiera ovunque**: le frecce si muovono, Invio attiva, Esc torna indietro.
- **Guide dentro l'app**: come si usa e Capire l'audio, dalle due icone in basso a sinistra.
- **Nuovo aspetto e nuova icona**: ogni sezione ha il suo colore, le impostazioni stanno in **Opzioni**, i testi piccoli si leggono meglio.
- **Normalizza** mantiene la profondità e tutti i metadati di ogni file (anche chunk WAV/AIFF e blocchi FLAC), e si ferma con un messaggio chiaro a disco pieno.
- **Converti** conserva tutti i metadati quando il formato resta lo stesso, e sposta i marker nel punto giusto se cambia la frequenza.
- **Compressione FLAC** in Ricampiona e converti e in Salute, ognuna con la sua: file più piccoli o lavoro più veloce. Il suono è identico.
- **File rotti**: i FLAC vengono confrontati anche con l'impronta (MD5) che contengono, così si trovano anche i danni minimi.
- **Controlli più veloci**: più file insieme, con un tempo rimanente stabile.
- **Avvio veloce** segue l'ordine consigliato: Salute → Pulizia → Ricampiona e converti → Normalizza → Rinomina → Tag.
- **Preset e memoria dei controlli hanno una copia di sicurezza**: se un programma di pulizia li cancella, FonoCleaner li recupera da solo.
- **Mac, primo avvio**: l'app non chiede più la password. Se manca Homebrew, ti manda al suo sito ufficiale.
- Mentre lavora il computer non va in sospensione, e chiudendo l'app chiede conferma.
- Finiti Normalizza o Converti, un clic apre la cartella con i brani nuovi. FonoCleaner non cancella più la cartella originale: decidi tu.
- Corretto (Mac): con nomi di file o cartelle molto lunghi Normalizza si fermava prima della fine senza errori; alcuni file sani davano "FAIL misura" per caratteri insoliti nei tag; il conteggio finale poteva mancare.
- Corretto: un Normalizza interrotto non lascia più file troncati, e i file temporanei rimasti vengono tolti la volta dopo.
- Corretto: i brani silenziosi restano come sono.
- Corretto: gli AIFF e i WAV con metadati un po' sbagliati si leggono bene, tag compresi.
- Corretto: i controlli lenti funzionano anche su una cartella con il nome che finisce in `-NORM`.
- Corretto: l'app parte nella lingua del computer e ricorda quella scelta; anche messaggi ed errori la seguono.
- Corretto: l'anteprima di Pulizia dà il numero giusto di file.
- Corretto: interrompendo una correzione a metà, i file ancora da sistemare restano in elenco.
- Doppioni: confronto più veloce sulle librerie molto grandi.
- Rinomina: corretti i nomi molto lunghi e, su Windows, le virgolette curve.
- Corretto (Windows): impaginazione sugli schermi ingranditi (dal 125% in su).

### 1.0
Prima versione pubblica.
