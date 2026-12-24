"""strings.py - testi IT/EN di FonoCleaner per Windows.
Generato dalla tabella della versione Mac (Localization.swift), così le due
versioni dicono le stesse cose; poche voci adattate a Windows."""

LANGS = ("it", "en")

T = {
 "tag.modifica": [
  "modifica",
  "changes"
 ],
 "tag.report": [
  "solo report",
  "report only"
 ],
 "tag.titolo": [
  "Tag (metadati)",
  "Tags (metadata)"
 ],
 "tag.titolo.log": [
  "Tag",
  "Tags"
 ],
 "tag.desc": [
  "Mette in ordine i metadati dei file audio (titolo, artista, album…). L'audio non viene mai toccato.",
  "Tidies up the metadata of your audio files (title, artist, album…). The audio is never touched."
 ],
 "tag.pulisci": [
  "Tieni solo i tag standard",
  "Keep only the standard tags"
 ],
 "tag.pulisci.h": [
  "Restano titolo, artista, album, artista album, anno, genere, traccia, disco, commento, raggruppamento, compositore, encoder e copertina. Il resto va via: URL, ID dei servizi online, ReplayGain, testi, campi personalizzati.",
  "Title, artist, album, album artist, year, genre, track, disc, comment, grouping, composer, encoder and cover art stay. The rest goes: URLs, online service IDs, ReplayGain, lyrics, custom fields."
 ],
 "tag.extra": [
  "Tieni anche BPM, tonalità, etichetta, catalogo e ISRC",
  "Also keep BPM, key, label, catalog number and ISRC"
 ],
 "tag.extra.h": [
  "Dati utili a DJ e collezionisti.",
  "Useful for DJs and collectors."
 ],
 "tag.dj": [
  "Tieni i dati dei programmi DJ",
  "Keep DJ software data"
 ],
 "tag.dj.h": [
  "Cue point, beatgrid ed energia salvati nei file da Serato, Traktor e Mixed In Key. Rekordbox tiene tutto nel suo database: non viene toccato.",
  "Cue points, beatgrids and energy saved in the files by Serato, Traktor and Mixed In Key. Rekordbox keeps everything in its own database: it isn't touched."
 ],
 "tag.maiuscole": [
  "Maiuscole nei tag",
  "Title Case in tags"
 ],
 "tag.maiuscole.h": [
  "Titolo, artista, album e artista album con le stesse regole di Rinomina: rispetta sigle (DJ, EP), numeri romani e il testo tra [quadre].",
  "Title, artist, album and album artist with the same rules as Rename: acronyms (DJ, EP), Roman numerals and text in [brackets] are respected."
 ],
 "tag.nomotore": [
  "Serve Python con mutagen: l'app lo installa da sola al primo avvio.",
  "Needs Python with mutagen: the app installs it by itself on first launch."
 ],
 "tag.conferma.titolo": [
  "Togliere i tag non standard?",
  "Remove the non-standard tags?"
 ],
 "tag.conferma.testo": [
  "I tag tolti non si possono recuperare. Con Anteprima vedi prima quali, file per file.",
  "Removed tags can't be recovered. Preview shows you which ones first, file by file."
 ],
 "tag.conferma.vai": [
  "Togli i tag",
  "Remove tags"
 ],
 "tag.log.tolti": [
  "%ld tag tolti",
  "%ld tags removed"
 ],
 "tag.log.cap": [
  "%ld campi in maiuscolo",
  "%ld fields capitalized"
 ],
 "tag.log.illeggibile": [
  "tag illeggibili",
  "unreadable tags"
 ],
 "tag.log.fine": [
  "Completato. %ld file sistemati su %ld, %ld non letti.",
  "Done. %ld of %ld files fixed, %ld unreadable."
 ],
 "avv.tag.pulisci": [
  "tag puliti",
  "tags cleaned"
 ],
 "avv.tag.maiuscole": [
  "maiuscole nei tag",
  "Title Case in tags"
 ],
 "det.mostra": [
  "Mostra dettagli",
  "Show details"
 ],
 "det.mostra.h": [
  "Elenca cosa è stato fatto a ogni file. La scelta si salva nel preset.",
  "Lists what was done to each file. The choice is saved in the preset."
 ],
 "det.gia": [
  "già normalizzato",
  "already normalized"
 ],
 "det.fatto": [
  "già fatto la volta scorsa",
  "already done last time"
 ],
 "det.giusto": [
  "volume invariato",
  "loudness unchanged"
 ],
 "det.copiato": [
  "già a posto, copiato com'era",
  "already fine, copied as is"
 ],
 "det.esiste": [
  "saltato, esiste già: %s",
  "skipped, already exists: %s"
 ],
 "det.quar": [
  "in quarantena",
  "quarantined"
 ],
 "det.canc": [
  "cancellato",
  "deleted"
 ],
 "tag.log.tolto1": [
  "1 tag tolto",
  "1 tag removed"
 ],
 "tag.log.cap1": [
  "1 campo in maiuscolo",
  "1 field capitalized"
 ],
 "tag.log.comm.via": [
  "commento tolto: “%s”",
  "comment removed: “%s”"
 ],
 "tag.log.comm": [
  "commento: “%s” → “%s”",
  "comment: “%s” → “%s”"
 ],
 "tag.anteprima.log": [
  "Anteprima tag",
  "Tag preview"
 ],
 "tag.log.fine.dry": [
  "Anteprima completata. %d file da sistemare su %d, %d non letti.",
  "Preview complete. %d of %d files to fix, %d unreadable."
 ],
 "opz.commenti": [
  "Commenti",
  "Comments"
 ],
 "opz.commenti.mik": [
  "Solo Mixed In Key",
  "Mixed In Key only"
 ],
 "tag.commenti.h": [
  "Solo Mixed In Key tiene tonalità, energia e BPM scritti nei commenti da Mixed In Key (10A, Energy 7, 10A - 126…) e toglie tutto il resto.",
  "Mixed In Key only keeps the key, energy and BPM that Mixed In Key writes in the comments (10A, Energy 7, 10A - 126…) and removes everything else."
 ],
 "tag.conferma.comm": [
  "Togliere i commenti?",
  "Remove the comments?"
 ],
 "avv.tag.commenti": [
  "solo commenti Mixed In Key",
  "Mixed In Key comments only"
 ],
 "cnt.tagged": [
  "sistemati",
  "fixed"
 ],
 "sub.normalizza": [
  "Loudness allo stesso livello · dinamica preservata",
  "Same perceived loudness · dynamics preserved"
 ],
 "sub.ricampiona": [
  "Da 96/192 kHz a 48 o 44.1 · converte tra WAV, AIFF e FLAC",
  "From 96/192 kHz to 48 or 44.1 · converts between WAV, AIFF and FLAC"
 ],
 "sub.rinomina": [
  "Nomi ordinati e coerenti · con anteprima",
  "Tidy, consistent names · with preview"
 ],
 "sub.pulizia": [
  "Rimuovi i file di sistema inutili · audio al sicuro",
  "Remove useless system files · audio stays safe"
 ],
 "tab.pulizia": [
  "1 · Pulizia",
  "1 · Cleanup"
 ],
 "tab.ricampiona": [
  "2 · Ricampiona",
  "2 · Resample"
 ],
 "tab.normalizza": [
  "3 · Normalizza",
  "3 · Normalize"
 ],
 "tab.rinomina": [
  "4 · Rinomina",
  "4 · Rename"
 ],
 "flow.help": [
  "Flusso consigliato: **Pulizia** (togli i file inutili) → **Ricampiona** (prima della normalizzazione) → **Normalizza** → **Rinomina**. Su ogni scheda la cartella è la stessa scelta in alto.",
  "Suggested flow: **Cleanup** (remove useless files) → **Resample** (before normalizing) → **Normalize** → **Rename**. The folder chosen at the top is shared by every tab."
 ],
 "lang.label": [
  "Lingua",
  "Language"
 ],
 "env.ready": [
  "Ambiente pronto",
  "Environment ready"
 ],
 "env.preparing": [
  "Preparazione ambiente…",
  "Preparing environment…"
 ],
 "env.notready": [
  "Ambiente non pronto",
  "Environment not ready"
 ],
 "env.retry": [
  "Riprova",
  "Retry"
 ],
 "folder.label": [
  "Cartella musicale",
  "Music folder"
 ],
 "folder.empty": [
  "Trascina qui la cartella dei brani (o un brano), o usa “Scegli…”",
  "Drag your music folder (or a track) here, or use “Choose…”"
 ],
 "folder.pick": [
  "Scegli la cartella con i brani. Se scegli un brano, uso la sua cartella.",
  "Choose the folder with your tracks. If you pick a track, its folder is used."
 ],
 "folder.fromfile": [
  "Hai scelto un file: uso la cartella che lo contiene.",
  "You picked a file: using the folder that contains it."
 ],
 "folder.choose": [
  "Scegli…",
  "Choose…"
 ],
 "folder.drop": [
  "rilascia qui",
  "drop here"
 ],
 "folder.openNorm": [
  "Apri la cartella con i brani normalizzati",
  "Open the folder with the normalized tracks"
 ],
 "folder.openConv": [
  "Apri la cartella con i brani convertiti",
  "Open the folder with the converted tracks"
 ],
 "folder.open": [
  "Apri la cartella in Esplora file",
  "Open the folder in File Explorer"
 ],
 "act.preview": [
  "Anteprima",
  "Preview"
 ],
 "act.stop": [
  "Interrompi",
  "Stop"
 ],
 "act.pause": [
  "Pausa",
  "Pause"
 ],
 "act.resume": [
  "Riprendi",
  "Resume"
 ],
 "act.apply": [
  "Applica",
  "Apply"
 ],
 "norm.params": [
  "Normalizza",
  "Normalize"
 ],
 "norm.target": [
  "Target LUFS",
  "Target LUFS"
 ],
 "norm.target.hint": [
  "LUFS = quanto forte suona il brano all'orecchio. Il livello a cui portarli tutti · consigliato: -16",
  "LUFS = how loud a track sounds to the ear. The level to bring them all to · recommended: -16"
 ],
 "norm.ceiling": [
  "Ceiling (dBTP)",
  "Ceiling (dBTP)"
 ],
 "norm.ceiling.hint": [
  "dBTP = quanto vicino al “traboccare” (distorsione). Nessun brano lo supera · consigliato: -1.0",
  "dBTP = how close to “overflowing” (distortion). No track goes past it · recommended: -1.0"
 ],
 "tema.chiaro": [
  "Tema chiaro",
  "Light theme"
 ],
 "tema.scuro": [
  "Tema scuro",
  "Dark theme"
 ],
 "norm.lr": [
  "Correggi bilanciamento L/R",
  "Fix L/R balance"
 ],
 "norm.lr.on": [
  "Pareggia i canali solo se lo sbilanciamento è sotto la soglia",
  "Evens the channels only if the imbalance is below the threshold"
 ],
 "norm.lr.off": [
  "Canali sinistro e destro lasciati invariati",
  "Left and right channels left unchanged"
 ],
 "norm.lrthr": [
  "Soglia L/R (dB)",
  "L/R threshold (dB)"
 ],
 "norm.lrthr.hint": [
  "Corregge solo sotto questa differenza · consigliato: 1.5",
  "Corrects only below this difference · recommended: 1.5"
 ],
 "norm.jobs": [
  "Processi paralleli",
  "Parallel jobs"
 ],
 "norm.normalize": [
  "Normalizza",
  "Normalize"
 ],
 "norm.inplace": [
  "Sovrascrivi gli originali (non creare una cartella a parte)",
  "Overwrite the originals (don't create a separate folder)"
 ],
 "norm.inplace.on": [
  "⚠︎ I file verranno modificati sul posto. Assicurati di avere un backup.",
  "⚠︎ Files will be changed in place. Make sure you have a backup."
 ],
 "norm.inplace.off": [
  "Cartella a parte: i brani nuovi vanno in una cartella accanto alla tua. Sovrascrivi: cambia i tuoi file, senza creare niente.",
  "Separate folder: the new tracks go into a folder next to yours. Overwrite: changes your files and creates nothing."
 ],
 "rs.label": [
  "Ricampiona e converti",
  "Resample and convert"
 ],
 "rs.desc": [
  "Porta i file ad alta risoluzione (96, 192 kHz…) a 48 o 44.1 kHz con SoX, restando lossless. Converte anche tra WAV, AIFF e FLAC. Tag e copertine restano; se cambia solo il formato l'audio è identico bit per bit.",
  "Brings high-resolution files (96, 192 kHz…) down to 48 or 44.1 kHz with SoX, staying lossless. It also converts between WAV, AIFF and FLAC. Tags and artwork stay; if only the format changes the audio is bit-for-bit identical."
 ],
 "rs.freq": [
  "Frequenza",
  "Sample rate"
 ],
 "rs.freq.48": [
  "Porta a 48 kHz solo i file sopra i 48 kHz (96, 192…), restando lossless. Gli altri restano come sono.",
  "Brings only files above 48 kHz (96, 192…) down to 48 kHz, staying lossless. The others stay as they are."
 ],
 "rs.freq.441": [
  "Porta a 44.1 kHz (qualità CD) solo i file sopra i 44.1 kHz. Gli altri restano come sono.",
  "Brings only files above 44.1 kHz down to 44.1 kHz (CD rate). The others stay as they are."
 ],
 "rs.jobs.hint": [
  "il ricampionamento è pesante su disco",
  "resampling is disk-heavy"
 ],
 "rs.resample": [
  "Ricampiona e converti",
  "Resample and convert"
 ],
 "rs.inplace": [
  "Sovrascrivi gli originali (non creare cartella a parte)",
  "Overwrite originals (don't create a separate folder)"
 ],
 "rs.inplace.on": [
  "⚠︎ I file verranno modificati sul posto. Assicurati di avere un backup.",
  "⚠︎ Files will be changed in place. Make sure you have a backup."
 ],
 "rs.inplace.off": [
  "Cartella a parte: i brani nuovi vanno in una cartella accanto alla tua. Sovrascrivi: cambia i tuoi file, senza creare niente.",
  "Separate folder: the new tracks go into a folder next to yours. Overwrite: changes your files and creates nothing."
 ],
 "p.jobs.hint": [
  "Quanti file insieme. Più alti = più veloce ma più carico; su disco esterno tienilo basso (3–4).",
  "How many files at once. Higher = faster but heavier; on an external drive keep it low (3–4)."
 ],
 "ren.chain": [
  "Catena di rinomina",
  "Rename chain"
 ],
 "ren.chain.desc": [
  "Spunta i passaggi da applicare ai nomi di file e cartelle. Girano nell'ordine qui sotto.",
  "Tick the steps to apply to file and folder names. They run in the order below."
 ],
 "ren.special": [
  "Caratteri speciali",
  "Special characters"
 ],
 "ren.special.h": [
  "Uniforma trattini, virgolette, apostrofi e spazi invisibili.",
  "Normalizes dashes, quotes, apostrophes and invisible spaces."
 ],
 "ren.backslash": [
  "Backslash prima dell'apostrofo",
  "Backslash before apostrophe"
 ],
 "ren.backslash.h": [
  "Toglie le barre rovesciate rimaste nei nomi (Track\\'s → Track's).",
  "Removes leftover backslashes from names (Track\\'s → Track's)."
 ],
 "ren.underscore": [
  "Underscore → spazi",
  "Underscores → spaces"
 ],
 "ren.underscore.h": [
  "Trasforma i trattini bassi in spazi.",
  "Turns underscores into spaces."
 ],
 "ren.markers": [
  "Rimuovi diciture superflue",
  "Remove extra labels"
 ],
 "ren.markers.h": [
  "Toglie “Original Mix”, “Vinyl Only”, “Master Digital”.",
  "Removes “Original Mix”, “Vinyl Only”, “Master Digital”."
 ],
 "ren.comma": [
  "Virgola coerente",
  "Consistent commas"
 ],
 "ren.comma.h": [
  "Niente spazio prima, uno spazio dopo la virgola.",
  "No space before, one space after the comma."
 ],
 "ren.spaces": [
  "Spazi di troppo",
  "Extra spaces"
 ],
 "ren.spaces.h": [
  "Riduce gli spazi doppi e quello prima dell'estensione.",
  "Collapses double spaces and the one before the extension."
 ],
 "ren.capfold": [
  "Maiuscole alle cartelle",
  "Title Case for folders"
 ],
 "ren.capfold.h": [
  "Iniziali maiuscole nei nomi delle cartelle (“daft punk - discovery” → “Daft Punk - Discovery”).",
  "Capital initials in folder names (“daft punk - discovery” → “Daft Punk - Discovery”)."
 ],
 "ren.capfile": [
  "Maiuscole ai file",
  "Title Case for files"
 ],
 "ren.capfile.h": [
  "Iniziali maiuscole nei nomi dei file. Rispetta sigle (DJ, EP), numeri romani e il testo tra [quadre].",
  "Capital initials in file names. Keeps acronyms (DJ, EP), roman numerals and text in [brackets]."
 ],
 "tag.modifica": [
  "modifica",
  "changes"
 ],
 "tag.report": [
  "solo report",
  "report only"
 ],
 "cl.what": [
  "Cosa rimuovere",
  "What to remove"
 ],
 "cl.desc": [
  "File di servizio e nascosti che Mac e Windows lasciano nelle cartelle musicali. I file audio non vengono mai toccati.",
  "Service and hidden files that Mac and Windows leave in music folders. Audio files are never touched."
 ],
 "cl.dotunder": [
  "File ._* (AppleDouble)",
  "._* files (AppleDouble)"
 ],
 "cl.dotunder.h": [
  "File-sosia invisibili (._nome) che i Mac creano su chiavette e dischi exFAT. Sui lettori DJ possono comparire come brani illeggibili.",
  "Invisible twin files (._name) that Macs create on USB sticks and exFAT drives. On DJ players they can show up as unreadable tracks."
 ],
 "cl.dsstore": [
  "File di sistema (.DS_Store, Thumbs.db)",
  "System files (.DS_Store, Thumbs.db)"
 ],
 "cl.dsstore.h": [
  "File invisibili di Mac e Windows (.DS_Store, Thumbs.db, desktop.ini) che ricordano la vista delle cartelle.",
  "Invisible Mac and Windows files (.DS_Store, Thumbs.db, desktop.ini) that store the folder view."
 ],
 "cl.nonaudio": [
  "File non-audio",
  "Non-audio files"
 ],
 "cl.nonaudio.h": [
  "Tutto ciò che non è wav, flac, aif, aiff, m4a.",
  "Anything that isn't wav, flac, aif, aiff, m4a."
 ],
 "cl.check": [
  "Controlla prima (solo elenco, non rimuove)",
  "Check first (list only, removes nothing)"
 ],
 "cl.check.h": [
  "Elenca i file non-audio senza toccarli, così decidi cosa tenere.",
  "Lists non-audio files without touching them, so you decide what to keep."
 ],
 "cl.custom": [
  "Estensioni personalizzate",
  "Custom extensions"
 ],
 "cl.custom.h": [
  "Rimuovi anche file con le estensioni indicate qui sotto.",
  "Also remove files with the extensions listed below."
 ],
 "cl.custom.ph": [
  "es. mp3 txt jpg",
  "e.g. mp3 txt jpg"
 ],
 "cl.custom.note": [
  "Separate da spazio. Le estensioni audio (wav aif aiff flac m4a) sono protette e vengono ignorate.",
  "Space-separated. Audio extensions (wav aif aiff flac m4a) are protected and ignored."
 ],
 "cl.mode": [
  "Cosa farne",
  "What to do with them"
 ],
 "cl.mode.quar": [
  "Quarantena",
  "Quarantine"
 ],
 "cl.mode.del": [
  "Cancella",
  "Delete"
 ],
 "cl.mode.del.h": [
  "⚠︎ Elimina i file definitivamente: la cancellazione non si annulla.",
  "⚠︎ Deletes the files for good: it can't be undone."
 ],
 "cl.mode.quar.h": [
  "Sposta i file in una cartella _QUARANTENA_pulizia. Reversibile: li cancelli tu dopo aver controllato.",
  "Moves files into a _QUARANTENA_pulizia folder. Reversible: you delete them yourself after checking."
 ],
 "cl.delete": [
  "Cancella",
  "Delete"
 ],
 "cl.quar": [
  "Metti in quarantena",
  "Move to quarantine"
 ],
 "confirm.overwrite.title": [
  "Sovrascrivere gli originali?",
  "Overwrite the originals?"
 ],
 "confirm.no": [
  "No, annulla",
  "No, cancel"
 ],
 "confirm.yes": [
  "Sì, procedo",
  "Yes, go ahead"
 ],
 "confirm.norm.body": [
  "I file originali verranno modificati direttamente, senza creare una cartella a parte.\n\nConviene avere un backup.\n\nVuoi attivare questa modalità?",
  "Your original files will be changed directly, without creating a separate folder.\n\nIt's best to have a backup.\n\nDo you want to enable this mode?"
 ],
 "confirm.rs.body": [
  "I file verranno ricampionati o convertiti e sostituiti direttamente, senza copia.\n\nConviene avere un backup: non si può annullare.\n\nVuoi attivare questa modalità?",
  "Files will be resampled or converted and replaced directly, without a copy.\n\nIt's best to have a backup: this can't be undone.\n\nDo you want to enable this mode?"
 ],
 "log.label": [
  "LOG",
  "LOG"
 ],
 "log.errors": [
  "errori",
  "errors"
 ],
 "prog.preview": [
  "Anteprima",
  "Preview"
 ],
 "prog.progress": [
  "Avanzamento",
  "Progress"
 ],
 "cnt.raised": [
  "alzati",
  "raised"
 ],
 "cnt.lowered": [
  "abbassati",
  "lowered"
 ],
 "cnt.unchanged": [
  "invariati",
  "unchanged"
 ],
 "cnt.lronly": [
  "solo L/R",
  "L/R only"
 ],
 "cnt.resampled": [
  "elaborati",
  "processed"
 ],
 "cnt.renamed": [
  "rinominati",
  "renamed"
 ],
 "cnt.skipped": [
  "saltati",
  "skipped"
 ],
 "cnt.pairs": [
  "coppie",
  "pairs"
 ],
 "cnt.quarantined": [
  "in quarantena",
  "quarantined"
 ],
 "cnt.deleted": [
  "cancellati",
  "deleted"
 ],
 "cnt.repaired": [
  "riparati",
  "repaired"
 ],
 "rs.sotto": [
  "Porta l'alta risoluzione a 48 o 44,1 kHz e converte tra WAV, AIFF e FLAC.",
  "Brings high-resolution files down to 48 or 44.1 kHz and converts between WAV, AIFF and FLAC."
 ],
 "norm.sotto": [
  "Tutti i brani allo stesso volume percepito, senza toccare la dinamica.",
  "Every track at the same perceived loudness, with the dynamics left untouched."
 ],
 "cl.sotto": [
  "Toglie i file di servizio e quelli non audio, o li mette in quarantena.",
  "Removes system clutter and non-audio files, or moves them to quarantine."
 ],
 "ren.sotto": [
  "Rende coerenti i nomi di file e cartelle.",
  "Makes file and folder names consistent."
 ],
 "tag.sotto": [
  "Sistema i metadati (i tag): tiene quelli utili e corregge le maiuscole.",
  "Tidies the metadata (the tags): keeps the useful ones and fixes capitals."
 ],
 "ctl.sotto": [
  "Una scansione che non modifica niente: scegli cosa controllare.",
  "A scan that changes nothing: choose what to check."
 ],
 "str.pulizia": [
  "Pulizia",
  "Cleanup"
 ],
 "str.rinomina": [
  "Rinomina",
  "Rename"
 ],
 "str.tag": [
  "Tag e metadati",
  "Tags and metadata"
 ],
 "ui.opzioni": [
  "Opzioni",
  "Options"
 ],
 "ui.comefunziona": [
  "Come funziona",
  "How it works"
 ],
 "ui.valori": [
  "Cosa significano i valori",
  "What the values mean"
 ],
 "ui.fatto": [
  "Fatto",
  "Done"
 ],
 "folder.cambia": [
  "Cambia…",
  "Change…"
 ],
 "folder.apri": [
  "Apri",
  "Open"
 ],
 "opz.meta": [
  "Metadati",
  "Metadata"
 ],
 "opz.meta.tutti": [
  "Tieni tutti",
  "Keep all"
 ],
 "opz.meta.std": [
  "Solo standard",
  "Standard only"
 ],
 "opz.meta.bpm": [
  "BPM, tonalità…",
  "BPM, key…"
 ],
 "opz.meta.dj": [
  "Dati DJ",
  "DJ data"
 ],
 "opz.togli": [
  "Togli",
  "Remove"
 ],
 "opz.tieni": [
  "Tieni",
  "Keep"
 ],
 "act.avvia": [
  "Avvia",
  "Start"
 ],
 "opz.lr": [
  "Bilanciamento L/R",
  "L/R balance"
 ],
 "opz.lr.no": [
  "Lascia com'è",
  "Leave as is"
 ],
 "opz.lr.si": [
  "Correggi",
  "Fix"
 ],
 "opz.gia": [
  "Già normalizzati",
  "Already normalized"
 ],
 "opz.salta": [
  "Salta",
  "Skip"
 ],
 "opz.rifai": [
  "Rifai",
  "Redo"
 ],
 "opz.orig": [
  "Originali",
  "Originals"
 ],
 "opz.norm.copia": [
  "Cartella a parte",
  "Separate folder"
 ],
 "opz.rs.copia": [
  "Cartella a parte",
  "Separate folder"
 ],
 "opz.sovrascrivi": [
  "Sovrascrivi",
  "Overwrite"
 ],
 "opz.memoria": [
  "Già controllati",
  "Already checked"
 ],
 "opz.ricontrolla": [
  "Ricontrolla",
  "Check again"
 ],
 "tag.gruppo.tieni": [
  "Metadati da tenere",
  "Metadata to keep"
 ],
 "ren.gruppo.car": [
  "Caratteri e spazi",
  "Characters and spaces"
 ],
 "ren.gruppo.maiusc": [
  "Maiuscole",
  "Capitals"
 ],
 "preset.aiuto": [
  "Un preset salva tutte le impostazioni: sceglilo qui o creane uno nuovo.",
  "A preset saves all the settings: pick one here or create a new one."
 ],
 "flac.liv": [
  "Compressione FLAC",
  "FLAC compression"
 ],
 "flac.5": [
  "5 · più veloce",
  "5 · faster"
 ],
 "flac.8": [
  "8 · file più piccoli",
  "8 · smaller files"
 ],
 "flac.liv.h": [
  "Il suono è identico.",
  "The sound is identical."
 ],
 "ui.opzioni.di": [
  "%@ · opzioni",
  "%@ · options"
 ],
 "ui.processi.h": [
  "Più processi, più veloce. Consigliato %d.",
  "More processes, faster. Recommended: %d."
 ],
 "norm.target.h": [
  "Quanto forte suona ogni brano. Consigliato −16.",
  "How loud each track sounds. Recommended: −16."
 ],
 "norm.ceiling.h": [
  "Nessun brano lo supera. Consigliato −1,0.",
  "No track goes above it. Recommended: −1.0."
 ],
 "guida.audio": [
  "Guida: capire l'audio",
  "Guide: understanding audio"
 ],
 "guida.leggimi": [
  "Leggimi: come si usa",
  "Readme: how to use it"
 ],
 "ctl.jobs.h": [
  "File controllati o convertiti insieme. Consigliato %ld (questo computer ha %ld core). Su un disco esterno a piatti conviene tenerlo basso (2–3).",
  "Files checked or converted at once. Recommended %ld (this computer has %ld cores). On an external spinning drive keep it low (2–3)."
 ],
 "log.lento": [
  "Sto ancora leggendo un file lungo (o il disco è lento): %@",
  "Still reading a long file (or the disk is slow): %@"
 ],
 "warn.fails": [
  "file non elaborati. Gli originali sono intatti.",
  "files not processed. The originals are intact."
 ],
 "app.sub": [
  "Cura la tua libreria lossless",
  "Care for your lossless library"
 ],
 "sez.suono": [
  "Suono",
  "Sound"
 ],
 "sez.suono.sub": [
  "Ricampiona e converti · Normalizza",
  "Resample and convert · Normalize"
 ],
 "sez.ordine": [
  "Ordine",
  "Order"
 ],
 "sez.ordine.sub": [
  "Pulizia · Rinomina · Tag e metadati",
  "Cleanup · Rename · Tags and metadata"
 ],
 "sez.salute": [
  "Salute",
  "Health"
 ],
 "sez.salute.sub": [
  "Controllo · Doppioni e file rotti",
  "Check · Duplicates and broken files"
 ],
 "sez.avvio": [
  "Avvio veloce",
  "Quick run"
 ],
 "sez.avvio.sub": [
  "Fa tutte e tre col tuo preset",
  "Runs all three with your preset"
 ],
 "home.back": [
  "Home",
  "Home"
 ],
 "preset.label": [
  "Preset",
  "Preset"
 ],
 "preset.nuovo": [
  "Nuovo preset",
  "New preset"
 ],
 "preset.crea": [
  "Crea",
  "Create"
 ],
 "preset.salva": [
  "Salva",
  "Save"
 ],
 "preset.salvaNuovo": [
  "Salva come nuovo",
  "Save as new"
 ],
 "preset.elimina": [
  "Elimina",
  "Delete"
 ],
 "preset.nome": [
  "Nome del preset",
  "Preset name"
 ],
 "annulla": [
  "Annulla",
  "Cancel"
 ],
 "sal.doppioni.tit": [
  "Doppioni",
  "Duplicates"
 ],
 "sal.doppioni.desc": [
  "Trova lo stesso brano in più copie, anche con nomi o formati diversi.",
  "Finds the same track in multiple copies, even with different names or formats."
 ],
 "sal.cerca.doppioni": [
  "Cerca doppioni",
  "Find duplicates"
 ],
 "sal.rotti.tit": [
  "File rotti",
  "Broken files"
 ],
 "sal.rotti.desc": [
  "Trova file corrotti o troncati che un giorno non partiranno.",
  "Finds corrupt or truncated files that may fail to play."
 ],
 "sal.rotti.cancella": [
  "Cancella invece di mettere in quarantena",
  "Delete instead of quarantine"
 ],
 "sal.cerca.rotti": [
  "Cerca file rotti",
  "Find broken files"
 ],
 "sal.interrompi": [
  "Interrompi",
  "Stop"
 ],
 "sal.coppie": [
  "Coppie trovate",
  "Pairs found"
 ],
 "sal.coppie.nota": [
  "Confronta le due copie e tieni la migliore. FonoCleaner non cancella da solo.",
  "Compare the two copies and keep the better one. FonoCleaner won't delete on its own."
 ],
 "ctrl.pausa": [
  "Pausa",
  "Pause"
 ],
 "ctrl.riprendi": [
  "Riprendi",
  "Resume"
 ],
 "ctrl.interrompi": [
  "Interrompi",
  "Stop"
 ],
 "avvio.usa": [
  "Userà il preset:",
  "Will use preset:"
 ],
 "avvio.vai": [
  "Vai",
  "Go"
 ],
 "avvio.conferma": [
  "Ti chiede conferma prima di toccare i file.",
  "It asks for confirmation before touching your files."
 ],
 "avv.titolo": [
  "Pronto a partire",
  "Ready to go"
 ],
 "avv.preparo": [
  "Preparo il riepilogo…",
  "Preparing the summary…"
 ],
 "avv.suono": [
  "%ld file audio · converto (%@) e normalizzo tutto a %@ LUFS",
  "%ld audio files · convert (%@) and normalize everything to %@ LUFS"
 ],
 "avv.ordine": [
  "%ld file di servizio da togliere · %ld nomi da sistemare",
  "%ld service files to remove · %ld names to fix"
 ],
 "avv.salute": [
  "%ld file da controllare: %@",
  "%ld files to check: %@"
 ],
 "avv.salute.dop": [
  "doppioni",
  "duplicates"
 ],
 "avv.salute.rot": [
  "file rotti",
  "broken files"
 ],
 "avv.salute.off": [
  "Spenta in questo preset",
  "Off in this preset"
 ],
 "avv.dove": [
  "DOVE LAVORARE",
  "WHERE TO WORK"
 ],
 "avv.copia": [
  "Su una copia (consigliato)",
  "On a copy (recommended)"
 ],
 "avv.copia.desc": [
  "Creo “%@” accanto all'originale e lavoro lì. Gli originali restano intatti.",
  "I create “%@” next to the original and work there. The originals stay untouched."
 ],
 "avv.spazio": [
  "Servono circa %@ · liberi %@",
  "Needs about %@ · %@ free"
 ],
 "spazio.copia.no": [
  "Spazio insufficiente per la copia: servono circa %@, liberi %@. Libera spazio oppure sovrascrivi gli originali.",
  "Not enough space for the copy: needs about %@, %@ free. Free some space or overwrite the originals."
 ],
 "avv.spazio.no": [
  "Spazio insufficiente per la copia.",
  "Not enough space for the copy."
 ],
 "avv.originali": [
  "Sugli originali",
  "On the originals"
 ],
 "avv.originali.desc": [
  "⚠︎ I tuoi file verranno modificati direttamente. Scegli questa strada solo se hai un backup.",
  "⚠︎ Your files will be changed directly. Only choose this if you have a backup."
 ],
 "cv.formato": [
  "Formato",
  "Format"
 ],
 "cv.formato.h": [
  "Cambia il tipo di file senza perdere qualità: WAV, AIFF e FLAC sono tutti lossless. FLAC occupa circa la metà. Uguale = ogni file resta nel suo formato.",
  "Changes the file type without losing quality: WAV, AIFF and FLAC are all lossless. FLAC takes about half the space. Same = every file keeps its format."
 ],
 "cv.uguale": [
  "Uguale",
  "Same"
 ],
 "cv.freq.0": [
  "La frequenza di campionamento resta quella di ogni file.",
  "Each file keeps its own sample rate."
 ],
 "cv.bit": [
  "Profondità",
  "Bit depth"
 ],
 "cv.bit.h": [
  "Quanti bit per campione. 24 bit è alta qualità (studio, DJ); 16 bit è la qualità CD e occupa meno. Si scende soltanto, mai verso l'alto.",
  "Bits per sample. 24-bit is high quality (studio, DJ); 16-bit is CD quality and takes less space. It only goes down, never up."
 ],
 "cv.bit.16": [
  "16 bit = qualità CD, file più leggeri. SoX aggiunge il dither (TPDF), un rumore impercettibile che evita distorsioni.",
  "16-bit = CD quality, smaller files. SoX adds dither (TPDF), an inaudible noise that prevents distortion."
 ],
 "cv.jobs.h": [
  "Consigliato 3 · la conversione è pesante su disco",
  "Recommended 3 · converting is disk-heavy"
 ],
 "cv.niente": [
  "Niente da cambiare: scegli un formato, una frequenza o una profondità.",
  "Nothing to change: pick a format, a sample rate or a bit depth."
 ],
 "cv.nessuna": [
  "nessuna conversione",
  "no conversion"
 ],
 "cv.anteprima": [
  "Anteprima",
  "Preview"
 ],
 "cv.anteprima.ok": [
  "Anteprima completata. File da convertire:",
  "Preview done. Files to convert:"
 ],
 "cv.lossy": [
  "Saltato (lossy, FonoCleaner lavora solo sui lossless):",
  "Skipped (lossy, FonoCleaner only works on lossless):"
 ],
 "cv.fatto": [
  "Completato. File elaborati:",
  "Done. Files processed:"
 ],
 "cv.dove.orig": [
  "originali sostituiti in",
  "originals replaced in"
 ],
 "cv.dove.out": [
  "Output in",
  "Output in"
 ],
 "sez.controllo": [
  "Controllo libreria",
  "Library check"
 ],
 "sez.controllo.sub": [
  "Cosa c'è da sistemare e quanto spazio puoi liberare",
  "What needs fixing and how much space you can free"
 ],
 "ctl.label": [
  "Controllo",
  "Check"
 ],
 "ctl.desc": [
  "Una scansione che non modifica niente. Le scelte si salvano nel preset.",
  "A scan that changes nothing. Your choices are saved in the preset."
 ],
 "ctl.lenti": [
  "Controlli approfonditi (più lenti: ascoltano ogni file)",
  "Deep checks (slower: they read every file)"
 ],
 "ctl.chk.loud": [
  "Volume lontano dal target (%@ LUFS)",
  "Loudness off target (%@ LUFS)"
 ],
 "ctl.chk.loud.h": [
  "Misura il volume percepito di ogni brano e conta quelli a 1 dB o più dal target di Normalizza. Salta i brani già normalizzati.",
  "Measures the perceived loudness of each track and counts those 1 dB or more away from the Normalize target. Tracks already normalized are skipped."
 ],
 "ctl.chk.rotti": [
  "File rotti",
  "Broken files"
 ],
 "ctl.chk.dop": [
  "Doppioni",
  "Duplicates"
 ],
 "ctl.avvia": [
  "Avvia il controllo",
  "Run the check"
 ],
 "ctl.fase.scan": [
  "Leggo la libreria…",
  "Reading the library…"
 ],
 "ctl.fase.nomi": [
  "Controllo i nomi…",
  "Checking names…"
 ],
 "ctl.fase.loud": [
  "Misuro il loudness…",
  "Measuring loudness…"
 ],
 "ctl.fase.rotti": [
  "Cerco file rotti…",
  "Looking for broken files…"
 ],
 "ctl.fase.dop": [
  "Cerco doppioni…",
  "Looking for duplicates…"
 ],
 "ctl.serve.cartella": [
  "Scegli prima una cartella.",
  "Choose a folder first."
 ],
 "ctl.non.pronto": [
  "Ambiente non pronto: serve Python con mutagen.",
  "Environment not ready: Python with mutagen is needed."
 ],
 "ctl.ok": [
  "Tutto in ordine",
  "All good"
 ],
 "ctl.dasistemare": [
  "%ld voci da guardare",
  "%ld items to look at"
 ],
 "ctl.riassunto": [
  "%ld file audio · %@",
  "%ld audio files · %@"
 ],
 "ctl.servizio": [
  "File di servizio (._, .DS_Store, Thumbs.db)",
  "Service files (._, .DS_Store, Thumbs.db)"
 ],
 "ctl.vuote": [
  "Cartelle vuote",
  "Empty folders"
 ],
 "ctl.nomi": [
  "Nomi da sistemare",
  "Names to fix"
 ],
 "ctl.loud": [
  "Brani lontani dal target di %@ LUFS (1 dB o più)",
  "Tracks away from the %@ LUFS target (1 dB or more)"
 ],
 "ctl.rotti": [
  "File rotti",
  "Broken files"
 ],
 "ctl.doppioni": [
  "Coppie di doppioni",
  "Duplicate pairs"
 ],
 "ctl.nonaudio": [
  "File non audio (copertine, testi…)",
  "Non-audio files (artwork, text…)"
 ],
 "ctl.lossy": [
  "File lossy",
  "Lossy files"
 ],
 "ctl.memoria": [
  "Ricorda i file già controllati",
  "Remember files already checked"
 ],
 "ctl.memoria.h": [
  "Salta ricontrolla solo i file nuovi o cambiati: molto più veloce dalla seconda volta. Ricontrolla li analizza tutti.",
  "Skip checks only new or changed files: much faster from the second time. Check again analyzes them all."
 ],
 "ctl.memo": [
  "%ld file già controllati e non cambiati: non ri-analizzati.",
  "%ld files already checked and unchanged: not re-analyzed."
 ],
 "log.memo": [
  "%ld file già controllati e non cambiati: non ri-analizzati",
  "%ld files already checked and unchanged: not re-analyzed"
 ],
 "ctl.nonfatti": [
  "Non controllati:",
  "Not checked:"
 ],
 "ctl.vai.pulizia": [
  "Pulizia",
  "Cleanup"
 ],
 "ctl.vai.rinomina": [
  "Rinomina",
  "Rename"
 ],
 "ctl.vai.norm": [
  "Normalizza",
  "Normalize"
 ],
 "ctl.vai.salute": [
  "Salute",
  "Health"
 ],
 "ctl.vai.converti": [
  "Converti",
  "Convert"
 ],
 "ctl.elimina": [
  "Elimina",
  "Delete"
 ],
 "ctl.vuote.fatto": [
  "Cartelle vuote eliminate:",
  "Empty folders deleted:"
 ],
 "ctl.sistema": [
  "Sistema tutto",
  "Fix everything"
 ],
 "ctl.sistema.sub": [
  "Apre l'Avvio veloce col tuo preset: ti chiede conferma e puoi lavorare su una copia.",
  "Opens Quick run with your preset: it asks for confirmation and can work on a copy."
 ],
 "ctl.spazio": [
  "DOVE VA LO SPAZIO",
  "WHERE THE SPACE GOES"
 ],
 "ctl.risoluzioni": [
  "Risoluzioni",
  "Resolutions"
 ],
 "ctl.liberabili": [
  "Puoi liberare circa %@",
  "You can free about %@"
 ],
 "ctl.hires": [
  "%ld file sopra la frequenza scelta",
  "%ld files above the chosen sample rate"
 ],
 "ctl.flac": [
  "%ld WAV/AIFF convertiti in FLAC",
  "%ld WAV/AIFF converted to FLAC"
 ],
 "ctl.stima": [
  "Stime: il FLAC è misurato comprimendo davvero alcuni brani della tua libreria.",
  "Estimates: FLAC is measured by actually compressing a few tracks from your library."
 ],
 "norm.gia": [
  "Salta i brani già normalizzati",
  "Skip tracks already normalized"
 ],
 "norm.gia.h": [
  "FonoCleaner segna con un tag invisibile i brani che normalizza. Con lo stesso target li salta, così lavora solo sui nuovi. Se cambi target o ceiling, li rifà.",
  "FonoCleaner marks the tracks it normalizes with an invisible tag. With the same target it skips them, so it only works on new ones. If you change target or ceiling, it redoes them."
 ],
 "cnt.gia": [
  "già normalizzati",
  "already normalized"
 ],
 "ctl.danorm": [
  "Brani da normalizzare (target %@ LUFS)",
  "Tracks to normalize (target %@ LUFS)"
 ],
 "ctl.normgia": [
  "Già normalizzati a %@ LUFS (Normalizza li salta)",
  "Already normalized to %@ LUFS (Normalize skips them)"
 ],
 "log.gia": [
  "%ld brani già normalizzati a %@ LUFS: li salto.",
  "%ld tracks already normalized to %@ LUFS: skipping them."
 ],
 "ctl.ignora": [
  "Ignora questa voce",
  "Ignore this item"
 ],
 "ctl.ignorate": [
  "%ld voci ignorate ·",
  "%ld items ignored ·"
 ],
 "ctl.mostra": [
  "Mostra di nuovo",
  "Show again"
 ],
 "bin.label": [
  "QUARANTENE E COPIE",
  "QUARANTINES AND COPIES"
 ],
 "bin.desc": [
  "Cartelle create da FonoCleaner: quarantene (file tolti da Pulizia e file rotti) e copie (Normalizza, Converti, Avvio veloce). Puoi aprirle, rimettere i file al loro posto o eliminarle.",
  "Folders created by FonoCleaner: quarantines (files removed by Cleanup and broken files) and copies (Normalize, Convert, Quick run). You can open them, put the files back or delete them."
 ],
 "bin.tipo.quar": [
  "Quarantena Pulizia",
  "Cleanup quarantine"
 ],
 "bin.tipo.rotti": [
  "Quarantena file rotti",
  "Broken files quarantine"
 ],
 "bin.tipo.copia": [
  "Copia creata da FonoCleaner",
  "Copy made by FonoCleaner"
 ],
 "bin.apri": [
  "Apri",
  "Open"
 ],
 "bin.ripristina": [
  "Ripristina",
  "Restore"
 ],
 "bin.elimina": [
  "Elimina",
  "Delete"
 ],
 "bin.conferma.titolo": [
  "Eliminare definitivamente?",
  "Delete permanently?"
 ],
 "bin.conferma.testo": [
  "“%@” e tutto il suo contenuto verranno eliminati. Non si può annullare.",
  "“%@” and everything inside will be deleted. This can't be undone."
 ],
 "bin.ripristinati": [
  "File rimessi al loro posto:",
  "Files put back:"
 ],
 "bin.eliminati": [
  "File eliminati:",
  "Files deleted:"
 ],
 "cv.flac": [
  "Compressione FLAC",
  "FLAC compression"
 ],
 "cv.flac.h": [
  "Solo per i FLAC, consigliato 5. Il suono è identico.",
  "FLAC files only. Recommended: 5. The sound is identical."
 ],
 "ctl.chk.f24": [
  "Falsi 24 bit",
  "Fake 24-bit"
 ],
 "ctl.chk.f24.h": [
  "File a 24 bit con audio a 16 bit.",
  "24-bit files holding 16-bit audio."
 ],
 "ctl.fase.f24": [
  "Cerco i falsi 24 bit…",
  "Looking for fake 24-bit…"
 ],
 "ctl.f24": [
  "Falsi 24 bit",
  "Fake 24-bit"
 ],
 "ctl.f24.d": [
  "Audio a 16 bit salvato a 24: con Riporta a 16 bit il file pesa meno e l'audio non cambia (arrotondamento sotto −96 dBFS).",
  "16-bit audio saved as 24-bit: Back to 16-bit makes the file smaller and the audio doesn't change (rounding below −96 dBFS)."
 ],
 "ctl.riduci": [
  "Riduci",
  "Collapse"
 ],
 "ctl.a16": [
  "Riporta a 16 bit",
  "Back to 16-bit"
 ],
 "f24.titolo": [
  "Riporta a 16 bit",
  "Back to 16-bit"
 ],
 "f24.fatto": [
  "Riportati a 16 bit: %ld (spazio liberato: %@). Non riusciti: %ld.",
  "Back to 16-bit: %ld (space freed: %@). Failed: %ld."
 ],
 "ctl.chk.mono": [
  "Falsi stereo",
  "Fake stereo"
 ],
 "ctl.fase.mono": [
  "Cerco i falsi stereo…",
  "Looking for fake stereo…"
 ],
 "ctl.mono": [
  "Falsi stereo",
  "Fake stereo"
 ],
 "ctl.mono.h": [
  "Sono file mono salvati come stereo: pesano il doppio. FonoCleaner li segnala soltanto.",
  "They're mono files saved as stereo: they take twice the space. FonoCleaner only reports them."
 ],
 "ctl.vedi": [
  "Vedi",
  "Show"
 ],
 "rip.log.quar": [
  "In quarantena (%@): %@",
  "Quarantined (%@): %@"
 ],
 "ctl.resoconto": [
  "Resoconto",
  "Report"
 ],
 "rip.vai": [
  "Cerca e correggi",
  "Find and fix"
 ],
 "rip.nessuno": [
  "Nessun file rotto: niente da riparare.",
  "No broken files: nothing to repair."
 ],
 "ctl.rapido": [
  "Controllo rapido",
  "Quick check"
 ],
 "ctl.rapido.desc": [
  "Legge solo nomi e intestazioni dei file: pochi secondi anche su librerie grandi.",
  "It only reads file names and headers: a few seconds even on big libraries."
 ],
 "ctl.appro": [
  "Controllo approfondito",
  "Deep check"
 ],
 "ctl.appro.desc": [
  "Ascolta ogni file, quindi è lento: spunta solo quello che ti serve. Il pulsante qui sotto avvia tutte le voci spuntate, anche quelle rapide.",
  "It reads every file, so it's slow: tick only what you need. The button below runs every ticked item, quick ones included."
 ],
 "ctl.g.formati": [
  "Volume e formati",
  "Loudness and formats"
 ],
 "rip.label": [
  "Riparazioni",
  "Repairs"
 ],
 "rip.desc": [
  "Per i WAV di cui Traktor non riesce a leggere i tag.",
  "For WAV files whose tags Traktor can't read."
 ],
 "rip.cerca": [
  "Cerca",
  "Search"
 ],
 "rip.traktor.trovati": [
  "%ld WAV con dati Traktor",
  "%ld WAVs with Traktor data"
 ],
 "rip.traktor.nessuno": [
  "Nessun WAV con dati Traktor.",
  "No WAVs with Traktor data."
 ],
 "rip.conferma.titolo": [
  "Togliere i dati Traktor?",
  "Remove the Traktor data?"
 ],
 "rip.conferma.testo": [
  "Da %ld WAV. Traktor li ricrea alla prossima analisi; cue e griglie restano nella sua collezione. L'audio non si tocca.",
  "From %ld WAVs. Traktor rebuilds it on the next analysis; cues and grids stay in its collection. The audio isn't touched."
 ],
 "rip.rotti": [
  "Correggi file rotti",
  "Fix broken files"
 ],
 "rip.rotti.d": [
  "Cerca i file rotti e li corregge. Se il danno è di pochi secondi riscrive il file saltando i pezzi rovinati (stesso formato, tag e copertina). Se mancano più di 5 secondi lo mette in quarantena. Gli originali restano in _ROTTI_quarantena.",
  "It finds the broken files and fixes them. If the damage is a few seconds, it rewrites the file skipping the damaged parts (same format, tags and artwork). If more than 5 seconds are missing it goes to quarantine. The originals stay in _ROTTI_quarantena."
 ],
 "ctl.ripara": [
  "Ripara",
  "Repair"
 ],
 "rip.log.ok": [
  "Riparato (persi %@ s): %@",
  "Repaired (lost %@ s): %@"
 ],
 "rip.log.no": [
  "Non riparato (%@): %@",
  "Not repaired (%@): %@"
 ],
 "rip.fatto": [
  "Riparati: %ld. In quarantena perché troncati: %ld. Gli originali sono nella cartella _ROTTI_quarantena.",
  "Repaired: %ld. Quarantined because truncated: %ld. The originals are in the _ROTTI_quarantena folder."
 ],
 "ctl.tag.sempre": [
  "sempre",
  "always"
 ],
 "ctl.tag.lento": [
  "lento",
  "slow"
 ],
 "ctl.tag.scelta": [
  "a scelta",
  "optional"
 ],
 "ctl.chk.danorm": [
  "Brani da normalizzare",
  "Tracks to normalize"
 ],
 "ctl.chk.rotti.h": [
  "Corrotti o troncati, riparabili con Correggi.",
  "Corrupt or truncated, fixable with Fix."
 ],
 "ctl.chk.dop.h": [
  "Lo stesso brano in più copie, anche con nomi o formati diversi: confronta il suono, non i nomi.",
  "The same track in several copies, even with different names or formats: it compares the sound, not the names."
 ],
 "ctl.chk.mono.h": [
  "File stereo con i due canali identici: in realtà sono mono e occupano il doppio.",
  "Stereo files with identical channels: they're actually mono and take twice the space."
 ],
 "ctl.chk.danorm.h": [
  "Brani non ancora normalizzati al target di Normalizza (letto dal marcatore, è veloce).",
  "Tracks not yet normalized to the Normalize target (read from the marker, it's quick)."
 ],
 "ctl.g.pulizia": [
  "Pulizia e spazio",
  "Cleanup and space"
 ],
 "ctl.g.nomi": [
  "Nomi e percorsi",
  "Names and paths"
 ],
 "ctl.g.volume": [
  "Volume",
  "Loudness"
 ],
 "ctl.g.file": [
  "File",
  "Files"
 ],
 "ctl.servizio.d": [
  "File nascosti che Mac e Windows lasciano nelle cartelle. Alla musica non servono.",
  "Hidden files that Mac and Windows leave in folders. Your music doesn't need them."
 ],
 "ctl.daw.d": [
  "Lasciati da Ableton, Reaper e simili. Si rigenerano da soli: Togli li mette in quarantena.",
  "Left by Ableton, Reaper and similar. They rebuild themselves: Remove moves them to quarantine."
 ],
 "ctl.vuote.d": [
  "Cartelle senza niente dentro (o solo file di servizio).",
  "Folders with nothing inside (or only service files)."
 ],
 "ctl.nonaudio.d": [
  "Immagini, pdf, testi… Con Pulizia li sposti in quarantena.",
  "Images, pdf, text… Cleanup moves them to quarantine."
 ],
 "ctl.nomi.d": [
  "Nomi che Rinomina sistemerebbe con le impostazioni attuali.",
  "Names that Rename would fix with the current settings."
 ],
 "ctl.tagmanc": [
  "Tag mancanti",
  "Missing tags"
 ],
 "ctl.tagmanc.d": [
  "File senza titolo, artista o album, raggruppati per cartella.",
  "Files without title, artist or album, grouped by folder."
 ],
 "ctl.tagmanc.val": [
  "%ld cartelle · %ld file",
  "%ld folders · %ld files"
 ],
 "ctl.tagmanc.riga": [
  "%ld file, mancano: %@",
  "%ld files, missing: %@"
 ],
 "ctl.campo.title": [
  "titolo",
  "title"
 ],
 "ctl.campo.artist": [
  "artista",
  "artist"
 ],
 "ctl.campo.album": [
  "album",
  "album"
 ],
 "ctl.lunghi": [
  "Percorsi troppo lunghi",
  "Paths too long"
 ],
 "ctl.lunghi.d": [
  "Oltre 240 caratteri: alcuni programmi non li aprono.",
  "Over 240 characters: some programs can't open them."
 ],
 "ctl.altri": [
  "…e altri %ld",
  "…and %ld more"
 ],
 "ctl.danorm.d": [
  "Non ancora normalizzati a questo target.",
  "Not yet normalized to this target."
 ],
 "ctl.normgia.d": [
  "Normalizza li salta: non serve rifarli.",
  "Normalize skips them: no need to redo them."
 ],
 "ctl.loud.d": [
  "Misurati uno per uno: sono a 1 dB o più dal target.",
  "Measured one by one: they're 1 dB or more away from the target."
 ],
 "ctl.rotti.d": [
  "Corrotti o troncati: non si leggono fino in fondo.",
  "Corrupt or truncated: they can't be read to the end."
 ],
 "ctl.traktor": [
  "WAV con dati Traktor nel file",
  "WAVs with Traktor data in the file"
 ],
 "ctl.traktor.d": [
  "Se Traktor dice “ID3-Tags could not be read” e non salva i tag, la causa sono i dati che Traktor stesso scrive nel WAV. Correggi toglie solo quei dati: tag e audio restano. Traktor li rifà alla prossima analisi; cue e griglie restano nella sua collezione.",
  "If Traktor says “ID3-Tags could not be read” and won't save tags, the cause is the data Traktor itself writes in the WAV. Fix removes only that data: tags and audio stay. Traktor rebuilds it on the next analysis; cues and grids stay in its collection."
 ],
 "ctl.correggi": [
  "Correggi",
  "Fix"
 ],
 "ctl.traktor.fatto": [
  "Dati Traktor tolti da %ld WAV (non riusciti: %ld). Reimporta i brani in Traktor.",
  "Traktor data removed from %ld WAVs (failed: %ld). Re-import the tracks in Traktor."
 ],
 "ctl.doppioni.d": [
  "Lo stesso brano in più copie: confronta il suono, non i nomi. Scegli tu cosa tenere.",
  "The same track in several copies: it compares the sound, not the names. You choose what to keep."
 ],
 "ctl.mono.d": [
  "File stereo con i due canali identici: in realtà sono mono e occupano il doppio.",
  "Stereo files with identical channels: they're actually mono and take twice the space."
 ],
 "ctl.lossy.d": [
  "MP3, AAC e simili. Non sono lossless: FonoCleaner non li tocca.",
  "MP3, AAC and similar. Not lossless: FonoCleaner leaves them alone."
 ],
 "ctl.nascondi": [
  "Nascondi",
  "Hide"
 ],
 "ctl.daw": [
  "File di analisi delle DAW (.asd, .reapeaks…)",
  "DAW analysis files (.asd, .reapeaks…)"
 ],
 "ctl.togli": [
  "Togli",
  "Remove"
 ],
 "ctl.daw.fatto": [
  "File delle DAW spostati in quarantena:",
  "DAW files moved to quarantine:"
 ],
 "ctl.quarantena": [
  "Quarantena",
  "Quarantine"
 ],
 "ctl.rotti.spostati": [
  "File rotti messi in quarantena:",
  "Broken files quarantined:"
 ],
 "ctl.rotti.cancellati": [
  "File rotti eliminati:",
  "Broken files deleted:"
 ],
 "status.ready": [
  "Pronto",
  "Ready"
 ],
 "status.busy": [
  "· in elaborazione…",
  "· processing…"
 ],
 "norm.jobs.hint": [
  "Quanti file insieme. Il tuo PC ha %d core: default impostato di conseguenza. Più alti = più veloce ma più carico; su disco esterno tienilo basso (3–4).",
  "How many files at once. Your PC has %d cores: default set accordingly. Higher = faster but heavier; on an external drive keep it low (3–4)."
 ],
 "boot.need_net": [
  "Primo avvio: scarico ffmpeg e sox (serve internet, una volta sola).",
  "First run: downloading ffmpeg and sox (needs internet, only once)."
 ],
 "boot.ready": [
  "Strumenti pronti.",
  "Tools ready."
 ],
 "tools.missing": [
  "Strumenti non pronti: controlla la connessione e riapri l'app.",
  "Tools not ready: check your connection and reopen the app."
 ],
 "home.hint": [
  "Frecce per scegliere · Invio per entrare",
  "Arrows to choose · Enter to open"
 ],
 "log.copy": [
  "Copio la cartella in “%s”…",
  "Copying the folder to “%s”…"
 ],
 "log.copy.ok": [
  "Copia pronta. Gli originali restano intatti.",
  "Copy ready. The originals stay untouched."
 ],
 "log.copy.err": [
  "Errore nella copia: %s",
  "Copy error: %s"
 ],
 "log.avvio.start": [
  "— Avvio veloce: Salute → Pulizia → Suono → Rinomina → Tag —",
  "— Quick run: Health → Cleanup → Sound → Rename → Tags —"
 ],
 "log.avvio.done": [
  "Avvio veloce completato. Cartella: %s",
  "Quick run complete. Folder: %s"
 ],
 "log.avvio.stop": [
  "Avvio veloce interrotto.",
  "Quick run stopped."
 ],
 "log.stopped": [
  "Interrotto.",
  "Stopped."
 ],
 "log.paused": [
  "In pausa.",
  "Paused."
 ],
 "log.resumed": [
  "Ripreso.",
  "Resumed."
 ],
 "log.pairs": [
  "Doppioni trovati: %d coppie.",
  "Duplicates found: %d pairs."
 ],
 "log.broken": [
  "File rotti trovati: %d.",
  "Broken files found: %d."
 ],
 "log.dup": [
  "doppione (%d%%): %s  ↔  %s",
  "duplicate (%d%%): %s  ↔  %s"
 ],
 "log.brokenfile": [
  "rotto: %s",
  "broken: %s"
 ],
 "log.done": [
  "Completato. %d elaborati, %d falliti.",
  "Done. %d processed, %d failed."
 ],
 "log.preview.done": [
  "Anteprima completata.",
  "Preview complete."
 ],
 "log.nosel": [
  "Nessuna operazione selezionata.",
  "No operation selected."
 ],
 "log.notypes": [
  "Nessun tipo selezionato.",
  "No type selected."
 ],
 "folder.none": [
  "Nessuna cartella scelta",
  "No folder chosen yet"
 ],
 "log.start.norm": [
  "— Normalizzazione —",
  "— Normalization —"
 ],
 "log.start.norm.dry": [
  "— Anteprima normalizzazione —",
  "— Normalization preview —"
 ],
 "log.start.rs": [
  "— Ricampiona e converti → %s —",
  "— Resample and convert → %s —"
 ],
 "log.start.rs.dry": [
  "— Anteprima —",
  "— Preview —"
 ],
 "log.start.cl": [
  "— Pulizia —",
  "— Cleanup —"
 ],
 "log.start.cl.dry": [
  "— Anteprima pulizia —",
  "— Cleanup preview —"
 ],
 "log.start.ren": [
  "— Rinomina —",
  "— Rename —"
 ],
 "log.start.ren.dry": [
  "— Anteprima rinomina —",
  "— Rename preview —"
 ],
 "log.start.dop": [
  "— Ricerca doppioni —",
  "— Looking for duplicates —"
 ],
 "log.start.rot": [
  "— Ricerca file rotti —",
  "— Looking for broken files —"
 ],
 "log.out": [
  "Risultato in “%s”.",
  "Output in “%s”."
 ],
 "log.inplace.done": [
  "Originali aggiornati in “%s”.",
  "Originals updated in “%s”."
 ],
 "log.detail": [
  "Dettaglio: %s",
  "Details: %s"
 ],
 "log.protected": [
  "Protette (non toccate): %s",
  "Protected (untouched): %s"
 ],
 "log.ren.preview": [
  "Anteprima completata. %d rinomine previste.",
  "Preview complete. %d renames planned."
 ],
 "about.menu": [
  "Informazioni su FonoCleaner",
  "About FonoCleaner"
 ],
 "about.versione": [
  "Versione %s",
  "Version %s"
 ],
 "about.desc": [
  "Volume, formati, nomi e tag di una libreria lossless.",
  "Loudness, formats, names and tags for a lossless library."
 ],
 "about.guida": [
  "Guida",
  "Guide"
 ],
 "about.privacy.t": [
  "Privacy",
  "Privacy"
 ],
 "about.privacy": [
  "Nessun dato raccolto. Internet serve solo al primo avvio.",
  "No data collected. Internet is needed only on first launch."
 ],
 "about.terzi.t": [
  "Componenti",
  "Components"
 ],
 "about.terzi": [
  "FFmpeg (LGPL/GPL), SoX (GPL), mutagen (GPL).",
  "FFmpeg (LGPL/GPL), SoX (GPL), mutagen (GPL)."
 ],
 "about.licenza.t": [
  "Licenza",
  "License"
 ],
 "about.licenza": [
  "Open source, GPL-3.0. Senza garanzie: tieni un backup degli originali.",
  "Open source, GPL-3.0. No warranty: keep a backup of your originals."
 ],
 "about.kofi.t": [
  "Sostieni FonoCleaner",
  "Support FonoCleaner"
 ],
 "about.kofi": [
  "È gratis e lo resterà. Se ti va, offrimi un caffè su Ko-fi.",
  "It's free and always will be. If you like it, buy me a coffee on Ko-fi."
 ],
 "esci.titolo": [
  "FonoCleaner sta ancora lavorando",
  "FonoCleaner is still working"
 ],
 "esci.testo": [
  "Se esci adesso il lavoro si ferma. I file già finiti restano a posto.",
  "If you quit now the work stops. The files already finished are fine."
 ],
 "esci.no": [
  "Continua",
  "Keep working"
 ],
 "esci.si": [
  "Ferma ed esci",
  "Stop and quit"
 ],
 "log.cl.preview": [
  "Anteprima completata. %d file interessati.",
  "Preview complete. %d files affected."
 ],
 "log.skip": [
  "saltato: %s",
  "skipped: %s"
 ],
 "log.blocked": [
  "estensione audio protetta: .%s",
  "protected audio extension: .%s"
 ],
 "log.puliti": [
  "File temporanei rimasti da un'interruzione: tolti %ld.",
  "Temporary files left by an interruption: %ld removed."
 ],
 "err.pieno.norm": [
  "disco pieno: Normalizza si è fermato dopo %ld file su %ld. Libera spazio e rilancia: i file già fatti vengono saltati. Nessun file è rimasto a metà.",
  "disk full: Normalize stopped after %ld of %ld files. Free some space and run it again: files already done are skipped. No file was left half-written."
 ],
 "err.pieno.16": [
  "disco pieno: servono qualche centinaio di MB liberi per le copie temporanee. Libera spazio e rilancia: i file già fatti non vengono ripetuti.",
  "disk full: a few hundred MB of free space are needed for the temporary copies. Free some space and run it again: files already done are not repeated."
 ],
 "err.incompleto": [
  "elaborati solo %ld file su %ld (%@)",
  "only %ld of %ld files processed (%@)"
 ],
 "log.error": [
  "Errore: %s",
  "Error: %s"
 ],
 "rs.nosox": [
  "Ricampiona e converti non disponibile: sox non è stato scaricato. Controlla la connessione (o l'antivirus) e riapri l'app.",
  "Resample and convert unavailable: sox wasn't downloaded. Check your connection (or antivirus) and reopen the app."
 ],
 "ctl.ignora.breve": [
  "Ignora",
  "Ignore"
 ],
 "folder.pick.win": [
  "Scegli la cartella che contiene i brani (qui i singoli file non si vedono: è normale)",
  "Choose the folder that contains your tracks (single files aren't shown here: that's normal)"
 ]
}


class L:
    def __init__(self, lang="it"):
        self.set(lang)

    def set(self, lang):
        self.lang = lang if lang in LANGS else "it"
        self.idx = LANGS.index(self.lang)

    def __call__(self, key, *args):
        pair = T.get(key)
        s = pair[self.idx] if pair else key
        if args:
            # i testi del Mac usano %ld / %@ (Swift): li rendo compatibili con Python
            s = s.replace("%ld", "%d").replace("%@", "%s")
            try:
                s = s % args
            except (TypeError, ValueError):
                pass
        return s
