"""Packt die gebauten Modelle und Stimmen: py paket.py <Ordner mit W3D und PNG> <MercerZH.big> [Ordner von stimmen.py]

Texturen werden DDS (DXT1) mit allen Verkleinerungen; das Spiel sucht zu jeder .tga im Modell zuerst die .dds.
Modelle werden verdichtet (../w3dpack.py), ein Achtel der Groesse: nur eine exe ab dem 24.12.2026 kann sie laden.
"""
import glob
import io
import os
import struct
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from w3dpack import pack_all, write_big  # noqa: E402

TEIL = 128_000_000
DDS_KOPF = struct.Struct('<4s7I44x')


def dds(bild):
    bild = bild.convert('RGB')
    b, h = bild.size
    stufen = []
    while True:
        # DXT1 arbeitet in Bloecken von 4x4: kleinere Stufen auffuellen
        q = bild if min(bild.size) >= 4 else bild.resize((max(4, bild.width), max(4, bild.height)))
        f = io.BytesIO()
        q.save(f, 'DDS', pixel_format='DXT1')
        stufen.append(f.getvalue()[128:])
        if bild.size == (1, 1):
            break
        bild = bild.resize((max(1, bild.width // 2), max(1, bild.height // 2)), Image.BOX)
    kopf = DDS_KOPF.pack(b'DDS ', 124, 0xA1007, h, b, len(stufen[0]), 0, len(stufen))
    kopf += struct.pack('<2I4s5I', 32, 4, b'DXT1', 0, 0, 0, 0, 0) + struct.pack('<5I', 0x401008, 0, 0, 0, 0)
    assert len(kopf) == 128
    return kopf + b''.join(stufen)


def leuchtbild(bild):
    """Adern und Muendungsblitze sind lila gebacken (so passen sie auf die Knopfbilder). Im Spiel gibt der Werkstoff
    HOUSEGLOW die Farbe des Spielers dazu, das Bild ist dort nur noch hell und dunkel."""
    r, g, b = bild.convert('RGB').split()
    grau = Image.blend(b, g, 0.55)
    oben = grau.getextrema()[1]
    grau = grau.point([min(255, round(i * 255 / max(oben, 1))) for i in range(256)])
    return Image.merge('RGB', (grau, grau, grau))


def textur(bild):
    n, p = bild
    b = Image.open(p)
    return f'Art\\Textures\\{n}.dds', dds(leuchtbild(b) if n.endswith('p') or n in ('JGMPlasma', 'JGMBlitz') else b)


def main(ordner, ziel, stimmen=None):
    d = {}
    bilder = []
    for p in glob.glob(os.path.join(stimmen, 'jgm?_*.wav')) if stimmen else ():
        d[f'Data\\Audio\\Sounds\\{os.path.basename(p)}'] = open(p, 'rb').read()
    for p in sorted(glob.glob(os.path.join(ordner, 'JG[MX]*'))):
        n, e = os.path.splitext(os.path.basename(p))
        if e.upper() == '.W3D':
            d[f'Art\\W3D\\{n}.W3D'] = open(p, 'rb').read()
        elif e == '.png':
            bilder.append((n, p))
    with ProcessPoolExecutor(8) as p:
        d.update(p.map(textur, bilder))
    dateien = pack_all([(k, d[k]) for k in sorted(d, key=str.lower)])
    teile, gross = [[]], 0                                   # hoechstens 130 MB je Paket (Launcher, siehe Roadmap Build 68): <ziel>.big, <ziel>2.big ...
    for name, inhalt in dateien:
        if gross + len(inhalt) > TEIL:
            teile.append([])
            gross = 0
        teile[-1].append((name, inhalt))
        gross += len(inhalt)
    for i, teil in enumerate(teile):
        z = ziel if not i else f'{os.path.splitext(ziel)[0]}{i + 1}.big'
        write_big(z, teil)
        print(f'{z}: {len(teil)} Dateien, {os.path.getsize(z) / 1e6:.1f} MB')


if __name__ == '__main__':
    main(*sys.argv[1:])
