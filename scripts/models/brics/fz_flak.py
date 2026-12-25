"""JBVFLAK Flakpanzer: kurze Wanne, grosser Drehturm mit sechseckiger Kanzel, aussen je zwei kurze Rohre mit Gurttrommel, Suchradar hoch am Heck."""
from fz_waffen import *
TR=c((-.8,0,6.55)); EL=c((.2,0,11.5)); YR=(5.0,6.7); XM=12.6
def wanne(K):
    S=kette(K,7.0,3.3,[(10.7,3.6,2.1),(-11.6,3.6,2.2)],[(x,2.2,2.2) for x in(7.2,2.7,-1.8,-6.3)],[(x,5.0,.45) for x in(5.0,-4.4)],.42)
    S+=prisma([(-13.2,3.2),(-12.2,1.8),(9.0,1.8),(12.6,3.8),(12.9,5.0),(10.4,6.3),(-13.2,6.3)],'xz',-5.3,5.3,'lack',.16,bolzen=1,platten=5)
    R=lambda x0,x1,y,f,z:[(p,q,z) for p,q in eckig(x0,x1,-y,y,f)]
    S+=ringe([R(-13.6,11.4,8.7,1.3,5.7),R(-13.6,11.6,8.8,1.3,6.0),R(-13.4,11.0,8.6,1.3,6.6)],'lack','dunkel','lack',kanten=(1,),bolzen=1,platten=5)
    g=[(12.85,-5.1,5.02),(12.85,5.1,5.02),(10.4,5.1,6.32),(10.4,-5.1,6.32)]; S+=kachel(g,6,1,.04,.96,.08,.90,.26)
    for v in(1,-1):
        S+=setze(scheinwerfer(.5),(11.2,v*6.6,7.45))+leitung([(10.6,v*5.8,6.6),(11.9,v*5.8,7.0),(11.9,v*5.8,8.2),(11.9,v*7.4,8.2),(11.9,v*7.4,7.0),(10.6,v*7.4,6.6)],.08,'stahl',5)+setze(zughaken(),(12.7,v*3.4,4.0))+setze(schmutzfaenger(3.2,1.7),(11.5,v*7.0,5.7))+setze(schmutzfaenger(3.2,2.4),(-13.65,v*7.0,5.6))
        for i in range(4): x1=10.2-5.85*i; S+=schuerze(x1-5.65,x1,8.72,3.4,6.0,v,.8,team=i in(0,2),lose=i==3)
        S+=teamfeld([(7.0,v*4.9,6.6),(9.8,v*4.9,6.6),(9.8,v*8.0,6.6),(7.0,v*8.0,6.6)],(0,0,1),.05)+oesen([(6.2,v*7.9),(-12.9,v*7.6)],6.6)
        S+=setze(kiste(3.2,1.5,1.3,'oliv'),(-9.6,v*7.65,6.58),0 if v>0 else 180)
    S+=setze(luke(1.4),(8.4,2.0,6.6))+[t for y,a in((1.1,-20),(2.0,0),(2.9,20)) for t in setze(winkelspiegel(.8),(10.1,y,6.6),a)]+setze(luke(1.25),(8.4,-2.0,6.6))
    # Heck: Grills, Stromaggregat fuer das Radar mit eigenem Auspuff
    for y in(-4.4,4.4): S+=grill(-12.8,-8.6,y-1.5,y+1.5,6.6,.28)
    S+=block(-13.0,-9.0,-2.5,2.5,6.55,7.9,'oliv',.16,platten=0,bolzen=1)+prisma(sechseck(1.2,-11.4,0),'xy',7.85,8.2,'lack',.1,unten='')+[scheibe((-11.4,0,8.22),(0,0,1),.95,'gitter',12)]
    S+=block(-14.5,-13.4,-2.6,2.6,3.6,5.4,'oliv',.12,unten='oliv',platten=0,bolzen=1)+tafel([(-14.5,2.6,3.6),(-14.5,-2.6,3.6),(-14.5,-2.6,5.4),(-14.5,2.6,5.4)],.06,.94,.12,.88,'stahl',.2,.12,'lamellen',teil=.36)
    for v in(1,-1): S+=pfosten((-13.4,v*3.4,4.6),(-14.9,v*3.4,4.6),.42,'russ',9)+[scheibe((-14.92,v*3.4,4.6),(-1,0,0),.36,'schwarz',9)]+rueckleuchte(-13.6,v*7.8,4.9)+setze(zughaken(),(-13.2,v*4.4,3.0),180)
    S+=zier(seilzug([(6.6,8.35,6.72),(2,8.3,6.72),(-4,8.3,6.72),(-7.4,8.35,6.72)],.14))+setze(spaten(4.2),(2.,-8.0,6.6))+zier(setze(kettenglieder(4,2.0),(-13.75,0,2.6),90))
    return S
