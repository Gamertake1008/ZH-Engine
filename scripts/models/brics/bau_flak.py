"""JBBFLAK Flugabwehrstellung: Erdwall mit Sandsackkranz, Lafette auf vier Auslegern mit zwei Dreifachbehaeltern, Radar auf eigenem Mast.
Der Radarmast ist ein eigenes Modell mit demselben Ursprung: radar() = JBBFLAKR mit Knochen RADAR und Dauerbewegung A.
Knochen: TURRET, TURRETEL, MUZZLE01..06 (Raketenspitzen; die Raketennetze heissen ebenso und lassen sich einzeln ausblenden)."""
from bau_teile import *
from bau_turm import sack
ZT=5.5; EL=(0.,0.,10.6); YB=4.75; ZR=(2.62,0.,-2.62); XV=6.8; XH=-5.8; RM_=(-7.1,10.4); ZRAD=14.4; ZF=2.0      # Kranz, Neigeachse, Behaeltermitte, Zellen, vorn, hinten, Mast, Radarknochen
def ring(w0,w1,R,z,stil=0.,seed=1,l=2.1,b=1.2,h=.86):
    """eine Lage Sandsaecke auf dem Kreis R von Winkel w0 bis w1 (Grad)"""
    r=np.random.default_rng(seed); n=max(1,round(math.radians(w1-w0)*R/(l*.97))); O=[]
    for i in range(n):
        w_=w0+(w1-w0)*(i+.5)/n+stil*(w1-w0)/n
        if w_>w1: continue
        a=math.radians(w_); O+=leg(sack(l,b,h,[(176,159,121),(168,152,116),(182,166,130)][int(r.integers(3))]),(R*math.cos(a)+r.normal(0,.05),R*math.sin(a)+r.normal(0,.05),z),w_+90+r.uniform(-4,4))
    return O
def rakete():
    """Flugabwehrrakete, Spitze bei x=0: Suchkopf, Huelle, Farbring"""
    return drehk((0,0,0),(1,0,0),[(-3.4,.86),(-1.7,.86),(-1.1,.74),(-.5,.46),(-.12,.18),(0,.02)],'glattstahl',10,farbe=(214,210,196))+drehk((-2.2,0,0),(1,0,0),[(0,.89),(.34,.89)],'glattstahl',10,farbe='orange')
