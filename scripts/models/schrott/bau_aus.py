"""Schreibt die Bauwerke des Schrottbarons ins Spielformat:  bau_aus.py bau NAME ... | symbole | pack
Namen: <Name>[_D|_E|_S|_DS|_ES] (beschaedigt, fast zerstoert, Schnee), <Name>_N Lichter bei Nacht, <Name>_<Bewegung> je eine Bewegung.
Bewegungen haben dieselbe Knochenliste wie das Bauwerk in allen Zustaenden."""
import sys,time,pickle
from bau_schrott import *
import bau_modelle; from terrainhd import down2,write_png
sys.path.insert(0,'D:/ZH-Messung/modelle-hd'); import bcenc_fast; sys.path.pop(0); from ausgabe import dds,tga,big; w=form.w
ARB='D:/ZH-Messung/general/arb_bauten'; ZIEL='D:/ZH-Messung/general/big'; BILD='D:/ZH-Messung/general/bilder'
BAUTEN=['JSBZENT','JSBPRESS','JSBNACH','JSBKAS','JSBWERK','JSBBASAR','JSBFLAK','JSBPANZ','JSBWALL','JSBSCHL']; TEILE=[f'JSBTEIL{i}' for i in range(1,6)]
SEED=lambda n:(BAUTEN+TEILE).index(n)*3+101
RM=lambda q:A_([[1-2*(q[1]**2+q[2]**2),2*(q[0]*q[1]-q[2]*q[3]),2*(q[0]*q[2]+q[1]*q[3])],[2*(q[0]*q[1]+q[2]*q[3]),1-2*(q[0]**2+q[2]**2),2*(q[1]*q[2]-q[0]*q[3])],[2*(q[0]*q[2]-q[1]*q[3]),2*(q[1]*q[2]+q[0]*q[3]),1-2*(q[0]**2+q[1]**2)]])
def stellung(B,anim,bild):
    """Teile in der Haltung eines Bildes einer Bewegung (nur fuer Vorschau und Symbole)"""
    K=B.anim[anim][1]; M={}
    def lage(k):
        if k not in M:
            p,e=B.knochen[k]; R0,t0=lage(e) if e else (np.eye(3),np.zeros(3)); pe=A_(B.knochen[e][0],float) if e else np.zeros(3); d=A_(p,float)-pe; R=np.eye(3)
            for art,W in K.get(k,()):
                if art=='Q': R=RM(W[bild])
                else: d=d+W[bild]*np.eye(3)['XYZ'.index(art)]
            M[k]=(R0@R,R0@d+t0)
        return M[k]
    O=[]
    for s in B.S:
        if s.knochen in B.knochen: R,t=lage(s.knochen); s=copy.copy(s); s.P=(s.P-A_(B.knochen[s.knochen][0]))@R.T+t; s.N=s.N@R.T
        O.append(s)
    return O
def sacken(V,B,seed):
    """fast zerstoert: das Bauwerk sackt ungleich ein und lehnt sich; haengt nur vom Ort ab, damit nichts auseinanderreisst"""
    V=A_(V,float).copy(); r=np.random.default_rng(seed); x,y=V[:,0],V[:,1]; f=sum(np.sin((x*math.cos(a)+y*math.sin(a))*k+p) for a,k,p in zip(r.uniform(0,6.3,6),r.uniform(.05,.12,6),r.uniform(0,6.3,6)))/2.6
    g=np.clip(.66-.26*f,.34,.96); h=np.clip(V[:,2]-1.,0,None); m=np.clip(h/10,0,1)
    for a,b,R in B.fest: q=np.clip((np.hypot(x-a,y-b)-R)/7,0,1); g=1-(1-g)*(.12+.88*q); m=m*(.1+.9*q)
    V[:,2]-=h*(1-g); V[:,0]+=m*2.1*np.sin(y*.17+V[:,2]*.2+seed); V[:,1]+=m*2.1*np.sin(x*.15+1.1+V[:,2]*.19); return V
