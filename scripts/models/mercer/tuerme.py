"""Die zwei Verteidigungstuerme von General Mercer: Railgun-Turm (gegen Panzer) und Phalanx-Turm (gegen Flugzeuge und Infanterie).

  blender -b --factory-startup -P railgunturm.py -- <Ordner> <Zustand 0|1|2> <Schnee 0|1> [groesse] [proben] [schaubild.png]
  blender -b --factory-startup -P phalanxturm.py -- ...

Modelle JGMRAG und JGMPHA mit D, E und S wie bei den Gebaeuden. Grundflaeche rund, Halbmesser 12.
Knochen fuer das Spiel: TURRET01 dreht, TURRETEL neigt, BARREL01 stoesst zurueck, WEAPONA01 ist die Muendung. Ruhelage: Rohr nach +x, waagerecht.
"""
import math

import baukasten as k
import teile
from baukasten import Matrix, Vector, bolzen, drehteil, knochen, kugel, lage, quader, reifen, schlauch, walze, zug
from teile import an, leuchte, prisma


def sockel(seiten, versatz, hoehe):
    """Gepanzerter Fuss mit Stuetzen, Kabeln und Lichtfugen; oben Platz fuer den Drehkranz (Halbmesser 5,6)."""
    M = lage(dreh=versatz)
    drehteil([(12.0, 0), (12.0, 0.7), (11.0, 1.2), (0, 1.2)], 'beton', wo=M, seiten=seiten, fase=0.2)
    drehteil([(10.4, 1.0), (9.6, 1.6), (7.6, hoehe - 1.0), (7.0, hoehe - 0.2), (0, hoehe - 0.2)], 'weiss', wo=M, seiten=seiten, fase=0.25)
    c = math.cos(math.pi / seiten)
    for i in range(seiten):
        E = M @ lage(dreh=i * 360 / seiten)
        F = M @ lage(dreh=(i + 0.5) * 360 / seiten)
        zug([((11.2, 0, 0.7), 1.15, 1.0), ((9.8, 0, hoehe * 0.45), 0.95, 0.8), ((7.9, 0, hoehe - 0.7), 0.8, 0.65)], 'graphit', seiten=8, eck=0.5, quer=(0, 1, 0), wo=E)
        neig = math.degrees(math.atan2(2.0, hoehe - 2.6))
        N = F @ Matrix.Translation((8.75 * c, 0, hoehe * 0.5 + 0.2)) @ Matrix.Rotation(math.radians(-neig), 4, 'Y')
        b = 2 * 8.0 * math.sin(math.pi / seiten) - 2.0
        quader((0, 0, -0.4), (0.6, b, hoehe * 0.42), 'team' if i % 2 == 0 else 'stahl+gitter', 0.1, wo=N)
        leuchte((0.05, 0, hoehe * 0.29), (0.5, b, 0.45), wo=N)
        quader((11.3 * c, 0, 1.0), (1.2, b * 1.1, 0.6), 'gelb+warn' if i % 2 else 'graphit', 0.1, wo=F, schicht='klein')
    drehteil([(7.2, hoehe - 0.4), (7.2, hoehe + 0.3), (6.2, hoehe + 0.6), (0, hoehe + 0.6)], 'graphit', wo=M, seiten=24, fase=0.1)
    if an():
        reifen(6.6, 0.2, 'licht', wo=Matrix.Translation((0, 0, hoehe + 0.45)), seiten=32, rund=5, schicht='licht')


RAG_K, RAG_H = Vector((0, 0, 7.0)), Vector((-1.5, 0, 12.4))      # Drehkranz und Neigungsgelenk


