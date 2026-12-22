"""Die 20 Fahrzeuge der GLA-Panzerschmiede: je Fraktion vier und eine Supereinheit. Jede Funktion liefert (Stuecke, Knochen)."""
from teile import *
def grund(**k): return dict(CHASSIS=(None,(0,0,0)),**k)
def spur(b,x=-9,z=.6): return dict(TREADFX01=('CHASSIS',(x,b,z)),TREADFX02=('CHASSIS',(x,-b,z)))
# ================================================================== GLA
def fuchs():
    """Wuestenfuchs: langer schlanker Spaehpanzer auf sechs hohen Raedern, Zwillings-Maschinenkanone"""
    S=wanne([(-13.2,3.6,6.0,2.6,2.2),(-11.5,2.6,7.4,3.0,2.5),(-3,2.2,7.9,3.1,2.5),(3.5,2.2,7.7,3.1,2.3),(8.2,2.4,6.4,2.9,2.1),(13.4,3.6,4.6,2.0,1.5)],'sand',oben='hell',platten=3.4,flicken=.12)
    R,K=raeder([(8.4,4.0),(8.4,-4.0),(-1.2,4.1),(-1.2,-4.1),(-8.6,4.1),(-8.6,-4.1)],2.35,1.7,('TIRE01','TIRE02','TIRE03','TIRE04','TIRE05','TIRE06')); S+=R
    for v in(1,-1):
        for x,l in((8.4,5.2),(-4.9,12.6)): S+=kiste((x,v*4.0,5.25),(l,1.9,.28),'team' if x>0 else 'oliv',seiten='xXyYzZ',platten=3); S.append(viereck((x+l/2,v*3.1,5.3),(x+l/2,v*4.95,5.3),(x+l/2+1.4,v*4.95,4.1),(x+l/2+1.4,v*3.1,4.1),'oliv',(1,0,1)))
        S+=rohr((-6,v*2.9,6.7),(1.5,v*2.9,6.9),.42,'fass' if v>0 else 'stahl',8); S+=kiste((3.3,v*2.75,6.3),(2.2,.5,1.3),'grau',dreh_=v*4,platten=2)
        S.append(dreh((11.3,v*1.5,5.0),(1,0,.1),[(0,.42),(.35,.42)],'stahl',8)); S.append(scheibe((11.67,v*1.5,5.04),(1,0,.1),.34,'leuchte',8))
        S.append(viereck((10.4,v*.25,5.72),(10.4,v*1.35,5.72),(8.9,v*1.55,6.22),(8.9,v*.25,6.22),'schwarz',(.4,0,1)))
    S+=auspuff(-12.2,1.4,6.6,2.2,(-.5,0,1),.32)+kiste((-9.8,0,7.75),(3.2,3.4,.7),'motor')+rohr((13.0,-1.9,3.6),(13.0,1.9,3.6),.3,'stahl',7)+rad((-13.6,0,5.6),1.5,.9)
    for s in S[-3:]: s.P=(s.P-c((-13.6,0,5.6)))@c([[0,1,0],[-1,0,0],[0,0,1.]])+c((-13.9,0,5.6)); s.N=s.N@c([[0,1,0],[-1,0,0],[0,0,1.]])
    T=[dreh((-1.0,0,7.6),(0,0,1),[(0,2.5),(.5,2.55),(1.9,1.75),(2.2,1.2)],'sand',10,platten=2.4,glatt=False),scheibe((-1.0,0,9.8),(0,0,1),1.25,'motor',10)]+kiste((-3.6,0,8.7),(1.9,2.9,1.3),'team',platten=2)+kiste((.9,0,8.7),(1.0,2.6,1.0),'stahl')
    T+=an(rohrz((1.0,.75,8.75),(8.4,.75,8.9),.17,1)+rohrz((1.0,-.75,8.75),(8.4,-.75,8.9),.17,1),'BARREL01')+kiste((-1.6,1.1,10.3),(.25,1.4,1.1),'grau',neig=-12)+mg(-1.0,1.0,10.9,2.6)+antenne(-3.8,-1.1,9.3,5); [setattr(s,'knochen','TURRET') for s in T if s.knochen=='CHASSIS']
    return S+T,dict(grund(),**K,TURRET=('CHASSIS',(-1,0,7.6)),BARREL01=('TURRET',(1,0,8.8)),MUZZLE01=('BARREL01',(8.6,.75,8.9)),MUZZLE02=('BARREL01',(8.6,-.75,8.9)),SMOKE01=('CHASSIS',(-9,0,8)),SMOKE02=('CHASSIS',(6,0,7)))
def amboss():
    """Amboss: sehr breiter Rammpanzer aus Bulldozer-Teilen, Raeumschild mit Zaehnen, zwei dicke Rohre nebeneinander"""
    S=wanne([(-15,2.4,7.0,6.0,6.0),(-12.5,1.8,8.6,6.6,6.3),(2,1.8,8.8,6.6,6.3),(8.5,2.0,7.6,6.4,5.6),(12.5,3.0,4.8,5.8,5.2)],'sand',oben='graugruen',vorn='rostplatte',platten=4.4,flicken=.16)
    for v in(1,-1): S+=kette(v,(10.6,3.6,2.3),(-12.6,3.6,2.3),(-9.0,7.2,5,1.75),6.7,10.8,.75,deck=(-14.5,11.6,7.2,'oliv'),schuerze=(-13.5,10.5,3.6,6.9,5,('wellblech','rostplatte','oliv','grau')))
    for v in(1,-1): S+=kiste((2.6,v*8.75,7.5),(6.0,4.8,.3),'team',seiten='xXyYZ',platten=3)
    G=[]                                            # gewoelbter Schild
    for x,z in((17.6,.5),(16.3,1.6),(15.7,3.4),(15.9,5.4),(17.0,7.6)): G.append([(x,y,z) for y in(-12.6,0,12.6)])
    S+=[Stueck(G,'rostplatte',('dir',1,0,0)),Stueck(c(G)-(.55,0,0),'stahl',('dir',-1,0,0),dichte=.6),Stueck([[g+c((0,0,.0)) for g in G[-1]],[g-c((.55,0,0)) for g in G[-1]]],'warn',('dir',0,0,1))]+zacken(17.3,-11.4,11.4,.9,8,2.0,.75)
    for v in(1,-1):
        S.append(Stueck([[g[2 if v>0 else 0] for g in G],[g[2 if v>0 else 0]-c((.55,0,0)) for g in G]],'stahl',('dir',0,v,0))); S+=rohr((15.6,v*8.8,4.4),(8.0,v*8.2,5.4),.55,'stahl',8)+rohr((15.8,v*5,6.2),(9.4,v*4.4,7.6),.34,'lauf',7)+kiste((-13.4,v*8.8,8.6),(3.4,3.2,2.2),'kistenholz')
        S+=auspuff(-10.5,v*4.9,8.4,4.6,(-.15,0,1),.6)
    S+=kiste((-10.6,0,9.0),(5.6,7.6,.9),'motor')+saecke([(9.2,-5.2),(9.2,5.2)],6.9,1.3,1.3)+dyn(-14.9,3,5.2)[:0]
    T=turmplatte(-1.5,0,8.7,5.4)+wanne([(-7.6,9.2,12.4,3.6,3.0),(-5.5,9.2,13.4,5.0,4.2),(1.4,9.2,13.4,5.2,4.4),(4.4,9.4,12.2,4.4,3.7)],'sand',oben='hell',vorn='stahl',platten=3.4,flicken=.2)
    for v in(1,-1): T+=kiste((-1.4,v*5.25,11.2),(6.4,.4,3.0),'ziegel',neig=v*1,seiten='xXyYzZ')+an(rohrz((3.8,v*1.7,11.0),(16.0,v*1.7,11.3),.62,1),'BARREL01' if v>0 else 'BARREL02')
    T+=kiste((-9.3,0,11.0),(3.6,6.6,2.4),'team',platten=3)+kuppel(-2.6,2.0,13.3,1.35)+mg(-1.4,2.0,14.9,3.4)+kiste((-2.6,-2.0,13.7),(2.6,2.2,.8),'motor')+antenne(-7,-2.8,12.8,7)+rohr((-7,3.0,13.6),(1,3.4,13.7),.36,'tuchstreif',7)
    [setattr(s,'knochen','TURRET') for s in T if s.knochen=='CHASSIS']
    return S+T,dict(grund(),**spur(8.7,-13),TURRET=('CHASSIS',(-1.5,0,8.7)),BARREL01=('TURRET',(3.8,1.7,11)),BARREL02=('TURRET',(3.8,-1.7,11)),MUZZLE01=('BARREL01',(16.4,1.7,11.3)),MUZZLE02=('BARREL02',(16.4,-1.7,11.3)),SMOKE01=('CHASSIS',(-11,0,9.5)),SMOKE02=('CHASSIS',(8,3,8)),SMOKE03=('TURRET',(-4,0,13.5)))
