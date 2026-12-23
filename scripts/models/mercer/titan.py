"""Titan-Exosuit von General Mercer: schwerer Panzeranzug mit Reaktor auf dem Ruecken und Schienenkanone auf der rechten Schulter.

  blender -b --factory-startup -P titan.py -- <Ordner> [groesse] [proben] [schaubild.png]      Modell JGMTIT auf dem Skelett des Raketensoldaten (NITHNT_SKL)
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


def zylinder(a, b, r, kn, kn2=None, art='hell'):
    """Kolben: dickes Rohr mit Flansch, duenne blanke Stange."""
    a, b = Vector(a), Vector(b)
    l = (b - a).length
    M = auf(a, b - a, (1, 0, 0) if abs((b - a).normalized().x) < 0.9 else (0, 1, 0))
    drehteil([(0, -r * 0.5), (r * 0.9, -r * 0.4), (r, 0), (r, l * 0.52), (r * 1.18, l * 0.54), (r * 1.18, l * 0.60), (r * 0.6, l * 0.62)], art, wo=M, seiten=10, zu=False, knochen=kn)
    drehteil([(r * 0.52, l * 0.55), (r * 0.52, l * 0.94), (r * 0.8, l * 0.95), (r * 0.8, l * 1.04), (0, l * 1.06)], 'stahl', wo=M, seiten=8, zu=False, knochen=kn2 or kn)


def bein(F, v):
    n = 'L' if v > 0 else 'R'
    O, U, B = 'OBEIN_' + n, 'UBEIN_' + n, 'FUSS_' + n
    M, l = F.bein(O, U)
    kugelgelenk(F.H[O] + Vector((0, v * 0.35, 0)), 1.75, O, art='gummi')
    huelle(M, [(0.3, 1.5, 1.7, 0, v * 0.35), (2.6, 1.55, 1.75, 0, v * 0.35), (l - 0.4, 1.15, 1.25, 0, v * 0.25)], 'gummi', O, 12, 0.95)
    T = [(0.9, 1.75, 2.05, 0.05, v * 0.5), (1.6, 2.05, 2.38, 0.1, v * 0.55), (3.8, 1.98, 2.30, 0.1, v * 0.5), (5.2, 1.70, 1.95, 0.1, v * 0.4), (5.8, 1.45, 1.72, 0.1, v * 0.35)]
    schale(M, T, -78, 78, 'weiss', O, 0.32, 10, 0.72)
    schale(M, [(1.9, 0.95, 2.62, 0.1, v * 0.5), (2.3, 1.08, 2.74, 0.1, v * 0.5), (4.3, 0.95, 2.52, 0.1, v * 0.45), (4.9, 0.75, 2.32, 0.1, v * 0.4)], -60, 60, 'hell', O, 0.34, 4, 0.7)
    A = [(-0.3, 1.95, 1.5, 0, v * 0.5), (0.4, 2.35, 1.85, 0, v * 0.55), (3.0, 2.28, 1.80, 0, v * 0.5), (4.4, 1.95, 1.45, 0, v * 0.45)]
    schale(M, A, v * 56, v * 132, 'team', O, 0.34, 6, 0.75)
    zylinder(M @ Vector((0.6, v * 0.9, -2.0)), M @ Vector((l - 0.2, v * 0.75, -1.6)), 0.42, O)
    S = mal(O)
    for q in (-56, 56):
        for t in (1.5, 3.4, 5.1):
            S.bolzen(ueber(M, T, t, q, eck=0.72), 0.15)
    for t in (2.6, 3.3, 4.0):
        S.kasten(M @ hin(t, v * 0.48, 2.70), (0.16, 1.1, 0.12), 'schwarz')
    linie(S, M, [ueber(Matrix(), T, 4.7, q, eck=0.72).translation for q in range(-76, 77, 19)], 0.05)
    S.fertig()
    # Knie: Drehlager mit grosser Scheibe, vorn eine gestufte Schale
    K, m = F.bein(U, B)
    kugelgelenk(F.H[U] + Vector((0, v * 0.3, 0)), 1.42, U, breit=1.12)
    schale(K, [(-1.65, 0.85, 1.62, 0, v * 0.35), (-1.05, 1.35, 2.10, 0, v * 0.35), (0.35, 1.42, 2.16, 0, v * 0.35), (1.15, 1.02, 1.80, 0, v * 0.35)], -72, 72, 'weiss', U, 0.32, 8, 0.72)
    schale(K, [(-0.7, 0.55, 2.34, 0, v * 0.35), (0.25, 0.60, 2.40, 0, v * 0.35)], -60, 60, 'team', U, 0.3, 4, 0.7)
    # Unterschenkel, unten weit ausgestellt, mit Stabilisatorkasten
    huelle(K, [(0.6, 1.1, 1.15, 0, v * 0.3), (3.0, 1.2, 1.25, 0, v * 0.4), (m - 0.2, 0.95, 1.0, 0, v * 0.3)], 'gummi', U, 10, 1.0)
    G = [(1.25, 1.55, 1.85, 0.0, v * 0.42), (2.0, 1.82, 2.12, -0.05, v * 0.52), (3.4, 1.85, 2.10, -0.1, v * 0.58), (4.6, 1.80, 2.0, -0.05, v * 0.55), (5.9, 1.98, 2.25, 0.05, v * 0.65), (6.25, 1.90, 2.15, 0.05, v * 0.65)]
    schale(K, G, -140, 140, 'weiss', U, 0.32, 14, 0.7)
    schale(K, [(1.8, 0.95, 2.36, 0.0, v * 0.5), (2.4, 1.06, 2.46, 0, v * 0.55), (4.6, 0.90, 2.34, 0, v * 0.55), (5.6, 0.95, 2.52, 0.05, v * 0.6)], -60, 60, 'hell', U, 0.32, 4, 0.7)
    quader((3.2, v * 0.55, -2.15), (3.4, 2.1, 0.9), 'graphit', 0.24, wo=K, knochen=U)
    for q in (0.45, -0.45):
        drehteil([(0.42, 0), (0.42, 0.55), (0.32, 0.6), (0.26, 0.3), (0, 0.3)], 'stahl', wo=auf(K @ Vector((4.85, v * 0.55 + q, -2.1)), K.to_3x3() @ Vector((1, 0, -0.25))), seiten=10, zu=False, knochen=U)
    quader((3.4, v * 2.42, 0.0), (1.9, 0.14, 0.42), 'licht', 0, wo=K, schicht='licht', knochen=U)
    S = mal(U)
    for q in (-108, -58, 58, 108):
        for t in (1.9, 3.8, 5.8):
            S.bolzen(ueber(K, G, t, q, eck=0.7), 0.14)
    linie(S, K, [ueber(Matrix(), G, 5.0, q, eck=0.7).translation for q in range(-138, 139, 23)], 0.055)
    S.gitter(auf(K @ Vector((2.7, v * 0.55, -2.6)), K.to_3x3() @ Vector((0, 0, -1)), (0, 1, 0)), 1.4, 1.2, 5, 'graphit', tief=0.1)
    S.fertig()
    # Fuss: breiter Stiefel mit zwei Zehenplatten, am Boden ausgerichtet
    kugelgelenk(F.H[B] + Vector((0, v * 0.25, 0)), 0.95, B)
    x, y, _ = F.H[B]
    W = Matrix.Translation((x, y + v * 0.45, -0.1))
    zug([((-2.3, 0, 0.75), 1.05, 0.6), ((-1.8, 0, 0.95), 1.30, 0.85), ((0.8, 0, 1.0), 1.42, 0.92), ((2.2, 0, 0.8), 1.45, 0.72), ((2.7, 0, 0.7), 1.35, 0.6)], 'graphit', seiten=12, eck=0.5, quer=(0, 1, 0), wo=W, knochen=B)
    zug([((-1.9, 0, 1.85), 1.0, 0.55), ((-0.3, 0, 2.15), 1.25, 0.8), ((1.1, 0, 1.8), 1.28, 0.62), ((2.4, 0, 1.25), 1.2, 0.42)], 'weiss', seiten=10, eck=0.55, quer=(0, 1, 0), wo=W, knochen=B)
    for q in (0.74, -0.74):
        zug([((2.3, q, 0.72), 0.62, 0.62), ((3.4, q, 0.62), 0.64, 0.54), ((4.3, q, 0.42), 0.52, 0.32), ((4.6, q, 0.30), 0.36, 0.2)], 'weiss', seiten=8, eck=0.55, quer=(0, 1, 0), wo=W, knochen=B)
    quader((0.8, 0, 0.14), (6.4, 2.75, 0.28), 'gummi', 0.07, wo=W, knochen=B)
    quader((-2.45, 0, 0.8), (0.5, 1.5, 1.0), 'hell', 0.12, wo=W, knochen=B)
    S = mal(B)
    for q in (1, -1):
        for u in range(10):
            S.kasten(W @ hin(-2.0 + u * 0.62, q * 1.38, 0.36), (0.2, 0.4, 0.42), 'schwarz')
        S.bolzen(W @ auf((0.1, q * 1.36, 1.2), (0, q, 0)), 0.24)
        S.bolzen(W @ auf((1.5, q * 1.42, 0.95), (0, q, 0)), 0.18)
    S.fertig()


def arm(F, v):
    n = 'L' if v > 0 else 'R'
    O, U, B = 'OARM_' + n, 'UARM_' + n, 'HAND_' + n
    M, l = F.arm(O, U)
    kugelgelenk(F.H[O], 1.55, O, quer=(1, 0, 0), art='gummi')
    huelle(M, [(0.3, 1.2, 1.2), (2.6, 1.25, 1.25), (l - 0.3, 0.95, 0.98)], 'gummi', O, 10, 0.95)
    schale(M, [(2.2, 1.52, 1.45), (2.7, 1.62, 1.55), (3.9, 1.42, 1.38), (4.3, 1.25, 1.22)], -115, 115, 'weiss', O, 0.28, 10, 0.75)
    if v > 0:                                                      # links ein grosser Schulterschild aus drei Lagen
        P = [(-1.9, 1.75, 1.3, 0.9), (-1.3, 2.75, 2.25, 0.75), (0.6, 3.15, 2.65, 0.5), (2.3, 3.0, 2.5, 0.25), (2.9, 2.75, 2.25, 0.15)]
        schale(M, P, -104, 104, 'weiss', O, 0.4, 12, 0.72)
        schale(M, [(2.4, 2.45, 1.95, 0.1), (3.0, 2.55, 2.05, 0.05), (4.0, 2.15, 1.72, 0.0)], -92, 92, 'hell', O, 0.3, 10, 0.72)
        schale(M, [(-0.9, 2.75, 2.42, 0.72), (-0.6, 3.05, 2.70, 0.68), (1.4, 3.28, 2.84, 0.42), (1.75, 3.12, 2.66, 0.36)], -50, 50, 'team', O, 0.4, 10, 0.72)
        quader((-0.6, -2.95, 1.0), (1.5, 0.35, 1.1), 'graphit', 0.12, wo=M, knochen=O)
        S = mal(O)
        for q in (-82, -60, 60, 82):
            for t in (-0.9, 0.7, 2.4):
                S.bolzen(ueber(M, P, t, q, eck=0.72), 0.17)
        linie(S, M, [ueber(Matrix(), P, 2.15, q, eck=0.72).translation for q in range(-100, 101, 20)], 0.06)
        S.fertig()
        schrift('T-09', ueber(M, P, 0.45, 0, -0.15, 0.72) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), 1.35, 'weiss', O, team=True)
    else:                                                          # rechts flach, darueber liegt die Kanone
        P = [(-0.9, 1.9, 1.35, 0.1), (-0.3, 2.15, 1.65, 0.1), (1.6, 2.2, 1.72, 0.05), (2.3, 2.0, 1.55, 0.0)]
        schale(M, P, -112, 112, 'weiss', O, 0.34, 12, 0.72)
        schale(M, [(0.2, 2.34, 1.86, 0.08), (1.4, 2.36, 1.9, 0.05)], -112, 112, 'team', O, 0.3, 12, 0.72)
        S = mal(O)
        for q in (-85, 85):
            for t in (-0.2, 1.9):
                S.bolzen(ueber(M, P, t, q, eck=0.72), 0.16)
        S.fertig()
    # Ellenbogen, wuchtiger Unterarm mit Kraftverstaerker
    K, m = F.arm(U, B)
    kugelgelenk(F.H[U], 1.2, U, quer=(0, 0, 1), breit=1.1)
    schale(K, [(-1.15, 0.8, 1.25), (-0.6, 1.15, 1.55), (0.4, 1.2, 1.6), (0.95, 0.9, 1.4)], 118, 242, 'hell', U, 0.3, 6, 0.75)
    E = [(0.35, 1.25, 1.30), (0.9, 1.65, 1.68), (2.6, 1.68, 1.70), (m - 0.35, 1.42, 1.45), (m - 0.05, 1.18, 1.2)]
    huelle(K, E, 'weiss', U, 12, 0.62)
    quader((1.9, 0, 1.75), (2.3, 1.45, 0.55), 'graphit', 0.16, wo=K, knochen=U)
    quader((1.9, 0, 2.05), (1.5, 0.55, 0.1), 'licht', 0, wo=K, schicht='licht', knochen=U)
    for q in (0.62, -0.62):
        zylinder(K @ Vector((0.7, q, -1.75)), K @ Vector((m - 0.1, q * 0.9, -1.45)), 0.30, U)
    drehteil([(1.0, 0), (1.30, 0.06), (1.30, 0.42), (1.0, 0.5)], 'graphit', wo=K @ Matrix.Translation((m - 0.2, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'), seiten=14, knochen=U)
    S = mal(U)
    for q in (-90, 90):
        for t in (0.95, 2.0, 3.0):
            S.bolzen(ueber(K, E, t, q, eck=0.62), 0.15)
    linie(S, K, [ueber(Matrix(), E, 1.45, q, eck=0.62).translation for q in range(-180, 181, 30)], 0.05)
    S.fertig()
    H = K.copy()
    H.translation = F.H[B]
    s.faust(F, n, B, H @ hin(0.05), 'graphit', 1.32)


def rumpf(F):
    b, r = F.H['BECKEN'], F.H['BRUST']
    HO = Matrix(((0, 0, 1, b.x), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))    # lokal x = Welt-Hoehe, z = Welt-vorn, y links
    P = dict(knochen='BECKEN')
    huelle(HO, [(13.4, 1.2, 1.2, 0.1), (14.4, 2.5, 1.9, 0.05), (15.8, 2.8, 2.0), (17.0, 2.5, 1.8)], 'gummi', 'BECKEN', 14, 0.8)
    schale(HO, [(15.5, 3.1, 2.35), (15.8, 3.28, 2.52), (16.8, 3.2, 2.46), (17.05, 3.0, 2.28)], -180, 180, 'graphit', 'BECKEN', 0.32, 18, 0.72)
    schale(HO, [(12.4, 0.7, 1.75, 0.25), (13.0, 1.1, 2.1, 0.2), (15.1, 1.7, 2.45, 0.1), (15.6, 1.7, 2.48, 0.1)], -58, 58, 'weiss', 'BECKEN', 0.34, 6, 0.75)
    schale(HO, [(13.0, 1.7, 1.9, 0.05), (14.0, 2.2, 2.25), (15.6, 2.6, 2.4)], 130, 230, 'weiss', 'BECKEN', 0.32, 8, 0.75)
    quader((b.x + 2.55, 0, 16.3), (0.4, 1.5, 1.0), 'stahl', 0.12, **P)
    quader((b.x + 2.78, 0, 16.3), (0.1, 0.8, 0.45), 'licht', 0, schicht='licht', **P)
    S = mal('BECKEN')
    for v in (1, -1):
        quader((b.x + 1.9, v * 1.75, 16.3), (0.8, 1.1, 1.1), 'graphit', 0.14, **P)
        quader((b.x - 1.9, v * 1.9, 16.3), (0.9, 1.4, 1.1), 'hell', 0.14, **P)
        kugelgelenk(Vector((b.x, v * 3.25, 16.1)), 0.8, 'BECKEN', breit=0.7)
        S.bolzen(hin(b.x + 2.32, v * 1.75, 16.3, kipp=90), 0.16)
        S.bolzen(hin(b.x + 2.52, v * 0.8, 14.6, kipp=90), 0.15)
    S.fertig()
    x = r.x
    HB = Matrix(((0, 0, 1, x), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))
    R = dict(knochen='BRUST')
    rippen(HB, 16.6, 19.0, 2.85, 2.1, 4, 'BAUCH', seiten=14)
    rippen(HB, 18.0, 19.8, 2.75, 2.05, 3, 'BRUST', seiten=14)
    for v in (1, -1):                                              # Flankenplatten
        schale(HB, [(16.9, 2.95, 2.3), (17.2, 3.15, 2.45), (18.5, 3.2, 2.5), (18.9, 3.0, 2.35)], *sorted((v * 48, v * 118)), 'weiss', 'BAUCH', 0.3, 6, 0.75)
    schale(HB, [(17.0, 1.5, 2.35), (17.3, 1.7, 2.5), (18.4, 1.8, 2.6), (18.7, 1.7, 2.5)], -62, 62, 'hell', 'BAUCH', 0.3, 6, 0.75)
    # Brustkorb: breiter Kasten, der Kopf sitzt tief dahinter
    huelle(HB, [(18.8, 2.5, 1.9), (19.9, 3.0, 2.25), (21.8, 3.4, 2.45), (23.4, 3.1, 2.2), (24.3, 2.1, 1.6)], 'graphit', 'BRUST', 16, 0.7)
    for v in (1, -1):
        B = [(19.2, 2.35, 2.35), (19.9, 2.95, 2.95), (21.8, 3.42, 3.50), (23.0, 3.25, 3.25), (23.8, 2.85, 2.55)]
        schale(HB, B, *sorted((v * 7, v * 84)), 'weiss', 'BRUST', 0.4, 9, 0.66)
        schale(HB, [(18.4, 2.5, 2.1), (18.9, 2.78, 2.42), (19.7, 2.9, 2.55)], *sorted((v * 12, v * 80)), 'hell', 'BRUST', 0.3, 7, 0.7)
        schale(HB, [(19.2, 2.95, 2.2), (21.8, 3.5, 2.65), (23.6, 3.0, 2.3)], *sorted((v * 96, v * 168)), 'weiss', 'BRUST', 0.34, 7, 0.7)
        quader((x + 3.0, v * 1.95, 22.55), (0.7, 1.35, 0.42), 'licht', 0, schicht='licht', wo=None, **R)
        S = mal('BRUST')
        for t, q in ((20.1, 20), (20.1, 68), (23.0, 20), (23.0, 68), (21.6, 76)):
            S.bolzen(ueber(HB, B, t, v * q, eck=0.66), 0.18)
        for t in (20.5, 20.95, 21.4):
            S.kasten(ueber(HB, B, t, v * 46, 0.02, 0.66), (0.18, 1.5, 0.1), 'schwarz')
        linie(S, HB, [ueber(Matrix(), B, 22.1, v * q, eck=0.66).translation for q in range(10, 83, 12)], 0.055)
        S.fertig()
        # Panzerkragen neben dem Kopf, Rahmenholm zum Reaktor, Kabel, Kolben zur Huefte
        zug([((x + 2.2, v * 1.7, 23.7), 0.5, 0.42), ((x + 0.8, v * 2.15, 24.7), 0.42, 0.55), ((x - 1.4, v * 2.1, 24.9), 0.42, 0.6), ((x - 2.9, v * 1.8, 24.2), 0.5, 0.5)], 'hell', seiten=8, eck=0.55, quer=(0, 1, 0), **R)
        zug([((x - 2.6, v * 2.6, 20.4), 0.24, 0.24), ((x - 0.8, v * 3.6, 19.6), 0.24, 0.24), ((x + 1.4, v * 3.2, 19.3), 0.24, 0.24), ((x + 2.5, v * 2.1, 19.7), 0.24, 0.24)], 'gummi', seiten=6, **R)
        zylinder((x - 2.3, v * 2.5, 20.2), (b.x - 1.2, v * 2.75, 16.6), 0.42, 'BRUST', 'BECKEN')
    B = [(19.4, 1.15, 2.7), (20.2, 1.4, 3.35), (21.9, 1.5, 3.85), (23.2, 1.25, 3.45)]
    schale(HB, B, -62, 62, 'team', 'BRUST', 0.34, 4, 0.75)
    K = auf((x + 3.92, 0, 21.4), (1, 0, 0), (0, 0, 1))
    drehteil([(0.86, -0.3), (0.92, 0.14), (0.76, 0.3), (0.60, 0.3), (0.56, 0.05)], 'graphit', wo=K, seiten=8, zu=False, **R)
    drehteil([(0.60, 0.05), (0.40, 0.2), (0, 0.26)], 'licht', wo=K, seiten=8, zu=False, schicht='licht', **R)
    # Reaktor: Kern hinter Gitterstreben, zwei Kuehlrohre, Auspuff
    quader((x - 3.2, 0, 21.4), (2.0, 5.0, 5.0), 'graphit', 0.4, **R)
    quader((x - 4.3, 0, 23.2), (1.2, 4.4, 1.3), 'weiss', 0.28, **R)
    quader((x - 4.3, 0, 19.5), (1.2, 4.0, 1.1), 'weiss', 0.28, **R)
    Q = auf((x - 4.1, 0, 21.3), (-1, 0, 0), (0, 0, 1))
    drehteil([(1.5, -0.3), (1.55, 0.45), (1.30, 0.62), (1.12, 0.45), (1.12, 0.1)], 'stahl', wo=Q, seiten=16, zu=False, **R)
    drehteil([(1.12, 0.12), (0.7, 0.32), (0, 0.4)], 'licht', wo=Q, seiten=12, zu=False, schicht='licht', **R)
    for q in (0, 60, 120):
        quader((0, 0, 0.55), (2.7, 0.24, 0.24), 'graphit', 0.05, wo=Q @ Matrix.Rotation(math.radians(q), 4, 'Z'), **R)
    for v in (1, -1):
        drehteil([(0, 18.4), (0.6, 18.45), (0.72, 18.8), (0.72, 19.6), (0.6, 19.7), (0.6, 23.3), (0.72, 23.4), (0.72, 24.1), (0.5, 24.4), (0, 24.4)], 'hell', wo=Matrix.Translation((x - 4.0, v * 2.55, 0)), seiten=12, zu=False, **R)
        zug([((x - 3.4, v * 1.5, 23.7), 0.5, 0.5), ((x - 3.8, v * 1.7, 25.2), 0.46, 0.46), ((x - 4.3, v * 1.9, 26.2), 0.42, 0.42)], 'stahl', seiten=10, **R)
        drehteil([(0.5, 0), (0.5, 0.45), (0.36, 0.45), (0.34, 0.1), (0, 0.1)], 'schwarz', wo=auf((x - 4.25, v * 1.88, 26.1), (-0.45, v * 0.17, 0.85)), seiten=10, zu=False, **R)
    S = mal('BRUST')
    for v in (1, -1):
        for z in (19.5, 23.2):
            S.bolzen(auf((x - 4.92, v * 1.8, z), (-1, 0, 0)), 0.2)
        for z in (20.3, 21.0, 21.7, 22.4):
            S.kasten(hin(x - 4.0, v * 2.55, z), (1.3, 1.3, 0.12), 'schwarz')
    S.fertig()
    schrift('MERCER', auf((x - 4.93, 0, 23.2), (-1, 0, 0), (0, -1, 0)), 0.62, 'schwarz', 'BRUST')


def kopf(F):
    x = F.H['KOPF'].x + 0.65
    K = dict(knochen='KOPF')
    H = Matrix(((0, 0, 1, x), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))
    rippen(H, 23.6, 25.2, 1.2, 1.2, 3, 'KOPF', mz=-0.35)
    huelle(H, [(24.3, 0.9, 1.2, 0.3), (24.9, 1.3, 1.6, 0.2), (26.2, 1.5, 1.8), (27.3, 1.42, 1.7, -0.05), (28.1, 0.9, 1.1, -0.2)], 'graphit', 'KOPF', 14, 0.7)
    Z = [(26.5, 1.70, 2.12), (27.0, 1.74, 2.14, -0.03), (27.7, 1.48, 1.85, -0.1), (28.2, 1.0, 1.3, -0.2), (28.4, 0.4, 0.55, -0.25)]
    schale(H, Z, -180, 180, 'weiss', 'KOPF', 0.26, 18, 0.72)
    schale(H, [(24.8, 1.5, 1.85), (25.4, 1.70, 2.08), (26.6, 1.70, 2.1)], 66, 294, 'weiss', 'KOPF', 0.26, 14, 0.72)
    schale(H, [(24.3, 0.85, 1.85, 0.15), (24.8, 1.15, 2.2, 0.08), (25.75, 1.35, 2.3)], -66, 66, 'weiss', 'KOPF', 0.3, 8, 0.7)
    schale(H, [(25.8, 1.55, 1.98), (25.95, 1.64, 2.08), (26.35, 1.64, 2.08), (26.48, 1.58, 2.02)], -68, 68, 'licht', 'KOPF', 0.2, 10, 0.72, schicht='licht', fase=0)
    schale(H, [(26.5, 1.2, 2.35), (26.75, 1.3, 2.42), (27.1, 1.1, 2.2)], -62, 62, 'hell', 'KOPF', 0.28, 6, 0.72)
    zug([((x + 1.75, 0, 27.45), 0.34, 0.16), ((x + 0.9, 0, 28.3), 0.36, 0.2), ((x - 0.4, 0, 28.6), 0.36, 0.2), ((x - 1.7, 0, 27.8), 0.34, 0.2)], 'team', seiten=6, eck=0.6, quer=(0, 1, 0), **K)
    E = auf((x - 0.2, 1.66, 26.1), (0, 1, 0), (0, 0, 1))
    drehteil([(0.66, -0.1), (0.7, 0.25), (0.5, 0.38), (0, 0.38)], 'graphit', wo=E, seiten=12, zu=False, **K)
    zug([((x - 0.5, 1.95, 26.4), 0.09, 0.09), ((x - 0.8, 2.0, 28.4), 0.06, 0.06), ((x - 1.2, 2.05, 30.4), 0.035, 0.035)], 'graphit', seiten=5, **K)
    S = mal('KOPF')
    for q in (-130, -75, 75, 130):
        S.bolzen(ueber(H, Z, 26.9, q, eck=0.72), 0.13)
    for v in (1, -1):
        for u in range(3):
            S.kasten(hin(x + 2.22, v * (0.3 + u * 0.28), 25.1), (0.14, 0.12, 0.62), 'schwarz')
    S.fertig()


def kanone(F):
    """Knochen GEWEHR: +x Lauf, +z oben; Kopf bei (4.4, 3.6, -0.6), rechte Hand (5.6, -1.3, -3.4), linke (12.1, 2.0, -2.6), Muendung (17.2, 0, -0.6)."""
    g, o = 'GEWEHR', F.lage('GEWEHR') @ Matrix.Translation((0, 0, -0.6))
    G = dict(knochen=g, wo=o)
    # Hinterteil mit Speicher, Verschluss, Mantel
    zug([((-7.4, 0, 0), 0.95, 1.0), ((-7.0, 0, 0), 1.25, 1.35), ((-2.4, 0, 0.05), 1.25, 1.4), ((-1.8, 0, 0.05), 1.05, 1.2)], 'graphit', seiten=8, eck=0.55, quer=(0, 1, 0), **G)
    zug([((-1.9, 0, 0.1), 1.2, 1.35), ((-1.3, 0, 0.1), 1.45, 1.62), ((3.6, 0, 0.1), 1.45, 1.62), ((4.6, 0, 0.05), 1.15, 1.3)], 'weiss', seiten=8, eck=0.5, quer=(0, 1, 0), **G)
    for v in (1, -1):
        X = o @ Matrix.Translation((-6.6, v * 1.0, 1.15)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')
        drehteil([(0, 0), (0.55, 0.05), (0.62, 0.3), (0.62, 3.8), (0.5, 4.0), (0, 4.0)], 'hell', wo=X, seiten=10, zu=False, knochen=g)
        for u in (0.9, 2.0, 3.1):
            drehteil([(0.66, u), (0.66, u + 0.4)], 'licht', wo=X, seiten=10, zu=False, schicht='licht', knochen=g)
        quader((1.2, v * 1.5, 0.1), (3.0, 0.16, 1.25), 'team', 0.05, **G)
        # Schienen mit Halteklammern, dazwischen leuchtet es
        zug([((4.2, 0, v * 0.78), 0.62, 0.34), ((5.0, 0, v * 0.80), 0.70, 0.40), ((15.6, 0, v * 0.70), 0.58, 0.34), ((17.4, 0, v * 0.62), 0.40, 0.22)], 'hell', seiten=8, eck=0.45, quer=(0, 1, 0), **G)
    quader((10.4, 0, 0), (12.2, 0.42, 0.75), 'licht', 0, schicht='licht', **G)
    for u in range(5):
        xx = 5.8 + u * 2.3
        h = 1.42 - u * 0.06
        for v in (1, -1):
            quader((xx, v * 0.72, 0), (0.95, 0.3, 2 * h), 'graphit', 0.08, **G)
            quader((xx, 0, v * h), (0.95, 1.7, 0.3), 'graphit', 0.08, **G)
    # Griffe zu den Haenden, Schulterauflage, Zieloptik
    quader((5.4, -1.0, -1.7), (1.5, 0.6, 1.3), 'graphit', 0.14, **G)
    quader((5.5, -1.3, -2.8), (0.8, 0.62, 2.1), 'gummi', 0.16, **G)
    quader((11.8, 1.1, -1.35), (1.4, 1.5, 0.5), 'graphit', 0.12, **G)
    quader((11.9, 1.85, -2.1), (0.8, 0.62, 1.9), 'gummi', 0.16, **G)
    quader((-0.6, 0, -1.75), (3.2, 2.2, 0.6), 'gummi', 0.2, **G)
    quader((2.6, 0.3, 1.95), (3.2, 0.7, 0.45), 'graphit', 0.08, **G)
    zug([((1.0, 0.3, 2.7), 0.5, 0.45), ((3.9, 0.3, 2.7), 0.5, 0.45), ((4.3, 0.3, 2.7), 0.6, 0.55), ((4.9, 0.3, 2.7), 0.6, 0.55)], 'hell', seiten=8, eck=0.6, quer=(0, 1, 0), **G)
    drehteil([(0.40, 0), (0, 0.08)], 'licht', wo=o @ auf((4.9, 0.3, 2.7), (1, 0, 0)), seiten=8, zu=False, schicht='licht', knochen=g)
    zug([((-2.4, -1.3, -0.5), 0.2, 0.2), ((0.6, -1.75, -1.0), 0.2, 0.2), ((4.6, -1.2, -0.6), 0.2, 0.2)], 'kupfer', seiten=6, **G)
    S = mal(g)
    for v in (1, -1):
        for u in (-0.9, 3.2):
            for z in (0.95, -0.75):
                S.bolzen(o @ auf((u, v * 1.42, z), (0, v, 0)), 0.18)
        S.gitter(o @ auf((-4.6, v * 1.25, -0.4), (0, v, 0)), 2.6, 1.0, 6, 'graphit', tief=0.12)
        for u in range(5):
            S.bolzen(o @ auf((5.8 + u * 2.3, v * 0.87, 0.75), (0, v, 0)), 0.13)
    S.kasten(o @ hin(1.4, 0, 1.75), (4.0, 0.12, 0.1), 'schwarz')
    S.fertig()


def titan(F):
    for v in (1, -1):
        bein(F, v)
        arm(F, v)
    rumpf(F)
    kopf(F)
    kanone(F)
    s.blitz(F, 7.5, 5.4)


if __name__ == '__main__':
    F = s.Figur('NITHNT_SKL', 2)
    s.haupt('JGMTIT', F, titan, 'NITHNT', [('STA', 5, 35, 14), ('STA', 5, 205, 18), ('STA', 5, -50, 12), ('RNA', 10, 60, 12), ('ATA', 5, 20, 14), ('PHG', 20, 30, 10)], hoehe=15.0, abstand=80)
