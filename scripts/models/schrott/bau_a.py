"""Kommandozentrale (Flugzeugrumpf), Schrottpresse, Nachschublager (gekenterter Schiffsrumpf)"""
from bau_schrott import *
def bogen(X,a0,a1,stil,n=12,innen=None,m=1.,**k):
    """Rumpfhaut: X = [(x, Mitte z, Radius)]"""
    P=[ring(x,0,z,r*m,r*m,r*m,2,n,a0,a1) for x,z,r in X]; S=[]; mi=A_((np.mean([q[0] for q in X]),0,np.mean([q[1] for q in X]))); zu=a1-a0>=359; S.append(Stueck(P,stil,'aussen' if zu else tuple(mi),zu=zu,**k))
    if innen: P=[ring(x,0,z,r*m-.35,r*m-.35,r*m-.35,2,n,a0,a1) for x,z,r in X]; S.append(Stueck(P,innen,'innen' if zu else ('gegen',*mi),zu=zu))
    return S
def spant(x,z,r,a0,a1,d=.38,stil='stahl',n=12): return schlauch([(x,r*math.cos(q),z+r*math.sin(q)) for q in np.radians(np.linspace(a0,a1,n+1))],d,stil,4)
def tragflaeche(L,stil='flugo',**k):
    """L: [(y, z, Vorderkante x, Tiefe, Dicke)]"""
    return loft([[(x,y,z),(x-.22*c,y,z+.62*t),(x-.65*c,y,z+.45*t),(x-c,y,z),(x-.65*c,y,z-.30*t),(x-.22*c,y,z-.42*t)] for y,z,x,c,t in L],stil,**k)
def fleck(y0,y1):
    """Spielerfarbe genau auf der Oberseite der linken Tragflaeche"""
    a,b=A_((26,28.2,23.5,15,2.6)),A_((43.5,29.4,21.8,10.5,1.6)); G=[]
    for f,h in((.24,.62),(.63,.46)): G.append([((q:=a+(b-a)*(y-26)/17.5)[2]-f*q[3],y,q[1]+h*q[4]+.16) for y in(y0,y1)])
    return [Stueck(G,'team',('dir',0,0,1),wappen=1,hoehe=5.6,tinte=(38,32,30),eigen=1)]
