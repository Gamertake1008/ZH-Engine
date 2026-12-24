"""Kugelblitzwerfer, Wolkenfaenger, Donnertrommel, Blitzreiher, Gewitterdrache und die beiden Geschosse"""
from fz_a import *
def schale(o,ax,r,tief=.62,innen='kupferblech',aussen='nachtwolke',**k):
    """Schalenelektrode: gewoelbt, offen in Richtung ax, Wulstrand"""
    a=e_(ax); o=c(o,float); T=np.linspace(0,1,7); P=[(-tief*r*(1-t*t),max(.02,r*math.sin(t*pi/2))) for t in T]; return [dreh(o,a,P,innen,24,ref=('dir',*a),dichte=1.1,**k),dreh(o-a*.22,a,P,aussen,24,ref=('dir',*-a),g=2.0,**k)]+ring(o,a,r,.36,'gold',24,7,**k)+[dreh(o-a*tief*r*.98,a,[(0,r*.34),(.10,r*.34),(.45,r*.16),(r*.42,r*.10),(r*.46,.02)],'gold',12,**k)]
def kugelblitzwerfer():
    K=kn(TURRET=('CHASSIS',(-4.4,0,6.4)),TURRETEL=('TURRET',(-6.4,0,11.0),28),SMOKE01=('CHASSIS',(5.6,4.9,11.6))); K['MUZZLE']=('TURRETEL',form.np.array((-6.4,0,11.0))+neig_(28)@c((13.4,0,0)),28); S=raeder(K,(11.8,6.4,-6.0,-11.6),5.0,2.35,2.1)
    S+=quader(-15,14.4,-2.7,2.7,2.2,4.0,'stahlblau')+stumpf((-15.6,5.6,6.0,6.0),(-15.2,5.6,5.8,5.8),4.0,6.0,'nacht','stahlblau',hinten='lamellen',boden='dunkel')+zierband(-15.4,5.6,5.95,5.95,4.5,1.0)
    # breites niedriges Fahrerhaus mit Tonnendach und Drachenstirn
    S+=stumpf((6.0,16.8,5.6,4.6),(6.4,15.8,5.4,4.3),2.5,6.2,'nacht',vorn='lamellen',boden='dunkel')+zierband(6.4,15.8,5.45,4.35,5.3,.8,'leiwenb')+stumpf((6.8,13.4,5.1,4.2),(7.2,12.2,4.8,3.9),6.2,8.8,'fenster','lack',vorn='glas',m=1,n=4)
    G=[]
    for x in np.linspace(5.8,13.4,5): b=5.5-(x-5.8)*.12; G.append([(x+.5*abs(s)**3*(1 if x>10 else -1),b*1.06*s,8.7+1.9*(1-abs(s)**2.2)+.45*abs(s)**6) for s in np.linspace(-1,1,13)])
    S+=[Stueck(G,'ziegel',('dir',0,0,1),uv=('x','y'),quer=0),Stueck([[(p[0],p[1],p[2]-.3) for p in q] for q in G],'sparren',('dir',0,0,-1),dichte=.6),Stueck([[p,(p[0],p[1],p[2]-.35)] for p in G[-1]],'traufe',('dir',1,0,0)),Stueck([[p,(p[0],p[1],p[2]-.35)] for p in G[0]],'traufe',('dir',-1,0,0))]+schlauch([c(q[6])+(0,0,.12) for q in G],.26,'gold',6)
    for i in(0,-1): S+=schlauch([c(p)+(0,0,.1) for p in G[i]],.17,'gold',5)
    for v in(1,-1):
        for x in(11.8,6.4): S+=schwinge(x,v,4.0,6.5,2.35,2.75,20,160,st='team')
        for x in(-6.0,-11.6): S+=schwinge(x,v,4.0,6.5,2.35,2.75,12,168,st='nachtwolke')
        S+=scheinwerfer(16.7,v*3.4,4.3,.55)+auspuff(5.6,v*4.9,6.0,5.4,.36)+quader(-2.2,2.6,v*4.2,v*6.3,2.3,4.0,'lackwolke')+warnschild((.2,v*6.32,3.2),(0,v,0),1.3)+teamdeck(-15.0,-11.4,v*2.2,v*5.6,6.06)+teamdeck(1.0,5.2,v*3.4,v*5.6,6.06)
    for v in(1,-1):
        for x in(-13.2,): S+=[dreh((x,v*1.0,6.0),(0,0,1),[(0,.6),(.3,.85),(1.6,.95),(2.3,.7),(2.6,.5)],'porz',12,ringe=4)]+reif((x,v*1.0,8.8),(0,0,1),.5,.2,'gold',12)+leitung((x,v*1.0,8.9),(-8.6,v*1.6,7.6),.3,.14)
    S+=quader(16.0,17.4,-4.9,4.9,1.9,2.9,'goldband')+tafel((16.4,0,4.4),(1,0,.2),1.6,1.6)
    # Lafette: Drehkranz, zwei Boecke, hinten Speicherspule als Gegengewicht
    T=[dreh((-4.4,0,6.0),(0,0,1),[(0,4.6),(.5,4.8),(1.3,4.8),(1.4,4.4)],'leiwen',26),dreh((-4.4,0,7.4),(0,0,1),[(0,4.4),(.3,2.0)],'stahlblau',26)]+teamring((-4.4,0,7.46),(0,0,1),3.0,4.3,26); T[-1].P[0,:,2]+=.18
    for v in(1,-1): T+=stumpf((-9.6,-2.4,.55,.55),(-7.6,-5.0,.5,.5),7.4,11.4,'nachtwolke',cy=v*2.7,g=1.6)+[dreh((-6.4,v*2.1,11.0),(0,v,0),[(0,1.3),(.1,1.5),(1.3,1.5),(1.4,1.1)],'goldband',16),*bildscheibe((-6.4,v*3.54,11.0),(0,v,0),1.12,'medaillon',n=16)]
    o=c((-6.4,0,11.0)); R=[dreh(o-(2.6,0,0),(1,0,0),[(0,.6),(.05,1.75),(3.6,1.75),(4.6,1.2)],'lackwolke',18,g=1.6),dreh(o-(6.4,0,0),(1,0,0),[(0,1.6),(.1,1.9),(.6,1.9),(.7,1.5)],'goldband',18)]+spule(o-(5.7,0,0),(1,0,0),3.0,1.6,n=18)+reif(o-(6.6,0,0),(1,0,0),1.5,.45)+[scheibe(o-(6.7,0,0),(-1,0,0),1.5,'kupferblech',16)]+isolator(o+(2.0,0,0),(1,0,0),3.6,1.3,5,14)+[dreh(o+(5.6,0,0),(1,0,0),[(0,.9),(.05,1.9),(.8,1.9),(.85,1.0)],'goldband',18)]
    m=o+(9.6,0,0)
    for v in(1,-1):
        R+=schale(m+(0,v*3.5,0),(0,-v,0),3.9)+schlauch(kurve([o+(3.4,v*1.0,0),o+(3.9,v*4.4,0),o+(6.2,v*7.0,0),m+(.2,v*6.1,0)],9),[.62,.62,.58,.55,.52,.50,.5,.5,.5],'schuppe',9,g=.6)+teamring(m+(0,v*3.32,0),(0,-v,0),3.2,3.75,24)
        for q in(1,-1): R+=stange(o+(6.0,v*.8,q*1.2),m+(-1.2,v*4.0,q*3.4),.20,'gold',6)
    for q in range(3): d=c((0,math.cos(q*2*pi/3+pi/2),math.sin(q*2*pi/3+pi/2))); R+=schlauch(kurve([o+(6.2,0,0)+d*1.1,o+(7.0,0,0)+d*2.0,m+d*2.15,m+(1.6,0,0)+d*1.5],8),[.26,.26,.24,.22,.19,.15,.1,.03],'gold',6)
    R+=kugel(m,1.05,'porz',14,9,ringe=4)+kugel(m,1.62,'GLUT',14,9)+kugel(m,1.25,'GLUT',14,9); bewege(R,ry(28),o=o)
    return S+an(T,'TURRET')+an(R,'TURRETEL'),K,{}
