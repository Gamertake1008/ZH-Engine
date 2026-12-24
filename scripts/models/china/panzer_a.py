"""Fahrzeuge der Fassungen China und Panzer-General. Jedes hat eigene Wanne, eigenes Fahrwerk, eigenen Umriss:
  C  Luchs 4x4 (CSK-141) - Mammut Kette 6 Rollen (Type 99A) - Himmelsgewitter 8x8 (PHL-16) - Lauscher Gelenkraupe mit vier Ketten (JY-813) und
     Antennenwand - Ewiger Kaiser Festungspanzer mit Torhaus
  P  Dachs Zwergpanzer (WZ-141) mit offenen Rohren - Nashorn schwerer Panzer mit Hechtbug, Turm hinten (WZ-111) - Belagerer PLZ-05 -
     Adlerauge PGZ-09 - Titan vier Laufwerke"""
from panzer_teile import *
def kn(**k): return {'CHASSIS':(None,(0,0,0)),**k}
def V4(*p,st,aus,**k): return [viereck(*p,st,aus,glatt=False,**k)]
def tm(x0,x1,y,z0,z1,v,y1=None,**k): y1=y if y1 is None else y1; return [viereck((x0,y,z0),(x1,y,z0),(x1,y1,z1),(x0,y1,z1),'team',(0,v,.1),glatt=False,**k)]     # Spielerfarbe an der Seite
def td(x0,x1,y0,y1,z,**k): return [viereck((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),'team',(0,0,1),glatt=False,**k)]         # auf dem Deck
def bogenrohr(P,r,st,r2=None,**k):
    n=len(P)-1; r2=r if r2 is None else r2; G=[]; P=[c(p,float) for p in P]
    for i,p in enumerate(P):
        a=P[min(n,i+1)]-P[max(0,i-1)]; a/=np.linalg.norm(a); e=np.cross((0,0,1.),a) if abs(a[2])<.95 else np.cross((1.,0,0),a); e/=np.linalg.norm(e); f=np.cross(a,e); q=r+(r2-r)*i/n; G.append([p+q*(math.cos(w)*e+math.sin(w)*f) for w in np.linspace(0,2*math.pi,9)])
    return [Stueck(G,st,'aussen',zu=True,**k)]
def warnzeichen(o,ax,r,**k): return [scheibe(o,ax,r,'strahlen',18,dichte=1.5,**k)]
def raupen(K,R,lauf,y,b,nr=1,**k):
    """Kette beliebiger Form auf beiden Seiten"""
    S=[]
    for v in(1,-1): S+=kette(v,y,b,R,lauf,nr,**k); K[f"TREADFX{(1 if v>0 else 2)+2*(nr-1):02}"]=('CHASSIS',(max(r[0] for r in R),v*y,.2))
    return S
def haube(o,rx,ry,h,st,ex=1.0,n=24,**k):
    """Gussturm oder Kuppel: Ellipsoid ueber der Ebene z"""
    o=c(o,float); return [Stueck([[o+c((rx*math.cos(e)**ex*math.cos(a),ry*math.cos(e)**ex*math.sin(a),h*math.sin(e))) for a in np.linspace(0,2*math.pi,n+1)] for e in np.radians((0,12,26,42,58,74,89.5))],st,tuple(o),zu=True,**k)]
def mbt(K,x0,x1,b,kb,r,n,zo,era='era',stuetz=2,log=True):
    """Wanne nach Art der chinesischen Kampfpanzer: flach, langer Bug mit Reaktivpanzer, Wasserabweiser, Bergebalken am Heck"""
    y=b-kb/2; bi=b-kb-.25; zb=r*1.9; S=laufwerk(K,x1-r*1.75,x0+r*1.2,y,kb,r,n,z1=r*1.75,z0=r*1.5,stuetz=stuetz) if n else []; k=x1-(zo-zb)*2.1
    S+=wanne([(x0,r*1.5,zo-.5,bi,bi),(x0+1.4,r*.8,zo-.1,bi,bi),(k,r*.8,zo-.1,bi,bi),(x1,r*1.5,zb+.2,bi,bi)],'oliv')+wanne([(x0-.2,zo-1.7,zo-.3,b,b-.2),(x0+1.0,zo-1.7,zo,b,b-.2),(k,zo-1.7,zo,b,b-.2),(x1-.3,zb-.1,zb+.35,b-.1,b-.2)],'sand',hinten='graugruen')
    g=lambda t,y,h=.07:(k+(x1-.3-k)*t,y,zo+(zb+.35-zo)*t+h); nz=((zo-zb-.35)/(x1-.3-k),0,1)
    if era: S+=V4(g(.10,-bi+.2,.3),g(.80,-bi+.2,.3),g(.80,bi-.2,.3),g(.10,bi-.2,.3),st=era,aus=nz,kachel=(1.7,1.3))+V4(g(.80,-bi+.2,.3),g(.83,-bi+.2,.0),g(.83,bi-.2,.0),g(.80,bi-.2,.3),st='graugruen',aus=(1,0,.2),dichte=.7)
    for v in(1,-1):
        S+=schein(*g(.62,v*(b-1.2),.8),r=.42)+schein(*g(.62,v*(b-2.2),.8),r=.34)+quader(g(.55,0)[0]-.2,g(.55,0)[0],v*(b-2.8),v*(b-.6),g(.6,0)[2],g(.6,0)[2]+1.1,'sand')+bogenrohr([(x1-.2,v*bi*.6,zb-.4),(x1+.7,v*bi*.6,zb-.1),(x1+.7,v*bi*.6,zb+.6),(x1-.1,v*bi*.6,zb+.5)],.16,'rot')
        S+=V4((x0+1.2,v*.4,zo+.06),(x0+4.6,v*.4,zo+.06),(x0+4.6,v*(bi-.2),zo+.06),(x0+1.2,v*(bi-.2),zo+.06),st='kuehler',aus=(0,0,1),dichte=1.2)+[scheibe((x0-.22,v*(b-1.0),zo-1.0),(-1,0,0),.34,'leuchte',8,farbe=(210,40,30))]
    return S+luke(k-1.6,0,zo-.2,.85)+(rohr((x0-.8,-b*.72,zo-1.1),(x0-.8,b*.72,zo-1.1),.42,'holzrot',8) if log else [])
def fernmg(x,y,z,l=3.4,**k):
    """fernbedientes Maschinengewehr mit Kamera"""
    return rohr((x,y,z),(x,y,z+.7),.42,'graugruen',10,**k)+quader(x-.8,x+.9,y-.32,y+.32,z+.7,z+1.35,'graugruen',**k)+rohr((x+.8,y,z+1.05),(x+.8+l,y,z+1.05),.13,'lauf',6,**k)+quader(x-.5,x+.5,y+.36,y+1.0,z+.6,z+1.3,'munition',**k)+quader(x-.4,x+.4,y-.95,y-.36,z+.8,z+1.5,'hell',**k)+V4((x+.42,y-.88,z+.95),(x+.42,y-.43,z+.95),(x+.42,y-.43,z+1.4),(x+.42,y-.88,z+1.4),st='panzerglas',aus=(1,0,0),**k)
def visier(x,y,z,g=1.0,**k):
    """Kommandantenvisier: Kasten mit Panzerglas"""
    return quader(x-.7*g,x+.7*g,y-.6*g,y+.6*g,z,z+1.35*g,'hell',**k)+V4((x+.73*g,y-.42*g,z+.35*g),(x+.73*g,y+.42*g,z+.35*g),(x+.73*g,y+.42*g,z+1.15*g),(x+.73*g,y-.42*g,z+1.15*g),st='panzerglas',aus=(1,0,0),dichte=1.4,**k)
