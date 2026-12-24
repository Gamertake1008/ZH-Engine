"""Leitungsbauer, Lasttraeger, Mastwagen, Spulenpanzer, Donnergong. Jede Funktion gibt (Stuecke, Knochen, Bewegungen) zurueck.
Bewegungen: Name -> (Bilder, f(Bild) -> {Knochen: (Verschiebung, Quaternion)})"""
from fz_teile import *
def kn(**k): return {'CHASSIS':(None,(0,0,0)),**k}
glatt=lambda t:(lambda t:t*t*(3-2*t))(min(1.,max(0.,t)))
NULL=(0,0,0); EINS=(0,0,0,1)
def leitungsbauer():
    K=kn(ARM=('CHASSIS',(.6,0,7.2)),SMOKE01=('CHASSIS',(2.2,4.4,11.5))); S=raeder(K,(8.6,-5.2,-10.6),4.5,2.4,2.1)
    S+=quader(-13.4,11.6,-2.4,2.4,2.2,3.7,'stahlblau')+stumpf((-14,2.6,5.4,5.4),(-14,2.6,5.4,5.4),3.7,4.7,'nacht','holz',hinten='leiwen',boden='dunkel')+zierband(-14,2.6,5.4,5.4,3.75,.9)
    # Fahrerhaus: blauer Sockel, Lackpfeiler, Gitterfenster, geschwungenes Dach
    S+=stumpf((2.8,13.0,4.9,4.1),(3.0,12.2,4.8,3.9),2.5,5.9,'nacht',vorn='lamellen',boden='dunkel')+zierband(3.0,12.2,4.82,3.92,5.0,.8,'leiwenb')+stumpf((3.1,11.0,4.5,3.8),(3.5,10.3,4.2,3.5),5.9,9.3,'fenster','lack',vorn='glas',m=2,n=5)
    for v in(1,-1):
        for a,b in(((3.1,v*4.5,5.9),(3.5,v*4.2,9.3)),((11.0,v*3.8,5.9),(10.3,v*3.5,9.3))): S+=stange(a,b,.30,'lack',7,leiste=0)
        S+=schwinge(8.6,v,3.6,6.1,2.4,2.95,st='team')+schwinge(-5.2,v,3.4,5.9,2.4,2.8,40,175,st='nachtwolke')+schwinge(-10.6,v,3.4,5.9,2.4,2.8,5,140,st='nachtwolke')+scheinwerfer(12.95,v*3.1,4.4,.55)+laterne(11.4,v*4.6,8.0,.42)+teamseite(-13.8,-13.0,5.45,3.9,4.5,v)
    S+=quader(12.4,13.7,-4.3,4.3,2.0,3.0,'goldband')+tafel((12.75,0,4.9),(1,0,.2),1.5,1.5)+pagode(6.9,0,9.3,10.6,11.4,2.7,tx=4.0,schwung=1.15)+auspuff(2.2,4.4,5.2,6.0,.4)+teamdeck(12.0,12.3,-3,3,5.95)
    # Kabeltrommel auf zwei Boecken
    S+=kabeltrommel((-7.4,0,9.4),(0,1,0),4.4,6.2)
    for v in(1,-1):
        for x in(-10.6,-4.2): S+=stange((x,v*4.35,4.7),(-7.4,v*4.35,9.4),.42,'lack',6,leiste=0)
        S+=kugel((-7.4,v*4.45,9.4),.75,'gold',10,6)+teamring((-7.4,v*3.58,9.4),(0,v,0),2.5,3.9)
    S+=stange((-10.6,-4.35,5.2),(-10.6,4.35,5.2),.3,'gold')+leitung((-7.4,.5,12.9),(.4,.25,11.6),.5,.16)
    for i in range(3): S+=isolator((-13.0,-3.2+3.2*i,4.7),(0,0,1),3.0,.85,4)          # Vorrat fuer neue Masten
    for i in range(2): S+=isolator((-.9-1.9*0,(-1)**i*3.6,4.7),(0,0,1),3.6,.8,5)
    # Greifarm: Drehkranz, zwei Glieder, Drachenklaue
    S+=[dreh((.6,0,4.7),(0,0,1),[(0,2.0),(.9,2.0),(1.0,1.5),(2.5,1.4)],'goldband',18)]
    P=c((.6,0,7.6)); E=c((4.6,0,16.4)); F=c((13.6,0,12.8)); A=kugel(P,1.3,'gold',12,7)
    for v in(1,-1): A+=stange(P+(0,v*.75,0),E+(0,v*.6,0),.42,'lack',7,leiste=0)
    A+=stange(P+(1.2,0,.3),(P+E)/2+(.7,0,0),.38,'gold',8)+stange((P+E)/2+(.7,0,0),E+(0,0,-1.2),.24,'stahl',8)+[dreh(E-(0,1.1,0),(0,1,0),[(0,.9),(.1,1.25),(.5,1.0),(1.7,1.0),(2.1,1.25),(2.2,.9)],'kupfer',14)]+[scheibe(E+(0,v*1.12,0),(0,v,0),1.0,'zahnrad',14) for v in(1,-1)]
    A+=leib([(0,0,.55,.55,.55,3),(4.5,0,.62,.75,.6,3),(9.2,0,.45,.45,.45,3)],'nachtwolke',10,g=1.4) and bewege(leib([(0,0,.55,.6,.6,3),(4.5,0,.65,.85,.65,3),(9.4,0,.45,.45,.45,3)],'nachtwolke',12,g=1.4),nach(F-E),E)
    A+=isolator(F,(.25,0,-1),1.7,.62,3)+kralle(F+(.42,0,-1.7),(.2,0,-1),.95)+leitung(P+(-.2,.25,4.0),E+(0,.1,1.2),-.4,.15)+leitung(E+(0,.1,1.2),F+(0,.1,.5),.2,.15)
    return S+an(A,'ARM'),K,{}
