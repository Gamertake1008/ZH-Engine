"""Die zwei Kampflaeufer von General Mercer: Atlas (zwei Beine) und Super-Mech (vier Beine).

  blender -b --factory-startup -P atlas.py -- <Ordner> <Zustand 0|1|2> 0 [groesse] [proben] [schaubild.png]           Modelle JGMATL, JGMATLD, JGMATLE
  blender -b --factory-startup -P supermech.py -- ...                                                                   Modelle JGMSUP, JGMSUPD, JGMSUPE

Beide muessen durch das Tor der Waffenfabrik passen: 36 breit, 27 hoch (Spieleinheiten); darum eigene Massstaebe.
Die Bewegung im Modell ist ein ganzer Schrittzyklus. In Bild 0 stehen alle Fuesse am Boden; das letzte Bild
gleicht dem ersten. Beim Anhalten geht das Spiel den Zyklus zu Ende (WaitForStateToFinishIfPossible) und setzt die Fuesse dann mit der
zweiten Bewegung (Endung H) in die Ruhehaltung; rueckwaerts abgespielt ist sie das Losgehen.
Knochen: BECKEN wippt, OBER/UNTER/FUSS 01.. sind die Beine, TURRET01 dreht, BARREL01/02 stossen zurueck, TURRETMS01/02 Muendungen.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import fahrwerk as f  # noqa: E402
from baukasten import Matrix, Vector, drehteil, knochen, kugel, quader, zug  # noqa: E402
from detail import Satz, auf, hin  # noqa: E402
from feinheit import schrift  # noqa: E402
from laserfahrzeug import umriss  # noqa: E402
from teile import an, leuchte  # noqa: E402

VORN = Matrix.Rotation(1.5708, 4, 'Y')
BILDER = 41


class Bein:
    """Zweigliedriges Bein in der x-z-Ebene; knick = -1 Knie nach hinten, 1 nach vorn; versatz = Lage im Schrittzyklus."""

    def __init__(self, nr, huefte, l1, l2, knick, versatz, dick, stand=0.0, knoechel=6.0):
        self.nr, self.h, self.l1, self.l2, self.knick, self.versatz, self.d, self.a = nr, Vector(huefte), l1, l2, knick, versatz, dick, knoechel
        self.stand = stand                                     # so weit steht der Fuss vor der Huefte

    def fuss(self):
        return Vector((self.h.x + self.stand, self.h.y, self.a))

    def knie(self, h, a):
        d = a - h
        l = min(d.length, self.l1 + self.l2 - 0.05)
        c = (self.l1 ** 2 + l ** 2 - self.l2 ** 2) / (2 * self.l1 * l)
        w = math.acos(max(-1, min(1, c))) * -self.knick
        e = d.normalized()
        return h + self.l1 * Vector((e.x * math.cos(w) + e.z * math.sin(w), 0, -e.x * math.sin(w) + e.z * math.cos(w)))

    def knochen(self, tief=0.0):
        h = self.h - Vector((0, 0, tief))
        a = self.fuss()
        kn = self.knie(h, a)
        knochen(f'OBER{self.nr:02d}', h, 'BECKEN')
        knochen(f'UNTER{self.nr:02d}', kn, f'OBER{self.nr:02d}')
        knochen(f'FUSS{self.nr:02d}', a, f'UNTER{self.nr:02d}')
        return h, kn, a


def winkel(v):
    return math.atan2(-v.x, -v.z)


def strecke(a, b):
    """Lage mit z von a nach b, y = Querachse."""
    z = (b - a).normalized()
    y = Vector((0, 1, 0))
    x = y.cross(z).normalized()
    return Matrix(((x.x, y.x, z.x, a.x), (x.y, y.y, z.y, a.y), (x.z, y.z, z.z, a.z), (0, 0, 0, 1)))


def bein(b, zehen, tief=0.0):
    """Netze eines Beins: Hueftgelenk, gepanzerter Oberschenkel, Schienbein mit Hydraulik und Leitungen, gegliederter Fuss."""
    h, kn, a = b.knochen(tief)
    v = 1 if h.y > 0 else -1
    nO, nU, nF = (f'{n}{b.nr:02d}' for n in ('OBER', 'UNTER', 'FUSS'))
    O, U, F = dict(knochen=nO), dict(knochen=nU), dict(knochen=nF)
    A, B_, C = Satz(nO), Satz(nU), Satz(nF)
    d = b.d
    M, N = strecke(h, kn), strecke(kn, a)                      # z zum naechsten Gelenk, +x = hinten
    # Oberschenkel: Traeger, vorn und aussen Panzerschalen mit Fuge, hinten Zylinder
    A.gelenk(h, d * 1.12, d * 1.12)
    zug([((0, 0, 0), d * 0.72, d * 0.80), ((0, 0, b.l1 * 0.5), d * 0.66, d * 0.72), ((0, 0, b.l1), d * 0.56, d * 0.55)], 'graphit', seiten=10, eck=0.5, quer=(0, 1, 0), wo=M, **O)
    if not (f.schaden() and b.nr == 2):
        f.koerper([(d * 1.02, d * 0.52), (d * 0.62, d * 0.98), (-d * 0.55, d * 0.98), (-d * 1.10, d * 0.55)], [(b.l1 * 0.18, d * 0.22, 0), (b.l1 * 0.30, 0, 0), (b.l1 * 0.62, 0, 0), (b.l1 * 0.84, d * 0.28, 0)], 'weiss', 0.22, wo=M, **O)
        P = M @ hin(0, v * d * 0.98, b.l1 * 0.46) @ Matrix.Rotation(math.radians(-90 * v), 4, 'X')
        A.panzerplatte(P, [(-d * 0.46, -b.l1 * 0.15), (d * 0.52, -b.l1 * 0.15), (d * 0.52, b.l1 * 0.15), (-d * 0.46, b.l1 * 0.15)], d * 0.12, 'team', d * 0.45, r=0.17)
        V = M @ hin(-d * 1.08, 0, b.l1 * 0.46) @ Matrix.Rotation(math.radians(-90), 4, 'Y')
        A.panzerplatte(V, [(-b.l1 * 0.15, -d * 0.48), (b.l1 * 0.15, -d * 0.48), (b.l1 * 0.15, d * 0.48), (-b.l1 * 0.15, d * 0.48)], d * 0.12, 'weiss', d * 0.42, r=0.17)
    for u in (-1, 1):
        A.rohr([M @ Vector((d * 0.98, u * d * 0.36, b.l1 * 0.06)), M @ Vector((d * 0.96, u * d * 0.36, b.l1 * 0.52))], d * 0.21, 'graphit', 12)
        A.rohr([M @ Vector((d * 0.96, u * d * 0.36, b.l1 * 0.48)), M @ Vector((d * 0.62, u * d * 0.36, b.l1 * 0.92))], d * 0.12, 'stahl', 10)
    A.rohr([M @ Vector(p) for p in ((d * 0.5, -v * d * 0.9, 0), (d * 0.8, -v * d * 1.0, b.l1 * 0.4), (d * 0.5, -v * d * 0.8, b.l1 * 0.8), (d * 0.2, -v * d * 0.7, b.l1))], d * 0.10, 'gummi', 7, 6)
    # Knie: Trommel mit Kappe
    B_.gelenk(kn, d * 0.84, d * 0.98)
    if an():
        for u in (1, -1):
            drehteil([(d * 0.26, d * 0.99), (0, d * 1.0)], 'licht', wo=auf(kn, (0, u, 0)), seiten=14, schicht='licht', **U)
    zug([((0, 0, 0), d * 0.46, d * 0.50), ((0, 0, b.l2 * 0.5), d * 0.42, d * 0.46), ((0, 0, b.l2), d * 0.36, d * 0.36)], 'graphit', seiten=10, eck=0.5, quer=(0, 1, 0), wo=N, **U)
    f.koerper([(d * 0.72, d * 0.42), (d * 0.40, d * 0.74), (-d * 0.48, d * 0.74), (-d * 0.96, d * 0.36)], [(b.l2 * 0.14, d * 0.26, 0), (b.l2 * 0.26, 0, 0), (b.l2 * 0.50, d * 0.05, d * 0.04), (b.l2 * 0.80, d * 0.30, d * 0.16)], 'weiss', 0.2, wo=N, **U)
    V = N @ hin(-d * 0.93, 0, b.l2 * 0.38) @ Matrix.Rotation(math.radians(-90), 4, 'Y')
    B_.panzerplatte(V, [(-b.l2 * 0.12, -d * 0.32), (b.l2 * 0.14, -d * 0.32), (b.l2 * 0.14, d * 0.32), (-b.l2 * 0.12, d * 0.32)], d * 0.12, 'weiss', d * 0.36, r=0.16)
    B_.gitter(N @ hin(0, v * d * 0.72, b.l2 * 0.38) @ Matrix.Rotation(math.radians(-90 * v), 4, 'X'), d * 0.62, b.l2 * 0.18, 4, 'graphit', quer=True, tief=0.35)
    for u in (-1, 1):                                          # Wadenzylinder zum Knoechel
        B_.rohr([N @ Vector((d * 0.86, u * d * 0.34, b.l2 * 0.10)), N @ Vector((d * 0.80, u * d * 0.34, b.l2 * 0.56))], d * 0.18, 'graphit', 12)
        B_.rohr([N @ Vector((d * 0.80, u * d * 0.34, b.l2 * 0.52)), N @ Vector((d * 0.46, u * d * 0.34, b.l2 * 0.97))], d * 0.10, 'stahl', 10)
        B_.rohr([N @ Vector(p) for p in ((d * 0.2, u * d * 0.6, 0), (d * 0.5, u * d * 0.86, b.l2 * 0.3), (d * 0.3, u * d * 0.62, b.l2 * 0.8), (0, u * d * 0.4, b.l2 * 0.98))], d * 0.08, 'gummi', 6, 6)
    B_.kasten(N @ hin(d * 0.84, 0, b.l2 * 0.12), (d * 0.4, d * 1.1, d * 0.4), 'graphit', d * 0.08)
    # Fuss: Knoechel, Spann, Zehen aus zwei Gliedern mit Krallen
    C.gelenk(a, d * 0.62, d * 0.80)
    B = Matrix.Translation((a.x, a.y, 0))
    drehteil([(d * 1.28, 0.5), (d * 1.34, 0.9), (d * 1.34, b.a * 0.28), (d * 0.98, b.a * 0.52), (d * 0.56, b.a * 0.70), (0, b.a * 0.74)], 'weiss', wo=B, seiten=10, fase=0.18, **F)
    C.dreh(B, [(d * 1.36, 0.0), (d * 1.38, 0.6), (d * 1.2, 0.7)], 'gummi', 20, False)
    for i in range(10):
        C.bolzen(B @ hin(dreh=i * 36 + 18) @ hin(d * 1.14, 0, b.a * 0.40, kipp=30), 0.2)
    for u in (-1, 1):
        C.kasten(B @ hin(0, u * d * 0.66, b.a * 0.66), (d * 0.9, d * 0.24, b.a * 0.6), 'graphit', d * 0.08, (0.6, 1.0))
    for w in zehen:
        W = B @ hin(dreh=w * v)
        zug([((d * 0.9, 0, b.a * 0.34), d * 0.44, b.a * 0.24), ((d * 1.75, 0, b.a * 0.27), d * 0.40, b.a * 0.22), ((d * 2.4, 0, 1.0), d * 0.26, 0.8)], 'graphit', seiten=8, eck=0.4, quer=(0, 1, 0), wo=W, **F)
        C.kasten(W @ hin(d * 1.42, 0, b.a * 0.54, kipp=9), (d * 0.86, d * 0.80, 0.7), 'weiss', 0.16)
        for u in (-1, 1):
            C.bolzen(W @ hin(d * 1.2, u * d * 0.26, b.a * 0.56 + 0.3, kipp=9), 0.17)
            C.kasten(W @ hin(d * 2.55, u * d * 0.15, 0.75, kipp=112), (0.9, d * 0.18, d * 0.62), 'stahl', 0.1, (0.3, 0.7))
        C.gelenk(W @ Vector((d * 1.95, 0, b.a * 0.27)), b.a * 0.20, d * 0.46, W.to_3x3().col[1])
        C.rohr([W @ Vector((d * 0.72, 0, b.a * 0.78)), W @ Vector((d * 1.7, 0, b.a * 0.62))], d * 0.09, 'stahl', 8)
    A.fertig()
    B_.fertig()
    C.fertig()


def schritt(beine, weite, hub, auf, wippen, zahl, halt=16):
    """Schrittzyklus: Fuss steht den Anteil auf und zieht dabei gleichmaessig nach hinten, dann schwingt er vor.
    Dazu eine zweite Bewegung mit der Endung H: aus Bild 0 des Zyklus setzen die Fuesse nacheinander in die Ruhehaltung (rueckwaerts: Losgehen)."""
    def haltung(B, x, z, sinkt, kipp=0.0):
        ruhe_a = B.fuss()
        ruhe_k = B.knie(B.h, ruhe_a)
        h = B.h + Vector((0, 0, sinkt))
        a = ruhe_a + Vector((x, 0, z))
        kn = B.knie(h, a)
        d1, d2 = winkel(kn - h) - winkel(ruhe_k - B.h), winkel(a - kn) - winkel(ruhe_a - ruhe_k)
        return [(0, math.sin(w / 2), 0, math.cos(w / 2)) for w in (d1, d2 - d1, kipp - d2)]

    def kanaele(bilder, becken, fuesse):
        K = [('BECKEN', k.w.ANIM_CHANNEL_Z, [becken(b) for b in range(bilder)])]
        for i, B in enumerate(beine):
            spur = list(zip(*(haltung(B, *fuesse(i, B, b)[:2], becken(b), fuesse(i, B, b)[2]) for b in range(bilder))))
            K += [(f'{n}{B.nr:02d}', k.w.ANIM_CHANNEL_Q, list(liste)) for n, liste in zip(('OBER', 'UNTER', 'FUSS'), spur)]
        return K

    def gehen(i, B, b):
        q = (b / (BILDER - 1) + B.versatz) % 1.0
        if q <= auf:
            return weite * (1 - 2 * q / auf), 0.0, 0.0
        u = (q - auf) / (1 - auf)
        return -weite + 2 * weite * u * u * (3 - 2 * u), hub * math.sin(math.pi * u) ** 0.8, 0.35 * math.sin(math.pi * min(1, u * 1.6)) * (1 - u)

    folge = sorted(range(len(beine)), key=lambda i: gehen(i, beine[i], 0)[0])       # der hinterste Fuss zuerst
    n = 2                                                                            # zwei Gruppen nacheinander

    def anhalten(i, B, b):
        gruppe = folge.index(i) * n // len(beine)
        u = min(1.0, max(0.0, b / (halt - 1) * n - gruppe))
        return gehen(i, B, 0)[0] * (1 - u * u * (3 - 2 * u)), 0.45 * hub * math.sin(math.pi * u), 0.0

    tief = -wippen
    zyklus = kanaele(BILDER, lambda b: tief + wippen * math.cos(math.tau * zahl * b / (BILDER - 1)), gehen)
    return BILDER, zyklus, ('H', halt, kanaele(halt, lambda b: 0.0, anhalten))


def plasmakanone(nr, ort, laenge, r, eltern='TURRET01', feuer=(34, 20)):
    """Dickes Rohr mit offener Plasmakammer im Kaefig, Kuehlrippen, Spulen, Muendungsbremse; stoesst einzeln zurueck."""
    n = f'BARREL{nr:02d}'
    x, y, z = ort
    knochen(n, ort, eltern)
    knochen(f'TURRETMS{nr:02d}', (x + laenge, y, z), n)
    G = dict(knochen=n)
    S = Satz(n)
    X = Matrix.Translation(ort) @ VORN
    L = laenge
    drehteil([(r * 1.28, 0), (r * 1.34, r * 0.3), (r * 1.34, r * 1.2), (r * 1.10, r * 1.6), (0, r * 1.6)], 'graphit', wo=X, seiten=22, **G)
    S.dreh(X, [(r * 1.36, r * 0.35), (r * 1.46, r * 0.4), (r * 1.46, r * 1.0), (r * 1.36, r * 1.05)], 'team', 28, False)
    for i in range(12):
        S.bolzen(X @ hin(dreh=i * 30) @ hin(r * 1.20, 0, r * 1.5), r * 0.055)
    if an():
        drehteil([(r * 0.70, r * 1.5), (r * 0.70, L * 0.52)], 'plasma', wo=X, seiten=16, zu=False, **G)
    for i in range(4):
        W = X @ hin(dreh=i * 90 + 45)
        zug([((r * 0.98, 0, r * 1.4), r * 0.26, r * 0.18), ((r * 0.98, 0, L * 0.55), r * 0.24, r * 0.16)], 'weiss', seiten=8, eck=0.4, quer=(0, 1, 0), wo=W, **G)
        for q in (0.24, 0.36, 0.48):
            S.bolzen(W @ hin(r * 1.14, 0, L * q, kipp=90), r * 0.055)
        S.rohr([W @ hin(dreh=45) @ Vector((r * 0.92, 0, r * 1.4)), W @ hin(dreh=45) @ Vector((r * 0.92, 0, L * 0.55))], r * 0.07, 'kupfer', 6)
    for q in (0.27, 0.41):
        S.dreh(X @ hin(z=L * q), [(r * 0.84, 0), (r * 1.22, 0.05), (r * 1.26, r * 0.08), (r * 1.26, r * 0.30), (r * 1.22, r * 0.36), (r * 0.84, r * 0.38), (r * 0.84, 0)], 'graphit', 28, False)
    for i in range(5):
        S.dreh(X @ hin(z=L * 0.55 + i * r * 0.17), [(r * 0.9, 0), (r * 1.28, 0.03), (r * 1.28, r * 0.08), (r * 0.9, r * 0.11)], 'stahl', 28, False)
    drehteil([(r * 1.0, L * 0.54), (r * 1.08, L * 0.62), (r * 1.08, L * 0.80), (r * 1.22, L * 0.84), (r * 1.22, L * 0.99), (r * 1.12, L), (r * 0.80, L), (r * 0.70, L * 0.86)], 'weiss', wo=X, seiten=26, zu=False, **G)
    S.dreh(X, [(r * 1.09, L * 0.68), (r * 1.20, L * 0.685), (r * 1.20, L * 0.755), (r * 1.09, L * 0.76)], 'team', 28, False)
    for i in range(8):                                         # Schlitze der Muendungsbremse
        W = X @ hin(dreh=i * 45)
        S.kasten(W @ hin(r * 1.22, 0, L * 0.915), (r * 0.05, r * 0.36, L * 0.09), 'schwarz')
        S.bolzen(W @ hin(r * 0.98, 0, L), r * 0.05)
    if an():
        drehteil([(r * 0.71, L * 0.89), (0, L * 0.90)], 'licht', wo=X, seiten=18, zu=False, schicht='licht', **G)
    S.rohr([X @ Vector(p) for p in ((-r * 1.2, 0, r * 0.4), (-r * 1.55, 0, L * 0.2), (-r * 1.45, 0, L * 0.45), (-r * 1.05, 0, L * 0.6))], r * 0.13, 'gummi', 8, 6)
    S.fertig()
    if f.schaden() < 2:
        f.muendungsfeuer((x + laenge, y, z), feuer[0], feuer[1], n, nr)


# ---- Atlas -------------------------------------------------------------------------------------------------------------
MASS_ATLAS, MASS_SUPER = 0.42, 0.41
ATLAS = [Bein(1, (-1, 12.5, 29), 17.5, 17.0, -1, 0.0, 5.0, stand=1.0, knoechel=5.0), Bein(2, (-1, -12.5, 29), 17.5, 17.0, -1, 0.5, 5.0, stand=1.0, knoechel=5.0)]
ATLAS_GANG = dict(weite=15.0, hub=8.0, auf=0.5, wippen=1.2, zahl=2)       # ein Zyklus = 2 * weite / auf = 60, im Spiel 25,2


def atlas(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden)
    wrack = f.schaden() == 2
    tief = 13.0 if wrack else 0.0
    knochen('BECKEN', (0, 0, 29 - tief))
    for b in ATLAS:
        bein(b, (0, 42, -42, 180), tief)
    H = Matrix.Translation((0, 0, -tief))
    P = dict(knochen='BECKEN')
    S = Satz('BECKEN', wo=H)
    f.rumpf([(7, 24.6, 4.6), (9.4, 29, 5.6), (6, 32.6, 6.4), (-9, 32.6, 6.4), (-11.4, 29, 5.6), (-8, 24.6, 4.6)], 'weiss', 0.25, wo=H, **P)
    quader((-1, 0, 29), (8.0, 19, 7.4), 'graphit', 0.8, wo=H, **P)
    S.panzerplatte(auf((8.4, 0, 27.2), (0.87, 0, -0.48), (0, 1, 0)), [(-4.0, -1.9), (4.0, -1.9), (4.4, 1.9), (-4.4, 1.9)], 0.6, 'team', 2.2, r=0.17)
    for v in (1, -1):
        S.rohr([(4.6, v * 5.4, 31.0), (6.4, v * 8.0, 30.6), (4.4, v * 10.4, 28.8)], 0.42, 'gummi', 8, 6)
        S.rohr([(-6.4, v * 5.0, 31.6), (-9.6, v * 8.4, 31.0), (-7.0, v * 11.0, 28.4)], 0.42, 'gummi', 8, 6)
        S.gitter(auf((-10.4, v * 2.7, 27.2), (-0.8, 0, -0.45), (0, 1, 0)), 3.6, 2.6, 5, 'graphit', tief=0.35)
    S.fertig()
    # Oberkoerper dreht
    knochen('TURRET01', (-1, 0, 33 - tief), 'BECKEN')
    T = dict(knochen='TURRET01')
    if wrack:
        H = H @ Matrix.Translation((0, 0, 34)) @ Matrix.Rotation(0.26, 4, 'Y') @ Matrix.Rotation(0.16, 4, 'X') @ Matrix.Translation((0, 0, -34))
    S = Satz('TURRET01', wo=H)
    drehteil([(7.6, 32.2), (7.6, 33.8), (6.8, 34.8), (0, 34.8)], 'graphit', wo=H @ hin(-1), seiten=28, **T)
    for i in range(14):
        S.bolzen(hin(-1, 0, 33.0, dreh=i * 360 / 14) @ hin(7.6, 0, 0, kipp=90), 0.24)
    # Rumpf: kantiger Torso mit Bugkeil, darauf einzelne Panzerplatten
    f.rumpf([(19.4, 38.6, 5.0), (16, 34.8, 7.0), (-14, 34.8, 8.6), (-20, 39.6, 8.8), (-19.4, 49.6, 8.0), (-12.6, 54.0, 7.2), (3.4, 54.0, 7.2), (13.6, 47.2, 6.2)], 'weiss', 0.3, wo=H, **T)
    N = auf((8.6, 0, 50.55), (0.555, 0, 0.832))                 # Stirnflaeche ueber dem Sichtband
    S.panzerplatte(N, [(-5.4, -5.8), (5.0, -5.2), (5.0, 5.2), (-5.4, 5.8)], 0.6, 'weiss', 2.4)
    S.kasten(N @ hin(1.4, 0, 0.7), (4.4, 8.6, 0.9), 'graphit', 0.2)
    S.kasten(N @ hin(1.4, 0, 1.15), (3.2, 7.6, 0.2), 'glas', 0.05)
    for y in (-1.9, 0, 1.9):
        S.kasten(N @ hin(1.4, y, 1.2), (3.6, 0.26, 0.26), 'graphit')
    B = auf((16.5, 0, 42.9), (0.829, 0, 0.559))                 # Brustplatte
    S.panzerplatte(B, [(-4.4, -5.0), (4.2, -4.4), (4.2, 4.4), (-4.4, 5.0)], 0.9, 'weiss', 2.4)
    S.panzerplatte(B @ hin(-0.4, 0, 0.9), [(-2.6, -3.0), (2.4, -2.6), (2.4, 2.6), (-2.6, 3.0)], 0.5, 'team', 0)
    leuchte((19.0, 0, 38.4), (0.5, 5.0, 0.6), wo=H, **T)
    for v in (1, -1):
        S.lampe(hin(18.2, v * 5.6, 38.2), 0.9, korb=False)
        # Schulter: Trommel, Panzerschale aus drei Platten, Waffenarm
        S.rohr([(-3, v * 6, 45), (-3, v * 13.6, 45)], 3.0, 'graphit', 20)
        S.dreh(auf((-3, v * 10.6, 45), (0, v, 0)), [(3.0, 0), (4.1, 0.2), (4.1, 1.8), (3.0, 2.0)], 'stahl', 26, False)
        if not (wrack and v > 0):
            f.wange([(-14, 47.4), (-12.4, 53.4), (-7, 56.4), (1, 56.4), (7.4, 52.6), (8.4, 47.4)], v * 12.6, v * 24.0, 'weiss', 0.3, 0.04, wo=H, **T)
            S.panzerplatte(hin(-3, v * 18.2, 56.3), [(-3.6, -4.8), (3.4, -4.8), (3.4, 4.8), (-3.6, 4.8)], 0.6, 'team', 2.2)
            S.panzerplatte(auf((4.6, v * 18.2, 54.35), (0.51, 0, 0.86)), [(-3.0, -4.8), (2.8, -4.8), (2.8, 4.8), (-3.0, 4.8)], 0.6, 'weiss', 2.2)
            A = auf((-3, v * 23.8, 51.6), (0, v, 0))
            S.panzerplatte(A, umriss(A, [(-11.6, 48.6), (-10.4, 52.8), (-6.4, 55.0), (0.6, 55.0), (5.6, 51.8), (6.2, 48.6)]), 0.6, 'weiss', 2.4)
            S.gitter(auf((-13.5, v * 18.2, 50.4), (-0.96, 0, 0.26), (0, 1, 0)), 7.4, 3.0, 8, 'graphit', tief=0.4)
            S.nebel(hin(5.6, v * 14.4, 56.0, dreh=v * 20), 4, 2)
            S.oese(hin(-9.6, v * 14.4, 55.4))
        quader((-5, v * 18.4, 42.6), (18, 7.8, 8.4), 'graphit', 0.6, wo=H, **T)
        A = auf((-6, v * 22.3, 42.6), (0, v, 0))
        S.panzerplatte(A, umriss(A, [(-13.4, 39.2), (-13.4, 46.0), (1.6, 46.0), (3.0, 43.0), (1.6, 39.2)]), 0.8, 'weiss', 2.6)
        S.kasten(A @ hin(z=0.9), (7.4, 3.4, 0.5), 'team', 0.12)
        for u in range(5):
            S.kasten(hin(-11.6 + u * 2.4, v * 18.4, 38.2), (0.7, 6.4, 1.2), 'stahl', 0.1)
        X = hin(-14.2, v * 18.4, 42.6) @ Matrix.Rotation(-1.5708, 4, 'Y')
        S.dreh(X, [(3.0, 0), (3.0, 1.0), (2.4, 1.5), (2.2, 1.5), (2.0, 0.5), (0, 0.5)], 'hell', 24)
        if an():
            drehteil([(1.9, 0.6), (0, 0.7)], 'licht', wo=H @ X, seiten=16, schicht='licht', **T)
        S.rohr([(-13, v * 5, 51), (-19.6, v * 9, 52.6), (-20.0, v * 14.4, 49.6), (-14.4, v * 17.4, 45.6)], 0.62, 'gummi', 9, 6)
        S.rohr([(-13, v * 3.6, 51.6), (-21.4, v * 8.4, 51.4), (-21.0, v * 14.0, 47.4), (-14.4, v * 16.6, 43.0)], 0.42, 'kupfer', 8, 6)
        S.rohr([(9.0, v * 6.0, 38.0), (8.4, v * 10.0, 38.4), (3.4, v * 14.6, 40.4)], 0.7, 'graphit', 10, 5)
        if not wrack:
            plasmakanone(1 if v > 0 else 2, (5, v * 18.4, 42.6), 34, 3.1)
        # Ruecken: Reaktorpaket mit Rippen und Abluft
        S.gitter(auf((-20.2, v * 4.6, 44.6), (-1, 0, 0.06), (0, 1, 0)), 5.8, 7.4, 6, 'graphit', quer=True)
        S.duese(auf((-19.4, v * 4.4, 52.0), (-0.5, 0, 0.87)), 1.9, 3.4)
        S.oese(hin(-15.0, v * 6.0, 52.0))
        S.leitung([(1.6, v * 6.2, 54.2), (-11.6, v * 6.2, 54.2)], 0.2, 'stahl', 3.0)
    S.kasten(hin(-21.6, 0, 44.6), (2.4, 2.4, 9.4), 'weiss', 0.3)
    leuchte((-22.9, 0, 44.6), (0.3, 0.9, 7), wo=H, **T)
    S.deckel(hin(0.4, 0, 54.0), 4.0, 6.4)
    # Abwehrlaser gegen Raketen auf dem Kopf
    D = hin(-6, 0, 54.0)
    S.dreh(D, [(3.4, 0), (3.4, 0.8), (2.8, 1.2), (2.8, 2.2), (2.2, 2.6), (0, 2.6)], 'graphit', 26)
    for i in range(10):
        S.bolzen(D @ hin(dreh=i * 36) @ hin(3.1, 0, 0.9), 0.17)
    for i in range(3):
        S.rohr([D @ hin(dreh=i * 120 + 60) @ Vector(p) for p in ((2.6, 0, 2.0), (2.7, 0, 4.6), (1.2, 0, 6.6))], 0.28, 'graphit', 7)
    S.dreh(D @ hin(z=6.4), [(1.4, 0), (1.4, 0.4), (0.8, 0.8), (0, 0.8)], 'graphit', 18)
    if not wrack:
        kugel((-6, 0, 58.4), 1.7, 'licht', 16, 10, schicht='licht', **T)
        S.antenne(hin(-16, 5.4, 52.0), 10)
        S.antenne(hin(-16, -5.4, 52.0), 7)
    S.fertig()
    knochen('LASER', (-6, 0, 61), 'TURRET01')
    if schaden < 2:
        for v in (1, -1):
            schrift('A-3', auf((-1.0, v * 24.4, 51.0), (0, v, 0), (-v, 0, 0)), 3.2, knochen='TURRET01')
    f.rauch((-14, 4, 52 - tief), (6, -6, 48 - tief), (0, 12, 24 - tief * 0.5), (-10, -8, 44 - tief))


def atlas_bewegung():
    return schritt(ATLAS, **ATLAS_GANG)


# ---- Super-Mech ----------------------------------------------------------------------------------------------------------
SUPER = [Bein(1, (37, 34, 33), 21, 21.5, 1, 0.0, 6.6, stand=3.0, knoechel=6.0), Bein(2, (37, -34, 33), 21, 21.5, 1, 0.5, 6.6, stand=3.0, knoechel=6.0),
         Bein(3, (-39, 34, 33), 21, 21.5, -1, 0.60, 6.6, stand=-3.0, knoechel=6.0), Bein(4, (-39, -34, 33), 21, 21.5, -1, 0.10, 6.6, stand=-3.0, knoechel=6.0)]
SUPER_GANG = dict(weite=19.0, hub=9.0, auf=0.62, wippen=1.0, zahl=2, halt=20)      # ein Zyklus = 2 * weite / auf = 61,3, im Spiel 25,1


def supermech(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden)
    wrack = f.schaden() == 2
    tief = 15.0 if wrack else 0.0
    knochen('BECKEN', (0, 0, 33 - tief))
    for b in SUPER:
        bein(b, (12, 62, -40), tief)
    H = Matrix.Translation((0, 0, -tief))
    P = dict(knochen='BECKEN')
    S = Satz('BECKEN', wo=H)
    # Rumpf: kantiger Keil, unten Reaktorwanne, Bugplatten, Decksplatten
    f.rumpf([(57, 28, 10), (50, 23.6, 13.4), (-50, 23.6, 14.4), (-59, 30, 13), (-57, 39, 12.4), (-47, 42.6, 13.8), (38, 42.6, 14.6), (55, 35, 11)], 'weiss', 0.35, wo=H, **P)
    f.rumpf([(34, 19.4, 7.4), (30, 24.0, 9.4), (-30, 24.0, 9.4), (-34, 19.4, 7.4)], 'graphit', 0.4, wo=H, **P)
    leuchte((0, 0, 19.2), (50, 5, 0.4), wo=H, **P)
    N = auf((46.5, 0, 38.8), (0.408, 0, 0.913))
    def bugplatte(x0, x1, b0, b1, art):
        S.panzerplatte(N, [(x0, -b0), (x1, -b1), (x1, b1), (x0, b0)], 0.8, art, 3.0)
    bugplatte(-8.6, -2.2, 13.8, 12.6, 'weiss')
    S.kasten(N @ hin(2.4, 0, 0.6), (6.4, 21, 1.2), 'graphit', 0.3)
    S.kasten(N @ hin(2.4, 0, 1.2), (4.8, 19.4, 0.2), 'glas', 0.05)
    for i in range(-3, 4):
        S.kasten(N @ hin(2.4, i * 2.8, 1.28), (5.2, 0.34, 0.34), 'graphit')
    for v in (1, -1):
        S.panzerplatte(auf((56.0, v * 5.2, 31.6), (0.96, 0, 0.28), (0, 1, 0)), [(-4.6, -2.7), (4.0, -2.7), (4.0, 2.7), (-4.6, 2.7)], 0.8, 'team', 2.8)
        S.lampe(hin(55.4, v * 8.2, 26.0), 1.5)
        S.lampe(hin(54.4, v * 4.4, 25.4), 1.2, korb=False)
        S.kasten(hin(52.0, v * 6.4, 25.0), (5.0, 9.0, 2.6), 'graphit', 0.3)
    leuchte((57.4, 0, 28.6), (0.5, 10, 0.6), wo=H, **P)
    for x in (37, -39):                                        # Hueften: Traegerkasten, gepanzerte Schale, Lager
        for v in (1, -1):
            quader((x, v * 20, 33), (15, 14, 9.4), 'graphit', 0.7, wo=H, **P)
            K = H @ Matrix.Translation((x, 0, 32))
            f.wange([(11.4, 5.4), (7, 11), (-7, 11), (-11.4, 5.4), (-9, 2.6), (9, 2.6)], v * 15.4, v * 27.6, 'weiss', 0.3, 0.05, wo=K, **P)
            S.panzerplatte(hin(x, v * 21.4, 42.9), [(-6.0, -5.2), (6.0, -5.2), (6.0, 5.2), (-6.0, 5.2)], 0.7, 'team', 2.6)
            for u in (-1, 1):
                S.panzerplatte(auf((x + u * 9.1, v * 21.4, 40.2), (u * 0.786, 0, 0.618), (0, 1, 0)), [(-5.2, -3.0), (5.2, -3.0), (5.2, 3.0), (-5.2, 3.0)], 0.6, 'weiss', 2.6)
                S.rohr([(x + u * 5, v * 13.4, 27.4), (x + u * 6, v * 19.0, 25.6), (x + u * 4, v * 25.6, 27.4)], 0.6, 'gummi', 9, 6)
            for i in range(8):
                S.bolzen(auf((x, v * 27.4, 38.0), (0, v, 0)) @ hin(-5.6 + i * 1.6, 0, 0), 0.24)
            S.oese(hin(x, v * 15.0, 43.0))
    for v in (1, -1):
        # Flanke: Panzerkaesten in zwei Reihen, Gitter, Leitungen
        quader((0, v * 16.0, 33.5), (52, 3.0, 11), 'weiss', 0.4, wo=H, **P)
        for i in range(4):
            if f.schaden() and (i, v) in ((1, 1), (2, -1)):
                continue
            x = 19.2 - i * 12.8
            A = auf((x, v * 17.4, 34.0), (0, v, 0))
            S.panzerplatte(A, umriss(A, [(x - 6.0, 28.6), (x + 6.0, 28.6), (x + 6.0, 38.6), (x - 6.0, 38.6)]), 1.3, 'team' if i == 1 else 'weiss', 3.0)
            if i % 2:
                for u in (-3.4, 0, 3.4):
                    S.kasten(A @ hin(u, 0, 1.4), (0.6, 8.0, 0.6), 'graphit', 0.1)
            else:
                S.gitter(A @ hin(z=1.3), 7.6, 5.0, 8, 'graphit')
        S.rohr([(26, v * 17.6, 27.4), (-26, v * 17.6, 27.4)], 0.7, 'graphit', 10)
        leuchte((0, v * 17.9, 26.2), (40, 0.4, 0.5), wo=H, **P)
        # Deck: Gitter, Klappen, Relings, Kisten
        S.deckel(hin(26.4, v * 8.4, 42.6), 7.4, 8.0)
        S.gitter(hin(-31.0, v * 8.4, 42.6), 11.0, 9.6, 12, 'hell', tief=0.55)
        S.leitung([(20, v * 13.4, 42.9), (0, v * 14.0, 42.9), (-22, v * 14.0, 42.9)], 0.3, 'stahl', 4.0)
        S.kiste(hin(4.0, v * 17.6, 39.0), (15, 4.4, 4.4), 'hell', 3)
        S.reihe((37, v * 13.6, 42.6), (-24, v * 13.0, 42.6), 20, r=0.2)
        # Heck: Triebwerke
        X = hin(-58.4, v * 7.4, 34.4) @ Matrix.Rotation(-1.5708, 4, 'Y')
        S.duese(X, 4.2, 6.6)
        if an():
            drehteil([(3.0, 0.8), (0, 2.4)], 'licht', wo=H @ X, seiten=20, zu=False, schicht='licht', **P)
    S.kiste(auf((-58.8, 0, 31.0), (-1, 0, 0), (0, 1, 0)), (5.4, 6.0, 1.8), 'hell', 1)
    S.fertig()
    # Turm
    knochen('TURRET01', (-4, 0, 43.5 - tief), 'BECKEN')
    T = dict(knochen='TURRET01')
    if wrack:
        H = H @ Matrix.Translation((-4, 0, 44)) @ Matrix.Rotation(0.10, 4, 'Y') @ Matrix.Rotation(-0.13, 4, 'X') @ Matrix.Translation((2, 5, -44))
    S = Satz('TURRET01', wo=H)
    drehteil([(18, 42.4), (18, 44.4), (16.8, 45.6), (0, 45.6)], 'graphit', wo=H @ hin(-4), seiten=44, **T)
    for i in range(30):
        S.bolzen(hin(-4, 0, 44.3, dreh=i * 12) @ hin(17.5, 0, 0.3), 0.3)
    f.rumpf([(24, 49.0, 6.4), (19, 45.4, 10.4), (-24, 45.4, 12.6), (-31, 49.6, 11.4), (-30, 56.0, 9.6), (-21, 59.4, 9.0), (4, 59.4, 8.6), (18, 54.6, 7.0)], 'weiss', 0.3, wo=H, **T)
    N = auf((20.8, 0, 52.0), (0.682, 0, 0.731))
    S.panzerplatte(N, [(-3.8, -6.6), (3.4, -6.0), (3.4, 6.0), (-3.8, 6.6)], 0.8, 'graphit', 2.4)
    S.kasten(N @ hin(0, 0, 0.9), (3.4, 9.4, 0.24), 'glas', 0.05)
    for y in (-3.1, 0, 3.1):
        S.kasten(N @ hin(0, y, 1.0), (4.0, 0.3, 0.3), 'graphit')
    S.panzerplatte(auf((11.4, 0, 56.85), (0.324, 0, 0.946)), [(-6.6, -7.6), (5.6, -6.6), (5.6, 6.6), (-6.6, 7.6)], 0.7, 'weiss', 2.8)
    S.luke(hin(-7.0, 4.2, 59.4), 3.0, 'weiss', 8)
    S.panzerplatte(hin(-7.0, -4.4, 59.4), [(-4.6, -3.4), (4.6, -3.4), (4.6, 3.4), (-4.6, 3.4)], 0.6, 'team', 2.6)
    S.deckel(hin(-16.6, 0, 59.4), 6.0, 9.0)
    S.gitter(auf((-30.6, 0, 52.8), (-1, 0, 0.15), (0, 1, 0)), 15.0, 4.8, 16, 'graphit')
    for v in (1, -1):
        # Waffengondeln: Kasten, Seitenpanzer in Platten, Hebeoesen
        quader((2, v * 17.6, 52), (27, 10, 10.4), 'graphit', 0.7, wo=H, **T)
        f.wange([(16.4, 47.0), (16.4, 54.6), (11.4, 58.4), (-10, 58.4), (-13.6, 54), (-13.6, 47.0)], v * 21, v * 24.4, 'weiss', 0.3, 0.03, wo=H, **T)
        A = auf((0, v * 24.4, 52.6), (0, v, 0))
        S.panzerplatte(A, umriss(A, [(8.0, 48.2), (15.0, 48.2), (15.0, 54.0), (11.0, 57.0), (8.0, 57.0)]), 0.8, 'weiss', 2.6)
        S.panzerplatte(A, umriss(A, [(-5.0, 48.2), (7.2, 48.2), (7.2, 57.0), (-5.0, 57.0)]), 0.8, 'team', 2.8)
        S.panzerplatte(A, umriss(A, [(-12.4, 48.2), (-5.8, 48.2), (-5.8, 57.0), (-9.4, 57.0), (-12.4, 53.6)]), 0.8, 'weiss', 2.6)
        for u in (-2.0, 1.1, 4.2):
            S.kasten(hin(u, v * 25.4, 52.6), (0.6, 0.6, 7.6), 'graphit', 0.1)
        S.panzerplatte(hin(1.4, v * 17.2, 57.2), [(-10.6, -3.4), (11.4, -3.4), (11.4, 3.4), (-10.6, 3.4)], 0.6, 'weiss', 3.0)
        S.oese(hin(9.4, v * 17.2, 57.8))
        S.oese(hin(-6.6, v * 17.2, 57.8))
        for u in range(6):
            S.kasten(hin(-8.0 + u * 3.6, v * 17.6, 46.4), (1.0, 8.4, 1.4), 'stahl', 0.12)
        S.nebel(hin(12.6, v * 11.6, 55.6, dreh=v * 14), 6, 2)
        if not wrack:
            plasmakanone(1 if v > 0 else 2, (15, v * 17.6, 52), 56, 4.6, feuer=(50, 32))
        # Raketenkasten schraeg nach oben, gegen Flugzeuge: Rohre mit Deckeln, Spitzen sichtbar
        W = Matrix.Translation((-26, v * 17, 53)) @ Matrix.Rotation(-0.30, 4, 'Y')
        S.gelenk((-24, v * 10.0, 50.4), 2.6, 2.0)
        if not (f.schaden() and v < 0):
            quader((0, 0, 0), (21, 12.4, 9.0), 'weiss', 0.4, wo=H @ W, **T)
            A = W @ auf((0, v * 6.2, 0), (0, v, 0))
            S.panzerplatte(A, [(-8.6, -3.2), (8.6, -3.2), (8.6, 3.2), (-8.6, 3.2)], 0.6, 'team', 2.8)
            S.panzerplatte(W @ hin(0, 0, 4.5), [(-8.6, -4.8), (8.6, -4.8), (8.6, 4.8), (-8.6, 4.8)], 0.5, 'weiss', 2.8)
            for u in (-6, 6):
                S.griff(W @ hin(u, 0, 5.0, dreh=90), 3.4, 0.9)
            S.maschen(W @ auf((-10.5, 0, 0), (-1, 0, 0), (0, 1, 0)), 9.6, 6.4, 0.9)
        quader((10.8, 0, 0), (1.4, 11.8, 8.4), 'graphit', 0.25, wo=H @ W, **T)
        for i in range(3):
            for j in range(2):
                R = W @ hin(11.5, (i - 1) * 3.7, (j - 0.5) * 3.9) @ VORN
                S.dreh(R, [(1.7, 0), (1.75, 0.8), (1.45, 0.8), (1.4, -0.4), (0, -0.4)], 'stahl', 18)
                S.dreh(R, [(1.05, -0.4), (1.0, 0.1), (0.6, 1.0), (0, 1.6)], 'rot' if (i + j) % 2 else 'hell', 14)
                S.bolzen(R @ hin(1.3, 1.5, 0.1), 0.15)
        p = H @ W @ Vector((13, 0, 0))
        knochen(f'WEAPONB{1 if v > 0 else 2:02d}', p, 'TURRET01')
        S.rohr([(-22, v * 5, 58.6), (-30, v * 8, 59.6), (-33.4, v * 13, 56.0), (-34.0, v * 15, 52.0)], 0.75, 'gummi', 10, 6)
        S.rohr([(-20, v * 6.6, 58.4), (-26, v * 9.6, 60.4), (-31, v * 14, 58.0)], 0.45, 'kupfer', 8, 6)
        S.antenne(hin(-27.0, v * 4.0, 57.0), 20 if v > 0 else 13)
    D = hin(1.4, 0, 59.2)                                      # Abwehrlaser
    S.dreh(D, [(3.0, 0), (3.0, 0.7), (2.4, 1.1), (1.6, 1.5), (0, 1.5)], 'graphit', 24)
    for i in range(3):
        S.rohr([D @ hin(dreh=i * 120 + 60) @ Vector(p) for p in ((2.1, 0, 1.0), (2.2, 0, 3.0), (1.0, 0, 4.6))], 0.26, 'graphit', 7)
    S.dreh(D @ hin(z=4.4), [(1.2, 0), (1.2, 0.4), (0, 0.7)], 'graphit', 16)
    if not wrack:
        kugel((1.4, 0, 61.9), 1.3, 'licht', 14, 10, schicht='licht', **T)
    S.fertig()
    knochen('LASER', (1.4, 0, 64), 'TURRET01')
    if schaden < 2:
        for v in (1, -1):
            schrift('01', auf((11.4, v * 25.2, 52.0), (0, v, 0), (-v, 0, 0)), 4.4, knochen='TURRET01')
    f.rauch((-30, 6, 56 - tief), (20, -10, 48 - tief), (0, 16, 40 - tief), (-50, -8, 42 - tief))


def supermech_bewegung():
    return schritt(SUPER, **SUPER_GANG)
