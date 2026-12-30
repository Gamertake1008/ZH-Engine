"""Baukasten fuer die Gebaeude von Genesis: Kaefige, Brutbecken, Riesenknochen, Farne, Krallenspuren, Schaedel. Grundlage: ../superwaffen/lager.py.

Gebaut wird G mal so gross wie im Spiel. Farben: rauer, feuchter Beton, dunkelgruener Stahl, Erde und Pflanzen; Leuchtendes nimmt die Spielerfarbe an.
"""
import math
import os
import random
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
for p in ('mercer', 'superwaffen', ''):
    sys.path.insert(0, os.path.join(HIER, '..', p))
import bmesh  # noqa: E402
from lager import (Matrix, Satz, Vector, abspann, an, auf, block, container, dach, dreher, drehluefter, drehteil, f, faesser, fassade, flutlicht, gittermast, haus, hin, k, klima,  # noqa: E402,F401
                   knochen, kugel, lage, leuchte, luefter, quader, rohrleitung, seite, walze, wand)
from baukasten import zug  # noqa: E402

G = 2.5
k.FARBEN.update(sack=(0.150, 0.115, 0.075), beton=(0.255, 0.250, 0.225))
k.FAHRZEUGFARBEN.update(weiss=(0.335, 0.335, 0.300), hell=(0.150, 0.170, 0.135), graphit=(0.068, 0.072, 0.066), sack=(0.150, 0.115, 0.075), knochen=(0.520, 0.440, 0.310), blatt=(0.075, 0.150, 0.030), blatt2=(0.125, 0.170, 0.035),
                        wasser=(0.030, 0.062, 0.055), fleisch=(0.300, 0.070, 0.050), haut=(0.115, 0.100, 0.075), ei=(0.480, 0.420, 0.300))
k.WEICH.update(wasser=.3, knochen=.20, blatt=.5, blatt2=.5, fleisch=.6, haut=.8, ei=.25, sack=.6)


def boden(bx, by, feld=34, saat=1, frei=None):
    """Erde mit unregelmaessigen, teils fehlenden Betonplatten, dazwischen Gruen"""
    R = random.Random(saat)
    quader((0, 0, 0.2), (bx, by, 0.5), 'sack', 0.2)
    nx, ny = max(1, round((bx - 4) / feld)), max(1, round((by - 4) / feld))
    fx, fy = (bx - 4) / nx, (by - 4) / ny
    for i in range(nx):
        for j in range(ny):
            x, y = (i - (nx - 1) / 2) * fx, (j - (ny - 1) / 2) * fy
            if (frei and frei(x, y)) or R.random() < (0.05 if an() else 0.2):
                continue
            quader((x, y, 0.55 + R.uniform(-0.15, 0.10)), (fx - R.uniform(0.7, 1.6), fy - R.uniform(0.7, 1.6), 0.9), 'beton', 0.25)


def farn(x, y, r, saat=0, z=0.6, zahl=9):
    """Farnbuschen aus gebogenen Wedeln, von beiden Seiten sichtbar"""
    if not an() and saat % 3 == 0:
        return
    R = random.Random(saat)
    bm = bmesh.new()
    for i in range(zahl):
        a, l, h = math.tau * i / zahl + R.uniform(-.3, .3), r * R.uniform(.75, 1.15), r * R.uniform(.5, .95)
        d, q = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        reihe = []
        for j in range(6):
            t = j / 5
            m = Vector((x, y, z)) + d * l * t + Vector((0, 0, h * math.sin(math.pi * min(1, t * .92 + .04)) * (1 - .25 * t)))
            b = r * .20 * math.sin(math.pi * (t * .86 + .12)) + .02
            reihe.append((m - q * b - Vector((0, 0, b * .35)), m, m + q * b - Vector((0, 0, b * .35))))
        for u in (0, -.12):
            V = [[bm.verts.new(p + Vector((0, 0, u))) for p in z_] for z_ in reihe]
            for p, s in zip(V, V[1:]):
                for j in (0, 1):
                    bm.faces.new((p[j], p[j + 1], s[j + 1], s[j]) if u else (p[j], s[j], s[j + 1], p[j + 1]))
    k.teil(bm, 'blatt' if saat % 2 else 'blatt2', schicht='klein')


