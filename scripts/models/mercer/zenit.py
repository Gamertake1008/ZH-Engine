"""Zenit, schwerer Flugabwehrpanzer von General Mercer: vier dicke Kanonen in zwei gepanzerten Gondeln beidseits des Turms.

  blender -b --factory-startup -P zenit.py -- <Ordner> <Zustand 0|1|2> 0 [groesse] [proben] [schaubild.png]      Modelle JGMZNI, JGMZNID, JGMZNIE

Knochen: TURRET dreht, TURRETEL neigt (bis 80 Grad), BARREL01-04 stossen zurueck, WEAPONA01-04 Muendungen, TURRETFX01-04 Muendungsfeuer,
GLUTA01-04 warmes und GLUTB01-04 gluehendes Rohr (blendet das Spiel nach laengerem Feuern ein), DAMPF01-04 Dampf an den Rohren,
RADAR dreht sich immer, TROMMEL01/02 nur in der Bewegung F (beim Schiessen).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import fahrwerk as f  # noqa: E402
from baukasten import Matrix, Vector, drehteil, knochen, quader  # noqa: E402
from detail import Satz, auf, hin  # noqa: E402
from feinheit import schrift  # noqa: E402
from laserfahrzeug import umriss  # noqa: E402
from teile import an, leuchte  # noqa: E402

VORN = Matrix.Rotation(1.5708, 4, 'Y')
DREH = Vector((-5, 0, 22.0))
NEIG = Vector((-7, 0, 41.0))
ROHRE = ((17.0, 45.2), (25.2, 38.2), (-17.0, 45.2), (-25.2, 38.2))       # y, z: innen hoch, aussen tief
MUND = 66.0
BILDER = 90


def wanne():
    S = Satz()
    f.rumpf([(50, 11.0, 15.6), (43, 5.0, 15.6), (-46, 5.0, 15.6), (-52, 11.0, 15.6), (-52, 16.4, 15.6), (49, 16.4, 15.6)], 'graphit', 0.25)
    # Bug: flache, tief gezogene Platte, Heck mit Motorraum
    f.rumpf([(51.6, 13.0, 15.8), (50.6, 15.0, 15.4), (28, 21.8, 17.0), (-49, 21.8, 17.0), (-52.6, 18.6, 16.4), (-52, 13.4, 15.8)], 'weiss', 0.25)
    f.rumpf([(27, 21.4, 11.4), (22.5, 24.4, 10.6), (-26, 24.4, 13.0), (-26, 21.4, 13.6)], 'weiss', 0.25)
    f.rumpf([(-27, 21.4, 15.0), (-28, 26.0, 13.6), (-47, 26.0, 13.2), (-51.0, 21.4, 14.6)], 'weiss', 0.25)
    B = auf((39.8, 0, 18.35), (0.288, 0, 0.958))               # Flaeche der Bugplatte
    for v in (1, -1):
        S.panzerplatte(B @ hin(0, v * 8.6, 0), [(-9.4, -7.6), (8.8, -7.4), (8.8, 5.2), (4.0, 7.2), (-9.4, 7.2)], 0.9, 'weiss', 2.8)
        S.kachel(B @ hin(-2.6, v * 8.4, 0.95), (6.6, 6.4, 0.7), 'team')
        S.oese(B @ hin(6.4, v * 3.8, 0.9))
        # Fahrer und Richtschuetze: Winkelspiegel
        S.luke(hin(25.0, v * 6.4, 23.2, kipp=8), 2.7, 'weiss', 5)
    S.panzerplatte(B @ hin(2.0, 0, 0.0), [(-6, -0.9), (5, -0.9), (5, 0.9), (-6, 0.9)], 1.2, 'graphit', 2.2)
    for v in (1, -1):
        f.kette_fein(S, v, (43.4, 11.4, 5.6), (-45.6, 11.8, 5.8), (34.4, -35.4, 8, 4.4), 17.0, 28.0, wanne=15.8, stuetz=4)
        f.wange([(51.6, 14.4), (52.0, 15.6), (45.0, 21.8), (-49.6, 21.8), (-53.4, 18.8), (-53.4, 17.8), (-48.6, 20.2), (44, 20.2)], v * 15.8, v * 29.2, 'weiss', 0.18)
        S.kasten(hin(52.0, v * 22.6, 13.4, kipp=-14), (0.4, 11.4, 3.6), 'gummi', 0.1)
        S.kasten(hin(-53.4, v * 22.6, 15.2, kipp=10), (0.4, 11.4, 5.0), 'gummi', 0.1)
        # Schuerzen: sechs schwere Module mit Zusatzkachel
        for i in range(6):
            if f.schaden() and (i, v) in ((2, 1), (4, -1)) or f.schaden() == 2 and i in (1, 3):
                continue
            x1 = 46.0 - i * 15.6
            x0 = x1 - 15.1
            A = auf(((x0 + x1) / 2, v * 29.1, 15), (0, v, 0))
            P = [(x0, 8.8), (x1, 8.8), (x1, 21.2), (x0, 21.2)]
            if i == 0:
                P = [(x0, 8.8), (x1 - 4.0, 8.8), (x1, 13.4), (x1, 21.2), (x0, 21.2)]
            S.panzerplatte(A, umriss(A, P), 1.5, 'team' if i in (1, 4) else 'weiss', 3.2)
            S.kasten(A @ hin(z=1.7), (9.6, 7.2, 0.6), 'team' if i in (1, 4) else 'weiss', 0.16)
            S.griff(A @ hin(0, 0, 2.0), 3.0, 0.7)
            for a in (-0.32, 0.32):
                S.kasten(auf(((x0 + x1) / 2 + a * 15, v * 29.5, 21.4), (0, v, 0)) @ hin(z=0.7), (1.8, 1.6, 2.0), 'graphit', 0.12)
        # Bug: Scheinwerfer, Haken, Kette
        S.kasten(hin(49.6, v * 11.2, 17.6), (2.4, 7.6, 3.2), 'graphit', 0.3)
        S.lampe(hin(51.2, v * 12.8, 17.7), 1.15)
        S.lampe(hin(51.2, v * 9.6, 17.7), 1.15)
        S.kasten(hin(50.2, v * 7.0, 11.4), (2.8, 1.6, 3.0), 'graphit', 0.2)
        S.rohr([(51.6 + 1.6 * math.cos(q), v * 7.0, 11.0 + 1.4 * math.sin(q)) for q in (math.tau * j / 14 for j in range(15))], 0.4, 'stahl', 7)
        # Kettenabdeckung: Kisten, Werkzeug, Leitungen
        S.kiste(hin(17.0, v * 23.6, 21.8), (15.0, 8.6, 4.2), 'weiss', 2)
        S.kiste(hin(1.0, v * 25.4, 21.8), (13.0, 5.2, 3.2), 'plane', 2)
        S.leitung([(30, v * 18.2, 22.0), (10, v * 17.4, 22.0), (-22, v * 17.8, 22.0)], 0.28, 'stahl', 3.6)
        S.riffel(hin(34.6, v * 22.6, 21.8), 13.0, 9.0)
        # Kuehler ueber den Ketten hinten: liegende Geblaese
        for x in (-19.6, -32.4):
            S.kasten(hin(x, v * 22.6, 23.2), (12.0, 11.4, 2.8), 'weiss', 0.35)
            S.geblaese(hin(x, v * 22.6, 24.8), 4.5, 1.8, 11, 'graphit')
        # Auspuff
        S.rohr([(-42.0, v * 20.0, 23.6), (-48.0, v * 20.6, 24.0), (-52.6, v * 20.8, 23.0), (-56.0, v * 20.8, 24.6)], 1.7, 'stahl', 14, 5)
        S.rohr([(-55.4, v * 20.8, 24.3), (-56.8, v * 20.8, 25.0)], 1.95, 'graphit', 14)
        for x in (-43.4, -46.0, -48.6):
            S.dreh(auf((x, v * 20.3, 23.8), (1, 0, 0)), [(1.75, 0), (2.3, 0.05), (2.3, 0.5), (1.75, 0.55)], 'graphit', 16, False)
        S.dreh(auf((-52.6, v * 14.0, 19.4), (-1, 0, 0)), [(0.9, 0), (0.9, 0.7), (0.7, 0.8), (0, 0.85)], 'rot', 12)
        S.oese(hin(-48.6, v * 12.4, 24.2))
    S.gitter(hin(-37.4, 0, 26.0), 13.0, 22.0, 13, 'hell', tief=0.7)
    S.deckel(hin(-46.6, 0, 25.0, kipp=0), 4.4, 16.0)
    S.gitter(auf((-52.4, 0, 15.8), (-1, 0, 0), (0, 1, 0)), 19.0, 3.6, 18, 'graphit')
    leuchte((-52.9, 0, 19.0), (0.3, 9.0, 0.55))
    S.kanister(hin(-54.0, 9.0, 13.4, dreh=90), 'plane')
    S.kanister(hin(-54.0, -9.0, 13.4, dreh=90), 'plane')
    S.antenne(hin(-27.0, 11.0, 24.4), 20)
    S.fertig()
    f.rauch((-38, 4, 28), (26, -6, 26), (-8, 6, 40), (44, 5, 20))


def turm(wrack):
    knochen('TURRET', DREH)
    T = dict(knochen='TURRET')
    S = Satz('TURRET')
    D = hin(DREH.x)
    drehteil([(18.4, 21.8), (18.4, 25.0), (17.4, 26.6), (0, 26.6)], 'graphit', wo=D, seiten=44, **T)
    for i in range(30):
        S.bolzen(D @ hin(0, 0, 24.9, dreh=i * 12) @ hin(17.8, 0, 0.3), 0.3)
    drehteil([(18.5, 23.0), (18.5, 23.7)], 'licht' if an() else 'schwarz', wo=D, seiten=44, zu=False, schicht='licht' if an() else 'klein', **T)
    # Turmkoerper: schmal zwischen den Gondeln, vorn keilfoermig, hinten Munition und Radar
    f.rumpf([(16.0, 27.0, 5.4), (17.6, 30.0, 5.0), (8.6, 47.0, 6.4), (-10, 49.6, 7.6), (-26, 49.0, 7.8), (-31.6, 44.0, 7.6), (-31.6, 32.0, 7.6), (-24, 26.8, 8.4)], 'weiss', 0.3, **T)
    f.rumpf([(10, 26.4, 12.6), (9, 30.2, 11.4), (-20, 30.2, 12.6), (-22, 26.4, 13.8)], 'graphit', 0.3, **T)
    G = auf((13.2, 0, 38.6), (0.884, 0, 0.468))                # vorn: Zielradar aus einzelnen Kacheln
    S.panzerplatte(G, [(-7.4, -4.6), (7.4, -4.0), (7.4, 4.0), (-7.4, 4.6)], 0.8, 'graphit', 2.2)
    for i in range(6):
        for j in range(4):
            S.kasten(G @ hin(-5.2 + i * 2.08, -2.7 + j * 1.8, 1.0), (1.6, 1.4, 0.5), 'glas' if (i + j) % 3 else 'hell', 0.1)
    for v in (-1, 1):
        leuchte((0, v * 4.25, 0.95), (12.6, 0.4, 0.3), wo=G, **T)
    for v in (1, -1):
        S.panzerplatte(hin(-9.0, v * 4.4, 49.3, kipp=2), [(-8.4, -2.4), (7.4, -2.4), (7.4, 1.8), (-8.4, 2.6)], 0.5, 'weiss', 2.6)
        A = auf((-24.6, v * 7.7, 38.6), (0, v, 0))
        S.panzerplatte(A, umriss(A, [(-29.4, 31.4), (-21.4, 31.4), (-20.4, 44.6), (-28.4, 45.4), (-29.4, 43.0)]), 0.8, 'team', 2.6)
        S.gitter(A @ hin(0, 0, 0.8), 5.4, 7.4, 9, 'graphit', tief=0.4)
        # Lagerboecke der Achse
        f.wange([(2, 30.0), (-16.4, 30.0), (-13.4, 41.4), (-10.4, 45.0), (-3.6, 45.0), (-0.6, 41.4)], v * 7.0, v * 10.2, 'weiss', 0.3, 0.03, **T)
        S.gelenk((NEIG.x, v * 9.4, NEIG.z), 4.6, 1.6)
        S.rohr([(5.0, v * 9.0, 30.0), (1.4, v * 9.2, 35.4)], 1.35, 'graphit', 14)
        S.rohr([(2.0, v * 9.2, 34.6), (-1.4, v * 9.3, 39.4)], 0.75, 'stahl', 12)
        # Munitionsketten vom Heck in die Gondeln
        W = [(-28.0, v * 7.6, 34.0), (-31.0, v * 11.0, 33.6), (-29.4, v * 15.0, 34.0), (-24.4, v * 16.6, 36.6), (-19.4, v * 16.8, 39.6)]
        P = [Vector(p) for p in W]
        for a, b in zip(P, P[1:]):
            n = max(2, round((b - a).length / 1.05))
            for i in range(n):
                S.kasten(auf(a.lerp(b, (i + 0.5) / n), (0, 0, 1), b - a), (0.82, 4.4, 2.0), 'hell' if i % 2 else 'graphit', 0.12)
        S.nebel(auf((10.6, v * 10.8, 31.6), (0.5, v * 0.8, 0.5)), 4, 2)
        S.leitung([(-18, v * 8.0, 47.6), (-6, v * 7.4, 48.0), (4, v * 6.6, 47.0)], 0.24, 'kupfer', 3.2)
        S.oese(hin(-27.0, v * 5.4, 48.6))
    S.luke(hin(-1.4, 0, 48.9, kipp=8), 3.0, 'weiss', 7)
    S.deckel(auf((-31.7, 0, 38.0), (-1, 0, 0), (0, 1, 0)), 11.0, 8.4)
    # Mast mit Suchradar: gewoelbtes Gitter auf eigenem Knochen
    S.dreh(hin(-21.0, 0, 48.6), [(4.4, 0), (4.4, 1.4), (3.4, 2.2), (2.6, 3.6), (2.6, 5.2), (0, 5.2)], 'graphit', 26)
    for i in range(12):
        S.bolzen(hin(-21, 0, 50.0, dreh=i * 30) @ hin(3.9, 0, 0.1), 0.22)
    knochen('RADAR', (-21.0, 0, 54.0), 'TURRET')
    if not wrack:
        R = Satz('RADAR', wo=hin(-21.0, 0, 54.0))
        R.dreh(hin(z=-0.2), [(2.4, 0), (2.4, 1.2), (1.4, 1.8), (1.4, 3.4), (0, 3.4)], 'stahl', 22)
        R.kasten(hin(-1.6, 0, 3.6), (3.2, 6.4, 2.4), 'weiss', 0.3)
        def schale(y, z):
            return -0.030 * y * y - 0.055 * z * z + 4.2
        for i in range(13):                                    # Gitterstaebe
            y = -11.4 + i * 1.9
            R.rohr([(schale(y, z), y, 5.6 + z) for z in (-3.6, -1.8, 0, 1.8, 3.6)], 0.16, 'hell', 5)
        for z in (-3.6, -2.4, -1.2, 0, 1.2, 2.4, 3.6):
            R.rohr([(schale(y, z), y, 5.6 + z) for y in (q * 1.9 - 11.4 for q in range(13))], 0.30 if abs(z) > 3.5 else 0.14, 'graphit' if abs(z) > 3.5 else 'hell', 6)
        for v in (-1, 1):
            R.rohr([(schale(v * 11.4, z), v * 11.4, 5.6 + z) for z in (-3.6, 0, 3.6)], 0.32, 'graphit', 7)
            R.rohr([(-1.0, v * 2.6, 3.8), (schale(v * 7.6, 0) - 0.3, v * 7.6, 5.6)], 0.36, 'graphit', 7)
        R.rohr([(1.0, 0, 2.6), (8.0, 0, 2.6), (9.4, 0, 4.4)], 0.42, 'graphit', 8, 4)
        R.kasten(hin(9.4, 0, 5.6), (1.4, 4.6, 2.0), 'team', 0.25)
        for v in (-1, 1):
            leuchte((-21.0 + schale(v * 11.4, 0) + 0.4, v * 11.6, 59.6), (0.5, 0.5, 5.6), knochen='RADAR')
        R.fertig()
        quader((-21.0, 0, 56.4), (2.4, 13, 3.4), 'graphit', 0.3, knochen='RADAR')           # damit das Radar Schatten wirft
    S.antenne(hin(-28.6, 5.4, 48.0), 17)
    S.fertig()


def gondeln(wrack):
    knochen('TURRETEL', NEIG, 'TURRET')
    E = dict(knochen='TURRETEL')
    L = Satz('TURRETEL')
    L.rohr([(NEIG.x, -13, NEIG.z), (NEIG.x, 13, NEIG.z)], 3.0, 'stahl', 20)
    for v in (1, -1):
        m = v * 21.0
        # Panzergehaeuse: schraeg gestufter Querschnitt, der beide Rohre umschliesst
        P = [(v * 11.4, 47.6), (v * 13.6, 50.4), (v * 20.6, 50.4), (v * 30.4, 41.8), (v * 30.4, 35.4), (v * 27.4, 32.8), (v * 19.6, 32.8), (v * 11.4, 39.0)]
        if v < 0:
            P = P[::-1]
        def schale(x0, x1, art, rand=0.0, fase=0.4):
            bm = k.bmesh.new()
            my, mz = m, 41.8
            Q = [(y - math.copysign(min(rand, abs(y - my)), y - my), z - math.copysign(min(rand, abs(z - mz)), z - mz)) for y, z in P]
            a, b = ([bm.verts.new((x, y, z)) for y, z in Q] for x in (x0, x1))
            n = len(Q)
            for i in range(n):
                bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
            bm.faces.new(a)
            bm.faces.new(b)
            k.teil(bm, art, fase=fase, **E)
        schale(-18.6, 9.0, 'weiss')
        schale(8.6, 12.6, 'graphit', 1.0)
        schale(-20.4, -18.2, 'graphit', 1.4)
        # Oben: Deckel, Kuehlrippen mit Lichtspalt, Hausfarbe
        L.panzerplatte(hin(-6.0, v * 17.0, 50.4), [(-11.4, -2.6), (13.4, -2.6), (13.4, 2.6), (-11.4, 2.6)], 0.6, 'team', 2.8)
        N = auf((-5.0, v * 25.5, 46.1), (0, v * 0.66, 0.752))
        L.panzerplatte(N, [(-12.0, -5.2), (12.4, -5.2), (12.4, 5.2), (-12.0, 5.2)], 0.6, 'weiss', 2.9)
        for i in range(9):
            L.kasten(N @ hin(-8.0 + i * 2.0, 0, 1.1), (0.8, 8.0, 1.2), 'graphit', 0.12)
        leuchte((0, 0, 0.72), (15.6, 6.4, 0.3), wo=N, **E)
        A = auf((-5.0, v * 30.4, 38.6), (0, v, 0))
        L.panzerplatte(A, umriss(A, [(-16.6, 36.0), (6.6, 36.0), (6.6, 41.2), (-16.6, 41.2)]), 0.7, 'weiss', 2.8)
        L.kasten(A @ hin(z=0.9), (9.0, 2.6, 0.5), 'schwarz', 0.1)                                    # Auswurf der Huelsen
        for a in (-1, 1):
            L.kasten(A @ hin(a * 5.0, 0, 1.2), (0.7, 3.8, 1.2), 'graphit', 0.12)
        for i in range(5):
            L.kasten(A @ hin(-10.4 + i * 0.95, 0, 0.86, roll=0, dreh=24), (0.42, 3.4, 0.14), 'gelb')
        L.oese(hin(6.2, v * 15.0, 51.0))
        L.oese(hin(-16.0, v * 15.0, 51.0))
        # Trommel hinten: dreht beim Schiessen
        n = f'TROMMEL{1 if v > 0 else 2:02d}'
        o = Vector((-14.6, v * 21.0, 36.6))
        knochen(n, o, 'TURRETEL')
        drehteil([(7.2, -4.6), (7.2, 4.6)], 'graphit', wo=Matrix.Translation(o) @ f.Y_ACHSE, seiten=24, knochen=n)
        Q = Satz(n, wo=Matrix.Translation(o))
        Y = f.Y_ACHSE
        for z in (-5.0, 4.2):
            Q.dreh(Y @ hin(z=z), [(6.4, 0), (7.9, 0.05), (7.9, 0.75), (6.4, 0.8)], 'weiss', 30, False)
        for i in range(12):                                    # Granaten in der Trommel
            H = Y @ hin(dreh=i * 30) @ hin(6.7, 0, -4.0)
            Q.dreh(H, [(1.25, 0), (1.25, 5.0), (1.0, 5.6), (1.0, 7.0), (0.5, 8.0), (0, 8.2)], 'kupfer', 12)
        for u in (-1, 1):
            Q.dreh(Y @ (hin() if u > 0 else hin(roll=180)), [(5.4, 4.8), (3.0, 5.6), (2.8, 6.4), (0, 6.4)], 'graphit', 20)
        Q.fertig()
        # Rueckholzylinder unter und Speicherspulen neben den Rohren
        for y, z in ((v * 20.2, 34.6), (v * 21.6, 48.6)):
            L.rohr([(6.0, y, z), (16.0, y, z)], 1.5, 'graphit', 14)
            L.rohr([(15.0, y, z), (24.6, y, z)], 0.8, 'stahl', 12)
        L.rohr([(12, v * 14.0, 40.6), (17, v * 14.4, 38.4), (22.6, v * 15.0, 40.8)], 0.6, 'gummi', 9, 6)
        L.rohr([(12, v * 29.0, 43.0), (17, v * 29.4, 44.6), (22.6, v * 27.6, 41.6)], 0.6, 'gummi', 9, 6)
        L.kasten(hin(-20.8, v * 21.0, 45.4), (1.6, 10, 3.4), 'graphit', 0.3)
        leuchte((-21.7, v * 21.0, 45.4), (0.3, 7.6, 0.6), **E)
    L.fertig()
    for i, (y, z) in enumerate(ROHRE):
        rohr(i + 1, y, z, wrack)


def rohr(nr, y, z, wrack):
    """Dickes Rohr mit Kuehlmantel, Verschlussblock, Beschleunigerringen und schwerer Muendungsbremse."""
    n = f'BARREL{nr:02d}'
    knochen(n, (10, y, z), 'TURRETEL')
    knochen(f'WEAPONA{nr:02d}', (MUND, y, z), n)
    knochen(f'DAMPF{nr:02d}', (MUND - 14, y, z + 2), n)
    W = Matrix()
    if wrack:
        if nr == 2:
            return
        W = Matrix.Translation((10, y, z)) @ Matrix.Rotation(0.05 * nr, 4, 'Y') @ Matrix.Rotation(0.03 * (nr - 2), 4, 'Z') @ Matrix.Translation((-10, -y, -z))
    X = hin(0, y, z) @ VORN
    q = dict(knochen=n)
    drehteil([(2.9, -4), (2.9, 24), (2.35, 25), (2.05, 54), (2.05, 57)], 'graphit', wo=W @ X, seiten=26, **q)
    B = Satz(n, wo=W)
    B.dreh(X, [(4.0, 11.8), (4.0, 15.2), (3.6, 15.8), (3.6, 17.0), (3.0, 17.4)], 'weiss', 26, False)
    for i in range(10):
        B.bolzen(X @ hin(z=13.4, dreh=i * 36) @ hin(3.95, 0, 0, kipp=90), 0.24)
    for i in range(9):                                         # Kuehlrippen
        B.dreh(X @ hin(z=18.2 + i * 1.5), [(2.9, 0), (3.75, 0.08), (3.75, 0.62), (2.9, 0.7)], 'stahl', 26, False)
    for w in range(4):                                         # Zugstangen am Mantel
        H = X @ hin(dreh=45 + w * 90)
        B.rohr([H @ Vector((3.5, 0, 17)), H @ Vector((3.3, 0, 33))], 0.3, 'kupfer' if w % 2 else 'graphit', 7)
    B.dreh(X, [(2.4, 32.2), (3.7, 32.6), (3.7, 35.4), (2.3, 35.8)], 'team', 26, False)
    for i, a in enumerate((38.0, 42.6, 47.2)):                 # Beschleunigerringe: geben den Granaten den letzten Stoss
        B.dreh(X @ hin(z=a), [(2.1, 0), (3.4, 0.3), (3.4, 0.9), (2.9, 1.1), (2.9, 1.9), (3.4, 2.1), (3.4, 2.7), (2.1, 3.0)], 'hell', 26, False)
        if an():
            drehteil([(2.95, a + 1.1), (2.95, a + 1.9)], 'licht', wo=W @ X, seiten=22, zu=False, schicht='licht', **q)
        B.kasten(X @ hin(-3.4, 0, a + 1.5), (0.8, 1.3, 2.2), 'graphit', 0.15)
    B.rohr([X @ Vector(p) for p in ((-3.6, 0, 18), (-4.2, 0, 30), (-4.0, 0, 40), (-3.6, 0, 48.6))], 0.38, 'gummi', 8, 4)
    # Muendungsbremse: drei Kammern mit seitlichen Fenstern
    B.dreh(X, [(2.05, 52.0), (3.3, 52.8), (3.3, 54.2), (2.7, 54.4)], 'weiss', 26, False)
    for a in (54.4, 58.2, 62.0):
        for w in range(4):
            B.kasten(X @ hin(dreh=45 + w * 90) @ hin(2.75, 0, a + 1.4), (1.0, 2.4, 3.0), 'weiss', 0.16)
        B.dreh(X @ hin(z=a + 2.5), [(1.7, 0), (3.5, 0.1), (3.5, 1.2), (1.7, 1.3)], 'weiss', 26, False)
    B.dreh(X, [(3.5, 65.4), (3.1, MUND), (1.75, MUND), (1.6, 60), (0, 59.9)], 'graphit', 26, False)
    B.fertig()
    if k.ZUSTAND['schaden'] < 2:
        f.muendungsfeuer((MUND - 1.0, y, z), 24, 17, n, nr)
        aussen = [(2.14, 26.0), (2.14, 32.0), (3.76, 32.6), (3.76, 35.4), (2.14, 36.2)]
        for a in (38.0, 42.6, 47.2):
            aussen += [(2.14, a - 0.1), (3.46, a + 0.25), (3.46, a + 2.75), (2.14, a + 3.1)]
        aussen += [(2.14, 51.8), (3.4, 52.7), (3.6, 53.4), (3.6, MUND)]
        f.glut(f'GLUTA{nr:02d}', n, X, [(r, h) for r, h in aussen if h > 44])
        f.glut(f'GLUTB{nr:02d}', n, X, aussen)


def bewegung():
    """Immer: das Radar dreht sich. F (beim Schiessen): dazu die Trommeln."""
    def dreh(achse, runden):
        w = [math.pi * runden * b / BILDER for b in range(BILDER)]
        return [(0, 0, math.sin(a), math.cos(a)) if achse == 'z' else (0, math.sin(a), 0, math.cos(a)) for a in w]
    R = ('RADAR', k.w.ANIM_CHANNEL_Q, dreh('z', 1))
    T = [(f'TROMMEL{i:02d}', k.w.ANIM_CHANNEL_Q, dreh('y', 3)) for i in (1, 2)]
    return BILDER, [R], ('F', BILDER, [R] + T)


def baue(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden)
    wanne()
    turm(schaden == 2)
    gondeln(schaden == 2)
    if schaden < 2:
        for v in (1, -1):
            schrift('Z-04', auf((-39.0, v * 14.6, 23.4), (0, v, 0.2), (-v, 0, 0)), 2.8)


if __name__ == '__main__':
    f.haupt('JGMZNI', baue, bewegung, dict(abstand=235, hoehe=26))
