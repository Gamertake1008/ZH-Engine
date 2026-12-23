"""Letzter Schliff fuer die Knopfbilder: Gluehen um alles Leuchtende, Kontrast, Rand dunkler; dann klein fuer das Spiel.

  py knopf_fertig.py <roh.png> <gross.png> [klein.png 256x204]
"""
import sys

import numpy as np
from PIL import Image, ImageFilter


def main(roh, gross, klein=None):
    i = Image.open(roh).convert('RGB')
    a = np.asarray(i).astype(float) / 255
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lila = np.clip((b - g - 0.30) / 0.30, 0, 1) * np.clip((b - 0.62) / 0.25, 0, 1)
    weiss = np.clip((np.minimum(r, b) - 0.93) / 0.05, 0, 1) * np.clip((b - g + 0.02) / 0.06, 0, 1)
    glut = np.clip((r - b - 0.55) / 0.25, 0, 1) * np.clip((r - 0.90) / 0.08, 0, 1)
    quelle = a * np.clip(lila * 0.75 + weiss + glut, 0, 1)[..., None] + weiss[..., None] * np.array((-0.45, -0.70, 0.0))
    q = Image.fromarray((np.clip(quelle, 0, 1) * 255).astype(np.uint8))
    aus = a.copy()
    for teil, kraft in ((0.004, 0.45), (0.014, 0.50), (0.045, 0.45)):
        h = np.asarray(q.filter(ImageFilter.GaussianBlur(i.width * teil))).astype(float) / 255 * kraft
        aus = 1 - (1 - aus) * (1 - np.clip(h, 0, 1))
    aus = np.clip(aus, 0, 1)
    aus = np.clip(aus + 0.55 * (aus * aus * (3 - 2 * aus) - aus), 0, 1)       # Kontrast
    grau = aus.mean(2, keepdims=True)
    aus = np.clip(grau + (aus - grau) * 1.14, 0, 1)
    y, x = np.mgrid[-1:1:i.height * 1j, -1:1:i.width * 1j]
    aus *= (1.03 - 0.20 * (x * x + y * y) ** 1.2)[..., None]
    o = Image.fromarray((np.clip(aus, 0, 1) * 255).astype(np.uint8))
    o.save(gross)
    if klein:
        o.resize((256, 204), Image.LANCZOS).filter(ImageFilter.UnsharpMask(0.8, 70, 2)).save(klein)


if __name__ == '__main__':
    main(*sys.argv[1:])
