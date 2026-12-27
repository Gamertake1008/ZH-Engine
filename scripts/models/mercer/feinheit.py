"""Feinzeichnung der Fahrzeuge: jede groessere Panzerplatte wird in Felder geteilt (dunkle Fuge, heller Rand, Nieten) und bekommt Gitter, Luken und Griffe.

Das alles ist eigene, sehr feine Geometrie in der Schicht 'fein' bzw. 'feinteam'. Sie geht nicht ins Spiel, sondern wird in die Textur des einfachen
Modells gebacken (baukasten.backe) und ist auf den Knopfbildern direkt zu sehen. Warum: Die Originale leben von genau dieser Zeichnung, glatte Flaechen
mit Rauschen darauf sehen neben ihnen nach Spielzeug aus.
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

import baukasten as k

PLATTEN = ('weiss', 'hell', 'graphit', 'team')


def _teil(bm, stoffe, kn, haus):
    me = bpy.data.meshes.new('fein')
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('fein', me)
    k.sc.collection.objects.link(o)
    for s in stoffe:
        me.materials.append(k.stoff(s))
    k.TEILE.append((o, kn, 'feinteam' if haus else 'fein'))
    return o


def _kasten(bm, M, g, stoff):
    """Quader mit eigener Lage in das gemeinsame Netz."""
    f0 = len(bm.faces)
    bmesh.ops.create_cube(bm, size=1.0, matrix=M @ Matrix.Diagonal((*g, 1)))
    bm.faces.ensure_lookup_table()
    for f in bm.faces[f0:]:
        f.material_index = stoff


def _niete(bm, M, r, stoff):
    f0 = len(bm.faces)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=r, radius2=r * 0.62, depth=r * 0.7, matrix=M @ Matrix.Translation((0, 0, r * 0.2)))
    bm.faces.ensure_lookup_table()
    for f in bm.faces[f0:]:
        f.material_index = stoff


def _feld(R, bm, P, X, Y, N, gross):
    """Ein Feld ausgestalten: P Ecken, X/Y Richtungen, N Normale."""
    m = sum(P, Vector()) / len(P)
    b = max(p.dot(X) for p in P) - min(p.dot(X) for p in P)
    h = max(p.dot(Y) for p in P) - min(p.dot(Y) for p in P)
    M = Matrix.Translation(m + N * 0.05) @ Matrix((X, Y, N)).transposed().to_4x4()
    recht = len(P) == 4 and abs(sum(((P[i] - P[i - 1]).length for i in range(4))) - 2 * (b + h)) < 0.10 * (b + h)
    if min(b, h) > 3.2 and R.random() < 0.45:                 # Schrauben in den Ecken und an langen Kanten
        for i, p in enumerate(P):
            q = P[(i + 1) % len(P)]
            l = (q - p).length
            innen = N.cross(q - p).normalized() * 0.70
            n = max(1, int(l / 2.9))
            for j in range(n):
                t = (j + 0.5) / n if n > 1 else 0.5
                if l > 3:
                    _niete(bm, Matrix.Translation(p.lerp(q, t) + innen + N * 0.05) @ M.to_3x3().to_4x4(), 0.17, 3)
    if not recht or min(b, h) < 4.2:
        return
    w = R.random()
    bb, hh = min(b * 0.5, 6.0), min(h * 0.5, 4.6)
    if w < 0.24:                                              # buendige Wartungsklappe mit Schrauben und Griffmulde
        _kasten(bm, M, (bb + 0.30, hh + 0.30, 0.08), 1)
        _kasten(bm, M @ Matrix.Translation((0, 0, 0.05)), (bb, hh, 0.12), 2)
        _kasten(bm, M @ Matrix.Translation((0, 0, 0.07)), (bb - 0.3, hh - 0.3, 0.12), R.choice((0, 4, 5)))
        _kasten(bm, M @ Matrix.Translation((bb * 0.30, 0, 0.10)), (0.42, hh * 0.34, 0.12), 1)
        for a in (-1, 1):
            for c in (-1, 0, 1):
                _niete(bm, M @ Matrix.Translation((a * (bb / 2 - 0.42), c * (hh / 2 - 0.42), 0.12)), 0.15, 3)
    elif w < 0.34 and gross:                                  # rutschfester Belag: feines Riffelfeld
        n = int(min(b * 0.8, 9) / 0.55)
        for i in range(n):
            _kasten(bm, M @ Matrix.Translation(((i + 0.5) * 0.55 - n * 0.275, 0, 0.04)), (0.26, min(h * 0.75, 6), 0.08), 5 if i % 2 else 4)


def _teile_flaeche(o, kn, art, R):
    haus = art == 'team'
    ton = R.choice(('', '', '+a', '+b'))
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.transform(o.matrix_world)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.0), verts=bm.verts, edges=bm.edges)
    fertig = bmesh.new()
    for f in list(bm.faces):
        N = f.normal.copy()
        P = [v.co.copy() for v in f.verts]
        if f.calc_area() < 14 or N.z < -0.6:
            continue
        # Laengsrichtung: moeglichst die Fahrzeuglaenge
        X = Vector((1, 0, 0)) - N * N.x
        if X.length < 0.35:
            X = Vector((0, 1, 0)) - N * N.y
        X.normalize()
        Y = N.cross(X)
        b = max(p.dot(X) for p in P) - min(p.dot(X) for p in P)
        h = max(p.dot(Y) for p in P) - min(p.dot(Y) for p in P)
        if min(b, h) < 2.2:
            continue
        g = bmesh.new()
        g.faces.new([g.verts.new(p + N * 0.03) for p in P])
        for achse, l, mass in ((X, b, 14.0), (Y, h, 10.0)):   # aufteilen, nie genau gleich
            n = max(1, round(l / mass))
            a0 = min(p.dot(achse) for p in P)
            for i in range(1, n):
                t = a0 + l * (i + R.uniform(-0.16, 0.16)) / n
                bmesh.ops.bisect_plane(g, geom=list(g.verts) + list(g.edges) + list(g.faces), plane_co=achse * t, plane_no=achse, dist=1e-4)
        bmesh.ops.split_edges(g, edges=g.edges)
        felder = [[v.co.copy() for v in q.verts] for q in g.faces if q.calc_area() > 1.0]
        # Fuge dunkel, Rand hell, Feld in leicht eigenem Ton
        for breit, stoff in ((0.13, 1), (0.15, 2)):
            innen = [q for q in g.faces if q.material_index == 0]
            r = bmesh.ops.inset_individual(g, faces=innen, thickness=breit, depth=0.0, use_even_offset=True)
            for q in r['faces']:
                q.material_index = stoff
        for achse in (X, Y):                                  # an spitzen Ecken schiesst der Rand sonst weit ueber das Blech hinaus
            w = [p.dot(achse) for p in P]
            for v in g.verts:
                d = v.co.dot(achse)
                v.co += achse * (min(max(d, min(w)), max(w)) - d)
        for q in g.faces:
            if q.material_index == 0 and R.random() < 0.4:
                q.material_index = R.choice((4, 5))
            if (q.normal.dot(N)) < 0:
                q.normal_flip()
        me = bpy.data.meshes.new('zw')
        g.to_mesh(me)
        g.free()
        fertig.from_mesh(me)
        bpy.data.meshes.remove(me)
        for Q in felder:
            _feld(R, fertig, Q, X, Y, N, b * h > 90)
    bm.free()
    if not fertig.faces:
        fertig.free()
        return
    _teil(fertig, (art + ton, art + '+fuge', art + '+rand', art + '+niete', art + '+a', art + '+b'), kn, haus)


def schrift(text, M, hoch, art='schwarz', knochen='ROOTTRANSFORM', team=False):
    """Schablonenschrift auf eine Flaeche; M: x = Leserichtung, z = aus der Flaeche heraus."""
    c = bpy.data.curves.new('schrift', 'FONT')
    c.body, c.size, c.align_x, c.align_y = text, hoch, 'CENTER', 'CENTER'
    c.offset = 0.02 * hoch
    t = bpy.data.objects.new('schrift', c)
    k.sc.collection.objects.link(t)
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(t)
    me.transform(M @ Matrix.Translation((0, 0, 0.42)))
    me.materials.clear()
    me.materials.append(k.stoff(art))
    o = bpy.data.objects.new('schrift', me)
    k.sc.collection.objects.link(o)
    k.TEILE.append((o, knochen, 'feinteam' if team else 'fein'))


def zeichne(saat=7):
    """Alle Platten des Fahrzeugs in k.TEILE verfeinern."""
    R = random.Random(saat)
    for o, kn, schicht in list(k.TEILE):
        art = o.data.materials[0].name.split('.')[0]
        if schicht in ('rumpf', 'team') and art in PLATTEN and not (art == 'graphit' and len(o.data.polygons) > 60):
            _teile_flaeche(o, kn, art, R)
