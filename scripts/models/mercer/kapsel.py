"""Landekapsel fuer den Exosuit-Abwurf von General Mercer: vier Panzerblaetter um einen Titan, nach dem Aufschlag klappen sie auf.

  blender -b --factory-startup -P kapsel.py -- <Ordner> 0 0 [groesse] [proben] [schaubild.png]     JGMKAP

Grundhaltung = geschlossen (im Fall). Bewegung ohne Endung: Aufschlag, Riegel springen, Blaetter klappen nacheinander auf.
Knochen: BLATT01-04 Scharniere, SCHUB01-04 Bremstriebwerke, BODEN Hitzeschild, PARA_COG/PARA_ATTCH wie beim Fallschirm.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import fahrwerk as f  # noqa: E402
from baukasten import Matrix, Vector, bmesh, drehteil, knochen  # noqa: E402
from detail import Satz, auf, hin  # noqa: E402
from feinheit import schrift  # noqa: E402
from teile import an, leuchte  # noqa: E402

MASS = 0.40
FUSS = 6.0                                                                  # Hoehe der Scharniere
FORM = [(FUSS, 19.6), (13.0, 21.6), (44.0, 18.4), (55.0, 12.6), (61.0, 5.4), (63.0, 1.6)]      # Hoehe, Abstand der Hauptflaeche von der Achse
DICK = 1.8
BILDER = 46
OFFEN = 85                                                                  # Winkel der liegenden Blaetter


def weite(z):
    for (a, r), (b, s) in zip(FORM, FORM[1:]):
        if z <= b:
            return r + (s - r) * (z - a) / (b - a)
    return FORM[-1][1]


def blatt(nr):
    W = Matrix.Rotation(math.radians(45 + 90 * (nr - 1)), 4, 'Z')
    name = f'BLATT{nr:02d}'
    knochen(name, W @ Vector((FORM[0][1], 0, FUSS)))
    q = dict(knochen=name)
    # Schale: Hauptflaeche und je eine halbe Schraege
    bm = bmesh.new()
    ringe = []
    for z, r in FORM:
        aussen = [(0.745, -0.745), (1, -0.49), (1, 0.49), (0.745, 0.745)]
        i = max(r - DICK, 0.5)
        ringe.append([bm.verts.new(W @ Vector((r * x, r * y, z))) for x, y in aussen] + [bm.verts.new(W @ Vector((i * x, i * y, z - (0.8 if z > 62 else 0)))) for x, y in aussen[::-1]])
    for a, b in zip(ringe, ringe[1:]):
        for i in range(8):
            bm.faces.new((a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i]))
    bm.faces.new(ringe[0])
    bm.faces.new(ringe[-1])
    k.teil(bm, 'graphit', fase=0.25, **q)
    S = Satz(name)

    def lage(z, y=0.0, innen=False, schraeg=0):
        """Lage auf der Hauptflaeche (schraeg = +-1: auf der halben Schraege); x zeigt nach oben, z heraus."""
        d = 0.5
        r0, r1 = weite(z - d), weite(z + d)
        g = (r1 - r0) / (2 * d)
        r = weite(z) - (DICK if innen else 0)
        if schraeg:
            n = Vector((1, schraeg, -g * 1.49)).normalized()
            o = Vector((r * 0.872, schraeg * r * 0.618, z)) + Vector((-schraeg, 1, 0)).normalized() * y
        else:
            n = Vector((1, 0, -g)).normalized()
            o = Vector((r, y, z))
        if innen:
            n = -n
        R = W.to_3x3()
        return auf(tuple(W @ o), tuple(R @ n), tuple(R @ Vector((g, 0, 1))))

    # Aussen: Platten mit Fugen, Mitte in Hausfarbe
    for z0, z1, art in ((7.0, 12.4, 'graphit'), (13.8, 25.6, 'weiss'), (26.6, 43.2, 'weiss'), (44.8, 54.2, 'hell'), (55.6, 60.2, 'graphit')):
        m, h = (z0 + z1) / 2, (z1 - z0) / 2
        a, b = weite(z0) * 0.49 - 0.5, weite(z1) * 0.49 - 0.5
        L = lage(m)
        h *= math.hypot(1, weite(m + 0.5) - weite(m - 0.5))
        if (z0, nr) in ((26.6, 1), (26.6, 3)):                              # Wappenfeld
            S.panzerplatte(L, [(-h, -a), (h, -b), (h, b), (-h, a)], 0.7, 'team', 2.2, r=0.17)
        else:
            S.panzerplatte(L, [(-h, -a), (h, -b), (h, b), (-h, a)], 0.7, art, 2.2, r=0.17)
        for v in (1, -1):
            c, e = max(weite(z0) * 0.16 - 0.35, 0.3), max(weite(z1) * 0.16 - 0.35, 0.3)
            if z1 < 56:
                S.panzerplatte(lage(m, 0, False, v), [(-h, -c), (h, -e), (h, e), (-h, c)], 0.5, 'graphit' if art == 'weiss' else 'hell', 2.6, r=0.14)
    # Klammern an der Naht, darunter Licht
    for v in (1, -1):
        for z in (17.0, 28.0, 39.0):
            L = lage(z, v * 2.5, False, v)
            S.kasten(L @ hin(z=0.7), (4.6, 1.9, 1.5), 'hell', 0.3)
            S.dreh(L @ hin(1.2, 0, 1.4), [(0.62, 0), (0.62, 0.4), (0.4, 0.6), (0, 0.6)], 'gelb', 12)
            S.bolzen(L @ hin(-1.4, 0, 1.4), 0.2)
        L = lage(33.5, v * 2.9, False, v)
        leuchte((0, 0, 0.62), (5.0, 0.5, 0.25), wo=L, **q)
    # Bremstriebwerk: Gondel, Duese schraeg nach unten aussen, Leitungen
    G = lage(35.5)
    S.kasten(G @ hin(1.0, 0, 2.4), (13.0, 8.4, 3.6), 'graphit', 0.9, (0.86, 0.82))
    S.panzerplatte(G @ hin(2.6, 0, 4.2), [(-4.2, -2.9), (4.4, -2.5), (4.4, 2.5), (-4.2, 2.9)], 0.45, 'weiss', 1.9, r=0.15)
    S.gitter(G @ hin(5.6, 0, 4.25), 2.0, 4.2, 5, 'hell')
    D = G @ hin(-6.4, 0, 3.1, kipp=-68)
    S.duese(D, 2.7, 5.2)
    if an():
        drehteil([(1.9, 1.2), (1.2, 0.7), (0, 0.5)], 'licht', wo=D, seiten=18, schicht='licht', **q)
    knochen(f'SCHUB{nr:02d}', D @ Vector((0, 0, 4.4)), name)
    for v in (1, -1):
        S.rohr([G @ Vector(p) for p in ((5.0, v * 4.0, 2.4), (7.6, v * 5.4, 1.6), (9.4, v * 5.6, 0.6))], 0.5, 'kupfer', 8, 6)
        S.rohr([G @ Vector(p) for p in ((-4.0, v * 4.1, 2.2), (-8.0, v * 5.6, 1.3), (-15.0, v * 5.8, 1.2))], 0.42, 'stahl', 8, 6)
        S.kasten(G @ hin(-15.4, v * 5.8, 1.1), (2.6, 1.6, 1.2), 'graphit', 0.25)
    # Bremsklappe am oberen Rand, abgespreizt
    B = lage(49.0)
    K = B @ hin(1.6, 0, 1.0, kipp=-58)
    S.kasten(K @ hin(5.0, 0, 0), (9.4, 9.0, 0.7), 'graphit', 0.2)
    S.maschen(K @ hin(5.0, 0, 0.36), 7.6, 7.4, 1.1, 'hell', 0.12)
    for v in (1, -1):
        S.scharnier(B @ hin(1.2, v * 3.0, 0.8, dreh=90), 2.2)
        S.rohr([B @ Vector((-3.6, v * 2.4, 0.8)), K @ Vector((6.0, v * 2.4, -0.4))], 0.36, 'stahl', 8)
    # Fuss: Scharnier und Zylinder
    F = lage(9.6)
    for v in (1, -1):
        S.kasten(F @ hin(-1.6, v * 6.4, 1.2), (4.4, 2.0, 2.4), 'hell', 0.4)
        S.dreh(F @ hin(-3.4, v * 6.4 - 1.4, 1.5, roll=-90), [(1.0, 0), (1.0, 2.8), (0.5, 3.0), (0, 3.0)], 'stahl', 14)
    for y in (-5.6, -2.8, 0, 2.8, 5.6):                                     # Warnstreifen
        S.kasten(F @ hin(1.5, y, 0.75), (2.0, 1.4, 0.12), 'gelb', 0.03)
    # Innen: Spanten, Polster, Lichtleisten, Gurte - das sieht man bei offenen Blaettern
    for z in (10.0, 19.0, 28.0, 37.0, 45.5, 52.0):
        b = weite(z) * 0.98 - 1.4
        L = lage(z, 0, True)
        S.kasten(L @ hin(z=0.5), (1.3, b, 1.0), 'hell', 0.25)
        for v in (1, -1):
            S.bolzen(L @ hin(0, v * (b / 2 - 0.8), 1.0), 0.2)
            S.bolzen(L @ hin(0, v * (b / 2 - 2.2), 1.0), 0.2)
    for z0, z1 in ((11.2, 17.9), (20.2, 26.9), (29.2, 35.9), (38.2, 44.4)):
        m, h = (z0 + z1) / 2, (z1 - z0) / 2
        L = lage(m, 0, True)
        S.kasten(L @ hin(z=0.7), (h * 2, 8.6, 1.4), 'gummi', 0.6)
        for x in (-h * 0.5, 0, h * 0.5):
            S.kasten(L @ hin(x, 0, 1.4), (0.35, 7.4, 0.2), 'graphit', 0.05)
        for v in (1, -1):
            leuchte((0, v * 5.6, 0.45), (h * 1.7, 0.6, 0.35), wo=L, **q)
            S.rohr([L @ Vector(p) for p in ((-h, v * 7.0, 0.4), (0, v * 7.2, 0.9), (h, v * 7.0, 0.4))], 0.34, 'kupfer' if v > 0 else 'stahl', 7, 4)
    for v in (1, -1):                                                       # Haltegurt mit Schloss
        L = lage(33.0, 0, True)
        S.rohr([L @ Vector(p) for p in ((8.0, v * 3.0, 1.6), (0, v * 3.4, 2.0), (-7.0, v * 1.4, 2.0))], 0.45, 'gelb', 6, 6)
    S.kasten(lage(25.4, 0, True) @ hin(z=2.0), (2.2, 3.4, 0.9), 'stahl', 0.25)
    L = lage(49.0, 0, True)
    S.kasten(L @ hin(z=0.8), (3.8, 5.6, 1.6), 'graphit', 0.4)
    for i in range(3):
        leuchte((0, (i - 1) * 1.6, 1.7), (1.8, 0.7, 0.2), wo=L, **q)
    # Dichtung an den Kanten
    for v in (1, -1):
        S.rohr([W @ Vector((weite(z) * 0.745 - 0.9, v * (weite(z) * 0.745 - 0.9), z)) for z in (8, 13, 28, 44, 54)], 0.6, 'gummi', 7)
    if nr in (2, 4):
        schrift('T-7', lage(20.0, 0) @ hin(z=0.72) @ hin(dreh=-90), 5.4, knochen=name)
    else:
        schrift('MERCER', lage(20.0, 0) @ hin(z=0.72) @ hin(dreh=-90), 3.0, knochen=name)
    S.fertig()


def sockel():
    S = Satz()
    # Hitzeschild: gewoelbte Schale mit Kacheln, verkohlt
    drehteil([(0, 0.0), (7.0, 0.3), (14.0, 1.6), (19.0, 3.8), (20.6, 5.2), (20.2, 6.4), (17.6, 6.8), (0, 6.8)], 'graphit', seiten=48, fase=0.2)
    for ring, (r, n, z, kipp) in enumerate(((17.0, 24, 2.7, 150), (11.0, 16, 0.9, 165))):
        for i in range(n):
            S.kasten(hin(dreh=(i + 0.5 * ring) * 360 / n) @ hin(r, 0, z, kipp=kipp), (4.6, math.tau * r / n - 0.5, 0.6), 'schwarz' if (i * 7 + ring) % 3 else 'graphit', 0.14)
    if an():
        k.reifen(20.35, 0.42, 'licht', wo=hin(z=5.9), seiten=48, rund=8, schicht='licht')
    # Boden im Innern: Riffelblech, Klammern fuer die Fuesse, Lichtring
    S.dreh(hin(z=6.8), [(17.2, 0), (17.2, 0.5), (16.4, 0.8), (0, 0.8)], 'hell', 40)
    for i in range(-6, 7):
        b = 2 * math.sqrt(max(0, 15.4 ** 2 - (i * 2.3) ** 2))
        S.kasten(hin(i * 2.3, 0, 7.75), (0.5, b, 0.35), 'graphit', 0.08)
    for i in range(16):
        S.kasten(hin(dreh=i * 22.5) @ hin(16.6, 0, 7.8), (1.3, 2.4, 0.5), 'gelb' if i % 2 else 'schwarz', 0.08)
    if an():
        k.reifen(14.6, 0.35, 'licht', wo=hin(z=7.8), seiten=40, rund=6, schicht='licht')
    for v in (1, -1):
        S.kasten(hin(0, v * 5.4, 8.2), (9.0, 4.4, 0.9), 'graphit', 0.3)
        for u in (1, -1):
            S.kasten(hin(u * 4.6, v * 5.4, 9.2, kipp=u * 14), (1.2, 4.0, 2.4), 'hell', 0.3)
    # Vier Landefuesse mit Sporn zwischen den Blaettern
    for i in range(4):
        M = hin(dreh=90 * i)
        S.kasten(M @ hin(21.4, 0, 6.6), (5.0, 5.4, 4.2), 'hell', 0.8, (0.8, 0.8))
        S.rohr([M @ Vector(p) for p in ((22.0, 0, 7.4), (26.0, 0, 5.6), (27.6, 0, 1.6))], 1.15, 'graphit', 10, 4)
        S.rohr([M @ Vector((21.6, 0, 4.8)), M @ Vector((26.8, 0, 2.6))], 0.6, 'stahl', 9)
        S.kasten(M @ hin(27.8, 0, 0.9), (5.6, 5.2, 1.4), 'graphit', 0.45, (0.8, 0.8))
        for v in (1, -1):
            S.dreh(M @ hin(28.4, v * 1.7, 0.6, roll=180), [(0.7, 0), (0.5, 1.2), (0, 2.6)], 'stahl', 9)
        S.lampe(M @ hin(24.6, 0, 8.0), 0.9, korb=False)
    S.fertig()


def baue(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden)
    sockel()
    for nr in range(1, 5):
        blatt(nr)
    knochen('BODEN', (0, 0, -1))
    knochen('PARA_COG', (0, 0, 70))
    knochen('PARA_ATTCH', (0, 0, 22.0))            # so hoch taucht der Titan bei der Landung auf: ganz in der noch geschlossenen Kapsel


def klappe(t):
    """Winkelverlauf eines Blatts: 0..1, faellt beschleunigt und federt zweimal nach."""
    if t <= 0:
        return 0.0
    if t < 0.55:
        return (t / 0.55) ** 2.1
    u = min(1.0, (t - 0.55) / 0.45)
    return 1.0 - 0.085 * abs(math.sin(math.pi * 2 * u)) * (1 - u) ** 1.4


def bewegung():
    kan = []
    for nr in range(1, 5):
        a = math.radians(45 + 90 * (nr - 1))
        w = [math.radians(OFFEN) * klappe((b - 7 - 1.6 * ((nr * 3) % 4)) / 30) for b in range(BILDER)]
        kan.append((f'BLATT{nr:02d}', k.w.ANIM_CHANNEL_Q, [(-math.sin(a) * math.sin(x / 2), math.cos(a) * math.sin(x / 2), 0.0, math.cos(x / 2)) for x in w]))
    return BILDER, kan


if __name__ == '__main__':
    f.haupt('JGMKAP', baue, bewegung, dict(abstand=190, hoehe=30), mass=MASS)
