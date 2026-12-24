"""Fahrzeuge der Fassungen Infanterie- und Atom-General. Jedes hat eigene Wanne, eigenes Fahrwerk, eigenen Umriss:
  I  Stier 8x8 (ZBL-08) - Salamander Type 59 mit Trommeln - Hagel Halbkette mit langer Motorhaube (Jiefang) - Trommler Kasten-Raupe (YW531) mit
     Riesentrommel - Eiserner Marsch rollende Mauer mit umlaufenden Rautenketten
  N  Funke Luftkissenboot (Type 724) - Isotop flacher Keil mit Dreiecksketten und freistehender Kanone - Halbwert 6x6 (PCL-181) -
     Geiger Sattelzug mit Tieflader - Supernova Traeger mit zehn Raedern (DF-41)"""
from panzer_a import *
def stier():
    """Truppenpanzer ZBL-08: acht Raeder, Bootsbug mit Wellenbrecher, Turm mit 30-mm-Kanone und Panzerabwehrraketen"""
    K=kn(TURRET=('CHASSIS',(-1.0,0,8.7)),BARREL01=('TURRET',(1.8,0,10.0)),MUZZLE01=('BARREL01',(12.6,0,10.2)),SMOKE01=('CHASSIS',(5,-2,9)),SMOKE02=('CHASSIS',(-9,3,9)),IRFX01=('CHASSIS',(-6,0,11)),EXITSTART01=('CHASSIS',(-15,0,3)),EXITEND01=('CHASSIS',(-28,0,0))); S=raeder(K,(10.6,4.4,-4.4,-10.4),5.0,2.35,1.9)
    S+=wanne([(-15.6,3.4,8.2,4.0,4.0),(-14.8,2.2,8.6,4.0,4.0),(9.0,2.2,8.4,4.0,4.0),(16.4,4.6,5.2,3.8,3.8)],'oliv')+wanne([(-15.8,5.0,8.3,5.9,4.9),(-15.0,4.9,8.8,5.9,4.8),(6.0,4.9,8.6,5.9,4.8),(16.8,4.9,5.6,5.5,5.2)],'sand',hinten='graugruen')
    for v in(1,-1):
        for x in(10.6,4.4,-4.4,-10.4): S+=kotfluegel(x,v,3.8,6.0,2.35,2.8,'oliv',a0=25,a1=155)
        S+=tm(-14.6,2.0,v*5.93,5.15,6.6,v,v*5.52)+scharten((-12.2,-7.6),v*5.18,7.6,v,1.0,.42)+turmnr((4.0,v*5.40,7.0),(0,v,.28),(0,0,1),1.5,'811')+schein(14.4,v*4.4,6.7,.45)+quader(-13.8,-10.0,v*3.0,v*4.8,8.8,9.9,'tarnnetz')+[dreh((-16.6,v*4.4,4.0),(1,0,0),[(0,.9),(1.2,.9),(1.2,.1)],'stahl',12)]
    S+=V4((13.4,-5.0,6.6),(13.4,5.0,6.6),(11.6,5.0,8.0),(11.6,-5.0,8.0),st='hell',aus=(1,0,.6))+V4((13.3,-5.0,6.6),(13.3,5.0,6.6),(11.5,5.0,8.0),(11.5,-5.0,8.0),st='oliv',aus=(-1,0,-.6))+bayi((12.6,0,7.35),(.62,0,.78),(-.78,0,.62),1.8)+luke(6.6,2.6,8.5,.9)+V4((3.4,-4.6,8.72),(6.0,-4.6,8.66),(6.0,-1.2,8.66),(3.4,-1.2,8.72),st='kuehler',aus=(0,0,1))+quader(-16.2,-15.6,-2.6,2.6,3.8,7.8,'hell')+fahne(-14.6,-3.8,8.8,8,4.4,2.6)+antenne(-14.6,3.8,8.8,8)
    T=turmkranz(-1.0,0,8.5,3.1,.4)+wanne([(-4.4,8.9,10.9,2.4,2.0),(-3.2,8.9,11.4,3.0,2.1),(1.0,8.9,11.4,2.9,2.0),(2.8,9.0,10.6,2.0,1.4)],'hell')+luke(-1.8,.9,11.4,.8)+visier(.2,-1.0,11.3,.85)
    for v in(1,-1): W=rohr((-3.6,v*3.6,11.0),(2.6,v*3.6,11.0),.42,'oliv',10)+[scheibe((2.65,v*3.6,11.0),(1,0,0),.34,'rot',10)]; T+=kipp(W,(-1,v*3.6,11),8)+quader(-1.6,-.6,v*2.4,v*3.4,10.4,10.9,'stahl')+nebel(1.4,v*2.5,10.0,v,3)+tm(-3.0,.6,v*2.98,9.3,10.6,v,v*2.45)
    return S+an(T,'TURRET')+[dreh((1.8,0,10.0),(1,0,.018),[(0,.62),(1.6,.5),(1.7,.30),(4.6,.27),(9.8,.22),(9.9,.36),(10.8,.36)],'lauf',10,knochen='BARREL01'),scheibe((12.62,0,10.2),(1,0,.018),.26,'schwarz',8,knochen='BARREL01')],K
