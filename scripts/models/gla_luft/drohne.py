from form import *
from bomber import propeller
def bau():
    """Selbstmord-Drohne: Nurfluegler aus Blech und Sperrholz, vorn ein Raketensprengkopf, hinten ein Mopedmotor"""
    Z=1.7; S=[]; A=((-5.5,0,Z),(2.6,1.6,2),.75)
    S.append(dreh((3.6,0,Z),(1,0,0),[(0,.86),(.12,.98),(1.6,.98),(2.6,.8),(3.5,.4),(4.0,.03)],'sprengkopf',14))
    S+=rohr((7.4,0,Z),(8.3,0,Z),.07,'stahl',5)
    S.append(rumpf([(3.6,Z,.86,.86,.86,2.2),(3.0,Z,.95,.95,.85,2.6),(0,Z,1.0,1.0,.85,2.8),(-3.4,Z,.95,.9,.8,2.8),(-4.6,Z,.75,.75,.7,2.6)],'sand',14,platten=2.2,flicken=.16,russ=[A]))
    for v,l in((1,links(Z-.15,.03)),(-1,rechts(Z-.15,.03))):
        S+=fluegel(3.0,8.0,-1.9,3.6,.75,5.1,l,'sand' if v>0 else 'hell',.42,.24,ns=4,platten=2.4,flicken=.13,russ=[A]); S+=fluegel(-1.9,3.6,-3.0,2.6,5.1,6.2,l,'team',.24,.18,ns=1,stile=(None,'sand'))
        S+=fluegel(-2.7,3.1,-4.0,1.9,Z-.7,Z+1.5,hoch(v*6.2),'team' if v>0 else 'oliv',.16,.1,ns=2,platten=1.8,kappe='oliv')
    S+=kiste((-.9,-2.7,Z+.12),(1.9,1.6,.08),'wellblech',dreh_=9,seiten='xXyYZ')
    # Sprengstoffbuendel, Kabel, Funkgeraet oben drauf
    S+=kiste((.9,0,Z+1.25),(2.3,1.35,.6),'sprengstoff',dreh_=0); S+=kiste((-1.2,.1,Z+1.2),(1.2,.95,.55),'motor',dreh_=5); S+=rohr((-1.5,.4,Z+1.4),(-2.6,.6,Z+3.2),.045,'lauf',4)
    for a,b in(((.2,.3,Z+1.58),(-.9,.3,Z+1.52)),((1.3,-.35,Z+1.56),(-.8,-.2,Z+1.5)),((1.9,.3,Z+1.4),(3.4,.2,Z+.95))): S+=rohr(a,b,.055,'fassrot',4,enden=False,zeichen=0)
    # Motor frei am Heck
    S+=kiste((-5.0,0,Z+.1),(1.0,1.0,1.0),'motor'); 
    for v in(1,-1): S+=rohr((-5.0,v*.5,Z+.1),(-5.0,v*1.25,Z+.2),.33,'lauf',8); S+=rohr((-5.0,v*.9,Z-.2),(-6.1,v*1.1,Z-.5),.13,'stahl',6)
    S.append(dreh((-5.5,0,Z+.1),(-1,0,0),[(0,.3),(.3,.28),(.6,.05)],'stahl',8,knochen='PROP01')); S+=propeller((-5.8,0,Z+.1),1.9,2,'PROP01',(-1,0,0),.3)
    # Kufen aus Rohr
    for v in(1,-1): S+=rohr((2.2,v*.9,.25),(-3.2,v*.9,.25),.1,'stahl',5); S+=rohr((1.4,v*.9,.25),(1.0,v*.6,Z-.6),.08,'stahl',5,enden=False); S+=rohr((-2.2,v*.9,.25),(-1.8,v*.6,Z-.6),.08,'stahl',5,enden=False)
    return S,dict(PROP01=(-5.5,0,Z+.1),ENGINE01=(-5,0,Z),SMOKE01=(-4,0,Z+.8),WINGTIP01=(-4,6.2,Z),WINGTIP02=(-4,-6.2,Z))
