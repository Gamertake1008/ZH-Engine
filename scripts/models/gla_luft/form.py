"""Baukasten fuer Spielmodelle: Flaechenstuecke (Gitter), Bemalung entlang der echten Form, W3D-Ausgabe, Vorschau.
Achsen wie im Spiel: x vorn, y links, z oben. Alles rechnet mit festen Zufallszahlen, das Ergebnis ist immer gleich."""
import sys,math,numpy as np
sys.path[:0]=['D:/ZH-Messung/wt-aa/scripts/models','D:/ZH-Messung/wt-aa/scripts/renderer/terrainhd']
import w3dlib as w

class Stueck:
    """P: Gitter (a,b,3). uv: 'gitter' oder ('x','y')-Ebene. ref: Punkt innen oder ('dir',x,y,z) nach aussen."""
    def __init__(s,P,stil,ref,uv='gitter',glatt=True,zu=False,knochen='CHASSIS',dichte=1.0,**k):
        s.P=np.asarray(P,float); s.stil=stil; s.zu=zu; s.glatt=glatt; s.knochen=knochen; s.k=k; s.uvart=uv; s.dichte=dichte
        a,b=s.P.shape[:2]
        du=np.gradient(s.P,axis=0); dv=np.gradient(s.P,axis=1) if b>1 else 0
        if zu: q=np.concatenate([s.P[:,-2:-1],s.P,s.P[:,1:2]],1); dv=(q[:,2:]-q[:,:-2])/2
        N=np.cross(du,dv); l=np.linalg.norm(N,axis=2,keepdims=True); N=np.where(l>1e-9,N/np.maximum(l,1e-9),0)
        fn=np.cross(s.P[1:,1:]-s.P[:-1,:-1],s.P[:-1,1:]-s.P[1:,:-1]); mid=(s.P[1:,1:]+s.P[:-1,:-1]+s.P[1:,:-1]+s.P[:-1,1:])/4
        if isinstance(ref,tuple) and ref[0]=='dir': r=np.array(ref[1:],float)*np.ones_like(mid)
        elif isinstance(ref,tuple) and ref[0]=='gegen': r=np.array(ref[1:],float)-mid
        elif isinstance(ref,str): c=s.P[:,:-1].mean(1) if zu else s.P.mean(1); c=(c[1:]+c[:-1])/2; r=mid-c[:,None]; r=-r if ref=='innen' else r
        else: r=mid-np.array(ref,float)
        s.dreh=(fn*r).sum()<0           # fn zeigt wie du x dv
        if s.dreh: N=-N
        for i in range(a):              # entartete Spitzen: Richtung vom Nachbarn
            for j in range(b):
                if np.linalg.norm(N[i,j])<.5: N[i,j]=N[min(i+1,a-1),j] if i==0 else N[i-1,j]
        s.N=N
        L0=np.linalg.norm(np.diff(s.P,axis=0),axis=2).sum(0).max(); L1=np.linalg.norm(np.diff(s.P,axis=1),axis=2).sum(1).max()
        if uv=='gitter':
            u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.P,axis=0),axis=2).max(1))]; v=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.P,axis=1),axis=2).max(0))]
            s.UV=np.stack(np.meshgrid(u/max(u[-1],1e-9),v/max(v[-1],1e-9),indexing='ij'),2); s.gr=(L0,L1)
        else:
            i,j=['xyz'.index(c) for c in uv]; q=s.P[:,:,[i,j]]; mn=q.reshape(-1,2).min(0); mx=q.reshape(-1,2).max(0); s.UV=(q-mn)/np.maximum(mx-mn,1e-6); s.gr=tuple(mx-mn)
    def dreiecke(s):
        a,b=s.P.shape[:2]; T=[]
        for i in range(a-1):
            for j in range(b-1):
                p,q,r,t=(i,j),(i+1,j),(i+1,j+1),(i,j+1)
                for d in((p,q,r),(p,r,t)):
                    A,B,C=(s.P[x] for x in d)
                    if np.linalg.norm(np.cross(B-A,C-A))>1e-6: T.append(d if not s.dreh else (d[0],d[2],d[1]))
        return T

# ---------------------------------------------------------------- Formen
def ring(x,cy,cz,ry,rt,rb,p,n,a0=-90,a1=270):
    a=np.radians(np.linspace(a0,a1,n+1)); c,s=np.cos(a),np.sin(a); f=lambda t:np.sign(t)*np.abs(t)**(2/p)
    return np.stack([np.full(n+1,x),cy+ry*f(c),cz+np.where(s>0,rt,rb)*f(s)],1)
def rumpf(sek,stil,n=16,p=2,cy=0,**k):
    """sek: (x, z-Mitte, Breite, oben, unten[, p])"""
    return Stueck([ring(q[0],cy,q[1],q[2],q[3],q[4],q[5] if len(q)>5 else p,n) for q in sek],stil,k.pop('ref','aussen'),zu=True,**k)
def dreh(o,ax,prof,stil,n=12,ref='aussen',**k):
    """Drehkoerper um eine Achse durch o. prof: (Weg, Radius)"""
    ax=np.array(ax,float); ax/=np.linalg.norm(ax); h=np.array([0,0,1.]) if abs(ax[2])<.9 else np.array([1.,0,0]); e=np.cross(h,ax); e/=np.linalg.norm(e); f=np.cross(ax,e); a=np.linspace(0,2*math.pi,n+1)-math.pi/2
    return Stueck([[np.array(o)+ax*t+r*(math.cos(q)*e+math.sin(q)*f) for q in a] for t,r in prof],stil,ref,zu=True,**k)