def lasttraeger():
    K=kn(LADUNG01=('CHASSIS',(-5,0,5)),SMOKE01=('CHASSIS',(6.6,4.9,11))); S=raeder(K,(12.2,-2.6,-8.0,-13.4),4.7,2.35,2.1)
    S+=quader(-17,15,-2.4,2.4,2.1,3.8,'stahlblau')+stumpf((-17.6,6.4,5.7,5.7),(-17.6,6.4,5.7,5.7),3.9,4.9,'nacht','holz',boden='dunkel')+zierband(-17.6,6.4,5.7,5.7,3.95,.9)+gelaender([(6.2,5.4),(-17.3,5.4),(-17.3,-5.4),(6.2,-5.4)],4.9,1.5,ab=2.9)
    # Fahrerhaus als achteckiger Pavillon
    S+=stumpf((6.6,16.6,5.0,3.6),(6.8,16.0,4.8,3.4),2.4,5.6,'nacht',vorn='lamellen',boden='dunkel')+zierband(6.8,16.0,4.8,3.4,4.75,.75,'leiwenb'); A=np.linspace(0,2*pi,9)+pi/8
    for a,b in zip(A,A[1:]):
        p,q=[c((11.4+4.5*math.cos(t),4.5*math.sin(t),0)) for t in(a,b)]; n=(math.cos((a+b)/2),math.sin((a+b)/2),0); f=n[0]>.5; S+=[viereck(p+(0,0,5.6),q+(0,0,5.6),q+(0,0,9.0),p+(0,0,9.0),'glas' if f else 'fenster',n,glatt=False,**({} if f else dict(n=3,m=2)))]+saeule(p[0],p[1],5.6,9.2,.26)
    S+=runddach(11.4,0,9.2,6.0,3.6,8,1.0,knauf_=1.1)
    for v in(1,-1):
        S+=schwinge(12.2,v,3.7,6.2,2.35,2.9,st='team')+scheinwerfer(16.6,v*2.5,4.3,.55)+quader(-16.8,5.8,v*5.45,v*5.76,2.6,4.0,'nacht')+teamseite(-16.8,5.8,5.80,2.65,3.9,v)+auspuff(6.2,v*4.9,4.9,5.4,.36)
        for x in(-2.6,-8.0,-13.4): S+=quader(x-.2,x+.2,v*4.6,v*5.7,2.8,3.9,'gold')
        for x in(-17.3,6.2): S+=stange((x,v*5.4,4.9),(x,v*5.4,9.0 if x<0 else 7.6),.2,'lack',6,leiste=0)+(laterne(x,v*5.4,9.4,.62) if x<0 else [])
    S+=quader(16.0,17.4,-3.9,3.9,1.9,2.9,'goldband')+bildscheibe((16.75,0,4.3),(1,0,.1),1.15,'medaillon',(0,0,1),20,dichte=1.8)+teamdeck(13.6,15.9,-3.2,3.2,5.68)
    # Ladung: Lackkisten, Kupferrollen, Porzellankruege, festgezurrt
    L=[]
    for x,y,b,t,h in((3.2,2.4,4.2,4.4,3.4),(3.2,-2.4,4.2,4.4,2.6),(-1.6,2.5,4.4,4.2,2.6),(-1.6,-2.5,4.4,4.2,3.6)): L+=quader(x-b/2,x+b/2,y-t/2,y+t/2,4.95,4.95+h,'lack')+tafel((x,y,4.95+h),(0,0,1),1.8,1.8,oben=(1,0,0))+quader(x-b/2-.06,x+b/2+.06,y-.25,y+.25,5.0,5.0+h,'gold')
    for y in(2.6,-2.6): L+=[dreh((-7.2,y-1.7,6.95),(0,1,0),[(0,1.95),(3.4,1.95)],'kupfer',18,draht=.45)]+[t for v in(1,-1) for t in [scheibe((-7.2,y+v*1.72,6.95),(0,v,0),2.0,'lack',18,leiste=0),scheibe((-7.2,y+v*1.76,6.95),(0,v,0),.9,'gold',12)]]
    L+=[dreh((-7.2,-1.5,9.9),(0,1,0),[(0,1.7),(3.0,1.7)],'kupfer',18,draht=.45)]+[scheibe((-7.2,v*1.52,9.9),(0,v,0),1.75,'lack',18,leiste=0) for v in(1,-1)]
    for x in(-11.6,-15.0):
        for y in(3.4,0,-3.4): L+=[dreh((x,y,4.95),(0,0,1),[(0,.9),(.5,1.35),(2.0,1.55),(3.0,1.25),(3.5,.75),(3.9,.85)],'porz',14,ringe=4,dichte=1.2),dreh((x,y,8.8),(0,0,1),[(0,.95),(.3,.95),(.5,.4),(1.2,.35),(1.3,.02)],'gold',10)]
    for x in(-.2,-13.3): L+=schlauch(kurve([(x,5.2,5.2),(x,4.5,8.4 if x>-5 else 8.8),(x,0,8.9 if x>-5 else 9.0),(x,-4.5,8.4 if x>-5 else 8.8),(x,-5.2,5.2)],11),.14,'seil',5,False,farbe=(190,160,100))
    return S+an(L,'LADUNG01'),K,{}
