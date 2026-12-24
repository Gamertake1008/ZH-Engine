"""Fahrzeuge A: Abschlepper, Stachelbuggy, Flickenpanzer"""
from fz_anbau import *
def V4(a,b,d,e,st,aus,**k): return viereck(a,b,d,e,st,aus,**k)
def schrotthaufen(x0,x1,b,z,h,seed=5,n=58):
    """Ladung: Huegel aus Karosserieteilen, Motorblock, Raedern, Rohren"""
    r=np.random.default_rng(seed); X=np.linspace(x0,x1,8); Y=np.linspace(-b,b,6); H=lambda x,y:z+h*max(0,1-abs((x-(x0+x1)/2)/((x1-x0)/2))**2.6)*max(0,1-abs(y/b)**2.6)
    S=[Stueck([[(x,y,H(x,y)*(1 if 0<i<7 and 0<j<5 else 1)-.1+(r.uniform(-.35,.35) if 0<i<7 and 0<j<5 else 0)) for j,y in enumerate(Y)] for i,x in enumerate(X)],'rostdunkel',('dir',0,0,1),glatt=False)]; F=['gelb','rot','tuerkis','creme','oliv','blau','well','rost','weiss','orange']; m=(x0+x1)/2; l=(x1-x0)/2
    for i in range(n):
        x,y=m+r.uniform(-.82,.82)*l,r.uniform(-.80,.80)*b; q=H(x,y); u=c((r.normal(),r.normal(),r.uniform(-.5,.5))); w=c((0,0,1.))+r.normal(size=3)*.45; v=np.cross(w,u); S+=blech((x,y,q+r.uniform(.0,.35)),u,v,zacken(r.uniform(1.6,3.4),r.uniform(1.1,2.1),r),.13,F[i%10],ab=.55,platten=99)
    S+=reifen((m+l*.35,-b*.35,H(m+l*.35,0)+.35),1.35,.9,'gelb',ax=(.3,.35,1))+reifen((m-l*.45,b*.4,H(m-l*.45,b*.3)+.4),1.2,.8,'rot',ax=(-.5,.8,.5))
    x,y=m-l*.05,b*.05; q=H(x,y)+.1; B=kasten(x-1.4,x+1.4,y-.8,y+.8,q,q+1.5,'motor')+[t for i in range(4) for t in zyl((x-1.0+.66*i,y+.3,q+1.4),(0,.3,1),.5,.25,'stahl',n=7,bild='zk')]; S+=wende(rolle(B,(x,y,q),14),(x,y,q),30)
    S+=fass((m-l*.55,-b*.35,H(m-l*.55,0)+.5),(1,.5,.35),.8,2.5,'tuerkis')+rohr((m-l*.3,-b*.7,z+h*.5),(m+l*.6,b*.25,z+h*1.22),.2,'rost',6)+leitung(kurve([(m-l*.7,b*.2,z+h*.5),(m-l*.2,b*.6,z+h*1.25),(m+l*.3,b*.5,z+h*.9),(m+l*.6,b*.7,z+h*.3)]),.18,'stahl',5); return S
