"""Fahrzeuge B: Kampfbus, Feuerlaster, Flakwagen"""
from fz_anbau import *
V4=viereck
def loch(o,u,v,w,h,st='schwarz',**k): return blech(o,u,v,[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],.05,st,**k)
# ================================================================ Kampfbus
def bus():
    """Reisebus mit rundem Dach: Fenster zugeschweisst bis auf Schiessscharten, Falttuer, Hecktor, Dachplattform mit Gelaender"""
    zp=16.4; K=kn(SMOKE01=('CHASSIS',(-19.0,4.6,17.6)),SMOKE02=('CHASSIS',(-19.0,-4.6,17.6)),EXITSTART01=('CHASSIS',(-14,0,3.5)),EXITEND01=('CHASSIS',(-26,0,0))); r=np.random.default_rng(6)
    S=raeder(K,(12.6,-9.6,-15.2),5.75,2.9,2.4,('creme','rot','gelb','tuerkis')); q=lambda f=1.,b=3.2,t=0.:[(-6.0*f,b),(-6.35*f,8.4),(-6.15*f,12.6-t),(-5.2*f,14.6-t*1.4),(-3.0*f,15.5-t*1.6),(0,15.7-t*1.6)]
    P=lambda *a:(lambda L:L+[(-y,z) for y,z in L[-2::-1]])(q(*a)); m=dict(muster='zweiton',ton=(8.6,'creme'),ab=.36,misch=.10)
    S+=zug([(-19.6,P(.94,3.8,.5)),(-18.6,P(1.,3.2)),(-6,P()),(6,P()),(17.6,P()),(19.4,P(.96,3.4,.5)),(20.5,[(y,min(z,9.0+.04*(z-9))) for y,z in P(.86,3.8,0)])],'tuerkis',**m)
    S+=kasten(-19,19,-2.4,2.4,2.4,3.6,'rostdunkel')+[t for x in(12.6,-9.6,-15.2) for t in rohr((x,-5,2.9),(x,5,2.9),.5,'rost',7,enden=False)]
    for v in(1,-1):
        for x in(12.6,-9.6,-15.2): S+=[Flaeche([(x+3.35*math.cos(w),v*(6.12+.29*math.sin(w)),3.0+3.35*math.sin(w)) for w in np.linspace(0,math.pi,11)],'schwarz',(0,v,0),dichte=.4)]+bogenblech(x,v,6.0,7.15,3.0,3.55,'rost',0,180,9)
        # Fensterreihe: Platten mit Scharten, zwei Gitterfenster
        for i in range(8):
            x=14.6-4.1*i; y=v*6.36; n=(-v,0,0); o=(0,-v*.05,1)
            if v<0 and i==0: continue
            K[f"FIREPOINT{(i if v<0 else 7+i):02}"]=('CHASSIS',(x,v*6.9,10.7))
            if (i+(v>0))%4==1: S+=V4((x-1.7,v*6.34,9.3),(x+1.7,v*6.34,9.3),(x+1.7,v*6.24,12.2),(x-1.7,v*6.24,12.2),'glas',(0,v,0),dichte=1.2)+[t for d in(-1.2,-.4,.4,1.2) for t in rohr((x+d,v*6.5,9.1),(x+d,v*6.4,12.4),.12,'rost',4)]+rohr((x-1.8,v*6.5,10.7),(x+1.8,v*6.5,10.7),.12,'rost',4)
            else: S+=blech((x,y,10.75),n,o,zacken(3.7,3.4,r,.09,.4),.2,['rost','oliv','well','rot','gelb','blau','rost','creme'][(i*3+(v>0)*2)%8],ab=.6)+loch((x,v*6.44,10.75),n,o,1.9,.42,dichte=.5)+blech((x,v*6.62,11.15),n,(0,v*.5,1),[(-1.2,-.12),(1.2,-.12),(1.2,.18),(-1.2,.18)],.08,'stahl')+schraube((x-1.4,v*6.4,12.0),(0,v,0))+schraube((x+1.4,v*6.4,9.5),(0,v,0))
        S+=farbtafel((3.6,v*6.42,6.4),(-v,0,0),(0,v*.06,1),7.6,2.8)+blech((-2.8,v*6.36,6.3),(-v,0,0),(0,v*.06,1),eck(3.6,3.6),.12,'schild',farbe='creme',dichte=1.3)+flick((-6.2,v*6.30,5.6),(-v,0,0),(0,v*.06,1),2.0,2.6,'well',r)
        S+=rohr((8.8,v*6.5,4.0),(-5.6,v*6.5,4.0),.22,'rost',6)+gliederkette(durchhang((8.0,v*6.75,8.5),(1.0,v*6.75,8.5),.9)+durchhang((1.0,v*6.75,8.5),(-5.6,v*6.75,8.5),.9)[1:],.8,.13)
        S+=lampe((20.6,v*4.3,5.4),.72)+lampe((20.5,v*2.7,5.2),.5)+leitung([(19.0,v*5.4,13.4),(20.6,v*6.8,13.6),(20.7,v*7.0,12.2)],.12,'rost',5)+kasten(20.4,20.8,v*6.5-.55,v*6.5+.55,10.4,12.4,'rost',.1)
        S+=auspuff([(-18.6,v*4.6,5.0),(-20.4,v*4.6,5.4),(-20.5,v*4.6,8),(-20.4,v*4.6,15.6),(-20.9,v*4.6,16.8)],.5)
    # Falttuer vorn rechts, offen stehendes Blech, Trittstufe
    S+=blech((15.6,-6.42,7.7),(1,0,0),(0,.03,1),eck(4.4,8.6,.4),.22,'rot',ab=.5,platten=2.4)+rohr((15.6,-6.62,3.7),(15.6,-6.5,11.9),.12,'rost',4)+[t for x in(14.6,16.6) for t in V4((x-.75,-6.60,8.6),(x+.75,-6.60,8.6),(x+.75,-6.50,11.4),(x-.75,-6.50,11.4),'gitter',(0,-1,0))]+kasten(13.8,17.4,-7.6,-6.2,3.0,3.3,'riffel',.06)
    # Front: geteilte Scheibe mit Lamellen, Kuehler, Schaedel, Stosstange
    for v in(1,-1):
        S+=V4((19.78,v*.25,13.6),(20.58,v*.25,9.35),(20.58,v*5.0,9.35),(19.85,v*4.7,12.7),'glas',(1,0,.2),dichte=1.3)
        for i in range(4): x=20.0+.19*i; S+=blech((x+.12,v*2.6,12.9-.98*i),(0,1,0),(-.6,0,1),[(-2.45,-.22),(2.45,-.22),(2.45,.22),(-2.45,.22)],.10,['rost','stahl'][i%2])
    S+=rohr((19.6,0,14.2),(20.7,0,8.9),.25,'rost',5)+blech((20.66,0,6.9),(0,1,0),(0,0,1),eck(4.4,2.4),.2,'kuehler')+blech((20.84,0,6.9),(0,1,0),(0,0,1),eck(2.3,2.3,.5),.12,'schild',farbe='rot',dichte=1.6)+kasten(20.4,21.6,-6.6,6.6,3.4,4.7,'warn',.15)+stachelreihe((21.5,-6.0,4.1),(21.5,6.0,4.1),9,(1,0,0),1.7,.3,r)+leitung([(19.0,-2.4,14.6),(20.6,-1.6,14.3),(20.6,1.6,14.3),(19.0,2.4,14.6)],.2,'rost',5)+[t for y in(-3.3,-1.1,1.1,3.3) for t in lampe((19.3,y,15.7-.05*y*y),.5)]
    # Heck: grosses zweifluegliges Tor als Laderampe
    S+=[t for v in(1,-1) for t in blech((-19.72,v*2.25,8.6),(0,-1,0),(0,0,1),eck(4.3,9.4,.4),.2,'gelb' if v>0 else 'oliv',ab=.55)+rohr((-20.0,v*4.3,5.0),(-20.0,v*4.3,12.6),.24,'stahl',6)+loch((-19.96,v*2.25,11.0),(0,-1,0),(0,0,1),2.2,.45)]+rohr((-20.1,-3.6,7.4),(-20.1,3.6,7.4),.2,'stahl',6)+kasten(-21.0,-19.4,-5.6,5.6,3.2,4.2,'rost',.12)+[t for v in(1,-1) for t in scheibe((-19.7,v*5.4,5.2),(-1,0,0),.42,'leuchte',8,farbe=(230,60,40))]+farbtafel((-19.75,0,14.05),(0,-1,0),(.5,0,1),5.0,1.3)
    # Dachplattform auf Stuetzen, Bruestung aus Blechen und Sandsaecken
    S+=kasten(-17.6,5.6,-5.6,5.6,zp,zp+.4,'riffel',.1)+[t for x in(-16.5,-9.2,-2,4.6) for v in(1,-1) for t in rohr((x,v*5.0,14.5),(x,v*5.3,zp+.1),.25,'rost',5)]+gelaender([(5.4,-5.4),(-17.4,-5.4),(-17.4,-1.2)],zp+.4,2.0,.13)+gelaender([(-17.4,1.4),(-17.4,5.4),(5.4,5.4)],zp+.4,2.0,.13)
    for x,v,b,st in((2.2,1,5.4,'rost'),(-4.4,1,4.6,'gelb'),(-12.0,1,5.2,'well'),(1.2,-1,4.8,'oliv'),(-6.0,-1,6.0,'rot'),(-14.0,-1,4.4,'rost')): S+=blech((x,v*5.6,zp+1.4),(-v,0,0),(0,0,1),zacken(b,2.2,r,.16),.16,st,ab=.6)
    S+=farbtafel((-6.4,0,zp+.46),(1,0,0),(0,1,0),7.0,5.6,.1)+sack((-14.6,3.6,zp+.4),(3.4,2,1.3))+sack((-14.8,1.7,zp+.4),(3.2,1.8,1.2))+sack((-14.7,2.7,zp+1.6),(3.2,1.9,1.2))+kasten(-16.8,-13.6,-4.8,-2.4,zp+.4,zp+2.2,'holz',.1)+reifen((1.6,-3.2,zp+1.0),1.9,1.1,'gelb',ax=(0,0,1))+reifen((1.7,-3.0,zp+2.1),1.8,1.0,'rot',ax=(0,.1,1))+fass((3.8,3.6,zp+2.0),(0,0,1),1.05,3.2,'rot',1)+fass((1.4,4.1,zp+2.0),(0,0,1),1.05,3.2,'tuerkis')+[t for i in range(3) for t in kanister(-10.8+1.1*i,-4.6,zp+.4,['oliv','rot','gelb'][i],'y')]
    S+=leiter((-20.2,0,8.4),(-18.4,0,zp+1.4),(0,1,0),.8)[:0]+leiter((-8.4,6.9,3.0),(-8.4,5.9,zp+.6),(1,0,0),.7)+fahne(-17.4,-5.4,zp+.4,8.5,5.0,3.2)+fahne(5.4,5.4,zp+.4,5,3.0,1.8)
    # Aufnahme vorn auf dem Dach
    S+=dreh((10.6,0,15.0),(0,0,1),[(0,3.4),(1.2,2.8),(1.5,2.6),(1.5,1.2)],'gelb',12,ab=.55)+aufnahme((10.6,0,17.0),1.7)+rohr((10.6,0,16.3),(10.6,0,16.7),1.5,'stahl',10); T=anbau(K,'CHASSIS',(10.6,0,17.05),1.1); P=[]
    F=['grau','rost','oliv','gelb','rot','blau']
    for v in(1,-1):
        for i,(x,b) in enumerate(((7.0,5.2),(1.4,5.6),(-4.0,4.8))): P+=blech((x,v*7.25,6.4),(-v,0,0),(0,v*.05,1),zacken(b,5.0,r,.12,.5),.32,F[(i*2+(v>0))%6],ab=.5)+[t for d in(-1,1) for t in rohr((x+d*b*.3,v*6.2,7.6),(x+d*b*.3,v*7.0,7.6),.2,'stahl',5)+stachel((x+d*b*.3,v*7.25,7.6),(0,v,0),1.2,.3)]
        P+=[Flaeche([(12.6+w*3.0,v*7.32,3.1+h*3.0) for w,h in((-1,-.55),(1,-.55),(1,.4),(.6,1),(-.6,1),(-1,.4))],'rost',(0,v,0)),Flaeche([(12.6+w*3.0,v*7.05,3.1+h*3.0) for w,h in((-1,-.55),(1,-.55),(1,.4),(.6,1),(-.6,1),(-1,.4))],'rostdunkel',(0,-v,0),dichte=.4),Flaeche([(-12.4+w*5.8,v*7.32,3.1+h*3.0) for w,h in((-1,-.5),(1,-.5),(1,.5),(.8,1),(-.8,1),(-1,.5))],'grau',(0,v,0),ab=.6),Flaeche([(-12.4+w*5.8,v*7.05,3.1+h*3.0) for w,h in((-1,-.5),(1,-.5),(1,.5),(.8,1),(-.8,1),(-1,.5))],'rostdunkel',(0,-v,0),dichte=.4)]+[t for x in(-16.5,-8.4,11.0,14.2) for t in rohr((x,v*6.2,4.4),(x,v*7.1,4.4),.22,'stahl',5)]
        P+=[t for i in range(4) for t in blech((14.4-8.2*i-(4.1 if v<0 else 0),v*7.05,10.9),(-v,0,0),(0,-v*.12,1),zacken(3.4,1.0,r,.06),.25,F[i%6])[:0]]
    M=[]       # Ramme: Schneepflug-Keil
    for v in(1,-1): M+=blech((24.4,v*3.7,3.7),(-.62*v*v,1,0) if v>0 else (.62,1,0),(-.12,0,1),zacken(8.4,6.0,r,.06,.5),.35,'gelb' if v>0 else 'orange',ab=.6)+stachelreihe((26.4,v*1.2,1.6),(22.4,v*7.0,1.6),6,(1,v*.5,0),2.2,.36,r)+stachelreihe((26.1,v*1.0,6.6),(22.0,v*7.0,6.6),6,(.8,v*.4,.8),1.9,.32,r)+rohr((21.4,v*4.4,4.0),(24.0,v*4.4,3.8),.42,'rost',6)+rohr((21.0,v*2.2,5.6),(25.0,v*2.2,5.0),.3,'stahl',6)
    M+=profil([(26.2,.6),(27.8,.4),(26.9,3.4),(26.6,7.0),(25.8,7.0)],-.55,.55,'rost')+rohr((21.6,-5.2,4.0),(21.6,5.2,4.0),.45,'rost',6)
    for m,q in(('PLATTEN01',P),('RAMME01',M)): K[m]=('CHASSIS',(0,0,0)); T[m]=an(q,m)
    return S,K,T
