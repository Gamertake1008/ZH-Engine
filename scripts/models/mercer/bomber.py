"""Kampfflugzeug von General Mercer, siehe jets.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fahrwerk as f  # noqa: E402
import jets  # noqa: E402

if __name__ == '__main__':
    f.haupt('JGMBOM', jets.bomber, None, dict(abstand=300, hoehe=20, winkel=40, neig=34), mass=jets.MASS)
