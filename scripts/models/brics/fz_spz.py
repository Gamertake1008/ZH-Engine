"""JBVSPZ Schuetzenpanzer: hoher kantiger Kasten, Keilbug, Heckrampe, Seitenluken, kleiner Maschinenkanonenturm rechts versetzt, Gepaeck auf dem Dach."""
from fz_waffen import *
TR=c((2.6,-2.3,11.25)); EL=c((3.7,-2.3,13.0)); MU=c((13.2,-2.3,13.0))
def aufbau(K):
    S=kette(K,6.75,3.1,[(11.9,3.9,2.1),(-12.6,3.4,2.1)],[(x,1.85,1.85) for x in(8.6,4.9,1.2,-2.5,-6.2,-9.6)],[(x,4.95,.42) for x in(6.6,-.6,-7.6)],.40)
    S+=prisma([(-14.6,2.9),(-13.6,1.7),(10.2,1.7),(14.4,4.0),(14.6,5.6),(-14.6,5.6)],'xz',-5.1,5.1,'lack',.16,bolzen=1,seiten={4:None})
    # Kasten: unten senkrecht, ab der Gurtlinie eingezogen; Keilbug
    R=lambda x0,x1,y,yv,z:[(x0,-y,z),(x1-3.,-y,z),(x1,-yv,z),(x1,yv,z),(x1-3.,y,z),(x0,y,z)]
    r=[R(-15.0,14.6,8.5,7.0,5.3),R(-15.0,15.6,8.6,7.0,5.9),R(-15.0,14.9,8.6,6.9,6.9),R(-14.6,8.0,7.3,5.6,10.95),R(-14.4,7.6,7.0,5.3,11.25)]
    S+=ringe(r,'lack','dunkel','lack',kanten=(3,),platten=5,bolzen=1); f=lambda i,b=2:[r[b][i],r[b][(i+1)%6],r[b+1][(i+1)%6],r[b+1][i]]; bug=f(2); X=lambda m,a,b:(1-b,1-a) if m else (a,b)
    # Bugplatte: Schwallbrett mit Wabenprofil, Bronzesechseck, Trittleisten
    S+=tafel(bug,.10,.90,.07,.52,'lack',.7,.22,bolzen=1,platten=0,teilung=1.3); q=[punkt(bug,a,b,.22) for a,b in((.10,.07),(.90,.07),(.90,.52),(.10,.52))]
    for a in(.20,.36,.64,.80): S+=tafel(q,a-.045,a+.045,.14,.86,'lack',.15,.14,platten=0)
    S+=wabe(q,1.05,0,0,.16,'bronze')+[t for a in(.16,.84) for t in pfosten(punkt(bug,a,.53,.22),punkt(bug,a,.64,.12),.13,'blank',6)]
    for m in(0,1):      # schraege Bugecken: Scheinwerfer im Kaefig, Farbfeld
        v=1 if m else -1; e=f(3 if m else 1); S+=setze(scheinwerfer(.55),punkt(e,.5,.12,.75),v*28)+tafel(e,*X(m,.10,.90),.36,.92,'lack',.4,.14,bolzen=1,platten=0)+teamfeld([punkt(e,a,b,.14) for a,b in((X(m,.2,.8)[0],.46),(X(m,.2,.8)[1],.46),(X(m,.2,.8)[1],.82),(X(m,.2,.8)[0],.82))],(1,v,.8),.05)+setze(zughaken(),(14.4,v*3.6,4.5))
        S+=setze(schmutzfaenger(3.0,1.5),(13.2,v*6.75,5.35))
    # Fahrer links vorn, Kommandant dahinter
    S+=setze(luke(1.35),(5.4,3.6,11.2))+[t for y,a in((2.7,-20),(3.6,0),(4.5,20)) for t in setze(winkelspiegel(.85),(7.0-.1*abs(y-3.6),y,11.2),a)]
    S+=prisma(sechseck(1.95,1.0,3.9),'xy',11.2,11.7,'lack',.13,unten='',platten=0,bolzen=1)+setze(luke(1.35,team=True),(.9,3.9,11.67))+[t for a in(60,0,-60,120,180) for t in setze(winkelspiegel(.75),(1.0+1.66*math.cos(math.radians(a)),3.9+1.66*math.sin(math.radians(a)),11.65),a)]
    # Seiten: drei Kampfluken mit Kugelblende, Panzerglas, Zusatzplatten, Farbfelder unter der Gurtlinie
    for m in(0,1):
        v=1 if m else -1; q=f(4 if m else 0); lo,hi=c(q[0]),c(q[3]); o=lambda p,x:(x,p[1],p[2]); q=[o(lo,11.6 if m else -15.),o(lo,-15. if m else 11.6),o(hi,-15. if m else 11.6),o(hi,11.6 if m else -15.)]; L=lambda x:(11.6-x)/26.6 if m else (x+15.)/26.6      # rechtwinkliger Ausschnitt der Seitenwand
        for x in(-3.2,-7.4,-11.6):
            u=L(x); b=1.62/26.9; S+=tafel(q,u-b,u+b,.16,.90,'lack',.55,.24,bolzen=1,teilung=.9,platten=0); p=[punkt(q,a,d,.24) for a,d in((u-b,.16),(u+b,.16),(u+b,.90),(u-b,.90))]
            S+=tafel(p,.20,.80,.56,.90,'oliv',.2,.16,'glas',rand=.16)+wabe(p,.72,0,-.75,.22,'oliv')+kugel(punkt(p,.5,.32,.30),.36,'stahl',8,5)+pfosten(punkt(p,.5,.32,.4),punkt(p,.5,.30,1.0),.15,'schwarz',7,kappe=True)
        for x,b,d in((1.3,1.75,.88),(4.9,1.45,.88),(8.1,1.2,.52)): u=L(x); b/=26.6; S+=tafel(q,u-b,u+b,.14,d,'lack',.4,.20,bolzen=1,teilung=.9,platten=0)
        S+=griff(punkt(q,L(-5.3),.35),punkt(q,L(-5.3),.62),(0,v,0))+griff(punkt(q,L(-9.5),.35),punkt(q,L(-9.5),.62),(0,v,0))
        # Schuerzen in zwei Hoehen, jede zweite farbig
        for i in range(5): x1=11.9-5.25*i; S+=schuerze(x1-5.1,x1,8.55,3.2 if i else 3.9,5.75,v,.6,team=i in(1,3),lose=i in(0,4))
        S+=[t for t in ringe([[(-14.8,v*(8.6+h),6.15),(11.8,v*(8.6+h),6.15),(11.8,v*(8.6+h),6.45),(-14.8,v*(8.6+h),6.45)] for h in(-.05,.08)],'bronze',None,'bronze')]
        S+=oesen([(6.8,v*5.6)],11.2)
        # Rucksaecke der Mannschaft an der Dachreling
        G=[(x,v*6.55,11.2) for x in(-13.8,-10.2,-6.6,-3.0)]; S+=rohrgelaender(G,1.15,.085)
        for i,x in enumerate((-12.9,-11.2,-9.4,-7.6,-5.8,-4.1) if m else (-12.7,-10.9,-7.4,-5.5)): S+=zier(setze(rucksack([(112,108,78),(96,98,68),(132,118,84)][i%3]),(x,v*5.85,11.22),0 if v>0 else 180))
    # Dach hinten: zwei grosse Klappluken in Spielerfarbe, Scharniere aussen, Luefterhutze
    for v in(1,-1):
        S+=prisma(eckig(-13.2,-4.0,v*2.3-2.05,v*2.3+2.05,.45),'xy',11.2,11.62,'lack',.12,unten='',platten=0,bolzen=1)+teamfeld([(-12.8,v*2.3-1.35,11.62),(-12.4,v*2.3-1.75,11.62),(-4.8,v*2.3-1.75,11.62),(-4.4,v*2.3-1.35,11.62),(-4.4,v*2.3+1.35,11.62),(-4.8,v*2.3+1.75,11.62),(-12.4,v*2.3+1.75,11.62),(-12.8,v*2.3+1.35,11.62)],(0,0,1),.05)+[t for x in(-11.6,-5.6) for t in block(x-.5,x+.5,v*3.9,v*4.7,11.2,11.85,'stahl',.06)]+leitung([(-9.2,v*.95,11.6),(-9.2,v*.95,12.0),(-8.0,v*.95,12.0),(-8.0,v*.95,11.6)],.08,'stahl',5)
    # Motor vorn rechts: Grill auf dem Bug, Auspuff rechts oben mit Hitzeschild
    S+=tafel(bug,.10,.44,.58,.94,'oliv',.3,.18,'lamellen',teil=.34)+tafel(bug,.60,.88,.60,.92,'riffel',.25,.10)
    S+=walze((-1.4,-6.35,11.75),(2.0,-6.35,11.75),.62,'russ',n=10)+[dreh((-1.0,-6.35,11.75),(1,0,0),[(0,.70),(.02,.80),(2.5,.80),(2.52,.70)],'gitter',10)]+leitung([(-1.3,-6.35,11.75),(-1.9,-6.35,11.8),(-2.4,-6.5,12.2),(-2.6,-6.6,12.8)],.36,'russ',9)+[scheibe((-2.6,-6.6,12.81),(-.1,0,1),.30,'schwarz',9)]+[t for x in(-.6,1.6) for t in quader(x-.15,x+.15,-6.8,-5.9,11.1,11.4,'stahl')]
    S+=setze(antenne(8.0,12),(-13.7,-6.2,11.2))+setze(antenne(6.4,12),(-1.4,6.4,11.2))+setze(rundumleuchte(.36),(-14.,0,11.22))
    return S
