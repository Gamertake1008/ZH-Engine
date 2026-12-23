"""Feine, voll ausmodellierte Anbauteile fuer Mercers Fahrzeuge, massstaeblich gedacht: 11 Einheiten sind ein Meter.

Alles hier kommt als Schicht 'detail' ins Spiel: eigene Netze DETAILnn, die keinen Schatten werfen (W3DVolumetricShadow.cpp).
Ein Satz sammelt beliebig viele Teile je Farbe und legt sie am Ende als wenige grosse Netze ab.

Lage der Teile: eine Matrix, deren z-Achse aus der Flaeche heraus zeigt und deren x-Achse laengs liegt (siehe auf()).
"""
import math
import random

import bmesh
from mathutils import Matrix, Vector

import baukasten as k


def auf(ort, aus=(0, 0, 1), laengs=(1, 0, 0)):
    """Lage auf einer Flaeche: z = aus, x = laengs (in die Flaeche gekippt)."""
    z = Vector(aus).normalized()
    x = Vector(laengs)
    x = x - z * x.dot(z)
    if x.length < 1e-3:
        x = z.orthogonal()
    x.normalize()
    return Matrix.Translation(ort) @ Matrix((x, z.cross(x), z)).transposed().to_4x4()


def hin(x=0.0, y=0.0, z=0.0, dreh=0.0, kipp=0.0, roll=0.0):
    """Verschieben, dann drehen um z, y und x (Grad)."""
    M = Matrix.Translation((x, y, z))
    for w, a in ((dreh, 'Z'), (kipp, 'Y'), (roll, 'X')):
        if w:
            M = M @ Matrix.Rotation(math.radians(w), 4, a)
    return M


