"""JBBTURM Geschuetzturm gegen Bodenziele: sechseckiger Betonsockel mit Panzerplatten, drehbarer Panzerturm mit zwei Rohren.
Knochen: TURRET (Drehen), TURRETEL (Neigen), BARREL01/02 (Ruecklauf entlang x), MUZZLE01/02 (Muendungen), MUZZLEFX01/02 (Muendungsfeuer, von bau_aus angehaengt)"""
from bau_teile import *
ZT=9.5; EL=(5.0,0.,12.7); YR=1.85; XM=22.8      # Drehkranz, Neigeachse, Rohrabstand, Muendung
def sack(l=2.,b=1.05,h=.8,f=(174,157,120)):
    """ein Sandsack laengs x, Mitte unten in 0"""
    O=drehk((-l/2,0,0),(1,0,0),[(0,.22),(.14*l,.86),(.5*l,1.),(.86*l,.86),(l,.22)],'zelt',6,farbe=f)
    for s in O: s.P=s.P*(1,b/2,h/2)+(0,0,h/2)
    return O
def rohr():
    """Kanonenrohr ab x=0: Waermeschutzhuelle, Rauchabsauger, Muendungsbremse"""
    L=XM-9.2; O=drehk((0,0,0),(1,0,0),[(-1.2,.98),(1.3,.98),(1.45,.80),(5.6,.74),(5.7,.98),(7.7,.98),(7.8,.70),(L-2.2,.62),(L-2.1,.92),(L-.1,.92),(L,.80)],'glattstahl',12,glatt=False,farbe='gruen')+scheibe((L,0,0),(1,0,0),.80,'metall',12,farbe='dunkel')+scheibe((L+.02,0,0),(1,0,0),.46,'schwarz',10)
    O+=[s for x in(L-1.65,L-.75) for v in(-1,1) for s in kiste((x,v*.80,0),(.46,.30,.95),'schwarz',seiten='xXyYzZ')]
    return O+[s for x in(2.6,4.4) for s in drehk((x,0,0),(1,0,0),[(0,.84),(.22,.84)],'metall',10,farbe='dunkel')]
