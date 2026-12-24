"""Schreibt das Paket: python inf_schmiede.py <Datei.big> [Blatt.png]   (2 Prozesse, niedrige Prioritaet setzt der Aufrufer)

Art/W3D/JDI*.W3D (Haut auf dem Original-Skelett), Art/Textures/JDI*.dds und JDI*g.tga (Spielerfarbe), JDIGSPER (fliegender Speer), DonnerInfanterieSYMB.tga"""
import time; from inf_zeichen import *; from inf_aus import dds,tga,big; from terrainhd import write_png
FEUER={'NICNSC_SKL':('MUZZLE01','NICNSC_SKN'),'NICNSC_F_SKL':('MUZZLE01','NICNSC_F_SKN'),'NIMSST_SKL':('MUZZLEFX01','NIMSST_SKN'),'NIOFCR_SKL':('MUZZLE01','NIOFCR_SKN')}
BLATT='DonnerInfanterieSYMB'
heller=lambda A:np.clip(255*(A/255.)**.92*1.17,0,255)
def bau(n,G_=2048):
    with stil.fassung('D'): f=ALLED[n](); return f,fertigd(f,G_,sum(map(ord,n)))
def modell(n,f,X):
    I=np.linalg.inv(f.M); M=[]; H=[]
    for nm,(V,No,U,Fl,K),mat,tex in(('KOERPER',X[0],'stoff',n+'.tga'),('HOUSECOLOR01',X[1],'farbe',n+'g.tga')):
        assert len(V)<65536; v=np.einsum('nij,nj->ni',I[K][:,:3,:3],V)+I[K][:,:3,3]; no=np.einsum('nij,nj->ni',I[K][:,:3,:3],No); assert np.isfinite(v).all() and np.isfinite(no).all(),(n,nm)
        M.append(w.mesh(n,nm,v.tolist(),no.tolist(),(U*(1,-1)+(0,1)).tolist(),Fl,w.vertex_material(mat),texture=tex,bones=[int(k) for k in K])); H.append((0,f'{n}.{nm}'))
    if f.skl in FEUER: b,q=FEUER[f.skl]; H.append((f.nm.index(b),q+'.MUZZLEFX01'))
    H+=[(f.nm.index(b),q) for q,b in f.verweis]; H.append((f.i['BECKEN'],f'{n}.PICKBOX')); box=w.Chunk(w.BOX,struct.pack('<2I',0x10000,1)+w.name_field(f'{n}.PICKBOX',32)+b'\x08\x08\x88\0'+struct.pack('<6f',0,0,0,5,6.8,9.2))
    x=X[3].astype(float); x=np.clip(x*255/max(1,np.percentile(x,99.5)),0,255).astype(np.uint8); return {f'Art/W3D/{n}.W3D':w.write(M+[box,w.hlod(n,f.skl,H)]),f'Art/Textures/{n}.dds':dds(heller(X[2])),f'Art/Textures/{n}g.tga':tga(x)}
def geschoss():
    """fliegender Speer, laengs x, Mitte im Ursprung"""
    N='JDIGSPER'; S=speer(-5.2,1)
    for q in S: q.K=[0]*q.P.shape[0]
    with stil.fassung('D'): A,_=atlas(S,512,3)
    V,No,U,Fl,_=netzk(S); M=w.mesh(N,'KOERPER',V.tolist(),No.tolist(),(U*(1,-1)+(0,1)).tolist(),Fl,w.vertex_material('stoff'),texture=N+'.tga'); print(N,len(Fl),'Dreiecke',V.min(0).round(1),V.max(0).round(1))
    return {f'Art/W3D/{N}.W3D':w.write([w.hierarchy(N,[('ROOTTRANSFORM',-1,(0,0,0),(0,0,0,1)),('KOERPER',0,(0,0,0),(0,0,0,1))]),M,w.hlod(N,N,[(1,f'{N}.KOERPER')])]),f'Art/Textures/{N}.dds':dds(heller(A))}
def teil(n):
    f,X=bau(n); X_=(X[0],X[1],heller(X[2]),X[3]); F_={n:brust(n,f,X_)} if n in BUST else {}
    if n=='JDITOCHT': F_.update(rufen=rufen(f,X_),sprung=sprung(f,X_))
    if n=='JDIMOEN': F_['erdung']=erdung(f,X_)
    V=X[0][0]; print(n,f.skl,len(X[0][3])+len(X[1][3]),'Dreiecke',len(V),'Punkte, Dichte %.0f'%X[4],flush=True); return modell(n,f,X),F_
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    t=time.time(); P={}; B={}
    with ProcessPoolExecutor(2) as ex:
        for D,F_ in ex.map(teil,ALLED): P.update(D); B.update(F_)
    P.update(geschoss()); b=blattbild(B); P[f'Art/Textures/{BLATT}.tga']=tga(b); big(P,sys.argv[1]); print('%.0f s'%(time.time()-t))
    if len(sys.argv)>2: write_png(sys.argv[2],np.ascontiguousarray(b))