def bau():
    B=Bau('JBBFLAK'); W0,W1=-155.,155.        # Wall offen nach hinten (180 Grad)
    B.dazu(platte(eck(13.95,12,15),.4,oben='estrich',platte=(4.6,4.6),marken=[('kreis',0,0,8.6,.3,'gelb'),('spur',[(-14,0),(-6,0)],4.2,.5),('fleck',-3,5,2.4,.5),('fleck',4,-4,1.8,.45),('linie',-9.,-1.9,-13,-1.9,.3,'weiss'),('linie',-9.,1.9,-13,1.9,.3,'weiss')]))
    # Erdwall (drehk zaehlt ab -y, darum +90) und Sackwand
    for w0,w1 in((-58,58),(66,108),(-108,-66),(150,155),(-155,-150)):
        if w1-w0<10: continue
        k=max(3,round((w1-w0)/14)); B.dazu(drehk((0,0,0),(0,0,1),[(.3,13.55),(1.7,12.9),(3.3,12.),(3.9,11.3),(3.95,10.4)],'erdwall',k,a0=w0+90,a1=w1+90,glatt=False))
        for w_,v in((w0,-1),(w1,1)):
            a=math.radians(w_); c,s=math.cos(a),math.sin(a); B.dazu(flaeche([(q*c,q*s,z) for q,z in((13.55,.3),(12.9,1.7),(12.,3.3),(11.3,3.9),(10.2,3.95),(10.2,.3))],0,'erdwall',(-s*v,c*v,0)))
    for j in range(4): B.dazu(ring(-110,110,10.25-.05*j,.38+.82*j,(j%2)*.5,j)); [B.dazu(ring(a_,b_,12.2,.38+.82*j,(j%2)*.4,j+c_)) for a_,b_,c_ in((139,166,9),(-166,-154,19)) if j<2]
    for w0,w1 in((-58,-20),(-20,12),(12,58),(66,108),(-108,-66)):
        z_='HD' if w0 in(-20,66) else 'HDE'; B.dazu(ring(w0+1,w1-1,11.1,3.9,0,41),n=z_); B.dazu(ring(w0+3,w1-3,10.75,4.66,0,42),n=z_)
    r=np.random.default_rng(3)
    for i in range(15): w_=r.uniform(-24,16) if i<9 else r.uniform(66,104); q=r.uniform(7.6,9.6) if i%3 else r.uniform(12.6,13.4); B.dazu(leg(sack(),(q*math.cos(math.radians(w_)),q*math.sin(math.radians(w_)),.4 if q<10 else 1.3),r.uniform(0,360),r.uniform(-12,12),r.uniform(-20,20)),n='E')
    for v in(-1,1):          # Betonpfosten als Schiessscharte im Wall
        a=math.radians(62*v); B.dazu(leg(kiste((0,0,2.7),(3.4,1.7,4.8),'beton',glatt_=1)+kiste((0,0,5.2),(3.6,1.9,.3),'stahl',farbe='gruen',bolzen=0)+kiste((1.74,0,3.4),(.12,1.7,.4),'bronze'),(11.9*math.cos(a),11.9*math.sin(a),0),62*v))
    # Munitionsunterstand hinten rechts, halb eingegraben, Dach in Spielerfarbe
    w_=-131.; a=math.radians(w_); H=lambda S:B.dazu(leg(S,(10.75*math.cos(a),10.75*math.sin(a),.3),w_))
    H(kiste((0,0,2.),(3.6,6.2,4.),'beton',tafel=(3.1,2.),seiten='xXyYZ')); H(kiste((0,0,4.2),(4.1,6.7,.5),'stahl',farbe='gruen',bolzen=0)); H(kiste((0,0,4.52),(3.2,5.6,.16),'team',seiten='xXyYZ')); H(leg(kiste((.1,0,1.55),(.2,3.6,3.),'tuerblatt',farbe='dunkel',seiten='XyYZ'),(-1.8,0,.1),180)); H(kiste((-1.9,0,3.35),(.24,4.2,.4),'warn')); H(leg(lueftungshaube(.45,1.4),(.9,-2.2,4.4)))
    B.dazu(leg(kiste((0,0,0),(.7,1.,.5),'glattstahl',stile={'z':'lampe'},farbe='dunkel'),(8.75*math.cos(a),8.75*math.sin(a),4.35),w_+180,15)); B.lampe(8.2*math.cos(a),8.2*math.sin(a),.45,4.6,st=.5)
    for i in range(3): B.dazu(leg(munkiste(3.1,1.2,.95,('oliv','gruen','oliv')[i]),(-4.0,-9.3+(i==2)*.5-(i==1)*0,.4+.97*(i if i<2 else 0)) if i<2 else (-1.2,-9.1,.4),(8,2,-6)[i]))
    # ---- Lafette: Sechseckplatte, vier Ausleger mit Stuetzfuessen, Saeule
    B.dazu(koerper([(eck(3.9),.4),(eck(3.9),1.1),(eck(3.2),1.5)],'stahl','stahl',farbe='gruen',bolzen=1,platte=(3.,2.)))
    for w_ in(45,135,225,315):
        S=koerper([([(2.8,-.65),(7.6,-.5),(7.6,.5),(2.8,.65)],.95),([(2.8,-.65),(7.6,-.5),(7.6,.5),(2.8,.65)],1.75)],'stahl','stahl',unten='tief',farbe='gruen',bolzen=0)+drehk((7.2,0,.4),(0,0,1),[(0,1.05),(.25,1.05),(.25,.34),(2.5,.34),(2.6,.12)],'metall',10)+kiste((5.6,0,1.8),(1.5,.7,.14),'warn')+stab((2.2,0,2.9),(5.6,0,1.7),.16,'glattstahl',farbe='gruen'); B.dazu(leg(S,(0,0,0),w_))
    B.dazu(drehk((0,0,1.4),(0,0,1),[(0,2.6),(.4,2.6),(.4,1.9),(3.0,1.7),(3.0,2.5),(3.6,2.5)],'glattstahl',16,glatt=False,farbe='gruen')); B.dazu(kiste((-1.95,0,2.8),(1.4,1.7,1.7),'metall',farbe='grau')); B.dazu(kiste((-2.7,0,3.0),(.12,1.2,1.0),'schirm'))
    # ---- drehbarer Teil
    B.knochen['TURRET']=((0,0,ZT),None); T=lambda S,n=None:B.dazu(S,n=n,kn='TURRET')
    T(drehk((0,0,5.05),(0,0,1),[(0,2.75),(.5,2.75),(.5,2.3)],'metall',18,glatt=False)); T(koerper([([(-2.9,-2.3),(2.6,-2.3),(3.3,0),(2.6,2.3),(-2.9,2.3)],5.5),([(-2.9,-2.3),(2.6,-2.3),(3.3,0),(2.6,2.3),(-2.9,2.3)],6.2)],'stahl','riffel',unten='tief',farbe='gruen',bolzen=0))
    for v in(-1,1): T(zug([(-2.5,6.1),(2.1,6.1),(1.2,11.5),(.6,12.),(-.6,12.),(-1.2,11.5)],min(v*1.75,v*2.3),max(v*1.75,v*2.3),'stahl',farbe='gruen',platte=(2.6,2.4))); T(drehk((0,v*2.3,EL[2]),(0,v,0),[(0,1.),(.3,1.),(.3,.6),(.5,.6)],'metall',12)); T(stab((-2.2,v*1.2,6.2),(-.6,v*1.2,10.),.24,'metall',6)); T(stab((-.9,v*1.2,9.2),(-.3,v*1.2,10.6),.15,'metall',6))
    T(kiste((-.3,0,7.4),(2.8,3.1,2.4),'glattstahl',farbe='dunkel')); T(kiste((1.15,0,7.5),(.12,2.2,1.5),'lamelle',seiten='XyYzZ')); T(rohrzug([(-2.3,-1.,6.1),(-2.9,-1.,7.6),(-1.6,-1.,9.8)],.16,'kabel',5)); T(rohrzug([(-2.3,-.5,6.1),(-3.1,-.5,7.4),(-1.6,-.5,10.)],.16,'kabel',5))
    # ---- Neigeteil: Tragrohr, zwei Behaelter zu je drei Zellen, Zielkopf dazwischen
    B.knochen['TURRETEL']=(EL,'TURRET'); E=lambda S:B.dazu(S,kn='TURRETEL'); ez=EL[2]
    E(drehk((0,-2.95,ez),(0,1,0),[(0,.72),(5.9,.72)],'metall',12)); L=XV-XH; xm=(XV+XH)/2
    for v in(-1,1):
        yb=v*YB
        E(kiste((-.2,v*3.05,ez),(5.4,.34,6.6),'stahl',farbe='dunkel',bolzen=1,platte=(2.7,2.2)))
        for z in ZR:
            c_=lambda S:leg(S,(0,yb,ez+z)); a=1.24
            E(c_(kiste((xm,0,0),(L,2*a,2*a),'glattstahl',seiten='yYzZ',farbe='hell')))
            # Stirn: Rahmen und dunkle Oeffnung, hinten Abgasklappe
            for s_ in(-1,1): E(c_(kiste((XV,s_*(a-.12),0),(.3,.26,2*a+.1),'glattstahl',farbe='gruen')+kiste((XV,0,s_*(a-.12)),(.3,2*a,.26),'glattstahl',farbe='gruen')))
            E(c_(flaeche([(XV-.55,p,q) for p,q in((-a,-a),(a,-a),(a,a),(-a,a))],0,'schwarz',(1,0,0)))); E(c_(kiste((XH-.1,0,0),(.24,2*a,2*a),'glattstahl',stile={'x':'lamelle'},farbe='gruen',lokal=1)))
            E(c_(leg(kiste((0,0,0),(.14,2*a-.1,2*a-.1),'glattstahl',farbe='gruen'),(XV-1.35,v*(a+.22),0),v*90)))     # aufgeklappter Deckel
        for x in(XH+1.3,-2.9,2.5): E(kiste((x,yb,ez),(.5,2.8,8.1),'glattstahl',seiten='xXyYzZ',farbe='gruen'))
        E(kiste((xm+.3,yb,ez+4.14),(L-3.2,1.9,.2),'team',seiten='xXyYZ')); E(kiste((-.2,yb+v*1.44,ez+.1),(4.8,.12,6.),'team',seiten='xXyYzZ')); E(kiste((4.4,yb+v*1.34,ez+2.6),(2.6,.12,.6),'bronze')); E(kiste((-4.3,yb+v*1.5,ez-.4),(1.6,.5,2.2),'metall',farbe='grau')); E(rohrzug([(-4.3,yb+v*1.6,ez+.7),(-4.3,yb+v*1.6,ez+3.2),(-5.4,yb+v*1.5,ez+3.4)],.14,'kabel',5))
        for x in(-4.5,4.5): E(rohrzug([(x,yb-.5,ez+3.95),(x,yb-.5,ez+4.5),(x,yb+.5,ez+4.5),(x,yb+.5,ez+3.95)],.11,'metall',4))
    E(kiste((1.6,0,ez+.3),(1.8,1.9,1.9),'glattstahl',farbe='gruen')); E(drehk((2.4,0,ez+.3),(1,0,0),[(0,.72),(.7,.72),(.7,.56)],'metall',12,farbe='dunkel')); E(scheibe((3.0,0,ez+.3),(1,0,0),.6,'glas',12,rahmen=.05)); E(kiste((.9,0,ez+1.6),(1.,1.1,.7),'glattstahl',farbe='dunkel'))
    i=0
    for z in ZR:             # oben links, oben rechts, Mitte links ... Raketennetz haengt am Knochen MUZZLEnn: das Spiel blendet verschossene darueber aus
        for v in(1,-1): i+=1; p=(XV+.75,v*YB,ez+z); kn=f'MUZZLE{i:02d}'; B.knochen[kn]=(p,'TURRETEL'); B.dazu(leg(rakete(),p),kn=kn)
    # ---- leeres Fundament fuer den Radarmast (eigenes Modell JBBFLAKR, kaufbare Aufruestung): Ankerbolzen und Kabelanschluss
    x,y=RM_; B.dazu(koerper([(eck(1.4,6,30,x,y),.3),(eck(1.4,6,30,x,y),1.6),(eck(1.25,6,30,x,y),ZF)],'beton','beton',glatt_=1)); B.dazu(koerper([(eck(1.44,6,30,x,y),1.2),(eck(1.44,6,30,x,y),1.5)],'warn',breit=.8))
    for i in range(6): a=math.radians(60*i); q=(x+.92*math.cos(a),y+.92*math.sin(a)); B.dazu(drehk((*q,ZF-.05),(0,0,1),[(0,.10),(.62,.10)],'metall',6)+scheibe((*q,ZF+.57),(0,0,1),.10,'metall',6)+drehk((*q,ZF-.02),(0,0,1),[(0,.2),(.03,.2)],'metall',8))
    B.dazu(kiste((x+1.75,y-.5,.95),(.75,1.,1.1),'metall',farbe='grau')); B.dazu(kiste((x+1.75,y-.5,1.55),(.85,1.1,.12),'warn')); B.dazu(rohrzug([(x+1.75,y-1.,.6),(x+2.6,y-3.2,.55),(-2.6,1.6,.55),(-2.4,.8,1.6)],.15,'kabel',5)); B.dazu(drehk((x+1.75,y-.5,1.6),(0,0,1),[(0,.2),(.3,.2),(.3,.13),(.42,.13)],'glattstahl',8,farbe='orange'))
    # Stromerzeuger und Leuchte am Eingang, Kabel
    B.dazu(leg(kiste((0,0,1.),(2.6,1.7,1.6),'lamelle',stile={'Z':'glattstahl'},farbe='gruen',lokal=1)+drehk((.7,.3,1.8),(0,0,1),[(0,.2),(1.1,.2)],'metall',6,farbe='dunkel')+kiste((-.7,0,1.95),(.8,1.,.3),'warn'),(-11.6,-4.3,.35),80)); B.dazu(drehk((-12.2,4.2,.4),(0,0,1),[(0,.26),(6.,.18)],'metall',6)); B.dazu(leg(kiste((.3,0,0),(1.,1.4,.55),'glattstahl',stile={'z':'lampe'},farbe='dunkel'),(-12.2,4.2,6.4),-20,18)); B.lampe(-10.4,3.2,.5,6.5); B.lampe(-12.,4.2,6.2,1.8,st=.8); B.lampe(2.,0,.5,8.,st=.3)
    # ---- Schaden
    B.dazu(schutt(9.4,6.4,2.4,1.5,3,z=.4,n=8),n='DE'); B.dazu(trichter((12.6,-3.2,2.6),(.72,-.2,.75),1.7,5),n='DE'); B.dazu(schutt(-8.6,-4.6,1.5,.9,6,z=.4,n=5),n='DE'); B.dazu(leg(bresche((0,0,0),(0,0,1),1.2,7),(-7.4,-8.5,4.9)),n='DE')
    B.dazu(leg(blechloch((0,YB+1.55,ez+.6),(0,1,0),1.2,8)),n='DE',kn='TURRETEL'); B.dazu(blechloch((2.8,-YB,ez+4.3),(0,0,1),.95,9),n='DE',kn='TURRETEL')
    B.dazu(trichter((11.9,5.2,3.2),(.7,.35,.8),2.5,11),n='E'); B.dazu(schutt(8.6,2.6,2.9,1.7,12,z=.4,n=9),n='E'); B.dazu(schutt(6.6,-9.6,2.8,1.8,13,z=.4,n=8),n='E'); B.dazu(trichter((7.4,-10.,3.),(.4,-.6,.8),2.3,14),n='E'); B.dazu(blechloch((-2.6,-YB-1.55,ez-.8),(0,-1,0),1.7,15),n='E',kn='TURRETEL'); B.dazu(blechloch((-3.6,YB,ez+4.3),(0,0,1),1.05,16),n='E',kn='TURRETEL');
    for i,(a,q) in enumerate(((40,8.),(-70,8.6),(95,7.8),(-20,8.4))): a=math.radians(a); B.dazu(leg(sack(),(q*math.cos(a),q*math.sin(a),.4),i*50),n='DE'); B.dazu(leg(sack(),(q*math.cos(a)*.9+1,q*math.sin(a)*.9,.4),i*70+20),n='E')
    B.rauch((9.,5.,3.),(-7.,-8.,5.),(0.,0.,9.)); B.masse=(14,14,18); return B
