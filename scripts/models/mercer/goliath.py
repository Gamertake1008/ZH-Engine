"""Goliath, schwerster Panzer von General Mercer: vier einzelne Kettenlaufwerke, riesiger Turm, doppelte Schienenkanone.

  blender -b --factory-startup -P goliath.py -- <Ordner> <Zustand 0|1|2> 0 [groesse] [proben] [schaubild.png]      Modelle JGMGOL, JGMGOLD, JGMGOLE

Knochen: TURRET dreht, TURRETEL neigt, BARREL01/02 stossen zurueck, WEAPONA01/02 Muendungen, TURRETFX01/02 Muendungsfeuer, LADUNG01-12 Spulen, die nur
beim Aufladen leuchten (01-06 linkes, 07-12 rechtes Rohr, von hinten nach vorn), FUNKEN01/02 Mitte der Schienen (Entladungen), SPEICHER01/02 Energiespeicher am Turmheck,
TREADSL01/02 und TREADSR01/02 Ketten (vorn 1, hinten 2).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import fahrwerk as f  # noqa: E402
from baukasten import Matrix, Vector, drehteil, knochen, lage, quader  # noqa: E402
from detail import Satz, auf, hin  # noqa: E402
from feinheit import schrift  # noqa: E402
from laserfahrzeug import umriss  # noqa: E402
from teile import an, leuchte  # noqa: E402

VORN = Matrix.Rotation(1.5708, 4, 'Y')
DREH = Vector((-6, 0, 28.6))
NEIG = Vector((12, 0, 39.6))
ROHR_Y = 8.6                                                   # Abstand der Rohre von der Mitte
MUND = 97.0
SPULEN = (42.0, 50.4, 58.8, 67.2, 75.6, 84.0)
KETTE0, KETTE1 = 18.6, 32.2                                   # Kette innen und aussen
BUG = Vector((9.0, 0, 22.5)).normalized()                     # Normale der Bugplatte


def bug(x):
    return 28.4 - max(0, x - 36) * 0.4


def laufwerk(S, v, mitte, nr):
    """Ein Kettenlaufwerk mit Panzerhaube, Schuerzen und Federung; mitte = x der Mitte."""
    X = lambda x: mitte + x
    f.kette_fein(S, v, (X(18.0), 12.8, 6.0), (X(-18.0), 12.8, 6.2), (X(11.4), X(-11.4), 4, 4.7), KETTE0, KETTE1, wanne=16.4, stuetz=2, spur=False, nr=nr)
    vorn = mitte > 0
    # Haube: vorn bzw. hinten heruntergezogen
    a, b = (27.0, 25.0) if vorn else (25.0, 27.6)
    P = [(X(a), 14.6), (X(a + 1.4), 16.8), (X(a - 5.0), 23.6), (X(-b + 5.0), 24.2), (X(-b - 1.2), 18.4), (X(-b), 15.6), (X(-b + 4.6), 21.4), (X(a - 6.4), 21.2)]
    f.wange(P, v * 16.6, v * 33.4, 'weiss', 0.3)
    # Aufgesetzter Panzerblock mit Hausfarbe
    f.wange([(X(17), 23.4), (X(13.4), 27.0), (X(-14), 27.0), (X(-18), 23.8)], v * 20.6, v * 32.6, 'weiss', 0.4, 0.05)
    T = hin(X(-0.4), v * 26.6, 27.0)
    S.panzerplatte(T @ hin(-1.0, 0, -0.1), [(-11.4, -4.6), (11.4, -4.6), (11.4, 4.6), (-11.4, 4.6)], 0.7, 'team', 3.8)
    for i in range(3):
        S.kachel(T @ hin(-8.2 + i * 7.2, 0, 0.6), (6.2, 7.4, 0.9), 'weiss' if i % 2 else 'team')
    for u in (-1, 1):
        S.oese(T @ hin(u * 12.6, v * 1.4, 0.0))
    # Schuerzen: drei dicke Module, die Raeder bleiben unten sichtbar
    for i in range(3):
        if f.schaden() and (i, v, vorn) in ((1, 1, True), (2, -1, False)) or f.schaden() == 2 and (i + vorn) % 3 == 0:
            continue
        x1, x0 = X(22.6 - i * 15.3), X(22.6 - i * 15.3 - 14.8)
        A = auf(((x0 + x1) / 2, v * 33.0, 17), (0, v, 0))
        P = [(x0, 11.6), (x1, 11.6), (x1, 23.2), (x0, 23.2)]
        if i == 0 and vorn:
            P = [(x0, 11.6), (x1 - 4.6, 11.6), (x1, 16.0), (x1, 23.2), (x0, 23.2)]
        if i == 2 and not vorn:
            P = [(x0 + 4.6, 11.6), (x1, 11.6), (x1, 23.2), (x0, 23.2), (x0, 16.0)]
        S.panzerplatte(A, umriss(A, P), 1.9, 'weiss', 3.8)
        S.kasten(A @ hin(z=2.1), (9.4, 6.6, 0.7), 'team' if i == 1 else 'weiss', 0.18)
        for u in (-1, 1):
            S.kasten(A @ hin(u * 2.4, 0, 2.6), (3.6, 5.0, 0.5), 'team' if i == 1 else 'weiss', 0.14)
            S.kasten(auf(((x0 + x1) / 2 + u * 4.8, v * 33.6, 23.2), (0, v, 0)) @ hin(z=0.8), (2.0, 1.7, 2.6), 'graphit', 0.14)
            S.bolzen(auf(((x0 + x1) / 2 + u * 4.8, v * 33.6, 23.2), (0, v, 0)) @ hin(z=2.1), 0.36)
    # Federbeine zwischen Wanne und Haube, Schmutzfaenger
    for x in (9.0, -9.0):
        S.feder((X(x), v * 17.2, 11.6), (X(x + 1.6), v * 17.4, 21.4), 1.2, 'kupfer', 6)
    S.kasten(hin(X(a + 0.4) if vorn else X(-b - 0.2), v * 25.4, 13.0, kipp=-10 if vorn else 10), (0.5, 13.2, 4.4), 'gummi', 0.12)
    S.riffel(hin(X(19.4) if vorn else X(-20.2), v * 25.0, 23.5), 3.6, 13.0)


def wanne():
    S = Satz()
    f.rumpf([(55, 12.6, 15.4), (47, 6.6, 15.4), (-49, 6.6, 15.4), (-56, 12.6, 15.4), (-56, 19.0, 15.4), (54, 19.0, 15.4)], 'graphit', 0.3)
    f.rumpf([(60.4, 16.6, 16.2), (59.4, 19.0, 16.0), (36, 28.4, 17.4), (-49, 28.4, 17.4), (-57.4, 23.6, 16.8), (-57.0, 16.2, 16.2)], 'weiss', 0.3)
    f.rumpf([(-28, 28.0, 14.4), (-29.4, 31.6, 13.4), (-49.4, 31.6, 13.0), (-54.0, 26.6, 14.4)], 'weiss', 0.3)
    for v in (1, -1):
        laufwerk(S, v, 30.0, 1)
        laufwerk(S, v, -29.4, 2)
        for i, x in ((1, -46), (3, 46)):
            knochen(f'TREADFX{i if v > 0 else i + 1:02d}', (x, v * (KETTE0 + KETTE1) / 2, 0))
        # Zwischen den Laufwerken: gepanzertes Drehgelenk mit Fahrmotor und leuchtendem Kuehler
        f.wange([(4.6, 9.4), (5.2, 24.0), (3.0, 29.0), (-3.0, 29.0), (-5.0, 24.0), (-4.4, 9.4), (-2.0, 7.4), (2.2, 7.4)], v * 15.4, v * 31.0, 'graphit', 0.35)
        S.gelenk((0.1, v * 30.4, 14.6), 4.6, 2.6)
        A = auf((0.1, v * 31.0, 22.9), (0, v, 0))
        S.panzerplatte(A, [(-4.0, -2.6), (4.0, -2.6), (4.0, 2.6), (-4.0, 2.6)], 0.7, 'weiss', 2.4)
        for i in range(4):
            S.kasten(A @ hin(-2.4 + i * 1.6, 0, 1.0), (0.6, 3.8, 0.7), 'graphit', 0.1)
        leuchte((0, 0, 0.8), (6.2, 3.0, 0.24), wo=A)
        S.geblaese(hin(0.0, v * 23.0, 29.4), 3.4, 1.6, 9, 'graphit')
        for x in (3.6, -3.6):
            S.rohr([(x, v * 16.4, 26.4), (x, v * 19.0, 30.0), (x, v * 27.6, 30.0), (x, v * 30.8, 27.0), (x, v * 31.4, 19.4)], 0.5, 'kupfer' if x > 0 else 'gummi', 9, 4)
        # Bug: Schildwerfer (daher kommt der Schild), Scheinwerfer, Haken
        W = hin(56.0, v * 11.4, 21.6, dreh=v * 8)
        S.kasten(W, (7.4, 7.0, 5.2), 'weiss', 0.7, (0.7, 0.86))
        S.dreh(W @ hin(3.2, kipp=90), [(2.5, -1.0), (2.5, 0.9), (2.1, 1.4), (1.8, 1.4), (1.7, 0.7)], 'graphit', 26, False)
        if an():
            drehteil([(1.75, 0.8), (1.0, 1.0), (0, 1.05)], 'licht', wo=W @ hin(3.2, kipp=90), seiten=20, zu=False, schicht='licht')
        for i in range(8):
            S.bolzen(W @ hin(3.2, kipp=90) @ hin(dreh=i * 45) @ hin(2.3, 0, 1.2), 0.17)
        S.rohr([W @ Vector((-3.0, v * 2.2, 2.0)), (50.0, v * 13.4, 25.6), (45.4, v * 13.8, 26.0), (42.0, v * 13.4, 25.8)], 0.42, 'gummi', 8, 5)
        S.lampe(hin(60.6, v * 5.2, 20.0), 1.25)
        S.lampe(hin(60.6, v * 2.0, 20.0), 1.0)
        S.kasten(hin(58.0, v * 9.4, 13.6), (3.4, 1.9, 3.6), 'graphit', 0.25)
        S.rohr([(60.0 + 1.9 * math.cos(q), v * 9.4, 13.2 + 1.7 * math.sin(q)) for q in (math.tau * j / 16 for j in range(17))], 0.48, 'stahl', 8)
        # Bugplatte: schwere Zusatzplatten und Kacheln
        B = auf((47.6, v * 7.6, bug(47.6)), BUG)
        S.panzerplatte(B, [(-10.0, -6.8), (6.4, -6.8), (6.4, 3.0 if v > 0 else 6.8), (3.0, 6.8), (-10.0, 6.8)] if v > 0 else [(-10.0, -6.8), (3.0, -6.8), (6.4, -3.0), (6.4, 6.8), (-10.0, 6.8)], 1.1, 'weiss', 3.8)
        for i in range(2):
            for j in range(2):
                if not (f.schaden() and (i + 2 * j + (v > 0)) == 2):
                    S.kachel(B @ hin(-6.8 + i * 6.0, -3.2 + j * 6.2, 1.1), (5.4, 5.5, 1.0), 'team' if i and (j if v < 0 else 1 - j) else 'weiss')
        S.oese(auf((38.0, v * 15.2, bug(38.0)), BUG))
        S.luke(hin(30.0, v * 9.4, 28.4), 3.0, 'weiss', 5)
        # Deck: Leitungen, Schweissnaht, Werkzeug, Kisten
        S.leitung([(26, v * 15.8, 28.7), (16.5, v * 16.4, 28.7)], 0.3, 'stahl', 3.4)
        S.leitung([(-29.0, v * 16.0, 28.7), (-48.0, v * 16.0, 28.7)], 0.3, 'stahl', 3.8)
        S.naht([(36, v * 17.5, 28.45), (-49, v * 17.5, 28.45)], 0.14, 'weiss')
        if v > 0:
            S.schaufel(hin(-37.0, v * 14.9, 28.4))
        else:
            S.stange(hin(-37.0, v * 14.9, 28.4), 15)
        # Heck: Auspuff, Leuchten, Haken, Kanister
        S.rohr([(-46.0, v * 9.6, 30.6), (-51.0, v * 10.0, 30.9), (-56.6, v * 10.4, 29.8), (-60.6, v * 10.6, 31.4)], 2.1, 'stahl', 16, 5)
        S.rohr([(-59.8, v * 10.6, 31.1), (-61.4, v * 10.6, 31.9)], 2.45, 'graphit', 16)
        for x in (-48.4, -51.4, -54.4):
            S.dreh(auf((x, v * 10.05, 30.7), (1, 0, 0)), [(2.15, 0), (2.8, 0.06), (2.8, 0.6), (2.15, 0.66)], 'graphit', 18, False)
        S.dreh(auf((-57.3, v * 14.2, 21.6), (-1, 0, 0)), [(1.1, 0), (1.1, 0.8), (0.9, 0.95), (0, 1.0)], 'rot', 14)
        S.kasten(hin(-57.6, v * 9.0, 13.6), (3.0, 1.8, 3.4), 'graphit', 0.25)
        S.rohr([(-59.6 - 1.7 * math.cos(q), v * 9.0, 13.2 + 1.6 * math.sin(q)) for q in (math.tau * j / 16 for j in range(17))], 0.45, 'stahl', 8)
        S.kiste(hin(-58.8, v * 5.0, 17.8, dreh=90), (6.4, 3.4, 4.0), 'plane', 2)
        # Motordeck: Geblaese und Gitter
        S.geblaese(hin(-35.2, v * 6.4, 32.8), 5.0, 1.8, 13, 'graphit')
        S.gitter(hin(-45.0, v * 6.4, 31.6), 6.4, 10.0, 7, 'hell', tief=0.7)
        S.oese(hin(-30.6, v * 12.4, 31.4))
    S.panzerplatte(auf((52.6, 0, bug(52.6)), BUG), [(-3.4, -1.0), (3.4, -1.0), (3.4, 1.0), (-3.4, 1.0)], 1.5, 'graphit', 2.2)
    S.gitter(auf((-57.3, 0, 21.4), (-1, 0, 0), (0, 1, 0)), 21.0, 3.4, 20, 'graphit')
    leuchte((-57.7, 0, 24.6), (0.4, 13.0, 0.7))
    S.seil([(33, -4.0, 28.9), (35.4, -1.0, 28.9), (35.4, 3.0, 28.9), (32.6, 4.6, 28.9), (28.0, 3.4, 28.9)], 0.42)
    for i in range(22):                                        # Splitterschutz um den Drehkranz
        q = math.radians(-76 + i * 7.3)
        S.kasten(hin(DREH.x + 24.0 * math.cos(q), 24.0 * math.sin(q) * 0.66, 29.4, dreh=math.degrees(q)), (0.6, 2.2, 2.0), 'hell', 0.1)
    S.fertig()
    f.rauch((-40, 5, 33), (28, -10, 30), (-8, 8, 50), (50, 8, 24))


PLAN = [(23.0, 15.6), (20.0, 18.0), (4.0, 23.6), (-20.0, 24.6), (-35.0, 21.0), (-39.0, 16.4)]


def turm(wrack):
    knochen('TURRET', DREH)
    T = dict(knochen='TURRET')
    S = Satz('TURRET')
    D = hin(DREH.x)
    drehteil([(17.0, 28.0), (17.0, 30.0), (16.0, 31.6), (0, 31.6)], 'graphit', wo=D, seiten=44, **T)
    drehteil([(17.1, 28.9), (17.1, 29.6)], 'licht' if an() else 'schwarz', wo=D, seiten=44, zu=False, schicht='licht' if an() else 'klein', **T)
    f.koerper(PLAN, [(31.0, 3.4, 0), (33.6, 0.3, 0), (37.4, 0, 0), (45.0, 2.4, -0.2), (47.6, 5.0, -0.8)], 'weiss', 0.34, **T)
    # Nische fuer die Wiege vorn: dunkler Kasten, darueber ein Panzerdach
    quader((21.6, 0, 39.4), (4.4, 28.0, 13.4), 'graphit', 0.4, **T)
    f.rumpf([(27.4, 46.6, 13.4), (27.0, 48.2, 13.2), (4.0, 50.0, 14.6), (3.0, 47.4, 15.0), (22.0, 45.2, 14.2)], 'weiss', 0.3, **T)
    for v in (1, -1):
        # Wangen: Keilmodule mit Abstand, darauf Kacheln
        if not (wrack and v > 0):
            W = Matrix.Translation((13.0, v * 21.6, 38.6)) @ Matrix.Rotation(math.radians(-19 * v), 4, 'Z')
            f.wange([(14.4, 1.0), (13.8, -2.4), (10.6, -6.0), (-10.4, -6.0), (-10.4, 5.0), (-9.0, 6.6), (8.6, 6.0)], v * 0.4, v * 4.4, 'weiss', 0.3, 0.05, wo=W, **T)
            A = W @ auf((0, v * 4.4, 0), (0, v, 0))
            h = 1 if A.to_3x3().col[1].z > 0 else -1
            for i, (a, g) in enumerate(((-6.6, 6.0), (0.0, 6.4), (6.6, 5.4))):
                if not (f.schaden() and i == 1 and v < 0):
                    S.kachel(A @ hin(a, h * 0.2, 0), (g, 8.6 if i < 2 else 6.6, 1.0), 'team' if i == 1 else 'weiss')
            for a in (-7, 0, 7):
                S.rohr([W @ Vector((a, 0.6 * v, 3)), W @ Vector((a, v * -3.0, 3))], 0.6, 'graphit', 8)
            S.reihe(W @ Vector((-8.4, v * 1.6, 6.5)), W @ Vector((7.0, v * 1.6, 6.1)), 8, r=0.24)
            S.oese(W @ hin(-6.0, v * 2.6, 6.4))
            S.oese(W @ hin(5.0, v * 2.6, 6.2))
        # Turmseite: Staukaesten, Kuehlrippen mit Licht
        N = Vector((0.03, v, 0.18))
        A = auf((-10.0, v * 24.2, 39.0), N)
        S.kiste(A @ hin(0, 0, -0.2), (9.4, 7.0, 3.0), 'weiss', 2)
        R = auf((-24.6, v * 23.4, 39.0), Vector((-0.23, v, 0.18)))
        S.panzerplatte(R, [(-6.6, -4.2), (6.6, -4.2), (6.6, 4.2), (-6.6, 4.2)], 0.7, 'weiss', 3.8)
        leuchte((0, 0, 0.8), (11.0, 5.8, 0.3), wo=R, **T)
        for i in range(8):
            S.kasten(R @ hin(-4.9 + i * 1.4, 0, 1.2), (0.7, 7.0, 1.2), 'graphit', 0.12)
        S.nebel(auf((2.6, v * 19.4, 48.0), (0.25, v * 0.5, 0.8), (0.7, v * 0.7, 0)), 8, 2)
        S.griff(auf((-14.0, v * 20.0, 47.0), (0, v * 0.6, 0.8)), 4.6, 1.0)
        S.oese(hin(-31.0, v * 13.4, 46.8))
        # Energiespeicher am Heck: liegende Kondensatoren, die Schienen haengen an dicken Kabeln daran
        knochen(f'SPEICHER{1 if v > 0 else 2:02d}', (-46.0, v * 10.6, 43.0), 'TURRET')
        for y, z in ((6.2, 38.6), (15.0, 38.6), (10.6, 45.8)):
            if wrack and (y, v) in ((15.0, 1), (10.6, -1)):
                continue
            X = Matrix.Translation((-36.0, v * y, z)) @ Matrix.Rotation(-1.5708, 4, 'Y')
            drehteil([(3.6, 0), (3.6, 12.6), (3.0, 13.4), (0, 13.4)], 'graphit', wo=X, seiten=22, **T)
            for q in (2.0, 5.4, 8.8):
                S.dreh(X @ hin(z=q), [(3.6, 0), (4.3, 0.1), (4.3, 1.3), (3.6, 1.4)], 'weiss' if q != 5.4 else 'team', 28, False)
                S.dreh(X @ hin(z=q + 1.7), [(3.6, 0), (3.85, 0.05), (3.85, 0.9), (3.6, 1.0)], 'kupfer', 28, False)
            if an():
                drehteil([(3.72, 11.0), (3.72, 11.9)], 'licht', wo=X, seiten=22, zu=False, schicht='licht', **T)
            S.dreh(X @ hin(z=13.3), [(2.2, 0), (2.2, 0.8), (1.0, 1.1), (1.0, 2.0), (0, 2.0)], 'kupfer', 18)
            for i in range(8):
                S.bolzen(X @ hin(dreh=i * 45, z=13.3) @ hin(2.8, 0, 0), 0.2)
        S.kasten(hin(-41.6, v * 10.6, 41.8), (8.0, 2.0, 9.0), 'graphit', 0.25)
        for i, (y, z) in enumerate(((8.6, 46.0), (12.4, 46.0))):
            S.rohr([(-41.0, v * 10.6, 49.6), (-36.0, v * y, 51.0 + i), (-22.0, v * y, 49.0), (-6.0, v * (y - 1), 49.0), (4.0, v * (y - 1.6), 50.4), (12.0, v * (y - 1.6), 50.8), (19.0, v * (y - 2.0), 49.4)], 0.72, 'gummi', 10, 5)
        for x in (-28, -14):
            S.kasten(hin(x, v * 10.4, 48.6), (1.0, 7.0, 1.4), 'stahl', 0.16)
    S.rohr([(-48.0, -14, 35.2), (-48.0, 14, 35.2)], 0.7, 'graphit', 10)
    # Dach: Platten, Luken, Zielgeraet, Waffenstation, Antennen
    S.panzerplatte(hin(-10.0, 0, 47.3), [(-12, -5.4), (12, -5.4), (12, 5.4), (-12, 5.4)], 0.7, 'weiss', 3.6)
    S.kasten(hin(-16.0, 0, 48.2), (8.0, 6.4, 0.7), 'team', 0.18)
    # Kuehler des Reaktors: Rippen ueber leuchtendem Schacht
    S.panzerplatte(hin(-4.0, 0, 48.0), [(-6.4, -4.4), (5.0, -4.4), (5.0, 4.4), (-6.4, 4.4)], 0.6, 'graphit', 2.6)
    leuchte((-4.7, 0, 48.7), (9.8, 6.8, 0.3), **T)
    for i in range(8):
        S.kasten(hin(-8.9 + i * 1.2, 0, 49.3, kipp=22), (0.75, 7.6, 1.5), 'graphit', 0.1)
    for v in (1, -1):
        S.kasten(hin(-4.7, v * 3.9, 49.3), (10.8, 0.7, 1.7), 'weiss', 0.16)
    S.luke(hin(-20.0, 15.6 - 0.6, 47.0), 3.3, 'weiss', 8)
    S.luke(hin(-20.0, -15.0, 47.0), 3.0, 'weiss')
    S.maschen(hin(-28.4, 0, 47.5), 7.4, 9.0, 0.85)
    Z = hin(-3.4, -15.6, 47.0)                                 # Hauptzielgeraet
    S.kasten(Z @ hin(z=2.7), (6.6, 5.8, 5.2), 'weiss', 0.4, (0.9, 0.88))
    S.kasten(Z @ hin(3.2, 0, 2.8), (0.7, 4.8, 3.6), 'graphit', 0.15)
    for y in (-1.2, 1.2):
        S.dreh(Z @ hin(3.6, y, 2.9, kipp=90), [(1.05, 0), (1.05, 0.35), (0.85, 0.35), (0.7, 0.08), (0, 0.08)], 'glas', 18)
    leuchte((0.7, -15.6, 52.6), (2.6, 3.4, 0.4), **T)
    if not wrack:                                              # ferngesteuertes Geschuetz
        G = hin(-4.0, 15.6, 47.0)
        S.dreh(G, [(2.9, 0), (2.9, 0.8), (2.1, 1.2), (1.9, 2.6), (0, 2.6)], 'graphit', 22)
        for v in (-1, 1):
            S.kasten(G @ hin(0, v * 1.5, 3.7), (3.0, 0.5, 3.2), 'weiss', 0.14, (0.7, 1.0))
        S.mg(G @ hin(1.6, 0, 5.2, kipp=-3), 11.0)
        S.kasten(G @ hin(0.8, -2.8, 4.8), (3.4, 1.7, 2.0), 'weiss', 0.22)
    S.antenne(hin(-33.4, 9.0, 46.8), 24)
    S.antenne(hin(-33.4, -9.0, 46.8), 17)
    S.fertig()


def wiege(wrack):
    knochen('TURRETEL', NEIG, 'TURRET')
    E = dict(knochen='TURRETEL')
    L = Satz('TURRETEL')
    z = NEIG.z
    f.rumpf([(29.0, z - 4.6, 12.8), (26.0, z - 6.4, 13.6), (15.0, z - 6.4, 13.6), (15.0, z + 5.8, 13.6), (24.6, z + 5.8, 13.6), (29.0, z + 3.6, 12.8)], 'weiss', 0.4, **E)
    B = auf((26.8, 0, z + 4.75), (0.447, 0, 0.894))
    L.panzerplatte(B, [(-2.0, -3.4), (2.0, -3.4), (2.0, 3.4), (-2.0, 3.4)], 0.6, 'team', 2.2)
    # Mitte: Verteiler mit Zielauge
    L.kasten(hin(31.0, 0, z), (5.4, 5.4, 6.4), 'graphit', 0.5)
    L.dreh(hin(33.6, 0, z + 0.8, kipp=90), [(1.7, 0), (1.7, 0.7), (1.35, 0.7), (1.1, 0.15), (0, 0.15)], 'glas', 20)
    leuchte((33.75, 0, z - 2.0), (0.3, 3.4, 0.6), **E)
    for v in (1, -1):
        L.reihe((16, v * 13.7, z + 4.4), (25, v * 13.7, z + 4.4), 5, (0, v, 0), 0.26)
        L.reihe((16, v * 13.7, z - 5.0), (25, v * 13.7, z - 5.0), 5, (0, v, 0), 0.26)
        L.rohr([(28, v * 3.6, z - 4.4), (33, v * 3.4, z - 5.0), (38, v * 4.6, z - 4.0), (41, v * 5.8, z - 3.2)], 0.5, 'gummi', 9, 5)
    L.fertig()
    for i, v in enumerate((1, -1)):
        schiene(i + 1, v, wrack)


def schiene(nr, v, wrack):
    """Eine Schienenkanone: Verschluss, zwei Schienen mit leuchtendem Spalt, sechs Spulen, Gabelmuendung."""
    n, z = f'BARREL{nr:02d}', NEIG.z
    y0 = v * ROHR_Y
    knochen(n, (28, y0, z), 'TURRETEL')
    knochen(f'WEAPONA{nr:02d}', (MUND, y0, z), n)
    knochen(f'FUNKEN{nr:02d}', (64, y0, z + 1.0), n)
    G = Matrix.Translation((0, y0, z))
    if wrack:
        if nr == 1:                                            # abgerissen: nur der Stumpf
            drehteil([(3.6, 26), (3.6, 37), (3.2, 43), (2.4, 45.6), (1.8, 40)], 'stahl', wo=G @ VORN @ hin(kipp=4), seiten=18, zu=False, knochen='TURRETEL')
            return
        G = G @ Matrix.Translation((28, 0, 0)) @ Matrix.Rotation(0.13, 4, 'Y') @ Matrix.Rotation(-0.05, 4, 'Z') @ Matrix.Translation((-28, 0, 0))
    q = dict(knochen=n, wo=G)
    B = Satz(n, wo=G)
    X = VORN
    # Verschluss
    f.rumpf([(41.0, -3.4, 3.5), (30.0, -4.8, 4.5), (28.0, -4.2, 4.5), (28.0, 4.2, 4.5), (31.0, 5.2, 4.5), (41.0, 3.6, 3.5)], 'weiss', 0.35, **q)
    B.kasten(hin(34.2, 0, 5.0, kipp=8), (6.6, 5.6, 0.8), 'team', 0.18)
    for i in range(6):
        for u in (-1, 1):
            B.kasten(hin(31.6 + i * 1.35, u * (4.5 - i * 0.12), 0), (0.62, 0.9, 6.2), 'stahl', 0.1)
    # Dunkler Kern, zwei Schienen, Licht im Spalt
    k.zug([((40, 0, -0.5), 1.4, 1.5), ((MUND - 9, 0, -0.5), 1.2, 1.4)], 'schwarz', seiten=10, **q)
    for u in (1, -1):
        k.zug([((39, u * 2.55, 0), 2.7, 1.05), ((60, u * 2.45, 0), 2.5, 0.98), ((MUND - 5.5, u * 2.35, 0), 2.2, 0.9)], 'weiss', seiten=12, eck=0.32, quer=(0, 0, 1), **q)
        for a, b in zip(SPULEN, SPULEN[1:]):
            B.panzerplatte(auf(((a + b) / 2, u * 3.45, 0), (0, u, 0)), [(-2.4, -1.2), (2.4, -1.2), (2.4, 1.2), (-2.4, 1.2)], 0.35, 'weiss', 2.2, r=0.17)
        B.rohr([(38.0, u * 2.6, -3.6), (50, u * 2.8, -4.4), (70, u * 2.7, -4.2), (86, u * 2.4, -3.4)], 0.42, 'kupfer' if u > 0 else 'graphit', 8, 4)
    if an():
        for a, b in zip((40.0, *SPULEN), (*SPULEN, MUND - 6)):
            quader(((a + b) / 2, 0, 1.1), (b - a - 1.0, 1.9, 0.5), 'licht', 0, schicht='licht', **q)
    # Spulen: Flansche, Wicklung, Anschluss; darueber der Ring, der beim Aufladen angeht
    for i, x in enumerate(SPULEN):
        g = 5.0 - i * 0.12
        Y = Matrix.Translation((x, 0, 0)) @ X
        drehteil([(g * 0.82, -1.7), (g * 0.82, 1.7)], 'graphit', wo=G @ Y, seiten=24, zu=False, knochen=n)
        for u in (-1, 1):
            B.dreh(Y @ hin(z=u * 1.75), [(g * 0.60, -0.45), (g * 0.98, -0.45), (g * 1.05, -0.2), (g * 1.05, 0.2), (g * 0.98, 0.45), (g * 0.60, 0.45)], 'weiss', 26, False)
            for j in range(8):
                B.bolzen(Y @ (hin(z=2.2) if u > 0 else hin(z=-2.2, roll=180)) @ hin(dreh=j * 45 + 22) @ hin(g * 0.86, 0, 0), 0.2)
        for j in range(4):
            B.dreh(Y @ hin(z=-1.2 + j * 0.62), [(g * 0.83, 0), (g * 0.92, 0.06), (g * 0.92, 0.46), (g * 0.83, 0.52)], 'kupfer', 24, False)
        B.kasten(hin(x, 0, g * 1.05 + 0.4), (2.6, 2.4, 1.3), 'graphit', 0.2)
        if i:
            B.rohr([(SPULEN[i - 1] + 1.2, 0.7, g + 1.0), ((SPULEN[i - 1] + x) / 2, 1.1, g - 0.8), (x - 1.2, 0.7, g + 1.0)], 0.32, 'gummi', 7, 5)
        if an():
            m = f'LADUNG{(nr - 1) * 6 + i + 1:02d}'
            knochen(m, (x, y0, z), n)
            drehteil([(g * 0.96, -1.28), (g * 1.03, -1.1), (g * 1.03, 1.1), (g * 0.96, 1.28)], 'licht', wo=G @ Y, seiten=28, zu=False, schicht='ladung', knochen=m)
    # Muendung: zwei Zinken mit Entladern
    quader((MUND - 7.4, 0, 0), (4.6, 8.4, 7.2), 'graphit', 0.6, **q)
    B.kasten(hin(MUND - 7.4, 0, 0), (2.2, 8.9, 7.7), 'team', 0.5)
    for u in (1, -1):
        k.zug([((MUND - 6, u * 2.7, 0), 3.0, 1.4), ((MUND - 2.4, u * 2.7, 0), 2.7, 1.25), ((MUND, u * 2.3, 0), 1.9, 0.7)], 'weiss', seiten=12, eck=0.35, quer=(0, 0, 1), **q)
        B.reihe((MUND - 5.0, u * 4.1, 1.4), (MUND - 2.6, u * 3.95, 1.3), 3, (0, u, 0), 0.2)
        for w in (-1, 1):
            B.rohr([(MUND - 4.6, u * 1.6, w * 3.2), (MUND - 1.6, u * 1.0, w * 2.6)], 0.34, 'kupfer', 8)
    B.fertig()
    if k.ZUSTAND['schaden'] < 2:
        f.muendungsfeuer((MUND - 1.0, y0, z), 58, 30, n, nr)


BILDER = 31


def bewegung():
    """Aufladen: Die Leuchtringe liegen erst tief unter dem Boden und springen von hinten nach vorn an ihren Platz (das Spiel streckt das auf die Ladezeit)."""
    return BILDER, [(f'LADUNG{i + 1:02d}', k.w.ANIM_CHANNEL_Z, [0.0 if b >= 1 + (i % 6) * 5 else -400.0 for b in range(BILDER)]) for i in range(12)]


def baue(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden)
    wrack = schaden == 2
    wanne()
    turm(wrack)
    wiege(wrack)
    if not wrack:
        for v in (1, -1):
            schrift('G-01', auf((-10.0, v * 26.8, 39.2), (0.03, v, 0.18), (-v, 0, 0)), 4.4, knochen='TURRET')


if __name__ == '__main__':
    f.haupt('JGMGOL', baue, bewegung, dict(abstand=290, hoehe=26))
