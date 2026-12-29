"""Tyrann von Genesis, die Supereinheit: T-Rex mit zwei Kanonen auf dem Ruecken.

  blender -b --factory-startup -P tyrann.py -- <Ordner> [bild.png] [groesse] [proben]     JGNTYR und Bewegungen _H _L _A _B _T

Gebaut im Massstab des Reissers (reisser.py, dieselbe Bewegungslehre), MASS macht ihn gross. Knochen TURM dreht sich im Spiel, Muendungen MUZZLE01/02.
"""
import importlib.util
import math
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import bestie as b  # noqa: E402
from bestie import Vector, dreh, kurve, weich, zwei_glieder  # noqa: E402

_plan = importlib.util.spec_from_file_location('tyrannengang', os.path.join(HIER, 'reisser.py'))       # eigene Kopie, der Reisser behaelt seine Masse
r = importlib.util.module_from_spec(_plan)
_plan.loader.exec_module(r)

MASS = 2.35
RUMPF = [((-20.5, 0, 12.6), .14, .18), ((-16.5, 0, 12.0), .55, .70), ((-12.4, 0, 11.6), 1.05, 1.35), ((-8.7, 0, 11.3), 1.70, 2.10), ((-5.3, 0, 11.1), 2.30, 2.90), ((-2.4, 0, 11.1), 2.75, 3.50),
         ((0.6, 0, 11.2), 2.90, 3.80), ((3.6, 0, 11.5), 2.85, 3.70), ((6.2, 0, 12.4), 2.45, 3.20), ((8.0, 0, 13.8), 1.95, 2.65), ((9.4, 0, 15.4), 1.72, 2.30), ((10.7, 0, 16.9), 1.70, 2.10)]
SCHAEDEL = [((10.9, 0, 17.6), 1.80, 1.95), ((12.8, 0, 18.0), 2.00, 1.95), ((15.0, 0, 17.7), 1.35, 1.60), ((17.2, 0, 17.2), 1.10, 1.32), ((18.9, 0, 16.8), .82, .95)]
KIEFER = [((11.5, 0, 16.0), 1.50, .80), ((13.8, 0, 15.0), 1.16, .68), ((16.2, 0, 14.1), .90, .54), ((18.0, 0, 13.5), .66, .42)]
r.HUEFTE, r.KNIE, r.FERSE, r.BALLEN = (0.3, 2.5, 10.4), (3.0, 3.1, 6.6), (-1.3, 2.9, 3.8), (0.4, 2.9, 1.0)
r.masse()
SCHULTER, ELLE, HAND = (6.8, 2.0, 9.8), (6.5, 2.45, 8.4), (7.5, 2.3, 7.7)
RUNDE, STAND, SCHRITT = 34, 0.60, 8.0
WEG = SCHRITT / STAND * MASS