def gruen(punkte, saat=0, r=(7, 13)):
    R = random.Random(saat)
    for i, (x, y) in enumerate(punkte):
        farn(x + R.uniform(-2, 2), y + R.uniform(-2, 2), R.uniform(*r), saat * 13 + i)


def ranke(M, b, h, saat):
    """Ranken, die von oben ueber eine Wand haengen (M wie wand(): x laengs, y hoch, z heraus)"""
    R = random.Random(saat)
    bm = bmesh.new()
    for i in range(int(b / 3.2)):
        x, l = -b / 2 + (i + .5) * 3.2 + R.uniform(-1, 1), h * R.uniform(.25, .95)
        for j in range(int(l / 2.4)):
            y, s = h - j * 2.4 - R.uniform(0, 1), R.uniform(1.3, 2.3)
            c = M @ Vector((x + R.uniform(-1.1, 1.1), y, R.uniform(.5, 1.5)))
            u, v, n = (M.to_3x3() @ Vector(q) for q in ((s, R.uniform(-.6, .6), 0), (R.uniform(-.5, .5), -s * 1.3, .5), (0, 0, 1)))
            bm.faces.new([bm.verts.new(q) for q in (c - u * .5, c + v, c + u * .5, c - v * .35)])
    if bm.faces:
        k.teil(bm, 'blatt', schicht='klein')
    else:
        bm.free()


def rippen(M, b, h, n=4, tief=9.0, r=2.0, luecke=0):
    """Torbogen aus Riesenrippen: paarweise gebogene Knochen laengs x von M, b lichte Breite, h Scheitel"""
    for i in range(n):
        for v in (1, -1):
            if not an() and (i * 2 + (v > 0)) % 5 == 1:
                continue
            x, s = -i * tief, 1 - .06 * i
            P = [((x, v * (b / 2 + r * .6), 0), r * 1.15), ((x + .6, v * (b / 2 + r * 1.9) * 1.03, h * .32 * s), r * 1.1), ((x + 1.0, v * b * .50, h * .64 * s), r * .95), ((x + .8, v * b * .30, h * .90 * s), r * .7), ((x, v * b * .07 + v * luecke, h * s), r * .30)]
            Q = []
            for j in range(len(P) - 1):                                                                       # weich durch die Punkte
                a, c = P[j], P[j + 1]
                Q += [(Vector(a[0]).lerp(Vector(c[0]), u) + Vector((0, v * 2.0 * math.sin(math.pi * u) * (j < 3), 0)), a[1] + (c[1] - a[1]) * u) for u in (0, .33, .66)]
            Q.append((Vector(P[-1][0]), P[-1][1]))
            zug([(tuple(p), q * 1.15, q * .85) for p, q in Q], 'knochen', seiten=9, eck=1.0, quer=(1, 0, 0), wo=M, schicht='klein')
            quader((x, v * (b / 2 + r * .6), 1.6), (r * 3.2, r * 3.2, 3.2), 'beton', .4, wo=M)
            quader((x, v * (b / 2 + r * .8), 5.0), (r * 2.9, r * 2.7, 1.2), 'stahl', .15, wo=M, schicht='klein')


