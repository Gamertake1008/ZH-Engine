"""Schreibt die chinesische Infanterie ins Spielformat: python inf_aus.py <Datei.big>  (3 Prozesse)

Je Figur Art/W3D/JCI*.W3D (Haut auf dem Skelett des Originals), Art/Textures/JCI*.dds und JCI*g.tga (Spielerfarbe); dazu JCISYMB.tga.
Muendungsfeuer und die kleine Flagge beim Besetzen holt sich das Spiel aus seinen eigenen Dateien."""
import struct,time; from inf_trupp import *; from inf_symbole import bogen
from terrainhd import down2
sys.path.insert(0,'D:/ZH-Messung/modelle-hd'); from bcenc_fast import encode
NAME={'flammenwerfer':'JCIFLAM','fahnentraeger':'JCIFAHN','tigerin':'JCITIGER','panzerknacker':'JCIKNACK','mechaniker':'JCIMECH','stahlfaust':'JCISTAHL','sturmgardist':'JCISTURM','granatschuetze':'JCIGRAN','drache':'JCIDRACH','strahlenschuetze':'JCISTRAH','uranwerfer':'JCIURAN','sonne':'JCISONNE',
 'rotgardist':'JCIROT','rotgardistf':'JCIROTF','panzerjaeger':'JCIJAEG','hacker':'JCIHACK','lotus':'JCILOTUS','offizier':'JCIOFFI','agent':'JCIAGENT'}
FEUER={'NICNSC_SKL':'NICNSC_SKN','NICNSC_F_SKL':'NICNSC_F_SKN','NIMSST_SKL':'NIMSST_SKN','NIOFCR_SKL':'NIOFCR_SKN','AIHERO_SKL':'AIHERO_SKN','AIRNGR_SKL':'AIRNGR_SKN'}
def dateiname(n): a,v=n.split('+'); return NAME[a]+(v if n in ALT and a not in('offizier','agent') else '')
def dds(bild):
    a=bild.astype(np.float32); L=[]
    while a.shape[0]>=4: L.append(np.ascontiguousarray(np.clip(np.rint(a),0,255).astype(np.uint8))); a=down2(a) if a.shape[0]>4 else a[:0]
    g=bild.shape[0]; D=[encode(np.dstack([x,np.full(x.shape[:2],255,np.uint8)]),'DXT1') for x in L]
    return b'DDS '+struct.pack('<7I44x',124,0xA1007,g,g,len(D[0]),0,len(D))+struct.pack('<2I4s5I',32,4,b'DXT1',0,0,0,0,0)+struct.pack('<5I',0x401008,0,0,0,0)+b''.join(D)
def tga(b): return struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,b.shape[1],b.shape[0],24,0)+b[::-1,:,::-1].tobytes()
def big(dateien,ziel):
    it=sorted((k.replace('/','\\').encode(),v) for k,v in dateien.items()); kopf=16+sum(9+len(k) for k,_ in it); o=kopf; h=b''
    for k,v in it: h+=struct.pack('>II',o,len(v))+k+b'\0'; o+=len(v)
    with open(ziel,'wb') as f: f.write(b'BIGF'+struct.pack('<I',o)+struct.pack('>II',len(it),kopf)+h+b''.join(v for _,v in it))
    print(ziel,len(it),'Dateien %.1f MB'%(o/1e6))
def bau(n):
    with fassung(n[-1]): f=ALLE[n](); return f,fertig(f,1024,sum(map(ord,n)))
