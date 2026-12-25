"""JBBHQT: das Fahrzeugtor des Hauptquartiers als eigenes Modell. Segmenttor aus acht Gliedern, faehrt in Schienen nach oben und unter die Garagendecke; zwei gelbe Drehleuchten.
Bewegungen AUF und ZU, je 45 Bilder. Masse gelten auch fuer den Torbau in bau_hq.py."""
from bau_teile import *
CY=36.5; FRONT=25.; HINTEN=-18.; WEIT=11.; HOCH=17.85; TX=22.9; Z0=.42; GL=8; GH=(18.1-Z0)/GL; R_=1.3; WEG=18.7      # Mitte y, Vorderkante x, Rueckseite x, halbe Weite, Unterkante Sturz, Ebene des Torblatts
def bahn(p):
    """Ort auf der Schiene: senkrecht bis 18.1, Viertelkreis, dann waagrecht nach hinten"""
    b=R_*math.pi/2
    if p<=18.1: return TX,p
    if p<=18.1+b: a=(p-18.1)/R_; return TX-R_+R_*math.cos(a),18.1+R_*math.sin(a)
    return TX-R_-(p-18.1-b),18.1+R_
def glied(i,weg):
    a,b=bahn(Z0+GH*i+weg),bahn(Z0+GH*(i+1)+weg); f=math.atan2(b[0]-a[0],b[1]-a[1]); return (a[0]+b[0])/2,(a[1]+b[1])/2,f
def bau():
    B=Bau('JBBHQT'); b=2*WEIT-.75
    for i in range(GL):
        x,z,_=glied(i,0); kn=f'TOR{i+1:02d}'; B.knochen[kn]=((x,CY,z),None); q=lambda S,**k:B.dazu(leg(S,(x,CY,z)),kn=kn)
        q(kiste((0,0,0),(.42,b,GH-.04),'stahl',stile={'x':'glattstahl'},farbe='gruen',platte=(5.3,9.),eigen=1))
        q(kiste((.29,0,-GH/2+.22),(.2,b-.2,.3),'glattstahl',farbe='hell')); [q(kiste((-.3,y,0),(.22,.5,GH-.1),'glattstahl',farbe='dunkel')) for y in(-9.,-3.,3.,9.)]
        for v in(-1,1): q(kiste((.02,v*(b/2+.1),0),(.3,.3,.5),'metall'))
        if i==0: q(kiste((.27,0,.18),(.16,b-.3,1.1),'warn',seiten='XyYzZ',breit=2.4)); q(kiste((0,0,-GH/2-.02),(.5,b,.16),'gummi'))
        if i in(4,5): q(kiste((.27,0,0),(.14,10.,GH-.62),'team',seiten='XyYzZ'))
        if i==3: [q(kiste((.24,y,.1),(.12,2.6,1.),'glas',seiten='XyYzZ',n=(2,1),rahmen=.14)) for y in(-8.,-4.8,4.8,8.)]
    for i,v in enumerate((-1,1)):
        x,y,z=FRONT+1.35,CY+v*(WEIT+1.05),15.6; kn=f'LICHT{i+1:02d}'; B.knochen[kn]=((x,y,z),None); B.dazu(kiste((x-.2,y,z-.35),(1.5,1.3,.3),'glattstahl',farbe='dunkel')+drehk((x,y,z-.2),(0,0,1),[(0,.62),(.3,.62)],'glattstahl',10,farbe='dunkel')+scheibe((x,y,z+.1),(0,0,1),.62,'metall',10))
        O=[]
        for k in range(10): a0,a1=2*math.pi*k/10,2*math.pi*(k+1)/10; O.append(Stueck([[(.55*math.cos(a0),.55*math.sin(a0),.1),(.5*math.cos(a0),.5*math.sin(a0),1.15)],[(.55*math.cos(a1),.55*math.sin(a1),.1),(.5*math.cos(a1),.5*math.sin(a1),1.15)]],'lampe',(math.cos(a0),math.sin(a0),0),farbe=(255,176,40) if k<5 else (150,84,20)))
        B.dazu(leg(O+scheibe((0,0,1.15),(0,0,1),.5,'lampe',10,farbe=(214,136,34)),(x,y,z)),kn=kn)
    N=45; e=lambda t:t*t*(3-2*t); auf=[WEG*e(min(1,t/(N-1))) for t in range(N)]
    for name,W in(('AUF',auf),('ZU',auf[::-1])):
        K={}
        for i in range(GL): x0,z0,_=glied(i,0); L=[glied(i,s) for s in W]; K[f'TOR{i+1:02d}']=[('X',[l[0]-x0 for l in L]),('Z',[l[1]-z0 for l in L]),('Q',[(0,math.sin(l[2]/2),0,math.cos(l[2]/2)) for l in L])]
        for i in(0,1): K[f'LICHT{i+1:02d}']=[('Q',[(0,0,math.sin(a/2),math.cos(a/2)) for a in(2*math.pi*2*t/(N-1)*(1-2*i) for t in range(N))])]
        B.anim[name]=(N,K)
    return B
