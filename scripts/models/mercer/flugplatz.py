"""Flugplatz von General Mercer: vier Hangars, zwei Startbahnen mit Magnetschienen, Kontrollturm, Landeplatz fuer Hubschrauber.

  blender -b --factory-startup -P flugplatz.py -- <Ordner> <Zustand 0|1|2> <Schnee 0|1> [groesse] [proben] [schaubild.png]
  blender -b --factory-startup -P flugplatz.py -- <Ordner> tor1|tor2|tor3|tor4|warnlicht [groesse] [proben]

Modelle JGMFLU, JGMFLUD, JGMFLUE, mit Schnee ein S dahinter; dazu JGMFLU1 bis JGMFLU4 (Hangartore, Nummer wie DOOR_1 bis DOOR_4)
und JGMFLUW (Warnlichter, solange ein Flugzeug gebaut wird). Grundflaeche 226 x 148; sichtbar sind im Spiel vor allem die Seiten +x und -y.
Alle Knochen aus WEGE stehen genau wie im Original: Danach rollen, starten und landen die Flugzeuge. Sie sind bis 34 breit; die
Rollwege muessen frei und flach bleiben (unter 0,5).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import teile  # noqa: E402
from baukasten import Matrix, Vector, bolzen, drehteil, knochen, kugel, lage, quader, reifen, schlauch, walze, zug  # noqa: E402
from teile import an, lampe, leuchte  # noqa: E402

BAHN = (-49.05, -13.14)                       # Mitte der beiden Startbahnen
WEGE = dict(HELIPARK01=(66.68, 41.58, -90),
            RUNWAY1PARK1HAN=(-21.06, 51.85, -90), RUNWAY2PARK1HAN=(9.51, 51.85, -90), RUNWAY1PARK2HAN=(-87.07, -49.05, 0), RUNWAY2PARK2HAN=(-87.07, -13.14, 0),
            RUNWAY1PARKING1=(-21.06, 22.65, -90), RUNWAY2PARKING1=(9.51, 22.65, -90), RUNWAY1PARKING2=(-56.41, -49.05, 0), RUNWAY2PARKING2=(-56.41, -13.14, 0),
            RUNWAY1PREP1=(9.5, -49.05, 0), RUNWAY2PREP1=(9.5, -13.14, 0), RUNWAY1PREP2=(-21.07, -49.05, 0), RUNWAY2PREP2=(-21.07, -13.14, 0),
            RUNWAYSTART1=(30.82, -49.05, 0), RUNWAYSTART2=(30.82, -13.14, 0), RUNWAYEND1=(110.05, -49.05, 0), RUNWAYEND2=(110.05, -13.14, 0))
# Hangars in der Reihenfolge der Tore: Lage des Tors, halbe Breite, Laenge, Wand, First, Torbreite, Torhoehe
HANGARS = ((lage((-21.06, 41.5, 0), -90), 14.9, 31.0, 12.5, 18.5, 26.4, 12.0), (lage((9.51, 41.5, 0), -90), 14.9, 31.0, 12.5, 18.5, 26.4, 12.0),
           (lage((-75.5, BAHN[0], 0)), 17.6, 35.5, 14.5, 21.0, 29.0, 13.6), (lage((-75.5, BAHN[1], 0)), 17.6, 35.5, 14.5, 21.0, 29.0, 13.6))
TURM = Vector((-62.0, 38.0, 0))
FELDER = 5


def bahnen():
    # Rollfeld und Startbahnen; die Ecke hinter dem Landeplatz bleibt Wiese
    for m, g in (((-17.5, -31.1, 0.1), (117, 75, 0.2)), ((76.6, -31.1, 0.1), (72, 75, 0.2)), ((-5.8, 40, 0.1), (64, 68, 0.2)), ((-93.6, -31.1, 0.1), (37, 75, 0.2)), ((-62.5, 40, 0.1), (50, 66, 0.2))):
        quader(m, g, 'beton', 0)
    k.platten(-75, 39.6, -68, 5.8, 0.2, 10, 6, 'beton+asphalt', 0.24, 0.4, schicht='klein')
    k.platten(-37, 25.6, 6.4, 41, 0.2, 5, 3, 'beton+asphalt', 0.24, 0.4, schicht='klein')
    k.platten(-87, -38, 7.6, 72.4, 0.2, 5, 6, 'beton', 0.24, 0.4, schicht='klein')
    for n, y in enumerate(BAHN):
        k.platten(40.4, 112.2, y - 16.2, y + 16.2, 0.2, 6, 3, 'graphit+asphalt', 0.24, 0.4, schicht='klein')
        for i in range(9):                                    # Schwelle
            quader((43.6, y - 13.6 + i * 3.4, 0.34), (5.6, 1.9, 0.14), 'weiss+strich', 0, schicht='klein')
        for v in (1, -1):                                     # Magnetschienen und Randlinien
            quader((66, y + v * 4.4, 0.34), (90, 1.5, 0.2), 'stahl', 0.04, schicht='klein')
            leuchte((66, y + v * 4.4, 0.44), (88, 0.42, 0.1))
            quader((76.5, y + v * 14.6, 0.34), (70, 0.8, 0.14), 'weiss+strich', 0, schicht='klein')
            for i in range(7):
                leuchte((47.5 + i * 10.4, y + v * 15.8, 0.42), (2.0, 0.7, 0.24))
        for i in range(6):
            quader((52 + i * 9, y, 0.34), (5.0, 0.9, 0.14), 'weiss+strich', 0, schicht='klein')
        zahl(n + 1, 105.6, y)
        if an():                                              # Lauflichter in Startrichtung
            for i in range(3):
                kn = f'LAUF{n + 1}{i + 1}'
                knochen(kn, (24, y, -2.58))
                for v in (1, -1):
                    quader((0, 0, 0), (4.6, 0.8, 0.12), 'licht', 0, wo=lage((24, y + v * 1.5, -2.56), -v * 40), schicht='licht', knochen=kn)
    # Leitplanken aussen und zwischen den Bahnen
    for y in (-68.6, -31.1, 6.3):
        for i in range(8):
            quader((45.4 + i * 9.0, y, 0.9), (8.2, 1.1, 1.4), 'gelb+warn' if i in (0, 7) else 'beton', 0.3)
            quader((45.4 + i * 9.0, y, 1.75), (6.6, 0.5, 0.4), 'graphit', 0.08, schicht='klein')
    # Wendekreis auf dem Rollfeld
    M = lage((-6.0, -31.1, 0.0))
    for r, d in ((25.0, 1.1), (9.0, 0.9)):
        drehteil([(r - d, 0.3), (r - d, 0.38), (r, 0.38), (r, 0.3)], 'gelb+strich', wo=M, seiten=64, zu=False, schicht='klein')
    if an():
        reifen(22.6, 0.2, 'licht', wo=M @ Matrix.Translation((0, 0, 0.28)), seiten=64, rund=5, schicht='licht')
    for i in range(12):
        if i % 3:
            quader((16.0, 0, 0.35), (0.9, 5.2, 0.12), 'weiss+strich', 0, wo=M @ lage(dreh=i * 30), schicht='klein')
    # Rollinien von den Hangars, Parkfelder
    for W, tief in ((HANGARS[0][0], 34), (HANGARS[1][0], 34), (HANGARS[2][0], 40), (HANGARS[3][0], 40)):
        leuchte((tief / 2 + 1, 0, 0.36), (tief - 6, 0.45, 0.12), wo=W)
        for v in (1, -1):
            quader((19, v * 13.0, 0.35), (26, 0.8, 0.12), 'gelb+strich', 0, wo=W, schicht='klein')
            quader((6.4, v * 13.0, 0.35), (0.8, 5.0, 0.12), 'gelb+strich', 0, wo=W @ Matrix.Translation((0, -v * 2.4, 0)), schicht='klein')
    for i in range(12):                                       # Haltelinie vor den Startbahnen
        quader((37.4, -66 + i * 6.35, 0.36), (2.0, 5.6, 0.14), 'gelb+warn+strich', 0, schicht='klein')


def zahl(n, x, y):
    """Bahnnummer am Ende, quer zur Fahrtrichtung lesbar."""
    if n == 1:
        S = (((0, 0), (6.4, 1.2)),)
    else:
        S = (((2.7, 0), (1.0, 4.4)), ((0, 0), (1.0, 4.4)), ((-2.7, 0), (1.0, 4.4)), ((1.35, -1.7), (1.7, 1.0)), ((-1.35, 1.7), (1.7, 1.0)))
    for (a, b), g in S:
        quader((x + a, y + b, 0.37), (*g, 0.12), 'weiss+strich', 0, schicht='klein')


def hangars():
    for n, (W, hb, l, hw, hd, tb, th) in enumerate(HANGARS):
        teile.halle(W, hb, l, hw, hd, tb, th, n=4, loch=(1, 9, 2, 1)[n])
        quader((-l / 2, 0, 0.2), (l - 3, 2 * hb - 5, 0.2), 'graphit', 0, wo=W, schicht='klein')
        teile.luefter(W @ lage((-l * 0.375, hb * 0.34, hd + 0.1)), f'FAN{n + 1:02d}', 3.2)
        quader((-l * 0.8, -hb * 0.32, hd + 1.2), (5.0, 6.0, 2.4), 'hell', 0.3, wo=W)
        quader((-l * 0.8, -hb * 0.32, hd + 2.6), (3.6, 4.4, 0.4), 'stahl+gitter', 0.05, wo=W, schicht='klein')
        # Nummernfeld ueber dem Tor: so viele Balken wie die Nummer
        for i in range(n + 1):
            leuchte((0.9, -hb * 0.86 + i * 1.1, th + 3.0), (0.2, 0.6, 1.6), wo=W)
    # Verbindung zwischen den beiden grossen Hangars mit Rohren
    y = sum(BAHN) / 2
    schlauch([(-104, y - 1, 14.2), (-104, y - 1, 16.0), (-96, y, 16.4), (-88, y + 1, 16.0), (-88, y + 1, 14.2)], 0.8, 'kupfer', seiten=8, unterteilt=4, schicht='klein')


def turm():
    """Kontrollturm: achteckiger Schaft mit Streben, Kanzel mit Lichtband, drehendes Radar. Fast zerstoert ist er abgeknickt."""
    T = Matrix.Translation(TURM)
    M = T @ lage(dreh=22.5)
    drehteil([(13.0, 0.2), (13.0, 1.8), (12.0, 2.8), (0, 2.8)], 'graphit', wo=M, seiten=8, fase=0.25)
    drehteil([(10.6, 2.6), (9.6, 9.4), (8.4, 10.6), (0, 10.6)], 'weiss', wo=M, seiten=8, fase=0.3)
    for i in range(8):
        N = T @ lage(dreh=i * 45) @ Matrix.Translation((9.45, 0, 6.0)) @ Matrix.Rotation(math.radians(-8), 4, 'Y')
        quader((0, 0, 0), (0.6, 5.2, 4.4), 'team' if i % 2 else 'stahl+gitter', 0.12, wo=N)
        leuchte((0.32, 0, 2.7), (0.2, 4.6, 0.5), wo=N)
    hoch = 45.0 if an() else 25.0
    drehteil([(5.2, 10.2), (4.2, hoch), (0, hoch)], 'hell', wo=M, seiten=8, fase=0.15)
    for z in ((17, 25, 33, 41) if an() else (17,)):
        drehteil([(5.4 - z * 0.02, z - 0.7), (5.7 - z * 0.02, z), (5.4 - z * 0.02, z + 0.7)], 'graphit', wo=M, seiten=8, zu=False)
        for i in range(8):
            leuchte((4.7 - z * 0.012, 0, z + 3.6), (0.2, 0.9, 3.4), wo=T @ lage(dreh=i * 45))
    for i in range(4):                                        # Streben
        W = T @ lage(dreh=45 + i * 90)
        P = [((9.6, 0, 9.6), 1.0, 0.9), ((7.4, 0, 20), 0.8, 0.7), ((6.2, 0, 32), 0.7, 0.6), ((7.6, 0, 43.5), 0.8, 0.7)]
        zug(P if an() else P[:2], 'weiss', seiten=8, eck=0.5, quer=(0, 1, 0), wo=W)
    K = T @ Matrix.Translation((0, 0, 44.0)) if an() else T @ Matrix.Translation((4.5, -3.0, 24.0)) @ Matrix.Rotation(math.radians(27), 4, 'Y') @ Matrix.Rotation(math.radians(16), 4, 'X')
    A = K @ lage(dreh=22.5)
    drehteil([(4.4, -0.6), (10.4, 3.0), (11.0, 3.8), (11.0, 5.0), (0, 5.0)], 'weiss', wo=A, seiten=8, fase=0.25)
    drehteil([(10.2, 4.9), (11.6, 9.8), (0, 9.8)], 'licht' if an() else 'schwarz', wo=A, seiten=8, schicht='licht' if an() else 'klein')
    for i in range(24):
        W = K @ lage(dreh=(i // 3) * 45) @ Matrix.Translation((10.15, ((i % 3) - 1) * 3.5, 7.4)) @ Matrix.Rotation(math.radians(14.5), 4, 'Y')
        quader((0, 0, 0), (0.9, 0.7, 5.2), 'graphit', 0.08, wo=W, schicht='klein')
    drehteil([(12.0, 9.6), (12.6, 10.3), (12.6, 11.5), (10.6, 12.8), (0, 12.8)], 'weiss', wo=A, seiten=8, fase=0.25)
    for i in range(8):
        W = K @ lage(dreh=i * 45)
        quader((11.75, 0, 10.9), (0.4, 5.4, 0.8), 'team', 0.06, wo=W)
        quader((10.35, 0, 4.4), (0.4, 5.6, 0.8), 'team', 0.06, wo=W)
        quader((7.0, 0, 13.0), (3.8, 3.2, 0.5), 'graphit' if i % 2 else 'hell', 0.1, wo=W, schicht='klein')
    for a, h in ((30, 13), (52, 9), (200, 16)):
        p = Vector((8.6 * math.cos(math.radians(a)), 8.6 * math.sin(math.radians(a)), 12.6))
        walze(K @ p, K @ (p + Vector((0, 0, h if an() else h * 0.4))), 0.24, 'stahl', 0.08, 6, schicht='klein')
        if an():
            kugel(tuple(p + Vector((0, 0, h))), 0.42, 'licht', 8, 6, wo=K, schicht='licht')
    drehteil([(3.4, 12.6), (3.4, 14.0), (1.6, 15.0), (1.6, 17.0), (0, 17.0)], 'graphit', wo=K, seiten=16)
    kn = 'RADAR' if an() else 'ROOTTRANSFORM'
    if an():
        knochen(kn, TURM + Vector((0, 0, 62.0)))
    R = K @ Matrix.Translation((0, 0, 18.0))
    walze(R @ Vector((0, 0, -1.4)), R @ Vector((0, 0, 1.0)), 1.1, 'stahl', seiten=12, knochen=kn)
    N = R @ Matrix.Translation((1.2, 0, 1.6)) @ Matrix.Rotation(math.radians(-14), 4, 'Y')
    quader((0, 0, 0), (0.9, 14.0, 4.2), 'weiss', 0.3, wo=N, knochen=kn)
    for i in range(6):
        quader((0.55, -5.75 + i * 2.3, 0), (0.3, 1.9, 3.2), 'graphit', 0.04, wo=N, schicht='klein', knochen=kn)
    for z in (1.85, -1.85):
        if an():
            quader((0.56, 0, z), (0.2, 13.0, 0.3), 'licht', 0, wo=N, schicht='licht', knochen=kn)
    quader((-2.2, 0, -0.4), (2.8, 3.4, 2.0), 'graphit', 0.2, wo=N, knochen=kn)
    # Eingang zum Rollfeld (-y) mit Stufen
    W = T @ lage(dreh=-90)
    quader((10.4, 0, 4.8), (3.6, 5.6, 6.4), 'graphit', 0.3, wo=W)
    quader((12.3, 0, 4.4), (0.2, 3.2, 4.6), 'schwarz', 0, wo=W, schicht='klein')
    for v in (1, -1):
        leuchte((12.4, v * 2.0, 4.6), (0.2, 0.4, 5.0), wo=W)
    for i in range(3):
        quader((13.2 + i * 1.1, 0, 1.4 - i * 0.45), (1.2, 4.6, 0.5), 'stahl', 0.04, wo=W, schicht='klein')


def rakete(M, art='hell', l=8.0, r=0.62):
    walze(M @ Vector((-l / 2, 0, 0)), M @ Vector((l * 0.32, 0, 0)), r, art, seiten=12)
    walze(M @ Vector((l * 0.32, 0, 0)), M @ Vector((l / 2, 0, 0)), r, 'graphit', 0.08, 12, schicht='klein')
    walze(M @ Vector((l * 0.1, 0, 0)), M @ Vector((l * 0.16, 0, 0)), r * 1.06, 'gelb', seiten=12, schicht='klein')
    for a in range(4):
        W = M @ Matrix.Rotation(math.radians(45 + a * 90), 4, 'X')
        quader((-l * 0.42, 0, r + 0.5), (1.3, 0.12, 1.3), 'team' if art == 'weiss' else 'graphit', 0, wo=W, schicht='klein')
        quader((0.2, 0, r + 0.25), (1.4, 0.1, 0.7), 'graphit', 0, wo=W, schicht='klein')


def ausruestung():
    # Munitionswagen neben dem Turm
    for x, y, a in ((-45.0, 14.0, 78), (-52.5, 13.0, 96), (-79.0, 13.6, 20)):
        W = lage((x, y, 0.3), a)
        quader((0, 0, 1.3), (8.6, 3.8, 0.7), 'gelb', 0.15, wo=W)
        for vx in (1, -1):
            for v in (1, -1):
                walze(W @ Vector((vx * 3.0, v * 1.4, 0.7)), W @ Vector((vx * 3.0, v * 2.1, 0.7)), 0.7, 'schwarz', seiten=12, schicht='klein')
            quader((vx * 2.4, 0, 1.9), (0.6, 3.6, 0.7), 'stahl', 0.05, wo=W, schicht='klein')
        for v, z in ((-1.1, 2.7), (1.1, 2.7), (0, 4.3)):
            rakete(W @ Matrix.Translation((0, v, z)), 'weiss')
        walze(W @ Vector((4.2, 0, 1.2)), W @ Vector((6.4, 0, 0.5)), 0.14, 'stahl', seiten=5, schicht='klein')
    # Treibstoff: liegende Tanks an der Rueckseite, Leitung zum Rollfeld
    for i in range(2):
        a = Vector((-84.0, 57.0 + i * 7.6, 3.4))
        walze(a, a + Vector((17.0, 0, 0)), 2.7, 'weiss' if i else 'hell', seiten=20)
        for q in (0, 17.0):
            kugel(tuple(a + Vector((q, 0, 0))), 2.68, 'hell', 16, 8, schicht='klein')
        for q in (3.0, 14.0):
            quader(tuple(a + Vector((q, 0, -2.0))), (1.0, 5.0, 2.8), 'graphit', 0.1, schicht='klein')
        walze(a + Vector((7.6, 0, 0)), a + Vector((9.4, 0, 0)), 2.8, 'team', seiten=20)
        schlauch([a + Vector(p) for p in ((12, 0, 2.6), (12, -0.6, 4.0), (12, -3.0, 4.0), (12, -4.4, 2.6))], 0.42, 'kupfer', seiten=6, unterteilt=4, schicht='klein')
    schlauch([(-68, 53, 1.4), (-73, 47, 0.9), (-80, 38, 0.8), (-84, 24, 0.8), (-84, 11, 0.8)], 0.5, 'kupfer', seiten=8, unterteilt=5, schicht='klein')
    for x, y, g, a in ((-43.0, 60, 4.4, 8), (-43.4, 66.4, 3.6, -14), (-49.4, 65.6, 3.8, 22), (-43.0, 53.6, 3.0, 30), (-84.4, 34, 4.0, 5), (-84.0, 27.6, 3.2, -18), (29.2, 60, 3.6, 8), (30.0, 54, 3.0, -20)):
        teile.kiste(x, y, g, a)
    teile.kiste(-43.2, 60.2, 3.0, 34, 4.7)
    # Stromschrank am grossen Hangar, Seite -y; Wall hinten und links
    for i in range(3):
        W = lage((-103 + i * 8.6, -69.2, 0.2))
        quader((0, 0, 2.6), (6.6, 3.2, 5.0), 'graphit' if i % 2 else 'weiss', 0.3, wo=W)
        for z in (1.6, 2.8, 4.0):
            leuchte((0, -1.68, z), (4.6, 0.16, 0.5), wo=W)
    for i in range(6):
        quader((-41.6 - i * 9.0, 73.0, 1.4), (8.2, 1.7, 2.5), 'gelb+warn' if i == 2 else 'beton', 0.4)
        quader((-88.2, 68.4 - i * 9.6, 1.4), (1.7, 8.8, 2.5), 'gelb+warn' if i == 3 else 'beton', 0.4)
    for x, y in ((-88.4, 73), (-38, 8.6), (28.6, 40), (28.6, 8.4), (112, -68.6), (112, -31.1), (112, 6.3), (40.6, -68.6), (40.6, 6.3), (-73.6, -69), (-73.6, -31.1), (-73.6, 6.4)):
        lampe(x, y, 0.3, 5.0)


def rolltor(n):
    W, hb, l, hw, hd, tb, th = HANGARS[n]
    teile.rolltor(-0.7, 0, tb + 0.3, th, FELDER, wo=W)


def warnlicht():
    """Drehleuchten ueber den Toren, solange ein Flugzeug gebaut wird."""
    for n, (W, hb, l, hw, hd, tb, th) in enumerate(HANGARS):
        p = W @ Vector((0.2, 0, hd + 1.6))
        knochen(f'WARN{n + 1:02d}', p)
        drehteil([(0.0, -1.1), (1.5, -1.1), (1.5, 0.5), (1.0, 1.4), (0.0, 1.6), (0.0, -1.1)], 'licht', wo=lage(p), seiten=8, a0=-65, a1=65, schicht='licht', knochen=f'WARN{n + 1:02d}')


def baue(schaden, schnee):
    k.neu(schaden, schnee)
    for n, (x, y, a) in WEGE.items():
        knochen(n, (x, y, 0), dreh=a)
    bahnen()
    hangars()
    turm()
    teile.landeplatz(66.68, 41.58, 24.0, 'LANDE')
    ausruestung()
    if schaden == 2:
        k.truemmer((-70, 30, -60, 20), 40, 0.3, gross=2.6)
        k.truemmer((44, 108, -64, 2), 18, 0.3, seed=5, gross=2.2)
        k.truemmer((-104, -80, -60, -2), 22, 21, seed=8, gross=2.8)
        k.truemmer((-58, -44, 22, 34), 14, 0.4, seed=9, gross=3.2)
    for n, p in dict(SMOKE01=(-94, -48, 21), SMOKE02=(-62, 38, 40 if schaden < 2 else 30), SMOKE03=(10, 56, 18), FIRE01=(-90, -14, 18), FIRE02=(-22, 58, 15), SPARK01=(-52, 34, 46 if schaden < 2 else 26), SPARK02=(-74, -31, 14)).items():
        knochen(n, p)


def bewegung(bilder=181):
    K = teile.dreher([f'FAN{i:02d}' for i in range(1, 5)], bilder, 5) + teile.dreher(['RADAR'], bilder, 1) + teile.dreher(['LANDE'], bilder, 1)
    for n in (1, 2):
        for i in range(3):
            K += teile.laeufer(f'LAUF{n}{i + 1}', bilder, i / 3 + n * 0.12, 84.0, k.w.ANIM_CHANNEL_X, 1.4, hoch=3.0)
    return bilder, K


if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:]
    if arg[1].startswith('tor') or arg[1] == 'warnlicht':
        os.makedirs(arg[0], exist_ok=True)
        k.neu()
        g, p = int(arg[2]) if len(arg) > 2 else 512, int(arg[3]) if len(arg) > 3 else 32
        if arg[1] == 'warnlicht':
            warnlicht()
            k.schreibe('JGMFLUW', arg[0], 'JGMFLUW', None, g, p, (31, teile.dreher([f'WARN{i:02d}' for i in range(1, 5)], 31)), (255, 150, 20))
        else:
            n = int(arg[1][3:])
            rolltor(n - 1)
            k.schreibe(f'JGMFLU{n}', arg[0], f'JGMFLU{n}', None, g, p, teile.rolltor_animation(HANGARS[n - 1][6], FELDER, 40))
    else:
        k.haupt('JGMFLU', baue, bewegung, dict(abstand=400, winkel=-45, neig=38, hoehe=6))
