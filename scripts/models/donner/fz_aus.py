"""Schreibt die Fahrzeuge und Flugzeuge von 'Donner und Blitz' ins Spielformat.
python fz_aus.py modell <name>...   einzelne Modelle in den Zwischenordner   |  python fz_aus.py symbole [name...]  Knopfbilder
python fz_aus.py packen             alles zu DonnerFahrzeuge.big             |  python fz_aus.py pruefen
Modelle: heil, _D beschaedigt, _W Wrack (nur CHASSIS). Bewegungen liegen als eigene Dateien daneben (JDVMAST_AUF.W3D, Name im Spiel JDVMAST.JDVMAST_AUF)."""
import struct,re,glob
from fz_alle import *
sys.path.insert(0,'D:/ZH-Messung/modelle-hd')      # dort liegt die gebaute bcenc_c.dll
from bcenc_fast import encode; sys.path.pop(0); from terrainhd import down2,write_png,read_png
ZIEL='D:/ZH-Messung/general/big/DonnerFahrzeuge.big'; ZW='D:/ZH-Messung/general/log/donner_fz'; BILDER='D:/ZH-Messung/general/bilder'; TEIL=20000; F=(256,204)
def dds(bild):
    a=bild.astype(np.float32); L=[]
    while a.shape[0]>=4: L.append(np.ascontiguousarray(np.clip(np.rint(a),0,255).astype(np.uint8))); a=down2(a) if a.shape[0]>4 else a[:0]
    g=bild.shape[0]; D=[encode(np.dstack([x,np.full(x.shape[:2],255,np.uint8)]),'DXT1') for x in L]
    return b'DDS '+struct.pack('<7I44x',124,0xA1007,g,g,len(D[0]),0,len(D))+struct.pack('<2I4s5I',32,4,b'DXT1',0,0,0,0,0)+struct.pack('<5I',0x401008,0,0,0,0)+b''.join(D)
def tga(b): return struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,b.shape[1],b.shape[0],24,0)+b[::-1,:,::-1].tobytes()
def big(P,ziel):
    it=sorted((k.replace('/','\\').encode(),v) for k,v in P.items()); kopf=16+sum(9+len(k) for k,_ in it); o=kopf; h=b''
    for k,v in it: h+=struct.pack('>II',o,len(v))+k+b'\0'; o+=len(v)
    open(ziel,'wb').write(b'BIGF'+struct.pack('<I',o)+struct.pack('>II',len(it),kopf)+h+b''.join(v for _,v in it)); print(ziel,len(it),'Dateien, %.1f MB'%(o/2**20))
def kettenstoff(): m=w.vertex_material('kette',attrs=0x00040000); m.children.append(w.Chunk(w.VERTEX_MAPPER_ARGS0,b'UPerSec=0.0\r\n\0')); return m
def leuchtstoff(): return w.vertex_material('glut',diffuse=(0,0,0),ambient=(0,0,0),emissive=(255,255,255))
def modell(n,schaden):
    f=fertig(n,schaden); N0=f['name']; N=N0+['','_D','_W'][schaden]; K=f['K']; piv,ix,lage=baum(K); M,H=[],[]; P={}
    def dazu(nm,kn,S,mat,tex,schatten=False,um=True,**k):
        V,No,U,Fl=netz(S); U=U*(1,-1)+(0,1) if um else U; o,g=lage[kn]; R=neig_(g); V=(V-o)@R; No=No@R; No/=np.maximum(np.linalg.norm(No,axis=1,keepdims=True),1e-9); assert len(V)<65536 and np.isfinite(V).all() and np.isfinite(No).all(),(n,nm)
        for i in range(0,len(Fl),TEIL):
            T=c(Fl[i:i+TEIL]); q,z=np.unique(T,return_inverse=True); m=nm if i==0 else f'{nm[:12]}_{i//TEIL+1}'; M.append(w.mesh(N,m,V[q].tolist(),No[q].tolist(),U[q].tolist(),z.reshape(-1,3).tolist(),mat,texture=tex,**(dict(attrs=w.MESH_FLAG_CAST_SHADOW) if schatten else {}),**k)); H.append((ix[kn],f'{N}.{m}'))
    G=lambda S:dict.fromkeys(s.knochen for s in S)
    for kn in G(f['a']): dazu(kn,kn,[s for s in f['a'] if s.knochen==kn],w.vertex_material('lack'),N+'.tga',True)
    for i,kn in enumerate(G(f['te'])): dazu(f'HOUSECOLOR{i+1:02}',kn,[s for s in f['te'] if s.knochen==kn],w.vertex_material('farbe'),N0+'g.tga')
    for kn in G(f['ke']): dazu(kn,'CHASSIS',[s for s in f['ke'] if s.knochen==kn],kettenstoff(),'JDVKETTE.tga',um=False)
    for i,kn in enumerate(G(f['gl'])): dazu(f'GLUT{i+1:02}',kn,[s for s in f['gl'] if s.knochen==kn],leuchtstoff(),'JDVGLUT.tga',shader=w.SHADER_ADDITIVE)
    P[f'Art/W3D/{N}.W3D']=w.write([w.hierarchy(N,piv)]+M+[w.hlod(N,N,H)]); P[f'Art/Textures/{N}.dds']=dds(hell(f['bild']))
    if f['te'] and not schaden: P[f'Art/Textures/{N0}g.tga']=tga(weiss(f['tbild']))
    if schaden<2:
        for a,(b,q) in f['A'].items():
            X=[q(i) for i in range(b)]; ku=[]
            for k in X[0]:
                Q=[tuple(map(float,x[k][1])) for x in X]; D=c([x[k][0] for x in X],float)
                if np.ptp(c(Q),0).max()>1e-6: ku.append((ix[k],w.ANIM_CHANNEL_Q,Q))
                for j in range(3):
                    if np.abs(D[:,j]).max()>1e-6: ku.append((ix[k],j,[(float(z)) for z in D[:,j]]))
            P[f'Art/W3D/{N}_{a}.W3D']=w.write([w.animation(f'{N}_{a}',N,b,30,ku)])
    return P
