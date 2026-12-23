"""Railgun-Turm von General Mercer, siehe tuerme.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import tuerme  # noqa: E402

if __name__ == '__main__':
    k.haupt('JGMRAG', tuerme.railgun, None, dict(abstand=74, winkel=-30, neig=30, hoehe=9))
