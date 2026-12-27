"""Knopfbilder der neuen Stellungen, der Fabrik und des Dozers: Gefechtsszenen auf der Buehne von ../mercer/knopfbilder.py.

  blender -b --factory-startup -P knopf.py -- <atlas|tomahawk|longrange|bunker|fabrik|dozer> <ausgabe.png> [breite] [proben]
Danach: py ../mercer/knopf_fertig.py <ausgabe.png> <gross.png> ../../../GameData/Judgement/Bilder/JGX....png
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mercer'))
import knopfbilder as b  # noqa: E402
import stellungen as s  # noqa: E402
from knopfbilder import Matrix, R, Vector, dreh, drehteil, funken, k, kugel, lage, lampe, pose, schein  # noqa: E402

SAND = dict(weiss=(0.43, 0.355, 0.235), hell=(0.27, 0.235, 0.17), graphit=(0.060, 0.060, 0.060), beton=(0.34, 0.31, 0.26))
FEUER, GLUT = (1.0, 0.46, 0.13), (1.0, 0.80, 0.50)


def bau(kamera, ziel, brennweite, baue, drehungen, groesse, wendung=0.0, dazu=None, **mehr):
    b.buehne(kamera, ziel, brennweite, **mehr)
    for art, farbe in SAND.items():
        b.feld.LACKE[art] = (farbe,) + b.feld.LACKE[art][1:]
    b.feld.LACKE['sack'] = ((0.36, 0.29, 0.18), (0.42, 0.35, 0.23), 0.95, 0.0, 0.8)
    neu, k.neu = k.neu, lambda *a, **q: None
    baue()
    k.neu = neu
    F = pose(drehungen)
    if dazu:
        dazu()
    W = b.aufstellen(groesse, wendung)
    return lambda n, p=None: W @ F[n] @ (k.KNOCHEN[n][1] if p is None else Vector(p))


def muendungsfeuer(a, n, g):
    """Stichflamme mit Funken und Rauchring."""
    schein(a + n * 0.9 * g, 2.0 * g, FEUER, 1.1)
    for i in range(7):
        t = i / 6
        schein(a + n * (0.15 + 1.7 * t) * g, (0.62 - 0.36 * t) * g, GLUT, 2.6 * (1 - 0.6 * t))
    for w in (1, -1):
        q = n.cross(Vector((0, 0, 1))).normalized() * w
        schein(a + (n * 0.1 + q * 0.6) * g, 0.7 * g, FEUER, 1.5)
    funken(tuple(a + n * 0.2 * g), tuple(n), 80, 2.2 * g, k.leuchtstoff('muendung', (1.0, 0.58, 0.20), 3.0), 0.014 * g)
    lampe(tuple(a + n * 0.7 * g), (1.0, 0.55, 0.22), 420 * g * g, 0.4 * g)


def rakete(p, n, lang, r, schweif):
    M = Matrix.Translation(p) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    drehteil([(0, -lang * 0.5), (r, -lang * 0.5), (r, lang * 0.28), (r * 0.7, lang * 0.42), (0, lang * 0.5)], 'weiss', wo=M, seiten=20)
    drehteil([(r * 1.03, lang * 0.10), (r * 1.03, lang * 0.18)], 'team', wo=M, seiten=20, zu=False)
    for w in range(4):
        k.quader((r * 1.9, 0, -lang * 0.38), (r * 2.0, r * 0.15, lang * 0.16), 'graphit', 0, wo=M @ Matrix.Rotation(w * 1.5708, 4, 'Z'))
    for i in range(18):
        t = i / 17
        schein(p - n * (lang * 0.5 + schweif * t), r * (3.4 + 3.0 * t), FEUER if t > 0.2 else GLUT, 6.0 * (1 - t) ** 1.6 + 0.05)
    lampe(tuple(p - n * lang * 0.8), (1.0, 0.55, 0.22), 260, 0.3)


def atlas():
    P = bau((11.4, -9.0, 1.9), (0.9, 0.0, 2.35), 46, s.atlas, dict(TURRET01=dreh('Z', -12), TURRETEL=dreh('Y', -24)), 0.098)
    for n in ('WEAPONA01', 'WEAPONA02'):
        a = P(n)
        r = (P(n, k.KNOCHEN[n][1] + Vector((100, 0, 0))) - a).normalized()
        if n == 'WEAPONA02':
            muendungsfeuer(a, r, 0.8)
        else:
            schein(a + r * 0.1, 0.5, FEUER, 1.4)


def tomahawk():
    P = bau((11.2, -9.4, 1.6), (0.7, 0.3, 2.9), 44, s.tomahawk, dict(TURRET01=dreh('Z', -10), TURRETEL=dreh('Y', -34)), 0.115)
    a = P('WEAPONA02')
    r = (P('WEAPONA02', k.KNOCHEN['WEAPONA02'][1] + Vector((100, 0, 0))) - a).normalized()
    rakete(a + r * 1.7, r, 3.0, 0.17, 2.6)
    schein(a, 1.5, FEUER, 2.0)
    funken(tuple(a), tuple(r), 60, 1.6, k.leuchtstoff('muendung', (1.0, 0.58, 0.20), 3.0), 0.014)


def longrange():
    P = bau((12.8, -11.0, 1.4), (0.7, 0.2, 3.5), 56, s.longrange, dict(TURRET01=dreh('Z', -16), TURRETEL=dreh('Y', -20)), 0.125)
    for n, w in (('WEAPONA05', 2.6), ('WEAPONA01', 1.1)):
        a = P(n)
        r = (P(n, k.KNOCHEN[n][1] + Vector((100, 0, 0))) - a).normalized()
        rakete(a + r * w, r, 1.1, 0.075, w * 0.8)
        schein(a, 0.8, FEUER, 2.2)


def bunker():
    P = bau((10.2, -8.6, 2.7), (0.3, 0.0, 1.0), 46, s.bunker, {}, 0.135)
    for n in ('FIREPOINT01', 'FIREPOINT08', 'FIREPOINT07'):
        for v in (-2.6, 2.6):
            i = int(n[-2:]) - 1
            M = lage(dreh=i * 45)
            a = P(n, M @ Vector((22.0, v, 8.5)))
            r = (P(n, M @ Vector((60, v, 9.0))) - a).normalized()
            schein(a + r * 0.12, 0.42, FEUER, 4.0)
            schein(a + r * 0.10, 0.20, GLUT, 9.0)
            for j in range(3):                                # Leuchtspur
                q = a + r * (0.9 + j * 1.5 + R.uniform(0, 0.6))
                k.walze(q, q + r * 0.55, 0.014, 'licht', seiten=6, schicht='licht').data.materials[0] = k.leuchtstoff('spur', (1.0, 0.55, 0.18), 5.0)
            lampe(tuple(a + r * 0.2), (1.0, 0.6, 0.25), 60, 0.1)


def fabrik():
    def panzer():
        b.waffenfabrik.arme()
        b.kettenpanzer(lage((34, s.YM, 0.4), 0) @ Matrix.Scale(1.7, 4), 'sand', 'blech', False, 6)
    bau((43, 15, 9.4), (0.4, -0.9, 4.2), 49, s.fabrik, {}, 0.25, 0, panzer, farben=(b.SPERREN_WEG, *b.WEITE_RUINEN), wrack='platz(82, -20)')
    lampe((-1.0, s.YM * 0.25, 4.6), (1.0, 0.80, 0.50), 700, 0.8)


def dozer():
    def dazu():
        stoff = b.kettenstoff()
        for o, _, schicht in k.TEILE:
            if schicht == 'kette':
                o.data.materials[0] = stoff
    bau((11.2, -8.8, 3.1), (0.1, 0.0, 1.95), 50, s.dozer, dict(ARM01=dreh('Y', 6), HAND01=dreh('Y', 8)), 0.075, 0, dazu)


if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:]
    b.ZIEL, b.BREITE, b.PROBEN = arg[1], int(arg[2]) if len(arg) > 2 else 1920, int(arg[3]) if len(arg) > 3 else 128
    globals()[arg[0]]()
    for o, _, schicht in k.TEILE:
        if schicht == 'licht':
            o.visible_shadow = False
    k._cycles(b.PROBEN)
    b.feld.spiele('Rendern')
