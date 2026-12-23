"""Fahrzeuge C: Raketenorgel, Abrissbirne, Magnetkran"""
from fz_anbau import *
V4=viereck
def tragflaeche(o,span,t0,t1,d,stil,ns=6,**k):
    """abgesaegter Fluegelstummel quer (beide Seiten); o Mitte, t0/t1 Tiefe innen/aussen"""
    F=((.0,0),(.07,.62),(.25,1),(.55,.86),(.85,.35),(1.,.06)); Y=np.linspace(-span,span,2*ns+1); S=[]; o=c(o,float); T=lambda y:t0+(t1-t0)*abs(y)/span
    for v in(1,-1): S.append(Stueck([[o+c((T(y)*(.5-a),y,v*b*d/2*(1-.35*abs(y)/span))) for y in Y] for a,b in F],stil,('dir',0,0,v),uv=('x','y'),**k))
    for v in(1,-1): y=v*span; S.append(Flaeche([o+c((T(y)*(.5-a),y,w*b*d/2*.65)) for w,L in((1,F),(-1,F[::-1])) for a,b in L if b>.01 or w>0],'rost',(0,v,0)))
    return S
# ================================================================ Raketenorgel
def orgel():
    """Vierachser mit zwei getrennten Fuehrerhaeusern, darauf der Stummelfluegel eines Kampfhubschraubers mit acht Raketenbehaeltern"""
    xt,ze=-6.4,12.2; K=kn(TURRET=('CHASSIS',(xt,0,5.8)),TURRETEL=('TURRET',(xt,0,ze)),SMOKE01=('CHASSIS',(2.6,5.0,11.0)),SMOKE02=('CHASSIS',(2.6,-5.0,11.0))); r=np.random.default_rng(12)
    PY=[(y,z) for z in(ze+1.95,ze-1.95) for y in(5.5,1.95,-1.95,-5.5)]
    for i,(y,z) in enumerate(PY): K[f'MUZZLE{i+1:02}']=('TURRETEL',(xt+5.4,y,z))
    S=raeder(K,(11.8,5.8,-7.2,-13.2),5.75,2.7,2.3,('creme','rot','gelb','tuerkis','oliv'))+kasten(-17.4,15.2,-2.2,2.2,2.8,4.4,'rostdunkel')+[t for x in(11.8,5.8,-7.2,-13.2) for t in rohr((x,-5,2.7),(x,5,2.7),.45,'rost',7,enden=False)]
    # zwei schmale Haeuser, dazwischen Motor mit Kuehler
    for v in(1,-1):
        P=lambda a,b,z0,z1,f=.5:[(v*a,z0),(v*a,z1-f),(v*(a+.4),z1),(v*(b-.9),z1),(v*b,z1-1.2),(v*(b+.15),6.6),(v*b,z0)]; st='blau' if v>0 else 'creme'
        S+=zug([(4.4,P(2.0,6.1,4.2,10.8)),(12.4,P(2.0,6.1,4.2,10.8)),(14.0,P(2.0,6.1,4.0,10.2)),(15.6,[(v*2.0,3.6),(v*2.0,7.7),(v*2.4,7.8),(v*5.2,7.8),(v*5.9,7.7),(v*6.0,6.4),(v*5.9,3.6)])],st,ab=.42,misch=.08,fremd=('grau','rost','weiss') if 0 else ('grau','weiss','gelb'))
        S+=V4((14.13,v*2.5,10.0),(15.63,v*2.5,7.95),(15.63,v*5.5,7.95),(14.13,v*5.0,9.9),'glas',(1,0,.7),dichte=1.3)+blech((15.75,v*3.95,8.3),(0,1,0),(-.72,0,1),[(-1.7,-.3),(1.7,-.3),(1.7,.15),(-1.7,.15)],.12,'stahl')+V4((9.2,v*6.2,7.2),(12.8,v*6.2,7.2),(12.8,v*6.02,9.4),(9.2,v*6.02,9.4),'glas',(0,v,.1),dichte=1.2)+rohr((8.8,v*6.25,4.3),(8.8,v*6.05,9.6),.08,'rostdunkel',4,enden=False)
        S+=[Flaeche([(8.8+6.4*w,v*6.28,h) for w,h in((-1,2.9),(1,2.9),(.98,4.4),(.7,5.7),(-.7,5.7),(-.98,4.4))],'schwarz',(0,v,0),dichte=.35)]+bogenblech(11.8,v,4.4,7.15,2.7,3.3,'rost',10,170,7)+bogenblech(5.8,v,4.4,7.15,2.7,3.3,'gelb' if v>0 else 'rost',10,170,7,ab=.6)+farbtafel((7.0,v*4.0,10.92),(1,0,0),(0,1,0),4.6,2.8,.1)+dreh((11.4,v*4.0,10.7),(0,0,1),[(0,1.0),(.45,.95),(.5,.02)],'grau',10)
        S+=lampe((15.9,v*5.0,5.6),.6)+lampe((15.9,v*3.4,5.6),.48)+auspuff([(3.8,v*5.0,5.0),(3.6,v*5.0,6.4),(3.6,v*5.0,10.2),(3.1,v*5.0,11.2)],.42)+dreh((3.6,v*5.0,7.0),(0,0,1),[(0,.42),(.1,.72),(2.4,.72),(2.5,.42)],'loch',10)+leitung([(14.6,v*5.9,8.4),(15.4,v*7.0,8.8),(15.4,v*7.0,7.6)],.1,'rost',4)+kasten(15.2,15.5,v*6.7,v*7.4,7.0,8.9,'rost',.08)
    S+=kasten(5.0,14.4,-1.9,1.9,4.4,7.2,'motor',.2)+blech((14.6,0,5.9),(0,1,0),(0,0,1),eck(3.6,2.9,.2),.2,'kuehler')+zyl((7.6,-1.5,7.6),(0,1,0),3.0,.7,'stahl',n=10)+kasten(9.4,12.6,-1.6,1.6,7.2,8.6,'motor',.15)+rohr((11,0,8.4),(11,0,10.9),1.0,'rost',10)+blech((11,0,9.6),(1,0,0),(0,1,0),eck(3.0,3.9,.3),.3,'rost')+aufnahme((11,0,11.4),1.5)
    S+=kasten(15.6,16.9,-6.2,6.2,3.0,4.3,'grau',.15)+stachelreihe((16.8,-5.6,3.7),(16.8,5.6,3.7),9,(1,0,0),1.5,.28,r)
    # Pritsche: Riffelblech, Reservebehaelter, Stuetzen
    S+=kasten(-17.6,3.0,-6.1,6.1,5.0,5.7,'riffel',.1)
    for v in(1,-1):
        S+=bogenblech(-10.2,v,4.0,6.6,-.9,7.0,'rost',56,124,6)[:0]+blech((-10.2,v*6.2,6.0),(-v,0,0),(0,0,1),zacken(13.6,1.5,r,.1),.2,'creme' if v>0 else 'blau',ab=.55)+farbtafel((-10.4,v*6.36,6.0),(-v,0,0),(0,0,1),5.4,1.2)+kasten(-1.8,2.6,v*3.8,v*6.0,5.7,7.9,'oliv' if v>0 else 'holz',.15)
        S+=rohr((-3.6,v*5.9,5.4),(-3.6,v*7.4,5.0),.4,'gelb',7)+zyl((-3.6,v*7.4,3.2),(0,0,1),3.6,.5,'gelb',n=9)+rohr((-3.6,v*7.4,2.4),(-3.6,v*7.4,3.3),.3,'stahl',7)+zyl((-3.6,v*7.4,2.1),(0,0,1),.4,1.15,'rost',n=10)+kasten(-17.9,-17.5,v*3.2,v*5.8,3.6,4.7,'rost',.08)+scheibe((-17.92,v*5.1,4.15),(-1,0,0),.38,'leuchte',8,farbe=(230,60,40))
    S+=[t for i in range(3) for t in dreh((-17.0,-1.4+1.4*i,6.3+(.0 if i!=1 else 0)),(1,0,0),[(0,.52),(3.4,.52),(4.6,.05)],['rot','gelb','rot'][i],10,platten=99)][:0]+blech((-17.7,0,6.5),(0,-1,0),(0,0,1),zacken(11.6,1.6,r,.12),.22,'well')+fahne(-17.0,5.4,5.7,7.5)+[t for i in range(3) for t in kanister(-16.4+0*i,-4.4+1.1*i,5.7,['gelb','oliv','rot'][i],'y')]
    # Drehkranz, Saeule, Seilwinde
    T=dreh((xt,0,5.7),(0,0,1),[(0,4.0),(.6,4.0),(.65,3.4),(1.1,3.0),(1.1,.1)],'stahl',22)+profil([(xt-2.6,6.6),(xt+2.6,6.6),(xt+.9,ze+.4),(xt-.9,ze+.4)],-.95,.95,'orange',ab=.55)+rohr((xt-2.4,0,7.0),(xt-3.6,0,10.2),.4,'stahl',7)+[t for v in(1,-1) for t in kasten(xt-1.6,xt+1.6,v*1.4,v*3.0,6.8,8.2,'motor',.12)]+ringrohr((xt+1.0,-1.5,9.2),(0,1,0),.7,.11,'rot',10,4)
    # Fluegelstummel mit Behaeltern
    E=tragflaeche((xt,0,ze),8.3,5.6,4.2,1.15,'alu',platten=4)+dreh((xt,-1.15,ze),(0,1,0),[(0,.02),(.01,1.05),(2.3,1.05),(2.31,.02)],'stahl',12)
    C=['oliv','grau','rot','weiss','gelb','oliv','weiss','orange']
    for i,(y,z) in enumerate(PY):
        w=1 if z>ze else -1; E+=dreh((xt-4.6,y,z),(1,0,0),[(0,.35),(.5,.80),(1.6,1.28),(2.4,1.38),(8.6,1.38),(9.6,1.32),(9.7,1.18)],C[i],14,ab=.42,misch=.0,platten=3.2)+scheibe((xt+5.0,y,z),(1,0,0),1.22,'waben',18,dichte=1.5)+dreh((xt+4.7,y,z),(1,0,0),[(0,1.33),(.02,1.46),(.45,1.46),(.47,1.2)],'stahl',14)+scheibe((xt-4.6,y,z),(-1,0,0),.35,'russ',8)+kasten(xt-1.6,xt+1.8,y-.28,y+.28,z-w*1.3,z-w*1.75,'rost',.05)
        E+=[t for x in(-1.9,2.3) for t in dreh((xt+x,y,z),(1,0,0),[(0,1.38),(.01,1.47),(.4,1.47),(.41,1.38)],'rost',14,dichte=.6)]
    E+=[t for v in(1,-1) for t in farbtafel((xt-.3,v*7.55,ze+.55),(1,0,0),(0,1,0),3.2,1.1,.08)+dreh((xt-2.6,v*8.5,ze),(1,0,0),[(0,.3),(4.6,.3),(5.8,.02)],'rot',8,platten=99)+leitung(kurve([(xt-1.5,v*1.0,ze+.4),(xt-2.4,v*2.0,ze+.9),(xt-1.8,v*3.6,ze+.7),(xt-1.0,v*5.2,ze+.8)]),.12,'schwarz',4)]
    S+=an(T,'TURRET')+an(E,'TURRETEL'); T=anbau(K,'CHASSIS',(11,0,11.45),.95); P=[]; F=['gelb','rost','oliv','grau','rot']
    for v in(1,-1): P+=[t for i,(x,b,h,z) in enumerate(((11.6,5.2,3.0,7.6),(6.0,5.0,3.0,7.6),(-9.0,5.6,3.4,3.6),(-14.4,4.8,3.4,3.6))) for t in blech((x,v*7.2,z),(-v,0,0),(0,-v*.05,1),zacken(b,h,r,.12,.6),.3,F[(i+2*(v>0))%5],ab=.5)+[q for d in(-1.4,1.4) for q in rohr((x+d,v*6.0,z+.6),(x+d,v*7.1,z+.6),.2,'stahl',5)+stachel((x+d,v*7.2,z+.6),(0,v,0),1.2,.26)]]
    for v in(1,-1): P+=blech((15.7,v*3.95,9.25),(0,1,0),(-.75,0,1),[(-2.0,-.55),(2.0,-.55),(1.8,1.2),(-1.8,1.2)],.25,'rost' if v>0 else 'grau')+[q for d in(-1.4,1.4) for q in rohr((15.4,v*3.95+d,9.5),(14.4,v*3.95+d,9.3),.18,'stahl',5)]
    M=[]       # Ramme: Baggerschaufel mit Zaehnen
    M+=profil([(17.6,6.2),(17.2,3.4),(17.8,1.4),(19.6,.5),(22.4,.4),(22.4,.8),(19.8,1.1),(18.4,1.9),(17.9,3.5),(18.3,6.2)],-6.8,6.8,'orange','rost',ab=.6)+[t for v in(1,-1) for t in blech((19.4,v*6.8,2.6),(-v,0,0),(0,0,1),[((-v)*(a-19.4),b-2.6) for a,b in((17.5,6.2),(17.4,1.2),(19.6,.5),(22.4,.5),(20.6,3.6),(18.6,6.2))][::(-1 if v>0 else 1)],.35,'gelb',ab=.6)]+[t for y in np.linspace(-5.9,5.9,8) for t in profil([(21.6,.35),(24.6,.5),(21.8,1.1)],y-.42,y+.42,'stahl')]+[t for v in(1,-1) for t in rohr((17.5,v*4,3.4),(15.6,v*3.2,3.4),.42,'stahl',7)+rohr((17.8,v*2.0,5.6),(16.2,v*1.6,4.0),.3,'stahl',6)]+stachelreihe((18.0,-6.2,6.2),(18.0,6.2,6.2),8,(.4,0,1),1.7,.3,r)
    for m,q in(('PLATTEN01',P),('RAMME01',M)): K[m]=('CHASSIS',(0,0,0)); T[m]=an(q,m)
    return S,K,T