def wolkenfaenger():
    K=kn(TURRET=('CHASSIS',(-.6,0,8.0)),TURRETEL=('TURRET',(-.6,0,11.4),58),SMOKE01=('CHASSIS',(-10,0,8))); n_=neig_(58); P0=c((-.6,0,11.4))
    for i,v in enumerate((1,-1)): K[f'MUZZLE{i+1:02}']=('TURRETEL',P0+n_@c((13.2,v*4.3,0)),58)
    X=(5.0,0,-5.0); lauf=[(9.2,2.9,1.7)]+[(x,2.1,2.1) for x in X]+[(-9.2,2.9,1.7)]; S=kette(K,6.5,3.2,[lauf[0],lauf[1],lauf[-2],lauf[-1]],lauf)
    # runder Wolkenaltar aus drei Marmorstufen
    S+=stumpf((-10.4,9.6,4.7,4.7),(-10.8,11.0,4.7,4.7),1.3,4.4,'nacht',vorn='lamellen',hinten='lamellen',boden='dunkel')
    for r,z,h in((9.6,4.9,1.0),(7.9,5.9,1.0)): S+=[dreh((-.6,0,z),(0,0,1),[(0,r-.3),(.02,r),(h*.75,r),(h*.78,r+.22),(h,r+.22),(h+.02,r-1.8)],'marmor',32),dreh((-.6,0,z+.12),(0,0,1),[(0,r+.05),(h*.55,r+.05)],'leiwenb',32),dreh((-.6,0,z),(0,0,1),[(0,r-.3),(.01,2.0)],'dunkel',20,ref=('dir',0,0,-1),dichte=.3)]
    S+=teamring((-.6,0,5.97),(0,0,1),8.15,9.55,32)
    for i in range(16):
        a=2*pi*(i+.5)/16; p=c((-.6+9.35*math.cos(a),9.35*math.sin(a),5.9)); S+=[dreh(p,(0,0,1),[(0,.2),(1.0,.2),(1.05,.32),(1.4,.28),(1.7,.03)],'gold',6)]; b=2*pi*(i+1.5)/16; q=c((-.6+9.35*math.cos(b),9.35*math.sin(b),5.9))
        if i not in(7,15): S+=stange(p+(0,0,.85),q+(0,0,.85),.12,'marmor',5)
    # Fahrerstand vorn als kleiner Drachenbug
    S+=stumpf((8.4,14.2,3.3,2.3),(8.4,13.2,3.1,2.1),2.4,6.0,'nacht',vorn='lamellen',boden='dunkel')+stumpf((8.6,12.4,2.8,2.0),(9.0,11.6,2.5,1.8),6.0,8.0,'fenster','lack',vorn='glas',m=1,n=3)+drachenkopf((11.4,0,5.4),.60,maul=16,bart=False)+teamdeck(9.0,11.5,-1.7,1.7,8.05)
    for v in(1,-1): S+=scheinwerfer(13.8,v*1.6,3.6,.45)+auspuff(-10.6,v*2.6,3.6,1.8,.45,(-1,0,.4))+kugel((-10.9,v*3.8,3.6),.4,'gold',8,5)+quader(9.0,10.8,v*4.9,v*8.1,4.7,5.2,'lackwolke')+quader(-11.8,-9.0,v*4.9,v*8.1,4.7,5.2,'lackwolke')
    # Turm: runde Halle mit blauem Kegeldach, seitlich zwei steile Spulenrohre
    T=[dreh((-.6,0,6.9),(0,0,1),[(0,4.4),(.8,4.4),(.85,3.2)],'goldband',26),dreh((-.6,0,7.7),(0,0,1),[(0,2.9),(2.4,2.9)],'fenster',20)]+runddach(-.6,0,9.9,4.0,3.6,24,m=6,knauf_=0)+[dreh((-.6,0,13.2),(0,0,1),[(0,.8),(.2,1.0),(.6,1.0),(.7,.5)],'gold',14)]+isolator((-.6,0,13.8),(0,0,1),1.6,.75,3)+kugel((-.6,0,15.7),.75,'gold',12,7)+kugel((-.6,0,15.7),.95,'GLUT',12,7)
    for i in range(8): a=2*pi*(i+.5)/8; T+=saeule(-.6+3.25*math.cos(a),3.25*math.sin(a),7.7,10.1,.24)
    T+=stange(P0-(0,5.4,0),P0+(0,5.4,0),.75,'stahl',12)+[scheibe((-3.4,0,7.76),(0,0,1),.01,'gold',4)]; R=[]
    for v in(1,-1):
        o=P0+(0,v*4.3,0); R+=[dreh(o-(2.4,0,0),(1,0,0),[(0,.9),(.1,1.35),(3.4,1.5),(4.6,1.25)],'lackwolke',16,g=1.4),scheibe(o-(2.42,0,0),(-1,0,0),1.1,'gold',14),dreh(o-(0,1.7,0),(0,1,0),[(0,.9),(.1,1.25),(3.3,1.25),(3.4,.9)],'goldband',16)]+isolator(o+(2.2,0,0),(1,0,0),1.6,1.15,2,14)+spule(o+(3.8,0,0),(1,0,0),7.0,(1.12,.78),n=16)
        for x,q in((4.6,1.75),(7.4,1.5),(10.2,1.28)): R+=reif(o+(x,0,0),(1,0,0),q,.24,'gold',18)+[scheibe(o+(x+w_*.02,0,0),(w_,0,0),q,'kupferblech',14) for w_ in(1,-1)]
        R+=isolator(o+(10.8,0,0),(1,0,0),1.0,.65,2)+ring(o+(12.1,0,0),(1,0,0),.85,.30,'gold',16)+kugel(o+(12.3,0,0),.5,'gold',10,6)+kugel(o+(12.4,0,0),.66,'GLUT',10,6)+[dreh(o+(9.0,0,0),(1,0,0),[(0,.94),(.15,1.0),(.3,.94)],'GLUT',16)]
        R+=[t for t in [Stueck([[o+(1.0,v*(1.45),-.7),o+(1.0,v*1.45,.7)],[o+(-2.0,v*1.42,-.6),o+(-2.0,v*1.42,.6)]],'team',('dir',0,v,0),glatt=False)]]+teamfeld(o+(-2.0,-.7,1.42),o+(1.4,-.7,1.52),o+(1.4,.7,1.52),o+(-2.0,.7,1.42),(0,0,1))
    bewege(R,ry(58),o=P0); return S+an(T,'TURRET')+an(R,'TURRETEL'),K,{}
