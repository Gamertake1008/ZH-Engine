"""python zeige.py <Bau> [Aufruestung 0/1]: Vorschau aller vier Fassungen nach D:/ZH-Messung/gla-bauten/<Bau>.png"""
import sys; from bauten import *; from terrainhd import write_png
def f(q):
    n,art,auf=q; a,b,A_,B_,D,K,O=fertig(n,art); N=[(*netz(a),A_,(1,1,1)),(*netz(b),B_,(.95,.85,.05))]
    if auf:
        for w_ in dict(grund='T' if n in('stinger','tunnel') else 'F',gift='G',tarn='T',bombe='B')[art] if auf==1 else 'P': z=zusatz(n,art,w_); X,_=atlas(z,1024,5,rand=2); N.append((*netz(z),X,(1,1,1)))
    return vorschau(N,B=900,H=620,winkel=35,neig=36,zoom=1.0),sum(len(x[3]) for x in N),round(D,1)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    n=sys.argv[1]; A=('grund','gift','tarn','bombe')
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(f,[(n,a,int(sys.argv[2]) if len(sys.argv)>2 else 0) for a in A]))
    print(n,[r[1:] for r in R]); B=[r[0] for r in R]; write_png(f'D:/ZH-Messung/gla-bauten/{n}{("_auf","_panzer")[int(sys.argv[2])-1] if len(sys.argv)>2 else ""}.png',np.ascontiguousarray(np.concatenate([np.concatenate(B[:2],1),np.concatenate(B[2:],1)])))
