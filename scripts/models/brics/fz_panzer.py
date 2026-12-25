"""JBVPANZ Kampfpanzer: sehr flach, breiter Pfeilturm mit Reaktivkaesten, Wabenkacheln auf dem Bug, ein langes Rohr."""
from fz_waffen import *
TR=c((-.6,0,6.45)); EL=c((3.4,0,8.15)); MU=c((24.0,0,8.15))
def wanne(K):
    S=kette(K,7.25,3.7,[(12.3,3.25,2.15),(-12.7,3.35,2.25)],[(x,1.95,1.95) for x in(9.0,5.35,1.7,-1.95,-5.6,-9.25)],[(x,4.75,.45) for x in(6.8,0,-6.8)],.42)
    S+=prisma([(-14.6,3.3),(-13.4,1.5),(10.4,1.5),(14.2,3.3),(15.0,4.35),(14.4,4.9),(8.0,6.2),(-14.6,6.2)],'xz',-5.3,5.3,'lack',.16,bolzen=1,platten=6)
    # Oberwanne ueber den Ketten, Bugplatte flach angestellt
    R=lambda x0,x1,y,f,z:[(p,q,z) for p,q in eckig(x0,x1,-y,y,f)]
    S+=ringe([R(-15.0,8.0,9.0,.5,5.5),R(-15.0,8.0,9.0,.5,6.05),R(-14.7,7.6,8.6,.5,6.5)],'lack','dunkel','lack',kanten=(1,),bolzen=1,platten=6)
    g=[(14.55,-5.2,4.93),(14.55,5.2,4.93),(7.6,5.2,6.42),(7.6,-5.2,6.42)]
    S+=ringe([[c(p)-(0,0,.35) for p in g],[c(p) for p in g]],'lack',None,'lack',platten=0)
    for v in(1,-1):      # Kotfluegel vorn mit abgeknickter Spitze
        S+=prisma([(7.6,5.55),(12.6,5.5),(14.9,4.6),(15.0,4.75),(12.7,5.75),(7.6,5.95)],'xz',v*5.2,v*9.0,'lack',.0,platten=0,bolzen=1)+setze(schmutzfaenger(3.5,1.5),(14.9,v*7.1,4.7))
        S+=setze(scheinwerfer(.48),(13.0,v*6.4,6.3))+setze(scheinwerfer(.36,False),(13.2,v*7.45,6.15))+leitung([(12.3,v*5.7,5.7),(13.9,v*5.7,6.9),(13.9,v*8.1,6.9),(12.3,v*8.1,5.7)],.08,'stahl',5)
        S+=setze(zughaken(),(14.35,v*3.6,3.7),neig=0)+teamfeld([(8.2,v*5.6,5.96),(11.6,v*5.6,5.82),(11.6,v*8.6,5.82),(8.2,v*8.6,5.96)],(0,0,1),.05)
    # Wabenkacheln: vier Reihen, die Fahrerluke bleibt frei
    r=1.12; dx,dy=r*math.sqrt(3)+.10,r*1.5+.09
    for j in range(4):
        for i in range(-3,4):
            u=(i+(.5 if j%2 else 0))*dx; t=(j-1.5)*dy
            if abs(u)>5.2-.9 or (j>=2 and abs(u)<1.6): continue
            S+=wabe(g,r,u,t,.34,'lack' if (i*2+j)%5 else 'hell',**({'zier':1} if (i+j)%4==0 else {}))
    # Fahrer mittig: Luke, drei Winkelspiegel
    S+=setze(luke(1.25,griff=False),(8.0,0,6.22),0,-8)+[t for y,a in((-.95,-28),(0,0),(.95,28)) for t in setze(winkelspiegel(.85),(9.55-abs(y)*.25,y,6.08),a)]
    # Schuerzen: vorn drei schwere Reaktivkaesten, hinten Gitterpanzer vor dem Motor
    for v in(1,-1):
        for i in range(4):
            x1=11.6-4.35*i; x0=x1-4.2; S+=schuerze(x0,x1,9.02,2.75 if i else 2.95,5.75,v,.7,team=i in(1,3),t=.30 if i in(1,3) else .20,lose=i==2)
            if i in(0,2): q=[(x1-.15,v*9.22,3.2),(x0+.15,v*9.22,3.2),(x0+.15,v*9.22,5.65),(x1-.15,v*9.22,5.65)]; q=q if v>0 else [q[1],q[0],q[3],q[2]]; S+=kachel(q,3,1,.06,.94,.12,.95,.30,**({'zier':1} if i==2 else {}))
        S+=kaefig([(-6.1,v*9.62),(-9.0,v*9.62),(-11.9,v*9.62),(-14.7,v*9.62)],2.9,5.6,6,.075,.65,(0,-v))+quader(-14.9,-5.9,v*8.9,v*9.68,5.62,5.80,'oliv')
        # Trittstufen, Staukaesten auf dem Kotfluegel
        S+=setze(kiste(3.6,1.7,.95,'oliv'),(-12.1,v*7.55,6.45),0 if v>0 else 180)+oesen([(6.6,v*8.0),(-9.2,v*8.1)],6.5)
    S+=setze(spaten(4.2),(4.6,7.95,6.5))+setze(brechstange(4.6),(4.4,-7.9,6.5))+setze(spitzhacke(3.6),(4.6,-7.2,6.5))
    # Motorraum: Grills, Luefter in Sechseckrahmen, Spielerfarbe
    S+=prisma(eckig(-14.4,-7.2,-6.3,6.3,.5),'xy',6.4,6.95,'lack',.12,unten='',bolzen=1,platten=0)
    for y0,y1 in((-6.0,-3.5),(3.5,6.0)): S+=grill(-10.6,-7.6,y0,y1,6.95,.22)
    for y in(2.0,-2.0): S+=prisma(sechseck(1.55,-12.6,y),'xy',6.9,7.35,'oliv',.12,unten='')+[scheibe((-12.6,y,7.37),(0,0,1),1.22,'gitter',14)]
    S+=teamfeld([(-11.0,-3.0,6.95),(-7.6,-3.0,6.95),(-7.6,3.0,6.95),(-11.0,3.0,6.95)],(0,0,1),.05)+teamfeld([(-14.1,-6.0,6.95),(-11.1,-6.0,6.95),(-11.1,-3.9,6.95),(-14.1,-3.9,6.95)],(0,0,1),.05)+teamfeld([(-14.1,3.9,6.95),(-11.1,3.9,6.95),(-11.1,6.0,6.95),(-14.1,6.0,6.95)],(0,0,1),.05)
    # Heck: Auspuffkasten, Bergebalken, Leuchten, Haken, Seil
    S+=block(-15.5,-14.5,-3.2,3.2,3.7,5.6,'oliv',.14,unten='oliv',platten=0,bolzen=1)+tafel([(-15.5,3.2,3.7),(-15.5,-3.2,3.7),(-15.5,-3.2,5.6),(-15.5,3.2,5.6)],.06,.94,.12,.88,'stahl',.25,.12,'lamellen',teil=.36)
    S+=zier(walze((-15.9,-7.3,5.95),(-15.9,7.3,5.95),.62,'holz',n=9))+[t for y in(-5.0,5.0) for t in leitung([(-14.9,y,5.4),(-15.9,y,5.22),(-16.6,y,5.95),(-15.9,y,6.65),(-14.8,y,6.4)],.10,'stahl',4)]
    for v in(1,-1): S+=rueckleuchte(-15.0,v*8.0,5.0)+setze(schmutzfaenger(3.4,2.2),(-15.05,v*7.2,4.9))+setze(zughaken(),(-14.5,v*4.2,2.9),180)
    S+=zier(seilzug([(-14.4,-8.35,6.7),(-8,-8.3,6.62),(-2,-8.3,6.62),(4.,-8.35,6.62),(6.9,-7.6,6.62)],.15))
    return S
