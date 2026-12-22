from form import *
from bomber import propeller,rad
def bau():
    """Alter Transporthubschrauber: Panzerplatten, Raketentoepfe, Tuerschuetze, Fassbomben an der Seite"""
    Z=3.9; S=[]; A=((-4,0,Z+3.6),(6,2.6,2.2),.75)
    S.append(rumpf([(12.0,Z-.85,.02,.02,.02,2.2),(11.9,Z-.8,.5,.36,.42,2.2),(11.4,Z-.7,.95,.75,.85,2.4),(10.6,Z-.4,1.8,1.4,1.5,2.6),(9.0,Z-.1,2.4,2.2,2.1,2.8),(6.5,Z,2.6,2.6,2.3,3.2),(0,Z,2.65,2.7,2.35,3.4),(-5.5,Z+.1,2.5,2.6,2.2,3.2),(-9.0,Z+.9,1.5,1.7,1.5,2.6),(-11.5,Z+1.4,.95,1.1,.95,2.2),(-20.5,Z+1.9,.55,.65,.55,2)],'sand',20,platten=3.6,flicken=.09,russ=[A]))
    S.append(rumpf([(11.0,Z+.0,1.3,.2,.5,2.6),(9.7,Z+.4,2.0,1.35,.8,2.8),(8.2,Z+.7,2.42,1.75,.9,3),(6.6,Z+.9,2.5,1.76,.9,3.2)],'glas',16,rahmen=(.02,.36,.68,.98),laengs=(.3,.5,.7),loecher=5,dichte=1.2,ref=(8,0,Z)))
    # Triebwerke auf dem Dach
    for v in(1,-1):
        S.append(rumpf([(5.6,Z+3.35,.72,.72,.72),(5.2,Z+3.4,.85,.85,.85),(1.0,Z+3.45,.9,.9,.9),(-1.6,Z+3.3,.75,.8,.8)],'hell' if v>0 else 'oliv',12,cy=v*1.0,platten=2.4,flicken=.1,russ=[A])); S.append(scheibe((5.45,v*1.0,Z+3.38),(1,0,0),.78,'stern',12,dichte=.8)); S+=rohr((-.4,v*1.5,Z+3.4),(-1.8,v*2.35,Z+3.6),.42,'duese',9,enden=False); S.append(scheibe((-1.75,v*2.32,Z+3.59),(-.85,v*.52,.12),.40,'schwarz',9,dichte=.4))
    S.append(rumpf([(2.4,Z+3.9,.5,.5,.5,3),(1.6,Z+4.0,1.1,.9,.7,3),(-2.2,Z+3.8,1.2,.9,.8,3),(-5.6,Z+2.9,.7,.5,.6,2.6)],'graugruen',12,platten=2.4,flicken=.15,russ=[A]))
    S+=rohr((0,0,Z+4.6),(0,0,Z+6.0),.3,'stahl',8,knochen='ROTOR01'); S.append(dreh((0,0,Z+5.75),(0,0,1),[(0,.75),(.35,.75),(.55,.3)],'motor',10,knochen='ROTOR01')); S+=propeller((0,0,Z+6.0),15.5,5,'ROTOR01',(0,0,1),.52)
    # Heck mit Seitenflosse in Spielerfarbe
    h=hoch(); S+=fluegel(-17.2,4.0,-20.4,2.6,Z+2.2,Z+4.4,h,'sand',.5,.4,ns=2,platten=2.2); S+=fluegel(-20.4,2.6,-22.0,1.9,Z+4.4,Z+6.4,h,'team',.4,.3,ns=2)
    for l in(links(Z+1.8),rechts(Z+1.8)): S+=fluegel(-16.2,1.9,-16.9,1.3,.4,3.4,l,'oliv',.22,.14,ns=1,platten=2)
    S+=rohr((-21.6,.1,Z+5.6),(-21.6,.8,Z+5.6),.22,'stahl',7,knochen='ROTOR02'); S+=propeller((-21.6,.85,Z+5.6),2.6,3,'ROTOR02',(0,1,0),.26)
    # Tueren, Tuerschuetze, Panzerung
    for v in(1,-1):
        S.append(viereck((3.6,v*2.70,Z-1.6),(.6,v*2.70,Z-1.6),(.6,v*2.70,Z+1.6),(3.6,v*2.70,Z+1.6),'schwarz',(0,v,0))); S+=kiste((-1.6,v*2.78,Z+.0),(2.9,.14,3.3),'sand',seiten='xXyYzZ',platten=3,flicken=.2)
        S+=kiste((2.1,v*2.95,Z-.9),(2.6,.14,1.3),'grau',dreh_=v*2,platten=3); S+=rohr((2.3,v*2.5,Z+.2),(2.9,v*4.6,Z+.1),.12,'lauf',6); S+=kiste((2.2,v*2.75,Z+.2),(.45,.8,.45),'motor')
        S+=kiste((7.2,v*2.68,Z-.6),(3.2,.16,1.9),'oliv' if v>0 else 'wellblech',dreh_=v*3,neig=2,platten=2.4)
        for x in(-3.9,-5.0): S.append(viereck((x+.35,v*2.62,Z+.6),(x-.35,v*2.60,Z+.6),(x-.35,v*2.56,Z+1.3),(x+.35,v*2.58,Z+1.3),'schwarz',(0,v,0)))
        # Stummelfluegel: Raketentopf aussen, Fassbombe innen
        l=links(Z+.4,-.10) if v>0 else rechts(Z+.4,-.10); S+=fluegel(-1.6,3.0,-2.0,2.2,2.5,6.6,l,'team',.4,.3,ns=2,kappe='sand',stile=(None,'sand'))
        y=v*6.0; z=Z-1.0; S+=kiste((-3.0,y,z+.75),(1.6,.2,.6),'dunkel',seiten='xXyY'); S.append(dreh((-5.2,y,z),(1,0,0),[(0,.62),(.2,.72),(3.9,.72),(4.1,.66)],'graugruen',12,platten=2,flicken=0)); S.append(scheibe((-1.1,y,z),(1,0,0),.66,'dunkel',12)); S.append(scheibe((-5.2,y,z),(-1,0,0),.62,'dunkel',12))
        for a in range(6): q=math.radians(60*a); S.append(dreh((-1.5,y+.40*math.cos(q),z+.40*math.sin(q)),(1,0,0),[(0,.15),(.55,.15),(.95,.02)],'sprengkopf',7,dichte=.8))
        S+=fass((-3.0,v*4.0,Z-1.15),(1,0,0),.82,2.7,'fassrot' if v>0 else 'fassgruen',12); S+=kiste((-3.0,v*4.0,Z-.15),(1.4,.2,.5),'dunkel',seiten='xXyY')
        # Fahrwerk
        S+=rohr((-4.2,v*2.3,Z-1.2),(-4.6,v*3.3,1.0),.17,'stahl',6,enden=False); S+=rohr((-6.4,v*1.9,Z-1.0),(-4.6,v*3.3,1.0),.12,'stahl',5,enden=False); S+=rad((-4.6,v*3.5,.95),.95,.6)
    S+=rohr((8.0,0,Z-1.8),(8.4,0,.8),.16,'stahl',6,enden=False); S+=rad((8.4,.3,.75),.75,.35); S+=rad((8.4,-.3,.75),.75,.35)
    S+=rohr((9.6,.9,Z-1.4),(12.8,.9,Z-1.6),.13,'lauf',6); S+=kiste((9.3,.9,Z-1.5),(1.0,.5,.5),'motor')
    return S,dict(ROTOR01=(0,0,Z+5.6),ROTOR02=(-21.6,.5,Z+5.6),ENGINE01=(0,0,Z+4),SMOKE01=(-1,1,Z+4.5),SMOKE02=(-7,0,Z+3),WEAPONA01=(-1,6,Z-1),WEAPONA02=(-1,-6,Z-1),WEAPONB01=(12.8,.9,Z-1.6))
