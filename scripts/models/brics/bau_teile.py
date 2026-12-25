"""Bauteile der BRICS-Gebaeude: Sechseckplatte, Gelaender, Leiter, Treppe, Luefter, Rohrbuendel, Container, Kisten, Lampenmast,
Fahne, Fachwerk, Klimageraet, Sperren, Tore, dazu Bresche und Schutt fuer die beschaedigten Zustaende. Alle liefern Listen von Stuecken."""
from bau_kit import *
class Bau:
    """Bauwerk: Stuecke, Knochen, Bewegungen, Lichter. sturz: {Gruppe: (Drehpunkt, (z,y,x) in Grad, Versatz)} fuer den Zustand E"""
    def __init__(B,name): B.name=name; B.S=[]; B.knochen={}; B.anim={}; B.licht=[]; B.sturz={}; B.masse=None
    def dazu(B,S,g=None,n=None,kn=None):
        if g: gruppe(S,g)
        if n: nur(S,n)
        if kn: an(S,kn)
        B.S+=S; return S
    def zustand(B,z):
        O=[]
        for s in B.S:
            if z not in s.nur: continue
            if z=='E' and s.gruppe in B.sturz: m,w_,v=B.sturz[s.gruppe]; R=dm(*w_); t=copy.copy(s); m=A_(m,float); t.P=(s.P-m)@R.T+m+A_(v,float); t.N=s.N@R.T; s=t
            O.append(s)
        return O
    def rauch(B,*P):
        for i,p in enumerate(P): B.knochen[f'SMOKE{i+1:02d}']=(p,None)
    def lampe(B,x,y,z,R=9.,f=(255,214,150),st=.5): B.licht.append((x,y,z,R,f,st))
def spiegel(S):
    """an der Ebene y=0 spiegeln"""
    O=[]
    for s in S: t=copy.copy(s); t.P=s.P*(1,-1,1); t.N=s.N*(1,-1,1); t.dreh=not s.dreh; O.append(t)
    return O
# ---------------------------------------------------------------- Platten, Kanten
def sechseckplatte(x,y,r,h,z=0.,oben='hexbeton',seite='beton',a0=30,fase=.35,sy=1.,**k):
    U=eck(r,6,a0,x,y,1,sy); V=eck(r-fase*1.15,6,a0,x,y,1,sy); return koerper([(U,z),(U,z+h-fase),(V,z+h)],[seite,seite])+flaeche(V,z+h,oben,**k)
def platte(U,h,z=0.,oben='hexbeton',seite='beton',fase=.3,**k):
    U=A_(U,float); m=U.mean(0); d=U-m; V=m+d*(1-fase*1.2/np.linalg.norm(d,axis=1,keepdims=True)); return koerper([(U,z),(U,z+h-fase),(V,z+h)],[seite,seite])+flaeche(V,z+h,oben,**k)
def sechseckluke(x,y,z,r=2.2,farbe='gruen',a0=30):
    """Panzerluke: Suellrand, Deckel, Griff, Scharniere"""
    S=koerper([(eck(r*1.18,6,a0,x,y),z),(eck(r*1.12,6,a0,x,y),z+.5)],'glattstahl','glattstahl')+koerper([(eck(r,6,a0,x,y),z+.5),(eck(r*.96,6,a0,x,y),z+.95)],'glattstahl','stahl',farbe=farbe)
    return S+stab((x-r*.4,y,z+1.25),(x+r*.4,y,z+1.25),.1,'metall')+kiste((x-r*.4,y,z+1.1),(.16,.16,.4),'metall')+kiste((x+r*.4,y,z+1.1),(.16,.16,.4),'metall')+kiste((x,y+r*.95,z+.8),(r*.9,.5,.5),'metall')
