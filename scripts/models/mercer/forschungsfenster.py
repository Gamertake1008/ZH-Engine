"""Forschungsfenster Mercers: Hintergrund (die gerenderte Basis, in lila Nacht getaucht) und sieben Zeichen.

  py -3.14 forschungsfenster.py <hintergrund-roh.png> <Zielordner>     -> JMFHINT.png (2048x1024), JMFSYMB.png (1024x128)
Die Zeichen von links: Punkt, Haken, Alle, Grundlagen, Railgun, Aegis, Netzwerk. Weisse Zeichen faerbt das Spiel ein.
"""
import math
import os
import sys

import numpy as np
from PIL import Image

from knopf_fertig import weich


def hintergrund(roh):
    a = np.asarray(Image.open(roh).convert('RGB').resize((2048, 1024), Image.LANCZOS)).astype(np.float32) / 255
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    leucht = np.clip((b - g - 0.22) / 0.3, 0, 1)[..., None] * np.clip((b - 0.45) / 0.3, 0, 1)[..., None]
    y, x = np.mgrid[0:1:1024j, 0:1:2048j]
    grau = (a * (0.30, 0.59, 0.11)).sum(2)
    himmel = np.clip((b - r) / 0.12, 0, 1) * np.clip((0.62 - y) / 0.1, 0, 1)        # Tageshimmel wird Nacht
    hell = grau * (1 - 0.72 * himmel)
    nacht = np.stack([hell * 0.40 + 0.030, hell * 0.31 + 0.018, hell * 0.62 + 0.062], 2)
    horizont = np.exp(-((y - 0.40) / 0.16) ** 2)[..., None] * np.array((0.10, 0.030, 0.20))
    nacht = nacht * 0.86 + horizont * 0.9
    glut = a * leucht * np.array((0.62, 0.42, 0.90))
    f = nacht * (1 - leucht) + glut
    f = f + weich((a * leucht).astype(np.float32), 18) * np.array((0.30, 0.12, 0.60)) + weich((a * leucht).astype(np.float32), 68) * np.array((0.30, 0.10, 0.60))
    f *= (0.94 - 0.30 * ((x - 0.5) ** 2 * 2 + (y - 0.5) ** 2 * 2))[..., None]
    return np.clip(f * 0.74, 0, 1)