def heck():
    """Rampe zwischen Leuchtenkaesten: zwei Zylinder, Scharniere unten, Tuer darin; Trittstufe"""
    S=[]; q=[(-15.0,4.1,3.6),(-15.0,-4.1,3.6),(-14.62,-4.1,10.6),(-14.62,4.1,10.6)]
    S+=tafel(q,-.03,1.03,-.02,1.02,'stahl',.3,.14)+tafel(q,.02,.98,.03,.97,'lack',.5,.46,bolzen=1,platten=0); p=[punkt(q,a,b,.46) for a,b in((.02,.03),(.98,.03),(.98,.97),(.02,.97))]
    for a in(.13,.87): S+=tafel(p,a-.05,a+.05,.06,.94,'oliv',.15,.20)
    S+=tafel(p,.25,.75,.10,.88,'lack',.5,.20,platten=0,bolzen=1,teilung=1.); t=[punkt(p,a,b,.20) for a,b in((.25,.10),(.75,.10),(.75,.88),(.25,.88))]
    S+=teamfeld([punkt(t,a,b) for a,b in((.12,.10),(.88,.10),(.88,.52),(.12,.52))],(-1,0,0),.05)+tafel(t,.30,.70,.66,.88,'oliv',.2,.16,'glas')+griff(punkt(t,.88,.56),punkt(t,.88,.74),(-1,0,0))+[z for b in(.2,.8) for z in tafel(t,-.06,.06,b-.04,b+.04,'stahl',0,.14)]
    for y in(-2.9,0,2.9): S+=walze((-15.35,y-.7,3.55),(-15.35,y+.7,3.55),.34,'stahl',n=8)+block(-15.3,-14.4,y-.5,y+.5,3.0,3.5,'stahl',.05,unten='stahl')
    for v in(1,-1):
        S+=block(-15.7,-14.6,v*4.75,v*8.3,5.9,9.4,'lack',.16,unten='lack',platten=0,bolzen=1)+rueckleuchte(-15.7,v*6.9,6.6)+setze(zughaken(),(-14.7,v*4.3,2.7),180)+setze(schmutzfaenger(3.0,2.2),(-15.05,v*6.75,5.3))
        S+=zylinder((-15.2,v*4.42,9.9),(-15.55,v*4.42,5.0),.24,.5)+quader(-15.4,-14.4,v*4.42-.22,v*4.42+.22,9.7,10.2,'stahl')
    S+=zier(setze(kanisterhalter(3),(-15.7-.98,6.45,7.35),180))+quader(-17.6,-15.6,5.0,7.9,7.2,7.36,'stahl')+[t for y in(5.3,7.6) for t in winkelstrebe((-15.7,y,7.2),-1.6,.14,-1.2)]
    S+=zier(setze(kettenglieder(3,2.0),(-15.7,-6.5,8.2),90))
    return S
