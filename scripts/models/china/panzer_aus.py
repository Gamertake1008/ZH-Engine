"""Schreibt Chinas Fahrzeuge und Stahlwerke ins Spielformat: python panzer_aus.py <Ziel.big> [symbole]
Modelle JCP..., Kette JCPKETTE.tga, Symbole JCPSYMB.tga (Felder in der Reihenfolge SYMBOLE), Nachtbilder JCPFENST.tga und JCPSCHEIN.tga"""
import sys,os,struct
from panzer import *; from panzer_werk import fertig_werk,LICHT
import form; w=form.w
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','renderer','effecthd')); from ausgabe import dds,tga,big      # nur das Schreiben der Dateiformate
SYMBOLE=[*ALLE,'werk+C','werk+P','werk+I','werk+N','abtasten']; F=(256,204)
def _dreh(g): q=math.radians(-g); return c([[math.cos(q),0,math.sin(q)],[0,1,0],[-math.sin(q),0,math.cos(q)]])      # Nase g Grad nach oben
def baum(K,erster=()):
    """Knochen mit Neigung -> Pivotliste, Index, Lage (Ort, Drehung)"""
    piv=[('ROOTTRANSFORM',-1,(0,0,0),(0,0,0,1))]; ix={None:0}; lage={None:(c((0,0,0.)),0.)}
    for k,v in K.items():
        e,o,g=v[0],c(v[1],float),float(v[2]) if len(v)>2 else 0.; assert e in ix,(k,e); eo,eg=lage[e]; h=math.radians(-(g-eg))/2; piv.append((k,ix[e],tuple(float(q) for q in _dreh(eg).T@(o-eo)),(0,math.sin(h),0,math.cos(h)))); ix[k]=len(piv)-1; lage[k]=(o,g)
    return piv,ix,lage
def kettenstoff():
    m=w.vertex_material('kette',attrs=0x00040000); m.children.append(w.Chunk(w.VERTEX_MAPPER_ARGS0,b'UPerSec=0.0\r\n\0')); return m
def modell(n,schaden=0):
    a,te,ke,A,B,K,D=fertig(n,schaden*.8); N0=(ALLE.get(n) or GESCHOSS[n])[2]; N=N0+'_D'*bool(schaden); piv,ix,lage=baum(K); M,H=[],[]
    def dazu(nm,kn,S,mat,tex,schatten,um=True):
        V,No,U,Fl=netz(S); U=U*(1,-1)+(0,1) if um else U; o,g=lage[kn]; R=_dreh(g); V=(V-o)@R; No=No@R; assert len(V)<65536 and np.isfinite(V).all() and np.isfinite(No).all(),n
        M.append(w.mesh(N,nm,V.tolist(),No.tolist(),U.tolist(),Fl,mat,texture=tex,**(dict(attrs=w.MESH_FLAG_CAST_SHADOW) if schatten else {}))); H.append((ix[kn],f'{N}.{nm}'))
    for kn in dict.fromkeys(s.knochen for s in a): dazu(kn,kn,[s for s in a if s.knochen==kn],w.vertex_material('blech'),N+'.tga',True)
    for i,kn in enumerate(dict.fromkeys(s.knochen for s in te)): dazu(f'HOUSECOLOR{i+1:02}',kn,[s for s in te if s.knochen==kn],w.vertex_material('farbe'),N0+'g.tga',False)
    for kn in dict.fromkeys(s.knochen for s in ke): dazu(kn,'CHASSIS',[s for s in ke if s.knochen==kn],kettenstoff(),'JCPKETTE.tga',False,False)
    an=[]; ku=[]
    if 'RADAR01' in K: z=60; ku=[(ix['RADAR01'],w.ANIM_CHANNEL_Q,[(0,0,math.sin(math.pi*i/z),math.cos(math.pi*i/z)) for i in range(z)])]
    g=[k for k in K if k[:5]=='GATTL']
    if g: z=20; ku=[(ix[k],w.ANIM_CHANNEL_Q,[(math.sin(math.pi*i/z),0,0,math.cos(math.pi*i/z)) for i in range(z)]) for k in g]
    if ku: an=[w.animation(N,N,z,20 if 'RADAR01' in K else 30,ku)]
    P={f'Art/W3D/{N}.W3D':w.write([w.hierarchy(N,piv)]+an+M+[w.hlod(N,N,H)]),f'Art/Textures/{N}.dds':dds(np.clip(255*(A/255.)**.92*1.17,0,255))}
    if te and not schaden: x=B.astype(float); P[f'Art/Textures/{N0}g.tga']=tga(np.clip(x*255/max(1,np.percentile(x,99.5)),0,255).astype(np.uint8))
    return P