# ---------------------------------------------------------------- Schneiden: Bunkerteile raus aus der Garage
def _halb(P,n,d):
    """konvexes Vieleck auf die Seite P@n<=d beschneiden"""
    O=[]; 
    for a,b in zip(P,np.roll(P,-1,0)):
        u,v=a@n-d,b@n-d
        if u<=1e-9: O.append(a)
        if (u<-1e-9 and v>1e-9)or(u>1e-9 and v<-1e-9): O.append(a+(b-a)*u/(u-v))
    return A_(O) if len(O)>2 else None
def ausschneiden(S,x=HINTEN+1.,y=CY-WEIT-1.):
    """Flaechen im Bereich x>x und y>y entfernen (Wanddicke des Torbaus)"""
    O=[]; ex,ey=A_((1.,0,0)),A_((0,1.,0))
    for s in S:
        q=s.P.reshape(-1,3)
        if q[:,2].max()<=.52: O.append(s); continue          # Grundplatte und Fahrbahn bleiben
        if not((q[:,1].max()>y)and(q[:,0].max()>x)) or not((q[:,1]>y)&(q[:,0]>x)).any() and s.P.shape[:2]!=(2,2): O.append(s); continue
        if s.P.shape[:2]!=(2,2): continue
        P=A_([s.P[0,0],s.P[1,0],s.P[1,1],s.P[0,1]]); a=_halb(P,ey,y); c=_halb(P,-ey,-y); c=None if c is None else _halb(c,ex,x)
        for T in(a,c):
            if T is not None and np.linalg.norm(sum(np.cross(T[i]-T[0],T[i+1]-T[0]) for i in range(1,len(T)-1)))>.4:
                k={**s.k}; t=flaeche(T,0,s.stil,tuple(s.N.reshape(-1,3).mean(0)),**k)[0]; t.nur=s.nur; t.gruppe=s.gruppe; t.knochen=s.knochen; O.append(t)
    return O