def turm():
    y=-2.3; S=drehkranz(TR[0],y,11.2,2.75,.35,18); P=lambda s,z,v:[(TR[0]+a*s+(v if a>0 else 0),y+b*s,z) for a,b in((2.9,-1.0),(2.9,1.0),(.9,2.75),(-1.9,2.75),(-3.1,1.4),(-3.1,-1.4),(-1.9,-2.75),(.9,-2.75))]
    r=[P(.86,11.5,.0),P(1.,12.2,.3),P(1.,12.5,.3),P(.72,13.95,-.3)]; S+=ringe(r,'lack','dunkel','lack',kanten=(1,),platten=0,bolzen=1); f=lambda i:[r[2][i],r[2][(i+1)%8],r[3][(i+1)%8],r[3][i]]
    S+=setze(luke(1.15,team=True),(1.7,y,13.92))+setze(optik(1.0,.95,1.2),(3.8,y-1.15,13.85))+[t for a in(50,-10,120) for t in setze(winkelspiegel(.65),(1.7+1.5*math.cos(math.radians(a)),y+1.5*math.sin(math.radians(a)),13.9),a)]
    for i in(2,6,3,5): S+=tafel(f(i),.12,.88,.12,.84,'lack',.25,.16,bolzen=1,teilung=.8,platten=0)
    S+=teamfeld([punkt(f(2),a,b,.16) for a,b in((.2,.24),(.8,.24),(.8,.72),(.2,.72))],(0,1,.5),.04)+teamfeld([punkt(f(6),a,b,.16) for a,b in((.2,.24),(.8,.24),(.8,.72),(.2,.72))],(0,-1,.5),.04)
    S+=[t for v in(1,-1) for t in setze(nebelwerfer(3),(3.6,y+v*2.45,12.75),v*42)+block(3.1,4.0,y+v*1.7,y+v*2.6,12.2,12.8,'stahl',.05)]
    S+=korb(-1.8,-.35,y-1.4,y+1.4,12.75,13.6)+[t for v in(1,-1) for t in pfosten((-1.6,y+v*.9,12.8),(.3,y+v*.9,12.3),.11,'stahl',5)]+zier(setze(kiste(2.3,1.0,.85,'oliv'),(-1.1,y,12.85),90))+setze(antenne(5.,10),(-.1,y+1.2,13.8)); an(S,'TURRET')
    # Wiege, Maschinenkanone mit geripptem Mantel und Mehrkammerbremse
    G=prisma([(4.6,12.2),(6.3,12.45),(6.9,12.75),(6.9,13.3),(6.3,13.65),(4.6,13.75),(3.6,13.5),(3.6,12.5)],'xz',y-.72,y+.72,'lack',.10,platten=0)+walze((EL[0],y-.8,13.0),(EL[0],y+.8,13.0),.42,'stahl',n=10)+rohr((6.8,y+.48,13.2),[(0,.10),(.9,.10)],'stahl',7); an(G,'TURRETEL')
    B=[dreh((6.6,y,13.0),(1,0,0),[(0,.36),(.5,.36),(.6,.30),(2.8,.28)],'oliv',10)]+rohr((9.3,y,13.0),[(0,.20),(2.7,.18),(2.75,.30),(3.9,.30)],'stahl',10)+[t for x in(7.4,8.0,8.6) for t in ring_((x,y,13.),0,.16,.38,'stahl',8)]+[t for x in(12.35,12.75) for t in quader(x-.1,x+.1,y-.33,y+.33,12.86,13.14,'schwarz')]; an(B,'BARREL')
    return S+G+B
def spz():
    K={'CHASSIS':(None,(0,0,0)),'TURRET':('CHASSIS',TR),'TURRETEL':('TURRET',EL),'BARREL':('TURRETEL',(6.6,-2.3,13.0)),'MUZZLE':('BARREL',MU),'MUZZLEFX':('MUZZLE',MU),'SMOKE01':('CHASSIS',(-2.6,-6.6,12.9)),'EXITSTART':('CHASSIS',(-13.0,0,2.0)),'EXITEND':('CHASSIS',(-27.0,0,0))}
    S=aufbau(K)+heck()+turm(); return S,K,{},{}
def wrack(S,K):
    """ausgebrannt: Turm verdreht eingesunken, linke Kette fort, Rumpf haengt"""
    S=[s for s in S if not s.k.get('zier') and s.knochen!='TREADSL01' and s.stil!='orange']; S=pose(S,K,{'TURRET':((0,0,-.35),tuple(quat((.12,-.1,1),38))),'TURRETEL':((0,0,0),nick(-5))}); return beule(ohne_glas(S),9,.7,2.5)
