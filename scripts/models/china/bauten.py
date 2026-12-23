"""Die zwoelf Gebaeude Chinas; jeder General hat ein eigenes Bauwerk (anderer Grundriss, andere Koerper, anderer Umriss), nur
Tore, Parkplaetze, Dock- und Feuerpunkte liegen bei allen, wo das Original sie hat. Nur Formen; Ausgabe: bauten_aus.py.

      C  Kaiserstadt/Volkspalast   P  Schwerindustrie/Festung   I  Grosse Mauer/Hofhaeuser    N  weisse Atomanlage
  CC  Grosse Halle des Volkes      Bunkerturm, Geschuetzkuppel  Festung mit Innenhof          Ringanlage mit Leitwarte
  BA  Hofhaus mit Hoefen           Panzerblock mit Scharten     Tulou-Rundhaus                Wohnroehren
  WF  Werkpalast                   Hochofenwerk                 drei Hallen mit Stufengiebeln Tonnenhalle
  AF  Ziegeldachhangars, Pagode    gepanzerte Unterstaende      Gewoelbe in Erdwaellen        Wellendach, Pilzturm
  PC  Tor des Himmlischen Friedens Stahltribuene mit Stern      Passfestung mit Trommelturm   Rundbau mit Schirmen
  SC  Kornspeicher                 Containerhafen, Bockkran     Markthof                      Kugeltanks, Hochregal
  PP  Kohlekraftwerk               Turbinenhalle                Staudamm mit Windraedern      Reaktorkuppeln
  BU  Trommelturm                  Panzerkuppel                 Wachturm der Grossen Mauer    Ringbunker
  GC  Pavillon                     Panzerschild                 Zinnenring                    Kugelturm
  ST  Pagode                       Gittermast                   Glockenturm                   Sendenadel
  IC  Glaspagode                   Rechenbunker, Antennenwand   Funkhof mit Masten            Perlenturm
  NM  Himmelsaltar                 Panzerplatten-Silo           Bergfestung                   (Atomsilo der MIRV, nur Anbauten)

bau(n,f) -> Bau mit .S Stuecke | .wand Aussenwaende (x,y,lx,ly,z,h,Tore,Neigung) fuer Panzerplatten | .platz [(x,y,z)] Stellen fuer
Dachposten/Reaktorkern | .teile {Name: dict(S,knochen={Name:(Punkt,Eltern)},anim={Name:(Bilder,{Knochen:[(Kanal,Werte)]})})}
bewegliche Zusatzmodelle | .licht Lampen (x,y,z,Radius,Farbe) | .rauch Schornsteine | .fest (x,y,Radius) bleibt beim Einsturz stehen"""
from bauten_teile import *; import stil
BAU=('CommandCenter','Barracks','WarFactory','Airfield','PropagandaCenter','SupplyCenter','PowerPlant','Bunker','GattlingCannon','SpeakerTower','InternetCenter','NuclearMissileLauncher')
KURZ=dict(zip(BAU,('CC','BA','WF','AF','PC','SC','PP','BU','GC','ST','IC','NM')))
MASS=dict(CC=(60,63,36),BA=(36,44,30),WF=(57,61,30),AF=(83,76,25),PC=(33,57,40),SC=(52,47,30),PP=(27,34,40),BU=(16,16,20),GC=(8,8,20),ST=(6,6,51),IC=(50,50,36),NM=(45,55,64))
W0=dict(farbe=(146,134,110)); G0=dict(farbe=(132,124,112)); KALK=dict(farbe=(196,190,172))
def qa(ax,g): h=math.radians(g)/2; return tuple(math.sin(h)*q for q in ax)+(math.cos(h),)
def klapptor(B,name,x,y,b,h,bilder=60):
    """Tor, das nach innen unter die Decke klappt"""
    B.teile[name]=dict(S=an(kiste((x-.2,y,h/2+.3),(.5,b,h),'tuer',seiten='Xx',n=6 if b<20 else 9)+kiste((x-.2,y,h/2+.3),(.5,b,h),'dunkel',seiten='yYzZ',dichte=.5),'TOR01'),knochen={'TOR01':((x-.4,y,h+.3),None)},anim={'A':(bilder,{'TOR01':[('Q',[qa((0,1,0),86*min(1,i/(bilder-1))) for i in range(bilder)])]})})
def boeschung(B,x,y,lx,ly,z,h,n,tor=(),st='backstein',dicht=True,k=W0,oben='stein',zin=True):
    """Festungskoerper: schraege Mauern, Laufgang, Zinnen"""
    for s,(a,b,o) in seiten_(x,y,lx,ly).items(): aa,t=rechts_(o); B.S.append(viereck(c((*a,z)),c((*b,z)),c((*b,z+h))-aa*n-t*n,c((*a,z+h))-aa*n+t*n,st,(*o,.1),glatt=False,**k)); B.S+=kiste(c((*auf_(a,b,.5,1)[0],z+.8))+aa*.2,(1.0,np.linalg.norm(c(b)-c(a))+1,1.6),'stein',math.degrees(math.atan2(aa[1],aa[0])))
    X,Y=lx/2-n,ly/2-n; B.S+=flach_(x-X,y-Y,x+X,y+Y,z+h,oben)
    if zin: B.S+=zinnen([(x-X,y-Y),(x+X,y-Y),(x+X,y+Y),(x-X,y+Y),(x-X,y-Y)],z+h,2.3,1.1,schritt=3.1,**k)
    B.wand.append((x,y,lx,ly,z,h,tuple(tor),n))
def flaggen(B,*P): 
    for x,y,h in P: B.S+=flagge(x,y,.3,h)
def lampen(B,*P):
    for p in P: lampe(B,p[0],p[1],*(p[2:] or (9,)))
# ================================================================ Kommandozentrale
def _cc(B,form_,**k): halle(B,-48,3.5,39.4,29,20.5,24,17.8,form_,**k); klapptor(B,'T',3.48,39.41,24,17.6,90)
def _radar(B,x,y,z,r,st='hell'):
    B.teile['R']=dict(S=an(rohr((x,y,z-4),(x,y,z+3),1.0,'stahl',10)+kiste((x,y,z+3),(2.6,3.6,1.6),'grau')+schuessel((x+1.5,y,z+4.5),r,(1,0,.55),st),'RADAR'),knochen={'RADAR':((x,y,z),None)},anim={'A':(60,{'RADAR':[('Z',[-12*(1-i/59)**2 for i in range(60)])]}),'L':(150,{'RADAR':[('Q',[qa((0,0,1),360*i/150) for i in range(150)])]})})
def CC_C(B):
    S=B.S; hof(B,59,61.5); _cc(B,'walm',dachh=7.5); palast(B,-15,-19,52,70,19,9,sockel=3.4,halle='X',treppen='X',tor=(('X',.5,15,10),),stock=2); torflaeche(B,11.2,-19,10,9.5,text='指挥部')
    S+=[t for v in(-1,1) for t in loewe(27,-19+v*13,(1,0),1.7)]; mauer(B,[(56,-59),(56,-34)]); mauer(B,[(56,-4),(56,21)]); mauer(B,[(56,-59),(-20,-59)]); bogen(B,54,-19,13,15); flaggen(B,(44,-46,24),(44,-41,24),(44,-36,24)); lampen(B,(40,-29),(40,-9),(48,16),(30,58,10,(0,-1)),(-6,58,10,(0,-1))); kisten(B,30,14,5,seed=3); S+=q_(-48,22,.3,5,5,28,'rotwand')+q_(-48,22,28.3,6.4,6.4,.9,'zierband'); _radar(B,-48,22,29,6.5)
    for v in(-1,1): banner(B,4.4,39.4+v*13.2,18,1.8,12)
    B.platz=[(38,8,.3),(38,-52,.3)]
def CC_P(B):
    S=B.S; hof(B,59,61.5,'strasse'); _cc(B,'bunker',W='graugruen')
    S+=bastion(-14,-18,66,76,.3,13,4,platten=6)+bastion(-14,-18,50,58,13.3,11,3,'graugruen',platten=5)+bastion(-14,-18,34,38,24.3,9,3,oben='sand',platten=4); B.wand.append((-14,-18,38,46,.3,12,(('X',.5,18,10),),2)); S+=traufe(-14,-18,52,60,22.6)+geschuetzkuppel(-14,-18,33.3,10,(1,0),2)+[t for v in(-1,1) for t in geschuetzkuppel(14,-18+v*24,13.5,4.6,(1,0),2)]+q_(-20,-18,33,1.4,1.4,11,'orange')+grossstern(-20,-18,47,3)
    for v in(-26,-13,13,26): S+=[t for z,x in((18.5,9.8),) for t in kiste((x,-18+v*.8,z),(1.6,7,2.0),'schwarz')+kiste((x+.4,-18+v*.8,z+1.6),(2.4,8.4,.9),'orange')]; S+=geschuetz((16,-18+v,14.5),(23,-18+v,15.2),.45)
    torflaeche(B,18.4,-18,12,9,text='指挥部'); S+=kiste((17.4,-18,5),(6,15,9.6),'sand',platten=4); S+=grossstern(16.2,-18,20.5,3.0); S+=kran(-42,-53,.3,36,24,(1,.2))+kran(-44,20,.3,42,20,(.3,-1)); [S.extend(abluft(x,y,24.3,1.7,5)) for x,y in((-33,-38),(-33,2))]; leitung(B,[(-30,-45,14),(-30,-52,14),(-10,-56,10),(10,-56,4)],1.0,'orange'); tank_(B,38,-50,5,11); tank_(B,26,-53,4.4,9)
    mauer(B,[(56,-59),(56,-34)],5); mauer(B,[(56,-3),(56,21)],5); S+=[t for y in(-32,-5) for t in q_(55,y,.3,4,4,9,'graugruen')+geschuetzkuppel(55,y,9.3,2.4)]; flaggen(B,(40,-34,24),(40,-3,24)); lampen(B,(36,-29),(36,-7),(48,16),(30,58,10,(0,-1)),(-6,58,10,(0,-1))); kisten(B,34,12,5,seed=3); _radar(B,-38,39.4,21.5,6.5,'graugruen'); B.platz=[(38,6,.3),(44,-46,.3)]
def CC_I(B):
    S=B.S; hof(B,59,61.5); _cc(B,'zinnen',W='backstein')
    # Mauerring mit Innenhof
    X0,X1,Y0,Y1=-52,40,-58,18; g=9
    for x,y,lx,ly in((X0+g/2,(Y0+Y1)/2,g,Y1-Y0),(X1-g/2,Y0+17,g,34),(X1-g/2,Y1-12,g,24),((X0+X1)/2,Y0+g/2,X1-X0-g*2,g),((X0+X1)/2,Y1-g/2,X1-X0-g*2,g)): boeschung(B,x,y,lx,ly,.3,14,1.2)
    S+=[t for v in(-1,1) for t in q_(35.5,-15+v*9.5,.3,12,7,18,'backstein',**W0)]+q_(35.5,-15,12,12,14,6.3,'backstein','xXyYzZ',**W0); S+=zinnen([(29.5,-28),(41.5,-28),(41.5,-2),(29.5,-2),(29.5,-28)],18.3,2.0,1.0,**W0); haus(B,35.5,-15,9,20,7,18.3,sockel=.4,dachh=5.5,wand=False,ueber=3); S+=spruch(41.8,-15,15.2,13,2.4,'指挥部')+[t for v in(-1,1) for t in loewe(46,-15+v*8,(1,0),1.5)]; B.licht.append((48,-15,.5,11,(255,120,60)))
    turm(B,-46,-52,38,13); turm(B,34,-52,26,11); turm(B,-46,12,26,11)
    S+=pferdekopf(-14,-40,40,16,9,**KALK)+pferdekopf(-22,-5,32,14,9,**KALK); haus(B,-26,-22,20,14,16,sockel=1.4,dachh=7,treppen='X',wand=False,tor=(('X',.5,6,6),)); torflaeche(B,-15.8,-22,5,6)
    S+=[t for i in range(5) for t in kiste((8+i*3.4,-30,1.2),(2,3,1.8),'holz')]; flaggen(B,(4,-20,26),(4,-13,22),(50,-34,20),(50,4,20)); lampen(B,(14,-22),(14,-8),(50,-6),(52,18),(30,58,10,(0,-1))); kisten(B,20,4,6,seed=3,r=4); S+=saecke_([(47,-30),(54,-30),(54,-22)],.3,3,1.8)+saecke_([(47,0),(54,0),(54,-8)],.3,3,1.8); [banner(B,40.4,y,13,3,10) for y in(-44,-36,8)]; _radar(B,-38,40,21.5,6,'bronze'); B.platz=[(50,10,.3),(18,-6,.3)]
def CC_N(B):
    S=B.S; hof(B,59,61.5,'beton'); _cc(B,'tonne',dachh=9); x,y=-12,-20; R=36
    S+=ringbau(x,y,R,R-13,.3,10,'weiss',4.5,luecke=(-13,13))+[Stueck([[(x+(R+.15)*math.cos(q),y+(R+.15)*math.sin(q),z) for q in np.radians(np.linspace(16,344,40))] for z in(4.2,7.4)],'fenster',(x,y,5),n=30),Stueck([[(x+(R+.2)*math.cos(q),y+(R+.2)*math.sin(q),z) for q in np.radians(np.linspace(16,344,40))] for z in(1.4,2.6)],'warn',(x,y,5))]
    S+=zyl(x,y,17,.3,8,'weiss',28)+kuppel(x,y,17,8,17,'hell',28,platten=4)+zyl(x,y,17.4,6.4,8.2,'warn',28)+zyl(x,y,17.2,3.4,4.8,'uran',28)+leucht((x,y,24),5,2)+[t for a in range(6) for t in band_((x+17*math.cos(a*1.047+.52),y+17*math.sin(a*1.047+.52),6),(x+25*math.cos(a*1.047+.52),y+25*math.sin(a*1.047+.52),6),3.4,'hell')]
    S+=[t for i in range(12) for t in Stueck_rippe(x,y,17.15,8,17,i*30)]; tx,ty=-44,10; S+=zyl(tx,ty,4.2,.3,34,'weiss',18,3.0)+[dreh((tx,ty,32),(0,0,1),[(0,3),(3,9),(3.2,9.4)],'hell',20),dreh((tx,ty,35.2),(0,0,1),[(0,9.2),(3.4,8.6)],'schirm',20)]+zelt(tx,ty,11.4,38.6,4,16,auf=.7,spitze=False)+antenne(tx,ty,42,12)+zyl(tx,ty,4.3,14,16,'warn',18)
    torflaeche(B,x+R+1,y,10,9,text='指挥部'); S+=q_(x+R-3,y,.3,8,18,10,'weiss','xyYZ')+q_(x+R-3,y,10.2,9,19,1.2,'gold'); S+=[t for a in(-34,-26) for t in leucht((40,a,.3),6,1.5)]+[t for v in(-14,-6) for t in leucht((40,v,.3),6,1.5)]
    mauer(B,[(56,-59),(56,-34)]); mauer(B,[(56,-6),(56,21)]); tank_(B,42,-50,5,8); flaggen(B,(46,-44,24),(46,-4,24)); lampen(B,(48,-30),(48,-10),(48,16),(30,58,10,(0,-1)),(-6,58,10,(0,-1))); _radar(B,-14,39.4,30.5,6.5); B.platz=[(40,8,.3),(30,-52,.3)]
