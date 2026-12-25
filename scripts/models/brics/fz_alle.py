"""Verzeichnis der BRICS-Fahrzeuge: Kurzname -> (Bauplan, Wrack, Modell, Bildgroesse). Reihenfolge = Symbole"""
from fz_kit import *
import fz_pionier
try: import fz_laster
except ModuleNotFoundError: fz_laster=None
ALLE={'bau':(fz_pionier.pionier,fz_pionier.wrack,'JBVBAU',1024)}
if fz_laster: ALLE['last']=(fz_laster.laster,fz_laster.wrack,'JBVLAST',1024)
import importlib      # Etappe 2: Kampffahrzeuge
for _n,_m,_f,_N in(('panz','fz_panzer','panzer','JBVPANZ'),('spz','fz_spz','spz','JBVSPZ'),('flak','fz_flak','flak','JBVFLAK'),('spaeh','fz_spaeh','spaeh','JBVSPAEH')):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),_m+'.py')): _q=importlib.import_module(_m); ALLE[_n]=(getattr(_q,_f),_q.wrack,_N,1024)
FEUER={'panz':(6.5,1.5),'spz':(3.4,.75),'flak':(3.0,.65),'spaeh':(2.0,.45)}      # Muendungsfeuer: Laenge, halbe Breite
def fertig_(n,schaden=0,anim=None,bild=0,G=None): f,wr,N,g=ALLE[n]; return fertig(f,N,G or g,schaden,anim,bild,wr)
