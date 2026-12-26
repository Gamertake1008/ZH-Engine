"""Knopfbilder fuer Mercers Faehigkeiten: Szenen auf der Buehne des Schild-Icons (schlachtfeld.py).

  blender -b --factory-startup -P knopfbilder.py -- <cyborg|titan|ghost|vanguard|phantom|laserfahrzeug|naniten|artillerie|atlas|supermech|zenit|goliath|sonne|hagel|hornisse|bulldozer|nachschub|flugplatz|kaserne|waffenfabrik|schwerfabrik|zentrale|reaktor|kuppel|aegis|kondensator|verstaerkung|virus|scan|turm> <ausgabe.png> [breite] [proben]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import artillerie  # noqa: E402
import bulldozer  # noqa: E402
import cyborg  # noqa: E402
import fahrwerk  # noqa: E402
import feinheit  # noqa: E402
import flugplatz  # noqa: E402
import fressdrohne  # noqa: E402
import ghost  # noqa: E402
import goliath  # noqa: E402
import hagel  # noqa: E402
import hornisse  # noqa: E402
import jets  # noqa: E402
import kapsel  # noqa: E402
import kaserne  # noqa: E402
import kraftwerk  # noqa: E402
import kuppelgenerator  # noqa: E402
import laeufer  # noqa: E402
import laserfahrzeug  # noqa: E402
import nachschub  # noqa: E402
import naniten  # noqa: E402
import phantom  # noqa: E402
import soldat  # noqa: E402
import sonne  # noqa: E402
import tempfile  # noqa: E402
import titan  # noqa: E402
import serverfarm  # noqa: E402
import strategiezentrum  # noqa: E402
import traeger  # noqa: E402
import transporter  # noqa: E402
import tuerme  # noqa: E402
import zecke  # noqa: E402
import schildkuppel  # noqa: E402
import schwerfabrik  # noqa: E402
import vanguard  # noqa: E402
import waffenfabrik  # noqa: E402
import zenit  # noqa: E402
import zentrale  # noqa: E402
import schlachtfeld as feld  # noqa: E402
from mathutils import Quaternion  # noqa: E402
from baukasten import Matrix, Vector, bmesh, bolzen, bpy, drehteil, kugel, lage, quader, reifen, schlauch, walze, zug  # noqa: E402

R = random.Random(11)
HELL = dict(farbe=(0.40, 0.27, 1.0), staerke=2.0)
VIOLETT = (0.215, 0.045, 1.0)
LOSE = []        # Objekte ausserhalb von k.TEILE, die mit aufgestellt werden


# ---- Leuchtendes ---------------------------------------------------------------------------------------------------
def scheibe_stoff(name, farbe, deckung, staerke, rand=0.35):
    """Durchscheinendes Energiefeld: am Rand (streifender Blick) dichter."""
    if name in k.MATERIAL:
        return k.MATERIAL[name]
    b = k.Baum(name)
    b.m.blend_method = 'BLEND' if hasattr(b.m, 'blend_method') else None
    blick = b.k('ShaderNodeLayerWeight', {'Blend': rand}).outputs['Facing']
    pos = b.k('ShaderNodeNewGeometry').outputs['Position']
    f = b.r('MULTIPLY', b.r('ADD', deckung, b.r('MULTIPLY', blick, deckung * 2.2)), b.r('ADD', 0.45, b.rausch(pos, 0.35, 4)))
    e = b.k('ShaderNodeEmission', {'Color': (*farbe, 1), 'Strength': staerke})
    m = b.k('ShaderNodeMixShader', {0: b.r('MINIMUM', f, 1.0)})
    b.l.new(b.k('ShaderNodeBsdfTransparent').outputs[0], m.inputs[1])
    b.l.new(e.outputs[0], m.inputs[2])
    b.l.new(m.outputs[0], b.n['Material Output'].inputs['Surface'])
    k.MATERIAL[name] = b.m
    return b.m


def objekt(bm, stoff, name='feld'):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    me.materials.append(stoff)
    k.sc.collection.objects.link(o)
    o.visible_shadow = False
    LOSE.append(o)
    return o


def waben(zellen, dicke, rand, flaeche, hell=()):
    """zellen: Listen von Eckpunkten. Jede Zelle bekommt eine Flaeche und einen leuchtenden Rahmen."""
    a, c, h = bmesh.new(), bmesh.new(), bmesh.new()
    for i, z in enumerate(zellen):
        m = sum(z, Vector()) / len(z)
        innen = [m + (p - m) * 0.955 for p in z]
        q = [m + (p - m) * (0.955 - dicke) for p in z]
        (h if i in hell else a).faces.new([(h if i in hell else a).verts.new(p) for p in q])
        v0, v1 = [c.verts.new(p) for p in innen], [c.verts.new(p) for p in q]
        for j in range(len(z)):
            c.faces.new((v0[j], v0[(j + 1) % len(z)], v1[(j + 1) % len(z)], v1[j]))
    objekt(a, flaeche)
    objekt(h, scheibe_stoff('feld hell', (0.30, 0.09, 1.0), 0.40, 1.2))
    objekt(c, rand)


def kuppelzellen(r, stufe=4, unten=-0.02):
    """Sechsecke auf einer Kugel: die Gegenflaechen einer fein geteilten Zwanzigflaeche."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=stufe, radius=1.0)
    aus = []
    for v in bm.verts:
        n = v.co.normalized()
        if n.z < unten:
            continue
        u = n.orthogonal().normalized()
        w = n.cross(u)
        z = sorted((f.calc_center_median() for f in v.link_faces), key=lambda p: math.atan2(p.dot(w), p.dot(u)))
        aus.append([p.normalized() * r for p in z])
    bm.free()
    return aus


def wandzellen(ort, winkel, breit, hoch, g, woelbung=0.35):
    """Gewoelbte Wand aus Sechsecken, Blickrichtung winkel."""
    W = lage(ort, winkel)
    aus = []
    for i in range(-20, 21):
        for j in range(-1, 24):
            y, z = i * g * 1.5, (j + (i % 2) * 0.5) * g * 1.732
            if abs(y) > breit / 2 or z > hoch or (abs(y) / (breit / 2)) ** 3 + (z / hoch) ** 3 > 1.05:
                continue
            p = []
            for e in range(6):
                q = math.tau * e / 6
                yy, zz = y + g * math.cos(q), max(0.02, z + g * math.sin(q))
                p.append(W @ Vector((-woelbung * (yy ** 2) / breit * 2 - woelbung * 0.5 * (zz ** 2) / hoch, yy, zz)))
            aus.append(p)
    return aus


def blitz(a, b, dicke=0.09, unruhe=0.16, aeste=2, stoff=None):
    a, b = Vector(a), Vector(b)
    P = [a, b]
    for s in range(5):
        Q = [P[0]]
        for p, q in zip(P, P[1:]):
            l = (q - p).length * unruhe
            Q += [(p + q) / 2 + Vector([R.uniform(-l, l) for _ in range(3)]), q]
        P = Q
    bm_o = zug([(p, dicke, dicke) for p in P], 'licht', seiten=5, schicht='licht')
    bm_o.data.materials[0] = stoff or k.leuchtstoff('blitz', **HELL)
    bm_o.visible_shadow = False
    for _ in range(aeste):
        p = P[R.randrange(6, len(P) - 6)]
        blitz(p, p + Vector([R.uniform(-1, 1) for _ in range(3)]) * (b - a).length * 0.28, dicke * 0.55, unruhe * 1.2, 0, stoff)


def funken(ort, richtung, zahl, weit, stoff, dicke=0.06):
    for _ in range(zahl):
        d = (Vector(richtung) * R.uniform(0.2, 1) + Vector([R.gauss(0, 0.55) for _ in range(3)])).normalized()
        a = Vector(ort) + d * weit * R.uniform(0.05, 0.6)
        o = walze(a, a + d * weit * R.uniform(0.06, 0.3), dicke, 'licht', r2=dicke * 0.2, seiten=5, schicht='licht')
        o.data.materials[0] = stoff
        o.visible_shadow = False


def einschlag(ort, g):
    """Feuerball mit Rauch und Funken wie auf dem Schild-Icon; ort in Metern, g = Breite."""
    q = feld.RAUM
    nah, w, glut = (q['KAMERA'] - Vector(ort)).normalized(), q['wolke'], k.leuchtstoff('glut', (1.0, 0.42, 0.08), 1.9)
    for tiefe, b, hell, dunkel, dichte, saat, kraft in ((0.10, 1.45, (0.50, 0.42, 0.40), (0.16, 0.12, 0.13), 0.60, 21.0, 1.0), (0.20, 1.0, (1.0, 0.66, 0.16), (1.0, 0.20, 0.02), 0.96, 14.0, 1.4), (0.30, 0.46, (1.0, 0.97, 0.80), (1.0, 0.80, 0.35), 0.98, 31.0, 1.5)):
        w(Vector(ort) + nah * tiefe * g - Vector((0, 0, 0.46 * b * g)), b * g, 0.92 * b * g, hell, dunkel, dichte, saat, kraft=kraft, fein=3.4)
    ab = len(k.TEILE)
    funken(ort, nah, 46, g * 1.5, glut, g * 0.012)
    del k.TEILE[ab:]


def lampe(ort, farbe, staerke, r=1.0):
    o = bpy.data.objects.new('Lampe', bpy.data.lights.new('Lampe', 'POINT'))
    o.location, o.data.color, o.data.energy, o.data.shadow_soft_size = ort, farbe, staerke, r
    k.sc.collection.objects.link(o)


def buehne(kamera, ziel, brennweite, farben=(), wrack='platz(58, -10)', panzer=False):
    """Schlachtfeld aufbauen; ohne Panzer bleiben die Staubwolken der Ketten weg."""
    q = feld.anfang(ZIEL, BREITE, PROBEN, kamera, ziel, brennweite, (('w0 = platz(44, 4.2)', f'w0 = {wrack}'),) * (not panzer) + tuple(farben))
    if not panzer:
        feld.ohne('Schlachtfeld', 'wolke(platz(17.5', 'wolke(platz(16.0', 'wolke(platz(10.6')
    else:
        feld.spiele(*feld.PANZER)
    feld.spiele('Boden, Steine', 'Schlachtfeld', 'Kamera, Himmel, Licht')
    feld.anschluss()
    LOSE.clear()
    return q


def aufstellen(groesse, dreh=0.0):
    return feld.stelle([o for o, _, _ in k.TEILE] + LOSE, groesse=groesse, dreh=dreh).matrix_world.copy()


