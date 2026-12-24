"""Schreibt SchrottInfanterie.big: python inf_packen.py <Datei.big> [Name ...]   (ein Prozess, etwa eine Minute; Teile einzeln baubar)
Je Figur Art/W3D/JSI*.W3D (Haut auf dem Originalskelett), Art/Textures/JSI*.dds und JSI*g.tga (Spielerfarbe); Geschosse JSGHARP, JSGNIET;
Symbole SchrottInfanterieSYMB.tga. Muendungsfeuer und Flagge holt sich das Spiel aus seinen eigenen Dateien."""
import struct,time,sys; from inf_leute import *; import inf_symbol
sys.path.append('D:/ZH-Messung/modelle-hd'); from inf_aus import dds,tga,big
FEUER={'UIRGRD_SKL':'UIRGRD_SKN','UIRGRD_F_SKL':'UIRGRD_F_SKN','UITUNF_SKL':'UITUNF_SKN','UIHERO_SKL':'UIHERO_SKN'}
def modell(N,f,X):
    I=np.linalg.inv(f.M); T='JSIPLUEN' if N=='JSIPLUENF' else N; M=[]; H=[]
    for nm,(V,No,U,F,K),mat,tex in(('KOERPER',X[0],'stoff',T+'.tga'),('HOUSECOLOR01',X[1],'farbe',T+'g.tga'),*[(n,z,'stoff',T+'.tga') for n,z in f.zusatz.items()]):
        assert len(V)<65536 and np.isfinite(V).all() and np.isfinite(No).all() and np.isfinite(U).all(),N
        v=np.einsum('nij,nj->ni',I[K][:,:3,:3],V)+I[K][:,:3,3]; no=np.einsum('nij,nj->ni',I[K][:,:3,:3],No); M.append(w.mesh(N,nm,v.tolist(),no.tolist(),(U*(1,-1)+(0,1)).tolist(),F,w.vertex_material(mat),texture=tex,bones=[int(k) for k in K])); H.append((0,f'{N}.{nm}'))
    if f.skl in FEUER: H.append((f.nm.index('MUZZLEFX01'),FEUER[f.skl]+'.MUZZLEFX01'))
    H+=[(f.nm.index(b),q) for q,b in f.verweis]; H.append((f.i['BECKEN'],f'{N}.PICKBOX'))
    box=w.Chunk(w.BOX,struct.pack('<2I',0x10000,1)+w.name_field(f'{N}.PICKBOX',32)+b'\x08\x08\x88\0'+struct.pack('<6f',0,0,0,5,6.8,9.2)); D={f'Art/W3D/{N}.W3D':w.write(M+[box,w.hlod(N,f.skl,H)])}
    if T==N: x=X[3].astype(float); x=np.clip(x*255/max(1,np.percentile(x,99.5)),0,255).astype(np.uint8); D.update({f'Art/Textures/{T}.dds':dds(ton(X[2])),f'Art/Textures/{T}g.tga':tga(x)})
    return D
def geschosse():
    """Harpune und gluehende Niete im Flug, starr, Spitze +x"""
    P={}; H=[q for q in bewege(harpune(0),(0,0,-.36))]
    for q in H: q.stil='blech' if q.stil=='team' else q.stil; q.k.setdefault('farbe',(150,60,40))
    N_=[dreh((-.55,0,0),(1,0,0),[(0,.02),(.03,.20),(.12,.32),(.24,.34),(.25,.17),(1.0,.17)],'stahl',10,farbe=(190,170,140)),dreh((.45,0,0),(1,0,0),[(0,.17),(.15,.14),(.38,.01)],'glut',9,farbe=(255,150,50))]
    for i,(N,S) in enumerate({'JSGHARP':H,'JSGNIET':N_}.items()):
        malen.AKT=None
        for q in S: q.K=[0]*q.P.shape[0]; q.frei=False
        A,_=atlas(S,256 if not i else 128,i+1); V,No,U,F,_=netzk(S); p=[('ROOTTRANSFORM',-1,(0,0,0),(0,0,0,1)),('KOERPER',0,(0,0,0),(0,0,0,1))]; P[f'Art/W3D/{N}.W3D']=w.write([w.hierarchy(N,p),w.mesh(N,'KOERPER',V.tolist(),No.tolist(),(U*(1,-1)+(0,1)).tolist(),F,w.vertex_material('stoff'),texture=N+'.tga'),w.hlod(N,N,[(1,f'{N}.KOERPER')])]); P[f'Art/Textures/{N}.dds']=dds(ton(A)); print(N,len(F),'Dreiecke',V.min(0).round(1),V.max(0).round(1))
    return P
if __name__=='__main__':
    t=time.time(); P={}; B={}; nur=sys.argv[2:]
    for N in nur or ALLE:
        f=ALLE[N](); X=fertig(f,1024,sum(map(ord,N[:8]))); P.update(modell(N,f,X)); print(N,f.skl,'Dreiecke',len(X[0][3]),'+',len(X[1][3]),{n:len(z[3]) for n,z in f.zusatz.items()},'%.0f s'%(time.time()-t),flush=True)
        if N in inf_symbol.REIHE: B[N]=inf_symbol.feld(N,(f,X))
    P.update(geschosse())
    for n in inf_symbol.REIHE: B[n]=B[n] if n in B else inf_symbol.feld(n)
    S=inf_symbol.blatt(B); P['Art/Textures/SchrottInfanterieSYMB.tga']=tga(S); big(P,sys.argv[1]); from terrainhd import write_png; write_png('D:/ZH-Messung/general/bilder/SchrottInfanterie_symbole.png',np.ascontiguousarray(S[:204,:1536])); print('%.0f s'%(time.time()-t))
