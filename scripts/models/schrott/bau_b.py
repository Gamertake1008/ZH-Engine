"""Wellblechkaserne, Werkstatt, Basar"""
from bau_schrott import *
from bau_a import bogen
def halbrund(x0,x1,R,z,stil,n=14,innen='innen',**k):
    """Wellblechtonne entlang x auf Hoehe z"""
    X=np.linspace(x0,x1,max(2,round((x1-x0)/11)+1)); a=np.radians(np.linspace(0,180,n+1)); f=lambda r:[[(x,r*math.cos(q),z+r*math.sin(q)) for q in a] for x in X]; return [Stueck(f(R),stil,(sum(X)/len(X),0,z-20),**k)]+([Stueck(f(R-.3),innen,('gegen',(x0+x1)/2,0,z+1))] if innen else [])
def giebel(x,R,z,v,stil,tor=None,n=14,**k):
    """Stirnwand der Tonne; tor=(halbe Breite, Hoehe) laesst eine Oeffnung ab Boden z=0"""
    S=[]; w,h=tor or(0,0); Y=np.linspace(-R,R,2*n+1); Y=np.unique(np.concatenate([Y,[-w,w]])) if tor else Y; o=lambda y:z+math.sqrt(max(0,R*R-y*y))
    for T,u in(([y for y in Y if y<=-w],0),([y for y in Y if -w<=y<=w],h),([y for y in Y if y>=w],0)) if tor else ((list(Y),0),): S.append(Stueck([[(x,y,min(u,o(y))),(x,y,o(y))] for y in T],stil,('dir',v,0,0),**k))
    return S
