#!/usr/bin/env python3
# copytags.py — FonoCleaner
# Copia TUTTI i tag e le copertine da un file audio a un altro.
# Uso: python3 copytags.py ORIGINALE NUOVO [MARCATORE]
# Con MARCATORE scrive anche il tag FONOCLEANER_NORM (vedi normtag.py).
# Serve dopo la normalizzazione: ffmpeg riscrive l'audio ma su WAV e AIFF
# non riporta i tag ID3 né la copertina. Qui li ricopiamo tali e quali.
# Esce con 0 se tutto ok, 1 se non è riuscito (l'audio resta comunque valido),
# 3 se il disco è pieno (il file nuovo può essere rovinato: va scartato).
import sys

try:
    import mutagen
    from mutagen.flac import FLAC
    from mutagen.id3 import ID3
    from mutagen.mp4 import MP4
except ImportError:
    sys.exit(1)


def copia(src, dst):
    s = mutagen.File(src)
    d = mutagen.File(dst)
    if s is None or d is None:
        return False

    # FLAC: commenti Vorbis + immagini (blocchi PICTURE)
    if isinstance(s, FLAC) and isinstance(d, FLAC):
        if d.tags is None:
            d.add_tags()
        else:
            d.tags.clear()
        if s.tags:
            # copia esatta: stesse chiavi (maiuscole comprese), stesso ordine, valori multipli
            d.tags.extend(list(s.tags))
        d.clear_pictures()
        for p in s.pictures:
            d.add_picture(p)
        d.save()
        return True

    if not s.tags and src.lower().endswith((".wav", ".aif", ".aiff")):
        # (1.1) WAV/AIFF scritto male: mutagen non trova i tag, tagmap sì
        try:
            import tagmap
            s.tags = tagmap._id3_nascosto(src) or s.tags
        except Exception:
            pass
    if not s.tags:
        return True   # niente da copiare

    # WAV / AIFF: tag ID3 (la copertina è il frame APIC)
    if isinstance(s.tags, ID3):
        if d.tags is None:
            d.add_tags()
        d.tags.clear()
        for frame in s.tags.values():
            d.tags.add(frame)
        ver = s.tags.version[1] if s.tags.version[1] in (3, 4) else 4
        d.save(v2_version=ver)
        return True

    # M4A (ALAC): atomi MP4, copertina compresa ("covr")
    if isinstance(s, MP4) and isinstance(d, MP4):
        if d.tags is None:
            d.add_tags()
        d.tags.clear()
        for k, v in s.tags.items():
            d.tags[k] = v
        d.save()
        return True

    # altri formati: copia generica chiave per chiave
    if d.tags is None:
        d.add_tags()
    else:
        d.tags.clear()
    for k in list(s.tags.keys()):
        try:
            d.tags[k] = s.tags[k]
        except Exception:
            pass
    d.save()
    return True


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        sys.exit(1)
    import errno
    import os
    import shutil
    pieno = False
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        import tagmap
    except Exception:
        tagmap = None
    est = os.path.splitext(sys.argv[2])[1].lower()
    try:
        # (1.1) tutti i metadati, non solo i tag: prima i chunk WAV/AIFF
        # (bext, cue, NITR di Traktor…), poi i tag, poi i blocchi FLAC
        if tagmap and est in (".wav", ".aif", ".aiff"):
            try:
                tagmap.copia_chunk(sys.argv[1], sys.argv[2])
            except OSError as e:
                if e.errno == errno.ENOSPC:
                    raise
            except Exception:
                pass
        ok = copia(sys.argv[1], sys.argv[2])
        if tagmap and est == ".flac":
            try:
                tagmap.copia_blocchi_flac(sys.argv[1], sys.argv[2])
            except OSError as e:
                if e.errno == errno.ENOSPC:
                    raise
            except Exception:
                pass
    except OSError as e:
        ok, pieno = False, e.errno == errno.ENOSPC
    except Exception:
        ok = False
    if len(sys.argv) == 4 and not pieno:
        import normtag
        normtag.segna(sys.argv[2], sys.argv[3])
    # normtag.segna non solleva errori: controllo lo spazio rimasto
    try:
        if shutil.disk_usage(os.path.dirname(os.path.abspath(sys.argv[2]))).free < 256 * 1024:
            pieno = True
    except OSError:
        pass
    sys.exit(3 if pieno else (0 if ok else 1))
