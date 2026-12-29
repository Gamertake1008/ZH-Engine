"""Geschosse von Genesis: Stachel, Bauchbombe, Saeureklumpen. Mitte im Ursprung, Flug nach +x.

  blender -b --factory-startup -P geschosse.py -- <Ordner> [schaubild.png]     JGNGSTA, JGNGBOM, JGNGSAE
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mercer'))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import baukasten as k  # noqa: E402
from baukasten import Matrix, drehteil, kugel, quader, zug  # noqa: E402

k.FARBEN.update(knochen=(0.42, 0.35, 0.24), saeure=(0.30, 0.62, 0.04), graphit=(0.10, 0.10, 0.095))
QUER = Matrix.Rotation(math.radians(90), 4, 'Y')


def stachel():
    """Knochenstachel mit Laengsrippen und Widerhaken, Stahlspitze, hinten Giftkapsel (leuchtet) und drei Hornfedern"""
    drehteil([(.30, -3.9), (.46, -3.2), (.60, -1.6), (.54, .8), (.38, 2.7)], 'knochen', wo=QUER, seiten=8, zu=False)
    drehteil([(.44, 2.5), (.46, 2.9), (.30, 4.3), (0, 6.2)], 'stahl', wo=QUER, seiten=8, zu=False)                                   # Spitze
    drehteil([(.66, -2.2), (.70, -2.0), (.70, -1.5), (.64, -1.3)], 'stahl', wo=QUER, seiten=8, zu=False)
    drehteil([(0, -5.2), (.36, -5.0), (.46, -4.4), (.34, -3.7)], 'licht', wo=QUER, seiten=8, zu=False, schicht='licht')
    for i in range(3):
        W = Matrix.Rotation(math.radians(30 + 120 * i), 4, 'X')
        zug([((3.0, 0, .30), .22, .22), ((2.0, 0, .85), .16, .16), ((1.2, 0, 1.25), .03, .03)], 'knochen', seiten=5, wo=W)          # Widerhaken
        zug([((.4, 0, .52), .20, .20), ((-.6, 0, 1.0), .14, .14), ((-1.3, 0, 1.35), .03, .03)], 'knochen', seiten=5, wo=W)
        zug([((-1.4, 0, .60), .10, .06), ((-2.8, 0, .95), .50, .07), ((-4.2, 0, 1.25), .52, .06), ((-4.9, 0, 1.45), .20, .04)], 'team', seiten=6, quer=(0, 0, 1), wo=W @ Matrix.Rotation(math.radians(60), 4, 'X'))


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
