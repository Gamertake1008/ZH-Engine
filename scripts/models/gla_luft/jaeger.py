from form import *
def bau():
    """Alter Abfangjaeger, aus Schrottteilen geflickt: Nasen-Lufteinlass, Deltafluegel, Raketen vom Buggy"""
    Z=3.5; S=[]; A=((-14,0,Z),(6,4,3.5),.75)
    S.append(rumpf([(15.3,Z,1.22,1.22,1.22),(14.2,Z,1.45,1.45,1.45),(12,Z,1.7,1.72,1.7),(8.5,Z,1.95,2.0,1.95),(3,Z,2.1,2.15,2.05),(-4,Z,2.05,2.1,2.0),(-9,Z,1.9,1.9,1.85),(-12.6,Z,1.65,1.65,1.65)],'sand',18,platten=4.0,flicken=.07,russ=[A]))
    S.append(rumpf([(15.3,Z,1.22,1.22,1.22),(15.45,Z,1.12,1.12,1.12),(15.2,Z,1.0,1.0,1.0)],'stahl',18,ref=(13,0,Z)))
    S.append(rumpf([(15.2,Z,1.0,1.0,1.0),(13.4,Z,.85,.85,.85)],'schwarz',14,ref='innen',dichte=.3))
    S.append(dreh((13.3,0,Z),(1,0,0),[(0,.84),(.9,.74),(2.0,.42),(3.0,.02)],'sprengkopf',12))
    S+=rohr((13.8,0,Z-1.3),(18.4,0,Z-1.3),.07,'stahl',5)
    S.append(rumpf([(-12.6,Z,1.65,1.65,1.65),(-12.9,Z,1.5,1.5,1.5),(-15.4,Z,1.3,1.3,1.3)],'duese',18))
    S.append(rumpf([(-15.4,Z,1.3,1.3,1.3),(-15.4,Z,1.12,1.12,1.12),(-13.2,Z,.95,.95,.95)],'dunkel',18,ref='innen',dichte=.5))
    S.append(scheibe((-13.2,0,Z),(-1,0,0),.96,'glut',14))
    # Kanzel mit Rueckenwulst
    S.append(rumpf([(10.6,Z+1.55,.25,.2,.4),(9.6,Z+1.5,.8,.85,.4),(8.2,Z+1.55,1.0,1.42,.4),(6.7,Z+1.6,1.0,1.45,.4),(5.6,Z+1.65,.95,1.2,.4)],'glas',14,rahmen=(.3,.78,.99),loecher=3,dichte=1.2))
    S.append(rumpf([(5.6,Z+1.65,1.0,1.25,.4),(3,Z+1.6,.95,1.05,.4),(-3,Z+1.4,.8,.95,.4),(-7,Z+1.2,.6,.8,.4)],'hell',12,flicken=.12,platten=2.6))
    # Fluegel: rechts mit Wellblech geflickt, links Blech; Spitzen in Spielerfarbe
    for v,l in((1,links(Z-.35,-.05)),(-1,rechts(Z-.35,-.05))):
        S+=fluegel(5.6,12.0,-3.35,4.1,1.7,8.9,l,'sand',.55,.3,ns=5,flicken=.07,platten=3.4,russ=[A])
        S+=fluegel(-3.35,4.1,-5.3,2.3,8.9,10.6,l,'team',.3,.2,ns=2,kappe='team',stile=(None,'sand'))
        S+=fluegel(-8.6,4.6,-13.2,1.9,1.5,6.3,l,'oliv' if v<0 else 'sand',.35,.18,ns=3,platten=2.4,russ=[A])
        S+=kiste((-2.2,v*6.1,Z-.35),(5.4,.12,.95),'stahl')               # Grenzschichtzaun
        for i,y in enumerate((4.3,7.0)):                                 # Raketen auf Schienen
            z=Z-1.0-.05*y; x=-1.6-1.5*i; S+=kiste((x,v*y,z+.18),(3.2,.22,.5),'dunkel',seiten='xXyY'); S.append(dreh((x-3.1,v*y,z-.35),(1,0,0),[(0,.22),(.15,.34),(4.9,.34),(5.6,.24),(6.3,.02)],'rakete',9)); S.append(scheibe((x-3.1,v*y,z-.35),(-1,0,0),.23,'schwarz',9,dichte=.4))
            for w_ in(45,135,225,315):
                c,s=math.cos(math.radians(w_)),math.sin(math.radians(w_)); o=np.array((x-2.6,v*y,z-.35)); n=(0,-s,c)
                for q in(1,-1): S.append(viereck(o+(.7,.3*c,.3*s),o+(-.5,.3*c,.3*s),o+(-.5,.85*c,.85*s),o+(.0,.85*c,.85*s),'oliv',np.array(n)*q,dichte=.6,flicken=0))
    S+=kiste((-1.6,-5.1,Z-.02),(3.6,3.0,.14),'wellblech',dreh_=7,seiten='xXyYZ')
    S+=kiste((-3.6,3.4,Z+.02),(2.4,2.0,.12),'grau',dreh_=-9,seiten='xXyYZ',platten=3)
    S+=kiste((3.4,1.95,Z+.35),(3.4,.14,1.5),'grau',dreh_=1,seiten='xXyYzZ',platten=3.6)
    # Seitenleitwerk mit Band in Spielerfarbe
    h=hoch(); S+=fluegel(-3.8,9.4,-7.3,6.9,Z+1.7,Z+4.3,h,'sand',.5,.4,ns=2,flicken=.1,platten=2.8,russ=[A]); S+=fluegel(-7.3,6.9,-9.85,5.1,Z+4.3,Z+6.2,h,'team',.42,.36,ns=2); S+=fluegel(-9.85,5.1,-11.5,3.9,Z+6.2,Z+7.4,h,'oliv',.38,.25,ns=1,platten=2)
    S+=fluegel(-8.4,4.2,-10.2,2.4,-(Z-1.7),-(Z-3.0)-.05,lambda x,s,t:(x,t,-s),'oliv',.25,.15,ns=1)
    S+=rohr((-9.5,0,Z+6.7),(-16.4,0,Z+6.7),.09,'stahl',5)
    # Zusatztank: Fass unter dem Rumpf
    S+=fass((.5,0,Z-2.6),(1,0,0),.8,4.6,'fassrot'); S+=kiste((1.6,0,Z-2.0),(.25,1.9,.9),'dunkel',seiten='xXyY'); S+=kiste((-.8,0,Z-2.0),(.25,1.9,.9),'dunkel',seiten='xXyY')
    return S,dict(ENGINE01=(-14,0,Z),BURNERFX01=(-15.6,0,Z),SMOKE01=(4,0,Z+2),SMOKE02=(-6,1,Z+1.6),WINGTIP01=(-6,10.6,Z-.9),WINGTIP02=(-6,-10.6,Z-.9),WEAPONA01=(-1.6,4.3,1.3),WEAPONA02=(-1.6,-4.3,1.3),WEAPONA03=(-3.1,7,1.2),WEAPONA04=(-3.1,-7,1.2))
