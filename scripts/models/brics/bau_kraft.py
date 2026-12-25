"""JBBKRAFT Gasturbinen-Kraftwerk: zwei liegende Turbinenhallen mit Ansaugfiltern, zwei schlanke Kamine, Kugelgastank, Rohrbruecke, drei Transformatoren"""
from bau_teile import *
def trafo(x,y):
    """Transformator: Kessel, Kuehlrippen, Ausgleichsgefaess, drei Durchfuehrungen"""
    O=auf(0,0,.3,12.,9.4,.7,'beton',glatt_=1)+auf(0,0,1.,7.6,4.6,.5,'glattstahl',farbe='dunkel')+auf(0,0,1.5,7.6,4.4,5.4,'stahl',platte=(3.8,2.7),farbe='hell')+kiste((0,0,7.05),(8.2,5.,.3),'glattstahl',farbe='gruen')
    for v in(-1,1): O+=kiste((0,v*3.2,3.9),(6.8,1.7,4.2),'rippen',seiten='xXyYzZ',lokal=1)+[s for q in(-2.,2.) for s in stab((q,v*2.2,6.2),(q,v*3.2,6.2),.22,'metall')]
    O+=drehk((-3.,-.6,9.4),(1,0,0),[(0,.1),(.12,.95),(5.,.95),(5.12,.1)],'rohr',12,schelle=2.4)+[s for q in(-2.2,1.4) for s in kiste((q,-.6,8.),(.4,.7,1.8),'glattstahl')]+rohrzug([(2.1,-.6,9.4),(3.3,-.6,9.4),(3.3,-.6,7.1)],.2,'metall',6)
    for q in(-2.4,0,2.4): O+=drehk((q,1.4,7.2),(0,0,1),[(0,.62),(.3,.62),(.3,.42),(3.,.30)],'porz',10)+drehk((q,1.4,10.2),(0,0,1),[(0,.12),(.1,.34),(.4,.34),(.5,.1)],'metall',8)
    return leg(O+kiste((-3.95,0,3.6),(.5,2.2,2.6),'glattstahl',farbe='grau')+schieber((3.5,-1.4,7.2),.5),(x,y,0))