def baue():
    np = b.np
    t = b.Bestie('JGNTYR')
    q = t.knochen
    q('BECKEN', None, (0, 0, 11.0))
    for i, (x, z) in enumerate(((-2.4, 11.1), (-5.3, 11.1), (-8.7, 11.3), (-12.4, 11.6), (-16.5, 12.0))):
        q(f'SCHWANZ{i + 1}', f'SCHWANZ{i}' if i else 'BECKEN', (x, 0, z))
    q('BRUST', 'BECKEN', (3.0, 0, 11.3))
    q('HALS1', 'BRUST', (7.4, 0, 13.4)), q('HALS2', 'HALS1', (8.9, 0, 14.9)), q('HALS3', 'HALS2', (10.1, 0, 16.2))
    q('KOPF', 'HALS3', (11.0, 0, 17.4)), q('KIEFER', 'KOPF', (11.7, 0, 16.7))
    c = t.kette
    c(RUMPF, r.RUMPFKNOCHEN[:11], 0.8)
    c(SCHAEDEL, 'KOPF', 0.7)
    c(KIEFER, 'KIEFER', 0.14)
    for S, v in (('L', 1), ('R', -1)):
        m = lambda p: (p[0], v * p[1], p[2])
        q('OBEIN_' + S, 'BECKEN', m(r.HUEFTE)), q('UBEIN_' + S, 'OBEIN_' + S, m(r.KNIE)), q('FUSS_' + S, 'UBEIN_' + S, m(r.FERSE)), q('ZEHEN_' + S, 'FUSS_' + S, m(r.BALLEN))
        q('OARM_' + S, 'BRUST', m(SCHULTER)), q('UARM_' + S, 'OARM_' + S, m(ELLE)), q('HAND_' + S, 'UARM_' + S, m(HAND))
        c([(m((11.6, 1.45, 18.0)), .55, .95), (m((12.8, 1.50, 17.2)), .50, .85), (m((13.4, 1.25, 16.6)), .30, .50)], 'KOPF', 0.5)                # Kaumuskel
        c([(m((12.5, 1.15, 19.55)), .42, .30), (m((14.0, 1.10, 19.25)), .40, .30), (m((15.4, .72, 18.75)), .26, .18)], 'KOPF', 0.35)             # Augenwulst
        c([(m((13.95, 1.58, 18.55)), .36, .34), (m((14.1, 1.58, 18.52)), .36, .34)], 'KOPF', 0.25, ab=True)
        c([(m((18.6, .62, 17.35)), .16, .11), (m((18.9, .58, 17.3)), .16, .11)], 'KOPF', 0.1, ab=True)
        c([(m((15.4, 1.0, 17.0)), .20, .50), (m((17.0, .92, 16.8)), .18, .42)], 'KOPF', 0.35)
        c([(m((0.1, 1.7, 11.2)), 1.75, 2.95), (m((1.4, 2.7, 8.9)), 1.55, 2.25), (m(r.KNIE), 1.05, 1.30)], 'OBEIN_' + S, 1.8)
        c([(m(r.KNIE), 1.05, 1.25), (m((1.5, 3.1, 5.8)), 1.18, 1.55), (m((-0.3, 3.0, 4.5)), .78, .95), (m(r.FERSE), .68, .82)], 'UBEIN_' + S, 0.6)
        c([(m(r.FERSE), .68, .82), (m((-0.5, 2.9, 2.3)), .64, .70), (m(r.BALLEN), .85, .76)], 'FUSS_' + S, 0.45)
        for y, y2, l in ((2.9, 2.95, 3.2), (3.55, 4.15, 2.6), (2.25, 1.75, 2.6)):
            c([(m(r.BALLEN), .62, .60), (m((l * .55, (y + y2) / 2, .72)), .50, .50), (m((l, y2, .46)), .38, .36)], 'ZEHEN_' + S, 0.25)
        c([(m((6.3, 1.7, 10.4)), .75, .95), (m(SCHULTER), .50, .60), (m(ELLE), .32, .36)], 'OARM_' + S, 0.6)
        c([(m(ELLE), .32, .34), (m(HAND), .22, .24)], 'UARM_' + S, 0.25)
        for y in (.2, -.2):
            c([(m(HAND), .20, .18), (m((8.0, 2.3 + y, 7.25)), .13, .13)], 'HAND_' + S, 0.12)
    q('TURM', 'BECKEN', (1.5, 0, 15.4))
    q('MUZZLE01', 'TURM', (10.4, 3.5, 16.6)), q('MUZZLE02', 'TURM', (10.4, -3.5, 16.6))
    t.forme(0.13, 6200)
    for S, v in (('L', 1), ('R', -1)):
        t.gelenk('OBEIN_' + S, 1, 4, (0, 0, -1), lambda V, _: (V[:, 1] * v > 0) * np.clip((12.6 - V[:, 2]) / 4.6, 0, 1) * np.clip((V[:, 1] * v - .7) / 1.6, 0, 1) * np.clip(1.4 - abs(V[:, 0] - .7) / 3.6 + np.clip((8.6 - V[:, 2]) / 1.5, 0, 2), 0, 1))
        for kn, ra, z in (('UBEIN_', 1.1, r.FERSE), ('FUSS_', .75, r.BALLEN), ('ZEHEN_', .6, (3.2, 2.95, .46))):
            e, J = t.K[kn + S]
            t.gelenk(kn + S, ra, 2, (Vector((z[0], v * z[1], z[2])) - J).normalized() + (J - t.K[e][1]).normalized())
        t.gelenk('OARM_' + S, .6, 1, (0, .6 * v, -1)), t.gelenk('UARM_' + S, .35, 1, (.5, 0, -1))
    for kn, ra in (('BRUST', 1.8), ('HALS1', 1.2), ('HALS2', 1.0), ('HALS3', .9), ('KOPF', .7)):
        t.gelenk(kn, ra, 2 if ra > 1.1 else 1, (1, 0, .0 if kn == 'BRUST' else 1.2))
    for i in range(1, 6):
        t.gelenk(f'SCHWANZ{i}', 1.5, 1, (-1, 0, 0))
    t.farbe('bauch', lambda V, N: np.maximum((abs(V[:, 1]) < 2.4) * np.clip((-N[:, 2] + .15) * 1.3, 0, 1) * (V[:, 2] > 7.2) * (V[:, 0] < 9), (V[:, 0] > 7) * np.clip((-N[:, 2] + N[:, 0] * .5 - .1) * 1.6, 0, 1) * (V[:, 2] > 10.5) * (V[:, 0] < 16)))
    t.farbe('flanke', lambda V, N: np.clip((14.0 + np.clip((V[:, 0] - 7) * 1.0, 0, 4.5) - V[:, 2]) / 3.4, 0, 1) * np.clip((V[:, 2] - 3) / 3, 0, 1))
    t.farbe('streifen', lambda V, N: np.clip((N[:, 2] + .6) * 1.3, 0, 1) * np.clip((V[:, 2] - 5) / 3, 0, 1) * np.clip((16 - V[:, 0]) / 2.5, 0, 1))
    t.farbe('dunkel', lambda V, N: np.maximum(np.clip((2.4 - V[:, 2]) / 2.0, 0, 1), np.clip((-13 - V[:, 0]) / 6, 0, 1)))
    wunden = b.narben(RUMPF, (5.0, 92, 4.4, 60, 3), (-5.5, 78, 3.6, 55, 3), (3.6, -88, 5.0, 62, 4), (-9.0, -70, 2.6, 50, 2), (8.6, -80, 2.4, 40, 3)) + b.narben(SCHAEDEL, (16.4, 62, 1.7, 70, 2), (15.0, -70, 2.0, 60, 3))
    t.haut.data.materials.append(b.haut((0.190, 0.105, 0.062), (0.330, 0.200, 0.110), (0.030, 0.017, 0.014), (0.58, 0.47, 0.33), streifen=0.20, schuppe=3.0, narben=wunden))

    H, Z = b.horn(), b.zahn()
    metall, blech = b.metall(), b.metall('team', (0.60, 0.60, 0.60), (0.30, 0.30, 0.30), (0.30, 0.28, 0.26))
    dunkel = b.metall('geschuetz', (0.075, 0.078, 0.072), (0.30, 0.29, 0.27), (0.11, 0.06, 0.03))
    auge, licht = b.einfach('auge', (0.95, 0.42, 0.03), schatten=0.1, oben=(0.9, 1.1)), b.einfach('licht', (1, 1, 1))
    schwarz, fleisch = b.einfach('schwarz', (0.012, 0.011, 0.010), schatten=0.2), b.einfach('maul', (0.30, 0.06, 0.05), schatten=0.8)
    def oben(x, bahn=RUMPF):
        return t.auf(bahn, x, 0, 0).z
    for S, v in (('L', 1), ('R', -1)):
        m = lambda *p: (p[0], v * p[1], p[2])
        t.kugel(m(14.0, 1.32, 18.52), .33, auge, 'KOPF')
        t.kugel(m(14.1, 1.62, 18.53), (.08, .05, .22), schwarz, 'KOPF', u=6, v=5)
        t.horn([m(13.2, 1.2, 19.7), m(13.15, 1.35, 20.2), m(12.9, 1.45, 20.6)], .32, H, 'KOPF', seiten=6)                # Hoerner ueber den Augen
        for i in range(9):
            u = i / 8
            x, y, l = 13.4 + 5.1 * u, 1.38 - .78 * u, (.8, 1.05, 1.3, .95, 1.35, .9, 1.2, .8, .7)[i]
            zo = 16.25 - .30 * u
            t.horn([m(x, y, zo + .3), m(x - .05, y + .05, zo - l * .5), m(x - .28, y, zo - l)], .22, Z, 'KOPF', seiten=5)
        for i in range(8):
            u = i / 7
            x, y, l = 13.6 + 4.1 * u, 1.05 - .55 * u, (.7, .9, .65, 1.0, .7, .9, .75, .6)[i]
            zu = 15.62 - 1.72 * u
            t.horn([m(x, y, zu - .3), m(x + .05, y, zu + l * .5), m(x - .08, y - .04, zu + l)], .19, Z, 'KIEFER', seiten=5)
        for x, y, dx, dy in ((3.2, 2.95, 1, .02), (2.6, 4.15, .9, .45), (2.6, 1.75, .9, -.3)):
            t.horn([m(x - .15, y, .52), m(x + dx * .6, y + dy * .6, .62), m(x + dx * 1.15, y + dy * 1.1, .10)], .34, H, 'ZEHEN_' + S)
        for y in (.2, -.2):
            t.horn([m(7.95, 2.3 + y, 7.3), m(8.3, 2.3 + y, 7.0), m(8.35, 2.3 + y, 6.5)], .13, H, 'HAND_' + S)
        # Hueftpanzer
        huefte = [((-2.6, v * 2.35, 9.6), 1.75, 2.4), ((4.0, v * 2.55, 9.6), 1.65, 2.3)]
        t.platte(huefte, -1.9, 3.0, 44, metall, 'BECKEN', dick=.26, ab=.16, laengs=5, quer=9, mitte=v * 66, gruppe='haut')
        t.platte(huefte, -1.5, 2.6, 33, blech, 'BECKEN', dick=.12, ab=.42, laengs=4, quer=7, mitte=v * 66)
        for x in (-1.7, 2.8):
            for g in (-38, 0, 38):
                t.niete(huefte, x, v * 66 + g, .48, .13, metall, 'BECKEN')
    t.kugel((13.9, 0, 15.75), (2.6, .78, .24), fleisch, 'KIEFER')
    for x, kn, l in ((-18, 'SCHWANZ5', .6), (-16, 'SCHWANZ4', .8), (-14, 'SCHWANZ4', .95), (-12, 'SCHWANZ3', 1.05), (-10, 'SCHWANZ3', 1.15), (-8, 'SCHWANZ2', 1.3), (-6.1, 'SCHWANZ2', 1.4), (-4.2, 'SCHWANZ1', 1.45)):
        for v in (1, -1):
            p = t.auf(RUMPF, x, math.radians(16 * v), -.12)
            t.horn([p, p + Vector((-.25, .10 * v, l * .55)), p + Vector((-.85, .18 * v, l))], .34, H, kn, seiten=5)
    # Rueckenpanzer: Stahl mit lackierten Feldern
    for x0, x1, breit, kn, ab in ((-2.9, .2, 62, 'BECKEN', .15), (-.2, 3.1, 68, 'BECKEN', .32), (2.8, 5.6, 66, 'BRUST', .15), (5.3, 7.6, 58, 'BRUST', .32)):
        t.platte(RUMPF, x0, x1, breit, metall, kn, ab=ab, spitz=.10, gruppe='haut', laengs=4, quer=10)
        for v in (1, -1):
            t.platte(RUMPF, x0 + .36, x1 - .34, breit * .32, blech, kn, dick=.10, ab=ab + .20, laengs=3, quer=4, mitte=v * breit * .58)
            for x in (x0 + .20, x1 - .18):
                for g in (.24, .92):
                    t.niete(RUMPF, x, v * breit * g, ab + .25, .12, metall, kn)
    for x, kn in ((-1.4, 'BECKEN'), (4.4, 'BRUST')):
        t.platte(RUMPF, x - .32, x + .32, 180, metall, kn, dick=.16, ab=.06, laengs=1, quer=28, gruppe='haut')
    t.platte(SCHAEDEL, 11.3, 16.2, 36, blech, 'KOPF', dick=.18, ab=.16, laengs=6, quer=6)
    hals = [((7.4, 0, 13.2), 2.15, 2.85), ((9.4, 0, 15.4), 1.72, 2.30)]
    t.platte(hals, 8.1, 8.8, 180, metall, 'HALS1', dick=.30, ab=.16, laengs=1, quer=28, gruppe='haut')
    for g in (-140, -112, -84, -56, 56, 84, 112, 140):
        t.platte(hals, 8.26, 8.64, 9, licht, 'HALS1', dick=.12, ab=.46, laengs=1, quer=2, gruppe='licht', mitte=g)
    # Geschuetz: Drehkranz, Lafette, zwei Rohre mit Kuehlrippen, Munition, Kabel
    n = lambda o, st, kn='TURM', g='haut': t.nimm(o, st, kn, g)
    kw = b.k
    n(kw.drehteil([(0, 0), (1.75, 0), (1.75, .35), (1.45, .55), (0, .55)], 'graphit', wo=kw.lage((1.5, 0, 14.95)), seiten=20), metall, 'BECKEN')
    n(kw.quader((1.2, 0, 16.0), (3.0, 2.3, 1.1), 'graphit', .18), dunkel)
    n(kw.quader((1.3, 0, 16.35), (1.0, 7.2, .55), 'graphit', .10), metall)
    n(kw.quader((.9, 0, 16.75), (1.9, 1.5, .55), 'graphit', .14), blech, g='team')
    t.kugel((2.55, 0, 16.55), (.18, .42, .20), licht, 'TURM', 'licht', u=8, v=5)
    for v in (1, -1):
        y = 3.5 * v
        n(kw.quader((.7, y, 16.6), (4.2, 1.35, 1.45), 'graphit', .20), dunkel)
        n(kw.quader((.5, y + .74 * v, 16.7), (3.0, .16, 1.05), 'graphit', .06), blech, g='team')
        n(kw.quader((-.2, y, 17.45), (1.8, 1.0, .5), 'graphit', .12), metall)
        n(kw.walze((2.6, y, 16.6), (5.6, y, 16.6), .50, 'graphit', seiten=12), dunkel)
        n(kw.walze((5.4, y, 16.6), (9.3, y, 16.6), .33, 'graphit', seiten=12), dunkel)
        n(kw.walze((9.1, y, 16.6), (10.4, y, 16.6), .50, 'graphit', seiten=12), metall)
        n(kw.walze((10.38, y, 16.6), (10.44, y, 16.6), .30, 'graphit', seiten=10), schwarz)
        for x in (3.1, 3.7, 4.3, 4.9):
            n(kw.walze((x, y, 16.6), (x + .22, y, 16.6), .64, 'graphit', seiten=12), metall)
        t.rohr([(-.9, y, 16.9), (-1.8, y * .75, 16.7), (-1.6, y * .35, 15.9), (-.3, y * .2, 15.9)], .16, schwarz, 'TURM')
        t.rohr([(5.2, .9 * v, 16.0), (6.6, 1.2 * v, 17.0), (7.9, 1.2 * v, 17.2), (8.5, 1.1 * v, 17.0)], .12, schwarz, 'BRUST')
    return t


