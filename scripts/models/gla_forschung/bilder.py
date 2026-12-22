"""python bilder.py <GlaPanzerZH.big> <Ziel.big>: legt die Bilder des Forschungsfensters (JGFHINT.tga, JGFSYMB.tga) in das Paket.

Alles gerechnet: Hintergrund wie eine alte Lederkarte mit Höhenlinien, sieben Zeichen (Punkt, Haken, alle Seiten und die vier Seiten).
"""
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renderer', 'terrainhd'))
from biglist import entries


def tga(a):
    h, w = a.shape[:2]
    return struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 8) + a[::-1, :, [2, 1, 0, 3]].astype(np.uint8).tobytes()


def rauschen(rng, h, w, felder):
    g = rng.random((felder + 2, 2 * felder + 2))
    y, x = np.mgrid[0:h, 0:w]
    y, x = y * felder / h, x * 2 * felder / w
    i, j = y.astype(int), x.astype(int)
    u, v = y - i, x - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (g[i, j] * (1 - v) + g[i, j + 1] * v) * (1 - u) + (g[i + 1, j] * (1 - v) + g[i + 1, j + 1] * v) * u


def hintergrund(h=512, w=1024):
    rng = np.random.default_rng(7)
    berg = sum(rauschen(rng, h, w, n) * s for n, s in ((3, .6), (6, .27), (12, .13)))
    korn = sum(rauschen(rng, h, w, n) * s for n, s in ((20, .4), (60, .3), (170, .3)))
    f = np.array([62, 51, 37]) * (.72 + .55 * korn)[..., None]
    f += np.array([20, 13, 3]) * (berg - .5)[..., None] * 2
    linie = np.abs((berg * 16) % 1 - .5)
    f *= (1 - .20 * np.clip(1 - linie / .055, 0, 1))[..., None]
    y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]
    f *= np.clip(1.12 - .42 * (x * x * .7 + y * y * .6), .35, 1.2)[..., None]
    return np.dstack([np.clip(f, 0, 255), np.full((h, w), 255)])


def zeichen():
    n, s = 128, 4
    N = n * s
    y, x = np.mgrid[0:N, 0:N] / N * 2 - 1
    r, w = np.hypot(x, y), np.arctan2(y, x)

    def strecke(ax, ay, bx, by, dick):
        t = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
        return np.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)) < dick

    def stern(gross, klein, zacken=5):
        a = (w + np.pi / 2) % (2 * np.pi / zacken) - np.pi / zacken
        a = np.pi / zacken - np.abs(a)      # 0 an der Spitze
        p, q = np.array([gross, 0]), klein * np.array([np.cos(np.pi / zacken), np.sin(np.pi / zacken)])
        px, py = r * np.cos(a), r * np.sin(a)
        return (q[0] - p[0]) * (py - p[1]) - (q[1] - p[1]) * (px - p[0]) > 0
    weiss = np.ones(3) * 255
    bild = []
    #  Punkt: Goldmünze mit Stern
    m = r < .86
    f = np.where((r > .70)[..., None], (176, 120, 28), (236, 178, 58)) * np.clip(1.1 - .38 * (x + y), .55, 1.45)[..., None]
    f = np.where(stern(.60, .26)[..., None], np.array([255, 240, 176]) * np.clip(1.05 - .15 * y, 0, 1.2)[..., None], f)
    bild.append((m, f))
    bild.append((strecke(-.62, .05, -.18, .50, .15) | strecke(-.18, .50, .66, -.52, .15), weiss))                       # Haken
    baum = strecke(-.62, 0, .0, 0, .05) | strecke(0, -.52, 0, .52, .05)                                            # Alle: ein kleiner Baum
    for k in (-.52, 0, .52):
        baum |= strecke(0, k, .5, k, .05) | (np.maximum(abs(x - .62), abs(y - k)) < .17)
    bild.append((baum | (np.maximum(abs(x + .66), abs(y)) < .2), weiss))
    zahn = (r < .62 + .16 * (np.cos(8 * w) > .1)) & (r > .28)
    bild.append((zahn, weiss))                                                                              # Grundlagen: Zahnrad
    klinge = strecke(-.55, .6, .55, -.6, .10) | strecke(.55, .6, -.55, -.6, .10)
    klinge |= strecke(-.72, .28, -.28, .72, .07) | strecke(.72, .28, .28, .72, .07)
    bild.append((klinge, weiss))                                                                                # Offensiv: gekreuzte Klingen
    breit = .66 * np.sqrt(np.clip(1 - np.clip((y + .1) / .88, 0, 1) ** 2, 0, 1))
    schild = (abs(x) < breit) & (y > -.7) & (y < .78)
    innen = (abs(x) < breit - .13) & (y > -.57) & (y < .62)
    bild.append((schild & ~(innen & ((x > 0) != (y > 0))), weiss))   # Defensiv: Schild
    muenzen = np.zeros_like(m)
    for k, (mx, my) in enumerate(((-.3, .5), (-.3, .22), (-.3, -.06), (.36, .5), (.36, .22))):
        e = ((x - mx) / .36) ** 2 + ((y - my) / .15) ** 2
        rand = (abs(x - mx) < .36) & (y > my) & (y < my + .13) | (e < 1) | (((x - mx) / .36) ** 2 + ((y - my - .13) / .15) ** 2 < 1)
        muenzen = (muenzen & ~(((x - mx) / .40) ** 2 + ((y - my) / .20) ** 2 < 1)) | rand
    bild.append((muenzen, weiss))                                                                           # Passiv: Münzstapel
    aus = np.zeros((n, 8 * n, 4))
    for i, (m, f) in enumerate(bild):
        a = np.broadcast_to(m.astype(float), (N, N))
        f = np.broadcast_to(f, (N, N, 3))
        d = a.reshape(n, s, n, s).mean((1, 3))
        c = (f * a[..., None]).reshape(n, s, n, s, 3).mean((1, 3)) / np.maximum(d, 1e-3)[..., None]
        aus[:, i * n:(i + 1) * n] = np.dstack([np.where(d[..., None] > 0, c, 255), d * 255])
    return np.clip(aus, 0, 255)


if __name__ == '__main__':
    quelle, ziel = sys.argv[1:]
    P = []
    with open(quelle, 'rb') as f:
        for n, o, s in entries(quelle):
            if 'JGFHINT' not in n.upper() and 'JGFSYMB' not in n.upper():
                f.seek(o)
                P.append((n, f.read(s)))
    P += [('Art\\Textures\\JGFHINT.tga', tga(hintergrund())), ('Art\\Textures\\JGFSYMB.tga', tga(zeichen()))]
    P.sort(key=lambda e: e[0].lower())
    kopf = 16 + sum(9 + len(n) for n, _ in P)
    ort, liste = kopf, b''
    for n, d in P:
        liste += struct.pack('>II', ort, len(d)) + n.encode('latin-1') + b'\0'
        ort += len(d)
    with open(ziel, 'wb') as f:
        f.write(b'BIGF' + struct.pack('<I', ort) + struct.pack('>II', len(P), kopf) + liste)
        for _, d in P:
            f.write(d)
    print(len(P), 'Dateien,', ort, 'Bytes')