# ---- Geraet --------------------------------------------------------------------------------------------------------
def kettenpanzer(wo, haupt, neben, doppel=True, turm=0.0, stern=True):
    """Schwerer Panzer, 15 lang, 8,6 breit; vorn = +x."""
    q = dict(wo=wo)
    bm_ = [((-7.4, 0, 2.6), 3.2, 0.7), ((-6.9, 0, 2.7), 3.4, 1.25), ((4.6, 0, 2.7), 3.4, 1.25), ((7.3, 0, 2.2), 3.2, 0.55)]
    zug(bm_, haupt, seiten=8, eck=0.25, quer=(0, 1, 0), fase=0.12, **q)
    quader((-1.2, 0, 4.0), (11.6, 7.9, 0.75), haupt, 0.18, **q)
    for v in (1, -1):
        # Kette: Glieder um eine flache Bahn, Laufrollen, Schuerze
        y, L, h = v * 3.65, 5.9, 1.45
        n = 46
        umf = 4 * L + 2 * math.pi * h
        for i in range(n):
            t = umf * i / n
            if t < 2 * L:
                p, w = (-L + t, 2 * h + 0.12), 0
            elif t < 2 * L + math.pi * h:
                a = (t - 2 * L) / h
                p, w = (L + h * math.sin(a), h + 0.12 + h * math.cos(a)), a
            elif t < 4 * L + math.pi * h:
                p, w = (L - (t - 2 * L - math.pi * h), 0.12), 0
            else:
                a = (t - 4 * L - math.pi * h) / h
                p, w = (-L - h * math.sin(a), h + 0.12 - h * math.cos(a)), a
            m = wo @ Matrix.Translation((p[0], y, p[1])) @ Matrix.Rotation(w, 4, 'Y')
            quader((0, 0, 0), (0.5, 1.7, 0.24), 'stahl', 0.05, wo=m)
            quader((0, 0, 0.14 if w or p[1] > 1 else -0.14), (0.18, 1.5, 0.16), 'graphit', 0, wo=m)
        for i in range(6):
            x = -L + 0.3 + i * (2 * L - 0.6) / 5
            walze(wo @ Vector((x, y - 0.6 * v, 1.45)), wo @ Vector((x, y + 0.75 * v, 1.45)), 1.05, 'graphit', seiten=20)
            walze(wo @ Vector((x, y + 0.74 * v, 1.45)), wo @ Vector((x, y + 0.9 * v, 1.45)), 0.72, haupt, seiten=20)
            walze(wo @ Vector((x, y + 0.88 * v, 1.45)), wo @ Vector((x, y + 1.05 * v, 1.45)), 0.26, 'stahl', seiten=8)
        for i in range(5):
            quader((-5.2 + 2.45 * i, y + 0.95 * v, 3.35), (2.3, 0.2, 1.35), haupt if i % 2 else neben, 0.08, wo=wo)
            bolzen([(-5.2 + 2.45 * i + d, y + 1.07 * v, 3.75) for d in (-0.8, 0.8)], 0.11, h=0.12, wo=wo)
        quader((0.0, v * 3.65, 4.15), (12.6, 1.9, 0.3), neben, 0.08, wo=wo)
        for x in (-4.6, -2.2):
            quader((x, v * 3.7, 4.75), (1.9, 1.5, 0.95), 'blech', 0.12, wo=wo)
        kugel((6.9, v * 2.5, 3.15), 0.33, 'glas', 12, 8, wo=wo)
        drehteil([(0.42, -0.35), (0.46, 0.2), (0.36, 0.2)], 'stahl', wo=wo @ lage((6.7, v * 2.5, 3.15), 0, 90), seiten=14)
        walze(wo @ Vector((-7.2, v * 1.5, 3.1)), wo @ Vector((-8.1, v * 1.5, 3.3)), 0.32, 'graphit', seiten=12)
    for i in range(7):
        quader((-6.4 + 0.42 * i, 0, 4.45), (0.2, 4.6, 0.16), 'graphit', 0.03, **q)
    for i in range(5):                        # Ersatzglieder am Bug
        quader((5.95, -1.7 + 0.85 * i, 3.35), (0.95, 0.72, 0.26), 'stahl', 0.05, wo=wo)
    T = wo @ lage((-0.6, 0, 4.35), turm)
    drehteil([(2.7, 0), (2.7, 0.35)], 'graphit', wo=T, seiten=28)
    S = [((-3.2, 0, 1.25), 1.9, 0.75), ((-2.6, 0, 1.3), 2.55, 0.98), ((1.0, 0, 1.3), 2.65, 1.0), ((2.7, 0, 1.15), 1.75, 0.72)]
    zug(S, haupt, seiten=8, eck=0.5, quer=(0, 1, 0), fase=0.12, wo=T)
    for v in (1, -1):
        for i in range(4):
            quader((-1.9 + 1.15 * i, v * 2.68, 1.3), (1.0, 0.36, 1.1), neben, 0.1, wo=T)
        if stern:
            quader((-0.2, v * 1.2, 2.28), (1.5, 0.5, 0.06), 'team' if haupt == 'weiss' else 'gelb', 0, wo=T)
    quader((-3.6, 0, 1.3), (1.3, 3.9, 1.1), 'blech', 0.15, wo=T)
    for i in range(6):
        walze(T @ Vector((-4.3, -1.8 + 0.72 * i, 0.9)), T @ Vector((-4.3, -1.8 + 0.72 * i, 1.8)), 0.05, 'stahl', seiten=5)
    drehteil([(0.85, 2.2), (0.85, 2.65), (0.7, 2.8), (0, 2.8)], haupt, wo=T @ lage((-0.7, 1.05, 0)), seiten=18)
    drehteil([(0.6, 2.2), (0.6, 2.55), (0, 2.6)], neben, wo=T @ lage((-0.4, -1.2, 0)), seiten=16)
    walze(T @ Vector((-0.4, 1.05, 3.1)), T @ Vector((1.9, 1.05, 3.15)), 0.1, 'graphit', seiten=8)
    quader((-0.6, 1.05, 3.1), (1.1, 0.3, 0.36), 'graphit', 0.05, wo=T)
    walze(T @ Vector((-2.8, -1.6, 2.1)), T @ Vector((-3.3, -1.7, 6.6)), 0.045, 'graphit', r2=0.02, seiten=5)
    quader((2.75, 0, 1.2), (0.9, 2.9 if doppel else 1.6, 1.15), neben, 0.2, wo=T)
    for y in ((0.72, -0.72) if doppel else (0,)):
        r_ = 0.3 if doppel else 0.36
        walze(T @ Vector((3.0, y, 1.25)), T @ Vector((9.6, y, 1.4)), r_, haupt, r2=r_ * 0.85, seiten=16)
        walze(T @ Vector((5.4, y, 1.3)), T @ Vector((6.6, y, 1.33)), r_ * 1.4, neben, seiten=16)
        walze(T @ Vector((9.2, y, 1.39)), T @ Vector((10.2, y, 1.41)), r_ * 1.35, 'graphit', seiten=16)
        walze(T @ Vector((10.18, y, 1.41)), T @ Vector((10.22, y, 1.41)), r_ * 0.8, 'schwarz', seiten=16)
    return T


def geschuetz(wo, kopf='sand'):
    """Feste Stellung: Betonsockel, Drehkranz, Zwillingsgeschuetz, Radar."""
    drehteil([(6.4, 0), (6.4, 0.8), (5.7, 1.4), (0, 1.4)], 'beton', wo=wo, seiten=8, fase=0.12)
    for i in range(22):
        a = i * 360 / 22
        for e in range(3):
            m = wo @ lage(dreh=a + e * 8) @ lage((7.4, 0, 0.35 + 0.62 * e), 90)
            kugel((0, 0, 0), 1.0, 'sand', 12, 8, wo=m @ Matrix.Diagonal((1.05, 0.55, 0.36, 1)))
    drehteil([(3.9, 1.4), (3.9, 2.0), (3.3, 2.3), (2.6, 3.4), (2.6, 3.8), (0, 3.8)], 'stahl', wo=wo, seiten=28)
    bolzen([(3.6 * math.cos(q), 3.6 * math.sin(q), 2.15) for q in (math.tau * i / 16 for i in range(16))], 0.2, wo=wo)
    T = wo @ lage((0, 0, 3.8), -14)
    quader((-0.4, 0, 1.6), (4.6, 3.2, 2.6), kopf, 0.35, wo=T)
    quader((-3.2, 0, 1.7), (1.3, 2.6, 1.9), 'blech', 0.2, wo=T)
    for v in (1, -1):
        quader((0, v * 2.3, 1.7), (3.4, 1.2, 1.7), 'blech', 0.2, wo=T)
        for e in (-0.32, 0.32):
            walze(T @ Vector((1.6, v * 2.3, 1.8 + e)), T @ Vector((8.4, v * 2.3, 2.9 + e)), 0.21, 'graphit', seiten=12)
            walze(T @ Vector((7.6, v * 2.3, 2.77 + e)), T @ Vector((8.7, v * 2.3, 2.95 + e)), 0.32, 'stahl', seiten=12)
        schlauch([T @ Vector(p) for p in ((-0.8, v * 2.9, 1.4), (-1.6, v * 3.2, 0.4), (-1.0, v * 2.6, -0.6), (0, v * 1.8, -1.2))], 0.2, 'schwarz')
    quader((2.0, 0, 2.0), (0.3, 1.8, 0.9), 'glas', 0.06, wo=T)
    walze(T @ Vector((-1.8, 0, 2.8)), T @ Vector((-1.8, 0, 4.4)), 0.2, 'stahl', seiten=8)
    drehteil([(0.2, 0), (1.3, 0.4), (2.0, 1.1), (1.9, 1.15), (1.2, 0.55), (0.1, 0.2)], 'blech', wo=T @ lage((-1.6, 0, 4.5), 20, 75), seiten=22)
    return T


def kondensator(wo, h=9.0, r=2.3):
    drehteil([(r * 1.25, 0), (r * 1.25, 0.7), (r * 1.05, 1.0), (0, 1.0)], 'graphit', wo=wo, seiten=32)
    bolzen([(r * 1.14 * math.cos(q), r * 1.14 * math.sin(q), 0.9) for q in (math.tau * i / 10 for i in range(10))], 0.17, wo=wo)
    drehteil([(r, 1.0), (r, h * 0.30), (r * 0.9, h * 0.32), (r * 0.9, h * 0.36), (r, h * 0.38), (r, h * 0.42)], 'weiss', wo=wo, seiten=36)
    drehteil([(r * 0.8, h * 0.42), (r * 0.8, h * 0.72)], 'plasma', wo=wo, seiten=30)
    for i in range(6):
        a = i * 60
        zug([(tuple(Vector((r * 0.95, 0, h * 0.40))), 0.32, 0.22), (tuple(Vector((r * 0.95, 0, h * 0.74))), 0.32, 0.22)], 'stahl', seiten=8, eck=0.4, quer=(0, 1, 0), wo=wo @ lage(dreh=a))
    for z in (0.50, 0.57, 0.64):
        reifen(r * 0.86, 0.13, 'kupfer', wo=wo @ lage((0, 0, h * z)), seiten=36)
    drehteil([(r, h * 0.72), (r, h * 0.86), (r * 0.75, h * 0.93), (r * 0.4, h * 0.94), (r * 0.4, h * 1.0), (r * 0.55, h * 1.01), (r * 0.55, h * 1.06), (0, h * 1.07)], 'weiss', wo=wo, seiten=36)
    drehteil([(r * 1.012, h * 0.76), (r * 1.012, h * 0.80)], 'team', wo=wo, seiten=36, zu=False)
    drehteil([(r * 1.012, h * 0.18), (r * 1.012, h * 0.25)], 'gelb+warn', wo=wo, seiten=36, zu=False)
    kugel((0, 0, h * 1.10), r * 0.24, 'licht', 14, 8, wo=wo, schicht='licht')


def halle(wo, b=12, t=9, h=6, art='rot'):
    quader((0, 0, h / 2), (t, b, h), 'beton', 0.25, wo=wo)
    quader((0, 0, h + 0.25), (t + 0.8, b + 0.8, 0.6), art, 0.12, wo=wo)
    quader((t / 2, 0, h * 0.36), (0.3, b * 0.42, h * 0.7), 'graphit', 0.05, wo=wo)
    for i in range(3):
        quader((-t * 0.25 + t * 0.25 * i, b * 0.2, h + 1.0), (1.5, 2.2, 1.2), 'blech', 0.12, wo=wo)
    for v in (1, -1):
        quader((t / 2 + 0.05, v * b * 0.36, h * 0.62), (0.15, 1.7, 1.1), 'glas', 0, wo=wo)
    walze(wo @ Vector((-t * 0.3, -b * 0.3, h)), wo @ Vector((-t * 0.3, -b * 0.3, h + 6)), 0.7, 'blech', seiten=14)


def drahtbild(teile_ab):
    """Alles, was seit teile_ab dazukam, bekommt ein leuchtendes Gitter wie im Scan."""
    for o, _, _ in list(k.TEILE[teile_ab:]):
        c = o.copy()
        c.data = o.data.copy()
        c.data.materials.clear()
        c.data.materials.append(k.leuchtstoff('gitter', VIOLETT, 1.2))
        k.sc.collection.objects.link(c)
        d = c.modifiers.new('Kanten', 'DECIMATE')          # nur echte Kanten, keine Rundungsnetze
        d.decimate_type, d.angle_limit = 'DISSOLVE', math.radians(35)
        m = c.modifiers.new('Draht', 'WIREFRAME')
        m.thickness, m.offset, m.use_even_offset = 0.10, 1.0, False
        LOSE.append(c)
        c.visible_shadow = False


# ---- Szenen --------------------------------------------------------------------------------------------------------
def rand():
    return k.leuchtstoff('rahmen', VIOLETT, 1.25)


SPERREN_WEG = ('(33, 5.6, 1.1), (34, 11.4, 1.1), (40, -8.6, 1.1)', '(26, 13.0, 1.1), (27, -14.0, 1.1), (23, 10.5, 1.0)')


