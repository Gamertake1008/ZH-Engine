"""JBBWERK Panzerwerk: Montagehalle mit Sheddach und Torpfeilern (Durchfahrt nach +x), offenes Montagefeld mit Laufkran auf Hochschienen,
Schmelzhaus mit Dachluefern, Filterhaus und Schornstein, Reparaturplatz rechts neben der Ausfahrt. Tor: bau_werktor.py."""
from bau_teile import *
from bau_nach import rad
import bau_werktor as T_
from bau_werktor import CY,WEIT,FRONT,HOCH,TASCHE,TX
Y0,Y1=CY-WEIT,CY+WEIT; HX0,HX1=-28.,22.6; ZD=20.4; KY0,KY1=-36.4,-9.4; KZ=18.4; REP=(38.,-24.)
GRUND=(150,150,140)
def laufrad(r=1.6,b=1.1): return leg(rad(0,0,0,r,b))
def rumpf(raeder=(1,1,1,1,1,1),kacheln=9):
    """Rohbau des Kampfpanzers JBVPANZ (gleiche Masse: 32 lang, 19,4 breit, 7 hoch), Boden der Ketten in z=0, Bug +x: grundierte Wanne, Laufraeder, erste Wabenkacheln, keine Ketten"""
    k=dict(farbe=GRUND,bolzen=0,platte=(5.,3.2)); O=zug([(-14.6,3.3),(-13.4,1.5),(10.4,1.5),(14.2,3.3),(15.,4.35),(14.4,4.9),(8.,6.2),(-14.6,6.2)],-5.3,5.3,'stahl',**k)
    U=[(-15.,-8.5),(-14.5,-9.),(7.5,-9.),(8.,-8.5),(8.,8.5),(7.5,9.),(-14.5,9.),(-15.,8.5)]; O+=koerper([(U,5.5),(U,6.05),([(x*.975,y*.955) for x,y in U],6.5)],'stahl','stahl',unten='tief',**k)
    O+=koerper([([(-14.4,-5.8),(-13.9,-6.3),(-7.7,-6.3),(-7.2,-5.8),(-7.2,5.8),(-7.7,6.3),(-13.9,6.3),(-14.4,5.8)],6.4),([(-14.4,-5.8),(-13.9,-6.3),(-7.7,-6.3),(-7.2,-5.8),(-7.2,5.8),(-7.7,6.3),(-13.9,6.3),(-14.4,5.8)],6.95)],'stahl','stahl',**k)
    for y in(-2.,2.): O+=koerper([(eck(1.55,6,30,-12.6,y),6.9),(eck(1.5,6,30,-12.6,y),7.35)],'glattstahl','glattstahl',farbe='gruen')+scheibe((-12.6,y,7.38),(0,0,1),1.2,'gitter',12)
    for y in(-4.75,4.75): O+=kiste((-9.1,y,7.05),(3.,2.5,.22),'lamelle',seiten='xXyYZ',farbe='dunkel')
    O+=drehk((-.6,0,6.4),(0,0,1),[(0,5.05),(.45,5.05),(.45,4.4)],'metall',22,glatt=False)+scheibe((-.6,0,6.56),(0,0,1),4.4,'schwarz',22)+sechseckluke(8.,0,6.1,1.1,'gruen')
    # Wabenkacheln auf der Bugplatte, noch nicht vollzaehlig
    n=A_((.21,0,.978)); m=A_((11.07,0,5.68)); e=A_((.978,0,-.21)); r=1.12; z=0
    for j in range(4):
        for i in range(-3,4):
            u=(i+(.5 if j%2 else 0))*2.04; t=(1.5-j)*1.77
            if abs(u)>4.3 or (j>=2 and abs(u)<1.6): continue
            z+=1
            if z>kacheln: continue
            O+=leg(koerper([(eck(r,6,0),0),(eck(r*.94,6,0),.34)],'glattstahl','glattstahl',farbe='gruen'),m+e*t+A_((0,u,0)),0,12.1)
    for v in(-1,1):
        O+=zug([(7.6,5.55),(12.6,5.5),(14.9,4.6),(15.,4.75),(12.7,5.75),(7.6,5.95)],min(v*5.2,v*9.),max(v*5.2,v*9.),'stahl',**k)
        for i,g in enumerate(raeder): x=(9.,5.35,1.7,-1.95,-5.6,-9.25)[i]; O+=leg(rad(0,0,0,1.75,2.4),(x,v*7.25,1.95)) if g or v>0 else drehk((x,v*5.2,1.95),(0,v,0),[(0,.55),(2.2,.55)],'metall',8)+scheibe((x,v*7.4,1.95),(0,v,0),.55,'metall',8)
        O+=leg(rad(0,0,0,1.7,2.2),(12.3,v*7.25,3.25))+drehk((-12.7,v*6.2,3.35),(0,v,0),[(0,1.9),(.5,1.9),(.5,.9),(1.6,.9),(1.6,1.9),(2.1,1.9)],'metall',12,glatt=False)+scheibe((-12.7,v*8.3,3.35),(0,v,0),1.9,'felge',12)
        O+=[s for i in range(3) for s in drehk((-7.+6.8*i,v*6.3,4.75),(0,v,0),[(0,.45),(1.6,.45)],'metall',8)]
        for i in range(4): x=11.6-4.35*i-2.1; O+=kiste((x,v*9.05,4.35),(4.1,.24,2.7),'stahl',seiten='xXyYzZ',farbe='gruen' if i%2 else GRUND,bolzen=0) if (v>0 or i in(2,3)) else kiste((x,v*9.05,5.5),(.4,.2,.8),'metall')
    return O
def turmteil():
    """Pfeilturm des JBVPANZ im Rohbau (Drehachse in 0, Drehkranz in z=0, vorn +x), noch ohne Rohr"""
    P=lambda q,v,h:[(h+.6,-4.6*q),(h+2.6,-7.1*q),(1.6,-7.7*q),(v+.6,-2.5*q),(v+.6,2.5*q),(1.6,7.7*q),(h+2.6,7.1*q),(h+.6,4.6*q)]; k=dict(farbe='gruen',bolzen=0,platte=(4.6,3.)); A,B_,C,D=P(.8,6.9,-7.2),P(1.,9.,-8.2),P(1.,9.,-8.2),P(.8,5.4,-7.7)
    O=koerper([(A,.35),(B_,1.3),(C,1.5),(D,3.2)],'stahl','stahl',unten='tief',**k)+drehk((0,0,-.4),(0,0,1),[(0,4.2),(.8,4.2)],'metall',20)+scheibe((0,0,-.4),(0,0,-1),4.2,'tief',20)
    # Pfeilflaechen: zwei Reihen Reaktivkaesten, links noch unvollstaendig
    for v in(-1,1):
        a,b,c,d=(A_((*q,z)) for q,z in((C[5 if v>0 else 2],1.5),(C[4 if v>0 else 3],1.5),(D[4 if v>0 else 3],3.2),(D[5 if v>0 else 2],3.2))); n=np.cross(b-a,d-a); n/=np.linalg.norm(n); n=n if n[2]>0 else -n; e=(b-a)/np.linalg.norm(b-a); f=np.cross(n,e); R=np.stack([e,f,n],1)
        for i in range(4):
            for j in range(2):
                if v>0 and i+j*2>3: continue
                u,t=(i+.5)/4*.88+.05,(j+.5)/2*.88+.06; p=(a*(1-u)+b*u)*(1-t)+(d*(1-u)+c*u)*t; w0=np.linalg.norm((b-a)*(1-t)+(c-d)*t)*.205; h0=np.linalg.norm(d-a)*.38; O+=leg(kiste((0,0,.2),(w0,h0,.42),'glattstahl',seiten='xXyYZ',farbe='hell'),p,R=R)
        O+=kiste((-4.,v*3.1,3.28),(4.,3.2,.16),'team',seiten='xXyYZ')+rohrzug([(-1.8,v*5.4,2.9),(-1.8,v*5.4,3.7),(-.8,v*5.4,3.7),(-.8,v*5.4,2.9)],.14,'metall',4)
    O+=kiste((7.2,0,1.9),(4.6,2.8,2.2),'glattstahl',farbe=GRUND)+drehk((9.4,0,1.75),(1,0,0),[(0,1.),(.6,1.),(.6,.62)],'metall',12,glatt=False)+scheibe((10.,0,1.75),(1,0,0),.62,'schwarz',12)
    return O+koerper([(eck(2.3,6,30,-1.2,-2.9),3.15),(eck(2.2,6,30,-1.2,-2.9),3.8)],'stahl','stahl',**k)+scheibe((-1.2,-2.9,3.84),(0,0,1),1.35,'schwarz',14)+sechseckluke(-.6,2.9,3.2,1.3,'hell')+kiste((2.8,2.9,3.9),(1.6,1.3,1.4),'glattstahl',farbe=GRUND)
