"""Knopfbilder fuer Mercers Faehigkeiten, im Stil der Original-Knoepfe: Szene in der Wueste mit eigenem Geraet, nah und detailreich.

  blender -b --factory-startup -P knopfbilder.py -- <aegis|kondensator|verstaerkung|virus|scan|turm> <ausgabe.png> [breite] [proben]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import schildkuppel  # noqa: E402
from baukasten import Matrix, Vector, bmesh, bolzen, bpy, drehteil, kugel, lage, quader, reifen, schlauch, walze, zug  # noqa: E402

R = random.Random(11)
k.FARBEN.update(oliv=(0.125, 0.135, 0.062), rot=(0.36, 0.035, 0.022), sand=(0.46, 0.35, 0.20), blech=(0.24, 0.225, 0.20), team=(0.04, 0.16, 0.62))
HELL = dict(farbe=(0.70, 0.45, 1.0), staerke=1.7)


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
    objekt(h, scheibe_stoff('feld hell', (0.42, 0.16, 1.0), 0.42, 1.25))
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


def explosion(ort, r_, glut):
    """Feuerball aus vielen Ballen: innen fast weiss, aussen rot."""
    kern = k.leuchtstoff('kern', (1.0, 0.80, 0.42), 2.2)
    rot = k.leuchtstoff('rotglut', (0.85, 0.11, 0.012), 1.0)
    for i in range(46):
        d = Vector([R.gauss(0, 1) for _ in range(3)]).normalized()
        t = R.uniform(0.15, 1.0)
        q = kugel(tuple(Vector(ort) + d * r_ * t), r_ * R.uniform(0.16, 0.42) * (1.25 - 0.6 * t), 'licht', 14, 9, schicht='licht')
        q.data.materials[0] = kern if t < 0.42 else glut if t < 0.75 else rot
        q.visible_shadow = False


def lampe(ort, farbe, staerke, r=1.0):
    o = bpy.data.objects.new('Lampe', bpy.data.lights.new('Lampe', 'POINT'))
    o.location, o.data.color, o.data.energy, o.data.shadow_soft_size = ort, farbe, staerke, r
    k.sc.collection.objects.link(o)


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
    drehteil([(0.2, 0), (1.3, 0.4), (2.0, 1.1), (1.9, 1.15), (1.2, 0.55), (0.1, 0.2)], 'hell', wo=T @ lage((-1.6, 0, 4.5), 20, 75), seiten=22)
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
        c.data.materials.append(k.leuchtstoff('gitter', (0.36, 0.115, 1.0), 1.2))
        k.sc.collection.objects.link(c)
        m = c.modifiers.new('Draht', 'WIREFRAME')
        m.thickness, m.offset, m.use_even_offset = 0.13, 1.0, False
        c.visible_shadow = False


# ---- Szenen --------------------------------------------------------------------------------------------------------
def rand():
    return k.leuchtstoff('rahmen', (0.36, 0.115, 1.0), 1.25)


def aegis():
    schildkuppel.plattform()
    for i in range(6):
        schildkuppel.fluegel(60 * i)
    schildkuppel.kern()
    schildkuppel.ausruestung()
    kettenpanzer(lage((44, 4, 0), 40), 'weiss', 'hell', False, 10)
    kettenpanzer(lage((20, 42, 0), 10), 'weiss', 'hell', False, 25)
    z = kuppelzellen(66, 4)
    h = {i for i, p in enumerate(z) if (p[0] - Vector((52, 14, 38))).length < 13}
    waben(z, 0.045, rand(), scheibe_stoff('feld', (0.24, 0.04, 1.0), 0.10, 1.1), h)
    glut = k.leuchtstoff('glut', (1.0, 0.30, 0.03), 1.5)
    ort = Vector((52, 14, 38)).normalized() * 67.5
    explosion(ort, 5.0, glut)
    funken(ort, ort.normalized(), 60, 24, glut, 0.32)
    return dict(abstand=225, winkel=24, neig=9, hoehe=27, frei=75, brennweite=55)


def kondensatoren():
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
    lampe((-3, 0, 14), (0.45, 0.15, 1.0), 16000, 2)
    return dict(abstand=40, winkel=14, neig=12, hoehe=6.4, frei=26, himmel=((0.52, 0.45, 0.50), (0.12, 0.13, 0.30)), schaerfe=0.12)


def verstaerkung():
    kettenpanzer(lage((-5, 0, 0), 4), 'weiss', 'hell', False, 2)
    for x, g, n in ((8.5, 1.35, 'innen'), (12.0, 1.35, 'aussen')):
        z = wandzellen((x, 0, 0), 4, 21, 13.5, g, 0.55)
        treffer = Vector((x, 2.6, 6.2))
        h = {i for i, p in enumerate(z) if (sum(p, Vector()) / 6 - treffer).length < (3.4 if n == 'aussen' else 0)}
        waben(z, 0.085, rand(), scheibe_stoff('feld', (0.24, 0.04, 1.0), 0.13, 1.2), h)
    glut = k.leuchtstoff('glut', (1.0, 0.30, 0.03), 1.5)
    explosion((13.2, 2.6, 6.2), 1.6, glut)
    funken((12.6, 2.6, 6.2), (1, 0.2, 0.3), 80, 9, glut, 0.075)
    lampe((14.5, 2.6, 6.4), (1.0, 0.5, 0.15), 6000)
    lampe((6, 0, 6), (0.4, 0.1, 1.0), 4000, 2)
    return dict(abstand=43, winkel=50, neig=8, hoehe=5.0, frei=20, ziel=(3.2, 0), sonne_seit=52)


def virus():
    T = kettenpanzer(lage(dreh=6), 'oliv', 'rot', True, 14)
    for z, r in ((1.0, 10.2), (6.4, 8.4), (9.8, 5.4)):
        reifen(r, 0.08, 'licht', wo=lage((0, 0, z)), seiten=72, rund=6, schicht='licht').data.materials[0] = rand()
        for i in range(24):
            quader((r + 0.05, 0, 0), (0.5, 1.0 if i % 3 else 1.9, 0.12), 'licht', 0, wo=lage((0, 0, z), i * 15), schicht='licht').data.materials[0] = rand()
    ziel = [T @ Vector(p) for p in ((0, 0, 2.6), (-2, 1.5, 2.2), (3, 0.7, 1.8), (6, -0.7, 1.8), (1, -2.6, 1.6))] + [Vector((5, 3, 4)), Vector((-5, -3, 4.4)), Vector((6.5, -2, 3))]
    for p in ziel:
        blitz((p.x * 0.3 + R.uniform(-1.5, 1.5), p.y * 0.3 + R.uniform(-1.5, 1.5), 15.5), p, 0.10, 0.17, 2)
    # Schaltkreise, die sich ueber die Wanne ziehen
    for i in range(34):
        x, y = R.uniform(-6, 5), R.choice((-1, 1)) * 4.66
        z = R.uniform(2.7, 3.9)
        P = [Vector((x, y, z))]
        for _ in range(R.randrange(2, 5)):
            P.append(P[-1] + (Vector((R.choice((-1, 1)) * R.uniform(0.5, 1.4), 0, 0)) if R.random() < 0.6 else Vector((0, 0, R.uniform(-0.5, 0.5)))))
        zug([(lage(dreh=6) @ p, 0.05, 0.05) for p in P], 'licht', seiten=4, schicht='licht')
    lampe((0, 0, 13), (0.42, 0.12, 1.0), 14000, 2)
    return dict(abstand=40, winkel=40, neig=12, hoehe=4.9, frei=15, himmel=((0.66, 0.56, 0.58), (0.20, 0.20, 0.42)))


def scan():
    ab = len(k.TEILE)
    halle(lage((0, 0, 0), 8), 15, 11, 7)
    halle(lage((-16, 19, 0), -12), 11, 9, 5, 'oliv')
    halle(lage((-20, -17, 0), 20), 12, 10, 6)
    kettenpanzer(lage((15, 12, 0), 30), 'oliv', 'rot', True, 0)
    kettenpanzer(lage((17, -9, 0), -20), 'oliv', 'rot', True, 20)
    geschuetz(lage((10, -24, 0), -30), 'oliv')
    drahtbild(ab)
    for r in (10, 19, 28, 34):
        reifen(r, 0.16 if r < 34 else 0.42, 'licht', wo=lage((0, 0, 0.25)), seiten=96, rund=6, schicht='licht').data.materials[0] = rand()
    # Strahl vom Satelliten: Kegel aus Licht
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=64, radius1=34, radius2=1.2, depth=110, matrix=Matrix.Translation((0, 0, 55)))
    objekt(bm, scheibe_stoff('strahl', (0.27, 0.05, 1.0), 0.055, 1.0, 0.2))
    for i in range(16):
        a = i * 22.5
        p = Vector((34 * math.cos(math.radians(a)), 34 * math.sin(math.radians(a)), 0.3))
        walze(p, p.lerp(Vector((0, 0, 110)), 0.95), 0.09, 'licht', seiten=4, schicht='licht').data.materials[0] = rand()
    W = lage(dreh=-38)                # umlaufender Zeiger am Boden
    bm = bmesh.new()
    v = [bm.verts.new(W @ Vector(p)) for p in [(0, 0, 0.35)] + [(34 * math.cos(math.radians(q)), 34 * math.sin(math.radians(q)), 0.35) for q in range(0, 41, 4)]]
    bm.faces.new(v)
    objekt(bm, scheibe_stoff('zeiger', (0.36, 0.09, 1.0), 0.32, 1.6))
    lampe((0, 0, 30), (0.42, 0.14, 1.0), 60000, 4)
    return dict(abstand=122, winkel=26, neig=22, hoehe=11, frei=44, himmel=((0.50, 0.44, 0.50), (0.10, 0.11, 0.28)))


def turm():
    T = geschuetz(Matrix())
    M = T @ Vector((0, 0, 1.6))
    for i, (r, n) in enumerate(((6.6, 22), (7.6, -28))):
        W = Matrix.Translation(M) @ lage(dreh=30 * i, neig=n)
        reifen(r, 0.08, 'licht', wo=W, seiten=64, rund=6, schicht='licht').data.materials[0] = rand()
        for e in range(16):
            quader((r, 0, 0), (0.4, 1.1, 0.4), 'licht', 0, wo=W @ lage(dreh=e * 22.5), schicht='licht').data.materials[0] = rand()
    for i in range(7):                       # Blitze laufen von den Ringen ins Geschuetz
        a = R.uniform(0, 360)
        blitz(M + Vector((6.8 * math.cos(math.radians(a)), 6.8 * math.sin(math.radians(a)), R.uniform(-1.5, 3))), M + Vector((R.uniform(-1.5, 2.5), R.uniform(-2, 2), R.uniform(-1, 1.4))), 0.075, 0.17, 2)
    lampe(tuple(M + Vector((4, 4, 3))), (0.42, 0.12, 1.0), 5000, 1.5)
    return dict(abstand=43, winkel=48, neig=10, hoehe=5.2, frei=15, ziel=(1.2, 0), himmel=((0.72, 0.64, 0.60), (0.24, 0.30, 0.52)))


SZENEN = dict(aegis=aegis, kondensator=kondensatoren, verstaerkung=verstaerkung, virus=virus, scan=scan, turm=turm)

if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:]
    k.neu(bild=True)
    w = SZENEN[arg[0]]()
    for o, _, schicht in k.TEILE:
        if schicht == 'licht':
            o.visible_shadow = False
    k.wueste(arg[1], breite=int(arg[2]) if len(arg) > 2 else 1280, proben=int(arg[3]) if len(arg) > 3 else 128, **w)
