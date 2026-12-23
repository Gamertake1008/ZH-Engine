"""Railgun-Artillerie von General Mercer: Kettenfahrzeug mit langer Doppelschiene, stellt sich zum Schiessen auf vier Stuetzen.

  blender -b --factory-startup -P artillerie.py -- <Ordner> <Zustand 0|1|2> 0 [groesse] [proben] [schaubild.png]      Modelle JGMART, JGMARTD, JGMARTE

Die Bewegung im Modell (60 Bilder): Stuetzen klappen herunter, die Schiene faehrt nach vorn aus. Bild 0 = Fahrt, letztes Bild = schussbereit.
Knochen: TURRET dreht, TURRETEL neigt, SCHIENE faehrt aus, BARREL01 stoesst zurueck, WEAPONA01 Muendung, STUETZE01-04.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import fahrwerk as f  # noqa: E402
from baukasten import Matrix, Vector, drehteil, knochen, quader, zug  # noqa: E402
from detail import Satz, auf, hin  # noqa: E402
from feinheit import schrift  # noqa: E402
from laserfahrzeug import umriss  # noqa: E402
from teile import an, leuchte  # noqa: E402

DREH, NEIG = Vector((-12, 0, 22.0)), Vector((-18, 0, 31.0))
VORN = Matrix.Rotation(1.5708, 4, 'Y')
Z = 33.5                       # Hoehe der Schiene
WEG = 26.0                     # so weit faehrt sie aus
BILDER = 60
STUETZEN = ((31, 1), (31, -1), (-33, 1), (-33, -1))
KLAPP = math.radians(118)


def wanne():
    S = Satz()
    f.rumpf([(42, 10.4, 13.2), (35, 4.8, 13.2), (-38, 4.8, 13.2), (-43, 10.4, 13.2), (-43, 15, 13.2), (41, 15, 13.2)], 'graphit', 0.25)
    f.rumpf([(43, 13.6, 13.6), (43, 15.0, 13.2), (17, 20.4, 14.2), (-41, 20.4, 14.2), (-43.4, 17.6, 14.0), (-43, 13.6, 13.8)], 'weiss', 0.22)
    # Fahrerhaus vorn: flach, gepanzert, geteilte Scheibe
    f.rumpf([(40.6, 15.2, 9.6), (39.6, 17.6, 9.4), (31.0, 25.4, 8.4), (18.0, 25.4, 8.8), (16.4, 19.6, 9.8)], 'weiss', 0.22)
    F = auf((35.2, 0, 21.55), (0.672, 0, 0.741))
    for v in (1, -1):
        S.panzerplatte(F @ hin(0, v * 4.2, 0), [(-4.4, -3.5), (4.4, -3.8), (4.4, 3.9), (-4.4, 3.5)], 0.5, 'graphit', 1.9, r=0.16)
        S.kasten(F @ hin(0.2, v * 4.2, 0.58), (6.4, 5.4, 0.16), 'glas', 0.05)
        S.rohr([F @ Vector(p) for p in ((4.0, v * 2.2, 0.9), (1.0, v * 4.4, 1.0), (-2.2, v * 4.9, 0.9))], 0.12, 'graphit', 5)
        f.kette_fein(S, v, (35.4, 10.2, 5.0), (-37.0, 10.6, 5.2), (27.4, -28.0, 7, 4.05), 15.6, 24.4)
        # Kettenabdeckung und Schuerzen
        f.wange([(43.6, 13.8), (44.2, 14.8), (37.4, 20.2), (-41.0, 20.2), (-44.6, 17.4), (-44.6, 16.6), (-40.4, 18.8), (37, 18.8)], v * 14.4, v * 25.4, 'weiss', 0.16)
        S.kasten(hin(44.0, v * 19.9, 12.7, kipp=-14), (0.35, 10.4, 3.2), 'gummi', 0.1)
        S.kasten(hin(-44.5, v * 19.9, 14.4, kipp=10), (0.35, 10.4, 4.4), 'gummi', 0.1)
        for i in range(5):
            if f.schaden() and (i, v) in ((1, 1), (3, -1)) or f.schaden() == 2 and i == 2:
                continue
            x1, x0 = 38.0 - i * 15.4, 38.0 - (i + 1) * 15.4 + 0.5
            A = auf(((x0 + x1) / 2, v * 25.3, 14), (0, v, 0))
            P = [(x0, 9.0), (x1, 9.0), (x1, 19.6), (x0, 19.6)]
            if i == 0:
                P = [(x0, 9.0), (x1 - 3.0, 9.0), (x1, 13.0), (x1, 19.6), (x0, 19.6)]
            S.panzerplatte(A, umriss(A, P), 1.2, 'team' if i == 2 else 'weiss', 3.2)
            S.kasten(A @ hin(z=1.3), (9.0, 6.0, 0.35), 'team' if i == 2 else 'weiss', 0.12)
            for a in (-0.30, 0.30):
                S.kasten(auf(((x0 + x1) / 2 + a * 15, v * 25.6, 19.6), (0, v, 0)) @ hin(z=0.6), (1.6, 1.4, 1.8), 'graphit', 0.12)
        # Tuer, Spiegel, Tritt, Scheinwerfer, Haken
        T = auf((23.4, v * 9.15, 22.6), (0, v, 0.16), (-v, 0, 0))
        S.tuer(T, 7.6, 5.0, 'weiss', False)
        S.kasten(T @ hin(0.2, 0.9, 0.7), (4.0, 2.0, 0.2), 'glas', 0.05)
        S.riffel(hin(24.0, v * 20.0, 20.2), 9.0, 8.0)
        S.rohr([(30.4, v * 9.0, 23.0), (32.4, v * 12.4, 24.2), (32.4, v * 12.4, 21.6)], 0.2, 'graphit', 6)
        S.kasten(hin(32.2, v * 12.6, 22.6), (0.6, 2.2, 3.0), 'graphit', 0.15)
        S.kasten(hin(42.0, v * 9.6, 16.2), (2.0, 6.8, 3.0), 'graphit', 0.25)
        S.lampe(hin(43.6, v * 11.2, 16.4), 1.0, korb=False)
        S.lampe(hin(43.6, v * 8.4, 16.4), 1.0, korb=False)
        S.kasten(hin(42.4, v * 6.4, 10.4), (2.4, 1.3, 2.6), 'graphit', 0.2)
        S.rohr([(43.6 + 1.4 * math.cos(q), v * 6.4, 10.2 + 1.2 * math.sin(q)) for q in (math.tau * j / 14 for j in range(15))], 0.34, 'stahl', 7)
        # Kondensatorbank hinten: Flaschen mit Isolatoren und Sammelschiene
        S.kasten(hin(-31.8, v * 19.4, 20.8), (21.4, 6.4, 1.2), 'graphit', 0.2)
        for i in range(5):
            C = hin(-23.4 - i * 4.2, v * 19.4, 21.4)
            S.dreh(C, [(1.8, 0), (1.8, 4.2), (1.5, 4.8), (0.9, 5.1), (0.9, 5.5), (1.2, 5.6), (1.2, 5.8), (0.7, 5.9), (0.7, 6.2), (1.0, 6.3), (1.0, 6.5), (0.5, 6.6), (0.5, 7.2), (0, 7.2)], 'hell', 18)
            S.dreh(C @ hin(z=1.0), [(1.82, 0), (1.95, 0.05), (1.95, 0.9), (1.82, 0.95)], 'graphit', 18, False)
            if an():
                drehteil([(1.9, 2.9), (1.9, 3.3)], 'licht', wo=C, seiten=14, zu=False, schicht='licht')
        S.kasten(hin(-31.8, v * 19.4, 28.4), (18.4, 0.9, 0.4), 'kupfer', 0.08)
        S.rohr([(-22.6, v * 19.4, 28.4), (-19.4, v * 17.6, 28.0), (-17.4, v * 14.0, 24.4), (-16.4, v * 12.4, 21.4)], 0.6, 'gummi', 9, 6)
        # Mitte: Kisten, Leitungen, Oesen
        S.kiste(hin(8.6, v * 21.0, 20.2), (13.0, 6.4, 3.4), 'weiss', 2)
        S.kiste(hin(-6.0, v * 21.4, 20.2), (11.0, 5.6, 2.6), 'plane', 2)
        S.leitung([(14, v * 13.4, 20.4), (4, v * 13.6, 20.4), (-14, v * 14.6, 20.4)], 0.24, 'stahl', 3.4)
        S.oese(hin(13.4, v * 11.4, 20.3))
        S.dreh(auf((-43.6, v * 12.2, 18.4), (-1, 0, 0)), [(0.8, 0), (0.8, 0.6), (0.6, 0.7), (0, 0.75)], 'rot', 12)
    S.luke(hin(23.6, 0, 25.3), 2.6, 'weiss', 6)
    S.panzerplatte(hin(29.2, 0, 25.35), [(-1.6, -7.6), (1.4, -7.4), (1.4, 7.4), (-1.6, 7.6)], 0.35, 'weiss', 2.4, r=0.16)
    S.maschen(auf((43.1, 0, 15.0), (1, 0, 0.1), (0, 1, 0)), 9.0, 2.0, 0.6)
    S.panzerplatte(hin(6.0, 0, 20.4), [(-5.4, -10.4), (8.4, -10.4), (8.4, 10.4), (-5.4, 10.4)], 0.45, 'weiss', 3.0)
    S.deckel(hin(8.0, 0, 20.85), 6.4, 9.0)
    S.gitter(hin(-33.6, 0, 20.4), 11.0, 22.0, 12, 'hell', tief=0.5)
    S.gitter(auf((-43.4, 0, 16.0), (-1, 0, 0), (0, 1, 0)), 17.0, 3.0, 18, 'graphit')
    leuchte((-43.9, 0, 18.4), (0.3, 7.0, 0.45))
    S.antenne(hin(18.4, 7.4, 25.2), 17)
    # Stuetzen: Drehpunkt an der Ecke, in Fahrt hochgeklappt
    for i, (x, v) in enumerate(STUETZEN):
        n = f'STUETZE{i + 1:02d}'
        knochen(n, (x, v * 25.5, 17.0))
        G = dict(knochen=n)
        quader((x, v * 23.0, 17.4), (7.4, 5.0, 6.4), 'graphit', 0.3)
        S.gelenk((x, v * 25.5, 17.0), 2.2, 4.2, (1, 0, 0))
        M = Matrix.Translation((x, v * 25.5, 17.0))
        A = Satz(n)
        zug([(M @ Vector((0, 0, 0)), 2.6, 1.7), (M @ Vector((0, v * 6, 8.5)), 2.4, 1.5), (M @ Vector((0, v * 9, 15.5)), 1.9, 1.2)], 'weiss', seiten=8, eck=0.35, quer=(1, 0, 0), **G)
        a, b = Vector((x, v * 28.0, 20.5)), Vector((x, v * 32.6, 27.6))
        for u in (-1, 1):                                      # Doppelzylinder und Rippen
            A.rohr([a + Vector((u * 2.9, 0, 0)), a.lerp(b, 0.55) + Vector((u * 2.8, 0, 0))], 0.85, 'graphit', 12)
            A.rohr([a.lerp(b, 0.5) + Vector((u * 2.8, 0, 0)), b + Vector((u * 2.4, 0, 3.4))], 0.45, 'stahl', 10)
        for q in (0.25, 0.5, 0.75):
            p = Vector((x, v * 25.5, 17)).lerp(Vector((x, v * 34.5, 32.5)), q)
            A.bolzen(auf(p + Vector((0, v * 1.6, -0.9)), (0, v * 0.86, -0.5)), 0.4)
        F = M @ Matrix.Translation((0, v * 9.4, 16.4)) @ Matrix.Rotation(-0.51 * v, 4, 'X')
        quader((0, 0, 0.6), (9.0, 6.4, 1.2), 'graphit', 0.3, wo=F, **G)
        for u in range(-3, 4):                                 # Krallen und Warnstreifen
            A.kasten(F @ hin(u * 1.35, 0, 1.4), (0.5, 5.8, 0.6), 'stahl', 0.1)
        for w in (-1, 1):
            for u in range(5):
                A.kasten(F @ hin(-3.6 + u * 1.8, w * 3.24, 0.6, roll=0, kipp=30), (0.6, 0.12, 1.2), 'gelb')
        A.gelenk(F @ Vector((0, 0, -0.6)), 1.4, 2.2, (1, 0, 0))
        A.fertig()
    S.fertig()
    f.rauch((-34, 4, 24), (28, -6, 25), (-12, 6, 32), (36, 5, 18))


def geschuetz():
    knochen('TURRET', DREH)
    knochen('TURRETEL', NEIG, 'TURRET')
    knochen('SCHIENE', (0, 0, Z), 'TURRETEL')
    knochen('BARREL01', (4, 0, Z), 'SCHIENE')
    knochen('WEAPONA01', (62, 0, Z), 'BARREL01')
    T, E, B = (dict(knochen=n) for n in ('TURRET', 'TURRETEL', 'BARREL01'))
    wrack = f.schaden() == 2
    if wrack:
        W = Matrix.Translation((0, 0, Z)) @ Matrix.Rotation(0.16, 4, 'Y') @ Matrix.Rotation(0.10, 4, 'Z') @ Matrix.Translation((0, 0, -Z))
    else:
        W = Matrix()
    S, L, R = Satz('TURRET'), Satz('TURRETEL'), Satz('BARREL01', wo=W)
    drehteil([(13, 20.2), (13, 22.4), (12.2, 23.4), (0, 23.4)], 'graphit', wo=hin(DREH.x), seiten=36, **T)
    for i in range(24):
        S.bolzen(hin(DREH.x, 0, 22.3, dreh=i * 15) @ hin(12.6, 0, 0.3), 0.24)
    S.riffel(hin(-4.4, 0, 23.4), 5.4, 12.0)
    for v in (1, -1):
        # Lafette: durchbrochene Wangen mit Lager
        f.wange([(-1, 23.2), (-27.4, 23.2), (-26, 30), (-21, 35.6), (-14.6, 35.6), (-5, 28)], v * 7.0, v * 9.8, 'weiss', 0.3, 0.03, **T)
        A = auf((-15.6, v * 9.8, 27.2), (0, v, 0))
        S.panzerplatte(A, umriss(A, [(-4.6, 24.0), (-3.8, 26.6), (-8.6, 29.0), (-12.6, 27.6), (-12.6, 24.0)]), 0.5, 'team', 2.2, r=0.17)
        S.gitter(auf((-21.4, v * 9.75, 26.0), (0, v, 0)), 5.6, 3.0, 7, 'graphit', tief=0.4)
        Q = auf((NEIG.x, v * 9.8, NEIG.z), (0, v, 0))
        S.dreh(Q, [(3.3, 0), (3.3, 0.9), (2.8, 1.3), (1.4, 1.4), (1.2, 2.0), (0, 2.0)], 'graphit', 26)
        for i in range(10):
            S.bolzen(Q @ hin(dreh=i * 36) @ hin(2.4, 0, 1.3), 0.18)
        S.rohr([(-6.0, v * 5.8, 24.6), (-8.4, v * 5.9, 28.0)], 1.0, 'graphit', 12)            # Richtzylinder
        S.rohr([(-8.0, v * 5.9, 27.4), (-10.6, v * 6.0, 31.0)], 0.55, 'stahl', 10)
        S.rohr([(-25.6, v * 5.0, 23.6), (-29.4, v * 6.0, 26.0), (-31.4, v * 5.6, 30.0), (-30.4, v * 5.0, 32.4)], 0.6, 'gummi', 9, 6)
        # Wiege: Seitenplatten, Rueckholzylinder, Leitungen
        A = auf((-20, v * 5.4, Z), (0, v, 0))
        L.panzerplatte(A, umriss(A, [(-11.0, Z - 3.4), (-11.0, Z + 3.4), (-33, Z + 3.4), (-33, Z - 3.4)]), 0.5, 'weiss', 2.8)
        L.rohr([(-31, v * 6.6, Z - 3.2), (-13, v * 6.6, Z - 3.2)], 1.15, 'graphit', 14)
        L.rohr([(-14, v * 6.6, Z - 3.2), (-3.4, v * 6.6, Z - 3.2)], 0.62, 'stahl', 12)
        for x in (-28.6, -16.0):
            L.kasten(hin(x, v * 6.3, Z - 3.0), (1.6, 2.4, 3.2), 'graphit', 0.25)
        L.rohr([(-34, v * 3.2, Z + 3.8), (-39.6, v * 4.8, Z + 4.4), (-34, v * 6.4, Z + 5.4), (-22, v * 6.0, Z + 3.4)], 0.6, 'gummi', 9, 6)
        L.rohr([(-34, v * 2.2, Z + 4.0), (-38.4, v * 3.2, Z + 5.6), (-33, v * 4.6, Z + 6.2), (-20, v * 4.4, Z + 4.8)], 0.42, 'kupfer', 8, 6)
        L.oese(hin(-9.4, v * 3.8, Z + 4.7))
    quader((-18, 0, Z), (32, 10.8, 9.2), 'weiss', 0.4, **E)
    quader((-36, 0, Z), (5, 9, 7.6), 'graphit', 0.5, **E)
    X = hin(-38.4, 0, Z) @ Matrix.Rotation(-1.5708, 4, 'Y')
    L.dreh(X, [(3.4, 0), (3.4, 1.0), (2.8, 1.5), (2.6, 1.5), (2.4, 0.6), (0, 0.6)], 'hell', 28)
    for i in range(12):
        L.bolzen(X @ hin(dreh=i * 30) @ hin(3.0, 0, 1.3), 0.2)
    if an():
        drehteil([(2.3, 0.7), (0, 0.8)], 'licht', wo=X, seiten=18, schicht='licht', **E)
    L.panzerplatte(hin(-18, 0, Z + 4.6), [(-10.4, -4.0), (8.4, -4.0), (8.4, 4.0), (-10.4, 4.0)], 0.5, 'team', 2.8)
    for i in range(7):                                         # Kuehlrippen mit Lichtspalt
        L.kasten(hin(-26.6 + i * 2.3, 0, Z + 5.7), (0.6, 6.0, 1.4), 'graphit', 0.1)
    leuchte((-19.7, 0, Z + 5.2), (15.0, 1.0, 0.3), **E)
    L.deckel(hin(-31.0, 0, Z + 4.6), 4.4, 6.4)
    # Zwei Schienen mit Rippen, Klammern, Speisekabeln; in Fahrt halb in der Wiege
    auseinander = 1.6 if f.schaden() else 0
    for v in (1, -1):
        zug([((-33, v * 2.7, Z), 3.2, 1.2), ((-8, v * 2.7, Z), 3.2, 1.2), ((22, v * 2.6, Z), 2.9, 1.1), ((61, v * (2.4 + (auseinander if v > 0 else 0)), Z), 2.1, 0.9)], 'weiss', seiten=12, eck=0.32, quer=(0, 0, 1), wo=W, **B)
        for x in range(9, 58, 3):
            if (x - 4) % 10 > 1:
                q = (x + 8) / 69
                R.kasten(hin(x, v * (3.95 - 0.55 * q), Z), (0.7, 0.5, 4.4 - 1.5 * q), 'graphit', 0.1)
        R.rohr([(-31, v * 2.4, Z + 3.5), (6, v * 2.4, Z + 3.5), (30, v * 2.2, Z + 3.2), (57, v * 1.8, Z + 2.5)], 0.36, 'gummi', 8)
        R.rohr([(-31, v * 2.4, Z - 3.5), (6, v * 2.4, Z - 3.5), (30, v * 2.2, Z - 3.2), (57, v * 1.8, Z - 2.5)], 0.30, 'stahl', 8)
    leuchte((14, 0, Z), (90, 2.2, 0.9), wo=W, **B)
    for x in (-31, -23, -15, -6.4):                            # Schlitten: steckt in Fahrt in der Wiege, ausgefahren sichtbar
        quader((x, 0, Z), (1.8, 8.0, 7.4), 'graphit', 0.25, wo=W, **B)
        for v in (1, -1):
            R.kasten(hin(x, v * 4.2, Z), (1.2, 0.6, 3.0), 'stahl', 0.1)
    for i in range(6):                                         # Klammern: kantiger Rahmen mit Isolatoren und Bolzen
        x, b, h = 4 + i * 10.4, 10.0 - i * 0.55, 8.6 - i * 0.5
        quader((x, 0, Z + h / 2 - 0.5), (2.2, b, 1.2), 'graphit', 0.25, wo=W, **B)
        quader((x, 0, Z - h / 2 + 0.5), (2.2, b, 1.2), 'graphit', 0.25, wo=W, **B)
        for v in (1, -1):
            quader((x, v * (b / 2 - 0.4), Z), (2.2, 1.0, h - 1.6), 'graphit', 0.25, wo=W, **B)
            for u in (-1, 1):
                R.bolzen(auf((x, v * (b / 2 + 0.1), Z + u * h * 0.36), (0, v, 0)), 0.28)
            R.dreh(hin(x, v * b * 0.26, Z + h / 2), [(0.6, 0), (0.6, 0.5), (0.8, 0.6), (0.8, 0.8), (0.5, 0.9), (0.5, 1.2), (0.7, 1.3), (0.7, 1.5), (0, 1.6)], 'hell', 14)
        R.kasten(hin(x, 0, Z + h / 2 + 1.7), (0.7, b * 0.62, 0.3), 'kupfer', 0.06)
    X = hin(59.6, 0, Z) @ VORN                                # Muendungsblock mit Fenstern
    for u in (-1, 1):
        quader((59.4, 0, Z + u * 2.6), (4.4, 7.2, 1.2), 'team', 0.3, wo=W, **B)
        quader((59.4, u * 3.3, Z), (4.4, 1.0, 4.4), 'graphit', 0.25, wo=W, **B)
        R.reihe((58.0, -2.4, Z + u * 3.2), (58.0, 2.4, Z + u * 3.2), 3, (0, 0, u), 0.2)
    # Zielmast: Gittermast mit Optik und Radar
    m = 43 if not wrack else 37
    S.rohr([(-24, 8.6, 30), (-24, 8.6, m)], 0.7, 'graphit', 12)
    for z in range(32, m - 1, 3):
        S.dreh(hin(-24, 8.6, z), [(0.7, 0), (1.05, 0.05), (1.05, 0.6), (0.7, 0.65)], 'stahl', 14, False)
    if not wrack:
        S.kasten(hin(-23, 8.6, 44.6), (5, 4.4, 3.4), 'weiss', 0.35, (0.9, 0.9))
        for y in (7.6, 9.7):
            S.dreh(hin(-20.4, y, 44.8) @ VORN, [(0.85, 0), (0.85, 0.5), (0.68, 0.5), (0.6, 0.1), (0, 0.1)], 'glas', 16)
        S.rohr([(-24.6, 8.0, 43), (-26.0, 7.0, 40), (-25.4, 7.4, 34)], 0.26, 'gummi', 6, 6)
        S.antenne(hin(-24.4, -8.4, 32.8), 15)
    S.fertig()
    L.fertig()
    R.fertig()


def bewegung():
    """Bild 0-40 Stuetzen, 18-59 Schiene."""
    K = []
    def weich(t):
        t = min(1, max(0, t))
        return t * t * (3 - 2 * t)
    for i, (x, v) in enumerate(STUETZEN):
        K.append((f'STUETZE{i + 1:02d}', k.w.ANIM_CHANNEL_Q, [(math.sin(-v * KLAPP * weich(b / 38) / 2), 0, 0, math.cos(v * KLAPP * weich(b / 38) / 2)) for b in range(BILDER)]))
    K.append(('SCHIENE', k.w.ANIM_CHANNEL_X, [WEG * weich((b - 18) / 41) for b in range(BILDER)]))
    return BILDER, K


def baue(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden)
    wanne()
    geschuetz()
    if schaden < 2:
        for v in (1, -1):
            schrift('155', auf((36.0, v * 9.6, 18.0), (0.1, v, 0.1), (-v, 0, 0)), 2.4)


if __name__ == '__main__':
    f.haupt('JGMART', baue, bewegung, dict(abstand=210, hoehe=16))
