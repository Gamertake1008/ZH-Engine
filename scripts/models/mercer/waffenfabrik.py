"""Waffenfabrik von General Mercer: Montagehalle mit Rolltor, Reparaturplatz mit zwei Roboterarmen, Teilewerk mit zwei Schornsteinen.

  blender -b --factory-startup -P waffenfabrik.py -- <Ordner> <Zustand 0|1|2> <Schnee 0|1> [groesse] [proben] [schaubild.png]
  blender -b --factory-startup -P waffenfabrik.py -- <Ordner> tor|arme|warnlicht [groesse] [proben]

Modelle JGMWAF, JGMWAFD, JGMWAFE, mit Schnee ein S dahinter; dazu JGMWAFT (Tor), JGMWAFK (Roboterarme) und JGMWAFW (gelbes
Warnlicht, wenn ein Fahrzeug fertig ist). Grundflaeche 106 x 122; sichtbar sind im Spiel vor allem die Seiten +x und +y.
Fahrzeuge entstehen bei (-10, -30) und fahren nach +x hinaus. Zum Reparieren halten sie bei (46.5, 16.2) und kommen von +x:
Beide Flaechen muessen frei und flach bleiben (unter 0,5). Die Knochen DOCK... stehen genau wie im Original.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import teile  # noqa: E402
from baukasten import Matrix, Vector, bolzen, drehteil, knochen, kugel, lage, quader, reifen, schlauch, walze, zug  # noqa: E402
from teile import an, lampe, leuchte, prisma  # noqa: E402

X0, X1 = -47.0, 35.0                 # Halle von, bis
YM, HB, HW, HD = -31.0, 23.0, 26.0, 36.0       # Mitte, halbe Breite, Wandhoehe, Dachhoehe
TOR_X, TOR_B, TOR_H = 33.6, 36.0, 27.0
PLATZ = Vector((38.0, 16.2, 0))
ARME = ((21.0, 6.0, 40), (21.0, 26.6, -40))    # x, y, Blickrichtung
DOCK = dict(DOCKACTION=(46.47, 16.19), DOCKSTART=(66.93, 16.19), DOCKEND=(73.12, 16.19), DOCKWAITING01=(116.54, 44.72), DOCKWAITING02=(116.46, 98.77),
            DOCKWAITING03=(68.02, 98.77), DOCKWAITING04=(13.98, 98.77), DOCKWAITING05=(-38.82, 98.77), DOCKWAITING06=(-96.28, 98.77),
            DOCKWAITING07=(-94.0, 39.98), DOCKWAITING08=(-94.0, -17.57), DOCKWAITING09=(-94.0, -65.92), EXITSTART=(-5.54, -30.91), EXITEND=(56.34, -30.91))


def frei(x, y):
    return x > 20 and (abs(y - YM) < 18 or abs(y - PLATZ.y) < 15)


def basis():
    quader((0, 0, 0.12), (106, 122, 0.24), 'beton', 0)
    k.platten(-52, 52, -60, 60, 0.24, 8, 9, 'beton', 0.24, 0.45, frei=frei, schicht='klein')
    k.platten(35, 52.4, YM - 17, YM + 17, 0.24, 3, 3, 'graphit', 0.2, 0.4, schicht='klein')
    for v in (1, -1):
        for i in range(3):
            quader((38.4 + i * 5.4, YM + v * 17.6, 0.36), (5.0, 1.1, 0.24), 'gelb+warn', 0, schicht='klein')
            leuchte((38.4 + i * 5.4, YM + v * 18.9, 0.42), (2.2, 0.5, 0.2))
    for i in range(2):
        for v in (1, -1):
            quader((0, 0, 0), (5.2, 1.0, 0.12), 'hell', 0, wo=lage((41 + i * 6, YM + v * 1.75, 0.40), -v * 42), schicht='klein')
    # Reparaturplatz: Lochblech, Warnrand, Leuchtlinien
    k.platten(25, 52.4, 3.2, 29.2, 0.24, 4, 4, 'stahl+gitter', 0.2, 0.4, schicht='klein')
    for v in (1, -1):
        for i in range(5):
            quader((27.6 + i * 5.4, PLATZ.y + v * 14.0, 0.36), (5.0, 1.2, 0.24), 'gelb+warn', 0, schicht='klein')
        leuchte((38.6, PLATZ.y + v * 12.6, 0.40), (24, 0.45, 0.16))
        leuchte((44 + v * 6.4, PLATZ.y, 0.40), (0.5, 13, 0.16))
    leuchte((44, PLATZ.y, 0.40), (5.6, 1.5, 0.16))
    leuchte((44, PLATZ.y, 0.40), (1.5, 5.6, 0.16))
    teile.mauer(52.0, 60.0, frei=lambda x, y: x > 48 and frei(x, y))
    for x, y in ((52, -60), (52, 60), (-52, 60), (-52, -60), (52, -9.6), (52, 34.4), (0, 60), (-27, 60)):
        lampe(x, y, 0.3, 6.4)


def halle():
    P = lambda d=0.0: [(YM - HB + d, 0.2), (YM + HB - d, 0.2), (YM + HB - d, HW - d * 0.4), (YM + 14.4 - d, HD - d), (YM - 14.4 + d, HD - d), (YM - HB + d, HW - d * 0.4)]
    # Waende als Schalen, damit innen Platz bleibt
    for v in (1, -1):
        quader(((X0 + X1) / 2, YM + v * (HB - 1.6), HW / 2), (X1 - X0 - 1, 2.0, HW - 0.4), 'graphit', 0.2)
    quader((X0 + 1.4, YM, HD / 2 - 1), (2.0, 2 * HB - 3, HD - 5), 'graphit', 0.2)
    n = 5
    l = (X1 - X0) / n
    dach = [(YM + HB + 0.2, HW - 1.0), (YM + HB + 0.2, HW + 0.2), (YM + 14.6, HD + 0.2), (YM - 14.6, HD + 0.2), (YM - HB - 0.2, HW + 0.2), (YM - HB - 0.2, HW - 1.0), (YM - 14.0, HD - 1.4), (YM + 14.0, HD - 1.4)]
    innen = [(YM + (y - YM) * 0.975, z - 0.7) for y, z in dach]
    prisma(innen, X0 + 1, X1 - 1, 'graphit', 0.1)
    schraeg = math.degrees(math.atan2(HD - HW, HB - 14.4))
    for i in range(n):
        a, b = X0 + i * l, X0 + (i + 1) * l
        x = (a + b) / 2
        if an() or i != 2:
            prisma(dach, a + 0.45, b - 0.45, 'weiss' if i % 2 == 0 else 'hell', 0.25)
            for v in (1, -1):                                 # schraege Dachflaechen mit Oberlicht
                W = Matrix.Translation((x, YM + v * (HB + 14.8) / 2, (HW + HD) / 2 + 0.35)) @ Matrix.Rotation(math.radians(-v * schraeg), 4, 'X')
                quader((0, 0, 0), (l - 4.0, 8.4, 0.7), 'graphit', 0.12, wo=W, schicht='klein')
                for t in (-2.5, 0, 2.5):
                    if i in (1, 3):
                        leuchte((0, t, 0.42), (l - 6.0, 1.5, 0.2), wo=W)
                    else:
                        quader((0, t, 0.45), (l - 6.0, 1.7, 0.4), 'team' if t == 0 else 'stahl', 0.06, wo=W, schicht='klein')
        for v in (1, -1):                                     # Wandfelder und Pfeiler
            y = YM + v * (HB - 0.5)
            quader((x, y, HW / 2 + 0.1), (l - 1.0, 1.2, HW - 1.4), 'weiss' if i % 2 == 0 else 'hell', 0.25)
            quader((x, y + v * 0.6, 7.0), (l - 5.0, 0.8, 7.0), ('team', 'stahl+gitter')[i % 2], 0.12)
            quader((x, y + v * 0.6, 13.4), (l - 5.0, 0.8, 3.4), 'graphit', 0.12)
            for q in (-0.3, -0.1, 0.1, 0.3):                  # Lueftungsklappen
                quader((x + q * (l - 5.0), y + v * 1.0, 13.4), (1.6, 0.3, 2.4), 'stahl', 0.06, schicht='klein')
            leuchte((x, y + v * 0.72, HW - 5.2), (l - 5.6, 0.3, 1.5))
            quader((a + 0.1, y + v * 0.5, HW / 2), (2.0, 2.4, HW - 0.4), 'graphit', 0.3)
            quader((x, y + v * 0.5, 1.5), (l, 2.0, 2.6), 'graphit', 0.25)
    # Lueftertuerme auf dem flachen Dach, zwei drehen sich
    for i in range(4):
        M = lage((X0 + 12 + i * 18.5, YM + (6.4 if i % 2 else -6.4), HD + 0.2))
        drehteil([(5.4, 0), (5.4, 2.6), (4.7, 3.4), (4.4, 2.2), (0, 2.2)], 'weiss', wo=M, seiten=22, fase=0.12)
        drehteil([(5.5, 0.8), (5.5, 1.7)], 'team', wo=M, seiten=22, zu=False)
        kn = f'FAN{i + 1:02d}'
        dreht = an()
        if dreht:
            knochen(kn, M @ Vector((0, 0, 2.9)))
        for q in range(6):
            zug([((0.5, 0, 2.7), 0.5, 0.12), ((2.4, 0, 2.9), 0.9, 0.12), ((4.2, 0, 3.1), 1.0, 0.1)], 'stahl', seiten=6, quer=(0, 1, 0.45), wo=M @ lage(dreh=q * 60), knochen=kn if dreht else 'ROOTTRANSFORM', schicht='klein')
        drehteil([(0.9, 2.2), (0.9, 3.4), (0, 3.8)], 'graphit', wo=M, seiten=10, schicht='klein')
    quader((-6, YM, HD + 0.9), (62, 1.6, 1.4), 'graphit', 0.2, schicht='klein')
    for i in range(6):
        leuchte((-33 + i * 11, YM, HD + 1.7), (4.4, 0.7, 0.25))
    # Stirnseite mit Torrahmen
    giebel = [(YM + HB + 0.4, HW), (YM + 14.8, HD + 0.6), (YM - 14.8, HD + 0.6), (YM - HB - 0.4, HW)]
    prisma([(YM - HB - 0.4, TOR_H + 0.6), (YM + HB + 0.4, TOR_H + 0.6)][::1] + [(YM + HB + 0.4 - 2.0, TOR_H + 0.7)] + giebel[1:3] + [(YM - HB - 0.4 + 2.0, TOR_H + 0.7)], X1 - 1.6, X1 + 0.8, 'weiss', 0.3)
    for v in (1, -1):
        y = YM + v * (TOR_B / 2 + 2.6)
        quader((X1 - 0.2, y, TOR_H / 2 + 0.3), (4.6, 5.6, TOR_H + 0.2), 'graphit', 0.45)
        quader((X1 + 2.0, y + v * 0.9, 12.4), (0.9, 2.8, 19.0), 'weiss', 0.25)
        leuchte((X1 + 2.35, y - v * 1.4, 13.4), (0.3, 0.8, 22.0))
        quader((X1 + 2.0, y + v * 0.5, 2.2), (2.2, 5.0, 3.8), 'gelb+warn', 0.3)
        quader((X1 + 2.5, y + v * 0.9, 17.6), (0.3, 2.0, 3.4), 'team', 0.08)
        drehteil([(1.3, 0), (1.3, 0.9), (0, 0.9)], 'graphit', wo=lage((X1 + 1.2, y, TOR_H + 0.4)), seiten=12, schicht='klein')
    quader((X1 + 0.6, YM, TOR_H + 1.0), (3.4, TOR_B + 1, 2.2), 'graphit', 0.3)
    quader((X1 + 2.4, YM, TOR_H + 1.0), (0.3, TOR_B - 1, 1.2), 'gelb+warn', 0, schicht='klein')
    W = Matrix.Translation((X1 + 0.95, YM, TOR_H + 5.0)) @ Matrix.Rotation(math.radians(90), 4, 'Y')
    if an():
        reifen(2.5, 0.3, 'licht', wo=W, seiten=6, rund=5, schicht='licht')
        kugel((0, 0, 0), 0.95, 'licht', 12, 8, wo=W @ Matrix.Diagonal((1, 1, 0.4, 1)), schicht='licht')
    for v in (1, -1):
        quader((X1 + 1.0, YM + v * 9.2, TOR_H + 4.4), (0.6, 8.0, 1.7), 'team', 0.1)
        quader((X1 + 1.0, YM + v * 9.2, TOR_H + 6.8), (0.6, 6.4, 1.1), 'graphit', 0.1, schicht='klein')
    # Drinnen: Kranbahn, Werkbaenke, Licht
    for v in (1, -1):
        walze((X0 + 4, YM + v * 17.4, 27.6), (X1 - 6, YM + v * 17.4, 27.6), 0.7, 'gelb', seiten=6, schicht='klein')
        for i in range(4):
            quader((X0 + 14 + i * 16, YM + v * 18.8, 2.4), (10, 3.0, 4.4), ('stahl', 'graphit')[i % 2], 0.2, schicht='klein')
        if an():
            quader((-4, YM + v * 8, HD - 2.6), (64, 1.0, 0.3), 'licht', 0, schicht='licht')
    quader((6, YM, 28.6), (2.2, 35, 1.8), 'gelb', 0.2, schicht='klein')


def werk():
    """Teilewerk hinter dem Reparaturplatz, zwei Stockwerke, mit Foerderbruecke zur Halle."""
    quader((-20, 18, 8.2), (50, 46, 16.0), 'weiss', 0.5)
    quader((-20, 18, 1.6), (51.6, 47.6, 2.8), 'graphit', 0.3)
    quader((-20, 18, 16.6), (51.2, 47.2, 1.4), 'graphit', 0.3)
    quader((-24, 14, 21.2), (34, 28, 8.4), 'hell', 0.45)
    quader((-24, 14, 25.8), (35.2, 29.2, 1.1), 'graphit', 0.25)
    k.platten(-40.6, -7.4, 0.4, 27.6, 26.4, 4, 3, lambda i, j: 'weiss' if (i + j) % 3 else 'hell', 0.4, 0.7, schicht='klein')
    k.platten(-6.0, 4.4, -4.4, 40.4, 17.35, 1, 5, lambda i, j: 'weiss' if j % 2 else 'hell', 0.4, 0.7, schicht='klein')
    k.platten(-44.4, -6.6, 29.2, 40.4, 17.35, 4, 1, lambda i, j: 'hell' if i % 2 else 'weiss', 0.4, 0.7, schicht='klein')
    for y in (31.5, 33.4):
        schlauch([(-43, y, 17.4), (-43, y, 18.9), (-36, y, 18.9), (-14, y, 18.9), (-9, y, 18.9), (-9, y, 17.4)], 0.6, 'kupfer', seiten=8, unterteilt=4, schicht='klein')
    for x in (-34, -24, -14):
        quader((x, 32.4, 18.2), (0.9, 4.4, 1.5), 'graphit', 0.1, schicht='klein')
    if not an():
        quader((-14, 26, 17.5), (20, 14, 0.8), 'schwarz', 0.1, schicht='klein')
    for i in range(5):                                         # Seite +y
        x = -40 + i * 10
        quader((x, 41.2, 8.6), (7.6, 0.9, 10.6), 'graphit' if i % 2 else 'team', 0.15)
        for z in (5.4, 8.4, 11.4):
            quader((x, 41.8, z), (6.0, 0.4, 1.5), 'stahl+gitter' if i % 2 else 'hell', 0.06, schicht='klein')
        quader((x + 5, 41.5, 8.4), (1.4, 1.5, 16.2), 'hell', 0.2)
    for i in range(4):                                         # Seite +x zum Reparaturplatz
        y = 0.5 + i * 11.6
        quader((5.4, y, 8.6), (0.9, 8.6, 10.4), 'graphit', 0.15)
        for z in (6.0, 11.2):
            leuchte((5.95, y, z), (0.2, 7.0, 1.5))
        quader((5.95, y, 8.6), (0.3, 7.0, 1.8), 'team' if i % 2 else 'stahl', 0.06, schicht='klein')
    for i in range(4):
        leuchte((-6.9, 3.4 + i * 7, 21.8), (0.3, 5.0, 2.4))
        leuchte((-36 + i * 8, 28.1, 21.8), (5.6, 0.3, 2.4))
    for i, (x, y, g) in enumerate(((-32, 8, (7, 9, 3.4)), (-20, 8, (6, 6, 2.6)), (-31, 21, (9, 6, 3.0)), (-1.5, 34, (7, 8, 3.2)), (-1.0, 22, (6, 6, 2.4)))):
        z = 26.5 if i < 3 else 17.5
        quader((x, y, z + g[2] / 2), g, 'weiss' if i % 2 else 'hell', 0.35)
        quader((x, y, z + g[2] + 0.2), (g[0] * 0.75, g[1] * 0.75, 0.5), 'stahl+gitter', 0.05, schicht='klein')
    # Foerderbruecke vom Werk zur Halle
    quader((-16, -6.8, 12.0), (8.4, 6.4, 6.4), 'weiss', 0.4)
    quader((-16, -6.8, 15.5), (9.4, 6.4, 0.9), 'team', 0.2)
    leuchte((-11.7, -6.8, 12.6), (0.2, 4.6, 1.5))
    # Zwei Schornsteine
    for i, (x, y) in enumerate(((-38.0, 50.6), (-24.0, 50.6))):
        M = lage((x, y, 0))
        h = 45.0 if an() else (45.0, 24.0)[i]
        drehteil([(5.8, 0.2), (5.8, 5.0), (4.9, 7.0), (0, 7.0)], 'graphit', wo=M, seiten=20, fase=0.2)
        drehteil([(4.5, 6.8), (3.7, h * 0.55), (3.4, h - 2.4), (0, h - 2.4)], 'weiss', wo=M, seiten=20)
        drehteil([(3.6, h - 3.0), (4.3, h - 2.4), (4.3, h), (3.3, h), (3.1, h - 3.4), (0, h - 3.4)], 'graphit', wo=M, seiten=20)
        for z in (h * 0.36, h * 0.62):
            drehteil([(4.35 if z < 20 else 4.0, z - 0.6), (4.45 if z < 20 else 4.1, z), (4.35 if z < 20 else 4.0, z + 0.6)], 'graphit', wo=M, seiten=20, zu=False)
        drehteil([(3.78, h * 0.74), (3.72, h * 0.83)], 'team', wo=M, seiten=20, zu=False)
        for z in range(int(h / 2.2) - 4):                      # Leiter
            quader((0, 4.9 - z * 0.05, 8 + z * 2.2), (1.7, 0.2, 0.25), 'stahl', 0, wo=M, schicht='klein')
        if an():
            reifen(3.75, 0.24, 'licht', wo=M @ Matrix.Translation((0, 0, h - 5.2)), seiten=24, rund=5, schicht='licht')
    schlauch([(-33, 50.6, 4.5), (-31, 50.6, 4.7), (-29, 50.6, 4.5)], 2.0, 'kupfer', seiten=12, unterteilt=3, schicht='klein')
    for x in (-38, -24):
        schlauch([(x, 46.5, 5.0), (x, 44.4, 6.4), (x, 42.8, 6.6), (x, 40.6, 6.6)], 1.8, 'kupfer', seiten=12, unterteilt=4, schicht='klein')


def armsockel():
    for x, y, a in ARME:
        M = lage((x, y, 0), a)
        drehteil([(4.6, 0.2), (4.6, 1.8), (3.9, 2.6), (0, 2.6)], 'weiss', wo=M, seiten=8, fase=0.2)
        bolzen([(3.4 * math.cos(q), 3.4 * math.sin(q), 2.7) for q in (math.tau * i / 8 for i in range(8))], 0.32, wo=M)
        quader((-6.2, 0, 2.2), (4.0, 5.4, 4.0), 'graphit', 0.3, wo=M)
        leuchte((-6.2, 2.75, 2.6), (2.8, 0.2, 0.6), wo=M)
        schlauch([M @ Vector(p) for p in ((-4.2, 1, 3.4), (-3.2, 1, 4.0), (-2.2, 0.6, 3.4), (-1.6, 0.4, 2.6))], 0.4, 'schwarz', seiten=6, unterteilt=3, schicht='klein')
        if not an():                                           # abgeknickter Arm
            zug([((0, 0, 2.5), 1.5, 1.5), ((0.6, 0, 8.0), 1.2, 1.2), ((3.2, 0.6, 10.0), 1.0, 1.0), ((7.4, 1.6, 4.6), 0.8, 0.8), ((9.0, 2.0, 0.8), 0.7, 0.7)], 'weiss', seiten=8, eck=0.6, wo=M)


def arme():
    """Eigenes Modell: Im Spiel arbeiten die Arme schneller, solange ein Fahrzeug gebaut wird."""
    for n, (x, y, a) in enumerate(ARME):
        M = lage((x, y, 0), 0)
        g, o, s = f'DREH{n + 1:02d}', f'ARM{n + 1:02d}', f'KOPF{n + 1:02d}'
        knochen(g, (x, y, 2.6))
        knochen(o, (x, y, 7.0), g)
        knochen(s, (x + 1.0, y, 17.4), o)
        knochen(f'SCHWEISS{n + 1:02d}', (x + 12.6, y, 8.4), s)
        drehteil([(3.3, 2.6), (3.3, 3.8), (2.4, 4.8), (0, 4.8)], 'graphit', wo=M, seiten=18, knochen=g)
        for v in (1, -1):
            quader((0, v * 1.9, 6.4), (3.4, 0.9, 4.6), 'weiss', 0.3, wo=M, knochen=g)
        walze((x, y - 2.8, 7.0), (x, y + 2.8, 7.0), 1.3, 'graphit', seiten=14, knochen=g)
        zug([((0, 0, 6.2), 1.25, 1.5), ((0.2, 0, 9.0), 1.25, 1.35), ((0.7, 0, 14.0), 1.05, 1.1), ((1.0, 0, 18.0), 1.05, 1.1)], 'weiss', seiten=10, eck=0.55, quer=(0, 1, 0), wo=M, knochen=o)
        walze((x - 1.7, y, 8.2), (x - 0.7, y, 15.6), 0.5, 'stahl', seiten=8, knochen=o, schicht='klein')
        quader((0.45, 0, 11.4), (2.75, 2.65, 1.6), 'team', 0.1, wo=M, knochen=o)
        walze((x + 1.0, y - 1.9, 17.4), (x + 1.0, y + 1.9, 17.4), 1.35, 'graphit', seiten=14, knochen=o)
        zug([((-1.4, 0, 18.4), 1.0, 1.2), ((1.0, 0, 17.6), 1.15, 1.2), ((6.0, 0, 15.2), 0.9, 0.95), ((10.8, 0, 12.6), 0.8, 0.85)], 'weiss', seiten=10, eck=0.55, quer=(0, 1, 0), wo=M, knochen=s)
        quader((0, 0, 0), (2.0, 2.15, 2.2), 'graphit', 0.2, wo=M @ Matrix.Translation((5.8, 0, 15.3)) @ Matrix.Rotation(math.radians(27), 4, 'Y'), knochen=s, schicht='klein')
        walze((x + 11.2, y, 13.2), (x + 12.4, y, 9.8), 0.75, 'graphit', 0.5, 10, knochen=s, schicht='klein')
        schlauch([M @ Vector(p) for p in ((2.2, 0.9, 18.4), (5.4, 1.1, 17.8), (8.6, 0.9, 15.6), (11.0, 0.7, 12.8))], 0.28, 'kupfer', seiten=6, unterteilt=4, knochen=s, schicht='klein')
        kugel((x + 12.6, y, 9.2), 0.7, 'licht', 10, 8, knochen=s, schicht='licht')
        quader((0, 0, 0), (0.9, 2.0, 0.5), 'licht', 0, wo=M @ Matrix.Translation((10.2, 0, 13.9)) @ Matrix.Rotation(math.radians(27), 4, 'Y'), knochen=s, schicht='licht')


def arm_animation(bilder=301):
    def q(achse, grad):
        h = math.radians(grad) / 2
        return (0, math.sin(h), 0, math.cos(h)) if achse == 'y' else (0, 0, math.sin(h), math.cos(h))
    K = []
    for n, (_, _, a) in enumerate(ARME):
        t = [math.tau * i / (bilder - 1) + n * 2.1 for i in range(bilder)]
        grund = a * 0.2
        K += [(f'DREH{n + 1:02d}', k.w.ANIM_CHANNEL_Q, [q('z', grund + 26 * math.sin(x) + 8 * math.sin(3 * x)) for x in t]),
              (f'ARM{n + 1:02d}', k.w.ANIM_CHANNEL_Q, [q('y', 14 + 10 * math.sin(2 * x + 0.6)) for x in t]),
              (f'KOPF{n + 1:02d}', k.w.ANIM_CHANNEL_Q, [q('y', 4 + 13 * math.sin(2 * x + 2.4)) for x in t])]
    return bilder, K


def warnlicht():
    for v in (1, -1):
        p = (X1 + 1.2, YM + v * (TOR_B / 2 + 2.6), TOR_H + 2.4)
        n = 'WARN01' if v > 0 else 'WARN02'
        knochen(n, p)
        # Drehleuchte: nur ein Drittel der Haube leuchtet, im Kreisen blinkt sie
        drehteil([(0.0, -1.1), (1.5, -1.1), (1.5, 0.5), (1.0, 1.4), (0.0, 1.6), (0.0, -1.1)], 'licht', wo=lage(p), seiten=8, a0=-65, a1=65, schicht='licht', knochen=n)


def dreher(namen, bilder, runden=1):
    def q(i):
        h = runden * math.tau * i / (bilder - 1) / 2
        return (0, 0, math.sin(h), math.cos(h))
    return bilder, [(n, k.w.ANIM_CHANNEL_Q, [q(i) for i in range(bilder)]) for n in namen]


def ausruestung():
    # Teilelager zwischen Werk und Wall, Tanks an der Seite +y
    for i in range(3):
        a = Vector((-10 + i * 12.5, 51.5, 3.2))
        walze(a, a + Vector((10.0, 0, 0)), 2.3, 'weiss' if i != 1 else 'hell', seiten=18)
        for q in (0, 10.0):
            kugel(tuple(a + Vector((q, 0, 0))), 2.28, 'hell', 14, 8, schicht='klein')
        for q in (2.0, 8.0):
            quader(tuple(a + Vector((q, 0, -1.9))), (0.9, 4.4, 2.6), 'graphit', 0.1, schicht='klein')
        walze(a + Vector((4.4, 0, 0)), a + Vector((5.6, 0, 0)), 2.38, 'gelb+warn', seiten=18, schicht='klein')
    for x, y, g, a in ((36, 41, 4.6, 6), (42.5, 40, 3.8, -16), (38.5, 47, 3.4, 24), (46, 46.6, 4.2, 12), (36, 55, 3.6, 0), (30.5, 41.5, 3.2, 40)):
        teile.kiste(x, y, g, a)
    teile.kiste(36.4, 41.0, 3.2, 28, 4.9)
    # Kanonenrohre und Panzerplatten im Freilager
    for i in range(4):
        walze((13 + (i % 2) * 0.6, 36.6 + i * 1.5, 1.6 + (i % 2) * 1.2), (26, 36.6 + i * 1.5, 1.6 + (i % 2) * 1.2), 0.62, 'stahl', 0.5, 10, schicht='klein')
    for x in (15, 23):
        quader((x, 39.0, 0.8), (1.0, 8.0, 0.9), 'graphit', 0.1, schicht='klein')
    for i in range(4):
        quader((17 + i * 0.4, 46.0, 0.8 + i * 0.75), (11, 5.4, 0.55), 'hell' if i % 2 else 'graphit', 0.08, wo=None, schicht='klein')


def baue(schaden, schnee):
    k.neu(schaden, schnee)
    for n, (x, y) in DOCK.items():
        knochen(n, (x, y, 0.26))
    basis()
    halle()
    werk()
    armsockel()
    ausruestung()
    if schaden == 2:
        k.truemmer((8, 50, 0, 34), 26, 0.4, gross=3.0)
        k.truemmer((-14, 4, YM - 14, YM + 14), 22, 0.4, seed=5, gross=3.2)
        k.truemmer((-40, 2, 2, 38), 24, 17.4, seed=8, gross=2.8)
    for n, p in dict(DAMPF01=(-38, 50.6, 45), DAMPF02=(-24, 50.6, 45), SMOKE01=(-10, YM + 4, 36), SMOKE02=(-12, 30, 18), SMOKE03=(20, YM - 6, 36), FIRE01=(-6, YM, 28), FIRE02=(8, 22, 4),
                     SPARK01=(33, YM + 19, 24), SPARK02=(-16, -7, 16)).items():
        knochen(n, p)


if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:]
    neben = dict(tor=('JGMWAFT', lambda: teile.rolltor(TOR_X, YM, TOR_B, TOR_H, 6), lambda: teile.rolltor_animation(TOR_H, 6, ganz=True), k.LILA),
                 arme=('JGMWAFK', arme, arm_animation, k.LILA), warnlicht=('JGMWAFW', warnlicht, lambda: dreher(('WARN01', 'WARN02'), 31), (255, 150, 20)))
    if arg[1] in neben:
        name, bau, bewegung, licht = neben[arg[1]]
        os.makedirs(arg[0], exist_ok=True)
        k.neu()
        bau()
        k.schreibe(name, arg[0], name, name + 'g', int(arg[2]) if len(arg) > 2 else 512, int(arg[3]) if len(arg) > 3 else 32, bewegung(), licht)
        if len(arg) > 4:
            k.schau(arg[4], name, name + 'g', arg[0], abstand=130, winkel=45, neig=30, hoehe=10)
    else:
        k.haupt('JGMWAF', baue, lambda: dreher([f'FAN{i:02d}' for i in range(1, 5)], 61), dict(abstand=265, winkel=45, neig=38, hoehe=12))
