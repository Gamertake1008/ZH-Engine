"""Schreibt Chinas Gebaeude ins Spielformat:  python bauten_aus.py bau [CC+C ...] ; python bauten_aus.py pack
Namen: JCB<Bau><Fassung>[_D|_E|_S|_DS]  Gebaeude (Bau CC BA WF AF PC SC PP BU GC ST IC NM, SW = nur Aufruestung; Fassung C P I N)
       ..._N Lichter bei Nacht, ...<T|K|R|A|B|C|H|J|M>[_D|_S|_DS] bewegliche Teile, ..._A/_B/_L Bewegungen, ...U[_E] Aufruestung
Die Logik-Knochen (Ausgaenge, Docks, Rollbahnen, Schussluken ...) kommen beim Bauen aus den Originalmodellen der .big."""
import sys,os,re,struct,pickle,time
from bauten import *; import stil,bauten_auflage; w=form.w
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','renderer','effecthd')); from ausgabe import dds,tga,big; import lesen; from terrainhd import down2      # nur Dateiformate
ARB='D:/ZH-Messung/china/bauten/aus'; ORIG='D:/ZH-Messung/china/bauten'
NAME=dict(CC='CommandCenter',BA='Barracks',WF='WarFactory',AF='Airfield',PC='PropagandaCenter',SC='SupplyCenter',PP='PowerPlant',BU='Bunker',GC='GattlingCannon',ST='SpeakerTower',IC='InternetCenter',NM='NuclearMissileLauncher'); BAUTEN=list(NAME); V_=dict(C='',P='Tank_',I='Infa_',N='Nuke_')
KLEIN=('BU','GC','ST','SW')
# ---------------------------------------------------------------- Knochen des Originals
def rm(q): x,y,z,s=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*s),2*(x*z+y*s)],[2*(x*y+z*s),1-2*(x*x+z*z),2*(y*z-x*s)],[2*(x*z-y*s),2*(y*z+x*s),1-2*(x*x+y*y)]])
def qm(a,b): x,y,z,s=a; X,Y,Z,S=b; return (s*X+x*S+y*Z-z*Y,s*Y-x*Z+y*S+z*X,s*Z+x*Y-y*X+z*S,s*S-x*X-y*Y-z*Z)
def knochen(m):
    """{NAME: (Ort, Quaternion)} im Modellraum"""
    A={}; L=[]
    for i,_,b in lesen.chunks(lesen.datei(m+'.w3d')):
        if i==0x100:
            for j,_,q in lesen.chunks(b):
                if j==0x102:
                    for k in range(0,len(q),60):
                        p,*f=struct.unpack('<i10f',q[k+16:k+60]); t,r=np.array(f[:3]),tuple(f[6:])
                        if p>=0: P,Q=L[p]; t,r=P+rm(Q)@t,qm(Q,r)
                        L.append((t,r)); A[lesen.z(q[k:k+16]).upper()]=(t,r)
    return A
ZUST=('','D','E','S','DS')
def zustand(s): a=s.upper().split(); d='E' if {'REALLYDAMAGED','RUBBLE'}&set(a) else 'D' if 'DAMAGED' in a else ''; return ('DS' if d else 'S') if 'SNOW' in a else d
def gebraucht(n,f):
    """-> {Zustand: (Originalmodelle, benutzte Knochen, Teilchenknochen)}, gelesen aus dem Hauptmodul"""
    t=open(f'{ORIG}/{V_[f]}{NAME[n]}.txt').read(); d=re.search(r'^  Draw\b.*?^  End\b',t,re.S|re.M|re.I)[0]; R={z:([],[],[]) for z in ZUST}
    for kopf,rumpf in re.findall(r'^ *((?:Default)?ConditionState[^\n]*)\n(.*?)^ *End\b',d,re.S|re.M|re.I):
        m=re.search(r'^\s*Model\s*=\s*(\S+)',rumpf,re.M|re.I)
        if not m or m[1].upper()=='NONE': continue
        z=zustand(kopf.split('=')[-1] if '=' in kopf else ''); a=R[z]; a[0].append(m[1])
        for x,k in re.findall(r'^\s*(\w*Bone|Turret\w*)\s*=\s*(?:PRIMARY\s+|SECONDARY\s+)?(\S+)',rumpf,re.M|re.I): (a[2] if x.lower()=='particlesysbone' else a[1]).append(k.upper())
    for k in re.findall(r'^\s*ExtraPublicBone\s*=\s*(\S+)',d,re.M|re.I): [R[z][1].append(k.upper()) for z in ZUST]
    return {z:tuple(list(dict.fromkeys(x)) for x in a) for z,a in R.items()}
