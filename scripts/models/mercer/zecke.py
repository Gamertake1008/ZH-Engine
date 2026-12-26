"""EMP-Zecke von General Mercer: achtbeinige Klammerdrohne, auf dem Ruecken eine EMP-Spule mit offenem Kern.

  blender -b --factory-startup -P zecke.py -- <Ordner> <Zustand 0|1> 0 [groesse] [proben] [schaubild.png]     JGMZEC, JGMZECD

Bewegungen: ohne Endung Laufen (WEG Einheiten je Zyklus), _H Stehen, _K Festkrallen auf einem Fahrzeug (Objekt ZeckeHaftet).
Beine und Gelenke kommen von der Fressdrohne, nur kuerzer und enger gestellt.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import fahrwerk as f  # noqa: E402
import importlib.util  # noqa: E402
from baukasten import Matrix, Vector, drehteil, knochen, kugel, reifen  # noqa: E402
from detail import Satz, auf, hin  # noqa: E402
from feinheit import schrift  # noqa: E402
from teile import an  # noqa: E402

MASS = 0.25
HOCH = 13.0
# Eigene Kopie der Bewegungslehre: Beine und Masse der Zecke duerfen die Fressdrohne nicht aendern (knopfbilder.py braucht beide).
_plan = importlib.util.spec_from_file_location('zeckenlaeufer', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fressdrohne.py'))
d = importlib.util.module_from_spec(_plan)
_plan.loader.exec_module(d)
d.L1, d.L2, d.WEITE = 12.5, 21.0, 7.5
d.MITTE = Vector((0, 0, HOCH))
d.ZANGE, d.SAEGE = {}, {}
d.BEINE = {i * 2 + (1 if v > 0 else 2): ((x, v * y, HOCH), v * w, ((i + (v < 0)) % 2) * 0.5)
           for i, (x, y, w) in enumerate(((11.5, 7.5, 32), (4.5, 10.5, 72), (-4.5, 10.5, 108), (-11.5, 7.5, 148))) for v in (1, -1)}
d.ruhefuss.__defaults__ = (17.0,)
d.gelenke.__defaults__ = (0.0, 17.0)
WEG = 2 * d.WEITE / d.STAND * MASS       # 7,5 Spieleinheiten je Laufzyklus
LAUF, RUHE, KRALLE = 17, 91, 31
KERN = Vector((-1.0, 0, HOCH + 11.5))


def koerper():
    H = Matrix.Translation((0, 0, HOCH))
    knochen('KOERPER', d.MITTE)
    q = dict(knochen='KOERPER')
    S = Satz('KOERPER')
    # Flacher Panzer: Unterschale, Fuge mit Kabelring, Oberschale in Sektoren
    plan = [(15.5, 3.2), (12.4, 7.6), (5.5, 10.8), (-5.5, 10.8), (-13.0, 7.8), (-16.5, 3.4)]
    f.koerper(plan, [(HOCH - 4.6, 5.0, 0), (HOCH - 3.6, 2.6, 0), (HOCH - 1.2, 0.4, 0), (HOCH + 0.4, 0.2, 0)], 'graphit', 0.3, **q)
    f.koerper(plan, [(HOCH + 0.9, 0.3, 0), (HOCH + 1.9, 0.0, 0), (HOCH + 4.6, 3.0, -0.3), (HOCH + 5.6, 5.4, -0.6)], 'weiss', 0.3, **q)
    for i in range(26):                                        # Stecker in der Fuge
        w = math.tau * i / 26
        S.kasten(H @ hin(math.cos(w) * 14.2, math.sin(w) * 9.6, 0.65, dreh=math.degrees(w)), (1.2, 0.9, 0.9), 'kupfer' if i % 3 else 'gelb', 0.1)
    for v in (1, -1):
        for i, (x, y, w, b, art) in enumerate(((8.6, 7.6, 50, 5.6, 'team'), (0.0, 9.4, 90, 7.4, 'weiss'), (-8.8, 7.9, 130, 5.6, 'team'))):
            if f.schaden() and (i, v) in ((0, -1), (2, 1)):     # abgesprengt: Spanten und Kabel liegen frei
                for u in (-1.6, 0, 1.6):
                    S.kasten(H @ hin(x + u, v * y, 3.0), (0.4, 2.2, 1.8), 'graphit')
                S.rohr([H @ Vector(p) for p in ((x - 2, v * y, 3.0), (x, v * (y + 1.4), 4.0), (x + 2.2, v * (y + 0.6), 2.6))], 0.32, 'kupfer', 6, 5)
                continue
            n = Vector((math.cos(math.radians(w)), v * math.sin(math.radians(w)), 1.05)).normalized()
            t = Vector((-n.y, n.x, 0)).normalized()
            M = auf(tuple(H @ Vector((x, v * y, 3.4))), tuple(n), tuple(t))
            S.panzerplatte(M, [(-b / 2, -1.9), (b / 2, -1.9), (b * 0.38, 1.7), (-b * 0.38, 1.7)], 0.6, art, 1.5, r=0.15)
        S.rohr([H @ Vector(p) for p in ((-15.0, v * 2.6, 2.4), (-13.0, v * 4.4, 5.6), (-7.6, v * 4.6, 6.4))], 0.55, 'gummi', 8, 6)
        S.kasten(H @ hin(15.4, v * 3.4, -1.0), (2.6, 1.3, 2.2), 'graphit', 0.25)
        # Greifer am Kopf: zwei Glieder mit Klaue
        S.armglied(H @ Vector((16.0, v * 3.4, -0.8)), H @ Vector((20.4, v * 5.6, -2.0)), 1.2, 1.2)
        S.gelenk(H @ Vector((20.4, v * 5.6, -2.0)), 0.95, 1.1, (0, 0, 1))
        S.rohr([H @ Vector(p) for p in ((20.4, v * 5.6, -2.0), (23.4, v * 4.4, -3.4), (24.6, v * 2.0, -5.4))], 0.62, 'stahl', 9, 5)
        S.dreh(auf(tuple(H @ Vector((24.5, v * 2.2, -5.2))), (0.35, -v * 0.6, -0.7)), [(0.62, 0), (0.4, 0.9), (0, 2.2)], 'stahl', 9)
    # Kopf: Sensorblock mit drei Augen
    S.kasten(H @ hin(15.6, 0, 1.6, kipp=10), (4.4, 6.4, 4.4), 'weiss', 0.7)
    S.kasten(H @ hin(17.8, 0, 1.4, kipp=10), (0.6, 5.2, 3.0), 'schwarz', 0.25)
    for y, z, r in ((0, 1.7, 1.15), (1.85, 1.2, 0.62), (-1.85, 1.2, 0.62)):
        M = auf(tuple(H @ Vector((18.1, y, z))), (1, 0, 0.17))
        S.dreh(M, [(r, 0), (r, 0.5), (r * 0.78, 0.6), (r * 0.72, 0.3)], 'graphit', 18, False)
        if an():
            drehteil([(r * 0.72, 0.28), (r * 0.4, 0.46), (0, 0.52)], 'licht', wo=M, seiten=16, schicht='licht', **q)
    S.gitter(auf(tuple(H @ Vector((-16.0, 0, 2.6))), (-0.8, 0, 0.6), (0, 1, 0)), 4.6, 3.0, 6, 'graphit', tief=0.4)
    # Bauch: Haftmagnet
    M = H @ hin(0, 0, -4.4, kipp=180)
    S.dreh(M, [(0, 0), (7.2, 0), (7.2, 1.2), (6.2, 1.6), (6.0, 0.9), (2.4, 0.9), (2.2, 1.7), (0, 1.7)], 'graphit', 30)
    for i in range(10):
        S.kasten(M @ hin(dreh=i * 36) @ hin(4.2, 0, 1.0), (2.6, 1.1, 0.8), 'kupfer', 0.15)
    # Sockel der Spule
    S.dreh(H @ hin(KERN.x, 0, 5.0), [(7.0, 0), (7.0, 0.9), (6.2, 1.5), (4.6, 1.8), (4.2, 3.0), (0, 3.0)], 'graphit', 32)
    for i in range(12):
        S.bolzen(H @ hin(KERN.x, 0, 6.3, dreh=i * 30) @ hin(5.6, 0, 0), 0.2)
    for i in range(3):                                         # Haltebuegel um den Kern
        B = Matrix.Translation(KERN) @ hin(dreh=i * 120 + 60)
        S.rohr([B @ Vector(p) for p in ((5.6, 0, -4.6), (7.0, 0, -1.4), (6.6, 0, 2.2), (4.2, 0, 5.2), (2.2, 0, 6.0))], 0.62, 'hell', 9, 6)
        S.kasten(B @ hin(6.9, 0, -0.4), (1.2, 1.5, 2.6), 'team' if i == 0 else 'weiss', 0.25)
    S.dreh(Matrix.Translation(KERN + Vector((0, 0, 5.6))), [(2.6, 0), (2.6, 0.7), (1.8, 1.2), (1.0, 1.4), (0.8, 2.6), (0.35, 3.4), (0, 3.5)], 'graphit', 22)
    S.fertig()
    # Kern und Spule: drei Wicklungen, die sich drehen
    knochen('SPULE', KERN, 'KOERPER')
    if an():
        kugel(tuple(KERN), 2.9, 'licht', 26, 16, schicht='licht', knochen='SPULE')
    P = Satz('SPULE')
    for z, r in ((-2.5, 4.3), (0.0, 5.0), (2.5, 4.3)):
        for a in range(5):
            reifen(r, 0.34, 'kupfer', wo=Matrix.Translation(KERN + Vector((0, 0, z + (a - 2) * 0.36))), seiten=30, rund=7, knochen='SPULE')
        for i in range(6):
            P.kasten(Matrix.Translation(KERN) @ hin(dreh=i * 60) @ hin(r, 0, z), (1.3, 0.7, 2.1), 'graphit', 0.12)
    P.fertig()


def baue(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden)
    koerper()
    for nr in d.BEINE:
        d.bein(nr, 0.0, 17.0)
    if schaden < 2:
        schrift('Z-3', auf((-13.4, 4.6, HOCH + 4.6), (-0.4, 0.5, 0.8), (-0.8, -0.6, 0)), 1.7, knochen='KOERPER')
    f.rauch((-12, 2, HOCH + 5), (8, -3, HOCH + 5), (0, 5, HOCH + 4), (12, 0, HOCH + 4))
    knochen('REAKTOR', KERN, 'KOERPER')


def krallen(b):
    """Festgesaugt: Beine eng und tief um die Panzerung, der Koerper zittert, die Spule rast."""
    t = b / (KRALLE - 1)
    F = {nr: d.ruhefuss(nr, 13.0) + Vector((0, 0, 1.0)) for nr in d.BEINE}
    return d.stellung((0.25 * math.sin(math.tau * 7 * t), 0.25 * math.cos(math.tau * 5 * t), -5.2 + 0.25 * math.sin(math.tau * 6 * t)), 1.2 * math.sin(math.tau * 5 * t), 1.2 * math.sin(math.tau * 4 * t), F, 0, 0, 0)


def bewegung():
    d.LAUF, d.RUHE = LAUF, RUHE

    def kanaele(fn, zahl, runden):
        B = [fn(b) for b in range(zahl)]
        for b, x in enumerate(B):
            x.pop(('BOHRER', k.w.ANIM_CHANNEL_Q))
            x['SPULE', k.w.ANIM_CHANNEL_Q] = d.dreh((0, 0, 1), math.tau * runden * b / (zahl - 1))
        for x, y in zip(B, B[1:]):
            for s, w in y.items():
                if s[1] == k.w.ANIM_CHANNEL_Q and sum(p * q for p, q in zip(w, x[s])) < 0:
                    y[s] = tuple(-p for p in w)
        return [(n, art, [x[n, art] for x in B]) for n, art in B[0]]
    return LAUF, kanaele(d.laufen, LAUF, 1), ('_H', RUHE, kanaele(d.ruhen, RUHE, 2)), ('_K', KRALLE, kanaele(krallen, KRALLE, 5))


if __name__ == '__main__':
    f.haupt('JGMZEC', baue, bewegung, dict(abstand=125, hoehe=12), mass=MASS)