# ---------------------------------------------------------------- Symbole
def sturm(b,h,seed):
    """Nachthimmel mit kreisenden Gewitterwolken, Blitz und Tempelumriss"""
    r=np.random.default_rng(seed); yy,xx=np.mgrid[:h,:b]; X,Y=xx/b,yy/h; m=(r.uniform(.3,.7),r.uniform(-.05,.15)); dx,dy=(X-m[0])*b/h,Y-m[1]; R=np.hypot(dx,dy); a=np.arctan2(dy,dx); W=rauschen(r,h,b,h/4,5); W2=.5+.5*np.sin(3*a+R*13+7*W); I=(c((20,28,66.))*(1-Y[...,None])+c((88,104,158.))*Y[...,None])*(.55+.55*W[...,None]+.35*W2[...,None]); I+=c((90,120,190.))*np.exp(-(R/.30)**2)[...,None]
    def bl(x,y,t,z):
        nonlocal I
        P=[(x,y)]
        while P[-1][1]<z: P.append((P[-1][0]+r.uniform(-.045,.045),P[-1][1]+r.uniform(.03,.07)))
        d=np.full((h,b),9.)
        for (x0,y0),(x1,y1) in zip(P,P[1:]): ex,ey=(x1-x0)*b/h,y1-y0; q=np.clip(((X-x0)*b/h*ex+(Y-y0)*ey)/(ex*ex+ey*ey),0,1); d=np.minimum(d,np.hypot((X-x0)*b/h-q*ex,Y-y0-q*ey))
        I=I+c((255,255,255.))*np.exp(-(d/(.006*t))**2)[...,None]+c((90,140,255.))*np.exp(-(d/(.035*t))**1.3)[...,None]*.75; return P
    P=bl(r.choice((.14,.86))+r.uniform(-.05,.05),0,1.,.80); q=P[len(P)//2]; bl(*q,.6,.72)
    u=np.arange(b)/b; k=np.zeros(b)
    for _ in range(5):
        x,g=r.uniform(0,1),r.uniform(.05,.11)
        for s in range(3): d=np.abs(u-x)/(g*(1-.26*s)); k=np.maximum(k,np.where(d<1,.05+.055*s+.035*np.clip(1-d,0,1)**1.6+.012*d**6,0)); k=np.maximum(k,np.where(d<.62,.05*s+.05,0))
        k=np.maximum(k,np.where(np.abs(u-x)<.004,.26,0))
    M=(1-Y)<(.20+k[None]); I=np.where(M[...,None],I*.16+c((14,18,40.)),I); B=Y>.84; t=((Y-.84)/.16)[...,None]; return np.clip(np.where(B[...,None],c((44,50,78.))*(.7+.5*rauschen(r,h,b,h/8,3)[...,None])*(1-.4*t),I),0,255)
def symbol(n,i):
    s=2; fl=n in FLUG; k=dict(bau=(42,26,1.10),last=(38,26,1.12),mast=(48,20,1.06),spul=(36,26,1.12),gong=(38,20,1.10),kugel=(34,24,1.10),wolk=(44,26,1.08),tromm=(44,24,1.12),reih=(48,42,1.14),drach=(36,44,1.16))[n]; f=fertig(n,G=1024,anim='AUF' if n=='mast' else None,bild=22)
    I=zeige(netze(f,(.86,.16,.12)),B=F[0]*2,H=F[1]*2,winkel=k[0],neig=k[1],zoom=k[2]*.92,boden=None,grund=sturm(F[0]*2*2,F[1]*2*2,i+11),s=2).astype(float).reshape(F[1],s,F[0],s,3).mean((1,3)); y,x=np.mgrid[-1:1:F[1]*1j,-1:1:F[0]*1j]; I=I*1.14*(1.05-.22*(x*x+y*y))[...,None]; e=np.minimum(np.minimum(np.arange(F[0]),np.arange(F[0])[::-1])[None],np.minimum(np.arange(F[1]),np.arange(F[1])[::-1])[:,None]); I=np.where((e<3)[...,None],c((206,160,70.)),np.where((e==3)[...,None],20,I)); return np.clip(I,0,255).astype(np.uint8)
def _arbeit(q):
    import pickle,time; t=time.time()
    if q[0]=='s': write_png(f'{ZW}/sym_{q[1]}.png',np.ascontiguousarray(symbol(q[1],q[2])))
    else: pickle.dump(modell(*q[1:]),open(f'{ZW}/{q[1]}_{q[2]}.pkl','wb'))
    print(q,'%.0f s'%(time.time()-t),flush=True)
def pruefen():
    d=open(ZIEL,'rb').read(); n=struct.unpack('>I',d[8:12])[0]; p=16; E={}
    for _ in range(n): o,l=struct.unpack('>II',d[p:p+8]); e=d.index(b'\0',p+8); E[d[p+8:e].decode().upper()]=d[o:o+l]; p=e+1
    T={k.split('\\')[-1].rsplit('.',1)[0] for k in E if 'TEXTURES' in k}; fehl=0
    for k in sorted(E):
        if '\\W3D\\' not in k: continue
        N=k.split('\\')[-1][:-4]; C=w.parse(E[k]); H=[x for x in C if x.type==w.HIERARCHY]; M=[x for x in C if x.type==w.MESH]
        if not H:
            for x in C: h=x.children[0].data; print(f'  Bewegung {w.cstr(h[20:36])}.{w.cstr(h[4:20])} Bilder,Rate',struct.unpack('<2I',h[36:44]),'Kanaele',len(x.children)-1)
            assert N==w.cstr(h[4:20]) and any(q.endswith('\\'+w.cstr(h[20:36])+'.W3D') for q in E); continue
        P=w.pivots(H[0].first(w.PIVOTS)); lo,hi=np.full(3,1e9),np.full(3,-1e9); W=[]
        for x in P: R,t=(np.eye(3),np.zeros(3)) if x['parent']<0 else W[x['parent']]; W.append((R@qmat(x['q']),t+R@c(x['t'])))
        L=[x for x in C if x.type==w.HLOD][0].first(w.HLOD_LOD_ARRAY).find(w.HLOD_SUB_OBJECT); B={w.cstr(x.data[4:36]):struct.unpack('<I',x.data[:4])[0] for x in L}; dr=0; mx=0
        for m in M:
            h=w.mesh_header(m.first(w.MESH_HEADER3)); V=np.frombuffer(m.first(w.VERTICES).data,'<f4').reshape(-1,3); No=np.frombuffer(m.first(w.VERTEX_NORMALS).data,'<f4'); assert np.isfinite(V).all() and np.isfinite(No).all() and len(V)<65536 and h['tris']<=TEIL,(N,h['mesh']); R,t=W[B[f"{h['container']}.{h['mesh']}"]]; Q=V@R.T+t; lo,hi=np.minimum(lo,Q.min(0)),np.maximum(hi,Q.max(0)); dr+=h['tris']; mx=max(mx,h['tris'])
            for x in m.first(w.TEXTURES).find(w.TEXTURE):
                q=w.cstr(x.first(w.TEXTURE_NAME).data).rsplit('.',1)[0].upper()
                if q not in T: fehl+=1; print('FEHLT',N,q)
        print(f"{N:12} Dreiecke {dr:6} Netze {len(M):2} von {np.round(lo,1)} bis {np.round(hi,1)}")
        if N[-2:] not in('_D','_W'): print('      ',' '.join(f"{x['name']}({','.join('%.1f'%z for z in W[i][1])})" for i,x in enumerate(P) if i>0))
    print('fehlende Texturen:',fehl,' Dateien',len(E))
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor; import pickle; os.makedirs(ZW,exist_ok=True); a,*N=sys.argv[1:]
    if a in('modell','symbole'):
        L=list(ALLE); A=[('s',n,i) for i,n in enumerate(L) if not N or n in N] if a=='symbole' else [('m',n,d) for n in(N or L+list(GESCHOSS)) for d in((0,1,2) if n in ALLE else (0,))]
        with ProcessPoolExecutor(2) as ex: list(ex.map(_arbeit,A))
    elif a=='packen':
        P={}
        for n in [*ALLE,*GESCHOSS]:
            for d in((0,1,2) if n in ALLE else (0,)): P.update(pickle.load(open(f'{ZW}/{n}_{d}.pkl','rb')))
        I=np.zeros((512,2048,3),np.uint8)
        for i,n in enumerate(ALLE): y,x=i//8*256,i%8*256; I[y:y+F[1],x:x+F[0]]=read_png(f'{ZW}/sym_{n}.png')[...,:3]
        write_png(f'{BILDER}/DonnerFahrzeuge_symbole.png',I); P.update({'Art/Textures/DonnerFahrzeugeSYMB.tga':tga(I),'Art/Textures/JDVKETTE.tga':tga(kettenbild(128)),'Art/Textures/JDVGLUT.tga':tga(glutbild())}); big(P,ZIEL)
    else: pruefen()
