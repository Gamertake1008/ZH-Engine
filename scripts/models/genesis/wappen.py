"""Wappen von Genesis: Raubsaurier-Schaedel im Stahlring, dahinter leuchtende Krallenspuren.

  blender -b --factory-startup -P wappen.py -- <roh.png> [Breite] [Proben]        python wappen.py <roh.png> <JGGenesisWappen.png>
"""
import math
import os
import sys

if __name__ == '__main__' and '--' not in sys.argv:                       # Schliff ohne Blender
    import numpy as np
    from PIL import Image, ImageFilter
    b = Image.open(sys.argv[1]).convert('RGBA')
    a = np.asarray(b).astype(np.float32) / 255
    f, alpha = a[..., :3] * a[..., 3:], a[..., 3:]
    f = .5 * f + .5 * f * f * (3 - 2 * f)
    l = np.clip((f[..., 1] - f[..., 2] - .30) * 2.5, 0, 1)[..., None]
    q = Image.fromarray((np.clip(f * l, 0, 1) * 255).astype(np.uint8))
    for r, kraft in ((b.width / 160, .7), (b.width / 40, .8)):
        f = 1 - (1 - f) * (1 - np.asarray(q.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * kraft * np.array((.45, 1, .3), np.float32) * alpha)
    aus = Image.fromarray((np.clip(f / np.maximum(alpha, .02), 0, 1) * 255 + .5).astype(np.uint8)).resize((256, 256), Image.LANCZOS).filter(ImageFilter.UnsharpMask(.8, 80, 0))
    aus.putalpha(b.getchannel('A').resize((256, 256), Image.LANCZOS))
    aus.save(sys.argv[2])
    sys.exit()

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bauten as h  # noqa: E402
import bmesh  # noqa: E402
import bpy  # noqa: E402
from bauten import Matrix, Vector, k  # noqa: E402

ziel, *mehr = sys.argv[sys.argv.index('--') + 1:]
breite, proben = (int(mehr[0]) if mehr else 768), (int(mehr[1]) if len(mehr) > 1 else 64)
k.neu()
k.FARBEN.update(k.FAHRZEUGFARBEN)


def stoff(name, farbe, metall=0., rau=.5, leucht=0., koernung=.25, tiefe=.25, mass=1.2):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n['Principled BSDF']
    t, r, o = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeValToRGB'), n.new('ShaderNodeTexNoise')
    l.new(t.outputs['Position'], o.inputs['Vector'])
    o.inputs['Scale'].default_value, o.inputs['Detail'].default_value = mass, 8
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .35, .68
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*(c * (1 - 2 * koernung) for c in farbe), 1), (*(min(1, c * (1 + koernung)) for c in farbe), 1)
    l.new(o.outputs[0], r.inputs[0])
    l.new(r.outputs[0], p.inputs['Base Color'])
    b = n.new('ShaderNodeBump')
    b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = tiefe, .1
    l.new(o.outputs[0], b.inputs['Height'])
    l.new(b.outputs[0], p.inputs['Normal'])
    p.inputs['Metallic'].default_value, p.inputs['Roughness'].default_value = metall, rau
    if leucht:
        p.inputs['Emission Color'].default_value, p.inputs['Emission Strength'].default_value = (.22, 1, .06, 1), leucht
    return m


STAHL, DUNKEL, GRUEN = stoff('Stahl', (.50, .52, .48), 1, .32, mass=2), stoff('Dunkel', (.045, .055, .045), .8, .5), stoff('Gruen', (.045, .16, .030), .7, .38, mass=2.4)
KNOCHEN, ZAHN, GLUT, SCHWARZ = stoff('Knochen', (.66, .56, .40), 0, .55, koernung=.22, tiefe=.5, mass=1.0), stoff('Zahn', (.85, .78, .62), 0, .3, koernung=.1), stoff('Glut', (.1, .5, .03), 0, .4, 5.0), stoff('Schwarz', (.006, .008, .006), 0, .8)


def dazu(bm, m, glatt=True):
    me = bpy.data.meshes.new('T')
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = glatt
    o = bpy.data.objects.new('T', me)
    me.materials.append(m)
    k.sc.collection.objects.link(o)
    if glatt:
        o.modifiers.new('E', 'EDGE_SPLIT').split_angle = math.radians(35)
    return o


