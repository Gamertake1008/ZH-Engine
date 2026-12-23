"""Schreibt die Fahrzeuge des Schrottbarons: python fz_aus.py <Ordner fuer Zwischenstaende> [name ...] ; danach python fz_aus.py <Ordner> big <Ziel.big>
Je Fahrzeug heil, _D (beschaedigt), _W (ausgebranntes Wrack). Zwischenstaende als einzelne Dateien, damit sich Teile einzeln bauen lassen."""
import struct,time
from fz_alle import *
w=form.w; sys.path.insert(0,'D:/ZH-Messung/modelle-hd')
from bcenc_fast import encode; from terrainhd import down2,write_png
SYMBOLE=[*ALLE,'PLATTEN','RAMME',*WAFFEN]; F=(256,204)
def dds(b):
    a=b.astype(np.float32); L=[]
    while a.shape[0]>=4: L.append(np.ascontiguousarray(np.clip(np.rint(a),0,255).astype(np.uint8))); a=down2(a) if a.shape[0]>4 else a[:0]
    D=[encode(np.dstack([x,np.full(x.shape[:2],255,np.uint8)]),'DXT1') for x in L]; g=b.shape[0]
    return b'DDS '+struct.pack('<7I44x',124,0xA1007,g,g,len(D[0]),0,len(D))+struct.pack('<2I4s5I',32,4,b'DXT1',0,0,0,0,0)+struct.pack('<5I',0x401008,0,0,0,0)+b''.join(D)
def tga(b): return struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,b.shape[1],b.shape[0],24,0)+b[::-1,:,::-1].tobytes()
def big(P,ziel):
    it=sorted((k.replace('/','\\').encode(),v) for k,v in P.items()); kopf=16+sum(9+len(k) for k,_ in it); o=kopf; h=b''
    for k,v in it: h+=struct.pack('>II',o,len(v))+k+b'\0'; o+=len(v)
    open(ziel,'wb').write(b'BIGF'+struct.pack('<I',o)+struct.pack('>II',len(it),kopf)+h+b''.join(v for _,v in it)); print(ziel,len(it),'Dateien',o)
def baum(K):
    piv=[('ROOTTRANSFORM',-1,(0,0,0),(0,0,0,1))]; ix={None:0}; lage={None:c((0,0,0.))}
    for k,(e,o) in K.items(): o=c(o,float); piv.append((k,ix[e],tuple(float(q) for q in o-lage[e]),(0,0,0,1))); ix[k]=len(piv)-1; lage[k]=o
    return piv,ix,lage
def kettenstoff(): m=w.vertex_material('kette',attrs=0x00040000); m.children.append(w.Chunk(w.VERTEX_MAPPER_ARGS0,b'UPerSec=0.0\r\n\0')); return m
def modell(n,art=''):
    """art: '' heil, 'D' beschaedigt, 'W' Wrack"""
    X=fertig(n,schaden=.85*(art=='D'),brand=art=='W',G=(1024 if n=='magn' else 512) if art=='W' else None); N0=X['modell']; N=N0+('_'+art if art else ''); piv,ix,lage=baum(X['K']); M,H=[],[]
    def dazu(nm,kn_,S,mat,tex,schatten=True,um=True):
        V,No,U,Fl=netz(S); U=U*(1,-1)+(0,1) if um else U; V=V-lage[kn_]; assert len(V)<65536 and np.isfinite(V).all() and np.isfinite(No).all() and np.isfinite(U).all(),(n,nm)
        M.append(w.mesh(N,nm,V.tolist(),No.tolist(),U.tolist(),Fl,mat,texture=tex,**(dict(attrs=w.MESH_FLAG_CAST_SHADOW) if schatten else {}))); H.append((ix[kn_],f'{N}.{nm}'))
    for k in dict.fromkeys(s.knochen for s in X['a']): dazu(k,k,[s for s in X['a'] if s.knochen==k],w.vertex_material('blech'),N+'.tga')
    for i,k in enumerate(dict.fromkeys(s.knochen for s in X['te'])): dazu(f'HOUSECOLOR{i+1:02}',k,[s for s in X['te'] if s.knochen==k],w.vertex_material('farbe'),N0+'g.tga',False)
    for k in dict.fromkeys(s.knochen for s in X['ke']): dazu(k,'CHASSIS',[s for s in X['ke'] if s.knochen==k],kettenstoff(),'JSVKETTE.tga',False,False)
    e='_D' if art=='D' else ''
    for m,S in X['teile'].items(): dazu(m,m,S,w.vertex_material('teil'),('JSVANB'+e if m[:-2] in WAFFEN else N0+'P'+e)+'.tga')
    P={f'Art/W3D/{N}.W3D':w.write([w.hierarchy(N,piv)]+M+[w.hlod(N,N,H)]),f'Art/Textures/{N}.dds':dds(X['A'])}
    if X.get('P') is not None: P[f'Art/Textures/{N0}P{e}.dds']=dds(X['P'])
    if X['te'] and not art: x=X['B'].astype(float); P[f'Art/Textures/{N0}g.tga']=tga(np.clip(x*250/max(1,np.percentile(x,99)),0,255).astype(np.uint8))
    if n=='birne' and art!='W': A=N+('A' if art else '_A'); P[f'Art/W3D/{A}.W3D']=w.write([w.animation(A,N,41,30,[(ix[k],w.ANIM_CHANNEL_Q,[tuple(float(z) for z in q) for q in Q]) for k,Q in schwung(X['K']).items()])])
    print(N,'Dreiecke',sum(len(s.dreiecke()) for s in X['a']+X['te']+X['ke']),'Teile',{m:sum(len(s.dreiecke()) for s in S) for m,S in X['teile'].items()},flush=True); return P