# ---------------------------------------------------------------- Gelaender, Leitern, Treppen
def gelaender(L,h=2.6,zu=False,teil=3.6,r=.13,farbe='gelb',fuss=True):
    L=[A_(p,float) for p in L]; L=L+[L[0]] if zu else L; O=[]; k=dict(farbe=farbe)
    for i,(a,b) in enumerate(zip(L,L[1:])):
        d=np.linalg.norm(b-a); n=max(1,round(d/teil)); O+=stab(a+(0,0,h),b+(0,0,h),r,'metall',4,**k)+stab(a+(0,0,h*.55),b+(0,0,h*.55),r*.75,'metall',4,**k)
        if fuss: q=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])); O+=[] if abs(a[2]-b[2])>.01 else kiste((a+b)/2+(0,0,.28),(d,.08,.42),'metall',z=q,seiten='yYZ',**k)
        O+=[s for j in range(n+(i==len(L)-2 and not zu)) for s in stab(a+(b-a)*j/n,a+(b-a)*j/n+(0,0,h),r,'metall',4,**k)]
    return O
def leiter(p,h,ri=(1,0),b=1.5,korb=True,farbe='zink'):
    """senkrechte Leiter an einer Wand; ri zeigt von der Wand weg"""
    p=A_(p,float); r=A_((*ri,0.)); r/=np.linalg.norm(r); t=A_((-r[1],r[0],0.)); o=p+r*.7; O=[]; k=dict(farbe=farbe)
    for v in(-1,1): O+=stab(o+t*v*b/2,o+t*v*b/2+(0,0,h),.12,'metall',4,**k)+[s for z in np.arange(1.5,h,5.) for s in stab(p+t*v*b/2+(0,0,z),o+t*v*b/2+(0,0,z),.09,'metall',4)]
    O+=[s for z in np.arange(.8,h,1.15) for s in stab(o-t*b/2+(0,0,z),o+t*b/2+(0,0,z),.08,'metall',3,**k)]
    if korb and h>9:
        w_=np.radians(np.linspace(-90,90,6)); Q=lambda z:[o+t*math.sin(a)*b*.72+r*math.cos(a)*1.5+(0,0,z) for a in w_]
        for z in np.arange(6.,h+1.5,2.4): q=Q(z); O+=[s for a,c in zip(q,q[1:]) for s in stab(a,c,.09,'metall',3,**k)]
        q0,q1=Q(6.),Q(6+2.4*math.floor((h+1.4-6)/2.4)); O+=[s for a,c in list(zip(q0,q1))[1:-1] for s in stab(a,c,.07,'metall',3,**k)]
    return O
def treppe(p,l,h,b,dreh=0,stil='riffel',farbe='gruen',gel=True):
    """steigt ab p in Richtung dreh um h auf der Laenge l"""
    n=max(2,round(h/.95)); O=[]
    for i in range(n): O+=kiste(((i+.5)*l/n,0,(i+1)*h/n-.12),(l/n*1.05,b,.24),stil,seiten='xXyYZz',farbe=farbe)
    for v in(-1,1):
        q=math.degrees(math.atan2(h,l)); O+=kiste((l/2,v*b/2,h/2-.25),(math.hypot(l,h),.22,.8),'glattstahl',y=-q,farbe=farbe)
        if gel: O+=gelaender([(0,v*b/2,.4),(l,v*b/2,h)],2.5,teil=4.,fuss=False)
    return leg(O,p,dreh)
def steg(a,b,br=3.4,gel=(1,1),dick=.5):
    """Laufsteg aus Gitterrost"""
    a,b=A_(a,float),A_(b,float); L=np.linalg.norm(b-a); q=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])); O=kiste((L/2,0,-dick/2),(L,br,dick),'gitter',stile={'y':'glattstahl','Y':'glattstahl','z':'tief'},lokal=1)
    for v,g in zip((-1,1),gel): O+=gelaender([(0,v*br/2,0),(L,v*br/2,0)]) if g else []
    return leg(O,a,q)
