"""Knopfbilder: Blatt SchrottBautenSYMB.tga, Felder 256x204, acht je Reihe"""
import pickle
from bau_schrott import *
import bau_modelle,bau_aus; from bau_aus import BAUTEN,tga,write_png,ARB,BILD
FB,FH=256,204; SS=2; W_,H_=FB*SS,FH*SS; KEY=(255,0,255)
REIHE=BAUTEN+['PLUENDER','KONVOI','AUFERSTEHUNG','SCHROTTREGEN','LAGER0','LAGER1','LAGER2','LAGER3']
def himmel(seed,oben=(74,44,38),unten=(236,158,82)):
    """staubiger Abendhimmel mit Schrottbergen und Kranen als Schattenriss"""
    r=np.random.default_rng(seed); y=np.linspace(0,1,H_)[:,None,None]; n=rau(r,H_,W_,60,260,5)[...,None]; I=A_(oben)*(1-y)+A_(unten)*y; I=I*(.72+.56*n)*np.ones((H_,W_,1)); yy,xx=np.mgrid[:H_,:W_]; sx,sy=W_*r.uniform(.6,.85),H_*.42; I+=A_((255,190,110))*(.75*np.exp(-((xx-sx)**2+(yy-sy)**2)/(2*(W_*.10)**2)))[...,None]
    for t,f in((.62,(150,88,56)),(.74,(100,58,40)),(.88,(58,36,28))):
        k=np.full(W_,t*H_)
        for _ in range(9): m,b,h=r.uniform(0,W_),r.uniform(.05,.14)*W_,r.uniform(.05,.16)*H_; k=np.minimum(k,t*H_-h*np.clip(1-np.abs((np.arange(W_)-m)/b),0,1)**.8)
        k-=rau(r,1,W_,4,9,3)[0]*16; M=yy>k[None]; I[M]=A_(f)*(.85+.3*n[M])
        if t<.8:
            x=int(r.uniform(.1,.5)*W_); g=int(H_*.3); M=((np.abs(xx-x)<3)&(yy>t*H_-g)&(yy<t*H_))|((np.abs(yy-(t*H_-g)-(xx-x)*.12)<3)&(xx>x-26)&(xx<x+120))|((np.abs(xx-x-104)<1.5)&(yy>t*H_-g)&(yy<t*H_-g+44)); I[M]=A_(f)*.8
    return I
def render(S,wi=-38,ne=26,zoom=1.12,mitte=None,G=2048,seed=3):
    V=vorschau([(*netz_(S,G,seed),(1.12,1.10,1.06))],B=W_,H=H_,winkel=wi,neig=ne,zoom=zoom,grund=KEY,mitte=mitte).astype(float); return V,(V==A_(KEY)).all(2)
def netz_(S,G,seed): at=Atlas(S,G); X=at.male(seed,0,0,Hoehe([s for s in S if s.knochen=='CHASSIS'] or S)); return (*netz(S),X)
def fertig(I):
    y,x=np.mgrid[-1:1:H_*1j,-1:1:W_*1j]; I=np.clip(I*(1.10-.34*(x*x+y*y))[...,None],0,255).reshape(FH,SS,FB,SS,3).mean((1,3)); e=3; I[:e]*=.35; I[-e:]*=.35; I[:,:e]*=.35; I[:,-e:]*=.35; return I
def licht(I,x,y,r,f,s=1.): yy,xx=np.mgrid[:H_,:W_]; I+=A_(f)*(s*np.exp(-((xx-x)**2+(yy-y)**2)/(2*r*r)))[...,None]
def strich(I,p,q,d,f,s=1.):
    yy,xx=np.mgrid[:H_,:W_]; p,q=A_(p,float),A_(q,float); v=q-p; t=np.clip(((xx-p[0])*v[0]+(yy-p[1])*v[1])/(v@v),0,1); a=np.hypot(xx-p[0]-t*v[0],yy-p[1]-t*v[1]); m=np.clip(1.5-a/d,0,1)*t*s; I[:]=I*(1-np.clip(m,0,1)[...,None])+A_(f)*np.clip(m,0,1)[...,None]
