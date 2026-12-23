"""Eigene Flugzeuge der drei Unterfraktionen: jedes ein anderes Muster mit eigenem Rumpf, nicht nur ein anderer Anstrich.
Panzer: J-16, JH-7, GJ-11, Hubschrauber mit zwei Gegenlaufrotoren und Schubschraube, Schwebekran.
Infanterie: J-7, Doppeldecker Y-5, Tandemfluegel-Drohne, Z-9W, Kleinhubschrauber.
Atom: J-36 (drei Triebwerke, kein Leitwerk), Ueberschallbomber, WZ-7 mit Ringfluegel, Untertasse, Kugel im Rotorring."""
from stil import *
W=(1,-1)
def hoheit(*a,**k): import luft; return luft.hoheit(*a,**k)
def nummer(*a,**k): import luft; return luft.nummer(*a,**k)
def seite(v): return links if v>0 else rechts
def bug_rad(x,z,r=.8): return rohr((x,0,z),(x+.2,0,r),.16,'stahl',6,enden=False)+rad((x+.2,r*.42,r),r,r*.5)+rad((x+.2,-r*.42,r),r,r*.5)
def bein(x,y,z,v,r=.95,b=.6): return rohr((x,v*y,z),(x-.3,v*(y+.3),r),.17,'stahl',6,enden=False)+rad((x-.3,v*(y+.45),r),r,b)
def flanke(x0,c0,x1,c1,y,z0,z1,stil_,**k): return fluegel(x0,c0,x1,c1,z0,z1,lambda x,s,t:(x,y+t,s),stil_,**{**dict(ns=3,platten=3),**k})
# ================================================================== Panzergeneral
def j16(f):
    """J-16: breiter Flanker mit Haengebauch, zwei Seitenleitwerken, Kasten-Triebwerken und langem Heckstachel"""
    Z=3.8; S=[]
    S.append(rumpf([(23.4,Z+.35,.04,.03,.03),(22.0,Z+.4,.62,.55,.55),(19.4,Z+.6,1.25,1.15,1.15),(16.4,Z+.85,1.55,1.5,1.5),(12.0,Z+1.0,1.6,1.7,1.6),(6.0,Z+1.0,1.9,1.45,1.2,2.4),(0,Z+1.0,2.1,1.1,.8,2.6),(-9,Z+.95,1.5,.7,.6,2.6),(-17.5,Z+.9,.55,.5,.5),(-20.4,Z+.9,.1,.1,.1)],'sand',22,platten=5)); S.append(rumpf([(23.5,Z+.35,.04,.03,.03),(22.0,Z+.4,.64,.57,.57),(20.4,Z+.52,1.08,.98,.98)],'graugruen',18,platten=99,tarn=0))
    S.append(rumpf([(17.6,Z+2.2,.2,.15,.3),(16.2,Z+2.3,.95,1.0,.4),(13.4,Z+2.5,1.12,1.35,.4),(10.4,Z+2.5,1.05,1.2,.4),(7.8,Z+2.3,.6,.5,.4)],'glas',18,rahmen=(.03,.36,.97),dichte=1.3)); S.append(rumpf([(8.6,Z+2.2,.8,.7,.4),(2,Z+1.9,1.1,.55,.4),(-6,Z+1.6,.7,.3,.3)],'hell',12,platten=4)); S+=rohr((23.4,0,Z+.35),(26.0,0,Z+.35),.06,'stahl',5)
    for v in W:
        L=seite(v); l=L(Z+1.0,-.015)
        S+=wanne([(-14.6,Z-.9,Z+1.2,.95,1.0),(-4,Z-1.5,Z+1.1,1.05,1.1),(6.0,Z-1.7,Z+.6,1.05,1.05),(7.6,Z-1.2,Z+.6,1.0,1.0)],'hell',vorn='schwarz',cy=v*2.5,platten=4)
        S+=fluegel(11.6,16,3.4,9.0,1.3,4.0,l,'sand',.9,.75,ns=3,platten=5); S+=fluegel(3.4,9.0,-5.6,3.2,4.0,12.6,l,'sand',.75,.3,ns=5,platten=5); S+=fluegel(-5.6,3.2,-6.6,2.4,12.6,13.6,l,'team',.3,.2,ns=1); S+=lenkwaffe((-8.6,v*13.8,Z+.75),6.4,.24)
        S+=flanke(-6.4,6.4,-11.4,3.0,v*3.7,Z+1.0,Z+6.6,'sand',d0=.42,d1=.24) if 0 else fluegel(-6.4,6.4,-11.4,3.0,Z+1.0,Z+6.6,lambda x,s,t,v=v:(x,v*3.7+t,s),'sand',.42,.24,ns=3,platten=3); S+=fluegel(-11.4,3.0,-12.4,2.4,Z+6.6,Z+7.8,lambda x,s,t,v=v:(x,v*3.7+t,s),'team',.24,.18,ns=1,kappe='team')
        S+=hoheit((-11.0,v*3.96,Z+4.2),(0,v,0),(0,0,1),1.7); S+=fluegel(-11.0,5.4,-16.4,2.6,2.6,8.2,L(Z+.5,-.02),'oliv',.35,.2,ns=3,platten=3)
        S+=[rumpf([(-14.4,Z+.15,1.15,1.05,1.05),(-16.0,Z+.15,1.12,1.02,1.02),(-18.2,Z+.15,.88,.82,.82)],'duese',16,cy=v*2.5),scheibe((-18.0,v*2.5,Z+.15),(-1,0,0),.8,'glut',14)]
        S+=hoheit((-3.8,v*8.6,Z+1.24),(0,0,1),(1,0,0),1.9); S+=nummer((14.6,v*1.6,Z+.7),(.03,v,.1),(0,0,1),1.0,'6162')
        for y in(5.4,8.2,10.6): S+=kiste((-1.6-.5*(y-5.4),v*y,Z+.45),(3.4,.2,.6),'grau',seiten='xXyYz'); S+=lenkwaffe((-5.2-.5*(y-5.4),v*y,Z-.1),7.0,.36,'gefechtskopf' if y<9 else 'rakete')
        S+=bein(-3.4,2.5,Z-1.2,v,1.1,.7)
    S+=dreh((-3.6,0,Z-1.0),(1,0,0),[(0,.1),(1.2,.72),(7.4,.72),(9.4,.05)],'graugruen',14) if 0 else [dreh((-3.6,0,Z-1.0),(1,0,0),[(0,.1),(1.2,.72),(7.4,.72),(9.4,.05)],'graugruen',14)]; S+=bug_rad(12.6,Z-.4)
    return S,dict(ENGINE01=(-17,2.5,Z),SMOKE01=(4,0,Z+2),SMOKE02=(-8,1,Z+1.6),WINGTIP01=(-7,13.6,Z+.8),WINGTIP02=(-7,-13.6,Z+.8),WEAPONA01=(0,5.4,Z),WEAPONA02=(0,-5.4,Z),WEAPONA03=(-1,8.2,Z),WEAPONA04=(-1,-8.2,Z))