# ================================================================ Feuerlaster
def feuer():
    """Tanklaster: Flammenlack auf dem Kessel, Frontlenkerhaus mit Haifischmaul, zwei Flammenrohre ueber den Kotfluegeln"""
    K=kn(MUZZLE01=('CHASSIS',(20.4,5.6,8.0)),MUZZLE02=('CHASSIS',(20.4,-5.6,8.0)),SMOKE01=('CHASSIS',(4.0,3.6,15.6)),SMOKE02=('CHASSIS',(4.0,-3.6,15.6))); r=np.random.default_rng(7)
    S=raeder(K,(11.2,),5.0,2.8,2.0,('rot','gelb'))+raeder(K,(-7.4,-13.2),5.1,2.8,2.6,('creme','rot','tuerkis'),ab=3)
    S+=kasten(-18.5,14.5,-1.9,1.9,2.7,4.1,'rostdunkel')+[t for x in(11.2,-7.4,-13.2) for t in rohr((x,-5,2.8),(x,5,2.8),.45,'rost',7,enden=False)]
    # Kessel mit gewoelbten Boeden, Spannbaender, Laufsteg mit Domdeckeln
    zk=9.1; E=lambda f:[(5.4*f*math.sin(a),zk-4.3*f*math.cos(a)) for a in np.arange(20)*2*math.pi/20]; L=zug([(-18.4,E(.35)),(-18.1,E(.62)),(-17.4,E(.86)),(-16.4,E(1.)),(-10,E(1.)),(-3,E(1.)),(2.2,E(1.)),(3.2,E(.86)),(3.8,E(.6))],'creme',glatt=True,offen=True,muster='flammen',von=(3.6,17),ab=.34,misch=.0,platten=6); S+=L+[Flaeche([(-18.4,y,z) for y,z in E(.35)],'rot',(-1,0,0)),Flaeche([(3.8,y,z) for y,z in E(.6)],'rot',(1,0,0))]
    for x in(-15.2,-9.2,-3.2,1.4): S+=[Stueck([[(x+d,y*1.02,zk+(z-zk)*1.025) for y,z in E(1.)+E(1.)[:1]] for d in(-.35,.35)],'rost',(x,0,zk),dichte=.6)]+kasten(x-.5,x+.5,-3.6,3.6,4.0,5.6,'rost',.1)
    S+=kasten(-16.2,1.8,-1.3,1.3,zk+4.2,zk+4.5,'gitter',.05)+gelaender([(-16.2,1.4),(1.8,1.4)],zk+4.5,1.3,.10)
    for x in(-13,-7.6,-2.0): S+=dreh((x,0,zk+4.3),(0,0,1),[(0,1.35),(.7,1.35),(.75,1.55),(1.05,1.5),(1.2,.9),(1.25,.02)],['rot','gelb','rot'][int(x)%3],12,platten=99)+ringrohr((x,0,zk+5.9),(0,0,1),.7,.12,'rot',10,4)+rohr((x,0,zk+5.4),(x,0,zk+5.9),.12)+[t for q in range(3) for t in rohr((x,0,zk+5.9),(x+.7*math.cos(q*2.09),.7*math.sin(q*2.09),zk+5.9),.07,'rot',3,enden=False)]
    S+=flick((-6.2,5.35,8.2),(-1,0,0),(0,.05,1),2.8,2.2,'well',r)+flick((-12.0,-5.42,9.8),(1,0,0),(0,.1,1),3.4,2.4,'gelb',r)+flick((-1.0,-5.1,11.0),(1,0,0),(0,.65,1),2.6,1.8,'tuerkis',r)
    for v in(1,-1):
        S+=farbtafel((-12.0 if v>0 else -5.0,v*4.72,11.35),(-v,0,0),(0,-v*.80,1),7.0,2.6)+[t for i in range(3) for t in fass((-1.4+2.5*i-1.6,v*5.1,4.1),(0,0,1),1.05,2.8,['rot','gelb','rot'][i],i%2)][:0]+kasten(-4.4,3.0,v*3.8,v*6.3,2.6,4.0,'riffel',.1)+[t for i in range(3) for t in fass((-3.0+2.45*i,v*5.2,5.4),(0,0,1),1.05,2.8,['rot','gelb','rot'][i] if v>0 else ['gelb','rot','tuerkis'][i],i%2)]+rohr((-4.3,v*6.35,5.8),(3.0,v*6.35,5.8),.12,'rost',4)
        S+=bogenblech(-10.3,v,3.8,6.5,-.6,6.9,'rost',58,122,6)+scheibe((-18.8,v*4.6,4.6),(-1,0,0),.4,'leuchte',8,farbe=(230,60,40))
    S+=kasten(-19.0,-18.2,-5.6,5.6,3.4,5.0,'warn',.1)+leiter((-19.0,2.6,4.6),(-17.0,2.2,zk+4.6),(0,1,0),.7)+zyl((-18.4,-2.2,6.4),(-1,0,0),1.2,.9,'kupfer','stahl',n=10)+ringrohr((-19.8,-2.2,6.4),(1,0,0),.9,.12,'rot',10,4)+blech((-18.75,0,9.4),(0,-1,0),(0,0,1),eck(2.4,2.4,.6),.1,'warn')
    # Frontlenkerhaus
    P=lambda b,t,z0=3.4:[(-b,z0),(-b,8.4),(-b*.93,12.0-t),(-b*.80,12.7-t),(b*.80,12.7-t),(b*.93,12.0-t),(b,8.4),(b,z0)]; hai=dict(muster='hai',maul=(15.8,5.6,5.4,1.7),misch=.0,ab=.42)
    S+=zug([(5.4,P(4.9,0)),(12.6,P(4.9,0)),(14.2,P(4.9,.6)),(15.6,[(-4.6,3.6),(-4.7,8.4),(-4.65,8.5),(-4.4,8.6),(4.4,8.6),(4.65,8.5),(4.7,8.4),(4.6,3.6)])],'orange',**hai)
    for v in(1,-1):
        S+=V4((14.32,v*.25,12.0),(15.62,v*.25,8.9),(15.64,v*4.3,8.9),(14.35,v*4.1,11.9),'glas',(1,0,.4),dichte=1.3)+blech((15.25,v*2.3,10.5),(0,1,0),(-.42,0,1),[(-2.1,-.9),(2.1,-.9),(2.1,-.15),(-2.1,-.15)],.12,'gitter')[:0]+V4((9.4,v*4.98,8.7),(12.6,v*4.98,8.7),(12.4,v*4.66,11.7),(9.4,v*4.66,11.7),'glas',(0,v,.1),dichte=1.2)+rohr((9.0,v*5.0,3.8),(9.0,v*4.68,11.9),.08,'rostdunkel',4,enden=False)
        S+=[t for i in range(5) for t in rohr((14.5+.28*i,v*(.6+.85*i),12.1-.68*i*0),(15.8,v*(.6+.85*i),8.7),.09,'rost',4)]+bogenblech(11.2,v,4.6,6.3,2.8,3.5,'rot',5,175,8,ab=.55)+lampe((15.9,v*3.7,7.4),.62)+lampe((15.9,v*2.3,7.4),.45)
        S+=auspuff([(4.6,v*3.6,4.2),(4.6,v*3.6,8),(4.6,v*3.6,14.2),(4.1,v*3.6,15.3)],.5)+dreh((4.6,v*3.6,9.6),(0,0,1),[(0,.5),(.1,.8),(3.2,.8),(3.3,.5)],'loch',10)
        # Flammenrohr: Pumpe am Kessel, Rohr ueber den Kotfluegel, Lochmantel, Trichter mit Zuendflamme
        y=v*5.6; S+=kasten(2.2,4.4,v*4.6-.9,v*5.4+.9,6.9,9.1,'rot',.2)+leitung(kurve([(-.6,v*4.4,6.6),(1.0,v*6.2,7.0),(2.6,v*5.8,8.0)]),.4,'gummi',7)+rohr((4.2,y,8.0),(15.0,y,8.0),.45,'kupfer',9)+dreh((14.4,y,8.0),(1,0,0),[(0,.5),(.1,.85),(3.4,.85),(3.5,.55)],'loch',12)+dreh((17.8,y,8.0),(1,0,0),[(0,.5),(.6,.55),(1.9,1.05),(2.0,.92),(.8,.4)],'rost',12)+scheibe((18.6,y,8.0),(1,0,0),.5,'glut',10)+rohr((14.6,y,9.3),(19.2,y,9.0),.13,'stahl',5)+dreh((19.2,y,9.0),(1,-0,-.3),[(0,.16),(.3,.2),(.7,.02)],'leuchte',6,farbe=(255,150,50))
        S+=[t for x in(6.6,10.2,13.6) for t in kasten(x-.25,x+.25,v*4.6,v*6.2,7.3,7.7,'rost',.06)+ringrohr((x,y,8.0),(1,0,0),.55,.13,'stahl',8,4)]+ringrohr((4.4,v*6.0,9.9),(0,1,0),.7,.12,'gelb',10,4)+rohr((4.4,v*6.0,9.9),(4.0,v*5.6,8.9),.12)
    S+=farbtafel((10.0,2.9,12.82),(1,0,0),(0,1,0),5.4,2.0)+farbtafel((10.0,-2.9,12.82),(1,0,0),(0,1,0),5.4,2.0)+kasten(15.4,16.8,-5.2,5.2,3.0,4.3,'stahl',.15)+stachelreihe((16.7,-4.7,3.6),(16.7,4.7,3.6),8,(1,0,0),1.5,.28,r)+blech((15.72,0,6.6),(0,1,0),(0,0,1),eck(3.2,2.4),.12,'kuehler')
    S+=aufnahme((9.6,0,13.3),1.6)+dreh((9.6,0,12.5),(0,0,1),[(0,2.3),(.5,1.9)],'rost',12)+fahne(-17.4,-1.6,zk+3.6,7.5)
    T=anbau(K,'CHASSIS',(9.6,0,13.35),.95); P=[]; F=['grau','rost','oliv','blau']
    for v in(1,-1): P+=[t for i,x in enumerate((-13.8,-8.2,-2.4)) for t in blech((x,v*6.1,8.6),(-v,0,0),(0,-v*.12,1),zacken(5.0,4.4,r,.12,.6),.3,F[(i+(v>0))%4],ab=.5)+[q for d in(-1.5,1.5) for q in rohr((x+d,v*5.2,8.6),(x+d,v*6.0,8.6),.22,'stahl',5)]]+[t for i,x in enumerate((-11.6,-6.0)) for t in blech((x,v*4.6,12.7),(-v,0,0),(0,-v*.95,1),zacken(4.8,2.6,r,.1,.6),.25,F[(i+2)%4],ab=.6)]+blech((11.2,v*6.55,3.3),(-v,0,0),(0,0,1),[(-2.6,-1.7),(2.6,-1.7),(2.6,.6),(1.6,2.0),(-1.6,2.0),(-2.6,.6)],.22,'rost')+[q for d in(-1.6,1.6) for q in rohr((11.2+d,v*6.0,4.7),(11.2+d,v*6.45,4.7),.2,'stahl',5)]
    P+=blech((16.35,0,10.6),(0,1,0),(-.42,0,1),[(-4.4,-1.9),(4.4,-1.9),(4.2,-.3),(-4.2,-.3)],.25,'rost')+blech((16.35,0,10.6),(0,1,0),(-.42,0,1),[(-4.2,.25),(4.2,.25),(3.9,1.5),(-3.9,1.5)],.25,'grau')+[q for y in(-3.4,3.4) for q in rohr((16.6,y,9.9),(15.2,y,9.6),.2,'stahl',5)+rohr((15.9,y,11.5),(14.3,y,11.6),.2,'stahl',5)]
    M=[]       # Ramme: Kuhfaenger aus Eisenbahnschienen
    for i in range(9): y=(i-4)*1.25; t=1-abs(i-4)/4.6; M+=rohr((17.6,y*.85,6.4),(18.4+4.4*t,y*1.15,.8),.32,['rost','rot','rost','stahl'][i%4],5)+stachel((18.4+4.4*t,y*1.15,.8),(1,0,-.05),1.8,.34)
    M+=leitung([(18.4,-5.9,.95),(22.6,0,.95),(18.4,5.9,.95)],.38,'rost',6)+leitung([(17.9,-5.0,3.7),(20.2,0,3.7),(17.9,5.0,3.7)],.3,'stahl',6)+kasten(17.2,18.0,-4.8,4.8,5.8,6.8,'warn',.1)+[t for v in(1,-1) for t in kasten(16.2,17.6,v*3-.4,v*3+.4,3.0,4.2,'rost',.1)+rohr((17.4,v*3,6.1),(16.6,v*3,4.0),.3,'rost',5)]+stachelreihe((17.7,-4.4,6.8),(17.7,4.4,6.8),7,(.3,0,1),1.5,.26,r)
    for m,q in(('PLATTEN01',P),('RAMME01',M)): K[m]=('CHASSIS',(0,0,0)); T[m]=an(q,m)
    return S,K,T
