"""Sturmschwinge von Genesis: Flugsaurier mit Bombengestell unter dem Bauch.

  blender -b --factory-startup -P flugsaurier.py -- <Ordner> [bild.png] [groesse] [proben]     JGNFLU und Bewegungen _H _L _A _B, _T stuerzt, _K schlaegt auf
Fliegt immer. Die Flughaut haengt je Ecke an einem Fluegelknochen. Abwurf MUZZLE01, MUZZLE02.
"""
import math
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import bmesh  # noqa: E402
import bestie as b  # noqa: E402
from bestie import Vector, dreh, kurve  # noqa: E402

MASS = 1.35
RUMPF = [((-7.2, 0, 2.4), .20, .20), ((-5.2, 0, 2.6), .75, .75), ((-2.8, 0, 2.9), 1.25, 1.35), ((0, 0, 3.1), 1.65, 1.80), ((2.4, 0, 3.4), 1.45, 1.60), ((4.2, 0, 4.0), .95, 1.05), ((6.2, 0, 4.9), .78, .85), ((7.8, 0, 5.4), .80, .85)]
SCHAEDEL = [((8.2, 0, 5.6), .92, .95), ((9.8, 0, 5.5), .82, .80), ((12.2, 0, 5.0), .46, .52), ((15.4, 0, 4.5), .16, .22)]
KIEFER = [((9.0, 0, 4.75), .60, .32), ((11.8, 0, 4.4), .38, .24), ((14.8, 0, 4.1), .13, .12)]
KAMM = [((8.6, 0, 6.2), .30, .55), ((6.4, 0, 7.5), .20, .48), ((3.8, 0, 8.7), .10, .20)]
GELENK = {'ARM': (1.8, 1.3, 4.0), 'UNTERARM': (.2, 5.6, 4.4), 'FINGER': (2.8, 10.4, 4.4), 'FINGER2': (.2, 16.4, 4.2)}
SPITZE = (-5.8, 23.5, 3.9)
BEIN = ((-4.2, .9, 2.5), (-7.4, 1.7, 1.7), (-10.2, 2.0, 1.9))
SCHLAG = 22
WEG = 40.0