def jh7(f):
    """JH-7 Fliegender Leopard: Schulterdecker, zwei Mann, dicker Rumpf mit Halbkegel-Einlaeufen, ein hohes Seitenleitwerk"""
    Z=5.0; S=[]
    S.append(rumpf([(27.0,Z-.3,.05,.05,.05),(25.0,Z-.2,.95,.9,.9),(22.0,Z,1.7,1.6,1.6),(18,Z+.2,2.0,1.9,1.9),(13.6,Z+.2,2.1,2.1,2.0,2.4)],'sand',20,platten=5)); S.append(rumpf([(13.6,Z+.2,2.2,2.1,2.0,2.4),(12.6,Z+.2,3.5,1.9,2.0,3.4),(2,Z+.2,3.7,2.0,2.1,3.6),(-10,Z+.3,3.3,1.8,1.7,3.2),(-19,Z+.4,2.5,1.4,1.3,3)],'sand',22,platten=6)); S.append(rumpf([(27.1,Z-.3,.05,.05,.05),(25.0,Z-.2,.97,.92,.92),(23.4,Z-.1,1.38,1.3,1.3)],'schwarz',18))
    S.append(rumpf([(21.6,Z+1.5,.4,.15,.3),(19.8,Z+1.8,1.25,1.1,.4),(17.0,Z+2.0,1.4,1.45,.4),(13.0,Z+2.0,1.3,1.35,.4),(10.6,Z+1.9,.9,.7,.4)],'glas',20,rahmen=(.02,.3,.6,.97),laengs=(.5,),dichte=1.3)); S.append(rumpf([(11.4,Z+1.9,1.1,.9,.4),(4,Z+2.0,1.3,.7,.4),(-9,Z+1.8,.8,.4,.4)],'hell',12,platten=5))
    for v in W:
        L=seite(v); l=L(Z+1.9,-.05); S+=[scheibe((12.8,v*2.75,Z+.2),(1,0,0),1.05,'schwarz',16),rumpf([(14.2,Z+.2,.05,.05,.05),(12.4,Z+.2,.62,.8,.8),(10.6,Z+.2,.7,.9,.9)],'hell',12,cy=v*2.35)]
        S+=fluegel(6.4,12.4,-4.6,4.4,3.2,12.6,l,'sand',.8,.4,ns=5,platten=5); S+=fluegel(-4.6,4.4,-6.6,3.0,12.6,14.6,l,'team',.4,.2,ns=1,kappe='team'); S+=kiste((-1.4,v*9.2,Z+1.8),(7.4,.18,.9),'grau')
        S+=fluegel(-15.6,6.2,-21.4,3.0,2.3,8.6,L(Z+.4,-.03),'oliv',.4,.22,ns=3,platten=3); S+=hoheit((-2.2,v*7.4,Z+2.02),(0,0,1),(1,0,0),2.1); S+=nummer((19.2,v*2.0,Z+.5),(.04,v,.05),(0,0,1),1.2,'8161'); S+=hoheit((-6.6,v*3.52,Z+.5),(0,v,0),(0,0,1),1.7)
        S+=[rumpf([(-18.8,Z+.45,1.15,1.15,1.15),(-20.6,Z+.45,1.1,1.1,1.1),(-22.6,Z+.45,.86,.86,.86)],'duese',16,cy=v*1.25),scheibe((-22.4,v*1.25,Z+.45),(-1,0,0),.82,'glut',14)]
        for y,x in((5.6,2.2),(10.4,-2.4)): S+=kiste((x,v*y,Z+1.0),(3.6,.25,1.1),'grau'); S+=[dreh((x-5.0,v*y,Z-.1),(1,0,0),[(0,.4),(.4,.62),(7.6,.62),(9.0,.3),(9.6,.03)],'gefechtskopf',14)]+[Stueck([[(x+.8,v*y+s*.5,Z-.1),(x-.8,v*y+s*1.7,Z-.1)],[(x-.8,v*y+s*.5,Z-.1),(x-1.4,v*y+s*1.7,Z-.1)]],'grau',('dir',0,0,o)) for s in W for o in W]
        S+=fluegel(-15.0,4.4,-18.4,2.4,0,1.9,lambda x,s,t,v=v:(x,v*(1.6+s*.45)+t,Z-1.0-s),'oliv',.25,.15,ns=1); S+=bein(-4.0,3.0,Z-1.6,v,1.15,.8); S+=kiste((15.6,v*2.15,Z+.0),(6.4,.18,2.2),'grau',platten=2.4)
    h=hoch(); S+=fluegel(-9.4,10.6,-18.6,4.4,Z+2.0,Z+8.6,h,'sand',.6,.35,ns=3,platten=4); S+=fluegel(-18.6,4.4,-20.6,3.2,Z+8.6,Z+10.2,h,'team',.35,.25,ns=1,kappe='team')
    for v in W: S+=hoheit((-18.0,v*.34,Z+5.8),(0,v,0),(0,0,1),1.8)
    S+=bug_rad(17.4,Z-1.6,.95); return S,dict(ENGINE01=(-21,1.25,Z+.4),ENGINE02=(-21,-1.25,Z+.4),SMOKE01=(0,0,Z+3),SMOKE02=(-10,0,Z+2.4),WINGTIP01=(-8,14.6,Z+1.2),WINGTIP02=(-8,-14.6,Z+1.2),WEAPONA01=(3,5.6,Z-.2),WEAPONA02=(3,-5.6,Z-.2),WEAPONA03=(-2,10.4,Z-.2),WEAPONA04=(-2,-10.4,Z-.2))
def nurdrohne(P,Z,stil_o='sand',stil_u='oliv',platten=4):
    """Nurfluegel aus Schnitten (y, Vorderkante, Hinterkante, Dicke)"""
    S=[]
    for v in W:
        for (ya,va,ha,da),(yb,vb,hb,db) in zip(P,P[1:]):
            for o in W: S.append(Stueck([[(va+(ha-va)*q,v*ya,Z+o*da*t*(.66 if o>0 else .34)),(vb+(hb-vb)*q,v*yb,Z+o*db*t*(.66 if o>0 else .34))] for q,t in zip((0,.05,.16,.35,.62,1),(0,.44,.86,1.,.66,.05))],stil_o if o>0 else stil_u,('dir',0,0,o),platten=platten))
    return S
def gj11(f):
    """GJ-11 Scharfes Schwert: Nurfluegel ohne Cockpit, Einlauf oben"""
    Z=2.7; P=[(0,9.6,-4.2,1.9),(1.8,7.6,-5.6,1.7),(3.6,4.6,-4.4,1.1),(6.8,.6,-4.6,.6),(12.0,-5.8,-8.6,.24)]; S=nurdrohne(P,Z)
    S.append(rumpf([(5.6,Z+1.0,.9,.1,.3,3),(4.6,Z+1.15,1.1,.75,.4,3),(-1,Z+1.0,1.0,.6,.4,3),(-4.6,Z+.3,.8,.15,.3,3)],'hell',14,platten=3)); S.append(viereck((5.55,-.75,Z+1.05),(5.55,.75,Z+1.05),(4.7,.85,Z+1.8),(4.7,-.85,Z+1.8),'schwarz',(1,0,.6))); S.append(viereck((-4.3,-.8,Z+.2),(-4.3,.8,Z+.2),(-5.4,.6,Z+.1),(-5.4,-.6,Z+.1),'glut',(-.2,0,1)))
    S+=[dreh((6.6,0,Z-.75),(0,0,-1),[(0,.5),(.35,.42),(.55,.05)],'bildschirm',12)]
    for v in W:
        S.append(Stueck([[(-5.8,v*12.0,Z),(-6.6,v*12.7,Z)],[(-8.6,v*12.0,Z),(-8.6,v*12.7,Z)]],'team',('dir',0,0,1))); S.append(viereck((-3.6,v*9.6,Z+.30),(-4.8,v*11.0,Z+.24),(-7.6,v*11.0,Z+.16),(-6.6,v*9.6,Z+.2),'team',(0,0,1))); S+=hoheit((-2.0,v*6.8,Z+.44),(0,v*.05,1),(1,0,0),1.5); S+=nummer((5.4,v*1.7,Z+.95),(.2,v*.4,1),(1,0,0),.6,'61')
        S+=kiste((-.4,v*2.6,Z-.75),(2.6,.2,.5),'grau'); S+=lenkwaffe((-3.2,v*2.6,Z-1.15),5.2,.40,'gefechtskopf'); S+=bein(-2.2,1.6,Z-.4,v,.6,.35)
    S+=bug_rad(5.0,Z-.4,.5); return S,dict(ENGINE01=(-5,0,Z),SMOKE01=(-2,0,Z+1.4),WEAPONA01=(1,2.6,Z-1.1),WEAPONA02=(1,-2.6,Z-1.1),WINGTIP01=(-7,12,Z),WINGTIP02=(-7,-12,Z))