def turm():
    S=drehkranz(TR[0],0,6.42,4.9,.42,24)
    P=lambda s,vorn,hinten:[(hinten,-4.6*s),(hinten+2.0,-7.1*s),(1.0,-7.7*s),(vorn,-2.5*s),(vorn-.35,-1.5),(4.2,-1.5),(4.2,1.5),(vorn-.35,1.5),(vorn,2.5*s),(1.0,7.7*s),(hinten+2.0,7.1*s),(hinten,4.6*s)]
    z=lambda Q,h,ab=0:[(x,y,h-(ab*max(0,x-1.)/8)) for x,y in Q]; A,B,C_,D=z(P(.80,6.9,-7.2),6.82),z(P(1.0,9.0,-8.2),7.75),z(P(1.0,9.0,-8.2),7.95),z(P(.80,5.4,-7.7),9.75,.9); S+=ringe([A,B,C_,D],'lack','dunkel','lack',kanten=(1,),platten=5,bolzen=1)
    # Reaktivkaesten auf den Pfeilflaechen und Flanken
    f=lambda i:[C_[i],C_[i+1],D[i+1],D[i]]
    S+=kachel(f(2),4,2,.03,.93,.05,.95,.42)+kachel(f(8),4,2,.07,.97,.05,.95,.42)
    for i in(1,9):
        q=f(i); m=i==9; X=lambda a,b:(1-b,1-a) if m else (a,b); v=1 if m else -1
        S+=kachel(q,2,2,*X(.62,.98),.05,.95,.40,**{'zier':1})+teamfeld([punkt(q,X(.05,.56)[0],.12),punkt(q,X(.05,.56)[1],.12),punkt(q,X(.05,.56)[1],.86),punkt(q,X(.05,.56)[0],.86)],(0,v,.4),.05)
    # Nebelbecher in Mulden hinter den Kaesten
    for v in(1,-1): S+=setze(nebelwerfer(4),(-.4,v*5.55,9.68),v*62)
    # Dach: zwei grosse Farbfelder, Kommandant rechts, Richtschuetze links
    S+=teamfeld([(-7.2,1.0,9.75),(-2.6,1.0,9.75),(-2.6,4.9,9.75),(-5.6,5.4,9.75),(-7.2,3.5,9.75)],(0,0,1),.05)+teamfeld([(-7.2,-1.0,9.75),(-5.2,-1.0,9.75),(-5.2,-5.1,9.75),(-5.6,-5.4,9.75),(-7.2,-3.5,9.75)],(0,0,1),.05)
    S+=prisma(sechseck(2.35,-2.2,-2.9),'xy',9.70,10.45,'lack',.18,unten='',platten=0,bolzen=1)+setze(luke(1.65,team=True),(-2.3,-2.9,10.42))+[t for a in(60,0,-60,-120,120) for t in setze(winkelspiegel(.8),(-2.2+1.98*math.cos(math.radians(a)),-2.9+1.98*math.sin(math.radians(a)),10.40),a)]
    # Kommandanten-MG auf Drehring mit Schild
    a=c((.35,-2.9,11.65)); S+=block(-.35,.55,-3.35,-2.45,9.6,10.7,'stahl',.08)+pfosten((.1,-2.9,10.6),(.1,-2.9,11.4),.24,'stahl',8)+[t for v in(1,-1) for t in prisma([(-.3,11.2),(.5,11.2),(.6,11.95),(.1,11.95)],'xz',-2.9+v*.42-.06,-2.9+v*.42+.06,'stahl',0)]+setze(mg(4.4,1),a,0,4)
    for v in(1,-1): S+=ringe([[(.95,-2.9+v*.40,11.0),(.75,-2.9+v*1.75,11.0),(.60,-2.9+v*1.65,12.45),(.80,-2.9+v*.40,12.55)],[(1.08,-2.9+v*.40,11.0),(.88,-2.9+v*1.75,11.0),(.73,-2.9+v*1.65,12.45),(.93,-2.9+v*.40,12.55)]],'lack','lack','lack',platten=0)
    S+=quader(.55,.85,-4.0,-1.8,11.0,11.2,'stahl')
    S+=setze(luke(1.45),(-1.5,2.9,9.72))+setze(optik(1.7,1.35,2.0),(2.2,2.9,9.55))+setze(winkelspiegel(.8),(.35,2.0,9.72))+setze(winkelspiegel(.8),(.35,3.4,9.72),20)
    # Rundblickgeraet hinten links, Windmesser, Antennen
    S+=walze((-6.4,-.0,9.75),(-6.4,0,10.45),.72,'oliv',n=10)+setze(optik(1.3,1.1,1.2),(-6.4,0,10.42))+pfosten((-7.3,-4.,9.7),(-7.3,-4.,12.3),.09,'stahl',6)+walze((-7.3,-4.,12.3),(-7.3,-4.,12.75),.20,'oliv',n=8)+setze(antenne(7.5,14),(-7.2,4.1,9.6))+setze(antenne(5.2,14),(-7.3,-3.0,9.6))
    # Heckkorb rund um die Turmnische, mit Gepaeck; Schnorchelrohr quer
    S+=korb(-10.4,-8.0,-4.5,4.5,7.55,9.3)+setze(kiste(3.2,1.7,1.35,'oliv'),(-9.2,2.6,7.66),90)+zier(rolle_((-9.3,-1.9,8.25),4.2,.62))+zier(rolle_((-9.0,-1.6,9.25),3.4,.42,farbe=(124,104,70)))+zier(setze(kanister(),(-9.2,.55,7.66),90))
    return an(S,'TURRET')
