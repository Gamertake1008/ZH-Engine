"""Vierbeinige Bestien: gemeinsames Skelett und Bewegungslehre fuer rammhorn.py und bollwerk.py.

Skelett: BECKEN (Wurzel, Rumpfmitte), BRUST, HALS, KOPF, KIEFER, SCHWANZ1..4, je Bein OBEIN/UBEIN/FUSS_HL ... _VR (hinten/vorn, links/rechts).
"""
import math
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import bestie as b  # noqa: E402
from bestie import Vector, dreh, kurve, weich, zwei_glieder  # noqa: E402

BEINE = (('HL', 1), ('HR', -1), ('VL', 1), ('VR', -1))
SCHWANZ = [f'SCHWANZ{i}' for i in range(1, 5)]


class Vierbeiner:
    """hinten/vorn: Huefte, Knie, Knoechel, Sohle der linken Seite; hals, kopf, kiefer, schwanz: Gelenke"""

    def __init__(self, name, mitte, hinten, vorn, brust, hals, kopf, kiefer, schwanz):
        self.t = b.Bestie(name)
        self.mitte = Vector(mitte)
        self.J = {'H': hinten, 'V': vorn}
        q = self.t.knochen
        q('BECKEN', None, mitte)
        for i, o in enumerate(schwanz):
            q(SCHWANZ[i], SCHWANZ[i - 1] if i else 'BECKEN', o)
        q('BRUST', 'BECKEN', brust)
        self.hals = []                                              # ein Gelenk oder mehrere (langer Hals)
        for i, o in enumerate(hals if hasattr(hals[0], '__len__') else [hals]):
            q('HALS' + (str(i + 1) if i else ''), self.hals[-1] if i else 'BRUST', o)
            self.hals.append('HALS' + (str(i + 1) if i else ''))
        q('KOPF', self.hals[-1], kopf), q('KIEFER', 'KOPF', kiefer)
        for S, v in BEINE:
            e = 'BECKEN' if S[0] == 'H' else 'BRUST'
            for n, o in zip(('OBEIN_', 'UBEIN_', 'FUSS_'), self.J[S[0]]):
                q(n + S, e, (o[0], v * o[1], o[2]))
                e = n + S
        self.L, self.ruhe = {}, {}
        self.maul = .38                                              # Kiefer haengt an der Haut: weiter auf zieht sie lang
        for k, J in self.J.items():
            self.L[k] = [math.hypot(c[0] - a[0], c[2] - a[2]) for a, c in zip(J, J[1:])]
            self.ruhe[k] = [math.degrees(math.atan2(c[0] - a[0], a[2] - c[2])) for a, c in zip(J, J[1:])]

    def bein(self, k, dicken, zehen=3, breit=1.0, weich_=1.0):
        """dicken: Halbachsen (quer, laengs) an Huefte, Mitte Oberschenkel, Knie, Wade, Knoechel, Sohle"""
        c, J = self.t.kette, [Vector(p) for p in self.J[k]]
        for S, v in BEINE:
            if S[0] != k:
                continue
            m = lambda p: (p[0], v * p[1], p[2])
            d = dicken
            c([(m(J[0]), *d[0]), (m(J[0].lerp(J[1], .55) + Vector((0, .1, 0))), *d[1]), (m(J[1]), *d[2])], 'OBEIN_' + S, 1.3 * weich_)
            c([(m(J[1]), *d[2]), (m(J[1].lerp(J[2], .45)), *d[3]), (m(J[2]), *d[4])], 'UBEIN_' + S, .5 * weich_)
            c([(m(J[2]), *d[4]), (m(J[3] + Vector((0, 0, .35))), *d[5]), (m(J[3]), d[5][0], d[5][1])], 'FUSS_' + S, .4 * weich_)
            for i in range(zehen):
                a = (i / (zehen - 1) * 2 - 1) * 42 if zehen > 1 else 0
                r = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)) * breit, 0))
                p = J[3] + r * d[5][1] * .75
                c([(m((p.x, p.y, .62)), .50, .50), (m((p.x + r.x * .55, p.y + r.y * .55, .45)), .42, .40)], 'FUSS_' + S, .28)

    def krallen(self, k, stoff, r, l, zehen=3, breit=1.0, gross=.36):
        J = Vector(self.J[k][3])
        for S, v in BEINE:
            if S[0] == k:
                for i in range(zehen):
                    a = math.radians((i / (zehen - 1) * 2 - 1) * 42)
                    d = Vector((math.cos(a), math.sin(a) * breit, 0))
                    p = J + d * r
                    m = lambda q, z: (q.x, v * q.y, z)
                    self.t.horn([m(p, .62), m(p + d * l * .6, .52), m(p + d * l, .08)], gross, stoff, 'FUSS_' + S, seiten=6)

    def gelenke(self, r=(1.4, 1.0), hals=2.0, schwanz=1.6):
        np, t = b.np, self.t
        for S, v in BEINE:
            h, k, a, s = self.J[S[0]]
            t.gelenk('OBEIN_' + S, 1, 4, (0, 0, -1), lambda V, _, h=h, k=k, v=v: (V[:, 1] * v > 0) * np.clip((h[2] + 1.0 - V[:, 2]) / 3.4, 0, 1) * np.clip((V[:, 1] * v - h[1] * .35) / 1.5, 0, 1)
                     * np.clip(1.5 - abs(V[:, 0] - (h[0] + k[0]) / 2) / 2.6 + np.clip((k[2] + 1.2 - V[:, 2]) / 1.2, 0, 2), 0, 1))
            t.gelenk('UBEIN_' + S, r[0], 3, (a[0] - k[0] + (k[0] - h[0]), 0, a[2] - h[2]))
            t.gelenk('FUSS_' + S, r[1], 2, (s[0] - k[0], 0, s[2] - k[2]))
        t.gelenk('BRUST', 2.6, 3, (1, 0, 0)), t.gelenk('KOPF', hals * .7, 2, (1, 0, 0))
        for i, h in enumerate(self.hals):
            t.gelenk(h, hals, 3 if i == 0 else 2, (1, 0, 0) if len(self.hals) == 1 else (1, 0, 1.2))
        for n in SCHWANZ:
            t.gelenk(n, schwanz, 2, (-1, 0, 0))

    # ---- Haltung ----
    def stellung(self, weg=(0, 0, 0), nick=0, roll=0, gier=0, brust=(0, 0), hals=(0, 0), kopf=(0, 0, 0), maul=0, schwanz=(0, 0), welle=0, fuss=None, stand=True):
        """Winkel in Grad, nick > 0 = nach unten; fuss: je Bein (HL HR VL VR) Versatz (x, y, z, Neigung) der Sohle in der Welt; stand: Beine stehen von selbst leicht versetzt"""
        Q = lambda n, g, r=0: dreh('z', g) @ dreh('y', n) @ dreh('x', r)
        R = {'BECKEN': Q(nick, gier, roll)}
        R['BRUST'] = R['BECKEN'] @ Q(*brust)
        vor = R['BRUST']
        for h in self.hals:
            vor = R[h] = vor @ Q(hals[0] / len(self.hals) ** .5, hals[1] / len(self.hals) ** .5)
        R['KOPF'] = vor @ Q(*kopf)
        R['KIEFER'] = R['KOPF'] @ dreh('y', maul * self.maul)
        vor = R['BECKEN']
        for i, n in enumerate(SCHWANZ):
            vor = R[n] = vor @ Q(schwanz[0], schwanz[1] + welle * math.sin(i * .9))
        X = self.mitte + Vector(weg)
        XB = X + R['BECKEN'] @ (self.t.K['BRUST'][1] - self.mitte)
        for j, (S, v) in enumerate(BEINE):
            k = S[0]
            h, _, _, s = self.J[k]
            l, w = self.L[k], self.ruhe[k]
            e, X0, J0 = ('BECKEN', X, self.mitte) if k == 'H' else ('BRUST', XB, self.t.K['BRUST'][1])
            H = X0 + R[e] @ (Vector((h[0], v * h[1], h[2])) - J0)
            dx, dy, dz, neig = fuss[j] if fuss else (0, 0, 0, 0)
            dx += (.06 if S in ('HL', 'VR') else -.06) * sum(l) * stand
            Z = Vector((s[0] + dx, v * s[1] + dy, s[2] + dz))
            a3 = math.radians(w[2] + neig)
            o, u = zwei_glieder(H, (Z.x - l[2] * math.sin(a3), 0, Z.z + l[2] * math.cos(a3)), l[0], l[1], 1 if k == 'H' else -1)
            R['OBEIN_' + S], R['UBEIN_' + S], R['FUSS_' + S] = dreh('y', w[0] - o), dreh('y', w[1] - u), dreh('y', -neig)
        return R, tuple(weg)

    def stehen(self, i, n=120, tief=0.0):
        w = math.tau * i / n
        s = 12 * (weich((math.sin(w) + .2) * 1.6) - weich((-math.sin(w) + .2) * 1.6))
        a = math.sin(3 * w)
        return self.stellung((0, 0, -tief + .10 * a), .4 * a, .5 * math.sin(w), 0, (0, 0), (2 + 1.2 * a, s * .5), (-1 + 4 * math.sin(2 * w), s * .8, 5 * math.sin(2 * w + .5)), 3 + 3 * math.sin(4 * w), (.6 * a, 5 * math.sin(2 * w)), 4 * math.cos(2 * w))

    def gang(self, i, runde, schritt, stand, phasen, hub=1.2, auf=.25, tief=.3, kopf=3.0):
        t = i / runde
        w = math.tau * t
        F = []
        for p in phasen:
            q = (t + p) % 1
            if q < stand:
                u = q / stand
                F.append((schritt * (.5 - u), 0, .25 * weich((u - .82) / .18), -14 * weich((u - .75) / .25)))
            else:
                u = (q - stand) / (1 - stand)
                m = math.sin(math.pi * u)
                F.append((schritt * (weich(u) - .5), 0, hub * m + .25 * (1 - u), kurve(u, (0, -14), (.4, -34), (.85, 6), (1, 0))))
        z = math.sin(2 * w + .6)
        return self.stellung((0, .16 * math.sin(w), -tief + auf * z), .9 * math.sin(2 * w), 1.6 * math.sin(w), 0, (0, 1.5 * math.cos(w)), (3 + kopf * math.sin(2 * w + 1), -1.5 * math.cos(w)), (-1 - kopf * .6 * math.sin(2 * w + 1.4), 0, -1.5 * math.sin(w)), 3, (1.5 * z, 4 * math.sin(w + .6)), 3, F, False)

    def sterben(self, i, n=60, liegt=4.6):
        """Vorderbeine knicken ein, dann kippt sie auf die linke Seite"""
        t = i / (n - 1)
        f = kurve(t, (0, 0), (.28, .06), (.62, 1), (1, 1))
        h = liegt - self.mitte.z
        z = kurve(t, (0, -.3), (.26, h * .55), (.60, h), (.68, h + .4), (.78, h), (1, h))
        R, weg = self.stellung((1.2 * f, -1.6 * f, z), kurve(t, (0, 0), (.24, 9), (.55, 2), (1, 0)), -86 * f, 5 * f, (0, 0), (kurve(t, (0, 2), (.25, -10), (.65, 8), (1, 4)), -6 * f), (kurve(t, (0, 0), (.25, 8), (.65, -8), (1, 2)), 0, 0), kurve(t, (0, 3), (.25, 22), (1, 13)),
                               (kurve(t, (0, 0), (.3, -4), (1, 0)), 3 * f))
        B, zuck = R['BECKEN'], 6 * math.sin(t * 38) * max(0, 1 - abs(t - .8) / .18)
        for S, v in BEINE:
            g = (14 if S[0] == 'V' else -10) + (6 if v < 0 else -4)
            for q, a in (('OBEIN_', g + zuck), ('UBEIN_', g * 1.6 + zuck), ('FUSS_', g + 14)):
                R[q + S] = R[q + S].slerp(B @ dreh('y', a), weich((t - .16) / .36))
        return R, weg


def fertig(v, bewegungen, haltungen, mass, blick, abstand, kasten=(20, 10, 16)):
    arg = sys.argv[sys.argv.index('--') + 1:]
    v.t.schreibe(arg[0], bewegungen, int(arg[2]) if len(arg) > 2 else 2048, 1024, int(arg[3]) if len(arg) > 3 else 24, mass, kasten=kasten)
    if len(arg) > 1 and arg[1]:
        v.t.bilder(arg[0], arg[1], haltungen, breite=640, hoehe=420, spalten=3, blick=blick, abstand=abstand)