# ================================================================ Abschlepper
def absch():
    """Abschlepper: runder Haubenlaster der Fuenfzigerjahre, Kranarm mit Schrottgreifer hinter dem Haus, offene Pritsche"""
    K=kn(SMOKE01=('CHASSIS',(5.0,4.3,13.4)),SMOKE02=('CHASSIS',(5.0,-4.3,13.4)),KRAN=('CHASSIS',(-1.4,0,5.4)),KRANARM=('KRAN',(-1.4,0,13.2)),GREIFER=('KRANARM',(-13.2,0,17.4))); r=np.random.default_rng(1)
    S=raeder(K,(10.6,-8.0,-13.6),5.3,2.9,2.2,('gelb','rot','creme'))
    S+=kasten(-17,14.5,-2.0,2.0,2.8,4.0,'rostdunkel')+[t for x in(10.6,-8,-13.6) for t in rohr((x,-5,2.9),(x,5,2.9),.45,'rost',7,enden=False)]
    # Haube: gewoelbter Alligatorbug
    Q=lambda b,h,z:[(-b,z),(-b*1.02,z+h*.45),(-b*.86,z+h*.82),(-b*.45,z+h),(b*.45,z+h),(b*.86,z+h*.82),(b*1.02,z+h*.45),(b,z)]
    S+=zug([(5.6,Q(3.5,5.0,4.0)),(8.5,Q(3.3,4.9,4.0)),(12.4,Q(2.7,4.4,4.0)),(14.2,Q(2.3,3.7,4.0)),(14.8,Q(2.0,3.1,4.2))],'gelb',vorn='rostdunkel',ab=.5)
    for i in range(7): y=(i-3)*.56; S+=rohr((14.95,y,4.3),(14.9,y,7.0-.09*(i-3)**2),.14,'blank',5)
    S+=leitung([(14.9,-2.1,4.2),(14.95,-1.9,6.4),(14.9,-.9,7.3),(14.9,.9,7.3),(14.95,1.9,6.4),(14.9,2.1,4.2)],.2,'stahl',5)
    for v in(1,-1):
        S+=bogenblech(10.6,v,3.0,6.6,2.9,3.7,'gelb' if v>0 else 'tuerkis',8,176,10,ab=.55)+lampe((13.9,v*4.3,6.3),.75)+rohr((13.4,v*4.3,5.0),(13.4,v*4.3,5.9),.2,'rost',5)
        S+=V4((6.8,v*3.44,6.0),(9.6,v*3.27,6.0),(9.6,v*3.26,7.2),(6.8,v*3.42,7.2),'kuehler',(0,v,.1))
        S+=auspuff([(6.2,v*4.0,4.4),(5.6,v*4.3,5.2),(5.5,v*4.3,10),(5.4,v*4.3,12.8),(4.9,v*4.3,13.5)],.42)+dreh((5.45,v*4.3,8.2),(0,0,1),[(0,.42),(.1,.66),(2.2,.66),(2.3,.42)],'loch',10)
    S+=leitung(kurve([(13.4,-.9,7.0),(12.6,0,8.35),(10,0,8.95),(7,0,9.05)],3),.16,'stahl',5)
    # Haus
    P=lambda b,b1,z0,z1:[(-b,z0),(-b,z0+3.2),(-b1,z1-.5),(-b1+.7,z1),(b1-.7,z1),(b1,z1-.5),(b,z0+3.2),(b,z0)]
    S+=zug([(-.2,P(4.6,4.0,4.2,12.4)),(4.4,P(4.6,4.0,4.2,12.4)),(5.0,P(4.6,3.9,4.2,12.0)),(6.4,P(4.5,4.3,4.2,8.4))],'gelb',ab=.45)
    for v in(1,-1):
        S+=V4((5.13,v*.3,11.55),(6.33,v*.3,8.75),(6.33,v*3.85,8.75),(5.13,v*3.45,11.55),'glas',(1,0,.4),dichte=1.3)+V4((1.0,v*4.55,8.2),(4.4,v*4.55,8.2),(4.0,v*4.07,11.4),(1.0,v*4.07,11.4),'glas',(0,v,.2),dichte=1.2)
        for i in range(3): S+=rohr((5.05+.38*i+.35,v*.2,11.5-.95*i),(5.05+.38*i+.35,v*3.7,11.5-.95*i),.10,'rost',4)
        S+=V4((.4,v*4.65,4.6),(4.8,v*4.65,4.6),(4.8,v*4.65,7.4),(.4,v*4.65,7.4),'schild' if v>0 else 'oliv',(0,v,0),farbe='rot' if v>0 else None,dichte=1.2)+kasten(-.6,5.6,v*4.3,v*5.8,3.1,3.5,'riffel',.08)+kasten(1.0,1.7,v*4.6,v*4.85,7.6,7.85,'stahl',.05)
        S+=leitung([(5.4,v*4.0,10.6),(6.4,v*5.3,10.9),(6.4,v*5.3,9.2)],.09,'rost',4)+kasten(6.2,6.5,v*4.9,v*5.7,9.0,10.8,'rost',.08)
    S+=farbtafel((2.0,0,12.52),(1,0,0),(0,1,0),3.6,5.8)+kasten(3.6,4.4,-2.9,2.9,12.3,12.9,'rost')+[t for y in(-2.1,-.7,.7,2.1) for t in lampe((4.8,y,13.3),.52)]
    # Stossstange: Reifen und Eisenbahnschwelle
    S+=kasten(15.2,16.3,-5.6,5.6,3.4,4.8,'holz',.12)+[t for y in(-3.8,3.8) for t in kasten(14.0,16.5,y-.3,y+.3,3.2,5.0,'rost',.08)]+reifen((16.7,0,4.0),1.7,1.0,'rot',ax=(1,0,0))+stachelreihe((16.3,2.2,4.1),(16.3,5.2,4.1),4,(1,0,0),1.5,.26,r)+stachelreihe((16.3,-5.2,4.1),(16.3,-2.2,4.1),4,(1,0,0),1.5,.26,r)
    # Pritsche mit ungleichen Bordwaenden
    S+=kasten(-17.6,-3.4,-5.9,5.9,4.9,5.6,'riffel',.1); X=[(-17.4,-13.0,'tuerkis',2.5),(-12.9,-8.6,'well',3.1),(-8.5,-3.6,'rot',2.6)]
    for v in(1,-1):
        for i,(a,b,st,h) in enumerate(X): st=[st,['creme','oliv','rost'][i]][v<0]; S+=blech(((a+b)/2,v*6.0,5.3+h/2),(-v,0,0),(0,0,1),zacken(b-a,h,r,.10,.3),.22,st,**({'welle':(1,0,0)} if st=='well' else {'ab':.6}))
        for x in(-17.2,-12.95,-8.55,-3.6): S+=rohr((x,v*6.2,4.6),(x,v*6.2,8.6),.2,'rost',5)
        S+=bogenblech(-10.8,v,3.9,6.5,2.6,0.1,'rost')[:0]+farbtafel((-10.75,v*6.28,6.9),(-v,0,0),(0,0,1),3.4,1.5)
        S+=kasten(-17.7,-17.3,v*3.4,v*5.6,3.4,4.3,'rost',.08)+scheibe((-17.72,v*4.9,3.85),(-1,0,0),.36,'leuchte',8,farbe=(230,60,40))
    S+=blech((-3.4,0,7.4),(0,1,0),(0,0,1),zacken(11.6,3.8,r,.08),.25,'gitter')+blech((-17.7,0,5.6),(0,-1,0),(0,0,1),zacken(11,1.2,r,.1),.22,'gelb',ab=.6)
    S+=rohr((-17.4,-1.6,4.2),(-20.0,0,3.2),.28,'rot',6)+rohr((-17.4,1.6,4.2),(-20.0,0,3.2),.28,'rot',6)+ringrohr((-20.4,0,3.1),(0,0,1),.5,.16,'stahl',8)
    # Kran: Saeule vom Bagger, Gitterarm nach hinten, Greifer haengt ueber der Ladung
    A=zyl((-1.4,0,5.4),(0,0,1),1.0,1.9,'stahl',n=14)+kasten(-2.3,-.5,-.95,.95,6.2,13.6,'orange',.25,ab=.55)+dreh((-1.4,-1.5,13.2),(0,1,0),[(0,.02),(.01,.75),(3.0,.75),(3.01,.02)],'stahl',10)+kasten(-3.6,-2.1,-1.6,-.2,6.4,8.6,'motor',.1)+ringrohr((-3.7,1.1,8.0),(1,0,0),.6,.1,'rot')+blech((-1.35,0,10.6),(0,1,0),(0,0,1),eck(1.6,1.6),.1,'warn')[:0]
    A+=rohr((-2.6,.0,8.6),(-6.6,0,14.0),.36,'stahl',7)+rohr((-2.4,0,8.2),(-4.6,0,11.3),.55,'gelb',8); S+=an(A,'KRAN')
    B=fachwerk((-1.4,0,13.2),(-13.2,0,17.4),1.7,.9,6,'orange',.22)+zyl((-.4,-1.0,13.9),(0,1,0),2.0,.85,'stahl',n=12)+kasten(.0,1.9,-1.1,1.1,12.4,14.2,'grau',.2)+rohr((1.9,.6,13.3),(2.0,-.6,13.3),.1)+dreh((-13.2,-.7,17.4),(0,1,0),[(0,.02),(.01,.8),(.35,.55),(1.05,.55),(1.4,.8),(1.41,.02)],'stahl',12)+rohr((-1.0,0,15.0),(-13.0,0,17.9),.08,'stahl',3,enden=False)
    S+=an(B,'KRANARM'); G=gliederkette([(-13.2,.0,16.9),(-13.2,0,14.6)],.7,.13)+zyl((-13.2,0,13.2),(0,0,1),1.5,.85,'gelb',n=10,ab=.5)
    for i in range(5):
        q=2*math.pi*i/5+.3; u=c((math.cos(q),math.sin(q),0)); P=[c((-13.2,0,13.4))+u*a+c((0,0,h)) for a,h in((.7,0),(1.9,-.3),(2.3,-1.7),(1.5,-3.0),(.5,-3.5))]; G+=leitung(P,.34,'rost',5,.10)+rohr(c((-13.2,0,14.4))+u*.6,c((-13.2,0,12.7))+u*2.0,.14,'stahl',5)
    S+=an(G,'GREIFER')+fahne(-3.0,5.4,8,7.5); K['LADUNG01']=('CHASSIS',(-10.6,0,5.6)); T={'LADUNG01':an(schrotthaufen(-17.0,-4.0,5.5,5.6,3.9),'LADUNG01')}; return S,K,T