# ---------------------------------------------------------------- Stahlbau
def fachwerk(a,b,br,h=None,n=None,r=.2,farbe='gruen',stil='glattstahl',seiten=4):
    """Gittertraeger von a nach b mit vier Gurten, Pfosten und Diagonalen"""
    h=h or br; a,b=A_(a,float),A_(b,float); d=b-a; L=np.linalg.norm(d); d/=L; q=A_((0,0,1.)) if abs(d[2])<.9 else A_((1.,0,0)); e=np.cross(q,d); e/=np.linalg.norm(e); f=np.cross(d,e); n=n or max(2,round(L/br)); E=[(-1,-1),(1,-1),(1,1),(-1,1)]; P=lambda t,i:a+d*L*t+e*E[i%4][0]*br/2+f*E[i%4][1]*h/2; O=[]; k=dict(farbe=farbe)
    for i in range(4): O+=stab(P(0,i),P(1,i),r,stil,4,**k)
    for j in range(n+1): O+=[s for i in range(4) for s in stab(P(j/n,i),P(j/n,i+1),r*.62,stil,4,**k)]
    for j in range(n): O+=[s for i in range(4) for s in(stab(P(j/n,i),P((j+1)/n,i+1),r*.55,stil,3,**k) if (i+j)%2 else stab(P(j/n,i+1),P((j+1)/n,i),r*.55,stil,3,**k))]
    return O
def itraeger(a,b,h=1.4,br=1.,farbe='gruen',stil='glattstahl'):
    """Doppel-T-Traeger"""
    a,b=A_(a,float),A_(b,float); d=b-a; L=np.linalg.norm(d); z=math.degrees(math.atan2(d[1],d[0])); y=-math.degrees(math.asin(d[2]/L)); O=[]
    for v in(-1,1): O+=kiste((L/2,0,v*(h/2-.12)),(L,br,.24),stil,farbe=farbe)
    return leg(O+kiste((L/2,0,0),(L,.24,h-.4),stil,seiten='yY',farbe=farbe),a,z,y)
def stuetze(x,y,z,h,b=1.,farbe='gruen'):
    """Stahlstuetze mit Fussplatte und Knotenblechen"""
    O=auf(x,y,z,b*2.,b*2.,.3,'metall')+auf(x,y,z+.3,b*.35,b,h-.3,'glattstahl',seiten='xXyY',farbe=farbe)
    for v in(-1,1): O+=auf(x+v*b*.45,y,z+.3,b*.2,b,h-.3,'glattstahl',seiten='xXyY',farbe=farbe)
    return O
# ---------------------------------------------------------------- Technik
def luefter(r,h=2.4,blaetter=7,farbe='hell',warn=False):
    """liegender Turbinenluefter: (fester Kranz, drehender Teil um z durch 0,0,h*.55)"""
    R=r*1.10; F=drehk((0,0,0),(0,0,1),[(0,R+.5),(.5,R+.5),(.5,R),(h-.3,R),(h,R+.35),(h,r),(h*.2,r)],'glattstahl',20,glatt=False,farbe=farbe)+scheibe((0,0,h*.22),(0,0,1),r,'schwarz',20)
    for i in range(3): a=math.pi*i/3; c,s=math.cos(a)*r,math.sin(a)*r; F+=stab((-c,-s,h*.34),(c,s,h*.34),.18,'metall')
    F+=[s for i in range(6) for s in kiste(((R+.1)*math.cos(i*math.pi/3),(R+.1)*math.sin(i*math.pi/3),h*.5),(.7,.5,h*.92),'glattstahl',z=i*60,farbe='dunkel')]
    D=drehk((0,0,h*.42),(0,0,1),[(0,r*.24),(h*.34,r*.24),(h*.50,r*.12)],'glattstahl',10,farbe='bronze')+scheibe((0,0,h*.92),(0,0,1),r*.12,'metall',10)
    for i in range(blaetter):
        a=2*math.pi*i/blaetter; P=[]
        for q in(.2,.56,.90): b=.30*r*(.8+.4*q); t=math.radians(38-20*q); P.append([(q*r,-b*math.cos(t),h*.55-b*math.sin(t)),(q*r,b*math.cos(t),h*.55+b*math.sin(t))])
        D+=leg(blatt(P,'metall',.10,farbe=(188,186,170) if i else 'gelb'),z=math.degrees(a))
    return F,D