# ---- Bewegungen: schwerer Gang, wuchtiger Biss --------------------------------------------------------------------------
def gehen(i):
    t = i / RUNDE
    w = math.tau * t
    hoehe = lambda t: -.75 + 0.32 * math.cos(2 * (math.tau * t - math.tau * (STAND / 2)))
    boden = lambda u: (r.BALLEN[0] + .8 + SCHRITT * (0.5 - u), r.BALLEN[2] + 0.45 * weich((u - .8) / .2))
    ferse = lambda u: kurve(u, (0, 10), (.5, 2), (1, -40))

    def winkel(u):
        x, z = boden(u)
        a = r.RUHE[2] + ferse(u)
        f = (x - r.L3 * math.sin(math.radians(a)), 0, z + r.L3 * math.cos(math.radians(a)))
        return (*zwei_glieder((r.HUEFTE[0], 0, r.HUEFTE[2] + hoehe(u * STAND)), f, r.L1, r.L2), a)
    F, W, Z, G = [], [], [], []
    for v, versatz in ((1, 0.0), (-1, 0.5)):
        q = (t + versatz) % 1
        if q < STAND:
            u = q / STAND
            x, z = boden(u)
            F.append((x, v * 2.6, z)), W.append(ferse(u)), Z.append(kurve(u, (0, -9), (.12, 0), (.72, 0), (1, 30))), G.append(None)
        else:
            u = (q - STAND) / (1 - STAND)
            e, a = winkel(1), winkel(0)
            m = math.sin(math.pi * u ** .85)
            G.append((e[0] + (a[0] - e[0]) * weich(u * 1.1) + 9 * m, e[1] + (a[1] - e[1]) * weich(u) - 24 * m, e[2] + (a[2] - e[2]) * weich(u) + 14 * m))
            F.append((0, 0, 0)), W.append(0), Z.append(kurve(u, (0, 30), (.4, 42), (.85, -12), (1, -9)))
    return r.stellung((0, .30 * math.sin(w), hoehe(t)), 1 + 1.3 * math.sin(2 * w), 3.2 * math.sin(w), 3.0 * math.cos(w), (-1 - 1.2 * math.sin(2 * w), -4 * math.cos(w)), (2.5 - 1.8 * math.sin(2 * w + .4), 1.0 * math.cos(w)),
                      (-6 + 3.4 * math.sin(2 * w + .8), 0, -3 * math.sin(w)), 6 + 4 * math.sin(2 * w), (-.8 + 1.0 * math.sin(2 * w + 1), 4.0 * math.cos(w + .8)), 2, F, W, Z, (8 + 6 * math.sin(2 * w), -14), G)


