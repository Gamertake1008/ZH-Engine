"""Flugplatz der BRICS (JBBFLUG): vier gewoelbte Flugzeugbunker mit Erdanschuettung, Kontrollturm auf Gitterbeinen, Radarkuppel, Rundsicht-Radar,
Tanklager, Hubschrauberplatz, Bombenlager auf der Gruenflaeche zwischen den Bahnen.
Punkte (PUNKTE) liegen und drehen wie beim chinesischen Original NBAirfield; ParkInHangars: der Jaeger steht auf ...HAN, rollt gerade heraus bis zur Hoehe von
...PREP und dann quer dorthin. Diese Wege und beide Bahnen bleiben frei.
Tore: tore(k) = JBBFLUGT1..4 = DOOR_1..4 (Reihenfolge ParkingPlaceBehavior: 1 Runway1Park1, 2 Runway2Park1, 3 Runway1Park2, 4 Runway2Park2):
Falttor, knickt in der Mitte nach aussen und liegt offen als Vordach oben."""
from bau_teile import *
PUNKTE=dict(HELIPARK01=((46.46,55,0),-90),RUNWAY2PARKING2=((-19.49,9.75,0),0),RUNWAY1PARKING2=((-19.14,-49.56,0),0),RUNWAY2PARKING1=((-13.53,43.33,0),-90),RUNWAY1PARKING1=((-19.14,-19.95,0),0),RUNWAY2PREP2=((-17.64,9.75,0),0),RUNWAY1PREP2=((-17.64,-49.56,0),0),RUNWAY1PREP1=((1.95,-49.56,0),0),RUNWAY2PREP1=((1.95,9.75,0),0),RUNWAYSTART2=((6.95,9.75,0),0),RUNWAYSTART1=((6.95,-49.56,0),0),RUNWAYEND1=((82,-50.31,0),0),RUNWAYEND2=((82,9.75,0),0),RUNWAY2PARK2HAN=((-55.45,9.75,0),0),RUNWAY1PARK1HAN=((-55.45,-19.95,0),0),RUNWAY1PARK2HAN=((-55.45,-49.56,0),0),RUNWAY2PARK1HAN=((-13.53,56.2,0),-90))
XF=-38.8; LAGE={1:((XF,-19.95),0),2:((-13.53,39.55),-90),3:((XF,-49.56),0),4:((XF,9.75),0)}      # Tornummer: Mitte der Torwand, Blick
Z0=.3; TB,TH=11.7,13.6; HH,XT,ZT=6.5,1.55,13.45      # Oeffnung halb, hoch; Torblatthaelfte, Drehachse
AO=[(14.,Z0),(14.,8.5),(13.4,13.2),(11.2,16.6),(7.2,19.),(2.6,20.1)]; AI=[(11.9,Z0),(11.9,9.),(11.3,13.6),(9.,16.),(5.2,17.7)]
def bogen(A,o=0.): R=[(y+o*min(1,y/9.),z+(o*min(1,z/13.) if z>1 else 0)) for y,z in A]; return R+[(-y,z) for y,z in R[::-1]]
def schale(P,x0,x1,stil,innen_=False,Q=None,nr=None,**k):
    """Gewoelbe laengs x: je Kante ein ebenes Stueck; Q: anderer Bogen bei x1"""
    Q=Q or P; O=[]
    for i,(a,b,c_,d) in enumerate(zip(P,P[1:],Q,Q[1:])):
        if nr and i not in nr: continue
        n=A_((0,b[1]-a[1],a[0]-b[0]),float); n=n if n@A_((0,(a[0]+b[0])/2,(a[1]+b[1])/2-6))>0 else -n; O.append(Stueck([[(x0,*a),(x0,*b)],[(x1,*c_),(x1,*d)]],stil,-n if innen_ else n,**k))
    return O
def stirn(P,Q,x,stil,v=1,**k): return [Stueck([[(x,*a),(x,*b)],[(x,*c_),(x,*d)]],stil,(v,0,0),**k) for a,b,c_,d in zip(P,P[1:],Q,Q[1:])]
def bombe(l=3.4,r=.42,farbe='oliv'):
    O=drehk((-l/2,0,0),(1,0,0),[(0,.12),(l*.25,r*.8),(l*.42,r),(l*.72,r),(l*.92,r*.5),(l,.05)],'glattstahl',8,farbe=farbe)+drehk((l*.20,0,0),(1,0,0),[(0,r*1.03),(.2,r*1.03)],'glattstahl',8,farbe='gelb')
    for a in(45,135): O+=leg(kiste((-l/2+.35,0,0),(.8,r*2.6,.07),'metall'),x=a)
    return O
def wagen(seed=0):
    """Bombenwagen mit drei Bomben"""
    O=kiste((0,0,.95),(4.6,2.2,.24),'glattstahl',farbe='gruen')+stab((2.3,0,.9),(4.2,0,.6),.1,'metall')
    for x in(-1.5,1.5):
        for y in(-1.1,1.1): O+=leg(drehk((0,-.18,0),(0,1,0),[(0,.55),(.36,.55)],'gummi',10)+scheibe((0,.18,0),(0,1,0),.55,'felge',10)+scheibe((0,-.18,0),(0,-1,0),.55,'felge',10),(x,y,.55))
        O+=kiste((x*.7,0,1.2),(.25,2.1,.3),'holz')
    return O+[s for y,z in((-.6,1.75),(.6,1.75),(0,2.5)) for s in leg(bombe(3.8,.45,('oliv','dunkel','grau')[seed%3]),(0,y,z))]
def schlepper():
    """niedriger Flugzeugschlepper"""
    O=koerper([([(-3.4,-1.6),(3.4,-1.6),(3.4,1.6),(-3.4,1.6)],.7),([(-3.4,-1.6),(3.4,-1.6),(3.4,1.6),(-3.4,1.6)],1.9),([(-3.2,-1.4),(3.1,-1.4),(3.1,1.4),(-3.2,1.4)],2.1)],'glattstahl','glattstahl',farbe='gelb')+kiste((.2,.5,2.9),(1.7,1.6,1.6),'fenster',stile={'Z':'glattstahl'},seiten='xXyYZ',n=1)+kiste((3.45,0,1.2),(.16,3.,.5),'warn')+kiste((-2.1,0,2.25),(1.6,2.,.3),'lamelle')+drehk((.2,.5,3.7),(0,0,1),[(0,.22),(.35,.18)],'glattstahl',6,farbe='orange')+scheibe((.2,.5,4.05),(0,0,1),.18,'glattstahl',6,farbe='orange')
    for x in(-2.1,2.1):
        for y in(-1.55,1.55): O+=leg(drehk((0,-.25,0),(0,1,0),[(0,.8),(.5,.8)],'gummi',12)+scheibe((0,.25,0),(0,1,0),.8,'felge',12)+scheibe((0,-.25,0),(0,-1,0),.8,'felge',12),(x,y,.8))
    return O
def erde(X,Y,H,seed,rauh=.35):
    """Erdflaeche als Gitter; H(x,y) Hoehe"""
    r=np.random.default_rng(seed); P=A_([[(x,y,H(x,y)) for y in Y] for x in X],float); n=r.uniform(-1,1,P.shape[:2])*rauh; n[[0,-1]]=0; n[:,[0,-1]]=0; P[...,2]=np.maximum(P[...,2]+n*(P[...,2]>1.),Z0-.12); return [Stueck(P,'erdwall',(0,0,1),dichte=.8)]