def scheibe(o,ax,r,stil,n=12,r0=0,**k):
    ax=np.array(ax,float); ax/=np.linalg.norm(ax); s=dreh(o,ax,[(0,r0),(0,r)],stil,n,ref=('dir',*ax),**k); s.N[:]=ax; return s
def ab(A,B): return [np.array(A,float)+(np.array(B,float)-np.array(A,float))*t for t in(0,1)]
def viereck(a,b,c,d,stil,aus,**k): return Stueck([[a,d],[b,c]],stil,('dir',*aus),**k)
def kiste(m,g,stil,dreh_=0,neig=0,seiten='xXyYzZ',stile={},**k):
    """Quader, Mitte m, Groesse g, gedreht um z, dann geneigt um y"""
    c,s=math.cos(math.radians(dreh_)),math.sin(math.radians(dreh_)); d,t=math.cos(math.radians(neig)),math.sin(math.radians(neig))
    R=np.array([[c,-s,0],[s,c,0],[0,0,1.]])@np.array([[d,0,t],[0,1,0],[-t,0,d]]); h=np.array(g)/2; O=[]
    for q in seiten:
        i='xyz'.index(q.lower()); v=1 if q.isupper() else -1; j,l=[z for z in range(3) if z!=i]
        E=[]
        for a in(-1,1):
            r=[]
            for b in(-1,1): e=np.zeros(3); e[i]=v*h[i]; e[j]=a*h[j]; e[l]=b*h[l]; r.append(np.array(m)+R@e)
            E.append(r)
        n=np.zeros(3); n[i]=v; O.append(Stueck(E,stile.get(q,stil),('dir',*(R@n)),**k))
    return O
def fluegel(x0,c0,x1,c1,s0,s1,lage,stil,dick=.45,dick1=None,ns=4,stile=(None,None),kappe='sand',f=(0,.06,.25,.55,1),**k):
    """x0,x1: Vorderkante innen/aussen, c0,c1: Tiefe, s0..s1 Spannweite; lage(x,s,t)->xyz mit t=Dicke"""
    dick1=dick*.45 if dick1 is None else dick1; tp=np.interp(f,(0,.06,.25,.55,1),(0,.55,1,.8,.12)); S=np.linspace(0,1,ns+1); O=[]
    for v,st in((1,stile[0]),(-1,stile[1])):
        G=[[lage(x0+(x1-x0)*q-(c0+(c1-c0)*q)*a,s0+(s1-s0)*q,v*b*(dick+(dick1-dick)*q)/2) for q in S] for a,b in zip(f,tp)]
        o=np.array(lage(0,0,v))-np.array(lage(0,0,0)); e=np.abs(np.array(lage(0,1,0))-np.array(lage(0,0,0))); O.append(Stueck(G,st or stil,('dir',*o),uv=('x','z' if e[2]>e[1] else 'y'),**k))
    G=[[lage(x1-c1*a,s1,v*b*dick1/2) for v in(-1,1)] for a,b in zip(f,tp)]; e=np.array(lage(0,1,0))-np.array(lage(0,0,0)); O.append(Stueck(G,kappe,('dir',*e),**{**k,'dichte':.7})); return O
links=lambda z,v=0:(lambda x,s,t:(x,s,z+v*s+t)); rechts=lambda z,v=0:(lambda x,s,t:(x,-s,z+v*s+t)); hoch=lambda y=0,v=0:(lambda x,s,t:(x,y+v*s+t,s))
def rohr(a,b,r,stil,n=8,r2=None,enden=True,**k):
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); O=[dreh(a,b-a,[(0,r),(L,r2 or r)],stil,n,**k)]
    if enden: O+=[scheibe(b,b-a,r2 or r,stil,n,**k),scheibe(a,a-b,r,stil,n,**k)]
    return O
def fass(m,ax,r,l,stil='fass',n=12,**k):
    m,ax=np.array(m,float),np.array(ax,float); ax/=np.linalg.norm(ax); o=m-ax*l/2; R=r*1.05
    return [dreh(o,ax,[(0,R),(.04*l,R),(.05*l,r),(.31*l,r),(.33*l,R),(.36*l,r),(.64*l,r),(.67*l,R),(.69*l,r),(.95*l,r),(.96*l,R),(l,R)],stil,n,**k),scheibe(m+ax*l*.48,ax,R,'fassdeckel',n,**k),scheibe(m-ax*l*.48,-ax,R,'fassdeckel',n,**k)]

# ---------------------------------------------------------------- Farbe
def rauschen(rng,h,b,zellen,okt=4):
    A=np.zeros((h,b)); g=0
    for o in range(okt):
        z=max(2.,zellen/2**o); ny,nx=int(h/z)+2,int(b/z)+2; R=rng.random((ny,nx)); y=np.arange(h)/z; x=np.arange(b)/z; i=y.astype(int); j=x.astype(int); fy=(y-i)[:,None]; fx=(x-j)[None]; fy=fy*fy*(3-2*fy); fx=fx*fx*(3-2*fx)
        A+=.5**o*((R[i][:,j]*(1-fx)+R[i][:,j+1]*fx)*(1-fy)+(R[i+1][:,j]*(1-fx)+R[i+1][:,j+1]*fx)*fy); g+=.5**o
    return A/g
FARBE=dict(sand=(190,164,108),hell=(214,194,144),oliv=(128,116,70),graugruen=(146,152,126),grau=(142,140,134),braun=(118,92,58),dunkel=(50,46,40),rot=(150,44,28),gruen=(82,98,58),team=(205,205,205),holz=(130,98,60))
def teile(rng,x,y,b,h,mx,mn):
    if (b<=mx and h<=mx) or (b<2*mn and h<2*mn): return [(x,y,b,h)]
    if b>=h and b>=2*mn: c=int(rng.uniform(max(mn,b*.3),min(b-mn,b*.7))) ; return teile(rng,x,y,c,h,mx,mn)+teile(rng,x+c,y,b-c,h,mx,mn)
    if h>=2*mn: c=int(rng.uniform(max(mn,h*.3),min(h-mn,h*.7))); return teile(rng,x,y,b,c,mx,mn)+teile(rng,x,y+c,b,h-c,mx,mn)
    return [(x,y,b,h)]
