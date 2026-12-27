"""Die Gebaeude des Superwaffengenerals im eigenen Look: Panzerfestung in Wuestensand mit Beschleunigerspulen. Baukasten von General Mercer.

  blender -b --factory-startup -P festung.py -- <feuerbasis|...> <Ordner> <Zustand 0|1|2> <Schnee 0|1> [groesse] [proben] [schaubild.png]

Gemeinsame Merkmale: Betonplatten und Schuettkoerbe, kantige Panzerung in Sand, dunkler Stahl, viel echtes Militaergeraet,
nur wenige schmale Lichter in Spielerfarbe, Felder in Hausfarbe. Farben und Hilfen aus stellungen.py.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import festung2  # noqa: E402
from lager import *  # noqa: E402,F401,F403
from lager import QUER, Matrix, Satz, Vector, abspann, aggregat, bogen, drehluefter, zelt, an, auf, block, boden, container, dach, dreher, drehteil, ende, f, faesser, fassade, flutlicht, gittermast, granaten, haus, hin, k, klima, knochen, kugel, lage, leuchte, luefter, math, quader, random, rohrleitung, rolltor, rolltor_animation, schrift, schuettkorb, sandhaufen, seite, sperre, tarnnetz, walze, wall, wand  # noqa: E402


FEIN = 3.0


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


# ---------------------------------------------------------------- Kommandozentrale: gestufte Zitadelle, Hangar fuer Bulldozer, Radar
GROB = 2.5
SPUR, TOR_X, TOR_B, TOR_H = 86.0, 8.5, 65.0, 36.0          # Bulldozer entstehen im Hangar und fahren nach +x hinaus


def zentrale(schaden=0, schnee=0):
    k.neu(schaden, schnee)
    S = Satz(schicht='klein')
    boden(298, 346, 42)
    wall([(-144, 168), (144, 168)], saat=1)
    wall([(144, 160), (144, 128)], saat=2)
    wall([(144, 40), (144, -160)], saat=3)
    wall([(144, -168), (-144, -168)], saat=4)
    wall([(-144, -160), (-144, 160)], saat=5)
    for y in (50, 122):                                         # Fahrspur
        for i in range(8):
            quader((26 + i * 15, y, 1.05), (13, 2.4, 0.3), 'gelb+warn', 0, schicht='klein')
    sperre(139, 46, 78)
    sperre(139, 126, 100)
    # Hangar: schwere Betonschale mit Rippen, seitlich angeschuettet
    x0, x1 = -122.0, 14.0
    for v in (1, -1):
        block(x0, x1 - 2, *sorted((SPUR + v * 33.5, SPUR + v * 46)), 0.8, 27, 'beton', 1.5)
        fassade(wand((x0 / 2 + x1 / 2, SPUR + v * 46, 0.8), 90 * v, 3), 128, 25, 40 + v, 'luft kasten team rohr leer')
    n = 6
    for i in range(n):
        a, b = x0 + i * (x1 - x0) / n, x0 + (i + 1) * (x1 - x0) / n
        if not an() and i in (2, 3):
            continue
        bogen(lage(((a + b) / 2, SPUR, 26)), b - a - 1, 43, 0.62, 5, 'weiss' if i % 2 else 'hell', fase=0.3)
        bogen(lage((b - 1, SPUR, 26)), 4, 44.4, 0.62, 3, 'graphit', fase=0.2, schicht='klein')
    for i in (0, 3, 5):
        klima(lage((x0 + 12 + i * 22, SPUR, 51.4), 90 * (i % 2)), (15, 12, 7), S)
    quader((x0 + 3, SPUR, 20), (4, 72, 39), 'beton', 0.3)
    W = Matrix.Translation((x1 - 5, SPUR, 26)) @ Matrix.Diagonal((1, 1, 0.62, 1)) @ Matrix.Rotation(math.radians(90), 4, 'Y')
    drehteil([(0, -2), (41, -2), (41, 2), (0, 2), (0, -2)], 'hell', wo=W, seiten=14, a0=90, a1=270)
    quader((x1 - 3, SPUR, 40.5), (9, 76, 6), 'graphit', 0.4)
    quader((x1 + 1.6, SPUR, 40.5), (0.5, 64, 3.2), 'gelb+warn', 0, schicht='klein')
    for v in (1, -1):
        block(x1 - 10, x1 + 8, *sorted((SPUR + v * 33.5, SPUR + v * 47)), 0.8, 38, 'weiss', 1.6)
        fassade(wand((x1 + 8, SPUR + v * 40.2, 0.8), 0, 2.4), 10, 36, 3, 'team')
        leuchte((x1 + 7.6, SPUR + v * 34.6, 22), (0.6, 0.8, 22))
        for i in range(3):
            S.kiste(hin(x0 + 14 + i * 13, SPUR + v * 27, 1.0), (10, 7, 6), 'plane')
    schrift('HQ 01', wand((x1 - 2.8, SPUR, 47.4), 0), 7, 'schwarz')
    # Zitadelle: Sockelgeschoss, Fuehrungsgeschoss, Bruecke mit Fensterband
    haus(-128, 34, -136, 32, 0.8, 40, 7, ein=7)
    dach(-116, 24, -124, -98, 41, 3, 0.9)
    dach(4, 26, -96, 20, 41, 5, 0.9)
    haus(-112, 0, -92, 22, 40, 30, 9, 'weiss', 5, arten='luft tafel kasten team rohr')
    bz = 70 if an() else 63
    K = Matrix() if an() else lage((-56, -34, 70)) @ Matrix.Rotation(math.radians(9), 4, 'Y') @ Matrix.Rotation(math.radians(-6), 4, 'X') @ lage((-56, -34, 70)).inverted() @ lage((0, 0, -5))
    anfang = len(k.TEILE)
    block(-100, -12, -80, 10, bz, 5, 'graphit', -5)
    block(-104, -8, -84, 14, bz + 5, 13, 'glas', 5, schicht='klein')
    for g, m, b in ((0, (-8, -35), 98), (90, (-56, 14), 96), (180, (-104, -35), 98), (270, (-56, -84), 96)):
        F = wand((*m, bz + 5), g, 21)
        for i in range(11):
            quader(((i - 5) * (b - 8) / 10.4, 7, 0.4), (1.6, 14, 1.6), 'hell', 0.15, wo=F, schicht='klein')
        quader((0, 1.4, 0.5), (b - 3, 2.8, 2.0), 'hell', 0.2, wo=F, schicht='klein')
    block(-103, -9, -83, 13, bz + 18, 7, 'weiss', 6)
    for g, m in ((0, (-9.4, -35)), (90, (-56, 12.6))):
        quader((0, 2.6, 0.5), (34, 3.4, 0.8), 'team', 0.15, wo=wand((*m, bz + 18), g, 40))
    for o, _, _ in k.TEILE[anfang:]:
        o.data.transform(o.matrix_world.inverted() @ K @ o.matrix_world)
    z = bz + 25
    if an():
        dach(-94, -18, -74, 4, z, 11, 0.7, 24, lambda x, y: math.hypot(x + 56, y + 34) < 24)
        for x, y, h in ((-92, -72, 34), (-92, -4, 26), (-22, -72, 30)):
            S.antenne(hin(x, y, z), h)
    # Radar: Drehgestell mit zwei Phasenflaechen
    R0 = Vector((-56, -34, z + 14))
    knochen('RADAR', R0) if an() else None
    q = dict(knochen='RADAR') if an() else {}
    drehteil([(14, z), (13, z + 5), (8, z + 7), (8, z + 13), (0, z + 13)], 'hell', wo=lage((R0.x, R0.y, 0)), seiten=12, fase=0.25)
    W = lage(tuple(R0)) if an() else lage(tuple(R0 + Vector((6, 0, -8)))) @ Matrix.Rotation(math.radians(48), 4, 'Y')
    D = Satz('RADAR' if an() else 'ROOTTRANSFORM', 'klein')
    drehteil([(9, 0), (9, 3), (5, 5), (0, 5)], 'graphit', wo=W, seiten=18, **q)
    for g in (0, 180):
        P = W @ wand(((7, -7)[g > 0], 0, 14), g, 14)
        quader((0, 0, 0), (52, 26, 5), 'weiss', 0.5, wo=P, **q)
        D.maschen(P @ hin(0, 0, 2.5), 46, 21, 3.8, 'hell', 0.16)
        for x in (-18, 18):
            D.rohr([P @ Vector((x, -4, -2)), W @ Vector((0, x * 0.35, 3))], 0.9, 'stahl', 8)
    D.fertig()
    # Haupteingang: Panzertor mit Vordach und Treppe
    E = wand((33, -50, 0.8), 0, 0)
    quader((0, 12, 3), (44, 24, 12), 'hell', 0.5, wo=E)
    quader((0, 25.4, 6), (50, 2.6, 22), 'graphit', 0.35, wo=E)
    for v in (1, -1):
        S.tuer(E @ hin(v * 6.2, 10.6, 9.2), 12, 19, 'hell', glas=False)
        quader((v * 18, 11, 9.3), (6, 14, 0.9), 'team', 0.15, wo=E)
        S.rohr([E @ Vector((v * 22, 0.5, 15.6)), E @ Vector((v * 22, 24.4, 15.6))], 0.8, 'stahl', 9)
    leuchte((0, 22.6, 9.3), (22, 0.7, 0.6), wo=E)
    # Grosse Richtantenne vorn, Bock mit Gegengewicht
    M = lage((92, -112, 0.8))
    drehteil([(30, 0), (29, 4), (0, 4)], 'beton', wo=M, seiten=8, fase=0.3)
    drehteil([(17, 4), (15, 12), (11, 15), (0, 15)], 'hell', wo=M, seiten=16, fase=0.25)
    T = M @ lage((0, 0, 14), 35)
    for v in (1, -1):
        seite([(-9, 0), (9, 0), (4, 22), (-4, 22)], *sorted((v * 9, v * 13)), 'weiss', 0.4, wo=T)
        walze(T @ Vector((0, v * 7, 19)), T @ Vector((0, v * 14.4, 19)), 3.2, 'graphit', seiten=16)
    B = T @ lage((0, 0, 19)) @ Matrix.Rotation(math.radians(40 if an() else 104), 4, 'Y')
    P = [(r, 7 + r * r / 62.0) for r in (0.6, 6, 12, 18, 24, 29, 33)]
    drehteil(P + [(r, h - 1.0) for r, h in reversed(P)] + [P[0]], 'hell', wo=B, seiten=30)
    A = Satz(schicht='klein', wo=B)
    for i in range(15):
        c, s = math.cos(math.tau * i / 15), math.sin(math.tau * i / 15)
        A.rohr([(r * c, r * s, h - 1.6) for r, h in P[1:]], 0.45, 'stahl', 5)
        if i % 5 == 0:
            A.rohr([(24 * c, 24 * s, P[4][1]), (2 * c, 2 * s, 36)], 0.45, 'stahl', 6)
    for r, h in P[2::2]:
        A.rohr([(r * math.cos(math.tau * i / 24), r * math.sin(math.tau * i / 24), h - 1.4) for i in range(25)], 0.35, 'stahl', 5)
    A.dreh(Matrix(), [(1.6, 32), (3.2, 34), (3.2, 39), (0, 40)], 'graphit', 14)
    A.dreh(Matrix(), [(8, -8), (8, 5), (5, 8), (0, 8)], 'graphit', 14)
    A.fertig()
    drehteil([(33.2, P[-1][1] - 1.6), (33.2, P[-1][1] + 0.3)], 'team', wo=B, seiten=30, zu=False)
    # Hubschrauberplatz
    M = lage((94, -8, 0.9))
    drehteil([(36, 0), (36, 0.8), (0, 0.8)], 'graphit', wo=M, seiten=8)
    drehteil([(27, 0.9), (30, 0.9)], 'weiss', wo=M, seiten=36, zu=False, schicht='klein')
    for p, g in (((0, 11), (28, 5)), ((0, -11), (28, 5)), ((0, 0), (5, 18))):
        quader((*p, 0.95), (*g, 0.3), 'weiss', 0, wo=M, schicht='klein')
    # Hof: Container unter Tarnnetz, Strom, Faesser, Mast, Flutlicht
    container(lage((-98, 149, 0.8), 2), 'hell')
    container(lage((-48, 150, 0.8), -1), 'plane')
    container(lage((-74, 149, 18.4), 1), 'hell') if an() else None
    tarnnetz([(-126, 160), (-18, 160), (-18, 136), (-126, 136)], 48, 3)
    aggregat(lage((22, 150, 0.8)))
    aggregat(lage((54, 150, 0.8), 3))
    faesser(lage((84, 144, 0.9), 10), 8, 2)
    faesser(lage((48, -146, 0.9), -5), 6, 4)
    for x, y, d in ((104, 150, 8), (116, 147, -10), (52, 34, 14), (64, 38, -4)):
        S.kiste(hin(x, y, 0.9, dreh=d), (10, 7, 6), 'plane')
    h = gittermast(-132, -150, 118, 11)
    if an():
        for z_, r in ((104, 5), (86, 6)):
            drehteil([(r, 0), (r, 2.6), (r * 0.6, 4), (0, 4)], 'hell', wo=lage((-132, -150, z_)) @ Matrix.Translation((7, 0, 0)) @ Matrix.Rotation(math.radians(90), 4, 'Y'), seiten=18)
        S.antenne(hin(-132, -150, h), 16)
    flutlicht(132, 146, -150)
    flutlicht(132, -156, 135)
    for y in (2.0, 5.0):
        S.seil([(20, 144 - y, 1.4), (2, 138 - y, 1.2), (-20, 134, 1.2)], 0.6, 'gummi')
    S.fertig()
    abspann((-130, 130, -150, 50), 60, dict(SMOKE01=(-40, 0, 72), SMOKE02=(-60, 86, 54), SMOKE03=(-90, -90, 60), FIRE01=(20, -110, 44), FIRE02=(-54, 86, 40), SPARK01=(16, 60, 40), SPARK02=(-50, -30, 96)))


def zentrale_tor():
    rolltor(TOR_X, SPUR, TOR_B, TOR_H, 5)


# ---------------------------------------------------------------- Kraftwerk: Reaktorkuppel, Maschinenhaus, drei Kuehlzellen
def kraftwerk(schaden=0, schnee=0):
    k.neu(schaden, schnee)
    knochen('STAEBE', (0, 0, 0))                                 # eigener Knochen, zuerst: am Hauptknochen blendet das Spiel sonst alles mit aus
    S = Satz(schicht='klein')
    boden(132, 180, 33)
    # Kuehlzellen hinten: Lamellenwaende, obenauf Luefterhauben
    for i, x in enumerate((-43, 0, 43)):
        y = 56
        kaputt = not an() and i == 1
        h = 46 if not kaputt else 28
        block(x - 19.5, x + 19.5, y - 27, y + 27, 0.8, 9, 'beton', 0.6)
        block(x - 18.5, x + 18.5, y - 26, y + 26, 9.8, h - 9, 'weiss' if i != 1 else 'hell', 1.5)
        for g, m, b in ((90, (x, y + 26), 37), (270, (x, y - 26), 37), *(((0, (x + 18.5, y), 52),) if i == 2 else ((180, (x - 18.5, y), 52),) if i == 0 else ())):
            F = wand((*m, 9.8), g, 1.8 if h > 40 else 4)
            for j in range(6):                                  # schraege Zuluftlamellen
                quader((0, 3 + j * 3.0, 0.6), (b - 6, 0.5, 3.4), 'graphit', 0.08, wo=F @ Matrix.Translation((0, 0, 0)), schicht='klein')
            quader((0, 28, 0.4), (b - 8, 9, 0.9), 'team' if g == 270 and i != 1 else 'hell', 0.2, wo=F) if not kaputt else None
            for v in (1, -1):
                quader((v * (b / 2 - 2.6), h / 2 - 5, 0.5), (3.0, h - 11, 1.8), 'hell', 0.25, wo=F)
        if kaputt:
            continue
        quader((x, y, h + 1.0), (37, 51, 1.6), 'graphit', 0.2)
        drehteil([(17.6, h + 1.6), (15.4, h + 8), (16.4, h + 14), (15.4, h + 14), (14.4, h + 8), (16.4, h + 1.6), (17.6, h + 1.6)], 'weiss', wo=lage((x, y, 0)), seiten=28)
        drehteil([(16.6, h + 1.7), (0, h + 1.7)], 'schwarz', wo=lage((x, y, 0)), seiten=20, zu=False, schicht='klein')
        for j in range(9):
            quader((16.6, 0, h + 7.4), (1.6, 1.0, 12.4), 'graphit', 0.12, wo=lage((x, y, 0), j * 40), schicht='klein')
        n = f'FAN{i + 1:02d}'
        if an():
            knochen(n, (x, y, h + 9))
            q = dict(knochen=n, schicht='klein')
            drehteil([(3.0, h + 6), (3.0, h + 10), (1.6, h + 11.4), (0, h + 11.4)], 'graphit', wo=lage((x, y, 0)), seiten=14, **q)
            for j in range(6):
                quader((8.6, 0, 0), (11.6, 4.0, 0.5), 'stahl', 0.1, wo=lage((x, y, h + 8.4), j * 60) @ Matrix.Rotation(math.radians(22), 4, 'X'), **q)
        for v in (1, -1):
            S.rohr([(x - 17, y + v * 24.4, h + 1.8), (x - 17, y + v * 24.4, h + 6), (x + 17, y + v * 24.4, h + 6), (x + 17, y + v * 24.4, h + 1.8)], 0.35, 'gelb', 6)
    # Reaktor: achteckiger Panzersockel, Ringbuehne, Kuppel aus Segmenten
    M = lage((13, -34, 0))
    drehteil([(41, 0.8), (40, 6), (37, 9), (0, 9)], 'beton', wo=M @ lage(dreh=22.5), seiten=8, fase=0.35)
    drehteil([(35, 9), (33.5, 33), (32, 35), (0, 35)], 'weiss', wo=M @ lage(dreh=22.5), seiten=8, fase=0.35)
    c = math.cos(math.pi / 8)
    for i in range(8):
        F = M @ wand((34.6 * c * math.cos(math.radians(i * 45)), 34.6 * c * math.sin(math.radians(i * 45)), 9), i * 45, 3.6)
        fassade(F, 25, 24, i, ('tafel', 'luft', 'team', 'rohr', 'kasten', 'tafel', 'team', 'luft')[i], sockel=False, S=S)
        quader((33.6, 0, 21), (4.2, 4.6, 27), 'hell', 0.5, wo=M @ lage(dreh=i * 45 + 22.5))
    drehteil([(35.6, 35), (35.6, 36.4), (0, 36.4)], 'graphit', wo=M, seiten=32, fase=0.15)
    S.rohr([M @ Vector((35 * math.cos(math.tau * i / 32), 35 * math.sin(math.tau * i / 32), 41)) for i in range(33)], 0.35, 'gelb', 5)
    for i in range(16):
        S.rohr([M @ lage(dreh=i * 22.5) @ Vector((35, 0, 36)), M @ lage(dreh=i * 22.5) @ Vector((35, 0, 41))], 0.3, 'gelb', 5)
    KU = [(29 * math.cos(math.radians(a)), 36 + 27 * math.sin(math.radians(a))) for a in (0, 15, 30, 45, 60, 72)]
    for i in range(12):
        if not an() and i in (9, 10, 11):
            continue
        drehteil(KU + [(r - 1.6, z - 1.0) for r, z in reversed(KU)] + [KU[0]], 'weiss' if i % 2 else 'hell', wo=M, seiten=2, a0=i * 30 + 0.8, a1=i * 30 + 29.2, fase=0.15)
        k.zug([((r + 0.5, 0, z + 0.3), 1.0, 0.8) for r, z in KU], 'graphit', seiten=6, eck=0.5, quer=(0, 1, 0), wo=M @ lage(dreh=i * 30), schicht='klein')
    drehteil([(24, 36), (20, 50), (10, 58), (0, 59)], 'schwarz', wo=M, seiten=20, schicht='klein')
    drehteil([(11, 60), (11, 65), (9, 67), (0, 67)], 'graphit', wo=M, seiten=24, fase=0.2) if an() else None
    if an():
        drehteil([(11.15, 61.6), (11.15, 62.6)], 'licht', wo=M, seiten=24, zu=False, schicht='licht')
        for i in range(8):
            S.bolzen(M @ lage(dreh=i * 45) @ hin(8.6, 0, 67), 0.8)
    # Steuerstaebe: erst nach dem Ausbau zu sehen
    for i in range(7):
        P = M @ (lage(dreh=i * 60) @ lage((6.0, 0, 0)) if i else Matrix())
        drehteil([(1.9, 60), (1.9, 72), (1.4, 73), (1.4, 86 + 4 * (i == 0)), (2.1, 86.6 + 4 * (i == 0)), (2.1, 90 + 4 * (i == 0)), (0, 91 + 4 * (i == 0))], 'stahl', wo=P, seiten=12, schicht='zusatz', knochen='STAEBE')
        for z in (76, 80.5):
            drehteil([(1.5, z), (1.5, z + 1.6)], 'licht' if an() else 'schwarz', wo=P, seiten=12, zu=False, schicht='zusatzlicht' if an() else 'zusatz', knochen='STAEBE')
    # Maschinenhaus mit Laternendach, Frischdampfleitungen hinueber
    haus(-63, -32, -84, 22, 0.8, 32, 5, 'hell', 2.0, arten='luft tafel rohr team kasten tuer')
    block(-55, -40, -76, 14, 32.8, 7, 'graphit', 1.5)
    for i in range(6):
        S.gitter(wand((-40.8, -68 + i * 15, 36.4), 0, 12), 11, 4.2, 7, 'stahl')
        luefter(S, hin(-47.5, -68 + i * 15, 41), 4.2, 1.6, 9, 'hell')
    for v in (-1, 1):
        rohrleitung([(-8, -34 + v * 9, 44), (-24, -34 + v * 9, 44), (-31, -34 + v * 9, 38), (-34, -34 + v * 9, 30)], 2.8, 'stahl', False)
    for x in (-5, 30):
        rohrleitung([(x, 0, 14), (x, 12, 14), (x * 1.1, 24, 10), (x * 1.1, 31, 10)], 3.2, 'hell')
    # Schornstein
    h = 116 if an() else 58
    drehteil([(6.2, 0.8), (5.4, 20), (4.2, h), (3.4, h), (3.4, h - 8), (0, h - 8)], 'weiss', wo=lage((-52, 25.5, 0)), seiten=18)
    for z in range(22, int(h) - 8, 18):
        drehteil([(6.2 - z * 0.012, z), (6.2 - z * 0.012, z + 1.4)], 'graphit', wo=lage((-52, 25.5, 0)), seiten=18, zu=False, schicht='klein')
    if an():
        drehteil([(4.5, h - 12), (4.35, h - 3)], 'team', wo=lage((-52, 25.5, 0)), seiten=18, zu=False)
        drehteil([(6.6, h - 24), (6.6, h - 23), (4.4, h - 23), (4.4, h - 24), (6.6, h - 24)], 'graphit', wo=lage((-52, 25.5, 0)), seiten=18, schicht='klein')
    # Umspannfeld vorn rechts mit Isolatoren und Portal
    for i in range(3):
        W = lage((-14 + i * 24, -81, 0.8))
        quader((0, 0, 7), (13, 10, 12), 'hell', 0.4, wo=W)
        for j in range(6):
            for v in (1, -1):
                S.kasten(W @ hin((j - 2.5) * 2.1, v * 5.8, 7), (0.6, 1.8, 10), 'graphit', 0.05)
        for j in (-1, 0, 1):
            S.dreh(W @ hin(j * 4, 0, 13), [(0.7, 0), (0.7, 0.6), (1.5, 1.0), (0.7, 1.5), (0.7, 2.1), (1.5, 2.5), (0.7, 3.0), (0.7, 3.6), (1.5, 4.0), (0.6, 4.5), (0.6, 6), (0, 6)], 'kupfer', 10)
            S.seil([W @ Vector((j * 4, 0, 19)), W @ Vector((j * 4, 6, 20)), W @ Vector((j * 4, 14, 26))], 0.25, 'graphit')
    aggregat(lage((58, -46, 0.8), 90))
    faesser(lage((52, -14, 0.9)), 6, 1)
    S.kiste(hin(55, 2, 0.9, dreh=80), (10, 7, 6), 'plane')
    wall([(61, -88), (61, -66)], 8, 10, 6, 0.6, False)
    flutlicht(62, 24, -120, 40)
    S.fertig()
    abspann((-60, 60, -84, 24), 40, dict(DAMPF01=(-43, 56, 60), DAMPF02=(43, 56, 60), SMOKE01=(0, 50, 46), SMOKE02=(22, -44, 60), SMOKE03=(-48, -40, 40), FIRE01=(0, 56, 26), FIRE02=(26, -40, 44),
                                        SPARK01=(10, -80, 18), SPARK02=(-46, -20, 40)))


# ---------------------------------------------------------------- Kaserne: gepanzerter Durchgang, Mannschaftszelte, Wachturm, Hindernisbahn
def wachturm(x, y, dreh, h=52):
    M, S = lage((x, y, 0.8), dreh), Satz(schicht='klein')
    if not an():
        M = M @ Matrix.Rotation(math.radians(13), 4, 'X')
    r = lambda z: 10 - 3.4 * z / h
    for a in range(4):
        P = lambda z, i=a: M @ Vector((r(z) * (1, 1, -1, -1)[i % 4], r(z) * (1, -1, -1, 1)[i % 4], z))
        walze(P(0), P(h), 0.9, 'stahl', seiten=8, schicht='klein')
        for j in range(3):
            S.rohr([P(h * j / 3), P(h * (j + 1) / 3, a + 1)], 0.4, 'stahl', 5)
            S.rohr([P(h * (j + 1) / 3), P(h * j / 3, a + 1)], 0.4, 'stahl', 5)
            S.rohr([P(h * (j + 1) / 3), P(h * (j + 1) / 3, a + 1)], 0.4, 'stahl', 5)
    quader((0, 0, h + 0.8), (25, 25, 1.6), 'graphit', 0.2, wo=M)
    for g in (0, 90, 180, 270):
        F = M @ lage(dreh=g)
        quader((11, 0, h + 6.4), (1.6, 23.6, 9.6), 'weiss' if g % 180 else 'hell', 0.3, wo=F)
        quader((12, 0, h + 6.8), (0.4, 11, 5), 'team', 0.1, wo=F) if g in (0, 270) else None
        quader((11, 11, h + 14), (1.4, 1.4, 25), 'graphit', 0.1, wo=F, schicht='klein')
        quader((11.4, 0, h + 16.4), (0.5, 20.4, 1.0), 'stahl', 0.05, wo=F, schicht='klein')
    quader((0, 0, h + 27.4), (31, 31, 2.4), 'hell', 0.4, wo=M)
    klima(M @ lage((-3, 3, h + 28.6)), (11, 9, 5), S)
    S.antenne(M @ hin(9, -9, h + 28.6), 22)
    S.mg(M @ hin(12, 5, h + 13.4), 13)
    G = M @ lage((11, -7, h + 32)) @ Matrix.Rotation(math.radians(24), 4, 'Y')
    drehteil([(3.6, 0), (3.6, 1.0), (2.6, -4.0), (0, -4.0)], 'graphit', wo=G @ QUER, seiten=16, schicht='klein')
    S.fertig()


def kaserne(schaden=0, schnee=0):
    k.neu(schaden, schnee)
    knochen('EXITSTART', (10, 0, 0.7))
    knochen('EXITEND', (115, 0, 0.7))
    S, R = Satz(schicht='klein'), random.Random(4)
    boden(272, 216, 39)
    wall([(-132, -103), (-132, 103)][::-1], saat=1)
    wall([(132, 103), (132, 26)], saat=2)
    wall([(132, -26), (132, -103)], saat=3)
    wall([(132, -104), (-132, -104)], saat=4)
    wall([(-132, 104), (132, 104)], saat=5)
    for v in (1, -1):
        for i in range(6):
            quader((52 + i * 14, v * 16.5, 1.05), (12, 2.0, 0.3), 'gelb+warn', 0, schicht='klein')
    sperre(134, 24, 84)
    sperre(134, -24, 97)
    # Hauptgebaeude mit offenem Durchgang
    for v in (1, -1):
        y0, y1 = sorted((v * 17, v * 52))
        haus(-84, 38, y0, y1, 0.8, 38, 3 + v, ein=2.0, seiten=(0, 180, 90 * v % 360), bruestung=False)
        leuchte((37.2, v * 18.6, 19), (0.6, 0.8, 22))
    block(-84, 40, -20, 20, 29, 14, 'weiss', 1.5)
    quader((40.6, 0, 33), (4, 42, 6), 'graphit', 0.4)
    quader((42.8, 0, 33), (0.5, 34, 3.0), 'gelb+warn', 0, schicht='klein')
    quader((-82, 0, 15), (3, 36, 29), 'beton', 0.2)
    quader((40.4, 0, 40), (1.4, 24, 5), 'team', 0.2)
    quader((-24, 0, 27.8), (110, 1.2, 0.6), 'licht', 0, schicht='licht') if an() else None
    for v in (1, -1):
        for i in range(4):
            S.kiste(hin(-68 + i * 13, v * 12, 1.0, dreh=90), (7, 9, 9), 'plane')
    dach(-82, 34, 20, 50, 38.8, 4, 0.85)
    dach(-82, 34, -50, -20, 38.8, 8, 0.85)
    drehluefter('FAN01', (-10, 0, 43), 9)
    drehluefter('FAN02', (-50, 0, 43), 9)
    S.antenne(hin(24, 0, 43), 30)
    # Zelte auf der Seite -y, unter einem Netz der Sammelplatz
    for i in range(3):
        zelt(lage((-100 + i * 44, -78, 0.4), 90), 36, 27, 17, i)
    tarnnetz([(24, -62), (74, -62), (74, -94), (24, -94)], 24, 5, 12)
    for i in range(4):
        quader((34 + i * 10, -78, 5), (6, 18, 0.8), 'holz', 0.1, schicht='klein')
        for v in (-6, 6):
            quader((34 + i * 10, -78 + v, 2.8), (4, 1.0, 3.8), 'holz', 0.05, schicht='klein')
    # Hindernisbahn auf der Seite +y: Reifen, Kletterwand, Balken, Drahtgasse
    quader((40, 78, 0.95), (150, 38, 0.5), 'sack', 0.2)
    for i in range(6):
        for v in (1, -1):
            k.reifen(3.6, 1.5, 'gummi', wo=lage((-24 + i * 7.6, 78 + v * 4 + R.uniform(-0.6, 0.6), 2.2)), seiten=14, rund=7, schicht='klein')
    for x, h in ((34, 17), (60, 11)):
        for j in range(int(h / 2.2)):
            quader((x, 78, 2.2 + j * 2.2), (1.4, 24, 2.0), 'holz', 0.1, wo=None, schicht='klein')
        for v in (1, -1):
            S.rohr([(x, 78 + v * 11, 0.8), (x, 78 + v * 11, h + 3)], 0.9, 'holz', 7)
            S.rohr([(x - 7, 78 + v * 11, 0.8), (x, 78 + v * 11, h - 1)], 0.6, 'holz', 6)
    for i in range(5):
        S.rohr([(76 + i * 8, 66, 0.8), (76 + i * 8, 66, 5), (76 + i * 8, 90, 5), (76 + i * 8, 90, 0.8)], 0.35, 'stahl', 5)
    for j in range(6):
        S.rohr([(74, 68 + j * 4, 5.2), (110, 68 + j * 4, 5.2)], 0.16, 'stahl', 4)
    # Wasser, Strom, Lazarettcontainer, Turm
    container(lage((-96, 60, 0.8), 90), 'hell')
    container(lage((-114, 60, 0.8), 91), 'plane')
    container(lage((-106, 60, 18.4), 88), 'hell') if an() else None
    aggregat(lage((-70, 90, 0.8)))
    M = lage((-108, 10, 0.8))
    for x in (-8, 8):
        for y in (-8, 8):
            quader((x, y, 10), (1.6, 1.6, 20), 'stahl', 0.1, wo=M, schicht='klein')
    drehteil([(13, 20), (13.4, 21), (13.4, 40), (12, 43), (0, 45)], 'weiss', wo=M, seiten=20, fase=0.15)
    drehteil([(13.5, 34), (13.5, 37)], 'team', wo=M, seiten=20, zu=False)
    S.rohr([M @ Vector(p) for p in ((13, 0, 24), (18, 0, 22), (18, 0, 1))], 0.9, 'stahl', 8, 3)
    faesser(lage((-114, -22, 0.9)), 7, 3)
    wachturm(108, -80, 0)
    flutlicht(122, 92, -140)
    flutlicht(-122, -92, 40)
    S.fertig()
    abspann((-120, 120, -96, 96), 40, dict(SMOKE01=(-30, 34, 44), SMOKE02=(-60, -76, 16), SMOKE03=(108, -80, 40), FIRE01=(10, -34, 40), FIRE02=(-56, -78, 8), SPARK01=(30, 36, 36), SPARK02=(-90, 60, 20)))


# ---------------------------------------------------------------- Waffenfabrik: Sheddachhalle, Teilelager, Reparaturplatz
def waffenfabrik(schaden=0, schnee=0):
    """Tor, Roboterarme und Warnlicht sind die des Raketenwerks (JGXFABT, JGXFABK, JGXFABW); Orte und Wege aus ../mercer/waffenfabrik.py."""
    import waffenfabrik as wf
    g = GROB
    k.neu(schaden, schnee)
    for n, (x, y) in wf.DOCK.items():
        knochen(n, (x * g, y * g, 0.6 * g))
    S = Satz(schicht='klein')
    boden(262, 302, 42)
    X0, X1, Y, HB, HW = -118.0, 86.0, wf.YM * g, 58.0, 66.0
    TB, TH = wf.TOR_B * g / 2, wf.TOR_H * g
    wall([(124, 146), (-126, 146)][::-1], saat=1)
    wall([(-126, 140), (-126, -140)][::-1][::-1], saat=2)
    wall([(126, 146), (126, 100)], saat=3)
    for v in (1, -1):                                           # Ausfahrt
        for i in range(3):
            quader((97 + i * 13, Y + v * 47, 1.05), (11, 2.2, 0.3), 'gelb+warn', 0, schicht='klein')
    # Montagehalle: Betonsockel, Panzerwaende, Sheddach mit Glas
    for v in (1, -1):
        block(X0, X1, *sorted((Y + v * (HB - 7), Y + v * (HB + 2))), 0.8, HW, 'weiss', 1.2)
        F = wand(((X0 + X1) / 2, Y + v * (HB + 2), 0.8), 90 * v, 1)
        fassade(F, X1 - X0 - 6, HW * 0.52, 20 + v, S=S)
        for i in range(7):
            q = ((i + 0.5) / 7 - 0.5) * (X1 - X0 - 6)
            quader((q, HW * 0.76, 0.3), (20, HW * 0.24, 1.0), 'glas', 0.1, wo=F, schicht='klein')
            for j in (-1, 0, 1):
                quader((q + j * 6.4, HW * 0.76, 0.8), (0.8, HW * 0.24, 0.8), 'hell', 0, wo=F, schicht='klein')
            quader((q, HW * 0.60, 0.8), (24, 1.8, 2.0), 'hell', 0.2, wo=F, schicht='klein')
    block(X0, X0 + 6, Y - HB, Y + HB, 0.8, HW, 'hell', 1.0)
    fassade(wand((X0, Y, 0.8), 180, 1), 2 * HB - 8, HW, 8, S=S)
    n = 6
    d = (X1 - X0) / n
    for i in range(n):
        a = X0 + i * d
        if not an() and i in (1, 4):
            continue
        seite([(a + 0.5, HW), (a + d - 0.5, HW), (a + d - 0.5, HW + 17), (a + d - 4, HW + 17)], Y - HB - 1, Y + HB + 1, 'hell' if i % 2 else 'weiss', 0.4)
        F = wand((a + d - 0.4, Y, HW + 9), 0)
        for j in range(7):
            quader(((j - 3) * 16, 0, 0.1), (13.6, 11, 0.5), 'glas', 0, wo=F, schicht='klein')
            quader(((j - 3) * 16, 0, 0.4), (0.8, 11, 0.6), 'hell', 0, wo=F, schicht='klein')
        neig = math.atan2(17, d - 4.5)
        for v in (-34, 0, 34):                                  # Entlueftung auf der Schraege
            G = lage((a + d * 0.42, Y + v, HW + 7.4)) @ Matrix.Rotation(-neig, 4, 'Y')
            quader((0, 0, 0.6), (12, 9, 2.0), 'graphit', 0.2, wo=G, schicht='klein')
            luefter(S, G @ hin(0, 0, 3.0), 3.6)
    quader(((X0 + X1) / 2, Y, HW - 2), (X1 - X0 - 8, 2 * HB - 12, 1.0), 'schwarz', 0)
    if an():
        for v in (-20, 20):
            quader(((X0 + X1) / 2, Y + v, HW - 3), (X1 - X0 - 40, 1.6, 0.6), 'licht', 0, schicht='licht')
    # Torwand
    for v in (1, -1):
        block(X1 - 10, X1 + 4, *sorted((Y + v * TB, Y + v * (HB + 6))), 0.8, TH + 6, 'graphit', 1.2)
        quader((X1 + 3.4, Y + v * (TB + 9), 30), (1.6, 8, 34), 'team', 0.3)
        leuchte((X1 + 3.8, Y + v * (TB + 1.8), 34), (0.6, 0.9, 44))
        quader((X1 + 5, Y + v * (TB + 9), 5), (4, 17, 9), 'gelb+warn', 0.4)
    quader((X1 - 2, Y, TH + 9), (10, 2 * HB + 10, 12), 'weiss', 0.6)
    quader((X1 + 3.4, Y, TH + 7), (0.6, 2 * TB, 4), 'gelb+warn', 0, schicht='klein')
    quader((X1 - 1, Y, TH + 20), (8, 78, 11), 'hell', 0.5)
    quader((X1 + 3.4, Y, TH + 20), (1.0, 44, 6), 'team', 0.2)
    for y in (-30, 30):
        G = lage((X1 + 5, Y + y, TH + 15)) @ Matrix.Rotation(math.radians(40), 4, 'Y')
        quader((0, 0, 0), (3, 7, 5), 'graphit', 0.3, wo=G, schicht='klein')
    # Teilelager mit Werkstatt; davor der Reparaturplatz
    haus(X0, 34, -10, 104, 0.8, 42, 6, 'hell', 3, seiten=(0, 90, 180))
    dach(X0 + 8, 26, 0, 96, 42, 12, 0.7, 26, lambda x, y: math.hypot(x + 70, y - 66) < 26 or math.hypot(x + 14, y - 66) < 20)
    drehluefter('FAN01', (-70, 66, 42.6), 13)
    drehluefter('FAN02', (-14, 66, 42.6), 10)
    for i, (x, y) in enumerate(((-100, 14), (-84, 14))):
        h = (104, 92)[i] if an() else (52, 80)[i]
        drehteil([(6.6, 42), (6.0, 50), (5.0, h), (4.0, h), (4.0, h - 6), (0, h - 6)], 'graphit', wo=lage((x, y, 0)), seiten=16)
        for z in range(56, int(h) - 4, 14):
            drehteil([(6.6, z), (6.6, z + 1.2), (4.6, z + 1.2), (4.6, z), (6.6, z)], 'stahl', wo=lage((x, y, 0)), seiten=16, schicht='klein')
    P = lage((95, 40, 0))
    for a in range(0, 360, 30):
        quader((38, 0, 1.05), (3.0, 12, 0.3), 'gelb+warn', 0, wo=P @ lage(dreh=a), schicht='klein')
    drehteil([(30, 1.0), (30, 1.2), (0, 1.2)], 'graphit', wo=P, seiten=32, schicht='klein')
    for x, y, _ in wf.ARME:                                     # Sockel der Roboterarme
        drehteil([(13, 0.8), (12, 3.0), (0, 3.0)], 'graphit', wo=lage((x * g, y * g, 0)), seiten=8, fase=0.2)
    # Hof: Container, Panzerteile auf Paletten, Kisten
    for x, a, d in ((-92, 'hell', 1), (-40, 'plane', -2), (12, 'hell', 2)):
        container(lage((x, 126, 0.8), d), a)
    container(lage((-66, 126, 18.4), -1), 'plane') if an() else None
    for i in range(3):
        W = lage((56 + i * 22, 122, 0.8), 90 + i * 4)
        quader((0, 0, 1), (30, 13, 1.6), 'holz', 0.1, wo=W, schicht='klein')
        if i == 1:                                              # Geschuetzrohre
            for j in range(4):
                S.rohr([W @ Vector((-19, (j - 1.5) * 2.8, 3.4)), W @ Vector((19, (j - 1.5) * 2.8, 3.4))], 1.2, 'graphit', 10)
        else:                                                   # Laufrollen und Ketten
            for j in range(6):
                k.reifen(4.4, 1.7, 'gummi', wo=W @ lage(((j % 3 - 1) * 9.6, 0, 3.6 + 3.2 * (j // 3))), seiten=14, rund=6, schicht='klein')
    aggregat(lage((58, 92, 0.8), 4))
    faesser(lage((86, 98, 0.9)), 9, 5)
    flutlicht(118, 128, -140)
    flutlicht(118, -140, 130)
    S.fertig()
    abspann((-110, 120, -130, 130), 60, dict(SMOKE01=(-40, -76, 80), SMOKE02=(-60, 50, 46), SMOKE03=(50, -76, 80), FIRE01=(-66, -76, 66), FIRE02=(0, 30, 42), SPARK01=(84, -30, 60), SPARK02=(30, 60, 30)))


SICHT = dict(abstand=300, winkel=35, neig=36, hoehe=20)
ZWEI_LUEFTER = lambda: (61, dreher(('FAN01', 'FAN02'), 61))  # noqa: E731
WEIT = dict(abstand=640, winkel=45, neig=38, hoehe=30)
BAU = dict(feuerbasis=('JGXFBS', feuerbasis, None, SICHT, FEIN),
           zentrale=('JGXZEN', zentrale, lambda: (241, dreher(('RADAR',), 241)), dict(WEIT, abstand=760), GROB),
           kraftwerk=('JGXKRW', kraftwerk, lambda: (61, dreher(('FAN01', 'FAN02', 'FAN03'), 61)), dict(WEIT, abstand=430, winkel=-45), FEIN),
           kaserne=('JGXKAS', kaserne, ZWEI_LUEFTER, dict(WEIT, abstand=600, winkel=-45, hoehe=20), GROB),
           waffenfabrik=('JGXWAF', waffenfabrik, ZWEI_LUEFTER, dict(WEIT, abstand=720, winkel=45), GROB))
fz = festung2
BAU.update(flugplatz=('JGXFLU', fz.flugplatz, lambda: (181, dreher(('RADAR',), 181)), dict(WEIT, abstand=1050, winkel=-45, hoehe=10), GROB),
           strategie=('JGXSTR', fz.strategie, ZWEI_LUEFTER, dict(WEIT, abstand=640, winkel=-45, hoehe=20), GROB),
           partikel=('JGXPKA', fz.partikelkanone, ZWEI_LUEFTER, dict(WEIT, abstand=620, winkel=-45, hoehe=14), GROB),
           kanone=('JGXPKK', fz.kanone, fz.kanone_animation, dict(WEIT, abstand=320, hoehe=40), GROB),
           emp=('JGXEMP', fz.emp, None, dict(SICHT, abstand=210, hoehe=20), FEIN),
           nachschub=('JGXNAS', fz.nachschub, fz.nachschub_bewegung, dict(WEIT, abstand=590, winkel=-45), GROB),
           abwurf=('JGXABW', fz.abwurf, lambda: (121, dreher(('RADAR',), 121)), dict(WEIT, abstand=380, winkel=-45, hoehe=10), FEIN))
# Bewegliche Teile als eigene Modelle, die das Spiel fuer sich oeffnet und schliesst: Name, Bau, Bewegung (Wege in Bauweite), Massstab, Licht
TEILE = dict(zentrale_tor=('JGXZENT', zentrale_tor, lambda: rolltor_animation(TOR_H), GROB, None),
             haubitze=('JGXSTR1', fz.haubitze, fz.weit(fz.sz.haubitze_animation), GROB, None), geschuetz=('JGXSTRK', fz.geschuetz_offen, None, GROB, None),
             panzerwall=('JGXSTRW', fz.panzerwall, fz.weit(fz.sz.wall_animation), GROB, None),
             radar=('JGXSTR2', fz.radarkopf, fz.weit(fz.sz.radar_animation), GROB, None), suche=('JGXSTR3', fz.radarkopf, fz.weit(fz.sz.suche_animation), GROB, None),
             warnlicht=('JGXFLUW', fz.flug_warnlicht, lambda: (31, dreher([f'WARN{i:02d}' for i in range(1, 5)], 31)), GROB, (255, 150, 20)),
             **{f'tor{n + 1}': (f'JGXFLU{n + 1}', lambda n=n: fz.flug_tor(n), lambda n=n: rolltor_animation(fz.fp.HANGARS[n][6] * GROB, fz.fp.FELDER, 40), GROB, None) for n in range(4)})


def vorschau(bau, sicht, schaden=0, schnee=0):
    import collections
    import time
    import bpy
    import feinheit
    z = time.time()
    k.sc = bpy.context.scene
    k.ZUSTAND['fahrzeug'] = True
    bau(schaden, schnee)
    zahl, zeit = collections.Counter(), time.time() - z
    for o, _, schicht in k.TEILE:
        zahl[schicht] += sum(len(p.vertices) - 2 for p in o.data.polygons)
    if os.environ.get('ROH_LISTE'):
        z_ = collections.Counter()
        for o, _, s_ in k.TEILE:
            z_[s_, o.data.materials[0].name.split('.')[0]] += sum(len(p.vertices) - 2 for p in o.data.polygons)
        print('LISTE', z_.most_common(9))
        print('GROSS', sorted(((len(o.data.polygons), o.data.materials[0].name.split('.')[0]) for o, _, _ in k.TEILE), reverse=True)[:14])
    print('DREIECKE', sum(zahl.values()), dict(zahl), 'Teile', len(k.TEILE), 'Bau %.0f s' % zeit)
    feinheit.zeichne()
    k.schau(os.environ['ROH'], None, None, '', **{**sicht, **eval(os.environ.get('ROH_SICHT', '{}'))}, faerben=False, proben=12)
    print('ZEIT %.0f s' % (time.time() - z))


if __name__ == '__main__':
    was = sys.argv.pop(sys.argv.index('--') + 1)
    k.ZUSTAND['fein_eins'] = True
    if was in BAU:
        kurz, bau, bewegung, sicht, gross = BAU[was]
        if os.environ.get('ROH'):                               # schnelle Vorschau ohne Einbrennen: ROH=<Bild> [ROH_SICHT=dict(...)]
            vorschau(bau, sicht, *map(int, sys.argv[sys.argv.index('--') + 2:][:2]))
            sys.exit()
        f.haupt(kurz, bau, bewegung, sicht, mass=1 / gross)
    else:
        name, bau, bewegung, gross, farbe = TEILE[was]
        ordner = sys.argv[sys.argv.index('--') + 1]
        if os.environ.get('ROH'):
            vorschau(lambda *_: (k.neu(), bau()), dict(WEIT, abstand=500, winkel=-45))
            sys.exit()
        k.neu()
        k.ZUSTAND['fahrzeug'] = True
        bau()
        k.schreibe(name, ordner, name, name + 'g', 1024 if gross and was in ('haubitze', 'geschuetz', 'panzerwall', 'radar', 'suche') else 512, 24, bewegung() if bewegung else None, farbe or f.LICHT, mass=1 / gross)
