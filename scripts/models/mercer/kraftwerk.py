"""Kraftwerk (Reaktor) von General Mercer: vorn der Fusionsring mit Energiesaeule, dahinter zwei Kuehltuerme.

  blender -b --factory-startup -P kraftwerk.py -- <Ordner> <Zustand 0|1|2> <Schnee 0|1> [groesse] [proben] [schaubild.png]

Modelle JGMREA, JGMREAD, JGMREAE, mit Schnee ein S dahinter. Grundflaeche 45 x 61, sichtbar sind im Spiel vor allem die Seiten +x und -y.
Die Steuerstaebe (Schichten zusatz, zusatzlicht) zeigt das Spiel erst nach dem Ausbau.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
from baukasten import Matrix, Vector, bolzen, drehteil, knochen, kugel, lage, quader, reifen, schlauch, walze, zug  # noqa: E402

RING = Vector((3.5, -11.0, 0))      # Mitte des Fusionsrings
R0, Z0 = 9.0, 8.2                   # Radius und Hoehe des Plasmas
TUERME = ((-10.0, 16.5, 9.6, 33.0), (11.2, 19.5, 7.6, 25.0))


def an():
    return k.ZUSTAND['schaden'] < 2


def basis():
    quader((0, 0, 0.45), (45, 61, 0.9), 'beton', 0.3)
    k.platten(-20.5, 20.5, -28.5, 28.5, 1.05, 6, 8, lambda i, j: 'graphit' if (i * 3 + j * 5) % 7 else 'stahl+gitter', 0.5, 0.3, schicht='klein')
    for v in (1, -1):
        for i in range(8):
            quader((v * 21.6, -26.6 + i * 7.6, 1.2), (1.5, 7.0, 1.5), 'gelb+warn' if i % 4 == 1 else 'hell', 0.2)
        for i in range(5):
            quader((-17.3 + i * 8.65, v * 29.6, 1.2), (8.0, 1.5, 1.5), 'gelb+warn' if i % 4 == 2 else 'hell', 0.2)
    for x, y in ((21.6, -29.6), (21.6, 29.6), (-21.6, -29.6), (-21.6, 29.6), (21.6, 0), (0, -29.6)):
        drehteil([(1.25, 0.5), (1.25, 3.2), (0.9, 3.7), (0, 3.7)], 'graphit', wo=lage((x, y, 0)), seiten=8)
        walze((x, y, 3.6), (x, y, 5.6), 0.28, 'stahl', seiten=6, schicht='klein')
        if an():
            kugel((x, y, 5.9), 0.5, 'licht', 10, 6, schicht='licht')


def fusionsring():
    M = Matrix.Translation(RING)
    drehteil([(13.4, 0.9), (13.4, 3.0), (12.6, 3.9), (0, 3.9)], 'weiss', wo=M, seiten=36)
    drehteil([(13.5, 1.5), (13.5, 2.5)], 'team', wo=M, seiten=36, zu=False)
    bolzen([(12.1 * math.cos(q), 12.1 * math.sin(q), 4.0) for q in (math.tau * i / 24 for i in range(24))], 0.26, wo=M)
    drehteil([(8.0, 3.8), (8.0, 4.4), (0, 4.4)], 'graphit', wo=M, seiten=30)
    # Plasma im offenen Ring, darueber sechs Panzerschalen; an jeder Luecke zwei Kupferspulen
    if an():
        reifen(R0, 2.35, 'plasma', wo=M @ Matrix.Translation((0, 0, Z0)), seiten=42, rund=12)
    else:
        reifen(R0, 1.5, 'schwarz', wo=M @ Matrix.Translation((0, 0, Z0)), seiten=30, rund=8)
    aussen = [(R0 + 3.6 * math.cos(q), Z0 + 3.5 * math.sin(q)) for q in (math.radians(22.5 + 45 * j) for j in range(9))]
    for i in range(6):
        weg = not an() and i in (4, 5)
        if not weg:
            drehteil(aussen, 'weiss', wo=M, seiten=5, a0=i * 60 + 11, a1=i * 60 + 49, fase=0.18)
            W = M @ lage(dreh=i * 60 + 30)
            quader((R0 + 3.55, 0, Z0), (0.7, 4.6, 2.2), 'team' if i % 2 else 'graphit', 0.12, wo=W)
            for y in (-1.5, 1.5):
                quader((R0, y, Z0 + 3.5), (4.4, 0.8, 0.5), 'graphit', 0.08, wo=W, schicht='klein')
            bolzen([(R0 + x, y, Z0 + 3.4) for x in (-0.9, 0.9) for y in (-3.2, 3.2)], 0.24, wo=W)
        for v in (-8.5, 8.5):
            W = M @ lage(dreh=i * 60 + v) @ Matrix.Translation((R0, 0, Z0)) @ Matrix.Rotation(math.radians(90), 4, 'X')
            reifen(3.35, 0.62, 'kupfer' if v > 0 else 'stahl', wo=W, seiten=20, rund=6, schicht='klein')
        W = M @ lage(dreh=i * 60 + 30)          # Beine
        for y in (-2.3, 2.3):
            walze(W @ Vector((R0 + 1.4, y, 3.8)), W @ Vector((R0 + 1.0, y, Z0 - 2.6)), 0.62, 'stahl', seiten=8, schicht='klein')
        schlauch([W @ Vector(p) for p in ((R0 - 3.2, 1.2, Z0 - 0.6), (R0 - 4.6, 1.2, Z0 - 1.6), (R0 - 5.0, 0.8, 5.2), (3.4, 0.4, 4.7))], 0.36, 'schwarz' if i % 2 else 'kupfer', seiten=6, unterteilt=3, schicht='klein')
    # Mittelsaeule mit offener Energiesaeule zwischen zwei Polen
    drehteil([(3.9, 4.3), (3.9, 6.0), (3.0, 7.2), (3.0, 11.4), (3.9, 12.4), (3.9, 13.6), (2.4, 14.6), (0, 14.6)], 'weiss', wo=M, seiten=24)
    for z in (8.2, 9.3, 10.4):
        reifen(3.05, 0.34, 'graphit', wo=M @ Matrix.Translation((0, 0, z)), seiten=22, rund=6, schicht='klein')
    oben = 26.0
    if an():
        drehteil([(1.05, 14.4), (0.7, 17.0), (0.6, 20.0), (0.7, 23.0), (1.05, 25.6)], 'licht', wo=M, seiten=14, schicht='licht')
        drehteil([(3.7, 25.8), (4.4, 26.5), (4.4, 28.0), (3.2, 29.4), (1.2, 30.0), (0, 30.0)], 'weiss', wo=M, seiten=24)
        drehteil([(0, 25.2), (1.8, 25.2), (3.7, 25.8)], 'graphit', wo=M, seiten=24, zu=False)
        drehteil([(4.5, 26.8), (4.5, 27.6)], 'team', wo=M, seiten=24, zu=False)
        walze(M @ Vector((0, 0, 29.8)), M @ Vector((0, 0, 35.0)), 0.28, 'stahl', 0.08, 6, schicht='klein')
        kugel(tuple(M @ Vector((0, 0, 35.0))), 0.45, 'licht', 10, 6, schicht='licht')
        knochen('RING01', RING + Vector((0, 0, 20.0)))
        W = M @ Matrix.Translation((0, 0, 20.0))
        drehteil([(3.0, -0.55), (4.0, -0.55), (4.2, 0), (4.0, 0.55), (3.0, 0.55), (3.0, -0.55)], 'hell', wo=W, seiten=32, knochen='RING01', schicht='klein')
        for i in range(4):
            quader((3.6, 0, 0), (1.7, 1.5, 1.9), 'graphit', 0.15, wo=W @ lage(dreh=i * 90), knochen='RING01', schicht='klein')
            quader((4.48, 0, 0), (0.12, 0.8, 0.9), 'licht', 0, wo=W @ lage(dreh=i * 90), knochen='RING01', schicht='licht')
    for i in range(3):                          # gebogene Arme halten den oberen Pol
        bis = 1.0 if an() else (0.75, 0.35, 0.55)[i]
        W = M @ lage(dreh=i * 120 + 15)
        P = [(13.0, 3.2), (14.6, 13.0), (12.6, 23.5), (3.8, 27.4)]
        S = []
        for j in range(13):
            t = bis * j / 12
            c = ((1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3)
            x, z = (sum(q * p[e] for q, p in zip(c, P)) for e in (0, 1))
            S.append(((x, 0, z), 1.45 - 0.75 * t, 0.95 - 0.35 * t))
        zug(S, 'graphit', seiten=8, eck=0.55, quer=(0, 1, 0), wo=W)
        n = len(S)
        for a, b in ((0, 5), (5, 9), (9, 12)):       # weisse Schalen aussen
            Q = [((p[0] * 1.0 + 0.75, 0, p[2] + 0.12), br * 1.22, d * 0.55) for p, br, d in S[a:min(b + 1, n)]]
            Q[0] = ((Q[0][0][0], 0, Q[0][0][2] + 0.25), *Q[0][1:])
            zug(Q, 'weiss', seiten=8, eck=0.6, quer=(0, 1, 0), wo=W)
        if an():
            zug([((p[0] - d * 1.02, 0, p[2]), 0.3, 0.16) for p, br, d in S[2:11]], 'licht', seiten=6, quer=(0, 1, 0), wo=W, schicht='licht')
        quader((13.0, 0, 3.6), (4.2, 4.6, 2.2), 'hell', 0.35, wo=W)
        bolzen([(x, y, 4.8) for x in (11.6, 14.4) for y in (-1.8, 1.8)], 0.28, wo=W)
    # Steuerstaebe: erst nach dem Ausbau zu sehen
    for i in range(6):
        W = M @ lage(dreh=i * 60 + 30) @ Matrix.Translation((R0, 0, 0))
        drehteil([(1.25, Z0 + 3.3), (1.25, Z0 + 4.6), (0.85, Z0 + 5.0), (0.85, 19.0), (1.15, 19.4), (1.15, 20.6), (0, 21.0)], 'stahl', wo=W, seiten=12, schicht='zusatz', knochen='STAEBE')
        for z in (14.2, 16.0, 17.8):
            drehteil([(0.95, z), (0.95, z + 0.9)], 'licht' if an() else 'schwarz', wo=W, seiten=12, zu=False, schicht='zusatzlicht' if an() else 'zusatz', knochen='STAEBE')


def turm(x, y, r, h, nr):
    """Kuehlturm mit Taille, Stuetzen, Rippen und offener Krone."""
    M = lage((x, y, 0))
    unten, zt, c = 5.2, h * 0.72, h * 0.62
    a = r / math.sqrt(1 + ((unten - zt) / c) ** 2)
    rad = lambda z: a * math.sqrt(1 + ((z - zt) / c) ** 2)
    drehteil([(r + 1.4, 0.9), (r + 1.4, 1.9), (r + 0.5, 2.3), (0, 2.3)], 'beton', wo=M, seiten=28)
    drehteil([(r * 0.86, 2.2), (r * 0.80, unten + 0.5), (0, unten + 0.5)], 'graphit', wo=M, seiten=24)
    n = 14
    for i in range(n):
        q0, q1, q2 = (math.tau * (i + e) / n for e in (0, 0.5, 1))
        for p, q in ((q0, q1), (q2, q1)):
            walze(M @ Vector((r * 1.06 * math.cos(p), r * 1.06 * math.sin(p), 2.2)), M @ Vector((rad(unten) * math.cos(q), rad(unten) * math.sin(q), unten + 0.2)), 0.34, 'hell', seiten=6, schicht='klein')
    kaputt = not an() and nr == 0
    mitte = h * 0.55 if kaputt else h
    Z = [unten + (mitte - unten) * i / 9 for i in range(10)]
    wand = 0.8
    drehteil([(rad(z), z) for z in Z] + [(rad(z) - wand, z) for z in reversed(Z)] + [(rad(unten), unten)], 'weiss', wo=M, seiten=40)
    if kaputt:                                  # Krone weggebrochen: Reste unterschiedlich hoch
        for i, e in enumerate((0.95, 0.80, 0.62, 0.70, 0.90)):
            Q = [mitte + (h * e - mitte) * j / 4 for j in range(5)]
            drehteil([(rad(z), z) for z in Q] + [(rad(z) - wand, z) for z in reversed(Q)] + [(rad(Q[0]), Q[0])], 'weiss', wo=M, seiten=5, a0=i * 47 + 80, a1=i * 47 + 126)
    else:
        drehteil([(rad(h) + 0.55, h - 1.0), (rad(h) + 0.55, h + 0.35), (rad(h) - 1.0, h + 0.35), (rad(h) - 1.0, h - 1.0), (rad(h) + 0.55, h - 1.0)], 'graphit', wo=M, seiten=40)
        z0, z1 = h * 0.80, h * 0.87
        drehteil([(rad(z0) + 0.12, z0), (rad(z1) + 0.12, z1)], 'team', wo=M, seiten=40, zu=False)
        drehteil([(rad(h * 0.9) - 1.0, h - 2.4), (0, h - 2.4)], 'schwarz', wo=M, seiten=24, zu=False)
        if an():
            reifen(rad(h) - 1.15, 0.24, 'licht', wo=M @ Matrix.Translation((0, 0, h - 1.5)), seiten=36, rund=5, schicht='licht')
    z1 = mitte if kaputt else h * 0.79
    for i in range(12):
        W = M @ lage(dreh=i * 30)
        Q = [unten + 0.4 + (z1 - unten - 0.4) * j / 6 for j in range(7)]
        zug([((rad(z) + 0.1, 0, z), 0.42, 0.3) for z in Q], 'hell', seiten=6, eck=0.5, quer=(0, 1, 0), wo=W, schicht='klein')
    reifen(rad(h * 0.5) + 0.35, 0.34, 'stahl', wo=M @ Matrix.Translation((0, 0, h * 0.5)), seiten=36, rund=6, schicht='klein')
    # Leiter an der Sichtseite
    W = M @ lage(dreh=-38)
    for v in (-0.6, 0.6):
        zug([((rad(z) + 0.9, v, z), 0.11, 0.11) for z in [2.4 + (z1 - 2.4) * j / 6 for j in range(7)]], 'stahl', seiten=4, quer=(0, 1, 0), wo=W, schicht='klein')
    for i in range(int((z1 - 3) / 1.1)):
        z = 3 + i * 1.1
        quader((rad(max(z, unten)) + 0.9, 0, z), (0.14, 1.2, 0.14), 'stahl', 0, wo=W, schicht='klein')


def ausruestung():
    # Drei Umspanner links mit Isolatoren und Leitungen
    for i in range(3):
        W = lage((-15.6, -24.2 + i * 8.6, 0))
        quader((0, 0, 3.6), (6.8, 6.2, 4.6), 'hell' if i != 1 else 'weiss', 0.4, wo=W)
        for j in range(5):
            quader((3.65, -2.3 + j * 1.15, 3.6), (0.7, 0.35, 3.8), 'graphit', 0.05, wo=W, schicht='klein')
            quader((-1.6 + j * 1.15 - 0.7, -3.35, 3.6), (0.35, 0.7, 3.8), 'graphit', 0.05, wo=W, schicht='klein')
        for y in (-1.9, 0, 1.9):
            m = W @ Matrix.Translation((-0.4, y, 5.9))
            drehteil([(0.45, 0), (0.45, 0.4), (0.85, 0.6), (0.45, 0.8), (0.45, 1.2), (0.85, 1.4), (0.45, 1.6), (0.45, 2.0), (0.8, 2.2), (0.4, 2.4), (0.4, 2.9), (0, 3.0)], 'kupfer', wo=m, seiten=10, schicht='klein')
            if an():
                kugel((0, 0, 3.2), 0.38, 'licht', 8, 6, wo=m, schicht='licht')
        quader((0.6, 0, 6.1), (1.4, 4.4, 0.4), 'team', 0.08, wo=W)
        schlauch([W @ Vector(p) for p in ((3.4, 1.0, 5.4), (5.4, 1.0, 6.2), (6.4, 1.0, 5.0), (7.2, 1.0, 3.6))], 0.42, 'schwarz', seiten=6, unterteilt=4, schicht='klein')
    # Dicke Rohre vom Ring zu den Tuermen
    for P, r, art in ((((-6.0, -2.4, 3.2), (-8.6, 1.4, 4.4), (-9.6, 4.6, 4.2), (-10.0, 8.0, 3.6)), 1.15, 'rohr'), (((-2.6, 1.6, 3.0), (-3.6, 5.0, 4.0), (-4.6, 7.2, 3.8), (-5.4, 9.6, 3.4)), 0.8, 'kupfer'),
                      (((9.4, 1.0, 3.0), (10.6, 4.6, 4.4), (11.0, 7.8, 4.4), (11.2, 12.6, 3.6)), 1.15, 'rohr'), (((12.8, -0.8, 3.0), (14.4, 3.4, 3.6), (15.0, 7.0, 3.4), (14.6, 13.0, 3.2)), 0.7, 'kupfer')):
        schlauch(P, r, art, seiten=10, unterteilt=4)
        for p in (P[1], P[2]):
            a = Vector(p)
            t = (Vector(P[2]) - Vector(P[1])).normalized()
            walze(a - t * 0.45, a + t * 0.45, r * 1.32, 'graphit', seiten=12, schicht='klein')
    # Schaltwarte mit leuchtendem Fenster zwischen den Tuermen und dem Ring, rechts vorn
    W = lage((18.2, 6.0, 0))
    quader((0, 0, 3.4), (4.6, 8.4, 4.8), 'weiss', 0.4, wo=W)
    quader((0, 0, 6.1), (5.4, 9.2, 0.7), 'graphit', 0.12, wo=W)
    if an():
        quader((2.34, 0, 4.3), (0.14, 6.4, 1.1), 'licht', 0, wo=W, schicht='licht')
    for y in (-2.1, 0, 2.1):
        quader((2.42, y, 4.3), (0.2, 0.25, 1.4), 'graphit', 0, wo=W, schicht='klein')
    quader((-0.4, 2.2, 7.0), (2.2, 2.6, 1.3), 'hell', 0.15, wo=W)
    walze(W @ Vector((0.6, -3.2, 6.4)), W @ Vector((0.6, -3.2, 13.0)), 0.18, 'stahl', 0.08, 6, schicht='klein')
    # Kondensatoren vorn rechts, Rohrgelaender und Treppe
    for i in range(3):
        m = lage((18.0, -25.4 + i * 3.2, 0.9))
        drehteil([(1.35, 0), (1.35, 4.6), (1.05, 5.1), (0.6, 5.2), (0.6, 5.8), (0, 5.8)], 'weiss', wo=m, seiten=16)
        for z in (1.2, 3.2):
            drehteil([(1.42, z), (1.42, z + 0.42)], 'licht' if an() else 'schwarz', wo=m, seiten=16, zu=False, schicht='licht' if an() else 'klein')
    schlauch([(18, -25.4, 6.6), (18.3, -23.8, 7.5), (18, -22.2, 6.6)], 0.24, 'kupfer', seiten=6, unterteilt=4, schicht='klein')
    schlauch([(18, -22.2, 6.6), (18.3, -20.6, 7.5), (18, -19.0, 6.6)], 0.24, 'kupfer', seiten=6, unterteilt=4, schicht='klein')
    for i in range(3):
        quader((5.0, -25.2 - i * 0.9, 3.2 - i * 0.85), (5.4, 1.0, 0.45), 'stahl', 0.05, schicht='klein')
    for v in (2.2, 7.8):
        schlauch([(v, -24.2, 3.8), (v, -24.4, 6.2), (v, -26.4, 5.2), (v, -28.0, 3.4), (v, -28.0, 1.2)], 0.16, 'gelb', seiten=6, unterteilt=3, schicht='klein')


def baue(schaden, schnee):
    k.neu(schaden, schnee)
    knochen('STAEBE', (0, 0, 0))        # eigener Knochen, zuerst (Nummer 1): am Hauptknochen blendet das Spiel sonst alles mit aus
    basis()
    fusionsring()
    for i, t in enumerate(TUERME):
        turm(*t, i)
    ausruestung()
    if schaden == 2:
        k.truemmer((-19, 19, -27, 27), 34, 1.4, gross=2.4)
    for n, p in dict(DAMPF01=(TUERME[0][0], TUERME[0][1], 33), DAMPF02=(TUERME[1][0], TUERME[1][1], 25), SMOKE01=(-10, 14, 24), SMOKE02=(12, -14, 11), SMOKE03=(-15, -20, 7),
                     FIRE01=(-4, 8, 5), FIRE02=(10, -20, 5), SPARK01=(-15, -15, 9), SPARK02=(3.5, -11, 15)).items():
        knochen(n, p)


def dreh_animation(bilder=121):
    def q(i, runden):
        h = math.tau * runden * i / (bilder - 1) / 2
        return (0, 0, math.sin(h), math.cos(h))
    return bilder, [('RING01', k.w.ANIM_CHANNEL_Q, [q(i, 1) for i in range(bilder)])]


if __name__ == '__main__':
    k.haupt('JGMREA', baue, dreh_animation, dict(abstand=125, winkel=-45, neig=38, hoehe=12))
