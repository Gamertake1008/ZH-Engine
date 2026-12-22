"""Schreibt die Modelle ins Spielformat: python ausgabe.py <Ordner>  -> Art/W3D/*.w3d, Art/Textures/*"""
import sys,os,struct; from form import *; from zeige import fertig
sys.path.append('D:/ZH-Messung/modelle-hd'); from bcenc_fast import encode; from terrainhd import down2
GROSS=dict(jaeger=1024,bomber=2048,drohne=512,heli=1024,fass_rot=128,fass_gift=128,granate=128,gyro=1024)
GROSS.update({f'{n}+{f}':GROSS[n] for f in('gift','tarn','bombe') for n in('jaeger','bomber','drohne','heli')}); GROSS.update({f'quadro+{f}':512 for f in('grund','gift','tarn','bombe')}); GROSS.update({'sprueher+gift':1024,'segler+tarn':1024,'fliegbombe+bombe':1024})
MASS=dict(bomber=.68,fliegbombe=.80,sprueher=.88,segler=.80,quadro=1.15)   # Bomber verkleinert, damit vier auf dem Platz stehen koennen
NAME=dict(jaeger='JGGJET',bomber='JGGBOMB',drohne='JGGDRONE',heli='JGGHELI',fass_rot='JGGFASS',fass_gift='JGGFASST',granate='JGGGRAN',gyro='JGGGYRO')
NAME.update({f'{n}+{f}':NAME[n]+e for f,e in(('gift','T'),('tarn','S'),('bombe','D')) for n in('jaeger','bomber','drohne','heli')}); NAME.update({'quadro+grund':'JGGQUADG','quadro+gift':'JGGQUADT','quadro+tarn':'JGGQUADS','quadro+bombe':'JGGQUADD','sprueher+gift':'JGGSPRAY','segler+tarn':'JGGSEGL','fliegbombe+bombe':'JGGFBOMB'})
def farbname(art):
    """Fassungen teilen sich das Bild der Spielerfarbe mit ihrem Grundmodell"""
    n,_,f=art.partition('+'); return NAME['quadro+grund'] if n=='quadro' else NAME[n] if f and n in NAME else NAME.get(art)
ACHSE=dict(PROP01=(1,0,0),PROP02=(1,0,0),ROTOR01=(0,0,1),ROTOR02=(0,1,0),ROTOR03=(0,0,1),ROTOR04=(0,0,-1),ROTOR05=(0,0,-1),ROTOR06=(0,0,1))
def dds(bild):
    a=bild.astype(np.float32); L=[]
    while a.shape[0]>=4: L.append(np.ascontiguousarray(np.clip(np.rint(a),0,255).astype(np.uint8))); a=down2(a) if a.shape[0]>4 else a[:0]
    g=bild.shape[0]; D=[encode(np.dstack([x,np.full(x.shape[:2],255,np.uint8)]),'DXT1') for x in L]
    return b'DDS '+struct.pack('<7I44x',124,0xA1007,g,g,len(D[0]),0,len(D))+struct.pack('<2I4s5I',32,4,b'DXT1',0,0,0,0,0)+struct.pack('<5I',0x401008,0,0,0,0)+b''.join(D)
def tga(b): return struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,b.shape[1],b.shape[0],24,0)+b[::-1,:,::-1].tobytes()
PLATZ=dict(grund='JGGFLUG',gift='JGGFLUGT',tarn='JGGFLUGS',bombe='JGGFLUGD')   # GLA, Toxin, Stealth, Demolition
_c={}
def verfall(V,seed=5):
    """fast zerstoerter Platz: Bauten sacken ungleich zusammen, Boden bleibt"""
    if not len(V): return V
    V=V.copy(); r=np.random.default_rng(seed); W=[(r.uniform(.045,.14)*np.array([math.cos(q),math.sin(q)]),r.uniform(0,6.3)) for q in r.uniform(0,6.3,9)]; f=sum(np.sin(V[:,:2]@k+p) for k,p in W)/3.2; g=np.clip(.62-.5*f,.16,1.); tu=(np.abs(V[:,0]+71)<10.5)&(np.abs(V[:,1])<10.5)&(V[:,2]>1); g=np.where(tu,.72,g); h=np.clip(V[:,2]-.7,0,None); m=np.clip(h/6,0,1)
    V[tu,1]+=(h[tu]/50)**1.5*13; V[tu,0]+=(h[tu]/50)**1.5*5; m=np.where(tu,m*.25,m)
    V[:,2]-=h*(1-g); V[:,0]+=m*2.2*np.sin(V[:,1]*.21+V[:,2]*.3); V[:,1]+=m*2.2*np.sin(V[:,0]*.17+1+V[:,2]*.27); return V