def Stueck_rippe(x,y,r,z,h,a):
    q=np.linspace(0,1.45,7); e=c((math.cos(math.radians(a)),math.sin(math.radians(a)),0)); P=[c((x,y,z))+e*r*math.cos(t)+(0,0,h*1.02*math.sin(t)) for t in q]; return [t for p,w in zip(P,P[1:]) for t in rohr(p,w,.32,'grau',5,enden=False)]
# ================================================================ Kaserne: Ausgang (-6,-24.4) nach +x
def BA_C(B):
    S=B.S; hof(B,35,43); k=dict(form_='sattel'); haus(B,-22,10,20,58,14,sockel=2.6,tor=(('X',.5,9,8),),treppen='X',halle='X',dachh=8,**k); torflaeche(B,-11.8,10,7,8,text='兵营'); halle(B,-30,-4,-26,22,13,13,10.5,'walm',dachh=6); haus(B,14,34,34,14,10,sockel=1.6,dachh=5.5,fenster='xXy',**k)
    S+=loewe(4,-15,(1,0),1.3)+loewe(4,-37,(1,0),1.3); mauer(B,[(33,-41),(-4,-41)]); mauer(B,[(33,-41),(33,-36)]); mauer(B,[(33,-13),(33,26)]); bogen(B,33,-24.4,11,13,text='团结力量'); mauer(B,[(8,-11),(8,3)],3.4); mauer(B,[(8,16),(8,26)],3.4)
    S+=rohr((20,8,.3),(20,8,7),.3,'holz',6)+zelt(20,8,4,6.5,2.6,6,auf=.7)+[dreh((20,8,1.6),(0,0,1),[(0,.3),(.3,1.5),(3.4,1.6),(3.8,.2)],'gold',14)]+q_(20,8,.3,6,6,1.2,'marmor'); flaggen(B,(26,-6,22),(26,0,20)); lampen(B,(4,-12,8),(24,-13,8)); kisten(B,26,20,4,seed=7,r=3); B.platz=[(16,-6,.3),(26,14,.3) if 0 else (18,20,.3)]
def BA_P(B):
    S=B.S; hof(B,35,43,'strasse'); halle(B,-30,-4,-25.5,24,17,13,10.5,'bunker')
    S+=bastion(-6,13,56,46,.3,9,1.6,platten=5)+bastion(-10,13,44,38,9.3,8,1.6,'graugruen',platten=4)+bastion(-16,13,26,28,17.3,7,1.4,'sand',platten=4); B.wand.append((-6,13,36,28,.3,8,(('X',.5,12,8),),1))
    for z,x,Y in((5.2,21.6,(-4,30)),(13,11,(-1,6,20,27)),(20.6,-3.4,(4,13,22))): S+=[t for y in Y for t in kiste((x,y,z),(1.2,6,1.3),'schwarz')+kiste((x+.4,y,z+1.1),(2.2,7,.7),'orange')]
    S+=kiste((22,13,4.6),(3.4,13,8.6),'sand',platten=3)+traufe(-6,13,58,48,8.6,2.8)+traufe(-10,13,46,40,16.6,2.8)+dach(-16,13,29,31,24.1,7,auf=2.2); torflaeche(B,23.8,13,8,7.5,text='兵营'); S+=[t for y in(-7,33) for t in abluft(-22,y,9.3,1.4,8)]+mast(-28,38,.3,34,1.8,'orange',.7)+antenne(-28,38,34,7)
    S+=[t for i in range(4) for t in kiste((10+i*6,-37,2),(4.4,8,3.4),'graugruen',platten=2)+kiste((10+i*6,-37,3.9),(4.8,8.4,.4),'orange')]; mauer(B,[(33,-42),(-2,-42)],5); mauer(B,[(33,-9),(33,-3)],5); bogen(B,33,-24.4,11,12,text='团结力量'); flaggen(B,(28,-2,22),(28,38,20)); lampen(B,(6,-13,8),(26,-13,8)); B.platz=[(12,-12.5,.3) if 0 else (30,2,.3) if 0 else (12,-7 if 0 else 13,9.3 if 0 else 17.3 if 0 else 9.3),(29,38,.3)]; B.platz=[(28.5,31,.3),(28.5,-5,.3)]
def BA_I(B):
    S=B.S; hof(B,35,43); x,y=-3,13; R=29
    S+=ringbau(x,y,R,R-9,.3,19,'putzc',5,luecke=(-12,12),ueber=2.6)+[Stueck([[(x+(R+e)*math.cos(q),y+(R+e)*math.sin(q),z) for q in np.radians(np.linspace(12,348,40))] for z,e in((.3,.9),(4,.6),(4.1,.05))],'stein',(x,y,5))]
    for z in(9.5,14.2): S+=[wandteil(*[(x+(R+.0)*math.cos(math.radians(a+d)),y+(R+.0)*math.sin(math.radians(a+d))) for d in(-2.6,2.6)],z,z+2.6,'gitterfenster',(math.cos(math.radians(a)),math.sin(math.radians(a))),vor=.12,n=1) for a in range(24,340,15)]+[Stueck([[(x+(R-9-w)*math.cos(q),y+(R-9-w)*math.sin(q),z-1.2+u) for q in np.radians(np.linspace(14,346,36))] for w,u in((0,0),(1.8,0),(1.8,1.2))],'holz',('gegen',x,y,z+3))]
    S+=ringbau(x,y,13,8,.3,6,'backstein',2.6,luecke=(-20,20),ueber=1.2,n=24,**W0); haus(B,x-1,y,8,8,8,sockel=1.2,dachh=5,wand=False,ueber=2,fenster='')
    S+=q_(x+R-4.5,y,.3,10,14,21,'backstein',**W0)+zinnen([(x+R-9.5,y-7),(x+R+.5,y-7),(x+R+.5,y+7),(x+R-9.5,y+7),(x+R-9.5,y-7)],21.3,2,.9,**W0)+haus_(B,x+R-4.5,y,7,10,6,21.3); torflaeche(B,x+R+.8,y,8,8.5,text='兵营'); halle(B,-30,-4,-25.5,22,12,13,10.2,'zinnen')
    turm(B,28,-37,26,8); mauer(B,[(24,-41),(-28,-41)],5.4); S+=loewe(4,-14.5 if 0 else -36.5,(1,0),1.2)+saecke_([(33,-14),(33,-6),(26,-6)],.3,3,1.8); flaggen(B,(31,-10,20)); lampen(B,(8,-37,8),(33,2,8),(33,26,8)); [banner(B,x+R*math.cos(a)+.6*math.cos(a),y+R*math.sin(a)+.6*math.sin(a),17,3,11,(math.cos(a),math.sin(a))) for a in(-.55,.55)]; kisten(B,31,37,3,seed=7,r=2.5); B.platz=[(12,-34,.3),(30.5,-2 if 0 else 34,.3)]
    B.wand.append((x-1,y,40,40,.3,18,(),0)) if 0 else B.wand.append((-17,-25.5,26,22,.3,12,(('X',.5,13,10),),0))
def haus_(B,x,y,lx,ly,h,z,**k): haus(B,x,y,lx,ly,h,z,sockel=.4,wand=False,ueber=2.4,**{'dachh':4.6,**k}); return []
def BA_N(B):
    S=B.S; hof(B,35,43,'beton'); halle(B,-30,-4,-25.5,22,12,13,10.5,'tonne',dachh=6)
    # drei gestapelte Wohnroehren auf Pfeilern, davor Kuppeln
    for z,X in((7,(-24,-12,0)),(17.6,(-18,-6)),(28.2,(-12,))):
        for x in X:
            S+=[dreh((x,-6,z),(0,1,0),[(-1.4,3),(0,5.6),(44,5.6),(45.4,3)],'weiss',20),scheibe((x,-7.4,z),(0,-1,0),3,'fenster',16,fen=1),scheibe((x,39.4,z),(0,1,0),3,'fenster',16,fen=1)]+[dreh((x,y,z),(0,1,0),[(0,5.75),(1.4,5.75)],st,20) for y,st in((0,'warn'),(33,'gold'))]
            for v in(1,-1): S.append(Stueck([[(x+v*5.7*math.cos(q),y,z+5.7*math.sin(q)) for y in(4,31)] for q in(-.05,.4)],'fenster',('dir',v,0,.2),n=7))
    S+=[t for x in(-24,-12,0) for y in(2,17,32) for t in q_(x,y,.3,7,3,3,'beton')]+[t for x in(16,) for y in(6,26) for t in zyl(x,y,8,.3,4,'weiss',20)+kuppel(x,y,8,4,7,'hell',20)+zyl(x,y,8.1,2.2,3.4,'uran',20)+zyl(x,y,8.2,3.8,4.6,'gold',20)]+band_((10,16,3.6),(4,16,3.6),3.4,'hell'); torflaeche(B,24.4,6,4.6,5,text=None); S+=spruch(24.6,16,5,10,2.4,'兵营')+[t for y in(11.6,20.4) for t in rohr((24.4,y,.3),(24.4,y,6.4),.4,'weiss',6)]
    turm(B,28,-37,28,6.5); mauer(B,[(24,-42),(-2,-42)]); mauer(B,[(33,-12),(33,38)]); bogen(B,33,-24.4,11,12,text='团结力量'); flaggen(B,(28,-8,22)); lampen(B,(8,-12,8),(27,36,8)); S+=[t for x in(6,12,18) for t in leucht((x,-38,.3),4,1.2)]; B.platz=[(16,-6 if 0 else 38,.3),(20,-8,.3)]
# ================================================================ Waffenfabrik: Tore (21.4,-42..-12.6), Reparaturplatz (31,37), Kran (48.7,23.8)
def _wf(B,form_,h=20,by=46,**k):
    zt=halle(B,-46,21.4,-27.3,by,h,29.4,16.5,form_,**k); n=60; S=[]; K={}; A_={}
    for kn,y,v in(('DOOR01',-34.68,-1),('DOOR02',-19.9,1)): S+=an(kiste((21.2,y,8.5),(.6,14.7,16.4),'tuer',seiten='Xx',n=5)+kiste((21.2,y,8.5),(.6,14.7,16.4),'dunkel',seiten='yYzZ',dichte=.5),kn); K[kn]=((21.4,y,.44),None); A_[kn]=[('Y',[v*12.6*(.5-.5*math.cos(math.pi*i/(n-1))) for i in range(n)])]
    B.teile['T']=dict(S=S,knochen=K,anim={'A':(n,A_)}); S=B.S; f=stil.A
    S+=flach_(12,20,51,58,.42,'beton',dichte=.8)+q_(31.5,20.4,.3,39,.8,.5,'warn')+[t for x in(12.4,50.6) for t in q_(x,39,.3,.8,38,.5,'warn')]+flach_(25,28,38,46,.5,'gitter')
    for x in(14,49): S+=q_(x,56,.3,2.4,2.4,1.2,W_('sockel'))+saeule(x,56,1.5,7,.6)+(laterne(x,56,10.5,1.0) if f in'CI' else leucht((x,56,8.6),1.6,.6)); B.licht.append((x,53,.55,12,(255,120,60) if f in'CI' else (200,225,255)))
    bx,by_=48.7,23.8; st={'C':'rot','P':'orange','I':'holz','N':'weiss'}[f]; F=q_(bx,by_,.3,4,4,1.6,'beton')+(q_(bx,by_,1.9,2.2,2.2,19,'warn' if f in'CP' else 'weiss') if f!='I' else mast(bx,by_,1.9,19,1.4,'holz')); d=c((-.62,.78,0)); e=c((.78,.62,0)); a=c((bx,by_,23.2)); L=22; arm=[dreh((bx,by_,20.9),(0,0,1),[(0,1.7),(1,1.7)],'stahl',12)]+q_(bx,by_,21.9,3,3,2.6,'fenster')+(zelt(bx,by_,3.2,24.5,2.2,4,auf=.7,spitze=False) if f in'CI' else q_(bx,by_,24.5,3.6,3.6,.5,st))
    for v in(-.8,.8): arm+=rohr(a+e*v,a+d*L+e*v,.22,st,5)
    arm+=rohr(a+(0,0,2.6),a+d*L*.96+(0,0,.6),.2,'stahl',5)+[t for i in range(10) for t in rohr(a+d*L*i/10+e*(-.8 if i%2 else .8),a+d*L*(i+1)/10+e*(.8 if i%2 else -.8),.12,'stahl',4,enden=False)]+kiste(a-d*4,(3,2.4,2.2),'beton',128)+rohr(a-d*5,a,.4,'stahl',5)+rohr(a+d*17,a+d*17-(0,0,9),.08,'schwarz',4)+kiste(a+d*17-(0,0,9.6),(1.4,1.4,1.2),'warn')
    B.teile['K']=dict(S=F+an(arm,'KRAN'),knochen={'KRAN':((bx,by_,21),None)},anim={'A':(240,{'KRAN':[('Q',[qa((0,0,1),26*math.sin(2*math.pi*i/240)) for i in range(240)])]})}); B.platz=[(38,-52,.3),(42,8,.3)]; lampen(B,(30,-50),(30,-4)); return zt
def WF_C(B):
    S=B.S; hof(B,56,60); _wf(B,'walm',dachh=7,h=19); haus(B,-12,-27.3,44,26,7,23,sockel=.6,dachh=7,wand=False,ueber=3); S+=spruch(22.8,-27.3,18.0 if 0 else 17.9,30,2.6,'生产第一'); haus(B,-30,26,34,46,15,sockel=2,dachh=7,treppen=''); torflaeche(B,-12.6,28,12,10,text='工厂'); schornstein(B,2,8,38,2.8); schornstein(B,2,16,32,2.4); B.rauch=[(2,8,38.6)]
    S+=loewe(28,-48,(1,0),1.5)+loewe(28,-6.5,(1,0),1.5); bogen(B,50,-27.3,24,17,text='为人民服务'); mauer(B,[(54,-58),(-20,-58)]); flaggen(B,(48,-50,22)); kisten(B,4,30,4,seed=11,r=3); [banner(B,22.2,-27.3+v*18.8,15,2.6,11) for v in(-1,1)]