def tieger(f):
    """Schwerer Panzerhubschrauber: breiter Panzerrumpf, zwei Gegenlaufrotoren, Schubschraube hinten, H-Leitwerk"""
    Z=4.0; S=wanne([(-9.6,Z-.2,Z+1.6,.9,1.1),(-6,Z-1.8,Z+1.9,1.9,2.0),(4,Z-2.1,Z+2.0,2.2,2.3),(8.4,Z-2.0,Z+1.0,1.9,2.0),(11.6,Z-1.4,Z-.3,1.2,1.3)],'sand',oben='hell',vorn='grau',platten=3.2)
    S+=wanne([(2.6,Z+2.0,Z+3.0,1.6,1.1),(6.4,Z+1.4,Z+2.9,1.7,1.2)],'grau',vorn='glas',platten=2); S.append(viereck((8.6,-1.6,Z+1.05),(8.6,1.6,Z+1.05),(6.4,1.2,Z+2.9),(6.4,-1.2,Z+2.9),'glas',(1,0,1),rahmen=(.02,.98),laengs=(.03,.5,.97)))
    for v in W:
        S.append(viereck((8.4,v*1.62,Z+1.05),(3.0,v*1.75,Z+2.0),(3.4,v*1.35,Z+2.9),(6.4,v*1.2,Z+2.9),'glas',(0,v,.3),rahmen=(.02,.98),laengs=(.03,.5,.97))); S+=trieb(2.4,v*2.1,Z+2.5,7.4,.92,mantel='graugruen')
        for x in(4.6,1.4,-1.8,-5.0): S+=kiste((x,v*2.42,Z-.4),(2.9,.26,2.3),'grau' if x!=1.4 else 'braun',platten=1.6)
        S+=wanne([(-2.4,Z-.2,Z+.3,.0+1.6,1.6),(2.2,Z-.2,Z+.3,1.6,1.6)],'oliv',cy=v*3.9,platten=2); S.append(viereck((2.0,v*5.52,Z-.7),(-2.2,v*5.52,Z-.7),(-2.2,v*5.52,Z+.8),(2.0,v*5.52,Z+.8),'team',(0,v,0))); S.append(viereck((2.0,v*5.48,Z-.7),(-2.2,v*5.48,Z-.7),(-2.2,v*5.48,Z+.8),(2.0,v*5.48,Z+.8),'grau',(0,-v,0)))
        for y in(3.1,4.7): S+=[q for a in(.34,-.34) for b in(.34,-.34) for q in lenkwaffe((-3.0,v*y+a,Z-1.0+b),5.4,.28,'gefechtskopf')]
        S+=fluegel(-14.6,2.6,-15.2,2.2,.3,4.2,seite(v)(Z+1.6),'sand',.3,.24,ns=1,platten=2); S+=fluegel(-14.0,3.4,-15.4,2.4,Z+.2,Z+3.6,lambda x,s,t,v=v:(x,v*4.2+t,s),'team',.26,.18,ns=1,kappe='team'); S+=hoheit((-7.6,v*1.72,Z+.7),(-.2,v,0),(0,0,1),1.1)
        S+=bein(-4.2,2.0,Z-1.6,v,1.0,.7)
    S.append(rumpf([(-8.6,Z+.9,1.0,1.0,1.0,3),(-13,Z+1.4,.7,.7,.7,2.6),(-17.4,Z+1.6,.45,.5,.5)],'sand',14,platten=3)); S+=[dreh((-17.4,0,Z+1.6),(-1,0,0),[(0,.5),(.6,.42),(1.1,.03)],'stahl',10,knochen='PROP01')]+rotor((-17.9,0,Z+1.6),3.3,6,'PROP01',(-1,0,0),breit=.42,saebel=.05)
    S+=rohr((-.2,0,Z+2.0),(-.2,0,Z+4.6),.62,'stahl',12)+rohr((-.2,0,Z+4.4),(-.2,0,Z+7.0),.3,'stahl',8)+rotor((-.2,0,Z+4.6),11.4,4,'ROTOR01',breit=.75,saebel=0.02)+rotor((-.2,0,Z+6.8),11.4,4,'ROTOR03',breit=.75,saebel=0.02)
    S+=turmkranz(8.6,0,Z-2.4,.9)+geschuetz((8.6,0,Z-2.5),(15.6,0,Z-2.7),.26); S+=bug_rad(7.2,Z-1.8,.9)
    return S,dict(ROTOR01=(-.2,0,Z+4.6),ROTOR03=(-.2,0,Z+6.8),PROP01=(-17.9,0,Z+1.6),SMOKE01=(-2,1,Z+3),SMOKE02=(-8,0,Z+1.6),WEAPONA01=(2.6,3.9,Z-1.0),WEAPONA02=(2.6,-3.9,Z-1.0),WEAPONB01=(15.6,0,Z-2.7))
def werkkopter(f):
    """Schwebekran: Gitterrahmen, vier Mantelschrauben an den Ecken, Kranhaken und Schweissarme"""
    Z=3.4; S=kiste((0,0,Z),(6.4,2.6,1.0),'warn',platten=1.6)+kiste((2.0,0,Z+.75),(2.0,1.8,1.3),'sand',platten=1.4)+kiste((-1.6,0,Z+.7),(2.8,2.0,1.1),'grau',platten=1.4); K={}
    S.append(viereck((3.02,-.7,Z+.6),(3.02,.7,Z+.6),(3.02,.7,Z+1.25),(3.02,-.7,Z+1.25),'glas',(1,0,0)))
    for i,(sx,sy) in enumerate(((1,1),(1,-1),(-1,1),(-1,-1)),1):
        o=c((sx*4.1,sy*4.0,Z+.4)); k=f'ROTOR0{i}'; r=2.2; S+=rohr((sx*2.6,sy*1.2,Z+.2),o,.24,'braun',7)+rohr((sx*2.6,sy*1.2,Z-.3),o-(0,0,.5),.16,'stahl',6)
        S+=[dreh(o-(0,0,.6),(0,0,1),[(0,r*1.02),(.2,r*1.12),(1.1,r*1.12),(1.3,r*1.02)],'grau' if sx>0 else 'team',22,platten=2),dreh(o-(0,0,.6),(0,0,1),[(1.3,r*1.02),(1.2,r*.97),(0,r*.97),(0,r*1.02)],'dunkel',22,ref='innen',dichte=.5),dreh(o-(0,0,.6),(0,0,1),[(0,.36),(.7,.36)],'motor',9)]+rotor(o+(0,0,.15),r*.93,4,k,breit=.36,saebel=.04); K[k]=tuple(o+(0,0,.15))
        S+=rohr((sx*2.4,sy*1.0,Z-.4),(sx*3.0,sy*1.9,.2),.13,'stahl',6)+kiste((sx*3.0,sy*1.9,.12),(1.2,.7,.24),'grau')
    for v in W: S+=rohr((3.0,v*.7,Z-.3),(4.8,v*1.1,Z-1.2),.17,'warn',6)+rohr((4.8,v*1.1,Z-1.2),(6.2,v*.6,Z-2.2),.13,'stahl',6)+[dreh((6.2,v*.6,Z-2.2),(.6,-v*.2,-.8),[(0,.16),(.6,.03)],'leuchte',6,farbe=(150,210,255))]
    S+=[dreh((-1.2,0,Z-1.0),(0,1,0),[(-.7,.5),(-.6,.55),(.6,.55),(.7,.5)],'stahl',12)]+rohr((-1.2,0,Z-1.3),(-1.2,0,Z-2.4),.05,'lauf',4,enden=False)+[dreh((-1.2,0,Z-2.9),(0,0,1),[(0,.1),(.15,.32),(.45,.2)],'warn',9)]+[dreh((-2.3,v*.55,Z+1.2),(0,0,1),[(0,.34),(1.0,.34),(1.2,.12)],'rot' if v>0 else 'hell',9) for v in W]
    return S,{**K,'SMOKE01':(0,0,Z+1.4)}
