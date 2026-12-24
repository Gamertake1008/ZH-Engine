"""Titanwerft von General Mercer (zweite Waffenfabrik, schwere Panzer): offene Montagehalle mit fahrendem Portalkran, Hochofen mit
drei Winderhitzern und Schraegaufzug, Gusswerk mit Bandfoerderer, Reparaturplatz mit zwei Roboterarmen.

  blender -b --factory-startup -P schwerfabrik.py -- <Ordner> <Zustand 0|1|2> <Schnee 0|1> [groesse] [proben] [schaubild.png]
  blender -b --factory-startup -P schwerfabrik.py -- <Ordner> tor|kran|warnlicht [groesse] [proben] [schaubild.png]

Modelle JGMSWF, JGMSWFD, JGMSWFE, mit Schnee ein S dahinter; dazu JGMSWFT (Tor), JGMSWFK (Portalkran und Roboterarme) und JGMSWFW
(gelbes Warnlicht). Ausfahrt, Reparaturplatz und Knochen DOCK... liegen genau wie bei der ersten Waffenfabrik (waffenfabrik.py):
Fahrzeuge entstehen bei (-10, -31) und fahren nach +x hinaus; die Fahrbahn und der Platz bleiben frei und flach.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import teile  # noqa: E402
import waffenfabrik as wf  # noqa: E402
from baukasten import Matrix, Vector, drehteil, knochen, lage, quader, reifen, schlauch, walze  # noqa: E402
from detail import Satz, auf, hin  # noqa: E402
from teile import an, lampe, leuchte, prisma  # noqa: E402

X0, X1 = -50.0, 34.0                  # Halle von, bis
YM, HB, HW = -31.0, 26.0, 27.0        # Mitte, halbe Breite, Hoehe der Mauern
TOR_X, TOR_B, TOR_H = 32.6, 39.0, 30.0
SCHIENE = HW + 3.4                     # Oberkante der Kranschienen
OFEN = Vector((-30.0, 23.0, 0))
PLATZ = wf.PLATZ


def frei(x, y):
    return x > 20 and (abs(y - YM) < 20 or abs(y - PLATZ.y) < 15)


def basis():
    quader((0, 0, 0.12), (106, 122, 0.24), 'beton', 0)
    k.platten(-52, 52, -60, 60, 0.24, 8, 9, 'beton', 0.24, 0.45, frei=frei, schicht='klein')
    k.platten(-48, 52.4, YM - 19, YM + 19, 0.24, 8, 4, 'graphit', 0.2, 0.4, schicht='klein')
    for v in (1, -1):
        for i in range(3):
            quader((38.4 + i * 5.4, YM + v * 19.4, 0.36), (5.0, 1.1, 0.24), 'gelb+warn', 0, schicht='klein')
            leuchte((38.4 + i * 5.4, YM + v * 20.7, 0.42), (2.4, 0.5, 0.2))
        for i in range(9):                                    # Bodenlichter in der Halle, man sieht sie von oben
            leuchte((-44 + i * 9.0, YM + v * 16.6, 0.5), (5.6, 0.7, 0.2))
    for i in range(3):
        for v in (1, -1):
            quader((0, 0, 0), (6.0, 1.1, 0.12), 'hell', 0, wo=lage((38.5 + i * 5, YM + v * 2.0, 0.40), -v * 42), schicht='klein')
    k.platten(25, 52.4, 3.2, 29.2, 0.24, 4, 4, 'stahl+gitter', 0.2, 0.4, schicht='klein')
    for v in (1, -1):
        for i in range(5):
            quader((27.6 + i * 5.4, PLATZ.y + v * 14.0, 0.36), (5.0, 1.2, 0.24), 'gelb+warn', 0, schicht='klein')
        leuchte((38.6, PLATZ.y + v * 12.6, 0.40), (24, 0.45, 0.16))
    for a in (45, -45):
        quader((0, 0, 0), (17, 0.9, 0.12), 'hell', 0, wo=lage((41, PLATZ.y, 0.4), a), schicht='klein')
    teile.mauer(52.0, 60.0, frei=lambda x, y: x > 48 and frei(x, y))
    for x, y in ((52, 60), (-52, 60), (52, -5.0), (52, 34.4), (0, 60), (-27, 60)):
        lampe(x, y, 0.3, 6.4)


def halle():
    """Zwei dicke Mauern mit Strebepfeilern und Kranschienen, dazwischen offen; nur hinten und ueber dem Tor ist ein Dach."""
    S = Satz(schicht='klein')
    n = 6
    l = (X1 - X0) / n
    for v in (1, -1):
        y = YM + v * (HB - 3.2)
        quader(((X0 + X1) / 2, y, HW / 2), (X1 - X0, 5.0, HW), 'graphit', 0.3)
        quader(((X0 + X1) / 2, y, HW + 0.6), (X1 - X0 + 1, 7.0, 1.6), 'weiss', 0.3)                       # Laufgang
        quader(((X0 + X1) / 2, y, HW + 1.9), (X1 - X0 - 1, 2.2, 1.4), 'graphit', 0.2)
        walze((X0 + 1, y, SCHIENE - 0.25), (X1 - 1, y, SCHIENE - 0.25), 0.42, 'stahl', seiten=8, schicht='klein')
        for i in range(n):
            x = X0 + (i + 0.5) * l
            for q in (1, -1):                                  # aussen und innen
                f = y + v * q * 2.6
                quader((x, f, 14.6), (l - 2.6, 0.9, 15.6), 'weiss' if (i + (q > 0)) % 2 else 'hell', 0.3)
                quader((x, f + v * q * 0.5, 9.4), (l - 5.4, 0.7, 3.6), 'team' if i % 2 else 'graphit', 0.15)
                leuchte((x, f + v * q * 0.62, 20.2), (l - 5.4, 0.4, 1.7))
                S.gitter(auf((x, f + v * q * 0.45, 14.6), (0, v * q, 0), (1, 0, 0)), l - 6.0, 4.4, 6, 'stahl')
                for a in (-1, 1):
                    S.reihe((x + a * (l / 2 - 1.9), f + v * q * 0.46, 8.2), (x + a * (l / 2 - 1.9), f + v * q * 0.46, 21.4), 6, (0, v * q, 0), 0.34)
        for i in range(n + 1):                                 # Strebepfeiler
            x = X0 + i * l
            x = min(max(x, X0 + 1.4), X1 - 1.4)
            a, b = y + v * 2.0, y + v * 6.6
            prof = [(a, 0.2), (b, 0.2), (b, 9.0), (a + v * 1.4, HW - 1.0), (a, HW - 1.0)]
            prisma(prof if v > 0 else prof[::-1], x - 1.3, x + 1.3, 'graphit', 0.25)
            quader((x, y + v * 6.4, 4.6), (3.6, 1.2, 8.6), 'hell', 0.3)
            leuchte((x, y + v * 7.05, 5.4), (0.9, 0.3, 4.6))
        for i in range(19):                                    # Gelaender am Laufgang, aussen
            S.rohr([(X0 + 1 + i * 4.55, y + v * 3.2, HW + 1.4), (X0 + 1 + i * 4.55, y + v * 3.2, HW + 4.6)], 0.16, 'gelb')
        for z in (3.0, 4.6):
            S.rohr([(X0 + 1, y + v * 3.2, HW + z), (X1 - 1, y + v * 3.2, HW + z)], 0.17, 'gelb')
        for j, x in enumerate((-41, -13, 15)):                 # Versorgung aussen am Fuss
            S.rohr([(x, y + v * 3.0, HW - 3), (x, y + v * 4.4, HW - 5), (x, y + v * 4.4, 3.0)], 0.55, 'kupfer', 8, 4)
    # Rueckwand mit Dachstueck
    quader((X0 + 1.6, YM, HW / 2), (3.2, 2 * HB - 4, HW), 'graphit', 0.3)
    for i in range(4):
        y = YM - 16.5 + i * 11
        quader((X0 - 0.2, y, 13.6), (0.9, 9.6, 17), 'weiss' if i % 2 else 'hell', 0.3)
        S.gitter(auf((X0 - 0.7, y, 12), (-1, 0, 0), (0, 1, 0)), 7.4, 8.0, 8, 'stahl')
    def dach(a, b, art):
        prof = [(YM + HB - 5.6, HW - 2.2), (YM + HB - 5.6, HW - 0.2), (YM + 9, HW + 0.8), (YM - 9, HW + 0.8), (YM - HB + 5.6, HW - 0.2), (YM - HB + 5.6, HW - 2.2)]
        prisma(prof, a, b, art, 0.25)
    if an():
        dach(X0 + 0.5, X0 + 9, 'weiss')
        dach(X0 + 9.4, X0 + 17, 'hell')
        for v in (1, -1):
            S.geblaese(hin(X0 + 9, YM + v * 8.6, HW + 0.5), 5.0, 2.4, 11, 'weiss')
            quader((X0 + 9, YM + v * 16.4, HW + 0.9), (10, 2.4, 1.2), 'team', 0.2)
    dach(X1 - 11.5, X1 - 1.0, 'weiss')
    for v in (1, -1):
        for i in range(3):
            leuchte((X1 - 8.6 + i * 2.4, YM + v * 6.0, HW + 1.0), (0.9, 8.0, 0.3))
    # Zugbaender quer ueber die offene Halle
    for x in (-19.0, 6.0):
        S.kasten(hin(x, YM, HW - 1.6), (1.6, 2 * HB - 10, 1.6), 'graphit', 0.2)
        for v in (1, -1):
            S.kasten(hin(x, YM + v * 16.6, HW - 4.6, roll=v * 40), (1.1, 1.1, 9.4), 'graphit', 0.15)
        leuchte((x, YM, HW - 0.7), (0.6, 2 * HB - 16, 0.25))
    # Drinnen am Rand: Werkbaenke, Rohlinge
    for v in (1, -1):
        for i in range(5):
            x = -42 + i * 15.0
            S.kiste(hin(x, YM + v * 17.6, 0.4), (8.0, 2.6, 3.4), ('hell', 'graphit', 'weiss')[i % 3])
            walze((x - 4, YM + v * 17.6, 4.6), (x + 4.6, YM + v * 17.6, 4.6), 0.7, 'stahl', 0.55, 12, schicht='klein')
    # Torhaus: zwei Tuerme, Sturz, Zeichen
    for v in (1, -1):
        y = YM + v * (TOR_B / 2 + 4.0)
        quader((X1 - 1.6, y, 19.0), (9.4, 8.4, 37.6), 'graphit', 0.6)
        quader((X1 + 3.3, y, 21.0), (1.0, 6.8, 27.0), 'weiss', 0.35)
        quader((X1 + 3.4, y, 4.0), (1.6, 8.0, 6.6), 'gelb+warn', 0.35)
        quader((X1 + 3.9, y, 28.6), (0.6, 4.6, 6.0), 'team', 0.15)
        leuchte((X1 + 3.95, y - v * 2.7, 18.0), (0.35, 0.8, 18.0))
        leuchte((X1 + 3.95, y + v * 1.0, 18.0), (0.35, 0.8, 9.0))
        quader((X1 - 1.6, y, 38.4), (10.6, 9.4, 1.6), 'weiss', 0.3)
        S.reihe((X1 + 3.9, y - 2.9, 34.0), (X1 + 3.9, y + 2.9, 34.0), 5, (1, 0, 0), 0.42)
        for x in (X1 - 6.5, X1 + 2.6):
            S.oese(hin(x, y, 39.2), 0.9)
        f = y + v * 4.3
        for z in (10.0, 20.0, 30.0):
            quader((X1 - 1.6, f, z), (7.4, 0.8, 8.0), 'weiss' if z != 20 else 'team', 0.25)
            S.reihe((X1 - 4.6, f + v * 0.42, z + 3.2), (X1 + 1.4, f + v * 0.42, z + 3.2), 4, (0, v, 0), 0.34)
    quader((X1 - 0.6, YM, TOR_H + 3.4), (6.4, TOR_B + 1, 5.6), 'weiss', 0.5)
    quader((X1 + 2.7, YM, TOR_H + 1.2), (0.4, TOR_B - 0.4, 1.3), 'gelb+warn', 0, schicht='klein')
    if an():
        W = auf((X1 + 2.8, YM, TOR_H + 4.0), (1, 0, 0), (0, 1, 0))
        reifen(2.1, 0.34, 'licht', wo=W, seiten=6, rund=5, schicht='licht')
        drehteil([(0, 0), (0.95, 0), (0, 0.6)], 'licht', wo=W, seiten=12, schicht='licht')
    for v in (1, -1):
        quader((X1 + 2.7, YM + v * 10.6, TOR_H + 4.0), (0.6, 12.0, 2.0), 'team', 0.12)
    S.fertig()


def hochofen():
    """Hochofen mit Ringleitung, Schraegaufzug und drei Winderhitzern: das Wahrzeichen der Werft."""
    S = Satz(schicht='klein')
    M = lage(OFEN)
    heil = k.ZUSTAND['schaden'] < 2
    h = 62.0 if heil else 34.0
    drehteil([(13.4, 0.2), (13.4, 3.4), (12.4, 4.4), (0, 4.4)], 'beton', wo=M, seiten=16, fase=0.3)
    drehteil([(8.6, 4.2), (9.2, 12.0), (0, 12.0)], 'graphit', wo=M, seiten=32)
    if an():                                                   # hier glueht das Gestell
        drehteil([(9.0, 8.4), (9.18, 9.0), (9.2, 11.4), (9.0, 12.0)], 'licht', wo=M, seiten=32, zu=False, schicht='licht')
    kurve = [(9.2, 12.0), (10.6, 15.0), (10.6, 19.0), (8.4, 33.6), (6.6, 44.0), (6.6, 47.0), (0, 47.0)] if heil else [(9.2, 12.0), (10.6, 15.0), (10.6, 19.0), (8.9, 31.0), (0, 24.0)]
    drehteil(kurve, 'weiss', wo=M, seiten=32)
    for z, r in ((15.0, 11.0), (19.4, 10.9), (26.4, 9.9), (33.6, 8.8), (44.4, 7.0)):
        if heil or z < 30:
            drehteil([(r - 0.6, z - 0.8), (r, z - 0.6), (r, z + 0.6), (r - 0.6, z + 0.8)], 'graphit', wo=M, seiten=32, zu=False)
            for i in range(16):
                a = math.tau * i / 16
                S.bolzen(auf(tuple(M @ Vector((r * math.cos(a), r * math.sin(a), z))), (math.cos(a), math.sin(a), 0), (0, 0, 1)), 0.36)
    for i in range(12):                                        # Kuehlrippen und Spielerfarbe am Schacht
        a = math.tau * i / 12
        if heil:
            W = M @ Matrix.Rotation(a, 4, 'Z') @ hin(9.75, 0, 23.0, kipp=-8.6)
            S.kasten(W, (0.9, 3.0, 5.0), 'team' if i % 3 == 0 else 'stahl', 0.15)
    reifen(12.8, 1.15, 'kupfer', wo=M @ hin(z=16.8), seiten=40, rund=10)
    for i in range(10):
        a = math.tau * (i + 0.5) / 10
        c, s = math.cos(a), math.sin(a)
        S.rohr([M @ Vector((12.8 * c, 12.8 * s, 16.0)), M @ Vector((12.4 * c, 12.4 * s, 11.6)), M @ Vector((9.0 * c, 9.0 * s, 10.0))], 0.62, 'kupfer', 8, 4)
        S.kasten(M @ Matrix.Rotation(a, 4, 'Z') @ hin(12.0, 0, 4.4), (1.5, 1.5, 11.0), 'graphit', 0.2)
    if heil:                                                   # Gichtbuehne, Glocke, vier Steigrohre
        drehteil([(6.4, 47.0), (9.6, 47.0), (9.6, 47.9), (6.0, 47.9)], 'graphit', wo=M, seiten=16)
        for i in range(16):
            a = math.tau * i / 16
            S.rohr([M @ Vector((9.3 * math.cos(a), 9.3 * math.sin(a), 47.8)), M @ Vector((9.3 * math.cos(a), 9.3 * math.sin(a), 50.4))], 0.15, 'gelb')
        for z in (49.0, 50.4):
            reifen(9.3, 0.15, 'gelb', wo=M @ hin(z=z), seiten=32, rund=5, schicht='klein')
        drehteil([(5.0, 47.8), (5.0, 50.6), (2.6, 54.4), (2.6, 56.4), (0, 56.4)], 'weiss', wo=M, seiten=24)
        if an():
            reifen(4.95, 0.35, 'licht', wo=M @ hin(z=51.0), seiten=28, rund=6, schicht='licht')
        for i in range(4):
            a = math.radians(45 + i * 90)
            c, s = math.cos(a), math.sin(a)
            S.rohr([M @ Vector((4.6 * c, 4.6 * s, 49.0)), M @ Vector((5.4 * c, 5.4 * s, 54.0)), M @ Vector((3.0 * c, 3.0 * s, 58.6)), M @ Vector((0, 0, 60.6))], 1.0, 'hell', 10, 5)
        drehteil([(1.9, 58.4), (1.9, h - 0.6), (2.4, h), (1.5, h), (1.5, h - 1.6), (0, h - 1.6)], 'graphit', wo=M, seiten=16)
        # Fallrohr zu den Winderhitzern
        S.rohr([M @ Vector((0, 1.6, 59.4)), M @ Vector((0, 9.0, 55.0)), M @ Vector((0, 15.4, 44.0)), M @ Vector((0, 16.6, 38.0))], 1.35, 'kupfer', 12, 6)
    # Schraegaufzug von +x herauf, sichtbar ueber dem Gusswerk
    if heil:
        a, b = Vector((9.0, OFEN.y, 3.0)), Vector((OFEN.x + 5.6, OFEN.y, 52.0))
        r = (b - a).normalized()
        q = r.cross(Vector((0, 1, 0))).normalized()
        if q.z < 0:
            q = -q
        for v in (1.9, -1.9):
            for o in (0.0, 2.6):
                S.rohr([a + Vector((0, v, 0)) + q * o, b + Vector((0, v, 0)) + q * o], 0.36, 'gelb' if o else 'graphit')
            for i in range(15):
                p, p2 = a.lerp(b, i / 15), a.lerp(b, (i + 1) / 15)
                S.rohr([p + Vector((0, v, 0)) + q * (2.6 * (i % 2)), p2 + Vector((0, v, 0)) + q * (2.6 * ((i + 1) % 2))], 0.18, 'graphit')
        for i in range(24):
            S.kasten(auf(tuple(a.lerp(b, (i + 0.5) / 24)), tuple(q), tuple(r)), (0.5, 3.8, 0.3), 'stahl')
        for t in (0.34, 0.72):
            W = auf(tuple(a.lerp(b, t) + q * 1.7), tuple(q), tuple(r))
            S.kasten(W, (4.4, 3.2, 2.6), 'team', 0.3)
            S.kasten(W @ hin(z=1.2), (3.6, 2.5, 0.5), 'schwarz', 0.1)
        for t in (0.42, 0.68):
            p = a.lerp(b, t)
            for v in (2.4, -2.4):
                S.rohr([p + Vector((0, v * 0.8, 0)), Vector((p.x + 1.5, p.y + v * 1.3, 0.3))], 0.45, 'graphit')
    # Winderhitzer: drei schlanke Tuerme mit Kuppeln
    for i in range(3):
        W = lage((-42.0 + i * 12.6, 48.2, 0))
        g = (43.0, 45.0, 43.0)[i] if heil or i == 0 else (43.0, 17.0, 26.0)[i]
        drehteil([(5.8, 0.2), (5.8, 3.4), (5.0, 4.2), (0, 4.2)], 'graphit', wo=W, seiten=24, fase=0.2)
        ganz = heil or i == 0
        drehteil([(4.9, 4.0), (4.9, g - 4.8)] + ([(4.6, g - 2.4), (3.4, g - 0.7), (1.4, g), (0, g)] if ganz else [(0, g - 7)]), 'weiss', wo=W, seiten=28)
        for z in (12.0, 22.0, 32.0):
            if z < g - 6:
                drehteil([(4.85, z - 0.5), (5.25, z - 0.4), (5.25, z + 0.4), (4.85, z + 0.5)], 'graphit', wo=W, seiten=28, zu=False)
        if g > 30:
            drehteil([(4.98, 26.0), (4.98, 29.6)], 'team', wo=W, seiten=28, zu=False)
            if an():
                drehteil([(5.02, 35.2), (5.1, 35.5), (5.1, 36.3), (5.02, 36.6)], 'licht', wo=W, seiten=28, zu=False, schicht='licht')
        for z in range(int(g / 2.1) - 5):
            S.kasten(W @ hin(0, 5.35, 6 + z * 2.1), (1.7, 0.2, 0.25), 'gelb')
        for v in (0.85, -0.85):
            S.rohr([W @ Vector((v, 5.35, 5)), W @ Vector((v, 5.35, max(8, g - 6)))], 0.13, 'gelb')
        S.rohr([W @ Vector((0, -4.6, 9.0)), W @ Vector((0, -7.0, 9.6)), W @ Vector((0.6, -9.4, 13.0))], 1.1, 'kupfer', 10, 4)
    if heil:
        S.rohr([(-42.0, 48.2, 42.6), (-42, 48.2, 47.4), (-36, 48.2, 48.8), (-29.4, 48.2, 48.8), (-22, 48.2, 48.8), (-16.8, 48.2, 47.4), (-16.8, 48.2, 42.6)], 1.1, 'kupfer', 10, 5)
    S.fertig()


def gusswerk():
    """Flachbau zwischen Ofen und Reparaturplatz: gluehende Bloecke laufen auf einem Rollgang zur Halle."""
    S = Satz(schicht='klein')
    quader((-1.0, 22.0, 7.4), (24.0, 36.0, 14.4), 'weiss', 0.5)
    quader((-1.0, 22.0, 1.6), (25.4, 37.4, 2.8), 'graphit', 0.3)
    quader((-1.0, 22.0, 15.0), (25.0, 37.0, 1.2), 'graphit', 0.3)
    k.platten(-12.6, 10.6, 24.6, 39.4, 15.6, 3, 2, lambda i, j: 'weiss' if (i + j) % 2 else 'hell', 0.5, 0.6, schicht='klein')
    for i in range(3):                                         # Saegezahndach mit Oberlichtern
        x = -9.0 + i * 8.0
        if an() or i != 1:
            W = lage((0, 0, 0), 90)
            prisma([(-(x + 7.2), 15.4), (-x, 15.4), (-x, 20.4)], 5.0, 23.4, 'graphit', 0.15, wo=W)
            leuchte((x - 0.15, 14.2, 18.2), (0.3, 16.6, 3.2))
    for i in range(3):                                         # Seite +y
        x = -8.4 + i * 7.6
        S.tuer(auf((x, 40.05, 5.4), (0, 1, 0), (1, 0, 0)), 5.4, 8.0, 'hell' if i != 1 else 'team')
        leuchte((x, 40.3, 12.2), (5.2, 0.3, 1.4))
    for i in range(3):                                         # Seite +x
        y = 8.6 + i * 12.4
        quader((11.2, y, 7.0), (0.9, 9.6, 8.6), 'graphit', 0.2)
        S.gitter(auf((11.7, y, 5.6), (1, 0, 0), (0, 1, 0)), 7.8, 4.4, 6, 'stahl')
        leuchte((11.75, y, 10.0), (0.3, 7.8, 1.5))
        quader((11.4, y + 6.2, 7.6), (1.5, 1.3, 14.0), 'hell', 0.2)
    S.geblaese(hin(-6.6, 32.0, 16.1), 4.2, 2.4, 11, 'weiss')
    S.filter(hin(5.0, 32.0, 16.0), 9.0, 7.0, 4.0, 'weiss')
    # Rollgang mit gluehenden Bloecken, schraeg hinueber zur Halle
    quader((-7.0, -0.6, 7.0), (9.0, 9.0, 0.8), 'graphit', 0.15)
    for v in (1, -1):
        quader((-7.0 + v * 4.6, -0.6, 7.9), (0.7, 9.6, 1.8), 'gelb', 0.12)
        for y in (-3.4, 2.4):
            S.kasten(hin(-7.0 + v * 4.0, y, 3.6), (1.2, 1.2, 6.6), 'graphit', 0.15)
    for i in range(7):
        walze((-10.9, -4.2 + i * 1.25, 7.8), (-3.1, -4.2 + i * 1.25, 7.8), 0.42, 'stahl', seiten=10, schicht='klein')
    for y in (-2.4, 1.6):
        leuchte((-7.0, y, 8.9), (5.4, 2.0, 1.4))
    # Freilager am Rand: Rohre fuer Kanonen, Panzerplatten, Kisten
    for i in range(7):
        r, z = i % 4, i // 4
        walze((14.6, 45.0 + r * 2.4 + z * 1.2, 1.7 + z * 2.0), (37.0, 45.0 + r * 2.4 + z * 1.2, 1.7 + z * 2.0), 1.1, 'stahl', 0.8, 14, schicht='klein')
    for x in (18, 32):
        quader((x, 48.8, 0.6), (1.2, 11.0, 0.7), 'graphit', 0.1, schicht='klein')
    for i in range(5):
        S.panzerplatte(hin(1.0 + i * 0.5, 50.4, 0.6 + i * 1.0, dreh=i * 1.5), [(-8, -5), (8, -5), (8, 3.4), (5, 5), (-8, 5)], 0.8, 'hell' if i % 2 else 'graphit', 3.0)
    for x, y, g, a in ((42, 38, 4.6, 6), (47, 41, 3.8, -16), (43.5, 45, 3.4, 24), (46, 51, 4.2, 12)):
        teile.kiste(x, y, g, a)
    S.fertig()


def kran():
    """Portalkran ueber der Halle (faehrt laengs) mit Laufkatze (quer) und einem haengenden Panzerturm; dazu die Roboterarme am Platz."""
    knochen('KRAN', (-8.0, YM, SCHIENE))
    knochen('KATZE', (-8.0, YM, SCHIENE + 12.0), 'KRAN')
    knochen('LAST', (-8.0, YM, SCHIENE + 11.0), 'KATZE')
    S = Satz('KRAN', 'klein')
    K = lage((-8.0, YM, 0))
    for v in (1, -1):
        y = v * (HB - 3.2)
        S.kasten(K @ hin(0, y, SCHIENE + 1.4), (15.0, 3.0, 2.2), 'graphit', 0.3)
        for x in (-5.8, 5.8):
            S.dreh(K @ hin(x, y - 0.8, SCHIENE + 0.9, roll=-90), [(0, 0), (1.15, 0), (1.15, 1.6), (0, 1.6)], 'stahl', 16)
            S.kasten(K @ hin(x, y, SCHIENE + 1.7), (3.0, 3.4, 1.6), 'gelb+warn', 0.2)
            S.kasten(K @ hin(x * 0.72, y, SCHIENE + 6.6, kipp=-x * 1.9), (1.8, 2.0, 10.4), 'weiss', 0.3)
        S.kasten(K @ hin(0, y, SCHIENE + 6.0), (6.6, 1.0, 1.0), 'graphit', 0.15)
        S.kasten(K @ hin(0, y + v * 1.2, SCHIENE + 3.6), (4.6, 1.4, 2.4), 'team', 0.2)
    for x in (-3.0, 3.0):                                      # Kasten-Traeger mit Diagonalen
        S.kasten(K @ hin(x, 0, SCHIENE + 12.4), (1.7, 2 * HB - 2.0, 2.8), 'weiss', 0.25)
        for i in range(11):
            S.kasten(K @ hin(x + math.copysign(0.9, x), -21 + i * 4.2, SCHIENE + 12.4), (0.25, 2.8, 1.7), 'team' if i % 5 == 0 else 'hell', 0.06)
        for i in range(13):
            S.rohr([K @ Vector((x * 1.28, -22.5 + i * 3.75, SCHIENE + 13.8)), K @ Vector((x * 1.28, -22.5 + i * 3.75, SCHIENE + 16.0))], 0.13, 'gelb')
        S.rohr([K @ Vector((x * 1.28, -22.5, SCHIENE + 16.0)), K @ Vector((x * 1.28, 22.5, SCHIENE + 16.0))], 0.15, 'gelb')
    # Fahrerhaus
    S.kasten(K @ hin(0, HB - 9.0, SCHIENE + 9.0), (5.0, 4.4, 4.4), 'weiss', 0.35)
    S.kasten(K @ hin(0, HB - 11.3, SCHIENE + 9.3), (4.2, 0.4, 2.6), 'glas', 0.1)
    S.fertig()
    S = Satz('KATZE', 'klein')
    S.kasten(K @ hin(0, 0, SCHIENE + 14.6), (8.4, 6.6, 1.6), 'graphit', 0.25)
    S.dreh(K @ hin(-1.0, -2.6, SCHIENE + 16.4, roll=-90), [(0, 0), (1.9, 0), (1.9, 0.5), (1.4, 0.6), (1.4, 4.6), (1.9, 4.7), (1.9, 5.2), (0, 5.2)], 'kupfer', 20)
    S.kasten(K @ hin(2.6, 0, SCHIENE + 16.4), (2.4, 4.4, 2.4), 'team', 0.25)
    S.fertig()
    S = Satz('LAST', 'klein')
    for x in (-2.0, 2.0):
        for y in (-1.6, 1.6):
            S.rohr([K @ Vector((x * 0.5, y, SCHIENE + 14.0)), K @ Vector((x * 0.5, y, SCHIENE + 6.4))], 0.16, 'stahl')
    S.kasten(K @ hin(0, 0, SCHIENE + 5.8), (3.0, 5.0, 1.4), 'gelb+warn', 0.25)
    T = K @ hin(0, 0, SCHIENE - 1.4)                            # der Turm eines schweren Panzers
    for x in (-4.0, 4.0):
        for y in (-3.0, 3.0):
            S.rohr([K @ Vector((0, y * 0.5, SCHIENE + 5.2)), T @ Vector((x, y, 2.6))], 0.15, 'stahl')
    S.panzerplatte(T @ hin(z=-1.6), [(-8, -4.6), (-6, -6.4), (4, -6.4), (8.4, -3.0), (8.4, 3.0), (4, 6.4), (-6, 6.4), (-8, 4.6)], 4.2, 'weiss', 2.6)
    S.luke(T @ hin(-3, 2.4, 2.7), 1.7)
    S.dreh(T @ hin(z=-2.6), [(4.6, 0), (4.6, 1.0), (0, 1.0)], 'stahl', 20)
    for y in (-2.2, 2.2):
        S.dreh(T @ hin(8.2, y, 0.4, kipp=90), [(1.3, 0), (1.3, 3.0), (0.8, 3.2), (0.75, 13.0), (1.05, 13.2), (1.05, 15.2), (0.6, 15.2), (0, 14.0)], 'graphit', 14)
    S.fertig()
    for y in (-2.2, 2.2):
        quader(tuple((T @ Vector((12.0, y, 0.4)))), (2.0, 1.75, 1.75), 'licht', 0.2, knochen='LAST', schicht='licht')
    for v in (1, -1):
        quader(tuple(K @ Vector((0, v * 12.0, SCHIENE + 13.95))), (1.0, 12.0, 0.3), 'licht', 0, knochen='KRAN', schicht='licht')
        quader(tuple(K @ Vector((0, v * (HB - 1.5), SCHIENE + 6.0))), (4.6, 0.3, 0.5), 'licht', 0, knochen='KRAN', schicht='licht')
    wf.arme()


def kran_animation(bilder=451):
    """Kran faehrt nach hinten, holt, faehrt nach vorn, senkt ab; die Arme laufen dreimal so oft."""
    def weich(t, punkte):
        for (a, x), (b, y) in zip(punkte, punkte[1:]):
            if t <= b:
                s = (t - a) / (b - a)
                return x + (y - x) * s * s * (3 - 2 * s)
        return punkte[-1][1]
    t = [i / (bilder - 1) for i in range(bilder)]
    lauf = [weich(x, [(0, 0), (0.22, -18), (0.38, -18), (0.66, 16), (0.84, 16), (1, 0)]) for x in t]
    quer = [weich(x, [(0, 0), (0.20, 9), (0.40, 9), (0.62, -7), (0.86, -7), (1, 0)]) for x in t]
    tief = [weich(x, [(0, 0), (0.24, 0), (0.30, -5), (0.36, 0), (0.68, 0), (0.75, -5.4), (0.82, 0), (1, 0)]) for x in t]
    K = [('KRAN', k.w.ANIM_CHANNEL_X, lauf), ('KATZE', k.w.ANIM_CHANNEL_Y, quer), ('LAST', k.w.ANIM_CHANNEL_Z, tief)]
    return bilder, K + wf.arm_animation(bilder)[1]


def warnlicht():
    for v in (1, -1):
        p = (X1 - 1.6, YM + v * (TOR_B / 2 + 4.0), 40.6)
        n = 'WARN01' if v > 0 else 'WARN02'
        knochen(n, p)
        drehteil([(0.0, -1.3), (1.9, -1.3), (1.9, 0.6), (1.2, 1.7), (0.0, 1.9), (0.0, -1.3)], 'licht', wo=lage(p), seiten=8, a0=-65, a1=65, schicht='licht', knochen=n)


def baue(schaden, schnee):
    k.neu(schaden, schnee)
    for n, (x, y) in wf.DOCK.items():
        knochen(n, (x, y, 0.26))
    basis()
    halle()
    hochofen()
    gusswerk()
    wf.armsockel()
    if schaden == 2:
        k.truemmer((-46, -14, 4, 42), 40, 4.4, gross=3.6)
        k.truemmer((-40, 20, YM - 15, YM + 15), 26, 0.4, seed=5, gross=3.2)
        k.truemmer((-10, 9, 6, 38), 18, 16.0, seed=8, gross=2.8)
    for n, p in dict(DAMPF01=(OFEN.x, OFEN.y, 62), DAMPF02=(-29.4, 48.2, 46), SMOKE01=(-30, 23, 40), SMOKE02=(-2, 30, 17), SMOKE03=(28, YM - 20, 34), FIRE01=(-28, 22, 30), FIRE02=(-6, YM, 3),
                     SPARK01=(33, YM + 23, 24), SPARK02=(-7, -1, 9)).items():
        knochen(n, p)


if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:]
    neben = dict(tor=('JGMSWFT', lambda: teile.rolltor(TOR_X, YM, TOR_B, TOR_H, 6), lambda: teile.rolltor_animation(TOR_H, 6, ganz=True), k.LILA),
                 kran=('JGMSWFK', kran, kran_animation, k.LILA), warnlicht=('JGMSWFW', warnlicht, lambda: (31, teile.dreher(('WARN01', 'WARN02'), 31)), (255, 150, 20)))
    if arg[1] in neben:
        name, bau, bewegung, licht = neben[arg[1]]
        os.makedirs(arg[0], exist_ok=True)
        k.neu()
        bau()
        k.schreibe(name, arg[0], name, name + 'g', int(arg[2]) if len(arg) > 2 else 512, int(arg[3]) if len(arg) > 3 else 32, bewegung(), licht)
        if len(arg) > 4:
            k.schau(arg[4], name, name + 'g', arg[0], abstand=190, winkel=45, neig=34, hoehe=26)
    else:
        k.haupt('JGMSWF', baue, None, dict(abstand=285, winkel=45, neig=38, hoehe=16))