def mastwagen():
    K=kn(MAST01=('CHASSIS',(-10.4,0,7.0))); S=raeder(K,(8.8,-4.2,-9.8),5.3,2.3,2.0)
    S+=quader(-13.4,11.4,-2.6,2.6,2.0,3.6,'stahlblau')+stumpf((-13.8,4.0,6.0,6.0),(-13.8,4.0,5.8,5.8),3.6,4.8,'nacht','stahlblau',boden='dunkel')+zierband(-13.8,4.0,6.0,6.0,3.8,.8)
    # Zwillingskabinen, dazwischen liegt der Mast
    for v in(1,-1):
        S+=stumpf((3.6,12.6,1.5,1.35),(3.8,12.0,1.5,1.3),2.4,5.5,'nacht',vorn='lamellen',cy=v*4.7,boden='dunkel')+stumpf((4.2,11.0,1.4,1.25),(4.6,10.2,1.25,1.1),5.5,8.0,'fenster','lack',vorn='glas',cy=v*4.7,m=2,n=4)+pagode(7.6,v*4.8,8.0,8.6,4.5,1.7,tx=4.6,schwung=.7,glocken=False,m=4)+scheinwerfer(12.5,v*4.7,4.2,.55)+schwinge(8.8,v,4.2,6.7,2.3,2.8,st='team')
        S+=schwinge(-4.2,v,4.2,6.7,2.3,2.75,35,175,st='nachtwolke')+schwinge(-9.8,v,4.2,6.7,2.3,2.75,5,145,st='team')+quader(-2.8,2.8,v*3.4,v*5.7,4.8,6.6,'lackwolke')+warnschild((.6,v*5.72,5.7),(0,v,0),1.3)+quader(-7.6,-3.6,v*3.6,v*5.6,4.8,5.9,'stahlblau')+teamdeck(-7.5,-3.7,v*3.7,v*5.5,5.96)
        S+=stumpf((-12.6,-8.4,.55,.55),(-11.3,-9.5,.45,.45),4.8,8.0,'nacht',cy=v*2.9)+[dreh((-10.4,v*2.3,7.0),(0,v,0),[(0,1.5),(.1,1.7),(1.2,1.7),(1.3,1.2)],'goldband',16),scheibe((-10.4,v*3.6,7.0),(0,v,0),1.25,'zahnrad',16)]
    S+=quader(3.0,4.4,-1.6,1.6,4.8,5.6,'lack')+quader(10.6,13.2,-6.2,6.2,1.9,2.9,'goldband')+tafel((13.25,0,2.4),(1,0,0),1.2,1.2)
    for i,(x,v) in enumerate(((2.9,1),(2.9,-1),(-12.4,1),(-12.4,-1))):
        k=f'STUETZE{i+1:02}'; K[k]=('CHASSIS',(x,v*6.2,3.2)); S+=an(quader(x-.5,x+.5,v*3.6,v*6.4,2.9,3.6,'gold')+stange((x,v*6.4,3.9),(x,v*6.4,2.0),.34,'stahl',8)+[dreh((x,v*6.4,1.6),(0,0,1),[(0,1.05),(.3,1.0),(.45,.4),(.6,.35)],'gold',12),scheibe((x,v*6.4,1.6),(0,0,-1),1.05,'dunkel',12,dichte=.4)],k)
    # Mast: liegt entlang x, Fuss am Heck; steht nach AUF senkrecht
    def fachwerk(x0,x1,b0,b1,n,st,r=.2):
        T=[]; f=lambda t:b0+(b1-b0)*t; p=lambda t,a,b:c((x0+(x1-x0)*t,a*f(t),7.0+b*f(t)))
        for a in(1,-1):
            for b in(1,-1): T+=stange(p(0,a,b),p(1,a,b),r,st,6)
        for i in range(n):
            t,u=i/n,(i+1)/n
            for q in(1,-1): T+=stange(p(t,1,q),p(u,-1,q),r*.55,'gold',4)+stange(p(t,-1,q),p(u,1,q),r*.55,'gold',4)+stange(p(t,q,1),p(u,q,-1),r*.55,'gold',4)+stange(p(t,q,-1),p(u,q,1),r*.55,'gold',4)
        return T
    H=lambda x,r,h,**k:bewege(runddach(0,0,0,r,h,8,.45,m=4,knauf_=0,**k),ry(-90) @ rz(22.5),(x,0,7.0))
    M=fachwerk(-10.4,11.0,1.55,1.05,6,'stahlblau',.26)+[dreh((-11.4,0,7.0),(1,0,0),[(0,1.5),(0.02,2.0),(1.6,2.0),(2.0,1.6)],'leiwen',16)]+spule((-9.0,0,7.0),(1,0,0),5.0,1.15,n=16)+isolator((-4.0,0,7.0),(1,0,0),2.0,1.0,3)
    M+=H(.4,3.1,1.5)+H(10.2,2.6,1.4)+[dreh((9.8,0,7.0),(1,0,0),[(0,1.7),(.6,1.7)],'goldband',16)]+teamring((-11.42,0,7.0),(-1,0,0),0,1.5,16)
    K['MAST02']=('MAST01',(-3.5,0,7.0)); I=fachwerk(-3.0,11.6,.72,.6,5,'lack',.15)+stange((-3,0,7),(11.6,0,7),.16,'kupfer',6)
    AR=[]
    for i,(x,l) in enumerate(((2.6,7.0),(6.4,5.6),(9.8,4.2))):
        for v,n in((1,'L'),(-1,'R')):
            k=f'ARM{n}{i+1:02}'; K[k]=('MAST02',(x,v*.75,7.0)); q=schlauch(kurve([(0,0,0),(l*.5,v*.12,0),(l,-v*.35,0)],6),[.40,.34,.30,.26,.20,.10],'gold',6)      # gefaltet: Arm zeigt zur Spitze
            for t in(.55,.95): q+=isolator((l*t,v*.05,0),(0,v,0),1.3,.44,3,8)+kugel((l*t,v*1.45,0),.26,'gold',6,4)
            AR+=an(bewege(q,None,(x,v*.75,7.0)),k)
    I+=H(12.0,2.0,1.6)+isolator((13.4,0,7.0),(1,0,0),1.8,.6,3)+reif((15.6,0,7.0),(1,0,0),1.05,.36)+[scheibe((15.6,0,7.0),(v,0,0),1.05,'kupferblech',16) for v in(1,-1)]+[dreh((15.6,0,7.0),(1,0,0),[(0,.5),(.4,.45),(1.8,.03)],'gold',8)]+ring((15.6,0,7.0),(1,0,0),1.36,.15,'GLUT',16,5)
    K['LEITUNG01']=('MAST02',(17.4,0,7.0))
    def lage(t):      # t 0 gefaltet .. 1 aufgerichtet
        h=glatt((t-.14)/.52); s=glatt((t-.56)/.30); a=glatt((t-.78)/.22); d=glatt(t/.16); A={'MAST01':(NULL,quat((0,1,0),-90*h)),'MAST02':((13.0*s,0,0),EINS)}
        for i,v in enumerate((1,-1,1,-1)): A[f'STUETZE{i+1:02}']=((0,v*2.0*glatt(d*1.6),-1.6*glatt(d*1.6-.6)),EINS)
        for i in range(3): A[f'ARML{i+1:02}']=(NULL,quat((0,0,1),90*a)); A[f'ARMR{i+1:02}']=(NULL,quat((0,0,1),-90*a))
        return A
    return S+an(M,'MAST01')+an(I,'MAST02')+AR,K,{'AUF':(45,lambda i:lage(i/44)),'ZU':(45,lambda i:lage(1-i/44))}
