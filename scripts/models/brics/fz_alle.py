"""Verzeichnis der BRICS-Fahrzeuge: Kurzname -> (Bauplan, Wrack, Modell, Bildgroesse). Reihenfolge = Symbole"""
from fz_kit import *
import fz_pionier
try: import fz_laster
except ModuleNotFoundError: fz_laster=None
ALLE={'bau':(fz_pionier.pionier,fz_pionier.wrack,'JBVBAU',1024)}
if fz_laster: ALLE['last']=(fz_laster.laster,fz_laster.wrack,'JBVLAST',1024)
def fertig_(n,schaden=0,anim=None,bild=0,G=None): f,wr,N,g=ALLE[n]; return fertig(f,N,G or g,schaden,anim,bild,wr)