def kanone_():
    """Rohr des JBVPANZ, liegt noch auf Boecken; Laenge 15,8 ab x=0"""
    return drehk((0,0,0),(1,0,0),[(0,.52),(2.8,.52),(2.92,.66),(6.8,.62),(6.95,.80),(8.6,.80),(8.9,.46),(14.7,.40),(14.75,.54),(15.8,.54)],'glattstahl',10,glatt=False,farbe='gruen')+scheibe((15.8,0,0),(1,0,0),.36,'schwarz',8)+scheibe((0,0,0),(-1,0,0),.5,'metall',8)+drehk((7.6,0,0),(1,0,0),[(0,.87),(.25,.87)],'bronze',12)
def flaschen(n=3):
    """Gasflaschenkarren"""
    O=kiste((0,0,.5),(1.8,2.6,.2),'metall')
    for i in range(n): O+=drehk((0,(i-(n-1)/2)*.85,.6),(0,0,1),[(0,.38),(2.9,.38),(3.25,.16),(3.6,.16)],'glattstahl',8,farbe=('blau','rot','weiss')[i%3])
    return O+stab((-.8,-1.2,.5),(-.8,-1.2,3.),.1,'metall')+stab((-.8,1.2,.5),(-.8,1.2,3.),.1,'metall')+stab((-.8,-1.2,3.),(-.8,1.2,3.),.1,'metall')