def donner():
    """Wuestendonner: Halbkettenfahrzeug mit Fuehrerhaus und einer langen, hochgestellten Haubitze auf offener Plattform"""
    S=wanne([(-16,3.0,5.0,3.4,3.4),(4,3.0,5.0,3.4,3.4)],'oliv',platten=4)+wanne([(3.6,3.0,10.2,3.5,3.0),(7.8,3.0,10.0,3.5,2.9),(9.2,3.0,7.6,3.4,2.9)],'sand',oben='hell',platten=3)+wanne([(9.0,2.8,7.4,2.6,2.3),(15.4,2.8,6.4,2.2,1.9)],'sand',vorn='gitter',platten=2.6,flicken=.2)
    R,K=raeder([(12.8,3.9),(12.8,-3.9)],2.2,1.6,('TIRE01','TIRE02')); S+=R
    for v in(1,-1):
        S+=kette(v,(1.0,2.9,2.0),(-13.6,3.2,2.2),(-10.6,-1.8,4,1.5),3.9,7.0,.65); S+=kiste((-5.9,v*5.5,6.0),(17.6,3.6,.4),'team',platten=3); S+=kiste((12.8,v*3.9,5.1),(5.2,1.9,.3),'oliv')
        S.append(viereck((9.03,v*.3,7.9),(9.03,v*2.7,7.9),(7.9,v*2.6,9.7),(7.9,v*.3,9.7),'glas',(1,0,.5),loecher=1)); S.append(viereck((4.6,v*3.42,7.4),(7.2,v*3.4,7.4),(7.0,v*3.12,9.4),(4.7,v*3.12,9.4),'schwarz',(0,v,0)))
        S.append(scheibe((15.5,v*1.5,5.0),(1,0,0),.42,'leuchte',8)); S+=rohr((-15.6,v*4.4,5.2),(-19.0,v*5.8,.5),.35,'stahl',6)+kiste((-19.0,v*5.8,.35),(2.2,1.6,.5),'rostplatte')
        for i in range(4): S.append(dreh((-3.0+1.35*i,v*6.1,6.2),(0,0,1),[(0,.46),(1.7,.46),(2.5,.05)],'bombe',8))
        S+=kiste((-1.0,v*7.0,6.8),(6.0,.2,1.1),'kistenholz')
    S+=kiste((-16.2,0,5.6),(1.0,7.2,1.6),'rostplatte')+rohr((4.4,3.2,10.1),(4.4,3.2,13.0),.36,'stahl',7)
    T=turmplatte(-6.5,0,5.0,4.2,1.2)
    for v in(1,-1): T+=wanne([(-9.4,6.2,9.4,.35,.35),(-3.0,6.2,11.2,.35,.35)],'grau',cy=v*2.4,platten=2.4); T+=kiste((-1.6,v*3.5,9.6),(.4,3.6,6.4),'sand',neig=-16,platten=2.6)
    T+=kiste((-1.6,0,7.2),(.4,3.6,2.2),'sand',neig=-16)
    a=math.radians(24); d=c((math.cos(a),0,math.sin(a))); o=c((-6.2,0,10.0)); B=rohrz(o-d*2,o+d*21,.62,1)+rohr(o-d*5.4,o-d*2,1.25,'stahl',8)+kiste(o-d*4.2,(3.4,2.4,2.4),'motor',neig=-24)
    for v in(.95,-.95): B+=rohr(o+c((0,v,-1.0)),o+c((0,v,-1.0))+d*9,.36,'grau',7)
    T+=an(B,'BARREL01')+kiste((-8.8,3.3,8.2),(1.6,1.4,2.6),'motor'); [setattr(s,'knochen','TURRET') for s in T if s.knochen=='CHASSIS']; m=o+d*21.5
    return S+T,dict(grund(),**K,**spur(5.4,-14),TURRET=('CHASSIS',(-6.5,0,5)),BARREL01=('TURRET',tuple(o)),MUZZLE01=('BARREL01',tuple(m)),SMOKE01=('CHASSIS',(11,0,7)),SMOKE02=('CHASSIS',(-12,0,6)))
def horcher():
    """Horchposten: hoher schmaler Kettenschlepper mit grosser drehender Schuessel und vier Flugabwehrraketen"""
    S=wanne([(-11,2.4,6.4,3.2,3.2),(-9.5,2.0,7.2,3.4,3.3),(4.6,2.0,7.2,3.4,3.3),(9.6,2.8,4.4,3.0,2.8)],'sand',oben='oliv',platten=3.2,flicken=.15)
    for v in(1,-1): S+=kette(v,(8.2,3.4,1.9),(-9.2,3.4,1.9),(-6.4,5.4,5,1.35),3.5,6.0,.6,deck=(-10.6,8.6,6.2,'team'))
    S+=wanne([(-10.4,7.2,12.2,3.3,3.0),(-2.4,7.2,12.2,3.3,3.0)],'graugruen',oben='wellblech',platten=2.8,flicken=.2)+wanne([(-2.4,7.2,10.4,3.0,2.5),(1.6,7.2,10.0,3.0,2.5),(3.6,7.2,8.0,2.9,2.5)],'sand',platten=2.4)
    for v in(1,-1):
        S.append(viereck((3.5,v*.3,8.1),(3.5,v*2.4,8.1),(1.8,v*2.3,9.8),(1.8,v*.3,9.8),'glas',(1,0,1),loecher=1)); S+=kiste((-6.4,v*3.35,9.6),(3.6,.3,2.4),'gitter',seiten='xXyYzZ'); S+=rohr((-9.8,v*2.4,12.2),(-9.8,v*2.4,14.4),.2,'stahl',5)+antenne(-9.6,v*2.6,14,6+v); S.append(scheibe((9.4,v*1.9,4.5),(1,0,.2),.45,'leuchte',8))
    S+=kiste((-8.2,0,12.8),(3.2,2.8,1.2),'motor')+auspuff(-10.6,-2.0,7.6,3,(-.3,0,1),.3)
    A=an(rohr((-6,0,12.0),(-6,0,15.0),.75,'stahl',9)+kiste((-6,0,15.2),(2.2,2.2,1.1),'motor')+schale((-5.2,0,18.4),(1,0,.28),5.0,1.7)+rohr((-6,0,15.4),(-5.5,0,18.2),.55,'stahl',7)+kiste((-7.4,0,16.6),(1.4,2.6,1.6),'team'),'RADAR01')
    T=turmplatte(5.2,0,7.0,1.8,.7)+kiste((5.2,0,8.4),(1.8,1.6,1.8),'sand')
    for v in(1,-1):
        for z in(8.0,9.6): T+=rohr((3.2,v*1.75,z),(7.4,v*1.75,z+1.1),.66,'graugruen',9)+raketen(6.6,v*1.75,z+.9,1.9,.42,14)
    [setattr(s,'knochen','TURRET') for s in T]
    return S+A+T,dict(grund(),**spur(4.7,-10),RADAR01=('CHASSIS',(-6,0,15)),TURRET=('CHASSIS',(5.2,0,7)),**{f'WEAPONA0{i+1}':('TURRET',(8.2,y,z)) for i,(y,z) in enumerate(((1.75,9.3),(-1.75,9.3),(1.75,10.9),(-1.75,10.9)))},SMOKE01=('CHASSIS',(-8,0,12)),SMOKE02=('CHASSIS',(2,0,9)))
def koloss():
    """Wuestenkoloss: fahrende Festung mit umlaufenden Riesenketten, Hauptturm mit zwei Schiffsrohren, Heckturm und Bruecke"""
    S=wanne([(-27,4,12,8.6,8.0),(-24,2.4,14,9.2,8.6),(8,2.4,14.2,9.2,8.6),(18,3,12,9.0,8.0),(26,5.5,7.5,8.0,7.6)],'sand',oben='graugruen',vorn='rostplatte',platten=5.4,flicken=.14)
    for v in(1,-1):
        S+=kette(v,(22.5,8.6,3.6),(-23.5,6.6,3.8),(-17.5,14.5,7,2.7),9.4,15.2,1.0,extra=[(8,14.6),(-14,13.6)]); S+=wanne([(-19,8.0,12.6,.3,.3),(16,8.4,13.0,.3,.3)],'sand',cy=v*15.5,platten=4.4,flicken=.25)
        S+=kiste((-1,v*15.75,10.6),(13,.3,2.6),'team',platten=5); S+=wanne([(-7,7.0,12.4,2.2,2.0),(-5,6.0,13.4,3.0,2.6),(3,6.0,13.4,3.0,2.6),(5.4,7.0,12.0,2.2,1.8)],'oliv',cy=v*17.6,platten=3)
        S+=rohrz((3.6,v*18.0,10.0),(13.4,v*18.4,10.0),.5,1); S+=auspuff(-23,v*5.6,13.4,8,(-.18,0,1),1.05); S+=rohr((25,v*5.4,7.2),(31.5,v*5.4,3.6),.6,'stahl',8)
        for x in(-15,-9): S+=saecke([(x-2.6,v*12.4),(x+2.8,v*12.4)],14.2,1.6,1.7)
    S+=zacken(26.2,-7.0,7.0,6.4,6,4.4,.9)+rohr((31.2,-7,3.4),(31.2,7,3.4),.9,'warn',10)+kiste((-21,0,14.4),(6,10,1.4),'motor')+kiste((14.6,0,13.4),(4.4,9,.8),'ziegel',neig=16)
    # Bruecke
    S+=wanne([(-17.4,14,22.4,4.2,3.6),(-9.4,14,22.6,4.2,3.6),(-7.4,14,20.0,4.1,3.6)],'sand',oben='wellblech',platten=3.4,flicken=.2)+kiste((-12.6,0,20.7),(10.4,8.2,1.5),'glas',seiten='xXyY',rahmen=(0,.25,.5,.75,1),loecher=2)+kiste((-12.8,0,23.2),(9.4,9.2,.7),'team')
    S+=rohr((-15.4,2.4,23.4),(-15.4,2.4,33),.26,'stahl',6)+kiste((-14.0,2.4,31.4),(2.9,.1,2.2),'team')+antenne(-16.5,-2.6,23.5,10)+mg(-9.4,0,24.6,4.4)+saecke([(-8.0,-3.6),(-8.0,3.6)],23.5,1.2,1.1)
    A=an(rohr((-14,-1.4,23.4),(-14,-1.4,25.6),.35,'stahl',6)+kiste((-14,-1.4,26.4),(.6,6.2,1.8),'radarnetz',dreh_=20),'RADAR01')
    T=turmplatte(4,0,14.0,8.0,1.0)+wanne([(-5.4,15,19.4,4.4,3.8),(-2.6,15,21.0,7.0,5.8),(6.4,15,21.0,7.2,6.0),(11.4,15.2,18.6,5.8,4.8)],'sand',oben='hell',vorn='stahl',platten=4,flicken=.2)
    for v in(1,-1): T+=kiste((1.8,v*7.0,18.0),(8.4,.6,4.4),'ziegel',neig=0)+an(rohrz((10.4,v*2.5,17.2),(29.5,v*2.5,17.9),.95,1),'BARREL01' if v>0 else 'BARREL02')+kiste((-.6,v*4.6,21.4),(5,2.4,1.1),'kistenholz')
    T+=kiste((-7.6,0,17.6),(4.6,8.6,3.4),'team',platten=4)+kuppel(1.2,-2.6,20.9,1.9)+mg(3.2,-2.6,23.3,4.6)+saecke([(5.6,-4.6),(6.4,0),(5.6,4.6)],21,1.3,1.2)
    [setattr(s,'knochen','TURRET') for s in T if s.knochen=='CHASSIS']
    H=turmplatte(-22,0,14.9,3.4,.8)+wanne([(-26,15.6,18.4,2.6,2.0),(-20,15.6,19.0,3.0,2.4),(-18.4,15.6,17.6,2.6,2.0)],'graugruen',platten=2.6)
    for y in(-1.4,1.4):
        for z in(17.0,18.6): H+=rohrz((-25.6,y,z),(-33.6,y,z+2.6),.24,1)
    [setattr(s,'knochen','TURRET02') for s in H]
    K=dict(grund(),**spur(12.3,-25,1),RADAR01=('CHASSIS',(-14,-1.4,25)),TURRET=('CHASSIS',(4,0,14)),TURRET02=('CHASSIS',(-22,0,15)),BARREL01=('TURRET',(10.4,2.5,17.2)),BARREL02=('TURRET',(10.4,-2.5,17.2)),MUZZLE01=('BARREL01',(30.2,2.5,17.9)),MUZZLE02=('BARREL02',(30.2,-2.5,17.9)),WEAPONB01=('TURRET02',(-34,1.4,20.4)),WEAPONB02=('TURRET02',(-34,-1.4,20.4)),SMOKE01=('CHASSIS',(-21,4,15)),SMOKE02=('CHASSIS',(14,-5,14)),SMOKE03=('TURRET',(0,0,21)),SMOKE04=('CHASSIS',(-12,0,23)))
    return S+A+T+H,K
