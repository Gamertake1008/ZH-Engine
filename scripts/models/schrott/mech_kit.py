"""Bewegliche Maschinen des Schrottbarons (Schrottroboter, Bluthund): eigenes starres Skelett, jede Ecke haengt an genau einem Knochen,
die ganze Maschine ist ein Netz. Gebaut wird vergroessert (Masse wie bei den Gebaeuden, damit Nieten und Bleche passen), geschrieben mit faktor.
Bewegungen: Funktion t (0..1) -> {Knochen: (Drehung 3x3, Versatz)} gegenueber der Ruhestellung; Schleifen enden mit ihrem ersten Bild."""
from bau_aus import *
import struct
I3=np.eye(3)
def ry(g): return dm(0,g,0)
def quat(R):
    t=np.trace(R)
    if t>0: s=math.sqrt(t+1)*2; q=((R[2,1]-R[1,2])/s,(R[0,2]-R[2,0])/s,(R[1,0]-R[0,1])/s,s/4)
    else:
        i=int(np.argmax(np.diag(R))); j,k=(i+1)%3,(i+2)%3; s=math.sqrt(max(1e-12,1+R[i,i]-R[j,j]-R[k,k]))*2; q=[0]*4; q[i]=s/4; q[j]=(R[j,i]+R[i,j])/s; q[k]=(R[k,i]+R[i,k])/s; q[3]=(R[k,j]-R[j,k])/s
    q=A_(q); return q/np.linalg.norm(q)
def weich(t,a=0.,b=1.): u=min(1.,max(0.,(t-a)/(b-a))); return u*u*(3-2*u)
def puls(t,a,m,b): return weich(t,a,m)*(1-weich(t,m,b))
def feder(a,b,r,w=4,d=.45,n=6,stil='stahl',**k):
    """Schraubenfeder von a nach b"""
    a,b=A_(a,float),A_(b,float); v=b-a; L=np.linalg.norm(v); v/=L; e=np.cross(v,(0,1.,0)); e/=np.linalg.norm(e); f=np.cross(v,e); T=np.linspace(0,1,w*n+1); return schlauch([a+v*L*t+r*(math.cos(2*math.pi*w*t)*e+math.sin(2*math.pi*w*t)*f) for t in T],d,stil,3,**k)
def kolben(a,b,r=.9,teil=.55,farbe='gelb'):
    """Hydraulikzylinder mit blanker Stange"""
    a,b=A_(a,float),A_(b,float); m=a+(b-a)*teil; return [dreh(a,b-a,[(0,r*.7),(.2,r),(np.linalg.norm(m-a)-.2,r),(np.linalg.norm(m-a),r*.7)],'lack',7,farbe=farbe,ab=.3,feld=None)]+stab(m,b,r*.48,'zink',6)+leg(kugel_(r*.9),b)
def kugel_(r,stil='stahl'): return [dreh((0,-r,0),(0,1,0),[(0,.02),(r*.4,r*.9),(r*1.6,r*.9),(2*r,.02)],stil,5)]
def tonne(r,h,farbe):
    """Fass mit wenigen Dreiecken, steht auf z=0"""
    return [dreh((0,0,0),(0,0,1),[(0,.02),(0,r*.9),(h*.08,r),(h*.92,r),(h,r*.9),(h,.02)],'lack',8,farbe=farbe,ab=.34,feld=None),dreh((0,0,h*.44),(0,0,1),[(0,r*.95),(h*.05,r*1.1),(h*.1,r*.95)],'lack',8,farbe=farbe,ab=.34,feld=None)]
def nabe(m,r,b,stil='stahl',n=10,**k):
    """Gelenk: Trommel quer (Achse y) mit Deckeln"""
    x,y,z=m; return [dreh((x,y-b/2,z),(0,1,0),[(0,.02),(0,r*.8),(b*.12,r),(b*.88,r),(b,r*.8),(b,.02)],stil,min(n,8),**k)]+[dreh((x,y+v*b/2,z),(0,v,0),[(0,r*.48),(.45,.02)],'zink',6) for v in(-1,1)]
