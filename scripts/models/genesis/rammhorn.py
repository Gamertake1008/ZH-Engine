"""Rammhorn von Genesis: Triceratops mit Stahlspitzen auf den Hoernern und Panzerplatten.

  blender -b --factory-startup -P rammhorn.py -- <Ordner> [bild.png] [groesse] [proben]     JGNRAM und Bewegungen _H _L _A _B _T
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vierbeiner as q4  # noqa: E402
from vierbeiner import Vector, b, kurve  # noqa: E402

MASS = 1.45
RUMPF = [((-18.5, 0, 5.4), .16, .18), ((-15.2, 0, 6.3), .70, .80), ((-11.8, 0, 7.5), 1.55, 1.75), ((-8.6, 0, 8.8), 2.85, 3.10), ((-5.0, 0, 9.7), 3.85, 4.00), ((-1.0, 0, 9.8), 4.40, 4.40),
         ((2.8, 0, 9.2), 4.10, 4.20), ((6.0, 0, 8.8), 3.10, 3.40), ((8.8, 0, 8.9), 2.20, 2.45)]
SCHAEDEL = [((9.8, 0, 9.4), 2.05, 2.25), ((11.8, 0, 9.0), 1.95, 2.05), ((13.8, 0, 8.0), 1.35, 1.65), ((15.6, 0, 7.0), .88, 1.20), ((16.8, 0, 6.1), .42, .80)]
KIEFER = [((11.4, 0, 7.2), 1.40, .80), ((13.6, 0, 6.2), 1.00, .66), ((15.6, 0, 5.4), .52, .46)]
RUNDE, STAND, SCHRITT = 20, .55, 7.0
WEG = SCHRITT / STAND * MASS


def schild(t, stoff, r0, r1, dick, versatz=0.0, winkel=118, gruppe='haut', schritte=(5, 26)):
    """Nackenschild: gewoelbter Faecher um den Hinterkopf, Rand gewellt"""
    import bmesh
    bm = bmesh.new()
    M = Vector((10.1, 0, 9.9))
    def ort(g, r, h):
        a = math.radians(g)
        quer = Vector((0, math.sin(a), math.cos(a)))
        hinten = Vector((-1, 0, 0))
        n = (Vector((1, 0, 0)) * .82 + quer * .57)
        return M + quer * r * (1.0 + .10 * abs(math.sin(a))) * .84 + hinten * (r * .62 + .035 * r * r) + n * h
    L = []
    for h in (versatz + dick, versatz):
        L.append([[bm.verts.new(ort(winkel * (2 * j / schritte[1] - 1), r0 + (r1 - r0) * (i / schritte[0]) * (1 + .035 * math.cos(9 * math.pi * (2 * j / schritte[1] - 1)) * (i == schritte[0])), h * (1 - .55 * (i == schritte[0])))) for j in range(schritte[1] + 1)] for i in range(schritte[0] + 1)])
    O, U = L
    A, B = schritte
    for i in range(A):
        for j in range(B):
            bm.faces.new((O[i][j], O[i][j + 1], O[i + 1][j + 1], O[i + 1][j])), bm.faces.new((U[i][j], U[i + 1][j], U[i + 1][j + 1], U[i][j + 1]))
        for j in (0, B):
            bm.faces.new((O[i][j], O[i + 1][j], U[i + 1][j], U[i][j]))
    for j in range(B):
        for i in (0, A):
            bm.faces.new((O[i][j], O[i][j + 1], U[i][j + 1], U[i][j]))
    t.dazu(bm, stoff, 'KOPF', gruppe)
    return ort


def baue():
    np = b.np
    v4 = q4.Vierbeiner('JGNRAM', (0, 0, 9.5), ((-5.8, 2.5, 8.6), (-4.0, 2.9, 5.3), (-6.0, 2.9, 2.4), (-5.4, 2.9, .5)), ((4.6, 2.5, 7.6), (3.3, 3.0, 4.8), (4.5, 2.9, 2.0), (4.8, 2.9, .5)),
                       (1.5, 0, 9.5), (8.0, 0, 8.9), (9.9, 0, 9.2), (11.4, 0, 7.6), ((-8.0, 0, 9.0), (-10.8, 0, 7.9), (-13.4, 0, 6.9), (-15.8, 0, 6.1)))
    t = v4.t
    c = t.kette
    c(RUMPF, ['SCHWANZ4', 'SCHWANZ3', 'SCHWANZ2', 'SCHWANZ1', 'BECKEN', 'BRUST', 'BRUST', 'HALS'], .8)
    c(SCHAEDEL, 'KOPF', .6)
    c(KIEFER, 'KIEFER', .14)
    for s in (1, -1):
        c([((10.6, 1.7 * s, 8.4), .60, 1.0), ((12.6, 1.6 * s, 7.6), .55, .80), ((13.6, 1.2 * s, 7.1), .35, .5)], 'KOPF', .4)       # Wangen
        c([((10.9, 1.35 * s, 10.6), .75, .70), ((12.3, 1.35 * s, 10.3), .70, .55)], 'KOPF', .5)                                    # Hornansatz
        c([((12.35, 1.75 * s, 9.15), .34, .32), ((12.5, 1.75 * s, 9.12), .34, .32)], 'KOPF', .2, ab=True)
    c([((14.6, 0, 8.7), .55, .55), ((15.3, 0, 8.6), .45, .5)], 'KOPF', .4)
    v4.bein('H', ((1.7, 2.7), (1.55, 2.15), (1.25, 1.40), (1.15, 1.35), (.98, 1.05), (1.15, 1.15)))
    v4.bein('V', ((1.35, 2.0), (1.35, 1.65), (1.10, 1.20), (1.00, 1.05), (.90, .92), (1.05, 1.05)))
    t.forme(.15, 5200)
    v4.gelenke()
    t.farbe('bauch', lambda V, N: np.clip((-N[:, 2] - .1) * 1.4, 0, 1) * (V[:, 2] > 4))
    t.farbe('flanke', lambda V, N: np.clip((9.5 - V[:, 2]) / 4.0, 0, 1) * np.clip((V[:, 2] - 2.5) / 3, 0, 1))
    t.farbe('streifen', lambda V, N: np.clip((N[:, 2] + .5) * 1.2, 0, 1) * np.clip((V[:, 2] - 5) / 2.5, 0, 1) * np.clip((9 - V[:, 0]) / 2, 0, 1))
    t.farbe('dunkel', lambda V, N: np.maximum(np.clip((2.2 - V[:, 2]) / 1.8, 0, 1), np.clip((V[:, 0] - 14.2) / 2, 0, 1) * .7))
    wunden = b.narben(RUMPF, (4.6, 96, 3.4, 60, 3), (-2.6, 100, 4.0, 55, 3), (-6.4, -84, 3.4, 60, 3), (1.0, -98, 4.2, 60, 4))
    haut = b.haut((0.165, 0.150, 0.130), (0.310, 0.250, 0.185), (0.050, 0.036, 0.032), (0.52, 0.45, 0.34), streifen=.24, schuppe=2.4, muster='flecken', narben=wunden)
    t.haut.data.materials.append(haut)
    H = b.horn()
    metall, blech = b.metall(), b.metall('team', (0.60, 0.60, 0.60), (0.30, 0.30, 0.30), (0.30, 0.28, 0.26))
    stahl = b.metall('spitze', (0.20, 0.20, 0.195), (0.55, 0.54, 0.50), (0.12, 0.06, 0.03))
    auge, licht, schwarz = b.einfach('auge', (0.95, 0.42, 0.03), schatten=0.1, oben=(0.9, 1.1)), b.einfach('licht', (1, 1, 1)), b.einfach('schwarz', (0.012, 0.011, 0.010), schatten=0.2)
    ort = schild(t, b.haut((0.300, 0.105, 0.050), (0.330, 0.150, 0.080), (0.045, 0.024, 0.022), (0.52, 0.45, 0.34), streifen=.55, schuppe=2.4, muster='flecken'), 1.3, 6.2, .55)
    schild(t, blech, 2.9, 5.3, .22, .50, 40, 'team', (3, 12)), schild(t, metall, 2.6, 5.6, .14, .46, 47, 'haut', (3, 14))
    for i in range(13):                                                  # Zacken am Rand
        g = -108 + 18 * i
        p, d = ort(g, 5.8, .25), (ort(g, 6.8, .2) - ort(g, 5.8, .25))
        t.horn([p, p + d * .9, p + d * 1.55], .52, H, 'KOPF', seiten=5)
    for s in (1, -1):
        t.kugel((12.45, 1.55 * s, 9.12), .30, auge, 'KOPF'), t.kugel((12.52, 1.81 * s, 9.12), (.08, .05, .20), schwarz, 'KOPF', u=6, v=5)
        P = [Vector(p) for p in ((11.6, 1.4 * s, 10.7), (13.6, 1.9 * s, 12.2), (16.0, 2.2 * s, 13.0), (18.4, 2.1 * s, 13.2))]
        t.horn(P, .92, H, 'KOPF', seiten=10)
        t.horn([P[2] - (P[2] - P[1]) * .15, P[2] + (P[3] - P[2]) * .55, P[3] + Vector((1.1, 0, .1))], .60, stahl, 'KOPF', seiten=10)          # Stahlspitze
        for u in (.62, .80):
            p = P[1].lerp(P[2], u)
            t.kugel(p, (.22, .72 - .12 * u, .72 - .12 * u), metall, 'KOPF', u=8, v=6)
        t.rohr([(9.0, 1.5 * s, 11.2), (10.0, 2.2 * s, 11.4), (11.0, 2.2 * s, 11.2), (12.2, 1.85 * s, 11.5)], .13, schwarz, 'KOPF')
    t.horn([(14.8, 0, 9.0), (15.5, 0, 10.2), (16.4, 0, 10.9)], .62, H, 'KOPF', seiten=8)
    t.horn([(16.2, 0, 6.8), (17.1, 0, 6.0), (17.2, 0, 4.9)], .62, H, 'KOPF', seiten=7)                                      # Schnabel
    v4.krallen('H', H, 1.25, .75), v4.krallen('V', H, 1.15, .65)
    # Panzer
    for x0, x1, breit, kn, ab in ((-7.4, -3.9, 58, 'BECKEN', .15), (-4.3, -.6, 62, 'BECKEN', .32), (.6, 3.4, 62, 'BRUST', .15), (3.0, 6.2, 56, 'BRUST', .32)):
        t.platte(RUMPF, x0, x1, breit, metall, kn, ab=ab, spitz=.08, gruppe='haut', laengs=4, quer=10)
        for s in (1, -1):
            t.platte(RUMPF, x0 + .42, x1 - .40, breit * .32, blech, kn, dick=.11, ab=ab + .20, laengs=3, quer=4, mitte=s * breit * .58)
            for x in (x0 + .24, x1 - .22):
                for g in (.22, .93):
                    t.niete(RUMPF, x, s * breit * g, ab + .26, .15, metall, kn)
    for x, kn in ((-3.0, 'BECKEN'), (2.2, 'BRUST')):
        t.platte(RUMPF, x - .36, x + .36, 180, metall, kn, dick=.17, ab=.06, laengs=1, quer=28, gruppe='haut')
        for g in (-1, 1):
            t.platte(RUMPF, x - .18, x + .18, 7, licht, kn, dick=.12, ab=.26, laengs=1, quer=2, gruppe='licht', mitte=g * 76)
    for x, kn in ((-14, 'SCHWANZ3'), (-12, 'SCHWANZ2'), (-10, 'SCHWANZ1'), (-8.2, 'SCHWANZ1')):
        p = t.auf(RUMPF, x, 0, -.12)
        t.horn([p, p + Vector((-.3, 0, .6)), p + Vector((-.9, 0, 1.0))], .4, H, kn, seiten=5)
    for i, x in enumerate((-5.6, -2.5, 2.0, 4.6)):                                          # Buckel mit Leuchten auf dem Ruecken
        t.kugel(t.auf(RUMPF, x, 0, .55), (.55, .30, .16), licht, 'BECKEN' if x < 0 else 'BRUST', 'licht', u=8, v=4)
    return v4


def rammen(v, i, n=30):
    """Ausholen, vor, Kopf reisst hoch"""
    t = i / (n - 1)
    vor = kurve(t, (0, 0), (.28, -2.2), (.45, 3.2), (.65, 2.6), (1, 0))
    F = [(0, 0, 0, 0)] * 4
    return v.stellung((vor, 0, kurve(t, (0, -.3), (.28, -1.3), (.45, -.8), (1, -.3))), kurve(t, (0, 0), (.28, 3), (.45, 2), (.60, -6), (1, 0)), 0, 0, (kurve(t, (0, 0), (.3, 5), (.6, -5), (1, 0)), 0),
                      (kurve(t, (0, 2), (.28, 24), (.44, 26), (.60, -9), (1, 2)), 0), (kurve(t, (0, 0), (.28, 26), (.44, 20), (.60, -7), (1, 0)), 0, 0), kurve(t, (0, 3), (.45, 5), (.6, 20), (1, 3)), (kurve(t, (0, 0), (.3, -5), (.5, 5), (1, 0)), 0), 0, F)


def bruellen(v, i, n=60):
    t = i / (n - 1)
    f = kurve(t, (0, 0), (.25, 1), (.75, 1), (1, 0))
    z = math.sin(t * 60) * f
    return v.stellung((-.4 * f, 0, -.3 - .3 * f), -4 * f, 0, 0, (-3 * f, 0), (2 - 7 * f + z, 4 * math.sin(t * 9) * f), (-8 * f, 0, 5 * math.sin(t * 9) * f), 3 + 24 * f, (-3 * f, 6 * math.sin(t * 12) * f))


if __name__ == '__main__':
    v = baue()
    lauf = lambda i: v.gang(i, RUNDE, SCHRITT, STAND, (0, .5, .5, 0), hub=1.5, auf=.35, tief=.5)
    S = v.stehen(0)
    q4.fertig(v, [('_H', [v.stehen(i) for i in range(121)], 30), ('_L', [lauf(i) for i in range(RUNDE + 1)], 30), ('_A', [rammen(v, i) for i in range(30)], 30), ('_B', [bruellen(v, i) for i in range(60)], 30), ('_T', [v.sterben(i) for i in range(60)], 30)],
              [(S, 40, 22), (S, 90, 6), (S, 150, 35), (lauf(0), 90, 6), (lauf(5), 90, 6), (lauf(10), 90, 6), (lauf(15), 90, 6), (rammen(v, 9), 60, 12), (rammen(v, 18), 60, 12), (bruellen(v, 30), 40, 8), (v.sterben(20), 60, 20), (v.sterben(59), 60, 30)], MASS, (0, 0, 8), 60)