def schaedel(M, g, maul=16):
    """Schaedel eines Raubsauriers als ein Volumen mit durchgehenden Fenstern: Nase nach +x, g = Laenge, Ursprung am Hinterkopf, Kiefer um maul Grad offen"""
    import bpy
    from bestie import Bestie
    W = M @ Matrix.Scale(g / 10, 4)
    B = Bestie.__new__(Bestie)
    B.K, B.ketten, B.hart, B.halb = {'K': (None, Vector())}, [], [], {}
    c = lambda P, weich=.35, ab=False, quer=(0, 1, 0): B.kette(P, 'K', weich, quer, ab)  # noqa: E731
    c([((.3, 0, .5), 1.0, 1.25), ((1.8, 0, .75), 1.55, 1.45), ((3.2, 0, .8), 1.45, 1.40), ((4.8, 0, .55), 1.02, 1.28), ((6.8, 0, .30), .86, 1.10), ((8.6, 0, .05), .72, .92), ((9.5, 0, -.15), .50, .66)], .5)
    for v in (1, -1):
        c([((.4, 1.0 * v, 1.5), .30, .30), ((1.7, 1.25 * v, 2.0), .34, .30), ((3.0, 1.15 * v, 2.05), .36, .34), ((4.2, .72 * v, 1.65), .26, .24), ((7.6, .42 * v, 1.12), .20, .16)], .35)      # Brauen- und Nasenleiste
        c([((.2, 1.05 * v, .2), .34, .42), ((.9, 1.35 * v, -.55), .32, .36), ((2.4, 1.42 * v, -.62), .28, .28), ((4.4, 1.0 * v, -.55), .24, .24)], .3)                                      # Jochbogen
    for x, z, r, h, s in ((1.35, .55, .42, .72, 0), (3.0, .95, .50, .62, 0), (4.75, .55, .62, .52, 0), (8.35, .45, .34, .24, 0)):                                                            # Schlaefe, Auge, Fenster, Nase: quer durch
        for v in (1, -1):
            c([((x, v * .55, z), r, h), ((x, v * 2.4, z), r * 1.12, h * 1.12)], .16, True, (1, 0, 0))
    c([((1.5, 0, -1.5), 1.0, .75), ((5.0, 0, -1.15), .66, .62), ((8.6, 0, -1.0), .42, .34)], .3, True)                                                                                      # Gaumen
    q, s = math.cos(math.radians(maul)), math.sin(math.radians(maul))
    u = lambda x, y, z: (.7 + x * q + z * s, y, -.75 - x * s + z * q)  # noqa: E731
    for v in (1, -1):
        c([(u(-.3, 1.22 * v, .1), .24, .40), (u(1.2, 1.22 * v, -.25), .26, .74), (u(3.0, 1.0 * v, -.28), .25, .60), (u(5.6, .66 * v, -.20), .26, .46), (u(7.7, .30 * v, -.10), .30, .42)], .3)
        c([(u(2.0, .8 * v, -.25), .26, .30), (u(2.0, 2.2 * v, -.25), .30, .34)], .1, True, (1, 0, 0))
    o = B.forme(.10, 3400, 2)
    o.data.transform(W)
    o.data.materials.append(k.stoff('knochen'))
    k.TEILE.append((o, 'ROOTTRANSFORM', 'rumpf'))
    bpy.ops.object.select_all(action='DESELECT')
    zahn = lambda P, D, r: zug([(W @ Vector(P), r, r * .8), (W @ (Vector(P) + Vector(D) * .55 + Vector((.04, 0, 0))), r * .8, r * .62), (W @ (Vector(P) + Vector(D)), r * .08, r * .08)], 'ei', seiten=6, schicht='klein')  # noqa: E731
    R = random.Random(int(g))
    for v in (1, -1):
        for i in range(10):
            t = i / 9
            x, y = 3.7 + t * 5.3, 1.02 - .60 * t ** 1.4
            zahn((x, v * y, -.34 - .035 * i), (-.16, v * .03, -(.86 + .42 * math.sin(math.pi * min(1, t * 1.25))) * R.uniform(.7, 1.1)), .15 * g / 10)
            if i < 9:
                zahn(u(3.0 + t * 4.9, v * (.92 - .60 * t), .30), (-.05, 0, R.uniform(.45, .72)), .13 * g / 10)
        if an():
            kugel((2.98, v * 1.02, .92), .36, 'licht', 12, 8, wo=W, schicht='licht')