def salamander():
    """Flammpanzer auf dem alten Type 59: runder Gussturm, dickes Flammrohr, zwei stehende Brennstofftrommeln am Heck"""
    K=kn(TURRET=('CHASSIS',(1.4,0,6.5)),SMOKE01=('CHASSIS',(-11,0,8)),SMOKE02=('CHASSIS',(3,3,7)))
    S=mbt(K,-13.4,14.2,7.4,2.7,2.05,5,6.4,era='',stuetz=0,log=False)
    for v in(1,-1):
        S+=V4((-12.2,v*7.46,4.75),(6.4,v*7.46,4.75),(6.4,v*7.30,6.3),(-12.2,v*7.30,6.3),st='team',aus=(0,v,.1))+quader(-5.4,-1.4,v*5.2,v*7.1,6.4,7.4,'munition')+quader(-.4,5.4,v*5.4,v*7.1,6.4,7.2,'graugruen')
        # Trommeln: gross, liegend quer ueber dem Heck
        S+=[dreh((-10.6,v*3.6,9.1),(0,v,0),[(-3.3,.05),(-3.28,2.4),(-2.9,2.7),(2.9,2.7),(3.28,2.4),(3.3,.05)],'rot',20)]+[dreh((-10.6,v*(3.6+q),9.1),(0,v,0),[(0,2.72),(.02,2.86),(.4,2.86),(.42,2.72)],'gold',20) for q in(-2.2,1.8)]+bogenrohr([(-8.4,v*1.6,10.4),(-6.4,v*2.0,9.4),(-4.6,v*2.4,7.4),(-2.6,v*2.2,7.4)],.32,'stahl')+quader(-12.4,-8.8,v*.6,v*1.2,6.4,8.0,'stahl')
    S+=bayi((10.6,0,5.72),(.45,0,1),(1,0,0),2.6)+losung((-13.36,0,9.1),(-1,0,0),(0,0,1),7.6,1.8,'mauer')
    T=turmkranz(1.4,0,6.4,4.4,.4)+haube((.8,0,6.8),5.4,4.9,3.6,'sand',.7)
    for v in(1,-1): T+=bayi((.4,v*4.55,8.7),(0,v,.5),(0,0,1),1.8)+turmnr((-2.6,v*3.75,8.7),(-.5,v*.8,.45),(0,0,1),1.2,'59')
    T+=luke(-.4,1.7,10.1,1.15)+luke(-.2,-1.6,10.1,1.0)+mg(1.2,1.7,11.6,3.0)+schein(5.0,-2.4,9.6,.62)+antenne(-3.0,-1.8,9.4,8)
    T+=[Stueck([ring(x,0,8.4,w,w*.75,w*.7,2.4,14) for x,w in((4.2,2.6),(6.0,2.3),(7.0,1.4))],'graugruen','aussen',zu=True),dreh((6.2,0,8.4),(1,0,.03),[(0,.95),(3.4,.90),(3.5,.62),(8.4,.58),(8.5,1.0),(9.6,1.35),(10.8,1.05)],'anlauf',14),scheibe((16.95,0,8.73),(1,0,.03),1.02,'glut',14)]+rohr((8.2,.9,7.7),(15.2,.7,7.7),.16,'gold',6)+rohr((15.2,.7,7.7),(16.6,.5,7.9),.12,'leuchte',6,farbe=(255,150,50))
    for q in(3.2,6.4,8.2): T.append(dreh((6.2+q,0,8.4+.03*q),(1,0,.03),[(0,.6),(.02,1.0),(.3,1.0),(.32,.6)],'rot',14))
    K['MUZZLE01']=('TURRET',(17.2,0,8.7)); return S+an(T,'TURRET'),K