def haus(x0,x1,b,z0,zm,z1,st='sand',grill='kuehler',stirn=2.0,tuer=True,mitte='bayi',cy=0,spiegel=True):
    """Fahrerhaus eines schweren Raketen- oder Lastwagens: senkrechte Front, zwei grosse Scheiben, breite Stossstange"""
    q=x1-stirn; S=wanne([(x0,z0,z1,b,b-.35),(q,z0,z1,b,b-.35),(x1-.35,z0,zm,b,b-.05),(x1,z0,zm-.35,b-.15,b-.2)],st,vorn=grill,cy=cy); W=lambda t,y,h=.08:(q+(x1-.35-q)*t,cy+y,z1+(zm-z1)*t+h); n=((z1-zm)/(x1-.35-q),0,1)
    for v in(1,-1):
        S+=V4(W(.10,v*.25),W(.88,v*.25),W(.88,v*(b-.45)),W(.10,v*(b-.65)),st='glas',aus=n,dichte=1.4)+rohr(W(.86,v*.8,.16),W(.35,v*(b*.62),.16),.05,'schwarz',4,enden=False)
        if tuer: S+=V4((q-2.6,cy+v*(b+.03),zm+.1),(q+.3,cy+v*(b+.03),zm+.1),(q-.1,cy+v*(b-.28),z1-.35),(q-2.6,cy+v*(b-.28),z1-.35),st='glas',aus=(0,v,.1),dichte=1.4)+rohr((q-3.0,cy+v*(b+.05),z0+.4),(q-3.0,cy+v*(b-.27),z1-.3),.07,'dunkel',4,enden=False)+quader(q-2.6,q-1.7,cy+v*(b+.02),cy+v*(b+.16),zm-.6,zm-.4,'dunkel')
        if spiegel: S+=bogenrohr([(x1-1.6,cy+v*(b-.3),z1-.3),(x1-.6,cy+v*(b+.8),z1-.1),(x1-.6,cy+v*(b+.8),zm+.8)],.07,'schwarz')+quader(x1-.85,x1-.5,cy+v*(b+.45),cy+v*(b+1.1),zm+.0,zm+1.5,'dunkel')
        S+=schein(x1+.55,cy+v*(b-1.0),z0+.35,.46)+schein(x1+.55,cy+v*(b-2.0),z0+.35,.34)+quader(q-.4,q+.1,cy+v*(b-1.5),cy+v*(b-1.0),z1,z1+.4,'leuchte',farbe=(255,170,60))
    S+=quader(x1-.3,x1+.5,cy-b,cy+b,z0-.3,z0+1.0,'graugruen')
    return S+(bayi((x1+.02,cy,(z0+1.0+zm-.35)/2),(1,0,0),(0,0,1),min(1.9,(zm-z0-1.2)*.9)) if mitte else [])
def rahmen(x0,x1,z0,z1,b=2.3): return quader(x0,x1,-b,b,z0,z1,'dunkel')+quader(x0,x1,b,b+.35,z0+.2,z1,'oliv')+quader(x0,x1,-b-.35,-b,z0+.2,z1,'oliv')
def stuetzfuss(x,y,v,zu=2.2): return quader(x-.7,x+.7,v*(y-1.6),v*y,zu+.6,zu+1.8,'graugruen')+rohr((x,v*y,zu+1.8),(x,v*y,.9),.42,'stahl',8)+[dreh((x,v*y,.55),(0,0,1),[(0,1.15),(.35,1.05),(.5,.4),(.9,.4)],'graugruen',12)]
# ================================================================ China: Pixeltarnung
def luchs():
    """Gelaendewagen CSK-141 mit fernbedienter Revolverkanone auf dem Dach"""
    K=kn(TURRET=('CHASSIS',(-1.6,0,8.7)),SMOKE01=('CHASSIS',(7,0,6)),SMOKE02=('CHASSIS',(-6,2,8))); S=raeder(K,(7.6,-6.6),4.5,2.35,1.9); b=4.6
    S+=quader(-10,10.4,-3.2,3.2,2.3,3.4,'dunkel')+wanne([(-10.6,3.2,8.0,b,b-.7),(-9.8,3.0,8.5,b,b-.8),(1.6,3.0,8.6,b,b-.8),(4.4,3.0,6.2,b,b-.2),(10.4,3.0,5.5,b-.2,b-.5),(11.0,3.2,5.0,b-.3,b-.7)],'sand',vorn='kuehler')
    S+=V4((1.95,.2,8.45),(4.2,.2,6.5),(4.2,4.0,6.5),(1.95,3.55,8.45),st='glas',aus=(.7,0,1),dichte=1.5)+V4((1.95,-3.55,8.45),(4.2,-4.0,6.5),(4.2,-.2,6.5),(1.95,-.2,8.45),st='glas',aus=(.7,0,1),dichte=1.5)
    for v in(1,-1):
        for x in(7.6,-6.6): S+=kotfluegel(x,v,3.2,5.65,2.35,2.95,'oliv',a0=5,a1=175)
        for x in(-4.6,-.6,2.6): a,d=(x-1.5,x+1.5) if x<2 else (1.4,3.0); S+=V4((a,v*4.50,6.4),(d,v*4.52,6.4),(d if x<2 else 1.7,v*3.92,8.15),(a,v*3.90,8.15),st='panzerglas',aus=(0,v,.3),dichte=1.4)
        S+=rohr((-2.6,v*4.66,3.3),(-2.6,v*3.95,8.3),.07,'dunkel',4,enden=False)+tm(-4.4,3.4,v*4.67,4.5,5.7,v)+quader(-3.8,4.2,v*4.4,v*5.3,2.6,3.0,'stahl')+schein(10.95,v*3.4,4.6,.5)+bogenrohr([(4.0,v*4.3,6.6),(4.6,v*5.5,6.8),(4.6,v*5.5,7.6)],.07,'schwarz')+quader(4.4,4.7,v*5.2,v*5.8,6.9,7.9,'dunkel')+turmnr((-8.2,v*4.22,7.0),(0,v,.18),(0,0,1),1.0,'101')
    S+=quader(10.6,11.6,-4.5,4.5,2.6,3.9,'graugruen')+bogenrohr([(11.5,-2.6,3.6),(12.1,-2.6,5.6),(12.1,2.6,5.6),(11.5,2.6,3.6)],.16,'schwarz')+bayi((7.6,0,6.0),(.12,0,1),(1,0,0),2.5)+quader(4.8,6.0,-3.6,3.6,6.05,6.2,'dunkel')
    R=rad((0,0,0),2.0,1.1); wende(R,(0,0,0),90)
    for s in R: s.P=s.P+c((-11.2,1.6,5.8))
    S+=R+quader(-11.5,-10.6,-4.0,-1.4,4.0,6.6,'munition')+antenne(-9.6,-3.2,8.4,9)+antenne(-9.6,3.2,8.4,6)+reling([(-9.4,-3.4),(-9.4,3.4),(-4.6,3.4)],8.5,.8)+quader(-9.2,-5.4,-2.8,2.8,8.5,9.3,'tarnnetz')
    T=[dreh((-1.6,0,8.6),(0,0,1),[(0,2.1),(.6,2.1),(.6,.1)],'graugruen',18)]+quader(-2.6,-.4,-1.0,1.0,9.2,10.6,'graugruen')+quader(-3.4,-.2,1.5,2.7,9.6,11.2,'munition')+bogenrohr([(-1.6,1.8,11.0),(-.8,1.2,11.6),(.2,.4,11.2)],.3,'gold')+visier(-1.2,-2.0,9.6,1.1)+V4((.2,-2.6,9.2),(.2,2.6,9.2),(-.5,2.4,10.2),(-.5,-2.4,10.2),st='sand',aus=(1,0,.4))+tm(-3.2,-.4,2.73,9.8,11.0,1)
    T+=gatling((.6,0,11.0),6.6,.85,'GATTL01',K,'TURRET'); K['MUZZLE01']=('TURRET',(7.6,0,11.0)); return S+[s if s.knochen=='GATTL01' else an([s],'TURRET')[0] for s in T],K
