"""Der Kern der AOD-Karte: Energiereaktor, den die Verteidiger schuetzen. Baukasten von General Mercer (../mercer).

  blender -b --factory-startup -P kern.py -- <Ordner> 0 0 [groesse] [proben] [schaubild.png]
Modell JGXKRN. Halbmesser 88, geschrieben 1,4-fach (123); RING01 und RING02 drehen sich um die Energiekugel. Das Licht ist fest blau (kein Besitzer).
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mercer'))
import baukasten as k  # noqa: E402
import teile  # noqa: E402
from baukasten import Matrix, Vector, drehteil, knochen, kugel, lage, quader, reifen, schlauch, walze, zug  # noqa: E402
from detail import Satz, auf, hin  # noqa: E402
from teile import leuchte, prisma  # noqa: E402

MITTE = Vector((0, 0, 46.0))
BLAU = (40, 165, 255)
RZ = Matrix.Rotation(math.radians(90), 4, 'Z')


def kern(schaden=0, schnee=0):
    k.neu(schaden, schnee)
    S = Satz(schicht='klein')
    # Fundament in drei Stufen, Lichtgraben, Warnrand
    drehteil([(88, 0), (88, 1.4), (86, 2.6), (0, 2.6)], 'beton', wo=lage(dreh=15), seiten=12, fase=0.4)
    drehteil([(66, 2.6), (66, 5.2), (64, 6.4), (0, 6.4)], 'graphit', wo=lage(dreh=15), seiten=12, fase=0.4)
    drehteil([(46, 6.4), (45, 9.6), (43, 10.6), (0, 10.6)], 'weiss', seiten=36, fase=0.3)
    drehteil([(48.6, 6.5), (48.6, 7.3), (46.4, 7.3), (46.4, 6.5), (48.6, 6.5)], 'licht', seiten=48, schicht='licht')
    for i in range(12):
        F = lage(dreh=i * 30)
        quader((82.0, 0, 2.75), (3.0, 34, 0.4), 'gelb+warn' if i % 2 else 'stahl', 0.1, wo=F, schicht='klein')
        leuchte((76.0, 0, 2.8), (0.9, 26, 0.3), wo=F)
        quader((56.0, 0, 6.6), (12, 20, 0.6), 'hell' if i % 2 else 'stahl+gitter', 0.15, wo=F, schicht='klein')
        F = lage(dreh=i * 30 + 15)
        teile.kiste(*(F @ Vector((79, 9, 0))).xy, 4.6, i * 30, 2.6) if i % 3 == 0 else None
        S.rohr([F @ Vector((63, 0, 6.4)), F @ Vector((63, 0, 15.0))], 0.9, 'graphit', 10)
        S.lampe(F @ hin(63, 0, 15.6), 1.6)
    # Reaktorsockel mit Kuehlrippen
    drehteil([(26, 10.6), (22, 14), (14, 20), (12.5, 25), (16, 29), (16, 31), (0, 31)], 'graphit', seiten=36, fase=0.2)
    drehteil([(13.4, 21.2), (13.0, 24.0)], 'licht', seiten=36, zu=False, schicht='licht')
    for i in range(18):
        quader((21.6, 0, 14.6), (9.0, 1.1, 7.6), 'stahl', 0.1, wo=lage(dreh=i * 20), schicht='klein')
    # Sechs Halteboegen: Beton, Panzerplatten, Spulen, oben die Klaue
    for i in range(6):
        F = lage(dreh=i * 60)
        prof = [(36, 10), (50, 10), (54, 26), (52, 48), (42, 66), (26, 76), (20, 72), (33, 61), (41, 46), (42, 28)]
        P = [(-x, z) for x, z in prof]
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) < 0:
            P = P[::-1]
        prisma(P, -3.4, 3.4, 'weiss' if i % 2 else 'hell', 0.5, wo=F @ RZ)
        for v in (1, -1):
            quader((49.0, v * 4.0, 20), (9, 1.4, 17), 'graphit', 0.3, wo=F)
            leuchte((48.0, v * 3.65, 40), (2.0, 0.4, 14.0), wo=F)
            S.reihe(F @ Vector((45.6, v * 4.75, 13.4)), F @ Vector((45.6, v * 4.75, 26.6)), 6, (F.to_3x3() @ Vector((0, v, 0))), 0.5)
        quader((54.8, 0, 32), (2.4, 5.0, 12), 'gelb+warn' if i % 2 else 'graphit', 0.3, wo=F)
        for z, x, w in ((44, 47, 12), (55, 44, 30)):
            M = F @ Matrix.Translation((x, 0, z)) @ Matrix.Rotation(math.radians(-w), 4, 'Y')
            quader((0, 0, 0), (14.0, 9.4, 3.0), 'graphit', 0.4, wo=M)
            leuchte((0, 0, 1.9), (10.0, 9.7, 0.7), wo=M)
        zug([((24, 0, 72.5), 3.0, 2.4), ((17, 0, 66), 1.8, 1.6), ((13.4, 0, 60), 0.6, 0.6)], 'stahl', seiten=8, eck=0.6, quer=(0, 1, 0), wo=F)
        schlauch([F @ Vector(p) for p in ((57, 5, 6), (56, 6, 12), (52, 6.5, 14), (48, 6, 10.6))], 1.3, 'kupfer', seiten=10, unterteilt=5, schicht='klein')
        schlauch([F @ Vector(p) for p in ((57, -5, 6), (56, -6, 14), (53, -6.5, 17), (48, -6, 10.6))], 1.0, 'schwarz', seiten=10, unterteilt=5, schicht='klein')
    # Energiekugel und drehende Ringe
    kugel(tuple(MITTE), 13.0, 'plasma', 40, 24, schicht='plasma')
    drehteil([(3.2, 30.8), (2.2, 35)], 'licht', seiten=16, zu=False, schicht='licht')
    for n, (r, kipp) in enumerate(((19.0, 24), (24.5, -32))):
        kn = f'RING{n + 1:02d}'
        knochen(kn, MITTE)
        W = Matrix.Translation(MITTE) @ Matrix.Rotation(math.radians(kipp), 4, 'X')
        drehteil([(r + 1.5, -1.3), (r + 1.5, 1.3), (r - 1.3, 1.3), (r - 1.3, -1.3), (r + 1.5, -1.3)], 'graphit' if n else 'weiss', wo=W, seiten=48, fase=0.15, knochen=kn)
        for i in range(8):
            Q = W @ lage(dreh=i * 45)
            quader((r, 0, 0), (4.4, 5.6, 4.2), 'stahl', 0.4, wo=Q, knochen=kn)
            leuchte((r + 2.3, 0, 0), (0.4, 3.8, 1.6), wo=Q, knochen=kn)
    # Vier Leitstaende und Tanks auf den Ecken
    for i in range(4):
        F = lage(dreh=45 + i * 90) @ lage((72, 0, 2.6))
        quader((0, 0, 5.4), (15, 19, 10.4), 'weiss' if i % 2 else 'hell', 0.6, wo=F)
        quader((0, 0, 11.2), (16.4, 20.4, 1.3), 'graphit', 0.3, wo=F)
        for v in (1, -1):
            S.geblaese(F @ hin(0, v * 5.0, 11.8), 3.6, 1.8, 9, 'hell')
        quader((7.6, 0, 7.0), (0.6, 13, 2.6), 'glas', 0.1, wo=F, schicht='klein')
        leuchte((7.7, 0, 9.4), (0.4, 14, 0.7), wo=F)
        S.antenne(F @ hin(-6.0, 8.0, 11.8), 16)
        for v in (1, -1):
            drehteil([(4.2, 0), (4.2, 11), (3.0, 13.4), (0, 14.2)], 'hell', wo=F @ lage((-2, v * 15.6, 0)), seiten=20, fase=0.2)
            drehteil([(4.3, 7.0), (4.3, 8.6)], 'gelb', wo=F @ lage((-2, v * 15.6, 0)), seiten=20, zu=False, schicht='klein')
    S.fertig()


def bewegung(bilder=241):
    def q(t, achse):
        return tuple(c * math.sin(t / 2) for c in achse) + (math.cos(t / 2),)
    K = []
    for n, (kipp, rund) in enumerate(((24, 1), (-32, -1))):
        w = math.radians(kipp)
        a = (0, -math.sin(w), math.cos(w))                     # um die eigene, gekippte Achse
        K.append((f'RING{n + 1:02d}', k.w.ANIM_CHANNEL_Q, [q(rund * math.tau * i / (bilder - 1), a) for i in range(bilder)]))
    return bilder, K


def gluehen(licht=None):
    """Heisst nicht HOUSEGLOW: Der Kern gehoert keinem Spieler, sein Licht bleibt blau. Das Plasmabild wird beim Packen grau, seine Farbe kommt auch von hier."""
    return k.w.vertex_material('licht', diffuse=(0, 0, 0), ambient=(0, 0, 0), emissive=licht or (90, 185, 255))


if __name__ == '__main__':
    k.gluehen = gluehen
    k.PLASMA = ((0.0, (0.85, 0.97, 1.0)), (0.035, (0.30, 0.80, 1.0)), (0.13, (0.03, 0.42, 1.0)), (0.28, (0.01, 0.13, 0.62)))
    k.haupt('JGXKRN', kern, bewegung, dict(abstand=300, winkel=40, neig=32, hoehe=28, licht=BLAU), licht=BLAU, mass=1.4)