# ================================================================ Stachelbuggy
def buggy():
    """Rohrrahmen, Heckmotor mit offenen Kruemmern, nadelspitzer Bug, Stacheln, Drehring mit MG auf dem Kaefig"""
    K=kn(TURRET=('CHASSIS',(-1.6,0,8.3)),TURRETEL=('TURRET',(-1.2,0,10.0)),BARREL=('TURRETEL',(.6,0,10.0)),MUZZLE01=('TURRETEL',(5.6,0,10.0)),SMOKE01=('CHASSIS',(-10.4,2.4,6.0)),SMOKE02=('CHASSIS',(-10.4,-2.4,6.0))); r=np.random.default_rng(2)
    S=raeder(K,(7.6,),5.3,2.1,1.7,('gelb','tuerkis'),1.5)+raeder(K,(-6.6,),5.2,2.9,2.5,('rot','creme'),1.7,ab=3)
    R=lambda P,q=.26,st='rot':leitung(kurve(P,3),q,st,6,ab=.35,platten=99)
    S+=profil([(-8.6,2.7),(6.0,2.2),(11.6,2.7),(11.4,3.3),(5.6,4.4),(-1.0,3.7),(-8.6,3.9)],-1.9,1.9,'rost','rost')
    S+=zug([(3.6,[(-2.2,3.9),(-2.0,5.9),(2.0,5.9),(2.2,3.9)]),(8.2,[(-1.7,3.3),(-1.4,4.9),(1.4,4.9),(1.7,3.3)]),(12.0,[(-.8,2.8),(-.5,3.6),(.5,3.6),(.8,2.8)])],'rot',ab=.5)+farbtafel((6.1,0,5.52),(1,0,-.235),(0,1,0),4.4,2.7,.12)
    for v in(1,-1):
        S+=R([(11.3,v*.9,3.1),(6.2,v*2.6,4.6),(3.4,v*3.0,5.4),(.8,v*2.7,8.1),(-3.6,v*2.7,8.1),(-6.2,v*2.6,6.4),(-9.4,v*2.0,4.6)])+R([(6.2,v*2.6,3.0),(0,v*3.3,2.8),(-6,v*2.8,3.0)],.3,'rost')+R([(-3.6,v*2.7,8.1),(-3.9,v*3.0,5.4),(-3.6,v*3.0,3.0)],.22)+R([(3.4,v*3.0,5.4),(3.0,v*3.1,3.0)],.22)
        S+=[t for z in(2.6,3.4) for t in rohr((7.6,v*4.4,z-.3),(7.0 if z>3 else 8.6,v*1.4,z+.2),.17,'stahl',5)]+feder(7.4,v*3.5,2.5,5.3,.42)+feder(-6.0,v*3.6,3.0,6.4,.5)+rohr((-6.6,v*1.5,3.1),(-6.6,v*4.2,2.9),.38,'stahl',7)+rohr((-3.2,v*2.8,3.2),(-6.5,v*4.0,2.7),.2,'rost',5)
        S+=blech((.0,v*3.35,4.4),(-v,0,0),(0,0,1),zacken(5.6,2.3,r,.14,.8),.16,'tuerkis' if v>0 else 'gelb',ab=.6)+stachelreihe((-1.9,v*3.5,4.6),(1.9,v*3.5,4.6),4,(0,v,.1),1.4,.22,r)+bogenblech(7.6,v,4.5,6.2,2.1,2.75,'rot' if v>0 else 'oliv',25,150,6,ab=.6)+lampe((9.0,v*1.75,5.4),.48)
        S+=[t for i in range(4) for t in auspuff([(-5.0-.75*i,v*.9,5.6),(-5.0-.75*i,v*1.6,5.8),(-6.2-.7*i,v*2.1+.0,6.6+.1*i),(-7.4-.7*i,v*2.4,7.3+.05*i)],.20)]
    S+=R([(.8,-2.7,8.1),(1.0,0,8.3),(.8,2.7,8.1)])+R([(-3.6,-2.7,8.1),(-3.7,0,8.3),(-3.6,2.7,8.1)])+R([(-6.2,-2.6,6.4),(-6.3,0,6.6),(-6.2,2.6,6.4)])+R([(3.4,-3.0,5.4),(3.5,0,5.9),(3.4,3.0,5.4)],.24)
    S+=blech((3.0,0,6.7),(0,1,0),(-.55,0,1),zacken(4.6,1.5,r,.06),.12,'gitter')+stachelreihe((2.0,-2.4,8.3),(1.2,2.4,8.3),0,(1,0,1))
    # Sitze, Lenkrad, Heckmotor
    for v in(1,-1): S+=kasten(-1.9,.4,v*.35,v*2.0,3.7,4.4,'braun',.2)+kippe(kasten(-2.6,-1.9,v*.35,v*2.0,4.2,7.0,'braun',.2),(-2.2,0,4.2),-12+180*0)
    S+=ringrohr((1.7,1.1,5.4),(1,0,-.5),.6,.09,'schwarz',10,4)+rohr((2.6,1.1,4.9),(1.7,1.1,5.4),.09,'stahl',4)
    S+=kasten(-8.6,-4.4,-1.0,1.0,3.9,5.4,'motor',.15)+[t for v in(1,-1) for t in rolle(kasten(-8.4,-4.6,-.6,.6,5.0,6.2,'motor',.12),(0,0,5.2),v*-32)]+zyl((-6.5,0,6.0),(0,0,1),1.2,.95,'blank','kuehler',n=12)+zyl((-9.0,0,4.7),(1,0,0),.5,.95,'stahl',n=10)+kasten(-9.9,-9.3,-1.6,1.6,3.8,6.4,'kuehler',.08)
    S+=stachelreihe((11.8,-1.0,3.0),(11.8,1.0,3.0),3,(1,0,-.05),2.6,.26)+rohr((11.5,-3.4,3.0),(11.5,3.4,3.0),.3,'rost',6)+stachelreihe((11.6,-3.3,3.0),(11.6,-1.7,3.0),3,(1,0,0),1.7,.22,r)+stachelreihe((11.6,1.7,3.0),(11.6,3.3,3.0),3,(1,0,0),1.7,.22,r)
    S+=fahne(-9.2,-1.8,6.2,6.6,3.4,2.0)+kanister(-3.1,2.1,8.2,'oliv')[:0]+rohr((-9.4,-2.0,4.4),(-10.6,-2.4,6.0),.0001)[:0]
    # Drehring mit MG
    T=dreh((-1.6,0,8.2),(0,0,1),[(0,1.9),(.3,2.0),(.55,1.9),(.55,1.3)],'stahl',18)+scheibe((-1.6,0,8.5),(0,0,1),1.5,'dunkel',14)+rohr((-1.2,0,8.5),(-1.2,0,9.8),.28,'rost',7)+aufnahme((-1.6,3.0,9.4),1.0)+rohr((-1.6,1.2,8.6),(-1.6,3.0,9.1),.3,'rost',5)+rohr((-1.6,3.0,8.7),(-1.6,3.0,9.1),.5,'stahl',8)
    E=kasten(-2.6,.8,-.42,.42,9.6,10.5,'lauf',.1)+blech((.7,.95,10.2),(0,1,0),(-.15,0,1),zacken(1.4,2.5,r,.08),.14,'gelb',ab=.6)+blech((.7,-.95,10.2),(0,1,0),(-.15,0,1),zacken(1.4,2.3,r,.08),.14,'grau')+kasten(-1.5,-.1,-1.5,-.5,9.4,10.5,'oliv',.1)+rohr((-2.6,.3,10.0),(-3.4,.5,9.9),.1)+rohr((-2.6,-.3,10.0),(-3.4,-.5,9.9),.1)
    B=rohr((.8,0,10.0),(5.4,0,10.0),.20,'lauf',8)+dreh((.8,0,10.0),(1,0,0),[(0,.36),(2.8,.36),(2.82,.2)],'loch',8)+dreh((4.7,0,10.0),(1,0,0),[(0,.2),(.05,.34),(.75,.34),(.8,.26)],'lauf',8)+scheibe((5.51,0,10.0),(1,0,0),.22,'schwarz',8)
    S+=an(T,'TURRET')+an(E,'TURRETEL')+an(B,'BARREL'); T=anbau(K,'TURRET',(-1.6,3.0,9.45),.62)
    # Platten: Schalen an Kaefig und Bug; Ramme: Stachelbalken
    P=[]
    for v in(1,-1): P+=blech((-.6,v*3.35,6.6),(-v,0,0),(0,v*-.22,1),zacken(6.4,2.4,r,.10,.7),.25,'grau' if v>0 else 'rost',ab=.5)+blech((-7.6,v*2.9,6.4),(-v,0,0),(0,v*-.2,1),zacken(4.0,2.8,r,.1,.6),.25,'oliv')+blech((5.0,v*2.55,5.0),(-v,-.22,0),(0,v*-.2,1),zacken(3.6,1.8,r,.1,.6),.22,'creme',ab=.6)+blech((-6.6,v*6.75,3.0),(-v,0,0),(0,0,1),[(1.9*math.cos(q),1.9*math.sin(q)) for q in np.arange(9)*2*math.pi/9],.2,'rost')
    P+=blech((9.0,0,5.35),(0,1,0),(-1,0,.34),zacken(3.4,4.6,r,.08,.7),.2,'blau',ab=.6)+blech((2.2,0,7.35),(0,1,0),(-.62,0,1),[(-2.4,-1.2),(2.4,-1.2),(2.3,-.25),(-2.3,-.25)],.25,'grau')+blech((2.2,0,7.35),(0,1,0),(-.62,0,1),[(-2.3,.2),(2.3,.2),(2.2,.95),(-2.2,.95)],.25,'grau')
    M=profil([(12.0,1.2),(13.3,1.0),(12.7,2.6),(13.1,4.5),(12.4,4.4),(12.0,2.6)],-5.6,5.6,'rost','rost')+flick((13.0,-2.8,3.4),(0,1,0),(.2,0,1),2.8,1.2,'gelb',r)+flick((13.0,2.4,3.4),(0,1,0),(.2,0,1),2.2,1.2,'rot',r)+stachelreihe((12.9,-5.2,2.3),(12.9,5.2,2.3),9,(1,0,-.05),2.2,.32,r)+stachelreihe((12.8,-5.2,4.4),(12.8,5.2,4.4),8,(.7,0,.8),1.5,.24,r)+[t for v in(1,-1) for t in rohr((12.2,v*2.4,3.2),(8.8,v*1.3,3.5),.3,'rost',6)+rohr((12.2,v*4.8,2.6),(9.9,v*1.2,3.2),.22,'rost',5)]
    for m,q in(('PLATTEN01',P),('RAMME01',M)): K[m]=('CHASSIS',(0,0,0)); T[m]=an(q,m)
    return S,K,T
