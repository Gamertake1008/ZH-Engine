"""Vorschau: python fz_schau.py <Bild.png> <Spalten> name[@winkel[@neigung[@anim:bild[@zoom[@schaden]]]]] ..."""
from fz_alle import *; from terrainhd import write_png
def eins(q,B=760,H=560):
    t=(q.split('@')+['']*5)[:6]; n=t[0]; an_,bi=(t[3].split(':') if t[3] else (None,0)); f=fertig(n,int(t[5] or 0),anim=an_,bild=int(bi)); N=netze(f); al=np.concatenate([x[0] for x in N]); print(n,'Dreiecke',sum(len(x[3]) for x in N),'Punkte %.1f'%f['D'],'von',np.round(al.min(0),1),'bis',np.round(al.max(0),1),flush=True); fl=n in FLUG or n in GESCHOSS
    return zeige(N,B=B,H=H,winkel=float(t[1] or 40),neig=float(t[2] or 38),zoom=float(t[4] or 1),boden=None if fl else 0.,grund=(112,124,140) if fl else (122,116,92))
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    z,s,*N=sys.argv[1:]; s=int(s)
    with ProcessPoolExecutor(2) as x: L=list(x.map(eins,N))
    L+=[np.full_like(L[0],90)]*(-len(L)%s); write_png(z,np.ascontiguousarray(np.concatenate([np.concatenate(L[i:i+s],1) for i in range(0,len(L),s)])))
