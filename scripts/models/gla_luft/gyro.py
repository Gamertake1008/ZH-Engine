from form import *
from bomber import propeller,rad
def bau():
    """Gyrokopter: offenes Rohrgestell mit Autositz, Mopedmotor und Druckpropeller, Maschinengewehr vorn, Kanister an der Seite"""
    Z=2.2; S=[]; A=((-4.2,0,Z+1.2),(2.2,1.6,1.8),.75); st=lambda a,b,r=.11:rohr(a,b,r,'stahl',6,enden=False)
    # Halbschale vorn, Windschild, Sitz
    S.append(rumpf([(6.6,Z+.1,.05,.05,.05),(6.2,Z+.1,.6,.5,.5),(5.0,Z+.1,1.05,.95,.85),(2.8,Z+.1,1.25,1.15,1.0),(.6,Z+.1,1.2,.7,1.0),(-1.6,Z,.9,.45,.8),(-2.4,Z,.6,.3,.6)],'sand',16,2.6,platten=2.2,flicken=.14))
    S.append(rumpf([(4.5,Z+.9,.55,.3,.2),(3.7,Z+1.1,.85,1.25,.2),(3.2,Z+1.15,.9,1.45,.2)],'glas',12,rahmen=(.05,.95),laengs=(.25,.75),loecher=2,ref=(3.5,0,Z)))
    S+=kiste((.9,0,Z+1.15),(1.3,1.1,.35),'tuchrot'); S+=kiste((.15,0,Z+1.9),(.3,1.1,1.6),'tuchrot',neig=-10)
    # Pilot mit Turban
    S.append(rumpf([(1.25,Z+2.0,.05,.05,.05),(1.2,Z+2.0,.42,.75,.7),(.55,Z+2.0,.48,.8,.75),(.5,Z+2.0,.05,.05,.05)],'braun',10,platten=9,flicken=0)); S.append(dreh((.9,0,Z+2.75),(0,0,1),[(0,.12),(.15,.26),(.4,.3),(.45,.42),(.7,.44),(.85,.25),(.9,.02)],'putz',10))
    for v in(1,-1): S+=rohr((.9,v*.45,Z+2.5),(2.3,v*.3,Z+1.7),.14,'pfosten',5); S+=rohr((1.2,v*.3,Z+1.35),(2.7,v*.4,Z+1.1),.19,'pfosten',5)
    # Mast, Motor, Leitwerktraeger
    S+=st((-.7,0,Z+.3),(-.4,0,Z+4.6),.16)+st((-2.4,.45,Z+.2),(-.5,.1,Z+3.6))+st((-2.4,-.45,Z+.2),(-.5,-.1,Z+3.6))
    S+=kiste((-2.4,0,Z+1.2),(1.5,1.1,1.2),'motor')
    for v in(1,-1): S+=rohr((-2.4,v*.5,Z+1.3),(-2.4,v*1.25,Z+1.5),.36,'lauf',8); S+=rohr((-2.6,v*.9,Z+.9),(-4.0,v*1.1,Z+.6),.13,'stahl',6)
    S.append(dreh((-3.2,0,Z+1.3),(-1,0,0),[(0,.3),(.45,.28),(.7,.05)],'stahl',8,knochen='PROP01')); S+=propeller((-3.7,0,Z+1.3),2.0,3,'PROP01',(-1,0,0),.34)
    for y in(.55,-.55): S+=st((-1.4,y,Z-.4),(-9.4,y*.5,Z-.1))
    S+=st((-5.2,.42,Z-.25),(-5.2,-.42,Z-.25))+st((-7.4,.36,Z-.18),(-7.4,-.36,Z-.18))
    h=hoch(); S+=fluegel(-6.9,2.9,-7.7,2.2,Z-.2,Z+2.4,h,'team',.2,.14,ns=2); S+=fluegel(-7.7,2.2,-8.1,1.6,Z+2.4,Z+3.0,h,'oliv',.14,.1,ns=1,platten=1.4)
    for v,l in((1,links(Z-.1)),(-1,rechts(Z-.1))):
        S+=fluegel(-7.3,1.8,-7.6,1.4,.3,2.5,l,'sand' if v>0 else 'hell',.18,.1,ns=2,platten=1.6); S+=fluegel(-7.4,1.6,-7.6,1.4,Z-.8,Z+1.3,hoch(v*2.5),'team',.14,.1,ns=1,kappe='sand')
    # Rotor
    S.append(dreh((-.4,0,Z+4.4),(0,0,1),[(0,.42),(.4,.42),(.6,.15)],'motor',9,knochen='ROTOR01')); S+=propeller((-.4,0,Z+4.7),9.2,2,'ROTOR01',(0,0,1),.42)
    # Stummel mit Kanistern und Raketen vom Schrottplatz, Panzerblech
    for v in(1,-1):
        S+=fluegel(1.6,1.7,1.4,1.4,1.0,3.3,links(Z-.1) if v>0 else rechts(Z-.1),'team' if v>0 else 'oliv',.22,.16,ns=1,kappe='sand',platten=1.8)
        S.append(dreh((-.6,v*2.9,Z-.6),(1,0,0),[(0,.2),(.15,.3),(2.6,.3),(3.2,.2),(3.6,.02)],'rakete',9)); S+=kiste((.8,v*2.9,Z-.25),(1.0,.12,.3),'dunkel',seiten='xXyY')
        S+=kiste((2.6,v*1.34,Z+.3),(2.2,.12,1.2),'wellblech' if v>0 else 'grau',dreh_=v*3,seiten='xXyYzZ',platten=2)
        S+=st((.4,v*.7,Z-.7),(-.6,v*2.3,.7),.12)+st((-1.8,v*.5,Z-.4),(-.6,v*2.3,.7),.09); S+=rad((-.6,v*2.5,.62),.62,.4)
    S+=fass((-1.0,1.35,Z+.5),(0,0,1),.42,1.3,'fassrot',9,zeichen=0)
    S+=st((5.0,0,Z-.6),(5.3,0,.6),.11); S+=rad((5.3,0,.52),.52,.35)
    # Maschinengewehr auf der Nase
    S+=st((4.9,.0,Z+.9),(4.9,.0,Z+1.7),.09); S+=kiste((4.7,0,Z+1.85),(1.5,.32,.36),'motor'); S+=rohr((5.4,0,Z+1.88),(8.4,0,Z+1.92),.1,'lauf',6); S+=kiste((4.6,.42,Z+1.75),(.6,.5,.5),'oliv',platten=2,flicken=0)
    return S,dict(PROP01=(-3.2,0,Z+1.3),ROTOR01=(-.4,0,Z+4.4),ENGINE01=(-2.4,0,Z+1.2),SMOKE01=(-2.4,.3,Z+2),WEAPONA01=(2.8,2.9,Z-.6),WEAPONA02=(2.8,-2.9,Z-.6),WEAPONB01=(8.4,0,Z+1.9))