def baue():
    np = b.np
    t = b.Bestie('JGNFLU')
    q, c = t.knochen, t.kette
    q('BECKEN', None, (0, 0, 3.1)), q('SCHWANZ1', 'BECKEN', (-5.0, 0, 2.6)), q('HALS', 'BECKEN', (3.6, 0, 3.8)), q('HALS2', 'HALS', (5.8, 0, 4.7)), q('KOPF', 'HALS2', (8.0, 0, 5.5)), q('KIEFER', 'KOPF', (8.9, 0, 5.0))
    c(RUMPF, ['SCHWANZ1', 'BECKEN', 'BECKEN', 'BECKEN', 'HALS', 'HALS', 'HALS2'], .5)
    c(SCHAEDEL, 'KOPF', .3), c(KIEFER, 'KIEFER', .04), c(KAMM, 'KOPF', .3)
    dicke = {'ARM': (.72, .50), 'UNTERARM': (.52, .38), 'FINGER': (.40, .28), 'FINGER2': (.27, .10)}
    for S, v in (('L', 1), ('R', -1)):
        m = lambda p: (p[0], v * p[1], p[2])
        e, P = 'BECKEN', [*GELENK.values(), SPITZE]
        for i, n in enumerate(GELENK):
            q(f'{n}_{S}', e, m(P[i]))
            e = f'{n}_{S}'
            c([(m(P[i]), *[dicke[n][0]] * 2), (m(P[i + 1]), *[dicke[n][1]] * 2)], e, .35, quer=(0, 0, 1))
        c([(m((1.2, .8, 3.7)), .9, 1.0), (m((1.0, 3.2, 4.2)), .62, .62)], f'ARM_{S}', .6, quer=(0, 0, 1))
        q('BEIN_' + S, 'BECKEN', m(BEIN[0])), q('FUSS_' + S, 'BEIN_' + S, m(BEIN[1]))
        c([(m(BEIN[0]), .55, .60), (m(BEIN[1]), .30, .32)], 'BEIN_' + S, .4), c([(m(BEIN[1]), .30, .30), (m(BEIN[2]), .20, .22)], 'FUSS_' + S, .2)
        c([(m((9.55, .80, 5.75)), .20, .19), (m((9.7, .80, 5.74)), .20, .19)], 'KOPF', .1, ab=True)
    q('MUZZLE01', 'BECKEN', (.5, .8, .6)), q('MUZZLE02', 'BECKEN', (.5, -.8, .6))
    t.forme(.11, 4200)
    for S, v in (('L', 1), ('R', -1)):
        for n, r_ in (('ARM', .9), ('UNTERARM', .7), ('FINGER', .6), ('FINGER2', .5)):
            t.gelenk(f'{n}_{S}', r_, 1, (0, v, 0))
        t.gelenk('BEIN_' + S, .7, 1, (-1, 0, 0)), t.gelenk('FUSS_' + S, .4, 1, (-1, 0, 0))
    for n, r_ in (('HALS', .9), ('HALS2', .8), ('KOPF', .7)):
        t.gelenk(n, r_, 2, (1, 0, .4))
    t.gelenk('SCHWANZ1', .8, 1, (-1, 0, 0))
    t.farbe('bauch', lambda V, N: np.clip((-N[:, 2] + .1) * 1.3, 0, 1) * (abs(V[:, 1]) < 3))
    t.farbe('flanke', lambda V, N: np.clip((3.6 - V[:, 2]) / 1.8, 0, 1))
    t.farbe('streifen', lambda V, N: np.clip((N[:, 2] + .5) * 1.2, 0, 1))
    t.farbe('dunkel', lambda V, N: np.maximum(np.clip((V[:, 0] - 11) / 3, 0, 1), np.clip((V[:, 2] - 6.8) / 1.5, 0, 1)))
    t.haut.data.materials.append(b.haut((0.105, 0.060, 0.045), (0.240, 0.140, 0.085), (0.028, 0.016, 0.014), (0.52, 0.42, 0.30), streifen=.40, schuppe=5.0))
    H, Z = b.horn(), b.zahn()
    metall, blech = b.metall(), b.metall('team', (0.60, 0.60, 0.60), (0.30, 0.30, 0.30), (0.30, 0.28, 0.26))
    flug = b.haut((0.150, 0.075, 0.050), (0.150, 0.075, 0.050), (0.055, 0.026, 0.020), (0.2, 0.1, 0.08), streifen=.6, schuppe=9.0)
    auge, licht, schwarz = b.einfach('auge', (0.95, 0.42, 0.03), schatten=0.1, oben=(0.9, 1.1)), b.einfach('licht', (1, 1, 1)), b.einfach('schwarz', (0.012, 0.011, 0.010), schatten=0.2)
    n, k = (lambda o, st, kn='BECKEN', g='haut': t.nimm(o, st, kn, g)), b.k
    # Flughaut: Gitter zwischen Vorderkante (Knochen) und geschwungener Hinterkante, oben und unten
    vorn = [Vector((1.6, .9, 3.7)), *(Vector(p) for p in GELENK.values()), Vector(SPITZE)]
    hint = [Vector((-6.0, .9, 2.4)), Vector((-7.6, 1.7, 1.9)), Vector((-7.2, 5.4, 3.0)), Vector((-7.0, 10.2, 3.5)), Vector((-7.6, 16.4, 3.7)), Vector((-6.1, 23.4, 3.9))]
    def grenze(bone):
        return GELENK[bone][1]
    def wer(y, S):
        kn = 'BECKEN'
        for g in GELENK:
            if y > grenze(g) + .45:
                kn = f'{g}_{S}'
            elif y > grenze(g) - .45:
                return f'{g}_{S}_1'
        return kn
    for S, v in (('L', 1), ('R', -1)):
        bm, namen, seiten = bmesh.new(), [], []
        for d in (.05, -.05):
            G_ = []
            for a in range(len(vorn) - 1):
                for j in range(5 + (a == len(vorn) - 2)):
                    u = j / 5
                    V0, H0 = vorn[a].lerp(vorn[a + 1], u), hint[a].lerp(hint[a + 1], u)
                    if a:
                        H0 += Vector((1.5 * math.sin(math.pi * u), 0, .15 * math.sin(math.pi * u)))                 # Boegen an der Hinterkante
                    z = []
                    for i in range(6):
                        w = i / 5
                        p = V0.lerp(H0, w) + Vector((0, 0, .45 * math.sin(math.pi * w) + d))
                        z.append(bm.verts.new((p.x, v * p.y, p.z)))
                        namen.append(wer(p.y, S))
                    G_.append(z)
            seiten.append(G_)
        O, U = seiten
        for i in range(len(O) - 1):
            for j in range(5):
                bm.faces.new((O[i][j], O[i][j + 1], O[i + 1][j + 1], O[i + 1][j])), bm.faces.new((U[i][j], U[i + 1][j], U[i + 1][j + 1], U[i][j + 1]))
            bm.faces.new((O[i][5], U[i][5], U[i + 1][5], O[i + 1][5]))
        bm.verts.index_update()
        t.dazu(bm, flug, namen)
        m = lambda *p: (p[0], v * p[1], p[2])
        for x, y in ((3.4, 10.6), (3.7, 10.1), (3.4, 9.6)):                                             # Krallen am Fluegelbug
            t.horn([m(2.8, y, 4.3), m(x + .2, y, 4.2), m(x + .5, y, 3.6)], .16, H, 'UNTERARM_' + S, seiten=5)
        for d in (-.28, 0, .28):
            t.horn([m(-10.0, 2.0 + d, 1.9), m(-10.8, 2.0 + d * 1.6, 1.8), m(-11.4, 2.0 + d * 2, 1.3)], .15, H, 'FUSS_' + S, seiten=5)
        t.kugel(m(9.65, .64, 5.75), .19, auge, 'KOPF'), t.kugel(m(9.70, .805, 5.75), (.05, .03, .12), schwarz, 'KOPF', u=6, v=5)
        arm = [Vector(GELENK['ARM']), Vector(GELENK['UNTERARM'])]
        n(k.walze(m(*arm[0].lerp(arm[1], .30)), m(*arm[0].lerp(arm[1], .78)), .80, 'graphit', seiten=10), metall, 'ARM_' + S)
        n(k.walze(m(*arm[0].lerp(arm[1], .38)), m(*arm[0].lerp(arm[1], .70)), .88, 'graphit', seiten=10), blech, 'ARM_' + S, 'team')
        ua = [arm[1], Vector(GELENK['FINGER'])]
        n(k.walze(m(*ua[0].lerp(ua[1], .30)), m(*ua[0].lerp(ua[1], .75)), .60, 'graphit', seiten=10), blech, 'UNTERARM_' + S, 'team')
        t.kugel(m(*(ua[0].lerp(ua[1], .52) + Vector((.1, 0, .58)))), (.30, .30, .10), licht, 'UNTERARM_' + S, 'licht', u=8, v=4)
        fi = [Vector(GELENK['FINGER']), Vector(GELENK['FINGER2'])]
        n(k.walze(m(*fi[0].lerp(fi[1], .25)), m(*fi[0].lerp(fi[1], .6)), .44, 'graphit', seiten=8), metall, 'FINGER_' + S)
        # Bomben im Gestell
        n(k.quader(m(.2, .8, 1.35), (2.6, .28, .5), 'graphit', .05), metall)
        n(k.walze(m(-1.0, .8, .75), m(1.2, .8, .75), .44, 'graphit', seiten=10), blech, g='team')
        t.kugel(m(1.2, .8, .75), (.62, .43, .43), metall, 'BECKEN'), t.kugel(m(-1.0, .8, .75), (.5, .40, .40), metall, 'BECKEN')
    for x0, x1 in ((-3.8, -1.8), (-2.0, .4), (.2, 2.6)):
        t.platte(RUMPF, x0, x1, 46, metall, 'BECKEN', dick=.10, ab=.10 + .08 * (x0 == -2.0), gruppe='haut', laengs=3, quer=8)
        t.platte(RUMPF, x0 + .35, x1 - .35, 28, blech, 'BECKEN', dick=.08, ab=.28, laengs=3, quer=6)
    for x in (-1.0, 1.4):
        t.platte(RUMPF, x - .2, x + .2, 180, metall, 'BECKEN', dick=.10, ab=.04, laengs=1, quer=22, gruppe='haut')
    t.platte(SCHAEDEL, 8.5, 11.6, 44, blech, 'KOPF', dick=.08, ab=.08, laengs=4, quer=6)
    return t