def drehung(n,runden=1,achse=(0,0,1)):
    """n Bilder, nahtlos: Bild n waere wieder Bild 0"""
    return [('Q',[tuple(math.sin(math.pi*runden*i/n)*c for c in achse)+(math.cos(math.pi*runden*i/n),) for i in range(n)])]
def klima(a=5.,b=4.,h=2.8,farbe='grau'):
    """Klimageraet: Sockel, Lamellen, zwei Luefterkoerbe, Rohranschluss"""
    O=[s for x in(-1,1) for s in kiste((x*a*.35,0,.2),(.4,b,.4),'glattstahl',farbe='dunkel')]+kiste((0,0,.4+h/2),(a,b,h),'lamelle',stile={'Z':'glattstahl','x':'glattstahl'},farbe=farbe,lokal=1); n=2 if a>b*1.1 else 1
    for i in range(n): x=(i-(n-1)/2)*a/n; O+=drehk((x,0,.4+h),(0,0,1),[(0,b*.36),(.5,b*.36)],'metall',12)+scheibe((x,0,h+.75),(0,0,1),b*.36,'gitter',12)
    return O+rohrzug([(-a/2,b*.2,1.6),(-a/2-1.,b*.2,1.6),(-a/2-1.,b*.2,0)],.24,'rohr',6)
def lueftungshaube(r=.8,h=2.2,farbe='zink'): return drehk((0,0,0),(0,0,1),[(0,r*1.25),(.3,r*1.25),(.3,r*.75),(h*.6,r*.75)],'metall',10,farbe=farbe)+drehk((0,0,h*.62),(0,0,1),[(0,r*1.35),(h*.12,r*1.35),(h*.38,r*.2)],'metall',10,farbe=farbe,glatt=False)
def rohrbuendel(L,n=3,r=.5,ab=1.4,farben=('zink','gelb','gruen'),quer=(0,1),**k):
    """n Rohre nebeneinander entlang L; Bogen liegen parallel"""
    q=A_((*quer,0.)); return [s for i in range(n) for s in rohrzug([A_(p,float)+q*(i-(n-1)/2)*ab for p in L],r,'rohr',8,farbe=farben[i%len(farben)],**k)]
def rohrjoch(x,y,h,b=5.,achse='y'):
    """Portalstuetze einer Rohrbruecke"""
    O=stuetze(-b/2,0,0,h,.8)+stuetze(b/2,0,0,h,.8)+itraeger((-b/2-1,0,h+.5),(b/2+1,0,h+.5),1.,.9)+stab((-b/2,0,h*.25),(b/2,0,h*.85),.14,'glattstahl')+stab((b/2,0,h*.25),(-b/2,0,h*.85),.14,'glattstahl'); return leg(O,(x,y,0),90 if achse=='y' else 0)
def schieber(p,r=.9,farbe='rot'):
    """Handrad auf einem Rohr"""
    x,y,z=p; O=drehk((x,y,z),(0,0,1),[(0,.28),(1.2,.28)],'metall',6); w_=np.linspace(0,2*math.pi,9); P=[(x+r*math.cos(a),y+r*math.sin(a),z+1.2) for a in w_]; return O+[s for a,b in zip(P,P[1:]) for s in stab(a,b,.12,'glattstahl',4,farbe=farbe)]+stab(P[0],P[4],.08,'metall')+stab(P[2],P[6],.08,'metall')
