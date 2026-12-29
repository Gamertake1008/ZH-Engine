"""Baukasten fuer die Bestien von Genesis (laeuft in Blender): Koerper als ein Volumen, Textur backen, biegsames W3D mit eigenem Skelett schreiben.

Einheit = Spieleinheit, x = vorn, y = links, z = oben. Der Koerper entsteht aus Ketten mit ovalem Querschnitt, die weich ineinander uebergehen
(Abstandsfeld, openvdb), darum gibt es keine Naht zwischen Bein und Rumpf. Jede Ecke haengt an genau einem Knochen (mehr kann das W3D-Format nicht).
Alle Knochen stehen in der Grundhaltung ungedreht; eine Haltung ist {Knochen: Quaternion in Weltrichtung} und dazu der Weg des Rumpfs.
"""
import math
import os
import struct
import sys

import bmesh
import bpy
import numpy as np
import openvdb
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'mercer'))
import baukasten as k  # noqa: E402
import w3dlib as w  # noqa: E402


class Bestie:
    def __init__(self, name):
        k.neu()
        self.name = name
        self.K = {}             # Knochen -> (Eltern oder None, Ort)
        self.ketten = []
        self.hart = []          # (Objekt, Knochen, Gruppe)
        self.halb = {}          # Zwischenknochen -> (Eltern, Kind, Anteil): drehen sich von selbst mit

    def knochen(self, name, eltern, ort):
        self.K[name] = (eltern, Vector(ort))

    # ---- Koerper ---------------------------------------------------------------------------------------------------
    def kette(self, bahn, knochen, weich=0.5, quer=(0, 1, 0), ab=False):
        """bahn = [(Ort, halbe Breite, halbe Hoehe)], knochen = einer oder je Abschnitt einer; ab = wegnehmen (Augenhoehle, Nuestern)."""
        kn = [knochen] * (len(bahn) - 1) if isinstance(knochen, str) else list(knochen)
        assert len(kn) == len(bahn) - 1, (len(kn), len(bahn))
        self.ketten.append(([(np.array(p, float), a, b) for p, a, b in bahn], kn, weich, np.array(quer, float), ab))

    @staticmethod
    def _abstand(P, A, B, quer):
        (a, wa, ha), (b, wb, hb) = A, B
        d = b - a
        l = max(np.linalg.norm(d), 1e-6)
        d = d / l
        u = quer - d * quer.dot(d)
        u /= max(np.linalg.norm(u), 1e-6)
        v = np.cross(d, u)
        q = P - a
        s = q @ d
        t = np.clip(s / l, 0, 1)
        W, H = wa + (wb - wa) * t, ha + (hb - ha) * t
        m = np.minimum(W, H)
        return (np.sqrt(((q @ u) / W) ** 2 + ((q @ v) / H) ** 2 + ((s - t * l) / m) ** 2) - 1) * m

    def forme(self, fein=0.13, dreiecke=5000, glatt=3):
        """Volumen -> Netz. Merkt sich zu jeder Ecke den Knochen, dessen Kette am naechsten liegt."""
        alle = np.array([p for c in self.ketten for p, _, _ in c[0]])
        rand = 1.2 + max(max(a, b) for c in self.ketten for _, a, b in c[0])
        lo = alle.min(0) - rand
        n = np.ceil((alle.max(0) + rand - lo) / fein).astype(int)
        F = np.full(n, 5.0, np.float32)
        for bahn, _, weich, quer, ab in self.ketten:
            for A, B in zip(bahn, bahn[1:]):
                r = max(A[1], A[2], B[1], B[2]) + weich + 0.6
                a = np.clip(((np.minimum(A[0], B[0]) - r - lo) / fein).astype(int), 0, n)
                b = np.clip(((np.maximum(A[0], B[0]) + r - lo) / fein).astype(int) + 1, 0, n)
                S = tuple(slice(x, y) for x, y in zip(a, b))
                G = np.stack(np.meshgrid(*(lo[i] + fein * np.arange(a[i], b[i]) for i in range(3)), indexing='ij'), -1)
                D = self._abstand(G.reshape(-1, 3), A, B, quer).reshape(G.shape[:3])
                f = F[S]
                if ab:
                    h = np.maximum(weich - np.abs(f + D), 0) / weich
                    F[S] = np.maximum(f, -D) + h * h * weich / 4
                else:
                    h = np.maximum(weich - np.abs(f - D), 0) / weich
                    F[S] = np.minimum(f, D) - h * h * weich / 4
        g = openvdb.FloatGrid(5.0)
        g.copyFromArray(F)
        P, Q = g.convertToQuads(isovalue=0.0)[:2]
        me = bpy.data.meshes.new('haut')
        me.from_pydata((P * fein + lo).tolist(), [], Q[:, ::-1].tolist())
        me.validate()
        o = bpy.data.objects.new('haut', me)
        k.sc.collection.objects.link(o)
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bm = bmesh.new()
        bm.from_mesh(me)
        teile, offen = [], set(bm.verts)                        # nur das groesste Stueck behalten
        while offen:
            s, st = {offen.pop()}, []
            st = list(s)
            while st:
                for e in st.pop().link_edges:
                    for v in e.verts:
                        if v in offen:
                            offen.discard(v), s.add(v), st.append(v)
            teile.append(s)
        gross = max(teile, key=len)
        bmesh.ops.delete(bm, geom=[v for s in teile if s is not gross for v in s], context='VERTS')
        for _ in range(glatt):
            bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        me.calc_loop_triangles()
        roh = len(me.loop_triangles)
        m = o.modifiers.new('weniger', 'DECIMATE')
        m.ratio = min(1, dreiecke / roh)
        bpy.ops.object.modifier_apply(modifier='weniger')
        for p in me.polygons:
            p.use_smooth = True
        V = np.array([v.co for v in me.vertices])
        nah, wer = np.full(len(V), 1e9), np.zeros(len(V), int)
        namen = list(self.K)
        for bahn, kn, _, quer, ab in self.ketten:
            if ab:
                continue
            for A, B, q in zip(bahn, bahn[1:], kn):
                D = self._abstand(V, A, B, quer)
                m_ = D < nah
                nah[m_], wer[m_] = D[m_], namen.index(q)
        self.wer = wer
        self.haut = o
        print(f'Volumen {F.shape}, roh {roh}, Haut {len(me.polygons)} Flaechen, {len(teile)} Stuecke', flush=True)
        return o

    def gelenk(self, kind, r, stufen=3, hin=None, wo=None):
        """Weicher Uebergang am Gelenk zwischen kind und seinem Elternknochen: Zwischenknochen am selben Ort drehen sich anteilig mit.
        hin: Richtung, in der der Anteil waechst (ueber die Strecke 2r); wo(V, grund) darf den Anteil selbst rechnen."""
        eltern, J = self.K[kind]
        namen = list(self.K)
        a, b = namen.index(eltern), namen.index(kind)
        V = np.array([v.co for v in self.haut.data.vertices])
        x = np.clip(((V - np.array(J)) @ np.array(Vector(hin).normalized()) / r + 1) / 2, 0, 1)
        x = wo(V, x) if wo else x
        nr = []
        for i in range(1, stufen + 1):
            n = f'{kind}_{i}'
            self.K[n] = (eltern, J)
            self.halb[n] = (eltern, kind, i / (stufen + 1))
            nr.append(len(self.K) - 1)
        leiter = np.array([a, *nr, b])
        dort = np.isin(self.wer, (a, b))
        if not wo:
            dort &= np.linalg.norm(V - np.array(J), axis=1) < r * 3.0
        self.wer[dort] = leiter[np.round(x[dort] * (stufen + 1)).astype(int)]

    def voll(self, haltung):
        R, weg = haltung
        R = dict(R)
        for q, (e, _) in self.K.items():                         # Geschuetz, Muendungen: bleiben, wie ihr Elternknochen steht
            if q not in R and q not in self.halb:
                R[q] = R[e]
        return {**R, **{n: R[e].slerp(R[q], f) for n, (e, q, f) in self.halb.items()}}, weg

    def farbe(self, name, fn):
        """Eckfarbe fuer den Malstoff: fn(Orte, Normalen) -> 0..1"""
        me = self.haut.data
        V, N = np.array([v.co for v in me.vertices]), np.array([v.normal for v in me.vertices])
        a = me.attributes.new(name, 'FLOAT', 'POINT')
        a.data.foreach_set('value', np.clip(fn(V, N), 0, 1).astype(np.float32))

    # ---- harte Teile -------------------------------------------------------------------------------------------------
    def dazu(self, bm, stoff, knochen, gruppe='haut', glatt=True):
        """knochen: einer oder eine Liste je Ecke; gruppe: haut (Farbtextur), team (graue Textur in Spielerfarbe), licht (leuchtet in Spielerfarbe)"""
        me = bpy.data.meshes.new('teil')
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = glatt
        o = bpy.data.objects.new('teil', me)
        k.sc.collection.objects.link(o)
        me.materials.append(stoff)
        self.hart.append((o, knochen, gruppe))
        return o

    def horn(self, punkte, r, stoff, knochen, seiten=6, **mehr):
        """Kralle, Zahn oder Stachel: Rohr durch die Punkte, das spitz zulaeuft."""
        P = [Vector(p) for p in punkte]
        bm = bmesh.new()
        ringe = []
        for i, p in enumerate(P[:-1]):
            d = (P[i + 1] - P[max(0, i - 1)]).normalized()
            u = d.cross(Vector((0.02, 1, 0.03))).normalized()
            v = d.cross(u)
            q = r * (1 - i / (len(P) - 1)) ** 0.8
            ringe.append([bm.verts.new(p + (u * math.cos(a) + v * math.sin(a)) * q) for a in (math.tau * j / seiten for j in range(seiten))])
        for x, y in zip(ringe, ringe[1:]):
            for j in range(seiten):
                bm.faces.new((x[j], x[(j + 1) % seiten], y[(j + 1) % seiten], y[j]))
        s = bm.verts.new(P[-1])
        for j in range(seiten):
            bm.faces.new((ringe[-1][j], ringe[-1][(j + 1) % seiten], s))
        return self.dazu(bm, stoff, knochen, **mehr)

    @staticmethod
    def auf(bahn, x, g, h):
        """Ort auf der Haut einer Kette: Stelle x, Winkel g (Bogenmass, 0 = oben), Abstand h"""
        for (p, a, b), (q, c, d) in zip(bahn, bahn[1:]):
            if min(p[0], q[0]) - 1e-6 <= x <= max(p[0], q[0]) + 1e-6:
                t = (x - p[0]) / (q[0] - p[0])
                P, Q = Vector(p), Vector(q)
                r = (Q - P).normalized()
                r = r if r.x > 0 else -r
                s = Vector((0, 1, 0))
                return P.lerp(Q, t) + s * math.sin(g) * (a + (c - a) * t + h) + r.cross(s) * math.cos(g) * (b + (d - b) * t + h)
        raise ValueError(x)

    def niete(self, bahn, x, grad, h, r, stoff, knochen):
        self.kugel(self.auf(bahn, x, math.radians(grad), h), r, stoff, knochen, u=5, v=4)

    def platte(self, bahn, x0, x1, breit, stoff, knochen, dick=0.22, ab=0.10, laengs=5, quer=10, gruppe='team', mitte=0.0, spitz=0.0):
        """Panzerplatte, die sich an eine Kette schmiegt: bahn wie bei kette, x0..x1 laengs (nach x), breit = Winkel um die Laengsachse."""
        aus = lambda x, g, h: self.auf(bahn, x, g, h)
        bm = bmesh.new()
        L = []
        for h in (ab + dick, ab - 0.12):
            L.append([])
            for i in range(laengs + 1):
                z = []
                for j in range(quer + 1):
                    c = j / quer * 2 - 1
                    t = i / laengs
                    x = x0 + (x1 - x0) * (t + (1 - 2 * t) * spitz * c * c * (t < 0.5))
                    z.append(bm.verts.new(aus(x, math.radians(mitte + breit * c), h - (0.10 if h > ab and (i in (0, laengs) or j in (0, quer)) else 0))))
                L[-1].append(z)
        O, U = L
        for i in range(laengs):
            for j in range(quer):
                bm.faces.new((O[i][j], O[i][j + 1], O[i + 1][j + 1], O[i + 1][j]))
        for i in range(laengs):
            for j in (0, quer):
                bm.faces.new((O[i][j], O[i + 1][j], U[i + 1][j], U[i][j]))
        for j in range(quer):
            for i in (0, laengs):
                bm.faces.new((O[i][j], O[i][j + 1], U[i][j + 1], U[i][j]))
        o = self.dazu(bm, stoff, knochen, gruppe)
        o.data.set_sharp_from_angle(angle=math.radians(50))
        return o

    def rohr(self, punkte, r, stoff, knochen, gruppe='haut', seiten=6):
        """Kabel; haengt an einem Knochen"""
        o = k.schlauch(punkte, r, 'graphit', seiten=seiten, unterteilt=3)
        o = o or k.TEILE[-1][0]
        o.data.materials.clear()
        o.data.materials.append(stoff)
        self.hart.append((o, knochen, gruppe))

    def nimm(self, o, stoff, knochen, gruppe='haut'):
        """Teil aus dem Baukasten der Maschinen (quader, walze ...) uebernehmen"""
        o.data.materials.clear()
        o.data.materials.append(stoff)
        self.hart.append((o, knochen, gruppe))
        return o

    def kugel(self, ort, r, stoff, knochen, gruppe='haut', u=10, v=7):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1, matrix=Matrix.Translation(ort) @ Matrix.Diagonal((*(r if hasattr(r, '__len__') else (r,) * 3), 1)))
        return self.dazu(bm, stoff, knochen, gruppe)

    # ---- Ausgabe -----------------------------------------------------------------------------------------------------
    def schreibe(self, ordner, bewegungen, groesse=1024, team=512, proben=48, mass=1.0, kasten=(5, 3, 7)):
        """bewegungen: [(Endung, Haltungen, Bilder je Sekunde)]; Haltung = ({Knochen: Quaternion Welt}, Weg des ersten Knochens)"""
        os.makedirs(ordner, exist_ok=True)
        bewegungen = [(e, [self.voll(h) for h in B], r) for e, B, r in bewegungen]
        gruppen = {'haut': [(self.haut, None)], 'team': [], 'licht': [], 'kiste': []}
        for o, kn, g in self.hart:
            gruppen[g].append((o, kn))
        nr = {q: i + 1 for i, q in enumerate(self.K)}
        ort = {q: o for q, (_, o) in self.K.items()}
        namen = list(self.K)
        M, H, summe = [], [], 0
        self.netze = []
        for g, (netz, stoff, bild, px) in {'haut': ('KOERPER', w.vertex_material('stoff'), self.name, groesse), 'team': ('HOUSECOLOR01', w.vertex_material('farbe'), self.name + 'g', team),
                                           'licht': ('LICHT01', k.gluehen(), None, 0), 'kiste': ('BOX', w.vertex_material('stoff'), self.name + 'k', 256)}.items():
            if not gruppen[g]:
                continue
            for o, kn in gruppen[g]:                               # Knochen als Merkmal, das das Verbinden uebersteht
                a = o.data.attributes.new('knochen', 'INT', 'POINT')
                a.data.foreach_set('value', self.wer if kn is None else [namen.index(q) for q in kn] if isinstance(kn, list) else [namen.index(kn)] * len(o.data.vertices))
            o = k._verbinde([o for o, _ in gruppen[g]], netz)
            if px:
                self._backe(o, px, os.path.join(ordner, bild + '.png'), proben)
            P, No, U, T = k.eckdaten(o, Vector((0, 0, 0)))
            B0 = [0] * len(o.data.vertices)
            o.data.attributes['knochen'].data.foreach_get('value', B0)
            oft = {tuple(round(c, 3) for c in o.matrix_world @ v.co): B0[v.index] for v in o.data.vertices}
            B = [oft[tuple(round(c, 3) for c in p)] for p in P]
            assert len(P) < 16000 and len(T) < 20000, (netz, len(P), len(T))
            lokal = [tuple((Vector(p) - ort[namen[b]]) * mass) for p, b in zip(P, B)]
            M.append(w.mesh(self.name, netz, lokal, No, U, T, stoff, texture=bild + '.tga' if bild else None, bones=[b + 1 for b in B]))
            H.append((0, f'{self.name}.{netz}'))
            summe += len(T)
            self.netze.append((np.array(P), np.array(No), U, T, np.array(B), bild, g))
            print(f'  {netz}: {len(T)} Dreiecke, {len(P)} Ecken', flush=True)
        piv = [('ROOTTRANSFORM', -1, (0, 0, 0), (0, 0, 0, 1))]
        for q, (e, p) in self.K.items():
            piv.append((q, nr[e] if e else 0, tuple((p - (ort[e] if e else Vector())) * mass), (0, 0, 0, 1)))
        H.append((1, f'{self.name}.PICKBOX'))
        kast = w.Chunk(w.BOX, struct.pack('<2I', 0x10000, 1) + w.name_field(f'{self.name}.PICKBOX', 32) + b'\x08\x08\x88\0' + struct.pack('<6f', 0, 0, 0, *kasten))
        with open(os.path.join(ordner, self.name + '.W3D'), 'wb') as f:
            f.write(w.write([w.hierarchy(self.name, piv)] + M + [kast, w.hlod(self.name, self.name, H)]))
        for endung, B, rate in bewegungen:
            kan = []
            erster = namen[0]
            for i, a in enumerate((w.ANIM_CHANNEL_X, w.ANIM_CHANNEL_Y, w.ANIM_CHANNEL_Z)):
                kan.append((1, a, [b[1][i] * mass for b in B]))
            for q, (e, _) in self.K.items():
                werte, vor = [], None
                for R, _ in B:
                    d = (R[e].conjugated() @ R[q]) if e else R[q].copy()
                    if vor and d.dot(vor) < 0:                       # Quaternionen ohne Vorzeichensprung
                        d.negate()
                    vor = d
                    werte.append((d.x, d.y, d.z, d.w))
                if q == erster or any(abs(x[3]) < 0.999999 for x in werte):
                    kan.append((nr[q], w.ANIM_CHANNEL_Q, werte))
            with open(os.path.join(ordner, self.name + endung + '.W3D'), 'wb') as f:
                f.write(w.write([w.animation(self.name + endung, self.name, len(B), rate, kan)]))
        print(f'{self.name}: {summe} Dreiecke, {len(piv)} Knochen, {len(bewegungen)} Bewegungen', flush=True)

    @staticmethod
    def _backe(o, groesse, datei, proben):
        bpy.ops.object.select_all(action='DESELECT')
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        while o.data.uv_layers:
            o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name='UV')
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(70), island_margin=0.0, area_weight=0.0)
        bpy.ops.uv.average_islands_scale()
        bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=2.0 / groesse)
        bpy.ops.object.mode_set(mode='OBJECT')
        bild = bpy.data.images.new('Ziel', groesse, groesse)
        for s in o.material_slots:
            n = s.material.node_tree.nodes
            z = n.get('Ziel') or n.new('ShaderNodeTexImage')
            z.name, z.image = 'Ziel', bild
            n.active = z
        k._cycles(proben)
        bpy.ops.object.bake(type='EMIT', margin=8, margin_type='EXTEND')
        bild.filepath_raw, bild.file_format = datei, 'PNG'
        bild.save()

    def orte(self, haltung):
        """Knochenorte einer Haltung, gerechnet wie im Spiel."""
        R, weg = haltung
        X = {}
        for q, (e, p) in self.K.items():
            X[q] = X[e] + R[e] @ (p - self.K[e][1]) if e else p + Vector(weg)
        return X

    def bilder(self, ordner, ziel, haltungen, breite=640, hoehe=420, abstand=60, blick=(0, 0, 8), spalten=4, proben=24, teamfarbe=(0.05, 0.22, 0.75)):
        """Bogen mit Haltungen [(Haltung, Winkel, Neigung)], verformt wie im Spiel, mit der gebackenen Textur."""
        for o in list(k.sc.objects):
            bpy.data.objects.remove(o)
        namen = list(self.K)
        def stoff(bild, g):
            m = bpy.data.materials.new('S')
            m.use_nodes = True
            n, l = m.node_tree.nodes, m.node_tree.links
            p = n['Principled BSDF']
            p.inputs['Roughness'].default_value = 0.75
            if g == 'licht':
                p.inputs['Emission Color'].default_value, p.inputs['Emission Strength'].default_value = (*teamfarbe, 1), 4
                return m
            t = n.new('ShaderNodeTexImage')
            t.image = bpy.data.images.load(os.path.join(ordner, bild + '.png'))
            aus = t.outputs[0]
            if g == 'team':
                x = n.new('ShaderNodeMix')
                x.data_type, x.blend_type = 'RGBA', 'MULTIPLY'
                x.inputs[0].default_value = 1
                l.new(aus, x.inputs[6])
                x.inputs[7].default_value = (*(min(1, c * 1.6) for c in teamfarbe), 1)
                aus = x.outputs[2]
            l.new(aus, p.inputs['Base Color'])
            return m
        obs = []
        for P, No, U, T, B, bild, g in self.netze:
            me = bpy.data.meshes.new('b')
            me.from_pydata(P.tolist(), [], T)
            uv = me.uv_layers.new(name='UV')
            for lo in me.loops:
                uv.data[lo.index].uv = U[lo.vertex_index]
            for p in me.polygons:
                p.use_smooth = True
            o = bpy.data.objects.new('b', me)
            me.materials.append(stoff(bild, g))
            k.sc.collection.objects.link(o)
            obs.append((o, P, No, B))
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, size=300)
        me = bpy.data.meshes.new('boden')
        bm.to_mesh(me)
        b = bpy.data.objects.new('boden', me)
        m = bpy.data.materials.new('boden')
        m.use_nodes = True
        m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.20, 0.17, 0.10, 1)
        me.materials.append(m)
        k.sc.collection.objects.link(b)
        s = bpy.data.lights.new('s', 'SUN')
        s.energy, s.angle = 3.6, 0.02
        so = bpy.data.objects.new('s', s)
        so.rotation_euler = (math.radians(38), math.radians(12), math.radians(-35))
        k.sc.collection.objects.link(so)
        k.sc.world = bpy.data.worlds.new('w')
        k.sc.world.use_nodes = True
        k.sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.62, 0.72, 1)
        k.sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.55
        c = bpy.data.cameras.new('k')
        c.lens = 60
        co = bpy.data.objects.new('k', c)
        k.sc.collection.objects.link(co)
        k.sc.camera = co
        k._cycles(proben)
        k.sc.cycles.use_denoising = True
        k.sc.render.resolution_x, k.sc.render.resolution_y, k.sc.render.resolution_percentage = breite, hoehe, 100
        einzeln = []
        for i, (h, winkel, neig) in enumerate(haltungen):
            h = self.voll(h)
            X = self.orte(h)
            A = np.array([np.array(h[0][q].to_matrix()) for q in namen])
            O = np.array([X[q] for q in namen])
            K0 = np.array([self.K[q][1] for q in namen])
            for o, P, No, Bn in obs:
                V = np.einsum('nij,nj->ni', A[Bn], P - K0[Bn]) + O[Bn]
                o.data.vertices.foreach_set('co', V.astype(np.float32).ravel())
                o.data.normals_split_custom_set_from_vertices(np.einsum('nij,nj->ni', A[Bn], No).tolist())
                o.data.update()
            a, n = math.radians(winkel), math.radians(neig)
            z = Vector(blick)
            co.location = z + abstand * Vector((math.cos(a) * math.cos(n), math.sin(a) * math.cos(n), math.sin(n)))
            co.rotation_euler = (z - co.location).to_track_quat('-Z', 'Y').to_euler()
            datei = f'{ziel[:-4]}-{i:02d}.png'
            k.sc.render.filepath = datei
            bpy.ops.render.render(write_still=True)
            einzeln.append(datei)
        zeilen = -(-len(einzeln) // spalten)
        B = np.zeros((zeilen * hoehe, spalten * breite, 4), np.float32)
        for i, d in enumerate(einzeln):
            q = bpy.data.images.load(d)
            z, s_ = divmod(i, spalten)
            B[(zeilen - 1 - z) * hoehe:(zeilen - z) * hoehe, s_ * breite:(s_ + 1) * breite] = k._pixel(q)
            os.remove(d)
        q = bpy.data.images.new('bogen', spalten * breite, zeilen * hoehe)
        q.pixels.foreach_set(B.ravel())
        q.filepath_raw, q.file_format = ziel, 'PNG'
        q.save()


# ---- Malstoffe: fertige Farbe im Leuchtkanal, zum Backen --------------------------------------------------------------
class Stoff:
    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.n, self.l = self.m.node_tree.nodes, self.m.node_tree.links
        self.n.clear()
        self.ort = self('ShaderNodeNewGeometry').outputs['Position']

    def __call__(self, typ, *ein, **attr):
        q = self.n.new(typ)
        for a, v in attr.items():
            if a[0] != '_':
                setattr(q, a, v)
        for i, v in [*enumerate(ein), *((a[1:].replace('_', ' '), v) for a, v in attr.items() if a[0] == '_')]:
            if v is None:
                continue
            if isinstance(v, bpy.types.NodeSocket):
                self.l.new(v, q.inputs[i])
            else:
                q.inputs[i].default_value = v
        return q

    def r(self, art, a, b=None, c=None):
        return self('ShaderNodeMath', a, b, c, operation=art, use_clamp=False).outputs[0]

    def rampe(self, x, a, b, von=0.0, bis=1.0):
        return self('ShaderNodeMapRange', x, a, b, von, bis, interpolation_type='SMOOTHSTEP').outputs[0]

    def misch(self, t, a, b):
        q = self('ShaderNodeMix', data_type='RGBA')
        for i, v in ((0, t), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket):
                self.l.new(v, q.inputs[i])
            else:
                q.inputs[i].default_value = (*v, 1) if hasattr(v, '__len__') else v
        return q.outputs[2]

    def merkmal(self, name):
        return self('ShaderNodeAttribute', attribute_name=name).outputs['Fac']

    def rausch(self, gross, stufen=4, ort=None):
        return self('ShaderNodeTexNoise', _Vector=ort or self.ort, _Scale=gross, _Detail=float(stufen)).outputs[0]

    def fertig(self, farbe, relief=None, tief=0.08, schatten=3.0, oben=(0.34, 1.18)):
        """Licht von oben und Schatten in den Ecken eingemalt."""
        nor = self('ShaderNodeBump', _Height=relief, _Distance=tief, _Strength=1.0).outputs[0] if relief else self('ShaderNodeNewGeometry').outputs['Normal']
        z = self('ShaderNodeSeparateXYZ', nor).outputs[2]
        licht = self.rampe(z, -0.9, 0.9, *oben)
        ao = self('ShaderNodeAmbientOcclusion', samples=8, _Distance=schatten).outputs['AO']
        licht = self.r('MULTIPLY', licht, self.r('POWER', ao, 1.5))
        v = self('ShaderNodeVectorMath', farbe, operation='SCALE')
        self.l.new(licht, v.inputs['Scale'])
        self.l.new(self('ShaderNodeEmission', v.outputs[0]).outputs[0], self('ShaderNodeOutputMaterial').inputs[0])
        return self.m


def haut(ruecken, flanke, flecken, bauch, streifen=0.55, schuppe=3.6):
    """Schuppenhaut: Eckfarben 'bauch' (hell unten) und 'dunkel' (Schnauze, Fuesse)"""
    s = Stoff('haut')
    st = s('ShaderNodeTexWave', _Vector=s.ort, _Scale=streifen, _Distortion=3.2, _Detail=2.0, _Detail_Scale=0.8, bands_direction='X').outputs['Fac']
    grob, fein = s.rausch(0.5), s.rausch(5.0, 6)
    b = s.merkmal('bauch')
    f = s.misch(s.rampe(grob, 0.35, 0.68), ruecken, tuple(c * 0.66 for c in ruecken))
    f = s.misch(s.r('MULTIPLY', s.rampe(st, 0.44, 0.60), s.merkmal('streifen')), f, flecken)
    f = s.misch(s.r('MULTIPLY', s.merkmal('flanke'), 0.8), f, flanke)
    f = s.misch(b, f, bauch)
    f = s.misch(s.r('MULTIPLY', s.merkmal('dunkel'), 0.75), f, tuple(c * 0.45 for c in flecken))
    zelle = s('ShaderNodeTexVoronoi', _Vector=s.ort, _Scale=schuppe, feature='DISTANCE_TO_EDGE').outputs['Distance']
    gross = s('ShaderNodeTexVoronoi', _Vector=s.ort, _Scale=schuppe * 0.42, feature='DISTANCE_TO_EDGE').outputs['Distance']
    farbe_je = s('ShaderNodeTexVoronoi', _Vector=s.ort, _Scale=schuppe).outputs['Color']
    f = s.misch(0.09, f, s.misch(s.rampe(s('ShaderNodeSeparateXYZ', farbe_je).outputs[0], 0.2, 0.8), tuple(c * 0.4 for c in ruecken), tuple(min(1, c * 2.0) for c in bauch)))
    fuge = s.r('MULTIPLY', s.rampe(zelle, 0.0, 0.08, 0.68, 1.0), s.rampe(gross, 0.0, 0.06, 0.80, 1.0))
    f = s.misch(s.r('SUBTRACT', 1.0, fuge), f, tuple(c * 0.22 for c in ruecken))
    narbe = s('ShaderNodeTexWave', _Vector=s.ort, _Scale=0.21, _Distortion=16.0, _Detail=2.0, bands_direction='DIAGONAL').outputs['Fac']
    f = s.misch(s.r('MULTIPLY', s.rampe(narbe, 0.985, 0.998), s.rampe(grob, 0.52, 0.6, 0, 0.8)), f, (0.42, 0.20, 0.15))
    h = s.r('ADD', s.rampe(zelle, 0.0, 0.16), s.r('MULTIPLY', s.rampe(gross, 0.0, 0.2), 1.3))
    return s.fertig(f, s.r('ADD', h, s.r('MULTIPLY', fein, 0.6)), 0.10)


def horn(farbe=(0.10, 0.085, 0.065), spitze=(0.42, 0.36, 0.26)):
    s = Stoff('horn')
    return s.fertig(s.misch(s.rampe(s.rausch(3.0), 0.35, 0.7), farbe, spitze), schatten=0.8, oben=(0.6, 1.2))


def zahn():
    s = Stoff('zahn')
    return s.fertig(s.misch(s.rausch(4.0), (0.72, 0.65, 0.47), (0.42, 0.34, 0.20)), schatten=0.4, oben=(0.7, 1.1))


def einfach(name, farbe, **mehr):
    s = Stoff(name)
    return s.fertig(s.misch(s.rampe(s.rausch(2.5), 0.3, 0.7), farbe, tuple(c * 0.7 for c in farbe)), **mehr)


def metall(name='metall', farbe=(0.13, 0.125, 0.12), blank=(0.42, 0.40, 0.37), rost=(0.17, 0.075, 0.03)):
    """Abgenutztes Blech: blanke Kanten, Kratzer, Schmutz in den Ecken; hell und grau ergibt es die Spielerfarbe."""
    s = Stoff(name)
    ecke = s('ShaderNodeBevel', samples=6, _Radius=0.10).outputs[0]
    nor = s('ShaderNodeNewGeometry').outputs['Normal']
    kante = s.r('SUBTRACT', 1.0, s('ShaderNodeVectorMath', ecke, nor, operation='DOT_PRODUCT').outputs['Value'])
    r = s.rausch(3.2, 6)
    abrieb = s.r('MULTIPLY', s.rampe(kante, 0.015, 0.09), s.rampe(r, 0.36, 0.56))
    gestreckt = s('ShaderNodeVectorMath', s.ort, (1.2, 14.0, 14.0), operation='MULTIPLY').outputs[0]
    kratz = s.rampe(s.rausch(1.0, 3, gestreckt), 0.70, 0.76, 0, 0.6)
    f = s.misch(s.rampe(s.rausch(0.9), 0.35, 0.7), farbe, tuple(c * 0.72 for c in farbe))
    f = s.misch(s.rampe(r, 0.60, 0.74, 0, 0.7), f, rost)
    f = s.misch(s.r('MAXIMUM', abrieb, kratz), f, blank)
    return s.fertig(f, schatten=1.0, oben=(0.6, 1.15))


# ---- Bewegungslehre ----------------------------------------------------------------------------------------------------
def dreh(achse, grad):
    return Quaternion({'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[achse], math.radians(grad))


def weich(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def kurve(t, *punkte):
    """Weicher Verlauf durch (Zeit, Wert)."""
    for (a, x), (b, y) in zip(punkte, punkte[1:]):
        if t <= b:
            return x + (y - x) * weich((t - a) / max(b - a, 1e-6))
    return punkte[-1][1]


def zwei_glieder(h, z, l1, l2, knie=1):
    """Winkel (Grad, um y, 0 = nach unten, positiv = nach vorn) beider Glieder in der Ebene x/z; knie = +1: Knie zeigt nach vorn."""
    dx, dz = z[0] - h[0], h[2] - z[2]
    l = min(max(math.hypot(dx, dz), abs(l1 - l2) + 0.01), (l1 + l2) * 0.998)
    g = math.atan2(dx, dz)
    a = math.acos(max(-1, min(1, (l1 * l1 + l * l - l2 * l2) / (2 * l1 * l))))
    o = g + knie * a
    kx, kz = l1 * math.sin(o), l1 * math.cos(o)
    zx, zz = l * math.sin(g), l * math.cos(g)
    return math.degrees(o), math.degrees(math.atan2(zx - kx, zz - kz))