def krallen(M, g, n=4):
    """Krallenspuren im Beton (M wie wand())"""
    S = Satz(schicht='klein')
    for i in range(n):
        x = (i - (n - 1) / 2) * g * .24
        for j in range(5):
            t = j / 4 - .5
            S.kasten(M @ hin(x + t * g * .35, -t * g, .12, dreh=-20), (g * .05 * (1.25 - abs(t) * 1.6), g * .30, .35), 'schwarz')
    S.fertig()


def gitter(M, b, h, schritt=5.0, r=.55, quer=3, art='graphit', verbogen=0, spitz=True):
    """Gitterwand aus dicken Staeben (M wie wand(): x laengs, y hoch, z heraus)"""
    S, n = Satz(schicht='klein'), max(2, round(b / schritt))
    for i in range(n + 1):
        x = -b / 2 + i * b / n
        w = 0
        if not an() and i in (n // 2, n // 2 + 1, n // 3):
            if i == n // 2:
                continue
            w = 5 if i > n // 2 else -4
        elif verbogen and i in (n // 2, n // 2 + 1):
            w = verbogen * (1 if i > n // 2 else -1)
        S.rohr([M @ Vector(p) for p in ((x, 0, 0), (x + w, h * .45, abs(w) * .6), (x + w * .4, h * .75, abs(w) * .3), (x, h, 0))] if w else [M @ Vector((x, 0, 0)), M @ Vector((x, h, 0))], r, art, 7, 3 if w else 0)
        if spitz:
            S.dreh(M @ Matrix.Translation((x, h, 0)) @ Matrix.Rotation(math.radians(-90), 4, 'X'), [(r * 1.3, 0), (0, r * 5)], art, 6, False)
    for j in range(quer):
        y = h * (.08 + .84 * j / max(1, quer - 1))
        S.kasten(M @ hin(0, y, 0), (b, 1.3, 1.5), 'stahl', .1)
    S.fertig()


def pfosten(x, y, h, licht=True, b=5.0):
    """Betonpfosten eines Kaefigs mit Stahlkappe und Leuchte"""
    M = lage((x, y, 0))
    quader((0, 0, h / 2), (b, b, h), 'weiss', .5, wo=M)
    quader((0, 0, 1.6), (b + 2.4, b + 2.4, 3.2), 'beton', .4, wo=M)
    quader((0, 0, h + .7), (b + 1.4, b + 1.4, 1.6), 'graphit', .3, wo=M)
    quader((0, 0, h * .62), (b + .6, b + .6, h * .13), 'team', .15, wo=M)
    if licht:
        drehteil([(1.2, h + 1.4), (1.2, h + 3.0), (0, h + 3.6)], 'licht' if an() else 'schwarz', wo=M, seiten=10, schicht='licht' if an() else 'klein')


def becken(M, r, h, saat=0, wesen=True, ringe=3):
    """Brutbecken: Glaszylinder voll leuchtender Naehrloesung, darin ein zusammengerolltes Tier"""
    drehteil([(r * 1.32, 0), (r * 1.32, h * .06), (r * 1.18, h * .10), (r * 1.18, h * .16), (0, h * .16)], 'graphit', wo=M, seiten=20, fase=.15)
    drehteil([(r * 1.16, h * .88), (r * 1.22, h * .91), (r * 1.22, h * .97), (r * .9, h * 1.03), (r * .45, h * 1.05), (0, h * 1.05)], 'weiss', wo=M, seiten=20, fase=.15)
    drehteil([(r * 1.235, h * .925), (r * 1.235, h * .955)], 'team', wo=M, seiten=20, zu=False)
    heil = an()
    drehteil([(r, h * .15), (r, h * .90)], 'licht' if heil else 'glas', wo=M, seiten=20, zu=False, schicht='licht' if heil else 'klein')
    for i in range(ringe):
        z = h * (.16 + .73 * (i + 1) / (ringe + 1))
        drehteil([(r * 1.0, z - .5), (r * 1.09, z - .5), (r * 1.09, z + .5), (r * 1.0, z + .5)], 'graphit', wo=M, seiten=20, zu=False, schicht='klein')
    for i in range(6):
        W = M @ lage(dreh=i * 60 + 30)
        quader((r * 1.04, 0, h * .53), (r * .10, r * .13, h * .76), 'graphit', .06, wo=W, schicht='klein')
    if wesen and heil:
        for g_ in range(0, 360, 60):                                                                                    # Schatten des Tiers hinter jedem Fenster
            W = M @ lage(dreh=g_ + (saat * 17) % 9)
            P = [(-.02, .30), (.20, .38), (.30, .52), (.24, .66), (.05, .72), (-.16, .67), (-.24, .56), (-.16, .47)]
            Q = []
            for i, (y, z) in enumerate(P):
                d = (.05, .09, .125, .135, .12, .085, .05, .02)[i] * r * 1.05
                Q.append((((math.sqrt(max(0, 1 - y * y)) + .012) * r, y * r * 1.05, z * h), d, .03 * r))
            zug(Q, 'schwarz', seiten=6, quer=(0, .7, .7), wo=W, schicht='klein')
            kugel((0, 0, 0), 1, 'schwarz', 8, 6, wo=W @ Matrix.Translation((r * 1.0, .02 * r, .30 * h)) @ Matrix.Diagonal((.05 * r, .15 * r, .055 * h, 1)), schicht='klein')
    S = Satz(schicht='klein', wo=M)
    for i in range(3):
        a = math.radians(i * 120 + 15)
        S.rohr([(r * .5 * math.cos(a), r * .5 * math.sin(a), h * 1.03), (r * .6 * math.cos(a), r * .6 * math.sin(a), h * 1.16), (r * 1.35 * math.cos(a), r * 1.35 * math.sin(a), h * 1.10), (r * 1.45 * math.cos(a), r * 1.45 * math.sin(a), h * .5),
                (r * 1.42 * math.cos(a), r * 1.42 * math.sin(a), 0)], r * .07, 'stahl', 7, 3)
    S.fertig()


def ei(x, y, z, r, saat=0, art='ei'):
    R = random.Random(saat)
    W = lage((x, y, z), R.uniform(0, 360), R.uniform(-14, 14))
    drehteil([(0, 0), (r * .55, r * .10), (r * .92, r * .55), (r, r * 1.0), (r * .84, r * 1.65), (r * .5, r * 2.15), (0, r * 2.4)], art, wo=W, seiten=12, schicht='klein')


def kette(a, b, r=.9, haengt=6.0, art='stahl'):
    """Grobe Ankerkette zwischen zwei Punkten"""
    a, b = Vector(a), Vector(b)
    n = max(3, int((b - a).length / (r * 3.2)))
    P = [a.lerp(b, i / n) - Vector((0, 0, haengt * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
    for i, (p, q) in enumerate(zip(P, P[1:])):
        W = Matrix.Translation((p + q) / 2) @ (q - p).to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(math.radians(90 * (i % 2)), 4, 'X') @ Matrix.Diagonal((1.35, .85, 1, 1))
        k.reifen(r * 1.35, r * .42, art, wo=W, seiten=10, rund=5, schicht='klein')


def halle(M, l, b, h, saat, felder=4, tor=0, torh=0, dachlicht=True):
    """Betonhalle laengs x mit schraegen Strebepfeilern; Tor nach +x"""
    neig = b * .10
    prof = [(-b / 2, 0), (b / 2, 0), (b / 2, h * .55), (b / 2 - neig, h), (-b / 2 + neig, h), (-b / 2, h * .55)]
    from teile import prisma
    prisma(prof, -l / 2, l / 2 - 4, 'weiss', .5, wo=M)
    for i in range(felder + 1):
        x = -l / 2 + 2 + i * (l - 8) / felder
        for v in (1, -1):
            seite([(x - 2.2, 0), (x + 2.2, 0), (x + 2.2, h * .97), (x - 2.2, h * .97)], *sorted((v * (b / 2 - neig - 1), v * (b / 2 + 2.6))), 'beton', .4, wo=M)
    for i in range(felder):
        x = -l / 2 + 2 + (i + .5) * (l - 8) / felder
        w = (l - 8) / felder - 6
        for v in (1, -1):
            W = M @ wand((x, v * b / 2, 0), 90 * v)
            S = Satz(schicht='klein')
            if (i + saat) % 3 == 0:
                S.gitter(W @ hin(0, h * .30, .2), w * .8, h * .28, 9, 'stahl')
            elif (i + saat) % 3 == 1:
                quader((0, h * .30, .5), (w * .86, h * .34, .9), 'team', .2, wo=W)
            else:
                S.deckel(W @ hin(0, h * .30, .6), w * .6, h * .34, 'hell')
            S.fertig()
            leuchte((0, h * .52, .5), (w * .9, 1.1, .5), wo=W)
        if dachlicht:
            quader((x, 0, h + .8), (w + 1, b * .40, 1.8), 'graphit', .25, wo=M)
            for v in (-.10, .10):
                leuchte((x, v * b, h + 1.75), (w * .8, b * .12, .2), wo=M)
                for q in range(6):
                    quader((x + (q - 2.5) * w * .15, v * b, h + 2.1), (w * .05, b * .15, .7), 'graphit', .05, wo=M, schicht='klein')
    # Stirn mit Tor
    if tor:
        for v in (1, -1):
            quader((l / 2 - 1.5, v * (tor / 2 + (b - tor) / 4), h / 2), (7, (b - tor) / 2 + 1, h + 2), 'weiss', .6, wo=M)
            quader((l / 2 + 2.3, v * (tor / 2 + 1.6), torh / 2), (1.2, 2.6, torh), 'gelb+warn', .15, wo=M)
        quader((l / 2 - 1.5, 0, (torh + h + 2) / 2), (7, tor + 1, h + 1 - torh), 'weiss', .6, wo=M)
        quader((l / 2 - 6.2, 0, torh / 2), (1, tor + 1, torh), 'schwarz', 0, wo=M, schicht='klein')
        quader((l / 2 + 2.4, 0, torh + 1.2), (.8, tor, 1.8), 'gelb+warn', .1, wo=M, schicht='klein')


def schiene(M, l, b=14):
    """Schienen im Boden, auf denen Kaefige gerollt werden"""
    for v in (1, -1):
        quader((0, v * b / 2, 1.15), (l, 1.2, .7), 'stahl', .1, wo=M, schicht='klein')
    for i in range(int(l / 6)):
        quader((-l / 2 + 3 + i * 6, 0, .95), (2.2, b + 5, .5), 'holz', .1, wo=M, schicht='klein')


def rollkaefig(M, l=22, b=15, h=15, voll=True):
    """Transportkaefig mit einem Tier darin"""
    quader((0, 0, 2.6), (l, b, 1.6), 'hell', .25, wo=M)
    quader((0, 0, h + 3), (l, b, 1.2), 'graphit', .25, wo=M)
    for a, w, t in ((0, b, l), (180, b, l), (90, l, b), (270, l, b)):
        gitter(M @ wand((t / 2 * math.cos(math.radians(a)), t / 2 * math.sin(math.radians(a)), 3.2), a), w - 1, h - 1, 2.6, .28, 2, 'stahl', spitz=False)
    for x in (-l / 3, l / 3):
        for v in (1, -1):
            walze(M @ Vector((x, v * (b / 2 - 1), 1.9)), M @ Vector((x, v * (b / 2 + .4), 1.9)), 1.7, 'gummi', seiten=12, schicht='klein')
    if voll and an():
        zug([((-l * .40, 0, 5.4), .8, .8), ((-l * .16, 0, 7.2), 2.8, 3.0), ((l * .12, .6, 7.6), 2.5, 2.8), ((l * .26, .8, 9.6), 1.4, 1.6), ((l * .40, .2, 9.4), 1.0, 1.0)], 'haut', seiten=10, wo=M, schicht='klein')


def einschlag(stellen, saat=1):
    """Fast zerstoert: Treffer reissen grosse Loecher in Mauern und Daecher (Bruchflaechen aus hellem Beton), davor liegen Truemmer.
    stellen: (x, y, z, Radius, Richtung der Truemmer in Grad oder None)"""
    import bpy
    from mathutils import noise
    from bestie import Stoff
    s = Stoff('bruch')
    grob = s.rampe(s.rausch(.16, 6), .35, .65)
    farbe = s.misch(grob, (.300, .285, .255), (.120, .105, .090))
    farbe = s.misch(s.rampe(s.rausch(.9, 6), .55, .75, 0, .7), farbe, (.045, .038, .033))
    bruch = s.fertig(farbe, s.rausch(.7, 6), .8, schatten=9, oben=(.45, 1.15))
    R = random.Random(saat)
    feste = list(k.TEILE)
    for nr, (x, y, z, r, weg) in enumerate(stellen):
        m = Vector((x, y, z))
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
        for v in bm.verts:
            n = v.co.normalized()
            v.co = m + n * r * (1 + .30 * noise.noise(n * 1.7 + Vector((nr * 7.1, saat, 0))) + .16 * noise.noise(n * 4.3 + Vector((saat, nr * 3.3, 5))))
        me = bpy.data.meshes.new('treffer')
        bm.to_mesh(me)
        bm.free()
        me.materials.append(bruch)
        kugel_ = bpy.data.objects.new('treffer', me)
        k.sc.collection.objects.link(kugel_)
        for teil in feste:
            o, knochen_, schicht = teil
            if teil not in k.TEILE or not len(o.data.vertices) or knochen_ != 'ROOTTRANSFORM':
                continue
            P = [o.matrix_world @ v.co for v in o.data.vertices]
            lo, hi = (Vector(f_(p[i] for p in P) for i in range(3)) for f_ in (min, max))
            if any(lo[i] > m[i] + r * 1.4 or hi[i] < m[i] - r * 1.4 for i in range(3)) or hi.z < 3:
                continue
            if ((lo + hi) / 2 - m).length < r * 1.05 and max(hi - lo) < r * 2.2:             # Kleinteile im Treffer sind weg
                k.TEILE.remove(teil)
                bpy.data.objects.remove(o)
                continue
            if max(hi - lo) < r * 1.2 or min(hi - lo) < .3:
                continue
            bm = bmesh.new()
            bm.from_mesh(o.data)
            zu = all(len(e.link_faces) == 2 for e in bm.edges)
            if zu:
                if bm.calc_volume(signed=True) < 0:
                    bmesh.ops.reverse_faces(bm, faces=bm.faces)
                    bm.to_mesh(o.data)
                alt = o.data.copy()
                b_ = o.modifiers.new('treffer', 'BOOLEAN')
                b_.operation, b_.object, b_.solver, b_.material_mode = 'DIFFERENCE', kugel_, 'EXACT', 'TRANSFER'
                bpy.context.view_layer.objects.active = o
                bpy.ops.object.modifier_apply(modifier='treffer')
                Q = [o.matrix_world @ v.co for v in o.data.vertices]
                zu = len(o.data.polygons) > 3 and all(min(p[i] for p in Q) > lo[i] - .1 and max(p[i] for p in Q) < hi[i] + .1 for i in range(3))
                if not zu:
                    o.data = alt
            if not zu:                                                                 # offenes Blech: feiner teilen, Flaechen im Treffer wegnehmen und die Innenseite sichtbar machen
                nah = [e for e in bm.edges if min((o.matrix_world @ v.co - m).length for v in e.verts) < r * 2 and e.calc_length() > r * .25]
                bmesh.ops.subdivide_edges(bm, edges=nah, cuts=2, use_grid_fill=True)
                weg_ = [q for q in bm.faces if (o.matrix_world @ q.calc_center_median() - m).length < r * .98]
                bmesh.ops.delete(bm, geom=weg_, context='FACES')
                if weg_ and max(hi - lo) > r:
                    bm.normal_update()
                    innen = bmesh.ops.duplicate(bm, geom=list(bm.faces))['geom']
                    for v in innen:
                        if isinstance(v, bmesh.types.BMVert):
                            v.co -= v.normal * .25
                    bmesh.ops.reverse_faces(bm, faces=[q for q in innen if isinstance(q, bmesh.types.BMFace)])
                bm.to_mesh(o.data)
            bm.free()
            o.data.set_sharp_from_angle(angle=math.radians(38))
        bpy.data.objects.remove(kugel_)
        if weg is None:
            continue
        for i in range(16):                                                            # Schutt am Fuss
            a, q = math.radians(weg) + R.uniform(-.9, .9), r * R.uniform(.35, 1.35)
            g = r * R.uniform(.05, .20) * (1.4 - q / r * .6)
            bm = bmesh.new()
            for _ in range(12):
                bm.verts.new((R.uniform(-1, 1) * g, R.uniform(-1, 1) * g * .8, R.uniform(-.7, .7) * g))
            bmesh.ops.convex_hull(bm, input=bm.verts)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
            bm.transform(Matrix.Translation((x + q * math.cos(a), y + q * math.sin(a), .8 + g * .35)) @ Matrix.Rotation(R.uniform(0, 6), 4, 'Z'))
            o = k.teil(bm, 'beton', fase=.2) or k.TEILE[-1][0]
            if i % 3:
                o.data.materials.clear()
                o.data.materials.append(bruch)
        S = Satz(schicht='klein')
        for i in range(7):                                                             # verbogene Bewehrung im Loch
            a, h = R.uniform(0, math.tau), R.uniform(-.5, .3)
            p = m + Vector((math.cos(a) * .95, math.sin(a) * .95, h)) * r
            if p.z > 3:
                d = Vector((-math.cos(a), -math.sin(a), R.uniform(-.2, .6))) * r * .30
                S.rohr([p, p + d * .6, p + d + Vector((0, 0, R.uniform(-.15, .1) * r))], .35, 'stahl', 5)
        S.fertig()


TREFFER = {}            # Kuerzel -> Treffer der Stufe _E, gefuellt in gebaeude.py


def ausgabe(kurz, baue, bewegung, sicht):
    """-- <was> <Ordner> <Schaden 0|1|2> <Schnee 0|1> [groesse] [proben] [schaubild.png]; mit ROH=<Bild> nur eine schnelle Ansicht"""
    arg = sys.argv[sys.argv.index('--') + 2:]
    ordner, schaden, schnee = arg[0], int(arg[1]), int(arg[2])
    k.ZUSTAND['fein_eins'] = True
    if os.environ.get('ROH'):
        import bpy
        import feinheit
        k.sc = bpy.context.scene
        k.ZUSTAND['fahrzeug'] = True
        baue(schaden, schnee)
        if schaden == 2 and kurz in TREFFER:
            einschlag(TREFFER[kurz], len(kurz) + ord(kurz[-1]))
        print('DREIECKE', sum(len(p.vertices) - 2 for o, _, _ in k.TEILE for p in o.data.polygons), 'Teile', len(k.TEILE))
        feinheit.zeichne()
        k.schau(os.environ['ROH'], None, None, '', **{**sicht, **eval(os.environ.get('ROH_SICHT', '{}'))}, faerben=False, proben=12)
        return
    os.makedirs(ordner, exist_ok=True)
    k.ZUSTAND['fahrzeug'] = True
    baue(schaden, schnee)
    if schaden == 2 and kurz in TREFFER:
        einschlag(TREFFER[kurz], len(kurz) + ord(kurz[-1]))
    z = ('', 'D', 'E')[schaden] + 'S' * schnee
    n = kurz + ('_' + z if z else '')
    k.schreibe(n, ordner, n, n + 'g', int(arg[3]) if len(arg) > 3 else 2048, int(arg[4]) if len(arg) > 4 else 24, bewegung() if bewegung and schaden < 2 else None, plasmatex=kurz + 'p', mass=1 / G)
    if len(arg) > 5:
        k.schau(arg[5], n, n + 'g', ordner, **sicht)