def antenne(x,y,z,h,r=.14): return drehk((x,y,z),(0,0,1),[(0,.4),(.8,.4),(.8,r),(h*.5,r),(h,r*.4)],'metall',6)+stab((x-1,y,z+h*.72),(x+1,y,z+h*.72),.07,'metall')+stab((x,y-1.4,z+h*.6),(x,y+1.4,z+h*.6),.07,'metall')
def schuessel(r=2.6,neig=40):
    """Satellitenschuessel auf Dreibein, blickt nach +x oben"""
    O=drehk((0,0,0),(0,0,1),[(0,r*.32),(.3,r*.32),(.3,.3),(r*.7,.3)],'metall',8); D=drehk((0,0,0),(1,0,0),[(0,.2),(r*.10,r*.45),(r*.30,r*.8),(r*.52,r)],'glattstahl',16,aus='innen',farbe=(206,204,192))+drehk((-.1,0,0),(1,0,0),[(0,.25),(r*.10,r*.47),(r*.30,r*.82),(r*.52,r*1.02)],'glattstahl',16,farbe=(170,170,158))
    for a in(90,210,330): q=math.radians(a); D+=stab((r*.5,r*.95*math.cos(q),r*.95*math.sin(q)),(r*1.1,0,0),.08,'metall',3)
    D+=kiste((r*1.1,0,0),(.5,.5,.5),'glattstahl',farbe='dunkel'); return O+leg(D,(0,0,r*.95),y=-neig)
# ---------------------------------------------------------------- Lagergut
def container(l=16.,farbe='gruen',b=6.4,h=6.8,tuer=1):
    """Frachtcontainer: Trapezblech, Rahmen, Eckbeschlaege, Tuer; Mitte unten in 0"""
    O=kiste((0,0,h/2+.1),(l-.5,b-.4,h-.5),'container',stile={'X' if tuer>0 else 'x':'tuerblatt'},seiten='xXyYZ',farbe=farbe,lokal=0)
    for x in(-1,1):
        for y in(-1,1): O+=kiste((x*(l/2-.24),y*(b/2-.22),h/2),(.48,.44,h),'glattstahl',seiten='xXyY',farbe=farbe)+[s for z in(.35,h-.35) for s in kiste((x*(l/2-.3),y*(b/2-.27),z),(.72,.66,.72),'metall',seiten='xXyYZ',farbe=(120,118,108))]
    for y in(-1,1): O+=[s for z in(.3,h-.22) for s in kiste((0,y*(b/2-.16),z),(l-1,.34,.5),'glattstahl',seiten='yYZ',farbe=farbe)]
    for x in(-1,1): O+=[s for z in(.3,h-.22) for s in kiste((x*(l/2-.16),0,z),(.34,b-1,.5),'glattstahl',seiten='xXZ',farbe=farbe)]
    return O
def holzkiste(a=3.,b=3.,h=2.6): return kiste((0,0,h/2),(a,b,h),'kistenholz',seiten='xXyYZ')
def munkiste(a=3.4,b=1.8,h=1.5,farbe='oliv'): return kiste((0,0,h/2),(a,b,h),'munkiste',seiten='xXyYZ',farbe=farbe)+[s for v in(-1,1) for s in kiste((v*(a/2+.08),0,h*.6),(.16,.7,.2),'metall')]
def palette(a=4.,b=3.6): return [s for y in(-1,0,1) for s in kiste((0,y*b*.42,.25),(a,.4,.4),'holz',seiten='xXyY')]+kiste((0,0,.55),(a,b,.2),'holz',seiten='xXyYZ')
def fass(farbe='gruen',r=1.05,h=3.): return drehk((0,0,0),(0,0,1),[(0,r),(h*.33,r),(h*.35,r*1.06),(h*.37,r),(h*.64,r),(h*.66,r*1.06),(h*.68,r),(h,r)],'glattstahl',12,farbe=farbe)+scheibe((0,0,h-.08),(0,0,1),r*.94,'glattstahl',12,farbe=farbe)
def stapel(seed,farbe='oliv'):
    """Palette mit Kisten"""
    r=np.random.default_rng(seed); O=palette(5.,4.2); z=.65
    if seed%3==0: O+=[s for i in(-1,1) for s in leg(holzkiste(2.3,3.6,2.4),(i*1.2,0,z),r.uniform(-3,3))]+leg(holzkiste(2.3,3.2,2.),(-1.,.1,z+2.4),6)
    elif seed%3==1: O+=[s for j in range(3) for i in(-1,1) for s in leg(munkiste(3.9,1.8,1.4,farbe),(0,i*1.,z+j*1.42),r.uniform(-3,3)) if j<2 or i>0]
    else: O+=[s for x in(-1.2,1.2) for y in(-1.1,1.1) for s in leg(fass(('gruen','blau','dunkel','oliv')[int(r.integers(4))]),(x,y,z))]
    return O
