"""Legt die Teilpakete zu SchrottInfanterie.big zusammen:  python inf_zusammen.py <Ziel.big> <Symbolordner> <Teil.big> ...
Teile: inf_packen.py, inf_neu_aus.py, mech_aus.py modelle. Das zweite Symbolblatt SchrottInfanterie2SYMB.tga entsteht aus sym_<Name>.png; Reihenfolge wie in schrottbaron.py."""
import sys,struct,os
from inf_leute import *   # Pfade und numpy
sys.path.append('D:/ZH-Messung/modelle-hd'); from inf_aus import tga,big
import pngtga
def png(p): b,h,Z=pngtga.read_png(open(p,'rb').read()); return np.array(Z,np.uint8).reshape(h,b,-1)[...,:3]
NAMEN=('Werfer','Sprengmeister','Falle','Roboter','Hunde','Zerlegen','Kaufen','Verkaufen')
def lies(p):
    b=open(p,'rb').read(); n=struct.unpack('>I',b[8:12])[0]; q=16; D={}
    for _ in range(n): o,l=struct.unpack('>II',b[q:q+8]); e=b.index(b'\0',q+8); D[b[q+8:e].decode('latin-1').replace('\\','/')]=b[o:o+l]; q=e+1
    return D
if __name__=='__main__':
    ziel,ordner,*teile=sys.argv[1:]; P={}
    for t in teile:
        for k,v in lies(t).items(): assert P.get(k,v)==v,('doppelt',k,t); P[k]=v
    I=np.zeros((256,2048,3),np.uint8)
    for i,n in enumerate(NAMEN): I[:204,i*256:i*256+256]=png(os.path.join(ordner,f'sym_{n}.png'))
    P['Art/Textures/SchrottInfanterie2SYMB.tga']=tga(I); big(P,ziel); print(len(P),'Dateien',os.path.getsize(ziel))