def JSBKAS():
    B=Bau(4); r=B.rng; D=B.dazu; D(boden(72,62,9,spur=[(35,-9,18,-9)]))
    # Haupttonne auf Sandsacksockel, vorn offen mit Tuer
    y0=-9.5; H=[]; H+=halbrund(-31,15,12.2,2.6,'well',16,feld=(5.4,4.2),flick=.16,ril=.9,rv=0,eigen=1)
    for x in(-31,-15.6,-.3,15): H+=schlauch([(x,12.35*math.cos(q),2.6+12.35*math.sin(q)) for q in np.radians(np.linspace(0,180,17))],.38,'rost',4)
    H+=giebel(14.8,12.1,2.6,1,'well',(3.1,9),flick=.3,feld=(4,4))+giebel(-30.8,12.1,2.6,-1,'well',feld=(4,4)); H+=[Stueck([[(x,v*12.2,0),(x,v*12.2,2.7)] for x in(-31,15)],'beton',('dir',0,v,0)) for v in(-1,1)]
    H+=[Stueck([[(-12+i*1.,12.42*math.cos(q),2.6+12.42*math.sin(q)) for q in np.radians(np.linspace(22.5,157.5,13))] for i in(0,6.5)],'team',(-9,0,-15),ril=.9,wappen=0),Stueck([[(3.4+i,12.42*math.cos(q),2.6+12.42*math.sin(q)) for q in np.radians(np.linspace(22.5,157.5,13))] for i in(0,2.6)],'team',(4.4,0,-15),ril=.9)]
    H+=kiste((15.2,0,9.6),(1.2,8.6,1.1),'rost')+[q for v in(-1,1) for q in kiste((15.2,v*3.7,4.6),(1.2,1.1,9.2),'rost')]
    H+=[q for v in(-1,1) for q in [scheibe((14.95,v*7.4,7.2),(1,0,0),1.7,'glas',12),dreh((14.7,v*7.4,7.2),(1,0,0),[(0,2.1),(.5,2.),(.5,1.6)],'stahl',12)]]
    H+=kiste((-8,0,.55),(45,23,.3),'holz',seiten='Z')+kiste((15.5,0,13.),(.3,4.4,4.4),'team',seiten='X',wappen=1,hoehe=4.2,tinte=(38,32,30))
    for i in range(5):
        for v in(-1,1): H+=kiste((-24+i*7,v*8.6,1.7),(5.6,2.4,.5),'tuch',farben=('oliv','grau'))+kiste((-24+i*7,v*8.6,4.6),(5.6,2.4,.5),'tuch',farben=('braun','oliv'))
    D(leg(H,(0,y0,0))); D(an(leg(kiste((0,3.,4.5),(.6,6.,9),'rost',farbe='tuerkis',ab=.35,seiten='xXyYZ')+kiste((.4,5.,4.6),(.4,.5,1.2),'stahl')+kiste((.36,3,7.2),(.2,3.6,1.),'gitter',seiten='X')+[q for z in(2,6) for q in kiste((.36,3.,z),(.2,5.6,.5),'stahl')],(15.6,y0-3.,0)),'DOOR')); B.knochen['DOOR']=((15.6,y0-3.,0),None)
    q=lambda a:(0,0,math.sin(math.radians(a)/2),math.cos(math.radians(a)/2)); B.anim['AUF']=(20,{'DOOR':[('Q',[q(-105*(.5-.5*math.cos(math.pi*i/19))) for i in range(20)])]}); B.anim['ZU']=(20,{'DOOR':[('Q',[q(-105*(.5+.5*math.cos(math.pi*i/19))) for i in range(20)])]})
    D(leg(kiste((0,0,.6),(5,8,.8),'platte'),(18.6,y0,0)),tuch((15.6,y0-5.4,11.6),(15.6,y0+5.4,11.6),(22.6,y0+6,9.4),(22.6,y0-6,9.4),hang=.8,farben=('rot','creme'),bahn=1.8),stab((22.5,y0-6,0),(22.5,y0-6,9.5),.25,'holz',5),stab((22.5,y0+6,0),(22.5,y0+6,9.5),.25,'holz',5))
    for y in(y0-9.8,y0+9.8): D(sackwall([(17.2,y-1.5),(17.4,y+2.)],3.8,2.4))
    # Schlafbus daneben mit Dachnest, Ofenrohre
    D(leg(bus(36,'gelb'),(-9,15.4,-.3),z=180)); D(sackwall([(-22,12.6),(-22,18.2)],2.6,1.6) and leg(sackwall([(-24,-3),(-14,-3)],2.4,1.6)+sackwall([(-24,3),(-14,3)],2.4,1.6)+sackwall([(-24.4,-3),(-24.4,3)],2.4,1.6),(0,15.4,9.7)),tuch((-25,11.6,16.6),(-13.4,11.6,16.6),(-13.4,19.4,15.6),(-25,19.4,15.6),hang=1.2,farben=('oliv','sand'),bahn=2.6),*[stab((x,y,9.7),(x,y,16.4),.22,'holz',5) for x in(-25,-13.4) for y in(11.6,19.4)])
    D(rohr((-2,17,9.4),(-2,17,14.6),.55,'rost',8),rohr((-2,17,14.4),(-.2,17,15.6),.55,'rost',8),rohr((-22,y0-5,11),(-22,y0-5,19.6),.7,'rost',8),[dreh((-22,y0-5,19.6),(0,0,1),[(0,1.3),(1.3,.1)],'rost',8)],leiter((8.4,20.4,.3),(6.4,19.6,9.8),1.7,'reling'),leg(auto('limo','tuerkis',False,.7),(3,15.4,9.7),z=6,m=.9) if 0 else leg(fass('blau'),(2,14,9.7)),leg(fass('rot'),(4.6,16.5,9.7)))
    D(kiste((-9,20.6,.9),(26,.7,1.6),'beton')); 
    # Wachturm hinten: Traktorkabine auf Traeger
    D(traeger((-29,24.5,0),(-29,24.5,20),5,3.8,4,.3),kiste((-29,24.5,20.3),(7.4,7.4,.5),'holz'),leg(stumpf((-3,3,-3,3),(-2.6,2.6,-2.7,2.7),0,5.4,'glas','lack',farbe='orange',rahmen=.6),(-29,24.5,20.5)),leiter((-26,24.5,0),(-27,24.5,20.4),1.7)); B.strahler((-25.4,23,22.5),(.8,-.35,-.6),13)
    # Uebungsplatz: Autotueren als Scheiben, Reifenbahn, Hantelbank, Waesche
    for i,(x,y) in enumerate(((31,12),(32,17.5),(31,23))): D(stab((x,y,0),(x,y,5.6),.25,'holz',5),leg(platte(3.6,3.6,'lack',.3,farbe=('rot','weiss','blau')[i],ab=.4),(x-.3,y,4.6),z=90),[scheibe((x-.52,y,4.9),(-1,0,0),1.1,'lack',12,farbe='weiss',ab=.1,feld=None),scheibe((x-.58,y,4.9),(-1,0,0),.5,'lack',10,farbe='rot',ab=.1,feld=None)])
    for i in range(6): D(leg(reifen(1.8,1.1),(16+i*2.3,13.5+(i%2)*3.8,.8)))
    D(sackwall([(13,24),(24,25.4)],3,2),leg(kiste((0,0,1.6),(5,1.6,.4),'holz')+kiste((-1.6,0,.8),(.5,1.4,1.6),'rost')+kiste((1.6,0,.8),(.5,1.4,1.6),'rost'),(27,3.4,0),z=30),leg(stab((0,-3,0),(0,3,0),.16,'stahl',5)+leg(rad(1.1,.8,10),(0,-2.6,0))+leg(rad(1.1,.8,10),(0,2.6,0)),(26,3,2.2),z=30))
    D(stab((24,-26,0),(24,-26,8),.25,'holz',5),stab((8,-27,0),(8,-27,8),.25,'holz',5),seil((24,-26,7.6),(8,-27,7.6),.7)); 
    for i,f in enumerate(('blau','creme','oliv','rot')): x=21-i*3.4; D(blatt([[(x,-26.2-i*.2,3.6+.3*(i%2)),(x,-26.2-i*.2,7.1)],[(x-2.4,-26.35-i*.2,3.6),(x-2.4,-26.35-i*.2,7.05)]],'tuch',.1,farben=(f,),bahn=9))
    D(leg(generator(),(-22,-26,.2),z=182),leg(auto('kombi','rot',False),(-6,-27.4,.1),z=4),leg(fass('gruen'),(-33,-20,0)),leg(fass('gelb'),(-33.4,-16.6,0)),leg(kiste((0,0,1.6),(4,3.4,3.2),'holz'),(-33,-10,.3),z=10),leg(reifenstapel(3,2.1,1.3,r),(31,-22,.2)),flagge((22,-19.4,0),18,8.4,5.6)); [D(leg(platte(5,4,('lack','well')[i%2],.3,farbe=('orange','zink')[i%2]),(32.4,-14+i*4.9,2),z=90+i*7-9,x=-10)) for i in range(2)]
    B.feuer(27,-17,.2); B.feuer(12,8.4,.2); B.kette((22.5,y0+6,9.4),(8,14,11),6,1.6); B.kette((-24,y0,15),(-28,22,21),8,1.8); B.licht.append((15,y0,1.2,12,(255,200,120)))
    B.rauch((-22,y0-5,21),(-.2,17,15.8),(-19.4,-26,9)); B.brand((-10,y0+3,13.6),(-16,15.4,10)); return B