def sperre(l=7.,h=2.8,warn=False): return zug([(-1.1,0),(1.1,0),(1.1,.5),(.5,1.2),(.32,h),(-.32,h),(-.5,1.2),(-1.1,.5)],-l/2,l/2,'warn' if warn else 'beton',offen=(0,),**({} if warn else dict(glatt_=1)))+[s for v in(-1,1) for s in rohrzug([(0,v*l*.3-.5,h-.1),(0,v*l*.3-.5,h+.4),(0,v*l*.3+.5,h+.4),(0,v*l*.3+.5,h-.1)],.09,'metall',4)]
def poller(x,y,h=2.6,z=.3): return drehk((x,y,z),(0,0,1),[(0,.55),(h,.55),(h+.3,.35)],'warn',8,breit=1.2)+scheibe((x,y,z+h+.3),(0,0,1),.35,'warn',8)
# ---------------------------------------------------------------- Licht, Fahnen, Tore
def lampenmast(B,x,y,h=17.,dreh=0,koepfe=2,z=.3,R=11.,g=None):
    """Flutlichtmast: Betonfuss, Rohr, Ausleger, Leuchten; traegt sein Nachtlicht ein"""
    O=koerper([(eck(1.5,6),0),(eck(1.2,6),1.4)],'beton','beton',glatt_=1)+drehk((0,0,1.4),(0,0,1),[(0,.42),(h-1.4,.24)],'metall',8)+kiste((.5,0,4.),(.5,.8,1.6),'glattstahl',farbe='grau')
    for i in range(koepfe):
        v=(i-(koepfe-1)/2)*2.4; O+=stab((0,v,h-.4),(1.6,v,h),.14,'metall')+leg(kiste((0,0,0),(1.5,1.7,.7),'glattstahl',stile={'z':'lampe'},farbe='dunkel'),(2.2,v,h),y=22)
    if koepfe>1: O+=stab((0,-1.5*(koepfe-1),h-.4),(0,1.5*(koepfe-1),h-.4),.16,'metall')
    a=math.radians(dreh); B.lampe(x+math.cos(a)*5,y+math.sin(a)*5,z,R); B.lampe(x+math.cos(a)*2.2,y+math.sin(a)*2.2,z+h-.6,2.6,st=.8); return B.dazu(leg(O,(x,y,z),dreh),g)
