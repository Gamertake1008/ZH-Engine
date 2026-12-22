"""Schein um das leuchtende Lila und die Fassung fuers Spiel (ohne Mip-Stufen gezeichnet, darum nicht groesser):
  python schild_icon_fertig.py <roh.png> <gross.png> <spiel.png> <breite im Spiel>
"""
import sys

import numpy as np
from PIL import Image, ImageFilter

roh, gross, spiel, breite = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
b = Image.open(roh).convert('RGB')
f = np.asarray(b).astype(np.float32) / 255
# Kraeftig und kontrastreich wie die Original-Knoepfe: S-Kurve auf die Helligkeit, etwas satter
hell = (f * np.array([0.30, 0.59, 0.11], np.float32)).sum(2, keepdims=True)
x = np.clip((hell - 0.10) / 0.84, 0, 1)
neu = 0.45 * x + 0.55 * x * x * (3 - 2 * x)
f = np.clip(neu + (f - hell) * 1.28, 0, 1)
lila = np.clip((f[..., 2] - f[..., 1] - 0.30) * 2.4, 0, 1) * np.clip((f[..., 2] - 0.55) * 2.5, 0, 1)
quelle = Image.fromarray((np.clip(f * lila[..., None], 0, 1) * 255).astype(np.uint8))
aus = f
for radius, kraft in ((b.width / 300, 0.35), (b.width / 60, 0.22)):
    s = np.asarray(quelle.filter(ImageFilter.GaussianBlur(radius))).astype(np.float32) / 255 * kraft
    aus = 1 - (1 - aus) * (1 - s * np.array([0.62, 0.35, 1.0], np.float32))
g = Image.fromarray((np.clip(aus, 0, 1) * 255 + 0.5).astype(np.uint8))
g.save(gross)
g.resize((breite, breite * 4 // 5), Image.LANCZOS).filter(ImageFilter.UnsharpMask(0.8, 70, 0)).save(spiel)
