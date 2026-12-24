"""Die fuenf Waffenteile fuer den Aufnahmepunkt ANBAU: Ursprung = Mitte der Aufnahmeplatte, Waffe zeigt nach +x, Muendung bei MUND."""
from fz_teile import *
MUND=(7.0,0,2.6)          # Ort des Muendungsfeuers vor allen fuenf Waffen
def sockel(st='rost',r=1.25):
    """gemeinsamer Fuss: Bremsscheibe eines Lastwagens mit Schrauben und zwei Wangen"""
    S=zyl((0,0,0),(0,0,1),.45,r,st,n=12)+dreh((0,0,.45),(0,0,1),[(0,r*.62),(.5,r*.50),(.5,.02)],'stahl',10)
    for i in range(6): q=i*math.pi/3; S+=schraube((r*.80*math.cos(q),r*.80*math.sin(q),.43),(0,0,1),.17)
    return S
def wangen(x,b,z0,z1,st,l=1.5):
    S=[]
    for v in(1,-1): S+=blech((x,v*b,(z0+z1)/2),(-v,0,0),(0,0,1),[(-l/2,-(z1-z0)/2),(l/2,-(z1-z0)/2),(l*.28,(z1-z0)/2),(-l*.28,(z1-z0)/2)],.22,st)+dreh((x,v*b,z1-.35),(0,v,0),[(0,.34),(.25,.30),(.27,.02)],'stahl',8,dichte=.6)
    return S
def kanone():
    """kurze Feldkanone: Wiege, Ruecklaufzylinder, geflickter Schild, Muendungsbremse"""
    z=2.6; S=sockel()+wangen(0,.85,.5,3.0,'sand')+kasten(-2.6,1.4,-.62,.62,z-.7,z+.7,'oliv',.2)+dreh((1.3,0,z),(1,0,0),[(0,.62),(.5,.58),(.55,.42),(2.4,.38),(2.42,.52),(2.75,.52),(2.77,.36),(4.3,.34),(4.35,.60),(5.05,.60),(5.1,.50),(5.4,.50)],'lauf',12)+scheibe((6.72,0,z),(1,0,0),.36,'schwarz',10,dichte=.5)+scheibe((6.70,0,z),(1,0,0),.50,'stahl',10,dichte=.5)
    S+=zyl((-1.6,0,z+.98),(1,0,0),4.2,.27,'stahl',n=8)+zyl((-3.3,0,z),(1,0,0),.8,.72,'stahl',n=10)+leitung([(-3.2,.5,z),(-3.5,1.1,z+.2),(-3.4,1.5,z+.6)],.10,'rost',4)
    r=np.random.default_rng(3)
    for v,st in((1,'gelb'),(-1,'rot')): S+=blech((1.55,v*1.55,z+.25),(0,1,-.0),(-.28,0,1),[(-1.0+.25*(v<0),-1.75),(1.0-.25*(v>0),-1.6),(1.0,.9-.5*(v>0)),(.55,1.75),(-.7,1.6),(-1.0,.9-.5*(v<0))],.18,st,ab=.6)
    return S+flick((1.70,1.5,z-.5),(0,1,0),(-.28,0,1),1.2,.9,'grau')+[t for y in(-2.05,-1.25,1.05,1.85) for t in stachel((1.0,y,z+1.75),(.0,0,1),.9,.16)]+rohr((1.42,-1.7,z+.1),(1.42,1.7,z+.1),.17,'rost',5)+kasten(-1.8,.2,.85,1.7,z-.55,z+.35,'oliv',.1)+fass_klein((-1.0,-1.35,z-.2))