def mammut():
    """Type 99A: Pfeilturm mit Reaktivpanzer, Gitterkorb, lange Glattrohrkanone, Laserstoerer"""
    K=kn(TURRET=('CHASSIS',(-1.4,0,7.7)),BARREL01=('TURRET',(4.4,0,9.5)),MUZZLE01=('BARREL01',(23.4,0,9.8)),SMOKE01=('CHASSIS',(-12,0,8)),SMOKE02=('CHASSIS',(2,6,8)))
    S=mbt(K,-15.8,16.8,8.9,3.4,1.95,6,7.6)+schuerzen(8.95,(-14.8,-10.4,-6.0,-1.6,2.8,6.6,10.4,14.0),3.2,6.4,vorn=3)
    for v in(1,-1): S+=V4((-14.8,v*8.96,6.3),(3.0,v*8.96,6.3),(3.0,v*8.76,7.5),(-14.8,v*8.76,7.5),st='team',aus=(0,v,.1))+quader(-13.6,-8.6,v*6.6,v*8.6,7.6,8.6,'munition')+[dreh((-16.4,v*4.6,6.3),(0,v,0),[(-1.9,1.0),(-1.88,1.12),(1.88,1.12),(1.9,1.0)],'oliv',14),scheibe((-16.4,v*6.5,6.3),(0,v,0),1.05,'graugruen',14)]
    T=turmkranz(-1.4,0,7.5,5.0,.5)+pfeilturm(-8.6,-1.0,7.6,7.0,5.4,8.0,11.6)+korb(-11.4,-8.6,5.3,8.9,11.2)
    for v in(1,-1): T+=nebel(-4.4,v*6.3,10.0,v,5)+bayi((-2.4,v*6.35,10.5),(0,v,.55),(0,0,1),1.9)+turmnr((-6.4,v*5.62,10.6),(0,v,.5),(0,0,1),1.35,'203')+td(-8.0,-5.2,v*2.2,v*4.4,11.66)+antenne(-8.0,v*4.0,11.6,9)
    T+=luke(-2.6,2.3,11.6,1.15)+luke(-2.4,-2.3,11.6,1.0)+fernmg(-.4,2.6,11.7)+visier(1.2,1.9,11.4,.9)+visier(2.4,-1.9,11.2,1.15)+quader(-5.0,-3.2,-1.0,.8,11.6,13.1,'hell')+V4((-3.16,-.7,11.9),(-3.16,.5,11.9),(-3.16,.5,12.9),(-3.16,-.7,12.9),st='panzerglas',aus=(1,0,0))
    return S+an(T,'TURRET')+rohr125((4.0,0,9.5),(23.4,0,9.8),.50,'BARREL01'),K
def himmelsgewitter():
    """Mehrfachraketenwerfer PHL-16 auf achtraedrigem Fahrgestell: zwei schraege Kaesten mit je fuenf grossen Rohren"""
    K=kn(TURRET=('CHASSIS',(-9.6,0,7.0)),SMOKE01=('CHASSIS',(3,0,7)),SMOKE02=('CHASSIS',(-14,2,8))); S=raeder(K,(11.8,6.6,-8.6,-13.8),5.0,2.45,2.1)
    S+=rahmen(-17.4,15,2.9,4.6)+haus(7.0,19.0,5.7,3.6,6.4,9.4)+wanne([(1.0,4.6,8.8,5.6,5.3),(7.0,4.6,9.0,5.6,5.3)],'oliv')+wanne([(-17.4,4.6,5.8,5.7,5.7),(.9,4.6,5.8,5.7,5.7)],'sand')
    for v in(1,-1):
        S+=V4((8.0,v*5.73,6.6),(11.8,v*5.73,6.6),(11.8,v*5.42,9.0),(8.0,v*5.42,9.0),st='glas',aus=(0,v,.1),rahmen=(0,.5,1),dichte=1.3)+quader(-4.8,2.6,v*3.2,v*5.6,2.2,4.5,'munition')+stuetzfuss(-17.0,5.6,v)+stuetzfuss(3.4,5.9,v)
        for x in(11.8,6.6,-8.6,-13.8): S+=kotfluegel(x,v,3.8,6.1,2.45,2.95,'oliv',a0=20,a1=160)
        S+=V4((-16.4,v*5.76,4.75),(.6,v*5.76,4.75),(.6,v*5.76,5.7),(-16.4,v*5.76,5.7),st='team',aus=(0,v,0))+turmnr((4.0,v*5.52,7.2),(0,v,.07),(0,0,1),1.5,'305')
    S+=V4((1.6,-4.4,8.92),(5.0,-4.4,8.97),(5.0,4.4,8.97),(1.6,4.4,8.92),st='kuehler',aus=(0,0,1))+luke(12.8,2.6,9.4,1.0)+luke(12.8,-2.6,9.4,1.0)+antenne(7.8,-4.6,9.4,10)+auspuff(.6,-4.6,8.0,3.6,.45)
    T=turmkranz(-9.6,0,5.9,4.0,.9)+quader(-14.6,-6.4,-3.4,3.4,6.8,7.9,'graugruen'); o=(-14.4,0,8.2); W=[]
    for v in(1,-1):
        T+=rohr((-7.6,v*1.6,7.8),(-4.6,v*1.6,11.6),.38,'stahl',8)+quader(-15.2,-13.4,v*.6,v*1.6,7.6,9.4,'graugruen'); y0=v*2.95; W+=wanne([(-18.4,8.2,13.0,2.75,2.75),(1.4,8.2,13.0,2.75,2.75)],'sand',vorn='graugruen',hinten='graugruen',cy=y0)
        for x in(-17.6,-12.6,-7.6,-2.6,1.0): W+=quader(x-.25,x+.25,y0-2.95,y0+2.95,8.0,13.2,'hell')
        for y,z in((-1.55,9.5),(0,9.5),(1.55,9.5),(-.8,11.6),(.8,11.6)): W+=[dreh((1.4,y0+y,z),(1,0,0),[(0,.88),(.25,.88),(.25,.72)],'stahl',14),scheibe((1.52,y0+y,z),(1,0,0),.74,'rot',14,dichte=1.2),dreh((1.5,y0+y,z),(1,0,0),[(0,.3),(.2,.2),(.22,.02)],'gold',8),scheibe((-18.45,y0+y,z),(-1,0,0),.72,'schwarz',12)]
        W+=bayi((-10.1,v*5.72,10.6),(0,v,0),(0,0,1),3.2)+tm(-17.2,-13.2,v*5.74,9.0,12.4,v)+losung((-5.1,v*5.72,10.6),(0,v,0),(0,0,1),4.4,1.9,'mauer')
    g=27; T+=kipp(W,o,g)
    for i,(y,z) in enumerate(((2.15,11.6),(-2.15,11.6),(1.4,9.5),(-1.4,9.5),(3.75,11.6),(-3.75,11.6),(4.5,9.5),(-4.5,9.5))): K[f'WEAPONA{i+1:02}']=('TURRET',neige((2.4,y,z),o,g),g)
    return S+an(T,'TURRET'),K
