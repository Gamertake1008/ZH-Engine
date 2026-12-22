"""python schau.py <Bild> <Spalten> [name[@anim:bild][^Winkel] ...]"""
import sys,time; from trupp import *; from terrainhd import write_png
from concurrent.futures import ProcessPoolExecutor
def eins(q,B=330,H=430):
    wi=35
    if '^' in q: q,wi=q.split('^'); wi=float(wi)
    n,_,an_=q.partition('@'); f=ALLE[n](); X=fertig(f,n,512); a,fr=(an_.split(':') if an_ else POSE[f.K.name]); return vorschau(pose(f,X,a or None,int(fr)),B=B,H=H,winkel=wi,neig=16,mitte=(0,0,7.6),zoom=.92),(n,sum(len(x[3]) for x in X[:2]),sum(len(x[0]) for x in X[:2]),round(X[4]))
if __name__=='__main__':
    t=time.time(); z,s,*N=sys.argv[1:]; s=int(s); N=N or list(NEU)
    with ProcessPoolExecutor(6) as ex: L=list(ex.map(eins,N))
    print(*[l[1] for l in L],'%.0f s'%(time.time()-t)); B=[l[0] for l in L]
    while len(B)%s: B.append(np.zeros_like(B[0]))
    write_png(z,np.ascontiguousarray(np.concatenate([np.concatenate(B[i:i+s],1) for i in range(0,len(B),s)])))
