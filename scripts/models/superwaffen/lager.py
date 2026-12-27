"""Baukasten fuer den Look des Superwaffengenerals: Betonplatten, Schuettkoerbe, Panzerbloecke mit Fassaden, Dachtechnik, Container, Netze, Masten.

Gebaut wird zwei- bis dreimal so gross wie im Spiel (beim Schreiben verkleinert), damit Fugen, Nieten und Schmutz so fein sind wie an den Fahrzeugen.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mercer'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh  # noqa: E402
import fahrwerk as f  # noqa: E402
from feinheit import schrift  # noqa: E402,F401
from stellungen import QUER, RZ, Matrix, Satz, Vector, an, auf, drehteil, ende, hin, k, knochen, kugel, lage, leuchte, quader, seite, walze  # noqa: E402,F401
from teile import dreher, rolltor, rolltor_animation  # noqa: E402,F401


def _bolzen(self, M, r=0.24, art='stahl'):
    """Schraubenkopf mit 18 statt 70 Dreiecken: An einem Gebaeude sitzen Hunderte."""
    self.dreh(M, [(r * 1.1, 0), (r, r * 0.9), (0, r)], art, 6, False)


Satz.bolzen = _bolzen


def sandhaufen(M, b, t, h, saat, n=7, rau=0.35):
    """Unregelmaessige Sandflaeche b x t: in der Mitte h hoch, am Rand auslaufend."""
    R = random.Random(saat)
    bm = bmesh.new()
    P = [[bm.verts.new(M @ Vector(((i / n - 0.5) * b, (j / n - 0.5) * t, (h * (1 - (2 * i / n - 1) ** 2) * (1 - (2 * j / n - 1) ** 2) + R.uniform(-rau, rau)) if 0 < i < n and 0 < j < n else -0.3)))
          for j in range(n + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(n):
            bm.faces.new((P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]))
    return k.teil(bm, 'sack', fase=0, schicht='klein')


def schuettkorb(x, y, dreh, n, hoch=12.0, tief=10.0, saat=0, z=1.6, fein=True):
    """Reihe aus n Schuettkoerben (Drahtgeflecht, mit Sand gefuellt), laengs x."""
    R = random.Random(saat)
    M = lage((x, y, z), dreh)
    S = Satz(schicht='klein', wo=M)
    for i in range(n):
        if not an() and R.random() < 0.28:
            continue
        X, h = (i - (n - 1) / 2) * 10.2, hoch + R.uniform(-0.6, 0.5)
        quader((X, R.uniform(-0.3, 0.3), h / 2), (9.9, tief, h), 'sack', 0.9, wo=M)
        sandhaufen(M @ lage((X, 0, h)), 9.4, tief - 0.6, 0.9, saat * 10 + i, 7 if fein else 3)
        for v in (1, -1):                                       # Geflecht nur als Draht, ohne dunklen Grund
            for j in range(5) if fein else (1, 3):
                S.kasten(hin(X - 4.4 + j * 2.2, v * (tief / 2 + 0.08), h / 2), (0.16, 0.16, h), 'stahl')
            for j in range(5) if fein else (1, 2, 3):
                S.kasten(hin(X, v * (tief / 2 + 0.08), 1.0 + j * (h - 1.4) / 4), (9.8, 0.16, 0.16), 'stahl')
        for w in (1, -1):
            S.kasten(hin(X + w * 4.95, tief / 2 + 0.1, h / 2), (0.3, 0.3, h + 0.6), 'graphit')
    S.fertig()


def granaten(M, nx, ny, saat=0):
    """Palette mit stehenden Granaten."""
    R = random.Random(saat)
    for v in (-1, 0, 1):
        quader((0, v * (ny * 1.3), 0.5), (nx * 3.0 + 1.0, 1.0, 1.0), 'holz', 0.05, wo=M, schicht='klein')
    quader((0, 0, 1.2), (nx * 3.0 + 1.4, ny * 3.0 + 1.0, 0.5), 'holz', 0.05, wo=M, schicht='klein')
    for i in range(nx):
        for j in range(ny):
            if R.random() < 0.12:
                continue
            G = M @ lage(((i - (nx - 1) / 2) * 3.0, (j - (ny - 1) / 2) * 3.0, 1.4))
            drehteil([(1.15, 0), (1.25, 0.4), (1.25, 4.6), (0.9, 6.6), (0.35, 8.0), (0, 8.2)], 'plane', wo=G, seiten=10, schicht='klein')
            drehteil([(1.30, 4.0), (1.30, 4.5)], 'gelb', wo=G, seiten=10, zu=False, schicht='klein')


# ---------------------------------------------------------------- Boden und Wall
def boden(bx, by, feld=38, frei=None, saat=1):
    """Festgefahrener Sand mit leicht versetzten Betonplatten; oben nur 1,1 hoch, damit Fahrzeuge nicht einsinken."""
    R = random.Random(saat)
    quader((0, 0, 0.2), (bx, by, 0.4), 'sack', 0.2)
    nx, ny = max(1, round((bx - 6) / feld)), max(1, round((by - 6) / feld))
    fx, fy = (bx - 6) / nx, (by - 6) / ny
    for i in range(nx):
        for j in range(ny):
            x, y = (i - (nx - 1) / 2) * fx, (j - (ny - 1) / 2) * fy
            if (frei and frei(x, y)) or (not an() and R.random() < 0.10):
                continue
            quader((x, y, 0.55 + R.uniform(-0.12, 0.10)), (fx - 0.7, fy - 0.7, 0.9), 'beton', 0.2, wo=None)


def wall(punkte, tief=10.0, hoch=12.0, saat=0, saecke=0.7, sand=True):
    """Schuettkoerbe entlang einer Linie, Sandsaecke auf der Krone, aussen (rechts der Laufrichtung) angewehter Sand."""
    for nr, (a, b) in enumerate(zip(punkte, punkte[1:])):
        R = random.Random(saat * 17 + nr)
        a, b = Vector((*a, 0)), Vector((*b, 0))
        d = b - a
        w = math.degrees(math.atan2(d.y, d.x))
        n = max(1, round(d.length / 10.2))
        m = (a + b) / 2
        schuettkorb(m.x, m.y, w, n, hoch, tief, saat * 7 + nr, 0.5, False)
        if sand:
            sandhaufen(lage((m.x, m.y, 0.2), w) @ lage((0, -tief * 0.8, 0)), n * 10.4, 10, 3.6, saat + nr, max(5, min(12, n)), 0.7)
        for i in range(int(n * 1.6)):
            if R.random() < saecke:
                quader((0, 0, 0), (5.6, 3.0, 1.5), 'sack', 0.62, schicht='klein',
                       wo=lage((m.x, m.y, 0), w) @ lage(((i + 0.5) * d.length / int(n * 1.6) - d.length / 2, R.uniform(-1.6, 1.6), hoch + 1.7), R.uniform(-12, 12)))


def sperre(x, y, dreh, l=15.0):
    seite([(-2.8, 0), (2.8, 0), (2.2, 1.6), (0.9, 3.0), (0.7, 7.0), (-0.7, 7.0), (-0.9, 3.0), (-2.2, 1.6)], -l / 2, l / 2, 'beton', 0.15, wo=lage((x, y, 0.9), dreh))


# ---------------------------------------------------------------- Panzerbloecke
def wand(p, grad, neig=0.0):
    """Blattlage auf einer senkrechten Wand: x laeuft an ihr entlang, y nach oben, z heraus (Himmelsrichtung grad)."""
    n = Vector((math.cos(math.radians(grad)), math.sin(math.radians(grad)), 0))
    u = Vector((0, 0, 1))
    return Matrix.Translation(p) @ Matrix((u.cross(n), u, n)).transposed().to_4x4() @ Matrix.Rotation(math.radians(-neig), 4, 'X')


def block(x0, x1, y0, y1, z0, h, art='weiss', ein=5.0, fase=0.3, **q):
    """Quader mit schraegen Waenden: oben ringsum um ein eingerueckt (negativ: auskragend)."""
    bm = bmesh.new()
    U = [bm.verts.new(p) for p in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0))]
    O = [bm.verts.new(p) for p in ((x0 + ein, y0 + ein, z0 + h), (x1 - ein, y0 + ein, z0 + h), (x1 - ein, y1 - ein, z0 + h), (x0 + ein, y1 - ein, z0 + h))]
    bm.faces.new(U[::-1])
    bm.faces.new(O)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((U[i], U[j], O[j], O[i]))
    return k.teil(bm, art, fase=fase, **q)


def fassade(M, b, h, saat, arten='luft tafel rohr kasten team tuer leer', feld=26.0, sockel=True, S=None):
    """Wand b x h ab Lage M (Mitte unten) mit Pfeilern, Gittern, Tafeln, Rohren, Schaltkaesten und Tueren gliedern."""
    R = random.Random(saat)
    eigen = S is None
    S = S or Satz(schicht='klein')
    n = max(1, round(b / feld))
    w = b / n
    arten = arten.split()
    R.shuffle(arten)
    for i in range(n + 1):
        if 0 < i < n:
            quader((i * w - b / 2, h / 2, 0.5), (3.4, h - 1.0, 2.2), 'hell', 0.35, wo=M)
    for i in range(n):
        X, t = (i + 0.5) * w - b / 2, arten[i % len(arten)]
        if t == 'luft':
            S.gitter(M @ hin(X, h * 0.60, 0.2), w * 0.56, h * 0.34, 11, 'stahl')
        elif t in ('tafel', 'team'):
            q, p = w * 0.36, h * 0.26
            S.panzerplatte(M @ hin(X, h * 0.54, 0), [(-q, -p), (q, -p), (q, p * 0.7), (q * 0.8, p), (-q, p)], 0.9, 'team' if t == 'team' else 'hell', 5.0, r=0.24)
        elif t == 'rohr':
            for j in (-1, 0, 1):
                x = X + j * 3.0
                S.rohr([M @ Vector(p) for p in ((x, 1.0, 1.6), (x, h * (0.62 + 0.1 * j), 1.6), (x, h * (0.70 + 0.1 * j), -0.5))], 0.75, ('stahl', 'hell', 'stahl')[j + 1], 9, 2)
                for y in (0.22, 0.46):
                    S.kasten(M @ hin(x, h * y, 1.2), (2.3, 0.7, 2.0), 'graphit', 0.08)
        elif t == 'kasten':
            S.deckel(M @ hin(X - 3, h * 0.42, 0.9), 8.0, h * 0.42, 'hell')
            S.kasten(M @ hin(X - 3, h * 0.42, 0.5), (8.4, h * 0.44, 1.4), 'graphit', 0.12)
            S.deckel(M @ hin(X + 6, h * 0.36, 0.7), 5.0, h * 0.26, 'hell')
            S.rohr([M @ Vector(p) for p in ((X - 3, h * 0.62, 0.8), (X - 3, h * 0.86, 0.8), (X + 6, h * 0.86, 0.8), (X + 6, h * 0.48, 0.8))], 0.35, 'stahl', 6, 2)
        elif t == 'tuer':
            S.kasten(M @ hin(X, 9.2, 0.2), (11.6, 18.4, 1.2), 'graphit', 0.2)
            S.tuer(M @ hin(X, 8.8, 0.8), 8.6, 16.0, 'hell', glas=False)
            quader((X, 20.4, 2.8), (14, 0.8, 6.0), 'graphit', 0.15, wo=M, schicht='klein')
            leuchte((X, 19.6, 1.4), (7.0, 0.5, 0.4), wo=M)
            quader((X, 1.2, 4.4), (12, 0.9, 7.0), 'stahl+gitter', 0.05, wo=M, schicht='klein')
    if sockel:
        quader((0, 1.7, 0.7), (b + 0.6, 3.4, 2.0), 'graphit', 0.25, wo=M)
    S.leitung([M @ Vector((-b / 2 + 2, h * 0.93, 0.9)), M @ Vector((b / 2 - 2, h * 0.93, 0.9))], 0.45, 'stahl', 9.0)
    if eigen:
        S.fertig()


def haus(x0, x1, y0, y1, z0, h, saat, art='weiss', ein=5.0, seiten=(0, 90, 180, 270), arten='luft tafel rohr kasten team tuer leer', bruestung=True):
    """Panzerblock mit gegliederten Waenden und Bruestung."""
    block(x0, x1, y0, y1, z0, h, art, ein)
    neig = math.degrees(math.atan2(ein, h))
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    for g in (0, 90, 180, 270):
        n, b = (Vector(((x1 - x0) / 2, 0, 0)), y1 - y0) if g in (0, 180) else (Vector((0, (y1 - y0) / 2, 0)), x1 - x0)
        p = Vector((mx, my, z0)) + n * (1 if g < 180 else -1)
        if g in seiten:
            fassade(wand(p, g, neig), b - 2 * ein, h, saat * 5 + g, arten, sockel=z0 < 3)
        if bruestung:
            q = Vector((mx, my, z0 + h)) + n * (1 if g < 180 else -1) - n.normalized() * (ein + 1.4) * (1 if g < 180 else -1)
            quader((0, 1.2, 0), (b - 2 * ein, 3.4, 2.6), 'hell', 0.3, wo=wand(q, g))


# ---------------------------------------------------------------- Technik
def luefter(S, M, r, tief=1.8, blaetter=7, art='hell'):
    """Dachluefter mit wenigen Dreiecken: Ring, Fluegel, Schutzkreuz."""
    S.dreh(M, [(r * 1.08, -tief), (r * 1.12, 0), (r * 0.98, 0.3), (r * 0.92, -0.4), (r * 0.92, -tief)], art, 18, False)
    S.dreh(M @ hin(z=-tief * 0.9), [(r * 0.94, 0), (0, 0.01)], 'schwarz', 14, False)
    for i in range(blaetter):
        S.kasten(M @ hin(z=-tief * 0.5, dreh=i * 360 / blaetter) @ hin(r * 0.52, 0, 0, roll=30), (r * 0.76, r * 0.36, 0.14), 'stahl')
    S.dreh(M @ hin(z=-tief * 0.6), [(r * 0.22, 0), (r * 0.22, tief * 0.5), (0, tief * 0.6)], 'graphit', 9)
    for g in (0, 90):
        S.kasten(M @ hin(z=0.3, dreh=g), (r * 2.0, 0.3, 0.3), 'graphit')


def klima(M, g=(16, 12, 8), S=None):
    """Kuehlgeraet mit Luefter obenauf und Gittern an den Seiten."""
    eigen, S = S is None, S or Satz(schicht='klein')
    l, b, h = g
    quader((0, 0, h / 2), g, 'hell', 0.3, wo=M)
    for v in (1, -1):
        S.gitter(M @ wand((0, v * b / 2, h / 2), 90 * v), l * 0.76, h * 0.55, 10, 'stahl')
    luefter(S, M @ hin(0, 0, h + 1.6), min(l, b) * 0.40, 1.8, 9, 'hell')
    if eigen:
        S.fertig()


def dach(x0, x1, y0, y1, z, saat, dichte=0.75, feld=24.0, frei=None):
    """Dachflaeche mit Luftschaechten, Kuehlgeraeten, Luken, Kisten und Rohren belegen."""
    R, S = random.Random(saat), Satz(schicht='klein')
    nx, ny = max(1, round((x1 - x0) / feld)), max(1, round((y1 - y0) / feld))
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + (i + 0.5) * (x1 - x0) / nx, y0 + (j + 0.5) * (y1 - y0) / ny
            if R.random() > dichte or (frei and frei(x, y)):
                continue
            t, d = R.randrange(6), R.choice((0, 90))
            M = hin(x + R.uniform(-2, 2), y + R.uniform(-2, 2), z, dreh=d)
            if t in (0, 1):
                klima(M, (15, 11, 7), S)
            elif t == 2:
                S.luke(M, 4.0, 'hell')
            elif t == 3:
                for q in (-3.4, 0, 3.4):
                    S.dreh(M @ hin(q, 0, 0), [(1.1, 0), (1.1, 5.0), (1.9, 5.0), (1.9, 6.4), (0, 7.0)], 'stahl', 10)
            elif t == 4:
                quader((0, 0, 2.2), (19, 5.0, 4.4), 'hell', 0.25, wo=M, schicht='klein')
                for q in (-6, 0, 6):
                    S.kasten(M @ hin(q, 0, 2.3), (0.8, 5.6, 5.0), 'graphit', 0.1)
            else:
                S.kiste(M, (9, 6, 5), 'plane')
                S.kiste(M @ hin(9.4, 1, 0, dreh=12), (7, 5, 4), 'hell')
    S.fertig()


def container(M, art='hell', auf_=False):
    """Zwanzig-Fuss-Container: Wellblech, Eckbeschlaege, Tueren mit Verschlussstangen."""
    S = Satz(schicht='klein')
    quader((0, 0, 9.0), (44, 17, 17.4), art, 0.15, wo=M, schicht='klein')
    for v in (1, -1):
        for i in range(13):
            S.kasten(M @ hin((i - 6) * 3.2, v * 8.6, 9.0), (1.5, 0.7, 14.6), art)
        for z in (1.0, 17.0):
            S.kasten(M @ hin(0, v * 8.6, z), (44.4, 1.3, 1.6), art, 0.1)
        for w in (1, -1):
            S.kasten(M @ hin(w * 21.8, v * 8.4, 9.0), (1.6, 1.6, 18.2), 'graphit', 0.1)
            S.rohr([M @ Vector((22.8, v * 4.2 + w * 1.8, 1.4)), M @ Vector((22.8, v * 4.2 + w * 1.8, 16.6))], 0.35, 'stahl', 6)
        S.kasten(M @ hin(22.2, v * 4.1, 9.0), (0.5, 7.6, 15.0), art, 0.1)
    S.fertig()


def faesser(M, n, saat=0):
    R = random.Random(saat)
    for i in range(n):
        G = M @ lage(((i % 3) * 6.2 + R.uniform(-0.4, 0.4), (i // 3) * 6.0 + R.uniform(-0.4, 0.4), 0))
        drehteil([(2.7, 0), (2.7, 2.6), (2.85, 2.8), (2.7, 3.0), (2.7, 5.4), (2.85, 5.6), (2.7, 5.8), (2.7, 8.2), (2.4, 8.2), (2.4, 7.9), (0, 7.9)], R.choice(('plane', 'hell', 'gelb', 'graphit')), wo=G, seiten=12, schicht='klein')


def gittermast(x, y, h, b=7.0, spitze=0.4, feld=11.0):
    """Stahlgittermast; fast zerstoert bricht er auf halber Hoehe ab."""
    h = h if an() else h * 0.42
    S = Satz(schicht='klein')
    n = max(2, round(h / feld))
    r = lambda z: b / 2 * (1 - (1 - spitze) * z / h)
    E = lambda i, z: Vector((x + r(z) * (1, 1, -1, -1)[i % 4], y + r(z) * (1, -1, -1, 1)[i % 4], z))
    for i in range(4):
        S.rohr([E(i, 0.6), E(i, h)], 0.5, 'stahl', 6)
        for j in range(n):
            a, c = h * j / n, h * (j + 1) / n
            S.rohr([E(i, a), E(i + 1, c)], 0.25, 'stahl', 4)
            S.rohr([E(i + 1, a), E(i, c)], 0.25, 'stahl', 4)
            S.rohr([E(i, c), E(i + 1, c)], 0.25, 'stahl', 4)
    S.fertig()
    quader((x, y, 1.2), (b + 5, b + 5, 2.0), 'beton', 0.25)
    return h


def flutlicht(x, y, dreh, h=42):
    h = h if an() else h * 0.5
    M = lage((x, y, 0.8), dreh)
    walze(M @ Vector((0, 0, 0)), M @ Vector((0, 0, h)), 0.9, 'stahl', 0.6, 9, schicht='klein')
    quader((0, 0, 1.0), (5, 5, 2.0), 'beton', 0.2, wo=M, schicht='klein')
    if an():
        quader((0.6, 0, h), (1.2, 12, 1.4), 'graphit', 0.1, wo=M, schicht='klein')
        for q in (-4.4, 0, 4.4):
            G = M @ lage((1.8, q, h)) @ Matrix.Rotation(math.radians(35), 4, 'Y')
            quader((0, 0, 0), (2.2, 3.4, 3.4), 'graphit', 0.2, wo=G, schicht='klein')
            quader((1.2, 0, 0), (0.2, 2.8, 2.8), 'glas', 0, wo=G, schicht='klein')


def tarnnetz(ecken, hoch, saat=0, n=14, art='plane', pfosten=True):
    """Durchhaengendes Tarnnetz ueber vier Ecken [(x, y)], ausgefranster Rand, mit Stangen."""
    R = random.Random(saat)
    A, B, C, D = (Vector((*p, hoch + R.uniform(-2, 2))) for p in ecken)
    bm = bmesh.new()
    V = {}
    for i in range(n + 1):
        for j in range(n + 1):
            u, v = i / n, j / n
            p = A.lerp(B, u).lerp(D.lerp(C, u), v)
            p.z += -7.0 * (4 * u * (1 - u)) * (4 * v * (1 - v)) * 0.55 - 2.0 * (4 * u * (1 - u) + 4 * v * (1 - v)) + R.uniform(-0.5, 0.5) + 6.0 * max(0, 1 - math.hypot(u - 0.5, v - 0.5) * 4)
            V[i, j] = bm.verts.new(p + Vector((R.uniform(-0.6, 0.6), R.uniform(-0.6, 0.6), 0)))
    for i in range(n):
        for j in range(n):
            rand = i in (0, n - 1) or j in (0, n - 1)
            if R.random() < (0.30 if rand else 0.07) + (0.25 if not an() else 0):
                continue
            F = [V[i, j], V[i + 1, j], V[i + 1, j + 1], V[i, j + 1]]
            for d in (0.25, 0):                                   # Ober- und Unterseite
                P = [bm.verts.new(q.co + Vector((0, 0, d))) for q in F]
                bm.faces.new(P if d else P[::-1])
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    k.teil(bm, art, fase=0, schicht='klein')
    if pfosten:
        for p in (A, B, C, D):
            walze((p.x, p.y, 0.8), (p.x, p.y, p.z + 1.4), 0.5, 'stahl', seiten=7, schicht='klein')
        walze((*((A + B + C + D) / 4).xy, 0.8), (*((A + B + C + D) / 4).xy, hoch - 3.0), 0.6, 'stahl', seiten=7, schicht='klein')


def drehluefter(name, ort, r):
    """Grosser Dachluefter, dessen Fluegel sich im Spiel drehen (Knochen name)."""
    M = lage(ort)
    drehteil([(r * 1.14, 0), (r * 1.06, 3.0), (r * 1.12, 6.0), (r, 6.0), (r * 0.95, 3.0), (r, 0.4), (0, 0.4)], 'hell', wo=M, seiten=20, schicht='klein')
    q = dict(knochen=name) if an() else {}
    if an():
        knochen(name, tuple(Vector(ort) + Vector((0, 0, 3))))
    drehteil([(r * 0.2, 2), (r * 0.2, 4.4), (0, 5)], 'graphit', wo=M, seiten=10, schicht='klein', **q)
    for i in range(6):
        quader((r * 0.54, 0, 0), (r * 0.74, r * 0.30, 0.3), 'stahl', 0, wo=M @ lage((0, 0, 3.4), i * 60) @ Matrix.Rotation(math.radians(24), 4, 'X'), schicht='klein', **q)


def bogen(M, l, r, f_, dick, art, seiten=14, **q):
    """Gewoelbte Schale laengs x der Lage M, Mitte auf Hoehe der Lage."""
    W = M @ Matrix.Diagonal((1, 1, f_, 1)) @ Matrix.Rotation(math.radians(90), 4, 'Y')
    drehteil([(r - dick, -l / 2), (r, -l / 2), (r, l / 2), (r - dick, l / 2), (r - dick, -l / 2)], art, wo=W, seiten=seiten, a0=90, a1=270, **q)


def zelt(M, l, b, h, saat=0, art='plane'):
    """Mannschaftszelt: gewoelbte Plane ueber Spanten, Tuer nach +x, Kuehlgeraet dahinter."""
    S, n = Satz(schicht='klein'), max(3, round(l / 13))
    quader((0, 0, 0.8), (l + 3, b + 3, 1.0), 'holz', 0.1, wo=M, schicht='klein')
    for i in range(n):
        if not an() and (i + saat) % n == 1:
            continue
        bogen(M @ lage(((i + 0.5) * l / n - l / 2, 0, 1.2)), l / n - 0.8, b / 2, h / (b / 2), 0.8, art, 12, fase=0, schicht='klein')
    for i in range(n + 1):
        bogen(M @ lage((i * l / n - l / 2, 0, 1.2)), 1.2, b / 2 + 0.35, h / (b / 2), 1.0, 'hell', 12, schicht='klein')
    W = M @ lage((l / 2 - 1.0, 0, 1.2)) @ Matrix.Diagonal((1, 1, h / (b / 2), 1)) @ Matrix.Rotation(math.radians(90), 4, 'Y')
    for d in (0, -(l - 2)):
        drehteil([(0, d - 0.3), (b / 2 - 0.8, d - 0.3), (b / 2 - 0.8, d + 0.3), (0, d + 0.3), (0, d - 0.3)], art, wo=W, seiten=12, a0=90, a1=270, schicht='klein')
    S.tuer(M @ wand((l / 2 - 0.6, 0, 7.6), 0), 6.4, 12.4, 'hell', glas=False)
    for v in (1, -1):
        for i in range(n):
            a = M @ Vector(((i + 0.5) * l / n - l / 2, v * b * 0.40, h * 0.62))
            S.rohr([a, M @ Vector(((i + 0.5) * l / n - l / 2, v * (b / 2 + 4.6), 0.8))], 0.12, 'sack', 4)
    klima(M @ lage((-l / 2 - 8, 0, 0.8)), (10, 9, 7), S)
    S.fertig()


def aggregat(M):
    """Stromerzeuger auf Kufen."""
    S = Satz(schicht='klein')
    quader((0, 0, 6.4), (24, 11, 10), 'hell', 0.3, wo=M)
    quader((0, 0, 0.8), (26, 12, 1.4), 'graphit', 0.12, wo=M)
    for v in (1, -1):
        S.gitter(M @ wand((-5, v * 5.5, 6.6), 90 * v), 9.0, 6.4, 9, 'stahl')
        S.deckel(M @ wand((6, v * 5.5, 6.4), 90 * v), 8.0, 7.0, 'hell')
    S.rohr([M @ Vector(p) for p in ((-7, 2, 11.2), (-7, 2, 17.0), (-9.4, 2, 18.4))], 0.8, 'stahl', 10, 3)
    S.fertig()


def rohrleitung(punkte, r, art='hell', stuetzen=True):
    """Dickes Rohr mit Flanschen und Stuetzen."""
    S = Satz(schicht='klein')
    P = [Vector(p) for p in punkte]
    k.schlauch(P, r, art, seiten=14, unterteilt=4)
    for a, b in zip(P, P[1:]):
        t = (b - a).normalized()
        n = max(1, int((b - a).length / 20))
        for i in range(n):
            m = a.lerp(b, (i + 0.5) / n)
            walze(m - t * 0.7, m + t * 0.7, r * 1.28, 'graphit', seiten=14, schicht='klein')
            if stuetzen and abs(t.z) < 0.4 and m.z - r > 2.5:
                S.kasten(lage((m.x, m.y, (m.z - r) / 2 + 0.5)), (1.6, r * 1.6, m.z - r), 'graphit', 0.1)
    S.fertig()


def abspann(gebiet, hoch, punkte):
    """Raucharme und Truemmer: punkte = {Knochen: Ort}."""
    if k.ZUSTAND['schaden'] == 2:
        k.truemmer(gebiet, 46, 1.0, gross=5.5)
        k.truemmer(gebiet, 40, 1.0, seed=8, gross=3.0)
    for n, p in punkte.items():
        knochen(n, p)