def modell(art,schaden=0,name=None,anim=None,schnee=0,nacht=0,texturen=True):
    """-> {Dateiname: Bytes}; schaden 0 heil, 1 angeschlagen, 2 fast zerstoert (nur Flugplaetze); schnee/nacht nur Flugplaetze; name/anim nur fuer die Test-Datei, die vorhandene Modelle ersetzt"""
    platz_=art in PLATZ; s_=min(1,schaden)
    if (art,s_,schnee) not in _c:
        if platz_: import zeigeplatz; _c[art,s_,schnee]=zeigeplatz.fertig(art,1024 if schnee else 2048,s_*.8,schnee)
        else: _c[art,s_,schnee]=fertig(art,GROSS[art],s_)
    a,b,A,B,D,K=_c[art,s_,schnee]; mg=MASS.get(art.split('+')[0],1.); K={k:tuple(q*mg for q in v) for k,v in K.items()}; e=['','D','E'][schaden]+'N'*nacht+'S'*schnee; e='_'+e if e else ''; T=(PLATZ if platz_ else NAME)[art]; N=(name or T+e).upper(); T+=('_' if s_ or schnee else '')+'D'*bool(s_)+'S'*schnee; kn_='PLATZ' if platz_ else 'CHASSIS'; Tg=T if platz_ else T.replace(NAME[art],farbname(art),1); bieg=verfall if schaden==2 else (lambda V:V)
    piv=[('ROOTTRANSFORM',-1,(0,0,0),(0,0,0,1)),(kn_,0,(0,0,0),(0,0,0,1)),('HOUSECOLOR01',1,(0,0,0),(0,0,0,1))]+[(k,1,v,(0,0,0,1)) for k,v in K.items()]; idx={p[0]:i for i,p in enumerate(piv)}; M=[]; H=[]
    def dazu(kn,S,mat,tex,schatten):
        V,No,U,F=netz(S); U=U*(1,-1)+(0,1); V=bieg(V*mg)-np.array(piv[idx[kn if kn in idx else kn_]][2]); assert len(V)<65536
        M.append(w.mesh(N,kn,V.tolist(),No.tolist(),U.tolist(),F,w.vertex_material(mat),texture=tex,**(dict(attrs=w.MESH_FLAG_CAST_SHADOW) if schatten else {}))); H.append((idx[kn if kn in idx else kn_],f'{N}.{kn}'))
    if nacht: pass   # nur die Lichter, das Spiel legt sie als zweites Modell ueber den Flugplatz
    elif platz_:   # Boden getrennt: er wirft keinen Schatten
        flach=lambda s:np.ptp(s.P[...,2])<.05 and s.P[...,2].max()<.7
        dazu('BODEN',[s for s in a if flach(s)],'blech',T+'.tga',False); dazu(kn_,[s for s in a if not flach(s)],'blech',T+'.tga',True)
    else:
        for kn in dict.fromkeys(s.knochen for s in a): dazu(kn,[s for s in a if s.knochen==kn],'blech',T+'.tga',True)
    if not nacht: dazu('HOUSECOLOR01',b,'farbe',Tg+'g.tga',False)
    if nacht:   # Fenster und Feuertonnen leuchten, additive Lichtscheine am Boden
        import platz; F,O=platz.lichter(a); V,No,U,Fl=netz(F); V=bieg(V)+No*.07
        idx['LICHT']=len(piv); piv.append(('LICHT',1,(0,0,0),(0,0,0,1))); idx['SCHEIN']=len(piv); piv.append(('SCHEIN',1,(0,0,0),(0,0,0,1)))
        gr=np.array([st.stil=='gift' for st in F for _ in range(st.P.shape[0]*st.P.shape[1])])
        for nm,q,fb in(('LICHT',~gr,(255,190,98)),('LICHTG',gr,(110,255,70))):
            if not q.any(): continue
            if nm not in idx: idx[nm]=len(piv); piv.append((nm,1,(0,0,0),(0,0,0,1)))
            nr=np.cumsum(q)-1; M.append(w.mesh(N,nm,V[q].tolist(),No[q].tolist(),U[q].tolist(),[tuple(int(nr[i]) for i in f) for f in Fl if q[f[0]]],w.vertex_material('licht',diffuse=(0,0,0),ambient=(0,0,0),emissive=fb))); H.append((idx[nm],f'{N}.{nm}'))
        P,Nn,Uv,Fs,Cs=[],[],[],[],[]
        for x,y,z,r_,fb in O:
            n0=len(P); P+=[(x-r_,y-r_,z),(x+r_,y-r_,z),(x+r_,y+r_,z),(x-r_,y+r_,z)]; Nn+=[(0,0,1)]*4; Uv+=[(0,1),(1,1),(1,0),(0,0)]; Fs+=[(n0,n0+1,n0+2),(n0,n0+2,n0+3)]; Cs+=[(*(q*.62 for q in fb),255)]*4
        M.append(w.mesh(N,'SCHEIN',P,Nn,Uv,Fs,w.vertex_material('schein',diffuse=(255,)*3,emissive=(0,0,0)),shader=w.SHADER_ADDITIVE,texture='JGGSCHEIN.tga',colors=Cs)); H.append((idx['SCHEIN'],f'{N}.SCHEIN'))
    an=[]
    dr=[k for k in K if k in ACHSE]
    if dr:
        n=24; an=[w.animation(anim or N,N,n,30,[(idx[k],w.ANIM_CHANNEL_Q,[tuple(math.sin(math.pi*i*f/n)*c for c in ACHSE[k])+(math.cos(math.pi*i*f/n),) for i in range(n)]) for k in dr for f in((2 if k[:4]=='PROP' or k!='ROTOR01' else 1),)])]
    x=B.astype(float); x=np.clip(x*255/max(1,np.percentile(x,99.5)),0,255).astype(np.uint8)
    W3={f'Art/W3D/{N}.W3D':w.write([w.hierarchy(N,piv)]+an+M+[w.hlod(N,N,H)])}
    return W3 if not texturen else {**W3,f"Art/Textures/{T}.dds":dds(np.clip(255*(A/255.)**.92*1.17,0,255)),**({f'Art/Textures/{T}g.tga':tga(x)} if Tg==T else {})}