def reaktor():
    buehne((25.5, -27.5, 9.2), (0.6, 0.6, 6.0), 50, (('(-Vector((6.0, 5.0, 5.4)))', '(-Vector((6.5, -3.0, 5.4)))'), SPERREN_WEG, ('ruine(platz(62, 11.5)', 'ruine(platz(78, 21)')), 'platz(74, -16)')
    kraftwerk.basis()
    kraftwerk.fusionsring()
    for i, t in enumerate(kraftwerk.TUERME):
        kraftwerk.turm(*t, i)
    kraftwerk.ausruestung()
    aufstellen(0.42)
    lampe((1.5, -4.6, 9.0), (0.30, 0.06, 1.0), 900, 0.8)
    for x, y, h in ((-4.2, 6.9, 13.6), (4.7, 8.2, 10.3)):          # Dampf ueber den Kuehltuermen
        feld.RAUM['wolke'](Vector((x, y, h)), 7.5, 9.0, (0.86, 0.87, 0.90), (0.55, 0.56, 0.62), 0.62, 3.0 + x, 'saeule', 1.0, 2.6)


def zentralen():
    buehne((36, 31, 9.4), (-0.8, 0.6, 5.2), 53, (SPERREN_WEG, ('ruine(platz(62, 11.5)', 'ruine(platz(84, 26)'), ('ruine(platz(70, 24)', 'ruine(platz(92, 40)')), 'platz(82, -20)')
    zentrale.basis()
    zentrale.halle()
    zentrale.turm()
    zentrale.schuessel()
    zentrale.ausruestung()
    zentrale.tor()
    aufstellen(0.26)
    lampe((5.5, 2.0, 7.5), (0.30, 0.06, 1.0), 500, 0.8)


WEITE_RUINEN = (('ruine(platz(62, 11.5)', 'ruine(platz(84, 26)'), ('ruine(platz(70, 24)', 'ruine(platz(92, 40)'))


def kasernen():
    """Blick aufs offene Tor; ein Trupp Cyborgs laeuft heraus."""
    buehne((31, -28, 8.4), (0.2, -0.6, 2.9), 57, (SPERREN_WEG, *WEITE_RUINEN), 'platz(82, -20)')
    kaserne.basis()
    kaserne.halle()
    kaserne.kammern()
    kaserne.uebungsplatz()
    kaserne.heilstation()
    kaserne.unterkuenfte()
    kaserne.ausruestung()
    for x, y in ((22, -2.6), (22, 2.6), (29, -2.6), (29, 2.6), (36, 0)):
        kaserne.cyborg(lage((x, y, 0.4), -6), 'graphit', 1.25, 0.4)
    aufstellen(0.27)
    lampe((4.6, 0, 2.0), (0.30, 0.06, 1.0), 260, 0.5)


def fabrik():
    """Offene Halle, ein schwerer Panzer faehrt heraus, die Roboterarme arbeiten daneben."""
    buehne((43, 15, 9.4), (0.4, -0.9, 4.2), 49, (SPERREN_WEG, *WEITE_RUINEN), 'platz(82, -20)')
    waffenfabrik.basis()
    waffenfabrik.halle()
    waffenfabrik.werk()
    waffenfabrik.armsockel()
    waffenfabrik.arme()
    waffenfabrik.ausruestung()
    kettenpanzer(lage((32, waffenfabrik.YM, 0.4), 0) @ Matrix.Scale(1.7, 4), 'sand', 'blech', False, 6)
    aufstellen(0.25)
    lampe((-1.0, waffenfabrik.YM * 0.25, 4.6), (0.55, 0.45, 1.0), 900, 0.8)
    lampe((8.0, 1.8, 2.4), (1.0, 0.75, 0.45), 120, 0.2)


def werft():
    """Titanwerft: offene Halle mit Portalkran, daneben der gluehende Hochofen; ein schwerer Panzer faehrt heraus."""
    buehne((44, 24, 13.5), (-0.2, -1.2, 5.3), 48, (SPERREN_WEG, *WEITE_RUINEN), 'platz(82, -20)')
    schwerfabrik.basis()
    schwerfabrik.halle()
    schwerfabrik.hochofen()
    schwerfabrik.gusswerk()
    waffenfabrik.armsockel()
    schwerfabrik.kran()
    kettenpanzer(lage((33, schwerfabrik.YM, 0.4), 0) @ Matrix.Scale(1.8, 4), 'sand', 'blech', True, 6)
    aufstellen(0.25)
    lampe((-2.0, schwerfabrik.YM * 0.25, 5.0), (0.55, 0.45, 1.0), 1100, 0.8)
    lampe((-4.6, 6.6, 3.6), (0.34, 0.08, 1.0), 420, 0.4)
    lampe((8.0, 1.8, 2.4), (1.0, 0.75, 0.45), 120, 0.2)


def duesenjaeger(W, haupt='hell', neben='graphit'):
    """Tarnkappenjaeger, Nase nach +x, etwa 36 lang; steht auf z = 0."""
    zug([((-14, 0, 4.0), 2.6, 1.2), ((-6, 0, 4.2), 3.4, 1.7), ((4, 0, 4.2), 2.9, 1.8), ((11, 0, 4.0), 1.7, 1.2), ((19, 0, 3.6), 0.15, 0.12)], haupt, seiten=8, eck=0.7, quer=(0, 1, 0), wo=W)
    zug([((3.0, 0, 5.4), 0.7, 0.4), ((6.0, 0, 6.2), 1.05, 0.9), ((9.0, 0, 5.7), 0.9, 0.7), ((12.4, 0, 4.7), 0.2, 0.2)], 'glas', seiten=10, quer=(0, 1, 0), wo=W)
    def platte(P, z0, z1, art):
        bm = bmesh.new()
        u, o = ([bm.verts.new((x, y, z)) for x, y in P] for z in (z0, z1))
        bm.faces.new(u)
        bm.faces.new(o)
        for i in range(len(P)):
            j = (i + 1) % len(P)
            bm.faces.new((u[i], u[j], o[j], o[i]))
        bm.transform(W)
        k.teil(bm, art, fase=0.06)
    for v in (1, -1):
        platte([(5, v * 2.4), (-6.5, v * 13.4), (-9.5, v * 13.4), (-10, v * 2.4)], 3.9, 4.3, haupt)
        platte([(-1.0, v * 8.4), (-6.5, v * 13.4), (-9.5, v * 13.4), (-9.6, v * 8.4)], 3.88, 4.34, 'team')
        platte([(-11, v * 2.2), (-15.4, v * 7.6), (-18, v * 7.6), (-16.6, v * 2.2)], 3.9, 4.2, haupt)
        zug([((-10.0, v * 2.3, 4.8), 2.6, 0.22), ((-12.6, v * 3.9, 8.0), 1.9, 0.18), ((-14.6, v * 5.2, 10.6), 1.0, 0.12)], neben, seiten=6, eck=0.6, quer=(1, 0, 0), wo=W)
        quader((3.2, v * 3.1, 3.7), (5.0, 1.5, 2.1), neben, 0.25, wo=W)
        walze(W @ Vector((-14, v * 1.4, 4.0)), W @ Vector((-17, v * 1.4, 4.0)), 1.25, 'graphit', 0.95, 14)
        kugel((-16.6, v * 1.4, 4.0), 0.85, 'licht', 12, 8, wo=W, schicht='licht')
        walze(W @ Vector((-4, v * 2.6, 3.4)), W @ Vector((-4, v * 2.8, 0.9)), 0.28, 'stahl', seiten=6)
        walze(W @ Vector((-4, v * 2.4, 0.9)), W @ Vector((-4, v * 3.2, 0.9)), 0.9, 'schwarz', seiten=14)
    walze(W @ Vector((10, 0, 3.4)), W @ Vector((10.3, 0, 0.8)), 0.24, 'stahl', seiten=6)
    walze(W @ Vector((10.3, -0.35, 0.8)), W @ Vector((10.3, 0.35, 0.8)), 0.8, 'schwarz', seiten=14)


def lager():
    """Blick ueber den Landeplatz auf Halle, Kran und Containerhof."""
    buehne((31, -29, 12.0), (0.2, -0.6, 2.7), 55, (SPERREN_WEG, *WEITE_RUINEN), 'platz(82, -20)')
    nachschub.basis()
    nachschub.halle()
    nachschub.hof()
    nachschub.kran()
    nachschub.last()
    nachschub.band()
    nachschub.ausruestung()
    for i, art in enumerate(('team', 'weiss')):               # frisch abgesetzte Ladung
        nachschub.container(16 + i * 9, -19 + i * 7, 0.55, art, 14 - 40 * i, 9.0)
    aufstellen(0.27)
    lampe((5.0, -4.0, 5.0), (0.30, 0.06, 1.0), 260, 1.2)


def flughafen():
    """Zwei Jaeger rollen vor den Hangars, dahinter der Kontrollturm."""
    buehne((27, -26, 8.6), (-1.6, -1.4, 3.9), 53, (SPERREN_WEG, *WEITE_RUINEN), 'platz(82, -20)')
    flugplatz.bahnen()
    flugplatz.hangars()
    flugplatz.turm()
    flugplatz.ausruestung()
    G = Matrix.Scale(1.45, 4)                                 # etwas groesser als im Spiel, damit man sie auf dem Knopf erkennt
    duesenjaeger(lage((26, flugplatz.BAHN[0] - 2, 0.4), -14) @ G)
    duesenjaeger(lage((-26, flugplatz.BAHN[1] - 2, 0.4), -6) @ G)
    duesenjaeger(lage((9.5, 32, 0.4), -90) @ Matrix.Scale(1.15, 4))
    aufstellen(0.17)
    for W, *_ in flugplatz.HANGARS:
        p = (W @ Vector((-10, 0, 9))) * 0.17
        lampe(tuple(p), (0.40, 0.16, 1.0), 220, 0.5)


def pose(drehungen):
    """Teile an Knochen bewegen; drehungen = {Knochen: Matrix um seinen Ort}, Kinder gehen mit."""
    fertig = {'ROOTTRANSFORM': Matrix()}
    for n, (e, o) in k.KNOCHEN.items():
        fertig[n] = fertig[e] @ Matrix.Translation(o) @ drehungen.get(n, Matrix()) @ Matrix.Translation(-o)
    for o, kn, _ in k.TEILE:
        o.matrix_world = fertig[kn]
    return fertig


def dreh(achse, grad):
    return Matrix.Rotation(math.radians(grad), 4, achse)


def strategie():
    """Kommandobunker mit Lichtglobus, vorn das ausgefahrene Geschuetz, links das offene Radar."""
    buehne((31, -29, 11.6), (0.0, -0.6, 3.9), 60, (SPERREN_WEG, *WEITE_RUINEN), 'platz(82, -20)')
    z = strategiezentrum
    for f in (z.basis, z.bunker, z.fluegel, z.eingang, z.schacht, z.radarturm, z.umfeld, z.radarkopf, z.geschuetz_offen):
        f()
    pose(dict(TURRET01=dreh('Z', -62), TURRETEL=dreh('Y', -34), KOPF=dreh('Z', 20)))
    aufstellen(0.235)
    lampe((3.5, 3.6, 9.6), (0.30, 0.06, 1.0), 420, 1.6)


def farm():
    """Reihen gluehender Serverschraenke, vorn Wandler und Umspanner."""
    buehne((30, -30, 13.6), (0.2, 0.0, 2.7), 60, (SPERREN_WEG, *WEITE_RUINEN), 'platz(82, -20)')
    serverfarm.baue(neu=False)
    aufstellen(0.375)
    for x, y in ((3.5, 2.0), (3.5, 6.0)):                     # Schein zwischen den Reihen
        lampe((x, y, 2.6), (0.30, 0.06, 1.0), 160, 0.8)
    lampe((-6.2, -6.2, 4.4), (0.34, 0.08, 1.0), 160, 0.5)


