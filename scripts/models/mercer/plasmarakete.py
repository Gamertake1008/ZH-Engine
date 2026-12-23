"""Plasmarakete der Hornisse: schlanker Pfeil mit leuchtender Spitze, vier Flossen und Triebwerksflamme in Spielerfarbe.

  blender -b --factory-startup -P plasmarakete.py -- <Ordner> 0 0      Modell JGMHRM, Knochen SCHWEIF am Triebwerk
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import fahrwerk as f  # noqa: E402
from baukasten import Matrix, Vector, bmesh, bpy, drehteil, knochen  # noqa: E402
from detail import Satz, hin  # noqa: E402

VORN = Matrix.Rotation(1.5708, 4, 'Y')


def baue(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden)
    drehteil([(0.9, -8.0), (1.25, -7.0), (1.25, 4.4), (1.1, 5.4)], 'graphit', wo=VORN, seiten=16)
    drehteil([(1.05, 5.4), (1.0, 6.6), (0.6, 8.4), (0, 9.4)], 'licht', wo=VORN, seiten=14, schicht='licht')
    drehteil([(1.32, -1.0), (1.32, 0.4)], 'licht', wo=VORN, seiten=16, zu=False, schicht='licht')
    S = Satz()
    for z in (-1.4, 0.4, 4.2):
        S.dreh(VORN @ hin(z=z), [(1.25, 0), (1.5, 0.05), (1.5, 0.35), (1.25, 0.4)], 'hell', 16, False)
    for i in range(4):
        S.kasten(VORN @ hin(dreh=45 + i * 90) @ hin(2.3, 0, -6.0), (2.6, 0.22, 2.8), 'weiss', 0.05, (0.6, 1.0))
        S.kasten(VORN @ hin(dreh=45 + i * 90) @ hin(1.7, 0, 2.6), (1.2, 0.18, 1.6), 'weiss', 0.05, (0.5, 1.0))
    S.fertig()
    knochen('SCHWEIF', (-8, 0, 0))
    for laenge, hoch in ((26.0, 6.4), (13.0, 3.6)):
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new('UV')
        for q in (Vector((0, 0, 1)), Vector((0, 1, 0))):
            g = bm.faces.new([bm.verts.new(Vector((-7.0 - x * laenge, 0, 0)) + q * h * hoch / 2) for x, h in ((0, -1), (1, -1), (1, 1), (0, 1))])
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
    f.haupt('JGMHRM', baue, mass=0.42)
