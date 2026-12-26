"""Hagel, schwebende Raketenartillerie von General Mercer: 24 sechseckige Zellen, die ueber dem Fahrzeug in Magnetfeldern haengen.

  blender -b --factory-startup -P hagel.py -- <Ordner> <Zustand 0|1|2> 0 [groesse] [proben] [schaubild.png]      Modelle JGMHAG, JGMHAGD, JGMHAGE

Die Bewegung im Modell (90 Bilder): der Rumpf senkt sich, Anker fahren in den Boden, sechs Dachplatten klappen ueber die Seiten, das Auge faehrt aus,
die Zellen steigen auf und schweben zu einem Faecher auseinander. Bild 0 = Fahrt, letztes Bild = schussbereit.
JGMHAG_L (120 Bilder, laeuft im Kreis): alles offen, eine Welle laeuft durch die schwebenden Zellen.
Knochen: RUMPF alles, KISSEN01-04 mit ANKER01-04, PLATTE01-06, AUGE, TURRET dreht die Zellen, ZELLE01-24 in der Reihenfolge der Schuesse,
WEAPONA01-24 (x zeigt nach oben) mit den Raketen, die das Spiel nach dem Schuss ausblendet, LADUNG01 die Magnetfelder unter den Zellen.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import fahrwerk as f  # noqa: E402
from baukasten import Matrix, Vector, drehteil, knochen, kugel, quader  # noqa: E402
from detail import Satz, auf, hin  # noqa: E402
from feinheit import schrift  # noqa: E402
from laserfahrzeug import umriss  # noqa: E402
from teile import an, leuchte, prisma  # noqa: E402

W3 = math.sqrt(3)
MITTE = Vector((-14.0, 0, 18.6))                              # Drehpunkt des Zellenblocks
R, TEILUNG = 5.0, 5.5                                         # Umkreis einer Zelle, halber Abstand im Wabenraster
REIHEN = (4, 5, 6, 5, 4)
ZMITTE = 28.4                                                 # halbe Hoehe der Zellen in Fahrt
KISSEN = ((33.0, 1), (33.0, -1), (-43.0, 1), (-43.0, -1))
KY = 22.5
ANGEL = (25.0, 33.0)                                          # Angel der Dachplatten: y, z
PLATTEN = ((4.9, 1), (4.9, -1), (-14.0, 1), (-14.0, -1), (-32.9, 1), (-32.9, -1))
BILDER, RUNDE = 90, 120
RU = dict(knochen='RUMPF')


def sechseck(r):
    return [(r * math.cos(q), r * math.sin(q)) for q in (math.tau * j / 6 for j in range(6))]


def waben(s=TEILUNG):
    """Die 24 Plaetze (x, y) des Musters, x nach vorn; dasselbe Muster zeichnet das Spiel auf den Boden (mercer_general.py)."""
    P = [((j - (n - 1) / 2) * s * W3, (2 - r) * s * 1.5) for r, n in enumerate(REIHEN) for j in range(n)]
    # Reihenfolge der Schuesse: reihum in drei Kreisen von innen nach aussen, damit es ueberall im Block arbeitet
    mitte = sorted(P, key=lambda p: (round(math.hypot(*p) / (s * 2.2)), math.atan2(p[1], p[0])))
    return [mitte[(i * 7) % 24] for i in range(24)]


ORTE = waben()


# ---- Rumpf ---------------------------------------------------------------------------------------------------------
def rumpf(S):
    f.rumpf([(52.0, 8.0, 11.0), (54.0, 11.0, 12.2), (48.0, 16.0, 16.0), (18.0, 16.8, 21.0), (-46.0, 16.8, 21.0), (-54.0, 15.6, 16.0), (-55.0, 11.0, 13.0), (-48.0, 8.2, 12.0), (44.0, 7.8, 11.0)], 'graphit', 0.3, **RU)
    for x in (30, 14, -2, -18, -34):                                            # Schwebespulen unter dem Kiel
        S.kasten(hin(x, 0, 7.0), (7.0, 19.0, 1.6), 'kupfer', 0.2)
        if an():
            quader((x, 0, 6.1), (4.4, 15.0, 0.25), 'licht', 0, schicht='licht', **RU)
    quader((-14, 0, 16.4), (62, 46, 2.4), 'graphit', 0.3, **RU)                 # Boden der Zellenwanne
    for v in (1, -1):
        prisma([(v * y, z) for y, z in ((21.0, 13.4), (24.4, 17.0), (25.4, 32.4), (23.8, 32.4), (23.2, 18.2), (20.4, 15.6))], -46.4, 18.4, 'weiss', 0.18, **RU)
        N = auf((0, v * 25.0, 24.8), (0, v, -0.065))
        for i in range(8):                                                      # schraege Panzerlamellen mit Lichtfugen dazwischen
            x = 9.6 - i * 7.7
            if not (f.schaden() and (i, v) in ((2, 1), (5, -1))):
                A = N @ hin(x)
                S.panzerplatte(A, umriss(A, [(x - 4.6, 18.6), (x + 1.3, 18.6), (x + 5.0, 31.4), (x - 0.9, 31.4)]), 1.3, 'team' if i in (3, 4) else 'weiss', 0)
                S.kasten(A @ hin(0.2 * v, 0, 1.3), (2.0, 5.6, 0.5), 'graphit', 0.12)
            if i < 7:
                leuchte((0, 0, 0), (0.5, 11.8, 0.5), wo=N @ hin(x - 3.65, 0, 1.0) @ Matrix.Rotation(math.radians(16.1 if N.to_3x3().col[1].z < 0 else -16.1), 4, 'Z'), **RU)
        S.rohr([(17.6, v * 24.6, 17.4), (-45.6, v * 24.6, 17.4)], 0.5, 'stahl', 8)
        # Flanke unten: Leitungen und Kuehlrippen im Schatten
        S.leitung([(20, v * 19.4, 10.8), (-14, v * 19.6, 10.8), (-46, v * 19.0, 10.8)], 0.5, 'kupfer', 5.0)
        for i in range(16):
            S.kasten(hin(14 - i * 3.6, v * 20.4, 13.4, roll=-v * 40), (0.6, 3.4, 1.8), 'stahl', 0.08)
        for x in (24, -34):
            for j, y in enumerate((0, 1.7)):
                S.rohr([(x - y, v * 18.4, 15.4), (x + (2.4 if x > 0 else -2.4), v * 21.6, 13.6 + y), (x + (6 if x > 0 else -6), v * 21.8, 10.6)], 0.6, 'gummi' if j else 'kupfer', 8, 6)
    # Schotten vorn und hinten, oben im Querschnitt der Dachplatten
    P = [(-25.2, 17.0), (25.2, 17.0), (25.2, 32.6), (18.4, 41.0), (-18.4, 41.0), (-25.2, 32.6)]
    prisma(P, 15.4, 18.6, 'graphit', 0.25, **RU)
    prisma(P, -46.6, -43.6, 'graphit', 0.25, **RU)
    for x in (17.0, -45.2):
        for v in (1, -1):
            S.rohr([(x, v * 25.5, 20.0), (x, v * 25.5, 32.9), (x, v * 18.6, 41.5), (x, 0, 41.7)], 0.7, 'weiss', 8)


def bug(S):
    """Kommandokeil: keine Scheiben, nur ein Lichtband, Sensoraugen und facettierte Platten; er laeuft vorn spitz zu."""
    f.rumpf([(58.0, 13.2, 6.0), (59.0, 15.4, 6.6), (47.0, 26.0, 11.0), (34.0, 36.6, 12.0), (18.6, 41.0, 17.6), (18.6, 16.0, 22.4), (40.0, 13.4, 18.4)], 'weiss', 0.3, **RU)
    O = auf((40.5, 0, 31.3), (0.632, 0, 0.775))                                 # obere und untere Schraege
    U = auf((53.0, 0, 20.7), (0.662, 0, 0.75))
    D = auf((26.0, 0, 38.9), (0.275, 0, 0.961))                                 # Dach
    for v in (1, -1):
        h = lambda P: [(x, v * y) for x, y in P][::v]                           # noqa: E731
        if not (f.schaden() and v < 0):
            S.panzerplatte(O, h([(-7.6, 2.6), (7.4, 2.2), (7.6, 9.4), (1.0, 10.4), (-7.6, 11.0)]), 1.1, 'weiss', 0)
        S.panzerplatte(U, h([(-7.6, 1.6), (6.4, 1.2), (6.6, 5.4), (-7.6, 9.4)]), 1.0, 'team', 0)
        S.panzerplatte(D, h([(-7.2, 3.4), (7.2, 3.4), (7.2, 11.4), (-7.2, 15.4)]), 0.9, 'weiss', 0)
        S.gitter(D @ hin(-1.0, v * 8.6, 0.9), 8.0, 4.4, 11, 'graphit', tief=0.4)
        for y, r in ((4.6, 1.25), (7.6, 0.95)):
            S.dreh(O @ hin(4.6, v * y, 1.1, kipp=10), [(r, -0.4), (r, 0.7), (r * 0.76, 0.7), (r * 0.7, 0.3), (0, 0.2)], 'graphit', 20)
            S.dreh(O @ hin(4.6, v * y, 1.35, kipp=10), [(r * 0.68, 0), (r * 0.4, 0.3), (0, 0.4)], 'glas', 16)
        for i in range(4):                                                      # Kuehlschlitze als Pfeil
            S.kasten(O @ hin(-5.6 + i * 1.7, v * 6.8, 1.1, dreh=v * 24), (0.6, 5.6, 0.5), 'graphit', 0.1)
        # Lichtband knickt an der Kante nach hinten ab
        leuchte((47.9, v * 5.2, 26.1), (0.8, 10.4, 0.8), **RU)
        k.walze((47.6, v * 10.6, 26.1), (35.0, v * 14.9, 24.4), 0.5, 'licht' if an() else 'schwarz', seiten=6, schicht='licht' if an() else 'klein', **RU)
        # Wange: zwei grosse Facetten mit Fuge, darunter der Einlass
        B = auf((34.4, v * 16.0, 27.6), (0.20, v * 0.93, 0.31))
        S.panzerplatte(B, umriss(B, [(20.2, 18.4), (26.6, 18.4), (34.6, 33.0), (20.2, 37.2)]), 1.5, 'weiss', 0)
        S.panzerplatte(B, umriss(B, [(28.0, 18.4), (44.0, 18.4), (43.0, 24.2), (35.8, 31.6)]), 1.1, 'weiss', 0)
        S.panzerplatte(B @ hin(z=1.5), umriss(B, [(21.6, 20.4), (24.6, 20.4), (29.4, 29.4), (26.4, 30.6)]), 0.5, 'team', 0)
        S.kasten(hin(46.0, v * 14.2, 15.6, dreh=-v * 17), (12.0, 5.0, 4.6), 'graphit', 0.6, (0.75, 0.8))
        for i in range(4):
            S.kasten(hin(51.6, v * 12.4, 14.0 + i * 1.0, dreh=-v * 17, kipp=28), (1.0, 3.8, 0.16), 'stahl')
        S.lampe(hin(58.4, v * 3.8, 14.4), 1.0, korb=False)
        S.kasten(hin(58.0, v * 1.5, 14.4), (1.4, 1.2, 1.2), 'graphit', 0.2)
        S.antenne(hin(20.6, v * 13.0, 41.0), 15 if v > 0 else 10)
        S.rohr([(19.6, v * 1.9, 41.0), (24.0, v * 2.2, 40.4), (28.6, v * 2.2, 38.8)], 0.45, 'kupfer', 8, 5)
        S.nebel(hin(22.0, v * 16.0, 38.0, dreh=v * 50), 4, 2)
    # Grat in der Mitte
    S.panzerplatte(O, [(-7.4, -1.6), (7.6, -1.2), (7.6, 1.2), (-7.4, 1.6)], 1.6, 'graphit', 0)
    S.panzerplatte(U, [(-7.6, -0.9), (7.4, -0.5), (7.4, 0.5), (-7.6, 0.9)], 1.5, 'graphit', 0)
    # Das Auge: Kugel im Kaefig auf einem Teleskop, tastet das Ziel ab
    Z = 41.6
    knochen('AUGE', (28.6, 0, 36.0), 'RUMPF')
    knochen('ZIELER', (28.6, 0, Z), 'AUGE')
    A = Satz('AUGE')
    S.dreh(hin(28.6, 0, 36.2), [(3.9, 0), (3.9, 2.4), (3.2, 3.2), (2.4, 3.2), (2.4, 0.6)], 'graphit', 6, False)
    A.rohr([(28.6, 0, 25.4), (28.6, 0, Z - 3)], 1.7, 'stahl', 18)
    A.dreh(hin(28.6, 0, Z - 3.2), [(2.0, 0), (3.2, 0.8), (3.2, 1.6), (2.2, 2.0)], 'graphit', 26, False)
    if an():
        kugel((28.6, 0, Z), 2.0, 'licht', 22, 14, schicht='licht', knochen='AUGE')
    for i in range(3):
        G = hin(28.6, 0, Z, dreh=i * 60)
        A.rohr([G @ Vector((2.9 * math.cos(q), 0, 2.9 * math.sin(q))) for q in (math.tau * j / 24 for j in range(25))], 0.34, 'weiss', 8)
    A.dreh(hin(28.6, 0, Z + 2.2), [(1.2, 0), (1.2, 0.8), (0.5, 1.3), (0, 1.3)], 'graphit', 16)
    A.fertig()


def heck(S):
    """Kraftwerk: Reaktorring, Kuehler, zwei Schubduesen."""
    f.rumpf([(-46.4, 16.0, 21.0), (-46.4, 39.6, 17.4), (-51.0, 38.0, 14.0), (-57.0, 29.0, 13.0), (-58.0, 19.0, 15.0), (-54.6, 14.6, 16.0)], 'weiss', 0.3, **RU)
    B = auf((-54.2, 0, 33.4), (-0.83, 0, 0.55), (0, 1, 0))
    S.dreh(B, [(6.2, -0.4), (6.2, 1.2), (5.4, 1.8), (4.4, 1.6), (4.2, 0.4)], 'graphit', 36, False)
    for i in range(18):
        S.bolzen(B @ hin(dreh=i * 20) @ hin(5.6, 0, 1.6), 0.22)
    if an():
        drehteil([(4.1, 0.6), (3.0, 1.0), (2.8, 0.6)], 'licht', wo=B, seiten=30, zu=False, schicht='licht', **RU)
    S.dreh(B, [(2.6, 0), (2.6, 1.6), (1.6, 2.4), (0, 2.4)], 'kupfer', 24)
    for i in range(6):
        S.kasten(B @ hin(dreh=i * 60) @ hin(3.5, 0, 1.2), (2.4, 0.5, 0.9), 'graphit', 0.1)
    for v in (1, -1):
        S.gitter(auf((-54.3, v * 11.0, 33.4), (-0.83, 0, 0.55), (0, 1, 0)), 6.4, 8.4, 11, 'hell', tief=0.5)
        D = auf((-57.6, v * 9.4, 23.6), (-1, 0, -0.06))
        S.duese(D, 4.0, 5.0)
        if an():
            drehteil([(3.0, 0.6), (1.6, 1.6), (0, 2.0)], 'licht', wo=D, seiten=20, schicht='licht', zu=False, **RU)
        S.panzerplatte(auf((-52.0, v * 16.6, 27.4), (-0.12, v, 0.04)), [(-3.8, -7.0), (3.8, -7.0), (3.8, 7.0), (-3.8, 7.0)], 0.8, 'weiss', 2.6)
        S.rohr([(-47.6, v * 17.8, 36.0), (-51.6, v * 17.4, 35.4), (-55.0, v * 16.0, 30.4), (-56.4, v * 15.0, 25.0)], 0.7, 'gummi', 9, 6)
        S.rohr([(-47.6, v * 18.6, 33.0), (-51.6, v * 18.2, 32.6), (-54.6, v * 17.0, 28.0)], 0.45, 'kupfer', 8, 6)
        S.dreh(auf((-58.0, v * 15.0, 19.6), (-1, 0, 0)), [(0.9, 0), (0.9, 0.6), (0.6, 0.8), (0, 0.8)], 'rot', 14)
        S.kiste(hin(-50.2, v * 8.0, 38.6), (5.6, 8.0, 2.0), 'graphit', 2)
        S.griff(auf((-58.0, v * 3.0, 20.2), (-1, 0, 0), (0, 1, 0)), 2.6, 0.7)
    leuchte((-58.1, 0, 18.0), (0.4, 14.0, 0.5), **RU)
    S.deckel(auf((-57.7, 0, 24.4), (-1, 0, 0.05), (0, 1, 0)), 6.4, 5.6)


def kissen(i, x, v, wrack):
    """Schwebekissen: Ringgehaeuse mit Geblaese, Leuchtringen, Tragarm; darin ein Anker mit vier Krallen."""
    n, a = f'KISSEN{i + 1:02d}', f'ANKER{i + 1:02d}'
    knochen(n, (x, v * KY, 9.0), 'RUMPF')
    knochen(a, (x, v * KY, 9.0), n)
    W = Matrix.Translation((x, v * KY, 0))
    if wrack:
        W = W @ hin(0, v * (4 if i == 1 else 0), -3.6 if i != 2 else -4.6, roll=v * (9 if i == 1 else -4), kipp=5 * v)
    G = dict(wo=W, knochen=n)
    A = Satz(n, wo=W)
    drehteil([(6.6, 5.2), (9.0, 4.6), (10.0, 6.2), (10.0, 9.6), (8.6, 12.6), (7.2, 13.0), (6.9, 11.8), (6.6, 5.2)], 'weiss', seiten=12, fase=0.12, **G)
    if an():
        drehteil([(10.08, 7.4), (10.24, 7.7), (10.24, 8.3), (10.08, 8.6)], 'licht', seiten=12, zu=False, schicht='licht', **G)
        drehteil([(9.0, 4.4), (7.6, 4.0), (6.7, 4.6)], 'licht', seiten=36, zu=False, schicht='licht', **G)
        drehteil([(5.4, 5.6), (2.4, 5.0)], 'licht', seiten=30, zu=False, schicht='licht', **G)
    A.geblaese(hin(z=12.0), 6.7, 3.0, 13)
    for j in range(12):
        Q = hin(dreh=j * 30 + 15)
        D = Q @ auf((9.0, 0, 11.3), (0.88, 0, 0.45), (0, 1, 0))
        if j % 3 == 1 and not (f.schaden() and i == 1):
            A.panzerplatte(D, [(-2.0, -1.4), (2.0, -1.4), (1.7, 1.4), (-1.7, 1.4)], 0.5, 'team' if j == 4 else 'weiss', 0)
        else:
            A.kasten(D @ hin(z=0.2), (2.4, 2.0, 0.5), 'graphit', 0.12)
            A.bolzen(D @ hin(0.8, 0, 0.45), 0.2)
            A.bolzen(D @ hin(-0.8, 0, 0.45), 0.2)
        A.kasten(Q @ hin(9.8, 0, 6.0), (0.9, 2.2, 1.6), 'kupfer', 0.12)
    # Tragarm zum Rumpf
    innen = -v * 9.0
    A.kasten(hin(0, innen, 10.4), (9.0, 7.0, 3.2), 'graphit', 0.4)
    for d in (-3.2, 3.2):
        A.gelenk((d, innen + v * 1.6, 12.4), 1.2, 1.4, (1, 0, 0))
        A.rohr([(d, innen + v * 1.6, 12.4), (d, innen - v * 4.0, 15.2)], 0.7, 'stahl', 10)
    A.fertig()
    # Anker: vier Krallen um den Schacht, in Fahrt eingezogen
    if wrack:
        return
    C = Satz(a, wo=W)
    for j in range(4):
        Q = hin(dreh=j * 90 + 45)
        C.kasten(Q @ hin(10.9, 0, 8.6), (1.5, 2.6, 5.6), 'graphit', 0.25)
        C.kasten(Q @ hin(11.1, 0, 5.4, kipp=-8), (1.1, 1.8, 3.4), 'stahl', 0.15, (1.0, 1.0))
        C.rohr([Q @ Vector((11.0, 0, 4.6)), Q @ Vector((10.4, 0, 2.6))], 0.5, 'stahl', 8)
        C.rohr([Q @ Vector((10.9, 0.9, 11.4)), Q @ Vector((10.9, 0.9, 13.0))], 0.4, 'stahl', 8)
    C.fertig()


def platte(i, x, v, wrack):
    """Dachplatte: aussen ein grosser Wabenpanzer mit Lichtfuge, innen (nach dem Aufklappen oben) ein Feld aus Wabenspulen."""
    n = f'PLATTE{i + 1:02d}'
    knochen(n, (x, v * ANGEL[0], ANGEL[1]), 'RUMPF')
    if wrack and i in (1, 4):
        return
    W = Matrix.Identity(4)
    if wrack and i in (0, 3):
        o = Matrix.Translation((x, v * ANGEL[0], ANGEL[1]))
        W = o @ Matrix.Rotation(-v * (0.5 if i == 0 else 3.3), 4, 'X') @ o.inverted()
    G = dict(wo=W, knochen=n)
    A = Satz(n, wo=W)
    b = 8.9
    prisma([(v * y, z) for y, z in ((0.9, 43.2), (18.6, 41.8), (25.8, 33.4), (24.4, 32.6), (18.0, 40.0), (0.9, 41.6))], x - b, x + b, 'weiss', 0.25, **G)
    T = auf((x, v * 9.6, 42.55), (0, v * 0.079, 1))                             # flaches Dach
    N = auf((x, v * 22.25, 37.65), (0, v * 0.76, 0.65))                         # schraege Schulter; y zeigt nach oben oder unten
    s = 1 if N.to_3x3().col[1].z > 0 else -1
    heil = not (f.schaden() and i == 3)
    if heil:
        A.panzerplatte(T, sechseck(7.4), 1.1, 'weiss', 3.2, r=0.17)
    A.dreh(T @ hin(z=1.05), [(5.4, 0), (5.2, 0.5), (4.6, 0.5), (4.6, 0.05)], 'graphit', 6, False)
    if an():
        drehteil([(4.55, 1.25), (3.8, 1.25)], 'licht', wo=W @ T, seiten=6, zu=False, knochen=n, schicht='licht')
    A.panzerplatte(T @ hin(z=1.0), sechseck(3.6), 0.9, 'team' if i in (2, 3) else 'graphit', 0)
    for j in range(3):
        A.kasten(T @ hin(-1.5 + j * 1.5, 0, 1.9), (0.5, 3.6, 0.35), 'stahl', 0.08)
    for a in (-1, 1):                                                           # Zwickel an den Ecken
        for c in (-1, 1):
            P = [(a * 8.3, c * 7.8), (a * 4.9, c * 7.8), (a * 8.3, c * 2.0)]
            A.panzerplatte(T, P if a * c > 0 else P[::-1], 0.7, 'graphit', 0)
    for j, a in enumerate((-5.7, 0, 5.7)):
        A.panzerplatte(N @ hin(a), [(q * 1.0, s * w) for q, w in ((-2.5, -4.2), (2.5, -4.2), (2.5, 2.6), (1.0, 4.2), (-2.5, 4.2))][::s], 0.9, 'team' if j == 1 and i in (2, 3) else 'weiss', 0)
        A.kasten(N @ hin(a, -s * 1.4, 0.9), (2.6, 0.5, 0.4), 'graphit', 0.1)
    if an():
        quader((x, v * 0.75, 42.4), (b * 2 - 1.6, 0.35, 0.7), 'licht', 0, schicht='licht', **G)
    A.kasten(hin(x, v * 1.6, 43.3), (b * 2 - 0.6, 1.2, 0.8), 'graphit', 0.15)
    # Innenseite: Wabenfeld, Rahmen, Leitungen
    I = auf((x, v * 9.6, 40.75), (0, -v * 0.079, -1))
    for a, y in [(a, y) for y in (-5.4, 0.2, 5.8) for a in ((-6.0, 0, 6.0) if y != 0.2 else (-3.0, 3.0))]:
        H = I @ hin(a, y, 0, dreh=30)
        A.dreh(H, [(3.0, 0), (3.0, 0.8), (2.6, 1.1), (2.1, 1.1), (2.1, 0.2)], 'hell', 6, False)
        A.dreh(H, [(1.3, 0), (1.3, 0.9), (0.7, 1.3), (0, 1.3)], 'kupfer', 14)
        if an():
            drehteil([(2.05, 0.45), (1.35, 0.45)], 'licht', wo=W @ H, seiten=6, zu=False, knochen=n, schicht='licht')
    for a in (-8.2, 8.2):
        A.rohr([(x + a, v * 1.6, 41.0), (x + a, v * 17.8, 39.6), (x + a, v * 24.0, 32.8)], 0.5, 'graphit', 7)
    J = auf((x, v * 20.9, 36.6), (0, -v * 0.76, -0.65))
    A.gitter(J, 13.0, 5.0, 16, 'graphit', tief=0.4)
    for d in (-6.4, 6.4):                                                       # Angeln
        A.gelenk((x + d, v * ANGEL[0], ANGEL[1]), 1.3, 2.2, (1, 0, 0))
    A.fertig()


# ---- Zellen --------------------------------------------------------------------------------------------------------
def zelle(i, wrack):
    n, w = f'ZELLE{i + 1:02d}', f'WEAPONA{i + 1:02d}'
    x, y = ORTE[i]
    o = Vector((MITTE.x + x, y, ZMITTE))
    knochen(n, o, 'TURRET')
    knochen(w, o + Vector((0, 0, 8.8)), n)
    k.DREHUNG[w] = (0, -math.sin(math.pi / 4), 0, math.cos(math.pi / 4))      # x nach oben: dorthin fliegt die Rakete
    M = Matrix.Translation(o)
    if wrack:
        z = random.Random(i)
        if z.random() < 0.38:
            return
        M = M @ hin(z.uniform(-1, 1), z.uniform(-1, 1), z.uniform(-3, 4), kipp=z.uniform(-16, 16), roll=z.uniform(-16, 16))
    M = M @ Matrix.Diagonal((1, 1, 0.88, 1))                                     # etwas gedrungener
    H = M @ hin(dreh=30)
    A = Satz(n)
    drehteil([(3.4, -9.8), (4.5, -9.3), (4.95, -8.0), (4.95, -4.6), (4.55, -4.2), (4.55, -3.2), (4.95, -2.8), (4.95, 6.0), (4.5, 6.6), (4.5, 8.4), (4.8, 8.8), (4.6, 9.6), (3.7, 9.6), (3.5, 8.6), (3.5, 1.0), (0, 1.0)],
             'weiss', wo=H, seiten=6, fase=0.1, knochen=n)
    if an():
        drehteil([(4.62, -4.0), (4.62, -3.4)], 'licht', wo=H, seiten=6, zu=False, knochen=n, schicht='licht')
        drehteil([(4.56, 7.0), (4.56, 7.5)], 'licht', wo=H, seiten=6, zu=False, knochen=n, schicht='licht')
        drehteil([(2.4, -10.0), (0, -10.7)], 'licht', wo=M, seiten=16, zu=False, knochen=n, schicht='licht')
    A.dreh(M, [(3.4, -10.4), (3.6, -9.8), (2.5, -9.6)], 'kupfer', 20, False)
    for j in range(6):
        F = M @ hin(dreh=j * 60) @ auf((4.28, 0, 1.6), (1, 0, 0), (0, 0, 1))   # Flaeche, x nach oben
        if j % 2 == i % 2:
            A.panzerplatte(F, [(-3.6, -1.7), (3.4, -1.7), (4.0, -1.0), (4.0, 1.0), (3.4, 1.7), (-3.6, 1.7)], 0.32, 'team' if j == 2 + i % 2 else 'weiss', 0, spalt=0.12)
            A.bolzen(F @ hin(-2.9, 1.1, 0.32), 0.15)
            A.bolzen(F @ hin(-2.9, -1.1, 0.32), 0.15)
        else:
            A.gitter(F @ hin(0.6), 5.4, 2.6, 7, 'graphit', tief=0.3)
        A.kasten(M @ hin(dreh=j * 60) @ hin(4.3, 0, -6.4), (0.5, 2.6, 2.0), 'graphit', 0.1)
        A.rohr([M @ hin(dreh=j * 60 + 30) @ Vector((4.9, 0, -8.0)), M @ hin(dreh=j * 60 + 30) @ Vector((5.0, 0, 5.8))], 0.22, 'graphit', 5)
        A.kasten(M @ hin(dreh=j * 60) @ hin(3.55, 0, 9.0), (0.5, 1.2, 1.4), 'stahl', 0.08)     # Magnetbacken an der Muendung
    A.fertig()
    # Rakete im Schacht; das Spiel blendet nach dem Schuss alles an diesem Knochen aus
    if wrack:
        return
    B = Satz(w, wo=M)
    B.dreh(hin(), [(2.3, 1.2), (2.3, 7.0), (2.0, 8.0), (1.5, 9.4)], 'graphit', 18, False)
    B.dreh(hin(), [(2.32, 5.0), (2.6, 5.1), (2.6, 5.7), (2.32, 5.8)], 'hell', 18, False)
    for j in range(3):
        B.kasten(hin(dreh=j * 120) @ hin(2.7, 0, 3.6), (0.9, 0.3, 3.6), 'hell', 0.06)
    B.fertig()
    drehteil([(1.52, 9.4), (1.4, 10.4), (0.8, 12.0), (0, 13.0)], 'licht', wo=M, seiten=16, zu=False, knochen=w, schicht='ladung')


def zellenblock(wrack):
    knochen('TURRET', MITTE, 'RUMPF')
    T = Satz('TURRET')
    M = Matrix.Translation(MITTE)
    drehteil([(21.2, -0.8), (21.2, 0.2), (20.6, 0.7), (0, 0.7)], 'graphit', wo=M, seiten=48, knochen='TURRET')
    for i in range(40):
        T.kasten(M @ hin(dreh=i * 9) @ hin(20.4, 0, 0.7), (1.2, 1.4, 0.7), 'stahl', 0.1)
    for x, y in ORTE:                                                           # Feldspulen, eine unter jeder Zelle
        if math.hypot(x, y) > 19.0:
            x, y = x * 0.72, y * 0.72
            if any(math.hypot(x - a, y - b) < 3 for a, b in ORTE):
                continue
        T.dreh(M @ hin(x, y, 0.6, dreh=30), [(3.4, 0), (3.4, 0.7), (2.8, 1.0), (2.2, 1.0), (2.2, 0.2)], 'kupfer', 6, False)
        if an():
            drehteil([(2.1, 0.75), (0, 0.9)], 'licht', wo=M @ hin(x, y, 0.2), seiten=14, zu=False, knochen='TURRET', schicht='licht')
    T.fertig()
    for i in range(24):
        zelle(i, wrack)
    knochen('LADUNG01', MITTE, 'TURRET')
    if an():                                                                    # Magnetfelder: duenne Lichtsaeulen von der Scheibe zu den schwebenden Zellen
        for i, (x, y) in enumerate(ORTE):
            p, _, _ = schwebe(i)
            fuss = Vector((x, y, 0)) * min(1, 19.0 / max(1, math.hypot(x, y)))
            ziel = Vector((x, y, ZMITTE - MITTE.z)) + p + Vector((0, 0, -9.0))
            z = (ziel - fuss).normalized()
            drehteil([(1.5, 1.0), (0.42, 5.0), (0.42, (ziel - fuss).length - 4), (1.9, (ziel - fuss).length)], 'licht', wo=M @ auf(fuss, z), seiten=8, zu=False, schicht='ladung', knochen='LADUNG01')['durchscheinend'] = True


# ---- Bewegung ------------------------------------------------------------------------------------------------------
def weich(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def schwebe(i):
    """Wohin die Zelle schwebt: Verschiebung und Kippwinkel (roll um x, kipp um y; alle neigen sich nach vorn und nach aussen)."""
    x, y = ORTE[i]
    q = math.hypot(x, y) / 28
    return Vector((x * 0.36, y * 0.44, 27.0 + 5.0 * (1 - q * q))), math.radians(-13 * y / 16.5), math.radians(9 + 11 * x / 24)


def stellung(b):
    """Alle Knochen zum Bild b des Aufstellens."""
    s, a, d = weich(b / 20), weich((b - 10) / 16), weich((b - 6) / 34)
    K = {('RUMPF', k.w.ANIM_CHANNEL_Z): -3.8 * s, ('AUGE', k.w.ANIM_CHANNEL_Z): 9.0 * weich((b - 30) / 24)}
    for i in range(4):
        K[f'ANKER{i + 1:02d}', k.w.ANIM_CHANNEL_Z] = -4.6 * a
    for i, (_, v) in enumerate(PLATTEN):
        w = -v * math.radians(178) * weich((b - 6 - (i // 2) * 4) / 32) / 2
        K[f'PLATTE{i + 1:02d}', k.w.ANIM_CHANNEL_Q] = (math.sin(w), 0, 0, math.cos(w))
    for i, (x, y) in enumerate(ORTE):
        p, roll, kipp = schwebe(i)
        t0 = 26 + 14 * math.hypot(x, y) / 28                                    # von innen nach aussen: erst hinauf, dann auseinander
        hoch, weit = weich((b - t0) / 30), weich((b - t0 - 12) / 34)
        n = f'ZELLE{i + 1:02d}'
        for art, w in ((k.w.ANIM_CHANNEL_X, p.x * weit), (k.w.ANIM_CHANNEL_Y, p.y * weit), (k.w.ANIM_CHANNEL_Z, p.z * hoch)):
            K[n, art] = w
        K[n, k.w.ANIM_CHANNEL_Q] = drehung(roll * weit, kipp * weit)
    return K


def drehung(roll, kipp):
    q = (Matrix.Rotation(kipp, 3, 'Y') @ Matrix.Rotation(roll, 3, 'X')).to_quaternion()
    return q.x, q.y, q.z, q.w


def bewegung():
    B = [stellung(b) for b in range(BILDER)]
    haupt = [(n, art, [x[n, art] for x in B]) for n, art in B[0]]
    kreis = []
    for (n, art), w in B[-1].items():
        if n.startswith('ZELLE') and art == k.w.ANIM_CHANNEL_Z:                 # die Welle laeuft von hinten nach vorn
            x, y = ORTE[int(n[5:]) - 1]
            kreis.append((n, art, [w + 1.5 * math.sin(math.tau * 2 * b / RUNDE - x / 9.0 + y / 40) for b in range(RUNDE + 1)]))
        else:
            kreis.append((n, art, [w] * (RUNDE + 1)))
    return BILDER, haupt, ('_L', RUNDE + 1, kreis)


def backhaltung():
    """Halb offen und weit auseinander: So bekommen Zellen, Wanne und beide Seiten der Platten Licht in die Textur."""
    H = {}
    for i, (_, v) in enumerate(PLATTEN):
        o = Matrix.Translation(k.KNOCHEN[f'PLATTE{i + 1:02d}'][1])
        H[f'PLATTE{i + 1:02d}'] = o @ Matrix.Rotation(-v * math.radians(55), 4, 'X') @ o.inverted()
    for i, (x, y) in enumerate(ORTE):
        H[f'ZELLE{i + 1:02d}'] = Matrix.Translation((x * 1.6, y * 1.6, 75))
        H[f'WEAPONA{i + 1:02d}'] = H[f'ZELLE{i + 1:02d}']
    return H


def baue(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden)
    knochen('RUMPF', (0, 0, 0))
    wrack = schaden == 2
    S = Satz('RUMPF')
    rumpf(S)
    bug(S)
    heck(S)
    S.fertig()
    for i, (x, v) in enumerate(KISSEN):
        kissen(i, x, v, wrack)
    for i, (x, v) in enumerate(PLATTEN):
        platte(i, x, v, wrack)
    zellenblock(wrack)
    f.rauch((-50, 6, 38), (-20, -8, 44), (4, 6, 44), (40, 4, 30))
    if schaden < 2:
        for v in (1, -1):
            schrift('24', auf((40.0, v * 18.4, 21.0), (0.05, v * 0.95, 0.31), (-v, 0, 0)), 3.4, knochen='RUMPF')


if __name__ == '__main__':
    f.haupt('JGMHAG', baue, bewegung, dict(abstand=270, hoehe=22), backhaltung=backhaltung)
