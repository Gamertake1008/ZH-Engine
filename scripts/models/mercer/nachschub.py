"""Nachschublager von General Mercer: Lagerhalle mit drei Ladetoren, Landeplatz, Portalkran ueber dem Containerhof, Foerderband.

  blender -b --factory-startup -P nachschub.py -- <Ordner> <Zustand 0|1|2> <Schnee 0|1> [groesse] [proben] [schaubild.png]

Modelle JGMNAS, JGMNASD, JGMNASE, mit Schnee ein S dahinter. Grundflaeche 92 x 96; sichtbar sind im Spiel vor allem die Seiten +x und -y.
Die Hubschrauber landen und starten bei (20.2, -16): Der Platz bleibt frei und flach (hoechstens 0,6). Die Knochen DOCK... stehen genau
wie im Original.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import teile  # noqa: E402
from baukasten import Matrix, Vector, bolzen, drehteil, knochen, kugel, lage, quader, reifen, schlauch, walze, zug  # noqa: E402
from teile import an, lampe, leuchte  # noqa: E402

PX, PY, PR = 20.2, -16.0, 22.0                # Landeplatz
HX, HY, HB, HL, HW, HD = 43.0, 28.5, 15.0, 86.0, 15.5, 22.5       # Halle: Tor, Mitte, halbe Breite, Laenge, Wand, First
KX0, KX1, KH = -41.0, -13.0, 17.0             # Kranbahnen und Hoehe
BX, BY0, BY1 = -6.4, -30.0, 13.0              # Foerderband
DOCK = dict(DOCKACTION=(20.2, -15.96), DOCKSTART=(20.2, -15.96), DOCKEND=(20.2, -15.96), DOCKWAITING01=(67.61, -16.58), DOCKWAITING02=(67.61, 10.85),
            DOCKWAITING03=(67.61, 44.93), DOCKWAITING04=(46.04, 72.27), DOCKWAITING05=(5.27, 72.27), DOCKWAITING06=(-41.12, 72.27),
            DOCKWAITING07=(-79.49, 35.27), DOCKWAITING08=(-79.49, -7.79), DOCKWAITING09=(-79.49, -53.23))


def basis():
    quader((0, 0, 0.12), (92, 96, 0.24), 'beton', 0)
    k.platten(-45, 45, -47, 47, 0.24, 8, 8, 'beton+asphalt', 0.24, 0.45, frei=lambda x, y: math.hypot(x - PX, y - PY) < 17 or y > 14, schicht='klein')
    k.platten(-44, -10, -44, 10, 0.26, 4, 6, 'graphit+asphalt', 0.24, 0.4, schicht='klein')
    teile.landeplatz(PX, PY, PR, 'LANDE')
    teile.mauer(45.2, 47.2, frei=lambda x, y: x > 40 and y < 9 or y > 40 and x > 38)
    for x, y in ((45, 10.6), (45, -46), (-45, -46), (-45, 46), (45, 46), (-10, -46)):
        lampe(x, y, 0.3, 6.4)


def halle():
    W = lage((HX, HY, 0))
    teile.halle(W, HB, HL, HW, HD, 19.0, 13.0, n=6, loch=3, tor=True)
    y = HY - HB
    for i, x in enumerate((8.0, 21.0, 34.0)):                 # Ladetore zum Landeplatz
        quader((x, y - 0.9, 6.1), (10.8, 2.6, 12.0), 'graphit', 0.35)
        teile.rolltor(0, 0, 7.6, 9.2, 5, wo=lage((x, y - 2.0, 0.2), -90), fest=True)
        quader((x, y - 2.4, 11.4), (11.4, 4.4, 1.0), 'hell' if i % 2 else 'weiss', 0.2)
        quader((x, y - 4.7, 11.4), (11.0, 0.3, 0.7), 'gelb+warn', 0, schicht='klein')
        for v in (1, -1):
            leuchte((x + v * 4.7, y - 2.35, 5.6), (0.6, 0.3, 7.4))
            quader((x + v * 4.7, y - 2.7, 1.2), (1.3, 1.0, 2.0), 'gelb+warn', 0.1, schicht='klein')
    for i in range(4):                                        # Dachaufbauten
        teile.luefter(lage((HX - 14 - i * 19.0, HY + (4.4 if i % 2 else -4.4), HD + 0.1)), f'FAN{i + 1:02d}', 3.7)
    M = lage((HX - 78, HY + 3, HD))                           # Funkmasten und kleine Schuessel
    for x, y2, h in ((0, 0, 15), (3.4, -2.4, 10)):
        if not an():
            h *= 0.4
        walze(M @ Vector((x, y2, 0)), M @ Vector((x, y2, h)), 0.3, 'stahl', 0.1, 6, schicht='klein')
        if an():
            kugel((x, y2, h), 0.42, 'licht', 8, 6, wo=M, schicht='licht')
    D = lage((HX - 69, HY - 4, HD + 3.2), -50) @ Matrix.Rotation(math.radians(48 if an() else 105), 4, 'Y')
    drehteil([(2.0, 0), (1.4, 2.8), (0, 2.8)], 'graphit', wo=lage((HX - 69, HY - 4, HD)), seiten=10)
    P = [(r, 0.5 + r * r / 13.0) for r in (0.3, 1.8, 3.2, 4.6)]
    drehteil(P + [(r, z - 0.4) for r, z in reversed(P)] + [P[0]], 'weiss', wo=D, seiten=24)
    reifen(4.6, 0.2, 'team', wo=D @ Matrix.Translation((0, 0, P[-1][1] - 0.1)), seiten=24, rund=5)
    walze(D @ Vector((0, 0, 0.4)), D @ Vector((0, 0, 4.4)), 0.2, 'stahl', seiten=6, schicht='klein')


def container(x, y, z, art, dreh=0, l=10.0, wo=None, **q):
    """Frachtcontainer mit Rippen, Eckbeschlaegen und Leuchtstreifen, 4,6 hoch."""
    W = (wo or Matrix()) @ lage((x, y, z), dreh)
    quader((0, 0, 2.3), (l, 4.6, 4.5), art, 0.2, wo=W, **q)
    n = int(l / 1.7)
    for i in range(n):
        for v in (1, -1):
            quader((-l / 2 + (i + 0.5) * l / n, v * 2.36, 2.4), (0.55, 0.3, 3.4), art if i % 3 else 'graphit', 0, wo=W, schicht='klein', **q)
    for vx in (1, -1):
        for vy in (1, -1):
            quader((vx * (l / 2 - 0.25), vy * 2.1, 2.3), (0.8, 0.8, 4.75), 'stahl', 0.05, wo=W, schicht='klein', **q)
        if an():
            quader((vx * (l / 2 + 0.08), 0, 3.3), (0.12, 2.6, 0.5), 'licht', 0, wo=W, schicht='licht', **q)
    quader((0, 0, 4.62), (l * 0.6, 2.8, 0.2), 'hell', 0, wo=W, schicht='klein', **q)


def hof():
    """Containerhof: zwei Reihen, vorn flach, hinten gestapelt; der Kran faehrt darueber."""
    for x, y, h, art in ((-34.5, -39, 1, 'team'), (-34.5, -31, 2, 'weiss'), (-34.5, -8, 2, 'hell'), (-34.5, 0, 1, 'weiss'), (-34.5, 7, 2, 'team'),
                         (-20.5, -39, 1, 'hell'), (-20.5, -15, 1, 'weiss'), (-20.5, -7, 1, 'team'), (-20.5, 6, 2, 'weiss')):
        for i in range(h):
            W = None
            if not an() and i == 1:
                W = lage((x, y, 4.6)) @ Matrix.Rotation(math.radians(24), 4, 'X') @ lage((-x, -y, -4.6))
            container(x, y, 0.4 + i * 4.75, art if i == 0 else ('hell' if art != 'hell' else 'graphit'), (3, -2, 0)[i + (y > 0)], wo=W)
    for x in (KX0, KX1):                                      # Kranbahn
        quader((x, -17.5, 0.7), (2.2, 57, 0.9), 'stahl', 0.1)
        quader((x, -17.5, 1.3), (0.8, 57, 0.5), 'graphit', 0.05, schicht='klein')
        for y in (-46, 11):
            quader((x, y, 1.5), (2.8, 1.2, 2.2), 'gelb+warn', 0.15)


def kran():
    """Portalkran: faehrt in y, die Katze in x, der Container haengt an ihr."""
    kn, kz = ('KRAN', 'KATZE') if an() else ('ROOTTRANSFORM',) * 2
    y = -23.0
    if an():
        knochen(kn, (0, y, 0))
        knochen(kz, (-27.0, y, KH), kn)
    W = lage((0, y, 0), 0 if an() else 5)
    for x in (KX0, KX1):
        quader((x, 0, 2.4), (2.6, 12.0, 1.9), 'graphit', 0.3, wo=W, knochen=kn)
        for v in (1, -1):
            quader((x, v * 4.6, 1.5), (3.0, 2.6, 1.6), 'gelb+warn', 0.1, wo=W, knochen=kn)
            zug([((x, v * 4.6, 3.0), 0.9, 0.9), ((x, v * 2.4, KH - 0.6), 0.75, 0.75)], 'weiss', seiten=8, eck=0.5, wo=W, knochen=kn)
        quader((x, 0, 9.0), (0.9, 6.6, 0.9), 'stahl', 0.05, wo=W, schicht='klein', knochen=kn)
        quader((x, 0, KH), (3.0, 7.0, 2.2), 'team', 0.3, wo=W, knochen=kn)
        if an():
            quader((x + (1.6 if x == KX1 else -1.6), 0, KH), (0.2, 4.6, 0.6), 'licht', 0, wo=W, schicht='licht', knochen=kn)
    for v in (1, -1):
        quader(((KX0 + KX1) / 2, v * 2.6, KH), (KX1 - KX0, 1.2, 2.0), 'weiss', 0.25, wo=W, knochen=kn)
        for i in range(6):
            quader((KX0 + 2.6 + i * 4.6, v * 3.25, KH), (0.5, 0.2, 1.8), 'graphit', 0, wo=W, schicht='klein', knochen=kn)
        if an():
            quader(((KX0 + KX1) / 2, v * 3.24, KH - 0.95), (KX1 - KX0 - 5, 0.18, 0.3), 'licht', 0, wo=W, schicht='licht', knochen=kn)
    quader((KX1 + 0.4, 5.2, KH - 3.2), (3.6, 3.6, 3.6), 'hell', 0.35, wo=W, knochen=kn)           # Fuehrerstand
    quader((KX1 + 2.3, 5.2, KH - 3.0), (0.2, 2.8, 1.6), 'licht' if an() else 'schwarz', 0, wo=W, schicht='licht' if an() else 'klein', knochen=kn)
    K = W @ lage((-27.0, 0, KH))                              # Laufkatze mit Greifer und Container
    quader((0, 0, 1.6), (4.6, 7.4, 1.6), 'graphit', 0.25, wo=K, knochen=kz)
    drehteil([(1.3, 0), (1.3, 1.2), (0, 1.8)], 'gelb', wo=K @ Matrix.Translation((0, 0, 2.3)), seiten=12, schicht='klein', knochen=kz)
    if an():
        for vx in (1, -1):
            for v in (1, -1):
                walze(K @ Vector((vx * 1.6, v * 1.0, 1.0)), K @ Vector((vx * 2.8, v * 1.4, -3.8)), 0.14, 'schwarz', seiten=5, schicht='klein', knochen=kz)
        quader((0, 0, -4.1), (8.6, 4.2, 0.7), 'gelb', 0.1, wo=K, knochen=kz)
        quader((0, 0, -4.1), (3.0, 4.6, 0.9), 'graphit', 0.1, wo=K, schicht='klein', knochen=kz)


def last():
    if an():                                                  # eigener Teil, damit der Container mit der Katze faehrt
        container(-27.0, -23.0, KH - 9.1, 'weiss', knochen='KATZE')


def band():
    """Foerderband vom Pruefkasten in die Halle; vier Kisten laufen darauf."""
    m, l = (BY0 + BY1) / 2, BY1 - BY0
    quader((BX, m, 1.1), (5.0, l, 1.0), 'graphit', 0.15)
    for v in (1, -1):
        quader((BX + v * 2.6, m, 1.7), (0.5, l, 1.0), 'gelb', 0.08)
        leuchte((BX + v * 2.9, m, 1.7), (0.14, l - 6, 0.3))
        for i in range(7):
            quader((BX + v * 2.2, BY0 + 3 + i * 6, 0.6), (0.8, 0.8, 1.0), 'stahl', 0, schicht='klein')
    for i in range(24):
        quader((BX, BY0 + 1 + i * 1.75, 1.72), (4.4, 1.1, 0.3), 'stahl', 0.05, schicht='klein')
    # Pruefkasten vorn, aus ihm kommen die Kisten; hinten der Einlauf in die Halle
    for y, t, h in ((BY0 + 1.0, 8.6, 8.2), (BY1 - 1.6, 5.4, 8.6)):
        for v in (1, -1):
            quader((BX + v * 3.7, y, h / 2), (1.6, t, h), 'weiss', 0.3)
            quader((BX + v * 4.6, y, h * 0.42), (0.4, t * 0.62, h * 0.4), 'team', 0.08)
        quader((BX, y, h - 0.4), (9.0, t + 0.6, 1.8), 'graphit', 0.3)
        quader((BX, y, h + 0.8), (5.6, t * 0.6, 1.0), 'hell', 0.2)
        for v in (1, -1):
            leuchte((BX, y + v * (t / 2 + 0.36), h - 0.4), (6.4, 0.14, 0.6))
        quader((BX, y, 4.2), (5.6, 0.5, 5.6), 'schwarz', 0, schicht='klein')
    for i in range(4):
        n = f'KISTE{i + 1:02d}'
        if an():
            knochen(n, (BX, BY0 + 1.0, 1.9))
        elif i > 1:
            continue
        W = lage((BX, BY0 + 1.0 if an() else (BY0 + 14 + i * 11), 1.9), 0 if an() else 20 - 50 * i)
        q = dict(wo=W, knochen=n if an() else 'ROOTTRANSFORM')
        quader((0, 0, 1.6), (3.6, 3.6, 3.1), ('hell', 'team', 'weiss', 'graphit')[i], 0.2, **q)
        for v in (1, -1):
            quader((v * 1.2, 0, 1.65), (0.5, 3.8, 3.3), 'stahl', 0.04, schicht='klein', **q)
        if an():
            quader((0, 0, 3.2), (1.2, 1.2, 0.14), 'licht', 0, schicht='licht', **q)


def ausruestung():
    # Zwei Treibstofftuerme vorn
    for x, y, r, h in ((-1.5, -40.5, 4.8, 17.0), (9.0, -43.2, 2.7, 10.5)):
        if not an():
            h *= 0.75
        M = lage((x, y, 0))
        drehteil([(r + 1.0, 0.2), (r + 1.0, 1.4), (r + 0.4, 2.0), (0, 2.0)], 'graphit', wo=M, seiten=20, fase=0.15)
        drehteil([(r, 1.8), (r, h - 1.6), (r * 0.72, h - 0.3), (0, h)], 'weiss', wo=M, seiten=24, fase=0.1)
        drehteil([(r + 0.12, h * 0.66), (r + 0.12, h * 0.80)], 'team', wo=M, seiten=24, zu=False)
        for z in (h * 0.3, h * 0.55):
            drehteil([(r, z - 0.4), (r + 0.3, z), (r, z + 0.4)], 'graphit', wo=M, seiten=24, zu=False, schicht='klein')
        if an():
            reifen(r + 0.1, 0.2, 'licht', wo=M @ Matrix.Translation((0, 0, h * 0.88)), seiten=24, rund=5, schicht='licht')
        for v in (1, -1):                                     # Leiter und Gelaender
            walze(M @ Vector((r + 0.6, v * 0.6, 1.5)), M @ Vector((r + 0.6, v * 0.6, h)), 0.14, 'stahl', seiten=5, schicht='klein')
        for i in range(int(h / 1.2) - 1):
            quader((r + 0.6, 0, 2 + i * 1.2), (0.2, 1.3, 0.2), 'stahl', 0, wo=M, schicht='klein')
        drehteil([(1.0, h - 0.6), (1.0, h + 0.8), (0, h + 1.0)], 'graphit', wo=M, seiten=10, schicht='klein')
    schlauch([(3.6, -41.6, 3.4), (5.0, -42.2, 4.0), (6.6, -42.8, 3.4)], 0.6, 'kupfer', seiten=8, unterteilt=3, schicht='klein')
    schlauch([(9.0, -40.4, 2.4), (9.4, -39.0, 1.0), (10.2, -37.4, 0.7), (12.0, -36.0, 0.7)], 0.45, 'schwarz', seiten=8, unterteilt=4, schicht='klein')
    # Paletten, Kisten und ein Hubwagen neben dem Landeplatz
    for x, y, g, a in ((40.0, -41.0, 4.2, 8), (34.0, -43.0, 3.4, -12), (40.6, -35.6, 3.0, 24), (28.0, -43.4, 3.0, 5), (-6.8, -38.6, 2.8, 12)):
        teile.kiste(x, y, g, a)
    teile.kiste(39.6, -41.2, 2.8, 30, 4.5)
    W = lage((37.0, 5.6, 0.3), 200)
    quader((0, 0, 1.5), (5.4, 3.2, 1.5), 'gelb', 0.3, wo=W)
    quader((-1.6, 0, 3.0), (1.8, 2.8, 2.0), 'graphit', 0.25, wo=W)
    leuchte((-0.62, 0, 3.3), (0.12, 2.0, 0.7), wo=W)
    for v in (1, -1):
        quader((3.0, v * 0.9, 3.2), (0.3, 0.4, 5.6), 'stahl', 0, wo=W, schicht='klein')
        quader((4.8, v * 0.9, 0.7), (3.6, 0.6, 0.25), 'stahl', 0, wo=W, schicht='klein')
        for x in (1.8, -1.8):
            walze(W @ Vector((x, v * 1.3, 0.8)), W @ Vector((x, v * 1.9, 0.8)), 0.8, 'schwarz', seiten=12, schicht='klein')
    for i in range(3):
        bolzen([(30 + i * 3, 9.2, 0.6)], 0.5)


def baue(schaden, schnee):
    k.neu(schaden, schnee)
    for n, (x, y) in DOCK.items():
        knochen(n, (x, y, 0.61))
    basis()
    halle()
    hof()
    kran()
    last()
    band()
    ausruestung()
    if schaden == 2:
        k.truemmer((-2, 42, -34, 8), 30, 0.5, gross=2.8)
        k.truemmer((-40, -14, -40, 8), 24, 0.4, seed=5, gross=3.0)
        k.truemmer((-30, 34, 22, 35), 18, HD, seed=8, gross=2.6)
    for n, p in dict(SMOKE01=(6, 28, 22), SMOKE02=(-27, -8, 10), SMOKE03=(-26, 28, 22), FIRE01=(-8, 30, 18), FIRE02=(-22, -20, 3), SPARK01=(34, 12, 12), SPARK02=(-13, -23, 16)).items():
        knochen(n, p)


def bewegung(bilder=361):
    """Kran: vor und zurueck, dazwischen steht er und die Katze faehrt; Luefter, Lichterkranz, Kisten."""
    weich = lambda t: t * t * (3 - 2 * t)
    def bahn(stufen, t):
        for (a, x), (b, y) in zip(stufen, stufen[1:]):
            if a <= t <= b:
                return x + (y - x) * weich((t - a) / (b - a))
    T = [i / (bilder - 1) for i in range(bilder)]
    K = [('KRAN', k.w.ANIM_CHANNEL_Y, [bahn(((0, 0), (0.08, 0), (0.34, 24), (0.58, 24), (0.84, -13), (0.92, -13), (1, 0)), t) for t in T]),
         ('KATZE', k.w.ANIM_CHANNEL_X, [bahn(((0, 0), (0.36, 0), (0.54, 6.5), (0.86, 6.5), (1, 0)), t) for t in T])]
    K += teile.dreher([f'FAN{i:02d}' for i in range(1, 5)], bilder, 7) + teile.dreher(['LANDE'], bilder, 1)
    for i in range(4):
        K += teile.laeufer(f'KISTE{i + 1:02d}', bilder, i / 4, BY1 - BY0 - 2.6, k.w.ANIM_CHANNEL_Y, 6)
    return bilder, K


if __name__ == '__main__':
    k.haupt('JGMNAS', baue, bewegung, dict(abstand=225, winkel=-45, neig=38, hoehe=8))
