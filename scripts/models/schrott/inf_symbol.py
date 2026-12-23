"""Knopfbilder der Schrottbaron-Infanterie: 4 Brustbilder und 2 Faehigkeiten vor Schrottplatz im Abendlicht, Felder 256x204.
python inf_symbol.py <Bild.png>  zeigt das Blatt"""
import sys; from inf_leute import *; from inf_bild import aufnahme
F=(256,204); REIHE=['JSISCHW','JSIPLUEN','JSIHARP','JSIROST','WIEDERBELEBEN','NIETENSCHUSS']; GOLD_=(1.0,.70,.22)
STAND={'JSISCHW':('UIWRKR_STA',0,28,8,10.4,(.6,.2,-1.5)),'JSIPLUEN':('UIRGRD_STN',0,-4,8,9.8,(.8,.5,-1.7)),'JSIHARP':('UITUNF_STA',0,32,8,11.2,(1.0,-.2,-1.3)),'JSIROST':('UIHERO_STA',0,18,10,10.6,(1.6,-.4,-1.6))}
def himmel(b,h,seed,ton=0):
    """Abendhimmel mit tiefer Sonne, davor Schrotthaufen, Kran und Wrackteile als Schattenriss"""
    r=np.random.default_rng(seed); y,x=np.mgrid[:h,:b]; Y,X=y/h,x/h; a,m,u=((70,40,46),(196,92,40),(252,190,96)) if not ton else ((24,26,36),(92,52,40),(210,112,46)); t=np.clip(Y/.72,0,1)[...,None]; I=np.where(t<.6,c(a)+(c(m)-c(a))*t/.6,c(m)+(c(u)-c(m))*(t-.6)/.4).astype(float); I*=.80+.42*welle(r,h,b,h*.10,h*.7,4)[...,None]; sx=r.uniform(.75,1.05); d=np.hypot(X-sx,Y-.55); I+=c((120,80,30))*np.exp(-(d/.30)**2)[...,None]; I=np.where((d<.085)[...,None],c((255,232,170)),I)
    for k,(basis,amp,f) in enumerate(((.60,.12,(120,62,40)),(.74,.17,(58,34,28)))):
        kante=basis-amp*(np.abs(np.sin(x[0]/h*(3.1+k)+r.uniform(0,6)))*.6+.4*np.abs(np.sin(x[0]/h*(9+3*k)+r.uniform(0,6)))); kante+=.02*np.round(welle(r,1,b,2,h*.05,2)[0]*4)
        for _ in range(4):                                                        # herausragende Traeger und Kotfluegel
            p,w,l=r.uniform(0,b/h),r.uniform(-.6,.6),r.uniform(.05,.14); q=np.abs(x[0]/h-p)<.012; g=np.abs((X-p)-w*(kante.mean()-Y))<.010; I=np.where((g&(Y<basis)&(Y>basis-amp-l))[...,None],c(f)*.9,I)
        I=np.where((Y>kante)[...,None],c(f)*(.75+.5*welle(r,h,b,h*.05,h*.05,3))[...,None],I)
    if seed%2:                                                                    # Kran
        p=.22; g=(np.abs(X-p)<.012)&(Y>.16)|(np.abs(Y-.17-.10*(X-p))<.010)&(X>p-.12)&(X<p+.48)|(np.abs(X-p-.40)<.004)&(Y>.2)&(Y<.40)|(np.abs(X-p-.40)<.05)&(np.abs(Y-.42)<.022); I=np.where((g&(Y<.7))[...,None],c((58,34,28)),I)
    return np.clip(I,0,255)
def bild_(O,wi,ne,hoehe,mitte,seed,s=2,ton=0):
    G=(255,0,255); V=aufnahme(O,F[0]*s,F[1]*s,wi,ne,hoehe,mitte,G).astype(float); w=(V==c(G)).all(2); V=V*1.16+8
    f=np.zeros(w.shape); f[1:-1,1:-1]=(~w)[1:-1,1:-1]&(w[:-2,1:-1]|w[1:-1,2:]|w[:-2,2:]); V=np.where(f[...,None]>0,V*.45+c((255,196,110))*.6,V); V[w]=himmel(F[0]*s,F[1]*s,seed,ton)[w]; return V           # Lichtkante von der Sonne
def punkt(P,wi,ne,hoehe,mitte,s=2):
    a,b=rad_(wi),rad_(ne); fw=-c((math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b))); r=ein(np.cross(fw,(0,0,1.))); u=np.cross(r,fw); M=F[1]*s/hoehe; q=c(P,float)-c(mitte); return F[0]*s/2+M*(q@r),F[1]*s/2-M*(q@u)