def radar():
    """JBBFLAKR: Gittermast mit drehender Antenne, steht mit seiner Fussplatte 0,04 ueber dem Fundament von JBBFLAK"""
    B=Bau('JBBFLAKR'); x,y=RM_; z=ZF+.04
    B.dazu(koerper([(eck(1.2,6,30,x,y),z),(eck(1.2,6,30,x,y),z+.3)],'stahl','stahl',unten='tief',bolzen=0)); [B.dazu(drehk((x+.92*math.cos(a),y+.92*math.sin(a),z+.28),(0,0,1),[(0,.21),(.26,.21)],'metall',6)+scheibe((x+.92*math.cos(a),y+.92*math.sin(a),z+.54),(0,0,1),.21,'metall',6)) for a in np.radians(np.arange(0,360,60))]
    B.dazu(fachwerk((x,y,z+.3),(x,y,12.6),1.3,1.3,6,.15,'gruen')); B.dazu(leiter((x-.7,y,z+.3),10.,(-1,0),1.0,korb=False)); B.dazu(kiste((x+.95,y,4.6),(.7,1.2,1.8),'metall',farbe='grau')); B.dazu(rohrzug([(x+.95,y,3.8),(x+1.3,y-.3,3.),(x+1.75,y-.5,2.6),(x+1.75,y-.5,2.06)],.12,'kabel',5),n='HD'); B.dazu(rohrzug([(x+.95,y,3.8),(x+1.3,y-.2,2.9),(x+1.5,y+.3,2.5)],.12,'kabel',5),n='E')
    B.dazu(koerper([(eck(1.3,6,30,x,y),12.6),(eck(1.3,6,30,x,y),13.)],'stahl','stahl',unten='tief',bolzen=0)); B.dazu(drehk((x,y,13.),(0,0,1),[(0,.8),(.9,.8),(.9,.5),(1.3,.5)],'metall',10)); B.dazu(rohrzug([(x+.7,y+.3,5.4),(x+.7,y+.3,12.8)],.09,'kabel',4))
    B.knochen['RADAR']=((x,y,ZRAD),None); P=(x,y,ZRAD); n_=lambda S,**k:B.dazu(leg(S,P),kn='RADAR',**k); n_(drehk((0,0,-.2),(0,0,1),[(0,.55),(.5,.55),(.5,.3),(1.,.3)],'metall',10)+kiste((-.35,0,1.),(.9,1.6,1.),'glattstahl',farbe='dunkel')+[s for v in(-1,1) for s in stab((-.5,v*.6,.9),(.35,v*1.4,2.),.12,'metall')])
    def platte_(b,m): return kiste((0,m,0),(.4,b,2.4),'glattstahl',farbe='hell')+kiste((.24,m,0),(.12,b-.3,2.1),'lamelle',seiten='XyYzZ',farbe='zink',teil=.42,lokal=1)+kiste((0,m,1.42),(.5,b+.1,.36),'team')+kiste((-.28,m,0),(.2,b-.8,1.7),'team',seiten='xyYzZ')+[s for v in(-1,1) for s in kiste((-.3,m+v*(b/2-.4),0),(.3,.25,2.4),'glattstahl',farbe='dunkel')]
    A=(.55,0,1.95); n_(leg(platte_(4.4,0.),A,y=-10),n='HD'); n_(leg(platte_(2.5,-.95),A,y=-10),n='E'); n_(leg(leg(platte_(1.7,.85),(0,.3,0),-26,0,24),A,y=-10),n='E'); n_(leg(blechloch((.32,-1.1,.1),(1,0,0),.55,3),A,y=-10),n='DE'); n_(leg(blechloch((-.42,1.,-.1),(-1,0,0),.45,4),A,y=-10),n='D')
    B.anim['A']=(120,{'RADAR':drehung(120)}); B.masse=(14,14,18); return B
