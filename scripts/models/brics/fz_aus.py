"""Schreibt die BRICS-Fahrzeuge ins Spielformat.
python fz_aus.py modell [name...]  Zwischenstaende (heil, _D, _W) | symbole [name...] | packen | pruefen
Neue Fahrzeuge nur in fz_alle.ALLE eintragen; das Symbolblatt richtet sich nach der Reihenfolge dort."""
import struct,pickle,time
from fz_alle import *
sys.path.insert(0,'D:/ZH-Messung/modelle-hd')
from bcenc_fast import encode; sys.path.pop(0); from terrainhd import down2,write_png,read_png
PAKET='BricsFahrzeuge'; ZIEL=f'D:/ZH-Messung/general/big/{PAKET}.big'; ZW='D:/ZH-Messung/general/log/brics_fz'; BILDER='D:/ZH-Messung/general/bilder'; F=(256,204); BLITZ='EXTnkMzl01.tga'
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
def modell(n,schaden):
    X=fertig_(n,schaden); N0=X['name']; N=N0+['','_D','_W'][schaden]; e='_D' if schaden==1 else ''; piv,ix,lage=baum(X['K']); M,H=[],[]; P={}
    def dazu(nm,kn,S,mat,tex,schatten=False,um=True):
        V,No,U,Fl=netz(S); U=U*(1,-1)+(0,1) if um else U; o,g=lage[kn]; R=ry(g); V=(V-o)@R; No=No@R; No=No/np.maximum(np.linalg.norm(No,axis=1,keepdims=True),1e-9)
        q=np.round(np.c_[V*4096,No*512,U*16384]).astype(np.int64); _,a,z=np.unique(q,axis=0,return_index=True,return_inverse=True); V,No,U=V[a],No[a],U[a]; Fl=z.reshape(-1)[c(Fl)]      # gleiche Eckpunkte zusammenlegen
        assert len(V)<65536 and np.isfinite(V).all() and np.isfinite(No).all() and np.isfinite(U).all(),(n,nm); M.append(w.mesh(N,nm,V.tolist(),No.tolist(),U.tolist(),Fl.tolist(),mat,texture=tex,**(dict(attrs=w.MESH_FLAG_CAST_SHADOW) if schatten else {}))); H.append((ix[kn],f'{N}.{nm}'))
    G=lambda S:dict.fromkeys(s.knochen for s in S); an_=lambda S,k:[s for s in S if s.knochen==k]
    for k in G(X['a']): dazu(k,k,an_(X['a'],k),w.vertex_material('stahl'),N+'.tga',True)
    for i,k in enumerate(G(X['te'])): dazu(f'HOUSECOLOR{i+1:02}',k,an_(X['te'],k),w.vertex_material('farbe'),N0+'g.tga')
    for k in G(X['ke']): dazu(k,'CHASSIS',an_(X['ke'],k),kettenstoff(),KETTE,um=False)
    for m,S in X['teile'].items(): dazu(m,m,S,w.vertex_material('ladung'),N0+'L'+e+'.tga',True)
    if n in FEUER:      # Muendungsfeuer: gekreuzte Flaechen mit dem Originalbild, von Haus aus unsichtbar (0x1000), das Spiel blendet sie beim Schuss ein
        l,r=FEUER[n]; V=[(0,-r,0),(l,-r,0),(l,r,0),(0,r,0),(0,0,-r),(l,0,-r),(l,0,r),(0,0,r)]
        for k in X['K']:
            if k.startswith('MUZZLEFX'): M.append(w.mesh(N,k,[tuple(map(float,q)) for q in V],[(0.,0.,1.)]*8,[(0.,0.),(0.,1.),(1.,1.),(1.,0.)]*2,[(0,1,2),(0,2,3),(4,5,6),(4,6,7)],w.vertex_material('feuer'),texture=BLITZ,attrs=0x3000,shader=w.SHADER_ADDITIVE)); H.append((ix[k],f'{N}.{k}'))
    P[f'Art/W3D/{N}.W3D']=w.write([w.hierarchy(N,piv)]+M+[w.hlod(N,N,H)]); P[f'Art/Textures/{N}.dds']=dds(heller(X['B']))
    if X['te'] and not schaden: P[f'Art/Textures/{N0}g.tga']=tga(weiss(X['TB']))
    if X['teile']: P[f'Art/Textures/{N0}L{e}.dds']=dds(heller(X['LB']))
    for a,(b,f) in X['A'].items():
        Q=[f(i) for i in range(b)]; ku=[]
        for k in Q[0]:
            q=[tuple(map(float,x[k][1])) for x in Q]; D=c([x[k][0] for x in Q],float)
            for i in range(1,b):            # Quaternionen ohne Vorzeichensprung
                if sum(x*y for x,y in zip(q[i],q[i-1]))<0: q[i]=tuple(-x for x in q[i])
            if np.abs(c(q)-c((0,0,0,1.))).max()>1e-6: ku.append((ix[k],w.ANIM_CHANNEL_Q,q))
            for j in range(3):
                if np.abs(D[:,j]).max()>1e-6: ku.append((ix[k],j,[float(z) for z in D[:,j]]))
        P[f'Art/W3D/{N}_{a}.W3D']=w.write([w.animation(f'{N}_{a}',N,b,30,ku)])
    return P
