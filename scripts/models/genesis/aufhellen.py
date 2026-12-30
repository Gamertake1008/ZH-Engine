"""Hellt die Texturen der fast zerstörten Gebäude (Stufe _E und _ES) auf: Nach dem Backen sind sie so rußig, dass man im Spiel kaum Einschläge erkennt.

  py -3.14 aufhellen.py <Modellordner>      nach jedem Backen von gebaeude.py aufrufen; fertige Bilder merkt es sich und fasst sie nicht noch einmal an
"""
import glob
import os
import sys

import numpy as np
from PIL import Image
from PIL.PngImagePlugin import PngInfo

for pfad in sorted(glob.glob(os.path.join(sys.argv[1], 'JGNB*_E.png')) + glob.glob(os.path.join(sys.argv[1], 'JGNB*_ES.png'))):
    bild = Image.open(pfad)
    if bild.text.get('Genesis') == 'hell':
        continue
    x = np.asarray(bild.convert('RGBA')).astype(np.float32) / 255
    grau = x[..., :3].mean(-1, keepdims=True)
    hell = grau ** .68 * 1.04                                          # dunkle Stellen gewinnen am meisten, Weiß bleibt Weiß
    x[..., :3] = np.clip(x[..., :3] / np.maximum(grau, 1 / 255) * hell, 0, 1)
    merke = PngInfo()
    merke.add_text('Genesis', 'hell')
    vorher = float(grau.mean() * 255)
    Image.fromarray((x * 255 + .5).astype(np.uint8), 'RGBA').save(pfad, pnginfo=merke)
    print(os.path.basename(pfad), round(vorher), '->', round(float(x[..., :3].mean() * 255)))