def JSBZENT():
    B=Bau(1); r=B.rng; F=dict(farbe='oliv'); D=B.dazu
    D(boden(112,92,3,spur=[(56,18,8,40),(54,-22,-10,-34)]))
    # Rumpf: Heck, offener Mittelteil, Bug
    D(bogen([(-50,22,3.2),(-41,19.6,6.6),(-31,17,10.2),(-22,15.5,12)],-90,270,'flugo',18,innen='innen',flick=.14,**F))
    mitte=[(-22,15.5,12),(-9,15.5,12),(5,15.5,12)]; D(bogen(mitte,-172,66,'flugo',14,innen='innen',flick=.18,**F))
    D(bogen([(5,15.5,12),(17,15.5,12),(31,15.5,12)],-90,270,'flugo',20,flick=.12,**F),bogen([(31,15.5,12),(38,15,10.9),(43.5,13.8,8.2),(47.5,12.6,4.6),(49.5,12.1,.6)],-90,270,'flugo',20,**F))
    D(bogen([(37.6,15.05,11.1),(41.2,14.35,9.5)],28,152,'glas',8,m=1.012,rahmen=.35,farbe='oliv'))
    for x in(-22,5): D([scheibe((x,0,15.5),(1 if x<0 else -1,0,0),11.7,'innen',16)])
    for x in(-16.5,-11,-5.5,0): D(spant(x,15.5,11.7,-172,68))
    for x in(-16.5,0): D(spant(x,15.5,11.9,66,188,.42,'rost'))
    D(schlauch([(-22,12*math.cos(math.radians(66)),15.5+12*math.sin(math.radians(66))),(-13,5.6,26.),(-6,4.,27.1),(5,12*math.cos(math.radians(66)),26.4)],.35,'rost',4))
    # Lagedeck im offenen Rumpf
    D(kiste((-8.5,1.5,8.6),(26.6,19,.5),'holz',seiten='Zy'),kiste((-8,0,10.8),(8,5,.4),'karte',eigen=1),kiste((-8,0,9.6),(7.4,4.4,2.),'lack',farbe='gruen'))
    for i in range(4): x=-18+i*5.4; D(kiste((x,8.6,11.6),(3.6,2.4,5.6),'motor'),kiste((x,7.3,12.6),(2.6,.12,1.9),'schirm',seiten='y'),kiste((x,5.2,9.9),(1.6,1.6,2.),'lack',farbe='braun'))
    D(leg(fass('blau'),(-19.5,-6,8.8)),leg(kiste((0,0,1.2),(3,2,2.4),'holz'),(1.5,-6.5,8.8),z=12)); B.kette((-21,-4,25),(4,-4,25),6,1.5); B.licht.append((-9,-14,.4,17,(255,200,120)))
    D(tuch((-21.8,4.9,26.6),(-12.5,5.2,26.6),(-13.4,-17,17),(-20.5,-17,16.5),hang=1.6,farben=('orange','creme'),bahn=2.4)); [D(stab((x,-17,0),(x,-17,z),.28,'holz',5)) for x,z in((-13.4,17),(-20.5,16.5))]
    # Hoehere Mittel: Tragflaechen
    D(tragflaeche([(-7,27.2,25,19,3.4),(7,27.2,25,19,3.4),(26,28.2,23.5,15,2.6),(43.5,29.4,21.8,10.5,1.6)],flick=.12,**F))
    D(tragflaeche([(-7,27.2,25,19,3.4),(-15,27.,24.6,17.6,3.1),(-20.5,26.2,24,15,2.6)],kappen=True,**F))
    for a in range(6): D(platte(r.uniform(1.6,3.2),r.uniform(2,4.4),'flug',.12,farbe='alu') and leg(platte(r.uniform(1.6,3.),r.uniform(2,4.4),'flugo',.12,**F),(22-a*2.4,-21.4-r.uniform(0,.8),26+r.uniform(-.6,.6)),z=r.uniform(-20,20),x=r.uniform(50,115)))
    for x in(21.5,16,12): D(stab((x,-19.5,26.6),(x+r.uniform(-.6,.6),-24.-r.uniform(0,2),25.6),.3,'rost'))
    for y,schief in((15.5,()),(30,(1,)),(-14,(0,2))):
        z=26.2 if y>0 else 25.4; D([dreh((12,y,z),(1,0,0),[(0,.6),(4,2.2),(10,2.6),(15,2.4),(16.6,1.5)],'flugo',12,flick=.2,**F)],leg(propeller(6.4,4,schief),(28.8,y,z),x=20*y),rohr((17,y+1.7,z-1.8),(11.5,y+2,z-2.4),.5,'rost',7))
    # abgerissene Tragflaeche als Schraegdach rechts
    D(leg(tragflaeche([(0,0,8,16,2.6),(-13,0,7,13,2),(-24,0,5.6,9.6,1.3)],**F),(14,-22.5,15.5),x=26)); D(kiste((12,-26,5.5),(1.4,1.4,12),'rost'),kiste((18,-26,5.5),(1.4,1.4,12),'rost'))
    for i,(x,y) in enumerate(((6,-28),(10,-31),(19,-29))): D(leg(kiste((0,0,1.7),(3.6,3,3.4),'holz'),(x,y,.3),z=20*i)) if i else D(leg(kiste((0,0,1.7),(3.6,3,3.4),'holz'),(x,y,.3)))
    # Leitwerk
    D(loft([[(x0,-d,z),(x0,d,z),(x1,d,z),(x1,-d,z)] for z,x0,x1,d in((22,-52,-31,1.),(27,-53,-38,.9),(46,-54.5,-46.5,.45))],'flugo',feld=(5,5),**F))
    for v in(-1,1): D(tragflaeche([(v*3,23.4,-40,11,1.6),(v*18,24.4,-44,7.5,.9)],**F))
    for v in(-1,1): D([Stueck([[(-53.2,v*(.86),31),(-54.0,v*(.6),41.5)],[(-41.3,v*(.86),31),(-45.3,v*(.6),41.5)]],'team',('dir',0,v,0),wappen=1,hoehe=8,tinte=(38,32,30))])
    # Spielerfarbe: Rumpfband und Feld auf der heilen Tragflaeche
    D(bogen([(24,15.5,12.3),(30.6,15.5,12.3)],-54,234,'team',16,wappen=0)); D(fleck(27.6,40))
    # Unterbau: Betonkloetze und Reifen
    for x in(-34,-15,8,28): D(kiste((x,0,2.),(5,15,4.6),'beton'),leg(reifenstapel(2,2.2,1.4,r),(x+4,-8.5,0)),leg(reifenstapel(2,2.2,1.4,r),(x-3,8.8,0)))
    # Containerhof unter der linken Tragflaeche
    D(leg(container(24,'blau',text='73'),(6,34,.3),z=2),leg(container(24,'orange','X'),(9,33.4,10.),z=-5),leg(container(20,'gruen'),(-22,33,.3),z=94)); D(kiste((14,34,22.),(3,3,5.6),'rost'),kiste((3,34,22.),(3,3,5.6),'rost'))
    D(leiter((21.5,28.5,.3),(20,29,10),2.,'reling'),leg(auto('pickup','tuerkis'),(-24,33.5,10.),z=80,y=2),leg(generator(),(-38,25,.3),z=100)); D(leiter((-13,12.6,.3),(-9,10.8,19.),2.,'reling'))
    # Treppe und Tor am Bug
    D(kiste((26,14.6,5.4),(8,5,.5),'platte'),*[kiste((26,17.8+i*1.1,4.6-i*.95),(6,1.2,.3),'platte') for i in range(5)],kiste((26,11.9,9.6),(4.4,.6,7.6),'schwarz',seiten='Y'),gelaender([(22,17,5.6),(22,12.4,5.6)],3),gelaender([(30,17,5.6),(30,12.4,5.6)],3)); [D(stab((x,16.4,0),(x,16.4,5.4),.35,'rost')) for x in(22.5,29.5)]
    D(tuch((21,12,15.5),(31,12,15.5),(31.5,21,12.2),(20.5,21,12.2),hang=.9,farben=('rot','creme'),bahn=1.7),stab((20.5,21,0),(20.5,21,12.2),.25,'holz',5),stab((31.5,21,0),(31.5,21,12.2),.25,'holz',5))
    # Wachturm, Radar, Antennen
    D(traeger((43,-35,0),(43,-35,27),6.4,4.6,5,.34),kiste((43,-35,27.3),(9,9,.6),'holz'),gelaender([(39,-39,27.6),(47,-39,27.6),(47,-31,27.6),(39,-31,27.6),(39,-39,27.6)],3),leg(kiste((0,0,0),(10.5,10.5,.3),'well'),(43,-35,37),y=7),*[stab((43+a*4,-35+b*4,27.5),(43+a*4,-35+b*4,37),.25,'holz',5) for a in(-1,1) for b in(-1,1)],leiter((39.6,-35,0),(40.8,-35,27.5),1.8)); B.strahler((47.5,-33,31.5),(.7,.5,-.55),13)
    D(rohr((20,0,27),(20,0,33),.9,'stahl',8),leg(schirm(7),(20,0,37.),z=25,y=-28),kiste((20,0,33.4),(3,3,1.6),'motor')); 
    for x,h in((-27,17),(-29.5,12),(9,13)): D(stab((x,.6,24),(x,.6,24+h+4),.2,'stahl',3),*[stab((x-1.5+j*.3,.6,28+h-j*2.2),(x+1.5-j*.3,.6,28+h-j*2.2),.12,'stahl',3) for j in range(3)])
    # Sperren ringsum
    D(leg(auto('limo','rot',False),(-36,-30,.2),z=35),leg(flach('gelb',3,r),(-38,-31,5.2),z=20),leg(auto('kombi','weiss'),(-12,-36,.2),z=8),leg(flach('blau',2.8,r),(24,-39,.3),z=4),leg(flach('mennige',2.8,r),(25,-39,3.2),z=-6),sackwall([(50,14),(51,24),(46,31)],3.6),leg(halde(9,7,6,11,5,12),(-44,-10,.2)))
    for x,y in((50,-14),(51,-24),(33,38)): D(leg(reifenstapel(3,2.3,1.5,r),(x,y,.3)))
    for a in range(5): D(stachel((52-a*.3,-15-a*2.,1),(1,.1,.5),4.5,.35,'rost'))
    D(leg(fass('rot'),(36,33,.3)),leg(fass('blau'),(39,34,.3)),leg(fass('gelb'),(37.5,36.4,.3)),leg(leg(fass('gruen'),(0,0,-2)),(41,31,1.6),x=90))
    B.feuer(38,17.5,.3); B.feuer(-2,-25,.3); B.feuer(-30,-20,.3); B.kette((43,-31,35),(24,-20,27),8,3); B.kette((-53,0,45),(20,0,32),14,6); B.kette((21,22,14),(8,29,20),5,1.5)
    B.rauch((-38,25,9),(15,30,28),(-10,0,24)); B.brand((-10,-3,10),(18,-14,28)); return B