def abschlepper(f='orange'):
    S=kiste((0,0,2.6),(21,6.6,1.),'stahl')+leg(auto('pickup',f,False),(5.5,0,1.6),m=(.62,1.02,1.1))+kiste((-5,0,3.6),(9,7,1.),'rost',farbe='gelb')+kiste((11.4,0,2.8),(1,8.6,2.4),'rost')+[q for i in range(5) for q in stachel((11.8,-3.6+i*1.8,2.6),(1,0,.1),2.4,.4)]
    S+=[q for v in(-1,1) for q in brett((-3,v*1.6,4),(-11,0,11),.7,.8,'lack',farbe='gelb')]+brett((-1.6,0,4),(-3.4,0,9),.8,.8,'stahl')+seil((-11,0,11),(-11,0,6),0,.16)+kiste((-11,0,5.6),(1,1,1.2),'stahl')+rohr((1,3.6,3),(1,3.6,10),.35,'rost',7)
    for x in(-7.2,-3.8,7): S+=[q for v in(-1,1) for q in leg(rad(2.1,1.8,14),(x,v*3.7,2.1))]
    return S
def buggy(f='gelb'):
    S=kiste((0,0,2.4),(12,3.4,1.2),'rost',farbe=f,ab=.4)+leg(kiste((0,0,0),(4.4,3.2,.5),'lack',farbe=f),(5.,0,3.2),y=10)+kiste((-4.4,0,3.8),(3,3,2),'motor'); k=[(3,1.9,3),(1.,1.8,6.2),(-2.6,1.8,6.2),(-5.4,1.6,3.2)]
    for v in(-1,1): S+=[q for a,b in zip(k,k[1:]) for q in stab((a[0],v*a[1],a[2]),(b[0],v*b[1],b[2]),.22,'stahl')]
    S+=stab((1,-1.8,6.2),(1,1.8,6.2),.22)+stab((-2.6,-1.8,6.2),(-2.6,1.8,6.2),.22)+rohr((-1,0,6.6),(4.4,0,7),.28,'stahl',7)+[q for i in range(5) for q in stachel((7.2,-1.6+i*.8,2.6),(1,0,.1),2.4,.26)]+scheinwerfer((1.4,1.,6.8),(1,0,0),.5)+scheinwerfer((1.4,-1.,6.8),(1,0,0),.5)
    for x,r in((-4.4,2.1),(4.8,1.7)): S+=[q for v in(-1,1) for q in leg(rad(r,1.5,14),(x,v*3.2,r))+stab((x,0,2.2),(x,v*3,r),.25)]
    return S
def staub(I,m,r,orte):
    q=rau(r,H_,W_,46,70,5)[...,None]; yy,xx=np.mgrid[:H_,:W_]
    for x,y,b,h,s in orte: d=np.clip(1.25-np.hypot((xx-x*W_)/(b*W_),(yy-y*H_)/(h*H_)),0,1)[...,None]*np.clip((q-.25)*2.6,0,1)*s; I[:]=I*(1-d)+A_((206,156,98))*(.7+.5*q)*d
def bauwerk(n):
    B=bau_modelle.baue(n); S=B.S
    if n=='JSBSCHL': S=bau_aus.stellung(B,'WURF',11)
    if n=='JSBPRESS': S=[s for s in S if s.knochen[:6]!='HAUFEN' or s.knochen=='HAUFEN03']
    z={'JSBWALL':1.05,'JSBSCHL':1.2}.get(n,1.2); V,m=render(S,-40 if n!='JSBWALL' else -30,27,z,G=1024 if n in bau_modelle.KLEIN else 2048); I=himmel(BAUTEN.index(n)+5); I[~m]=V[~m]; return I