def niete(I,x,y,r,H,B):
    x,y=int(x),int(y)
    if r+1<=x<B-r-1 and r+1<=y<H-r-1: I[y-r:y+r+1,x-r:x+r+1]*=.28; q=max(1,r-2); I[y-q:y+q,x-q:x+q]=I[y-q:y+q,x-q:x+q]/.28*1.25
def platte(I,x,y,b,h,ton,D,bolzen=True,rng=None,hoehe=1):
    """Blech mit dunkler Fuge, heller Kante und Schrauben (wie auf den Originalen)"""
    H,B=I.shape[:2]; x2,y2=min(B,x+b),min(H,y+h); A=I[y:y2,x:x2]; 
    if A.shape[0]<6 or A.shape[1]<6: return
    A*=ton; e=max(1,int(D*.05)); 
    A[e:2*e+1]*=1.28; A[:,e:2*e+1]*=1.16; A[-2*e-1:-e]*=.72; A[:,-2*e-1:-e]*=.8
    A[:e]*=.22; A[-e:]*=.22; A[:,:e]*=.25; A[:,-e:]*=.25
    if bolzen:
        r=max(2,int(D*.09)); d=int(D*.3)
        if b>3*d and h>3*d: [niete(I,p,q,r,H,B) for p in(x+d,x2-d) for q in(y+d,y2-d)]