def stellung(nick=0, roll=0, weg=(0, 0, 0), arm=(0, 0, 0, 0), pfeil=(0, 0, 0, 0), hals=0, kopf=(0, 0), maul=0, bein=(0, 0), schwanz=0):
    """arm: Heben je Fluegelglied in Grad, pfeil: nach hinten legen je Glied"""
    Q = lambda n, g=0, r=0: dreh('z', g) @ dreh('y', n) @ dreh('x', r)
    R = {'BECKEN': Q(nick, 0, roll)}
    B = R['BECKEN']
    R['SCHWANZ1'] = B @ Q(schwanz)
    R['HALS'] = B @ Q(hals)
    R['HALS2'] = R['HALS'] @ Q(hals)
    R['KOPF'] = R['HALS2'] @ Q(*kopf)
    R['KIEFER'] = R['KOPF'] @ Q(maul)
    for S, v in (('L', 1), ('R', -1)):
        vor = B
        for n, a, p in zip(GELENK, arm, pfeil):
            vor = R[f'{n}_{S}'] = vor @ dreh('z', v * p) @ dreh('x', v * a)
        R['BEIN_' + S] = B @ Q(bein[0])
        R['FUSS_' + S] = R['BEIN_' + S] @ Q(bein[1])
    return R, tuple(weg)


