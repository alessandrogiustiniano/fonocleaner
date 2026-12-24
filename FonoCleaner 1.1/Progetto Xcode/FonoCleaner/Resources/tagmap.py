#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tagmap.py - FonoCleaner: copia tag e copertine da un file audio a un altro,
anche tra formati diversi (FLAC <-> WAV/AIFF <-> ALAC).

- Stessa "famiglia" di tag (FLAC->FLAC, WAV/AIFF->WAV/AIFF, M4A->M4A):
  copia integrale, senza perdere nulla.
- Famiglie diverse (Vorbis <-> ID3 <-> MP4): passa per un dizionario comune
  con i campi usati da DJ e audiofili (titolo, artista, album, anno, genere,
  traccia, disco, etichetta, catalogo, BPM, tonalità, ISRC, commento...).
  I campi personalizzati sconosciuti viaggiano come TXXX / freeform / Vorbis.
- Copertine: FLAC PICTURE <-> ID3 APIC <-> MP4 covr.

Uso da riga di comando: tagmap.py ORIGINALE NUOVO  (exit 0 = ok)
"""
import sys

import mutagen
from mutagen.flac import FLAC, Picture
from mutagen.id3 import (ID3, Frames, TXXX, COMM, APIC, TRCK, TPOS, TBPM,
                         TIT2, TPE1, TALB, TPE2, TDRC, TCON, TCOM, TPUB,
                         TKEY, TSRC, TIT1, TCOP, TPE3, USLT)
from mutagen.mp4 import MP4, MP4Cover, MP4FreeForm

# campo comune -> (Vorbis, frame ID3, atomo MP4)
CAMPI = [
    ("title",       "TITLE",         TIT2, "\xa9nam"),
    ("artist",      "ARTIST",        TPE1, "\xa9ART"),
    ("album",       "ALBUM",         TALB, "\xa9alb"),
    ("albumartist", "ALBUMARTIST",   TPE2, "aART"),
    ("date",        "DATE",          TDRC, "\xa9day"),
    ("genre",       "GENRE",         TCON, "\xa9gen"),
    ("composer",    "COMPOSER",      TCOM, "\xa9wrt"),
    ("grouping",    "GROUPING",      TIT1, "\xa9grp"),
    ("copyright",   "COPYRIGHT",     TCOP, "cprt"),
    ("conductor",   "CONDUCTOR",     TPE3, None),
    ("label",       "LABEL",         TPUB, None),
    ("key",         "INITIALKEY",    TKEY, None),
    ("isrc",        "ISRC",          TSRC, None),
]
# alias Vorbis letti in ingresso
ALIAS_VORBIS = {
    "YEAR": "date", "ORGANIZATION": "label", "PUBLISHER": "label",
    "KEY": "key", "ALBUM ARTIST": "albumartist", "DESCRIPTION": "comment",
}
# chiavi MP4 freeform (iTunes) per i campi senza atomo standard
FREEFORM = {"label": "LABEL", "key": "initialkey", "isrc": "ISRC",
            "catalognumber": "CATALOGNUMBER", "conductor": "CONDUCTOR"}
FF = "----:com.apple.iTunes:"

TECNICI_VORBIS = {"ENCODER", "VENDOR", "REPLAYGAIN_TRACK_GAIN", "REPLAYGAIN_TRACK_PEAK",
                  "REPLAYGAIN_ALBUM_GAIN", "REPLAYGAIN_ALBUM_PEAK", "ENCODED_BY"}


def famiglia(m):
    if isinstance(m, FLAC):
        return "vorbis"
    if isinstance(m, MP4):
        return "mp4"
    if m is not None and (isinstance(m.tags, ID3) or type(m).__name__ in ("WAVE", "AIFF")):
        return "id3"
    return None


def _num(s):
    """'3/12' -> (3, 12); '3' -> (3, 0)"""
    try:
        a, _, b = str(s).partition("/")
        return int(a or 0), int(b or 0)
    except ValueError:
        return 0, 0


# ── lettura in un dizionario comune ──────────────────────────────────────────
def leggi(m):
    """Ritorna (campi: dict[str, list[str]], extra: dict[str, list[str]], immagini: list[(mime, tipo, desc, dati)])"""
    campi, extra, img = {}, {}, []
    fam = famiglia(m)
    t = m.tags
    if fam == "vorbis":
        noti = {v: c for c, v, _, _ in CAMPI}
        for k in (t.keys() if t else []):
            K = k.upper()
            vals = [str(x) for x in t[k]]
            if K in noti:
                campi[noti[K]] = vals
            elif K in ALIAS_VORBIS:
                campi.setdefault(ALIAS_VORBIS[K], vals)
            elif K == "TRACKNUMBER":
                campi["track"] = vals
            elif K in ("TRACKTOTAL", "TOTALTRACKS"):
                campi["tracktotal"] = vals
            elif K == "DISCNUMBER":
                campi["disc"] = vals
            elif K in ("DISCTOTAL", "TOTALDISCS"):
                campi["disctotal"] = vals
            elif K == "BPM":
                campi["bpm"] = vals
            elif K == "COMMENT":
                campi["comment"] = vals
            elif K == "LYRICS" or K == "UNSYNCEDLYRICS":
                campi["lyrics"] = vals
            elif K == "CATALOGNUMBER":
                campi["catalognumber"] = vals
            elif K not in TECNICI_VORBIS:
                extra[K] = vals
        for p in m.pictures:
            img.append((p.mime, p.type, p.desc, p.data))
    elif fam == "id3" and t is not None:
        for c, _, cls, _ in CAMPI:
            fr = t.get(cls.__name__)
            if fr is not None and fr.text:
                campi[c] = [str(x) for x in fr.text]
        if "TRCK" in t:
            n, tot = _num(t["TRCK"].text[0])
            if n: campi["track"] = [str(n)]
            if tot: campi["tracktotal"] = [str(tot)]
        if "TPOS" in t:
            n, tot = _num(t["TPOS"].text[0])
            if n: campi["disc"] = [str(n)]
            if tot: campi["disctotal"] = [str(tot)]
        if "TBPM" in t and t["TBPM"].text:
            campi["bpm"] = [str(t["TBPM"].text[0])]
        comm = [f for f in t.getall("COMM") if f.text]
        if comm:
            campi["comment"] = [str(comm[0].text[0])]
        usl = t.getall("USLT")
        if usl:
            campi["lyrics"] = [usl[0].text]
        for f in t.getall("TXXX"):
            K = f.desc.upper()
            if K in ("CATALOGNUMBER", "CATALOG NUMBER"):
                campi["catalognumber"] = [str(x) for x in f.text]
            elif K and K not in TECNICI_VORBIS:
                extra[K] = [str(x) for x in f.text]
        for f in t.getall("APIC"):
            img.append((f.mime, int(f.type), f.desc, f.data))
    elif fam == "mp4" and t is not None:
        for c, _, _, atom in CAMPI:
            if atom and atom in t:
                campi[c] = [str(x) for x in t[atom]]
        if "trkn" in t and t["trkn"]:
            n, tot = t["trkn"][0]
            if n: campi["track"] = [str(n)]
            if tot: campi["tracktotal"] = [str(tot)]
        if "disk" in t and t["disk"]:
            n, tot = t["disk"][0]
            if n: campi["disc"] = [str(n)]
            if tot: campi["disctotal"] = [str(tot)]
        if "tmpo" in t and t["tmpo"]:
            campi["bpm"] = [str(t["tmpo"][0])]
        if "\xa9cmt" in t:
            campi["comment"] = [str(t["\xa9cmt"][0])]
        if "\xa9lyr" in t:
            campi["lyrics"] = [str(t["\xa9lyr"][0])]
        inv = {v.upper(): k for k, v in FREEFORM.items()}
        for k in t.keys():
            if not k.startswith(FF):
                continue
            nome = k[len(FF):]
            vals = []
            for v in t[k]:
                try:
                    vals.append(bytes(v).decode("utf-8", "replace"))
                except Exception:
                    pass
            if nome.upper() in inv:
                campi[inv[nome.upper()]] = vals
            elif nome.upper() not in TECNICI_VORBIS and not nome.startswith("iTun"):
                extra[nome.upper()] = vals
        for c in t.get("covr", []):
            mime = "image/png" if c.imageformat == MP4Cover.FORMAT_PNG else "image/jpeg"
            img.append((mime, 3, "", bytes(c)))
    return campi, extra, img


# ── scrittura dal dizionario comune ──────────────────────────────────────────
def scrivi(m, campi, extra, img):
    fam = famiglia(m)
    if m.tags is None:
        m.add_tags()
    t = m.tags
    if fam == "vorbis":
        t.clear()
        mappa = {c: v for c, v, _, _ in CAMPI}
        for c, vals in campi.items():
            if c in mappa:
                t[mappa[c]] = vals
        speciali = {"track": "TRACKNUMBER", "tracktotal": "TRACKTOTAL", "disc": "DISCNUMBER",
                    "disctotal": "DISCTOTAL", "bpm": "BPM", "comment": "COMMENT",
                    "lyrics": "LYRICS", "catalognumber": "CATALOGNUMBER"}
        for c, k in speciali.items():
            if c in campi:
                t[k] = campi[c]
        for k, vals in extra.items():
            t[k] = vals
        m.clear_pictures()
        for mime, tipo, desc, dati in img:
            p = Picture()
            p.mime, p.type, p.desc, p.data = mime, tipo, desc or "", dati
            m.add_picture(p)
        m.save()
    elif fam == "id3":
        t.clear()
        for c, _, cls, _ in CAMPI:
            if c in campi:
                t.add(cls(encoding=3, text=campi[c]))
        if "track" in campi:
            v = campi["track"][0] + ("/" + campi["tracktotal"][0] if "tracktotal" in campi else "")
            t.add(TRCK(encoding=3, text=v))
        if "disc" in campi:
            v = campi["disc"][0] + ("/" + campi["disctotal"][0] if "disctotal" in campi else "")
            t.add(TPOS(encoding=3, text=v))
        if "bpm" in campi:
            t.add(TBPM(encoding=3, text=campi["bpm"][:1]))
        if "comment" in campi:
            t.add(COMM(encoding=3, lang="eng", desc="", text=campi["comment"][:1]))
        if "lyrics" in campi:
            t.add(USLT(encoding=3, lang="eng", desc="", text=campi["lyrics"][0]))
        if "catalognumber" in campi:
            t.add(TXXX(encoding=3, desc="CATALOGNUMBER", text=campi["catalognumber"]))
        for k, vals in extra.items():
            t.add(TXXX(encoding=3, desc=k, text=vals))
        for i, (mime, tipo, desc, dati) in enumerate(img):
            # descrizioni uguali si sovrascrivono in ID3: le rendo uniche
            d = desc or ("Cover" if i == 0 else "Cover %d" % (i + 1))
            t.add(APIC(encoding=3, mime=mime, type=tipo, desc=d, data=dati))
        m.save(v2_version=3)   # ID3v2.3: il più compatibile con Rekordbox/Serato
    elif fam == "mp4":
        t.clear()
        for c, _, _, atom in CAMPI:
            if atom and c in campi:
                t[atom] = campi[c]
        if "track" in campi:
            t["trkn"] = [(_num(campi["track"][0])[0], int(_num(campi.get("tracktotal", ["0"])[0])[0]))]
        if "disc" in campi:
            t["disk"] = [(_num(campi["disc"][0])[0], int(_num(campi.get("disctotal", ["0"])[0])[0]))]
        if "bpm" in campi:
            try:
                t["tmpo"] = [int(round(float(campi["bpm"][0])))]
            except ValueError:
                pass
        if "comment" in campi:
            t["\xa9cmt"] = campi["comment"][:1]
        if "lyrics" in campi:
            t["\xa9lyr"] = campi["lyrics"][:1]
        for c, nome in FREEFORM.items():
            if c in campi:
                t[FF + nome] = [MP4FreeForm(v.encode("utf-8")) for v in campi[c]]
        for k, vals in extra.items():
            t[FF + k] = [MP4FreeForm(v.encode("utf-8")) for v in vals]
        cover = []
        for mime, tipo, desc, dati in img:
            fmt = MP4Cover.FORMAT_PNG if "png" in (mime or "") else MP4Cover.FORMAT_JPEG
            cover.append(MP4Cover(dati, imageformat=fmt))
        if cover:
            t["covr"] = cover
        m.save()


def copia_identica(s, d):
    """Stessa famiglia di tag: copia integrale."""
    fam = famiglia(s)
    if fam == "vorbis":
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
    elif fam == "id3":
        if d.tags is None:
            d.add_tags()
        d.tags.clear()
        for frame in s.tags.values():
            d.tags.add(frame)
        ver = s.tags.version[1] if s.tags.version[1] in (3, 4) else 3
        d.save(v2_version=ver)
    elif fam == "mp4":
        if d.tags is None:
            d.add_tags()
        d.tags.clear()
        for k, v in s.tags.items():
            d.tags[k] = v
        d.save()


def copia(src, dst):
    """Copia tag e copertine da src a dst. True se riuscito (o niente da copiare)."""
    s = mutagen.File(src)
    d = mutagen.File(dst)
    if s is None or d is None:
        return False
    fs, fd = famiglia(s), famiglia(d)
    if fs is None or fd is None:
        return False
    if fs == "vorbis":
        vuoto = not (s.tags and len(s.tags.keys())) and not s.pictures
    else:
        vuoto = not s.tags or not len(s.tags.keys())
    if vuoto and fs == "id3":
        nascosti = _id3_nascosto(src)
        if nascosti:
            s.tags, vuoto = nascosti, False
    if vuoto:
        return True
    if fs == fd:
        copia_identica(s, d)
    else:
        scrivi(d, *leggi(s))
    return True


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(1)
    try:
        sys.exit(0 if copia(sys.argv[1], sys.argv[2]) else 1)
    except Exception:
        sys.exit(1)


import os as _os
import struct

# ── metadati oltre i tag (1.1) ──────────────────────────────────────────────
# ffmpeg riscrive solo audio e tag principali. Per i file normalizzati o
# riportati a 16 bit (stesso numero di campioni) conserviamo anche il resto:
#  - WAV/AIFF: tutti i chunk non audio (LIST/INFO, bext, cue, smpl, NITR di
#    Traktor, NAME/AUTH/ANNO/MARK di AIFF…) nella stessa posizione dell'originale;
#  - FLAC: i blocchi APPLICATION e CUESHEET.
# I tag ID3 e Vorbis e le copertine li copia copia(). Ordine: copia_chunk,
# poi copia (che riscrive il chunk ID3), poi copia_blocchi_flac.
_ESSENZIALI = {b"fmt ", b"data", b"fact", b"COMM", b"SSND", b"FVER"}
_SALTA = {b"id3 ", b"ID3 ", b"JUNK", b"junk", b"PAD ", b"FLLR"}


def _chunk(percorso):
    """[(id, offset dati, lunghezza)], formato ('<' RIFF, '>' AIFF), intestazione."""
    with open(percorso, "rb") as fh:
        testa = fh.read(12)
        if testa[:4] == b"RIFF" and testa[8:12] == b"WAVE":
            le = "<"
        elif testa[:4] == b"FORM" and testa[8:12] in (b"AIFF", b"AIFC"):
            le = ">"
        else:
            return None, None, None
        fine = _os.path.getsize(percorso)
        out, pos = [], 12
        while pos + 8 <= fine:
            fh.seek(pos)
            h = fh.read(8)
            n = struct.unpack(le + "I", h[4:8])[0]
            # ultimo blocco più lungo del file: tengo quello che c'è davvero
            n = min(n, fine - pos - 8)
            out.append((h[:4], pos + 8, n))
            pos += 8 + n
            if n & 1:
                # dopo un blocco di lunghezza dispari ci vuole un byte vuoto. Alcuni programmi
                # lo dimenticano: se il blocco dopo comincia subito, riparto da lì
                fh.seek(pos)
                dopo = fh.read(5)
                if not (_nome_chunk(dopo[:4]) and not _nome_chunk(dopo[1:5])):
                    pos += 1
        return out, le, testa


def _nome_chunk(b):
    """Vero se b può essere il nome di un blocco: 4 caratteri stampabili, il primo non vuoto."""
    return len(b) == 4 and b[0] > 32 and all(32 <= x < 127 for x in b)


def _id3_nascosto(percorso):
    """I tag ID3 di un WAV/AIFF scritto male, che mutagen non trova. None se non ce ne sono."""
    import io
    cs, _le, _t = _chunk(percorso)
    for cid, off, n in cs or []:
        if cid.lower() == b"id3 " and n > 10:
            with open(percorso, "rb") as fh:
                fh.seek(off)
                try:
                    return ID3(io.BytesIO(fh.read(n)))
                except Exception:
                    return None
    return None


def _scala(x, r, massimo=0xFFFFFFFF):
    return max(0, min(massimo, int(round(x * r))))


def _rescala(cid, b, r, nuova_freq):
    """Chunk che contano in campioni, con la frequenza cambiata di un fattore r:
    sposto ogni posizione nello stesso punto del brano (arrotondata al campione).
    Gli altri chunk passano tali e quali."""
    b = bytearray(b)
    if cid == b"cue " and len(b) >= 4:                     # WAV: punti cue
        n = struct.unpack_from("<I", b, 0)[0]
        for i in range(min(n, (len(b) - 4) // 24)):
            o = 4 + 24 * i
            pos, = struct.unpack_from("<I", b, o + 4)
            off, = struct.unpack_from("<I", b, o + 20)
            struct.pack_into("<I", b, o + 4, _scala(pos, r))
            struct.pack_into("<I", b, o + 20, _scala(off, r))
    elif cid == b"smpl" and len(b) >= 36:                  # WAV: loop del campionatore
        struct.pack_into("<I", b, 8, int(round(1e9 / nuova_freq)))   # periodo in ns
        n = struct.unpack_from("<I", b, 28)[0]
        for i in range(min(n, (len(b) - 36) // 24)):
            o = 36 + 24 * i
            ini, fin = struct.unpack_from("<II", b, o + 8)
            struct.pack_into("<II", b, o + 8, _scala(ini, r), _scala(fin, r))
    elif cid == b"bext" and len(b) >= 346:                 # WAV broadcast: TimeReference
        lo, hi = struct.unpack_from("<II", b, 338)
        v = _scala((hi << 32) | lo, r, 0xFFFFFFFFFFFFFFFF)
        struct.pack_into("<II", b, 338, v & 0xFFFFFFFF, v >> 32)
    elif cid == b"LIST" and b[:4] == b"adtl":              # WAV: etichette (ltxt ha una durata)
        o = 4
        while o + 8 <= len(b):
            sid = bytes(b[o:o + 4])
            n, = struct.unpack_from("<I", b, o + 4)
            if sid == b"ltxt" and n >= 8:
                dur, = struct.unpack_from("<I", b, o + 12)
                struct.pack_into("<I", b, o + 12, _scala(dur, r))
            o += 8 + n + (n & 1)
    elif cid == b"MARK" and len(b) >= 2:                   # AIFF: marker
        n, = struct.unpack_from(">H", b, 0)
        o = 2
        for _ in range(n):
            if o + 7 > len(b):
                break
            pos, = struct.unpack_from(">I", b, o + 2)
            struct.pack_into(">I", b, o + 2, _scala(pos, r))
            lung = b[o + 6]
            o += 6 + 1 + lung + ((1 + lung) & 1)           # pstring di lunghezza pari
    return bytes(b)


_DIPENDONO_DALLA_FREQ = {b"cue ", b"smpl", b"bext", b"LIST", b"MARK"}


def copia_chunk(src, dst, rapporto=None, nuova_freq=0):
    """Ricostruisce dst con i chunk di src nell'ordine di src: quelli audio
    (fmt, data, COMM, SSND…) presi da dst, tutti gli altri da src.
    rapporto = nuova frequenza / vecchia (Converti con ricampionamento): le
    posizioni in campioni dei marker vengono ricalcolate."""
    cs, le, _testa_src = _chunk(src)
    cd, le_d, testa = _chunk(dst)                # intestazione del nuovo (AIFF/AIFC)
    scala = rapporto is not None and abs(rapporto - 1.0) > 1e-9
    if not cs or not cd or le != le_d:
        return False
    nuovi = {cid: (off, n) for cid, off, n in cd if cid in _ESSENZIALI}
    piano = []                                   # (file, offset, lunghezza, id)
    for cid, off, n in cs:
        if cid in _SALTA:
            continue
        if cid in _ESSENZIALI:
            if cid in nuovi:
                off_d, n_d = nuovi.pop(cid)
                piano.append((dst, off_d, n_d, cid))
        else:
            if scala and cid in _DIPENDONO_DALLA_FREQ and n < (1 << 20):
                with open(src, "rb") as inp:
                    inp.seek(off)
                    piano.append((_rescala(cid, inp.read(n), rapporto, nuova_freq), 0, n, cid))
            else:
                piano.append((src, off, n, cid))
    for cid, (off, n) in nuovi.items():          # essenziali che src non aveva
        piano.append((dst, off, n, cid))
    tmp = dst + ".chunk"
    try:
        with open(tmp, "wb") as out:
            out.write(testa[:4] + b"\0\0\0\0" + testa[8:12])
            for f, off, n, cid in piano:
                out.write(cid + struct.pack(le + "I", n))
                if isinstance(f, bytes):             # chunk ricalcolato in memoria
                    out.write(f)
                    if n & 1:
                        out.write(b"\0")
                    continue
                with open(f, "rb") as inp:
                    inp.seek(off)
                    resto = n
                    while resto:
                        b = inp.read(min(resto, 1 << 20))
                        if not b:
                            raise OSError("file corto")
                        out.write(b)
                        resto -= len(b)
                if n & 1:
                    out.write(b"\0")
            tot = out.tell()
            out.seek(4)
            out.write(struct.pack(le + "I", tot - 8))
        _os.replace(tmp, dst)
        return True
    finally:
        if _os.path.exists(tmp):
            _os.remove(tmp)


def copia_flac_esatta(src, dst):
    """(1.1) FLAC → FLAC: tag (stessi nomi, ordine e valori), copertine e blocchi
    APPLICATION/CUESHEET in un solo salvataggio. Se dst ha già spazio libero
    (padding), mutagen riscrive solo l'intestazione e non tutto il file."""
    from mutagen.flac import FLAC
    s, d = FLAC(src), FLAC(dst)
    if d.tags is None:
        d.add_tags()
    else:
        d.tags.clear()
    if s.tags:
        d.tags.extend(list(s.tags))
    d.clear_pictures()
    for p in s.pictures:
        d.add_picture(p)
    extra = [b for b in s.metadata_blocks if b.code in (2, 5)]
    d.metadata_blocks = [b for b in d.metadata_blocks if b.code not in (2, 5)]
    i = next((k for k, b in enumerate(d.metadata_blocks) if b.code == 1), len(d.metadata_blocks))
    d.metadata_blocks[i:i] = extra
    d.save()


def copia_blocchi_flac(src, dst):
    """Blocchi FLAC APPLICATION (2) e CUESHEET (5) da src a dst."""
    from mutagen.flac import FLAC
    s, d = FLAC(src), FLAC(dst)
    extra = [b for b in s.metadata_blocks if b.code in (2, 5)]
    if not extra:
        return
    d.metadata_blocks = [b for b in d.metadata_blocks if b.code not in (2, 5)]
    # prima del padding, se c'è
    i = next((k for k, b in enumerate(d.metadata_blocks) if b.code == 1), len(d.metadata_blocks))
    d.metadata_blocks[i:i] = extra
    d.save()
