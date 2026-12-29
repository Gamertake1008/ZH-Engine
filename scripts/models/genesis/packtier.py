"""Packtier von Genesis: Parasaurolophus mit Tragegestell, kleinem Kran und Kisten; baut Gebaeude und holt Nachschub.

  blender -b --factory-startup -P packtier.py -- <Ordner> [bild.png] [groesse] [proben]     JGNPAC und Bewegungen _H _L _A _B _T; Netz BOX nur beim Tragen
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vierbeiner as q4  # noqa: E402
from vierbeiner import Vector, b, kurve  # noqa: E402

k = b.k
MASS = 1.25
RUMPF = [((-21.0, 0, 9.6), .12, .22), ((-16.5, 0, 9.8), .55, 1.20), ((-13.0, 0, 10.0), .95, 1.75), ((-9.5, 0, 10.3), 1.60, 2.25), ((-6.0, 0, 10.6), 2.60, 3.05), ((-2.5, 0, 10.6), 3.25, 3.75),
         ((1.0, 0, 10.0), 3.15, 3.65), ((4.2, 0, 9.0), 2.45, 2.85), ((6.6, 0, 8.7), 1.55, 1.95)]
HALS = [((6.6, 0, 8.7), 1.55, 1.95), ((8.8, 0, 9.6), 1.15, 1.45), ((10.2, 0, 11.2), .98, 1.22), ((11.0, 0, 12.8), .95, 1.10)]
RUNDE, STAND, SCHRITT = 22, .60, 8.4
WEG = SCHRITT / STAND * MASS


def baue():
    np = b.np
    v4 = q4.Vierbeiner('JGNPAC', (-1.5, 0, 10.2), ((-4.8, 1.9, 9.8), (-2.6, 2.4, 6.1), (-5.0, 2.4, 2.7), (-4.0, 2.4, .5)), ((4.4, 1.7, 7.6), (3.3, 2.1, 4.9), (4.5, 2.0, 2.2), (4.9, 2.0, .5)),
                       (1.6, 0, 10.0), ((6.4, 0, 8.7), (9.2, 0, 10.0)), (11.1, 0, 13.0), (11.9, 0, 12.3), ((-7.6, 0, 10.4), (-10.6, 0, 10.2), (-13.6, 0, 10.0), (-16.6, 0, 9.8)))
    t = v4.t
    c = t.kette
    c(RUMPF, ['SCHWANZ4', 'SCHWANZ3', 'SCHWANZ2', 'SCHWANZ1', 'BECKEN', 'BECKEN', 'BRUST', 'BRUST'], .8)
    c(HALS, ['HALS', 'HALS', 'HALS2'], .6)
    c([((10.7, 0, 13.3), 1.02, 1.10), ((12.4, 0, 13.4), .98, 1.02), ((14.0, 0, 12.9), .66, .72), ((15.4, 0, 12.3), .74, .46), ((16.3, 0, 12.0), .72, .28)], 'KOPF', .5)                   # Entenschnabel
    c([((11.9, 0, 12.0), .74, .46), ((14.0, 0, 11.7), .54, .32), ((15.8, 0, 11.45), .56, .20)], 'KIEFER', .10)
    c([((12.6, 0, 14.1), .46, .50), ((10.6, 0, 15.3), .42, .58), ((8.2, 0, 16.4), .36, .55), ((6.0, 0, 17.0), .28, .42)], 'KOPF', .4)                                                         # Knochenkamm
    for s in (1, -1):
        c([((11.9, .95 * s, 14.0), .28, .24), ((13.0, .86 * s, 13.9), .22, .18)], 'KOPF', .3)
        c([((12.5, 1.02 * s, 13.55), .24, .22), ((12.6, 1.02 * s, 13.55), .24, .22)], 'KOPF', .16, ab=True)
    v4.bein('H', ((1.35, 2.6), (1.35, 2.15), (1.05, 1.25), (.85, 1.10), (.66, .72), (.95, 1.05)))
    v4.bein('V', ((.95, 1.55), (.95, 1.15), (.72, .80), (.62, .68), (.55, .56), (.75, .80)))
    t.forme(.15, 5000)
    v4.gelenke((1.2, .9), 1.5, 1.4)
    t.farbe('bauch', lambda V, N: np.clip((-N[:, 2] - .1) * 1.4, 0, 1) * (V[:, 2] > 4))
    t.farbe('flanke', lambda V, N: np.clip((10 - V[:, 2]) / 4.0, 0, 1) * np.clip((V[:, 2] - 2.5) / 3, 0, 1))
    t.farbe('streifen', lambda V, N: np.clip((N[:, 2] + .5) * 1.2, 0, 1) * np.clip((V[:, 2] - 5) / 2.5, 0, 1))
    t.farbe('dunkel', lambda V, N: np.maximum(np.clip((2.4 - V[:, 2]) / 1.8, 0, 1), np.clip((V[:, 2] - 15.0) / 1.2, 0, 1) * .8))
    haut = b.haut((0.290, 0.170, 0.070), (0.450, 0.340, 0.180), (0.085, 0.036, 0.014), (0.58, 0.49, 0.33), streifen=.24, schuppe=2.6, narben=b.narben(RUMPF, (3.4, 92, 2.4, 60, 2), (-7.0, -80, 2.4, 55, 3)))
    t.haut.data.materials.append(haut)
    H = b.horn()
    metall, blech = b.metall(), b.metall('team', (0.60, 0.60, 0.60), (0.30, 0.30, 0.30), (0.30, 0.28, 0.26))
    gelb = b.metall('gelb', (0.50, 0.31, 0.03), (0.20, 0.18, 0.14), (0.16, 0.08, 0.03))
    holz = b.metall('holz', (0.27, 0.17, 0.085), (0.40, 0.28, 0.16), (0.12, 0.07, 0.03))
    tuch = b.einfach('tuch', (0.150, 0.138, 0.088), schatten=.35)
    auge, licht, schwarz = b.einfach('auge', (0.95, 0.42, 0.03), schatten=0.1, oben=(0.9, 1.1)), b.einfach('licht', (1, 1, 1)), b.einfach('schwarz', (0.012, 0.011, 0.010), schatten=0.2)
    for s in (1, -1):
        t.kugel((12.55, .84 * s, 13.55), .22, auge, 'KOPF'), t.kugel((12.60, 1.02 * s, 13.55), (.06, .04, .14), schwarz, 'KOPF', u=6, v=5)
        t.rohr([(15.0, .72 * s, 12.2), (13.4, .92 * s, 12.6), (11.6, 1.12 * s, 13.0), (10.4, 1.10 * s, 13.4)], .09, schwarz, 'KOPF')                                       # Zaumzeug
        t.rohr([(11.6, 1.12 * s, 13.0), (11.6, .9 * s, 14.3), (11.6, .3 * s, 14.9)], .09, schwarz, 'KOPF')
        t.kugel((11.6, 1.18 * s, 13.0), (.24, .10, .24), blech, 'KOPF', 'team', u=8, v=5)
    v4.krallen('H', H, 1.0, .6), v4.krallen('V', H, .8, .5, gross=.28)
    # Decke, Gurte, Tragegestell
    q = lambda m, g, stoff, kn='BECKEN', gruppe='haut', fase=.08, wo=None: t.nimm(k.quader(m, g, 'graphit', fase, wo=wo), stoff, kn, gruppe)  # noqa: E731
    w = lambda a, e, r, stoff, kn='BECKEN', n=8: t.nimm(k.walze(a, e, r, 'graphit', seiten=n), stoff, kn)  # noqa: E731
    t.platte(RUMPF, -5.4, 1.2, 78, tuch, 'BECKEN', dick=.16, ab=.05, laengs=6, quer=14, gruppe='haut')
    for s in (1, -1):
        t.platte(RUMPF, -5.2, 1.0, 9, blech, 'BECKEN', dick=.10, ab=.20, laengs=6, quer=2, mitte=s * 71)
    for x in (-4.4, .2):
        t.platte(RUMPF, x - .28, x + .28, 180, metall, 'BECKEN', dick=.14, ab=.16, laengs=1, quer=28, gruppe='haut')
    oben = 14.9
    for x in (-5.0, -2.1, .8):
        w((x, -3.5, oben), (x, 3.5, oben), .20, metall)
        for s in (1, -1):
            w((x, s * 3.5, oben), (x, s * 3.9, 9.6), .18, metall)
    for s in (1, -1):
        for z, y in ((oben, 3.5), (12.0, 3.72), (9.6, 3.9)):
            w((-5.2, s * y, z), (1.0, s * y, z), .18, metall)
        for x, stoff in ((-3.6, tuch), (-.6, tuch)):                                                  # Packtaschen
            q((x, s * 4.35, 10.8), (2.5, 1.2, 2.5), stoff, fase=.3)
            q((x, s * 4.45, 12.0), (2.6, 1.3, .5), metall, fase=.1)
            q((x, s * 5.02, 10.9), (.9, .10, .9), blech, gruppe='team', fase=.02)
        q((1.35, s * 3.6, 13.6), (.5, .8, .8), metall)
        t.kugel((1.65, s * 3.6, 13.6), (.16, .30, .30), licht, 'BECKEN', 'licht', u=8, v=5)
    q((-2.1, 0, oben + .15), (6.4, 6.6, .3), metall)
    # Kran hinten links, Gasflaschen hinten rechts
    t.nimm(k.walze((-4.6, 0, oben), (-4.6, 0, oben + 1.2), .95, 'graphit', seiten=12), gelb, 'BECKEN')
    w((-4.6, 0, oben + 1.2), (-3.4, 0, oben + 4.6), .36, gelb), t.kugel((-3.4, 0, oben + 4.6), .52, metall, 'BECKEN')
    w((-3.4, 0, oben + 4.6), (1.6, 0, oben + 5.6), .28, gelb), w((-4.2, 0, oben + 2.2), (-2.2, 0, oben + 4.6), .16, metall)
    w((1.5, 0, oben + 5.6), (1.5, 0, oben + 3.5), .06, schwarz, n=5), t.kugel((1.5, 0, oben + 3.4), (.22, .22, .34), metall, 'BECKEN', u=8, v=5)
    for y in (-2.9, -2.2):
        w((-5.3, y, oben + .75), (-2.8, y, oben + .75), .38, blech if y < -2.5 else gelb, n=10)
    q((-4.9, 2.6, oben + .9), (.9, 1.4, 1.2), metall), t.kugel((-4.9, 2.6, oben + 1.75), (.26, .26, .34), licht, 'BECKEN', 'licht', u=8, v=5)
    # Kisten, nur beim Tragen zu sehen
    for x, y, z, g in ((-1.0, 1.5, 1.35, 2.3), (-1.0, -1.35, 1.25, 2.1), (-.9, .2, 3.4, 1.9)):
        q((x, y, oben + z), (g * 1.1, g, g * .95), holz, gruppe='kiste', fase=.06)
        for a in (-1, 1):
            q((x + a * g * .40, y, oben + z), (.22, g * 1.05, g * 1.0), metall, gruppe='kiste', fase=.03)
    return v4


def schuften(v, i, n=60):
    """Arbeiten: stemmt den Kopf nach unten und schiebt, eine Pfote scharrt"""
    w = math.tau * i / n
    a = math.sin(w)
    f = max(0, math.sin(2 * w))
    F = [(0, 0, 0, 0), (0, 0, 0, 0), (1.6 * math.cos(2 * w) * (f > 0), 0, 1.3 * f, -18 * f), (0, 0, 0, 0)]
    return v.stellung((.5 * a, 0, -.6 + .15 * math.sin(2 * w)), 2.5 + a, 1.2 * math.sin(w + 1), 0, (5 + 2 * a, 0), (30 + 7 * a, 5 * math.sin(w + .5)), (-22 - 8 * a, 6 * math.sin(2 * w), 0), 6 + 8 * f, (-2 * a, 4 * math.sin(w)), 3 * math.cos(w), F)


def rufen(v, i, n=70):
    """Hebt den Kopf und trompetet durch den Kamm"""
    t = i / (n - 1)
    f = kurve(t, (0, 0), (.25, 1), (.75, 1), (1, 0))
    return v.stellung((-.3 * f, 0, -.2), -5 * f, 0, 0, (-4 * f, 0), (2 - 20 * f, 5 * math.sin(t * 9) * f), (6 * f, 0, 4 * math.sin(t * 9) * f), 3 + 20 * f, (3 * f, 5 * math.sin(t * 10) * f))


if __name__ == '__main__':
    v = baue()
    lauf = lambda i: v.gang(i, RUNDE, SCHRITT, STAND, (0, .5, .75, .25), hub=1.7, auf=.3, tief=.4)  # noqa: E731
    S = v.stehen(0)
    q4.fertig(v, [('_H', [v.stehen(i) for i in range(121)], 30), ('_L', [lauf(i) for i in range(RUNDE + 1)], 30), ('_A', [schuften(v, i) for i in range(61)], 30), ('_B', [rufen(v, i) for i in range(70)], 30), ('_T', [v.sterben(i) for i in range(60)], 30)],
              [(S, 40, 22), (S, 90, 6), (S, 150, 35), (lauf(0), 90, 6), (lauf(6), 90, 6), (lauf(12), 90, 6), (schuften(v, 0), 60, 12), (schuften(v, 15), 60, 12), (rufen(v, 35), 60, 8), (S, 220, 25), (v.sterben(20), 60, 20), (v.sterben(59), 60, 30)], MASS, (0, 0, 10), 72)