def WF_P(B):
    S=B.S; hof(B,56,60,'strasse'); _wf(B,'shed',h=20,dachh=5); S+=spruch(22.8,-27.3,19.0,30,3.2,'钢铁长城'); hochofen(B,-33,40,44,7); S+=band_((-6,50,2),(-30,41,40),2.4)+[t for y in(18,26) for t in zyl(-46 if 0 else -45,y,3.4,.3,26,'graugruen',14,platten=3)+kuppel(-45,y,3.4,26.3,3,'orange',14)]; S+=q_(-20,14,.3,40,16,13,'sand','xXyY',platten=4)+shed(-20,14,40,16,13.3,4,2); B.wand.append((-20,14,40,16,.3,13,(),0)); [schornstein(B,x,y,h_,2.3) for x,y,h_ in((-10,30,44),(-2,30,40),(6,30,36))]; B.rauch=[(-10,30,44.6),(-33,40,50)]
    leitung(B,[(-33,30,30),(-33,22,30),(-20,22,20),(-20,14,17)],1.2,'orange'); S+=[t for x in(-36,-20,-4,12) for t in rohr((x,-55,.3),(x,-50,15),.7,'orange',6)]; tank_(B,2,46,5,12); mauer(B,[(54,-58),(18,-58)],5); S+=kiste((-46,-54,3),(8,8,5.6),'holz')+q_(-30,-55,.3,14,6,3,'betond'); flaggen(B,(48,-50,22)); kisten(B,36,2,4,seed=11,r=3)
def WF_I(B):
    S=B.S; hof(B,56,60); _wf(B,'keins',h=17.5,W='backstein')
    # drei Schiffe mit Stufengiebeln ueber der Halle
    for y in(-42.6,-27.3,-12): S+=pferdekopf(-12.3,y,67,15.2,1.2,z=17.4,dh=6.4,**W0)
    S+=spruch(23.0,-27.3,19.4,26,2.4,'为人民服务')+pferdekopf(-28,14,36,18,13,**KALK)+pferdekopf(-28,36,36,18,13,**KALK); B.wand.append((-28,25,36,40,.3,12,(),0)); torflaeche(B,-9.2 if 0 else -8.9,14,8,9,text='工厂'); torflaeche(B,-8.9,36,8,9); schornstein(B,-6,51,42,3.2); B.rauch=[(-6,51,43)]
    boeschung(B,15,-55.5,68,8,.3,8,1); turm(B,46,-55,24,9); turm(B,-50,-54,32,10); S+=saecke_([(32,-6),(44,-6),(44,2)],.3,3,1.8)+saecke_([(32,-48),(44,-48)],.3,3,1.8)+[t for i in range(4) for t in rohr((-50,2+i*2.2,1.3),(-34,2+i*2.2,1.3),1.0,'holz',8)]; kisten(B,8,28 if 0 else 14,5,seed=2,r=3); flaggen(B,(52,-40,22),(52,-14,22)); [banner(B,22.2,-27.3+v*18.8,15,2.6,11) for v in(-1,1)]
def WF_N(B):
    S=B.S; hof(B,56,60,'beton'); _wf(B,'tonne',h=11,by=44,dachh=20) if 0 else _wfN(B); x,y=-28,33; S+=zyl(x,y,16,.3,12,'weiss',28)+[dreh((x,y,12.3),(0,0,1),[(0,16),(6,9),(7,9)],'dachziegel',28)]+zyl(x,y,9,19,23,'fenster',24)+kuppel(x,y,9.4,23,5,'hell',24)+zyl(x,y,16.2,8.6,10.2,'warn',28)+zyl(x,y,16.1,4,5.2,'uran',28)+leucht((x,y,28),4,1.3); B.wand.append((x,y,23,23,.3,9,(),0)); torflaeche(B,x+16.4,y,8,8,text='工厂'); [S.extend(q) for q in(kugel(2,46,8,6.4,'hell'),kugel(2,31,8,6.4,'hell'))]; S+=[t for y_ in(46,31) for a in range(6) for t in rohr((2+6.2*math.cos(a),y_+6.2*math.sin(a),.3),(2+6.2*math.cos(a),y_+6.2*math.sin(a),8),.35,'grau',5)]+[dreh((2,y_,7.4),(0,0,1),[(0,6.6),(1.2,6.6)],'warn',20) for y_ in(46,31)]
    leitung(B,[(2,24,8),(2,16,8),(-12,16,8),(-12,24,8)],.9,'hell'); schornstein(B,2,6,30,2.2); B.rauch=[(2,6,30.6)]; mauer(B,[(54,-58),(-40,-58)]); flaggen(B,(48,-50,22)); S+=[t for x_ in(30,36,42) for t in leucht((x_,4,.3),5,1.4)]
def _wfN(B):
    _wf(B,'flach',h=17.2,by=36); S=B.S; S+=tonne(-12.3,-27.3,69,46,3,27,'weiss','x',None,'gold',16)
    for u in(1,-1):        # Stirnseite: Bogen ueber dem Tor, verglast
        x=-12.3+u*34.4; q=np.linspace(0,math.pi,17); S.append(Stueck([[(x,-27.3+min(23,max(-23,23*math.cos(a))),17.6) for a in q],[(x,-27.3+23*math.cos(a),max(17.6,3+27*math.sin(a))) for a in q]],'fenster',('dir',u,0,0),glatt=False,uv=('y','z'),n=9))
    S+=[t for v in(1,-1) for t in q_(-12.3,-27.3+v*23.2,.3,70,1.4,3.4,'warn')]+spruch(22.4,-27.3,23,16,2.8,'质量第一')+[t for v in(1,-1) for t in viereck_seite(21.4,-27.3+v*18,-27.3+v*22.8,.3,17.6)]
def viereck_seite(x,y0,y1,z0,z1): return [viereck((x,y0,z0),(x,y1,z0),(x,y1-(y1-y0)*.18,z1*.55),(x,y0,z1),'weiss',(1,0,0),glatt=False)]
# ================================================================ Flugplatz
TORE=(8.89,-20.14,-48.57)
def _af(B,boden='strasse'):
    S=B.S; S+=flach_(-82,-74,82,75,.3,boden,dichte=.45)
    for y in(-49.56,-19.95,9.75): S+=[viereck((-39,y-9.5,.42),(81.5,y-9.5,.42),(81.5,y+9.5,.42),(-39,y+9.5,.42),'piste',(0,0,1),dichte=.75)]
    S+=[viereck((-23,24,.42),(-4,24,.42),(-4,50,.42),(-23,50,.42),'beton',(0,0,1),dichte=.75),scheibe((46.46,55,.44),(0,0,1),16.4,'heli',28,dichte=.8)]+[t for x in(8,30,52,74) for y in(-62,-35,-5,24) for t in leucht((x,y,.3),.5,.45)]
    for nm,y in zip('ABC',TORE): klapptor(B,nm,-38.9,y,26.4,18.4,75)
    lampen(B,(20,30,10),(66,34,10),(24,70,10)); B.platz=[(18,60,.3),(72,40,.3)]
def _hangar4(B,form_,h=17,**k):
    """vierter Stellplatz oben: offen nach -y"""
    q=Bau(); halle(q,-9,13,0,29,h,26,14.6,form_,**k); wende(q.S,(0,0,0),-90)
    for s in q.S: s.P=s.P+(-13.5,62,0)
    B.S+=q.S; B.wand.append((-13.5,60,29,22,.3,h,(('y',.5,26,14.6),),0))
def AF_C(B):
    S=B.S; _af(B,'hof'); [halle(B,-79,-38.6,y,28.6,20.2,26.4,18.6,'walm',dachh=7,ueber=1.6,wand=i!=1) for i,y in enumerate(TORE)]; _hangar4(B,'sattel',dachh=6); S+=[t for y in TORE for t in spruch(-37.2,y,21.4 if 0 else 20.4,9,1.6,'空军')]; x,y=-57,54; haus(B,x,y,34,32,11,sockel=2.6,dachh=5,treppen='X',halle='X',tor=(('X',.5,8,8),)); torflaeche(B,x+17.2,y,6,7,text='机场'); pagode(B,x,y,8,34,4,12.,sockel=False); mauer(B,[(80,73),(8,73)]); tank_(B,72,64,4.6,9); flaggen(B,(-32,38,24),(-32,33,22)); kisten(B,8,56,4,seed=9,r=3)
def AF_P(B):
    S=B.S; _af(B); [halle(B,-80,-38.6,y,27.6,22,26.4,18.6,'flach' if 0 else 'bunker') for y in TORE]
    for y in TORE: S+=kiste((-40.5,y,22.6),(7,27,2.4),'orange',platten=4)+[scheibe((-36.9,y,22.4),(1,0,0),1.7,'sterngold',18)]+[t for v in(-7,0,7) for t in abluft(-62,y+v,22.3,1.3,2.4)]
    _hangar4(B,'bunker',h=18); x,y=-58,54; S+=bastion(x,y,34,34,.3,11,3,platten=5)+bastion(x,y,20,20,11.3,8,2,'graugruen')+mast(x,y,19.3,16,3.4,'orange',2.4)+vieleck(x,y,4.5,35,36,'grau',8,8)+vieleck(x,y,8,36,40,'fenster',8,8.6,fen=2)+zelt(x,y,12.4,40,7,8,auf=1.6)+traufe(x,y,36,36,10.6,2.4)+schuessel((x+12,y-12,15),4,(1,-.3,.6),'graugruen'); torflaeche(B,x+17.4,y,8,8,text='机场'); S+=kiste((x+15,y,5),(4,12,9.6),'sand',platten=3); S+=geschuetzkuppel(8,66,3.3,3.6,(1,.3))+zyl(8,66,5,.3,3.3,'graugruen',16)
    mauer(B,[(80,73),(16,73)],5); [tank_(B,72,q,4.8,8) for q in(64,53)]; leitung(B,[(72,58.5,3),(66,58.5,3)],.6,'orange'); flaggen(B,(-32,38,24)); 
def AF_I(B):
    S=B.S; _af(B,'hof')
    for i,y in enumerate(TORE):       # Ziegelgewoelbe im Erdwall
        halle(B,-78,-38.6,y,27.8,19.6,26.4,18.6,'keins',W='backstein',wand=i!=1); S+=tonne(-59,y,42,28.6,17,11,'tarnnetz' if i==1 else 'backstein','x','backstein','stein',**({} if i==1 else W0)); S+=spruch(-37.7,y,23.6,9,2.2,'空军')
    q=np.linspace(0,1,9); S+=[Stueck([[(-81.5+u*0+(0 if t<1 else 6),-64+90*s,.3+t*13*(.8+.2*math.sin(s*17))) for s in q] for t in(0,.5,1)],'boden' if 'boden' in stil.EXTRA else 'sandsack',('dir',-1,0,.6))] if 0 else []
    for v,yy in((-1,-63),(1,23.5)): S+=saecke_([(-78,yy),(-42,yy)],.3,5,3)
    _hangar4(B,'sattel',h=15.6,dachh=6,W='holz'); turm(B,-70,48,44,15); S+=pferdekopf(-50,56,26,22,11,**KALK); torflaeche(B,-36.0,56,7,7.6,text='机场'); S+=[t for x in(8,16) for y in(52,64) for t in kiste((x,y,3),(6,8,5.4),'holz')+sattel(x,y,6,8,5.7,2.4,giebel='holz',ueber=.8,auf=.5)]; B.platz=[(72,40,.3),(24,46,.3)]
    boeschung(B,48,73 if 0 else 72.4,66,4.6,.3,6,.6,zin=True); turm(B,76,66,22,8); kisten(B,72,54,6,seed=4,r=4); flaggen(B,(-32,40,24),(-32,34,22)); S+=saecke_([(66,34),(80,34)],.3,3,1.8)
def AF_N(B):
    S=B.S; _af(B,'beton'); [halle(B,-78,-38.6,y,28.4,19.6,26.4,18.6,'keins',wand=i!=1) for i,y in enumerate(TORE)]
    s=np.linspace(-65,25,37); z=lambda y:21.4+4.6*abs(math.cos((y-9)*math.pi/29))  # ein Wellendach ueber alle drei Hallen
    G=lambda e:[[(x,y,z(y)+e+(0 if x<-40 else 1.4)+(3 if x<-80 else 0)*0) for y in s] for x in(-82,-60,-42,-33)]; S+=[Stueck(G(1.1),'dachziegel',('dir',0,0,1)),Stueck(G(0),'hell',('dir',0,0,-1),dichte=.5),Stueck([[(-33,y,z(y)+1.4+e) for y in s] for e in(0,1.1)],'warn',('dir',1,0,0)),Stueck([[(-82,y,z(y)+e) for y in s] for e in(-3,1.1)],'weiss',('dir',-1,0,0))]+[viereck((-82,q,18),(-38,q,18),(-38,q,z(q)+1.2),(-82,q,z(q)+1.2),'weiss',(0,v,0)) for q,v in((-64.8,-1),(24.8,1))]+[t for y in(-63,-34.3,-5.6,23.4) for t in rohr((-35,y,.3),(-35,y,z(y)+1.6),.8,'weiss',10)]+[Stueck([[(-38.4,y,19.6) for y in s],[(-38.4,y,z(y)+.6) for y in s]],'fenster',('dir',1,0,0),n=18)]
    q=Bau(); halle(q,-9,13,0,29,15,26,14.4,'tonne',dachh=6); wende(q.S,(0,0,0),-90)
    for t in q.S: t.P=t.P+(-13.5,62,0)
    S+=q.S; B.wand.append((-13.5,60,29,22,.3,15,(('y',.5,26,14.4),),0)); x,y=-57,52; S+=[dreh((x,y,.3),(0,0,1),[(0,7),(4,5),(30,3.2),(36,4.2),(41,11)],'weiss',24),dreh((x,y,41.3),(0,0,1),[(0,11),(4.6,10.4)],'fenster',24,fen=1),dreh((x,y,45.9),(0,0,1),[(0,12),(1,12),(3.4,5),(4,1)],'dachziegel',24),dreh((x,y,39.8),(0,0,1),[(0,9.6),(1.4,11.2)],'uran',24)]+antenne(x,y,49.5,11)+zyl(x,y,16,.3,6,'weiss',28)+[dreh((x,y,6.3),(0,0,1),[(0,17),(.8,17),(2.4,5)],'gold' if 0 else 'hell',28)]+zyl(x,y,16.1,2,4.6,'fenster',28)+[dreh((x,y,16),(0,0,1),[(0,4.4),(2,4.25)],'warn',20)]; torflaeche(B,x+16.4,y,6,5.4,text=None)
    S+=kugel(72,64,7,5.6,'hell')+zyl(72,64,3,.3,3,'beton')+[dreh((72,64,6.4),(0,0,1),[(0,5.75),(1.2,5.75)],'warn',20)]; mauer(B,[(80,73),(8,73)]); flaggen(B,(-32,38,24)); B.fest=[(x,y,8)]
