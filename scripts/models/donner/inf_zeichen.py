"""Knopfbilder: GARD, SPEER, MOEN, TOCHT, dann Blitz rufen, Mastsprung, Erdung. Felder 256x204, 8 je Reihe, Blatt 2048x256."""
from inf_vier import *; from inf_blick import bild_
B_,H_,S_=256,204,2; LEER=(255,0,255); TEAMF=(.96,.74,.24)
def zacken(p,q,rng,streu=.22,tief=6):
    """Blitzlinie durch Halbieren und Verschieben"""
    P=[vek(p),vek(q)]
    for i in range(tief):
        O=[P[0]]
        for a,b in zip(P,P[1:]): d=b-a; O+=[(a+b)/2+vek((-d[1],d[0]))*rng.normal(0,streu),b]
        P=O; streu*=.86
    return vek(P)
def blitz(I,p,q,seed,stark=1.,aeste=3,farbe=(150,196,255),streu=.16):
    """malt einen verzweigten Blitz mit Schein; Punkte in Bildpunkten (x,y)"""
    r=np.random.default_rng(seed); L=[(zacken(p,q,r,streu),stark)]; h,b=I.shape[:2]; yy,xx=np.mgrid[:h,:b].astype(float)
    for _ in range(aeste): P=L[0][0]; i=int(r.integers(len(P)//6,len(P)*4//5)); d=(vek(q)-vek(p)); w=r.choice((-1,1))*r.uniform(.4,.9); e=vek((d[0]*math.cos(w)-d[1]*math.sin(w),d[0]*math.sin(w)+d[1]*math.cos(w)))*r.uniform(.18,.38); L.append((zacken(P[i],P[i]+e,r,streu,5),stark*.5))
    for P,s in L:
        D=np.full((h,b),1e9)
        for a,e in zip(P,P[1:]): d=e-a; l=max(d@d,1e-6); t=np.clip(((xx-a[0])*d[0]+(yy-a[1])*d[1])/l,0,1); D=np.minimum(D,np.hypot(xx-a[0]-t*d[0],yy-a[1]-t*d[1]))
        I+=(np.exp(-(D/(24*s))**1.1)*.55*s)[...,None]*c(farbe)+(np.exp(-(D/(5.5*s))**2)*.9)[...,None]*c(farbe); I+=(np.clip(2.6*s-D,0,1))[...,None]*c((255,255,255))
    return I
def himmel(seed,boden=.80,licht=(.72,.30)):
    """Gewitterhimmel ueber den Daechern eines Tempels, Wolkenlicht im Punkt licht"""
    h,b=H_*S_,B_*S_; r=np.random.default_rng(seed); y,x=np.mgrid[:h,:b]; u,v=x/b,y/h; n=rauschen(r,h,b,150,5); m=rauschen(r,h//2+1,b//5+1,30,4).repeat(2,0)[:h].repeat(5,1)[:,:b]
    I=c((16,20,48))+(c((74,62,122))-c((16,20,48)))*np.clip(v*1.05,0,1)[...,None]; w_=np.clip((n*.65+m*.35-.38)*3.2,0,1); g=np.exp(-(((u-licht[0])/.38)**2+((v-licht[1])/.42)**2)); I=I*(1-w_[...,None]*.55)+c((112,122,176))*(w_*(.35+.9*g))[...,None]; I+=(g*70)[...,None]*c((.55,.75,1.2))
    def dach(cx,by,w,hh,f):      # geschwungenes Dach als Schattenriss
        t=np.abs(u-cx)/w; ok=t<1; o=by-hh*np.clip(1-t,0,1)**1.7-.035*np.clip((t-.72)/.28,0,1)**2*2; I[ok&(v>o)&(v<by+.012*(1-t))]=f; I[(np.abs(u-cx)<w*.55)&(v>=by)&(v<by+.16)]=vek(f)*.8
    for cx,s in((.14,1.),(.90,.8)):
        for i in range(3): dach(cx,boden-.05-.13*i*s,(.20-.045*i)*s,.085*s,(20+6*i,18+5*i,42+9*i))
    k=v>boden; I[k]=(c((34,30,52))*(1.2-.5*(v[k]-boden)/(1-boden))[:,None]*(.8+.5*n[k][:,None])); return I
def lege(I,O,wi,ne,m,hoch_,dx=0,dy=0,glut=0):
    """stellt ein Modell vor den Hintergrund; glut = Anteil weissblaues Leuchten"""
    h,b=I.shape[:2]; V=bild_(O,b,h,wi,ne,m,hoch_,grund=LEER).astype(float); w_=~(V==c(LEER)).all(2); V=np.roll(V,(dy,dx),(0,1)); w_=np.roll(w_,(dy,dx),(0,1)); V=V*1.16+8
    if glut: V=V*(1-glut)+(V.mean(2,keepdims=True)*.8+110)*c((.72,.90,1.25))*glut
    r=w_.astype(float)
    for _ in range(8): r=(np.roll(r,2,0)+np.roll(r,-2,0)+np.roll(r,2,1)+np.roll(r,-2,1))/4        # Lichtsaum
    I+=(np.clip(r,0,1)*(1-w_)*(46+150*glut))[...,None]*c((.6,.8,1.25)); I[w_]=V[w_]; return I
def fertigfeld(I):
    I=I.reshape(H_,S_,B_,S_,3).mean((1,3)); y,x=np.mgrid[-1:1:H_*1j,-1:1:B_*1j]; I=I*(1.05-.24*(x*x+y*y)/1.4)[...,None]; I[:3]=I[-3:]=c((176,132,56)); I[:,:3]=I[:,-3:]=c((176,132,56)); I[3:4,3:-3]=I[-4:-3,3:-3]=c((52,34,24)); I[3:-3,3:4]=I[3:-3,-4:-3]=c((52,34,24)); return np.clip(I,0,255).astype(np.uint8)
def hellX(X): return (X[0],X[1],np.clip(X[2]*1.12+6,0,255),X[3])
BUST={'JDIGARD':('NICNSC_STA',3,28,8,10.6,(.3,.4,11.4)),'JDISPEER':('NIMSST_STA',3,42,9,10.6,(.4,-.2,12.2)),'JDIMOEN':('NIHERO_STA',3,28,8,10.2,(.2,-.7,12.4)),'JDITOCHT':('NIOFCR_SLP',10,26,7,12.4,(.6,-.3,12.9))}
def brust(n,f,X):
    an_,b,wi,ne,hh,m=BUST[n]; I=himmel(sum(map(ord,n))); I=blitz(I,(B_*S_*.86,-10),(B_*S_*.70,H_*S_*.80),len(n)*7+ord(n[4]),.9,3); return fertigfeld(lege(I,pose(f,hellX(X),an_,b,farbe=TEAMF),wi,ne,c(m),hh))
def mast():
    """kleiner Hochspannungsmast im Tempelstil, nur fuer das Bild"""
    S=[]; Z=(0,0,1)
    for a in(45,135,225,315): q=math.radians(a); P=lambda r,z:(r*math.cos(q),r*math.sin(q),z); S+=rohr(P(2.6,0),P(.8,17),.26,'d_metall',7,farbe=(150,34,34))
    for z,r in((3.4,2.15),(7.2,1.75),(11.,1.35)): S+=block((0,0,z),(r*1.9,r*1.9,.24),'d_metall',.05,**G)
    for z,r in((8.8,3.4),(14.6,2.7)):
        a=np.linspace(0,2*math.pi,25); S.append(Stueck([[((1+.10*max(0,math.cos(4*(t-math.pi/4)))*k_)*r*k_*math.cos(t),(1+.10*max(0,math.cos(4*(t-math.pi/4)))*k_)*r*k_*math.sin(t),z+1.7*(1-k_)**1.4+.35*max(0,math.cos(4*(t-math.pi/4)))*k_**3) for t in a] for k_ in(.12,.35,.6,.82,1.)],'d_metall',(0,0,z-3),zu=True,farbe=(44,64,140),ring=((.86,1.,GOLDD),)))
    for v in(1,-1): S+=rohr((0,0,13.2),(0,v*4.4,13.8),.18,'d_metall',7,**G)+isolator((0,v*4.2,13.7),(0,0,-1),.55,4,1.7)
    S+=spule((0,0,16.6),Z,.75,1.6,WEIN)+isolator((0,0,18.2),Z,.75,4,1.9)+[kugel((0,0,20.6),.62,'d_metall',12,7,**G)]
    for s in S: s.K=[0]*s.P.shape[0]
    with stil.fassung('D'): A,_=atlas(S,512,5)
    V,N,U,T,_=netzk(S); return [(V,N,U,T,np.clip(A*1.15+6,0,255),(1,1,1))]
def schieb(O,t,g=1.): return [(o[0]*g+c(t,float),*o[1:]) for o in O]
def ringe(I,x,y,seed,r=(20,46,78)):
    """leuchtende Wellen und Risse im Boden"""
    h,b=I.shape[:2]; yy,xx=np.mgrid[:h,:b]; d=np.hypot(xx-x,(yy-y)*2.7); n=rauschen(np.random.default_rng(seed),h,b,18,3)
    for q in r: I+=(np.exp(-((d-q*1.0-10*(n-.5))/4.)**2)*150*(1-q/140))[...,None]*c((.55,.85,1.3))
    I+=(np.exp(-(d/30)**2)*190)[...,None]*c((.8,.95,1.2)); R=np.random.default_rng(seed+1)
    for a in np.linspace(0,2*math.pi,9)[:-1]+.3: blitz(I,(x,y),(x+88*math.cos(a),y+32*math.sin(a)),int(R.integers(1e6)),.45,1)
    return I
def rufen(f,X):
    h,b=H_*S_,B_*S_; I=himmel(11,.82,(.70,.16)); I=blitz(I,(b*.66,-20),(b*.76,h*.86),5,1.7,5); I=ringe(I,b*.76,h*.87,3,(16,40,70)); O=pose(f,hellX(X),'NIOFCR_CHA',83,farbe=TEAMF); return fertigfeld(lege(I,O,42,8,c((0,0,9.6)),21.,dx=-int(b*.22),dy=8))
def sprung(f,X):
    h,b=H_*S_,B_*S_; I=himmel(23,.84,(.5,.35)); M_=mast(); I=lege(I,M_,40,6,c((0,0,10.4)),24.5,dx=-int(b*.36)); I=lege(I,M_,40,6,c((0,0,10.4)),34.,dx=int(b*.36),dy=18); p,q=(b*.165,h*.12),(b*.855,h*.30); m=(b*.50,h*.47)
    I=blitz(I,p,m,8,1.1,3); I=blitz(I,m,q,9,1.1,3); I=lege(I,pose(f,hellX(X),'NIOFCR_RNA',12,farbe=(1,1,1)),70,8,c((-1.,0,10.2)),29.,dx=0,dy=0,glut=.72); I=blitz(I,(b*.42,h*.62),(b*.585,h*.33),31,.6,2); return fertigfeld(I)
def erdung(f,X):
    h,b=H_*S_,B_*S_; I=himmel(37,.80,(.36,.10)); O=pose(f,hellX(X),'NIHERO_STA',0,farbe=TEAMF); wi,ne,m,hh=28,10,c((0,-1.2,8.4)),19.5; dx=int(b*.10); p=faust(f,-1,'NIHERO_STA',0); a_,b__=math.radians(wi),math.radians(ne); fw=-c((math.cos(a_)*math.cos(b__),math.sin(a_)*math.cos(b__),math.sin(b__))); r=np.cross(fw,(0,0,1.)); r/=np.linalg.norm(r); u=np.cross(r,fw); s=h/hh; P=lambda z:(b/2+s*((c((p[0],p[1],z))-m)@r)+dx,h/2-s*((c((p[0],p[1],z))-m)@u)); fu,ko=P(.1),P(16.3)
    I=ringe(I,*fu,7,(22,52,92,128)); I=lege(I,O,wi,ne,m,hh,dx=dx); I=blitz(I,(ko[0]-90,-20),ko,12,.9,4); L=blitz(np.zeros_like(I),ko,fu,77,.7,0,streu=.05); I+=L*.8; return fertigfeld(I)
REIHE=['JDIGARD','JDISPEER','JDIMOEN','JDITOCHT','rufen','sprung','erdung']
def blattbild(F_):
    I=np.zeros((256,2048,3),np.uint8)
    for i,n in enumerate(REIHE): I[:H_,i*B_:(i+1)*B_]=F_[n]
    return I