# ================================================================== Toxin
def speier():
    """Speier: schmaler Giftspritzer, ein liegender Kessel auf Ketten mit langem Duesenarm"""
    S=wanne([(-11.5,2.2,4.6,2.5,2.5),(7,2.2,4.6,2.5,2.5),(10.6,3.0,3.8,2.2,2.2)],'oliv',platten=3)
    for v in(1,-1): S+=kette(v,(8.4,2.9,1.7),(-9.8,2.9,1.7),(-7.2,6.0,5,1.2),2.6,4.7,.55,deck=(-11,9,5.1,'team'))
    S+=tank((-11.8,0,7.6),14.6,2.9,stil='gifttank',n=18)
    for x in(-9.0,-4.6,-.4): S.append(dreh((x,0,7.6),(1,0,0),[(0,3.0),(.55,3.0)],'stahl',18))
    S+=wanne([(2.4,4.6,9.0,2.4,1.9),(5.6,4.6,8.6,2.4,1.9),(7.6,4.6,6.4,2.3,1.9)],'sand',platten=2.4)
    for v in(1,-1): S.append(viereck((7.5,v*.25,6.6),(7.5,v*1.8,6.6),(5.8,v*1.7,8.4),(5.8,v*.25,8.4),'glas',(1,0,1),loecher=1)); S+=rohr((-7.8,v*2.9,6.0),(3.0,v*2.6,5.5),.28,'gift',6)+tank((-6.4,v*3.6,6.4),4.6,.75)
    S+=rohr((-6.8,0,10.3),(-6.8,0,11.8),.75,'stahl',9)+kiste((-3.0,0,10.6),(1.8,1.5,.5),'warn')+auspuff(-11.2,1.6,8.4,2.6,(-.4,0,1),.3)+rohr((-9.8,0,10.4),(-9.8,0,11.2),.4,'fassgruen',7,zeichen=0)
    T=turmplatte(-.6,0,10.2,1.5,.7)+kiste((-.8,0,11.6),(2.4,1.9,1.7),'team')+rohr((-3.4,0,11.6),(-1.6,0,11.6),.7,'gifttank',9)
    T+=an(rohr((.2,0,11.8),(10.6,0,10.9),.34,'gasrohr',8)+rohr((.2,.7,11.5),(9.0,.55,10.7),.14,'gift',5)+[dreh((10.2,0,10.95),(1,0,-.09),[(0,.36),(.5,.75),(1.5,.95),(1.55,.6)],'stahl',9),scheibe((11.7,0,10.8),(1,0,-.09),.7,'gift',9)],'BARREL01')+kiste((3.4,0,12.4),(.2,2.6,1.7),'grau',neig=-10); [setattr(s,'knochen','TURRET') for s in T if s.knochen=='CHASSIS']
    return S+T,dict(grund(),**spur(3.6,-10),TURRET=('CHASSIS',(-.6,0,10.2)),BARREL01=('TURRET',(.2,0,11.8)),MUZZLE01=('BARREL01',(11.9,0,10.8)),SMOKE01=('CHASSIS',(-8,0,10)),SMOKE02=('CHASSIS',(5,0,8)))
def kroete():
    """Giftkroete: runder gewoelbter Panzer, breit und flach, dickes kurzes Rohr, Blasen aus Giftkugeln"""
    S=[rumpf([(12.6,4.2,.3,.2,.6),(11.4,4.4,4.2,1.2,1.9),(8.0,4.6,7.0,2.6,2.6),(2.5,4.8,8.6,3.7,2.8),(-3.5,4.8,8.7,3.8,2.8),(-8.6,4.6,7.2,2.9,2.6),(-12.0,4.4,4.4,1.5,2.0),(-13.2,4.2,.3,.2,.5)],'sand',22,p=2.3,platten=3.6,flicken=.18,dichte=1.1)]
    for v in(1,-1):
        S+=kette(v,(8.8,2.8,1.8),(-9.4,2.8,1.8),(-6.6,6.2,5,1.4),5.2,8.6,.7)
        G=[[(x,v*(6.0+q[0]),5.0-q[1]) for q in((0,-2.1),(2.1,-1.3),(3.3,.4),(3.4,1.6))] for x in np.linspace(-9.5,9.0,6)]; S.append(Stueck(G,'team',('dir',0,v,.6)))
        for x,r in((-6.0,1.5),(-2.4,1.8),(1.6,1.6)): S.append(dreh((x,v*5.4,7.35),(0,v*.45,1),[(0,r),(r*.6,r*.86),(r*1.0,.05)],'gift',12)); S.append(dreh((x,v*5.4,7.1),(0,v*.45,1),[(0,r*1.16),(.4,r*1.12)],'stahl',12))
        S.append(dreh((10.2,v*2.6,5.6),(1,v*.2,.3),[(0,.95),(.6,.95)],'stahl',10)); S.append(scheibe((10.8,v*2.72,5.78),(1,v*.2,.3),.8,'leuchte',10,farbe=(190,255,90)))
    S+=auspuff(-10.6,2.0,6.4,3.4,(-.6,0,1),.45)+auspuff(-10.6,-2.0,6.4,3.4,(-.6,0,1),.45)+kiste((-8.2,0,7.5),(3,4.2,.7),'motor',neig=-14)
    T=[dreh((0,0,8.2),(0,0,1),[(0,4.6),(.8,4.7),(2.6,3.7),(3.6,2.3),(4.0,.3)],'graugruen',16,platten=2.8,flicken=.2)]+kiste((-4.8,0,9.7),(2.6,4.4,1.7),'team')+tank((-4.0,3.9,9.6),4.4,.85)+tank((-4.0,-3.9,9.6),4.4,.85)
    T+=an(rohrz((3.0,0,9.9),(12.4,0,10.4),1.0,0,'gasrohr')+[dreh((12.0,0,10.38),(1,0,.05),[(0,1.25),(.9,1.5),(1.0,.9)],'stahl',12)],'BARREL01')+kuppel(-.6,1.4,11.4,1.1)+antenne(-3.6,-1.6,10.6,5); [setattr(s,'knochen','TURRET') for s in T if s.knochen=='CHASSIS']
    return S+T,dict(grund(),**spur(6.9,-10),TURRET=('CHASSIS',(0,0,8.2)),BARREL01=('TURRET',(3,0,9.9)),MUZZLE01=('BARREL01',(13.2,0,10.45)),SMOKE01=('CHASSIS',(-8,0,8)),SMOKE02=('TURRET',(0,0,12)))
