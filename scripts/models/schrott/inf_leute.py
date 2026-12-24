"""Die vier Figuren des Schrottbarons und ihre Waffen. ALLE: Modellname -> Bauplan; POSE: Bewegung und Bild fuer die Vorschau."""
from inf_koerper import *
ROSTROT=(158,66,36); SCHIFF=(92,104,112); MENNIGE=(176,66,40)
def pro(U,b,stoff='blech',**k): return profil(U,b,stoff,**k)
def laufrohr(x0,x1,r,y=0,z=0,stoff='stahl',n=10,offen=1,**k):
    S=[dreh((x0,y,z),(1,0,0),[(0,r*.8),(.05,r),(x1-x0-.05,r),(x1-x0,r*.86)],stoff,n,**k)]; return S+([scheibe((x1+.005,y,z),(1,0,0),r*.72,'schwarz',8,dichte=.5)] if offen else [])
def schelle(x,r,b=.22,y=0,z=0,stoff='stahl',**k): return [ringband((x,y,z),(1,0,0),r,b,stoff,10,**k)]+block((x,y-r-.10,z),(b*.8,.16,.20),stoff,.03)

# ---------------------------------------------------------------- Waffen
def flickgewehr():
    """Sturmgewehr aus Resten: Gehaeuse, Wasserrohr als Lauf, Kruecke als Schaft, zwei verklebte Magazine, Saegeblatt als Bajonett"""
    S=pro([(-1.75,.38),(-1.75,-.36),(1.55,-.42),(1.75,-.10),(1.75,.30)],.50,farbe=(112,104,88),niet=.6,rost=.6)+pro([(-1.5,.34),(-.2,.34),(-.05,.62),(-1.3,.66)],.40,farbe=(74,104,112),rost=.4)+pro([(-.1,.34),(1.6,.30),(1.5,.56),(.0,.60)],.42,farbe=(182,142,54),rost=.5)
    S+=pro([(-.28,-.36),(-.86,-.36),(-1.20,-1.42),(-.66,-1.50)],.34,'klebeband',farbe=(58,54,50))+[seil([(-.2,0,-.42),(.05,0,-.80),(.55,0,-.84),(.80,0,-.42)],.05,'stahl',5)]
    S+=laufrohr(1.6,7.0,.155,z=.06,rost=.35,ringe=(.3,.62))+laufrohr(1.7,4.6,.10,z=.40,offen=0,farbe=(150,96,60))+[s for x in(2.0,3.95,4.75) for s in block((x,0,.22),(.24,.44,.62),'stahl',.05)]+laufrohr(6.5,7.45,.27,z=.06,stoff='stahl',farbe=(80,76,74),rille=.24,rost=.4)
    S+=[dreh((1.9,0,-.04),(1,0,0),[(0,.20),(.1,.36),(.9,.33),(1.5,.40),(2.0,.26)],'holz',10)]+[dreh((x,0,-.02),(1,0,0),[(0,.40),(.16,.40)],'klebeband',10) for x in(2.15,3.2)]
    m=lambda dx,dz,f,q:pro([(dx+q*a,dz+b) for a,b in(((.34,.1),(-.26,.1),(-.30,-.8),(-.12,-1.75),(.42,-1.62),(.27,-.8)) if q>0 else ((-.34,.1),(-.27,-.8),(-.42,-1.62),(.12,-1.75),(.30,-.8),(.26,.1)))],.26,farbe=f,welle=.26,rost=.4)
    S+=m(.62,-.42,(66,64,58),1)+bewege(m(.98,-.52,(150,72,40),1),(0,.0,0))+block((.86,0,-1.15),(.92,.34,.34),'klebeband',.05)
    S+=rohr_((-1.7,0,.10),(-3.5,0,-.05),.12)+rohr_((-1.7,0,-.22),(-3.45,0,-.95),.10)+[dreh((-3.62,0,-1.35),(.10,0,1),[(0,.12),(.12,.27),(1.3,.27),(1.6,.12)],'wickel',9,farbe='creme')]+[dreh((-3.60,0,-.9),(.1,0,1),[(0,.30),(.18,.30)],'klebeband',9)]
    S+=block((.35,0,.76),(.24,.20,.34),'stahl',.04)+laufrohr(-1.0,1.3,.21,z=1.05,stoff='messing',offen=0,ringe=(.2,))+[scheibe((-1.01,0,1.05),(-1,0,0),.17,'glas',8,farbe=(70,140,150)),scheibe((1.31,0,1.05),(1,0,0),.17,'glas',8)]+[dreh((.8,0,1.05),(1,0,0),[(0,.21),(.05,.29),(.42,.29),(.5,.21)],'messing',10)]
    Z=[(4.3,-.10),(4.3,-.62)]                        # Saegezaehne
    for i in range(7): x=4.55+i*.44; Z+=[(x,-.40),(x+.22,-.70)]
    S+=pro(Z+[(7.75,-.34),(8.55,-.12),(7.9,-.02)],.07,'stahl',farbe=(176,170,160),rost=.35)+block((4.6,0,-.24),(.5,.22,.42),'klebeband',.05)
    S+=beid([[(5.35+.10*i,.17-.02*t,-.10-.62*t-.12*(i%2)*t) for i in range(4)] for t in(0,.5,1)],'team',('dir',0,1,0))+[dreh((5.3,0,.06),(1,0,0),[(0,.17),(.02,.24),(.42,.24),(.44,.17)],'team',9)]
    return S
