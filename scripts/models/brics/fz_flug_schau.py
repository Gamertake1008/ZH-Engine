"""Vorschau: python fz_flug_schau.py <Bild.png> <Spalten> name[@winkel[@neigung[@zoom[@schaden]]]] ...  (B, H, G als Umgebungswerte)"""
from fz_flug_alle import *; from terrainhd import write_png
def eins(q):
    t=(q.split('@')+['']*5)[:5]; f=fertig_(t[0],int(t[4] or 0),G=int(os.environ.get('G',0)) or None); N=bild_netze(f); al=np.concatenate([x[0] for x in N]); print(q,'Dreiecke',sum(len(x[3]) for x in N),'Punkte %.1f'%f['D'],'von',al.min(0).round(1),'bis',al.max(0).round(1),flush=True)
    return zeige(N,B=int(os.environ.get('B',900)),H=int(os.environ.get('H',680)),winkel=float(t[1] or 40),neig=float(t[2] or 34),zoom=float(t[3] or 1),rahmen=np.concatenate([x[0] for x in N if x[4].shape[2]==3]))
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    z,s,*N=sys.argv[1:]; s=int(s)
    with ProcessPoolExecutor(2) as x: L=list(x.map(eins,N))
    L+=[np.full_like(L[0],90)]*(-len(L)%s); write_png(z,np.ascontiguousarray(np.concatenate([np.concatenate(L[i:i+s],1) for i in range(0,len(L),s)])))
