"""Hochwacht von Genesis: Langhals mit gepanzertem Korb auf dem Ruecken, aus dem Soldaten schiessen.

  blender -b --factory-startup -P langhals.py -- <Ordner> [bild.png] [groesse] [proben]     JGNLAN und Bewegungen _H _L _A _B _T
Gebaut in halber Groesse (Masse der anderen Vierbeiner), MASS macht sie gross.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vierbeiner as q4  # noqa: E402
from vierbeiner import Vector, b, kurve  # noqa: E402

F = 1.9
MASS = 2.9
p_ = lambda x, y, z: (x / F, y / F, z / F)
bahn = lambda L: [(p_(*p), a / F, c / F) for p, a, c in L]
RUMPF = bahn([((-32, 0, 11.8), .22, .25), ((-27, 0, 12.0), .70, .78), ((-22, 0, 12.9), 1.35, 1.5), ((-17.2, 0, 14.6), 2.25, 2.6), ((-12.5, 0, 16.3), 3.6, 4.1), ((-7, 0, 17.6), 5.0, 5.5), ((-1, 0, 18.2), 5.7, 6.1), ((4.5, 0, 18.8), 5.2, 5.7),
              ((9, 0, 20.4), 3.5, 4.1), ((12.2, 0, 23.4), 2.4, 2.8), ((14.6, 0, 27.4), 1.8, 2.1), ((16.6, 0, 31.4), 1.5, 1.7), ((18.4, 0, 35.2), 1.32, 1.45), ((20.2, 0, 38.4), 1.3, 1.35)])
SCHAEDEL = bahn([((20.8, 0, 39.5), 1.45, 1.45), ((22.6, 0, 39.9), 1.5, 1.35), ((24.6, 0, 39.3), 1.15, .95), ((26.4, 0, 38.7), .85, .65)])
KIEFER = bahn([((21.8, 0, 38.4), 1.1, .55), ((24.4, 0, 37.9), .95, .46), ((26.1, 0, 37.7), .66, .36)])
RUNDE, STAND, SCHRITT = 48, .66, 6.0
WEG = SCHRITT / STAND * MASS


def baue():
    np = b.np
    v4 = q4.Vierbeiner('JGNLAN', p_(0, 0, 18), [p_(*x) for x in ((-7.5, 3.6, 15.5), (-5.6, 4.1, 9.2), (-7.6, 4.1, 3.7), (-7.0, 4.1, .8))], [p_(*x) for x in ((6.5, 3.6, 16), (5.0, 4.2, 9.6), (6.2, 4.1, 3.7), (6.6, 4.1, .8))],
                       p_(2.5, 0, 18.5), [p_(*x) for x in ((9.5, 0, 20.8), (13.4, 0, 25.4), (16.2, 0, 30.6), (18.6, 0, 35.6))], p_(20.6, 0, 39), p_(21.6, 0, 38.7), [p_(*x) for x in ((-12.5, 0, 16.3), (-17, 0, 14.7), (-21, 0, 13.2), (-25.5, 0, 12.2))])
    t = v4.t
    t.kette(RUMPF, ['SCHWANZ4', 'SCHWANZ4', 'SCHWANZ3', 'SCHWANZ2', 'SCHWANZ1', 'BECKEN', 'BRUST', 'BRUST', 'HALS', 'HALS', 'HALS2', 'HALS3', 'HALS4'], .7)
    t.kette(SCHAEDEL, 'KOPF', .35), t.kette(KIEFER, 'KIEFER', .06)
    for s in (1, -1):
        t.kette(bahn([((22.4, 1.05 * s, 41.0), .55, .42), ((24.0, .9 * s, 40.5), .45, .32)]), 'KOPF', .2)
        t.kette(bahn([((23.0, 1.45 * s, 40.0), .3, .28), ((23.2, 1.45 * s, 40.0), .3, .28)]), 'KOPF', .1, ab=True)
    t.kette(bahn([((23.0, 0, 41.2), .55, .6), ((24.8, 0, 40.4), .5, .45)]), 'KOPF', .25)                                   # Nasenbogen
    v4.bein('H', ((1.45, 2.2), (1.35, 1.65), (1.05, 1.15), (.95, 1.02), (.88, .92), (1.02, 1.05)))
    v4.bein('V', ((1.3, 1.8), (1.25, 1.4), (.98, 1.05), (.88, .92), (.82, .86), (.98, 1.0)))
    t.forme(.13, 5200)
    v4.gelenke((1.1, .9), hals=1.5, schwanz=1.4)
    t.farbe('bauch', lambda V, N: np.clip((-N[:, 2] - .1) * 1.4, 0, 1) * (V[:, 2] > 4))
    t.farbe('flanke', lambda V, N: np.clip((9.5 - V[:, 2]) / 4.0, 0, 1) * np.clip((V[:, 2] - 2) / 3, 0, 1))
    t.farbe('streifen', lambda V, N: np.clip((N[:, 2] + .8) * 1.2, 0, 1) * np.clip((V[:, 2] - 4) / 2.5, 0, 1))
    t.farbe('dunkel', lambda V, N: np.maximum(np.clip((1.8 - V[:, 2]) / 1.5, 0, 1), np.clip((V[:, 0] - 13.2) / 1, 0, 1) * .5))
    t.haut.data.materials.append(b.haut((0.120, 0.145, 0.150), (0.285, 0.270, 0.215), (0.036, 0.044, 0.052), (0.54, 0.48, 0.37), streifen=.24, schuppe=2.4, narben=b.narben(RUMPF, (-.6, 104, 2.6, 60, 3), (.4, -100, 2.8, 60, 3), (6.6, -90, 1.3, 50, 2))))
    H = b.horn()
    metall, blech = b.metall(), b.metall('team', (0.60, 0.60, 0.60), (0.30, 0.30, 0.30), (0.30, 0.28, 0.26))
    dunkel = b.metall('geschuetz', (0.075, 0.078, 0.072), (0.30, 0.29, 0.27), (0.11, 0.06, 0.03))
    auge, licht, schwarz = b.einfach('auge', (0.95, 0.42, 0.03), schatten=0.1, oben=(0.9, 1.1)), b.einfach('licht', (1, 1, 1)), b.einfach('schwarz', (0.012, 0.011, 0.010), schatten=0.2)
    n, k = (lambda o, st, kn='BECKEN', g='haut': t.nimm(o, st, kn, g)), b.k
    for s in (1, -1):
        t.kugel(p_(23.05, 1.25 * s, 40.0), .15, auge, 'KOPF'), t.kugel(p_(23.12, 1.51 * s, 40.0), (.04, .03, .10), schwarz, 'KOPF', u=6, v=5)
    v4.krallen('H', H, 1.12, .5, gross=.30), v4.krallen('V', H, 1.05, .45, gross=.28)
    halsknochen = lambda x: 'HALS' if x < 7.05 else 'HALS2' if x < 8.5 else 'HALS3' if x < 9.8 else 'HALS4'
    for x0, x1 in ((5.4, 6.5), (6.7, 7.5), (7.7, 8.5), (8.7, 9.4)):                                      # Halsschuppen aus Stahl, Vorderseite bleibt frei
        t.platte(RUMPF, x0, x1, 56, metall, halsknochen((x0 + x1) / 2), dick=.12, ab=.10, gruppe='haut', laengs=2, quer=8)
        for s in (1, -1):
            t.platte(RUMPF, x0 + .16, x1 - .16, 18, blech, halsknochen((x0 + x1) / 2), dick=.08, ab=.22, laengs=2, quer=4, mitte=30 * s)
        t.kugel(t.auf(RUMPF, (x0 + x1) / 2, 0, .22), (.10, .22, .10), licht, halsknochen((x0 + x1) / 2), 'licht', u=8, v=4)
    t.platte(SCHAEDEL, 11.1, 12.7, 46, blech, 'KOPF', dick=.08, ab=.30, laengs=3, quer=6)
    for x, kn in ((-4.4, 'BECKEN'), (-1.4, 'BECKEN'), (3.0, 'BRUST')):
        t.platte(RUMPF, x - .28, x + .28, 180, metall, kn, dick=.13, ab=.05, laengs=1, quer=30, gruppe='haut')
    for s in (1, -1):                                                                                 # Seitenplatten
        for x0, x1, kn in ((-4.9, -2.0, 'BECKEN'), (1.7, 4.2, 'BRUST')):
            t.platte(RUMPF, x0, x1, 21, metall, kn, dick=.13, ab=.16, gruppe='haut', laengs=4, quer=6, mitte=66 * s)
            t.platte(RUMPF, x0 + .3, x1 - .3, 15, blech, kn, dick=.10, ab=.32, laengs=4, quer=6, mitte=66 * s)
    # Korb: Boden, vier Waende mit Schiessscharten, Pfosten, Dach auf Stuetzen, Scheinwerfer
    zb = 13.0
    n(k.quader((-1.4, 0, zb - .35), (5.6, 3.6, .5), 'graphit', .08), dunkel)
    for x in (-3.4, .6):
        n(k.quader((x, 0, zb - .85), (.4, 3.3, .8), 'graphit', .06), metall)
    for s in (1, -1):
        n(k.quader((-1.4, 1.95 * s, zb + .45), (5.8, .22, 1.3), 'graphit', .06), metall)
        for x in (-3.3, -1.4, .5):
            n(k.quader((x, 2.10 * s, zb + .45), (1.5, .14, 1.0), 'graphit', .05), blech, g='team')
        for x in (-4.2, -2.35, -.45, 1.4):
            n(k.quader((x, 1.95 * s, zb + 1.25), (.26, .30, 2.4), 'graphit', .05), dunkel)
        for x, y in ((-4.3, 1.5), (1.5, 1.5)):
            t.kugel((x + (.1 if x > 0 else -.1), y * s, zb + 2.1), (.10, .22, .12), licht, 'BECKEN', 'licht', u=8, v=4)
    for x in (-4.25, 1.45):
        n(k.quader((x, 0, zb + .45), (.22, 3.7, 1.3), 'graphit', .06), metall)
        n(k.quader((x + (.14 if x > 0 else -.14), 0, zb + .45), (.14, 2.4, .95), 'graphit', .05), blech, g='team')
    n(k.quader((-1.4, 0, zb + 2.55), (6.2, 4.4, .24), 'graphit', .08), dunkel)
    n(k.quader((-1.4, 0, zb + 2.73), (4.4, 3.0, .16), 'graphit', .06), blech, g='team')
    n(k.walze((1.2, 0, zb + 2.8), (1.2, 0, zb + 3.3), .16, 'graphit', seiten=8), metall)
    n(k.walze((1.0, 0, zb + 3.5), (1.7, 0, zb + 3.5), .34, 'graphit', seiten=12), metall)
    t.kugel((1.70, 0, zb + 3.5), (.06, .28, .28), licht, 'BECKEN', 'licht', u=10, v=6)
    return v4


def stampfen(v, i, n=44):
    """Hebt ein Vorderbein und laesst es niederfahren, der Hals geht mit"""
    t = i / (n - 1)
    h = kurve(t, (0, 0), (.38, 1), (.50, 0), (1, 0))
    st = kurve(t, (0, 0), (.5, 0), (.54, 1), (.72, 0), (1, 0))
    F_ = [(0, 0, 0, 0), (0, 0, 0, 0), (1.3 * h, 0, 2.6 * h, -20 * h), (0, 0, 0, 0)]
    return v.stellung((-.35 * h, -.35 * h, -.15 - .25 * st), -3.5 * h + 1.5 * st, -2 * h, 0, (-2 * h, 0), (-4 * h + 7 * st, 0), (-6 * h + 10 * st, 0, 0), 3 + 26 * h, (2 * h, 4 * h), 0, F_)


def bruellen(v, i, n=70):
    t = i / (n - 1)
    f = kurve(t, (0, 0), (.25, 1), (.75, 1), (1, 0))
    return v.stellung((0, 0, -.1 - .15 * f), -2 * f, 0, 0, (0, 0), (-5 * f, 6 * math.sin(t * 8) * f), (-16 * f, 0, 4 * math.sin(t * 9) * f), 3 + 30 * f, (2 * f, 8 * math.sin(t * 9) * f))


if __name__ == '__main__':
    v = baue()
    lauf = lambda i: v.gang(i, RUNDE, SCHRITT, STAND, (0, .5, .75, .25), hub=1.1, auf=.10, tief=.30, kopf=2.0)
    S, tot = v.stehen(0), lambda i: v.sterben(i, 80, liegt=2.9)
    q4.fertig(v, [('_H', [v.stehen(i, 150) for i in range(151)], 30), ('_L', [lauf(i) for i in range(RUNDE + 1)], 30), ('_A', [stampfen(v, i) for i in range(44)], 30), ('_B', [bruellen(v, i) for i in range(70)], 30), ('_T', [tot(i) for i in range(80)], 30)],
              [(S, 40, 18), (S, 90, 6), (S, 150, 35), (lauf(0), 90, 6), (lauf(16), 90, 6), (lauf(32), 90, 6), (stampfen(v, 16), 60, 12), (bruellen(v, 35), 40, 8), (tot(79), 60, 30)], MASS, (-1, 0, 11), 72, kasten=(40, 18, 60))
