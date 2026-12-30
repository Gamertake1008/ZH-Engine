"""Zeichnet die fertigen Modelle von Genesis aus ihren Spieldateien (W3D und gebackene Bilder): Knopfbilder und Ansichten zum Pruefen.

  blender -b --factory-startup -P zeige.py -- <Modellordner> <Zielordner> <Breite> <Proben> <Name> [<Name> ...]       Name aus BILDER, oder MODELL[:Bewegung:Bild[:Winkel:Neigung:Abstand:Hoehe]]
"""
import math
import os
import struct
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HIER, '..'), os.path.join(HIER, '..', 'mercer')]
import baukasten as k  # noqa: E402
import bpy  # noqa: E402
import w3dlib as w  # noqa: E402
from mathutils import Matrix, Quaternion, Vector  # noqa: E402

FARBE, LICHT = (0.20, 0.42, 0.07), (0.30, 1.0, 0.16)
# Name: ([(Modell, Bewegung, Bild, x, y, Drehung)], Winkel, Neigung, Abstand, Hoehe)
BILDER = {
    'Reisser': ([('JGNREI', 'A', 9, 0, 0, 0), ('JGNREI', 'L', 6, -16, 7, 8)], 30, 9, 54, 8.5), 'Tyrann': ([('JGNTYR', 'B', 24, 0, 0, 0)], 34, 5, 132, 26), 'Rammhorn': ([('JGNRAM', 'A', 9, 0, 0, 0)], 38, 10, 74, 9.5),
    'Bollwerk': ([('JGNBOL', 'H', 0, 0, 0, 0)], 42, 15, 70, 7.5), 'Stachelwerfer': ([('JGNSTA', 'H', 0, 0, 0, 0)], 46, 10, 74, 11.5), 'Saeurespucker': ([('JGNSPU', 'B', 22, 0, 0, 0)], 40, 12, 66, 7),
    'Hochwacht': ([('JGNLAN', 'H', 0, 0, 0, 0)], 44, 7, 165, 29), 'Sturmschwinge': ([('JGNFLU', 'L', 5, 0, 0, 0)], 36, 24, 88, 5), 'Waerter': ([('JGNWAE', 'STA', 0, 0, 0, 0)], 32, 5, 24, 10.6), 'Betaeuber': ([('JGNBET', 'STA', 0, 0, 0, 0)], 34, 5, 24, 10.6),
    'Packtier': ([('JGNPAC', 'L', 6, 0, 0, 0)], 46, 10, 76, 13), 'Behemoth': ([('JGNBEH', 'B', 45, 0, 0, 0)], 34, 5, 218, 37),
    'Hauptlabor': ([('JGNBZEN', '', 0, 0, 0, 0)], 32, 22, 235, 14), 'Bioreaktor': ([('JGNBKRW', '', 0, 0, 0, 0)], 32, 17, 118, 11), 'Futterlager': ([('JGNBFUT', '', 0, 0, 0, 0)], 34, 20, 185, 10), 'Wachhaus': ([('JGNBKAS', '', 0, 0, 0, 0)], 26, 20, 158, 10),
    'Brutstation': ([('JGNBBRU', '', 0, 0, 0, 0)], -34, 26, 165, 6), 'Grossgehege': ([('JGNBGEH', '', 0, 0, 0, 0)], 28, 20, 240, 14), 'Voliere': ([('JGNBVOL', '', 0, 0, 0, 0)], 34, 14, 188, 21), 'Umbauhalle': ([('JGNBUMB', '', 0, 0, 0, 0)], 34, 22, 168, 8),
    'Kettenbestie': ([('JGNBGRU', '', 0, 0, 0, 0)], 30, 14, 72, 9), 'Wachturm': ([('JGNBTUR', '', 0, 0, 0, 0)], 40, 8, 86, 18), 'Elektrozaun': ([('JGNBZAU', '', 0, x, 0, 0) for x in (-25, 0, 25)], 56, 9, 50, 7), 'Urschacht': ([('JGNBURS', '', 0, 0, 0, 0)], 40, 30, 232, 6),
    'Rudelruf': ([('JGNREI', 'L', 3 * i, x, y, d) for i, (x, y, d) in enumerate(((10, 0, 0), (-2, 13, 8), (-4, -13, -8), (-18, 3, 4), (-24, 20, 6), (-26, -16, -6)))], 20, 11, 62, 7),
    'Abrichtung': ([('JGNRAM', 'H', 0, 0, 0, 0), ('JGNWAE', 'STA', 0, 21, -9, 150)], 34, 7, 96, 10), 'Wachstumsschub': ([('JGNBBRU', '', 0, 0, 0, 0)], 236, 34, 92, 4), 'Schwarm': ([('JGNFLU', 'L', 4 * i, x, y, 0, 60) for i, (x, y) in enumerate(((12, 0), (-16, 34), (-18, -34), (-46, 66), (-48, -62)))], 24, -9, 175, 60),
    'Ausbruch': ([('JGNBEH', 'A', 14, 0, 0, 0)], 28, 3, 200, 46), 'Panzerplatten': ([('JGNBOL', 'H', 0, 0, 0, 0)], 72, 34, 46, 13), 'Stahlkrallen': ([('JGNREI', 'A', 9, -6, 0, 0)], 24, 4, 24, 6), 'Schnellwuchs': ([('JGNBKRW', '', 0, 0, 0, 0)], 12, 8, 64, 10),
}