def generator():
    """Die Knospe steht offen, der Kreisel laeuft."""
    buehne((31, -29, 13.0), (0.6, -0.6, 4.2), 62, (SPERREN_WEG, *WEITE_RUINEN), 'platz(82, -20)')
    kuppelgenerator.baue(neu=False)
    kuppelgenerator.knospe()
    pose(dict(RING01=Matrix.Rotation(math.radians(35), 4, (0.6, 0.8, 0)), RING02=dreh('Z', 55), RING03=dreh('X', 40)))
    W = aufstellen(0.235)
    m = W @ (kuppelgenerator.MITTE + Vector((0, 0, kuppelgenerator.KERN)))
    for i in range(9):                                        # Blitze vom Kern zu den Blattspitzen
        a = math.radians(i * 45 + 8)
        blitz(m, m + Vector((6.6 * math.cos(a), 6.6 * math.sin(a), R.uniform(-1.6, 0.6))), 0.035, 0.22, 2)
    lampe(tuple(m), (0.30, 0.06, 1.0), 900, 1.1)


def railgunturm():
    """Der Turm schiesst: ein lila Strahl quer durchs Bild."""
    buehne((11.0, -10.2, 3.2), (1.7, 1.0, 1.9), 62)
    tuerme.railgun(neu=False)
    F = pose(dict(TURRET01=dreh('Z', 6), TURRETEL=dreh('Y', -5)))
    W = aufstellen(0.19, 0)
    a, b = (W @ F['WEAPONA01'] @ Vector((x, 0, 13.0)) for x in (23.2, 190))
    for r, s in ((0.035, 'licht'),):
        walze(a, b, r, s, seiten=10, schicht='licht')
    n = (b - a).normalized()
    for i in range(7):                                        # Blitze um die Muendung
        p = a + n * R.uniform(0.0, 0.5)
        blitz(p, p + n * R.uniform(0.5, 1.6) + Vector((0, R.uniform(-0.5, 0.5), R.uniform(-0.5, 0.5))), 0.018, 0.2, 2)
    kugel(tuple(a), 0.16, 'licht', 14, 8, schicht='licht')
    lampe(tuple(a + n * 0.4), (0.30, 0.06, 1.0), 420, 0.3)


def phalanxturm():
    """Der Turm holt ein Flugzeug vom Himmel."""
    buehne((10.4, -9.6, 1.8), (1.2, 1.4, 3.1), 50)
    tuerme.phalanx(neu=False)
    F = pose(dict(TURRET01=dreh('Z', 30), TURRETEL=dreh('Y', -30)))
    W = aufstellen(0.165, 0)
    a = W @ F['WEAPONA01'] @ Vector((14.2, 0, 14.6))
    n = ((W @ F['WEAPONA01'] @ Vector((34.2, 0, 14.6))) - a).normalized()
    for v in (-0.05, 0.05):
        walze(a + Vector((0, v, 0)), a + n * 3.3 + Vector((0, v * 0.3, 0)), 0.028, 'licht', seiten=8, schicht='licht')
    kugel(tuple(a), 0.12, 'licht', 12, 8, schicht='licht')
    ziel = a + n * 3.3
    ab = len(k.TEILE)
    duesenjaeger(Matrix(), 'oliv', 'graphit')                 # in voller Groesse bauen, sonst blaehen sich die gebrochenen Kanten auf
    for o, _, _ in k.TEILE[ab:]:
        o.matrix_world = Matrix.Translation(ziel - Vector((0, 0, 0.2))) @ dreh('Z', 28) @ dreh('Y', 10) @ dreh('X', 42) @ Matrix.Scale(0.085, 4)
    einschlag(tuple(ziel), 0.8)
    lampe(tuple(a + n * 0.3), (0.30, 0.06, 1.0), 200, 0.3)


def aegis():
    buehne((40, 30, 8.6), (0, 0, 5.2), 58, (('ruine(platz(62, 11.5)', 'ruine(platz(86, 19)'), ('ruine(platz(70, 24)', 'ruine(platz(78, 31)')), 'platz(82, 9)')
    schildkuppel.plattform()
    for i in range(6):
        schildkuppel.fluegel(60 * i)
    schildkuppel.kern()
    schildkuppel.ausruestung()
    kettenpanzer(lage((41, 2, 0), 50), 'sand', 'blech', False, 8)
    kettenpanzer(lage((18, 40, 0), 22), 'sand', 'blech', False, 14)
    kettenpanzer(lage((-20, 44, 0), 60), 'sand', 'blech', False, -10)
    z = kuppelzellen(66, 4)
    t = Vector((52, 20, 40)).normalized()
    waben(z, 0.05, rand(), scheibe_stoff('feld', (0.15, 0.02, 1.0), 0.075, 1.0), {i for i, p in enumerate(z) if (p[0].normalized() - t).length < 0.21})
    W = aufstellen(0.2)
    einschlag(W @ (t * 67), 3.6)
    lampe((3.5, 2.5, 7.5), (0.30, 0.06, 1.0), 700, 0.8)


def kuppel():
    """Bauknopf der Schildkuppel: das Gebaeude aus der Naehe, mit Spuren vom Einsatz."""
    buehne((31, 23, 8.2), (0, 0, 6.6), 52, (('ruine(platz(62, 11.5)', 'ruine(platz(74, 17)'), ('ruine(platz(70, 24)', 'ruine(platz(84, 33)')), 'platz(70, -11)')
    schildkuppel.plattform()
    for i in range(6):
        schildkuppel.fluegel(60 * i)
    schildkuppel.kern()
    schildkuppel.ausruestung()
    aufstellen(0.42)
    lampe((0, 0, 10.5), (0.30, 0.06, 1.0), 900, 0.8)


def kondensatoren():
    buehne((16.6, 4.6, 5.2), (-1.7, 0, 2.55), 58)
    for i, (x, y) in enumerate(((0, 0), (-5.5, 6.6), (-5.0, -6.8), (-12, 0.5))):
        kondensator(lage((x, y, 1.0)))
        schlauch([(x + 2.6, y, 1.8), (x + 4.6, y + 0.5, 1.5), (x + 5.2, y + 3.0, 1.25), (x + 5.0, y + 7, 1.25)], 0.35, 'schwarz')
        schlauch([(x + 2.4, y - 1, 1.8), (x + 5.4, y - 1.4, 1.4), (x + 6.4, y - 4.0, 1.25), (x + 6.0, y - 9, 1.25)], 0.28, 'kupfer')
    quader((-4, 0, 0.5), (26, 25, 1.0), 'graphit', 0.3)
    for i in range(6):
        quader((8.6, -10.4 + i * 4.2, 0.62), (0.9, 4.0, 1.05), 'gelb+warn' if i % 2 else 'hell', 0.1)
    for a, b in (((0, 0, 11), (-5.5, 6.6, 11)), ((0, 0, 11), (-5.0, -6.8, 11)), ((-5.5, 6.6, 11), (-12, 0.5, 11)), ((-5.0, -6.8, 11), (-12, 0.5, 11))):
        blitz(a, b, 0.13, 0.2, 2)
        blitz(a, b, 0.07, 0.3, 1)
    aufstellen(0.42)
    lampe((-1.3, 0, 5.9), (0.30, 0.06, 1.0), 420, 0.6)


def verstaerkung():
    """Der Panzer des Schild-Icons von der anderen Seite, mit zweiter Wabenwand und mehreren Einschlaegen."""
    q = buehne((11.6, -11.6, 2.9), (2.8, -0.6, 1.85), 55, (('(-Vector((6.0, 5.0, 5.4)))', '(-Vector((6.5, -4.6, 5.4)))'), ('TREFFER = (3.5, 0.56 * hoch_w)', 'TREFFER = (-2.6, 0.60 * hoch_w)')), panzer=True)
    feld.spiele('Schildwand')
    for o in list(q['SCHILD']):                      # zweite Wand davor, um eine halbe Wabe versetzt; nur Rahmen, damit der Panzer sichtbar bleibt
        if not o.name.startswith('Rand'):
            continue
        c = o.copy()
        k.sc.collection.objects.link(c)
        c.matrix_world = Matrix.Rotation(math.radians(-5), 4, 'Z') @ Matrix.Diagonal((1.17, 1.17, 1.10, 1)) @ o.matrix_world
        c.visible_shadow = False
    for x, h, g in ((-2.6, 0.60, 1.7), (0.4, 0.80, 0.8), (-5.0, 0.26, 0.8)):
        einschlag(q['wand'](x, h * q['hoch_w']) * 1.17, g)


def virus():
    """Gegnerischer Kampfpanzer: Blitze schlagen ein, Schaltkreise kriechen ueber die Platten."""
    gruen = (("SAND = lack('Sand', (0.50, 0.375, 0.200), tarn=TARN)", "SAND = lack('Sand', (0.105, 0.125, 0.058), tarn=(0.045, 0.052, 0.030))"),
             ("SAND2 = lack('Sand dunkler', (0.40, 0.30, 0.160), tarn=(0.125, 0.10, 0.055))", "SAND2 = lack('Sand dunkler', (0.080, 0.095, 0.045), tarn=(0.036, 0.042, 0.024))"),
             ("WEISS = lack('Weiss', (0.80, 0.78, 0.72)", "WEISS = lack('Weiss', (0.50, 0.045, 0.025)"))
    q = buehne((12.6, 7.2, 2.5), (2.2, 0.3, 1.95), 60, gruen, panzer=True)
    szene, tiefe = q['sc'], bpy.context.evaluated_depsgraph_get()
    kam = q['KAMERA']
    def treffer(x, y):
        """Punkt auf dem Panzer senkrecht unter (x, y)."""
        ok, p, n, _, o, _ = szene.ray_cast(tiefe, Vector((x, y, 6)), Vector((0, 0, -1)))
        return p, n
    for x, y, ox, oy in ((2.9, 0.75, 1.4, 1.2), (-0.2, 0.6, 0.6, 0.2), (0.9, -0.5, 0.1, -0.9), (3.4, -0.4, 2.2, -1.2), (-1.7, 0.9, -1.0, 1.4), (1.7, 1.5, 1.7, 2.0)):
        p, _ = treffer(x, y)
        blitz((ox, oy, 7.6), p, 0.021, 0.17, 4)
        glanz = kugel(tuple(p), 0.05, 'licht', 12, 8, schicht='licht')
        glanz.data.materials[0] = k.leuchtstoff('kern', (0.60, 0.45, 1.0), 2.5)
        lampe(tuple(p + Vector((0.15, 0.15, 0.35))), (0.26, 0.05, 1.0), 45, 0.1)
    # Schaltkreise: Leiterbahnen im rechten Winkel, von der Kamera auf die Oberflaeche geworfen
    rechts, hoch = q['RECHTS'], q['RECHTS'].cross(q['BLICK']).normalized()
    for _ in range(300):
        a = Vector((0.8, 0.6, 1.5)) + rechts * R.uniform(-3.0, 3.4) + hoch * R.uniform(-0.75, 1.2)
        P, d = [], R.choice(((1, 0), (0, 1), (-1, 0), (0, -1)))
        for _ in range(R.randrange(8, 30)):
            ok, p, n, _, o, _ = szene.ray_cast(tiefe, kam, (a - kam).normalized())
            if not ok or o.name.startswith(('Boden', 'Stein', 'Wolke', 'Sack', 'Brocken', 'Gras', 'Ruine')) or (P and (p - P[-1]).length > 0.16):
                break
            P.append(p + (kam - p).normalized() * 0.012)
            if R.random() < 0.22:
                d = R.choice(((d[1], d[0]), (-d[1], -d[0])))
            a = a + (rechts * d[0] + hoch * d[1]) * 0.065
        if len(P) > 4:
            zug([(p, 0.011, 0.011) for p in P], 'licht', seiten=4, schicht='licht')
            kugel(tuple(P[-1]), 0.030, 'licht', 8, 6, schicht='licht')
    lampe((1.0, 0.6, 5.2), (0.28, 0.06, 1.0), 700, 0.6)