def railgun(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden, schnee)
    sockel(8, 22.5, 6.4)
    knochen('TURRET01', RAG_K)
    knochen('TURRETEL', RAG_H, 'TURRET01')
    knochen('BARREL01', (6.0, 0, 13.0), 'TURRETEL')
    knochen('WEAPONA01', (23.2, 0, 13.0), 'BARREL01')
    T, E, B = (dict(knochen=n) for n in ('TURRET01', 'TURRETEL', 'BARREL01'))
    # Drehkranz mit Wangen
    drehteil([(6.0, 7.0), (6.0, 7.9), (5.2, 8.6), (0, 8.6)], 'weiss', seiten=20, fase=0.15, **T)
    for v in (1, -1):
        R = Matrix.Translation((0, v * 3.9, 0)) @ Matrix.Rotation(math.radians(90), 4, 'Z')
        prisma([(3.4, 8.2), (-4.4, 8.2), (-4.0, 12.0), (-1.0, 14.0), (1.2, 14.0), (2.6, 12.6)][::-1], -0.75, 0.75, 'weiss', 0.22, wo=R, **T)
        quader((-0.4, v * 4.75, 10.2), (4.2, 0.4, 2.2), 'team', 0.1, **T)
        walze((RAG_H.x, v * 4.4, RAG_H.z), (RAG_H.x, v * 5.2, RAG_H.z), 1.2, 'graphit', seiten=12, schicht='klein', **T)
        leuchte((RAG_H.x, v * 5.25, RAG_H.z), (0.9, 0.2, 0.9), **T)
        # Kondensatorflaschen hinten am Kranz
        if an() or v > 0:
            drehteil([(1.35, 0), (1.35, 4.2), (0.9, 4.9), (0, 5.0)], 'graphit', wo=lage((-4.9, v * 2.6, 8.0)), seiten=12, fase=0.08, **T)
            for z in (1.0, 2.2, 3.4):
                if an():
                    drehteil([(1.42, z), (1.42, z + 0.45)], 'licht', wo=lage((-4.9, v * 2.6, 8.0)), seiten=12, zu=False, schicht='licht', **T)
    # Verschluss, geneigt
    quader((-1.6, 0, 13.0), (8.6, 5.6, 4.2), 'hell', 0.4, **E)
    quader((-6.2, 0, 13.0), (1.8, 4.2, 3.2), 'graphit', 0.3, **E)
    leuchte((-7.15, 0, 13.0), (0.2, 2.6, 1.0), **E)
    quader((-1.2, 0, 15.3), (6.4, 3.0, 0.7), 'team', 0.12, **E)
    for i in range(3):
        leuchte((-3.0 + i * 1.8, 0, 15.7), (0.9, 2.0, 0.18), **E)
    quader((4.2, 0, 13.0), (4.4, 4.4, 3.6), 'graphit', 0.3, **E)
    for v in (1, -1):
        walze((-3.6, v * 2.1, 15.4), (4.8, v * 2.1, 15.2), 0.5, 'stahl', seiten=8, schicht='klein', **E)
        schlauch([(-5.4, v * 1.6, 14.4), (-6.8, v * 2.3, 15.6), (-3.6, v * 2.7, 16.0), (0.5, v * 2.6, 15.0)], 0.32, 'kupfer', seiten=6, unterteilt=4, schicht='klein', **E)
        leuchte((3.2, v * 2.25, 13.0), (0.7, 0.2, 2.2), **E)
        leuchte((4.9, v * 2.25, 13.0), (0.7, 0.2, 2.2), **E)
    # Zieloptik
    quader((1.6, 3.4, 15.0), (3.0, 1.2, 1.4), 'graphit', 0.2, schicht='klein', **E)
    leuchte((3.15, 3.4, 15.0), (0.2, 0.8, 0.8), **E)
    # Zwei lange Schienen mit gluehendem Spalt
    for v in (1, -1):
        krumm = 0 if an() or v > 0 else 0.7
        zug([((5.4, v * 1.25, 13.0), 1.45, 0.62), ((13.0, v * 1.15, 13.0), 1.25, 0.56), ((23.0, v * (1.05 + krumm), 13.0), 0.95, 0.5)], 'weiss', seiten=8, eck=0.45, quer=(0, 0, 1), **B)
        quader((10.6, v * 1.82, 13.0), (7.6, 0.25, 0.8), 'team', 0.06, **B)
    leuchte((14.0, 0, 13.0), (16.4, 1.35, 0.9), **B)
    for i in range(5):
        quader((7.2 + i * 3.5, 0, 13.0), (0.9, 4.5 - i * 0.32, 3.6 - i * 0.28), 'graphit', 0.2, **B)
    quader((22.6, 0, 13.0), (0.9, 3.0, 2.4), 'graphit', 0.2, **B)
    leuchte((23.1, 0, 13.0), (0.2, 1.4, 1.0), **B)
    umgebung(11)
    if schaden == 2:
        k.truemmer((-10, 10, -10, 10), 12, 1.4, gross=1.8)
    rauchpunkte()


PHA_K, PHA_H = Vector((0, 0, 7.4)), Vector((0, 0, 14.6))