def rohr_(a,b,r,stoff='stahl',n=8,**k): return rohr(a,b,r,stoff,n,**k)
def harpunenkanone(y=-.62):
    """Schulterkanone aus einer Schiffswinde: Schlitzrohr, zwei Druckflaschen, Krone mit vier Klauen, Handrad"""
    r=.42; S=[dreh((-2.2,0,0),(1,0,0),[(0,.30),(.08,.56),(.9,.60),(1.0,.50),(3.0,.50),(3.1,r),(10.0,r),(10.05,r+.13),(10.35,r+.13),(10.4,r-.08)],'blech',14,farbe=SCHIFF,rost=.45,naht=(.12,.33,.62),streif=((.80,.86,'warn'),)),scheibe((8.21,0,0),(1,0,0),r-.10,'schwarz',10),scheibe((-2.2,0,0),(-1,0,0),.34,'schwarz',10)]
    S+=[s for x in(1.6,3.3,5.2,7.0) for s in schelle(x,r+.03,.26,stoff='messing')]
    for v in(1,-1): S+=block((4.6,v*.28,r+.02),(6.2,.12,.22),'stahl',.03,rille=.5)      # Fuehrungsschiene oben
    for a in(45,135,225,315): q=rad_(a); d=c((0,math.cos(q),math.sin(q))); S.append(seil([c((7.7,0,0))+d*.50,c((8.3,0,0))+d*.86,c((8.85,0,0))+d*.70],.10,'stahl',5,farbe=(150,144,136)))
    for v,f in((0,(60,92,84)),(1,(170,120,50))): S+=[bewege([flaschenkoerper((0,0,0),.30,3.2,(1,0,0),10,farbe=f,rost=.5)],(-2.6+.35*v,-.56,-.62+v*.62))[0]]
    S+=[ringband((x,-.56,-.31),(1,0,0),.68,.14,'stahl',12) for x in(-1.9,-.3)]+rohr_((.8,-.56,-.5),(1.5,-.2,-.35),.10,'messing',6)
    S+=pro([(4.95,-.36),(4.35,-.36),(3.95,-1.5),(4.2,-2.25),(4.72,-2.25),(4.62,-1.45)],.36,'holz',cy=0)+[seil([(4.95,0,-.45),(5.35,0,-1.0),(5.1,0,-1.55),(4.7,0,-1.6)],.07,'stahl',5)]+block((4.6,0,-.52),(1.5,.46,.42),'blech',.08,farbe=(120,112,96),niet=.5)
    S+=rohr_((6.75,.1,-.35),(6.75,.62,-1.05),.13,'holz',7)+[kugel((6.75,.66,-1.10),.17,'messing',7,4)]
    S+=reifenstueck((3.0,0,-.02),(1,0,0),(0,0,-1),.76,1.35,-78,78,.30,7)                       # Schulterpolster aus einem Reifen
    S+=zahnrad((5.9,-.62,.0),(0,1,0),.52,10,.18,'messing')+rohr_((5.9,-.72,.1),(5.9,-.95,.62),.07,'stahl',5)
    S+=block((6.4,0,.66),(.14,.10,.42),'stahl',.03)+[ringband((6.4,0,1.10),(1,0,0),.26,.10,'stahl',12),scheibe((1.05,-.16,.86),(-1,0,0),.24,'tacho',12),ringband((1.12,-.16,.86),(1,0,0),.25,.14,'messing',12)]+rohr_((1.12,-.16,.45),(1.12,-.16,.7),.07,'messing',5)
    return bewege(S,(0,y,.12))
def harpune(y=-.62):
    """Geschoss am Knochen BONE_WARHEAD: verschwindet beim Schuss und kommt mit dem Nachladen zurueck"""
    S=[dreh((-2.0,0,0),(1,0,0),[(0,.14),(3.3,.14),(3.32,.24),(3.6,.24),(3.62,.15),(4.2,.15)],'stahl',8,farbe=(140,132,122),rost=.3)]
    for a in(0,120,240):
        q=rad_(a+90); d=c((0,math.cos(q),math.sin(q))); n=c((0,-math.sin(q),math.cos(q))); m=c((1.6,0,0)); U=[m+c((1.75,0,0)),m+d*.10+c((.95,0,0)),m+d*.72+c((-.30,0,0)),m+d*.16+c((.42,0,0))]; S+=[Stueck([[U[0]+n*v*.05,U[3]+n*v*.05],[U[1]+n*v*.05,U[2]+n*v*.05]],'stahl',('dir',*(n*v)),glatt=False,farbe=(186,178,164)) for v in(1,-1)]
    S+=[dreh((2.0,0,0),(1,0,0),[(0,.16),(.15,.27),(1.15,.13),(1.7,.02)],'stahl',8,farbe=(190,182,168),rost=.15),dreh((.55,0,0),(1,0,0),[(0,.15),(.02,.21),(.42,.21),(.44,.15)],'team',8,blech=1)]
    return bewege(S,(0,y,.12+.24))
def nietenkanone():
    """Mutter Rosts Nietenkanone: Kolbengehaeuse, Kuehlrippen, zwei Rueckholfedern, Nietentrommel an der Seite, Hammerkrone"""
    S=pro([(-2.6,.46),(-2.9,.10),(-2.7,-.52),(-1.6,-.62),(1.2,-.66),(1.6,-.34),(1.6,.52),(-1.2,.62)],.86,farbe=MENNIGE,niet=.42,rost=.55)+block((-.6,0,.68),(2.0,.50,.18),'messing',.05,niet=.3)
    S+=[dreh((1.5,0,.02),(1,0,0),[(0,.44)]+[(x,r) for i in range(7) for x,r in((.12+i*.30,.44),(.14+i*.30,.64),(.27+i*.30,.64),(.29+i*.30,.44))]+[(2.35,.44)],'stahl',12,farbe=(120,112,104),rost=.35),dreh((3.8,0,.02),(1,0,0),[(0,.30),(.05,.36),(2.9,.36),(2.95,.30)],'stahl',10,blau=.86,rost=.2),dreh((6.6,0,.02),(1,0,0),[(0,.34),(.06,.54),(.42,.54),(.48,.44),(.72,.44),(.78,.58),(1.06,.52),(1.1,.26)],'messing',12,nietring=(.32,)),scheibe((7.71,0,.02),(1,0,0),.25,'schwarz',9)]
    for v in(1,-1): S+=[seil([(3.9+i*.19,v*.50+.18*math.cos(i*2.1),.14+.18*math.sin(i*2.1)) for i in range(15)],.05,'stahl',4,farbe=(166,156,142))]+rohr_((3.7,v*.50,.14),(6.7,v*.50,.14),.07,'stahl',5)
    S+=block((3.78,0,.08),(.22,1.36,.62),'blech',.06,farbe=(96,92,86),niet=.4)
    S+=pro([(-1.0,-.60),(-1.55,-.60),(-1.95,-1.62),(-1.42,-1.72)],.38,'leder',farbe='braun')+[seil([(-.95,0,-.66),(-.55,0,-1.1),(-.75,0,-1.45),(-1.35,0,-1.40)],.06,'messing',5)]
    S+=pro([(1.45,-.45),(2.35,-.45),(2.15,-1.05),(1.6,-1.05)],.44,'holz')
    S+=[dreh((.10,-.42,-.05),(0,-1,0),[(0,.80),(.05,.98),(.75,.98),(.82,.84)],'blech',14,farbe=(150,140,116),niet=.35,streif=((.30,.55,'warn'),)),scheibe((.10,-1.25,-.05),(0,-1,0),.84,'blech',14,farbe=(120,112,96)),zahnrad((.10,-1.32,-.05),(0,-1,0),.42,7,.12,'messing')[0]]      # Trommel rechts
    S+=[kugel((.10+.60*math.cos(a),-1.27,-.05+.60*math.sin(a)),.13,'messing',7,3) for a in np.arange(0,2*math.pi,math.pi/3)]
    S+=[Stueck([[(-.5-.45*t,-.72+q,-.75-1.15*math.sin(t*1.7)) for q in(-.22,.22)] for t in np.linspace(0,1,5)],'nietgurt',('dir',v*.9,0,-v*.4)) for v in(1,-1)]            # loses Gurtende
    S+=[ringband((-1.9,.0,.66),(0,0,1),.22,.14,'messing',10),scheibe((-1.9,0,.74),(0,0,1),.20,'tacho',10)]+rohr_((-2.75,0,-.2),(-3.2,0,-.35),.17,'messing',8)+block((2.75,0,.74),(.30,.14,.30),'stahl',.03)
    S+=[dreh((4.6,0,.02),(1,0,0),[(0,.38),(.02,.44),(.50,.44),(.52,.38)],'team',10,blech=1)]
    return S
