"""Wappen von General „Cortex“ Mercer (vorläufig, bis es ein Porträt gibt): Sechseck aus dunklem Stahl, darin eine Platine mit
lila leuchtenden Leiterbahnen und in der Mitte der Stern der USA mit einem Linsenauge. Alles hier gebaut, keine Original-Dateien.

  blender -b --factory-startup -P wappen.py -- <roh.png> [breite] [proben]
  python wappen_fertig.py <roh.png> <spiel.png>      (Schein, 256x256 für GameData/Judgement/Wappen)

Leuchtstärke nicht über 1 hinaus: sonst holt Rot auf und das Lila wird Magenta.
"""
import math
import random
import sys

import bmesh
import bpy
from mathutils import Vector

arg = sys.argv[sys.argv.index('--') + 1:]
AUS, BREITE, PROBEN = arg[0], int(arg[1]) if len(arg) > 1 else 1024, int(arg[2]) if len(arg) > 2 else 96
Z = random.Random(11)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def stoff(name, farbe, metall, rau, leucht=0.0, kratzer=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n['Principled BSDF']
    p.inputs['Base Color'].default_value = (*farbe, 1)
    p.inputs['Metallic'].default_value = metall
    p.inputs['Roughness'].default_value = rau
    if leucht:
        p.inputs['Emission Color'].default_value = (*farbe, 1)
        p.inputs['Emission Strength'].default_value = leucht
    if kratzer:
        ort = n.new('ShaderNodeNewGeometry')
        zieh = n.new('ShaderNodeMapping')
        zieh.inputs[2].default_value, zieh.inputs[3].default_value = (0, 0, 0.7), (3, 55, 3)
        l.new(ort.outputs['Position'], zieh.inputs[0])
        r1, r2 = n.new('ShaderNodeTexNoise'), n.new('ShaderNodeTexNoise')
        r1.inputs['Scale'].default_value, r1.inputs['Detail'].default_value = 1.6, 5
        r2.inputs['Scale'].default_value, r2.inputs['Detail'].default_value = 5, 8
        l.new(zieh.outputs[0], r1.inputs['Vector'])
        l.new(ort.outputs['Position'], r2.inputs['Vector'])
        summe = n.new('ShaderNodeMath')
        l.new(r1.outputs['Fac'], summe.inputs[0])
        l.new(r2.outputs['Fac'], summe.inputs[1])
        rampe = n.new('ShaderNodeMapRange')
        rampe.inputs[1].default_value, rampe.inputs[2].default_value = 0.6, 1.4
        rampe.inputs[3].default_value, rampe.inputs[4].default_value = rau - kratzer, rau + kratzer
        l.new(summe.outputs[0], rampe.inputs[0])
        l.new(rampe.outputs[0], p.inputs['Roughness'])
        beule = n.new('ShaderNodeBump')
        beule.inputs['Strength'].default_value, beule.inputs['Distance'].default_value = 0.12, 0.01
        l.new(summe.outputs[0], beule.inputs['Height'])
        l.new(beule.outputs[0], p.inputs['Normal'])
    return m


STAHL = stoff('Stahl', (0.30, 0.31, 0.35), 1.0, 0.34, kratzer=0.14)
DUNKEL = stoff('Dunkel', (0.055, 0.058, 0.075), 0.9, 0.42, kratzer=0.12)
PLATINE = stoff('Platine', (0.012, 0.010, 0.024), 0.2, 0.45)
SILBER = stoff('Silber', (0.80, 0.82, 0.88), 0.9, 0.36, kratzer=0.10)
LILA = stoff('Lila', (0.20, 0.010, 1.0), 0.0, 0.4, leucht=1.05)
LILA2 = stoff('Lila matt', (0.13, 0.008, 0.62), 0.0, 0.4, leucht=0.9)
KERN = stoff('Kern', (0.42, 0.20, 1.0), 0.0, 0.3, leucht=1.3)


def netz(bm, mat, fase=0.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('N')
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('O', me)
    sc.collection.objects.link(o)
    me.materials.append(mat)
    if fase:
        f = o.modifiers.new('Fase', 'BEVEL')
        f.width, f.segments, f.limit_method, f.angle_limit = fase, 3, 'ANGLE', math.radians(25)
        o.modifiers.new('Normalen', 'WEIGHTED_NORMAL')
        for q in me.polygons:
            q.use_smooth = True
    return o


def platte(umriss, z0, z1, mat, fase=0.0):
    bm = bmesh.new()
    a, b = [bm.verts.new((x, y, z0)) for x, y in umriss], [bm.verts.new((x, y, z1)) for x, y in umriss]
    bm.faces.new(a)
    bm.faces.new(b)
    for i in range(len(a)):
        j = (i + 1) % len(a)
        bm.faces.new((a[i], a[j], b[j], b[i]))
    return netz(bm, mat, fase)


def ring(aussen, innen, z0, z1, mat, fase=0.0):
    bm = bmesh.new()
    v = [[bm.verts.new((x, y, z)) for x, y in u] for u, z in ((aussen, z0), (aussen, z1), (innen, z1), (innen, z0))]
    k = len(aussen)
    for q in range(4):
        for i in range(k):
            j = (i + 1) % k
            bm.faces.new((v[q][i], v[q][j], v[(q + 1) % 4][j], v[(q + 1) % 4][i]))
    return netz(bm, mat, fase)


def eck(r, n=6, dreh=30):
    return [(r * math.cos(math.radians(dreh) + i * math.tau / n), r * math.sin(math.radians(dreh) + i * math.tau / n)) for i in range(n)]


def walze(x, y, r, z0, z1, mat, fase=0.0, n=40):
    return platte([(x + a, y + b) for a, b in eck(r, n)], z0, z1, mat, fase)


def bahn(punkte, breite, z0, z1, mat):
    """Leiterbahn: Strecken mit runden Gelenken."""
    for (x0, y0), (x1, y1) in zip(punkte, punkte[1:]):
        d = Vector((x1 - x0, y1 - y0)).normalized() * breite / 2
        platte([(x0 - d.y, y0 + d.x), (x0 + d.y, y0 - d.x), (x1 + d.y, y1 - d.x), (x1 - d.y, y1 + d.x)], z0, z1, mat)
    for x, y in punkte:
        walze(x, y, breite / 2, z0, z1, mat, n=16)


# Rahmen: außen dunkler Ring mit Bolzen, darin eine Lichtfuge, darin blanker Ring
ring(eck(1.00), eck(0.86), -0.10, 0.10, DUNKEL, 0.030)
ring(eck(0.862), eck(0.835), -0.05, 0.035, LILA)
ring(eck(0.836), eck(0.735), -0.10, 0.13, STAHL, 0.028)
for i in range(6):
    x, y = eck(0.925)[i]
    walze(x, y, 0.040, 0.05, 0.135, SILBER, 0.012)
    walze(x, y, 0.018, 0.10, 0.142, DUNKEL, n=6)
    for t in (-0.27, 0.27):                       # Kerben auf den Seiten
        w = math.radians(60 * i)
        mx, my = 0.805 * math.cos(w), 0.805 * math.sin(w)
        px, py = mx - t * math.sin(w), my + t * math.cos(w)
        d, q = (0.030, 0.075)
        umriss = [(px + a * math.cos(w) - b * math.sin(w), py + a * math.sin(w) + b * math.cos(w)) for a, b in ((-d, -q), (d, -q), (d, q), (-d, q))]
        platte([(x * 0.985, y * 0.985) for x, y in umriss], 0.0, 0.150, DUNKEL, 0.010)

platte(eck(0.75), -0.10, -0.02, PLATINE)
# Leiterbahnen: von der Mitte nach außen, in sechs gleichen Sektoren mit 60-Grad-Knicken
for i in range(6):
    w = math.radians(60 * i)

    def p(a, b):
        return (a * math.cos(w) - b * math.sin(w), a * math.sin(w) + b * math.cos(w))
    for b0, knick, b1, ende, mat in ((0.00, 0.0, 0.00, 0.62, LILA), (0.055, 0.40, 0.13, 0.585, LILA2), (-0.055, 0.40, -0.13, 0.585, LILA2),
                                     (0.11, 0.33, 0.245, 0.55, LILA), (-0.11, 0.33, -0.245, 0.55, LILA)):
        weg = [p(0.24, b0), p(knick, b0), p(knick + abs(b1 - b0) * 0.58, b1), p(ende, b1)] if knick else [p(0.24, b0), p(ende, b0)]
        bahn(weg, 0.013 if mat is LILA else 0.010, -0.02, -0.008, mat)
        ring([(p(ende, b1)[0] + x, p(ende, b1)[1] + y) for x, y in eck(0.026, 24)], [(p(ende, b1)[0] + x, p(ende, b1)[1] + y) for x, y in eck(0.012, 24)], -0.02, 0.002, SILBER)
    for a, b, g, h in ((0.51, 0.065, 0.045, 0.028), (0.51, -0.065, 0.045, 0.028), (0.655, 0.085, 0.022, 0.05), (0.655, -0.085, 0.022, 0.05)):   # Bauteile
        platte([p(a - g, b - h), p(a + g, b - h), p(a + g, b + h), p(a - g, b + h)], -0.02, 0.022, DUNKEL, 0.005)

# Stern: fünf Zacken mit Grat, darunter eine leuchtende Kante
def stern(r, innen, z0, spitze, mat, fase):
    bm = bmesh.new()
    rand = []
    for i in range(10):
        q, w = (r if i % 2 == 0 else innen), math.radians(90 + 36 * i)
        rand.append((q * math.cos(w), q * math.sin(w)))
    a = [bm.verts.new((x, y, z0 - 0.05)) for x, y in rand]
    b = [bm.verts.new((x, y, z0)) for x, y in rand]
    m = bm.verts.new((0, 0, spitze))
    bm.faces.new(a)
    for i in range(10):
        j = (i + 1) % 10
        bm.faces.new((a[i], a[j], b[j], b[i]))
        bm.faces.new((b[i], b[j], m))
    return netz(bm, mat, fase)


stern(0.500, 0.205, 0.030, 0.035, LILA, 0.0)
stern(0.468, 0.186, 0.060, 0.160, SILBER, 0.006)
# Linsenauge in der Mitte
ring(eck(0.150, 48), eck(0.105, 48), 0.05, 0.215, DUNKEL, 0.014)
ring(eck(0.107, 48), eck(0.090, 48), 0.05, 0.190, LILA)
ring(eck(0.092, 48), eck(0.052, 48), 0.05, 0.180, STAHL, 0.008)
walze(0, 0, 0.054, 0.05, 0.172, KERN, 0.018, 48)
for i in range(12):
    w = i * math.tau / 12
    walze(0.128 * math.cos(w), 0.128 * math.sin(w), 0.007, 0.20, 0.222, SILBER, n=12)

# Hintergrund: dunkles Blech mit Waben, damit das Bild kein Loch im Schwarzen ist
hinten = platte([(-2, -2), (2, -2), (2, 2), (-2, 2)], -0.32, -0.30, stoff('Hinten', (0.030, 0.026, 0.050), 0.7, 0.5, kratzer=0.15))
for q in range(-9, 10):
    for r in range(-9, 10):
        x, y = 0.19 * (q + r / 2) * 1.0, 0.19 * r * 0.866
        if abs(x) < 1.4 and abs(y) < 1.4 and math.hypot(x, y) > 0.72:
            platte([(x + a, y + b) for a, b in eck(0.100)], -0.31, -0.285 + Z.random() * 0.02, DUNKEL if Z.random() < 0.93 else LILA2, 0.008)

# Licht: warm von links oben wie auf den Original-Bildern, kühl von rechts, wenig Umgebung
def licht(ort, staerke, groesse, farbe):
    d = bpy.data.lights.new('L', 'AREA')
    d.energy, d.size, d.color = staerke, groesse, farbe
    o = bpy.data.objects.new('L', d)
    o.location = ort
    o.rotation_euler = (-Vector(ort)).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(o)


licht((-2.2, 2.4, 2.6), 170, 1.8, (1.0, 0.93, 0.84))
licht((2.6, -0.8, 2.0), 80, 1.6, (0.60, 0.62, 1.0))
licht((0.0, -2.6, 1.2), 22, 1.6, (0.62, 0.40, 1.0))
licht((0.3, 0.9, 4.0), 40, 0.9, (1, 1, 1))
welt = bpy.data.worlds.new('W')
welt.use_nodes = True
welt.node_tree.nodes['Background'].inputs[0].default_value = (0.10, 0.10, 0.15, 1)
welt.node_tree.nodes['Background'].inputs[1].default_value = 0.6
sc.world = welt

k = bpy.data.cameras.new('K')
k.lens = 85
kam = bpy.data.objects.new('K', k)
kam.location = (0.0, -0.95, 5.35)
kam.rotation_euler = (Vector((0, 0.0, 0.0)) - kam.location).to_track_quat('-Z', 'Y').to_euler()
sc.collection.objects.link(kam)
sc.camera = kam

sc.render.engine = 'CYCLES'
sc.cycles.samples = PROBEN
sc.cycles.use_denoising = True
sc.cycles.seed = 3
sc.render.resolution_x = sc.render.resolution_y = BREITE
sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.filepath = AUS
bpy.ops.render.render(write_still=True)
