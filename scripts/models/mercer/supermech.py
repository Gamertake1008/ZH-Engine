"""Kampflaeufer von General Mercer, siehe laeufer.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fahrwerk as f  # noqa: E402
import laeufer  # noqa: E402

if __name__ == '__main__':
    f.haupt('JGMSUP', laeufer.supermech, laeufer.supermech_bewegung, dict(abstand=330, hoehe=28), mass=laeufer.MASS_SUPER)