def schlackenhammer():
    """Vorschlaghammer aus Motorkolben und Rohr, am Waffenknochen (nur beim Bauen sichtbar): Stiel laengs z, Schlagflaeche +x"""
    o=c((0,.10,5.94)); S=[dreh((0,0,-3.3),(.004,.012,1),[(0,.10),(.1,.17),(9.0,.15),(9.6,.15)],'holz',8)]+[dreh((0,.02,-3.0),(0,0,1),[(0,.21),(1.1,.21)],'klebeband',8,farbe=(60,56,52))]
    S+=[dreh(o-(1.25,0,0),(1,0,0),[(0,.30),(.05,.62),(.35,.62),(.36,.54),(.48,.54),(.49,.62),(.62,.62),(.63,.54),(.75,.54),(.76,.62),(1.3,.62),(1.32,.48),(1.9,.48),(1.92,.64),(2.55,.64),(2.6,.52)],'stahl',12,farbe=(150,142,130),rost=.35),scheibe(o+(1.35,0,0),(1,0,0),.52,'stahl',12,farbe=(186,178,164)),scheibe(o-(1.25,0,0),(-1,0,0),.34,'schwarz',10)]
    return S+[ringband(o+(0.02,0,-.62),(0,0,1),.24,.2,'stahl',8)]
def schweisslanze():
    """Schneidbrenner am Knochen BONE_MINED (nur in UIWRKR_MS/MSW sichtbar): Griff oben, Duese unten, kleine Flamme"""
    S=[dreh((.05,0,1.0),(0,0,1),[(0,.12),(.1,.24),(2.4,.27),(2.5,.14),(3.6,.14)],'messing',9)]+[s for v in(1,-1) for s in rohr_((.05,v*.14,1.1),(-.05,v*.11,-4.9),.075,'stahl' if v>0 else 'messing',6)]+block((-.02,0,-4.9),(.42,.52,.62),'messing',.09)
    S+=[seil([(-.03,0,-5.1),(-.08,0,-5.7),(-.30,-.16,-6.2),(-.62,-.34,-6.52)],.15,'messing',7),dreh((-.60,-.33,-6.50),(-.70,-.35,-.62),[(0,.13),(.10,.22),(.42,.15),(.5,.09)],'stahl',8,farbe=(170,120,70)),dreh((-.92,-.50,-6.80),(-.70,-.35,-.62),[(0,.02),(.12,.11),(.8,.01)],'glut',7)]
    for v in(1,-1): S+=[dreh((.05,v*.24,1.3),(0,v,0),[(0,.05),(.12,.05),(.13,.20),(.24,.20),(.25,.05)],'messing' if v>0 else 'stahl',7,farbe=(180,46,30) if v<0 else (60,110,150))]
    S+=block((.38,0,2.0),(.10,.20,1.9),'stahl',.03)+[seil([(.05,v*.1,4.5),(.3,v*.3,5.2),(1.0,v*.6,5.4),(1.6,v*.75,4.7),(1.7,v*.7,3.9)],.10,'seilstrick',5,schlauch=1,farbe=(150,40,30) if v>0 else (40,74,110)) for v in(1,-1)]
    return S

def schrottkiste():
    """Traglast am Knochen BONE_BOX: Blechwanne voller Schrott (Netz BOX, nur beim Tragen sichtbar)"""
    S=block((0,0,-.55),(3.6,4.8,2.2),'blech',.15,farbe=(120,92,54),niet=.5,rost=.6)+[seil([(-1.8,-2.4,.6),(1.8,-2.4,.6),(1.8,2.4,.6),(-1.8,2.4,.6),(-1.8,-2.4,.6)],.13,'stahl',5)]+[seil([(x,v*2.4,-.2),(x*.4,v*2.75,-.2),(-x*.4,v*2.75,-.2),(-x,v*2.4,-.2)],.10,'stahl',5) for v in(1,-1) for x in(.8,)]
    S+=zahnrad((.4,-1.1,1.0),(.3,.2,1),1.05,9,.35)+[dreh((-.8,.9,.4),(.2,.5,1),[(0,.62),(1.5,.62),(1.52,.40),(1.6,.40)],'stahl',11,rost=.5)]+rohr_((-1.4,-1.9,.5),(1.3,1.6,1.7),.16,'messing',7)+block((1.0,1.2,.8),(1.3,1.5,.5),'blech',.08,dreh_=25,neig=20,farbe=SCHIFF,rost=.6)+reifenstueck((-.7,-1.0,.35),(.3,.1,1),(1,0,0),.95,.5,0,300,.35,8)
    return S

