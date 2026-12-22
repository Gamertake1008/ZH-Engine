from form import *
from bomber import propeller,rad
def bau():
    """Fliegende Bombe: altes Zubringerflugzeug, bis obenhin voll Sprengstoff; vorn ein riesiger Sprengkopf, Buendel und Faesser aussen verzurrt"""
    Z=4.0; S=[]; A=((2,7.4,Z+2.2),(6,2.4,2.4),.7); C=((2,-7.4,Z+2.2),(6,2.4,2.4),.7); R=[A,C]
    S.append(dreh((11.4,0,Z),(1,0,0),[(0,2.1),(.3,2.35),(2.6,2.35),(4.4,1.9),(5.8,1.05),(6.6,.05)],'sprengkopf',18)); S+=rohr((17.8,0,Z),(19.4,0,Z),.14,'stahl',6)
    for q in range(6): w_=math.radians(60*q); S+=rohr((16.6,1.0*math.cos(w_),Z+1.0*math.sin(w_)),(17.8,1.25*math.cos(w_),Z+1.25*math.sin(w_)),.1,'stahl',5)
    S.append(rumpf([(11.4,Z,2.15,2.15,2.15,2.2),(10,Z,2.4,2.4,2.2,2.6),(4,Z,2.5,2.6,2.3,3),(-4,Z,2.45,2.5,2.2,3),(-9,Z+.5,1.7,1.8,1.6,2.6),(-15.4,Z+1.3,.6,.9,.7,2.2)],'sand',20,platten=4.6,flicken=.08,russ=R))
    S.append(rumpf([(9.6,Z+2.0,1.0,.3,.4,2.8),(8.4,Z+2.2,1.5,1.25,.4,3),(6.4,Z+2.3,1.55,1.35,.4,3),(4.8,Z+2.3,1.2,.6,.4,2.8)],'glas',14,rahmen=(.05,.42,.95),laengs=(.3,.5,.7),loecher=5,dichte=1.2,ref=(7,0,Z+1)))
    for x in(3.4,-.4,-4.0):      # Sprengstoff auf dem Ruecken, mit Gurten
        S+=kiste((x,.75,Z+3.05),(3.0,1.35,1.0),'sprengstoff',dreh_=2); S+=kiste((x,-.8,Z+3.05),(3.0,1.35,1.0),'sprengstoff',dreh_=-3)
        S+=kiste((x,0,Z+3.75),(2.2,1.4,.7),'sprengstoff',dreh_=6); S+=kiste((x+.1,0,Z+3.35),(.18,3.4,1.75),'dunkel',seiten='xXyYZ',dichte=.6)
    S+=kiste((-6.6,0,Z+2.6),(1.3,1.1,.8),'motor'); S+=rohr((-6.6,.4,Z+2.9),(-7.6,.5,Z+5.6),.06,'lauf',4)
    for a,b in(((-5.9,.3,Z+2.9),(-4.8,.5,Z+3.4)),((4.9,.5,Z+3.4),(11.6,.6,Z+2.4)),((4.9,-.5,Z+3.4),(11.6,-.6,Z+2.4))): S+=rohr(a,b,.08,'fassrot',4,enden=False,zeichen=0)
    for v,K in((1,A),(-1,C)):
        l=(links if v>0 else rechts)(Z+1.9,.05); p='PROP01' if v>0 else 'PROP02'
        S+=fluegel(5.6,6.4,4.6,5.0,0,13.4,l,'sand' if v>0 else 'hell',.95,.6,ns=5,platten=4.6,flicken=.06,russ=[K]); S+=fluegel(4.6,5.0,3.8,3.8,13.4,17.0,l,'team',.6,.35,ns=1,stile=(None,'sand'))
        y=v*7.4; z=Z+2.2; S.append(rumpf([(7.0,z,1.15,1.15,1.15),(6.6,z,1.4,1.4,1.4),(4.4,z,1.4,1.4,1.4),(-1.6,z+.1,.7,.8,.7),(-3.0,z+.2,.1,.12,.1)],'oliv' if v>0 else 'graugruen',14,cy=y,platten=2.6,flicken=.12,russ=[K])); S.append(scheibe((6.8,y,z),(1,0,0),1.2,'stern',16)); S.append(dreh((6.8,y,z),(1,0,0),[(0,.45),(.6,.4),(1.3,.04)],'stahl',9,knochen=p)); S+=propeller((7.6,y,z),3.4,3,p)
        S.append(dreh((-1.2,v*11.0,Z+.9),(1,0,0),[(0,.3),(.5,.85),(5.2,.85),(6.6,.5),(7.2,.03)],'bombe',12)); S+=kiste((2.2,v*11.0,Z+2.0),(2.0,.22,.7),'dunkel',seiten='xXyY')
        for i,x in enumerate((6.6,3.2,-.2)): S+=fass((x,v*2.95,Z-.9+.03*i),(1,0,0),.88,3.0,('fassrot','fass','fassrot')[i],12)
        S+=kiste((3.2,v*2.7,Z+.75),(9.6,.16,1.5),'warn',seiten='xXyYzZ',dichte=.8)
        S+=fluegel(-10.4,4.4,-12.0,2.8,.6,7.2,(links if v>0 else rechts)(Z+1.4,.05),'sand',.4,.22,ns=2,platten=3.4); S+=fluegel(-11.2,3.6,-12.8,2.2,Z+.9,Z+5.2,hoch(v*7.2),'team' if v>0 else 'oliv',.3,.2,ns=2,kappe='sand',platten=2.4)
        S+=rohr((2.2,v*2.0,Z-1.6),(1.4,v*3.8,1.1),.2,'stahl',6,enden=False); S+=rohr((-.8,v*1.9,Z-1.5),(1.4,v*3.8,1.1),.13,'stahl',5,enden=False); S+=rad((1.4,v*4.2,1.1),1.1,.65)
    S+=rohr((10.2,0,Z-1.8),(10.6,0,.8),.17,'stahl',6,enden=False); S+=rad((10.6,0,.75),.75,.5)
    return S,dict(PROP01=(6.8,7.4,Z+2.2),PROP02=(6.8,-7.4,Z+2.2),ENGINE01=(5,7.4,Z+2.2),SMOKE01=(2,7.4,Z+3.6),SMOKE02=(-7,1,Z+2.4),WINGTIP01=(2,17,Z+2.8),WINGTIP02=(2,-17,Z+2.8))