# ================================================================ Propagandazentrum: Tor (13,44) nach +x
def _pc(B,form_,h=15.5,**k): halle(B,-26,12.96,43.4,21,h,16.4,13.4,form_,**k); klapptor(B,'T',12.96,43.4,16.4,13.2,60)
def torbogen(B,x,y,b,h,z=.4,e=1.2):
    q=np.linspace(0,math.pi,13); P=lambda e,dx:[(x+dx,y+u,v) for u,v in[(b/2+e,z)]+[((b/2+e)*math.cos(a),h-b/2+(b/2+e)*math.sin(a)) for a in q]+[(-b/2-e,z)]]; B.S+=[Stueck([P(0,.1),[(p[0],y,z) for p in P(0,.1)]],'tuer',('dir',1,0,0),glatt=False,uv=('y','z'),dichte=1.2),Stueck([P(e,.5),P(0,.5)],'gold' if stil.A=='C' else 'stein',('dir',1,0,0),glatt=False),Stueck([P(e,.5),P(e,-.6)],'stein',(x,y,h/2),dichte=.6)]
def PC_C(B):
    S=B.S; hof(B,32,56); x,y,h=-9,-9,15; boeschung(B,x,y,34,66,.3,h-.3,1.6,(('X',.5,30,15),),'rotwand',k={},oben='marmor',zin=False); S+=q_(x,y,h-1.4,32.2,64.2,1.3,'zierband','xXyY')+gelaender([(5.8,-40),(5.8,22),(-23.8,22),(-23.8,-40),(5.8,-40)],h,1.7); X=6.6
    for yy,b,hh in((0,8.6,10),(-11.5,6.4,8),(11.5,6.4,8)): torbogen(B,X+1.0,y+yy,b,hh)
    haus(B,x-1,y,22,50,11,h,sockel=1.0,dachh=4.4,wand=False,ueber=3.2); haus(B,x-1,y,14,38,5,h+13.6,sockel=.4,dachh=6.4,wand=False,ueber=3.4,auf=2.4); S+=[dreh((X-.1,y,12.4),(1,0,.1),[(0,2.6),(.5,2.6),(.7,2.2)],'gold',24),scheibe((X+.5,y,12.4),(1,0,.1),2.2,'sternrot',24)]
    for v in(-1,1): S+=spruch(X+.3,y+v*16.5,12.2,19,2.3,'为人民服务' if v<0 else '团结力量'); [banner(B,X+.9,y+v*q,10.6,2.6,8.4) for q in(18.5,23,27.5)]; S+=loewe(17,y+v*7,(1,0),1.5)+saeule(24,y+v*13,.3,17,.8,'marmor')+q_(24,y+v*13,17.3,3.8,1.2,1,'marmor')+loewe(24,y+v*13,(1,0),.6,z=18.3)
    _pc(B,'walm',dachh=6); _tuten(B,[(5,y+q,h) for q in(-25,-17,17,25)]); mauer(B,[(30,-54),(-20,-54)]); lampen(B,(24,-49),(24,13)); flaggen(B,(27,-44,22),(27,-40,24),(27,-36,22)); B.platz=[(20,-32 if 0 else 24,.3),(8,-49,.3)]
def _tuten(B,P,r=1.5): 
    for x,y,z in P: B.S+=lautsprecher((x-.4,y,z+3.2),(1,0,.1),r)+rohr((x-1.2,y,z),(x-1.2,y,z+3.4),.25,'stahl',5)
def PC_P(B):
    S=B.S; hof(B,32,56,'strasse'); _pc(B,'flach',h=17,W='graugruen')
    for i in range(7): S+=q_(-9+0*i-2.0*i,-12,.3+i*2.4,38-4*i,60-2*i,2.4,'sand' if i%2 else 'graugruen','xXyYZ',platten=4)+q_(-9-2*i+19-2*i-.3,-12,.3+i*2.4+2.0,.7,60-2*i,.5,'orange')     # Stahltribuene
    B.wand.append((-9,-12,38,60,.3,5,(),0)); S+=q_(-24,-12,17,6,44,20,'sand','xXyYZ',platten=5)+[t for v in(-21,-7,7,21) for t in q_(-21,-12+v,.3,3,2.4,40,'graugruen')]+[wandteil((-21,-32),(-21,8),20,34,'wandbild',(1,0),vor=.2,dichte=1.4)]
    S+=[t for v in(-1,1) for t in viereckturm(20,-12+v*15,26)]; S+=q_(6,-12,9,7,16,3.4,'graugruen',platten=3)+spruch(9.7,-12,10.8,14,2.4,'钢铁长城'); S+=dach(-23,-12,14,52,40.2,6,auf=2.4)+q_(-23,-12,45.6,2,2,3,'orange')+grossstern(-23,-12,52.6,4.6); _tuten(B,[(-15.6,-12+v,14) for v in(-20,-14,14,20)],2.2); [S.extend(abluft(-22,q,17.3,1.5,6)) for q in(37,50)]
    S+=[t for v in(-24,24) for t in kran(-24,-12+v,.3,30,14,(1,.2*np.sign(v)))][:0]; mauer(B,[(30,-54),(-20,-54)],5); lampen(B,(26,-48),(26,14)); flaggen(B,(28,-32,20),(28,8,20)); B.platz=[(20,24,.3),(16,-48,.3)]
def viereckturm(x,y,h): return q_(x,y,.3,5,5,2,'warn')+q_(x,y,2.3,3.4,3.4,h,'graugruen',platten=3)+q_(x,y,h+2.3,4.4,4.4,1,'orange')+[dreh((x,y,h+3.3),(0,0,1),[(0,1.6),(1.4,2.4),(1.6,2.0)],'orange',10),dreh((x,y,h+4.8),(0,0,1),[(0,1.8),(2,1.3),(4,.05)],'glut',10)]
def PC_I(B):
    S=B.S; hof(B,32,56); _pc(B,'zinnen',W='backstein',h=15)
    boeschung(B,-6,-22,40,34,.3,19,2.4,(('X',.5,14,14),)); torbogen(B,13.2,-22,9,11.5); S+=spruch(12.7,-22,15.4,12,2.4,'万里长城'); zz=haus(B,-6,-22,26,20,8,19.3,sockel=.6,dachh=3.4,wand=False,ueber=3); haus(B,-6,-22,19,14,6,zz+2.4,sockel=.3,dachh=3,wand=False,ueber=2.8); haus(B,-6,-22,12,9,5,zz+10.4,sockel=.3,dachh=5.4,wand=False,ueber=2.8,auf=2.2)    # dreistoeckiger Turm auf der Passfestung
    haus(B,-14,14,28,24,13,sockel=3,dachh=8,form_='sattel',treppen='X',tor=(('X',.5,18,9),),wand=True); S+=kiste((.6,14,4.4),(3,18,.6),'holzrot')+[wandteil((.2,5.6),(.2,22.4),4.4,11.6,'wandbild',(1,0),vor=.1,dichte=1.3)]+[dreh((4.5,9,5),(1,0,.3),[(0,1.7),(.6,2.1),(2.2,2.1),(2.8,1.7)],'rot',16),scheibe((7.2,9,5.8),(1,0,.3),1.7,'lautsprecher' if 0 else 'putzc',16)]    # Buehne mit Trommel
    S+=[t for v in(-1,1) for t in loewe(19,-22+v*7,(1,0),1.5)]; [banner(B,14.4-.8,-22+v,13,3,10) for v in(-13,-9.4,9.4,13)]; mauer(B,[(30,-54),(-26,-54)],5.6); turm(B,-26,-49,30,8); _tuten(B,[(9,-36,19.3),(9,-8,19.3),(9,38,15.3) if 0 else (6,50,15.3)]); lampen(B,(26,-46),(26,-4)); flaggen(B,*((28,-40+i*5,20+i%2*3) for i in range(4))); S+=saecke_([(20,-2),(27,-2),(27,6)],.3,3,1.8); B.platz=[(20,25,.3),(16,-48,.3)]
def PC_N(B):
    S=B.S; hof(B,32,56,'beton'); _pc(B,'tonne',h=13.8,dachh=8); x,y=-6,-16
    for z0,z1,r,dx in((.3,9,23.5,0),(11,21,19,-2),(23,34,14.5,-4)):    # drei versetzte Scheiben
        S+=zyl(x+dx,y,r,z0,z1,'weiss',32,oben='betond')+[dreh((x+dx,y,z1),(0,0,1),[(0,r+1.8),(1.6,r+1.8),(1.6,r-1)],'gold' if z0>1 else 'warn',32),dreh((x+dx,y,z1),(0,0,1),[(0,r),(0,r+1.8)],'hell',32,ref=('dir',0,0,-1))]
        a=np.radians(np.linspace(-52,52,14)); S.append(Stueck([[(x+dx+(r+.35)*math.cos(q),y+(r+.35)*math.sin(q),z) for q in a] for z in(z0+1.6,z1-1.2)],'schirm' if z0>1 else 'fenster',(x+dx,y,z0),dichte=1.2,n=10)); S.append(Stueck([[(x+dx+(r+.3)*math.cos(q),y+(r+.3)*math.sin(q),z) for q in np.radians(np.linspace(60,300,26))] for z in(z0+4,z0+6)],'uran',(x+dx,y,z0)))
        if z0>1: S+=zyl(x+dx,y,r*.7,z0-2,z0,'dunkel',24)
    B.wand.append((x,y,33,33,.3,8,(),0)); S+=spruch(x+22 if 0 else 18.2,y,6.4,9,2.4,'安全生产')+zelt(x-4,y,16,35.6,5,16,auf=.9,spitze=False)+[dreh((x-4,y,39),(0,0,1),[(0,3),(6,1.6),(24,.3)],'weiss',12)]+[dreh((x-4,y,39+q),(0,0,1),[(0,2.6),(.8,2.6)],'rot',12) for q in(7,12)]
    S+=[t for v in(-1,1) for t in kugel(23,y+v*15,3.6,3.2,'uran',14)+zyl(23,y+v*15,2.6,.3,1.2,'grau',14)]; _tuten(B,[(14,-32,9.3),(14,0,9.3)],1.8); mauer(B,[(30,-54),(-20,-54)]); lampen(B,(26,-46),(26,18)); flaggen(B,(28,-24,22),(28,-8,22)); B.platz=[(18,24,.3),(14,-48,.3)]
# ================================================================ Nachschublager: Durchfahrt in der Mitte, Ausfahrt +x
def SC_C(B):
    S=B.S; hof(B,51,46); halle(B,-46,-6,.85,34,19,24,14,'walm',dachh=8,text='供应'); bogen(B,44,.85,20,15,text='生产第一')
    for q in(-31,33):
        for x in(-34,-13,10,31): r=9.4; S+=vieleck(x,q,r*1.08,.3,1.8,'marmor',12,oben='marmor')+zyl(x,q,r*.86,1.8,13,'putzc',20)+zyl(x,q,r*.88,4,6,'rotwand',20)+zyl(x,q,r*.88,11.2,12.8,'zierband',20)+zelt(x,q,r*1.12,12.8,6.4,12,auf=.6)+[scheibe((x+r*.87,q,8.6),(1,0,0),1.9,'sternrot',16)]    # runde Kornspeicher
    B.wand.append((-34,-31,13,13,.3,12,(),0)); mauer(B,[(48,-43),(48,-18)]); mauer(B,[(48,19),(48,43)]); lampen(B,(20,-14),(20,16)); kisten(B,2,-19 if 0 else -17.4,3,seed=8,r=2); flaggen(B,(42,-22,22),(42,24,22)); [banner(B,-5.2,v,15,2.6,10) for v in(-13.6,15.3)]; B.platz=[(43,-34,.3),(43,36,.3)]
def SC_P(B):
    S=B.S; hof(B,51,46,'strasse'); halle(B,-46,-6,.85,34,19,24,14,'shed',text='供应'); r=np.random.default_rng(4)
    for q,n in((-24,4),(-31,4),(-38,3),(34,3),(41,3)):
        for i in range(n):
            for z in range(int(r.integers(1,4))): x=-38+i*17.5+(17 if n==3 and q<0 else 0); S+=kiste((x,q,3.2+z*5.4),(15,5.6,5.2),('graugruen','orange','sand','braun','grau')[int(r.integers(0,5))],platten=2.2,seiten='xXyYZ')+[wandteil((x+7.5,q-2.7),(x+7.5,q+2.7),.7+z*5.4,5.6+z*5.4,'tor',(1,0),vor=.06)]
    # Bockkran ueber dem Stapel
    for x in(6,34): S+=[t for y in(-43.5,-17.5) for t in rohr((x-2.5 if x<9 else x+2.5,y,.3),(x,y,28),.8,'orange',8)+q_(x,y,.3,6,2.4,1.4,'warn')]+kiste((x,-30.5,28.6),(2.4,29,2.8),'orange')
    S+=[t for y in(-43.5,-17.5) for t in kiste((20,y,28.6),(30,1.8,2.2),'orange')]+kiste((22,-30,28.8),(32,3,2.4),'graugruen')+kiste((20,-30,26.4),(5,4.4,2.4),'fenster')+[t for a in(-3,3) for b in(-2,2) for t in rohr((20+a,-30+b,26),(20+a,-30+b,18.4),.1,'schwarz',4)]+kiste((20,-30,15.6),(13,5.6,5.2),'orange',platten=2.2)
    tank_(B,22,33,6.4,15); tank_(B,38,33,6.4,15); bogen(B,45,.85,20,15,text='生产第一'); leitung(B,[(22,26,3),(22,20,3),(4,20,3)],.7,'orange'); mauer(B,[(48,19),(48,43)],5); mauer(B,[(48,-43),(48,-16)],5); lampen(B,(20,-13),(20,15)); flaggen(B,(40,16,22)); B.platz=[(8,30,.3),(41,-33 if 0 else -11 if 0 else -36,.3)]; B.platz=[(8,30,.3),(44,24,.3)]