# ---------------------------------------------------------------- Figuren
def schweisser():
    f=Figur('UIWRKR_SKL',1.16,'stark',haut=(150,102,70)); B=(84,106,120); L=(124,82,50)
    f.rumpf('tuch',farbe=B,flicken=.22); f.lappen(80,280,.9,B,n=11,weit=.12,zacken=.05,flicken=.1); f.beine(B,stiefel='leder',stfarbe=(70,48,34),schaft=2.0,dick=1.08,flicken=.25); f.knie('reifen',(.42,.70,.72),quer=1)
    for v in(1,-1): f.arm(v,farbe=B,lang=1.,hand='leder',handfarbe=(168,112,58),dick=1.12,unter='leder',unterfarbe=(168,112,58),handg=1.06); f.ring_arm(v,.18,.34,.78,'leder','unten',farbe=(120,74,40))
    f.kragen('leder',.55,.12,farbe=L)
    # Lederschuerze: Latz am Rumpf, unterer Teil folgt den Beinen
    f.dazu(beid([[f.huelle(z,w,.16) for w in np.linspace(-b,b,9)] for z,b in((f.hz+.3,62),(f.hz+1.4,56),(f.hz+2.6,44),(f.sz-.7,34))],'leder',(f.x,0,f.hz+2),farbe=L),'BRUST')
    f.lappen(-78,78,3.1,L,'leder',n=9,weit=.34,zacken=.12,seed=4,aus=.14); f.traeger(.62,.16,.17,farbe=(90,58,36)); f.gurt(farbe=(84,54,34)); f.dazu(tafel(f.huelle(f.sz-1.55,0,.30),(1,0,.02),.62,'raute',woelb=.10,loch=1),'BRUST')
    # Joch in Spielerfarbe ueber den Schultern
    f._sp([(f.sz-.62,f.x-.05,0,.98,1.30,1.86,'BRUST'),(f.sz-.10,f.x-.04,0,1.06,1.30,1.92,'BRUST'),(f.sz+.34,f.x-.02,0,.98,1.16,1.62,'BRUST'),(f.sz+.72,f.x,0,.76,.90,1.00,'BRUST')],'team',n=18)
    for v in(1,-1): A=f.o['LO' if v>0 else 'RO']; f.dazu([kugel(A+(0,v*.10,.06),(.98,.86,.86),'team',12,4,-20,90)],'LO' if v>0 else 'RO')
    # Maske: gebogenes Stahlblech mit Sichtfenster, Lederhaube
    for v,Z in((1,'LF'),(-1,'RF')): f.dazu(kugel(f.o[Z]+(1.55,v*.06,-.30),(.86,.74,.62),'stahl',12,4,-5,85,farbe=(130,122,112),rost=.35),'LZ' if v>0 else 'RZ')
    f.hals(); a=np.radians(np.linspace(-82,82,9)); K=lambda z,r,dx=0:[f.kp((1.16*r)*math.cos(q)**.8+dx-.02,1.04*r*math.sin(q),z) for q in a]
    f.dazu(beid([K(-.62,.62,.34),K(-.20,.92,.16),K(.55,1.0,.10),K(1.35,1.02,.10),K(1.95,.96,.04),K(2.30,.80,-.10)],'blech',tuple(f.kp(0,0,.8)),innen='schwarz',farbe=(112,106,98),rost=.55,niet=.42,streif=((.06,.17,'warn'),),dichte=1.7),'KOPF')
    f.dazu(block(f.kp(1.27,0,1.18),(.20,1.22,.60),'stahl',.05,farbe=(74,70,66))+[Stueck([[f.kp(1.385,y,z) for z in(.99,1.37)] for y in(-.50,.50)],'glas',('dir',1,0,0),farbe=(38,96,62),rund=0,dichte=1.6)]+[q for v in(1,-1) for q in block(f.kp(1.36,v*.55,1.18),(.12,.10,.50),'messing',.02)]+[dreh(f.kp(.05,v*.98,1.25),(0,v,0),[(0,.34),(.14,.34),(.16,.24),(.30,.22),(.31,.02)],'messing',10) for v in(1,-1)],'KOPF')
    f.ringe([(-.30,-.22,.60,.84,.92),(.35,-.14,.55,.98,.92),(1.1,-.10,.62,1.04,.92),(1.75,-.10,.86,1.04,.90)],'leder',farbe=(96,62,40)); f.ringe([(1.70,-.10,.92,1.08,.95),(2.02,-.12,.92,1.02,.90),(2.32,-.14,.70,.80,.70),(2.50,-.15,.34,.40,.34),(2.54,-.15,.02,.02,.02)],'team')
    f.dazu(beid([[f.kp(-1.10-.50*t,-.26+.5*u,1.75-.95*t+.05*u) for u in(0,.5,1)] for t in(0,.4,.75,1)],'team',('dir',-1,0,.3)),'KOPF')
    # Gasflaschen im Tragegestell
    m=f.ruecken(f.hz+1.0)-(.78,0,0)
    for v,fb,ra in((1,(52,96,132),(230,230,220)),(-1,(170,52,34),(230,176,40))):
        o=m+(0,v*.72,-1.15); f.dazu([flaschenkoerper(o,.66,4.7,farbe=fb,raute=ra,rost=.45,streif=((.60,.66,(226,214,180)),)),dreh(o+(0,0,4.65),(0,0,1),[(0,.20),(.30,.20),(.31,.13),(.6,.13)],'messing',8),dreh(o+(0,0,5.22),(0,0,1),[(0,.05),(.02,.30),(.12,.30),(.14,.05)],'stahl',8,farbe=(180,50,34)),dreh(o+(-.12,0,4.95),(-1,0,.15),[(0,.08),(.22,.08),(.23,.24),(.36,.24)],'messing',10),scheibe(o+(-.49,0,5.0),(-1,0,.15),.22,'tacho',12),ringband(o+(0,0,2.55),(0,0,1),.66,.62,'team',14,blech=1),ringband(o+(0,0,.75),(0,0,1),.66,.16,'stahl',12)],'BRUST')
    f.dazu([s for v in(1,-1) for s in rohr_(m+(.62,v*1.25,-1.25),m+(.62,v*1.25,2.6),.10,'stahl',6)]+block(m+(-.05,0,-1.25),(1.45,2.75,.16),'blech',.04,farbe=(96,92,84))+block(m+(.62,0,2.3),(.14,2.6,.20),'stahl',.04)+block(m+(.62,0,.4),(.14,2.6,.20),'stahl',.04),'BRUST')
    # Handbrenner am linken Unterarm, zwei Schlaeuche
    q,d,kn=f.ring_arm(1,.55,.95,.80,'blech','unten',farbe=(120,112,98),niet=.3); e=c((.12,0,.62)); f.dazu([dreh(q+e-d*.55,d,[(0,.10),(.05,.22),(1.1,.22),(1.15,.13),(1.75,.12),(1.8,.18),(2.15,.12),(2.2,.06)],'messing',9)]+block(q+e*.75,(.34,.8,.30),'stahl',.05),kn)
    for v,fb in((1,(44,84,122)),(-1,(160,44,32))):
        o=m+(0,v*.72,-1.15); A=f.o['LO']; P=[o+(.10,0,4.98),o+(.55,.25,5.35),A+(-.35+.18*v,-.35,1.25),A+(-.1+.18*v,.9,1.02),f.o['LU']+(.10*v,.0,.86),q+e+d*-.60+(.08*v,0,0)]; s=seil(P,.13,'seilstrick',6,schlauch=1,farbe=fb); s.K=[f.i[x] for x in('BRUST','BRUST','BRUST','LO','LU','LU')]; f.dazu(s,'BRUST')
    # Guertel: Schluessel, Zange, Elektroden, Taschen
    for w,l in((58,1.5),(72,1.2),(-120,1.6)): f.dazu(schluessel(f.huelle(f.hz+.05,w,.36),l,matrix(w)),'BECKEN')
    f.dazu(beutel(f.huelle(f.hz+.15,98,.36),(.5,.8,.95),L,98)+beutel(f.huelle(f.hz+.1,-64,.34),(.46,.8,1.0),(150,100,54),-64)+[dreh(f.huelle(f.hz-.35,-92,.42),(0,-.1,1),[(0,.10),(.02,.30),(1.0,.30),(1.02,.22)],'leder',9,farbe=L)]+[s for i in range(5) for s in rohr_(f.huelle(f.hz-.1,-92,.42)+(.12*math.cos(i*1.25),.12*math.sin(i*1.25),0),f.huelle(f.hz+1.25,-92,.46)+(.17*math.cos(i*1.25),.17*math.sin(i*1.25),0),.05,'stahl',4,farbe=(196,186,168))],'BECKEN')
    f.waffe(schlackenhammer()); f.waffe(schweisslanze(),'BONE_MINED','MINED_SKIN'); f.waffe(schrottkiste(),'BONE_BOX','BOX'); return f
