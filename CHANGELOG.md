# Changelog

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
