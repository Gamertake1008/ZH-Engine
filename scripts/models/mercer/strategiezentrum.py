"""Strategiezentrum von General Mercer: Kommandobunker mit drehendem Lichtglobus, langer Seitenfluegel, dazu die drei Schlachtplaene als eigene Modelle.

  blender -b --factory-startup -P strategiezentrum.py -- <Ordner> <Zustand 0|1|2> <Schnee 0|1> [groesse] [proben] [schaubild.png]
  blender -b --factory-startup -P strategiezentrum.py -- <Ordner> <Teil> [groesse] [proben] [schaubild.png] [bild 0..1]

Modelle JGMSTR, JGMSTRD, JGMSTRE, mit Schnee ein S dahinter. Grundflaeche 124 x 88; sichtbar sind im Spiel vor allem die Seiten +x und -y.
Teile (Module 5 bis 9 im Spiel):
  haubitze  JGMSTR1  Bombardement: Luken gehen auf, das Geschuetz faehrt aus dem Schacht
  geschuetz JGMSTRK  dasselbe Geschuetz mit offenen Luken, vom Spiel gedreht (TURRET01, TURRETEL, BARREL01, MUZZLE01 wie im Original)
  wall      JGMSTRW  Stellung halten: Panzerwall faehrt rings aus dem Boden
  radar     JGMSTR2  Suchen und Zerstoeren: Deckel auf, Radarmast faehrt aus, vier Tafeln klappen auf
  suche     JGMSTR3  der ausgefahrene Radarkopf dreht sich
Das Ende jeder Bewegung muss genau so aussehen wie das Modell, das danach kommt.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import teile  # noqa: E402
from baukasten import Matrix, Vector, bolzen, drehteil, knochen, kugel, lage, quader, reifen, schlauch, walze, zug  # noqa: E402
from teile import an, dreher, lampe, leuchte, prisma  # noqa: E402

HX, HY = 62.0, 44.0
DOM = Vector((15.0, 15.5, 0))                 # Kommandobunker
GLOBUS = Vector((15.0, 15.5, 38.5))
SCHACHT = Vector((20.42, -22.64, 0))          # Geschuetzschacht, Ort wie im Original
LX, LY, LZ = 13.0, 9.5, 5.7                   # Schacht: halbe Laenge, halbe Breite, Hoehe der Luken
RADAR = Vector((-34.0, -20.0, 0))             # Radarturm
RT, RK = 17.0, 27.0                           # Radarturm: Hoehe; Radarkopf: Hoehe des Gelenks, wenn er ausgefahren ist
WX, WY = 58.4, 40.4                           # Panzerwall, Mitte der Schiene


def frei(x, y):
    return (abs(x - SCHACHT.x) < 24 and abs(y - SCHACHT.y) < 11) or abs(x) > 55 or abs(y) > 37


def basis():
    quader((0, 0, 0.12), (2 * HX, 2 * HY, 0.24), 'beton', 0)
    k.platten(-54, 54, -36, 36, 0.24, 10, 7, 'beton', 0.24, 0.45, frei=frei, schicht='klein')
    # Schiene, aus der der Panzerwall kommt: dunkler Schlitz zwischen zwei Betonbalken
    for v in (1, -1):
        quader((0, v * WY, 0.3), (2 * WX + 3, 2.6, 0.24), 'schwarz', 0, schicht='klein')
        quader((v * WX, 0, 0.3), (2.6, 2 * WY - 2.6, 0.24), 'schwarz', 0, schicht='klein')
        for w in (-2.3, 2.3):
            n = 14
            for i in range(n):
                quader((-WX - 2 + (i + 0.5) * (2 * WX + 4) / n, v * (WY + w), 0.6), ((2 * WX + 4) / n - 0.5, 1.7, 1.0), 'gelb+warn' if i % 4 == 1 else 'graphit', 0.15)
            n = 9
            for i in range(n):
                y = -WY + 3 + (i + 0.5) * (2 * WY - 6) / n
                quader((v * (WX + w), y, 0.6), (1.7, (2 * WY - 6) / n - 0.5, 1.0), 'gelb+warn' if i % 4 == 2 else 'graphit', 0.15)
    for x, y in ((54, -36), (54, 4), (54, 30), (-54, -36), (-54, 36), (-9, -36), (54, -12)):
        lampe(x, y, 0.3, 6.0)


def bunker():
    """Achteckiger Bunker in zwei Stufen, oben Fensterband und Lichtprojektor."""
    M = Matrix.Translation(DOM) @ Matrix.Rotation(math.radians(22.5), 4, 'Z')
    drehteil([(24.0, 0.2), (23.6, 2.6), (22.4, 3.2), (0, 3.2)], 'graphit', wo=M, seiten=8, fase=0.3)
    drehteil([(22.0, 3.0), (20.2, 13.0), (18.6, 14.4), (0, 14.4)], 'weiss', wo=M, seiten=8, fase=0.35)
    drehteil([(17.0, 14.2), (17.0, 15.6), (15.2, 15.6)], 'graphit', wo=M, seiten=8, fase=0.15, zu=False)
    drehteil([(14.6, 14.2), (15.4, 21.0), (15.0, 21.4), (0, 21.4)], 'schwarz' if not an() else 'graphit', wo=M, seiten=8)
    drehteil([(18.0, 21.2), (18.6, 22.4), (17.6, 24.4), (12.0, 26.4), (0, 26.4)], 'weiss', wo=M, seiten=8, fase=0.3)
    c = math.cos(math.radians(22.5))
    for i in range(8):
        W = Matrix.Translation(DOM) @ lage(dreh=i * 45)
        kaputt = not an() and i in (6, 7)
        # Schraege Aussenwand: Rippe an jeder Ecke, Feld in der Mitte
        E = Matrix.Translation(DOM) @ lage(dreh=i * 45 + 22.5)
        zug([((23.2, 0, 0.4), 1.5, 1.3), ((22.4, 0, 6.0), 1.3, 1.1), ((20.6, 0, 13.6), 1.1, 0.9), ((18.2, 0, 15.2), 0.9, 0.7)], 'graphit', seiten=8, eck=0.5, quer=(0, 1, 0), wo=E)
        zug([((23.8, 0, 2.0), 0.8, 0.8), ((22.9, 0, 6.4), 0.75, 0.75), ((21.2, 0, 13.0), 0.65, 0.65)], 'hell', seiten=8, eck=0.5, quer=(0, 1, 0), wo=E)
        N = W @ Matrix.Translation((21.15 * c, 0, 8.0)) @ Matrix.Rotation(math.radians(-10.2), 4, 'Y')
        if i != 0:
            quader((0.1, 0, -0.6), (0.7, 10.0, 6.6), 'team' if i % 2 else 'stahl+gitter', 0.12, wo=N)
            leuchte((0.35, 0, 4.0), (0.4, 9.6, 0.7), wo=N)
            for v in (-3.2, 0, 3.2):
                quader((0.5, v, -0.6), (0.5, 0.6, 6.2), 'graphit', 0.05, wo=N, schicht='klein')
        # Fensterband
        F = W @ Matrix.Translation((15.05 * c, 0, 18.4)) @ Matrix.Rotation(math.radians(6.0), 4, 'Y')
        if not kaputt:
            for v in (-1, 0, 1):
                leuchte((0.1, v * 3.6, 0), (0.4, 3.0, 4.0), wo=F)
        for v in (-1, 1):
            quader((0.4, v * 1.8, 0), (0.7, 0.5, 5.4), 'hell', 0.08, wo=F, schicht='klein')
        walze(E @ Vector((16.9, 0, 15.2)), E @ Vector((17.4, 0, 21.8)), 0.62, 'stahl', seiten=8, schicht='klein')
        quader((17.3 * c, 0, 23.2), (0.9, 7.4, 1.2), 'team' if i % 2 == 0 else 'graphit', 0.12, wo=W @ Matrix.Translation((0.2, 0, 0)))
        quader((14.0 * c, 0, 25.9), (3.6, 5.6, 0.7), 'graphit' if i % 2 else 'hell', 0.12, wo=W @ Matrix.Translation((0, 0, -0.1)), schicht='klein')
    # Gelaender auf dem Umgang
    for z in (16.8, 17.7):
        reifen(18.0, 0.13, 'stahl', wo=M @ Matrix.Translation((0, 0, z)), seiten=8, rund=4, schicht='klein')
    # Lichtprojektor
    P = Matrix.Translation(DOM + Vector((0, 0, 26.2)))
    drehteil([(9.4, 0), (9.4, 1.4), (8.2, 2.4), (6.4, 2.4), (5.4, 1.2), (0, 1.2)], 'graphit', wo=P, seiten=24, fase=0.15)
    drehteil([(9.55, 0.4), (9.55, 1.1)], 'team', wo=P, seiten=24, zu=False)
    if an():
        reifen(7.2, 0.34, 'licht', wo=P @ Matrix.Translation((0, 0, 2.5)), seiten=36, rund=5, schicht='licht')
        drehteil([(3.4, 1.2), (3.0, 1.9), (0, 2.2)], 'licht', wo=P, seiten=16, schicht='licht')
    for i in range(4):
        W = P @ lage(dreh=i * 90 + 45)
        if not an() and i == 2:
            continue
        zug([((8.6, 0, 1.6), 1.1, 0.8), ((10.6, 0, 5.4), 0.9, 0.65), ((11.0, 0, 9.4), 0.7, 0.5), ((9.9, 0, 12.6), 0.45, 0.4)], 'weiss', seiten=8, eck=0.55, quer=(0, 1, 0), wo=W)
        if an():
            kugel((9.6, 0, 13.0), 0.6, 'licht', 10, 6, wo=W, schicht='licht')
    if an():
        globus()


def globus():
    """Weltkugel aus Lichtlinien ueber dem Projektor, dreht sich als Knochen GLOBUS."""
    knochen('GLOBUS', GLOBUS)
    q = dict(schicht='licht', knochen='GLOBUS')
    r = 7.6
    G = Matrix.Translation(GLOBUS)
    for i in range(4):
        reifen(r, 0.13, 'licht', wo=G @ lage(dreh=i * 45) @ Matrix.Rotation(math.radians(90), 4, 'X'), seiten=28, rund=4, **q)
    for b in (-50, -25, 0, 25, 50):
        reifen(r * math.cos(math.radians(b)), 0.24 if b == 0 else 0.12, 'licht', wo=G @ Matrix.Translation((0, 0, r * math.sin(math.radians(b)))), seiten=28, rund=4, **q)
    # Laender: gewoelbte Felder auf der Kugel
    for lg, br, dl, db in ((-95, 42, 22, 13), (-80, 28, 11, 9), (-62, -8, 13, 14), (-66, -30, 7, 10), (15, 50, 19, 9), (18, 12, 20, 13), (24, -16, 10, 14), (80, 48, 36, 12), (78, 22, 9, 9), (105, 28, 15, 8), (134, -26, 14, 8)):
        bm = k.bmesh.new()
        V = [[bm.verts.new(G @ Vector((r * 1.01 * math.cos(b) * math.cos(a), r * 1.01 * math.cos(b) * math.sin(a), r * 1.01 * math.sin(b))))
              for b in (math.radians(br + db * v) for v in (-1, 0, 1))] for a in (math.radians(lg + dl * u * (1.0)) for u in (-1, -0.35, 0.35, 1))]
        for a, c in zip(V, V[1:]):
            for j in range(2):
                bm.faces.new((a[j], c[j], c[j + 1], a[j + 1]))
        k.teil(bm, 'licht', **q)


def fluegel():
    """Langer Seitenfluegel nach -x: Auswertung mit Rechnerreihen, oben Funkanlage."""
    y0, y1, h = 5.0, 34.0, 13.0
    q = [(y0, 0.2), (y1, 0.2), (y1, h * 0.62), (y1 - 5, h), (y0 + 5, h), (y0, h * 0.62)]
    prisma([(y0 + 0.7, 0.2), (y1 - 0.7, 0.2), (y1 - 0.7, h * 0.6), (y1 - 5.4, h - 0.7), (y0 + 5.4, h - 0.7), (y0 + 0.7, h * 0.6)], -53.0, -4.0, 'graphit', 0.15)
    n, d = 5, 9.6
    for i in range(n):
        x = -53.4 + (i + 0.5) * d
        if not an() and i == 2:
            continue
        prisma(q, x - d / 2 + 0.5, x + d / 2 - 0.5, 'weiss' if i % 2 == 0 else 'hell', 0.35)
        quader((x, y0 - 0.1, 3.6), (d - 3.0, 0.7, 4.4), 'team' if i in (0, 4) else 'stahl+gitter', 0.12)
        leuchte((x, y0 - 0.2, 6.7), (d - 3.0, 0.5, 0.8))
        W = Matrix.Translation((x, y0 + 2.5, h * 0.81)) @ Matrix.Rotation(math.radians(44.6), 4, 'X')
        quader((0, 0, 0.1), (d - 3.2, 4.9, 0.6), 'graphit', 0.1, wo=W, schicht='klein')
        for v in (-1.1, 1.1):
            leuchte((0, v, 0.5), (d - 4.6, 1.2, 0.2), wo=W)
        quader((x, (y0 + y1) / 2, h + 0.2), (d - 3.0, y1 - y0 - 13, 0.7), 'graphit' if i % 2 else 'hell', 0.15, schicht='klein')
        quader((x + d / 2, y0 + 0.3, 3.4), (1.6, 2.0, 6.4), 'graphit', 0.25)
    quader((-53.6, (y0 + y1) / 2, 4.2), (1.4, 18, 7.4), 'graphit', 0.25)
    # Dach: zwei Luefter, Funkschuesseln, Rechnerkaesten
    for i, (x, y) in enumerate(((-47.5, 13.5), (-47.5, 25.0))):
        teile.luefter(Matrix.Translation((x, y, h + 0.4)), f'FAN{i + 1:02d}', 3.8)
    for x, y, g in ((-28.6, 14.0, 1.0), (-19.0, 24.0, 1.35)):
        W = lage((x, y, h + 0.4), -52)
        drehteil([(2.6 * g, 0), (2.6 * g, 1.2), (1.4 * g, 2.0), (0, 2.0)], 'graphit', wo=W, seiten=10, fase=0.1)
        walze(W @ Vector((0, 0, 1.6)), W @ Vector((0, 0, 4.6 * g)), 0.8 * g, 'stahl', 0.6 * g, 10, schicht='klein')
        S = W @ Matrix.Translation((0, 0, 5.2 * g)) @ Matrix.Rotation(math.radians(48 if an() else 105), 4, 'Y')
        drehteil([(0.5 * g, -0.7), (3.0 * g, 0.2 * g), (4.8 * g, 1.7 * g), (4.6 * g, 1.9 * g), (2.8 * g, 0.7 * g), (0, 0.0)], 'weiss', wo=S, seiten=20)
        walze(S @ Vector((0, 0, 0)), S @ Vector((0, 0, 3.6 * g)), 0.22 * g, 'graphit', seiten=6, schicht='klein')
        if an():
            kugel((0, 0, 3.9 * g), 0.55 * g, 'licht', 10, 6, wo=S, schicht='licht')
    for x, y in ((-37.0, 25.0), (-37.0, 15.0), (-28.6, 26.0)):
        quader((x, y, h + 2.2), (5.0, 6.0, 3.6), 'hell' if y > 20 else 'graphit', 0.3)
        for z in (1.4, 2.4, 3.2):
            leuchte((x, y - 3.05, h + z), (3.4, 0.2, 0.3))
    for x, y, z in ((-40.5, 31.0, 15), (-22.0, 30.6, 19), (-8.6, 30.0, 12)):
        walze((x, y, h - 2), (x, y, h + (z if an() else z * 0.4)), 0.36, 'stahl', 0.14, 6, schicht='klein')
        if an():
            kugel((x, y, h + z + 0.3), 0.45, 'licht', 8, 6, schicht='licht')


def eingang():
    """Vorbau nach +x mit Panzertor und Rampe."""
    y = DOM.y
    P = [(y - 9, 0.2), (y + 9, 0.2), (y + 9, 7.4), (y + 6, 10.6), (y - 6, 10.6), (y - 9, 7.4)]
    prisma(P, 33.0, 45.4, 'hell', 0.35)
    prisma([(a + (y - a) * -0.05, b * 1.05) for a, b in P], 43.0, 46.4, 'weiss', 0.35)
    quader((46.5, y, 4.4), (0.5, 9.6, 8.0), 'graphit', 0.1)
    for v in (1, -1):
        quader((46.8, y + v * 2.3, 4.3), (0.5, 4.3, 7.4), 'stahl', 0.15)
        quader((47.1, y + v * 2.3, 1.6), (0.3, 4.0, 1.2), 'gelb+warn', 0, schicht='klein')
        leuchte((47.1, y + v * 0.7, 5.0), (0.25, 0.35, 4.6))
        quader((47.0, y + v * 6.4, 4.2), (2.4, 2.4, 7.8), 'graphit', 0.3)
        leuchte((48.3, y + v * 6.4, 4.4), (0.25, 0.7, 5.6))
        quader((39.4, y + v * 9.1, 4.0), (7.4, 0.6, 4.4), 'team', 0.12)
        for i in range(4):
            quader((50.2 + i * 1.7, y + v * 7.2, 0.9 - i * 0.05), (1.4, 0.8, 1.2), 'gelb+warn' if i % 2 else 'graphit', 0.1, schicht='klein')
    quader((47.4, y, 9.6), (2.6, 15.6, 1.5), 'graphit', 0.25)
    if an():
        W = Matrix.Translation((46.9, y, 12.6)) @ Matrix.Rotation(math.radians(90), 4, 'Y')
        drehteil([(2.9, -0.5), (2.9, 0.3), (0, 0.3)], 'graphit', wo=W, seiten=6, fase=0.1)
        reifen(2.0, 0.26, 'licht', wo=W @ Matrix.Translation((0, 0, 0.45)), seiten=6, rund=5, schicht='licht')
        kugel((0, 0, 0.4), 0.75, 'licht', 12, 8, wo=W @ Matrix.Diagonal((1, 1, 0.5, 1)), schicht='licht')
    for i in range(3):
        quader((49.0 + i * 1.8, y, 0.75 - i * 0.18), (1.7, 11.5, 0.5), 'stahl+gitter', 0.08, schicht='klein')


def schacht():
    """Sockel mit dem Geschuetzschacht; die Luken gehoeren zu den Schlachtplan-Modellen."""
    c, h = SCHACHT, 5.4
    x0, x1, y0, y1 = c.x - LX - 0.3, c.x + LX + 0.3, c.y - LY - 0.3, c.y + LY + 0.3
    for v, x in ((-1, x0 - 4.7), (1, x1 + 4.7)):
        quader((x, c.y, h / 2 + 0.1), (9.4, 2 * LY + 5.0, h - 0.2), 'weiss', 0.5)
        quader((x + v * 0.2, c.y, h + 0.1), (6.8, 2 * LY - 1.0, 0.5), 'graphit', 0.12, schicht='klein')
        quader((x + v * 4.75, c.y, 2.7), (0.5, 12, 2.6), 'team', 0.12)
        leuchte((x + v * 4.8, c.y, 4.6), (0.4, 15, 0.5))
        for w in (-1, 1):
            quader((x, c.y + w * (LY + 2.6), 2.6), (7.0, 0.5, 2.6), 'stahl+gitter', 0.1, schicht='klein')
        bolzen([(x + a, c.y + b, h + 0.4) for a in (-2.8, 2.8) for b in (-7.6, 0, 7.6)], 0.4)
    for v, y in ((-1, y0 - 0.9), (1, y1 + 0.9)):
        quader((c.x, y, h / 2 + 0.1), (2 * LX + 0.8, 1.8, h - 0.2), 'hell', 0.35)
        for i in range(5):
            quader((c.x - 10.4 + i * 5.2, y + v * 0.95, 2.6), (3.6, 0.5, 2.6), 'graphit' if i % 2 else 'team', 0.1)
        quader((c.x, y, h + 0.08), (2 * LX, 1.0, 0.24), 'gelb+warn', 0, schicht='klein')
        leuchte((c.x, y + v * 0.95, 4.7), (22, 0.3, 0.4))
    # Schacht innen
    quader((c.x, c.y, 0.45), (2 * LX, 2 * LY, 0.3), 'schwarz', 0)
    if an():
        for v in (1, -1):
            quader((c.x, c.y + v * (LY - 0.1), 2.6), (2 * LX - 2, 0.3, 0.5), 'licht', 0, schicht='licht')


def radarturm():
    M = Matrix.Translation(RADAR) @ Matrix.Rotation(math.radians(22.5), 4, 'Z')
    drehteil([(14.6, 0.2), (14.6, 2.2), (13.4, 3.0), (0, 3.0)], 'graphit', wo=M, seiten=8, fase=0.3)
    drehteil([(12.6, 2.8), (10.6, RT - 3.4), (11.6, RT - 1.6), (11.6, RT - 0.4), (10.6, RT), (7.4, RT), (7.4, 3.0)], 'weiss', wo=M, seiten=8, fase=0.3, zu=False)
    drehteil([(7.3, 3.3), (0, 3.3)], 'schwarz', wo=M, seiten=8)
    c = math.cos(math.radians(22.5))
    for i in range(8):
        W = Matrix.Translation(RADAR) @ lage(dreh=i * 45)
        N = W @ Matrix.Translation((11.7 * c, 0, 8.0)) @ Matrix.Rotation(math.radians(-10.6), 4, 'Y')
        quader((0, 0, -1.0), (0.7, 5.6, 6.4), 'team' if i % 2 == 0 else 'stahl+gitter', 0.12, wo=N)
        leuchte((0.1, 0, 3.6), (0.6, 5.6, 0.7), wo=N)
        E = Matrix.Translation(RADAR) @ lage(dreh=i * 45 + 22.5)
        zug([((13.6, 0, 0.6), 1.2, 1.0), ((12.4, 0, 5.0), 1.0, 0.85), ((11.0, 0, RT - 3.6), 0.85, 0.75), ((11.9, 0, RT - 1.0), 0.8, 0.7)], 'graphit', seiten=8, eck=0.5, quer=(0, 1, 0), wo=E)
        if an():
            quader((11.9 * c, 0, RT - 1.0), (0.4, 5.0, 0.5), 'licht', 0, wo=W, schicht='licht')
    for i in range(7):                                       # Leiter
        quader((RADAR.x + 11.4 - i * 0.28, RADAR.y - 1.7, 3.4 + i * 1.5), (0.3, 2.0, 0.25), 'stahl', 0, schicht='klein')


def umfeld():
    """Lagetisch, Kabel, Kisten, Funkwagen-Anhaenger."""
    W = lage((-6.0, -27.0, 0.3), 12)
    drehteil([(4.6, 0), (4.6, 0.7), (3.0, 1.2), (2.4, 2.8), (4.0, 3.6), (4.0, 4.2), (0, 4.2)], 'graphit', wo=W, seiten=6, fase=0.12)
    if an():
        reifen(3.2, 0.2, 'licht', wo=W @ Matrix.Translation((0, 0, 4.3)), seiten=6, rund=4, schicht='licht')
        for a, b, h in ((-1.2, 0.4, 1.6), (0.4, -1.0, 2.4), (1.2, 1.0, 1.1), (-0.4, 1.4, 0.8), (0.2, 0.2, 1.3)):
            quader((a, b, 4.3 + h / 2), (0.8, 0.8, h), 'licht', 0, wo=W, schicht='licht')
    for x, y, g, a in ((-13.0, -31.6, 3.6, 10), (-13.6, -26.6, 2.8, -18), (-48.6, -4.0, 4.2, 4), (-49.0, 1.4, 3.2, 20), (45.0, 29.6, 4.4, 8), (45.6, 35.0, 3.2, -16), (50.4, 31.6, 2.8, 30)):
        teile.kiste(x, y, g, a)
    teile.kiste(45.0, 29.6, 3.0, 28, 4.7)
    for i, p in enumerate((((-22, -14, 1.6), (-16, -8, 0.8), (-12, 0, 0.7), (-11, 6, 1.6)), ((-23, -12, 1.4), (-18, -5, 0.8), (-15, 2, 0.8), (-15, 6, 2.4)), ((6, -11.5, 2.4), (2, -9, 0.8), (0, -4, 0.8), (1.0, 2.0, 2.0)))):
        schlauch(p, 0.55 if i < 2 else 0.7, 'kupfer' if i % 2 else 'graphit', seiten=7, unterteilt=4, schicht='klein')
    # Rechnerblock zwischen Fluegel und Radar
    for i in range(3):
        W = lage((-46.0 + i * 8.0, -1.4, 0), 0)
        if i == 0:
            continue
        quader((0, 0, 3.0), (6.4, 4.6, 5.4), 'graphit' if i % 2 else 'hell', 0.3, wo=W)
        for z in (1.8, 3.0, 4.2):
            leuchte((0, -2.35, z), (4.4, 0.2, 0.4), wo=W)


def baue(schaden, schnee):
    k.neu(schaden, schnee)
    basis()
    bunker()
    fluegel()
    eingang()
    schacht()
    radarturm()
    umfeld()
    if schaden == 2:
        k.truemmer((-50, 0, -36, 0), 24, 0.4, gross=3.0)
        k.truemmer((26, 50, -8, 4), 14, 0.4, seed=5, gross=2.6)
        k.truemmer((3, 27, 5, 27), 12, 26.6, seed=8, gross=2.8)
        k.truemmer((-34, -26, 8, 30), 14, 12.2, seed=9, gross=2.8)
    for n, p in dict(SMOKE01=(-29, 20, 12), SMOKE02=(22, 8, 25), SMOKE03=(-34, -20, 14), FIRE01=(-29, 14, 12), FIRE02=(34, -6, 2), SPARK01=(-34, -11, 12), SPARK02=(28, 4, 18)).items():
        knochen(n, p)


# ---- Schlachtplaene ----------------------------------------------------------------------------------------------
def q(achse, grad):
    h = math.radians(grad) / 2
    return tuple(math.sin(h) * a for a in dict(x=(1, 0, 0), y=(0, 1, 0), z=(0, 0, 1)).get(achse, achse)) + (math.cos(h),)


def sanft(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def verlauf(bilder, *punkte):
    """Werte zu den Bildern; punkte = (Bild, Wert), dazwischen weich."""
    aus = []
    for b in range(bilder):
        for (b0, w0), (b1, w1) in zip(punkte, punkte[1:]):
            if b <= b1:
                aus.append(w0 + (w1 - w0) * sanft((b - b0) / (b1 - b0)))
                break
        else:
            aus.append(punkte[-1][1])
    return aus


LUKE = 152.0


def geschuetz():
    """Schwere Zwillingsschienen-Haubitze. CHASSIS muss der erste Knochen sein: Das Spiel blendet ueber sein Netz RUMPF01A alles aus."""
    c = SCHACHT
    knochen('CHASSIS', (c.x, c.y, 3.12))
    knochen('TURRET01', (c.x, c.y, 3.98), 'CHASSIS')
    knochen('TURRETEL', (c.x, c.y, 10.54), 'TURRET01')
    knochen('BARREL01', (c.x + 13.1, c.y, 11.1), 'TURRETEL')
    knochen('MUZZLE01', (c.x + 27.0, c.y, 11.1), 'BARREL01')
    C, T, E, B = (dict(knochen=n) for n in ('CHASSIS', 'TURRET01', 'TURRETEL', 'BARREL01'))
    W = Matrix.Translation((c.x, c.y, 0))
    # Hebebuehne fuellt den Schacht
    quader((0, 0, 2.2), (2 * LX - 0.6, 2 * LY - 0.6, 1.4), 'graphit', 0.25, wo=W, **C)
    for v in (1, -1):
        for w in (1, -1):
            quader((v * 10.2, w * 6.4, 3.05), (4.4, 4.6, 0.5), 'stahl+gitter', 0.08, wo=W, schicht='klein', **C)
            leuchte((v * 11.9, w * 8.6, 3.2), (0.9, 0.9, 0.5), wo=W, **C)
        quader((0, v * 8.3, 3.0), (12, 1.0, 0.3), 'gelb+warn', 0, wo=W, schicht='klein', **C)
    drehteil([(8.6, 2.8), (8.6, 3.5), (7.6, 4.0), (0, 4.0)], 'stahl', wo=W, seiten=24, fase=0.12, **C)
    reifen(8.0, 0.22, 'licht', wo=W @ Matrix.Translation((0, 0, 3.95)), seiten=32, rund=4, schicht='licht', **C)
    # Drehkranz mit zwei Wangen
    drehteil([(7.0, 3.9), (7.0, 5.0), (6.0, 5.7), (0, 5.7)], 'weiss', wo=W, seiten=16, fase=0.2, **T)
    for v in (1, -1):
        P = [(-5.0, 5.2), (4.4, 5.2), (3.0, 11.6), (1.4, 13.0), (-1.6, 13.0), (-4.0, 10.6)]
        R = W @ Matrix.Translation((0, v * 5.4, 0)) @ Matrix.Rotation(math.radians(90), 4, 'Z')
        prisma([(-x, z) for x, z in P][::-1], -0.9, 0.9, 'weiss', 0.25, wo=R, **T)
        quader((-0.6, v * 6.5, 8.0), (4.6, 0.5, 2.8), 'team', 0.12, wo=W, **T)
        walze(W @ Vector((0, v * 6.2, 10.54)), W @ Vector((0, v * 7.0, 10.54)), 1.5, 'graphit', seiten=12, schicht='klein', **T)
        leuchte((0, v * 7.05, 10.54), (1.3, 0.2, 1.3), wo=W, **T)
        walze(W @ Vector((-4.6, v * 3.4, 6.0)), W @ Vector((-3.0, v * 3.4, 9.4)), 0.55, 'stahl', seiten=8, schicht='klein', **T)
    # Wiege: Verschluss, Kondensatoren
    quader((-0.6, 0, 10.9), (9.6, 7.6, 5.2), 'hell', 0.45, wo=W, **E)
    quader((-5.6, 0, 10.9), (2.6, 5.8, 4.4), 'graphit', 0.35, wo=W, **E)
    quader((0, 0, 13.7), (7.0, 4.0, 0.8), 'team', 0.15, wo=W, **E)
    for i in range(4):
        leuchte((-3.0 + i * 1.9, 0, 14.15), (0.9, 2.8, 0.2), wo=W, **E)
    quader((7.4, 0, 11.1), (7.0, 5.8, 4.4), 'graphit', 0.3, wo=W, **E)
    for v in (1, -1):
        walze(W @ Vector((-4.0, v * 3.0, 14.0)), W @ Vector((5.6, v * 3.0, 14.0)), 0.75, 'stahl', seiten=10, schicht='klein', **E)
        for i in range(3):
            leuchte((4.9 + i * 2.2, v * 2.95, 11.1), (1.2, 0.25, 2.6), wo=W, **E)
    # Rohr aus zwei Schienen, dazwischen gluehendes Feld
    for v in (1, -1):
        zug([((10.0, v * 1.55, 11.1), 1.75, 0.80), ((20.0, v * 1.45, 11.1), 1.5, 0.72), ((27.0, v * 1.35, 11.1), 1.25, 0.66)], 'weiss', seiten=8, eck=0.45, quer=(0, 0, 1), wo=W, **B)
        quader((18.6, v * 2.35, 11.1), (12.0, 0.3, 1.1), 'team', 0.08, wo=W, **B)
    quader((18.2, 0, 11.1), (16.4, 1.7, 1.2), 'licht', 0, wo=W, schicht='licht', **B)
    for i in range(4):
        x = 11.6 + i * 4.5
        quader((x, 0, 11.1), (1.2, 5.8 - i * 0.35, 4.6 - i * 0.3), 'graphit', 0.25, wo=W, **B)
    quader((26.4, 0, 11.1), (1.4, 4.4, 3.6), 'graphit', 0.25, wo=W, **B)
    quader((27.0, 0, 11.1), (0.5, 1.5, 1.2), 'licht', 0, wo=W, schicht='licht', **B)


def luken():
    """Zwei Luken, offen gebaut (zusammen mit dem Schacht hell gebacken); Knochen LUKE01/LUKE02 am Scharnier."""
    c = SCHACHT
    for n, v in (('LUKE01', 1), ('LUKE02', -1)):
        ort = (c.x - v * LX, c.y, LZ + 0.2)
        knochen(n, ort, 'CHASSIS' if 'CHASSIS' in k.KNOCHEN else 'ROOTTRANSFORM')
        W = Matrix.Translation(ort) @ Matrix.Rotation(math.radians(-v * LUKE), 4, 'Y')
        g = dict(wo=W, knochen=n)
        quader((v * 6.4, 0, 0), (12.7, 2 * LY - 0.2, 0.8), 'graphit', 0.2, **g)
        quader((v * 6.0, 0, 0.55), (9.4, 13.6, 0.5), 'weiss', 0.12, **g)
        quader((v * 12.0, 0, 0.45), (1.0, 2 * LY - 0.6, 0.3), 'gelb+warn', 0, schicht='klein', **g)
        quader((v * 6.0, 0, 0.88), (2.6, 9.0, 0.3), 'team', 0.06, **g)
        for w in (1, -1):
            leuchte((v * 6.0, w * 7.8, 0.45), (8.8, 0.7, 0.3), **g)
            quader((v * 6.2, w * 5.4, -0.6), (10.6, 1.0, 0.7), 'stahl', 0.1, schicht='klein', **g)
            walze(W @ Vector((0, w * 7.0 - 1.2, 0)), W @ Vector((0, w * 7.0 + 1.2, 0)), 0.7, 'stahl', seiten=10, knochen=n, schicht='klein')
        quader((v * 6.2, 0, -0.55), (9.0, 7.0, 0.5), 'stahl+gitter', 0.08, schicht='klein', **g)


def haubitze_animation():
    n = 181
    z = verlauf(n, (0, -38.0), (34, -38.0), (118, 0.0))
    neig = verlauf(n, (0, 86.0), (112, 86.0), (165, 45.0))
    auf = verlauf(n, (0, LUKE), (44, 0.0))
    Q = k.w.ANIM_CHANNEL_Q
    return n, [('CHASSIS', k.w.ANIM_CHANNEL_Z, z), ('TURRET01', Q, [q('z', -90)] * n), ('TURRETEL', Q, [q('y', -a) for a in neig]),
               ('LUKE01', Q, [q('y', a) for a in auf]), ('LUKE02', Q, [q('y', -a) for a in auf])]


def haubitze():
    # Die Luken haengen hier am Gebaeude, nicht an der Hebebuehne
    luken()
    geschuetz()


def geschuetz_offen():
    geschuetz()
    luken()


WALLHOCH = 11.4


def wallstuecke():
    """(Name, Mitte, Laenge, laengs x?) der Wallstuecke; vor dem Eingang bleibt eine Luecke."""
    s = []
    for v in (-1, 1):
        for i in range(4):
            s.append(((-WX + 1.6 + (i + 0.5) * (2 * WX - 3.2) / 4, v * WY), (2 * WX - 3.2) / 4 - 0.7, True, v))
    for y0, y1, v in ((-WY + 1.6, -8.0, 1), (-8.0, DOM.y - 9.5, 1), (DOM.y + 9.5, WY - 1.6, 1), (-WY + 1.6, -WY / 3, -1), (-WY / 3, WY / 3, -1), (WY / 3, WY - 1.6, -1)):
        s.append(((v * WX, (y0 + y1) / 2), y1 - y0 - 0.7, False, v))
    return [(f'WALL{i + 1:02d}', *t) for i, t in enumerate(s)]


def wall():
    for i, (n, (x, y), l, laengs, v) in enumerate(wallstuecke()):
        knochen(n, (x, y, 0))
        # In W zeigt +x die Wand entlang und -y nach aussen
        W = lage((x, y, 0), (0 if v < 0 else 180) if laengs else (90 if v > 0 else -90))
        g = dict(wo=W, knochen=n)
        prisma([(-1.15, 0.2), (1.1, 0.2), (1.1, WALLHOCH - 1.6), (0.5, WALLHOCH), (-0.3, WALLHOCH), (-1.15, WALLHOCH - 2.4)], -l / 2, l / 2, 'graphit', 0.2, **g)
        m = max(1, round(l / 7.2))
        d = l / m
        for j in range(m):
            a = -l / 2 + (j + 0.5) * d
            quader((a, -1.35, 5.6), (d - 1.0, 0.8, 7.0), 'weiss' if (i + j) % 3 else 'hell', 0.3, **g)
            quader((a, -1.8, 5.2), (d - 3.0, 0.4, 2.6), 'team' if (i + j) % 2 else 'stahl+gitter', 0.1, **g)
            quader((a, -1.75, 7.9), (d - 2.4, 0.3, 0.6), 'licht', 0, schicht='licht', **g)
            quader((a, -1.3, 1.4), (d - 1.0, 0.7, 1.0), 'gelb+warn', 0.05, schicht='klein', **g)
            quader((a, 1.3, 5.6), (d - 1.4, 0.5, 6.4), 'hell' if (i + j) % 2 else 'stahl', 0.15, **g)      # Innenseite: hinten im Bild gut zu sehen
            quader((a, 1.65, 7.4), (d - 3.4, 0.25, 0.5), 'licht', 0, schicht='licht', **g)
            quader((a, 1.7, 4.4), (1.0, 0.8, 5.6), 'graphit', 0.15, schicht='klein', **g)
        for e in (-1, 1):                                    # Pfosten mit Schildknoten
            quader((e * (l / 2 - 0.8), -0.3, 6.4), (1.7, 3.0, 12.4), 'graphit', 0.3, **g)
        quader((0, 0.1, WALLHOCH + 0.1), (l * 0.6, 0.5, 0.4), 'licht', 0, schicht='licht', **g)
        drehteil([(1.1, 12.4), (1.1, 13.4), (0.5, 14.0), (0, 14.0)], 'licht', wo=W @ Matrix.Translation((-(l / 2 - 0.8), -0.3, 0)), seiten=8, schicht='licht', knochen=n)


def wall_animation():
    n = 121
    S = wallstuecke()
    return n, [(t[0], k.w.ANIM_CHANNEL_Z, verlauf(n, (0, -14.6), (round(i / len(S) * 56) + 1, -14.6), (round(i / len(S) * 56) + 58, 0.0))) for i, t in enumerate(S)]


BUD = 82.0


def radarkopf():
    c = RADAR
    q1 = dict(knochen='MAST')
    knochen('MAST', (c.x, c.y, 8.0))
    knochen('KOPF', (c.x, c.y, RK), 'MAST')
    M = Matrix.Translation(c)
    # Teleskopmast
    drehteil([(3.4, 3.6), (3.4, RT + 1.6), (3.0, RT + 2.2), (0, RT + 2.2)], 'graphit', wo=M, seiten=16, fase=0.1, **q1)
    drehteil([(2.4, RT + 2.0), (2.4, RK - 3.0), (3.0, RK - 2.4), (3.0, RK - 1.8), (0, RK - 1.8)], 'stahl', wo=M, seiten=16, fase=0.1, **q1)
    drehteil([(2.55, RT + 4.0), (2.55, RT + 4.8)], 'licht', wo=M, seiten=16, zu=False, schicht='licht', **q1)
    K = Matrix.Translation((c.x, c.y, RK))
    kq = dict(knochen='KOPF')
    drehteil([(2.8, -1.8), (3.6, -0.6), (3.6, 0.6), (2.2, 1.6), (1.6, 4.4), (0.9, 5.4), (0, 5.6)], 'weiss', wo=K, seiten=16, fase=0.12, **kq)
    drehteil([(3.72, -0.4), (3.72, 0.4)], 'team', wo=K, seiten=16, zu=False, **kq)
    kugel((0, 0, 6.3), 1.0, 'licht', 14, 8, wo=K, schicht='licht', **kq)
    walze(K @ Vector((0, 0, 7.0)), K @ Vector((0, 0, 10.4)), 0.16, 'stahl', 0.08, 6, schicht='klein', **kq)
    for i in range(4):
        n = f'BLATT{i + 1:02d}'
        W = K @ lage(dreh=i * 90)
        ort = W @ Vector((3.2, 0, 0.6))
        knochen(n, ort, 'KOPF')
        F = Matrix.Translation(ort) @ lage(dreh=i * 90) @ Matrix.Rotation(math.radians(-28), 4, 'Y')   # Tafel zeigt offen schraeg nach oben
        g = dict(wo=F, knochen=n)
        U = [(0.3, 1.5), (4.0, 4.0), (10.0, 4.0), (11.2, 2.8)]
        bm = k.bmesh.new()
        R = [[bm.verts.new(F @ Vector((x, s * b, z))) for x, b in U for s in (1, -1)] for z in (-0.35, 0.35)]
        ring = [0, 2, 4, 6, 7, 5, 3, 1]
        bm.faces.new([R[0][j] for j in ring])
        bm.faces.new([R[1][j] for j in ring])
        for a, b in zip(ring, ring[1:] + ring[:1]):
            bm.faces.new((R[0][a], R[0][b], R[1][b], R[1][a]))
        k.teil(bm, 'weiss', fase=0.12, knochen=n)
        quader((6.9, 0, 0.42), (6.2, 6.6, 0.3), 'graphit', 0.06, schicht='klein', **g)
        for a in range(3):
            for b in range(3):
                quader((4.9 + a * 2.0, (b - 1) * 2.1, 0.6), (1.4, 1.5, 0.16), 'licht', 0, schicht='licht', **g)
        quader((6.6, 0, -0.6), (7.4, 1.1, 0.6), 'stahl', 0.1, schicht='klein', **g)
        quader((7.6, 0, -0.45), (3.4, 5.0, 0.3), 'team', 0.06, **g)
        walze(F @ Vector((0.2, -1.6, 0)), F @ Vector((0.2, 1.6, 0)), 0.6, 'stahl', seiten=8, knochen=n, schicht='klein')
    # Deckel des Turms, offen nach aussen geklappt
    for i in range(4):
        n = f'DECKEL{i + 1:02d}'
        W = M @ lage(dreh=i * 90)
        ort = W @ Vector((7.0, 0, RT + 0.3))
        knochen(n, ort)
        F = Matrix.Translation(ort) @ lage(dreh=i * 90) @ Matrix.Rotation(math.radians(DECKEL), 4, 'Y')
        bm = k.bmesh.new()
        P = [(0.0, 6.6), (0.0, -6.6), (-6.7, 0.0)]
        a, b = ([bm.verts.new(F @ Vector((x, y, z))) for x, y in P] for z in (-0.3, 0.3))
        bm.faces.new(a)
        bm.faces.new(b)
        for j in range(3):
            bm.faces.new((a[j], a[(j + 1) % 3], b[(j + 1) % 3], b[j]))
        k.teil(bm, 'hell', fase=0.1, knochen=n)
        quader((-2.0, 0, 0.4), (2.0, 5.4, 0.3), 'team', 0.05, wo=F, knochen=n)
        quader((-0.7, 0, 0.36), (0.8, 9.4, 0.2), 'gelb+warn', 0, wo=F, knochen=n, schicht='klein')


DECKEL = 128.0                                # so weit klappen die vier Deckel nach aussen


def radar_animation():
    n = 181
    Q = k.w.ANIM_CHANNEL_Q
    zu = verlauf(n, (0, DECKEL), (36, 0.0))
    hoch = verlauf(n, (0, -(RK - 5.6)), (28, -(RK - 5.6)), (112, 0.0))
    A = [('MAST', k.w.ANIM_CHANNEL_Z, hoch)]
    for i in range(4):
        w = math.radians(i * 90)
        achse = (-math.sin(w), math.cos(w), 0)
        A.append((f'DECKEL{i + 1:02d}', Q, [q(achse, -a) for a in zu]))
        A.append((f'BLATT{i + 1:02d}', Q, [q(achse, -a) for a in verlauf(n, (0, 90 - 28 - 4), (108 + i * 8, 90 - 28 - 4), (150 + i * 8, 0.0))]))
    return n, A


def suche_animation():
    return 181, dreher(('KOPF',), 181)


TEILE = dict(haubitze=('JGMSTR1', haubitze, haubitze_animation), geschuetz=('JGMSTRK', geschuetz_offen, None), wall=('JGMSTRW', wall, wall_animation),
             radar=('JGMSTR2', radarkopf, radar_animation), suche=('JGMSTR3', radarkopf, suche_animation))


def stelle(animation, t):
    """Schaubild einer Bewegung: alle Netze nach den Kanaelen beim Anteil t versetzen."""
    bilder, kanaele = animation
    b = round(t * (bilder - 1))
    lokal = {}
    for n, art, werte in kanaele:
        w = werte[b]
        M = lokal.get(n, Matrix())
        lokal[n] = M @ (Matrix.Translation((0, 0, w)) if art == k.w.ANIM_CHANNEL_Z else drehmatrix(w))
    fertig = {'ROOTTRANSFORM': Matrix()}
    for n, (e, o) in k.KNOCHEN.items():
        fertig[n] = fertig[e] @ Matrix.Translation(o) @ lokal.get(n, Matrix()) @ Matrix.Translation(-o)
    namen = ['ROOTTRANSFORM'] + list(k.KNOCHEN)
    for o in k.sc.objects:
        if o.type == 'MESH' and any(o.name.startswith(s) for s in ('rumpf', 'klein', 'team', 'licht')):
            o.matrix_world = fertig[namen[int(''.join(c for c in o.name.split('.')[0] if c.isdigit()))]]


def drehmatrix(w):
    from mathutils import Quaternion
    return Quaternion((w[3], *w[:3])).to_matrix().to_4x4()


if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:]
    if arg[1] in TEILE:
        name, bau, bewegung = TEILE[arg[1]]
        os.makedirs(arg[0], exist_ok=True)
        k.neu()
        bau()
        A = bewegung() if bewegung else None
        k.schreibe(name, arg[0], name, name + 'g', int(arg[2]) if len(arg) > 2 else 1024, int(arg[3]) if len(arg) > 3 else 24, A)
        if len(arg) > 4:
            if len(arg) > 5 and A:
                stelle(A, float(arg[5]))
            k.schau(arg[4], name, name + 'g', arg[0], abstand=200, winkel=-45, neig=38, hoehe=8)
    else:
        k.haupt('JGMSTR', baue, lambda: (181, dreher(('GLOBUS', 'FAN01', 'FAN02'), 181)), dict(abstand=250, winkel=-45, neig=38, hoehe=10))