def schein():
    y,x=np.mgrid[:64,:64]; r=np.hypot(x-31.5,y-31.5)/31.5; g=np.clip(1-r,0,1)**1.7*255; return tga(np.dstack([g]*3).astype(np.uint8))
def big(dateien,ziel):
    it=sorted((k.replace('/','\\').encode(),v) for k,v in dateien.items()); kopf=16+sum(9+len(k) for k,_ in it); o=kopf; h=b''
    for k,v in it: h+=struct.pack('>II',o,len(v))+k+b'\0'; o+=len(v)
    open(ziel,'wb').write(b'BIGF'+struct.pack('<I',o)+struct.pack('>II',len(it),kopf)+h+b''.join(v for _,v in it)); print(ziel,len(it),'Dateien',o)
def _teil(q):
    import time; t=time.time(); P=_teil_(q); print(q,"%.0f s"%(time.time()-t),flush=True); return P
def _teil_(q):
    """ein Flugplatz bei einem Wetter: heil, angeschlagen, fast zerstoert, je Tag und Nacht"""
    P={}
    if q[0]=='luft':
        n=q[1]; P.update(modell(n)); P.update(modell(n,1)) if 'fass' not in n and n!='granate' else 0
        return P
    if q[0]=='symbole': import symbole; return symbole.bau()
    art,s=q
    for d in range(3):
        P.update(modell(art,d,schnee=s,texturen=d<2))
        if not s: P.update(modell(art,d,nacht=1,texturen=False))
    return P
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    P={'Art/Textures/JGGSCHEIN.tga':schein()}; A=[(a,s) for a in PLATZ for s in(0,1)]+[('luft',n) for n in GROSS]+[('symbole',0)]
    with ProcessPoolExecutor(6) as ex:
        for q,L in zip(A,ex.map(_teil,A)): P.update(L)
    big(P,sys.argv[1] if len(sys.argv)>1 else 'test/GlaLuftwaffeZH.big')