def bau():
    B=Bau('JBBWERK'); r=np.random.default_rng(12); y0,y1=Y0,Y1; yi0,yi1=y0-1.2,y1+1.2      # yi: Nischen fuer Regale, die Durchfahrt bleibt 24 breit
    U=[(-51.4,-36),(-42,-45.4),(30,-45.4),(51.4,-34),(51.4,38),(43,45.4),(-40,45.4),(-51.4,34)]
    rx,ry=REP; wr=[('linie',rx-4.2,ry-4.2,rx+4.2,ry+4.2,2.1,'weiss')]+[m for v in(-1,1) for m in(('kreis',rx+v*5.4,ry+v*5.4,2.1,1.7,'weiss'),('linie',rx+v*5.6,ry+v*5.6,rx+v*9.,ry+v*9.,1.9,(92,91,88)))]
    B.dazu(platte(U,.35,oben='hexbeton',r=5.4,marken=[('linie',-27,-39.6,24,-39.6,.4,'gelb',2.),('fleck',4,-30,4,.5),('fleck',-20,-22,4,.4),('spur',[(52,ry-3),(30,ry-3)],7.,.5),('fleck',-40,-40,5,.4),('spur',[(50,40),(20,41),(-20,41)],4.,.35)]))
    B.dazu(kiste((-3.,-22.9,.42),(49.,24.4,.2),'estrich',seiten='xXyYZ',platte=(8.,8.),marken=[('schraeg',-25.5,-34.9,20.5,-33.7,2.2,'gelb'),('schraeg',-25.5,-12.1,20.5,-10.9,2.2,'gelb'),('fleck',9,-24,5,.55),('fleck',-14,-26,4,.5),('sechseck',-17.,-22.9,8.4,.4,'weiss',0)]))
    # Fahrbahn der Ausfahrt und Hallenboden
    B.dazu(kiste((38.9,CY,.4),(25.,2*WEIT+3.,.24),'asphalt',seiten='xXyYZ',marken=[('spur',[(26,CY-6),(52,CY-6)],4.6,.8),('spur',[(26,CY+6),(52,CY+6)],4.6,.8),('linie',27,Y0+.6,51,Y0+.6,.5,'gelb'),('linie',27,Y1-.6,51,Y1-.6,.5,'gelb'),('pfeil',32,CY,14,6,'weiss'),('schraeg',26.8,Y0+1.4,29.2,Y1-1.4,2.6,'gelb')]))
    B.dazu(flaeche([(HX0+1,yi0),(HX1,yi0),(HX1,y0),(FRONT,y0),(FRONT,y1),(HX1,y1),(HX1,yi1),(HX0+1,yi1)],.5,'asphalt',farbe=(104,103,98),marken=[('linie',-13,y0+1.4,23,y0+1.4,.4,'gelb'),('linie',-13,y1-1.4,23,y1-1.4,.4,'gelb'),('spur',[(-12,CY-6),(27,CY-6)],4.6,.6),('spur',[(-12,CY+6),(27,CY+6)],4.6,.6),('sechseck',4,CY,7.,.5,'weiss',0),('fleck',8,CY+3,4,.5),('fleck',-6,CY-3,3.4,.5),('linie',-14,y0+1,-14,y1-1,.5,'gelb')]))
    for x in TX: B.dazu(kiste((x,CY,.53),(.34,2*(WEIT+TASCHE)-1,.12),'metall',seiten='xXZ'))
    # ================= Halle
    V=lambda P,aus,stil='beton',g='halle',**k:B.dazu([Stueck([[P[0],P[3]],[P[1],P[2]]],stil,aus,uv='eben',**k)],g); a0,a1=y0-1.6,y1+1.6
    for y,n in((a0,-1),(a1,1)):
        V([(HX0,y,.3),(HX1,y,.3),(HX1,y,6.2),(HX0,y,6.2)],(0,n,0),tafel=(5.4,2.9)); V([(HX0,y,6.2),(HX1,y,6.2),(HX1,y,ZD),(HX0,y,ZD)],(0,n,0),'well'); B.dazu(kiste(((HX0+HX1)/2,y+n*.12,6.3),(HX1-HX0,.5,.5),'bronze',seiten='yYZ'),'halle')
        for i in range(6): x=HX0+.7+i*(HX1-HX0-1.4)/5; B.dazu(kiste((x,y+n*.45,ZD/2+.1),(1.1,.9,ZD-.4),'stahl',seiten='xXyY',farbe='gruen',bolzen=0,platte=(3.,5.)),'halle'); B.dazu(kiste((x,y+n*.7,1.),(1.9,1.4,1.4),'beton',seiten='xXyYZ',glatt_=1),'halle')
        for i in range(5): x=HX0+.7+(i+.5)*(HX1-HX0-1.4)/5; B.dazu(kiste((x,y+n*.1,16.4),(7.4,.34,3.2),'fenster',seiten='yYzZ',n=3),'halle'); 
        B.dazu(kiste(((HX0+HX1)/2,y+n*.3,ZD-.1),(HX1-HX0,1.,.9),'stahl',farbe='gruen',bolzen=0),'halle')
    IN=dict(farbe=(116,120,112),tafel=(6.,5.),dichte=.7); xb=HX0+1.2;
    for y,n in((yi0,1),(yi1,-1)): V([(xb,y,.3),(HX1,y,.3),(HX1,y,ZD),(xb,y,ZD)],(0,n,0),**IN); [B.dazu(kiste((x,y+n*.02,10.),(1.,.5,20.),'glattstahl',seiten='xXyY',farbe='gruen'),'halle') for x in(-24.,-14.6,-4.6,5.4,15.4)]
    V([(xb,yi0,.3),(xb,yi1,.3),(xb,yi1,ZD),(xb,yi0,ZD)],(1,0,0),**IN); V([(HX0,a0,.3),(HX0,a1,.3),(HX0,a1,ZD),(HX0,a0,ZD)],(-1,0,0),'well')
    B.dazu(flaeche([(xb,yi0),(HX1,yi0),(HX1,yi1),(xb,yi1)],ZD-.1,'tief',(0,0,-1),farbe=(66,68,62),dichte=.4),n='HD')
    for v in(-1,1):
        w_=CY+v*(WEIT+1.2)
        for x in(-9.5,.5,10.5,19.5): B.dazu(kiste((x,w_-v*.24,15.2),(5.,.36,.55),'lampe',farbe=(250,232,190)),'halle'); B.dazu(kiste((x,w_-v*.2,15.6),(5.4,.42,.3),'glattstahl',farbe='dunkel'),'halle')
        B.dazu(kiste((4.,w_-v*.14,2.8),(36,.22,1.1),'warn',seiten='yYZz',breit=2.4),'halle'); [B.dazu(rohrzug([(-13,w_-v*.4,z),(22.,w_-v*.4,z)],.2,'rohr',6,farbe=f),'halle') for z,f in((12.4,'rot'),(11.8,'blau'))]
        for x0 in((-9.,1.,11.) if v>0 else (-9.6,.4)):
            for z in(4.2,6.6,9.): B.dazu(kiste((x0,w_-v*.62,z),(6.2,1.05,.16),'metall'),'halle')
            for q in(-3.1,3.1): B.dazu(kiste((x0+q,w_-v*1.08,5.4),(.16,.16,10.),'glattstahl',farbe='gruen'),'halle')
            for z in(4.2,6.6,9.):
                xx=x0-2.9
                while xx<x0+2.: b=r.uniform(.8,1.7); hh=r.uniform(.7,1.6); B.dazu(kiste((xx+b/2,w_-v*.62,z+.08+hh/2),(b-.12,.8,hh),('munkiste','kistenholz','glattstahl')[int(r.integers(3))]),'halle'); xx+=b
    B.dazu(kiste((-14.4,CY,ZD-1.6),(1.2,2*WEIT-1,1.8),'stahl',farbe='gelb',bolzen=0),'halle',n='HD'); [B.dazu(leg(kanone_(),(x,CY-8.,3.4),90)) for x in(-22.4,-19.6)]; [B.dazu(kiste((-21.,CY+y,1.65),(5.2,1.,2.4),'warn')) for y in(-5.6,4.)]
    B.dazu(leg(tor((0,0,0),(0,-1),12.,11.),(-4.4,a0-.1,.35)),'halle')      # Rolltor zum Montagefeld
    # Torpfeiler mit Taschen, Sturz
    F=FRONT; x0_=HX1-.01; ZP=24.2
    for v in(-1,1):
        ya,yb=CY+v*WEIT,CY+v*(WEIT+TASCHE+1.2); g='pfeil%d'%(v>0)
        lo,hi=min(ya,yb),max(ya,yb); q=lambda P,aus,**k:V(P,aus,g=g,**k)
        q([(F,lo,.3),(F,hi,.3),(F,hi,ZP),(F,lo,ZP)],(1,0,0),tafel=(4.15,4.)); q([(x0_,yb,.3),(F,yb,.3),(F,yb,ZP),(x0_,yb,ZP)],(0,v,0),tafel=(4.,4.)); q([(x0_,lo,.3),(x0_,hi,.3),(x0_,hi,ZP),(x0_,lo,ZP)],(-1,0,0),tafel=(4.15,4.))
        q([(F-1.1,ya,.3),(F,ya,.3),(F,ya,HOCH),(F-1.1,ya,HOCH)],(0,-v,0),glatt_=1); q([(x0_,ya,.3),(x0_+.5,ya,.3),(x0_+.5,ya,ZD),(x0_,ya,ZD)],(0,-v,0),glatt_=1)
        ye=CY+v*(WEIT+TASCHE+.4); D=dict(farbe=(70,70,66),dichte=.4)
        q([(F-1.1,lo,.3),(F-1.1,hi,.3),(F-1.1,hi,ZD),(F-1.1,lo,ZD)],(-1,0,0),stil='betond',**D); q([(x0_+.5,lo,.3),(x0_+.5,hi,.3),(x0_+.5,hi,ZD),(x0_+.5,lo,ZD)],(1,0,0),stil='betond',**D); q([(x0_,ye,.3),(F,ye,.3),(F,ye,ZD),(x0_,ye,ZD)],(0,-v,0),stil='schwarz')
        ym=(ya+yb)/2; B.dazu(koerper([([(x0_-.4,lo-.35),(F+.45,lo-.35),(F+.45,hi+.35),(x0_-.4,hi+.35)],ZP),([(x0_-.4,lo-.35),(F+.45,lo-.35),(F+.45,hi+.35),(x0_-.4,hi+.35)],ZP+1.)],'stahl','dach',unten='tief',farbe='gruen',bolzen=0),g); B.dazu(kiste((24.6,ym,ZP+1.14),(3.4,6.6,.3),'team',seiten='xXyYZ'),g)
        B.dazu(kiste((F+.18,ym,14.6),(.36,5.8,7.6),'stahl',farbe='hell',bolzen=1,platte=(2.9,3.8)),g); B.dazu(kiste((F+.42,ym,14.6),(.16,4.8,6.6),'team',seiten='XyYzZ'),g); B.dazu(kiste((F+.1,ym,19.2),(.24,8.2,.6),'bronze',seiten='XyYzZ'),g); B.dazu(kiste((F+.12,ya+v*.55,5.6),(.26,1.,10.4),'warn',seiten='XyYZ'),g)
        B.dazu(zug([(F,.3),(F+3.2,.3),(F+3.2,2.),(F,8.6)],ym-1.1+v*1.9,ym+1.1+v*1.9,'beton',offen=(0,3),tafel=(4.,4.)),g); B.dazu(leg(kiste((0,0,0),(1.3,2.,.7),'glattstahl',stile={'z':'lampe'},farbe='dunkel'),(F+1.2,ym,22.4),y=20),g); B.dazu(kiste((F+.45,ym,22.6),(.9,.5,.5),'metall'),g); B.dazu(tuer((F+.02,ym-v*1.0,.35),(1,0),3.,6.,dach=False),g) if v>0 else None
    V([(F,y0,HOCH),(F,y1,HOCH),(F,y1,23.),(F,y0,23.)],(1,0,0),g='sturz_',glatt_=1); V([(F-1.1,y0,HOCH),(F,y0,HOCH),(F,y1,HOCH),(F-1.1,y1,HOCH)],(0,0,-1),g='sturz_',glatt_=1); V([(F-1.1,y0,HOCH),(F-1.1,y1,HOCH),(F-1.1,y1,ZD),(F-1.1,y0,ZD)],(-1,0,0),g='sturz_',glatt_=1); V([(HX1,y0,ZD),(F-1.1,y0,ZD),(F-1.1,y1,ZD),(HX1,y1,ZD)],(0,0,-1),'tief',g='sturz_')
    B.dazu(kiste((24.6,CY,22.9),(4.2,2*WEIT+.1,.5),'beton',stile={'Z':'dach'},seiten='xXZ'),'sturz_'); B.dazu(kiste((F+.28,CY,20.3),(.6,2*WEIT-.4,3.6),'stahl',farbe='hell',platte=(4.8,3.6)),'sturz_'); B.dazu(kiste((F+.66,CY,20.5),(.18,14.6,2.5),'team',seiten='XyYzZ'),'sturz_'); B.dazu(kiste((F+.34,CY,HOCH+.42),(.72,2*WEIT,.6),'warn',seiten='XzZ',breit=2.4),'sturz_')
    for v in(-1,1): B.dazu(kiste((F+.72,CY+v*9.3,20.4),(.2,2.9,2.9),'tafel',seiten='XyYzZ'),'sturz_')
    B.dazu(gelaender([(F-.6,y0+.6,23.1),(F-.6,y1-.6,23.1)],2.3),'sturz_')
    # Sheddach: fuenf Zaehne, Glas nach vorn
    n=5; w_=(HX1-HX0)/n; hz=5.6; H_=[]
    for i in range(n):
        g='shed%d'%i; xa=HX0+i*w_; xe=xa+w_; xk=xe-1.5; zo=ZD+hz; A=B.dazu
        A(blatt([[(xa,a0-.5,ZD+.2),(xa,a1+.5,ZD+.2)],[(xk,a0-.5,zo),(xk,a1+.5,zo)]],'well',.35,'tief',farbe=(126,136,142)),g)
        A(blatt([[(xe-.15,a0,ZD+.5),(xe-.15,a1,ZD+.5)],[(xk+.1,a0,zo-.2),(xk+.1,a1,zo-.2)]],'glas',.3,'glas',n=(9,2) if 0 else (2,9),rahmen=.2,farbe='gruen'),g)
        for y,v in((a0,-1),(a1,1)): A([Stueck([[(xa,y,ZD+.1),(xa,y,ZD+.3)],[(xk,y,ZD+.1),(xk,y,zo-.1)]],'well',(0,v,0),uv='eben')],g); A([Stueck([[(xk,y,ZD+.1),(xk,y,zo-.1)],[(xe-.15,y,ZD+.1),(xe-.15,y,ZD+.3)]],'well',(0,v,0),uv='eben')],g)
        A(kiste((xk,CY,zo+.1),(1.,a1-a0+1.6,.6),'stahl',farbe='gruen',bolzen=0),g); A(kiste((xe-.5,CY,ZD+.35),(1.2,a1-a0+.8,.5),'glattstahl',farbe='dunkel'),g)
        q=math.degrees(math.atan2(hz-.2,xk-xa)); m_=((xa+xk)/2,ZD+.2+(hz-.2)/2)
        for y,b in(((CY,9.),) if i%2 else ((CY-7.8,6.4),(CY+7.8,6.4))): A(leg(kiste((0,0,.34),(7.4,b,.22),'team',seiten='xXyYZ'),(m_[0],y,m_[1]),y=-q),g)
        for y in((CY-9.,CY+9.) if i%2 else (CY,)): A(leg(lueftungshaube(.95,2.2),(m_[0]+1,y,m_[1]+.6)),g)
        A(leg(leiter((0,0,0),8.6,(-1,0),1.1,korb=False),(xa+.4,a1-1.4,ZD+.5),0,90-q),g)
    # ================= Montagefeld mit Laufkran
    X_=(-26.,-10.4,5.2,20.8)
    for y in(KY0,KY1):
        for x in X_: B.dazu(stuetze(x,y,.35,KZ-1.95,1.25),'schiene%d'%(y>-20)); B.dazu(kiste((x,y,.9),(2.9,2.9,1.1),'beton',seiten='xXyYZ',glatt_=1)); B.dazu(kiste((x,y,3.),(1.7,1.7,2.4),'warn',seiten='xXyY',breit=1.6),'schiene%d'%(y>-20))
        for xa,xb in zip(X_,X_[1:]):
            for v in(-1,1): xs=xa if v>0 else xb; B.dazu(stab((xs,y,KZ-6.4),(xs+v*4.4,y,KZ-1.9),.26,'glattstahl',farbe='gruen'),'schiene%d'%(y>-20))
        B.dazu(itraeger((-28.,y,KZ-.95),(22.8,y,KZ-.95),1.9,1.3,farbe='gruen'),'schiene%d'%(y>-20)); B.dazu(kiste((-2.6,y,KZ+.17),(50.4,.42,.34),'metall',seiten='xXyYZ'),'schiene%d'%(y>-20)); [B.dazu(kiste((x,y,KZ+.7),(.7,1.4,1.4),'warn'),'schiene%d'%(y>-20)) for x in(-27.6,22.4)]
    B.dazu(kiste((-2.6,KY0-.72,KZ-.95),(46.,.16,1.3),'team',seiten='xXyzZ'),'schiene0')
    for y in(KY0,): B.dazu(steg((-27.4,y-2.1,KZ-2.2),(21.8,y-2.1,KZ-2.2),1.9,(1,0)),'schiene0'); B.dazu(leiter((-27.6,y-2.1,.35),KZ-2.,(-1,0)),'schiene0'); [B.dazu(stab((x,y-.5,KZ-4.2),(x,y-2.9,KZ-2.6),.15,'glattstahl',farbe='gruen'),'schiene0') for x in X_]
    KX=-17.; ym=(KY0+KY1)/2; ZB=KZ+.34; KB=[]
    for y in(KY0,KY1): KB+=kiste((KX,y,ZB+.95),(9.6,1.5,1.3),'stahl',farbe='gelb',bolzen=0)+[s for x in(-3.6,3.6) for s in drehk((KX+x,y-.45,ZB+.72),(0,1,0),[(0,.72),(.9,.72)],'metall',12)+scheibe((KX+x,y+.45,ZB+.72),(0,1,0),.72,'metall',12)+scheibe((KX+x,y-.45,ZB+.72),(0,-1,0),.72,'metall',12)]+[s for v in(-1,1) for s in kiste((KX+v*4.95,y,ZB+.95),(.3,1.5,1.1),'warn')]
    for v in(-1,1): KB+=kiste((KX+v*2.7,ym,ZB+2.1),(1.2,KY1-KY0+1.8,1.9),'stahl',farbe='gelb',platte=(5.,1.9),bolzen=0)+kiste((KX+v*2.7,ym,ZB+3.15),(.4,KY1-KY0-1.,.25),'metall')+kiste((KX+v*3.36,ym,ZB+2.15),(.16,15.,1.2),'team',seiten='xXyYzZ')
    KB+=kiste((KX+4.5,ym,ZB+1.6),(1.7,KY1-KY0-2.,.16),'gitter')+gelaender([(KX+5.3,KY0+1.2,ZB+1.7),(KX+5.3,KY1-1.2,ZB+1.7)],2.2,teil=4.)+kiste((KX-4.2,KY0+4.,ZB-1.5),(2.8,3.4,3.6),'glas',stile={'Z':'stahl','z':'stahl','x':'stahl'},n=(2,1),rahmen=.18,farbe='gelb')+kiste((KX-4.2,KY0+4.,ZB+.5),(3.2,3.8,.4),'glattstahl',farbe='gelb')+kiste((KX-3.8,KY0+4.,ZB+1.2),(1.2,2.,1.2),'glattstahl',farbe='gelb')+kiste((KX-3.9,KY1-4.,ZB+1.9),(1.8,3.,1.8),'lamelle',lokal=1)
    B.dazu(KB,n='HD',kn='KRAN'); B.knochen['KRAN']=((KX,ym,ZB),None)
    KY=-22.9; ZK=ZB+3.3; KA=kiste((KX,KY,ZK+.45),(7.2,5.2,.7),'stahl',farbe='hell',bolzen=0)+drehk((KX-1.4,KY-2.1,ZK+1.9),(0,1,0),[(0,1.2),(.2,1.2),(.2,.85),(3.6,.85),(3.6,1.2),(3.8,1.2)],'metall',14)+scheibe((KX-1.4,KY-2.1,ZK+1.9),(0,-1,0),1.2,'metall',14)+scheibe((KX-1.4,KY+1.7,ZK+1.9),(0,1,0),1.2,'metall',14)+kiste((KX+1.9,KY,ZK+1.6),(2.2,3.6,1.6),'glattstahl',farbe='gruen')+kiste((KX+1.9,KY,ZK+2.5),(1.8,3.,.2),'team',seiten='xXyYZ')+[s for a in(-1,1) for b in(-1,1) for s in kiste((KX+a*2.7,KY+b*2.,ZK+.05),(.7,1.,.5),'metall')]
    B.dazu(KA,n='HD',kn='KATZE'); B.knochen['KATZE']=((KX,KY,ZK),'KRAN')
    hub0=17.2; lz=ZK-hub0+.1; QS=[(KX+a*.7,KY+b*.8) for a in(-1,1) for b in(-1,1)]; B.dazu([s for x,y in QS for s in stab((x,y,hub0),(x,y,hub0+lz),.12,'kabel',4)],n='HD',kn='SEIL'); B.knochen['SEIL']=((KX,KY,hub0),'KATZE')
    B.dazu([s for x,y in QS for s in stab((x,y,hub0),(x,y,ZK+.1),.125,'kabel',4)],n='HD',kn='KATZE')
    TU=turmteil(); zt=10.; zbock=5.2; WX,WZ=8.2,.95; zsitz=WZ+6.45      # Turm: haengend, auf dem Bock, auf der Wanne
    B.dazu(kiste((KX,KY,hub0-.35),(2.2,2.4,1.),'stahl',farbe='gelb',bolzen=0)+drehk((KX,KY,hub0-1.3),(0,0,1),[(0,.4),(.5,.4)],'metall',8),n='HD',kn='SEIL')
    HA=kiste((KX,KY,hub0-1.5),(1.1,8.4,.7),'stahl',farbe='gelb',bolzen=0)+[s for v in(-1,1) for s in kiste((KX,KY+v*3.9,hub0-1.5),(1.3,.4,.9),'warn')]+[s for a in(-1,1) for b in(-1,1) for s in stab((KX,KY+a*3.9,hub0-1.7),(KX+b*5.4,KY+(a*3.4 if b>0 else a*2.6)-.8,zt+3.4),.10,'kabel',4)]; TH=leg(TU,(KX,KY,zt),90)
    B.dazu(HA+TH,n='HD',kn='HUB'); B.knochen['HUB']=((KX,KY,hub0),'KATZE')
    # Wanne auf Boecken, Turmbock
    B.dazu(leg(rumpf(raeder=(1,0,1,1,1,1)),(WX,KY,WZ)),'wanne'); [B.dazu(kiste((WX+x,KY,1.45),(1.6,8.4,1.95),'warn',breit=1.8),'wanne') for x in(-11.,8.)]
    for a in range(6): w1=math.radians(60*a+30); B.dazu(stab((KX+5.*math.cos(w1),KY+5.*math.sin(w1),.5),(KX+4.*math.cos(w1),KY+4.*math.sin(w1),4.6),.3,'glattstahl',farbe='gelb')); w2=w1+math.pi/3; B.dazu(stab((KX+4.5*math.cos(w1),KY+4.5*math.sin(w1),2.4),(KX+4.5*math.cos(w2),KY+4.5*math.sin(w2),2.4),.16,'glattstahl',farbe='gelb'))
    B.dazu(drehk((KX,KY,4.45),(0,0,1),[(0,4.3),(.35,4.3),(.35,3.4),(0,3.4)],'glattstahl',20,glatt=False,farbe='gelb'))
    # Teilelager vor der Kranbahn: Rohr auf Boecken, Bleche, Laufraeder, aufgerollte Kette, Gasflaschen
    B.dazu(leg(kanone_(),(-3.4,-40.6,2.5))); [B.dazu(kiste((x,-40.6,1.15),(.8,2.4,1.6),'warn',breit=1.4)) for x in(-1.,8.4)]
    B.dazu([s for i in range(6) for s in kiste((-13.4+r.uniform(-.2,.2),-40.8+r.uniform(-.2,.2),.55+i*.42),(6.6,3.8,.34),'glattstahl',farbe=(120,122,116) if i%2 else (104,108,104))])
    for i in range(4): B.dazu(leg(rad(0,0,0,1.75,1.15),(-23.6+i*1.3,-40.8,2.2),90))
    B.dazu(kiste((-21.6,-40.8,.55),(6.6,3.8,.36),'metall')); B.dazu(leg(drehk((0,-1.5,0),(0,1,0),[(0,1.7),(3.,1.7)],'gummi',16,farbe=(84,80,72))+scheibe((0,1.5,0),(0,1,0),1.7,'felge',16)+scheibe((0,-1.5,0),(0,-1,0),1.7,'felge',16),(17.4,-41.,2.05),20)); B.dazu(leg(flaschen(),(-7.8,-40.6,.4),-90)); B.dazu(leg(flaschen(),(24.6,-29.6,.4),-80))
    for x,d in((-7.6,0),(-3.6,0)): B.dazu(leg(kiste((0,0,1.9),(3.4,1.5,3.),'tuerblatt',farbe='blau')+kiste((0,0,3.5),(3.6,1.7,.2),'metall'),(x,-10.6,.35),d))
    B.dazu(leg(kiste((0,0,1.5),(6.,2.2,.3),'holz')+[s for a in(-2.6,2.6) for b in(-.8,.8) for s in stab((a,b,.1),(a,b,1.5),.16,'metall')]+kiste((-1.5,0,2.),(1.2,.8,.7),'glattstahl',farbe='blau')+kiste((1.4,.2,1.85),(1.6,.9,.4),'metall'),(12.8,-10.8,.4),2)); B.dazu(leg(stapel(3),(-21.4,-10.6,.4),12))
    # ================= Schmelzhaus
    S0=[(-50.,5.),(-46.5,1.5),(-28.2,1.5),(-28.2,29.),(-46.5,29.),(-50.,25.5)]; sk=lambda f:A_([-39.,15.2])+(A_(S0)-(-39.,15.2))*f; ZS=23.; g='schmelz'
    B.dazu(koerper([(S0,.3),(S0,8.2)],'beton',seiten=[0,1,3,4,5],tafel=(5.4,3.9)),g); B.dazu(koerper([(sk(1.015),8.2),(sk(1.015),8.9)],'bronze'),g); B.dazu(koerper([(S0,8.9),(S0,ZS)],'well'),g); B.dazu(koerper([(sk(1.),ZS),(sk(1.05),ZS+.3),(sk(1.05),ZS+1.3),(sk(1.01),ZS+1.5)],['tief','stahl','stahl'],'dach',farbe='gruen',bolzen=0),g); zs=ZS+1.5
    for x,y,b,ri in((-37.2,1.5,12.,(0,-1)),(-37.2,29.,12.,(0,1)),(-50.,15.2,12.,(-1,0))): d=math.degrees(math.atan2(ri[1],ri[0])); B.dazu(leg(kiste((.2,0,0),(.5,b,4.4),'lamelle',seiten='XyYzZ',teil=1.1,farbe='grau',lokal=1),(x,y,17.8),d),g); B.dazu(leg(kiste((.15,0,0),(.4,b,2.6),'fenster',seiten='XyYzZ',n=4),(x,y,12.),d),g)
    B.dazu(tor((-37.2,1.5,.35),(0,-1),9.,8.4),g)
    for i,(x,y) in enumerate(((-40.4,8.4),(-40.4,22.))):
        B.dazu(koerper([(eck(5.6,8,22.5,x,y),zs),(eck(5.1,8,22.5,x,y),zs+1.9)],'stahl','stahl',farbe='gruen',bolzen=0),g); f,d=luefter(4.1,2.7,8); B.dazu(leg(f,(x,y,zs+1.9)),g); kn=f'LUEFTER{i+1:02d}'; B.knochen[kn]=((x,y,zs+1.9+2.7*.55),None); B.dazu(leg(d,(x,y,zs+1.9)),n='HD',kn=kn); B.dazu(leg(d,(x+1.4,y,zs+1.2),20,16),n='E')
    B.dazu(kiste((-31.4,15.2,zs+1.5),(5.2,22.,3.),'lamelle',stile={'Z':'stahl'},farbe='grau',teil=1.),g); B.dazu(kiste((-31.4,15.2,zs+3.12),(4.4,20.4,.26),'team',seiten='xXyYZ'),g); B.dazu(kiste((-46.7,15.2,zs+.14),(3.4,13.,.28),'team',seiten='xXyYZ'),g)
    B.dazu(gelaender([(-49.6,6.,zs),(-49.6,25.,zs),(-46.6,28.4,zs),(-29.,28.4,zs)],2.4),g); B.dazu(leiter((-32.,29.,.35),zs+1.4,(0,1)),g); B.dazu(leg(klima(4.,3.,2.),(-36.,27.,zs),0),g) if 0 else None
    # ================= Filterhaus auf Stelzen, Rohrleitungen, Schornstein
    fx,fy=-41.,-22.; g='filter'
    for x in(-48.6,-41.,-33.4):
        for y in(-31.,-13.): B.dazu(stuetze(x,y,.3,8.4,1.2),g)
    for y in(-31.,-13.): B.dazu(stab((-48.6,y,1.4),(-41.,y,8.),.22,'glattstahl',farbe='gruen'),g); B.dazu(stab((-33.4,y,1.4),(-41.,y,8.),.22,'glattstahl',farbe='gruen'),g)
    B.dazu(kiste((fx,fy,8.9),(17.4,20.4,.9),'stahl',stile={'z':'tief'},farbe='gruen',bolzen=0),g); B.dazu(kiste((fx,fy,14.4),(16.,19.,10.2),'stahl',farbe='hell',platte=(4.,3.4),bolzen=0,seiten='xXyYZ'),g); [B.dazu(kiste((fx,fy+y,14.4),(16.6,.5,10.2),'glattstahl',seiten='xXyY',farbe='gruen'),g) for y in(-9.4,-3.2,3.2,9.4)]
    for y in(-6.3,0.,6.3):
        for v in(-1,1): B.dazu(koerper([([(fx+v*4-3.4,fy+y-2.6),(fx+v*4+3.4,fy+y-2.6),(fx+v*4+3.4,fy+y+2.6),(fx+v*4-3.4,fy+y+2.6)],8.4),([(fx+v*4-.7,fy+y-.7),(fx+v*4+.7,fy+y-.7),(fx+v*4+.7,fy+y+.7),(fx+v*4-.7,fy+y+.7)],3.6)],'glattstahl',farbe='zink'),g); B.dazu(drehk((fx+v*4,fy+y,2.6),(0,0,1),[(0,.7),(1.,.7)],'metall',8,farbe='dunkel'),g)
        B.dazu(kiste((fx+8.2,fy+y,14.2),(.4,4.4,5.6),'filter',seiten='XyYzZ',tasche=1.45),g); B.dazu(kiste((fx,fy+y,19.72),(13.,4.6,.5),'stahl',farbe='gruen',bolzen=0),g); B.dazu(kiste((fx+(1.4 if y else 0),fy+y,20.05),(9.4,3.6,.2),'team',seiten='xXyYZ'),g)
    B.dazu(kiste((fx,-31.6,2.3),(4.4,2.2,3.6),'container',farbe='oliv'),g); B.dazu(gelaender([(fx-7.7,fy-9.2,19.5),(fx+7.7,fy-9.2,19.5),(fx+7.7,fy+9.2,19.5),(fx-7.7,fy+9.2,19.5)],2.3,zu=True,teil=4.4),g); B.dazu(leiter((fx+4.,fy-9.7,.3),20.,(0,-1)),g); B.dazu(steg((fx+9.4,fy-9.6,9.4),(fx+9.4,fy+9.6,9.4),1.8,(0,1)),g)
    B.dazu(rohrzug([(-34.4,2.4,20.4),(-34.4,-6.4,20.4),(-34.4,-8.4,18.),(-34.4,-12.6,18.)],1.55,'rohr',12,bogen=3.,farbe='zink',schelle=3.6),'leit'); B.dazu(rohrzug([(-37.6,-12.6,16.),(-42.,-8.6,16.),(-44.4,-5.6,12.),(-44.4,-3.6,12.)],1.5,'rohr',12,bogen=3.,farbe='zink',schelle=3.6),'leit')
    sx,sy=-44.6,-3.4; 
    B.dazu(koerper([(eck(4.1,8,22.5,sx,sy),.3),(eck(4.1,8,22.5,sx,sy),3.2),(eck(3.5,8,22.5,sx,sy),4.6)],'beton','beton',glatt_=1)); B.dazu(drehk((sx,sy,4.6),(0,0,1),[(0,2.9),(11.8,2.6)],'stahl',16,farbe=(168,166,156),platte=(6.,3.6),bolzen=0)); g='schlot'
    B.dazu(drehk((sx,sy,16.4),(0,0,1),[(0,2.6),(12.4,2.35)],'stahl',16,farbe=(168,166,156),platte=(6.,3.6),bolzen=0),g); B.dazu(drehk((sx,sy,28.8),(0,0,1),[(0,2.42),(3.4,2.36)],'team',16),g); B.dazu(drehk((sx,sy,32.2),(0,0,1),[(0,2.35),(.2,2.7),(1.5,2.7),(1.5,2.0),(-2.,1.9)],'glattstahl',16,glatt=False,farbe='dunkel',keinschatten=1),g); B.dazu(scheibe((sx,sy,31.),(0,0,1),1.95,'schwarz',16),g)
    for z in(16.4,28.6): B.dazu(drehk((sx,sy,z-.3),(0,0,1),[(0,2.75),(.6,2.75)],'metall',16),g)
    pl=eck(4.4,8,22.5,sx,sy); B.dazu(koerper([(pl,25.8),(pl,26.1)],'gitter','gitter',unten='tief',keinschatten=1),g); B.dazu(gelaender([(*p,26.1) for p in pl],2.3,zu=True,teil=3.4),g); B.dazu(leiter((sx-2.75,sy,4.),12.,(-1,0),korb=False)); B.dazu(leiter((sx-2.7,sy,16.6),9.4,(-1,0),korb=False),'schlot'); [B.dazu(kabel((sx+2.3*c,sy+2.3*s,24.6),(sx+x,sy+y,z),.3,.08),n='HD') for c,s,x,y,z in((-.7,-.7,-3.4,-9.8,19.4),(.7,.7,8.,8.,ZS+1.4))]
    # ================= Anbau an der Rueckseite
    g='anbau'; AN=[(-24.,a1),(19.,a1),(19.,41.),(15.5,44.4),(-24.,44.4)]; B.dazu(koerper([(AN,.3),(AN,5.2)],'beton',seiten=[1,2,3,4],tafel=(5.,2.5)),g); B.dazu(koerper([(AN,5.2),(AN,10.2)],'well',seiten=[1,2,3,4]),g); B.dazu(platte(AN,1.,10.2,oben='dach',seite='stahl'),g); za=11.2
    for x in(-17.,-5.,7.): B.dazu(tor((x,44.4,.35),(0,1),8.,6.4),g)
    B.dazu(tuer((19.,33.,.35),(1,0),3.4,6.2),g); B.dazu(kiste((19.1,38.2,7.6),(.3,4.6,2.4),'fenster',seiten='XyYzZ',n=2),g)
    B.dazu(kiste((-12.,37.,za+.14),(16.,9.,.28),'team',seiten='xXyYZ'),g); [B.dazu(leg(klima(5.,3.6,2.4),(x,y,za),d),g) for x,y,d in((3.,33.,0),(3.,39.,0),(12.6,36.,90))]; B.dazu(leg(lueftungshaube(1.1,2.4),(-22.,31.,za)),g); B.dazu(rohrzug([(-21.,40.,za-.2),(-21.,40.,za+1.6),(-21.,29.6,za+1.6)],.6,'rohr',8,farbe='gelb'),g)
    for i in range(2): B.dazu(drehk((-34.+i*6.,37.,.3),(0,0,1),[(0,2.4),(.5,2.4),(.7,2.2),(8.4,2.2),(9.4,1.5),(9.8,.5)],'glattstahl',14,farbe='weiss' if i else 'zink')); B.dazu(kiste((-34.+i*6.,34.7,5.4),(2.6,.2,2.6),'team',seiten='xXyzZ') if 0 else rohrzug([(-34.+i*6.,37.,10.),(-34.+i*6.,37.,11.),(-31.,33.,11.),(-31.,29.6,11.)],.3,'rohr',6,farbe='gelb'))
    B.dazu(leg(container(12.,'gruen'),(-44.,38.6,.35),4)); 
    # ================= Reparaturplatz
    B.dazu(platte(eck(12.,6,0,rx,ry),.34,.3,oben='asphalt',seite='beton',marken=[('sechseck',rx,ry,10.2,.5,'gelb',0),('fleck',rx+2,ry-3,4,.5),('spur',[(rx+13,ry),(rx-6,ry)],7.,.45)]+wr))
    for i in range(6):
        if i in(5,0): continue
        a=math.radians(60*i+30); L_=eck(12.,6,0,rx,ry); p,q=L_[i],L_[(i+1)%6]; m=(p+q)/2*.965+A_((rx,ry))*.035; B.dazu(kiste((*m,.72),(1.2,9.4,.22),'team',z=60*i+30,seiten='xXyYZ'))
    # Schwenkkran, Werkzeugwagen, Schlauchtrommel, Ersatzteile neben dem Platz
    B.dazu(koerper([(eck(1.5,6,0,28.4,-34.),.3),(eck(1.2,6,0,28.4,-34.),1.5)],'beton','beton',glatt_=1)+drehk((28.4,-34.,1.5),(0,0,1),[(0,.62),(9.6,.5)],'glattstahl',10,farbe='gelb')+leg(kiste((3.6,0,0),(9.6,.8,.9),'stahl',farbe='gelb',bolzen=0)+stab((-1.,0,2.2),(7.,0,.5),.14,'metall')+stab((0,0,-.2),(0,0,2.4),.3,'metall')+kiste((6.2,0,-.9),(1.3,1.,.9),'glattstahl',farbe='dunkel')+stab((6.2,0,-1.2),(6.2,0,-4.),.09,'kabel')+kiste((6.2,0,-4.3),(.6,.6,.8),'warn'),(28.4,-34.,11.1),42),'schwenk')
    B.dazu(leg(kiste((0,0,1.5),(3.,1.6,2.2),'tuerblatt',farbe='rot')+kiste((0,0,2.7),(3.2,1.8,.2),'metall')+[s for a in(-1.1,1.1) for b in(-.6,.6) for s in leg(drehk((0,-.15,0),(0,1,0),[(0,.35),(.3,.35)],'gummi',8),(a,b,.36))],(31.4,-12.6,.35),14)); B.dazu(leg(flaschen(2),(25.4,-19.4,.35),0)); B.dazu(leg(stapel(2),(24.6,-37.6,.35),6)); [B.dazu(leg(laufrad(1.7,1.2),(31.4+i*1.3,-38.8,2.1),90)) for i in range(4)]; B.dazu(kiste((33.4,-38.8,.6),(6.4,3.6,.3),'metall')); B.dazu(leg(stapel(4),(41.6,-38.,.35),12))
    # ================= Vorplatz links: Pfoertnerhaus, Fahnen, Sperren
    PX,PY=37.,36.6; P_=[(PX-4.4,PY-3.6),(PX+2.8,PY-3.6),(PX+4.4,PY-2.),(PX+4.4,PY+3.6),(PX-4.4,PY+3.6)]; pk=lambda f:A_([PX,PY])+(A_(P_)-(PX,PY))*f; g='haus'
    B.dazu(koerper([(P_,.3),(P_,3.4)],'beton',tafel=(3.6,3.)),g); B.dazu(koerper([(P_,3.4),(P_,6.2)],'fenster'),g); B.dazu(koerper([(pk(1.),6.2),(pk(1.14),6.4),(pk(1.14),7.3)],['tief','stahl'],'stahl',farbe='gruen',bolzen=0),g); B.dazu(kiste((PX,PY,7.42),(6.4,5.2,.26),'team',seiten='xXyYZ'),g); B.dazu(antenne(PX-3.4,PY+2.6,7.3,6.),g); B.dazu(tuer((PX-1.,PY-3.6,.35),(0,-1),2.8,5.4,dach=False),g)
    for i,y in enumerate((31.,36.6,42.)): fahne(B,i+1,45.2,y,.35,17.,6.6,4.2)
    for x in(31.,38.6): B.dazu(leg(sperre(6.6),(x,29.,.35),0))
    for x in(33.,40.,47.): B.dazu(poller(x,-1.4,2.4))
    lampenmast(B,26.4,41.,18,-60,g=None); lampenmast(B,49.4,-11.,17,-140); lampenmast(B,-29.6,-41.6,18,60); lampenmast(B,27.4,-42.6,17,60); lampenmast(B,-50.,-38.,15,40,1)
    for x in(-10.,0.,10.,19.): B.lampe(x,CY,.6,11.,st=.42)
    B.lampe(32,CY,.6,12); B.lampe(rx,ry,.7,12.); B.lampe(WX,KY,.8,11,st=.4); B.lampe(-37.2,-2.4,.5,7.)
    for v in(-1,1): B.lampe(F+1.6,CY+v*16.,22.,2.4,st=.8)
    # ================= Schaden
    b=lambda p,n,R,s,z,g=None,h=1.:B.dazu((blechloch if g in('filter','schlot') or g in('halle','schmelz') and p[2]>7.5 else bresche)(p,n,R,s,h),g,z); h=lambda x,y,R,H,s,zu,**k:B.dazu(schutt(x,y,R,H,s,**k),n=zu)
    b((F+.55,CY-16.,8.),(1,0,0),2.6,1,'DE','pfeil0'); h(30.4,-5.,3.,1.6,2,'DE'); b((12.,a0-.9,11.6),(0,-1,0),3.,3,'DE','halle'); h(12.,-3.8,2.6,1.4,4,'DE'); b((-50.1,12.,6.),(-1,0,0),2.8,5,'DE','schmelz'); b((fx+2.,fy-9.7,13.),(0,-1,0),3.,6,'DE','filter'); h(fx+3.,-36.,2.8,1.4,7,'DE'); b((-14.,37.,za+.1),(0,0,1),2.6,8,'DE','anbau'); b((-31.4,20.,zs+3.2),(0,0,1),1.8,9,'DE','schmelz'); h(20.,-40.,2.6,1.,10,'DE'); b((sx+1.6,sy-2.,21.),(.6,-.8,0),1.5,11,'DE','schlot')
    zq=lambda i,t:(HX0+i*w_+t*(w_-1.5),ZD+.45+t*(hz-.2))
    x,z=zq(3,.55); B.dazu(leg(blechloch((0,0,0),(0,0,1),2.8,12),(x,CY+5.,z+.2),y=-32),'shed3','D'); x,z=zq(1,.5); B.dazu(leg(blechloch((0,0,0),(0,0,1),2.4,13),(x,CY-9.,z+.2),y=-32),'shed1','D')
    # fast zerstoert: Dach ueber der Mitte eingestuerzt, Kran abgestuerzt, Schornstein auf das Filterhaus gekippt
    for i,(x,y,R,H) in enumerate(((-3.,9.,8.,4.4),(6.,18.,7.,3.6),(-12.,17.,6.,3.4),(14.,7.,5.,2.6))): h(x,y,R,H,20+i,'E',z=.5)
    h(31.,CY+4.,6.4,3.2,30,'E',z=.5); h(33.,-3.6,4.4,2.4,31,'E'); h(-10.,-12.,4.6,2.2,32,'E'); h(-30.,-9.,5.,3.,33,'E'); h(-47.,-9.,4.,2.2,34,'E'); h(-42.,-36.,5.4,2.8,35,'E'); h(24.,31.,4.4,2.4,36,'E'); h(-20.,-40.,3.4,1.6,37,'E'); h(40.,-20.,3.2,1.2,38,'E',z=.6)
    b((-20.,a0-.95,12.),(0,-1,0),4.6,40,'E','halle'); b((3.,a1+.1,14.),(0,1,0),4.2,41,'E','halle'); b((F+.5,CY+16.6,11.),(1,0,0),3.8,42,'E','pfeil1'); b((-39.,1.4,17.),(0,-1,0),4.8,43,'E','schmelz'); b((-46.,20.,zs+.3),(0,0,1),3.2,44,'E','schmelz'); b((fx+8.3,fy+2.,14.),(1,0,0),4.2,45,'E','filter'); b((8.,38.,za+.1),(0,0,1),4.4,46,'E','anbau'); b((19.1,36.,6.),(1,0,0),2.8,47,'E','anbau'); b((PX,PY,7.6),(0,0,1),2.6,48,'E','haus')
    KM=(-KX,-KY0,-ZB); B.dazu(leg(leg(KB,(-KX,-KY1,-ZB)),(13.2,KY1-.6,ZB-.6),-3,0,23.5),n='E'); B.dazu(leg(leg(KA,(-KX,-KY,-ZK)),(-20.6,-39.6,2.6),15,0,62),n='E'); B.dazu(leg(TU,(-17.6,-24.6,2.6),62,7,-20),n='E'); B.dazu(leg(HA[:18],(-KX-9.,-KY-13.6,-hub0+2.4),0),n='E')
    for i,(x,y,z,d) in enumerate(((25.6,y0+3.4,9.4,(0,7,4)),(26.8,y1-4.6,9.2,(-6,-9,-7)))): B.dazu(leg(T_.blatt_(1,i),(x,y,z),*d),n='E')
    B.dazu(leg(T_.blatt_(-1,0),(35.,CY-3.,1.3),24,88,0),n='E')
    for i,(x,y,z,d) in enumerate(((-7.,8.,8.,(18,38,6)),(3.,17.,7.,(-24,-34,10)),(10.,9.,9.,(60,28,0)))): B.dazu(leg(fachwerk((-9,0,0),(9,0,0),1.7,1.7,7,.17,'gruen'),(x,y,z),*d),n='E')
    s_=lambda i:(HX0+(i+.5)*w_,CY,ZD); B.sturz.update(shed1=(s_(1),(4,30,5),(3.,1.,-7.)),shed2=(s_(2),(-7,-26,-12),(0.,-1.5,-14.)),shed3=(s_(3),(5,-44,10),(-3.,2.,-9.)),shed4=(s_(4),(2,5,-4),(-.4,0,-.9)),schlot=((sx,sy-2.4,16.4),(0,0,54.),(0,-.6,.4)),schiene0=((0,KY0,.9),(0,0,-27.),(0,0,0)),filter=((-49.,-31.,.3),(0,3.4,5.),(0,0,-1.2)),leit=((-34.4,2.4,20.4),(0,0,14),(0,0,-1.5)),schwenk=((28.4,-34.,.3),(20,0,68),(0,0,.6)),haus=((PX+4,PY,.3),(0,3,4),(0,0,-.6)))
    B.rauch((-2.,CY,20.),(-40.,15.,24.),(-41.,-22.,20.))
    B.knochen['DOCKSTART']=((49.,ry,.6),None); B.knochen['DOCKACTION']=((rx,ry,.6),None); B.knochen['DOCKEND']=((rx+22.,ry,.6),None)
    # ================= Bewegung: 24 s, nahtlos: Turm vom Bock heben, zur Wanne fahren, absetzen, wieder zurueck
    N=720; t=np.arange(N)/N; f=lambda a,b:stufe(t,a,b); zx=WX-.6-KX; zr=zsitz-zt; zb=zbock-zt; dre=math.pi/2*(f(.22,.40)-f(.68,.86)); fahr=zx*(f(.20,.42)-f(.66,.88)); hub=zb*(1-f(.06,.16))+zb*f(.92,.995)+zr*(f(.45,.53)-f(.57,.65)); hub=np.minimum(hub,0)
    B.anim['A']=(N,{'KRAN':[('X',list(fahr))],'HUB':[('Z',list(hub)),('Q',[(0,0,-math.sin(q/2),math.cos(q/2)) for q in dre])],'SEIL':[('Z',list(hub))],'LUEFTER01':drehung(N,24),'LUEFTER02':drehung(N,-24),**{f'FAHNE{i:02d}':[('Q',[(0,0,math.sin(q/2),math.cos(q/2)) for q in(math.radians(14+9*math.sin(2*math.pi*(7*j/N)+i*1.1)+4*math.sin(2*math.pi*(16*j/N)+i)) for j in range(N))])] for i in(1,2,3)}}); B.masse=(52,46,34); return B
