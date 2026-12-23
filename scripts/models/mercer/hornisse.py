"""Hornisse, Kampfhubschrauber von General Mercer: zwei Sitze hintereinander, fuenf Rotorblaetter, ummantelter Heckrotor.

  blender -b --factory-startup -P hornisse.py -- <Ordner> <Zustand 0|1|2> 0 [groesse] [proben] [schaubild.png]      Modelle JGMHOR, JGMHORD, JGMHORE

Knochen: PROPELLER01 Hauptrotor (fliegt beim Absturz weg, siehe hornisse_rotor.py), HECKROTOR Mantelschraube, beide drehen immer;
TURRET dreht und TURRETEL neigt die Kinnkanone, BARREL01/02 stossen zurueck, WEAPONA01/02 Muendungen, TURRETFX01/02 Muendungsfeuer,
WEAPONB01-06 Raketenrohre (abwechselnd links und rechts), ABGAS01/02 Triebwerke, SMOKE01/02 Rauch, FLARE01/02 Seiten.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import fahrwerk as f  # noqa: E402
from baukasten import Matrix, Vector, bmesh, drehteil, knochen  # noqa: E402
from detail import Satz, auf, hin  # noqa: E402
from feinheit import schrift  # noqa: E402
from teile import an, leuchte  # noqa: E402

MASS = 0.32                                # 176 Bauweiten = 56 im Spiel
VORN = Matrix.Rotation(1.5708, 4, 'Y')
SEITE = Matrix.Rotation(-1.5708, 4, 'X')   # z zeigt nach +y
KOPF = Vector((-4, 0, 66.0))               # Rotorkopf
HECK = Vector((-90, 0, 43.5))              # Mitte der Mantelschraube
KINN = Vector((47, 0, 23.0))
NEIG = Vector((47, 0, 16.6))
FLUEGEL = 74.0
BILDER = 45
TIEF = -8.4                                # so weit rueckt am Ende alles nach unten, damit die Raeder bei 0 stehen

# Halbe Querschnitte von der Mitte oben bis zur Mitte unten (y, z)
RUMPF = [(75, [(0.8, 30.6), (1.8, 30.0), (2.4, 28.8), (1.8, 27.4), (0.8, 26.8)]),
         (69, [(1.8, 33.2), (4.2, 32.0), (5.6, 29.0), (4.0, 25.6), (2.0, 24.6)]),
         (58, [(2.8, 36.0), (6.4, 34.6), (8.2, 30.2), (6.2, 24.0), (3.4, 22.4)]),
         (42, [(3.6, 38.6), (7.8, 37.0), (10.2, 32.0), (7.8, 23.0), (4.4, 21.2)]),
         (22, [(4.6, 42.6), (9.4, 40.6), (12.2, 33.6), (9.2, 22.6), (5.2, 20.6)]),
         (2, [(5.2, 46.6), (10.2, 44.2), (12.6, 35.0), (9.6, 23.0), (5.4, 21.0)]),
         (-20, [(4.8, 47.2), (9.0, 44.8), (11.2, 36.4), (8.4, 25.6), (4.8, 23.8)]),
         (-34, [(3.4, 45.4), (6.4, 43.4), (7.6, 38.0), (6.0, 31.6), (3.4, 30.2)]),
         (-52, [(2.4, 44.2), (4.6, 42.8), (5.4, 39.6), (4.2, 35.8), (2.4, 34.8)]),
         (-79, [(1.8, 45.0), (3.6, 43.8), (4.2, 41.8), (3.2, 38.8), (1.8, 38.0)])]
GONDEL = [(16.0, [(0, 48.6), (3.8, 47.4), (4.8, 43.4), (3.6, 39.6), (0, 38.8)]),
          (10.0, [(0, 50.4), (4.6, 49.0), (5.8, 43.6), (4.4, 38.8), (0, 37.8)]),
          (-12.0, [(0, 50.8), (4.8, 49.2), (6.0, 43.6), (4.6, 38.6), (0, 37.6)]),
          (-27.0, [(0, 48.8), (3.8, 47.6), (4.8, 43.4), (3.6, 39.8), (0, 39.0)])]
GY = 13.4                                  # Abstand der Triebwerke von der Mitte


def ring(x, halb, y0=0.0):
    r = [Vector((x, y0 + y, z)) for y, z in halb]
    for y, z in reversed(halb):
        if y > 1e-6:
            r.append(Vector((x, y0 - y, z)))
    return r


def loft(ringe, art, fase=0.3, wo=None, **q):
    """Haut ueber mehrere gleich lange Ringe, beide Enden geschlossen."""
    bm = bmesh.new()
    R = [[bm.verts.new(p) for p in r] for r in ringe]
    n = len(R[0])
    for a, b in zip(R, R[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(R[0])
    bm.faces.new(R[-1])
    if wo:
        bm.transform(wo)
    return k.teil(bm, art, fase=fase, **q)


def punkt(plan, j, x, w, v, y0=0.0):
    """Ort auf der Haut: Laengsort x, Flaeche zwischen den Eckpunkten j und j + 1, w = 0..1 dazwischen, v = Seite."""
    for (xa, a), (xb, b) in zip(plan, plan[1:]):
        if xb <= x <= xa:
            t = (xa - x) / (xa - xb)
            p, q = (Vector(a[i]).lerp(Vector(b[i]), t) for i in (j, j + 1))
            r = p.lerp(q, w)
            return Vector((x, v * (y0 + r.x), r.y))
    raise ValueError(x)


def lage(plan, j, x, w, v, y0=0.0):
    """Lage auf der Haut: z heraus, x nach vorn."""
    p = punkt(plan, j, x, w, v, y0)
    a = punkt(plan, j, x + 0.5, w, v, y0) - punkt(plan, j, x - 0.5, w, v, y0)
    b = punkt(plan, j, x, min(w + 0.2, 1), v, y0) - punkt(plan, j, x, max(w - 0.2, 0), v, y0)
    n = a.cross(b)
    if n.dot(Vector((0, v, 0)) if abs(n.y) > abs(n.z) * 0.3 else Vector((0, 0, p.z - 36))) < 0:
        n = -n
    return auf(p, n, a)


def platte(S, plan, j, x0, x1, w0, w1, art, h=0.5, schrauben=2.4, y0=0.0, schraeg=0.0):
    """Panzerplatte, die der Haut folgt; fuer beide Seiten."""
    for v in (1, -1):
        M = lage(plan, j, (x0 + x1) / 2, (w0 + w1) / 2, v, y0)
        E = [M.inverted() @ punkt(plan, j, x, w, v, y0) for x, w in ((x0, w0), (x0 + schraeg, w1), (x1 + schraeg, w1), (x1, w0))]
        P = [(e.x, e.y) for e in E]
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) < 0:
            P = P[::-1]
        S.panzerplatte(M @ hin(z=-0.05), P, h, art, schrauben, r=0.16)


def zelle():
    S = Satz()
    loft([ring(x, h) for x, h in RUMPF], 'weiss', 0.3)
    # Platten: dunkler Bauch, helle Flanken, Hausfarbe an Nase, Tueren und Ausleger
    for a, b, art in ((67.4, 59.4, 'weiss'), (57.0, 43.4, 'team'), (40.6, 24.0, 'weiss'), (20.4, 5.0, 'weiss'), (0.6, -18.4, 'weiss')):
        platte(S, RUMPF, 1, b, a, 0.12, 0.90, art, schraeg=1.6)
    for a, b, art in ((67.0, 59.4, 'graphit'), (56.4, 43.4, 'weiss'), (40.6, 31.6, 'weiss'), (30.8, 23.6, 'team'), (20.6, 9.0, 'weiss'), (8.2, 3.2, 'graphit'), (0.6, -18.0, 'weiss')):
        if f.schaden() and a in (20.6,):
            continue
        platte(S, RUMPF, 2, b, a, 0.08, 0.90, art, schraeg=-1.4)
    for a, b in ((56, 43.6), (40.4, 24.0), (20.0, 4.0), (0.0, -18.0)):
        platte(S, RUMPF, 3, b, a, 0.10, 0.90, 'graphit', 0.4)
    for a, b in ((-21.6, -32.6), (-35.6, -50.4)):
        platte(S, RUMPF, 1, b, a, 0.10, 0.92, 'weiss', 0.4)
        platte(S, RUMPF, 2, b, a, 0.08, 0.92, 'weiss', 0.4)
        platte(S, RUMPF, 3, b, a, 0.10, 0.90, 'graphit', 0.35)
    for a, b, art in ((-53.4, -58.6, 'weiss'), (-59.4, -63.4, 'team'), (-64.2, -67.2, 'weiss'), (-68.0, -72.0, 'team'), (-72.8, -77.6, 'weiss')):
        for j in (0, 1, 2):                                    # Ringelung wie bei einer Hornisse
            platte(S, RUMPF, j, b, a, 0.08, 0.92, art, 0.4, 1.9)
    # Nase: drehbarer Sensorkopf mit Augen, Leuchtstreifen darueber
    S.dreh(hin(75.2, 0, 28.8) @ VORN, [(2.2, -0.6), (2.6, 0.0), (2.6, 1.0), (2.0, 1.6)], 'graphit', 24, False)
    k.kugel((77.6, 0, 28.6), 2.35, 'graphit', 22, 14, schicht='klein')
    for y, z, r in ((0.0, 29.4, 0.85), (-1.05, 27.9, 0.55), (1.05, 27.9, 0.55)):
        M = auf((77.6, 0, 28.6), (2.0, y, z - 28.6))
        S.dreh(M, [(r * 1.3, 2.0), (r * 1.3, 2.5), (r, 2.55)], 'stahl', 14, False)
        S.dreh(M, [(r, 2.35), (r * 0.6, 2.5), (0, 2.55)], 'glas', 14)
    for v in (1, -1):
        for x in (71.4, 66.0):
            M = lage(RUMPF, 1, x, 0.42, v)
            S.kasten(M @ hin(z=0.25), (4.6, 2.2, 0.6), 'graphit', 0.14)
            leuchte((0, 0, 0.6), (3.8, 1.1, 0.3), wo=M)
        # Staurohr, Landelicht, Warnempfaenger
        S.rohr([(66, v * 4.6, 26.4), (74, v * 5.0, 26.2), (80, v * 5.0, 26.2)], 0.24, 'stahl', 7)
        S.lampe(hin(60.0, v * 4.0, 23.2), 1.1, korb=False)
        M = lage(RUMPF, 2, 40.0, 0.5, v)
        S.dreh(M, [(1.6, 0), (1.6, 0.9), (1.2, 1.2), (0, 1.25)], 'graphit', 18)
        # Trittstufen und Griffe zu den beiden Kanzeln
        for x, w in ((46.0, 0.30), (46.0, 0.66), (17.0, 0.24), (17.0, 0.58)):
            M = lage(RUMPF, 2, x, w, v)
            S.kasten(M @ hin(z=0.4), (2.8, 1.1, 0.3), 'schwarz')
            S.griff(M @ hin(z=0.45), 2.4, 0.6, 0.14)
        S.leitung([tuple(punkt(RUMPF, 2, x, 0.99, v) + Vector((0, v * 0.4, 0))) for x in (40, 22, 2, -18)], 0.26, 'stahl', 3.4)
        M = lage(RUMPF, 2, -27, 0.5, v)
        S.gitter(M @ hin(z=0.35), 7.0, 4.0, 9, 'graphit')
        S.oese(lage(RUMPF, 3, -14, 0.4, v) @ hin(z=0.3))
        # Taeuschkoerper am Ausleger
        M = lage(RUMPF, 2, -43.0, 0.48, v)
        S.kasten(M @ hin(z=0.7), (9.0, 4.0, 1.3), 'graphit', 0.25)
        for i in range(6):
            for q in range(2):
                S.dreh(M @ hin(-3.4 + i * 1.36, -0.85 + q * 1.7, 1.3), [(0.56, 0), (0.56, 0.28), (0.42, 0.28), (0.42, 0.05), (0, 0.05)], 'stahl', 10)
        knochen(f'FLARE{1 if v > 0 else 2:02d}', (-43, v * 6.4, 37.5))
    leuchte((8, 0, 20.7), (9.0, 1.0, 0.4))
    S.antenne(hin(-40, 0, 44.6), 11, 0.08)
    S.kasten(hin(-60, 0, 45.4, kipp=2), (5.4, 0.8, 3.2), 'graphit', 0.25, (0.5, 0.7))
    S.kasten(hin(28, 0, 20.0), (4.6, 0.7, 2.6), 'graphit', 0.22, (1.0, 1.0))
    S.fertig()


def kanzel():
    """Zwei gestufte Glaskuppeln mit kraeftigen Rahmen: vorn der Schuetze, hinten erhoeht der Pilot."""
    S = Satz()
    vorn = [(60.0, [(1.4, 36.2), (2.6, 35.7), (4.0, 34.4)]), (49.0, [(2.6, 44.0), (5.0, 42.2), (7.2, 36.2)]), (36.5, [(3.0, 47.4), (5.6, 45.4), (8.2, 37.6)])]
    hint = [(38.0, [(2.8, 47.2), (5.2, 45.6), (8.0, 38.0)]), (28.0, [(3.4, 52.2), (6.0, 50.2), (9.0, 40.4)]), (12.0, [(3.4, 53.4), (6.2, 51.2), (9.8, 42.4)])]
    for plan in (vorn, hint):
        voll = [(x, h + [(h[-1][0] * 0.6, h[-1][1] - 2.4)]) for x, h in plan]
        loft([ring(x, h) for x, h in voll], 'glas', 0.12, schicht='klein')
        for v in (1, -1):
            for j, r in ((0, 0.34), (1, 0.42), (2, 0.62)):     # Laengsrahmen auf den Kanten
                S.rohr([(x, v * h[j][0], h[j][1]) for x, h in plan], r, 'weiss' if j else 'graphit', 8)
        for x, h in plan:                                      # Querspanten
            S.rohr([(x, y, z) for y, z in [(-a, b) for a, b in reversed(h)] + h], 0.52, 'weiss', 8)
        for (xa, a), (xb, b) in zip(plan, plan[1:]):           # Zwischenspanten
            m = [((p[0] + q[0]) / 2, (p[1] + q[1]) / 2) for p, q in zip(a, b)]
            S.rohr([((xa + xb) / 2, y, z) for y, z in [(-c, d) for c, d in reversed(m)] + m], 0.30, 'graphit', 7)
        for v in (1, -1):
            for x, _ in plan[1:2]:
                p = punkt(plan, 1, x - 4, 0.92, v)
                S.scharnier(auf(p + Vector((0, v * 0.3, 0)), (0, v, 0.4)), 2.2)
                S.griff(auf(punkt(plan, 1, x + 4, 0.86, v) + Vector((0, v * 0.3, 0)), (0, v, 0.4)), 2.0, 0.6)
    # Scheibenwischer, Haltegriff und Visier vor dem Schuetzen
    S.rohr([(60.4, 2.4, 36.6), (55.0, 1.0, 40.4)], 0.16, 'graphit', 5)
    S.dreh(hin(56, 0, 38.8) @ VORN, [(1.2, -2.2), (1.2, 1.8), (0.9, 1.8), (0.8, 1.2), (0, 1.2)], 'graphit', 14)
    S.fertig()


def triebwerke():
    S = Satz()
    # Getriebehaus hinter der Kanzel bis zum Mast
    haus = [(13, [(2.8, 53.0), (5.6, 51.0), (9.6, 43.0)]), (4, [(4.4, 57.0), (7.4, 54.6), (10.0, 44.0)]), (-12, [(4.4, 57.6), (7.2, 55.0), (9.6, 44.6)]), (-26, [(2.6, 52.6), (5.0, 50.6), (7.6, 44.4)]),
            (-40, [(1.0, 45.6), (2.2, 45.2), (3.4, 43.8)])]
    loft([ring(x, h + [(h[-1][0] * 0.6, h[-1][1] - 2)]) for x, h in haus], 'weiss', 0.3)
    platte(S, haus, 1, 5.0, 11.8, 0.12, 0.66, 'graphit', 0.45)
    platte(S, haus, 1, -11.0, 2.8, 0.10, 0.62, 'weiss', 0.5)
    platte(S, haus, 1, -24.6, -13.2, 0.12, 0.90, 'team', 0.5)
    S.gitter(auf((-19.5, 0, 55.5), (-0.33, 0, 0.94)), 8.0, 5.4, 9, 'graphit')
    S.geblaese(auf((-33.0, 0, 49.4), (-0.42, 0, 0.9)), 1.9, 1.0, 9, 'graphit')
    for v in (1, -1):
        plan = GONDEL if v > 0 else GONDEL
        loft([ring(x, h, v * GY) for x, h in plan], 'weiss', 0.35)
        for a, b, j, art in ((8.8, -3.0, 0, 'team'), (-4.0, -11.0, 0, 'weiss'), (8.8, -1.0, 1, 'weiss'), (-2.0, -11.0, 1, 'graphit'), (8.8, -11.0, 2, 'weiss'), (-13.4, -25.6, 1, 'weiss'), (-13.4, -25.6, 0, 'weiss')):
            M = None
            E = [punkt(plan, j, x, w, 1) for x, w in ((b, 0.10), (b, 0.90), (a, 0.90), (a, 0.10))]
            E = [Vector((p.x, v * (GY + p.y), p.z)) for p in E]
            m = sum(E, Vector()) / 4
            n = (E[2] - E[0]).cross(E[3] - E[1])
            if n.y * v < 0:
                n = -n
            M = auf(m, n)
            P = [((M.inverted() @ p).x, (M.inverted() @ p).y) for p in E]
            if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(P, P[1:] + P[:1])) < 0:
                P = P[::-1]
            S.panzerplatte(M @ hin(z=-0.05), P, 0.45, art, 2.2, r=0.16)
        # Einlauf: Lippe, dunkler Schacht, leuchtender Ring, Schaufeln
        E = hin(16.0, v * GY, 43.6) @ VORN
        S.dreh(E, [(3.2, -1.4), (4.4, -1.0), (4.9, 0.2), (4.6, 1.3), (3.9, 1.6), (3.4, 1.0), (3.2, -1.0)], 'graphit', 30, False)
        S.dreh(E @ hin(z=0.1), [(3.5, 0), (0, 0.01)], 'schwarz', 24, False)
        if an():
            drehteil([(3.35, 0.5), (3.35, 1.0), (2.95, 1.0), (2.95, 0.5)], 'licht', wo=E, seiten=26, zu=False, schicht='licht')
        for i in range(13):
            S.kasten(E @ hin(z=0.5, dreh=i * 360 / 13) @ hin(1.9, 0, 0, roll=36), (2.4, 0.9, 0.12), 'stahl')
        S.dreh(E, [(0.95, 0.2), (0.85, 1.4), (0.4, 2.2), (0, 2.5)], 'hell', 16)
        # Abgas nach hinten aussen, Hitze gluht darin
        A = auf((-27.4, v * GY, 43.6), (-1.0, v * 0.30, 0.16))
        S.duese(A, 3.7, 8.0)
        S.dreh(A @ hin(z=0.6), [(3.0, 0), (0, 0.01)], 'schwarz', 22, False)
        if an():
            drehteil([(2.7, 0.8), (1.5, 1.0), (1.5, 1.3), (2.7, 1.1)], 'licht', wo=A, seiten=22, zu=False, schicht='licht')
        S.dreh(A, [(1.0, 0.4), (0.9, 2.6), (0, 4.6)], 'stahl', 14)
        knochen(f'ABGAS{1 if v > 0 else 2:02d}', A @ Vector((0, 0, 5)))
        S.rohr([(-6, v * 20.0, 41.6), (-14, v * 20.2, 41.0), (-22, v * 18.8, 41.0)], 0.4, 'kupfer', 8, 5)
        S.deckel(auf((-7.0, v * (GY + 3.2), 50.3), (0, v * 0.30, 0.95)), 5.0, 2.8)
    # Mast mit Taumelscheibe
    S.dreh(hin(KOPF.x, 0, 0), [(5.4, 56.0), (5.4, 57.8), (4.2, 58.6), (2.6, 59.4), (2.6, 60.2)], 'graphit', 30, False)
    for i in range(14):
        S.bolzen(hin(KOPF.x, 0, 57.8, dreh=i * 360 / 14) @ hin(4.9, 0, 0), 0.24)
    if k.ZUSTAND['schaden'] == 2:
        S.dreh(hin(KOPF.x, 0, 0), [(1.4, 58), (1.4, 62.0), (0.8, 63.4), (0, 63.0)], 'stahl', 14)
    S.fertig()


def rotor(O=KOPF, kn='PROPELLER01'):
    """Hauptrotor am eigenen Knochen; O = Ort des Rotorkopfs."""
    knochen(kn, O)
    S = Satz(kn, wo=Matrix.Translation(O))
    S.dreh(hin(), [(1.5, -8.0), (1.5, -4.6), (3.4, -4.4), (3.6, -3.6), (2.4, -3.2), (1.7, -2.8), (1.7, -1.6), (4.6, -1.3), (5.0, -0.6), (5.0, 0.7), (4.4, 1.3), (3.2, 1.7), (2.8, 3.0), (1.6, 3.8), (0, 4.0)], 'graphit', 30)
    S.dreh(hin(), [(3.0, 1.8), (3.3, 2.0), (3.1, 2.6)], 'hell', 26, False)
    if an():
        drehteil([(5.05, -0.25), (5.05, 0.35)], 'licht', wo=Matrix.Translation(O), seiten=30, zu=False, schicht='licht', knochen=kn)
    for i in range(5):
        W = hin(dreh=i * 72)
        # Blattwurzel: Gabel, Lager, Daempfer, Stellstange
        for z in (-1.0, 1.0):
            S.kasten(W @ hin(6.6, 0, z), (5.6, 2.6, 0.6), 'stahl', 0.16)
        S.dreh(W @ hin(7.6, 0, -1.7), [(0.9, 0), (0.9, 3.4), (0.6, 3.7), (0, 3.7)], 'hell', 14)
        S.rohr([W @ Vector((8.0, 0, 0)), W @ Vector((14.0, 0, 0.1))], 1.25, 'graphit', 14)
        for x in (9.6, 11.0, 12.4):
            S.dreh(W @ hin(x) @ VORN, [(1.2, 0), (1.6, 0.05), (1.6, 0.55), (1.2, 0.6)], 'stahl', 16, False)
        S.rohr([W @ Vector((4.2, 2.6, 0.2)), W @ Vector((10.4, 2.0, 0.2))], 0.55, 'kupfer', 10)
        S.rohr([W @ Vector((3.2, -1.4, -4.0)), W @ Vector((8.6, -2.4, -0.4))], 0.34, 'stahl', 8)
        S.kasten(W @ hin(8.9, -1.7, -0.3), (1.4, 2.2, 0.7), 'stahl', 0.12)
        # Blatt: Profil, leicht verwunden, haengt durch, Spitze nach hinten gepfeilt
        def schnitt(r, tiefe, zurueck, dick, dreh, z):
            P = [(0.50, 0.0), (0.36, 0.42), (0.08, 0.50), (-0.30, 0.26), (-0.50, 0.04), (-0.50, -0.04), (-0.30, -0.16), (0.10, -0.38), (0.38, -0.30)]
            c, s = math.cos(math.radians(dreh)), math.sin(math.radians(dreh))
            aus = []
            for a, b in P:                                     # Drehsinn: von oben gegen den Uhrzeiger, Vorderkante bei +y
                y, h = a * tiefe - zurueck, b * dick
                aus.append(W @ Vector((r, y * c - h * s, z + y * s + h * c)))
            return aus
        T = Matrix.Translation(O)
        def stueck(art, *w, fase=0.0):
            loft([schnitt(*q) for q in w], art, fase, wo=T, knochen=kn)
        stueck('graphit', (13.0, 2.6, 0, 1.9, 9, 0.1), (18.0, 6.4, 0.4, 1.35, 9, 0.1), (24.0, 6.8, 0.5, 1.15, 8, 0.05), (56.0, 6.6, 0.5, 0.95, 4, -0.7))
        stueck('team', (56.0, 6.7, 0.5, 1.0, 4, -0.7), (62.0, 6.6, 0.5, 0.95, 3.5, -0.95))
        stueck('graphit', (62.0, 6.6, 0.5, 0.92, 3.5, -0.95), (68.0, 6.4, 0.7, 0.85, 3, -1.2), (FLUEGEL - 1.0, 4.2, 3.6, 0.6, 3, -1.9), (FLUEGEL, 2.4, 4.9, 0.4, 3, -2.2))
        def kante(r, tiefe, zurueck, dreh, z):                 # Schutzkante aus Metall auf der Vorderkante
            c, s = math.cos(math.radians(dreh)), math.sin(math.radians(dreh))
            y = tiefe * 0.49 - zurueck
            return W @ Vector((r, y * c, z + y * s))
        S.rohr([kante(24.0, 6.8, 0.5, 8, 0.05), kante(40.0, 6.7, 0.5, 6, -0.325), kante(55.6, 6.6, 0.5, 4, -0.7)], 0.24, 'hell', 8)
        for x in (20.0, 21.6, 23.2):
            for y in (-1.6, 1.6):
                S.bolzen(W @ hin(x, y, 0.42, roll=8), 0.2)
        if an():
            leuchte((FLUEGEL - 0.4, -3.6, -1.7), (0.7, 2.4, 0.7), wo=T @ W, knochen=kn)
            leuchte((52.4, 0, -0.12), (4.8, 0.5, 0.25), wo=T @ W, knochen=kn)
    S.fertig()


def heck(wrack):
    S = Satz()
    # Mantel der Heckschraube: dicker Ring, innen gerundet
    M = Matrix.Translation(HECK) @ SEITE
    drehteil([(9.2, -3.8), (10.4, -4.4), (12.6, -4.0), (13.4, -2.6), (13.4, 2.6), (12.6, 4.0), (10.4, 4.4), (9.2, 3.8), (8.9, 0)], 'weiss', wo=M, seiten=44, a1=359.99, zu=False)
    for u in (1, -1):
        W = M @ (hin() if u > 0 else hin(roll=180))
        S.dreh(W, [(9.3, 3.7), (9.4, 4.5), (10.0, 4.7), (10.6, 4.5), (10.6, 4.2)], 'team' if u > 0 else 'team', 40, False)
        for i in range(24):
            S.bolzen(W @ hin(dreh=i * 15) @ hin(11.6, 0, 4.2), 0.2)
        if an():
            drehteil([(8.95, 3.3), (9.1, 3.75)], 'licht', wo=W, seiten=40, zu=False, schicht='licht')
    for i in range(12):                                        # Bleche rund um den Mantel, ausser wo Flossen und Ausleger sitzen
        if i in (0, 3, 4, 9):
            continue
        q = math.radians(i * 30)
        o = Vector((math.cos(q), 0, math.sin(q)))
        S.panzerplatte(auf(HECK + o * 13.25, o, (0, 1, 0)), [(-2.3, -3.1), (2.3, -3.1), (2.3, 3.1), (-2.3, 3.1)], 0.45, 'graphit' if i % 3 else 'weiss', 1.7, r=0.16)
    for i in range(3):                                         # Streben mit Lagernabe
        S.kasten(M @ hin(z=-2.6, dreh=30 + i * 120) @ hin(5.4, 0, 0, roll=12), (7.6, 1.2, 0.8), 'graphit', 0.2)
    S.dreh(M, [(2.4, -4.0), (2.6, -3.4), (2.6, -1.4), (0, -1.4)], 'graphit', 22)
    knochen('HECKROTOR', HECK)
    if not wrack:
        R = Satz('HECKROTOR', wo=Matrix.Translation(HECK))
        R.dreh(SEITE, [(2.2, -1.2), (2.4, 0.6), (1.7, 1.8), (0, 2.4)], 'stahl', 22)
        for i in range(10):
            R.kasten(SEITE @ hin(dreh=i * 36) @ hin(5.3, 0, 0.2, roll=32), (6.6, 2.0, 0.28), 'hell' if i % 5 else 'kupfer', 0.08, (1.0, 0.7))
        R.fertig()
        k.quader(tuple(HECK), (4.4, 0.6, 4.4), 'graphit', 0.1, knochen='HECKROTOR')
    # Uebergang Ausleger - Mantel, Seitenflosse, Kielflosse mit Sporn
    f.wange([(-74, 45.2), (-74, 38.4), (-78.5, 36.8), (-78.5, 48.8)], -2.6, 2.6, 'weiss', 0.4)
    def flosse(profil, dick, art='weiss'):
        f.wange(profil, -dick, dick, art, 0.4)
    flosse([(-80.6, 54.0), (-98.4, 53.4), (-108.4, 77.0), (-98.6, 77.0)], 1.5)
    flosse([(-100.4, 54.6), (-103.6, 53.8), (-111.4, 74.0), (-108.6, 74.6)], 1.0, 'graphit')                  # Ruder
    flosse([(-84.0, 32.6), (-97.4, 33.4), (-103.0, 22.6), (-97.4, 22.6)], 1.3)
    S.rohr([(-97.6, 0, 22.9), (-103.4, 0, 22.6), (-106.0, 0, 23.8)], 0.7, 'stahl', 10)
    for v in (1, -1):
        A = auf((-95.4, v * 1.5, 65), (0, v, 0))
        P = [(-88.0, 57.0), (-97.4, 57.0), (-103.0, 70.4), (-96.6, 70.4)]
        S.panzerplatte(A, [((A.inverted() @ Vector((x, v * 1.5, z))).x, (A.inverted() @ Vector((x, v * 1.5, z))).y) for x, z in (P if v < 0 else P[::-1])][::-1], 0.4, 'team', 2.2, r=0.16)
        for z in (58.0, 66.0, 72.0):
            S.scharnier(auf((-100.6 - (z - 58) * 0.40, v * 1.2, z), (0, v, 0), (0, 0, 1)), 1.8)
        # Hoehenleitwerk oben an der Flosse
        def quer(y, x0, x1, z, d):
            return [Vector((x0, v * y, z)), Vector((x0 - (x0 - x1) * 0.3, v * y, z + d)), Vector((x1, v * y, z + 0.1)), Vector((x0 - (x0 - x1) * 0.3, v * y, z - d))]
        if not (wrack and v < 0):
            loft([quer(0.6, -97.4, -108.0, 76.4, 1.0), quer(17.0, -102.6, -109.6, 75.6, 0.6)], 'weiss', 0.16)
            loft([quer(17.0, -102.2, -110.0, 75.6, 0.9), quer(20.0, -103.8, -110.0, 75.2, 0.5)], 'team', 0.16)
            f.wange([(-101.0, 73.0), (-110.6, 72.4), (-112.4, 78.6), (-105.6, 78.8)], v * 20.0, v * 20.9, 'graphit', 0.2)
            leuchte((-112.0, v * 20.4, 75.4), (0.5, 0.5, 5.0))
            S.kasten(hin(-107.6, v * 9.0, 76.6, kipp=-2), (2.4, 13.4, 0.3), 'graphit', 0.08)
    S.lampe(auf((-108.6, 0, 78.0), (0, 0, 1), (-1, 0, 0)), 0.8, korb=False)
    S.antenne(hin(-103.0, 0, 77.0), 7, 0.1)
    S.fertig()


def fluegel(wrack):
    S = Satz()
    nr = {1: iter((1, 3, 5)), -1: iter((2, 4, 6))}
    for v in (1, -1):
        def quer(y, x0, x1, z, d):
            t = x0 - x1
            return [Vector((x0, v * y, z)), Vector((x0 - t * 0.22, v * y, z + d)), Vector((x0 - t * 0.7, v * y, z + d * 0.7)), Vector((x1, v * y, z)), Vector((x0 - t * 0.6, v * y, z - d * 0.8)), Vector((x0 - t * 0.2, v * y, z - d))]
        if wrack and v > 0:
            loft([quer(9, 6, -16, 35.6, 1.9), quer(17, 4, -15.4, 34.0, 1.6)], 'weiss', 0.25)
            for _ in range(3):
                knochen(f'WEAPONB{next(nr[v]):02d}', (12, v * 32, 28))
            continue
        loft([quer(9, 6, -16, 35.6, 1.9), quer(38, -1.6, -14.6, 32.4, 1.1)], 'weiss', 0.25)
        loft([quer(38, -1.2, -15.0, 32.4, 1.4), quer(40.6, -3.4, -14.4, 32.1, 0.8)], 'team', 0.2)
        for y0, y1, art in ((13.4, 19.0, 'weiss'), (20.4, 27.0, 'team'), (28.4, 36.6, 'weiss')):
            m = (y0 + y1) / 2
            z = 35.6 - (m - 9) * 3.2 / 29
            S.panzerplatte(auf((-5.6 - (m - 9) * 0.1, v * m, z + 1.55 - (m - 9) * 0.022), (0.05, v * 0.12, 1)), [(-5.0, -(y1 - y0) / 2), (4.6, -(y1 - y0) / 2), (4.6, (y1 - y0) / 2), (-5.0, (y1 - y0) / 2)], 0.4, art, 2.2, r=0.16)
        for y in (15.0, 22.0, 31.0):
            S.scharnier(hin(-13.6, v * y, 34.8 - (y - 9) * 0.1, dreh=90), 2.4)
        S.leitung([(-12.4, v * 12, 36.6), (-12.8, v * 24, 35.2), (-12.6, v * 36, 33.6)], 0.22, 'kupfer', 3.0)
        # aussen: Raketenwerfer mit drei dicken Rohren
        P = hin(0, v * 31.6, 26.6)
        S.kasten(P @ hin(-6.0, 0, 4.2), (12.0, 2.2, 4.4), 'graphit', 0.3)
        f.koerper([(15.0, 0), (15.0, 3.0), (11.0, 6.0), (-17.0, 6.0), (-20.0, 4.6), (-20.0, 0)], [(20.6, 0.9, 0), (22.0, 0, 0), (30.2, 0, 0), (31.4, 0.9, 0)], 'weiss', 0.25, wo=hin(0, v * 31.6, 0))
        S.panzerplatte(auf((-3.0, v * 37.7, 26.2), (0, v, 0)), [(-12.0, -3.2), (11.0, -3.2), (12.6, 0), (11.0, 3.2), (-12.0, 3.2)], 0.5, 'team', 2.4, r=0.18)
        S.panzerplatte(hin(-3.0, v * 31.6, 31.3), [(-13.0, -4.4), (10.0, -4.4), (13.4, -2.4), (13.4, 2.4), (10.0, 4.4), (-13.0, 4.4)], 0.4, 'graphit', 2.4, r=0.18)
        S.deckel(hin(8.4, v * 31.6, 31.7), 4.6, 4.6)
        for i in range(4):
            S.kasten(auf((-14.6 + i * 1.2, v * 37.9, 26.2), (0, v, 0)) @ hin(z=0.5, dreh=20), (0.5, 4.6, 0.2), 'gelb')
        S.panzerplatte(auf((-3.0, v * 25.5, 26.2), (0, -v, 0)), [(-12.0, -3.2), (12.0, -3.2), (12.0, 3.2), (-12.0, 3.2)], 0.4, 'weiss', 2.4, r=0.18)
        leuchte((-3.0, v * 38.0, 21.8), (18.0, 0.4, 0.5))
        for dy, dz in ((-2.9, 28.0), (2.9, 28.0), (0, 23.4)):
            X = hin(0, v * (31.6 + dy), dz) @ VORN
            S.dreh(X, [(2.7, 11.0), (2.7, 17.0), (2.4, 17.8), (2.05, 17.8), (2.0, 12.0)], 'graphit', 24, False)
            S.dreh(X @ hin(z=12.0), [(2.05, 0), (0, 0.01)], 'schwarz', 20, False)
            for i in range(8):
                S.bolzen(X @ hin(z=16.0, dreh=i * 45) @ hin(2.7, 0, 0, kipp=90), 0.16)
            if an():                                           # leuchtender Suchkopf der Rakete im Rohr
                drehteil([(1.45, 13.0), (1.45, 15.6), (1.1, 16.8), (0.5, 17.5), (0, 17.6)], 'licht', wo=X, seiten=16, schicht='licht')
            S.dreh(X, [(1.75, 12.6), (1.75, 14.2), (1.46, 14.4)], 'hell', 20, False)
            S.dreh(hin(-20.0, v * (31.6 + dy), dz) @ Matrix.Rotation(-1.5708, 4, 'Y'), [(2.2, -0.4), (2.3, 0.8), (1.9, 1.0), (1.7, 0.1), (0, 0.1)], 'graphit', 20)
            n = f'WEAPONB{next(nr[v]):02d}'
            knochen(n, (19, v * (31.6 + dy), dz), dreh=v * 24)         # die Rakete startet entlang dieser Achse: schraeg nach aussen
        # innen: Plasmaspeicher, aus dem die Kinnkanone versorgt wird
        X = hin(0, v * 19.6, 28.4) @ VORN
        S.kasten(hin(-6.0, v * 19.6, 32.2), (9.0, 1.8, 3.4), 'graphit', 0.3)
        drehteil([(0, -18.6), (1.6, -18.2), (3.3, -14.0), (3.6, -11), (3.6, 5.0), (3.2, 8.6), (1.9, 11.4), (0, 12.4)], 'weiss', wo=X, seiten=28)
        for a in (-9.0, -4.0, 1.0):
            S.dreh(X @ hin(z=a), [(3.6, -0.4), (4.1, -0.3), (4.1, 1.5), (3.6, 1.6)], 'graphit', 28, False)
        for a in (-6.6, -1.6):
            if an():
                drehteil([(3.72, a), (3.72, a + 1.3)], 'licht', wo=X, seiten=26, zu=False, schicht='licht')
        for i in range(3):
            S.kasten(X @ hin(dreh=60 + i * 120) @ hin(3.6, 0, -15.0), (4.2, 0.35, 4.6), 'graphit', 0.1, (0.7, 1.0))
        S.rohr([(8, v * 18.8, 30.4), (12, v * 15.4, 31.0), (16, v * 11.8, 30.0)], 0.6, 'gummi', 9, 6)
    S.fertig()


def kinnkanone(wrack):
    knochen('TURRET', KINN)
    knochen('TURRETEL', NEIG, 'TURRET')
    T = dict(knochen='TURRET')
    S = Satz('TURRET')
    drehteil([(6.0, 23.0), (6.0, 21.4), (5.2, 20.4), (0, 20.4)], 'graphit', wo=hin(KINN.x), seiten=34, **T)
    for i in range(16):
        S.bolzen(hin(KINN.x, 0, 21.6, dreh=i * 22.5) @ hin(6.0, 0, 0, kipp=90), 0.2)
    if an():
        drehteil([(6.05, 22.0), (6.05, 22.5)], 'licht', wo=hin(KINN.x), seiten=34, zu=False, schicht='licht', **T)
    for v in (1, -1):
        f.wange([(43.4, 20.8), (43.8, 15.0), (45.4, 13.4), (48.6, 13.4), (50.4, 15.0), (50.8, 20.8)], v * 3.4, v * 5.0, 'weiss', 0.25, 0.05, **T)
        S.gelenk((NEIG.x, v * 4.9, NEIG.z), 1.9, 0.6)
    S.fertig()
    E = dict(knochen='TURRETEL')
    L = Satz('TURRETEL')
    f.rumpf([(54.0, 18.4, 2.9), (55.0, 16.6, 3.0), (54.0, 14.6, 2.9), (43.0, 13.8, 3.1), (39.6, 15.4, 2.7), (39.6, 18.2, 2.7), (43.0, 19.6, 3.1)], 'weiss', 0.3, **E)
    L.panzerplatte(hin(48.6, 0, 19.0, kipp=6), [(-5.0, -2.0), (4.6, -2.0), (4.6, 2.0), (-5.0, 2.0)], 0.45, 'team', 1.9, r=0.15)
    for i in range(5):
        L.kasten(hin(41.4 + i * 0.95, 0, 13.7), (0.5, 4.6, 0.8), 'graphit', 0.1)
    L.lampe(hin(55.6, 0, 19.6), 0.9, korb=False)
    L.fertig()
    for i, y in enumerate((1.55, -1.55)):
        n = f'BARREL{i + 1:02d}'
        knochen(n, (54, y, 16.6), 'TURRETEL')
        knochen(f'WEAPONA{i + 1:02d}', (73.4, y, 16.6), n)
        W = Matrix()
        if wrack:
            W = Matrix.Translation(NEIG) @ Matrix.Rotation(0.25, 4, 'Y') @ Matrix.Translation(-NEIG)
        X = W @ hin(0, y, 16.6) @ VORN
        drehteil([(1.2, 53), (1.2, 60), (0.85, 60.6), (0.85, 72.0)], 'graphit', wo=X, seiten=18, knochen=n)
        B = Satz(n)
        for a in range(6):
            B.dreh(X @ hin(z=55.6 + a * 0.8), [(1.15, 0), (1.45, 0.05), (1.45, 0.4), (1.15, 0.45)], 'stahl', 18, False)
        for a in (62.0, 65.0, 68.0):                           # Beschleunigerringe
            B.dreh(X @ hin(z=a), [(0.85, 0), (1.4, 0.15), (1.4, 0.5), (1.2, 0.6), (1.2, 1.1), (1.4, 1.2), (1.4, 1.55), (0.85, 1.7)], 'hell', 18, False)
            if an():
                drehteil([(1.24, a + 0.6), (1.24, a + 1.1)], 'licht', wo=X, seiten=16, zu=False, schicht='licht', knochen=n)
        B.dreh(X, [(0.9, 70.4), (1.5, 70.8), (1.5, 73.0), (1.2, 73.4), (0.7, 73.4), (0.6, 71.0), (0, 71.0)], 'weiss', 18, False)
        B.fertig()
        if not wrack:
            f.muendungsfeuer((73.0, y, 16.6), 15, 9, n, i + 1)


def fahrwerk():
    """Kurze verkleidete Beine; TIEF legt danach den ganzen Hubschrauber auf die Raeder."""
    S = Satz()
    b = -TIEF
    for v in (1, -1):
        R = Vector((-14, v * 14.4, b + 4.6))
        S.feder((-12.5, v * 9.2, 25.0), (-14, v * 11.4, b + 7.2), 1.2, 'stahl', 5)
        f.wange([(4, 24.6), (-6, 24.6), (-17.4, b + 6.6), (-17.0, b + 3.0), (-12.6, b + 2.6)], v * 8.8, v * 11.4, 'weiss', 0.4)       # verkleidete Schwinge
        S.panzerplatte(auf((-6.6, v * 11.45, 17.6), (0, v, 0), (0.62, 0, 0.78)), [(-4.4, -2.2), (4.4, -2.6), (4.4, 2.6), (-4.4, 2.2)], 0.4, 'graphit', 2.0, r=0.16)
        S.rohr([(-14, v * 10.6, b + 4.6), (-14, v * 14.4, b + 4.6)], 0.9, 'stahl', 12)
        Q = Satz(wo=Matrix.Translation(R))
        Q.strassenrad(v, 4.6, 3.4, 'hell', 18)
        Q.fertig()
        drehteil([(3.8, -1.2), (3.8, 1.2)], 'graphit', wo=Matrix.Translation(R) @ SEITE, seiten=16)
        S.kasten(hin(-14, v * 14.2, b + 10.0), (7.0, 4.0, 0.6), 'weiss', 0.16, (0.8, 1))
        S.leitung([(1.0, v * 11.7, 22.0), (-13.0, v * 11.7, b + 7.6)], 0.2, 'gummi', 3.0)
    k.walze((25, 0, 23), (25, 0, b + 4), 1.0, 'graphit', seiten=12)
    S.feder((25, 0, 22.4), (25, 0, b + 6.4), 1.3, 'stahl', 4)
    S.kasten(hin(25, 0, b + 6.2), (2.2, 5.0, 1.4), 'graphit', 0.25)
    S.kasten(hin(25, 0, b + 4.6), (1.2, 2.6, 2.4), 'graphit', 0.2)
    for v in (1, -1):
        S.panzerplatte(auf((25, v * 3.6, 18.4), (0, v, 0)), [(-5.0, -2.6), (4.0, -2.6), (5.0, 2.6), (-5.0, 2.6)], 0.4, 'weiss', 2.0, r=0.14)     # Klappen des Bugrads
        Q = Satz(wo=Matrix.Translation((25, v * 2.5, b + 3.5)))
        Q.strassenrad(v, 3.5, 2.2, 'hell', 16)
        Q.fertig()
    S.fertig()


def versetze(M):
    """Alles bisher Gebaute samt Knochen bewegen."""
    for o, _, _ in k.TEILE:
        o.data.transform(M)
    for n, (eltern, ort) in list(k.KNOCHEN.items()):
        k.KNOCHEN[n] = (eltern, M @ ort)


def bewegung():
    def dreh(achse, runden):
        w = [math.pi * runden * b / BILDER for b in range(BILDER)]
        return [(0, 0, math.sin(a), math.cos(a)) if achse == 'z' else (0, math.sin(a), 0, math.cos(a)) for a in w]
    return BILDER, [('PROPELLER01', k.w.ANIM_CHANNEL_Q, dreh('z', 4)), ('HECKROTOR', k.w.ANIM_CHANNEL_Q, dreh('y', 6))]


def baue(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden)
    wrack = schaden == 2
    zelle()
    kanzel()
    triebwerke()
    if not wrack:
        rotor()
    heck(wrack)
    fluegel(wrack)
    kinnkanone(wrack)
    if not wrack:
        fahrwerk()
    f.rauch((-20, 6, 50), (-58, 0, 44), (30, -4, 40))
    if not wrack:
        for v in (1, -1):
            schrift('H-07', lage(RUMPF, 2, -8.5, 0.62, v) @ hin(z=0.1, dreh=0 if v < 0 else 180), 3.0)
    if wrack:                                                  # liegt auf dem Bauch, zur Seite geneigt, Nase im Boden
        versetze(Matrix.Translation((8, 0, -18.5)) @ Matrix.Rotation(0.20, 4, 'X') @ Matrix.Rotation(0.07, 4, 'Y'))
    else:
        versetze(Matrix.Translation((8, 0, TIEF)))


if __name__ == '__main__':
    f.haupt('JGMHOR', baue, bewegung, dict(abstand=330, hoehe=36, winkel=40, neig=26), mass=MASS)