# ================================================================ Abrissbirne
def birne():
    """niedriger Dreiachser mit halbem Haus links, Drehkran mit Gittermast; die Eisenkugel haengt vor dem Fahrzeug an der Kette"""
    xt=-3.0; L=26.; g=math.radians(47); fu=c((1.0,0,8.4)); sp=fu+c((L*math.cos(g),0,L*math.sin(g))); H=c((sp[0]+.7,0,sp[2]-.6)); ku=H-c((0,0,16.2)); r=np.random.default_rng(14)
    K=kn(TURRET=('CHASSIS',(xt,0,5.6)),DREHEN=('TURRET',(xt,0,5.6)),MAST=('DREHEN',tuple(fu)),KETTE01=('MAST',tuple(H)),KUGEL=('KETTE01',tuple(ku)),SMOKE01=('DREHEN',(-9.4,-3.0,14.4)))
    S=raeder(K,(9.6,-6.4,-12.2),5.4,2.4,2.3,('gelb','creme','rot'))+kasten(-16,14.0,-2.4,2.4,2.8,4.4,'rostdunkel')+[t for x in(9.6,-6.4,-12.2) for t in rohr((x,-5,2.4),(x,5,2.4),.45,'rost',7,enden=False)]
    S+=kasten(-16.2,5.4,-5.9,5.9,4.95,5.6,'riffel',.12)+kasten(-15.8,5.2,-3.9,3.9,3.6,5.0,'rost',.1)+kasten(5.0,14.2,-5.6,-.4,4.95,5.5,'riffel',.12)+kasten(5.0,14.0,-3.8,-.4,3.4,5.0,'rost',.1)+kasten(7.4,13.4,-5.2,-1.0,5.2,6.9,'motor',.2)+blech((10.4,-3.1,7.05),(1,0,0),(0,1,0),eck(5.6,3.8),.15,'kuehler')
    P=lambda z1,f=.6:[(-.3,3.8),(-.3,z1-f),(.3,z1),(5.0,z1),(5.8,z1-f-.3),(5.95,7.0),(5.9,3.8)]
    S+=zug([(7.4,P(10.4)),(11.4,P(10.4)),(13.0,P(9.9)),(14.4,[(-.2,3.8),(-.2,7.2),(.3,7.3),(5.0,7.3),(5.6,7.2),(5.75,6.6),(5.7,3.8)])],'orange',ab=.45)+V4((13.12,.2,9.7),(14.42,.2,7.45),(14.42,5.4,7.45),(13.12,5.0,9.6),'glas',(1,0,.5),dichte=1.3)+V4((8.5,6.03,7.3),(11.8,6.03,7.3),(11.8,5.9,9.4),(8.5,5.9,9.4),'glas',(0,1,.1))+[t for i in range(5) for t in rohr((13.3,.7+1.0*i,9.75),(14.6,.7+1.0*i,7.3),.1,'rost',4)]+V4((14.46,1.0,4.6),(14.46,4.6,4.6),(14.46,4.6,6.6),(14.46,1.0,6.6),'kuehler',(1,0,0))+farbtafel((9.5,2.7,10.52),(1,0,0),(0,1,0),3.8,4.2,.1)
    for v in(1,-1):
        S+=bogenblech(9.6,v,5.0,6.8,2.4,3.1,'rost' if v>0 else 'gelb',8,172,8,ab=.55)+lampe((14.9,v*4.9,5.4),.6)+kasten(-16.6,-16.2,v*3.4,v*5.6,3.4,4.4,'rost',.08)+scheibe((-16.62,v*4.9,3.9),(-1,0,0),.38,'leuchte',8,farbe=(230,60,40))
        for x in(3.2,-15.0): S+=kasten(x-.6,x+.6,v*5.6,v*7.0,3.9,4.8,'gelb',.12)+zyl((x,v*7.0,3.0),(0,0,1),3.0,.46,'gelb',n=9)+zyl((x,v*7.0,2.0),(0,0,1),.35,1.05,'rost',n=10)+rohr((x,v*7.0,2.2),(x,v*7.0,3.2),.28,'stahl',7)
        S+=farbtafel((-1.6,v*6.05,4.9),(-v,0,0),(0,0,1),5.0,1.2)+kasten(-13.8,-7.6,v*4.0,v*5.8,5.0,6.2,'gelb' if v>0 else 'rost',.12,ab=.6)[:0]
    S+=kasten(14.0,15.4,-6.0,6.0,3.0,4.2,'warn',.15)+dreh((xt,0,5.0),(0,0,1),[(0,3.9),(.55,3.9)],'stahl',22)
    # Oberwagen: Maschinenhaus, Gegengewicht aus Motorbloecken, Steuerstand
    T=dreh((xt,0,5.55),(0,0,1),[(0,3.6),(.5,3.6),(.5,.1)],'rost',22)
    D=kasten(-10.4,2.6,-4.4,4.4,6.0,6.9,'rost',.15)+zug([(-10.0,[(-4.2,6.9),(-4.2,11.4),(-2.6,12.6),(2.6,12.6),(4.2,11.4),(4.2,6.9)]),(-3.4,[(-4.2,6.9),(-4.2,11.4),(-2.6,12.6),(2.6,12.6),(4.2,11.4),(4.2,6.9)])],'gelb',ab=.5)+[t for v in(1,-1) for t in V4((-9.2,v*4.24,8.0),(-5.0,v*4.24,8.0),(-5.0,v*4.24,10.8),(-9.2,v*4.24,10.8),'kuehler' if v>0 else 'schild',(0,v,0),**({} if v>0 else {'farbe':'rot'}))]+farbtafel((-6.7,0,12.72),(1,0,0),(0,1,0),5.4,4.6,.1)
    D+=[t for i,(y,z,h) in enumerate(((-2.6,6.4,2.6),(0,6.4,2.9),(2.6,6.4,2.5),(-1.4,9.1,2.4),(1.4,9.3,2.3))) for t in kasten(-12.3,-10.0,y-1.3,y+1.3,z,z+h,['motor','rost','grau','tuerkis','motor'][i],.2)]+[t for z in(7.6,10.4) for t in gliederkette([(-10.0,-4.3,z),(-12.45,-3.6,z),(-12.45,3.6,z),(-10.0,4.3,z)],.8,.13)]+auspuff([(-9.4,-3.0,12.0),(-9.4,-3.0,14.0),(-9.9,-3.0,14.8)],.4)+auspuff([(-8.0,-3.0,12.0),(-8.0,-3.0,13.6),(-8.5,-3.0,14.4)],.4)
    D+=zug([(-3.2,[(1.5,6.9),(1.5,11.2),(4.6,11.2),(4.9,9.0),(4.6,6.9)]),(-.2,[(1.5,6.9),(1.5,11.2),(4.6,11.2),(4.9,9.0),(4.6,6.9)]),(1.2,[(1.5,6.9),(1.5,8.4),(4.6,8.4),(4.8,8.3),(4.6,6.9)])],'tuerkis',ab=.5)+V4((-.08,1.7,11.0),(1.24,1.7,8.6),(1.24,4.5,8.6),(-.08,4.4,11.0),'glas',(1,0,.6),dichte=1.2)+V4((-2.8,4.92,8.8),(-.4,4.92,8.8),(-.4,4.75,10.8),(-2.8,4.75,10.8),'glas',(0,1,.1))
    D+=zyl((-1.2,-4.0,8.4),(0,1,0),4.6,1.25,'kupfer','stahl',n=14)+kasten(-2.6,.2,-4.3,-3.9,6.9,8.8,'gelb',.1)+[t for v in(1,-1) for t in profil([(-.6,6.9),(2.6,6.9),(1.6,9.0),(.4,9.0)],v*1.3,v*1.6,'orange')+rohr((-3.2,v*1.2,7.0),(-5.2,v*1.2,17.0),.3,'orange',6)+rohr((-9.6,v*1.2,12.4),(-5.2,v*1.2,17.0),.26,'orange',6)]+rohr((-5.2,-1.6,17.0),(-5.2,1.6,17.0),.4,'stahl',8)+fahne(-9.6,3.6,12.4,6.5)
    M=fachwerk(fu,sp,2.6,1.1,9,'orange',.24,d=.13)+dreh((fu[0],-1.7,fu[2]),(0,1,0),[(0,.02),(.01,.8),(3.4,.8),(3.41,.02)],'stahl',12)+dreh((sp[0]+.2,-.75,sp[2]+.1),(0,1,0),[(0,.02),(.01,1.0),(.4,.7),(1.1,.7),(1.5,1.0),(1.51,.02)],'stahl',14)+lampe(fu+(sp-fu)*.72+c((.6,0,-1.1)),.6,(.9,0,-.5))
    sa,sb=sp+c((-.4,0,.5)),c((-5.2,0,17.0)); K['SEIL01']=('MAST',tuple(sa)); K['SEIL02']=('DREHEN',tuple(sb)); Se=[t for v in(1,-1) for t in rohr(sa+c((0,v*.8,0)),sa+(sb-sa)*.6+c((0,v*.8,0)),.09,'stahl',3,enden=False,knochen='SEIL01')+rohr(sb+c((0,v*.8,0)),sb+(sa-sb)*.6+c((0,v*.8,0)),.09,'stahl',3,enden=False,knochen='SEIL02')]+an(rohr(sa-c((0,.9,0)),sa+c((0,.9,0)),.2,'stahl',6),'MAST'); M+=[]+[t for q in(.25,.5) for t in ringrohr(fu+(sp-fu)*q,sp-fu,1.9-.8*q,.14,'rost',8,4)][:0]+stachelreihe(fu+(sp-fu)*.80+c((-.8,0,.8)),fu+(sp-fu)*.97+c((-.6,0,.7)),4,(-.7,0,.7),1.6,.24,r)
    kk=gliederkette([H,ku+c((0,0,2.7))],1.25,.2); G=[]; R=2.75
    G+=dreh(ku-c((0,0,R)),(0,0,1),[(R-R*math.cos(q),max(.02,R*math.sin(q))) for q in np.linspace(0,math.pi,10)],'rost',18)+dreh(ku-c((0,0,.45)),(0,0,1),[(0,R*.98),(.05,R*1.06),(.85,R*1.06),(.9,R*.98)],'gelb',18,ab=.7)+zyl(ku+c((0,0,R-.2)),(0,0,1),.7,.8,'stahl',n=10)+ringrohr(ku+c((0,0,R+.8)),(0,1,0),.5,.18,'stahl',8,4)
    for e,n in((38,6),(-38,6),(0,8)):
        for i in range(n): a=2*math.pi*(i+.5*(e>0))/n; u=c((math.cos(a)*math.cos(math.radians(e)),math.sin(a)*math.cos(math.radians(e)),math.sin(math.radians(e)))); G+=stachel(ku+u*R*(1.04 if e==0 else .97),u,1.25,.42)
    return S+an(T,'TURRET')+an(D,'DREHEN')+an(M,'MAST')+Se+an(kk,'KETTE01')+an(G,'KUGEL'),K,{}
