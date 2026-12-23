"""Der abgerissene Hauptrotor der Hornisse: fliegt beim Absturz weg.

  blender -b --factory-startup -P hornisse_rotor.py -- <Ordner> 1 0      Modell JGMHRTD
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import fahrwerk as f  # noqa: E402
import hornisse as h  # noqa: E402


def baue(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden)
    h.rotor(k.Vector((0, 0, 4)))


def bewegung():
    bilder, kanaele = h.bewegung()
    return bilder, kanaele[:1]


if __name__ == '__main__':
    f.haupt('JGMHRT', baue, bewegung, dict(abstand=300), mass=h.MASS)