def scan():
    buehne((41, 25, 21.5), (0, 0, 3.0), 60, (('ruine(platz(62, 11.5)', 'ruine(platz(84, 13)'),), 'platz(80, -4)')
    ab = len(k.TEILE)
    halle(lage((0, 0, 0), 8), 15, 11, 7)
    halle(lage((-16, 19, 0), -12), 11, 9, 5, 'oliv')
    halle(lage((-20, -17, 0), 20), 12, 10, 6)
    kettenpanzer(lage((15, 12, 0), 30), 'oliv', 'rot', True, 0)
    kettenpanzer(lage((17, -9, 0), -20), 'oliv', 'rot', True, 20)
    geschuetz(lage((10, -24, 0), -30), 'oliv')
    drahtbild(ab)
    for r in (10, 19, 28, 34):
        reifen(r, 0.11 if r < 34 else 0.26, 'licht', wo=lage((0, 0, 0.25)), seiten=96, rund=6, schicht='licht').data.materials[0] = rand()
    # Strahl vom Satelliten: Kegel aus Licht
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=64, radius1=34, radius2=1.2, depth=110, matrix=Matrix.Translation((0, 0, 55)))
    objekt(bm, scheibe_stoff('strahl', (0.19, 0.03, 1.0), 0.05, 1.0, 0.2))
    for i in range(16):
        a = i * 22.5
        p = Vector((34 * math.cos(math.radians(a)), 34 * math.sin(math.radians(a)), 0.3))
        walze(p, p.lerp(Vector((0, 0, 110)), 0.95), 0.06, 'licht', seiten=4, schicht='licht').data.materials[0] = rand()
    W = lage(dreh=-38)                # umlaufender Zeiger am Boden
    bm = bmesh.new()
    v = [bm.verts.new(W @ Vector(p)) for p in [(0, 0, 0.35)] + [(34 * math.cos(math.radians(q)), 34 * math.sin(math.radians(q)), 0.35) for q in range(0, 41, 4)]]
    bm.faces.new(v)
    objekt(bm, scheibe_stoff('zeiger', (0.22, 0.04, 1.0), 0.24, 1.2))
    aufstellen(0.42)
    lampe((0, 0, 11), (0.30, 0.06, 1.0), 2200, 1.5)


def turm():
    """Gegnerische Stellung, von Mercers Leuchtringen eingeschlossen."""
    buehne((11.6, 9.4, 2.7), (0.35, 0.0, 2.15), 62)
    T = geschuetz(Matrix(), 'oliv')
    M = T @ Vector((0.6, 0, 1.6))
    for i, (r, n) in enumerate(((6.4, 20), (7.3, -26))):
        W = Matrix.Translation(M) @ lage(dreh=30 * i, neig=n)
        reifen(r, 0.045, 'licht', wo=W, seiten=72, rund=6, schicht='licht')
        for e in range(24):
            quader((r, 0, 0), (0.16, 0.7 if e % 3 else 1.2, 0.20), 'licht', 0, wo=W @ lage(dreh=e * 15), schicht='licht')
    for i in range(9):
        a = math.radians(i * 40 + R.uniform(-12, 12))
        blitz(M + Vector((6.4 * math.cos(a), 6.4 * math.sin(a), R.uniform(-1.8, 2.2))), M + Vector((R.uniform(-1.8, 2.4), R.uniform(-1.8, 1.8), R.uniform(-1, 1.4))), 0.030, 0.17, 2)
    aufstellen(0.42, 14)
    lampe((2.6, 1.8, 3.6), (0.26, 0.05, 1.0), 170, 0.5)


# ---- Fahrzeuge (11 Bauweiten = 1 m, darum kleine Groessen) -----------------------------------------------------
def kettenstoff():
    """Die Kettentextur des Spiels mit Tiefe."""
    fahrwerk.eigene_bilder(os.path.dirname(os.path.abspath(ZIEL)))
    m = bpy.data.materials.new('kettenbild')
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b, t, h = n['Principled BSDF'], n.new('ShaderNodeTexImage'), n.new('ShaderNodeBump')
    t.image = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(ZIEL)), 'JGMKette.png'))
    h.inputs['Strength'].default_value, h.inputs['Distance'].default_value = 0.8, 0.05
    b.inputs['Roughness'].default_value, b.inputs['Metallic'].default_value = 0.6, 0.5
    l.new(t.outputs['Color'], b.inputs['Base Color'])
    l.new(t.outputs['Color'], h.inputs['Height'])
    l.new(h.outputs['Normal'], b.inputs['Normal'])
    return m


def fahrzeug(baue, drehungen, groesse, wendung=0.0, dazu=None, zeichnen=True):
    """Fahrzeug bauen, Haltung geben, aufstellen. Rueckgabe: Funktion (Knochen, Ort in Bauweite) -> Ort in der Szene."""
    for art in ('weiss', 'hell', 'graphit', 'stahl', 'kupfer', 'rot'):         # Lack der Fahrzeuge im Spiel
        feld.LACKE[art] = (k.FAHRZEUGFARBEN[art],) + feld.LACKE[art][1:]
    baue(neu=False)
    if zeichnen:
        feinheit.zeichne()
    for t in [t for t in k.TEILE if t[2] == 'blitz']:         # das Feuer der Muendung wird hier eigens gemalt
        k.TEILE.remove(t)
        bpy.data.objects.remove(t[0])
    stoff = kettenstoff()
    for o, _, schicht in k.TEILE:
        if schicht == 'kette':
            o.data.materials[0] = stoff
    F = pose(drehungen)
    if dazu:
        dazu(F)
    W = aufstellen(groesse, wendung)
    return lambda n, p: W @ F[n] @ Vector(p)


def strahl(a, b, r, blitze=6, hell=300, ball=3.4):
    n = (b - a).normalized()
    walze(a, b, r, 'licht', seiten=10, schicht='licht')
    for _ in range(blitze):
        p = a + n * R.uniform(0.0, 0.6)
        blitz(p, p + n * R.uniform(0.4, 1.4) + Vector([R.uniform(-0.4, 0.4) for _ in range(3)]), 0.014, 0.2, 2)
    kugel(tuple(a), r * ball, 'licht', 14, 8, schicht='licht')
    lampe(tuple(a + n * 0.3), (0.30, 0.06, 1.0), hell, 0.3)


def gang(bewegung, bild):
    """Haltung aus dem Schrittzyklus des Laeufers."""
    aus = {}
    for n, art, werte in bewegung()[1]:
        w = werte[bild]
        aus[n] = Quaternion((w[3], w[0], w[1], w[2])).to_matrix().to_4x4() if art == k.w.ANIM_CHANNEL_Q else Matrix.Translation((0, 0, w))
    return aus


def vanguard_szene():
    buehne((11.4, -8.4, 2.3), (2.1, -0.1, 1.45), 46)
    P = fahrzeug(vanguard.baue, dict(TURRET=dreh('Z', -6)), 0.083)
    o = k.KNOCHEN['TURRETMS01'][1]
    a, b = P('TURRETMS01', o), P('TURRETMS01', o + Vector((400, 0, 6)))
    strahl(a, b, 0.022, 8, 260)


def phantom_szene():
    buehne((10.4, -9.2, 2.9), (1.2, 0.0, 1.05), 50)
    P = fahrzeug(phantom.baue, dict(TURRET=dreh('Z', 13)), 0.080)
    o = k.KNOCHEN['TURRETMS01'][1]
    strahl(P('TURRETMS01', o), P('TURRETMS01', o + Vector((500, 0, 8))), 0.045, 9, 320)
    for v in (1, -1):
        for x in (24, 2, -22):
            lampe(tuple(P('ROOTTRANSFORM', (x, v * 18.4, 1.2))), (0.30, 0.05, 1.0), 26, 0.25)


def laser_szene():
    buehne((10.6, -9.0, 1.9), (0.6, 0.5, 2.0), 50)
    ab = []
    def baue(neu):
        laserfahrzeug.wagen()
        feinheit.zeichne()
        unten = k.TEILE[:]
        k.TEILE.clear()
        laserfahrzeug.aufbau()
        feinheit.zeichne()
        ab.append(len(unten))
        k.TEILE[:0] = unten
    T = Matrix.Translation(laserfahrzeug.SITZ)
    def setze(F):
        for o, _, _ in k.TEILE[ab[0]:]:
            o.matrix_world = T @ o.matrix_world
    P = fahrzeug(baue, dict(TURRET01=dreh('Z', 24), TURRETEL01=dreh('Y', -34)), 0.080, 0, setze, False)
    # Muendungen des Aufbaus: erst Turm und Neigung, dann der Sitz auf dem Wagen
    M = Matrix.Rotation(math.radians(24), 4, 'Z') @ Matrix.Translation((-2, 0, 14.5)) @ dreh('Y', -34) @ Matrix.Translation((2, 0, -14.5))
    for v in (1, -1):
        a, b = (P('ROOTTRANSFORM', T @ M @ Vector((x, v * 10.8, 14.5))) for x in (28.5, 420))
        strahl(a, b, 0.022, 3, 110)


def schein(p, g, farbe, kraft):
    """Weicher Lichtschein, eine Scheibe zur Kamera hin; g = Halbmesser in Metern."""
    p = Vector(p)
    b = k.Baum('schein')
    d = b.k('ShaderNodeVectorMath', {0: b.k('ShaderNodeNewGeometry').outputs['Position'], 1: tuple(p)}, operation='DISTANCE').outputs['Value']
    h = b.r('POWER', b.r('MAXIMUM', b.r('SUBTRACT', 1.0, b.r('DIVIDE', d, g)), 0.0), 2.6)
    m = b.k('ShaderNodeAddShader', {0: b.k('ShaderNodeBsdfTransparent').outputs[0], 1: b.k('ShaderNodeEmission', {'Color': (*farbe, 1), 'Strength': b.r('MULTIPLY', h, kraft)}).outputs[0]})
    b.l.new(m.outputs[0], b.n['Material Output'].inputs['Surface'])
    bm = bmesh.new()
    Q = (feld.RAUM['KAMERA'] - p).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=g, matrix=Matrix.Translation(p) @ Q)
    objekt(bm, b.m, 'schein')


def platzer(p, g):
    """Granate platzt am Himmel: greller Kern, Entladung, Splitter. g = Groesse in Metern."""
    p = Vector(p)
    hell = k.leuchtstoff('blende', (0.80, 0.70, 1.0), 6.0)
    kugel(tuple(p), g * 0.10, 'licht', 14, 8, schicht='licht').data.materials[0] = hell
    schein(p, g * 1.5, (0.36, 0.13, 1.0), 2.2)
    schein(p, g * 0.62, (1.0, 0.92, 1.0), 9.0)
    for _ in range(9):
        d = Vector([R.gauss(0, 1) for _ in range(3)]).normalized()
        blitz(p, p + d * g * R.uniform(0.6, 1.1), g * 0.012, 0.18, 2)
    for _ in range(46):
        d = Vector([R.gauss(0, 1) for _ in range(3)]).normalized()
        a = R.uniform(0.35, 0.95) * g
        walze(p + d * a, p + d * (a + g * R.uniform(0.10, 0.34)), g * 0.012, 'licht', r2=g * 0.003, seiten=5, schicht='licht')
    lampe(tuple(p), (0.42, 0.16, 1.0), 900 * g, g * 0.3)


def zenit_szene():
    """Der Zenit feuert steil nach oben, am Himmel platzen die Granaten."""
    buehne((13.6, -10.2, 1.7), (-0.35, 0.35, 3.75), 42)
    P = fahrzeug(zenit.baue, dict(TURRET=dreh('Z', -20), TURRETEL=dreh('Y', -30), RADAR=dreh('Z', 50)), 0.074, 4,
                 lambda F: [setattr(o, 'hide_render', True) for o, _, s in k.TEILE if s == 'glut'])
    for i in range(1, 5):
        o = k.KNOCHEN[f'WEAPONA{i:02d}'][1]
        a = P(f'WEAPONA{i:02d}', o)
        n = (P(f'WEAPONA{i:02d}', o + Vector((100, 0, 0))) - a).normalized()
        if i in (1, 4):
            strahl(a, a + n * 60, 0.050, 7, 260, 2.4)
            schein(a + n * 0.25, 1.5, (0.40, 0.14, 1.0), 2.6)
            schein(a + n * 0.2, 0.75, (1.0, 0.72, 0.45), 9.0)
            funken(tuple(a + n * 0.1), tuple(n), 60, 1.5, k.leuchtstoff('muendung', (1.0, 0.58, 0.20), 3.0), 0.014)
            for _ in range(5):
                blitz(a, a + n * R.uniform(0.3, 1.1) + Vector([R.uniform(-0.5, 0.5) for _ in range(3)]), 0.018, 0.2, 1)
    for p, g in (((-15.0, 3.4, 11.6), 2.2), ((-9.0, 14.5, 13.5), 2.0), ((-16.0, -3.4, 8.2), 1.4)):
        platzer(p, g)