# ---------------------------------------------------------------- Schnee, Verfall
_male=form.male; SCHNEE=[0.]
KEIN=('piste','uran','leuchte','glut','laterne','bildschirm','schwarz')
def male_(st,H,B,D,pos,nor,maske,rng,schaden=0):
    I=_male(st,H,B,D,pos,nor,maske,rng,schaden*.22)
    if schaden:     # Russ: weiche grosse Brandstellen, fein ausgefranst, mit hellerem Rand, statt harter Flecken
        g=rauschen(rng,H,B,max(4,D*7),3); f=rauschen(rng,H,B,max(3,D*1.3),4); q=np.clip((g*.62+f*.38-.44)*4.2,0,1)[...,None]; I=I*(1-.30*schaden*np.clip(q*3,0,1)*(1-q)); I=I*(1-q*.86*schaden)+np.array((26,21,18.))*q*.86*schaden
    if not SCHNEE[0]: return I
    n=nor[...,2] if nor is not None else np.zeros((H,B)); r1=rauschen(rng,H,B,max(3,D*2.6)); r2=rauschen(rng,H,B,max(2,D*.6),3); boden=pos[...,2]<1.
    q=np.clip((n-.30)*2.6,0,1)*np.where(boden,np.clip((r1-.36)*4,0,.92),np.clip(.55+(r1-.3)*2.2,0,1))+np.clip(.16-np.abs(n),0,1)*np.clip((r2-.62)*4,0,1)*1.2; q=np.clip(q,0,.94)*(0.35 if st.stil in KEIN else 1)
    hell=np.clip(I.mean(2,keepdims=True)/np.maximum(1,I.mean()),.72,1.16); return I*(1-q[...,None])+q[...,None]*np.array((226,232,242.))*(.90+.10*r2[...,None])*(.72+.28*hell)
form.male=male_
def verfall(V,fest,seed):
    """fast zerstoert: das Bauwerk sackt ungleich zusammen; nur vom Ort abhaengig, damit Auflage und Knochen mitgehen"""
    V=np.asarray(V,float).copy(); 
    if not len(V): return V
    r=np.random.default_rng(seed); g=np.zeros(len(V))
    for _ in range(7): a=r.uniform(0,2*math.pi); k=r.uniform(.05,.13); g+=np.sin((V[:,0]*math.cos(a)+V[:,1]*math.sin(a))*k+r.uniform(0,6.3))
    g=np.clip(.70-.17*g,.30,1.); h=np.clip(V[:,2]-.8,0,None); m=np.clip(h/9,0,1)
    for x,y,R in fest: q=np.clip((np.hypot(V[:,0]-x,V[:,1]-y)-R)/6,0,1); g=1-(1-g)*q; m=m*q
    V[:,2]-=h*(1-g); V[:,0]+=m*1.8*np.sin(V[:,1]*.19+V[:,2]*.23); V[:,1]+=m*1.8*np.sin(V[:,0]*.16+1.3+V[:,2]*.21); return V