# ================================================================== Infanteriegeneral
def j7(f):
    """J-7: silberner Rohrrumpf mit Nasenkegel, kleine Deltafluegel, billig und in Massen"""
    Z=3.2; S=[]
    S+=[rumpf([(17.6,Z,1.18,1.18,1.18),(17.2,Z,1.36,1.36,1.36),(13,Z+.1,1.62,1.65,1.62),(4,Z+.1,1.85,1.9,1.85),(-8,Z+.1,1.8,1.85,1.8),(-13.6,Z+.1,1.55,1.55,1.5)],'sand',20,platten=5),scheibe((17.3,0,Z),(1,0,0),1.2,'schwarz',18),dreh((15.6,0,Z),(1,0,0),[(0,.9),(2.0,.62),(4.4,.03)],'rot',14),rumpf([(17.65,Z,1.18,1.18,1.18),(17.2,Z,1.40,1.40,1.40),(16.2,Z+.02,1.47,1.48,1.47)],'rot',20)]
    S+=rohr((17.0,0,Z-1.35),(22.6,0,Z-1.35),.07,'stahl',5); S.append(rumpf([(12.6,Z+1.4,.2,.1,.3),(11.4,Z+1.6,.78,.8,.4),(9.2,Z+1.7,.92,1.15,.4),(6.8,Z+1.7,.8,.95,.4)],'glas',16,rahmen=(.03,.34,.97),dichte=1.3)); S.append(rumpf([(7.4,Z+1.7,.85,.95,.4),(0,Z+1.8,.8,.75,.4),(-9,Z+1.7,.5,.4,.4)],'hell',12,platten=4))
    for v in W:
        L=seite(v); l=L(Z-.1,-.02); S+=fluegel(4.6,12.4,-5.0,2.6,1.6,8.6,l,'sand',.5,.22,ns=5,platten=4); S+=fluegel(-5.0,2.6,-6.6,1.2,8.6,9.8,l,'team',.22,.12,ns=1,kappe='team'); S+=fluegel(-9.4,4.6,-14.4,2.0,1.5,6.0,L(Z-.2),'team',.28,.16,ns=2)
        S+=hoheit((-3.4,v*5.0,Z+.12),(0,0,1),(1,0,0),1.7); S+=nummer((13.4,v*1.66,Z+.2),(.03,v,.05),(0,0,1),1.2,'5407',farbe=(200,40,28)); S+=hoheit((-6.4,v*1.88,Z+.2),(0,v,0),(0,0,1),1.35)
        for y,x in((3.6,.2),(6.4,-2.4)): S+=kiste((x-1,v*y,Z-.6),(2.6,.18,.6),'grau'); S+=[dreh((x-3.4,v*y,Z-1.15),(1,0,0),[(0,.36),(.2,.5),(3.6,.5),(4.6,.2)],'oliv',12),scheibe((x+.9,v*y,Z-1.15),(1,0,0),.34,'siebloch',12,dichte=1.6)]
        S+=bein(-3.0,1.4,Z-1.0,v,.85,.4)
    h=hoch(); S+=fluegel(-5.6,8.6,-13.2,3.2,Z+1.7,Z+6.4,h,'sand',.45,.25,ns=3,platten=3); S+=fluegel(-13.2,3.2,-14.4,2.4,Z+6.4,Z+7.4,h,'team',.25,.18,ns=1,kappe='team')
    for v in W: S+=hoheit((-12.2,v*.28,Z+4.4),(0,v,0),(0,0,1),1.4)
    S+=[rumpf([(-13.4,Z+.1,1.35,1.35,1.35),(-15.4,Z+.1,1.05,1.05,1.05)],'duese',16),scheibe((-15.2,0,Z+.1),(-1,0,0),1.0,'glut',14),dreh((-5.4,0,Z-2.0),(1,0,0),[(0,.05),(1.2,.6),(6.2,.6),(8.4,.03)],'hell',12)]; S+=bug_rad(12.0,Z-1.3,.6)
    return S,dict(ENGINE01=(-15,0,Z),SMOKE01=(2,0,Z+2),SMOKE02=(-7,0,Z+1.6),WINGTIP01=(-7,9.8,Z-.2),WINGTIP02=(-7,-9.8,Z-.2),WEAPONA01=(1,3.6,Z-1.1),WEAPONA02=(1,-3.6,Z-1.1),WEAPONA03=(-1,6.4,Z-1.1),WEAPONA04=(-1,-6.4,Z-1.1))
def y5(f):
    """Y-5: Doppeldecker mit Sternmotor, wirft Napalmfaesser aus der Tuer"""
    Z=5.4; S=[]
    S+=[rumpf([(15.4,Z,1.7,1.7,1.7),(14.8,Z,2.25,2.25,2.25),(12.0,Z,2.35,2.4,2.35),(11.6,Z,2.1,2.2,2.1)],'rot',22,platten=4),scheibe((15.1,0,Z),(1,0,0),1.95,'motor',20)]+[dreh((15.0,1.25*math.cos(a),Z+1.25*math.sin(a)),(1,0,0),[(0,.34),(.5,.34),(.6,.1)],'stahl',8) for a in np.arange(9)*2*math.pi/9]
    S.append(rumpf([(11.8,Z,2.1,2.2,2.1,2.4),(7,Z+.1,2.2,2.5,2.2,3),(-4,Z+.2,2.1,2.4,1.9,3),(-12,Z+1.1,1.2,1.5,.9,2.8),(-19,Z+1.9,.4,.6,.3,2.4)],'sand',20,platten=5)); S.append(rumpf([(10.4,Z+2.0,1.5,.2,.4,3),(9.4,Z+2.4,1.9,1.1,.5,3.2),(6.6,Z+2.5,1.9,1.1,.5,3.2),(5.6,Z+2.3,1.6,.3,.4,3)],'glas',18,rahmen=(.05,.5,.96),laengs=(.12,.3,.42,.58,.7,.88),dichte=1.2))
    S+=[dreh((15.4,0,Z),(1,0,0),[(0,.6),(.5,.5),(1.0,.05)],'stahl',10,knochen='PROP01')]+rotor((15.9,0,Z),5.0,4,'PROP01',(1,0,0),breit=.55,saebel=.0)
    for v in W:
        L=seite(v); o=L(Z+3.6,.03); u=L(Z-1.7,.05); S+=fluegel(8.4,4.6,8.0,4.4,0 if 0 else .02,15.4,o,'sand',.6,.45,ns=6,platten=3.4); S+=fluegel(8.0,4.4,7.0,3.2,15.4,18.6,o,'team',.45,.3,ns=1,kappe='team'); S+=fluegel(6.4,3.8,6.0,3.4,1.9,12.4,u,'oliv',.5,.35,ns=4,platten=3); S+=fluegel(6.0,3.4,5.6,3.0,12.4,13.6,u,'team',.35,.3,ns=1,kappe='team')
        for x in(7.4,4.0): S+=rohr((x-1.0,v*11.2,Z-1.1),(x,v*11.6,Z+3.8),.16,'holzrot',6,enden=False)
        S+=rohr((6.6,v*2.0,Z-1.6),(7.0,v*11.6,Z+3.8),.05,'stahl',4,enden=False)+rohr((5.0,v*2.0,Z+3.3),(5.6,v*11.2,Z-1.1),.05,'stahl',4,enden=False)
        S+=hoheit((6.0,v*9.6,Z+4.2),(0,0,1),(1,0,0),2.5); S+=nummer((-1.0,v*2.18,Z+1.3),(0,v,.05),(0,0,1),1.3,'5405',farbe=(200,40,28)); S+=fluegel(-16.6,4.2,-17.4,3.0,.3,7.0,L(Z+2.0),'sand',.4,.25,ns=2,platten=3)
        for x in(3.4,.8): S.append(scheibe((x,v*2.2,Z+1.0),(0,v,0),.55,'glas',12))
        S+=rohr((6.6,v*1.7,Z-1.6),(7.0,v*3.4,1.2),.22,'stahl',6,enden=False)+rad((7.0,v*3.7,1.2),1.2,.8)
        for y in(5.0,7.6,10.2): S+=kiste((4.6,v*y,Z-1.75),(1.2,.4,.5),'grau')+[dreh((3.2,v*y,Z-2.35),(1,0,0),[(0,.3),(.2,.55),(2.4,.55),(2.6,.3)],'rot',10)]
    S.append(viereck((-1.6,2.2,Z-1.0),(-4.2,2.1,Z-.9),(-4.2,2.2,Z+1.5),(-1.6,2.28,Z+1.5),'schwarz',(0,1,0))); h=hoch(); S+=fluegel(-14.2,6.4,-17.4,4.4,Z+2.2,Z+6.6,h,'team',.45,.3,ns=3,kappe='rot')
    S+=rohr((-17.6,0,Z+1.4),(-18.2,0,.6),.13,'stahl',6,enden=False)+rad((-18.2,0,.6),.6,.4); S+=banner_((2.2,-2.3,Z-.2),(6.0,1.2),-1)
    return S,dict(PROP01=(15.9,0,Z),ENGINE01=(8,0,Z),ENGINE02=(8,1,Z),SMOKE01=(12,0,Z+2),SMOKE02=(-8,0,Z+2),WINGTIP01=(5,18.6,Z+4),WINGTIP02=(5,-18.6,Z+4),WEAPONA01=(3,0,Z-2.4))