def goliath_szene():
    """Der Goliath rollt auf den Betrachter zu: Ein Rohr feuert gerade, das andere ist voll geladen."""
    buehne((13.4, -11.2, 1.7), (1.7, -0.1, 2.75), 40)
    P = fahrzeug(goliath.baue, dict(TURRET=dreh('Z', -17), TURRETEL=dreh('Y', -3)), 0.084, 4)
    for i in (1, 2):
        ort = lambda n, d=(0, 0, 0): P(n, k.KNOCHEN[n][1] + Vector(d))          # noqa: E731,B023
        a = ort(f'WEAPONA{i:02d}')
        n = (ort(f'WEAPONA{i:02d}', (100, 0, 0)) - a).normalized()
        for j in range(1, 7):                                  # Spulen
            schein(ort(f'LADUNG{(i - 1) * 6 + j:02d}'), 0.55, (0.36, 0.12, 1.0), 0.9)
        for j in range(5):
            u, v = ort(f'LADUNG{(i - 1) * 6 + 1 + j:02d}', (0, 0, 5.6)), ort(f'LADUNG{(i - 1) * 6 + 2 + j:02d}', (0, R.uniform(-3, 3), 5.4))
            blitz(u, v, 0.014, 0.25, 1)
        if i == 2:
            strahl(a, a + n * 60, 0.10, 7, 260, 1.7)
            v = (feld.RAUM['KAMERA'] - a).normalized() * 0.12
            o = walze(a + v, a + v + n * 60, 0.042, 'licht', seiten=12, schicht='licht')   # weiss gluehender Kern vor dem Mantel
            o.data.materials[0], o.visible_shadow = k.leuchtstoff('kern', (0.90, 0.78, 1.0), 3.2), False
            for j in range(34):                                                         # Lichthof
                schein(a + n * (0.25 + 0.17 * j), 0.34, (0.40, 0.10, 1.0), 0.55)
            q1 = n.cross(Vector((0, 0, 1))).normalized()
            q2, w = q1.cross(n), lambda t, v: a + n * t + (q1 * math.cos(t * 5 + v) + q2 * math.sin(t * 5 + v)) * 0.21   # noqa: E731,B023
            for v in (0, math.pi):                                                      # zwei Blitze winden sich darum
                for j in range(30):
                    blitz(w(0.4 + j * 0.2, v), w(0.6 + j * 0.2, v), 0.012, 0.18, 0)
            schein(a + n * 0.3, 2.0, (0.40, 0.14, 1.0), 2.4)
            schein(a + n * 0.2, 0.85, (0.85, 0.72, 1.0), 8.0)
            funken(tuple(a + n * 0.1), tuple(n), 110, 1.8, k.leuchtstoff('muendung', (0.62, 0.35, 1.0), 3.0), 0.014)
            for _ in range(9):
                blitz(a, a + n * R.uniform(0.2, 1.5) + Vector([R.uniform(-0.8, 0.8) for _ in range(3)]), 0.020, 0.2, 2)
            lampe(tuple(a + n * 0.4), (0.40, 0.14, 1.0), 260, 0.4)
        else:
            schein(a, 0.75, (0.42, 0.18, 1.0), 2.6)
            for _ in range(5):
                blitz(a, a + Vector([R.uniform(-0.5, 0.5) for _ in range(3)]), 0.012, 0.25, 1)


def sonne_szene():
    """Die Sonne ist aufgestellt: Blaetter offen, der Kern lodert zwischen seinen Ringen, der Strahl geht in den Himmel und faellt hinten wieder herab."""
    buehne((13.0, -9.2, 1.5), (-0.7, 0.2, 3.0), 41)
    h = {}
    for (n, art), w in sonne.stellung(sonne.BILDER - 1).items():
        h[n] = (Quaternion((w[3], w[0], w[1], w[2])).to_matrix().to_4x4() if art == k.w.ANIM_CHANNEL_Q
                else Matrix.Translation([w if i == art else 0 for i in range(3)]))
    h.update(RING01=dreh('Y', 28), RING02=dreh('X', 64), TURRET=dreh('Z', -24))
    P = fahrzeug(sonne.baue, h, 0.074, -4)
    for t in [t for t in k.TEILE if t[1] in ('LADUNG01', 'LADUNG02')]:
        k.TEILE.remove(t)
        bpy.data.objects.remove(t[0])
    m = P('KERN', k.KNOCHEN['KERN'][1])
    o = kugel(tuple(m), 0.50, 'licht', 32, 20, schicht='licht')                        # weisser Kern in der Huelle aus Licht
    o.data.materials[0], o.visible_shadow = k.leuchtstoff('kern', (0.90, 0.78, 1.0), 3.0), False
    schein(m, 1.7, (0.55, 0.26, 1.0), 4.5)
    schein(m, 3.4, (0.36, 0.10, 1.0), 1.0)
    for _ in range(26):                                                              # Boegen auf der Oberflaeche und hinaus zu den Blaettern
        a = Vector([R.gauss(0, 1) for _ in range(3)]).normalized()
        b = (a + Vector([R.uniform(-0.8, 0.8) for _ in range(3)])).normalized()
        blitz(m + a * 0.52, m + b * R.uniform(0.62, 1.05), 0.014, 0.28, 1)
    for i in range(6):
        blitz(m, P(f'BLATT{i + 1:02d}', k.KNOCHEN[f'BLATT{i + 1:02d}'][1] + Vector((0, 0, 14))), 0.012, 0.22, 2)
    funken(tuple(m), (0, 0, 1), 130, 2.6, k.leuchtstoff('muendung', (0.62, 0.35, 1.0), 3.0), 0.014)
    lampe(tuple(m), (0.40, 0.14, 1.0), 420, 0.5)

    def saeule(a, b, r, kern):
        vor = (feld.RAUM['KAMERA'] - a).normalized()
        walze(a, b, r, 'licht', seiten=20, schicht='licht')
        q = walze(a + vor * r, b + vor * r, r * kern, 'licht', seiten=16, schicht='licht')
        q.data.materials[0], q.visible_shadow = k.leuchtstoff('kern', (0.90, 0.78, 1.0), 3.0), False
    saeule(m, m + Vector((0, 0, 60)), 0.15, 0.55)
    for j in range(26):
        schein(m + Vector((0, 0, 0.5 + 0.3 * j)), 0.55, (0.40, 0.10, 1.0), 0.5)
    ziel = Vector((-15.5, 24.5, 0.0))                                                  # weit hinten: der Strahl faellt herab
    saeule(ziel, ziel + Vector((0, 0, 90)), 0.55, 0.6)
    for j in range(30):
        schein(ziel + Vector((0, 0, 0.6 * j)), 1.7, (0.40, 0.10, 1.0), 0.45)
    schein(ziel + Vector((0, 0, 0.8)), 6.0, (0.45, 0.16, 1.0), 2.2)
    schein(ziel + Vector((0, 0, 0.5)), 2.6, (0.95, 0.70, 0.75), 6.0)
    funken(tuple(ziel), (0, 0, 1), 160, 6.0, k.leuchtstoff('muendung', (0.62, 0.35, 1.0), 3.0), 0.05)
    lampe(tuple(ziel + Vector((0, 0, 1.5))), (0.45, 0.16, 1.0), 2500, 1.0)


def hagel_szene():
    """Der Hagel feuert: Die Zellen schweben im Faecher, Raketen steigen auf, hinten stuerzt eine Salve auf das Wabenmuster."""
    buehne((12.6, -9.6, 2.5), (-0.4, 0.3, 3.3), 40)
    h = {}
    for (n, art), w in hagel.stellung(hagel.BILDER - 1).items():               # erst alle Verschiebungen, die Drehung steht je Knochen zuletzt
        h[n] = h.get(n, Matrix()) @ (Quaternion((w[3], w[0], w[1], w[2])).to_matrix().to_4x4() if art == k.w.ANIM_CHANNEL_Q
                                     else Matrix.Translation([w if i == art else 0 for i in range(3)]))
    P = fahrzeug(hagel.baue, h, 0.066, -8)
    ort = lambda n, d=(0, 0, 0): P(n, k.KNOCHEN[n][1] + Vector(d))          # noqa: E731
    hoch = lambda n: (ort(n, (0, 0, 20)) - ort(n)).normalized()             # noqa: E731
    weg = {3: 1.5, 8: 3.2, 14: 5.4, 20: 2.3, 11: 7.5}                        # Schuss -> so weit ist seine Rakete schon
    for i in range(1, 25):
        n = f'WEAPONA{i:02d}'
        schein(ort(f'ZELLE{i:02d}', (0, 0, -11)), 0.62, (0.42, 0.16, 1.0), 1.5)
        if i in weg:
            for t in [t for t in k.TEILE if t[1] == n]:
                k.TEILE.remove(t)
                bpy.data.objects.remove(t[0])
            a, z = ort(n), hoch(n)
            schein(a, 0.75, (0.62, 0.40, 1.0), 2.6)
            b = a + z * weg[i]
            plasmarakete(b, z, [a + z * weg[i] * (1 - j / 7) for j in range(1, 8)])
        else:
            schein(ort(n, (0, 0, 2)), 0.42, (0.50, 0.24, 1.0), 1.3)
    for a, b in ((1, 5), (9, 13), (17, 21), (6, 23), (2, 19)):               # Boegen springen zwischen den Zellen
        blitz(ort(f'ZELLE{a:02d}'), ort(f'ZELLE{b:02d}'), 0.012, 0.18, 1)
    schein(ort('AUGE', (0, 0, 5.4)), 0.8, (0.45, 0.20, 1.0), 2.4)
    lampe(tuple(ort('TURRET', (0, 0, 14))), (0.42, 0.16, 1.0), 260, 0.6)


def fressdrohne_szene():
    """Die Fressdrohne hockt auf dem Turm eines Kampfpanzers und saegt sich hinein."""
    buehne((11.8, -9.6, 3.9), (0.35, 0.0, 2.6), 71)
    M = Matrix.Translation((-7, 0, 32)) @ dreh('Z', -24) @ dreh('Y', 17)

    def heben(F):
        for n in F:
            F[n] = M @ F[n]
        for o, _, _ in k.TEILE:
            o.matrix_world = M @ o.matrix_world
        vorher = len(k.TEILE)
        kettenpanzer(lage((0, 0, 0), 4), 'sand', 'blech', True, 0)
        for o, _, _ in k.TEILE[vorher:]:                                      # erst danach vergroessern, sonst bleiben Raeder und Rohre duenn
            o.matrix_world = Matrix.Scale(5.2, 4) @ o.matrix_world
    P = fahrzeug(fressdrohne.baue, gang(lambda: (0, fressdrohne.bewegung()[3][2]), 9), 0.062, 0, heben)
    ort = lambda n, d=(0, 0, 0): P(n, k.KNOCHEN[n][1] + Vector(d))          # noqa: E731
    glut = k.leuchtstoff('muendung', (1.0, 0.50, 0.14), 4.0)
    for i in (1, 2):                                                          # Saegen: Funkenstrahl nach vorn unten, Glut im Schnitt
        a = ort(f'FUNKEN{i:02d}')
        for n, zahl, weit in (((0.9, -0.5 if i == 1 else 0.5, 0.45), 60, 1.9), ((0.4, 0, 0.9), 26, 1.1)):
            funken(tuple(a), n, zahl, weit, glut, 0.011)
        schein(a, 0.62, (1.0, 0.45, 0.12), 1.5)
        schein(a, 0.20, (1.0, 0.90, 0.70), 6.0)
        lampe(tuple(a + Vector((0.15, -0.1, 0.15))), (1.0, 0.50, 0.16), 80, 0.15)
    m = ort('REAKTOR')
    schein(m, 1.1, (0.36, 0.12, 1.0), 1.1)
    for i in range(1, 7):                                                     # Entladungen von den Fuessen in den Stahl
        a = ort(f'UNTER{i:02d}')
        blitz(m, a, 0.010, 0.22, 1)
    lampe(tuple(m + Vector((0, 0, 0.3))), (0.40, 0.14, 1.0), 90, 0.2)


