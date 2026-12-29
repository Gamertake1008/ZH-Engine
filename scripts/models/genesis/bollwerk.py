"""Bollwerk von Genesis: Panzerechse mit Knochenpanzer, Stahlplatten und Schwanzkeule.

  blender -b --factory-startup -P bollwerk.py -- <Ordner> [bild.png] [groesse] [proben]     JGNBOL und Bewegungen _H _L _A _B _T
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vierbeiner as q4  # noqa: E402
from vierbeiner import Vector, b, kurve  # noqa: E402

MASS = 1.5
RUMPF = [((-19.5, 0, 4.6), .55, .50), ((-16.0, 0, 4.8), .80, .72), ((-12.0, 0, 5.4), 1.50, 1.30), ((-8.4, 0, 6.2), 3.30, 2.30), ((-4.6, 0, 6.8), 5.00, 3.00), ((-.4, 0, 6.9), 5.60, 3.20),
         ((3.4, 0, 6.6), 5.00, 2.90), ((6.6, 0, 6.2), 3.50, 2.30), ((9.0, 0, 5.9), 2.20, 1.75)]
SCHAEDEL = [((9.8, 0, 6.0), 2.05, 1.60), ((11.6, 0, 5.9), 2.00, 1.50), ((13.4, 0, 5.4), 1.55, 1.20), ((14.8, 0, 4.9), 1.05, .85)]
KIEFER = [((10.8, 0, 4.8), 1.45, .55), ((13.0, 0, 4.4), 1.25, .50), ((14.4, 0, 4.2), .85, .38)]
RUNDE, STAND, SCHRITT = 40, .66, 5.4
WEG = SCHRITT / STAND * MASS


def baue():
    np = b.np
    v4 = q4.Vierbeiner('JGNBOL', (0, 0, 6.7), ((-5.6, 3.3, 6.0), (-4.1, 4.1, 4.0), (-5.8, 4.1, 2.0), (-5.2, 4.1, .5)), ((4.6, 3.1, 5.4), (3.3, 4.1, 3.7), (4.4, 4.0, 1.8), (4.7, 4.0, .5)),
                       (1.2, 0, 6.7), (7.6, 0, 6.0), (9.8, 0, 5.9), (10.8, 0, 5.0), ((-8.4, 0, 6.2), (-11.4, 0, 5.5), (-14.4, 0, 5.0), (-17.2, 0, 4.7)))
    t = v4.t
    c = t.kette
    c(RUMPF, ['SCHWANZ4', 'SCHWANZ3', 'SCHWANZ2', 'SCHWANZ1', 'BECKEN', 'BRUST', 'BRUST', 'HALS'], .7)
    c([((-19.0, 0, 4.6), 1.5, 1.05), ((-21.2, 0, 4.6), 1.9, 1.20), ((-22.8, 0, 4.6), 1.2, .85)], 'SCHWANZ4', .4)              # Keule
    for s in (1, -1):
        c([((-20.0, 1.5 * s, 4.6), 1.05, .95), ((-21.4, 1.7 * s, 4.6), 1.05, .95)], 'SCHWANZ4', .4)
        c([((10.6, 1.6 * s, 6.9), .55, .45), ((12.2, 1.45 * s, 6.65), .50, .40)], 'KOPF', .4)
        c([((12.35, 1.72 * s, 6.0), .28, .27), ((12.5, 1.72 * s, 5.98), .28, .27)], 'KOPF', .2, ab=True)
    c(SCHAEDEL, 'KOPF', .6)
    c(KIEFER, 'KIEFER', .12)
    v4.bein('H', ((1.7, 2.2), (1.55, 1.85), (1.25, 1.35), (1.15, 1.20), (1.0, 1.0), (1.2, 1.15)))
    v4.bein('V', ((1.5, 1.8), (1.4, 1.5), (1.15, 1.20), (1.05, 1.05), (.95, .92), (1.15, 1.05)))
    t.forme(.15, 5000)
    v4.gelenke((1.2, .9), hals=1.6, schwanz=1.4)
    t.farbe('bauch', lambda V, N: np.clip((-N[:, 2] - .1) * 1.4, 0, 1) * (V[:, 2] > 3))
    t.farbe('flanke', lambda V, N: np.clip((6.6 - V[:, 2]) / 2.5, 0, 1) * np.clip((V[:, 2] - 1.5) / 2, 0, 1))
    t.farbe('streifen', lambda V, N: np.clip(N[:, 2] * 1.5 + .7, 0, 1) * np.clip((V[:, 2] - 2.5) / 2, 0, 1))
    t.farbe('dunkel', lambda V, N: np.maximum(np.clip((1.8 - V[:, 2]) / 1.5, 0, 1), np.clip((-17.5 - V[:, 0]) / 2, 0, 1) * .8))
    t.haut.data.materials.append(b.haut((0.180, 0.118, 0.058), (0.335, 0.235, 0.120), (0.050, 0.032, 0.020), (0.56, 0.46, 0.31), streifen=.26, schuppe=2.0, muster='flecken', narben=b.narben(RUMPF, (4.8, 100, 2.6, 55, 3), (-3.4, -100, 3.0, 55, 3))))
    H = b.horn((0.13, 0.11, 0.085), (0.45, 0.40, 0.31))
    metall, blech = b.metall(), b.metall('team', (0.60, 0.60, 0.60), (0.30, 0.30, 0.30), (0.30, 0.28, 0.26))
    auge, licht, schwarz = b.einfach('auge', (0.95, 0.42, 0.03), schatten=0.1, oben=(0.9, 1.1)), b.einfach('licht', (1, 1, 1)), b.einfach('schwarz', (0.012, 0.011, 0.010), schatten=0.2)
    knochen_bei = lambda x: 'SCHWANZ4' if x < -17.2 else 'SCHWANZ3' if x < -14.4 else 'SCHWANZ2' if x < -11.4 else 'SCHWANZ1' if x < -8.4 else 'BECKEN' if x < 1.2 else 'BRUST' if x < 7.6 else 'HALS'
    def buckel(x, g, r, hoch, spitz=.5):
        """Knochenbuckel: steht senkrecht auf der Haut"""
        p, q = t.auf(RUMPF, x, math.radians(g), -.12), t.auf(RUMPF, x, math.radians(g), hoch)
        t.horn([p, p.lerp(q, .5) + Vector((-.06, 0, 0)), q + Vector((-spitz * hoch, 0, 0))], r, H, knochen_bei(x), seiten=6)
    for i, x in enumerate((-7.0, -5.0, -3.0, -1.0, 1.0, 3.0, 5.0)):                        # grosse Seitendornen und zwei Reihen Buckel darueber
        l = (1.5, 2.0, 2.4, 2.5, 2.5, 2.4, 2.1)[i]
        for s in (1, -1):
            buckel(x, 84 * s, .85, l, .35), buckel(x + .9, 62 * s, .62, .75)
    for x in (-9.4, -11.2, -13.0, -14.8, -16.6):
        for s in (1, -1):
            buckel(x, 62 * s, .5, .95, .4)
    for x in (7.3, 8.6):
        for s in (1, -1):
            buckel(x, 70 * s, .6, 1.3, .3), buckel(x, 28 * s, .5, .8, .4)
    for s in (1, -1):
        t.kugel((12.5, 1.66 * s, 6.02), .30, auge, 'KOPF'), t.kugel((12.56, 1.93 * s, 6.02), (.08, .05, .20), schwarz, 'KOPF', u=6, v=5)
        t.horn([(10.2, 1.5 * s, 7.0), (9.5, 2.3 * s, 7.6), (8.7, 2.9 * s, 7.8)], .65, H, 'KOPF', seiten=6)
        t.horn([(10.4, 1.7 * s, 5.0), (10.0, 2.5 * s, 4.7), (9.4, 3.1 * s, 4.5)], .6, H, 'KOPF', seiten=6)
        for x, y in ((-20.2, 2.3), (-21.6, 2.5)):                                         # Stahldornen an der Keule
            t.horn([(x, (y - .3) * s, 4.6), (x - .1, (y + .6) * s, 4.6), (x - .2, (y + 1.4) * s, 4.7)], .55, metall, 'SCHWANZ4', seiten=6)
    keule = [((-22.6, 0, 4.6), 2.2, 1.2), ((-19.0, 0, 4.6), 2.2, 1.2)]
    t.platte(keule, -21.6, -20.4, 180, metall, 'SCHWANZ4', dick=.22, ab=.35, laengs=1, quer=20, gruppe='haut')
    t.platte(keule, -21.35, -20.65, 40, blech, 'SCHWANZ4', dick=.12, ab=.55, laengs=1, quer=6)
    v4.krallen('H', H, 1.3, .65), v4.krallen('V', H, 1.2, .6)
    # Schildkroetenpanzer aus Stahl mit Mittelgrat
    for x0, x1, breit, kn, ab in ((-7.6, -4.6, 50, 'BECKEN', .15), (-5.0, -1.8, 54, 'BECKEN', .34), (-2.2, 1.0, 54, 'BECKEN', .15), (.7, 3.8, 54, 'BRUST', .34), (3.4, 6.6, 50, 'BRUST', .15)):
        t.platte(RUMPF, x0, x1, breit, metall, kn, ab=ab, spitz=.10, gruppe='haut', laengs=4, quer=12)
        for s in (1, -1):
            t.platte(RUMPF, x0 + .42, x1 - .44, breit * .33, blech, kn, dick=.12, ab=ab + .20, laengs=3, quer=5, mitte=s * breit * .56)
            for x in (x0 + .24, x1 - .24):
                for g in (.18, .94):
                    t.niete(RUMPF, x, s * breit * g, ab + .26, .15, metall, kn)
        m = (x0 + x1) / 2
        p = t.auf(RUMPF, m, 0, ab + .1)
        t.horn([p + Vector((.5, 0, 0)), p + Vector((-.1, 0, .9)), p + Vector((-1.0, 0, 1.5))], .7, metall, kn, seiten=6)
        for s in (1, -1):
            t.kugel(t.auf(RUMPF, m, math.radians(9 * s), ab + .28), (.45, .20, .14), licht, kn, 'licht', u=8, v=4)
    t.platte(SCHAEDEL, 10.4, 13.9, 50, blech, 'KOPF', dick=.16, ab=.14, laengs=5, quer=8)
    return v4


def schlag(v, i, n=36):
    """Koerper dreht ein, die Keule fegt von rechts nach links"""
    t = i / (n - 1)
    g = kurve(t, (0, 0), (.30, 1), (.52, -1), (.66, -.9), (1, 0))
    return v.stellung((0, 0, -.5 + .25 * abs(g)), 0, -4 * g, 26 * g, (0, -6 * g), (3, -14 * g), (0, 0, 0), 6 + 14 * (.3 < t < .7), (kurve(t, (0, 0), (.3, 5), (.45, 3), (1, 0)), 24 * g), 0,
                      [(0, 0, 0, 0)] * 4)


def bruellen(v, i, n=60):
    t = i / (n - 1)
    f = kurve(t, (0, 0), (.25, 1), (.75, 1), (1, 0))
    return v.stellung((-.3 * f, 0, -.2 - .5 * f), -3 * f, 0, 0, (0, 0), (2 - 12 * f + math.sin(t * 60) * f, 6 * math.sin(t * 9) * f), (-12 * f, 0, 0), 3 + 24 * f, (4 * f, 14 * math.sin(t * 14) * f))


if __name__ == '__main__':
    v = baue()
    lauf = lambda i: v.gang(i, RUNDE, SCHRITT, STAND, (0, .5, .75, .25), hub=1.0, auf=.12, tief=.3, kopf=2.0)
    S = v.stehen(0)
    q4.fertig(v, [('_H', [v.stehen(i) for i in range(121)], 30), ('_L', [lauf(i) for i in range(RUNDE + 1)], 30), ('_A', [schlag(v, i) for i in range(36)], 30), ('_B', [bruellen(v, i) for i in range(60)], 30), ('_T', [v.sterben(i, liegt=5.4) for i in range(60)], 30)],
              [(S, 40, 22), (S, 90, 6), (S, 150, 35), (lauf(0), 90, 6), (lauf(10), 90, 6), (lauf(20), 90, 6), (lauf(30), 90, 6), (schlag(v, 11), 60, 40), (schlag(v, 19), 60, 40), (bruellen(v, 30), 40, 8), (v.sterben(20, liegt=5.4), 60, 20), (v.sterben(59, liegt=5.4), 60, 30)], MASS, (-3, 0, 6), 62)
