"""Knopfbilder der Forschungsfelder und neuen Faehigkeiten Mercers, auf derselben Buehne wie knopfbilder.py.

  blender -b --factory-startup -P forschungsbilder.py -- <Name> <ausgabe.png> [breite] [proben]
Danach knopf_fertig.py. Name = Bildname ohne JGMF (GameData/Judgement/mercer_forschung.py, ERSATZ).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import knopfbilder as q  # noqa: E402
from knopfbilder import (Matrix, R, SPERREN_WEG, Vector, WEITE_RUINEN, blitz, bmesh, bpy, buehne, dreh, drahtbild, einschlag, feld, fahrzeug, funken,  # noqa: E402
                         gang, k, kugel, kuppelzellen, lage, lampe, objekt, quader, reifen, schein, scheibe_stoff, soldat, soldaten, strahl, walze, waben, drehteil)
import cyborg, ghost, goliath, kapsel, laeufer, naniten, phantom, titan, tuerme, vanguard, zecke, bulldozer, nachschub, serverfarm, tempfile, fressdrohne, jets  # noqa: E402,E401

LILA, HELL, GLUT = (0.40, 0.14, 1.0), (0.85, 0.70, 1.0), (1.0, 0.58, 0.20)
FERTIG = []


# ---- Aufstellen ----------------------------------------------------------------------------------------------------
def weg():
    """Was bis hier gebaut ist, steht fest; das naechste Stueck wird fuer sich aufgestellt."""
    FERTIG.extend(k.TEILE)
    k.TEILE.clear()
    k.KNOCHEN.clear()
    q.LOSE.clear()


def setz(baue, ort=(0, 0, 0), wendung=0.0, g=0.080, haltung=None, dazu=None, zeichnen=True):
    """Stueck an seinen Platz (Meter). Rueckgabe: ort(Knochen, Abstand in Bauweite) -> Meter; .teile = seine Objekte."""
    weg()
    P = fahrzeug(baue, haltung or {}, g, wendung, dazu, zeichnen)
    ort, o0 = Vector(ort), {n: v[1].copy() for n, v in k.KNOCHEN.items()}
    teile = [t[0] for t in k.TEILE]
    for e in {o.parent for o in teile}:
        e.location += ort
    bpy.context.view_layer.update()
    aus = lambda n, d=(0, 0, 0): P(n, o0.get(n, Vector()) + Vector(d)) + ort                 # noqa: E731
    aus.teile = teile
    weg()
    return aus


def pl(rechts, tief, z=0.0, mitte=(0.8, 0.0)):
    """Platz im Bild: Meter nach rechts und in die Tiefe, von der Kamera aus."""
    b = Vector((feld.RAUM['BLICK'].x, feld.RAUM['BLICK'].y)).normalized()
    return (mitte[0] + b.x * tief + b.y * rechts, mitte[1] + b.y * tief - b.x * rechts, z)


def heben(m):
    def f(F):
        for n in F:
            F[n] = m @ F[n]
        for o, _, _ in k.TEILE:
            o.matrix_world = m @ o.matrix_world
    return f


def gegner(ort, wendung=0.0, turm=0.0, haupt='sand', neben='blech', doppel=False, g=0.40, neig=0.0):
    ab = len(k.TEILE)
    q.kettenpanzer(Matrix(), haupt, neben, doppel, turm)
    m = Matrix.Translation(ort) @ Matrix.Rotation(math.radians(wendung), 4, 'Z') @ Matrix.Rotation(math.radians(neig), 4, 'X') @ Matrix.Scale(g, 4)
    teile = [t[0] for t in k.TEILE[ab:]]
    for o in teile:
        o.matrix_world = m @ o.matrix_world
    weg()
    return teile


def haus(ort, wendung=0.0, g=0.42, art='rot', **w):
    q.halle(Matrix(), art=art, **w)
    teile = [t[0] for t in k.TEILE]
    m = Matrix.Translation(ort) @ Matrix.Rotation(math.radians(wendung), 4, 'Z') @ Matrix.Scale(g, 4)
    for o in teile:
        o.matrix_world = m @ o.matrix_world
    weg()
    return teile


def geist(teile, deckung=0.05, gitter=True):
    """Trugbild: durchscheinend, mit leuchtenden Kanten."""
    stoff = scheibe_stoff(f'geist{deckung}', (0.30, 0.09, 1.0), deckung, 0.9, 0.5)
    ab = [(o, '', '') for o in teile]
    if gitter:
        alt, k.TEILE[:] = k.TEILE[:], ab
        drahtbild(0)
        k.TEILE[:] = alt
        for o in q.LOSE:
            o.matrix_world = o.matrix_world.copy()
        q.LOSE.clear()
    for o in teile:
        o.visible_shadow = False
        for i in range(len(o.data.materials)):
            o.data.materials[i] = stoff


def lichtbild(teile, deckung=0.6):
    """Fahrzeug aus Licht: Nur die vorderste Flaeche zeichnet, dahinter scheint die Landschaft durch."""
    name = f'lichtbild{deckung}'
    if name not in k.MATERIAL:
        b = k.Baum(name)
        geo = b.k('ShaderNodeNewGeometry')
        rand_ = b.k('ShaderNodeLayerWeight', {'Blend': 0.35}).outputs['Facing']
        sonne = b.k('ShaderNodeVectorMath', {0: geo.outputs['Normal'], 1: (0.35, -0.70, 0.62)}, operation='DOT_PRODUCT').outputs['Value']
        zeile = b.r('GREATER_THAN', b.r('FRACT', b.r('MULTIPLY', b.k('ShaderNodeSeparateXYZ', {0: geo.outputs['Position']}).outputs['Z'], 9.0), 0.0), 0.35)
        hell = b.r('ADD', 0.10, b.r('ADD', b.r('MULTIPLY', b.r('MAXIMUM', sonne, 0.0), 0.75), b.r('MULTIPLY', rand_, 0.75)))
        tief = b.r('LESS_THAN', b.k('ShaderNodeLightPath').outputs['Transparent Depth'], 0.5)
        f = b.r('MULTIPLY', b.r('MULTIPLY', tief, deckung), b.r('ADD', 0.72, b.r('MULTIPLY', zeile, 0.28)))
        m = b.k('ShaderNodeMixShader', {0: f})
        b.l.new(b.k('ShaderNodeBsdfTransparent').outputs[0], m.inputs[1])
        b.l.new(b.k('ShaderNodeEmission', {'Color': (0.42, 0.20, 1.0, 1), 'Strength': b.r('MULTIPLY', hell, 1.5)}).outputs[0], m.inputs[2])
        b.l.new(m.outputs[0], b.n['Material Output'].inputs['Surface'])
        k.MATERIAL[name] = b.m
    for o in teile:
        o.visible_shadow = False
        for i in range(len(o.data.materials)):
            o.data.materials[i] = k.MATERIAL[name]


def huelle(mitte, masse, stufe=3, hell=(), deckung=0.055, dicke=0.07, eck=3.2):
    """Schildhuelle aus Waben um ein Fahrzeug."""
    q.LOSE.clear()
    def kasten(p):
        f = 1.0 / max(1e-6, (abs(p.x) ** eck + abs(p.y) ** eck + abs(p.z) ** eck) ** (1.0 / eck))
        return Vector((p.x * masse[0], p.y * masse[1], p.z * masse[2])) * f + Vector(mitte)
    z = [[kasten(p) for p in c] for c in kuppelzellen(1.0, stufe, 0.0)]
    waben(z, dicke, q.rand(), scheibe_stoff(f'huelle{deckung}', (0.15, 0.02, 1.0), deckung, 1.0), {i for i, c in enumerate(z) if any((sum(c, Vector()) / 6 - Vector(h)).length < r for h, r in hell)})
    q.LOSE.clear()


def saeule(p, r=0.22, hoch=60, boden=1.0):
    """Schuss aus dem Himmel."""
    p = Vector(p)
    vor = (feld.RAUM['KAMERA'] - p)
    vor = Vector((vor.x, vor.y, 0)).normalized()
    walze(p, p + Vector((0, 0, hoch)), r, 'licht', seiten=16, schicht='licht').visible_shadow = False
    o = walze(p + vor * r, p + vor * r + Vector((0, 0, hoch)), r * 0.55, 'licht', seiten=12, schicht='licht')
    o.data.materials[0], o.visible_shadow = k.leuchtstoff('kern', (0.90, 0.78, 1.0), 3.0), False
    for j in range(18):
        schein(p + Vector((0, 0, r * 3 * j)), r * 3.6, (0.40, 0.10, 1.0), 0.45)
    if boden:
        g = boden * r * 9
        schein(p + Vector((0, 0, 0.3)), g, (0.45, 0.16, 1.0), 1.8)
        schein(p + Vector((0, 0, 0.3)), g * 0.4, (0.95, 0.70, 0.75), 6.0)
        funken(tuple(p), (0, 0, 1), 60, g * 1.1, k.leuchtstoff('muendung', (0.62, 0.35, 1.0), 3.0), r * 0.07)
        lampe(tuple(p + Vector((0, 0, r * 4))), (0.45, 0.16, 1.0), 900 * r * 4, 0.5)


def schuss(P, n, weit=400, r=0.03, hell=160, richtung=(1, 0, 0), blitze=6):
    a = P(n)
    strahl(a, a + (P(n, Vector(richtung) * weit) - a), r, blitze, hell)
    schein(a, 0.55, LILA, 1.6)
    return a


def staub(ort, b, h, saat, hell=(0.62, 0.52, 0.40), dunkel=(0.34, 0.27, 0.20), dichte=0.6):
    feld.RAUM['wolke'](Vector(ort), b, h, hell, dunkel, dichte, saat, 'saeule', 1.0, 2.6)


def naniten_nebel(mitte, r, zahl=420):
    """Wolke aus winzigen leuchtenden Maschinen."""
    stoff = k.leuchtstoff('nanit', (0.62, 0.38, 1.0), 3.2)
    ab = len(k.TEILE)
    for _ in range(zahl):
        d = Vector([R.gauss(0, 0.42) for _ in range(3)])
        p = Vector(mitte) + Vector((d.x * r[0], d.y * r[1], abs(d.z) * r[2]))
        o = kugel(tuple(p), R.uniform(0.010, 0.030), 'licht', 6, 4, schicht='licht')
        o.data.materials[0], o.visible_shadow = stoff, False
    del k.TEILE[ab:]
    for _ in range(9):
        schein(Vector(mitte) + Vector((R.gauss(0, 0.45) * r[0], R.gauss(0, 0.45) * r[1], abs(R.gauss(0, 0.4)) * r[2])), R.uniform(0.6, 1.2) * r[2] * 0.6, (0.36, 0.12, 1.0), 0.45)
    lampe(tuple(Vector(mitte) + Vector((0, 0, r[2] * 0.6))), (0.36, 0.10, 1.0), 160, 0.6)


NAH = ((11.4, -8.4, 2.3), (2.1, -0.1, 1.45), 46)
KRAFT_SCHRITT = lambda bild=5, turm=-10: {**gang(laeufer.atlas_bewegung, bild), 'TURRET01': dreh('Z', turm)}         # noqa: E731


# ---- Railgun -------------------------------------------------------------------------------------------------------
def panzerabwurf():
    buehne((14.6, -11.4, 5.6), (0.8, 0.2, 2.75), 44)
    offen = {}
    for nr in range(1, 5):
        w = math.radians(45 + 90 * (nr - 1))
        offen[f'BLATT{nr:02d}'] = Matrix.Rotation(math.radians(kapsel.OFFEN), 4, Vector((-math.sin(w), math.cos(w), 0)))
    setz(kapsel.baue, (0, 0, 0), 12, 0.118, offen)
    setz(vanguard.baue, (0.4, 0, 0.72), -14, 0.066, dict(TURRET=dreh('Z', -10)))
    lampe((0, 0, 2.6), LILA, 160, 0.5)
    P = setz(kapsel.baue, (-9.0, 6.5, 6.6), 30, 0.074, {}, heben(dreh('Y', 9) @ dreh('X', -6)), False)
    for nr in range(1, 5):
        a = P(f'SCHUB{nr:02d}')
        for j in range(12):
            schein(a - Vector((0, 0, 3.0 * j / 11)), 0.5 * (1 - 0.04 * j), (0.45, 0.20, 1.0), 2.2 * (1 - j / 11) ** 1.2 + 0.04)
        schein(a, 0.36, HELL, 6.0)


def schienenschlag():
    buehne((13.0, -10.4, 5.0), (0.8, 0.4, 2.3), 40)
    for i, (r, d) in enumerate(((-4.6, -0.6), (0.4, 1.6), (5.6, 3.8))):
        x, y, _ = pl(r, d)
        gegner((x, y, 0), 100 + 16 * i, 20 * i)
        saeule((x, y, 0.9), 0.15, boden=1.1)
        nah = pl(r + 0.3, d - 1.6, 1.5)
        einschlag(nah, 1.9)


def feuerleitung():
    buehne((13.0, -10.4, 3.6), (0.8, 0.2, 2.1), 40)
    for r, d, w in ((-1.6, -1.6, 16), (-5.6, 4.2, 14)):
        P = setz(vanguard.baue, pl(r, d), w, 0.062, dict(TURRET=dreh('Z', -4)))
        schuss(P, 'TURRETMS01', r=0.028)
    T = setz(tuerme.railgun, pl(3.6, 4.4), 0, 0.120, dict(TURRET01=dreh('Z', 14), TURRETEL=dreh('Y', -3)), None, False)
    a = T('WEAPONA01', (4, 0, 0))
    strahl(a, a + (T('WEAPONA01', (400, 0, 0)) - a), 0.04, 6, 200)


def orbitalbatterie():
    buehne((25, 17, 12.5), (0, 0, 3.2), 50, (('ruine(platz(62, 11.5)', 'ruine(platz(84, 13)'),), 'platz(80, -4)')
    haus((0, 0, 0), 8, b=15, t=11, h=7)
    haus((-7, 7, 0), -12, b=11, t=9, h=5, art='oliv')
    gegner((6.4, 4.8, 0), 30, 0, 'oliv', 'rot')
    gegner((7.0, -4.0, 0), -20, 20, 'oliv', 'rot')
    for i, (x, y) in enumerate(((1.6, 1.4), (6.4, 4.8), (-5.6, 6.6), (3.2, -5.6), (-6.0, -4.0), (-14, 12), (9.6, 0.4))):
        saeule((x, y, 0.4 if i else 3.0), 0.20, boden=1.15)
        if i in (0, 1, 3):
            einschlag((x + 0.3, y + 0.3, 1.4 + (i == 0) * 2.2), 2.3)


def spulen():
    """Goliath ganz nah: beide Rohre voll geladen, Blitze zwischen den Spulen."""
    buehne((9.6, -7.6, 3.0), (3.0, -0.4, 3.3), 50)
    P = setz(goliath.baue, (0, 0, 0), 4, 0.084, dict(TURRET=dreh('Z', -12), TURRETEL=dreh('Y', -3)))
    for i in (0, 1):
        for j in range(1, 7):
            a = P(f'LADUNG{i * 6 + j:02d}')
            schein(a, 0.65, (0.36, 0.12, 1.0), 1.5)
            schein(a, 0.26, HELL, 3.0)
            if j < 6:
                for _ in range(2):
                    blitz(P(f'LADUNG{i * 6 + j:02d}', (0, 0, 5.8)), P(f'LADUNG{i * 6 + j + 1:02d}', (0, R.uniform(-4, 4), 5.8)), 0.015, 0.3, 1)
        a = P(f'WEAPONA{i + 1:02d}')
        schein(a, 0.8, (0.42, 0.18, 1.0), 2.6)
        schein(a, 0.3, HELL, 5.0)
        for _ in range(8):
            blitz(a, a + Vector([R.uniform(-0.7, 0.7) for _ in range(3)]), 0.013, 0.25, 1)


def durchschlag():
    """Ein Strahl, zwei Panzer."""
    buehne((12.6, -10.4, 3.0), (0.2, 0.2, 1.7), 46)
    gegner((2.6, 0.2, 0), 76, 10)
    gegner((-4.4, 0.6, 0), 104, -20)
    a, b = Vector((40, -1.0, 1.7)), Vector((-60, 1.6, 1.4))
    walze(a, b, 0.055, 'licht', seiten=10, schicht='licht')
    for x in (4.0, 1.0, -3.0, -6.0):
        p = a.lerp(b, (40 - x) / 100)
        for _ in range(4):
            blitz(p, p + Vector([R.uniform(-1, 1) for _ in range(3)]), 0.018, 0.2, 2)
        schein(p, 0.8, LILA, 2.2)
        schein(p, 0.34, HELL, 6.0)
        funken(tuple(p), (-1 if x in (1.0, -6.0) else 1, 0, 0.3), 60, 2.0, k.leuchtstoff('muendung', GLUT, 3.0), 0.016)
        lampe(tuple(p + Vector((0, -0.8, 0.4))), LILA, 90, 0.2)
    einschlag((0.6, -1.2, 1.9), 1.5)


def gebaeude():
    buehne((17, -13, 5.0), (-1.0, 1.0, 3.0), 46, WEITE_RUINEN, 'platz(82, -20)')
    haus((-3.4, 2.6, 0), -30, 0.62, b=15, t=11, h=7)
    b = Vector((-0.4, 0.4, 3.0))
    a = Vector((24, -9, 2.6))
    walze(a, b, 0.07, 'licht', seiten=10, schicht='licht')
    einschlag((-0.2, 0.0, 3.1), 4.2)
    einschlag((-2.0, 0.6, 5.2), 2.6)
    schein(b, 2.0, LILA, 2.4)
    for _ in range(10):
        blitz(b, b + Vector([R.uniform(-2, 2) for _ in range(3)]), 0.025, 0.2, 2)
    for _ in range(38):
        d = Vector((R.uniform(-0.2, 1.4), R.uniform(-1.3, 0.3), R.uniform(0.1, 1.3)))
        s = R.uniform(0.10, 0.42)
        quader(tuple(b + d * R.uniform(1.0, 3.6)), (s, s * 0.8, s * 0.6), 'beton', 0.03, wo=Matrix())


def angriff():
    """Alles greift an: Atlas, Vanguard und Phantom nebeneinander."""
    buehne((14.0, -11.0, 2.7), (0.8, 0.2, 2.35), 41)
    P = setz(laeufer.atlas, pl(2.2, 0.6), -26, 0.074, KRAFT_SCHRITT())
    strahl(P('TURRETMS01'), P('TURRETMS01', (60, 0, 0)), 0.07, 9, 260, 1.7)
    P = setz(vanguard.baue, pl(-3.0, -0.6), 4, 0.058, dict(TURRET=dreh('Z', -10)))
    schuss(P, 'TURRETMS01', r=0.026)
    P = setz(phantom.baue, pl(-6.0, 6.4), 2, 0.070)
    schuss(P, 'TURRETMS01', r=0.04)
    staub(pl(-2, 7), 7, 3.4, 5.0)


def violettes_feuer(ort, g, zahl=26):
    for _ in range(zahl):
        p = Vector(ort) + Vector((R.gauss(0, 0.45) * g, R.gauss(0, 0.45) * g, 0))
        h = R.uniform(0.35, 1.2) * g * 0.8
        for j in range(5):
            t = j / 4
            schein(p + Vector((R.uniform(-.1, .1), 0, h * t)), g * 0.28 * (1 - 0.7 * t), (0.50, 0.12, 0.95) if t > 0.35 else (0.95, 0.55, 0.95), 1.1 * (1 - 0.7 * t))
    lampe(tuple(Vector(ort) + Vector((0, 0, g * 0.7))), (0.45, 0.12, 1.0), 260 * g, 0.4)


def plasmabrand():
    buehne((11.8, -9.0, 2.5), (1.6, 0.2, 1.5), 48)
    gegner((0.6, 0.4, 0), 40, 60, 'sand', 'blech')
    violettes_feuer((1.4, -1.4, 0.1), 1.9, 30)
    violettes_feuer((-1.0, 0.4, 1.5), 1.2, 16)
    violettes_feuer((4.4, 1.6, 0.05), 1.2, 14)
    staub((-0.6, 1.0, 1.6), 4.2, 6.5, 9.0, (0.24, 0.20, 0.26), (0.10, 0.08, 0.12), 0.7)
    funken((0.6, -0.6, 1.2), (0, 0, 1), 90, 2.6, k.leuchtstoff('muendung', (0.75, 0.40, 1.0), 3.0), 0.014)


def beben():
    """Der Atlas stampft auf, der Boden bricht."""
    buehne((10.4, -8.2, 1.3), (0.7, -0.1, 2.0), 46)
    setz(laeufer.atlas, (0, 0, 0), 0, 0.078, KRAFT_SCHRITT(9, -14))
    for i in range(9):
        a = math.radians(i * 40 + 12)
        staub((3.0 * math.cos(a), 3.0 * math.sin(a), 0), 2.6, 1.5, 3.0 + i, dichte=0.5)
    for i in range(64):
        a, r = R.uniform(0, math.tau), R.uniform(1.2, 3.8)
        s = R.uniform(0.06, 0.30)
        quader((r * math.cos(a), r * math.sin(a), R.uniform(0.1, 1.3) * (1.3 - r / 4)), (s, s * 0.8, s * 0.55), 'sand' if i % 3 else 'beton', 0.02, wo=Matrix())
    for r, d in ((2.2, 0.05), (3.3, 0.035)):
        reifen(r, d, 'licht', wo=lage((0, 0, 0.12)), seiten=96, rund=6, schicht='licht')
    lampe((1.5, -1.5, 0.6), LILA, 140, 0.4)


def jagd():
    """Phantom vor seinem brennenden Opfer, Naniten schliessen seine Schaeden."""
    buehne((12.0, -9.4, 3.0), (0.9, 0.2, 1.9), 42)
    x, y, _ = pl(4.4, 4.6)
    gegner((x, y, 0), 70, 70, neig=5)
    einschlag(pl(4.2, 3.0, 2.0), 3.0)
    staub((x, y, 1.6), 4.2, 7.5, 7.0, (0.22, 0.20, 0.20), (0.07, 0.065, 0.07), 0.8)
    o = pl(-2.0, -0.6)
    setz(phantom.baue, o, 8, 0.072, dict(TURRET=dreh('Z', 40)))
    naniten_nebel((o[0], o[1], 1.0), (2.8, 2.2, 1.6), 420)


def veteran():
    buehne((13.4, -9.8, 3.1), (0.8, 0.2, 1.8), 42)
    for i, (r, d) in enumerate(((-2.2, -1.2), (2.4, 3.2), (6.8, 7.6))):
        setz(vanguard.baue, pl(r, d), -14, 0.062, dict(TURRET=dreh('Z', -8 + 5 * i)))
        staub(pl(r - 4.4, d + 1.4), 3.6, 1.8, 4.0 + i, dichte=0.45)


# ---- Aegis ---------------------------------------------------------------------------------------------------------
def notladung():
    buehne(*NAH)
    P = setz(vanguard.baue, (0.6, 0, 0), 0, 0.083, dict(TURRET=dreh('Z', -8)))
    huelle((0.6, 0, 0), (4.6, 2.9, 3.3), 3, (((3.6, -2.4, 1.8), 1.5),))
    for x, y in ((2.2, -1.4), (-0.4, -1.8), (3.6, -0.2), (0.8, 0.8)):
        p = Vector((0.7 + (x - 0.7) * 0.9, y * 0.9, 3.15))
        blitz((x + R.uniform(-0.8, 0.8), y, 7.6), p, 0.030, 0.17, 3)
        schein(p, 0.9, LILA, 2.4)
        schein(p, 0.30, HELL, 6.0)
        lampe(tuple(p + Vector((0, 0, 0.3))), LILA, 80, 0.2)


def minikuppel():
    buehne((15.0, -11.6, 3.4), (0.2, 0.2, 2.6), 42)
    setz(phantom.baue, (0.8, -1.4, 0), 6, 0.070, dict(TURRET=dreh('Z', -10)))
    setz(vanguard.baue, (-1.6, 2.0, 0), 0, 0.066, dict(TURRET=dreh('Z', -4)))
    huelle((-0.4, 0.2, 0), (5.6, 5.6, 5.2), 4, (((3.6, -3.4, 2.4), 1.9),), 0.06, 0.06, 2.0)
    einschlag((3.4, -3.3, 2.8), 2.0)
    einschlag((-2.4, -3.0, 4.2), 1.3)


def soforthuelle():
    """Frisch aus dem Werk und schon im Schild."""
    buehne((12.4, -9.8, 2.9), (0.8, 0.4, 1.75), 45)
    haus((-8.0, 6.0, 0), -18, 0.72, 'graphit', b=14, t=10, h=7)
    setz(phantom.baue, (1.2, -0.4, 0), 2, 0.080, dict(TURRET=dreh('Z', -10)))
    huelle((1.2, -0.4, 0), (4.5, 3.0, 3.0), 3, (((4.4, -2.4, 1.4), 1.4),))
    lampe((1.2, -0.4, 2.4), LILA, 90, 0.4)


def rueckschlag():
    """Der Schild platzt und reisst alles um sich um."""
    buehne((13.0, -10.0, 2.7), (0.6, 0.0, 1.7), 45)
    setz(vanguard.baue, (0, 0, 0), 0, 0.080, dict(TURRET=dreh('Z', -10)))
    stoff = scheibe_stoff('scherbe', (0.32, 0.10, 1.0), 0.50, 1.4)
    for c in kuppelzellen(1.0, 3, 0.0):
        m = sum(c, Vector()) / 6
        f = R.uniform(1.15, 1.75)
        dr = Matrix.Rotation(R.uniform(-0.9, 0.9), 4, Vector([R.gauss(0, 1) for _ in range(3)]).normalized())
        bm = bmesh.new()
        bm.faces.new([bm.verts.new(Vector((3.6 * (m.x * f + e.x), 2.7 * (m.y * f + e.y), 2.3 * (m.z * f + e.z)))) for e in (dr @ ((p - m) * R.uniform(0.45, 0.85)) for p in c)])
        objekt(bm, stoff)
    q.LOSE.clear()
    for r, d in ((3.6, 0.07), (4.6, 0.04)):
        reifen(r, d, 'licht', wo=lage((0, 0, 0.25)), seiten=96, rund=6, schicht='licht')
    schein((0.4, 0, 1.4), 4.4, LILA, 1.4)
    funken((0, 0, 1.4), (0, 0, 0.6), 220, 4.6, k.leuchtstoff('muendung', (0.62, 0.35, 1.0), 3.0), 0.016)
    for i in range(8):
        a = math.radians(i * 45 + 20)
        blitz((1.6 * math.cos(a), 1.3 * math.sin(a), 1.5), (4.6 * math.cos(a), 4.0 * math.sin(a), R.uniform(0.3, 2.4)), 0.022, 0.2, 2)
    lampe((0.5, -0.5, 2.6), LILA, 420, 0.4)


def notstrom():
    """Kondensatoren halten die Stellung unter Strom, dahinter brennt der Reaktor."""
    buehne((12.4, -9.6, 3.6), (0.8, 0.2, 2.3), 44)
    orte = [pl(-3.4, 0.4), pl(-0.4, 3.4)]
    for x, y, _ in orte:
        q.kondensator(lage((x / 0.36, y / 0.36, 0.0)))
    for t in k.TEILE:
        t[0].matrix_world = Matrix.Scale(0.36, 4) @ t[0].matrix_world
    weg()
    x, y, _ = pl(7.6, 11.0)
    haus((x, y, 0), 20, 0.62, 'blech', b=14, t=10, h=7)
    einschlag(pl(6.6, 8.4, 3.6), 4.6)
    staub((x, y, 3.0), 6.0, 11.0, 6.0, (0.22, 0.20, 0.20), (0.07, 0.065, 0.07), 0.85)
    T = setz(tuerme.phalanx, pl(3.0, -0.6), 0, 0.105, dict(TURRET01=dreh('Z', 14), TURRETEL=dreh('Y', -14)), None, False)
    for x, y, _ in orte:
        z = Vector((x, y, 3.7))
        blitz(z, T('TURRET01', (0, 0, 12)), 0.026, 0.16, 3)
        schein(z, 1.0, LILA, 2.2)
        for _ in range(4):
            blitz(z, z + Vector([R.uniform(-1.2, 1.2) for _ in range(3)]), 0.015, 0.25, 1)
        lampe(tuple(z), LILA, 160, 0.3)


def emp():
    """Eine EMP-Welle bricht sich am Schild."""
    buehne((12.0, -9.0, 2.4), (0.9, 0.0, 1.55), 46)
    setz(vanguard.baue, (0.6, 0, 0), 0, 0.080, dict(TURRET=dreh('Z', 10)))
    huelle((0.6, 0, 0), (4.5, 2.9, 3.2), 3, ())
    eis = k.leuchtstoff('emp', (0.35, 0.65, 1.0), 3.0)
    ab = len(k.TEILE)
    for i in range(26):
        a, h = R.uniform(0, math.tau), R.uniform(0.05, 1.35)
        p = Vector((0.7 + 4.4 * math.cos(a) * math.cos(h), 2.9 * math.sin(a) * math.cos(h), 3.1 * math.sin(h)))
        b, j = a + R.uniform(-0.7, 0.7), min(1.5, max(0.02, h + R.uniform(-0.5, 0.5)))
        blitz(p, (0.7 + 4.4 * math.cos(b) * math.cos(j), 2.9 * math.sin(b) * math.cos(j), 3.1 * math.sin(j)), 0.018, 0.22, 2, eis)
    del k.TEILE[ab:]
    for x, y in ((4.2, -2.6), (-2.6, -2.8)):
        blitz((x * 2.2, y * 1.8, 4.8), (x, y * 0.8, 1.2), 0.030, 0.2, 3, eis)
    lampe((3.6, -3.2, 2.2), (0.35, 0.65, 1.0), 240, 0.4)


def panzerung():
    """Granaten prallen vom Goliath ab."""
    buehne((12.4, -9.4, 1.6), (1.6, -0.1, 2.35), 42)
    setz(goliath.baue, (0, 0, 0), 6, 0.084, dict(TURRET=dreh('Z', -20), TURRETEL=dreh('Y', -3)))
    glut = k.leuchtstoff('muendung', GLUT, 3.4)
    for p, n in (((4.6, -1.0, 1.5), (0.7, -0.6, 0.7)), ((3.2, -2.4, 1.9), (0.2, -1, 0.8)), ((2.4, -1.6, 3.6), (0.4, -0.5, 1.0)), ((0.2, -2.6, 1.6), (-0.2, -1, 0.7))):
        funken(p, n, 90, 2.3, glut, 0.013)
        schein(p, 0.55, (1.0, 0.45, 0.12), 2.0)
        schein(p, 0.18, (1.0, 0.92, 0.7), 8.0)
        a = Vector(p)
        walze(a, a + Vector(n).normalized() * 5.0, 0.020, 'licht', r2=0.004, seiten=6, schicht='licht').data.materials[0] = glut
        lampe(tuple(a + Vector(n) * 0.3), (1.0, 0.55, 0.2), 50, 0.1)


def schnellfeuer():
    """Der Phalanx-Turm im Dauerfeuer."""
    buehne((9.6, -9.0, 2.3), (0.9, 0.4, 2.1), 50)
    T = setz(tuerme.phalanx, (0, 0, 0), 0, 0.150, dict(TURRET01=dreh('Z', -6), TURRETEL=dreh('Y', -8)), None, False)
    a = T('WEAPONA01', (4, 0, 0))
    n = (T('WEAPONA01', (100, 0, 0)) - a).normalized()
    s = n.cross(Vector((0, 0, 1))).normalized()
    for v in (-0.13, 0.13):
        for j in range(9):
            p = a + s * v + n * (0.5 + 1.15 * j + (v > 0) * 0.55)
            walze(p, p + n * 0.75, 0.030, 'licht', r2=0.012, seiten=8, schicht='licht')
            schein(p + n * 0.4, 0.26, LILA, 1.6)
        schein(a + s * v, 0.8, LILA, 2.6)
        schein(a + s * v, 0.34, (1.0, 0.80, 0.62), 8.0)
        funken(tuple(a + s * v), tuple(n), 50, 1.4, k.leuchtstoff('muendung', GLUT, 3.0), 0.012)
    lampe(tuple(a + n * 0.4), LILA, 220, 0.3)
    for i in range(26):                         # Huelsen
        p = Vector((R.uniform(0.6, 2.4), R.uniform(-2.8, -1.2), 0.05))
        w = R.uniform(0, 3)
        walze(p, p + Vector((math.cos(w), math.sin(w), 0)) * 0.20, 0.035, 'gelb', seiten=8)


def turmabwurf():
    buehne((13.6, -10.6, 4.8), (0.6, 0.1, 2.6), 45)
    offen = {}
    for nr in range(1, 5):
        w = math.radians(45 + 90 * (nr - 1))
        offen[f'BLATT{nr:02d}'] = Matrix.Rotation(math.radians(kapsel.OFFEN), 4, Vector((-math.sin(w), math.cos(w), 0)))
    setz(kapsel.baue, (0, 0, 0), 12, 0.095, offen)
    setz(tuerme.phalanx, (0, 0, 0.55), 0, 0.095, dict(TURRET01=dreh('Z', -30), TURRETEL=dreh('Y', -24)), None, False)
    lampe((0.6, -0.8, 1.2), LILA, 120, 0.5)
    staub((-5, 3, 0), 6, 2.6, 5.0, dichte=0.5)


def bollwerk():
    buehne((11.6, -9.6, 3.2), (0.8, 0.2, 1.75), 46)
    T = setz(tuerme.railgun, pl(-2.0, 0.6), 0, 0.125, dict(TURRET01=dreh('Z', -8), TURRETEL=dreh('Y', -3)), None, False)
    setz(tuerme.phalanx, pl(3.0, 3.0), 0, 0.130, dict(TURRET01=dreh('Z', 4), TURRETEL=dreh('Y', -16)), None, False)
    b = pl(1, 0)
    w = math.degrees(math.atan2(b[1], b[0] - 0.8))
    for i in range(19):                          # Sandsackwall vor beiden
        for e in range(4):
            x, y, _ = pl(-5.0 + 0.56 * i + 0.28 * (e % 2), -3.0 + 0.0016 * (i - 9) ** 2 * 20)
            kugel((0, 0, 0), 1.0, 'sand', 12, 8, wo=Matrix.Translation((x, y, 0.13 + 0.22 * e)) @ dreh('Z', w + R.uniform(-6, 6)) @ Matrix.Diagonal((0.32, 0.19, 0.13, 1)))
    a = T('WEAPONA01', (4, 0, 0))
    schein(a, 0.9, LILA, 2.0)
    for _ in range(5):
        blitz(a, a + Vector([R.uniform(-0.7, 0.7) for _ in range(3)]), 0.014, 0.25, 1)


def festung():
    """Die ganze Basis haelt stand: Granaten zerplatzen an der Zentrale."""
    buehne((36, 31, 9.4), (-0.8, 0.6, 5.2), 53, (SPERREN_WEG, ('ruine(platz(62, 11.5)', 'ruine(platz(84, 26)'), ('ruine(platz(70, 24)', 'ruine(platz(92, 40)')), 'platz(82, -20)')
    z = q.zentrale
    for f in (z.basis, z.halle, z.turm, z.schuessel, z.ausruestung, z.tor):
        f()
    q.aufstellen(0.26)
    weg()
    huelle((-1.0, 0.0, 0), (13.5, 12.5, 11.0), 4, (((9.0, 6.0, 5.0), 3.2), ((3.0, 11.0, 5.5), 2.6)), 0.05, 0.05, 2.0)
    einschlag((8.6, 6.6, 6.0), 4.0)
    einschlag((2.6, 11.4, 6.4), 3.0)
    einschlag((11.6, 1.0, 2.6), 2.6)


def nanitenwolke():
    buehne((13.0, -10.0, 3.6), (0.8, 0.2, 2.0), 42)
    setz(vanguard.baue, pl(-2.6, -0.4), 0, 0.060, dict(TURRET=dreh('Z', -14)))
    setz(laeufer.atlas, pl(3.4, 1.8), -20, 0.060, KRAFT_SCHRITT(2, 10))
    m = pl(0.4, 0.2, 0.9)
    naniten_nebel(m, (5.2, 5.2, 3.6), 1100)
    for r, d in ((-3.6, -1.4), (-1.0, -1.0), (2.6, 0.4), (4.2, 1.0)):
        for _ in range(2):
            a = Vector(pl(r, d, R.uniform(1.0, 3.0)))
            blitz(a, a + Vector([R.uniform(-1.2, 1.2) for _ in range(3)]), 0.012, 0.25, 1)


def phoenix():
    """Der Bulldozer zieht ein zerstoertes Gebaeude wieder hoch: unten steht es schon, oben ist es noch Plan."""
    buehne((14.4, -11.6, 4.4), (0.6, 0.2, 2.6), 44)
    x, y, _ = pl(2.6, 3.4)
    haus((x, y, 0), -38, 0.46, 'graphit', b=14, t=11, h=5)
    geist(haus((x, y, 2.4), -38, 0.46, 'graphit', b=14, t=11, h=6), 0.10)
    P = setz(bulldozer.baue, pl(-3.6, -1.0), 34, 0.066, dict(SCHILD=dreh('Y', 2), ARM01=dreh('Y', 8), HAND01=dreh('Y', 16)))
    a = P('HAND01', (26, 0, -10))
    for _ in range(6):
        blitz(a, pl(R.uniform(-0.4, 4.0), 0.6, R.uniform(1.6, 5.0)), 0.018, 0.16, 2)
    funken(tuple(a), (0, 0, 1), 60, 1.2, k.leuchtstoff('schweiss', (1.0, 0.62, 0.22), 2.4), 0.012)
    lampe(pl(1.0, -1.6, 3.0), LILA, 200, 0.4)


def reparatur():
    """Der Naniten-Ingenieur flickt einen Turm."""
    buehne((12.0, -9.6, 3.2), (0.8, 0.2, 1.8), 45)
    T = setz(tuerme.railgun, pl(3.4, 1.8), 0, 0.140, dict(TURRET01=dreh('Z', 34), TURRETEL=dreh('Y', -3)), None, False)
    P = setz(naniten.baue, pl(-2.9, -0.6), 34, 0.068)
    for v in (1, -1):
        a = P('ROOTTRANSFORM', (40, v * 13, 24.2))
        for _ in range(4):
            z = T('TURRET01', (R.uniform(-8, 8), R.uniform(-12, -4), R.uniform(-6, 8)))
            blitz(a, z, 0.017, 0.16, 2)
        funken(tuple(z), (0.4, -0.6, 0.6), 34, 1.0, k.leuchtstoff('schweiss', (1.0, 0.62, 0.22), 2.4), 0.012)
        schein(z, 0.7, LILA, 1.6)
    lampe(tuple(z), LILA, 120, 0.2)


# ---- Netzwerk ------------------------------------------------------------------------------------------------------
def absturz():
    """Gegnerische Basis: Schaltkreise brennen durch, nichts laeuft mehr."""
    buehne((17.6, -13.6, 5.6), (-0.4, 0.6, 2.4), 46, WEITE_RUINEN, 'platz(82, -20)')
    haus((-2.6, 2.4, 0), -26, 0.56, 'oliv', b=15, t=11, h=7)
    q.geschuetz(Matrix(), 'oliv')
    for t in k.TEILE:
        t[0].matrix_world = Matrix.Translation((4.4, -3.2, 0)) @ dreh('Z', -50) @ Matrix.Scale(0.34, 4) @ t[0].matrix_world
    weg()
    for _ in range(13):
        a = Vector((R.uniform(-5.4, 0.6), R.uniform(-1.0, 4.4), 4.3))
        blitz(a, a + Vector((R.uniform(-2.2, 2.2), R.uniform(-2.2, 1.0), R.uniform(-3.4, 1.4))), 0.028, 0.22, 2)
        schein(a, 0.8, LILA, 1.2)
    for _ in range(8):
        blitz((4.4, -3.2, 2.6), (4.4 + R.uniform(-2, 2), -3.2 + R.uniform(-2, 2), R.uniform(0.2, 3.4)), 0.020, 0.22, 2)
    funken((0.0, 0.6, 3.6), (0.4, -0.6, 0.8), 110, 2.6, k.leuchtstoff('muendung', GLUT, 3.0), 0.020)
    lampe((0.6, -1.0, 4.6), LILA, 600, 0.6)
    lampe((4.8, -4.2, 3.0), LILA, 200, 0.4)


def blackout():
    """Eine Welle rollt ueber die feindliche Basis; Turm um Turm geht aus."""
    buehne((25, 17, 11.5), (0, 0, 3.0), 50, (('ruine(platz(62, 11.5)', 'ruine(platz(84, 13)'),), 'platz(80, -4)')
    haus((0, 0, 0), 8, 0.42, 'oliv', b=15, t=11, h=7)
    haus((-8, 8, 0), -12, 0.42, 'oliv', b=11, t=9, h=5)
    haus((-8, -7, 0), 20, 0.42, 'oliv', b=12, t=10, h=6)
    for x, y in ((6.6, 5.4), (7.6, -4.4)):
        q.geschuetz(Matrix(), 'oliv')
        for t in k.TEILE:
            t[0].matrix_world = Matrix.Translation((x, y, 0)) @ dreh('Z', 20) @ Matrix.Scale(0.30, 4) @ t[0].matrix_world
        weg()
    m = Vector((0, 0, 7.5))
    schein(m, 4.2, LILA, 2.4)
    schein(m, 1.6, HELL, 7.0)
    q.LOSE.clear()
    for r in (4.0, 7.0, 10.5):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=False, segments=96, radius1=r, radius2=r * 0.97, depth=0.9, matrix=Matrix.Translation((0, 0, 0.5)))
        objekt(bm, scheibe_stoff('welle', (0.22, 0.04, 1.0), 0.45, 1.5))
        reifen(r, 0.05, 'licht', wo=lage((0, 0, 0.95)), seiten=96, rund=6, schicht='licht')
    q.LOSE.clear()
    for z in ((0, 0, 3.4), (-8, 8, 2.6), (-8, -7, 3.0), (6.6, 5.4, 2.6), (7.6, -4.4, 2.6), (3, -1, 0.2), (-3, 3, 0.2)):
        for _ in range(2):
            blitz(m, z, 0.045, 0.14, 4)
        schein(z, 1.2, LILA, 2.0)
        lampe(z[:2] + (z[2] + 0.6,), LILA, 260, 0.3)
    lampe(tuple(m), LILA, 1500, 0.8)


def spaeh():
    """Der Ghost sieht durch die Mauer: Dahinter leuchtet der feindliche Panzer auf."""
    buehne((8.4, -7.0, 1.9), (0.3, 0.3, 1.75), 60)
    teile = gegner((-5.2, 4.4, 0), 40, 24, g=0.34)
    geist(teile, 0.10)
    soldaten(soldat.Figur('AIPFDR_SKL', 1), ghost.ghost, 'AIPFDR', 'STA', 5, 0.100, 150)
    for e in {t[0].parent for t in k.TEILE}:
        e.location += Vector((1.8, -0.6, 0))
    weg()
    for i in range(11):
        for e in range(5):
            quader((-1.6 + 0.02 * R.random(), -0.6 + 0.62 * i + 0.31 * (e % 2), 0.17 + 0.34 * e), (0.34, 0.60, 0.32), 'beton', 0.03, wo=Matrix())
    lampe((-4.0, 3.0, 2.2), LILA, 120, 0.4)


def verseuche(teile, mitte, r):
    m = Vector(mitte)
    for _ in range(12):
        d = Vector([R.uniform(-1, 1) for _ in range(3)])
        blitz(m + Vector((d.x * r, d.y * r * 0.6, 0.6 + d.z * 0.4)), m + Vector((R.uniform(-1, 1) * r, R.uniform(-1, 1) * r * 0.6, R.uniform(0.0, 1.2))), 0.017, 0.24, 2)
    schein(m + Vector((0, 0, 0.6)), r * 1.0, LILA, 0.8)
    lampe(tuple(m + Vector((0.4, -0.8, 1.6))), LILA, 130, 0.3)


def mutation():
    """Das Virus springt vom einen Panzer auf die naechsten ueber."""
    buehne((14.0, -10.8, 4.8), (0.8, 0.4, 1.7), 41)
    orte = [pl(-3.6, -1.6), pl(1.6, 1.0), pl(-3.0, 5.4), pl(6.6, 4.8)]
    for i, o in enumerate(orte):
        t = gegner(o, 20 + 40 * i, 20 - 30 * i, 'oliv', 'rot', g=0.36)
        if i < 2:
            verseuche(t, Vector(o) + Vector((0, 0, 0.8)), 1.9)
    for a, b in ((0, 1), (1, 3), (0, 2)):
        for _ in range(3):
            blitz(Vector(orte[a]) + Vector((0, 0, 2.2)), Vector(orte[b]) + Vector((0, 0, 1.9)), 0.036, 0.15, 3)


def trugbilder():
    buehne((13.4, -9.8, 3.2), (0.8, 0.4, 1.8), 42)
    setz(vanguard.baue, pl(-2.4, -1.0), -14, 0.062, dict(TURRET=dreh('Z', -8)))
    for r, d, w in ((2.6, 3.4, 0.70), (7.2, 7.8, 0.55)):
        P = setz(vanguard.baue, pl(r, d), -14, 0.062, dict(TURRET=dreh('Z', -4)))
        lichtbild(P.teile, w)
        lampe(pl(r, d - 2.5, 2.4), LILA, 90, 0.4)


def sprengfalle():
    """Das Trugbild war eine Falle."""
    buehne((13.2, -10.0, 3.4), (0.8, 0.2, 2.0), 42)
    P = setz(vanguard.baue, pl(-2.8, 0.4), 0, 0.062, dict(TURRET=dreh('Z', -8)))
    lichtbild(P.teile, 0.70)
    x, y, _ = pl(4.6, 1.8)
    gegner((x, y, 0), 120, 0, neig=8)
    p = Vector(pl(0.8, -0.4, 1.4))
    einschlag(tuple(p), 3.4)
    schein(p, 3.0, LILA, 1.6)
    for _ in range(16):
        d = Vector([R.gauss(0, 1) for _ in range(3)]).normalized()
        d.z = abs(d.z)
        blitz(p, p + d * R.uniform(1.6, 3.4), 0.024, 0.2, 2)
    funken(tuple(p), (0, 0, 0.5), 150, 4.2, k.leuchtstoff('muendung', (0.62, 0.35, 1.0), 3.0), 0.018)
    lampe(tuple(p + Vector((0.6, -0.8, 1))), LILA, 420, 0.4)


def rueckruf():
    """Ein Panzer loest sich im Lichtstrahl auf und ist zu Hause."""
    buehne((12.0, -9.0, 2.5), (0.9, 0.0, 2.1), 43)
    setz(vanguard.baue, (0.8, 0, 0), 0, 0.078, dict(TURRET=dreh('Z', -8)))
    q.LOSE.clear()
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=72, radius1=3.4, radius2=3.4, depth=40, matrix=Matrix.Translation((0.8, 0, 20)))
    objekt(bm, scheibe_stoff('strahl', (0.19, 0.03, 1.0), 0.13, 1.1, 0.3))
    q.LOSE.clear()
    for i, h in enumerate((0.08, 1.2, 2.5, 4.0)):
        reifen(3.4, 0.055 - 0.008 * i, 'licht', wo=lage((0.8, 0, h)), seiten=96, rund=6, schicht='licht')
    stoff = k.leuchtstoff('nanit', (0.62, 0.38, 1.0), 3.2)
    for _ in range(190):
        a, r, z = R.uniform(0, math.tau), 3.3 * math.sqrt(R.random()), R.uniform(0.2, 6.5)
        o = walze((0.8 + r * math.cos(a), r * math.sin(a), z), (0.8 + r * math.cos(a), r * math.sin(a), z + R.uniform(0.15, 0.9)), 0.012, 'licht', seiten=4, schicht='licht')
        o.data.materials[0] = stoff
    lampe((0.8, -1.0, 4.6), LILA, 520, 0.8)


def tarnfeld():
    """Der Trupp verschwindet: vorn noch sichtbar, dahinter nur noch Glas."""
    buehne((12.8, -9.6, 3.2), (0.8, 0.2, 1.8), 42)
    setz(phantom.baue, pl(-2.9, -1.0), 0, 0.066, dict(TURRET=dreh('Z', -10)))
    P = setz(phantom.baue, pl(2.8, 2.0), 0, 0.066, dict(TURRET=dreh('Z', -4)))
    glas = bpy.data.materials.new('glasluft')
    glas.use_nodes = True
    n = glas.node_tree.nodes['Principled BSDF']
    for name, w in (('Transmission Weight', 1.0), ('Roughness', 0.03), ('IOR', 1.10), ('Base Color', (0.86, 0.80, 1.0, 1))):
        n.inputs[name].default_value = w
    P2 = setz(laeufer.atlas, pl(-2.4, 6.0), 0, 0.066, KRAFT_SCHRITT(3, 0))
    for o in P.teile + P2.teile:
        o.visible_shadow = False
        for i in range(len(o.data.materials)):
            o.data.materials[i] = glas
    reifen(6.4, 0.05, 'licht', wo=lage(pl(0, 1.0, 0.12)), seiten=128, rund=6, schicht='licht')
    for v in (1, -1):
        lampe(pl(-2.9 + v * 1.6, -1.6, 0.2), LILA, 30, 0.25)


def griff():
    """Die Zecke hat sich auf dem Turm festgekrallt."""
    buehne((11.4, -9.2, 4.0), (0.4, 0.0, 2.2), 52)
    gegner((0, 0, 0), 14, 0, doppel=True, g=0.42)
    P = setz(zecke.baue, (-0.3, 0, 2.72), -20, 0.066, {})
    m = P('REAKTOR')
    schein(m, 1.2, LILA, 1.8)
    schein(m, 0.4, HELL, 5.0)
    for _ in range(12):
        a = R.uniform(0, math.tau)
        blitz(m, (3.0 * math.cos(a), 1.7 * math.sin(a), 1.7), 0.020, 0.2, 2)
    funken(tuple(m), (0, 0, 0.4), 90, 2.0, k.leuchtstoff('muendung', GLUT, 3.0), 0.012)
    lampe(tuple(m + Vector((0.3, -0.4, 0.8))), LILA, 220, 0.3)


def server(kamera, ziel, brennweite):
    buehne(kamera, ziel, brennweite, (SPERREN_WEG, *WEITE_RUINEN), 'platz(82, -20)')
    serverfarm.baue(neu=False)
    q.aufstellen(0.375)
    weg()
    for x, y in ((3.5, 2.0), (3.5, 6.0)):
        lampe((x, y, 2.6), (0.30, 0.06, 1.0), 200, 0.8)


def schuerfen():
    server((17.5, -10.0, 4.6), (1.6, 1.6, 2.5), 50)


def punkte():
    """Rechenleistung: Datenstroeme laufen ueber die Schraenke zusammen."""
    server((25, -24, 11.0), (0.4, 0.4, 3.0), 60)
    m = Vector((0.5, 1.0, 7.4))
    schein(m, 2.6, LILA, 2.2)
    schein(m, 0.9, HELL, 6.0)
    for i in range(16):
        x, y = R.uniform(-6, 7), R.uniform(-5, 7)
        blitz((x, y, 3.4), m, 0.026, 0.10, 1)
        schein((x, y, 3.4), 0.6, LILA, 1.4)
    lampe(tuple(m), LILA, 700, 0.6)


def kuehlung():
    server((21, -19, 7.4), (0.6, 0.6, 2.8), 56)
    for i, (x, y, h) in enumerate(((5.8, 3.4, 2.4), (1.6, 5.0, 3.0), (-3.2, 2.0, 3.0), (6.4, -2.6, 1.6), (-6.4, 5.4, 3.0))):
        feld.RAUM['wolke'](Vector((x, y, h)), 4.2, 5.4, (0.80, 0.86, 0.95), (0.50, 0.56, 0.70), 0.55, 3.0 + i, 'saeule', 1.0, 2.6)


def container(zusatz=None):
    buehne((15.4, -12.4, 4.4), (-0.2, 0.2, 2.0), 47, WEITE_RUINEN, 'platz(82, -20)')
    for i, (x, y, z, art, w) in enumerate(((2, -9, 0.0, 'weiss', 12), (-12, 2, 0.0, 'team', 8), (-12, 2, 4.75, 'weiss', 5), (14, 10, 0, 'graphit', -12), (-10, 24, 0, 'weiss', 16), (-10, 24, 4.75, 'team', 12), (12, 26, 0, 'team', -6))):
        nachschub.container(x * 1.35, y * 1.35, z, art, w, 14.0)
    for t in k.TEILE:
        t[0].matrix_world = Matrix.Scale(0.27, 4) @ t[0].matrix_world
    weg()


def rabatt():
    container()
    setz(bulldozer.baue, (3.8, 0.4, 0), -24, 0.050, dict(SCHILD=dreh('Y', 2)))


def geldstapel(ort, n, saat=0):
    """Buendel gruener Scheine auf einer Palette."""
    x0, y0, z0 = ort
    quader((x0, y0, z0 + 0.08), (1.7, 1.3, 0.16), 'holz', 0.02, wo=Matrix())
    for i in range(4):
        for j in range(3):
            for e in range(n - (i + j + saat) % 3):
                m = Matrix.Translation((x0 - 0.60 + 0.40 * i + R.uniform(-.01, .01), y0 - 0.40 + 0.40 * j, z0 + 0.24 + 0.15 * e)) @ dreh('Z', R.uniform(-4, 4))
                quader((0, 0, 0), (0.36, 0.34, 0.14), 'schein', 0.015, wo=m)
                quader((0, 0, 0), (0.09, 0.345, 0.146), 'hell', 0.01, wo=m)


feld.LACKE['schein'] = ((0.13, 0.27, 0.10), (0.42, 0.52, 0.34), 0.8, 0.0, 0.25)


def konto():
    """Feindliches Lager: Das Geld geht im Netz auf und verschwindet."""
    container()
    for i, (x, y, n) in enumerate(((5.2, -2.0, 6), (6.2, 0.6, 4), (3.4, -4.8, 5))):
        geldstapel((x, y, 0), n, i)
        for _ in range(3):
            blitz((x, y, 0.4 + n * 0.15), (x + R.uniform(-1, 1), y + R.uniform(-1, 1), 6.5), 0.022, 0.14, 2)
        schein((x, y, 0.4 + n * 0.15), 1.1, LILA, 1.8)
        lampe((x + 0.4, y - 0.8, 2.0), LILA, 90, 0.3)
    weg()


def datenraub():
    """Der Ghost zapft einen feindlichen Schaltschrank an."""
    buehne((7.8, -6.4, 1.9), (-0.2, 0.2, 1.75), 60)
    for i in range(3):
        y = -1.2 + 1.5 * i
        quader((-1.6, y, 1.35), (1.0, 1.35, 2.7), 'oliv', 0.06, wo=Matrix())
        quader((-1.08, y, 1.4), (0.06, 1.1, 2.2), 'graphit', 0.02, wo=Matrix())
        for e in range(6):
            for z in range(4):
                quader((-1.04, y - 0.40 + 0.26 * z, 0.55 + 0.33 * e), (0.03, 0.14, 0.05), 'licht' if R.random() < 0.6 else 'rot', 0, wo=Matrix(), **({'schicht': 'licht'} if False else {}))
    weg()
    soldaten(soldat.Figur('AIPFDR_SKL', 1), ghost.ghost, 'AIPFDR', 'STA', 5, 0.100, 196)
    for e in {t[0].parent for t in k.TEILE}:
        e.location += Vector((1.0, -0.5, 0))
    weg()
    for _ in range(9):
        blitz((0.7, -0.2, 1.7), (-1.0, R.uniform(-1.4, 2.0), R.uniform(0.6, 2.4)), 0.012, 0.16, 2)
    schein((0.7, -0.2, 1.7), 0.45, LILA, 2.0)
    lampe((-0.2, 0.0, 2.2), LILA, 60, 0.2)


def funkstille():
    """Die feindliche Radarschuessel schweigt: Blitze, Rauch, das Bild ist weg."""
    buehne((13.4, -10.4, 3.0), (0.2, 0.2, 3.3), 46)
    haus((-0.4, 0.4, 0), -20, 0.36, 'oliv', b=11, t=9, h=6)
    m = Matrix.Translation((-0.4, 0.4, 2.3))
    walze(m @ Vector((0, 0, 0)), m @ Vector((0, 0, 1.4)), 0.34, 'stahl', seiten=16)
    T = m @ lage((0, 0, 1.6), -46, 58)
    drehteil([(0.2, 0.0), (1.2, 0.18), (2.1, 0.62), (2.75, 1.25), (2.70, 1.30), (2.0, 0.72), (1.1, 0.28), (0.1, 0.12)], 'blech', wo=T, seiten=40)
    for i in range(3):
        a = math.radians(120 * i)
        walze(T @ Vector((2.3 * math.cos(a), 2.3 * math.sin(a), 0.85)), T @ Vector((0, 0, 2.2)), 0.045, 'stahl', seiten=6)
    kugel(tuple(T @ Vector((0, 0, 2.2))), 0.20, 'graphit', 12, 8)
    weg()
    c = T @ Vector((0, 0, 2.2))
    for _ in range(13):
        a = R.uniform(0, math.tau)
        blitz(c, T @ Vector((2.6 * math.cos(a), 2.6 * math.sin(a), 1.15)), 0.022, 0.2, 2)
    schein(c, 1.3, LILA, 2.4)
    schein(c, 0.45, HELL, 6.0)
    funken(tuple(c), tuple((T @ Vector((0, 0, 3)) - c).normalized()), 110, 2.2, k.leuchtstoff('muendung', GLUT, 3.0), 0.014)
    staub((-1.6, 1.4, 2.6), 3.4, 6.5, 8.0, (0.22, 0.20, 0.20), (0.07, 0.065, 0.07), 0.75)
    lampe(tuple(c + Vector((0.4, -0.5, 0.4))), LILA, 260, 0.3)


def heilung():
    """Naniten schliessen die Wunden eines Cyborgs."""
    buehne((8.6, -6.4, 1.95), (0.35, 0.1, 2.0), 88)
    G, _ = soldat.skelett.vervollstaendigt('AIRngr', ['ATA'], 'JGMCYB', tempfile.mkdtemp(), ('STA', 'RNA', 'ATA', 'ATBA', 'DTA', 'IDA'))
    soldaten(soldat.Figur('JGMCYB_SKL', 2, G), cyborg.cyborg, 'AIRngr', 'ATA', 2, 0.105, 14)
    weg()
    naniten_nebel((0, 0, 0.8), (1.0, 1.0, 1.5), 420)


def hintergrund():
    """Fensterhintergrund (doppelt so breit wie hoch): Mercers Basis im Einsatz. forschungsfenster.py taucht sie danach in Nacht."""
    buehne((24, -21, 4.6), (0.8, 0.4, 4.9), 40, (SPERREN_WEG, *WEITE_RUINEN), 'platz(82, -20)')
    z = q.zentrale
    for f in (z.basis, z.halle, z.turm, z.schuessel, z.ausruestung, z.tor):
        f()
    weg_ = feld.stelle([o for o, _, _ in k.TEILE] + q.LOSE, ort=pl(9.0, 13.0), groesse=0.27, dreh=-100)
    assert weg_
    weg()
    setz(laeufer.atlas, pl(-7.6, 1.0), -44, 0.100, KRAFT_SCHRITT())
    setz(goliath.baue, pl(-14.4, 6.0), -36, 0.084, dict(TURRET=dreh('Z', -10), TURRETEL=dreh('Y', -6)))
    P = setz(vanguard.baue, pl(3.4, -2.0), -52, 0.076, dict(TURRET=dreh('Z', 8)))
    assert P
    for r, d in ((13.4, 1.4), (16.6, 5.0)):
        setz(phantom.baue, pl(r, d), -46, 0.074, dict(TURRET=dreh('Z', 10)))
    P = setz(jets.raptor, pl(-1.0, 16.0, 9.6), -30, 0.066, {}, heben(dreh('X', 24) @ dreh('Y', -6)))
    for o in P.teile:
        pass
    x, y, _ = pl(9.0, 13.0)
    huelle((x, y, 0), (15.0, 15.0, 13.0), 4, (), 0.045, 0.045, 2.0)
    for r in (-22.0, 24.0):
        saeule(pl(r, 40.0), 0.5, boden=1.0)


SZENEN = dict(Hintergrund=hintergrund, Punkte=punkte, Heilung=heilung, Panzerabwurf=panzerabwurf, Schienenschlag=schienenschlag, Feuerleitung=feuerleitung, Orbitalbatterie=orbitalbatterie, Spulen=spulen, Durchschlag=durchschlag, Gebaeude=gebaeude,
              Angriff=angriff, Plasmabrand=plasmabrand, Beben=beben, Jagd=jagd, Veteran=veteran, Notladung=notladung, MiniKuppel=minikuppel, Soforthuelle=soforthuelle, Rueckschlag=rueckschlag, Notstrom=notstrom, EMP=emp,
              Panzerung=panzerung, Schnellfeuer=schnellfeuer, Turmabwurf=turmabwurf, Bollwerk=bollwerk, Festung=festung, Nanitenwolke=nanitenwolke, Phoenix=phoenix, Reparatur=reparatur, Absturz=absturz, Blackout=blackout,
              Spaeh=spaeh, Mutation=mutation, Trugbilder=trugbilder, Sprengfalle=sprengfalle, Rueckruf=rueckruf, Tarnfeld=tarnfeld, Griff=griff, Schuerfen=schuerfen, Kuehlung=kuehlung, Rabatt=rabatt, Konto=konto,
              Datenraub=datenraub, Funkstille=funkstille)

if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:]
    q.ZIEL, q.BREITE, q.PROBEN = arg[1], int(arg[2]) if len(arg) > 2 else 960, int(arg[3]) if len(arg) > 3 else 128
    SZENEN[arg[0]]()
    k.TEILE[:0] = FERTIG
    for o, _, schicht in k.TEILE:
        if schicht == 'licht':
            o.visible_shadow = False
    k._cycles(q.PROBEN)
    if arg[0] == 'Hintergrund':
        feld.ABSCHNITT['Rendern'] = feld.ABSCHNITT['Rendern'].replace('BREITE * 4 // 5', 'BREITE // 2')
    feld.spiele('Rendern')
