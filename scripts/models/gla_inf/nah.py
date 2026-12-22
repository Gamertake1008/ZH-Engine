"""python nah.py <Bild> name...: Nahansicht von vorn und hinten"""
import sys; from trupp import *; from terrainhd import write_png
from concurrent.futures import ProcessPoolExecutor
def eins(n,B=560,H=760):
    q,_,an_=n.partition('@'); f=ALLE[q](); X=fertig(f,q,1024); a,fr=an_.split(':') if an_ else POSE[f.K.name]; O=pose(f,(X[0],X[1],X[2],X[3]),a,int(fr)); return np.concatenate([vorschau(O,B=B,H=H,winkel=w_,neig=22,mitte=(0,0,7.0),zoom=1.0) for w_ in(30,205)],1)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: write_png(sys.argv[1],np.ascontiguousarray(np.concatenate(list(ex.map(eins,sys.argv[2:])),0)))