def schwung(K):
    """JSVBIRNE_A: ausholen, Mast und Kugel nach vorn schlagen, auspendeln; 41 Bilder, letztes gleich erstem -> {Knochen: [Quaternion]}"""
    N=41; f=np.arange(N,dtype=float); W=lambda P:_weich(f,P)
    dreh_=W(((0,0),(4,-6),(12,-42),(15,-44),(22,0),(25,7),(32,-2),(40,0))); mast=W(((0,0),(12,8),(15,8),(22,-14),(24,-14),(33,2),(40,0)))      # + = hoch
    vor=W(((0,0),(6,6),(12,-10),(16,-20),(22,36),(23,37),(28,8),(33,-7),(37,2),(40,0))); quer=W(((0,0),(6,9),(12,2),(17,-14),(22,0),(27,6),(33,-3),(40,0)))
    q=lambda ax,g:(lambda h:c([*(c(ax,float)*np.sin(h)),np.cos(h)]))(math.radians(g)/2); m=lambda a,b:c([a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3],a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]]); O=dict(DREHEN=[],MAST=[],KETTE01=[],SEIL01=[],SEIL02=[]); fu,sa,sb=(c(K[k][1],float) for k in('MAST','SEIL01','SEIL02')); w0=math.degrees(math.atan2(sa[2]-sb[2],sa[0]-sb[0]))
    for i in range(N):
        g=math.radians(mast[i]); d=sa-fu; t=fu+c((d[0]*math.cos(g)-d[2]*math.sin(g),0,d[0]*math.sin(g)+d[2]*math.cos(g))); h=math.degrees(math.atan2(t[2]-sb[2],t[0]-sb[0]))-w0; O['SEIL02'].append(q((0,1,0),-h)); O['SEIL01'].append(q((0,1,0),-(h-mast[i])))
        O['DREHEN'].append(q((0,0,1),dreh_[i])); O['MAST'].append(q((0,1,0),-mast[i])); O['KETTE01'].append(m(q((0,1,0),mast[i]),m(q((0,1,0),-vor[i]),q((1,0,0),quer[i]))))
    return O
