"""Behemoth von Genesis: Urzeitmonster aus dem Urschacht, gluehendes Rueckensegel, abgerissene Ketten an den Beinen.

  blender -b --factory-startup -P behemoth.py -- <Ordner> [bild.png] [groesse] [proben]     JGNBEH und Bewegungen _H _L _A _B _T _E (graebt sich aus der Erde); MUZZLE01 im Maul
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vierbeiner as q4  # noqa: E402
from vierbeiner import Vector, b, kurve  # noqa: E402

MASS = 3.4
RUMPF = [((-23.0, 0, 4.4), .30, .35), ((-19.0, 0, 5.2), 1.00, 1.10), ((-15.0, 0, 6.6), 1.90, 2.05), ((-11.0, 0, 8.3), 3.00, 3.30), ((-7.0, 0, 9.8), 4.10, 4.40), ((-2.5, 0, 10.9), 4.90, 5.20),
         ((2.5, 0, 11.3), 5.10, 5.30), ((6.5, 0, 11.2), 4.30, 4.40), ((9.6, 0, 11.4), 3.00, 3.30)]
SCHAEDEL = [((10.6, 0, 12.0), 2.40, 2.60), ((13.0, 0, 12.2), 2.70, 2.35), ((15.6, 0, 11.7), 2.15, 1.80), ((18.4, 0, 11.0), 1.70, 1.35), ((20.4, 0, 10.5), 1.20, .95)]
KIEFER = [((11.8, 0, 9.6), 2.10, 1.05), ((14.6, 0, 8.6), 1.75, .95), ((17.6, 0, 8.1), 1.35, .78), ((19.7, 0, 8.0), .80, .60)]
RUNDE, STAND, SCHRITT = 44, .64, 8.4
WEG = SCHRITT / STAND * MASS


def rund(P, n=4):
    """Weiche Bahn durch die Punkte"""
    P = [Vector(p) for p in P]
    Q = [2 * P[0] - P[1], *P, 2 * P[-1] - P[-2]]
    return [.5 * (2 * Q[i] + (Q[i + 1] - Q[i - 1]) * u + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * u * u + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * u ** 3) for i in range(1, len(Q) - 2) for u in (j / n for j in range(n))] + [P[-1]]


def baue():
    np = b.np
    v4 = q4.Vierbeiner('JGNBEH', (-1, 0, 10.6), ((-7.0, 3.2, 9.0), (-4.8, 3.9, 5.6), (-7.2, 3.9, 2.5), (-6.2, 3.9, .6)), ((6.2, 3.6, 9.4), (4.4, 4.6, 5.8), (6.2, 4.5, 2.4), (7.0, 4.5, .6)),
                       (2.0, 0, 10.8), (9.2, 0, 11.2), (11.2, 0, 11.8), (12.4, 0, 10.2), ((-9.0, 0, 9.0), (-12.4, 0, 7.7), (-15.6, 0, 6.4), (-18.8, 0, 5.3)))
    v4.maul = .55
    t = v4.t
    t.knochen('MUZZLE01', 'KOPF', (20.0, 0, 9.4))
    c = t.kette
    c(RUMPF, ['SCHWANZ4', 'SCHWANZ3', 'SCHWANZ2', 'SCHWANZ1', 'BECKEN', 'BRUST', 'BRUST', 'HALS'], 1.0)
    c(SCHAEDEL, 'KOPF', .7)
    c(KIEFER, 'KIEFER', .16)
    for s in (1, -1):
        c([((11.6, 2.0 * s, 13.9), .80, .70), ((14.0, 1.9 * s, 13.6), .75, .62), ((16.0, 1.3 * s, 12.9), .40, .40)], 'KOPF', .5)              # Brauenwulst
        c([((14.4, 2.35 * s, 12.5), .50, .36), ((14.6, 2.35 * s, 12.5), .50, .36)], 'KOPF', .25, ab=True)
        c([((19.6, .62 * s, 11.35), .24, .18), ((19.9, .62 * s, 11.35), .24, .18)], 'KOPF', .15, ab=True)
        c([((11.4, 2.3 * s, 10.6), .75, .9), ((13.6, 2.2 * s, 10.3), .6, .6)], 'KOPF', .5)
        c([((3.0, 4.0 * s, 13.2), 1.7, 1.6), ((7.0, 3.8 * s, 12.6), 1.6, 1.6)], 'BRUST', 1.2)                                               # Schulterhoecker
    v4.bein('H', ((2.2, 3.7), (2.2, 3.0), (1.75, 1.95), (1.55, 1.75), (1.35, 1.45), (1.75, 1.75)))
    v4.bein('V', ((2.3, 3.2), (2.4, 2.7), (1.95, 2.05), (1.75, 1.85), (1.45, 1.50), (1.95, 1.95)), zehen=4)
    t.forme(.19, 7600)
    v4.gelenke((1.8, 1.4), 2.4, 1.9)
    t.farbe('bauch', lambda V, N: np.clip((-N[:, 2] - .15) * 1.4, 0, 1) * (V[:, 2] > 5))
    t.farbe('flanke', lambda V, N: np.clip((10.5 - V[:, 2]) / 4.0, 0, 1) * np.clip((V[:, 2] - 2.5) / 3, 0, 1))
    t.farbe('streifen', lambda V, N: np.clip((N[:, 2] + .5) * 1.2, 0, 1) * np.clip((V[:, 2] - 6) / 2.5, 0, 1))
    t.farbe('dunkel', lambda V, N: np.maximum(np.clip((2.8 - V[:, 2]) / 2.2, 0, 1), np.clip((V[:, 0] - 17.5) / 2.5, 0, 1) * .7))
    haut = b.haut((0.085, 0.074, 0.072), (0.190, 0.140, 0.105), (0.024, 0.018, 0.018), (0.36, 0.27, 0.19), streifen=.13, schuppe=1.7, muster='netz', narben=b.narben(SCHAEDEL, (16.0, 60, 2.4, 60, 3), (17.0, -66, 2.0, 60, 2)))
    t.haut.data.materials.append(haut)
    H = b.horn((0.075, 0.060, 0.050), (0.38, 0.32, 0.23))
    Z = b.zahn()
    metall, blech = b.metall(), b.metall('team', (0.60, 0.60, 0.60), (0.30, 0.30, 0.30), (0.30, 0.28, 0.26))
    licht, schwarz, fleisch = b.einfach('licht', (1, 1, 1)), b.einfach('schwarz', (0.012, 0.011, 0.010), schatten=0.2), b.einfach('fleisch', (0.26, 0.055, 0.040), schatten=.4)
    for s in (1, -1):
        t.kugel((14.5, 2.05 * s, 12.5), .44, licht, 'KOPF', 'licht')
        t.kugel((14.55, 2.44 * s, 12.5), (.09, .08, .34), schwarz, 'KOPF', u=6, v=5)
        t.kugel((14.4, 2.12 * s, 12.86), (.72, .42, .16), haut, 'KOPF', u=10, v=6)                                                        # schweres Lid
        t.horn(rund([(12.0, 1.9 * s, 14.2), (11.4, 3.2 * s, 16.0), (12.6, 4.0 * s, 17.8), (15.0, 3.9 * s, 18.8)]), .95, H, 'KOPF', seiten=9)
        t.horn(rund([(11.0, 2.4 * s, 11.4), (9.8, 4.2 * s, 11.4), (10.6, 5.8 * s, 12.4)]), .75, H, 'KOPF', seiten=7)
        t.horn([(12.6, 1.8 * s, 9.0), (13.0, 2.9 * s, 8.0), (14.4, 3.4 * s, 7.4)], .55, H, 'KIEFER', seiten=6)
        for i in range(8):                                                                                                                  # Zaehne
            u = i / 7
            x, y = 14.0 + 6.0 * u, 1.95 - 1.15 * u ** 1.5
            l = (1.5, 1.0, 1.9, 1.1, 1.6, 1.2, 1.9, 1.2)[i]
            t.horn([(x, s * y, 10.4 - .25 * u), (x + .1, s * y * 1.03, 10.4 - .25 * u - l * .55), (x - .1, s * y, 10.4 - .25 * u - l)], .27, Z, 'KOPF', seiten=5)
            if i < 7:
                y = 1.62 - 1.0 * u ** 1.5
                t.horn([(x + .2, s * y, 8.9 - .3 * u), (x + .3, s * y * 1.05, 8.9 - .3 * u + l * .45), (x + .1, s * y, 8.9 - .3 * u + l * .85)], .25, Z, 'KIEFER', seiten=5)
        for x, z, r in ((-3.6, 12.6, 1.5), (-.6, 13.4, 1.7), (3.0, 14.2, 2.1), (6.4, 13.8, 1.8)):                                                    # Schulterstacheln
            p = Vector((x, s * 3.9, z))
            d = Vector((-.45, s * .75, .8)) * r
            t.horn([p - d * .3, p + d, p + d * 1.7 + Vector((-.5, 0, .2))], .62, H, 'BRUST' if x > 1 else 'BECKEN', seiten=7)
    t.kugel((15.6, 0, 9.35), (3.6, 1.05, .30), fleisch, 'KIEFER')
    v4.krallen('H', H, 1.9, 1.3, gross=.62), v4.krallen('V', H, 2.1, 1.5, zehen=4, gross=.66)
    # Rueckensegel: grosse Platten, dazwischen gluehende Haut
    for i in range(13):
        u = i / 12
        x = -19 + 27.5 * u
        kn = 'SCHWANZ4' if x < -17.2 else 'SCHWANZ3' if x < -14 else 'SCHWANZ2' if x < -10.7 else 'SCHWANZ1' if x < -7.6 else 'BECKEN' if x < 1.5 else 'BRUST'
        p = t.auf(RUMPF, x, 0, -.3)
        h = 1.2 + 6.0 * math.sin(math.pi * min(1, u * 1.05)) ** 1.3
        for s in ((1, -1) if 3 <= i <= 11 else (0,)):
            q = p + Vector((0, s * .75, 0))
            t.horn(rund([q, q + Vector((-.10, s * .15, h * .55)), q + Vector((-1.1 - .1 * h, s * .35, h))], 3), .55 + .10 * h, H, kn, seiten=7)
        if 1 <= i:
            t.kugel(p + Vector((-1.1, 0, .35)), (.85, .42, .30 + h * .30), licht, kn, 'licht', u=10, v=8)
    from mathutils.bvhtree import BVHTree
    baum = BVHTree.FromPolygons([v.co.copy() for v in t.haut.data.vertices], [tuple(p.vertices) for p in t.haut.data.polygons])
    def auf_haut(x, g):
        """Ort auf der fertigen Haut: von aussen zur Rumpfachse"""
        a, m = t.auf(RUMPF, x, math.radians(g), 5), t.auf(RUMPF, x, math.radians(g), -2)
        o = baum.ray_cast(a, (m - a).normalized())
        return o[0] + o[1] * .03
    import random
    R = random.Random(5)
    for s in (1, -1):                                                # gluehende Risse in den Flanken, verzweigt
        for x, g, n in ((-6.5, 48, 5), (-4.2, 92, 5), (-2.6, 60, 6), (.2, 88, 5), (2.2, 46, 6), (4.0, 84, 6), (6.6, 58, 4), (-10.0, 62, 4)):
            P = [(x, g)]
            for j in range(n):
                P.append((P[-1][0] + R.uniform(.15, .75) * (-1) ** j * 1.2, P[-1][1] + R.uniform(5, 11)))
            for Q in (P, [P[2], (P[2][0] - 1.0, P[2][1] + 6), (P[2][0] - 1.5, P[2][1] + 14)]):
                t.rohr([auf_haut(u, s * min(w_, 128)) for u, w_ in Q], .15, licht, 'BECKEN' if x < 1.5 and x > -7.6 else 'BRUST' if x > 0 else 'SCHWANZ1', 'licht', seiten=5)
    # Fesseln: Eisenringe und abgerissene Ketten
    for S, s in (('HL', 1), ('VR', -1), ('VL', 1)):
        k_, a = Vector(v4.J[S[0]][1]), Vector(v4.J[S[0]][2])
        m = k_.lerp(a, .72)
        m.y *= s
        W = b.Matrix.Translation(m) @ (a - k_).to_track_quat('Z', 'Y').to_matrix().to_4x4()
        t.nimm(b.k.drehteil([(1.7, -.55), (2.0, -.55), (2.0, .55), (1.7, .55)], 'graphit', wo=W, seiten=16, zu=False, fase=.08), metall, 'UBEIN_' + S)
        t.nimm(b.k.quader((0, s * 2.05, 0), (.9, .5, .9), 'graphit', .1, wo=W), blech, 'UBEIN_' + S, 'team')
        o = m + Vector((0, s * 2.3, -.1))
        for j in range(4):
            o2 = o + Vector((-.25 * j, s * .25, -.62))
            if o2.z > .3:
                t.nimm(b.k.reifen(.36, .12, 'graphit', wo=b.Matrix.Translation(o2) @ b.Matrix.Rotation(math.pi / 2, 4, 'X' if j % 2 else 'Y') @ b.Matrix.Diagonal((1, 1.35, 1, 1)), seiten=8, rund=4), metall, 'UBEIN_' + S)
            o = o2
    t.platte(RUMPF, 8.3, 9.4, 180, metall, 'HALS', dick=.40, ab=.45, laengs=1, quer=30, gruppe='haut')                                       # Halseisen
    for g in (-120, -60, 60, 120):
        t.platte(RUMPF, 8.5, 9.2, 9, blech, 'HALS', dick=.25, ab=.80, laengs=1, quer=2, mitte=g)
    return v4


def stampfen(v, i, n=60):
    """Baeumt sich vorn auf und schlaegt beide Vorderbeine in den Boden"""
    t = i / (n - 1)
    h = kurve(t, (0, 0), (.24, 1), (.33, .85), (.40, 0), (1, 0))
    F = [(0, 0, 0, 0), (0, 0, 0, 0), (1.2 * h, 0, 5.4 * h, -25 * h), (1.2 * h, 0, 5.0 * h, -25 * h)]
    r = kurve(t, (0, 0), (.40, 0), (.45, 1), (.6, .5), (1, 0))
    return v.stellung((-1.2 * h + .6 * r, 0, -.3 + .4 * h - .9 * r), -17 * h + 2 * r, 0, 0, (-9 * h + 3 * r, 0), (2 - 10 * h + 12 * r, 0), (6 * h - 6 * r, 0, 0), kurve(t, (0, 3), (.2, 34), (.5, 30), (1, 3)), (5 * h, 0), 0, F)


def bruellen(v, i, n=100):
    t = i / (n - 1)
    f = kurve(t, (0, 0), (.22, 1), (.78, 1), (1, 0))
    return v.stellung((-.5 * f, 0, -.3 - .3 * f), -5 * f, 0, 0, (-4 * f, 0), (2 - 9 * f, 7 * math.sin(t * 9) * f), (-4 * f, 0, 4 * math.sin(t * 9) * f), 3 + 34 * f + 4 * math.sin(t * 70) * f, (-3 * f, 7 * math.sin(t * 12) * f))


def ausbruch(v, i, n=150):
    """Wuehlt sich nach oben: Boden bebt, Kopf und Vorderbeine brechen durch, dann stemmt es sich heraus, stampft auf und bruellt"""
    t = i / (n - 1)
    z = kurve(t, (0, -27), (.22, -26), (.36, -13), (.46, -14.5), (.62, -3.5), (.70, .8), (.76, -.6), (.82, 0), (1, 0))
    nick = kurve(t, (0, -34), (.36, -30), (.46, -20), (.62, -15), (.70, -10), (.76, 3), (.84, 0), (1, 0))
    ruck = math.sin(t * 95) * max(0, 1 - t / .66)
    r = kurve(t, (0, 0), (.80, 0), (.87, 1), (.95, 1), (1, 0))
    F = []
    for vorn, s, ph in ((0, 1, 0), (0, -1, .5), (1, 1, 0), (1, -1, .5)):
        g = max(0, 1 - t / .64)                                             # scharrt abwechselnd
        a = math.sin((t * 5 + ph) * math.tau) * g
        hoch = (z + 5 * g + 2.4 * a) if vorn else z
        F.append(((2.5 * g + 2.2 * a) if vorn else 0, 0, min(0, hoch) + (max(0, a) * 1.5 if vorn else 0), -22 * g if vorn else 0))
    return v.stellung((-3 * max(0, -z) / 27, .25 * ruck, z), nick - 5 * r, 2.5 * ruck, 0, (-6 * r, 0), (2 - 9 * r, 3 * ruck), (6 * max(0, 1 - t / .6) - 4 * r, 0, 4 * ruck), 3 + 26 * max(0, math.sin(math.pi * min(1, t / .66))) + 32 * r, (0, 4 * ruck), 0, F)


if __name__ == '__main__':
    v = baue()
    lauf = lambda i: v.gang(i, RUNDE, SCHRITT, STAND, (0, .5, .75, .25), hub=1.9, auf=.4, tief=.5)  # noqa: E731
    S = v.stehen(0)
    q4.fertig(v, [('_H', [v.stehen(i) for i in range(121)], 30), ('_L', [lauf(i) for i in range(RUNDE + 1)], 30), ('_A', [stampfen(v, i) for i in range(60)], 30), ('_B', [bruellen(v, i) for i in range(100)], 30), ('_T', [v.sterben(i, 90, 5.6) for i in range(90)], 30), ('_E', [ausbruch(v, i) for i in range(150)], 30)],
              [(S, 40, 22), (S, 90, 6), (S, 150, 35), (lauf(0), 90, 6), (lauf(11), 90, 6), (lauf(22), 90, 6), (stampfen(v, 14), 60, 12), (stampfen(v, 26), 60, 12), (bruellen(v, 50), 40, 8), (S, 220, 25), (v.sterben(89, 90, 5.6), 60, 30), *((ausbruch(v, i), 50, 12) for i in (45, 58, 70, 85, 100, 113, 132))], MASS, (0, 0, 10), 78, (60, 30, 60))