def spulenpanzer():
    K=kn(TURRET=('CHASSIS',(-1.4,0,5.9)),TURRETEL=('TURRET',(3.4,0,8.7)),BARREL=('TURRETEL',(6.0,0,8.7)),MUZZLE=('BARREL',(19.6,0,8.7)),SMOKE01=('CHASSIS',(-13.4,3,5.4)),SMOKE02=('CHASSIS',(-13.4,-3,5.4)))
    X=(8.4,4.2,0,-4.2,-8.7); lauf=[(12.2,2.7,1.6)]+[(x,2.0,2.0) for x in X]+[(-12.2,2.8,1.7)]; S=kette(K,7.7,3.7,[lauf[0],lauf[1],lauf[-2],lauf[-1]],lauf)
    S+=stumpf((-13.2,9.0,5.7,5.7),(-13.6,12.0,5.7,5.7),1.3,3.4,'nacht',boden='dunkel')+stumpf((-13.6,12.6,5.8,5.8),(-13.6,12.6,5.8,5.8),3.3,4.4,'nacht',hinten='lamellen')+pagode(-.4,0,4.75,28.6,20.6,1.35,tx=19.0,ty=12.6,schwung=1.5,hoch=1.35,n=11,glocken=False)+stumpf((-9.9,9.1,6.3,6.3),(-9.8,9.0,6.2,6.2),5.8,6.05,'gold','stahlblau')+zierband(-13.6,12.6,5.8,5.8,3.4,.8)
    for v in(1,-1):
        S+=scheinwerfer(13.0,v*4.6,3.7,.6)+kugel((12.8,v*2.4,3.3),.5,'gold',8,5)+teamdeck(3.4,8.6,v*2.6,v*5.8,6.11)+teamdeck(-9.4,-6.6,v*3.2,v*5.8,6.11)+auspuff(-13.0,v*4.4,4.0,1.8,.5,(-1,0,.35))
        for x in(-9.6,-6.0,-2.4,1.2,4.8): S+=quader(x-1.55,x+1.55,v*9.25,v*9.55,2.5,3.9,'lack')+tafel((x,v*9.56,3.2),(0,v,0),.9,.9,'tafel')
    S+=[viereck((-9.4,-2.8,6.11),(-6.4,-2.8,6.11),(-6.4,2.8,6.11),(-9.4,2.8,6.11),'lamellen',(0,0,1),glatt=False)]
    # Turm: niedrige Lacktrommel mit Goldreifen, hinten zwei Speicherkruege
    o=(-1.4,0,5.95); T=[dreh(o,(0,0,1),[(0,5.0),(.5,5.0)],'stahl',24),dreh(o,(0,0,1),[(.5,5.9),(1.0,6.15),(2.0,6.25),(3.0,6.0),(3.3,5.8)],'lackwolke',28,g=2.0),dreh(o,(0,0,1),[(.3,5.9),(.32,6.3),(.95,6.35),(1.0,6.0)],'goldband',28),dreh(o,(0,0,1),[(3.0,5.9),(3.02,6.2),(3.6,6.15),(3.65,5.6)],'goldband',28),dreh(o,(0,0,1),[(3.6,5.7),(4.1,4.6),(4.5,2.8)],'nacht',28),*bildscheibe((-1.4,0,10.45),(0,0,1),2.82,'medaillon',(1,0,0),24,dichte=1.2)]
    T+=[scheibe((-1.4,0,9.61),(0,0,1),5.55,'team',28,r0=4.4)]; T[-1].P[:,:,2]+=c([[-.02],[-.05]])*0+c([[.62],[.02]]); T+=[]
    for v in(1,-1):
        p=c((-6.6,v*2.5,7.45)); T+=[dreh(p,(-.35,0,1),[(0,1.1),(.5,1.45),(2.4,1.5),(3.4,1.1),(3.8,.7)],'porz',14,ringe=5,dichte=1.2)]+reif(p+c((-.33,0,.94))*4.3,(-.35,0,1),.75,.3,'gold',14)+glimm(p+c((-.33,0,.94))*1.3,(-.35,0,1),.7,1.56,14)+quader(-7.6,-5.4,v*1.2,v*3.8,6.6,7.6,'nacht')
        T+=leitung(p+c((-.33,0,.94))*4.4,(-2.4,v*2.2,9.9),-.8,.16)
    T+=[dreh((-2.2,3.5,9.85),(0,0,1),[(0,.95),(.7,.9),(.9,.5),(.95,.02)],'gold',12)]
    # Rohr: Drache haelt die Kupferspule im Maul
    R=drachenkopf((3.4,0,8.7),1.12,maul=26,bart=False)+[dreh((1.6,0,8.7),(1,0,0),[(0,1.5),(2.4,1.5)],'nacht',14)]
    B=stange((5.6,0,8.7),(9.0,0,8.7),.62,'gold',12)+isolator((8.4,0,8.7),(1,0,0),1.9,1.25,3,14)+[dreh((10.2,0,8.7),(1,0,0),[(0,.7),(.02,1.85),(.5,1.85),(.52,.9)],'goldband',18)]+spule((10.7,0,8.7),(1,0,0),6.0,(1.55,1.40),n=18,wulst=.12)+[dreh((16.6,0,8.7),(1,0,0),[(0,.9),(.02,1.8),(.5,1.8),(.52,.6)],'goldband',18)]
    for i in range(4): q=pi/4+pi/2*i; d=c((0,math.cos(q),math.sin(q)))*1.78; B+=stange((10.5,0,8.7)+d,(16.9,0,8.7)+d,.17,'gold',6)
    B+=isolator((17.1,0,8.7),(1,0,0),1.0,.9,2,14)+reif((18.3,0,8.7),(1,0,0),1.25,.45,'gold',20)+[scheibe((18.3+v*.02,0,8.7),(v,0,0),1.25,'kupferblech',16) for v in(1,-1)]+kugel((19.0,0,8.7),.62,'gold',10,6)+kugel((19.0,0,8.7),.80,'GLUT',10,6)
    for x in(12.6,14.7): B+=[dreh((x,0,8.7),(1,0,0),[(0,1.64),(.18,1.70),(.36,1.64)],'GLUT',18)]
    return S+an(T,'TURRET')+an(R,'TURRETEL')+an(B,'BARREL'),K,{}