def kanone():
    # Walzenblende im Pfeilspalt, Faltenbalg, Koaxial-MG, darin das Rohr
    S=prisma([(3.6,7.0),(8.2,7.15),(9.7,7.7),(9.7,8.75),(8.4,9.2),(4.4,9.35),(3.6,8.9)],'xz',-1.38,1.38,'lack',.16,platten=0,bolzen=1)+walze((EL[0],-1.45,EL[2]),(EL[0],1.45,EL[2]),.7,'stahl',n=12)+rohr((9.6,-.92,8.45),[(0,.14),(1.0,.14)],'stahl',8)
    S+=[dreh((9.55,0,8.15),(1,0,0),[(0,1.02),(.35,1.0),(.45,.78),(.6,.92),(.75,.74),(.9,.86),(1.05,.70),(1.2,.78),(1.3,.62)],'gummi',10)]+teamfeld([(4.7,-1.0,9.36),(8.1,-1.0,9.24),(8.1,1.0,9.24),(4.7,1.0,9.36)],(0,0,1),.05); an(S,'TURRETEL')
    # Rohr: sechseckiger Waermeschutz, Rauchabsauger, Kollimatorspiegel
    B=[dreh((8.2,0,8.15),(1,0,0),[(0,.52),(3.0,.52)],'stahl',10),dreh((11.0,0,8.15),(1,0,0),[(0,.50),(.12,.66),(4.0,.62),(4.12,.46)],'lack',6,glatt=False,platten=0),dreh((15.1,0,8.15),(1,0,0),[(0,.46),(.25,.80),(1.9,.80),(2.2,.44)],'oliv',12)]+rohr((17.2,0,8.15),[(0,.45),(2.6,.42),(5.7,.40),(5.75,.54),(6.8,.54)],'lack',12)
    for x in(12.2,13.5): B+=ring_((x,0,8.15),0,.18,.72,'stahl',6)
    B+=ring_((15.75,0,8.15),0,.22,.86,'bronze',12)+block(23.15,23.5,-.16,.16,8.6,8.95,'stahl',.03)
    return S+an(B,'BARREL')
def panzer():
    K={'CHASSIS':(None,(0,0,0)),'TURRET':('CHASSIS',TR),'TURRETEL':('TURRET',EL),'BARREL':('TURRETEL',(8.2,0,8.15)),'MUZZLE':('BARREL',MU),'MUZZLEFX':('MUZZLE',MU),'SMOKE01':('CHASSIS',(-15.7,0,4.8))}
    S=wanne(K)+turm()+kanone(); return S,K,{},{}
def wrack(S,K):
    """ausgebrannt: Turm schief aus dem Kranz gehoben, Rohr haengt, rechte Kette fort"""
    S=[s for s in S if not s.k.get('zier') and s.knochen!='TREADSR01' and s.stil!='orange']; S=pose(S,K,{'TURRET':((-.6,1.0,.35),tuple(quat((.25,.12,1),-24))),'TURRETEL':((0,0,0),nick(-6))}); return beule(ohne_glas(S),7,1.0,2.5)