def fahne(B,i,x,y,z,h=19.,b=7.5,t=4.6,zeichen_=False):
    """Mast mit Fahne in Spielerfarbe an eigenem Knochen (weht sanft)"""
    O=koerper([(eck(1.1,6,0,x,y),z),(eck(.85,6,0,x,y),z+.7)],'beton','beton',glatt_=1)+drehk((x,y,z+.7),(0,0,1),[(0,.26),(h-.7,.15)],'metall',8,farbe=(196,196,190))+drehk((x,y,z+h),(0,0,1),[(-.3,.05),(-.1,.34),(.2,.34),(.45,.05)],'bronze',8); B.dazu(O,n='HDE'); kn=f'FAHNE{i:02d}'; B.knochen[kn]=((x,y,z+h-.4),None)
    u=np.linspace(0,1,9); P=A_([[(x-.0,y,0)+A_((-math.sin(.9*0),0,0)) if 0 else (x+.15+q*b*.94,y+.85*q*math.sin(q*6.6+.4*i)+.12*v*q,z+h-.5-t*(1-v)-.55*q*q) for v in(0.,.5,1.)] for q in u]); B.dazu(blatt(P,'fahne',.06),n='HD',kn=kn)
    P2=A_([[(x+.2+.5*math.sin(v*5+q*4)+.35*q,y+.7*math.cos(v*4)*q,z+h-.5-(t+4)*(1-v)*(.6+.4*q)) for v in(0.,.3,.6,1.)] for q in(0,.5,1.)]); B.dazu(blatt(P2,'fahne',.06),n='E')
def tuer(p,ri,b=4.,h=7.6,farbe='dunkel',dach=True):
    """Stahltuer mit Zarge, Vordach und Lampe; p unten Mitte auf der Wand"""
    a=math.degrees(math.atan2(ri[1],ri[0])); O=kiste((.12,0,h/2),(.24,b,h),'tuer',seiten='XyYZ',farbe=farbe,lokal=1)
    for v in(-1,1): O+=kiste((.3,v*(b/2+.25),h/2),(.6,.5,h+.4),'glattstahl',farbe='gruen')
    O+=kiste((.3,0,h+.3),(.6,b+1,.6),'glattstahl',farbe='gruen')+kiste((.8,0,.18),(1.8,b+.6,.36),'gitter',lokal=1)
    if dach: O+=leg(kiste((1.3,0,0),(2.8,b+1.8,.3),'stahl',bolzen=0),(0,0,h+1.3),y=6)+[s for v in(-1,1) for s in stab((.1,v*b*.5,h+2.8),(2.4,v*b*.5,h+1.2),.1,'metall')]
    return leg(O,p,a)
def tor(p,ri,b=14.,h=11.,teile=True):
    """Fahrzeugtor: tiefer Rahmen, Panzerlamellen, Warnkanten, Laufschiene"""
    a=math.degrees(math.atan2(ri[1],ri[0])); O=kiste((.12,0,h/2),(.24,b,h),'tor',seiten='X',eigen=1)
    for v in(-1,1): O+=kiste((-.1,v*(b/2+.7),h/2),(2.2,1.4,h+1.2),'stahl',farbe='hell')+kiste((1.02,v*(b/2+.35),h*.42),(.12,.7,h*.84),'warn',seiten='XyYZ')
    O+=kiste((-.1,0,h+.9),(2.2,b+2.8,1.8),'stahl',farbe='hell')+[s for v in(-.3,.3) for s in kiste((1.2,v*b,h+.9),(.5,1.6,.7),'glattstahl',stile={'X':'lampe'},farbe='dunkel')]
    return leg(O,p,a)
# ---------------------------------------------------------------- Zerstoerung
def brocken(r,g,stil='bruch'):
    """kantiges Betonstueck"""
    a,b,h=g*r.uniform(.7,1.6),g*r.uniform(.6,1.2),g*r.uniform(.4,.9); O=kiste((0,0,0),(a,b,h),stil,stile={'Z':'beton'} if r.random()<.5 else {},glatt_=1) if stil=='bruch' else kiste((0,0,0),(a,b,h),stil); q=r.uniform(.72,1.,(8,)); 
    for s in O: k=((s.P>0)@A_((1,2,4))).astype(int); s.P=s.P*q[k][...,None]
    return leg(O,(0,0,h*.3),r.uniform(0,360),r.uniform(-25,25),r.uniform(-25,25))
