from form import *
from bomber import propeller,rad
def bau():
    """Giftsprueher: alter Doppeldecker vom Feld, Gifttank hinter dem Motor, Spruehrohr mit Duesen unter dem Fluegel"""
    Z=3.6; S=[]; A=((9,0,Z-.5),(5,2.4,2.2),.75); st=lambda a,b,r=.1:rohr(a,b,r,'stahl',5,enden=False)
    S.append(rumpf([(11.2,Z,1.5,1.5,1.5),(10.8,Z,1.75,1.75,1.75),(9.2,Z,1.8,1.8,1.8),(8.6,Z,1.6,1.6,1.7,2.4),(4,Z,1.6,1.7,1.7,2.8),(0,Z,1.55,1.7,1.65,2.8),(-6,Z+.3,1.05,1.2,1.1,2.6),(-13.4,Z+.8,.35,.6,.4,2.2)],'sand',18,platten=3.2,flicken=.1,russ=[A]))
    S.append(scheibe((11.0,0,Z),(1,0,0),1.5,'stern',18)); S.append(dreh((11.0,0,Z),(1,0,0),[(0,.55),(.6,.5),(1.5,.05)],'stahl',10,knochen='PROP01')); S+=propeller((11.8,0,Z),4.0,2,'PROP01',(1,0,0),.5)
    S+=rohr((9.4,1.5,Z-1.1),(6.4,1.85,Z-1.3),.22,'lauf',7)
    # Kanzel weit hinten, Gifttank davor
    S.append(rumpf([(1.4,Z+1.6,.9,.3,.3,2.6),(.4,Z+1.6,1.05,1.35,.3,2.8),(-1.6,Z+1.6,1.05,1.45,.3,2.8),(-2.9,Z+1.5,.8,.5,.3,2.6)],'glas',14,rahmen=(.05,.45,.95),laengs=(.3,.5,.7),loecher=3,dichte=1.2,ref=(-.5,0,Z+1)))
    S.append(dreh((2.2,0,Z+2.2),(1,0,0),[(0,.3),(.35,1.1),(4.4,1.1),(4.8,.3)],'gifttank',16)); S+=kiste((4.6,0,Z+3.4),(.9,.9,.4),'warn')
    # Zwei Tragflaechenpaare mit Streben
    for v in(1,-1):
        L=links if v>0 else rechts
        S+=fluegel(6.2,4.6,5.8,4.4,0,13.0,L(Z+4.7,.02),'sand' if v>0 else 'hell',.42,.3,ns=4,platten=3.6,flicken=.07); S+=fluegel(5.8,4.4,5.0,3.2,13.0,15.6,L(Z+4.7,.02),'team',.3,.2,ns=1,stile=(None,'sand'))
        S+=fluegel(4.8,4.2,4.4,3.8,1.3,12.0,L(Z-1.0,.04),'oliv' if v>0 else 'sand',.4,.28,ns=4,platten=3.4,flicken=.07)
        S+=kiste((3.2,v*7.4,Z+5.05),(2.8,2.6,.12),'wellblech',dreh_=v*8,seiten='xXyYZ')
        for x in(4.9,2.2): S+=st((x,v*9.6,Z-.5),(x,v*9.8,Z+4.8),.12)+st((x,v*1.2,Z+1.3),(x,v*2.0,Z+4.7),.12)
        S+=st((3.6,v*1.6,Z-.8),(3.6,v*9.7,Z+4.7),.05)+st((3.6,v*1.8,Z+4.6),(3.6,v*9.6,Z-.5),.05)
        # Spruehrohr
        S+=rohr((.2,v*.9,Z-1.5),(.2,v*11.6,Z-1.1),.14,'fassgruen',6,zeichen=0)
        for y in np.arange(2.2,11.6,1.5): S+=rohr((.2,v*y,Z-1.55+.037*y),(-.5,v*y,Z-2.0+.037*y),.1,'gift',5)
        S+=fass((3.0,v*5.2,Z-1.9),(1,0,0),.72,2.6,'fassgruen',11)
        S+=fluegel(-10.4,3.0,-11.4,2.0,.3,4.6,L(Z+1.0),'sand',.26,.16,ns=2,platten=2.4)
        S+=st((6.2,v*1.2,Z-1.4),(6.8,v*2.4,1.0),.16)+st((3.8,v*1.2,Z-1.5),(6.8,v*2.4,1.0),.11); S+=rad((6.8,v*2.75,1.05),1.05,.6)
    S+=st((-1.0,0,Z-1.4),(.2,.9,Z-1.5),.14)
    h=hoch(); S+=fluegel(-10.0,3.8,-11.2,2.9,Z+.9,Z+2.8,h,'team',.28,.22,ns=1); S+=fluegel(-11.2,2.9,-12.0,2.0,Z+2.8,Z+4.0,h,'oliv',.22,.14,ns=1,platten=2)
    S+=st((-12.6,0,Z+.5),(-13.0,0,.5),.1); S+=rad((-13.0,0,.42),.42,.3)
    return S,dict(PROP01=(11.0,0,Z),ENGINE01=(9,0,Z),SMOKE01=(8,0,Z+1.8),SMOKE02=(0,1,Z+1.6),WINGTIP01=(3,15.6,Z+5),WINGTIP02=(3,-15.6,Z+5),WEAPONA01=(-.5,5,Z-2),WEAPONA02=(-.5,-5,Z-2))