# ---------------------------------------------------------------- Supereinheit
def donnertrommel():
    K=kn(SCHLAEGEL1=('CHASSIS',(-17.2,4.9,23.6)),SCHLAEGEL2=('CHASSIS',(-17.2,-4.9,23.6)),LEITUNG01=('CHASSIS',(-27.0,0,38.4)),MUZZLE01=('CHASSIS',(-3.0,14.6,37.4)),MUZZLE02=('CHASSIS',(-3.0,-14.6,37.4)),SMOKE01=('CHASSIS',(-30,7,14)),SMOKE02=('CHASSIS',(-30,-7,14))); S=[]
    for nr,x in((1,15.2),(2,-16.6)): lauf=[(x+10.2,3.9,2.3)]+[(x+d,2.7,2.7) for d in(5.6,0,-5.6)]+[(x-10.2,3.9,2.3)]; S+=kette(K,12.9,5.6,[lauf[0],lauf[1],lauf[-2],lauf[-1]],lauf,nr,dick=.6)
    S+=stumpf((-29,26,9.6,9.6),(-29,26,9.6,9.6),1.8,6.6,'nacht',vorn='lamellen',hinten='lamellen',boden='dunkel')
    for v in(1,-1):
        for x0,x1 in((-1.8,.8),): S+=quader(x0-1.6,x1+1.6,v*9.6,v*15.4,1.8,6.6,'lackwolke')+warnschild((-.5,v*15.45,4.4),(0,v,0),2.6)
    # zwei Terrassen aus Marmor
    S+=stumpf((-30.2,27.4,16.6,16.6),(-30.2,27.4,16.6,16.6),6.6,8.6,'nacht','marmor',boden='dunkel')+zierband(-30.2,27.4,16.6,16.6,6.8,1.5)+quader(-30.5,27.7,-16.9,16.9,8.4,8.8,'gold','marmor')+stumpf((-29,24.4,13.0,11.6),(-28.8,24.2,12.8,11.4),8.8,10.4,'marmor','stahlblau')+zierband(-29,24.4,13.0,11.6,9.0,1.1,'leiwenb')
    for v in(1,-1):
        S+=gelaender([(-7.6,v*16.2),(-29.8,v*16.2)],8.8,1.6,'marmor',ab=3.4)+gelaender([(27.0,v*16.2),(1.8,v*16.2)],8.8,1.6,'marmor',ab=3.4)+gelaender([(27.0,v*6.0),(27.0,v*16.2)],8.8,1.6,'marmor',ab=3.4)+gelaender([(-29.8,v*16.2),(-29.8,v*3.0)],8.8,1.6,'marmor',ab=3.4)
        S+=teamdeck(2.6,25.6,v*12.9,v*15.5,8.86)+teamdeck(-28.4,-8.6,v*13.5,v*15.5,8.86)+scheinwerfer(27.8,v*13.0,7.6,1.0)+scheinwerfer(27.8,v*10.2,7.6,.8)
        for x in(26.0,-28.8): S+=stange((x,v*15.2,8.8),(x,v*15.2,14.6),.3,'lack',7,leiste=0)+laterne(x,v*15.2,15.4,.95)
    # Drachenbug
    S+=drachenkopf((26.2,0,11.4),1.75,maul=20)+leib([(20.0,10.2,3.6,2.4,2.0),(23.5,10.8,2.9,2.4,2.4),(26.4,11.4,2.2,2.2,2.2)],'schuppe',18,g=1.0)
    # Vorhalle mit zwei Daechern
    X0,X1=9.6,20.0; S+=quader(X0-.8,X1+.8,-9.0,9.0,10.4,11.2,'gold','marmor')+stumpf((X0,X1,7.6,7.6),(X0,X1,7.6,7.6),11.2,15.8,'fenster',m=3,n=6)+zierband(X0,X1,7.62,7.62,14.8,1.0)
    for y in(-7.9,-4.0,0,4.0,7.9):
        for x in(X0-.2,X1+.2): S+=saeule(x,y,11.2,15.9,.42)
    S+=pagode(14.8,0,15.8,16.4,22.0,2.4,tx=9.6,ty=13.2,schwung=1.9,hoch=1.5,n=11)+quader(10.6,19.0,-5.8,5.8,17.6,20.4,'lack')+[viereck((19.06,-5.2,18.5),(19.06,5.2,18.5),(19.06,5.2,20.2),(19.06,-5.2,20.2),'fenster',(1,0,0),glatt=False,n=8,m=1),viereck((10.54,-5.2,18.5),(10.54,5.2,18.5),(10.54,5.2,20.2),(10.54,-5.2,20.2),'fenster',(-1,0,0),glatt=False,n=8,m=1)]+pagode(14.8,0,20.4,13.4,17.8,3.8,tx=6.4,schwung=1.8,quer=True,n=11)+tafel((20.3,0,18.0),(1,0,.15),3.4,2.6)
    # Spulentuerme links und rechts der Trommel
    for v in(1,-1):
        o=c((-3.0,v*14.6,8.8)); S+=[dreh(o,(0,0,1),[(0,4.0),(.8,4.0),(.9,3.4),(1.8,3.3)],'marmor',8),dreh(o+(0,0,1.8),(0,0,1),[(0,3.2),(3.4,2.8)],'lackwolke',16,g=2.4),dreh(o+(0,0,5.2),(0,0,1),[(0,2.8),(.02,3.3),(1.2,3.3),(1.25,2.6)],'goldband',20)]+spule(o+(0,0,6.4),(0,0,1),11.4,(2.35,1.95),n=20,wulst=.16,draht=.5)
        for z in(9.4,13.2,17.0): S+=ring(o+(0,0,z),(0,0,1),2.55-.02*z,.26,'gold',20)+glimm(o+(0,0,z+.45),(0,0,1),.5,2.52-.025*z,20)
        S+=[dreh(o+(0,0,17.8),(0,0,1),[(0,2.2),(.02,2.7),(.9,2.7),(.95,1.6)],'goldband',20)]+runddach(o[0],o[1],o[2]+18.7,3.9,1.8,8,.9,knauf_=0)+isolator(o+(0,0,20.0),(0,0,1),3.4,1.5,4,16)+reif(o+(0,0,24.0),(0,0,1),2.7,.85,'gold',26)+[scheibe(o+(0,0,24.0+q*.05),(0,0,q),2.7,'kupferblech',20) for q in(1,-1)]+ring(o+(0,0,24.0),(0,0,1),3.42,.26,'GLUT',26,5)+[dreh(o+(0,0,24.0),(0,0,1),[(0,1.3),(.6,1.2),(1.0,.5),(3.4,.12)],'gold',12)]+kugel(o+(0,0,27.6),.62,'gold',10,6)+kugel(o+(0,0,27.6),.85,'GLUT',10,6)
        # Tragarme und Ketten: hier haengt die Trommel
        for x in(4.6,-4.6): S+=schlauch(kurve([o+(x*.30,-v*1.6,16.4),o+(x*.7,-v*3.6,18.2),o+(x,-v*6.2,17.6),o+(x*1.1,-v*7.0,16.4)],8),[.62,.6,.55,.5,.44,.36,.3,.22],'schuppe',8,g=.7)+stange(o+(x*1.05,-v*6.9,16.6),o+(x*1.1,-v*6.2,12.4),.22,'gold',6)
        S+=stange(o+(0,-v*2.0,9.2),o+(0,-v*5.4,9.2),.8,'gold',12)
    # die grosse Trommel, waagerecht, Fell nach oben
    S+=trommel((-3.0,0,18.0),(0,0,1),8.6,8.4,36)+teamring((-3.0,0,22.24),(0,0,1),7.75,8.6,36)
    for a in range(0,360,45): q=math.radians(a+22.5); p=c((-3.0+9.6*math.cos(q),9.6*math.sin(q),19.6)); S+=kugel(p,.62,'gold',8,5)+ring(p+(.4*math.cos(q),.4*math.sin(q),-.9),(-math.sin(q),math.cos(q),0),.75,.16,'gold',12,5)
    for x,y in((3.4,5.4),(3.4,-5.4),(-9.4,5.4),(-9.4,-5.4)): S+=[dreh((x,y,10.4),(0,0,1),[(0,1.1),(.8,1.0),(1.2,.6),(3.6,.6)],'lack',10,leiste=0)]
    # Donnergott hinter der Trommel, Kranz aus kleinen Trommeln
    S+=quader(-23.0,-13.8,-6.0,6.0,10.4,13.0,'lackwolke','gold')+zierband(-23.0,-13.8,6.0,6.0,12.0,1.0); g=lambda z,x,b,t:[(x+t*math.cos(a),b*math.sin(a),z) for a in np.linspace(0,2*pi,19)]
    S+=[Stueck([g(13.0,-18.4,4.6,3.6),g(14.6,-18.2,4.2,3.4),g(16.2,-18.4,3.0,2.4)],'lackwolke','aussen',zu=True,g=2.0),Stueck([g(16.2,-18.4,3.0,2.4),g(17.8,-18.2,3.2,2.6),g(20.4,-18.0,4.0,2.9),g(22.4,-18.2,4.1,2.5),g(23.9,-18.4,2.6,1.7),g(24.8,-18.4,1.2,1.1)],'schuppe','aussen',zu=True,g=.9),Stueck([g(16.0,-18.4,3.15,2.55),g(16.9,-18.3,3.3,2.7)],'goldband','aussen',zu=True)]+bildscheibe((-15.0,0,20.8),(1,0,.15),1.5,'medaillon')
    for v in(1,-1): S+=kugel((-15.6,v*3.6,13.8),(3.0,1.7,1.5),'lackwolke',12,7,g=1.6)+kugel((-13.2,v*2.4,13.5),(1.5,.9,.7),'gold',8,5)+kugel((-17.6,v*4.6,23.4),(1.7,1.4,1.5),'gold',12,7)
    S+=kugel((-17.6,0,27.0),(1.9,1.7,2.1),'porzblau',14,9)+[dreh((-16.2,0,26.7),(1,0,-.35),[(0,.95),(.9,.72),(1.8,.36),(2.5,.03)],'gold',10),dreh((-17.8,0,27.6),(0,0,1),[(0,2.0),(.5,2.1),(1.0,1.8),(1.7,1.0),(2.4,.8),(2.5,.3),(3.8,.04)],'gold',14)]
    for v in(1,-1):
        S+=kugel((-16.1,v*.85,27.4),.34,'GLUT',8,5)+kugel((-16.15,v*.85,27.4),.30,'marmor',8,5)+schlauch(kurve([(-16.0,v*.4,27.9),(-16.4,v*1.3,28.2),(-17.4,v*2.2,28.9)],6),[.1,.2,.22,.2,.12,.03],'gold',5)
        for a,l in((55,3.6),(28,4.2),(2,3.8)): d=c((-.35,v*math.cos(math.radians(a)),math.sin(math.radians(a)))); p=c((-18.6,v*1.1,27.2)); S+=blatt([p,p+d*l*.5,p+d*l*.8+(0,0,.3),p+d*l+(0,0,.8)],[.7,.6,.35,.02],(0,-d[2],d[1]),'kupferblech')
    S+=ring((-21.4,0,23.4),(1,0,0),8.4,.40,'gold',36,7)+stange((-21.4,-1.5,13.0),(-21.4,-3.0,15.8),.4,'gold')+stange((-21.4,1.5,13.0),(-21.4,3.0,15.8),.4,'gold')
    for i in range(9): a=math.radians(-30+30*i); p=(-21.4,8.4*math.cos(a),23.4+8.4*math.sin(a)); S+=[dreh(c(p)-(.9,0,0),(1,0,0),[(0,1.2),(.4,1.42),(.9,1.5),(1.4,1.42),(1.8,1.2)],'lack',14,leiste=0)]+[t for q in(1,-1) for t in bildscheibe(c(p)+(q*.92,0,0),(q,0,0),1.25,'fell',n=14)]
    # Maschinenhaus am Heck, darauf der mitfahrende Mast
    S+=quader(-29.0,-24.6,-8.6,8.6,10.4,14.2,'fenster')+pagode(-26.8,0,14.2,7.4,20.6,2.2,tx=2.0,ty=13.6,schwung=1.5,hoch=1.5,glocken=True)+quader(-27.9,-25.9,-7.0,7.0,16.0,16.8,'gold','stahlblau')+tesla((-27.0,0,16.6),(0,0,1),17.0,1.5,1.9,18)+[dreh((-27.0,0,33.4),(0,0,1),[(0,.5),(3.2,.3),(5.0,.05)],'gold',8)]+kugel((-27.0,0,36.4),.7,'GLUT',10,6)
    for v in(1,-1): S+=isolator((-27,v*5.4,16.8),(0,0,1),4.6,1.0,5)+kugel((-27,v*5.4,21.7),.6,'gold',10,6)+leitung((-27,v*5.4,21.8),(-3.0,v*14.6,29.2),2.4,.17,11)+leitung((-27,v*5.4,21.8),(-27,v*1.6,31.6),.5,.17)+auspuff(-30,v*7.0,9.6,6.6,.7)+fahne(-24.8,v*9.4,8.8,15.0,5.4,3.4)
    # Arme mit Schlaegeln: angehoben in Ruhe
    for i,v in enumerate((1,-1)):
        o=c((-17.2,v*4.9,23.6)); A=schlauch([o,o+(2.4,v*.7,-1.0),o+(4.8,v*.3,-.4),o+(6.4,-v*.3,-.1)],[1.15,.95,.85,.7],'porzblau',12)+[dreh(o+(4.6,v*.35,-.45),(1.6,-v*.6,.3),[(0,1.05),(.1,1.15),(1.3,1.0),(1.4,.8)],'goldband',14)]+kugel(o+(6.8,-v*.4,0),.9,'porzblau',10,6)+stange(o+(4.9,-v*.05,-.25),o+(12.4,-v*1.4,.35),.30,'lack',8,leiste=0)+[dreh(o+(5.4,-v*.15,-.2),(12.4-5.4,-v*1.25,.55),[(0,.42),(.6,.42)],'gold',8)]
        d=e_((.05,-1,0)); m=o+(13.0,-v*1.5,.40); A+=[dreh(m-d*1.9,d,[(0,1.0),(.1,1.35),(.9,1.5),(1.9,1.55),(2.9,1.5),(3.7,1.35),(3.8,1.0)],'seide',16)]+[t for q in(1,-1) for t in [scheibe(m+d*q*1.9,d*q,1.05,'gold',14),dreh(m+d*q*1.2,d*q,[(0,1.48),(.02,1.62),(.4,1.62),(.42,1.4)],'goldband',16)]]
        S+=an(bewege(A,ry(26),o=o),f'SCHLAEGEL{i+1}')
    def schlag(i):
        def h(t):      # 0 Ruhe (oben), 1 auf dem Fell, negativ = ausholen
            T=(0,9,14,17,26); W=(0,-.42,1,.62,0)
            if t<=0 or t>=26: return 0.
            j=max(q for q in range(5) if T[q]<=t); u=(t-T[j])/(T[j+1]-T[j]); return W[j]+(W[j+1]-W[j])*(u*u if j==1 else u*u*(3-2*u))
        return {f'SCHLAEGEL{q+1}':(NULL,quat((0,1,0),27.*h(i-2-q*20))) for q in(0,1)}
    return S,K,{'A':(60,schlag)}
