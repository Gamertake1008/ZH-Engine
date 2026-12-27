"""Neue Stellungen, Waffenfabrik und Stellungs-Dozer des Superwaffengenerals (USA). Baukasten von General Mercer (../mercer).

  blender -b --factory-startup -P stellungen.py -- <atlas|tomahawk|longrange|bunker|fabrik|tor|arme|warnlicht|dozer> <Ordner> <Zustand 0|1|2> <Schnee 0|1> [groesse] [proben] [schaubild.png]

Modelle JGXATL, JGXTOM, JGXLRT, JGXBUN, JGXFAB, JGXDOZ mit D (beschaedigt), E (fast zerstoert), S (Schnee). Lack: Wuestensand der US-Armee.
Tuerme: TURRET01 dreht, TURRETEL neigt, BARREL01.. stossen zurueck, WEAPONA01.. sind die Muendungen. Ruhelage nach +x, waagerecht.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mercer'))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import baukasten as k  # noqa: E402
import fahrwerk as f  # noqa: E402
import teile  # noqa: E402
import waffenfabrik as wf  # noqa: E402
from baukasten import Matrix, Vector, drehteil, knochen, kugel, lage, quader, walze, zug  # noqa: E402
from detail import Satz, auf, hin  # noqa: E402
from teile import an, leuchte, prisma  # noqa: E402

k.FARBEN.update(weiss=(0.47, 0.41, 0.30), hell=(0.33, 0.30, 0.235), graphit=(0.075, 0.075, 0.072), beton=(0.33, 0.30, 0.25))
k.FAHRZEUGFARBEN.update(weiss=(0.43, 0.36, 0.245), hell=(0.27, 0.235, 0.175))
SACK = (0.36, 0.30, 0.20)
k.FARBEN['sack'] = SACK
RZ = Matrix.Rotation(math.radians(90), 4, 'Z')
QUER = Matrix.Rotation(math.radians(90), 4, 'Y')            # Drehteil laengs +x


def seite(profil, y0, y1, art, fase=0.25, wo=None, **q):
    """Profil in (x, z), quer von y0 bis y1."""
    P = [(-x, z) for x, z in profil]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) < 0:
        P = P[::-1]
    prisma(P, y0, y1, art, fase, wo=(wo or Matrix()) @ RZ, **q)


def saecke(punkte, lagen=2, z=0.3):
    """Sandsackreihe entlang einer Linie."""
    for a, b in zip(punkte, punkte[1:]):
        a, b = Vector((*a, 0)), Vector((*b, 0))
        l = (b - a).length
        n = max(1, round(l / 2.6))
        w = math.degrees(math.atan2(b.y - a.y, b.x - a.x))
        for j in range(lagen):
            for i in range(n - j % 2):
                p = a + (b - a) * ((i + 0.5 + 0.5 * (j % 2)) / n)
                kugel((0, 0, 0), 1.0, 'sack', 10, 6, wo=lage((p.x, p.y, z + 0.62 + j * 1.05), w + (i * 37 % 9 - 4)) @ Matrix.Diagonal((1.42, 0.95, 0.68, 1)), schicht='klein')


def fundament(r, seiten, hoch=1.4, versatz=0.0):
    M = lage(dreh=versatz)
    drehteil([(r, 0), (r, 0.6), (r - 1.0, hoch), (0, hoch)], 'beton', wo=M, seiten=seiten, fase=0.25)
    c = math.cos(math.pi / seiten)
    for i in range(seiten):
        F = M @ lage(dreh=(i + 0.5) * 360 / seiten)
        b = 2 * r * math.sin(math.pi / seiten)
        if i % 2 == 0:
            quader((r * c - 0.9, 0, hoch + 0.1), (1.4, b * 0.72, 0.3), 'gelb+warn', 0.05, wo=F, schicht='klein')
        for v in (1, -1):
            walze(F @ Vector((r * c - 1.0, v * b * 0.42, hoch)), F @ Vector((r * c - 1.0, v * b * 0.42, hoch + 0.5)), 0.42, 'stahl', seiten=8, schicht='klein')


def panzerring(r, z, h, seiten, tuer=()):
    """Schraege Panzerschuerzen rings um den Drehkranz."""
    c = math.cos(math.pi / seiten)
    b = 2 * r * math.sin(math.pi / seiten)
    for i in range(seiten):
        F = lage(dreh=i * 360 / seiten)
        if not an() and i in (1, 4):
            continue
        N = F @ Matrix.Translation((r * c, 0, z + h / 2)) @ Matrix.Rotation(math.radians(-14), 4, 'Y')
        quader((0, 0, 0), (1.5, b * 0.95, h), 'weiss' if i % 3 else 'hell', 0.35, wo=N)
        quader((0.85, 0, h * 0.12), (0.4, b * 0.55, h * 0.36), 'team' if i % 3 == 1 else 'graphit', 0.1, wo=N, schicht='klein')
        S = Satz(schicht='klein', wo=N)
        for v in (1, -1):
            S.reihe((0.8, v * b * 0.42, -h * 0.36), (0.8, v * b * 0.42, h * 0.36), 4, (1, 0, 0), 0.26)
        S.fertig()


# ---------------------------------------------------------------- Atlas: schweres Zwillingsgeschuetz
ATL_H = Vector((2.0, 0, 15.0))


def atlas(schaden=0, schnee=0):
    k.neu(schaden, schnee)
    fundament(25.0, 8, 1.6, 22.5)
    drehteil([(18.0, 1.4), (17.0, 5.4), (15.4, 6.6), (0, 6.6)], 'hell', seiten=24, fase=0.3)
    panzerring(19.4, 1.4, 6.0, 8)
    drehteil([(15.8, 6.4), (15.8, 7.4), (14.6, 7.9), (0, 7.9)], 'graphit', seiten=36, fase=0.12)
    knochen('TURRET01', (0, 0, 7.6))
    knochen('TURRETEL', ATL_H, 'TURRET01')
    T, E = dict(knochen='TURRET01'), dict(knochen='TURRETEL')
    # Turmhaus: keilfoermige Front, breites Heck mit Munitionsaufzug
    seite([(11.5, 8.0), (13.6, 10.4), (9.4, 18.6), (3.0, 21.0), (-12.0, 20.4), (-15.4, 16.6), (-15.4, 8.0)], -4.2, 4.2, 'weiss', 0.45, **T)
    for v in (1, -1):
        a, b = sorted((v * 9.0, v * 13.0))
        seite([(9.4, 8.0), (10.8, 10.0), (7.0, 17.0), (1.0, 19.0), (-11.0, 18.6), (-13.8, 15.2), (-13.8, 8.0)], a, b, 'weiss', 0.4, **T)
        a, b = sorted((v * 4.0, v * 9.2))
        seite([(-3.0, 8.0), (-3.0, 18.4), (-11.4, 18.4), (-14.4, 15.8), (-14.4, 8.0)], a, b, 'hell', 0.35, **T)
        quader((4.6, v * 6.6, 8.9), (10.0, 5.2, 1.8), 'graphit', 0.2, **T)
        S = Satz('TURRET01', 'klein')
        A = auf((-2.0, v * 13.05, 13.0), (0, v, 0), (1, 0, 0))
        S.panzerplatte(A @ hin(-5.4, 0, 0), [(-4.6, -3.6), (4.6, -3.6), (4.6, 3.6), (-4.6, 3.6)], 0.55, 'team', 2.2)
        S.gitter(A @ hin(4.6, 0, 0.1), 5.6, 5.4, 7, 'stahl')
        S.reihe((-12.6, v * 13.05, 9.0), (8.6, v * 13.05, 9.0), 10, (0, v, 0), 0.28)
        S.griff(auf((-6.0, v * 11.0, 18.8)), 3.2)
        S.luke(hin(-6.6, v * 11.0, 18.8), 1.7, 'hell')
        S.rohr([(8.8, v * 11.0, 12.6), (12.8, v * 11.6, 12.6), (12.8, v * 11.6, 17.0)], 0.22, 'graphit', 6)
        S.kiste(hin(-16.6, v * 9.0, 9.0), (3.0, 6.4, 4.6), 'hell')
        S.nebel(auf((9.0, v * 11.0, 15.0), (0.7, 0, 0.7), (0, 1, 0)), 4, 2)
        S.fertig()
        leuchte((-4.0, v * 13.3, 17.2), (9.0, 0.25, 0.6), **T)
        # Kondensatorbaenke hinter dem Turm: Strom fuer die Beschleunigerspulen
        for i in range(3):
            drehteil([(1.5, 0), (1.5, 6.6), (1.0, 7.4), (0, 7.4)], 'graphit', wo=lage((-12.4 + i * 3.6, v * 6.6, 18.2)), seiten=14, fase=0.1, **T)
            if an():
                drehteil([(1.58, 4.8), (1.58, 5.6)], 'licht', wo=lage((-12.4 + i * 3.6, v * 6.6, 18.2)), seiten=14, zu=False, schicht='licht', **T)
    # Rohre mit Wiege, Ruecklaufbremse, Spulenringen und Muendungsbremse
    for i, v in enumerate((1, -1)):
        n = f'BARREL{i + 1:02d}'
        y = v * 6.6
        knochen(n, (10.0, y, 15.0), 'TURRETEL')
        knochen(f'WEAPONA{i + 1:02d}', (45.0, y, 15.0), n)
        B = dict(knochen=n)
        quader((5.0, y, 15.0), (14.0, 5.0, 5.4), 'hell', 0.5, **E)
        quader((12.6, y, 15.0), (3.0, 5.6, 6.2), 'weiss', 0.5, **E)
        for w in (1, -1):
            walze((3.0, y + w * 1.5, 18.2), (17.5, y + w * 1.5, 18.2), 0.75, 'graphit', seiten=12, schicht='klein', **E)
            walze((17.5, y + w * 1.5, 18.2), (22.0, y + w * 1.5, 18.2), 0.42, 'stahl', seiten=10, schicht='klein', **B)
        kaputt = not an() and v < 0
        W = Matrix.Translation((14.0, y, 15.0)) @ (Matrix.Rotation(math.radians(9), 4, 'Y') if kaputt else Matrix()) @ QUER
        drehteil([(2.3, 0), (2.3, 9), (1.9, 9.6), (1.9, 19), (1.65, 19.5), (1.65, 26.5), (2.35, 26.8), (2.35, 31.0), (1.15, 31.0), (1.15, 26.0)], 'graphit', wo=W, seiten=24, fase=0.05, **B)
        for x in (3.0, 6.6, 12.0, 15.4):
            drehteil([(3.0, x), (3.0, x + 1.5), (1.9, x + 1.5), (1.9, x), (3.0, x)], 'weiss', wo=W, seiten=8, fase=0.12, **B)
        if an():
            for x in (4.7, 13.7):
                drehteil([(2.42, x), (2.42, x + 0.8)], 'licht', wo=W, seiten=20, zu=False, schicht='licht', **B)
        for x in (27.6, 29.4):
            for w in (1, -1):
                quader((0, w * 2.0, x), (2.4, 1.2, 0.9), 'schwarz', 0.05, wo=W, schicht='klein', **B)
        drehteil([(2.0, 20.6), (2.0, 22.4)], 'team', wo=W, seiten=20, zu=False, **B)
    walze((ATL_H.x, -12.0, 15.0), (ATL_H.x, 12.0, 15.0), 1.6, 'stahl', seiten=16, **E)
    # Feuerleitradar und Antennen auf dem Dach
    S = Satz('TURRET01', 'klein')
    S.dreh(hin(-7.0, 0, 20.6), [(2.6, 0), (2.6, 1.2), (1.4, 1.8), (1.4, 4.2), (0, 4.2)], 'graphit', 18)
    seite([(-5.8, 24.0), (-4.8, 24.4), (-5.8, 30.4), (-6.8, 30.0)], -4.6, 4.6, 'hell', 0.2, **T)
    S.gitter(auf((-5.0, 0, 27.4), (0.98, 0, 0.16), (0, 1, 0)), 8.0, 4.8, 9, 'stahl')
    S.luke(hin(2.0, 1.8, 20.8), 1.9, 'hell')
    S.lampe(hin(7.0, 2.6, 19.8), 0.9)
    S.lampe(hin(7.0, -2.6, 19.8), 0.9)
    S.antenne(hin(-14.0, 3.0, 17.0), 15)
    S.antenne(hin(-14.0, -3.0, 17.0), 11)
    S.fertig()
    # Granaten auf Paletten, Saecke rings herum
    for a in (118, 242):
        W = lage(dreh=a) @ lage((21.4, 0, 1.6), 90)
        quader((0, 0, 0.3), (6.4, 3.4, 0.6), 'graphit', 0.1, wo=W, schicht='klein')
        for i in range(4):
            drehteil([(0.7, 0), (0.7, 2.6), (0.5, 3.5), (0, 4.3)], 'team' if i % 2 else 'stahl', wo=W @ lage((-2.2 + i * 1.5, 0, 0.6)), seiten=12, schicht='klein')
    for a0 in (20, 200, 290):
        saecke([(26.2 * math.cos(math.radians(a0 + d)), 26.2 * math.sin(math.radians(a0 + d))) for d in (0, 14, 28, 42)], 3, 0.0)
    ende(16, (-14, 14), 20)


# ---------------------------------------------------------------- Tomahawk-Stellung
def tomahawk(schaden=0, schnee=0):
    k.neu(schaden, schnee)
    fundament(20.0, 4, 1.4, 45)
    quader((0, 0, 2.4), (21, 20, 2.4), 'hell', 0.4)
    drehteil([(9.4, 3.2), (9.4, 4.6), (8.4, 5.2), (0, 5.2)], 'graphit', seiten=28, fase=0.12)
    H = Vector((-6.0, 0, 11.0))
    knochen('TURRET01', (0, 0, 5.0))
    knochen('TURRETEL', H, 'TURRET01')
    knochen('BARREL01', (0, 0, 13.0), 'TURRETEL')
    T, E = dict(knochen='TURRET01'), dict(knochen='TURRETEL')
    drehteil([(8.8, 5.0), (8.8, 6.6), (7.6, 7.4), (0, 7.4)], 'weiss', seiten=28, fase=0.2, **T)
    for v in (1, -1):
        a, b = sorted((v * 6.6, v * 8.4))
        seite([(4.0, 6.6), (-9.6, 6.6), (-9.0, 12.4), (-6.6, 14.0), (-4.2, 13.4), (0.0, 9.6), (4.0, 8.6)], a, b, 'weiss', 0.3, **T)
        walze((H.x, v * 8.3, H.z), (H.x, v * 9.3, H.z), 1.6, 'graphit', seiten=16, schicht='klein', **T)
        S = Satz('TURRET01', 'klein')
        S.kasten(hin(-3.4, v * 8.55, 9.2), (6.0, 0.4, 2.2), 'team', 0.1)
        S.rohr([(5.0, v * 3.6, 7.4), (6.6, v * 3.6, 9.6)], 0.8, 'graphit', 12)                    # Hubzylinder
        S.rohr([(6.4, v * 3.6, 9.4), (8.0, v * 3.6, 11.4)], 0.45, 'stahl', 10)
        S.fertig()
    # Werfer: vier gepanzerte Behaelter, in jedem ein Marschflugkoerper
    L0, L1 = -13.0, 17.0
    for z in (13.0, 18.6):
        for v in (1, -1):
            y = v * 2.95
            n = {(18.6, 1): 1, (18.6, -1): 2, (13.0, 1): 3, (13.0, -1): 4}[(z, v)]
            knochen(f'WEAPONA{n:02d}', (L1 + 1.0, y, z), 'TURRETEL')
            for q, g in (((0, 2.55, 0), (L1 - L0, 0.5, 5.4)), ((0, -2.55, 0), (L1 - L0, 0.5, 5.4)), ((0, 0, 2.45), (L1 - L0, 5.2, 0.5)), ((0, 0, -2.45), (L1 - L0, 5.2, 0.5))):
                if not an() and n == 1 and q[2] > 0:
                    continue
                quader(((L0 + L1) / 2, y + q[1], z + q[2]), g, 'weiss', 0.12, **E)
            quader((L0 + 1.0, y, z), (1.0, 4.8, 4.6), 'graphit', 0.1, **E)
            if an() or n != 1:
                W = Matrix.Translation((L0 + 3, y, z)) @ QUER
                drehteil([(1.55, 0), (1.55, 23.0), (1.35, 25.2), (0.8, 27.2), (0, 28.0)], 'stahl', wo=W, seiten=18, **E)
                drehteil([(1.6, 21.6), (1.6, 22.8)], 'team', wo=W, seiten=18, zu=False, **E)
                drehteil([(1.6, 19.4), (1.6, 20.2)], 'gelb', wo=W, seiten=18, zu=False, schicht='klein', **E)
    S = Satz('TURRETEL', 'klein')
    for x in (-11.0, -4.0, 3.0, 10.0, 16.2):                      # Spannringe um alle vier
        for z in (10.0, 21.6):
            S.kasten(hin(x, 0, z), (1.2, 12.6, 0.6), 'graphit', 0.1)
        for v in (1, -1):
            S.kasten(hin(x, v * 5.95, 15.8), (1.2, 0.6, 11.8), 'graphit', 0.1)
            S.reihe((x, v * 6.3, 11.6), (x, v * 6.3, 20.0), 4, (0, v, 0), 0.24)
    for v in (1, -1):
        for x in (-7.5, 6.5):
            S.kasten(hin(x, v * 5.9, 15.8), (4.6, 0.3, 3.6), 'team', 0.08)
        S.kasten(hin(-0.5, v * 5.9, 15.8), (4.8, 0.3, 2.0), 'gelb+warn', 0.05)
        S.leitung([(-13.4, v * 2.0, 19.0), (-14.6, v * 2.4, 15.0), (-11.0, v * 3.0, 10.0), (-7.0, v * 3.6, 8.0)], 0.35, 'schwarz')
    S.lampe(hin(15.0, 0, 22.2), 0.8)
    S.fertig()
    for v in (1, -1):
        leuchte((2.0, v * 5.98, 20.4), (10.0, 0.2, 0.5), **E)
    # Leitstand mit Radarschirm und Ersatzraketen
    quader((-13.0, 12.6, 4.8), (8.0, 6.4, 6.6), 'weiss', 0.4)
    quader((-13.0, 12.6, 8.4), (8.6, 7.0, 0.7), 'graphit', 0.15)
    S = Satz(schicht='klein')
    S.tuer(auf((-8.95, 12.6, 4.6), (1, 0, 0), (0, 1, 0)), 3.0, 5.0, 'hell')
    S.gitter(auf((-13.0, 15.9, 5.4), (0, 1, 0), (1, 0, 0)), 4.6, 2.6, 6)
    S.dreh(hin(-14.0, 12.6, 8.6), [(0.7, 0), (0.7, 4.4), (0, 4.4)], 'stahl', 10)
    D = auf((-13.6, 12.6, 13.6), (0.9, 0, 0.42), (0, 1, 0))
    S.dreh(D, [(3.4, 1.2), (2.4, 0.4), (1.0, 0.0), (0.05, 0), (0.05, -0.3), (1.0, -0.3), (2.5, 0.1), (3.6, 1.1)], 'hell', 24, False)
    S.rohr([D @ Vector((0, 0, 0)), D @ Vector((0, 0, 2.6))], 0.2, 'graphit', 6)
    S.antenne(hin(-16.0, 14.6, 8.6), 12)
    for i in range(2):
        W = Matrix.Translation((-2.0 + 0, -13.4 - i * 3.6, 2.6)) @ QUER
        S.dreh(W, [(0, -8), (1.4, -8), (1.4, 5.5), (1.2, 7.4), (0, 9.4)], 'stahl', 16)
        S.dreh(W, [(1.46, 2.0), (1.46, 3.2)], 'team', 16, False)
    for x in (-8, 2):
        S.kasten(hin(x, -15.2, 1.7), (1.0, 7.2, 0.9), 'graphit', 0.1)
    S.fertig()
    leuchte((-8.85, 15.0, 6.6), (0.2, 0.9, 0.5))
    saecke([(19.0, -9.0), (19.0, 9.0), (14.0, 16.6)], 3, 0.2)
    saecke([(-18.4, -9.0), (-18.4, 6.0)], 3, 0.2)
    ende(8, (-12, 12), 18)


# ---------------------------------------------------------------- Longrange-Turm
def longrange(schaden=0, schnee=0):
    k.neu(schaden, schnee)
    fundament(12.5, 6, 1.4)
    drehteil([(9.6, 1.4), (8.6, 5.0), (6.6, 6.4), (0, 6.4)], 'weiss', seiten=6, fase=0.35)
    S = Satz(schicht='klein')
    # Turmschaft: gepanzerter Kern, aussen Gitterstreben
    drehteil([(4.6, 6.0), (4.2, 22.0), (5.4, 24.0), (0, 24.0)], 'hell', seiten=6, fase=0.25)
    for i in range(6):
        a, b = math.radians(i * 60), math.radians(i * 60 + 60)
        P = lambda w, r, z: Vector((r * math.cos(w), r * math.sin(w), z))
        zug([(tuple(P(a, 7.8, 5.6)), 0.6, 0.6), (tuple(P(a, 5.9, 23.4)), 0.5, 0.5)], 'graphit', seiten=8, eck=0.6)
        for z0, z1, r0, r1 in ((6.4, 12.0, 7.6, 7.0), (12.0, 17.6, 7.0, 6.4), (17.6, 23.0, 6.4, 5.9)):
            S.rohr([P(a, r0, z0), P(b, r1, z1)], 0.24, 'stahl', 6)
            S.rohr([P(b, r0, z0), P(a, r1, z1)], 0.24, 'stahl', 6)
            S.rohr([P(a, r1, z1), P(b, r1, z1)], 0.28, 'graphit', 6)
        F = lage(dreh=i * 60 + 30)
        quader((4.0, 0, 14.0), (0.5, 3.0, 5.0), 'team' if i % 2 else 'graphit', 0.1, wo=F, schicht='klein')
        if i % 2 == 0:
            leuchte((4.25, 0, 19.2), (0.25, 2.2, 0.7), wo=F)
        quader((7.4, 0, 3.4), (1.0, 4.4, 1.6), 'gelb+warn' if i % 3 == 0 else 'graphit', 0.12, wo=F, schicht='klein')
    for z in range(9):                                            # Leiter
        S.rohr([(-6.9 + z * 0.12, -0.9, 6.8 + z * 1.9), (-6.9 + z * 0.12, 0.9, 6.8 + z * 1.9)], 0.14, 'gelb', 6)
    drehteil([(8.4, 23.6), (8.8, 24.6), (8.8, 25.2), (0, 25.2)], 'graphit', seiten=12, fase=0.1)       # Buehne
    for i in range(12):
        a, b = math.radians(i * 30), math.radians(i * 30 + 30)
        S.rohr([(8.5 * math.cos(a), 8.5 * math.sin(a), 25.0), (8.5 * math.cos(a), 8.5 * math.sin(a), 27.4), (8.5 * math.cos(b), 8.5 * math.sin(b), 27.4)], 0.15, 'gelb', 6)
    S.fertig()
    K = Vector((0, 0, 25.2))
    H = Vector((0, 0, 31.4))
    knochen('TURRET01', K)
    knochen('TURRETEL', H, 'TURRET01')
    knochen('BARREL01', H, 'TURRETEL')
    T, E = dict(knochen='TURRET01'), dict(knochen='TURRETEL')
    drehteil([(5.0, 25.2), (5.0, 26.4), (3.6, 27.2), (3.0, 29.0), (0, 29.0)], 'weiss', seiten=20, fase=0.15, **T)
    quader((-0.6, 0, 31.2), (6.0, 5.4, 6.0), 'weiss', 0.5, **T)
    quader((-4.2, 0, 31.0), (2.0, 4.2, 4.4), 'graphit', 0.25, **T)
    quader((2.6, 0, 32.4), (1.0, 3.6, 2.2), 'glas', 0.15, **T)                                   # Zieloptik
    leuchte((3.15, 0, 30.2), (0.2, 3.0, 0.5), **T)
    walze((0, -6.0, H.z), (0, 6.0, H.z), 1.2, 'graphit', seiten=14, **E)
    n = 0
    for v in (1, -1):                                             # je Seite ein Vierfachwerfer
        y = v * 7.6
        if not an() and v < 0:
            quader((-1.0, y, 30.0), (9.0, 4.6, 3.6), 'graphit', 0.3, wo=lage((0, 0, 0), 0), **E)
        else:
            quader((0.4, y, H.z), (13.0, 5.2, 5.2), 'weiss', 0.4, **E)
            quader((0.4, y + v * 2.7, H.z), (7.0, 0.4, 2.4), 'team', 0.1, **E)
            quader((-6.4, y, H.z), (1.0, 4.6, 4.6), 'graphit', 0.2, **E)
            leuchte((0.4, y + v * 2.75, H.z + 1.9), (7.0, 0.25, 0.4), **E)
        for w, u in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            n += 1
            p = Vector((7.0, y + w * 1.25, H.z + u * 1.25))
            knochen(f'WEAPONA{n:02d}', p + Vector((0.8, 0, 0)), 'TURRETEL')
            if an() or v > 0:
                W = Matrix.Translation(p) @ QUER
                drehteil([(1.05, -0.4), (1.05, 0.5), (0.85, 0.5), (0.85, -0.4)], 'graphit', wo=W, seiten=16, zu=False, schicht='klein', **E)
                drehteil([(0.7, -0.5), (0.5, 0.5), (0, 1.1)], 'stahl', wo=W, seiten=14, schicht='klein', **E)
    # Suchradar oben
    S = Satz('TURRET01', 'klein')
    S.dreh(hin(-1.4, 0, 34.2), [(1.4, 0), (1.4, 1.0), (0.7, 1.6), (0.7, 3.4), (0, 3.4)], 'graphit', 14)
    D = auf((-0.8, 0, 39.0), (0.97, 0, 0.24), (0, 1, 0))
    S.kasten(D, (9.6, 4.0, 0.8), 'hell', 0.25)
    S.gitter(D @ hin(0, 0, 0.5), 8.6, 3.2, 11, 'stahl')
    S.antenne(hin(-3.4, 1.6, 34.2), 10)
    S.fertig()
    quader((-8.6, 5.6, 3.0), (3.4, 3.0, 3.4), 'graphit', 0.2, schicht='klein')
    saecke([(12.6, -6.0), (12.6, 6.0)], 2, 0.0)
    saecke([(-6.0, -12.0), (4.0, -12.4)], 2, 0.0)
    ende(6, (-8, 8), 26)


# ---------------------------------------------------------------- Bunker
def bunker(schaden=0, schnee=0):
    k.neu(schaden, schnee)
    fundament(24.0, 8, 1.0, 22.5)
    # Betonkoerper mit abgeschraegten Ecken, umlaufende Scharte, dickes Dach
    def ring(r, z0, z1, art, r1=None, **q):
        drehteil([(r, z0), (r1 or r, z1), (0, z1)], art, wo=lage(dreh=22.5), seiten=8, fase=0.35, **q)
    ring(19.6, 0.8, 7.0, 'beton', 18.8)
    ring(16.8, 7.0, 9.8, 'schwarz')
    ring(20.2, 9.8, 11.6, 'beton')
    ring(19.4, 11.6, 13.8, 'weiss', 16.4)
    c = math.cos(math.pi / 8)
    S = Satz(schicht='klein')
    for i in range(8):
        F = lage(dreh=i * 45)
        b = 2 * 19.0 * math.sin(math.pi / 8)
        if not an() and i in (1, 6):
            continue
        for v in (1, -1):                                       # Pfeiler in der Scharte
            quader((17.4 * c, v * b * 0.46, 8.4), (3.0, 1.6, 3.2), 'beton', 0.2, wo=F)
        N = F @ Matrix.Translation((19.4 * c, 0, 4.0))
        quader((0.3, 0, 0), (1.0, b * 0.62, 4.0), 'weiss' if i % 2 else 'hell', 0.25, wo=N)
        quader((0.9, 0, 0.2), (0.4, b * 0.30, 2.2), 'team' if i % 2 else 'graphit', 0.1, wo=N, schicht='klein')
        quader((19.6 * c, 0, 9.6), (2.2, b * 0.72, 0.6), 'graphit', 0.12, wo=F, schicht='klein')     # Panzerblende ueber der Scharte
        quader((18.6 * c, 0, 7.2), (1.4, b * 0.72, 0.5), 'stahl', 0.1, wo=F, schicht='klein')
        if i != 4:
            for y in (-2.6, 2.6):                               # Lafetten mit Laeufen
                S.rohr([F @ Vector((16.0, y, 8.3)), F @ Vector((21.6, y, 8.4))], 0.3, 'graphit', 8)
                S.kasten(F @ hin(16.8, y, 8.3), (2.4, 0.9, 1.1), 'graphit', 0.1)
        leuchte((18.9 * c, 0, 12.4), (0.3, 3.0, 0.5), wo=F @ Matrix.Rotation(0, 4, 'Y'))
        knochen(f'FIREPOINT{i + 1:02d}', F @ Vector((20.0, 0, 8.6)))
    # Eingang hinten (-x) mit Panzertuer und Vorbau
    quader((-20.6, 0, 4.6), (5.0, 9.0, 8.0), 'beton', 0.4)
    quader((-20.6, 0, 9.0), (6.0, 10.0, 1.0), 'graphit', 0.2)
    S.tuer(auf((-23.15, 0, 4.4), (-1, 0, 0), (0, 1, 0)), 4.6, 6.4, 'graphit', glas=False)
    leuchte((-23.3, 0, 8.2), (0.2, 3.0, 0.5))
    # Dach: Panzerkuppel des Beobachters, Luke, Luefter, Funk, Tarnnetz-Rollen
    drehteil([(5.6, 13.6), (5.6, 14.6), (4.8, 16.6), (2.6, 18.0), (0, 18.4)], 'weiss', seiten=16, fase=0.2)
    for i in range(8):
        F = lage(dreh=i * 45 + 11)
        quader((5.0, 0, 15.7), (0.8, 1.9, 0.9), 'glas', 0.08, wo=F, schicht='klein')
    S.luke(hin(9.8, 5.4, 13.9), 2.0, 'hell', offen=0)
    S.luke(hin(-8.0, 8.0, 13.9), 2.0, 'hell', offen=0)
    S.geblaese(hin(-9.4, -6.8, 13.9), 2.6, 1.8, 9, 'hell')
    S.kiste(hin(6.0, -10.6, 13.9, dreh=20), (5.0, 3.0, 2.4), 'hell')
    S.antenne(hin(-12.2, 2.0, 13.8), 17)
    S.antenne(hin(-12.2, -1.4, 13.8), 12)
    for a in (30, 150, 270):
        S.oese(lage(dreh=a) @ hin(14.0, 0, 13.6))
    S.rohr([(-5.0, 11.6, 13.9), (4.0, 12.8, 13.9)], 0.35, 'kupfer', 8)
    S.fertig()
    # Hausfarbe gross auf dem Dach
    for a in (0, 180):
        quader((11.6, 0, 13.95), (4.0, 7.0, 0.35), 'team', 0.08, wo=lage(dreh=a) if a else None, schicht='klein')
    for a0 in range(0, 360, 45):
        if a0 == 180:
            continue
        a, b = math.radians(a0 - 17), math.radians(a0 + 17)
        saecke([(23.2 * math.cos(a), 23.2 * math.sin(a)), (23.2 * math.cos(b), 23.2 * math.sin(b))], 3 if a0 % 90 else 4, 0.4)
    ende(10, (-14, 14), 14)


def ende(rauch, gebiet, hoch):
    if k.ZUSTAND['schaden'] == 2:
        k.truemmer((*gebiet, *gebiet), 18, 1.6, gross=2.4)
    for n, p in dict(SMOKE01=(-rauch * 0.5, rauch * 0.4, hoch * 0.7), SMOKE02=(rauch * 0.5, -rauch * 0.5, hoch * 0.6), SPARK01=(rauch * 0.6, rauch * 0.6, hoch * 0.5)).items():
        knochen(n, p)


# ---------------------------------------------------------------- Waffenfabrik: Tonnenhalle, Raketenmontage, Energieturm
X0, X1, YM, TOR_X, TOR_B, TOR_H = wf.X0, wf.X1, wf.YM, wf.TOR_X, wf.TOR_B, wf.TOR_H
ZM, R = 9.0, 26.6                                                 # Mittelpunkt und Halbmesser des Tonnendachs


def fabrik(schaden=0, schnee=0):
    k.neu(schaden, schnee)
    for n, (x, y) in wf.DOCK.items():
        knochen(n, (x, y, 0.26))
    wf.basis()
    n = 6
    l = (X1 - X0) / n
    S = Satz(schicht='klein')
    A = Matrix.Translation((0, YM, ZM)) @ QUER                    # Drehteil laengs x; Winkel 180 = oben
    for i in range(n):
        a = X0 + i * l
        if an() or i != 3:
            drehteil([(R, a + 0.5), (R, a + l - 0.5), (R - 1.4, a + l - 0.5), (R - 1.4, a + 0.5), (R, a + 0.5)], 'weiss' if i % 2 == 0 else 'hell', wo=A, seiten=28, a0=90, a1=270, zu=True)
            for w in (148, 180, 212):                              # Oberlichter und Dachfelder
                W = A @ lage(dreh=w)
                if i % 2:
                    leuchte((R + 0.15, 0, a + l / 2), (0.3, 5.0, l - 5.0), wo=W)
                else:
                    quader((R + 0.3, 0, a + l / 2), (0.7, 6.6, l - 4.4), 'team' if w == 180 else 'graphit', 0.12, wo=W, schicht='klein')
        drehteil([(R + 1.1, a - 0.7), (R + 1.1, a + 0.7), (R - 2.0, a + 0.7), (R - 2.0, a - 0.7), (R + 1.1, a - 0.7)], 'graphit', wo=A, seiten=28, a0=88, a1=272)    # Spanten
        for v in (1, -1):
            quader((a + l / 2, YM + v * (R - 0.8), ZM / 2 + 0.2), (l - 0.6, 2.0, ZM), 'beton', 0.3)
            quader((a + l / 2, YM + v * (R + 0.4), ZM / 2 + 0.6), (l - 5.0, 0.8, 4.6), 'team' if i % 2 else 'stahl+gitter', 0.12)
            quader((a, YM + v * (R + 0.2), ZM / 2 + 0.6), (2.2, 3.4, ZM + 1.0), 'graphit', 0.3)
    # Rueckwand und Stirn mit Torrahmen
    D = Matrix.Translation((0, YM, ZM)) @ QUER
    drehteil([(0, X0 + 0.5), (R - 1.2, X0 + 0.5), (R - 1.2, X0 + 2.0), (0, X0 + 2.0)], 'hell', wo=D, seiten=28, a0=90, a1=270)
    quader((X0 + 1.2, YM, ZM / 2), (1.6, 2 * R - 3, ZM), 'hell', 0.2)
    for v in (1, -1):
        y = YM + v * (TOR_B / 2 + 3.6)
        quader((X1 + 0.2, y, 14.6), (5.4, 7.4, 29.0), 'weiss', 0.6)
        quader((X1 + 3.0, y, 3.0), (1.4, 7.0, 5.0), 'gelb+warn', 0.3)
        quader((X1 + 3.1, y, 21.0), (0.6, 4.6, 7.0), 'team', 0.12)
        leuchte((X1 + 3.05, y - v * 2.8, 14.0), (0.35, 0.7, 15.0))
        S.reihe((X1 + 3.0, y + v * 2.8, 7.0), (X1 + 3.0, y + v * 2.8, 27.0), 9, (1, 0, 0), 0.4)
        S.lampe(hin(X1 + 2.6, y, 28.6), 1.5)
    quader((X1 + 0.2, YM, TOR_H + 3.8), (5.0, TOR_B + 13, 6.4), 'weiss', 0.6)
    quader((X1 + 2.8, YM, TOR_H + 1.2), (0.4, TOR_B - 1, 1.2), 'gelb+warn', 0, schicht='klein')
    for v in (1, -1):
        quader((X1 + 2.8, YM + v * 11.0, TOR_H + 4.6), (0.5, 12.0, 2.6), 'team', 0.12)
    if an():
        W = auf((X1 + 2.9, YM, TOR_H + 4.6), (1, 0, 0), (0, 1, 0))
        k.reifen(2.2, 0.34, 'licht', wo=W, seiten=5, rund=5, schicht='licht')
    bogen = [(YM + (R - 1.4) * math.cos(w), ZM + (R - 1.4) * math.sin(w)) for w in (math.radians(20 + i * 10) for i in range(15))]
    prisma([(y, z) for y, z in bogen if z > TOR_H + 0.4], X1 - 2.2, X1 - 0.6, 'graphit', 0.1)       # Giebel ueber dem Tor
    # Luefter auf dem First, zwei drehen
    for i in range(4):
        M = lage((X0 + 7 + i * 2 * l * 0.98 * 0.72, YM, ZM + R + 0.6))
        drehteil([(4.6, -1.4), (4.6, 2.2), (4.0, 3.0), (3.8, 1.8), (0, 1.8)], 'graphit', wo=M, seiten=20, fase=0.12)
        kn = f'FAN{i + 1:02d}'
        if an():
            knochen(kn, M @ Vector((0, 0, 2.4)))
        for q in range(6):
            zug([((0.5, 0, 2.2), 0.5, 0.12), ((2.2, 0, 2.4), 0.8, 0.12), ((3.6, 0, 2.6), 0.9, 0.1)], 'stahl', seiten=6, quer=(0, 1, 0.45), wo=M @ lage(dreh=q * 60), knochen=kn if an() else 'ROOTTRANSFORM', schicht='klein')
    # Raketenmontage: Sockelbau, darauf ein stehender Marschflugkoerper im Geruest
    quader((-31, 22, 6.0), (32, 40, 11.6), 'weiss', 0.6)
    quader((-31, 22, 12.4), (33, 41, 1.4), 'graphit', 0.3)
    for i in range(4):
        x = -43 + i * 8
        quader((x, 42.3, 6.4), (5.6, 0.9, 6.4), 'hell' if i % 2 else 'graphit', 0.2)
        leuchte((x, 42.8, 8.4), (4.4, 0.3, 1.0))
        quader((-14.7, 6.0 + i * 10.4, 6.4), (0.9, 6.4, 6.4), 'team' if i % 2 else 'hell', 0.2)
        leuchte((-14.2, 6.0 + i * 10.4, 10.4), (0.3, 5.0, 0.9))
    RA = Vector((-37.0, 14.0, 13.0))
    if an():
        drehteil([(3.0, 0), (3.0, 24), (2.7, 27), (1.7, 30.6), (0, 33)], 'weiss', wo=lage(tuple(RA)), seiten=24)
        drehteil([(3.06, 19), (3.06, 22)], 'team', wo=lage(tuple(RA)), seiten=24, zu=False)
        drehteil([(3.06, 6), (3.06, 7.4)], 'gelb+warn', wo=lage(tuple(RA)), seiten=24, zu=False, schicht='klein')
        for q in range(4):
            quader((4.4, 0, 3.2), (3.4, 0.4, 4.6), 'graphit', 0.1, wo=lage(tuple(RA), q * 90 + 45))
    hoch = 28 if an() else 14
    for x in (-5.2, 5.2):
        for y in (-5.2, 5.2):
            S.kasten(hin(RA.x + x, RA.y + y, RA.z + hoch / 2), (1.0, 1.0, hoch), 'gelb' if an() else 'graphit', 0.1)
    for j in range(int(hoch / 7)):
        z = RA.z + j * 7
        for a, b in (((-5.2, -5.2), (5.2, -5.2)), ((5.2, -5.2), (5.2, 5.2)), ((5.2, 5.2), (-5.2, 5.2)), ((-5.2, 5.2), (-5.2, -5.2))):
            S.rohr([(RA.x + a[0], RA.y + a[1], z), (RA.x + b[0], RA.y + b[1], z + 7)], 0.3, 'graphit', 6)
            S.rohr([(RA.x + a[0], RA.y + a[1], z + 7), (RA.x + b[0], RA.y + b[1], z + 7)], 0.34, 'gelb', 6)
    # Energieturm mit Spulenringen
    ET = lage((-22.0, 32.0, 13.0))
    drehteil([(5.4, 0), (5.4, 2.0), (3.4, 3.4), (3.0, 20), (4.2, 22), (4.2, 25), (2.0, 27.6), (0, 27.6)], 'hell', wo=ET, seiten=20, fase=0.15)
    for z in (5.0, 9.4, 13.8, 18.2):
        drehteil([(4.9, z), (4.9, z + 1.5), (3.2, z + 1.5), (3.2, z), (4.9, z)], 'graphit', wo=ET, seiten=20, fase=0.1)
        if an():
            drehteil([(3.45, z + 2.0), (3.45, z + 3.4)], 'licht', wo=ET, seiten=20, zu=False, schicht='licht')
    for i in range(2):                                              # Schornsteine
        M = lage((-38 + i * 14, 50.6, 0.2))
        drehteil([(3.6, 0), (3.6, 3), (2.6, 5), (2.3, 38), (2.9, 39), (2.9, 42), (1.9, 42), (1.9, 36)], 'hell' if an() or i else 'graphit', wo=M, seiten=20)
        drehteil([(2.52, 30), (2.45, 33)], 'team', wo=M, seiten=20, zu=False)
    S.fertig()
    wf.armsockel()
    wf.ausruestung()
    if schaden == 2:
        k.truemmer((8, 50, 0, 34), 26, 0.4, gross=3.0)
        k.truemmer((-14, 4, YM - 14, YM + 14), 22, 0.4, seed=5, gross=3.2)
        k.truemmer((-44, -18, 6, 38), 20, 13.4, seed=8, gross=2.8)
    for nm, p in dict(DAMPF01=(-38, 50.6, 43), DAMPF02=(-24, 50.6, 43), SMOKE01=(-10, YM + 4, 34), SMOKE02=(-22, 30, 18), SMOKE03=(20, YM - 6, 34), FIRE01=(-6, YM, 28), FIRE02=(8, 22, 4),
                      SPARK01=(33, YM + 19, 24), SPARK02=(-16, 4, 13)).items():
        knochen(nm, p)


# ---------------------------------------------------------------- Stellungs-Dozer: Kettenfahrzeug mit Ladekran, traegt einen fertigen Turmkopf
def dozer(schaden=0, schnee=0):
    import bulldozer as b
    k.neu(schaden)
    b.GELENK = Vector((24, 0, 11.0))
    S = Satz()
    f.rumpf([(33, 9, 14.4), (36, 15, 14.4), (30, 22.4, 14.0), (-40, 22.4, 14.0), (-43, 17, 14.0), (-39, 9, 14.0)], 'weiss', 0.4)
    for v in (1, -1):
        f.kette_fein(S, v, (31.0, 10.6, 5.2), (-37.0, 10.8, 5.4), (23.6, -28.6, 6, 4.2), 15.4, 25.6)
        # Kotfluegel, Staukaesten
        S.panzerplatte(hin(-4, v * 20.4, 19.6), [(-36, -5.6), (38, -5.6), (38, 5.6), (-36, 5.6)], 0.8, 'weiss', 4.5)
        for i, x in enumerate((-34, -24, -14)):
            S.kiste(hin(x, v * 20.6, 20.4), (8.6, 7.0, 4.4), ('hell', 'team', 'hell')[i])
        S.riffel(hin(14, v * 21.0, 20.6), 14, 7)
        S.lampe(hin(33.0, v * 8.4, 20.4), 1.3)
        S.oese(hin(34.4, v * 12.0, 13.0), 0.9)
        S.rohr([(22, v * 25.6, 20.4), (22, v * 25.6, 27.0), (8, v * 25.6, 27.0), (8, v * 25.6, 20.4)], 0.3, 'gelb', 7)
    # Gepanzerte Kabine vorn links, Motorhaube rechts
    f.rumpf([(26, 22, 7.6), (25.4, 27.5, 7.4), (18.5, 38, 6.4), (5, 38, 6.4), (3.0, 22, 7.6)], 'weiss', 0.35, wo=Matrix.Translation((0, 6.0, 0)))
    F = auf((22.6, 6.0, 32.6), (0.835, 0, 0.55), (0, 1, 0))
    S.panzerplatte(F, [(-6.0, -4.6), (6.0, -4.6), (5.3, 4.8), (-5.3, 4.8)], 0.5, 'graphit', 2.0)
    for y in (-2.75, 2.75):
        S.kasten(F @ hin(y, 0, 0.55), (4.7, 7.0, 0.2), 'glas', 0.05)
    for v in (1, -1):
        S.kasten(auf((13.0, 6.0 + v * 7.15, 32.0), (0, v, 0.13), (-v, 0, 0)), (8.0, 6.4, 0.5), 'graphit', 0.1)
        S.kasten(auf((13.0, 6.0 + v * 7.45, 32.0), (0, v, 0.13), (-v, 0, 0)), (7.0, 5.4, 0.3), 'glas', 0.05)
    S.panzerplatte(hin(11.6, 6.0, 38.1), [(-6, -5.6), (6, -5.6), (6, 5.6), (-6, 5.6)], 0.6, 'team', 2.4)
    for y in (1.6, 6.0, 10.4):
        S.lampe(hin(17.0, y, 38.8), 1.0)
    drehteil([(1.1, 38.6), (1.1, 40.4), (0.7, 41.2), (0, 41.2)], 'licht' if an() else 'schwarz', wo=hin(7.0, 10.0, 0), seiten=14, schicht='licht' if an() else 'klein')
    quader((14, -9.4, 25.4), (22, 9.6, 7.4), 'hell', 0.5)
    S.gitter(auf((14, -14.3, 25.6), (0, -1, 0), (1, 0, 0)), 15, 5.0, 11, 'graphit')
    S.gitter(hin(16, -9.4, 29.3), 12, 6.6, 10, 'graphit')
    X = hin(6.0, -11.4, 29.0)
    S.dreh(X, [(1.3, 0), (1.3, 2.0), (2.0, 2.4), (2.0, 8.0), (1.2, 8.4), (1.2, 12.0), (0.9, 12.0), (0.9, 9.0)], 'stahl', 18, False)
    knochen('EXHAUSTFX01', (6.0, -11.4, 41.6))
    # Ladeflaeche hinten: Turmkopf und Betonteile fuer die naechste Stellung
    quader((-22, 0, 22.8), (36, 30, 1.6), 'graphit', 0.3)
    for v in (1, -1):
        for i in range(5):
            S.kasten(hin(-38 + i * 8, v * 15.2, 24.6), (1.0, 0.8, 4.0), 'gelb', 0.1)
    if f.schaden() < 2:
        M = hin(-29.0, -5.0, 23.6)
        S.dreh(M, [(7.4, 0), (7.4, 1.6), (6.4, 2.4), (0, 2.4)], 'graphit', 28)
        f.rumpf([(-22, 26, 5.0), (-20.4, 29, 5.0), (-24, 34.5, 4.2), (-33, 34.5, 4.4), (-36, 31, 5.0), (-36, 26, 5.0)], 'weiss', 0.35, wo=Matrix.Translation((0, -5.0, 0)))
        for y in (-7.6, -2.4):
            S.rohr([(-21.5, y, 30.2), (-6.0, y, 30.2)], 0.95, 'graphit', 14)
            S.rohr([(-8.0, y, 30.2), (-4.4, y, 30.2)], 1.35, 'stahl', 14)
        S.seil([(-36, -13, 23.6), (-30, -8, 35.0), (-24, -13, 23.6)], 0.26, 'stahl')
        S.kiste(hin(-37.0, 9.4, 23.6), (4.6, 9.0, 5.0), 'hell')
    # Ladekran: Drehsaeule, Arm mit Hydraulik, Unterarm mit Haken
    s, e, z = Vector((-12, 9.6, 31.0)), Vector((-20, 11.5, 52.0)), Vector((3.0, 8.0, 60.0))
    knochen('ARM01', s)
    knochen('HAND01', e, 'ARM01')
    drehteil([(4.6, 23.4), (4.6, 25.2), (3.2, 26.4), (3.0, 31.0), (0, 31.0)], 'graphit', wo=hin(s.x, s.y, 0), seiten=20, fase=0.15)
    if f.schaden() < 2:
        A, H = Satz('ARM01'), Satz('HAND01')
        A.gelenk(s, 2.6, 3.0)
        A.armglied(s, e, 4.6, 4.0, 'gelb')
        f.zug_grob(s, e, 1.8, 'ARM01')
        A.rohr([(s.x + 2.0, s.y, s.z - 1.0), ((s.x + e.x) / 2 + 3.6, (s.y + e.y) / 2, (s.z + e.z) / 2 + 2)], 0.9, 'stahl', 12)
        H.gelenk(e, 2.4, 2.8)
        H.armglied(e, z, 3.8, 3.2, 'gelb')
        f.zug_grob(e, z, 1.4, 'HAND01')
        H.dreh(auf(z, (0, 1, 0)), [(1.6, -0.9), (1.6, 0.9), (0, 0.9)], 'graphit', 16)
        H.rohr([z, z + Vector((0, 0, -11))], 0.24, 'stahl', 6)
        H.kasten(hin(z.x, z.y, z.z - 12), (2.6, 2.0, 2.8), 'gelb', 0.2)
        H.rohr([(z.x, z.y, z.z - 13.4), (z.x, z.y, z.z - 15.0), (z.x + 1.2, z.y, z.z - 16.4), (z.x + 2.2, z.y, z.z - 15.2)], 0.42, 'stahl', 8, 3)
        A.fertig()
        H.fertig()
    S.antenne(hin(-2.0, 13.0, 24.0), 20)
    S.fertig()
    b.schild()
    f.rauch((-20, 0, 26), (14, -9, 29), (12, 6, 38), (-36, 5, 24))


def dozer_bewegung():
    import bulldozer as b
    n, K = b.bewegung()
    return n, [x for x in K if not x[0].endswith('02')]


SICHT = dict(abstand=110, winkel=35, neig=32, hoehe=10)
BAU = dict(atlas=('JGXATL', atlas, SICHT), tomahawk=('JGXTOM', tomahawk, dict(SICHT, abstand=90)), longrange=('JGXLRT', longrange, dict(SICHT, abstand=95, hoehe=18)),
           bunker=('JGXBUN', bunker, dict(SICHT, abstand=95, hoehe=7)))


if __name__ == '__main__':
    i = sys.argv.index('--') + 1
    was = sys.argv.pop(i)
    arg = sys.argv[i:]
    if was in BAU:
        kurz, bau, sicht = BAU[was]
        k.haupt(kurz, bau, None, sicht)
    elif was == 'fabrik':
        k.haupt('JGXFAB', fabrik, lambda: wf.dreher([f'FAN{i:02d}' for i in range(1, 5)], 61), dict(abstand=265, winkel=45, neig=38, hoehe=12))
    elif was == 'dozer':
        f.haupt('JGXDOZ', dozer, dozer_bewegung, dict(hoehe=20))
    else:
        name, bau, bewegung, licht = dict(tor=('JGXFABT', lambda: teile.rolltor(TOR_X, YM, TOR_B, TOR_H, 6), lambda: teile.rolltor_animation(TOR_H, 6, ganz=True), k.LILA),
                                          arme=('JGXFABK', wf.arme, wf.arm_animation, k.LILA), warnlicht=('JGXFABW', wf.warnlicht, lambda: wf.dreher(('WARN01', 'WARN02'), 31), (255, 150, 20)))[was]
        os.makedirs(arg[0], exist_ok=True)
        k.neu()
        bau()
        k.schreibe(name, arg[0], name, name + 'g', 512, 24, bewegung(), licht)