def turm():
    S=drehkranz(TR[0],0,6.5,5.3,.45,24); x0=TR[0]
    # Plattform: langes Sechseck, darauf die Kanzel
    S+=prisma([(5.6,-2.2),(5.6,2.2),(3.2,4.3),(-5.6,4.3),(-7.4,2.8),(-7.4,-2.8),(-5.6,-4.3),(3.2,-4.3)],'xy',6.95,7.9,'lack',.16,unten='dunkel',bolzen=1,platten=0)
    A=lambda x1,x2,y,yv,z,xh:[(xh,-y,z),(x1,-y,z),(x2,-yv,z),(x2,yv,z),(x1,y,z),(xh,y,z)]
    r=[A(1.6,5.2,3.1,1.7,7.85,-5.0),A(1.6,5.4,3.15,1.7,9.7,-5.0),A(.4,2.7,2.7,1.45,12.6,-4.7),A(.0,2.2,2.4,1.2,13.0,-4.4)]; S+=ringe(r,'lack',None,'lack',kanten=(2,),platten=4,bolzen=1); f=lambda i,b=1:[r[b][i],r[b][(i+1)%6],r[b+1][(i+1)%6],r[b+1][i]]
    S+=tafel(f(2),.10,.90,.12,.80,'oliv',.3,.18,'glas')+tafel(f(1),.14,.86,.16,.78,'oliv',.3,.16,'glas')+tafel(f(3),.14,.86,.16,.78,'oliv',.3,.16,'glas')
    for i in(1,2,3): q=f(i); S+=ringe([[punkt(q,.02,.86,-.05),punkt(q,.98,.86,-.05),punkt(q,.98,.97,-.05),punkt(q,.02,.97,-.05)],[punkt(q,.03,.84,.7),punkt(q,.97,.84,.7),punkt(q,.97,.88,.7),punkt(q,.03,.88,.7)]],'oliv',None,'kante')
    q=f(2,0); S+=teamfeld([punkt(q,a,b) for a,b in((.08,.16),(.92,.16),(.92,.84),(.08,.84))],(1,0,0),.05)
    # Dach: grosse farbige Luke, Zielradar in Haube vorn, Kamera
    S+=setze(luke(1.75,team=True),(-2.2,0,12.97))+walze((.9,0,12.9),(.9,0,13.4),.7,'stahl',n=10)+[t for v in(1,-1) for t in block(.4,1.4,v*1.0-.16,v*1.0+.16,13.3,14.5,'oliv',.05)]+walze((.9,-1.0,14.3),(.9,1.0,14.3),.28,'stahl',n=8)
    S+=[dreh((1.0,0,14.3),(1,0,0),[(0,.5),(.15,1.05),(.55,1.32),(.65,1.32),(.62,1.2),(.35,.7),(.30,.02)],'hell',12,platten=0),dreh((1.2,0,14.3),(1,0,0),[(0,.10),(.9,.10)],'stahl',6)]+kugel((2.15,0,14.3),.20,'dunkel',7,5)
    # Wangen mit Lagern fuer die Rohrwiegen
    for v in(1,-1):
        S+=prisma([(-2.6,7.9),(3.2,7.9),(2.4,9.9),(1.3,12.1),(.6,12.6),(-.2,12.6),(-.9,12.1),(-2.2,9.7)],'xz',v*3.35,v*3.85,'lack',.10,platten=0,bolzen=1,teilung=1.2)+[scheibe((EL[0],v*3.87,11.5),(0,v,0),.95,'stahl',14)]+[t for i in range(6) for t in schraube((EL[0]+.72*math.cos(i*pi/3),v*3.86,11.5+.72*math.sin(i*pi/3)),(0,v,0),.12,.10)]
        S+=teamfeld([(-4.6,v*3.13,8.3),(-2.4,v*3.13,8.3),(-2.1,v*3.13,9.4),(-4.6,v*3.13,9.4)],(0,v,0),.06)
        S+=quader(-7.2,-5.0,v*1.6,v*4.0,7.9,8.02,'riffel')+griff((-4.6,v*2.95,10.4),(-4.6,v*2.8,12.0),(0,v,.1))
        S+=setze(nebelwerfer(3),(3.6,v*3.3,7.9),v*48)
    # Radarmast hinten: Bock, Hohlspiegel quer (fest), Einspeisung, Kennungsbalken
    S+=block(-6.6,-4.6,-1.7,1.7,7.85,11.8,'oliv',.18,platten=0,bolzen=1)+tafel([(-6.6,1.7,7.9),(-6.6,-1.7,7.9),(-6.6,-1.7,11.8),(-6.6,1.7,11.8)],.1,.9,.1,.6,'stahl',.2,.12,'lamellen',teil=.36)+walze((-5.6,0,11.7),(-5.6,0,14.6),.62,'stahl',n=12)+walze((-5.6,0,13.1),(-5.6,0,13.7),.95,'oliv',n=12)
    for v in(1,-1): S+=pfosten((-5.9,v*1.3,11.7),(-6.2,v*2.2,14.8),.16,'stahl',6)
    B=5.0; zm=16.5; X=lambda y,z:-6.6+1.5*(y/B)**2+.75*((z-zm)/1.9)**2; Y=np.linspace(-B,B,11); Z=np.linspace(-1.9,1.9,6)
    S+=[Stueck([[(X(y,zm+z),y,zm+z*(1-.22*(abs(y)/B)**3)) for z in Z] for y in Y],'gitter',('dir',1,0,0),dichte=1.3),Stueck([[(X(y,zm+z)-.18,y,zm+z*(1-.22*(abs(y)/B)**3)) for z in Z] for y in Y],'hell',('dir',-1,0,0),platten=2.4,bolzen=0)]
    ra=[(y,z*(1-.22*(abs(y)/B)**3)) for y,z in [(y,1.9) for y in Y]+[(y,-1.9) for y in Y[::-1]]]; ra.append(ra[0]); S+=leitung([(X(y,zm+z)-.09,y,zm+z) for y,z in ra],.17,'lack',6)
    for y in(-3.,-1.,1.,3.): S+=leitung([(X(y,zm+z)-.30,y,zm+z*.98) for z in Z],.13,'oliv',5)
    S+=block(-7.2,-6.5,-1.2,1.2,15.3,17.3,'oliv',.12,unten='oliv')+walze((-6.0,0,14.4),(-6.7,0,15.4),.4,'stahl',n=8)
    S+=teamfeld([(-7.22,1.0,15.5),(-7.22,-1.0,15.5),(-7.22,-1.0,17.1),(-7.22,1.0,17.1)],(-1,0,0),.05)
    for v in(1,-1): S+=pfosten((-6.4,v*.9,14.7),(-3.6,v*.18,15.9),.10,'stahl',5)
    S+=pfosten((-6.4,0,18.2),(-3.6,0,16.7),.08,'stahl',5)+block(-3.8,-3.1,-.55,.55,15.8,16.8,'oliv',.10,unten='oliv')+block(-5.95,-5.5,-3.0,3.0,18.55,18.95,'hell',.08,unten='hell',platten=0)+[t for y in(-1.8,1.8) for t in pfosten((-5.72,y,18.1),(-5.72,y,18.6),.14,'stahl',5)]
    S+=setze(antenne(6.0,10),(-5.0,2.3,12.6)); return an(S,'TURRET')