def tandem(f):
    """Rohrstart-Drohne: Rohrrumpf, zwei Fluegelpaare in X-Stellung, Schubschraube"""
    Z=2.6; S=[dreh((-7.6,0,Z),(1,0,0),[(0,.3),(.3,.8),(12.4,.86),(14.0,.7),(15.4,.25),(15.7,.03)],'sand',16,platten=3),dreh((6.4,0,Z),(1,0,0),[(0,.89),(.8,.87)],'rot',16),dreh((-3.0,0,Z),(1,0,0),[(0,.89),(1.2,.89)],'team',16),dreh((7.3,0,Z-.62),(.5,0,-1),[(0,.4),(.3,.36),(.5,.05)],'bildschirm',10)]
    for v in W:
        L=seite(v); S+=fluegel(5.4,2.0,3.6,1.5,.5,7.6,L(Z+.5,.10),'sand',.24,.14,ns=3,platten=2.4); S+=fluegel(3.6,1.5,3.3,1.2,7.6,8.6,L(Z+.5,.10),'team',.14,.1,ns=1,kappe='team'); S+=fluegel(-3.6,2.4,-6.4,1.7,.5,10.0,L(Z-.3,-.04),'sand',.28,.16,ns=4,platten=2.4); S+=fluegel(-6.4,1.7,-6.8,1.3,10.0,11.2,L(Z-.3,-.04),'team',.16,.1,ns=1,kappe='team')
        S+=fluegel(-5.6,1.8,-7.2,1.1,0,2.2,lambda x,s,t,v=v:(x,v*(6.2+.1*s)+t,Z-.5+s),'rot',.14,.1,ns=1); S+=hoheit((-4.8,v*3.4,Z-.22),(0,0,1),(1,0,0),.95); S+=nummer((1.6,v*.87,Z+.05),(0,v,0),(0,0,1),.7,'540')
        for i,y in enumerate((2.6,4.0)): S+=[dreh((-6.4,v*y,Z-1.0),(1,0,0),[(0,.3),(.15,.4),(3.0,.4),(3.2,.32)],'oliv',10),scheibe((-3.18,v*y,Z-1.0),(1,0,0),.33,'siebloch',10,dichte=1.6)]
        S+=rohr((1.0,v*.6,Z-.6),(1.2,v*1.6,.1),.09,'stahl',5,enden=False)+rohr((-4,v*.6,Z-.6),(-4.2,v*1.6,.1),.09,'stahl',5,enden=False)+rohr((2.8,v*1.6,.1),(-5.6,v*1.6,.1),.1,'stahl',5)
    S+=[dreh((-7.6,0,Z),(-1,0,0),[(0,.32),(.7,.05)],'stahl',10,knochen='PROP01')]+rotor((-7.9,0,Z),1.8,2,'PROP01',(-1,0,0),breit=.26,saebel=.0)
    return S,dict(PROP01=(-7.9,0,Z),SMOKE01=(-4,0,Z+.9),WEAPONA01=(-3,2.6,Z-1),WEAPONA02=(-3,-2.6,Z-1),WINGTIP01=(-7,11,Z),WINGTIP02=(-7,-11,Z))
def z9(f):
    """Z-9W: rundliche Glaskabine, ummantelter Heckrotor, Raketentoepfe an Auslegern, Schuetze in der Tuer"""
    Z=3.6; S=[]
    S.append(rumpf([(10.6,Z-1.0,.1,.1,.1),(10.0,Z-.9,1.0,.7,.65),(8.2,Z-.5,1.75,1.4,1.2,2.4),(5.6,Z,2.05,1.9,1.7,2.8),(-1,Z+.1,2.05,2.0,1.75,3),(-4.6,Z+.6,1.35,1.5,1.0,2.6),(-8,Z+1.1,.65,.8,.55,2.2),(-15.4,Z+1.5,.42,.55,.4)],'sand',22,platten=4)); S.append(rumpf([(9.7,Z-.35,1.05,.3,.5,2.6),(8.4,Z+.1,1.72,1.0,.6,2.8),(6.2,Z+.5,2.02,1.36,.6,3),(4.0,Z+.55,2.0,1.3,.6,3)],'glas',20,rahmen=(.03,.5,.97),laengs=(.15,.32,.5,.68,.85),dichte=1.2))
    S.append(rumpf([(4.4,Z+2.0,1.0,.3,.4,3),(3.2,Z+2.1,1.5,.95,.5,3.2),(-3.4,Z+2.0,1.4,.9,.5,3.2),(-6.2,Z+1.7,.6,.3,.4,3)],'hell',14,platten=3)); S+=[scheibe((4.15,v*.7,Z+2.6),(1,0,.3),.36,'siebloch',10) for v in W]+[q for v in W for q in rohr((-4.4,v*.6,Z+2.3),(-6.2,v*.8,Z+2.6),.36,'duese',10)]
    # Heckring mit Mantelschraube
    o=c((-17.2,0,Z+2.4)); S+=[dreh(o-(0,.5,0),(0,1,0),[(0,2.35),(.0,1.75)],'sand',26,dichte=.8),dreh(o-(0,.5,0),(0,1,0),[(0,2.35),(1.0,2.35)],'sand',26),dreh(o+(0,.5,0),(0,1,0),[(0,1.75),(0,2.35)],'sand',26,dichte=.8),dreh(o-(0,.5,0),(0,1,0),[(0,1.75),(1.0,1.75)],'dunkel',26,ref='innen')]+rohr(o-(0,.4,0),o+(0,.3,0),.3,'stahl',8)+rotor(o,1.68,8,'ROTOR02',(0,1,0),breit=.2,saebel=0)
    S+=fluegel(-16.4,3.4,-19.6,2.0,Z+4.4,Z+7.4,hoch(),'team',.35,.22,ns=2,kappe='rot')
    for v in W:
        S+=fluegel(-13.4,1.9,-13.8,1.6,.3,3.6,seite(v)(Z+1.5),'sand',.22,.16,ns=1); S+=fluegel(-12.8,2.6,-14.2,1.6,Z+.4,Z+3.0,lambda x,s,t,v=v:(x,v*3.6+t,s),'team',.2,.14,ns=1,kappe='team')
        S.append(viereck((3.0,v*2.08,Z-1.2),(-.4,v*2.08,Z-1.2),(-.4,v*2.06,Z+1.2),(3.0,v*2.06,Z+1.2),'schwarz',(0,v,0))); S+=rohr((1.2,v*1.8,Z-.1),(2.6,v*3.6,Z-.2),.11,'lauf',6)+kiste((1.0,v*2.1,Z-.1),(.6,.6,.5),'motor')
        S+=rohr((-1.6,v*1.6,Z-1.2),(-1.6,v*4.4,Z-.9),.17,'stahl',6)+[dreh((-3.4,v*4.0,Z-1.5),(1,0,0),[(0,.5),(.2,.68),(3.8,.68),(4.1,.6)],'oliv',14),scheibe((.72,v*4.0,Z-1.5),(1,0,0),.6,'siebloch',14,dichte=1.5)]
        S+=hoheit((-4.4,v*1.52,Z+.7),(-.3,v,.1),(0,0,1),1.2); S+=nummer((-10.4,v*.62,Z+1.4),(-.04,v,.1),(0,0,1),.8,'5419'); S+=rohr((-2.8,v*1.2,Z-1.4),(-3.0,v*1.9,.8),.15,'stahl',6,enden=False)+rad((-3.0,v*2.1,.75),.75,.45)
    S+=[dreh((9.2,0,Z-1.9),(0,0,1),[(0,.05),(.12,.36),(.6,.45),(.9,.3)],'dunkel',12)]; S+=bug_rad(6.4,Z-1.4,.6)
    S+=rohr((.4,0,Z+2.6),(.4,0,Z+4.0),.3,'stahl',10,knochen='ROTOR01')+rotor((.4,0,Z+3.9),10.6,4,'ROTOR01',breit=.5,saebel=.0)
    return S,dict(ROTOR01=(.4,0,Z+3.9),ROTOR02=tuple(o),SMOKE01=(-2,1,Z+2.6),SMOKE02=(-8,0,Z+1.6),WEAPONA01=(1,4.0,Z-1.5),WEAPONA02=(1,-4.0,Z-1.5),WEAPONB01=(2.6,3.6,Z-.2))