# ---------------------------------------------------------------- Luft
def tragflaeche(St,st,v,unten=None,f=(0,.04,.14,.35,.65,1.),t=(0,.62,.95,1,.62,.06),kn_=None,**k):
    """Fluegel aus Stationen (y, x der Vorderkante, Tiefe, z, Dicke); gibt Ober- und Unterseite"""
    G=lambda q:[[(x-l*a,v*y,z+q*d*b/2+.10*d*math.sin(a*pi)) for y,x,l,z,d in St] for a,b in zip(f,t)]; return [Stueck(G(1),st,('dir',0,0,1),**k),Stueck(G(-1),unten or st,('dir',0,0,-1),**{**k,'dichte':.6})]
def auf(St,v,y0,y1,a0,a1,st='team',h=.07,n=5,**k):
    """Feld auf der Oberseite eines Fluegels: Spannweite y0..y1, Tiefe a0..a1"""
    Y=[s[0] for s in St]; q=lambda i,y:float(np.interp(y,Y,[s[i] for s in St])); f=(0,.04,.14,.35,.65,1.); t=(0,.62,.95,1,.62,.06); G=[]
    ys=sorted({y0,y1,*[y for y in Y if y0<y<y1]})
    for a in np.linspace(a0,a1,n): b=float(np.interp(a,f,t)); G.append([(q(1,y)-q(2,y)*a,v*y,q(3,y)+q(4,y)*b/2+.10*q(4,y)*math.sin(a*pi)+h) for y in ys])
    return [Stueck(G,st,('dir',0,0,1),**k)]