def SC_I(B):
    S=B.S; hof(B,51,46); halle(B,-46,-16,.85,32,14,24,12.6,'zinnen',W='backstein',text='供应')
    for x in(-34,-12,10,32): S+=pferdekopf(x,-33,18,20,8.5+(x%3),**(KALK if x%4 else W0))      # Ladenzeilen mit Stufengiebeln
    B.wand.append((-1,-33,84,20,.3,8,(),0)) if 0 else B.wand.append((-34,-33,18,20,.3,8,(),0)); S+=[t for x in(-34,-12,10,32) for t in kiste((x,-22,5),(15,3.6,.4),'banner',90*0)+[t for u in(-6,6) for t in rohr((x+u,-20.6,.3),(x+u,-20.6,5),.2,'holz',5)]+kiste((x,-21.4,1.4),(12,1.8,2.2),'holz')]
    for x,y in((-30,33),(-8,33),(14,33)): S+=[t for a in(-1,1) for b in(-1,1) for t in saeule(x+a*8,y+b*7,.3,8,.5)]+sattel(x,y,17,15,8.3,5,giebel='holz')+[t for i in range(3) for t in saecke_([(x-6,y-4+i*4),(x+6,y-4+i*4)],.3,2.6+i*.6,2.4)]       # offene Speicher voller Saecke
    turm(B,40,36,30,10); bogen(B,46,.85,20,14,text='为人民服务'); mauer(B,[(48,-43),(48,-18)],5.6); mauer(B,[(48,19),(48,28)],5.6); lampen(B,(20,-14),(20,16),(-4,18)); kisten(B,-6,17 if 0 else 19,4,seed=3,r=2.4); flaggen(B,(42,-16,20),(42,19,20)); B.platz=[(28,31,.3),(-10,-15.5,.3)]; B.platz=[(29,30,.3),(29,42 if 0 else 21,.3)]
def SC_N(B):
    S=B.S; hof(B,51,46,'beton'); halle(B,-46,-6,.85,32,17,24,14,'tonne',dachh=9,text='供应')
    S+=q_(-22,-33,.3,48,20,30,'weiss','xXyYZ')+[t for i in range(5) for z in(3,11,19) for t in [wandteil((2.1 if 0 else -45+i*9.4,-43),(-38+i*9.4,-43),z,z+6,'uran' if (i+z)%4==0 else 'hell',(0,-1),vor=.15),wandteil((-38+i*9.4,-23),(-45+i*9.4,-23),z,z+6,'uran' if (i+z)%3==0 else 'hell',(0,1),vor=.15)]]+q_(-22,-33,27.5,48.8,20.8,2,'warn','xXyY')+q_(-22,-33,30.3,50,22,1.2,'gold'); B.wand.append((-22,-33,48,20,.3,16,(),0)); S+=spruch(2.2,-33,22,14,3,'质量第一')   # Hochregallager
    S+=band_((2,-33,10),(20,-33,10),3.4,'hell')
    for x,y,r in((-34,33,9),(-12,33,9),(10,33,9),(32,33,9),(28,-32,10)): S+=kugel(x,y,r+3.2,r,'hell',22,platten=4)+[dreh((x,y,r+2.4),(0,0,1),[(0,r*1.015),(1.6,r*1.015)],'warn' if y>0 else 'uran',22)]+[t for a in range(8) for t in rohr((x+r*.96*math.cos(a*.785),y+r*.96*math.sin(a*.785),.3),(x+r*.96*math.cos(a*.785),y+r*.96*math.sin(a*.785),r+3.2),.4,'weiss',6)]+zyl(x,y,2.2,2*r+2.8,2*r+4.4,'gold',12,oben='grau')
    leitung(B,[(-34,33,23.4),(-12,33,23.4),(10,33,23.4),(32,33,23.4)],.6,'gold'); mauer(B,[(48,-43),(48,-18)]); mauer(B,[(48,19),(48,43)]); bogen(B,44,.85,20,14,text='质量第一'); lampen(B,(20,-14),(20,16)); flaggen(B,(42,-20,22)); B.platz=[(43,-28,.3),(4,-17.5,.3)]
# ================================================================ Kraftwerk
def _umspann(B,x,y,n=3,d=8.5):
    f=stil.A; S=B.S
    for i in range(n): q=y+i*d; S+=q_(x,q,.3,6,5,.8,'betond')+q_(x,q,1.1,4.4,3.6,4,'graugruen' if f!='N' else 'hell')+kiste((x+2.5,q,3),(.6,3.2,3),'kuehler',seiten='xXyYZ')+[dreh((x-.6,q+v*1.2,5.1),(0,0,1),[(0,.35),(.4,.6),(.6,.3),(1.0,.55),(1.2,.3),(1.6,.5),(2.2,.12)],'stein' if f!='N' else 'uran',7) for v in(-1,0,1)]
    y1=y+(n-1)*d; X=x+4.6; S+=[t for q in(y,y1) for t in mast(X,q,.3,14,.7,'stahl',.3)+rohr((X,q-2.4,12.6),(X,q+2.4,12.6),.2,'stahl',4)]+[t for v in(-1.9,0,1.9) for t in rohr((X,y+v,12.4),(X,y1+v,12.4),.07,'schwarz',4,enden=False)]
def PP_C(B):
    S=B.S; hof(B,26.5,33.5); kuehlturm(B,-9.5,9.5,14.5,40); B.rauch=[(-9.5,11,40),(-9.5,8,40)]; haus(B,-8,-21,30,18,13,sockel=2,dachh=7,tor=(('X',.5,7,7),)); torflaeche(B,7.4,-21,6,7); schornstein(B,14,26,34,2.4); S+=band_((21,14,2),(14.5,-14,12) if 0 else (6,-14,12),2.4,'rot')+[dreh((19,17,.3),(0,0,1),[(0,6.4),(2,4.6),(4,2),(4.6,.05)],'dunkel',14)]; _umspann(B,17,-29); mauer(B,[(-24,32),(8,32)],3.8); pagode(B,21,29,3,14,2); lampen(B,(12,2,8)); banner(B,7.6,-27.4,11,2.2,8); banner(B,7.6,-14.6,11,2.2,8); flaggen(B,(22,4,18)); B.platz=[(12,-5 if 0 else 6 if 0 else -6,.3),(20,8,.3)]
def PP_P(B):
    S=B.S; hof(B,26.5,33.5,'strasse'); S+=q_(-8,-2,.3,34,44,18,'sand','xXyY',platten=5)+shed(-8,-2,34,44,18.3,5,4); B.wand.append((-8,-2,34,44,.3,18,(('X',.3,9,9),),0)); torflaeche(B,9.2,-11,8,9); [schornstein(B,x,27,h,2.6) for x,h in((-20,44),(-10,44),(0,44),(10,44))]; B.rauch=[(-10,27,44.6),(0,27,44.6)]
    S+=[t for y in(4,14) for t in [dreh((9,y,4.6),(1,0,0),[(0,3.6),(5,3.6),(5.4,2.8),(9,2.8),(9.4,3.4),(13,3.4),(13.6,1)],'graugruen',16,platten=3)]+[dreh((x,y,4.6),(1,0,0),[(0,3.8),(.8,3.8)],'orange',16) for x in(10,18.6)]+q_(15.5,y,.3,14,5,1.6,'betond')]; leitung(B,[(12,4,8),(12,4,12),(8,4,12)],.9,'orange'); S+=[t for y in(-18,-2,14) for t in rohr((-27+.6,y,.3),(-25,y,17),.8,'orange',6)]+spruch(9.3,8,15.4,18,2.6,'安全生产'); _umspann(B,17,-29,3,8); S+=q_(-14,-28,.3,18,7,9,'graugruen')+zyl(-14,-28,1,9,9.4,'glut') ; flaggen(B,(22,24,18)); lampen(B,(14,-6,8)); B.platz=[(20,-4 if 0 else 21,.3) if 0 else (-2,-28,.3),(21,20,.3)]
def PP_I(B):      # Wind- und Sonnenkraftwerk: drei drehende Windraeder, Sonnenfelder auf gemauerten Stufen, Maschinenhaus mit Pferdekopfgiebeln
    S=B.S; hof(B,26.5,33.5); windrad_(B,1,-17,21,.3,44,16,(1,-.12),10,1,90); windrad_(B,2,-19,-6,.3,35,12.5,(1,-.12),55,1,64); windrad_(B,3,3,28.5,.3,27,9,(1,-.12),85,1,48)
    S+=pferdekopf(-6,-23,26,15,11,**KALK); torflaeche(B,7.4,-23,6,7.4,text='安全'); B.wand.append((-6,-23,26,15,.3,11,(('X',.5,6,7.6),),0)); banner(B,7.6,-28.4,9.6,1.8,6.4); banner(B,7.6,-17.6,9.6,1.8,6.4)
    for i,x in enumerate((-7,3,13,23)):      # Sonnenfelder, nach vorn geneigt
        z=(3-i)*1.5+.3; y0,y1=-8,(18 if i>0 else 12); m=(y0+y1)/2; l=y1-y0
        if i<3: S+=q_(x,m,.3,9.6,l+2,z-.3,'backstein','xXyYZ',**W0)
        for v in range(3 if i else 2): n=3 if i else 2; w=l/n-1; q=y0+(v+.5)*l/n; S+=[viereck((x+3.4,q-w/2,z+1.2),(x+3.4,q+w/2,z+1.2),(x-2.6,q+w/2,z+4.8),(x-2.6,q-w/2,z+4.8),'solar',(.5,0,.86),glatt=False,dichte=1.3),viereck((x+3.4,q-w/2,z+1.1),(x-2.6,q-w/2,z+4.7),(x-2.6,q+w/2,z+4.7),(x+3.4,q+w/2,z+1.1),'grau',(-.5,0,-.86),glatt=False,dichte=.5)]+[t for u in(-w*.35,w*.35) for t in rohr((x-2.2,q+u,z),(x-2.2,q+u,z+4.4),.22,'stahl',5)+rohr((x+3,q+u,z),(x+3,q+u,z+1.3),.22,'stahl',5)]
    _umspann(B,18,-28,3,7); leitung(B,[(8,-12,1.2),(18,-12,1.2)],.5); mauer(B,[(-25.5,32.6),(-6,32.6)],3.4); lampen(B,(24,-9.6,8)); flaggen(B,(24,28,18)); S+=saecke_([(14,30),(20,30)],.3,2.4,1.5); B.platz=[(15,25,.3),(9.5,-13.5,.3) if 0 else (25,22,.3)]
def PP_N(B):
    S=B.S; hof(B,26.5,33.5,'beton'); reaktor(B,-10,17,13,16); reaktor(B,-10,-15,13,16); B.rauch=[(17,24,26),(17,22,25)]; S+=[dreh((17,23,.3),(0,0,1),[(a*26,7.6*b) for a,b in((0,1),(.3,.8),(.65,.62),(.85,.62),(1,.68))],'weiss',20),scheibe((17,23,24),(0,0,1),4.8,'wasser',16),dreh((17,23,25),(0,0,1),[(0,5.2),(1.4,5.5),(1.4,4.6)],'warn',20),dreh((17,23,9),(0,0,1),[(0,6.7),(1.6,6.5)],'gold',20)]
    S+=q_(-10,1,.3,18,8,12,'weiss')+q_(-10,1,12.3,19,9,1.2,'gold')+[wandteil((-1,-2.6),(-1,4.6),6,10,'schirm',(1,0),vor=.1)]; torflaeche(B,-.9,1,5,5); [leitung(B,[(3,v,4),(10,v,4),(10,1+v*.1,4)],.9,'uran') for v in(17,-15)]; S+=[t for x in(12,17) for y in(-2,4) for t in leucht((x,y,.3),7,1.6)]; _umspann(B,17,-29,3,8); mauer(B,[(-24,32.4),(8,32.4)],4) ; lampen(B,(22,10,8)); flaggen(B,(23,14,18)); B.wand.append((-10,1,18,8,.3,12,(('X',.5,5,5),),0)); B.platz=[(6,-3 if 0 else -26 if 0 else 8.5,.3),(6,-6.5,.3)]
# ================================================================ Bunker: Feuerpunkte z=7,7 bei Radius 11
def _scharten(B,g,e,z=7.5,X=(-6.6,0,6.6),st=None,seiten='xXyY'):
    for s,(a,b,o) in seiten_(0,0,2*g,2*g).items():
        if s not in seiten: continue
        aa,t=rechts_(o); m=c((*auf_(a,b,.5,1)[0],0.)); d=math.degrees(math.atan2(aa[1],aa[0])); st=st or W_('saeule')
        for v in X: p=m-aa*(e-.12)+t*v+(0,0,z); B.S+=[viereck(p-t*1.7-(0,0,.9),p+t*1.7-(0,0,.9),p+t*1.7+(0,0,1.0),p-t*1.7+(0,0,1.0),'schwarz',tuple(aa),glatt=False)]+kiste(p+(0,0,1.3),(.9,4.6,.55),W_('kante'),d)+kiste(p-(0,0,1.2),(.9,4.4,.5),'stein' if stil.A in'CI' else 'grau',d)+[q for u in(-2,2) for q in kiste(p+t*u,(.8,.55,2.1),st,d)]
def _bulicht(B,x=16): B.licht.append((x,0,.95,8,(255,120,60) if stil.A in'CI' else (200,225,255)))
def BU_C(B):
    S=B.S; S+=q_(0,0,0,30,30,1.4,'marmor')+gelaender([(14.4,5),(14.4,14.4),(-14.4,14.4),(-14.4,-14.4),(14.4,-14.4),(14.4,-5)],1.4,1.3)+treppe(15,0,8,1.4,3,z0=0); haus(B,0,0,22,22,9,1.4,sockel=.3,dachh=3.6,tor=(('X',.5,5,5),),fenster='',ueber=3.6,wand=False); _scharten(B,11,.0,st='gold'); haus(B,0,0,13,13,6,13.4,sockel=.4,dachh=6.4,wand=False,ueber=3,auf=2.2); torflaeche(B,11.1,0,3.6,4.8,rahmen=False); S+=[t for v in(-1,1) for t in loewe(17.4 if 0 else 13.4,v*6.4,(1,0),.7,z=1.4)+laterne(12.6,v*3,6.0,.7)]; _bulicht(B); B.wand.append((0,0,22,22,1.7,8.6,(('X',.5,5,5),),0)); B.platz=[(12.4,12.4,1.4),(12.4,-12.4,1.4)]