TW,TH=15.,19.   # halbe Torbreite, Torhoehe
def JSBWERK():
    B=Bau(5); r=B.rng; D=B.dazu; D(boden(102,92,13,spur=[(50,0,18,0),(48,-3,10,1)])); w=26; x0,x1=-44,36; h=21.
    D(kiste((-4,0,.42),(80,52,.12),'platte',seiten='Z',feld=(8,8),dichte=.75))
    # Waende: Flickwerk, aussen und innen
    F=[('well',dict(farbe='zink')),('cont',dict(farbe='blau')),('flugo',dict(farbe='oliv')),('well',dict(farbe='creme',ab=.5)),('schiff',dict(farbe='marine')),('cont',dict(farbe='rot')),('flug',dict(farbe='alu')),('well',dict(farbe='tuerkis',ab=.5))]
    for v in(-1,1):
        for i in range(8): st,k=F[(i*3+(v>0)*2)%8]; a,b=x0+i*10,x0+i*10+10; z=r.uniform(9,14); D([Stueck([[(a,v*w,0),(a,v*w,z)],[(b,v*w,0),(b,v*w,z)]],st,('dir',0,v,0),eigen=1,**k)]); st,k=F[(i*5+3+(v>0))%8]; D([Stueck([[(a,v*(w-.15),z-.4),(a,v*(w-.15),h)],[(b,v*(w-.15),z-.4),(b,v*(w-.15),h)]],st,('dir',0,v,0),eigen=1,**k)])
        D([Stueck([[(x0,v*(w-.6),0),(x0,v*(w-.6),h)],[(x1,v*(w-.6),0),(x1,v*(w-.6),h)]],'innen',('dir',0,-v,0))]); [D(kiste((x0+i*20,v*(w+.4),h/2),(1.3,1.1,h),'rost')) for i in range(5)]
    for y in(-19.5,-6.5,6.5,19.5): st,k=F[int(y+20)%8]; D([Stueck([[(x0,y-6.5,0),(x0,y-6.5,h)],[(x0,y+6.5,0),(x0,y+6.5,h)]],st,('dir',-1,0,0),eigen=1,**k)])
    D([Stueck([[(x0+.5,-w,0),(x0+.5,-w,h)],[(x0+.5,w,0),(x0+.5,w,h)]],'innen',('dir',1,0,0))])
    # Saegezahndach
    for i in range(4):
        a,b=x0+i*20,x0+i*20+20; st=('well','well','flugo','well')[i]; k=(dict(farbe='zink'),dict(farbe='creme',ab=.55),dict(farbe='oliv',flick=.3),dict(farbe='zink',ab=.6))[i]; z1=h+7.4
        for v in(-1,1): D([Stueck([[(a-1,0,h),(a-1,v*(w+1),h)],[(b-1.2,0,z1),(b-1.2,v*(w+1),z1)]],st,('dir',-.3,0,1),eigen=1,feld=(6,6),rv=1,**k)]) if v<0 or i!=2 else D([Stueck([[(a-1,0,h),(a-1,w+1,h)],[(b-1.2,0,z1),(b-1.2,w+1,z1)]],'team',('dir',-.3,0,1),wappen=1,hoehe=14,tinte=(38,32,30),eigen=1)])
        D([Stueck([[(b-1.2,-w+j*13,h),(b-1.2,-w+j*13,z1)],[(b-1.2,-w+j*13+13,h),(b-1.2,-w+j*13+13,z1)]],'glas',('dir',1,0,0),rahmen=.5,farbe='rost' if 0 else 'braun') for j in range(4)]); [D(kiste((b-1.,-w+j*6.5,h+3.6),(.4,.4,7.2),'rost')) for j in range(9)]
        for v in(-1,1): D(polygon([(a-1,v*w,h-.1),(b-1.2,v*w,h-.1),(b-1.2,v*w,z1)],(0,v,0),'well',farbe='zink')); D(brett((a-1,v*(w+1),h+.2),(b-1.2,v*(w+1),z1+.2),.6,.8,'rost'))
        D(kiste((b-1.1,0,z1+.2),(.9,2*w+2.4,.7),'rost'))
    D(leg(platte(8,6,'cont',.3,farbe='gelb'),(-32,-14,h+5.7),x=90,z=0,y=-21),leg(platte(6,7,'lack',.3,farbe='orange',ab=.4),(7,-12,h+4.8),x=90,y=-21),leg(reifen(2.4,1.4),(-15,-6,h+3.6),y=-21),leg(reifen(2.4,1.4),(23,14,h+3.8),y=-21))
    # Torbau: Pfeiler aus gestapelten Fahrzeugen, Tragflaeche als Sturz
    for v in(-1,1):
        D([Stueck([[(x1,v*TW,0),(x1,v*TW,h+7.4)],[(x1,v*w,0),(x1,v*w,h+7.4)]],'schiff',('dir',1,0,0),farbe='marine',zwei=(5,'mennige'),eigen=1,text='07' if v>0 else '13',hoehe=5),Stueck([[(x1-.6,v*TW,0),(x1-.6,v*TW,h)],[(x1-.6,v*w,0),(x1-.6,v*w,h)]],'innen',('dir',-1,0,0))]); D(kiste((x1+.4,v*(TW+.9),TH/2),(2.2,1.6,TH),'warn'))
        for j in range(6): D(leg(flach(AUTOF[(j*3+(v>0)*4)%10],3.1,r),(x1+4.6,v*22.6,.2+j*3.15),z=r.uniform(-5,5)+180*(j%2),m=(.62,1.05,1)))
        D(kiste((x1+4.6,v*22.6,19.4),(8,7,.7),'platte'),traeger((x1+4.6,v*22.6,19.6),(x1+4.6,v*22.6,33),3.4,2.8,3,.32,'mennige','lack'))
    D([Stueck([[(x1,-TW,TH),(x1,-TW,h+7.4)],[(x1,TW,TH),(x1,TW,h+7.4)]],'schiff',('dir',1,0,0),farbe='marine',eigen=1)],kiste((x1+.5,0,TH+.7),(2.2,2*TW+3.4,1.5),'warn'),kiste((x1+1,0,TH+5.6),(.5,22,6.6),'team',seiten='XyYzZ',wappen=1,hoehe=6.2,tinte=(38,32,30),eigen=1))
    # Portalkran mit Haken und Motorblock
    D(traeger((x1+4.6,-29,34),(x1+4.6,29,34),3.2,n=13,r=.32,farbe='gelb',stil='lack'),kiste((x1+4.6,-20,36.4),(5,5.4,2.6),'motor'),kiste((x1+4.6,20,34),(4.4,4,4.6),'lack',farbe='rot'),seil((x1+4.6,20,32),(x1+4.6,20,26.6),0,.2)) 
    D(leg(kiste((0,0,0),(3.4,3,3),'motor'),(x1+4.6,20,25.2),z=20))
    # Torfluegel aus Tueren und Panzerplatten
    for k,v in((1,1),(2,-1)):
        T=kiste((0,-v*TW/2,TH/2),(.9,TW-.2,TH-.4),'rost',farbe='stahl',feld=(5,4.6),ab=.5,seiten='xXyYZ',eigen=1)
        for j,(y,z,b,h_,f,st) in enumerate(((3.9,4.6,5.4,6,'rot','lack'),(10.6,5.,5.6,7,'blau','cont'),(4.2,12.8,5.6,7,'gelb','lack'),(10.8,13.2,5.4,6,'oliv','panzer'))): T+=leg(platte(b,h_,st,.4,farbe=f),(.6,-v*y,z),z=90,x=r.uniform(-4,4))
        T+=[q for z in(1.2,9.2,17.6) for q in kiste((.75,-v*TW/2,z),(.5,TW-.6,.8),'stahl')]+brett((.8,-v*.8,1.4),(.8,-v*(TW-1),9),.5,.7,'stahl')+[q for i in range(4) for q in stachel((.8,-v*(2+i*3.6),9.2),(1,0,0),2.2,.42)]
        D(an(leg(T,(x1+1.2,v*TW,0)),f'TOR0{k}')); B.knochen[f'TOR0{k}']=((x1+1.2,v*TW,0),None)
    qz=lambda a:(0,0,math.sin(math.radians(a)/2),math.cos(math.radians(a)/2)); f=lambda i:98*(.5-.5*math.cos(math.pi*i/44)); B.anim['AUF']=(45,{f'TOR0{k}':[('Q',[qz(v*f(i)) for i in range(45)])] for k,v in((1,1),(2,-1))}); B.anim['ZU']=(45,{f'TOR0{k}':[('Q',[qz(v*f(44-i)) for i in range(45)])] for k,v in((1,1),(2,-1))})
    # Innen: Hebebuehne, Werkbaenke, Lampen
    for v in(-1,1): D(kiste((-14,v*21,2.4),(24,5,.6),'holz'),*[kiste((-24+i*5,v*21,3.6),(2.6,2.4,1.9),'motor') for i in range(5)],kiste((-14,v*22,1.2),(23,3,2.2),'lack',farbe='rot'))
    B.licht+= [(20,0,.7,18,(255,200,120)),(44,0,.6,17,(255,190,110)),(-14,0,.7,18,(255,200,120))]
    # links: Vordach mit Triebwerk am Kettenzug; rechts: Esse mit Kaminen
    D(tuch((-40,w,17),(-8,w,17),(-8,43,12.6),(-40,43,12.6),hang=1.6,n=8,farben=('oliv','sand','braun'),bahn=4),*[stab((x,43,0),(x,43,12.7),.32,'rost',5) for x in(-40,-24,-8)],leg(triebwerk(16,3.6),(-22,35,5.2),z=4),*[kiste((-22+a*5,35,1.1),(1.4,7,2.2),'holz') for a in(-1,1)],leg(triebwerk(10,2.4),(-34,34,3),z=80),leg(kiste((0,0,1.6),(4,3,3.2),'lack',farbe='rot'),(-11,38,.3)))
    D(leg(auto('van','blau',False),(8,36,.2),z=8),leg(leg(wanne('sand',22),m=.95),(27,36,.2),z=184))
    D(kiste((-30,-33,5.4),(20,13,10.8),'beton',seiten='xXyYZ',eigen=1),kiste((-30,-39.7,3.6),(5,.2,4.6),'glut',seiten='y'),kiste((-30,-39.8,6.4),(6.4,.8,1),'rost')); B.licht.append((-30,-44,.5,14,(255,120,40)))
    for i,(x,h_) in enumerate(((-36,47),(-28,41))): D([dreh((x,-33,10.6),(0,0,1),[(0,3.1),(1,3.),(1.2,2.2),(h_-15,2.),(h_-14.8,2.6),(h_-12,2.7),(h_-10.6,2.3)],'schiff',14,farbe=('mennige','marine')[i],feld=(4,3),eigen=1),scheibe((x,-33,h_-.3),(0,0,1),2.2,'schwarz',12)],*[seil((x,-33,h_-8),(x+a*9,-33+b*6.4,10.8 if a*b<9 else 10.8),0,.1) for a,b in((-.4,.9),(.7,-.9))])
    D(leg(halde(10,8,8,21,7,14),(-8,-36,.2)),leg(auto('pickup','rot',False),(14,-35,.2),z=172),leg(container(20,'gelb'),(29,-37,.2),z=3),leg(flach('tuerkis',3,r),(28,-37,9.8),z=8),leiter((-19.6,-30,0),(-20,-30,11),1.8),leg(fass('blau'),(14,-28.6,.2)),leg(fass('rot'),(17,-28.8,.2)),leg(generator(),(3,-43 if 0 else 41.6 if 0 else -29.2,.2),z=2))
    for x,y in((48,33),(47,-33)): D(leg(reifenstapel(4,2.3,1.5,r),(x,y,.2)))
    B.feuer(47,19 if 0 else 28.6,.2); B.feuer(47,-28.6,.2); B.strahler((x1+7,-12,33),(.35,.35,-.8),15); B.strahler((x1+7,8,33),(.3,-.2,-.8),15); B.kette((x1+6,-29,33),(29,-38,14),5,1.5); B.kette((x1+3,-22,33),(-24,-22,h+9),12,3.5)
    B.rauch((-36,-33,48),(-28,-33,42),(-2,4,h+5)); B.brand((-20,8,h+5),(12,-12,h+4)); B.fest=[(x1,TW,7),(x1,-TW,7)]; return B
