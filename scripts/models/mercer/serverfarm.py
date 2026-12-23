"""Serverfarm von General Mercer: macht aus uebrigem Strom Geld. Hinten der Kuehlblock mit drei Lueftern, davor drei Reihen Serverschraenke,
vorn Umspanner und Wandler; Lichtpakete laufen durch die Kabelkanaele zu den Schraenken.

  blender -b --factory-startup -P serverfarm.py -- <Ordner> <Zustand 0|1|2> <Schnee 0|1> [groesse] [proben] [schaubild.png]

Modelle JGMSRV, JGMSRVD, JGMSRVE, mit Schnee ein S dahinter. Grundflaeche 54 x 54, sichtbar sind im Spiel vor allem die Seiten +x und -y.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import teile  # noqa: E402
from baukasten import Matrix, Vector, bolzen, drehteil, knochen, kugel, lage, quader, reifen, schlauch, walze  # noqa: E402
from teile import an, kiste, lampe, leuchte, luefter, prisma  # noqa: E402

REIHEN = ((0.0, 9.5), (10.6, 12.0), (21.2, 14.5))    # (y, Hoehe) der Schrankreihen, nach hinten hoeher
X0, X1 = -5.0, 24.5                                  # Anfang und Ende der Reihen
KANAL = (0.0, 7.5, 15.0, 22.5)                       # x der Kabelkanaele
WANDLER = Vector((-16.5, -16.5, 0))
BILDER = 121


def basis():
    quader((0, 0, 0.45), (54, 54, 0.9), 'beton', 0.3)
    k.platten(-25.4, 25.4, -25.4, 25.4, 1.05, 8, 8, lambda i, j: 'graphit' if (i * 3 + j * 5) % 6 else 'stahl+gitter', 0.5, 0.3, schicht='klein')
    for v in (1, -1):
        for i in range(7):
            t = -22.8 + i * 7.6
            quader((v * 26.2, t, 1.2), (1.4, 7.0, 1.5), 'gelb+warn' if i % 3 == 1 else 'hell', 0.2)
            quader((t, v * 26.2, 1.2), (7.0, 1.4, 1.5), 'gelb+warn' if i % 3 == 2 else 'hell', 0.2)
    for x, y in ((25.6, -25.6), (25.6, 25.6), (-25.6, -25.6), (-25.6, 25.6), (0, -25.6)):
        lampe(x, y, 0.8, 4.4)


def schrankreihe(nr, y, h):
    """Schraenke Ruecken an Ruecken, beide Seiten voller Lichter; oben Kuehlrippen und Rohr."""
    n = 6
    d = (X1 - X0) / n
    quader(((X0 + X1) / 2, y, 1.7), (X1 - X0 + 0.8, 5.6, 1.4), 'graphit', 0.2)
    for i in range(n):
        x = X0 + (i + 0.5) * d
        kaputt = not an() and (i * 2 + nr) % 5 == 0
        W = lage((x, y, 2.2), 0, 0)
        if kaputt:
            W = W @ Matrix.Rotation(math.radians(14 if i % 2 else -17), 4, 'X') @ Matrix.Rotation(math.radians(7), 4, 'Z')
        H = (h - 2.2) * (0.62 if kaputt else 1.0)
        quader((0, 0, H / 2), (d - 0.45, 4.8, H), 'weiss' if (i + nr) % 3 else 'hell', 0.28, wo=W)
        for v in (1, -1):
            quader((0, v * 2.3, H * 0.52), (d - 1.3, 0.5, H - 1.5), 'schwarz', 0.08, wo=W)
            zeilen = max(3, int((H - 1.6) / 1.15))
            for z in range(zeilen):
                zz = 1.25 + z * (H - 2.0) / zeilen
                quader((0, v * 2.6, zz), (d - 1.7, 0.26, 0.62), 'stahl' if (z + i) % 4 else 'team', 0, wo=W, schicht='klein')
                if an():                                   # Lichter in wechselndem Muster, sieht nach Betrieb aus
                    m = (z * 7 + i * 5 + nr * 3) % 5
                    b = (d - 2.3) * (0.30, 0.55, 0.18, 0.75, 0.42)[m]
                    quader((-(d - 2.3) / 2 + b / 2, v * 2.78, zz), (b, 0.16, 0.30), 'licht', 0, wo=W, schicht='licht')
        if not kaputt:
            for s in (-1.2, 0, 1.2):                       # Kuehlrippen
                quader((s, 0, H + 0.35), (0.5, 3.6, 0.9), 'graphit', 0.08, wo=W, schicht='klein')
            quader((d / 2, 0, H * 0.5), (0.5, 5.3, H + 0.3), 'graphit', 0.12, wo=W, schicht='klein')
    # Stirnseite nach +x: Panzerplatte mit Lichtband
    quader((X1 + 0.6, y, h * 0.5 + 0.9), (1.4, 5.8, h - 0.4), 'weiss', 0.35)
    quader((X1 + 1.35, y, h * 0.36 + 0.9), (0.4, 3.8, h * 0.42), 'team', 0.1)
    leuchte((X1 + 1.4, y, h * 0.80), (0.3, 3.8, 0.7))
    for v in (1, -1):
        leuchte((X1 + 1.4, y + v * 2.35, h * 0.40 + 0.6), (0.3, 0.4, h * 0.5))
    quader((X0 - 0.4, y, h * 0.5 + 0.9), (1.2, 5.8, h - 0.4), 'graphit', 0.3)
    # Kuehlrohr oben entlang zum Kuehlblock
    schlauch([(X1 - 1.0, y, h + 1.0), (X1 - 3.0, y, h + 1.5), (X0 + 4, y, h + 1.5), (X0 - 1.0, y, h + 1.2), (X0 - 4.0, y, min(h, 11.0)), (X0 - 6, y, min(h, 11.0) - 1.0)], 0.62, 'kupfer' if nr != 1 else 'stahl', seiten=8, unterteilt=5)
    for x in (X0 + 5, (X0 + X1) / 2, X1 - 5):
        quader((x, y, h + 1.4), (0.8, 1.8, 1.8), 'graphit', 0.12, schicht='klein')


def kuehlblock():
    """Technikblock an der Rueckseite: Panzerwand, Lichtband, Lueftungsgitter, drei Luefter auf dem Dach."""
    x0, x1, y0, y1, h = -25.0, -9.5, -5.5, 25.0, 12.5
    m, L = (x0 + x1) / 2, y1 - y0
    P = [(-(x1 - x0) / 2, 0.9), ((x1 - x0) / 2, 0.9), ((x1 - x0) / 2, h - 2.6), ((x1 - x0) / 2 - 2.4, h), (-(x1 - x0) / 2 + 1.2, h), (-(x1 - x0) / 2, h - 1.4)]
    W = lage((m, (y0 + y1) / 2, 0), 90)
    # In W zeigt +x nach +y, also liegt der Querschnitt gespiegelt
    prisma([(-a, z) for a, z in P][::-1], -L / 2, L / 2, 'hell', 0.35, wo=W)
    n = 4
    d = L / n
    for i in range(n):
        y = y0 + (i + 0.5) * d
        quader((x1 + 0.2, y, 5.2), (1.0, d - 1.4, 6.6), 'weiss' if i % 2 else 'hell', 0.25)
        quader((x1 + 0.8, y, 4.4), (0.5, d - 3.2, 3.6), 'team' if i % 2 else 'stahl+gitter', 0.1)
        leuchte((x1 + 0.8, y, 7.6), (0.3, d - 3.0, 0.8))
        quader((x1 + 0.4, y0 + i * d, 5.4), (1.6, 1.0, 8.4), 'graphit', 0.2)
    # Stirnseite nach -y mit Tuer und Fenstern
    quader((m, y0 - 0.3, 5.6), (12.4, 1.0, 8.6), 'weiss', 0.3)
    quader((m + 2.6, y0 - 0.9, 3.4), (3.6, 0.5, 5.0), 'graphit', 0.12)
    leuchte((m + 2.6, y0 - 1.2, 5.4), (2.6, 0.2, 0.5))
    quader((m - 3.2, y0 - 0.9, 4.2), (4.6, 0.5, 4.0), 'team', 0.12)
    leuchte((m, y0 - 0.9, 8.6), (10.6, 0.3, 0.9))
    for i in range(3):
        y = y0 + 5.4 + i * 9.8
        quader((m - 0.4, y, h + 0.2), (9.4, 8.6, 0.8), 'graphit', 0.2)
        luefter(lage((m - 0.4, y, h + 0.5)), f'FAN{i + 1:02d}', 3.9)
    for y in (y0 + 10.3, y0 + 20.1):
        quader((m - 4.4, y, h + 1.2), (3.0, 1.1, 2.4), 'stahl', 0.15, schicht='klein')
    walze((x0 + 1.6, y1 - 1.6, h), (x0 + 1.6, y1 - 1.6, h + 13), 0.36, 'stahl', 0.12, 8, schicht='klein')
    for z in (4, 7, 10):
        quader((x0 + 1.6, y1 - 1.6, h + z), (0.3, 3.4 - z * 0.2, 0.3), 'stahl', 0, schicht='klein')
    if an():
        kugel((x0 + 1.6, y1 - 1.6, h + 13.2), 0.5, 'licht', 10, 6, schicht='licht')


def wandler():
    """Saeule, die den Strom in Rechenzeit verwandelt: Spulen, gluehender Kern, zwei gegenlaeufige Ringe."""
    c = WANDLER
    M = lage((c.x, c.y, 0), 22.5)
    drehteil([(8.6, 0.9), (8.6, 1.8), (7.6, 2.6), (0, 2.6)], 'weiss', wo=M, seiten=8, fase=0.25)
    for i in range(8):
        quader((7.6, 0, 2.2), (1.4, 1.6, 2.0), 'team' if i % 2 else 'graphit', 0.15, wo=M @ lage(dreh=i * 45))
    drehteil([(5.6, 2.4), (5.6, 4.2), (4.6, 5.4), (0, 5.4)], 'graphit', wo=M, seiten=24, fase=0.12)
    if an():
        reifen(5.7, 0.24, 'licht', wo=lage((c.x, c.y, 3.9)), seiten=32, rund=5, schicht='licht')
        drehteil([(2.1, 5.2), (1.7, 8), (1.7, 14), (2.1, 16.8)], 'plasma', wo=M, seiten=20, zu=False)
    else:
        drehteil([(1.6, 5.2), (1.4, 11.0), (0, 11.2)], 'schwarz', wo=M, seiten=14)
    for i in range(4):
        W = M @ lage(dreh=i * 90 + 22.5)
        walze(W @ Vector((3.6, 0, 5.0)), W @ Vector((3.6, 0, 17.2 if an() or i % 2 else 12.0)), 0.55, 'hell', seiten=8)
    if an():
        for z in (6.6, 15.4):
            reifen(3.2, 0.5, 'kupfer', wo=lage((c.x, c.y, z)), seiten=24, rund=6, schicht='klein')
        drehteil([(4.8, 16.6), (4.8, 18.0), (3.6, 19.4), (1.4, 20.0), (0, 20.0)], 'weiss', wo=M, seiten=24, fase=0.12)
        drehteil([(4.9, 17.0), (4.9, 17.6)], 'team', wo=M, seiten=24, zu=False)
        walze((c.x, c.y, 19.8), (c.x, c.y, 23.0), 0.22, 'stahl', 0.1, 6, schicht='klein')
        kugel((c.x, c.y, 23.2), 0.55, 'licht', 10, 6, schicht='licht')
        for j, (z, r) in enumerate(((9.4, 5.2), (12.6, 5.2))):
            n = f'RING{j + 1:02d}'
            knochen(n, (c.x, c.y, z))
            W = lage((c.x, c.y, z))
            drehteil([(r - 0.7, -0.45), (r, -0.45), (r + 0.2, 0), (r, 0.45), (r - 0.7, 0.45), (r - 0.7, -0.45)], 'hell' if j else 'stahl', wo=W, seiten=32, knochen=n)
            for i in range(6):
                quader((r + 0.05, 0, 0), (0.7, 1.7, 1.5), 'graphit', 0.12, wo=W @ lage(dreh=i * 60), knochen=n, schicht='klein')
                quader((r + 0.45, 0, 0), (0.12, 1.0, 0.7), 'licht', 0, wo=W @ lage(dreh=i * 60), knochen=n, schicht='licht')


def umspanner():
    """Drei Umspanner mit Kuehlrippen und Isolatoren an der Vorderseite."""
    for i, x in enumerate((-2.6, 7.5, 17.6)):
        W = lage((x, -18.6, 1.2))
        quader((0, 0, 0.4), (8.4, 9.0, 0.9), 'beton', 0.2, wo=W)
        quader((0, 0, 3.6), (5.6, 5.6, 5.6), 'hell' if i % 2 else 'weiss', 0.4, wo=W)
        for v in (1, -1):
            for j in range(6):
                quader((v * 3.4, -2.4 + j * 0.96, 3.4), (1.5, 0.36, 4.4), 'graphit', 0.05, wo=W, schicht='klein')
        quader((0, -2.95, 3.4), (3.6, 0.4, 2.6), 'team', 0.1, wo=W)
        leuchte((0, -3.0, 5.5), (3.6, 0.3, 0.5), wo=W)
        for v in (-1.6, 0, 1.6):
            if an() or v:
                K = W @ Matrix.Translation((v, 0.6, 6.3))
                drehteil([(0.75, 0), (0.75, 0.4), (0.4, 0.5), (0.4, 0.9), (0.7, 1.0), (0.7, 1.3), (0.4, 1.4), (0.4, 1.8), (0.6, 1.9), (0.6, 2.2), (0, 2.3)], 'kupfer', wo=K, seiten=10, schicht='klein')
                if an():
                    kugel((0, 0, 2.7), 0.42, 'licht', 8, 6, wo=K, schicht='licht')
    # Kabel vom Wandler zu den Umspannern
    for j, z in enumerate((2.4, 3.2)):
        schlauch([(WANDLER.x + 6.5, WANDLER.y - 1.5 - j * 1.6, z), (WANDLER.x + 8.2, WANDLER.y - 1.8 - j * 1.6, 1.9), (-6.6, -18.0 - j * 1.6, z)], 0.42, 'schwarz' if j else 'kupfer', seiten=6, unterteilt=4, schicht='klein')


def kanaele():
    """Kabelkanaele von den Umspannern zu den Schraenken; darin laufen Lichtpakete."""
    for i, x in enumerate(KANAL):
        for v in (1, -1):
            quader((x + v * 1.05, -8.4, 1.6), (0.7, 10.4, 1.0), 'graphit', 0.12, schicht='klein')
        quader((x, -8.4, 1.4), (1.5, 10.4, 0.34), 'schwarz', 0, schicht='klein')
        for t in range(3):
            quader((x, -12.2 + t * 3.8, 1.95), (3.0, 0.7, 0.4), 'stahl', 0.06, schicht='klein')
        if an():
            for j in range(2):
                n = f'PAKET{i * 2 + j + 1:02d}'
                knochen(n, (x, -13.0, 1.75))
                quader((x, -13.0, 1.75), (0.9, 1.7, 0.3), 'licht', 0, schicht='licht', knochen=n)


def umfeld():
    kiste(-22.0, -7.6, 2.4, 12, 1.2)
    kiste(-18.6, -7.9, 1.9, -8, 1.2, 'team')
    for x, y in ((24.0, -12.2), (24.0, -9.4)):
        drehteil([(1.0, 1.2), (1.0, 4.0), (0.6, 4.6), (0, 4.6)], 'stahl', wo=lage((x, y, 0)), seiten=12, schicht='klein')
    bolzen([(s * 24.2, t * 24.2, 1.4) for s in (1, -1) for t in (1, -1)], 0.5)


def baue(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden, schnee)
    basis()
    kuehlblock()
    for i, (y, h) in enumerate(REIHEN):
        schrankreihe(i, y, h)
    wandler()
    umspanner()
    kanaele()
    umfeld()
    if schaden == 2:
        k.truemmer((-6, 24, -13, 24), 34, 1.4, gross=2.0)
    for n, p in dict(SMOKE01=(-17, 6, 13), SMOKE02=(10, 11, 13), SMOKE03=(-16, -16, 12), FIRE01=(18, 1, 6), FIRE02=(-14, 18, 12), SPARK01=(7, -18, 9), SPARK02=(3, 21, 14)).items():
        knochen(n, p)


def bewegung():
    A = teile.dreher(('FAN01', 'FAN02', 'FAN03'), BILDER, 3) + teile.dreher(('RING01',), BILDER) + teile.dreher(('RING02',), BILDER, -1)
    for i in range(len(KANAL)):
        for j in range(2):
            A += teile.laeufer(f'PAKET{i * 2 + j + 1:02d}', BILDER, (i * 0.27 + j * 0.5) % 1.0, 9.4, k.w.ANIM_CHANNEL_Y, 1.2)
    return BILDER, A


if __name__ == '__main__':
    k.haupt('JGMSRV', baue, bewegung, dict(abstand=165, winkel=-45, neig=38, hoehe=7))
