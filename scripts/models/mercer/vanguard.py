"""Vanguard-Cyberpanzer von General Mercer (Kampfpanzer mit Gausskanone).

  blender -b --factory-startup -P vanguard.py -- <Ordner> <Zustand 0|1|2> 0 [groesse] [proben] [schaubild.png]

Modelle JGMVAN, JGMVAND (beschaedigt), JGMVANE (Wrack). Massstab beim Bauen: 11 Einheiten = 1 Meter, siehe fahrwerk.py und detail.py.
Grosse Formen (werfen Schatten) kommen aus baukasten/fahrwerk, alles Feine aus detail.Satz.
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
from teile import an, leuchte  # noqa: E402

DREH, ROHR = Vector((-3, 0, 21.0)), Vector((13, 0, 28.2))
NASE = (0.285, 0, 0.958)                                       # Normale der Bugplatte


def bug(x):
    """Hoehe der Bugplatte an der Stelle x."""
    return 20.2 - max(0, x - 21) * 0.2975


def schuerzen(S, v):
    """Sieben Platten je Seite: vorn dicke Verbundmodule, hinten duenne Bleche mit Ausschnitt."""
    aus = (0, v, 0)
    n, x1, breit = 7, 40.5, 11.4
    S.rohr([(41, v * 26.0, 19.0), (-39, v * 26.0, 19.0)], 0.32, 'graphit', 8)
    for i in range(n):
        if f.schaden() and (i, v) in ((2, 1), (4, -1), (5, -1)) or f.schaden() == 2 and i in (1, 4):
            continue
        x = x1 - (i + 0.5) * breit
        dick, z0, z1 = (2.4, 7.4, 19.4) if i < 3 else (1.0, 8.6, 19.4)
        M = auf((x, v * 26.2, 0), aus)                          # x laengs, z nach aussen; die y-Achse zeigt je Seite auf oder ab
        h = 1 if M.to_3x3().col[1].z > 0 else -1
        def ort(a, b, c=0.0):
            return M @ hin(a, h * b, c)
        l = breit - 0.35
        schraeg = 3.0 if i in (0, n - 1) else 0.9
        P = [(l / 2, z1), (l / 2, z0 + (schraeg if i == 0 else 0.9)), (l / 2 - (schraeg if i == 0 else 0.9), z0), (-l / 2 + (schraeg if i == n - 1 else 0.9), z0), (-l / 2, z0 + (schraeg if i == n - 1 else 0.9)), (-l / 2, z1)]
        f.wange([(x + a, b) for a, b in P], v * 26.2, v * (26.2 + dick), 'weiss', 0.16, 0.015)
        if i < 3:                                              # Verbundmodul: aufgesetzte Kacheln
            for a in (-1, 1):
                S.kachel(ort(a * l * 0.245, 16.0, dick), (l * 0.45, 5.0, 0.8), 'team' if i == 2 else 'weiss')
            S.kachel(ort(0, 10.4, dick), (l * 0.86, 4.2, 0.8), 'weiss')
        else:
            for a in (-0.3, 0.3):                              # Sicken im Blech
                S.kasten(ort(a * l, 14.2, dick), (l * 0.20, 7.2, 0.36), 'weiss', 0.12)
            S.reihe(M @ Vector((-l / 2 + 0.7, h * (z0 + 1.6), dick)), M @ Vector((l / 2 - 0.7, h * (z0 + 1.6), dick)), 5, aus, 0.17)
            S.griff(ort(0, 11.6, dick), 2.4, 0.6)
        for a in (-0.32, 0.32):                                # Aufhaengung an der Stange
            S.kasten(ort(a * l, 19.2, dick * 0.5), (1.5, 1.2, dick + 0.5), 'graphit', 0.1)
            S.bolzen(ort(a * l, 19.2, dick + 0.24), 0.26)
        S.reihe(M @ Vector((-l / 2 + 0.6, h * 18.0, dick)), M @ Vector((l / 2 - 0.6, h * 18.0, dick)), 6, aus, 0.15)


def wanne():
    S = Satz()
    # Grosse Formen: untere Wanne, Oberwanne mit flacher Bugplatte, Motorraum
    f.rumpf([(42, 12.4, 13.4), (35, 5.0, 13.4), (-37, 5.0, 13.4), (-43, 11, 13.4), (-43, 15.2, 13.4), (40, 14.6, 13.4)], 'graphit', 0.25)
    f.rumpf([(44.5, 13.2, 14.4), (44, 13.2, 14.4), (21, 20.2, 14.6), (-18, 20.2, 14.6), (-20, 21.4, 14.6), (-42.5, 21.0, 14.6), (-44, 18.8, 14.6), (-43, 14.4, 14.6), (40, 11.2, 14.4)], 'weiss', 0.22)
    for v in (1, -1):
        f.kette_fein(S, v, (36.8, 10.2, 5.0), (-37.6, 10.6, 5.2), (28.6, -28.6, 7, 4.05), 15.6, 24.8)
        # Kettenabdeckung mit Schmutzfaengern
        f.wange([(43.4, 14.0), (44.2, 14.9), (36.5, 20.2), (-41.5, 20.2), (-44.5, 17.6), (-44.5, 16.8), (-40.6, 18.8), (36, 18.8)], v * 14.6, v * 26.0, 'weiss', 0.16)
        S.kasten(hin(44.2, v * 20.3, 12.9, kipp=-14), (0.35, 10.6, 3.4), 'gummi', 0.1)
        S.kasten(hin(-44.4, v * 20.3, 14.6, kipp=10), (0.35, 10.6, 4.6), 'gummi', 0.1)
        S.reihe((44.0, v * 15.8, 14.75), (44.0, v * 25.0, 14.75), 7, (0.6, 0, 0.8), 0.17)
        schuerzen(S, v)
        # Auf der Abdeckung: Staukaesten, Werkzeug, Feuerloescher, Seil
        S.kiste(hin(9.5, v * 21.6, 20.2), (13.0, 6.2, 3.4), 'weiss', 2)
        S.kiste(hin(-4.5, v * 21.8, 20.2), (11.0, 5.8, 2.7), 'hell', 2)
        if v > 0:
            S.schaufel(hin(27.0, v * 23.6, 20.2))
            S.axt(hin(26.5, v * 21.6, 20.2))
            S.loescher(hin(-14.0, v * 24.0, 20.2))
        else:
            S.stange(hin(27.0, v * 23.8, 20.2))
            S.stange(hin(26.6, v * 22.6, 20.2), 11)
            S.kasten(hin(25.5, v * 20.4, 20.8), (6.4, 1.9, 1.2), 'graphit', 0.15)       # Wagenheber
            S.dreh(hin(29.6, v * 20.4, 20.2), [(1.0, 0), (1.0, 0.5), (0.7, 0.8), (0.7, 1.6), (0, 1.6)], 'stahl', 12)
            S.kasten(hin(-14.0, v * 24.0, 20.8), (6.0, 2.0, 1.3), 'holz', 0.1)          # Unterlegholz
            for x in (-16, -12):
                S.halter(hin(x, v * 24.0, 20.2), 2.3)
        S.seil([(33, v * 15.9, 19.4), (22, v * 16.6, 20.75), (8, v * 17.6, 20.75), (-8, v * 17.7, 20.75), (-17, v * 17.2, 20.9), (-22, v * 16.0, 21.8)], 0.30)
        for x in (24, 12, 1, -10):
            S.halter(hin(x, v * (17.0 if x > 10 else 17.7), 20.1), 0.9)
        # Kettenabdeckung vorn: angeschraubte Platten, Scharnier der hochklappbaren Nase, Trittblech; hinten Luftfilter
        N1 = auf((40.4, v * 20.3, 17.62), (0.565, 0, 0.825))
        S.panzerplatte(N1, [(-3.6, -4.9), (3.6, -4.9), (3.6, 4.9), (-3.6, 4.9)], 0.5, 'weiss', 2.4)
        S.griff(N1 @ hin(1.2, 0, 0.5, dreh=90), 3.4, 0.8)
        for y in (-3.6, 0, 3.6):
            S.scharnier(hin(36.4, v * 20.3 + y, 20.25, dreh=90), 2.0)
        S.panzerplatte(hin(20.6, v * 20.6, 20.2), [(-1.6, -5.2), (1.6, -5.2), (1.6, 5.2), (-1.6, 5.2)], 0.45, 'weiss', 2.6)
        S.riffel(hin(34.0, v * 18.0, 20.2), 3.6, 4.4)
        S.filter(hin(-25.6, v * 20.8, 20.2), 12.6, 8.6, 4.2)
        S.rohr([(-19.4, v * 19.6, 22.4), (-17.8, v * 19.0, 22.6), (-16.8, v * 17.4, 22.0), (-16.6, v * 15.4, 20.6)], 0.95, 'gummi', 12, 5)
        S.kiste(hin(-37.4, v * 21.6, 20.2), (7.4, 7.0, 3.6), 'hell', 2)
        S.riffel(hin(-37.6, v * 16.4, 20.6), 6.6, 2.4)
        for x in (31.0, 15.5, -11.4, -32.6):                   # Winkelstuetzen an der Aussenkante
            S.kasten(hin(x, v * 25.9, 19.4), (0.5, 0.8, 1.9), 'graphit', 0.08)
            S.bolzen(auf((x, v * 26.3, 19.8), (0, v, 0)), 0.2)
        S.reihe((35.0, v * 25.4, 20.2), (-41.0, v * 25.4, 20.2), 34, r=0.15)
        S.reihe((35.0, v * 15.0, 20.2), (21.0, v * 15.0, 20.2), 7, r=0.15)
        S.leitung([(19.5, v * 13.2, 20.35), (8.5, v * 13.4, 20.35), (-17, v * 13.4, 20.35)], 0.22)
        S.rohr([(35.2, v * 25.0, 20.2), (35.2, v * 25.0, 23.0)], 0.10, 'graphit', 5)                 # Peilstab mit Lampe
        S.dreh(hin(35.2, v * 25.0, 23.0), [(0.3, 0), (0.42, 0.3), (0.42, 0.8), (0, 1.1)], 'hell', 10)
        S.panzerplatte(auf((27.4, v * 9.9, bug(27.4)), NASE), [(-6.6, -3.5), (2.2, -3.5), (2.2, 3.5), (-6.6, 3.5)], 0.55, 'weiss', 2.6)
        S.rohr([(31.2, v * 13.4, bug(31.2) + 0.9), (32.2, 0, bug(32.2) + 1.0)], 0.12, 'graphit', 5)
        # Bug: Scheinwerfergruppe, Zughaken mit Schaekel, Oesen
        S.lampe(hin(38.2, v * 11.6, bug(38.2) + 1.75), 1.05)
        S.lampe(hin(38.2, v * 9.0, bug(38.2) + 1.65), 0.80, korb=False)
        S.kasten(hin(36.0, v * 10.4, bug(36) + 0.5), (5.2, 6.4, 1.0), 'graphit', 0.15)
        S.kasten(hin(42.0, v * 8.4, 10.6), (2.6, 1.3, 2.6), 'graphit', 0.2)
        S.rohr([(43.2 + 1.5 * math.cos(q), v * 8.4, 10.4 + 1.3 * math.sin(q)) for q in (math.tau * j / 14 for j in range(15))], 0.36, 'stahl', 7)
        S.oese(auf((33.0, v * 7.4, bug(33.0)), NASE))
        # Heck: Auspuffgitter, Leuchten, Haken
        S.gitter(auf((-43.55, v * 9.0, 16.7), (-1, 0, -0.1), (0, 1, 0)), 7.6, 2.8, 9, 'graphit')
        S.dreh(auf((-43.6, v * 13.4, 18.4), (-1, 0, 0)), [(0.75, 0), (0.75, 0.6), (0.62, 0.7), (0, 0.75)], 'rot', 12)
        S.kasten(hin(-43.6, v * 7.6, 10.6), (2.2, 1.2, 2.4), 'graphit', 0.2)
        S.rohr([(-44.8 - 1.3 * math.cos(q), v * 7.6, 10.4 + 1.2 * math.sin(q)) for q in (math.tau * j / 14 for j in range(15))], 0.34, 'stahl', 7)
        S.naht([(21, v * 14.35, 20.32), (-18, v * 14.35, 20.32)], 0.11, 'weiss')
    # Bugplatte: Zusatzpanzer aus Kacheln, Fahrerluke mit Winkelspiegeln, Ersatzkettenglieder
    for i in range(2):
        for j in range(4):
            if f.schaden() and (i, j) in ((0, 1), (1, 3)):
                continue
            x = 39.4 - i * 5.2
            y = (j - 1.5) * (4.0 if i == 0 else 3.6)
            if i == 1 or abs(y) < 7:
                S.kachel(auf((x - 0.4, y, bug(x - 0.4)), NASE), (4.7, 3.6, 1.0), 'weiss')
    S.naht([(30.6, -14.0, bug(30.6) + 0.05), (30.6, 14.0, bug(30.6) + 0.05)], 0.12, 'weiss')
    S.luke(auf((25.2, 0, bug(25.2)), NASE), 3.1, 'weiss')
    for y, w in ((-2.6, -24), (0, 0), (2.6, 24)):
        S.spiegel(auf((29.4 - abs(y) * 0.45, y, bug(29.4 - abs(y) * 0.45)), NASE, (math.cos(math.radians(w)), math.sin(math.radians(w)), 0)), b=2.0)
    for v in (1, -1):
        S.deckel(auf((26.0, v * 9.9, bug(26.0) + 0.55), NASE), 4.8, 3.6)
        for i in range(4):                                     # Ersatzglieder, wie die Kette
            M = auf((33.6 - i * 0.0, v * (6.2 + i * 2.15), bug(33.6)), NASE)
            if i > 0:
                S.kasten(M @ hin(z=0.5), (4.6, 1.9, 0.9), 'graphit', 0.14)
                S.kasten(M @ hin(-1.1, 0, 1.0), (1.5, 1.4, 0.35), 'gummi', 0.08)
                S.kasten(M @ hin(1.1, 0, 1.0), (1.5, 1.4, 0.35), 'gummi', 0.08)
    # Motordeck: grosse Gitter, Luefter unter Drahtgeflecht, Klappen, Tankdeckel
    S.panzerplatte(hin(13.6, 0, 20.2), [(-1.4, -11.0), (4.8, -11.0), (4.8, 11.0), (-1.4, 11.0)], 0.4, 'weiss', 3.0)
    for i in range(18):                                        # Splitterschutz vor dem Drehkranz
        q = math.radians(-68 + i * 8)
        S.kasten(hin(DREH.x + 14.6 * math.cos(q), 14.6 * math.sin(q), 20.9, dreh=math.degrees(q)), (0.45, 2.05, 1.6), 'hell', 0.08)
    for v in (1, -1):
        D = hin(-31.0, v * 8.2, 21.2, kipp=-1)
        S.dreh(D, [(4.9, 0), (4.9, 0.7), (4.6, 0.85), (4.3, 0.7), (4.2, 0.1)], 'hell', 32, False)
        S.dreh(D, [(4.2, 0.1), (0, 0.1)][::-1], 'schwarz', 24, False)
        S.dreh(D, [(1.1, 0.1), (1.1, 0.5), (0.6, 0.65), (0, 0.65)], 'stahl', 14)
        for i in range(9):
            S.kasten(D @ hin(dreh=i * 40) @ hin(2.6, 0, 0.32, roll=26), (3.0, 1.3, 0.12), 'stahl')
        for i in range(-4, 5):
            l = 2 * math.sqrt(max(0.1, 4.4 ** 2 - (i * 0.95) ** 2))
            S.kasten(D @ hin(i * 0.95, 0, 0.82), (0.14, l, 0.12), 'graphit')
            S.kasten(D @ hin(0, i * 0.95, 0.90), (l, 0.14, 0.12), 'graphit')
        for i in range(12):
            S.bolzen(D @ hin(dreh=i * 30) @ hin(4.6, 0, 0.8), 0.15)
        S.gitter(hin(-22.8, v * 7.6, 21.3), 3.4, 11.0, 5, 'hell', tief=0.45)
        S.gitter(hin(-39.4, v * 7.4, 21.0), 5.0, 10.6, 8, 'hell', tief=0.45)
        S.dreh(hin(-18.6, v * 12.4, 20.2), [(1.3, 0), (1.3, 0.6), (1.0, 0.8), (0, 0.85)], 'graphit', 16)
        S.oese(hin(-41.6, v * 13.6, 20.9))
        S.oese(hin(-21.0, v * 13.6, 21.3))
    S.deckel(hin(-31.0, 0, 21.2), 9.4, 5.2)
    # Heckwand: Staukorb, Ersatzrad, Fernsprecher, Lichtband
    S.kiste(auf((-43.6, 0, 16.8), (-1, 0, -0.1), (0, 1, 0)), (8.6, 3.4, 2.4), 'hell', 2)
    leuchte((-44.05, 0, 19.6), (0.3, 7.0, 0.45))
    S.reihe((-43.6, -6, 13.2), (-43.6, 6, 13.2), 9, (-1, 0, 0), 0.22)
    S.fertig()
    f.rauch((-28, 4, 22), (10, -8, 21), (-10, 6, 30), (30, 5, 16))


PLAN = [(17.5, 5.2), (15.0, 7.2), (3.0, 13.6), (-13.0, 14.2), (-25.0, 12.4), (-27.0, 11.0)]


def dach(x):
    return 33.4 - max(0, x + 6) * 0.075


def turm(einzeln=False):
    knochen('TURRET', DREH)
    knochen('BARREL01', ROHR, 'TURRET')
    knochen('TURRETMS01', (84, 0, ROHR.z), 'BARREL01')
    T, B = dict(knochen='TURRET'), dict(knochen='BARREL01')
    wrack = f.schaden() == 2
    S, L = Satz('TURRET'), Satz('BARREL01')
    # Drehkranz und Turmkoerper
    drehteil([(13.0, 19.8), (13.0, 21.6), (12.0, 22.6), (0, 22.6)], 'graphit', wo=lage((DREH.x, 0, 0)), seiten=36, **T)
    for i in range(24):
        S.bolzen(hin(DREH.x, 0, 21.4, dreh=i * 15) @ hin(12.6, 0, 0), 0.22)
    f.koerper(PLAN, [(22.3, 2.6, 0), (24.4, 0.2, 0), (27.2, 0, 0), (31.4, 1.1, 0), (32.9, 2.2, -0.3)], 'weiss', 0.24, **T)
    for v in (1, -1):
        # Keilmodule vorn: Aussenplatten mit Abstand, dahinter Halter
        W = Matrix.Translation((9.4, v * 11.4, 27.6)) @ Matrix.Rotation(math.radians(-28 * v), 4, 'Z')
        if not (wrack and v > 0):
            f.wange([(10.6, 0.6), (10.2, -1.6), (8.0, -4.0), (-8.4, -4.0), (-8.4, 3.4), (-7.4, 4.4), (6.4, 4.0)], v * 0.6, v * 3.4, 'weiss', 0.2, 0.05, wo=W, **T)
            A = W @ auf((0, v * 3.4, 0), (0, v, 0))
            h = 1 if A.to_3x3().col[1].z > 0 else -1
            for a, b, g in ((-4.6, 0.3, (6.0, 6.2)), (2.0, 0.2, (6.0, 5.6))):
                S.kachel(A @ hin(a, h * b, 0), (*g, 0.7), 'weiss')
            S.kasten(A @ hin(6.9, h * -0.4, 0), (2.2, 4.0, 0.5), 'team', 0.1)
            for a in (-6, 0, 6):
                S.rohr([W @ Vector((a, 0, 1.5)), W @ Vector((a, v * -1.8, 1.5))], 0.45, 'graphit', 7)
        # Turmseite: Staukaesten, Haltegriffe, Seil, Kennflaeche
        N = Vector((-0.04, v, 0.12))
        for i, x in enumerate((-5.0, -12.6, -20.0)):
            y = v * (14.0 if x > -14 else 13.3)
            Q = auf((x, y, 27.4), N)
            h = 1 if Q.to_3x3().col[1].z > 0 else -1
            if i < 2:
                S.kiste(Q @ hin(0, 0, -0.1), (6.8, 6.0, 2.3), 'weiss' if i else 'hell', 2)
            else:
                S.kasten(Q @ hin(0, 0, 0.1), (7.6, 6.6, 0.5), 'team', 0.12)
                for a in (-2.2, 0, 2.2):
                    S.kasten(Q @ hin(a, 0, 0.4), (0.35, 6.4, 0.5), 'graphit', 0.08)
        S.nebel(hin(1.5, v * 11.4, 33.4, dreh=v * 38), 8, 2)
        S.griff(auf((-1.0, v * 12.0, 32.6), (0, v * 0.6, 0.8)), 4.0, 0.8)
        S.griff(auf((-9.0, v * 12.4, 32.4), (0, v * 0.6, 0.8)), 4.0, 0.8)
        S.oese(hin(9.5, v * 5.2, dach(9.5) - 0.7))
        S.oese(hin(-22.0, v * 9.6, 32.8))
        # Energiespeicher am Heck: Zellen mit Kuehlrippen, Ringspule
        X = Matrix.Translation((-28.6, v * 6.6, 28.0)) @ Matrix.Rotation(1.5708, 4, 'Y')
        S.dreh(X, [(0, -3.6), (1.6, -3.6), (2.0, -3.2), (2.0, 3.0), (1.6, 3.4), (0, 3.4)], 'stahl', 18)
        for i in range(7):
            z = -2.8 + i * 0.86
            S.dreh(X @ hin(z=z), [(2.0, 0), (2.7, 0.04), (2.7, 0.24), (2.0, 0.28)], 'graphit' if i != 3 else 'kupfer', 20, False)
        if an():
            drehteil([(2.35, 0.42), (2.35, 0.72)], 'licht', wo=X, seiten=18, zu=False, schicht='licht', **T)
        S.rohr([(-26, v * 6.6, 30.6), (-28.0, v * 6.2, 31.4), (-29.4, v * 4.0, 31.0), (-29.0, v * 2.2, 29.6)], 0.32, 'gummi', 7, 5)
    # Heckkorb: Rohrrahmen, Geflecht, Gepaeck
    for z in (23.8, 26.6, 29.4, 32.0):
        S.rohr([(-26.5, -11.4, z), (-34.6, -10.6, z), (-35.4, -9.8, z), (-35.4, 9.8, z), (-34.6, 10.6, z), (-26.5, 11.4, z)], 0.26, 'graphit', 6)
    for y in (-9.8, -5, 0, 5, 9.8):
        S.rohr([(-35.4, y, 23.8), (-35.4, y, 32.0)], 0.24, 'graphit', 6)
        S.rohr([(-26.5, y, 23.8), (-35.4, y, 23.8)], 0.24, 'graphit', 6)
    for v in (1, -1):
        for x in (-29.5, -32.5):
            S.rohr([(x, v * 11.0, 23.8), (x, v * 11.0, 32.0)], 0.22, 'graphit', 6)
    if not wrack:
        S.plane(hin(-33.2, 0, 30.6, dreh=90), 17.0, 1.7, 'plane', 4)
        S.kanister(hin(-33.4, 7.6, 24.0, dreh=90), 'plane')
        S.kanister(hin(-33.4, -7.6, 24.0, dreh=90), 'graphit')
        S.kiste(hin(-33.2, 0, 24.0, dreh=90), (9.6, 3.8, 3.8), 'plane', 2)
    # Dachpanzer: einzelne Platten mit Fugen, dazwischen Leitungen und Schweissnaehte
    NEIG = auf((0, 0, 0), (0.075, 0, 1)).to_3x3().to_4x4()
    def platte(x, y, plan, schrauben=2.7):
        S.panzerplatte(Matrix.Translation((x, y, dach(x) - 0.52 if x > -6 else 32.88)) @ (NEIG if x > -6 else Matrix()), plan, 0.5, 'weiss', schrauben)
    platte(9.2, 0, [(-3.0, -4.6), (4.2, -3.2), (4.2, 3.2), (-3.0, 4.6)])
    for v in (1, -1):
        w = [(-3.4, -1.3), (3.0, -1.3), (3.0, 1.3), (-3.4, 1.3)]
        platte(-3.6 if v < 0 else -4.6, v * 10.6, w)
        platte(-15.6, v * 10.4, [(-4.2, -1.3), (4.2, -1.3), (4.2, 1.3), (-4.2, 1.3)])
        W = Matrix.Translation((9.4, v * 11.4, 27.6)) @ Matrix.Rotation(math.radians(-28 * v), 4, 'Z')
        if not (wrack and v > 0):                              # Oberkante der Keilmodule: Hebeoesen, Schrauben
            for a in (-4.8, 3.6):
                S.oese(W @ hin(a, v * 2.0, 4.2))
            S.reihe(W @ Vector((-6.4, v * 1.2, 4.3)), W @ Vector((5.6, v * 1.2, 4.0)), 7, r=0.17)
        S.rohr([(12.0, v * 8.6, 30.4), (6.0, v * 12.4, 31.9), (2.2, v * 12.9, 32.0)], 0.2, 'graphit', 6)
        S.leitung([(-14.0, v * 1.9, 33.05), (-26.0, v * 1.9, 33.05)], 0.2, schellen=3.0)
    S.leitung([(1.8, -6.4, dach(1.8) - 0.3), (-4.6, -3.6, dach(-4.6) - 0.3), (-12.0, -2.2, 33.05)], 0.22, 'gummi', 2.6)
    S.kasten(hin(-4.4, 0.4, 33.4), (3.0, 2.4, 1.1), 'hell', 0.18)                                        # Verteilerkasten
    S.reihe((-5.4, 1.3, 33.95), (-3.4, 1.3, 33.95), 3, r=0.13)
    S.rohr([(-21.4, 0, 33.0), (-21.4, 0, 38.4)], 0.22, 'graphit', 7)                                       # Windmesser
    S.dreh(hin(-21.4, 0, 38.4), [(0.5, 0), (0.62, 0.3), (0.62, 1.3), (0.4, 1.6), (0, 1.7)], 'hell', 12)
    for i in range(3):
        S.kasten(hin(-21.4, 0, 39.0, dreh=i * 120) @ hin(0.9, 0, 0), (0.9, 0.12, 0.12), 'graphit')
    S.kiste(hin(6.2, 5.0, dach(6.2) - 0.1, kipp=4), (5.0, 2.6, 1.9), 'plane', 1)                        # Munitionskaesten
    # Dach: Kommandantenkuppel, Ladeluke, Zieloptiken, Sensoren, Luefter
    K = hin(-9.0, 5.6, dach(-9) - 0.6)
    S.luke(K, 3.0, 'weiss', 8)
    S.luke(hin(-9.4, -5.6, dach(-9) - 0.6), 2.7, 'weiss')
    if not wrack:                                              # ferngesteuertes Geschuetz vor der Kuppel
        G = hin(-0.8, 6.4, dach(-1) - 0.3)
        S.dreh(G, [(2.3, 0), (2.3, 0.6), (1.7, 0.9), (1.5, 2.0), (0, 2.0)], 'graphit', 20)
        for v in (-1, 1):
            S.kasten(G @ hin(0, v * 1.25, 2.9), (2.4, 0.4, 2.6), 'weiss', 0.12, (0.7, 1.0))
        S.mg(G @ hin(1.4, 0, 4.2, kipp=-3), 10.0)
        S.kasten(G @ hin(0.8, -2.3, 3.8), (3.0, 1.5, 1.7), 'weiss', 0.2)
        S.dreh(G @ hin(2.3, -2.3, 3.9, kipp=90), [(0.55, 0), (0.55, 0.2), (0.42, 0.2), (0.38, 0.05), (0, 0.05)], 'glas', 12)
    Z = hin(4.4, -6.4, dach(4.4) - 0.6)                        # Hauptzielgeraet mit Klappen
    S.kasten(Z @ hin(z=1.7), (5.0, 4.4, 3.4), 'weiss', 0.3, (0.92, 0.9))
    S.kasten(Z @ hin(2.45, 0, 1.75), (0.5, 3.6, 2.4), 'graphit', 0.1)
    S.dreh(Z @ hin(2.7, -0.75, 1.8, kipp=90), [(0.86, 0), (0.86, 0.25), (0.7, 0.25), (0.62, 0.05), (0, 0.05)], 'glas', 16)
    for a in (-1, 1):
        S.kasten(Z @ hin(3.0, a * 1.9, 1.75, dreh=a * 24), (1.3, 0.16, 2.5), 'graphit')
        S.reihe(Z @ Vector((-1.9, a * 1.7, 3.4)), Z @ Vector((1.8, a * 1.7, 3.4)), 4, r=0.14)
    leuchte((7.35, -5.5, dach(4.4) + 1.2), (0.12, 1.1, 1.1), **T)
    P = hin(-17.6, 5.4, 32.7)                                  # Rundblickgeraet
    S.dreh(P, [(1.9, 0), (1.9, 0.5), (1.5, 0.7), (1.5, 1.8), (1.75, 2.0), (1.75, 4.2), (1.4, 4.6), (0, 4.7)], 'weiss', 22)
    S.kasten(P @ hin(1.45, 0, 3.1), (0.8, 1.7, 1.5), 'glas', 0.1)
    S.maschen(hin(-18.6, -5.4, 32.75), 6.0, 5.4, 0.75)
    S.kasten(hin(-13.6, 0, 32.95), (5.4, 3.2, 0.5), 'team', 0.12)
    S.deckel(hin(1.6, 0, dach(1.6) - 0.62, kipp=4), 6.0, 4.4)
    S.deckel(hin(-22.8, 0, 32.85), 4.4, 5.6)
    S.naht([(12.4, -4.2, dach(12.4) - 0.5), (12.4, 4.2, dach(12.4) - 0.5)], 0.12, 'weiss')
    S.antenne(hin(-24.0, 8.4, 32.7), 22)
    S.antenne(hin(-24.0, -8.4, 32.7), 15)
    if wrack:                                                  # abgerissener Stumpf
        X = Matrix.Translation((0, 0, ROHR.z)) @ Matrix.Rotation(1.75, 4, 'Y')
        drehteil([(3.0, 13), (3.0, 24), (2.7, 29), (2.0, 30.6), (1.6, 26)], 'stahl', wo=X, seiten=16, zu=False, **T)
        S.fertig()
        return
    # Gausskanone: Blende, Wiege, zwei Schienen in Spulenkoerpern, Kuehlrippen, Muendungsblock
    z = ROHR.z
    X = Matrix.Translation((0, 0, z)) @ Matrix.Rotation(1.5708, 4, 'Y')
    krumm = 1.5 if f.schaden() else 0
    def tief(x):
        return z - krumm * max(0, (x - 52) / 32) ** 2
    f.rumpf([(24, z - 2.6, 3.6), (14, z - 4.4, 5.0), (12, z - 3.4, 5.0), (12, z + 3.0, 5.0), (15, z + 3.7, 5.0), (24, z + 2.4, 3.6)], 'weiss', 0.3, **B)
    drehteil([(2.7, 23), (2.7, 27), (2.3, 27.6), (2.3, 40)], 'graphit', wo=X, seiten=20, **B)
    k.zug([((40, 0, z), 1.0, 1.0), ((54, 0, tief(54)), 1.0, 1.0), ((68, 0, tief(68)), 1.0, 1.0), ((82, 0, tief(82)), 1.0, 1.0)], 'schwarz', seiten=10, **B)
    for v in (1, -1):
        k.zug([((38, v * 1.75, z), 1.75, 0.75), ((54, v * 1.72, tief(54)), 1.65, 0.70), ((68, v * 1.68, tief(68)), 1.55, 0.66), ((80, v * 1.65, tief(80)), 1.45, 0.62)], 'weiss', seiten=12, eck=0.35, quer=(0, 0, 1), **B)
        L.reihe((41, v * 2.5, z + 0.9), (52, v * 2.45, z + 0.9), 7, (0, v, 0), 0.16)
        L.rohr([(15, v * 4.2, z + 3.6), (20, v * 4.4, z + 4.1), (27, v * 3.0, z + 3.5), (31, v * 2.9, z + 2.5)], 0.34, 'gummi', 7, 5)
        L.rohr([(15, v * 3.2, z + 3.8), (21, v * 3.2, z + 4.3), (28, v * 1.8, z + 3.8), (34, v * 1.7, z + 2.8)], 0.26, 'gummi', 7, 5)
        for x in (17, 21):
            L.bolzen(auf((x, v * 4.75, z), (0, v, 0)), 0.34)
    for i in range(9):                                         # Kuehlrippen auf dem Verschluss
        L.dreh(X @ hin(z=28.2 + i * 0.62), [(2.3, 0), (3.1, 0.04), (3.1, 0.22), (2.3, 0.26)], 'stahl', 22, False)
    for i, x in enumerate((35.4, 38.6, 47.5, 57.5, 67.5)):     # Spulen: Wicklung zwischen zwei Flanschen, Anschlusskasten
        g = 3.3 if i < 2 else 2.95 - (i - 2) * 0.14
        Y = Matrix.Translation((x, 0, tief(x))) @ Matrix.Rotation(1.5708, 4, 'Y')
        L.dreh(Y, [(g * 0.80, -1.15), (g * 1.05, -1.1), (g * 1.05, -0.75), (g * 0.86, -0.7), (g * 0.86, 0.7), (g * 1.05, 0.75), (g * 1.05, 1.1), (g * 0.80, 1.15)], 'graphit', 26, False)
        for j in range(4):
            L.dreh(Y @ hin(z=-0.60 + j * 0.31), [(g * 0.85, 0), (g * 0.96, 0.05), (g * 0.96, 0.22), (g * 0.85, 0.27)], 'kupfer', 26, False)
        for j in range(8):
            L.bolzen(Y @ hin(dreh=j * 45 + 22) @ hin(g * 0.95, 0, 1.08), 0.15)
        L.kasten(hin(x, 0, tief(x) + g * 1.05 + 0.3), (1.9, 1.7, 0.9), 'hell', 0.15)
        if i > 1:                                              # Speiseleitung auf der Oberseite
            q = (38.6, 47.5, 57.5, 67.5)[i - 2]
            L.rohr([(q + 0.9, 0.5, tief(q) + 3.2), ((q + x) / 2, 0.6, tief((q + x) / 2) + 2.35), (x - 0.9, 0.5, tief(x) + 3.0)], 0.22, 'gummi', 6, 5)
    leuchte((62, 0, tief(62) + 1.02), (9.0, 0.34, 0.2), **B)
    leuchte((52.5, 0, tief(52.5) + 1.02), (6.6, 0.34, 0.2), **B)
    leuchte((74, 0, tief(74) + 1.02), (6.0, 0.34, 0.2), **B)
    M = hin(80.8, 0, tief(80.8))
    quader((80.8, 0, tief(80.8)), (6.4, 4.9, 4.9), 'team', 0.5, segmente=2, **B)
    for a in (-1.7, 0, 1.7):
        for v in (1, -1):
            L.kasten(M @ hin(a, v * 2.42, 0), (0.75, 0.14, 2.9), 'schwarz')
            L.kasten(M @ hin(a, 0, v * 2.42), (0.75, 2.9, 0.14), 'schwarz')
    L.dreh(M @ hin(3.1, kipp=90), [(1.75, 0), (1.75, 0.35), (1.15, 0.35), (1.0, -0.6), (0, -0.6)], 'graphit', 20)
    for j in range(4):
        L.bolzen(auf((84.02, 1.95 * (1 if j % 2 else -1), tief(80.8) + 1.95 * (1 if j > 1 else -1)), (1, 0, 0)), 0.2)
    S.fertig()
    L.fertig()
    if not einzeln:
        f.muendungsfeuer((84, 0, ROHR.z), 40, 24, 'BARREL01')


def baue(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden)
    wanne()
    turm()
    if schaden < 2:                                            # Kennung hinten am Turm und auf der Bugplatte
        for v in (1, -1):
            schrift('07', auf((-20.0, v * 14.1, 27.4), (-0.04, v, 0.12), (-v, 0, 0)), 4.6, knochen='TURRET', team=True)


if __name__ == '__main__':
    f.haupt('JGMVAN', baue)
