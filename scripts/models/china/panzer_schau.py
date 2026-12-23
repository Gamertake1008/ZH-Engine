"""Vorschau: python panzer_schau.py <Bild.png> <Spalten> name[@winkel] ...  (ohne Namen: alle)"""
import sys; from panzer import *; from terrainhd import write_png
def eins(q):
    n,w,B,H=q; f=fertig(n); N=netze(f); print(n,'Dreiecke',sum(len(x[3]) for x in N),'Punkte je Einheit %.1f'%f[6],'Masse',np.round(np.ptp(np.concatenate([x[0] for x in N]),0),1),flush=True); return vorschau(N,B=B,H=H,winkel=w,neig=30)
def los(A,B=560,H=420,proz=3):
    from concurrent.futures import ProcessPoolExecutor
    z,s,*N=A; s=int(s); N=[(n.split('@')[0],float(n.split('@')[1]) if '@' in n else 40,B,H) for n in (N or ALLE)]
    with ProcessPoolExecutor(proz) as x: L=list(x.map(eins,N))
    L+=[np.full_like(L[0],90)]*(-len(L)%s); write_png(z,np.ascontiguousarray(np.concatenate([np.concatenate(L[i:i+s],1) for i in range(0,len(L),s)])))
if __name__=='__main__': los(sys.argv[1:])
