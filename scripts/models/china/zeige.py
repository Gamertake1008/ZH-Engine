"""python zeige.py <Bild.png> <Spalten> name+C name+P ...: Vorschau der Flugzeuge und anderer Modelle ohne Knochendrehung"""
import sys; from stil import *; from terrainhd import write_png
from luft import fertig
def eins(q):
    n,w=q; a,b,A_,B,D,K=fertig(n); print(n,'Dreiecke',sum(len(netz(x)[3]) for x in(a,b)),'Punkte %.0f'%D,flush=True); return vorschau([(*netz(a),np.clip(255*(A_/255.)**.92*1.17,0,255),(1,1,1)),(*netz(b),B,(.95,.85,.05))],B=560,H=400,winkel=w,neig=32)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    z,s,*N=sys.argv[1:]; s=int(s); N=[(n.split('@')[0],float(n.split('@')[1]) if '@' in n else 40) for n in N]
    with ProcessPoolExecutor(5) as x: L=list(x.map(eins,N))
    L+=[np.full_like(L[0],90)]*(-len(L)%s); write_png(z,np.ascontiguousarray(np.concatenate([np.concatenate(L[i:i+s],1) for i in range(0,len(L),s)])))