def lauscher():
    """Gelenkraupe JY-813: zwei Wagen auf vier breiten Ketten; hinten der Mast mit der breiten Dipolwand (JY-27A), dreht sich"""
    K=kn(RADAR01=('CHASSIS',(-9.6,0,14.2)),TURRET=('CHASSIS',(5.0,0,8.6)),SMOKE01=('CHASSIS',(9,0,8)),SMOKE02=('CHASSIS',(-12,2,8)),IRFX01=('CHASSIS',(5,0,11)))
    S=laufwerk(K,14.4,2.6,3.3,2.8,1.35,4,z1=2.5,z0=2.7,nr=1)+laufwerk(K,-2.9,-15.2,3.3,2.8,1.35,4,z1=2.5,z0=2.7,nr=2); b=4.7
    S+=wanne([(1.6,3.4,8.2,b,b-.5),(9.0,3.4,8.4,b,b-.5),(11.2,3.4,6.0,b,b-.2),(15.0,3.6,5.4,b-.3,b-.5)],'sand',vorn='kuehler')+quader(2.0,14.0,-1.8,1.8,1.6,3.4,'dunkel')+quader(-14.6,-3.4,-1.8,1.8,1.6,3.4,'dunkel')
    S+=V4((9.25,.2,8.2),(11.1,.2,6.2),(11.1,4.2,6.2),(9.25,3.9,8.2),st='glas',aus=(.8,0,1),dichte=1.5)+V4((9.25,-3.9,8.2),(11.1,-4.2,6.2),(11.1,-.2,6.2),(9.25,-.2,8.2),st='glas',aus=(.8,0,1),dichte=1.5)
    # Gelenk mit Hydraulik und Faltenbalg
    S+=rohr((-2.8,0,4.2),(1.8,0,4.2),1.0,'schwarz',12)+rohr((-2.8,1.6,5.4),(1.8,1.6,4.6),.28,'stahl',6)+rohr((-2.8,-1.6,5.4),(1.8,-1.6,4.6),.28,'stahl',6)+bogenrohr([(-2.8,.6,6.6),(-.4,.6,5.6),(1.8,.6,6.8)],.18,'schwarz')
    S+=wanne([(-15.6,3.4,6.6,b,b-.1),(-3.0,3.4,6.6,b,b-.1)],'sand',hinten='graugruen')+wanne([(-15.2,6.6,9.4,3.6,3.2),(-12.4,6.6,9.4,3.6,3.2)],'oliv')+quader(-6.4,-3.4,-3.8,3.8,6.6,9.2,'hell')+V4((-3.36,-3.2,7.0),(-3.36,3.2,7.0),(-3.36,3.2,8.8),(-3.36,-3.2,8.8),st='kuehler',aus=(1,0,0))
    for v in(1,-1):
        S+=V4((3.0,v*4.52,6.2),(5.6,v*4.52,6.2),(5.6,v*4.30,7.9),(3.0,v*4.30,7.9),st='panzerglas',aus=(0,v,.1),dichte=1.3)+V4((6.2,v*4.52,6.2),(8.8,v*4.52,6.2),(8.4,v*4.30,7.9),(6.2,v*4.30,7.9),st='panzerglas',aus=(0,v,.1),dichte=1.3)+tm(2.0,10.6,v*4.72,4.3,5.7,v)+tm(-15.2,-9.4,v*4.70,4.3,6.2,v)+turmnr((-6.2,v*4.70,5.3),(0,v,0),(0,0,1),1.3,'412')+schein(15.1,v*3.4,4.8,.5)+stuetzfuss(-4.4,5.6,v,2.4)+stuetzfuss(-14.4,5.6,v,2.4)
    S+=bayi((13.0,0,5.78),(.16,0,1),(1,0,0),2.6)+antenne(2.4,-3.6,8.2,9)+antenne(2.4,3.6,8.2,7)+an(luke(5.0,1.8,8.3,.9)+fernmg(5.0,-1.2,8.4,3.0),'TURRET'); K['MUZZLE01']=('TURRET',(8.8,-1.2,9.45))
    for z in(6.6,10.4): 
        for p in((-10.6,-1),(-10.6,1),(-8.6,1),(-8.6,-1)): S+=rohr((*p,z),(-9.6+(p[0]+9.6)*.9,p[1]*.9,z+3.8),.16,'stahl',5,enden=False)
        S+=rohr((-10.6,-1,z),(-10.6,1,z+3.8),.10,'stahl',4,enden=False)+rohr((-8.6,1,z),(-8.6,-1,z+3.8),.10,'stahl',4,enden=False)+rohr((-10.6,1,z),(-8.6,1,z+3.8),.10,'stahl',4,enden=False)+rohr((-8.6,-1,z),(-10.6,-1,z+3.8),.10,'stahl',4,enden=False)
    R=[dreh((-9.6,0,14.0),(0,0,1),[(0,1.3),(1.0,1.3),(1.2,.8),(2.4,.7)],'graugruen',14)]; X=-9.0
    for z in(15.6,18.0,20.4,22.8): R+=quader(X-.25,X+.25,-9.4,9.4,z-.2,z+.2,'hell')
    for y in np.linspace(-9.0,9.0,9):
        R+=quader(X-.2,X+.2,y-.14,y+.14,15.4,23.0,'graugruen')
        for z in(16.8,19.2,21.6): R+=rohr((X,y,z),(X+2.2,y,z),.09,'hell',4,enden=False)+[t for d,l in((.8,.85),(1.5,.75),(2.1,.62)) for t in rohr((X+d,y,z-l),(X+d,y,z+l),.09,'rot' if d>2 else 'hell',4,enden=False)]
    R+=V4((X-.3,-9.2,15.5),(X-.3,9.2,15.5),(X-.3,9.2,22.9),(X-.3,-9.2,22.9),st='gitter',aus=(-1,0,0),dichte=.6)+V4((X-.28,-9.2,15.5),(X-.28,9.2,15.5),(X-.28,9.2,22.9),(X-.28,-9.2,22.9),st='gitter',aus=(1,0,0),dichte=.6)+rohr((-10.4,-5,15.8),(-9.4,-5,21),.2,'stahl',5)+rohr((-10.4,5,15.8),(-9.4,5,21),.2,'stahl',5)+quader(-10.8,-9.3,-1.2,1.2,15.4,18.6,'graugruen')
    return S+an(R,'RADAR01'),K
def torhaus(x,y,z,l,b,h,**k):
    """Halle im Stil des Tors des Himmlischen Friedens: rote Saeulen, Fenster, doppeltes gelbes Dach"""
    G=(206,150,40); S=quader(x-l/2,x+l/2,y-b/2,y+b/2,z,z+h*.10,'putzc',**k)+wanne([(x-l*.40,z+h*.10,z+h*.44,b*.38,b*.38),(x+l*.40,z+h*.10,z+h*.44,b*.38,b*.38)],'holzrot',cy=y,**k)
    for v in(1,-1):
        S+=V4((x-l*.34,y+v*(b*.38+.06),z+h*.16),(x+l*.34,y+v*(b*.38+.06),z+h*.16),(x+l*.34,y+v*(b*.38+.06),z+h*.38),(x-l*.34,y+v*(b*.38+.06),z+h*.38),st='fenster',aus=(0,v,0),n=7,**k)+V4((x+v*(l*.40+.06),y-b*.32,z+h*.16),(x+v*(l*.40+.06),y+b*.32,z+h*.16),(x+v*(l*.40+.06),y+b*.32,z+h*.38),(x+v*(l*.40+.06),y-b*.32,z+h*.38),st='fenster',aus=(v,0,0),n=5,**k)
        for q in np.linspace(-.46,.46,6): S+=rohr((x+l*q,y+v*b*.46,z+h*.10),(x+l*q,y+v*b*.46,z+h*.46),l*.018,'rot',8,enden=False,**k)
        for q in(-.2,.2): S+=rohr((x+v*l*.46,y+b*q,z+h*.10),(x+v*l*.46,y+b*q,z+h*.46),l*.018,'rot',8,enden=False,**k)
    return S+pagode(x,y,z+h*.44,l*1.12,b*1.16,h*.26,farbe=G,**k)+wanne([(x-l*.30,z+h*.52,z+h*.72,b*.24,b*.24),(x+l*.30,z+h*.52,z+h*.72,b*.24,b*.24)],'holzrot',cy=y,**k)+pagode(x,y,z+h*.70,l*.84,b*.80,h*.30,farbe=G,**k)