def szene(n):
    r=np.random.default_rng(len(n)+40); D=[]
    if n=='PLUENDER':
        for x,y,z,f in((10,-7,0,'orange'),(-20,9,5,'gelb'),(-40,-12,-6,'rot')): D+=leg(abschlepper(f),(x,y,0),z=z)
        D+=leg(leg(wanne('oliv',24),(0,0,0)),(42,2,-.8),z=120,x=8)+leg(panzerturm('oliv'),(44,-14,.6),z=60,y=24)+boden(190,150,5,h=.05); V,m=render(D,-58,19,3.0,(12,-3,8)); I=himmel(30,(90,48,34),(240,166,92)); I[~m]=V[~m]; staub(I,m,r,((.10,.62,.24,.22,.9),(.30,.80,.22,.14,.75),(.02,.4,.2,.2,.7))); licht(I,.86*W_,.34*H_,26,(255,120,30),.9); licht(I,.86*W_,.40*H_,60,(255,90,20),.35)
    if n=='KONVOI':
        for i,(x,y,f) in enumerate(((22,0,'gelb'),(6,-13,'rot'),(4,12,'tuerkis'),(-13,-3,'orange'),(-27,-15,'weiss'),(-28,10,'gruen'))): D+=leg(buggy(f),(x,y,.6*(i%2)),z=(i%3-1)*5,y=-5*(i%2))
        D+=boden(150,80,8,h=.05); V,m=render(D,-32,19,3.0,(3,-2,8)); I=himmel(33); I[~m]=V[~m]; staub(I,m,r,((.12,.52,.30,.24,.95),(.42,.42,.24,.14,.7),(.2,.88,.26,.12,.6)))
    if n=='AUFERSTEHUNG':
        D+=leg(wanne('stahl',26),(4,-3,2.6),z=-8,y=-17)+leg(panzerturm('braun',nr='13')+leg(kanone(),(6,0,2),y=-12),(3,-3,8.6),z=-8,y=-17)+leg(auto('van','braun',False),(-20,16,1.4),z=24,y=-14)+leg(auto('limo','stahl',False),(-10,-23,.8),z=-30,y=-10)+leg(halde(13,11,6,5,8,14),(-22,-8,0))+boden(130,80,4,h=.05); n_=D
        naht=[]
        for s in n_[:140]:
            if s.stil=='panzer' and max(s.gr)>4: P=s.P+s.N*.1; naht+=[(P[i,j],P[i,j+1]) for i in(0,P.shape[0]-1) for j in range(P.shape[1]-1)]+[(P[i,j],P[i+1,j]) for j in(0,) for i in range(P.shape[0]-1)]
        for a,b in naht[::2]:
            if np.linalg.norm(b-a)>.6: D+=stab(a,b,.17,'glut',3)
        V,m=render(D,-34,20,3.0,(-2,-3,10)); I=himmel(36,(22,26,40),(120,66,44)); I[~m]=V[~m]*A_((.62,.60,.72)); g=((V[...,0]>200)&(V[...,1]>80)&(V[...,2]<95)&(V[...,0]-V[...,2]>130)&~m)[...,None]; I=np.where(g,V*1.1,I); k=np.repeat(g.astype(float),3,2)
        for _ in range(3):
            for ax in(0,1): k=sum(np.roll(k,j,ax) for j in range(-7,8))/15
        I+=k*A_((255,110,24))*2.2
        for _ in range(60): x,y=r.uniform(.15,.9)*W_,r.uniform(.05,.8)*H_; licht(I,x,y,r.uniform(1.2,2.4),(255,190,90),.9)
    if n=='SCHROTTREGEN':
        T=[(-16,-6,30,bau_modelle.baue('JSBTEIL2').S,30,.9),(14,8,34,auto('limo','rot'),-30,1.2),(20,-20,17,auto('van','tuerkis'),20,1.2),(-4,18,16,bus(26),45,.9),(-22,-26,12,leg(panzerturm('sand')+leg(kanone(),(6,0,2)),(0,0,0)),70,.9)]
        for x,y,z,S,w,g in T: D+=leg([s for s in S if s.P[...,2].max()>1.5],(x,y,z),z=w,y=35,x=w*.8,m=g)
        D+=leg(container(20,'gruen'),(3,-4,-1),z=25,x=16)+leg(halde(12,10,6,8,7,16),(6,0,0))+boden(120,90,6,h=.05); V,m=render(D,-40,14,1.9,(1,-3,21)); I=himmel(39,(58,30,32),(226,112,58))
        for x,y in((.30,.36),(.62,.20),(.80,.50),(.52,.52),(.18,.62)): strich(I,((x-.34)*W_,(y-.52)*H_),(x*W_,y*H_),13,(96,62,48),.62); strich(I,((x-.24)*W_,(y-.37)*H_),(x*W_,y*H_),5,(255,168,80),.8)
        I[~m]=V[~m]; licht(I,.52*W_,.84*H_,70,(255,130,40),.65); licht(I,.52*W_,.86*H_,26,(255,220,140),.6); staub(I,m,r,((.3,.9,.3,.12,.7),(.75,.9,.3,.12,.7)))
    return I