# ---------------------------------------------------------------- Symbole
def grund(b,h,seed):
    """Abendhimmel ueber dem Schrottplatz: Staub, Sonne, Halden mit Kraenen, Zaun"""
    r=np.random.default_rng(seed); y,x=np.mgrid[0:1:h*1j,0:1:b*1j]; p=np.stack([x*4+seed*3.1,y*9,x*0+seed],-1); I=(c((104,62,44.))*(1-y[...,None])+c((250,186,96.))*y[...,None])*(.80+.4*r3(p,1.1,1,4)[...,None]); sx=.18+.62*((seed*37)%100)/100; d=np.hypot((x-sx)*b/h,y-.50); I+=c((255,206,120.))*(.55*np.exp(-(d/.22)**2))[...,None]; I[d<.085]=c((255,236,180)); q=x[0]
    for t,f,am,k in((.60,.72,.10,5),(.72,.48,.13,3)):
        H=t-am*r3(np.stack([q*k*2+seed*5,q*0+t*9,q*0],-1),1.,2,2)-.03*(r3(np.stack([q*60,q*0+seed,q*0+t],-1),1.,3,1)>.6); 
        for _ in range(2): m=r.uniform(.05,.95); H=np.where(np.abs(q-m)<.006,H-.20,H); H=np.where((q>m-.04)&(q<m+.14)&(np.abs(q-m)>.0),np.minimum(H,H),H); a=(y>t-am-.19+.0)&(y<t-am-.175)&(x>m-.05)&(x<m+.15); I[a]=I[a]*.2+c((92,52,34))*f*.8
        M=y>H[None]; I[M]=I[M]*.12+(c((132,76,46))*f*(.7+.6*r3(np.stack([x*30,y*30,x*0+seed],-1),1.,4,3)[...,None]))[M]
    M=y>.80; I[M]=(c((196,146,86))*(.62+.55*r3(np.stack([x*14,y*40,x*0+seed+7],-1),1.,5,3)[...,None]))[M]; return I
def symbol(i):
    n=SYMBOLE[i]; s=3; G=(255,0,255); k=dict(winkel=40,neig=22,zoom=1.10)
    if n in ALLE:
        N=netze(fertig(n,G=1024),pose=1); k.update(dict(birne=dict(winkel=52,zoom=1.06),magn=dict(winkel=48,neig=20,zoom=1.06),bus=dict(winkel=46),flak=dict(winkel=48),orgel=dict(winkel=44)).get(n,{}))
    elif n in WAFFEN:
        B,T=waffen(1024); S=WAFFEN[n]()
        for a,t in zip(S,T[n+'01']): a.T=t
        N=[(*netz(S),B,(1,1,1))]; k=dict(winkel=48,neig=24,zoom=.98)
    else:
        X=fertig('flick',G=1024); a=[(q[0],q[1],q[2],q[3],q[4],tuple(z*.34+.02 for z in q[5])) for q in netze(X)]; N=a+netze(X,[n])[len(a)-(1 if X['ke'] else 0):-1 if X['ke'] else None]; k.update(winkel=50 if n=='RAMME' else 44,neig=26)
    V=form.vorschau(N,B=F[0]*s,H=F[1]*s,grund=G,**k).astype(float); m=(V==c(G)).all(2); V=V*1.12+4; V[m]=grund(F[0]*s,F[1]*s,i+1)[m]; V=V.reshape(F[1],s,F[0],s,3).mean((1,3)); y,x=np.mgrid[-1:1:F[1]*1j,-1:1:F[0]*1j]; return np.clip(V*(1.05-.26*(x*x+y*y))[...,None],0,255).astype(np.uint8)
if __name__=='__main__':
    Z=sys.argv[1]; A=sys.argv[2:]; os.makedirs(Z,exist_ok=True); lege=lambda P:[(os.makedirs(os.path.dirname(f'{Z}/{k}'),exist_ok=True),open(f'{Z}/{k}','wb').write(v)) for k,v in P.items()]
    if A[:1]==['big']:
        P={os.path.relpath(os.path.join(d,f),Z).replace('\\','/'):open(os.path.join(d,f),'rb').read() for d,_,L in os.walk(Z+'/Art') for f in L}; big(P,A[1]); sys.exit()
    for q in A:
        t=time.time(); n,_,a=q.partition(':')
        if n=='allgemein': lege({'Art/Textures/JSVKETTE.tga':tga(kettenbild(128)),'Art/Textures/JSVANB.dds':dds(waffen(1024)[0]),'Art/Textures/JSVANB_D.dds':dds(waffen(1024,.85)[0])})
        elif n=='symbol': np.save(f'{Z}/symbol{int(a):02}.npy',symbol(int(a)))
        elif n=='blatt':
            I=np.zeros((512,2048,3),np.uint8)
            for i in range(len(SYMBOLE)): y,x=i//8*256,i%8*256; I[y:y+F[1],x:x+F[0]]=np.load(f'{Z}/symbol{i:02}.npy')
            lege({'Art/Textures/SchrottFahrzeugeSYMB.tga':tga(I)}); write_png('D:/ZH-Messung/general/bilder/SchrottFahrzeuge_Symbole.png',np.ascontiguousarray(I))
        else: lege(modell(n,a))
        print(q,'%.0f s'%(time.time()-t),flush=True)