def kaiser():
    """Ewiger Kaiser: Festungspanzer mit Drillingskanone; hinten ein Torhaus mit gelbem Dach, Lampions, Lautsprechern"""
    K=kn(TURRET=('CHASSIS',(8,0,12.2)),SMOKE01=('CHASSIS',(-24,0,12)),SMOKE02=('CHASSIS',(4,9,11)),SMOKE03=('CHASSIS',(-10,-8,18)))
    S=mbt(K,-29,29.5,15.6,6.4,3.2,7,12.0,stuetz=3,log=False)+schuerzen(15.7,(-27.6,-20.4,-13.2,-6.0,1.2,8.0,14.8,21.6,26.0),5.2,10.2,vorn=4)
    for v in(1,-1): S+=V4((-27.4,v*15.68,10.35),(1.0,v*15.68,10.35),(1.0,v*15.52,11.9),(-27.4,v*15.52,11.9),st='team',aus=(0,v,.1))+auspuff(-28.4,v*12.6,11.2,5.4,.9,(-.5,0,1))
    S+=wanne([(-26.4,12.0,17.4,11.4,10.6),(-5.0,12.0,17.4,11.4,10.6)],'rot',platten=40)+quader(-26.9,-4.5,-11.0,11.0,17.2,18.0,'putzc')
    for v in(1,-1):
        S+=losung((-15.7,v*11.03,14.9),(0,v,.15),(0,0,1),19.0,3.4,'dienst',dichte=1.3)+reling([(-26.4,v*10.6),(-15.7,v*10.6),(-5.0,v*10.6)],18.0,1.5)
        for x in(-25.0,-6.4): S+=rohr((x,v*9.8,18.0),(x,v*9.8,24.6),.3,'stahl')+lautsprecher((x+(1.7 if x>-9 else -1.7),v*10.8,24.0),(1 if x>-9 else -1,v*.9,.05),1.9)+lautsprecher((x,v*11.6,21.4),(0,v,.1),1.4)
        S+=[t for x in(-23.0,-19.4,-12.0,-8.4) for t in laterne(x,v*8.6,24.0,1.0)]
    S+=losung((-4.86,0,14.9),(1,0,.15),(0,0,1),12.0,2.6,'sieg')+torhaus(-15.7,0,18.0,18.6,15.4,15.5)+fahne(-27.6,-9.0,12.0,18,6,4)+fahne(-27.6,9.0,12.0,18,6,4)
    T=turmkranz(8,0,11.8,8.0,.8)+pfeilturm(-3.4,7.4,20.6,12.4,10.0,12.6,18.8,innen=5.0)
    for v in(1,-1): T+=nebel(3.0,v*11.4,16.6,v,6)+bayi((4.6,v*11.35,17.0),(0,v,.55),(0,0,1),3.0)+turmnr((-.6,v*10.5,17.0),(0,v,.5),(0,0,1),2.2,'001')+td(-2.4,3.6,v*4.6,v*7.6,18.88)+luke(6.0,v*4.6,18.8,1.7)+visier(12.6,v*3.0,18.6,1.6)
    T+=fernmg(8.6,4.6,19.0,4.4)+[scheibe((8.4,0,18.95),(0,0,1),2.6,'sternrot',24,dichte=1.5)]+quader(14.6,18.6,-5.0,5.0,13.0,17.6,'graugruen'); an(T,'TURRET')
    for i,y in enumerate((3.4,0,-3.4)): kb=f'BARREL{i+1:02}'; b=(43.0 if y==0 else 41.0,y,16.2); K[kb]=('TURRET',(17.6,y,15.3)); K[f'MUZZLE{i+1:02}']=(kb,b); T+=rohr125((17.6,y,15.3),b,.80,kb)
    for i,v in enumerate((1,-1)):      # Nahbereichsflak Typ 1130 beiderseits des Torhauses
        S+=[dreh((-1.8,v*13.0,12.0),(0,0,1),[(0,2.2),(1.0,2.2),(1.6,1.5),(2.2,1.5)],'hell',16)]+quader(-3.8,.6,v*12.0,v*14.0,13.6,16.4,'hell')+[dreh((-2.6,v*13.0,16.4),(0,0,1),[(0,.9),(1.2,.9),(1.8,.55),(2.0,.05)],'keramik',14)]+gatling((1.2,v*13.0,15.0),6.4,.95,f'GATTL{i+1:02}',K,'CHASSIS'); K[f'WEAPONB{i+1:02}']=('CHASSIS',(8.0,v*13.0,15.0))
    return S+T,K
# ================================================================ Panzer-General: Stahlgrau
def dachs():
    """Zwergpanzer nach dem WZ-141: huefthohe Wanne auf vier grossen Rollen, zwei offene Rueckstossfreie auf einem Drehgestell"""
    K=kn(TURRET=('CHASSIS',(-2.0,0,5.9)),SMOKE01=('CHASSIS',(-7,0,6)),SMOKE02=('CHASSIS',(3,2,6))); b=5.6
    S=laufwerk(K,8.6,-8.4,b-1.2,2.4,1.75,4,z1=2.7,z0=2.9,re=1.5)
    S+=wanne([(-10.2,2.4,5.0,3.0,3.0),(-9.2,1.3,5.4,3.0,3.0),(3.4,1.3,5.6,3.0,3.0),(10.4,2.6,3.2,3.0,3.0)],'oliv')+wanne([(-10.4,4.4,5.4,b,b-.3),(2.6,4.4,5.8,b,b-.3),(10.0,3.9,4.1,b-.1,b-.3)],'sand',hinten='graugruen')
    S+=V4((3.4,-4.6,5.7),(8.8,-4.7,4.5),(8.8,4.7,4.5),(3.4,4.6,5.7),st='era',aus=(.24,0,1),kachel=(1.5,1.1))+luke(1.4,0,5.6,.9)+V4((-9.8,-4.0,5.48),(-6.2,-4.0,5.58),(-6.2,4.0,5.58),(-9.8,4.0,5.48),st='kuehler',aus=(0,0,1))+rohr((-11.0,-4.2,3.8),(-11.0,4.2,3.8),.42,'holzrot',8)
    for v in(1,-1): S+=tm(-9.6,1.8,v*5.62,4.5,5.3,v)+schein(9.0,v*4.2,4.9,.42)+auspuff(-9.6,v*4.6,5.2,2.2,.42,(-.6,0,1))+antenne(-8.8,v*4.8,5.4,8)+quader(-5.8,-3.0,v*3.8,v*5.4,5.7,6.6,'munition')
    T=[dreh((-2.0,0,5.7),(0,0,1),[(0,3.0),(.5,3.0),(.8,2.2),(.8,.1)],'graugruen',20)]+quader(-3.4,-.6,-1.1,1.1,6.4,9.0,'graugruen')+luke(-2.0,0,8.9,.95)+visier(.2,0,8.2,.9)+V4((-.56,-1.0,6.6),(-.56,1.0,6.6),(-.56,1.0,8.8),(-.56,-1.0,8.8),st='panzerglas',aus=(1,0,0))+quader(-3.0,-1.0,-3.8,3.8,7.8,8.5,'stahl')
    for v in(1,-1):
        T+=[dreh((-9.0,v*3.4,8.6),(1,0,0),[(0,1.0),(.2,1.15),(1.4,.75),(1.6,1.0),(6.0,1.0),(6.2,.66),(16.6,.58),(16.7,.8),(17.8,.8)],'graugruen',14,tarn=0),scheibe((-9.02,v*3.4,8.6),(-1,0,0),.98,'schwarz',12),scheibe((8.82,v*3.4,8.6),(1,0,0),.78,'stahl',12),scheibe((8.86,v*3.4,8.6),(1,0,0),.5,'schwarz',12)]+bayi((-5.2,v*4.5,8.6),(0,v,0),(0,0,1),1.5)+quader(-4.6,-.6,v*3.0,v*3.8,9.4,10.1,'hell')
        K[f'MUZZLE0{1 if v>0 else 2}']=('TURRET',(9.2,v*3.4,8.6))
    T+=turmnr((-3.46,0,7.8),(-1,0,0),(0,0,1),1.1,'615'); return S+an(T,'TURRET'),K
