"""Verzeichnis der BRICS-Flieger: Kurzname -> (Bauplan, Wrack, Modell, Bildgroesse). Reihenfolge = Symbole"""
from fz_luft import *
import fz_jaeger
try: import fz_heli
except ModuleNotFoundError: fz_heli=None
ALLE={'jaeg':(fz_jaeger.jaeger,fz_jaeger.wrack,'JBFJAEG',1024)}
if fz_heli: ALLE['heli']=(fz_heli.heli,fz_heli.wrack,'JBFHELI',1024)
def fertig_(n,schaden=0,anim=None,bild=0,G=None): f,wr,N,g=ALLE[n]; return fertig(f,N,G or g,schaden,anim,bild,wr)
def bild_netze(X,fahrt=0):
    """Vorschau-Netze samt Rotorscheiben (fahrt=1: auch Nachbrenner)"""
    N=netze(X)
    for k,v in X['K'].items():
        if k.startswith('PROPS'): V,No,U,F=scheibennetz(fz_heli.RR,1.6,o=0. if k[-1]=='1' else pi/3); V=c(V)+c(v[1],float); F=F+[t[::-1] for t in F]; N.append((V,c(No),c(U),F,scheibenbild(256,3,1 if k[-1]=='1' else -1),(1,1,1),0))
    return N