def bau():
    B=Bau('JBBTURM'); r=np.random.default_rng(5)
    B.dazu(platte(eck(13.),.45,oben='hexbeton',r=3.4,marken=[('sechseck',0,0,12.3,.35,'gelb'),('fleck',-10,3,2,.5)]))
    a0,a1=11.7,9.6; Q=[(eck(a0),.45),(eck(a0),1.7),(eck(a1),7.5),(eck(a1),8.9),(eck(a1-.5),9.3)]; B.dazu(koerper(Q,'beton','dach',tafel=(4.,3.),glatt_=0))
    B.dazu(koerper([(eck(a1+.16),8.0),(eck(a1+.16),8.5)],'bronze',unten='tief'))
    q=.866; n_=math.degrees(math.atan2((a0-a1)*q,5.8)); xm=(a0+a1)*q/2+.12; seite=lambda S,i:B.dazu(leg(S,(0,0,0),i*60)); lage=lambda S,dz=0.,dx=0.:leg(S,(xm+dx-dz*math.tan(math.radians(n_)),0,4.6+dz),y=-n_)
    for i in range(6):       # Kantenschutz an den Ecken
        a=math.radians(30+60*i); c,s=math.cos(a),math.sin(a); B.dazu(stab((c*(a0-.05),s*(a0-.05),.45),(c*(a0-.05),s*(a0-.05),1.7),.34,'stahl',farbe='gruen',bolzen=0)); B.dazu(stab((c*(a0-.05),s*(a0-.05),1.7),(c*(a1-.05),s*(a1-.05),7.5),.34,'stahl',farbe='gruen',bolzen=0))
    for i in(0,2,4): seite(lage(kiste((0,0,0),(.45,8.4,4.7),'stahl',farbe='gruen',platte=(4.2,2.4))),i)
    for i in(1,5): seite(lage(kiste((0,0,0),(.45,8.8,4.9),'stahl',farbe='hell',bolzen=0)+kiste((.26,0,0),(.12,7.9,4.1),'team',seiten='XyYzZ')),i)
    for k in(-1,0,1):        # Reaktivkacheln vorn
        for z in(-1.05,1.05): seite(lage(kiste((.42,k*2.6,z),(.55,2.4,1.9),'stahl',farbe='hell',bolzen=0)+[s for v in(-.8,.8) for s in kiste((.74,k*2.6+v,z+.55),(.12,.24,.24),'metall')]),0)
    seite(lage(kiste((.3,0,.8),(.3,5.,1.6),'lamelle',seiten='XyYzZ',farbe='grau')),2); seite(lage(kiste((.3,0,.8),(.3,5.,1.6),'lamelle',seiten='XyYzZ',farbe='grau')),4)
    # Eingang hinten: vorgezogener Betonkasten mit Stahltuer
    B.dazu(kiste((-10.1,0,3.6),(3.6,6.4,6.3),'beton',seiten='xyYZ',tafel=(3.2,3.2))); B.dazu(kiste((-10.1,0,6.95),(4.,6.9,.5),'stahl',farbe='gruen',bolzen=0)); B.dazu(kiste((-10.1,0,7.24),(3.2,5.6,.14),'team',seiten='xyYZ')); B.dazu(tuer((-11.9,0,.45),(-1,0),2.8,4.9,dach=False)); B.dazu(leg(kiste((0,0,0),(.8,1.1,.5),'glattstahl',stile={'z':'lampe'},farbe='dunkel'),(-12.2,0,6.3),y=-15)); B.lampe(-12.2,0,.5,5.,st=.5)
    # Beiwerk: Verteilerkasten, Kabelrohr, Munition, Sandsaecke, niedrige Leuchten (alles unter der Rohrbahn)
    B.dazu(leg(leg(kiste((0,0,1.7),(1.1,2.6,2.5),'metall',farbe='grau')+kiste((.6,0,1.8),(.12,2.1,1.8),'tuerblatt',farbe='grau')+rohrzug([(0,-.8,2.8),(0,-.8,3.7),(-1.4,-.8,4.)],.2,'rohr',6),(11.2,0,0)),(0,0,0),101))
    for i,(w_,rr,f) in enumerate(((131,11.7,'oliv'),(228,11.7,'gruen'))): a=math.radians(w_); B.dazu(leg(munkiste(2.8,1.4,1.2,f),(rr*math.cos(a),rr*math.sin(a),.45),w_+90)); B.dazu(leg(munkiste(2.8,1.4,1.2,f),(rr*math.cos(a),rr*math.sin(a),1.65),w_+84)) if i==0 else None
    for w0,w1 in((-38,38),(196,222)):
        for j in range(3):
            n=max(1,round(math.radians(w1-w0)*11.9/2.05)); 
            for i in range(n-(j%2)):
                w_=w0+(w1-w0)*(i+.5+(j%2)*.5)/n; a=math.radians(w_); rr=11.35/max(.866,math.cos((a+math.pi/6)%(math.pi/3)-math.pi/6)) if w0<0 else 11.5; rr=min(rr,12.2); B.dazu(leg(sack(2.15,1.15,.78),(rr*math.cos(a),rr*math.sin(a),.45+.68*j),w_+90+r.uniform(-5,5)))
    for w_ in(90,270):
        a=math.radians(w_); x,y=12.2*math.cos(a)*.92,12.2*math.sin(a)*.92; B.dazu(drehk((x,y,.45),(0,0,1),[(0,.3),(5.4,.2)],'metall',6)); B.dazu(leg(kiste((.3,0,0),(1.1,1.5,.6),'glattstahl',stile={'z':'lampe'},farbe='dunkel'),(x,y,5.9),w_,18)); B.lampe(x*1.05,y*1.05,.5,7.); B.lampe(x,y,5.7,1.8,st=.8)
    for v in(-1,1):          # Steigeisen neben dem Eingang
        for z in np.arange(2.2,8.6,.95): x=-(a0-(z-1.7)*(a0-a1)/5.8)*q if z<7.5 else -a1*q; B.dazu(stab((x-.32,v*4.3-.55,z),(x-.32,v*4.3+.55,z),.09,'metall')); [B.dazu(stab((x+.1,v*4.3+u,z),(x-.32,v*4.3+u,z),.08,'metall',3)) for u in(-.55,.55)]
    # Drehkranz
    B.dazu(drehk((0,0,9.2),(0,0,1),[(0,7.5),(.35,7.5),(.35,6.9)],'metall',24,glatt=False)); [B.dazu(kiste((7.2*math.cos(a),7.2*math.sin(a),9.62),(.34,.34,.2),'metall',z=math.degrees(a),farbe='dunkel')) for a in np.arange(0,6.28,math.pi/8)]
    # ---- Turm
    B.knochen['TURRET']=((0,0,ZT),None); T=lambda S,n=None:B.dazu(S,n=n,kn='TURRET'); U=A_([(6.0,-3.6),(6.0,3.6),(3.4,7.0),(-5.4,7.0),(-7.4,4.8),(-7.4,-4.8),(-5.4,-7.0),(3.4,-7.0)]); V=lambda f,dx=0.:U*f+(dx,0)
    T(drehk((0,0,9.3),(0,0,1),[(.2,6.5),(.9,6.5)],'glattstahl',24,farbe='dunkel'))
    T(koerper([(V(.90),10.0),(V(1.),11.4),(V(.96),13.7),(V(.72,-.4),15.7)],'stahl','stahl',unten='tief',farbe='gruen',platte=(4.6,3.),bolzen=0))
    for v in(-1,1):          # Keilpanzerung beiderseits der Blende
        W=[(5.4,v*3.7),(9.4,v*3.9),(6.2,v*7.3),(1.6,v*7.5),(1.6,v*6.)]; f=lambda z,k,x:([(a*k+x,b*(1-(1-k)*.3)) for a,b in W],z)
        T(koerper([f(10.7,.93,.2),f(11.9,1.,0),f(13.5,.98,0),f(15.0,.80,.5)],'stahl','stahl',unten='tief',farbe='hell',platte=(3.2,2.),bolzen=0))
        for i in range(4): T(leg(drehk((0,0,0),(1,0,0),[(0,.36),(1.5,.36)],'metall',8,farbe='dunkel')+scheibe((1.5,0,0),(1,0,0),.30,'schwarz',8),(-.2-i*1.0,v*6.75,13.35),v*52,-30))
        T(kiste((-1.6,v*6.98,13.2),(4.4,.7,1.),'glattstahl',farbe='dunkel'))
        T(leg(kiste((0,0,0),(5.2,.26,2.1),'team',seiten='xXyYzZ'),(-1.75,v*5.95,14.76),x=v*40.)); T(kiste((-2.2,v*7.02,12.5),(5.6,.3,1.5),'stahl',farbe='hell',bolzen=0)); [T(rohrzug([(x,v*6.9,11.5),(x,v*7.45,11.5),(x+1.2,v*7.45,11.5),(x+1.2,v*6.9,11.5)],.1,'metall',4)) for x in(-4.6,-1.8)]
        T(rohrzug([(-4.5,v*4.4,15.6),(-4.5,v*4.4,16.2),(-3.7,v*4.4,16.2),(-3.7,v*4.4,15.6)],.12,'metall',4))
    T(kiste((-3.6,0,15.78),(3.6,6.6,.18),'team',seiten='xXyYZ')); T(sechseckluke(.6,-2.4,15.7,1.55,'hell'))
    T(drehk((.8,2.5,15.7),(0,0,1),[(0,1.1),(.5,1.1),(.5,.75),(1.,.75)],'glattstahl',10,farbe='dunkel')); T(leg(koerper([([(-.9,-.95),(1.,-.8),(1.,.8),(-.9,.95)],0),([(-.9,-.95),(1.,-.8),(1.,.8),(-.9,.95)],1.7),([(-.7,-.7),(.8,-.6),(.8,.6),(-.7,.7)],2.)],'glattstahl','glattstahl',farbe='gruen')+kiste((1.03,0,.95),(.1,1.2,1.),'glas',rahmen=.1),(.8,2.5,16.7)))
    for y,h in((4.0,5.6),(-4.0,4.6)): T(drehk((-5.0,y,15.6),(0,0,1),[(0,.34),(.6,.34),(.6,.09),(h,.05)],'metall',5))
    T(drehk((-5.2,0,15.6),(0,0,1),[(0,.22),(1.6,.12)],'metall',6)+drehk((-5.2,0,17.2),(0,0,1),[(0,.3),(.35,.3)],'glattstahl',8,farbe='hell'))
    # Heckkorb: Rohrrahmen mit Kisten und Planenrolle
    P=[(-7.2,-4.4),(-9.6,-3.8),(-9.6,3.8),(-7.2,4.4)]
    for z in(11.2,12.4,13.6): [T(stab((*a,z),(*b,z),.12,'metall',4,farbe='gruen')) for a,b in zip(P,P[1:])]
    [T(stab((-9.6,y,11.2),(-9.6,y,13.6),.11,'metall',4,farbe='gruen')) for y in(-3.8,-1.9,0,1.9,3.8)]; T(kiste((-8.4,0,11.15),(2.4,7.6,.12),'gitter')); T(leg(munkiste(3.,1.7,1.5,'oliv'),(-8.4,-2.,11.2),90)); T(leg(munkiste(2.6,1.7,1.2,'sand'),(-8.4,1.2,11.2),92)); T(drehk((-8.4,-1.2,13.2),(0,1,0),[(0,.3),(.1,.62),(4.3,.62),(4.4,.3)],'zelt',8))
    # ---- Blende und Rohre
    B.knochen['TURRETEL']=(EL,'TURRET'); E=lambda S:B.dazu(S,kn='TURRETEL'); ez=EL[2]
    E(drehk((EL[0],-3.35,ez),(0,1,0),[(0,2.05),(6.7,2.05)],'glattstahl',16,farbe='dunkel')); E(zug([(5.2,ez-1.9),(8.5,ez-1.7),(9.9,ez-.7),(9.9,ez+.7),(8.3,ez+1.75),(5.2,ez+2.0)],-3.3,3.3,'stahl',farbe='gruen',platte=(3.3,2.),bolzen=0)); E(kiste((7.,0,ez+1.98),(2.3,1.3,.5),'glattstahl',y=2,farbe='dunkel'))
    E(kiste((9.98,0,ez+.15),(.16,1.1,.8),'glas',seiten='XyYzZ',rahmen=.12)); [E(drehk((9.8,v*YR,ez),(1,0,0),[(0,1.32),(.5,1.32),(.7,1.05)],'glattstahl',12,glatt=False,farbe='dunkel')) for v in(-1,1)]
    for i,v in enumerate((1,-1)): kn=f'BARREL{i+1:02d}'; B.knochen[kn]=((9.2,v*YR,ez),'TURRETEL'); B.dazu(leg(rohr(),(9.2,v*YR,ez)),kn=kn)
    for i,v in enumerate((1,-1)): B.knochen[f'MUZZLE{i+1:02d}']=((XM+.3,v*YR,ez),'TURRETEL')
    # ---- Schaden
    B.dazu(leg(bresche((0,0,0),(1,0,0),1.7,3),(xm+.35,2.4,4.2),y=-n_),n='D'); B.dazu(leg(leg(bresche((0,0,0),(1,0,0),1.9,4),(xm+.4,0,5.),y=-n_),(0,0,0),120),n='DE'); B.dazu(schutt(-6.2,10.,1.9,.9,5,z=.45,n=6),n='DE'); B.dazu(schutt(11.2,-3.,1.7,.8,6,z=.45,n=5),n='D')
    T(leg(blechloch((0,0,0),(0,0,1),1.3,8),(-3.4,2.1,15.9)),'DE'); T(blechloch((-3.6,-7.1,12.4),(0,-1,0),1.3,9),'DE')
    B.dazu(leg(bresche((0,0,0),(1,0,0),3.,13),(xm+.75,1.0,4.6),y=-n_),n='E'); B.dazu(schutt(11.1,1.6,3.2,2.2,14,z=.45,sx=.62,sy=1.3,n=10),n='E'); B.dazu(leg(leg(bresche((0,0,0),(1,0,0),2.7,15),(xm+.4,.6,5.),y=-n_),(0,0,0),-60),n='E'); B.dazu(schutt(6.,-9.9,2.8,1.7,16,z=.45,sy=.7,n=8),n='E'); B.dazu(leg(bresche((0,0,0),(-1,0,0),2.2,17,.8),(-11.95,1.4,4.6)),n='E'); B.dazu(schutt(-11.2,3.8,1.8,1.3,18,z=.45,n=6),n='E')
    T(blechloch((-3.,7.1,12.3),(0,1,0),1.8,19),'E'); T(leg(blechloch((0,0,0),(1,0,.5),1.5,20),(8.1,-5.4,12.9),-38),'E'); T(leg(blechloch((0,0,0),(0,0,1),1.8,21),(-2.2,-1.9,15.9)),'E')
    B.dazu(leg(kiste((0,0,0),(.45,5.2,4.2),'stahl',farbe='hell',bolzen=0)+kiste((.26,0,0),(.12,4.4,3.4),'team',seiten='XyYzZ'),(9.6,-7.4,1.6),-40,-68,10),n='E')
    B.rauch((-3.4,2.1,16.),(9.,2.,5.),(-5.6,-9.,4.)); B.masse=(13,13,20); return B
if __name__=='__main__': b=bau(); print(b.knochen)
