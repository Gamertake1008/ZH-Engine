"""Foto-Schliff fuer die Knopfbilder: Gluehen, Kurve wie Film, weniger Farbe im Bild als im Leuchten, Korn, Nachschaerfen; dann klein fuer das Spiel.

  py knopf_fertig.py <roh.png> <gross.png> [klein.png 256x204]
"""
import sys

import numpy as np
from PIL import Image, ImageFilter


def weich(a, r):
    """Gauss-Weichzeichner fuer Kommazahlen (Pillow kann nur 8 Bit): drei Kaestchen-Mittel je Richtung."""
    a = a.astype(np.float64)
    breit = (4 * r * r + 1) ** 0.5                 # drei Kaestchen dieser Breite ergeben die Streuung r
    n = int(breit // 2)
    rest = (breit - 2 * n - 1) / 2                 # Anteil der beiden Randpunkte, damit auch kleine Radien stimmen
    for achse in (0, 1):
        a = np.moveaxis(a, achse, 0)
        for _ in range(3):
            b = np.pad(a, ((n + 1, n + 1), (0, 0), (0, 0)), 'edge')
            c = np.concatenate((np.zeros((1,) + b.shape[1:]), np.cumsum(b, 0)))
            m = len(a)
            innen = c[2 * n + 2:2 * n + 2 + m] - c[1:1 + m]
            a = (innen + rest * (b[:m] + b[2 * n + 2:2 * n + 2 + m])) / (2 * n + 1 + 2 * rest)
        a = np.moveaxis(a, 0, achse)
    return a.astype(np.float32)


def main(roh, gross, klein=None):
    i = Image.open(roh).convert('RGB')
    a = np.asarray(i).astype(np.float32) / 255
    w = i.width / 1920
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lila = np.clip((b - g - 0.34) / 0.25, 0, 1) * np.clip((b - 0.72) / 0.2, 0, 1)
    weiss = np.clip((np.minimum(r, b) - 0.86) / 0.1, 0, 1) * np.clip((b - g - 0.015) / 0.05, 0, 1)
    # Umgebung: erst Farbe zuruecknehmen und Kontrast wie auf einem Foto, das Leuchten kommt danach darueber
    grau = (a * (0.30, 0.59, 0.11)).sum(2, keepdims=True)
    leucht = np.clip(lila + weiss, 0, 1)[..., None]
    f = grau + (a - grau) * (0.84 + 0.18 * leucht)
    f = np.clip((f - 0.035) / 0.93, 0, 1)
    f = f + 0.62 * (f * f * (3 - 2 * f) - f)
    ort = weich(f, 34 * w)                                   # Tiefen im Kleinen herausholen
    f = np.clip(f + 0.22 * (f - ort), 0, 1)
    f *= np.array((1.015, 1.0, 0.965), np.float32)           # Sonne leicht warm
    q = f * leucht
    for radius, kraft in ((5, 0.55), (18, 0.50), (70, 0.55)):
        f = 1 - (1 - f) * (1 - np.clip(weich(q, radius * w) * kraft * np.array((0.50, 0.24, 1.0), np.float32), 0, 1))
    y, x = np.mgrid[-1:1:i.height * 1j, -1:1:i.width * 1j]
    f *= (1.02 - 0.17 * (x * x + y * y) ** 1.3)[..., None]
    f = f + 0.55 * (f - weich(f, 1.6 * w))
    korn = np.random.default_rng(1).normal(0, 1, (i.height, i.width, 1)).astype(np.float32)
    korn = weich(np.repeat(korn, 3, 2), 0.9 * w) * 0.020
    f = np.clip(f + korn * (1.1 - np.abs(f - 0.45)), 0, 1)
    o = Image.fromarray((f * 255 + 0.5).astype(np.uint8))
    o.save(gross)
    if klein:
        o.resize((256, 204), Image.LANCZOS).filter(ImageFilter.UnsharpMask(0.8, 90, 1)).save(klein)


if __name__ == '__main__':
    main(*sys.argv[1:])
