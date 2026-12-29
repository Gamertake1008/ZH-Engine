"""Stachelwerfer von Genesis: Stegosaurier, Stachelbatterie auf dem Ruecken gegen Flugzeuge.

  blender -b --factory-startup -P stachelwerfer.py -- <Ordner> [bild.png] [groesse] [proben]     JGNSTA und Bewegungen _H _L _A _B _T
Knochen TURM (dreht), ROHR (neigt), Muendungen MUZZLE01..04.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vierbeiner as q4  # noqa: E402
from vierbeiner import Vector, b, kurve  # noqa: E402

MASS = 1.3
RUMPF = [((-19.5, 0, 8.4), .16, .18), ((-16.0, 0, 8.2), .62, .70), ((-12.4, 0, 8.4), 1.25, 1.45), ((-9.0, 0, 9.3), 2.10, 2.50), ((-5.4, 0, 10.2), 2.90, 3.60), ((-1.6, 0, 10.0), 3.30, 4.00),
         ((2.4, 0, 8.8), 3.00, 3.50), ((5.4, 0, 7.5), 2.20, 2.60), ((8.0, 0, 6.8), 1.40, 1.65), ((10.4, 0, 6.6), 1.05, 1.20), ((12.2, 0, 6.7), .95, 1.05)]
SCHAEDEL = [((12.8, 0, 6.9), 1.05, 1.05), ((14.2, 0, 6.8), 1.00, .95), ((15.8, 0, 6.3), .66, .68), ((17.2, 0, 5.9), .42, .46)]
KIEFER = [((13.6, 0, 6.0), .78, .42), ((15.6, 0, 5.5), .55, .34), ((16.9, 0, 5.3), .34, .26)]
RUNDE, STAND, SCHRITT = 32, .62, 6.2
WEG = SCHRITT / STAND * MASS


def schildplatte(t, x, seite, hoch, lang, stoff, rand, kn):
    """Blattfoermige Rueckenplatte: Knochen mit Rand in Spielerfarbe"""
    import bmesh
    p = t.auf(RUMPF, x, math.radians(13 * seite), -.35)
    auf, vor = Vector((-.16, .24 * seite, 1)).normalized(), Vector((1, 0, .10))
    quer = Vector((0, 1, 0))
    form = [(0, -.34), (.22, -.50), (.50, -.46), (.78, -.24), (1.0, .0), (.80, .26), (.50, .48), (.22, .50), (0, .34)]
    for skal, dick, st, gr in ((1.0, .20, stoff, 'haut'), (.66, .30, rand, 'team')):
        bm = bmesh.new()
        m = p + auf * hoch * .48
        ort = lambda h, l, d: m + (p + auf * h * hoch + vor * l * lang - m) * skal + quer * d
        V = [[bm.verts.new(ort(h, l, d * dick)) for h, l in form] for d in (1, -1)]
        M = [bm.verts.new(ort(.5, 0, d * dick * 1.9)) for d in (1, -1)]
        n = len(form)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((V[0][i], V[0][j], M[0])), bm.faces.new((V[1][j], V[1][i], M[1])), bm.faces.new((V[0][j], V[0][i], V[1][i], V[1][j]))
        o = t.dazu(bm, st, kn, gr)
        o.data.set_sharp_from_angle(angle=math.radians(40))


def baue():
    np = b.np
    v4 = q4.Vierbeiner('JGNSTA', (0, 0, 9.6), ((-5.2, 1.9, 9.2), (-3.6, 2.4, 5.8), (-5.4, 2.4, 2.4), (-4.8, 2.4, .5)), ((4.2, 1.8, 6.6), (3.1, 2.3, 4.3), (4.1, 2.2, 1.7), (4.4, 2.2, .5)),
                       (1.4, 0, 9.0), (7.4, 0, 6.9), (12.0, 0, 6.8), (13.4, 0, 6.2), ((-8.4, 0, 9.4), (-11.4, 0, 8.6), (-14.2, 0, 8.3), (-17.0, 0, 8.3)))
    t = v4.t
    t.kette(RUMPF, ['SCHWANZ4', 'SCHWANZ3', 'SCHWANZ2', 'SCHWANZ1', 'BECKEN', 'BECKEN', 'BRUST', 'BRUST', 'HALS', 'HALS'], .7)
    t.kette(SCHAEDEL, 'KOPF', .5), t.kette(KIEFER, 'KIEFER', .1)
    for s in (1, -1):
        t.kette([((14.35, .98 * s, 7.15), .20, .19), ((14.45, .98 * s, 7.14), .20, .19)], 'KOPF', .15, ab=True)
        t.kette([((13.9, .75 * s, 7.6), .30, .20), ((15.0, .62 * s, 7.3), .24, .16)], 'KOPF', .25)
    v4.bein('H', ((1.35, 2.5), (1.30, 1.95), (1.00, 1.15), (.92, 1.05), (.80, .82), (.95, .95)))
    v4.bein('V', ((1.10, 1.6), (1.10, 1.30), (.88, .95), (.80, .85), (.72, .74), (.88, .88)))
    t.K['TURM'], t.K['ROHR'] = ('BRUST', Vector((2.6, 0, 13.2))), ('TURM', Vector((2.2, 0, 14.4)))
    for i in range(4):
        t.K[f'MUZZLE0{i + 1}'] = ('ROHR', Vector((5.6, (-1.8, -.6, .6, 1.8)[i], 14.5 + .5 * (i % 2))))
    t.forme(.13, 4800)
    v4.gelenke((1.1, .8), hals=1.3, schwanz=1.3)
    t.farbe('bauch', lambda V, N: np.clip((-N[:, 2] - .1) * 1.4, 0, 1) * (V[:, 2] > 4))
    t.farbe('flanke', lambda V, N: np.clip((9.0 - V[:, 2]) / 4.0, 0, 1) * np.clip((V[:, 2] - 2) / 3, 0, 1))
    t.farbe('streifen', lambda V, N: np.clip((N[:, 2] + .7) * 1.2, 0, 1) * np.clip((V[:, 2] - 4) / 2.5, 0, 1) * np.clip((10.5 - V[:, 0]) / 4, 0, 1))
    t.farbe('dunkel', lambda V, N: np.maximum(np.clip((2.0 - V[:, 2]) / 1.6, 0, 1), np.clip((V[:, 0] - 15) / 2, 0, 1) * .6))
    t.haut.data.materials.append(b.haut((0.095, 0.150, 0.070), (0.245, 0.260, 0.100), (0.020, 0.036, 0.022), (0.55, 0.52, 0.30), streifen=.19, schuppe=2.8, narben=b.narben(RUMPF, (-1.0, 92, 3.4, 60, 3), (5.6, 86, 2.0, 50, 2), (.4, -95, 3.6, 60, 3), (-9.0, -80, 2.2, 50, 2))))
    H = b.horn((0.13, 0.105, 0.075), (0.46, 0.39, 0.28))
    metall, blech = b.metall(), b.metall('team', (0.60, 0.60, 0.60), (0.30, 0.30, 0.30), (0.30, 0.28, 0.26))
    dunkel, stahl = b.metall('geschuetz', (0.075, 0.078, 0.072), (0.30, 0.29, 0.27), (0.11, 0.06, 0.03)), b.metall('spitze', (0.20, 0.20, 0.195), (0.55, 0.54, 0.50), (0.12, 0.06, 0.03))
    auge, licht, schwarz = b.einfach('auge', (0.95, 0.42, 0.03), schatten=0.1, oben=(0.9, 1.1)), b.einfach('licht', (1, 1, 1)), b.einfach('schwarz', (0.012, 0.011, 0.010), schatten=0.2)
    wer = lambda x: 'SCHWANZ4' if x < -17 else 'SCHWANZ3' if x < -14.2 else 'SCHWANZ2' if x < -11.4 else 'SCHWANZ1' if x < -8.4 else 'BECKEN' if x < 1.4 else 'BRUST' if x < 7.4 else 'HALS'
    for i, (x, h, l) in enumerate(((10.6, 1.5, 1.3), (9.2, 1.9, 1.6), (7.6, 2.4, 1.9), (-1.4, 5.2, 4.0), (-3.6, 5.6, 4.3), (-5.9, 5.2, 4.0), (-8.0, 4.2, 3.3), (-9.9, 3.2, 2.6), (-11.7, 2.4, 2.0), (-13.4, 1.8, 1.5))):
        schildplatte(t, x, 1 if i % 2 else -1, h, l, H, blech, wer(x))
    for s in (1, -1):
        t.kugel((14.4, .80 * s, 7.15), .23, auge, 'KOPF'), t.kugel((14.44, .965 * s, 7.15), (.055, .04, .13), schwarz, 'KOPF', u=6, v=5)
        for x, l in ((-17.2, 2.6), (-18.6, 2.2)):                                                       # Dornen am Schwanz mit Stahlspitzen
            P = [Vector((x, .3 * s, 8.4)), Vector((x - .5, 1.6 * s, 8.9)), Vector((x - 1.4, (.6 + l) * s, 9.6))]
            t.horn(P, .42, H, 'SCHWANZ4', seiten=6)
            t.horn([P[1].lerp(P[2], .45), P[1].lerp(P[2], .75), P[2] + (P[2] - P[1]) * .35], .30, stahl, 'SCHWANZ4', seiten=6)
        t.platte(RUMPF, -7.6, -3.4, 24, metall, 'BECKEN', ab=.14, gruppe='haut', laengs=4, quer=6, mitte=62 * s)
        t.platte(RUMPF, -7.1, -3.9, 17, blech, 'BECKEN', dick=.12, ab=.52, laengs=4, quer=6, mitte=62 * s)
        t.platte(RUMPF, 1.0, 5.0, 24, metall, 'BRUST', ab=.14, gruppe='haut', laengs=4, quer=6, mitte=62 * s)
        t.platte(RUMPF, 1.4, 4.6, 17, blech, 'BRUST', dick=.12, ab=.52, laengs=4, quer=6, mitte=62 * s)
    for x, kn in ((-3.0, 'BECKEN'), (4.0, 'BRUST'), (1.7, 'BRUST')):
        t.platte(RUMPF, x - .3, x + .3, 180, metall, kn, dick=.14, ab=.05, laengs=1, quer=26, gruppe='haut')
    v4.krallen('H', H, 1.2, .7, gross=.30), v4.krallen('V', H, 1.12, .65, gross=.28)
    # Stachelbatterie: Kranz, zwei Wangen, Kasten mit vier Rohren, in jedem ein Stachel
    n, k = (lambda o, st, kn='ROHR', g='haut': t.nimm(o, st, kn, g)), b.k
    n(k.drehteil([(0, 0), (1.5, 0), (1.5, .5), (1.1, .8), (0, .8)], 'graphit', wo=k.lage((2.6, 0, 12.0)), seiten=18), metall, 'BRUST')
    n(k.quader((2.4, 0, 13.0), (2.2, 2.6, .7), 'graphit', .12), dunkel, 'TURM')
    for s in (1, -1):
        n(k.quader((2.2, 1.55 * s, 13.8), (1.3, .35, 1.7), 'graphit', .10), metall, 'TURM')
        n(k.quader((2.7, 2.62 * s, 14.75), (3.6, .22, 1.5), 'graphit', .08), blech, g='team')
    n(k.quader((2.4, 0, 14.7), (3.8, 5.0, 1.8), 'graphit', .18), dunkel)
    n(k.quader((1.6, 0, 15.75), (1.8, 2.6, .4), 'graphit', .10), blech, g='team')
    t.kugel((.45, 0, 14.8), (.14, 1.4, .22), licht, 'ROHR', 'licht', u=8, v=4)
    for i in range(4):
        y, z = (-1.8, -.6, .6, 1.8)[i], 14.7
        for zz in (z + .42, z - .42):
            n(k.walze((4.2, y, zz), (5.3, y, zz), .44, 'graphit', seiten=10), metall)
            n(k.walze((5.28, y, zz), (5.34, y, zz), .34, 'graphit', seiten=10), schwarz)
            t.horn([(4.8, y, zz), (5.8, y, zz), (7.0, y, zz)], .20, H, 'ROHR', seiten=6)
    t.rohr([(.6, 1.2, 14.2), (-.6, 1.5, 13.8), (-1.0, 1.6, 12.8), (-.4, 1.9, 12.4)], .14, schwarz, 'TURM')
    return v4


def schwanzschlag(v, i, n=32):
    t = i / (n - 1)
    g = kurve(t, (0, 0), (.30, 1), (.52, -1), (.66, -.9), (1, 0))
    return v.stellung((0, 0, -.4), 0, -2 * g, 16 * g, (0, -4 * g), (2, -9 * g), (0, 0, 0), 6, (0, 22 * g), 0, [(0, 0, 0, 0)] * 4)


def bruellen(v, i, n=60):
    t = i / (n - 1)
    f = kurve(t, (0, 0), (.25, 1), (.75, 1), (1, 0))
    return v.stellung((0, 0, -.2 - .3 * f), -2 * f, 0, 0, (0, 0), (2 - 16 * f + math.sin(t * 60) * f, 8 * math.sin(t * 9) * f), (-14 * f, 0, 0), 3 + 22 * f, (3 * f, 12 * math.sin(t * 14) * f))


if __name__ == '__main__':
    v = baue()
    lauf = lambda i: v.gang(i, RUNDE, SCHRITT, STAND, (0, .5, .75, .25), hub=1.2, auf=.16, tief=.4, kopf=3.0)
    S, tot = v.stehen(0), lambda i: v.sterben(i, liegt=3.7)
    q4.fertig(v, [('_H', [v.stehen(i) for i in range(121)], 30), ('_L', [lauf(i) for i in range(RUNDE + 1)], 30), ('_A', [schwanzschlag(v, i) for i in range(32)], 30), ('_B', [bruellen(v, i) for i in range(60)], 30), ('_T', [tot(i) for i in range(60)], 30)],
              [(S, 40, 22), (S, 90, 6), (S, 150, 35), (lauf(0), 90, 6), (lauf(10), 90, 6), (lauf(20), 90, 6), (schwanzschlag(v, 11), 60, 40), (bruellen(v, 30), 40, 8), (tot(59), 60, 30)], MASS, (-1, 0, 8), 58)