LOCH={3:(1,(5,6,7,8)),4:(1,(2,3,4,5)),2:(2,(5,6,7))}      # Zustand E: eingestuerzte Felder im Gewoelbe {Tor: (Joch, Kanten)}
huegel=lambda d:float(np.interp(abs(d),[0,3.4,8.,12.2,14.8,23.4],[21.5,21.2,20.2,16.9,11.9,.2]))
def torblatt(k):
    """Falttor im Bunkermass (vorn +x): obere Haelfte haengt am Sturz (TOR01), untere an der oberen (TOR02)"""
    O=[]; U=[]; b=23.8; x=XT+.28; zo=ZT-HH/2; zu=ZT-1.5*HH; K_=dict(farbe='hell',bolzen=1,platte=(5.95,3.2))
    for S,z in((O,zo),(U,zu)):
        S+=kiste((x,0,z),(.36,b-.2,HH-.06),'stahl',stile={'x':'glattstahl'},**K_)
        for y in np.linspace(-b/2+.2,b/2-.2,7): S+=kiste((x+.1,y,z),(.52,.34,HH-.04),'glattstahl',farbe='gruen')
        for v in(-1,1): S+=kiste((x+.1,0,z+v*(HH/2-.22)),(.52,b,.4),'glattstahl',farbe='gruen')
    O+=kiste((x+.24,0,zo-.7),(.16,b-1.6,2.9),'team',seiten='XyYzZ')+[s for y in np.linspace(-9.9,9.9,6) for s in kiste((x+.22,y,zo+1.95),(.16,2.7,1.1),'fenster',seiten='XyYzZ',n=2)]
    U+=kiste((x+.24,0,zu-HH/2+.62),(.18,b-.3,1.1),'warn',seiten='XyYzZ',breit=2.4)+kiste((x+.24,-7.9,zu-.2),(.14,2.2,4.4),'tuer',seiten='XyYzZ')+[s for y in(-4.,0.,4.,8.) for s in kiste((x+.26,y,zu+1.2),(.14,2.9,.9),'lamelle',seiten='XyYzZ',lokal=1)]
    U+=[s for y in(-b/2-.05,b/2+.05) for s in drehk((x,y-.18,zu-HH/2+.5),(0,1,0),[(0,.26),(.36,.26)],'metall',8)]
    O+=[s for y in(-9.,-3.,3.,9.) for s in drehk((XT,y-.6,ZT),(0,1,0),[(0,.2),(1.2,.2)],'metall',8)]; U+=[s for y in(-9.,-3.,3.,9.) for s in drehk((XT,y-.6,ZT-HH),(0,1,0),[(0,.2),(1.2,.2)],'metall',8)]
    return O,U
def welt(S,k): (x,y),a=LAGE[k]; return leg(S,(x,y,0),a)
def tore(k):
    B=Bau(f'JBBFLUGT{k}'); (x,y),a=LAGE[k]; R=dm(a); p=lambda q:tuple(R@A_(q,float)+A_((x,y,0.))); O,U=torblatt(k); B.knochen['TOR01']=(p((XT,0,ZT)),None); B.knochen['TOR02']=(p((XT,0,ZT-HH)),'TOR01'); B.dazu(welt(O,k),kn='TOR01'); B.dazu(welt(U,k),kn='TOR02')
    e=R@A_((0,1.,0)); q=lambda w_:tuple(math.sin(math.radians(w_)/2)*c for c in e)+(math.cos(math.radians(w_)/2),); W=[85*(.5-.5*math.cos(math.pi*min(1,max(0,(i-1)/42)))) for i in range(45)]; M=lambda L:{'TOR01':[('Q',[q(-w_) for w_ in L])],'TOR02':[('Q',[q(2*w_) for w_ in L])]}
    B.anim={'AUF':(45,M(W)),'ZU':(45,M(W[::-1]))}; return B
