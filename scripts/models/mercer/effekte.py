"""Bilder fuer Mercers Effekte: weiss auf Schwarz, die Farbe des Spielers gibt erst das Partikelsystem (PlayerColored).

  py -3.14 effekte.py <Ordner>      JGMStern, JGMRing, JGMFunken, JGMBlitze, JGMKugel, JGMBlende, JGMWarnung, JGMWabe
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

N = 512


def feld():
    y, x = np.mgrid[:N, :N] / (N - 1) * 2 - 1
    return np.hypot(x, y), np.arctan2(y, x)


def saum(r):
    """Zum Rand hin sicher schwarz, sonst sieht man die Ecken des Bildes."""
    return np.clip((1 - r) * 5, 0, 1)


def weich(bild, radius):
    """Weichgezeichnet; PIL kann das nur mit 8 Bit."""
    b = Image.fromarray((np.clip(np.array(bild), 0, 1) * 255).astype(np.uint8))
    return np.array(b.filter(ImageFilter.GaussianBlur(radius))).astype(np.float32) / 255


def stern(z):
    """Muendungsblitz von vorn: heisser Kern, ungleich lange Zacken."""
    r, a = feld()
    aus = np.exp(-(r / 0.16) ** 2) * 1.6 + 0.30 * np.exp(-(r / 0.42) ** 2)
    for i in range(11):
        w = i * np.pi * 2 / 11 + z.uniform(-0.2, 0.2)
        d = np.abs((a - w + np.pi) % (2 * np.pi) - np.pi)
        aus += np.exp(-(d * r / (0.045 * (1 - r).clip(0.05))) ** 2) * np.exp(-r / z.uniform(0.22, 0.55)) * (d < 1.2) * 0.9
    return aus * saum(r)


def ring(z):
    """Druckwelle: duenner heller Rand, innen feine Strahlen."""
    r, a = feld()
    s = sum(np.sin(a * k + z.uniform(0, 7)) * q for k, q in ((5, 0.012), (11, 0.008), (23, 0.005), (47, 0.003)))
    d = r - 0.86 - s
    aus = np.exp(-(d / 0.022) ** 2) + 0.42 * np.exp(-(d / 0.075) ** 2) + (d < 0) * 0.30 * np.exp(d / 0.22)
    streif = sum(np.sin(a * k + z.uniform(0, 7)) for k in (37, 61, 97, 151)) / 4
    return aus * (0.80 + 0.35 * streif) * saum(r * 0.98)


def funken(z):
    """Zerplatzende Granate: viele Strahlen mit hellem Kopf."""
    b = Image.new('F', (N, N))
    m = ImageDraw.Draw(b)
    for _ in range(120):
        w, l = z.uniform(0, 2 * np.pi), z.uniform(0.35, 0.94) * N / 2
        v = l * z.uniform(0.15, 0.6)
        c, s = np.cos(w), np.sin(w)
        for i in range(24):
            p, q = v + (l - v) * i / 24, v + (l - v) * (i + 1) / 24
            m.line([N / 2 + c * p, N / 2 + s * p, N / 2 + c * q, N / 2 + s * q], fill=float(i / 24) ** 1.8, width=3 if i > 19 else 2)
        k = z.uniform(1.5, 3.5)
        m.ellipse([N / 2 + c * l - k, N / 2 + s * l - k, N / 2 + c * l + k, N / 2 + s * l + k], fill=1.0)
    r, _ = feld()
    return np.array(b) + weich(b, 5) * 1.7 + np.exp(-(r / 0.14) ** 2)


def blitze(z):
    """Entladung: verzweigte Blitze aus der Mitte."""
    b = Image.new('F', (N, N))
    m = ImageDraw.Draw(b)

    def ast(x, y, w, l, dick, tief):
        schritte = max(3, int(l / 11))
        for i in range(schritte):
            w += z.normal(0, 0.42)
            nx, ny = x + np.cos(w) * 11, y + np.sin(w) * 11
            if np.hypot(nx - N / 2, ny - N / 2) > N * 0.47:
                return
            m.line([x, y, nx, ny], fill=float(1 - 0.6 * i / schritte), width=max(1, round(dick * (1 - 0.6 * i / schritte))))
            x, y = nx, ny
            if tief and z.random() < 0.20:
                ast(x, y, w + z.choice((-1, 1)) * z.uniform(0.5, 1.1), l * 0.42, dick * 0.55, tief - 1)
    for i in range(8):
        ast(N / 2, N / 2, i * np.pi / 4 + z.uniform(-0.3, 0.3), N * z.uniform(0.34, 0.52), 5, 2)
    r, _ = feld()
    return np.array(b) + weich(b, 4) * 1.4 + weich(b, 14) * 1.2 + 0.9 * np.exp(-(r / 0.12) ** 2)


def kugel(z):
    """Glutball der Explosion: wolkig, aussen dunkler."""
    def rausch(n):
        k = Image.fromarray(z.random((n, n)).astype(np.float32))
        return np.array(k.resize((N, N), Image.BICUBIC))
    w = sum(rausch(n) * q for n, q in ((5, 0.36), (11, 0.28), (23, 0.20), (47, 0.16)))
    r, _ = feld()
    rand = np.clip((0.90 - r - (0.5 - w) * 0.75) * 3.2, 0, 1)
    return rand * (0.30 + 1.25 * np.clip(w * 1.7 - 0.42, 0, 1)) * saum(r) + 0.5 * np.exp(-(r / 0.30) ** 2)


def blende(z):
    """Blendgranate: ausgebrannter Kern, weicher weiter Schein."""
    r, _ = feld()
    return (1.5 * np.exp(-(r / 0.20) ** 2) + 0.42 * np.exp(-r / 0.20) + 0.10 * np.exp(-(r / 0.55) ** 2)) * saum(r) ** 2


def warnung(z):
    """Vorwarnkreis am Boden (Sonne): breiter Ring, Zacken nach innen, unterbrochener zweiter Ring, Fadenkreuz."""
    aussen, a = feld()
    r = aussen * 0.92                                                    # der Ring liegt fast am Rand des Bildes: so weit trifft der Strahl

    def strich(d, breit):
        return np.exp(-(d / breit) ** 2)
    ring_ = strich(r - 0.86, 0.022) + 0.45 * np.exp(-((r - 0.86) / 0.07) ** 2)
    teil = np.abs((a / (2 * np.pi) * 8) % 1 - 0.5)                      # 0,5 = auf einer der acht Achsen
    innen = strich(r - 0.66, 0.016) * np.clip((0.40 - teil) * 40, 0, 1)
    zacke = np.clip((0.028 + (r - 0.60) * 0.16 - (0.5 - teil) * r * 0.78) * 60, 0, 1) * (r > 0.60) * (r < 0.86)
    kreuz = (strich(np.sin(a) * r, 0.011) + strich(np.cos(a) * r, 0.011)) * (r > 0.10) * (r < 0.36)
    flaeche = 0.13 * (r < 0.86) * (0.4 + 0.6 * r)
    return np.maximum.reduce([ring_, innen * 0.9, zacke * 0.85, kreuz * 0.9, flaeche]) * np.clip((1 - aussen) * 25, 0, 1)


def wabe(z):
    """Eine Wabe am Boden (Hagel): heller Rand, zweiter Rand mit Luecken, Ecken betont, kleiner Punkt in der Mitte. Ecken oben und unten."""
    y, x = np.mgrid[:N, :N] / (N - 1) * 2 - 1
    r = np.max([np.abs(x * np.cos(w) + y * np.sin(w)) for w in (0, np.pi / 3, -np.pi / 3)], 0) / (np.sqrt(3) / 2)      # 1 = Rand der Sechsecke mit Eckradius 1
    a = np.arctan2(y, x)
    ecke = np.abs(((a - np.pi / 6) / (np.pi / 3) + 0.5) % 1 - 0.5)                                                     # 0 = genau an einer Ecke
    rand = np.exp(-((r - 0.93) / 0.022) ** 2) + 0.42 * np.exp(-((r - 0.93) / 0.08) ** 2)
    innen = np.exp(-((r - 0.70) / 0.018) ** 2) * np.clip((0.22 - ecke) * 30, 0, 1)
    punkt = np.exp(-((r - 0.16) / 0.022) ** 2)
    flaeche = 0.20 * (r < 0.93) * (0.25 + 0.75 * r ** 2)
    return np.maximum.reduce([rand * (0.75 + 0.25 * (ecke < 0.2)), innen * 0.9, punkt * 0.8, flaeche]) * np.clip((1 - r) * 30, 0, 1)


if __name__ == '__main__':
    for i, (name, f) in enumerate(dict(JGMStern=stern, JGMRing=ring, JGMFunken=funken, JGMBlitze=blitze, JGMKugel=kugel, JGMBlende=blende, JGMWarnung=warnung, JGMWabe=wabe).items()):
        a = np.clip(f(np.random.default_rng(40 + i)), 0, 1)
        Image.fromarray((np.stack([a] * 3, 2) * 255).astype(np.uint8)).save(os.path.join(sys.argv[1], name + '.png'))
