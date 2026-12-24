"""Schwebender Transporter von General Mercer: schwerer Frachtrumpf, an vier Auslegern je ein ummanteltes Schubgeblaese.

  blender -b --factory-startup -P transporter.py -- <Ordner> <Zustand 0|1|2> 0 [groesse] [proben] [schaubild.png]      JGMTPT, JGMTPTD, JGMTPTE

Knochen: PROPELLER01-04 Geblaeserotoren (drehen immer), ROPESTART/ROPEEND01-04 Abseilen, EXITSTART/EXITEND01-03 Aussteigen (Lage wie beim
originalen Chinook), WEAPONA01, SMOKE01-04, SCHUB01-04 Lichtschein unter den Geblaesen.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import fahrwerk as f  # noqa: E402
from baukasten import Matrix, Vector, drehteil, knochen  # noqa: E402
from detail import Satz, auf, hin  # noqa: E402
from feinheit import schrift  # noqa: E402
from hornisse import lage, loft, ring, versetze  # noqa: E402
from jets import Flaeche, einlauf, fluegel, haeuten, kanzel, viereck  # noqa: E402
from teile import an, leuchte  # noqa: E402

MASS = 0.25
BILDER = 45
BODEN = 6.0
RUMPF = [(92, [(3.6, 33.0), (7.0, 32.0), (9.4, 28.6), (7.6, 23.6), (4.0, 22.0)]),
         (76, [(8.0, 45.0), (14.0, 42.4), (18.4, 34.0), (15.0, 20.0), (8.0, 17.6)]),
         (52, [(10.0, 54.6), (18.0, 51.4), (23.0, 38.6), (20.0, 17.6), (10.0, 14.8)]),
         (0, [(10.4, 55.6), (18.6, 52.4), (24.0, 38.8), (20.6, 17.2), (10.4, 14.4)]),
         (-48, [(10.0, 54.8), (18.0, 51.6), (23.0, 38.8), (20.0, 17.8), (10.0, 15.2)]),
         (-76, [(8.4, 52.0), (15.4, 49.2), (19.4, 40.0), (16.6, 29.0), (8.4, 27.0)]),
         (-94, [(5.4, 48.6), (10.0, 46.8), (13.0, 41.6), (10.4, 36.0), (5.4, 35.0)])]
GEBLAESE = {1: (52, 47), 2: (52, -47), 3: (-54, 47), 4: (-54, -47)}
GR, GZ = 21.0, 44.0


def geblaese(S, nr, wrack):
    x, y = GEBLAESE[nr]
    v = 1 if y > 0 else -1
    C = hin(x, y, GZ)
    if wrack and nr == 2:                                      # abgerissen: Der Ausleger endet in Kabeln
        S.armglied(Vector((x * 0.92, v * 21, 44)), Vector((x, v * 30, 42)), 7.0, 5.0)
        for i in range(4):
            S.rohr([(x - 3 + i * 2, v * 29, 42), (x - 4 + i * 2.6, v * 34, 41 + i % 2 * 2), (x - 5 + i * 3.4, v * 38, 36 - i)], 0.4, 'kupfer' if i % 2 else 'gummi', 6, 5)
        knochen(f'PROPELLER{nr:02d}', (x, y, GZ))
        knochen(f'SCHUB{nr:02d}', (x, y, GZ - 8))
        return
    # Mantel: Lippe oben, Fuge, Leuchtring, Schubring unten
    S.dreh(C, [(GR + 0.3, -7.0), (GR + 2.4, -6.4), (GR + 3.2, -3.0), (GR + 3.4, 2.4), (GR + 2.8, 5.0), (GR + 1.2, 6.2), (GR - 0.2, 5.2), (GR - 0.6, 2.0), (GR - 0.6, -5.0), (GR + 0.3, -7.0)], 'graphit', 56, False)
    for i in range(12):
        if f.schaden() and (i + nr) % 7 == 1:
            continue
        a = i * 30
        W = C @ hin(dreh=a)
        art = 'team' if i in (2, 8) else 'weiss' if i % 2 else 'hell'
        S.panzerplatte(auf(W @ Vector((GR + 3.25, 0, 0)), W.to_3x3().col[0], (0, 0, 1)), [(-3.4, -5.7), (3.6, -5.7), (3.6, 5.7), (-3.4, 5.7)], 0.55, art, 2.4, r=0.16)
        S.kasten(W @ hin(GR + 1.3, 0, 5.9, kipp=8), (2.4, 9.6, 0.5), 'weiss' if art == 'hell' else art, 0.12)
        S.bolzen(C @ hin(dreh=a + 15) @ hin(GR + 1.2, 0, 6.2), 0.28)
    if an():
        drehteil([(GR - 0.55, 3.0), (GR - 0.95, 3.2), (GR - 0.95, 4.0), (GR - 0.45, 4.2)], 'licht', wo=C, seiten=48, zu=False, schicht='licht')
        drehteil([(GR + 0.2, -7.0), (GR - 1.6, -7.3), (GR - 1.6, -6.7), (GR - 0.4, -6.4)], 'licht', wo=C, seiten=48, zu=False, schicht='licht')
    # Nabe und Leitstreben unter dem Rotor
    S.dreh(C, [(0, -7.4), (2.6, -6.8), (4.4, -4.6), (4.8, -2.0), (4.8, -0.4)], 'graphit', 28)
    for i in range(7):
        S.kasten(C @ hin(dreh=i * 360 / 7 + 9) @ hin(12.4, 0, -4.2, roll=20), (17.0, 0.55, 3.2), 'hell', 0.1)
    for i in range(5):                                         # Steuerklappen im Strahl
        S.kasten(C @ hin((i - 2) * 7.0, 0, -8.0, kipp=8), (0.4, 2 * math.sqrt(max(4, (GR - 2) ** 2 - ((i - 2) * 7) ** 2)), 3.4), 'stahl', 0.06)
    # Rotor: neun Sichelblaetter
    n = f'PROPELLER{nr:02d}'
    knochen(n, C.translation, 'ROOTTRANSFORM')
    P = Satz(n)
    P.dreh(C, [(4.6, -0.2), (4.6, 1.8), (3.6, 3.4), (1.8, 4.6), (0, 5.0)], 'weiss', 28)
    P.dreh(C, [(4.7, 0.5), (5.0, 0.6), (5.0, 1.1), (4.7, 1.2)], 'stahl', 28, False)
    for i in range(9):
        W = C @ hin(dreh=i * 40)
        for a, (r, l, b, w, vor) in enumerate(((8.0, 7.4, 3.6, 34, 0.0), (14.4, 6.2, 4.6, 26, 1.0), (18.6, 3.6, 4.0, 20, 2.6))):
            P.kasten(W @ hin(r, vor * v, 1.0, roll=w * v), (l, b, 0.42), 'graphit' if a < 2 else 'gelb' if i % 3 == 0 else 'graphit', 0.1)
        P.bolzen(W @ hin(4.2, 0, 2.4), 0.3)
    P.fertig()
    knochen(f'SCHUB{nr:02d}', C @ Vector((0, 0, -9)))
    # Ausleger: zwei Holme, Verkleidung, Hydraulik, Leitungen
    i0, a0 = Vector((x * 0.94, v * 20.5, 45)), Vector((x, v * (abs(y) - GR - 2.6), GZ))
    S.armglied(i0, a0, 9.0, 6.0)
    for q in (-1, 1):
        S.rohr([i0 + Vector((q * 6.4, 0, 1.4)), a0 + Vector((q * 4.6, v * 1.4, 1.0))], 0.8, 'stahl', 10)
        S.rohr([i0 + Vector((q * 3.0, 0, -4.4)), a0 + Vector((q * 6.0, v * 1.6, -3.8))], 0.55, 'graphit', 8)
        S.leitung([tuple(i0 + Vector((q * 2.4, 0, 3.6))), tuple(a0 + Vector((q * 2.4, v * 1.0, 3.8)))], 0.3, 'kupfer', 2.0)
    S.gelenk(a0 + Vector((0, 0, 0)), 3.2, 7.0, (1, 0, 0))
    if an():
        leuchte((0, 0, 0.3), (1.6, 1.6, 0.6), wo=C @ hin(GR + 4.2, 0, 3.0))


def rumpf(S, wrack):
    loft([ring(x, h) for x, h in RUMPF], 'graphit', 0.5)
    schnitte = (90, 77, 62, 46, 28, 10, -10, -28, -46, -62, -76, -92)
    haeuten(S, RUMPF, schnitte, {
        0: (None, None, None, 'weiss', 'graphit', 'weiss', 'team', 'weiss', 'graphit', 'weiss', 'weiss'),
        1: ('weiss', None, None, 'team', 'weiss', 'weiss', 'graphit', 'weiss', 'weiss', 'team', 'weiss'),
        2: ('weiss', 'weiss', 'team', 'weiss', None, 'weiss', 'weiss', 'graphit', 'weiss', 'weiss', 'graphit'),
        3: ('graphit', 'weiss', 'graphit', 'graphit', 'weiss', 'graphit', 'graphit', 'weiss', 'graphit', 'weiss', 'graphit')}, h=0.55)
    kanzel(S, [(91, [(3.0, 34.4), (6.4, 33.6), (9.0, 30.4)]), (82, [(5.4, 43.4), (10.4, 41.0), (14.8, 34.4)]), (72, [(7.4, 50.2), (13.6, 47.2), (18.2, 38.4)]), (58, [(9.0, 55.4), (16.4, 52.4), (22.0, 43.0)])], (0, 1, 2, 3))
    # Nase: Suchscheinwerfer, Fuehler, Greifhaken
    S.kasten(hin(93, 0, 26), (3.0, 11, 5.0), 'graphit', 0.5)
    for y in (-3.4, 0, 3.4):
        S.lampe(auf((94.5, y, 26.4), (1, 0, -0.1)), 1.4, korb=False)
    S.rohr([(90, 6, 23), (100, 6.4, 22.4), (106, 6.4, 22.4)], 0.3, 'stahl', 7)
    # Ruecken: zwei Turbinen, Kuehler, Luke, Antennen
    for v in (1, -1):
        einlauf(S, [(30, [(4.6, 63.0), (14.4, 60.0), (15.6, 51.6), (4.0, 54.0)]), (14, [(4.4, 64.0), (15.0, 61.0), (16.4, 51.6), (3.6, 54.0)]), (-22, [(4.8, 61.6), (13.6, 59.0), (15.0, 51.4), (4.0, 54.0)])], v, 5)
        viereck(S, [Vector((12, v * 5.6, 64.1)), Vector((12, v * 14.0, 61.5)), Vector((-3, v * 13.8, 60.9)), Vector((-3, v * 5.6, 63.4))], Vector((0, 0, 1)), 'team', 0.45)
        S.gitter(auf((-12, v * 9.6, 61.4), (-0.05, v * 0.30, 1)), 13, 7.0, 11, 'graphit')
        A = auf((-22.4, v * 9.2, 56.6), (-1, v * 0.12, 0.12))
        S.duese(A, 3.8, 7)
        S.dreh(A @ hin(z=0.4), [(3.2, 0), (0, 0.01)], 'schwarz', 22, False)
        if an():
            drehteil([(3.0, 0.7), (1.8, 0.9), (1.8, 1.2), (3.0, 1.0)], 'licht', wo=A, seiten=22, zu=False, schicht='licht')
        S.leitung([(40, v * 12, 54.8), (10, v * 16.8, 53.6), (-30, v * 16.6, 53.4), (-60, v * 14.6, 52.0)], 0.45, 'kupfer', 5.0)
        # Seitentuer mit Fenster, Tritt, Leuchtstreifen, Tauschkoerper, Tank
        M = lage(RUMPF, 2, 19, 0.46, v)
        S.tuer(M @ hin(z=0.4), 15, 17, 'weiss')
        for x in (36, 54):
            Q = lage(RUMPF, 2, x, 0.26, v)
            S.dreh(Q @ hin(z=0.4), [(2.7, 0), (2.7, 0.7), (2.1, 0.9), (2.0, 0.3)], 'stahl', 24, False)
            S.dreh(Q @ hin(z=0.5), [(2.0, 0), (0, 0.15)], 'glas', 22)
        for x in (-20, -38):
            Q = lage(RUMPF, 2, x, 0.26, v)
            S.dreh(Q @ hin(z=0.4), [(2.7, 0), (2.7, 0.7), (2.1, 0.9), (2.0, 0.3)], 'stahl', 24, False)
            S.dreh(Q @ hin(z=0.5), [(2.0, 0), (0, 0.15)], 'glas', 22)
        for x in (66, 0, -58):
            Q = lage(RUMPF, 2, x, 0.80, v)
            S.kasten(Q @ hin(z=0.7), (11, 2.6, 0.8), 'graphit', 0.2)
            leuchte((0, 0, 1.2), (9.6, 1.2, 0.35), wo=Q)
        S.stange(lage(RUMPF, 3, 24, 0.2, v) @ hin(z=0.8), 16)
        for x in (-30, -24, -18):
            S.kanister(lage(RUMPF, 2, x, 0.62, v) @ hin(z=1.4), 'graphit')
        # Kufen mit Federbeinen
        for x in (40, -34):
            S.feder((x, v * 16, 17), (x - 1, v * 22, BODEN + 2.4), 1.4, 'stahl', 5)
            S.rohr([(x + 5, v * 17, 18), (x - 1, v * 22, BODEN + 2.0)], 1.0, 'graphit', 10)
        S.rohr([(62, v * 22, BODEN + 6), (54, v * 22, BODEN + 1.6), (48, v * 22, BODEN + 1.2), (-44, v * 22, BODEN + 1.2), (-52, v * 22, BODEN + 2.6)], 1.3, 'graphit', 12, 6)
        for x in (-20, 6, 32):
            S.kasten(hin(x, v * 22, BODEN + 0.7), (12, 3.6, 1.2), 'stahl', 0.25)
        # Leitwerk
        T = Flaeche([(0, -58, -92, 3.2, 0), (24, -82, -102, 1.4, 0)], v, Matrix.Translation((0, 11, 48)) @ Matrix.Rotation(math.radians(68), 4, 'X'))
        if not (wrack and v > 0):
            fluegel(S, T, [(0.08, 0.50, 0.10, 0.75, 'weiss'), (0.54, 0.92, 0.12, 0.75, 'team')], ((0.1, 0.9, 'graphit'),), licht=False)
        if not wrack:
            schrift('T-15', lage(RUMPF, 2, -5, 0.30, v) @ hin(z=0.7, dreh=0 if v < 0 else 180), 5.0)
    S.luke(hin(44, 0, 55.6), 4.6)
    S.kasten(hin(-40, 0, 55.8), (14, 13, 2.4), 'graphit', 0.5, (0.9, 0.9))
    S.geblaese(hin(-40, 0, 57.0), 5.0, 1.8, 11, 'graphit')
    S.antenne(hin(-54, 5, 54.6), 15, 0.08)
    S.antenne(hin(-54, -5, 54.6), 11, 0.08)
    S.dreh(hin(-62, 0, 52.4), [(3.4, 0), (3.4, 1.2), (2.6, 3.0), (1.2, 3.9), (0, 4.1)], 'weiss', 24)
    # Laderampe hinten, Lasthaken mit Magnetplatten unten
    S.panzerplatte(auf((-85, 0, 30.8), (-0.48, 0, -0.87), (-0.87, 0, 0.48)), [(-13, -9), (13, -7), (13, 7), (-13, 9)], 0.8, 'weiss', 3.0)
    for i in range(6):
        S.kasten(auf((-85.4, -6.5 + i * 2.6, 30.0), (-0.48, 0, -0.87), (-0.87, 0, 0.48)) @ hin(z=0.4, dreh=32), (5.0, 0.9, 0.3), 'gelb', 0.05)
    S.kasten(hin(0, 0, 13.6), (62, 15, 2.2), 'graphit', 0.4)
    for x in (-22, 0, 22):
        S.dreh(hin(x, 0, 12.4, kipp=180), [(5.6, 0), (5.6, 1.4), (4.8, 1.8), (4.4, 1.0)], 'stahl', 28, False)
        if an():
            drehteil([(4.4, 0.9), (2.0, 1.4), (0, 1.5)], 'licht', wo=hin(x, 0, 12.4, kipp=180), seiten=26, schicht='licht')


def baue(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden)
    wrack = schaden == 2
    S = Satz()
    rumpf(S, wrack)
    for nr in GEBLAESE:
        geblaese(S, nr, wrack)
    S.fertig()
    f.rauch((-20, 8, 58), (-54, 30, 48), (52, -30, 48), (20, -6, 56))
    b = BODEN
    for nr, (x, y) in enumerate(((11, 17), (-44, 17), (13, -20), (-43, -20)), 1):   # Seile neben dem Rumpf
        knochen(f'ROPESTART{nr:02d}', (x, y, 9 + b))
        knochen(f'ROPEEND{nr:02d}', (x, y, b - 42))
    for nr, a, e in ((1, (-70, 0, 13), (-112, 0, 0)), (2, (10, 14, 13), (10, 56, 0)), (3, (10, -14, 13), (10, -56, 0))):
        knochen(f'EXITSTART{nr:02d}', Vector(a) + Vector((0, 0, b)))
        knochen(f'EXITEND{nr:02d}', Vector(e) + Vector((0, 0, b)))
    knochen('WEAPONA01', (-12, 0, 6 + b))
    if wrack:
        versetze(Matrix.Translation((0, 0, -13.5)) @ Matrix.Rotation(-0.13, 4, 'X') @ Matrix.Rotation(0.05, 4, 'Y'))
    else:
        versetze(Matrix.Translation((0, 0, -b)))


def bewegung():
    kan = []
    for nr in GEBLAESE:
        w = [math.pi * 5 * b / BILDER * (1 if nr in (1, 4) else -1) for b in range(BILDER)]
        kan.append((f'PROPELLER{nr:02d}', k.w.ANIM_CHANNEL_Q, [(0, 0, math.sin(a), math.cos(a)) for a in w]))
    return BILDER, kan


if __name__ == '__main__':
    f.haupt('JGMTPT', baue, bewegung, dict(abstand=350, hoehe=22, winkel=40, neig=34), mass=MASS)