# ---------------------------------------------------------------- Symbole
def weite(b,h,seed):
    """staubige Weite: warmer Abendhimmel, tiefe Sonne, Tafelberge im Dunst, Staubschleier, Fahrspuren"""
    y,x=np.mgrid[0:1:h*1j,0:1:b*1j]; hz=.52; p=np.stack([x*3+seed*3.7,y*11,x*0+seed],-1); t=np.clip(y/hz,0,1)[...,None]; I=c((92,84,104.))*(1-t)**1.2+c((246,176,98.))*t**1.3+c((150,96,84.))*(t*(1-t))*1.3; W=r3(p,1.,1,5); I=misch(I,(255,214,150),auf(W,.50,.74)*.60*t[...,0]); sx=.16+.66*((seed*41)%97)/97; d=np.hypot((x-sx)*b/h,(y-hz+.07)); I+=c((255,196,110.))*(.60*np.exp(-(d/.24)**2))[...,None]; I=wo(d<.062,c((255,240,204.)),I)
    q=x[0]
    for z,am,fa,k in((hz-.005,.12,(176,124,96),2.2),(hz+.02,.075,(140,98,72),3.6)):      # Tafelberge
        r=r3(np.stack([q*k+seed*5.1,q*0+z*9,q*0],-1),1.,3,2); H=z-am*auf(r,.50,.56)-am*.35*auf(r,.42,.50)-.008*r3(np.stack([q*60,q*0,q*0+seed],-1),1.,2,2); M=y>H[None]; I=wo(M,c(fa,float)*(.86+.28*r3(np.stack([x*40,y*9,x*0+seed],-1),1.,4,3))[...,None],I); I=misch(I,(236,176,112),M*auf(y,z-am,z+.02)*.40)
    M=y>hz+.02; t=auf(y,hz+.02,1); g=1/(t*1.1+.06); G=c((200,156,102.))*(1-.36*t)[...,None]*(.72+.52*r3(np.stack([(x-.5)*g*5+seed,g*6,x*0],-1),1.,6,5))[...,None]
    for s in(-.62,-.38,.30,.54): G*=(1-.30*np.exp(-(((x-.5)*g*.9-s-.05*np.sin(g*1.7))/.055)**2)*auf(t,.02,.2))[...,None]
    I=wo(M,G,I); return misch(I,(232,184,126),.50*np.exp(-((y-hz-.03)/.055)**2)*(.5+.8*W))
BLICK=dict(bau=(38,20,1.10),last=(42,19,1.10),panz=(30,20,1.12),spz=(44,20,1.10),flak=(38,20,1.10),spaeh=(40,16,1.08))
def symbol(n,i):
    s=3; k=BLICK.get(n,(40,20,1.08)); X=fertig_(n); N=netze(X,tuple(X['teile']),(.86,.20,.14)); al=np.concatenate([q[0] for q in N]); al=al[al[:,2]<np.percentile(al[:,2],99.2)+1.5]
    g=weite(F[0]*s*2,F[1]*s*2,i+3); I=zeige(N,F[0]*s,F[1]*s,k[0],k[1],k[2]*.93,grund=g,boden=0.,rahmen=al,s=2).astype(float).reshape(F[1],s,F[0],s,3).mean((1,3))
    v=np.pad(I,((1,1),(1,1),(0,0)),mode='edge'); I=I+.35*(I-(v[:-2,1:-1]+v[2:,1:-1]+v[1:-1,:-2]+v[1:-1,2:])/4); y,x=np.mgrid[-1:1:F[1]*1j,-1:1:F[0]*1j]; I=I*c((1.10,1.05,.98))*(1.08-.24*(x*x+y*y))[...,None]
    a,b=np.arange(F[0]),np.arange(F[1]); e=np.minimum(np.minimum(a,a[::-1])[None],np.minimum(b,b[::-1])[:,None]); I=wo(e<3,c((150,122,72.)),wo(e==3,c((30,26,20.)),I)); return np.clip(I,0,255).astype(np.uint8)
def _arbeit(q):
    t=time.time()
    if q[0]=='s': write_png(f'{ZW}/sym_{q[1]}.png',np.ascontiguousarray(symbol(q[1],q[2])))
    else: pickle.dump(modell(*q[1:]),open(f'{ZW}/{q[1]}_{q[2]}.pkl','wb'))
    print(q,'%.0f s'%(time.time()-t),flush=True)
