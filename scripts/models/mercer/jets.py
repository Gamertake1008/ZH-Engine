"""Die drei Kampfflugzeuge von General Mercer: Ionen-Raptor, Abfangjaeger (vorgepfeilt), Plasma-Bomber (Nurfluegler).

Aufruf ueber raptor.py, abfangjaeger.py, bomber.py. Modelle JGMRAP, JGMJAE, JGMBOM, dazu D fast zerstoert und E Wrack.
Gebaut um die Laengsachse bei z = 36 (wie die Hornisse), am Ende rueckt alles nach unten. Vier Bauweiten sind eine Spieleinheit.
Knochen: WEAPONA01-04 Startplaetze, ENGINE01/02 Duesen, WINGTIP01/02, SMOKE01-04, FLARE01/02,
FAHRWERK traegt nur die Beine: In der Luft (JETEXHAUST) blendet das Spiel dessen Netze aus, siehe FAHRWERK_NETZE in mercer_general.py.
Die Flugzeuge muessen durch die Hangartore von flugplatz.py passen: hoechstens 28 breit (der Bomber 33 wie die originale Aurora).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import fahrwerk as f  # noqa: E402
from baukasten import Matrix, Vector, bmesh, drehteil, knochen, kugel  # noqa: E402
from detail import Satz, auf, hin  # noqa: E402
from feinheit import schrift  # noqa: E402
from hornisse import VORN, lage, loft, platte, punkt, ring, versetze  # noqa: E402
from teile import an, leuchte  # noqa: E402

MASS = 0.25
HINTEN = Matrix.Rotation(-math.pi / 2, 4, 'Y')               # z zeigt nach hinten
PROFIL = ((0.0, 0.0), (0.05, 0.5), (0.22, 0.95), (0.42, 1.0), (0.70, 0.72), (1.0, 0.07))


class Flaeche:
    """Tragflaeche, Leitwerk oder Ruder. sekt = [(Spannweite, x vorn, x hinten, Dicke, z)], M legt sie hin, v = -1 spiegelt sie."""
    def __init__(self, sekt, v=1, M=None):
        self.sekt, self.v, self.M = sekt, v, M or Matrix()

    def p(self, u, w, s=1):
        i = min(int(u), len(self.sekt) - 2)
        a, b, t = self.sekt[i], self.sekt[i + 1], u - i
        y, xv, xh, d, z = (p + (q - p) * t for p, q in zip(a, b))
        for (w0, h0), (w1, h1) in zip(PROFIL, PROFIL[1:]):
            if w <= w1 + 1e-9:
                h = h0 + (h1 - h0) * (w - w0) / (w1 - w0)
                break
        r = self.M @ Vector((xv + (xh - xv) * w, y, z + s * d / 2 * h))
        return Vector((r.x, r.y * self.v, r.z))

    def haut(self, art='weiss', fase=0.12, **q):
        bm = bmesh.new()
        R = []
        for i in range(len(self.sekt)):
            u = i if i < len(self.sekt) - 1 else i - 1e-6
            R.append([bm.verts.new(self.p(u, w, 1)) for w, _ in PROFIL] + [bm.verts.new(self.p(u, w, -1)) for w, _ in PROFIL[:0:-1]])
        n = len(R[0])
        for a, b in zip(R, R[1:]):
            for i in range(n):
                bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        bm.faces.new(R[0])
        bm.faces.new(R[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return k.teil(bm, art, fase=fase, **q)

    def lage(self, u, w, s=1):
        """z aus der Flaeche heraus, x nach vorn."""
        a = self.p(u, max(w - 0.03, 0), s) - self.p(u, min(w + 0.03, 1), s)
        b = self.p(min(u + 0.03, len(self.sekt) - 1.001), w, s) - self.p(max(u - 0.03, 0), w, s)
        n = a.cross(b)
        if n.dot(self.p(u, 0.42, s) - self.p(u, 0.42, -s)) < 0:
            n = -n
        return auf(self.p(u, w, s), n, a)

    def feld(self, S, u0, u1, w0, w1, art, s=1, h=0.34, schrauben=2.6, ww=None):
        """Panzerplatte auf der Flaeche; ww = (w0, w1) am aeusseren Ende, sonst wie innen."""
        a0, a1 = ww or (w0, w1)
        aus = self.p(u0, 0.4, s) - self.p(u0, 0.4, -s)
        teile = [w0, w1]                                      # auf der hoechsten Stelle teilen, damit die Platten der Woelbung folgen
        if w0 < 0.33 and w1 > 0.52:
            teile = [w0, 0.42, w1]
        for t0, t1 in zip(teile, teile[1:]):
            c0, c1 = (a0 + (a1 - a0) * (t - w0) / (w1 - w0) for t in (t0 + (0.006 if t0 > w0 else 0), t1 - (0.006 if t1 < w1 else 0)))
            t0, t1 = t0 + (0.006 if t0 > w0 else 0), t1 - (0.006 if t1 < w1 else 0)
            E = [self.p(u0, t0, s), self.p(u0, t1, s), self.p(u1, c1, s), self.p(u1, c0, s)]
            m, n = sum(E, Vector()) / 4, (E[2] - E[0]).cross(E[3] - E[1]).normalized()
            n = n if n.dot(aus) > 0 else -n
            hoch = max((self.p(u0 + (u1 - u0) * i / 4, t0 + (t1 - t0) * j / 4, s) - m).dot(n) for i in range(5) for j in range(5))
            viereck(S, [e + n * max(0, hoch) for e in E], aus, art, h, schrauben)


def viereck(S, E, aus, art, h=0.4, schrauben=2.4):
    m = sum(E, Vector()) / len(E)
    n = (E[2] - E[0]).cross(E[3] - E[1])
    if n.dot(aus) < 0:
        n = -n
    M = auf(m, n)
    I = M.inverted()
    P = [((I @ p).x, (I @ p).y) for p in E]
    if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(P, P[1:] + P[:1])) < 0:
        P = P[::-1]
    S.panzerplatte(M @ hin(z=-0.05), P, h, art, schrauben, r=0.15)


def fluegel(S, F, felder, ruder=(), licht=True, team=()):
    """Haut, Platten oben und unten, abgesetzte Ruder mit Scharnieren, Leuchtkante vorn."""
    F.haut('graphit')
    for i, (u0, u1, w0, w1, art, *ww) in enumerate(felder):
        if f.schaden() and (i * 5 + (F.v < 0) * 3) % 7 == 2:   # abgeplatzt: Rippen und Leitung liegen frei
            for t in (0.25, 0.5, 0.75):
                u = u0 + (u1 - u0) * t
                S.rohr([F.p(u, w0 + 0.03), F.p(u, (w0 + w1) / 2) + Vector((0, 0, 0.1)), F.p(u, w1 - 0.02)], 0.2, 'stahl', 5)
            S.rohr([F.p(u0, (w0 + w1) / 2), F.p((u0 + u1) / 2, (w0 + w1) / 2 + 0.06) + Vector((0, 0, 0.3)), F.p(u1, (w0 + w1) / 2)], 0.26, 'kupfer', 6, 5)
        else:
            F.feld(S, u0, u1, w0, w1, art, 1, ww=ww[0] if ww else None)
        F.feld(S, u0, u1, w0, w1, 'graphit' if art == 'team' else art, -1, 0.3, 0, ww[0] if ww else None)
    for u0, u1, art in ruder:
        for s in (1, -1):
            F.feld(S, u0, u1, 0.80, 0.97, art, s, 0.26, 1.7)
        for t in (0.15, 0.5, 0.85):
            u = u0 + (u1 - u0) * t
            M = F.lage(u, 0.775)
            S.kasten(M @ hin(z=0.25), (2.6, 0.55, 0.55), 'stahl', 0.1)
            S.rohr([F.p(u, 0.70, -1), F.p(u, 0.90, -1) + Vector((0, 0, -0.6))], 0.35, 'graphit', 7)
    n = len(F.sekt) - 1
    S.rohr([F.p(u * n / 6 * 0.999, 0.004) for u in range(7)], 0.34, 'stahl', 7)
    if licht and an():
        for u0, u1 in ((0.10, 0.34), (0.42, 0.62), (0.70, 0.93)):
            a, b = F.p(u0 * n, 0.045), F.p(u1 * n, 0.045)
            M = F.lage((u0 + u1) / 2 * n, 0.05)
            L = auf((a + b) / 2, M.to_3x3().col[2], b - a)
            leuchte((0, 0, 0.16), ((b - a).length, 0.75, 0.3), wo=L)


def rakete(S, M, l=17, r=0.95, spitze='weiss', knoten=None):
    """Lenkwaffe entlang +x von M: Suchkopf, Ringe, vier Leitflossen, vier Heckflossen, leuchtendes Band."""
    X = M @ VORN
    S.dreh(X, [(0, -l / 2), (r * 0.75, -l / 2), (r, -l / 2 + 0.6), (r, l / 2 - 3.4)], 'hell', 16)
    S.dreh(X, [(r, l / 2 - 3.4), (r * 0.96, l / 2 - 2.2), (r * 0.66, l / 2 - 0.8), (r * 0.28, l / 2 - 0.05), (0, l / 2)], spitze, 16)
    for z in (-l * 0.36, -l * 0.02, l * 0.24):
        S.dreh(X @ hin(z=z), [(r, 0), (r * 1.10, 0.1), (r * 1.10, 0.5), (r, 0.6)], 'graphit', 16, False)
    if an():
        drehteil([(r * 1.04, l * 0.12), (r * 1.04, l * 0.20)], 'licht', wo=X, seiten=14, zu=False, schicht='licht')
    for i in range(4):
        W = M @ Matrix.Rotation(math.radians(45 + 90 * i), 4, 'X')
        S.kasten(W @ hin(-l * 0.40, 0, r + 1.0), (3.2, 0.2, 2.2), 'graphit', 0.05, (0.5, 0.6))
        S.kasten(W @ hin(l * 0.10, 0, r + 0.6), (1.8, 0.18, 1.5), 'graphit', 0.05, (0.4, 0.6))


def duese(S, M, r, l, nr):
    """Schubduese mit gluehendem Kern; M zeigt nach hinten."""
    S.duese(M, r, l)
    S.dreh(M @ hin(z=0.4), [(r * 0.86, 0), (0, 0.01)], 'schwarz', 24, False)
    if an():
        for a, b in ((0.80, 0.66), (0.52, 0.40)):
            drehteil([(r * a, 0.6), (r * a, 1.1), (r * b, 1.1), (r * b, 0.6)], 'licht', wo=M, seiten=26, zu=False, schicht='licht')
    S.dreh(M, [(r * 0.30, 0.4), (r * 0.26, l * 0.28), (0, l * 0.5)], 'stahl', 14)
    knochen(f'ENGINE{nr:02d}', M @ Vector((0, 0, l * 0.7)))


def einlauf(S, ringe, v, schacht):
    """Lufteinlauf neben dem Rumpf: ringe = [(x, [(y, z) x4])] von vorn nach hinten, vorn offen mit Lippe und Leuchtstreifen."""
    voll = [[Vector((x, v * y, z)) for y, z in h] for x, h in ringe]
    loft(voll, 'weiss', 0.25)
    a = voll[0]
    m = sum(a, Vector()) / len(a)
    q = [p.lerp(m, 0.10) + Vector((0.45, 0, 0)) for p in a]
    S.rohr(q + [q[0]], 0.62, 'graphit', 8)
    innen = [p.lerp(m, 0.18) + Vector((0.12, 0, 0)) for p in a]
    viereck(S, innen, Vector((1, 0, 0)), 'schwarz', 0.2, 0)
    for i in range(1, schacht + 1):
        t = i / (schacht + 1)
        S.kasten(auf(innen[0].lerp(innen[3], t).lerp(innen[1].lerp(innen[2], t), 0.5) + Vector((0.4, 0, 0)), (1, 0, 0), innen[1] - innen[0]), ((innen[1] - innen[0]).length * 0.94, 0.3, 0.5), 'stahl', 0.05)
    if an():
        c = innen[0].lerp(innen[1], 0.5)
        leuchte((0, 0, 0.5), ((innen[1] - innen[0]).length * 0.7, 0.6, 0.3), wo=auf(c.lerp(m, 0.18), (1, 0, 0), innen[1] - innen[0]))


def kanzel(S, plan, spant):
    """Glashaube mit Rahmen: plan = [(x, [(y, z) x3])] von vorn nach hinten."""
    voll = [(x, h + [(h[-1][0] * 0.6, h[-1][1] - 2.4)]) for x, h in plan]
    loft([ring(x, h) for x, h in voll], 'glas', 0.1, schicht='klein')
    for v in (1, -1):
        S.rohr([(x, v * h[2][0], h[2][1]) for x, h in plan], 0.62, 'weiss', 8)
        S.rohr([(x, v * h[0][0], h[0][1]) for x, h in plan], 0.20, 'graphit', 6)
    for i in spant:
        x, h = plan[i]
        S.rohr([(x, y, z) for y, z in [(-a, b) for a, b in reversed(h)] + h], 0.46, 'weiss', 8)
    x, h = plan[len(plan) // 2]
    S.griff(auf((x, h[2][0] + 0.5, h[2][1] + 0.6), (0, 1, 0.4)), 2.2, 0.6)


def bug(S, x, r, lang, z=36.0):
    """Nase: Bugkappe, Staurohr, drei Augen darunter."""
    S.dreh(hin(x, 0, z) @ VORN, [(r * 1.06, -0.5), (r * 1.06, 0.3), (r * 0.9, 1.6), (r * 0.55, lang * 0.7), (r * 0.18, lang), (0, lang)], 'graphit', 22)
    S.rohr([(x + lang * 0.9, 0, z), (x + lang + 7, 0, z)], 0.22, 'stahl', 7)


def beine(bug_ort, haupt_orte, boden, r=3.0):
    """Fahrwerk am eigenen Knochen: Federbein, Schere, Rad, Klappe, Landelicht. Orte = Befestigung am Rumpf."""
    knochen('FAHRWERK', (0, 0, 36))
    S = Satz('FAHRWERK')
    for i, (x, y, z) in enumerate([bug_ort] + haupt_orte):
        rr = r * (0.8 if i == 0 else 1)
        a, b = Vector((x, y, z)), Vector((x - 1.0, y, boden + rr))
        S.rohr([a, a.lerp(b, 0.6)], 0.95, 'graphit', 12)
        S.rohr([a.lerp(b, 0.5), b], 0.6, 'stahl', 12)
        S.rohr([a + Vector((5, 0, 0)), a.lerp(b, 0.55)], 0.4, 'stahl', 8)
        S.rohr([a.lerp(b, 0.5) + Vector((-0.8, 0, 0)), a.lerp(b, 0.72) + Vector((-2.4, 0, 0)), b + Vector((-0.6, 0, 0.4))], 0.28, 'graphit', 6)
        S.rohr([b + Vector((0, -2.0, 0)), b + Vector((0, 2.0, 0))], 0.45, 'stahl', 10)
        for v in (1, -1):
            M = Matrix.Translation(b + Vector((0, v * 1.6, 0))) @ Matrix.Rotation(-v * math.pi / 2, 4, 'X')
            S.dreh(M, [(rr * 0.6, -0.6), (rr * 0.92, -0.75), (rr, -0.45), (rr, 0.45), (rr * 0.92, 0.75), (rr * 0.6, 0.6)], 'gummi', 26, False)
            S.dreh(M, [(rr * 0.6, -0.4), (rr * 0.6, 0.5), (rr * 0.5, 0.35), (rr * 0.25, 0.4), (rr * 0.2, 0.8), (0, 0.8)], 'hell', 20)
        s = 1 if y > 0.1 else -1
        S.panzerplatte(auf(a.lerp(b, 0.3) + Vector((0, s * 2.6, 0)), (0, s, -0.15)), [(-4.2, -2.4), (4.2, -2.4), (4.8, 2.4), (-4.8, 2.4)], 0.35, 'weiss', 1.9, r=0.14)
        if i == 0:
            S.lampe(auf(a.lerp(b, 0.45) + Vector((1.2, 0, 0)), (1, 0, -0.1)), 1.0, korb=False)
    S.fertig()


def haeuten(S, plan, schnitte, arten, y0=0.0, h=0.42):
    """Rumpf mit Platten decken: schnitte = x von vorn nach hinten, arten[j] = Stoffe je Laengsreihe."""
    for j, reihe in arten.items():
        for i, art in enumerate(reihe):
            if art is None or i + 1 >= len(schnitte) or (f.schaden() and (i * 3 + j * 2) % 9 == 4):
                continue
            platte(S, plan, j, schnitte[i + 1] + 0.7, schnitte[i] - 0.7, 0.08, 0.92, art, h, y0=y0, schraeg=(1.2 if i % 2 else -1.0) if 0 < i < len(reihe) - 1 else 0.0)


def abschluss(name, plan, wrack, boden, quer=0.16, laengs=0.06, tiefer=0.0):
    f.rauch((-30, 8, 42), (10, -6, 42), (-46, -8, 40), (30, 4, 40))
    for i, v in enumerate((1, -1)):
        knochen(f'FLARE{i + 1:02d}', (-34, v * 12, 40))
    if wrack:
        versetze(Matrix.Translation((0, 0, -36 + tiefer)) @ Matrix.Translation((0, 0, 36)) @ Matrix.Rotation(quer, 4, 'X') @ Matrix.Rotation(laengs, 4, 'Y') @ Matrix.Translation((0, 0, -36)))
    else:
        versetze(Matrix.Translation((0, 0, -boden)))


# ---- Ionen-Raptor ------------------------------------------------------------------------------------------------------------
R_RUMPF = [(80, [(0.9, 37.4), (1.9, 36.9), (2.3, 36.0), (1.6, 34.9), (0.7, 34.6)]),
           (66, [(2.4, 40.0), (5.0, 38.8), (6.8, 36.0), (4.8, 33.2), (2.2, 32.4)]),
           (46, [(3.4, 42.6), (7.6, 40.8), (11.0, 36.2), (7.8, 31.6), (3.8, 30.4)]),
           (24, [(5.0, 45.4), (10.4, 43.0), (15.0, 36.6), (11.6, 30.4), (6.0, 28.8)]),
           (-4, [(7.0, 46.0), (14.0, 43.4), (18.0, 36.8), (15.0, 30.0), (8.0, 28.4)]),
           (-32, [(8.0, 45.0), (15.0, 42.6), (17.4, 37.0), (14.6, 30.8), (8.0, 29.2)]),
           (-58, [(8.0, 42.8), (14.0, 41.2), (15.6, 37.0), (13.0, 32.2), (8.0, 31.0)])]


def raptor(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden)
    wrack = schaden == 2
    S = Satz()
    loft([ring(x, h) for x, h in R_RUMPF], 'graphit', 0.3)
    haeuten(S, R_RUMPF, (78, 66, 52, 38, 24, 8, -10, -28, -44, -57),
            {0: (None, None, None, None, 'weiss', 'graphit', 'weiss', 'team', 'weiss'), 1: ('weiss', 'team', 'weiss', 'weiss', 'team', 'weiss', 'weiss', 'graphit', 'weiss'),
             2: ('weiss', 'weiss', 'graphit', None, None, None, 'weiss', 'weiss', 'graphit'), 3: ('graphit', 'graphit', 'graphit', 'weiss', 'graphit', 'weiss', 'graphit', 'weiss', 'graphit')})
    bug(S, 80, 2.1, 5.0)
    kanzel(S, [(62, [(0.8, 40.6), (1.8, 40.2), (3.2, 39.0)]), (52, [(2.0, 46.0), (3.8, 44.6), (5.6, 40.8)]), (40, [(2.4, 48.6), (4.4, 46.6), (6.6, 42.0)]), (26, [(2.2, 47.4), (4.2, 46.0), (6.4, 43.4)])], (1, 3))
    # Ruecken hinter der Kanzel: Ionenspeicher mit leuchtenden Kammern
    S.kasten(hin(12, 0, 46.8), (20, 7.4, 3.0), 'graphit', 0.5, (0.92, 0.7))
    for x in (5, 11, 17):
        S.dreh(hin(x, 0, 47.9), [(2.7, 0), (2.7, 0.8), (2.1, 1.1), (1.9, 0.6)], 'stahl', 22, False)
        if an():
            drehteil([(1.9, 0.5), (1.1, 0.95), (0, 1.0)], 'licht', wo=hin(x, 0, 47.9), seiten=20, schicht='licht')
    S.gitter(auf((-6, 0, 46.6), (0, 0, 1)), 9, 7, 9, 'graphit')
    for v in (1, -1):
        S.rohr([(20, v * 3.6, 46.4), (6, v * 4.8, 47.4), (-8, v * 5.4, 46.8), (-22, v * 6.0, 46.2)], 0.5, 'kupfer', 8, 6)
        S.gitter(auf((-17, v * 5.2, 46.0), (0, v * 0.1, 1)), 8, 5, 8, 'graphit')
        S.antenne(hin(-24, v * 2.6, 45.6), 5, 0.1)
        einlauf(S, [(35, [(9.6, 41.6), (17.2, 40.0), (17.6, 31.0), (10.4, 29.6)]), (18, [(10.0, 43.6), (19.0, 41.4), (19.0, 30.4), (10.0, 28.8)]), (-10, [(11.0, 43.0), (18.6, 40.6), (18.2, 31.4), (12.0, 29.6)])], v, 4)
        F = Flaeche([(15, 22, -48, 4.6, 36.8), (33, -4, -50, 3.0, 36.4), (52, -32, -54, 1.4, 36.0)], v)
        if not (wrack and v < 0):
            fluegel(S, F, [(0.12, 0.92, 0.10, 0.34, 'weiss'), (0.12, 0.52, 0.37, 0.75, 'graphit'), (0.55, 0.96, 0.37, 0.75, 'weiss'), (1.02, 1.48, 0.12, 0.74, 'weiss'), (1.52, 1.90, 0.14, 0.74, 'team')],
                    ((0.15, 0.92, 'weiss'), (1.05, 1.88, 'graphit')))
            S.dreh(hin(-38, v * 52.4, 36) @ VORN, [(0, -10), (0.7, -9), (0.9, 0), (0.7, 9), (0, 14)], 'graphit', 12)
            for i, u in enumerate((0.45, 1.02)):               # Ionenraketen unter dem Fluegel
                p = F.p(u, 0.30, -1)
                S.kasten(Matrix.Translation(p + Vector((0, 0, -1.0))), (10, 0.9, 2.2), 'graphit', 0.2)
                o = p + Vector((2, 0, -3.0))
                rakete(S, Matrix.Translation(o), 19, 1.05)
                knochen(f'WEAPONA{i * 2 + (1 if v > 0 else 2):02d}', o + Vector((6, 0, 0)))
        else:                                                  # abgerissen: Stumpf mit Holmen
            G = Flaeche([(15, 22, -48, 4.6, 36.8), (22, 10, -46, 4.0, 36.6)], v)
            G.haut('graphit')
            for w in (0.2, 0.45, 0.7):
                S.rohr([G.p(0.8, w), G.p(0.999, w) + Vector((0, v * 5, 1.0 - w * 3))], 0.5, 'stahl', 7)
            for i in (2, 4):
                knochen(f'WEAPONA{i:02d}', (6, v * 26, 33))
        knochen(f'WINGTIP{1 if v > 0 else 2:02d}', (-46, v * 52, 36))
        # Leitwerke: aussen geneigt, dazu Hoehenruder
        T = Flaeche([(0, -26, -56, 2.6, 0), (12, -38, -62, 2.0, 0), (24, -51, -67, 1.1, 0)], v, Matrix.Translation((0, 12.5, 42)) @ Matrix.Rotation(math.radians(62), 4, 'X'))
        if not (wrack and v > 0):
            fluegel(S, T, [(0.08, 0.95, 0.10, 0.75, 'weiss'), (1.05, 1.88, 0.12, 0.75, 'team')], ((0.1, 1.85, 'graphit'),), licht=False)
            if an():
                leuchte((0, 0, 0.2), (5.0, 0.9, 0.3), wo=T.lage(1.93, 0.5, -1))
        H = Flaeche([(15, -48, -72, 2.6, 35.6), (36, -66, -80, 1.1, 35.0)], v)
        fluegel(S, H, [(0.08, 0.52, 0.10, 0.75, 'weiss'), (0.56, 0.93, 0.12, 0.75, 'graphit')], ((0.08, 0.92, 'weiss'),), licht=False)
        duese(S, hin(-59, v * 7.4, 36.6) @ HINTEN, 6.0, 9.5, 1 if v > 0 else 2)
        S.gitter(lage(R_RUMPF, 1, -36, 0.5, v) @ hin(z=0.5), 9, 4.4, 9, 'graphit')
        S.oese(lage(R_RUMPF, 3, 0, 0.4, v) @ hin(z=0.4))
        M = lage(R_RUMPF, 2, 58, 0.4, v)
        S.kasten(M @ hin(z=0.5), (5.0, 1.8, 0.5), 'graphit', 0.12)
        leuchte((0, 0, 0.85), (4.0, 0.9, 0.3), wo=M)
        if not wrack:
            schrift('R-21', lage(R_RUMPF, 1, 1, 0.5, v) @ hin(z=0.44, dreh=0 if v < 0 else 180), 3.0)
    S.rohr([(-60, 0, 36), (-72, 0, 36), (-76, 0, 36.4)], 1.3, 'graphit', 10)
    S.kasten(hin(-20, 0, 29.4), (30, 9, 1.6), 'graphit', 0.3)     # Ionenwerfer am Bauch
    for x in (-30, -20, -10):
        leuchte((x, 0, 28.5), (5, 4, 0.4))
    S.fertig()
    if not wrack:
        beine((48, 0, 31.5), [(-14, 13, 31), (-14, -13, 31)], 17.0)
    abschluss('Raptor', R_RUMPF, wrack, 17.0, tiefer=7.0)


# ---- Abfangjaeger ------------------------------------------------------------------------------------------------------------
J_RUMPF = [(88, [(0.7, 37.0), (1.4, 36.6), (1.7, 36.0), (1.2, 35.1), (0.5, 34.8)]),
           (70, [(1.8, 39.6), (3.8, 38.6), (5.2, 36.0), (3.6, 33.4), (1.7, 32.6)]),
           (48, [(2.8, 42.2), (5.8, 40.6), (8.0, 36.2), (5.8, 31.4), (2.8, 30.2)]),
           (22, [(4.0, 45.0), (7.8, 42.8), (10.4, 36.8), (8.0, 29.6), (4.0, 28.0)]),
           (-8, [(4.8, 45.6), (9.2, 43.2), (11.4, 37.0), (9.0, 29.4), (4.6, 27.6)]),
           (-38, [(5.0, 44.8), (9.6, 42.8), (11.2, 37.0), (9.2, 30.6), (5.0, 29.0)]),
           (-62, [(4.6, 43.4), (8.4, 41.8), (9.6, 37.0), (8.2, 31.8), (4.6, 30.4)])]


def jaeger(schaden=0, schnee=0, neu=True):
    """Schlanker Jaeger mit nach vorn gepfeilten Fluegeln, Entenfluegeln und einem einzigen grossen Triebwerk."""
    if neu:
        k.neu(schaden)
    wrack = schaden == 2
    S = Satz()
    loft([ring(x, h) for x, h in J_RUMPF], 'graphit', 0.3)
    haeuten(S, J_RUMPF, (86, 72, 58, 44, 30, 14, -4, -22, -40, -61),
            {0: (None, None, None, None, None, 'weiss', 'team', 'weiss', 'graphit'), 1: ('weiss', 'team', 'weiss', 'graphit', 'weiss', 'weiss', 'team', 'weiss', 'weiss'),
             2: ('weiss', 'weiss', 'graphit', 'weiss', None, 'weiss', 'graphit', 'weiss', 'graphit'), 3: ('graphit',) * 9}, h=0.36)
    bug(S, 88, 1.6, 5.0)
    kanzel(S, [(68, [(0.7, 40.0), (1.5, 39.7), (2.6, 38.6)]), (57, [(1.7, 45.0), (3.2, 43.6), (4.6, 40.2)]), (45, [(2.0, 47.6), (3.8, 45.8), (5.4, 41.4)]), (30, [(1.8, 46.6), (3.4, 45.4), (5.4, 42.8)])], (1, 3))
    # Rueckenkamm mit leuchtenden Kuehlschlitzen bis zum Leitwerk
    kamm = [(30, [(1.6, 46.4), (2.8, 45.4), (4.4, 43.0)]), (12, [(2.0, 49.0), (3.2, 47.4), (4.8, 44.0)]), (-20, [(1.6, 48.4), (2.8, 47.0), (4.4, 43.8)]), (-46, [(0.8, 45.4), (1.6, 44.8), (3.0, 43.2)])]
    loft([ring(x, h) for x, h in kamm], 'weiss', 0.2)
    for x in range(6):
        M = auf((8 - x * 6, 0, 48.9 - x * 0.35), (0, 0, 1))
        S.kasten(M, (3.4, 3.4, 0.7), 'graphit', 0.14)
        leuchte((0, 0, 0.42), (2.2, 2.2, 0.3), wo=M)
    # Einlauf unter dem Bug, durch eine Kante geteilt
    for v in (1, -1):
        einlauf(S, [(38, [(0.6, 30.2), (8.4, 31.4), (7.8, 23.4), (0.6, 22.6)]), (20, [(0.6, 29.0), (9.6, 31.0), (8.6, 23.6), (0.6, 22.4)]), (-14, [(0.6, 28.6), (9.0, 31.0), (7.2, 26.2), (0.6, 25.6)])], v, 3)
        F = Flaeche([(9.5, 4, -46, 4.4, 37.2), (30, 6, -26, 2.8, 37.6), (52, 14, -4, 1.3, 38.2)], v)
        if not (wrack and v > 0):
            fluegel(S, F, [(0.10, 0.50, 0.10, 0.74, 'weiss'), (0.54, 0.95, 0.10, 0.74, 'graphit'), (1.02, 1.48, 0.12, 0.74, 'weiss'), (1.52, 1.90, 0.14, 0.74, 'team')],
                    ((0.12, 0.92, 'graphit'), (1.05, 1.88, 'weiss')))
            o = F.p(1.999, 0.4)                                # Rakete an der Fluegelspitze
            rakete(S, Matrix.Translation(o + Vector((2, v * 1.3, 0))), 21, 0.95)
            knochen(f'WEAPONA{1 if v > 0 else 2:02d}', o + Vector((9, v * 1.3, 0)))
            p = F.p(0.75, 0.36, -1)
            S.kasten(Matrix.Translation(p + Vector((0, 0, -0.9))), (9, 0.8, 2.0), 'graphit', 0.2)
            rakete(S, Matrix.Translation(p + Vector((2, 0, -2.8))), 21, 0.95)
            knochen(f'WEAPONA{3 if v > 0 else 4:02d}', p + Vector((9, 0, -2.8)))
        else:
            G = Flaeche([(9.5, 4, -46, 4.4, 37.2), (17, 5, -38, 3.8, 37.4)], v)
            G.haut('graphit')
            for w in (0.2, 0.45, 0.7):
                S.rohr([G.p(0.8, w), G.p(0.999, w) + Vector((0, v * 5, 1.0 - w * 3))], 0.5, 'stahl', 7)
            for i in (1, 3):
                knochen(f'WEAPONA{i:02d}', (6, v * 24, 35))
        knochen(f'WINGTIP{1 if v > 0 else 2:02d}', (-4, v * 53, 38))
        E = Flaeche([(7, 56, 38, 2.2, 39.4), (25, 42, 32, 0.9, 40.6)], v)
        fluegel(S, E, [(0.10, 0.50, 0.10, 0.75, 'weiss'), (0.55, 0.92, 0.12, 0.75, 'team')], ((0.1, 0.9, 'graphit'),), licht=False)
        B = Flaeche([(0, -40, -60, 1.8, 0), (13, -56, -68, 0.8, 0)], v, Matrix.Translation((0, 7.4, 31)) @ Matrix.Rotation(math.radians(-50), 4, 'X'))
        fluegel(S, B, [(0.10, 0.90, 0.12, 0.75, 'weiss')], ((0.1, 0.9, 'graphit'),), licht=False)
        T = Flaeche([(0, -30, -60, 2.4, 0), (13, -44, -66, 1.8, 0), (25, -57, -71, 1.0, 0)], v, Matrix.Translation((0, 7.2, 42.4)) @ Matrix.Rotation(math.radians(70), 4, 'X'))
        fluegel(S, T, [(0.08, 0.95, 0.10, 0.75, 'weiss'), (1.05, 1.88, 0.12, 0.75, 'team')], ((0.1, 1.85, 'graphit'),), licht=False)
        S.rohr([(24, v * 6.0, 45.0), (4, v * 6.6, 45.8), (-20, v * 7.0, 45.2), (-40, v * 7.2, 44.4)], 0.36, 'kupfer', 7, 6)
        S.gitter(lage(J_RUMPF, 1, -31, 0.5, v) @ hin(z=0.45), 8, 3.4, 8, 'graphit')
        M = lage(J_RUMPF, 2, 64, 0.4, v)
        S.kasten(M @ hin(z=0.45), (5.0, 1.5, 0.5), 'graphit', 0.12)
        leuchte((0, 0, 0.8), (4.0, 0.7, 0.3), wo=M)
        if not wrack:
            schrift('J-04', lage(J_RUMPF, 1, 5, 0.5, v) @ hin(z=0.38, dreh=0 if v < 0 else 180), 2.6)
    duese(S, hin(-64, 0, 37) @ HINTEN, 8.4, 11, 1)
    for i in range(8):                                        # Schubklappen rund um die Duese
        M = hin(-66, 0, 37) @ Matrix.Rotation(math.tau * i / 8, 4, 'X')
        S.kasten(M @ hin(0, 0, 9.8), (7.0, 4.6, 0.7), 'graphit' if i % 2 else 'weiss', 0.15, (0.9, 0.8))
    knochen('ENGINE02', (-73, 0, 37))
    S.fertig()
    if not wrack:
        beine((50, 0, 29), [(-16, 9.5, 31), (-16, -9.5, 31)], 15.0, 2.8)
    abschluss('Jaeger', J_RUMPF, wrack, 15.0, quer=-0.14, tiefer=10.0)


# ---- Plasma-Bomber -----------------------------------------------------------------------------------------------------------
B_RUMPF = [(86, [(1.6, 37.0), (3.2, 36.6), (4.4, 36.0), (3.2, 35.0), (1.4, 34.6)]),
           (68, [(4.0, 41.0), (8.0, 39.6), (12.0, 36.2), (8.4, 32.6), (4.0, 31.6)]),
           (44, [(6.0, 45.6), (12.0, 43.0), (18.0, 36.8), (13.0, 30.6), (6.4, 29.0)]),
           (14, [(8.0, 48.4), (16.0, 45.0), (24.0, 37.0), (18.0, 29.6), (9.0, 27.4)]),
           (-20, [(8.0, 47.6), (16.0, 44.8), (25.0, 37.0), (19.0, 29.8), (9.0, 27.8)]),
           (-50, [(7.0, 43.6), (14.0, 41.8), (22.0, 37.0), (17.0, 32.0), (8.0, 30.6)]),
           (-72, [(4.0, 39.4), (9.0, 38.6), (14.0, 36.8), (10.0, 34.6), (5.0, 34.0)])]
KERN = Vector((-6, 0, 47.0))


def bomber(schaden=0, schnee=0, neu=True):
    """Breiter Nurfluegler; im Ruecken liegt offen der Plasmakern, der die Bombe laedt."""
    if neu:
        k.neu(schaden)
    wrack = schaden == 2
    S = Satz()
    loft([ring(x, h) for x, h in B_RUMPF], 'graphit', 0.35)
    haeuten(S, B_RUMPF, (84, 70, 56, 42, 28, 12, -20, -38, -54, -70),
            {0: (None, None, None, None, 'weiss', None, 'weiss', 'team', 'weiss'), 1: ('weiss', 'team', 'weiss', 'weiss', 'team', None, 'weiss', 'weiss', 'graphit'),
             2: ('weiss', 'weiss', 'graphit', 'weiss', None, None, None, None, None), 3: ('graphit', 'weiss', 'graphit', 'weiss', 'graphit', 'weiss', 'graphit', 'weiss', 'graphit')}, h=0.48)
    bug(S, 86, 3.4, 4.0)
    kanzel(S, [(74, [(1.6, 40.0), (3.4, 39.4), (5.6, 38.0)]), (64, [(3.0, 45.2), (5.6, 43.8), (8.4, 40.0)]), (52, [(3.2, 47.4), (6.0, 45.8), (9.4, 42.2)]), (40, [(2.8, 47.0), (5.6, 46.2), (9.0, 43.8)])], (1, 2, 3))
    # Plasmakern: Wanne, Spulenringe, Haltearme, Leitungen zu den Fluegeln
    C = Matrix.Translation(KERN)
    S.dreh(C, [(13.4, -2.4), (13.4, 0.6), (12.4, 1.6), (10.6, 1.8), (10.0, 0.6), (9.4, -1.6), (0, -2.0)], 'graphit', 40)
    if an():
        kugel(tuple(KERN + Vector((0, 0, 0.4))), 5.4, 'licht', 30, 18, schicht='licht')
        drehteil([(9.3, 0.1), (8.5, 0.5), (7.6, 0.1)], 'licht', wo=C, seiten=36, zu=False, schicht='licht')
    for i in range(12):
        S.kasten(C @ hin(dreh=i * 30) @ hin(11.6, 0, 1.6), (2.8, 2.6, 1.8), 'kupfer' if i % 2 else 'hell', 0.3)
        S.bolzen(C @ hin(dreh=i * 30 + 15) @ hin(12.9, 0, 0.9), 0.26)
    for i in range(3):
        Q = C @ hin(dreh=i * 120 + 60)
        S.rohr([Q @ Vector(p) for p in ((12.6, 0, 1.0), (11.0, 0, 5.0), (7.0, 0, 7.4), (3.0, 0, 8.2))], 0.9, 'weiss', 10, 6)
        S.kasten(Q @ hin(10.6, 0, 5.6, kipp=-45), (3.4, 2.6, 1.4), 'team', 0.25)
    S.dreh(C @ hin(z=7.4), [(3.8, 0), (3.8, 1.0), (2.8, 1.6), (0, 1.8)], 'graphit', 24)
    S.gitter(auf((20, 0, 49.0), (0.05, 0, 1)), 11, 8, 11, 'graphit')
    for nr, v in enumerate((1, -1), 1):
        F = Flaeche([(20, 40, -58, 9.0, 37.0), (40, 2, -60, 5.0, 36.8), (66, -46, -70, 1.8, 36.4)], v)
        if not (wrack and v < 0):
            fluegel(S, F, [(0.10, 0.50, 0.10, 0.30, 'weiss'), (0.55, 0.96, 0.10, 0.36, 'weiss'), (0.62, 0.96, 0.39, 0.75, 'graphit'), (1.03, 1.35, 0.12, 0.44, 'graphit'), (1.03, 1.35, 0.47, 0.75, 'weiss'),
                           (1.39, 1.66, 0.12, 0.75, 'team'), (1.70, 1.92, 0.14, 0.75, 'weiss')], ((0.60, 0.95, 'weiss'), (1.03, 1.45, 'graphit'), (1.50, 1.90, 'weiss')))
            S.dreh(hin(-58, v * 66.6, 36.4) @ VORN, [(0, -13), (0.8, -12), (1.0, 0), (0.8, 9), (0, 15)], 'graphit', 12)
        else:
            G = Flaeche([(20, 40, -58, 9.0, 37.0), (33, 16, -58, 6.4, 36.8)], v)
            G.haut('graphit')
            for w in (0.15, 0.35, 0.55, 0.75):
                S.rohr([G.p(0.8, w), G.p(0.999, w) + Vector((0, v * 6, 1.4 - w * 4))], 0.7, 'stahl', 7)
        knochen(f'WINGTIP{nr:02d}', (-66, v * 66, 36.4))
        # Zwei Triebwerke je Seite auf dem Ruecken, flache Einlaeufe, breite Schlitzduesen
        for i, y in enumerate((20.5, 32.0)):
            x0 = 14 - i * 12
            h = 45.0 - i * 2.4
            b = 5.2 - i * 0.5
            einlauf(S, [(x0, [(y - b, h), (y + b, h - 1.0), (y + b, h - 7.4), (y - b, h - 6.0)]), (x0 - 14, [(y - b, h + 0.6), (y + b, h - 0.6), (y + b, h - 8), (y - b, h - 7)]),
                        (x0 - 44, [(y - b * 0.9, h - 1.6), (y + b * 0.9, h - 2.4), (y + b * 0.9, h - 7.8), (y - b * 0.9, h - 7)])], v, 3)
            viereck(S, [Vector((x0 - 13, v * (y - b * 0.78), h + 0.66)), Vector((x0 - 13, v * (y + b * 0.78), h - 0.44)), Vector((x0 - 2, v * (y + b * 0.78), h - 0.86)), Vector((x0 - 2, v * (y - b * 0.78), h + 0.10))], Vector((0, 0, 1)), 'team' if i else 'weiss', 0.4)
            S.gitter(auf((x0 - 24, v * y, h - 0.55), (-0.04, v * 0.10, 1)), 12, b * 1.4, 10, 'graphit')
            D = Vector((x0 - 46, v * y, h - 4.8))
            S.kasten(Matrix.Translation(D), (8, b * 2.0, 5.0), 'graphit', 0.5, (0.9, 0.9))
            S.kasten(Matrix.Translation(D + Vector((-4.0, 0, 0))), (0.8, b * 1.7, 3.6), 'schwarz', 0.2)
            leuchte(tuple(D + Vector((-4.5, 0, 0))), (0.4, b * 1.4, 2.0))
            for q in range(5):
                S.kasten(Matrix.Translation(D + Vector((-4.7, (q - 2) * b * 0.34, 0))), (1.0, 0.3, 3.2), 'stahl', 0.05)
            if i == 0:
                knochen(f'ENGINE{nr:02d}', D + Vector((-7, 0, 0)))
        T = Flaeche([(0, -34, -62, 2.6, 0), (20, -56, -72, 1.1, 0)], v, Matrix.Translation((0, 41, 38)) @ Matrix.Rotation(math.radians(74), 4, 'X'))
        if not (wrack and v < 0):
            fluegel(S, T, [(0.08, 0.50, 0.10, 0.75, 'weiss'), (0.54, 0.92, 0.12, 0.75, 'team')], ((0.1, 0.9, 'graphit'),), licht=False)
        S.rohr([KERN + Vector((2, v * 13, 0.4)), Vector((10, v * 17, 47.0)), Vector((22, v * 13, 46.6)), Vector((34, v * 9, 46.2))], 0.75, 'kupfer', 9, 6)
        S.rohr([KERN + Vector((-8, v * 11, 0.4)), Vector((-24, v * 12, 46.4)), Vector((-40, v * 10, 44.6))], 0.75, 'kupfer', 9, 6)
        M = lage(B_RUMPF, 2, 63, 0.35, v)
        S.kasten(M @ hin(z=0.6), (7.0, 2.2, 0.6), 'graphit', 0.14)
        leuchte((0, 0, 1.0), (5.8, 1.1, 0.3), wo=M)
        S.griff(lage(B_RUMPF, 1, 34, 0.6, v) @ hin(z=0.5), 2.6, 0.7)
        if not wrack:
            schrift('B-09', lage(B_RUMPF, 1, 20, 0.45, v) @ hin(z=0.5, dreh=0 if v < 0 else 180), 3.6)
    # Bombenschacht am Bauch mit der glimmenden Plasmabombe
    S.kasten(hin(-4, 0, 27.6), (34, 13, 1.6), 'graphit', 0.4)
    S.dreh(hin(-4, 0, 26.6) @ VORN, [(0, -11), (2.6, -9.6), (3.4, -5), (3.4, 5), (2.4, 9.4), (0, 11)], 'hell', 22)
    for x in (-10, -4, 2):
        S.dreh(hin(x, 0, 26.6) @ VORN, [(3.4, -0.6), (3.9, -0.4), (3.9, 0.4), (3.4, 0.6)], 'graphit', 22, False)
        if an():
            drehteil([(3.55, 1.2), (3.55, 2.6)], 'licht', wo=hin(x, 0, 26.6) @ VORN, seiten=20, zu=False, schicht='licht')
    knochen('WEAPONA01', (-4, 0, 24))
    knochen('REAKTOR', KERN)
    S.fertig()
    if not wrack:
        beine((56, 0, 30), [(-22, 17, 30), (-22, -17, 30)], 14.0, 3.6)
    abschluss('Bomber', B_RUMPF, wrack, 14.0, quer=0.10, tiefer=9.0)