def nashorn():
    """schwerer Panzer mit Hechtbug nach dem WZ-111: runder Gussturm ganz hinten, zwei sehr lange Rohre, neun kleine Rollen, Rammhorn"""
    K=kn(TURRET=('CHASSIS',(-8.0,0,8.9)),SMOKE01=('CHASSIS',(-16,0,9)),SMOKE02=('CHASSIS',(5,5,9))); b=10.6; S=laufwerk(K,13.6,-15.6,b-2.1,4.2,1.55,9,z1=3.6,z0=3.9,re=1.9,stuetz=3)
    S+=wanne([(-18.0,3.4,8.0,6.2,6.2),(-16.6,1.6,8.6,6.2,6.2),(9.0,1.6,8.8,6.2,6.2)],'oliv')+wanne([(-18.2,6.0,8.2,b,b-1.6),(-17.0,6.0,8.8,b,b-1.8),(8.6,6.0,9.0,b,b-2.0)],'sand',hinten='graugruen')
    for v in(1,-1):          # Hechtbug: zwei schraege Platten, die sich vorn in der Mitte treffen
        S+=V4((8.6,v*8.6,9.0),(19.4,0,5.2),(12.0,0,9.2),(8.6,0,9.2),st='era',aus=(.6,v*.7,.8),kachel=(1.8,1.3))+V4((8.6,v*8.6,9.0),(8.6,v*b,6.0),(19.4,0,5.0),(19.4,0,5.2),st='sand',aus=(.7,v,.2))+V4((8.6,v*b,6.0),(8.6,v*6.2,1.8),(16.4,0,2.0),(19.4,0,5.0),st='graugruen',aus=(.7,v*.7,-.5))
        S+=V4((-17.0,v*10.45,6.3),(7.6,v*10.45,6.3),(7.6,v*8.85,8.75),(-17.0,v*8.95,8.55),st='sand',aus=(0,v,.7))+tm(-15.6,-4.6,v*10.35,6.7,8.2,v,v*9.42)+turmnr((2.0,v*10.02,7.4),(0,v,.62),(0,0,1),1.5,'618')+schein(10.6,v*7.8,8.4,.55)+auspuff(-17.4,v*7.2,8.0,4.4,.75,(-.5,0,1))+[dreh((-19.0,v*4.2,6.8),(0,v,0),[(-2.3,1.2),(-2.28,1.34),(2.28,1.34),(2.3,1.2)],'braun',14),scheibe((-19.0,v*6.5,6.8),(0,v,0),1.26,'graugruen',14)]
    S+=[dreh((18.2,0,4.6),(1,0,.42),[(-1.6,1.7),(.4,1.5),(2.6,.95),(4.6,.05)],'stahl',12)]+luke(4.4,2.6,8.9,1.1)+luke(4.4,-2.6,8.9,1.1)+quader(6.6,7.2,-4.2,4.2,9.1,10.0,'sand')
    T=turmkranz(-8.0,0,8.6,6.6,.6)+haube((-8.4,0,9.2),8.0,7.4,5.8,'sand',.55)
    for v in(1,-1):
        T+=nebel(-6.0,v*6.8,11.6,v,4)+bayi((-9.0,v*7.05,11.6),(0,v,.28),(0,0,1),2.4)+luke(-9.6,v*2.4,14.4,1.35)+antenne(-14.0,v*3.4,12.6,10)+td(-12.8,-11.2,v*.5,v*2.6,14.55)[:0]; kb='BARREL01' if v>0 else 'BARREL02'; K[kb]=('TURRET',(-1.8,v*2.1,11.6)); K[kb.replace('BARREL','MUZZLE')]=(kb,(24.2,v*2.1,12.6)); S+=rohr125((-2.4,v*2.1,11.6),(22.6,v*2.1,12.55),.60,kb,.86)+bremse((24.2,v*2.1,12.6),(1,0,.037),.56,kb)
    T+=quader(-3.4,.4,-4.0,4.0,9.9,13.3,'graugruen')+mg(-8.4,2.4,16.0,3.8)+visier(-4.4,0,14.0,1.2)+korb(-19.4,-15.4,5.0,10.0,13.0,4)+td(-7.8,-4.8,-1.5,1.5,14.98)[:0]
    return S+an(T,'TURRET'),K
def belagerer():
    """Panzerhaubitze PLZ-05: grosser Kastenturm hinten, sehr langes 155-mm-Rohr, Rohrstuetze am Bug"""
    K=kn(TURRET=('CHASSIS',(-4.6,0,7.4)),SMOKE01=('CHASSIS',(8,0,7)),SMOKE02=('CHASSIS',(-13,3,8)))
    S=laufwerk(K,13.6,-14.2,6.8,3.0,1.75,7,z1=3.0,z0=3.1,stuetz=3)+wanne([(-16,2.8,6.9,5.1,5.1),(-15,1.5,7.2,5.1,5.1),(8,1.5,7.2,5.1,5.1),(17,3.2,4.4,5.1,5.1)],'oliv')+wanne([(-16.2,5.3,7.3,8.4,8.2),(7.6,5.3,7.3,8.4,8.2),(16.8,4.1,4.6,8.3,8.1)],'sand')
    for v in(1,-1): S+=V4((-15.8,v*8.42,5.5),(7.0,v*8.42,5.5),(7.0,v*8.28,7.2),(-15.8,v*8.28,7.2),st='team',aus=(0,v,.1))+schein(15.4,v*6.8,5.8,.5)+quader(-18.6,-16.2,v*2.6,v*3.8,1.6,4.0,'graugruen')
    S+=V4((8.4,-7.0,7.15),(13.4,-7.0,5.8),(13.4,-1.6,5.8),(8.4,-1.6,7.15),st='kuehler',aus=(.3,0,1))+luke(9.0,4.4,6.8,1.0)+V4((-18.6,-7.6,.6),(-18.6,7.6,.6),(-18.2,7.6,3.4),(-18.2,-7.6,3.4),st='warn',aus=(-1,0,.1))+V4((-18.5,-7.6,.6),(-18.5,7.6,.6),(-18.1,7.6,3.4),(-18.1,-7.6,3.4),st='grau',aus=(1,0,-.1))+bayi((14.8,0,5.32),(.3,0,1),(1,0,0),2.2)
    S+=rohr((12.6,-1.4,6.2),(12.2,-.5,10.2),.2,'stahl',6)+rohr((12.6,1.4,6.2),(12.2,.5,10.2),.2,'stahl',6)
    T=turmkranz(-4.6,0,7.1,6.2,.6)+wanne([(-15.6,7.8,13.6,6.6,5.8),(-14.6,7.6,14.4,7.8,6.4),(-.6,7.6,14.4,8.0,6.4),(3.6,7.8,12.6,6.6,4.6)],'sand',hinten='graugruen')+quader(-17.2,-15.6,-3.2,3.2,8.2,12.2,'graugruen')
    for v in(1,-1):
        T+=nebel(.6,v*6.6,13.6,v,4)+bayi((-6.4,v*7.42,11.3),(0,v,.23),(0,0,1),2.9)+turmnr((-11.4,v*7.42,11.3),(0,v,.23),(0,0,1),2.0,'523')+tm(-3.6,-.9,v*7.92,8.6,13.4,v,v*6.78)+rohr((-9.0,v*7.95,8.4),(-9.0,v*6.7,13.8),.08,'dunkel',4,enden=False)+quader(-14.6,-12.8,v*7.7,v*8.6,7.8,10.4,'munition')+antenne(-14.6,v*5.2,14.3,10)
    T+=V4((-13.8,-5.4,14.46),(-9.6,-5.4,14.46),(-9.6,5.4,14.46),(-13.8,5.4,14.46),st='tarnnetz',aus=(0,0,1))+luke(-4.8,3.4,14.4,1.25)+luke(-4.8,-3.4,14.4,1.1)+mg(-2.6,3.4,16.0,3.4)+visier(-1.0,-3.6,14.3,1.0)
    o=(1.4,0,10.6); g=24; R=[dreh((-.4,0,10.6),(1,0,0),[(0,2.6),(3.2,2.4),(3.6,1.5),(7.6,1.3),(7.7,.92),(17.0,.80),(17.2,1.35),(19.4,1.35),(19.6,.78),(27.2,.72)],'graugruen',16,tarn=0,niet=0)]+bremse((27.6,0,10.6),(1,0,0),.72,'BARREL01')+quader(1.8,6.0,-1.8,1.8,11.6,12.9,'graugruen')+[dreh((9.6,0,10.6),(1,0,0),[(0,.94),(.02,1.02),(.8,1.02),(.82,.94)],'rot',14)]
    kipp(R,o,g); K['BARREL01']=('TURRET',o,g); K['MUZZLE01']=('BARREL01',neige((28.0,0,10.6),o,g),g); return S+an(T,'TURRET')+an(R,'BARREL01'),K