def pluenderer(skl='UIRGRD_SKL'):
    f=Figur(skl,.98,'mager',haut=(172,116,76)); S_=(188,150,96)
    f.rumpf('tuch',farbe=S_,flicken=.30,muster='streif',farbe2=(122,84,54)); f.beine((96,78,56),stiefel='wickel',stfarbe=(150,122,82),schaft=2.5,weit=1.12,flicken=.35); f.knie('blech',(.44,.62,.66),(1,),farbe=(70,104,110),niet=.3); f.knie('leder',(.40,.58,.60),(-1,),farbe=(110,68,40))
    f.arm(1,farbe=S_,lang=.5,hand='haut',unter='wickel',unterfarbe=(206,190,156),dick=.94,muster='streif',farbe2=(122,84,54)); f.arm(-1,farbe=S_,lang=.5,hand='leder',handfarbe=(82,56,38),unter='leder',unterfarbe=(116,72,42),dick=.94,muster='streif',farbe2=(122,84,54))
    f.lappen(-172,-40,2.7,(120,72,44),n=8,seed=3,weit=.42,zacken=.6); f.lappen(35,175,2.1,(126,116,84),n=8,seed=8,weit=.36,zacken=.6); f.lappen(-24,20,2.9,stoff='team',n=5,seed=5,weit=.30,zacken=.4,aus=.24)
    f.schale(f.hz+1.0,f.sz-.5,.14,'leder',38,322,farbe=(104,66,40)); f.traeger(.70,.2,.2,farbe=(76,50,34)); f.band(-62,48,f.hz+.95,f.sz+.05,'nietgurt',.24,.24); f.gurt(farbe=(92,58,36))
    # Schilder: Tempo 60 auf der Brust, Stopp auf dem Ruecken, Dreieck auf der rechten Schulter; Reifen links
    f.dazu(tafel(f.huelle(f.sz-1.10,6,.30),(1,.05,.05),.84,'tempo',woelb=.16,kipp=-8,loch=0),'BRUST'); m=f.ruecken(f.sz-1.35)-(.30,0,0); f.dazu(tafel(m,(-1,0,.10),1.42,'stop',woelb=.12,kipp=7,loch=2,lg=.045),'BRUST'); A=f.o['RO']; f.dazu(tafel(A+(.02,-.40,.80),(.10,-.42,.90),1.02,'dreieck',oben=(0,1,.4),woelb=.10,quer=.26),'RO'); f.dazu([ringband(A+(0,-.75,0),(0,1,0),.70,.20,'leder',11,farbe='braun')],'RO')
    A=f.o['LO']; f.dazu(reifenstueck(A+(0,.25,.02),(0,1,0),(0,0,1),1.18,1.30,-98,98,.42,9)+[ringband(A+(0,q,0),(0,1,0),.74,.18,'leder',11,farbe='braun') for q in(.1,.75)],'LO')
    # Kopf: Tuch vor dem Mund, runde Brille, Halbschale mit Kamm aus Reifenstreifen
    f.hals(); f.ringe([(.70,.02,.80,.72,.72),(1.10,.0,.77,.74,.74)],'haut',n=12,farbe=(150,100,66)); f.halstuch('team',.16); f.ringe([(-.10,.10,.62,.62,.66),(.10,.10,.86,.76,.78),(.62,.06,.94,.84,.80),(.84,.05,.88,.84,.80),(.88,.05,.60,.60,.60)],'team')
    f.dazu(beid([[f.kp(-.78-.55*t,-.10+.42*u,.62-1.0*t-.1*u) for u in(0,.5,1)] for t in(0,.5,1)],'team',('dir',-1,0,.2)),'KOPF')
    f.ringe([(1.02,-.04,.86,.98,.86),(1.32,-.04,.86,.98,.86)],'leder',farbe='dunkel')
    for v in(1,-1): f.dazu([dreh(f.kp(.62,v*.34,1.17),(1,v*.22,0),[(0,.40),(.26,.38),(.34,.34),(.40,.36),(.46,.32)],'messing',12),scheibe(f.kp(1.05,v*.435,1.17),(1,v*.22,0),.31,'glas',12,farbe=(232,142,40),dichte=1.5)],'KOPF')
    f.ringe([(1.34,-.08,.98,1.08,.98),(1.42,-.08,1.13,1.21,1.11),(1.74,-.08,1.06,1.15,1.05),(1.76,-.08,.96,1.06,.96)],'team',blech=1)
    f.ringe([(1.62,-.08,1.02,1.12,1.02),(2.02,-.10,.88,.98,.90),(2.36,-.12,.56,.64,.58),(2.50,-.12,.02,.02,.02)],'blech',farbe=(150,132,96),niet=.5,rost=.6)
    f.dazu(reifenstueck(f.kp(-.12,0,1.42),(0,1,0),(0,0,1),1.42,.40,-62,58,.36,8,weite=.24),'KOPF')
    for i in range(7): t=rad_(-56+18.5*i); p=f.kp(-.12+1.40*math.sin(-t),0,1.42+1.40*math.cos(t)); d=c((-math.sin(t),0,math.cos(t))); f.dazu([dreh(p,d,[(0,.13),(.62,.02)],'stahl',5,farbe=(170,162,148))],'KOPF')
    f.dazu(tafel(f.kp(-.02,.96,1.55),(0,1,.35),.34,'einfahrt',dichte=1.4,loch=0),'KOPF')
    # Beute: Sack am Ruecken unter dem Schild, Radkappe, Feldflasche, Granaten
    q=f.ruecken(f.hz+.9)-(.55,.35,.1); f.dazu([kugel(q,(.62,.62,.85,.85),'tuch',12,6,farbe=(140,112,74),flicken=.4,saum=0),ringband(q+(0,0,.72),(0,0,1),.34,.14,'seilstrick',9)],'BECKEN'); f.dazu([dreh(q+(-.52,.15,-.05),(-1,.1,0),[(0,.58),(.10,.54),(.12,.40),(.24,.18),(.28,.02)],'stahl',12,farbe=(186,182,172),rost=.2)],'BECKEN')
    f.dazu([flaschenkoerper(f.huelle(f.hz-.55,108,.40),.30,1.15,(0,.05,1),9,farbe=(80,96,64)),*beutel(f.huelle(f.hz+.15,-70,.32),(.46,.74,.9),(120,76,44),-70),*beutel(f.huelle(f.hz+.15,62,.32),(.42,.62,.8),(90,86,58),62,stoff='tuch')],'BECKEN')
    for w in(-38,-22): p=f.huelle(f.hz+.05,w,.34); f.dazu([dreh(p-(0,0,.35),(0,0,1),[(0,.05),(.04,.17),(.5,.20),(.62,.12),(.8,.09)],'blech',8,farbe=(84,96,56),rost=.3)],'BECKEN')
    m_,d,kn=f.ring_arm(1,.62,.42,.84,'team'); f.waffe(flickgewehr())
    if skl=='UIRGRD_F_SKL': f.verweis=[('UIRGRD_F_SKN.'+n,n) for n in('FLAG01CN','FLAG01BN','FLAG01AN','BIGPOLE01','BIGPOLE03','BIGPOLE02','BOX01')]
    return f