def bunker(B,k):
    W=lambda S,n=None,g=None:B.dazu(welt(S,k),g,n); P=bogen(AO); PI=bogen(AI); PR=bogen(AO,.75); PF=bogen(AO,.45)
    jo,ka=LOCH.get(k,(9,())); r=np.random.default_rng(60+k)
    for j,(xa,xb) in enumerate(((-17.,-11.4),(-11.4,-6.4),(-6.4,-1.4))):
        weg_=ka if j==jo else (); W(schale(P,xa,xb,'beton',tafel=(5.2,4.2),nr=[i for i in range(11) if i not in weg_]))
        if not weg_: continue
        W(schale(P,xa,xb,'beton',tafel=(5.2,4.2),nr=weg_),'HD'); T=bogen(AO,-1.1); m=A_(P[(weg_[0]+weg_[-1]+1)//2],float)
        for i in(weg_[0],weg_[-1]+1): W([Stueck([[(xa,*P[i]),(xa,*T[i])],[(xb,*P[i]),(xb,*T[i])]],'bruch',(0,*(m-A_(P[i]))))],'E')
        W(stirn([P[i] for i in range(weg_[0],weg_[-1]+2)],[T[i] for i in range(weg_[0],weg_[-1]+2)],xa+.02,'bruch',1),'E'); W(stirn([P[i] for i in range(weg_[0],weg_[-1]+2)],[T[i] for i in range(weg_[0],weg_[-1]+2)],xb-.02,'bruch',-1),'E')
        rand=[(xa+(xb-xa)*t,*P[i]) for i in(weg_[0],weg_[-1]+1) for t in np.linspace(.05,.95,5)]+[(x,*(A_(P[i])*(1-t)+A_(P[i+1])*t)) for x in(xa+.5,xb-.5) for i in weg_ for t in(.2,.6)]
        for q in rand:
            q=A_(q,float); zi=A_(((xa+xb)/2,*m))-q; zi/=np.linalg.norm(zi); W(leg(brocken(r,r.uniform(1.,1.9)),q+zi*.3-(0,0,.7)),'E')
            if r.random()<.6: e=q+zi*r.uniform(1.,2.2); W(rohrzug([q-(0,0,.3),e,e+(r.uniform(-.4,.4),r.uniform(-.4,.4),-r.uniform(.6,1.6))],.09,'kabel',4),'E')
        i=weg_[0] if k!=4 else weg_[-1]+1; v=-1 if k!=4 else 1; W(leg(kiste((0,v*2.,-.1),(3.6,4.4,.8),'bruch',stile={'Z':'beton'},glatt_=1),((xa+xb)/2-.4,P[i][0],P[i][1]-.5),0,0,v*-62),'E')      # haengende Platte
    for x in(-6.4,-11.4): W(schale(PF,x-.5,x+.5,'beton',glatt_=1)); W(stirn(P,PF,x+.5,'beton',1,glatt_=1)); W(stirn(P,PF,x-.5,'beton',-1,glatt_=1))
    # Torwand: Rahmen vorn mit rechteckiger Oeffnung, Laibung
    XV=1.2; W(schale(PR,-1.5,XV,'beton',glatt_=1)); W(stirn(P,PR,-1.5,'beton',-1,glatt_=1)); yb=lambda z:float(np.interp(z,[q[1] for q in PR[:6]],[q[0] for q in PR[:6]])); w_=yb(TH)
    for v in(-1,1): W(flaeche([(XV,v*TB,Z0),(XV,v*PR[0][0],Z0),(XV,v*PR[1][0],PR[1][1]),(XV,v*w_,TH),(XV,v*TB,TH)],0,'beton',(1,0,0),tafel=(4.,3.4))); W([Stueck([[(-1.6,v*TB,Z0),(-1.6,v*TB,TH)],[(XV,v*TB,Z0),(XV,v*TB,TH)]],'beton',(0,-v,0),glatt_=1)])
    oben=[q for q in PR if q[1]>TH]; W(flaeche([(XV,w_,TH)]+[(XV,*q) for q in oben]+[(XV,-w_,TH)],0,'beton',(1,0,0),tafel=(4.,3.4))); W([Stueck([[(-1.6,-TB,TH),(-1.6,TB,TH)],[(XV,-TB,TH),(XV,TB,TH)]],'betond',(0,0,-1),glatt_=1)])
    # Fuehrungsschienen, Sturztraeger mit Windwerk, Tafel, Leuchten
    for v in(-1,1):
        W(kiste((XV+.45,v*12.35,6.9),(.9,.5,13.4),'glattstahl',farbe='gruen')); W(kiste((XV+.92,v*12.35,3.),(.08,.5,5.2),'warn',seiten='XyYZz')); W(kiste((XV+.7,v*13.7,2.2),(1.2,1.3,3.8),'glattstahl',farbe='grau')); W(rohrzug([(XV+.5,v*13.6,4.),(XV+.5,v*13.6,14.4),(XV+.5,v*9.6,15.2)],.14,'kabel',5))
        W(kiste((XV+.7,v*6.6,14.9),(1.1,6.6,1.2),'stahl',farbe='gruen',bolzen=0)); W(drehk((XV+.75,v*6.6-2.,16.),(0,1,0),[(0,.62),(4.,.62)],'metall',12)); W(kiste((XV+.75,v*3.6,16.),(1.2,1.3,1.6),'glattstahl',farbe='gelb'))
        W(leg(kiste((0,0,0),(1.2,1.7,.7),'glattstahl',stile={'z':'lampe'},farbe='dunkel'),(XV+1.1,v*10.8,16.),y=28)); W(kiste((XV+.4,v*10.8,16.),(.9,.4,.4),'metall')); W(drehk((XV+.5,v*12.9,14.6),(0,0,1),[(0,.42),(.7,.36)],'glattstahl',8,farbe='orange')+scheibe((XV+.5,v*12.9,15.3),(0,0,1),.36,'glattstahl',8,farbe='orange')); W(kiste((XV+.3,v*12.9,14.4),(.7,.9,.4),'metall'))
        for i in(0,1):         # Spielerfarbe auf dem Gewoelbe
            (y0,z0),(y1,z1)=((AO[3],AO[4]),(AO[4],AO[5]))[i]; q=math.degrees(math.atan2(z1-z0,y1-y0)); l=math.hypot(y1-y0,z1-z0); n=A_((-(z1-z0),(y1-y0)))/l; n=n if n[1]>0 else -n; m=(A_((y0+y1,z0+z1))/2+n*.12)
            for xa,xb in((-10.7,-7.1),(-5.7,-1.9)): S=kiste(((xa+xb)/2,m[0],m[1]),(xb-xa,l-.5,.24),'team',x=q,seiten='xXyYZ' if abs(q)<90 else 'xXyYz'); W(S if v>0 else spiegel(S),'HD' if xa==(-99,-10.7,-5.7)[jo if jo<3 else 0] and (3+i if v>0 else 7-i) in ka else None)
    W(kiste((XV+.16,0,17.4),(.32,8.8,2.2),'stahl',farbe='hell',bolzen=0)); W(kiste((XV+.36,0,17.4),(.14,8.2,1.7),'team',seiten='XyYzZ'))
    # Innenraum: Schale, Rueckwand, Leuchten, Leitungen, Schraenke an den Seiten (frei bleiben 20)
    IN=dict(farbe=(122,121,112),dichte=.5,tafel=(6.,5.)); PH=[(y,z if z<9.1 else 9+(z-9)*.55) for y,z in PI]; W(schale(PI,-27.,-1.6,'betond',True,**IN)); W(schale(PH,-32.2,-27.,'betond',True,Q=PI,**IN)); W(flaeche([(-32.2,*q) for q in PH],0,'betond',(1,0,0),**IN)); W(flaeche([(-32.2,-TB-.2),(XV,-TB-.2),(XV,TB+.2),(-32.2,TB+.2)],Z0,'estrich',dichte=.6,platte=(8.,8.)))
    for v in(-1,1):
        for x in(-6.,-14.,-22.): W(kiste((x,v*7.,16.3),(5.,.7,.4),'lampe',seiten='xXyYz',farbe=(250,232,190)))
        W(rohrzug([(-31.,v*11.5,8.2),(-2.,v*11.5,8.2)],.22,'rohr',6,farbe='rot' if v>0 else 'blau')); W(kiste((-16.,v*11.75,1.3),(28.,.2,1.1),'warn',seiten='yYZ',breit=2.4))
        for x,b,h_,st,f in((-8.,3.,3.4,'glattstahl','grau'),(-12.4,4.,2.2,'glattstahl','rot'),(-20.,5.,3.,'munkiste','oliv'),(-26.,3.,3.8,'tuerblatt','gruen')): W(kiste((x,v*11.1,Z0+h_/2),(b,1.4,h_),st,seiten='xXyYZ',farbe=f))
    B.lampe(*welt([Stueck([[(-9,0,Z0+.1)]*2]*2,'metall',(0,0,1))],k)[0].P[0,0],10.,st=.42); B.lampe(*welt([Stueck([[(7.,0,Z0+.1)]*2]*2,'metall',(0,0,1))],k)[0].P[0,0],9.,st=.4)
    # Betonkragen am Rand der Erddecke
    PK=[(y,z) for y,z in bogen(AO,2.1)]; W(schale(PK,-18.,-16.6,'beton',glatt_=1)); W(stirn(P,PK,-16.6,'beton',1,glatt_=1))
def turm(B,x,y):
    """Kontrollturm: vier schraege Beine mit Verbaenden, Schacht, achteckige Kanzel"""
    g='turm'; T=lambda S,n=None:B.dazu(leg(S,(x,y,0)),g,n); zp=24.6; r_=lambda z:5.3-1.6*(z-1.)/(zp-1.); E=[(1,1),(-1,1),(-1,-1),(1,-1)]; p=lambda i,z:(E[i%4][0]*r_(z),E[i%4][1]*r_(z),z); k=dict(farbe='gruen')
    [B.dazu(leg(koerper([(eck(1.9,8,22.5,*p(i,1.)[:2]),.1),(eck(1.6,8,22.5,*p(i,1.)[:2]),1.5)],'beton','beton',glatt_=1),(x,y,0))) for i in range(4)]
    for i in range(4):
        T(stab(p(i,1.),p(i,zp),.48,'stahl',4,bolzen=0,**k)); Z=[1.4,7.2,13.,18.8,zp-.3]
        for z0,z1 in zip(Z,Z[1:]): T(stab(p(i,z0),p(i+1,z1),.2,'glattstahl',4,**k)); T(stab(p(i+1,z0),p(i,z1),.2,'glattstahl',4,**k)); T(stab(p(i,z1),p(i+1,z1),.26,'glattstahl',4,**k)); 
    T(kiste((0,0,zp/2+.15),(3.2,3.2,zp-.3),'well',seiten='xXyY')); T(leg(tuer((1.62,0,Z0),(1,0),2.4,5.4,dach=False))); T(leiter((0,-1.62,.4),zp-.8,(0,-1),korb=False)); T(rohrzug([(-1.9,.8,.3),(-1.9,.8,zp)],.2,'rohr',6,farbe='gelb'))
    for z in(8.,14.,20.): T(kiste((0,1.68,z),(1.6,.16,1.6),'fenster',seiten='xXYzZ',n=1))
    a=lambda r:eck(r,8,22.5); T(koerper([(a(4.6),zp-.4),(a(8.1),zp+.9),(a(8.1),zp+1.5)],'stahl','riffel',unten='tief',bolzen=0,**k)); z=zp+1.5; T(gelaender([(*q,z) for q in a(7.8)],2.3,zu=True,teil=3.2))
    T(koerper([(a(5.7),z),(a(5.7),z+2.),(a(5.9),z+2.2)],['stahl','bronze'],farbe='hell',bolzen=0,platte=(4.4,2.))); T(koerper([(a(5.75),z+2.2),(a(6.9),z+6.4)],'glas',n=(2,1),rahmen=.26)); T(koerper([(a(6.9),z+6.4),(a(7.7),z+6.6),(a(7.7),z+7.5),(a(7.2),z+7.9)],['tief','stahl','stahl'],'dach',farbe='gruen',bolzen=0)); zd=z+7.9
    T(koerper([(a(5.6),zd),(a(5.6),zd+.2)],'team','team')); T(leg(klima(2.6,2.2,1.4),(-2.,1.6,zd+.2),20)); T(antenne(2.8,2.2,zd+.2,7.4)); T(antenne(-3.6,-2.,zd+.2,5.)); T(leg(schuessel(1.4,40),(2.2,-2.4,zd+.2),-60)); T(drehk((0,0,zd+.2),(0,0,1),[(0,.5),(1.4,.4),(1.4,.55),(2.2,.45)],'glattstahl',8,farbe='orange')+scheibe((0,0,zd+2.4),(0,0,1),.45,'glattstahl',8,farbe='orange'))
    for i in range(4): w_=math.radians(90*i+45); T(leg(kiste((0,0,0),(1.,1.4,.6),'glattstahl',stile={'z':'lampe'},farbe='dunkel'),(8.2*math.cos(w_)*.96,8.2*math.sin(w_)*.96,z+.9),90*i+45,20))
    B.lampe(x,y,zd+2.2,2.6,(255,120,70),.7); B.lampe(x,y,.5,11.,st=.45); return zd
def radar_(B,x,y):
    """Rundsicht-Radar: Gittermast, gewoelbter Gitterspiegel dreht (RADAR)"""
    B.dazu(koerper([(eck(4.4,8,22.5,x,y),.1),(eck(4.1,8,22.5,x,y),1.6)],'beton','beton',glatt_=1)); g='radar'; B.dazu(fachwerk((x,y,1.6),(x,y,14.),4.4,4.4,4,.26),g); B.dazu(leiter((x-2.2,y,1.6),12.6,(-1,0),korb=False),g); B.dazu(koerper([(eck(3.8,8,22.5,x,y),14.),(eck(3.8,8,22.5,x,y),14.5)],'stahl','riffel',unten='tief',bolzen=0),g); B.dazu(gelaender([(*q,14.5) for q in eck(3.6,8,22.5,x,y)],2.,zu=True,teil=3.),g); B.dazu(drehk((x,y,14.5),(0,0,1),[(0,1.5),(1.9,1.5),(1.9,1.),(2.3,1.)],'glattstahl',12,farbe='grau'),g)
    kn='RADAR'; zc=20.4; B.knochen[kn]=((x,y,16.8),None); u=np.linspace(-1,1,9); v=np.linspace(-1,1,4); P=[[(1.7-2.6*(1-a*a)-.8*(1-b*b)+.3,a*6.8,zc+b*2.7*(1-.18*a*a)) for b in v] for a in u]; S=blatt(P,'gitter',.16,lokal=1,farbe='hell')
    for a,b in zip(P,P[1:]):
        for j in(0,-1): S+=stab(a[j],b[j],.17,'glattstahl',4,farbe='gruen')
    for i in(0,2,4,6,8): S+=[s for a,b in zip(P[i],P[i][1:]) for s in stab(A_(a)-(.3,0,0),A_(b)-(.3,0,0),.14,'glattstahl',4,farbe='gruen')]
    S+=stab((0,0,16.8),(-.9,0,zc),.42,'glattstahl',6,farbe='gruen')+stab((.2,0,17.2),(4.6,0,18.6),.2,'glattstahl',4,farbe='gruen')+kiste((4.8,0,19.2),(.9,1.8,1.4),'glattstahl',farbe='dunkel')+kiste((-1.6,0,18.2),(1.6,2.6,1.6),'glattstahl',farbe='grau')+[s for y_ in(-4.4,4.4) for s in stab((-.4,0,17.6),(-.2,y_,zc-1.4),.16,'glattstahl',4)]+kiste((-1.55,0,zc+1.3),(.16,4.4,1.8),'team',seiten='xXyYzZ')
    B.dazu(leg(S,(x,y,0)),n='HD',kn=kn); B.dazu(leg(S,(x-8.,y-2.4,-14.6),30,18,14),n='E')
R1_,R2_=-49.56,9.75
def raeum(x,y,z):
    """geraeumte Flaechen im Schnee: Bahnen, Rollfeld, Zufahrt von Bunker 2, Bunkerboeden, Hubschrauberkreis. Zweiter Wert: 1 = laengs y geraeumt"""
    k=lambda x0,x1,y0,y1:np.minimum(np.minimum(x-x0,x1-x),np.minimum(y-y0,y1-y)); d=np.maximum.reduce([k(-72,90,R1_-10,R1_+10),k(-72,90,R2_-10,R2_+10),k(-72,21.4,R1_+9.9,R2_-9.9),k(-26.9,-.7,R2_+9.9,39.),k(-25.4,-1.6,38.,72.),20.6-np.hypot(x-46.46,y-55.)])
    n=.5*np.sin(x*.9+1.7*np.sin(y*.37))+.5*np.sin(y*1.1+1.3*np.sin(x*.43)); return (np.clip((d-.35-.35*n)/.7,0,1)*(z<.5)).astype(F4),((y>R2_+10)&(x<0)).astype(F4)
def schneewall():
    """niedrige Schneewaelle neben den geraeumten Flaechen, ausserhalb von Lampen, Rollwegen und dem 22er Kreis: Punkte, Richtungen, UV, Dreiecke"""
    r=np.random.default_rng(17); V,N,T,F=[],[],[],[]; kr=[(46.46+23.1*math.cos(a),55+23.1*math.sin(a)) for a in np.radians(np.linspace(-226,46,40))]
    for L,b in(([(-33,-62.3),(81,-62.3)],.95),([(25,-37.2),(80.5,-37.2)],.8),([(24.0,-35.8),(24.0,-4.2)],.85),([(25,-2.4),(80.5,-2.4)],.8),([(2.4,21.75),(81,21.75)],.75),([(1.2,23.4),(1.2,34.5)],.7),([(-26.5,21.4),(-26.5,33.8)],.7),(kr,.95)):
        L=A_(L,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]; n=max(4,round(s[-1]/1.75)); t=np.linspace(0,s[-1],n+1); P=np.stack([np.interp(t,s,L[:,i]) for i in(0,1)],1); d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); q=np.stack([-d[:,1],d[:,0]],1); h=r.uniform(.55,1.15,n+1)*np.clip(np.minimum(np.arange(n+1),n-np.arange(n+1))/2.,.04,1); w_=b*r.uniform(.8,1.12,n+1)*np.clip(np.minimum(np.arange(n+1),n-np.arange(n+1))/2.+.35,0,1); o=r.uniform(-.12,.12,n+1)
        G=np.stack([np.c_[P+q*(o*(1-abs(u))+u*w_)[:,None],Z0-.04+h*f*r.uniform(.9,1.1,n+1)] for u,f in((-1,0),(-.6,.55),(0,1),(.55,.6),(1,0))],1)
        nn=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1)); nn*=np.sign(nn[...,2:3]+1e-9); nn/=np.maximum(np.linalg.norm(nn,axis=2,keepdims=True),1e-9)
        for i in range(n):          # Bild laeuft hin und her, UV bleibt in 0..1
            u0,u1=[abs((j/6)%2-1) for j in(i,i+1)]; a=len(V); V+=[*G[i],*G[i+1]]; N+=[*nn[i],*nn[i+1]]; T+=[(u0,j/4*.96+.02) for j in range(5)]+[(u1,j/4*.96+.02) for j in range(5)]
            for j in range(4):
                for f in((a+j,a+5+j,a+6+j),(a+j,a+6+j,a+1+j)): c=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]]); F.append(f if c[2]>0 else f[::-1])
    return A_(V),A_(N),A_(T),A_(F)