def BU_P(B):
    S=B.S; S+=vieleck(0,0,17,0,1.2,'warn',8,16.4,oben='betond')+vieleck(0,0,15,1.2,6,'sand',8,12.8,platten=4)+vieleck(0,0,12.6,6,9.2,'schwarz',8,12.4)+vieleck(0,0,14.6,9.2,10.4,'orange',8,14.6)+[dreh((0,0,9.3),(0,0,1),[(0,12.6),(0,14.6)],'dunkel',8,ref=('dir',0,0,-1),glatt=False)]+zelt(0,0,16.4,10.2,4.6,8,auf=1.5,spitze=False)+vieleck(0,0,6,12,16.4,'graugruen',8,5.4,platten=2)+geschuetzkuppel(0,0,16,3.8,(1,0),2,'sand')[:8]+zelt(0,0,7.4,20.2,3.6,8,auf=1.1)+vieleck(0,0,4.4,18,20.3,'grau',8)+[t for i in range(8) for t in kiste((13.2*math.cos(i*math.pi/4+.3927),13.2*math.sin(i*math.pi/4+.3927),5.4),(3.2,1.6,8.4),'grau',i*45+22.5,platten=2)]+[t for i in range(1,8) for t in kiste((13.4*math.cos(i*math.pi/4),13.4*math.sin(i*math.pi/4),3.6),(1.0,5,3),'era' if 'era' in stil.EXTRA else 'graugruen',i*45,-20,platten=1.5)]
    torflaeche(B,14.2,0,4.4,4.6); S+=[t for v in(-1,1) for t in abluft(-6,v*7,12.4,.8,2)]; _bulicht(B); B.wand.append((0,0,20,20,1.2,5,(('X',.5,6,6),),.8)); B.platz=[(-9,-9,11.5) if 0 else (12,-12,.3),(12,12,.3)]
def BU_I(B):
    S=B.S; g,h,n=12.6,17,2.0; S+=q_(0,0,0,29,29,.9,'stein'); boeschung(B,0,0,2*g,2*g,.9,h-.9,n,(('X',.5,7,6),)); _scharten(B,g,n*(7.5-.9)/(h-.9),st='holzrot'); S+=[wandteil(tuple((c((*auf_(a,b,.5,1)[0],0.))-aa*1.55+t*(v-1))[:2]),tuple((c((*auf_(a,b,.5,1)[0],0.))-aa*1.55+t*(v+1))[:2]),12.4,14.6,'schwarz',o,vor=.1) for s,(a,b,o) in seiten_(0,0,2*g,2*g).items() for aa,t in(rechts_(o),) for v in(-5,0,5)]; torflaeche(B,g+.1,0,4.2,4.8); haus(B,-3,0,8,13,4.6,h,sockel=.3,dachh=4,wand=False,ueber=2,form_='sattel'); S+=saecke_([(16.2,-7),(16.2,-14),(8,-16)],.2,2.2,1.6)+saecke_([(16.2,7),(16.2,14),(8,16)],.2,2.2,1.6)+[t for v in(-1,1) for t in flagge(6,v*8.5,h,9,3.6,2.4)]; _bulicht(B); B.platz=[(6.6,0,h),(6.6,-5,h)]
def BU_N(B):
    S=B.S; S+=zyl(0,0,16.4,0,1,'warn',28,oben='betond')+zyl(0,0,12.6,1,6,'weiss',28)+zyl(0,0,12.2,6,9,'schwarz',28)+[dreh((0,0,9),(0,0,1),[(0,12.2),(0,16),(1.4,16),(2.2,12)],'weiss',28),dreh((0,0,9.4),(0,0,1),[(0,16.1),(.7,16.1)],'uran',28),dreh((0,0,11.2),(0,0,1),[(0,12),(2.4,9),(3.4,4),(3.6,.1)],'dachziegel',28)]+zyl(0,0,12.75,2.4,3.5,'uran',28)+[t for i in range(12) for t in kiste((12.5*math.cos(i*math.pi/6+.26),12.5*math.sin(i*math.pi/6+.26),7.5),(1.2,1.4,3.2),'beton',i*30+15)]+zyl(0,0,3.4,14,17,'fenster',14)+kuppel(0,0,3.8,17,2.4,'hell',14)+leucht((0,0,19.2),2.4,.7)
    torflaeche(B,13,0,4.4,4.6); S+=[t for v in(-1,1) for t in leucht((14.4,v*6,1),4,.8)]; _bulicht(B); B.wand.append((0,0,17,17,1,5,(('X',.5,6,6),),0)); B.platz=[(11.4,-11.4,.3),(11.4,11.4,.3)]
# ================================================================ Gatling: TURRET (0,0,3.91) -> TURRETEL (-2,.03,12.31) -> Laeufe
def _gc(B,T,E=(),st='graugruen',band_='gold'):
    L=lambda y,kn:an([t for i in range(6) for t in rohr((-1.4,y+.62*math.cos(i*math.pi/3),13.57+.62*math.sin(i*math.pi/3)),(10.2,y+.62*math.cos(i*math.pi/3),13.57+.62*math.sin(i*math.pi/3)),.24,'lauf',7)]+[dreh((x,y,13.57),(1,0,0),[(0,.98),(.35,.98)],band_,12) for x in(0,3.4,6.6,9.4)]+rohr((-3,y,13.57),(-1.4,y,13.57),1.05,'stahl',12),kn)
    E=[dreh((-2,-3.4,12.3),(0,1,0),[(0,.9),(6.8,.9)],'stahl',12)]+kiste((-2.2,0,12.8),(4.6,4.4,2.4),st)+kiste((-4.9,0,12.8),(1.2,3,1.8),'munition')+[t for v in(-1,1) for t in kiste((-2.6,v*4.55,13.6),(3.6,2.3,2.5),st)+[dreh((-2.6,v*5.9,13.4),(0,v,0),[(0,1.5),(1.2,1.5),(1.3,.1)],'munition',14)]]+list(E)
    T=[dreh((0,0,3.91),(0,0,1),[(0,4.6),(.8,4.4)],'team',16)]+list(T)
    B.S+=an(T,'TURRET')+an(E,'TURRETEL')+L(4.50,'BARRELS01')+L(-4.54,'BARRELS02'); B.licht.append((7,0,.4,9,(255,120,60) if stil.A in'CI' else (200,225,255))); B.platz=[(9,9,.3)]; B.wand.append((0,0,16,16,.3,3,(),0))
def _gabel(st,b=2.4,kante='gold'):
    T=q_(-2.4,0,4.6,5.0,7.6,2.4,st)
    for v in(-1,1): T+=[viereck((.8,v*3.6,4.6),(-4.8,v*3.6,4.6),(-3.4,v*3.4,14.2),(-.6,v*3.4,14.2),st,(0,v,.1),glatt=False),viereck((.8,v*2.4,4.6),(-4.8,v*2.4,4.6),(-3.4,v*2.4,14.2),(-.6,v*2.4,14.2),'dunkel',(0,-v,.1),glatt=False),viereck((.8,v*3.6,4.6),(.8,v*2.4,4.6),(-.6,v*2.4,14.2),(-.6,v*3.4,14.2),kante,(1,0,.2),glatt=False),viereck((-4.8,v*3.6,4.6),(-4.8,v*2.4,4.6),(-3.4,v*2.4,14.2),(-3.4,v*3.4,14.2),'grau',(-1,0,.2),glatt=False),scheibe((-2,v*3.62,12.3),(0,v,0),1.3,'sternrot' if stil.A!='N' else 'strahlen',16)]
    return T
def GC_C(B): B.S+=vieleck(0,0,10,0,1.4,'marmor',8,oben='marmor')+gelaender([(9.2*math.cos(q),9.2*math.sin(q)) for q in np.linspace(math.pi/8,2*math.pi+math.pi/8,9)],1.4,1.4)+vieleck(0,0,7.4,1.4,3.2,'rotwand',8,7,oben='stahl')+zyl(0,0,5.2,3.2,3.9,'gold'); _gc(B,_gabel('sand')+[t for x in(-5.2,1.2) for y in(-3.4,3.4) for t in rohr((x,y,6.8),(x,y,17.4),.24,'rotwand',6)]+dach(-2,0,12,12,17.3,4,auf=1.5,grat=.24))
def GC_P(B): B.S+=vieleck(0,0,10.6,0,3.2,'graugruen',6,7.6,oben='stahl',platten=3)+[t for i in range(6) for t in kiste((8.8*math.cos(i*math.pi/3+.5236),8.8*math.sin(i*math.pi/3+.5236),1.8),(3.4,1.2,3.2),'orange',i*60+30)]+zyl(0,0,5.4,3.2,3.9,'grau'); _gc(B,_gabel('graugruen',kante='orange')+[viereck((2.6,v*1.4,6),(1.4,v*8.4,6),(.2,v*8.0,18.2),(1.2,v*1.4,19),'sand',(1,v*.2,.2),glatt=False,platten=2.5) for v in(-1,1)][:0],[t for v in(-1,1) for t in [viereck((1.4,v*6.2,9.6),(-.2,v*8.8,9.6),(-1.0,v*8.4,18),(.6,v*5.8,18.6),'sand',(1,v*.4,.2),glatt=False,platten=2.5),viereck((1.3,v*6.2,9.6),(-.3,v*8.8,9.6),(-1.1,v*8.4,18),(.5,v*5.8,18.6),'dunkel',(-1,-v*.4,0),glatt=False)]+kiste((1.2,v*0+v*1.3,16.4),(.5,2.6,3.8),'sand',platten=2)]+kiste((-2,0,16.6),(5,5,2.4),'graugruen',platten=2)+geschuetz((-1,0,18),(4,0,18.4),.2),'sand','orange')
def GC_I(B): R=9.6; B.S+=[dreh((0,0,0),(0,0,1),[(0,R*1.1),(4.6,R)],'backstein',20,**W0),dreh((0,0,1),(0,0,1),[(0,R-2),(3.6,R-2)],'backstein',20,ref='innen',**W0),dreh((0,0,4.6),(0,0,1),[(0,R-2),(0,R)],'stein',20,ref=('dir',0,0,1)),scheibe((0,0,1.2),(0,0,1),R-2,'holz',20)]+zinnen([((R-.8)*math.cos(q),(R-.8)*math.sin(q)) for q in np.linspace(0,2*math.pi,13)],4.6,1.6,.9,schritt=2.4,**W0)+zyl(0,0,5,1.2,3.9,'holz',16,oben='stahl')+[t for a in(20,110,200,290) for t in saecke_([(11.6*math.cos(math.radians(a+q)),11.6*math.sin(math.radians(a+q))) for q in(0,30,60)],.1,2,1.6)]+flagge(-6.6,-6.6,4.6,11,3.4,2.2); _gc(B,_gabel('sand',kante='holz')+[t for a,b in(((-6,-4.6,7),(-7.4,-4,17)),((-6,4.6,7),(-7.4,4,17)),((-5,0,8),(-7.4,0,17.4))) for t in rohr(a,b,.2,'holz',5)]+[Stueck([[(-7.8+s*7.4,(-5.4+10.8*t),17.4-.8*math.sin(t*math.pi)*(1-s)+s*.8-1.4*abs(t-.5)) for t in np.linspace(0,1,7)] for s in(0,.35,.7,1)],'tarnnetz',('dir',0,0,u)) for u in(1,-1)],(),'sand','bronze')
def GC_N(B): B.S+=zyl(0,0,10.4,0,1.2,'warn',24,oben='betond')+[dreh((0,0,1.2),(0,0,1),[(0,8.4),(1.2,7.6),(2.7,5.2)],'weiss',24)]+zyl(0,0,8.45,1.3,2.0,'uran',24)+[t for i in range(4) for t in leucht((9*math.cos(i*math.pi/2+.785),9*math.sin(i*math.pi/2+.785),1.2),3,.8)]; _gc(B,_gabel('weiss',kante='gold'),kugel(-3.4,0,14.4,4.0,'hell',18)+[dreh((-3.4,0,14.0),(0,0,1),[(0,4.1),(.8,4.1)],'uran',18)]+kiste((.6,0,14.6),(.6,3,1.6),'glas' if 0 else 'fenster',n=1)+antenne(-3.4,0,18.2,4),'weiss','gold')
# ================================================================ Lautsprecherturm
def _st(B,P,r=1.9,w0=0.):
    for zz,q in P: B.S+=[t for a in range(4) for t in lautsprecher((q*.95*math.cos(a*math.pi/2+w0),q*.95*math.sin(a*math.pi/2+w0),zz),(math.cos(a*math.pi/2+w0),math.sin(a*math.pi/2+w0),-.12),r)]
    f=stil.A; B.licht+=[(8,0,.9,9,(255,110,60) if f in'CI' else (200,225,255)),(-7,0,.9,8,(255,110,60) if f in'CI' else WARM)]; B.platz=[(0,0,58)]; B.wand.append((0,0,9.6,9.6,.9,7,(),.4))
