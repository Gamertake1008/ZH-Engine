"""Die Gebaeude des Superwaffengenerals im eigenen Look: Panzerfestung in Wuestensand mit Beschleunigerspulen. Baukasten von General Mercer.

  blender -b --factory-startup -P festung.py -- <feuerbasis|...> <Ordner> <Zustand 0|1|2> <Schnee 0|1> [groesse] [proben] [schaubild.png]

Gemeinsame Merkmale: Betonplatten und Schuettkoerbe, kantige Panzerung in Sand, dunkler Stahl, viel echtes Militaergeraet,
nur wenige schmale Lichter in Spielerfarbe, Felder in Hausfarbe. Farben und Hilfen aus stellungen.py.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stellungen import *  # noqa: E402,F401,F403
import bmesh  # noqa: E402
import fahrwerk as f  # noqa: E402
from feinheit import schrift  # noqa: E402
from stellungen import QUER, RZ, Matrix, Satz, Vector, an, auf, drehteil, ende, fundament, hin, k, knochen, kugel, lage, leuchte, prisma, quader, saecke, seite, walze  # noqa: E402


# Dreifach gross gebaut und beim Schreiben verkleinert: So werden Kanten, Fugen, Nieten und Schmutz so fein wie an den Fahrzeugen.
FEIN = 3.0


def sandhaufen(M, b, t, h, saat, n=7, rau=0.35):
    """Unregelmaessige Sandflaeche b x t: in der Mitte h hoch, am Rand auslaufend."""
    R = random.Random(saat)
    bm = bmesh.new()
    P = [[bm.verts.new(M @ Vector(((i / n - 0.5) * b, (j / n - 0.5) * t, (h * (1 - (2 * i / n - 1) ** 2) * (1 - (2 * j / n - 1) ** 2) + R.uniform(-rau, rau)) if 0 < i < n and 0 < j < n else -0.3)))
          for j in range(n + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(n):
            bm.faces.new((P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]))
    return k.teil(bm, 'sack', fase=0, schicht='klein')


def schuettkorb(x, y, dreh, n, hoch=12.0, tief=10.0, saat=0):
    """Reihe aus n Schuettkoerben (Drahtgeflecht, mit Sand gefuellt), laengs x."""
    R = random.Random(saat)
    M = lage((x, y, 1.6), dreh)
    S = Satz(schicht='klein', wo=M)
    for i in range(n):
        if not an() and R.random() < 0.28:
            continue
        X, h = (i - (n - 1) / 2) * 10.2, hoch + R.uniform(-0.6, 0.5)
        quader((X, R.uniform(-0.3, 0.3), h / 2), (9.9, tief, h), 'sack', 0.9, wo=M)
        sandhaufen(M @ lage((X, 0, h)), 9.4, tief - 0.6, 0.9, saat * 10 + i)
        for v in (1, -1):                                       # Geflecht nur als Draht, ohne dunklen Grund
            for j in range(5):
                S.kasten(hin(X - 4.4 + j * 2.2, v * (tief / 2 + 0.08), h / 2), (0.16, 0.16, h), 'stahl')
            for j in range(5):
                S.kasten(hin(X, v * (tief / 2 + 0.08), 1.0 + j * (h - 1.4) / 4), (9.8, 0.16, 0.16), 'stahl')
        for w in (1, -1):
            S.kasten(hin(X + w * 4.95, tief / 2 + 0.1, h / 2), (0.3, 0.3, h + 0.6), 'graphit')
    S.fertig()


def granaten(M, nx, ny, saat=0):
    """Palette mit stehenden Granaten."""
    R = random.Random(saat)
    for v in (-1, 0, 1):
        quader((0, v * (ny * 1.3), 0.5), (nx * 3.0 + 1.0, 1.0, 1.0), 'holz', 0.05, wo=M, schicht='klein')
    quader((0, 0, 1.2), (nx * 3.0 + 1.4, ny * 3.0 + 1.0, 0.5), 'holz', 0.05, wo=M, schicht='klein')
    for i in range(nx):
        for j in range(ny):
            if R.random() < 0.12:
                continue
            G = M @ lage(((i - (nx - 1) / 2) * 3.0, (j - (ny - 1) / 2) * 3.0, 1.4))
            drehteil([(1.15, 0), (1.25, 0.4), (1.25, 4.6), (0.9, 6.6), (0.35, 8.0), (0, 8.2)], 'plane', wo=G, seiten=10, schicht='klein')
            drehteil([(1.30, 4.0), (1.30, 4.5)], 'gelb', wo=G, seiten=10, zu=False, schicht='klein')


# ---------------------------------------------------------------- Feuerbasis: Marinegeschuetz in Schuettkorb-Stellung, vier Kampfstaende
FLACH = 0.76
STAND = 51.0                     # Mitte der Kampfstaende (Bauweite); Soldaten stehen auf STATION01..04 am Boden hinter den Koerben


def feuerbasis(schaden=0, schnee=0):
    k.neu(schaden, schnee)
    R = random.Random(11)
    S = Satz(schicht='klein')
    # Boden: Betonplatten mit Fugen, leicht versetzt, Rand aus festgefahrenem Sand
    quader((0, 0, 0.3), (158, 158, 0.6), 'sack', 0.3)
    for i in range(4):
        for j in range(4):
            if not an() and (i, j) in ((0, 2), (3, 1)):
                continue
            quader(((i - 1.5) * 38, (j - 1.5) * 38, 0.9 + R.uniform(-0.15, 0.15)), (37.3, 37.3, 1.4), 'beton', 0.25, wo=lage(dreh=R.uniform(-0.4, 0.4)))
    # Wall: Ecken geschlossen, in der Mitte jeder Seite eine Luecke mit Betonsperre
    for a in range(4):
        F = lage(dreh=a * 90)
        for v in (1, -1):
            p = F @ Vector((71.5, v * 46.0, 0))
            schuettkorb(p.x, p.y, a * 90 + 90, 5, 12.0, 10.0, a * 2 + (v > 0))
            sandhaufen(F @ lage((80, v * 46, 0.4)), 10, 62, 4.2, a * 2 + (v > 0) + 50, 9, 0.7)       # angewehter Sand aussen
            for i in range(9):                                  # Sandsaecke auf der Krone: Laeufer im Verband
                if R.random() < 0.8:
                    quader((0, 0, 0), (5.6, 3.0, 1.5), 'sack', 0.62, wo=F @ lage((71.5 + R.uniform(-0.4, 0.4), v * (25 + (i % 5) * 5.7 + (2.8 if i > 4 else 0)), 14.6 + (1.4 if i > 4 else 0)), 90 + R.uniform(-9, 9)), schicht='klein')
        # Betonsperre, quer versetzt in der Luecke
        if a != 2:
            seite([(-2.8, 0), (2.8, 0), (2.2, 1.6), (0.9, 3.0), (0.7, 7.0), (-0.7, 7.0), (-0.9, 3.0), (-2.2, 1.6)], -7.5, 7.5, 'beton', 0.15, wo=F @ lage((66, 9 if a % 2 else -9, 1.6), R.uniform(-5, 5)))
    # Kampfstaende: Bohlenrost, Munition, Geraet
    for i, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, -1), (-1, 1))):
        knochen(f'STATION{i + 1:02d}', (sx * STAND, sy * STAND, 2.6))
        F = lage((sx * STAND, sy * STAND, 1.6), math.degrees(math.atan2(sy, sx)) - 45)
        for j in range(7):
            quader((0, (j - 3) * 3.3, 0.6), (22, 2.9, 0.7), 'holz', 0.08, wo=F @ lage(dreh=R.uniform(-1, 1)), schicht='klein')
        S.kiste(F @ hin(-9.5, 11.5, 1.0, dreh=8), (7.5, 4.0, 3.4), 'plane')
        S.kiste(F @ hin(-9.0, 11.2, 4.5, dreh=-5), (6.5, 3.6, 2.8), 'plane') if i % 2 else S.kanister(F @ hin(-3.0, 12.4, 1.0))
        S.kiste(F @ hin(11.6, -9.0, 1.0, dreh=84), (7.0, 3.6, 3.0), 'hell')
    # Nachschub zwischen Geschuetz und Wall
    granaten(lage((-50, 14, 1.6), 4), 5, 3, 1)
    granaten(lage((-50, -14, 1.6), -7), 4, 3, 2)
    granaten(lage((14, 54, 1.6), 92), 3, 4, 3)
    S.plane(hin(-12, 56, 3.4, dreh=6), 18, 2.0, 'plane', 3, 4)
    for x, y, d in ((-15, -56, 3), (-4, -57, -6), (6, -55, 12)):
        S.kiste(hin(x, y, 1.6, dreh=d), (9.0, 6.0, 5.0), 'plane')
    S.kiste(hin(-10, -56, 6.6, dreh=-4), (9.0, 5.6, 4.4), 'plane')
    # Stromaggregat mit Auspuff, Kabel zum Geschuetz
    G = lage((50, 13, 1.6), 90)
    quader((0, 0, 5.4), (19, 9.0, 8.6), 'hell', 0.25, wo=G)
    quader((0, 0, 0.7), (21, 10.0, 1.2), 'graphit', 0.12, wo=G)
    for v in (1, -1):
        S.gitter(G @ auf((-3.6, v * 4.52, 5.6), (0, v, 0), (1, 0, 0)), 8.0, 5.6, 9, 'stahl')
        S.deckel(G @ auf((5.0, v * 4.52, 5.4), (0, v, 0), (1, 0, 0)), 6.0, 6.0, 'hell')
    S.rohr([G @ Vector(p) for p in ((-6, 2, 9.6), (-6, 2, 14.4), (-8, 2, 15.6))], 0.6, 'stahl', 10, 3)
    for y in (0, 2.0, 4.0):
        S.seil([(45, 8 + y, 2.4), (38, 4 + y * 1.6, 1.9), (31, 6 + y * 2.0, 1.9), (24, 3 + y, 2.6)], 0.42, 'gummi')
    # Unterbau des Geschuetzes: Stahlring mit Schrauben, Laufkranz
    drehteil([(33, 1.6), (33, 3.4), (31.6, 4.0), (0, 4.0)], 'graphit', seiten=48, fase=0.15)
    drehteil([(28.5, 4.0), (27.5, 9.6), (26.6, 10.4), (0, 10.4)], 'hell', seiten=16, fase=0.2)
    for i in range(24):
        S.bolzen(lage(dreh=i * 15) @ hin(31.0, 0, 4.0), 0.55)
    for i in range(8):
        F = lage(dreh=i * 45 + 11.25)
        S.deckel(F @ auf((28.2, 0, 6.8), (0.98, 0, 0.17), (0, 1, 0)), 6.4, 3.8, 'hell') if i % 2 else S.gitter(F @ auf((28.0, 0, 6.8), (0.98, 0, 0.17), (0, 1, 0)), 7.0, 3.4, 8, 'stahl')
    H = Vector((3.0, 0, 13.4 + 27.0 * FLACH))
    knochen('TURRET01', (0, 0, 10.4))
    knochen('TURRETEL', H, 'TURRET01')
    knochen('BARREL01', (34, 0, H.z), 'TURRETEL')
    knochen('WEAPONA01', (127, 0, H.z), 'BARREL01')
    T, E, B = dict(knochen='TURRET01'), dict(knochen='TURRETEL'), dict(knochen='BARREL01')
    anfang = len(k.TEILE)
    P = Satz('TURRET01')
    drehteil([(26.4, 10.6), (26.4, 12.6), (25.4, 13.2), (0, 13.2)], 'graphit', seiten=40, fase=0.1, **T)
    # Turm: kantige, flache Panzerung, vorn weit vorgezogen, Heck als Munitionskasten
    f.rumpf([(32, 14.0, 15.5), (36, 21.0, 14.6), (15, 54.0, 11.4), (-12, 57.0, 11.8), (-27, 50.0, 13.4), (-31, 38.0, 15.6), (-28, 14.0, 17.0)], 'weiss', 0.25, **T)
    f.rumpf([(24, 13.4, 19.6), (25, 19.0, 19.2), (12, 32.0, 17.4), (-24, 32.0, 18.6), (-26, 13.4, 20.4)], 'weiss', 0.22, **T)
    f.rumpf([(-26, 17.0, 13.6), (-26, 40.0, 12.4), (-41, 38.0, 11.0), (-43, 34.0, 11.4), (-43, 21.0, 12.0), (-39, 17.0, 12.6)], 'hell', 0.22, **T)
    for v in (1, -1):
        q = Vector((0, v, 0))
        A = auf((-7.0, v * 19.4, 23.4), (0, v * 0.99, 0.10), (1, 0, 0))
        P.panzerplatte(A @ hin(-8.0, 0, 0), [(-7.6, -6.2), (7.6, -6.2), (7.6, 6.2), (-7.6, 6.2)], 0.7, 'hell', 2.2, r=0.18)
        P.panzerplatte(A @ hin(9.0, -0.6, 0), [(-8.0, -5.6), (8.6, -5.6), (5.0, 5.6), (-8.0, 5.6)], 0.7, 'team', 2.2, r=0.18)
        P.gitter(auf((-20.0, v * 13.6, 42.0), (0, v * 0.99, 0.12), (1, 0, 0)), 9.0, 7.0, 10, 'stahl')
        P.nebel(auf((17.0, v * 15.8, 33.4), (0.45, v * 0.75, 0.5), (0, 0, 1)), 6, 2)
        P.leitung([(-24, v * 14.0, 49.0), (-10, v * 13.0, 53.4), (6, v * 12.6, 52.0), (14, v * 12.4, 47.0)], 0.32, 'stahl')
        for i in range(4):                                      # Steigbuegel
            P.griff(auf((-22.6 + 0.4 * i, v * (17.4 - i * 0.9), 33.5 + i * 4.4), (0, v, 0.1), (1, 0, 0)), 3.6)
        P.seil([(-24, v * 20.4, 15.4), (-14, v * 20.9, 14.6), (0, v * 20.8, 14.6), (14, v * 20.0, 15.6)], 0.42, 'stahl')
        # Kondensatoren im offenen Schacht hinten: nur ein schmaler Lichtspalt zeigt die Energiewaffe
        for i in range(3):
            walze((-29.5 - i * 4.4, v * 9.4, 40.0), (-29.5 - i * 4.4, v * 9.4, 46.5), 1.7, 'graphit', seiten=14, schicht='klein', **T)
            if an():
                drehteil([(1.76, 0), (1.76, 0.5)], 'licht', wo=lage((-29.5 - i * 4.4, v * 9.4, 44.4)), seiten=14, zu=False, schicht='licht', **T)
            P.rohr([(-29.5 - i * 4.4, v * 9.4, 46.5), (-29.5 - i * 4.4, v * 8.6, 48.0), (-26.4, v * 6.0, 48.0)], 0.3, 'kupfer', 7, 2)
    P.luke(hin(-10.0, 5.2, 57.0, kipp=0), 3.6, 'hell', 6)
    P.luke(hin(-10.0, -5.6, 57.0), 3.0, 'hell')
    P.spiegel(hin(6.0, -7.0, 55.4), 'graphit', 2.6)
    P.mg(hin(2.0, 6.0, 60.4) @ Matrix.Rotation(math.radians(-6), 4, 'Y'), 13)
    P.rohr([(1.0, 6.0, 56.0), (1.0, 6.0, 60.0)], 0.6, 'graphit', 10)
    P.antenne(hin(-22.0, 9.6, 52.6), 34)
    P.antenne(hin(-22.0, -9.6, 52.6), 26)
    P.kiste(hin(-36.0, 0, 39.4, dreh=90), (11.0, 6.4, 5.0), 'plane')
    P.plane(hin(-44.6, 0, 27.0, dreh=90), 20, 1.9, 'plane', 3, 7)
    P.gitter(auf((-43.3, 0, 27.0), (-1, 0, 0), (0, 1, 0)), 14, 8, 11, 'stahl')
    P.axt(auf((-16.0, 18.9, 30.2), (0, 0.99, 0.12), (1, 0, 0)))
    P.kanister(hin(-34.0, 12.4, 17.6))
    P.kanister(hin(-34.0, -12.4, 17.6))
    schrift('07', auf((-14.0, 19.3, 27.4), (0, 0.99, 0.10), (-1, 0, 0)), 4.6, 'schwarz', 'TURRET01')
    P.fertig()
    # Alles am Turm auf FLACH der Hoehe druecken: in voller Hoehe wirkt er wie ein Klotz
    D = lage((0, 0, 13.4)) @ Matrix.Diagonal((1, 1, FLACH, 1)) @ lage((0, 0, -13.4))
    for o, _, _ in k.TEILE[anfang:]:
        o.data.transform(o.matrix_world.inverted() @ D @ o.matrix_world)
    # Wiege und Rohr: schlank und lang, Waermeschutz mit Schellen, Rauchabsauger, geschlitzte Muendungsbremse
    Q = Satz('TURRETEL')
    f.rumpf([(20, H.z - 7.0, 6.0), (39, H.z - 5.4, 5.2), (43, H.z - 2.0, 4.8), (43, H.z + 3.0, 4.6), (37, H.z + 6.4, 5.0), (18, H.z + 8.4, 6.0)], 'hell', 0.22, **E)
    for w in (1, -1):
        walze((26, w * 3.0, H.z + 9.4), (52, w * 3.0, H.z + 9.4), 1.35, 'graphit', seiten=14, schicht='klein', **E)
        walze((52, w * 3.0, H.z + 9.4), (62, w * 3.0, H.z + 9.4), 0.7, 'stahl', seiten=12, schicht='klein', **B)
        Q.reihe((22, w * 5.9, H.z + 2.0), (40, w * 5.1, H.z + 1.4), 7, (0, w, 0), 0.34)
    Q.kasten(hin(50.0, 0, H.z + 9.4), (1.6, 9.4, 3.4), 'graphit', 0.15)
    Q.fertig()
    W = Matrix.Translation((36, 0, H.z)) @ (Matrix() if an() else Matrix.Rotation(math.radians(5), 4, 'Y')) @ QUER @ Matrix.Diagonal((0.80, 0.80, 1, 1))
    drehteil([(4.0, 0), (4.0, 10), (3.5, 11), (3.4, 34), (4.4, 35), (4.4, 45), (3.1, 46.5), (2.6, 78), (2.6, 80), (1.3, 80), (1.3, 70)], 'graphit', wo=W, seiten=24, fase=0.05, **B)
    drehteil([(3.4, 80), (4.0, 81), (4.0, 90), (3.4, 91), (1.6, 91), (1.6, 80)], 'graphit', wo=W, seiten=16, fase=0.08, **B)
    for x in (82.2, 84.8, 87.4):
        for w in (1, -1):
            quader((0, w * 3.7, x), (3.6, 1.2, 1.3), 'schwarz', 0.05, wo=W, schicht='klein', **B)
    for x in (13, 19, 25, 31, 52, 60, 68):
        r = 3.9 if x < 35 else 3.3
        drehteil([(r, x), (r, x + 0.7)], 'stahl', wo=W, seiten=20, zu=False, schicht='klein', **B)
    drehteil([(3.02, 71.5), (2.98, 75.0)], 'team', wo=W, seiten=20, zu=False, schicht='klein', **B)
    drehteil([(6.4, 44.5), (6.4, 47.0), (3.0, 47.0), (3.0, 44.5), (6.4, 44.5)], 'graphit', wo=W, seiten=6, fase=0.12, **B)
    if an():
        drehteil([(4.46, 41.8), (4.46, 42.5)], 'licht', wo=W, seiten=24, zu=False, schicht='licht', **B)
    S.fertig()
    ende(44, (-46, 46), 44)


SICHT = dict(abstand=300, winkel=35, neig=36, hoehe=20)
BAU = dict(feuerbasis=('JGXFBS', feuerbasis, None, SICHT))

if __name__ == '__main__':
    kurz, bau, bewegung, sicht = BAU[sys.argv.pop(sys.argv.index('--') + 1)]
    f.haupt(kurz, bau, bewegung, sicht, mass=1 / FEIN)