def funken(V,x,y,n,l,seed,um=(-math.pi,math.pi),farbe=(255,206,120),kern=20,s=2):
    r=np.random.default_rng(seed); h,b=V.shape[:2]; yy,xx=np.mgrid[:h,:b]; A=np.zeros((h,b)); d=np.hypot(xx-x,yy-y)
    for _ in range(n):
        w=r.uniform(*um); L=l*s*r.uniform(.3,1.)**1.3; v=r.uniform(.25,.7); T=np.linspace(.12,1,int(L*1.2)+3)
        for t in T:
            p,q=x+math.cos(w)*L*t,y+math.sin(w)*L*t+v*L*t*t*.45; i,j=int(q),int(p)
            if 0<=i<h-1 and 0<=j<b-1: A[i:i+2,j:j+2]=np.maximum(A[i:i+2,j:j+2],1.15-.8*t)
    V=V+c(farbe)*(A[...,None]*1.1); return V+(c((255,250,235))*np.exp(-(d/(kern*s*.35))**2)[...,None]*1.6+c(farbe)*np.exp(-(d/(kern*s))**2)[...,None]*.75)
def rahmen(V,s=2):
    V=np.clip(V,0,255).reshape(F[1],s,F[0],s,3).mean((1,3)); y,x=np.mgrid[-1:1:F[1]*1j,-1:1:F[0]*1j]; V=V*(1.05-.24*(x*x+y*y))[...,None]; e=4; m=np.ones(V.shape[:2],bool); m[e:-e,e:-e]=0; V[m]=c((112,72,44)); m[e-1:-e+1,e-1:-e+1]=0; n=m.copy(); n[1:-1,1:-1]=0; V[e-1:-e+1,[e-1,-e]]=(52,30,20); V[[e-1,-e],e-1:-e+1]=(52,30,20)
    for i in(2,-3):
        for j in range(8,F[0]-4,24): V[i-1:i+2 if i>0 else i+2,j-1:j+2]=(206,170,120)
    return np.clip(V,0,255)
def koerper(S,G,seed):
    """Szenenteile als Netze fuer die Vorschau"""
    malen.AKT=(malen.Gitter(S,.25),None); a=[s for s in S if s.stil!='team']; A,_=atlas(a,G,seed)
    for s in a: s.K=[0]*s.P.shape[0]
    V,N,T,Fl,_=netzk(a); return [(V,N,T,Fl,ton(A),(1,1,1))]
def wagenwrack():
    """ausgebrannter Kleinlaster: Haube, Kuehler, Dach auf Saeulen, ein Rad ab"""
    B=dict(farbe=(92,104,92),rost=.85,ab=1.); S=block((0,0,2.0),(11,5.6,1.9),'blech',.4,naht=(.35,),**B)+block((3.6,0,3.3),(3.6,5.2,1.1),'blech',.35,neig=4,**B)+block((5.55,0,2.4),(.25,4.0,1.2),'stahl',.05,rille=.32,farbe=(90,84,78))+block((-1.6,0,6.1),(4.6,4.9,.35),'blech',.12,neig=-3,**B)+block((5.6,0,1.25),(.5,6.0,.55),'stahl',.1,rost=.6)
    for x,k in((1.0,1.),(-3.6,-.5)):
        for v in(1,-1): S+=rohr_((x+k*.7,v*2.4,2.9),(x,v*2.2,6.0),.20,'blech',6,**B)
    for x,v in((3.5,1),(-3.4,1),(-3.4,-1)): S+=[dreh((x,v*2.45,1.25),(0,v,0),[(0,.9),(.15,1.3),(.75,1.3),(.9,.9)],'reifen',14),scheibe((x,v*3.36,1.25),(0,v,0),.9,'stahl',14,rost=.6)]
    for v in(1,-1): S+=[dreh((5.6,v*2.05,3.0),(1,0,0),[(0,.62),(.25,.62)],'stahl',12),scheibe((5.86,v*2.05,3.0),(1,0,0),.52,'glas' if v>0 else 'schwarz',12,farbe=(210,190,140))]
    return S