def fluegel(i, n=SCHLAG, kraft=1.0, nick=0, **m):
    w = math.tau * i / n
    s = math.sin
    a = (5 + 30 * kraft * s(w), -4 + 17 * kraft * s(w - .9), -3 + 15 * kraft * s(w - 1.6), -3 + 13 * kraft * s(w - 2.2))
    zieh = max(0, s(w + 1.2)) * 14 * kraft                                             # beim Heben etwas anziehen
    return stellung(**{**dict(nick=nick - 2 * s(w) * kraft, weg=(0, 0, -.9 * kraft * s(w - .25)), arm=a, pfeil=(zieh * .4, -zieh * .5, zieh * .7, zieh * .5), hals=2 + 3 * s(w - .5) * kraft, kopf=(-3 - 3 * s(w - .5) * kraft, 0), maul=3, bein=(4 * s(w - 1), 5 * s(w - 1.6)), schwanz=3 * s(w - 1)), **m})


def angriff(i, n=SCHLAG * 2):
    t = i / (n - 1)
    f = kurve(t, (0, 0), (.3, 1), (.7, 1), (1, 0))
    return fluegel(i, kraft=1.0 + .15 * f, nick=9 * f, maul=3 + 6 * f, bein=(28 * f, 14 * f))


def sterben(i, n=30):
    """Stuerzt: Schleife mit flatternden, hochgerissenen Fluegeln"""
    w = math.tau * i / n
    z, q = 9 * math.sin(w * 3), 6 * math.sin(w * 2 + 1)
    return stellung(nick=24 + q, roll=14 * math.sin(w), arm=(46 + z, -26 + z, 30 - z, 22 + q), pfeil=(20, -14 + q, 38, 26), hals=-10 + q, kopf=(16 - q, 10 * math.sin(w)), maul=10, bein=(26 + z, 24 - z), schwanz=12 + q)


def aufschlag(i, n=22):
    """Prallt auf und bleibt mit ausgebreiteten Fluegeln liegen"""
    t = i / (n - 1)
    f = kurve(t, (0, 0), (.35, 1), (1, 1))
    h = kurve(t, (0, 0), (.35, 0), (.55, 1), (.8, 0), (1, 0))
    m = lambda a, b: a + (b - a) * f
    return stellung(nick=m(24, 2), roll=m(0, 5), weg=(0, 0, m(1.5, -1.6) + .8 * h), arm=(m(46, -17), m(-26, 5 + 6 * h), m(30, 6 + 6 * h), m(22, 4)), pfeil=(m(20, 14), m(-14, -20), m(38, 34), m(26, 22)), hals=m(-10, 9), kopf=(m(16, -12), 14 * f), maul=9, bein=(m(26, -4), m(24, 6)), schwanz=m(12, 4))


if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:]
    t = baue()
    F = [fluegel(i) for i in range(SCHLAG + 1)]
    L = [fluegel(i, kraft=.8, nick=6) for i in range(SCHLAG + 1)]
    A, T = [angriff(i) for i in range(SCHLAG * 2)], [sterben(i) for i in range(31)]
    K = [aufschlag(i) for i in range(22)]
    t.schreibe(arg[0], [('_H', F, 30), ('_L', L, 30), ('_A', A, 30), ('_B', A, 30), ('_T', T, 30), ('_K', K, 30)], int(arg[2]) if len(arg) > 2 else 2048, 1024, int(arg[3]) if len(arg) > 3 else 24, MASS, kasten=(16, 26, 12))
    if len(arg) > 1 and arg[1]:
        t.bilder(arg[0], arg[1], [(F[3], 40, 30), (F[3], 90, 6), (F[3], 150, 45), (F[0], 0, 10), (F[5], 0, 10), (F[11], 0, 10), (F[16], 0, 10), (A[20], 50, 15), (K[21], 50, 25)], breite=640, hoehe=420, spalten=3, blick=(-1, 0, 3.5), abstand=66)
