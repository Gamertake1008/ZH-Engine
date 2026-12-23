"""Kaserne von General Mercer: Cyborg-Halle mit offenem Tor, davor Glaskammern mit Cyborgs, Uebungsplatz, Heilstation, drei Unterkuenfte.

  blender -b --factory-startup -P kaserne.py -- <Ordner> <Zustand 0|1|2> <Schnee 0|1> [groesse] [proben] [schaubild.png]

Modelle JGMKAS, JGMKASD, JGMKASE, mit Schnee ein S dahinter. Grundflaeche 110 x 88; sichtbar sind im Spiel vor allem die Seiten +x und -y.
Soldaten entstehen bei (0, 0) in der Halle und laufen nach +x hinaus: Der Weg y -6 bis 6 muss frei und flach bleiben (unter 0,5).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import teile  # noqa: E402
from baukasten import Matrix, Vector, bolzen, drehteil, knochen, kugel, lage, quader, reifen, schlauch, walze, zug  # noqa: E402
from teile import an, lampe, leuchte, prisma  # noqa: E402

HX0, HX1, HB, HH = -31.0, 15.0, 17.5, 19.0        # Halle: x von, bis, halbe Breite, Hoehe
RING = Vector((-6.0, 0.0, HH + 6.6))


def weg(x, y):
    return x > 10 and abs(y) < 7


def basis():
    quader((0, 0, 0.12), (110, 88, 0.24), 'beton', 0)
    k.platten(-53, 53, -42, 42, 0.24, 9, 7, 'beton', 0.24, 0.45, frei=weg, schicht='klein')
    k.platten(15, 54, -6, 6, 0.24, 6, 2, 'graphit', 0.2, 0.4, schicht='klein')
    for v in (1, -1):
        for i in range(6):
            quader((18.4 + i * 6.4, v * 6.6, 0.36), (5.9, 0.9, 0.24), 'gelb+warn', 0, schicht='klein')
            leuchte((18.4 + i * 6.4, v * 7.7, 0.40), (2.4, 0.5, 0.2))
    teile.mauer(54.0, 43.0, frei=lambda x, y: x > 50 and abs(y) < 11)
    for x, y in ((54, -42.5), (54, 42.5), (-54, -42.5), (-54, 42.5), (0, -43), (-27, -43), (27, -43), (54, 24)):
        lampe(x, y, 0.3, 6.4)


def halle():
    q = [(-HB, 0.2), (HB, 0.2), (HB, 8.0), (HB - 5.4, HH - 2.4), (HB - 8.8, HH), (-HB + 8.8, HH), (-HB + 5.4, HH - 2.4), (-HB, 8.0)]
    innen = [(y * 0.93, min(z, HH - 0.6) if z > 1 else z) for y, z in q]
    hinten, vorn = HX0, HX1 - 9
    prisma(innen, hinten + 0.8, vorn, 'graphit', 0.2)
    n = 4                                                      # vier helle Schalen mit dunklen Fugen
    l = (vorn - hinten) / n
    for i in range(n):
        if not an() and i == 2:
            continue
        prisma(q, hinten + i * l + 0.45, hinten + (i + 1) * l - 0.45, 'weiss' if i != 1 else 'hell', 0.35)
        x = hinten + (i + 0.5) * l
        for v in (1, -1):
            quader((x, v * (HB + 0.25), 4.6), (l - 3.2, 0.8, 5.2), 'team' if i in (0, 3) else 'stahl+gitter', 0.12)
            W = Matrix.Translation((x, v * (HB - 2.75), 12.4)) @ Matrix.Rotation(math.radians(-v * 60.4), 4, 'X')
            quader((0, 0, 0.0), (l - 2.6, 5.4, 0.7), 'graphit', 0.1, wo=W, schicht='klein')
            for t in (-1.35, 1.35):
                leuchte((0, t, 0.42), (l - 3.8, 1.5, 0.2), wo=W)
        quader((x, 0, HH + 0.15), (l - 2.8, 12.0, 0.6), 'graphit' if i % 2 else 'hell', 0.15, schicht='klein')
    # Stirnseite: Sturz und Pfeiler um das offene Tor (12 breit, 11 hoch)
    for v in (1, -1):
        prisma([(v * 6.4, 0.2), (v * HB, 0.2), (v * HB, 8.0), (v * (HB - 5.4), HH - 2.4), (v * 6.4, HH - 2.4)][::v], vorn, HX1 - 0.6, 'weiss', 0.35)
        quader((HX1 - 0.4, v * 7.4, 5.8), (2.6, 2.4, 11.4), 'graphit', 0.3)
        leuchte((HX1 + 1.0, v * 7.4, 5.8), (0.3, 0.7, 9.0))
        quader((HX1 - 0.4, v * 12.4, 5.0), (0.8, 5.0, 5.6), 'team', 0.15)
        for z in (3.4, 5.0, 6.6):
            quader((HX1 + 0.05, v * 12.4, z), (0.3, 4.0, 0.5), 'graphit', 0, schicht='klein')
        leuchte((10.0, v * 6.2, 7.6), (7.0, 0.3, 0.5))
    prisma([(-6.6, 11.4), (6.6, 11.4), (12.0, HH - 2.6), (8.6, HH + 0.1), (-8.6, HH + 0.1), (-12.0, HH - 2.6)], vorn, HX1 - 0.2, 'hell', 0.35)
    quader((HX1 + 0.6, 0, 12.0), (2.4, 15.4, 1.6), 'graphit', 0.25)
    quader((HX1 + 1.9, 0, 12.0), (0.3, 12.6, 0.9), 'gelb+warn', 0, schicht='klein')
    quader((vorn + 0.4, 0, 5.8), (0.6, 13, 11.4), 'schwarz', 0)
    W = Matrix.Translation((HX1 + 0.1, 0, 15.6)) @ Matrix.Rotation(math.radians(90), 4, 'Y')
    if an():
        reifen(2.1, 0.26, 'licht', wo=W, seiten=6, rund=5, schicht='licht')
        kugel((0, 0, 0), 0.8, 'licht', 12, 8, wo=W @ Matrix.Diagonal((1, 1, 0.4, 1)), schicht='licht')
    # Rippen wie an der Kommandozentrale
    for i in range(3):
        x = hinten + (i + 1) * l
        for v in (1, -1):
            hoch = 1.0 if an() else (0.5, 1, 0.7)[i]
            P = [(HB + 4.4, 0.4), (HB + 3.6, 11.0), (HB - 4.0, HH - 0.2), (6.6, HH + 2.0)]
            S = []
            for j in range(10):
                t = hoch * j / 9
                c = ((1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3)
                y, z = (sum(a * p[e] for a, p in zip(c, P)) for e in (0, 1))
                S.append(((x, v * y, z), 1.25 - 0.4 * t, 1.1 - 0.4 * t))
            zug(S, 'graphit', seiten=8, eck=0.5, quer=(1, 0, 0))
            zug([((p[0], p[1] + v * 0.5, p[2] + 0.4), a * 1.2, b * 0.7) for p, a, b in S[1:]], 'weiss', seiten=8, eck=0.5, quer=(1, 0, 0))
            quader((x, v * (HB + 4.4), 1.3), (4.4, 3.6, 2.2), 'hell', 0.35)
            bolzen([(x + a, v * (HB + 4.4) + b, 2.5) for a in (-1.5, 1.5) for b in (-1.1, 1.1)], 0.3)
    # Kuppelnabe mit drehendem Leuchtring
    M = Matrix.Translation((RING.x, 0, HH))
    drehteil([(7.6, 0.2), (7.6, 1.4), (6.4, 2.4), (0, 2.4)], 'weiss', wo=M, seiten=24, fase=0.2)
    drehteil([(4.6, 2.2), (4.0, 5.0), (2.4, 6.6), (0, 7.2)], 'graphit', wo=M, seiten=20)
    drehteil([(5.4, 2.3), (5.4, 2.9), (0, 2.9)], 'team', wo=M, seiten=24)
    if an():
        knochen('RING', RING)
        W = Matrix.Translation(RING) @ Matrix.Rotation(math.radians(14), 4, 'X')
        reifen(6.0, 0.5, 'hell', wo=W, seiten=30, rund=6, knochen='RING', schicht='klein')
        reifen(6.0, 0.34, 'licht', wo=W @ Matrix.Translation((0, 0, 0.42)), seiten=30, rund=5, knochen='RING', schicht='licht')
        for i in range(3):
            quader((6.0, 0, 0), (1.5, 2.6, 1.5), 'graphit', 0.2, wo=W @ lage(dreh=i * 120), knochen='RING', schicht='klein')
    else:
        reifen(6.0, 0.5, 'graphit', wo=Matrix.Translation(RING + Vector((2, -3, -3.2))) @ Matrix.Rotation(math.radians(38), 4, 'X'), seiten=30, rund=6, schicht='klein')


def cyborg(W, art='graphit', s=1.0, arm=0):
    """Kleine Figur, 6,2 hoch."""
    W = W @ Matrix.Scale(s, 4)
    q = dict(wo=W, schicht='klein')
    for v in (1, -1):
        zug([((0, v * 0.55, 3.0), 0.42, 0.42), ((0.1, v * 0.6, 1.6), 0.34, 0.34), ((0, v * 0.62, 0.2), 0.36, 0.42)], art, seiten=6, **q)
        zug([((0, v * 1.15, 4.7), 0.4, 0.4), ((0.2 + arm * 0.6, v * 1.45, 3.7), 0.3, 0.3), ((0.5 + arm * 1.6, v * 1.25, 2.9 + arm * 0.9), 0.28, 0.28)], 'hell', seiten=6, **q)
    zug([((0, 0, 2.8), 0.75, 0.5), ((0, 0, 3.8), 0.8, 0.55), ((0, 0, 4.8), 1.1, 0.65), ((0, 0, 5.1), 0.5, 0.4)], art, seiten=8, quer=(0, 1, 0), **q)
    kugel((0.05, 0, 5.75), 0.55, 'hell', 10, 6, **q)
    if an():
        quader((0.52, 0, 5.8), (0.2, 0.7, 0.2), 'licht', 0, wo=W, schicht='licht')
        quader((0.62, 0, 4.4), (0.2, 0.45, 0.45), 'licht', 0, wo=W, schicht='licht')


def kammern():
    """Fuenf offene Glaskammern vor der Seitenwand (-y), je mit einem Cyborg."""
    for i in range(5):
        W = lage((-27.5 + i * 10.2, -31.5, 0.2), -90)
        kaputt = not an() and i in (1, 4)
        drehteil([(4.1, 0), (4.1, 1.3), (3.5, 1.9), (0, 1.9)], 'weiss', wo=W, seiten=20, fase=0.12)
        if an():
            reifen(3.45, 0.24, 'licht', wo=W @ Matrix.Translation((0, 0, 1.95)), seiten=24, rund=5, schicht='licht')
        if not kaputt:
            # Rueckwand als halber Zylinder, vorn offen
            drehteil([(2.9, 1.8), (3.3, 1.8), (3.3, 9.4), (2.9, 9.4), (2.9, 1.8)], 'graphit', wo=W, seiten=10, a0=80, a1=280)
            for a in (78, 282, 130, 230):
                p = Vector((3.35 * math.cos(math.radians(a)), 3.35 * math.sin(math.radians(a)), 0))
                walze(W @ (p + Vector((0, 0, 1.6))), W @ (p + Vector((0, 0, 9.8))), 0.36, 'stahl', seiten=6, schicht='klein')
            for a in (108, 156, 204, 252):
                N = W @ lage(dreh=a)
                leuchte((2.78, 0, 5.6), (0.15, 0.9, 6.0), wo=N)
            drehteil([(3.9, 9.2), (3.9, 10.4), (2.8, 11.6), (0, 11.9)], 'weiss', wo=W, seiten=20, fase=0.12)
            drehteil([(3.95, 9.5), (3.95, 10.1)], 'team', wo=W, seiten=20, zu=False)
            schlauch([W @ Vector(p) for p in ((-1.0, 0, 11.4), (-2.2, 0, 13.2), (-5.6, 0, 12.6), (-7.0, 0, 9.0), (-7.6, 0, 5.0))], 0.5, 'kupfer', seiten=6, unterteilt=4, schicht='klein')
            cyborg(W @ Matrix.Translation((0.1, 0, 1.9)), 'graphit', 1.05)
        else:
            drehteil([(2.9, 1.8), (3.3, 1.8), (3.3, 5.0), (2.9, 5.0), (2.9, 1.8)], 'graphit', wo=W, seiten=6, a0=100, a1=230)
        quader((4.6, 0, 0.9), (1.6, 3.6, 1.4), 'graphit', 0.2, wo=W, schicht='klein')
        leuchte((5.0, 0, 1.75), (0.7, 2.6, 0.2), wo=W)


def uebungsplatz():
    M = lage((36.5, -25.5, 0))
    drehteil([(12.6, 0.2), (12.6, 1.4), (11.8, 2.0), (0, 2.0)], 'weiss', wo=M, seiten=8, fase=0.2)
    drehteil([(10.6, 1.95), (10.6, 2.2), (0, 2.2)], 'graphit', wo=M, seiten=8)
    for i in range(8):
        W = M @ lage(dreh=i * 45 + 22.5)
        quader((11.0, 0, 2.15), (1.2, 7.2, 0.4), 'gelb+warn' if i % 2 else 'team', 0.05, wo=W, schicht='rumpf')
        if i not in (0, 3):
            W = M @ lage(dreh=i * 45)
            drehteil([(0.8, 1.9), (0.8, 3.0), (0.45, 3.4), (0.45, 6.4), (0, 6.8)], 'graphit', wo=W @ Matrix.Translation((11.9, 0, 0)), seiten=8, schicht='klein')
            if an():
                kugel((11.9, 0, 7.0), 0.5, 'licht', 10, 6, wo=W, schicht='licht')
    if an():
        reifen(7.6, 0.24, 'licht', wo=M @ Matrix.Translation((0, 0, 2.25)), seiten=36, rund=5, schicht='licht')
        cyborg(M @ lage((-3.0, 0.6, 2.2), 10), 'graphit', 1.05, 1)
        cyborg(M @ lage((3.0, -0.4, 2.2), 188), 'stahl', 1.05, 1)
    for i, (x, y) in enumerate(((17.5, -38), (22.0, -38.4), (13.0, -38))):        # Zielscheiben
        W = lage((x, y, 0.3), 75 + i * 8)
        walze(W @ Vector((0, 0, 0)), W @ Vector((0, 0, 3.0)), 0.3, 'stahl', seiten=6, schicht='klein')
        drehteil([(1.7, -0.2), (1.7, 0.2), (0, 0.2)], 'weiss', wo=W @ Matrix.Translation((0, 0, 4.4)) @ Matrix.Rotation(math.radians(90), 4, 'Y'), seiten=16, schicht='klein')
        if an():
            reifen(1.05, 0.16, 'licht', wo=W @ Matrix.Translation((0.24, 0, 4.4)) @ Matrix.Rotation(math.radians(90), 4, 'Y'), seiten=16, rund=4, schicht='licht')


def heilstation():
    M = lage((36.0, 26.0, 0))
    drehteil([(11.6, 0.2), (11.6, 1.2), (10.8, 1.7), (0, 1.7)], 'weiss', wo=M, seiten=8, fase=0.2)
    drehteil([(8.8, 1.65), (8.8, 1.9), (0, 1.9)], 'graphit', wo=M, seiten=28)
    if an():
        reifen(7.9, 0.26, 'licht', wo=M @ Matrix.Translation((0, 0, 1.95)), seiten=36, rund=5, schicht='licht')
        for g in ((7.4, 2.2, 0.2), (2.2, 7.4, 0.2)):
            quader((0, 0, 2.0), g, 'licht', 0, wo=M, schicht='licht')
    for i in range(3):                                         # drei gebogene Heilarme
        W = M @ lage(dreh=i * 120 + 60)
        if not an() and i == 1:
            continue
        S = [((9.6, 0, 1.6), 1.5, 1.0), ((10.4, 0, 5.4), 1.3, 0.9), ((8.8, 0, 9.4), 1.1, 0.8), ((5.4, 0, 11.4), 0.9, 0.7), ((3.4, 0, 11.0), 0.7, 0.6)]
        zug(S, 'weiss', seiten=10, eck=0.55, quer=(0, 1, 0), wo=W)
        quader((9.9, 0, 2.4), (3.0, 4.2, 2.2), 'graphit', 0.3, wo=W)
        drehteil([(1.1, -1.4), (1.1, 0.4), (0, 0.8)], 'graphit', wo=W @ Matrix.Translation((3.2, 0, 10.6)), seiten=12, schicht='klein')
        if an():
            kugel((3.2, 0, 9.2), 0.8, 'licht', 12, 8, wo=W, schicht='licht')
            zug([((p[0] + 0.0, v * (b + 0.05), p[2]), 0.12, 0.25) for v in (1,) for p, b, _ in S[1:4]], 'licht', seiten=6, quer=(0, 1, 0), wo=W, schicht='licht')


def unterkuenfte():
    for i in range(3):
        x = -39.0 + i * 21.0
        W = lage((x, 32.0, 0), 0)
        y0, y1, r, h = -6.8, 8.2, 8.6, 9.6
        P = [(-r, 0.2), (r, 0.2), (r, h * 0.55), (r * 0.7, h * 0.9), (r * 0.35, h), (-r * 0.35, h), (-r * 0.7, h * 0.9), (-r, h * 0.55)]
        D = W @ Matrix.Rotation(math.radians(90), 4, 'Z')
        for j in range(3):
            a = y0 + j * 5.0
            if not an() and (i, j) in ((1, 1), (2, 2)):
                prisma([(y, z * 0.55) for y, z in P], a + 0.3, a + 4.7, 'graphit', 0.2, wo=D)
                continue
            prisma(P, a + 0.3, a + 4.7, 'weiss' if (i + j) % 3 else 'hell', 0.3, wo=D)
            quader((0, a + 2.5, h + 0.1), (4.4, 3.2, 0.6), 'graphit' if j != 1 else 'team', 0.12, wo=W, schicht='klein' if j != 1 else 'rumpf')
        prisma([(y * 0.95, z * 0.95) for y, z in P], y0 + 0.4, y1 - 0.4, 'graphit', 0, wo=D)
        quader((0, y0 - 0.3, 3.4), (4.4, 1.2, 6.2), 'graphit', 0.2, wo=W)
        leuchte((0, y0 - 1.0, 5.6), (3.0, 0.3, 0.5), wo=W)
        for v in (1, -1):
            leuchte((v * 5.6, y0 + 0.2, 4.6), (1.9, 0.5, 1.3), wo=W)
        M = W @ Matrix.Translation((0, 5.6, h))
        drehteil([(1.7, 0), (1.7, 1.8), (1.4, 2.1), (1.4, 1.5), (0, 1.5)], 'hell', wo=M, seiten=14, schicht='klein')


def ausruestung():
    # Stromkasten und Rohre hinter der Halle
    for i in range(3):
        W = lage((-46.5, -12 + i * 9, 0))
        quader((0, 0, 4.0), (8.0, 7.2, 7.4), 'weiss' if i != 1 else 'graphit', 0.35, wo=W)
        quader((0, 0, 7.9), (6.0, 5.4, 0.7), 'stahl+gitter', 0.1, wo=W, schicht='klein')
        for z in (2.2, 3.8, 5.4):
            leuchte((0, -3.7, z), (5.0, 0.2, 0.5), wo=W)
        schlauch([W @ Vector(p) for p in ((3.8, 1, 5.0), (6.4, 1, 5.6), (9.6, 1, 4.6), (14.5, 1, 4.4))], 0.7, 'kupfer', seiten=8, unterteilt=4, schicht='klein')
    # Scannerbogen am Ausgang
    for v in (1, -1):
        zug([((49.5, v * 10.0, 0.3), 1.6, 1.2), ((49.5, v * 10.4, 5.0), 1.3, 1.0), ((49.5, v * 9.2, 9.6), 1.1, 0.9), ((49.5, v * 7.0, 11.6 if an() else 10.4), 0.9, 0.7)], 'weiss', seiten=8, eck=0.55, quer=(1, 0, 0))
        quader((49.5, v * 10.0, 1.4), (5.0, 4.0, 2.4), 'graphit', 0.35)
        quader((49.5, v * 11.5, 5.4), (1.8, 0.4, 3.4), 'team', 0.08)
        leuchte((49.5, v * 8.9, 5.4), (0.8, 0.5, 5.4))
    if an():
        quader((49.5, 0, 12.0), (2.4, 14.4, 1.5), 'graphit', 0.3)
        quader((50.8, 0, 12.0), (0.3, 9.6, 0.6), 'licht', 0, schicht='licht')
        quader((49.5, 0, 12.9), (1.6, 8.0, 0.5), 'team', 0.1)
    for x, y, g, a in ((21, 12.5, 4.0, 8), (21.4, 17.6, 3.2, -20), (25.6, 12.0, 3.0, 30), (-44, -34, 4.4, 6), (-45, -28.6, 3.4, 24), (-38.6, -36.6, 3.2, -14)):
        teile.kiste(x, y, g, a)
    teile.kiste(21.0, 12.5, 2.8, 32, 4.3)
    # Antennenmast mit Fahne in Teamfarbe
    walze((17, -13.0, 0.3), (17, -13.0, 27 if an() else 12), 0.42, 'stahl', 0.22, 8, schicht='klein')
    drehteil([(2.0, 0), (2.0, 1.4), (1.0, 2.2), (0, 2.2)], 'graphit', wo=lage((17, -13.0, 0.3)), seiten=8, schicht='klein')
    if an():
        knochen('FAHNE', (17, -13.0, 23.4))
        zug([((17 + 0.3 + i * 1.3, -13.0 + 0.55 * math.sin(i * 1.0), 23.4 - i * 0.12), 0.09, 2.5) for i in range(8)], 'team', seiten=4, quer=(0, 1, 0), knochen='FAHNE')
        kugel((17, -13.0, 27.3), 0.5, 'licht', 10, 6, schicht='licht')


def baue(schaden, schnee):
    k.neu(schaden, schnee)
    knochen('EXITSTART', (4, 0, 0.26))           # geheilte Soldaten kommen durch das Tor heraus
    knochen('EXITEND', (46, 0, 0.26))
    basis()
    halle()
    kammern()
    uebungsplatz()
    heilstation()
    unterkuenfte()
    ausruestung()
    if schaden == 2:
        k.truemmer((16, 50, -36, -10), 26, 0.4, gross=3.0)
        k.truemmer((16, 50, 10, 38), 20, 0.4, seed=5, gross=2.6)
        k.truemmer((-28, 4, -12, 12), 18, HH + 0.3, seed=8, gross=2.8)
    for n, p in dict(SMOKE01=(-14, -6, 20), SMOKE02=(-18, 30, 11), SMOKE03=(34, -24, 4), FIRE01=(2, -24, 4), FIRE02=(4, 32, 6), SPARK01=(-17, -31, 8), SPARK02=(12, 8, 16)).items():
        knochen(n, p)


def animation(bilder=241):
    def dreh(i):
        h = math.tau * i / (bilder - 1) / 2
        return (0, 0, math.sin(h), math.cos(h))

    def wehen(i):
        t = math.tau * i / (bilder - 1)
        h = math.radians(-60 + 16 * math.sin(3 * t) + 6 * math.sin(7 * t)) / 2
        return (0, 0, math.sin(h), math.cos(h))
    return bilder, [('RING', k.w.ANIM_CHANNEL_Q, [dreh(i) for i in range(bilder)]), ('FAHNE', k.w.ANIM_CHANNEL_Q, [wehen(i) for i in range(bilder)])]


if __name__ == '__main__':
    k.haupt('JGMKAS', baue, animation, dict(abstand=250, winkel=-45, neig=38, hoehe=8))