def blitzreiher():
    K=kn(WEAPONA=('CHASSIS',(5.6,7.0,.6)),WEAPONB=('CHASSIS',(5.6,-7.0,.6))); W='feder'
    S=leib([(9.9,1.75,.62,.60,.55),(9.0,1.85,.95,.92,.80),(8.0,1.72,.98,.92,.86),(6.8,1.30,.88,.92,.86),(5.2,.70,1.05,1.05,1.0),(3.2,.20,1.50,1.35,1.25),(.6,.0,1.85,1.45,1.45),(-2.4,.0,1.75,1.25,1.35),(-5.2,.05,1.25,.85,.95),(-7.6,.15,.55,.40,.40),(-8.6,.2,.05,.05,.05)],'feder',18,2.2,g=.8,spitze=2.)
    S+=leib([(9.7,1.86,.55,.44,.12),(11.4,1.72,.40,.32,.10),(13.6,1.42,.24,.18,.08),(15.6,1.02,.05,.04,.03)],'gold',10)+leib([(9.7,1.56,.46,.10,.30),(11.6,1.46,.30,.08,.20),(13.6,1.24,.16,.06,.10),(15.2,1.02,.03,.03,.03)],'kupferblech',10)       # Schnabel
    S+=leib([(6.4,1.95,.10,.05,.1),(5.6,1.60,.62,.62,.3),(4.2,1.22,.86,.98,.3),(2.6,1.05,.80,.86,.3),(1.0,1.15,.42,.42,.2),(.4,1.2,.05,.05,.05)],'glas',14,rahmen=(.2,.45,.72))
    S+=blatt([(9.4,0,2.55),(7.6,0,3.3),(5.2,0,3.5),(2.6,0,3.0)],[.10,.34,.30,.02],(0,1,0),'nacht',.05)
    for v in(1,-1):
        S+=kugel((9.3,v*.78,2.05),(.26,.16,.22),'gold',8,5)+kugel((9.32,v*.80,2.05),(.28,.18,.24),'GLUT',8,5)+blatt([(9.2,v*.3,2.5),(7.2,v*.7,3.0),(4.8,v*1.05,2.9),(1.6,v*1.3,2.2)],[.08,.24,.22,.02],(0,1,.3*v),'nacht',.05)+[Stueck([[(9.9,v*.60,1.95),(9.9,v*.62,1.75)],[(8.9,v*.97,2.1),(8.9,v*.99,1.7)],[(7.6,v*.98,2.0),(7.6,v*1.0,1.75)]],'nacht',('dir',0,v,0),dichte=.8)]
        A=[(1.2,3.6,7.4,.35,.75),(4.0,4.4,6.8,1.25,.62),(7.0,4.0,5.9,1.75,.52),(10.0,1.6,4.7,1.55,.36),(12.6,-1.4,3.5,1.10,.22)]; S+=tragflaeche(A,W,v,'feder',dichte=1.25,g=.95)
        for i,(l,g) in enumerate(((5.2,6),(5.0,-8),(4.5,-24),(3.9,-41),(3.2,-60))):        # gespreizte Handschwingen
            a=math.radians(g-26); p=c((-1.7-.72*i,v*12.3,1.08)); d=c((math.sin(a)*1.,v*math.cos(a),-.10)); S+=blatt([p-d*.5,p+d*l*.4,p+d*l*.75+(0,0,.10),p+d*l+(0,0,.35)],[.36,.46,.36,.04],(math.cos(a),-v*math.sin(a),0),'nacht',.06)
        S+=auf(A,v,4.6,6.2,.10,.88,n=5)+auf(A,v,8.0,9.8,.12,.84,n=5)+auf(A,v,1.4,12.5,.0,.085,'gold',n=2)
        # Blitzspule am Fluegelbug
        o=c((-1.6,v*7.0,.62)); S+=[dreh(o-(1.8,0,0),(1,0,0),[(0,.05),(1.2,.42),(1.8,.55)],'nacht',12)]+spule(o,(1,0,0),4.2,(.62,.54),n=12,wulst=.14)+isolator(o+(4.2,0,0),(1,0,0),1.2,.52,2,10)+reif(o+(5.7,0,0),(1,0,0),.52,.18,'gold',14)+kugel(o+(5.8,0,0),.34,'gold',8,5)+kugel(o+(5.9,0,0),.46,'GLUT',8,5)+quader(o[0]+.6,o[0]+3.4,o[1]-.12,o[1]+.12,o[2]+.4,o[2]+1.0,'nacht')
        # Triebwerke als nach hinten gestreckte Beine
        S+=leib([(1.9,-.55,.62,.62,.55),(1.3,-.55,.80,.78,.70),(-1.6,-.5,.86,.84,.80),(-5.0,-.3,.66,.66,.66),(-9.4,-.05,.48,.48,.48),(-10.2,-.02,.62,.62,.62),(-13.2,.05,.56,.56,.56)],'gold' if 0 else 'nacht',14,cy=v*1.75)+[scheibe((1.86,v*1.75,-.55),(1,0,0),.58,'schwarz',14),dreh((-13.2,v*1.75,.05),(-1,0,0),[(0,.58),(1.4,.44)],'duese',14),scheibe((-14.3,v*1.75,.05),(-1,0,0),.44,'GLUT',12)]+[dreh((x,v*1.75,z),(1,0,0),[(0,r),(.03,r*1.12),(.5,r*1.12),(.53,r)],'gold',14) for x,z,r in((-6.2,-.22,.62),(-10.4,-.02,.62),(-12.9,.04,.58))]
        for g in(28,-6,-40): a=math.radians(g); d=c((-.9,v*.55*math.cos(a),.75*math.sin(a))); p=c((-11.6,v*2.05,.05)); S+=blatt([p,p+d*1.6,p+d*3.2],[.42,.32,.02],(1,0,.2),'gold',.05)
    for i,g in enumerate((-36,-18,0,18,36)): a=math.radians(g); d=c((-math.cos(a),math.sin(a),.06)); p=c((-6.4,0,.25)); S+=blatt([p,p+d*2.4,p+d*(4.6-.02*abs(g)),p+d*(5.6-.03*abs(g))],[.35,.62,.62,.05],(-d[1],d[0],0),'feder' if i%2 else 'nacht',.06,**(dict(quer=0) if i%2 else {}))
    for x,z,q in((2.2,.1,1.66),(-1.0,0,1.88),(-4.0,.0,1.52)): S+=leib([(x,z,q*1.0,q*.80,q*.82),(x-.02,z,q*1.04,q*.84,q*.86),(x-.5,z,q*1.03,q*.83,q*.85),(x-.52,z,q*.99,q*.78,q*.80)],'goldband',18,2.2)
    S+=teamfeld((-.4,-.5,1.50),(-4.2,-.4,1.05),(-4.2,.4,1.05),(-.4,.5,1.50),(0,0,1))
    return S,K,{}
