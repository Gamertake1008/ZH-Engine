"""Saeurespucker von Genesis: gedrungene Echse mit leuchtenden Saeuredruesen, spuckt in hohem Bogen.

  blender -b --factory-startup -P saeurespucker.py -- <Ordner> [bild.png] [groesse] [proben]     JGNSPU und Bewegungen _H _L _A _B _T
Muendung MUZZLE01 im Maul.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vierbeiner as q4  # noqa: E402
from vierbeiner import Vector, b, kurve  # noqa: E402

MASS = 1.25
RUMPF = [((-21.0, 0, 3.6), .15, .16), ((-17.0, 0, 3.9), .60, .60), ((-13.0, 0, 4.6), 1.20, 1.20), ((-9.4, 0, 5.7), 2.00, 2.00), ((-5.8, 0, 6.7), 2.90, 2.80), ((-2.0, 0, 7.4), 3.60, 3.50),
         ((2.0, 0, 7.7), 3.50, 3.40), ((5.4, 0, 7.7), 2.80, 2.70), ((8.2, 0, 7.8), 2.10, 2.15)]
SCHAEDEL = [((9.2, 0, 8.2), 2.00, 1.65), ((11.2, 0, 8.3), 2.10, 1.45), ((13.4, 0, 7.9), 1.60, 1.10), ((15.6, 0, 7.4), 1.15, .75), ((16.8, 0, 7.2), .80, .52)]
KIEFER = [((10.4, 0, 6.35), 1.65, .75), ((13.2, 0, 5.9), 1.35, .60), ((15.6, 0, 5.7), .95, .45)]
RUNDE, STAND, SCHRITT = 28, .60, 6.4
WEG = SCHRITT / STAND * MASS


def baue():
    np = b.np
    v4 = q4.Vierbeiner('JGNSPU', (0, 0, 7.2), ((-5.4, 2.3, 6.4), (-3.6, 3.7, 4.4), (-5.6, 3.9, 2.0), (-4.9, 3.9, .45)), ((4.8, 2.2, 6.2), (3.4, 3.7, 4.3), (4.7, 3.8, 1.8), (5.1, 3.8, .45)),
                       (1.4, 0, 7.5), (7.2, 0, 7.7), (9.2, 0, 7.9), (10.2, 0, 7.0), ((-8.8, 0, 5.9), (-12.0, 0, 4.9), (-15.0, 0, 4.2), (-18.0, 0, 3.8)))
    t = v4.t
    t.kette(RUMPF, ['SCHWANZ4', 'SCHWANZ3', 'SCHWANZ2', 'SCHWANZ1', 'BECKEN', 'BECKEN', 'BRUST', 'HALS'], .7)
    t.kette(SCHAEDEL, 'KOPF', .5), t.kette(KIEFER, 'KIEFER', .1)
    for s in (1, -1):
        t.kette([((8.2, 1.7 * s, 6.3), .95, 1.15), ((10.2, 1.6 * s, 5.9), .85, .95)], 'HALS', .5)                                 # Kehlsaecke
        t.kette([((10.8, 1.45 * s, 9.35), .55, .45), ((12.6, 1.25 * s, 9.0), .45, .32)], 'KOPF', .4)
        t.kette([((12.3, 1.66 * s, 8.55), .28, .27), ((12.45, 1.66 * s, 8.54), .28, .27)], 'KOPF', .2, ab=True)
    v4.bein('H', ((1.4, 2.1), (1.25, 1.6), (.98, 1.05), (.85, .92), (.72, .74), (.95, .95)), breit=1.25)
    v4.bein('V', ((1.3, 1.7), (1.15, 1.35), (.90, .98), (.80, .84), (.70, .72), (.92, .92)), breit=1.25)
    t.K['MUZZLE01'] = ('KOPF', Vector((16.6, 0, 6.8)))
    t.forme(.13, 4800)
    v4.gelenke((1.0, .8), hals=1.5, schwanz=1.3)
    t.farbe('bauch', lambda V, N: np.clip((-N[:, 2] - .05) * 1.4, 0, 1) * (V[:, 2] > 3))
    t.farbe('flanke', lambda V, N: np.clip((7.2 - V[:, 2]) / 3.0, 0, 1) * np.clip((V[:, 2] - 1.5) / 2.5, 0, 1))
    t.farbe('streifen', lambda V, N: np.clip((N[:, 2] + .5) * 1.3, 0, 1))
    t.farbe('dunkel', lambda V, N: np.maximum(np.clip((1.7 - V[:, 2]) / 1.4, 0, 1), np.clip((V[:, 0] - 14.5) / 2, 0, 1) * .0))
    t.haut.data.materials.append(b.haut((0.040, 0.052, 0.066), (0.105, 0.120, 0.115), (0.50, 0.36, 0.030), (0.60, 0.50, 0.16), streifen=.42, schuppe=3.0, muster='tupfen', saum=0, narben=b.narben(RUMPF, (-1.4, 104, 2.4, 60, 3), (-.6, -104, 2.4, 60, 3))))
    H, Z = b.horn(), b.zahn()
    metall, blech = b.metall(), b.metall('team', (0.60, 0.60, 0.60), (0.30, 0.30, 0.30), (0.30, 0.28, 0.26))
    auge, licht, schwarz = b.einfach('auge', (0.80, 0.85, 0.05), schatten=0.1, oben=(0.9, 1.1)), b.einfach('licht', (1, 1, 1)), b.einfach('schwarz', (0.012, 0.011, 0.010), schatten=0.2)
    druese = b.blase()
    fleisch = b.einfach('maul', (0.26, 0.09, 0.05), schatten=0.8)
    n, k = (lambda o, st, kn, g='haut': t.nimm(o, st, kn, g)), b.k
    wer = lambda x: 'SCHWANZ4' if x < -18 else 'SCHWANZ3' if x < -15 else 'SCHWANZ2' if x < -12 else 'SCHWANZ1' if x < -8.8 else 'BECKEN' if x < 1.4 else 'BRUST' if x < 7.2 else 'HALS'
    for s in (1, -1):
        t.kugel((12.35, 1.45 * s, 8.55), .27, auge, 'KOPF'), t.kugel((12.40, 1.69 * s, 8.55), (.07, .05, .18), schwarz, 'KOPF', u=6, v=5)
        for i in range(7):
            u = i / 6
            t.horn([(13.0 + 3.5 * u, (1.45 - .75 * u) * s, 7.1 - .2 * u), (12.95 + 3.5 * u, (1.5 - .75 * u) * s, 6.7 - .2 * u), (12.8 + 3.5 * u, (1.45 - .75 * u) * s, 6.35 - .2 * u)], .15, Z, 'KOPF', seiten=4)
        for g, l in ((38, 2.6), (66, 2.9), (94, 2.5)):                                                # Stachelkranz am Hinterkopf
            a = math.radians(g * s)
            p = Vector((9.0, 1.7 * math.sin(a), 8.3 + 1.4 * math.cos(a)))
            d = Vector((-.75, math.sin(a), math.cos(a) * .8)).normalized()
            t.horn([p, p + d * l * .55, p + d * l + Vector((-.6, 0, 0))], .36, H, 'KOPF', seiten=6)
        # Druesen: leuchtende Blasen in Stahlringen, Schlaeuche zum Hals
        for x, g, r in ((-4.4, 40, 1.05), (-1.6, 42, 1.30), (1.4, 42, 1.30), (4.2, 40, 1.05)):
            p, q = t.auf(RUMPF, x, math.radians(g * s), -.25), t.auf(RUMPF, x, math.radians(g * s), .30)
            t.kugel(q, (r, r, r * .92), druese, wer(x), 'team', u=14, v=9)
            t.kugel(q + (q - p).normalized() * r * .62, (r * .52, r * .52, r * .44), licht, wer(x), 'licht', u=10, v=6)               # gluehender Kern bricht oben durch
            n(k.walze(p, q + (q - p) * .25, r * 1.16, 'graphit', seiten=14), metall, wer(x))
            for w in (-28, 28):
                o = t.auf(RUMPF, x, math.radians((g + w) * s), .15)
                t.rohr([o, q + (q - p).normalized() * r * 1.05 + (o - q) * .35, q + (q - p).normalized() * r * 1.10], .11, metall, wer(x))
        t.rohr([(4.4, 2.6 * s, 9.2), (6.2, 2.5 * s, 9.4), (7.6, 2.3 * s, 8.4), (8.4, 2.3 * s, 6.8)], .24, schwarz, 'BRUST')
        t.platte(RUMPF, -6.9, -2.3, 26, metall, 'BECKEN', dick=.16, ab=.20, laengs=4, quer=5, mitte=80 * s, gruppe='haut')
        t.platte(RUMPF, 1.7, 6.1, 26, metall, 'BRUST', dick=.16, ab=.20, laengs=4, quer=5, mitte=80 * s, gruppe='haut')
        t.platte(RUMPF, -6.6, -2.6, 20, blech, 'BECKEN', dick=.16, ab=.42, laengs=4, quer=5, mitte=80 * s)
        t.platte(RUMPF, 2.0, 5.8, 20, blech, 'BRUST', dick=.16, ab=.42, laengs=4, quer=5, mitte=80 * s)
    t.kugel((13.0, 0, 6.35), (2.6, .9, .22), fleisch, 'KIEFER')
    for x0, x1, kn in ((-6.4, -3.0, 'BECKEN'), (-2.8, .8, 'BECKEN'), (1.6, 5.2, 'BRUST')):
        t.platte(RUMPF, x0, x1, 17, metall, kn, ab=.20, gruppe='haut', laengs=4, quer=6)
        t.platte(RUMPF, x0 + .5, x1 - .5, 10, blech, kn, dick=.10, ab=.42, laengs=3, quer=4)
    for x, kn in ((-3.0, 'BECKEN'), (-.1, 'BECKEN'), (2.8, 'BRUST')):
        t.platte(RUMPF, x - .24, x + .24, 180, metall, kn, dick=.14, ab=.05, laengs=1, quer=26, gruppe='haut')
    t.platte(SCHAEDEL, 10.6, 14.6, 42, blech, 'KOPF', dick=.14, ab=.13, laengs=5, quer=6)
    for x in (-8.0, -10.0, -12.0, -14.0, -16.0, -18.0):
        p = t.auf(RUMPF, x, 0, -.1)
        t.horn([p, p + Vector((-.25, 0, .55)), p + Vector((-.9, 0, .95))], .3, H, wer(x), seiten=5)
    v4.krallen('H', H, 1.25, .7, breit=1.25, gross=.27), v4.krallen('V', H, 1.2, .65, breit=1.25, gross=.26)
    v4.maul = .8
    return v4


def spucken(v, i, n=36):
    """Holt Luft und reisst den Kopf hoch nach vorn"""
    t = i / (n - 1)
    return v.stellung((kurve(t, (0, 0), (.30, -1.6), (.46, 1.6), (.7, .8), (1, 0)), 0, kurve(t, (0, -.3), (.3, -1.0), (.46, -.2), (1, -.3))), kurve(t, (0, 0), (.30, 5), (.46, -9), (.7, -6), (1, 0)), 0, 0, (0, 0),
                      (kurve(t, (0, 2), (.30, 14), (.46, -14), (.7, -10), (1, 2)), 0), (kurve(t, (0, 0), (.30, 10), (.46, -10), (.7, -6), (1, 0)), 0, 0), kurve(t, (0, 3), (.34, 4), (.44, 30), (.72, 26), (1, 3)),
                      (kurve(t, (0, 0), (.3, -4), (.5, 5), (1, 0)), 0), 0, [(0, 0, 0, 0)] * 4)


def bruellen(v, i, n=60):
    t = i / (n - 1)
    f = kurve(t, (0, 0), (.25, 1), (.75, 1), (1, 0))
    return v.stellung((0, 0, -.2 - .5 * f), -3 * f, 0, 0, (0, 0), (2 - 9 * f + math.sin(t * 60) * f, 9 * math.sin(t * 9) * f), (-8 * f, 0, 6 * math.sin(t * 9) * f), 3 + 26 * f, (2 * f, 10 * math.sin(t * 14) * f))


if __name__ == '__main__':
    v = baue()
    lauf = lambda i: v.gang(i, RUNDE, SCHRITT, STAND, (0, .5, .5, 0), hub=1.0, auf=.14, tief=.3, kopf=2.0)
    S, tot = v.stehen(0), lambda i: v.sterben(i, liegt=3.6)
    q4.fertig(v, [('_H', [v.stehen(i) for i in range(121)], 30), ('_L', [lauf(i) for i in range(RUNDE + 1)], 30), ('_A', [spucken(v, i) for i in range(36)], 30), ('_B', [bruellen(v, i) for i in range(60)], 30), ('_T', [tot(i) for i in range(60)], 30)],
              [(S, 40, 22), (S, 90, 6), (S, 150, 35), (lauf(0), 90, 6), (lauf(8), 90, 6), (lauf(16), 90, 6), (spucken(v, 17), 60, 12), (bruellen(v, 30), 40, 8), (tot(59), 60, 30)], MASS, (-1, 0, 7), 58)
