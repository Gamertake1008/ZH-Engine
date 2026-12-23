"""Bulldozer von General Mercer: grosses Raeumschild, vier Raeder, zwei Schweissarme.

  blender -b --factory-startup -P bulldozer.py -- <Ordner> <Zustand 0|1|2> 0 [groesse] [proben] [schaubild.png]      Modelle JGMDOZ, JGMDOZD, JGMDOZE

Bewegung (60 Bilder, laeuft beim Bauen): Schild senkt sich, schiebt und hebt sich wieder, die Arme arbeiten. Bild 0 = Fahrt.
Knochen: SCHILD, ARM01/02 (Schulter), HAND01/02 (Ellbogen), EXHAUSTFX01 (Abgas), DIRTFX01 (fallende Erde), TIRE01-04.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import fahrwerk as f  # noqa: E402
import laserfahrzeug  # noqa: E402
from baukasten import Matrix, Vector, drehteil, knochen, quader  # noqa: E402
from detail import Satz, auf, hin  # noqa: E402
from laserfahrzeug import umriss  # noqa: E402
from teile import an, leuchte  # noqa: E402

VORN = Matrix.Rotation(1.5708, 4, 'Y')
GELENK = Vector((18, 0, 11.0))
SCHULTER, ELLE = Vector((-14, 14.0, 29)), Vector((8, 15.5, 41))
BILDER = 60


def koerper():
    S = Satz()
    laserfahrzeug.fahrgestell(S, achsen=(22, -28), r=10.2, spur=19.0, laenge=(34, -42))
    # Vorderwagen, Kabine, Motorraum hinten
    f.rumpf([(34, 11, 8.6), (34, 20, 8.2), (25, 24.4, 9.0), (-6, 24.4, 10.0), (-6, 11, 10.0)], 'weiss', 0.25)
    f.rumpf([(-8, 11, 11.0), (-8, 28.4, 10.8), (-34, 27.0, 10.4), (-42, 21, 10.0), (-42, 11, 10.4)], 'weiss', 0.25)
    f.rumpf([(15.4, 24.2, 8.8), (15.0, 27.0, 8.7), (10.0, 38, 7.4), (-7, 38, 7.6), (-7.6, 24.2, 9.0)], 'weiss', 0.22)
    # Kabine: Scheiben in verschraubten Rahmen, Schutzgitter, Tuer, Ueberrollbuegel
    F = auf((12.4, 0, 32.4), (0.91, 0, 0.414), (0, 1, 0))       # Frontscheibe: x quer, y nach oben
    S.panzerplatte(F, [(-7.4, -4.8), (7.4, -4.8), (6.6, 4.9), (-6.6, 4.9)], 0.45, 'graphit', 2.0, r=0.17)
    S.kasten(F @ hin(-3.3, 0, 0.5), (5.6, 7.6, 0.16), 'glas', 0.05)
    S.kasten(F @ hin(3.3, 0, 0.5), (5.6, 7.6, 0.16), 'glas', 0.05)
    for i in range(6):
        S.rohr([F @ Vector((-6.4 + i * 2.56, -4.6, 1.5)), F @ Vector((-5.8 + i * 2.32, 4.7, 1.5))], 0.17, 'graphit', 6)
    for y in (-4.6, 0, 4.7):
        S.rohr([F @ Vector((-6.8, y, 1.4)), F @ Vector((6.8, y, 1.4))], 0.24, 'graphit', 6)
    for v in (1, -1):
        T = auf((2.0, v * 8.75, 30.4), (0, v, 0.10), (-v, 0, 0))
        S.tuer(T, 9.6, 12.4, 'weiss')
        S.kasten(auf((-5.4, v * 8.35, 33.0), (0, v, 0.10), (-v, 0, 0)) @ hin(0, 0, 0.1), (2.6, 5.4, 0.3), 'glas', 0.05)
        S.rohr([(15.6, v * 9.0, 24.4), (10.4, v * 8.0, 39.0), (-7.4, v * 8.2, 39.0), (-8.2, v * 9.4, 28.4)], 0.48, 'graphit', 9)       # Buegel
        S.lampe(hin(11.4, v * 5.6, 40.4), 1.15)
        S.lampe(hin(11.4, v * 2.6, 40.4), 0.95, korb=False)
        S.lampe(hin(-7.0, v * 6.0, 40.2, dreh=180), 0.95, korb=False)
        S.lampe(hin(33.8, v * 5.6, 17.8), 1.2)
        # Aufstieg, Handlauf, Trittflaeche
        S.riffel(hin(3.4, v * 13.4, 23.0), 12.0, 7.0)
        S.kasten(hin(3.4, v * 13.0, 21.6), (11.6, 6.4, 2.4), 'graphit', 0.2)
        for z in (12.4, 15.6, 18.8):
            S.riffel(hin(-1.0, v * 14.4, z), 5.4, 2.4)
        for x in (-3.8, 1.8):
            S.kasten(hin(x, v * 14.4, 16.6), (0.35, 2.2, 10.0), 'graphit', 0.08)
        S.rohr([(9.0, v * 16.6, 23.0), (9.0, v * 16.6, 30.0), (7.6, v * 16.6, 31.4), (-1.6, v * 16.6, 31.4), (-2.6, v * 16.6, 30.4), (-2.6, v * 16.6, 23.0)], 0.28, 'gelb', 7)
        S.rohr([(9.0, v * 16.6, 27.0), (-2.6, v * 16.6, 27.0)], 0.2, 'gelb', 6)
        # Motorraum: Gitterklappen seitlich und oben, Platten in Hausfarbe
        A = auf((-25, v * 10.7, 21.6), (0, v, 0.05))
        S.panzerplatte(A, umriss(A, [(-9.4, 14.4), (-9.4, 27.0), (-33.4, 26.0), (-33.4, 14.4)]), 0.6, 'weiss', 3.0)
        S.gitter(auf((-15.2, v * 11.4, 22.0), (0, v, 0.05)), 7.4, 6.4, 8, 'graphit')
        S.kasten(auf((-26.2, v * 11.4, 22.0), (0, v, 0.05)) @ hin(z=0.1), (11.0, 7.4, 0.5), 'team', 0.15)
        for x in (-29.6, -26.2, -22.8):
            S.kasten(auf((x, v * 11.7, 22.0), (0, v, 0.05)) @ hin(z=0.2), (0.4, 7.8, 0.4), 'graphit', 0.08)
        S.gitter(hin(-15.6, v * 5.2, 28.0, kipp=-3), 9.0, 7.0, 10, 'hell', tief=0.5)
        S.deckel(hin(-26.6, v * 5.2, 27.4, kipp=-3), 7.4, 7.0)
        S.oese(hin(-32.6, v * 8.4, 27.0))
        S.kasten(hin(-43.0, v * 8.0, 9.4), (2.2, 1.3, 2.6), 'graphit', 0.2)
        S.dreh(auf((-42.2, v * 9.0, 18.6), (-1, 0, 0)), [(0.9, 0), (0.9, 0.6), (0.7, 0.75), (0, 0.8)], 'rot', 12)
        S.kiste(hin(28.6, v * 5.0, 22.6, kipp=25), (6.4, 6.0, 1.6), 'hell', 1)
    S.panzerplatte(hin(1.4, 0, 38.0), [(-7.6, -6.4), (7.6, -6.2), (7.6, 6.2), (-7.6, 6.4)], 0.6, 'team', 2.6)
    S.maschen(auf((-39.0, 0, 24.3), (-0.6, 0, 0.8), (0, 1, 0)), 14.0, 7.4, 0.8)
    S.geblaese(auf((-42.2, 0, 15.4), (-1, 0, 0)), 3.9, 1.8, 9)
    S.kasten(hin(-43.6, 0, 11.4), (3.0, 26, 2.8), 'graphit', 0.4)                                            # Gegengewicht mit Warnstreifen
    for i in range(8):
        S.kasten(hin(-45.15, -11.4 + i * 3.26, 11.4, roll=38), (0.16, 0.9, 2.7), 'gelb')
    S.dreh(hin(-3, 0, 38.6), [(1.5, 0), (1.5, 0.5), (1.2, 0.6)], 'graphit', 18, False)
    drehteil([(1.1, 39.0), (1.1, 41.0), (0.7, 41.8), (0, 41.8)], 'licht' if an() else 'schwarz', wo=hin(-3, 0, 0), seiten=14, schicht='licht' if an() else 'klein')
    # Auspuff mit Hitzeschild, Luftfilter
    X = hin(-32.0, 7.4, 26.6)
    S.dreh(X, [(1.3, 0), (1.3, 2.0), (2.0, 2.4), (2.0, 7.0), (1.2, 7.4), (1.2, 10.4)], 'stahl', 18, False)
    S.rohr([X @ Vector(p) for p in ((0, 0, 10.0), (-0.4, 0, 11.4), (-2.0, 0, 12.6))], 1.2, 'stahl', 14, 5)
    for z in range(4):
        for i in range(8):
            S.kasten(X @ hin(z=3.2 + z * 1.0, dreh=i * 45 + z * 22) @ hin(2.0, 0, 0), (0.12, 0.6, 0.5), 'schwarz')
    S.dreh(hin(-32.0, -7.4, 26.6), [(0.9, 0), (0.9, 3.4), (2.2, 3.8), (2.4, 4.4), (2.4, 6.6), (1.8, 7.4), (0, 7.6)], 'hell', 22)
    knochen('EXHAUSTFX01', (-34, 7.4, 39.4))
    S.antenne(hin(-36.4, -4.4, 25.6), 15)
    S.fertig()
    f.rauch((-28, 0, 28), (24, -5, 25), (0, 5, 39), (-38, -5, 22))


def schild():
    knochen('SCHILD', GELENK)
    knochen('DIRTFX01', (50, 0, 8), 'SCHILD')
    G = dict(knochen='SCHILD')
    S = Satz('SCHILD')
    b = 29.5
    bogen = [(46.4 - 4.2 * math.sin(math.pi * t) + 0.6 * t, 1.0 + 20.4 * t) for t in (i / 10 for i in range(11))]     # rund gebogenes Blech
    innen = [(x - 1.5, z) for x, z in bogen[::-1]]
    for v0, v1 in ((-b, -10), (-10, 10), (10, b)):
        if f.schaden() == 2 and v1 == b:
            continue
        f.wange(bogen + innen, v0 + 0.12, v1 - 0.12, 'hell', 0.12, **G)
        for z in (3.4, 10.4, 17.6):                            # Verstaerkungen hinten
            S.kasten(hin(41.3, (v0 + v1) / 2, z), (1.6, v1 - v0 - 0.8, 1.3), 'graphit', 0.15)
        for i in range(4):
            y = v0 + 1.6 + i * (v1 - v0 - 3.2) / 3
            f.wange([(44.4, 1.6), (41.6, 2.4), (38.8, 10.4), (41.4, 19.6), (44.6, 20.8), (42.2, 16), (41.0, 11), (42.2, 6)], y - 0.35, y + 0.35, 'graphit', 0.08, **G)
        S.reihe((46.5, v0 + 1.2, 19.2), (46.5, v1 - 1.2, 19.2), 7, (1, 0, 0.1), 0.22)
        # Verschleissbleche auf der Vorderseite
        S.kasten(hin(45.6, (v0 + v1) / 2, 3.4, kipp=-16), (0.5, v1 - v0 - 1.0, 3.2), 'stahl', 0.1)
        S.reihe((46.0, v0 + 1.6, 3.9), (46.0, v1 - 1.6, 3.9), 6, (1, 0, 0.3), 0.26)
    for i in range(9):                                         # Zaehne mit Haltern
        y = -b + 2.4 + i * (2 * b - 4.8) / 8
        S.kasten(hin(46.6, y, 1.7), (3.0, 2.2, 1.9), 'graphit', 0.25)
        S.kasten(hin(49.6, y, 1.2, kipp=96), (1.6, 1.7, 4.4), 'stahl', 0.15, (0.35, 0.8))
        S.bolzen(auf((46.6, y + 1.1, 1.8), (0, 1, 0)), 0.3)
    S.kasten(hin(46.2, 0, 22.0), (2.0, 2 * b - 1, 1.5), 'graphit', 0.25)
    for i in range(18):                                        # Warnstreifen auf der Oberkante
        S.kasten(hin(47.25, -b + 2.4 + i * 3.2, 22.0, roll=38), (0.16, 1.0, 1.4), 'gelb')
    S.maschen(auf((45.4, 0, 25.2), (1, 0, 0.0), (0, 1, 0)), 26.0, 4.6, 1.3, r=0.12)                             # Schuettgitter
    for v in (1, -1):
        f.wange([(41.0, 1.0), (50.0, 1.0), (49.4, 12), (46.9, 22.6), (41.0, 22.6)], v * b, v * (b + 1.0), 'team', 0.18, **G)
        A = auf((45, v * (b + 1.0), 12), (0, v, 0))
        S.panzerplatte(A, umriss(A, [(42.2, 2.6), (48.4, 2.6), (47.8, 11.6), (46.2, 20.8), (42.2, 20.8)]), 0.4, 'team', 2.8)
        # Schubarme mit Hydraulik
        f.wange([(16, 13.6), (30, 11.4), (40.4, 11.8), (40.4, 6.4), (30, 5.2), (16, 8.2)], v * 9.6, v * 12.6, 'weiss', 0.3, **G)
        S.gelenk((GELENK.x, v * 11.1, GELENK.z), 3.0, 2.0)
        S.gelenk((38.8, v * 11.1, 9.0), 2.2, 2.0)
        for x in (22, 28, 34):
            S.bolzen(auf((x, v * 12.6, 8.6), (0, v, 0)), 0.3)
        S.rohr([(22, v * 7.0, 17.6), (34, v * 7.6, 16.6)], 1.15, 'graphit', 14)
        S.dreh(auf((34, v * 7.6, 16.6), (12, v * 0.6, -1)), [(1.4, -0.8), (1.4, 0.3), (0.6, 0.5)], 'graphit', 14, False)
        S.rohr([(33, v * 7.55, 16.7), (39.4, v * 8.0, 16.2)], 0.62, 'stahl', 12)
        S.gelenk((39.4, v * 8.0, 16.2), 1.2, 1.2)
        S.rohr([(20, v * 8.4, 18.4), (25, v * 9.4, 19.6), (32, v * 9.0, 18.0)], 0.34, 'gummi', 7, 6)
        S.rohr([(b * 0 + 45.8, v * (b - 0.6), 22), (45.8, v * (b - 0.6), 31)], 0.16, 'gelb', 6)                    # Peilstangen
        S.dreh(hin(45.8, v * (b - 0.6), 31), [(0.2, 0), (0.5, 0.4), (0.4, 1.0), (0, 1.2)], 'gelb', 10)
    S.fertig()


def arme():
    """Zwei Schweissarme hinter der Kabine."""
    for i, v in enumerate((1, -1)):
        if f.schaden() == 2 and v < 0:
            continue
        a, h = f'ARM{i + 1:02d}', f'HAND{i + 1:02d}'
        s, e = Vector((SCHULTER.x, v * SCHULTER.y, SCHULTER.z)), Vector((ELLE.x, v * ELLE.y, ELLE.z))
        knochen(a, s)
        knochen(h, e, a)
        R, A, H = Satz(), Satz(a), Satz(h)
        quader((s.x, v * 12.6, 24.4), (8.0, 5.4, 4.6), 'graphit', 0.3)
        R.dreh(hin(s.x, s.y, 26.4), [(3.4, 0), (3.4, 1.0), (2.6, 1.4), (0, 1.4)], 'graphit', 24)
        for u in (-1, 1):
            R.kasten(hin(s.x, s.y + u * 2.5, 28.6), (3.4, 0.7, 4.4), 'weiss', 0.2, (0.8, 1.0))
        A.gelenk(s, 1.9, 1.9)
        A.armglied(s, e, 3.4, 3.0)
        f.zug_grob(s, e, 1.3, a)
        H.gelenk(e, 1.9, 2.1)
        z = e + Vector((21, v * 1.0, -9))
        H.armglied(e, z, 3.0, 2.5, 'team')
        f.zug_grob(e, z, 1.1, h)
        D = auf(z, (0.72, 0, -0.69), (0.69, 0, 0.72))
        H.dreh(D, [(0, -1.6), (1.4, -1.4), (1.7, -0.6), (1.7, 0.8), (1.1, 1.4), (1.1, 3.4), (0.7, 4.0), (0.7, 5.6), (0.4, 6.2)], 'graphit', 20, False)
        for j in range(4):
            H.dreh(D @ hin(z=1.6 + j * 0.45), [(1.1, 0), (1.45, 0.04), (1.45, 0.22), (1.1, 0.26)], 'kupfer', 20, False)
        H.kasten(D @ hin(1.7, 0, 2.6, kipp=-14), (0.4, 3.4, 3.0), 'glas', 0.1)                                       # Blendschutz
        H.rohr([D @ Vector(p) for p in ((-1.4, 0, 0), (-2.4, 0, 2.0), (-1.2, 0, 4.4))], 0.26, 'gummi', 6, 5)
        if an():
            k.kugel(D @ Vector((0, 0, 6.4)), 0.7, 'licht', 12, 8, schicht='licht', knochen=h)
        R.fertig()
        A.fertig()
        H.fertig()


def bewegung():
    def q(achse, w):
        s = math.sin(w / 2)
        return (achse[0] * s, achse[1] * s, achse[2] * s, math.cos(w / 2))
    t = [b / (BILDER - 1) for b in range(BILDER)]
    K = [('SCHILD', k.w.ANIM_CHANNEL_Q, [q((0, 1, 0), 0.05 * math.sin(math.pi * x) - 0.42 * math.sin(math.pi * max(0, 2 * x - 1)) ** 2) for x in t])]
    for i in range(2):
        p = i * 1.3
        K.append((f'ARM{i + 1:02d}', k.w.ANIM_CHANNEL_Q, [q((0, 1, 0), 0.30 * math.sin(math.pi * x) ** 2 * (1 + 0.4 * math.sin(x * 14 + p))) for x in t]))
        K.append((f'HAND{i + 1:02d}', k.w.ANIM_CHANNEL_Q, [q((0, 1, 0), 0.34 * math.sin(math.pi * x) ** 2 * (1 + 0.6 * math.sin(x * 17 + p))) for x in t]))
    return BILDER, K


def baue(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden)
    koerper()
    schild()
    arme()


if __name__ == '__main__':
    f.haupt('JGMDOZ', baue, bewegung, dict(hoehe=16))