def gewitterdrache():
    K=kn(WEAPONA=('CHASSIS',(-1.0,0,-3.6)))
    R=[(17.6,1.9,1.35,1.35,1.3),(14.8,1.6,1.55,1.6,1.6),(11.6,.8,1.95,2.0,2.0),(7.6,.1,2.7,2.5,2.5),(3.0,-.1,3.2,2.7,2.7),(-2.0,-.1,3.1,2.6,2.7),(-6.4,.1,2.5,2.1,2.2),(-10.4,.6,1.75,1.6,1.6),(-14.2,1.3,1.2,1.15,1.1),(-17.6,1.6,.8,.8,.75),(-20.6,1.3,.45,.45,.42),(-22.4,1.0,.06,.06,.06)]
    S=leib(R,'schuppe',20,2.1,g=.85)+[Stueck([form.ring(x,0,z,b*1.02,o*1.02,u*1.035,2.1,8,205,335) for x,z,b,o,u in R[:-1]],'bauch',('gegen',0,0,-60) and 'aussen')]
    S[-1]=Stueck([form.ring(x,0,z,b*1.02,o*1.02,u*1.035,2.1,8,205,335) for x,z,b,o,u in R[:-1]],'bauch',('dir',0,0,-1)); S+=drachenkopf((17.0,0,2.0),1.12,maul=17)
    for i in range(17): x=15.4-2.05*i; z=float(np.interp(-x,[-r[0] for r in R],[r[1]+r[3] for r in R])); h=.7+.9*math.sin(pi*(i+1)/18); S+=blatt([(x,0,z-.2),(x-.5,0,z+h*.7),(x-1.5,0,z+h*1.25)],[.62,.42,.02],(1,0,.35),'gold',.08)
    for v in(1,-1):
        A=[(1.6,9.6,15.6,.3,1.5),(6.0,10.6,13.4,1.2,1.0),(10.6,10.2,12.8,2.0,.75),(15.6,6.6,9.6,2.3,.50),(20.6,1.4,7.0,1.9,.30),(25.0,-4.6,1.2,1.2,.10)]
        T=[A[0]]
        for a,b in zip(A,A[1:]): m=[(p+q)/2 for p,q in zip(a,b)]; m[2]*=.86; T+=[tuple(m),b]              # eingezogene Hinterkante zwischen den Fingern
        S+=tragflaeche(T,'membran',v,'membran',dichte=.9); W_=c((10.2,v*10.6,2.45))
        S+=schlauch(kurve([(9.0,v*1.6,.4),(10.5,v*6.0,1.35),W_,(6.6,v*15.6,2.45),(1.3,v*20.6,2.0),(-4.9,v*25.4,1.2)],16),np.linspace(.85,.10,16),'schuppe',10,False,g=.7)
        for i,(y,x,l,z,d) in enumerate(A[1:5]): S+=schlauch([W_+(-.3,0,.05) if i>0 else c((9.8,v*6.0,1.6)),c((x-l*.45,v*(y*.95+.5),z+d*.45+.12)),c((x-l*1.0,v*y,z+.12)),c((x-l*1.10,v*y,z-.1))],[.34,.24,.13,.03],'gold',6,False)
        S+=[dreh(W_+(0,0,-.1),(.75,v*.25,.6),[(0,.55),(.8,.42),(2.4,.03)],'marmor',8)]
        for y,x,z,r in((4.2,10.15,1.0,1.05),(8.2,10.5,1.95,.95),(13.2,8.75,2.45,.80)): d=e_((-.05 if y<10 else -.75,v,.16 if y<10 else 0)); o=c((x,v*y,z)); S+=spule(o-d*1.1,d,2.2,r,n=12,wulst=.13)+[t for q in(1,-1) for t in ring(o+d*q*1.25,d,r*.92,.20,'gold',14,6)]
        o=c((7.6,v*10.6,1.0)); S+=isolator((8.6,v*10.6,1.5),(0,0,-1),1.2,.6,2)+[dreh((6.0,v*10.6,-.2),(1,0,0),[(0,.05),(.8,.7),(3.4,.85),(4.2,.6)],'nacht',14)]+spule((7.4,v*10.6,-.2),(1,0,0),1.8,.92,n=14)+reif((10.4,v*10.6,-.2),(1,0,0),.72,.26)+kugel((10.6,v*10.6,-.2),.45,'gold',8,5)+kugel((10.7,v*10.6,-.2),.62,'GLUT',8,5)
        S+=auf(T,v,11.6,14.4,.30,.80)+auf(T,v,16.8,19.4,.28,.76)+auf(T,v,3.4,5.6,.34,.62)
        # Triebwerk an der Fluegelwurzel
        S+=leib([(4.4,1.5,1.15,1.10,.9),(3.6,1.5,1.35,1.30,1.1),(-2.0,1.5,1.45,1.45,1.2),(-7.0,1.4,1.10,1.10,1.0)],'nachtwolke',16,cy=v*3.6,g=1.8)+[scheibe((4.36,v*3.6,1.5),(1,0,0),1.05,'schwarz',16),dreh((3.6,v*3.6,1.5),(1,0,0),[(0,.5),(.5,.35),(1.1,.02)],'gold',10),dreh((-7.0,v*3.6,1.4),(-1,0,0),[(0,1.1),(2.0,.82)],'duese',16),scheibe((-8.7,v*3.6,1.4),(-1,0,0),.86,'GLUT',14)]+[dreh((x,v*3.6,1.5),(1,0,0),[(0,1.3),(.03,1.5),(.7,1.5),(.73,1.3)],'goldband',16) for x in(3.4,-3.6)]
        S+=blatt([(-12.8,v*.8,1.5),(-15.6,v*3.4,2.0),(-18.6,v*5.6,2.2),(-21.6,v*6.6,2.3)],[1.2,1.7,1.2,.05],(1,v*.35,0),'membran',.10)+bewege(kralle((0,0,0),(1,0,-.35),.62),None,(8.6,v*2.0,-2.6))+stange((6.4,v*1.7,-1.9),(8.7,v*2.0,-2.6),.42,'schuppe',8,g=.5)
        S+=quader(-3.6,2.0,v*1.0,v*1.12,-4.0,-2.6,'nacht')
    S+=[viereck((2.0,-1.0,-2.86),(-3.6,-1.0,-2.86),(-3.6,1.0,-2.86),(2.0,1.0,-2.86),'schwarz',(0,0,-1),glatt=False)]+[dreh((x,y,-3.1),(1,0,0),[(0,.1),(.2,.42),(1.7,.42),(2.2,.05)],'porz',10) for x in(-3.3,-.6) for y in(-.5,.5)]
    S+=blatt([(-18.0,0,1.8),(-20.4,0,3.4),(-22.2,0,4.6),(-24.2,0,5.0)],[.5,1.1,.9,.04],(1,0,.6),'kupferblech',.10)+blatt([(-19.0,0,1.2),(-21.6,0,.6),(-24.6,0,.7)],[.5,.9,.04],(.4,0,1),'gold',.10)
    return S,K,{}