def rohre():
    """beide Wiegen auf einer durchgehenden Achse; je Rohr ein Knochen"""
    S=walze((EL[0],-7.6,11.),(EL[0],7.6,11.),.48,'stahl',n=12); B=[]
    for v in(1,-1):
        S+=prisma([(-2.6,10.0),(3.4,10.0),(4.2,10.4),(4.2,11.6),(3.4,12.0),(-1.6,12.0),(-2.6,11.4)],'xz',v*4.15,v*7.5,'lack',.16,platten=0,bolzen=1)+tafel([(-1.4,-7.2 if v<0 else 4.45,12.0),(3.2,-7.2 if v<0 else 4.45,12.0),(3.2,-4.45 if v<0 else 7.2,12.0),(-1.4,-4.45 if v<0 else 7.2,12.0)],.04,.96,.04,.96,'lack',.3,.10,platten=0)
        S+=teamfeld([(-1.0,v*4.8,12.10),(2.8,v*4.8,12.10),(2.8,v*6.85,12.10),(-1.0,v*6.85,12.10)],(0,0,1),.05)+teamfeld([(-1.8,v*7.5,10.4),(2.9,v*7.5,10.4),(2.9,v*7.5,11.5),(-1.8,v*7.5,11.5)],(0,v,0),.05)
        # Gurttrommel hinten, bewegliche Gurtfuehrung zur Kanzel
        S+=walze((-3.35,v*4.3,10.9),(-3.35,v*7.35,10.9),1.25,'oliv',n=14)+[dreh((-3.35,v*y,10.9),(0,1,0),[(0,1.31),(.16,1.31)],'stahl',14) for y in(4.9,6.6)]+[scheibe((-3.35,v*7.37,10.9),(0,v,0),1.05,'rolle',14)]
        for y in YR:
            i=1+(v<0)*2+(y==YR[1]); b=[dreh((4.1,v*y,11.0),(1,0,0),[(0,.50),(.7,.50),(.8,.38),(3.2,.36)],'oliv',10)]+[t for x in(5.2,5.8,6.4,7.0) for t in ring_((x,v*y,11.0),0,.18,.50,'stahl',10)]+rohr((7.2,v*y,11.0),[(0,.26),(3.6,.23),(3.8,.24),(4.1,.24),(5.35,.52),(5.4,.52)],'stahl',10); B+=an(b,f'BARREL0{i}')
    return bewege(an(S,'TURRETEL')+B,None,(0,0,.5))
