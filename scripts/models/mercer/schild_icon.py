"""Knopfbild des Schild-Upgrades (General Mercer): eigener Kampfpanzer in der Wueste, vor ihm die lila Wabenwand.
Im Stil der Original-Knoepfe (niedrige Kamera, Panzer gross im Bild, Wueste, blasser Himmel). Alles hier gebaut,
keine Original-Dateien.

  blender -b --factory-startup -P schild_icon.py -- <ausgabe.png> [breite] [proben]

Seitenverhaeltnis 5:4 wie die Knoepfe im Spiel (60x48). x = vorn, y = links, z = oben, in Metern.
"""
import math
import random
import sys

import bmesh
import bpy
from mathutils import Vector, noise

arg = sys.argv[sys.argv.index('--') + 1:]
AUS, BREITE, PROBEN = arg[0], int(arg[1]) if len(arg) > 1 else 1920, int(arg[2]) if len(arg) > 2 else 128
Z = random.Random(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


# ---- Material --------------------------------------------------------------------------------------------------
class Baum:
    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.n, self.l = self.m.node_tree.nodes, self.m.node_tree.links

    def k(self, typ, ein=None, **attr):
        q = self.n.new(typ)
        for a, v in attr.items():
            setattr(q, a, v)
        for i, v in (ein or {}).items():
            if isinstance(v, bpy.types.NodeSocket):
                self.l.new(v, q.inputs[i])
            else:
                q.inputs[i].default_value = v
        return q

    def r(self, op, *w):
        return self.k('ShaderNodeMath', dict(enumerate(w)), operation=op).outputs[0]

    def rausch(self, vek, skala, detail=6, rau=0.55):
        return self.k('ShaderNodeTexNoise', {'Vector': vek, 'Scale': skala, 'Detail': detail, 'Roughness': rau}).outputs['Fac']

    def rampe(self, wert, *stufen):
        q = self.k('ShaderNodeValToRGB', {0: wert})
        e = q.color_ramp.elements
        while len(e) < len(stufen):
            e.new(0.5)
        for a, (p, f) in zip(e, stufen):
            a.position, a.color = p, (*f, 1)
        return q.outputs[0]

    def misch(self, f, a, b, art='MIX'):
        q = self.k('ShaderNodeMix', data_type='RGBA', blend_type=art)
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket):
                self.l.new(v, q.inputs[i])
            else:
                q.inputs[i].default_value = v if i == 0 else (*v, 1)
        return q.outputs[2]


def lack(name, farbe, abrieb=(0.42, 0.40, 0.37), rau=0.62, metall=0.0, staub=1.0, tarn=None, alt=1.0):
    """Lack im Einsatz: Tarnflecken, abgestossene Kanten, Kratzer, Roststreifen, dunkle Ecken, unten Staub und Schlamm."""
    b = Baum(name)
    p = b.n['Principled BSDF']
    geo = b.k('ShaderNodeNewGeometry')
    pos, norm = geo.outputs['Position'], geo.outputs['Normal']
    f = b.misch(b.rampe(b.rausch(pos, 2.3, 8), (0.36, (0, 0, 0)), (0.64, (1, 1, 1))), tuple(c * 0.74 for c in farbe), tuple(min(c * 1.16, 1) for c in farbe))
    if tarn:
        f = b.misch(b.rampe(b.rausch(b.k('ShaderNodeMapping', {0: pos, 3: (0.75, 1.0, 1.25)}).outputs[0], 0.95, 3, 0.45), (0.505, (0, 0, 0)), (0.525, (1, 1, 1))), f, tarn)
    f = b.misch(b.rampe(b.rausch(pos, 45, 4), (0.60, (0, 0, 0)), (0.72, (0.35,) * 3)), f, tuple(c * 0.45 for c in farbe))
    # Regen- und Rostfahnen: senkrecht gezogenes Rauschen
    fahne = b.rausch(b.k('ShaderNodeMapping', {0: pos, 3: (15, 15, 0.9)}).outputs[0], 1.0, 5, 0.6)
    f = b.misch(b.rampe(fahne, (0.56, (0, 0, 0)), (0.76, (0.75 * alt,) * 3)), f, (0.105, 0.052, 0.024))
    ao = b.k('ShaderNodeAmbientOcclusion', {'Distance': 0.16}).outputs['AO']
    f = b.misch(b.rampe(ao, (0.35, (1, 1, 1)), (0.92, (0, 0, 0))), f, tuple(c * 0.16 for c in farbe))
    # Kanten: wo die Normale einer runden Kante von der echten abweicht
    rund = b.k('ShaderNodeBevel', {'Radius': 0.030}, samples=4).outputs[0]
    eck = b.r('SUBTRACT', 1.0, b.k('ShaderNodeVectorMath', {0: rund, 1: norm}, operation='DOT_PRODUCT').outputs['Value'])
    kante = b.rampe(b.r('ADD', eck, b.r('MULTIPLY', b.r('SUBTRACT', b.rausch(pos, 13, 7, 0.7), 0.5), 0.34)), (0.09, (0, 0, 0)), (0.13, (1, 1, 1)))
    kratzer = b.rausch(b.k('ShaderNodeMapping', {0: pos, 2: (0.4, 0.9, 0.5), 3: (4, 60, 60)}).outputs[0], 1.0, 2, 0.5)
    schramme = b.r('MULTIPLY', b.rampe(kratzer, (0.735, (0, 0, 0)), (0.75, (1, 1, 1))), b.rampe(b.rausch(pos, 1.9, 2), (0.50, (0, 0, 0)), (0.60, (1, 1, 1))))
    blank = b.r('MULTIPLY', b.r('MAXIMUM', kante, schramme), alt)
    f = b.misch(blank, f, abrieb)
    hoehe = b.k('ShaderNodeSeparateXYZ', {0: pos}).outputs['Z']
    oben = b.k('ShaderNodeSeparateXYZ', {0: norm}).outputs['Z']
    f = b.misch(b.r('MULTIPLY', b.rampe(b.r('MULTIPLY', oben, b.rausch(pos, 5, 6)), (0.30, (0, 0, 0)), (0.62, (0.65,) * 3)), staub), f, (0.46, 0.33, 0.20))
    dreck = b.r('MULTIPLY', b.rampe(b.r('ADD', hoehe, b.r('MULTIPLY', b.r('SUBTRACT', b.rausch(pos, 6.5, 9, 0.68), 0.5), 2.6)), (0.42, (0.92,) * 3), (0.60, (0, 0, 0))), staub)
    f = b.misch(dreck, f, (0.20, 0.128, 0.073))
    b.l.new(f, p.inputs['Base Color'])
    p.inputs['Metallic'].default_value = metall
    b.l.new(b.r('ADD', b.r('MULTIPLY', b.r('SUBTRACT', b.rausch(pos, 8, 5), 0.5), 0.35), b.r('SUBTRACT', rau, b.r('MULTIPLY', blank, 0.22))), p.inputs['Roughness'])
    b.l.new(b.k('ShaderNodeBump', {'Strength': 0.22, 'Distance': 0.012, 'Height': b.r('ADD', b.rausch(pos, 34, 7, 0.65), b.r('MULTIPLY', dreck, b.rausch(pos, 11, 8, 0.7)))}).outputs[0], p.inputs['Normal'])
    return b.m


TARN = (0.150, 0.118, 0.062)
SAND = lack('Sand', (0.50, 0.375, 0.200), tarn=TARN)
SAND2 = lack('Sand dunkler', (0.40, 0.30, 0.160), tarn=(0.125, 0.10, 0.055))
STAHL = lack('Stahl', (0.10, 0.098, 0.095), (0.45, 0.43, 0.40), 0.42, 0.7, 0.8)
GUMMI = lack('Gummi', (0.040, 0.038, 0.036), (0.13, 0.12, 0.11), 0.8, 0.0, 0.7)
KETTE = lack('Kette', (0.115, 0.10, 0.085), (0.50, 0.46, 0.41), 0.5, 0.6, 0.55)
SCHWARZ = lack('Schwarz', (0.012, 0.012, 0.013), (0.05, 0.05, 0.05), 0.35, 0.0, 0.0)
WEISS = lack('Weiss', (0.80, 0.78, 0.72), (0.5, 0.48, 0.42), 0.6, 0.0, 0.2, alt=0.8)

OLIV = lack('Oliv', (0.115, 0.120, 0.060))
PLANE = lack('Plane', (0.27, 0.225, 0.135), (0.27, 0.225, 0.135), 0.9, 0, 0.5, alt=0.2)
PLANE2 = lack('Plane 2', (0.105, 0.11, 0.065), (0.105, 0.11, 0.065), 0.9, 0, 0.5, alt=0.2)
HOLZ = lack('Holz', (0.30, 0.165, 0.075), (0.45, 0.30, 0.17), 0.7)
BETON = lack('Beton', (0.40, 0.37, 0.33), (0.52, 0.49, 0.44), 0.9)
MESSING = lack('Messing', (0.62, 0.40, 0.12), (0.85, 0.62, 0.25), 0.3, 0.9, 0.3)
SCHLAMM = lack('Schlamm', (0.20, 0.128, 0.073), (0.24, 0.16, 0.09), 0.95, 0, 0.3, alt=0.0)
ROST = lack('Rost', (0.17, 0.075, 0.035), (0.30, 0.15, 0.08), 0.85, 0.2)
HAUT = lack('Haut', (0.50, 0.29, 0.19), (0.50, 0.29, 0.19), 0.6, 0, 0, alt=0.0)


def leucht(name, farbe, staerke):
    b = Baum(name)
    b.n['Principled BSDF'].inputs['Emission Color'].default_value = (*farbe, 1)
    b.n['Principled BSDF'].inputs['Emission Strength'].default_value = staerke
    b.n['Principled BSDF'].inputs['Base Color'].default_value = (*farbe, 1)
    return b.m


SPULE = leucht('Spule', (0.20, 0.012, 1.0), 2.2)
GLAS = leucht('Glas', (0.55, 0.62, 0.70), 0.25)

# ---- Bausteine -------------------------------------------------------------------------------------------------
PANZER = bpy.data.objects.new('Panzer', None)
sc.collection.objects.link(PANZER)
TURM = bpy.data.objects.new('Turm', None)
sc.collection.objects.link(TURM)
TURM.parent = PANZER


def netz(name, bm, mat, fase=0.0, eltern=PANZER, glatt=False, segmente=2):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    me.materials.append(mat)
    o.parent = eltern
    if glatt:
        for p in me.polygons:
            p.use_smooth = True
    if fase:
        f = o.modifiers.new('Fase', 'BEVEL')
        f.width, f.segments, f.limit_method, f.angle_limit = fase, segmente, 'ANGLE', math.radians(28)
        o.modifiers.new('Normalen', 'WEIGHTED_NORMAL')
        for p in me.polygons:
            p.use_smooth = True
    return o


