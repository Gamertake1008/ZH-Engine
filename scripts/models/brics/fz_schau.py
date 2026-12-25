"""Vorschau: python fz_schau.py <Bild.png> <Spalten> name[@winkel[@neigung[@zoom[@schaden[@anim:bild[@x,y,z]]]]]][+TEIL] ...   (G=Bildgroesse, B/H als Umgebungswerte)"""
from fz_alle import *; from terrainhd import write_png
_v={}
def eins(q):
    n,*T=q.split('+'); t=(n.split('@')+['']*7)[:7]; an_,bi=t[5].split(':') if t[5] else (None,0); d=int(t[4] or 0); f=fertig_(t[0],d,anim=an_,bild=int(bi),G=int(os.environ.get('G',0)) or None); N=netze(f,T); al=np.concatenate([x[0] for x in N]); print(q,'Dreiecke',sum(len(x[3]) for x in N),'Punkte %.1f'%f['D'],'von',al.min(0).round(1),'bis',al.max(0).round(1),flush=True)
    return zeige(N,B=int(os.environ.get('B',900)),H=int(os.environ.get('H',680)),winkel=float(t[1] or 40),neig=float(t[2] or 34),zoom=float(t[3] or 1),mitte=[float(x) for x in t[6].split(',')] if t[6] else None)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    z,s,*N=sys.argv[1:]; s=int(s)
    with ProcessPoolExecutor(2) as x: L=list(x.map(eins,N))
    L+=[np.full_like(L[0],90)]*(-len(L)%s); write_png(z,np.ascontiguousarray(np.concatenate([np.concatenate(L[i:i+s],1) for i in range(0,len(L),s)])))