def kugelfisch(f):
    """Kleiner unbemannter Hubschrauber mit einem Rotor und Gatling unter dem Bauch"""
    Z=3.0; S=[rumpf([(4.6,Z-.1,.05,.05,.05),(4.2,Z-.1,.6,.55,.6),(2.6,Z,1.15,1.05,1.1),(0,Z+.1,1.25,1.2,1.1,2.4),(-2.4,Z+.3,.75,.8,.6),(-4.0,Z+.5,.3,.32,.3)],'sand',18,platten=2.4),rumpf([(-3.4,Z+.45,.26,.28,.26),(-8.6,Z+.8,.14,.16,.14)],'team',10),dreh((4.0,0,Z-.75),(.6,0,-.8),[(0,.42),(.35,.36),(.5,.05)],'bildschirm',12)]
    S+=kiste((.4,0,Z+1.25),(2.6,1.2,.5),'oliv',platten=1.4)+rohr((.2,0,Z+1.4),(.2,0,Z+2.6),.18,'stahl',8,knochen='ROTOR01')+rotor((.2,0,Z+2.5),6.4,2,'ROTOR01',breit=.42,saebel=0)
    S+=fluegel(-7.6,1.8,-8.8,1.0,Z+.9,Z+2.8,hoch(),'rot',.16,.1,ns=1)+fluegel(-7.8,1.2,-8.4,.9,0,1.3,lambda x,s,t:(x,t,Z+.7-s),'rot',.14,.1,ns=1)+rohr((-8.4,0,Z+.8),(-8.4,.5,Z+.8),.1,'stahl',6,knochen='ROTOR02')+rotor((-8.4,.5,Z+.8),1.2,2,'ROTOR02',(0,1,0),breit=.16,saebel=0)
    S+=[q for a in range(6) for q in rohr((-.6,.24*math.cos(a*1.047),Z-1.5+.24*math.sin(a*1.047)),(4.6,.24*math.cos(a*1.047),Z-1.55+.24*math.sin(a*1.047)),.08,'lauf',5)]+[dreh((x,0,Z-1.52),(1,0,0),[(0,.4),(.22,.4)],'stahl',12) for x in(1.4,3.9)]+[dreh((-2.2,0,Z-1.5),(1,0,0),[(0,.3),(.2,.56),(1.6,.56),(1.8,.4)],'dunkel',12)]+kiste((-.8,0,Z-1.05),(1.4,.4,.5),'grau')
    for v in W:
        S+=kiste((-.4,v*1.35,Z-.5),(2.2,.5,1.3),'munition')+hoheit((-1.7,v*1.0,Z+.4),(-.35,v,.1),(0,0,1),.7)
        for x in(1.8,-1.8): S+=rohr((x,v*.8,Z-.7),(x*1.1,v*1.9,.12),.09,'stahl',5,enden=False)
        S+=rohr((3.4,v*1.9,.12),(-3.0,v*1.9,.12),.11,'stahl',6)
    return S,dict(ROTOR01=(.2,0,Z+2.5),ROTOR02=(-8.4,.5,Z+.8),SMOKE01=(0,0,Z+1.6),WEAPONA01=(4.7,0,Z-1.55))
# ================================================================== Atomgeneral
def j36(f):
    """J-36: grosse schwanzlose Doppeldelta-Maschine mit drei Triebwerken"""
    Z=3.2; S=[]; P=[(0,22.0,-13.0,2.1),(1.6,18.0,-14.6,2.0),(4.2,7.6,-13.6,1.3),(7.0,-.4,-12.4,.75),(12.4,-9.0,-13.4,.26)]; S+=nurdrohne(P,Z,platten=5)
    S.append(rumpf([(17.4,Z+.9,.15,.1,.3),(15.6,Z+1.1,1.0,.8,.4),(12.8,Z+1.3,1.35,1.25,.5),(9.8,Z+1.4,1.25,1.0,.5),(7.6,Z+1.4,.9,.6,.4)],'glas',18,rahmen=(.98,),laengs=(.5,),dichte=1.3)); S.append(rumpf([(5.8,Z+1.35,1.3,.15,.4,3),(4.6,Z+1.4,1.5,.95,.5,3),(-6,Z+1.3,1.4,.7,.5,3),(-13,Z+.5,1.0,.3,.4,3)],'hell',14,platten=4)); S.append(viereck((5.7,-1.0,Z+1.5),(5.7,1.0,Z+1.5),(4.7,1.15,Z+2.3),(4.7,-1.15,Z+2.3),'schwarz',(1,0,.6)))
    for y in(-2.5,0,2.5): S+=[rumpf([(-12.4,Z+.25,1.05,.75,.6,4),(-15.4,Z+.2,.95,.62,.5,4)],'duese',14,cy=y),scheibe((-15.2,y,Z+.2),(-1,0,0),.62,'glut',12)]
    S+=leucht((-9.6,0,Z+1.6),6.4,.5,(1,0,0))
    for v in W:
        S+=wanne([(-2,Z-1.5,Z-.5,.9,1.2),(6.4,Z-1.6,Z-.3,1.0,1.3),(8.4,Z-1.2,Z-.3,.9,1.2)],'hell',vorn='schwarz',cy=v*2.5,platten=3)
        S.append(viereck((-7.0,v*10.4,Z+.36),(-9.6,v*12.4,Z+.24),(-13.0,v*12.4,Z+.12),(-12.6,v*10.4,Z+.16),'team',(0,0,1))); S.append(Stueck([[(-9.0,v*12.4,Z),(-10.4,v*13.4,Z)],[(-13.4,v*12.4,Z),(-13.0,v*13.4,Z)]],'team',('dir',0,0,1)))
        S+=hoheit((-6.6,v*7.4,Z+.58),(0,v*.08,1),(1,0,0),1.8); S.append(scheibe((-2.6,v*4.6,Z+1.02),(.05,v*.16,1),1.0,'strahlen',18,dichte=1.6)); S+=nummer((13.0,v*1.55,Z+.95),(.12,v*.7,.8),(1,0,0),.8,'36011'); S+=lenkwaffe((-4.6,v*5.4,Z-1.0),6.6,.34); S+=kiste((-1.4,v*5.4,Z-.6),(3,.2,.4),'grau'); S+=bein(-4.4,3.4,Z-.6,v,1.0,.6)
    S+=bug_rad(11.4,Z-.8,.75); return S,dict(ENGINE01=(-15,0,Z),SMOKE01=(4,0,Z+2),SMOKE02=(-8,2,Z+1.4),WINGTIP01=(-12,13,Z),WINGTIP02=(-12,-13,Z),WEAPONA01=(1,5.4,Z-1),WEAPONA02=(1,-5.4,Z-1),WEAPONA03=(1,2,Z-1.4),WEAPONA04=(1,-2,Z-1.4))
