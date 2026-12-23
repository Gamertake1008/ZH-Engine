"""Phantom-Schwebepanzer von General Mercer: flach, schnell, zwei Schwebekufen mit Geblaesen und eine Laserlanze.

  blender -b --factory-startup -P phantom.py -- <Ordner> <Zustand 0|1|2> 0 [groesse] [proben] [schaubild.png]      Modelle JGMPHT, JGMPHTD, JGMPHTE
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import fahrwerk as f  # noqa: E402
from baukasten import Matrix, Vector, drehteil, knochen, lage, zug  # noqa: E402
from detail import Satz, auf, hin  # noqa: E402
from feinheit import schrift  # noqa: E402
from teile import an, leuchte  # noqa: E402

DREH, ROHR = Vector((-6, 0, 20.5)), Vector((8, 0, 26.0))
VORN = Matrix.Rotation(1.5708, 4, 'Y')
BUG = (0.33, 0, 0.944)
KUFE = [(43, 3.4), (44.5, 5.6), (30, 14.4), (-27, 15.4), (-40, 14.0), (-43, 11.8), (-41, 7.0), (-34, 4.6), (34, 3.2)]


def bug(x):
    return 20.05 - max(0, x - 12) * 0.33125


def kufe(v, W):
    """Schwebekufe: kantiger Koerper, drei Geblaese oben, Schwebeduesen unten, Triebwerk hinten."""
    S = Satz(wo=W)
    f.wange(KUFE, v * 14.6, v * 25.2, 'weiss', 0.35, 0.03, wo=W)
    for i, x in enumerate((21.5, 3.5, -14.5)):
        S.geblaese(hin(x, v * 19.9, 15.1), 4.3, 2.6, 11)
        M = hin(x, v * 19.6, 3.8, roll=180)                    # Schwebeduese unten
        S.dreh(M, [(5.2, -0.6), (5.4, 0.8), (4.8, 1.5), (4.4, 0.2)], 'graphit', 26, False)
        if an():
            drehteil([(4.4, 0), (0, 0.5)], 'licht', wo=W @ M, seiten=18, schicht='licht', zu=False)
    # Aussenseite: aufgeschraubte Panzerplatten, Mittelstueck in Hausfarbe
    aus = (0, v, 0)
    for i, (x0, x1) in enumerate(((33, 20.6), (19.8, 6.6), (5.8, -7.4), (-8.2, -21.4), (-22.2, -34.5))):
        if f.schaden() and (i, v) in ((1, 1), (3, -1)):
            continue
        z0, z1 = 5.2, 13.6 if i else 12.0
        P = [(x1, z0), (x0, z0), (x0, z1), (x1, z1)]
        if i == 0:
            P = [(x1, z0), (x0 + 5, z0 - 0.4), (x0 + 5, 7.4), (x0 - 2, 12.8), (x1, 13.6)]
        elif i == 4:
            P = [(x1 - 2, 8.4), (x1 + 2, z0), (x0, z0), (x0, z1), (x1 - 2, 12.6)]
        M = auf((0, v * 25.1, 0), aus)
        h, l = (1 if M.to_3x3().col[1].z > 0 else -1), (1 if M.to_3x3().col[0].x > 0 else -1)
        P = [(l * a, h * b) for a, b in P]
        if h * l < 0:
            P = P[::-1]
        S.panzerplatte(M, P, 1.1, 'team' if i == 2 else 'weiss', 3.0)
        xm = (x0 + x1) / 2
        if i in (1, 3):
            S.gitter(M @ hin(l * xm, h * 9.4, 1.1), 6.2, 3.4, 6, 'graphit', tief=0.4)
        elif i == 2:
            for a in (-3.2, 0, 3.2):
                S.kasten(M @ hin(l * (xm + a), h * 9.4, 1.2), (0.5, 6.6, 0.4), 'graphit', 0.08)
    S.rohr([(30, v * 25.6, 4.0), (-32, v * 25.6, 4.2)], 0.5, 'graphit', 8)
    for x in (26, 13, 0, -13, -26):
        S.kasten(hin(x, v * 25.3, 4.2), (1.2, 1.3, 1.6), 'stahl', 0.1)
    leuchte((0, v * 26.0, 3.5), (44, 0.3, 0.45), wo=W)
    # Bug der Kufe: Staublech, Scheinwerfer; oben Klappen, Oesen, Leitungen
    N = auf((36.6, v * 19.9, 10.35), (0.52, 0, 0.854))
    S.panzerplatte(N, [(-5.4, -4.0), (5.0, -3.4), (5.0, 3.4), (-5.4, 4.0)], 0.6, 'weiss', 2.6)
    S.griff(N @ hin(-2.0, 0, 0.6, dreh=90), 3.0, 0.7)
    S.lampe(N @ hin(1.6, v * 1.9, 1.3), 0.85)
    S.lampe(N @ hin(1.6, v * -0.4, 1.3), 0.85)
    for x in (12.5, -5.5):
        S.deckel(hin(x, v * 19.9, 15.0), 3.4, 6.4)
    S.deckel(hin(-23.4, v * 19.9, 15.3), 5.0, 7.0)
    for x in (28.6, -20.0):
        S.oese(hin(x, v * 23.6, 15.0))
    S.leitung([(27, v * 15.2, 14.7), (4, v * 15.2, 15.1), (-26, v * 15.2, 15.6)], 0.24, 'stahl', 3.6)
    S.reihe((28, v * 24.6, 14.7), (-26, v * 24.6, 15.4), 26, r=0.15)
    # Triebwerk hinten mit Nachbrenner, Schubklappen, Seitenruder
    X = hin(-41.5, v * 19.9, 10.6) @ Matrix.Rotation(-1.5708, 4, 'Y')
    drehteil([(4.6, -10), (4.9, -6), (4.7, 0)], 'weiss', wo=W @ X, seiten=24)
    S.duese(X @ hin(z=0.6), 3.9, 6.4)
    if an():
        drehteil([(2.9, 0.8), (0, 2.2)], 'licht', wo=W @ X, seiten=16, schicht='licht', zu=False)
    for q in (-1, 1):
        S.kasten(X @ hin(q * 4.9, 0, 3.4, kipp=q * 7), (0.45, 5.6, 6.2), 'weiss', 0.14)
        S.rohr([X @ Vector((q * 4.4, 0, -2.4)), X @ Vector((q * 5.6, 0, 1.6))], 0.35, 'stahl', 7)
    S.fertig()


def koerper():
    boden = 0 if f.schaden() < 2 else -3.6                    # das Wrack liegt am Boden
    W = Matrix.Translation((0, 0, boden))
    S = Satz(wo=W)
    f.rumpf([(44, 9.4, 2.6), (47, 10.4, 2.6), (12, 20.0, 12.6), (-20, 20.0, 13.2), (-38, 18.4, 12.0), (-41, 14.6, 11.4), (-38, 8.0, 12.0), (28, 6.6, 10.4)], 'weiss', 0.3, wo=W)
    for v in (1, -1):
        W2 = W @ Matrix.Translation((-6, -4, -1.4)) @ Matrix.Rotation(0.12, 4, 'Z') if v < 0 and f.schaden() == 2 else W
        kufe(v, W2)
        # Bugplatten beiderseits der Kanzel
        def breite(x):
            return 12.6 - max(0, x - 12) * 0.286
        for j, (a, b) in enumerate(((44, 34.4), (33.8, 25.0), (24.4, 14.6))):
            if f.schaden() and (j, v) in ((1, -1),):
                continue
            M = auf((0, 0, 0), BUG)
            def lokal(x, y):
                return M.inverted() @ Vector((x, y, bug(x)))
            innen = (0.4, 0.4, 4.4)[j]
            P = [lokal(b, v * innen), lokal(a, v * innen), lokal(a, v * (breite(a) - 0.5)), lokal(b, v * (breite(b) - 0.5))]
            z = P[0].z
            P = [(p.x, p.y) for p in P]
            S.panzerplatte(M @ hin(z=z), P if v > 0 else P[::-1], 0.6, 'weiss', 2.8)
        S.gitter(hin(13.0, v * 9.4, 20.0), 3.4, 5.4, 5, 'graphit', tief=0.45)
        # Lufteinlass zwischen Rumpf und Kufe
        S.kasten(hin(9.0, v * 13.4, 17.4), (13, 4.6, 5.0), 'weiss', 0.4, (0.9, 0.9))
        S.kasten(hin(15.6, v * 13.4, 17.4), (0.3, 3.7, 3.9), 'schwarz')
        for i in range(5):
            S.kasten(hin(15.7, v * 13.4, 15.9 + i * 0.75, kipp=30), (0.9, 3.7, 0.12), 'stahl')
        S.reihe((14.6, v * 12.0, 19.95), (3.6, v * 12.0, 19.95), 6, r=0.15)
        S.rohr([(2.8, v * 13.4, 17.4), (-3, v * 13.6, 17.2), (-8, v * 14.2, 16.0)], 1.5, 'gummi', 14, 5)
        # Heck: Waermetauscher, Behaelter, Leitungen
        S.gitter(hin(-26.5, v * 6.6, 19.0, kipp=-5), 9.0, 7.4, 11, 'hell', tief=0.5)
        S.dreh(hin(-13.5, v * 15.0, 16.4) @ VORN, [(0, -5.4), (1.4, -5.2), (1.9, -4.4), (1.9, 4.4), (1.4, 5.2), (0, 5.4)], 'hell', 18)
        for a in (-3, 0, 3):
            S.dreh(hin(-13.7 + a, v * 15.0, 16.4) @ VORN, [(1.92, 0), (2.1, 0), (2.1, 0.5), (1.92, 0.5)], 'graphit', 18, False)
        S.leitung([(-8, v * 11.8, 20.2), (-20, v * 11.8, 20.2), (-36, v * 10.6, 18.8)], 0.22, 'stahl', 3.4)
        S.oese(hin(-35.5, v * 8.8, 19.0))
        # Heckflosse mit Rudern, nach aussen geneigt
        if not (f.schaden() and v > 0):
            F = W @ Matrix.Translation((-29, v * 13.0, 16.4)) @ Matrix.Rotation(-0.44 * v, 4, 'X')
            f.wange([(11, 0), (0.5, 13.4), (-8.4, 14.4), (-7.0, 0)], -0.6, 0.6, 'weiss', 0.22, wo=F)
            R = Satz(wo=F)
            for u in (1, -1):
                A = auf((0, u * 0.6, 0), (0, u, 0))
                h, l = (1 if A.to_3x3().col[1].z > 0 else -1), (1 if A.to_3x3().col[0].x > 0 else -1)
                P = [(l * a, h * b) for a, b in ((-6.4, 1.0), (8.4, 1.0), (4.4, 6.0), (-6.9, 6.0))]
                R.panzerplatte(A, P if h * l > 0 else P[::-1], 0.35, 'weiss', 2.2, r=0.14)
                P = [(l * a, h * b) for a, b in ((-7.0, 6.8), (3.8, 6.8), (0.6, 11.8), (-7.5, 12.6))]
                R.panzerplatte(A, P if h * l > 0 else P[::-1], 0.35, 'team', 2.2, r=0.14)
            R.kasten(hin(-8.6, 0, 6.6, kipp=-5), (1.8, 0.7, 10.6), 'hell', 0.15)
            for z in (2.4, 6.6, 10.8):
                R.rohr([(-7.6 - z * 0.03, -0.9, z), (-7.6 - z * 0.03, 0.9, z)], 0.34, 'stahl', 7)
            R.rohr([(9.0, 0, 2.4), (0.8, 0, 13.6)], 0.28, 'graphit', 6)
            R.antenne(hin(-7.0, 0, 13.9), 7)
            leuchte((-9.7, 0, 7), (0.25, 0.4, 7), wo=F)
            R.fertig()
    # Kanzel: gepanzertes Sichtband mit Rahmen, Luke dahinter
    G = auf((20.0, 0, bug(20.0)), BUG)
    f.rumpf([(6.6, -0.6, 2.8), (1.6, 2.6, 3.5), (-6.4, 3.0, 3.9), (-7.4, -0.6, 4.2)], 'weiss', 0.3, wo=W @ G)
    S.kasten(G @ hin(4.3, 0, 1.2, kipp=33), (4.6, 5.0, 0.25), 'glas', 0.08)
    for y in (-1.3, 1.3):
        S.kasten(G @ hin(4.4, y, 1.3, kipp=33), (4.8, 0.35, 0.3), 'graphit', 0.08)
    for v in (1, -1):
        S.kasten(G @ hin(-1.6, v * 3.55, 1.4, roll=-v * 12), (6.6, 0.3, 1.5), 'glas', 0.08)
        S.reihe(G @ Vector((1.2, v * 2.8, 2.65)), G @ Vector((-5.8, v * 3.2, 3.0)), 6, G.to_3x3().col[2], 0.15)
    S.luke(G @ hin(-3.2, 0, 2.7), 2.0, 'weiss')
    leuchte((45.9, 0, 8.4), (0.4, 3.0, 0.4), wo=W)
    for v in (1, -1):
        S.kasten(hin(44.6, v * 1.6, 7.4), (2.2, 0.9, 1.8), 'graphit', 0.15)
        S.rohr([(45.8 + 1.0 * math.cos(q), v * 1.6, 7.0 + 0.9 * math.sin(q)) for q in (math.tau * j / 12 for j in range(13))], 0.25, 'stahl', 6)
    # Heck: Kuehlschlange, Wartungsklappen, Lichtband
    S.deckel(hin(-19.0, 0, 20.1), 5.0, 6.4)
    S.maschen(hin(-34.4, 0, 18.75, kipp=-5), 4.6, 12.0, 0.8)
    S.panzerplatte(hin(8.6, 0, 20.0), [(-1.2, -11.6), (2.8, -11.6), (2.8, 11.6), (-1.2, 11.6)], 0.45, 'weiss', 2.8)
    S.kiste(auf((-40.2, 0, 14.0), (-1, 0, 0.3), (0, 1, 0)), (11, 3.6, 1.6), 'hell', 2)
    leuchte((-41.0, 0, 16.9), (0.4, 8, 0.4), wo=W)
    S.fertig()
    f.rauch((-30, 4, 21), (6, -8, 20), (-6, 5, 28), (30, 4, 14))


PLAN = [(13.5, 3.8), (9.0, 7.0), (-4.0, 10.6), (-16.0, 10.4), (-24.0, 7.6), (-25.0, 6.4)]


def turm():
    knochen('TURRET', DREH)
    knochen('BARREL01', ROHR, 'TURRET')
    knochen('TURRETMS01', (62, 0, ROHR.z), 'BARREL01')
    T, B = dict(knochen='TURRET'), dict(knochen='BARREL01')
    W = Matrix.Translation((0, 0, -3.6 if f.schaden() == 2 else 0))
    S, L = Satz('TURRET', wo=W), Satz('BARREL01')
    drehteil([(11.6, 19.8), (11.6, 21.2), (10.6, 22.0), (0, 22.0)], 'graphit', wo=W @ lage((DREH.x, 0, 0)), seiten=32, **T)
    for i in range(20):
        S.bolzen(hin(DREH.x, 0, 21.0, dreh=i * 18) @ hin(11.2, 0, 0), 0.2)
    f.koerper(PLAN, [(21.8, 2.0, 0), (23.6, 0.1, 0), (26.0, 0, 0), (29.2, 1.6, -0.4), (30.2, 2.8, -0.8)], 'weiss', 0.22, wo=W, **T)
    for v in (1, -1):
        # Turmwange: Platten entlang der schraegen Seite
        A = auf((2.6, v * 8.9, 25.0), (0.27, v * 0.96, 0.06))
        h, l = (1 if A.to_3x3().col[1].z > 0 else -1), (1 if A.to_3x3().col[0].x > 0 else -1)
        if not (f.schaden() and v < 0):
            P = [(l * a, h * b) for a, b in ((-6.0, -2.0), (6.4, -2.0), (7.0, 0.4), (4.6, 2.6), (-6.0, 2.6))]
            S.panzerplatte(A, P if h * l > 0 else P[::-1], 1.5, 'weiss', 2.6)
        A = auf((-10.0, v * 10.5, 25.0), (0, v, 0))
        S.kasten(A @ hin(z=0.4), (9.6, 5.4, 0.9), 'team', 0.16)
        for a in (-3.2, 0, 3.2):
            S.kasten(A @ hin(a, 0, 0.9), (0.4, 5.8, 0.4), 'graphit', 0.08)
        S.nebel(hin(-1.0, v * 8.6, 30.2, dreh=v * 40), 6, 2)
        # Energiezellen: Glasrohr im Kaefig mit Kuehlrippen
        E = hin(-15.6, v * 4.8, 30.0)
        S.dreh(E, [(3.2, 0), (3.2, 0.7), (2.7, 1.0), (2.2, 1.0)], 'graphit', 22, False)
        if an():
            drehteil([(1.9, 0.6), (1.9, 3.6), (1.2, 4.3), (0, 4.4)], 'plasma', wo=E, seiten=16, **T)
        for i in range(6):
            S.rohr([E @ hin(dreh=i * 60) @ Vector(p) for p in ((2.6, 0, 0.8), (2.6, 0, 3.6), (1.6, 0, 4.9))], 0.24, 'graphit', 6)
        S.dreh(E @ hin(z=4.6), [(1.7, 0), (1.7, 0.5), (0.9, 0.9), (0, 0.9)], 'graphit', 18)
        S.rohr([(-13.0, v * 5.6, 30.6), (-6.0, v * 6.4, 31.0), (2.0, v * 4.6, 30.0), (8.6, v * 2.8, 28.8)], 0.42, 'gummi', 8, 6)
        S.rohr([(-13.0, v * 4.6, 30.6), (-6.0, v * 5.2, 31.0), (2.0, v * 3.6, 30.0), (8.6, v * 1.6, 29.0)], 0.30, 'kupfer', 7, 6)
        S.gitter(auf((-24.9, v * 3.6, 25.4), (-1, 0, 0.06), (0, 1, 0)), 4.6, 3.4, 6, 'graphit')
        S.griff(auf((-19.6, v * 8.4, 28.8), (-0.3, v * 0.7, 0.7), (1, -0.35 * v, 0)), 3.0, 0.7)
    S.luke(hin(-7.2, -3.0, 30.1), 2.3, 'weiss', 6)
    Z = hin(0.6, 3.4, 29.9)                                    # Zielgeraet
    S.kasten(Z @ hin(z=1.4), (4.0, 3.2, 2.8), 'weiss', 0.25, (0.9, 0.88))
    S.dreh(Z @ hin(2.0, 0, 1.5, kipp=90), [(0.95, 0), (0.95, 0.4), (0.78, 0.4), (0.7, 0.1), (0, 0.1)], 'glas', 16)
    S.panzerplatte(hin(-6.4, 3.8, 30.15), [(-4.0, -2.6), (3.6, -2.6), (3.6, 2.6), (-4.0, 2.6)], 0.4, 'team', 2.4)
    S.deckel(hin(-20.4, 0, 30.1), 3.4, 5.0)
    S.antenne(hin(-21.6, 3.8, 30.0), 14)
    S.antenne(hin(-21.6, -3.8, 30.0), 9)
    S.fertig()
    if f.schaden() == 2:
        return
    # Laserlanze: Blende, Optikgehaeuse, drei Fuehrungen um den Kristall, Fokusringe, Linse
    X = Matrix.Translation((0, 0, ROHR.z)) @ VORN
    f.rumpf([(15, 23.8, 3.2), (8, 22.8, 3.7), (6, 23.6, 3.7), (6, 28.8, 3.7), (9, 29.4, 3.7), (15, 28.2, 3.2)], 'weiss', 0.25, **B)
    drehteil([(2.7, 14), (3.0, 15), (3.0, 23), (2.4, 24.4), (0, 24.4)], 'weiss', wo=X, seiten=24, **B)
    L.dreh(X @ hin(z=17.6), [(3.02, 0), (3.22, 0.1), (3.22, 2.4), (3.02, 2.5)], 'team', 24, False)
    for i in range(6):
        L.dreh(X @ hin(z=20.8 + i * 0.5), [(3.0, 0), (3.5, 0.05), (3.5, 0.22), (3.0, 0.27)], 'stahl', 24, False)
    for i in range(3):
        G = X @ lage(dreh=i * 120 + 180)
        zug([((2.15, 0, 23), 0.9, 0.7), ((2.45, 0, 40), 0.85, 0.6), ((1.7, 0, 58), 0.6, 0.45)], 'weiss', seiten=10, eck=0.45, quer=(0, 1, 0), wo=G, **B)
        for x in (28, 34, 44, 50):
            L.bolzen(G @ hin(3.05 - (0.012 * max(0, x - 40)) * 1.6, 0, x, kipp=90), 0.16)
        L.rohr([G @ Vector(p) for p in ((3.3, 0.9, 24), (3.5, 0.9, 32), (3.2, 0.9, 41))], 0.18, 'gummi', 6, 4)
    if an():
        drehteil([(0.95, 23), (1.1, 34), (0.8, 54), (0, 57)], 'licht', wo=X, seiten=8, schicht='licht', **B)
    for i, x in enumerate((26, 33, 40, 47, 54)):
        r = 3.55 - i * 0.24
        L.dreh(X @ hin(z=x), [(r * 0.72, 0), (r, 0.1), (r * 1.05, 0.4), (r * 1.05, 1.0), (r, 1.3), (r * 0.72, 1.4), (r * 0.72, 0)], 'graphit', 26, False)
        for j in range(6):
            L.bolzen(X @ hin(z=x + 1.36, dreh=j * 60 + 30) @ hin(r * 0.88, 0, 0), 0.13)
    L.dreh(X @ hin(z=57.4), [(1.3, 0), (1.9, 0.3), (2.1, 1.0), (2.1, 3.6), (1.8, 4.2), (1.5, 4.2), (1.4, 3.0), (1.3, 0)], 'graphit', 24, False)
    if an():
        drehteil([(1.42, 60.4), (0.8, 61.2), (0, 61.4)], 'licht', wo=X, seiten=16, schicht='licht', **B)
    L.fertig()


def baue(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden)
    koerper()
    turm()
    if schaden < 2:
        for v in (1, -1):
            schrift('13', auf((14.0, v * 26.2, 7.0), (0, v, 0), (-v, 0, 0)), 3.0)


if __name__ == '__main__':
    f.haupt('JGMPHT', baue)