def harpunier():
    f=Figur('UITUNF_SKL',1.40,'stark',haut=(158,106,72)); G=(168,150,108)
    f.rumpf('tuch',farbe=G,flicken=.16,aus=.08); f.lappen(-180,180,1.0,G,n=17,weit=.16,zacken=.06); f.beine(G,stiefel='leder',stfarbe=(74,54,40),schaft=2.4,dick=1.30,weit=1.08,sohle=.50,flicken=.2)
    for v in(1,-1): f.arm(v,farbe=G,lang=1.,hand='leder',handfarbe=(88,60,42),dick=1.32,unter='leder',unterfarbe=(88,60,42),handg=1.18); f.ring_arm(v,.22,.30,.86,'messing','unten'); F=f.o['LF' if v>0 else 'RF']; f.dazu([kugel(F+(1.45,v*.06,-.05),(1.0,.90,.78),'messing',12,4,-10,85,niet=.4)],'LZ' if v>0 else 'RZ')
    f.knie('blech',(.56,.86,.86),farbe=SCHIFF,niet=.36)
    # Brustpanzer aus Bordwand, Bleigewichte, Tauwerk
    f.schale(f.hz+1.15,f.sz-.15,.26,'blech',-64,64,farbe=SCHIFF,niet=.5,naht=(.55,),rost=.55,streif=((.0,.30,MENNIGE),)); f.schale(f.hz+1.15,f.sz-.15,.22,'blech',116,244,farbe=(116,108,92),niet=.5,rost=.6); f.band(-58,60,f.hz+1.0,f.sz-.1,'seilstrick',.17,.44,farbe=(170,140,88)); f.gurt(r=.30,b=.55,farbe=(84,56,36))
    for w in(-46,-20,20,46): f.dazu(block(f.huelle(f.hz+.52,w,.50),(.34,.62,.80),'blech',.08,dreh_=w,farbe=(110,112,112),rost=.35),'BECKEN')
    a0=f.huelle(f.sz-1.35,0,.40); f.dazu([ringband(a0+(0,0,.62),(1,0,0),.16,.10,'messing',9,d=.05)]+rohr_(a0+(0,0,.5),a0+(0,0,-.62),.08,'messing',6)+[seil([a0+(0,.55*math.sin(t),-.12-.50*math.cos(t)) for t in np.linspace(-1.25,1.25,7)],.09,'messing',5)]+rohr_(a0+(0,-.3,.30),a0+(0,.3,.30),.06,'messing',5),'BRUST')       # Anker
    # Schultern: gebogene Bordplatten uebereinander, darauf Spielerfarbe
    for v in(1,-1):
        kn='LO' if v>0 else 'RO'; A=f.o[kn]
        for i,(y,r,st,k) in enumerate(((.95,1.16,'blech',dict(farbe=MENNIGE)),(.42,1.30,'team',dict(blech=1)),(-.12,1.40,'blech',dict(farbe=SCHIFF)))): f.dazu(beid([[A+(r*1.05*math.sin(t),v*(y+q-.10),r*math.cos(t)*.92+.02) for q in(-.36,0,.40)] for t in np.linspace(-1.35,1.35,9)],st,tuple(A),innen='blech',**({} if st=='team' else dict(niet=.4,rost=.5)),**k),kn)
    # Taucherhelm
    f.hals('dunkel'); o=f.k; f._sp([(f.sz+.02,f.x+.05,0,1.34,1.44,1.72,'BRUST'),(f.sz+.40,f.x+.05,0,1.30,1.40,1.62,'BRUST'),(f.sz+.62,f.x+.08,0,1.06,1.16,1.22,'BRUST'),(f.sz+.86,f.x+.10,0,1.04,1.10,1.12,'BRUST')],'messing',n=20,nietring=(.10,.42)); H=f.kp(.02,0,.98); R=1.34
    f.ringe([(-.36,0,1.00,1.06,1.06),(-.12,0,1.20,1.24,1.18),(.35,0,1.34,1.36,1.26),(.98,0,1.40,1.42,1.30),(1.55,0,1.30,1.34,1.20),(1.92,0,1.10,1.16,1.04)],'messing',farbe=(188,126,62),nietring=(.12,)); f.ringe([(1.88,0,1.16,1.22,1.10),(2.10,0,1.06,1.12,1.00),(2.42,0,.62,.68,.60),(2.52,0,.02,.02,.02)],'team',blech=1); f.dazu(block(f.kp(0,0,2.50),(2.0,.16,.26),'messing',.05),'KOPF')
    for ax,r in(((1,0,.02),.62),((.10,1,.05),.46),((.10,-1,.05),.46)):
        e=ein(ax); p=H+e*(1.24 if r>.5 else 1.12); u=ein(np.cross((0,0,1.),e)); w=np.cross(e,u); f.dazu([dreh(p,e,[(0,r*1.12),(.16,r*1.18),(.22,r*1.10),(.24,r*.84)],'messing',14,nietring=(.35,)),scheibe(p+e*.14,e,r*.92,'glas',14,farbe=(58,120,112),dichte=1.5)]+[seil([p+e*.24+u*q*r*.42-w*r*.92,p+e*.40+u*q*r*.42,p+e*.24+u*q*r*.42+w*r*.92],.05,'messing',5) for q in((-1,0,1) if r>.5 else (0,))]+[seil([p+e*.24-u*r*.92+w*q*r*.36,p+e*.38+w*q*r*.36,p+e*.24+u*r*.92+w*q*r*.36],.05,'messing',5) for q in((-1,1) if r>.5 else (0,))],'KOPF')
    # Seiltrommel am Ruecken mit Kurbel
    m=f.ruecken(f.sz-1.7)-(1.45,0,0); b=1.30; f.dazu([dreh(m-(0,b,0),(0,1,0),[(0,.88),(2*b,.88)],'seilwickel',16,weite=.22,farbe=(176,160,128))],'BRUST')
    for v in(1,-1):
        S=[dreh(m+(0,v*b,0),(0,v,0),[(0,1.42),(.14,1.42)],'team',18,blech=1),scheibe(m+(0,v*(b+.14),0),(0,v,0),1.42,'blech',18,r0=.0,farbe=SCHIFF,rost=.5,streif=((.86,1.,MENNIGE),)),scheibe(m+(0,v*b,0),(0,-v,0),1.42,'blech',18,farbe=SCHIFF,dichte=.6)]
        for a in range(5): t=a*2*math.pi/5; S.append(scheibe(m+(.80*math.cos(t),v*(b+.16),.80*math.sin(t)),(0,v,0),.24,'schwarz',8,dichte=.6))
        S+=[dreh(m+(0,v*(b+.12),0),(0,v,0),[(0,.34),(.22,.34),(.24,.18),(.42,.16),(.43,.02)],'messing',9)]+rohr_(m+(1.25,v*1.0,1.0),m+(0,v*(b-.1),.1),.12,'stahl',6)+rohr_(m+(1.25,v*1.0,-1.2),m+(0,v*(b-.1),-.1),.12,'stahl',6); f.dazu(S,'BRUST')
    k_=m+(0,b+.5,0); f.dazu(rohr_(k_,k_+(-.25,.05,.95),.10,'stahl',6)+rohr_(k_+(-.25,.0,.95),k_+(-.25,.60,.95),.12,'holz',7),'BRUST')
    # Ersatzharpunen quer hinter der linken Schulter, Haken am Guertel
    for i in(0,1): p=m+(1.05,.95+.42*i,-1.6); d=ein((-.12,.10,1)); f.dazu([dreh(p,d,[(0,.10),(5.2,.10),(5.22,.26),(5.5,.24),(6.5,.02)],'stahl',7,farbe=(166,156,142),rost=.3)],'BRUST')
    f.dazu([seil([f.huelle(f.hz+.3,-100,.40),f.huelle(f.hz-.4,-100,.52),f.huelle(f.hz-.9,-88,.58),f.huelle(f.hz-.75,-74,.56)],.11,'stahl',6),*beutel(f.huelle(f.hz+.1,96,.44),(.55,.9,1.1),(96,64,40),96)],'BECKEN')
    f.waffe(harpunenkanone()); f.waffe(harpune(),'BONE_WARHEAD'); f.leitung([m+(.1,-.5,.88),m+(1.2,-.75,1.75),f.o['RO']+(-.55,-.10,1.60)],(1.4,-1.05,-.1),.085,farbe=(176,160,128),schlauch=0); return f
