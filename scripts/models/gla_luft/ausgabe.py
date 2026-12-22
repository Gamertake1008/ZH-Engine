"""Schreibt die Modelle ins Spielformat: python ausgabe.py <Ordner>  -> Art/W3D/*.w3d, Art/Textures/*"""
import sys,os,struct; from form import *; from zeige import fertig
sys.path.append('D:/ZH-Messung/modelle-hd'); from bcenc_fast import encode; from terrainhd import down2
GROSS=dict(jaeger=1024,bomber=2048,drohne=512,heli=1024)
NAME=dict(jaeger='JGGJET',bomber='JGGBOMB',drohne='JGGDRONE',heli='JGGHELI')
ACHSE=dict(PROP01=(1,0,0),PROP02=(1,0,0),ROTOR01=(0,0,1),ROTOR02=(0,1,0))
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
def modell(art,schaden=0,name=None,anim=None):
    """-> {Dateiname: Bytes}; schaden 0 heil, 1 angeschlagen, 2 fast zerstoert (nur Flugplaetze); name/anim nur fuer die Test-Datei, die vorhandene Modelle ersetzt"""
    platz_=art in PLATZ; s_=min(1,schaden)
    if (art,s_) not in _c:
        if platz_: import zeigeplatz; _c[art,s_]=zeigeplatz.fertig(art,2048,s_*.8)
        else: _c[art,s_]=fertig(art,GROSS[art],s_)
    a,b,A,B,D,K=_c[art,s_]; e=['','_D','_E'][schaden]; T=(PLATZ if platz_ else NAME)[art]; N=(name or T+e).upper(); T+='_D' if s_ else ''; kn_='PLATZ' if platz_ else 'CHASSIS'; bieg=verfall if schaden==2 else (lambda V:V)
    piv=[('ROOTTRANSFORM',-1,(0,0,0),(0,0,0,1)),(kn_,0,(0,0,0),(0,0,0,1)),('HOUSECOLOR01',1,(0,0,0),(0,0,0,1))]+[(k,1,v,(0,0,0,1)) for k,v in K.items()]; idx={p[0]:i for i,p in enumerate(piv)}; M=[]; H=[]
    def dazu(kn,S,mat,tex,schatten):
        V,No,U,F=netz(S); U=U*(1,-1)+(0,1); V=bieg(V)-np.array(piv[idx[kn if kn in idx else kn_]][2]); assert len(V)<65536
        M.append(w.mesh(N,kn,V.tolist(),No.tolist(),U.tolist(),F,w.vertex_material(mat),texture=tex,**(dict(attrs=w.MESH_FLAG_CAST_SHADOW) if schatten else {}))); H.append((idx[kn if kn in idx else kn_],f'{N}.{kn}'))
    if platz_:   # Boden getrennt: er wirft keinen Schatten
        flach=lambda s:np.ptp(s.P[...,2])<.05 and s.P[...,2].max()<.7
        dazu('BODEN',[s for s in a if flach(s)],'blech',T+'.tga',False); dazu(kn_,[s for s in a if not flach(s)],'blech',T+'.tga',True)
    else:
        for kn in dict.fromkeys(s.knochen for s in a): dazu(kn,[s for s in a if s.knochen==kn],'blech',T+'.tga',True)
    dazu('HOUSECOLOR01',b,'farbe',T+'g.tga',False)
    an=[]
    dr=[k for k in K if k in ACHSE]
    if dr:
        n=24; an=[w.animation(anim or N,N,n,30,[(idx[k],w.ANIM_CHANNEL_Q,[tuple(math.sin(math.pi*i*f/n)*c for c in ACHSE[k])+(math.cos(math.pi*i*f/n),) for i in range(n)]) for k in dr for f in((2 if k[:4]=='PROP' or k=='ROTOR02' else 1),)])]
    x=B.astype(float); x=np.clip(x*255/max(1,np.percentile(x,99.5)),0,255).astype(np.uint8)
    return {f'Art/W3D/{N}.W3D':w.write([w.hierarchy(N,piv)]+an+M+[w.hlod(N,N,H)]),f"Art/Textures/{T}.dds":dds(np.clip(255*(A/255.)**.92*1.17,0,255)),f'Art/Textures/{T}g.tga':tga(x)}
def big(dateien,ziel):
    it=sorted((k.replace('/','\\').encode(),v) for k,v in dateien.items()); kopf=16+sum(9+len(k) for k,_ in it); o=kopf; h=b''
    for k,v in it: h+=struct.pack('>II',o,len(v))+k+b'\0'; o+=len(v)
    open(ziel,'wb').write(b'BIGF'+struct.pack('<I',o)+struct.pack('>II',len(it),kopf)+h+b''.join(v for _,v in it)); print(ziel,len(it),'Dateien',o)
TESTPLATZ=dict(grund='NBPWRPLANT',gift='NBPTOWER',tarn='NBSUPCENT',bombe='NBBUNKER')   # geliehene Plaetze der Test-Szene (Bilder 238,328,278,308)
def _einer(art): return [modell(art,0,TESTPLATZ[art]),modell(art,1,TESTPLATZ[art]+'_D'),modell(art,2,TESTPLATZ[art]+'_E')]
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    os.makedirs('test',exist_ok=True); P={}
    if 'platz' in sys.argv:
        with ProcessPoolExecutor(4) as ex:
            for art,L in zip(TESTPLATZ,ex.map(_einer,TESTPLATZ)):
                for q in L: P.update(q)
                print(art,'Spieldatei',sum(len(v) for v in L[0].values()))
        big(P,'test/AAGlaPlatz.big'); sys.exit()
    for art,n in(('jaeger','AVRAPTOR'),('drohne','AVSTEALTH'),('heli','AVCOMANCHE'),('bomber','AVCARGOPLN')):
        P.update(modell(art,0,n)); P.update({**modell(art,1,n+'_D')}); print(art,sum(len(v) for v in modell(art).values()))
    big(P,'test/AAGlaLuft.big')