def laehm_szene():
    """Die Fressdrohne steht vor einem Kampfpanzer und haelt ihn mit ihrem Strahl fest; Entladungen kriechen ueber den Stahl."""
    buehne((4.6, -13.6, 5.6), (3.3, 0.9, 1.5), 44)
    P = fahrzeug(fressdrohne.baue, gang(lambda: (0, fressdrohne.bewegung()[3][2]), 5), 0.066, 20, None)
    M = Matrix.Translation((8.0, 2.6, 0)) @ dreh('Z', 252)
    kettenpanzer(M @ Matrix.Scale(0.32, 4), 'sand', 'blech', True, 0)
    ziel = M @ Vector((1.2, 0, 1.25))
    a = P('BOHRER', k.KNOCHEN['BOHRER'][1] + Vector((9, 0, 0)))
    strahl(a, ziel, 0.050, 3, 260, 2.6)
    for _ in range(4):
        blitz(a, ziel, 0.018, 0.045, 1)
    for _ in range(20):                                                       # Boegen auf dem Panzer
        p, q = (M @ Vector((R.uniform(-2.2, 2.2), R.uniform(-1.4, 1.4), R.uniform(0.7, 2.0))) for _ in range(2))
        blitz(p, q, 0.014, 0.24, 2)
    schein(ziel, 1.9, (0.36, 0.12, 1.0), 1.6)
    schein(a, 0.8, (0.36, 0.12, 1.0), 1.6)
    lampe(tuple(ziel + Vector((-0.5, -0.8, 0.9))), (0.40, 0.14, 1.0), 420, 0.3)
    lampe(tuple(a + Vector((0.2, -0.2, 0.2))), (0.40, 0.14, 1.0), 120, 0.2)


def zecke_szene():
    """Die Zecke springt den Betrachter fast an; aus der Spule schlagen Boegen in den Boden."""
    buehne((9.6, -8.6, 2.6), (0.3, -0.1, 1.75), 50)
    P = fahrzeug(zecke.baue, {}, 0.115, 6)
    kern = P('REAKTOR', k.KNOCHEN['REAKTOR'][1])
    feuer = k.leuchtstoff('funke', (0.62, 0.35, 1.0), 4.0)
    schein(kern, 1.5, (0.42, 0.16, 1.0), 1.6)
    schein(kern, 0.5, (0.85, 0.70, 1.0), 6.0)
    for ziel in ((3.4, -2.6, 0.05), (2.2, 2.9, 0.05), (-2.8, -2.7, 0.05), (0.8, -3.6, 0.05)):
        blitz(kern, Vector(ziel), 0.026)
        funken(ziel, (0, 0, 1), 22, 0.8, feuer, 0.010)


def traeger_szene():
    """Der Traeger im Gefecht: Aus allen vier Staenden der nahen Seite schiessen die Cyborgs."""
    buehne((12.6, -11.4, 2.5), (0.55, -0.2, 2.15), 57)
    P = fahrzeug(traeger.baue, {}, 0.070, 6)
    feuer = k.leuchtstoff('muendung', (1.0, 0.58, 0.20), 3.0)
    for nr in (2, 4, 6, 8):                                                  # rechte Seite, zum Betrachter
        o = k.KNOCHEN[f'FIREPOINT{nr:02d}'][1]
        a = P(f'FIREPOINT{nr:02d}', o)
        n = (Vector((9.0, -4.0, 0.045 * nr - 0.05))).normalized()
        strahl(a, a + n * 60, 0.024, 4, 22, 1.7)
        schein(a + n * 0.12, 0.62, (0.42, 0.16, 1.0), 1.3)
        schein(a + n * 0.08, 0.26, (1.0, 0.76, 0.50), 7.0)
        funken(tuple(a), tuple(n), 26, 0.9, feuer, 0.010)


def plasmarakete(p, n, weg, g=0.085):
    """Fliegende Plasmarakete bei p in Richtung n; weg = Orte der Leuchtspur von der Rakete zurueck zum Rohr."""
    M = Matrix.Translation(p) @ n.to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Scale(g, 4)
    drehteil([(0.9, -8.0), (1.25, -7.0), (1.25, 4.4), (1.1, 5.4)], 'graphit', wo=M @ dreh('Y', 90), seiten=16)
    drehteil([(1.05, 5.4), (1.0, 6.6), (0.6, 8.4), (0, 9.4)], 'licht', wo=M @ dreh('Y', 90), seiten=14, schicht='licht')
    for i in range(4):
        quader((-6.0, 0, 2.3), (2.8, 0.22, 2.6), 'weiss', 0.05, wo=M @ dreh('X', 45 + 90 * i))
    orte = [M @ Vector((-8, 0, 0))] + weg
    for i, (a, b) in enumerate(zip(orte, orte[1:])):
        f = 1 - i / len(orte)
        walze(a, b, 0.075 * f, 'licht', r2=0.075 * (f - 1 / len(orte)), seiten=10, schicht='licht')
        schein((a + b) / 2, 0.30 * f + 0.1, (0.36, 0.12, 1.0), 0.8 * f)
        if i % 2 == 0:
            blitz(a, b + Vector([R.uniform(-0.2, 0.2) for _ in range(3)]), 0.012, 0.2, 1)
    schein(orte[0], 0.42, (0.75, 0.60, 1.0), 2.4)
    lampe(tuple(orte[0]), (0.36, 0.10, 1.0), 70, 0.2)


def hornisse_szene():
    """Die Hornisse stoesst schraeg herab: Plasmaraketen auf ihren Boegen, darunter die Kinnkanone im Feuer."""
    buehne((13.8, -10.0, 1.9), (1.25, 0.1, 3.95), 43)
    M = Matrix.Translation((0, 0, 40)) @ dreh('X', -9) @ dreh('Y', 9)

    def heben(F):
        for n in F:
            F[n] = M @ F[n]
        for o, _, _ in k.TEILE:
            o.matrix_world = M @ o.matrix_world
    P = fahrzeug(hornisse.baue, dict(PROPELLER01=dreh('Z', 20), HECKROTOR=dreh('Y', 25), TURRET=dreh('Z', -14), TURRETEL=dreh('Y', 12)), 0.072, -4, heben)
    ort = lambda n, d=(0, 0, 0): P(n, k.KNOCHEN[n][1] + Vector(d))          # noqa: E731
    for i, (n, v, weit) in enumerate((('WEAPONB01', 1, 53), ('WEAPONB02', -1, 66), ('WEAPONB04', -1, 26))):
        bogen = [ort(n, (x, v * 9 * math.sin(min(x / 60, 1) * math.pi / 2), -0.10 * x)) for x in [weit * j / 8 for j in range(9)]]
        plasmarakete(bogen[-1], (bogen[-1] - bogen[-2]).normalized(), bogen[-2::-1])
        schein(ort(n), 0.45, (0.45, 0.20, 1.0), 1.6)
    for n in ('WEAPONA01', 'WEAPONA02'):
        a = ort(n)
        z = (ort(n, (100, 0, 0)) - a).normalized()
        schein(a + z * 0.10, 0.40, (0.62, 0.42, 1.0), 3.2)
        walze(a + z * 0.9, a + z * 2.3, 0.032, 'licht', r2=0.012, seiten=8, schicht='licht')
        for _ in range(3):
            blitz(a, a + z * R.uniform(0.3, 0.8) + Vector([R.uniform(-0.25, 0.25) for _ in range(3)]), 0.012, 0.2, 1)
    lampe(tuple(ort('WEAPONA01', (6, 0, -4))), (0.40, 0.14, 1.0), 80, 0.2)
    for n in ('ABGAS01', 'ABGAS02'):
        schein(ort(n, (-3, 0, 0)), 0.75, (0.36, 0.13, 1.0), 2.4)


def im_flug(baue, lage_, groesse, wendung, drehungen=None):
    """Flugzeug in die Luft heben: lage_ = Haltung in Bauweite, Fahrwerk eingezogen. Rueckgabe wie fahrzeug, dazu die Orte der Knochen."""
    def heben(F):
        for n in F:
            F[n] = lage_ @ F[n]
        for t in list(k.TEILE):
            if t[1] == 'FAHRWERK':
                k.TEILE.remove(t)
                bpy.data.objects.remove(t[0])
            else:
                t[0].matrix_world = lage_ @ t[0].matrix_world
    P = fahrzeug(baue, drehungen or {}, groesse, wendung, heben)
    return P, lambda n, d=(0, 0, 0): P(n, k.KNOCHEN[n][1] + Vector(d))


def nachbrenner(ort, n, lang, r, kraft=1.0):
    """Strahl des Triebwerks: heller Kern mit Stosszellen, darum der blaeuliche Schein."""
    a = ort(n)
    z = (ort(n, (-100, 0, 0)) - a).normalized()
    for i in range(16):
        t = (i / 15) ** 1.15
        g = r * (1.0 - 0.72 * t)
        schein(a + z * lang * t, g * 2.5, (0.34, 0.12, 1.0), 1.1 * kraft * (1 - t) ** 1.1 + 0.05)
    for i in range(6):
        schein(a + z * lang * (0.03 + 0.085 * i), r * (0.95 - 0.10 * i), (0.80, 0.62, 1.0), 3.2 * kraft * (1 - i / 7))
    walze(a, a + z * lang * 0.42, r * 0.34, 'licht', r2=r * 0.05, seiten=12, schicht='licht')
    lampe(tuple(a + z * 0.4), (0.36, 0.12, 1.0), 130 * kraft, 0.3)


def raptor_szene():
    """Der Raptor zieht hoch und feuert zwei Ionenraketen ab."""
    buehne((13.6, -10.4, 3.3), (0.9, 0.2, 4.35), 45)
    P, ort = im_flug(jets.raptor, Matrix.Translation((0, 0, 58)) @ dreh('X', 34) @ dreh('Y', -7), 0.070, 14)
    for n in ('ENGINE01', 'ENGINE02'):
        nachbrenner(ort, n, 4.4, 0.40)
    for i, (n, v, weit) in enumerate((('WEAPONA02', -1, 78), ('WEAPONA04', -1, 34))):
        bogen = [ort(n, (x, v * 10 * math.sin(min(x / 60, 1) * math.pi / 2), -5 * min(x / 20, 1))) for x in [weit * j / 8 for j in range(9)]]
        plasmarakete(bogen[-1], (bogen[-1] - bogen[-2]).normalized(), bogen[-2::-1], 0.075)


def abfangjaeger_szene():
    """Der Abfangjaeger legt sich in die Kurve; oben zieht ein getroffener Gegner eine Rauchspur."""
    buehne((13.4, -10.6, 2.9), (0.8, 0.1, 4.2), 45)
    P, ort = im_flug(jets.jaeger, Matrix.Translation((0, 0, 56)) @ dreh('X', 46) @ dreh('Y', -10), 0.068, 16)
    nachbrenner(ort, 'ENGINE01', 4.4, 0.40)
    nachbrenner(ort, 'ENGINE02', 4.4, 0.40)
    for n, weit, v in (('WEAPONA01', 58, 1), ('WEAPONA02', 40, -1), ('WEAPONA04', 24, -1)):
        bogen = [ort(n, (x, v * 0.10 * x, 0.04 * x)) for x in [weit * j / 8 for j in range(9)]]
        plasmarakete(bogen[-1], (bogen[-1] - bogen[-2]).normalized(), bogen[-2::-1], 0.060)


def bomber_szene():
    """Der Bomber ueber dem Schlachtfeld, unter ihm faellt die Plasmabombe."""
    buehne((13.8, -10.2, 3.6), (0.8, 0.2, 3.9), 43)
    P, ort = im_flug(jets.bomber, Matrix.Translation((0, 0, 66)) @ dreh('X', 24) @ dreh('Y', 4), 0.066, 6)
    for n in ('ENGINE01', 'ENGINE02'):
        nachbrenner(ort, n, 3.0, 0.42)
    kern = ort('REAKTOR')
    schein(kern, 1.1, (0.42, 0.16, 1.0), 1.4)
    schein(kern, 0.45, (0.85, 0.70, 1.0), 4.0)
    b = Vector((2.6, -1.6, 1.75))
    schein(b, 0.22, (1.0, 0.97, 1.0), 20.0)
    schein(b, 0.36, (1.0, 0.94, 1.0), 14.0)
    schein(b, 1.5, (0.36, 0.12, 1.0), 2.2)
    schein(b, 0.7, (0.80, 0.64, 1.0), 5.0)
    for _ in range(12):
        z = b + Vector([R.uniform(-1, 1) for _ in range(3)]).normalized() * R.uniform(0.7, 1.3)
        blitz(b, z, 0.018, 0.2, 2)
    a = ort('WEAPONA01')
    for i in range(12):
        t = i / 12
        schein(b.lerp(a, t), 0.55 * (1 - t) + 0.12, (0.36, 0.12, 1.0), 1.0 * (1 - t))
    lampe(tuple(b), (0.38, 0.12, 1.0), 420, 0.4)


