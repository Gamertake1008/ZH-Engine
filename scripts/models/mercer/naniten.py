"""Naniten-Reparaturdrohne von General Mercer: unbemannt, vier Raeder, Tank mit leuchtenden Naniten, zwei Spruehkoepfe.

  blender -b --factory-startup -P naniten.py -- <Ordner> <Zustand 0|1|2> 0 [groesse] [proben] [schaubild.png]      Modelle JGMNAN, JGMNAND, JGMNANE
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import fahrwerk as f  # noqa: E402
import laserfahrzeug  # noqa: E402
from baukasten import Matrix, Vector, drehteil, quader  # noqa: E402
from detail import Satz, auf, hin  # noqa: E402
from laserfahrzeug import umriss  # noqa: E402
from teile import an, leuchte  # noqa: E402

VORN = Matrix.Rotation(1.5708, 4, 'Y')


def arm(S, v):
    """Reparaturarm: Drehteller, Ober- und Unterarm, Handgelenk, Spruehkopf nach vorn unten."""
    P = [(15, v * 11.5, 26.4), (5, v * 13.6, 38), (24, v * 14.4, 37), (37, v * 13.0, 27)]
    if f.schaden() and v > 0:
        P = [(15, v * 11.5, 26.4), (4, v * 14.0, 33), (12, v * 20.0, 20)]
    S.dreh(hin(15, v * 11.5, 22.2), [(4.0, 0), (4.0, 1.0), (3.4, 1.4), (3.4, 2.6), (2.6, 3.0), (0, 3.0)], 'graphit', 26)
    for i in range(12):
        S.bolzen(hin(15, v * 11.5, 23.4, dreh=i * 30) @ hin(3.7, 0, -0.1), 0.17)
    for a, b in zip(P, P[1:]):
        S.armglied(a, b, 3.2, 2.7)
        f.zug_grob(a, b, 1.3)
    for p in P[:-1]:
        S.gelenk(p, 2.0, 2.1)
    if an():
        for p in P[1:-1]:
            for u in (1, -1):
                drehteil([(0.8, 2.12), (0, 2.16)], 'licht', wo=auf(p, (0, u, 0)), seiten=14, schicht='licht')
    S.rohr([(9, v * 7, 23.6), (3, v * 9.4, 30), (3, v * 11.6, 38), (9, v * 12.6, 41.2), (18, v * 13.0, 40.4), (27, v * 13.0, 37.4)][:6 if len(P) == 4 else 3], 0.5, 'gummi', 8, 6)
    if len(P) == 4:                                            # Spruehkopf: Flansch, drei Finger, Duese
        p = Vector(P[-1])
        M = auf(p, (0.72, 0, -0.69), (0.69, 0, 0.72))
        S.dreh(M, [(0, -1.8), (1.5, -1.6), (1.9, -0.8), (1.9, 0.8), (1.5, 1.4), (1.5, 2.2), (0.9, 2.6)], 'weiss', 22, False)
        for i in range(8):
            S.bolzen(M @ hin(dreh=i * 45) @ hin(1.72, 0, 0.9), 0.13)
        for i in range(3):
            W = M @ hin(dreh=i * 120 + 60)
            S.kasten(W @ hin(2.3, 0, 1.4, kipp=16), (0.8, 1.3, 3.6), 'graphit', 0.14)
            S.kasten(W @ hin(2.3, 0, 4.4, kipp=-24), (0.6, 1.0, 3.2), 'stahl', 0.12, (0.5, 0.6))
            S.dreh(auf(W @ Vector((2.7, -0.8, 3.0)), W.to_3x3().col[1]), [(0.5, 0), (0.5, 1.6), (0, 1.6)], 'graphit', 10)
        S.dreh(M @ hin(z=2.4), [(0.9, 0), (0.9, 0.7), (0.6, 1.6), (0.5, 1.6)], 'kupfer', 14, False)
        if an():
            k.kugel(M @ Vector((0, 0, 4.0)), 0.75, 'licht', 12, 8, schicht='licht')


def koerper():
    S = Satz()
    laserfahrzeug.fahrgestell(S, achsen=(28, -24), laenge=(40, -38))
    # Kantiger, unbemannter Rumpf, vorn ein Sensorkopf
    f.rumpf([(40, 8.6, 9.6), (43, 12.0, 9.2), (43, 14.6, 8.8), (33, 21.6, 10.4), (24, 22.4, 11.0), (-34, 22.4, 11.6), (-40, 18.6, 11.2), (-41, 10.4, 11.2)], 'weiss', 0.25)
    N = auf((38.4, 0, 17.85), (0.573, 0, 0.819))
    S.panzerplatte(N, [(-5.4, -9.0), (4.6, -8.0), (4.6, 8.0), (-5.4, 9.0)], 0.5, 'weiss', 2.4)
    S.kasten(N @ hin(1.4, 0, 0.7), (4.0, 13.4, 0.8), 'graphit', 0.2)
    S.kasten(N @ hin(1.4, 0, 1.1), (3.0, 12.4, 0.2), 'glas', 0.05)
    for y in (-3.6, 0, 3.6):                                   # drei Kameras hinter der Scheibe
        S.dreh(N @ hin(1.4, y, 1.1), [(1.0, 0), (1.0, 0.5), (0.8, 0.5), (0.7, 0.2), (0, 0.3)], 'graphit', 16)
    leuchte((43.1, 0, 13.3), (0.3, 9.0, 0.5))
    S.kasten(hin(43.6, 0, 9.8), (2.4, 24, 2.8), 'graphit', 0.4)
    for i in range(7):
        S.kasten(hin(44.85, -9.6 + i * 3.2, 9.8, roll=38), (0.16, 0.9, 2.6), 'gelb')
    S.panzerplatte(hin(3.0, 0, 22.4), [(-4.0, -9.6), (6.4, -9.6), (6.4, 9.6), (-4.0, 9.6)], 0.4, 'weiss', 2.8)
    S.deckel(hin(15.6, 0, 22.4), 5.4, 11.0)
    S.riffel(hin(27.0, 0, 21.9, kipp=4), 6.4, 13.0)
    for v in (1, -1):
        S.lampe(hin(42.6, v * 10.6, 12.4), 1.15)
        # Seite: Panzerplatten, Mitte in Hausfarbe mit hellem Kreuz (Reparatur), Gitter
        A = auf((2, v * 11.4, 17.0), (0, v, 0))
        S.panzerplatte(A, umriss(A, [(-9.4, 12.0), (-9.4, 21.4), (13.4, 21.4), (13.4, 12.0)]), 0.7, 'weiss', 2.8)
        S.kasten(A @ hin(z=0.8), (9.2, 8.2, 0.5), 'team', 0.15)
        S.kasten(A @ hin(z=1.05), (6.0, 1.9, 0.4), 'weiss', 0.1)
        for u in (-1, 1):
            S.kasten(A @ hin(0, u * 1.98, 1.05), (1.9, 2.0, 0.4), 'weiss', 0.1)
        for x in (-7.4, 11.4):
            S.maschen(auf((x, v * 12.1, 17.0), (0, v, 0)), 2.4, 6.0, 0.6)
        S.gitter(auf((-40.8, v * 6.0, 14.6), (-1, 0, 0.06), (0, 1, 0)), 6.4, 4.4, 8, 'graphit')
        S.dreh(auf((-40.9, v * 10.2, 17.2), (-1, 0, 0)), [(0.8, 0), (0.8, 0.5), (0.6, 0.65), (0, 0.7)], 'rot', 12)
        S.oese(hin(31.0, v * 8.6, 21.8))
        S.oese(hin(-36.0, v * 9.0, 21.6))
        S.leitung([(22, v * 10.2, 22.6), (4, v * 10.2, 22.6), (-32, v * 10.2, 22.6)], 0.24, 'stahl', 3.4)
        arm(S, v)
    leuchte((-41.1, 0, 18.4), (0.3, 6.0, 0.5))
    # Nanitentank quer ueber dem Heck: Glas im Kaefig, Flansche, Ventile
    M = Matrix.Translation((-19, 0, 31.0)) @ Matrix.Rotation(math.radians(-90), 4, 'X')
    if an():
        drehteil([(6.6, -8.8), (6.6, 8.8)], 'plasma', wo=M, seiten=28, zu=False)
    else:
        drehteil([(6.6, -8.8), (6.6, 8.8)], 'graphit', wo=M, seiten=28)
    for u in (1, -1):
        Q = M @ (Matrix() if u > 0 else Matrix.Rotation(math.pi, 4, 'X'))
        S.dreh(Q, [(6.6, 8.4), (8.0, 8.6), (8.2, 9.0), (8.2, 10.2), (7.6, 10.6), (7.6, 12.6), (7.0, 13.6), (5.4, 14.4), (3.0, 14.8), (2.8, 15.4), (0, 15.5)], 'weiss', 36)
        for i in range(18):
            S.bolzen(Q @ hin(dreh=i * 20) @ hin(7.9, 0, 10.2), 0.19)
        S.dreh(Q, [(7.62, 11.0), (7.75, 11.05), (7.75, 12.1), (7.62, 12.15)], 'team', 36, False)
        S.rohr([Q @ Vector(p) for p in ((0, 0, 15.2), (0, 0, 16.6), (0, 3.0, 17.2), (0, 7.4, 14.4))], 0.7, 'gummi', 9, 5)
    for i in range(8):
        if f.schaden() and i == 2:
            continue
        W = M @ hin(dreh=i * 45 + 22)
        S.kasten(W @ hin(7.4, 0, 0), (0.8, 1.1, 17.4), 'graphit', 0.16)
        for z in (-5, 0, 5):
            S.bolzen(W @ hin(7.8, 0, z, kipp=90), 0.16)
    for z in (-3.4, 3.4):
        S.dreh(M @ hin(z=z), [(7.0, -0.4), (7.7, -0.35), (7.7, 0.35), (7.0, 0.4)], 'graphit', 36, False)
    for y in (-10, 10):                                        # Sattel
        f.wange([(-11.4, 22.4), (-26.6, 22.4), (-25.0, 28.6), (-23.0, 25.4), (-15.0, 25.4), (-13.0, 28.6)], y - 1.2, y + 1.2, 'graphit', 0.2)
        S.reihe((-12.6, y + 1.8, 22.4), (-25.4, y + 1.8, 22.4), 6, r=0.22)
    S.dreh(hin(-31.4, -5.0, 22.4), [(2.4, 0), (2.4, 4.6), (1.8, 5.4), (0.8, 5.7), (0.8, 6.6), (0, 6.6)], 'hell', 22)      # Druckflaschen
    S.dreh(hin(-31.4, 0.6, 22.4), [(2.4, 0), (2.4, 4.6), (1.8, 5.4), (0.8, 5.7), (0.8, 6.6), (0, 6.6)], 'hell', 22)
    S.dreh(hin(-31.4, 6.2, 22.4), [(2.4, 0), (2.4, 4.6), (1.8, 5.4), (0.8, 5.7), (0.8, 6.6), (0, 6.6)], 'rot', 22)
    S.rohr([(-31.4, -5.0, 28.6), (-31.4, -2.2, 29.6), (-31.4, 3.4, 29.6), (-31.4, 6.2, 28.6)], 0.3, 'kupfer', 7, 6)
    S.kiste(hin(-36.8, 0, 21.4), (3.4, 9.0, 2.6), 'plane', 1)
    # Mast mit Ringantenne, verteilt die Naniten
    S.dreh(hin(3, 0, 22.8), [(4.4, 0), (4.4, 0.8), (3.4, 1.3), (2.4, 1.6), (2.0, 3.0), (1.3, 3.4)], 'hell', 28, False)
    for i in range(10):
        S.bolzen(hin(3, 0, 23.6, dreh=i * 36) @ hin(3.9, 0, -0.1), 0.2)
    hoch = 39 if f.schaden() < 2 else 29
    quader((3, 0, (hoch + 23) / 2), (1.8, 1.8, hoch - 23), 'graphit', 0.3)
    for z in range(27, hoch - 1, 3):
        S.dreh(hin(3, 0, z), [(1.2, 0), (1.8, 0.1), (1.8, 0.6), (1.2, 0.7)], 'stahl', 16, False)
    S.rohr([(4.6, 0, 24), (4.8, 0.4, 30), (4.2, 0, hoch - 0.6)], 0.26, 'gummi', 6, 5)
    if f.schaden() < 2:
        R = hin(3, 0, 39, kipp=11 if not f.schaden() else 40)
        ring = [(5.0 * math.cos(q), 5.0 * math.sin(q), 0) for q in (math.tau * i / 40 for i in range(41))]
        S.rohr(ring, 0.62, 'weiss', 10, wo=R)
        S.rohr([(x * 0.86, y * 0.86, 0.1) for x, y, _ in ring], 0.24, 'kupfer', 6, wo=R)
        for i in range(6):
            S.rohr([(0.8, 0, 0), (4.7, 0, 0)], 0.26, 'graphit', 6, wo=R @ hin(dreh=i * 60))
            S.kasten(R @ hin(dreh=i * 60) @ hin(5.0, 0, 0), (1.6, 1.8, 1.5), 'graphit', 0.2)
        S.dreh(R, [(1.6, -1.0), (1.8, 0), (1.4, 0.9)], 'graphit', 18, False)
        if an():
            k.kugel(R @ Vector((0, 0, 0.8)), 1.3, 'licht', 14, 8, schicht='licht')
    S.antenne(hin(-7.6, -7.6, 22.6), 13)
    S.fertig()
    f.rauch((-19, 4, 34), (24, -6, 24), (-34, -6, 24), (36, 5, 18))


def baue(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden)
    koerper()


if __name__ == '__main__':
    f.haupt('JGMNAN', baue)
