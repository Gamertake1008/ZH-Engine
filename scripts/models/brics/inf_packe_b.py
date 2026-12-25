"""Schreibt BricsInfanterie.big: python inf_packe_b.py <Ziel.big> <Zwischenordner> [Name ...|zusammen]
Ohne Namen alles; mit Namen nur diese Modelle in den Zwischenordner, 'zusammen' packt. Je Figur Art/W3D/JBI*.W3D (Haut auf dem Originalskelett),
Art/Textures/JBI*.dds und JBI*g.tga (Spielerfarbe). Muendungsfeuer holt sich das Spiel aus den Originaldateien."""
import struct,pickle; from inf_knopf_b import *
sys.path.append('D:/ZH-Messung/modelle-hd'); from inf_aus import dds,tga,big
FEUER_B={'AIRNGR_SKL':('MUZZLE01','AIRNGR_SKN'),'AIRNGR_F_SKL':('MUZZLE01','AIRNGR_F_SKN'),'NITHNT_SKL':('MUZZLEFX01','NITHNT_SKN'),'NICNSC_SKL':('MUZZLE01','NICNSC_SKN'),'NICNSC_F_SKL':('MUZZLE01','NICNSC_F_SKN')}
def modell_(N,f,X):
    I=np.linalg.inv(f.M); M=[]; H=[]; t_=0; assert len(N)<=12
    for n,kn,(V,No,U,F,K),team in X['netze']:
        if team: t_+=1
        nm=f'HOUSECOLOR{t_:02d}' if team else n or 'KOERPER'; assert len(V)<65536 and all(np.isfinite(q).all() for q in(V,No,U)),nm
        v=np.einsum('nij,nj->ni',I[K][:,:3,:3],V)+I[K][:,:3,3]; no=np.einsum('nij,nj->ni',I[K][:,:3,:3],No)
        M.append(w.mesh(N,nm,v.tolist(),no.tolist(),(U*(1,-1)+(0,1)).tolist(),F,w.vertex_material('farbe' if team else 'stoff'),texture=N+('g.tga' if team else '.tga'),**({} if kn else dict(bones=[int(k) for k in K])))); H.append((f.nm.index(kn) if kn else 0,f'{N}.{nm}'))
    if f.skl in FEUER_B: b,q=FEUER_B[f.skl]; H.append((f.nm.index(b),q+'.MUZZLEFX01'))
    H.append((f.i['BECKEN'],f'{N}.PICKBOX')); box=w.Chunk(w.BOX,struct.pack('<2I',0x10000,1)+w.name_field(f'{N}.PICKBOX',32)+b'\x08\x08\x88\0'+struct.pack('<6f',0,0,0,5,6.8,9.2))
    x=X['teambild'].astype(float); x=np.clip(x*255/max(1,np.percentile(x,99.5)),0,255).astype(np.uint8); return {f'Art/W3D/{N}.W3D':w.write(M+[box,w.hlod(N,f.skl,H)]),f'Art/Textures/{N}.dds':dds(ton_(X['bild'])),f'Art/Textures/{N}g.tga':tga(x)}
if __name__=='__main__':
    t=time.time(); ziel,ord_,*nur=sys.argv[1:]; os.makedirs(ord_,exist_ok=True)
    for n in [q for q in nur if q!='zusammen'] or (list(TRUPP)+['MINENFELD'] if not nur else []):
        if n=='MINENFELD': D={},feld_(n)
        else: f=TRUPP[n](); X=fertig_(f,1024,sum(map(ord,n))); D=modell_(n,f,X),feld_(n,f,X) if n in FELD else None; print(n,f.skl,X['dreiecke'],'Dreiecke, Dichte %.0f, %.0f s'%(X['dichte'],time.time()-t),flush=True)
        pickle.dump(D,open(os.path.join(ord_,n+'.teil'),'wb'))
    if not nur or 'zusammen' in nur:
        P={}; B={}
        for n in list(TRUPP)+['MINENFELD']:
            D,b=pickle.load(open(os.path.join(ord_,n+'.teil'),'rb')); P.update(D)
            if b is not None: B[n]=b
        S=blatt_(B); P['Art/Textures/BricsInfanterieSYMB.tga']=tga(S); big(P,ziel); write_png('D:/ZH-Messung/general/bilder/BricsInfanterie_symbole.png',np.ascontiguousarray(S[:204,:1280]))