def _weich(x,P):
    """glatte Kurve durch Stuetzstellen (monotone Hermite), Anfang und Ende in Ruhe"""
    X,Y=map(np.array,zip(*P)); X=X.astype(float); d=np.diff(Y)/np.diff(X); m=np.r_[0,[0 if a*b<=0 else 2*a*b/(a+b) for a,b in zip(d,d[1:])],0]; i=np.clip(np.searchsorted(X,x,side='right')-1,0,len(X)-2); h=X[i+1]-X[i]; t=(x-X[i])/h; return Y[i]*(2*t**3-3*t*t+1)+h*m[i]*(t**3-2*t*t+t)+Y[i+1]*(3*t*t-2*t**3)+h*m[i+1]*(t**3-t*t)
# ================================================================ Magnetkran
def presswuerfel(x,y,z,g,f,r,**k):
    """zusammengepresstes Auto als Wuerfel"""
    S=kasten(x-g/2,x+g/2,y-g/2,y+g/2,z,z+g*.9,f,g*.10,ab=.62,platten=1.6,misch=.22,**k); s=S[0]; s.P[1:3]+=r.uniform(-.16,.16,s.P[1:3].shape); s.P[:,-1]=s.P[:,0]
    for _ in range(5): a=r.integers(3); v=r.choice((-1,1)); n=np.zeros(3); n[a]=v; o=c((x,y,z+g*.45))+n*g*.47+r.uniform(-.28,.28,3)*g*(1-np.abs(n)); u=r.normal(size=3); u-=n*(u@n); S+=blech(o+n*.12,u,np.cross(n,u),zacken(r.uniform(.8,1.7),r.uniform(.5,1.1),r),.14,['stahl','rost','creme','gelb'][r.integers(4)],**k)
    return S