hell=lambda A:np.clip(255*(A/255.)**.92*1.17,0,255)
def farbbild(B): x=B.astype(float); return np.clip(x*255/max(1,np.percentile(x,99.5)),0,255).astype(np.uint8)
FEUER_V=lambda L,R:[[(0,-R,0),(L,-R,0),(L,R,0),(0,R,0)],[(0,0,-R),(L,0,-R),(L,0,R),(0,0,R)]]
TEIL=20000
class Modell:
    """sammelt Knochen und Netze; Knochen: Name -> (Ort, Quaternion, Elternname)"""
    def __init__(s,N): s.N=N.upper(); s.piv=[('ROOTTRANSFORM',np.zeros(3),(0,0,0,1),None)]; s.M=[]; s.H=[]; s.anim=[]
    def kn(s,k,p,q=(0,0,0,1),e='ROOTTRANSFORM'):
        k=k.upper()
        if k not in s.namen(): assert len(k)<=15,k; s.piv.append((k,np.array(p,float),tuple(q),e))
    def namen(s): return {p[0]:i for i,p in enumerate(s.piv)}
    def netz(s,name,kn,D,mat,tex,biegen=None,**k):
        V,No,U,F=D; F=np.asarray(F)
        if len(F)>TEIL:         # ein Netz mit mehr als 65535 Eckverweisen laesst das Spiel abbrechen
            for j in range(0,len(F),TEIL): k_,f_=np.unique(F[j:j+TEIL],return_inverse=True); s.netz(name+(str(j//TEIL+1) if j else ''),kn,(V[k_],No[k_],U[k_],f_.reshape(-1,3)),mat,tex,biegen,**k)
            return
        F=[tuple(int(x) for x in t) for t in F]; i=s.namen()[kn]; _,p,q,_e=s.piv[i]; R=rm(q); V=V+(biegen(p[None])[0]-p) if biegen and kn not in('CHASSIS','ROOTTRANSFORM') else biegen(V) if biegen else V
        p=biegen(p[None])[0] if biegen and kn not in('CHASSIS','ROOTTRANSFORM') else p
        V=(V-p)@R; No=No@R; U=U*(1,-1)+(0,1); assert len(V)<65536 and np.isfinite(V).all() and np.isfinite(No).all(),(s.N,name); s.M.append(w.mesh(s.N,name,V.tolist(),No.tolist(),U.tolist(),F,w.vertex_material(mat),texture=tex,**k)); s.H.append((i,f'{s.N}.{name}'))
    def pivots(s,biegen=None):
        I=s.namen(); L=[]; ab=lambda j:(biegen(s.piv[j][1][None])[0] if biegen and j else s.piv[j][1])
        for j,(k,p,q,e) in enumerate(s.piv):
            if e is None: L.append((k,-1,(0,0,0),(0,0,0,1))); continue
            i=I[e]; Q=s.piv[i][2]; L.append((k,i,tuple(float(x) for x in rm(Q).T@(ab(j)-ab(i))),tuple(float(x) for x in qm((-Q[0],-Q[1],-Q[2],Q[3]),q))))
        return L
    def datei(s,biegen=None): return {f'Art/W3D/{s.N}.W3D':w.write([w.hierarchy(s.N,s.pivots(biegen))]+s.M+[w.hlod(s.N,s.N,s.H)])}
    def bewegung(s,N,bilder,k):
        I=s.namen(); C={'Q':w.ANIM_CHANNEL_Q,'X':w.ANIM_CHANNEL_X,'Y':w.ANIM_CHANNEL_Y,'Z':w.ANIM_CHANNEL_Z}; N=N.upper(); return {f'Art/W3D/{N}.W3D':w.write([w.hierarchy(N,s.pivots()),w.animation(N,N,bilder,30,[(I[a],C[c_],[tuple(float(y) for y in x) if c_=='Q' else float(x) for x in W]) for a,v in k.items() for c_,W in v])])}
def fuelle(m,S,tex,ftex,bi=None,vor=''):
    """Stuecke nach Knochen: Boden (ohne Schatten), Koerper, Spielerfarbe"""
    flach=lambda q:q.knochen not in m.namen() and np.ptp(q.P[...,2])<.05 and q.P[...,2].max()<.7; ort=lambda q:q.knochen if q.knochen in m.namen() else 'CHASSIS'
    for kn in dict.fromkeys(ort(s) for s in S):
        A=[s for s in S if ort(s)==kn and s.stil!='team']; b=[s for s in A if flach(s)]; a=[s for s in A if not flach(s)]; t=[s for s in S if ort(s)==kn and s.stil=='team']
        if a: m.netz(kn if kn!='CHASSIS' else 'BAU',kn,netz(a),'blech',tex,bi,attrs=w.MESH_FLAG_CAST_SHADOW)
        if b: m.netz('BODEN',kn,netz(b),'boden',tex,bi)
        if t: m.netz('HOUSECOLOR%02d'%(1+sum('HOUSECOLOR' in h[1] for h in m.H)),kn,netz(t),'farbe',ftex,bi)
def blitz(m,kn,L,R):
    V=[];U=[];F=[]
    for q in FEUER_V(L,R): o=len(V); V+=q; U+=[(0,1),(0,0),(1,0),(1,1)]; F+=[(o,o+1,o+2),(o,o+2,o+3)]
    p,q=m.piv[m.namen()[kn]][1:3]; V=np.array(V,float)+p; m.netz(kn,kn,(V,np.tile((0,0,1.),(len(V),1)),np.array(U)*(1,-1)+(0,1.),F),'feuer','EXTnkMzl01.tga',attrs=0x3000,shader=w.SHADER_ADDITIVE)
def glanz(m,L):
    """Leuchtendes (Knochen, (Punkte, UV, Dreiecke), Textur, Farbe), addierend gezeichnet"""
    for i,(kn,(V,U,F),tex,f) in enumerate(L): m.netz(f'GLANZ{i}',kn,(np.array(V,float),np.tile((0,0,1.),(len(V),1)),np.array(U,float),F),'glanz',tex,shader=w.SHADER_ADDITIVE,colors=[(*f,255)]*len(V))
def dachhoehe(S):
    """-> Funktion (x,y) -> Hoehe der obersten Flaeche"""
    T=np.concatenate([np.stack([s.P[q] for t in s.dreiecke() for q in t]).reshape(-1,3,3) for s in S if s.knochen=='CHASSIS' or s.knochen in('TURRET','TURRETEL')]); a,b,d=T[:,0],T[:,1],T[:,2]; D=(b[:,1]-d[:,1])*(a[:,0]-d[:,0])+(d[:,0]-b[:,0])*(a[:,1]-d[:,1]); ok=np.abs(D)>1e-9; a,b,d,D=a[ok],b[ok],d[ok],D[ok]
    def h(x,y):
        u=((b[:,1]-d[:,1])*(x-d[:,0])+(d[:,0]-b[:,0])*(y-d[:,1]))/D; v=((d[:,1]-a[:,1])*(x-d[:,0])+(a[:,0]-d[:,0])*(y-d[:,1]))/D; g=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6); return float((u*a[:,2]+v*b[:,2]+(1-u-v)*d[:,2])[g].max()) if g.any() else 0.
    return h
def nacht(N,B,f):
    """Lichthoefe am Boden und Widerschein auf den Waenden"""
    m=Modell(N); m.kn('CHASSIS',(0,0,0)); V=[];U=[];F=[];C=[]
    def feld(P,f_,st):
        o=len(V); V.extend(P); U.extend([(0,0),(1,0),(1,1),(0,1)]); F.extend([(o,o+1,o+2),(o,o+2,o+3)]); C.extend([tuple(st*x for x in f_)+(255,)]*4)
    for x,y,z,R,f_ in B.licht: R=R*1.25; z=max(z,.5)+.12; feld([(x-R,y-R,z),(x+R,y-R,z),(x+R,y+R,z),(x-R,y+R,z)],f_,.62)
    fw=dict(C=(255,140,70),P=(255,170,80),I=(255,120,60),N=(150,215,255))[f]
    for x,y,lx,ly,z,h,tor,n in B.wand:
        if h<4: continue
        for s,(p,q,o) in seiten_(x,y,lx,ly).items():
            L=ly if s in'xX' else lx; k=max(1,round(L/16)); a=c((*rechts_(o)[0][:2],0.))
            for i in range(k):
                u,v=auf_(p,q,i/k,(i+1)/k); u,v=c((*u,0.)),c((*v,0.)); P=[u+a*1.5+(0,0,z),v+a*1.5+(0,0,z),v+a*(1.5-n*.8)+(0,0,z+h*.95),u+a*(1.5-n*.8)+(0,0,z+h*.95)]
                feld(P if np.cross(P[1]-P[0],P[3]-P[0])@a>0 else [P[1],P[0],P[3],P[2]],fw,.42)
    if V: m.netz('LICHT','CHASSIS',(np.array(V,float),np.tile((0,0,1.),(len(V),1)),np.array(U,float),F),'schein','JCBSCHEIN.tga',shader=w.SHADER_ADDITIVE,colors=C)
    return m.datei()
def fertig_(S,G,seed,schaden,schnee):
    SCHNEE[0]=float(schnee); a=[s for s in S if s.stil!='team']; b=[s for s in S if s.stil=='team']; X,D=atlas(a,G,seed,schaden,rand=2); Y=atlas(b,256,seed+1,0,rand=2)[0] if b else None; SCHNEE[0]=0.; return X,Y
def gebaeude(q):
    try: return gebaeude_(q)
    except Exception: import traceback; print('FEHLER',q,traceback.format_exc(),flush=True)
def gebaeude_(q):
    n,f=q; t0=time.time(); P={}; N0=f'JCB{n}{f}'; sd=BAUTEN.index(n)*4+'CPIN'.index(f)+11 if n!='SW' else 99
    with stil.fassung(f):
        B=bau(n,f) if n!='SW' else bauten_auflage.SW(); fest=B.fest+([(0,0,14)] if n=='GC' else []); bie=lambda V:verfall(V,fest,sd); gross=1024 if n in KLEIN else 2048
        if n!='SW':
            TS=[s for T in B.teile.values() for s in T['S']]; G_=gebraucht(n,f) if not(n=='NM' and f=='N') else {z:([],[],[]) for z in ZUST}; oben=dachhoehe(B.S)
            if n=='CC': B.S+=rohr((12.6,58.6,.3),(12.6,58.6,31),.35,'gold' if f!='P' else 'stahl',7)     # Mast fuer die Fahne des Offiziersklubs
            alle_kn={}
            for z in ('','D','E','DS','S'):
                for m_ in G_[z][0]: [alle_kn.setdefault(k,v) for k,v in knochen(m_).items()]
            dach_=[(x+dx*lx*.3,y+dy*ly*.3) for x,y,lx,ly,z_,h,*_ in B.wand for dx,dy in((.3,-.6),(-.5,.5),(.6,.7),(-.7,-.6))] or [(0,0)]
            for z in ZUST:
                if n=='NM' and f=='N' and z=='E': pass
                sch='S' in z; X,Y=fertig_(B.S+TS,gross,sd,.8 if z in('D','E','DS') else 0,sch) if z!='E' else (None,None); e='_'+z if z else ''; te='_'+z.replace('E','D') if z else ''; tex=N0+te+'.tga'
                if X is not None: P[f'Art/Textures/{N0}{te}.dds']=dds(hell(X) if not z else hell(down2(X.astype(np.float32))))
                if not z and Y is not None: P[f'Art/Textures/{N0}g.tga']=tga(farbbild(Y))
                m=Modell(N0+e); m.kn('CHASSIS',(0,0,0))
                if n=='GC':
                    m.kn('TURRET',(0,0,3.91)); m.kn('TURRETEL',(-2,.03,12.31),e='TURRET')
                    for i,y in((1,4.5),(2,-4.54)): qf=(-.7071068,0,-.7071068,0); m.kn(f'BARRELS0{i}',(-1.4,y,13.57),e='TURRETEL'); m.kn(f'MUZZLE0{i}',(10.4,y,13.57),qf,'TURRETEL'); m.kn(f'MUZZLEFX0{i}',(10.4,y,13.57),e=f'MUZZLE0{i}')
                if n=='NM' and f!='N': m.kn('ROCKPOS01',B.dampf[0],(0,-.7071068,0,.7071068)); m.kn('STEAM01',B.dampf[0]); m.kn('STEAM02',B.dampf[1])
                Tz={}
                for m_ in G_[z][0]: [Tz.setdefault(k,v) for k,v in knochen(m_).items()]
                mein=m.namen(); teil=list(G_[z][2])
                for k,(p,q) in Tz.items():
                    if k in mein or k in teil or not re.fullmatch(r'[A-Z0-9_ ]{2,15}',k) or re.match(r'MESH|OBJECT|BOX|CYL|LINE|PLANE|LOFT|NGON|SHELL|RECT|HOUSECOLOR|BANNER|FENCE|ROOF|NB|SANDBAGS|GENERAL|REDLIGHT|ROOT',k): continue
                    m.kn(k,p,q)
                for k in G_[z][1]:
                    if not any(x.startswith(k) for x in m.namen()): assert k in alle_kn,(n,f,z,k); m.kn(k,*alle_kn[k])
                ra=0
                for i,k in enumerate(dict.fromkeys(teil)):
                    if k in m.namen(): continue
                    if B.rauch and (n=='PP' and k in('SMOKE01','SMOKE02') or n=='WF' and k=='SMOKE01'): p=c(B.rauch[int(k[-1])-1 if len(B.rauch)>1 else 0],float)
                    else:
                        x,y=(alle_kn[k][0][:2] if k in alle_kn else dach_[(i*3+len(k))%len(dach_)]); M_=MASS[n]; h=oben(x,y)
                        if h<1.5: x,y=dach_[(i*3+1)%len(dach_)]; h=oben(x,y)      # sonst brennt der leere Hof
                        p=c((x,y,min(h,45)+(.2 if 'FIRE' in k or 'FLAME' in k else -.4)))
                    m.kn(k,p)
                bi=bie if z=='E' else None; fuelle(m,B.S,tex,N0+'g.tga',bi)
                if n=='GC': [blitz(m,f'MUZZLEFX0{i}',9.,2.4) for i in(1,2)]
                if n=='GC' and not z: P.update(m.bewegung(N0+'_A',24,{k:[('Q',[qa((1,0,0),360*i/24) for i in range(24)])] for k in('BARRELS01','BARRELS02')}))
                P.update(m.datei(bi))
                for t,T in B.teile.items():
                    if z=='E': continue
                    m=Modell(N0+t+e); m.kn('CHASSIS',(0,0,0)); [m.kn(k,p,e=el or 'CHASSIS') for k,(p,el) in T['knochen'].items()]; fuelle(m,T['S'],tex,N0+'g.tga'); glanz(m,T.get('glanz',())); P.update(m.datei())
                    if not z: [P.update(m.bewegung(f'{N0}{t}_{a}',b,k)) for a,(b,k) in T['anim'].items()]
            P.update(nacht(N0+'_N',B,f))
        S=bauten_auflage.auflage(n,f,B); X,Y=fertig_(S,1024,sd+40,0,0); X=X if n not in KLEIN or n=='SW' else down2(X.astype(np.float32)); U=N0+'U'; P[f'Art/Textures/{U}.dds']=dds(hell(X))
        if Y is not None: P[f'Art/Textures/{U}g.tga']=tga(farbbild(Y))
        for z in('','E'):
            m=Modell(U+('_E' if z else '')); m.kn('CHASSIS',(0,0,0))
            if f=='I':
                for k,(p,el) in bauten_auflage.knochen_posten(n).items(): m.kn(k,p,e=el or 'CHASSIS')
                m.kn('DPBLITZ01',m.piv[-1][1],e='DPFEUER01')
            bi=bie if z else None; fuelle(m,S,U+'.tga',U+'g.tga',bi); blitz(m,'DPBLITZ01',5.,1.2) if f=='I' else None; P.update(m.datei(bi))
    os.makedirs(ARB,exist_ok=True); pickle.dump(P,open(f'{ARB}/{N0}.p','wb')); print(N0,'%.1f MB'%(sum(map(len,P.values()))/1e6),len(P),'%.0fs'%(time.time()-t0),flush=True); return N0
# ---------------------------------------------------------------- Symbolbilder: je Fassung 12 Gebaeude und die Aufruestung
F_=(256,204); SYMBOLE=[(n,f) for f in 'CPIN' for n in BAUTEN+['UP']]
def himmel(f,b,h):
    r=np.random.default_rng('CPIN'.index(f)+3); a,b_=dict(C=((96,34,30),(232,164,96)),P=((44,52,64),(176,120,72)),I=((58,84,76),(210,196,150)),N=((60,92,132),(206,224,236)))[f]; y=np.linspace(0,1,h)[:,None,None]; I=np.broadcast_to(c(a)*(1-y)+c(b_)*y,(h,b,3)).copy(); yy,_=np.mgrid[:h,:b]
    for t,s in((.50,.55),(.62,.38),(.76,.22)):
        k=np.zeros(b)
        for _ in range(8): m=r.uniform(0,b); q=r.uniform(.03,.08)*b; k=np.maximum(k,r.uniform(.10,.28)*np.exp(-np.abs((np.arange(b)-m)/q)**2.4))
        M=yy>h*(t-k[None,:]); I[M]=I[M]*.3+c(a)*s*1.1
    return I
def symbol(q):
    n,f=q; s=2; G=(255,0,255)
    with stil.fassung(f):
        k='CC' if n=='UP' and f=='C' else 'BU' if n=='UP' else n; B=bau(k,f); S=B.S+[x for t,T in B.teile.items() for x in T['S'] if t!='M']+(bauten_auflage.auflage(k,f,B) if n=='UP' else [])
        X,_=atlas(S,2048,5,rand=2); W=netz(S)
        if n=='UP' and f=='C': S=bauten_auflage.mast_(0,0,0,12,1.6); X,_=atlas(S,512,5,rand=2); W=netz(S)
        tm=np.zeros(0); V=vorschau([(*W,np.clip(255*(X/255.)**.86*1.3,0,255),(1,1,1))],B=F_[0]*s,H=F_[1]*s,grund=G,winkel=-34,neig=24 if n not in('AF',) else 34,zoom=1.10).astype(float)
    m=(V==np.array(G)).all(2); V[m]=himmel(f,F_[0]*s,F_[1]*s)[m]; V=V.reshape(F_[1],s,F_[0],s,3).mean((1,3)); y,x=np.mgrid[-1:1:F_[1]*1j,-1:1:F_[0]*1j]; print('Symbol',n,f,flush=True); return np.clip(V*(1.06-.24*(x*x+y*y))[...,None],0,255)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor; from terrainhd import write_png; a=sys.argv[1]
    if a=='bau':
        Q=[tuple(q.split('+')) for q in sys.argv[2:]] or [(n,f) for n in BAUTEN+['SW'] for f in 'CPIN']
        with ProcessPoolExecutor(3) as x: list(x.map(gebaeude,Q))
    if a=='symbole':
        with ProcessPoolExecutor(3) as x: L=list(x.map(symbol,SYMBOLE))
        I=np.zeros((2048,2048,3),np.uint8)
        for i,b in enumerate(L): y,x=i//8*F_[1],i%8*F_[0]; I[y:y+F_[1],x:x+F_[0]]=b
        os.makedirs(ARB,exist_ok=True); g=np.linspace(-1,1,64); r=np.hypot(g[:,None],g[None]); s=(np.clip(1-r,0,1)**1.7*255).astype(np.uint8)
        pickle.dump({'Art/Textures/JCBSYMB.tga':tga(I),'Art/Textures/JCBSCHEIN.tga':tga(np.repeat(s[...,None],3,2))},open(ARB+'/SYMBOLE.p','wb')); write_png('D:/ZH-Messung/china/bauten_symbole.png',np.ascontiguousarray(I[:1428]))
    if a=='pack':
        Z='D:/ZH-Messung/china/big/'; L=[]
        for d in sorted(os.listdir(ARB)): P=pickle.load(open(f'{ARB}/{d}','rb')); L.append((sum(map(len,P.values())),d,P))
        ges=sum(l[0] for l in L); n=int(sys.argv[2]) if len(sys.argv)>2 else math.ceil(ges/132e6); T=[{} for _ in range(n)]; G=[0]*n
        for g,d,P in sorted(L,key=lambda l:-l[0]): i=G.index(min(G)); T[i].update(P); G[i]+=g
        for i,P in enumerate(T): big(P,f'{Z}ChinaBauten{i+1 if i else ""}ZH.big'); print(i+1,'%.1f MB'%(G[i]/1e6),len(P))