def gaswerfer():
    """Seuchenmoerser: Kettentraeger mit sechs dicken schraegen Gasrohren und einem Faesserregal am Heck"""
    S=wanne([(-14.5,2.2,5.6,3.7,3.7),(6,2.2,5.6,3.7,3.7),(10.6,2.8,4.4,3.4,3.2)],'oliv',platten=3.6,flicken=.15)
    for v in(1,-1): S+=kette(v,(9.2,3.1,1.9),(-12.4,3.1,1.9),(-9.4,6.6,6,1.4),3.8,6.7,.65,schuerze=(-12.5,8.6,3.2,5.6,5,('wellblech','sand','rostplatte')),deck=(-14,9.6,5.8,'oliv'))
    S+=wanne([(3.4,5.6,10.2,3.6,2.8),(7.0,5.6,9.8,3.6,2.8),(9.0,5.6,7.4,3.4,2.8)],'sand',oben='hell',platten=2.6)
    for v in(1,-1): S.append(viereck((8.95,v*.3,7.6),(8.95,v*2.7,7.6),(7.1,v*2.6,9.6),(7.1,v*.3,9.6),'glas',(1,0,1),loecher=1)); S+=kiste((5.2,v*3.35,7.8),(3.0,.3,3.0),'team',neig=0); S+=rohr((3.8,v*2.4,10.0),(3.8,v*2.4,12.6),.32,'stahl',6)
    for i,(y,z) in enumerate(((-2.4,6.9),(0,6.9),(2.4,6.9),(-1.2,9.0),(1.2,9.0))): S+=fass((-12.9,y,z),(1,0,0),1.1,3.0,('fassgruen','fassgruen','fass')[i%3],10)
    S+=kiste((-12.9,0,5.75),(3.4,7.4,.3),'bohlen')
    for y in(-3.7,3.7): S+=rohr((-12.9,y,5.8),(-12.9,y,9.6),.2,'stahl',5)
    T=turmplatte(-3.6,0,5.5,3.6,1.0)+kiste((-3.6,0,7.3),(4.6,5.6,1.8),'graugruen'); a=math.radians(48); d=c((math.cos(a),0,math.sin(a))); M=[]
    for j in range(2):
        for i in range(3):
            o=c((-6.0+3.5*j,(i-1)*2.35,7.6)); T+=rohr(o,o+d*7.6,1.02,'gasrohr',12); T.append(scheibe(o+d*7.63,d,.86,'schwarz',12)); T.append(dreh(o+d*7.0,d,[(0,1.12),(.6,1.12)],'stahl',12)); T.append(dreh(o+d*6.9,d,[(0,.75),(.45,.6),(.95,.05)],'giftkopf',10)); M.append(o+d*8.4)
    T+=kiste((-1.2,0,10.6),(.5,7.6,.6),'warn',neig=-42)+kiste((-3.6,3.6,8.6),(3.6,.4,2.2),'team')+kiste((-3.6,-3.6,8.6),(3.6,.4,2.2),'team'); an(T,'TURRET')
    return S+T,dict(grund(),**spur(5.2,-12),TURRET=('CHASSIS',(-3.6,0,5.5)),**{f'WEAPONA0{i+1}':('TURRET',tuple(m)) for i,m in enumerate(M)},SMOKE01=('CHASSIS',(-12,0,10)),SMOKE02=('CHASSIS',(5,0,10)))
def schnueffler():
    """Schnueffler: Spuerwagen auf acht kleinen Raedern, Ruessel mit Sonden vorn, Mast mit drehendem Sensorbalken"""
    S=[rumpf([(-13.05,5.4,.05,.05,.05,3.4),(-13,5.4,1.6,1.2,1.4,3.4),(-11.6,5.4,3.0,2.3,2.2,3.6),(-2,5.4,3.3,2.8,2.4,3.8),(5,5.2,3.2,2.6,2.3,3.6),(9.4,4.8,2.6,1.7,1.9,3.2),(11.6,4.4,1.4,.8,1.1,3)],'sand',18,platten=3,flicken=.15)]
    N=[f'TIRE0{i}' for i in range(1,9)]; R,K=raeder([(8.2,3.6),(8.2,-3.6),(2.7,3.7),(2.7,-3.7),(-3.6,3.7),(-3.6,-3.7),(-9.2,3.6),(-9.2,-3.6)],1.75,1.4,N); S+=R
    S.append(rumpf([(5.2,7.0,2.7,.5,.7,3.4),(6.8,6.6,2.5,.6,.7,3.2),(9.2,5.8,2.2,.3,.7,3)],'glas',14,rahmen=(.03,.5,.97),laengs=(.3,.5,.7),loecher=1))
    for v in(1,-1): S+=kiste((-.4,v*3.55,4.4),(19,.9,.3),'team'); S+=tank((-9.6,v*2.9,7.4),5.4,.8); S+=rohr((9.8,v*1.1,4.4),(14.6,v*1.9,2.0),.22,'stahl',6)+[dreh((14.4,v*1.9,2.4),(.3,0,-1),[(0,.3),(.5,.7),(1.5,.7),(1.7,.2)],'gift',9)]; S+=kiste((3.4,v*3.3,6.0),(2,.2,1.2),'schwarz',seiten='yY')
    S+=rohr((10.6,0,4.6),(15.6,0,3.2),.55,'gasrohr',9)+[dreh((15.4,0,3.26),(1,0,-.28),[(0,.6),(.9,1.15),(1.0,.8)],'lochblech',10)]+kiste((-6.4,0,8.5),(5.0,3.6,1.3),'graugruen',platten=2)+kiste((-11.4,0,7.4),(1.6,3.2,1.8),'motor')
    A=an(rohr((-5.4,0,9.0),(-5.4,0,14.6),.38,'stahl',7)+kiste((-5.4,0,15.0),(1.5,1.5,1.2),'motor')+kiste((-5.4,0,16.2),(1.1,8.4,1.5),'radarnetz')+kiste((-5.4,0,17.1),(1.3,8.6,.3),'team')+[dreh((-5.4,y,16.2),(0,1,0),[(0,.2),(.2,.95),(.9,.95),(1.1,.2)],'giftkopf',9) for y in(-5.3,4.2)],'RADAR01')
    T=turmplatte(1.2,0,8.0,1.5,.6)+kiste((1.2,0,9.3),(2.4,2.0,1.4),'oliv')+an(rohrz((2.0,0,9.4),(7.4,0,9.6),.2,0)+rohr((2.0,.5,9.1),(5.6,.5,9.2),.16,'gift',5),'BARREL01')+kiste((.8,-1.1,9.6),(1.4,.7,1.1),'fassgruen' if 0 else 'motor'); [setattr(s,'knochen','TURRET') for s in T if s.knochen=='CHASSIS']
    return S+A+T,dict(grund(),**K,RADAR01=('CHASSIS',(-5.4,0,14)),TURRET=('CHASSIS',(1.2,0,8)),BARREL01=('TURRET',(2,0,9.4)),MUZZLE01=('BARREL01',(7.7,0,9.6)),SMOKE01=('CHASSIS',(-9,0,8)),SMOKE02=('CHASSIS',(6,0,7)))
def seuche():
    """Seuchenbringer: fahrende Giftfabrik auf vier Kettenlaufwerken, Kessel, Schlote, Giftbecken und Zwillings-Giftkanone"""
    S=wanne([(-28,5,9,8.4,8.4),(-26,4,10,9,8.8),(20,4,10,9,8.8),(26,6,8,8,8)],'oliv',oben='lochblech',vorn='warn',platten=5,flicken=.12)
    for v in(1,-1):
        for x in(13.6,-16): S+=kette(v,(x+7.4,3.6,2.6),(x-7.4,3.6,2.6),(x-3.6,x+3.6,3,2.2),9.4,14.8,.9,extra=[(x-2,9.0),(x+2,9.0)],deck=(x-7,x+7,9.8,'team'))
        S+=rohr((-24,v*10.6,8.0),(22,v*10.6,8.0),.8,'gifttank',9); S+=rohr((-4,v*8,9),(-4,v*13.2,9),.6,'stahl',8)
        for x,r,h in((-20.6,3.7,14),(-12.4,3.3,10.5)):
            S.append(dreh((x,v*5.2,10),(0,0,1),[(0,r*.94),(.6,r),(h,r),(h+r*.45,r*.55),(h+r*.55,.3)],'gifttank',18)); S.append(dreh((x,v*5.2,10+h*.55),(0,0,1),[(0,r*1.06),(.8,r*1.06)],'stahl',18)); S+=rohr((x,v*5.2,10+h+r*.4),(x,v*5.2,12.6+h+r*.4),.5,'stahl',8)
        S+=rohr((-20.6,v*5.2,24.6),(-12.4,v*5.2,21.4),.42,'gasrohr',8)+rohr((-12.4,v*2.2,14),(-3,v*2.2,14),.6,'gasrohr',9)
        S+=auspuff(-26.4,v*3.0,10,19,(-.03,0,1),1.25); S.append(dreh((-26.9,v*3.0,27.8),(0,0,1),[(0,1.7),(1.2,1.7)],'warn',12))
        S+=rohr((25,v*6,7),(31,v*7.4,4.4),.5,'stahl',7)+[dreh((31,v*7.4,4.9),(.5,0,-1),[(0,.5),(.8,1.3),(1.4,1.3)],'gift',10)]
        S+=wanne([(20.6,9.8,13,.3,.3),(26,8,10.4,.3,.3)],'warn',cy=v*8.0)
    # Becken und Fuehrerhaus
    S+=kiste((-3.6,0,11.6),(8.4,11,3.4),'stahl',seiten='xXyY')+[viereck((-7.4,-5.1,13.0),(.2,-5.1,13.0),(.2,5.1,13.0),(-7.4,5.1,13.0),'gift',(0,0,1))]
    for v in(1,-1): S+=kiste((-3.6,v*5.5,13.4),(9,.9,.6),'warn')
    for x in(-7.9,.7): S+=kiste((x,0,13.4),(.9,11.8,.6),'warn')
    S+=wanne([(16.4,10,16.4,4.0,3.3),(20.4,10,16.0,4.0,3.3),(22.8,10,12.8,3.8,3.3)],'sand',oben='hell',platten=3)+kiste((18.4,0,16.7),(5,7.4,.6),'team')
    for v in(1,-1): S.append(viereck((22.7,v*.3,13.0),(22.7,v*3.2,13.0),(20.5,v*3.1,15.8),(20.5,v*.3,15.8),'glas',(1,0,1),loecher=2)); S+=tank((14,v*6.6,11.4),8,1.3)
    S+=antenne(17,-2.6,17,9)+rohr((17,2.4,17),(17,2.4,25),.24,'stahl',5)+kiste((18.4,2.4,23.8),(2.7,.1,2),'team')
    T=turmplatte(8.6,0,10,5.6,3.6)+[dreh((8.6,0,13.6),(0,0,1),[(0,5.8),(1.6,6.0),(4.2,4.6),(5.6,2.6),(6.0,.3)],'graugruen',18,platten=3.4,flicken=.2)]+kiste((2.2,0,16.2),(4,7.4,3),'team',platten=3)
    for v in(1,-1): T+=tank((3.4,v*5.6,16.0),7.6,1.5)+an(rohrz((12.6,v*1.9,16.4),(27.4,v*1.9,18.6),1.0,0,'gasrohr')+[dreh((27.0,v*1.9,18.5),(1,0,.15),[(0,1.3),(1.2,1.8),(1.3,1.1)],'stahl',12),scheibe((28.35,v*1.9,18.72),(1,0,.15),1.2,'gift',12)],'BARREL01' if v>0 else 'BARREL02')
    T+=kuppel(7.4,0,19.2,1.6)+mg(9,0,21.4,4); [setattr(s,'knochen','TURRET') for s in T if s.knochen=='CHASSIS']
    return S+T,dict(grund(),**spur(12,-24,1),TURRET=('CHASSIS',(8.6,0,13.6)),BARREL01=('TURRET',(12.6,1.9,16.4)),BARREL02=('TURRET',(12.6,-1.9,16.4)),MUZZLE01=('BARREL01',(28.8,1.9,18.8)),MUZZLE02=('BARREL02',(28.8,-1.9,18.8)),STEAM01=('CHASSIS',(-27,3,29.4)),STEAM02=('CHASSIS',(-27,-3,29.4)),SMOKE01=('CHASSIS',(-16,5,22)),SMOKE02=('CHASSIS',(18,0,17)),SMOKE03=('CHASSIS',(-4,0,14)))