def schutt(x,y,r_,h,seed,sx=1.,sy=1.,z=.3,stahl=True,n=None):
    """Schutthaufen: Huegel, Brocken, Bewehrungseisen"""
    r=np.random.default_rng(seed); W=14; R=5; w_=np.linspace(0,2*math.pi,W+1); f=r.uniform(.75,1.2,(R,W)); P=[]
    for i in range(R): t=(i/(R-1)); q=np.r_[f[i],f[i,0]]; ho=h*(1-t)**1.3*(q*0+1 if i==0 else q); P.append(np.stack([x+r_*t*sx*np.cos(w_)*(q if i else 1),y+r_*t*sy*np.sin(w_)*(q if i else 1),z+ho],1))
    O=[Stueck(P,'schutt',(0,0,1),zu=True,glatt=False,eigen=1)]
    for _ in range(n or int(5+r_*1.7)): a,t=r.uniform(0,6.3),r.uniform(.1,1.15); g=r.uniform(.8,2.4)*(1.1-.4*t); O+=leg(brocken(r,g),(x+r_*t*sx*math.cos(a),y+r_*t*sy*math.sin(a),z+h*max(0,1-t)**1.3*.95))
    if stahl:
        for _ in range(int(3+r_*.5)): a,t=r.uniform(0,6.3),r.uniform(.1,.8); p=A_((x+r_*t*sx*math.cos(a),y+r_*t*sy*math.sin(a),z+h*(1-t)*.8)); q=p+(r.uniform(-1.4,1.4),r.uniform(-1.4,1.4),r.uniform(1.6,3.4)); O+=rohrzug([p,q,q+(r.uniform(-1.6,1.6),r.uniform(-1.6,1.6),r.uniform(-.4,1.))],.09,'kabel',4)
    return O
def bresche(p,n,R,seed,hoch=1.):
    """Einschlagloch: dunkler Durchbruch, aufgeworfener Rand aus Bruchstuecken, Bewehrung"""
    r=np.random.default_rng(seed); p=A_(p,float); n=A_(n,float); n/=np.linalg.norm(n); e=np.cross((0,0,1.),n) if abs(n[2])<.9 else A_((1.,0,0)); e/=np.linalg.norm(e); f=np.cross(n,e); k=13; w_=np.arange(k)*2*math.pi/k; ra=R*r.uniform(.68,1.12,k); Q=lambda m,o:[p+n*o+m*ra[i]*(math.cos(w_[i])*e+hoch*math.sin(w_[i])*f) for i in range(k)]; O=flaeche(Q(1.,.12),0,'schwarz',n,eigen=1); a,b,c_=Q(.98,.14),Q(1.10,.42),Q(1.34,.06)
    for i in range(k):
        j=(i+1)%k
        for u,v in((a,b),(b,c_)): O.append(Stueck([[u[i],v[i]],[u[j],v[j]]],'bruch',n+(p-u[i])*(.4/R if u is a else -.4/R)))
    for _ in range(int(3+R)): i=r.integers(k); q=A_(Q(.9,.1)[i]); m=p+(q-p)*.45+n*r.uniform(.6,1.6); O+=rohrzug([q,(q+m)/2+n*.3,m],.08,'kabel',3)
    return O
def blechloch(p,n,R,seed,hoch=1.):
    """Einschlag in Stahl oder Wellblech: aufgerissener Blechrand statt Betonbruch, keine Bewehrung"""
    O=[s for s in bresche(p,n,R,seed,hoch) if s.stil!='kabel']
    for s in O:
        if s.stil=='bruch': s.stil='glattstahl'; s.k={'farbe':(98,95,82)}
    return O
def trichter(p,n,R,seed):
    """Granattrichter in Erde: dunkle Mulde, aufgeworfener Erdrand"""
    O=[s for s in bresche(p,n,R,seed) if s.stil!='kabel']
    for s in O: s.k={**s.k,'farbe':(58,46,32) if s.stil=='schwarz' else (124,104,70)}; s.stil='tief'
    return O