def lager(st):
    """Umschalter: Zahnrad, darin Winkel wie Rangabzeichen; 0 aus, 1 Veteran, 2 Elite, 3 Held"""
    r=np.random.default_rng(50+st); I=himmel(44)*(.34 if st==0 else .52); y,x=np.mgrid[:H_,:W_].astype(float); X=(x-W_/2)/(H_*.44); Y=-(y-H_/2)/(H_*.44); R=np.hypot(X,Y); a=np.arctan2(Y,X); t=np.clip((np.cos(a*10)+.25)*4,0,1); rad=R<(.83+.15*t); nabe=R<.60; ring_=(R>.60)&(R<.66)
    n=rau(r,H_,W_,30,30,5)[...,None]; ro=rosttoene(r,H_,W_,18.); c=dict([(0,(112,106,100)),(1,(176,126,72)),(2,(192,196,200)),(3,(232,178,66))])[st]; M=A_(c)*(.70+.5*n); q=gleich(n[...,0])[...,None]>(.62 if st<2 else .80); M=np.where(q,ro*(.8 if st else .55),M); l=.80+.38*np.clip((-X*.5+Y*.8)/np.maximum(R,.01),-1,1)*np.clip((R-.6)*4,.2,1); M=M*l[...,None]
    sch=np.roll(np.roll(rad,9,0),7,1); I[sch]*=.35; I[rad]=M[rad]; I[nabe]=(A_((40,32,28))*(.7+.6*n))[nabe]; I[ring_&rad]*=.45; I[(R>.655)&(R<.675)]*=1.5
    for i in range(10): b=i*math.pi/5+math.pi/10; m=np.hypot(X-.74*math.cos(b),Y-.74*math.sin(b)); I[m<.045]=A_((60,44,34)); I[(m<.03)]=A_((190,170,140))
    gold={0:(96,90,84),1:(214,140,70),2:(216,222,228),3:(255,206,84)}[st]
    def winkel(yo): u=Y-yo+np.abs(X)*.62; return (np.abs(u)<.082)&(np.abs(X)<.42)
    L={0:[0.10],1:[.12],2:[.24,-.02],3:[.12,-.12,-.36]}[st]
    if st==3: w_=math.pi/5; b=np.arctan2(X,Y-.30); q=np.abs((b+w_)%(2*w_)-w_); rr=np.hypot(X,Y-.30); o,i_=.25,.105; S=rr*(np.sin(q)*(o-i_*math.cos(w_))+np.cos(q)*i_*math.sin(w_))<o*i_*math.sin(w_)
    for m in [winkel(v) for v in L]+([S] if st==3 else []): s2=np.roll(np.roll(m,5,0),4,1); I[s2&nabe]*=.35
    for m in [winkel(v) for v in L]+([S] if st==3 else []): kante=m&~(np.roll(m,3,0)&np.roll(m,-3,0)); I[m]=(A_(gold)*(.82+.32*n)*(.85+.35*np.clip(Y+.5,0,1))[...,None])[m]; I[kante]*=1.25
    if st==0: m=(np.abs(X+Y)<.085)&(R<.93); I[np.roll(m,5,0)&(R<.95)]*=.4; I[m]=(A_((176,40,28))*(.75+.4*n))[m]
    if st==3: licht(I,W_/2,H_*.34,60,(255,180,60),.30)
    for i in range(3): xx=.08+.84*(i%2); 
    return I
def feld(n): return fertig(lager(int(n[-1])) if n.startswith('LAGER') else bauwerk(n) if n in BAUTEN else szene(n))
def blatt_(nur_=None):
    I=np.zeros((1024,2048,3),np.uint8)
    if nur_: q=pickle.load(open(ARB+'/SYMBOLE.p','rb'))[0]['Art/Textures/SchrottBautenSYMB.tga']; I=np.frombuffer(q[18:],np.uint8).reshape(1024,2048,3)[::-1,:,::-1].copy()
    for i,n in enumerate(REIHE):
        if nur_ and n not in nur_: continue
        I[i//8*FH:(i//8+1)*FH,i%8*FB:(i%8+1)*FB]=feld(n); print(n,flush=True)
    pickle.dump(({'Art/Textures/SchrottBautenSYMB.tga':tga(I)},{}),open(ARB+'/SYMBOLE.p','wb')); write_png(BILD+'/SchrottBauten_symbole.png',np.ascontiguousarray(I[:FH*3]))