def ueberschall(f):
    """Weisser Ueberschallbomber: Nadelrumpf, grosse Deltaflaeche, vier Triebwerke im Paket, Uranbombe halb versenkt"""
    Z=5.0; S=[]; S.append(rumpf([(32.0,Z-.9,.04,.04,.04),(28.6,Z-.6,.72,.62,.62),(24.0,Z,1.25,1.2,1.2),(16.0,Z+.4,1.5,1.55,1.5),(4,Z+.4,1.7,1.6,1.5),(-10,Z+.4,1.8,1.4,1.3),(-20.5,Z+.4,1.4,1.0,1.0)],'sand',20,platten=6)); S.append(rumpf([(25.4,Z+1.0,.3,.1,.3),(24.0,Z+1.05,.95,.55,.4),(21.6,Z+1.3,1.12,.75,.4),(18.6,Z+1.5,.9,.5,.4)],'glas',16,rahmen=(.04,.4,.97),laengs=(.4,.5,.6),dichte=1.3))
    for v in W:
        L=seite(v); l=L(Z+.2,-.02); S+=fluegel(16.0,34.0,-2.0,17.4,1.2,5.4,l,'sand',.8,.7,ns=3,platten=6); S+=fluegel(-2.0,17.4,-14.2,5.8,5.4,15.6,l,'sand',.7,.3,ns=5,platten=6); S+=fluegel(-14.2,5.8,-16.6,3.6,15.6,17.6,l,'team',.3,.15,ns=1,kappe='team'); S+=fluegel(21.6,3.2,19.0,1.6,1.2,5.6,L(Z+.9,.05),'team',.22,.12,ns=2)
        S+=wanne([(-19.6,Z-1.9,Z-.1,2.1,2.1),(-6,Z-2.3,Z-.1,2.2,2.2),(4.0,Z-2.2,Z-.1,2.1,2.1),(6.0,Z-1.0,Z-.1,2.1,2.1)],'hell',vorn='schwarz',cy=v*3.6,platten=4)
        S.append(viereck((4.8,v*1.6,Z-1.85),(4.8,v*5.6,Z-1.85),(6.02,v*5.6,Z-1.0),(6.02,v*1.6,Z-1.0),'schwarz',(1,0,-.8)))
        for y in(2.6,4.6): S+=[rumpf([(-19.4,Z-1.0,.95,.9,.9),(-22.2,Z-1.0,.78,.76,.76)],'duese',14,cy=v*y),scheibe((-22.0,v*y,Z-1.0),(-1,0,0),.72,'glut',12)]
        S+=fluegel(-10.4,9.4,-17.4,4.6,Z+.2,Z+5.8,lambda x,s,t,v=v:(x,v*(6.6+.12*(s-Z))+t,s),'sand',.45,.28,ns=3,platten=4); S+=fluegel(-17.4,4.6,-18.6,3.6,Z+5.8,Z+7.0,lambda x,s,t,v=v:(x,v*(6.6+.12*(s-Z))+t,s),'team',.28,.2,ns=1,kappe='team')
        S.append(scheibe((-15.4,v*7.45,Z+3.6),(0,v,-.12),1.15,'strahlen',18,dichte=1.6)); S+=hoheit((-11.0,v*11.4,Z+.36),(0,0,1),(1,0,0),2.5); S+=nummer((12.4,v*1.58,Z+.6),(0,v,.05),(0,0,1),1.2,'20078'); S.append(viereck((7.4,v*2.2,Z+.62),(-3.4,v*5.0,Z+.55),(-5.4,v*5.0,Z+.55),(5.0,v*2.2,Z+.66),'warn',(0,0,1)))
        S+=bein(-5.4,4.6,Z-2.0,v,1.1,.7); S+=rad((-7.9,v*5.05,1.1),1.1,.7)
    S+=leucht((-3.6,0,Z-2.2),8.4,1.0,(1,0,0),16)+[dreh((4.8,0,Z-2.2),(1,0,0),[(0,1.0),(1.4,.7),(2.4,.04)],'warn',16)]; S+=bug_rad(17.4,Z-.8,1.0)
    return S,dict(ENGINE01=(-22,3.6,Z-1),ENGINE02=(-22,-3.6,Z-1),SMOKE01=(-2,3.5,Z+1),SMOKE02=(-12,0,Z+2),WINGTIP01=(-18,17.6,Z),WINGTIP02=(-18,-17.6,Z),WEAPONA01=(1,0,Z-3))
def ringdrache(f):
    """WZ-7: Rautenfluegel, vorn am Bug und hinten am Leitwerk zu einem Ring verbunden"""
    Z=2.8; S=[]; S.append(rumpf([(9.6,Z+.3,.05,.05,.05),(9.2,Z+.3,.6,.55,.5),(7.6,Z+.4,.98,1.1,.85),(4.6,Z+.3,1.0,1.05,.9),(-2,Z+.1,.85,.8,.8),(-9.0,Z+.2,.6,.65,.6)],'sand',18,platten=3.4)); S.append(rumpf([(-1.0,Z+1.0,.7,.1,.3,3),(-2.0,Z+1.1,.8,.75,.4,3),(-7.6,Z+.9,.72,.6,.4,3),(-9.4,Z+.6,.55,.4,.4)],'hell',14,platten=3)); S+=[scheibe((-1.6,0,Z+1.5),(1,0,.6),.5,'schwarz',12),scheibe((-9.3,0,Z+.65),(-1,0,0),.48,'glut',12)]
    for v in W:
        L=seite(v); S+=fluegel(3.6,2.4,-3.6,1.6,.8,10.6,L(Z-.1,.03),'sand',.34,.22,ns=4,platten=3); S+=fluegel(-3.6,1.6,-4.6,1.2,10.6,12.6,L(Z-.1,.03),'team',.22,.14,ns=1,kappe='team')
        S+=fluegel(-8.8,1.9,-4.4,1.4,.3,9.8,lambda x,s,t:(x,v*s,Z+4.4-.41*s+t),'sand',.26,.18,ns=4,platten=3); S+=hoheit((-1.2,v*5.4,Z+.18),(0,0,1),(1,0,0),1.05); S.append(scheibe((-7.6,v*3.4,Z+3.22),(0,v*.4,1),.6,'strahlen',14,dichte=1.8)); S+=nummer((3.6,v*1.0,Z+.4),(0,v,0),(0,0,1),.7,'201')
        S+=leucht((-1.2,v*3.4,Z-.8),3.0,.36,(1,0,0),10)+kiste((.2,v*3.4,Z-.35),(1.2,.16,.5),'grau'); S+=rohr((-2.4,v*.6,Z-.6),(-2.6,v*1.6,.5),.09,'stahl',5,enden=False)+rad((-2.6,v*1.7,.5),.5,.28)
    S+=fluegel(-6.4,4.2,-9.0,2.2,Z+.7,Z+4.4,hoch(),'team',.34,.24,ns=2,kappe='sand'); S+=[dreh((6.4,0,Z-.75),(0,0,1),[(0,.05),(.12,.42),(.5,.5),(.8,.4)],'dunkel',12)]; S+=bug_rad(5.4,Z-.5,.42)
    return S,dict(ENGINE01=(-9.4,0,Z+.6),SMOKE01=(-5,0,Z+1.4),WEAPONA01=(1.6,3.4,Z-.8),WEAPONA02=(1.6,-3.4,Z-.8),WINGTIP01=(-5,12.6,Z),WINGTIP02=(-5,-12.6,Z))