# ---------------------------------------------------------------- Stahlwerke
def einsturz(V,No=None,seed=11):
    """fast zerstoertes Werk: Bauten sinken in Wellen zusammen und neigen sich, der Boden bleibt"""
    V=V.copy(); r=np.random.default_rng(seed); z=np.clip(V[:,2]-1.0,0,None); f=np.zeros(len(V))
    for _ in range(7): a=r.uniform(0,6.3); k=r.uniform(.04,.12); f+=np.cos(V[:,0]*k*math.cos(a)+V[:,1]*k*math.sin(a)+r.uniform(0,6.3))/7
    q=np.clip(.70+1.0*f,.28,1.0); V[:,2]=np.minimum(V[:,2],1.0)+z*q; m=np.clip(z/14,0,1.6); V[:,0]+=m*3.0*np.sin(V[:,1]*.09+1.0+f*3); V[:,1]+=m*3.4*np.sin(V[:,0]*.08+f*4); return V
def flach(s): return np.ptp(s.P[...,2])<.05 and s.P[...,2].max()<.7
def werkmodell(fa,schnee):
    P={}
    for bild in(0,1):          # zwei Bilder (heil, beschaedigt), drei Formen
        a,te,A,B,K,L,aus,D=fertig_werk(fa,1024 if schnee and fa!='C' else 2048,.85*bild,schnee); T=f'JCPWERK{fa}'+('_' if bild or schnee else '')+'D'*bild+'S'*schnee; P[f'Art/Textures/{T}.dds']=dds(np.clip(255*(A/255.)**.92*1.17,0,255))
        if not bild and not schnee: x=B.astype(float); P[f'Art/Textures/JCPWERK{fa}g.tga']=tga(np.clip(x*255/max(1,np.percentile(x,99.5)),0,255).astype(np.uint8))
        K={'CHASSIS':K['CHASSIS'],**{f'SMOKE0{i+1}':('CHASSIS',q) for i,q in enumerate(((20,-30,16),(-20,30,18),(-34,-20,20)))},**{k:v for k,v in K.items() if k!='CHASSIS'}}
        for d in((0,) if not bild else(1,2)):
            um=einsturz if d==2 else(lambda V:V); e=['','D','E'][d]+'S'*schnee; N=f'JCPWERK{fa}'+('_'+e if e else ''); piv,ix,lage=baum(K); M,H=[],[]
            for nm,S,tex,sch in(('BODEN',[s for s in a if flach(s)],T,0),('CHASSIS',[s for s in a if not flach(s)],T,1),('HOUSECOLOR01',te,f'JCPWERK{fa}g',0)):
                V,No,U,Fl=netz(S); U=U*(1,-1)+(0,1); assert len(V)<65536; M.append(w.mesh(N,nm,um(V).tolist(),No.tolist(),U.tolist(),Fl,w.vertex_material('werk'),texture=tex+'.tga',**(dict(attrs=w.MESH_FLAG_CAST_SHADOW) if sch else {}))); H.append((ix['CHASSIS'],f'{N}.{nm}'))
            P[f'Art/W3D/{N}.W3D']=w.write([w.hierarchy(N,piv)]+M+[w.hlod(N,N,H)])
            if schnee: continue
            # Nachtlichter: eigenes Modell ueber dem Werk
            N=f'JCPWERK{fa}_'+['','D','E'][d]+'N'; piv,ix,_=baum({'CHASSIS':(None,(0,0,0))}); M,H=[],[]; G={}
            for s in a:
                if s.stil in LICHT: G.setdefault(('fenster',0) if s.stil=='fenster' else (s.stil,tuple(s.k.get('farbe',(255,232,170)))),[]).append(s)
            for i,((st,fb),S) in enumerate(G.items()):
                V,No,U,Fl=netz(S)
                if st=='fenster': U=np.concatenate([np.array([s.UV[j//s.P.shape[1],j%s.P.shape[1]] for t in s.dreiecke() for j in [q[0]*s.P.shape[1]+q[1] for q in t]] if not s.glatt else s.UV.reshape(-1,2))*(s.k.get('n',4),1) for s in S]); m,t=w.vertex_material('licht',diffuse=(0,0,0),ambient=(0,0,0),emissive=(255,255,255)),dict(texture='JCPFENST.tga')
                else: m,t=w.vertex_material('licht',diffuse=(0,0,0),ambient=(0,0,0),emissive=(84,180,255) if st=='uran' else (255,226,160) if st=='nachtlicht' else fb),{}
                nm=f'LICHT{i+1:02}'; M.append(w.mesh(N,nm,(um(V)+No*.09).tolist(),No.tolist(),U.tolist(),Fl,m,**t)); H.append((ix['CHASSIS'],f'{N}.{nm}'))
            V,No,U,Fl,C=[],[],[],[],[]
            for x,y,z,r,f in L: n0=len(V); V+=[(x-r,y-r,z),(x+r,y-r,z),(x+r,y+r,z),(x-r,y+r,z)]; No+=[(0,0,1)]*4; U+=[(0,1),(1,1),(1,0),(0,0)]; Fl+=[(n0,n0+1,n0+2),(n0,n0+2,n0+3)]; C+=[(*(q*.62*(1-.25*d) for q in f),255)]*4
            M.append(w.mesh(N,'SCHEIN',V,No,U,Fl,w.vertex_material('schein',diffuse=(255,)*3,emissive=(0,0,0)),shader=w.SHADER_ADDITIVE,texture='JCPSCHEIN.tga',colors=C)); H.append((ix['CHASSIS'],f'{N}.SCHEIN')); P[f'Art/W3D/{N}.W3D']=w.write([w.hierarchy(N,piv)]+M+[w.hlod(N,N,H)])
    return P
def fensterbild():
    y,x=np.mgrid[-1:1:64j,-1:1:64j]; I=np.ones((64,64,3))*c((255,206,120))*(1.0-.35*(y+1)/2)[...,None]; I[(np.abs(x)>.84)|(np.abs(y)>.84)|(np.abs(y)<.05)]=c((60,40,24)); return np.clip(I,0,255).astype(np.uint8)
def scheinbild(): y,x=np.mgrid[-1:1:64j,-1:1:64j]; g=np.clip(1-np.hypot(x,y),0,1)**1.8*255; return np.dstack([g]*3).astype(np.uint8)
# ---------------------------------------------------------------- Symbole
TON=dict(C=((74,108,120),(226,206,150)),P=((52,62,76),(176,186,194)),I=((120,58,40),(240,190,110)),N=((40,84,112),(190,226,236)))
def grund(b,h,fa,seed):
    """Himmel in der Farbe des Generals, davor die Umrisse eines Stahlwerks"""
    r=np.random.default_rng(seed); y=np.linspace(0,1,h)[:,None,None]; o,u=map(c,TON[fa]); I=np.broadcast_to(o*(1-y)+u*y,(h,b,3)).astype(float).copy(); I*=(.86+.28*rauschen(r,h,b,h/5,4))[...,None]; xx=np.arange(b)
    for t,f in((.60,.72),(.70,.50)):
        k=np.zeros(b)
        for _ in range(9):
            m,q=r.uniform(0,b),r.uniform(.03,.09)*b; art=r.integers(3); H=r.uniform(.05,.14)
            if art==0: k=np.maximum(k,np.where(np.abs(xx-m)<q*.16,H*2.2,0))                    # Schornstein
            elif art==1: k=np.maximum(k,np.where(np.abs(xx-m)<q*1.4,H*(.7+.3*((xx-m)%(q*.5))/(q*.5)),0))      # Saegezahn
            else: k=np.maximum(k,np.where(np.abs(xx-m)<q,H*1.3-.05*np.abs(xx-m)/q,0))
        M=np.arange(h)[:,None]>h*(t-k[None,:]); I[M]=I[M]*.2+(o*.4+u*.25)*f*.9
    q=np.arange(h)>h*.72; I[q]=(o*.5+u*.28)*(.75+.4*rauschen(r,h,b,h/9,3)[q][...,None]); return I
def symbol(q):
    n,i=q; s=3; G=(255,0,255)
    if n=='abtasten':      # Radarabtastung: gruener Schirm mit rotem Stern
        h,b=F[1]*s,F[0]*s; y,x=np.mgrid[:h,:b]; X,Y=(x-b/2)/(h*.47),(y-h/2)/(h*.47); r=np.hypot(X,Y); a=np.arctan2(-Y,X); I=np.ones((h,b,3))*c((30,40,38)); k=r<1; I[k]=c((10,52,34)); L=(np.abs(r%.25-.0)<.012)|(np.abs(X)<.006)|(np.abs(Y)<.006); I[k&L]=c((52,150,92)); z=((a-.9)%(2*math.pi))/(2*math.pi); I+=(k*np.clip(1-z*3.2,0,1)**1.6)[...,None]*c((40,190,110))
        for px,py in((.45,.2),(-.3,.5),(-.55,-.25),(.2,-.6)): I+=(np.exp(-((X-px)**2+(Y-py)**2)/.0016))[...,None]*c((255,90,60))
        I[(r>=1)&(r<1.05)]=c((206,164,70)); V=I
    else:
        if n[:5]=='werk+': fa=n[-1]; a,te,A,B,K,L,aus,D=fertig_werk(fa,2048); N=[(*netz(a),np.clip(255*(A/255.)**.88*1.25,0,255),(1,1,1)),(*netz(te),B,(.84,.14,.10))]; k=dict(winkel=36,neig=30,zoom=1.30)
        else: fa=ALLE[n][1]; N=netze(fertig(n,G=1024),(.84,.14,.10)); k=dict(winkel=dict(trommler=52,geiger=30,lauscher=34,titan=34,marsch=36).get(n,40),neig=24,zoom=1.14)
        V=vorschau(N,B=F[0]*s,H=F[1]*s,grund=G,**k).astype(float); m=(V==c(G)).all(2); V=V*1.08; V[m]=grund(F[0]*s,F[1]*s,fa,i+3)[m]
    V=V.reshape(F[1],s,F[0],s,3).mean((1,3)); y,x=np.mgrid[-1:1:F[1]*1j,-1:1:F[0]*1j]; return np.clip(V*1.06*(1.04-.22*(x*x+y*y))[...,None],0,255)
def teil(q):
    import time; t=time.time(); P=symbol(q[1:]) if q[0]=='s' else werkmodell(*q[1:]) if q[0]=='w' else modell(*q[1:]); print(q,'%.0f s'%(time.time()-t),flush=True); return P
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor; from terrainhd import write_png
    A=[('s',n,i) for i,n in enumerate(SYMBOLE)]; A+=[('m',n,d) for n in ALLE for d in(0,1)]+[('m',n,0) for n in GESCHOSS]+[('w',f,s) for f in 'CPIN' for s in(0,1)] if 'symbole' not in sys.argv[2:] else []; P={}; I=np.zeros((1024,2048,3),np.uint8)
    with ProcessPoolExecutor(3) as ex:
        for q,L in zip(A,ex.map(teil,A)):
            if q[0]=='s': y,x=q[2]//8*256,q[2]%8*256; I[y:y+F[1],x:x+F[0]]=L
            else: P.update(L)
    write_png('D:/ZH-Messung/china/panzer/symbole.png',np.ascontiguousarray(I))
    if len(P): P.update({'Art/Textures/JCPSYMB.tga':tga(I),'Art/Textures/JCPKETTE.tga':tga(kettenbild(128)),'Art/Textures/JCPFENST.tga':tga(fensterbild()),'Art/Textures/JCPSCHEIN.tga':tga(scheinbild())}); big(P,sys.argv[1])
