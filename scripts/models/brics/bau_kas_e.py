"""JBBKAS_E / _ES: die Kaserne fast zerstoert. Eigener Bau mit eigenen Blaettern, damit die uebrigen Zustaende unberuehrt bleiben.
Fluegel w2 eingestuerzt, Kopf des Wachturms abgebrochen und in den Hof gekippt, Kletterturm umgefallen, Tarnnetz zerrissen und verbrannt."""
from bau_teile import *
import bau_kas
RUSS=(74,68,60); INNEN=(150,152,130)
def eisen(p,ri,r,l=2.2,n=1):
    """Bewehrung, die aus einer Bruchkante ragt"""
    O=[]
    for _ in range(n): q=A_(p,float)+A_(ri,float)*l*r.uniform(.4,.7)+r.normal(0,.18,3); O+=rohrzug([p,q,q+A_(ri,float)*l*.3+(r.uniform(-.5,.5),r.uniform(-.5,.5),-r.uniform(.2,1.1))],.085,'kabel',3)
    return O
def scholle(U,d=.7,oben='dach',unten='beton',bruch=(),seed=1,ko={},ku={}):
    """Deckenplatte um z=0; Kanten in bruch sind gezackt und tragen Bewehrung"""
    r=np.random.default_rng(seed); U=A_(U,float); n=len(U); V=[]; br=[]; m=U.mean(0)
    for i in range(n):
        a,b=U[i],U[(i+1)%n]; V.append(a); br.append(i in bruch)
        if i in bruch:
            k=max(2,int(np.linalg.norm(b-a)/1.5)); e=(b-a)/np.linalg.norm(b-a); nn=A_((e[1],-e[0])); nn=nn if nn@(a-m)>0 else -nn
            for j in range(1,k): V.append(a+(b-a)*(j+r.uniform(-.25,.25))/k+nn*r.uniform(-1.3,.75)); br.append(True)
    O=flaeche(V,d/2,oben,(0,0,1),**ko)+flaeche(V,-d/2,unten,(0,0,-1),**ku); k=len(V)
    for i in range(k):
        a,b=V[i],V[(i+1)%k]; e=b-a; l=np.linalg.norm(e); nn=A_((e[1],-e[0],0))/l; nn=nn if nn[:2]@(a-m)>0 else -nn; O.append(Stueck([[(*a,-d/2),(*a,d/2)],[(*b,-d/2),(*b,d/2)]],'bruch' if br[i] else 'beton',nn,**({} if br[i] else dict(glatt_=1))))
        if br[i] and r.random()<.8: O+=eisen((*(a+b)/2,0),nn,r,2.4)
    return O
def wand(p0,p1,H,d=.8,z0=.3,fenster=(),aussen=1,seed=1,farbe=None,innen_=INNEN,reihen=(3.4,6.2,8.6,11.2,14.)):
    """Mauer von p0 nach p1 mit abgebrochener Krone H (Hoehen je Stuetzstelle), echten Fensteroeffnungen in den Feldern fenster; aussen: Seite links(1)/rechts(-1) ist die Fassade"""
    r=np.random.default_rng(seed); p0,p1=A_(p0,float),A_(p1,float); n=len(H)-1; e=(p1-p0)/n; l=np.linalg.norm(e); t=e/l; nn=A_((-t[1],t[0]))*aussen; O=[]; Z=[z0,*reihen,99.]
    P=lambda i,s,z:(*(p0+e*i+nn*s*d/2),z); N=lambda s:(*(nn*s),0); fa={} if farbe is None else dict(farbe=farbe); offen=lambda i,j:0<=i<n and i in fenster and j in(1,4) and min(H[i],H[i+1])>Z[j]+.8
    for i in range(n):
        a,b=H[i],H[i+1]
        for j in range(len(Z)-1):
            u,o=Z[j],Z[j+1]
            if max(a,b)<=u+.05: break
            oa,ob=max(u,min(a,o)),max(u,min(b,o))
            if offen(i,j):
                O.append(Stueck([[P(i,1,u),P(i,-1,u)],[P(i+1,1,u),P(i+1,-1,u)]],'bruch',(0,0,1)))
                if min(a,b)>o: O.append(Stueck([[P(i,1,o),P(i,-1,o)],[P(i+1,1,o),P(i+1,-1,o)]],'bruch',(0,0,-1)))
                for q,v in((i,1),(i+1,-1)): h=min(H[q],o); O.append(Stueck([[P(q,1,u),P(q,-1,u)],[P(q,1,h),P(q,-1,h)]],'bruch',(*(t*v),0)))
                continue
            for s in(1,-1): O.append(Stueck([[P(i,s,u),P(i,s,oa)],[P(i+1,s,u),P(i+1,s,ob)]],'beton',N(s),**(fa if s>0 else dict(farbe=innen_,glatt_=1))))
        O.append(Stueck([[P(i,1,a),P(i,-1,a)],[P(i+1,1,b),P(i+1,-1,b)]],'bruch',(0,0,1)))
        if r.random()<.55 and a>1.5: O+=eisen(P(i,0,a-.2),(0,0,1),r,1.9)
    for q,v in((0,-1),(n,1)):
        if H[q]>z0+.1: O.append(Stueck([[P(q,1,z0),P(q,-1,z0)],[P(q,1,H[q]),P(q,-1,H[q])]],'bruch',(*(t*v),0)))
    return O
