# Changelog

## 1.1

**New**
- **Order › Tags**: keeps only the standard tags (title, artist, album, album artist, year, genre, track, disc, comment, composer, cover art) and removes the rest – encoder notes, URLs, online service IDs, ReplayGain, lyrics, custom fields. The audio is never touched.
  - BPM, key, label, catalog number and ISRC can be kept (on by default).
  - DJ software data saved in the files can be kept: Serato cue points and beatgrids, Traktor data (on by default).
  - The marker of already normalized tracks always stays.
  - Removed tags can't be recovered, so the app asks before it starts.
- **Title Case in tags**: title, artist, album and album artist with the same rules as Rename (acronyms, Roman numerals and text in [brackets] are respected).
- Both options are saved in the preset and can run in Quick start.
- **Health remembers the files already checked**: a file that hasn't changed (same size and modification date) is not listened to again, so the deep check and Quick start are much faster from the second time. Broken files are always checked again. On by default; untick "Remember files already checked" to listen to everything again.
- **Ko-fi** link in the About window.

**Changed**
- Build instructions and guides updated; the Mac app reads its version number by itself.

## 1.0

First public release: Normalize, Resample and convert, Cleanup, Rename, Health (check, broken files, duplicates, Traktor data), Quick start, presets, Italian and English, dark and light theme.

---

## Novità

### 1.1
- **Ordine › Tag**: tiene solo i tag standard (titolo, artista, album, artista album, anno, genere, traccia, disco, commento, compositore, copertina) e toglie il resto: commenti degli encoder, URL, ID dei servizi online, ReplayGain, testi, campi personalizzati. L'audio non viene mai toccato.
  - Si possono tenere BPM, tonalità, etichetta, catalogo e ISRC (attivo di base).
  - Si possono tenere i dati dei programmi DJ salvati nei file: cue point e beatgrid di Serato, dati di Traktor (attivo di base).
  - Il marcatore dei brani già normalizzati resta sempre.
  - I tag tolti non si possono recuperare: prima di partire l'app chiede conferma.
- **Maiuscole nei tag**: titolo, artista, album e artista album con le stesse regole di Rinomina.
- Entrambe le opzioni si salvano nel preset e possono girare nell'Avvio veloce.
- **Salute ricorda i file già controllati**: un file non cambiato (stesso peso e stessa data di modifica) non viene riascoltato, quindi dalla seconda volta il controllo approfondito e l'Avvio veloce sono molto più veloci. I file rotti si ricontrollano sempre. Attiva di base; togli la spunta "Ricorda i file già controllati" per riascoltare tutto.
- Link **Ko-fi** nella finestra Informazioni.
- Istruzioni di compilazione e guide aggiornate; l'app Mac legge da sola il suo numero di versione.

### 1.0
Prima versione pubblica.
