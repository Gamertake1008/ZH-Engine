"""Vorschau: python fz_schau.py <Bild.png> <Spalten> name[@winkel[@neigung[@zoom]]][+TEIL...] ...   Umgebungsvariable G = Bildgroesse der Textur"""
import sys,os
from fz_alle import *
_v={}
def eins(n,B=620,H=470,G=None):
    q=n.split('+'); t=q[1:]; e=q[0].split('@'); m=e[0].split('!'); f=_v.get(e[0]) or fertig(m[0],G=G,brand='W' in m[1:],schaden=.85*('D' in m[1:])); _v.clear(); _v[e[0]]=f; N=netze(f,t,pose=1); w=float(e[1]) if len(e)>1 else 40; ne=float(e[2]) if len(e)>2 else 34; z=float(e[3]) if len(e)>3 else 1.
    P=np.concatenate([x[0] for x in N]); print(n,'Dreiecke',sum(len(x[3]) for x in N),'Pkt/Einheit %.1f'%f['D'],'min',P.min(0).round(1),'max',P.max(0).round(1),flush=True)
    I=form.vorschau(N,B=B*2,H=H*2,winkel=w,neig=ne,zoom=z,grund=(178,152,108)).astype(float); return I.reshape(H,2,B,2,3).mean((1,3)).astype(np.uint8)
def los(A,G=None):
    from terrainhd import write_png
    s=int(A[1]); L=[eins(n,G=G) for n in A[2:]]; L+=[np.full_like(L[0],90)]*(-len(L)%s); write_png(A[0],np.ascontiguousarray(np.concatenate([np.concatenate(L[i:i+s],1) for i in range(0,len(L),s)])))
if __name__=='__main__': los(sys.argv[1:],int(os.environ['G']) if 'G' in os.environ else None)