def beissen(i, n=36):
    t = i / (n - 1)
    vor = kurve(t, (0, 0), (.25, -1.4), (.45, 3.0), (.65, 2.6), (1, 0))
    tief = kurve(t, (0, -.4), (.25, -.9), (.45, -1.6), (.65, -1.8), (1, -.4))
    reiss = 15 * math.sin(math.tau * 2 * max(0, t - .5) / .34) * (0.5 < t < .84)
    return r.stellung((vor, 0, tief), kurve(t, (0, 0), (.25, -8), (.45, 15), (.65, 12), (1, 0)), 0, 0, (kurve(t, (0, 0), (.25, -4), (.45, 7), (1, 0)), reiss * .25), (kurve(t, (0, 0), (.25, -9), (.45, 15), (.65, 11), (1, 0)), reiss * .4),
                      (kurve(t, (0, 0), (.25, 12), (.45, -10), (.65, -4), (1, 0)), reiss * .6, reiss * .9), kurve(t, (0, 2), (.2, 24), (.40, 42), (.47, 3), (.85, 5), (1, 2)),
                      (kurve(t, (0, -.5), (.25, 4), (.45, -4), (1, -.5)), -reiss * .3), 0, arme=(kurve(t, (0, 4), (.3, 24), (.5, -25), (1, 4)), -10))


