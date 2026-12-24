"""Cyborg-Trooper von General Mercer: Vollpanzer ueber gummiertem Unteranzug, Leuchtvisier, Energiepack, Pulsgewehr.

  blender -b --factory-startup -P cyborg.py -- <Ordner> [groesse] [proben] [schaubild.png]      Modell JGMCYB auf dem Skelett JGMCYB_SKL (skelett.py)
  mit CYBORG_FAHNE=1: JGMCYBF auf JGMCYBF_SKL, dazu Mast und Fahne aus der Spieldatei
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


def bein(F, v):
    n = 'L' if v > 0 else 'R'
    O, U, B = 'OBEIN_' + n, 'UBEIN_' + n, 'FUSS_' + n
    M, l = F.bein(O, U)
    # Oberschenkel: Unteranzug, Vorderplatte, Aussenplatte
    kugelgelenk(F.H[O], 1.45, O, art='gummi')
    huelle(M, [(0.4, 1.35, 1.45), (2.4, 1.50, 1.60), (5.0, 1.25, 1.30), (l - 0.3, 1.0, 1.02)], 'gummi', O, 12, 0.95)
    T = [(1.3, 1.52, 1.78), (2.0, 1.78, 1.98), (3.8, 1.72, 1.92), (5.7, 1.42, 1.62), (6.3, 1.22, 1.45)]
    schale(M, T, -72, 72, 'weiss', O)
    A = [(0.2, 1.95, 1.2), (1.0, 2.22, 1.5), (3.2, 2.10, 1.45), (4.6, 1.80, 1.2)]
    schale(M, A, v * 58, v * 128, 'team', O, 0.3, 6)
    S = mal(O)
    for q in (-46, 46):
        for t in (1.9, 5.6):
            S.bolzen(ueber(M, T, t, q), 0.13)
    linie(S, M, [(2.6, -1.45, 1.42), (3.0, -0.7, 1.93), (3.0, 0.7, 1.93), (2.6, 1.45, 1.42)], 0.06)
    S.gitter(ueber(M, T, 4.6, 0, -0.06), 1.1, 0.9, 4, 'graphit', tief=0.12)
    S.fertig()
    # Knie: Kugelgelenk mit Schale, Kolben hinten
    K, m = F.bein(U, B)
    kugelgelenk(F.H[U], 1.18, U)
    schale(K, [(-1.25, 0.72, 1.28), (-0.75, 1.10, 1.62), (0.35, 1.16, 1.66), (1.05, 0.80, 1.42)], -70, 70, 'hell', U, 0.26, 6)
    # Unterschenkel: geschlossene Beinschiene, unten ausgestellt
    huelle(K, [(0.5, 0.86, 0.90), (3.0, 0.92, 0.96), (m - 0.3, 0.66, 0.70)], 'gummi', U, 10, 1.0)
    G = [(1.15, 1.22, 1.42, 0.0), (1.8, 1.42, 1.60, -0.05), (3.0, 1.38, 1.55, -0.1), (4.5, 1.12, 1.25, 0.0), (5.5, 1.22, 1.38, 0.05)]
    schale(K, G, -128, 128, 'weiss', U, 0.26, 12)
    schale(K, [(1.7, 0.72, 1.82, 0.0), (2.2, 0.80, 1.90, -0.03), (4.4, 0.52, 1.52, 0.0), (5.2, 0.40, 1.44, 0.05)], -62, 62, 'hell', U, 0.3, 4)
    for q in (0.42, -0.42):
        s.zug([((1.4, q, -1.45), 0.22, 0.22), ((3.4, q, -1.35), 0.22, 0.22), ((3.5, q, -1.33), 0.11, 0.11), ((5.6, q, -0.75), 0.11, 0.11)], 'stahl', seiten=6, quer=(0, 1, 0), wo=K, knochen=U)
    quader((2.6, v * 1.42, 0.0), (1.5, 0.12, 0.34), 'licht', 0, wo=K, schicht='licht', knochen=U)
    S = mal(U)
    for q in (-100, -64, 64, 100):
        for t in (1.7, 5.0):
            S.bolzen(ueber(K, G, t, q), 0.12)
    linie(S, K, [(4.0, -1.24, 0.3), (4.0, 0, 1.40), (4.0, 1.24, 0.3)], 0.05)
    S.fertig()
    # Stiefel, am Boden ausgerichtet
    kugelgelenk(F.H[B], 0.72, B)
    x, y, _ = F.H[B]
    W = Matrix.Translation((x, y, -0.12))
    zug([((-1.55, 0, 0.62), 0.78, 0.52), ((-1.2, 0, 0.78), 0.92, 0.72), ((0.6, 0, 0.80), 0.98, 0.74), ((2.0, 0, 0.62), 1.02, 0.56), ((3.3, 0, 0.46), 0.90, 0.40), ((3.75, 0, 0.36), 0.62, 0.26)], 'graphit', seiten=12, eck=0.55, quer=(0, 1, 0), wo=W, knochen=B)
    zug([((-1.35, 0, 1.55), 0.72, 0.55), ((-0.2, 0, 1.70), 0.86, 0.72), ((0.9, 0, 1.42), 0.86, 0.50), ((2.3, 0, 0.98), 0.80, 0.34), ((3.0, 0, 0.70), 0.62, 0.22)], 'weiss', seiten=10, eck=0.6, quer=(0, 1, 0), wo=W, knochen=B)
    quader((0.9, 0, 0.12), (4.9, 2.0, 0.24), 'gummi', 0.06, wo=W, knochen=B)
    S = mal(B)
    for q in (0.9, 1.45, 2.0):                                    # Schnuerung wird bei Mercer zum Spannriegel
        S.kasten(W @ hin(q, 0, 1.98 - (q - 0.9) * 0.50, kipp=26), (0.16, 1.7, 0.16), 'schwarz')
        S.kasten(W @ hin(q + 0.2, 0, 1.94 - (q - 0.9) * 0.50, kipp=26), (0.08, 1.2, 0.18), 'stahl')
    for q in (1, -1):
        for u in range(9):                                         # Profil der Sohle
            S.kasten(W @ hin(-1.3 + u * 0.55, q * 0.98, 0.35), (0.16, 0.5, 0.36), 'schwarz')
    linie(S, W, [(2.55, -0.95, 0.75), (2.55, 0, 1.02), (2.55, 0.95, 0.75)], 0.07)
    S.fertig()


def arm(F, v):
    n = 'L' if v > 0 else 'R'
    O, U, B = 'OARM_' + n, 'UARM_' + n, 'HAND_' + n
    M, l = F.arm(O, U)
    vorn = -v                                                      # Vorzeichen von y, das nach vorn zeigt
    kugelgelenk(F.H[O], 1.28, O, quer=(1, 0, 0), art='gummi')
    huelle(M, [(0.3, 0.98, 0.98), (2.4, 1.00, 1.02), (l - 0.3, 0.76, 0.78)], 'gummi', O, 10, 0.95)
    # Schulterpanzer aus zwei uebereinanderliegenden Schalen
    P = [(-1.45, 1.25, 0.95, 0.55), (-0.95, 1.95, 1.62, 0.45), (0.4, 2.25, 1.98, 0.30), (1.7, 2.12, 1.86, 0.15), (2.15, 1.92, 1.66, 0.1)]
    schale(M, P, -98, 98, 'weiss', O, 0.32, 10)
    schale(M, [(1.7, 1.72, 1.50, 0.1), (2.3, 1.80, 1.58, 0.05), (3.3, 1.52, 1.36, 0.0)], -88, 88, 'hell', O, 0.26, 8)
    schale(M, [(-0.75, 1.98, 1.84, 0.48), (-0.45, 2.16, 2.02, 0.44), (1.0, 2.30, 2.12, 0.28), (1.3, 2.22, 2.02, 0.22)], -46, 46, 'team', O, 0.3, 6)
    S = mal(O)
    for q in (-72, 72):
        for t in (-0.5, 1.4):
            S.bolzen(ueber(M, P, t, q), 0.14)
    linie(S, M, [ueber(Matrix(), P, 1.55, q).translation for q in range(-90, 91, 15)], 0.05)
    S.fertig()
    if v < 0:
        schrift('07', ueber(M, P, 0.3, 0, -0.1) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), 1.5, 'weiss', O, team=True)
    # Ellenbogen und Unterarm
    K, m = F.arm(U, B)
    kugelgelenk(F.H[U], 0.92, U, quer=(0, 0, 1))
    schale(K, [(-0.85, 0.62, 0.95), (-0.45, 0.88, 1.20), (0.35, 0.92, 1.22), (0.8, 0.70, 1.08)], 180 - 62, 180 + 62, 'hell', U, 0.24, 6)
    E = [(0.30, 0.98, 1.02), (0.75, 1.22, 1.26), (1.7, 1.18, 1.20), (m - 0.05, 0.86, 0.86)]
    huelle(K, E, 'weiss', U, 12, 0.72)
    quader((1.35, 0, 1.18), (1.7, 0.92, 0.42), 'graphit', 0.12, wo=K, knochen=U)
    quader((1.30, 0, 1.42), (1.0, 0.40, 0.08), 'licht', 0, wo=K, schicht='licht', knochen=U)
    drehteil([(0.70, 0), (0.94, 0.05), (0.94, 0.30), (0.72, 0.36)], 'graphit', wo=K @ Matrix.Translation((m - 0.15, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'), seiten=12, knochen=U)
    S = mal(U)
    for q in (-90, 90):
        for t in (0.8, 1.9):
            S.bolzen(ueber(K, E, t, q, eck=0.72), 0.12)
    S.fertig()
    H = K.copy()
    H.translation = F.H[B]
    s.faust(F, n, B, H @ hin(0.05), 'graphit', 1.0)
    return vorn


def rumpf(F):
    """Becken, Faltenbalg, Brustpanzer, Energiepack."""
    b, r = F.H['BECKEN'], F.H['BRUST']
    HO = Matrix(((0, 0, 1, b.x), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))    # lokal x = Welt-Hoehe, lokal z = Welt-vorn; y bleibt links
    P = dict(knochen='BECKEN')
    huelle(HO, [(13.6, 1.0, 1.0, 0.1), (14.4, 2.1, 1.55, 0.05), (15.6, 2.35, 1.62, 0.0), (16.5, 2.05, 1.45, 0.0)], 'gummi', 'BECKEN', 14, 0.8)
    schale(HO, [(15.5, 2.55, 1.86), (15.75, 2.68, 1.98), (16.55, 2.62, 1.92), (16.75, 2.46, 1.76)], -180, 180, 'graphit', 'BECKEN', 0.26, 18, 0.8)
    schale(HO, [(13.0, 0.55, 1.35, 0.25), (13.5, 0.85, 1.62, 0.2), (15.2, 1.35, 1.90, 0.1), (15.6, 1.35, 1.92, 0.1)], -58, 58, 'weiss', 'BECKEN', 0.28, 6)
    schale(HO, [(13.5, 1.3, 1.45, 0.05), (14.2, 1.75, 1.72, 0.0), (15.5, 2.1, 1.88, 0.0)], 130, 230, 'weiss', 'BECKEN', 0.26, 8)
    for v in (1, -1):
        schale(HO, [(13.6, 2.35, 1.1), (14.0, 2.62, 1.35), (15.4, 2.75, 1.5), (15.7, 2.68, 1.5)], v * 58, v * 124, 'hell', 'BECKEN', 0.26, 6)
        quader((b.x + 1.65, v * 1.45, 16.2), (0.75, 0.85, 1.05), 'plane', 0.14, **P)          # Taschen
        quader((b.x + 0.2, v * 2.75, 16.2), (1.3, 0.62, 1.15), 'graphit', 0.14, **P)
        quader((b.x - 1.6, v * 1.5, 16.2), (0.7, 1.1, 1.0), 'plane', 0.14, **P)
    quader((b.x + 2.0, 0, 16.2), (0.35, 1.1, 0.8), 'stahl', 0.1, **P)
    quader((b.x + 2.2, 0, 16.2), (0.1, 0.5, 0.4), 'licht', 0, schicht='licht', **P)
    S = mal('BECKEN')
    for v in (1, -1):
        S.kasten(hin(b.x + 2.05, v * 1.45, 16.4), (0.1, 0.7, 0.12), 'schwarz')
        S.bolzen(hin(b.x + 2.03, v * 1.45, 16.1, kipp=90), 0.12)
    S.fertig()
    # Bauch: Faltenbalg, halb am Becken, halb an der Brust, dazu Bauchplatten
    x = r.x
    HB = Matrix(((0, 0, 1, x), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))
    rippen(HB, 16.3, 18.6, 2.0, 1.48, 4, 'BAUCH' if 'SPINE1' not in F.G[F.nr['BAUCH']][0].upper() else 'BECKEN', seiten=14)
    rippen(HB, 17.6, 19.4, 1.94, 1.44, 3, 'BRUST', seiten=14)
    R = dict(knochen='BRUST')
    # Brustkorb und Platten
    huelle(HB, [(18.6, 2.1, 1.5), (19.6, 2.55, 1.75), (21.4, 2.95, 1.85), (22.6, 2.75, 1.65), (23.3, 1.7, 1.2)], 'graphit', 'BRUST', 16, 0.75)
    for v in (1, -1):
        B = [(19.0, 1.95, 1.75, 0.0), (19.6, 2.45, 2.15, 0.05), (21.2, 2.90, 2.55, 0.05), (22.3, 2.75, 2.30, 0.0), (22.9, 2.35, 1.80, 0.0)]
        schale(HB, B, *sorted((v * 6, v * 82)), 'weiss', 'BRUST', 0.34, 8, 0.75)
        schale(HB, [(18.2, 2.05, 1.62), (18.6, 2.28, 1.86), (19.3, 2.40, 1.98)], *sorted((v * 14, v * 74)), 'hell', 'BRUST', 0.26, 6, 0.75)
        schale(HB, [(19.0, 2.4, 1.7), (21.4, 2.92, 2.02), (22.7, 2.5, 1.75)], *sorted((v * 98, v * 168)), 'weiss', 'BRUST', 0.3, 7, 0.75)
        S = mal('BRUST')
        for t, q in ((19.8, 24), (19.8, 66), (22.0, 24), (22.0, 66)):
            S.bolzen(ueber(HB, B, t, v * q, eck=0.75), 0.15)
        for t in (20.2, 20.6, 21.0):
            S.kasten(ueber(HB, B, t, v * 52, 0.02, 0.75), (0.14, 1.0, 0.08), 'schwarz')
        S.fertig()
        # Kragen und Schultergurte
        zug([((x + 1.75, v * 1.5, 22.7), 0.42, 0.16), ((x + 0.6, v * 1.65, 23.75), 0.46, 0.16), ((x - 1.2, v * 1.6, 23.45), 0.46, 0.16), ((x - 2.0, v * 1.5, 22.4), 0.42, 0.16)], 'plane', seiten=8, eck=0.5, quer=(0, 1, 0), **R)
        # Kabel vom Pack zur Brust
        zug([((x - 2.1, v * 2.2, 20.2), 0.2, 0.2), ((x - 0.6, v * 2.95, 19.6), 0.2, 0.2), ((x + 1.2, v * 2.55, 19.4), 0.2, 0.2), ((x + 2.05, v * 1.5, 19.7), 0.2, 0.2)], 'gummi', seiten=6, **R)
    B = [(19.2, 1.0, 1.9), (19.8, 1.2, 2.3), (21.4, 1.3, 2.72), (22.4, 1.1, 2.42)]
    schale(HB, B, -62, 62, 'team', 'BRUST', 0.3, 4, 0.8)
    K = auf((x + 2.78, 0, 21.0), (1, 0, 0), (0, 0, 1))              # leuchtender Kern
    drehteil([(0.66, -0.2), (0.70, 0.12), (0.58, 0.24), (0.46, 0.24), (0.42, 0.05)], 'graphit', wo=K, seiten=6, zu=False, **R)
    drehteil([(0.46, 0.05), (0.30, 0.16), (0, 0.2)], 'licht', wo=K, seiten=6, zu=False, schicht='licht', **R)
    drehteil([(1.75, 23.0), (1.85, 23.3), (1.55, 23.9), (1.25, 23.9)], 'hell', wo=Matrix.Translation((x - 0.15, 0, 0)), seiten=16, zu=False, **R)
    # Energiepack
    quader((x - 2.6, 0, 21.0), (1.5, 3.7, 3.7), 'graphit', 0.3, **R)
    quader((x - 3.35, 0, 21.2), (0.9, 1.5, 3.4), 'weiss', 0.22, **R)
    for v in (1, -1):
        drehteil([(0, 18.9), (0.5, 18.95), (0.62, 19.2), (0.62, 19.75), (0.52, 19.85), (0.52, 21.9), (0.62, 22.0), (0.62, 22.6), (0.45, 22.95), (0, 22.95)], 'stahl', wo=Matrix.Translation((x - 3.35, v * 1.32, 0)), seiten=12, zu=False, **R)
        quader((x - 3.93, v * 1.32, 20.9), (0.1, 0.34, 1.7), 'licht', 0, schicht='licht', **R)
    zug([((x - 3.0, 1.5, 22.8), 0.10, 0.10), ((x - 3.15, 1.55, 25.2), 0.06, 0.06), ((x - 3.6, 1.6, 27.6), 0.035, 0.035)], 'graphit', seiten=5, **R)
    S = mal('BRUST')
    S.gitter(auf((x - 3.8, 0, 21.9), (-1, 0, 0), (0, 1, 0)), 0.95, 1.1, 5, 'graphit', tief=0.12)
    for z in (19.9, 20.4):
        S.kasten(hin(x - 3.82, 0, z), (0.1, 1.1, 0.14), 'schwarz')
    S.fertig()
    schrift('MERCER', auf((x - 3.8, 0, 20.85), (-1, 0, 0), (0, -1, 0)), 0.34, 'schwarz', 'BRUST')


def kopf(F):
    c = F.H['KOPF']
    x = c.x + 0.45
    K = dict(knochen='KOPF')
    H = Matrix(((0, 0, 1, x), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))
    rippen(H, 23.2, 25.0, 1.02, 1.02, 3, 'KOPF', mz=-0.35)
    # Gesichtsmaske, Helmschale, Kamm
    huelle(H, [(24.35, 0.75, 1.0, 0.25), (24.9, 1.15, 1.45, 0.15), (26.2, 1.42, 1.72, 0.0), (27.6, 1.40, 1.70, -0.05), (28.5, 1.05, 1.30, -0.15), (28.9, 0.5, 0.7, -0.2)], 'graphit', 'KOPF', 16, 0.85)
    Z = [(26.9, 1.62, 1.98, -0.02), (27.4, 1.68, 2.04, -0.05), (28.2, 1.42, 1.76, -0.1), (28.85, 0.92, 1.18, -0.15), (29.12, 0.3, 0.45, -0.2)]
    schale(H, Z, -180, 180, 'weiss', 'KOPF', 0.24, 18, 0.88)
    schale(H, [(25.0, 1.45, 1.75, -0.02), (25.6, 1.62, 1.98, -0.02), (27.0, 1.64, 2.0, -0.02)], 68, 292, 'weiss', 'KOPF', 0.24, 14, 0.88)
    for v in (1, -1):                                              # Wangen
        schale(H, [(24.5, 0.95, 1.42, 0.12, 0, 12, 64), (25.0, 1.32, 1.80, 0.05, 0, 12, 70), (25.9, 1.58, 2.02, 0.0, 0, 26, 74)] if v > 0 else [(24.5, 0.95, 1.42, 0.12, 0, -64, -12), (25.0, 1.32, 1.80, 0.05, 0, -70, -12), (25.9, 1.58, 2.02, 0.0, 0, -74, -26)], 0, 0, 'weiss', 'KOPF', 0.24, 5, 0.88)
        E = auf((x - 0.25, v * 1.55, 26.5), (0, v, 0), (0, 0, 1))
        drehteil([(0.62, -0.1), (0.66, 0.22), (0.50, 0.34), (0.34, 0.34), (0.30, 0.22), (0, 0.22)], 'graphit', wo=E, seiten=12, zu=False, **K)
        zug([((x + 1.45, v * 0.62, 24.8), 0.22, 0.22), ((x + 1.62, v * 0.66, 25.1), 0.24, 0.24)], 'stahl', seiten=8, **K)      # Atemfilter
    schale(H, [(26.05, 1.52, 1.90, 0.0), (26.25, 1.60, 1.98, 0.0), (26.72, 1.60, 1.98, 0.0), (26.85, 1.54, 1.92, 0.0)], -66, 66, 'licht', 'KOPF', 0.2, 10, 0.88, schicht='licht', fase=0)
    zug([((x + 1.75, 0, 27.55), 0.20, 0.16), ((x + 1.2, 0, 28.7), 0.22, 0.20), ((x - 0.2, 0, 29.22), 0.22, 0.20), ((x - 1.5, 0, 28.7), 0.22, 0.20), ((x - 2.05, 0, 27.3), 0.18, 0.16)], 'team', seiten=6, eck=0.6, quer=(0, 1, 0), **K)
    quader((x + 0.7, 1.72, 28.0), (1.3, 0.45, 0.5), 'graphit', 0.1, **K)     # Helmkamera
    drehteil([(0.17, 0), (0.17, 0.12), (0, 0.13)], 'licht', wo=auf((x + 1.36, 1.72, 28.0), (1, 0, 0)), seiten=8, zu=False, schicht='licht', **K)
    S = mal('KOPF')
    for q in (-120, -60, 60, 120):
        S.bolzen(ueber(H, Z, 27.3, q), 0.11)
    for v in (1, -1):
        linie(S, H, [ueber(Matrix(), Z, t, v * 34).translation for t in (27.0, 27.4, 27.8, 28.2, 28.7)], 0.05)
    S.fertig()


def pulsgewehr(F):
    """Knochen GEWEHR: +x Lauf, +z oben; rechte Hand bei (-1.3, -0.4, -1.4), linke bei (5.9, 1.5, -1.0), Muendung bei 14.4."""
    M = F.lage('GEWEHR')
    g, G = 'GEWEHR', dict(knochen='GEWEHR', wo=M)
    o = M @ Matrix.Translation((0, 0.35, 0.1))
    G['wo'] = o
    zug([((-4.9, 0, -0.25), 0.34, 0.85), ((-4.6, 0, -0.2), 0.42, 0.95), ((-2.6, 0, 0.0), 0.40, 0.62), ((-2.2, 0, 0.0), 0.36, 0.5)], 'graphit', seiten=8, eck=0.5, quer=(0, 1, 0), **G)
    quader((-5.05, 0, -0.25), (0.25, 0.72, 1.9), 'gummi', 0.08, **G)
    zug([((-2.6, 0, 0.05), 0.46, 0.66), ((-1.8, 0, 0.1), 0.58, 0.86), ((3.0, 0, 0.1), 0.58, 0.86), ((3.7, 0, 0.12), 0.50, 0.66)], 'weiss', seiten=8, eck=0.5, quer=(0, 1, 0), **G)
    quader((-1.25, -0.25, -1.35), (0.75, 0.55, 1.7), 'gummi', 0.14, knochen=g, wo=o @ hin(-0.1, 0, 0, kipp=14))         # Griff
    quader((1.3, 0, -1.35), (1.35, 0.62, 1.9), 'graphit', 0.14, knochen=g, wo=o @ hin(kipp=-8))                              # Energiezelle
    quader((1.55, 0, -1.55), (0.9, 0.68, 0.5), 'licht', 0, schicht='licht', knochen=g, wo=o @ hin(kipp=-8))
    zug([((3.6, 0, 0.12), 0.52, 0.56), ((4.0, 0, 0.12), 0.62, 0.66), ((8.6, 0, 0.12), 0.56, 0.60), ((9.0, 0, 0.12), 0.42, 0.46)], 'hell', seiten=8, eck=0.6, quer=(0, 1, 0), **G)
    quader((6.0, 0.1, -0.75), (2.6, 0.72, 0.55), 'gummi', 0.14, **G)
    X = o @ Matrix.Translation((8.8, 0, 0.12)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    drehteil([(0.24, 0), (0.24, 4.5), (0.34, 4.55), (0.40, 4.7), (0.40, 5.5), (0.32, 5.6), (0.20, 5.6), (0.18, 5.2)], 'stahl', wo=X, seiten=10, zu=False, knochen=g)
    for i in range(4):                                             # Beschleunigerspulen, dazwischen leuchtet das Rohr
        drehteil([(0.26, 0.5 + i * 0.95), (0.52, 0.55 + i * 0.95), (0.52, 0.95 + i * 0.95), (0.26, 1.0 + i * 0.95)], 'graphit', wo=X, seiten=10, zu=False, knochen=g)
        drehteil([(0.31, 1.02 + i * 0.95), (0.31, 1.42 + i * 0.95)], 'licht', wo=X, seiten=8, zu=False, schicht='licht', knochen=g)
    # Zieloptik auf Schiene
    quader((1.2, 0, 1.02), (4.0, 0.42, 0.22), 'graphit', 0.05, **G)
    drehteil([(0, 0), (0.34, 0.02), (0.36, 0.5), (0.26, 0.8), (0.26, 1.7), (0.40, 2.0), (0.40, 2.7), (0.30, 2.72), (0.28, 2.5)], 'graphit', wo=o @ Matrix.Translation((-0.2, 0, 1.55)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'), seiten=10, zu=False, knochen=g)
    drehteil([(0.30, 2.55), (0, 2.6)], 'licht', wo=o @ Matrix.Translation((-0.2, 0, 1.55)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'), seiten=8, zu=False, schicht='licht', knochen=g)
    quader((2.2, 0.60, 0.25), (1.9, 0.10, 0.55), 'team', 0.03, **G)
    quader((2.2, -0.60, 0.25), (1.9, 0.10, 0.55), 'team', 0.03, **G)
    zug([((-1.9, 0.5, -0.5), 0.12, 0.12), ((0.8, 0.85, -0.9), 0.12, 0.12), ((3.8, 0.7, -0.5), 0.12, 0.12)], 'kupfer', seiten=6, **G)
    S = mal(g)
    for v in (1, -1):
        for u in (-1.5, 0.6, 3.0):
            S.bolzen(o @ auf((u, v * 0.57, 0.45), (0, v, 0)), 0.11)
        S.gitter(o @ auf((-0.4, v * 0.57, 0.1), (0, v, 0)), 1.2, 0.55, 4, 'graphit', tief=0.08)
        for u in range(6):
            S.kasten(o @ hin(4.6 + u * 0.65, v * 0.60, 0.15), (0.2, 0.1, 0.62), 'schwarz')
    S.fertig()


def cyborg(F):
    for v in (1, -1):
        bein(F, v)
        arm(F, v)
    rumpf(F)
    kopf(F)
    pulsgewehr(F)
    if not os.environ.get('CYBORG_FAHNE'):   # beim Hissen schiesst er nicht, und ohne Knochen MUZZLEFX01 leuchtete es dauernd
        s.blitz(F, 6.5, 4.4)


if __name__ == '__main__':
    fahne = os.environ.get('CYBORG_FAHNE')
    vorlage, kurz, skl = ('AIRngr_F', 'JGMCYBF', ('FDP1', 'FDP2')) if fahne else ('AIRngr', 'JGMCYB', ('STA', 'RNA', 'ATA', 'ATBA', 'DTA', 'IDA'))
    G, _ = s.skelett.vervollstaendigt(vorlage, s.skelett.bewegungen(vorlage), kurz, sys.argv[sys.argv.index('--') + 1], skl)
    F = s.Figur(kurz + '_SKL', 2, G)
    mast = [(q, 'AIRNGR_F_SKN.' + G[q][0]) for q in range(22, 29)] if fahne else []
    s.haupt(kurz, F, cyborg, vorlage, [('FDP1', 40, 30), ('FDP2', 60, 30)] if fahne else [(None, 0, 30, 10), ('STA', 5, 35, 14), ('STA', 5, 200, 20), ('RNA', 10, 60, 12), ('ATA', 2, 30, 14), ('IDA', 150, 0, 10)], dazu=mast)