def JSBPRESS():
    B=Bau(2); r=B.rng; D=B.dazu; D(boden(92,82,5,spur=[(46,2,10,2),(10,2,-14,-6)]),kiste((4,-13,.42),(38,36,.1),'platte',seiten='Z',dichte=.7))
    # Rueckwand und Seiten: gestapelte Wracks, Wuerfel, Container
    for i,y in enumerate((-30,-20.5,-11,-1.5)):
        for j in range(3+(i in(0,2))): D(leg(flach(AUTOF[(i*3+j*2)%10],2.9,r),(-37+r.uniform(-1,1),y+r.uniform(-.4,.4),.2+j*3.05),z=r.uniform(-4,4)+180*(j%2)))
    for x,y,n in((-38,10,4),(-38,17.4,5),(-38,24.8,4),(-38,32.,3),(-30.5,33,2)):
        for j in range(n): D(leg(wuerfel(6.8),(x+r.uniform(-.4,.4),y+r.uniform(-.3,.3),.2+4.9*j),z=r.uniform(-6,6)))
    D(leg(container(24,'gruen',text='40'),(-14,-35.4,.2),z=1),leg(container(24,'rot'),(12,-35,.2),z=-2),leg(auto('van','weiss',False),(-10,-35,9.8),z=5),leg(flach('tuerkis',3,r),(14,-35,9.8),z=-4),leg(flach('gelb',3,r),(14.6,-34.8,12.8),z=6))
    D(leg(bus(30,'gelb'),(14,34.6,.2),z=181),leg(flach('mennige',3,r),(9,34.4,10.2),z=6),leg(auto('limo','blau',False),(23,34.4,10.2),z=-8,y=-3))
    # Presse
    px,py=-14,17
    D(kiste((px,py,2.),(24,20,4),'beton'),kiste((px,py,4.6),(18,13,1.4),'platte',feld=(4,4)),leg(flach('blau',2.4,r),(px,py,5.2),z=2))
    for a in(-1,1):
        for b in(-1,1): D([dreh((px+a*9.6,py+b*7.6,4),(0,0,1),[(0,1.9),(1.2,1.9),(1.4,1.15),(29,1.15),(29.2,1.7),(31.6,1.7),(31.8,.6),(33.4,.5)],'zink' if 0 else 'stahl',10,farbe='zink',ab=.2)])
    D(kiste((px,py,31.4),(25,20,5),'rost',farbe='gelb',ab=.38),kiste((px,py-10.2,31.4),(24,.3,2.4),'warn'),kiste((px+12.7,py,31.4),(.3,19,2.4),'warn'),rohr((px,py,34),(px,py,42),4.2,'lack',14,farbe='rot',feld=(6,3)),rohr((px,py,42),(px,py,43.6),3,'stahl',12),kiste((px,py,34.15),(24,19,.2),'team',seiten='Z',eigen=1))
    for v in(-1,1): D(schlauch([(px+v*3,py-4,40),(px+v*7,py-9,39),(px+v*9,py-12,30),(px+v*9,py-13,12),(px+v*8,py-14,3)],.42,'schwarz',6))
    D(leg(generator(),(px-6,py-17,.3),z=4,m=1.05),leiter((px+13.4,py+6,4),(px+13.4,py+6,34),2.,'reling'))
    st=[kiste((px,py,25.6),(16.6,12.6,3.4),'rost',farbe='stahl',feld=(4,3)),kiste((px,py,23.6),(15,11,.8),'platte'),kiste((px,py-6.4,25.8),(16,.25,1.8),'warn',seiten='y'),kiste((px+8.4,py,25.8),(.25,12,1.8),'warn',seiten='X')]+[rohr((px+a*5,py+b*3.,27),(px+a*5,py+b*3.,44 if 0 else 33),.9,'lack',8,farbe='alu',ab=.05,feld=None) for a in(-1,1) for b in(-1,1)]
    for s in st: D(an(s,'PRESSE'))
    B.knochen['PRESSE']=((px,py,23.2),None); z=[]
    for i in range(60):
        q=i/60; z.append(-14.6*(0 if q<.05 else ((q-.05)/.33)**1.7 if q<.38 else 1 if q<.55 else .5+.5*math.cos(math.pi*(q-.55)/.43) if q<.98 else 0))
    z[-1]=z[0]=0.; B.anim['A']=(60,{'PRESSE':[('Z',z)]})
    # Foerderband vom Haufen zur Presse
    D(brett((-1,-2,3.2),(-3.2,12,8.4),5,.5,'reifen'),*[brett((-1+v*2.8,-2.1,3.2),(-3.2+v*2.8,11.9,8.5),.4,1.3,'reling') for v in(-1,1)],stab((-3.4,1.5,0),(-3.4,1.5,4.4),.35,'rost'),stab((1.6,1.5,0),(1.6,1.5,4.4),.35,'rost'),stab((-4.6,8.6,0),(-4.6,8.6,7),.35,'rost'),stab((.4,8.6,0),(.4,8.6,7),.35,'rost'))
    # Greiferkran hinten rechts
    kx,ky=-27,-24; D(leg(wanne('gelb',17),(kx,ky+1,.2),z=80,m=.8) if 0 else kiste((kx,ky,1.6),(9,9,3),'beton'),rohr((kx,ky,3),(kx,ky,8),2.2,'stahl',10),kiste((kx-1,ky-1,10.6),(8,6,5.4),'lack',farbe='gelb'),kiste((kx+2.6,ky+1.2,11.),(3,3.4,4.2),'glas',farbe='gelb'),traeger((kx+2,ky,11),(kx+11,ky+4,34),2.6,1.8,7,.26,'gelb','lack'),traeger((kx+11,ky+4,34),(kx+23,ky+8.5,31),1.8,1.2,4,.2,'gelb','lack'))
    gx,gy=kx+22.6,ky+8.3; D(seil((gx,gy,31),(gx,gy,23.4),0,.2),kiste((gx,gy,23),(2,2,1.4),'stahl'))
    for i in range(5): a=i*1.257; D(schlauch([(gx+.8*math.cos(a),gy+.8*math.sin(a),22.6),(gx+3.2*math.cos(a),gy+3.2*math.sin(a),21.),(gx+3.4*math.cos(a),gy+3.4*math.sin(a),18.8),(gx+1.5*math.cos(a),gy+1.5*math.sin(a),16.8)],.42,'rost',4))
    # Einfahrt: Torpfosten aus Autostapeln, Querbalken aus Bruecken-Traeger
    for y in(-15.5,20.5):
        for j in range(4): D(leg(flach(AUTOF[int(j*3+y)%10],3.,r),(39,y,.2+j*3.1),z=r.uniform(-5,5)+180*(j%2),m=(.62,1,1)))
        D(stachel((39,y+2,12.6),(.3,.1,1),4,.4,'rost'),stachel((41,y-1,12.6),(.5,-.1,1),3.4,.4,'rost'),stab((39,y,12),(39,y,22.4),.6,'rost'))
    D(traeger((39,-16,22),(39,21,22),2.6,n=9,r=.28,farbe='mennige',stil='lack')); 
    for v in(-1,1): D(blatt([[(39+v*1.7,-8,19.4),(39+v*1.7,-8,25.6)],[(39+v*1.7,13,19.4),(39+v*1.7,13,25.6)]],'team',.2,wappen=1,hoehe=5.6,tinte=(38,32,30)))
    D(leg(halde(7,6,5,17,3,10),(29,26,.2)),leg(reifenstapel(4,2.3,1.5,r),(35,-27,.2)),leg(reifenstapel(3,2.3,1.5,r),(31,-29.6,.2)),leg(rad(4.6,2.6,16),(27,-28.,2.6),z=20,x=72)); B.feuer(33,-20,.3); B.feuer(25,20,.3); B.strahler((39,-14,24.5),(-.8,.1,-.6),15); B.strahler((39,18,24.5),(-.8,-.1,-.6),15); B.kette((39,20,21),(-2,24,32),9,3); B.kette((-26,-26,13),(-26,8,31),7,2)
    # vier Fuellstaende an derselben Stelle
    for i,(rx,ry,h,n,k,se) in enumerate(((8,7.4,3.6,3,8,31),(11.6,10.6,7,6,12,32),(14.6,13.4,10.6,9,14,33),(17.4,15.6,14.6,13,16,34))): kn=f'HAUFEN0{i+1}'; D(an(leg(halde(rx,ry,h,se,n,k),(5,-14,.35)),kn)); B.knochen[kn]=((5,-14,0),None)
    B.rauch((-17.3,.1,9.9),(px,py,42),(-37,-20,12)); B.brand((-37,-11,9.5),(px+3,py,34.5)); B.fest=[(px,py,15)]; return B
