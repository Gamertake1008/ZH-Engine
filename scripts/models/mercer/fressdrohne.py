"""Fressdrohne von General Mercer: sechsbeinige Spinne aus Stahl, die Fahrzeuge von innen auffrisst.

  blender -b --factory-startup -P fressdrohne.py -- <Ordner> <Zustand 0|1|2> 0 [groesse] [proben] [schaubild.png]     Modelle JGMFRE, JGMFRED, JGMFREE

Knochen: KOERPER, je Bein HUEFTE/OBER/UNTER 01-06, ZANGE01/02 (Greifarme) mit SAEGE01/02, BOHRER. Das Auge und der Reaktor im Hinterleib leuchten.
Bewegungen: ohne Endung ein Laufzyklus im Dreifussgang (WEG Spieleinheiten weit), _H ruhiges Stehen als Schleife, _S der Sprung.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import fahrwerk as f  # noqa: E402
from baukasten import Matrix, Vector, drehteil, knochen, kugel, zug  # noqa: E402
from detail import Satz, auf, hin  # noqa: E402
from feinheit import schrift  # noqa: E402
from teile import an, leuchte  # noqa: E402

MASS = 0.42
MITTE = Vector((0, 0, 17))
L1, L2 = 16.0, 28.5
WEITE, STAND = 11.0, 0.5
WEG = 2 * WEITE / STAND * MASS            # 18,5 Spieleinheiten je Laufzyklus
LAUF, RUHE, SPRUNG = 25, 91, 16
#  Nummer: Huefte, Richtung in Grad, Lage im Laufzyklus
BEINE = {1: ((12.5, 7.5, 17), 38, 0.0), 2: ((12.5, -7.5, 17), -38, 0.5), 3: ((-1, 9, 17), 92, 0.5), 4: ((-1, -9, 17), -92, 0.0),
         5: ((-13.5, 7.5, 17), 143, 0.0), 6: ((-13.5, -7.5, 17), -143, 0.5)}
ZANGE = {1: (17.0, 5.6, 15.5), 2: (17.0, -5.6, 15.5)}
SAEGE = {1: (29.5, 7.4, 12.5), 2: (29.5, -7.4, 12.5)}


def ruhefuss(nr, weit=22.0):
    h, w, _ = BEINE[nr]
    return Vector((h[0] + weit * math.cos(math.radians(w)), h[1] + weit * math.sin(math.radians(w)), 0))


def loesung(h, a):
    """Winkel der Huefte um z und Steigung beider Glieder; das Knie zeigt nach oben."""
    d = a - h
    r = math.hypot(d.x, d.y)
    l = min(math.hypot(r, d.z), L1 + L2 - 0.1)
    s = math.atan2(d.z, r)
    c = max(-1, min(1, (L1 ** 2 + l ** 2 - L2 ** 2) / (2 * L1 * l)))
    o = s + math.acos(c)
    kr, kz = L1 * math.cos(o), L1 * math.sin(o)
    return math.atan2(d.y, d.x), o, math.atan2(l * math.sin(s) - kz, l * math.cos(s) - kr)


def gelenke(nr, tief=0.0, weit=22.0):
    h = Vector(BEINE[nr][0]) - Vector((0, 0, tief))
    a = ruhefuss(nr, weit)
    w, o, u = loesung(h, a)
    e = Vector((math.cos(w), math.sin(w), 0))
    kn = h + L1 * (e * math.cos(o) + Vector((0, 0, math.sin(o))))
    fu = kn + L2 * (e * math.cos(u) + Vector((0, 0, math.sin(u))))
    return h, kn, fu, e


# ---- Netze ---------------------------------------------------------------------------------------------------------------
def bein(nr, tief, weit):
    h, kn, a, e = gelenke(nr, tief, weit)
    v = 1 if h.y > 0 else -1
    q = Vector((-e.y, e.x, 0))                                 # Drehachse der Gelenke
    nH, nO, nU = (f'{n}{nr:02d}' for n in ('HUEFTE', 'OBER', 'UNTER'))
    knochen(nH, h, 'KOERPER')
    knochen(nO, h, nH)
    knochen(nU, kn, nO)
    A, B, C = Satz(nH), Satz(nO), Satz(nU)
    # Huefte: Drehkranz und Gabel
    A.dreh(Matrix.Translation(h - Vector((0, 0, 3.4))), [(0, 0), (2.7, 0), (3.1, 0.5), (3.1, 1.3), (2.6, 1.6), (2.6, 5.4), (3.0, 5.7), (3.0, 6.4), (2.4, 6.9), (0, 6.9)], 'graphit', 22)
    for i in range(8):
        A.bolzen(Matrix.Translation(h + Vector((0, 0, 3.4))) @ hin(dreh=i * 45) @ hin(1.9, 0, 0.05), 0.2)
    A.gelenk(h, 2.35, 3.3, q)
    for u in (-1, 1):
        A.rohr([h - e * 2 + q * u * 2.2, h - e * 4.2 + q * u * 2.6 + Vector((0, 0, 1.2)), h - e * 5.6 + q * u * 1.4], 0.42, 'gummi', 7, 5)
    # Oberschenkel: Kastentraeger mit Panzerschale, Kolben unten, Schlaeuche
    d = (kn - h).normalized()
    oben = d.cross(q) if d.cross(q).z > 0 else -d.cross(q)
    fehlt = f.schaden() and nr in (2, 5)
    M = auf(h.lerp(kn, 0.52), oben, d)
    B.kasten(M, (L1 * 0.94, 2.7, 2.5), 'graphit', 0.45)
    for u in (-1, 1):
        B.kasten(M @ hin(0.2, u * 1.6, 0), (L1 * 0.5, 0.5, 1.5), 'hell', 0.16)
        for x in (-3.2, 0, 3.2):
            B.dreh(auf(M @ Vector((x, u * 1.86, 0)), q * u * (1 if (M.to_3x3().col[1]).dot(q) > 0 else -1), d), [(0.62, 0), (0.62, 0.2), (0.35, 0.24), (0.30, 0.05), (0, 0.05)], 'stahl', 12)
    if not fehlt:
        B.panzerplatte(M @ hin(-0.4, 0, 1.5), [(-5.2, -2.3), (4.0, -2.0), (5.6, -1.0), (5.6, 1.0), (4.0, 2.0), (-5.2, 2.3)], 0.75, 'weiss', 2.0, r=0.17)
        B.panzerplatte(M @ hin(-1.2, 0, 2.3), [(-2.9, -1.35), (2.4, -1.15), (2.4, 1.15), (-2.9, 1.35)], 0.45, 'team', 0)
        for u in (-1, 1):
            B.panzerplatte(M @ hin(-0.4, u * 2.35, 0.7, roll=-62 * u), [(-4.6, -0.8), (3.6, -0.8), (3.2, 0.8), (-4.2, 0.8)], 0.4, 'weiss', 1.8, r=0.14)
    B.rohr([M @ Vector((-6.4, 0, -2.3)), M @ Vector((0.6, 0, -2.5))], 0.85, 'graphit', 14)
    B.dreh(auf(M @ Vector((0.4, 0, -2.5)), d), [(1.0, 0), (1.0, 0.7), (0.6, 0.9), (0.5, 0.9)], 'stahl', 14)
    B.rohr([M @ Vector((0.6, 0, -2.5)), M @ Vector((6.6, 0, -1.7))], 0.46, 'stahl', 12)
    B.rohr([M @ Vector(p) for p in ((-7.2, 1.0, 1.4), (-3.5, 2.5, 1.5), (2.5, 2.4, 1.3), (6.8, 1.2, 1.1))], 0.24, 'gummi', 6, 5)
    B.rohr([M @ Vector(p) for p in ((-7.2, -0.8, 1.5), (-3.0, -2.4, 1.6), (3.0, -2.3, 1.2), (6.8, -1.0, 1.2))], 0.18, 'kupfer', 6, 5)
    # Knie und Schienbein: Klinge mit Zahnkante aussen, Federbein, Stachelfuss
    C.gelenk(kn, 2.5, 2.35, q)
    if an():
        for u in (1, -1):
            drehteil([(0.95, 2.5), (0.7, 2.78), (0, 2.85)], 'licht', wo=auf(kn, q * u), seiten=14, schicht='licht', knochen=nU)
    t = (a - kn).normalized()
    aus = e - t * e.dot(t)
    aus.normalize()                                            # Rueckseite des Schienbeins, zeigt nach aussen
    N = auf(kn, aus, t)                                        # x zum Fuss, z nach aussen
    U = dict(knochen=nU)
    zug([((1.6, 0, 0), 1.45, 1.75), ((L2 * 0.30, 0, 0.3), 1.35, 2.1), ((L2 * 0.62, 0, 0.1), 0.95, 1.45), ((L2 * 0.88, 0, 0), 0.6, 0.85), ((L2 * 0.93, 0, 0), 0.45, 0.6)], 'graphit', seiten=10, eck=0.45, quer=(0, 1, 0), wo=N, **U)
    C.dreh(N @ hin(L2 * 0.84, kipp=90), [(1.25, 0), (1.35, 0.3), (1.35, 0.9), (1.0, 1.2), (0.9, 1.6), (0.62, 3.0), (0.10, L2 * 0.16), (0, L2 * 0.16)], 'stahl', 14)
    if not (f.schaden() and nr in (3, 6)):
        C.panzerplatte(N @ hin(L2 * 0.32, 0, 2.3), [(-6.4, -1.5), (3.0, -1.35), (7.6, -0.7), (7.6, 0.7), (3.0, 1.35), (-6.4, 1.5)], 0.6, 'weiss', 1.9, r=0.16)
        C.panzerplatte(N @ hin(L2 * 0.24, 0, 2.95), [(-2.4, -0.8), (2.6, -0.7), (2.6, 0.7), (-2.4, 0.8)], 0.35, 'team', 0)
    for i in range(9):                                         # Zaehne nach innen, zum Festkrallen
        C.kasten(N @ hin(L2 * (0.36 + i * 0.052), 0, -1.75 + i * 0.13, kipp=38), (0.95, 0.42, 1.0), 'stahl', 0.0, (0.15, 0.6))
    C.feder(N @ Vector((2.6, 0, -2.6)), N @ Vector((L2 * 0.34, 0, -2.3)), 0.72, 'kupfer', 5)
    for u in (-1, 1):
        C.rohr([N @ Vector(p) for p in ((0.4, u * 1.4, 1.6), (4, u * 1.75, 1.7), (L2 * 0.5, u * 1.3, 1.0), (L2 * 0.78, u * 0.8, 0.5))], 0.2, 'gummi', 6, 5)
        C.reihe(N @ Vector((3.6, u * 1.5, 0.2)), N @ Vector((L2 * 0.46, u * 1.3, 0.2)), 5, N.to_3x3().col[1] * u, 0.16)
        C.kasten(N @ hin(L2 * 0.86, u * 1.1, 0.6, kipp=-24), (2.4, 0.4, 0.7), 'stahl', 0.1, (0.7, 0.6))
    A.fertig()
    B.fertig()
    C.fertig()


def saege(nr, H):
    """Greifarm mit Motor und Saegeblatt; das Blatt steht senkrecht, seine Achse liegt quer."""
    v = 1 if nr == 1 else -1
    nZ, nS = f'ZANGE{nr:02d}', f'SAEGE{nr:02d}'
    z, s = H @ Vector(ZANGE[nr]), H @ Vector(SAEGE[nr])
    knochen(nZ, z, 'KOERPER')
    knochen(nS, s, nZ)
    A, B = Satz(nZ), Satz(nS)
    A.gelenk(z, 2.4, 2.6, (0, 0, 1))
    k1 = z.lerp(s, 0.48) + Vector((0, v * 3.0, 1.8))
    A.armglied(z, k1, 2.6, 2.4, 'weiss', (0, 0, 1))
    A.gelenk(k1, 1.7, 1.7, (0, 0, 1))
    M = s + Vector((0, v * 2.2, 0))
    A.rohr([k1, M + Vector((-3.0, v * 0.6, 0.6)), M + Vector((0, v * 0.6, 0))], 1.05, 'graphit', 12, 4)
    W = auf(M, (0, v, 0))
    A.dreh(W, [(0, -0.8), (1.7, -0.8), (2.1, -0.3), (2.1, 1.9), (1.7, 2.4), (0, 2.4)], 'graphit', 20)
    for i in range(10):
        A.kasten(W @ hin(dreh=i * 36) @ hin(2.15, 0, 0.8), (0.3, 0.36, 2.0), 'stahl', 0.06)
    for i in range(6):
        A.bolzen(W @ hin(dreh=i * 60) @ hin(1.2, 0, 2.4), 0.17)
    # Schutzhaube ueber dem hinteren Teil des Blattes
    if not (f.schaden() and nr == 2):
        k.keil(5.9, 6.5, -2.9, -1.2, 95, 215, 'weiss', 14, wo=auf(s, (0, 1, 0), (1, 0, 0)) @ hin(z=2.05), knochen=nZ, schicht='rumpf')
    A.rohr([M + Vector((0, v * 1.2, 1.6)), M + Vector((-3.5, v * 2.6, 4.0)), k1 + Vector((-1, v * 1.4, 2.8)), z + Vector((-2.5, v * 1.2, 3.0))], 0.3, 'gummi', 7, 6)
    A.rohr([M + Vector((-1, v * 1.0, 1.7)), M + Vector((-4.2, v * 2.0, 3.0)), k1 + Vector((-1, v * 0.6, 2.2)), z + Vector((-2.5, 0, 2.6))], 0.18, 'kupfer', 6, 6)
    # Blatt
    X = auf(s, (0, 1, 0))
    B.dreh(X, [(1.5, -0.7), (1.7, -0.42), (4.7, -0.24), (4.9, -0.2), (4.9, 0.2), (4.7, 0.24), (1.7, 0.42), (1.5, 0.7), (0, 0.7)], 'stahl', 36)
    B.dreh(X, [(0, -0.9), (1.0, -0.9), (1.2, -0.6), (1.2, 0.6), (1.0, 0.9), (0, 0.9)], 'graphit', 12)
    for i in range(20):
        B.kasten(X @ hin(dreh=i * 18) @ hin(5.2, 0.15, 0, dreh=24), (1.5, 0.8, 0.52), 'hell', 0.0, (0.8, 0.7))
    for i in range(5):
        for u in (-1, 1):
            B.dreh(X @ hin(dreh=i * 72) @ hin(3.1, 0, u * 0.30) @ (hin() if u > 0 else hin(roll=180)), [(0.72, 0), (0.62, 0.06), (0, 0.06)], 'schwarz', 14)
            B.bolzen(X @ hin(dreh=i * 72 + 36) @ hin(0.8, 0, u * 0.86) @ (hin() if u > 0 else hin(roll=180)), 0.13)
    if an():                                                   # gluehende Schneide
        for u in (-1, 1):
            drehteil([(4.15, u * 0.31), (4.5, u * 0.30)], 'licht', wo=X, seiten=36, zu=False, schicht='licht', knochen=nS)
    A.fertig()
    B.fertig()


def koerper(tief, kipp):
    H = Matrix.Translation(MITTE - Vector((0, 0, tief))) @ kipp @ Matrix.Translation(-MITTE)
    knochen('KOERPER', MITTE - Vector((0, 0, tief)))
    P = dict(knochen='KOERPER')
    S = Satz('KOERPER', wo=H)
    kaputt = f.schaden()
    # Vorderleib: Wanne unten, Panzerschale oben
    f.rumpf([(18.5, 15.5, 4.6), (14, 12.2, 6.2), (-13, 12.2, 6.6), (-18, 15.0, 5.4), (-17, 19.0, 6.0), (13, 19.2, 6.6), (18.5, 18.0, 4.8)], 'graphit', 0.35, wo=H, **P)
    f.rumpf([(20.0, 18.0, 4.4), (15.5, 18.6, 6.8), (-15.0, 18.6, 7.2), (-18.0, 19.6, 5.4), (-13.5, 23.8, 3.6), (4.0, 25.0, 3.9), (13.5, 23.0, 3.8), (19.4, 19.6, 3.6)], 'weiss', 0.3, wo=H, **P)
    # Rueckenplatten, wie Schuppen uebereinander
    for i, (x, l, b, z, w) in enumerate(((7.2, 6.8, 3.7, 24.4, 6), (0.2, 7.0, 3.9, 25.1, 0), (-7.2, 7.0, 3.7, 24.6, -8))):
        if kaputt and i == 1:
            S.gitter(hin(x, 0, z - 0.4, kipp=w), l * 0.9, b * 1.6, 7, 'graphit')
            continue
        S.panzerplatte(hin(x, 0, z, kipp=w), [(-l / 2 - 0.4, -b * 0.8), (l / 2 - 0.6, -b), (l / 2 + 0.4, -b * 0.5), (l / 2 + 0.4, b * 0.5), (l / 2 - 0.6, b), (-l / 2 - 0.4, b * 0.8)], 0.7, 'team' if i == 1 else 'weiss', 2.0, r=0.18)
    for v in (1, -1):
        for x, n in ((7.0, 'weiss'), (-7.2, 'weiss')):
            A = auf((x, v * 5.6, 21.6), (0, v * 0.86, 0.50))
            S.panzerplatte(A, [(-3.6, -2.2), (3.6, -2.2), (3.0, 2.0), (-3.0, 2.0)] if v > 0 else [(-3.0, -2.0), (3.0, -2.0), (3.6, 2.2), (-3.6, 2.2)], 0.55, n, 1.8, r=0.16)
        S.gitter(auf((-0.2, v * 5.75, 21.4), (0, v * 0.86, 0.50)), 5.2, 3.2, 7, 'graphit')
        S.rohr([(12, v * 5.8, 13.2), (4, v * 7.0, 12.6), (-6, v * 7.0, 12.6), (-14, v * 5.6, 13.6)], 0.42, 'gummi', 8, 5)
        S.rohr([(11, v * 4.6, 12.4), (2, v * 5.6, 11.9), (-12, v * 4.8, 12.3)], 0.26, 'kupfer', 7, 5)
        S.reihe((13.5, v * 6.9, 17.6), (-14, v * 7.0, 17.6), 16, (0, v, 0), 0.19)
        S.oese(hin(-14.0, v * 3.0, 23.4, kipp=-40), 0.5)
        leuchte((0, v * 7.05, 15.6), (9.0, 0.35, 0.5), wo=H, **P)
    # Kopf: Panzerschnauze, grosses Auge in gepanzerter Fassung, vier Nebenaugen
    f.rumpf([(24.5, 17.6, 3.0), (21.5, 14.6, 4.4), (15.5, 14.6, 5.0), (15.0, 21.6, 4.6), (19.5, 23.4, 3.4), (23.6, 21.0, 2.8)], 'weiss', 0.28, wo=H, **P)
    E = auf((22.4, 0, 21.9), (0.80, 0, 0.60))
    S.dreh(E, [(3.3, -1.6), (3.4, 0.2), (3.1, 0.9), (2.5, 1.0), (2.3, 0.3), (0, 0.2)], 'graphit', 28)
    for i in range(12):
        S.bolzen(E @ hin(dreh=i * 30) @ hin(2.85, 0, 0.92), 0.16)
    for i in range(3):
        S.kasten(E @ hin(dreh=i * 120 + 60) @ hin(2.3, 0, 1.25), (2.0, 0.5, 0.45), 'stahl', 0.1)
    if an():
        kugel(E @ Vector((0, 0, 0.35)), 2.0, 'licht', 22, 14, wo=H, schicht='licht', **P)
    else:
        S.dreh(E, [(2.1, 0.4), (1.4, 0.9), (0, 0.6)], 'schwarz', 18)
    S.panzerplatte(auf((17.4, 0, 22.75), (-0.37, 0, 0.93)), [(-2.6, -3.6), (1.6, -2.9), (2.6, -1.5), (2.6, 1.5), (1.6, 2.9), (-2.6, 3.6)], 0.55, 'weiss', 1.7, r=0.15)
    for v in (1, -1):
        A = auf((18.6, v * 4.62, 17.4), (0.12, v * 0.98, 0.12))
        S.panzerplatte(A, [(-2.8, -1.9), (2.4, -1.5), (2.8, 0.6), (-2.8, 1.4)] if v > 0 else [(-2.8, -1.4), (2.8, -0.6), (2.4, 1.5), (-2.8, 1.9)], 0.5, 'weiss', 1.6, r=0.14)
        S.kasten(hin(20.6, v * 2.7, 23.4, kipp=22, dreh=v * 12), (4.6, 0.7, 0.9), 'graphit', 0.2, (0.6, 0.7))
    for v in (1, -1):
        for x, y, z, r in ((21.6, 3.3, 19.4, 0.85), (19.6, 4.2, 20.8, 0.62)):
            A = auf((x, v * y, z), (0.62, v * 0.68, 0.38))
            S.dreh(A, [(r * 1.5, -0.6), (r * 1.55, 0.35), (r * 1.2, 0.55), (r * 1.1, 0.2), (0, 0.2)], 'graphit', 16)
            if an():
                kugel(A @ Vector((0, 0, 0.1)), r, 'licht', 12, 8, wo=H, schicht='licht', **P)
        S.lampe(hin(23.6, v * 2.6, 15.9), 0.75, korb=False)
        if kaputt < 2:
            S.antenne(hin(13.0, v * 3.2, 23.2, dreh=0), 9.0 if v > 0 else 6.5, 0.16)
    # Hinterleib: offener Reaktor im Kaefig, schraeg nach hinten oben
    R = auf((-16.0, 0, 18.2), (-0.90, 0, 0.44), (0, 1, 0))
    S.dreh(R, [(4.6, -2.4), (5.6, -1.6), (5.6, 0.4), (4.9, 0.9), (3.4, 0.9)], 'graphit', 30)
    for i in range(14):
        S.bolzen(R @ hin(dreh=i * 360 / 14) @ hin(5.1, 0, 0.75), 0.2)
    L = 15.0
    if an():
        drehteil([(2.5, 0.8), (3.5, 3.2), (3.8, 6.6), (3.3, 10.4), (2.0, 13.0)], 'plasma', wo=H @ R, seiten=24, zu=False, **P)
    else:
        drehteil([(2.5, 0.8), (3.4, 3.2), (3.4, 6.6), (2.0, 9.0), (0, 9.4)], 'schwarz', wo=H @ R, seiten=16, **P)
    for i in range(8):                                         # Rippen des Kaefigs
        if kaputt and i in (2, 5):
            continue
        W = R @ hin(dreh=i * 45 + 22.5)
        S.rohr([W @ Vector(p) for p in ((5.0, 0, 0.6), (6.1, 0, 4.0), (6.2, 0, 7.2), (5.2, 0, 11.2), (2.9, 0, 14.2))], 0.62, 'weiss', 8, 5)
        S.kasten(W @ hin(6.75, 0, 5.6), (0.5, 1.1, 5.4), 'graphit', 0.12)
        for z in (3.6, 5.6, 7.6):
            S.bolzen(W @ hin(7.0, 0, z, kipp=90), 0.17)
    for z, r in ((4.0, 5.9), (8.6, 5.7)):
        S.dreh(R, [(r - 0.6, z - 0.4), (r + 0.1, z - 0.45), (r + 0.1, z + 0.45), (r - 0.6, z + 0.4), (r - 0.6, z - 0.4)], 'stahl', 32, False)
    S.dreh(R, [(3.4, 12.6), (3.7, 13.4), (3.5, 14.8), (2.4, 15.8), (1.9, 15.8), (1.6, 14.8), (0, 14.8)], 'graphit', 24)
    if an():
        drehteil([(1.55, 15.0), (0, 15.1)], 'licht', wo=H @ R, seiten=14, schicht='licht', **P)
    if not kaputt:
        T = R @ hin(dreh=180)                                  # Panzerkappe auf der Oberseite des Kaefigs
        for w in (-24, 24):
            S.panzerplatte(T @ hin(dreh=w if T.to_3x3().col[0].z > 0 else w + 180) @ hin(7.0, 0, 6.2, kipp=88), [(-3.4, -1.9), (3.4, -1.9), (2.6, 1.9), (-2.6, 1.9)], 0.5, 'team', 1.9, r=0.16)
    for v in (1, -1):
        S.rohr([(-12, v * 4.4, 20.6), (-17, v * 6.8, 22.8), (-21.5, v * 6.2, 23.4), R @ Vector((0, 0, 9.0)) + Vector((0, v * 5.4, 0.8))], 0.5, 'gummi', 8, 6)
        S.duese(auf((-15.6, v * 3.6, 13.2), (-1, 0, -0.12)), 1.1, 2.6)
    # Unterseite: Werkzeugkranz
    S.kasten(hin(2, 0, 11.6), (16, 6.0, 1.4), 'graphit', 0.3)
    for x in (-4, 2, 8):
        S.deckel(hin(x, 0, 10.9, roll=180), 4.0, 4.4, 'hell', False)
    S.fertig()
    # Bohrer unter dem Kopf
    b = H @ Vector((23.0, 0, 14.0))
    knochen('BOHRER', b, 'KOERPER')
    G = Satz('BOHRER')
    X = auf(b, H.to_3x3() @ Vector((1, 0, -0.12)))
    G.dreh(X, [(0, -2.2), (2.2, -2.2), (2.4, -1.6), (2.4, 0), (1.9, 0.5), (1.5, 1.2), (1.05, 4.2), (0.45, 7.2), (0, 8.2)], 'stahl', 20)
    for j in range(2):
        G.rohr([X @ Vector(((1.95 - 1.6 * u) * math.cos(9.5 * u + j * math.pi), (1.95 - 1.6 * u) * math.sin(9.5 * u + j * math.pi), 0.6 + 7.0 * u)) for u in (i / 34 for i in range(35))], 0.34, 'hell', 6)
    G.fertig()
    return H


def baue(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden)
    wrack = f.schaden() == 2
    tief, weit = (10.5, 27.0) if wrack else (0.0, 22.0)
    kipp = Matrix.Rotation(0.13, 4, 'X') @ Matrix.Rotation(0.07, 4, 'Y') if wrack else Matrix()
    H = koerper(tief, kipp)
    for nr in BEINE:
        bein(nr, tief, weit)
    for nr in ZANGE:
        saege(nr, H)
    if not wrack:
        schrift('F-9', auf((-7.2, 6.45, 21.75), (0, 0.86, 0.50), (-1, 0, 0)), 1.9, knochen='KOERPER')
    f.rauch((-20, 2, 22 - tief), (8, -3, 24 - tief), (0, 3, 20 - tief), (18, 0, 20 - tief))
    knochen('REAKTOR', (-25, 0, 22.5 - tief), 'KOERPER')
    for nr in ZANGE:
        knochen(f'FUNKEN{nr:02d}', H @ Vector((35, SAEGE[nr][1], 12)), 'KOERPER')


# ---- Bewegung -------------------------------------------------------------------------------------------------------------
def dreh(achse, w):
    s = math.sin(w / 2)
    a = Vector(achse).normalized()
    return (a.x * s, a.y * s, a.z * s, math.cos(w / 2))


def stellung(verschub, nick, roll, fuesse, zangen, saegen, bohrer):
    """Alle Knochen fuer eine Haltung: Koerper verschoben und geneigt (Grad), Fuesse als Orte auf der Welt."""
    aus = {('KOERPER', art): v for art, v in zip((k.w.ANIM_CHANNEL_X, k.w.ANIM_CHANNEL_Y, k.w.ANIM_CHANNEL_Z), verschub)}
    R = Matrix.Rotation(math.radians(nick), 3, 'Y') @ Matrix.Rotation(math.radians(roll), 3, 'X')
    q = R.to_quaternion()
    aus['KOERPER', k.w.ANIM_CHANNEL_Q] = (q.x, q.y, q.z, q.w)
    for nr, (h, _, _) in BEINE.items():
        h = Vector(h)
        w0, o0, u0 = loesung(h, ruhefuss(nr))
        a = R.transposed() @ (fuesse[nr] - MITTE - Vector(verschub)) + MITTE
        w, o, u = loesung(h, a)
        dw = (w - w0 + math.pi) % math.tau - math.pi
        n = (math.sin(w0), -math.cos(w0), 0)                   # Drehung, die das Glied hebt
        for name, quat in ((f'HUEFTE{nr:02d}', dreh((0, 0, 1), dw)), (f'OBER{nr:02d}', dreh(n, o - o0)), (f'UNTER{nr:02d}', dreh(n, (u - u0) - (o - o0)))):
            aus[name, k.w.ANIM_CHANNEL_Q] = quat
    for nr in ZANGE:
        aus[f'ZANGE{nr:02d}', k.w.ANIM_CHANNEL_Q] = dreh((0, 0, 1), math.radians(zangen * (1 if nr == 1 else -1)))
        aus[f'SAEGE{nr:02d}', k.w.ANIM_CHANNEL_Q] = dreh((0, 1, 0), saegen * (1 if nr == 1 else -1))
    aus['BOHRER', k.w.ANIM_CHANNEL_Q] = dreh((1, 0, -0.12), bohrer)
    return aus


def weich(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def laufen(b):
    t = b / (LAUF - 1)
    F = {}
    for nr, (_, _, versatz) in BEINE.items():
        q = (t + versatz) % 1.0
        if q <= STAND:
            x, z = WEITE * (1 - 2 * q / STAND), 0.0
        else:
            u = (q - STAND) / (1 - STAND)
            x, z = -WEITE + 2 * WEITE * weich(u), 8.5 * math.sin(math.pi * u) ** 0.8
        F[nr] = ruhefuss(nr) + Vector((x, 0, z))
    w = math.tau * t
    return stellung((0, 0.8 * math.sin(w), -1.2 + 0.7 * math.cos(2 * w)), 2.0 + 1.0 * math.sin(2 * w), 2.2 * math.sin(w), F, 3 + 3 * math.sin(2 * w), w, w)


def ruhen(b):
    w = math.tau * b / (RUHE - 1)
    F = {nr: ruhefuss(nr) for nr in BEINE}
    u = max(0.0, math.sin(w)) ** 2                              # ab und zu tastet ein Vorderbein
    F[1] = F[1] + Vector((3.0 * u, 1.5 * u, 7.0 * u))
    return stellung((0.7 * math.sin(w), 0, 0.8 * math.sin(2 * w)), 1.8 * math.sin(w + 1), 1.5 * math.sin(2 * w), F, 7 + 7 * math.sin(3 * w), 2 * w, w)


def springen(b):
    """Abstossen, dann Vorderbeine und Saegen nach vorn, Hinterbeine lang nach hinten."""
    t = b / (SPRUNG - 1)
    u = weich(t / 0.45)
    ziel = {1: (18, -7, 17), 2: (18, 7, 17), 3: (13, 4, 9), 4: (13, -4, 9), 5: (-9, 4, 3), 6: (-9, -4, 3)}
    F = {nr: ruhefuss(nr) + Vector(ziel[nr]) * u for nr in BEINE}
    return stellung((2.0 * u, 0, 2.0 * u), -16 * math.sin(math.pi * min(1, t * 1.25)) + 14 * weich((t - 0.55) / 0.45), 0, F, 16 * u, math.tau * 2 * t, math.tau * 2 * t)


def bewegung():
    def kanaele(fn, zahl):
        B = [fn(b) for b in range(zahl)]
        for x, y in zip(B, B[1:]):                              # Quaternionen ohne Vorzeichensprung
            for s, w in y.items():
                if s[1] == k.w.ANIM_CHANNEL_Q and sum(p * q for p, q in zip(w, x[s])) < 0:
                    y[s] = tuple(-p for p in w)
        return [(n, art, [x[n, art] for x in B]) for n, art in B[0]]
    return LAUF, kanaele(laufen, LAUF), ('_H', RUHE, kanaele(ruhen, RUHE)), ('_S', SPRUNG, kanaele(springen, SPRUNG))


if __name__ == '__main__':
    f.haupt('JGMFRE', baue, bewegung, dict(abstand=150, hoehe=12), mass=MASS)
