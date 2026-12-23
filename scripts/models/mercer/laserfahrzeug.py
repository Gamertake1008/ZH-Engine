"""Laser-Fahrzeug von General Mercer (Luftabwehr, auch gegen Infanterie): gepanzerter Gelaendewagen auf vier Raedern.

  blender -b --factory-startup -P laserfahrzeug.py -- <Ordner> <Zustand 0|1|2> 0 [groesse] [proben] [schaubild.png]     Wagen JGMLAS, JGMLASD, JGMLASE
  blender -b --factory-startup -P laserturm.py -- ...                                                                    Aufbau JGMLAT, JGMLATD

Der Aufbau ist im Spiel ein eigenes Objekt (wie beim Avenger) und sitzt auf FIREPOINT01. Vom Wagen selbst schiesst der kleine
Laser auf dem Dach (Knochen TURRETFX03). Muendungen des Aufbaus: TURRETFX01/02.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import fahrwerk as f  # noqa: E402
from baukasten import Matrix, Vector, drehteil, knochen, lage, quader, zug  # noqa: E402
from detail import Satz, auf, hin  # noqa: E402
from feinheit import schrift  # noqa: E402
from teile import an, leuchte  # noqa: E402

SITZ = (-19, 0, 26.0)
VORN = Matrix.Rotation(1.5708, 4, 'Y')


def umriss(M, P):
    """Umriss in Weltkoordinaten [(x, z)] auf die Lage M einer senkrechten Flaeche umrechnen, Umlauf richtig herum."""
    X, Y = M.to_3x3().col[0], M.to_3x3().col[1]
    l, h = (1 if X.x > 0 else -1), (1 if Y.z > 0 else -1)
    m = M.translation
    Q = [(l * (x - m.x), h * (z - m.z)) for x, z in P]
    flaeche = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(Q, Q[1:] + Q[:1]))
    return Q if flaeche > 0 else Q[::-1]


def fahrgestell(S, achsen=(29, -27), r=8.6, spur=18.5, laenge=(42, -42), kasten=True):
    """Leiterrahmen mit Achsen, Federbeinen, Radhaeusern und vier Raedern; auch fuer Naniten-Drohne und Bulldozer."""
    m, l = (laenge[0] + laenge[1]) / 2, laenge[0] - laenge[1]
    quader((m, 0, 9.4), (l - 4, 15, 5), 'graphit', 0.3)
    for v in (1, -1):
        S.kasten(hin(m, v * 7.9, 8.0), (l - 2, 1.2, 3.4), 'graphit', 0.15)
        S.reihe((laenge[0] - 3, v * 8.5, 8.0), (laenge[1] + 3, v * 8.5, 8.0), 22, (0, v, 0), 0.18)
    S.rohr([(achsen[0], 0, r - 1), (achsen[1], 0, r - 1)], 0.9, 'stahl', 10)            # Kardanwelle
    S.dreh(hin(m, 0, r - 1) @ VORN, [(0, -4), (2.6, -3), (3.0, 0), (2.6, 3), (0, 4)], 'graphit', 16)
    for i, x in enumerate(achsen):
        S.dreh(hin(x, 0, r), [(0, -3.4), (2.6, -2.2), (3.4, 0), (2.6, 2.2), (0, 3.4)], 'graphit', 18)           # Differenzial
        S.rohr([(x, -spur + 2, r), (x, spur - 2, r)], 1.25, 'graphit', 12)
        for v in (1, -1):
            f.rad_fein(f'TIRE{i * 2 + (1 if v > 0 else 2):02d}', x, v * spur, r, 7.4)
            for a in (-2.6, 2.6):
                S.feder((x + a, v * 12.6, r + 0.6), (x + a * 1.2, v * 10.8, r + 9.6), 1.1)
            S.rohr([(x - 11, v * 7.6, 7.4), (x - 1.2, v * 13.2, r - 0.6)], 0.62, 'stahl', 8)                      # Laengslenker
            S.rohr([(x + 2.8, v * 3, r + 0.4), (x + 2.8, v * 14.0, r + 0.2)], 0.42, 'stahl', 7)
            # Radhaus: kantiger Kotfluegel mit Falz, Schrauben und Gummilippe
            g = r / 8.6
            B = [(12.0, 11.0), (9.2, 19.2), (4.6, 21.6), (-4.6, 21.6), (-9.2, 19.2), (-12.0, 11.0), (-10.8, 11.0), (-8.3, 18.3), (-4.2, 20.5), (4.2, 20.5), (8.3, 18.3), (10.8, 11.0)]
            B = [(a * g, 11 + (b - 11) * g) for a, b in B]
            f.wange(B, v * 12.6, v * (spur + 4.4), 'weiss', 0.16, wo=Matrix.Translation((x, 0, 0)))
            f.wange([(a * 1.03, b + 0.15) for a, b in B[:6]] + [(a * 0.96, b - 0.5) for a, b in B[6:]], v * (spur + 4.2), v * (spur + 5.0), 'graphit', 0.1, wo=Matrix.Translation((x, 0, 0)))
            for a, b in ((-3.0 * g, 21.6), (3.0 * g, 21.6)):
                S.reihe((x + a, v * 14.0, 11 + 10.6 * g), (x + a, v * (spur + 3.6), 11 + 10.6 * g), 5, r=0.16)
            S.kasten(hin(x - 11.7 * g, v * (spur - 0.6), 8.0, kipp=8), (0.3, 7.4, 5.4), 'gummi', 0.08)
    for i, x in ((1, achsen[0]), (3, achsen[1])):
        for v in (1, -1):
            knochen(f'TREADFX{i if v > 0 else i + 1:02d}', (x - 6, v * spur, 0))


def wagen():
    S = Satz()
    fahrgestell(S)
    # Kabine: kantig wie ein Minenschutzfahrzeug, V-foermiger Boden
    f.rumpf([(44, 10.5, 9.4), (42, 7.0, 9.4), (4, 7.0, 11.0), (3, 11, 13.4), (3, 28.0, 11.4), (19, 28.6, 10.8), (27.5, 21.2, 11.6), (43, 18.4, 9.6)], 'weiss', 0.25)
    # Pritsche
    f.rumpf([(3, 11, 13.6), (-42, 11, 13.6), (-43, 13, 13.4), (-43, 21.0, 13.2), (3, 21.0, 13.6)], 'weiss', 0.22)
    # Motorhaube: Platten, Gitter, Klappen; Kuehlergrill und Ramme vorn
    HAUBE = (0.178, 0, 0.984)
    def haube(x):
        return 21.2 - (x - 27.5) * 0.1806
    def auf_haube(x, y):
        return auf((x, y, haube(x)), HAUBE)
    for v in (1, -1):
        S.panzerplatte(auf_haube(35.4, v * 4.9), [(-6.6, -4.0), (6.6, -3.4), (6.6, 3.4), (-6.6, 4.0)], 0.5, 'weiss', 2.6)
        S.gitter(auf_haube(36.4, v * 4.7) @ hin(z=0.5), 7.0, 3.8, 9, 'graphit', tief=0.4)
        S.griff(auf_haube(30.4, v * 5.2) @ hin(z=0.5, dreh=90), 2.4, 0.6)
        S.lampe(hin(43.4, v * 7.0, 15.6), 1.5)
        S.dreh(hin(43.2, v * 7.0, 12.2) @ VORN, [(0.8, 0), (0.8, 0.5), (0.6, 0.6), (0, 0.7)], 'gelb', 12)
        S.kasten(hin(45.6, v * 8.2, 9.2), (2.4, 1.3, 2.6), 'graphit', 0.2)
        S.rohr([(47.0 + 1.3 * math.cos(q), v * 8.2, 8.8 + 1.1 * math.sin(q)) for q in (math.tau * j / 14 for j in range(15))], 0.32, 'stahl', 7)
    S.maschen(auf((43.4, 0, 14.6), (1, 0, 0.1), (0, 1, 0)), 9.6, 5.0, 0.7)
    S.kasten(hin(45.6, 0, 11.0), (2.8, 27, 3.0), 'graphit', 0.45)                                               # Stossfaenger mit Winde
    for i in range(8):
        S.kasten(hin(47.05, -11.4 + i * 3.26, 11.0, roll=38), (0.16, 0.9, 2.9), 'gelb')
    S.rohr([(46.4, -10, 12.2), (47.6, -9.4, 17.4), (47.6, 9.4, 17.4), (46.4, 10, 12.2)], 0.55, 'graphit', 9)
    for y in (-3.6, 3.6):
        S.rohr([(46.6, y, 12.2), (47.6, y, 17.4)], 0.42, 'graphit', 8)
    S.dreh(hin(45.4, 0, 13.4, roll=90), [(1.5, -2.6), (1.5, -2.3), (0.8, -2.2), (0.8, 2.2), (1.5, 2.3), (1.5, 2.6), (0, 2.6)], 'stahl', 14)
    # Frontscheiben: zwei gepanzerte Scheiben im Rahmen, Wischer
    F = auf((23.2, 0, 25.0), (0.656, 0, 0.754))                 # Flaeche der Scheibe
    for v in (1, -1):
        S.panzerplatte(F @ hin(0, v * 5.3, 0), [(-4.6, -4.4), (4.4, -4.6), (4.4, 4.6), (-4.6, 4.4)], 0.55, 'graphit', 2.0, r=0.17)
        S.kasten(F @ hin(0, v * 5.3, 0.62), (6.4, 6.8, 0.16), 'glas', 0.05)
        S.rohr([F @ Vector(p) for p in ((4.2, v * 3.0, 0.9), (1.2, v * 5.2, 1.0), (-2.4, v * 5.8, 0.9))], 0.12, 'graphit', 5)
        # Tuer, Trittbrett, Spiegel, Fallrohre
        T = auf((11.4, v * 11.35, 20.6), (0, v, 0.02))
        h = 1 if T.to_3x3().col[1].z > 0 else -1
        S.tuer(T if h > 0 else T @ hin(dreh=180), 11.2, 13.4, 'weiss')
        S.riffel(hin(10.6, v * 14.2, 11.0), 11.0, 3.2)
        for x in (6.4, 14.8):
            S.rohr([(x, v * 10, 10.0), (x, v * 14.6, 10.8)], 0.3, 'graphit', 6)
        S.rohr([(18.8, v * 11.0, 24.6), (20.4, v * 15.4, 25.6), (20.4, v * 15.4, 22.0)], 0.22, 'graphit', 6)
        S.kasten(hin(20.0, v * 15.6, 23.6), (0.7, 2.6, 4.0), 'graphit', 0.18)
        S.kasten(hin(19.6, v * 15.6, 23.6), (0.12, 2.1, 3.4), 'glas')
        S.griff(auf((17.8, v * 10.9, 27.4), (0, v, 0.3), (0, 0, 1)), 2.6, 0.7)
    S.panzerplatte(hin(14.6, 0, 28.45, kipp=-2), [(-2.6, -9.6), (3.4, -9.4), (3.4, 9.4), (-2.6, 9.6)], 0.4, 'weiss', 2.8)
    S.luke(hin(7.6, 5.0, 28.2), 2.6, 'weiss')
    S.panzerplatte(hin(7.0, -5.2, 28.2), [(-3.0, -3.6), (3.0, -3.6), (3.0, 3.6), (-3.0, 3.6)], 0.4, 'team', 2.4)
    for i in range(5):                                         # Lichtbalken auf dem Dach
        S.lampe(hin(19.2, -6.4 + i * 3.2, 30.0), 0.85, korb=False)
    S.rohr([(18.6, -8.2, 29.0), (18.6, 8.2, 29.0)], 0.26, 'graphit', 6)
    # Pritsche: Drehkranz, Akkubloecke, Kondensatoren, Kabel, Leiter
    drehteil([(10.5, 20.6), (10.5, 23.6), (9.6, 25.2), (9.0, 26.0), (0, 26.0)], 'graphit', wo=lage((SITZ[0], 0, 0)), seiten=32)
    for i in range(20):
        S.bolzen(hin(SITZ[0], 0, 23.4, dreh=i * 18) @ hin(10.1, 0, 0), 0.24)
    S.riffel(hin(-1.6, 0, 21.0), 6.4, 20.0)
    for v in (1, -1):
        for i in range(3):
            if f.schaden() and (i, v) == (1, 1):
                continue
            x = -3.0 - i * 5.2 if i < 2 else -40.2
            if i < 2:                                          # Akkukasten in der Seitenwand vor dem Radhaus
                S.kasten(hin(x, v * 14.4, 16.6), (4.8, 2.0, 8.4), 'team' if i else 'weiss', 0.22)
                S.griff(auf((x, v * 15.4, 18.4), (0, v, 0)), 2.6, 0.6)
                for z in (13.8, 15.0, 16.2):
                    S.kasten(hin(x, v * 15.45, z), (3.4, 0.2, 0.4), 'schwarz')
        S.kiste(hin(-39.4, v * 16.8, 11.0), (6.4, 6.6, 9.4), 'weiss', 1)
        X = hin(-36.0, v * 7.6, 23.4) @ VORN                   # Kondensatoren hinten
        S.dreh(X, [(0, -5), (1.8, -4.8), (2.3, -4.2), (2.3, 4.2), (1.8, 4.8), (0, 5)], 'hell', 20)
        for a in range(8):
            S.dreh(X @ hin(z=-3.6 + a * 0.95), [(2.3, 0), (2.8, 0.05), (2.8, 0.28), (2.3, 0.33)], 'graphit', 20, False)
        if an():
            drehteil([(2.38, 4.0), (2.38, 4.4)], 'licht', wo=X, seiten=16, zu=False, schicht='licht')
        S.rohr([(-31.2, v * 7.6, 23.4), (-29.4, v * 7.8, 23.6), (-27.6, v * 6.6, 23.2)], 0.7, 'gummi', 9, 4)
        S.leitung([(1.4, v * 11.8, 21.2), (-12, v * 11.8, 21.2), (-28, v * 11.8, 21.2)], 0.24, 'stahl', 3.6)
        S.dreh(auf((-43.2, v * 9.4, 18.6), (-1, 0, 0)), [(0.9, 0), (0.9, 0.6), (0.7, 0.75), (0, 0.8)], 'rot', 12)
        S.kasten(hin(-43.6, v * 6.0, 10.0), (2.0, 1.2, 2.4), 'graphit', 0.2)
        S.oese(hin(-41.0, v * 11.0, 21.0))
        S.oese(hin(0.6, v * 12.4, 21.0))
    S.tuer(auf((-43.1, 0, 16.6), (-1, 0, 0), (0, -1, 0)), 9.4, 8.0, 'weiss', False)
    S.riffel(hin(-44.2, 0, 11.0), 2.4, 12.0)
    S.kanister(hin(-1.4, 8.4, 21.0, dreh=90), 'plane')
    S.plane(hin(-1.6, -7.4, 21.0, dreh=90), 7.4, 1.3, 'plane', 2)
    leuchte((-43.4, 0, 21.4), (0.3, 7.0, 0.5))
    # Dachlaser gegen Infanterie
    knochen('TURRETFX03', (30.5, 0, 34.3))
    knochen('LAZERSPOT01', (12, 8, 31))
    knochen('LAZERSPOT02', (12, -8, 31))
    G = hin(13.4, 0, 28.8)
    S.dreh(G, [(2.6, 0), (2.6, 0.8), (1.9, 1.2), (1.6, 3.0), (0, 3.0)], 'graphit', 22)
    if f.schaden() < 2:
        for v in (-1, 1):
            S.kasten(G @ hin(0, v * 2.4, 4.8), (3.4, 0.5, 4.2), 'weiss', 0.15, (0.7, 1.0))
            S.bolzen(auf((13.4, v * 2.65, 34.3), (0, v, 0)), 0.5)
        X = hin(0, 0, 34.3) @ VORN
        S.kasten(hin(13.6, 0, 34.3), (8.4, 3.8, 3.8), 'weiss', 0.3)
        S.kasten(hin(12.4, 0, 36.4), (4.4, 2.6, 0.5), 'team', 0.12)
        S.gitter(auf((9.3, 0, 34.3), (-1, 0, 0), (0, 1, 0)), 2.4, 2.4, 4, 'graphit', tief=0.3)
        S.dreh(X, [(1.3, 17.6), (1.6, 18.0), (1.6, 19.4), (1.1, 19.8), (1.1, 26.4), (1.5, 26.8), (1.5, 29.0), (1.1, 29.4), (0.9, 28.8)], 'graphit', 18, False)
        for i in range(6):
            S.dreh(X @ hin(z=20.4 + i * 0.9), [(1.1, 0), (1.7, 0.05), (1.7, 0.35), (1.1, 0.4)], 'stahl', 18, False)
        if an():
            drehteil([(0.95, 28.6), (0.6, 29.2), (0, 29.4)], 'licht', wo=X, seiten=12, schicht='licht')
        S.rohr([(10.4, 1.4, 35.6), (8.4, 2.6, 34.0), (9.6, 2.2, 30.0)], 0.32, 'gummi', 7, 5)
    S.antenne(hin(4.6, -8.6, 28.2), 16)
    S.antenne(hin(4.6, 9.4, 28.2), 10)
    knochen('FIREPOINT01', SITZ)
    S.fertig()
    f.rauch((-34, 4, 22), (24, -6, 22), (-10, 6, 22), (38, 5, 16))


def aufbau():
    """Drehkranz, Gabel und zwei schwere Laser mit Radarschirm dazwischen."""
    knochen('TURRET01', (0, 0, 0))
    knochen('TURRETEL01', (-2, 0, 14.5), 'TURRET01')
    T, E = dict(knochen='TURRET01'), dict(knochen='TURRETEL01')
    S, L = Satz('TURRET01'), Satz('TURRETEL01')
    drehteil([(9.0, 0), (9.0, 1.8), (8.4, 2.6), (0, 2.6)], 'weiss', seiten=32, **T)
    for i in range(18):
        S.bolzen(hin(0, 0, 2.5, dreh=i * 20) @ hin(7.7, 0, 0), 0.24)
        S.kasten(hin(0, 0, 0.9, dreh=i * 20 + 10) @ hin(8.95, 0, 0), (0.4, 1.4, 1.1), 'graphit', 0.1)
    S.deckel(hin(5.2, 0, 2.6), 3.4, 4.6)
    S.kasten(hin(-7.0, 0, 5.2), (3.6, 8.6, 5.4), 'weiss', 0.3)                          # Rechner und Kuehler hinten
    S.gitter(auf((-8.8, 0, 5.4), (-1, 0, 0), (0, 1, 0)), 6.4, 3.4, 8, 'graphit', tief=0.4)
    for v in (1, -1):
        # Gabel aus Platten mit Rippen
        f.wange([(2.6, 2.4), (1.6, 12.0), (0.6, 17.0), (-4.6, 17.0), (-5.4, 12.0), (-6.4, 2.4)], v * 5.0, v * 7.2, 'weiss', 0.25, 0.03, **T)
        A = auf((-2.0, v * 7.2, 7.0), (0, v, 0))
        S.panzerplatte(A, umriss(A, [(0.9, 3.4), (0.4, 11.0), (-4.2, 11.0), (-5.0, 3.4)]), 0.5, 'team', 2.0, r=0.17)
        S.dreh(auf((-2, v * 7.2, 14.5), (0, v, 0)), [(2.7, 0), (2.7, 0.7), (2.2, 1.0), (0, 1.0)], 'graphit', 22)
        for i in range(8):
            S.bolzen(auf((-2, v * 7.9, 14.5), (0, v, 0)) @ hin(dreh=i * 45) @ hin(2.35, 0, 0), 0.17)
        S.rohr([(-6.0, v * 3.4, 6.4), (-7.4, v * 5.4, 10.0), (-7.4, v * 7.4, 13.0), (-7.0, v * 9.0, 14.0)], 0.5, 'gummi', 8, 6)
        S.rohr([(3.0, v * 4.4, 3.0), (1.0, v * 4.4, 11.4)], 0.5, 'graphit', 9)
        S.rohr([(1.4, v * 4.4, 9.4), (0.0, v * 4.4, 13.8)], 0.3, 'stahl', 8)
        # Laser aussen an der Achse
        y = v * 10.8
        X = hin(0, y, 14.5) @ VORN
        f.rumpf([(3.4, 11.8, 2.6), (3.4, 17.2, 2.6), (1.6, 18.0, 2.9), (-9.0, 18.0, 2.9), (-11.2, 16.6, 2.4), (-11.2, 12.4, 2.4), (-9.0, 11.0, 2.9), (1.6, 11.0, 2.9)], 'weiss', 0.22, wo=Matrix.Translation((0, y, 0)), **E)
        A = auf((-4, y + v * 2.9, 14.5), (0, v, 0))
        L.panzerplatte(A, umriss(A, [(1.4, 11.8), (1.4, 17.2), (-8.4, 17.2), (-8.4, 11.8)]), 0.4, 'weiss', 2.4, r=0.16)
        L.gitter(A @ hin(z=0.4), 5.4, 2.4, 7, 'graphit', tief=0.35)
        L.panzerplatte(hin(-4.0, y, 18.0), [(-3.6, -2.0), (3.6, -2.0), (3.6, 2.0), (-3.6, 2.0)], 0.4, 'team', 2.2, r=0.15)
        L.griff(hin(-9.0, y, 18.0), 1.8, 0.6)
        L.dreh(hin(-11.2, y, 14.5) @ Matrix.Rotation(-1.5708, 4, 'Y'), [(2.0, 0), (2.0, 1.2), (1.5, 1.6), (0, 1.6)], 'graphit', 18)
        # Rohr: Optikrohr mit Kuehlringen, Klammern, Linse
        L.dreh(X, [(2.4, 3.2), (2.7, 3.8), (2.7, 6.2), (2.0, 7.0), (2.0, 22.6), (2.5, 23.4), (2.7, 24.4), (2.7, 27.2), (2.4, 28.2), (1.9, 28.2), (1.7, 26.8)], 'hell', 26, False)
        for i in range(8):
            L.dreh(X @ hin(z=8.0 + i * 0.75), [(2.0, 0), (2.8, 0.05), (2.8, 0.30), (2.0, 0.35)], 'stahl', 26, False)
        for z in (15.4, 19.6):
            L.dreh(X @ hin(z=z), [(2.0, 0), (2.6, 0.1), (2.6, 1.0), (2.0, 1.1)], 'graphit', 26, False)
            for i in range(6):
                L.bolzen(X @ hin(z=z + 1.04, dreh=i * 60) @ hin(2.3, 0, 0), 0.13)
        if an():
            for z in (17.2, 21.0):
                drehteil([(2.12, z), (2.12, z + 0.9)], 'licht', wo=X, seiten=18, zu=False, schicht='licht', **E)
            drehteil([(1.75, 27.0), (1.0, 27.7), (0, 27.9)], 'licht', wo=X, seiten=16, zu=False, schicht='licht', **E)
        L.rohr([(-8, y - v * 1.4, 18.0), (-2, y - v * 1.8, 18.9), (4, y - v * 1.0, 17.6), (8, y - v * 0.6, 16.8)], 0.34, 'gummi', 7, 5)
        L.rohr([(5, y, 12.0), (24, y, 12.0)], 0.3, 'stahl', 6)
        for x in (6.0, 15.9, 23.6):
            L.kasten(hin(x, y, 12.3), (0.7, 0.8, 1.0), 'graphit', 0.08)
        L.rohr([(-2, v * 4, 14.5), (-2, v * 8, 14.5)], 1.7, 'stahl', 14)
        knochen(f'TURRETFX{1 if v > 0 else 2:02d}', (28.5, y, 14.5), 'TURRETEL01')
    # Radar zwischen den Rohren: Schirm mit Rippen, Hornstrahler, Kamera
    quader((-3.6, 0, 14.5), (5.6, 6.4, 5.4), 'weiss', 0.3, **E)
    X = hin(1.4, 0, 14.5) @ VORN
    L.dreh(X, [(0, -1.6), (1.4, -1.5), (3.0, -0.8), (4.2, 0.5), (4.5, 1.4), (4.3, 1.4), (3.9, 0.7), (2.8, -0.5), (1.3, -1.2), (0, -1.3)], 'hell', 28, False)
    for i in range(10):
        L.kasten(X @ hin(dreh=i * 36) @ hin(2.6, 0, -1.15, kipp=-38), (3.6, 0.18, 0.5), 'graphit')
    for i in range(3):
        L.rohr([X @ hin(dreh=i * 120) @ Vector(p) for p in ((3.8, 0, 0.9), (0.4, 0, 5.0))], 0.13, 'graphit', 5)
    L.dreh(X @ hin(z=4.6), [(0.6, 0), (0.9, 0.5), (0.9, 1.0), (0, 1.1)], 'graphit', 12)
    L.kasten(hin(-2.0, 0, 18.4), (4.4, 2.8, 2.4), 'graphit', 0.25)
    for y in (-0.65, 0.65):
        L.dreh(hin(0.2, y, 18.5) @ VORN, [(0.55, 0), (0.55, 0.4), (0.42, 0.4), (0.38, 0.1), (0, 0.1)], 'glas', 12)
    S.fertig()
    L.fertig()


def baue(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden)
    wagen()
    if schaden < 2:
        for v in (1, -1):
            schrift('M-21', auf((34, v * 10.6, 17.0), (0, v, 0), (-v, 0, 0)), 3.0)


def baue_turm(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden)
    aufbau()


if __name__ == '__main__':
    f.haupt('JGMLAS', baue)