def JSBNACH():
    B=Bau(3); r=B.rng; D=B.dazu; D(boden(82,72,7,spur=[(41,0,6,0),(40,-6,12,-4)]),kiste((22,0,.42),(28,26,.1),'platte',seiten='Z',dichte=.7),kiste((-16,0,.5),(40,60,.3),'holz',seiten='XyYZ',dichte=.6))
    # gekenterter Schiffsrumpf, Kiel oben, quer zur Einfahrt
    Q=[]
    for y,w,h in((-33,15.5,.82),(-31,16.5,.9),(-16,18.5,1.),(2,18.5,1.),(17,15.5,1.02),(27,9.5,1.04),(33.5,3.,1.08),(35,.5,1.1)): Q.append([(-16+a*w,y+(1-b)*max(0,y-24)*.35,13+b*14.5*h) for a,b in((-1,0),(-1.03,.25),(-.93,.58),(-.62,.82),(-.12,.98),(.12,.98),(.62,.82),(.93,.58),(1.03,.25),(1,0))])
    P=[Stueck(Q,'schiff',('dir',0,0,1),farbe='mennige',zwei=(19.5,'marine'),flick=.10,glatt=True,eigen=1)]; D(P,[Stueck(A_(Q)*(1,1,1)-(0,0,.5),'innen',('dir',0,0,-1))],polygon(Q[0],(0,-1,0),'schiff',farbe='mennige',zwei=(19.5,'marine')))
    D(schlauch([(-16+0*q[0][0],q[4][1],q[4][2]+.5) for q in Q],.75,'rost',4),schlauch([(q[0][0],q[0][1],13) for q in Q],.55,'rost',4),schlauch([(q[-1][0],q[-1][1],13) for q in Q],.55,'rost',4))
    for v in(-1,1): D(leg(propeller(4.6,4,(1,) if v>0 else ()),(-16+v*7.5,-35.4,18.6),z=-90),rohr((-16+v*7.5,-35.2,18.6),(-16+v*7.5,-24,21.5),.5,'stahl',7))
    D(kiste((-16,-34.6,27),(.8,5,7.5),'schiff',farbe='mennige'))
    # Spielerfarbe: Bordwandstreifen und Kielflagge
    for v in(-1,1): D([Stueck([[(-16+v*(18.5*1.035),-15,14.2),(-16+v*(18.5*1.02),-15,18.4)],[(-16+v*(18.5*1.035),3,14.2),(-16+v*(18.5*1.02),3,18.4)]],'team',('dir',v,0,.1),wappen=1,hoehe=3.8,tinte=(38,32,30))])
    D([Stueck([[(-13.8,-10,27.75),(-4.6,-10,25.35)],[(-13.8,2,27.75),(-4.6,2,25.35)]],'team',('dir',.2,0,1),eigen=1,wappen=1,hoehe=8,tinte=(38,32,30))])
    for y,s_ in((-22,1.02),(-17.5,1.03),(9,1.03),(13.5,1.)):          # Bullaugen und Ankerkette
        for v in(-1,1): D([dreh((-16+v*18.4*s_,y,16),(v,0,.12),[(0,1.25),(.5,1.2),(.5,.85)],'zink' if 0 else 'stahl',10,farbe='gelb'),scheibe((-16+v*(18.4*s_+.3),y,16),(v,0,.12),.9,'glas',10)])
    D(schlauch([(-3.2,22,17.5),(-1.6,22.5,14),(-1.2,22.6,8.6)],.3,'rost',4),stab((-1.2,22.6,8.8),(-1.2,22.6,2.6),.45,'rost',6),stab((-1.2,20.6,8),(-1.2,24.6,8),.3,'rost',6),schlauch([(-1.2,19.2,5),(-1.2,20.6,3.2),(-1.2,22.6,2.4),(-1.2,24.6,3.2),(-1.2,26,5)],.5,'rost',5))
    for x,y in((-9,-31),(-4,-31.5),(6,24),(8,21)): D(leg(kiste((0,0,1.5),(3.2,3,3),'holz',brett=.8),(x,y,.5),z=r.uniform(-20,20)),leg(kiste((0,0,.9),(2,2,1.8),'lack',farbe='oliv'),(x+.3,y,3.5),z=r.uniform(-30,30)))
    # Loch im Rumpf mit Flickblech, Schornstein-Ofenrohr, Ausguck
    D(leg(platte(9,7,'well',.2),(-27.2,8,22.9),z=90,x=-57),leg(platte(6,6,'lack',.2,farbe='gelb',ab=.4),(-4.9,-20,22.6),z=90,x=57),rohr((-24,-14,24),(-24,-14,33),.8,'rost',8),[dreh((-24,-14,33),(0,0,1),[(0,1.4),(1.4,.1)],'rost',8)])
    D(rohr((-16,20,26),(-16,20,31),1.,'stahl',8),kiste((-16,20,31),(6,6,.4),'holz'),gelaender([(-19,17,31.2),(-13,17,31.2),(-13,23,31.2),(-19,23,31.2),(-19,17,31.2)],2.6),leiter((-8.6,20,16),(-13,20,31),1.6)); B.strahler((-12.6,20,33.8),(.8,-.3,-.55),14)
    # Stuetzen und Rueckwand
    for y in(-30,-15,0,14): D(traeger((1.4 if y<10 else -1.2,y,0),(1.4 if y<10 else -1.2,y,13.4),1.8,n=4,r=.26,farbe='mennige',stil='lack'))
    D(leg(container(24,'rot',text='19'),(-31,-18,.4),z=90),leg(container(24,'blau'),(-31.4,8,.4),z=91),leg(container(20,'gelb',text='5'),(-13,-27,.4),z=0) if 0 else leg(container(20,'gelb'),(-13,-27.4,.4)),kiste((-24,26,6),(18,.5,12),'well',seiten='yY'),kiste((-32,22.4,6),(.5,8,12),'well',seiten='xX'))
    for i in range(16): a=r.uniform(2.6,4.4); x,y=-20+(i%4)*5.2+r.uniform(-.4,.4),-14+(i//4)*7.6+r.uniform(-.6,.6); D(leg(kiste((0,0,a*.4),(a,a*.9,a*.8),'holz',brett=.8),(x,y,.6),z=r.uniform(-8,8))); D(leg(kiste((0,0,1.1),(2.8,2.6,2.2),'lack',farbe=('oliv','gruen','grau')[i%3]),(x,y,.6+a*.8),z=r.uniform(-20,20))) if i%3==0 else None
    # Tanks, Kabeltrommel, Paletten an den Seiten, vorn bleibt frei
    D(leg([dreh((-9,0,0),(1,0,0),[(0,.2),(.5,2.6),(1.6,3.8),(16.4,3.8),(17.5,2.6),(18,.2)],'lack',16,farbe='weiss',feld=(5,4),band=((.42,.5,'rot'),),eigen=1)],(18,26,5.4)),*[kiste((18+a*5.4,26,1.6),(1.4,6.4,3.2),'beton') for a in(-1,1)],leiter((27.4,26,0),(27.4,26,9.4),1.8,'reling'),rohr((18,26,9),(18,26,10.4),.9,'stahl',8))
    for x,y,f in((32,-27,'rot'),(35,-24.6,'blau'),(35.4,-28.4,'gruen'),(31,-30.6,'gelb')): D(leg(fass(f),(x,y,.4)))
    for v in(-1.9,1.9): D(rohr((20,-28+v-.3,3.4),(20,-28+v+.3,3.4),3.4,'holz',14)); 
    D(rohr((20,-29.8,3.4),(20,-26.2,3.4),2.2,'seil',12),leg(kiste((0,0,.35),(7,6,.7),'holz'),(9,-29,.4),z=8),leg(kiste((0,0,2.4),(5.6,5,3.6),'sack',eigen=0),(9,-29,.4),z=8),leg(auto('pickup','orange'),(30,17.6,.3) if 0 else (12,18.4,.3),z=182)); D(leg(reifenstapel(3,2.2,1.4,r),(33,30,.3)),leg(reifenstapel(2,2.2,1.4,r),(37,27,.3)))
    D(tuch((3,-24,13.6),(3,-10,13.6),(13,-11,10.6),(13,-23,10.6),hang=1.4,farben=('blau','creme','blau','gelb'),bahn=2.8),stab((13,-11,0),(13,-11,10.6),.28,'holz',5),stab((13,-23,0),(13,-23,10.6),.28,'holz',5),leg(generator(),(-33,30,.3) if 0 else (-36,30,.3),z=88))
    for y in(-16,16): D(stab((37,y*1.05,0),(37,y*1.05,12),.4,'rost',6),kiste((37,y*1.05,12.4),(1.6,1.6,1.2),'warn'))
    B.kette((37,-16.8,12),(3,-9,13.6),7,2,True); B.kette((37,16.8,12),(3,14,13.4),7,2,True); B.kette((2,-28,12.6),(2,14,12.6),9,1.2); B.feuer(36,21,.3); B.feuer(24,-20.5,.3); B.licht.append((-6,-4,.7,20,(255,190,110)))
    B.rauch((-24,-14,34),(-36,32.7,9),(-12,4,27)); B.brand((-14,-8,28),(-13,-27,10.4)); return B
