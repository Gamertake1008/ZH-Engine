"""Ghost, der Held von General Mercer: schlanker Tarnanzug mit Kapuze, Einauge-Optik, Hologramm-Umhang und langem lautlosen Gewehr.

  blender -b --factory-startup -P ghost.py -- <Ordner> [groesse] [proben] [schaubild.png]      Modell JGMGHO auf dem Skelett des Pathfinders (AIPFDR_SKL)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import soldat as s  # noqa: E402
from baukasten import Matrix, Vector, drehteil, quader, zug  # noqa: E402
from detail import auf, hin  # noqa: E402
from feinheit import schrift  # noqa: E402
from soldat import huelle, kugelgelenk, linie, mal, rippen, schale, ueber  # noqa: E402

STOFF = 'plane'                                 # Tuch von Kapuze, Umhang und Taschen


def bein(F, v):
    n = 'L' if v > 0 else 'R'
    O, U, B = 'OBEIN_' + n, 'UBEIN_' + n, 'FUSS_' + n
    M, l = F.bein(O, U)
    kugelgelenk(F.H[O], 1.32, O, art='gummi')
    # Kunstmuskeln: Kern mit laengs laufenden Straengen, darauf schmale Platten
    huelle(M, [(0.2, 1.26, 1.34), (2.2, 1.34, 1.46), (4.6, 1.10, 1.18), (l - 0.2, 0.86, 0.92)], 'gummi', O, 14, 1.0)
    for q in (-150, -112, 112, 150):
        P = [(0.8, 1.26, 1.34), (2.2, 1.34, 1.46), (4.6, 1.10, 1.18), (l - 0.6, 0.90, 0.96)]
        zug([(ueber(Matrix(), P, t, q).translation, r, r) for t, r in ((1.0, 0.16), (2.4, 0.30), (4.4, 0.24), (l - 0.8, 0.13))], 'graphit', seiten=6, eck=1.0, quer=(0, 1, 0), wo=M, knochen=O)
    T = [(1.0, 0.95, 1.62, 0.02), (1.7, 1.28, 1.76, 0.02), (3.6, 1.20, 1.66, 0.02), (5.3, 0.86, 1.36, 0.02)]
    schale(M, T, -64, 64, 'graphit', O, 0.24, 8, 0.8)
    schale(M, [(1.9, 0.62, 1.86, 0.02), (2.3, 0.72, 1.92, 0.02), (3.7, 0.60, 1.80, 0.02), (4.3, 0.44, 1.70, 0.02)], -60, 60, 'weiss', O, 0.24, 4, 0.75)
    schale(M, [(0.2, 1.62, 1.1), (0.8, 1.80, 1.3), (2.6, 1.68, 1.2), (3.6, 1.44, 1.0)], v * 60, v * 122, 'team', O, 0.24, 5, 0.85)
    if v < 0:                                                      # Pistole am rechten Oberschenkel
        quader((2.9, -1.72, 0.1), (2.7, 0.55, 1.15), 'graphit', 0.14, wo=M, knochen=O)
        zug([((1.5, -1.82, 0.0), 0.24, 0.34), ((1.0, -1.86, -0.15), 0.24, 0.40), ((0.4, -1.9, -0.55), 0.22, 0.36)], 'gummi', seiten=8, eck=0.6, quer=(0, 1, 0), wo=M, knochen=O)
        for t in (2.0, 3.7):
            schale(M, [(t, 1.46, 1.56), (t + 0.32, 1.46, 1.54)], -180, 180, STOFF, O, 0.12, 16, 1.0)
    else:                                                          # Messer und Tasche links
        quader((3.0, 1.70, 0.35), (2.3, 0.38, 0.62), 'gummi', 0.1, wo=M, knochen=O)
        zug([((1.85, 1.72, 0.35), 0.15, 0.2), ((0.9, 1.74, 0.35), 0.17, 0.22), ((0.75, 1.74, 0.35), 0.2, 0.28)], 'graphit', seiten=6, eck=0.7, quer=(0, 1, 0), wo=M, knochen=O)
        quader((3.1, 1.45, -0.85), (1.7, 0.7, 0.95), STOFF, 0.14, wo=M, knochen=O)
    S = mal(O)
    for q in (-44, 44):
        for t in (1.7, 4.6):
            S.bolzen(ueber(M, T, t, q, eck=0.8), 0.10)
    linie(S, M, [ueber(Matrix(), T, 4.5, q, eck=0.8).translation for q in range(-60, 61, 20)], 0.04)
    S.fertig()
    K, m = F.bein(U, B)
    kugelgelenk(F.H[U], 0.98, U)
    schale(K, [(-1.15, 0.5, 1.14), (-0.7, 0.90, 1.42), (0.3, 0.96, 1.46), (1.1, 0.55, 1.20)], -70, 70, 'weiss', U, 0.22, 6, 0.8)
    huelle(K, [(0.4, 0.80, 0.86), (1.8, 0.98, 1.12, -0.12), (3.4, 0.84, 0.94, -0.08), (m - 0.2, 0.56, 0.60)], 'gummi', U, 12, 1.0)
    G = [(0.95, 0.78, 1.16), (1.5, 1.04, 1.36), (3.2, 0.98, 1.24), (4.8, 0.78, 0.98), (5.6, 0.82, 1.06)]
    schale(K, G, -86, 86, 'graphit', U, 0.22, 10, 0.8)
    schale(K, [(1.3, 0.44, 1.50), (1.7, 0.52, 1.58), (4.0, 0.36, 1.30), (5.2, 0.26, 1.14)], -60, 60, 'weiss', U, 0.24, 4, 0.75)
    for q in (0.36, -0.36):
        zug([((1.0, q, -1.10), 0.17, 0.17), ((2.8, q, -1.22), 0.20, 0.20), ((m - 0.6, q * 0.7, -0.72), 0.09, 0.09)], 'stahl', seiten=6, quer=(0, 1, 0), wo=K, knochen=U)
    quader((2.6, v * 1.04, 0.0), (1.3, 0.09, 0.16), 'licht', 0, wo=K, schicht='licht', knochen=U)
    S = mal(U)
    for q in (-70, 70):
        for t in (1.6, 3.4, 5.1):
            S.bolzen(ueber(K, G, t, q, eck=0.8), 0.09)
    S.fertig()
    # Leiser Stiefel: weiche dicke Sohle, geteilte Spitze
    kugelgelenk(F.H[B], 0.62, B)
    x, y, _ = F.H[B]
    W = Matrix.Translation((x, y, -0.12))
    zug([((-1.3, 0, 0.62), 0.60, 0.50), ((-0.95, 0, 0.78), 0.74, 0.70), ((0.6, 0, 0.78), 0.80, 0.68), ((1.7, 0, 0.58), 0.84, 0.50)], 'graphit', seiten=12, eck=0.62, quer=(0, 1, 0), wo=W, knochen=B)
    for q, b in ((v * -0.36, 0.42), (v * 0.44, 0.34)):
        zug([((1.5, q, 0.56), b + 0.05, 0.46), ((2.5, q, 0.44), b, 0.34), ((3.1, q, 0.32), b * 0.7, 0.20)], 'graphit', seiten=8, eck=0.65, quer=(0, 1, 0), wo=W, knochen=B)
    zug([((-1.0, 0, 1.45), 0.58, 0.45), ((-0.1, 0, 1.58), 0.70, 0.60), ((0.8, 0, 1.30), 0.70, 0.40), ((1.8, 0, 0.90), 0.62, 0.24)], 'weiss', seiten=10, eck=0.65, quer=(0, 1, 0), wo=W, knochen=B)
    quader((0.8, 0, 0.12), (4.2, 1.6, 0.24), 'gummi', 0.07, wo=W, knochen=B)
    S = mal(B)
    for q in (0.7, 1.2):
        S.kasten(W @ hin(q, 0, 1.72 - (q - 0.7) * 0.6, kipp=30), (0.14, 1.4, 0.12), 'schwarz')
    for q in (1, -1):
        for u in range(8):
            S.kasten(W @ hin(-1.1 + u * 0.5, q * 0.79, 0.30), (0.14, 0.4, 0.26), 'schwarz')
    S.fertig()


def arm(F, v):
    n = 'L' if v > 0 else 'R'
    O, U, B = 'OARM_' + n, 'UARM_' + n, 'HAND_' + n
    M, l = F.arm(O, U)
    kugelgelenk(F.H[O], 1.08, O, quer=(1, 0, 0), art='gummi')
    huelle(M, [(0.2, 0.88, 0.88), (2.0, 0.92, 0.95), (l - 0.2, 0.68, 0.70)], 'gummi', O, 12, 1.0)
    for q in (-140, 140):
        zug([(ueber(Matrix(), [(0.4, 0.88, 0.88), (l, 0.7, 0.7)], t, q).translation, r, r) for t, r in ((0.6, 0.12), (2.0, 0.24), (l - 0.5, 0.11))], 'graphit', seiten=6, eck=1.0, quer=(0, 1, 0), wo=M, knochen=O)
    if v > 0:
        P = [(-1.0, 1.05, 0.80, 0.45), (-0.6, 1.55, 1.32, 0.36), (0.6, 1.72, 1.52, 0.22), (1.8, 1.56, 1.38, 0.1), (2.3, 1.36, 1.2, 0.05)]
        schale(M, P, -92, 92, 'graphit', O, 0.26, 10, 0.8)
        schale(M, [(-0.3, 1.30, 1.64, 0.34), (0.0, 1.48, 1.78, 0.30), (1.2, 1.50, 1.76, 0.18), (1.5, 1.36, 1.62, 0.14)], -48, 48, 'team', O, 0.26, 6, 0.8)
        schale(M, [(2.0, 1.22, 1.10), (2.5, 1.28, 1.16), (3.5, 1.05, 0.98)], -84, 84, 'weiss', O, 0.2, 8, 0.85)
        S = mal(O)
        for q in (-70, 70):
            for t in (-0.3, 1.5):
                S.bolzen(ueber(M, P, t, q, eck=0.8), 0.11)
        S.fertig()
        schrift('G-1', ueber(M, P, 0.62, 0, -0.10, 0.8) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), 0.85, 'weiss', O, team=True)
    else:                                                          # rechts schmal: dort liegt der Schaft an
        schale(M, [(-0.7, 1.15, 0.95, 0.3), (-0.3, 1.42, 1.22, 0.24), (1.6, 1.42, 1.24, 0.1), (2.4, 1.18, 1.06, 0.05)], -92, 92, 'graphit', O, 0.22, 10, 0.85)
        schale(M, [(2.2, 1.18, 1.08), (2.6, 1.24, 1.14), (3.6, 1.02, 0.95)], -84, 84, 'team', O, 0.2, 8, 0.85)
    K, m = F.arm(U, B)
    kugelgelenk(F.H[U], 0.78, U, quer=(0, 0, 1))
    schale(K, [(-0.7, 0.45, 0.80), (-0.35, 0.72, 1.02), (0.4, 0.74, 1.04), (0.8, 0.5, 0.9)], 118, 242, 'weiss', U, 0.2, 6, 0.85)
    huelle(K, [(0.2, 0.72, 0.74), (1.3, 0.82, 0.86), (m - 0.1, 0.52, 0.54)], 'gummi', U, 12, 1.0)
    E = [(0.55, 0.92, 0.96), (1.0, 1.06, 1.12), (2.4, 0.96, 1.02), (m - 0.3, 0.72, 0.76)]
    schale(K, E, -118, 118, 'graphit', U, 0.2, 10, 0.8)
    if v > 0:                                                      # Rechner am linken Unterarm: damit uebernimmt er Tuerme
        quader((1.75, 0, 1.15), (2.1, 1.25, 0.34), 'graphit', 0.1, wo=K, knochen=U)
        quader((1.95, 0, 1.36), (1.35, 0.92, 0.07), 'licht', 0, wo=K, schicht='licht', knochen=U)
        zug([((0.8, 0.35, 1.25), 0.05, 0.05), ((0.4, 0.4, 1.8), 0.04, 0.04), ((-0.4, 0.45, 2.5), 0.03, 0.03)], 'graphit', seiten=5, wo=K, knochen=U)
    else:
        schale(K, [(0.9, 0.55, 1.24), (1.3, 0.62, 1.32), (2.8, 0.46, 1.12)], -60, 60, 'weiss', U, 0.22, 4, 0.75)
    S = mal(U)
    for q in (-96, 96):
        for t in (0.9, 2.8):
            S.bolzen(ueber(K, E, t, q, eck=0.8), 0.09)
    if v > 0:
        for u in range(3):
            S.kasten(K @ hin(0.98, (u - 1) * 0.36, 1.35), (0.18, 0.22, 0.1), 'stahl')
    S.fertig()
    H = K.copy()
    H.translation = F.H[B]
    s.faust(F, n, B, H @ hin(0.05), 'gummi', 0.88)


def rumpf(F):
    b, r = F.H['BECKEN'], F.H['BRUST']
    HO = Matrix(((0, 0, 1, b.x), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))
    P = dict(knochen='BECKEN')
    huelle(HO, [(13.0, 0.95, 0.95, 0.1), (13.8, 1.95, 1.42, 0.05), (15.0, 2.12, 1.48), (16.0, 1.78, 1.28)], 'gummi', 'BECKEN', 14, 0.9)
    schale(HO, [(15.1, 2.18, 1.58), (15.3, 2.28, 1.68), (15.95, 2.22, 1.62), (16.1, 2.08, 1.5)], -180, 180, STOFF, 'BECKEN', 0.2, 18, 0.85)
    schale(HO, [(12.6, 0.4, 1.18, 0.25), (13.1, 0.75, 1.42, 0.2), (14.7, 1.15, 1.66, 0.1), (15.1, 1.15, 1.68, 0.1)], -58, 58, 'graphit', 'BECKEN', 0.22, 6, 0.8)
    quader((b.x + 1.78, 0, 15.55), (0.25, 0.9, 0.62), 'stahl', 0.08, **P)
    quader((b.x + 1.92, 0, 15.55), (0.08, 0.42, 0.26), 'licht', 0, schicht='licht', **P)
    for v in (1, -1):
        quader((b.x + 1.45, v * 1.15, 15.45), (0.6, 0.75, 0.95), STOFF, 0.12, **P)
        quader((b.x + 0.6, v * 2.12, 15.4), (1.0, 0.5, 1.05), STOFF, 0.12, **P)
        quader((b.x - 0.8, v * 2.0, 15.4), (1.1, 0.6, 1.0), 'graphit', 0.12, **P)
    S = mal('BECKEN')
    for v in (1, -1):
        S.kasten(hin(b.x + 1.76, v * 1.15, 15.62), (0.08, 0.62, 0.1), 'schwarz')
        S.bolzen(hin(b.x + 1.76, v * 1.15, 15.35, kipp=90), 0.1)
    S.fertig()
    x = r.x
    HB = Matrix(((0, 0, 1, x), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))
    R = dict(knochen='BRUST')
    rippen(HB, 15.8, 18.0, 1.78, 1.30, 5, 'BAUCH', seiten=14)
    rippen(HB, 17.2, 18.8, 1.76, 1.28, 3, 'BRUST', seiten=14)
    for u in range(3):                                             # Bauchplatten in drei Reihen
        for v in (1, -1):
            z = 16.35 + u * 0.72
            schale(HB, [(z, 1.45, 1.38), (z + 0.1, 1.55, 1.48), (z + 0.5, 1.56, 1.50), (z + 0.6, 1.46, 1.40)], *sorted((v * 5, v * 42)), 'graphit', 'BAUCH', 0.18, 4, 0.9)
    huelle(HB, [(18.0, 1.85, 1.32), (19.0, 2.2, 1.55), (20.7, 2.5, 1.62), (21.8, 2.35, 1.45), (22.5, 1.4, 1.05)], 'gummi', 'BRUST', 16, 0.85)
    for v in (1, -1):
        B = [(18.5, 1.65, 1.56), (19.0, 2.12, 1.86), (20.4, 2.48, 2.12), (21.5, 2.35, 1.94), (22.1, 1.95, 1.55)]
        schale(HB, B, *sorted((v * 5, v * 78)), 'graphit', 'BRUST', 0.26, 8, 0.8)
        schale(HB, [(19.6, 1.85, 2.18), (20.0, 2.05, 2.30), (21.2, 2.05, 2.24), (21.6, 1.8, 2.05)], *sorted((v * 16, v * 58)), 'weiss', 'BRUST', 0.24, 5, 0.8)
        # Gurte ueber den Schultern, Magazintaschen
        zug([((x + 1.95, v * 1.0, 19.6), 0.30, 0.10), ((x + 1.75, v * 1.25, 21.9), 0.30, 0.10), ((x + 0.3, v * 1.35, 22.95), 0.30, 0.10), ((x - 1.2, v * 1.25, 22.5), 0.30, 0.10), ((x - 1.85, v * 1.0, 20.6), 0.30, 0.10)], STOFF, seiten=6, eck=0.5, quer=(0, 1, 0), **R)
        quader((x + 1.95, v * 1.15, 18.9), (0.6, 0.9, 1.25), STOFF, 0.12, **R)
        S = mal('BRUST')
        for t, q in ((19.2, 18), (19.2, 62), (21.5, 24), (21.5, 60)):
            S.bolzen(ueber(HB, B, t, v * q, eck=0.8), 0.11)
        S.kasten(hin(x + 2.26, v * 1.15, 19.1), (0.08, 0.76, 0.1), 'schwarz')
        S.fertig()
    K = auf((x + 2.12, 0, 20.6), (1, 0, 0), (0, 0, 1))
    drehteil([(0.42, -0.25), (0.46, 0.1), (0.36, 0.2), (0.28, 0.18)], 'stahl', wo=K, seiten=6, zu=False, **R)
    drehteil([(0.30, 0.08), (0, 0.16)], 'licht', wo=K, seiten=6, zu=False, schicht='licht', **R)
    # Tarngeraet auf dem Ruecken: flacher Kasten mit zwei Emittern
    quader((x - 1.95, 0, 20.4), (0.9, 2.5, 2.9), 'graphit', 0.24, **R)
    for v in (1, -1):
        zug([((x - 1.9, v * 0.85, 18.2), 0.26, 0.26), ((x - 2.0, v * 0.9, 18.9), 0.28, 0.28)], 'stahl', seiten=8, **R)
    # Kragen und kurzer Umhang aus Tuch, faellt ueber Ruecken und linke Schulter
    zug([((x + 1.25, 0, 22.6), 0.9, 0.3), ((x + 1.0, 0, 23.0), 1.1, 0.34)], STOFF, seiten=10, eck=0.8, quer=(0, 1, 0), **R)
    schale(HB, [(23.35, 1.35, 1.35, -0.1), (22.9, 1.75, 1.6, -0.1), (22.2, 2.35, 1.95, -0.15)], -180, 180, STOFF, 'BRUST', 0.22, 20, 0.95)
    U = []
    for i, z in enumerate((22.4, 21.3, 20.2, 19.0, 17.8)):         # nach unten breiter, Kante unregelmaessig
        U.append((z, 2.35 + i * 0.07, 2.35 + i * 0.12, -0.15 - i * 0.03, 0.0, 118 - i * 3, 242 + i * 3))
    schale(HB, U, 0, 0, STOFF, 'BRUST', 0.18, 14, 0.95)
    for q in (126, 148, 212, 234):                                      # Falten
        zug([(ueber(Matrix(), U, z, q, 0.02, 0.95).translation, 0.17, 0.12) for z in (22.0, 20.8, 19.4, 18.0)], STOFF, seiten=6, eck=1.0, quer=(0, 1, 0), wo=HB, **R)
    schale(HB, [(z, ry + 0.07, rz + 0.07, mz) for z, ry, rz, mz, *_ in U[1:4]], 163, 197, 'team', 'BRUST', 0.1, 4, 0.95)
    S = mal('BRUST')
    for q in range(124, 238, 6):                                   # Saum
        S.kasten(HB @ ueber(Matrix(), U, 17.95, q, 0.02, 0.95), (0.08, 0.14, 0.05), 'schwarz')
    S.fertig()


def kopf(F):
    x = F.H['KOPF'].x + 0.45
    K = dict(knochen='KOPF')
    H = Matrix(((0, 0, 1, x), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))
    rippen(H, 22.4, 24.3, 0.88, 0.90, 3, 'KOPF', mz=-0.35)
    huelle(H, [(23.6, 0.62, 0.86, 0.25), (24.1, 0.98, 1.26, 0.15), (25.4, 1.22, 1.50), (26.6, 1.20, 1.48, -0.05), (27.5, 0.7, 0.95, -0.15)], 'graphit', 'KOPF', 16, 0.9)
    # Glatte Maske mit Lichtschlitzen, rechts die grosse Optik
    schale(H, [(23.5, 0.55, 1.22, 0.15), (24.0, 0.92, 1.52, 0.08), (25.2, 1.18, 1.72), (26.3, 1.18, 1.70), (26.9, 0.95, 1.5, -0.05)], -74, 74, 'weiss', 'KOPF', 0.2, 10, 0.85)
    quader((x + 1.60, 0.62, 25.55), (0.22, 0.75, 0.16), 'licht', 0, schicht='licht', wo=Matrix.Rotation(0.0, 4, 'X'), **K)
    E = auf((x + 1.45, -0.55, 25.55), (1, -0.12, 0), (0, 0, 1))
    drehteil([(0.52, -0.2), (0.56, 0.2), (0.44, 0.3), (0.44, 0.85), (0.52, 0.9), (0.52, 1.15), (0.36, 1.2), (0.34, 0.95)], 'graphit', wo=E, seiten=12, zu=False, **K)
    drehteil([(0.36, 1.05), (0.2, 1.14), (0, 1.17)], 'licht', wo=E, seiten=10, zu=False, schicht='licht', **K)
    for v in (1, -1):
        drehteil([(0, -0.2), (0.32, -0.15), (0.36, 0.25), (0.26, 0.34), (0, 0.34)], 'stahl', wo=auf((x + 1.05, v * 0.72, 24.15), (0.7, v * 0.7, -0.2)), seiten=10, zu=False, **K)
    # Kapuze: offen nach vorn, laeuft hinten spitz aus
    C = [(23.2, 1.55, 1.75, -0.35, 0, 70, 290), (24.2, 1.66, 1.88, -0.25, 0, 60, 300), (25.6, 1.70, 1.98, -0.15, 0, 52, 308), (26.7, 1.62, 1.95, -0.15, 0, 40, 320), (27.5, 1.32, 1.70, -0.25, 0, 14, 346), (28.05, 0.75, 1.15, -0.45, 0, 0, 360), (28.25, 0.2, 0.4, -0.6, 0, 0, 360)]
    schale(H, C, 0, 0, STOFF, 'KOPF', 0.2, 20, 0.95)
    zug([((x + a, y, z), 0.13, 0.13) for a, y, z in ((0.45, 1.55, 23.4), (0.75, 1.50, 24.4), (0.98, 1.42, 25.6), (1.30, 1.08, 26.8), (1.45, 0.4, 27.5), (1.45, -0.4, 27.5), (1.30, -1.08, 26.8), (0.98, -1.42, 25.6), (0.75, -1.50, 24.4), (0.45, -1.55, 23.4))], STOFF, seiten=6, eck=1.0, quer=(1, 0, 0), **K)
    zug([((x - 1.9, 0, 27.0), 0.5, 0.5), ((x - 2.35, 0, 26.3), 0.34, 0.4), ((x - 2.55, 0, 25.4), 0.14, 0.2)], STOFF, seiten=8, eck=1.0, quer=(0, 1, 0), **K)
    zug([((x + 1.1, 0, 27.75), 0.16, 0.08), ((x + 0.3, 0, 28.2), 0.18, 0.08), ((x - 0.7, 0, 28.3), 0.18, 0.08), ((x - 1.6, 0, 27.75), 0.16, 0.08)], 'team', seiten=6, eck=0.6, quer=(0, 1, 0), **K)
    S = mal('KOPF')
    for v in (1, -1):
        for u in range(3):
            S.kasten(hin(x + 1.62, v * (0.16 + u * 0.18), 24.3), (0.1, 0.07, 0.5), 'schwarz')
    linie(S, Matrix(), [(x + 1.74, 0, z) for z in (24.7, 25.4, 26.2, 26.7)], 0.03)
    S.fertig()


def gewehr(F):
    """Knochen GEWEHR: +x Lauf, +z oben; rechte Hand bei (0.7, -0.6, -0.2), linke (4.7 bis 6.9, 1, -0.4), Muendung bei 14.65."""
    g, o = 'GEWEHR', F.lage('GEWEHR') @ Matrix.Translation((0, 0.1, 0.55))
    G = dict(knochen=g, wo=o)
    # Lochschaft mit Wangenauflage
    zug([((-5.0, 0, -0.45), 0.24, 0.95), ((-4.7, 0, -0.4), 0.32, 1.0), ((-4.2, 0, -0.35), 0.30, 0.85)], 'gummi', seiten=8, eck=0.5, quer=(0, 1, 0), **G)
    zug([((-4.3, 0, 0.18), 0.26, 0.26), ((-1.4, 0, 0.12), 0.28, 0.30)], 'graphit', seiten=8, eck=0.6, quer=(0, 1, 0), **G)
    zug([((-4.3, 0, -0.95), 0.2, 0.2), ((-1.6, 0, -0.4), 0.22, 0.24)], 'graphit', seiten=8, eck=0.6, quer=(0, 1, 0), **G)
    quader((-3.0, 0, 0.55), (1.7, 0.5, 0.32), 'gummi', 0.1, **G)
    zug([((-1.7, 0, 0.0), 0.34, 0.5), ((-1.1, 0, 0.02), 0.44, 0.66), ((3.4, 0, 0.02), 0.44, 0.62), ((4.0, 0, 0.05), 0.38, 0.5)], 'graphit', seiten=8, eck=0.5, quer=(0, 1, 0), **G)
    quader((0.4, -0.12, -1.0), (0.6, 0.46, 1.4), 'gummi', 0.12, knochen=g, wo=o @ hin(kipp=14))
    quader((2.4, 0, -0.95), (1.1, 0.48, 1.3), 'graphit', 0.1, knochen=g, wo=o @ hin(kipp=-6))
    quader((2.45, 0, -1.15), (0.7, 0.54, 0.34), 'licht', 0, schicht='licht', knochen=g, wo=o @ hin(kipp=-6))
    # Vorderschaft mit Kuehlschlitzen, langes Rohr mit dickem Daempfer
    zug([((3.9, 0, 0.0), 0.40, 0.46), ((4.3, 0, 0.0), 0.46, 0.52), ((8.0, 0, 0.0), 0.40, 0.44), ((8.3, 0, 0.0), 0.30, 0.34)], 'weiss', seiten=8, eck=0.6, quer=(0, 1, 0), **G)
    X = o @ Matrix.Translation((8.0, 0, 0.0)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    drehteil([(0.19, 0), (0.19, 2.2), (0.36, 2.3), (0.40, 2.45), (0.40, 6.2), (0.34, 6.35), (0.17, 6.35), (0.16, 6.0)], 'graphit', wo=X, seiten=12, zu=False, knochen=g)
    for u in (2.9, 3.9, 4.9):
        drehteil([(0.42, u), (0.42, u + 0.16)], 'licht', wo=X, seiten=12, zu=False, schicht='licht', knochen=g)
    # Zielfernrohr mit Sonnenblende
    quader((1.6, 0, 0.72), (3.6, 0.34, 0.16), 'graphit', 0.04, **G)
    for u in (0.7, 2.6):
        quader((u, 0, 0.98), (0.3, 0.5, 0.5), 'stahl', 0.06, **G)
    Z = o @ Matrix.Translation((-0.4, 0, 1.38)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    drehteil([(0.28, 0), (0.34, 0.05), (0.34, 0.7), (0.23, 0.95), (0.23, 2.7), (0.42, 3.2), (0.42, 4.4), (0.36, 4.4), (0.34, 4.0)], 'graphit', wo=Z, seiten=12, zu=False, knochen=g)
    drehteil([(0.36, 4.05), (0, 4.12)], 'licht', wo=Z, seiten=10, zu=False, schicht='licht', knochen=g)
    drehteil([(0, 0.0), (0.2, 0.02), (0.2, 0.3), (0, 0.32)], 'stahl', wo=o @ Matrix.Translation((1.2, 0, 1.58)), seiten=10, zu=False, knochen=g)
    for v in (1, -1):                                              # Zweibein, angeklappt
        zug([((7.8, v * 0.35, -0.35), 0.09, 0.09), ((4.8, v * 0.42, -0.62), 0.09, 0.09), ((4.6, v * 0.42, -0.62), 0.14, 0.14)], 'stahl', seiten=6, **G)
        quader((1.6, v * 0.45, 0.1), (1.5, 0.08, 0.42), 'team', 0.02, **G)
    # Tarnband um den Lauf
    for u in (4.6, 6.6):
        schale(o, [(u, 0.50, 0.56), (u + 0.7, 0.48, 0.54)], -180, 180, STOFF, g, 0.08, 12, 0.8)
    S = mal(g)
    for v in (1, -1):
        for u in (-0.8, 0.6, 3.1):
            S.bolzen(o @ auf((u, v * 0.43, 0.35), (0, v, 0)), 0.08)
        for u in range(4):
            S.kasten(o @ hin(5.5 + u * 0.25, v * 0.44, 0.0), (0.1, 0.08, 0.4), 'schwarz')
    S.fertig()


def ghost(F):
    for v in (1, -1):
        bein(F, v)
        arm(F, v)
    rumpf(F)
    kopf(F)
    gewehr(F)
    s.blitz(F, 4.5, 2.6)


if __name__ == '__main__':
    F = s.Figur('AIPFDR_SKL', 1)
    s.haupt('JGMGHO', F, ghost, 'AIPFDR', [('STA', 5, 35, 14), ('STA', 5, 200, 20), ('STA', 5, -60, 12), ('RNA', 10, 60, 12), ('ATA', 20, 35, 22), ('PHG', 20, 30, 10)], hoehe=12.5, abstand=70)