class Satz:
    def __init__(self, knochen='ROOTTRANSFORM', schicht='detail', wo=None):
        """wo: gemeinsame Verschiebung aller Teile beim Ablegen."""
        self.knochen, self.schicht, self.netze, self.wo = knochen, schicht, {}, wo

    def bm(self, art):
        if art not in self.netze:
            self.netze[art] = bmesh.new()
        return self.netze[art]

    # ---- Grundformen ------------------------------------------------------------------------------------------------
    def kasten(self, M, g, art, fase=0.0, oben=(1.0, 1.0)):
        """Quader um den Ursprung von M; fase bricht alle Kanten, oben verjuengt die Oberseite."""
        x, y, z = (q / 2 for q in g)
        bm = self.bm(art)
        if not fase:
            V = [bm.verts.new(M @ Vector((a * x * (oben[0] if c > 0 else 1), b * y * (oben[1] if c > 0 else 1), c * z))) for c in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for f in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                bm.faces.new([V[i] for i in f])
            return
        t = min(fase, x * 0.9, y * 0.9, z * 0.9)
        ringe = []
        for c, e in ((-z, t), (-z + t, 0), (z - t, 0), (z, t)):   # vier Hoehen, je acht Ecken
            sx, sy = (oben if c > 0 else (1, 1))
            X, Y = x * sx - e, y * sy - e
            s = t * 0.8
            ringe.append([bm.verts.new(M @ Vector((a, b, c))) for a, b in ((-X + s, -Y), (X - s, -Y), (X, -Y + s), (X, Y - s), (X - s, Y), (-X + s, Y), (-X, Y - s), (-X, -Y + s))])
        for a, b in zip(ringe, ringe[1:]):
            for i in range(8):
                bm.faces.new((a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i]))
        bm.faces.new(ringe[-1])
        bm.faces.new(ringe[0][::-1])

    def dreh(self, M, kurve, art, seiten=16, zu=True):
        """Drehkoerper um z: kurve = [(r, z)] von unten nach oben; r = 0 schliesst mit einer Spitze."""
        bm = self.bm(art)
        ringe = []
        for r, z in kurve:
            ringe.append([bm.verts.new(M @ Vector((0, 0, z)))] if r < 1e-4 else [bm.verts.new(M @ Vector((r * math.cos(math.tau * i / seiten), r * math.sin(math.tau * i / seiten), z))) for i in range(seiten)])
        for a, b in zip(ringe, ringe[1:]):
            for i in range(seiten):
                j = (i + 1) % seiten
                e = [a[i], a[j], b[j], b[i]] if len(a) > 1 and len(b) > 1 else [a[0], b[j], b[i]] if len(b) > 1 else [a[i], a[j], b[0]]
                if len(set(e)) > 2 and (len(a) > 1 or len(b) > 1):
                    bm.faces.new(e)
        if zu and len(ringe[-1]) > 1:
            bm.faces.new(ringe[-1])

    def rohr(self, punkte, r, art, seiten=6, weich=0, wo=None):
        """Rohr durch die Punkte; weich > 0 rundet mit so vielen Zwischenschritten."""
        P = [Vector(p) for p in punkte]
        if weich and len(P) > 2:
            Q, B = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]], []
            for i in range(1, len(Q) - 2):
                a, b, c, d = Q[i - 1:i + 3]
                for j in range(weich):
                    t = j / weich
                    B.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
            P = B + [P[-1]]
        if wo:
            P = [wo @ p for p in P]
        bm, ringe, u = self.bm(art), [], None
        for i, p in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            u = (u - t * u.dot(t)) if u else t.orthogonal()
            u.normalize()
            v = t.cross(u)
            ringe.append([bm.verts.new(p + (u * math.cos(q) + v * math.sin(q)) * r) for q in (math.tau * j / seiten for j in range(seiten))])
        for a, b in zip(ringe, ringe[1:]):
            for j in range(seiten):
                bm.faces.new((a[j], a[(j + 1) % seiten], b[(j + 1) % seiten], b[j]))
        bm.faces.new(ringe[0][::-1])
        bm.faces.new(ringe[-1])

    # ---- Kleinteile -------------------------------------------------------------------------------------------------
    def bolzen(self, M, r=0.24, art='stahl'):
        """Sechskantkopf auf Unterlegscheibe."""
        self.dreh(M, [(r * 1.35, 0), (r * 1.35, r * 0.25)], art, 8)
        self.dreh(M, [(r, r * 0.2), (r, r * 0.85), (r * 0.8, r * 1.05)], art, 6)

    def reihe(self, a, b, n, aus=(0, 0, 1), r=0.24, art='stahl'):
        a, b = Vector(a), Vector(b)
        for i in range(n):
            self.bolzen(auf(a.lerp(b, i / max(1, n - 1)), aus), r, art)

    def griff(self, M, l=2.6, h=0.75, r=0.13, art='graphit'):
        self.rohr([(-l / 2, 0, 0), (-l / 2, 0, h * 0.8), (-l / 2 + h * 0.35, 0, h), (l / 2 - h * 0.35, 0, h), (l / 2, 0, h * 0.8), (l / 2, 0, 0)], r, art, 6, wo=M)
        for v in (-1, 1):
            self.kasten(M @ hin(v * l / 2, 0, 0.06), (0.6, 0.45, 0.14), art)

    def oese(self, M, r=0.62, art='graphit'):
        """Verzurroese: Sockel und Ring."""
        self.kasten(M @ hin(z=0.12), (1.1, 0.7, 0.26), art, 0.08)
        self.rohr([(0, r * math.cos(q), 0.25 + r + r * math.sin(q)) for q in (math.tau * i / 10 - 1.57 for i in range(11))], 0.13, art, 5, wo=M @ hin(roll=35))

    def scharnier(self, M, l=1.8, art='stahl'):
        self.rohr([(-l / 2, 0, 0.2), (l / 2, 0, 0.2)], 0.2, art, 7, wo=M)
        for v in (-1, 1):
            self.kasten(M @ hin(0, v * 0.45, 0.06), (l * 0.8, 0.75, 0.14), art)
            for x in (-0.28, 0.28):
                self.bolzen(M @ hin(x * l, v * 0.5, 0.1), 0.12, art)

    def naht(self, punkte, r=0.13, art='hell'):
        """Schweissraupe mit unregelmaessiger Dicke."""
        P = [Vector(p) for p in punkte]
        R = random.Random(len(P) + int(P[0].x * 10))
        for a, b in zip(P, P[1:]):
            n = max(2, int((b - a).length / 0.9))
            for i in range(n):
                self.rohr([a.lerp(b, i / n), a.lerp(b, (i + 0.92) / n)], r * R.uniform(0.8, 1.2), art, 5)

    def gitter(self, M, b, h, n, art='hell', quer=False, tief=0.5):
        """Lueftungsgitter: Rahmen, dunkler Schacht, schraege Lamellen."""
        if quer:
            M, b, h = M @ hin(dreh=90), h, b
        self.kasten(M @ hin(z=0.03), (b, h, 0.06), 'schwarz')
        for v in (-1, 1):
            self.kasten(M @ hin(0, v * (h / 2 + 0.2), tief / 2), (b + 0.8, 0.42, tief), art, 0.08)
            self.kasten(M @ hin(v * (b / 2 + 0.2), 0, tief / 2), (0.42, h, tief), art, 0.08)
        for i in range(n):
            self.kasten(M @ hin((i + 0.5) / n * b - b / 2, 0, tief * 0.45, kipp=38), (b / n * 0.86, h, 0.10), art)
        for v in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            self.bolzen(M @ hin(v[0] * (b / 2 + 0.2), v[1] * (h / 2 + 0.2), tief), 0.13)

    def maschen(self, M, b, h, weite=0.8, art='graphit', r=0.06):
        """Drahtgeflecht vor dunklem Schacht."""
        self.kasten(M @ hin(z=0.03), (b, h, 0.06), 'schwarz')
        for i in range(1, int(b / weite)):
            self.kasten(M @ hin(i * weite - b / 2, 0, 0.20), (r * 2, h, r * 2), art)
        for i in range(1, int(h / weite)):
            self.kasten(M @ hin(0, i * weite - h / 2, 0.20 + r), (b, r * 2, r * 2), art)
        for v in (-1, 1):
            self.kasten(M @ hin(0, v * h / 2, 0.18), (b + 0.4, 0.4, 0.36), art, 0.06)
            self.kasten(M @ hin(v * b / 2, 0, 0.18), (0.4, h + 0.4, 0.36), art, 0.06)

    def deckel(self, M, b, h, art='weiss', griff=True):
        """Wartungsklappe mit Spalt, Scharnieren, Schrauben, Griff."""
        self.kasten(M @ hin(z=0.03), (b + 0.45, h + 0.45, 0.06), 'schwarz')
        self.kasten(M @ hin(z=0.14), (b, h, 0.28), art, 0.09)
        n = max(2, int(b / 2.0))
        for i in range(n):
            for v in (-1, 1):
                self.bolzen(M @ hin((i + 0.5) / n * b - b / 2, v * (h / 2 - 0.42), 0.27), 0.14)
        for x in (-0.28, 0.28):
            self.scharnier(M @ hin(x * b, h / 2 + 0.1, 0.18), min(1.5, b * 0.25))
        if griff and h > 2.6:
            self.griff(M @ hin(0, -h * 0.12, 0.27), min(2.2, b * 0.45), 0.55, 0.11)

    def spiegel(self, M, art='graphit', b=1.7):
        """Winkelspiegel: schraeges Gehaeuse, Glas nach +x, Blende."""
        self.kasten(M @ hin(-0.15, 0, 0.5), (1.15, b, 1.0), art, 0.12, (0.72, 0.92))
        self.kasten(M @ hin(0.40, 0, 0.52, kipp=-10), (0.12, b * 0.78, 0.52), 'glas')
        self.kasten(M @ hin(0.25, 0, 1.03), (1.0, b * 1.04, 0.1), art)

    def luke(self, M, r=3.0, art='weiss', spiegel=0, offen=0):
        """Runde Luke: Ring mit Schrauben, gewoelbter Deckel, Scharnier, Griffe; auf Wunsch Winkelspiegel rundum."""
        self.dreh(M, [(r * 1.28, 0), (r * 1.28, 0.35), (r * 1.20, 0.5), (r * 1.06, 0.5), (r * 1.04, 0.2)], art, 28)
        for i in range(14):
            self.bolzen(M @ hin(dreh=i * 360 / 14) @ hin(r * 1.17, 0, 0.45), 0.15)
        self.dreh(M, [(r * 1.04, 0.2), (r, 0.22), (r, 0.72), (r * 0.94, 0.86), (r * 0.62, 0.96), (r * 0.58, 1.10), (r * 0.50, 1.16), (0, 1.2)], art, 28)
        self.griff(M @ hin(r * 0.42, 0, 1.12, dreh=90), r * 0.62, 0.55)
        self.kasten(M @ hin(-r * 1.02, 0, 0.7), (r * 0.5, r * 0.75, 0.75), 'graphit', 0.12)
        self.rohr([(-r * 1.12, -r * 0.5, 0.75), (-r * 1.12, r * 0.5, 0.75)], 0.3, 'stahl', 8, wo=M)
        for i in range(spiegel):
            q = (i + 0.5) * 360 / spiegel
            self.spiegel(M @ hin(dreh=q) @ hin(r * 1.42, 0, 0.0), b=1.5)

    def kiste(self, M, g, art='hell', riegel=2):
        """Staukasten: Deckel mit Ueberstand, Sicken, Riegel, Scharniere, Griffe an den Enden. M liegt auf dem Boden der Kiste."""
        l, b, h = g
        self.kasten(M @ hin(z=h * 0.42), (l, b, h * 0.84), art, 0.14)
        self.kasten(M @ hin(z=h * 0.90), (l + 0.24, b + 0.24, h * 0.18), art, 0.10)
        for v in (-1, 1):
            n = max(2, round(l / 3.2))
            for i in range(n):
                self.kasten(M @ hin((i + 0.5) / n * l - l / 2, v * b / 2, h * 0.40), (l / n * 0.62, 0.18, h * 0.46), art, 0.07)
            self.griff(M @ hin(v * l / 2, 0, h * 0.45, kipp=90 * v, dreh=0) @ hin(dreh=90), min(2.2, b * 0.5), 0.6)
            for i in range(riegel):
                x = ((i + 0.5) / riegel - 0.5) * l * 0.9
                self.kasten(M @ hin(x, v * (b / 2 + 0.18), h * 0.76), (0.55, 0.22, h * 0.34), 'stahl', 0.05)
                self.rohr([(x - 0.3, v * (b / 2 + 0.32), h * 0.68), (x + 0.3, v * (b / 2 + 0.32), h * 0.68)], 0.1, 'stahl', 5, wo=M)

    def kanister(self, M, art='graphit'):
        """Benzinkanister, stehend, 47 x 17 x 35 cm."""
        l, b, h = 3.8, 1.8, 5.0
        self.kasten(M @ hin(z=h / 2), (l, b, h), art, 0.32)
        for v in (-1, 1):
            for w in (-1, 1):
                self.kasten(M @ hin(0, v * b / 2, h * 0.47, roll=0) @ Matrix.Rotation(w * 0.86, 4, 'Y'), (l * 1.0, 0.16, 0.26), art)
            self.kasten(M @ hin(0, v * 0.45, h + 0.32), (l * 0.5, 0.2, 0.22), art)
        self.kasten(M @ hin(0, 0, h + 0.32), (l * 0.5, 0.2, 0.22), art)
        self.dreh(M @ hin(l * 0.36, 0, h - 0.1), [(0.42, 0), (0.42, 0.55), (0.5, 0.55), (0.5, 0.85)], 'stahl', 8)

    def plane(self, M, l, r, art='plane', gurte=3, saat=1):
        """Aufgerollte Plane, liegt laengs x auf der Flaeche."""
        R = random.Random(saat)
        n, bm = max(6, int(l / 1.1)), self.bm(art)
        ringe = []
        for i in range(n + 1):
            x = l * (i / n - 0.5)
            eng = 1 - 0.13 * max(0, math.cos(math.tau * (i / n * gurte - 0.5))) ** 6
            ringe.append([bm.verts.new(M @ Vector((x, r * eng * R.uniform(0.93, 1.05) * math.cos(q), max(0.02, r * 0.92 + r * eng * R.uniform(0.93, 1.05) * math.sin(q) * 0.9)))) for q in (math.tau * j / 14 for j in range(14))])
        for a, b in zip(ringe, ringe[1:]):
            for j in range(14):
                bm.faces.new((a[j], a[(j + 1) % 14], b[(j + 1) % 14], b[j]))
        bm.faces.new(ringe[0][::-1])
        bm.faces.new(ringe[-1])
        for i in range(gurte):
            x = l * ((i + 0.5) / gurte - 0.5)
            self.dreh(M @ hin(x - 0.22, 0, r * 0.92, kipp=90), [(r * 0.90, 0), (r * 0.96, 0), (r * 0.96, 0.44), (r * 0.90, 0.44)], 'graphit', 14, False)
            self.kasten(M @ hin(x, r * 0.66, r * 1.55, roll=-48), (0.6, 0.6, 0.12), 'stahl')

    def seil(self, punkte, r=0.26, art='stahl', weich=6):
        """Abschleppseil mit Pressklemmen und Oesen an beiden Enden."""
        P = [Vector(p) for p in punkte]
        self.rohr(P, r, art, 6, weich)
        for a, b in ((P[0], P[1]), (P[-1], P[-2])):
            t = (a - b).normalized()
            M = auf(a, t.orthogonal() if abs(t.z) > 0.9 else (0, 0, 1), t)
            self.rohr([a - t * 1.4, a], r * 1.7, 'graphit', 7)
            self.rohr([M @ Vector((0.75 + 0.75 * math.cos(q), 0.62 * math.sin(q), 0)) for q in (math.pi + math.tau * i / 10 for i in range(11))], r * 0.95, art, 5)

    def halter(self, M, b=0.9):
        """Klammer fuer Werkzeug und Seile."""
        self.kasten(M @ hin(z=0.35), (0.5, b, 0.7), 'graphit', 0.08)
        self.kasten(M @ hin(0, b * 0.55, 0.4), (0.4, 0.2, 0.5), 'stahl')

    def schaufel(self, M):
        self.rohr([(-6.0, 0, 0.45), (5.2, 0, 0.45)], 0.20, 'holz', 7, wo=M)
        self.rohr([(-6.0, -0.6, 0.45), (-6.0, 0.6, 0.45)], 0.18, 'holz', 6, wo=M)
        self.kasten(M @ hin(7.0, 0, 0.42), (3.8, 2.6, 0.16), 'stahl', 0.06, (0.9, 0.8))
        self.kasten(M @ hin(5.4, 0, 0.52), (1.6, 0.6, 0.3), 'stahl', 0.08)
        for x in (-3.2, 2.6):
            self.halter(M @ hin(x))

    def axt(self, M):
        self.rohr([(-5, 0, 0.4), (4.4, 0, 0.4)], 0.18, 'holz', 7, wo=M)
        self.kasten(M @ hin(4.2, 0.7, 0.4), (1.2, 2.4, 0.42), 'stahl', 0.12, (1.0, 0.8))
        for x in (-2.8, 1.8):
            self.halter(M @ hin(x))

    def stange(self, M, l=13):
        self.rohr([(-l / 2, 0, 0.4), (l / 2 - 0.8, 0, 0.4), (l / 2, 0, 0.75)], 0.17, 'stahl', 6, wo=M)
        for x in (-l * 0.3, l * 0.3):
            self.halter(M @ hin(x), 0.7)

    def loescher(self, M, art='rot'):
        """Feuerloescher in Halterung, liegt laengs x."""
        self.dreh(M @ hin(-2.0, 0, 0.8, kipp=90), [(0.3, -0.2), (0.75, 0), (0.75, 3.6), (0.35, 4.1), (0.3, 4.5), (0, 4.5)], art, 12)
        for x in (-1.2, 0.8):
            self.dreh(M @ hin(x, 0, 0.8, kipp=90), [(0.82, 0), (0.82, 0.35), (0.72, 0.35)], 'graphit', 12, False)
        self.kasten(M @ hin(-0.2, 0, 0.15), (3.0, 1.0, 0.3), 'graphit')

    def lampe(self, M, r=1.0, art='graphit', korb=True):
        """Scheinwerfer, leuchtet nach +x."""
        self.dreh(M @ hin(-1.0, kipp=90), [(0, -0.4), (r * 0.6, -0.3), (r, 0.5), (r * 1.08, 1.0), (r * 1.08, 1.35), (r * 0.94, 1.35), (r * 0.88, 1.15)], art, 14, False)
        self.dreh(M @ hin(0.05, kipp=90), [(r * 0.90, 0), (r * 0.5, 0.18), (0, 0.24)], 'glas', 14)
        self.kasten(M @ hin(-0.5, 0, -r * 1.15), (0.9, 0.7, 0.6), art)
        if korb:
            for y in (-0.55, 0.55):
                self.rohr([(-0.6, y * r, r * 1.35), (0.7, y * r, r * 1.35), (0.9, y * r, r * 0.9), (0.9, y * r, -r * 1.3)], 0.09, art, 5, wo=M)
            self.rohr([(0.9, -r * 0.9, 0), (0.9, r * 0.9, 0)], 0.09, art, 5, wo=M)

    def nebel(self, M, n=6, reihen=2):
        """Nebelwerfer: Rohre nach +x aus einem Block."""
        b = n / reihen * 1.35
        self.kasten(M @ hin(-0.8, 0, 0.3), (1.2, b + 0.4, reihen * 1.35 + 0.3), 'graphit', 0.15)
        for i in range(n // reihen):
            for j in range(reihen):
                y, z = (i - (n // reihen - 1) / 2) * 1.35, (j - (reihen - 1) / 2) * 1.35 + 0.3
                self.dreh(M @ hin(-0.4, y, z, kipp=78, dreh=(y * 5)), [(0.5, 0), (0.5, 2.0), (0.58, 2.0), (0.58, 2.4), (0.44, 2.4), (0.44, 1.6), (0, 1.6)], 'hell', 10)

    def mg(self, M, rohr=9.0):
        """Schweres Maschinengewehr nach +x mit Kasten, Wiege, Mantelrohr, Visier."""
        self.kasten(M @ hin(-1.5, 0, 0), (6.2, 0.95, 1.15), 'graphit', 0.12)
        self.kasten(M @ hin(-1.2, 0, 0.66), (4.4, 0.7, 0.24), 'stahl', 0.06)
        self.kasten(M @ hin(1.9, 0, 0.75), (0.25, 0.25, 0.55), 'stahl')
        self.dreh(M @ hin(1.6, kipp=90), [(0.52, 0), (0.52, rohr * 0.32), (0.32, rohr * 0.34), (0.24, rohr * 0.36), (0.24, rohr - 0.9), (0.38, rohr - 0.9), (0.38, rohr), (0.16, rohr), (0.16, rohr - 0.5), (0, rohr - 0.5)], 'stahl', 10)
        for i in range(5):
            for q in range(3):
                self.kasten(M @ hin(2.2 + i * rohr * 0.055, 0, 0, roll=q * 60), (rohr * 0.028, 1.08, 0.2), 'schwarz')
        self.kasten(M @ hin(-1.0, 1.35, -0.3), (2.6, 1.7, 1.9), 'hell', 0.12)
        self.kasten(M @ hin(-0.4, 0.62, 0.45), (1.3, 0.9, 0.22), 'kupfer')
        for v in (-1, 1):
            self.rohr([(-4.5, v * 0.42, 0.3), (-5.3, v * 0.5, 0.2), (-5.3, v * 0.5, -0.8)], 0.15, 'graphit', 6, wo=M)
        self.kasten(M @ hin(-0.8, 0, -0.95), (2.0, 1.4, 1.0), 'graphit', 0.12)

    def antenne(self, M, h=18.0, neig=0.05):
        self.kasten(M @ hin(z=0.15), (1.7, 1.7, 0.3), 'graphit', 0.08)
        for a in (-1, 1):
            for b in (-1, 1):
                self.bolzen(M @ hin(a * 0.6, b * 0.6, 0.3), 0.12)
        self.dreh(M, [(0.6, 0.3), (0.6, 0.7), (0.42, 0.9), (0.55, 1.1), (0.42, 1.3), (0.55, 1.5), (0.42, 1.7), (0.5, 2.6), (0.22, 3.0), (0, 3.0)], 'graphit', 10)
        if k.ZUSTAND['schaden'] < 2:
            self.rohr([(0, 0, 2.8), (-neig * h * 0.2, 0, h * 0.4), (-neig * h * 0.7, 0, h * 0.75), (-neig * h * 1.3, 0, h)], 0.12, 'graphit', 5, wo=M)

    def kachel(self, M, g, art='weiss', schrauben=True):
        """Reaktivpanzer-Kasten auf der Flaeche."""
        l, b, h = g
        self.kasten(M @ hin(z=h * 0.12), (l * 0.86, b * 0.86, h * 0.24), 'schwarz')
        self.kasten(M @ hin(z=h * 0.60), (l, b, h * 0.80), art, 0.17, (0.95, 0.95))
        self.kasten(M @ hin(z=h * 1.0), (l * 0.62, b * 0.58, 0.16), art, 0.06)
        if schrauben:
            for a in (-1, 1):
                for c in (-1, 1):
                    self.bolzen(M @ hin(a * (l / 2 - 0.62), c * (b / 2 - 0.62), h), 0.17)

    def panzerplatte(self, M, plan, h, art='weiss', schrauben=0, spalt=0.16, r=0.2):
        """Aufgesetzte Platte mit beliebigem Umriss [(x, y)] gegen den Uhrzeigersinn: Schattenfuge, Fase, Schrauben entlang des Rands."""
        n = len(plan)
        m = Vector((sum(p[0] for p in plan) / n, sum(p[1] for p in plan) / n))
        P = [Vector(p) for p in plan]
        def innen(e):
            aus = []
            for i in range(n):
                a, b, c = P[i - 1], P[i], P[(i + 1) % n]
                u, v = (b - a).normalized(), (c - b).normalized()
                nu, nv = Vector((-u.y, u.x)), Vector((-v.y, v.x))
                w = (nu + nv)
                w = w / max(0.35, w.dot(nu))
                aus.append(b + w * e)
            return aus
        def ring(bm, e, z):
            return [bm.verts.new(M @ Vector((p.x, p.y, z))) for p in innen(e)]
        bm = self.bm('schwarz')
        a, b = ring(bm, -spalt, 0.0), ring(bm, -spalt, 0.05)
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        bm.faces.new(b)
        bm = self.bm(art)
        R = [ring(bm, 0, 0.05), ring(bm, 0, h - 0.14), ring(bm, 0.14, h)]
        for a, b in zip(R, R[1:]):
            for i in range(n):
                bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        bm.faces.new(R[-1])
        if schrauben:
            Q = innen(0.62)
            for i in range(n):
                a, b = Q[i], Q[(i + 1) % n]
                z = max(1, round((b - a).length / schrauben))
                for j in range(z):
                    q = a.lerp(b, j / z)
                    self.bolzen(M @ hin(q.x, q.y, h), r)

    def riffel(self, M, l, b, art='graphit'):
        """Trittflaeche: versetzte Riffeln auf einem Blech."""
        self.kasten(M @ hin(z=0.09), (l, b, 0.18), art, 0.05)
        nx, ny = int(l / 0.8), int(b / 0.8)
        for i in range(nx):
            for j in range(ny):
                self.kasten(M @ hin((i + 0.5) * l / nx - l / 2, (j + 0.5) * b / ny - b / 2, 0.21, dreh=45 if (i + j) % 2 else -45), (0.62, 0.16, 0.10), art)

    def filter(self, M, l, b, h, art='weiss'):
        """Luftfiltergehaeuse: Kasten mit Seitengittern, Deckel, Zyklonrohren und Schelle."""
        self.kasten(M @ hin(z=h / 2), (l, b, h), art, 0.35, (0.94, 0.90))
        for v in (-1, 1):
            self.gitter(M @ hin(0, v * (b / 2 - 0.12), h * 0.48, roll=-90 * v), l * 0.62, h * 0.44, max(4, int(l / 1.4)), 'graphit', tief=0.36)
        self.deckel(M @ hin(-l * 0.18, 0, h), l * 0.44, b * 0.62, art, False)
        for i in range(3):
            self.dreh(M @ hin(l * (0.16 + i * 0.13), 0, h - 0.05), [(l * 0.052, 0), (l * 0.052, 0.8), (l * 0.062, 0.8), (l * 0.062, 1.0), (l * 0.03, 1.15), (0, 1.15)], 'graphit', 12)

    def leitung(self, punkte, r=0.2, art='stahl', schellen=4.0):
        """Fest verlegte Leitung mit Schellen."""
        self.rohr(punkte, r, art, 7)
        for a, b in zip(punkte, punkte[1:]):
            a, b = Vector(a), Vector(b)
            n = int((b - a).length / schellen)
            for i in range(n):
                p = a.lerp(b, (i + 0.5) / n)
                self.kasten(auf(p, (0, 0, 1), b - a), (0.5, r * 4.2, r * 2.4), 'graphit', 0.05)
                for v in (-1, 1):
                    self.bolzen(auf(p, (0, 0, 1), b - a) @ hin(0, v * r * 2.6, -r * 0.3), 0.11)

    def geblaese(self, M, r, tief=2.4, blaetter=11, art='weiss', gitter=True):
        """Mantelgeblaese: Ring mit Schrauben, Leitschaufeln, Nabe, Schutzgitter; saugt entlang -z."""
        self.dreh(M, [(r * 0.90, -tief), (r * 1.10, -tief), (r * 1.14, -tief * 0.5), (r * 1.14, 0), (r * 1.06, 0.4), (r * 0.96, 0.3), (r * 0.90, -0.3), (r * 0.90, -tief)], art, 36, False)
        self.dreh(M @ hin(z=-tief * 0.95), [(r * 0.92, 0), (0, 0.01)], 'schwarz', 24, False)
        for i in range(blaetter):
            self.kasten(M @ hin(z=-tief * 0.45, dreh=i * 360 / blaetter) @ hin(r * 0.54, 0, 0, roll=34), (r * 0.74, r * 0.34, 0.12), 'stahl')
        self.dreh(M @ hin(z=-tief * 0.7), [(r * 0.24, 0), (r * 0.24, tief * 0.55), (r * 0.14, tief * 0.75), (0, tief * 0.8)], 'graphit', 16)
        for i in range(12):
            self.bolzen(M @ hin(dreh=i * 30 + 15) @ hin(r * 1.07, 0, 0.32), 0.16)
        if gitter:
            for q in (0.34, 0.56, 0.78):
                self.rohr([(r * q * math.cos(w), r * q * math.sin(w), 0.12) for w in (math.tau * i / 24 for i in range(25))], 0.08, 'graphit', 4, wo=M)
            for i in range(6):
                self.kasten(M @ hin(dreh=i * 60) @ hin(r * 0.52, 0, 0.14), (r * 0.82, 0.18, 0.18), 'graphit')

    def duese(self, M, r, l, art='graphit'):
        """Triebwerksduese: Strahl nach +z, Lamellenring, Flansch, innerer Kegel."""
        self.dreh(M, [(r * 1.12, -l * 0.35), (r * 1.18, -l * 0.3), (r * 1.18, -l * 0.18), (r * 1.05, -l * 0.12), (r * 1.05, 0.0), (r * 0.84, l * 0.62), (r * 0.78, l * 0.62), (r * 0.80, 0.0), (r * 0.66, -l * 0.2)], art, 28, False)
        for i in range(14):
            self.kasten(M @ hin(dreh=i * 360 / 14) @ hin(r * 0.965, 0, l * 0.30, kipp=-math.degrees(math.atan2(r * 0.21, l * 0.62))), (0.22, r * 0.34, l * 0.60), 'stahl')
        for i in range(10):
            self.bolzen(M @ hin(dreh=i * 36) @ hin(r * 1.18, 0, -l * 0.24, kipp=90), 0.14)

    # ---- Laufwerk ---------------------------------------------------------------------------------------------------
    def laufrad(self, x, y, z, r, b, v, art='hell', seiten=26):
        """Doppellaufrad mit Gummi, gepraegter Scheibe, Schraubenkranz und Nabe; v = Aussenseite."""
        M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(-90 * v), 4, 'X')
        for s in (-1, 1):                                      # zwei Raeder nebeneinander, dazwischen laeuft der Fuehrungszahn
            m = s * b * 0.29
            self.dreh(M, [(r * 0.80, m - b * 0.20), (r * 0.97, m - b * 0.20), (r, m - b * 0.16), (r, m + b * 0.16), (r * 0.97, m + b * 0.20), (r * 0.80, m + b * 0.20)], 'schwarz', seiten, False)
        a = b * 0.49
        self.dreh(M, [(r * 0.81, a), (r * 0.76, a + 0.05), (r * 0.73, a - b * 0.16), (r * 0.50, a - b * 0.24), (r * 0.40, a - b * 0.10), (r * 0.36, a + 0.1), (r * 0.24, a + 0.1), (r * 0.22, a + 0.45), (r * 0.17, a + 0.6), (0, a + 0.62)], art, seiten)
        for i in range(10):
            self.bolzen(M @ hin(dreh=i * 36) @ hin(r * 0.30, 0, a + 0.08), 0.15)
        for i in range(8):                                     # Rippen in der Scheibe
            self.kasten(M @ hin(dreh=i * 45 + 9) @ hin(r * 0.58, 0, a - b * 0.17), (r * 0.30, 0.34, b * 0.12), art, 0.06)
        self.dreh(M, [(r * 0.7, -a + 0.1), (0, -a)][::-1], 'graphit', seiten // 2, False)

    def strassenrad(self, v, r, b, art='hell', stollen=22):
        """Gelaendereifen um den Ursprung, Achse y, v = Aussenseite: Profilbloecke, Flanke mit Rippen, Beadlock-Felge, Nabe, Bremsscheibe."""
        M = Matrix.Rotation(math.radians(-90 * v), 4, 'X')
        self.dreh(M, [(r * 0.60, -b * 0.42), (r * 0.70, -b * 0.50), (r * 0.88, -b * 0.50), (r * 0.95, -b * 0.40), (r * 0.95, b * 0.40), (r * 0.88, b * 0.50), (r * 0.70, b * 0.50), (r * 0.60, b * 0.42)], 'gummi', 40, False)
        for i in range(stollen):
            q = i * 360 / stollen
            for s, w in ((-1, 0), (1, 180 / stollen)):         # zwei Reihen versetzter, schraeger Stollen, um die Schulter gezogen
                self.kasten(M @ hin(dreh=q + w) @ hin(r * 0.965, 0, s * b * 0.23, kipp=90) @ hin(dreh=s * 16), (b * 0.42, r * 0.16, r * 0.09), 'gummi', 0.06, (0.94, 0.8))
                self.kasten(M @ hin(dreh=q + w) @ hin(r * 0.90, 0, s * b * 0.49), (r * 0.12, r * 0.13, b * 0.05), 'gummi')
        a = b * 0.46
        self.dreh(M, [(r * 0.64, a - b * 0.05), (r * 0.64, a), (r * 0.60, a + 0.12), (r * 0.54, a + 0.12), (r * 0.52, a - 0.1), (r * 0.48, a - b * 0.34), (r * 0.30, a - b * 0.40), (r * 0.27, a - b * 0.10), (r * 0.22, a + 0.05), (r * 0.12, a + 0.2), (0, a + 0.22)], art, 36)
        for i in range(16):
            self.bolzen(M @ hin(dreh=i * 22.5) @ hin(r * 0.57, 0, a + 0.12), 0.15)
        for i in range(8):
            self.bolzen(M @ hin(dreh=i * 45 + 10) @ hin(r * 0.21, 0, a + 0.0), 0.2)
            self.kasten(M @ hin(dreh=i * 45) @ hin(r * 0.39, 0, a - b * 0.30), (r * 0.24, r * 0.09, b * 0.20), art, 0.08)
        self.rohr([M @ Vector((r * 0.1, 0, a + 0.2)), M @ Vector((r * 0.3, 0, a + 0.35)), M @ Vector((r * 0.5, 0, a + 0.05))], 0.12, 'gummi', 5, 4)
        self.dreh(M, [(r * 0.5, -b * 0.30), (r * 0.5, -b * 0.36), (0, -b * 0.36)], 'stahl', 24)
        self.dreh(M, [(r * 0.62, -b * 0.42), (r * 0.40, -b * 0.36)], 'graphit', 24, False)

    def armglied(self, a, b, breit, dick, art='weiss', quer=(0, 1, 0)):
        """Gepanzertes Armglied zwischen zwei Gelenken: Traeger, Deckbleche mit Schrauben, Hydraulikzylinder, Leitung."""
        a, b = Vector(a), Vector(b)
        l = (b - a).length
        M = auf((a + b) / 2, Vector(quer).cross(b - a), b - a)       # x laengs, y quer, z oben
        self.kasten(M, (l * 0.96, breit * 0.72, dick * 0.72), 'graphit', dick * 0.14)
        self.kasten(M @ hin(-l * 0.06, 0, dick * 0.12), (l * 0.62, breit, dick), art, dick * 0.2, (0.86, 0.82))
        self.reihe(M @ Vector((-l * 0.28, breit * 0.3, dick * 0.62)), M @ Vector((l * 0.16, breit * 0.3, dick * 0.62)), 4, M.to_3x3().col[2], 0.14)
        self.reihe(M @ Vector((-l * 0.28, -breit * 0.3, dick * 0.62)), M @ Vector((l * 0.16, -breit * 0.3, dick * 0.62)), 4, M.to_3x3().col[2], 0.14)
        for v in (-1, 1):
            self.kasten(M @ hin(-l * 0.06, v * breit * 0.5, 0), (l * 0.4, 0.16, dick * 0.4), 'schwarz')
        self.rohr([M @ Vector((-l * 0.40, 0, -dick * 0.80)), M @ Vector((l * 0.10, 0, -dick * 0.84))], dick * 0.20, 'graphit', 10)
        self.rohr([M @ Vector((l * 0.08, 0, -dick * 0.84)), M @ Vector((l * 0.42, 0, -dick * 0.50))], dick * 0.11, 'stahl', 8)
        self.rohr([M @ Vector(p) for p in ((-l * 0.5, breit * 0.45, dick * 0.5), (-l * 0.2, breit * 0.58, dick * 0.62), (l * 0.2, breit * 0.55, dick * 0.55), (l * 0.5, breit * 0.45, dick * 0.45))], 0.2, 'gummi', 6, 4)

    def gelenk(self, p, r, b, quer=(0, 1, 0)):
        """Drehgelenk: Trommel mit Deckeln und Schraubenkranz auf beiden Seiten."""
        M = auf(p, quer)
        self.dreh(M, [(0, -b), (r * 0.7, -b), (r * 0.78, -b * 0.86), (r, -b * 0.8), (r, -b * 0.3), (r * 0.86, -b * 0.24), (r * 0.86, b * 0.24), (r, b * 0.3), (r, b * 0.8), (r * 0.78, b * 0.86), (r * 0.7, b), (0, b)], 'graphit', 24)
        for v in (-1, 1):
            for i in range(8):
                self.bolzen(auf(p, Vector(quer) * v) @ hin(dreh=i * 45) @ hin(r * 0.88, 0, b * 0.8), 0.14)
        if r < 2.4:
            return
        for v in (-1, 1):                                      # grosse Gelenke: Kuehlrippen aussen herum, Deckel mit Speichen, Schmiernippel
            W = auf(p, Vector(quer) * v)
            for i in range(16):
                self.kasten(W @ hin(dreh=i * 22.5) @ hin(r * 1.0, 0, b * 0.55), (r * 0.10, r * 0.16, b * 0.42), 'stahl', 0.06)
            self.dreh(W, [(r * 0.62, b), (r * 0.62, b + r * 0.07), (r * 0.52, b + r * 0.10), (r * 0.46, b + r * 0.02), (r * 0.24, b + r * 0.02), (r * 0.22, b + r * 0.14), (0, b + r * 0.14)], 'weiss', 26)
            for i in range(6):
                self.kasten(W @ hin(dreh=i * 60) @ hin(r * 0.35, 0, b + r * 0.05), (r * 0.24, r * 0.08, r * 0.08), 'graphit', 0.05)
                self.bolzen(W @ hin(dreh=i * 60 + 30) @ hin(r * 0.57, 0, b + r * 0.08), r * 0.045)
            self.dreh(W @ hin(r * 0.35, 0, b + r * 0.02, dreh=30), [(0.22, 0), (0.22, 0.3), (0.12, 0.4), (0.12, 0.6), (0, 0.6)], 'kupfer', 8)

    def feder(self, a, b, r=1.1, art='kupfer', windungen=6):
        """Federbein mit Schraubenfeder."""
        a, b = Vector(a), Vector(b)
        M = auf(a, b - a, (1, 0, 0))
        l = (b - a).length
        self.rohr([a, a.lerp(b, 0.55)], r * 0.55, 'graphit', 9)
        self.rohr([a.lerp(b, 0.5), b], r * 0.34, 'stahl', 8)
        self.rohr([M @ Vector((r * math.cos(w), r * math.sin(w), l * (0.12 + 0.76 * i / (windungen * 10)))) for i in range(windungen * 10 + 1) for w in (math.tau * i / 10,)], r * 0.17, art, 5)
        for p in (a, b):
            self.dreh(auf(p, b - a), [(r * 1.15, -0.2), (r * 1.15, 0.2), (0, 0.2)], 'graphit', 12)

    def tuer(self, M, b, h, art='weiss', glas=True):
        """Panzertuer: Spalt, Scharniere, Griff, Fenster mit verschraubtem Rahmen. y zeigt nach oben, z nach aussen."""
        self.panzerplatte(M, [(-b / 2, -h / 2), (b / 2, -h / 2), (b / 2, h * 0.28), (b * 0.36, h / 2), (-b / 2, h / 2)], 0.6, art, 0)
        for y in (-h * 0.30, h * 0.18):
            self.scharnier(M @ hin(-b / 2 - 0.1, y, 0.5, dreh=90), 1.9)
        if glas:
            self.panzerplatte(M @ hin(0.1, h * 0.20, 0.6), [(-b * 0.32, -h * 0.17), (b * 0.32, -h * 0.17), (b * 0.32, h * 0.08), (b * 0.24, h * 0.18), (-b * 0.32, h * 0.18)], 0.35, 'graphit', 1.7, r=0.13)
            self.kasten(M @ hin(0.0, h * 0.20, 1.0), (b * 0.46, h * 0.22, 0.12), 'glas', 0.05)
        self.griff(M @ hin(b * 0.28, -h * 0.10, 0.6), 2.0, 0.6)
        self.kasten(M @ hin(0, -h * 0.32, 0.65), (b * 0.7, h * 0.16, 0.3), art, 0.1)

    def triebrad(self, x, y, z, r, b, v, zaehne=13, art='graphit'):
        M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(-90 * v), 4, 'X')
        for s in (-1, 1):
            m = s * b * 0.36
            self.dreh(M, [(r * 0.55, m - 0.4), (r * 0.90, m - 0.4), (r * 0.90, m + 0.4), (r * 0.55, m + 0.4)], art, 26, False)
            for i in range(zaehne):
                self.kasten(M @ hin(dreh=i * 360 / zaehne) @ hin(r * 0.95, 0, m) @ Matrix.Rotation(math.radians(90), 4, 'Y'), (0.72, r * 0.24, r * 0.26), art, 0.0, (1.0, 0.45))
        a = b * 0.47
        self.dreh(M, [(r * 0.62, -a), (r * 0.62, a * 0.5), (r * 0.56, a), (r * 0.44, a), (r * 0.40, a * 0.72), (r * 0.26, a * 0.72), (r * 0.24, a + 0.5), (r * 0.16, a + 0.7), (0, a + 0.7)], 'hell', 26)
        for i in range(12):
            self.bolzen(M @ hin(dreh=i * 30) @ hin(r * 0.50, 0, a), 0.17)

    def schwinge(self, x, y, z, ziel, v):
        """Tragarm von der Wanne zum Laufrad."""
        a, b = Vector((x, y, z)), Vector(ziel)
        self.rohr([a, b], 0.85, 'graphit', 8)
        self.dreh(auf(a, (0, v, 0)), [(1.35, -0.6), (1.35, 0.5), (1.1, 0.8), (0, 0.8)], 'graphit', 14)

    # ---- Ablegen ----------------------------------------------------------------------------------------------------
    def fertig(self):
        """Alles in die Szene; jede Farbe ein Netz."""
        for art, bm in self.netze.items():
            if bm.faces:
                if self.wo:
                    bm.transform(self.wo)
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
                k.teil(bm, art, schicht='team' if art == 'team' else self.schicht, knochen=self.knochen)
        self.netze = {}
