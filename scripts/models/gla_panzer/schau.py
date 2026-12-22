"""python schau.py <Name>...: Vorschau aus vier Richtungen -> <Name>.png"""
import sys; from panzer import *; from terrainhd import write_png
_v=form.vorschau
def eins(n):
    X=fertig(n,G=1024); q=netze(X); 
    if len(q)>2: q[2]=(q[2][0],q[2][1],q[2][2]%1.0 if 0 else q[2][2],*q[2][3:])
    v=[bild(q,w_,g) for w_,g in((35,32),(215,40),(90,10),(0,12))]; write_png(n+'.png',np.ascontiguousarray(np.concatenate([np.concatenate(v[:2],1),np.concatenate(v[2:],1)]))); return n,sum(len(x[3]) for x in q),len(X[0]),np.concatenate([x[0] for x in q]).min(0).round(1),np.concatenate([x[0] for x in q]).max(0).round(1)
def bild(q,w_,g,B=700,H=460):     # Kette: Texturkoordinaten kacheln, darum je Dreieck in den Bereich 0..1 schieben
    Q=[]
    for V,N,T,F,tex,fa in q:
        if len(V) and (np.min(T)<-.01 or np.max(T)>1.01):
            V2,N2,T2,F2=[],[],[],[]
            for t in F:
                t=list(t); u=T[t].copy(); u[:,0]-=np.floor(u[:,0].min()); m=max(1,math.ceil(u[:,0].max())); u[:,0]/=m; F2.append((len(V2),len(V2)+1,len(V2)+2)); V2+=list(V[t]); N2+=list(N[t]); T2+=list(u)
            V,N,T,F=c(V2),c(N2),c(T2),F2
        Q.append((V,N,T,F,tex,fa))
    return vorschau(Q,B,H,w_,g)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(eins,sys.argv[1:]): print(*r,flush=True)