def halle(B,y,g,i0):
    U=[(-6.8,1.4),(6.8,1.4),(6.8,8.2),(4.4,13.2),(-4.4,13.2),(-6.8,8.2)]; V=lambda d:[(p*(1+d/6.),1.4 if q<2 else q+d*.55) for p,q in U]
    B.dazu(auf(-1,y,.3,46,16.,1.1,'beton'),None); m=lambda S:leg(S,(0,y,0))
    B.dazu(m(zug(U,-21,20,['well','well','stahl','stahl','stahl','well'],'stahl','x',offen=(0,),farbe='gruen')),g); 
    for s in B.S[-7:]:
        if s.stil=='well': s.k={**s.k,'farbe':'blech'}
    for x in(-21.,-13.8,-1.4,11.,20.): B.dazu(m(zug(V(.42),x-.45,x+.45,'glattstahl','glattstahl','x',offen=(0,),farbe='hell')),g)
    B.dazu(m(kiste((0,0,13.35),(33.,2.6,.3),'riffel')),g)
    # Turbinenluefter auf dem First
    for j,x in enumerate((-7.6,4.8)):
        F,D=luefter(4.1,2.7); B.dazu(leg(F,(x,y,13.2)),g); kn=f'LUEFTER{i0+j:02d}'; B.dazu(leg(D,(x,y,13.2)),n='HD',kn=kn); B.knochen[kn]=((x,y,13.2),None); B.dazu(leg(D,(x+.6,y,12.6),x=9,y=6),g,'E')
    # Spielerfarbe auf den schraegen Dachflaechen
    for v in(-1,1):
        for x0,x1 in((-12.8,-2.4),(-.4,10.),(12.,19.)):
            f=lambda x,t:(x,y+v*(6.8-2.4*t+.10),8.2+5.*t+.10); B.dazu([Stueck([[f(x0,.12),f(x0,.88)],[f(x1,.12),f(x1,.88)]],'team' if x0>-1 or v<0 else 'stahl',(0,v,.6),uv='eben')],g)
    # Tueren, Wartungsklappen, Leitern an den Seiten
    for v in(-1,1):
        B.dazu(tuer((15.4,y+v*6.8,1.4),(0,v),3.2,6.),g); B.dazu(kiste((3.,y+v*6.9,4.6),(5.6,.3,4.4),'lamelle',seiten='xXyYzZ'),g); B.dazu(kiste((-6.4,y+v*6.95,4.2),(4.6,.4,3.6),'stahl',seiten='xXyYzZ',farbe='hell'),g); B.dazu(leiter((-17.6,y+v*6.7,1.4),7.,(0,v),korb=False),g)
    # Ansaugfilter: aufgestaendertes Filterhaus mit Regenhauben
    X0,X1,b=22.6,33.4,7.3
    for x in(X0+.8,X1-.8):
        for v in(-1,1): B.dazu(stuetze(x,y+v*(b-.9),.3,6.2,1.),None)
    B.dazu(kiste(((X0+X1)/2,y,13.),(X1-X0,2*b,13.),'stahl',stile={'X':'filter'},platte=(5.4,4.3),farbe='gruen',**{}),g+'f')
    for z in(8.6,12.8,17.): B.dazu(leg(kiste((1.3,0,0),(3.,2*b+.5,.28),'glattstahl',farbe='hell'),(X1-.1,y,z+1.),y=33),g+'f'); B.dazu([s for v in(-1,1) for s in flaeche([(X1,y+v*b,z+1.),(X1+2.4,y+v*b,z-.6),(X1,y+v*b,z-.6)],0,'glattstahl',(0,v,0),farbe='hell')],g+'f')
    for v in(-1,1): B.dazu(kiste(((X0+X1)/2,y+v*(b+.12),12.6),(7.6,.26,8.6),'filter',seiten='xXyYzZ',tasche=2.4),g+'f')
    B.dazu(kiste(((X0+X1)/2,y,19.7),(X1-X0+.7,2*b+.7,.5),'glattstahl',farbe='hell'),g+'f'); B.dazu(kiste(((X0+X1)/2+1.6,y,20.05),(5.4,2*b-1.6,.26),'team',seiten='xXyYZ'),g+'f'); B.dazu(leg(lueftungshaube(.8,1.8),(X0+2.,y-4,19.9)),g+'f'); B.dazu(sechseckluke(X0+2.2,y+2.6,19.9,1.3),g+'f')
    B.dazu(gelaender([(X0+.2,y-b,19.95),(X1-.2,y-b,19.95),(X1-.2,y+b,19.95),(X0+.2,y+b,19.95)],2.2,True,teil=4.8),g+'f'); B.dazu(leiter((X0+4.,y-b,.3),20.6,(0,-1)),g+'f')
    # Uebergang Filterhaus zur Halle
    B.dazu(koerper([([(23.,y-5.8),(23.,y+5.8),(20.,y+4.6),(20.,y-4.6)],3.),([(23.,y-5.8),(23.,y+5.8),(20.,y+4.6),(20.,y-4.6)],12.6)],'glattstahl','glattstahl',farbe='grau'),g)
    # Abgaskanal und Kamin
    a=lambda x,b_,z0,z1:[(x,y-b_,z0),(x,y+b_,z0),(x,y+b_,z1),(x,y-b_,z1)]; P,Q=a(-21.4,5.2,2.6,11.6),a(-27.6,3.4,2.6,12.6)
    for j in range(4): k_=(j+1)%4; mi=(A_(P[j])+P[k_])/2-A_((-21.4,y,7)); B.dazu([Stueck([[P[j],Q[j]],[P[k_],Q[k_]]],'stahl',mi,uv='eben',farbe='grau',bolzen=0)],g)
    B.dazu(kiste((-22.4,y,7.1),(1.,11.6,10.2),'glattstahl',farbe='dunkel'),g)
    x=-31.; k='kamin%d'%i0; B.dazu(auf(x,y,.3,10.4,10.4,1.3,'beton'))
    B.dazu(koerper([(eck(4.9,8,22.5,x,y),1.6),(eck(4.9,8,22.5,x,y),13.6),(eck(3.4,8,22.5,x,y),16.4)],['stahl','glattstahl'],farbe='gruen',platte=(3.8,4.)),k)
    B.dazu(koerper([(eck(5.1,8,22.5,x,y),12.2),(eck(5.1,8,22.5,x,y),13.1)],'bronze'),k)
    ks=[(16.2,2.75),(25.,2.6)]; ko=[(25.,2.6),(37.2,2.4),(37.2,2.75),(38.,2.75),(38.,2.1),(34.,2.1)]
    B.dazu(drehk((x,y,0),(0,0,1),ks,'rohr',16,schelle=4.4,farbe=(168,168,160)),k); O=drehk((x,y,0),(0,0,1),ko[:2],'rohr',16,schelle=4.,farbe=(168,168,160))+drehk((x,y,0),(0,0,1),ko[1:4],'glattstahl',16,farbe='dunkel')+drehk((x,y,0),(0,0,1),ko[3:],'tief',16,aus='innen')+drehk((x,y,0),(0,0,1),[(32.4,2.56),(34.8,2.52)],'team',16)
    O+=scheibe((x,y,34.1),(0,0,1),2.1,'schwarz',16); w_=np.radians(np.arange(8)*45+22.5); pl=[(x+4.3*math.cos(t),y+4.3*math.sin(t),27.2) for t in w_]
    pf=koerper([(eck(2.55,8,22.5,x,y),26.4),(eck(4.6,8,22.5,x,y),26.9),(eck(4.6,8,22.5,x,y),27.2),(eck(2.5,8,22.5,x,y),27.2)],['glattstahl','glattstahl','gitter'],keinschatten=1,farbe='hell')+gelaender(pl,2.2,True,teil=4.,fuss=False)+leiter((x,y-2.6,16.6),20.6,(0,-1))
    B.dazu(O+pf,k,'HD')
    if i0==3: B.dazu(leg(O+pf),k,'E')                      # dieser Kamin neigt sich nur
    else: B.dazu(leg(leg(O,(-x,-y,-25)),(-20.5,-7.4,16.2),z=-9,y=83),n='E')      # der andere bricht ab und liegt quer