class Mech(Bau):
    def __init__(b,N,faktor,seed=1): super().__init__(seed); b.N=N; b.f=faktor; b.sohle={}
    def kn(b,name,p,e=None): b.knochen[name]=(tuple(map(float,p)),e)
    def teil(b,kn,*T):
        for t in T: b.S+=an(t,kn)
    # ---------------- Haltung
    def lage(b,P):
        M={}
        for k,(p,e) in b.knochen.items():
            R0,t0=M[e] if e else (I3,np.zeros(3)); pe=A_(b.knochen[e][0]) if e else np.zeros(3); R,d=P.get(k,(I3,0)); M[k]=(R0@R,R0@(A_(p)-pe+d)+t0)
        return M
    def lokal(b,W):
        """Weltlagen -> Lagen gegen die Eltern"""
        P={}
        for k,(p,e) in b.knochen.items(): R0,t0=W[e] if e else (I3,np.zeros(3)); pe=A_(b.knochen[e][0]) if e else np.zeros(3); R,t=W[k]; P[k]=(R0.T@R,R0.T@(t-t0)-(A_(p)-pe))
        return P
    def ik(b,P,o,u,f,ziel,seite,fuss=0.):
        """Bein o-u-f in der x-z-Ebene des Rumpfes: Knoechel f auf ziel (Welt), Knie nach vorn (seite=1) oder hinten; fuss: Neigung in der Welt"""
        if f not in b.sohle: b.sohle[f]=np.concatenate([s.P.reshape(-1,3) for s in b.S if s.knochen==f])-A_(b.knochen[f][0])
        ziel=A_(ziel,float); ziel[2]=max(ziel[2],-(b.sohle[f]@ry(fuss).T)[:,2].min())      # nie im Boden
        q=lambda k:A_(b.knochen[k][0]); e=b.knochen[o][1]; R0,t0=b.lage(P)[e]; h=R0@(q(o)-q(e))+t0; d=R0.T@(A_(ziel,float)-h); a,c_=q(u)-q(o),q(f)-q(u); la,lc=math.hypot(a[0],a[2]),math.hypot(c_[0],c_[2]); quer=math.atan2(d[1]-a[1]-c_[1],-d[2]); d=A_((d[0],0,-math.hypot(d[2],d[1]-a[1]-c_[1])))
        L=min(math.hypot(d[0],d[2]),(la+lc)*.998); L=max(L,abs(la-lc)*1.05); w=math.atan2(d[0],d[2]); al=math.acos(np.clip((la*la+L*L-lc*lc)/(2*la*L),-1,1)); be=math.acos(np.clip((lc*lc+L*L-la*la)/(2*lc*L),-1,1)); w=w%(2*math.pi); to,tu=w-seite*al,w+seite*be; g=lambda v:math.atan2(v[0],v[2])%(2*math.pi)
        A,B_=math.degrees(to-g(a)),math.degrees(tu-g(c_)); K=dm(0,0,math.degrees(quer)); P[o]=(K@ry(A),0); P[u]=(ry(B_-A),0); R=b.lage(P)[u][0]; P[f]=(R.T@ry(fuss),0)
    def bewegung(b,name,n,f):
        """n Bilder, f(t)"""
        b.anim[name]=(n,[f(i/(n-1)) for i in range(n)])
    def zerfall(b,name,n,start,seed=1,wurf=(9,16),v0=14,knick=.12,halt=(),verz=.25):
        """faellt in Stuecke: jedes Teil fliegt, prallt einmal ab, bleibt auf dem Boden liegen"""
        r=np.random.default_rng(seed); W0=b.lage(start); T=n-1; G=9.81*8; V={k:np.concatenate([s.P.reshape(-1,3) for s in b.S if s.knochen==k])-A_(b.knochen[k][0]) for k in b.knochen if any(s.knochen==k for s in b.S)}; O=[{} for _ in range(n)]
        for k,(p,e) in b.knochen.items():
            if k not in V or k in halt:
                for i in range(n): R0,t0=O[i][e] if e else (I3,np.zeros(3)); O[i][k]=(R0,R0@(A_(p)-A_(b.knochen[e][0] if e else (0,0,0)))+t0)
                continue
            R0,t0=W0[k]; a=math.atan2(t0[1],t0[0]+.01)+r.uniform(-.8,.8); v=A_((math.cos(a)*r.uniform(*wurf),math.sin(a)*r.uniform(*wurf),r.uniform(.2,1.)*v0)); g=V[k]; aus=np.ptp(g,axis=0); E=[r.uniform(-70,70),r.uniform(-25,25)+(90*r.choice([-1,1]) if aus[2]>1.4*max(aus[0],aus[1]) else 0),r.uniform(-30,30)]; b0=r.uniform(0,verz)*T*(t0[2]/60); z,vz,gel=t0[2],v[2],0; x=t0.copy(); land=None
            sim=[]; 
            for i in range(n):
                s=max(0,i-b0)/30
                if i>b0: 
                    vz-=G/30; x[2]+=vz/30
                    if gel<2: x[:2]+=v[:2]/30*(1 if not gel else .45)
                q=weich(s,0,.75); R=dm(*(A_(E)*q))@R0; m=-(g@R.T)[:,2].min()
                if i>b0 and x[2]<m:
                    if vz<0 and gel<2: vz=-vz*.22; gel+=1
                    elif gel>=2: vz=0
                    x[2]=m
                x[2]=max(x[2],m); O[i][k]=(R,x.copy())
        b.anim[name]=(n,[b.lokal(q) for q in O])
    # ---------------- Ausgabe
    def gestellt(b,P):
        W=b.lage(P); O=[]
        for s in b.S: R,t=W[s.knochen]; q=copy.copy(s); q.P=(s.P-A_(b.knochen[s.knochen][0]))@R.T+t; q.N=s.N@R.T; O.append(q)
        return O
    def bemalen(b,G=1024,Gt=256,seed=3):
        for s in b.S:
            if s.stil=='lampe' and 'licht' not in s.k: s.k['licht']=(255,224,146)
            if s.stil=='zink': s.stil='stahl'; s.k={**dict(farbe='zink',ab=.16),**s.k}
        a=[s for s in b.S if s.stil!='team']; t=[s for s in b.S if s.stil=='team']; A=Atlas(a,G); ho=Hoehe(b.S); b.bild=A.male(seed,0,0,ho); b.dichte=A.D; b.tb=Atlas(t,Gt).male(seed+1) if t else None
    def bilder(b,P,farbe=(.86,.45,.16)):
        S=b.gestellt(P); l=[s for s in S if s.stil in LEUCHT]; a=[s for s in S if s.stil!='team' and s.stil not in LEUCHT]; t=[s for s in S if s.stil=='team']; hell_=lambda q:(q[0],q[1]*0+A_((.35,-.45,.82)),*q[2:]); return [(*netz(a),b.bild,(1.12,1.10,1.06))]+([(*hell_(netz(l)),b.bild,(1,1,1))] if l else [])+([(*netz(t),farbbild(b.tb),farbe)] if t else [])
    def dateien(b,feuer=()):
        ix={'ROOTTRANSFORM':0}; ix.update({k:i+1 for i,k in enumerate(b.knochen)}); pv=[('ROOTTRANSFORM',-1,(0,0,0),(0,0,0,1))]+[(k,ix[e] if e else 0,tuple(float(q)*b.f for q in A_(p)-(A_(b.knochen[e][0]) if e else 0)),(0,0,0,1)) for k,(p,e) in b.knochen.items()]; N=b.N; M=[]; H=[]; D={}; zahl=0
        for name,te,mat,tex in(('KOERPER',0,w.vertex_material('blech'),N+'.tga'),('LICHT01',2,w.vertex_material('licht',emissive=(255,255,255)),N+'.tga'),('HOUSECOLOR01',1,w.vertex_material('farbe'),N+'g.tga')):
            V,No,U,F,K=[],[],[],[],[]; o=0
            for k in b.knochen:
                S=[s for s in b.S if s.knochen==k and (1 if s.stil=='team' else 2 if s.stil in LEUCHT else 0)==te]
                if not S: continue
                v,no,u,f=netz(S); V.append((v-A_(b.knochen[k][0]))*b.f); No.append(no); U.append(u*(1,-1)+(0,1)); F.append(f+o); K+=[ix[k]]*len(v); o+=len(v)
            if not V: continue
            V,No,U,F=map(np.concatenate,(V,No,U,F)); assert o<65536 and np.isfinite(V).all() and np.isfinite(No).all() and np.isfinite(U).all(); zahl+=len(F); M.append(w.mesh(N,name,V.tolist(),No.tolist(),U.tolist(),[tuple(q) for q in F.tolist()],mat,texture=tex,bones=K)); H.append((0,f'{N}.{name}'))
        for k,L,R in feuer: P=A_([(0,-R,0),(L,-R,0),(L,R,0),(0,R,0),(0,0,-R),(L,0,-R),(L,0,R),(0,0,R)],float); U=A_([(0,1),(0,0),(1,0),(1,1)]*2,float)*(1,-1)+(0,1); M.append(w.mesh(N,k,P.tolist(),[(0,0,1.)]*8,U.tolist(),[(0,1,2),(0,2,3),(4,5,6),(4,6,7)],w.vertex_material('feuer'),texture='EXTnkMzl01.tga',attrs=0x3000,shader=w.SHADER_ADDITIVE)); H.append((ix[k],f'{N}.{k}'))
        al=np.concatenate([s.P.reshape(-1,3) for s in b.S])*b.f; mn,mx=al.min(0),al.max(0); w0=next(iter(b.knochen)); m=(mn+mx)/2-A_(b.knochen[w0][0])*b.f; H.append((ix[w0],f'{N}.PICKBOX')); box=w.Chunk(w.BOX,struct.pack('<2I',0x10000,1)+w.name_field(f'{N}.PICKBOX',32)+b'\x08\x08\x88\0'+struct.pack('<6f',*m,*((mx-mn)/2)))
        D[f'Art/W3D/{N}.W3D']=w.write([w.hierarchy(N,pv)]+M+[box,w.hlod(N,N,H)]); D[f'Art/Textures/{N}.dds']=dds(b.bild); D[f'Art/Textures/{N}g.tga']=tga(farbbild(b.tb))
        for a,(n,L) in b.anim.items():
            C=[]
            for k in b.knochen:
                Q=[]; T=[]
                for P in L: R,d=P.get(k,(I3,0)); q=quat(R); q=-q if Q and q@Q[-1]<0 else q; Q.append(q); T.append(np.zeros(3)+A_(d,float)*b.f)
                T=A_(T)
                if np.abs(A_(Q)[:,:3]).max()>1e-5: C.append((ix[k],w.ANIM_CHANNEL_Q,[tuple(map(float,q)) for q in Q]))
                C+=[(ix[k],c_,[float(q) for q in T[:,i]]) for i,c_ in enumerate((w.ANIM_CHANNEL_X,w.ANIM_CHANNEL_Y,w.ANIM_CHANNEL_Z)) if np.abs(T[:,i]).max()>1e-4]
            A=f'{N}_{a}'; D[f'Art/W3D/{A}.W3D']=w.write([w.hierarchy(A,pv),w.animation(A,A,n,30,C)])
        print(N,zahl,'Dreiecke',len(b.knochen)+1,'Knochen','Masse',mn.round(1),mx.round(1),'Punkte/Einheit %.1f'%(b.dichte/b.f),flush=True); return D
def zeige(datei,L,B=420,H=420,spalten=4):
    """L: [(Mech, Haltung, Winkel, Neigung, Zoom, Mitte)]"""
    I=[]
    for m,P,wi,ne,zo,mi in L:
        N=m.bilder(P); al=np.concatenate([n[0] for n in N]); mi=A_(mi if mi is not None else (al.min(0)+al.max(0))/2,float); R=m.rad; rahmen_=A_([mi+(R,0,0),mi-(R,0,0),mi+(0,0,R),mi-(0,0,R),mi+(0,R,0),mi-(0,R,0)]); N.append((rahmen_,np.zeros((6,3)),np.zeros((6,2)),[],m.bild,(1,1,1))); I.append(vorschau(N,B=B,H=H,winkel=wi,neig=ne,zoom=zo,mitte=mi,grund=(150,128,92)))
    I+=[np.full_like(I[0],90)]*(-len(I)%spalten); write_png(datei,np.ascontiguousarray(np.concatenate([np.concatenate(I[i:i+spalten],1) for i in range(0,len(I),spalten)])))