def flak():
    K={'CHASSIS':(None,(0,0,0)),'TURRET':('CHASSIS',TR),'TURRETEL':('TURRET',EL)}
    for i,y in enumerate((5.0,6.7,-5.0,-6.7),1): K[f'BARREL0{i}']=('TURRETEL',(4.1,y,11.5)); K[f'MUZZLE0{i}']=(f'BARREL0{i}',(XM,y,11.5)); K[f'MUZZLEFX0{i}']=(f'MUZZLE0{i}',(XM,y,11.5))
    K['SMOKE01']=('CHASSIS',(-15.0,3.4,4.7)); K['SMOKE02']=('CHASSIS',(-15.0,-3.4,4.7)); S=wanne(K)+turm()+rohre(); return S,K,{},{}
def wrack(S,K):
    """ausgebrannt: Radarspiegel fort bis auf den Bock, Rohre haengen, eine Kette fort"""
    weg=lambda s:s.knochen=='TURRET' and s.P.reshape(-1,3)[:,2].mean()>14.9
    S=[s for s in S if not s.k.get('zier') and s.knochen!='TREADSR01' and s.stil!='orange' and not weg(s)]; S=pose(S,K,{'TURRET':((.3,-.8,-.15),tuple(quat((-.12,.08,1),-31))),'TURRETEL':((0,0,0),nick(-9))}); return beule(ohne_glas(S),11,1.1,2.5)