def phalanx(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden, schnee)
    sockel(6, 0, 6.8)
    knochen('TURRET01', PHA_K)
    knochen('TURRETEL', PHA_H, 'TURRET01')
    knochen('BARREL01', (4.0, 0, 14.6), 'TURRETEL')
    knochen('WEAPONA01', (14.2, 0, 14.6), 'BARREL01')
    T, E, B = (dict(knochen=n) for n in ('TURRET01', 'TURRETEL', 'BARREL01'))
    drehteil([(6.0, 7.4), (6.0, 8.4), (5.0, 9.2), (0, 9.2)], 'weiss', seiten=20, fase=0.15, **T)
    for v in (1, -1):                                        # hohe Gabel
        zug([((-0.6, v * 3.6, 8.8), 2.6, 0.9), ((-0.4, v * 4.7, 11.6), 2.2, 0.8), ((0, v * 4.7, 14.6), 1.7, 0.75), ((0, v * 4.6, 16.4), 1.0, 0.6)], 'weiss', seiten=8, eck=0.5, quer=(1, 0, 0), **T)
        quader((-0.3, v * 5.55, 12.0), (2.6, 0.3, 2.6), 'team', 0.08, **T)
        walze((0, v * 5.0, 14.6), (0, v * 5.9, 14.6), 1.25, 'graphit', seiten=12, schicht='klein', **T)
        leuchte((0, v * 5.95, 14.6), (1.0, 0.2, 1.0), **T)
        quader((-3.8, v * 3.0, 10.0), (2.8, 2.2, 2.6), 'graphit', 0.25, **T)
        leuchte((-5.25, v * 3.0, 10.2), (0.2, 1.4, 1.2), **T)
        schlauch([(-3.6, v * 2.6, 11.2), (-3.8, v * 2.2, 13.2), (-2.6, v * 1.6, 14.4)], 0.35, 'kupfer', seiten=6, unterteilt=4, schicht='klein', **T)
    # Schuetzenkopf: Trommel, darueber die weisse Radarhaube
    quader((-0.4, 0, 14.6), (6.4, 6.6, 4.4), 'hell', 0.45, **E)
    quader((-4.2, 0, 14.6), (1.8, 4.6, 3.2), 'graphit', 0.3, **E)
    H = Matrix.Translation((-0.6, 0, 16.6))
    if an():
        drehteil([(2.9, 0), (2.9, 0.9), (2.5, 1.3), (2.5, 4.4), (2.2, 5.6), (1.4, 6.5), (0, 6.9)], 'weiss', wo=H, seiten=20, fase=0.08, **E)
        drehteil([(2.58, 1.8), (2.58, 2.5)], 'licht', wo=H, seiten=20, zu=False, schicht='licht', **E)
        drehteil([(2.58, 3.6), (2.58, 4.2)], 'team', wo=H, seiten=20, zu=False, **E)
    else:                                                    # Haube zerschossen, innen die Antenne
        drehteil([(2.9, 0), (2.9, 0.9), (2.5, 1.3), (2.5, 2.8)], 'weiss', wo=H, seiten=20, zu=False, **E)
        drehteil([(2.5, 1.0), (2.5, 4.4), (2.2, 5.4)], 'weiss', wo=H, seiten=10, a0=60, a1=210, **E)
        quader((0, 0, 2.6), (0.5, 2.8, 2.6), 'stahl+gitter', 0.05, wo=H, schicht='klein', **E)
    for v in (1, -1):                                        # Suchlichter
        quader((3.0, v * 2.6, 16.6), (1.8, 1.4, 1.4), 'graphit', 0.2, schicht='klein', **E)
        leuchte((3.95, v * 2.6, 16.6), (0.2, 0.9, 0.9), **E)
    # Laserbuendel: sechs Rohre um einen leuchtenden Kern
    X = Matrix.Translation((0, 0, 14.6)) @ Matrix.Rotation(math.radians(90), 4, 'Y')
    drehteil([(2.7, 2.6), (2.7, 4.4), (2.2, 5.0), (0, 5.0)], 'graphit', wo=X, seiten=18, fase=0.12, **E)
    kern = 'licht' if an() else 'schwarz'
    walze((4.6, 0, 14.6), (13.6, 0, 14.6), 0.55, kern, seiten=10, schicht='licht' if an() else 'klein', **B)
    for i in range(6):
        a = math.tau * i / 6
        y, z = 1.35 * math.cos(a), 14.6 + 1.35 * math.sin(a)
        walze((4.4, y, z), (13.8, y, z), 0.46, 'stahl', 0.40, 8, **B)
        walze((13.6, y, z), (14.1, y, z), 0.30, kern, seiten=8, schicht='licht' if an() else 'klein', **B)
    for x, r in ((5.8, 2.2), (9.2, 2.05), (12.6, 1.95)):
        drehteil([(r, x), (r, x + 0.7), (0.7, x + 0.7), (0.7, x), (r, x)], 'weiss' if x == 9.2 else 'graphit', wo=X, seiten=18, fase=0.06, **B)
    drehteil([(2.12, 9.4), (2.12, 9.7)], 'team', wo=X, seiten=18, zu=False, **B)
    umgebung(23)
    if schaden == 2:
        k.truemmer((-10, 10, -10, 10), 12, 1.4, seed=6, gross=1.8)
    rauchpunkte()


def umgebung(saat):
    """Stromkasten und Kabel auf dem Fuss."""
    W = lage((0, 0, 1.1), 180 + saat)
    quader((9.8, 0, 1.4), (2.0, 3.4, 2.6), 'graphit', 0.2, wo=W, schicht='klein')
    leuchte((10.85, 0, 1.7), (0.2, 2.2, 0.5), wo=W)
    for v in (1, -1):
        schlauch([W @ Vector(p) for p in ((9.0, v * 1.2, 2.6), (8.0, v * 1.4, 4.4), (7.0, v * 1.0, 5.6))], 0.28, 'kupfer', seiten=6, unterteilt=3, schicht='klein')
    for a in (40, 160, 280):
        W = lage(dreh=a + saat)
        walze(W @ Vector((11.0, 0, 1.0)), W @ Vector((11.0, 0, 3.4)), 0.22, 'stahl', seiten=6, schicht='klein')
        if an():
            kugel((11.0, 0, 3.6), 0.38, 'licht', 8, 6, wo=W, schicht='licht')


def rauchpunkte():
    for n, p in dict(SMOKE01=(-4, 3, 8), SMOKE02=(4, -4, 7), SPARK01=(5, 5, 6)).items():
        knochen(n, p)
