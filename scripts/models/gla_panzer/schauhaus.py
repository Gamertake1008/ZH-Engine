import sys; from teile import *; import aus,zeigeplatz; from terrainhd import write_png
def f(n):
    a,b,A,B,D,K=zeigeplatz.fertig(n,1024); N=[(*netz(a),A,(1,1,1)),(*netz(b),B,(.95,.85,.05))]; write_png(f'haus_{n}.png',np.ascontiguousarray(np.concatenate([vorschau(N,B=1000,H=620,winkel=35,neig=38),vorschau(N,B=1000,H=620,winkel=8,neig=18)]))); return n,sum(len(x[3]) for x in N),round(D,1)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: [print(*r) for r in ex.map(f,('grund','gift','tarn','bombe'))]