def adlerauge():
    """Flakpanzer PGZ-09: schmaler hoher Turm, zwei 35-mm-Kanonen aussen, drehendes Suchradar, runder Zielradar"""
    K=kn(TURRET=('CHASSIS',(-1.0,0,7.4)),RADAR01=('TURRET',(-7.0,0,14.4)),SMOKE01=('CHASSIS',(-12,0,8)),SMOKE02=('CHASSIS',(3,3,8)),IRFX01=('TURRET',(-3,0,15)))
    S=laufwerk(K,12.0,-12.6,6.4,2.9,1.75,6,z1=3.0,z0=3.1,stuetz=2)+wanne([(-14.6,2.8,6.8,4.8,4.8),(-13.6,1.5,7.2,4.8,4.8),(7.4,1.5,7.2,4.8,4.8),(15.2,3.2,4.4,4.8,4.8)],'oliv')+wanne([(-14.8,5.2,7.3,7.9,7.7),(7.0,5.2,7.3,7.9,7.7),(15.0,4.1,4.6,7.8,7.6)],'sand')+schuerzen(7.9,(-13.4,-7.6,-1.8,4.0,8.6,12.6),3.3,5.3)
    for v in(1,-1): S+=V4((-14.4,v*7.94,5.4),(6.4,v*7.94,5.4),(6.4,v*7.80,7.2),(-14.4,v*7.80,7.2),st='team',aus=(0,v,.1))+schein(13.6,v*6.4,5.8,.5)
    S+=bayi((11.6,0,5.95),(.36,0,1),(1,0,0),2.6)+V4((-14.0,-4.4,7.36),(-10.4,-4.4,7.36),(-10.4,4.4,7.36),(-14.0,4.4,7.36),st='kuehler',aus=(0,0,1))
    T=turmkranz(-1.0,0,7.1,5.0,.6)+wanne([(-9.4,7.9,13.0,4.2,3.6),(-8.4,7.7,13.6,4.6,3.8),(1.6,7.7,13.6,4.6,3.8),(5.0,7.8,11.4,3.6,2.6)],'sand',hinten='graugruen')+[dreh((3.4,0,12.4),(1,0,.25),[(-1.4,1.0),(.4,2.0),(1.2,2.1),(1.3,1.9)],'graugruen',20),scheibe((4.66,0,12.72),(1,0,.25),1.9,'antennenfeld',20,dichte=1.3)]+visier(-.2,2.4,13.5,1.1)+luke(-3.0,-1.9,13.6,1.05)+luke(-3.0,1.9,13.6,1.0)
    for i,v in enumerate((1,-1)):
        T+=[dreh((-1.4,v*4.4,11.0),(0,v,0),[(0,1.7),(1.0,1.7),(1.2,1.3)],'graugruen',16)]+nebel(2.0,v*4.2,9.4,v,4)+turmnr((-6.2,v*4.42,10.8),(0,v,.12),(0,0,1),1.6,'70')+antenne(-9.0,v*3.4,13.4,7); o=(-1.4,v*6.4,11.0); kb=f'BARREL{i+1:02}'; g=16; K[kb]=('TURRET',o,g); K[f'MUZZLE{i+1:02}']=(kb,neige((16.0,v*6.4,11.0),o,g),g)
        B=wanne([(-6.4,9.8,12.2,.95,.95),(2.6,9.8,12.2,.95,.95),(3.4,10.2,11.8,.7,.7)],'hell',cy=v*6.4)+tm(-5.8,-2.6,v*7.38,10.2,11.8,v)+bayi((-.8,v*7.36,11.0),(0,v,0),(0,0,1),1.7)+[dreh((3.2,v*6.4,11.0),(1,0,0),[(0,.62),(2.2,.55),(2.4,.34),(11.0,.27),(11.1,.52),(12.6,.60),(12.7,.35)],'lauf',12),scheibe((15.92,v*6.4,11.0),(1,0,0),.36,'schwarz',10)]; S+=an(kipp(B,o,g),kb)
    Q=lambda y,z,d=0:(-6.5-.5*((z-17.6)/2.0)**2-d,y,z); R=[dreh((-7.0,0,13.6),(0,0,1),[(0,1.4),(.8,1.4),(1.0,.8),(2.2,.7)],'graugruen',14),Stueck([[Q(y,z) for z in np.linspace(15.6,19.6,6)] for y in(-4.8,0,4.8)],'antennenfeld',('dir',1,0,0),dichte=1.2),Stueck([[Q(y,z,.6) for z in np.linspace(15.6,19.6,6)] for y in(-4.8,0,4.8)],'hell',('dir',-1,0,0))]+quader(-8.4,-7.0,-1.3,1.3,15.6,17.6,'graugruen')
    for z in(15.4,19.5): R+=quader(-7.5,-6.6,-4.9,4.9,z,z+.35,'braun')
    return S+an(T,'TURRET')+an(R,'RADAR01'),K