def zerstoeren(B,seed):
    """Einschussloecher mit aufgebogenen Raendern und Truemmer; nur in den beschaedigten Zustaenden zu sehen"""
    r=np.random.default_rng(seed); W=[s for s in B.S if s.stil in('flugo','flug','schiff','well','cont','rost','lack','beton','panzer') and min(s.gr)>6 and s.knochen=='CHASSIS']; O=[]
    if W:
        g=A_([s.gr[0]*s.gr[1] for s in W]); g=np.minimum(g,700); g/=g.sum(); a_=min(22,8+len(W)//4)
        for i in range(a_):
            s=W[r.choice(len(W),p=g)]; a,b=s.P.shape[:2]; f,h=r.uniform(.12,.88)*(a-1),r.uniform(.12,.88)*(b-1); u,v=min(int(f),a-2),min(int(h),b-2); fu,fv=f-u,h-v; L=lambda M:(M[u,v]*(1-fu)+M[u+1,v]*fu)*(1-fv)+(M[u,v+1]*(1-fu)+M[u+1,v+1]*fu)*fv; p=L(s.P); n=L(s.N); n/=np.linalg.norm(n)+1e-9
            if p[2]<3 or n[2]<-.2: continue
            e=np.cross(n,(0,0,1.) if abs(n[2])<.9 else (1.,0,0)); e/=np.linalg.norm(e); q=np.cross(n,e); R=min(r.uniform(1.3,3.1),min(s.gr)*.3); k=9; ra=R*r.uniform(.7,1.15,k); w_=np.linspace(0,6.283,k,False); U=[p+n*.16+ra[j]*(math.cos(w_[j])*e+math.sin(w_[j])*q) for j in range(k)]; T=polygon(U,n,'schwarz',nichts=1)
            for j in range(k):
                if r.random()<.75: c_=(U[j]+U[(j+1)%k])/2; au=(c_-p); au/=np.linalg.norm(au); d=R*r.uniform(.35,.8); T+=blatt([[U[j],U[(j+1)%k]],[c_+au*d*.55+n*d-(U[(j+1)%k]-U[j])*.08,c_+au*d*.55+n*d+(U[(j+1)%k]-U[j])*.08]],'rost',.06,ab=.9,feld=None)
            O+=nur(T,'DE' if i<a_*.55 else 'E')
    al=np.concatenate([s.P.reshape(-1,3) for s in B.S if s.knochen=='CHASSIS']); lo,hi=al.min(0)*.82,al.max(0)*.82; H=Hoehe([s for s in B.S if s.knochen[:6]!='HAUFEN']); n=0
    for i in range(400):
        x,y=r.uniform(lo[0],hi[0]),r.uniform(lo[1],hi[1]); z=float(H(A_(x),A_(y)))
        if z>1. or n>=int(6+(hi[0]-lo[0])*(hi[1]-lo[1])/260): continue
        n+=1; w=r.integers(4); T=[lambda:platte(r.uniform(2,5),r.uniform(1.5,3.6),('rost','well')[r.integers(2)]),lambda:stab((0,0,-2),(0,r.uniform(-.6,.6),r.uniform(2,4)),.22,'rost'),lambda:kiste((0,0,0),(1.6,1.2,1.1),'beton'),lambda:platte(r.uniform(2,4),r.uniform(1.5,3),'lack',farbe=AUTOF[r.integers(10)],ab=.5)][w](); O+=nur(leg(T,(x,y,max(z,.2)+.5),z=r.uniform(0,360),x=r.uniform(60,115)),'DE' if n%2 else 'E')
    B.S+=O
hell=lambda X:X
def farbbild(X): x=X.astype(float); return np.clip(x*250/max(1,np.percentile(x[x.sum(2)>0],98)),0,255).astype(np.uint8)
TEIL=20000      # mehr als 65535 Eckverweise je Netz brechen das Spiel ab
class Modell:
    def __init__(m,N,B,bieg=None):
        m.N=N; m.kn={'ROOTTRANSFORM':(np.zeros(3),None),'CHASSIS':(np.zeros(3),'ROOTTRANSFORM')}; m.M=[]; m.H=[]; m.bieg=bieg
        for k,(p,e) in B.knochen.items(): assert len(k)<16; p=A_(p,float); m.kn[k]=((bieg(p[None])[0] if bieg else p),e or 'CHASSIS')
        m.alt={k:A_(p,float) for k,(p,_) in B.knochen.items()}; m.ix={k:i for i,k in enumerate(m.kn)}
    def netz(m,name,kn,D,mat,tex,**k):
        V,N,U,F=D
        if len(F)>TEIL:
            for j in range(0,len(F),TEIL): i,f=np.unique(F[j:j+TEIL],return_inverse=True); m.netz(name+(str(j//TEIL+1) if j else ''),kn,(V[i],N[i],U[i],f.reshape(-1,3)),mat,tex,**k)
            return
        V=V-m.alt[kn] if kn in m.alt else m.bieg(V) if m.bieg else V; U=U*(1,-1)+(0,1); assert len(V)<65536 and np.isfinite(V).all() and np.isfinite(N).all() and np.isfinite(U).all(),(m.N,name)
        m.M.append(w.mesh(m.N,name,V.tolist(),N.tolist(),U.tolist(),[tuple(f) for f in F.tolist()],w.vertex_material(mat),texture=tex,**k)); m.H.append((m.ix[kn],f'{m.N}.{name}'))
    def pivots(m): return [(k,-1 if e is None else m.ix[e],tuple(float(q) for q in(p-m.kn[e][0] if e else p)),(0,0,0,1)) for k,(p,e) in m.kn.items()]
    def datei(m): return {f'Art/W3D/{m.N}.W3D':w.write([w.hierarchy(m.N,m.pivots())]+m.M+[w.hlod(m.N,m.N,m.H)])}
def fuellen(m,S,tex,ft):
    h=0
    for kn in dict.fromkeys(s.knochen for s in S):
        A=[s for s in S if s.knochen==kn]; bo=[s for s in A if s.k.get('boden')]; t=[s for s in A if s.stil=='team']; a=[s for s in A if s.stil!='team' and not s.k.get('boden')]
        if a: m.netz('BAU' if kn=='CHASSIS' else kn,kn,netz(a),'blech',tex,attrs=w.MESH_FLAG_CAST_SHADOW)
        if bo: m.netz('BODEN',kn,netz(bo),'boden',tex)
        if t: h+=1; m.netz(f'HOUSECOLOR{h:02d}',kn,netz(t),'farbe',ft)
def mfeuer(m,kn,p,L,R):
    """verstecktes Muendungsfeuer (Netzmarke 0x3000), das die Waffe kurz einblendet"""
    P=A_([(0,-R,0),(L,-R,0),(L,R,0),(0,R,0),(0,0,-R),(L,0,-R),(L,0,R),(0,0,R)],float)+p; U=A_([(0,1),(0,0),(1,0),(1,1)]*2,float); m.netz(kn,kn,(P,np.tile((0,0,1.),(8,1)),U*(1,-1)+(0,1.),A_([(0,1,2),(0,2,3),(4,5,6),(4,6,7)])),'feuer','EXTnkMzl01.tga',attrs=0x3000,shader=w.SHADER_ADDITIVE)
def nacht(N,B):
    """Lichthoefe am Boden, Glanz um Gluehbirnen, Feuertonnen und Scheinwerfer; addierend"""
    m=Modell(N,type('L',(),dict(knochen={}))()); V,U,F,C=[],[],[],[]
    def feld(P,f,s): o=len(V); V.extend(P); U.extend([(0,0),(1,0),(1,1),(0,1)]); F.extend([(o,o+1,o+2),(o,o+2,o+3)]); C.extend([tuple(s*x for x in f)+(255,)]*4)
    for i,(x,y,z,R,f) in enumerate(B.licht): z=max(z,.36)+.12+.01*i; feld([(x-R,y-R,z),(x+R,y-R,z),(x+R,y+R,z),(x-R,y+R,z)],f,.55)
    for x,y,z,R,f in B.birnen:
        feld([(x-R,y-R,z),(x+R,y-R,z),(x+R,y+R,z),(x-R,y+R,z)],f,.5); a=R*.707
        for v in(-1,1): P=[(x-a,y-a*v,z-R),(x+a,y+a*v,z-R),(x+a,y+a*v,z+R),(x-a,y-a*v,z+R)]; feld(P,f,.32); feld(P[::-1],f,.32)
    if not V: return {}
    m.netz('LICHT','CHASSIS',(A_(V,float),np.tile((0,0,1.),(len(V),1)),A_(U,float),A_(F)),'schein','JSBSCHEIN.tga',shader=w.SHADER_ADDITIVE,colors=C); return m.datei()
ZUST=('','D','E','S','DS','ES')
def bauen(n):
    t0=time.time(); B=bau_modelle.baue(n); teil=n in TEILE; P={}; sd=SEED(n)
    if not teil: zerstoeren(B,sd)
    if n in('JSBFLAK','JSBPANZ'):
        for k in [k for k in B.knochen if k.startswith('MUZZLE')]: B.knochen[k.replace('MUZZLE','MUZZLEFX')]=(B.knochen[k][0],k)
    a=[s for s in B.S if s.stil!='team']; b=[s for s in B.S if s.stil=='team']; G=bau_modelle.GROSS(n); at=Atlas(a,G); ho=Hoehe([s for s in B.S if s.knochen[:6] not in('HAUFEN',) and not hasattr(s,'nur') and s.knochen in('CHASSIS','TURRET')]); X={}
    for z in(('','S') if teil else ('','D','S','DS')): x=at.male(sd,.85 if 'D' in z else 0,'S' in z,ho); X[z]=x; P[f'Art/Textures/{n}{"_"+z if z else ""}.dds']=dds(x if not z or G<1024 else np.clip(down2(x.astype(np.float32)),0,255).astype(np.uint8))
    if b: P[f'Art/Textures/{n}g.tga']=tga(farbbild(Atlas(b,256 if G>512 else 128).male(sd+1)))
    stat={}
    for z in(('','S') if teil else ZUST):
        d='E' if 'E' in z else 'D' if 'D' in z else 'H'; bi=(lambda V:sacken(V,B,sd)) if d=='E' else None; e='_'+z if z else ''; m=Modell(n+e,B,bi); fuellen(m,[s for s in B.S if d in getattr(s,'nur','HDE')],n+e.replace('E','D')+'.tga',n+'g.tga')
        for k in B.knochen:
            if k.startswith('MUZZLEFX'): mfeuer(m,k,m.alt[k],9.,2.6)
        P.update(m.datei())
        if not z: heil=m
    for k,(bilder,K) in B.anim.items():
        N=f'{n}_{k}'; C=dict(Q=w.ANIM_CHANNEL_Q,X=w.ANIM_CHANNEL_X,Y=w.ANIM_CHANNEL_Y,Z=w.ANIM_CHANNEL_Z); P[f'Art/W3D/{N}.W3D']=w.write([w.hierarchy(N,heil.pivots()),w.animation(N,N,bilder,30,[(heil.ix[kn],C[c_],[tuple(map(float,q)) if c_=='Q' else float(q) for q in W]) for kn,L in K.items() for c_,W in L])])
    if not teil: P.update(nacht(n+'_N',B))
    V,_,_,F=netz([s for s in a+b if 'H' in getattr(s,'nur','HDE')]); mn,mx=V.min(0),V.max(0); info=dict(tri=len(F),mn=mn,mx=mx,kn=B.knochen,anim={k:v[0] for k,v in B.anim.items()})
    pickle.dump((P,info),open(f'{ARB}/{n}.p','wb')); print(n,len(F),'Dreiecke, x %.0f..%.0f y %.0f..%.0f z %.0f'%(mn[0],mx[0],mn[1],mx[1],mx[2]),'%.1f MB'%(sum(map(len,P.values()))/1e6),'Pkt/E %.1f'%at.D,'%.0fs'%(time.time()-t0),flush=True)
def packen_():
    L=[]; y,x=np.mgrid[:64,:64]; r=np.hypot(x-31.5,y-31.5)/31.5; s=(np.clip(1-r,0,1)**1.8*255).astype(np.uint8); Z={'Art/Textures/JSBSCHEIN.tga':tga(np.dstack([s]*3))}
    for n in BAUTEN+TEILE+['SYMBOLE']: P=pickle.load(open(f'{ARB}/{n}.p','rb'))[0]; L.append((sum(map(len,P.values())),n,P))
    T=[[0,Z,['SCHEIN']]]
    for g,n,P in sorted(L,key=lambda l:-l[0]):
        t=next((t for t in T if t[0]+g<124e6),None)
        if t is None: t=[0,{},[]]; T.append(t)
        t[0]+=g; t[1].update(P); t[2].append(n)
    for i,(g,P,N) in enumerate(T): big(P,f'{ZIEL}/SchrottBauten{i+1 if i else ""}.big'); print(' '.join(N))
if __name__=='__main__':
    if sys.argv[1]=='bau': [bauen(n) for n in sys.argv[2:]]
    if sys.argv[1]=='symbole': import bau_symbole; bau_symbole.blatt_(sys.argv[2:])
    if sys.argv[1]=='pack': packen_()