def fass_klein(o,ax=(1,0,0)): return zyl(c(o)-c(ax)*.7,ax,1.4,.5,'rot',n=10)
def raketen():
    """zusammengeschweisster Kasten mit sechs Rohren, Raketenspitzen schauen heraus"""
    z=2.9; S=sockel()+wangen(-.4,1.75,.4,2.7,'rot',1.8)+kasten(-.9,.3,-1.7,1.7,.5,1.2,'rost'); T=kasten(-3.4,3.2,-1.75,1.75,z-1.25,z+1.25,'blau',.2,muster='streifen',achse=0,band=(-1.6,.35),zweit='weiss')
    for i in range(3):
        for j in(0,1):
            y,w=(i-1)*1.08,z-.56+1.12*j; T+=dreh((3.1,y,w),(1,0,0),[(0,.50),(.75,.50),(.75,.40),(.2,.40)],'stahl',12)+scheibe((3.32,y,w),(1,0,0),.42,'schwarz',10,dichte=.4)
            if (i,j)!=(2,1): T+=dreh((3.2,y,w),(1,0,0),[(0,.32),(.7,.32),(1.0,.27),(1.7,.02)],['rot','gelb','orange'][(i+j)%3],10,platten=99)
            T+=dreh((-3.35,y,w),(-1,0,0),[(0,.44),(.45,.50),(.45,.40),(.1,.36)],'lauf',10,dichte=.6)+scheibe((-3.5,y,w),(-1,0,0),.40,'russ',10,dichte=.5)
    for x in(-2.2,1.9): T+=leitung([(x,1.86,z-1.3),(x,1.86,z+1.36),(x,-1.86,z+1.36),(x,-1.86,z-1.3)],.12,'rost',4)
    T+=flick((-.2,1.80,z+.1),(-1,0,0),(0,0,1),1.7,1.3,'gelb')+flick((0,.5,z+1.30),(1,0,0),(0,1,0),1.8,1.4,'creme'); kippe(T,(0,0,z),6); return S+T
def laser():
    """erbeuteter Laser einer Paladin: helles, glattes Gehaeuse, Linsenkopf, Kuehlrippen, Kabel und Klebeband"""
    z=2.6; S=sockel()+wangen(0,1.0,.5,2.7,'gelb'); S+=zug([(-2.9,[(y*1.0,z+w) for y,w in _acht(.95,.85)]),(-2.3,[(y,z+w) for y,w in _acht(1.15,1.05)]),(1.7,[(y,z+w) for y,w in _acht(1.15,1.05)]),(2.4,[(y,z+w) for y,w in _acht(.8,.75)])],'weiss',ab=.12,misch=0,muster='streifen',achse=0,band=(1.0,.28),zweit='blau')
    S+=dreh((2.3,0,z),(1,0,0),[(0,.62),(2.0,.56),(2.05,.95),(2.6,1.05),(3.9,1.05),(4.2,.92)],'grau',16,ab=.1,platten=99)+scheibe((6.42,0,z),(1,0,0),.88,'linse',16,dichte=1.2)+ringrohr((6.5,0,z),(1,0,0),.92,.12,'stahl')
    for i in range(4): S+=dreh((2.6+.42*i,0,z),(1,0,0),[(0,.6),(.02,.86),(.16,.86),(.18,.6)],'kupfer' if i%2 else 'stahl',14,dichte=.5)
    for i in range(6): S+=kasten(-2.1+.55*i,-1.9+.55*i,-.85,.85,z+1.0,z+1.55,'stahl',.05,bild='rippe')
    S+=leitung(kurve([(-2.8,.4,z+.2),(-3.8,.9,z+.1),(-3.4,1.7,z-.9),(-1.4,1.4,z-1.6),(-.7,.6,z-2.0)]),.17,'schwarz',5)+leitung(kurve([(-2.8,-.4,z+.2),(-3.7,-.9,z-.3),(-2.6,-1.5,z-1.4),(-.9,-.8,z-1.9)]),.17,'rot',5)
    S+=kasten(-2.0,.4,1.1,1.95,z-.6,z+.7,'gelb',.12,muster='warnfeld',b=.5)+kasten(-1.1,.9,-1.95,-1.12,z-.4,z+.5,'grau',.1)
    return S+[Stueck([[( -1.25,1.18,z-.3),(-.9,1.18,z-.3)],[(-1.25,1.18,z+.5),(-.9,1.18,z+.5)]],'leuchte',('dir',0,1,0),farbe=(120,220,255))]