def bett(): return [s for x in(-1.7,1.7) for y in(-.8,.8) for s in stab((x,y,0),(x,y,3.4),.11,'metall')]+kiste((0,0,.9),(3.4,1.6,.4),'zelt',farbe=(104,108,82))+kiste((0,0,2.6),(3.4,1.6,.4),'zelt',farbe=(104,108,82))
def bau():
    A=bau_kas.bau(); B=Bau('JBBKAS'); B.knochen=dict(A.knochen); B.licht=A.licht; B.anim=A.anim; B.masse=A.masse; B.sturz={k:A.sturz[k] for k in('w1','stand')}; r=np.random.default_rng(77)
    def weg(s):                         # im Hof zerschlagen: Reckstangen, Rednerpult, Lichtmast
        if s.stil in BODEN or s.gruppe: return False
        q=s.P.reshape(-1,3); m=(q.min(0)+q.max(0))/2; return -20<m[0]<20 and 6<m[1]<19 and q[:,2].max()>.5
    zeltstueck=lambda s:s.gruppe is None and s.stil in('zelt','schwarz','kabel','holz') and -6.5<s.P.reshape(-1,3).mean(0)[0]<5.2 and -19.2<s.P.reshape(-1,3).mean(0)[1]<-7.6
    def dach_(s): q=s.P.reshape(-1,3); return s.gruppe=='w1' and q[:,0].min()>-22.75 and np.abs(q[:,1]).max()<7 and (q[:,2].min()>9 or q[:,0].min()>-18.)
    for s in A.S:
        if s.gruppe in('w2','treppe','kletter','netz') or weg(s) or zeltstueck(s) or dach_(s): continue
        if s.nur=='HDE' or (s.nur=='E' and s.stil=='fahne'): B.S.append(s)
    # ---- Fluegel w1 steht noch, schwer getroffen
    B.dazu(bresche((-22.9,-12.6,9.),(1,0,0),4.8,1),'w1'); B.dazu(schutt(-19.8,-13.2,3.4,2.,2,sy=1.3)); B.dazu(bresche((-22.9,12.2,9.4),(1,0,0),4.8,7),'w1'); B.dazu(bresche((-29.,-12.,16.4),(0,0,1),4.4,9),'w1'); B.dazu(bresche((-29.,-19.1,9.),(0,-1,0),4.2,14),'w1'); B.dazu(schutt(-29.,-22.4,4.4,2.6,15)); B.dazu(bresche((-29.,10.6,16.4),(0,0,1),3.6,21),'w1')
    B.dazu(kiste((-21.9,0,13.),(.3,5.,5.),'tafel',seiten='xXyYzZ'),'w1')      # Wappentafel haengt noch
    for y,h_ in((-5.4,4.5),(1.4,4.2)): B.dazu(kiste((-16.2,y,.35+h_/2),(.8,.8,h_),'glattstahl',farbe='gruen')); B.dazu(eisen((-16.2,y,h_),(0,0,1),r,1.6,2))
    B.dazu(leg(kiste((0,0,0),(7.4,9.,.8),'stahl',farbe='gruen',bolzen=0)+kiste((0,0,.5),(6.4,7.8,.24),'team',seiten='xXyYZ')+kiste((3.76,0,0),(.14,9.1,.5),'bronze'),(-18.6,-1.9,6.7),0,36,3))
    for y,z,s_ in((-7.,12.6,4.4),(12.,5.6,4.6),(3.,13.,2.6)): B.dazu(bresche((-34.9,y,z),(-1,0,0),s_,100+int(y),.8),'w1')
    # ---- Wachturm: Schaft oben abgebrochen
    X,Y=-26.5,23.4; q=eck(8.2,6,30,X,Y); T=[15.2,17.6,16.4,18.,18.6,17.2]; T=[17.4,18.2,17.8,16.6,14.2,15.4]
    for i in range(6): a,b=q[i],q[(i+1)%6]; h0,h1=T[i],T[(i+1)%6]; B.dazu(wand(a,b,[h0,*(np.linspace(h0,h1,5)[1:-1]+r.uniform(-1.5,.9,3)),h1],.9,.3,aussen=-1,seed=30+i,innen_=RUSS))
    B.dazu(flaeche(eck(7.7,6,30,X,Y),12.6,'schwarz')); B.dazu(schutt(X,Y,6.6,2.4,41,z=12.6))
    # abgebrochener Kopf: liegt auf der Kante, lehnt gegen den Schaft
    K_=koerper([(eck(7.8,6,30),-4.4),(eck(7.8,6,30),-2.)],['schlitz'],None,'bruch')+koerper([(eck(7.8,6,30),-2.),(eck(9.1,6,30),-1.7),(eck(9.1,6,30),-.4),(eck(8.4,6,30),0)],['tief','stahl','stahl'],'dach',bolzen=0)+koerper([(eck(9.16,6,30),-1.3),(eck(9.16,6,30),-.8)],'bronze')+koerper([(eck(6.2,6,30),0),(eck(6.2,6,30),.35)],'team','team')
    for i in range(6): a=math.radians(60*i+30); K_+=kiste((7.9*math.cos(a),7.9*math.sin(a),-3.2),(1.5,1.6,2.6),'beton',z=60*i+30,glatt_=1)
    for i in range(14): a=r.uniform(0,6.28); K_+=eisen((7.*math.cos(a),7.*math.sin(a),-4.4),(0,0,-1),r,2.6)
    K_+=bresche((3.,2.6,.4),(0,0,1),2.5,44)
    ang,kipp=-47,51; d=A_((math.cos(math.radians(ang)),math.sin(math.radians(ang)),0)); R=dm(ang)@dm(0,kipp)@dm(30); c=A_((X,Y,0))+d*17.4+A_((1.2,1.,8.2)); B.dazu(leg(K_,c,R=R))
    p=c+R@A_((8.,0,0)); B.dazu(schutt(p[0]-1.,p[1]+1.,7.2,2.8,45,sx=1.15)); B.dazu(schutt(-20.6,15.2,4.4,3.,46))
    # ---- Fluegel w2: Stumpf mit offenen Raeumen, dann eingestuerzt
    f,h=19.6,30.6; P_=dict(fenster=(1,3,5))
    B.dazu(wand((-23,f),(-10.4,f),[16.8,16.9,16.6,15.2,15.6,12.4,8.8],fenster=(1,3,4),aussen=-1,seed=50)); B.dazu(wand((-23,h),(12.5,h),[16.8,16.6,16.9,15.6,16.2,13.4,9.4,10.2,6.6,7.4,4.2,2.6,3.6,2.4,5.2,7.6],fenster=(1,3,5,7,14),aussen=1,seed=51))
    B.dazu(wand((-16.6,h),(-16.6,f),[15.6,15.2,14.4,15.,11.6,9.4],.5,fenster=(3,),seed=52,farbe=(142,146,122)))
    B.dazu(leg(scholle([(-7,-5.3),(5.6,-5.3),(5.6,5.3),(-7,5.3)],.7,'beton','beton',(1,),53,dict(farbe=(126,118,98),glatt_=1),dict(farbe=INNEN,glatt_=1)),(-16.,25.1,8.6))); B.dazu(leg(scholle([(-7,-5.3),(3.6,-5.3),(3.6,5.3),(-7,5.3)],.8,'dach','beton',(1,),54,{},dict(farbe=INNEN,glatt_=1)),(-16.,25.1,15.8)))
    B.dazu(leg(kiste((0,0,.5),(5.4,6.,.3),'team',seiten='xXyYZ'),(-17.,24.6,15.8))); B.dazu(leg(bett(),(-14.2,28.4,8.95))); B.dazu(leg(bett(),(-13.8,22.2,8.95),4)); B.dazu(leg(bett(),(-13.6,28.2,.4),90)); B.dazu(leg(bett(),(-9.6,23.,4.6),30,38,70)); B.dazu(kiste((-13.,21.6,1.6),(2.6,1.4,2.6),'metall'))
    # Erdgeschossboden, Schuttkegel
    B.dazu(kiste((-5.2,25.1,.5),(35.,10.4,.3),'beton',seiten='XyZ',farbe=(112,106,92),glatt_=1)); B.dazu(schutt(4.,25.2,7.6,4.6,60,sx=1.12,sy=.82)); B.dazu(schutt(-6.6,23.4,5.2,2.8,61)); B.dazu(schutt(10.,22.4,4.6,2.6,62)); B.dazu(schutt(-1.,18.,5.6,2.6,63,sx=1.5,sy=.8))
    # Decke des Erdgeschosses: haengt links am Stumpf, liegt rechts im Schutt; darauf die Dachplatte
    def rampe(a,b,y,w,**k): a,b=A_(a,float),A_(b,float); L=np.hypot(*(b-a)); m=(a+b)/2; return (m[0],y,m[1]),math.degrees(math.atan2(a[1]-b[1],b[0]-a[0])),L,w
    p,wi,L,w=rampe((-10.8,8.3),(1.4,1.6),25.3,9.8); B.dazu(leg(scholle([(-L/2,-w/2),(L/2,-w/2),(L/2,w/2),(-L/2,w/2)],.7,'beton','beton',(0,1,3),64,dict(farbe=(120,112,94),glatt_=1),dict(farbe=INNEN,glatt_=1)),p,0,wi,2))
    p,wi,L,w=rampe((-11.8,15.2),(-2.2,4.4),26.6,7.6); B.dazu(leg(scholle([(-L/2,-w/2),(L/2,-w/2),(L/2,w/2),(-L/2,w/2)],.8,'dach','beton',(0,1,3),65,{},dict(farbe=INNEN,glatt_=1))+kiste((1.6,.4,.52),(6.4,4.6,.24),'team',seiten='xXyYZ'),p,0,wi,-3))
    B.dazu(leg(scholle([(-5.4,-4.4),(4.6,-4.),(5.2,3.4),(-4.6,4.2)],.8,'dach','beton',(0,1,2,3),66,{},dict(farbe=INNEN,glatt_=1))+kiste((-.4,-.4,.52),(5.,4.,.24),'team',seiten='xXyYZ'),(4.6,25.6,4.9),14,13,-11)); B.dazu(leg(scholle([(-3.4,-3.),(3.,-2.6),(3.4,2.8),(-3.,2.4)],.7,'beton','beton',(0,1,2,3),67,dict(farbe=INNEN,glatt_=1)),(9.6,21.4,3.),-20,-24,30)); B.dazu(leg(klima(4.6,3.6,2.4),(8.8,26.8,4.1),50,28,14))
    # Vorderwand: Reste, ein Stueck in den Hof gekippt
    B.dazu(wand((-10.4,f),(-4.,f),[8.8,5.6,4.4,2.2],aussen=-1,seed=70)); B.dazu(wand((5.6,f),(12.5,f),[1.6,3.2,2.6,6.6,9.6],fenster=(3,),aussen=-1,seed=71)); B.dazu(wand((12.5,f),(12.5,h),[9.6,7.2,4.,2.2,4.4,7.6],aussen=-1,seed=72))
    B.dazu(leg(wand((-4.4,0),(4.4,0),[7.4,8.2,7.6,8.4,6.2],z0=0,fenster=(1,3),aussen=-1,seed=73),(.4,18.,2.3),-6,0,74))
    for x,h_,n_,s_ in((-12.2,15.2,0,2),(-6.2,9.,9,-12),(-.2,6.6,-16,14),(5.8,7.6,14,-10),(11.4,10.4,-5,6)): B.dazu(leg(kiste((0,0,h_/2),(.9,.9,h_),'glattstahl',farbe='hell'),(x,19.,.3),0,n_,s_))
    # ---- Kletterturm: an den Fuessen abgerissen, liegt im Hof
    X,Y,b=25.2,19.8,4.8; K_=[s for s in A.S if s.gruppe=='kletter' and not(s.stil=='holz' and s.k.get('farbe') in((170,146,104),(178,150,104)))]; r2=np.random.default_rng(5); O=[]
    for s in leg(K_,(-X,-Y,-1.)):
        q=s.P; z=np.clip(q[...,2:3]/23.,0,1.05); s.P=np.concatenate([-b+(q[...,:1]+b)*(1-.34*z),q[...,1:2]+1.6*z**2,q[...,2:3]],2); O.append(s)
    B.dazu(leg(O,(24.4,13.6,5.5),R=dm(7)@dm(0,-91)))
    for sx in(-1,1):
        for sy in(-1,1): B.dazu(leg(kiste((0,0,1.1),(.9,.9,2.2),'glattstahl',farbe='gruen'),(X+sx*b,Y+sy*b,1.3),0,r.uniform(-24,24),r.uniform(-16,16)))
    B.dazu(schutt(22.4,18.4,4.4,1.5,80)); B.dazu(schutt(1.6,10.6,3.6,1.5,81)); P=[(20.,9.),(15.,6.4),(11.,7.4),(7.4,5.6),(4.,6.6)]; B.dazu(rohrzug([(*q,.6) for q in P],.2,'holz',5,bogen=1.,farbe=(150,126,88)))
    for i in range(9): x,y=r.uniform(-2,21),r.uniform(5.4,9.); B.dazu(leg(kiste((0,0,0),(r.uniform(2,4.6),.8,.22),'holz',farbe=(92,74,56) if i%2 else None or (150,122,88)),(x,y,.55),r.uniform(0,180),r.uniform(-5,5)))
    # ---- Tarnnetz: verbrannt; Fetzen haengen an stehenden Masten, der Rest liegt auf Zelten und Boden
    M=[(-19.6,-20.2,8.6,1),(-7.5,-20.2,10.,0),(4.5,-20.2,10.,2),(16.6,-20.2,8.4,1),(-19.6,-5.6,9.4,1),(-7.5,-5.6,11.,0),(4.5,-5.6,11.,0),(16.6,-5.6,9.2,1),(-13.5,-12.9,12.4,1),(-1.5,-12.9,13.,2),(10.5,-12.9,12.2,1)]; steht=A_([m[:3] for m in M if m[3]==1])
    nx,ny=48,20; gx,gy=np.meshgrid(np.linspace(-20.6,17.6,nx+1),np.linspace(-21.,-4.8,ny+1),indexing='ij'); u=np.full(gx.shape,.62)
    for x in(-12.6,10.4): t_=(np.abs(gx-x)<5.2)&(np.abs(gy+13.4)<4.2); u=np.where(t_,np.maximum(u,6.75-np.clip(np.abs(gy+13.4)-.2,0,9)*1.05),u)
    for x,y,z in((-6.8,-10.2,5.8),(5.2,-16.6,5.),(4.8,-9.6,4.4)): u=np.where((np.abs(gx-x)<3.3)&(np.abs(gy-y)<3.),np.maximum(u,z),u)
    u0=u
    for _ in range(5): q=np.pad(u,1,mode='edge'); u=np.maximum(u0,(q[1:-1,1:-1]*2+q[2:,1:-1]+q[:-2,1:-1]+q[1:-1,2:]+q[1:-1,:-2])/6)
    dd=np.hypot(gx[...,None]-steht[:,0],gy[...,None]-steht[:,1]); za=(steht[:,2]-.95*dd-.035*dd**2).max(2)-.1; Z=np.maximum(u,za)+np.abs(r.normal(0,.13,gx.shape)); gx=gx+r.normal(0,.2,gx.shape); gy=gy+r.normal(0,.2,gy.shape); G=np.stack([gx,gy,Z],2)
    mx,my=(gx[1:,1:]+gx[:-1,:-1])/2,(gy[1:,1:]+gy[:-1,:-1])/2; n=rau(np.random.default_rng(9),nx,ny,13,11,3); n=(n-n.min())/np.ptp(n); brand=np.exp(-(np.hypot(mx+1.,(my+13.)*1.1)/6.4)**2)*.9; n=n-brand; g=np.quantile(n,.50); lo=(n<g)|(r.random((nx,ny))<.07); rand_=~lo&(n<np.quantile(n,.68))
    for v in(0,1):
        for m,st,k in((lo|rand_,'netz',{}),(lo|~rand_,'tief',dict(farbe=(40,35,29)))): B.dazu([Stueck(G-(0,0,.12*v),st,(0,0,1-2*v),glatt=False,eigen=1,loch=m,keinschatten=1,dichte=.8-.4*v,**k)])
    for i,(x,y,z,a) in enumerate(M):
        k=dict(farbe=(70,58,46)) if a!=1 else {}
        if a==1: B.dazu(drehk((x,y,.3),(0,0,1),[(0,.24),(z-.2,.17)],'holz',6)+drehk((x,y,z),(0,0,1),[(-.1,.75),(.12,.75),(.3,.1)],'holz',8))
        else: B.dazu(drehk((x,y,.3),(0,0,1),[(0,.24),(1.6+i%3,.2),(2.3+i%3,.03)],'holz',6,**k)); a_=r.uniform(-70,70); e=A_((math.cos(math.radians(a_)),math.sin(math.radians(a_)),0)); B.dazu(stab(A_((x,y,.62))+e*.8,A_((x,y,.62))+e*7.6,.2,'holz',5,**k))
    # mittleres Zelt ausgebrannt: Gestaenge und verkohlte Bahn
    x,y=-.6,-13.4; KO=dict(farbe=(52,46,38))
    for q in(-4.4,0,4.4): B.dazu(stab((x+q,y-3.5,.4),(x+q*.95,y+.3,5.9-.12*abs(q)),.12,'metall')+stab((x+q*.95,y+.3,5.9-.12*abs(q)),(x+q,y+3.5,.4),.12,'metall'))
    B.dazu(stab((x-4.2,y+.3,5.4),(x,y+.3,5.9),.12,'metall')+stab((x,y+.3,5.9),(x+4.2,y+.3,5.4),.12,'metall')); a,b_=np.meshgrid(np.linspace(-4.6,4.6,9),np.linspace(-3.7,3.7,8),indexing='ij'); B.dazu([Stueck(np.stack([x+a,y+b_,.55+np.abs(r.normal(0,.45,a.shape))],2),'tief',(0,0,1),glatt=False,eigen=1,**KO)]); B.dazu(schutt(x+1.,y-.6,2.6,.8,90,stahl=False)); B.dazu(leg(bett(),(x-2.4,y+.9,.7),20))
    B.rauch((-28.,-11.,16.),(2.,25.,6.),(X-51.7,Y+3.6,15.))
    return B