def transporter_szene():
    """Der Transporter schwebt mit laufenden Geblaesen ueber dem Feld, darunter haengt eine Kiste am Seil."""
    buehne((13.6, -10.4, 3.1), (0.9, 0.0, 3.9), 44)
    P, ort = im_flug(transporter.baue, Matrix.Translation((0, 0, 56)) @ dreh('X', 17) @ dreh('Y', 4), 0.056, -10,
                     {f'PROPELLER{i:02d}': dreh('Z', 17 * i) for i in range(1, 5)})
    for i in range(1, 5):
        n = f'SCHUB{i:02d}'
        a = ort(n)
        z = (ort(n, (0, 0, -100)) - a).normalized()
        for j in range(12):
            t = j / 11
            schein(a + z * 2.3 * t, 0.62 * (1 - 0.35 * t), (0.34, 0.12, 1.0), 1.3 * (1 - t) ** 1.3 + 0.03)
        lampe(tuple(a + z * 0.3), (0.36, 0.12, 1.0), 90, 0.3)


def naniten_szene():
    buehne((11.6, -9.6, 3.0), (0.9, 0.4, 1.35), 52)
    P = fahrzeug(naniten.baue, {}, 0.075, 8)
    ab = len(k.TEILE)
    kettenpanzer(lage((4.9, 2.6, 0), 118), 'sand', 'blech', False, 30)
    for o, _, _ in k.TEILE[ab:]:
        o.matrix_world = Matrix.Translation((5.0, 2.9, 0)) @ Matrix.Scale(0.40, 4) @ Matrix.Translation((-4.9, -2.6, 0))
    for v in (1, -1):
        a = P('ROOTTRANSFORM', (40, v * 13, 24.2))
        for _ in range(4):
            z = Vector((4.4 + R.uniform(-0.6, 0.6), 1.9 + R.uniform(-0.9, 0.9), R.uniform(0.7, 1.7)))
            blitz(a, z, 0.014, 0.16, 2)
        funken(tuple(z), (0, 0, 1), 26, 0.9, k.leuchtstoff('schweiss', (1.0, 0.62, 0.22), 2.4), 0.010)
        lampe(tuple(a), (0.30, 0.06, 1.0), 60, 0.2)


def artillerie_szene():
    buehne((13.6, -9.8, 2.6), (1.7, 0.0, 2.55), 50)
    h = dict(TURRET=dreh('Z', -8), TURRETEL=dreh('Y', -13), SCHIENE=Matrix.Translation((artillerie.WEG, 0, 0)))
    for i, (x, v) in enumerate(artillerie.STUETZEN):
        h[f'STUETZE{i + 1:02d}'] = Matrix.Rotation(-v * artillerie.KLAPP, 4, 'X')
    P = fahrzeug(artillerie.baue, h, 0.078)
    o = k.KNOCHEN['WEAPONA01'][1]
    strahl(P('WEAPONA01', o), P('WEAPONA01', o + Vector((600, 0, 0))), 0.045, 12, 420)


def atlas_szene():
    buehne((9.6, -7.8, 1.5), (0.6, 0.0, 2.55), 46)
    P = fahrzeug(laeufer.atlas, {**gang(laeufer.atlas_bewegung, 5), 'TURRET01': dreh('Z', -10)}, 0.078)
    for i in (1, 2):
        o = k.KNOCHEN[f'TURRETMS{i:02d}'][1]
        a = P(f'TURRETMS{i:02d}', o)
        if i == 1:                                            # Plasmakugel verlaesst das Rohr
            strahl(a, P('TURRETMS01', o + Vector((26, 0, 0))), 0.07, 14, 300, 1.7)
            kugel(tuple(P('TURRETMS01', o + Vector((26, 0, 0)))), 0.15, 'licht', 16, 10, schicht='licht')


def supermech_szene():
    buehne((13.6, -10.8, 1.7), (0.6, 0.0, 2.9), 44)
    P = fahrzeug(laeufer.supermech, {**gang(laeufer.supermech_bewegung, 9), 'TURRET01': dreh('Z', -9)}, 0.088)
    for i in (1, 2):
        o = k.KNOCHEN[f'TURRETMS{i:02d}'][1]
        strahl(P(f'TURRETMS{i:02d}', o), P(f'TURRETMS{i:02d}', o + Vector((24, 0, 0))), 0.08, 12, 260, 1.7)
        kugel(tuple(P(f'TURRETMS{i:02d}', o + Vector((24, 0, 0)))), 0.19, 'licht', 16, 10, schicht='licht')


def bulldozer_szene():
    buehne((11.2, -8.6, 2.9), (0.5, 0.0, 1.5), 56)
    P = fahrzeug(bulldozer.baue, dict(SCHILD=dreh('Y', 2), ARM01=dreh('Y', 8), HAND01=dreh('Y', 16), ARM02=dreh('Y', -6), HAND02=dreh('Y', 10)), 0.075)
    for i, v in ((1, 1), (2, -1)):
        e = bulldozer.ELLE
        p = P(f'HAND{i:02d}', (e.x + 26, v * (e.y + 1), e.z - 13.8))
        funken(tuple(p), (0.3, 0, 1), 44, 0.9, k.leuchtstoff('schweiss', (1.0, 0.62, 0.22), 2.4), 0.010)
        kugel(tuple(p), 0.06, 'licht', 10, 6, schicht='licht')
        lampe(tuple(p), (0.6, 0.35, 1.0), 60, 0.2)


def soldaten(F, baue, vorlage, bewegung, bild, groesse, wendung=0.0):
    """Soldat in einer Haltung des Spiels. Rueckgabe: (Muendung, Punkt weit vorn in Schussrichtung) in der Szene."""
    for art in ('weiss', 'hell', 'graphit', 'stahl', 'kupfer', 'rot'):
        feld.LACKE[art] = (k.FAHRZEUGFARBEN[art],) + feld.LACKE[art][1:]
    baue(F)
    for t in [t for t in k.TEILE if t[2] == 'blitz']:
        k.TEILE.remove(t)
        bpy.data.objects.remove(t[0])
    soldat.haltung(F, vorlage, bewegung, bild)
    W = aufstellen(groesse, wendung)
    P = F.stellung(vorlage, bewegung, bild)
    a = Vector(P[F.nr['MUENDUNG']][:3, 3]) / soldat.MASS
    v = Vector(P[F.nr['GEWEHR']][:3, 0])
    return W @ a, W @ (a + v * 300)


def cyborg_szene():
    buehne((8.6, -6.4, 1.95), (0.45, 0.18, 2.42), 104)
    G, _ = soldat.skelett.vervollstaendigt('AIRngr', ['ATA'], 'JGMCYB', tempfile.mkdtemp(), ('STA', 'RNA', 'ATA', 'ATBA', 'DTA', 'IDA'))
    a, b = soldaten(soldat.Figur('JGMCYB_SKL', 2, G), cyborg.cyborg, 'AIRngr', 'ATA', 2, 0.112, -6)
    strahl(a, b, 0.014, 7, 34, 2.6)


def titan_szene():
    buehne((9.2, -6.2, 1.8), (0.1, -0.35, 2.62), 92)
    a, b = soldaten(soldat.Figur('NITHNT_SKL', 2), titan.titan, 'NITHNT', 'STA', 5, 0.128, -68)
    strahl(a, b, 0.026, 10, 40, 2.2)


def abwurf_szene():
    """Exosuit-Abwurf: vorn steht der Titan in der aufgeklappten Kapsel, dahinter stuerzt die naechste mit Bremstriebwerken herab."""
    buehne((13.4, -10.6, 5.2), (0.7, 0.0, 2.75), 45)
    fertig, g = [], 0.074

    def weg():
        fertig.extend(k.TEILE)
        k.TEILE.clear()
        LOSE.clear()

    def hoch(m):
        def f(F):
            for n in F:
                F[n] = m @ F[n]
            for o, _, _ in k.TEILE:
                o.matrix_world = m @ o.matrix_world
        return f
    soldaten(soldat.Figur('NITHNT_SKL', 2), titan.titan, 'NITHNT', 'STA', 5, g * soldat.MASS * 1.45 / kapsel.MASS, -28)
    for o in {t[0].parent for t in k.TEILE}:
        o.location.z += 7.9 * g
    weg()
    offen = {}
    for nr in range(1, 5):
        w = math.radians(45 + 90 * (nr - 1))
        offen[f'BLATT{nr:02d}'] = Matrix.Rotation(math.radians(kapsel.OFFEN), 4, Vector((-math.sin(w), math.cos(w), 0)))
    fahrzeug(kapsel.baue, offen, g, 12)
    lampe((0, 0, 1.2), (0.40, 0.14, 1.0), 160, 0.5)
    weg()
    k.KNOCHEN.clear()
    P = fahrzeug(kapsel.baue, {}, g * 0.62, 30, hoch(Matrix.Translation((-6, 160, 112)) @ dreh('Y', 9) @ dreh('X', -6)), zeichnen=False)
    for nr in range(1, 5):
        n = f'SCHUB{nr:02d}'
        o = k.KNOCHEN[n][1]
        a = P(n, o)
        z = (P(n, o + Vector((o.x, o.y, 0)).normalized() * 40 + Vector((0, 0, -100))) - a).normalized()
        for j in range(14):
            t = j / 13
            schein(a + z * 2.6 * t, 0.42 * (1 - 0.5 * t), (0.45, 0.20, 1.0), 2.2 * (1 - t) ** 1.2 + 0.04)
        schein(a, 0.30, (0.92, 0.80, 1.0), 6.0)
    u = P('BODEN', (0, 0, -4))
    schein(u, 1.7, (1.0, 0.42, 0.12), 1.0)
    schein(u, 0.9, (1.0, 0.75, 0.40), 1.6)
    lampe(tuple(u), (0.6, 0.3, 1.0), 300, 0.5)
    k.TEILE.extend(fertig)


def ghost_szene():
    buehne((7.6, -6.6, 1.75), (0.55, 0.1, 1.98), 96)
    soldaten(soldat.Figur('AIPFDR_SKL', 1), ghost.ghost, 'AIPFDR', 'STA', 5, 0.118, 2)


SZENEN = dict(laehmstrahl=laehm_szene, abwurf=abwurf_szene, raptor=raptor_szene, abfangjaeger=abfangjaeger_szene, bomber=bomber_szene, transporter=transporter_szene, cyborg=cyborg_szene, titan=titan_szene, ghost=ghost_szene, vanguard=vanguard_szene, phantom=phantom_szene, laserfahrzeug=laser_szene, naniten=naniten_szene, artillerie=artillerie_szene, atlas=atlas_szene, supermech=supermech_szene, bulldozer=bulldozer_szene, zenit=zenit_szene, goliath=goliath_szene, sonne=sonne_szene, hagel=hagel_szene, fressdrohne=fressdrohne_szene, traeger=traeger_szene, zecke=zecke_szene, hornisse=hornisse_szene,
              serverfarm=farm, generator=generator, strategie=strategie, railgunturm=railgunturm, phalanxturm=phalanxturm, nachschub=lager, flugplatz=flughafen, kaserne=kasernen, waffenfabrik=fabrik, schwerfabrik=werft, zentrale=zentralen, reaktor=reaktor, kuppel=kuppel, aegis=aegis, kondensator=kondensatoren, verstaerkung=verstaerkung, virus=virus, scan=scan, turm=turm)

if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:]
    ZIEL, BREITE, PROBEN = arg[1], int(arg[2]) if len(arg) > 2 else 1920, int(arg[3]) if len(arg) > 3 else 128
    SZENEN[arg[0]]()
    for o, _, schicht in k.TEILE:
        if schicht == 'licht':
            o.visible_shadow = False
    k._cycles(PROBEN)
    feld.spiele('Rendern')