def ring(profil, m, seiten=128):
    """Drehkoerper um die y-Achse; Profil (Halbmesser, Hoehe zur Kamera)"""
    bm = bmesh.new()
    R = [[bm.verts.new((r * math.cos(math.tau * i / seiten), -y, r * math.sin(math.tau * i / seiten))) for r, y in profil] for i in range(seiten)]
    for i in range(seiten):
        A, B = R[i], R[(i + 1) % seiten]
        for j in range(len(profil) - 1):
            bm.faces.new((A[j], A[j + 1], B[j + 1], B[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return dazu(bm, m)


ring([(0.01, 0), (7.9, 0)], DUNKEL)
ring([(7.7, 0), (7.7, .9), (8.0, 1.25), (9.35, 1.25), (9.7, .9), (9.7, -.5)], STAHL)
ring([(8.25, 1.2), (8.25, 1.42), (8.4, 1.5), (8.95, 1.5), (9.1, 1.42), (9.1, 1.2)], GRUEN)
ring([(7.05, 0), (7.1, .22), (7.3, .22), (7.35, 0)], GLUT)
for i in range(12):                                                         # Krallen rund um den Ring und Schrauben
    a = math.tau * (i + .5) / 12
    d, q = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
    bm = bmesh.new()
    letzte = None
    for j in range(8):
        t = j / 7
        m, r = d * (9.2 + 2.9 * t) + q * (1.1 * t * t), .95 * (1 - t) ** .75 + .02
        kreis = [bm.verts.new(m + q * r * math.cos(w) + Vector((0, -1, 0)) * r * .8 * math.sin(w)) for w in (math.tau * u / 14 for u in range(14))]
        if letzte:
            for u in range(14):
                bm.faces.new((letzte[u], letzte[(u + 1) % 14], kreis[(u + 1) % 14], kreis[u]))
        letzte = kreis
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    dazu(bm, KNOCHEN)
    a = math.tau * i / 12
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=.40, matrix=Matrix.Translation((8.68 * math.cos(a), -1.45, 8.68 * math.sin(a))) @ Matrix.Diagonal((1, .6, 1, 1)))
    dazu(bm, STAHL)
for i, (x, l) in enumerate(((-3.9, 8.6), (-1.35, 11.6), (1.35, 11.6), (3.9, 8.6))):                                # Krallenspuren quer ueber die Scheibe
    for m, dick, y in ((SCHWARZ, 1.0, .04), (GLUT, .56, .10)):
        bm = bmesh.new()
        reihe = []
        for j in range(25):
            t = j / 24 - .5
            b_ = dick * (.02 + math.cos(math.pi * t) ** .8) * (.5 + .25 * t) * (1 + .10 * math.sin(j * 2.3 + i))
            c = Vector((x + t * l * .42 + .5 * math.cos(t * 3), 0, t * l * .98))
            reihe.append((bm.verts.new((c.x - b_, -y, c.z)), bm.verts.new((c.x + b_, -y, c.z))))
        for A, B in zip(reihe, reihe[1:]):
            bm.faces.new((A[0], A[1], B[1], B[0]))
        dazu(bm, m, False)
g = 13.6
h.schaedel(Matrix.Translation((-6.7, -2.6, .75)) @ Matrix.Rotation(math.radians(-20), 4, 'Z') @ Matrix.Rotation(math.radians(-7), 4, 'Y'), g, 24)
for o, _, schicht in k.TEILE:
    o.data.materials.clear()
    o.data.materials.append(GLUT if schicht == 'licht' else KNOCHEN if schicht == 'rumpf' else ZAHN)
    if o.name not in k.sc.collection.all_objects:
        k.sc.collection.objects.link(o)
for ort, kraft, gr, farbe in (((-9, -16, 13), 1500, 6, (1, .95, .85)), ((13, -12, 3), 420, 7, (.75, .95, 1)), ((0, -9, -13), 260, 6, (.45, 1, .35)), ((0, 5, 16), 500, 5, (1, 1, 1))):
    s = bpy.data.objects.new('S', bpy.data.lights.new('S', 'AREA'))
    s.data.energy, s.data.size, s.data.color, s.location = kraft, gr, farbe, ort
    s.rotation_euler = (Vector((0, 0, 0)) - Vector(ort)).to_track_quat('-Z', 'Y').to_euler()
    k.sc.collection.objects.link(s)
k.sc.world = bpy.data.worlds.new('W')
k.sc.world.use_nodes = True
k.sc.world.node_tree.nodes['Background'].inputs[0].default_value, k.sc.world.node_tree.nodes['Background'].inputs[1].default_value = (.45, .55, .45, 1), .35
kam = bpy.data.objects.new('K', bpy.data.cameras.new('K'))
kam.location, kam.rotation_euler, kam.data.type, kam.data.ortho_scale = (0, -50, 0), (math.radians(90), 0, 0), 'ORTHO', 24.6
k.sc.collection.objects.link(kam)
k.sc.camera = kam
k._cycles(proben)
k.sc.cycles.use_denoising = True
k.sc.render.film_transparent = True
k.sc.view_settings.look = 'None'
k.sc.render.resolution_x = k.sc.render.resolution_y = breite
k.sc.render.filepath = ziel
bpy.ops.render.render(write_still=True)