def ST_C(B): B.S+=vieleck(0,0,8.6,0,.8,'marmor',8,oben='marmor')+gelaender([(7.6*math.cos(q),7.6*math.sin(q)) for q in np.linspace(math.pi/8,2*math.pi+math.pi/8,9)][:8],.8,1.3); pagode(B,0,0,6.2,58,5,.8); _st(B,((15.2,5.6),(38,4.3),(50,3.4))); B.S+=spruch(5.7,0,6.6,1.9,7,'为人民服务',hoch_=1)+[t for a in range(8) for t in laterne(6.8*math.cos(a*math.pi/4+.39),6.8*math.sin(a*math.pi/4+.39),12.4,.8)]
def ST_P(B): B.S+=q_(0,0,0,15,15,1.2,'betond')+[t for a in(-1,1) for b in(-1,1) for t in q_(a*5.6,b*5.6,1.2,2.4,2.4,1.6,'warn')]+mast(0,0,1.2,60,5.6,'orange',1.0)+q_(0,0,1.2,6,6,7,'graugruen',platten=3)+q_(0,0,28,9,9,.8,'grau')+q_(0,0,46,7,7,.8,'grau')+gelaender([(-4.4,-4.4),(4.4,-4.4),(4.4,4.4),(-4.4,4.4),(-4.4,-4.4)],28.8,1.3)+grossstern(0,0,64.6,3.0)+spruch(5.4,0,22,2.4,9,'为人民服务',hoch_=1); _st(B,((31.6,5.4),(35.4,5.2),(49,4.0),(52.4,3.6)),2.1)
def ST_I(B):
    S=B.S; boeschung(B,0,0,15,15,0,16,2,(('X',.5,4,5),)); torflaeche(B,7.6,0,3.2,4.4,rahmen=False); S+=[t for a in(-1,1) for b in(-1,1) for t in saeule(a*4,b*4,16,11,.45,'holzrot')]+[dreh((0,0,19.4),(0,0,1),[(0,2.4),(.6,2.1),(3.6,1.6),(4.6,1.2),(5,.2)],'bronze',16)]+rohr((0,0,24.4),(0,0,27),.2,'holz',5)+dach(0,0,15,15,26.8,4,auf=1.8)+q_(0,0,30,6,6,8,'backstein','xXyY',**W0)+zinnen([(-3.4,-3.4),(3.4,-3.4),(3.4,3.4),(-3.4,3.4),(-3.4,-3.4)],38,1.8,.8,schritt=2.2,**W0)+[t for a in(-1,1) for b in(-1,1) for t in rohr((a*2.4,b*2.4,38),(a*1.6,b*1.6,52),.3,'holz',5)]+dach(0,0,8.4,8.4,52,3.6,auf=1.2,grat=.2)+flagge(0,0,55,10,5,3)+[t for v in(-1,1) for t in spruch(7.0 if 0 else 6.6,v*0,11,2,8,'万里长城',hoch_=1)][:10]; _st(B,((34.4,4.4),(45,3.4)),2.2); [banner(B,5.4*math.cos(a),5.4*math.sin(a),15,2.4,9,(math.cos(a),math.sin(a))) for a in(math.pi/2,-math.pi/2)]
def ST_N(B):
    S=B.S; S+=zyl(0,0,8.4,0,1,'warn',24,oben='betond')+[dreh((0,0,1),(0,0,1),[(0,5.6),(4,3.4),(14,2.2),(44,1.3),(60,.7)],'weiss',18)]+[t for z,r in((18,5.6),(33,4.6),(46,3.6)) for t in [dreh((0,0,z),(0,0,1),[(0,1.6),(1.4,r),(2.2,r),(3.6,1.4)],'hell',20),dreh((0,0,z+1.45),(0,0,1),[(0,r+.06),(.7,r+.06)],'uran',20)]]+[dreh((0,0,z),(0,0,1),[(0,r),(2.2,r*.98)],'rot',14) for z,r in((52,1.1),(57,.95))]+antenne(0,0,60,8); _st(B,((14.6,4.4),(29.6,3.8),(42.8,3.2)),1.8); S+=[t for a in range(4) for t in leucht((6.6*math.cos(a*math.pi/2+.785),6.6*math.sin(a*math.pi/2+.785),1),4,.9)]
# ================================================================ Internetzentrum
def _ic(B,h1,h2,r=(3.6,4.4)):
    """Funkaufbauten der beiden Netz-Aufruestungen; h1: zwei Stellen, h2: grosse Schuessel"""
    st={'C':'hell','P':'graugruen','I':'bronze','N':'weiss'}[stil.A]; D=lambda kn,p,r:an(q_(*p,4,4,1,'grau')+rohr(p,(p[0],p[1],p[2]+4),.6,'stahl',8)+schuessel((p[0]+.4,p[1],p[2]+4.4),r,(1,0,.6),st),kn)
    B.teile['H']=dict(S=D('SCH01',h1[0],r[0])+D('SCH02',h1[1],r[1]),knochen={'SCH01':(h1[0],None),'SCH02':(h1[1],None)},anim={'A':(180,{k:[('Q',[qa((0,0,1),v*360*i/180) for i in range(180)])] for k,v in(('SCH01',1),('SCH02',-1))})}); x,y,z=h2
    B.teile['J']=dict(S=an(q_(x,y,z,6,6,1.2,'warn')+rohr((x,y,z),(x,y,z+8),.9,'stahl',10),'CHASSIS')+an(kiste((x,y,z+8.6),(3,4,1.6),'grau')+schuessel((x+.6,y,z+9),7,(1,0,.5),st)+leucht((x,y,z+9),2,.4),'SAT'),knochen={'SAT':((x,y,z+8),None)},anim={'A':(240,{'SAT':[('Q',[qa((0,0,1),70*math.sin(2*math.pi*i/240)) for i in range(240)])]})})
def IC_C(B):
    S=B.S; hof(B,49,49); haus(B,-8,0,58,64,12,sockel=2.6,dachh=1.5,form_='flach',tor=(('X',.5,12,9),),treppen='X'); torflaeche(B,21.3,0,10,8.6,text='网络'); [S.extend(dach(-8,u*33,60,6,11.6,2.6,auf=1.0,laenge=26,grat=.2,fig=False)) for u in(1,-1)]; S+=dach(22,0,6,62,11.6,2.6,auf=1.0,laenge=27,grat=.2,fig=False)
    for i in range(4): r=15-2.6*i; z=12.3+i*9.4; S+=vieleck(-8,0,r*.84,z,z+7.6,'fenster',8,fen=3)+[t for a in range(8) for t in rohr((-8+r*.86*math.cos(a*.7854+.3927),r*.86*math.sin(a*.7854+.3927),z),(-8+r*.86*math.cos(a*.7854+.3927),r*.86*math.sin(a*.7854+.3927),z+7.6),.5,'rotwand',6)]+zelt(-8,0,r*1.24,z+7.4,3.4 if i<3 else 7,8,auf=1.3,spitze=i==3)     # Glaspagode
    S+=[t for y in(-24,24) for t in rohr((-28,y,12),(-28,y,16),.7,'stahl',8)+schuessel((-27.6,y,16),5.4,(1,y/40,.8))]; mauer(B,[(47,-46),(47,-14)]); mauer(B,[(47,14),(47,46)]); bogen(B,46,0,14,13,text='网络中国'); S+=[t for v in(-1,1) for t in loewe(32,v*10,(1,0),1.3)]; lampen(B,(36,-18,8),(36,18,8)); [banner(B,21.8,y,10.6,3,8) for y in(-18,18)]; flaggen(B,(40,42,20)); kisten(B,-42,40,3,seed=5,r=3); _ic(B,((14,-22,12.3),(-30,0,12.3)),(12,22,12.3)); B.platz=[(34,30,.3),(34,-32,.3)]
def IC_P(B):
    S=B.S; hof(B,49,49,'strasse'); S+=bastion(-10,0,62,72,.3,14,5,platten=6); B.wand.append((-10,0,40,46,.3,12,(('X',.5,14,9),),3)); S+=kiste((18,0,5),(8,16,9.6),'sand',platten=4)+traufe(-10,0,66,76,13.2,2.6); torflaeche(B,22.2,0,11,8.8,text='网络')
    # Phasenradar: schraege Antennenwand auf dem Bunker
    z=14.3; S+=[viereck((8,-17,z-1),(8,17,z-1),(-3,14,z+27),(-3,-14,z+27),'sand',(1,0,.4),glatt=False,platten=5),viereck((-24,-17,z),(-24,17,z),(-3,14,z+27),(-3,-14,z+27),'graugruen',(-1,0,.6),glatt=False,platten=5)]+[viereck((8,v*17,z),(-24,v*17,z),(-3,v*14,z+27),(-3.1,v*14,z+27),'graugruen',(0,v,.1),glatt=False,platten=5) for v in(1,-1)]+[viereck((6.6,-12,z+3.8),(6.6,12,z+3.8),(-1.0,10.4,z+23),(-1.0,-10.4,z+23),'schirm',(1,0,.4),glatt=False,dichte=1.3)]+[t for a,b in(((6.8,-12.6,z+3.4),(-1.2,-11,z+23.6)),((6.8,12.6,z+3.4),(-1.2,11,z+23.6)),((6.8,-12.6,z+3.4),(6.8,12.6,z+3.4)),((-1.2,-11,z+23.6),(-1.2,11,z+23.6))) for t in rohr(a,b,.6,'orange',6)]
    S+=mast(-34,-28,.3,46,3.2,'orange',1)+antenne(-34,-28,46,8)+mast(-34,28,.3,46,3.2,'orange',1)+antenne(-34,28,46,8)+[t for i in range(6) for t in kiste((-32+i*8,-43,3.4),(6,8,6.2),'graugruen',platten=2)+kiste((-32+i*8,-47.1,3.4),(4.6,.4,4),'kuehler',seiten='y')+abluft(-32+i*8,-43,6.5,1.6,1.6)]; leitung(B,[(-32,-38,6),(8,-38,6),(8,-32,6)],.9,'orange'); schornstein(B,-42,2,32,2.2)
    mauer(B,[(47,-46),(47,-12)],5); mauer(B,[(47,12),(47,46)],5); S+=[t for v in(-10,10) for t in viereckturm(46,v,9)]; lampen(B,(36,-18,8),(36,18,8)); flaggen(B,(40,42,20)); _ic(B,((14,-24,12) if 0 else (6,-25,14.3),(6,25,14.3)),(34,30,.3)); B.platz=[(34,-32,.3),(34,8,.3) if 0 else (18,41,.3)]
def IC_I(B):
    S=B.S; hof(B,49,49); X=44
    for x,y,lx,ly in((-40,0,16,88),(2,-38,68,14),(2,38,68,14)): S+=pferdekopf(x,y,lx,ly,9,**KALK) if lx>ly else wende(pferdekopf(x,y,ly,lx,9,**KALK),(x,y,0),90)       # Funkhof: drei Fluegel um den Hof
    B.wand+= [(2,-38,68,14,.3,9,(),0),(2,38,68,14,.3,9,(),0)]; boeschung(B,-8,0,30,30,.3,16,2,(('X',.5,8,9),)); torflaeche(B,7.4,0,7,8.4,text='网络'); haus(B,-8,0,16,16,8,16.3,sockel=.5,dachh=7,wand=False,ueber=3); P=[(-30,-24),(-30,24),(24,-24),(24,24)]
    S+=[t for i,(x,y) in enumerate(P) for t in mast(x,y,.3,40 if i<2 else 32,2.2,'holz',.6)]+[t for (a,b),(d,e),h in((P[0],P[1],38),(P[2],P[3],31),(P[0],P[2],31),(P[1],P[3],31)) for q in(0,-3) for t in rohr((a,b,(38 if a<0 else 31)+q),(d,e,(38 if d<0 else 31)+q),.09,'schwarz',4,enden=False)]+[t for x,y in P for z in(12,24) for t in lautsprecher((x+1.6,y,z),(1,0,-.1),1.5)][:0]     # Antennendraehte
    turm(B,42,-20,30,10); turm(B,42,20,30,10); mauer(B,[(44,-44),(44,-26)],5.6); mauer(B,[(44,26),(44,44)],5.6); bogen(B,43,0,16,12,text='网络中国'); S+=[t for v in(-1,1) for t in loewe(14,v*9,(1,0),1.3)]+saecke_([(20,-12),(28,-12)],.3,2.6,1.7)+saecke_([(20,12),(28,12)],.3,2.6,1.7)+schuessel((-24,0,6),6,(-.2 if 0 else .3,1,.9),'bronze')[:0]; lampen(B,(30,-10,8),(30,10,8)); flaggen(B,(34,30 if 0 else 14,20)); kisten(B,4,-26,5,seed=5,r=4); _ic(B,((14,-22,.3),(-24,-24 if 0 else -6 if 0 else -24,.3)),(6,23,.3)); B.platz=[(34,-10 if 0 else -32 if 0 else 0,.3) if 0 else (30,18,.3) if 0 else (16,-10,.3) if 0 else (33,27,.3),(12,-14,.3)]; B.platz=[(35,30,.3),(35,-30,.3)]
def IC_N(B):
    S=B.S; hof(B,49,49,'beton'); x=-6     # Perlenturm: drei schraege Beine, grosse und kleine Kugeln
    S+=zyl(x,0,31,.3,8,'weiss',36)+zyl(x,0,31.2,2.6,6,'fenster',36)+[dreh((x,0,8.3),(0,0,1),[(0,33),(1.4,33),(3.4,12)],'dachziegel',36),dreh((x,0,8.4),(0,0,1),[(0,33.1),(1.1,33.1)],'warn',36)]; B.wand.append((x,0,43,43,.3,8,(('X',.5,12,8),),0)); torflaeche(B,x+31.4,0,10,7.4,text='网络')
    S+=[t for a in range(3) for t in rohr((x+15*math.cos(a*2.094+.5),15*math.sin(a*2.094+.5),8),(x,0,27),1.3,'weiss',10)]+[t for a in range(3) for t in rohr((x+3*math.cos(a*2.094),3*math.sin(a*2.094),9),(x+3*math.cos(a*2.094),3*math.sin(a*2.094),54),1.2,'weiss',10)]+kugel(x,0,26,9.6,'schirm',24)+[dreh((x,0,25),(0,0,1),[(0,9.9),(2,9.9)],'gold',24)]+kugel(x,0,53,6,'hell',20)+[dreh((x,0,52.2),(0,0,1),[(0,6.15),(1.6,6.15)],'uran',20)]+[t for z in(38,42,46) for t in [dreh((x,0,z),(0,0,1),[(0,4.8),(.8,4.8)],'gold',16)]]+kugel(x,0,63,2.2,'uran',14)+[dreh((x,0,59),(0,0,1),[(0,1.2),(4,.9),(20,.2)],'weiss',8)]+[t for a in range(3) for t in kugel(x+15*math.cos(a*2.094+.5),15*math.sin(a*2.094+.5),12,3.4,'uran',14)]
    S+=[t for y in(-36,36) for t in zyl(34,y,6,.3,4,'weiss',18)+kuppel(34,y,6.2,4.3,6.2,'hell',18)+zyl(34,y,6.1,1.6,2.8,'uran',18)]; mauer(B,[(47,-46),(47,-14)]); mauer(B,[(47,14),(47,46)]); S+=[t for v in(-10,10) for t in leucht((44,v,.3),8,1.6)]+[t for i in range(5) for t in q_(-34+i*8,-44 if i>0 else -44,.3,6,6,5,'hell')+kiste((-34+i*8,-47.1,2.8),(4.4,.3,3.4),'kuehler',seiten='y')]; lampen(B,(36,-18,8),(36,18,8)); flaggen(B,(40,24,20)); _ic(B,((8,-18,10),(-22,-16,10)),(10,17,10)); B.platz=[(34,-24,.3),(18,40,.3)]; B.fest=[(x,0,10)]
