"""Kommandozentrale von General Mercer: achteckiger Turm mit Lichtband und drehendem Radar, Halle mit Rolltor, Funkschuessel, Rechnerreihe.

  blender -b --factory-startup -P zentrale.py -- <Ordner> <Zustand 0|1|2> <Schnee 0|1> [groesse] [proben] [schaubild.png]
  blender -b --factory-startup -P zentrale.py -- <Ordner> tor [groesse] [proben]            nur das Tor (JGMZENT)

Modelle JGMZEN, JGMZEND, JGMZENE, mit Schnee ein S dahinter. Grundflaeche 108 x 130; sichtbar sind im Spiel vor allem die Seiten +x und +y.
Bulldozer entstehen bei (-18, 35) und fahren nach +x hinaus: Spur y 21,5 bis 47,5 muss frei und der Boden dort flach bleiben (unter 0,5).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
from baukasten import Matrix, Vector, bolzen, drehteil, knochen, kugel, lage, quader, reifen, schlauch, walze, zug  # noqa: E402

TURM = Vector((-14.0, -20.0, 0))
TOR_X, TOR_Y, TOR_B = 3.4, 34.5, 26.0         # Tor: Ort und Breite
FELDER = 5                                    # das Tor schiebt sich in fuenf Lamellen uebereinander
RADAR = 45.0


def an():
    return k.ZUSTAND['schaden'] < 2


def spur(x, y):
    return x > -46 and 20 < y < 49


def lampe(x, y, z=0.3, h=4.0):
    drehteil([(1.1, 0), (1.1, 1.2), (0.7, 1.6), (0, 1.6)], 'graphit', wo=lage((x, y, z)), seiten=8, schicht='klein')
    walze((x, y, z + 1.5), (x, y, z + h), 0.26, 'stahl', seiten=6, schicht='klein')
    if an():
        kugel((x, y, z + h + 0.3), 0.55, 'licht', 10, 6, schicht='licht')


def basis():
    quader((0, 0, 0.12), (107, 129, 0.24), 'beton', 0)
    k.platten(-52, 52, -63, 63, 0.24, 8, 10, 'beton', 0.24, 0.45, frei=spur, schicht='klein')
    k.platten(-45, 52, 21.5, 47.5, 0.24, 7, 2, 'graphit', 0.2, 0.4, schicht='klein')
    for y in (21.2, 47.8):                        # Fahrspur: Warnband und Lichtpunkte
        for i in range(7):
            quader((9.5 + i * 6.6, y, 0.36), (6.1, 1.1, 0.24), 'gelb+warn', 0, schicht='klein')
            if an():
                quader((9.5 + i * 6.6, y + (1.3 if y > 30 else -1.3), 0.42), (2.2, 0.5, 0.2), 'licht', 0, schicht='licht')
    for i in range(3):                            # Pfeile nach draussen
        for v in (1, -1):
            quader((0, 0, 0), (5.2, 1.0, 0.12), 'hell', 0, wo=lage((18 + i * 12, TOR_Y + v * 1.75, 0.40), -v * 42), schicht='klein')
    # Betonwall aussen herum, vorn an der Spur offen
    for v in (1, -1):
        for i in range(12):
            x = -48.5 + i * 8.8
            quader((x, v * 63.0, 1.5), (8.2, 1.9, 2.6), 'gelb+warn' if i % 6 == 3 else 'beton', 0.45)
            quader((x, v * 63.0, 3.0), (6.6, 0.9, 0.7), 'graphit', 0.12, schicht='klein')
    for v, xs in ((1, 52.4), (-1, -52.4)):
        for i in range(14):
            y = -57.2 + i * 8.8
            if v == 1 and 17 < y < 52:
                continue
            quader((xs, y, 1.5), (1.9, 8.2, 2.6), 'gelb+warn' if i % 6 == 2 else 'beton', 0.45)
            quader((xs, y, 3.0), (0.9, 6.6, 0.7), 'graphit', 0.12, schicht='klein')
    for x, y in ((52, 17.6), (52, 51.4), (52, -62), (52, 62), (-52, 62), (-52, -62), (52, -24), (4, -62), (4, 62)):
        lampe(x, y, 0.3, 6.4)


def halle():
    x0, x1, yi, h = -46.0, 6.0, TOR_B / 2, 16.0
    m, l = (x0 + x1) / 2, x1 - x0
    for v in (1, -1):                             # Seitenwaende mit Pfeilern, Sockel und Lichtband
        y = TOR_Y + v * (yi + 2.0)
        quader((m, y, h / 2), (l, 3.4, h), 'weiss', 0.3)
        quader((m, y + v * 0.4, 1.6), (l + 1.2, 4.2, 3.0), 'graphit', 0.3)
        for i in range(6):
            x = x0 + 3 + i * (l - 6) / 5
            quader((x, y + v * 1.9, 7.6), (2.2, 1.5, 14.6), 'hell', 0.3)
            quader((x, y + v * 2.75, 5.0), (1.1, 0.5, 6.0), 'graphit', 0.1, schicht='klein')
        for i in range(5):
            x = x0 + 3 + (i + 0.5) * (l - 6) / 5
            quader((x, y + v * 1.75, 11.8), (5.4, 0.3, 1.4), 'licht' if an() else 'schwarz', 0, schicht='licht' if an() else 'klein')
            quader((x, y + v * 1.9, 6.8), (5.0, 0.5, 5.2), 'team' if i in (1, 3) else 'stahl+gitter', 0.1)
    quader((x0 + 1.2, TOR_Y, h / 2), (2.4, TOR_B + 4, h), 'hell', 0.2)
    quader((m, TOR_Y, h - 0.3), (l - 2, TOR_B + 2, 0.6), 'schwarz', 0)
    if an():
        for v in (-6, 6):
            quader((m - 4, TOR_Y + v, h - 0.8), (l - 18, 0.8, 0.3), 'licht', 0, schicht='licht')
    for v in (1, -1):                             # Regale und Kisten drinnen
        for i in range(4):
            quader((x0 + 6 + i * 6, TOR_Y + v * 11.4, 2.4), (4.6, 2.6, 4.2), ('stahl', 'oliv' if 0 else 'graphit')[i % 2], 0.2, schicht='klein')
    # Dach: fuenf gewoelbte Schalen mit Fugen, darunter dunkle Spanten
    R, f = 18.6, 0.52
    def bogen(xa, xb, ra, ri, art, seiten=16, **q):
        W = Matrix.Translation(((xa + xb) / 2, TOR_Y, h - 0.4)) @ Matrix.Diagonal((1, 1, f, 1)) @ Matrix.Rotation(math.radians(90), 4, 'Y')
        d = (xb - xa) / 2
        drehteil([(ri, -d), (ra, -d), (ra, d), (ri, d), (ri, -d)], art, wo=W, seiten=seiten, a0=90, a1=270, **q)
    bogen(x0 + 0.6, x1 - 0.8, R - 1.3, R - 2.4, 'graphit')
    n = 5
    for i in range(n):
        a, b = x0 + i * l / n, x0 + (i + 1) * l / n
        if not an() and i == 2:
            continue
        bogen(a + 0.5, b - 0.5, R, R - 1.4, 'weiss' if i != 3 else 'hell', fase=0.2)
        for q in (-0.62, 0, 0.62):
            w = math.pi * q / 2
            p = Vector(((a + b) / 2, TOR_Y + (R + 0.1) * math.sin(w), h - 0.4 + f * (R + 0.1) * math.cos(w)))
            quader((0, 0, 0), (5.6, 1.5, 0.7), 'graphit' if q else 'team', 0.12, wo=Matrix.Translation(p) @ Matrix.Rotation(-w * 0.75, 4, 'X'), schicht='klein')
    for i in (1, 4):                              # Lueftertuerme auf dem Dach
        x = x0 + (i + 0.5) * l / n
        for v in (1,):
            m2 = lage((x, TOR_Y + v * 8.0, h + 6.4))
            drehteil([(2.7, 0), (2.7, 3.0), (2.2, 3.4), (2.2, 2.4), (0, 2.4)], 'hell', wo=m2, seiten=18)
            for q in range(5):
                quader((1.0, 0, 2.7), (1.8, 0.6, 0.12), 'stahl', 0, wo=m2 @ lage(dreh=q * 72), schicht='klein')
    # Giebel und Torrahmen
    W = Matrix.Translation((x1 - 0.9, TOR_Y, h - 0.4)) @ Matrix.Diagonal((1, 1, f, 1)) @ Matrix.Rotation(math.radians(90), 4, 'Y')
    drehteil([(0, -0.9), (R - 0.7, -0.9), (R - 0.7, 0.9), (0, 0.9), (0, -0.9)], 'weiss', wo=W, seiten=18, a0=90, a1=270)
    quader((x1 + 0.1, TOR_Y, h - 0.9), (2.2, TOR_B + 8, 2.6), 'graphit', 0.25)
    quader((x1 + 1.3, TOR_Y, h - 0.9), (0.3, TOR_B, 1.5), 'gelb+warn', 0, schicht='klein')
    for v in (1, -1):
        y = TOR_Y + v * (yi + 1.6)
        quader((x1 + 0.6, y, 7.6), (3.4, 3.4, 15.2), 'graphit', 0.35)
        quader((x1 + 2.4, y, 8.2), (0.3, 1.0, 11.0), 'licht' if an() else 'schwarz', 0, schicht='licht' if an() else 'klein')
        for z in (2.0, 7.6, 13.2):
            quader((x1 + 2.4, y, z + (0.0)), (0.7, 2.6, 0.8), 'stahl', 0.1, schicht='klein')
    # Zeichen im Giebel: leuchtendes Sechseck mit Auge
    if an():
        W = Matrix.Translation((x1 + 0.15, TOR_Y, h + 4.6)) @ Matrix.Rotation(math.radians(90), 4, 'Y')
        reifen(2.7, 0.30, 'licht', wo=W, seiten=6, rund=5, schicht='licht')
        kugel((0, 0, 0), 1.0, 'licht', 12, 8, wo=W @ Matrix.Diagonal((1, 1, 0.4, 1)), schicht='licht')
    for v in (1, -1):
        quader((x1 + 0.2, TOR_Y + v * 8.2, h + 3.0), (0.6, 5.0, 1.6), 'team', 0.1)


def tor():
    """Eigenes Modell, damit das Spiel es unabhaengig vom Radar oeffnen kann."""
    h = 14.4 / FELDER
    for i in range(FELDER):
        n = f'TOR{i + 1:02d}'
        z, x = h * (i + 0.5) + 0.3, TOR_X - i * 0.42
        knochen(n, (x, TOR_Y, z))
        quader((x, TOR_Y, z), (0.38, TOR_B, h - 0.06), 'stahl' if i % 2 else 'hell', 0.05, knochen=n)
        for y in range(-5, 6):
            quader((x + 0.24, TOR_Y + y * 2.35, z), (0.2, 0.5, h - 0.5), 'graphit', 0, knochen=n, schicht='klein')
        if i == 0:
            quader((x + 0.26, TOR_Y, z - 0.7), (0.24, TOR_B - 0.4, 0.8), 'gelb+warn', 0, knochen=n, schicht='klein')
        if i == 2:
            quader((x + 0.36, TOR_Y, z), (0.12, 14, 0.5), 'licht', 0, knochen=n, schicht='licht')


def tor_animation(bilder=46):
    """1,5 s: die unterste Lamelle nimmt die naechste mit, bis alle oben im Sturz stehen."""
    h = 14.4 / FELDER
    K = []
    for i in range(FELDER):
        weg = (FELDER - 1 - i) * h
        K.append((f'TOR{i + 1:02d}', k.w.ANIM_CHANNEL_Z, [max(0.0, (lambda t: (FELDER - 1) * h * t * t * (3 - 2 * t))(b / (bilder - 1)) - i * h) if weg else 0.0 for b in range(bilder)]))
    return bilder, K


def turm():
    M = Matrix.Translation(TURM) @ lage(dreh=22.5)
    ring = dict(wo=M, seiten=8)
    drehteil([(31.5, 0.2), (31.5, 2.6), (30.2, 3.6), (0, 3.6)], 'graphit', fase=0.3, **ring)
    drehteil([(29.4, 3.4), (28.2, 11.6), (26.4, 13.0), (0, 13.0)], 'weiss', fase=0.35, **ring)
    drehteil([(25.0, 12.8), (25.0, 14.6), (0, 14.6)], 'graphit', fase=0.2, **ring)
    drehteil([(23.2, 14.4), (21.4, 23.4), (20.4, 24.4), (0, 24.4)], 'hell', fase=0.35, **ring)
    for i in range(8):                            # Flaechen: Tafeln, Gitter, Fenster, Rohre
        W = Matrix.Translation(TURM) @ lage(dreh=i * 45)
        N = W @ Matrix.Translation((26.75, 0, 7.6)) @ Matrix.Rotation(math.radians(-8.3), 4, 'Y')
        if i not in (0,):
            quader((0, 0, 0), (0.7, 15.0, 5.4), 'stahl' if i % 2 else 'team', 0.15, wo=N)
            for y in (-5, 0, 5):
                quader((0.45, y, 0), (0.4, 3.6, 3.8), 'stahl+gitter' if i % 2 else 'graphit', 0.08, wo=N, schicht='klein')
            quader((0.1, 0, -3.5), (0.9, 17, 0.7), 'graphit', 0.1, wo=N, schicht='klein')
        N = W @ Matrix.Translation((20.75, 0, 18.8)) @ Matrix.Rotation(math.radians(-11.3), 4, 'Y')
        for y in (-4.4, 0, 4.4):
            quader((0, y, 0.6), (0.8, 3.7, 4.6), 'graphit', 0.12, wo=N, schicht='klein')
            quader((0.5, y, 0.6), (0.14, 2.7, 0.8), 'licht' if an() else 'schwarz', 0, wo=N, schicht='licht' if an() else 'klein')
            quader((0.5, y, -0.9), (0.14, 2.7, 0.5), 'licht' if an() else 'schwarz', 0, wo=N, schicht='licht' if an() else 'klein')
        bolzen([(0.3, y, 3.6) for y in (-6.6, -2.2, 2.2, 6.6)], 0.32, wo=N)
    # Acht Strebepfeiler wie die Fluegel der Schildkuppel
    for i in range(8):
        W = Matrix.Translation(TURM) @ lage(dreh=i * 45 + 22.5)
        bis = 1.0 if an() else (1, 0.55, 1, 0.8, 1, 0.4, 1, 1)[i]
        P = [(32.8, 1.4), (33.4, 14.0), (27.0, 23.0), (20.6, 29.6)]
        S = []
        for j in range(11):
            t = bis * j / 10
            c = ((1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3)
            x, z = (sum(q * p[e] for q, p in zip(c, P)) for e in (0, 1))
            S.append(((x, 0, z), 2.3 - 1.0 * t, 1.5 - 0.6 * t))
        zug(S, 'graphit', seiten=8, eck=0.5, quer=(0, 1, 0), wo=W)
        for a, b, art in ((0, 2, 'team'), (2, 6, 'weiss'), (6, 10, 'weiss')):
            Q = [((p[0] + d * 0.55, 0, p[2] + d * 0.45), br * 1.2, d * 0.75) for p, br, d in S[a:b + 1]]
            Q[-1] = ((Q[-1][0][0] + 0.12, 0, Q[-1][0][2] - 0.35), *Q[-1][1:])
            zug(Q, art, seiten=10, eck=0.55, quer=(0, 1, 0), wo=W)
        if an():
            for v in (1, -1):
                zug([((p[0], v * (br + 0.12), p[2]), 0.12, 0.32) for p, br, d in S[2:9]], 'licht', seiten=6, quer=(0, 1, 0), wo=W, schicht='licht')
        quader((32.4, 0, 1.9), (6.0, 6.4, 3.2), 'hell', 0.45, wo=W)
        bolzen([(x, y, 3.6) for x in (30.6, 34.4) for y in (-2.5, 2.5)], 0.36, wo=W)
    # Kommandodeck mit umlaufendem Fensterband
    drehteil([(19.0, 24.2), (22.4, 26.4), (0, 26.4)], 'graphit', fase=0.2, **ring)
    drehteil([(21.2, 26.2), (20.2, 30.8), (0, 30.8)], 'licht' if an() else 'schwarz', schicht='licht' if an() else 'klein', **ring)
    for i in range(32):
        W = Matrix.Translation(TURM) @ lage(dreh=(i // 4) * 45)
        y = ((i % 4) - 1.5) * 4.1
        quader((0, 0, 0), (1.0, 0.75, 5.0), 'graphit', 0.1, wo=W @ Matrix.Translation((19.35, y, 28.6)) @ Matrix.Rotation(math.radians(-11), 4, 'Y'), schicht='klein')
    drehteil([(22.8, 30.6), (23.4, 31.4), (23.4, 32.8), (21.0, 34.4), (0, 34.4)], 'weiss', fase=0.35, **ring)
    for i in range(8):
        W = Matrix.Translation(TURM) @ lage(dreh=i * 45)
        quader((21.75, 0, 32.1), (0.5, 9.0, 1.0), 'team', 0.08, wo=W)
        quader((14.4, 0, 34.7), (7.4, 6.4, 0.6), 'hell' if i % 2 else 'graphit', 0.15, wo=W, schicht='klein')
        bolzen([(11.4, y, 35.1) for y in (-2.6, 2.6)] + [(17.4, y, 35.1) for y in (-2.6, 2.6)], 0.3, wo=W)
    # Aufbauten auf dem Dach
    for a, g in ((70, (4.6, 5.2, 3.0)), (160, (5.6, 4.0, 2.4)), (250, (4.0, 6.0, 3.4))):
        W = Matrix.Translation(TURM) @ lage(dreh=a)
        quader((15.0, 0, 34.8 + g[2] / 2), g, 'weiss', 0.35, wo=W)
        quader((15.0, 0, 35.0 + g[2]), (g[0] * 0.7, g[1] * 0.7, 0.4), 'stahl+gitter', 0.05, wo=W, schicht='klein')
        schlauch([W @ Vector(p) for p in ((12.4, 1, 35.6), (10.4, 1, 36.6), (8.6, 0.6, 36.2), (7.2, 0.4, 35.0))], 0.4, 'kupfer', seiten=6, unterteilt=3, schicht='klein')
    for a, h in ((25, 12), (35, 8.5), (300, 14)):
        p = TURM + Vector((17.6 * math.cos(math.radians(a)), 17.6 * math.sin(math.radians(a)), 34.4))
        if not an():
            h *= 0.4
        walze(p, p + Vector((0, 0, h)), 0.26, 'stahl', 0.08, 6, schicht='klein')
        if an():
            kugel(tuple(p + Vector((0, 0, h))), 0.4, 'licht', 8, 6, schicht='licht')
    # Radar: Sockel, drehender Kopf mit drei Tafeln
    T = Matrix.Translation(TURM)
    drehteil([(8.4, 34.2), (8.4, 35.6), (6.0, 37.2), (4.0, 38.2), (4.0, RADAR - 5), (0, RADAR - 5)], 'weiss', wo=T, seiten=24)
    reifen(6.6, 0.34, 'licht' if an() else 'schwarz', wo=T @ Matrix.Translation((0, 0, 36.9)), seiten=32, rund=6, schicht='licht' if an() else 'klein')
    W = T @ Matrix.Translation((0, 0, RADAR))
    kn = 'RADAR'
    if an():
        knochen(kn, TURM + Vector((0, 0, RADAR)))
    else:                                         # abgeknickt
        W, kn = W @ Matrix.Translation((2.2, 1.0, -3.4)) @ Matrix.Rotation(math.radians(38), 4, 'Y'), 'ROOTTRANSFORM'
    drehteil([(4.6, -5.0), (4.6, -3.8), (2.6, -3.0), (2.6, 4.6), (1.4, 5.6), (0, 5.6)], 'graphit', wo=W, seiten=16, knochen=kn)
    for i in range(3):
        if not an() and i == 1:
            continue
        N = W @ lage(dreh=i * 120) @ Matrix.Translation((4.9, 0, 1.0)) @ Matrix.Rotation(math.radians(-12), 4, 'Y')
        quader((0, 0, 0), (1.0, 12.4, 9.0), 'weiss', 0.3, wo=N, knochen=kn)
        for y in range(-2, 3):
            for z in range(-1, 2):
                quader((0.6, y * 2.3, z * 2.6), (0.3, 2.0, 2.3), 'graphit', 0.05, wo=N, knochen=kn, schicht='klein')
        if an():
            quader((0.62, 0, -4.05), (0.24, 11.0, 0.45), 'licht', 0, wo=N, knochen=kn, schicht='licht')
            quader((0.62, 0, 4.05), (0.24, 11.0, 0.45), 'licht', 0, wo=N, knochen=kn, schicht='licht')
        for y in (-3, 3):
            walze(N @ Vector((-0.4, y, 0)), W @ Vector((0, 0, -0.6 + abs(y) * 0.4)), 0.42, 'stahl', seiten=6, knochen=kn, schicht='klein')
    # Eingang vorn mit Treppe
    W = Matrix.Translation(TURM)
    quader((28.6, 0, 6.0), (5.4, 13.0, 9.4), 'weiss', 0.45, wo=W)
    quader((29.6, 0, 11.0), (7.0, 14.4, 1.0), 'graphit', 0.2, wo=W)
    quader((31.3, 0, 5.6), (0.5, 7.4, 6.6), 'schwarz', 0.05, wo=W, schicht='klein')
    quader((31.6, 0, 5.6), (0.2, 0.35, 6.4), 'licht' if an() else 'schwarz', 0, wo=W, schicht='licht' if an() else 'klein')
    for v in (1, -1):
        quader((31.5, v * 4.2, 5.8), (0.4, 0.6, 7.2), 'licht' if an() else 'schwarz', 0, wo=W, schicht='licht' if an() else 'klein')
        quader((31.6, v * 5.8, 5.6), (0.5, 1.4, 6.0), 'team', 0.1, wo=W)
        schlauch([W @ Vector(p) for p in ((31.6, v * 5.0, 4.6), (32.0, v * 5.0, 5.6), (36.0, v * 5.0, 3.8), (39.6, v * 5.0, 1.8), (39.8, v * 5.0, 0.4))], 0.2, 'gelb', seiten=6, unterteilt=3, schicht='klein')
    for i in range(5):
        quader((33.4 + i * 1.4, 0, 2.2 - i * 0.45), (1.6, 9.2, 0.6), 'stahl', 0.06, wo=W, schicht='klein')


def schuessel():
    """Funkanlage vorn links: grosse Schuessel auf drehbarem Bock."""
    M = lage((37.5, -46.5, 0))
    drehteil([(11.6, 0.2), (11.6, 1.6), (10.8, 2.2), (0, 2.2)], 'weiss', wo=M, seiten=8, fase=0.25)
    drehteil([(8.2, 2.1), (8.2, 3.4), (6.6, 4.2), (0, 4.2)], 'graphit', wo=M, seiten=24)
    bolzen([(7.5 * math.cos(q), 7.5 * math.sin(q), 3.9) for q in (math.tau * i / 16 for i in range(16))], 0.3, wo=M)
    if an():
        reifen(9.5, 0.3, 'licht', wo=M @ Matrix.Translation((0, 0, 2.4)), seiten=32, rund=5, schicht='licht')
    T = M @ lage((0, 0, 4.0), 35)
    for v in (1, -1):
        zug([((0, v * 3.4, 0), 2.4, 0.7), ((0, v * 3.2, 4.0), 1.7, 0.6), ((0, v * 3.0, 8.2), 1.2, 0.5)], 'hell', seiten=8, eck=0.5, quer=(1, 0, 0), wo=T)
        walze(T @ Vector((0, v * 2.2, 7.6)), T @ Vector((0, v * 4.0, 7.6)), 1.3, 'graphit', seiten=14)
    D = T @ Matrix.Translation((0, 0, 7.6)) @ Matrix.Rotation(math.radians(42 if an() else 98), 4, 'Y')
    P = [(r, 1.6 + r * r / 26.0) for r in (0.4, 3, 5.5, 8, 10.2)]
    drehteil(P + [(r, z - 0.55) for r, z in reversed(P)] + [P[0]], 'weiss', wo=D, seiten=32)
    reifen(10.2, 0.34, 'team', wo=D @ Matrix.Translation((0, 0, P[-1][1] - 0.2)), seiten=32, rund=6)
    for i in range(12):
        zug([((r, 0, z + 0.05), 0.12, 0.10) for r, z in P], 'graphit', seiten=4, quer=(0, 1, 0), wo=D @ lage(dreh=i * 30), schicht='klein')
        zug([((r, 0, z - 0.9), 0.22, 0.45) for r, z in P[:4]], 'stahl', seiten=4, quer=(0, 1, 0), wo=D @ lage(dreh=i * 30 + 15), schicht='klein')
    drehteil([(2.6, -1.8), (2.6, 1.0), (1.8, 1.8), (0, 1.8)], 'graphit', wo=D, seiten=14)
    for i in range(3):
        a = math.radians(i * 120)
        walze(D @ Vector((7.0 * math.cos(a), 7.0 * math.sin(a), 3.4)), D @ Vector((0.5 * math.cos(a), 0.5 * math.sin(a), 10.8)), 0.2, 'stahl', seiten=6, schicht='klein')
    drehteil([(0.6, 9.4), (1.3, 10.2), (1.3, 11.6), (0, 12.2)], 'hell', wo=D, seiten=12, schicht='klein')
    if an():
        kugel((0, 0, 9.4), 0.75, 'licht', 12, 8, wo=D, schicht='licht')
    schlauch([M @ Vector(p) for p in ((-7.8, 3, 3.0), (-11, 4.6, 1.8), (-14.6, 7.6, 0.8), (-18.4, 11.4, 1.0))], 0.6, 'schwarz', seiten=8, unterteilt=4, schicht='klein')


def ausruestung():
    # Rechnerreihe hinter dem Turm (Seite -y) und Kuehler
    for i in range(6):
        W = lage((-43 + i * 7.4, -57.0, 0))
        quader((0, 0, 4.8), (6.2, 5.0, 8.8), 'graphit' if i % 2 else 'weiss', 0.35, wo=W)
        for z in range(5):
            quader((0, 2.6, 2.0 + z * 1.4), (4.8, 0.2, 0.5), 'licht' if an() and (z + i) % 3 else 'schwarz', 0, wo=W, schicht='licht' if an() and (z + i) % 3 else 'klein')
        quader((0, 0, 9.5), (4.6, 3.6, 0.8), 'stahl+gitter', 0.1, wo=W, schicht='klein')
    # Vorplatz: Landefeld fuer Drohnen mit zwei Drohnen
    M = lage((37.0, -4.0, 0))
    drehteil([(10.4, 0.2), (10.4, 1.0), (9.8, 1.4), (0, 1.4)], 'hell', wo=M, seiten=8, fase=0.2)
    drehteil([(8.4, 1.35), (8.4, 1.6), (0, 1.6)], 'graphit', wo=M, seiten=32)
    if an():
        reifen(7.4, 0.26, 'licht', wo=M @ Matrix.Translation((0, 0, 1.6)), seiten=36, rund=5, schicht='licht')
        for i in range(3):
            quader((4.6, 0, 1.68), (3.2, 0.5, 0.14), 'licht', 0, wo=M @ lage(dreh=i * 120 + 30), schicht='licht')
    for x, y, a in ((-1.6, 1.2, 20),):
        W = M @ lage((x, y, 1.6), a)
        zug([((-3.0, 0, 1.7), 0.9, 0.5), ((-1.4, 0, 1.9), 1.7, 0.95), ((1.4, 0, 1.9), 1.6, 0.95), ((3.0, 0, 1.5), 0.7, 0.4)], 'weiss', seiten=10, eck=0.6, quer=(0, 1, 0), wo=W)
        if an():
            quader((2.5, 0, 1.75), (1.0, 1.2, 0.3), 'licht', 0, wo=W, schicht='licht')
        for vx in (1, -1):
            for vy in (1, -1):
                walze(W @ Vector((vx * 1.2, vy * 1.2, 2.0)), W @ Vector((vx * 3.0, vy * 3.4, 2.4)), 0.28, 'graphit', seiten=6, schicht='klein')
                reifen(1.7, 0.2, 'hell', wo=W @ Matrix.Translation((vx * 3.0, vy * 3.4, 2.5)), seiten=20, rund=5, schicht='klein')
                quader((vx * 3.0, vy * 3.4, 2.6), (3.1, 0.24, 0.08), 'stahl', 0, wo=W, schicht='klein')
                walze(W @ Vector((vx * 1.6, vy * 1.2, 1.4)), W @ Vector((vx * 2.0, vy * 1.7, 0.0)), 0.16, 'stahl', seiten=5, schicht='klein')
    # Tanks und Kisten zwischen Halle und Wall (Seite +y)
    for i in range(3):
        a = Vector((-38 + i * 12.5, 57.0, 3.2))
        walze(a, a + Vector((10.0, 0, 0)), 2.3, 'weiss' if i != 1 else 'hell', seiten=20)
        for q in (0, 10.0):
            kugel(tuple(a + Vector((q, 0, 0))), 2.28, 'hell', 16, 8, schicht='klein')
        for q in (2.0, 8.0):
            quader(tuple(a + Vector((q, 0, -1.9))), (0.9, 4.4, 2.6), 'graphit', 0.1, schicht='klein')
        walze(a + Vector((4.4, 0, 0)), a + Vector((5.6, 0, 0)), 2.38, 'gelb+warn', seiten=20, schicht='klein')
        schlauch([a + Vector(p) for p in ((5, 0, 2.2), (5, -0.6, 3.6), (5, -2.6, 3.8), (5, -4.4, 3.2))], 0.4, 'kupfer', seiten=6, unterteilt=4, schicht='klein')
    for x, y, g, a in ((14, 57.5, 4.4, 8), (19.5, 57, 3.6, -14), (16.6, 57.4, 3.0, 30), (28, 56.6, 4.0, 4), (33, 58, 3.2, 21), (12, 8.0, 4.0, 12), (17.5, 9.5, 3.2, -20)):
        z = 0.3 + (4.4 if x == 16.6 else 0)
        W = lage((x, y, z), a)
        quader((0, 0, g / 2), (g * 1.25, g, g), 'graphit' if g < 3.5 else 'hell', 0.25, wo=W)
        for v in (-0.32, 0.32):
            quader((v * g * 1.25, 0, g / 2), (0.4, g * 1.05, g * 1.05), 'stahl', 0.05, wo=W, schicht='klein')
    # Flutlichtmast
    for x, y, a in ((-48, 54.5, -45), (-48, -50, 45)):
        W = lage((x, y, 0.3), a)
        for vx in (1, -1):
            for vy in (1, -1):
                walze(W @ Vector((vx * 1.5, vy * 1.5, 0)), W @ Vector((vx * 0.6, vy * 0.6, 24 if an() else 13)), 0.22, 'stahl', seiten=5, schicht='klein')
        for i in range(6 if an() else 3):
            z = 2 + i * 3.8
            b = 1.5 - 0.9 * z / 24
            for q in range(4):
                P = [Vector((b, b, z)), Vector((-b, b, z)), Vector((-b, -b, z)), Vector((b, -b, z))]
                walze(W @ P[q], W @ (P[(q + 1) % 4] + Vector((0, 0, 3.4))), 0.13, 'stahl', seiten=4, schicht='klein')
        if an():
            quader((0.6, 0, 24.6), (1.0, 7.0, 2.6), 'graphit', 0.15, wo=W)
            for y2 in (-2.3, 0, 2.3):
                quader((1.2, y2, 24.6), (0.3, 1.7, 1.7), 'licht', 0, wo=W, schicht='licht')


def baue(schaden, schnee):
    k.neu(schaden, schnee)
    basis()
    halle()
    turm()
    schuessel()
    ausruestung()
    if schaden == 2:
        k.truemmer((8, 50, -30, 18), 40, 0.4, gross=3.6)
        k.truemmer((-44, 0, 22, 47), 14, 0.4, seed=5, gross=2.4)
        k.truemmer((-32, 4, -38, -2), 26, 34.6, seed=8, gross=3.0)
    for n, p in dict(SMOKE01=(-14, 2, 26), SMOKE02=(-20, 34, 24), SMOKE03=(-30, -34, 34), FIRE01=(14, -34, 6), FIRE02=(-19, 36, 14), SPARK01=(6, 48, 14), SPARK02=(-10, -16, 38)).items():
        knochen(n, p)


def dreh_animation(bilder=241):
    def q(i):
        h = math.tau * i / (bilder - 1) / 2
        return (0, 0, math.sin(h), math.cos(h))
    return bilder, [('RADAR', k.w.ANIM_CHANNEL_Q, [q(i) for i in range(bilder)])]


if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:]
    if arg[1] == 'tor':
        os.makedirs(arg[0], exist_ok=True)
        k.neu()
        tor()
        k.schreibe('JGMZENT', arg[0], 'JGMZENT', None, int(arg[2]) if len(arg) > 2 else 512, int(arg[3]) if len(arg) > 3 else 32, tor_animation())
    else:
        k.haupt('JGMZEN', baue, dreh_animation, dict(abstand=270, winkel=45, neig=38, hoehe=12))