def bewegungen():
    ruhe = [r.stehen(i, 120) for i in range(121)]
    return [('_H', ruhe, 30), ('_L', [gehen(i) for i in range(RUNDE + 1)], 30), ('_A', [beissen(i) for i in range(36)], 30), ('_B', [r.bruellen(i, 80) for i in range(80)], 30), ('_T', [r.sterben(i, 70, -8.0) for i in range(70)], 30)]


if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:]
    t = baue()
    t.schreibe(arg[0], bewegungen(), int(arg[2]) if len(arg) > 2 else 2048, 1024, int(arg[3]) if len(arg) > 3 else 48, MASS, kasten=(20, 9, 20))
    if len(arg) > 1 and arg[1]:
        S = r.stehen(0)
        t.bilder(arg[0], arg[1], [(S, 40, 22), (S, 90, 6), (S, 150, 35)] + [(gehen(i), 90, 6) for i in (0, 6, 12, 18, 24, 30)] + [(beissen(9), 60, 12), (beissen(14), 60, 12), (r.bruellen(40, 80), 40, 6), (r.sterben(20, 70, -8.0), 60, 20), (r.sterben(69, 70, -8.0), 60, 30), (S, 0, 8)],
                 breite=800, hoehe=560, spalten=3, blick=(-.5, 0, 9), abstand=72)