def zeichen(n=128, s=4):
    m = n * s
    y, x = np.mgrid[:m, :m] / m * 2 - 1
    r = np.hypot(x, y)

    def strich(ax, ay, bx, by, d):
        t = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
        return np.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)) < d

    def sechseck(cx, cy, g):
        q1, q2 = abs(x - cx), abs(y - cy)
        return (q1 < g * 0.866) & (q1 * 0.5 + q2 * 0.866 < g * 0.866)
    weiss = np.ones(3) * 255.0
    alle = []
    # Forschungspunkt: Prozessor mit gluehendem Kern
    q = np.maximum(abs(x), abs(y))
    beine = ((abs(abs(x) - 0.76) < 0.13) & (np.minimum(np.minimum(abs(y + 0.36), abs(y)), abs(y - 0.36)) < 0.075)) | ((abs(abs(y) - 0.76) < 0.13) & (np.minimum(np.minimum(abs(x + 0.36), abs(x)), abs(x - 0.36)) < 0.075))
    farbe = np.where((q < 0.64)[..., None], np.array((74., 58., 112.)), np.array((214., 196., 236.))) * np.clip(1.1 - 0.30 * (x + y), 0.6, 1.45)[..., None]
    farbe = np.where(((q > 0.54) & (q < 0.64))[..., None], np.array((150., 122., 214.)) * np.clip(1.1 - 0.3 * (x + y), 0.6, 1.3)[..., None], farbe)
    kern = np.clip(1.35 - q * 2.6, 0, 1)[..., None]
    farbe = np.where((q < 0.36)[..., None], np.array((150., 70., 255.)) * (1 - kern) + np.array((255., 240., 255.)) * kern, farbe)
    alle.append(((q < 0.64) | beine, farbe))
    alle.append((strich(-0.62, 0.04, -0.18, 0.50, 0.115) | strich(-0.18, 0.50, 0.70, -0.52, 0.115), weiss))
    alle.append((sechseck(0, 0, 0.30) | np.logical_or.reduce([sechseck(0.62 * math.cos(math.radians(60 * i)), 0.62 * math.sin(math.radians(60 * i)), 0.27) for i in range(6)]), weiss))
    # Grundlagen: Zentrale mit Kuppel, Hallen und Antenne
    kuppel = (r < 0.56) & (y < 0.0) & ~((np.hypot(x, y) > 0.40) & (np.hypot(x, y) < 0.45))
    alle.append((kuppel | ((abs(x) < 0.80) & (y > 0.10) & (y < 0.56) & ~((abs(abs(x) - 0.48) < 0.12) & (y > 0.24)) & ~((abs(x) < 0.13) & (y > 0.24))) | ((abs(x) < 0.045) & (y > -0.90) & (y < -0.5)) | ((abs(x) < 0.90) & (abs(y - 0.70) < 0.07)), weiss))
    # Railgun: zwei Schienen, dazwischen das Geschoss
    d, e = (x - y) / 2 ** 0.5, (x + y) / 2 ** 0.5
    schiene = (abs(abs(e) - 0.34) < 0.10) & (d > -0.86) & (d < 0.52)
    spule = (abs(e) < 0.52) & ((abs(d + 0.62) < 0.07) | (abs(d + 0.30) < 0.07) | (abs(d - 0.02) < 0.07)) & (abs(e) > 0.24)
    pfeil = ((abs(e) < 0.105) & (d > -0.86) & (d < 0.50)) | ((d >= 0.50) & (d < 0.98) & (abs(e) < (0.98 - d) * 0.48))
    alle.append((schiene | spule | pfeil, weiss))
    # Aegis: Schild aus Waben
    rand = np.where(y < 0.05, 0.72, 0.72 * np.sqrt(np.clip(1 - (np.clip(y - 0.05, 0, None) / 0.87) ** 1.7, 0, 1)))
    schild = (abs(x) < rand) & (y > -0.78 + 0.16 * (abs(x) / 0.72) ** 2)
    g = 0.27
    a_, b_ = x / (g * 1.5), y / (g * 1.732)
    spalte = np.round(a_)
    zeile = np.round(b_ - (spalte % 2) * 0.5) + (spalte % 2) * 0.5
    dx, dy = abs(x - spalte * g * 1.5), abs(y - zeile * g * 1.732)
    fuge = np.maximum(dy, dx * 0.866 + dy * 0.5) > g * 0.866 - 0.030
    innen = (abs(x) < rand - 0.13) & (y > -0.63 + 0.16 * (abs(x) / 0.72) ** 2) & (y < 0.74)
    alle.append((schild & ~(innen & fuge), weiss))
    # Netzwerk: Knoten und Leitungen
    ks = [(0, 0, 0.23), (-0.66, -0.50, 0.16), (0.60, -0.62, 0.16), (0.74, 0.34, 0.16), (-0.18, 0.74, 0.16), (-0.78, 0.30, 0.13)]
    netz = np.zeros_like(r, bool)
    for cx, cy, g in ks:
        netz |= np.hypot(x - cx, y - cy) < g
    for i, j in ((0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (1, 5), (2, 3), (4, 5)):
        netz |= strich(*ks[i][:2], *ks[j][:2], 0.045)
    alle.append((netz & ~(r < 0.09), weiss))
    aus = np.zeros((n, 8 * n, 4))
    for i, (maske, f) in enumerate(alle):
        a = maske.astype(float)
        f = np.broadcast_to(f, (m, m, 3))
        d = a.reshape(n, s, n, s).mean((1, 3))
        c = (f * a[..., None]).reshape(n, s, n, s, 3).mean((1, 3)) / np.maximum(d, 1e-3)[..., None]
        aus[:, i * n:(i + 1) * n] = np.dstack([np.where(d[..., None] > 0, c, 255), d * 255])
    return np.clip(aus, 0, 255).astype(np.uint8)


if __name__ == '__main__':
    ziel = sys.argv[2]
    os.makedirs(ziel, exist_ok=True)
    Image.fromarray((hintergrund(sys.argv[1]) * 255 + 0.5).astype(np.uint8)).save(os.path.join(ziel, 'JMFHINT.png'))
    Image.fromarray(zeichen(), 'RGBA').save(os.path.join(ziel, 'JMFSYMB.png'))