SCHNEE=0.   # 1: Schneefassung
def male(st,H,B,D,pos,nor,maske,rng,schaden=0):
    """Farbbild eines Flaechenstuecks; D = Bildpunkte je Spieleinheit; pos/nor = Ort und Richtung je Bildpunkt"""
    stil=st.stil; c=np.array; n1=rauschen(rng,H,B,D*2.2)[...,None]; n2=rauschen(rng,H,B,D*.5,3)[...,None]; n3=rng.random((H,B,1)); F=FARBE
    if stil in('sand','hell','oliv','graugruen','braun','team','grau','bug'):
        I=np.ones((H,B,3))*c(F['sand' if stil=='bug' else stil]); team=stil=='team'
        gr=st.k.get('platten',4.2)
        for x,y,b,h in teile(rng,0,0,B,H,gr*D,max(10,gr*.38*D)):
            q=rng.random(); ton=c((1,1,1.))*rng.uniform(.88,1.1)
            if not team and stil!='grau' and q<.24: I[y:y+h,x:x+b]=c(F[['graugruen','oliv','hell','braun','hell'][int(q/.048)]])
            platte(I,x,y,b,h,ton,D,rng=rng)
        fl=int(H*B/(D*D)*st.k.get('flicken',.05)) if not team else 0
        for _ in range(fl):              # aufgeschweisste Flicken, teils Wellblech
            b,h=int(rng.uniform(.9,2.2)*D),int(rng.uniform(.7,1.6)*D)
            if B<b+6 or H<h+6: continue
            x,y=int(rng.uniform(2,B-b-2)),int(rng.uniform(2,H-h-2)); I[y+2:y+h+int(.12*D),x+2:x+b+int(.12*D)]*=.5
            I[y:y+h,x:x+b]=c(F['grau' if rng.random()<.6 else 'hell'])*rng.uniform(.8,1.05)
            if rng.random()<.4: I[y:y+h,x:x+b]*=(.75+.4*np.abs(np.sin(np.arange(b)*math.pi/(D*.22))))[None,:,None]
            platte(I,x,y,b,h,1.,D)
        schmutz=np.clip((n1-.42)*3,0,1)*.42*(.4 if team else 1); I=I*(1-schmutz)+c((92,62,30))*(I.mean(2,keepdims=True)/150)*schmutz
        I*=.80+.34*n2; rost=np.clip((n1*n2-.36)*9,0,1)*(0 if team else .55); I=I*(1-rost)+c((104,56,24))*rost
        for _ in range(int(H*B/(D*D)*.25)):   # Laeufer nach hinten/unten
            y,x=int(rng.integers(0,H)),int(rng.integers(0,B)); l=int(rng.uniform(.5,2)*D); q=I[y:y+max(1,int(D//14)),max(0,x-l):x]; q*=np.linspace(1,.66,q.shape[1])[None,:,None]
        if team: I=np.repeat(I.mean(2,keepdims=True),3,2)
    elif stil=='wellblech':
        I=np.ones((H,B,3))*c((156,152,146)); w_=np.sin(np.arange(B)*2*math.pi/(D*.42)); I*=(.78+.36*w_)[None,:,None]; rost=np.clip((n1-.45)*4,0,1)*.7; I=I*(1-rost)+c((120,66,32))*(.7+.4*w_)[None,:,None]*rost; I*=.8+.35*n2
        platte(I,0,0,B,H,1.,D)
    elif stil in('stahl','lauf'):
        I=np.ones((H,B,3))*c((120,118,114) if stil=='stahl' else (74,72,70)); v=np.arange(H)/max(1,H-1); I*=(.6+.75*np.abs(np.sin(v*2*math.pi+.6))**2)[:,None,None]; I*=.8+.35*n2; rost=np.clip((n1-.55)*4,0,1)*.5; I=I*(1-rost)+c((96,54,28))*rost
        for x in range(int(D*.8),B,max(8,int(D*1.6))): I[:,x:x+2]*=.35
    elif stil=='duese':
        x=np.arange(B)/max(1,B-1); I=np.ones((H,B,3))*c((112,96,82)); I*=(.35+.8*(1-np.abs(x-.4)))[None,:,None]; L=max(6,H//18); I*=np.where(np.arange(H)%L<2,.35,1)[:,None,None]; I=I*(.75+.4*n2)+c((60,26,0))*(n1>.55)*.5
    elif stil=='dunkel':
        I=np.ones((H,B,3))*c((34,31,28)); I*=.6+.8*n2; 
        for x in range(0,B,max(8,int(D*.7))): I[:,x:x+2]*=1.9
    elif stil=='schwarz': I=np.ones((H,B,3))*c((14,13,12))+6*n3
    elif stil=='glut': d=np.hypot(*(np.meshgrid(np.linspace(-1,1,B),np.linspace(-1,1,H)))); x=np.arange(B)/max(1,B-1); I=(c((255,150,50))*np.clip(1.1-x,0,1)[None,:,None]+20)*(.7+.5*n2)
    elif stil=='glas':
        v=np.arange(H)/max(1,H-1); I=np.ones((H,B,3))*c((44,58,60)); s=np.exp(-((v-.38)/.07)**2)+.6*np.exp(-((v-.68)/.05)**2); I+=c((120,140,140))*s[:,None,None]; I*=.8+.35*n2
        for q in st.k.get('rahmen',(0,.5,1)): x=int(q*(B-1)); e=max(3,int(D*.14)); a=slice(max(0,x-e),x+e); I[:,a]=c(F['sand'])*(.7+.4*n2[:,a]); I[:,max(0,x-e):max(0,x-e)+2]*=.3; I[:,min(B-2,x+e-2):x+e]*=.35
        for q in st.k.get('laengs',()): y=int(q*(H-1)); e=max(2,int(D*.10)); a=slice(max(0,y-e),y+e); I[a]=c(F['sand'])*(.75+.4*n2[a]); I[max(0,y-e)]*=.3; I[min(H-1,y+e-1)]*=.3
        for _ in range(st.k.get('loecher',2)):
            y,x=rng.integers(3,max(4,H-3)),rng.integers(3,max(4,B-3)); yy,xx=np.ogrid[:H,:B]; r=np.hypot(yy-y,xx-x); I=np.where((r<D*.09)[...,None],8,I); I+=(70*np.exp(-((r-D*.15)/(D*.05))**2))[...,None]
    elif stil in('fass','fassrot','fassgruen','fassblau','fassdunkel'):
        I=np.ones((H,B,3))*c(dict(fass=(150,120,60),fassrot=(150,42,26),fassgruen=(74,100,56),fassblau=(60,84,110),fassdunkel=(62,64,52))[stil]); I*=.7+.5*n2; rost=np.clip((n1-.42)*4,0,1)*.75; I=I*(1-rost)+c((98,54,26))*rost
        for q in(.05,.33,.67,.95): x=int(q*B); I[:,max(0,x-2):x+2]*=1.5; I[:,x+2:x+5]*=.4
        if st.k.get('zeichen',1): a=slice(int(.40*B),int(.60*B)); t=(np.arange(H)[:,None]+np.arange(B)[None])//max(3,int(D*.22))%2; I[:,a]=np.where(t[:,a,None],c((214,180,40) if stil!='fassdunkel' else (84,84,66)),c((26,24,20)))*(.7+.4*n2[:,a])
    elif stil=='fassdeckel': I=np.ones((H,B,3))*c((112,84,52))*(.6+.6*n2); I[:,int(B*.82):int(B*.9)]*=.4
    elif stil=='reifen':
        I=np.ones((H,B,3))*c((40,38,36)); I*=(.6+.7*(np.arange(H)%max(4,int(D*.3))<max(2,int(D*.17))))[:,None,None]; I*=.8+.4*n2; I+=c((40,30,16))*np.clip((n1-.5)*3,0,1)
    elif stil=='felge': x=np.arange(B)/max(1,B-1); I=np.where((x<.5)[None,:,None],c((168,150,110)),c((38,36,34)))*(.7+.5*n2); I[:,int(.46*B):int(.54*B)]*=.35; I=np.where(((np.arange(H)*10//H)%2==0)[:,None,None]&((x>.2)&(x<.36))[None,:,None],I*.25,I)
    elif stil in('sprengkopf','giftkopf','nachtkopf'):
        x=np.arange(B)/max(1,B-1); I=np.where((x<.55)[None,:,None],*map(c,dict(sprengkopf=((166,40,24),(206,196,170)),giftkopf=((74,176,40),(190,196,120)),nachtkopf=((46,48,42),(104,102,88)))[stil]))*(.65+.55*n2); I[:,int(.53*B):int(.57*B)]*=.3; rost=np.clip((n1-.5)*4,0,1)*.6; I=I*(1-rost)+c((90,48,24))*rost
    elif stil=='rakete':
        x=np.arange(B)/max(1,B-1); I=np.ones((H,B,3))*c((150,156,132)); I[:,x>.86]=c((160,44,28)); I[:,(x>.60)&(x<.66)]=c((210,178,50)); I*=.7+.45*n2; I[:,int(.85*B):int(.87*B)]*=.3; I[:,int(.3*B):int(.3*B)+2]*=.3
    elif stil=='blatt': I=np.ones((H,B,3))*c((62,58,52))*(.7+.6*n2); x=np.arange(B)/max(1,B-1); I[:,x>.9]=c((206,170,40))
    elif stil=='sprengstoff':
        L=max(6,int(D*.45)); q=np.abs((np.arange(H)%L)/L-.5)*2; I=np.ones((H,B,3))*c((168,46,30)); I*=(1.25-.95*q**3)[:,None,None]*(.75+.4*n2)
        for a in(.22,.78): x=int(a*B); I[:,max(0,x-int(D*.14)):x+int(D*.14)]=c((58,54,46))*(.7+.5*n2[:,max(0,x-int(D*.14)):x+int(D*.14)])
    elif stil=='gitter': g=max(6,int(D*.55)); yy,xx=np.ogrid[:H,:B]; I=np.where((((xx+yy)%g<3)|((xx-yy)%g<3))[...,None],c((124,116,100)),c((20,18,16)))*(.7+.5*n2)
    elif stil=='motor':
        I=np.ones((H,B,3))*c((56,52,48))*(.5+n2); L=max(8,int(D*.7)); 
        for x,y,b,h in teile(rng,0,0,B,H,D*1.1,max(6,.4*D)): platte(I,x,y,b,h,rng.uniform(.7,1.9),D,bolzen=False)
    elif stil=='stern':                 # Sternmotor von vorn: Gitter u=radius, v=winkel
        x=np.arange(B)/max(1,B-1); a=np.arange(H)*9/H%1; I=np.ones((H,B,3))*c((30,28,26)); z=(np.abs(a-.5)<.30)[:,None]&((x>.36)&(x<.93))[None]; rip=(np.arange(B)%max(3,int(D*.16))<max(1,int(D*.08))); I=np.where(z[...,None],np.where(rip[None,:,None],c((150,142,128)),c((66,60,54))),I); I=np.where((x<.32)[None,:,None],c((126,116,94))*(.7+.5*n2),I); I*=.7+.5*n2
    elif stil in('putz','lehm','putzgruen','putzdunkel'):    # gekalkte Lehmwand
        g=dict(putz=(196,176,128),lehm=(168,138,88),putzgruen=(162,166,104),putzdunkel=(122,116,92))[stil]; I=np.ones((H,B,3))*c(g); f=rauschen(rng,H,B,D*3.4,5)[...,None]; I*=.74+.5*f; k=np.clip((f-.52)*9,0,1)*.55; I=I*(1-k)+c((214,204,176))*(c(g).mean()/165)*k; k=np.clip((n1-.55)*8,0,1)*.5; I=I*(1-k)+c((122,86,46))*k; I*=.84+.3*n2
        z=(pos[...,2:3]-pos[...,2].min())/max(1e-3,np.ptp(pos[...,2])); 
        if np.ptp(pos[...,2])>2: I*=.62+.38*np.clip(z*3.2+.25*n1,0,1); I*=1-.25*np.clip((z-.93)*12,0,1)
        for _ in range(int(H*B/(D*D)*.012)):        # Risse
            y,x=float(rng.integers(0,H)),float(rng.integers(0,B)); w_=rng.uniform(0,6.3)
            for _ in range(int(D*rng.uniform(1.5,4))):
                w_+=rng.normal(0,.35); y+=math.sin(w_); x+=math.cos(w_)
                if 1<=y<H-1 and 1<=x<B-1: I[int(y),int(x)]*=.42
    elif stil in('piste','boden','bodengift','boden_dunkel'):
        p_=stil=='piste'; I=np.ones((H,B,3))*c(dict(piste=(84,80,72),boden=(134,114,76),bodengift=(120,112,68),boden_dunkel=(98,90,66))[stil]); f=rauschen(rng,H,B,D*9,5)[...,None]; I*=.62+.75*f; I*=.86+.28*n2
        if p_:
            for _ in range(int(H*B/(D*D)*.006)):    # Flicken im Belag
                b,h=int(rng.uniform(3,9)*D),int(rng.uniform(2,6)*D)
                if b<B-4 and h<H-4: x,y=int(rng.integers(0,B-b)),int(rng.integers(0,H-h)); I[y:y+h,x:x+b]*=rng.uniform(.6,1.25); I[y:y+h,[x,x+b-1]]*=.5; I[[y,y+h-1],x:x+b]*=.5
            m_=slice(int(H*.5-D*.45),int(H*.5+D*.45)); s_=(np.arange(B)%int(D*9)<D*5)[None,:,None]; I[m_]=np.where(s_&(n2[m_]>.36),I[m_]*.35+c((186,176,146))*.62,I[m_])
            for q in(.30,.70): y=int(q*H); w_=max(2,int(D*.55)); I[y-w_:y+w_]*=.66+.2*n1[y-w_:y+w_]
            for q in(.06,.94): y=int(q*H); w_=max(1,int(D*.25)); I[y-w_:y+w_]=I[y-w_:y+w_]*.4+c((180,168,132))*.5
            sand=np.clip((f-.52)*6,0,1)*.6; I=I*(1-sand)+c((150,126,82))*sand
        else:
            g=max(8,int(D*4.6)); yy=np.arange(H); xx=np.arange(B); fu=((yy%g<max(1,D*.12))[:,None]|(((xx[None]+(yy[:,None]//g)*g//2)%int(g*1.3))<max(1,D*.12))); I=np.where(fu[...,None]&(f>.36),I*.52,I)
        for _ in range(int(H*B/(D*D)*.004)):
            y,x=rng.integers(0,H),rng.integers(0,B); r=int(D*rng.uniform(1,3.2)); a=slice(max(0,y-r),y+r); b_=slice(max(0,x-r),x+r); yy,xx=np.mgrid[a,b_][:, :min(H,y+r)-max(0,y-r), :min(B,x+r)-max(0,x-r)]; d_=np.hypot(yy-y,xx-x)/r; I[a,b_]*=(1-.5*np.clip(1.2-d_-.5*n1[a,b_][...,0],0,1))[...,None]
        if stil=='bodengift': k=np.clip((rauschen(rng,H,B,D*13,4)[...,None]-.56)*14,0,1); rand_=np.clip(1-np.abs(k-.5)*2,0,1); I=I*(1-k)+c((78,132,38))*(.7+.55*n1)*k; I=I*(1-.6*rand_)+c((40,64,14))*.6*rand_
    elif stil in('tuch','tuchrot','tuchgruen','tuchgrau'):
        F1,F2=dict(tuch=((190,158,104),(120,78,44)),tuchrot=((170,60,38),(206,176,122)),tuchgruen=((108,128,62),(70,82,40)),tuchgrau=((104,104,92),(66,68,60)))[stil]; q=(np.arange(H)//max(3,int(D*1.4)))%2; I=np.where(q[:,None,None]==0,c(F1),c(F2))*np.ones((H,B,1)); I=I*(.62+.55*n1)*(.88+.26*n2); I*=(.95+.06*np.sin(np.arange(B)*2*math.pi/(D*3.1)))[None,:,None]
        for q in(0,1): a=slice(0,int(D*.7)) if q==0 else slice(B-int(D*.7),B); I[:,a]=np.where(((np.arange(H)//max(2,int(D*.4)))%2==0)[:,None,None],c((60,42,30)),c((200,140,60)))*(.7+.4*n2[:,a])
    elif stil=='tarnnetz':
        a=rauschen(rng,H,B,D*3.2,3)[...,None]; b_=rauschen(rng,H,B,D*2.6,3)[...,None]; I=np.where(a>.55,c((92,98,58)),np.where(b_>.54,c((132,116,74)),c((60,66,44))))*(.7+.5*n2); g=max(4,int(D*.5)); yy,xx=np.ogrid[:H,:B]; I=np.where(((((xx+yy)%g)<max(1,g//4))|(((xx-yy)%g)<max(1,g//4)))[...,None],I*1.25,I*.62); I=np.where(rauschen(rng,H,B,D*.8,2)[...,None]<.27,c((16,17,12)),I)
    elif stil=='sandsack':
        h_=max(6,int(D*.95)); b=max(10,int(D*1.9)); yy,xx=np.mgrid[:H,:B]; z=yy//h_; x_=(xx+(z%2)*b//2); u=np.abs((yy%h_)/h_-.5)*2; v=np.abs((x_%b)/b-.5)*2; I=np.ones((H,B,3))*c((176,152,104))*(1.12-.62*np.maximum(u**3,v**5))[...,None]; I*=(.86+.26*((z*7+x_//b*13)%5)/4)[...,None]*(.8+.35*n2)
    elif stil=='bohlen':
        g=max(5,int(D*.9)); I=np.ones((H,B,3))*c(FARBE['holz']); I*=(.75+.45*((np.arange(H)//g*37%11)/10))[:,None,None]; I*=.8+.4*rauschen(rng,H,B,D*1.2,3)[...,None]; I[np.arange(H)%g<max(1,g//8)]*=.3; I[:,::max(9,int(D*4))]*=.55
    elif stil=='pfosten': I=np.ones((H,B,3))*c((112,82,50))*(.7+.55*n2); I*=(.8+.3*np.sin(np.arange(H)*2.1))[:,None,None]
    elif stil=='kacheln':
        g=max(6,min(H,int(D*1.8))); yy,xx=np.mgrid[:H,:B]; u=np.abs((xx%g)/g-.5)*2; v=np.abs(yy/max(1,H-1)-.5)*2; r_=np.hypot(u,v); I=np.where((r_<.34)[...,None],c((190,150,70)),np.where((r_<.78)[...,None],c((206,206,190)),c((44,66,84))))*(.72+.4*n2); I[np.abs(v-.95)<.08]=c((70,46,28))
    elif stil=='gift':                   # leuchtende Bruehe
        f=rauschen(rng,H,B,D*1.8,4)[...,None]; I=c((66,160,34))*(.55+.8*f)+c((130,120,20))*np.clip((n1-.55)*5,0,1)
    elif stil=='gifttank':
        x=np.arange(B)/max(1,B-1); I=np.ones((H,B,3))*c((112,128,84)); L=max(8,int(D*4)); I*=(.72+.5*n1)*(.85+.3*n2); I[np.arange(H)%L<2]*=.4; q=((x>.42)&(x<.66)); I[:,q]=(c((70,210,36))*(.6+.8*n1))[:,q]
        for a in(.0,.40,.66,.985): i=int(a*B); I[:,i:i+max(2,int(D*.35))]=c((70,66,56))*(.8+.4*n2[:,i:i+max(2,int(D*.35))])
        rost=np.clip((n1*n2-.34)*9,0,1)*.6; I=I*(1-rost)+c((96,54,24))*rost
    elif stil=='warn': t=((np.arange(H)[:,None]+np.arange(B)[None])//max(3,int(D*1.1)))%2; I=np.where(t[...,None],c((206,164,36)),c((30,27,23)))*(.6+.5*n1)*(.85+.3*n2)
    elif stil=='bombe':
        x=np.arange(B)/max(1,B-1); I=np.ones((H,B,3))*c((92,100,66)); I[:,(x>.70)&(x<.78)]=c((206,168,40)); I[:,x>.9]=c((160,46,28)); I*=(.66+.5*n1)*(.85+.3*n2); I[:,::max(8,int(D*3))]*=.45
    elif stil=='russwand': f=rauschen(rng,H,B,D*4,4)[...,None]; I=np.ones((H,B,3))*c((150,138,116))*(.7+.5*n1); k=np.clip((f-.42)*5,0,1)*.8; I=I*(1-k)+c((30,26,22))*k
    elif stil=='landekreis':             # Scheibe: x=Radius, y=Winkel; H aus Balken geht hier nicht, daher Ringe und Kreuz
        x=np.arange(B)/max(1,B-1); a=np.arange(H)/H*4%1; I=np.ones((H,B,3))*c((96,90,78))*(.62+.7*n1)*(.86+.3*n2); I[:,(x>.80)&(x<.88)]=c((200,176,96))*(.6+.5*n1[:,(x>.80)&(x<.88)]); q=(np.minimum(a,1-a)[:,None]*x[None]*6.28/4<.05)&(x<.55)[None]; I=np.where(q[...,None],c((206,196,160))*(.65+.45*n1),I)
    elif stil=='kistenholz':
        I=np.ones((H,B,3))*c((138,106,62))*(.72+.5*n1); g=max(5,int(H/4)); I[np.arange(H)%g<max(1,g//9)]*=.35; e=max(2,int(min(H,B)*.11)); 
        for a in((slice(None),slice(0,e)),(slice(None),slice(B-e,B)),(slice(0,e),slice(None)),(slice(H-e,H),slice(None))): I[a]=c((104,76,42))*(.8+.4*n2[a])
    else: raise ValueError(stil)
    # Kanten des Stuecks: Schmutz und Abrieb, folgt dem echten Umriss
    if stil in('sand','hell','oliv','graugruen','braun','team','grau','bug','wellblech'):
        m=maske.copy(); t=max(3,int(D*.55)); d=np.zeros((H,B)); 
        kant=np.pad(m,1,constant_values=False)
        if st.zu: kant[0]=kant[1]; kant[-1]=kant[-2]
        for _ in range(t):
            kant2=kant.copy(); kant2[1:-1,1:-1]=kant[1:-1,1:-1]&kant[:-2,1:-1]&kant[2:,1:-1]&kant[1:-1,:-2]&kant[1:-1,2:]
            if st.zu: kant2[0]=kant2[1]; kant2[-1]=kant2[-2]
            kant=kant2; d+=kant[1:-1,1:-1]
        d=np.where(maske,d/t,1)[...,None]; I*=.50+.5*np.clip(d*1.5,0,1); hell=(d>0)&(d<=2.2/t); I=np.where(hell&(n2>.42),I*2.3+20,I)
    # Licht von oben einbacken, Russ
    if stil not in('glut','schwarz','glas','gift'): I*=(.80+.20*nor[...,2:3])
    for (o,r,s) in st.k.get('russ',()): dd=np.linalg.norm((pos-c(o))/c(r),axis=2)[...,None]; I*=1-s*np.clip(1.25-dd,0,1)*(.6+.6*n1)
    if schaden:
        gr=stil in('piste','boden','bodengift','boden_dunkel','landekreis'); q=rauschen(rng,H,B,D*(17 if gr else 3.0),5 if gr else 3)[...,None]; b=(np.clip((q-.53)*4.5,0,1)*.8 if gr else np.clip((q-.47)*7,0,1)*.88)*schaden; I=I*(1-b)+c((16,13,11))*b
        yy,xx=np.ogrid[:H,:B]
        for _ in range(int(H*B/(D*D)*.22)):
            y,x=rng.integers(0,H),rng.integers(0,B); R=D*rng.uniform(.08,.2); w_=int(R*2.2)+2; o=np.s_[max(0,y-w_):y+w_+1,max(0,x-w_):x+w_+1]; r=np.hypot(yy[o[0]]-y,xx[:,o[1]]-x); L=I[o]; L[r<R]=10; L+=(80*np.exp(-((r-R*1.25)/(R*.22))**2))[...,None]
    if SCHNEE and stil not in('glut','schwarz','glas','gift'):   # Schnee auf allem, was nach oben zeigt; Pisten sind geraeumt
        q=rauschen(rng,H,B,D*3.4,4)[...,None]; k=np.clip((nor[...,2:3]-.30)*2.6,0,1)
        if stil in('piste','landekreis'): k=k*np.clip((q-.52)*7,0,1)*.85
        elif stil in('boden','bodengift','boden_dunkel'): k=k*np.clip((q-.30)*6,.12,1)*.93
        else: k=np.clip(k*1.25-np.clip((.42-q)*5,0,.7),0,1)*.95
        I=I*(1-k)+c((214,220,230))*(.88+.14*n1)*k*(1-.25*schaden)
    return np.clip(I,0,255)

# ---------------------------------------------------------------- Zusammenbau
def raster(T,U,W,H,A):
    """traegt Eckenwerte A in ein H*W-Bild ein; U in Bildpunkten"""
    out=np.zeros((H,W,A.shape[1])); m=np.zeros((H,W),bool)
    for t in T:
        p=U[list(t)]; x0,y0=np.maximum(np.floor(p.min(0)).astype(int)-1,0); x1=min(W,int(p[:,0].max())+2); y1=min(H,int(p[:,1].max())+2)
        if x1<=x0 or y1<=y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5); d=(p[1,0]-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(p[1,1]-p[0,1])
        if abs(d)<1e-9: continue
        b=((X-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(Y-p[0,1]))/d; c=((p[1,0]-p[0,0])*(Y-p[0,1])-(X-p[0,0])*(p[1,1]-p[0,1]))/d; a=1-b-c; q=(a>=-.02)&(b>=-.02)&(c>=-.02)
        out[y0:y1,x0:x1][q]=(a[...,None]*A[t[0]]+b[...,None]*A[t[1]]+c[...,None]*A[t[2]])[q]; m[y0:y1,x0:x1]|=q
    return out,m
def packen(gr,G,rand=3):
    """Regalpackung; gr: [(b,h)] in Punkten. None, wenn es nicht passt"""
    o=sorted(range(len(gr)),key=lambda i:-gr[i][1]); x=y=z=0; P=[None]*len(gr)
    for i in o:
        b,h=gr[i][0]+2*rand,gr[i][1]+2*rand
        if b>G: return None
        if x+b>G: x=0; y+=z; z=0
        if y+h>G: return None
        P[i]=(x+rand,y+rand); x+=b; z=max(z,h)
    return P
def atlas(S,G,seed,schaden=0,rand=3):
    """legt die Stuecke S in ein G*G-Bild, bemalt sie, setzt s.T (Texturkoordinaten)"""
    lo,hi=2.,120.
    def mass(D): return [(max(8,int(s.gr[0]*D*s.dichte)),max(8,int(s.gr[1]*D*s.dichte))) for s in S]
    def pack(D):
        m=mass(D); q=[(max(a),min(a)) for a in m]; P=packen(q,G,rand); return P and (m,P)
    for _ in range(18):
        D=(lo+hi)/2
        if pack(D): lo=D
        else: hi=D
    D=lo; m,P=pack(D); bild=np.zeros((G,G,3))
    for i,(s,(b,h),(px,py)) in enumerate(zip(S,m,P)):
        a,n=s.P.shape[:2]; U=s.UV.reshape(-1,2)*(b,h); idx=[tuple(q[0]*n+q[1] for q in t) for t in s.dreiecke()]
        R,mk=raster(idx,U,b,h,np.c_[s.P.reshape(-1,3),s.N.reshape(-1,3)]); I=male(s,h,b,D*s.dichte,R[...,:3],R[...,3:],mk,np.random.default_rng(seed*1000+i),schaden)
        I=np.pad(I,((rand,rand),(rand,rand),(0,0)),mode='edge'); quer=h>b
        if quer: I=I.transpose(1,0,2)
        bild[py-rand:py-rand+I.shape[0],px-rand:px-rand+I.shape[1]]=I
        T=np.clip(s.UV*(b,h),.5,(b-.5,h-.5)); T=T[...,::-1] if quer else T; s.T=(T+(px,py))/G
    return bild.astype(np.uint8),D
def netz(S):
    """fuegt Stuecke zu einem Netz: Punkte, Normalen, UV, Dreiecke"""
    V,N,T,F=[],[],[],[]
    for s in S:
        for t in s.dreiecke():
            if s.glatt: continue
            A,B,C=(s.P[q] for q in t); n=np.cross(B-A,C-A); n/=np.linalg.norm(n); F.append((len(V),len(V)+1,len(V)+2))
            for q in t: V.append(s.P[q]); N.append(n); T.append(s.T[q])
        if s.glatt:
            o=len(V); k=s.P.shape[1]; V+=list(s.P.reshape(-1,3)); N+=list(s.N.reshape(-1,3)); T+=list(s.T.reshape(-1,2)); F+=[tuple(o+q[0]*k+q[1] for q in t) for t in s.dreiecke()]
    return np.array(V),np.array(N),np.array(T),F
def vorschau(netze,B=900,H=600,winkel=40,neig=38,zoom=1.0,mitte=None,licht=(.35,-.45,.82),grund=(104,104,62)):
    """netze: [(V,N,T,F,Bild,Farbe)]; Sicht von schraeg oben wie im Spiel"""
    a,b=math.radians(winkel),math.radians(neig); f=-np.array([math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)]); r=np.cross(f,(0,0,1.)); r/=np.linalg.norm(r); u=np.cross(r,f); L=np.array(licht)/np.linalg.norm(licht)
    al=np.concatenate([n[0] for n in netze]); mitte=(al.min(0)+al.max(0))/2 if mitte is None else np.array(mitte); q=np.c_[(al-mitte)@r,(al-mitte)@u]; M=zoom*.92*min(B/2/np.abs(q[:,0]).max(),H/2/np.abs(q[:,1]).max())
    I=np.ones((H,B,3))*grund; Z=np.full((H,B),1e9)
    for V,N,T,F,tex,fa in netze:
        p=np.c_[B/2+M*((V-mitte)@r),H/2-M*((V-mitte)@u),(V-mitte)@f]; l=.42+.72*np.clip(N@L,0,1); G=tex.shape[0]
        for t in F:
            t=list(t); q=p[t]; x0,x1=max(0,int(q[:,0].min())),min(B,int(q[:,0].max())+2); y0,y1=max(0,int(q[:,1].min())),min(H,int(q[:,1].max())+2); d=(q[1,0]-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(q[1,1]-q[0,1])
            if d>=-1e-6 or x1<=x0 or y1<=y0: continue      # Rueckseite
            X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5); b_=((X-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(Y-q[0,1]))/d; c_=((q[1,0]-q[0,0])*(Y-q[0,1])-(X-q[0,0])*(q[1,1]-q[0,1]))/d; a_=1-b_-c_; z=a_*q[0,2]+b_*q[1,2]+c_*q[2,2]; m=(a_>=0)&(b_>=0)&(c_>=0)&(z<Z[y0:y1,x0:x1])
            if not m.any(): continue
            uv=a_[...,None]*T[t[0]]+b_[...,None]*T[t[1]]+c_[...,None]*T[t[2]]; li=a_*l[t[0]]+b_*l[t[1]]+c_*l[t[2]]; xi=np.clip((uv*G).astype(int),0,G-1); col=tex[xi[...,1],xi[...,0]]*np.array(fa)*li[...,None]
            I[y0:y1,x0:x1][m]=col[m]; Z[y0:y1,x0:x1][m]=z[m]
    return np.clip(I,0,255).astype(np.uint8)
