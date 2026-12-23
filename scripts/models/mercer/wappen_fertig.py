"""Schein um das leuchtende Lila und die Fassung fuers Spiel:
  python wappen_fertig.py <roh.png> <spiel.png> [breite im Spiel]
"""
import sys

import numpy as np
from PIL import Image, ImageFilter

b = Image.open(sys.argv[1]).convert('RGB')
breite = int(sys.argv[3]) if len(sys.argv) > 3 else 256
f = np.asarray(b).astype(np.float32) / 255
f = 0.6 * f + 0.4 * f * f * (3 - 2 * f)
lila = np.clip((f[..., 2] - f[..., 1] - 0.35) * 2.2, 0, 1)
quelle = Image.fromarray((np.clip(f * lila[..., None], 0, 1) * 255).astype(np.uint8))
aus = f
for radius, kraft in ((b.width / 250, 0.55), (b.width / 45, 0.50)):
    s = np.asarray(quelle.filter(ImageFilter.GaussianBlur(radius))).astype(np.float32) / 255 * kraft
    aus = 1 - (1 - aus) * (1 - s * np.array([0.80, 0.45, 1.0], np.float32))
g = Image.fromarray((np.clip(aus, 0, 1) * 255 + 0.5).astype(np.uint8))
g.resize((breite, breite), Image.LANCZOS).filter(ImageFilter.UnsharpMask(0.8, 60, 0)).save(sys.argv[2])