def modell(n,fX=None):
    f,X=fX or bau(n); N=dateiname(n); I=np.linalg.inv(f.M); M=[]; H=[]
    for nm,(V,No,U,F,K),mat,tex in(('KOERPER',X[0],'stoff',N+'.tga'),('HOUSECOLOR01',X[1],'farbe',N+'g.tga')):
        assert len(V)<65536; v=np.einsum('nij,nj->ni',I[K][:,:3,:3],V)+I[K][:,:3,3]; no=np.einsum('nij,nj->ni',I[K][:,:3,:3],No); M.append(w.mesh(N,nm,v.tolist(),no.tolist(),(U*(1,-1)+(0,1)).tolist(),F,w.vertex_material(mat),texture=tex,bones=[int(k) for k in K])); H.append((0,f'{N}.{nm}'))
    if f.skl in FEUER and n.split('+')[0] not in('flammenwerfer','drache','strahlenschuetze'): b='MUZZLEFX01' if 'MUZZLEFX01' in f.nm else 'MUZZLE01'; H.append((f.nm.index(b),FEUER[f.skl]+'.MUZZLEFX01'))
    H+=[(f.nm.index(b),q) for q,b in f.verweis]; k=f.i['BECKEN']; H.append((k,f'{N}.PICKBOX'))
    box=w.Chunk(w.BOX,struct.pack('<2I',0x10000,1)+w.name_field(f'{N}.PICKBOX',32)+b'\x08\x08\x88\0'+struct.pack('<6f',0,0,0,5,6.8,9.2))
    x=X[3].astype(float); x=np.clip(x*255/max(1,np.percentile(x,99.5)),0,255).astype(np.uint8); assert len(N)<=15
    D={f'Art/W3D/{N}.W3D':w.write(M+[box,w.hlod(N,f.skl,H)]),f'Art/Textures/{N}.dds':dds(np.clip(255*(X[2]/255.)**.92*1.17,0,255)),f'Art/Textures/{N}g.tga':tga(x)}
    return D
def geschosse():
    """Granate, Urangranate und die kleine Atomladung des Doktors, je ein starres Modell"""
    K=dict(ring=((.40,.48,(26,26,26)),(.48,.56,(244,196,30)),(.88,1.,(214,34,24)))); P={}
    G={'JCIGGRAN':[dreh((-.55,0,0),(1,0,0),[(0,.05),(.01,.24),(.45,.26),(.50,.30),(.8,.30),(1.1,.16),(1.15,.04)],'lack',12,farbe=(96,110,62),ring=((.40,.50,GOLD),(.72,.80,ROT)))],
       'JCIGURAN':[dreh((-.9,0,0),(1,0,0),[(0,.05),(.01,.34),(.3,.38),(1.1,.44),(1.6,.30),(1.8,.05)],'lack',14,farbe=(226,228,220),**K)]+block((-.75,0,0),(.4,1.1,.08),'lack',.03,farbe=(244,196,30))+block((-.75,0,0),(.4,.08,1.1),'lack',.03,farbe=(244,196,30)),
       'JCIGSONN':[dreh((-1.65,0,0),(1,0,0),[(0,.05),(.01,.40),(.5,.42),(.9,.95),(1.7,1.12),(2.5,.98),(3.1,.52),(3.35,.05)],'lack',18,farbe=(236,238,228),**K)]+[scheibe((.05,v*1.13,0),(0,v,0),.55,'strahlen',16) for v in(1,-1)]+block((-1.3,0,0),(.6,2.4,.12),'lack',.04,farbe=(244,196,30))+block((-1.3,0,0),(.6,.12,2.4),'lack',.04,farbe=(244,196,30))}
    for i,(N,S) in enumerate(G.items()):
        for q in S: q.K=[0]*q.P.shape[0]
        A,_=atlas(S,128 if i<2 else 256,i+1); V,No,U,F_,_=netzk(S); p=[('ROOTTRANSFORM',-1,(0,0,0),(0,0,0,1)),('KOERPER',0,(0,0,0),(0,0,0,1))]
        M=w.mesh(N,'KOERPER',V.tolist(),No.tolist(),(U*(1,-1)+(0,1)).tolist(),F_,w.vertex_material('stoff'),texture=N+'.tga')
        P[f'Art/W3D/{N}.W3D']=w.write([w.hierarchy(N,p),M,w.hlod(N,N,[(1,f'{N}.KOERPER')])]); P[f'Art/Textures/{N}.dds']=dds(np.clip(255*(A/255.)**.92*1.17,0,255))
    return P
def teil(n):
    from inf_symbole import feld,REIHE
    fX=bau(n); return modell(n,fX),(feld(n,*fX) if n in REIHE else None)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    from inf_symbole import REIHE
    t=time.time(); P={}; B={}
    with ProcessPoolExecutor(3) as ex:
        for n,(D,b) in zip(ALLE,ex.map(teil,ALLE)): P.update(D); B[n]=b
    P.update(geschosse()); P['Art/Textures/JCISYMB.tga']=tga(bogen(B)); big(P,sys.argv[1]); print('%.0f s'%(time.time()-t))
