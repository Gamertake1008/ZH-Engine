"""Aufbau des Laser-Fahrzeugs, siehe laserfahrzeug.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fahrwerk as f  # noqa: E402
import laserfahrzeug  # noqa: E402

if __name__ == '__main__':
    f.haupt('JGMLAT', laserfahrzeug.baue_turm, None, dict(abstand=100, hoehe=9))
