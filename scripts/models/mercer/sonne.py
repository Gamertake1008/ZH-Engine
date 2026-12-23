"""Sonne, schwere Artillerie von General Mercer: Achtradtraeger mit einer kleinen kuenstlichen Sonne unter sechs Panzerblaettern.

  blender -b --factory-startup -P sonne.py -- <Ordner> <Zustand 0|1|2> 0 [groesse] [proben] [schaubild.png]      Modelle JGMSON, JGMSOND, JGMSONE

Die Bewegung im Modell (75 Bilder): Stuetzen fahren seitlich aus und setzen auf, die Blaetter klappen auf, der Kern faehrt hoch. Bild 0 = Fahrt, letztes Bild = schussbereit.
JGMSON_L (120 Bilder, laeuft im Kreis): alles offen, die Ringe drehen sich um den Kern.
Knochen: TURRET dreht den Kranz mit der Zieloptik, BLATT01-06, HEBER, RING01 (aussen) und RING02 (innen), LADUNG01 kleiner und LADUNG02 grosser Kern (das Spiel zeigt
nur einen davon), KERN Mitte der Sonne, STUETZE01-04 mit FUSS01-04, TIRE01-08 Raeder von vorn nach hinten, ungerade links.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import fahrwerk as f  # noqa: E402
from baukasten import Matrix, Vector, drehteil, knochen, kugel, quader, reifen, zug  # noqa: E402
from detail import Satz, auf, hin  # noqa: E402
from feinheit import schrift  # noqa: E402
from laserfahrzeug import umriss  # noqa: E402
from teile import an, leuchte  # noqa: E402

VORN = Matrix.Rotation(1.5708, 4, 'Y')
ACHSEN = (41.0, 20.0, -20.0, -41.0)
R, SPUR = 8.8, 19.6
MITTE = Vector((-15.0, 0, 0))                                 # Drehpunkt des Kranzes
KERN = 34.0                                                   # Hoehe des Kerns in Fahrt
HUB = 13.0
ANGEL = (17.4, 27.6)                                          # Angel der Blaetter: Abstand von der Mitte, Hoehe
AUF = math.radians(84)
STUETZEN = ((0.0, 1), (0.0, -1), (-54.5, 1), (-54.5, -1))
WEIT, TIEF = 13.0, 6.2                                        # so weit fahren die Stuetzen aus und die Fuesse herunter
BILDER, RUNDE = 75, 120


def fahrgestell(S):
    quader((-4, 0, 10.6), (108, 17, 6.4), 'graphit', 0.4)
    for v in (1, -1):
        S.kasten(hin(-4, v * 9.0, 9.4), (106, 1.3, 4.0), 'graphit', 0.15)
        S.reihe((46, v * 9.7, 9.4), (-54, v * 9.7, 9.4), 34, (0, v, 0), 0.2)
    S.rohr([(ACHSEN[0], 0, R - 1.6), (ACHSEN[-1], 0, R - 1.6)], 1.0, 'stahl', 10)
    for i, x in enumerate(ACHSEN):
        S.dreh(hin(x, 0, R), [(0, -3.6), (2.8, -2.3), (3.6, 0), (2.8, 2.3), (0, 3.6)], 'graphit', 18)
        S.rohr([(x, -SPUR + 2, R), (x, SPUR - 2, R)], 1.4, 'graphit', 12)
        for v in (1, -1):
            f.rad_fein(f'TIRE{i * 2 + (1 if v > 0 else 2):02d}', x, v * SPUR, R, 8.6)
            for a in (-2.8, 2.8):
                S.feder((x + a, v * 13.2, R + 0.6), (x + a * 1.2, v * 11.4, R + 9.4), 1.2)
            S.rohr([(x - 10, v * 8.2, 7.6), (x - 1.2, v * 13.6, R - 0.6)], 0.7, 'stahl', 8)
    # Kotfluegel: je zwei Raeder unter einer kantigen Haube mit Falz, Schrauben, Gummi
    for a, b in ((41, 20), (-20, -41)):
        P = [(a + 12.0, 11.4), (a + 9.6, 19.0), (a + 5.0, 21.2), (b - 5.0, 21.2), (b - 9.6, 19.0), (b - 12.0, 11.4), (b - 10.9, 11.4), (b - 8.8, 18.2), (b - 4.6, 20.1), (a + 4.6, 20.1), (a + 8.8, 18.2), (a + 10.9, 11.4)]
        m = (a + b) / 2
        for v in (1, -1):
            f.wange(P, v * 11.0, v * 24.0, 'weiss', 0.18)
            f.wange([(m + (x - m) * 1.012, z + 0.2) for x, z in P[:6]] + [(m + (x - m) * 0.99, z - 0.5) for x, z in P[6:]], v * 23.9, v * 24.9, 'graphit', 0.12)
            for z in (13.4, 23.0):
                S.reihe((a + 4, v * z, 21.3), (b - 4, v * z, 21.3), 12, r=0.18)
            # Schuerze zwischen den Raedern
            A = auf((m, v * 24.0, 15), (0, v, 0))
            S.panzerplatte(A, umriss(A, [(m - 2.6, 9.0), (m + 2.6, 9.0), (m + 6.6, 19.6), (m - 6.6, 19.6)]), 0.9, 'weiss', 2.4)
            S.kasten(hin(b - 12.3, v * (SPUR - 0.4), 8.6, kipp=8), (0.35, 8.4, 6.0), 'gummi', 0.08)
            S.oese(auf((a - 1, v * 24.9, 20.5), (0, v, 0)))
    knochen('TREADFX01', (-46, SPUR, 0))
    knochen('TREADFX02', (-46, -SPUR, 0))
    knochen('TREADFX03', (34, SPUR, 0))
    knochen('TREADFX04', (34, -SPUR, 0))


def kabine(S):
    f.rumpf([(58.4, 11.4, 17.0), (59.4, 14.4, 17.6), (56.0, 23.4, 18.0), (47.6, 33.4, 15.4), (33.0, 34.0, 15.6), (31.0, 31.6, 16.8), (31.0, 21.2, 17.4), (52.8, 21.2, 18.0), (53.4, 11.4, 17.0)], 'weiss', 0.28)
    F = auf((51.8, 0, 28.4), (0.766, 0, 0.643))                 # geneigte Frontscheiben
    for v in (1, -1):
        S.panzerplatte(F @ hin(0.2, v * 7.2, 0), [(-5.2, -6.6), (4.6, -6.6), (4.6, 7.4), (-5.2, 6.4)], 0.6, 'graphit', 2.2, r=0.18)
        S.kasten(F @ hin(-0.3, v * 7.0, 0.68), (6.4, 9.6, 0.18), 'glas', 0.05)
        S.panzerplatte(F @ hin(-4.6, v * 7.0, 0.5), [(-1.0, -5.6), (1.0, -5.6), (1.0, 5.6), (-1.0, 5.6)], 0.8, 'weiss', 2.6, r=0.15)     # Klappblende
        S.rohr([F @ Vector(p) for p in ((4.0, v * 3.0, 0.9), (1.0, v * 6.4, 1.0), (-2.6, v * 7.2, 0.9))], 0.13, 'graphit', 5)
        T = auf((40.4, v * 16.6, 27.4), (0, v, 0.13), (-v, 0, 0))
        S.tuer(T, 10.4, 10.6, 'weiss')
        S.kasten(hin(40.4, v * 17.4, 21.8), (9.0, 3.0, 0.5), 'graphit', 0.1)
        S.riffel(hin(40.4, v * 20.6, 21.2), 15.0, 5.4)
        S.rohr([(50.6, v * 16.4, 27.0), (53.0, v * 21.2, 28.4), (53.0, v * 21.2, 24.0)], 0.26, 'graphit', 6)
        S.kasten(hin(52.6, v * 21.6, 25.8), (0.8, 3.0, 4.6), 'graphit', 0.2)
        S.kasten(hin(52.1, v * 21.6, 25.8), (0.14, 2.4, 3.8), 'glas')
        # Bug: Scheinwerfer im Schutzrahmen, Kotschutz, Haken
        S.kasten(hin(58.4, v * 13.0, 18.6), (1.8, 7.4, 4.0), 'graphit', 0.3)
        for y in (11.3, 14.6):
            S.lampe(hin(59.2, v * y, 18.8), 1.25, korb=False)
        S.rohr([(59.0, v * 9.6, 16.8), (61.0, v * 9.6, 17.4), (61.0, v * 9.6, 20.4), (61.0, v * 16.6, 20.4), (61.0, v * 16.6, 17.4), (59.0, v * 16.6, 16.8)], 0.26, 'stahl', 7, 3)
        S.kasten(hin(60.0, v * 6.8, 11.2), (2.6, 1.5, 3.0), 'graphit', 0.2)
        S.rohr([(61.4 + 1.5 * math.cos(q), v * 6.8, 10.8 + 1.3 * math.sin(q)) for q in (math.tau * j / 14 for j in range(15))], 0.36, 'stahl', 7)
        for i in range(4):
            S.kasten(hin(60.9, v * (9.0 + i * 2.5), 13.4, roll=v * 38), (0.16, 1.0, 3.4), 'gelb')
        S.nebel(hin(46.4, v * 13.0, 34.0, dreh=v * 24), 4, 2)
        S.panzerplatte(hin(40.0, v * 8.0, 33.95), [(-6.4, -5.2), (6.2, -5.2), (6.2, 5.2), (-6.4, 5.2)], 0.5, 'team' if v > 0 else 'weiss', 2.8)
        S.gitter(auf((31.0, v * 9.6, 27.4), (-1, 0, 0), (0, 1, 0)), 10.0, 7.0, 9, 'graphit')
        # Wangenpanzer: abgesetzte Platten an Bug und Seite, Trittleiter, Luftansaugung, Staukasten hinter der Tuer
        B = auf((58.0, v * 8.4, 21.6), (0.94, 0, 0.35), (0, 1, 0))
        S.panzerplatte(B, [(-6.0, -1.5), (6.0, -1.5), (5.4, 1.5), (-5.4, 1.5)], 0.7, 'team' if v < 0 else 'weiss', 2.4, r=0.17)
        A = auf((50.0, v * 18.2, 24.8), (0, v, 0.06))
        S.panzerplatte(A, umriss(A, [(47.4, 21.8), (54.6, 21.8), (53.6, 24.6), (48.6, 31.0), (47.4, 31.0)]), 0.8, 'weiss', 2.2, r=0.18)
        A = auf((33.4, v * 16.4, 27.4), (0, v, 0.13))
        S.panzerplatte(A, [(-1.7, -5.0), (1.7, -5.0), (1.7, 5.0), (-1.7, 5.0)], 0.8, 'weiss', 2.4, r=0.17)
        S.filter(hin(35.4, v * 12.4, 34.0), 5.2, 3.2, 3.0, 'graphit')
        for z in (12.2, 15.0, 17.8):
            S.rohr([(53.4, v * 17.6, z), (53.4, v * 19.6, z), (56.6, v * 19.6, z), (56.6, v * 17.6, z)], 0.3, 'stahl', 7, 3)
        S.seil([(60.9, v * 2.0, 15.0), (61.4, v * 5.0, 14.4), (61.3, v * 9.0, 14.8), (61.0, v * 12.0, 15.2)], 0.28)
    S.dreh(hin(60.4, 0, 16.4, roll=90), [(1.6, -3.0), (1.6, -2.6), (0.9, -2.5), (0.9, 2.5), (1.6, 2.6), (1.6, 3.0), (0, 3.0)], 'stahl', 16)      # Winde
    S.panzerplatte(hin(34.0, 0, 33.95), [(-1.4, -2.3), (12.0, -2.3), (12.0, 2.3), (-1.4, 2.3)], 0.5, 'weiss', 2.2)
    S.kasten(hin(60.0, 0, 13.4), (1.8, 38.0, 4.0), 'graphit', 0.4)
    S.maschen(auf((58.1, 0, 18.8), (1, 0, 0.34), (0, 1, 0)), 16.0, 4.4, 0.8)
    S.luke(hin(37.4, 8.0, 34.4), 2.9, 'weiss', 5)
    S.dreh(hin(37.6, -8.0, 34.4), [(2.6, 0), (2.6, 0.9), (2.0, 1.4), (0, 1.4)], 'graphit', 22)          # MG-Drehkranz
    S.mg(hin(38.4, -8.0, 37.4), 9.0)
    S.rohr([(37.6, -8.0, 35.6), (37.6, -8.0, 36.8)], 0.7, 'graphit', 10)
    for i in range(6):
        S.lampe(hin(47.0, -7.5 + i * 3.0, 34.6), 0.9, korb=False)
    S.rohr([(46.4, -9.0, 33.6), (46.4, 9.0, 33.6)], 0.3, 'graphit', 6)
    S.antenne(hin(33.0, 13.6, 33.6), 19)
    S.antenne(hin(33.0, -13.6, 33.6), 15)


def aufbau(S):
    # Deck mit abgeschraegten Seiten
    f.rumpf([(30.4, 16.0, 11.0), (30.4, 23.0, 20.4), (28.6, 24.4, 19.6), (-52.6, 24.4, 19.6), (-56.0, 22.4, 18.6), (-57.4, 14.0, 12.0), (-50.0, 13.0, 11.0)], 'weiss', 0.28)
    # Stromerzeuger hinter der Kabine: zwei Geblaese unter Gittern, Rippen, armdicke Kabel zum Kranz
    f.rumpf([(28.4, 24.2, 16.4), (27.6, 26.4, 15.4), (12.4, 26.4, 15.4), (10.6, 24.2, 16.4)], 'graphit', 0.25)
    for v in (1, -1):
        S.geblaese(hin(20.0, v * 7.6, 26.2), 6.4, 2.4, 11, 'weiss')
        S.gitter(auf((20.0, v * 15.8, 25.3), (0, v, 0.4)), 12.0, 1.8, 14, 'hell', tief=0.3)
        for i, y in enumerate((3.0, 6.2, 9.4)):
            S.rohr([(11.6, v * y, 25.0), (8.4, v * (y + 0.6), 25.8), (5.6, v * (y + 0.4), 25.2), (3.8, v * y, 24.4)], 0.85, 'gummi' if i != 1 else 'kupfer', 10, 6)
            S.dreh(auf((9.6, v * (y + 0.4), 25.5), (1, 0, -0.2)), [(1.15, -0.5), (1.15, 0.5), (0.8, 0.5)], 'stahl', 14, False)
        # Seitenwand: Staukaesten, Kondensatoren, Leitungen
        for i, x in enumerate((23.0, 9.4)):
            A = auf((x, v * 20.1, 22.2), (0, v, 0))
            S.panzerplatte(A, [(-5.8, -1.3), (5.8, -1.3), (5.8, 1.7), (-5.8, 1.7)], 0.5, 'team' if i == 0 else 'weiss', 2.6, r=0.17)
        S.leitung([(29, v * 18.4, 24.5), (10, v * 18.4, 24.5), (3, v * 17.6, 24.5)], 0.3, 'stahl', 3.6)
        S.kiste(hin(1.0, v * 15.0, 24.3), (9.0, 4.0, 2.8), 'graphit', 2)
        S.kiste(hin(-47.6, v * 14.6, 24.3), (8.6, 6.4, 4.0), 'weiss', 2)
        S.plane(hin(-41.0, v * 17.6, 24.3), 8.0, 1.5)
        S.loescher(hin(6.6, v * 18.8, 24.6))
        # Heck: Kuehler, Rueckleuchten, Leiter
        B = auf((-56.8, v * 9.4, 18.4), (-1, 0, -0.16), (0, 1, 0))
        S.gitter(B, 9.6, 6.0, 12, 'hell', tief=0.6)
        S.dreh(auf((-56.4, v * 16.0, 20.8), (-1, 0, -0.1)), [(1.0, 0), (1.0, 0.7), (0.7, 0.8), (0, 0.9)], 'rot', 14)
        S.dreh(auf((-56.8, v * 16.0, 18.0), (-1, 0, -0.1)), [(0.8, 0), (0.8, 0.6), (0.5, 0.7), (0, 0.8)], 'gelb', 12)
        S.kanister(hin(-54.4, v * 9.2, 24.4, dreh=90), 'graphit')
        S.oese(hin(-52.0, v * 18.4, 24.4))
        S.schaufel(hin(-30.0, v * 23.2, 21.5))
    leuchte((-57.0, 0, 20.6), (0.4, 8.0, 0.6))
    S.riffel(hin(-51.4, 0, 24.4), 7.6, 14.0)
    S.riffel(hin(29.0, 0, 26.4), 2.0, 26.0)
    S.panzerplatte(hin(-42.4, 0, 24.3), [(-4.6, -9.6), (3.6, -9.6), (5.4, -4.0), (5.4, 4.0), (3.6, 9.6), (-4.6, 9.6)], 0.5, 'weiss', 2.6)
    for v in (1, -1):
        S.gitter(hin(-42.6, v * 6.0, 24.8), 6.4, 4.6, 8, 'graphit', tief=0.4)
        S.rohr([(-39.0, v * 11.0, 24.6), (-42.0, v * 11.4, 25.4), (-46.4, v * 11.2, 25.4), (-49.6, v * 11.0, 24.6)], 0.6, 'kupfer', 9, 6)
    S.deckel(hin(-42.4, 0, 24.8, dreh=90), 5.0, 6.0)
    S.seil([(-52, 18.8, 25.0), (-46, 19.0, 24.9), (-40, 19.1, 24.9), (-34, 19.0, 25.0)], 0.3)
    # Wanne des Kerns: Kranz mit Zaehnen und Schrauben auf dem Deck
    M = Matrix.Translation(MITTE)
    drehteil([(21.4, 23.6), (21.4, 25.2), (20.4, 26.0), (15.4, 26.0), (15.0, 23.4)], 'graphit', wo=M, seiten=48, zu=False)
    for i in range(60):
        S.kasten(M @ hin(dreh=i * 6) @ hin(21.5, 0, 24.7), (0.9, 1.0, 1.4), 'stahl', 0.1)
    for i in range(36):
        S.bolzen(M @ hin(dreh=i * 10 + 5) @ hin(20.6, 0, 25.9), 0.24)
    drehteil([(15.4, 21.0), (15.4, 21.4), (0, 21.4)], 'schwarz', wo=M, seiten=32)
    # Stuetzen: Traeger faehrt seitlich heraus, der Fuss danach nach unten
    for i, (x, v) in enumerate(STUETZEN):
        n, g = f'STUETZE{i + 1:02d}', f'FUSS{i + 1:02d}'
        knochen(n, (x, v * 20.0, 12.4))
        knochen(g, (x, v * 26.4, 12.4), n)
        quader((x, v * 14.6, 12.4), (8.0, 12.0, 6.6), 'graphit', 0.35)
        S.kasten(hin(x, v * 20.6, 12.4), (8.8, 1.2, 7.4), 'weiss', 0.2)
        for a in (-3.6, 3.6):
            for z in (-2.8, 2.8):
                S.bolzen(auf((x + a, v * 21.2, 12.4 + z), (0, v, 0)), 0.3)
        A, B = Satz(n), Satz(g)
        quader((x, v * 16.4, 12.4), (5.6, 19.0, 4.4), 'weiss', 0.3, knochen=n)
        for a in (-1, 1):
            A.rohr([(x + a * 1.8, v * 8.0, 15.1), (x + a * 1.8, v * 24.0, 15.1)], 0.42, 'stahl', 9)
            for j in range(5):
                A.kasten(hin(x + a * 2.84, v * (8.6 + j * 3.2), 12.4, roll=v * 34), (0.12, 1.1, 4.0), 'gelb')
        quader((x, v * 26.4, 12.8), (6.4, 4.6, 7.0), 'graphit', 0.35, knochen=n)
        A.dreh(hin(x, v * 26.4, 16.2), [(2.2, 0), (2.2, 1.6), (1.7, 2.2), (0, 2.2)], 'graphit', 18)
        A.rohr([(x + 2.0, v * 26.0, 17.4), (x + 3.0, v * 22.0, 18.6), (x + 1.8, v * 17.0, 15.6)], 0.32, 'gummi', 7, 5)
        A.dreh(auf((x, v * 28.7, 13.6), (0, v, 0)), [(1.0, 0), (1.0, 0.4), (0.7, 0.6), (0, 0.6)], 'rot', 12)
        B.rohr([(x, v * 26.4, 17.0), (x, v * 26.4, 7.6)], 1.35, 'stahl', 16)
        drehteil([(3.0, 6.2), (5.2, 6.4), (5.2, 7.2), (2.2, 8.8), (0, 8.8)], 'graphit', wo=hin(x, v * 26.4), seiten=8, fase=0.1, knochen=g)
        for j in range(8):
            B.kasten(hin(x, v * 26.4, 7.7, dreh=j * 45) @ hin(3.2, 0, 0.2), (2.6, 0.5, 1.6), 'stahl', 0.08, (0.4, 1))
        A.fertig()
        B.fertig()


def blatt(i, wrack):
    """Ein Panzerblatt: aussen Platten und Rippen, innen kupferne Spiegelkacheln mit Lichtfugen."""
    n, w = f'BLATT{i + 1:02d}', 30 + i * 60
    q = math.radians(w)
    M = Matrix.Translation(MITTE) @ Matrix.Rotation(q, 4, 'Z')
    knochen(n, M @ Vector((ANGEL[0], 0, ANGEL[1])), 'TURRET')
    if wrack and i in (1, 4):
        return
    W = M
    if wrack:
        o = Vector((ANGEL[0], 0, ANGEL[1]))
        W = M @ Matrix.Translation(o) @ Matrix.Rotation(math.radians((60, 0, 118, 24, 0, 96)[i]), 4, 'Y') @ Matrix.Translation(-o)
    G = dict(wo=W, knochen=n)
    A = Satz(n, wo=W)
    aussen = [(17.2, 28.6), (19.4, 32.0), (19.8, 37.0), (17.4, 43.0), (12.0, 48.0), (5.0, 50.6), (1.6, 51.0)]
    innen = [(1.6, 49.8), (4.6, 49.4), (11.2, 46.9), (16.2, 42.3), (18.4, 36.9), (18.0, 32.4), (16.2, 29.4)]
    drehteil(aussen + innen + aussen[:1], 'weiss', seiten=6, a0=-28.6, a1=28.6, fase=0.12, **G)
    # Kanten, Mittelrippe, aufgesetzte Platten je Zone
    for v in (-28.0, 28.0):
        A.rohr([Matrix.Rotation(math.radians(v), 4, 'Z') @ Vector((r + 0.25, 0, z + 0.1)) for r, z in aussen], 0.36, 'graphit', 7)
    f.wange([(r + 0.1, z) for r, z in aussen[1:6]] + [(r + 1.2, z + 0.9) for r, z in aussen[1:6]][::-1], -0.8, 0.8, 'graphit', 0.1, **G)
    for j, (a, b) in enumerate(zip(aussen[1:5], aussen[2:6])):
        m = Vector(((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2))
        l = Vector((b[0] - a[0], 0, b[1] - a[1]))
        nrm = Vector((l.z, 0, -l.x)).normalized()
        for v in (-1, 1):
            D = Matrix.Rotation(math.radians(v * 14.4), 4, 'Z')
            P = auf(D @ (m + nrm * -0.15), (D @ nrm), (D @ l))
            h = l.length / 2 - 0.35
            ba, bb = a[0] * 0.196, b[0] * 0.196
            s = 1 if (P.to_3x3().col[1]).z >= 0 else 1
            A.panzerplatte(P, [(-h, -ba * s), (h, -bb * s), (h, bb * s), (-h, ba * s)], 0.75, 'team' if j == 1 and i % 2 == 0 else 'weiss', 2.3, r=0.17)
            if j == 0:
                A.gitter(P @ hin(0, 0, 0.7), h * 1.1, ba * 1.1, 6, 'graphit', tief=0.35)
            if j == 2:
                A.griff(P @ hin(0, 0, 0.8, dreh=90), 2.2, 0.6)
    # Innenseite: Spiegelkacheln und Lichtfugen
    for j, (a, b) in enumerate(zip(innen[1:6], innen[2:7])):
        m, l = Vector(((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2)), Vector((b[0] - a[0], 0, b[1] - a[1]))
        nrm = Vector((l.z, 0, -l.x)).normalized()
        if nrm.x > 0:
            nrm = -nrm
        teile = max(1, round(m.x * 0.95 / 4.2))
        for t in range(teile):
            D = Matrix.Rotation(math.radians(-26 + 52 * (t + 0.5) / teile), 4, 'Z')
            A.kasten(auf(D @ (m + nrm * 0.25), D @ nrm, D @ l), (l.length * 0.90, m.x * 0.86 / teile, 0.5), 'kupfer', 0.10)
    if an():
        for v in (-9.0, 9.0):
            D = Matrix.Rotation(math.radians(v), 4, 'Z')
            zug([(D @ Vector((r - 0.55, 0, z - 0.25)), 0.22, 0.22) for r, z in innen[1:6]], 'licht', seiten=5, schicht='licht', **G)
    # Angel: Trommel, Arme und Zylinder
    for v in (-1, 1):
        A.gelenk((ANGEL[0], v * 5.4, ANGEL[1]), 1.5, 1.7)
        A.kasten(hin(ANGEL[0] + 0.8, v * 5.4, ANGEL[1] + 2.2, kipp=22), (1.6, 2.2, 4.4), 'graphit', 0.25)
        A.rohr([(ANGEL[0] + 2.0, v * 2.4, ANGEL[1] + 0.6), (19.9, v * 2.4, 33.4)], 0.7, 'graphit', 10)
        A.rohr([(19.6, v * 2.4, 32.4), (20.6, v * 2.2, 37.0)], 0.4, 'stahl', 9)
    A.fertig()


def kern(wrack):
    knochen('TURRET', MITTE + Vector((0, 0, 26.0)))
    T = Satz('TURRET')
    M = Matrix.Translation(MITTE)
    q = dict(knochen='TURRET')
    drehteil([(19.6, 26.1), (19.6, 27.0), (18.8, 27.6), (13.6, 27.6), (13.0, 26.1)], 'weiss', wo=M, seiten=48, zu=False, **q)
    for i in range(12):
        T.kasten(M @ hin(dreh=i * 30) @ hin(16.6, 0, 27.8), (3.4, 2.0, 0.8), 'graphit', 0.15)
    if an():
        drehteil([(13.4, 27.0), (13.1, 27.8), (12.8, 27.0)], 'licht', wo=M, seiten=40, zu=False, schicht='licht', **q)
    # Zieloptik vorn am Kranz: Ausleger, Kopf mit grosser Linse, zwei kleinen Augen und Richtantenne
    X = MITTE.x
    T.kasten(hin(X + 21.4, 0, 27.6), (6.0, 5.0, 2.0), 'graphit', 0.3)
    f.rumpf([(X + 26.8, 27.4, 3.0), (X + 27.6, 30.4, 3.2), (X + 25.2, 33.4, 2.8), (X + 20.6, 33.4, 2.8), (X + 19.8, 28.4, 3.4), (X + 21.8, 27.0, 3.2)], 'weiss', 0.3, **q)
    O = hin(X + 27.0, 0, 30.2) @ VORN
    T.dreh(O, [(2.4, 0), (2.4, 1.6), (1.9, 1.6), (1.7, 0.6), (0, 0.4)], 'graphit', 26)
    T.dreh(O @ hin(z=0.45), [(1.7, 0), (1.2, 0.4), (0, 0.6)], 'glas', 22)
    for v in (1, -1):
        T.dreh(hin(X + 26.6, v * 2.0, 32.4) @ VORN, [(0.7, 0), (0.7, 0.9), (0.5, 0.9), (0.4, 0.4), (0, 0.4)], 'glas', 14)
        T.panzerplatte(auf((X + 23.4, v * 3.05, 30.6), (0, v, 0)), [(-2.0, -1.4), (2.0, -1.4), (2.0, 1.4), (-2.0, 1.4)], 0.35, 'team', 1.6, r=0.14)
    T.fertig()
    for i in range(6):
        blatt(i, wrack)
    # Heber mit Gabel, zwei Kardanringe, Kern
    knochen('HEBER', MITTE + Vector((0, 0, KERN)), 'TURRET')
    knochen('RING01', MITTE + Vector((0, 0, KERN)), 'HEBER')
    knochen('RING02', MITTE + Vector((0, 0, KERN)), 'RING01')
    knochen('KERN', MITTE + Vector((0, 0, KERN)), 'HEBER')
    knochen('LADUNG01', MITTE + Vector((0, 0, KERN)), 'HEBER')
    knochen('LADUNG02', MITTE + Vector((0, 0, KERN)), 'HEBER')
    C = Matrix.Translation(MITTE + Vector((0, 0, KERN)))
    if wrack:
        C = C @ Matrix.Translation((2, 1, -3)) @ Matrix.Rotation(0.5, 4, 'X')
    H = Satz('HEBER', wo=C)
    h = dict(knochen='HEBER', wo=C)
    drehteil([(3.2, -20.0), (3.2, -14.8), (4.6, -14.0), (4.6, -12.8), (2.4, -11.6), (0, -11.6)], 'graphit', seiten=20, **h)
    H.rohr([(0, 0, -20), (0, 0, -14)], 3.4, 'stahl', 18)
    for z in (-19, -17.6, -16.2):
        H.dreh(hin(z=z), [(3.4, 0), (3.8, 0.1), (3.8, 0.6), (3.4, 0.7)], 'graphit', 18, False)
    for v in (1, -1):
        zug([((0, v * 2.0, -12.8), 1.8, 1.2), ((0, v * 9.0, -10.6), 1.7, 1.1), ((0, v * 12.6, -6.0), 1.5, 1.0), ((0, v * 13.4, 0.8), 1.4, 0.9)], 'weiss', seiten=8, eck=0.4, quer=(1, 0, 0), **h)
        H.gelenk((0, v * 13.2, 0), 1.7, 1.1)
        H.rohr([(1.4, v * 3.0, -12.2), (1.9, v * 9.4, -9.6), (1.7, v * 12.6, -5.4), (1.2, v * 13.0, -1.6)], 0.4, 'kupfer', 8, 6)
        for t in ((0, v * 6.0, -10.6), (0, v * 11.4, -6.6)):
            H.kasten(hin(*t), (3.9, 1.6, 1.0), 'graphit', 0.15)
    H.fertig()
    for name, r, d, achse in (('RING01', 11.6, 0.75, 'Y'), ('RING02', 9.6, 0.62, 'X')):
        P = Satz(name, wo=C)
        dreh = Matrix.Rotation(math.radians(35 if achse == 'Y' else -40), 4, achse)
        if wrack and name == 'RING02':
            continue
        drehteil([(r - d, -d * 1.5), (r + d, -d * 1.5), (r + d, d * 1.5), (r - d, d * 1.5), (r - d, -d * 1.5)], 'weiss' if achse == 'Y' else 'graphit', seiten=48, fase=0.12, wo=C @ dreh, knochen=name)
        for i in range(12):
            P.kasten(dreh @ hin(dreh=i * 30 + 15) @ hin(r + d * 0.4, 0, 0), (d * 2.0, 1.9, d * 3.7), 'graphit' if achse == 'Y' else 'kupfer', 0.12)
            P.bolzen(dreh @ hin(dreh=i * 30) @ hin(r, 0, d * 1.5), 0.2)
        for v in (0, 180):                                    # Achszapfen und Magnetkoepfe, die nach innen zeigen
            q_ = 90 if achse == 'Y' else 0
            P.dreh(dreh @ hin(dreh=v + q_) @ hin(r + d) @ VORN, [(0.8, -0.4), (0.8, 1.0), (0, 1.0)], 'stahl', 14)
            P.dreh(dreh @ hin(dreh=v + q_ + 90) @ hin(r - d) @ VORN @ Matrix.Rotation(math.pi, 4, 'X'), [(1.1, -0.2), (1.1, 0.6), (0.5, 1.4), (0, 1.4)], 'kupfer', 14)
        if an():
            drehteil([(r - d - 0.12, -0.3), (r - d - 0.12, 0.3)], 'licht', seiten=40, zu=False, schicht='licht', wo=C @ dreh, knochen=name)
        P.fertig()
    if an():
        for r, n in ((4.6, 'LADUNG01'), (7.4, 'LADUNG02')):                    # durchscheinend: innen glueht es weiss (Partikel SonneWeiss und SonneGlut)
            kugel((0, 0, 0), r, 'licht', 30, 20, wo=C, schicht='ladung', knochen=n)['durchscheinend'] = True


def weich(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def stellung(b):
    """Alle Knochen zum Bild b des Aufstellens."""
    s = weich(b / 24)
    fuss, blaetter, hub = weich((b - 18) / 20), weich((b - 28) / 36), weich((b - 42) / 32)
    K = {}
    for i, (x, v) in enumerate(STUETZEN):
        K[f'STUETZE{i + 1:02d}', k.w.ANIM_CHANNEL_Y] = v * WEIT * s
        K[f'FUSS{i + 1:02d}', k.w.ANIM_CHANNEL_Z] = -TIEF * fuss
    for i in range(6):
        q, a = math.radians(30 + i * 60), AUF * blaetter / 2
        K[f'BLATT{i + 1:02d}', k.w.ANIM_CHANNEL_Q] = (-math.sin(q) * math.sin(a), math.cos(q) * math.sin(a), 0, math.cos(a))
    K['HEBER', k.w.ANIM_CHANNEL_Z] = HUB * hub
    return K


def bewegung():
    B = [stellung(b) for b in range(BILDER)]
    haupt = [(n, art, [x[n, art] for x in B]) for n, art in B[0]]
    kreis = [(n, art, [w] * (RUNDE + 1)) for (n, art), w in B[-1].items()]
    halb = [math.pi * b / RUNDE for b in range(RUNDE + 1)]
    kreis.append(('RING01', k.w.ANIM_CHANNEL_Q, [(0, math.sin(a), 0, math.cos(a)) for a in halb]))
    kreis.append(('RING02', k.w.ANIM_CHANNEL_Q, [(math.sin(2 * a), 0, 0, math.cos(2 * a)) for a in halb]))
    return BILDER, haupt, ('_L', RUNDE + 1, kreis)


def baue(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden)
    S = Satz()
    fahrgestell(S)
    kabine(S)
    aufbau(S)
    S.fertig()
    kern(schaden == 2)
    f.rauch((-40, 8, 26), (22, -8, 27), (-14, 4, 36), (44, 6, 26))
    if schaden < 2:
        for v in (1, -1):
            schrift('SOL', auf((-33.0, v * 24.95, 15.0), (0, v, 0), (-v, 0, 0)), 3.6)


if __name__ == '__main__':
    f.haupt('JGMSON', baue, bewegung, dict(abstand=270, hoehe=22))