def bau():
    B=Bau('JBBFLUG'); r=np.random.default_rng(8); A=B.dazu; XA=XF+1.2; R1,R2=-49.56,9.75; g=(48,46,43); ge,ws='gelb','weiss'; F=lambda x0,y0,x1,y1,st,z=Z0,**k:A(flaeche([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z,st,**k))
    # ================= Grundplatte aus aneinanderliegenden Feldern (nichts liegt doppelt)
    U=[(-83,-70),(-77,-76),(77,-76),(83,-70),(83,70),(77,76),(-77,76),(-83,70)]; A(koerper([(U,-.6),(U,Z0-.06)],'beton',glatt_=1)); A(flaeche(U,Z0-.1,'estrich',dichte=.12))
    F(-77,-76,XA,-68.,'hexbeton',r=6.); A(flaeche([(XA,-76),(77,-76),(83,-70),(83,-59.56),(XA,-59.56)],Z0,'hexbeton',r=6.,marken=[('linie',XA+4,-61.4,81,-61.4,.35,ge,3.),('fleck',6,-68,5,.4),('spur',[(-24,-66),(20,-65),(70,-66)],3.4,.35)]))
    F(-27.,R2+10,-.6,38.4,'estrich',platte=(9.,9.),marken=[('linie',-13.53,18,-13.53,38.4,.5,ge),('schraeg',-26.4,34.6,-.8,37.6,3.,ge),('fleck',-15,29,5,.55),('linie',-25.8,R2+10,-25.8,34.,.35,ge),('linie',-1.6,R2+10,-1.6,34.,.35,ge)])
    F(-.6,R2+10,83,38.4,'hexbeton',r=6.,marken=[('linie',2,21.6,81,21.6,.35,ge,3.),('spur',[(20,30),(50,28),(82,30)],3.4,.35)]); A(flaeche([(.5,38.4),(83,38.4),(83,70),(77,76),(.5,76)],Z0,'hexbeton',r=6.)); A(flaeche([(-83,28.),(-27.5,28.),(-27.5,76),(-77,76),(-83,70)],Z0,'hexbeton',r=6.,marken=[('fleck',-54,43,8,.5),('fleck',-40,36,4,.5)])); F(XA,R2+10,-27.,28.,'hexbeton',r=6.)
    kl=[('schraeg',XA+.5,-31.6,-34.4,-8.4,3.,ge),('linie',XA,-19.95,1.95,-19.95,.5,ge),('linie',1.95,-19.95,1.95,R1+10,.5,ge),('fleck',-24,-20,6,.6),('fleck',-30,-22,4,.5),('linie',XA,-34.8,-10,-34.8,.3,ge),('linie',XA,-5.2,-10,-5.2,.3,ge),('spur',[(-37,-19.95),(-4,-19.95),(1,-22),(1.95,-28),(1.95,-39)],5.4,.45)]
    F(XA,R1+10,21.4,R2-10,'estrich',platte=(9.,9.),marken=kl)
    for y,q in((R1,1),(R2,2)):
        m=[('linie',XA+4,y-9.3,82.4,y-9.3,.45,ws),('linie',XA+4,y+9.3,82.4,y+9.3,.45,ws),('linie',9,y,70,y,.6,ws,4.),('linie',XA,y,8,y,.5,ge),('schraeg',XA+.5,y-11.6,-34.4,y+11.6,3.,ge)]+[('feld',72.4,y+v*(1.+i*2.1)-.55,80.6,y+v*(1.+i*2.1)+.55,ws) for i in range(4) for v in(-1,1)]+[('feld',54,y+v*4.6-.9,63,y+v*4.6+.9,ws) for v in(-1,1)]
        for i in range(9): x=r.uniform(26,56); l=r.uniform(8,20); d=r.uniform(-1.4,1.4); m+=[('linie',x,y+d+v*2.7,x+l,y+d*.7+v*2.7,.62,g) for v in(-1,1)]
        m+=[('fleck',-26,y,6,.6),('fleck',4,y+2,5,.45)]+([('linie',-13.53,y,-13.53,y+10,.5,ge),('linie',-13.53,y,2,y,.5,ge)] if q==2 else [('linie',1.95,y,1.95,y+10,.5,ge)]); F(XA,y-10,83,y+10,'asphalt',marken=m)
    # Gruenflaeche zwischen den Bahnen mit Bordstein und Wegen
    ya,yb=R1+10,R2-10; F(22.4,ya+1,82,yb-1,'erdwall',z=Z0+.05,dichte=.8); 
    for m_,s_ in(((52.2,ya+.5,Z0+.1),(61.6,1.,.4)),((52.2,yb-.5,Z0+.1),(61.6,1.,.4)),((21.9,(ya+yb)/2,Z0+.1),(1.,yb-ya-2,.4)),((82.5,(ya+yb)/2,Z0+.1),(1.,yb-ya-2,.4))): A(kiste(m_,s_,'beton',seiten='xXyYZ',glatt_=1))
    F(36,ya+1,42,yb-1,'estrich',z=Z0+.1,platte=(6.,6.),marken=[('spur',[(39,-38),(39,-2)],3.2,.5)]); F(42,-23.2,79.6,-17.2,'estrich',z=Z0+.1,platte=(6.,6.),marken=[('spur',[(42,-20.2),(78,-20.2)],3.2,.5),('fleck',58,-20,3,.5)])
    for y,v in((ya-.45,0),(yb+.45,0)): A(flaeche([(24,y+.95*(1 if y<-20 else -1)-.42),(81,y+.95*(1 if y<-20 else -1)-.42),(81,y+.95*(1 if y<-20 else -1)+.42),(24,y+.95*(1 if y<-20 else -1)+.42)],Z0+.36,'team'))
    # ================= Bunker und Erdwaelle
    for k in LAGE: bunker(B,k)
    XK=XF-17.4; YR=sorted([q+d for q in(R1,-19.95,R2) for d in(-14.8,-14.05,-12.2,-8.,-3.4,0,3.4,8.,12.2,14.05,14.8)]); Y=[-73.4,-70.6,-67.4]+YR+[27.4,30.6,33.4]; H=lambda x,y:min(huegel(min((R1,-19.95,R2),key=lambda q:abs(q-y))-y),max(.2,.2+(x+82.5)*1.5))
    SCH=lambda x,Q,h_,M=(0.,):[Stueck([[(x,a,0.),(x,a,max(.1,h_(a)))],[(x,b_,0.),(x,b_,max(.1,h_(b_)))]],'erdwall',(1,0,0)) for a,b_ in zip(Q,Q[1:]) if min(abs((a+b_)/2-m_) for m_ in M)>14.]; A(SCH(XK,sorted(Y),lambda y:H(XK,y),(R1,-19.95,R2)))      # Stirn der Erddecke
    A(erde([-82.5,-79.4,-76.2,-73.,-70.4,-68.2,-64.6,-60.4,XK],sorted(Y),H,3))
    for v,y0 in((-1,R1-14),(1,R2+14)):          # vordere Flanken aussen mit Fluegelmauer
        q=sorted([y0,y0+v*3.,y0+v*6.,y0+v*9.4]); hh=lambda x,y,y0=y0:(lambda t,d:t*float(np.interp(d,[0,9.4],[9.6,.2]))+(1-t)*huegel(d+14.))(min(1,max(0,(x-XK)/7.)),abs(y-y0)); A(erde([XK-.2,-52.,-47.6,-43.2],q,hh,5)); a,b=sorted((y0,y0+v*10.6)); A(zug([(y0+v*.6,.1),(y0+v*10.8,.1),(y0+v*10.8,1.2),(y0+v*.6,11.)],-43.4,-42.,'beton',achse='x',tafel=(3.8,3.)))
    for y in(R1+14.8,-19.95+14.85): A(erde([XK-.2,-50.,-45.,XF-1.2],[y-.95,y,y+.95],lambda x,y:9.4,6,.1))
    E2=lambda S:A(welt(S,2)); q=[-22.4,-19.6,-17.,-14.05,-12.2,-8.,-3.4,0,3.4,8.,12.2,14.05,17.,19.6,22.4]; E2(erde([-33.4,-29.4,-25.,-21.,-17.4],q,lambda x,y:min(huegel(y),30.),9))
    E2(SCH(-17.4,q,huegel))
    for v in(-1,1): E2(erde([-17.6,-13.,-8.8,-4.4],sorted([v*14,v*17.,v*20.,v*22.6]),lambda x,y:(lambda t:t*float(np.interp(abs(y),[14,22.6],[9.6,.2]))+(1-t)*huegel(y))(min(1,max(0,(x+17.4)/7.))),11)); E2(zug([(v*14.6,.1),(v*23.8,.1),(v*23.8,1.2),(v*14.6,11.)],-4.6,-3.2,'beton',achse='x',tafel=(3.8,3.)))
    HB=[(y,max(.1,huegel(y)+.5)) for y in q]; E2(flaeche([(-34.6,-22.8,.1),*[(-34.6,*p) for p in HB],(-34.6,22.8,.1)],0,'beton',(-1,0,0),tafel=(5.,4.))); E2(flaeche([(-33.4,-22.8,.1),*[(-33.4,*p) for p in HB],(-33.4,22.8,.1)],0,'beton',(1,0,0),glatt_=1)); E2([Stueck([[(-34.6,*a),(-34.6,*b)],[(-33.4,*a),(-33.4,*b)]],'beton',(0,0,1),glatt_=1) for a,b in zip(HB,HB[1:])])
    for k in LAGE:
        for x,y,h_ in((-21.5,-5.,2.6),(-21.5,5.,2.6),(-26.,0,3.)): A(welt(leg(koerper([(eck(1.5,8),0),(eck(1.4,8),1.2)],'beton','beton',glatt_=1)+leg(lueftungshaube(.85,h_),(0,0,1.2)),(x,y,huegel(y)-.6)),k))
        for y in(-9.,9.): A(welt(kiste((-20.6,y,huegel(y)+.1),(3.4,3.4,1.6),'beton',glatt_=1)+kiste((-20.6,y,huegel(y)+1.),(2.6,2.6,.3),'gitter',lokal=1),k))
    # ================= Turm mit Betriebshaus
    TX,TY=15.,57.; turm(B,TX,TY); A(kiste((14.,70.6,2.6),(15.,6.4,4.6),'beton',tafel=(5.,2.3),seiten='xXyYZ')); A(koerper([([(6.1,67.),(21.9,67.),(21.9,74.2),(6.1,74.2)],4.9),([(6.1,67.),(21.9,67.),(21.9,74.2),(6.1,74.2)],5.8)],'stahl','dach',unten='tief',bolzen=0)); A(kiste((12.,70.6,5.92),(9.,5.4,.24),'team',seiten='xXyYZ')); A(leg(klima(3.6,3.,2.),(19.2,70.6,5.8),90)); A(tuer((17.6,67.4,Z0),(0,-1),2.6,4.2,dach=False)); A(kiste((11.4,67.34,3.2),(6.,.2,1.7),'fenster',seiten='xXyzZ')); A(kabel((15,66.9,5.4),(15,59.,7.),.6,.1),n='HD')
    # ================= Radarkuppel
    kx,ky=-67.,64.; A(kiste((kx,ky,3.7),(16.,16.,7.),'beton',tafel=(5.3,3.5),seiten='xXyY')); a=[(kx-8.5,ky-8.5),(kx+8.5,ky-8.5),(kx+8.5,ky+8.5),(kx-8.5,ky+8.5)]; A(koerper([(a,7.),(a,8.2)],'stahl','dach',unten='tief',bolzen=0)); A(gelaender([(*q,8.2) for q in A_([kx,ky])+(A_(a)-(kx,ky))*.96],2.2,zu=True,teil=4.)); [A(kiste((kx+v*5.8,ky+w_*5.8,8.34),(3.8,3.8,.26),'team',seiten='xXyYZ')) for v in(-1,1) for w_ in(-1,1)]
    A(drehk((kx,ky,8.2),(0,0,1),[(0,6.),(2.,5.6),(2.3,6.2)],'stahl',16,farbe='gruen',bolzen=0)); KR=7.6; kz=16.6; w0=-52; pr=[(kz-8.2+KR*math.sin(q),max(.02,KR*math.cos(q))) for q in np.radians(np.linspace(w0,90,9))]; A(drehk((kx,ky,8.2),(0,0,1),pr,'stahl',16,glatt=False,farbe=(206,204,190),bolzen=0,platte=(3.2,2.8)),'kuppel')
    for q in(-20,22,58): z=kz+KR*math.sin(math.radians(q)); A(drehk((kx,ky,z),(0,0,1),[(-.1,KR*math.cos(math.radians(q))+.05),(.1,KR*math.cos(math.radians(q))+.05)],'glattstahl',16,farbe='grau'),'kuppel')
    A(tor((kx+8.,ky-3.,Z0),(1,0),5.,4.6)); A(tuer((kx+3.,ky-8.,Z0),(0,-1),2.6,5.)); A(kiste((kx-3.6,ky-8.1,4.6),(5.,.3,1.8),'fenster',seiten='xXyzZ')); A(kiste((kx+8.1,ky+4.6,4.6),(.3,4.6,1.8),'fenster',seiten='XyYzZ')); A(leiter((kx+8.,ky+1.6,Z0),8.4,(1,0),korb=False)); A(rohrzug([(kx+8.4,ky+7.,Z0),(kx+8.4,ky+7.,9.),(kx+5.,ky+4.,9.4)],.3,'rohr',6,farbe='gelb'))
    radar_(B,-45.,66.)
    # ================= Tanklager: Auffangwanne, drei Tanks, Leitungen, Pumpenhaus
    x0,x1,y0,y1=-72.,-38.6,38.,51.
    for m_,s_ in((((x0+x1)/2,y0,1.2),(x1-x0,.8,1.9)),(((x0+x1)/2,y1,1.2),(x1-x0,.8,1.9)),((x0,(y0+y1)/2,1.2),(.8,y1-y0+.8,1.9)),((x1,(y0+y1)/2,1.2),(.8,y1-y0+.8,1.9))): A(kiste(m_,s_,'beton',seiten='xXyYZ',glatt_=1))
    for i,x in enumerate((-65.4,-55.2,-45.)):
        y=45.4; g_='tank%d'%i; A(drehk((x,y,Z0),(0,0,1),[(0,4.7),(.6,4.7),(.6,4.35),(7.4,4.35)],'stahl',18,glatt=True,farbe=(178,176,162),platte=(5.,2.7),bolzen=0),g_); A(drehk((x,y,7.7),(0,0,1),[(0,4.45),(1.9,4.45)],'team',18),g_); A(drehk((x,y,9.6),(0,0,1),[(0,4.5),(.25,4.5),(.9,3.),(1.3,.6)],'stahl',18,farbe=(178,176,162),bolzen=0),g_); A(scheibe((x,y,10.9),(0,0,1),.6,'metall',18),g_)
        A(leg(sechseckluke(0,0,0,.9),(x+1.6,y+1.4,10.1)),g_); A(leiter((x+4.35,y,Z0),10.4,(1,0),1.2,korb=False),g_); A(gelaender([(x+3.7*math.cos(q),y+3.7*math.sin(q),9.95) for q in np.radians(np.arange(0,360,45))],1.7,zu=True,teil=3.),g_); A(rohrzug([(x,y-4.2,1.5),(x,y-5.6,1.5),(x,y-5.6,2.6)],.4,'rohr',8,farbe='gelb')); A(schieber((x,y-5.2,1.8),.7))
    A(rohrbuendel([(-70.,39.8,2.7),(-37.,39.8,2.7),(-35.,39.8,2.7),(-35.,33.4,2.7),(-35.,33.4,1.)],2,.4,1.1,('gelb','zink'),quer=(.7,.7))); [A(kiste((x,39.8,1.2),(.5,2.6,2.1),'glattstahl',farbe='gruen')) for x in(-60.,-50.,-41.)]
    A(kiste((-34.4,30.4,2.2),(6.,5.6,3.8),'stahl',farbe='hell',seiten='xXyYZ',platte=(3.,1.9),bolzen=0)); A(kiste((-34.4,30.4,4.3),(6.6,6.2,.4),'stahl',bolzen=0)); A(kiste((-34.4,30.4,4.6),(5.,4.6,.2),'team',seiten='xXyYZ')); A(kiste((-31.3,30.4,2.2),(.2,4.,2.4),'lamelle',seiten='XyYzZ',lokal=1)); A(tuer((-34.4,27.6,Z0),(0,-1),2.2,3.4,dach=False)); A(rohrzug([(-31.4,28.6,1.),(-29.4,28.6,1.),(-29.4,25.,1.),(-29.4,25.,2.2)],.3,'rohr',8,farbe='rot')); A(drehk((-29.4,23.4,1.7),(0,1,0),[(0,1.3),(.15,1.3),(.15,.8),(1.3,.8),(1.3,1.3),(1.45,1.3)],'glattstahl',12,farbe='rot',glatt=False)+[s for v in(23.4,24.85) for s in scheibe((-29.4,v,1.7),(0,-1 if v<24 else 1,0),1.3,'glattstahl',12,farbe='rot')]); A(kiste((-29.4,24.1,.6),(1.4,1.8,.7),'metall'))
    # ================= Hubschrauberplatz
    hx,hy=46.46,55.; A(drehk((hx,hy,Z0),(0,0,1),[(0,20.9),(.1,20.7)],'beton',32,glatt_=1)); A(scheibe((hx,hy,Z0+.1),(0,0,1),20.7,'asphalt',32,marken=[('kreis',hx,hy,19.6,.7,ws),('kreis',hx,hy,13.6,.6,ge),('h',hx,hy,17.,ws,90),('fleck',hx+3,hy-4,6,.45),('fleck',hx-6,hy+5,4,.4)])); A([Stueck([[(hx+q_*math.cos(w_),hy+q_*math.sin(w_),Z0+.2) for q_ in(17.,18.6)] for w_ in np.radians(np.linspace(a_+3,a_+42,6))],'team',(0,0,1)) for a_ in range(0,360,45)])
    for i in range(16): a_=math.radians(i*22.5+11); p=(hx+20.3*math.cos(a_),hy+20.3*math.sin(a_)); A(drehk((*p,Z0+.08),(0,0,1),[(0,.36),(.2,.26)],'metall',6)+scheibe((*p,Z0+.28),(0,0,1),.26,'lampe',6,farbe=(170,214,150))); B.lampe(*p,Z0+.4,1.7,(120,255,150),.6)
    A(drehk((71.8,31.2,1.9),(1,0,0),[(0,.3),(.35,1.5),(6.6,1.5),(6.95,.3)],'glattstahl',12,farbe='hell')); A(kiste((75.3,31.2,3.5),(4.,1.1,.2),'team',seiten='xXyYZ')); [A(kiste((x,31.2,.75),(.5,2.6,1.),'beton',glatt_=1)) for x in(73.4,77.2)]; A(kiste((70.2,30.6,1.5),(1.4,1.8,2.4),'glattstahl',farbe='rot')); A(rohrzug([(70.2,31.5,1.6),(70.2,33.,.6),(67.8,34.,.45),(66.6,32.4,.45)],.14,'kabel',5))
    A(leg(stapel(3),(77.4,24.6,Z0),8)); A(leg(stapel(4),(71.,24.4,Z0),-6)); A(leg(container(12.,'gruen'),(60.,26.2,Z0),0)); A(leg(container(12.,'sand'),(46.,26.2,Z0),0)); A(kiste((60.,26.2,7.24),(9.,4.6,.2),'team',seiten='xXyYZ'))
    # ================= Gruenflaeche: Windsack, Bombenlager in Betonboxen, Landehilfen
    wx,wy=30.,-11.; A(koerper([(eck(1.3,6,0,wx,wy),.2),(eck(1.,6,0,wx,wy),1.2)],'beton','beton',glatt_=1)+drehk((wx,wy,1.2),(0,0,1),[(0,.26),(10.6,.16)],'metall',8,farbe='weiss')+[s for z in(4.,8.) for s in drehk((wx,wy,z),(0,0,1),[(0,.28),(1.6,.26)],'glattstahl',8,farbe='orange')]); B.knochen['WINDSACK']=((wx,wy,11.6),None); L=5.6; sack=lambda u:(.3+u*L,0,11.4-.9*u*u); S=drehk((wx,wy,11.2),(0,0,1),[(0,.24),(.6,.24)],'metall',6)
    for i in range(5): S+=[Stueck([[(wx+sack(u)[0],wy+(.85-.4*u)*math.cos(q),sack(u)[2]+(.85-.4*u)*math.sin(q)) for q in np.linspace(0,2*math.pi,9)] for u in(i/5,(i+1)/5)],'zelt','aussen',zu=True,farbe=(206,96,40) if i%2==0 else (214,210,198)),Stueck([[(wx+sack(u)[0],wy+(.83-.4*u)*math.cos(q),sack(u)[2]+(.83-.4*u)*math.sin(q)) for q in np.linspace(0,2*math.pi,9)] for u in(i/5,(i+1)/5)],'tief','innen',zu=True)]
    A(S,n='HD',kn='WINDSACK'); A(leg([s for s in S],(0,0,0)) and leg(S,(wx-.4,wy,1.6),0,70,m=1.,R=dm(0,70)@np.eye(3)) if 0 else [],n='E')
    for i,x in enumerate((52.,68.)):
        for y,v in((-30.2,1),(-10.2,-1)):       # offene Boxen zum Weg hin
            A(kiste((x,y-v*4.6,2.2),(13.,1.,4.2),'beton',tafel=(4.3,2.1),seiten='xXyYZ')); [A(kiste((x+w_*6.,y-v*.6,2.2),(1.,7.2,4.2),'beton',tafel=(3.6,2.1),seiten='xXyYZ')) for w_ in(-1,1)]; A(kiste((x,y-.5*v,Z0+.12),(11.,7.2,.16),'estrich',seiten='xXyYZ')); A(kiste((x,y-v*4.6,4.42),(12.4,.7,.2),'team',seiten='xXyYZ'))
            if (i+(v>0))%2:
                for j,(p,z) in enumerate(((-3.4,.9),(-1.7,.9),(0,.9),(1.7,.9),(3.4,.9),(-2.5,2.2),(-.8,2.2),(.9,2.2),(2.6,2.2))): A(leg(bombe(4.6,.62,'dunkel' if j%4==3 else 'oliv'),(x+p,y-v*.8,z+.35),90))
                for q in(-1.4,1.4): A(kiste((x,y-v*.8+q,.75),(10.,.4,.45),'holz')); A(kiste((x,y-v*.8+q,1.98),(8.2,.3,.2),'holz'))
            else: [A(leg(stapel(int(7+3*j)),(x-2.9+5.8*j,y-v*.8,Z0+.2),r.uniform(-6,6))) for j in(0,1)]
    A(leg(schlepper(),(66.,-20.2,Z0+.1),0)); [A(leg(wagen(i),(58.6-6.8*i,-20.2,Z0+.1),0)) for i in range(2)]; A(leg(schlepper(),(26.,-68.,Z0),4)); A(leg(wagen(2),(18.4,-68.5,Z0),4))
    for i in range(4): A(kiste((26.6+i*2.4,-35.,.95),(1.4,1.,.9),'glattstahl',stile={'X':'lampe'},farbe='orange')); A(kiste((26.6+i*2.4,-35.,.4),(.3,.3,.4),'metall'))
    A(leg(kiste((0,0,1.5),(4.,2.4,2.4),'glattstahl',farbe='gruen',stile={'y':'lamelle'})+kiste((0,0,.35),(4.4,2.8,.3),'beton')+drehk((-1.2,.4,2.7),(0,0,1),[(0,.2),(1.,.2)],'metall',6),(26.6,-24.,Z0),90))
    # Randstreifen vorn: Bereitschaftshaus, Vorraete
    A(kiste((-18.,-70.4,3.1),(22.,7.4,5.6),'beton',tafel=(5.5,2.8),seiten='xXyY')); a=[(-29.6,-74.7),(-6.4,-74.7),(-6.4,-66.1),(-29.6,-66.1)]; A(koerper([(a,5.7),(a,6.8)],'stahl','dach',unten='tief',bolzen=0)); [A(kiste((x,-70.4,6.92),(6.,6.4,.24),'team',seiten='xXyYZ')) for x in(-25.4,-10.6)]; A(leg(klima(4.,3.4,2.2),(-18.,-70.4,6.8))); A(antenne(-20.6,-72.6,6.8,6.4)); [A(kiste((x,-74.16,3.9),(5.,.2,1.8),'fenster',seiten='xXyzZ')) for x in(-24.6,-11.4)]; A(tuer((-18.,-74.1,Z0),(0,-1),3.,4.6)) if 0 else A(kiste((-18.,-74.2,2.6),(3.,.24,4.6),'tuer',seiten='xXyZ',lokal=1)); A(tor((-12.,-66.7,Z0),(0,1),6.,4.)); A(tuer((-22.,-66.7,Z0),(0,1),2.6,4.4,dach=False)); A(kiste((-26.4,-66.62,3.6),(4.,.2,1.8),'fenster',seiten='xXYzZ'))
    for x,s_,d in((4.,2,5),(9.6,5,-8),(-1.6,3,3),(38.,6,6),(43.6,7,-4)): A(leg(stapel(s_),(x,-70.6,Z0),d))
    for x in(52.,60.,68.): A(leg(sperre(6.8),(x,-73.4,Z0),90))
    A(leg(container(12.,'blau'),(34.,-72.2+.2,Z0),0)) if 0 else None
    # Bahnbefeuerung neben den Bahnen
    for y,x_ in((R1-10.7,range(-24,83,12)),(R1+10.45,range(26,83,12)),(R2-10.45,range(26,83,12)),(R2+10.7,range(6,83,12))):
        for x in x_: A(drehk((x,y,Z0),(0,0,1),[(0,.42),(.3,.42),(.45,.26)],'glattstahl',8,farbe='gelb')+drehk((x,y,Z0+.45),(0,0,1),[(0,.24),(.3,.18)],'lampe',6)+scheibe((x,y,Z0+.75),(0,0,1),.18,'lampe',6)); B.lampe(x,y,Z0+.7,2.1,(255,226,160),.75)
    for i,x in enumerate((4.6,10.2,15.8)): fahne(B,i+1,x,29.6,Z0,17.,6.4,4.)
    lampenmast(B,22.4,34.,17,-120); lampenmast(B,79.6,73.,17,-140); lampenmast(B,79.4,-73.,16,130); lampenmast(B,-2.6,-73.6,16,80); lampenmast(B,31.,-31.,16,150); lampenmast(B,-34.6,56.,18,150); lampenmast(B,-79.6,40.,16,20,1)
    B.lampe(hx,hy,Z0+.4,13.,st=.3); B.lampe(-55,42,2.4,10.,st=.35)
    # ================= Schaden
    b=lambda k,p,n,R,s,z,g_=None,f=bresche:A(welt(f(p,n,R,s),k) if k else f(p,n,R,s),g_,z); h=lambda x,y,R,H_,s,zu,**kk:A(schutt(x,y,R,H_,s,**kk),n=zu); fn=lambda i:(lambda a,c_:(0,a[1]-c_[1],-(a[0]-c_[0])))(AO[i],AO[i+1]); q1=lambda x,i,v=1:((x,v*(AO[i][0]+AO[i+1][0])/2,(AO[i][1]+AO[i+1][1])/2+.1),(0,-v*fn(i)[1],-fn(i)[2]) if fn(i)[2]<0 else (0,v*fn(i)[1],fn(i)[2]))
    dach=lambda x,i,v:((x,v*(AO[i][0]+AO[i+1][0])/2,(AO[i][1]+AO[i+1][1])/2+.34),(0,v*(AO[i+1][1]-AO[i][1]),AO[i][0]-AO[i+1][0]))
    b(3,*dach(-8.9,3,-1),2.,1,'D'); b(1,*dach(-3.8,4,1),1.9,2,'DE'); b(4,(1.3,-13.2,8.),(1,0,0),1.5,3,'DE'); b(2,*dach(-9.,3,-1),2.2,4,'DE'); b(0,(-27,-62.,8.),(0,-.7,.7),.1,5,'D') if 0 else None
    for x,y,R,s in((34,-33,2.6,11),(75,-34,2.2,12)): b(0,(x,y,Z0+.1),(0,0,1),R,s,'DE',None,trichter)
    b(0,(-16.,-70.4,6.9),(0,0,1),2.,13,'DE'); h(-4.,-72.,2.4,1.2,14,'DE'); b(0,(-55.2,40.98,5.),(0,-1,0),1.3,15,'DE','tank1',blechloch); b(0,(kx+4.,ky-6.4,17.),(.45,-.85,.1),2.,16,'DE','kuppel',blechloch) if 0 else b(0,(kx+KR*.62,ky-KR*.62,kz+KR*.48),(.62,-.62,.48),1.9,16,'DE','kuppel',blechloch); b(0,(kx+8.05,ky-7.,4.),(1,0,0),1.,17,'DE'); h(24.,70.,2.4,1.2,18,'DE')
    b(1,*dach(-9.,3,-1),2.6,22,'E'); b(4,(1.3,8.,17.2),(1,0,0),2.1,24,'E'); b(1,(1.3,-13.3,9.),(1,0,0),1.5,25,'E'); b(2,(1.3,13.2,10.),(1,0,0),1.5,27,'E')
    for x,y,R,s in((-62,-30,4.,31),(-64,6,4.4,32),(-60,-56,3.4,33)): b(0,(x,y,H(x,y)+.1),(0,0,1),R,s,'E',None,trichter)
    h(-35.2,-63.6,3.6,2.6,41,'E'); h(-35.4,-34.8,2.2,1.8,42,'E'); h(-35.4,-5.,2.2,1.8,43,'E'); h(-35.,24.6,3.2,2.2,44,'E'); h(-28.6,36.4,2.8,2.,45,'E'); h(1.6,36.6,3.,2.,46,'E'); h(-70.,40.,3.4,1.6,47,'E'); h(-52.,58.,5.,2.4,48,'E'); h(8.,64.,4.,2.2,49,'E'); h(-10.,-64.4,3.4,1.6,50,'E'); h(60.,-29.,3.4,1.6,51,'E'); b(0,(-24.,-70.4,7.),(0,0,1),3.2,52,'E'); b(0,(18.,-20.,Z0),(0,0,1),.1,53,'E') if 0 else None; b(0,(72,27,Z0+.1),(0,0,1),2.4,54,'E',None,trichter); b(0,(12,70.6,6.),(0,0,1),2.4,55,'E')
    b(0,(-45.,45.4,10.),(0,0,1),2.9,56,'E','tank2',blechloch); b(0,(kx-2.,ky-KR*.70,kz+KR*.62),(-.2,-.7,.62),3.8,57,'E','kuppel',blechloch)
    O,U_=torblatt(3); A(leg(leg(O,(-XT,0,-ZT+HH)),(-32.,-64.,.5),0,-72,0) if 0 else leg(leg(U_,(-XT,0,-ZT+2*HH)),(30.,-26.,.7),14,84,0),n='E')
    B.sturz.update(turm=((TX-5,TY+5,1.),(0,-13.,11.),(0,0,-1.6)),radar=((-45.,66.,1.6),(0,-6,-7),(0,0,-.3)),tank1=((-55.2,45.4,.3),(0,7,-4),(0,0,-.7)),tank2=((-41.,42.,.3),(0,13,9),(0,0,-1.6)),kuppel=((kx,ky,10.),(12,9,11),(0,0,-1.6)))
    B.rauch((XF-9.,-49.56,20.),(-45.,45.4,11.),(XF-9.,9.75,21.),(TX,TY,30.))
    B.rot={}; B.raeum=raeum; B.wall=schneewall()
    for n,(p,a_) in PUNKTE.items(): B.knochen[n]=(p,None); B.rot[n]=a_
    N=240; t=lambda j,i,m:math.radians(m+8*math.sin(2*math.pi*2*j/N+i*1.1)+4*math.sin(2*math.pi*5*j/N+i)); dq=lambda q:(0,0,math.sin(q/2),math.cos(q/2))
    B.anim['A']=(N,{'RADAR':drehung(N,2),'WINDSACK':[('Q',[dq(math.radians(10+13*math.sin(2*math.pi*j/N)+5*math.sin(2*math.pi*3*j/N+1))) for j in range(N)])],**{f'FAHNE{i:02d}':[('Q',[dq(t(j,i,14)) for j in range(N)])] for i in(1,2,3)}}); B.masse=(83,76,34); return B