def donnergong():
    K=kn(SCHLAEGEL=('CHASSIS',(-10.4,0,18.6)),GONG=('CHASSIS',(.6,0,20.0)),SMOKE01=('CHASSIS',(5.0,4,7))); S=raeder(K,((9.2,2.5,4.7),(-6.4,4.2,6.9)),0,0,2.2)
    # Streitwagen: niedriger Boden, vorn geschwungener Bug
    S+=quader(-12.0,10.6,-2.6,2.6,2.7,4.4,'stahlblau')+stumpf((-12.6,4.0,5.6,5.6),(-12.6,4.0,5.6,5.6),4.4,5.6,'nacht','holz',boden='dunkel')+zierband(-12.6,4.0,5.6,5.6,4.5,1.0)
    S+=stumpf((3.4,13.4,3.4,2.4),(3.6,12.6,3.3,2.3),2.4,6.2,'nacht',vorn='lamellen',boden='dunkel')+zierband(3.6,12.6,3.35,2.35,5.2,.8,'leiwenb')+stumpf((4.4,10.2,2.9,2.4),(5.0,9.0,2.6,2.1),6.2,8.4,'fenster','lack',vorn='glas',m=1,n=4)+teamdeck(4.9,9.1,-2.0,2.0,8.46)+teamfeld((10.2,-1.9,6.3),(12.5,-1.8,6.25),(12.5,1.8,6.25),(10.2,1.9,6.3),(0,0,1))
    S+=drachenkopf((12.2,0,5.6),.62,maul=18,bart=False)+quader(12.4,13.6,-4.4,4.4,1.9,2.7,'goldband')
    for v in(1,-1): S+=schwinge(9.2,v,3.5,5.9,2.5,3.0,st='team')+schwinge(-6.4,v,5.7,8.1,4.2,4.75,25,155,st='lackwolke')+scheinwerfer(13.0,v*2.0,3.7,.5)+gelaender([(-2.6,v*5.3),(3.8,v*5.3)],5.6,1.2)+gelaender([(-12.3,v*5.3),(-10.6,v*5.3)],5.6,1.2)
    S+=gelaender([(-12.3,5.3),(-12.3,-5.3)],5.6,1.2)
    # Ehrentor mit Doppeldach, darunter haengt der Gong
    for v in(1,-1):
        S+=saeule(.6,v*7.6,3.4,20.4,.62)+quader(-.6,1.8,v*5.4,v*8.6,2.6,3.9,'goldband')+quader(-.4,1.6,v*5.2,v*7.8,4.0,5.4,'nacht')+stange((-3.6,v*5.2,5.6),(.4,v*7.5,12.5),.3,'gold')+[dreh((.6,v*7.6,z),(0,0,1),[(0,.70),(.05,.85),(.9,.85),(.95,.70)],'goldband',12) for z in(8.0,14.0)]+laterne(.6,v*9.3,18.4,.7)+stange((.6,v*7.6,19.3),(.6,v*9.5,19.3),.16,'gold',5)
        for q in(1,-1): S+=[t for t in fahne_seite(.6+q*.75,v*7.6,17.6,q)]
    S+=quader(-.2,1.4,-8.4,8.4,18.6,19.6,'leiwen')+quader(.0,1.2,-7.4,7.4,20.4,21.2,'lack')+tafel((1.46,0,20.4),(1,0,0),2.6,2.0)+pagode(.6,0,21.2,5.2,20.4,2.4,tx=12.0,schwung=1.3,quer=True)
    G=bewege(gongscheibe((0,0,0),(1,0,0),6.3),None,(.6,0,12.3))
    for v in(1,-1): G+=leitung((.6,v*3.4,17.6),(.6,v*3.0,19.0),0,.16,3,farbe=(200,150,70))
    # Schlaegel: Balken an zwei Seilen im hinteren Galgen
    for v in(1,-1): S+=stange((-12.2,v*4.6,5.6),(-10.4,v*2.2,18.6),.42,'lack',7,leiste=0)+stange((-6.6,v*4.6,5.6),(-10.4,v*2.2,18.6),.34,'lack',7,leiste=0)
    S+=stange((-10.4,-2.8,18.6),(-10.4,2.8,18.6),.42,'gold',8)+knauf((-10.4,2.2,19.0),.6)+knauf((-10.4,-2.2,19.0),.6); z=12.3; M=[]
    for x in(-12.6,-8.2):
        for v in(1,-1): M+=stange((-10.4,v*1.1,18.6),(x,v*.75,z+.6),.13,'gold',5)
    M+=[dreh((-14.6,0,z),(1,0,0),[(0,.02),(.05,.75),(8.0,.85)],'lackwolke',12,g=1.4),dreh((-6.6,0,z),(1,0,0),[(0,.95),(.3,1.25),(1.9,1.25),(2.3,.95),(2.5,.02)],'seide',14)]+[dreh((x,0,z),(1,0,0),[(0,.9),(.03,1.08),(.6,1.08),(.63,.9)],'goldband',14) for x in(-14.2,-12.9,-8.5,-7.2)]
    def schlag(i):
        T=(0,9,14,16,22,29); W=(0,-26,31.5,31.5,-7,0); j=max(q for q in range(6) if T[q]<=i); g=W[-1] if j==5 else W[j]+(W[j+1]-W[j])*((lambda t:t*t if j==1 else t*t*(3-2*t))((i-T[j])/(T[j+1]-T[j]))); s=0. if i<14 else 5*math.sin((i-14)*1.05)*math.exp(-(i-14)*.16)*(1-(i-14)/15); return {'SCHLAEGEL':(NULL,quat((0,1,0),-g)),'GONG':(NULL,quat((0,1,0),-s))}
    return S+an(G,'GONG')+an(M,'SCHLAEGEL'),K,{'A':(30,schlag)}
def fahne_seite(x,y,z,q,h=7.0,b=1.5):
    """schmales Haengebanner in Spielerfarbe an einem Pfosten"""
    return zier([Stueck([[(x+q*.18*math.sin(s*5),y+u*b/2,z-h*s-(.8 if u==0 and s==1 else 0)) for u in(-1,0,1)] for s in(0,.33,.66,1)],'team',('dir',q,0,0))])
