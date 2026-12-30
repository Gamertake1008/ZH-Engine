"""Soldaten von Genesis: Waerter (JGNWAE) und Betaeuber (JGNBET) auf dem Ranger-Skelett mit Knien und Ellenbogen (JGNMEN_SKL).

  blender -b --factory-startup -P menschen.py -- <Ordner> [groesse] [proben] [schaubild.png]
  WER=waerter|betaeuber; mit FAHNE=1 der Waerter beim Hissen (JGNWAEF auf JGNMENF_SKL)
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mercer'))
import soldat as s  # noqa: E402
import baukasten as k  # noqa: E402
from baukasten import Matrix, Vector, drehteil, kugel, quader, zug  # noqa: E402
from detail import auf, hin  # noqa: E402
from soldat import huelle, linie, mal, schale, ueber  # noqa: E402

k.FAHRZEUGFARBEN.update(tuch=(0.118, 0.128, 0.092), tuch2=(0.205, 0.165, 0.105), leder=(0.150, 0.082, 0.040), haut=(0.44, 0.27, 0.18), polster=(0.235, 0.215, 0.165), netz=(0.075, 0.085, 0.055))
k.WEICH.update(tuch=.75, tuch2=.75, leder=.45, haut=.12, polster=.5, netz=.8)


def achse(x):
    """lokal x = Welt-Hoehe, z = Welt-vorn, y = links"""
    return Matrix(((0, 0, 1, x), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))


def bein(F, v, stoff, schiene):
    n = 'L' if v > 0 else 'R'
    O, U, B = 'OBEIN_' + n, 'UBEIN_' + n, 'FUSS_' + n
    M, l = F.bein(O, U)
    kugel(F.H[O], 1.50, stoff, 14, 9, knochen=O)
    huelle(M, [(0.1, 1.42, 1.52), (1.6, 1.58, 1.70), (3.6, 1.48, 1.58), (5.4, 1.26, 1.36), (l, 1.12, 1.18)], stoff, O, 14, 1.0)
    quader((3.0, v * 1.55, -0.1), (2.3, 0.55, 1.7), stoff, 0.18, wo=M, knochen=O)                      # Beintasche
    quader((2.0, v * 1.62, -0.1), (0.55, 0.60, 1.8), stoff, 0.12, wo=M, knochen=O)
    K, m = F.bein(U, B)
    kugel(F.H[U], 1.17, stoff, 12, 8, knochen=U)
    huelle(K, [(0.0, 1.12, 1.18), (1.4, 1.18, 1.30, -0.10), (3.0, 1.12, 1.24, -0.12), (4.3, 1.02, 1.08), (m - 0.9, 0.92, 0.96)], stoff, U, 14, 1.0)
    huelle(K, [(m - 2.3, 1.02, 1.08), (m - 2.1, 1.10, 1.16), (m - 0.6, 0.98, 1.06), (m + 0.1, 0.90, 0.98)], 'leder', U, 12, 1.0)     # Stiefelschaft
    if schiene:                                                                                        # Bissschutz: Schienen und Knieschale
        schale(K, [(-1.0, 0.8, 1.25), (-0.5, 1.12, 1.56), (0.5, 1.16, 1.60), (1.0, 0.86, 1.40)], -66, 66, 'graphit', U, 0.24, 6)
        G = [(1.3, 1.22, 1.46), (1.9, 1.36, 1.60, -0.02), (3.4, 1.28, 1.50, -0.02), (4.6, 1.14, 1.32)]
        schale(K, G, -78, 78, 'graphit', U, 0.24, 8)
        S = mal(U)
        for t in (2.0, 4.1):
            linie(S, K, [ueber(Matrix(), G, t, q).translation for q in range(-78, 79, 13)], 0.07)
        S.fertig()
        for t in (2.2, 4.0):
            schale(K, [(t - 0.22, 1.24, 1.34, -0.1), (t + 0.22, 1.24, 1.34, -0.1)], 78, 282, 'leder', U, 0.12, 8)
    else:
        schale(K, [(-0.8, 0.8, 1.20), (-0.4, 1.10, 1.46), (0.5, 1.12, 1.48), (0.9, 0.86, 1.34)], -60, 60, 'leder', U, 0.2, 6)
    x, y, _ = F.H[B]
    W = Matrix.Translation((x, y, -0.12))
    kugel(F.H[B], 0.92, 'leder', 10, 7, knochen=B)
    zug([((-1.35, 0, 0.62), 0.74, 0.50), ((-1.05, 0, 0.95), 0.90, 0.86), ((0.4, 0, 1.05), 0.94, 0.96), ((1.6, 0, 0.78), 0.98, 0.70), ((2.8, 0, 0.62), 0.92, 0.52), ((3.4, 0, 0.45), 0.60, 0.30)], 'leder', seiten=12, eck=0.8, quer=(0, 1, 0), wo=W, knochen=B)
    quader((0.9, 0, 0.13), (4.7, 1.95, 0.27), 'gummi', 0.08, wo=W, knochen=B)
    S = mal(B)
    for q in range(4):
        S.kasten(W @ hin(0.7 + q * 0.42, 0, 1.86 - q * 0.14, kipp=22), (0.10, 1.1, 0.12), 'schwarz')
    S.fertig()


def hand(F, n, M, art, art2):
    v = 1 if n == 'L' else -1
    kn = 'HAND_' + n
    zug([((-0.1, 0, 0), 0.46, 0.40), ((0.5, 0, 0.05), 0.60, 0.34), ((1.4, 0, 0.0), 0.62, 0.30)], art, seiten=10, eck=0.7, quer=(0, 1, 0), wo=M, knochen=kn)
    for i in range(4):
        y = (i - 1.5) * 0.29
        zug([((1.30, y, 0.02), 0.15, 0.16), ((1.85, y, -0.14), 0.15, 0.15), ((2.0, y, -0.55), 0.13, 0.14), ((1.70, y, -0.90), 0.11, 0.11)], art2, seiten=6, eck=0.8, quer=(0, 1, 0), wo=M, knochen=kn)
    zug([((0.45, -v * 0.50, -0.05), 0.18, 0.18), ((1.00, -v * 0.80, -0.30), 0.16, 0.16), ((1.45, -v * 0.60, -0.70), 0.12, 0.12)], art2, seiten=6, eck=0.8, quer=(0, 1, 0), wo=M, knochen=kn)


def arm(F, v, stoff, dick):
    """dick: Beissaermel, dick gepolstert und gesteppt"""
    n = 'L' if v > 0 else 'R'
    O, U, B = 'OARM_' + n, 'UARM_' + n, 'HAND_' + n
    M, l = F.arm(O, U)
    a = 1.24 if dick else 1.0
    kugel(F.H[O], 1.26 * a ** .5, stoff, 14, 9, knochen=O)
    huelle(M, [(0.0, 1.16, 1.22), (1.4, 1.10, 1.14), (l, 0.90 * a, 0.92 * a)], stoff, O, 12, 1.0)
    K, m = F.arm(U, B)
    st = 'polster' if dick else stoff
    kugel(F.H[U], 0.93 * a, st, 12, 8, knochen=U)
    if dick:
        bahn = []
        for i in range(4):                                                                              # Steppwuelste
            x0, d = m * i / 4, m / 4
            r = 1.28 - 0.06 * i
            bahn += [(x0 + 0.02, r * 0.84, r * 0.84), (x0 + d * 0.3, r, r), (x0 + d * 0.75, r, r)]
        huelle(K, [*bahn, (m, 0.95, 0.95)], st, U, 14, 1.0)
        for t in (0.55, m - 0.5):
            huelle(K, [(t - 0.16, 1.30, 1.30), (t + 0.16, 1.30, 1.30)], 'leder', U, 14, 1.0)
            quader((t, 0, 1.36), (0.42, 0.5, 0.14), 'stahl', 0.04, wo=K, knochen=U)
    else:
        huelle(K, [(0.0, 0.92, 0.94), (1.2, 0.94, 0.96), (m - 0.5, 0.74, 0.74)], st, U, 12, 1.0)
        huelle(K, [(m - 1.0, 0.82, 0.84), (m - 0.2, 0.80, 0.80), (m, 0.66, 0.66)], 'leder', U, 12, 1.0)
    H = K.copy()
    H.translation = F.H[B]
    hand(F, n, H @ hin(0.05), 'leder', 'leder')


def rumpf(F, stoff):
    b, r = F.H['BECKEN'], F.H['BRUST']
    HO, HB = achse(b.x), achse(r.x)
    huelle(HO, [(13.3, 0.9, 1.0, 0.0), (14.0, 2.05, 1.62, 0.0), (15.4, 2.42, 1.74, 0.0), (16.8, 2.20, 1.56, 0.0), (17.9, 2.05, 1.42, 0.0)], stoff, 'BECKEN', 16, 0.95)
    schale(HO, [(15.9, 2.50, 1.80), (16.1, 2.58, 1.88), (16.7, 2.50, 1.80)], -180, 180, 'leder', 'BECKEN', 0.18, 18, 0.95)            # Guertel
    quader((b.x + 1.98, 0, 16.3), (0.28, 0.9, 0.75), 'stahl', 0.06, knochen='BECKEN')
    huelle(HB, [(16.6, 2.05, 1.42), (18.0, 2.10, 1.48), (19.6, 2.45, 1.70), (21.4, 2.72, 1.78), (22.6, 2.45, 1.55), (23.3, 1.5, 1.1), (23.9, 0.95, 0.95)], stoff, 'BRUST', 16, 0.9)
    return HO, HB, b.x, r.x


def waerter(F):
    for v in (1, -1):
        bein(F, v, 'tuch', True)
        arm(F, v, 'tuch', v > 0)
        O = 'OARM_' + ('L' if v > 0 else 'R')
        M, _ = F.arm(O, 'UARM_' + O[-1])
        P = [(-1.25, 1.10, 0.90, 0.55), (-0.8, 1.72, 1.52, 0.45), (0.4, 1.95, 1.80, 0.30), (1.9, 1.72, 1.55, 0.15)]
        schale(M, P, -84, 84, 'team', O, 0.28, 8)
        schale(M, [(1.6, 1.62, 1.46, 0.1), (2.1, 1.66, 1.50, 0.08), (2.7, 1.50, 1.34, 0.0)], -76, 76, 'graphit', O, 0.22, 8)
        S = mal(O)
        for q in (-60, 60):
            for t in (-0.4, 1.3):
                S.bolzen(ueber(M, P, t, q), 0.14)
        S.fertig()
    HO, HB, bx, x = rumpf(F, 'tuch')
    R, P = dict(knochen='BRUST'), dict(knochen='BECKEN')
    # Weste: Brust- und Rueckenplatte, Bauchpolster, Seitenschnallen
    V = [(18.3, 1.95, 1.78), (19.0, 2.35, 2.12), (21.0, 2.62, 2.34), (22.3, 2.35, 2.12), (22.8, 1.9, 1.72)]
    schale(HB, V, -66, 66, 'graphit', 'BRUST', 0.32, 12, 0.85)
    schale(HB, V, 114, 246, 'graphit', 'BRUST', 0.32, 12, 0.85)
    schale(HB, [(20.2, 1.5, 2.38), (20.5, 1.7, 2.52), (21.9, 1.6, 2.44), (22.2, 1.4, 2.26)], -50, 50, 'team', 'BRUST', 0.22, 6, 0.85)
    schale(HB, [(20.2, 1.5, 2.38), (20.5, 1.7, 2.52), (21.9, 1.6, 2.44), (22.2, 1.4, 2.26)], 130, 230, 'team', 'BRUST', 0.22, 6, 0.85)
    for t in (16.9, 17.6, 18.3):
        huelle(HB if t > 17.2 else HO, [(t - 0.36, 2.10, 1.60), (t - 0.2, 2.28, 1.80), (t + 0.2, 2.28, 1.80), (t + 0.36, 2.10, 1.60)], 'polster', 'BRUST' if t > 17.2 else 'BECKEN', 16, 0.9)
    for v in (1, -1):
        zug([((x + 1.75, v * 1.35, 22.4), 0.42, 0.14), ((x + 0.6, v * 1.55, 23.35), 0.44, 0.14), ((x - 1.0, v * 1.5, 23.1), 0.44, 0.14), ((x - 1.75, v * 1.4, 22.2), 0.42, 0.14)], 'leder', seiten=8, eck=0.6, quer=(0, 1, 0), **R)
        for y in (0.55, 1.55):                                                                          # Magazintaschen
            quader((x + 2.42, v * y, 19.4), (0.62, 0.86, 1.5), 'polster', 0.14, **R)
            quader((x + 2.55, v * y, 20.0), (0.62, 0.90, 0.45), 'leder', 0.08, **R)
        quader((bx + 0.3, v * 2.75, 15.6), (1.3, 0.65, 1.6), 'polster', 0.16, **P)
    # Halskrause gegen Bisse
    drehteil([(1.55, 22.9), (1.75, 23.2), (1.62, 24.5), (1.38, 24.6)], 'leder', wo=Matrix.Translation((x - 0.05, 0, 0)), seiten=16, zu=False, **R)
    for i in range(10):
        w = math.tau * i / 10
        p = Vector((math.cos(w), math.sin(w), 0))
        drehteil([(0.17, 0), (0, 0.5)], 'stahl', wo=auf(Vector((x - 0.05, 0, 23.75)) + p * 1.66, p), seiten=6, zu=False, **R)
    # Ruecken: Tasche, Seilrolle, Fangstange
    quader((x - 2.65, 0, 20.6), (1.35, 3.0, 3.3), 'tuch2', 0.35, **R)
    quader((x - 2.85, 0, 22.0), (1.35, 3.1, 1.0), 'leder', 0.2, **R)
    W = auf((x - 3.6, 0.1, 20.4), (-1, 0, 0))
    for i, r in enumerate((1.02, 1.12, 1.04)):
        drehteil([(r - 0.18, i * 0.22), (r, i * 0.22 + 0.04), (r, i * 0.22 + 0.20), (r - 0.18, i * 0.22 + 0.24)], 'holz', wo=W, seiten=16, zu=False, **R)
    a, e = Vector((x - 2.9, -2.1, 16.4)), Vector((x - 3.1, -1.5, 27.6))
    k.walze(a, e, 0.13, 'stahl', seiten=8, **R)
    k.walze(a.lerp(e, 0.12), a.lerp(e, 0.34), 0.21, 'team', seiten=8, **R)
    k.schlauch([e, e + Vector((0, 0.65, 0.6)), e + Vector((0, 0.35, 1.7)), e + Vector((0, -0.5, 1.5)), e + Vector((0, -0.45, 0.5)), e], 0.07, 'gummi', seiten=5, **R)
    # Kopf: Schutzhelm mit Gittervisier, Atemmaske, Lampe
    c = F.H['KOPF']
    x = c.x + 0.35
    K, H = dict(knochen='KOPF'), achse(x)
    huelle(H, [(23.4, 0.85, 0.9, -0.2), (24.4, 0.95, 1.05, -0.05), (25.2, 1.18, 1.42, 0.05), (26.6, 1.34, 1.52, 0.0), (28.0, 1.1, 1.25, 0.0)], 'gummi', 'KOPF', 14, 1.0)
    Z = [(26.7, 1.72, 2.02, -0.05), (27.0, 1.70, 2.0, -0.05), (28.0, 1.46, 1.74, -0.1), (28.7, 0.98, 1.2, -0.1), (29.0, 0.35, 0.45, -0.1)]
    schale(H, Z, -180, 180, 'graphit', 'KOPF', 0.22, 18, 0.95)
    schale(H, [(25.0, 1.40, 1.55, -0.1), (25.8, 1.58, 1.80, -0.05), (26.75, 1.66, 1.94, -0.05)], 64, 296, 'graphit', 'KOPF', 0.2, 14, 0.95)
    schale(H, [(26.55, 1.80, 2.10, 0.0), (26.75, 1.86, 2.36, 0.05), (26.95, 1.78, 2.10, 0.0)], -74, 74, 'graphit', 'KOPF', 0.16, 10, 0.95)
    schale(H, [(25.65, 1.34, 1.66, 0.05), (25.8, 1.42, 1.78, 0.05), (26.35, 1.42, 1.78, 0.05), (26.5, 1.36, 1.68, 0.05)], -62, 62, 'licht', 'KOPF', 0.18, 10, 0.95, schicht='licht')
    zug([((x + 1.25, 0, 24.7), 0.75, 0.42), ((x + 1.75, 0, 25.0), 0.62, 0.40), ((x + 1.8, 0, 25.45), 0.42, 0.22)], 'graphit', seiten=10, eck=0.8, quer=(0, 1, 0), **K)
    for v in (1, -1):
        W = auf((x + 1.5, v * 0.75, 24.85), (0.75, v * 0.66, -0.1))
        drehteil([(0.42, 0), (0.46, 0.35), (0.38, 0.62), (0, 0.62)], 'stahl', wo=W, seiten=12, **K)
    schale(H, [(27.2, 0.42, 2.12, -0.05), (28.0, 0.42, 1.88, -0.1), (28.75, 0.34, 1.36, -0.1)], -60, 60, 'team', 'KOPF', 0.14, 3, 0.95)
    quader((x + 0.6, 1.72, 27.4), (1.3, 0.42, 0.5), 'graphit', 0.1, **K)
    drehteil([(0.19, 0), (0.19, 0.12), (0, 0.13)], 'licht', wo=auf((x + 1.27, 1.72, 27.4), (1, 0, 0)), seiten=8, zu=False, schicht='licht', **K)
    # Kurzes Sturmgewehr
    g = 'GEWEHR'
    o = F.lage(g) @ Matrix.Translation((0, 0.35, 0.1))
    G = dict(knochen=g, wo=o)
    zug([((-4.6, 0, -0.35), 0.30, 0.85), ((-4.3, 0, -0.3), 0.34, 0.90), ((-2.4, 0, 0.0), 0.32, 0.45)], 'gummi', seiten=8, eck=0.5, quer=(0, 1, 0), **G)
    quader((0.2, 0, 0.1), (5.2, 0.82, 1.15), 'graphit', 0.16, **G)
    quader((-1.35, -0.2, -1.25), (0.72, 0.52, 1.6), 'gummi', 0.14, knochen=g, wo=o @ hin(-0.1, 0, 0, kipp=14))
    quader((1.35, 0, -1.35), (0.95, 0.5, 2.0), 'stahl', 0.10, knochen=g, wo=o @ hin(kipp=-10))
    zug([((2.7, 0, 0.12), 0.46, 0.50), ((3.0, 0, 0.12), 0.56, 0.60), ((6.6, 0, 0.12), 0.52, 0.56), ((6.9, 0, 0.12), 0.34, 0.38)], 'polster', seiten=8, eck=0.7, quer=(0, 1, 0), **G)
    X = o @ Matrix.Translation((6.8, 0, 0.16)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    drehteil([(0.20, 0), (0.20, 3.0), (0.32, 3.05), (0.32, 4.2), (0.18, 4.25), (0.14, 3.9)], 'stahl', wo=X, seiten=10, zu=False, knochen=g)
    quader((0.4, 0, 0.95), (2.2, 0.42, 0.55), 'graphit', 0.10, **G)
    drehteil([(0.22, 0), (0, 0.02)], 'licht', wo=o @ auf((1.52, 0, 0.98), (1, 0, 0)), seiten=8, zu=False, schicht='licht', knochen=g)
    quader((4.8, 0, -0.62), (1.8, 0.42, 0.42), 'graphit', 0.08, **G)
    for v in (1, -1):
        quader((-0.2, v * 0.44, 0.15), (1.9, 0.08, 0.5), 'team', 0.02, **G)


def betaeuber(F):
    for v in (1, -1):
        bein(F, v, 'tuch2', False)
        arm(F, v, 'tuch', False)
    HO, HB, bx, x = rumpf(F, 'tuch')
    R, P = dict(knochen='BRUST'), dict(knochen='BECKEN')
    # offene Weste, Patronengurt mit Betaeubungspfeilen, Umhang aus Tarnnetz
    schale(HB, [(17.4, 2.30, 1.70), (18.4, 2.38, 1.82), (20.0, 2.66, 1.98), (21.6, 2.86, 2.02), (22.7, 2.45, 1.75)], 28, 332, 'leder', 'BRUST', 0.2, 20, 0.92)
    schale(HO, [(14.6, 2.62, 1.92), (15.3, 2.70, 2.0), (16.1, 2.66, 1.96)], 40, 320, 'leder', 'BECKEN', 0.18, 18, 0.95)
    gurt = [Vector((x + 1.05, 2.35, 22.6)), Vector((x + 2.05, 1.35, 21.5)), Vector((x + 2.2, 0, 20.1)), Vector((x + 1.95, -1.3, 18.7)), Vector((x + 0.9, -2.35, 17.6))]
    zug([(tuple(p), 0.42, 0.14) for p in gurt], 'leder', seiten=8, eck=0.6, quer=(0.2, 0.5, 0.8), **R)
    for i in range(7):
        t = 0.35 + i * 0.52
        j = min(int(t), 3)
        p = gurt[j].lerp(gurt[j + 1], t - j) + Vector((0.32, 0, 0))
        k.walze(p + Vector((0, -0.28, -0.42)), p + Vector((0, 0.28, 0.42)), 0.17, 'stahl', seiten=8, **R)
        drehteil([(0.19, 0), (0.19, 0.42), (0, 0.45)], 'licht', wo=auf(p + Vector((0, 0.05, 0.10)), (0, 0.55, 0.83)), seiten=8, zu=False, schicht='licht', **R)
    U = [(23.1, 1.5, 1.35, 0.0), (22.6, 2.9, 1.95, -0.05), (21.6, 3.35, 2.25, -0.2), (19.0, 3.15, 2.55, -0.35), (16.2, 3.0, 2.9, -0.5), (15.6, 2.7, 2.85, -0.55)]
    schale(HB, U[::-1], 104, 256, 'netz', 'BRUST', 0.14, 14, 0.95)
    schale(HB, [(20.6, 2.0, 2.62, -0.25), (20.9, 2.1, 2.62, -0.25), (21.9, 2.0, 2.44, -0.2), (22.2, 1.9, 2.32, -0.15)], 142, 218, 'team', 'BRUST', 0.14, 6, 0.95)
    for v in (1, -1):
        O = 'OARM_' + ('L' if v > 0 else 'R')
        M, _ = F.arm(O, 'UARM_' + O[-1])
        schale(M, [(-1.3, 1.25, 1.05, 0.5), (-0.7, 1.62, 1.46, 0.4), (0.8, 1.62, 1.56, 0.2), (2.6, 1.52, 1.50, 0.05), (3.0, 1.40, 1.40, 0.0)], -100, 100, 'netz', O, 0.14, 10)
        schale(M, [(0.9, 1.74, 1.68, 0.2), (1.9, 1.70, 1.64, 0.1)], -70, 70, 'team', O, 0.12, 8)
        quader((bx + 0.4, v * 2.75, 15.4), (1.4, 0.65, 1.5), 'leder', 0.16, **P)
    k.walze((x - 2.95, -1.5, 18.6), (x - 2.95, 1.5, 18.6), 0.75, 'tuch2', seiten=12, **R)                        # Schlafrolle
    for y in (-0.9, 0.9):
        k.walze((x - 2.95, y - 0.14, 18.6), (x - 2.95, y + 0.14, 18.6), 0.80, 'leder', seiten=12, **R)
    drehteil([(1.05, 22.9), (1.55, 23.2), (1.62, 23.8), (1.25, 24.5), (1.0, 24.7)], 'tuch2', wo=Matrix.Translation((x + 0.1, 0, 0)), seiten=14, zu=False, **R)      # Halstuch
    # Kopf: Gesicht mit Tuch, Schutzbrille, breitkrempiger Hut
    c = F.H['KOPF']
    x = c.x + 0.35
    K, H = dict(knochen='KOPF'), achse(x)
    huelle(H, [(23.4, 0.80, 0.85, -0.2), (24.3, 0.82, 0.95, 0.0), (24.7, 1.02, 1.32, 0.08), (25.6, 1.24, 1.46, 0.05), (26.6, 1.30, 1.50, 0.0), (28.0, 1.05, 1.22, 0.0)], 'haut', 'KOPF', 16, 1.0)
    schale(H, [(24.2, 0.95, 1.20, 0.05), (24.7, 1.14, 1.46, 0.08), (25.5, 1.32, 1.58, 0.05)], -100, 100, 'tuch', 'KOPF', 0.14, 10)
    zug([((x + 1.35, 0, 25.4), 0.20, 0.16), ((x + 1.72, 0, 25.55), 0.24, 0.20), ((x + 1.5, 0, 26.1), 0.12, 0.12)], 'tuch', seiten=8, **K)
    schale(H, [(25.75, 1.30, 1.56, 0.05), (25.9, 1.38, 1.66, 0.05), (26.5, 1.38, 1.66, 0.05), (26.65, 1.32, 1.58, 0.05)], -66, 66, 'graphit', 'KOPF', 0.14, 10)
    for v in (1, -1):
        drehteil([(0.44, -0.1), (0.46, 0.14), (0.36, 0.20)], 'graphit', wo=auf((x + 1.58, v * 0.60, 26.2), (0.93, v * 0.36, 0)), seiten=12, zu=False, **K)
        drehteil([(0.38, 0.13), (0, 0.18)], 'licht', wo=auf((x + 1.58, v * 0.60, 26.2), (0.93, v * 0.36, 0)), seiten=12, zu=False, schicht='licht', **K)
    schale(H, [(26.1, 1.36, 1.56, 0.0), (26.35, 1.36, 1.56, 0.0)], 66, 294, 'gummi', 'KOPF', 0.1, 12)
    N = Matrix.Translation((x - 0.05, 0, 0)) @ Matrix.Rotation(math.radians(-4), 4, 'Y')
    bahn = [(26.55, 3.0, 3.25), (26.75, 3.05, 3.3), (27.0, 1.62, 1.82), (27.2, 1.52, 1.72), (28.4, 1.42, 1.62), (28.9, 1.10, 1.28), (29.0, 0.4, 0.5)]
    huelle(Matrix(((0, 0, 1, x - 0.05), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1))), bahn, 'tuch2', 'KOPF', 20, 1.0)
    schale(H, [(27.15, 1.60, 1.80, -0.05), (27.75, 1.56, 1.76, -0.05)], -180, 180, 'team', 'KOPF', 0.12, 18)
    # Betaeubungsgewehr: langer Lauf, Gasflasche, leuchtende Ampulle, Zielfernrohr
    g = 'GEWEHR'
    o = F.lage(g) @ Matrix.Translation((0, 0.35, 0.1))
    G = dict(knochen=g, wo=o)
    zug([((-5.0, 0, -0.55), 0.34, 0.95), ((-4.7, 0, -0.5), 0.40, 1.0), ((-2.6, 0, -0.15), 0.32, 0.50), ((-1.6, 0, -0.1), 0.40, 0.55), ((2.2, 0, 0.0), 0.42, 0.52), ((6.6, 0, -0.1), 0.38, 0.40)], 'holz', seiten=8, eck=0.7, quer=(0, 1, 0), **G)
    quader((-1.3, -0.2, -1.1), (0.7, 0.5, 1.4), 'holz', 0.14, knochen=g, wo=o @ hin(-0.1, 0, 0, kipp=20))
    quader((0.6, 0, 0.45), (4.0, 0.70, 0.75), 'graphit', 0.12, **G)
    k.walze(o @ Vector((2.2, 0, -0.75)), o @ Vector((6.2, 0, -0.75)), 0.40, 'team', seiten=12, knochen=g)                                # Gasflasche
    kugel((6.2, 0, -0.75), 0.40, 'team', 10, 6, **G)
    X = o @ Matrix.Translation((2.4, 0, 0.45)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    drehteil([(0.24, 0), (0.24, 10.5), (0.36, 10.55), (0.36, 11.9), (0.16, 11.95), (0.14, 11.6)], 'stahl', wo=X, seiten=10, zu=False, knochen=g)
    drehteil([(0.30, 0), (0.34, 0.1), (0.34, 1.0), (0.30, 1.1)], 'licht', wo=o @ auf((0.9, 0, 0.85), (0, 0, 1)), seiten=10, schicht='licht', knochen=g)
    drehteil([(0.38, 0), (0.38, 0.14), (0, 0.16)], 'stahl', wo=o @ auf((0.9, 0, 1.92), (0, 0, 1)), seiten=10, knochen=g)
    drehteil([(0.40, 0), (0.42, 0.6), (0.28, 0.9), (0.28, 2.4), (0.48, 2.9), (0.48, 3.7), (0.38, 3.72)], 'graphit', wo=o @ Matrix.Translation((-2.6, 0, 1.45)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'), seiten=12, zu=False, knochen=g)
    drehteil([(0.40, 3.6), (0, 3.65)], 'licht', wo=o @ Matrix.Translation((-2.6, 0, 1.45)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'), seiten=10, zu=False, schicht='licht', knochen=g)
    drehteil([(0.32, 0.05), (0, 0.06)], 'schwarz', wo=o @ Matrix.Translation((-2.6, 0, 1.45)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'), seiten=10, zu=False, knochen=g)
    for u in (-1.4, 0.1):
        quader((u, 0, 1.0), (0.35, 0.3, 0.6), 'graphit', 0.05, **G)


if __name__ == '__main__':
    fahne, wer = os.environ.get('FAHNE'), os.environ.get('WER', 'waerter')
    ordner = sys.argv[sys.argv.index('--') + 1]
    os.makedirs(ordner, exist_ok=True)
    vorlage, neu, skl = ('AIRngr_F', 'JGNMENF', ('FDP1', 'FDP2')) if fahne else ('AIRngr', 'JGNMEN', ('STA', 'RNA', 'ATA', 'ATBA', 'DTA', 'IDA'))
    G, _ = s.skelett.vervollstaendigt(vorlage, s.skelett.bewegungen(vorlage), neu, ordner, skl)
    F = s.Figur(neu + '_SKL', 2, G)
    kurz = {'waerter': 'JGNWAE', 'betaeuber': 'JGNBET'}[wer] + ('F' if fahne else '')
    def baue(F):
        (waerter if wer == 'waerter' else betaeuber)(F)
        if not fahne and wer == 'waerter':
            s.blitz(F, 5.0, 3.6)
    mast = [(q, 'AIRNGR_F_SKN.' + G[q][0]) for q in range(22, 29)] if fahne else []
    s.haupt(kurz, F, baue, vorlage, [('FDP1', 40, 30)] if fahne else [('STA', 5, 35, 14), ('STA', 5, 205, 20), ('ATA', 2, 80, 12), ('RNA', 10, 60, 12), ('IDA', 150, 0, 10)], dazu=mast)