def bau():
    B=Bau('JBBKRAFT'); U=[(-39,-23),(-24,-39),(24,-39),(39,-24),(39,23),(24,39),(-25,39),(-39,24)]
    B.dazu(platte(U,.35,r=5.2,marken=[('spur',[(38,-20),(18,-19),(-24,-19),(-34,-26)],6.,.5),('spur',[(38,-19),(24,-20),(10,-19)],6.,.4),('linie',-24,-20.3,36,-20.3,.4,'gelb'),('linie',-24,-17.4,36,-17.4,.4,'gelb'),('fleck',-2,-20,5,.5),('fleck',28,20,4,.5),('schraeg',-8,18.4,4,21,2.4,'gelb')]))
    halle(B,-8.6,'hA',1); halle(B,8.6,'hB',3)
    # Rohre im Gang zwischen den Hallen
    B.dazu(rohrbuendel([(-24,0,2.4),(21.,0,2.4)],2,.62,1.5,('gelb','zink'),schelle=6.)); B.dazu([s for x in(-18,-6,6,18) for s in auf(x,0,.3,.7,3.4,1.5,'glattstahl')]); B.dazu(steg((-19,0,5.2),(19.4,0,5.2),2.,(0,0)))
    # Kugelgastank auf sechs Stuetzen
    X,Y,Z,R=16.5,27.6,14.6,8.9; t=np.linspace(-90,90,13); pr=[(Z+R*math.sin(math.radians(a)),max(.02,R*math.cos(math.radians(a)))) for a in t]
    for a,b,st,fa in((0,5,'glattstahl','weiss'),(5,7,'glattstahl',(214,212,202)),(7,10,'team',None),(10,12,'glattstahl','weiss')): B.dazu(drehk((X,Y,0),(0,0,1),pr[a:b+1],st,24,**(dict(farbe=fa) if fa else {})),'kugel')
    B.dazu(drehk((X,Y,0),(0,0,1),[(Z-.35,R+.06),(Z+.35,R+.06)],'bronze',24),'kugel'); B.dazu(koerper([(eck(R+2.6,6,0,X,Y),.3),(eck(R+2.6,6,0,X,Y),1.)],'beton','estrich'))
    fu=[(X+(R*.99)*math.cos(math.radians(60*i)),Y+(R*.99)*math.sin(math.radians(60*i))) for i in range(6)]
    for i,(x,y) in enumerate(fu):
        B.dazu(auf(x,y,1.,2.,2.,.8,'beton',60*i,glatt_=1)); B.dazu(drehk((x,y,1.8),(0,0,1),[(0,.62),(Z-1.4,.62),(Z-.6,.2)],'rohr',10,farbe='hell',schelle=20.)); u,v=fu[(i+1)%6]; B.dazu(stab((x,y,3.4),(u,v,10.6),.17,'metall')+stab((u,v,3.4),(x,y,10.6),.17,'metall')+stab((x,y,10.8),(u,v,10.8),.2,'glattstahl',farbe='hell'))
    n=14; P=[(X+(R*math.cos(math.radians(e))+1.3)*math.cos(q),Y+(R*math.cos(math.radians(e))+1.3)*math.sin(q),Z+R*math.sin(math.radians(e))-.5) for e,q in zip(np.linspace(-62,66,n),np.linspace(-1.9,.9,n))]
    for a,b in zip(P,P[1:]): m=(A_(a)+b)/2; B.dazu(kiste(m,(2.2,1.9,.2),'riffel',z=math.degrees(math.atan2(m[1]-Y,m[0]-X))+90,farbe='gelb',seiten='xXyYzZ'),'kugel')
    B.dazu(gelaender([A_(p)+.75*A_((math.cos(q),math.sin(q),0)) for p,q in zip(P,np.linspace(-1.9,.9,n))],2.2,teil=3.,fuss=False),'kugel'); B.dazu(stab(P[0],(*P[0][:2],1.),.2,'metall',4)); B.dazu(koerper([(eck(3.,6,0,X,Y),Z+R-.5),(eck(3.,6,0,X,Y),Z+R-.2)],'glattstahl','riffel',farbe='hell'),'kugel'); B.dazu(gelaender([(*p,Z+R-.2) for p in eck(2.9,6,0,X,Y)],2.1,True,teil=3.2),'kugel'); B.dazu(leg(lueftungshaube(.5,1.8),(X,Y,Z+R-.2)),'kugel')
    # Rohrbruecke: vom Tank an der Vorderkante entlang zu beiden Filterhaeusern
    for y in(20.6,9.,-2.,-13.): B.dazu(rohrjoch(36.,y,7.,4.,'x'))
    B.dazu(rohrzug([(X,Y,Z-R+.2),(X,Y,3.6),(31.4,Y,3.6),(35.,Y-4.2,3.6),(35.,Y-6.,8.9),(35.,-15.,8.9),(35.,-15.,1.),],.95,'rohr',12,farbe='gelb',schelle=6.,enden=True)); B.dazu(rohrzug([(37.,23.6,1.),(37.,22.4,8.7),(37.,-15.6,8.7),(37.,-15.6,1.)],.75,'rohr',10,farbe='zink',band='blau')); B.dazu(rohrzug([(36.,21.4,8.5),(36.,-14.,8.5)],.34,'rohr',6,farbe='gruen'))
    for y in(8.6,-8.6): B.dazu(rohrzug([(35.,y+5.4,8.9),(35.,y+5.4,3.2),(27.,y+5.4,3.2),(22.,y+3.,3.2)],.62,'rohr',10,farbe='gelb')); B.dazu(schieber((30.6,y+5.4,3.7),1.,'rot')); B.dazu(kiste((30.6,y+5.4,3.2),(1.5,1.7,1.7),'glattstahl',farbe='rot'))
    B.dazu(schieber((26.4,Y,4.4),1.1,'rot')); B.dazu(kiste((26.4,Y,3.6),(1.8,2.3,2.3),'glattstahl',farbe='rot')); B.dazu(kiste((36,-15.6,1.),(5.,4.6,1.4),'beton',glatt_=1)); B.dazu(kiste((36.6,23.4,.8),(3.,2.6,1.2),'beton',glatt_=1))
    # Transformatoren mit Brandwaenden und Abspannportal
    for i,x in enumerate((-15.5,0.,15.5)): B.dazu(trafo(x,-28.6),'trafo%d'%i)
    for x in(-23.,-7.75,7.75,23.): B.dazu(auf(x,-28.4,.3,1.,11.4,9.6,'beton',tafel=(3.8,3.2))); B.dazu(kiste((x,-28.4,10.),(1.3,11.7,.35),'bronze' if abs(x)>20 else 'beton',glatt_=1))
    for x in(-23.,0.,23.): B.dazu(auf(x,-36.2,.3,2.6,2.6,.9,'beton',glatt_=1)); B.dazu(fachwerk((x,-36.2,1.2),(x,-36.2,17.4),1.5,n=7,r=.17,farbe='hell'),'portal')
    B.dazu(fachwerk((-24.,-36.2,16.6),(24.,-36.2,16.6),1.5,n=20,r=.17,farbe='hell'),'portal')
    for x in(-15.5,0.,15.5):
        for q in(-2.4,0,2.4): B.dazu(drehk((x+q,-36.2,15.7),(0,0,-1),[(0,.14),(.2,.42),(2.4,.36),(2.7,.12)],'porz',8),'portal'); B.dazu(kabel((x+q,-27.2,10.7),(x+q,-36.2,13.),.5,.12),None,'HD')
    for q in(-5.6,5.6): B.dazu(kiste((q*3.4,-22.4,2.7),(3.2,1.6,4.6),'team'),None); B.dazu(kiste((q*3.4,-22.4,.5),(3.8,2.2,.5),'beton',glatt_=1)); B.dazu(kiste((q*3.4+3.4,-22.4,2.3),(2.8,1.6,3.8),'glattstahl',farbe='grau'))
    # Warte
    X,Y=-14.,28.; V=[(X-11,Y-6.4),(X+8,Y-6.4),(X+11,Y-3),(X+11,Y+6.4),(X-11,Y+6.4)]; B.dazu(koerper([(V,.3),(V,3.8)],'beton'),'warte'); B.dazu(koerper([(A_(V)*1.,3.8),(A_(V)*1.,6.6)],'fenster'),'warte'); W=A_(V); W=W.mean(0)+(W-W.mean(0))*1.05; B.dazu(koerper([(V,6.6),(W,6.8),(W,8.8)],['tief','beton'],'dach',glatt_=1),'warte')
    B.dazu(kiste((X-3,Y,9.),(9.,9.4,.4),'team',seiten='xXyYZ'),'warte'); B.dazu(leg(klima(4.6,3.4,2.2),(X+6,Y+2.6,8.8)),'warte'); B.dazu(leg(klima(3.4,2.8,1.8),(X+5.6,Y-2.6,8.8)),'warte'); B.dazu(antenne(X-9,Y+4.6,8.8,8.),'warte'); B.dazu(tuer((X-6,Y-6.4,.3),(0,-1),3.4,6.),'warte'); B.dazu(tuer((X+11,Y+2,.3),(1,0),3.4,6.),'warte')
    # Kabelpritsche von der Warte zu den Kaminen, Kleinzeug, Masten
    B.dazu(rohrbuendel([(X-11,Y-2.,5.),(-33.,Y-2.,5.),(-33.,14.6,5.)],3,.26,.6,('dunkel','grau','dunkel'),(.7,.7))); B.dazu(stuetze(-30.,Y-2.,.3,4.4,.7)); B.dazu(stuetze(-33.,19.,.3,4.4,.7))
    for x,y,s_,d in((1.,20.6,1,2),(27.,-21.6,0,0),(-31.,-25.6,2,40)): B.dazu(leg(stapel(s_),(x,y,.35),d))
    for i,(x,y) in enumerate(((36.8,-20.6),(-36.6,-20.),(-37,21))): B.dazu(poller(x,y,2.4))
    B.dazu(leg(drehk((0,0,0),(1,0,0),[(0,.05),(.4,1.1),(7.,1.1),(7.4,.05)],'rohr',12,farbe='weiss',schelle=3.),(-1.9,34.6,2.2)))
    B.dazu([s for x in(-.4,4.) for s in auf(x,34.6,.3,.6,1.8,.9,'beton',glatt_=1)])
    lampenmast(B,32.5,-26,17,150); lampenmast(B,-32,-29.5,17,40); lampenmast(B,3,37,16,-90); lampenmast(B,-36.5,27,15,-30,1); [B.lampe(-27.2,y,29.6,1.5,(255,70,50),.8) for y in(-8.6,8.6)]; B.lampe(15,-19,.4,8); B.lampe(-4,-19,.4,8)
    # Schaden
    B.dazu(bresche((-9.,-15.45,5.6),(0,-1,0),2.6,1,.9),n='DE'); B.dazu(schutt(-9.,-17.6,3.2,1.6,2),n='DE'); B.dazu(bresche((28.,-15.95,14.),(0,-1,0),2.7,3),n='DE'); B.dazu(schutt(27.,-19.,2.8,1.1,4),n='DE'); B.dazu(schutt(8.,21.,2.6,1.,5),n='DE'); B.dazu(bresche((12.,-6.6,13.25),(0,0,1),2.,6),n='DE')
    k=(16.5,27.6,14.6); B.dazu(bresche(A_(k)+8.95*A_((.34,-.86,.38)),(.34,-.86,.38),3.4,7),n='E'); B.dazu(bresche((-13.5,8.6,13.4),(0,0,1),3.,8),n='E'); B.dazu(bresche((10.,-15.45,5.6),(0,-1,0),3.4,9,.9),n='E'); B.dazu(schutt(11.,-18.,4.6,2.8,10),n='E'); B.dazu(schutt(-13.,-25.,6.4,3.4,11),n='E'); B.dazu(schutt(27.,0.,5.4,3.4,12),n='E'); B.dazu(schutt(-29.,-9.,6.6,4.,13),n='E'); B.dazu(schutt(17,20,4,1.6,14),n='E')
    B.sturz.update(kamin1=((-31,-8.6,1.6),(0,-4,3),(0,0,-3.4)),kamin3=((-31,8.6,1.6),(0,-10,-6),(0,0,-1.6)),kugel=((16.5,27.6,14.6),(12,14,10),(1.5,-1.4,-3.6)),hA=((0,-8.6,1),(0,-2.2,2.6),(0,0,-1.8)),hB=((0,8.6,1),(0,2,-1.6),(0,0,-1.)),hAf=((28,-8.6,6),(4,11,-7),(1.,-.6,-3.4)),hBf=((28,8.6,6),(-3,-5,4),(0,0,-1.4)),trafo0=((-15.5,-28.6,1),(5,6,-12),(0,0,-.8)),portal=((0,-36.2,1),(0,0,13),(0,0,-.6)),warte=((-14,28,0),(0,2,3),(0,0,-1.4)))
    B.rauch((-9.,-9.,14.),(16.5,25.,22.),(28.,-8.6,18.))
    N=120; B.anim['A']=(N,{f'LUEFTER{i:02d}':drehung(N,v) for i,v in((1,2),(2,-2),(3,2),(4,-2))}); B.masse=(39,39,38); return B
