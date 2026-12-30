"""Gebaeude von Genesis.

  blender -b --factory-startup -P gebaeude.py -- <was> <Ordner> <Schaden 0|1|2> <Schnee 0|1> [groesse] [proben] [schaubild.png]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bauten import *  # noqa: E402,F401,F403
from bauten import (G, TREFFER, Matrix, Satz, Vector, abspann, an, ausgabe, auf, becken, block, boden, container, dach, dreher, drehluefter, drehteil, ei, faesser, farn, fassade, flutlicht, gitter, gittermast, gruen, halle, haus, hin, k,  # noqa: E402
                    kette, klima, knochen, krallen, kugel, lage, leuchte, pfosten, quader, ranke, rippen, rohrleitung, rollkaefig, schaedel, schiene, seite, walze, wand, zug)


def zentrale(schaden=0, schnee=0):
    """Hauptlabor: schraeger Betonklotz mit Schaedel ueber dem Rippentor, dahinter die Glaskuppel mit dem Urwald"""
    k.neu(schaden, schnee)
    boden(270, 226, 36, 3)
    haus(-20, 78, -92, 92, .8, 46, 3, ein=8, seiten=(90, 270), arten='luft tafel team kasten')
    haus(-8, 60, -52, 52, 46, 26, 8, art='hell', ein=6, seiten=(90, 180, 270), arten='luft team tafel')
    dach(4, 66, -84, -56, 47, 5, .9, 22)
    dach(4, 66, 56, 84, 47, 7, .9, 22)
    # Tor: Pfeiler, dunkle Einfahrt, Rippenbogen, Schaedel
    for v in (1, -1):
        block(66, 96, v * 34 - 10, v * 34 + 10, .8, 54, 'weiss', 3)
        quader((93.4, v * 34, 30), (1.6, 11, 18), 'team', .3)
        leuchte((94.2, v * 34 - v * 7.6, 24), (.8, 1.3, 36))
        krallen(wand((80, v * 88.2, 24), 90 * v, 10), 20)
        W = wand((78, v * 70, .8), 0, 10)
        fassade(W, 34, 46, 11 + v, 'kasten luft')
        ranke(wand((78, v * 70, .8), 0, 10), 32, 45, 5 + v)
    quader((80, 0, 23), (4, 50, 46), 'schwarz', 0, schicht='klein')
    quader((86, 0, 48), (16, 50, 11), 'weiss', .6)
    quader((94.4, 0, 48), (1, 48, 2.4), 'gelb+warn', .1, schicht='klein')
    for i in range(3):
        leuchte((82.4, 0, 12 + i * 11), (.6, 44, 1.0))
    rippen(lage((124, 0, .8)), 46, 50, 4, 10.5, 2.5)
    schaedel(lage((90, 0, 70), 0, 12), 46)
    kette((70, 24, 76), (96, 8, 70), 1.0, 3)
    kette((70, -24, 76), (96, -8, 70), 1.0, 3)
    schiene(lage((112, 0, 0)), 40, 20)
    # Kuppel mit Urwald: Betonring, Stahlrippen, Glasfelder, durch gebrochene Felder waechst es heraus
    C, r = lage((-74, 0, 0)), 52
    drehteil([(r + 7, .5), (r + 7, 13), (r + 3, 17), (r - 2, 17)], 'weiss', wo=C, seiten=24, fase=.4, zu=False)
    n, m, w0 = 16, 5, 6
    P = lambda i, j, q=0: C @ Vector(((r + q) * math.cos(math.radians(90 * j / m)) * math.cos(math.tau * i / n), (r + q) * math.cos(math.radians(90 * j / m)) * math.sin(math.tau * i / n), 16 + (r + q) * .92 * math.sin(math.radians(90 * j / m))))
    S, R = Satz(schicht='klein'), random.Random(4)
    from bauten import bmesh
    for i in range(n):
        S.rohr([P(i, j / 3 * m / 5, .4) for j in range(0, 16)], 1.0, 'graphit', 6)
        for j in range(m):
            if j:
                S.rohr([P(i, j, .3), P(i + 1, j, .3)], .7, 'graphit', 5)
            t = R.random()
            if t < (.10 if an() else .45):
                continue
            E_ = [P(i + .06, j + .06), P(i + .94, j + .06), P(i + .94, j + .94), P(i + .06, j + .94)]
            bm = bmesh.new()
            bm.faces.new([bm.verts.new(p) for p in E_])
            hell = an() and t > .80
            k.teil(bm, 'licht' if hell else 'glas', schicht='licht' if hell else 'klein')
    S.dreh(C @ hin(z=16 + r * .92), [(6, -1), (6, 2), (3, 4), (0, 4)], 'graphit', 12)
    for i in range(12):
        farn(-74 + 57 * math.cos(i * 2.4), 57 * math.sin(i * 2.4), 13, 30 + i, 10)
    drehteil([(r + 7.3, 6), (r + 7.3, 10)], 'team', wo=C, seiten=24, zu=False)
    S.fertig()
    # Becken, Mast, Radar
    for i, v in enumerate((1, -1)):
        becken(lage((-14, v * 104 - v * 2, .8)), 8, 34, i)
        becken(lage((12, v * 104 - v * 2, .8)), 8, 34, i + 3)
        rohrleitung([(-30, v * 66, 9), (-26, v * 92, 9), (-14, v * 102, 9)], 2.4, 'stahl')
        flutlicht(118, v * 98, 180 - v * 35, 44)
        rollkaefig(lage((104, v * 72, .6), v * 12))
    h = gittermast(-118, -92, 104, 12)
    quader((-118, -92, h + 1), (10, 10, 2), 'graphit', .3)
    if an():
        knochen('RADAR', (-118, -92, h + 4))
        for i in range(-3, 4):
            quader((-118 + .5 * i * i - 2, -92 + i * 4.4, h + 9), (1.2, 4.6, 8), 'hell', .2, schicht='klein', knochen='RADAR')
        walze((-118, -92, h + 2), (-118, -92, h + 8), 1.4, 'stahl', schicht='klein', knochen='RADAR')
    container(lage((-104, 84, .8), 20), 'hell')
    faesser(lage((-70, 92, .8)), 7, 3)
    gruen([(-125, 20), (-128, -30), (-60, -70), (-46, 70), (-100, -60), (92, 100), (60, 104), (40, -104), (128, 50), (128, -52), (-20, -76), (-100, 60)], 2, (9, 17))
    abspann((-120, 120, -100, 100), 60, dict(SMOKE01=(20, 40, 74), SMOKE02=(-74, 0, 60), SMOKE03=(40, -70, 48), FIRE01=(20, 0, 74), SPARK01=(80, 30, 56)))


def kraftwerk(schaden=0, schnee=0):
    """Gaerreaktor: drei grosse Becken um einen Betonkern, Rohre, Luefter"""
    k.neu(schaden, schnee)
    boden(150, 150, 30, 5)
    drehteil([(34, .8), (30, 26), (27, 30), (0, 30)], 'weiss', wo=lage((-14, 0, 0), 22.5), seiten=8, fase=.5)
    drehteil([(22, 30), (20, 46), (0, 46)], 'hell', wo=lage((-14, 0, 0), 22.5), seiten=8, fase=.4)
    drehteil([(21.8, 36), (21.0, 42)], 'team', wo=lage((-14, 0, 0), 22.5), seiten=8, zu=False)
    drehluefter('FAN01', (-14, 0, 46), 13)
    for i in range(8):
        W = lage((-14, 0, 0), i * 45)
        quader((30, 0, 14), (6, 3, 27), 'beton', .4, wo=W @ lage(dreh=22.5))
        if i % 2:
            leuchte((29.6, 0, 20), (.8, 13, 1.4), wo=W @ Matrix.Rotation(0, 4, 'Y'))
    for i, (x, y) in enumerate(((44, 0), (6, 50), (6, -50))):
        becken(lage((x, y, .8), i * 25), 15, 46, i, ringe=4)
        a = math.atan2(y, x + 14)
        rohrleitung([(-14 + 26 * math.cos(a), 26 * math.sin(a), 12), (-14 + 38 * math.cos(a), 38 * math.sin(a), 12), (x - 18 * math.cos(a), y - 18 * math.sin(a), 8)], 3.2, 'stahl')
    for v in (1, -1):
        klima(lage((-58, v * 30, .8), 90), (18, 13, 10))
        rohrleitung([(-58, v * 30, 11), (-44, v * 24, 14), (-36, v * 14, 14)], 1.8, 'kupfer')
        for i in range(3):
            pfosten(-62 + i * 60, v * 70, 14, b=4)
        gitter(wand((-32, v * 70, 1), 90 * v), 54, 12, 4.5, .4, 2)
        gitter(wand((28, v * 70, 1), 90 * v), 54, 12, 4.5, .4, 2)
    haus(-70, -48, -12, 12, .8, 20, 4, ein=2, seiten=(180,), arten='tuer')
    krallen(wand((-14 + 27, -22, 14), -45, 10), 14)
    faesser(lage((52, 40, .8)), 7, 2)
    gruen([(60, 60), (62, -58), (-62, 60), (-60, -58), (34, 34), (34, -36), (-34, 48), (66, 20)], 6, (7, 13))
    abspann((-66, 66, -66, 66), 60, dict(SMOKE01=(-14, 0, 48), SMOKE02=(44, 0, 48), SMOKE03=(6, 50, 48), FIRE01=(-14, 0, 48), SPARK01=(6, -50, 40)))


def kaserne(schaden=0, schnee=0):
    """Wachhaus der Waerter: Halle, Rippentor, Waffenkammer, Uebungskaefig, Wachstand"""
    k.neu(schaden, schnee)
    boden(180, 150, 30, 7)
    halle(lage((-14, 30, .8)), 124, 66, 40, 1, 4, 26, 28)
    rippen(lage((66, 30, .8)), 30, 38, 3, 8, 1.8)
    ranke(wand((-14, 63, .8), 90), 100, 22, 3)
    schaedel(lage((48, 30, 47), 0, 10), 26)
    # Wachstand auf dem Dach
    quader((-50, 30, 48), (26, 26, 14), 'hell', .5)
    quader((-50, 30, 56.5), (31, 31, 3), 'weiss', .5)
    for a in range(0, 360, 90):
        leuchte((13.4, 0, 49.5), (.6, 20, 3.4), wo=lage((-50, 30, 0), a))
        quader((15.8, 0, 56.5), (.8, 18, 2.0), 'team', .1, wo=lage((-50, 30, 0), a))
    S = Satz(schicht='klein')
    S.antenne(hin(-58, 38, 58), 30)
    S.lampe(hin(-38, 22, 60), 2.0)
    S.fertig()
    # Uebungskaefig mit Tier
    for x in (-76, -22, 32):
        for y in (-62, -18):
            pfosten(x, y, 24)
    for x in (-49, 5):
        for y, a in ((-62, 270), (-18, 90)):
            gitter(wand((x, y, .8), a), 50, 21, 4.4, .55, 3, verbogen=2.4 if (x > 0 and a == 270) else 0)
    for x, a in ((-76, 180), (32, 0)):
        gitter(wand((x, -40, .8), a), 40, 21, 4.4, .55, 3)
    gitter(wand((-22, -40, .8), 0), 40, 21, 4.4, .55, 3)
    k.walze((-50, -40, 0), (-50, -40, 11), 1.6, 'holz', seiten=9)
    kette((-50, -40, 10), (-36, -34, 5), .8, 2)
    if an():
        zug([((14, -48, 2.5), .7, .7), ((6, -44, 5.0), 1.8, 1.8), ((-2, -40, 7.4), 3.0, 3.4), ((-8, -37, 8.2), 2.6, 3.0), ((-13, -34, 11.4), 1.5, 1.7), ((-18, -32, 11.8), 1.1, 1.2)], 'haut', seiten=10, schicht='klein')
        for x, y in ((-4, -42), (-6, -36)):
            walze((x, y, 7), (x + 2, y, 0.8), 1.2, 'haut', .7, 7, schicht='klein')
    container(lage((62, -40, .8), 90), 'plane')
    faesser(lage((62, -8, .8)), 6, 4)
    flutlicht(82, -66, 140, 36)
    gruen([(-84, 66), (-82, -2), (84, 66), (44, -70), (84, 0), (-30, -8), (8, -8)], 9, (6, 12))
    abspann((-80, 80, -66, 66), 60, dict(SMOKE01=(-20, 30, 44), SMOKE02=(20, 30, 44), SMOKE03=(-50, 30, 58), FIRE01=(0, 30, 44), SPARK01=(40, 40, 40)))


def brutstation(schaden=0, schnee=0):
    """Brutstation: Nester mit Rieseneiern unter Waermelampen, Becken, Halle mit Schleuse"""
    k.neu(schaden, schnee)
    boden(205, 190, 32, 9)
    halle(lage((-10, 46, .8)), 150, 72, 42, 2, 5, 34, 30)
    rippen(lage((86, 46, .8)), 38, 40, 3, 9, 2.0)
    for i in range(4):
        becken(lage((-80 + i * 24, -3, .8), i * 20), 8.4, 32, i)
    # Nester
    R = random.Random(3)
    for nr, (x, y, r) in enumerate(((-62, -56, 24), (0, -58, 26), (60, -40, 26))):
        drehteil([(r + 4, .6), (r + 3, 6), (r - 1, 7), (r - 3, 3.4)], 'weiss', wo=lage((x, y, 0)), seiten=14, fase=.35, zu=False)
        drehteil([(r + 3.7, 2.4), (r + 3.45, 4.4)], 'team', wo=lage((x, y, 0)), seiten=14, zu=False)
        drehteil([(r - 2, 2.6), (r * .6, 4.2), (0, 3.4)], 'holz', wo=lage((x, y, 0)), seiten=18, schicht='klein')
        for i in range(26):                                                                                 # Aeste des Nests
            a, q = R.uniform(0, 6.3), r * R.uniform(.62, .9)
            c = Vector((x + q * math.cos(a), y + q * math.sin(a), 5 + R.uniform(0, 1.4)))
            d = Vector((-math.sin(a), math.cos(a), R.uniform(-.15, .25))) * R.uniform(5, 9)
            walze(c - d, c + d, .7, 'holz', .3, 5, schicht='klein')
        for i in range(7 if an() else 3):
            a = i * 2.4
            q = r * .16 * math.sqrt(i) * 1.45
            ei(x + q * math.cos(a), y + q * math.sin(a), 3.4, R.uniform(4.2, 5.6), nr * 9 + i)
        W = lage((x, y, 0), 40 + nr * 95)                                                                  # Waermelampe am Ausleger
        S = Satz(schicht='klein', wo=W)
        S.rohr([(r + 7, 0, .8), (r + 7, 0, 30), (r * .7, 0, 36), (0, 0, 34)], 1.1, 'stahl', 8, 4)
        S.dreh(hin(z=26), [(8.0, 0), (7.4, 2.6), (2.6, 6.6), (2.0, 9), (0, 9)], 'graphit', 14, False)
        S.fertig()
        drehteil([(7.2, 26.3), (0, 26.4)], 'licht' if an() else 'schwarz', wo=W, seiten=14, zu=False, schicht='licht' if an() else 'klein')
        drehteil([(7.9, 26.4), (7.6, 28.2)], 'licht' if an() else 'schwarz', wo=W, seiten=14, zu=False, schicht='licht' if an() else 'klein')
    klima(lage((-88, 46, .8), 90), (22, 14, 12))
    drehluefter('FAN01', (-54, 46, 45), 11)
    ranke(wand((-10, 82, .8), 90), 120, 23, 6)
    krallen(wand((62, 82.4, 14), 90), 14)
    flutlicht(94, -86, 140, 40)
    faesser(lage((86, 0, .8)), 7, 5)
    gruen([(-94, 84), (94, 84), (-96, -20), (-94, -84), (-30, -84), (34, -84), (94, -60), (30, -14), (92, 14)], 12, (7, 14))
    abspann((-90, 90, -84, 84), 60, dict(SMOKE01=(-30, 46, 48), SMOKE02=(30, 46, 48), SMOKE03=(-56, -3, 34), FIRE01=(0, 46, 46), SPARK01=(-32, -3, 32)))


def felsen(x, y, r, h, saat, art='beton'):
    """Kantiger Felsblock"""
    R = random.Random(saat)
    from bauten import bmesh
    bm = bmesh.new()
    for i in range(26):
        a, u = R.uniform(0, math.tau), R.uniform(0, 1)
        q = r * (1 - .55 * u * u) * R.uniform(.75, 1.05)
        bm.verts.new((x + q * math.cos(a), y + q * math.sin(a), .4 + u * h * R.uniform(.85, 1)))
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    k.teil(bm, art, fase=.35)


def stamm(x, y, h, r, saat, laub=True):
    """Baumfarn: Stamm mit Schopf"""
    R = random.Random(saat)
    d = Vector((R.uniform(-.12, .12), R.uniform(-.12, .12), 1))
    if not an():
        h *= .5
    P = [(Vector((x, y, .5)) + d * h * t + Vector((math.sin(t * 3 + saat) * r * .5, 0, 0)), r * (1.25 - .55 * t), r * (1.25 - .55 * t)) for t in (0, .15, .35, .6, .8, 1)]
    zug([(tuple(p), a, b) for p, a, b in P], 'holz', seiten=8, schicht='klein')
    if laub and an():
        farn(P[-1][0].x, P[-1][0].y, h * .62, saat * 2 + 1, P[-1][0].z - 1, 11)


def kadaver(M, g):
    """Abgenagter Futterrest: Rippen und Fleisch"""
    zug([((-g * .5, 0, g * .12), g * .05, g * .05), ((-g * .2, 0, g * .22), g * .13, g * .11), ((g * .2, 0, g * .22), g * .15, g * .12), ((g * .5, 0, g * .10), g * .06, g * .06)], 'fleisch', seiten=8, wo=M, schicht='klein')
    for i in range(5):
        for v in (1, -1):
            zug([((-g * .28 + i * g * .14, 0, g * .33), g * .02, g * .02), ((-g * .28 + i * g * .14, v * g * .17, g * .28), g * .022, g * .022), ((-g * .27 + i * g * .14, v * g * .19, g * .10), g * .012, g * .012)], 'knochen', seiten=5, wo=M, schicht='klein')


def futterlager(schaden=0, schnee=0):
    """Futterlager: offene Kuehlhalle mit haengenden Rindern, Futtersilos, Rampe fuer die Sammler"""
    k.neu(schaden, schnee)
    boden(220, 190, 32, 11)
    halle(lage((-34, 34, .8)), 120, 84, 46, 1, 4, 0, 0)
    # Vordach mit Fleischhaken
    for y in (-2, 34, 70):
        block(70, 78, y - 4, y + 4, .8, 44, 'weiss', 1)
    quader((50, 34, 47), (64, 90, 4), 'hell', .5)
    quader((82.4, 34, 47), (1, 88, 3), 'team', .15)
    quader((26, 34, 22), (1.4, 60, 40), 'schwarz', 0, schicht='klein')
    leuchte((27.2, 34, 41), (.8, 58, 1.6))
    for i in range(5):
        x, y = 40 + (i % 2) * 22, 6 + i * 14
        kette((x, y, 45), (x + .1, y, 38), .7, 0)
        if an() or i % 2:
            zug([((x, y, 39), .7, .7), ((x, y, 34), 2.6, 1.9), ((x, y, 26), 4.4, 3.2), ((x, y, 18), 4.0, 3.0), ((x, y, 13), 1.6, 1.4)], 'fleisch', seiten=9, schicht='klein')
            for j in range(4):
                quader((x + 3.1, y, 18 + j * 4), (.6, 5.4 - abs(j - 1.5), .8), 'knochen', .1, schicht='klein')
    for v in (0, 1):                                                                                      # Silos
        M = lage((-70 + v * 40, -48, .8))
        for a in range(4):
            W = M @ lage(dreh=45 + a * 90)
            quader((11, 0, 7), (2.4, 2.4, 14), 'graphit', .2, wo=W)
        drehteil([(3, 7), (15, 18), (15, 52), (12, 58), (4, 62), (0, 62)], 'weiss', wo=M, seiten=20, fase=.25)
        for z in (24, 34, 44):
            drehteil([(15.5, z), (15.5, z + 1.4)], 'graphit', wo=M, seiten=20, zu=False, schicht='klein')
        drehteil([(15.3, 27), (15.3, 32)], 'team', wo=M, seiten=20, zu=False)
        for a in (0, 90, 180, 270):
            leuchte((15.4, 0, 40), (.6, 1.8, 7), wo=M @ lage(dreh=a + 20))
    rohrleitung([(-50, -48, 60), (-50, -20, 60), (-50, 4, 47)], 2.2, 'stahl')
    # Andockplatz
    quader((50, -46, 1.2), (92, 62, 1.2), 'graphit', .3)
    for v in (1, -1):
        quader((50, -46 + v * 29, 1.9), (92, 2.4, .5), 'gelb+warn', .05, schicht='klein')
    for i, (x, y) in enumerate(((0, -22), (12, -22), (24, -24))):
        quader((x, y, 6), (10, 10, 10), 'holz', .4, wo=None)
        quader((x, y, 6), (10.6, 1.4, 10.6), 'graphit', .1, schicht='klein')
    quader((6, -22, 15.6), (10, 9, 9), 'holz', .4)
    rippen(lage((100, 34, .8)), 60, 52, 1, 9, 2.2)
    faesser(lage((-96, -14, .8)), 8, 6)
    flutlicht(100, -84, 140, 42)
    ranke(wand((-34, 76, .8), 90), 100, 24, 9)
    gruen([(-102, 84), (-104, -80), (100, 84), (-20, -84), (-102, 10), (96, -10), (10, 84)], 15, (7, 13))
    for n, p in dict(DOCKSTART01=(150, -46, 0), DOCKWAITING01=(150, -46, 0), DOCKWAITING02=(180, -46, 0), DOCKWAITING03=(210, -46, 0), DOCKWAITING04=(150, -86, 0), DOCKWAITING05=(180, -86, 0), DOCKWAITING06=(210, -86, 0), DOCKACTION=(54, -46, 1.6), DOCKEND=(150, -6, 0)).items():
        knochen(n, p)
    abspann((-98, 98, -84, 84), 60, dict(SMOKE01=(-34, 34, 50), SMOKE02=(-70, -48, 60), SMOKE03=(50, 34, 50), FIRE01=(-10, 34, 48), SPARK01=(60, 10, 48)))


def gehege(schaden=0, schnee=0):
    """Grossgehege: Betonring mit Riesengitter, Urwald darin, hochgezogenes Fallgatter nach vorn"""
    k.neu(schaden, schnee)
    boden(280, 250, 36, 13, frei=lambda x, y: x < 100 and abs(y) < 90)
    H = 50
    quader((-14, 0, .5), (218, 208, 1.0), 'sack', .3)
    for y in (104, -104):                                                                               # Seitenwaende
        block(-124, 96, y - 7, y + 7, .8, 20, 'weiss', 1.5)
        a = 90 if y > 0 else 270
        for i in range(3):
            fassade(wand((-88 + i * 73, y + (6.6 if y > 0 else -6.6), .8), a), 60, 19, 20 + i, 'team luft kasten')
            gitter(wand((-88 + i * 73, y, 20), a), 66, H - 16, 5.6, .85, 3)
        for i in range(4):
            pfosten(-124 + i * 73, y, H + 6, b=11)
    block(-131, -117, -100, 100, .8, 20, 'weiss', 1.5)
    for y in (-51, 51):
        gitter(wand((-124, y, 20), 180), 92, H - 16, 5.6, .85, 3)
    pfosten(-124, 0, H + 6, b=11)
    for y in (-72, 72):                                                                                 # vorn
        block(89, 103, y - 32, y + 32, .8, 20, 'weiss', 1.5)
        gitter(wand((96, y, 20), 0), 60, H - 16, 5.6, .85, 3)
    for v in (1, -1):                                                                                   # Torhaus
        block(82, 114, v * 44 - 10, v * 44 + 10, .8, 78, 'weiss', 3)
        quader((112.6, v * 44, 40), (1.6, 11, 22), 'team', .3)
        leuchte((111.6, v * 34.6, 30), (1.2, .9, 48))
        krallen(wand((98, v * 53.4, 22), 90 * v, 3), 20)
        drehteil([(3, 79), (3, 82), (0, 84)], 'licht' if an() else 'schwarz', wo=lage((98, v * 44, 0)), seiten=12, schicht='licht' if an() else 'klein')
    block(84, 112, -38, 38, 64, 15, 'hell', 1)
    quader((112.2, 0, 66), (1.0, 70, 2.8), 'gelb+warn', .1, schicht='klein')
    gitter(wand((104, 0, 50), 0), 66, 13, 6.0, 1.2, 1)                                                 # Fallgatter, oben
    for i in range(12):
        walze((104, -33 + i * 6, 50), (104, -33 + i * 6, 43), 1.3, 'graphit', .1, 7, schicht='klein')
    schaedel(lage((110, 0, 90), 0, 14), 52)
    for v in (1, -1):
        kette((96, v * 30, 79), (96, v * 14, 92), 1.1, 1)
    # Leben im Gehege
    felsen(-84, 66, 26, 26, 4)
    felsen(-58, 78, 16, 15, 9)
    felsen(-92, -70, 20, 18, 12)
    for i, (x, y, h) in enumerate(((-100, 30, 46), (-66, -78, 52), (-20, 80, 44), (30, -80, 48), (52, 78, 40), (-104, -30, 40))):
        stamm(x, y, h, 3.0, 5 + i)
    drehteil([(30, 1.0), (27, 1.5), (0, 1.3)], 'wasser', wo=lage((-62, -24, 0)) @ Matrix.Diagonal((1.2, .8, 1, 1)), seiten=20, schicht='klein')
    kadaver(lage((4, 46, 1), 30), 26)
    kadaver(lage((20, -52, 1), 140), 18)
    ranke(wand((-40, 111, .8), 90), 80, 20, 5)
    ranke(wand((20, -111, .8), 270), 70, 20, 6)
    flutlicht(132, 112, 200, 60)
    flutlicht(132, -112, 160, 60)
    gruen([(-50, 60), (-80, 40), (-30, -84), (-88, -46), (0, 84), (70, 82), (66, -82), (-40, -56), (-96, 0), (-20, -6), (40, 60), (134, 80), (134, -80), (-60, 40)], 19, (11, 19))
    abspann((-120, 120, -100, 100), 70, dict(SMOKE01=(98, 44, 80), SMOKE02=(-84, 66, 26), SMOKE03=(98, -44, 80), FIRE01=(98, 0, 80), SPARK01=(-50, 104, 40)))


def voliere(schaden=0, schnee=0):
    """Voliere: hohe Gitterkuppel um eine Felsnadel mit Horst"""
    k.neu(schaden, schnee)
    boden(200, 200, 33, 17)
    r = 74
    drehteil([(r + 8, .5), (r + 8, 14), (r + 3, 17), (r - 4, 17), (r - 4, .8)], 'weiss', seiten=28, fase=.4, zu=False)
    drehteil([(r + 8.3, 5), (r + 8.3, 10)], 'team', seiten=28, zu=False)
    P = lambda i, h: Vector((r * math.cos(math.radians(h)) * math.cos(math.tau * i / 20), r * math.cos(math.radians(h)) * math.sin(math.tau * i / 20), 17 + 88 * math.sin(math.radians(h))))  # noqa: E731
    S = Satz(schicht='klein')
    for i in range(20):
        if i in (0, 1, 19):
            continue                                                                                    # Ausflug nach vorn
        if not an() and i in (6, 12, 13):
            S.rohr([P(i, h) for h in range(0, 30, 6)], 1.1, 'graphit', 7)
            continue
        S.rohr([P(i, h) for h in range(0, 85, 7)], 1.1, 'graphit', 7)
    for h in (16, 34, 52, 70):
        S.rohr([P(i, h) for i in range(2 if h < 60 else 0, 19 if h < 60 else 21)], .9, 'stahl', 6)
    S.dreh(hin(z=17 + 86), [(12, -1), (12, 2), (5, 5), (0, 5)], 'graphit', 16)
    S.fertig()
    leuchte((0, 0, 110), (3, 3, 5))
    for v in (1, -1):
        zug([(tuple(P(v * 2, h) * 1.0), 3.2, 2.6) for h in range(0, 61, 10)], 'knochen', seiten=9, schicht='klein')
        quader((r * .84, v * r * .60, 13), (14, 12, 26), 'weiss', .6)
        leuchte((r * .84 + 7.4, v * r * .60, 14), (.8, 5, 14))
    # Felsnadel
    felsen(-8, 0, 34, 26, 21)
    felsen(-14, 6, 22, 58, 22)
    felsen(-20, 2, 13, 78, 24)
    felsen(18, -26, 14, 34, 25)
    for (x, y, z, q), s in (((-20, 2, 77, 13), 1), ((18, -26, 34, 10), 2)):
        drehteil([(q, z), (q + 1.6, z + 3.4), (q - 2, z + 4.2), (q * .4, z + 1.8), (0, z + 1.8)], 'holz', wo=lage((x, y, 0)), seiten=14, schicht='klein')
        R = random.Random(s)
        for i in range(16):
            a = R.uniform(0, 6.3)
            c, d = Vector((x + q * math.cos(a), y + q * math.sin(a), z + 2.6)), Vector((-math.sin(a), math.cos(a), R.uniform(-.2, .3))) * 5
            walze(c - d, c + d, .6, 'holz', .3, 5, schicht='klein')
        for i in range(3):
            ei(x + 3.4 * math.cos(i * 2.1), y + 3.4 * math.sin(i * 2.1), z + 1.6, 2.9, i + s)
    kadaver(lage((40, 24, .8), 60), 18)
    for v in (1, -1):
        becken(lage((-78, v * 78, .8)), 9, 34, 3 + v)
    container(lage((74, 82, .8), 12), 'plane')
    flutlicht(88, -88, 140, 44)
    gruen([(-40, 40), (-46, -36), (24, 44), (10, -52), (-90, 50), (-92, -50), (40, 92), (30, -92), (92, 50), (92, -50), (-50, 4)], 23, (9, 16))
    abspann((-90, 90, -90, 90), 60, dict(SMOKE01=(-20, 0, 80), SMOKE02=(60, 40, 20), SMOKE03=(-60, 40, 20), FIRE01=(0, 0, 40), SPARK01=(40, -50, 40)))


def umbau(schaden=0, schnee=0):
    """Umbauhalle: Labor mit Glasfront, davor ein Tier auf dem Tisch unter Greifarmen"""
    k.neu(schaden, schnee)
    boden(200, 180, 33, 19)
    haus(-88, 6, -74, 74, .8, 48, 14, ein=7, seiten=(90, 180, 270), arten='luft tafel team kasten rohr')
    dach(-78, -4, -64, 64, 49, 12, .8, 26, frei=lambda x, y: abs(y) < 26)
    drehteil([(24, 48), (22, 58), (0, 58)], 'hell', wo=lage((-40, 0, 0), 22.5), seiten=8, fase=.4)
    drehteil([(18, 58), (18, 60)] + [(18 * math.cos(math.radians(a)), 60 + 15 * math.sin(math.radians(a))) for a in range(15, 91, 15)], 'glas', wo=lage((-40, 0, 0)), seiten=16)
    drehteil([(18.4, 58), (18.4, 60.5)], 'licht' if an() else 'schwarz', wo=lage((-40, 0, 0)), seiten=16, zu=False, schicht='licht' if an() else 'klein')
    for i in range(5):                                                                                 # Glasfront mit Becken dahinter
        y = -54 + i * 27
        quader((1.5, y + 13.5, 24), (6, 4, 46), 'weiss', .4)
        quader((1.0, y, 25), (1, 22, 32), 'licht' if (an() and i % 2 == 0) else 'glas', 0, schicht='licht' if (an() and i % 2 == 0) else 'klein')
        for j in (-1, 1):
            quader((2.0, y, 25 + j * 6), (1, 23, .9), 'graphit', .05, schicht='klein')
        quader((2.4, y, 6), (1.4, 21, 9), 'team' if i % 2 else 'hell', .3)
    # Tisch mit Tier in halber Ruestung
    T = lage((54, 0, .8))
    drehteil([(34, 0), (33, 5), (30, 6), (0, 6)], 'graphit', wo=T, seiten=20, fase=.3)
    drehteil([(33.8, 1.6), (33.4, 3.6)], 'licht' if an() else 'schwarz', wo=T, seiten=20, zu=False, schicht='licht' if an() else 'klein')
    tier = len(k.TEILE)
    zug([((-34, 0, 12), .8, .8), ((-22, 0, 14), 2.6, 2.8), ((-10, 0, 17), 6.0, 7.2), ((4, 0, 18), 7.0, 8.4), ((14, 0, 18), 5.2, 6.4), ((21, 0, 20), 3.2, 3.8), ((27, 0, 20.5), 3.4, 3.2), ((35, 0, 18.5), 1.9, 1.7)], 'haut', seiten=14, wo=T)
    for x, v in ((-8, 1), (-8, -1), (12, 1), (12, -1)):
        zug([((x, v * 5.5, 17), 3.0, 3.0), ((x + 2, v * 8, 11), 2.3, 2.3), ((x, v * 8, 6.6), 1.7, 1.7)], 'haut', seiten=9, wo=T, schicht='klein')
    from bestie import haut
    fell = haut((0.300, 0.150, 0.060), (0.430, 0.270, 0.130), (0.050, 0.026, 0.016), (0.56, 0.45, 0.27), streifen=.40, schuppe=2.6, mass=.30, kraft=(1, .75, .22)[schaden])                # hebt sich vom dunklen Tisch ab
    for o, *_ in k.TEILE[tier:]:
        a = o.data.attributes.new('streifen', 'FLOAT', 'POINT')
        a.data.foreach_set('value', [1.0] * len(o.data.vertices))
        o.data.materials.clear()
        o.data.materials.append(fell)
    for x, v in ((-8, 1), (-8, -1), (12, 1), (12, -1)):
        walze(T @ Vector((x, v * 8, 7.4)), T @ Vector((x, v * 8, 9)), 2.6, 'stahl', seiten=10, schicht='klein')
    for i in range(4):                                                                                 # Panzerplatten auf dem Ruecken
        x = -9 + i * 6.2
        for v in (1, -1):
            quader((x, v * 4.4, 25.2 - abs(i - 1.6) * .8), (5.6, 7.4, 1.0), 'hell' if i % 2 else 'team', .25, wo=T @ Matrix.Translation((0, 0, 0)) @ Matrix.Rotation(0, 4, 'X'), schicht='klein')
    S = Satz(schicht='klein')
    for i, (x, y) in enumerate(((34, 44), (76, 40), (34, -44), (76, -40))):                            # Greifarme
        if not an() and i == 1:
            continue
        drehteil([(6, .8), (5.4, 6), (3.4, 7), (3.4, 12), (0, 12)], 'gelb', wo=lage((x, y, 0)), seiten=14, fase=.2)
        v = 1 if y > 0 else -1
        zx = 50 + (x - 54) * .35
        for a, b, d in (((x, y, 12), (x, y + v * 4, 38), 2.4), ((x, y + v * 4, 38), (zx, v * 14, 42), 2.0), ((zx, v * 14, 42), (zx, v * 9, 30), 1.2)):
            S.rohr([a, b], d, 'gelb' if d > 1.3 else 'stahl', 9)
            kugel(b, d * 1.35, 'graphit', 12, 8, schicht='klein')
        for w in (1, -1):
            S.rohr([(zx, v * 9, 30), (zx + w * 2, v * 8.4, 27.4), (zx + w * .6, v * 7.6, 25.4)], .5, 'stahl', 6)
    S.fertig()
    for i in range(3):
        becken(lage((-66 + i * 30, 84, .8), i * 30), 8, 32, i)
    container(lage((-50, -84, .8)), 'hell')
    schaedel(lage((2, 0, 53), 0, 8), 26)
    flutlicht(94, 84, 215, 44)
    faesser(lage((78, -72, .8)), 8, 8)
    gruen([(94, 40), (94, -44), (-94, 84), (-94, -84), (20, 84), (24, -80), (60, 84)], 27, (8, 13))
    abspann((-88, 88, -80, 80), 60, dict(SMOKE01=(-40, 0, 62), SMOKE02=(-40, 50, 50), SMOKE03=(-40, -50, 50), FIRE01=(-60, 30, 50), SPARK01=(40, 40, 38)))


def turm(schaden=0, schnee=0):
    """Wachturm: Betonstiel mit Rippen, oben die Kanzel; das Geschuetz dreht sich"""
    k.neu(schaden, schnee)
    drehteil([(24, .4), (22, 5), (16, 8), (0, 8)], 'beton', wo=lage(dreh=22.5), seiten=8, fase=.4)
    drehteil([(11, 8), (8.6, 40), (15, 50), (16, 58), (13.4, 58), (13.4, 53), (0, 53)], 'weiss', wo=lage(dreh=22.5), seiten=8, fase=.35)
    drehteil([(15.75, 51.8), (16.05, 55.6)], 'team', wo=lage(dreh=22.5), seiten=8, zu=False)
    for i in range(4):
        W = lage(dreh=45 + i * 90)
        zug([((19, 0, 6), 1.9, 1.5), ((16.5, 0, 18), 1.8, 1.4), ((13, 0, 34), 1.6, 1.2), ((17, 0, 50), 1.3, 1.0), ((21, 0, 60), .8, .7), ((21.6, 0, 66), .25, .25)], 'knochen', seiten=8, wo=W, schicht='klein')
        quader((19, 0, 6.5), (6, 6, 3), 'stahl', .3, wo=W, schicht='klein')
        leuchte((10.6, 0, 26), (.7, 1.6, 16), wo=lage(dreh=i * 90))
    S = Satz(schicht='klein')
    for z in range(4, 19):                                                                             # Leiter
        S.kasten(hin(-11.5 + (z - 4) * .16, 0, z * 2.6), (.5, 5, .5), 'stahl')
    S.fertig()
    knochen('TURRET01', (0, 0, 58))
    knochen('TURRETEL01', (0, 0, 66), 'TURRET01')
    if an() or schaden == 1:
        q = dict(knochen='TURRET01')
        drehteil([(8, 58), (7, 61), (0, 61)], 'graphit', seiten=14, **q)
        for v in (1, -1):
            seite([(-5, 60), (6, 60), (4, 69), (-3, 69)], v * 4.4 - 1, v * 4.4 + 1, 'hell', .2, **q)
        quader((-7, 0, 64), (6, 9, 8), 'hell', .4, **q)
        quader((-7, 0, 68.4), (4, 6, .8), 'team', .1, **q)
        e = dict(knochen='TURRETEL01')
        quader((0, 0, 66), (13, 6.4, 5.4), 'graphit', .4, **e)
        for v in (1, -1):
            walze((5, v * 1.9, 66), (27, v * 1.9, 66), .85, 'stahl', seiten=10, **e)
            walze((24, v * 1.9, 66), (28, v * 1.9, 66), 1.25, 'graphit', seiten=10, **e)
            walze((6, v * 1.9, 66), (13, v * 1.9, 66), 1.5, 'graphit', seiten=10, **e)
            quader((-1, v * 6.8, 66), (9, 5.4, 6), 'plane', .3, **e)
            leuchte((3.8, v * 6.8, 67), (.5, 3.6, 1.2), knochen='TURRETEL01')
            knochen(f'MUZZLE0{1 if v > 0 else 2}', (29, v * 1.9, 66), 'TURRETEL01')
    else:
        for v in (1, 2):
            knochen(f'MUZZLE0{v}', (29, 0, 66), 'TURRETEL01')
    gruen([(19, 6), (-16, -14)], 31, (6, 8))
    abspann((-20, 20, -20, 20), 24, dict(SMOKE01=(0, 0, 58), SMOKE02=(8, 8, 30), SMOKE03=(-8, 8, 20), FIRE01=(0, 0, 58), SPARK01=(4, 0, 54)))


def grube(schaden=0, schnee=0):
    """Kettenbestie: ein Spucker, bis zum Hals in einer Grube angekettet; Hals und Kopf folgen dem Ziel"""
    import bpy
    from bestie import Bestie, haut
    k.neu(schaden, schnee)
    drehteil([(40, .4), (38, 6), (34, 9), (27, 9), (25, 2), (0, 1.4)], 'weiss', wo=lage(dreh=22.5), seiten=16, fase=.4)
    drehteil([(38.9, 2.6), (38.3, 5)], 'team', wo=lage(dreh=22.5), seiten=16, zu=False)
    drehteil([(25.6, 3), (0, 3.2)], 'licht' if an() else 'schwarz', seiten=18, zu=False, schicht='licht' if an() else 'klein')
    R = random.Random(8)
    for i in range(16):                                                                                # Schlamm, Knochen und Blasen auf der Bruehe
        a, r = i * 2.4, 12.5 + 11 * ((i * .618) % 1)
        g = R.uniform(1.8, 4.2)
        drehteil([(g, 3.05), (g * .7, 3.75), (0, 3.95)], 'sack', wo=lage((r * math.cos(a), r * math.sin(a), 0), R.uniform(0, 90)) @ Matrix.Diagonal((1.5, .8, 1, 1)), seiten=9, zu=False, schicht='klein')
        if an() and i % 2:
            kugel((r * math.cos(a + .5), r * math.sin(a + .5), 3.2), R.uniform(.7, 1.6), 'licht', 10, 6, schicht='licht')
        if i % 4 == 0:
            p = Vector((r * math.cos(a + .2), r * math.sin(a + .2), 3))
            zug([(p, .7, .6), (p + Vector((1.2, .8, 3.0)), .55, .45), (p + Vector((3.2, 1.6, 4.6)), .15, .15)], 'knochen', seiten=7, schicht='klein')
    for i in range(6):
        W = lage(dreh=30 + i * 60)
        quader((31, 0, 12), (8, 7, 9), 'graphit', .5, wo=W)
        zug([((36, 0, 8), 1.7, 1.4), ((38, 0, 18), 1.4, 1.2), ((34, 0, 28), .3, .3)], 'knochen', seiten=7, wo=W, schicht='klein')
        a = W @ Vector((28, 0, 15))
        if i in (1, 4) or an():
            kette(a, (a.x * .34, a.y * .34, 19), 1.0, 2)
    knochen('TURRET01', (0, 0, 8))
    knochen('TURRETEL01', (4, 0, 36), 'TURRET01')
    knochen('MUZZLE01', (31, 0, 37), 'TURRETEL01')
    if schaden < 2:
        q = lambda p: tuple(Vector(p) * .1)  # noqa: E731
        for name, ketten, dreiecke in (('TURRET01', [([((-4, 0, -2), 11.5, 12.5), ((-3, 0, 10), 10, 10.5), ((-5, 0, 20), 6.8, 7.4), ((-4, 0, 28), 5.4, 5.8), ((2, 0, 35), 4.8, 4.9), ((6, 0, 37), 4.2, 4.2)], 4)], 2600),
                                       ('TURRETEL01', [([((1, 0, 37), 4.6, 4.6), ((8, 0, 39.5), 6.6, 5.6), ((15, 0, 39.4), 5.6, 4.4), ((23, 0, 38.4), 4.2, 3.0), ((28, 0, 37.6), 2.4, 1.8)], 2), ([((4, 0, 34.5), 4.6, 2.2), ((13, 0, 31.6), 4.2, 1.7), ((22, 0, 29.6), 3.1, 1.3), ((26, 0, 29.4), 1.6, 1.0)], .5)], 3400)):
            B = Bestie.__new__(Bestie)
            B.K, B.ketten, B.hart, B.halb = {'K': (None, Vector())}, [], [], {}
            for P, weich in ketten:
                B.kette([(q(p), a * .1, b * .1) for p, a, b in P], 'K', weich * .1)
            if name == 'TURRETEL01':
                for v in (1, -1):
                    B.kette([(q((7, v * 5.2, 43.6)), .12, .12), (q((13, v * 5.0, 43.8)), .15, .14), (q((18, v * 3.4, 42)), .08, .08)], 'K', .12)
                    B.kette([(q((12.4, v * 5.5, 41.6)), .16, .13), (q((12.4, v * 8, 41.8)), .2, .16)], 'K', .06, (1, 0, 0), True)
            o = B.forme(.055, dreiecke, 2)
            o.data.transform(Matrix.Scale(10, 4))
            namen = {'bauch': lambda V, N: (-N[:, 2] - .05) * 1.4, 'streifen': lambda V, N: N[:, 2] * 1.3 + .9}
            for a, fn in namen.items():
                B.farbe(a, fn)
            o.data.materials.append(haut((0.050, 0.066, 0.080), (0.105, 0.120, 0.115), (0.52, 0.37, 0.030), (0.60, 0.50, 0.18), streifen=.42, schuppe=2.6, muster='tupfen', saum=0, mass=.30))      # vom Stamm der Saeurespucker
            k.TEILE.append((o, name, 'rumpf'))
            bpy.ops.object.select_all(action='DESELECT')
        e = dict(knochen='TURRETEL01', schicht='klein')
        for v in (1, -1):
            kugel((12.6, v * 5.2, 41.6), 1.15, 'licht', 10, 6, knochen='TURRETEL01', schicht='licht')
            for i in range(8):
                x, y = 9.5 + i * 2.3, 4.9 - i * .33
                walze((x, v * y, 36.6), (x - .4, v * y, 33.6 - (i % 2) * .7), .55, 'ei', .05, 6, **e)
                walze((x - .5, v * (y - .8), 32.0 - i * .34), (x - .7, v * (y - .8), 34.4 - i * .34), .5, 'ei', .05, 6, **e)
            zug([((3, v * 5.2, 42), .9, .9), ((-2, v * 7.6, 45), .75, .75), ((-8, v * 8.4, 45.4), .1, .1)], 'knochen', seiten=7, **e)
        for i in range(6):                                                                              # Rueckenstacheln, Halseisen
            t = i / 5
            p = Vector((-13 + t * 9, 0, 14 + t * 21))
            walze(p, p + Vector((-6.5 + 2 * t, 0, 4.5)), 1.4, 'knochen', .1, 7, knochen='TURRET01', schicht='klein')
        W = Matrix.Translation((-5, 0, 20.5)) @ Matrix.Rotation(math.radians(6), 4, 'Y')
        drehteil([(7.4, -2), (8.8, -2), (8.8, 2), (7.4, 2)], 'hell', wo=W, seiten=16, fase=.2, zu=False, knochen='TURRET01')
        for i in range(6):
            quader((8.9, 0, 0), (1.2, 2.2, 2.6), 'team' if i % 2 else 'stahl', .15, wo=W @ lage(dreh=i * 60), knochen='TURRET01')
    gruen([(42, 14), (-30, -34), (-36, 26)], 33, (6, 9))
    abspann((-34, 34, -34, 34), 30, dict(SMOKE01=(0, 0, 14), SMOKE02=(24, 12, 10), SMOKE03=(-24, 12, 10), FIRE01=(20, -16, 10), SPARK01=(-20, -20, 12)))


def zaun(schaden=0, schnee=0):
    """Elektrozaun: ein Stueck laengs x, 25 Einheiten im Spiel"""
    k.neu(schaden, schnee)
    L = 62.5
    block(-L / 2, L / 2, -4.5, 4.5, 0, 6, 'beton', .8)
    for x in (-L / 2 + 5.5, L / 2 - 5.5):
        quader((x, 0, 17), (6, 7, 34), 'weiss', .5)
        quader((x, 0, 35), (7.4, 8.4, 2), 'graphit', .3)
        quader((x, 0, 26), (6.6, 7.6, 4), 'team', .15)
        drehteil([(1.5, 36), (1.5, 38), (0, 39)], 'licht' if an() else 'schwarz', wo=lage((x, 0, 0)), seiten=10, schicht='licht' if an() else 'klein')
    S = Satz(schicht='klein')
    for i in range(4):
        z = 11 + i * 6.6
        if an():
            walze((-L / 2 + 8, 0, z), (L / 2 - 8, 0, z), .42, 'licht', seiten=6, schicht='licht')
        elif i % 2:
            S.rohr([(-L / 2 + 8, 0, z), (-4, 2, z - 5), (6, 3, z - 11)], .42, 'stahl', 6, 3)
        for x in (-L / 2 + 8.6, L / 2 - 8.6):
            S.dreh(Matrix.Translation((x, 0, z)) @ Matrix.Rotation(math.radians(90), 4, 'Y'), [(1.4, -.8), (1.4, 0), (.8, .3), (.8, .9)], 'graphit', 9)
    for x in (-10, 10):
        S.rohr([(x, 0, 6), (x, 0, 32)], .7, 'graphit', 7)
    S.fertig()
    abspann((-L / 2, L / 2, -5, 5), 12, dict(SMOKE01=(0, 0, 8), SMOKE02=(12, 0, 8), SMOKE03=(-12, 0, 8)))


def urschacht(schaden=0, schnee=0):
    """Urschacht: tiefes, gluehendes Loch mit Betonkranz, Foerderkraenen und Ketten - hier schlaeft der Behemoth"""
    k.neu(schaden, schnee)
    boden(260, 260, 37, 29, frei=lambda x, y: math.hypot(x, y) < 88)
    r = 66
    for i in range(16):
        W = lage(dreh=i * 22.5)
        keil_ = [(r, 10), (r + 2, 16), (r + 14, 16), (r + 22, 9), (r + 24, .5)]
        drehteil(keil_ + [(r, .5), (r, 10)], 'weiss' if i % 4 else 'hell', wo=W, seiten=3, a0=.6, a1=21.9, fase=.4)
        if i % 4 == 0:
            quader((r + 18.4, 0, 9), (8, 16, 9), 'graphit', .5, wo=W @ lage(dreh=11.2))
            leuchte((r + 9, 0, 16.6), (8, 14, .8), wo=W @ lage(dreh=11.2))
    drehteil([(r + 1, 14), (r - 4, 8), (r - 14, 5), (r - 18, 2.2), (r - 30, 1.6), (0, 1.5)], 'schwarz', seiten=32, zu=False)
    for q, z in ((r - 5, 8.6), (r - 15, 5.4)):                                                           # gluehende Ringe in der Tiefe
        drehteil([(q + 1.6, z + .5), (q, z)], 'licht' if an() else 'schwarz', seiten=32, zu=False, schicht='licht' if an() else 'klein')
    drehteil([(r - 24, 2.4), (0, 2.6)], 'licht' if an() else 'schwarz', seiten=28, zu=False, schicht='licht' if an() else 'klein')
    # Ruecken des Schlafenden unter dem Rost
    zug([((-36, -6, 1), 5, 4), ((-22, -2, 6), 13, 9), ((0, 2, 8), 18, 12), ((20, 2, 6), 12, 9), ((36, -3, 2), 6, 5)], 'haut', seiten=16)
    for i in range(9):
        t = i / 8
        x, h = -32 + t * 62, 5 + 11 * math.sin(math.pi * t)
        y = -6 + 9 * math.sin(math.pi * t)
        walze((x, y, 4 + 13 * math.sin(math.pi * t)), (x - 4, y, 6 + 13 * math.sin(math.pi * t) + h), 3.6, 'knochen', .3, 7, schicht='klein')
    for a in (20, 80, 140, 200, 260, 320):                                                              # Kraene mit Ketten
        if not an() and a in (80, 260):
            continue
        W = lage(dreh=a)
        for v in (1, -1):
            zug([((r + 14, v * 7, 14), 3.4, 2.8), ((r + 20, v * 6, 40), 3.0, 2.4), ((r + 6, v * 4, 66), 2.4, 2.0), ((r - 18, v * 1.6, 76), 1.4, 1.4)], 'knochen', seiten=9, wo=W, schicht='klein')
        quader((r + 14, 0, 18), (14, 24, 6), 'graphit', .5, wo=W)
        quader((r + 21.6, 0, 18), (1, 16, 4), 'team', .1, wo=W)
        kugel((r - 18, 0, 76), 3.4, 'stahl', 12, 8, wo=W, schicht='klein')
        p, q = W @ Vector((r - 18, 0, 74)), W @ Vector((16, 0, 14))
        kette(p, q, 1.7, 5)
    # Schaltwarte
    haus(-122, -92, -122, -80, .8, 30, 33, ein=3, seiten=(0, 90), arten='tuer team luft')
    h = gittermast(-108, 108, 86, 12)
    drehteil([(3, h), (3, h + 3), (0, h + 4)], 'licht' if an() else 'schwarz', wo=lage((-108, 108, 0)), seiten=10, schicht='licht' if an() else 'klein')
    for x, y in ((104, 104), (84, 112), (112, 84)):
        becken(lage((x, y, .8)), 9, 36, x)
    flutlicht(116, -116, 135, 56)
    schaedel(lage((-107, -101, 40), 45, 8), 30)
    faesser(lage((92, -112, .8)), 9, 9)
    rohrleitung([(104, 94, 8), (92, 72, 8), (74, 54, 8)], 3.4, 'stahl')
    gruen([(-120, 60), (-60, 120), (122, 20), (20, 122), (20, -122), (-60, -122), (122, -60), (-122, -20), (-80, 122)], 35, (10, 18))
    abspann((-116, 116, -116, 116), 70, dict(SMOKE01=(0, 0, 20), SMOKE02=(-107, -101, 34), SMOKE03=(80, 30, 20), FIRE01=(0, 20, 14), SPARK01=(60, 60, 20)))


SICHT = dict(abstand=560, winkel=38, neig=34, hoehe=20)
FAN = lambda: (61, dreher(('FAN01',), 61))  # noqa: E731
BAU = dict(zentrale=('JGNBZEN', zentrale, lambda: (241, dreher(('RADAR',), 241)), dict(SICHT, abstand=640)), kraftwerk=('JGNBKRW', kraftwerk, FAN, dict(SICHT, abstand=370)),
           kaserne=('JGNBKAS', kaserne, None, dict(SICHT, abstand=440)), brutstation=('JGNBBRU', brutstation, FAN, dict(SICHT, abstand=500)),
           futterlager=('JGNBFUT', futterlager, None, dict(SICHT, abstand=520)), gehege=('JGNBGEH', gehege, None, dict(SICHT, abstand=700)), voliere=('JGNBVOL', voliere, None, dict(SICHT, abstand=560, hoehe=40)),
           umbau=('JGNBUMB', umbau, None, dict(SICHT, abstand=480)), turm=('JGNBTUR', turm, None, dict(SICHT, abstand=210, hoehe=34)), grube=('JGNBGRU', grube, None, dict(SICHT, abstand=220, hoehe=18)),
           zaun=('JGNBZAU', zaun, None, dict(SICHT, abstand=170, winkel=60, hoehe=16)), urschacht=('JGNBURS', urschacht, None, dict(SICHT, abstand=680)))

TREFFER.update(JGNBZEN=[(80, -62, 44, 27, 0), (-6, 46, 74, 25, None), (62, -30, 74, 20, None)], JGNBKRW=[(-2, -16, 44, 16, None), (50, -8, 42, 14, -20), (2, 56, 46, 12, None)],
               JGNBKAS=[(44, 6, 38, 20, -60), (-48, 48, 42, 19, None)], JGNBBRU=[(40, 18, 42, 22, -90), (-52, 62, 44, 21, None)],
               JGNBFUT=[(-62, -2, 44, 22, -90), (-10, 50, 48, 21, None), (72, -8, 47, 20, -45), (-30, -48, 56, 15, None)], JGNBUMB=[(8, -48, 44, 24, 0), (-70, 40, 50, 25, None)])

if __name__ == '__main__':
    ausgabe(*BAU[sys.argv[sys.argv.index('--') + 1]])
