"""Packt Modelle und Texturen von Genesis fuer die Verteilung: py paket.py <Modellordner> <GenesisSYMB.tga> <GenesisZH.big>

Teilt wie bei Mercer in Dateien zu hoechstens 128 MB (GenesisZH.big, GenesisZH2.big ...). Daten, Texte, Toene und Wappen stecken in
JudgementDaten.big, wenn 'genesis' in NEUE_GENERAELE steht: beide Pakete gehoeren immer zusammen.
"""
import glob
import importlib.util
import os
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, '..'))
from w3dpack import pack_all, write_big  # noqa: E402

# gleicher Dateiname wie bei Mercer, deshalb ueber den Pfad laden
_s = importlib.util.spec_from_file_location('mercer_paket', os.path.join(HIER, '..', 'mercer', 'paket.py'))
mercer = importlib.util.module_from_spec(_s)
_s.loader.exec_module(mercer)


def textur(p):
    return f'Art\\Textures\\{os.path.splitext(os.path.basename(p))[0]}.dds', mercer.dds(Image.open(p))


def main(ordner, symbole, ziel):
    modelle = sorted(glob.glob(os.path.join(ordner, 'JGN*.W3D')))
    bilder = sorted(glob.glob(os.path.join(ordner, 'JGN*.png')))
    if not modelle or not bilder:
        sys.exit(f'keine Modelle in {ordner}')
    d = {f'Art\\W3D\\{os.path.basename(p)}': open(p, 'rb').read() for p in modelle}
    with ProcessPoolExecutor(8) as p:
        d.update(p.map(textur, [*bilder, symbole]))
    teile, gross = [[]], 0
    for name, inhalt in pack_all([(k, d[k]) for k in sorted(d, key=str.lower)]):
        if gross + len(inhalt) > mercer.TEIL:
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