def pruefen():
    d=open(ZIEL,'rb').read(); n=struct.unpack('>I',d[8:12])[0]; p=16; E={}
    for _ in range(n): o,l=struct.unpack('>II',d[p:p+8]); e=d.index(b'\0',p+8); E[d[p+8:e].decode().upper()]=d[o:o+l]; p=e+1
    T={k.split('\\')[-1].rsplit('.',1)[0] for k in E if 'TEXTURES' in k}; fehl=0; be=set()
    for k in sorted(E):
        if '\\W3D\\' not in k: print('   ',k,len(E[k])); continue
        N=k.split('\\')[-1][:-4]; C=w.parse(E[k]); H=[x for x in C if x.type==w.HIERARCHY]; M=[x for x in C if x.type==w.MESH]
        if not H:
            for x in C: h=x.children[0].data; print(f'  Bewegung {w.cstr(h[20:36])}.{w.cstr(h[4:20])} Bilder,Rate',struct.unpack('<2I',h[36:44]),'Kanaele',len(x.children)-1); assert N==w.cstr(h[4:20]) and any(q.endswith('\\'+w.cstr(h[20:36])+'.W3D') for q in E)
            continue
        P=w.pivots(H[0].first(w.PIVOTS)); lo,hi=np.full(3,1e9),np.full(3,-1e9); W=[]
        for x in P: R,t=(np.eye(3),np.zeros(3)) if x['parent']<0 else W[x['parent']]; W.append((R@qmat(x['q']),t+R@c(x['t'])))
        L=[x for x in C if x.type==w.HLOD][0].first(w.HLOD_LOD_ARRAY).find(w.HLOD_SUB_OBJECT); B={w.cstr(x.data[4:36]):struct.unpack('<I',x.data[:4])[0] for x in L}; dr=0; ma=0
        for m in M:
            h=w.mesh_header(m.first(w.MESH_HEADER3)); V=np.frombuffer(m.first(w.VERTICES).data,'<f4').reshape(-1,3); No=np.frombuffer(m.first(w.VERTEX_NORMALS).data,'<f4'); assert np.isfinite(V).all() and np.isfinite(No).all() and len(V)<65536; R,t=W[B[f"{h['container']}.{h['mesh']}"]]; Q=V@R.T+t; f_=h['mesh'].startswith('MUZZLEFX'); lo,hi=(lo,hi) if f_ else (np.minimum(lo,Q.min(0)),np.maximum(hi,Q.max(0))); dr+=h['tris']; ma=max(ma,len(V))
            for x in m.first(w.TEXTURES).find(w.TEXTURE):
                q=w.cstr(x.first(w.TEXTURE_NAME).data).rsplit('.',1)[0].upper(); be.add(q)
                if q not in T and q!=BLITZ[:-4].upper(): fehl+=1; print('FEHLT',N,q)
        print(f"{N:12} Dreiecke {dr:6} Netze {len(M):2} groesstes {ma} Punkte, von {np.round(lo,1)} bis {np.round(hi,1)}")
        if N[-2:]!='_D': print('      Netze',*(w.mesh_header(m.first(w.MESH_HEADER3))['mesh'] for m in M)); print('      Knochen',' '.join(f"{x['name']}({','.join('%.1f'%z for z in W[i][1])})" for i,x in enumerate(P) if i>0))
    print('fehlende Texturen:',fehl,' unbenutzt:',T-be,' Dateien',len(E))
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor; os.makedirs(ZW,exist_ok=True); a,*N=sys.argv[1:]
    if a in('modell','symbole'):
        A=[('s',n,i) for i,n in enumerate(ALLE) if not N or n in N] if a=='symbole' else [('m',n,d) for n in(N or ALLE) for d in(0,1,2)]
        with ProcessPoolExecutor(2) as ex: list(ex.map(_arbeit,A))
    elif a=='packen':
        P={}; I=np.zeros((512,2048,3),np.uint8)
        for i,n in enumerate(ALLE):
            for d in(0,1,2): P.update(pickle.load(open(f'{ZW}/{n}_{d}.pkl','rb')))
            y,x=i//8*F[1],i%8*F[0]; I[y:y+F[1],x:x+F[0]]=read_png(f'{ZW}/sym_{n}.png')[...,:3]
        write_png(f'{BILDER}/{PAKET}_symbole.png',np.ascontiguousarray(I[:F[1]*((len(ALLE)-1)//8+1),:F[0]*min(8,len(ALLE))])); P.update({f'Art/Textures/{PAKET}SYMB.tga':tga(I),'Art/Textures/'+KETTE:tga(kettenbild())}); big(P,ZIEL)
    else: pruefen()