def lade(ordner, name):
    with open(os.path.join(ordner, name + '.W3D'), 'rb') as f:
        return w.parse(f.read())


def zahlen(c, form):
    return list(struct.iter_unpack(form, c.data))


def stoff(bild, art):
    m = bpy.data.materials.new('S')
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n['Principled BSDF']
    p.inputs['Roughness'].default_value = .62
    if art == 'licht':
        p.inputs['Base Color'].default_value = (0, 0, 0, 1)
        p.inputs['Emission Color'].default_value, p.inputs['Emission Strength'].default_value = (*LICHT, 1), 1.15
        return m
    t = n.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(bild, check_existing=True)
    aus = t.outputs[0]
    if art == 'team':
        x = n.new('ShaderNodeMix')
        x.data_type, x.blend_type = 'RGBA', 'MULTIPLY'
        x.inputs[0].default_value = 1
        l.new(aus, x.inputs[6])
        x.inputs[7].default_value = (*(min(1, c * 1.7) for c in FARBE), 1)
        aus = x.outputs[2]
    l.new(aus, p.inputs['Base Color'])
    return m


def stelle(ordner, modell, bewegung='', bild=0, x=0, y=0, dreh=0, z=0, ohne=('BOX',)):
    """Modell in der Haltung aus der Bewegungsdatei in die Szene; Haltung wie im Spiel gerechnet"""
    C = lade(ordner, modell)
    hier = next((c for c in C if c.type == w.HIERARCHY), None)
    hlod = next(c for c in C if c.type == w.HLOD)
    skelett = w.cstr(hlod.first(w.HLOD_HEADER).data[24:40])
    if hier is None:
        hier = next(c for c in lade(ordner, skelett) if c.type == w.HIERARCHY)
    piv = w.pivots(hier.first(w.PIVOTS))
    T, Q = [Vector((0, 0, 0)) for _ in piv], [Quaternion((1, 0, 0, 0)) for _ in piv]
    if bewegung:
        datei = next(n for n in (f'{modell}_{bewegung}', f'{skelett[:-4]}_{bewegung}') if os.path.exists(os.path.join(ordner, n + '.W3D')))
        A = next(c for c in lade(ordner, datei) if c.type == w.ANIMATION)
        for c in A.find(w.ANIMATION_CHANNEL):
            a, e, l, art, nr, _ = struct.unpack_from('<6H', c.data)
            i = max(0, min(bild, e) - a)
            v = struct.unpack_from(f'<{l}f', c.data, 12 + 4 * l * i)
            if art == w.ANIM_CHANNEL_Q:
                Q[nr] = Quaternion((v[3], *v[:3]))
            elif art < 3:
                T[nr][art] = v[0]
    M = []
    for i, p in enumerate(piv):
        q = Quaternion((p['q'][3], *p['q'][:3]))
        m = Matrix.Translation(Vector(p['t'])) @ q.to_matrix().to_4x4() @ Matrix.Translation(T[i]) @ Q[i].to_matrix().to_4x4()
        M.append(m if p['parent'] < 0 else M[p['parent']] @ m)
    ort = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(dreh), 4, 'Z')
    knochen = {}
    for c in hlod.first(w.HLOD_LOD_ARRAY).find(w.HLOD_SUB_OBJECT):
        knochen[w.cstr(c.data[4:]).split('.')[-1]] = struct.unpack_from('<I', c.data)[0]
    for c in C:
        if c.type != w.MESH:
            continue
        h = w.mesh_header(c.first(w.MESH_HEADER3))
        n = h['mesh']
        if n in ohne or n.upper().startswith(('BLITZ', 'MUZZLEFX', 'FEUER')):
            continue
        P = [Vector(v) for v in zahlen(c.first(w.VERTICES), '<3f')]
        F = [t[:3] for t in zahlen(c.first(w.TRIANGLES), '<4I4f')]
        inf = c.first(w.VERTEX_INFLUENCES)
        P = [ort @ M[b[0]] @ p for p, b in zip(P, zahlen(inf, '<4H'))] if inf else [ort @ M[knochen.get(n, 0)] @ p for p in P]
        tex = c.first(w.TEXTURES)
        tex = tex and w.cstr(tex.children[0].first(w.TEXTURE_NAME).data).rsplit('.', 1)[0]
        pfad = tex and os.path.join(ordner, tex + '.png')
        if pfad and not os.path.exists(pfad):
            print('FEHLT', tex)
            continue
        me = bpy.data.meshes.new(n)
        me.from_pydata(P, [], F)
        st = c.first(w.MATERIAL_PASS).first(w.TEXTURE_STAGE)
        if st:
            U, uv = zahlen(st.first(w.STAGE_TEXCOORDS), '<2f'), me.uv_layers.new(name='UV')
            for lo in me.loops:
                uv.data[lo.index].uv = U[lo.vertex_index]
        o = bpy.data.objects.new(n, me)
        me.materials.append(stoff(pfad, 'team' if n.startswith('HOUSECOLOR') else 'licht' if not tex else 'bild'))
        No = zahlen(c.first(w.VERTEX_NORMALS), '<3f')
        R = [(ort @ M[b[0]]).to_3x3() for b in zahlen(inf, '<4H')] if inf else [(ort @ M[knochen.get(n, 0)]).to_3x3()] * len(P)
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        me.normals_split_custom_set_from_vertices([(r @ Vector(v)).normalized() for r, v in zip(R, No)])
        k.sc.collection.objects.link(o)


if __name__ == '__main__':
    ordner, ziel, breite, proben, *namen = sys.argv[sys.argv.index('--') + 1:]
    os.makedirs(ziel, exist_ok=True)
    for name in namen:
        if name in BILDER:
            teile, *sicht = BILDER[name]
        else:
            q = name.split(':') + [''] * 7
            teile = [(q[0], q[1], int(q[2] or 0), 0, 0, 0)]
            sicht = [float(a or b) for a, b in zip(q[3:7], (35, 18, 90, 12))]
        k.neu()
        for t in teile:
            stelle(ordner, *t)
        winkel, neig, abstand, hoehe = sicht
        himmel = ((0.62, 0.66, 0.52), (0.16, 0.24, 0.26))
        k.wueste(os.path.join(ziel, name.replace(':', '-') + '.png'), abstand, winkel, neig, hoehe, int(breite), int(proben), 60, 3, frei=abstand * .5, himmel=himmel)
        print('BILD', name, flush=True)