def magn():
    """Raupenkran: zwei Riesenketten, Drehbuehne mit Generator, Seecontainer, Bomberkanzel als Fuehrerstand, Gegengewicht aus Presswuerfeln, Ausleger mit Magnetscheibe"""
    r=np.random.default_rng(20); L=29.; g=math.radians(33); fu=c((9.5,0,15.0)); sp=fu+c((L*math.cos(g),0,L*math.sin(g))); H=sp+c((1.0,0,-1.4)); ms=H-c((0,0,6.4))       # ms = Oberseite der Magnetscheibe
    K=kn(TURRET=('CHASSIS',(0,0,10.4)),TURRETEL=('TURRET',tuple(fu)),MAGNET=('TURRETEL',tuple(H)),MAGNETU=('MAGNET',tuple(ms-c((0,0,2.7)))),SMOKE01=('TURRET',(-13.2,-6.4,27.0)),SMOKE02=('TURRET',(-10.4,-6.4,26.0)),SMOKE03=('TURRET',(-7.6,-6.4,25.0)))
    S=[]; lauf=[(16.4,5.0,4.2)]+[(x,2.9,2.35) for x in np.linspace(12.6,-12.6,6)]+[(-16.6,5.1,4.2)]
    for v in(1,-1):
        S+=gleis(K,v,13.2,7.6,[(16.4,5.0,5.0),(12.6,3.0,3.0),(-12.6,3.0,3.0),(-16.6,5.1,5.0)],lauf,dick=.8,farben=('gelb','oliv','tan','rost_','oliv','grau','rot'),speiche=8)
        # Laufwerkstraeger, Umlauf mit Gelaender, Stuetzrollen
        S+=kasten(-13.5,13.2,v*9.3,v*16.6,6.2,8.6,'gelb',.3,ab=.5)+kasten(-14.5,14.2,v*8.8,v*17.3,10.95,11.35,'riffel',.1)[:0]+[t for x in(-10,-4.6,0.8,6.2,11.0) for t in dreh((x,v*16.7,8.0),(0,v,0),[(0,.9),(.35,.9),(.4,.3),(.55,.02)],'rolle' if 0 else 'stahl',12)]+farbtafel((-2.0,v*16.72,7.3),(-v,0,0),(0,0,1),9.0,1.9)+blech((6.6,v*16.75,7.3),(-v,0,0),(0,0,1),eck(4.6,2.0),.14,'warn')+blech((-9.8,v*16.75,7.3),(-v,0,0),(0,0,1),eck(3.8,2.0),.14,'warn')
        S+=[t for x in(-8.5,8.5) for t in kasten(x-2.4,x+2.4,v*6.5,v*12.5,4.4,8.6,'rost',.4)+[q for d in(-1.4,0,1.4) for q in schraube((x+d,v*9.0,8.6),(0,0,1),.36)]]
        S+=[t for x,st in((-9.2,'riffel'),(-3.0,'team'),(3.2,'riffel'),(9.2,'warn')) for t in kasten(x-2.9,x+2.9,v*10.2,v*16.4,10.3,10.6,st,.08)]+[t for x in(-11.8,-6.1,.1,6.3,11.9) for t in kasten(x-.25,x+.25,v*9.0,v*16.9,10.15,10.4,'rost',.05)+rohr((x,v*16.75,7.4),(x,v*16.75,10.4),.28,'rost',5)+rohr((x,v*9.3,8.4),(x,v*9.3,10.3),.28,'rost',5)]+leiter((0.0,v*17.1,1.6),(0.0,v*17.1,8.4),(1,0,0),.8)[:0]
    S+=kasten(-12.4,12.4,-7.6,7.6,3.6,9.0,'orange',.8,ab=.5)+[t for y in(-4.4,0,4.4) for t in blech((12.5,y,6.4),(0,1,0),(0,0,1),eck(3.6,3.6,.5),.25,['rost','schild','well'][int(y/4.4)+1],farbe='gelb')]+[t for v in(1,-1) for t in lampe((13.0,v*6.6,8.0),.8)]+kasten(12.4,14.6,-7.8,7.8,3.0,4.6,'warn',.2)+stachelreihe((14.5,-7.2,3.8),(14.5,7.2,3.8),10,(1,0,.05),2.4,.42,r)+dreh((0,0,8.9),(0,0,1),[(0,7.6),(.7,7.6),(.75,7.1),(2.3,7.1)],'stahl',34)+[t for i in range(24) for t in schraube((7.35*math.cos(i*math.pi/12),7.35*math.sin(i*math.pi/12),9.6),(0,0,1),.3)]
    # Drehbuehne
    T=dreh((0,0,10.3),(0,0,1),[(0,7.6),(.5,7.6)],'rost',30)+kasten(-18.5,11.5,-9.8,9.8,10.6,11.6,'riffel',.2)+[t for v in(1,-1) for t in kasten(-18.6,11.6,v*9.6,v*10.1,10.3,11.9,'gelb',.12,ab=.55)]+gelaender([(-2.0,-9.6),(11.2,-9.6),(11.2,-3.2)],11.6,2.2,.14)+gelaender([(-18.2,9.6),(1.2,9.6)],11.6,2.2,.14)
    # Seecontainer als Maschinenhaus (links)
    T+=kasten(-17.0,-3.6,1.2,9.0,11.6,19.2,'well',.15,farbe='blau',welle=(1,0,0),per=.8)+[t for x in(-17.0,-3.6) for y in(1.2,9.0) for t in kasten(x-.3,x+.3,y-.3,y+.3,11.5,19.5,'blau',.08,ab=.5)]+blech((-10.3,9.12,15.4),(-1,0,0),(0,0,1),eck(5.6,5.6,.9),.16,'schild',farbe='creme',dichte=1.5)+farbtafel((-10.3,5.1,19.36),(1,0,0),(0,1,0),11.4,5.6,.14)+[t for d in(-1.95,1.95) for t in blech((-3.35,5.1+d,15.4),(0,1,0),(0,0,1),eck(3.6,7.0,.2),.16,'rot' if d<0 else 'blau',ab=.55)+rohr((-3.1,5.1+d*.5,12.2),(-3.1,5.1+d*.5,18.8),.14,'stahl',5)]
    T+=[t for x in(-14.6,-6.2) for t in dreh((x,5.1,19.4),(0,0,1),[(0,.9),(.6,.9),(.7,1.5),(1.2,1.4),(1.7,.02)],'stahl',12)][:0]+gelaender([(-16.8,8.8),(-3.8,8.8)],19.3,1.6,.12)+leiter((-3.0,8.4,11.6),(-3.0,8.4,19.6),(0,1,0),.6)+fahne(-16.6,1.6,19.4,10,6.4,4.0)
    # Generator (rechts): Turbine eines Bombers treibt eine Kupferspule
    y=-4.9; z=15.4; T+=[t for x in(-15.0,-9.6,-4.2) for t in profil([(x-.5,11.6),(x+.5,11.6),(x+.5,z-1.5),(x-.5,z-1.5)],y-3.4,y+3.4,'rost')]+dreh((-17.4,y,z),(1,0,0),[(0,2.3),(.3,2.7),(1.4,2.9),(4.4,2.9),(4.8,2.6)],'alu',22)+scheibe((-17.3,y,z),(-1,0,0),2.25,'kuehler',20)+dreh((-17.4,y,z),(-1,0,0),[(0,.9),(.8,.5),(1.3,.02)],'stahl',12)
    for i in range(4): x=-12.4+2.0*i; T+=dreh((x,y,z),(1,0,0),[(0,2.5),(.05,3.25),(1.35,3.25),(1.4,2.5)],'kupfer',24)+dreh((x+1.4,y,z),(1,0,0),[(0,2.5),(.02,3.55),(.55,3.55),(.58,2.5)],'grau' if i%2 else 'stahl',24,ab=.5)
    T+=dreh((-4.4,y,z),(1,0,0),[(0,2.7),(.6,2.9),(1.4,2.5),(1.9,1.2),(2.4,.02)],'rot',20,ab=.55)+kasten(-2.6,1.6,-8.6,-1.8,11.6,15.2,'grau',.25,ab=.5)+[t for i in range(4) for t in scheibe((1.72,-7.6+1.6*i,14.0),(1,0,0),.55,'leuchte',10,farbe=[(120,255,140),(255,190,80),(255,90,60),(255,220,120)][i])]+blech((1.72,-5.2,12.6),(0,1,0),(0,0,1),eck(5.6,1.2),.1,'warn')
    for i,x in enumerate((-13.2,-10.4,-7.6)): T+=auspuff([(x,y-1.5,z+2.6),(x,-6.4,z+4.6),(x,-6.4,26.0-i),(x-.8,-6.4,27.2-i)],.75)+dreh((x,-6.4,20.6),(0,0,1),[(0,.75),(.1,1.15),(3.4,1.15),(3.5,.75)],'loch',12)
    T+=rohr((-14.4,-6.4,23.2),(-6.4,-6.4,22.6),.2,'rost',5)
    # Gegengewicht: Presswuerfel in Ketten
    F=['rot','gelb','tuerkis','creme','oliv','blau','orange','weiss','gruen']; T+=kasten(-24.0,-18.3,-9.6,9.6,10.2,11.2,'rost',.2)+kasten(-24.3,-23.9,-9.6,9.6,11.0,13.0,'rost',.1)
    n=0
    for h,M in((11.2,5),(15.2,4),(19.0,2)):
        for i in range(M): yy=(i-(M-1)/2)*3.85+r.uniform(-.12,.12)+(.0 if M!=2 else 2.2); T+=presswuerfel(-21.2+r.uniform(-.25,.25),yy,h,3.75,F[(n*4+n//3)%9],r); n+=1
    T+=[t for yy in(-5.6,1.9) for t in gliederkette(kurve([(-18.6,yy,11.4),(-19.0,yy,18.8 if yy<0 else 22.8),(-23.3,yy,18.8 if yy<0 else 22.8),(-23.9,yy,11.4)],4),1.1,.2)]
    # Bomberkanzel links vorn
    yk=6.9; zk=15.6; R=lambda f,o=0:[(yk+3.5*f*math.sin(a),zk+o+3.6*f*math.cos(a)) for a in np.arange(18)*2*math.pi/18]; T+=zug([(-1.6,R(1.)),(4.2,R(1.)),(8.4,R(.97))],'alu',glatt=True,offen=True)+[Flaeche([(-1.6,a,b) for a,b in R(1.)],'rost',(-1,0,0))]
    T+=zug([(8.4,R(.97)),(11.6,R(.90,-.1)),(14.2,R(.74,-.3)),(16.0,R(.50,-.5)),(16.9,R(.22,-.6)),(17.1,R(.02,-.62))],'kanzel',glatt=True,offen=True,rahmen=(((1,0,0),2.7,8.4),((0,1,0),2.3,yk),((0,0,1),2.4,zk-.6)),dichte=1.2)+zug([(2.0,[(yk-1.3,zk+3.0),(yk-1.2,zk+4.9),(yk,zk+5.4),(yk+1.2,zk+4.9),(yk+1.3,zk+3.0)]),(6.0,[(yk-1.3,zk+3.0),(yk-1.2,zk+4.9),(yk,zk+5.4),(yk+1.2,zk+4.9),(yk+1.3,zk+3.0)]),(8.6,[(yk-1.2,zk+3.0),(yk-1.1,zk+3.5),(yk,zk+3.6),(yk+1.1,zk+3.5),(yk+1.2,zk+3.0)])],'kanzel',rahmen=(((1,0,0),1.7,2.0),((0,1,0),1.3,yk-.65)),vorn='alu',hinten='alu')
    T+=[t for x in(1.0,8.2) for t in profil([(x-.6,11.6),(x+.6,11.6),(x+.6,13.4),(x-.6,13.4)],yk-2.4,yk+2.4,'rost')+dreh((x-.3,yk,zk),(1,0,0),[(0,3.52),(.01,3.72),(.6,3.72),(.61,3.52)],'rost',18)]+[Stueck([[(x,yk+w*3.58*math.sin(a),zk+3.68*math.cos(a)) for a in np.radians((66,84,102,120))] for x in np.linspace(4.8,8.3,5)],'weiss',('dir',0,w,0),muster='hai',maul=(8.8,zk-.7,3.7,1.5),dichte=1.2,ab=.2,misch=0) for w in(1,-1)]+farbtafel((-.1,yk,zk+3.72),(1,0,0),(0,1,0),2.6,2.6,.12)+flick((3.2,yk+3.55,zk+.6),(-1,0,0),(0,-.15,1),2.6,2.0,'gelb',r)
    # rechts vorn: Seilwinde, Faesser, Scheinwerfer
    T+=zyl((6.6,-8.6,13.6),(0,1,0),5.2,1.9,'kupfer','stahl',n=18)+[t for yy in(-8.9,-3.2) for t in profil([(4.4,11.6),(8.8,11.6),(7.4,14.8),(5.8,14.8)],yy-.2,yy+.2,'gelb',ab=.5)]+kasten(2.4,4.2,-7.4,-4.4,11.6,13.6,'motor',.2)+[t for i,(x,yy) in enumerate(((-.2,-8.6),(10.0,-6.6),(10.0,-9.0))) for t in fass((x,yy,13.2),(0,0,1),1.05,3.2,['rot','gelb','tuerkis'][i],1)][3*0:]
    for v in(1,-1): T+=profil([(6.8,11.6),(12.0,11.6),(10.6,16.2),(8.4,16.2)],v*2.7,v*3.3,'orange',ab=.5)+dreh((fu[0],v*3.3,fu[2]),(0,v,0),[(0,1.2),(.3,1.1),(.32,.02)],'stahl',14)+zyl((3.4,v*1.7,12.2),c((9.,0,4.4)),6.6,.75,'gelb',n=10)
    # Ausleger
    u=(sp-fu)/L; nn=c((-u[2],0,u[0])); A=fachwerk(fu,sp,4.4,2.0,9,'gelb',.42,d=.22,ab=.22,misch=0,farbe=(255,198,62))+dreh((fu[0],-2.65,fu[2]),(0,1,0),[(0,.02),(.01,1.3),(5.3,1.3),(5.31,.02)],'stahl',14)+dreh((sp[0]+.3,-1.3,sp[2]-.2),(0,1,0),[(0,.02),(.01,1.7),(.7,1.2),(1.9,1.2),(2.6,1.7),(2.61,.02)],'stahl',18)+[t for v in(1,-1) for t in blech(sp+c((.2,v*1.45,-.2)),(-v,0,0),(0,0,1),[(-1.7,-1.6),(1.7,-1.6),(1.7,1.4),(.6,2.0),(-1.7,1.6)],.25,'rot',ab=.5)]
    kp=fu+nn*9.0+u*1.0; A+=[t for v in(1,-1) for t in rohr(fu+c((0,v*1.9,0))+nn*1.6,kp+c((0,v*.7,0)),.42,'orange',7)+rohr(fu+u*7+c((0,v*1.7,0))+nn*1.8,kp+c((0,v*.7,0)),.32,'orange',6)+rohr(kp+c((0,v*.7,0)),sp+c((-.6,v*.8,1.2)),.14,'stahl',4,enden=False)]+rohr(kp-c((0,1.3,0)),kp+c((0,1.3,0)),.6,'stahl',10)
    A+=farbtafel(fu+u*13.5+nn*2.05,u,(0,1,0),6.5,2.6,.16)+[t for q in(.42,.80) for t in lampe(fu+u*L*q-nn*(2.9-1.2*q),.85,(.55,0,-.85))+rohr(fu+u*L*q-nn*(1.6-.6*q),fu+u*L*q-nn*(2.6-1.1*q),.16,'rost',4)]+leitung([fu+u*L*s+nn*((2.3-1.2*s)+.3*math.sin(s*30))+c((0,.5,0)) for s in np.linspace(.03,.98,16)],.3,'gummi',6)+stachelreihe(fu+u*L*.66+nn*1.6,fu+u*L*.93+nn*1.25,5,nn,2.2,.34,r)+flick(fu+u*4+c((0,2.32,0)),-u,nn,5.0,2.4,'rot',r)+flick(fu+u*18+c((0,-1.72,0)),u,nn,4.0,2.0,'tuerkis',r)
    # Magnetscheibe an drei Ketten
    m=ms; G=rohr(H+c((0,-.3,0)),H+c((0,.3,0)),.5,'stahl',8)+gliederkette([H,H-c((0,0,1.6))],1.0,.22)+kasten(H[0]-1.0,H[0]+1.0,-.8,.8,H[2]-3.4,H[2]-1.5,'warn',.25)
    for i in range(3): q=2*math.pi*i/3+math.pi/3; w=c((math.cos(q),math.sin(q),0)); G+=gliederkette([H-c((0,0,3.3))+w*.6,m+w*4.0+c((0,0,.35))],1.0,.2)+dreh(m+w*4.0,(0,0,1),[(0,.7),(.4,.6),(.42,.02)],'stahl',8)
    G+=dreh(m-c((0,0,2.5)),(0,0,1),[(0,5.9),(.25,6.3),(.75,6.3),(.8,5.7),(1.75,5.7),(1.8,6.2),(2.2,6.2),(2.5,5.6)],'rot',30,ab=.4,misch=.05)+dreh(m-c((0,0,1.75)),(0,0,1),[(0,5.75),(.02,6.0),(.95,6.0),(.97,5.75)],'kupfer',30)+scheibe(m,(0,0,1),5.65,'rot',30,ab=.4)+scheibe(m-c((0,0,2.5)),(0,0,-1),5.95,'magnet',30,dichte=1.2)
    for i in range(6): q=math.pi*i/3; w=c((math.cos(q),math.sin(q),0)); G+=wende(kasten(m[0]+1.6,m[0]+5.6,m[1]-.22,m[1]+.22,m[2],m[2]+.55,'stahl',.06),m,math.degrees(q)); p,t=q+.16,q+.88; G.append(Flaeche([m+c((a*math.cos(b),a*math.sin(b),.07)) for a,b in((2.0,p+.1),(5.2,p),(5.35,(p+t)/2),(5.2,t),(2.0,t-.1))],'team',(0,0,1)))
    G+=zyl(m,(0,0,1),.9,1.5,'stahl',n=14)+leitung(kurve([H+c((-1.4,0,.6)),H+c((-2.6,.6,-2.2)),m+c((-2.0,1.0,2.4)),m+c((-1.0,.4,.8))]),.26,'gummi',6)
    b=m-c((0,0,2.6))        # was noch an der Scheibe klebt
    G+=blech(b+c((2.2,1.6,-.15)),(1,.3,0),(-.3,1,0),zacken(3.4,2.4,r),.16,'tuerkis',ab=.6)+blech(b+c((-2.4,-1.4,-.2)),(1,-.5,.05),(.5,1,0),zacken(3.0,2.0,r),.16,'gelb',ab=.6)+rohr(b+c((-3.5,2.4,-.2)),b+c((1.0,3.6,-.25)),.22,'rost',6)+reifen(b+c((1.6,-2.8,-.45)),1.3,.8,'creme',ax=(0,0,1))+rohr(b+c((-.6,.6,-.1)),b+c((-.2,.4,-2.4)),.18,'stahl',5)
    for k in K:
        if k[:4] in('TURR','MAGN','SMOK'): K[k]=(K[k][0],tuple(c(K[k][1],float)+c((0,0,.9))))
    return S+schieb(an(T,'TURRET')+an(A,'TURRETEL')+an(G,'MAGNET'),(0,0,.9)),K,{}