def mutter_rost():
    f=Figur('UIHERO_SKL',1.10,frau=True,haut=(196,138,100)); M_=(122,54,34); K_=f.kx
    f.rumpf('leder',farbe=(74,50,38)); f.beine((66,56,50),stfarbe=(112,58,36),schaft=3.2,flicken=.2); f.knie('stahl',(.46,.62,.86),farbe=(150,142,130))
    for v,W in((1,'LW'),(-1,'RW')): o=f.o[W]; f.dazu(beid([[(o[0]+x+r*math.cos(t),o[1]+v*.09+r*.98*math.sin(t),z) for t in np.linspace(-1.3,1.3,7)] for z,r,x in((3.55,.74,.05),(2.6,.76,.0),(1.35,.64,-.10))],'blech',(o[0],o[1],2.4),farbe=(142,126,104),niet=.4,rost=.5),W)
    # Mieder aus Kesselblech
    f.schale(f.hz+.95,f.sz-.62,.12,'blech',-95,95,farbe=(150,132,104),niet=.40,rost=.55,naht=(.5,)); f.gurt(r=.20,b=.5,farbe=(60,42,32)); f.gurt(f.hz+.05,.26,.34,(96,60,38),0); f.band(-60,-170,f.hz+.2,f.hz+.35,'nietgurt',.22,.34,kn='BECKEN')
    # linker Arm im Mantelaermel, rechter Arm aus Stahl
    f.arm(1,'leder',farbe=M_,lang=1.,hand='leder',handfarbe=(58,42,34),dick=1.12,weit=1.12,unter='leder',unterfarbe=M_,handg=1.08); f.arm(-1,'leder',farbe=(74,50,38),lang=.5,hand='stahl',handfarbe=(150,140,126),dick=1.05,unter='stahl',unterfarbe=(128,118,106),handg=1.16)
    a,b,h,A,H,d,e1,e2=f.achse(-1); E=f.o[b]; f.dazu([dreh(E-d*.02,d,[(0,.42),(.05,.66),(.5,.66),(.55,.56),(1.3,.50),(1.35,.62),(1.65,.60),(1.7,.44)],'messing',12,nietring=(.22,)),kugel(E,(.62,.56,.62),'stahl',10,5)]+[s for q in(1,-1) for s in rohr_(E+d*.2+e1*.62*q,H-d*.10+e1*.50*q,.10,'stahl',6)],b); f.dazu(rohr_(A+d*.7+(0,0,.72),E-d*.3+(0,0,.66),.13,'messing',7)+[ringband(A+d*q,d,.74,.24,'blech',12,farbe=(120,112,98)) for q in(.7,1.75)],a)
    # Mantel: Schulterstueck, hoher Kragen, Bahnen an Tuchknochen und Schenkeln
    f._sp([(f.hz+1.2,f.x-.06,0,.10,1.08,1.36,'BRUST'),(f.sz-.55,f.x-.06,0,.30,1.22,1.72,'BRUST'),(f.sz+.05,f.x-.05,0,.92,1.24,1.80,'BRUST'),(f.sz+.55,f.x-.04,0,.80,1.04,1.30,'BRUST'),(f.sz+.72,f.x-.02,0,.66,.80,.90,'BRUST')],'leder',n=18,farbe=M_)
    G=[[f.k+c((-.30-r*math.cos(t),r*1.05*math.sin(t),z+.35*math.cos(t))) for t in np.radians(np.linspace(-118,118,11))] for z,r in((-.55,.95),(.25,1.18),(1.05,1.42))]; f.dazu(beid(G,'leder',tuple(f.k),innen='leder',farbe=M_),'BRUST'); f.dazu([seil([q+(0,0,.02) for q in G[-1]],.09,'messing',5)],'BRUST')
    rn=np.random.default_rng(11); CL=lambda w:('BONE_CLOTH_06','BONE_CLOTH_01') if w<152 else ('BONE_CLOTH_05','BONE_CLOTH_02') if w<208 else ('BONE_CLOTH_04','BONE_CLOTH_03')
    W=np.linspace(84,276,17); G=[];K=[]; T=((.75,1.18,1.34,0,0),(.05,1.28,1.46,.05,0),(-1.0,1.50,1.95,.85,1),(-2.4,1.70,2.25,1.65,1),(-4.3,1.90,2.60,2.50,2),(-6.0,2.05,2.85,3.00,2))      # Ruecken in einem Stueck, Saum tief eingerissen
    for i,(z,rx,ry,zur,st) in enumerate(T): G.append([(f.x-zur+rx*math.cos(rad_(w))*(1+.08*math.cos(w*.22*math.pi)*(i>1)),ry*math.sin(rad_(w)),f.hz+z+((1.5 if j in(5,11) else 0)-(-1)**j*rn.uniform(.1,.55) if i==5 else 0)) for j,w in enumerate(W)]); K.append([K_('BECKEN' if st==0 else CL(w)[st-1]) for w in W])
    G=c(G); K=c(K); f.dazu(beid(G,'tuch',(f.x-1,0,f.hz-2),K=K,farbe=M_,flicken=.12,oel=.9),'BECKEN')
    for a_,b_ in((1,4),(7,10),(13,16)): n_=c((math.cos(rad_(W[(a_+b_)//2])),math.sin(rad_(W[(a_+b_)//2])),.1)); f.dazu(beid(G[2:5,a_:b_]+n_*.07,'team',('dir',*n_),K=K[2:5,a_:b_]),'BECKEN')      # drei Streifen in Spielerfarbe
    f.lappen(92,268,1.5,M_,'leder',n=11,weit=.30,zacken=.12,seed=2,aus=.12)
    for v,sd in((1,2),(-1,6)):                                                      # vorn offen, folgt den Schenkeln
        W=np.linspace(28,88,6); G=[]
        for i,(z,r) in enumerate(((.75,1.0),(.1,1.08),(-1.2,1.24),(-2.7,1.42),(-4.4,1.60))): G.append([(f.x+1.12*r*math.cos(rad_(w)),v*1.36*r*math.sin(rad_(w)),f.hz+z-(rn.uniform(-.6,.6) if i==4 else 0)) for w in W])
        f.dazu(beid(G,'tuch',(f.x,0,f.hz-2),K=c([[K_('BECKEN')]*6]*2+[[K_('LS' if v>0 else 'RS')]*6]*3),farbe=M_,flicken=.12,oel=.9),'BECKEN')
    # linke Schulter: Stapel aus Kesselplatten mit Dornen, rechte Schulter Tuch in Spielerfarbe
    A=f.o['LO']
    for y,r,fb in((1.02,.98,(150,132,104)),(.52,1.10,ROSTROT),(.0,1.22,(116,108,96))): f.dazu(beid([[A+(r*1.05*math.sin(t),y+q-.06,r*math.cos(t)+.02) for q in(-.34,0,.36)] for t in np.linspace(-1.4,1.4,9)],'blech',tuple(A),farbe=fb,niet=.34,rost=.55),'LO')
    f.dazu([dreh(A+(x,y,z),(x*.6,.35,1),[(0,.17),(.85,.02)],'stahl',6,farbe=(176,166,150)) for x,y,z in((-.5,.2,1.02),(0,.2,1.18),(.5,.2,1.02),(-.3,.8,.98),(.3,.8,.98))],'LO')
    A=f.o['RO']; f.dazu([kugel(A+(0,-.12,.10),(1.00,.92,.90),'team',12,4,-15,90)],'RO'); f._sp([(f.sz+.30,f.x,0,1.10,1.24,1.46,'BRUST'),(f.sz+.62,f.x,0,1.06,1.16,1.22,'BRUST'),(f.sz+.92,f.x+.04,0,.86,.92,.94,'BRUST'),(f.sz+.94,f.x+.04,0,.60,.62,.64,'BRUST')],'team',n=16)
    P=[f.o[f'BONE_CLOTH_0{i}'] if f'BONE_CLOTH_0{i}' in f.o else f.M[K_(f'BONE_CLOTH_0{i}')][:3,3] for i in(7,8,9)]; p0=c((f.x-1.0,.55,f.sz+.65)); G=[[p+(0,y*b_,.0) for y in(-1,0,1)] for p,b_ in zip([p0]+P,(.35,.60,.72,.80))]; f.dazu(beid(G,'team',('dir',0,0,1),K=c([[K_('BRUST')]*3]+[[K_(f'BONE_CLOTH_0{i}')]*3 for i in(7,8,9)])),'BRUST')     # wehendes Tuch
    # Kopf: Gesicht mit Russband, Schutzbrille auf der Stirn, Maehne aus Filzstraehnen
    HA=(176,58,28); f.kopf(russ=.92,haar=HA,mund=(150,40,34),narbe=1,auge=(120,190,170)); f.ringe([(1.10,-.26,.40,.78,.86),(1.50,-.14,.70,.96,.88),(1.90,-.12,.80,.96,.80),(2.30,-.16,.52,.70,.54),(2.44,-.18,.03,.03,.03)],'haar',farbe=HA)
    f.ringe([(1.66,-.06,.88,1.00,.88),(1.94,-.07,.86,1.00,.86)],'leder',farbe='dunkel')
    for v in(1,-1): f.dazu([dreh(f.kp(.62,v*.36,1.98),(1,v*.25,.45),[(0,.38),(.22,.36),(.30,.40),(.40,.30)],'messing',11),scheibe(f.kp(.93,v*.44,2.12),(1,v*.25,.45),.31,'glas',11,farbe=(90,190,170),dichte=1.5)],'KOPF')
    r=np.random.default_rng(5)
    L_=[(x,y) for x,Y in((.45,(-.36,.0,.36)),(.05,(-.62,-.22,.22,.62)),(-.40,(-.74,-.38,.0,.38,.74)),(-.72,(-.60,-.2,.2,.60))) for y in Y]
    for i,(x,y) in enumerate(L_):                                                   # Maehne: steigt auf, faellt nach hinten ueber Kragen und Kessel
        o=f.kp(x,y,2.22-.55*y*y-.42*max(0,-x)**1.5); h_=(1.25+.35*x-.5*abs(y))*r.uniform(.85,1.15); z_=(3.3-1.1*(x+.7))*r.uniform(.85,1.15); q=[o-(0,0,.25),o+(-.10,y*.25,h_*.55),o+(-.75,y*.55,h_*.80),o+(-1.55-.2*x,y*.95,h_*.35),o+(-2.05-.2*x,y*1.25,h_*.2-z_*.40)]; fb=HA if i%3 else (212,92,42); f.dazu(locke(q,.30,.10,farbe=fb),'KOPF')
        if i%4==1: f.dazu([ringband(c(q[3]),c(q[4])-c(q[3]),.24,.24,'messing',6,d=.05)],'KOPF')
    # Druckluftkessel: genieteter Kessel, Manometer, Ventilrad, Schornstein
    m=f.ruecken(f.sz-1.5)-(1.10,0,0); f.dazu([dreh(m-(0,0,1.75),(0,0,1),[(0,.25),(.10,.70),(.40,.94),(.42,1.02),(.62,1.02),(.64,.95),(2.50,.95),(2.52,1.02),(2.72,1.02),(2.74,.95),(3.05,.72),(3.25,.30),(3.27,.05)],'blech',16,farbe=(164,84,46),nietring=0,niet=.42,rost=.65,naht=(.5,)),dreh(m+(-.10,.42,1.15),(-.25,.25,1),[(0,.20),(1.5,.20),(1.52,.30),(1.72,.30),(1.74,.18)],'stahl',9,farbe=(96,86,78),rost=.5,rille=.3),scheibe(m+(-.10,.42,1.15)+ein((-.25,.25,1))*1.73,(-.25,.25,1),.20,'schwarz',9),dreh(m+(-.90,0,.25),(-1,0,.1),[(0,.12),(.14,.12),(.15,.46),(.30,.46)],'messing',12),scheibe(m+(-1.205,0,.28),(-1,0,.1),.42,'tacho',14,dichte=1.5),ringband(m+(0,0,-.70),(0,0,1),.96,.50,'team',16,blech=1,d=.05)],'BRUST')
    f.dazu(zahnrad(m+(-.15,-.42,1.72),(-.1,-.2,1),.40,8,.10,'messing')+rohr_(m+(-.05,-.35,1.25),m+(-.15,-.42,1.7),.08,'messing',6)+[s for v in(1,-1) for s in rohr_(m+(.2,v*1.0,-1.5),m+(.2,v*1.0,1.2),.11,'messing',7)],'BRUST'); f.band(35,150,f.sz-.2,f.sz-1.2,'leder',.17,.16,farbe='dunkel')
    f.dazu(beutel(f.huelle(f.hz-.1,74,.42),(.5,.75,.95),(96,60,38),74)+schluessel(f.huelle(f.hz-.2,-52,.44),1.7,matrix(-52)),'BECKEN')
    f.waffe(nietenkanone()); f.leitung([m+(.0,-.95,-.9),m+(.35,-1.75,-1.3),(f.x-.1,-1.95,f.hz+1.2)],(-3.25,0,-.36),.17,farbe=(60,52,48),n=7); return f
ALLE={'JSISCHW':schweisser,'JSIPLUEN':pluenderer,'JSIPLUENF':lambda:pluenderer('UIRGRD_F_SKL'),'JSIHARP':harpunier,'JSIROST':mutter_rost}
POSE={'JSISCHW':('UIWRKR_STA',0),'JSIPLUEN':('UIRGRD_ATA',3),'JSIPLUENF':('UIRGRD_F_FDP2',30),'JSIHARP':('UITUNF_STA',0),'JSIROST':('UIHERO_STA',0)}