def kugelblitz(): return kugel((0,0,0),.62,'porzblau',12,8)+reif((0,0,0),(0,0,1),.95,.10,'gold',18)+reif((0,0,0),(1,.3,0),.95,.10,'gold',18)+kugel((0,0,0),.86,'GLUT',12,8)+kugel((0,0,0),1.25,'GLUT',12,8)+[t for d in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)) for t in [dreh(c(d)*.9,d,[(0,.16),(.85,.01)],'GLUT',5)]],kn(),{}
def speer():
    S=stange((-3.6,0,0),(2.0,0,0),.13,'lack',8,leiste=0)+[dreh((-3.75,0,0),(1,0,0),[(0,.05),(.1,.20),(.4,.20),(.5,.14)],'gold',8),dreh((1.6,0,0),(1,0,0),[(0,.14),(.05,.28),(.5,.28),(.7,.16)],'goldband',10)]+spule((.0,0,0),(1,0,0),1.5,.24,n=10,wulst=.12)+isolator((-.8,0,0),(1,0,0),.7,.26,2,10)+kugel((2.15,0,0),.34,'GLUT',8,5)
    for q in((0,1,0),(0,0,1)): S+=blatt([(2.0,0,0),(2.5,0,0),(3.0,0,0),(4.2,0,0)],[.10,.42,.30,.01],q,'gold',.05)
    for a in range(3): q=2*pi*a/3; S+=blatt([(1.5,.2*math.cos(q),.2*math.sin(q)),(.9,.5*math.cos(q),.5*math.sin(q)),(.2,.55*math.cos(q),.55*math.sin(q))],[.10,.14,.03],(0,-math.sin(q),math.cos(q)),'seide',.03)
    return S+[dreh((-.1,0,0),(1,0,0),[(0,.30),(.8,.34),(1.6,.30)],'GLUT',10)],kn(),{}