# ================================================================== Stealth
def viper():
    """Viper: sehr flacher Jagdpanzer ohne Turm, scharfer Keil unter Tarnnetz, langes Rohr in der Mitte"""
    S=wanne([(-14.5,2.0,5.0,5.0,4.2),(-12.5,1.6,6.0,5.4,3.8),(-2,1.6,6.6,5.6,3.2),(3,1.6,6.2,5.4,3.0),(15.6,2.4,2.9,4.6,4.2)],'sand',oben='graugruen',platten=4,flicken=.1)
    for v in(1,-1):
        S+=kette(v,(11.2,2.5,1.5),(-12.0,2.5,1.5),(-9.2,8.6,6,1.15),4.6,7.4,.6); S+=wanne([(-14.4,3.4,4.6,.25,.25),(12.6,3.0,4.2,.25,.25)],'team',cy=v*7.7,platten=4); S.append(viereck((-14.4,v*4.0,5.0),(12.6,v*4.4,3.9),(12.6,v*7.9,4.0),(-14.4,v*7.9,4.7),'oliv',(0,0,1)))
        S+=kiste((9.6,v*2.8,4.5),(1.6,.9,.3),'schwarz',neig=16); S+=rohr((-13.6,v*3.6,5.4),(-14.9,v*3.6,5.4),.55,'duese',8)
    S+=an(rohrz((3.2,0,5.9),(23.4,0,6.5),.46,1),'BARREL01')+kiste((4.2,0,5.8),(3.0,2.6,1.6),'stahl',neig=14)+kuppel(-3.6,-1.5,6.4,1.1,luke=False)+kiste((-2.4,1.5,6.9),(1.4,1.2,.7),'glas')
    S+=netzdach(-13.8,-5.0,5.2,7.6,.4,rand=1.6)+netzdach(-3.6,1.8,4.6,7.2,.2,n=4,rand=1.6)[:0]+antenne(-12,2.4,6.4,4)+rohr((-9,-3.9,6.6),(-1.5,-3.9,6.6),.3,'tuchstreif',6)[:0]
    return S,dict(grund(),**spur(6,-13),BARREL01=('CHASSIS',(3.2,0,5.9)),MUZZLE01=('BARREL01',(23.9,0,6.5)),SMOKE01=('CHASSIS',(-9,0,7)),SMOKE02=('CHASSIS',(6,0,6)))
def gecko():
    """Gecko: winziger Raketenflitzer auf kurzen Dreiecksketten, zwei grosse Raketen auf dem Ruecken"""
    S=wanne([(-7.4,2.4,4.6,1.7,1.4),(-5.6,1.9,5.8,1.9,1.5),(1.6,1.9,5.8,1.9,1.4),(4.4,2.2,4.4,1.7,1.3),(7.0,2.9,3.4,1.1,.9)],'sand',oben='oliv',platten=2.2,flicken=.1)
    for v in(1,-1): S+=kette(v,(4.6,1.7,1.0),(-5.2,1.7,1.0),(-2.8,2.6,3,.95),2.1,4.0,.45,extra=[(-1.2,5.0),(.8,5.0)]); S.append(viereck((3.9,v*.15,4.75),(3.9,v*1.15,4.75),(2.2,v*1.2,5.65),(2.2,v*.15,5.65),'schwarz',(1,0,1))); S+=kiste((-.2,v*3.05,5.4),(3.2,1.7,.25),'team')
    S+=kiste((-6.2,0,5.4),(1.6,2.4,1.0),'motor')+antenne(-6.4,-1.1,5.6,4.4)+[scheibe((6.4,v*.6,3.7),(1,0,.4),.3,'leuchte',7) for v in(1,-1)]
    T=turmplatte(-1.6,0,5.7,1.0,.8)+kiste((-1.6,0,6.9),(1.4,3.8,.8),'stahl')
    for v in(1,-1): T+=rohr((-4.6,v*1.35,7.7),(1.4,v*1.35,8.3),.85,'graugruen',10)+raketen(.7,v*1.35,8.25,2.0,.62,6,'nachtkopf')+[scheibe((-4.65,v*1.35,7.7),(-1,0,-.1),.6,'schwarz',9)]
    T+=kiste((-1.4,0,8.6),(1.1,1.0,1.2),'glas')+netzdach(-4.2,.4,2.6,9.2,.1,n=4,rand=1.0); an(T,'TURRET')
    return S+T,dict(grund(),**spur(3,-5),TURRET=('CHASSIS',(-1.6,0,5.7)),WEAPONA01=('TURRET',(2.4,1.35,8.5)),WEAPONA02=('TURRET',(2.4,-1.35,8.5)),SMOKE01=('CHASSIS',(-5,0,6)))
def nachtwerfer():
    """Nachtregen: Raketenwerfer mit zwoelf Rohren in einem kantigen Kasten, ganzes Heck unter Tarnnetz"""
    S=wanne([(-15,2.2,5.4,3.6,3.6),(7,2.2,5.4,3.6,3.6),(11.8,3.0,3.8,3.0,3.0)],'oliv',platten=3.6)
    for v in(1,-1): S+=kette(v,(9.6,3.0,1.8),(-13.0,3.0,1.8),(-10,7.0,6,1.35),3.7,6.4,.6,deck=(-14.4,10.2,5.6,'sand'))
    S+=wanne([(4.6,5.4,9.0,3.4,2.4),(8.0,5.4,8.6,3.4,2.4),(11.4,5.0,5.8,3.0,2.5)],'sand',oben='graugruen',platten=2.6)
    for v in(1,-1): S.append(viereck((10.9,v*.3,6.2),(10.9,v*2.3,6.2),(8.3,v*2.2,8.3),(8.3,v*.3,8.3),'schwarz',(1,0,1))); S+=kiste((6.4,v*3.05,7.2),(3.0,.25,2.2),'team',neig=0); S+=kiste((-13.2,v*5.0,6.8),(2.8,2.2,2.0),'kistenholz')
    a=20; q=math.radians(a); d=c((math.cos(q),0,math.sin(q))); u=c((-math.sin(q),0,math.cos(q))); o=c((-6.0,0,9.6)); M=[]
    T=turmplatte(-6,0,5.4,3.2,1.2)+kiste((-6,0,7.4),(3.4,4.6,1.8),'stahl')+kiste(o,(12.6,7.0,4.4),'graugruen',neig=-a,stile={'X':'dunkel','x':'motor'},platten=3.4)+kiste(o+u*2.45,(12.8,7.2,.45),'team',neig=-a)
    for i in range(4):
        for j in range(3): p=o+d*6.2+c((0,(i-1.5)*1.65,0))+u*(j-1)*1.38; T+=[dreh(p,d,[(0,.62),(.45,.62)],'stahl',9)]+raketen(*(p-d*.7),1.7,.48,a,'nachtkopf'); M.append(p+d*1.6)
    N=[[o+d*x+c((0,y,0))+u*(2.95-abs(y/4.6)**3*2.2+.15*math.sin(x*2+y)) for y in np.linspace(-4.6,4.6,7)] for x in np.linspace(-6.6,4.2,6)]; T+=[Stueck(N,'tarnnetz',('dir',0,0,1)),Stueck(c(N)-u*.1,'tarnnetz',('dir',0,0,-1),dichte=.4)]; an(T,'TURRET')
    return S+T+antenne(4.8,2.2,9,5),dict(grund(),**spur(5,-13),TURRET=('CHASSIS',(-6,0,5.4)),**{f'WEAPONA{i+1:02}':('TURRET',tuple(m)) for i,m in enumerate(M)},SMOKE01=('CHASSIS',(-12,0,7)),SMOKE02=('CHASSIS',(7,0,9)))