def untertasse(f):
    """Grosser Weisser Hai: der chinesische Scheibenhubschrauber mit eingelassenem Gegenlaufrotor"""
    Z=3.2; R=8.6; S=[dreh((0,0,Z),(0,0,1),[(-1.7,2.4),(-1.2,5.2),(-.2,R*.97),(.2,R),(.55,R*.96),(1.1,6.9),(1.25,6.0)],'sand',40,platten=3.4),dreh((0,0,Z),(0,0,1),[(1.25,6.0),(.2,5.9)],'dunkel',36,ref='innen',dichte=.6),scheibe((0,0,Z+.2),(0,0,1),5.9,'rippen',36,dichte=.6),scheibe((0,0,Z-1.7),(0,0,-1),2.4,'dunkel',20),dreh((0,0,Z),(0,0,1),[(.0,R*1.004),(.36,R*1.0)],'warn',40)]
    S+=[dreh((0,0,Z),(0,0,1),[(.2,1.9),(1.9,1.8),(2.7,1.3),(3.0,.1)],'hell',22,platten=1.8)]; S.append(rumpf([(R+.9,Z+.05,.3,.1,.2),(R-.2,Z+.35,1.3,.7,.4),(R-2.4,Z+.8,1.6,1.15,.5),(R-4.0,Z+1.0,1.1,.5,.4)],'glas',18,rahmen=(.05,.5,.97),laengs=(.36,.5,.64),dichte=1.2))
    for i in range(3): a=math.radians(90+120*i+60); S+=rohr((1.6*math.cos(a),1.6*math.sin(a),Z+.7),(6.0*math.cos(a),6.0*math.sin(a),Z+1.1),.22,'stahl',6,enden=False)
    for i in range(12):
        a=math.radians(15+30*i); 
        if abs(math.cos(a))>.95 and math.cos(a)>0: continue
        S.append(scheibe((R*.90*math.cos(a),R*.90*math.sin(a),Z+.74),(.35*math.cos(a),.35*math.sin(a),1),.34,'uran',10,dichte=1.6))
    S+=rotor((0,0,Z+1.0),5.6,4,'ROTOR01',breit=.55,saebel=.04)+rotor((0,0,Z+1.7),5.6,4,'ROTOR03',breit=.55,saebel=-.04)
    for v in W:
        S+=fluegel(-6.0,3.6,-8.6,2.0,0,3.2,lambda x,s,t,v=v:(x,v*(4.2+s*.35)+t,Z+.8+s),'team',.3,.18,ns=2,kappe='team'); S+=hoheit((-1.0,v*7.0,Z+1.10),(0,v*.35,1),(1,0,0),1.35); S.append(scheibe((-5.4,v*5.0,Z+1.12),(-.25,v*.25,1),.75,'strahlen',16,dichte=1.7)); S+=nummer((4.4,v*5.6,Z+1.05),(.3,v*.35,1),(1,0,0),.7,'2010')
        S+=leucht((-1.0,v*5.2,Z-1.6),4.0,.46,(1,0,0),12)+kiste((.6,v*5.2,Z-1.0),(1.6,.24,.6),'grau'); S+=rohr((-3.6,v*3.0,Z-1.2),(-3.8,v*3.6,.6),.16,'stahl',6,enden=False)+rad((-3.8,v*3.7,.6),.6,.4)
    S+=bug_rad(4.0,Z-1.2,.6)+[dreh((5.4,0,Z-1.6),(0,0,1),[(0,.3),(.2,.5),(.8,.55)],'dunkel',12)]+rohr((5.6,.16,Z-1.4),(9.4,.16,Z-1.5),.1,'lauf',6)+rohr((5.6,-.16,Z-1.4),(9.4,-.16,Z-1.5),.1,'lauf',6)
    return S,dict(ROTOR01=(0,0,Z+1.0),ROTOR03=(0,0,Z+1.7),SMOKE01=(-2,1,Z+2.6),SMOKE02=(-6,0,Z+1.4),WEAPONA01=(3,5.2,Z-1.6),WEAPONA02=(3,-5.2,Z-1.6),WEAPONB01=(9.4,0,Z-1.5))
def urankugel(f):
    """Leuchtende Urankugel in einem Tragring mit umlaufendem Rotorkranz"""
    Z=3.6; r=1.9; w_=np.linspace(-1.45,1.45,11); S=[dreh((0,0,Z),(0,0,1),[(r*math.sin(a),r*math.cos(a)) for a in w_],'uran',22)]
    for i in range(6): a=math.radians(60*i); S.append(Stueck([[((r+.12)*math.cos(q)*math.cos(a+e),(r+.12)*math.cos(q)*math.sin(a+e),Z+(r+.12)*math.sin(q)) for e in(-.09,.09)] for q in np.linspace(-1.5,1.5,13)],'grau',(0,0,Z)))
    S+=[dreh((0,0,Z-.28),(0,0,1),[(0,r+.1),(.0,r+.45),(.56,r+.45),(.56,r+.1)],'warn',24),dreh((0,0,Z+r-.15),(0,0,1),[(0,.9),(.4,.8),(.9,.3)],'grau',14),dreh((0,0,Z-r-.45),(0,0,1),[(0,.5),(.3,.95),(.6,.9)],'grau',14)]
    R=4.7; S+=[dreh((0,0,Z-.45),(0,0,1),[(0,R),(.15,R+.16),(.8,R+.16),(.95,R)],'sand',36,platten=2.4),dreh((0,0,Z-.45),(0,0,1),[(.95,R),(0,R)],'dunkel',36,ref='innen',dichte=.5)]+[dreh((0,0,Z-.2),(0,0,1),[(0,R+.19),(.35,R+.19)],'team',36)]
    for i in range(4): a=math.radians(45+90*i); q=c((math.cos(a),math.sin(a),0)); S+=rohr(q*(r+.3)+(0,0,Z-.1),q*R+(0,0,Z-.1),.16,'stahl',6,enden=False)+rohr(q*3.4+(0,0,Z-.2),q*4.0+(0,0,.15),.11,'stahl',5,enden=False)+[scheibe(q*4.0+(0,0,.12),(0,0,1),.45,'grau',10)]
    # Rotorkranz: acht Blaetter zwischen Kugelring und Aussenring
    for i in range(8):
        a=2*math.pi*i/8; q=c((math.cos(a),math.sin(a),0)); t=c((-math.sin(a),math.cos(a),0)); G=[[q*x-t*b+(0,0,Z+.42),q*x+t*b+(0,0,Z+.62)] for x,b in((2.45,.3),(3.4,.5),(4.6,.55))]
        for v in W: S.append(Stueck(G,'blatt',('dir',0,0,v),knochen='ROTOR01',dichte=.8))
    S+=[dreh((0,0,Z+.40),(0,0,1),[(0,2.5),(.24,2.5)],'stahl',24,knochen='ROTOR01')]
    return S,dict(ROTOR01=(0,0,Z+.5),SMOKE01=(0,0,Z+2),WEAPONA01=(0,0,Z-2.2))