def _acht(b,h,f=.35): return [(b-f,-h),(b,-h+f),(b,h-f),(b-f,h),(-b+f,h),(-b,h-f),(-b,-h+f),(-b+f,-h)]
def gattling():
    """chinesische Revolverkanone: sechs lange Laeufe, gruene Haube mit Stern, Trommelmagazin, Gurt"""
    z=2.6; S=sockel()+wangen(-.2,.95,.5,2.7,'rost')
    for i in range(6): q=math.pi/3*i; y,w=.56*math.cos(q),z+.56*math.sin(q); S+=rohr((.6,y,w),(6.7,y,w),.22,'lauf',7,enden=False,bild='lauf')+scheibe((6.7,y,w),(1,0,0),.21,'schwarz',7,dichte=.5,bild='mund')
    for x in(1.5,3.6,6.0): S+=dreh((x,0,z),(1,0,0),[(0,.3),(.02,.90),(.36,.90),(.38,.3)],'stahl',14)
    S+=zyl((-2.6,0,z),(1,0,0),3.3,1.08,'gruen',n=14,ab=.25)+scheibe((-1.0,1.10,z),(0,1,0),.70,'stern',18,dichte=1.5)+scheibe((-1.0,-1.10,z),(0,-1,0),.70,'stern',18,dichte=1.5)+kasten(-2.0,.2,-.5,.5,z+.95,z+1.5,'gruen',.12)
    S+=zyl((-1.4,-2.7,z-.5),(1,0,0),1.5,1.15,'oliv','stahl',n=16)
    B=kurve([(-.65,-2.7,z+.6),(-.65,-2.1,z+1.35),(-.65,-1.3,z+1.35),(-.65,-.7,z+.95)],3); return S+[Stueck([[p-c((.35,0,0)),p+c((.35,0,0))] for p in B],'ladestreif',('dir',0,0,1),dichte=1.3)]+leitung([(-.4,-1.6,z-1.0),(-.3,-.9,z-1.3)],.2,'rost',5,enden=True)
def giftspritze():
    """Giftspritze: Fass, Handpumpe mit Rad, Schlauch, weiter Duesentrichter, der vorn tropft"""
    z=2.6; S=sockel()+wangen(.6,.75,.5,2.8,'gelb')+fass((-1.6,0,z-.35),(0,0,1),1.15,3.3,'gruen',1)+scheibe((-1.6,0,z+1.26),(0,0,1),.95,'gift',12)+ringrohr((-1.6,0,z+1.32),(0,0,1),1.0,.13,'rost',12)
    S+=zyl((0,0,z),(1,0,0),2.0,.72,'kupfer','stahl',n=12)+dreh((1.9,0,z),(1,0,0),[(0,.42),(2.2,.34),(2.25,.55),(2.5,.55),(2.55,.34),(3.4,.36),(4.6,.86),(4.62,.76),(3.6,.26)],'gelb',14,ab=.5,platten=99)+scheibe((5.7,0,z),(1,0,0),.45,'gift',12)
    S+=leitung(kurve([(-1.4,.9,z+1.0),(-.4,1.7,z+1.2),(.7,1.6,z+.6),(1.0,.6,z+.3)]),.24,'gummi',6)+leitung(kurve([(-1.0,-1.1,z-1.2),(.4,-1.6,z-1.0),(1.9,-1.0,z-.3),(2.5,-.3,z-.1)]),.2,'gruen',6)
    S+=ringrohr((.9,-1.0,z+.3),(0,1,0),.65,.10,'rot',12)+rohr((.9,-1.0,z+.95),(.9,-1.0,z-.35),.07,'rot',4)+rohr((.25,-1.0,z+.3),(1.55,-1.0,z+.3),.07,'rot',4)+rohr((.9,-.7,z+.3),(.9,-1.05,z+.3),.15,'stahl',6)
    return S+scheibe((-.44,0,z-.4),(1,0,0),.02,'gift',4)
WAFFEN=dict(KANONE=kanone,RAKETEN=raketen,LASER=laser,GATTLING=gattling,GIFT=giftspritze)
def anbau(K,eltern,o,f=1.):
    """legt den Aufnahmepunkt an und setzt alle fuenf Waffen darauf; -> {Mesh: Stuecke}"""
    o=c(o,float); K['ANBAU']=(eltern,tuple(o)); K['MUZZLEA']=('ANBAU',tuple(o+c(MUND)*f)); T={}
    for n,w in WAFFEN.items(): m=n+'01'; K[m]=('ANBAU',tuple(o)); S=w(); gross(S,(0,0,0),f); schieb(S,o); T[m]=an(S,m)
    return T
def aufnahme(o,r=1.45,**k):
    """immer sichtbare Aufnahme: Stahlring mit Loechern, liegt unter dem Sockel"""
    x,y,z=o; S=dreh((x,y,z-.5),(0,0,1),[(0,r*1.1),(.3,r*1.1),(.5,r),(.5,r*.6)],'stahl',14,**k)+scheibe((x,y,z-.08),(0,0,1),r*.62,'dunkel',12,**k)
    return S