def schleier():
    """Schleier: Stoerpanzer mit achteckigem Aufbau, drehendem Kranz aus Antennenplatten und Laserstoerer"""
    S=wanne([(-11.5,2.2,5.4,3.5,3.5),(5.6,2.2,5.4,3.5,3.5),(10.2,3.0,3.8,3.2,3.0)],'sand',platten=3.4)
    for v in(1,-1): S+=kette(v,(8.4,2.9,1.7),(-9.6,2.9,1.7),(-6.8,6.0,5,1.3),3.6,6.2,.6,schuerze=(-10,8,2.6,5.4,3,('team','oliv')),deck=(-11,9,5.5,'oliv'))
    S+=[dreh((-2.6,0,5.4),(0,0,1),[(0,5.4),(3.6,4.8),(4.6,3.6)],'graugruen',8,platten=2.8,glatt=False,flicken=.12),scheibe((-2.6,0,9.95),(0,0,1),3.7,'motor',8)]+wanne([(2.0,5.4,8.0,2.6,1.9),(4.6,5.4,7.6,2.6,1.9),(7.6,5.2,5.8,2.4,2.0)],'sand',platten=2.4)
    for v in(1,-1): S.append(viereck((7.3,v*.2,6.0),(7.3,v*1.9,6.0),(4.8,v*1.8,7.4),(4.8,v*.2,7.4),'schwarz',(1,0,1))); S+=antenne(-10.4,v*2.8,5.8,9)+antenne(-9.4,v*1.2,5.8,7); S+=kiste((-9.6,v*2.2,6.4),(2.6,2.0,1.6),'motor')
    A=rohr((-2.6,0,9.8),(-2.6,0,14.8),.55,'stahl',8)
    for i in range(4):
        q=math.radians(90*i+45); m=c((-2.6+3.3*math.cos(q),3.3*math.sin(q),12.6)); A+=kiste(m,(.5,4.0,4.2),'grau',dreh_=90*i+45,neig=-10,stile={'X':'radarnetz'})+rohr((-2.6,0,12.4),m,.2,'stahl',5,enden=False)
    A+=[dreh((-2.6,0,14.6),(0,0,1),[(0,1.7),(.5,1.9),(1.5,1.3),(2.0,.1)],'team',12)]+antenne(-2.6,0,16.4,3); an(A,'RADAR01')
    T=turmplatte(1.0,0,8.0,1.1,.6)+kiste((1.2,0,9.2),(1.8,1.5,1.4),'oliv')+an(rohr((1.8,0,9.3),(5.2,0,9.4),.3,'lauf',8)+[dreh((4.6,0,9.4),(1,0,0),[(0,.35),(.8,.95),(1.4,1.0)],'radarnetz',10,ref='innen'),dreh((4.5,0,9.4),(1,0,0),[(0,.4),(.8,1.0),(1.4,1.05)],'grau',10),scheibe((5.3,0,9.4),(1,0,0),.32,'leuchte',8,farbe=(150,210,255))],'BARREL01'); [setattr(s,'knochen','TURRET') for s in T if s.knochen=='CHASSIS']
    return S+A+T,dict(grund(),**spur(4.9,-10),RADAR01=('CHASSIS',(-2.6,0,12)),TURRET=('CHASSIS',(1,0,8)),BARREL01=('TURRET',(1.8,0,9.3)),WEAPONA01=('BARREL01',(6.0,0,9.4)),SMOKE01=('CHASSIS',(-9,0,7)),SMOKE02=('CHASSIS',(4,0,8)))