def JSBBASAR():
    B=Bau(6); r=B.rng; D=B.dazu; D(boden(82,82,15,spur=[(40,4,24,2)]))
    # grosses Zelt in acht Bahnen, aufgehaengt an einem Kranmast
    n=8; a=lambda i:math.radians(22.5+45*i); FA=('rot','team','gelb','tuerkis','orange','team','blau','gruen'); R0,R1=2.2,19.; Z0,Z1=31,12.6
    for i in range(n):
        G=[]
        for t in np.linspace(0,1,6):
            q=[]
            for s in np.linspace(0,1,5): w=a(i)+(a(i+1)-a(i))*s; R=(R0+(R1-R0)*t); z=Z0+(Z1-Z0)*(1-(1-t)**1.9)+1.*(4*(s-.5)**2)*t*1.4; R*=1-.07*(1-4*(s-.5)**2)*t; q.append((R*math.cos(w),R*math.sin(w),z))
            G.append(q)
        G=A_(G); f=FA[i]; k=dict(wappen=1,hoehe=6,ort=(.62,.5),quer=1,tinte=(38,32,30)) if f=='team' else dict(farben=(f,f,'creme') if i%2 else (f,),bahn=2.6); D([Stueck(G,'team' if f=='team' else 'tuch',('dir',math.cos(a(i+.5)),math.sin(a(i+.5)),1.2),eigen=1,**k),Stueck(G-(0,0,.2),'tuch',('dir',-math.cos(a(i+.5)),-math.sin(a(i+.5)),-1.2),farben=('creme','braun'))])
        x,y=R1*math.cos(a(i)),R1*math.sin(a(i)); D(stab((x*.985,y*.985,0),(x*.985,y*.985,14.2),.42,('rost','holz')[i%2],6),seil((x,y,14),(x*1.22,y*1.22,.3),0,.1))
        G=[[(R1*.985*math.cos(w),R1*.985*math.sin(w),z) for z in(11.6 if k_%2 else 10.6,13.4)] for k_,w in enumerate(np.linspace(a(i),a(i+1),9))]
        if i!=7: D(blatt(G,'tuch',.1,farben=(FA[(i+3)%8] if FA[(i+3)%8]!='team' else 'creme',),bahn=1.2))
    D(traeger((0,0,0),(0,0,37),3.4,2.,9,.3,'gelb','lack'),kiste((0,0,37.3),(3.4,3.4,.6),'holz'),[dreh((0,0,37.6),(0,0,1),[(0,.4),(1,1.5),(2.4,1.5),(3.6,.2)],'lampe',10,licht=(255,190,90))],leg(flagge((0,0,0),12,9,5.6),(0,0,37))); B.birnen.append((0,0,39.5,9,(255,180,80)))
    D([Stueck([[(math.cos(q)*r_,math.sin(q)*r_,.5) for q in np.linspace(0,2*math.pi,25)] for r_ in(3,17.6)],'tuch',('dir',0,0,1),farben=('mennige','creme','rot','braun'),bahn=2.4,eigen=1)])
    # Auslagen im Zelt
    for i in range(7):
        w=a(i)+.39+.0; x,y=11.6*math.cos(w),11.6*math.sin(w); T=kiste((0,0,2.4),(3,8,.4),'holz')+[q for v in(-1,1) for q in kiste((0,v*3.4,1.2),(2.4,.5,2.4),'holz')]
        for j in range(5): T+=[*rohr((-1.2,-3+j*1.5,2.9),(1.4,-3+j*1.5,3.),.2,'stahl',5)] if i%2 else leg(fass(('oliv','rot','gelb')[j%3],.45,1.6),(0,-3+j*1.5,2.6))
        D(leg(T,(x,y,.4),z=math.degrees(w)))
    # Staende ringsum: jeder anders
    def markise(p,z,b,t,h1,h2,f): return leg(tuch((0,-b/2,h1),(0,b/2,h1),(t,b/2,h2),(t,-b/2,h2),hang=.9,farben=f,bahn=1.7)+stab((t,b/2,0),(t,b/2,h2),.22,'holz',5)+stab((t,-b/2,0),(t,-b/2,h2),.22,'holz',5),p,z=z)
    D(leg(container(22,'blau','X',b=9),(-26,-29,.2),z=52),markise((-19.2,-20.4,0),52,9,7,10,7.6,('gelb','rot')))
    for i in range(3): D(leg(leg(rohr((-5,0,0),(4.5,0,0),.85,'lack',9,farbe='oliv',ab=.12)+[dreh((4.5,0,0),(1,0,0),[(0,.85),(2.6,.08)],'lack',9,farbe='rot',ab=.1)],(0,0,2.+i*2.2)),(-27,-30,.3),z=52))
    D(leg(auto('van','weiss'),(-33.,2,.2),z=92),markise((-29.6,2,0),0,15,6.6,8.4,7,('gruen','creme')),leg(kiste((0,0,1.4),(3,12,2.8),'holz'),(-26,2,.3)),*[leg(leg(fass(('gruen','gelb','rot','blau')[i],.8,2.),(0,0,0)),(-26,-3.4+i*3.4,3.)) for i in range(4)])
    D(leg(bus(27,'tuerkis'),(-19.6,32,-.2),z=22),markise((-15.4,27,0),-68,14,6.4,8.6,7.,('orange','creme','blau')),leg(kiste((0,0,1.4),(12,2.6,2.6),'holz'),(-13.2,22,.3),z=22))
    D(leg(container(20,'gruen','X',b=9),(11,34,.2),z=-96),markise((9.8,24.6,0),-96,9.6,5.6,10,7.4,('blau','creme')) if 0 else leg(auto('pickup','rot'),(12,31.4,.2),z=186),markise((12,27.4,0),-90,15,5,8.2,6.8,('rot','gelb')),*[stab((6+i*2.2,30,5.6),(7+i*2.2,33,10),.28,('stahl','lauf' if 0 else 'rost')[i%2],6) for i in range(4)])
    D(markise((33,20,0),-150,12,9,9.4,7.2,('tuerkis','creme')),stab((33+3,20-5.2,0),(33+3,20-5.2,9.6),.25,'holz',5),stab((33-3,20+5.2,0),(33-3,20+5.2,9.6),.25,'holz',5),leg(kiste((0,0,1.5),(3,10,3),'holz'),(30.4,18.4,.3),z=-150),*[leg(rad(1.7,1.2,10),(30.4+(i-1.5)*1.3,18.4-(i-1.5)*2.2,4.7),z=30) for i in range(4)])
    D(markise((29,-24,0),140,13,9,9.6,7.2,('gelb','oliv','gelb')),stab((25,-28.8,0),(25,-28.8,9.8),.25,'holz',5),stab((33.4,-19,0),(33.4,-19,9.8),.25,'holz',5),leg(kiste((0,0,1.5),(3,10,3),'holz'),(26,-21.6,.3),z=140),leg(kiste((0,0,.8),(2,7,1.6),'karte'),(26,-21.6,3.3),z=140)); D(leg(panzerturm('sand')+leg(kanone(13),(6,0,2)),(6,-31.6,.4),z=186,m=.9)); D(leg(halde(5,4,4,41,3,9),(-9,-34,.2)))
    # Tor aus zwei alten Raketen
    def rakete(L): return [dreh((0,0,0),(1,0,0),[(0,1.3),(.1,1.7),(L*.66,1.7),(L*.70,1.55),(L*.9,.75),(L,.06)],'lack',14,farbe='weiss',ab=.16,feld=(4,3),band=((.0,.1,'rot'),(.6,.66,'gelb'),(.8,1,'rot')),eigen=1)]+[q for i in range(4) for q in leg(blatt([[(0,0,1.6),(4.6,0,1.6)],[(-.6,0,4.2),(2.4,0,4.2)]],'lack',.2,farbe='rot'),x=45+90*i)]
    for v in(-1,1): D(leg(rakete(25),(35,v*9.6,2.2),z=0,y=0) if 0 else leg(rakete(24),(36,v*10.6,2.4),y=-74,z=-90*v),kiste((36,v*10.8,1.2),(5.4,5.4,2.4),'beton'))
    D(kiste((36,0,17.6),(1,13,.8),'rost'),blatt([[(36,-6.2,12),(36,-6.2,17)],[(36,6.2,12),(36,6.2,17)]],'team',.2,wappen=1,hoehe=4.8,tinte=(38,32,30)))
    F=[(29.6,20),(27,-24),(-28,2),(-20,-22),(-15,25),(11,26)]
    for i,(x,y) in enumerate(F): B.kette((0,0,36),(x,y,8.6),9,2.5,True)
    B.kette((36,-10,18),(36,10,18),6,1,True); B.feuer(34,-13.8 if 0 else -15.6,.2); B.feuer(33,31 if 0 else 12,.2) if 0 else B.feuer(24,33,.2); B.feuer(-34,-17,.2); D(leg(generator(),(-34,20,.2),z=60)); B.licht+=[(0,0,.7,22,(255,190,110)),(22,2,.5,14,(255,180,120))]
    for x,y in((20,-35),(35,30)): D(leg(reifenstapel(3,2.1,1.3,r),(x,y,.2)))
    B.rauch((-32.7,22.3,9),(-26,-29,10),(6,-31,5)); B.brand((-9,-9,20),(-20,32,10.2)); return B