def torbau(B):
    """Torbau mit Garage: aussen Beton, innen dunkler Raum mit Boden, Waenden, Decke, Regalen und Leuchten"""
    y0,y1=CY-WEIT,CY+WEIT; a0,a1=y0-2,y1+2; F,H=FRONT,HINTEN; g='tor'; T=[(H,a0),(F,a0),(F,a1),(H+5,a1),(H,a1-5)]; T2=[(H+.6,a0+.6),(F-.6,a0+.6),(F-.6,a1-.6),(H+5.3,a1-.6),(H+.6,a1-5.3)]; ZD=20.6
    B.dazu(koerper([(T,.3),(T,20.8)],'beton',seiten=[0,2,3,4],tafel=(5.2,4.2)),g); B.dazu(koerper([(T,20.8),(T2,21.7)],'beton','dach',glatt_=1),g)
    V=lambda P,aus,stil='beton',**k:B.dazu([Stueck([[P[0],P[3]],[P[1],P[2]]],stil,aus,uv='eben',**k)],g)
    for u,v in((a0,y0),(y1,a1)): V([(F,u,.3),(F,v,.3),(F,v,20.8),(F,u,20.8)],(1,0,0),glatt_=1)
    V([(F,y0,HOCH),(F,y1,HOCH),(F,y1,20.8),(F,y0,20.8)],(1,0,0),glatt_=1); I=F-1.4
    V([(I,y0,HOCH),(F,y0,HOCH),(F,y1,HOCH),(I,y1,HOCH)],(0,0,-1),glatt_=1); V([(I,y0,HOCH),(I,y1,HOCH),(I,y1,ZD),(I,y0,ZD)],(-1,0,0),glatt_=1)
    for y,n in((y0,1),(y1,-1)): V([(I,y,.3),(F,y,.3),(F,y,HOCH),(I,y,HOCH)],(0,n,0),glatt_=1)
    # Innenraum
    h=H+1.8; U=[(h,y0),(I,y0),(I,y1),(h+2.6,y1),(h,y1-2.6)]; m=A_(U).mean(0); IN=dict(farbe=(104,106,98),dichte=.7,tafel=(6.,5.))
    for i in(0,2,3,4): a,b=A_(U[i],float),A_(U[(i+1)%5],float); n=A_((b-a)[::-1])*(1,-1); n=n if n@(m-a)>0 else -n; V([(*a,.3),(*b,.3),(*b,ZD),(*a,ZD)],(*n,0),**IN)
    B.dazu(flaeche(U,ZD,'betond',(0,0,-1),farbe=(84,84,78),dichte=.5),g); B.dazu(flaeche(U,.5,'asphalt',farbe=(92,92,88),dichte=.8,marken=[('linie',-15,y0+1.2,23,y0+1.2,.4,'gelb'),('linie',-15,y1-1.2,23,y1-1.2,.4,'gelb'),('spur',[(-14,CY-6),(24,CY-6)],5.,.6),('spur',[(-14,CY+6),(24,CY+6)],5.,.6),('sechseck',4,CY,6.,.5,'weiss',0),('fleck',10,CY+2,4,.5),('fleck',-4,CY-3,3,.5)]))
    for x in(-11.,-3.,5.,13.): B.dazu(kiste((x,CY,ZD-.35),(.7,2*WEIT-.1,.7),'glattstahl',farbe='dunkel',seiten='xXz'),g)
    for v in(-1,1):
        w_=CY+v*WEIT
        for x in(-12.,-4.,4.,12.,19.): B.dazu(kiste((x,w_-v*.2,15.4),(4.2,.36,.5),'lampe',farbe=(250,232,190)),g); B.dazu(kiste((x,w_-v*.16,15.85),(4.6,.4,.3),'glattstahl',farbe='dunkel'),g)
        B.dazu(kiste((4,w_-v*.3,13.4),(36,.55,.35),'gitter',farbe='dunkel'),g); [B.dazu(rohrzug([(-14,w_-v*.35,z),(22.4,w_-v*.35,z)],.2,'rohr',6,farbe=f),g) for z,f in((12.2,'rot'),(11.6,'zink'))]
        B.dazu(kiste((4.6,w_-v*.12,3.),(37,.2,1.1),'warn',seiten='yYZz',breit=2.4),g)
        # flache Regale an der Wand, Tiefe 1.1, der Panzer hat daneben Platz
        for x0 in((8.,16.) if v>0 else (6.,13.6)):
            for z in(4.4,6.8,9.2): B.dazu(kiste((x0,w_-v*.6,z),(6.2,1.05,.16),'metall'),g); r=np.random.default_rng(int(x0*z)); xx=x0-2.8
            for z in(4.4,6.8,9.2):
                r=np.random.default_rng(int(x0*7+z*10)); xx=x0-2.9
                while xx<x0+2.: b=r.uniform(.8,1.7); hh=r.uniform(.7,1.6); B.dazu(kiste((xx+b/2,w_-v*.6,z+.08+hh/2),(b-.12,.8,hh),('munkiste','kistenholz','glattstahl')[int(r.integers(3))]),g); xx+=b
            for q in(-3.1,0,3.1): [B.dazu(kiste((x0+q,w_-v*e_,5.6),(.16,.16,10.4),'glattstahl',farbe='gruen'),g) for e_ in(.12,1.08)]
        # Laufschienen des Tors
        s_=CY+v*(WEIT-.17); L=[(TX,Z0),(TX,18.1),(TX-.4,19.),(TX-1.3,19.4),(3.,19.4)]
        for a,b in zip(L,L[1:]): B.dazu(stab((a[0],s_,a[1]),(b[0],s_,b[1]),.17,'metall',4),g)
        for x in(6.,13.,20.): B.dazu(kiste((x,s_,20.05),(.3,.3,1.1),'metall'),g)
    B.dazu(kiste((h+.3,CY,8.6),(.5,9.,9.),'tafel',seiten='XyYzZ'),g); [B.dazu(kiste((h+.35,CY+y,5.),(.6,3.,7.),'metall'),g) for y in(-8.4,8.)]
    # Stahlrahmen, Warnkanten, Leuchten, Bronzeband
    for v in(-1,1): w_=CY+v*(WEIT+1.); B.dazu(kiste((F+.3,w_,9.2),(.7,2.04,17.8),'stahl',farbe='hell',seiten='XyYZ'),g); B.dazu(kiste((F+.7,CY+v*(WEIT+.45),6.),(.14,.8,11.),'warn',seiten='XyYZ'),g)
    B.dazu(kiste((F+.3,CY,HOCH+1.25),(.7,2*WEIT+4.04,2.4),'stahl',farbe='hell',platte=(5.2,9.)),g); B.dazu(kiste((F+.72,CY,HOCH+1.95),(.2,2*WEIT+4.1,.55),'bronze',seiten='XyYzZ'),g)
    for y in(-7.5,0,7.5): B.dazu(leg(kiste((0,0,0),(1.3,2.,.7),'glattstahl',stile={'z':'lampe'},farbe='dunkel'),(F+1.2,CY+y,HOCH+.8),y=20),g)
    for w_ in(a0+.8,a1-.8): B.dazu(zug([(F,.3),(F+8.4,.3),(F+8.4,2.4),(F+3,10.4),(F,10.4)],w_-.8,w_+.8,'beton',offen=(0,),tafel=(5.,4.)))
    # Dach
    z=21.7; tm=lambda x,y,b,l:B.dazu(kiste((x,y,z+.16),(b,l,.4),'team',seiten='xXyYZ'),g); tm(19.6,CY,6.4,20.); tm(-8.6,CY-3.,7.,13.)
    for x,y,d in((1.,30.,0),(1.,36.,0),(9.4,43.6,90)): B.dazu(leg(klima(5.8,4.2,2.8),(x,y,z),d),g)
    B.dazu(leg(lueftungshaube(1.2,2.6),(10.6,29.,z)),g); B.dazu(leg(lueftungshaube(1.2,2.6),(10.6,33.,z)),g); B.dazu(sechseckluke(2.,43.4,z,2.),g); B.dazu(leg(schuessel(2.,36),(-13.,43.,z),-50),g)
    B.dazu(rohrzug([(3.9,30.,z+1.2),(7.,30.,z+1.2),(7.,40.6,z+1.2),(9.4,40.6,z+1.2)],.32,'rohr',6),g); B.dazu(gelaender([(F-1.,a0+1.,z),(F-1.,a1-1.,z),(H+5.6,a1-1.,z),(H+1.,a1-5.6,z),(H+1.,a0+1.,z),(F-1.,a0+1.,z)],2.4),g)
    # Seite -y: Tuer, Leiter, Lueftungsgitter
    B.dazu(tuer((20.6,a0,.35),(0,-1),3.6,7.),g); B.dazu(leiter((14.8,a0,.3),22.4,(0,-1)),g); [B.dazu(kiste((x,a0-.14,17.2),(4.6,.3,2.2),'lamelle',seiten='xXyzZ'),g) for x in(8.4,0.,-8.4)]; B.dazu(kiste((3.5,a0-.12,14.2),(42.6,.26,.6),'bronze',seiten='yzZ'),g)
    # Rueckseiten: Lueftung, Bronzeband, Schaltkasten, Fallrohre
    for x in(-8.,2.,12.): B.dazu(kiste((x,a1+.14,16.6),(5.,.3,2.4),'lamelle',seiten='xXYzZ'),g)
    B.dazu(kiste((6.,a1+.12,13.4),(37.8,.26,.6),'bronze',seiten='YzZ'),g); B.dazu(kiste((-5.,a1+.5,3.4),(4.,1.,5.),'metall'),g); B.dazu(kiste((-10.5,a1+.4,2.6),(2.4,.8,3.6),'glattstahl',farbe='gruen'),g)
    for x in(-2.2,17.4): B.dazu(rohrzug([(x,a1-.4,21.3),(x,a1+.45,20.4),(x,a1+.45,.5)],.26,'rohr',6),g)
    for y in(28.,36.,42.): B.dazu(kiste((H-.14,y,16.6),(.3,4.,2.4),'lamelle',seiten='xyYzZ'),g)
    # zerstoert: das Blatt haengt verbeult und durchschlagen im Rahmen
    B.dazu(leg(kiste((0,0,0),(.5,21.4,13.4),'tor',eigen=1),(TX+.5,CY+.3,10.9),0,5,3),g,'E'); B.dazu(leg(bresche((0,0,0),(1,0,0),4.6,31),(TX+.95,CY+3.,9.)),g,'E'); B.dazu(schutt(F+3.4,CY-4.,6.6,4.2,11,z=.4),n='E'); B.dazu(schutt(F+2.,CY+6.,4.6,2.4,12,z=.4),n='E')
    B.dazu(bresche((F+.7,CY-7.5,HOCH+1.),(1,0,0),1.7,3),g,'D'); B.dazu(schutt(F+4.4,a0-2.6,2.8,1.1,7),n='D'); B.dazu(bresche((9.,a0-.05,10.6),(0,-1,0),3.2,10),g,'DE'); B.dazu(schutt(11.5,a0-2.,2.6,1.4,17),n='DE'); B.dazu(bresche((5.,33.,21.75),(0,0,1),5.2,26),g,'E'); B.dazu(bresche((-10.,40.,21.75),(0,0,1),3.6,27),g,'E')