def basilisk():
    """Basilisk: riesige flache Pfeilspitze auf vier Ketten, geduckter Turm mit einem ueberlangen Rohr, Raketenschaechte"""
    # Pfeilfoermiger Koerper: Oberseite und Unterseite aus Randlinien
    R=[(-26,9.5),(-24,15.5),(-14,17.5),(2,14.5),(16,8.5),(30,1.2)]; F=lambda x:float(np.interp(x,[-26,-12,4,30],[9.6,12.2,12.6,8.4])); S=[]
    for v in(1,-1):
        G=[[(x,v*b*t,(F(x)*(1-t**2.2*.42))) for t in(0,.34,.62,.86,1)] for x,b in R]; S.append(Stueck(G,'sand',('dir',0,0,1),glatt=False,platten=5,flicken=.06)); O=[g[-1] for g in G]; U=[(x,v*b*.93,4.2) for x,b in R]
        S.append(Stueck([O,U],'graugruen',('dir',0,v,-.2),glatt=False,platten=4)); S.append(Stueck([[(x,0,4.0) for x,b in R],U],'dunkel',('dir',0,0,-1),dichte=.3))
        for x in(9.4,-14.4): S+=kette(v,(x+5.4,2.9,2.0),(x-5.4,2.9,2.0),(x-2.7,x+2.7,3,1.7),4.6 if x>0 else 8.4,8.8 if x>0 else 13.6,.8,extra=[])
        H=lambda x,t:(x,v*float(np.interp(x,[q[0] for q in R],[q[1] for q in R]))*t,F(x)*(1-t**2.2*.42)+.22)
        for x0,x1 in((-23,-13),(2.5,15.5)): S.append(Stueck([[H(x,t) for t in(.66,.76,.86,.95)] for x in np.linspace(x0,x1,4)],'team',('dir',0,v*.4,1)))
        for i in range(3): S+=kiste((-19.6+4.4*i,v*9.0,F(-19.6+4.4*i)*.88),(3.4,3.6,1.0),'schwarz',seiten='xXyYZ',dichte=.5)+kiste((-19.6+4.4*i,v*9.0,F(-19.6+4.4*i)*.88+.52),(1.5,3.4,.1),'grau',seiten='Z')
        S+=rohr((-25.4,v*5.6,6.8),(-27.4,v*5.6,6.8),1.5,'duese',10); S.append(scheibe((-27.42,v*5.6,6.8),(-1,0,0),1.2,'schwarz',10)); S+=kiste((18.5,v*2.7,8.4),(3.2,1.3,.25),'schwarz',neig=14)
    S.append(Stueck([[(30,1.2*q,4.2) for q in(-1,-.5,0,.5,1)],[(30,1.2*q,F(30)*(1-abs(q)**2.2*.42)) for q in(-1,-.5,0,.5,1)]],'stahl',('dir',1,0,0))); S+=zacken(29.6,-.6,.6,5.6,2,2.4,.7)
    S.append(Stueck([[(-26,y*9.5,F(-26)*(1-abs(y)**2.2*.42)) for y in np.linspace(-1,1,7)],[(-26,y*8.9,4.2) for y in np.linspace(-1,1,7)]],'motor',('dir',-1,0,0)))
    S+=netzdach(-24.5,-13.0,8.6,12.9,.4,rand=2.4)
    T=turmplatte(-3,0,12.0,6.4,.9)+wanne([(-12,12.8,14.6,4.0,2.4),(-8.6,12.8,16.8,6.2,3.4),(0,12.8,16.8,6.6,3.4),(8.4,13.0,14.0,3.6,2.4)],'graugruen',oben='sand',platten=4,flicken=.08)
    T+=an(rohrz((5,0,14.8),(35,0,16.4),.85,1)+[dreh((5,0,14.8),(1,0,.053),[(0,1.9),(6,1.7),(6.4,1.1)],'stahl',10,glatt=False)],'BARREL01')
    for v in(1,-1): T+=wanne([(-8.4,13.4,15.0,.3,.2),(-.6,13.4,15.0,.3,.2)],'team',cy=v*6.2); T+=an(rohr((4,v*.0+v*1.3,14.2),(20,v*.9,15.1),.22,'stahl',6),'BARREL01')
    T+=kiste((-3.4,-1.6,17.2),(1.6,1.5,.9),'glas')+kuppel(-5.4,1.4,16.7,1.3,luke=False)+antenne(-10,-1.6,14.4,8); [setattr(s,'knochen','TURRET') for s in T if s.knochen=='CHASSIS']
    M={f'WEAPONB0{i+1}':('CHASSIS',(-19.6+4.4*(i//2),9.0*(1-2*(i%2)),12.5)) for i in range(6)}
    return S+T,dict(grund(),**spur(11,-20,1),TURRET=('CHASSIS',(-3,0,12)),BARREL01=('TURRET',(5,0,14.8)),MUZZLE01=('BARREL01',(35.8,0,16.5)),**M,SMOKE01=('CHASSIS',(-18,0,12)),SMOKE02=('CHASSIS',(12,3,10)),SMOKE03=('TURRET',(-3,0,17)))
# ================================================================== Demolition
def rollbombe():
    """Rollbombe: kleiner Kettenschlitten, auf dem nur eine dicke Bombe liegt"""
    S=wanne([(-6.4,1.6,3.0,1.8,1.8),(5.4,1.6,3.0,1.8,1.8),(6.8,2.2,2.7,1.6,1.6)],'rostplatte',platten=2.4)
    for v in(1,-1): S+=kette(v,(4.8,1.9,1.15),(-5.2,1.9,1.15),(-3.2,2.9,4,.85),1.9,3.7,.42); S+=kiste((-.2,v*2.8,3.5),(9.8,2.0,.25),'team'); S+=dyn(-3.4,v*2.7,4.1,2.0)+dyn(-1.0,v*2.7,4.1,2.0,3)
    S+=bombe((-6.6,0,5.9),(1,0,.02),14.2,2.35)
    for x in(-2.6,2.4): S.append(dreh((x,0,5.9),(1,0,.02),[(0,2.5),(.5,2.5)],'stahl',16)); S+=kiste((x+.2,0,3.3),(.6,4.4,1.4),'bohlen')
    S+=kiste((-5.0,0,8.5),(1.8,1.6,1.4),'motor')+antenne(-5.2,.5,9.1,6)+[dreh((-5.0,0,9.2),(0,0,1),[(0,.45),(.5,.45),(.7,.1)],'leuchte',8,farbe=(255,60,40))]+rohr((7.0,.9,5.9),(8.9,.9,5.9),.12,'stahl',5)+rohr((7.0,-.9,5.9),(8.9,-.9,5.9),.12,'stahl',5)+kiste((8.9,0,5.9),(.3,3.4,2.6),'warn')
    return S,dict(grund(),**spur(2.8,-5),SMOKE01=('CHASSIS',(-5,0,8)))
def brecher():
    """Mauerbrecher: hoher Kasten ohne Turm mit kurzem, riesigem Moerserrohr und Dornen an der Front"""
    S=wanne([(-13.6,2.4,7.0,4.6,4.6),(-12.0,1.8,7.6,4.8,4.8),(8.6,1.8,7.6,4.8,4.8),(12.2,3.4,4.6,4.4,4.4)],'sand',vorn='rostplatte',platten=4)
    for v in(1,-1): S+=kette(v,(10.0,3.4,2.1),(-11.2,3.4,2.1),(-8,7.0,5,1.65),4.9,8.6,.75,deck=(-13,10.8,6.8,'oliv'),schuerze=(-12,9.6,3.2,6.6,4,('ziegel','rostplatte','ziegel')))
    S+=wanne([(-10.4,7.4,13.6,5.4,4.2),(-8.6,7.4,15.2,5.8,4.4),(2.4,7.4,15.2,5.8,4.4),(8.0,7.4,8.6,5.4,4.8)],'graugruen',oben='sand',vorn='stahl',platten=4,flicken=.22)
    for v in(1,-1): S+=kiste((-3.4,v*5.35,11.2),(8.4,.5,3.6),'team',neig=0,platten=4); S+=saecke([(-9.6,v*6.6),(1.4,v*6.8)],7.0,1.5,1.6); S+=auspuff(-10.4,v*3.2,12.4,3.8,(-.5,0,1),.5); S+=kiste((3.3,v*3.9,13.0),(.3,1.2,.7),'schwarz',neig=-30)
    a=math.radians(20); d=c((math.cos(a),0,math.sin(a))); o=c((3.6,0,10.4)); S+=[dreh(o,d,[(0,3.2),(1.0,3.1),(1.8,2.6)],'stahl',16)]+an([dreh(o,d,[(0,2.3),(2.4,2.3),(2.6,2.0),(7.2,2.0),(7.3,2.6),(8.6,2.6)],'lauf',16),scheibe(o+d*8.6,d,2.6,'stahl',16),scheibe(o+d*8.68,d,1.95,'schwarz',16)],'BARREL01')
    S+=zacken(12.0,-3.8,3.8,4.0,5,3.4,.7)+[Stueck([[(12.8,y,1.0),(12.8,y,1.6)] for y in(-7,7)],'warn',('dir',1,0,0))]+rohr((-9,-1.6,15.4),(-9,-1.6,18.6),.3,'stahl',6)+rohr((-9,-1.6,18.4),(-3.4,-1.6,19.6),.24,'warn',6)+rohr((-3.6,-1.6,19.5),(-3.6,-1.6,16.8),.08,'stahl',4,enden=False)+bombe((-5.6,-1.6,16.2),(1,0,0),4.4,.85,False)
    S+=kuppel(-5,2.2,15.1,1.3)+mg(-3.6,2.2,16.9,3.4); m=o+d*9.4
    return S,dict(grund(),**spur(6.7,-12),BARREL01=('CHASSIS',tuple(o)),MUZZLE01=('BARREL01',tuple(m)),SMOKE01=('CHASSIS',(-9,0,15)),SMOKE02=('CHASSIS',(4,2,14)))
def schleuder():
    """Fassschleuder: alter Lastwagen mit einem grossen Holz-Katapult, das Benzinfaesser wirft"""
    S=wanne([(-16,3.2,4.4,2.6,2.6),(14,3.2,4.4,2.6,2.6)],'braun',platten=4)+wanne([(5.6,4.4,10.4,3.4,2.9),(9.4,4.4,10.2,3.4,2.8),(10.8,4.4,7.6,3.3,2.8)],'sand',oben='wellblech',platten=2.8,flicken=.25)+wanne([(10.6,3.6,7.4,2.8,2.4),(16.2,3.6,6.6,2.4,2.0)],'team',vorn='gitter',platten=3)
    R,K=raeder([(13.0,3.9),(13.0,-3.9),(-6.6,4.1),(-6.6,-4.1),(-12.4,4.1),(-12.4,-4.1)],2.3,1.7,('TIRE01','TIRE02','TIRE03','TIRE04','TIRE05','TIRE06')); S+=R
    S+=kiste((-5.4,0,5.2),(21.6,8.6,.8),'bohlen')+zacken(16.6,-2.6,2.6,3.6,5,1.8,.45)
    for v in(1,-1):
        S.append(viereck((10.75,v*.3,7.8),(10.75,v*2.6,7.8),(9.5,v*2.5,9.9),(9.5,v*.3,9.9),'glas',(1,0,.5),loecher=1)); S+=kiste((13,v*3.9,5.4),(5.4,2,.3),'braun'); S+=kiste((-5.4,v*4.35,6.6),(21.6,.3,1.9),'kistenholz' if v>0 else 'rostplatte'); S.append(scheibe((16.35,v*1.6,5.2),(1,0,0),.45,'leuchte',8))
    for i,(x,y) in enumerate(((2.8,2.4),(2.8,-2.4),(2.8,0),(.4,3.0),(.4,-3.0))): S+=fass((x,y,7.3),(0,0,1),1.1,3.2,('fassrot','fass')[i%2],10)
    T=turmplatte(-8,0,5.6,3.4,.5)
    for v in(1,-1):
        T+=kiste((-8,v*2.6,6.7),(12,1.0,1.1),'pfosten' if 0 else 'bohlen')+rohr((-11.6,v*2.6,7.0),(-6.6,v*2.6,14.6),.48,'pfosten',7)+rohr((-2.8,v*2.6,7.0),(-6.4,v*2.6,14.6),.48,'pfosten',7)+rohr((-10,v*2.6,9.6),(-4,v*2.6,9.6),.3,'pfosten',6)
        T+=[dreh((-8.6,v*3.0,8.4),(0,v,0),[(0,1.3),(.5,1.3)],'felge',12),scheibe((-8.6,v*3.55,8.4),(0,v,0),1.3,'rolle',12)]
    T+=rohr((-6.5,-3.1,14.2),(-6.5,3.1,14.2),.5,'stahl',8)+rohr((-8.6,-3,8.4),(-8.6,3,8.4),.5,'tuchstreif',8)+kiste((-6.4,0,15.0),(.7,5.6,.6),'team')
    A=rohr((-1.6,0,10.6),(-16.6,0,13.0),.55,'pfosten',8,r2=.4)+kiste((-1.6,0,9.0),(2.6,3.4,3.2),'rostplatte')+[dreh((-17.4,0,13.0),(0,0,1),[(0,.4),(.3,1.9),(1.1,2.1)],'stahl',12),dreh((-17.4,0,13.05),(0,0,1),[(0,.4),(.3,1.8),(1.1,2.0)],'dunkel',12,ref='innen')]+fass((-17.4,0,14.8),(0,1,0),1.15,3.0,'fassrot',12)
    for v in(1,-1): A+=rohr((-15.4,v*.4,12.8),(-8.6,v*1.4,8.6),.1,'pfosten',4,enden=False)
    T+=an(A,'BARREL01'); [setattr(s,'knochen','TURRET') for s in T if s.knochen=='CHASSIS']
    return S+T,dict(grund(),**K,TURRET=('CHASSIS',(-8,0,5.6)),BARREL01=('TURRET',(-6.5,0,11.4)),WEAPONA01=('TURRET',(-6.5,0,20)),SMOKE01=('CHASSIS',(13,0,8)),SMOKE02=('CHASSIS',(-12,0,7)))
def funker():
    """Funkfeuer: kurzer Kettenwagen mit hohem Gittermast, drehender Antenne und zwei Raketentrommeln"""
    S=wanne([(-10,2.2,6.0,4.0,4.0),(5.6,2.2,6.0,4.0,4.0),(9.6,3.2,4.2,3.6,3.4)],'sand',platten=3.4,flicken=.2)
    for v in(1,-1): S+=kette(v,(7.8,3.3,1.9),(-8.2,3.3,1.9),(-5.4,5.0,4,1.55),4.1,7.0,.65,deck=(-10,8.4,6.2,'team'))
    S+=wanne([(-9.6,6.0,9.6,3.8,3.4),(-3.6,6.0,9.6,3.8,3.4)],'graugruen',oben='wellblech',platten=2.6)+wanne([(3.0,6.0,8.4,2.4,2.0),(6.4,6.0,7.8,2.4,2.0)],'sand',platten=2.2)+dyn(5,3.3,6.8)+dyn(5,-3.3,6.8)
    B=lambda z:1.5-.055*(z-9.6)                     # Gittermast
    for i in range(5):
        z0,z1=9.6+2.5*i,12.1+2.5*i; a,b=B(z0),B(z1); E=((1,1),(1,-1),(-1,-1),(-1,1))
        for j in range(4): p,q=E[j],E[(j+1)%4]; f=lambda e,r,z:(-6.6+e[0]*r,e[1]*r,z); S+=rohr(f(p,a,z0),f(p,b,z1),.16,'stahl',4,enden=False)+rohr(f(p,a,z0),f(q,b,z1),.09,'lauf',4,enden=False)+rohr(f(p,b,z1),f(q,b,z1),.10,'stahl',4,enden=False)
    A=kiste((-6.6,0,22.6),(1.7,1.7,1.1),'motor')
    for i in range(3): z=23.6+1.0*i; A+=rohr((-6.6,-4.6+i*.9,z),(-6.6,4.6-i*.9,z),.13,'warn' if i%2 else 'stahl',5)
    A+=rohr((-6.6,0,23),(-6.6,0,28),.2,'stahl',6)+[dreh((-6.6,0,27.8),(0,0,1),[(0,.4),(.5,.4),(.8,.05)],'leuchte',8,farbe=(255,60,40))]+kiste((-5.0,0,24.6),(.35,3.4,2.4),'radarnetz')+kiste((-8.0,0,24.4),(1.3,2.0,1.3),'team'); an(A,'RADAR01')
    T=turmplatte(.2,0,6.0,2.4,1.0)+kiste((.2,0,8.4),(2.6,3.2,2.8),'sand'); M=[]
    for v in(1,-1):
        T+=rohr((-2.4,v*3.2,9.4),(4.0,v*3.2,10.2),1.75,'graugruen',12)+[scheibe((4.05,v*3.2,10.2),(1,0,.12),1.7,'dunkel',12),dreh((-.6,v*3.2,9.63),(1,0,.12),[(0,1.85),(1.2,1.85)],'team',12)]
        for i in range(6): q=math.radians(60*i); T+=raketen(3.2,v*3.2+1.05*math.cos(q),10.1+1.05*math.sin(q),1.7,.4,7)
        M.append((5.2,v*3.2,10.4))
    an(T,'TURRET')
    return S+A+T,dict(grund(),**spur(5.5,-9),RADAR01=('CHASSIS',(-6.6,0,22)),TURRET=('CHASSIS',(.2,0,6)),WEAPONA01=('TURRET',M[0]),WEAPONA02=('TURRET',M[1]),SMOKE01=('CHASSIS',(-7,0,10)),SMOKE02=('CHASSIS',(6,0,7)))
def weltende():
    """Weltuntergang: gewaltiger Traeger auf acht Laufwerken mit einer Riesenrakete auf dem Ruecken, Dornen und Moersertuermen"""
    S=wanne([(-29,5,11,7.6,7.6),(-26,3.6,12.4,8.4,8.0),(14,3.6,12.4,8.4,8.0),(20,4.4,10.4,8.4,8.0),(28,6.8,8.0,7.6,7.4)],'sand',oben='rostplatte',vorn='warn',platten=5.2,flicken=.2)
    for v in(1,-1):
        for x in(16.4,-1.2,-19.4): S+=kette(v,(x+6.2,3.7,2.7),(x-6.2,3.7,2.7),(x-2.6,x+2.6,2,2.5),8.7,14.4,.95,extra=[(x-1.4,8.2),(x+1.4,8.2)])
        S+=kiste((-1.6,v*11.6,10.4),(50,6.4,.6),'oliv',platten=5); S+=wanne([(-26,5.6,10.2,.35,.35),(23.4,5.6,10.2,.35,.35)],'rostplatte',cy=v*14.9,platten=5)
        for i in range(3): S+=kiste((-19.4+17.8*i,v*15.35,8.4),(9.6,.35,3.4),'team',platten=5)
        S+=[s for i in range(6) for s in [dreh((-22+9*i,v*15.4,6.0),(0,v,-.1),[(0,.7),(3.0,.04)],'zahn',6)]]
        for i in range(4): S+=fass((-23.6+3.0*i,v*11.4,12.6),(0,0,1),1.35,3.8,('fassrot','fass')[i%2],10)
        for i in range(3): S+=dyn(-8.6+3.2*i,v*11.4,11.2,2.8,4*i)+dyn(-7.4+3.2*i,v*11.4,12.0,2.8,-3)
        S+=auspuff(-27.6,v*5.8,12,8,(-.3,0,1),1.1)
    S+=zacken(28,-6.8,6.8,7.2,6,5.0,1.0)+wanne([(15,12.4,18.6,4.0,3.4),(20.6,11.6,18.2,4.0,3.4),(23.4,10.6,14.0,3.8,3.4)],'graugruen',oben='hell',platten=3.4,flicken=.2)
    for v in(1,-1): S.append(viereck((23.2,v*.3,14.3),(23.2,v*3.3,14.3),(20.8,v*3.2,17.8),(20.8,v*.3,17.8),'glas',(1,0,1),loecher=2))
    S+=kiste((18,0,19.0),(6.2,7.6,.7),'team')+mg(18.6,0,20.6,4.4)+antenne(15.6,-2.8,19.2,10)+saecke([(15,-3.4),(15,3.4)],19.3,1.2,1.1)
    for x in(-20,-9,3): S+=kiste((x,0,13.6),(2.4,8.6,2.6),'bohlen')+kiste((x,3.9,15.8),(2.4,1.0,2.4),'stahl')+kiste((x,-3.9,15.8),(2.4,1.0,2.4),'stahl')
    # Riesenrakete
    W=bombe((-31,0,19.2),(1,0,0),45,4.3)+[dreh((x,0,19.2),(1,0,0),[(0,4.55),(1.2,4.55)],st,18) for x,st in((-20.6,'stahl'),(-9.6,'warn'),(2.4,'stahl'))]+[dreh((-32.2,0,19.2),(1,0,0),[(0,2.6),(1.6,1.7),(3.4,1.7)],'duese',14),scheibe((-32.1,0,19.2),(-1,0,0),2.0,'schwarz',14)]; [setattr(s,'stil','warn') for s in W if s.stil=='team']; S+=an(W,'RAKETE01')
    O=[]
    for n,(x,v) in(('BARREL01',(9.6,1)),('BARREL02',(9.6,-1))):
        y=v*11.4; a=math.radians(36); d=c((math.cos(a),0,math.sin(a))); o=c((x,y,13.0)); O+=[dreh((x,y,10.6),(0,0,1),[(0,3.2),(1.0,3.2),(2.8,2.3),(3.4,.4)],'graugruen',12,platten=2.4)]+an([dreh(o,d,[(0,1.6),(1.8,1.6),(2.0,1.25),(6.2,1.25),(6.3,1.6),(7.2,1.6)],'lauf',12),scheibe(o+d*7.2,d,1.6,'stahl',12),scheibe(o+d*7.26,d,1.2,'schwarz',12)],n)
    m=c((9.6,11.4,13.0))+c((math.cos(math.radians(36)),0,math.sin(math.radians(36))))*8
    return S+O,dict(grund(),**spur(11.6,-26,1),RAKETE01=('CHASSIS',(-8,0,19.2)),WEAPONA01=('CHASSIS',(-8,0,24)),BARREL01=('CHASSIS',(9.6,11.4,13.)),BARREL02=('CHASSIS',(9.6,-11.4,13.)),MUZZLE01=('BARREL01',tuple(m)),MUZZLE02=('BARREL02',tuple(m*c((1,-1,1)))),SMOKE01=('CHASSIS',(-24,0,13)),SMOKE02=('CHASSIS',(18,3,18)),SMOKE03=('CHASSIS',(0,8,12)))
def rakete():
    """die Riesenrakete des Weltuntergangs im Flug"""
    W=bombe((-22.5,0,0),(1,0,0),45,4.3)+[dreh((x,0,0),(1,0,0),[(0,4.55),(1.2,4.55)],st,18) for x,st in((-12,'stahl'),(-1,'warn'),(11,'stahl'))]+[dreh((-23.7,0,0),(1,0,0),[(0,2.6),(1.6,1.7),(3.4,1.7)],'duese',14)]; [setattr(s,'stil','warn') for s in W if s.stil=='team']; return W,dict(CHASSIS=(None,(0,0,0)))
#        Bauart, Fassung (Farben), Modellname, Bildgroesse
ALLE={'fuchs':(fuchs,'','JGKFUCHS',1024),'amboss':(amboss,'','JGKAMBO',1024),'donner':(donner,'','JGKDONN',1024),'horcher':(horcher,'','JGKHORCH',1024),'koloss':(koloss,'','JGKKOLO',2048),
 'speier':(speier,'gift','JGKSPEI',1024),'kroete':(kroete,'gift','JGKKROET',1024),'gaswerfer':(gaswerfer,'gift','JGKGASW',1024),'schnueffler':(schnueffler,'gift','JGKSCHN',1024),'seuche':(seuche,'gift','JGKSEUCH',2048),
 'viper':(viper,'tarn','JGKVIPER',1024),'gecko':(gecko,'tarn','JGKGECKO',512),'nachtwerfer':(nachtwerfer,'tarn','JGKNACHT',1024),'schleier':(schleier,'tarn','JGKSCHL',1024),'basilisk':(basilisk,'tarn','JGKBASI',2048),
 'rollbombe':(rollbombe,'bombe','JGKROLL',512),'brecher':(brecher,'bombe','JGKBRECH',1024),'schleuder':(schleuder,'bombe','JGKSCHLE',1024),'funker':(funker,'bombe','JGKFUNK',1024),'weltende':(weltende,'bombe','JGKWELT',2048),'rakete':(rakete,'bombe','JGKRAKET',512)}
def kettenbild(H=128,B=256):
    """eine kachelbare Kette: Laufrichtung = waagerecht, vier Glieder"""
    g=B//4; yy,xx=np.mgrid[:H,:B]; u=(xx%g)/g; v=np.abs(yy/(H-1)-.5)*2; r=np.random.default_rng(3); n=rauschen(r,H,B,24,3)[...,None]; n=(n+n[:,::-1])/2; I=np.where(((u>.10)&(u<.80))[...,None],c((112,100,80)),c((24,21,18)))*1.
    I=np.where(((u>.34)&(u<.56)&(v<.92))[...,None],c((156,142,114)),I); I=np.where(((u>.12)&(u<.80)&(np.abs(v-.52)<.045))[...,None],c((40,35,28)),I); I=np.where(((v<.10)&(u>.2)&(u<.7))[...,None],c((52,45,36)),I); I=np.where((np.abs(u-.33)<.025)[...,None],I*.45,I); return np.clip(I*(.55+.75*n),0,255).astype(np.uint8)
def fertig(name,schaden=0,G=None):
    """-> normale Stuecke, Spielerfarbe, Ketten, Bild, Farbbild, Knochen"""
    import variante; b,f,_,g=ALLE[name]; G=G or g; alt=dict(form.FARBE); seed=sum(map(ord,name))
    try:
        form.FARBE.update(variante.PAL.get(f,{})); S,K=b(); T=variante.TAUSCH.get(f,{})
        if f=='tarn': T={k:v for k,v in T.items() if k!='wellblech'}
        for s in S: s.stil=T.get(s.stil,s.stil)
        ke=[s for s in S if s.stil=='kette']; te=[s for s in S if s.stil=='team']; a=[s for s in S if s.stil not in('kette','team')]
        for s in ke: s.T=np.stack([np.broadcast_to(-s.weg/(3.2 if name not in('koloss','seuche','basilisk','weltende') else 4.6),(2,len(s.weg))),np.broadcast_to(c([[0.],[1.]]),(2,len(s.weg)))],2)
        A,_=atlas(a,G,seed,schaden); B=atlas(te,G//2,seed+1,schaden)[0] if te else np.zeros((8,8,3),np.uint8); return a,te,ke,A,B,K
    finally: form.FARBE.clear(); form.FARBE.update(alt)
def netze(X,farbe=(.95,.85,.05)):
    a,te,ke,A,B,K=X; V,N,T,F=netz(ke) if ke else (np.zeros((0,3)),)*3+([],); q=[(*netz(a),A,(1,1,1)),(*netz(te),B,farbe)]
    if ke: q.append((V,N,T,F,kettenbild(256,256),(1,1,1)))
    return q