def titan():
    """Landkreuzer: vier Laufwerke, vorn ein kantiger Schiffsturm mit Zwillingsrohr 152 mm, dahinter Bruecke, Mast und zwei Schornsteine"""
    K=kn(TURRET=('CHASSIS',(9.0,0,13.6)),SMOKE01=('CHASSIS',(-19,0,30)),SMOKE02=('CHASSIS',(8,10,13)),SMOKE03=('CHASSIS',(-6,-10,15)),STEAM01=('CHASSIS',(-18.6,0,31.4)),STEAM02=('CHASSIS',(-25.0,0,29.4)))
    S=laufwerk(K,26.6,5.4,13.0,6.4,2.9,4,z1=4.6,z0=4.6,nr=1)+laufwerk(K,-5.6,-26.8,13.0,6.4,2.9,4,z1=4.6,z0=4.6,nr=2)
    S+=wanne([(-29,5.0,12.0,9.4,9.4),(-26,2.8,12.4,9.4,9.4),(22,2.8,12.4,9.4,9.4),(33.0,7.0,10.4,3.0,3.0)],'oliv')+wanne([(-29.4,8.4,12.0,16.4,15.8),(-28.4,8.4,12.6,16.4,15.8),(20.0,8.4,12.6,16.4,15.8),(29.0,8.6,11.6,11.0,10.6),(34.0,8.8,10.8,3.4,3.2)],'sand',hinten='graugruen')+quader(-5.0,4.8,-15.4,15.4,5.4,8.6,'graugruen')
    for v in(1,-1):
        S+=V4((-28.0,v*16.46,8.7),(19.6,v*16.46,8.7),(19.6,v*16.0,11.9),(-28.0,v*16.0,11.9),st='sand',aus=(0,v,.1))+tm(-27.0,-10.0,v*16.44,9.0,11.6,v,v*16.12)+turmnr((0,v*16.36,10.3),(0,v,.1),(0,0,1),2.6,'01')+bayi((12.0,v*16.36,10.3),(0,v,.1),(0,0,1),2.8)+schein(29.0,v*8.4,12.4,.85)+schein(29.0,v*6.4,12.4,.7)+reling([(-28.4,v*15.4),(-16.0,v*15.4),(-3.0,v*15.4)],12.6,1.5)+reling([(20.0,v*15.2),(28.6,v*10.4)],12.3,1.5)
        S+=[t for a,b in((21.4,24.6),(25.4,28.6)) for t in V4((a,v*(16.4-(a-20)*.6+.1),8.9),(b,v*(16.4-(b-20)*.6+.1),8.9),(b,v*(16.0-(b-20)*.58+.1),11.3),(a,v*(16.0-(a-20)*.58+.1),11.6),st='era',aus=(.5,v,0),kachel=(1.5,1.2))]
        # Nebentuerme an den Seiten
        x=-5.6; S+=turmkranz(x,v*11.6,12.4,2.7,.4)+wanne([(x-3.2,12.8,15.4,2.3,1.8),(x+1.4,12.8,15.6,2.5,1.8),(x+3.0,12.9,14.6,1.9,1.5)],'hell',cy=v*11.6)+rohr((x+2.6,v*11.6,14.0),(x+9.0,v*11.6,14.5),.30,'lauf',8)+[dreh((x+8.2,v*11.6,14.44),(1,0,.08),[(0,.3),(.1,.5),(1.2,.5),(1.3,.3)],'lauf',8)]
    S+=rohr((34.2,-2.2,9.8),(34.2,2.2,9.8),.9,'stahl',10)+V4((21.0,-6.0,12.66),(26.0,-5.0,12.15),(26.0,5.0,12.15),(21.0,6.0,12.66),st='era',aus=(.1,0,1),kachel=(2.0,1.6))
    # Aufbau: Bruecke in Stufen
    S+=wanne([(-28.0,12.6,17.4,8.4,7.8),(-9.6,12.6,17.4,8.4,7.8),(-7.6,12.6,16.2,7.4,6.8)],'sand')+wanne([(-22.0,17.4,21.6,5.6,5.0),(-11.4,17.4,21.6,5.6,5.0),(-10.0,17.4,20.6,5.0,4.4)],'hell')+quader(-15.6,-9.2,-6.6,6.6,21.6,22.0,'graugruen')+wanne([(-15.2,22.0,25.4,4.2,3.8),(-11.2,22.0,25.4,4.2,3.8),(-10.2,22.0,24.6,3.6,3.2)],'sand')
    S+=V4((-10.1,-3.4,22.9),(-10.1,3.4,22.9),(-10.5,3.1,24.5),(-10.5,-3.1,24.5),st='panzerglas',aus=(1,0,.2),dichte=1.2)+losung((-7.2,0,14.6),(1,0,.02),(0,0,1),11.0,2.4,'sieg')+reling([(-15.6,6.5),(-9.3,6.5),(-9.3,-6.5),(-15.6,-6.5)],22.0,1.3)
    for v in(1,-1):
        S+=V4((-14.8,v*4.18,22.9),(-11.3,v*4.18,22.9),(-11.3,v*3.95,24.5),(-14.8,v*3.95,24.5),st='panzerglas',aus=(0,v,.1))+losung((-17.6,v*8.22,15.0),(0,v,.12),(0,0,1),15.0,2.6,'mauer',dichte=1.3)+V4((-20.8,v*5.45,18.6),(-12.4,v*5.45,18.6),(-12.4,v*5.2,20.4),(-20.8,v*5.2,20.4),st='fenster',aus=(0,v,.1),n=5)+nebel(-10.4,v*6.2,18.0,v,5)+antenne(-26.6,v*6.6,17.4,12)
    for x,h in((-18.6,9.6),(-25.0,11.8)): z=21.6 if x>-20 else 17.4; S+=[dreh((x,0,z),(-.12,0,1),[(0,2.2),(h-1.6,1.9),(h-1.58,2.15),(h,2.15),(h,1.7)],'graugruen',18),dreh((x-.12*(h-2.4),0,z+h-2.6),(-.12,0,1),[(0,2.06),(.02,2.22),(1.0,2.2),(1.02,2.0)],'rot',18),scheibe((x-.12*h*.99,0,z+h-.3),(-.12,0,1),1.72,'schwarz',18)]
    S+=rohr((-13.4,0,25.4),(-13.8,0,35.0),.34,'stahl',6)+rohr((-13.6,-3.4,31.0),(-13.6,3.4,31.0),.16,'stahl',4)+[dreh((-12.8,0,28.6),(1,0,.2),[(0,.4),(.6,1.6),(1.0,2.0)],'antennenfeld',16,ref='innen'),dreh((-12.9,0,28.6),(1,0,.2),[(0,.4),(.6,1.65),(1.0,2.05)],'hell',16)]+fahne(-13.8,0,33.0,3.4,4.6,2.8)
    T=turmkranz(9,0,12.4,7.6,.9)+wanne([(-1.0,13.6,19.0,6.6,5.4),(1.0,13.4,20.2,8.2,6.2),(11.6,13.4,20.2,8.4,5.8),(18.4,13.8,16.6,5.6,4.4)],'sand',hinten='graugruen')+V4((12.4,-5.4,20.0),(17.6,-4.4,17.2),(17.6,4.4,17.2),(12.4,5.4,20.0),st='era',aus=(.5,0,1),kachel=(1.9,1.5))
    for v in(1,-1):
        T+=quader(2.6,5.4,v*6.4,v*9.4,18.0,19.6,'graugruen')+bayi((7.8,v*7.46,17.2),(0,v,.33),(0,0,1),3.2)+turmnr((1.4+1.8,v*7.36,16.4),(0,v,.30),(0,0,1),2.2,'061')+td(1.6,4.6,v*2.0,v*5.2,20.28)+luke(8.0,v*3.2,20.2,1.5)+visier(5.6,v*5.0,20.0,1.4)
        kb='BARREL01' if v>0 else 'BARREL02'; K[kb]=('TURRET',(15.6,v*2.6,16.4)); K[kb.replace('BARREL','MUZZLE')]=(kb,(44.0,v*2.6,18.8)); S+=[dreh((14.6,v*2.6,16.3),(1,0,.085),[(0,2.0),(2.6,1.9),(3.4,1.3)],'schwarz',14,knochen=kb)]+rohr125((15.6,v*2.6,16.4),(42.4,v*2.6,18.66),1.0,kb)+bremse((44.0,v*2.6,18.8),(1,0,.085),.95,kb)
    return S+an(T,'TURRET'),K