def block(x0, x1, y0, y1, z0, z1, mat=SAND, fase=0.02, eltern=PANZER, neig=0.0):
    """Quader; neig schiebt die Oberkante nach hinten (Anstellung)."""
    bm = bmesh.new()
    v = [bm.verts.new((x - (neig if z == z1 else 0), y, z)) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([v[i] for i in f])
    return netz('Block', bm, mat, fase, eltern)


def profil(punkte, y0, y1, mat=SAND, fase=0.03, eltern=PANZER, y1o=None):
    """Seitenansicht (x, z) quer durchgezogen."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in punkte]
    b = [bm.verts.new((x, y1, z)) for x, z in punkte]
    bm.faces.new(a)
    bm.faces.new(b)
    for i in range(len(punkte)):
        j = (i + 1) % len(punkte)
        bm.faces.new((a[i], a[j], b[j], b[i]))
    return netz('Profil', bm, mat, fase, eltern)


def schale(unten, oben, mat=SAND, fase=0.03, eltern=TURM):
    """Koerper zwischen zwei Umrissen (Punkte x, y, z)."""
    bm = bmesh.new()
    a, b = [bm.verts.new(p) for p in unten], [bm.verts.new(p) for p in oben]
    bm.faces.new(a)
    bm.faces.new(b)
    for i in range(len(a)):
        j = (i + 1) % len(a)
        bm.faces.new((a[i], a[j], b[j], b[i]))
    return netz('Schale', bm, mat, fase, eltern)


def dreh(kurve, mitte, achse, mat, eltern=PANZER, seiten=40, fase=0.0):
    """Drehkoerper: kurve = (Abstand entlang der Achse, Radius)."""
    achse = Vector(achse).normalized()
    u = achse.orthogonal().normalized()
    w = achse.cross(u)
    bm = bmesh.new()
    ringe = []
    for t, r in kurve:
        ringe.append([bm.verts.new(Vector(mitte) + achse * t + (u * math.cos(i * math.tau / seiten) + w * math.sin(i * math.tau / seiten)) * max(r, 1e-4)) for i in range(seiten)])
    for a, b in zip(ringe, ringe[1:]):
        for i in range(seiten):
            j = (i + 1) % seiten
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(ringe[0])
    bm.faces.new(ringe[-1])
    o = netz('Dreh', bm, mat, 0, eltern)
    for p in o.data.polygons:
        p.use_smooth = len(p.vertices) == 4
    o.data.set_sharp_from_angle(angle=math.radians(35))
    return o


def rohrzug(punkte, dicke, mat, eltern=PANZER, rund=True, wackel=0.0):
    """Kabel, Griffe, Schweissnaehte: ein Schlauch durch die Punkte."""
    c = bpy.data.curves.new('Zug', 'CURVE')
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.resolution_u = '3D', dicke, 3, 6
    if wackel:   # dicht unterteilen und raupenartig anschwellen lassen
        fein = []
        for a, b in zip(punkte, punkte[1:]):
            a, b = Vector(a), Vector(b)
            n = max(2, int((b - a).length / 0.022))
            fein += [a.lerp(b, k / n) for k in range(n)]
        punkte, rund = fein + [Vector(punkte[-1])], False
    q = c.splines.new('BEZIER' if rund else 'POLY')
    (q.bezier_points if rund else q.points).add(len(punkte) - 1)
    for i, v in enumerate(punkte):
        if rund:
            e = q.bezier_points[i]
            e.co, e.handle_left_type, e.handle_right_type = v, 'AUTO', 'AUTO'
        else:
            e = q.points[i]
            e.co = (*(Vector(v) + Vector((Z.uniform(-1, 1), Z.uniform(-1, 1), Z.uniform(-1, 1))) * wackel * 0.25), 1)
            e.radius = 1 + (0.45 * (i % 2) + Z.uniform(-0.2, 0.2) if wackel else 0)
    c.materials.append(mat)
    o = bpy.data.objects.new('Zug', c)
    sc.collection.objects.link(o)
    o.parent = eltern
    return o


def naht(*punkte, eltern=PANZER):
    rohrzug(punkte, 0.011, SAND2, eltern, False, 0.006)


def niete(ort, richtung, r=0.022, eltern=PANZER, mat=None):
    dreh([(0, r * 1.5), (0.006, r * 1.5), (0.007, r), (r * 0.75, r), (r * 0.95, r * 0.7)], ort, richtung, mat or STAHL, eltern, 6)


def reihe(a, b, n, richtung, r=0.020, eltern=PANZER, mat=None):
    for i in range(n):
        niete(Vector(a).lerp(Vector(b), i / (n - 1)), richtung, r, eltern, mat)


def griff(a, b, aus, dicke=0.013, eltern=PANZER):
    a, b, aus = Vector(a), Vector(b), Vector(aus)
    rohrzug([a, a + aus * 0.9, a.lerp(b, 0.12) + aus, a.lerp(b, 0.88) + aus, b + aus * 0.9, b], dicke, STAHL, eltern)


def schrift(text, ort, rechts, hoch, groesse, eltern, mat=None):
    c = bpy.data.curves.new('Schrift', 'FONT')
    c.body, c.size, c.align_x, c.align_y = text, groesse, 'CENTER', 'CENTER'
    c.materials.append(mat or WEISS)
    o = bpy.data.objects.new('Schrift', c)
    sc.collection.objects.link(o)
    o.parent = eltern
    r1, h1 = Vector(rechts).normalized(), Vector(hoch).normalized()
    from mathutils import Matrix
    o.matrix_local = Matrix.Translation(ort) @ Matrix((r1, h1, r1.cross(h1))).transposed().to_4x4()
    return o


def kanister(ort, eltern, mat, w=0.0):
    e = bpy.data.objects.new('Kanister', None)
    sc.collection.objects.link(e)
    e.parent, e.location, e.rotation_euler = eltern, ort, (0, 0, w)
    block(-0.17, 0.17, -0.085, 0.085, 0, 0.44, mat, 0.035, e)
    for s_ in (-1, 1):
        rohrzug([(-0.11, s_ * 0.088, 0.08), (0.11, s_ * 0.088, 0.35)], 0.010, mat, e, False)
        rohrzug([(0.11, s_ * 0.088, 0.08), (-0.11, s_ * 0.088, 0.35)], 0.010, mat, e, False)
    for y in (-0.045, 0, 0.045):
        rohrzug([(-0.10, y, 0.43), (-0.09, y, 0.50), (0.05, y, 0.50), (0.07, y, 0.43)], 0.011, mat, e)
    dreh([(0, 0.035), (0.06, 0.035), (0.065, 0.045), (0.09, 0.045)], (0.12, 0, 0.42), (0.3, 0, 1), STAHL, e, 14)
    return e


def rolle(a, b, r_, mat, eltern):
    """Zusammengerollte Plane mit Riemen."""
    a, b = Vector(a), Vector(b)
    l = (b - a).length
    o = dreh([(-0.01, r_ * 0.35), (0, r_ * 0.7), (0.015, r_ * 0.95)] + [(0.03 + (l - 0.06) * i / 26, r_ * (1 + 0.05 * math.sin(i * 1.9) + Z.uniform(-0.03, 0.03))) for i in range(27)] + [(l, r_ * 0.7), (l + 0.01, r_ * 0.35)], a, b - a, mat, eltern, 26)
    for t in (0.18, 0.5, 0.82):
        dreh([(0, r_ * 1.03), (0.002, r_ * 1.10), (0.035, r_ * 1.10), (0.037, r_ * 1.03)], a.lerp(b, t), b - a, GUMMI, eltern, 26)
    return o


# ---- Wanne -----------------------------------------------------------------------------------------------------
profil([(-3.7, 0.55), (-3.85, 1.15), (3.55, 1.15), (3.75, 0.86), (3.05, 0.48)], -1.12, 1.12, SAND2)
profil([(-3.95, 1.05), (-3.95, 1.52), (-1.9, 1.58), (1.55, 1.55), (3.62, 1.16), (3.80, 0.98), (3.55, 0.93)], -1.78, 1.78)
profil([(3.10, 0.40), (3.62, 0.96), (3.78, 0.93), (3.32, 0.38)], -1.10, 1.10, SAND, 0.02)          # Bugplatte
for s in (-1, 1):
    # Kotfluegel mit nach vorn gezogener Schuerze
    profil([(3.45, 1.24), (3.95, 1.06), (4.12, 0.78), (4.07, 0.75), (3.88, 0.98), (3.40, 1.16)], s * 1.10, s * 1.86, SAND, 0.012)
    # Seitenschuerzen: einzelne Platten mit Fugen
    x = 3.30
    for i in range(7):
        l = 0.98
        block(x - l + 0.025, x, s * 1.80, s * 1.90, 0.66 if i not in (0, 6) else 0.80, 1.40 - max(0, x - 1.9) * 0.16, SAND if i % 2 == 0 else SAND2, 0.018)
        for dx in (0.16, 0.80):
            dreh([(0, 0.035), (0.025, 0.035), (0.035, 0.020)], (x - dx, s * 1.90, 1.24 - max(0, x - 1.9) * 0.16), (0, s, 0), STAHL, seiten=6)
        x -= l
    # Scheinwerfer mit Schutzbuegel, Abschlepphaken
    dreh([(0, 0.11), (0.16, 0.13), (0.17, 0.115), (0.13, 0.10)], (3.38, s * 1.36, 1.36), (1, 0, 0.05), STAHL)
    dreh([(0, 0.10), (0.02, 0.0)], (3.52, s * 1.36, 1.365), (1, 0, 0.05), GLAS)
    block(3.30, 3.56, s * 1.20, s * 1.17, 1.22, 1.52, STAHL, 0.01)
    block(3.30, 3.56, s * 1.52, s * 1.55, 1.22, 1.52, STAHL, 0.01)
    block(3.30, 3.56, s * 1.17, s * 1.55, 1.52, 1.55, STAHL, 0.01)
    block(3.62, 3.90, s * 0.78, s * 0.66, 0.70, 0.90, STAHL, 0.03)
    # Spule des Schilds auf dem Kotfluegel
    dreh([(0, 0.17), (0.10, 0.17), (0.12, 0.13), (0.16, 0.13)], (2.72, s * 1.55, 1.30), (0, 0, 1), STAHL)
    dreh([(0, 0.115), (0.16, 0.115)], (2.72, s * 1.55, 1.44), (0, 0, 1), SPULE)
    dreh([(0, 0.15), (0.05, 0.13), (0.07, 0.05)], (2.72, s * 1.55, 1.60), (0, 0, 1), STAHL)
# Zusatzpanzerung auf dem Bug: Reihen von Kacheln
for j in range(2):
    for i in range(6):
        x1, y0 = 3.18 - j * 0.62, -1.02 + i * 0.345
        z = 1.55 - (x1 - 1.55) * 0.189
        bm = bmesh.new()
        ecken = [(x1, y0), (x1, y0 + 0.315), (x1 - 0.55, y0 + 0.315), (x1 - 0.55, y0)]
        u = [bm.verts.new((x, y, 1.55 - (x - 1.55) * 0.189 - 0.02)) for x, y in ecken]
        o = [bm.verts.new((x - 0.02, y, 1.55 - (x - 1.55) * 0.189 + 0.095)) for x, y in ecken]
        bm.faces.new(o)
        for a in range(4):
            bm.faces.new((u[a], u[(a + 1) % 4], o[(a + 1) % 4], o[a]))
        netz('Kachel', bm, SAND if (i + j) % 3 else SAND2, 0.016)
block(1.10, 1.75, 0.35, 0.95, 1.54, 1.63, SAND2, 0.02)
for y in (0.45, 0.62, 0.79):
    block(1.66, 1.78, y, y + 0.12, 1.60, 1.70, SCHWARZ, 0.01)
for i in range(9):
    block(-3.6 + i * 0.19, -3.5 + i * 0.19, -1.1, 1.1, 1.56, 1.61, STAHL, 0.01)

# ---- Laufwerk --------------------------------------------------------------------------------------------------
RAEDER = [2.45, 1.62, 0.79, -0.04, -0.87, -1.70, -2.53]
R_LAUF, R_ENDE = 0.36, 0.33
for s in (-1, 1):
    ym = s * 1.46
    for x in RAEDER:
        for y in (ym - 0.17, ym + 0.17):
            dreh([(-0.10, 0.10), (-0.10, 0.30), (-0.11, R_LAUF), (0.11, R_LAUF), (0.10, 0.30), (0.04, 0.27), (0.03, 0.14), (0.10, 0.12), (0.12, 0.0)], (x, y, R_LAUF + 0.09), (0, s, 0), GUMMI)
        dreh([(0, 0.29), (0.012, 0.27), (-0.03, 0.25), (-0.045, 0.14), (0.03, 0.12), (0.05, 0.06), (0.05, 0)], (x, ym + s * 0.275, R_LAUF + 0.09), (0, s, 0), SAND2)
        for i in range(8):
            w = i * math.tau / 8
            dreh([(0, 0.022), (0.02, 0.022)], (x + 0.20 * math.cos(w), ym + s * 0.245, R_LAUF + 0.09 + 0.20 * math.sin(w)), (0, s, 0), STAHL, seiten=6)
    for x, z in ((3.28, 0.72), (-3.34, 0.74)):
        dreh([(-0.26, R_ENDE), (0.26, R_ENDE), (0.27, 0.24), (0.20, 0.20), (0.22, 0.09), (0.28, 0.08), (0.28, 0)], (x, ym, z), (0, s, 0), SAND2)
    # Kette: Punkte des Wegs, dann Glied fuer Glied
    weg = []
    def bogen(cx, cz, r, von, bis, n=14):
        for i in range(n + 1):
            w = math.radians(von + (bis - von) * i / n)
            weg.append(Vector((cx + r * math.cos(w), 0, cz + r * math.sin(w))))
    bogen(3.28, 0.72, R_ENDE + 0.05, 90, -52)
    bogen(2.45, 0.45, R_LAUF + 0.05, -58, -90, 4)
    bogen(-2.53, 0.45, R_LAUF + 0.05, -90, -124, 4)
    bogen(-3.34, 0.74, R_ENDE + 0.05, -124, -270)
    weg.append(weg[0].copy())
    laenge = [0.0]
    for a, b in zip(weg, weg[1:]):
        laenge.append(laenge[-1] + (b - a).length)
    n = round(laenge[-1] / 0.165)
    bm = bmesh.new()
    for i in range(n):
        t = laenge[-1] * i / n
        k = max(j for j in range(len(laenge) - 1) if laenge[j] <= t)
        p = weg[k].lerp(weg[k + 1], (t - laenge[k]) / max(laenge[k + 1] - laenge[k], 1e-6))
        vor = (weg[k + 1] - weg[k]).normalized()
        aus = Vector((-vor.z, 0, vor.x))
        aus = -aus if aus.dot(p - Vector((0, 0, 0.72))) < 0 and k != len(weg) - 2 else aus
        if k == len(weg) - 2:
            aus = Vector((0, 0, 1))
        for q0, q1, h0, h1, br in ((-0.074, 0.074, -0.03, 0.022, 0.31), (-0.045, 0.045, 0.02, 0.060, 0.135), (-0.03, 0.03, -0.11, -0.03, 0.035)):
            for mitte in ((0,) if br != 0.135 else (-0.155, 0.155)):
                v = [bm.verts.new(p + vor * q + aus * h + Vector((0, ym + mitte + y * br, 0))) for h in (h0, h1) for q, y in ((q0, -1), (q1, -1), (q1, 1), (q0, 1))]
                for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                    bm.faces.new([v[j] for j in f])
    netz('Kette', bm, KETTE, 0.008)

# ---- Kleinteile an der Wanne -----------------------------------------------------------------------------------
def bug(x, y, h=0.0):
    """Punkt auf der schraegen Bugplatte."""
    return Vector((x + h * 0.18, y, 1.55 - (x - 1.55) * 0.189 + h))


def kettenglied(ort, rechts, hoch, eltern):
    r1, h1 = Vector(rechts).normalized(), Vector(hoch).normalized()
    n1 = r1.cross(h1)
    e = bpy.data.objects.new('Glied', None)
    sc.collection.objects.link(e)
    e.parent = eltern
    from mathutils import Matrix
    e.matrix_local = Matrix.Translation(ort) @ Matrix((r1, h1, n1)).transposed().to_4x4()
    block(-0.27, 0.27, -0.070, 0.070, 0, 0.05, KETTE, 0.010, e)
    for x in (-0.14, 0.14):
        block(x - 0.10, x + 0.10, -0.045, 0.045, 0.05, 0.085, GUMMI, 0.010, e)
    for x in (-0.29, 0.29):
        dreh([(-0.075, 0.026), (0.075, 0.026)], (x, 0, 0.025), (0, 1, 0), STAHL, e, 10)


for i in range(5):                                   # Ersatzglieder auf der unteren Bugplatte
    kettenglied(Vector((3.33 + 0.105 * i * 0.93, -0.42, 0.50 + 0.105 * i)), (0, 1, 0), (0.68, 0, 0.73), PANZER)
    kettenglied(Vector((3.33 + 0.105 * i * 0.93, 0.32, 0.50 + 0.105 * i)), (0, 1, 0), (0.68, 0, 0.73), PANZER)
for y in (-1.06, 1.06):
    naht(bug(1.6, y), bug(3.6, y))
naht(bug(1.60, -1.7), bug(1.60, 1.7))
naht((3.79, -1.7, 1.00), (3.79, 1.7, 1.00))
reihe(bug(3.50, -1.02), bug(3.50, 1.02), 14, (0.18, 0, 1), 0.021)
reihe((3.70, -1.05, 0.84), (3.70, 1.05, 0.84), 12, (0.75, 0, -0.65), 0.021)
for s in (-1, 1):
    # Schaekel, Schleppseil ueber den Bug, Leitungen der Scheinwerfer und Schildspulen
    rohrzug([(3.86, s * 0.60, 0.84), (3.98, s * 0.62, 0.72), (4.00, s * 0.72, 0.66), (3.98, s * 0.82, 0.72), (3.86, s * 0.84, 0.84)], 0.030, STAHL)
    rohrzug([bug(3.40, s * 1.28, 0.05), bug(3.15, s * 1.22, 0.03), bug(2.9, s * 1.30, 0.03), (2.74, s * 1.42, 1.36)], 0.014, GUMMI)
    rohrzug([(2.60, s * 1.55, 1.42), (2.35, s * 1.50, 1.46), (2.0, s * 1.40, 1.55), (1.5, s * 1.30, 1.62), (1.0, s * 1.22, 1.60)], 0.022, GUMMI)
    for x in (2.2, 1.7):
        block(x - 0.03, x + 0.03, s * 1.36, s * 1.50, 1.44 if x > 2 else 1.52, 1.53 if x > 2 else 1.60, STAHL, 0.006)
    for a in range(3):                               # Gitter vor dem Scheinwerfer
        rohrzug([(3.60, s * (1.24 + a * 0.12), 1.24), (3.60, s * (1.24 + a * 0.12), 1.50)], 0.009, STAHL, PANZER, False)
    for z in (1.30, 1.42):
        rohrzug([(3.60, s * 1.18, z), (3.60, s * 1.54, z)], 0.009, STAHL, PANZER, False)
    # Blinker, Rueckspiegel-Halter und Stange zum Einschaetzen der Breite
    dreh([(0, 0.05), (0.07, 0.05), (0.09, 0.03)], (3.62, s * 1.70, 1.24), (1, 0, 0.1), leucht('Blinker', (1.0, 0.25, 0.02), 1.1), seiten=18)
    rohrzug([(3.85, s * 1.80, 1.08), (3.86, s * 1.82, 1.75)], 0.010, STAHL, PANZER, False)
    dreh([(0, 0.035), (0.05, 0.04), (0.09, 0.02)], (3.86, s * 1.82, 1.73), (0, 0, 1), WEISS, seiten=14)
    reihe((3.50, s * 1.862, 1.12), (3.95, s * 1.862, 0.97), 5, (0, s, 0), 0.017)
    # Seitenschuerzen: Scharniere, Sicken, Trittbuegel, Gummilappen darunter
    x = 3.30
    for i in range(7):
        kopf = 1.40 - max(0, x - 1.9) * 0.16
        unten = 0.80 if i in (0, 6) else 0.66
        for dx in (0.16, 0.80):
            block(x - dx - 0.06, x - dx + 0.06, s * 1.90, s * 1.925, kopf - 0.045, kopf + 0.05, STAHL, 0.008)
        reihe((x - 0.08, s * 1.90, unten + 0.06), (x - 0.92, s * 1.90, unten + 0.06), 7, (0, s, 0), 0.014)
        rohrzug([(x - 0.12, s * 1.902, unten + 0.17), (x - 0.86, s * 1.902, unten + 0.17)], 0.013, SAND2 if i % 2 else SAND, PANZER, False)
        if i in (1, 4):
            griff((x - 0.32, s * 1.90, unten + 0.27), (x - 0.62, s * 1.90, unten + 0.27), (0, s * 0.075, 0), 0.015)
        bm = bmesh.new()                             # Gummilappen, unten ausgefranst und gewellt
        obenr, untenr = [], []
        for k in range(13):
            xx = x - 0.03 - 0.92 * k / 12
            obenr.append(bm.verts.new((xx, s * 1.845, unten + 0.03)))
            untenr.append(bm.verts.new((xx, s * (1.85 + 0.02 * math.sin(k * 1.7 + i)), unten - 0.15 - Z.uniform(0, 0.07))))
        for k in range(12):
            bm.faces.new((obenr[k], obenr[k + 1], untenr[k + 1], untenr[k]))
        netz('Lappen', bm, GUMMI)
        x -= 0.98
    # Werkzeug am Rand des Decks: Schaufel, Brechstange, Vorschlaghammer, Feuerloescher
    y = s * 1.80
    rohrzug([(0.95, y, 1.60), (-0.35, y, 1.62)], 0.022, HOLZ, PANZER, False)
    schale([(0.95, y - 0.02, 1.52), (1.25, y - 0.015, 1.50), (1.33, y, 1.60), (1.25, y + 0.015, 1.70), (0.95, y + 0.02, 1.68)], [(0.95, y - 0.02 + 0.03 * s, 1.53), (1.25, y - 0.015 + 0.03 * s, 1.51), (1.32, y + 0.03 * s, 1.60), (1.25, y + 0.015 + 0.03 * s, 1.69), (0.95, y + 0.02 + 0.03 * s, 1.67)], STAHL, 0.006, PANZER)
    rohrzug([(1.70, y, 1.50), (0.2, y - 0.07 * s, 1.68), (-0.1, y - 0.07 * s, 1.70)], 0.016, STAHL, PANZER, False)
    rohrzug([(-0.70, y, 1.62), (-1.75, y, 1.64)], 0.021, HOLZ, PANZER, False)
    block(-0.73, -0.58, y - 0.045, y + 0.045, 1.50, 1.76, STAHL, 0.015)
    dreh([(0, 0.04), (0.03, 0.075), (0.42, 0.075), (0.46, 0.03), (0.52, 0.03)], (-2.55, y, 1.68), (1, 0, 0), leucht('Rot', (0.35, 0.012, 0.01), 0.10) if s < 0 else OLIV, seiten=20)
    for xx in (0.6, -0.15, -1.1, -1.6, -2.42, -2.2):
        block(xx - 0.02, xx + 0.02, y - 0.10, y + 0.035, 1.53, 1.71, STAHL, 0.006)
# Schleppseil: Schlaufe quer ueber den Bug, auf der Kamera-Seite mit Oese
seil = [bug(3.30, 0.96, 0.05), bug(3.05, 0.55, 0.13), bug(3.28, 0.05, 0.05), bug(3.02, -0.45, 0.13), bug(3.30, -0.96, 0.05)]
for k in range(3):
    rohrzug([v + Vector((0.017 * math.cos(k * 2.1), 0, 0.017 * math.sin(k * 2.1))) for v in seil], 0.013, STAHL)
for y in (-0.98, 0.98):
    rohrzug([bug(3.30, y, 0.05), bug(3.38, y - 0.07, 0.05), bug(3.47, y, 0.05), bug(3.38, y + 0.07, 0.05), bug(3.30, y, 0.05)], 0.020, STAHL)
griff(bug(1.35, 0.50, 0.08), bug(1.35, 0.80, 0.08), (0.02, 0, 0.07))
for y in (0.40, 0.88):
    dreh([(-0.05, 0.03), (0.05, 0.03)], (1.12, y, 1.64), (0, 1, 0), STAHL, seiten=12)
block(3.60, 3.63, 0.62, 1.02, 1.17, 1.33, OLIV, 0.006)
schrift('M-07', (3.634, 0.82, 1.25), (0, 1, 0), (0, 0, 1), 0.145, PANZER)
# Schlammklumpen an Ketten und Schuerzen
for i in range(420):
    s = Z.choice((-1, 1))
    x = Z.uniform(-3.5, 3.7)
    r1 = 0.012 + 0.032 * Z.random() ** 3
    ort = (x, s * Z.uniform(1.18, 1.80), Z.uniform(0.02, 0.12)) if i % 3 else (Z.uniform(3.1, 3.72), s * Z.uniform(1.2, 1.74), Z.uniform(0.35, 1.05))
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r1)
    for v in bm.verts:
        v.co = v.co * (1 + 0.5 * noise.noise(v.co / r1 + Vector((i, 1, 0)))) + Vector(ort)
    netz('Klumpen', bm, SCHLAMM)

# ---- Turm ------------------------------------------------------------------------------------------------------
dreh([(0, 1.22), (0.12, 1.22)], (0, 0, 1.52), (0, 0, 1), SAND2, TURM)
links = [(1.72, 0.42), (1.42, 1.05), (0.55, 1.52), (-1.75, 1.40), (-2.35, 1.10)]
u = links + [(x, -y) for x, y in reversed(links)]
def ring(z, f, dx=0.0, spitze=0.0):
    return [(x * f + dx - (spitze if x > 1 else 0), y * f, z) for x, y in u]
schale(ring(1.63, 0.93, -0.06), ring(1.86, 1.0), SAND2, 0.02)
schale(ring(1.86, 1.0), ring(2.42, 0.86, -0.12, 0.42), SAND, 0.03)
# schraege Zusatzplatten vorn
for s in (-1, 1):
    schale([(1.80, s * 0.46, 1.84), (1.48, s * 1.12, 1.84), (0.58, s * 1.60, 1.84), (0.55, s * 1.50, 1.84), (1.40, s * 1.02, 1.84), (1.70, s * 0.42, 1.84)],
           [(1.26, s * 0.46, 2.36), (0.98, s * 1.00, 2.36), (0.38, s * 1.36, 2.36), (0.36, s * 1.26, 2.36), (0.92, s * 0.92, 2.36), (1.18, s * 0.42, 2.36)], SAND, 0.016)
# Blende und Rohr
NEIG = math.radians(8)
ROHR = bpy.data.objects.new('Rohr', None)
sc.collection.objects.link(ROHR)
ROHR.parent = TURM
ROHR.location = (1.15, 0, 2.06)
ROHR.rotation_euler = (0, -NEIG, 0)
schale([(0.15, -0.40, -0.26), (0.15, 0.40, -0.26), (0.15, 0.40, 0.27), (0.15, -0.40, 0.27)], [(0.78, -0.24, -0.17), (0.78, 0.24, -0.17), (0.78, 0.24, 0.17), (0.78, -0.24, 0.17)], SAND2, 0.03, ROHR)
r = 0.118
dreh([(0.6, 0.17), (1.0, 0.16), (1.02, r + 0.012), (1.95, r + 0.008), (1.96, r + 0.03), (2.02, r + 0.03), (2.03, r + 0.006), (2.35, r + 0.004), (2.42, 0.185), (2.98, 0.185), (3.05, r + 0.002),
      (3.55, r), (3.56, r + 0.022), (3.62, r + 0.022), (3.63, r - 0.004), (4.40, r - 0.010), (4.42, r + 0.052), (4.88, r + 0.052), (4.90, r + 0.020), (4.90, 0.075), (4.55, 0.072)], (0, 0, 0), (1, 0, 0), SAND, ROHR)
dreh([(4.60, 0.0), (4.61, 0.0725)], (0, 0, 0), (1, 0, 0), SCHWARZ, ROHR)
for x in (4.52, 4.68):
    for s in (-1, 1):
        block(x, x + 0.09, s * 0.172, s * 0.150, -0.055, 0.055, SCHWARZ, 0.004, ROHR)
block(0.62, 0.92, -0.38, -0.27, -0.02, 0.10, STAHL, 0.01, ROHR)
# Turmdach: Kuppeln, Luke, MG, Optik, Nebelwerfer, Antennen, Staukorb
dreh([(0, 0.42), (0.15, 0.40), (0.17, 0.34), (0.23, 0.31), (0.25, 0.0)], (-0.35, -0.55, 2.41), (0, 0, 1), SAND2, TURM)
for i in range(8):
    w = i * math.tau / 8
    o = block(-0.07, 0.07, -0.05, 0.05, 0, 0.09, SCHWARZ, 0.01, TURM)
    o.location, o.rotation_euler = (-0.35 + 0.37 * math.cos(w), -0.55 + 0.37 * math.sin(w), 2.50), (0, 0, w)
dreh([(0, 0.33), (0.08, 0.32), (0.11, 0.28), (0.12, 0)], (-0.35, 0.55, 2.41), (0, 0, 1), SAND2, TURM)
block(0.30, 0.72, 0.42, 0.80, 2.40, 2.68, SAND2, 0.03, TURM)
block(0.70, 0.735, 0.48, 0.74, 2.47, 2.63, GLAS, 0.005, TURM)
dreh([(0, 0.05), (0.32, 0.045)], (0.02, -0.55, 2.60), (0, 0, 1), STAHL, TURM)
block(-0.35, 0.35, -0.61, -0.49, 2.86, 3.02, STAHL, 0.015, TURM)
dreh([(0, 0.045), (0.30, 0.045), (0.31, 0.026), (1.02, 0.024), (1.03, 0.038), (1.14, 0.038)], (0.34, -0.55, 2.95), (1, 0, 0.10), STAHL, TURM, 20)
block(-0.10, 0.18, -0.80, -0.61, 2.80, 3.00, SAND2, 0.02, TURM)
for s in (-1, 1):
    for i in range(4):
        dreh([(0, 0.055), (0.26, 0.055), (0.26, 0.042), (0.10, 0.04)], (0.10 - i * 0.16, s * (1.36 + 0.012 * i), 2.16), (0.55, s * 0.75, 0.42), STAHL, TURM, 20)
    block(-1.55, -0.72, s * 1.36, s * 1.52, 1.92, 2.26, SAND2, 0.02, TURM)
    dreh([(0, 0.035), (0.10, 0.03), (0.12, 0.012), (1.9, 0.004)], (-1.75, s * 0.95, 2.36), (-0.10, 0, 1), STAHL, TURM, 10)
for z in (1.95, 2.12, 2.30):
    block(-2.95, -2.05, -1.25, 1.25, z, z + 0.03, STAHL, 0.005, TURM)
for i in range(6):
    block(-2.95, -2.91, -1.25 + i * 0.49, -1.21 + i * 0.49, 1.95, 2.33, STAHL, 0.005, TURM)
for y0, y1, h, m in ((-1.15, -0.45, 0.36, GUMMI), (-0.40, 0.35, 0.44, SAND2), (0.40, 1.15, 0.34, GUMMI)):
    block(-2.88, -2.25, y0, y1, 1.99, 1.99 + h, m, 0.06, TURM)
# Stern an der Turmseite
def stern(mitte, rechts, hoch, r):
    bm = bmesh.new()
    p = [bm.verts.new(Vector(mitte) + (Vector(rechts) * math.sin(i * math.pi / 5) + Vector(hoch) * math.cos(i * math.pi / 5)) * (r if i % 2 == 0 else r * 0.40)) for i in range(10)]
    bm.faces.new(p)
    return netz('Stern', bm, WEISS, 0, TURM)
for s in (-1, 1):
    a, b, c = Vector((1.48, s * 1.12, 1.84)), Vector((0.58, s * 1.60, 1.84)), Vector((0.98, s * 1.00, 2.36))
    quer = (a - b).normalized()
    hoch = (c - a - quer * (c - a).dot(quer)).normalized()
    norm = quer.cross(hoch).normalized()
    norm *= 0.014 if norm.y * s > 0 else -0.014
    stern((a + b) / 2 + quer * -0.08 + hoch * 0.27 + norm, quer, hoch, 0.20)
# ---- Kleinteile am Turm ------------------------------------------------------------------------------------------
for s in (-1, 1):
    a, b, c, d = Vector((1.48, s * 1.12, 1.84)), Vector((0.58, s * 1.60, 1.84)), Vector((0.38, s * 1.36, 2.36)), Vector((0.98, s * 1.00, 2.36))
    n1 = (b - a).cross(d - a).normalized()
    n1 = n1 if n1.y * s > 0 else -n1
    reihe(a.lerp(d, 0.10) + (b - a) * 0.06, a.lerp(d, 0.92) + (b - a) * 0.06, 4, n1, 0.020, TURM)
    reihe(b.lerp(c, 0.10) - (b - a) * 0.06, b.lerp(c, 0.92) - (b - a) * 0.08, 4, n1, 0.020, TURM)
    v0, v1, v2, v3 = Vector((1.80, s * 0.46, 1.84)), Vector((1.48, s * 1.12, 1.84)), Vector((0.98, s * 1.00, 2.36)), Vector((1.26, s * 0.46, 2.36))
    n2 = (v1 - v0).cross(v3 - v0).normalized()
    n2 = n2 if n2.x > 0 else -n2
    for t in (0.12, 0.88):
        reihe(v0.lerp(v1, 0.1).lerp(v3.lerp(v2, 0.1), t), v0.lerp(v1, 0.9).lerp(v3.lerp(v2, 0.9), t), 5, n2, 0.018, TURM)
    naht(a + n1 * 0.004, d + n1 * 0.004, eltern=TURM)
    # Seite hinten: Halterahmen mit Kanistern, Ersatzglieder, Griffe, Naehte
    for t in range(3):
        kanister((-0.20 - t * 0.40, s * 1.60, 1.88), TURM, OLIV if t != 1 else SAND2)
    for z in (1.86, 2.10):
        rohrzug([(0.05, s * 1.50, z), (0.05, s * 1.72, z), (-1.28, s * 1.72, z), (-1.28, s * 1.46, z)], 0.014, STAHL, TURM, False)
    griff((0.20, s * 1.36, 2.38), (-0.20, s * 1.34, 2.38), (0, s * 0.02, 0.09), 0.013, TURM)
    griff((-0.9, s * 1.28, 2.38), (-1.3, s * 1.26, 2.38), (0, s * 0.02, 0.09), 0.013, TURM)
    naht((0.35, s * 1.31, 2.425), (-1.62, s * 1.20, 2.425), eltern=TURM)
    for i in range(3):
        rohrzug([(-0.30 - i * 0.13, s * 1.42, 2.12), (-0.55 - i * 0.05, s * 1.50, 2.02), (-0.75, s * 1.46, 1.95)], 0.008, GUMMI, TURM)
# Dach: Schrauben um die Kuppeln, Luke des Kommandanten offen, Griffe, Hebeoesen, Lufteinlass, Windmesser
for my in (-0.55, 0.55):
    for i in range(14):
        w = i * math.tau / 14
        niete((-0.35 + 0.46 * math.cos(w), my + 0.46 * math.sin(w), 2.42), (0, 0, 1), 0.015, TURM)
o = dreh([(0, 0.30), (0.05, 0.30), (0.08, 0.24), (0.09, 0)], (0, 0, 0), (0, 0, 1), SAND2, TURM)
o.location, o.rotation_euler = (-0.80, 0.55, 2.80), (0, math.radians(-78), 0)
for x, y in ((0.9, 0.72), (0.9, -0.72), (-1.6, 0.9), (-1.6, -0.9)):
    rohrzug([(x - 0.07, y, 2.41), (x - 0.06, y, 2.50), (x, y, 2.54), (x + 0.06, y, 2.50), (x + 0.07, y, 2.41)], 0.020, STAHL, TURM)
block(-1.45, -1.05, -0.35, 0.35, 2.41, 2.53, SAND2, 0.02, TURM)
for i in range(7):
    block(-1.42, -1.08, -0.31 + i * 0.095, -0.29 + i * 0.095, 2.53, 2.55, SCHWARZ, 0.002, TURM)
rohrzug([(-1.5, 0.0, 2.42), (-1.5, 0.0, 2.95)], 0.018, STAHL, TURM, False)
dreh([(0, 0.05), (0.03, 0.055), (0.05, 0.02), (0.10, 0.02), (0.11, 0.05), (0.14, 0.045)], (-1.5, 0, 2.93), (0, 0, 1), SAND2, TURM, 18)
# Zieloptik: Klappe, Schrauben, Rand, Kabel
block(0.66, 0.80, 0.40, 0.82, 2.665, 2.70, SAND2, 0.008, TURM)
for y, z in ((0.45, 2.44), (0.77, 2.44), (0.45, 2.65), (0.77, 2.65)):
    niete((0.725, y, z), (1, 0, 0), 0.012, TURM)
rohrzug([(0.32, 0.80, 2.50), (0.15, 0.92, 2.44), (-0.05, 0.86, 2.43), (-0.12, 0.75, 2.45)], 0.013, GUMMI, TURM)
# Kommandanten-MG: Schutzschild, Kasten, Gurt, Griffe
for y0, y1 in ((-0.90, -0.60), (-0.50, -0.20)):
    block(0.36, 0.385, y0, y1, 2.78, 3.18, SAND, 0.008, TURM, 0.06)
    reihe((0.39, y0 + 0.04, 2.83), (0.36, y0 + 0.04, 3.12), 3, (1, 0, 0), 0.012, TURM)
    reihe((0.39, y1 - 0.04, 2.83), (0.36, y1 - 0.04, 3.12), 3, (1, 0, 0), 0.012, TURM)
for i in range(11):
    t = i / 10
    dreh([(0, 0.011), (0.09, 0.011), (0.10, 0.008), (0.13, 0.002)], (0.05, -0.62 + 0.07 * t, 2.99 + 0.06 * math.sin(t * 3.1)), (1, 0, 0), MESSING, TURM, 8)
# Ladeschuetzen-MG auf der Kamera-Seite
rohrzug([(-0.02, 0.62, 2.50), (-0.02, 0.62, 2.78)], 0.026, STAHL, TURM, False)
block(-0.28, 0.24, 0.575, 0.665, 2.78, 2.90, STAHL, 0.012, TURM)
dreh([(0, 0.03), (0.22, 0.03), (0.23, 0.017), (0.72, 0.015), (0.73, 0.026), (0.80, 0.026)], (0.24, 0.62, 2.85), (1, 0, 0.13), STAHL, TURM, 16)
block(-0.10, 0.12, 0.665, 0.80, 2.72, 2.90, OLIV, 0.015, TURM)
# Kommandant in der offenen Luke: Oberkoerper, Helm mit Brille und Kopfhoerern
K = (-0.42, 0.55)
schale([(K[0] - 0.13, K[1] - 0.20, 2.45), (K[0] + 0.13, K[1] - 0.20, 2.45), (K[0] + 0.13, K[1] + 0.20, 2.45), (K[0] - 0.13, K[1] + 0.20, 2.45)],
       [(K[0] - 0.09, K[1] - 0.17, 2.90), (K[0] + 0.10, K[1] - 0.17, 2.90), (K[0] + 0.10, K[1] + 0.17, 2.90), (K[0] - 0.09, K[1] + 0.17, 2.90)], PLANE2, 0.06)
for t in (-1, 1):
    rohrzug([(K[0], K[1] + t * 0.17, 2.84), (K[0] + 0.08, K[1] + t * 0.27, 2.66), (K[0] + 0.30, K[1] + t * 0.20, 2.60)], 0.055, PLANE2, TURM)
    dreh([(0, 0.03), (0.02, 0.05), (0.07, 0.045), (0.09, 0.02)], (K[0] + 0.28, K[1] + t * 0.20, 2.60), (1, 0, 0), GUMMI, TURM, 12)
    for z in (2.62, 2.74):
        block(K[0] + 0.10, K[0] + 0.155, K[1] + t * 0.09 - 0.05, K[1] + t * 0.09 + 0.05, z, z + 0.09, OLIV, 0.012, TURM)
dreh([(0, 0.055), (0.10, 0.055)], (K[0] + 0.01, K[1], 2.88), (0, 0, 1), HAUT, TURM, 16)
dreh([(0, 0.03), (0.02, 0.07), (0.08, 0.088), (0.15, 0.092), (0.20, 0.08)], (K[0] + 0.025, K[1], 2.94), (0, 0, 1), HAUT, TURM, 20)
dreh([(0, 0.128), (0.03, 0.130), (0.09, 0.118), (0.14, 0.085), (0.165, 0.04), (0.17, 0)], (K[0] + 0.005, K[1], 3.065), (0.05, 0, 1), SAND2, TURM, 24)
block(K[0] + 0.095, K[0] + 0.135, K[1] - 0.075, K[1] + 0.075, 3.045, 3.10, SCHWARZ, 0.015, TURM)
for t in (-1, 1):
    dreh([(0, 0.045), (0.035, 0.040)], (K[0] + 0.01, K[1] + t * 0.10, 3.04), (0, t, 0), SCHWARZ, TURM, 16)
# Staukorb: Planen, Rucksaecke, Munitionskisten, Helm
rolle((-2.62, -1.2, 2.55), (-2.62, 1.2, 2.55), 0.15, PLANE, TURM)
rolle((-2.40, -0.9, 2.74), (-2.40, 0.75, 2.74), 0.11, PLANE2, TURM)
for y, m in ((-1.35, PLANE2), (1.38, PLANE), (1.05, PLANE2)):
    block(-2.75, -2.38, y - 0.16, y + 0.16, 1.98, 2.40, m, 0.09, TURM)
    block(-2.70, -2.44, y + 0.13, y + 0.24, 2.05, 2.25, m, 0.04, TURM)
for i in range(3):
    kanister((-2.05 - i * 0.27, 1.52, 1.92), TURM, OLIV, math.pi / 2)
for y in (-0.95, -0.35, 0.3, 0.9):
    rohrzug([(-2.96, y, 1.98), (-2.93, y, 2.50), (-2.66, y, 2.72), (-2.40, y, 2.60)], 0.012, GUMMI, TURM)
# Federn der Antennenfuesse, Wimpel
for s in (-1, 1):
    rohrzug([(-1.75 + 0.032 * math.cos(k * 0.9), s * 0.95 + 0.032 * math.sin(k * 0.9), 2.42 + k * 0.006) for k in range(36)], 0.008, STAHL, TURM)
bm = bmesh.new()
g = [[bm.verts.new((-1.905 - 0.040 * u, 0.95 - 0.0 + 0.035 * math.sin(u * 0.95), 3.86 - w * 0.075 * (1 - u / 13))) for w in range(4)] for u in range(12)]
for u in range(11):
    for w in range(3):
        bm.faces.new((g[u][w], g[u + 1][w], g[u + 1][w + 1], g[u][w + 1]))
netz('Wimpel', bm, leucht('Wimpel', (0.10, 0.012, 0.45), 0.25), 0, TURM, True)
# Rohr: Schellen, Schrauben, Abschussringe, russige Muendung, Nummer auf der Blende
for x in (1.25, 1.62, 2.20, 3.25, 3.95):
    dreh([(0, r + 0.004), (0.002, r + 0.020), (0.045, r + 0.020), (0.047, r + 0.004)], (x, 0, 0), (1, 0, 0), STAHL, ROHR, 30)
    block(x, x + 0.045, r + 0.012, r + 0.055, -0.03, 0.03, STAHL, 0.006, ROHR)
for x in (3.10, 3.19, 3.28 + 0.08, 3.45):
    dreh([(0, r + 0.001), (0.001, r + 0.005), (0.04, r + 0.005), (0.041, r + 0.001)], (x, 0, 0), (1, 0, 0), WEISS, ROHR, 30)
russ = lack('Russ', (0.055, 0.047, 0.04), (0.20, 0.17, 0.13), 0.75)
dreh([(0, r + 0.0535), (0.20, r + 0.0535), (0.22, r + 0.022)], (4.68, 0, 0), (1, 0, 0), russ, ROHR, 40)
rohrzug([(0.55, 0.20, 0.17), (0.75, 0.22, 0.10), (0.98, 0.15, 0.06)], 0.012, GUMMI, ROHR)
for y in (-0.33, -0.12, 0.12, 0.33):
    for z in (-0.20, 0.20):
        niete((0.155 + 0.24 * 0.5, y * 0.86, z * 0.86), (1, 0, 0), 0.020, ROHR)
# Tarnnetz: Tuchfetzen auf Schnur, ueber Turmkante, Staukorb und Rohr
def fetzen(ort, normal, eltern, groesse):
    n1 = Vector(normal).normalized()
    u = n1.orthogonal().normalized()
    w = n1.cross(u)
    d = Z.uniform(0, math.tau)
    u, w = u * math.cos(d) + w * math.sin(d), w * math.cos(d) - u * math.sin(d)
    v = [Vector(ort) + u * x * groesse + w * y * groesse + n1 * Z.uniform(0, 0.035) for x, y in ((-1, -0.35), (-0.2, -0.5), (1, -0.25), (0.8, 0.4), (0.1, 0.25), (-0.9, 0.45))]
    NETZE[Z.randrange(3)][eltern].append(v)
from collections import defaultdict
NETZE = [defaultdict(list) for _ in range(3)]
for i in range(520):                                 # Rohr
    w = Z.uniform(0, math.tau)
    x = Z.uniform(1.05, 2.35)
    aus1 = Vector((0, math.cos(w), math.sin(w)))
    haeng = 0.16 * Z.random() if aus1.z < -0.2 else 0
    fetzen(Vector((x, 0, 0)) + aus1 * (r + 0.035 + haeng), aus1, ROHR, 0.045)
for i in range(1500):                                # Dachkante beider Seiten bis nach hinten
    s, x = Z.choice((1, 1, -1)), Z.uniform(-1.75, 0.10)
    t = Z.random() ** 1.6
    y = 1.36 - 0.05 * (0.4 - x) + 0.16 * t
    fetzen((x, s * (y + 0.02), 2.44 - 0.26 * t * (0.6 + 0.4 * math.sin(x * 9))), (0, s, 0.5), TURM, 0.050)
for i in range(700):
    y = Z.uniform(-1.2, 1.2)
    w = Z.uniform(-0.4, 2.4)
    fetzen((-2.62 - 0.17 * math.cos(w), y, 2.55 + 0.17 * math.sin(w)), (-math.cos(w), 0, math.sin(w)), TURM, 0.050)
for liste, m in zip(NETZE, (PLANE2, lack('Netz', (0.21, 0.165, 0.080), (0.21, 0.165, 0.08), 0.9, 0, 0.3, alt=0), lack('Netz 2', (0.075, 0.085, 0.040), (0.075, 0.085, 0.040), 0.9, 0, 0.3, alt=0))):
    for eltern, stuecke in liste.items():
        bm = bmesh.new()
        for v in stuecke:
            bm.faces.new([bm.verts.new(q) for q in v])
        me = bpy.data.meshes.new('Netz')
        bm.to_mesh(me)
        me.materials.append(m)
        o = bpy.data.objects.new('Netz', me)
        o.parent = eltern
        sc.collection.objects.link(o)
TURM.rotation_euler = (0, 0, math.radians(7))

# ---- Schildwand (dieselbe Form wie im Spiel: W3DShieldFx.cpp) ---------------------------------------------------
REICH, HALB, HOCH, WINKEL, QUER = 6.75, 3.05, 3.50, 1.02, 15.0
wabe = HALB * WINKEL / (QUER / 2)
hoch_w = HOCH / wabe
TREFFER = (3.5, 0.56 * hoch_w)


def wand(x, y):
    w, h = x / (QUER / 2) * WINKEL, y / hoch_w
    lehne = math.cos(h * 0.60)
    return Vector((REICH * math.cos(w) * lehne, HALB * 1.12 * math.sin(w) * lehne, 0.03 + HOCH * h))


def energie(name, farbe, deckung):
    b = Baum(name)
    b.n.clear()
    b.k('ShaderNodeOutputMaterial', {0: b.k('ShaderNodeMixShader', {0: deckung, 1: b.k('ShaderNodeBsdfTransparent').outputs[0], 2: b.k('ShaderNodeEmission', {0: (*farbe, 1), 1: 1.0}).outputs[0]}).outputs[0]})
    return b.m


SCHILD = []
for zeile in range(-1, int(hoch_w / 0.866) + 2):
    for spalte in range(-8, 9):
        cx, cy = spalte + 0.5 * (zeile % 2), zeile * 0.8660254 + 0.35
        mx, my = cx / (QUER / 2), cy / hoch_w
        ex, ey = max(abs(mx) - 0.55, 0) / 0.45, max(my - 0.50, 0) / 0.50
        if math.hypot(ex, ey) > 0.93 or my < 0:
            continue
        d = math.hypot(cx - TREFFER[0], cy - TREFFER[1]) / (QUER / 2)
        welle = math.exp(-((d - 0.52) / 0.13) ** 2)
        lit = min(1.0, 0.20 + 1.0 * math.exp(-d * d / 0.060) + 0.24 * welle)
        weiss = min(1.0, math.exp(-d * d / 0.012))
        rand = 0.040 + 0.040 * lit
        aussen = [(cx + 0.5774 * math.cos(math.radians(60 * k + 30)), cy + 0.5774 * math.sin(math.radians(60 * k + 30))) for k in range(6)]
        innen = [(cx + (x - cx) * (1 - 2 * rand), cy + (y - cy) * (1 - 2 * rand)) for x, y in aussen]
        fein = 5
        def seite(q):
            return [(q[k][0] + (q[(k + 1) % 6][0] - q[k][0]) * t / fein, q[k][1] + (q[(k + 1) % 6][1] - q[k][1]) * t / fein) for k in range(6) for t in range(fein)]
        A, I = seite(aussen), seite(innen)
        bm = bmesh.new()
        va, vi = [bm.verts.new(wand(*p)) for p in A], [bm.verts.new(wand(*p)) for p in I]
        for k in range(len(A)):
            j = (k + 1) % len(A)
            bm.faces.new((va[k], va[j], vi[j], vi[k]))
        f = tuple(a + (b - a) * weiss * 0.8 for a, b in zip((0.21 + 0.05 * lit, 0.013 + 0.05 * lit, 1.0), (0.80, 0.62, 1.0)))
        SCHILD.append(netz('Rand', bm, energie('Rand', f, min(1.0, 0.44 + 0.75 * lit)), 0, None))
        if Z.random() < 0.55:                        # feine Schaltlinien in manchen Waben
            q = [wand(cx + (x - cx) * 0.80, cy + (y - cy) * 0.80) for x, y in aussen]
            n_ = Z.randrange(3, 7)
            SCHILD.append(rohrzug(q[:n_] if n_ < 6 else q + q[:1], 0.0048, energie('Fein', (0.30, 0.10, 1.0), 0.65), None, False))
        bm = bmesh.new()
        m = bm.verts.new(wand(cx, cy))
        vi = [bm.verts.new(wand(*p)) for p in I]
        for k in range(len(I)):
            bm.faces.new((m, vi[k], vi[(k + 1) % len(I)]))
        f = tuple(a + (b - a) * weiss * 0.75 for a, b in zip((0.17, 0.010, 1.0), (0.80, 0.62, 1.0)))
        SCHILD.append(netz('Flaeche', bm, energie('Flaeche', f, min(1.0, 0.012 + 0.95 * max(lit - 0.24, 0) ** 1.25)), 0, None))
for o in SCHILD:
    o.visible_shadow = False
p = wand(*TREFFER)
lampe = bpy.data.lights.new('Treffer', 'POINT')
lampe.energy, lampe.color, lampe.shadow_soft_size = 260, (0.22, 0.06, 1.0), 0.3
lo = bpy.data.objects.new('Treffer', lampe)
sc.collection.objects.link(lo)
lo.location = p + Vector((-0.8, 0, 0.2))

# Funken vom Einschlag, nach aussen weg vom Panzer
funke = leucht('Funke', (1.0, 0.42, 0.08), 1.9)
aussen = (wand(TREFFER[0], TREFFER[1]) - Vector((2.5, 0, 1.6))).normalized()
for i in range(34):
    v = (aussen * Z.uniform(0.1, 0.9) + Vector((Z.gauss(0, 1), Z.gauss(0, 1), Z.gauss(0.25, 1))) * 0.75).normalized()
    a, l, d = Z.uniform(0.10, 0.75) , Z.uniform(0.08, 0.36), Z.uniform(0.008, 0.017)
    dreh([(0, d * 0.3), (l * 0.8, d), (l, 0.001)], p + v * a, v, funke, None, 6).visible_shadow = False

# ---- Boden, Steine ---------------------------------------------------------------------------------------------
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=420, y_segments=420, size=60)
for v in bm.verts:
    q = v.co
    h = 0.10 * noise.fractal(q * 0.35, 1, 2, 5) + 0.030 * noise.fractal(q * 2.6, 1, 2, 4)
    spur = max(0.0, 1 - abs(abs(q.y) - 1.46) / 0.42) if q.x < 3.4 else 0.0
    nah = max(0.0, 1 - max(abs(q.x) - 4.5, abs(q.y) - 2.2, 0) / 2.0)
    v.co.z = h * (1 - 0.85 * nah) - 0.035 * min(spur * 2, 1) + (0.02 * math.sin(q.x * 38) * min(spur * 2, 1) if q.x < -3.6 else 0)
b = Baum('Boden')
pr = b.n['Principled BSDF']
g = b.k('ShaderNodeNewGeometry').outputs['Position']
f = b.misch(b.rampe(b.rausch(g, 0.7, 9), (0.35, (0, 0, 0)), (0.65, (1, 1, 1))), (0.33, 0.215, 0.13), (0.50, 0.36, 0.23))
f = b.misch(b.rampe(b.rausch(g, 17, 6, 0.7), (0.40, (0.55,) * 3), (0.60, (0,) * 3)), f, (0.24, 0.165, 0.11))
b.l.new(f, pr.inputs['Base Color'])
pr.inputs['Roughness'].default_value = 0.95
b.l.new(b.k('ShaderNodeBump', {'Strength': 0.65, 'Distance': 0.05, 'Height': b.rausch(g, 14, 9, 0.68)}).outputs[0], pr.inputs['Normal'])
netz('Boden', bm, b.m, 0, None, True)
bm = bmesh.new()
for i in range(2600):
    x, y = Z.uniform(-14, 13), Z.uniform(-12, 12)
    if abs(x) < 4.4 and abs(y) < 2.2:
        continue
    r = 0.018 + 0.075 * Z.random() ** 5
    vor = len(bm.verts)
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
    bm.verts.ensure_lookup_table()
    s = Vector((Z.uniform(0.7, 1.4), Z.uniform(0.7, 1.4), Z.uniform(0.45, 0.8)))
    for v in bm.verts[vor:]:
        q = v.co * (1 + 0.45 * noise.noise(v.co / r + Vector((i, 0, 0))))
        v.co = Vector((q.x * s.x + x, q.y * s.y + y, q.z * s.z + r * 0.15 + 0.10 * noise.fractal(Vector((x, y, 0)) * 0.35, 1, 2, 5)))
netz('Steine', bm, lack('Stein', (0.36, 0.27, 0.20), (0.55, 0.45, 0.35), 0.9), 0, None)

# ---- Schlachtfeld ------------------------------------------------------------------------------------------------
KAMERA = Vector((12.3, 7.9, 2.05))
BLICK = (Vector((2.75, 0.35, 1.72)) - KAMERA).normalized()
RECHTS = BLICK.cross(Vector((0, 0, 1))).normalized()


def platz(tiefe, quer):
    """Punkt am Boden: Abstand von der Kamera und seitlich (rechts +)."""
    q = KAMERA + Vector((BLICK.x, BLICK.y, 0)).normalized() * tiefe + RECHTS * quer
    return Vector((q.x, q.y, 0))


def wolke(ort, breit, hoch, farbe, dunkel, dichte, saat, form='rund', kraft=1.0, fein=3.0):
    """Rauch, Staub, Feuer als Bildflaeche mit Rauschen, der Kamera zugewandt."""
    b = Baum('Wolke')
    b.n.clear()
    uv = b.k('ShaderNodeTexCoord').outputs['UV']
    xyz = b.k('ShaderNodeSeparateXYZ', {0: uv})
    x, y = xyz.outputs['X'], xyz.outputs['Y']
    n1 = b.rausch(b.k('ShaderNodeMapping', {0: uv, 1: (saat, saat * 1.7, 0), 3: (fein * breit / hoch, fein, 1)}).outputs[0], 1.0, 10, 0.62)
    if form == 'saeule':                             # unten schmal, nach oben breiter und vom Wind schraeg gezogen
        mitte = b.r('ADD', 0.28, b.r('MULTIPLY', b.r('POWER', y, 1.4), 0.36))
        weite = b.r('ADD', 0.06, b.r('MULTIPLY', y, 0.24))
        d = b.r('DIVIDE', b.r('ABSOLUTE', b.r('SUBTRACT', x, mitte)), weite)
        d = b.r('MAXIMUM', d, b.r('MULTIPLY', b.r('SUBTRACT', y, 0.55), 2.2))
    else:
        d = b.r('MULTIPLY', b.r('SQRT', b.r('ADD', b.r('POWER', b.r('SUBTRACT', x, 0.5), 2.0), b.r('POWER', b.r('SUBTRACT', y, 0.5), 2.0))), 2.0)
    a = b.r('SUBTRACT', b.r('ADD', b.r('SUBTRACT', 1.0, d), b.r('MULTIPLY', n1, 1.5)), 0.78)
    a = b.r('MULTIPLY', b.rampe(a, (0.0, (0, 0, 0)), (0.55, (1, 1, 1))), dichte)
    licht = b.rausch(b.k('ShaderNodeMapping', {0: uv, 1: (saat + 0.03, saat * 1.7 - 0.03, 0), 3: (fein * 1.4 * breit / hoch, fein * 1.4, 1)}).outputs[0], 1.0, 10, 0.62)
    f = b.misch(b.rampe(licht, (0.36, (0, 0, 0)), (0.64, (1, 1, 1))), dunkel, farbe)
    b.k('ShaderNodeOutputMaterial', {0: b.k('ShaderNodeMixShader', {0: a, 1: b.k('ShaderNodeBsdfTransparent').outputs[0], 2: b.k('ShaderNodeEmission', {0: f, 1: kraft}).outputs[0]}).outputs[0]})
    me = bpy.data.meshes.new('Wolke')
    hv = Vector((0, 0, 1))
    c = Vector(ort)
    me.from_pydata([c - RECHTS * breit / 2, c + RECHTS * breit / 2, c + RECHTS * breit / 2 + hv * hoch, c - RECHTS * breit / 2 + hv * hoch], [], [(0, 1, 2, 3)])
    uvl = me.uv_layers.new()
    for li, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uvl.data[li].uv = q
    me.materials.append(b.m)
    o = bpy.data.objects.new('Wolke', me)
    sc.collection.objects.link(o)
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    return o


def ruine(ort, b_, t_, h_, w, saat):
    """Zerschossenes Haus: Mauern aus Steinen mit Fensterloechern, oben unregelmaessig abgebrochen."""
    zz = random.Random(saat)
    e = bpy.data.objects.new('Ruine', None)
    sc.collection.objects.link(e)
    e.location, e.rotation_euler = ort, (0, 0, w)
    bm = bmesh.new()
    st = 0.42
    for (ax, ay), (bx, by) in (((0, 0), (b_, 0)), ((b_, 0), (b_, t_)), ((b_, t_), (0, t_)), ((0, t_), (0, 0))):
        l = math.dist((ax, ay), (bx, by))
        n = int(l / st)
        dx, dy = (bx - ax) / l, (by - ay) / l
        for i in range(n):
            krone = h_ * (0.50 + 0.62 * abs(noise.noise(Vector((i * 0.21 + saat, ax + ay, saat)))) + 0.2 * zz.random())
            for j in range(int(h_ / st) + 1):
                z = j * st
                if z > krone or (i % 7 in (2, 3, 4) and j % 8 in (3, 4, 5, 6)):
                    continue
                m = Vector((ax + dx * (i + 0.5) * st, ay + dy * (i + 0.5) * st, z))
                h2 = st * 0.49
                v = [bm.verts.new(m + Vector((dx * a * h2 - dy * c * 0.14, dy * a * h2 + dx * c * 0.14, k * st * 0.98))) for k in (0, 1) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                    bm.faces.new([v[q] for q in f])
    netz('Ruine', bm, LEHM, 0, e)
    for i in range(3):
        rohrzug([(zz.uniform(0, b_), zz.uniform(0, t_), 0), (zz.uniform(0, b_), zz.uniform(0, t_), h_ * 1.05)], 0.07, HOLZ, e, False)


LEHM = lack('Lehm', (0.52, 0.40, 0.27), (0.60, 0.48, 0.34), 0.95, alt=0.6)
ruine(platz(62, 11.5), 13, 9, 8.5, 0.9, 3)
ruine(platz(70, 24), 10, 9, 6.5, 0.5, 8)
ruine(platz(80, -14), 16, 9, 7.5, 1.1, 5)
ruine(platz(66, -29), 9, 8, 9.5, 0.7, 12)
# Wrack mit Feuer und schwarzer Rauchsaeule
w0 = platz(44, 4.2)
e = bpy.data.objects.new('Wrack', None)
sc.collection.objects.link(e)
e.location, e.rotation_euler = w0, (0.05, 0.03, 2.2)
profil([(-3.2, 0.3), (-3.3, 1.2), (1.4, 1.35), (3.0, 0.9), (2.6, 0.3)], -1.5, 1.5, ROST, 0.04, e)
schale([(-1.3, -1.0, 1.3), (1.0, -0.9, 1.3), (1.0, 0.9, 1.3), (-1.3, 1.0, 1.3)], [(-1.0, -0.7, 1.9), (0.6, -0.6, 1.9), (0.6, 0.6, 1.9), (-1.0, 0.7, 1.9)], ROST, 0.04, e)
rohrzug([(0.8, 0, 1.6), (4.2, 0.4, 1.0)], 0.10, ROST, e, False)
wolke(w0 + BLICK * 2 + Vector((0, 0, 0.6)) + RECHTS * 3.2, 17, 19, (0.13, 0.12, 0.13), (0.018, 0.016, 0.018), 0.97, 2.0, 'saeule', 1.0, 4.0)
wolke(w0 - BLICK * 2 + Vector((0, 0, 0.4)), 4.6, 3.2, (1.0, 0.62, 0.10), (0.95, 0.16, 0.01), 0.95, 5.0, kraft=1.6, fein=3.0)
wolke(platz(88, -20), 24, 26, (0.26, 0.24, 0.25), (0.08, 0.075, 0.085), 0.80, 9.0, 'saeule', 1.0, 3.5)
# Staub hinter und neben den Ketten
wolke(platz(17.5, 4.6) + Vector((0, 0, -0.5)), 9.5, 3.4, (0.80, 0.63, 0.44), (0.52, 0.38, 0.25), 0.80, 4.0, fein=2.6)
wolke(platz(16.0, 1.5) + Vector((0, 0, -0.6)), 9.0, 2.2, (0.76, 0.59, 0.41), (0.50, 0.36, 0.23), 0.50, 7.0, fein=2.6)
wolke(platz(10.6, 3.4) + Vector((0, 0, -0.55)), 5.0, 1.15, (0.70, 0.53, 0.36), (0.45, 0.32, 0.20), 0.45, 11.0, fein=2.4)
# Panzersperren, Sandsaecke, Stacheldraht, Truemmer
def sperre(ort, g_, w):
    e = bpy.data.objects.new('Sperre', None)
    sc.collection.objects.link(e)
    e.location, e.rotation_euler, e.scale = Vector(ort) + Vector((0, 0, 0.52 * g_)), (0.95, 0.62, w), (g_,) * 3
    for ax in range(3):
        for a, b_ in ((0.10, 0.012), (0.012, 0.10)):
            d = [b_, b_, b_]
            d1, d2 = (ax + 1) % 3, (ax + 2) % 3
            d[ax], d[d1], d[d2] = 0.95, a, b_
            block(-d[0], d[0], -d[1], d[1], -d[2], d[2], ROST, 0.006, e)
for t, q, g_ in ((24, -7.0, 1.15), (28, -9.6, 1.1), (27, 8.2, 1.1), (33, 5.6, 1.1), (34, 11.4, 1.1), (40, -8.6, 1.1)):
    sperre(platz(t, q), g_, Z.uniform(0, 6))
def sack(ort, w):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1)
    for v in bm.verts:
        q = v.co
        v.co = Vector((math.copysign(abs(q.x) ** 0.55, q.x) * 0.33, math.copysign(abs(q.y) ** 0.6, q.y) * 0.17, math.copysign(abs(q.z) ** 0.7, q.z) * 0.10)) * (1 + 0.10 * noise.noise(q * 2.2 + Vector(ort)))
    o = netz('Sack', bm, PLANE, 0, None, True)
    o.location, o.rotation_euler = ort, (Z.uniform(-0.08, 0.08), Z.uniform(-0.08, 0.08), w)
for lage in range(4):
    for i in range(11 - lage):
        w = 0.35 + (i + lage * 0.5) * 0.13
        q = platz(21.5 - 1.8 * math.cos(w * 1.5), -6.6 + (i + lage * 0.5) * 0.58)
        sack(q + Vector((0, 0, 0.09 + lage * 0.17)), math.atan2(RECHTS.y, RECHTS.x) + Z.uniform(-0.15, 0.15))
for q0, t in ((-10.5, 25.5), (6.5, 29.5)):
    rohrzug([platz(t + 0.36 * math.cos(k * 0.55), q0 + k * 0.030) + Vector((0, 0, 0.40 + 0.38 * math.sin(k * 0.55))) for k in range(170)], 0.014, STAHL, None)
for i in range(150):                                 # Betonbrocken
    t, q = Z.uniform(13, 40), Z.uniform(-11, 12)
    o = platz(t, q)
    if abs(o.x) < 4.9 and abs(o.y) < 2.6:
        continue
    g_ = 0.06 + 0.32 * Z.random() ** 4
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * g_ * Z.uniform(0.6, 1.8), v.co.y * g_ * Z.uniform(0.6, 1.5), v.co.z * g_ * Z.uniform(0.4, 1.1)))
    x = netz('Brocken', bm, BETON, 0.01, None)
    x.location, x.rotation_euler = o + Vector((0, 0, g_ * 0.2)), (Z.uniform(-0.6, 0.6), Z.uniform(-0.6, 0.6), Z.uniform(0, 6))
    if g_ > 0.16:
        for k in range(3):
            rohrzug([o + Vector((0, 0, g_ * 0.3)), o + Vector((Z.uniform(-1, 1), Z.uniform(-1, 1), Z.uniform(0.6, 1.4))) * g_ * 2.0], 0.012, ROST, None, False)
for i in range(26):                                  # Patronenhuelsen vorn
    o = platz(Z.uniform(7.4, 10.4), Z.uniform(-2.6, 3.2))
    w = Z.uniform(0, 6)
    dreh([(0, 0.030), (0.012, 0.030), (0.014, 0.025), (0.02, 0.028), (0.17, 0.025), (0.19, 0.018), (0.22, 0.018), (0.215, 0.013)], o + Vector((0, 0, 0.045)), (math.cos(w), math.sin(w), Z.uniform(-0.1, 0.15)), MESSING, None, 16)
gras = lack('Gras', (0.40, 0.32, 0.14), (0.4, 0.32, 0.14), 0.9, 0, 0, alt=0)
bm = bmesh.new()
for i in range(170):                                 # trockene Grasbueschel
    o = platz(Z.uniform(7.5, 34), Z.uniform(-9, 9))
    if abs(o.x) < 4.8 and abs(o.y) < 2.5:
        continue
    for k in range(20):
        w, l = Z.uniform(0, math.tau), Z.uniform(0.10, 0.30)
        d = Vector((math.cos(w), math.sin(w), 0))
        q = o + d * Z.uniform(0, 0.05)
        quer = Vector((-d.y, d.x, 0)) * 0.006
        a = [q - quer, q + quer, q + d * l * 0.35 + quer * 0.8 + Vector((0, 0, l * 0.75)), q + d * l * 0.75 + Vector((0, 0, l))]
        bm.faces.new([bm.verts.new(v) for v in a])
me = bpy.data.meshes.new('Gras')
bm.to_mesh(me)
me.materials.append(gras)
sc.collection.objects.link(bpy.data.objects.new('Gras', me))
# Einschlag: Feuerball mit Rauch auf der Schildwand
nah = (KAMERA - p).normalized()
wolke(p + nah * 0.10 - Vector((0, 0, 0.62)) + RECHTS * 0.0, 1.5, 1.35, (0.50, 0.42, 0.40), (0.16, 0.12, 0.13), 0.60, 21.0, fein=3.4)
wolke(p + nah * 0.20 - Vector((0, 0, 0.50)), 1.10, 1.00, (1.0, 0.66, 0.16), (1.0, 0.20, 0.02), 0.96, 14.0, kraft=1.4, fein=3.6)
wolke(p + nah * 0.30 - Vector((0, 0, 0.24)), 0.50, 0.48, (1.0, 0.97, 0.80), (1.0, 0.80, 0.35), 0.98, 31.0, kraft=1.5, fein=2.5)
# Energieblitze: vom Einschlag ueber die Waben
blitz = leucht('Blitz', (0.42, 0.26, 1.0), 2.2)
for i in range(11):
    w = i * math.tau / 11 + Z.uniform(-0.2, 0.2)
    q, l, zug = Vector((TREFFER[0], TREFFER[1])), Z.uniform(1.3, 3.0), []
    for k in range(13):
        zug.append(wand(q.x, max(0.1, q.y)) + nah * 0.03)
        w += Z.uniform(-0.55, 0.55)
        q += Vector((math.cos(w), math.sin(w))) * l / 12
    o = rohrzug(zug, 0.0085, blitz, None, False)
    for k, e in enumerate(o.data.splines[0].points):
        e.radius = 1.3 - 1.15 * k / 12
    o.visible_shadow = False

# ---- Kamera, Himmel, Licht -------------------------------------------------------------------------------------
kam = bpy.data.cameras.new('K')
ko = bpy.data.objects.new('K', kam)
sc.collection.objects.link(ko)
ko.location = KAMERA
ziel = Vector((2.75, 0.35, 1.72))
ko.rotation_euler = (ziel - ko.location).to_track_quat('-Z', 'Y').to_euler()
kam.lens, kam.sensor_width = 66, 36
sc.camera = ko

w = bpy.data.worlds.new('Himmel')
sc.world = w
w.use_nodes = True
b = Baum('leer')
b.n, b.l = w.node_tree.nodes, w.node_tree.links
b.n.clear()
ri = b.k('ShaderNodeTexCoord').outputs['Generated']
xyz = b.k('ShaderNodeSeparateXYZ', {0: ri})
hoehe = xyz.outputs['Z']
f = b.rampe(b.r('ADD', b.r('MULTIPLY', hoehe, 1.6), 0.0), (0.0, (0.74, 0.77, 0.80)), (0.16, (0.50, 0.66, 0.86)), (0.60, (0.17, 0.36, 0.70)))
wolken = b.rausch(b.k('ShaderNodeMapping', {0: ri, 3: (2.2, 2.2, 9.0)}).outputs[0], 2.0, 9, 0.6)
f = b.misch(b.r('MULTIPLY', b.rampe(wolken, (0.50, (0,) * 3), (0.72, (1,) * 3)), 0.75), f, (0.90, 0.91, 0.93))
azimut = b.r('ARCTAN2', xyz.outputs['Y'], xyz.outputs['X'])
def grat(freq, hub, sockel, saat):
    n = b.rausch(b.k('ShaderNodeCombineXYZ', {0: b.r('MULTIPLY', azimut, freq), 1: saat}).outputs[0], 1.0, 8, 0.5)
    return b.r('ADD', b.r('MULTIPLY', n, hub), sockel)
for freq, hub, sockel, saat, farbe in ((5.0, 0.13, -0.012, 3.0, (0.36, 0.40, 0.52)), (9.0, 0.085, -0.018, 9.0, (0.34, 0.27, 0.25))):
    f = b.misch(b.k('ShaderNodeClamp', {0: b.r('MULTIPLY', b.r('SUBTRACT', grat(freq, hub, sockel, saat), hoehe), 500.0)}).outputs[0], f, farbe)
f = b.misch(b.k('ShaderNodeClamp', {0: b.r('MULTIPLY', b.r('SUBTRACT', 0.004, hoehe), 300.0)}).outputs[0], f, (0.52, 0.39, 0.27))
kameraweg = b.k('ShaderNodeLightPath').outputs['Is Camera Ray']
b.k('ShaderNodeOutputWorld', {0: b.k('ShaderNodeBackground', {0: f, 1: b.r('ADD', 0.38, b.r('MULTIPLY', kameraweg, 0.54))}).outputs[0]})
sonne = bpy.data.lights.new('Sonne', 'SUN')
sonne.energy, sonne.angle, sonne.color = 4.6, math.radians(0.8), (1.0, 0.93, 0.80)
so = bpy.data.objects.new('Sonne', sonne)
sc.collection.objects.link(so)
so.rotation_euler = (-Vector((6.0, 5.0, 5.4))).to_track_quat('-Z', 'Y').to_euler()

sc.render.engine = 'CYCLES'
sc.cycles.samples = PROBEN
sc.cycles.use_denoising = True
sc.cycles.seed = 1
sc.cycles.transparent_max_bounces = 32
sc.render.resolution_x, sc.render.resolution_y = BREITE, BREITE * 4 // 5
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = AUS
bpy.ops.render.render(write_still=True)
