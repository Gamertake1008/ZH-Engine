"""python bau_schau.py <Bild.png> <Bau>[@Winkel[/Neigung[/Zoom[/z]]]] ... : schnelle Vorschau"""
import sys,time; sys.dont_write_bytecode=True
from bau_haus import *; from bau_aus import zeig
if __name__=='__main__':
    z,*L=sys.argv[1:]; I=[]
    for l in L:
        t=time.time(); n,_,r=l.partition('@'); r=[float(q) for q in r.split('/')] if r else []; w_,ne,zo,mz=(r+[-38,40,1.,None][len(r):]); print(n,end=' '); B=BAU[n](); I.append(zeig(B,2048 if n not in('MAST','BLITZ','WTURM') else 1024,w_,ne,zo,mitte=None if mz is None else (0,0,mz))); print('%.0f s'%(time.time()-t),flush=True)
    write_png(z,np.ascontiguousarray(np.concatenate(I)))