def motorblock():
    """Reihenmotor: Block mit Ventildeckel, Kruemmer, Riemenscheiben; vorn das Austrittsloch mit aufgebogenen Zacken"""
    B=dict(farbe=(120,72,48),rost=.6,niet=.8); S=block((-1.2,0,0),(6.4,4.4,4.6),'blech',.35,**B)+block((-1.3,0,2.75),(6.0,2.6,.95),'blech',.25,farbe=(170,52,34),rost=.35)+block((-1.3,0,-2.7),(5.6,3.4,1.0),'stahl',.2)
    for i in range(4): S+=[dreh((-3.6+1.5*i,.0,3.2),(0,0,1),[(0,.34),(.35,.34),(.36,.20),(.8,.18)],'messing',9)]+[seil([(-3.6+1.5*i,2.2,1.5),(-3.6+1.5*i,3.1,1.4),(-3.6+1.5*i,3.4,.5),(-3.4+1.35*i,3.4,-.5)],.34,'stahl',7,rost=.7)]
    S+=rohr_((-4.2,3.4,-.6),(1.4,3.4,-.6),.46,'stahl',10,rost=.7); o=c((2.02,-.2,.45))
    S+=[scheibe(o,(1,0,0),1.15,'schwarz',16)]
    for i in range(9): a=2*math.pi*i/9; e=c((0,math.cos(a),math.sin(a))); t=c((0,-math.sin(a),math.cos(a))); l=.95+.35*(i%2); S+=beid([[o+e*1.05-t*.40,o+e*1.05+t*.40],[o+e*1.30+(l*.55,0,0)-t*.24,o+e*1.30+(l*.55,0,0)+t*.24],[o+e*1.62+(l,0,0)-t*.03,o+e*1.62+(l,0,0)+t*.03]],'stahl',('dir',*(-e*.8+c((-.4,0,0)))),farbe=(196,180,160),rost=.2)
    S+=zahnrad((2.35,1.45,-1.45),(1,0,0),.85,12,.40)+[dreh((2.05,-1.5,-1.55),(1,0,0),[(0,.62),(.15,.70),(.3,.60),(.45,.70),(.6,.62)],'stahl',14),scheibe((2.65,-1.5,-1.55),(1,0,0),.6,'stahl',14,farbe=(150,140,128))]
    N=o+(4.6,0,0); S+=[dreh(N,(1,0,0),[(-3.4,.72),(-.1,.72),(0,.72)],'stahl',14,farbe=(206,150,96),blau=.75,rost=.1),dreh(N,(-1,0,0),[(3.0,.72),(3.0,1.22),(3.2,1.30),(3.6,1.05),(3.9,.4),(3.95,.02)],'stahl',14,farbe=(170,150,130)),dreh(N,(1,0,0),[(0,.72),(.20,.66),(.38,.42),(.44,.02)],'glut',12,farbe=(255,150,50))]
    return S,N
def feld(n,fX=None):
    i=REIHE.index(n); s=2
    if n in STAND:
        f,X=fX or (lambda f:(f,fertig(f,1024,sum(map(ord,n)))))(ALLE[n]()); a,b,wi,ne,ho,dm=STAND[n]; O=pose(f,X,a,b,farbe=GOLD_); k=welt(f.P,lokal(animation(a),b))[f.i['KOPF']][:3,3]; O=[(np.where(o[0][:,2:3]<-50,0*o[0]+k-(30,0,9),o[0]),*o[1:]) for o in O]; return rahmen(bild_(O,wi,ne,ho,k+c(dm),i+3))
    if n=='WIEDERBELEBEN':
        f,X=fX or (lambda f:(f,fertig(f,1024,1)))(schweisser()); a,b='UIWRKR_MS',5; O=pose(f,X,a,b,farbe=GOLD_); M=welt(f.P,lokal(animation(a),b)); j=f.nm.index('BONE_MINED'); t=(M[j]@c((-1.0,-.55,-6.9,1)))[:3]; O=[(np.where(o[0][:,2:3]<-50,0*o[0]+c((-8,0,3)),o[0]),*o[1:]) for o in O]
        W=koerper(bewege(wagenwrack(),t+c((3.0,-1.6,-3.75)),dreh_=-62),1024,3); wi,ne,ho=58,13,19.0; mi=c(t)+c((-.6,-.6,6.6)); V=bild_(O+W,wi,ne,ho,mi,7,ton=1); x,y=punkt(t,wi,ne,ho,mi); return rahmen(funken(V,x,y,130,95,4,(-2.9,.2),(255,196,96),26))
    S,N=motorblock(); W=koerper(S,1024,5); wi,ne,ho=60,18,10.4; mi=c((2.3,.3,.4)); V=bild_(W,wi,ne,ho,mi,9,ton=1); x,y=punkt(N-c((4.4,0,0)),wi,ne,ho,mi); V=funken(V,x,y,60,105,8,(-2.35,2.35),(255,170,70),4); return rahmen(V)
def blatt(B):
    I=np.zeros((256,2048,3),np.uint8)
    for i,n in enumerate(REIHE): I[:F[1],i*256:i*256+F[0]]=B[n]
    return I
if __name__=='__main__':
    from terrainhd import write_png; N=sys.argv[2:] or REIHE; B=[feld(n) for n in N]; B+=[B[0]*0]*(-len(B)%3); write_png(sys.argv[1],np.ascontiguousarray(np.concatenate([np.concatenate(B[i:i+3],1) for i in range(0,len(B),3)]).astype(np.uint8)))