# ================================================================ Flickenpanzer
def flickenpanzer():
    """links kantiger US-Turm und Wanne in Sandgelb, rechts sowjetische Gusskuppel in Gruen, hinten GLA-Wellblech; dazwischen Schweissnaehte"""
    zt=8.4; K=kn(TURRET=('CHASSIS',(-1.0,0,zt)),TURRETEL=('TURRET',(3.4,0,10.4)),BARREL=('TURRETEL',(5.4,0,10.4)),MUZZLE01=('TURRETEL',(20.6,0,10.4)),SMOKE01=('CHASSIS',(-15.6,3.0,6.4)),SMOKE02=('CHASSIS',(-15.6,-3.0,6.4))); r=np.random.default_rng(3); S=[]
    lauf=[(12.4,3.6,2.3)]+[(x,2.15,1.65) for x in(8.2,4.4,.6,-3.2,-7.0)]+[(-12.0,3.5,2.3)]
    for v in(1,-1): S+=gleis(K,v,7.6,3.8,[(12.4,3.6,2.85),(8.2,2.2,2.2),(-7.0,2.2,2.2),(-12.0,3.5,2.85)],lauf,farben=('tan','tan','oliv','orange','tan') if v>0 else ('oliv','oliv','creme','oliv','rot'))
    # Wanne: Unterwanne, vorn links Abrams-Keil, vorn rechts T-55-Bug, hinten GLA-Blech
    S+=profil([(-14.4,2.6),(-13.0,1.5),(12.6,1.5),(14.6,3.4),(14.0,4.6),(-14.4,5.0)],-5.5,5.5,'rostdunkel','rost')
    S+=profil([(-1.4,4.6),(15.0,4.3),(15.2,4.9),(8.2,7.6),(-1.4,8.2)],.12,9.2,'tan','tan',ab=.32,misch=.04)+profil([(-1.4,4.6),(13.6,3.6),(14.6,4.6),(9.0,7.2),(-1.4,7.7)],-9.2,-.12,'oliv','oliv',ab=.32,misch=.04)
    S+=profil([(-15.2,4.7),(-1.3,4.7),(-1.3,7.7),(-9.0,7.9),(-15.0,7.0)],-9.2,9.2,'gelb','well',ab=.55,welle=(1,0,0))
    S+=leitung([(15.1,0,5.0),(12,0,6.25),(8.3,0,7.7),(3,0,8.05),(-1.3,0,8.25)],.26,'stahl',6)+leitung([(-1.35,-9.2,7.9),(-1.35,0,8.0),(-1.35,9.2,8.2)],.24,'stahl',6)
    N=(2.7,0,7.)      # Normale des US-Bugs
    S+=scheibe((11.7,4.6,6.34),(2.7,0,7),1.5,'usstern',18,farbe='tan',dichte=1.3)+flick((10.9,7.7,6.65),(0,1,0),(-7,0,2.7),2.3,3.4,'well',r)+flick((11.6,-3.2,6.1),(0,1,0),(-5.6,0,2.6),4.0,1.4,'rost',r)+rohr((12.2,-8.6,5.95),(12.2,-1.0,5.95),.3,'stahl',6)
    S+=farbtafel((11.0,-6.2,6.45),(0,1,0),(-5.6,0,2.6),4.8,2.4)+[t for v in(1,-1) for t in lampe((13.0,v*8.0,6.6),.55)+rohr((12.6,v*8.0,5.4),(12.6,v*8.0,6.3),.15)+leitung([(14.6,v*3.4,4.0),(15.8,v*3.4,4.2),(15.8,v*3.4,5.0),(14.8,v*3.4,4.9)],.24,'stahl',5)]
    # Seitenschuerzen: links US-Panzerplatten, rechts Zusammengesuchtes
    for i,(a,b) in enumerate(((9.4,13.4),(5.2,9.2),(1.0,5.0),(-3.2,.8),(-7.6,-3.4))): S+=blech(((a+b)/2,9.62,5.5),(-1,0,0),(0,0,1),eck(b-a,3.2,.25),.30,'tan' if i!=2 else 'creme',ab=.35)+schraube((a+.6,9.62,6.6),(0,1,0),.22)+schraube((b-.6,9.62,6.6),(0,1,0),.22)
    for i,(a,b,st) in enumerate(((8.6,13.0,'oliv'),(4.0,8.4,'rot'),(-1.4,3.8,'well'),(-6.6,-1.6,'gruen'))): S+=blech(((a+b)/2,-9.6,5.6),(1,0,0),(0,0,1),zacken(b-a,r.uniform(2.7,3.7),r,.16),.22,st,**({'welle':(1,0,0)} if st=='well' else {'ab':.55}))
    S+=reifen((-11.6,9.75,6.0),1.7,.9,'rot')+gliederkette(durchhang((-13.8,-9.5,7.2),(-7.2,-9.5,7.2),1.2),.8,.14)+[t for i in range(3) for t in kanister(-8.4,2.9+1.0*i,11.8,['oliv','rot','oliv'][i],knochen='TURRET')]
    # Heck: Kuehlergitter, Auspuff, Fass
    for y in(-4.4,4.4): S+=V4((-13.4,y-2.4,7.38),(-9.4,y-2.4,7.93),(-9.4,y+2.4,7.93),(-13.4,y+2.4,7.38),'kuehler',(-.13,0,1),quer=1)
    S+=zyl((-9.0,-1.4,7.8),(0,1,0),2.8,.6,'motor',n=10)+[t for y in(-3.0,3.0) for t in auspuff([(-13.0,y,6.0),(-15.4,y,6.0),(-15.9,y,6.6)],.55)]+fass((-15.9,0,5.4),(0,1,0),1.15,4.4,'tuerkis')+[t for y in(-1.2,1.2) for t in leitung([(-15.0,y,6.7),(-16.4,y,6.7),(-17.1,y,5.4),(-16.4,y,4.2),(-15.0,y,4.3)],.13,'stahl',4)]
    # Turm rechts: Gusskuppel; links: Keilturm; hinten: Wellblechkasten
    T=dreh((-1.0,0,zt-.6),(0,0,1),[(0,5.2),(.7,5.2)],'stahl',26); a0=np.radians(np.linspace(-180,0,15)); T+=[Stueck([[(-1.0+(6.4*math.cos(e)**.75)*math.cos(a)*1.0,min(0,(6.9*math.cos(e)**.75)*math.sin(a)),zt+.1+4.3*math.sin(e)) for a in a0] for e in np.radians((0,10,24,40,57,74,89))],'oliv',(-1.0,-.5,zt),ab=.30,misch=.03)]
    T+=[Flaeche([(-1.0+6.4*math.cos(e)**.75*s,.02,zt+.1+4.3*math.sin(e)) for s,E in((1,np.radians((0,10,24,40,57,74))),(-1,np.radians((74,57,40,24,10,0)))) for e in E],'rost',(0,1,0),dichte=.5)]
    o=[(-8.6,1.0),(-8.6,6.2),(-1.0,7.4),(6.6,4.6),(7.6,1.0)]; z0,z1=zt+.1,zt+4.0; U=[(-8.2,1.0),(-8.2,5.4),(-1.0,6.3),(3.6,3.9),(4.2,1.0)]
    for i in range(4): (x,y),(p,q),(d,e),(g,h)=o[i],o[i+1],U[i+1],U[i]; T+=V4((x,y,z0),(p,q,z0),(d,e,z1),(g,h,z1),'tan',(y-q,p-x,1.5) if i else (-1,0,.2),ab=.32,misch=.05)
    T+=[Flaeche([(x,y,z1) for x,y in U],'tan',(0,0,1),ab=.32,misch=.05),Flaeche([(x,y,z0) for x,y in o],'rostdunkel',(0,0,-1),dichte=.4),Flaeche([(8.6-1.0,1.0,z0),(4.2,1.0,z1),(-8.2,1.0,z1),(-8.6,1.0,z0)],'rost',(0,-1,0),dichte=.4)]
    T+=kasten(-7.6,3.2,-.35,1.2,zt+3.4,zt+4.35,'rost',.2)+leitung([(4.4,.5,zt+3.0),(3.4,.4,zt+4.42),(-3.0,.4,zt+4.5),(-7.8,.4,zt+4.42)],.28,'stahl',6)
    T+=kasten(-12.6,-7.6,-5.2,5.4,zt+.5,zt+3.4,'well',.2,welle=(0,1,1))+gelaender([(-12.4,5.2),(-12.4,-5.0),(-7.8,-5.0)],zt+3.4,1.2)+sack((-10.2,-3.0,zt+3.4),(3.4,2.0,1.3),1)+reifen((-10.2,1.8,zt+4.0),1.8,1.1,'gelb',ax=(0,0,1))+farbtafel((-12.72,0,zt+1.9),(0,-1,0),(0,0,1),6.4,2.0)
    T+=farbtafel((-4.6,3.4,z1+.12),(1,0,0),(0,1,0),4.6,3.2)+zyl((-2.0,-2.6,zt+3.9),(0,0,1),1.0,1.5,'rot',n=12,ab=.5)+kippe(zyl((-3.9,-2.6,zt+5.0),(0,0,1),.25,1.4,'oliv',n=12),(-3.6,-2.6,zt+5.0),-58)+scheibe((-2.0,-2.6,zt+4.93),(0,0,1),1.15,'dunkel',12)
    T+=flick((3.6,-3.6,zt+2.35),(.75,.65,0),(-.55,.6,.8),2.6,1.8,'gelb',r)+flick((-3.4,6.90,zt+2.0),(-1,.12,0),(0,-.25,1),3.4,2.0,'rot',r)+[t for i in range(4) for t in dreh((3.6-.9*i,6.0+.36*i,zt+2.5),(.75,.75,.55),[(0,.32),(1.2,.36),(1.2,.26)],'lauf',7,bild='nebel')]+gliederkette(durchhang((5.0,-4.3,zt+1.5),(-4.6,-5.9,zt+1.6),1.0),.8,.14)+fahne(-11.8,4.8,zt+3.4,8)
    T+=aufnahme((1.4,2.5,z1+.45),1.5)+zyl((1.4,2.5,z1-.1),(0,0,1),.3,1.9,'rost',n=12)
    E=kasten(3.4,6.6,-1.7,1.7,9.1,11.8,'grau',.4,ab=.4)+dreh((3.4,-2.0,10.4),(0,1,0),[(0,.02),(.01,1.3),(4.0,1.3),(4.01,.02)],'stahl',12)
    B=dreh((6.4,0,10.4),(1,0,0),[(0,1.0),(1.2,.95),(1.25,.68),(4.0,.66)],'oliv',12,platten=99)+dreh((10.2,0,10.4),(1,0,0),[(0,.95),(.1,1.05),(1.3,1.05),(1.4,.95)],'rost',12)+dreh((11.6,0,10.4),(1,0,0),[(0,.62),(5.4,.56)],'tan',12,platten=99)+dreh((14.4,0,10.4),(1,0,0),[(0,.6),(.1,.95),(1.7,.95),(1.8,.6)],'tan',12,platten=99)+dreh((17.0,0,10.4),(1,0,0),[(0,.58),(.05,.92),(.9,.92),(.95,.62),(1.4,.62),(1.45,.92),(2.6,.92),(2.7,.75)],'lauf',12)+scheibe((19.72,0,10.4),(1,0,0),.55,'schwarz',12)+scheibe((19.70,0,10.4),(1,0,0),.75,'stahl',12)+[t for x in(8.2,9.2) for t in ringrohr((x,0,10.4),(1,0,0),.78,.13,'stahl',10,4)]
    S+=an(T,'TURRET')+an(E,'TURRETEL')+an(B,'BARREL'); T=anbau(K,'TURRET',(1.4,2.5,z1+.5),.95); P=[]
    # Platten: Reaktivkacheln und Eisenbahnschienen; Ramme: Planierschild mit Stacheln
    for v in(1,-1):
        for i in range(6): P+=kasten(-7.2+3.5*i,-3.9+3.5*i,v*9.95,v*10.8,4.3,7.5,['grau','rot','gelb','oliv','tuerkis','grau'][(i+(v<0)*2)%6],.2,ab=.55)
        P+=rohr((-8.0,v*10.9,5.9),(14.0,v*10.9,5.9),.2,'stahl',5)+[t for i in range(5) for t in stachel((-5.4+3.5*i,v*10.8,6.7),(0,v,.1),1.5,.28)]
    for i in range(5):
        y=(i-2)*3.3; P+=kippe(kasten(9.4,13.6,y-1.45,y+1.45,7.05,7.75,['rost','gelb','grau','oliv','rot'][i],.2,ab=.55),(9.4,0,7.05),-23)
    M=profil([(16.4,.6),(17.6,.4),(17.0,2.0),(17.0,4.2),(17.9,6.4),(17.2,6.5),(16.3,4.4),(16.2,2.0)],-10.4,10.4,'gelb','rost',ab=.6)+blech((17.12,0,3.2),(0,1,0),(0,0,1),eck(6.4,2.0),.1,'warn')+flick((17.15,-6.6,3.0),(0,1,0),(0,0,1),3.6,2.0,'rost',r)+flick((17.15,6.8,3.3),(0,1,0),(0,0,1),3.0,1.7,'tuerkis',r)+stachelreihe((17.7,-9.8,6.3),(17.7,9.8,6.3),12,(.6,0,.9),1.9,.32,r)+stachelreihe((17.2,-9.6,1.2),(17.2,9.6,1.2),11,(1,0,.05),2.2,.36,r)+[t for v in(1,-1) for t in kasten(12.8,16.4,v*4.6-.5,v*4.6+.5,2.0,3.2,'rost',.12)+rohr((16.3,v*4.6,4.4),(14.4,v*4.6,3.2),.3,'stahl',6)]
    for m,q in(('PLATTEN01',P),('RAMME01',M)): K[m]=('CHASSIS',(0,0,0)); T[m]=an(q,m)
    return S,K,T