def hagel():
    """Halbkettenwerfer: Jiefang-Lastwagen mit langer runder Haube, hinten Ketten, vierzig Rohre in vier Reihen"""
    K=kn(TURRET=('CHASSIS',(-6.6,0,7.0)),SMOKE01=('CHASSIS',(11,0,7)),SMOKE02=('CHASSIS',(-11,3,8))); S=raeder(K,(12.4,),4.3,2.2,1.5)+laufwerk(K,-1.6,-13.6,4.6,2.6,1.4,4,z1=2.8,z0=2.8)
    S+=quader(-14.6,14.4,-1.9,1.9,2.6,4.0,'dunkel')+wanne([(7.4,4.0,8.0,2.9,2.3),(9.0,4.0,7.9,2.7,2.1),(15.0,4.0,7.0,2.0,1.5),(15.6,4.2,6.6,1.9,1.4)],'sand',vorn='kuehler')+wanne([(1.6,3.8,10.4,4.5,4.1),(6.6,3.8,10.4,4.5,4.1),(7.6,3.8,7.9,4.5,4.3)],'sand')+quader(1.2,7.0,-4.4,4.4,10.4,10.7,'oliv')
    S+=V4((6.75,.2,10.2),(7.6,.2,8.05),(7.6,4.0,8.05),(6.75,3.8,10.2),st='glas',aus=(1,0,.3),dichte=1.5)+V4((6.75,-3.8,10.2),(7.6,-4.0,8.05),(7.6,-.2,8.05),(6.75,-.2,10.2),st='glas',aus=(1,0,.3),dichte=1.5)
    for v in(1,-1):
        S+=kotfluegel(12.4,v,2.0,5.2,2.2,2.8,'oliv',a0=0,a1=165)+quader(2.0,9.8,v*3.6,v*5.2,3.2,3.6,'oliv')+[dreh((14.6,v*3.3,6.3),(1,0,0),[(-1.0,.3),(-.4,.62),(.3,.70)],'sand',12),scheibe((14.92,v*3.3,6.3),(1,0,0),.62,'leuchte',12,farbe=(255,240,205))]+V4((2.8,v*4.45,7.8),(6.2,v*4.45,7.8),(6.2,v*4.18,9.9),(2.8,v*4.18,9.9),st='glas',aus=(0,v,.1),dichte=1.3)+tm(1.8,6.6,v*4.55,4.6,6.8,v)+V4((9.6,v*2.62,5.2),(13.4,v*2.24,5.2),(13.4,v*2.0,6.4),(9.6,v*2.4,6.6),st='kuehler',aus=(0,v,.2))+quader(-14.8,.8,v*2.4,v*6.0,5.4,5.9,'holzrot')+tm(-14.6,.6,v*6.03,5.4,5.9,v)+fahne(.6,v*5.2,5.9,9.4,3.6,2.2)+quader(-1.6,.8,v*3.0,v*5.8,5.9,7.4,'munition')
    S+=quader(15.6,16.4,-4.4,4.4,3.2,4.2,'graugruen')+[scheibe((15.72,0,6.1),(1,0,0),.8,'sternrot',16,dichte=1.6)]+bayi((4.0,0,10.76),(0,0,1),(1,0,0),2.8)+mg(6.2,3.0,12.0,2.6)[:0]+antenne(1.6,-4.0,10.6,8)+turmnr((-15.06,0,4.9),(-1,0,0),(0,0,1),1.2,'89')+quader(-15.0,-14.6,-5.6,5.6,4.2,5.6,'sand')
    T=turmkranz(-6.6,0,5.9,3.8,.7)+quader(-11.6,-3.0,-3.4,3.4,6.6,7.6,'graugruen'); o=(-11.0,0,8.4); g=34; W=[]
    for i in range(10):
        for j in range(4): y,z=(i-4.5)*1.12,8.8+j*1.12; W+=[dreh((-14.0,y,z),(1,0,0),[(0,.52),(13.4,.52)],'oliv' if (i//2+j)%2 else 'sand',7,dichte=.42,tarn=0,niet=0),scheibe((-.58,y,z),(1,0,0),.52,'dunkel',7,dichte=.7),dreh((-.8,y,z),(1,0,0),[(0,.36),(.35,.30),(.9,.03)],'rot',7),scheibe((-14.02,y,z),(-1,0,0),.50,'schwarz',6,dichte=.5)]
    for x in(-13.0,-7.4,-1.8): W+=quader(x-.35,x+.35,-5.8,5.8,12.75,13.15,'hell')+quader(x-.35,x+.35,-5.8,5.8,7.85,8.25,'hell')+quader(x-.35,x+.35,5.65,6.0,7.85,13.15,'hell')+quader(x-.35,x+.35,-6.0,-5.65,7.85,13.15,'hell')
    for v in(1,-1): W+=tm(-12.4,-8.0,v*5.72,8.8,12.2,v)+bayi((-4.6,v*5.72,10.5),(0,v,0),(0,0,1),2.7); T+=rohr((-4.0,v*2.2,7.6),(-3.6,v*2.2,12.4),.36,'stahl',8)
    T+=kipp(W,o,g)
    for n in range(8): K[f'WEAPONA{n+1:02}']=('TURRET',neige((.4,(n*3%10-4.5)*1.12,8.8+(n%4)*1.12),o,g),g)
    return S+an(T,'TURRET'),K
def trommler():
    """Kasten-Raupe YW531 mit riesiger Kriegstrommel unter einem kleinen Dach, Lautsprecherbuendel, Losungen, Radarbalken"""
    K=kn(RADAR01=('CHASSIS',(6.4,0,11.4)),SMOKE01=('CHASSIS',(6,-3,8)),SMOKE02=('CHASSIS',(-9,3,8)),PULS01=('CHASSIS',(-4.4,0,20)),IRFX01=('CHASSIS',(6.4,0,13))); b=6.2
    S=laufwerk(K,9.4,-10.6,b-1.3,2.5,1.9,4,z1=3.0,z0=3.3,re=1.6)+wanne([(-12.4,2.4,7.2,3.5,3.5),(-11.8,1.6,7.4,3.5,3.5),(8.8,1.6,7.4,3.5,3.5),(12.6,4.4,5.4,3.5,3.5)],'oliv')+wanne([(-12.8,4.6,7.8,b,b-.7),(6.6,4.6,7.8,b,b-.7),(12.8,4.6,5.4,b-.1,b-.4)],'sand',hinten='graugruen')
    S+=V4((7.4,-4.6,7.58),(12.0,-5.0,5.84),(12.0,5.0,5.84),(7.4,4.6,7.58),st='graugruen',aus=(.36,0,1))+bayi((9.8,0,6.76),(.36,0,.93),(1,0,-.38),2.8)+luke(5.0,3.6,7.8,.95)+luke(5.0,-3.6,7.8,.95)+quader(-13.4,-12.8,-2.6,2.6,3.2,7.0,'hell')
    for v in(1,-1):
        S+=losung((-3.2,v*6.02,6.2),(0,v,.22),(0,0,1),17.0,2.2,'dienst',dichte=1.4)+schein(11.6,v*4.8,6.5,.48)+tm(-12.6,6.4,v*6.24,4.62,5.0,v)+td(1.0,3.6,v*2.2,v*5.2,7.86)
        for x in(-11.4,2.4):
            S+=rohr((x,v*4.4,7.8),(x,v*4.4,19.6),.34,'lack',8)
        for z in(11.0,14.0): S+=lautsprecher((-13.2,v*4.6,z),(-1,v*.35,.05),1.6)+lautsprecher((4.0,v*4.8,z),(1,v*.35,.05),1.6)
        S+=laterne(-11.4,v*6.4,17.2,.9)+laterne(2.4,v*6.4,17.2,.9)+rohr((-11.4,v*4.4,18.6),(-11.4,v*6.6,18.6),.12,'gold',4)+rohr((2.4,v*4.4,18.6),(2.4,v*6.6,18.6),.12,'gold',4)
    # Trommel quer zur Fahrt: Felle nach beiden Seiten
    tr=[dreh((-4.5,-4.0,13.2),(0,1,0),[(0,4.6),(.5,4.95),(4.0,5.4),(7.5,4.95),(8.0,4.6)],'lack',28,platten=5),scheibe((-4.5,4.0,13.2),(0,1,0),4.6,'trommelfell',28,dichte=1.5),scheibe((-4.5,-4.0,13.2),(0,-1,0),4.6,'trommelfell',28,dichte=1.5)]+[dreh((-4.5,y,13.2),(0,1,0),[(0,4.6),(.02,5.15),(.5,5.15),(.52,4.7)],'gold',28) for y in(-3.9,3.4)]
    S+=tr+quader(-9.4,.4,-3.4,3.4,7.8,8.9,'lack')+pagode(-4.5,0,19.4,18.4,12.6,4.4)+quader(-11.8,2.8,-4.8,4.8,19.0,19.5,'gold')
    R=[dreh((6.4,0,9.4),(0,0,1),[(0,1.0),(1.6,.9),(2.2,.5)],'graugruen',12),Stueck([[(6.0+1.0*math.cos(q),y,12.8+1.3*math.sin(q)) for q in np.radians(np.linspace(-75,75,7))] for y in(-3.8,0,3.8)],'antennenfeld',('dir',-1,0,0),dichte=1.2),Stueck([[(6.0+1.15*math.cos(q),y,12.8+1.4*math.sin(q)) for q in np.radians(np.linspace(-75,75,7))] for y in(-3.8,0,3.8)],'sand',('dir',1,0,0))]
    return S+an(R,'RADAR01')+rohr((6.4,0,7.4),(6.4,0,9.6),.6,'stahl',8)+antenne(5.6,-4.8,7.8,8)+fahne(-12.2,0,7.8,17,6,3.6),K
def marsch():
    """Eiserner Marsch: ein Stueck Grosse Mauer zwischen hohen Rautenketten: Zinnen, Scharten, Wachturm, Erkertuerme an den Seiten"""
    K=kn(SMOKE01=('CHASSIS',(-20,0,17)),SMOKE02=('CHASSIS',(6,6,18)),SMOKE03=('CHASSIS',(-6,-6,19)),EXITSTART01=('CHASSIS',(-26,0,4)),EXITEND01=('CHASSIS',(-42,0,0)),IRFX01=('CHASSIS',(-14,0,33)))
    lauf=[(24.0,10.2,3.4)]+[(x,2.2,2.2) for x in np.linspace(11,-18,8)]+[(-24.0,5.6,3.4)]; S=raupen(K,[(24.0,10.2,3.4),(11.0,2.2,2.2),(-18.0,2.2,2.2),(-24.0,5.6,3.4),(-15.0,12.0,2.2)],lauf,11.6,5.0)
    for v in(1,-1):       # Panzerplatte in der Raute
        S+=prisma([(-22.0,6.0),(-16.0,4.8),(10.6,4.8),(22.0,10.2),(-14.4,12.4)],v*13.9,v*14.5,'sand')+V4((-15.0,v*14.56,7.6),(6.4,v*14.56,7.6),(11.0,v*14.56,9.8),(-15.0,v*14.56,11.2),st='team',aus=(0,v,0))
        S+=bayi((15.6,v*14.56,9.6),(0,v,0),(0,0,1),2.4)
    S+=wanne([(-27.0,4.0,16.6,8.8,8.6),(-25.0,2.6,17.0,8.8,8.6),(12.0,2.6,17.0,8.8,8.6),(20.0,4.6,15.6,8.8,8.4)],'beton',oben='betond')+wanne([(19.4,5.4,14.6,8.6,8.2),(24.6,6.6,9.0,8.4,8.0)],'graugruen')+V4((20.2,-7.6,14.1),(24.2,-7.6,9.6),(24.2,7.6,9.6),(20.2,7.6,14.1),st='era',aus=(1,0,.9),kachel=(1.9,1.5))
    zinne=lambda a,b,y0,y1,z:quader(a,b,y0,y1,z,z+1.9,'beton')
    for v in(1,-1):
        S+=[t for x in np.arange(-26.6,18.0,4.1) for t in zinne(x,x+2.4,v*7.7,v*8.6,16.9)]+losung((-2.6,v*8.74,14.8),(0,v,.02),(0,0,1),19.0,2.6,'mauer',dichte=1.3)+auspuff(-27.4,v*6.6,14.0,5.0,.8,(-.4,0,1))+schein(23.6,v*5.8,10.6,.7)+scharten((9.6,13.6),v*8.75,14.8,v,2.0,.7)+scharten((-23.6,-19.4),v*8.70,14.8,v,2.0,.7)
        # Erkertuerme seitlich ueber der Kette (runder Guss wie beim Type 59)
        o=(8.0,v*12.6,15.8); kb='BARREL01' if v>0 else 'BARREL02'; S+=quader(2.4,12.4,v*8.0,v*14.6,12.6,13.6,'graugruen')+haube((7.0,v*11.8,13.6),4.9,4.2,4.0,'sand',.7,20)+luke(6.0,v*11.8,17.3,1.1)+turmnr((5.2,v*15.55,15.0),(0,v,.35),(0,0,1),1.5,'27'); K[kb]=('CHASSIS',(10.0,v*11.8,15.2)); K[kb.replace('BARREL','MUZZLE')]=(kb,(27.6,v*11.8,16.0)); S+=rohr125((10.4,v*11.8,15.2),(27.6,v*11.8,16.0),.62,kb,.80)
    S+=[t for y in np.arange(-8.6,7.0,3.9) for t in quader(18.6,19.5,y,y+2.3,15.6,17.6,'beton')+quader(-27.0,-26.1,y,y+2.3,16.8,18.7,'beton')]+losung((22.3,0,11.9),(1,0,.9),(0,0,1),9.0,2.2,'sieg')
    # Wachturm der Grossen Mauer mit gruenem Dach
    S+=wanne([(-21.0,17.0,25.4,6.6,5.8),(-7.0,17.0,25.4,6.6,5.8)],'beton',oben='betond')+quader(-21.2,-6.8,-6.3,6.3,25.2,26.0,'putzc')
    for v in(1,-1):
        S+=scharten((-17.8,-14.0,-10.2),v*6.25,21.8,v,1.7,1.5)+[t for x in np.arange(-21.0,-8.0,2.9) for t in zinne(x,x+1.7,v*5.4,v*6.2,26.0)]+[t for x in(-20.6,-7.4) for t in laterne(x,v*8.0,24.0,.9)+rohr((x,v*5.8,25.6),(x,v*8.0,25.6),.12,'stahl',4)]
        for x in(-18.4,-9.6): S+=rohr((x,v*3.8,26.0),(x,v*3.8,30.4),.34,'rot',8)
    S+=[scheibe((-6.6,0,21.4),(1,0,.09),2.3,'sternrot',22,dichte=1.5)]+wanne([(-18.0,26.0,30.2,3.4,3.4),(-10.0,26.0,30.2,3.4,3.4)],'holzrot')+V4((-9.94,-2.6,27.0),(-9.94,2.6,27.0),(-9.94,2.6,29.4),(-9.94,-2.6,29.4),st='fenster',aus=(1,0,0),n=3)+pagode(-14,0,30.2,15.0,12.4,4.8)+mg(1.6,4.6,18.4,4)+mg(1.6,-4.6,18.4,4)+saecke_([(4.0,-6.4),(4.0,6.4)],17.0,1.4,1.2)+lautsprecher((-5.8,3.4,26.6),(1,.3,.05),1.6)+lautsprecher((-5.8,-3.4,26.6),(1,-.3,.05),1.6)+quader(-28.0,-27.0,-4.6,4.6,3.8,11.4,'tor')+fahne(-25.0,0,17.0,15,7,4)
    K['MUZZLE03']=('CHASSIS',(6.4,0,18.6)); return S,K
# ================================================================ Atom-General: Weiss, Strahlenzeichen, blaues Uran
def funke():
    """Luftkissenboot nach Art des Type 724: runde Schuerze, zwei Mantelschrauben hinten, Kanzel, Ringstrahler vorn"""
    K=kn(TURRET=('CHASSIS',(5.4,0,5.4)),SMOKE01=('CHASSIS',(-7,0,8)),SMOKE02=('CHASSIS',(3,0,6)),WAKE01=('CHASSIS',(-12,0,.3)))
    def oval(l,b,z,n=32): return [(l*np.sign(math.cos(a))*abs(math.cos(a))**.6,b*np.sign(math.sin(a))*abs(math.sin(a))**.6,z) for a in np.linspace(0,2*math.pi,n+1)]
    S=[Stueck([oval(*q) for q in((10.6,5.4,.15),(12.2,6.8,1.2),(12.6,7.2,2.4),(12.0,6.6,3.6))],'schwarz',(0,0,2),zu=True),Stueck([oval(*q) for q in((12.05,6.65,3.5),(12.2,6.8,4.0),(11.4,6.1,4.6),(.05,.05,4.7))],'sand',(0,0,2),zu=True)]
    for a in np.linspace(0,2*math.pi,22,endpoint=False): x,y=12.5*np.sign(math.cos(a))*abs(math.cos(a))**.6,7.1*np.sign(math.sin(a))*abs(math.sin(a))**.6; S+=rohr((x*.86,y*.80,.5),(x*.985,y*.97,2.9),.30,'dunkel',5,enden=False)
    S+=wanne([(-5.4,4.4,7.0,3.0,2.4),(.4,4.4,8.4,3.0,2.2),(2.0,4.4,8.2,2.9,2.1),(4.2,4.4,5.4,2.7,2.4)],'hell',hinten='motor')+V4((2.15,-1.95,8.0),(4.0,-2.3,5.7),(4.0,2.3,5.7),(2.15,1.95,8.0),st='glas',aus=(1,0,.8),laengs=(.5,),dichte=1.5)
    for v in(1,-1):
        S+=V4((-.8,v*2.92,5.8),(1.9,v*2.90,5.8),(1.7,v*2.35,7.9),(-.8,v*2.35,7.9),st='glas',aus=(0,v,.2),dichte=1.4)+[dreh((-10.4,v*3.2,8.4),(1,0,0),[(0,3.0),(.2,3.3),(2.0,3.4),(2.4,3.1),(2.2,2.9),(.2,2.75)],'graugruen',24,ref='aussen'),dreh((-10.2,v*3.2,8.4),(1,0,0),[(0,2.9),(2.2,2.9)],'dunkel',24,ref='innen'),dreh((-9.8,v*3.2,8.4),(1,0,0),[(0,.05),(.3,.7),(1.8,.7),(2.4,.05)],'rot',12)]
        for a in range(0,360,60): q=math.radians(a+14); e=c((0,math.cos(q),math.sin(q))); f=c((.35,-math.sin(q)*.4,math.cos(q)*.4)); o=c((-9.0,v*3.2,8.4)); S+=V4(tuple(o+e*.6-f),tuple(o+e*2.8-f*.8),tuple(o+e*2.8+f*.8),tuple(o+e*.6+f),st='stahl',aus=(-1,0,0),dichte=.8)+V4(tuple(o+e*.6-f),tuple(o+e*2.8-f*.8),tuple(o+e*2.8+f*.8),tuple(o+e*.6+f),st='stahl',aus=(1,0,0),dichte=.8)
        S+=quader(-11.6,-10.5,v*3.2-.1,v*3.2+.1,5.4,11.4,'rot')+quader(-10.2,-8.4,v*2.0,v*4.4,4.6,5.6,'graugruen')+leucht((-4.0,v*4.6,4.5),4.2,1.05)+leucht((-1.4,v*4.6,4.5),4.2,1.05)+tm(-7.6,6.4,v*6.72,3.55,4.0,v)+td(1.4,6.4,v*3.2,v*5.6,4.70)+schein(8.6,v*3.4,5.2,.45)+turmnr((-3.6,v*2.88,6.0),(0,v,.2),(0,0,1),1.0,'235')
    S+=bayi((9.6,0,4.74),(0,0,1),(1,0,0),2.3)+warnzeichen((-2.4,0,7.86),(-.2,0,1),1.3)+antenne(-3.4,0,7.6,8)+[dreh((-1.0,0,8.2),(0,0,1),[(0,.5),(.6,.5),(1.0,.1)],'keramik',12)]
    T=[dreh((5.4,0,4.6),(0,0,1),[(0,1.7),(.6,1.7),(1.0,1.1),(1.6,1.0)],'graugruen',14)]+wanne([(3.6,6.0,7.4,.8,.7),(7.0,6.0,7.8,1.1,.8),(7.8,6.2,7.4,.8,.6)],'hell')+rohr((7.6,0,6.9),(13.2,0,6.9),.34,'uran',10)+[dreh((x,0,6.9),(1,0,0),[(0,.40),(.02,1.45-.2*i),(.42,1.45-.2*i),(.44,.40)],'braun' if i%2 else 'stahl',16) for i,x in enumerate((8.4,9.8,11.2,12.6))]+[dreh((13.0,0,6.9),(1,0,0),[(0,.4),(.4,.7),(.9,.5),(1.3,.05)],'uran',12)]
    K['WEAPONA01']=('TURRET',(14.4,0,6.9)); return S+an(T,'TURRET'),K
def isotop():
    """Nuklearpanzer: flacher Keil auf hohen Dreiecksketten, kein Turm, sondern freistehende Spulenkanone auf einer Saeule, Reaktortonne am Heck"""
    K=kn(TURRET=('CHASSIS',(-3.0,0,8.2)),BARREL01=('TURRET',(-1.0,0,12.2)),MUZZLE01=('BARREL01',(21.4,0,12.8)),SMOKE01=('CHASSIS',(-13,0,10)),SMOKE02=('CHASSIS',(3,5,7))); b=9.4
    lauf=[(12.6,2.3,1.9)]+[(x,1.5,1.5) for x in(7.6,3.6,-.4,-4.4,-8.4)]+[(-13.0,2.3,1.9),(-8.6,7.2,1.9)]; S=raupen(K,[(12.6,2.3,1.9),(7.6,1.5,1.5),(-8.4,1.5,1.5),(-13.0,2.3,1.9),(-8.6,7.2,1.9)],lauf,b-1.7,3.4)
    S+=wanne([(-15.4,2.6,8.4,5.8,5.4),(-14.4,1.4,8.8,5.8,5.2),(-6.0,1.4,8.6,5.8,5.0),(17.4,2.4,3.0,5.8,5.6)],'hell',hinten='graugruen')
    g=lambda x:8.6-(x+6.0)*5.6/23.4
    for v in(1,-1):
        S+=V4((-4.6,v*b,7.4),(13.4,v*b,3.9),(13.4,v*5.6,4.2),(-4.6,v*5.1,g(-4.6)),st='sand',aus=(.2,v*.1,1))+V4((-4.6,v*b,7.4),(13.4,v*b,3.9),(13.0,v*(b+.02),3.2),(-4.6,v*(b+.02),5.6),st='team',aus=(0,v,0))+V4((-3.4,v*8.6,7.32),(.6,v*8.6,6.55),(.6,v*6.2,6.95),(-3.4,v*6.0,7.86),st='uran',aus=(.2,0,1),dichte=.8)[:0]+warnzeichen((-9.4,v*(b+.04),4.6),(0,v,0),1.1)+schein(15.0,v*4.4,4.3,.42)+turmnr((3.4,v*7.5,6.06),(.2,0,1),(1,0,0),1.7,'100')
        for x in(1.0,4.2,7.4): S+=quader(x,x+.7,v*2.4,v*4.8,g(x)-.3,g(x)+.42,'uran')
    S+=bayi((11.2,0,g(11.2)+.1),(.24,0,1),(1,0,0),2.7)+luke(5.4,0,g(5.4)-.1,.95)+visier(1.6,0,g(1.6)-.1,.8)
    # Reaktortonne quer am Heck
    S+=[dreh((-12.8,-6.4,10.6),(0,1,0),[(0,.05),(.1,1.9),(.8,2.6),(12.0,2.6),(12.7,1.9),(12.8,.05)],'urantank',22)]+[dreh((-12.8,y,10.6),(0,1,0),[(0,2.62),(.02,2.8),(1.0,2.8),(1.02,2.62)],'warnring',22) for y in(-4.8,-.5,3.8)]+[t for v in(1,-1) for t in bogenrohr([(-11.6,v*2.4,12.6),(-9.4,v*2.4,13.0),(-7.4,v*1.8,10.6)],.4,'uran')]+antenne(-14.2,5.0,12.6,8)
    T=[dreh((-3.0,0,7.6),(0,0,1),[(0,3.6),(.8,3.6),(1.4,2.2),(3.0,1.9)],'graugruen',20)]+[t for v in(1,-1) for t in prisma([(-5.4,9.6),(-1.4,9.6),(-.2,12.8),(-2.4,13.8),(-5.0,13.4)],v*1.7,v*2.5,'sand')+bayi((-3.0,v*2.54,11.8),(0,v,0),(0,0,1),1.9)+tm(-4.9,-1.6,v*2.54,9.8,10.6,v)]+fernmg(-3.6,3.4,9.0,2.8)[:0]+visier(-3.6,-3.4,10.0,1.0)+quader(-4.2,-3.0,-3.6,-2.4,9.2,10.2,'stahl')
    a,e=c((-1.0,0,12.2)),c((21.4,0,12.8)); d=e-a; L=np.linalg.norm(d); d/=L
    B=[dreh(a,d,[(-5.0,1.0),(-4.8,1.5),(2.4,1.6),(2.6,1.0),(4.0,.62),(L-2.6,.52),(L-2.4,.95),(L-.2,1.1),(L,.8)],'keramik',16),scheibe(e,d,.8,'uran',14)]+[t for i in range(7) for t in [dreh(a+d*(4.6+2.0*i),d,[(0,.6),(.02,1.5-.09*i),(.55,1.5-.09*i),(.57,.6)],'braun' if i%2 else 'uran',16)]]
    for v in(1,-1): B+=rohr(a+d*2.4+c((0,v*1.25,0)),a+d*18.6+c((0,v*.85,0)),.14,'stahl',5)
    return S+an(T,'TURRET')+an(B,'BARREL01'),K
def halbwert():
    """Lastwagenhaubitze PCL-181 als Atommoerser: gepanzerte Kabine, offenes Geschuetz, leuchtende Granaten, Erdsporne"""
    K=kn(TURRET=('CHASSIS',(-9.2,0,6.6)),SMOKE01=('CHASSIS',(5,0,8)),SMOKE02=('CHASSIS',(-12,3,7))); S=raeder(K,(12.0,-6.6,-12.0),4.8,2.4,2.0)
    S+=rahmen(-16.6,15,2.9,4.6)+haus(5.2,16.4,5.2,3.6,6.8,10.0,stirn=2.6)+wanne([(-16.8,4.6,6.0,5.6,5.6),(-2.6,4.6,6.0,5.6,5.6)],'sand')+quader(-2.2,5.2,-5.0,5.0,4.6,8.6,'graugruen')
    for v in(1,-1):
        S+=kotfluegel(12.0,v,3.6,5.9,2.4,2.95,'graugruen',a0=5,a1=175)+kotfluegel(-6.6,v,3.6,5.9,2.4,2.85,'graugruen',a0=30,a1=150)+kotfluegel(-12.0,v,3.6,5.9,2.4,2.85,'graugruen',a0=30,a1=150)+V4((6.0,v*5.2,7.1),(9.6,v*5.18,7.1),(9.6,v*4.93,9.4),(6.0,v*4.93,9.4),st='panzerglas',aus=(0,v,.1),dichte=1.3)+tm(5.8,9.4,v*5.24,4.4,6.4,v)+tm(-16.6,-2.8,v*5.63,4.75,5.9,v)+turmnr((1.6,v*5.03,6.6),(0,v,0),(0,0,1),1.8,'181')
        S+=quader(-3.4,3.4,v*3.0,v*5.2,2.0,4.4,'munition')+quader(-20.4,-16.4,v*2.8,v*4.4,2.4,3.6,'graugruen')+V4((-20.6,v*1.8,.2),(-20.6,v*5.6,.2),(-19.8,v*5.6,3.6),(-19.8,v*1.8,3.6),st='warn',aus=(-1,0,.2))+V4((-20.5,v*1.8,.2),(-20.5,v*5.6,.2),(-19.7,v*5.6,3.6),(-19.7,v*1.8,3.6),st='grau',aus=(1,0,-.2))
    for x in(-1.0,1.6,4.2):
        for y in(-3.2,0,3.2): S+=leucht((x,y,8.6),2.6,.95)+[dreh((x,y,11.2),(0,0,1),[(0,1.0),(.8,.65),(1.4,.05)],'rot',10)]
    S+=luke(9.0,2.4,10.0,1.0)+fernmg(9.4,-2.2,10.0,3.0)+antenne(5.6,-4.4,10.0,9)
    T=turmkranz(-9.2,0,5.9,4.2,.8)+[dreh((-9.2,0,6.6),(0,0,1),[(0,4.1),(.6,4.1),(.6,.1)],'graugruen',20)]; o=(-9.4,0,10.8); g=50
    for v in(1,-1): T+=prisma([(-12.4,7.2),(-5.4,7.2),(-7.6,11.6),(-10.8,12.2)],v*3.0,v*3.9,'sand')+[dreh((o[0],v*3.9,o[2]),(0,v,0),[(0,1.3),(.4,1.1),(.5,.1)],'braun',14)]+tm(-10.8,-7.0,v*3.96,7.5,9.6,v)+quader(-13.4,-10.0,v*4.2,v*5.4,6.6,8.2,'dunkel')+rohr((-5.4,v*1.9,7.2),(-5.6,v*1.9,12.6),.34,'stahl',8)
    R=[dreh((-14.6,0,10.8),(1,0,0),[(0,.05),(.05,1.5),(.8,2.3),(4.8,2.45),(5.0,2.75),(6.2,2.75),(6.4,2.2),(12.4,1.95),(12.6,2.5),(15.0,2.6),(15.1,2.0)],'hell',20,tarn=0),scheibe((.45,0,10.8),(1,0,0),2.0,'schwarz',18),dreh((-.4,0,10.8),(1,0,0),[(0,1.7),(.4,1.2),(.7,.05)],'uran',14),dreh((-9.7,0,10.8),(1,0,0),[(0,2.76),(.02,2.9),(1.0,2.9),(1.02,2.76)],'warnring',20)]+winden((-7.6,0,10.8),(1,0,0),2.45,3,'uran',.45,1.5)+rohr((-11.4,1.3,13.0),(-4.6,1.3,13.0),.42,'stahl',8)+rohr((-11.4,-1.3,13.0),(-4.6,-1.3,13.0),.42,'stahl',8)
    kipp(R,o,g); K['BARREL01']=('TURRET',o,g); K['MUZZLE01']=('BARREL01',neige((1.0,0,10.8),o,g),g); return S+an(T,'TURRET')+an(R,'BARREL01'),K
def geiger():
    """Sattelzug: kurze Zugmaschine, geknickter Tieflader mit der grossen drehenden Feuerleitantenne der HQ-9 und einer Messkuppel"""
    K=kn(RADAR01=('CHASSIS',(-9.0,0,5.4)),TURRET=('CHASSIS',(5.8,0,8.4)),SMOKE01=('CHASSIS',(12,0,9)),SMOKE02=('CHASSIS',(-14,3,6)),IRFX01=('CHASSIS',(5.8,0,13))); S=raeder(K,(16.6,8.0,3.8,-14.4,-18.4),4.4,2.1,1.9)
    S+=quader(1.8,18.4,-1.9,1.9,2.6,4.0,'dunkel')+haus(11.0,20.0,4.8,3.2,6.6,10.8,stirn=1.4)+quader(9.6,11.0,-4.6,4.6,4.0,9.6,'hell')+rohr((10.2,3.6,9.4),(10.2,3.6,12.8),.4,'stahl',8)
    # Schwanenhals und tiefe Ladeflaeche
    S+=wanne([(1.4,5.4,6.6,4.4,4.4),(9.0,5.4,6.6,4.4,4.4)],'sand')+prisma([(-1.4,1.8),(-1.4,3.6),(1.4,6.6),(3.4,6.6),(3.4,5.4),(1.0,3.0)],-4.4,4.4,'sand')+wanne([(-12.0,1.8,3.6,5.2,5.2),(-1.2,1.8,3.6,5.2,5.2)],'sand')+wanne([(-21.0,4.4,5.6,5.0,5.0),(-12.4,4.4,5.6,5.0,5.0)],'sand',hinten='warn')+prisma([(-13.0,4.4),(-13.0,5.6),(-11.4,3.6),(-11.4,1.8)],-5.0,5.0,'graugruen')
    for v in(1,-1):
        S+=kotfluegel(16.6,v,3.2,5.4,2.1,2.6,'graugruen',a0=5,a1=175)+quader(1.8,10.2,v*3.4,v*5.4,4.5,4.8,'graugruen')+quader(-20.8,-12.2,v*3.4,v*5.4,4.5,4.8,'graugruen')+tm(12.0,16.4,v*4.84,5.2,6.4,v)+tm(-11.8,-1.4,v*5.23,2.0,3.5,v)+stuetzfuss(-2.4,6.6,v,.9)+stuetzfuss(-11.2,6.6,v,.9)+turmnr((-16.6,v*5.03,5.05),(0,v,0),(0,0,1),1.0,'909')+leucht((-18.4,v*2.6,5.6),3.4,1.1)+leucht((-15.6,v*2.6,5.6),3.4,1.1)+warnzeichen((3.2,v*4.43,6.0),(0,v,0),.55)
        S+=rohr((19.8,v*3.2,4.6),(23.4,v*4.2,5.0),.2,'stahl',6)+[dreh((23.2,v*4.2,3.4),(0,0,1),[(0,.05),(.05,.5),(.3,.62),(2.6,.62),(2.9,.5),(2.95,.05)],'urantank',12)]
    T=turmkranz(5.8,0,6.6,3.2,1.2)+haube((5.8,0,7.8),3.2,3.2,4.0,'keramik',1.0,22)+rohr((8.4,0,9.4),(12.8,0,11.4),.36,'hell',10)+winden((9.6,0,9.95),(1,0,.45),.66,3,'uran',.3,.9); K['WEAPONA01']=('TURRET',(13.2,0,11.6))
    R=[dreh((-9.0,0,3.4),(0,0,1),[(0,3.4),(1.4,3.4),(1.7,2.4),(4.2,2.1)],'graugruen',18)]+quader(-11.0,-7.4,-2.4,2.4,6.6,9.4,'graugruen'); P=quader(-9.8,-8.0,-7.0,7.0,7.6,21.6,'hell')+V4((-7.96,-6.4,8.2),(-7.96,6.4,8.2),(-7.96,6.4,21.0),(-7.96,-6.4,21.0),st='antennenfeld',aus=(1,0,0),dichte=1.1)+bayi((-9.84,0,16.2),(-1,0,0),(0,0,1),5.2)+quader(-10.0,-7.8,-7.4,-6.8,7.4,21.8,'graugruen')+quader(-10.0,-7.8,6.8,7.4,7.4,21.8,'graugruen')+quader(-9.4,-8.4,-4.4,4.4,21.6,23.0,'graugruen'); R+=kipp(P,(-9.0,0,8.0),14)
    for v in(1,-1): R+=rohr((-12.0,v*3.8,5.4),(-12.2,v*3.8,15.6),.3,'stahl',6)+rohr((-9.4,v*2.4,5.2),(-12.0,v*3.8,5.4),.3,'stahl',6)
    return S+an(T,'TURRET')+an(R,'RADAR01')+antenne(11.6,-3.8,10.8,9)+luke(14.4,2.2,10.8,1.0),K
def supernova():
    """Traegerfahrzeug der DF-41 als rollender Reaktor: geteilte Kabine, riesige Atomkanone, Kuehltuerme und Kuppel hinten"""
    K=kn(TURRET=('CHASSIS',(-3.0,0,11.8)),SMOKE01=('CHASSIS',(-27,0,12)),SMOKE02=('CHASSIS',(8,6,10)),SMOKE03=('CHASSIS',(-8,-6,12)),STEAM01=('CHASSIS',(-24.4,5.6,27.4)),STEAM02=('CHASSIS',(-24.4,-5.6,27.4))); S=raeder(K,(23.0,14.6,-6.4,-15.2,-24.0),8.4,3.7,3.4)
    S+=quader(-31,29,-4.4,4.4,4.4,7.4,'dunkel')+wanne([(-32.0,7.0,10.6,9.8,9.6),(18.0,7.0,10.6,9.8,9.6)],'sand',hinten='graugruen')
    for v in(1,-1):        # zwei Kabinen, dazwischen liegt das Rohr
        S+=haus(18.2,32.6,3.5,4.8,9.8,14.0,stirn=3.0,mitte='',cy=v*6.5,spiegel=False)+warnzeichen((23.0,v*6.5,14.08),(0,0,1),1.6)
        for x in(23.0,14.6,-6.4,-15.2,-24.0): S+=kotfluegel(x,v,6.4,10.3,3.7,4.3,'hell',a0=25,a1=155)
        S+=V4((-31.6,v*9.83,8.4),(17.6,v*9.83,8.4),(17.6,v*9.66,10.4),(-31.6,v*9.66,10.4),st='team',aus=(0,v,.1))+quader(-1.6,9.6,v*6.4,v*9.6,3.4,7.0,'hell')+V4((-1.4,v*9.65,3.6),(9.4,v*9.65,3.6),(9.4,v*9.65,6.8),(-1.4,v*9.65,6.8),st='warn',aus=(0,v,0))+quader(8.6,17.6,v*5.2,v*9.4,10.6,14.6,'hell')+bayi((13.1,v*9.44,12.6),(0,v,0),(0,0,1),3.4)
        cx,cy=-24.4,v*5.6; S+=[dreh((cx,cy,10.6),(0,0,1),[(0,5.2),(3.0,4.4),(6.0,3.8),(9.5,3.4),(12.5,3.45),(15.6,3.9)],'keramik',22),dreh((cx,cy,10.6),(0,0,1),[(11.8,3.2),(15.6,3.75)],'dunkel',22,ref='innen'),scheibe((cx,cy,23.4),(0,0,1),3.3,'uran',22),dreh((cx,cy,25.0),(0,0,1),[(0,3.86),(.02,4.06),(1.0,4.12),(1.02,3.9)],'rot',22),dreh((cx,cy,10.7),(0,0,1),[(0,5.2),(.02,5.5),(1.0,5.4),(1.02,5.0)],'warnring',22,m=20)]+warnzeichen((cx,cy+v*3.95,17.6),(0,v,.10),1.8)
        for i in range(3): S+=leucht((-16.6+3.2*i,v*7.8,10.6),4.6,1.2)
        S+=bogenrohr([(cx+4.0,cy+v*.6,13.0),(-18.6,v*5.2,14.6),(-16.4,v*4.0,14.6)],.6,'stahl')
    S+=haube((-14.6,0,10.6),4.6,4.6,6.8,'keramik')+[dreh((-14.6,0,10.6),(0,0,1),[(0,4.7),(.02,5.0),(1.1,5.0),(1.12,4.6)],'warnring',24,m=20)]
    for a in range(0,360,60): q=math.radians(a+30); S.append(Stueck([[c((-14.6,0,10.6))+c((4.68*math.cos(e)*math.cos(q+d),4.68*math.cos(e)*math.sin(q+d),4.68*1.478*math.sin(e))) for d in(-.07,.07)] for e in np.radians(np.linspace(14,68,5))],'uran',('dir',math.cos(q),math.sin(q),.8)))
    S+=losung((-32.08,0,8.9),(-1,0,0),(0,0,1),14.0,2.6,'sieg')+quader(17.6,26.0,-3.0,3.0,7.4,10.4,'graugruen')+V4((26.04,-2.9,7.5),(26.04,2.9,7.5),(26.04,2.9,10.3),(26.04,-2.9,10.3),st='kuehler',aus=(1,0,0))
    T=turmkranz(-3.0,0,10.6,6.4,1.0)+wanne([(-8.8,11.8,16.0,3.8,3.2),(-7.0,11.6,18.4,6.8,4.6),(1.6,11.6,18.6,7.2,4.6),(7.0,12.0,17.0,4.8,3.4)],'hell',vorn='graugruen',hinten='graugruen')
    for v in(1,-1): T+=V4((-6.0,v*6.78,12.6),(1.4,v*7.10,12.6),(1.4,v*5.2,17.4),(-6.0,v*5.15,17.2),st='team',aus=(0,v,.6))+nebel(2.4,v*5.6,16.6,v,4)
    T+=luke(-4.4,2.4,18.5,1.4)+[dreh((-3.6,-2.4,18.4),(0,0,1),[(0,1.4),(1.0,1.4),(1.8,.9),(2.1,.05)],'keramik',14)]+bayi((.6,0,18.62),(-.02,0,1),(1,0,0),3.0)
    a=(6.4,0,15.0); b=(43.0,0,18.4); d=c(b)-c(a); L=np.linalg.norm(d); d/=L; K['BARREL01']=('TURRET',a); K['MUZZLE01']=('BARREL01',b)
    B=[dreh(a,d,[(-1.0,2.9),(3.0,2.9),(3.6,2.1),(4.4,1.75),(L*.55,1.6),(L*.56,2.0),(L*.60,2.0),(L*.61,1.5),(L*.88,1.4),(L*.90,2.4),(L*.98,2.7),(L,2.2)],'keramik',20),scheibe(c(b)+d*.02,d,2.2,'stahl',20),scheibe(c(b)+d*.06,d,1.45,'uran',18)]+winden(c(a)+d*6.0,d,2.45,4,'uran',.8,3.2)+winden(c(a)+d*7.1,d,2.75,4,'rot',.8,3.2)+[dreh(c(a)+d*L*.915,d,[(0,2.50),(.02,2.72),(1.0,2.76),(1.02,2.6)],'warnring',20)]
    for q in(35,145,-90): q=math.radians(q); e=c((0,math.cos(q),math.sin(q))); B+=rohr(c(a)+d*3.4+e*2.6,c(a)+d*19.4+e*2.6,.30,'stahl',6)
    return S+an(T,'TURRET')+an(B,'BARREL01'),K