# ================================================================ Flakwagen
def flak():
    """Halbkette mit Sargdeckelhaube und offenem Fuehrerstand, hinten Vierlingsflak eines Kriegsschiffs mit gebogenem Marineschild"""
    ze=11.9; xt=-6.2; K=kn(TURRET=('CHASSIS',(xt,0,6.9)),TURRETEL=('TURRET',(xt,0,ze)),SMOKE01=('CHASSIS',(9.6,-3.4,8.8))); r=np.random.default_rng(9)
    M=[(12.6,1.55,ze+.85),(12.6,-1.55,ze+.85),(12.6,1.55,ze-.85),(12.6,-1.55,ze-.85)]
    for i,(x,y,z) in enumerate(M): K[f'BARREL{i+1:02}']=('TURRETEL',(xt+2,y,z)); K[f'MUZZLE{i+1:02}']=('TURRETEL',(xt+x,y,z))
    S=raeder(K,(11.6,),5.0,2.5,1.8,('oliv','rot')); lauf=[(1.6,3.2,2.0)]+[(x,2.0,1.5) for x in(-2.2,-5.6,-9.0)]+[(-13.0,2.9,1.8)]
    for v in(1,-1): S+=gleis(K,v,5.5,3.0,[(1.6,3.2,2.5),(-2.2,2.0,2.0),(-9.0,2.0,2.0),(-13.0,2.9,2.3)],lauf,farben=('sand','gelb','oliv','sand','rot') if v>0 else ('sand','oliv','sand','creme','orange'))
    S+=kasten(-14.5,15.6,-2.6,2.6,2.8,4.2,'rostdunkel')+rohr((11.6,-4.6,2.5),(11.6,4.6,2.5),.4,'rost',7,enden=False)
    # Haube (Sargform) mit Panzerluken
    P=lambda b,b1,h:[(-b,4.0),(-b*1.05,5.6),(-b1,h-.4),(-b1*.55,h),(b1*.55,h),(b1,h-.4),(b*1.05,5.6),(b,4.0)]
    S+=zug([(5.4,P(4.4,3.8,9.0)),(8.2,P(3.6,3.0,8.7)),(14.4,P(2.6,2.1,7.8)),(15.8,P(2.2,1.5,6.6))],'sand',vorn='kuehler',ab=.42)+[t for i in range(5) for t in blech((15.95,0,4.7+.45*i),(0,1,0),(-.8,0,1),[(-1.9+.1*i,-.2),(1.9-.1*i,-.2),(1.9-.1*i,.2),(-1.9+.1*i,.2)],.08,'stahl')]+blech((15.5,0,7.4),(0,1,0),(-1,0,.45),eck(2.2,1.2),.1,'schild',farbe='gelb',dichte=1.6)[:0]
    for v in(1,-1):
        S+=bogenblech(11.6,v,3.0,6.2,2.5,3.2,'sand' if v>0 else 'rot',8,172,8,ab=.5)+blech((8.6,v*4.9,4.4),(1,0,0),(0,v,0),eck(3.4,2.4),.15,'riffel')+lampe((15.0,v*3.6,6.8),.7)+V4((9.0,v*3.25,6.6),(13.0,v*2.55,6.3),(13.0,v*2.45,7.0),(9.0,v*3.12,7.5),'kuehler',(.15,v,.3))
        S+=blech((3.0,v*5.3,6.6),(-v,0,0),(0,v*.1,1),[(-3.0,-2.0),(2.6,-2.0),(2.6,1.0),(1.4,1.8),(-1.2,1.0),(-2.4,1.9),(-3.0,1.9)],.2,'sand' if v>0 else 'gruen',ab=.5,misch=.05)+farbtafel((2.9,v*5.48,5.9),(-v,0,0),(0,v*.1,1),4.0,1.7)
        # Bordwaende: zwei hochgeklappt, eine heruntergeklappt
        S+=blech((-4.0,v*7.3,6.5),(1,0,0),(0,v,-.15),zacken(9.6,2.0,r,.07),.2,'oliv' if v>0 else 'sand',ab=.5)+[t for x in(-7.6,-4.0,-.6) for t in rohr((x,v*5.0,4.6),(x,v*7.8,6.2),.17,'rost',5)]+blech((-12.0,v*6.3,7.6),(-v,0,0),(0,0,1),zacken(5.0,2.4,r,.1),.2,'well' if v>0 else 'rot',welle=(1,0,0))
    # Fuehrerstand
    S+=kasten(-.6,6.4,-4.8,4.8,4.0,4.8,'riffel',.1)+blech((5.7,0,9.1),(0,1,0),(-.35,0,1),[(-4.2,-.3),(4.2,-.3),(3.9,1.0),(-3.9,1.0)],.18,'grau')[:0]+leitung([(5.6,-4.2,8.6),(5.0,-4.0,10.0),(5.0,4.0,10.0),(5.6,4.2,8.6)],.16,'rost',5)+V4((5.62,-3.9,8.8),(5.62,-.2,8.8),(5.08,-.2,9.9),(5.08,-3.8,9.9),'glas',(1,0,.4),dichte=1.2)+blech((5.45,2.0,9.35),(0,1,0),(-.45,0,1),eck(3.6,1.2,.2),.14,'grau',ab=.6)+loch((5.55,2.0,9.4),(0,1,0),(-.45,0,1),1.8,.3)
    for y in(-2.2,2.2): S+=kasten(1.4,3.6,y-1.2,y+1.2,4.8,6.0,'braun',.3)+kippe(kasten(.9,1.6,y-1.2,y+1.2,5.6,8.6,'braun',.3),(1.2,y,5.6),8)
    S+=ringrohr((4.4,2.2,7.6),(1,0,-.8),.9,.11,'schwarz',12,4)+rohr((5.4,2.2,6.8),(4.4,2.2,7.6),.12)+kasten(.0,.8,-4.2,4.2,4.8,7.0,'oliv',.15)+auspuff([(8.4,-3.3,6.0),(8.6,-4.0,6.4),(8.6,-4.0,8.4),(8.2,-4.1,9.2)],.32)
    S+=kasten(15.8,17.0,-5.0,5.0,3.0,4.2,'stahl',.15)+stachelreihe((16.9,-4.5,3.6),(16.9,4.5,3.6),6,(1,0,0),1.5,.28,r)+zyl((16.6,-1.6,4.9),(0,1,0),3.2,.62,'holz','rost',n=10)
    # Kampfbuehne
    S+=kasten(-15.4,-.8,-6.6,6.6,6.0,6.7,'riffel',.12)+kasten(-15.0,-1.4,-3.6,3.6,4.2,6.0,'oliv',.15)+dreh((xt,0,6.6),(0,0,1),[(0,4.6),(.35,4.6),(.35,4.0)],'stahl',26)+blech((-15.5,0,7.6),(0,-1,0),(0,0,1),zacken(9.6,2.0,r,.1),.2,'gelb',ab=.6)+[t for i in range(4) for t in zyl((-14.2,-4.8+1.3*i,6.7),(0,0,1),2.2,.5,'gelb','kupfer',n=8,bild='kart')]+kasten(-15.0,-13.0,1.2,5.2,6.7,8.4,'holz',.1)+fahne(-15.0,-5.9,7,7.5)
    # Geschuetzturm: Drehscheibe, Lafettenwangen, Schild in Marinegrau, Sitze, Handraeder
    T=dreh((xt,0,6.95),(0,0,1),[(0,3.9),(.5,3.9),(.6,3.6),(.6,.1)],'marine',22,ab=.45)+dreh((xt,0,7.5),(0,0,1),[(0,2.2),(.9,1.5)],'marine',14,ab=.5)
    for v in(1,-1):
        T+=profil([(xt-2.2,7.5),(xt+2.0,7.5),(xt+1.1,ze+.9),(xt-1.1,ze+.9)],v*2.7,v*3.2,'marine',ab=.5)+dreh((xt,v*3.2,ze),(0,v,0),[(0,.9),(.25,.8),(.27,.02)],'stahl',12)
        # Schild: gebogene Platte beiderseits des Rohrschlitzes
        G=[[c((xt+4.6*math.cos(w)+.4-.9*h,v*(5.6*math.sin(w)),7.5+6.2*h*(1-.12*(w-.55)))) for h in(0,.34,.67,1.)] for w in np.linspace(.50,1.36,7)]; Bk=[[p-c((.22*math.cos(w),v*.22*math.sin(w),0)) for p in g] for g,w in zip(G,np.linspace(.50,1.36,7))]
        T+=[Stueck(G,'marine',('dir',1,v*1.2,.1),ab=.42,misch=.08,platten=3.2),Stueck(Bk,'rostdunkel',('dir',-1,-v*1.2,-.1),dichte=.5)]+[Stueck([a,b],'rost',('dir',*d),dichte=.5,glatt=False) for a,b,d in((G[0],Bk[0],(0,-v,0)),(G[-1],Bk[-1],(-1,0,0)))]+[Stueck([[g[-1],b[-1]] for g,b in zip(G,Bk)],'stahl',('dir',0,0,1),dichte=.5)]
        T+=farbtafel((xt+3.72,v*3.95,11.3),(-v*.72,1*.80,0) if v>0 else (.72,.80,0),(-.13,0,1),1.9,2.6,.1)+rohr((xt+1.2,v*3.1,9.4),(xt+3.4,v*3.5,9.4),.2,'rost',5)
        T+=kasten(xt-3.4,xt-1.8,v*3.4,v*4.8,8.5,8.9,'braun',.12)+kippe(kasten(xt-3.7,xt-3.3,v*3.4,v*4.8,8.8,10.6,'braun',.12),(xt-3.5,0,8.8),8)+rohr((xt-2.6,v*4.0,7.4),(xt-2.6,v*4.0,8.6),.25,'stahl',6)+ringrohr((xt-.6,v*4.1,9.9),(1,0,0),.65,.1,'gelb',10,4)+rohr((xt-.6,v*3.2,9.9),(xt-.6,v*4.1,9.9),.1)
    yb=-7.5; T+=kasten(xt-1.6,xt+1.0,-6.0,-3.2,7.5,8.0,'rost',.1)+rohr((xt-.4,yb,7.7),(xt-.4,yb,9.6),.6,'rost',8)+rohr((xt-.4,-3.4,7.7),(xt-.4,yb,8.6),.3,'stahl',6)+aufnahme((xt-.4,yb,10.0),1.4)
    E=kasten(xt-3.2,xt+2.4,-2.4,2.4,ze-1.7,ze+1.7,'marine',.3,ab=.45)+zyl((xt,-2.75,ze),(0,1,0),5.5,.85,'stahl',n=12)+leitung([(xt+1.8,-.5,ze+1.7),(xt+1.8,-.5,ze+2.5),(xt+1.8,.5,ze+2.5),(xt+1.8,.5,ze+1.7)],.1,'stahl',4)+ringrohr((xt+2.0,0,ze+3.0),(1,0,0),.6,.09,'stahl',10,4)
    for v in(1,-1): E+=[t for z in(-.85,.85) for t in zyl((xt-1.6,v*(2.3 if v>0 else 2.3)*1.0,ze+z*1.0+.0),(0,v,0),.0001+.35,.75,'gelb','stahl',n=10)]+kasten(xt-2.4,xt-.6,v*.4,v*2.2,ze+1.6,ze+2.7,'oliv',.12)
    B=[]
    for i,(x,y,z) in enumerate(M): B+=an(dreh((xt+2.2,y,z),(1,0,0),[(0,.62),(1.0,.62),(1.1,.46),(3.0,.44),(3.05,.56),(3.5,.56),(3.55,.34),(8.0,.28),(8.05,.42),(8.5,.5),(9.9,.62),(9.95,.5)],'lauf',10,bild='flak')+scheibe((xt+12.12,y,z),(1,0,0),.46,'schwarz',10,bild='flakm')+[t for d in np.arange(3.7,7.6,.42) for t in ringrohr((xt+2.2+d,y,z),(1,0,0),.42,.09,'stahl',8,3,bild='fed')][:0]+dreh((xt+5.7,y,z),(1,0,0),[(0,.45),(.01,.52),(1.8,.52),(1.81,.3)],'loch',10,bild='kuehl'),f'BARREL{i+1:02}')
    S+=an(T,'TURRET')+an(E,'TURRETEL')+B; T=anbau(K,'TURRET',(xt-.4,yb,10.05),.80); P=[]; F=['grau','rost','gelb','blau']
    for v in(1,-1): P+=[t for i,x in enumerate((-12.8,-8.2,-3.6,1.0)) for t in blech((x,v*(8.05 if -9<x<0 else 7.5),4.3),(-v,0,0),(0,v*.08,1),zacken(4.4,3.4,r,.12,.5),.28,F[(i+(v>0))%4],ab=.5)+[q for d in(-1.2,1.2) for q in rohr((x+d,v*6.4,5.5),(x+d,v*7.5,5.3),.2,'stahl',5)]]+blech((10.6,v*4.15,8.2),(-v,-.13,0),(0,-v*.6,1),zacken(5.6,2.4,r,.1,.5),.25,'rost' if v>0 else 'grau',ab=.5)+[q for x in(8.8,12.2) for q in rohr((x,v*2.6,7.5),(x,v*3.9,7.9),.2,'stahl',5)]+blech((11.6,v*6.45,3.0),(-v,0,0),(0,0,1),[(-2.5,-1.4),(2.5,-1.4),(2.5,.8),(1.5,2.0),(-1.5,2.0),(-2.5,.8)],.22,'rost')
    M=rohr((18.6,-6.6,2.6),(18.6,6.6,2.6),1.25,'rost',12)+[t for y in np.linspace(-5.8,5.8,9) for q in((0,20,75,130) if int(y*10)%2 else (-15,48,100)) for t in stachel((18.6+1.15*math.cos(math.radians(q)),y,2.6+1.15*math.sin(math.radians(q))),(math.cos(math.radians(q)),0,math.sin(math.radians(q))),2.0,.34)]+[t for v in(1,-1) for t in blech((17.4,v*6.9,3.0),(-v,0,0),(0,0,1),[(-1.9,-1.8),(1.6,-.8),(1.6,1.0),(-1.9,1.2)] if v<0 else [(-1.6,-.8),(1.9,-1.8),(1.9,1.2),(-1.6,1.0)],.4,'gelb',ab=.6)+rohr((17.4,v*6.7,3.4),(16.4,v*4.4,3.6),.35,'stahl',6)]
    for m,q in(('PLATTEN01',P),('RAMME01',M)): K[m]=('CHASSIS',(0,0,0)); T[m]=an(q,m)
    return S,K,T
