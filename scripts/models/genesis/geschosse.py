"""Geschosse von Genesis: Stachel, Bauchbombe, Saeureklumpen. Mitte im Ursprung, Flug nach +x.

  blender -b --factory-startup -P geschosse.py -- <Ordner> [schaubild.png]     JGNGSTA, JGNGBOM, JGNGSAE
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mercer'))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import baukasten as k  # noqa: E402
from baukasten import Matrix, drehteil, kugel, quader  # noqa: E402

k.FARBEN.update(knochen=(0.42, 0.35, 0.24), saeure=(0.30, 0.62, 0.04), graphit=(0.10, 0.10, 0.095))
QUER = Matrix.Rotation(math.radians(90), 4, 'Y')


def stachel():
    drehteil([(0, -4.6), (.42, -4.3), (.62, -2.6), (.52, .5), (.28, 3.2), (0, 5.4)], 'knochen', wo=QUER, seiten=8)
    drehteil([(.70, -3.0), (.72, -2.4), (.60, -2.3)], 'stahl', wo=QUER, seiten=8, zu=False)


def bombe():
    drehteil([(0, -3.4), (.55, -3.3), (.95, -1.8), (1.0, 1.2), (.75, 2.4), (.3, 3.0), (0, 3.1)], 'graphit', wo=QUER, seiten=12)
    drehteil([(1.05, -.2), (1.05, .7)], 'team', wo=QUER, seiten=12, zu=False)
    for i in range(4):
        quader((-3.2, 0, .95), (1.6, .14, 1.3), 'stahl', .03, wo=Matrix.Rotation(math.radians(45 + 90 * i), 4, 'X'))


def saeure():
    for x, y, z, r in ((0, 0, 0, 1.9), (-1.7, .5, .3, 1.25), (-1.3, -.8, -.4, 1.1), (-3.2, .1, .1, .75), (-4.5, .3, -.2, .42), (.9, .7, .6, 1.0)):
        kugel((x, y, z), r, 'saeure', 10, 7)


if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:]
    os.makedirs(arg[0], exist_ok=True)
    for name, baue in (('JGNGSTA', stachel), ('JGNGBOM', bombe), ('JGNGSAE', saeure)):
        k.neu(0, 0)
        baue()
        k.schreibe(name, arg[0], name, name + 'g', 256, 16, teamgroesse=64)