# ================================================================ Raketensilo
SILO=(-20.5,-5.0)
def _rakete(farbe,band):
    sx,sy=SILO; return zyl(sx,sy,2.3,1.2,18,'hell',20)+[dreh((sx,sy,18),(0,0,1),[(0,2.3),(1.2,1.9),(1.4,1.9),(5,1.5),(7.4,.7),(8.2,.05)],farbe,20),dreh((sx,sy,8.4),(0,0,1),[(0,2.36),(.9,2.36)],band,20),dreh((sx,sy,16.6),(0,0,1),[(0,2.36),(.7,2.36)],'schwarz',20)]+spruch(sx+2.42,sy,13,1.7,4.6,'东风',hoch_=1,grund=(196,198,190),farbe=(180,26,20))+[t for a in range(4) for t in kiste((sx+2.8*math.cos(a*math.pi/2+.78),sy+2.8*math.sin(a*math.pi/2+.78),2.4),(1.8,.25,2.6),'dunkel',45+90*a)]
def _senk(s,h): s.P=s.P-(0,0,h); return s
def _schacht(B,h,R=11.,n=32):
    sx,sy=SILO; B.S+=[dreh((sx,sy,h),(0,0,1),[(0,R),(-h+.5,R)],'betond',28,ref='innen'),scheibe((sx,sy,.5),(0,0,1),R,'warn',24),dreh((sx,sy,h),(0,0,1),[(0,R+1.4),(.5,R+1.4),(.5,R)],'warn',n)]+[t for a in range(4) for t in rohr((sx+R*.97*math.cos(a*1.57+.78),sy+R*.97*math.sin(a*1.57+.78),1),(sx+R*.97*math.cos(a*1.57+.78),sy+R*.97*math.sin(a*1.57+.78),h),.3,'leuchte',5)]
def _deckel(B,D,weg,n=120,ax='Y',hub=0.):
    """teilt die Dachstuecke an der Siloachse und laesst beide Haelften zur Seite fahren (anim A auf, B zu)"""
    import copy
    sx,sy=SILO; T=[]; j='XY'.index(ax); m=(sx,sy)[j]
    for st in D:
        for v,kn in((1,'DACH01'),(-1,'DACH02')):
            o=st.P[...,j]
            if (v*(o-m)>1e-6).any(): q=copy.copy(st); q.P=st.P.copy(); q.P[...,j]=np.where(v*(o-m)>0,o,m); q.N=st.N.copy(); q.knochen=kn; T.append(q)
    fz=[.5-.5*math.cos(math.pi*i/(n-1)) for i in range(n)]; A_={kn:[(ax,[v*weg*q for q in fz])]+([('Z',[hub*math.sin(math.pi*min(1,q*2)/2) for q in fz])] if hub else []) for kn,v in(('DACH01',1),('DACH02',-1))}
    B.teile['T']=dict(S=T,knochen={'DACH01':((sx,sy,8),None),'DACH02':((sx,sy,8),None)},anim={'A':(n,A_),'B':(n,{k:[(a,w_[::-1]) for a,w_ in v] for k,v in A_.items()})}); B.fest=[(sx,sy,27)]
def _schiebetor(B,z,R=11.,ax='Y',blatt=1,st='graugruen',n=120,dick=1.1):
    """flache Stahltore im Schacht: die Haelften fahren unter die Mauerkrone. blatt=2: je Seite zwei Blaetter, die sich uebereinander schieben"""
    sx,sy=SILO; T=[]; K={}; A_={}; w=R/blatt; fz=[.5-.5*math.cos(math.pi*i/(n-1)) for i in range(n)]; o=(lambda u,q,h:(sx+u,sy+q,h)) if ax=='X' else (lambda u,q,h:(sx+q,sy+u,h))
    for i,v in enumerate((1,-1)):
        for k in range(blatt):
            kn=f'TOR{i*blatt+k+1:02d}'; a,b=k*w,(k+1)*w; h=z-k*(dick+.15); U=np.linspace(a,b,9); g=lambda u:math.sqrt(max(R*R-u*u,.02)); P=[Stueck([[o(v*u,g(u)*e,h) for e in np.linspace(-1,1,7)] for u in U],st,('dir',0,0,1),platten=3),Stueck([[o(v*a,g(a)*e,h-e2) for e in np.linspace(-1,1,5)] for e2 in(0,dick)],'warn',('dir',*((-v,0,0) if ax=='X' else (0,-v,0))),glatt=False)]
            P+=[Stueck([[o(v*(a+e),g(a+1.3)*q,h+.06) for q in np.linspace(-1,1,7)] for e in(0,1.3)],'warn',('dir',0,0,1),glatt=False)]
            if k==0:
                r=w*.92 if blatt==2 else R*.52; r0=0.
                for q in range(5): p=[(r*(1 if t%2==0 else .42)*math.sin(t*math.pi/5),r*(1 if t%2==0 else .42)*math.cos(t*math.pi/5)) for t in(q,q+1)]; P.append(Stueck([[o(v*x,y,h+.12) for x,y in p],[o(0,0,h+.5)]*2],'rot' if q%2==0 else 'holzrot',('dir',0,0,1),glatt=False,niet=0,dichte=1.0))
            for s in P: s.knochen=kn
            T+=P; K[kn]=((sx,sy,8),None); A_[kn]=[(ax,[v*(R-k*w)*q for q in fz])]
    B.teile['T']=dict(S=T,knochen=K,anim={'A':(n,A_),'B':(n,{k:[(a,w_[::-1]) for a,w_ in v] for k,v in A_.items()})}); B.fest=[(sx,sy,27)]
def _hebe(S,h,n=120):
    """Rakete faehrt hoch, sobald die Tore halb offen sind; ohne Bewegung steht sie unten im Schacht"""
    for s in S: _senk(s,h); s.knochen='HEBER01'
    q=[min(1,max(0,(i/(n-1)-.42)/.55)) for i in range(n)]; return dict(S=S,knochen={'HEBER01':((*SILO,1.-h),None)},anim={'A':(n,{'HEBER01':[('Z',[h*(3*t*t-2*t**3) for t in q])]})})
def NM_C(B):
    S=B.S; hof(B,44,54); sx,sy=SILO
    for i,(r,z) in enumerate(((23.3,3),(21.4,6),(19.6,9))): S+=zyl(sx,sy,r,z-2.7,z,'marmor',36)+[dreh((sx,sy,z),(0,0,1),[(0,11 if i==2 else r-4),(0,r)],'marmor',36,ref=('dir',0,0,1))]+gelaender([(sx+(r-.5)*math.cos(q),sy+(r-.5)*math.sin(q)) for q in np.linspace(.22,2*math.pi-.22,25)],z,1.4)      # Himmelsaltar
    S+=treppe(sx+22.6,sy,8,3,4)+treppe(sx+21.2,sy,7,6,2,z0=3)+treppe(sx+19.4,sy,6,9,2,z0=6); _schacht(B,9.5); _schiebetor(B,8.6,ax='Y',blatt=2,st='gold'); S+=[t for a in range(8) for t in laterne(sx+17.6*math.cos(a*.7854+.39),sy+17.6*math.sin(a*.7854+.39),11.2,.8)+rohr((sx+17.6*math.cos(a*.7854+.39),sy+17.6*math.sin(a*.7854+.39),9),(sx+17.6*math.cos(a*.7854+.39),sy+17.6*math.sin(a*.7854+.39),14),.22,'rot',6)]
    haus(B,24,30,32,34,13,sockel=2.4,dachh=8,treppen='X',tor=(('X',.5,8,8),)); torflaeche(B,40.2,30,7,8,text='东风'); haus(B,24,-36,30,22,10,sockel=1.6,dachh=5.6); bogen(B,40,-5,14,14,text='东风'); S+=[t for v in(-1,1) for t in loewe(20,-5+v*8,(1,0),1.4)]; mauer(B,[(42,-52),(-40,-52)]); lampen(B,(12,-18),(12,8)); flaggen(B,(38,-18,22)); S+=antenne(-38,46,.3,30); kisten(B,-34,-46,4,seed=6,r=3); B.platz=[(-4,40,.3),(0,-42,.3)]
def NM_P(B):
    S=B.S; hof(B,44,54,'strasse'); sx,sy=SILO; S+=bastion(sx,sy,46,52,.3,8.7,4,platten=6); S.pop(); R=11
    q=np.linspace(0,2*math.pi,33); f_=lambda a:c((max(-19,min(19,30*math.cos(a))),max(-22,min(22,30*math.sin(a))),0)); S.append(Stueck([[c((sx,sy,9))+f_(a) for a in q],[(sx+R*math.cos(a),sy+R*math.sin(a),9) for a in q]],'graugruen',('dir',0,0,1),glatt=False,platten=4)); _schacht(B,9.3); D=kiste((sx,sy,11.4),(27,27,3.4),'sand',platten=4)+kiste((sx,sy,13.4),(23,23,1.0),'warn')+kiste((sx,sy,14.4),(17,17,1.6),'graugruen',platten=3)+[t for v in(-9,9) for t in kiste((sx+v,sy,13.6),(2,27.4,1.6),'orange')]; _deckel(B,D,15.5); S+=[t for v in(-10,10) for t in q_(sx+v,sy,9,1.6,52,.8,'stahl')]
    S+=mast(sx-16,sy-14 if 0 else sy,9,46,3.4,'orange',2.6)+[t for z in(24,34,44) for t in q_(sx-14,sy,z,9,8,.7,'grau')+gelaender([(sx-10,sy-4),(sx-10,sy+4)],z+.7,1.2)]+kiste((sx-16,sy,56),(7,7,2.4),'graugruen')+rohr((sx-14,sy,57),(sx-4,sy,60),.4,'orange',6)+rohr((sx-16,sy,58),(sx-26 if 0 else sx-22,sy,58),.4,'orange',6)      # Startturm
    S+=bastion(24,28,32,40,.3,12,3,platten=5)+geschuetzkuppel(24,28,12.3,6); S+=kiste((39,28,4.6),(4,13,8.6),'sand',platten=3); torflaeche(B,41.2,28,8,7.6,text='东风'); B.wand.append((24,28,22,28,.3,10,(('X',.5,12,9),),2)); [tank_(B,x,-32,5.6,16) for x in(12,26)]; S+=[dreh((x,-46,4.6),(1,0,0),[(-8,.1),(-7,3.4),(7,3.4),(8,.1)],'hell',16) for x in(16,34)]+[t for x in(11,21,29,39) for t in q_(x,-46,.3,1.4,6,3,'betond')]; bogen(B,40,-6,14,13,text='东风'); S+=traufe(24,28,36,44,11.4,2.4)+grossstern(26,28,24,3); leitung(B,[(12,-26,9),(12,-18,9),(-2,-14,9)],1.0,'orange'); leitung(B,[(26,-26,6),(26,-12,6),(2,-9,8)],.8); schornstein(B,-36,-46,34,2.2); mauer(B,[(42,-52),(-28,-52)],5); lampen(B,(12,-4),(34,2)); flaggen(B,(40,-18,22)); B.platz=[(-4,42,.3),(38,-8,.3)]
def NM_I(B):
    S=B.S; hof(B,44,54); sx,sy=SILO; h=16      # Bergfestung: gestufte Felsterrassen aus Mauerwerk, Dach als Satteldach-Haelften
    for i,(lx,ly,z,hh) in enumerate(((46,58,.3,8),(38,48,8.3,7.7))):
        n=1.4
        for s,(a,b,o) in seiten_(sx,sy,lx,ly).items(): aa,t=rechts_(o); S.append(viereck(c((*a,z)),c((*b,z)),c((*b,z+hh))-aa*n-t*n,c((*a,z+hh))-aa*n+t*n,'backstein',(*o,.1),glatt=False,**W0))
        X,Y=lx/2-n,ly/2-n; S+=zinnen([(sx-X,sy-Y),(sx+X,sy-Y),(sx+X,sy+Y),(sx-X,sy+Y),(sx-X,sy-Y)],z+hh,2.1,1,schritt=3,**W0)
        if i==0: S+=[t for v in(1,-1) for t in flach_(sx-X,sy+v*23.4-3,sx+X,sy+v*23.4+3,8.3,'stein')+flach_(sx+v*19.9-2.2,sy-Y,sx+v*19.9+2.2,sy+Y,8.32,'stein')]
        else: q=np.linspace(0,2*math.pi,33); f_=lambda a:c((max(-X,min(X,34*math.cos(a))),max(-Y,min(Y,34*math.sin(a))),0)); S.append(Stueck([[c((sx,sy,h))+f_(a) for a in q],[(sx+11*math.cos(a),sy+11*math.sin(a),h) for a in q]],'stein',('dir',0,0,1),glatt=False))
    B.wand.append((sx,sy,46,58,.3,8,(),1.4)); _schacht(B,h+.3); _schiebetor(B,h-.9,ax='Y',st='graugruen')
    torflaeche(B,sx+23.2,sy,8,7,text='东风'); turm(B,-38,-46,36,11); turm(B,-38,46,28,10); S+=pferdekopf(24,30,30,18,10,**KALK)+pferdekopf(24,10,30,14,8,**KALK); torflaeche(B,40.4,30,6,7); haus(B,24,-36,26,20,11,sockel=2,dachh=7,treppen='X'); bogen(B,40,-9,14,13,text='万里长城') ; mauer(B,[(42,-52),(-28,-52)],5.6); S+=saecke_([(10,-22),(18,-22),(18,-14)],.3,3,1.8); lampen(B,(12,-14),(36,-20)); flaggen(B,(38,-24 if 0 else 0 if 0 else -20,22)); kisten(B,4,-44,5,seed=6,r=3); [banner(B,sx+22.6,sy+v,8,3,7) for v in(-10,-16,10,16)]; B.platz=[(12,46,.3),(6,-34,.3)]
def NM_N(B): import bauten_auflage; bauten_auflage.silo_n(B); B.platz=[(-20,-41,5.2),(22,-28,7.4)]     # Modell und Tore kommen aus mirv_silo.py (JGMIRV)
def bau(n,f):
    """nur innerhalb von stil.fassung(f) aufrufen"""
    B=Bau(); B.rauch=[]; globals()[f'{n}_{f}'](B)
    if n=='NM' and f!='N': B.teile['M']=_hebe(_rakete(*(('grau','orange') if f=='P' else ('rot','rot'))),dict(C=20.6,P=17.5,I=13.4)[f])
    teambaender(B); return B
