"""Gebaeude Schildkuppel von General Mercer: weisse Plattform, sechs gebogene Fluegel, in der Mitte der schwebende Kern.

  blender -b --factory-startup -P schildkuppel.py -- <Ordner> <Zustand 0|1|2> <Schnee 0|1> [groesse] [proben] [schaubild.png]
Heisst das Schaubild knopf*.png, wird es das Bild fuer den Bauknopf (GameData/Judgement/Bilder/JGMKuppel.png).

Modelle JGMKUP (heil), JGMKUPD (beschaedigt), JGMKUPE (fast zerstoert), mit Schnee ein S dahinter.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
from baukasten import Matrix, Vector, bolzen, drehteil, keil, knochen, kugel, lage, quader, reifen, schlauch, walze, zug  # noqa: E402

KERN = 23.0
FLUEGEL = 6


def rund(r, a, z=0.0):
    return (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z)


def fluegelbahn(t):
    """Mittellinie eines Fluegels in seiner Ebene: Abstand von der Mitte, Hoehe (t = 0 Fuss, 1 Spitze)."""
    P = [(17.2, 2.6), (22.6, 9.5), (22.8, 21.5), (11.8, 33.5)]
    u = 1 - t
    c = (u ** 3, 3 * u * u * t, 3 * u * t * t, t ** 3)
    return tuple(sum(q * p[i] for q, p in zip(c, P)) for i in (0, 1))


def fluegel(a, bis=1.0):
    W = lage(dreh=a)
    n = 14
    def bahn(b0, b1, d, ver=0.0, von=0.0, bis_=1.0, m=n):
        S = []
        for i in range(m + 1):
            t = von + (min(bis_, bis) - von) * i / m
            x, z = fluegelbahn(t)
            x2, z2 = fluegelbahn(min(1, t + 0.01))
            x1, z1 = fluegelbahn(max(0, t - 0.01))
            l = math.hypot(x2 - x1, z2 - z1)
            nx, nz = (z2 - z1) / l, -(x2 - x1) / l       # nach aussen
            S.append(((x + nx * ver, 0, z + nz * ver), b0 + (b1 - b0) * t ** 0.85, d * (1 - 0.45 * t)))
        return S
    q = dict(quer=(0, 1, 0), wo=W)
    zug(bahn(2.3, 0.75, 1.0), 'graphit', seiten=8, eck=0.55, **q)
    # aeussere Schale aus vier Platten mit Fugen, die unterste traegt die Spielerfarbe
    stufen = [(0.02, 0.25, 'weiss'), (0.265, 0.345, 'team'), (0.36, 0.64, 'weiss'), (0.655, 0.985, 'weiss')]
    for v, b, art in stufen:
        if v < bis:
            zug(bahn(3.0, 1.0, 0.72, 0.85, v, b, 5), art, seiten=12, eck=0.62, fase=0.0, **q)
    # Rippe obenauf, Leuchtband an der Innenseite
    zug(bahn(0.55, 0.3, 0.4, 1.5, 0.05, min(0.93, bis - 0.03)), 'hell', seiten=6, eck=0.6, schicht='klein', **q)
    for v, b in ((0.10, 0.36), (0.40, 0.66), (0.70, 0.95)):
        if v < bis and k.ZUSTAND['schaden'] < 2:
            zug(bahn(0.62, 0.28, 0.22, -1.02, v, b, 5), 'licht', seiten=6, eck=0.6, schicht='licht', **q)
    for t in (0.14, 0.42, 0.56, 0.74, 0.88):          # Klammern um den Traeger
        if t < bis:
            x, z = fluegelbahn(t)
            x2, z2 = fluegelbahn(t + 0.01)
            m = W @ Matrix.Translation((x, 0, z)) @ Matrix.Rotation(-math.atan2(z2 - z, x2 - x) + math.pi / 2, 4, 'Y')
            br = 2.3 + (0.75 - 2.3) * t ** 0.85
            quader((-0.55, 0, 0), (1.2 * (1 - 0.4 * t), br * 2 + 0.45, 0.55), 'stahl', 0.1, wo=m, schicht='klein')
    # Spitze: Strahler
    if bis >= 1:
        x, z = fluegelbahn(1.0)
        m = W @ Matrix.Translation((x - 0.5, 0, z + 0.3)) @ Matrix.Rotation(math.radians(-128), 4, 'Y')
        drehteil([(0.9, -0.9), (1.15, -0.4), (1.15, 0.7), (0.8, 1.3), (0.5, 1.3)], 'hell', wo=m, seiten=14)
        if k.ZUSTAND['schaden'] < 2:
            kugel((0, 0, 1.45), 0.62, 'licht', 12, 8, wo=m, schicht='licht')
    # Fuss: Lagerbock mit Zylindern und Schrauben
    quader((17.4, 0, 3.0), (6.4, 7.0, 2.0), 'hell', 0.4, wo=W)
    quader((15.0, 0, 4.3), (2.6, 4.6, 1.6), 'graphit', 0.3, wo=W)
    for v in (1, -1):
        quader((17.6, v * 3.3, 4.4), (4.4, 0.9, 2.8), 'stahl', 0.25, wo=W)
        walze(W @ Vector((17.6, v * 2.7, 4.9)), W @ Vector((17.6, v * 4.15, 4.9)), 0.8, 'graphit', schicht='klein')
        walze(W @ Vector((13.2, v * 2.5, 3.6)), W @ Vector((18.6, v * 2.5, 9.0)), 0.42, 'rohr', seiten=8, schicht='klein')
        walze(W @ Vector((13.2, v * 2.5, 3.6)), W @ Vector((15.9, v * 2.5, 6.3)), 0.68, 'graphit', seiten=10, schicht='klein')
    bolzen([(x, y, 4.1) for x in (15.2, 19.8) for y in (-2.7, 2.7)] + [(19.9, 0, 4.1)], 0.32, wo=W)
    # Kabel vom Fuss zum Kern
    for v, r in ((0.9, 0.34), (-0.9, 0.34), (0, 0.46)):
        schlauch([W @ Vector(p) for p in ((14.2, v, 4.2), (12.4, v * 1.3, 4.9), (10.2, v * 1.2, 4.4), (8.2, v, 5.4))], r, 'schwarz' if v else 'kupfer', seiten=6, unterteilt=4, schicht='klein')


def plattform():
    # Fundament und gestufter Ring; Fugen zwischen den Platten sind echte Luecken
    drehteil([(24.6, 0), (24.6, 0.7), (24.0, 1.1), (0, 1.1)], 'beton', wo=lage(dreh=7.5), seiten=24)
    drehteil([(21.8, 1.0), (21.8, 1.9), (0, 1.9)], 'graphit', seiten=48)
    for i in range(24):
        a = i * 15
        keil(22.0, 23.7, 0.9, 1.55, a + 0.7, a + 14.3, 'hell' if i % 4 else 'gelb+warn', 3, fase=0.12, schicht='klein')
    for i in range(12):
        a = i * 30 - 15
        frei = i % 2 == 0       # hier steht ein Fluegel
        keil(13.6, 21.4, 1.8, 2.5 if frei else 2.9, a + 0.9, a + 29.1, 'weiss', 6, fase=0.22)
        if not frei:
            keil(20.0, 20.9, 2.85, 3.05, a + 3, a + 27, 'team', 6)
            keil(14.2, 15.0, 2.85, 3.1, a + 3, a + 27, 'graphit', 6, schicht='klein')
    # innere Wanne mit Leuchtring
    drehteil([(13.4, 1.8), (13.4, 3.3), (12.9, 3.6), (12.0, 3.6), (11.7, 3.0), (0, 3.0)], 'hell', seiten=48)
    if k.ZUSTAND['schaden'] < 2:
        reifen(11.1, 0.34, 'licht', wo=lage((0, 0, 3.15)), seiten=48, rund=6, schicht='licht')
    for i in range(18):
        keil(7.4, 10.5, 2.95, 3.3, i * 20 + 1.2, i * 20 + 18.8, 'graphit' if i % 3 else 'stahl+gitter', 2, fase=0.08, schicht='klein')
    bolzen([rund(12.45, i * 15 + 7.5, 3.68) for i in range(24)], 0.24)


def kern():
    drehteil([(7.2, 2.9), (7.2, 4.2), (6.4, 5.0), (5.6, 7.6), (5.6, 8.4), (0, 8.4)], 'weiss', seiten=36)
    for i in range(12):
        quader((6.5, 0, 5.3), (0.8, 1.0, 3.2), 'stahl', 0.12, wo=lage(dreh=i * 30 + 15, ort=(0, 0, 0)), schicht='klein')
    an = k.ZUSTAND['schaden'] < 2
    drehteil([(3.3, 8.3), (3.3, 15.4)], 'licht' if an else 'schwarz', seiten=20, schicht='licht' if an else 'klein')
    for i in range(5):
        z = 9.1 + i * 1.42
        drehteil([(3.0, z - 0.42), (4.9, z - 0.42), (5.3, z - 0.2), (5.3, z + 0.2), (4.9, z + 0.42), (3.0, z + 0.42)], 'graphit' if i % 2 == 0 else 'kupfer', seiten=30)
    for i in range(6):
        a = i * 60 + 30
        walze(rund(5.5, a, 8.2), rund(5.5, a, 16.0), 0.36, 'rohr', seiten=8, schicht='klein')
    drehteil([(3.2, 15.2), (6.2, 15.2), (6.7, 15.8), (6.4, 16.8), (4.6, 17.6), (3.4, 17.4), (0, 16.8)], 'weiss', seiten=36)
    drehteil([(6.75, 15.75), (6.75, 16.25)], 'team', seiten=36, zu=False)
    for i in range(8):                       # Krallen, die den Kern halten
        a = i * 45
        W = lage(dreh=a)
        S = [((4.7, 0, 16.9), 0.62, 0.5), ((5.7, 0, 18.4), 0.55, 0.45), ((6.0, 0, 20.0), 0.45, 0.36), ((5.6, 0, 21.4), 0.28, 0.24)]
        zug(S, 'hell' if i % 2 else 'graphit', seiten=8, eck=0.6, quer=(0, 1, 0), wo=W, schicht='klein')
    # Kugel und zwei Kreiselringe
    kugel((0, 0, KERN if an else KERN - 1.2), 4.1, 'plasma' if an else 'schwarz', 28, 16, schicht='plasma' if an else 'klein')
    if an:
        for nr, (r, d, art) in enumerate(((7.0, 0.42, 'weiss'), (8.4, 0.34, 'hell')), 1):
            kn = f'RING{nr:02d}'
            knochen(kn, (0, 0, KERN))
            W = lage((0, 0, KERN), 40 * nr, 90)
            # flaches Band mit Magneten
            drehteil([(r - d, -0.62), (r + d, -0.62), (r + d + 0.12, 0), (r + d, 0.62), (r - d, 0.62), (r - d, -0.62)], art, wo=W, seiten=44, knochen=kn, schicht='klein')
            for i in range(6):
                quader((r, 0, 0), (1.35, 1.5, 1.75), 'graphit', 0.16, wo=W @ lage(dreh=i * 60), knochen=kn, schicht='klein')
                quader((r - 0.72, 0, 0), (0.14, 0.8, 0.8), 'licht', 0, wo=W @ lage(dreh=i * 60), knochen=kn, schicht='licht')
    else:                                    # abgestuerzter Ring lehnt am Sockel
        reifen(7.6, 0.55, 'hell', wo=lage((4.5, 4.0, 8.5), 40, 58), seiten=30, rund=6, schicht='klein')


def ausruestung():
    """Zwischen den Fluegeln: Kondensatoren, Steuerpult, Luefter, Tanks, Luke, Antenne."""
    def platz(i):
        return lage(dreh=30 + 60 * i)
    # 0 und 3: Reihen aus Kondensatoren
    for i in (0, 3):
        W = platz(i)
        quader((17.3, 0, 3.3), (3.6, 8.2, 0.9), 'graphit', 0.2, wo=W)
        for j in (-1, 0, 1):
            m = W @ Matrix.Translation((17.3, j * 2.6, 3.6))
            drehteil([(1.12, 0), (1.12, 3.6), (0.9, 4.0), (0.5, 4.1), (0.5, 4.6), (0, 4.6)], 'weiss', wo=m, seiten=16)
            for z in (1.0, 2.6):
                drehteil([(1.18, z), (1.18, z + 0.34)], 'licht' if k.ZUSTAND['schaden'] < 2 else 'schwarz', wo=m, seiten=16, zu=False, schicht='licht' if k.ZUSTAND['schaden'] < 2 else 'klein')
            schlauch([m @ Vector(p) for p in ((0, 0, 4.5), (-0.9, 0, 5.3), (-2.0, 0, 4.4), (-2.6, 0, 0.2))], 0.2, 'kupfer', seiten=6, unterteilt=4, schicht='klein')
    # 1: grosser Luefter
    W = platz(1)
    quader((17.4, 0, 4.1), (5.6, 7.4, 2.6), 'weiss', 0.45, wo=W)
    for v in (1, -1):
        m = W @ Matrix.Translation((17.4, v * 1.75, 5.4))
        drehteil([(1.62, 0), (1.62, 0.5), (1.3, 0.5), (1.3, 0.1), (0, 0.1)], 'graphit', wo=m, seiten=20)
        for q in range(6):
            quader((0.7, 0, 0.22), (1.15, 0.42, 0.1), 'stahl', 0, wo=m @ lage(dreh=q * 60), schicht='klein')
        drehteil([(0.36, 0.1), (0.36, 0.5), (0, 0.55)], 'hell', wo=m, seiten=10, schicht='klein')
    for z in (3.6, 4.2, 4.8):
        quader((20.25, 0, z), (0.25, 5.4, 0.26), 'schwarz', 0, wo=W, schicht='klein')
    # 2: liegende Tanks mit Rohren
    W = platz(2)
    for j, x in enumerate((15.9, 18.8)):
        a, b = W @ Vector((x, -3.4, 4.5)), W @ Vector((x, 3.4, 4.5))
        walze(a, b, 1.35, 'weiss' if j else 'hell', seiten=18)
        for s in (-3.4, 3.4):
            kugel((x, s, 4.5), 1.33, 'hell', 16, 8, wo=W, schicht='klein')
        for s in (-1.9, 1.9):
            quader((x, s, 3.7), (2.5, 0.5, 1.7), 'graphit', 0.1, wo=W, schicht='klein')
        walze(W @ Vector((x, -0.4, 4.5)), W @ Vector((x, 0.4, 4.5)), 1.42, 'gelb+warn', seiten=18, schicht='klein')
    schlauch([W @ Vector(p) for p in ((15.9, 0, 5.8), (15.9, 0, 6.8), (17.3, 0, 7.1), (18.8, 0, 6.8), (18.8, 0, 5.8))], 0.3, 'kupfer', schicht='klein')
    # 4: Steuerpult mit Bildschirmen und Antenne
    W = platz(4)
    quader((17.0, 0, 3.7), (3.0, 6.4, 1.7), 'weiss', 0.35, wo=W)
    quader((15.9, 0, 5.2), (0.7, 6.0, 2.6), 'graphit', 0.2, wo=W)
    for j in (-1, 0, 1):
        quader((16.3, j * 1.9, 5.3), (0.12, 1.5, 1.6), 'schirm', 0, wo=W, schicht='klein')
        quader((17.4, j * 1.9, 4.6), (1.2, 1.3, 0.14), 'schwarz', 0.04, wo=W, schicht='klein')
    walze(W @ Vector((16.0, 3.9, 2.8)), W @ Vector((16.0, 3.9, 10.5)), 0.2, 'stahl', 0.1, 6, schicht='klein')
    drehteil([(0.15, 0), (1.0, 0.35), (1.5, 0.95), (1.4, 0.95), (0.9, 0.5), (0.1, 0.2)], 'hell', wo=W @ lage((16.0, 3.9, 8.6), 0, 62), seiten=16, schicht='klein')
    # 5: Eingangsluke mit Treppe
    W = platz(5)
    drehteil([(3.0, 2.8), (3.0, 3.5), (2.6, 3.8), (0, 3.8)], 'hell', wo=W @ Matrix.Translation((16.8, 0, 0)), seiten=20)
    drehteil([(2.1, 3.8), (2.1, 4.1), (1.8, 4.25), (0, 4.25)], 'graphit', wo=W @ Matrix.Translation((16.8, 0, 0)), seiten=8)
    bolzen([(16.8 + 2.35 * math.cos(q), 2.35 * math.sin(q), 3.9) for q in (math.tau * i / 10 for i in range(10))], 0.2, wo=W)
    for i in range(3):
        quader((21.9 + 0.85 * i, 0, 2.3 - 0.65 * i), (0.9, 5.0, 0.5), 'stahl', 0.06, wo=W, schicht='klein')
    for v in (1, -1):
        schlauch([W @ Vector(p) for p in ((20.8, v * 2.8, 2.9), (20.8, v * 2.8, 5.0), (22.4, v * 2.8, 4.4), (24.2, v * 2.8, 2.6), (24.2, v * 2.8, 0.7))], 0.16, 'gelb', seiten=6, unterteilt=3, schicht='klein')
    # kleine Lampen am Rand
    for i in range(6):
        for v in (-8, 8):
            p = Vector(rund(21.3, 30 + 60 * i + v * 1.6, 0))
            if i == 5 and v:
                p = Vector(rund(21.3, 330 + v * 1.8, 0))
            walze(p + Vector((0, 0, 1.8)), p + Vector((0, 0, 3.9)), 0.24, 'graphit', seiten=6, schicht='klein')
            if k.ZUSTAND['schaden'] < 2:
                kugel(tuple(p + Vector((0, 0, 4.1))), 0.36, 'licht', 8, 6, schicht='licht')


def truemmer(seed=3):
    r = random.Random(seed)
    for i in range(26):
        p = rund(r.uniform(8, 22), r.uniform(0, 360), r.uniform(3.0, 3.6))
        s = r.uniform(0.5, 1.9)
        quader(p, (s * 1.5, s, s * 0.35), r.choice(('weiss', 'graphit', 'hell', 'stahl')), 0.05, wo=Matrix.Translation(p) @ Matrix.Rotation(r.uniform(-0.6, 0.6), 4, 'X') @ Matrix.Translation(-Vector(p)), schicht='klein')


def baue(schaden, schnee):
    k.neu(schaden, schnee)
    plattform()
    for i in range(FLUEGEL):
        fluegel(60 * i, {1: 0.62, 4: 0.40}.get(i, 1.0) if schaden == 2 else 1.0)
    kern()
    ausruestung()
    if schaden == 2:
        truemmer()
    for n, p in dict(SMOKE01=rund(17, 90, 6), SMOKE02=rund(18, 60, 15), SMOKE03=rund(17, 210, 7), FIRE01=rund(9, 240, 5), FIRE02=rund(15, 100, 5),
                     SPARK01=rund(17, 30, 7), SPARK02=(0, 0, 18)).items():
        knochen(n, p)


def dreh_animation(bilder=241):
    """Kreiselringe: jeder dreht um seine eigene schraege Achse, nahtlos."""
    def q(achse, i, runden):
        h = math.tau * runden * i / (bilder - 1) / 2
        v = Vector(achse).normalized() * math.sin(h)
        return (v.x, v.y, v.z, math.cos(h))
    return bilder, [('RING01', k.w.ANIM_CHANNEL_Q, [q((0.25, 0.1, 1), i, 2) for i in range(bilder)]), ('RING02', k.w.ANIM_CHANNEL_Q, [q((0.8, -0.3, 0.55), i, -1) for i in range(bilder)])]


if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:]
    ordner, schaden, schnee = arg[0], int(arg[1]), int(arg[2])
    groesse, proben = int(arg[3]) if len(arg) > 3 else 2048, int(arg[4]) if len(arg) > 4 else 32
    os.makedirs(ordner, exist_ok=True)
    baue(schaden, schnee)
    n = 'JGMKUP' + ' DE'[schaden].strip() + 'S' * schnee
    k.schreibe(n, ordner, n, n + 'g', groesse, proben, dreh_animation() if schaden < 2 else None, plasmatex='JGMKUPp')
    if len(arg) > 5:
        (k.knopfbild if 'knopf' in arg[5] else k.schau)(arg[5], n, n + 'g', ordner)
