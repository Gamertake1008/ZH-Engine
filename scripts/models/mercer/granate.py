"""Leuchtende Granate des Zenit: kleiner heller Kern in Spielerfarbe mit langem Lichtschweif.

  blender -b --factory-startup -P granate.py -- <Ordner> 0 0      Modell JGMZNG
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import fahrwerk as f  # noqa: E402
from baukasten import Matrix, Vector, bmesh, bpy, drehteil, knochen  # noqa: E402

VORN = Matrix.Rotation(1.5708, 4, 'Y')


def baue(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden)
    drehteil([(0.0, -5.0), (1.3, -3.4), (1.9, 0.0), (1.5, 2.6), (0.0, 5.4)], 'licht', wo=VORN, seiten=10, schicht='licht')
    knochen('SCHWEIF', (0, 0, 0))
    for laenge, hoch in ((62.0, 11.0), (30.0, 6.0)):           # vorn am Kern hell, nach hinten auslaufend
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new('UV')
        for q in (Vector((0, 0, 1)), Vector((0, 1, 0))):
            g = bm.faces.new([bm.verts.new(Vector((9.0 - x * laenge, 0, 0)) + q * h * hoch / 2) for x, h in ((0, -1), (1, -1), (1, 1), (0, 1))])
            for l, w in zip(g.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
                l[uv].uv = w
        me = bpy.data.meshes.new('blitz')
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new('blitz', me)
        k.sc.collection.objects.link(o)
        me.materials.append(k.leuchtstoff())
        k.TEILE.append((o, 'SCHWEIF', 'blitz'))


if __name__ == '__main__':
    f.haupt('JGMZNG', baue)
