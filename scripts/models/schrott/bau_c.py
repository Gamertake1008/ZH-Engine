"""Schiffsflak, Panzerturm-Bunker, Schrottwall, Riesenschleuder und die Wurfstuecke des Schrottregens"""
from bau_schrott import *
def igel(m=1.): return leg([q for d in((1,1,1),(1,-1,1),(-1,.2,1)) for q in brett(-A_(d)*2.6,A_(d)*2.6,.7,.7,'rost')],(0,0,2.5),m=m)
def JSBFLAK():
    B=Bau(7); r=B.rng; D=B.dazu; D(boden(33,33,23,n=12)); M=dict(farbe='marine')
    # Sockel: Panzerring eines Schiffs auf Beton, von Reifen und Saecken eingefasst
    D([dreh((0,0,0),(0,0,1),[(0,12),(1.8,11.6),(1.8,9.4)],'beton',8,glatt=False,eigen=1)],[dreh((0,0,1.6),(0,0,1),[(0,8.8),(4.2,8.3),(8.6,8.3)],'schiff',16,zwei=(4,'mennige'),feld=(4.2,3.4),eigen=1,**M),dreh((0,0,9.6),(0,0,1),[(0,8.3),(0,10.4),(.6,10.4),(.6,0.1)],'platte',16,feld=(4,4),eigen=1)])
    for i in range(16):
        a=i*math.pi/8; D(kiste((8.8*math.cos(a),8.8*math.sin(a),5.6),(.9,.5,7.4),'stahl',z=math.degrees(a)))
    L=[(9.9*math.cos(q),9.9*math.sin(q),10.2) for q in np.radians(np.linspace(-150,150,13))]; D(gelaender(L,2.5,'reling'),leiter((-12.4,0,.3),(-10.2,0,10.4),2.2,'reling'))
    D(kiste((8.35,0,5.8),(.3,5.6,4.4),'team',seiten='XyYZ',wappen=1,hoehe=4,tinte=(38,32,30)),*[kiste((0,v*8.45,5.8),(5.6,.3,4.4),'team',seiten='yY',wappen=1,hoehe=4,tinte=(38,32,30)) for v in(-1,1)],kiste((-8.4,0,4.4),(.4,3.,5.),'rost',farbe='rot'))
    for i in range(9):
        a=math.radians(20+i*40); 
        if i!=4: D(leg(reifenstapel(1+(i*7)%3,1.9,1.2,r),(13*math.cos(a),13*math.sin(a),.2)))
    D(leg(kiste((0,0,.8),(3.4,1.8,1.6),'lack',farbe='oliv')+kiste((0,0,2.3),(3.2,1.7,1.2),'lack',farbe='gruen'),(-12,-7.6,.3),z=40),leg(fass('rot',1.1,3.2),(-12.6,6.6,.3)))
    # Lafette
    T=[dreh((0,0,10.2),(0,0,1),[(0,6.8),(.9,6.6),(.9,3.),(2.2,2.8),(2.2,.1)],'schiff',16,feld=(4,3),**M)]
    for v in(-1,1): T+=prisma([(-3,11,15),(-.6,11,19.2),(1.8,11,19.2),(3.6,11,14)],v*4.3-.45,v*4.3+.45,'schiff',feld=None,**M)+kiste((-3.6,v*2.6,13.4),(2,2,.5),'lack',farbe='rot')+kiste((-4.7,v*2.6,14.9),(.4,2,2.8),'lack',farbe='rot')+[q for q in leg(rad(1.3,.3,10),(-1.6,v*5.1,15.4))]+kiste((-.8,v*6.,14.2),(3.6,1.8,2.6),'lack',farbe='oliv')
    P=A_([[(3.4,-6.8,11),(5.2,-6.4,15.2),(4.2,-5.8,19.8)],[(4.4,-1.1,11),(6.2,-1.1,15.2),(5.,-1.1,19.8)]]); 
    for v in(-1,1): T+=blatt(P[:]*(1,v,1),'schiff',.35,feld=(3.4,3),**M)
    T+=kiste((4.6,0,12.4),(.5,2.4,2.8),'schiff',feld=None,**M)+leg(kiste((0,0,0),(.35,9.6,2.6),'team',wappen=1,hoehe=2.5,tinte=(38,32,30)),(4.7,0,20.4),y=-14)+stab((4.8,-3,18),(5.,-3,21),.2,'stahl')+stab((4.8,3,18),(5.,3,21),.2,'stahl')
    D(an(T,'TURRET')); B.knochen['TURRET']=((0,0,10.2),None); B.knochen['TURRETEL']=((.4,0,17.4),'TURRET')
    E=rohr((.4,-4.6,17.4),(.4,4.6,17.4),.75,'stahl',10)+kiste((-1.4,0,17.4),(6.4,6.2,2.2),'schiff',feld=None,**M)
    for v in(-1,1): E+=kiste((-2.4,v*2.1,19.4),(2.8,1.5,2.4),'lack',farbe='gelb')+[q for i in range(4) for q in rohr((-3.4+i*.7,v*2.1-.5,20.8),(-3.4+i*.7,v*2.1+.5,20.8),.25,'lack',6,farbe='gelb',feld=None)]+rohr((-6,v*2.1,17.4),(-4.6,v*2.1,17.4),.7,'stahl',8)
    E+=stab((.6,0,18.4),(.6,0,21.4),.16,'stahl',4)+[dreh((.6,0,21.8),(1,0,0),[(0,.9),(.2,.9),(.2,.7)],'stahl',10)]
    D(an(E,'TURRETEL')); B.knochen['BARREL']=((2,0,17.4),'TURRETEL'); R=[]
    for v in(-1,1): R+=[dreh((1.6,v*2.1,17.4),(1,0,0),[(0,.95),(3.6,.92),(3.8,.72),(8.4,.66),(8.5,.42),(14.8,.38),(14.9,.5),(17.4,.95)],'lack',10,farbe='stahl',ab=.25,feld=None),scheibe((18.9,v*2.1,17.4),(1,0,0),.92,'rohrmund',10)]+[dreh((5.5+i*.8,v*2.1,17.4),(1,0,0),[(0,.6),(0,.86),(.3,.86),(.3,.6)],'stahl',8) for i in range(5)]
    D(an(R,'BARREL')); 
    for i,v in((1,1),(2,-1)): B.knochen[f'MUZZLE0{i}']=((19,v*2.1,17.4),'BARREL')
    B.feuer(-11.6,-1.6,.2) if 0 else None; B.kette((-9.9,-3,12.6),(-3,9.4,12.6),5,1.) if 0 else None; B.licht.append((-12.6,6.6,.3,9,(255,150,70))); B.birnen.append((0,8.8,8.2,4,(255,190,110)))
    B.rauch((-3,-3,10.4),(6,6,10.4),(0,-9,6)); B.brand((-5,5,10.4),(7,-5,10.4)); B.fest=[(0,0,12)]; return B
def JSBPANZ():
    B=Bau(8); r=B.rng; D=B.dazu; D(boden(33,33,29,n=12))
    # Erdwall mit Grube
    a=np.linspace(0,2*math.pi,29); P=[]
    f=lambda v:math.copysign(abs(v)**.55,v)
    for rx,ry,z in((16.2,15.4,.1),(15.2,13.6,3.),(14.2,11.9,5.1),(13.2,10.2,5.4),(12.7,9.2,4.2)): P.append([(rx*f(math.cos(w))*(1+.03*math.sin(5*w+1)),ry*f(math.sin(w))*(1+.03*math.sin(4*w)),z*(1+.10*math.sin(7*w+2)*(z>1))) for w in a])
    D([Stueck(P,'erde',('dir',0,0,1),eigen=1,dichte=.6)],leg(leg(wanne('sand',25,False) if 0 else wanne('sand',25)),(-1.5,0,.9),y=-5) if 0 else leg(wanne('sand',25),(-.5,0,-1.3),y=-3))
    # Betonreste, Saecke, Panzersperren
    for w,l in((38,8),(-40,7.4),(150,7),(-146,7.6)): x,y=13*math.cos(math.radians(w)),13*math.sin(math.radians(w)); D(leg(kiste((0,0,2.7),(2.6,l,5.4),'beton',eigen=1)+[q for i in range(4) for q in stab((0,-l*.35+i*l*.23,5.2),(r.uniform(-.8,.8),-l*.35+i*l*.23+r.uniform(-.6,.6),7.4+r.uniform(-.6,.8)),.13,'rost',3)],(x,y,-.2),z=w,y=r.uniform(-9,9),x=r.uniform(-6,6)))
    D(sackwall([(13.4,-6),(14.8,0),(13.4,6)],5.6,2.4),leg(kiste((0,0,.5),(8,5,.9),'beton'),(-13.6,0,4.4),z=88,x=-12),leg(igel(.95),(15.2,-9.5,0),z=20),leg(igel(.95),(15,9.8,0),z=70),leg(leg(platte(6,4.6,'lack',.3,farbe='rot',ab=.4)),(-8,-14.2,3.),z=2,x=24),leg(platte(6.4,4.8,'cont',.3,farbe='blau'),(8.6,14.2,3.),z=-3,x=-24),leg(fass('gelb',1.1,3.4),(-14,-3,.2)),leg(leg(auto('limo','tuerkis',False,.6),m=.7),(-13.6,4.6,1.4),z=86,y=0,x=0) if 0 else leg(reifenstapel(2,1.9,1.2,r),(-14.4,2.6,.2)))
    for v in(-1,1): D(sackwall([(-9,v*11.4),(8,v*11.6)],7.,2.)); D(kiste((0,v*12.75,5.6),(8,.3,3.6),'team',wappen=1,hoehe=3.4,tinte=(38,32,30),x=-14*v))
    D(an(leg(panzerturm('sand',nr='13'),(-.5,0,6.9))+leg(kiste((0,0,0),(4,4,.2),'team',seiten='Z',wappen=1,hoehe=3.6,tinte=(38,32,30)),(1.4,0,11.35),y=9)+kiste((-7,0,10.6),(2.6,5.4,1.4),'sack')+leg(leg(fass('rot',.9,3.2),(0,0,-1.6)),(-8.8,0,8.6),x=90)+kiste((.2,1.9,12.),(1.6,.3,.6),'stahl')+rohr((-.8,1.9,12.2),(4.4,1.9,12.4),.2,'stahl',6),'TURRET')); B.knochen['TURRET']=((-.5,0,6.9),None)
    B.knochen['TURRETEL']=((5.2,0,8.9),'TURRET'); D(an([dreh((5.6,0,8.9),(1,0,0),[(0,1.7),(1.2,1.5),(1.8,1.)],'panzer',12,feld=None,farbe='sand')],'TURRETEL')); B.knochen['BARREL']=((5.4,0,8.9),'TURRETEL'); D(an(leg(kanone(15.6,.62,'sand'),(5.4,0,8.9)),'BARREL')); B.knochen['MUZZLE']=((21.1,0,8.9),'BARREL')
    B.licht.append((-13,-3,.3,9,(255,150,70))); B.rauch((-9,0,7.6),(3,8,6.4),(-3,-9,6)); B.brand((-8,3,7),(4,-7,6.6)); B.fest=[(0,0,10)]; return B
def JSBWALL():
    """20 lang, Kern und Kanten laufen bis genau +-10 durch und sehen an beiden Enden gleich aus"""
    B=Bau(9); r=B.rng; D=B.dazu
    D(kiste((0,0,.7),(6,20,1.4),'beton',seiten='xXyYZ',eigen=1),kiste((0,0,5.8),(2.2,20,9.4),'rost',farbe='stahl',feld=(5,3.2),seiten='yYZ'))
    F=[('cont',dict(farbe='blau')),('lack',dict(farbe='gelb',ab=.4)),('well',dict(farbe='zink')),('schiff',dict(farbe='marine')),('cont',dict(farbe='rot')),('flugo',dict(farbe='oliv')),('lack',dict(farbe='tuerkis',ab=.4)),('well',dict(farbe='creme',ab=.5))]
    for v in(-1,1):
        for i in range(4):
            st,k=F[(i+(v>0)*4)%8]; a=-10+5*i; D([Stueck([[(v*1.5,a,1.2),(v*1.2,a,10.4+(i%2)*.5)],[(v*1.5,a+5,1.2),(v*1.2,a+5,10.4+(i%2)*.5)]],st,('dir',v,0,.05),eigen=1,**k)]); st,k=F[(i*3+2+(v>0))%8]; D(leg(platte(r.uniform(3.2,4.2),r.uniform(2.6,3.6),st,.25,**k),(v*1.75,a+2.5,3.2+(i*2.7)%5),z=90,x=r.uniform(-9,9)*v,y=0))
        D(*[kiste((v*1.9,w_*9.79,5.6),(.7,.42,10.4),'stahl') for w_ in(-1,1)])
        for y in(-5,0,5): D(kiste((v*1.9,y,5.6),(.7,.8,10.4),'stahl'),brett((v*2.8,y,1.2),(v*1.9,y,7.4),.45,.45,'rost'))
        for z in(2.2,9.8): D(kiste((v*1.65,0,z),(.5,20,.55),'rost'))
        D(leg(leg(flach('orange' if v>0 else 'weiss',2.4,r),m=(.46,.34,.80)),(v*2.4,-5.9*v,1.2),z=90,x=0)); D(leg(rad(1.6,1.1,10),(v*2.5,2.4*v,2.9),z=90),leg(rad(1.6,1.1,10),(v*2.5,6.6*v,2.9),z=90))
        D(leg(platte(3.4,3.4,'team',.3,wappen=1,hoehe=3.,tinte=(38,32,30)),(v*2.2,2.4*v,7.),z=90))
        for i in range(4): D(stachel((v*1.4,-7.5+i*5,8.6),(v,r.uniform(-.2,.2),.55),2.6,.3,'rost'))
    D(kiste((0,0,10.8),(1.7,20,.6),'stahl'),*[stachel((0,-8.75+i*2.5,11),(r.uniform(-.2,.2),r.uniform(-.25,.25),1),1.5+.5*(i%2),.35,'rost') for i in range(8)])
    for y in(-10,0,10): D(schlauch([(math.cos(q)*.55,max(-9.98,min(9.98,y+(q/6.28-1.)*5)),11.7+math.sin(q)*.5) for q in np.linspace(0,12.56,22)],.07,'stahl',3)) if y==0 else D(schlauch([(math.cos(q)*.55,-9.99*(y<0)+ (5.0 if y>0 else 0)+q/6.28*5*.998,11.7+math.sin(q)*.5) for q in np.linspace(0,6.28,12)],.07,'stahl',3))
    B.brand((0,-3,8),(0,5,8)); B.rauch((0,0,10),(0,-6,6),(0,6,6)); B.boden=False; B.fest=[(-10,0,2),(10,0,2)]; B.starr=1
    # Das Spiel legt Mauerstuecke mit x entlang der gezogenen Linie aus: alles um 90 Grad gedreht
    B.S=leg(B.S,z=90); B.knochen={k:((-p[1],p[0],p[2]),e) for k,(p,e) in B.knochen.items()}; return B
PIV=(0,0,52.); LANG,KURZ=64.,22.; TIEF=math.asin(45/64.); SPANN=180+math.degrees(TIEF)-70      # Winkel von der Ruhelage (70 Grad, nach vorn geneigt) bis gespannt
def drehe(S,g): return leg(leg(S,-A_(PIV)),PIV and (0,0,0),y=-g)
def JSBSCHL():
    B=Bau(10); r=B.rng; D=B.dazu; D(boden(114,112,31,rund=.6,n=18,spur=[(-20,52,-48,16),(54,-30,12,-34)]))
    # Grundrahmen aus Brueckentraegern auf Beton
    for v in(-1,1): D(traeger((-38,v*21,3.2),(38,v*21,3.2),4.4,n=12,r=.42,farbe='mennige',stil='lack'),*[kiste((x,v*21,1.),(7,8,2.2),'beton') for x in(-34,-12,12,34)])
    for x in(-37,37): D(traeger((x,-21,3.2),(x,21,3.2),4.,n=8,r=.4,farbe='mennige',stil='lack'))
    # zwei Boecke aus Kranmasten
    for v in(-1,1):
        o=(0,v*14.5,52); 
        for x in(-29,29): D(traeger((x,v*21,4),(o[0]+math.copysign(1.4,x),o[1],o[2]-1),5.2,2.8,10,.42,('gelb','orange')[v>0],'lack'),kiste((x,v*21,3.6),(8,8,3),'rost',farbe='stahl'))
        D(traeger((-19,v*19,18.6),(19,v*19,18.6),2.6,n=8,r=.28),traeger((-10.4,v*17,35),(10.4,v*17,35),2.2,n=4,r=.26),kiste((0,v*14.5,52),(7,4,7.4),'rost',farbe='gelb',feld=(3,3),ab=.4),rohr((0,v*12.2,52),(0,v*18.4,52),2.7,'stahl',14)); 
        D([dreh((0,v*16.6,52),(0,v,0),[(0,4.2),(.8,4.2),(.8,3.)],'warn',16)],leiter((-27.8+0,v*24.2,4),(-1.6,v*17.2,51),1.8,'reling'),kiste((0,v*17.4,47.8),(12,3,.4),'platte'),gelaender([(-6,v*18.8,48),(6,v*18.8,48)],2.8))
    for x in(-24,24): D(traeger((x,-18.6 if 0 else -20,11),(x,20,11),2.2,n=7,r=.26))
    D(*[seil((x,v*21,5),(-x*.62,v*17.6,35),0,.16) for x in(-29,29) for v in(-1,1)])
    # Wurfarm: gespannt gebaut (Korb hinten unten), dann in die Ruhelage gedreht
    c_,s_=math.cos(TIEF),math.sin(TIEF); u=A_((-c_,0,-s_)); P=A_(PIV); q=lambda t,y=0,h=0:P+u*t+A_((0,y,0))+A_((-s_,0,c_))*h; A=[]
    A+=traeger(q(-KURZ),q(30),6.4,5.6,9,.46,'gelb','lack')+traeger(q(29),q(LANG-3),5.4,3.,8,.40,'mennige','lack')+rohr(q(0,-12),q(0,12),2.3,'stahl',14)+rohr(q(-KURZ+1,-8),q(-KURZ+1,8),1.3,'stahl',10)
    for t in(0,-14,14,29): A+=leg(kiste((0,0,0),(3.6,7.6,7.2),'rost',farbe=('stahl','gelb','stahl','orange')[int(t)%4],feld=(3,3),ab=.5),q(t),y=-math.degrees(math.atan2(u[2],u[0])))
    for v in(-1,1): A+=[*[Stueck([[q(-8,v*3.3,-1.7),q(-8,v*3.3,1.9)],[q(10,v*3.3,-1.7),q(10,v*3.3,1.9)]],'team',('dir',0,v,0),wappen=1,hoehe=3.4,tinte=(38,32,30))]]+seil(q(-10,v*3.4,3),q(LANG-6,v*1.4,1.5),0,.2)
    A+=[Stueck([[q(-9,-2.8,3.35),q(-9,2.8,3.35)],[q(11,-2.8,3.1),q(11,2.8,3.1)]],'team',('dir',*A_((-s_,0,c_))),wappen=0),Stueck([[q(-9,-2.8,-3.35),q(-9,2.8,-3.35)],[q(11,-2.8,-3.1),q(11,2.8,-3.1)]],'team',('dir',*A_((s_,0,-c_))),wappen=0)]
    K=q(LANG); K=A_((K[0],0,K[2]-1.6)); f=dict(farbe='orange',ab=.42,feld=(4,3)); A+=leg(kiste((0,0,-1.8),(15,13,.6),'rost',**f)+[z for v in(-1,1) for z in kiste((0,v*6.3,.6),(15,.6,4.8),'rost',**f)]+[z for v in(-1,1) for z in kiste((v*7.3,0,.6 if v<0 else -.2),(.6,12.4,4.8 if v<0 else 3.2),'rost',**f)]+[z for i in range(5) for z in stachel((-7.4,-5+i*2.5,2.6),(-.5,0,1),2.6,.4)]+[z for v in(-1,1) for z in kiste((0,v*6.75,1.2),(14,.3,1.4),'warn')],K)
    B.knochen['ARM']=(PIV,None); B.knochen['LADUNG01']=(None,'ARM'); B.knochen['GEWICHT']=(None,'ARM')
    dr=lambda S,p=None:leg(leg(S,-P),P,y=SPANN) if S else S; D(an(dr(A),'ARM')); ro=dm(0,SPANN,0)
    L=leg(auto('limo','rot',False,.8),(0,0,-1.4),z=8,m=.78)+leg(flach('blau',2.6,r),(0,.6,3.4),z=80,m=.72)+leg(wuerfel(4.6),(-3.4,-2.6,3.2),z=20)+leg(rad(2,1.4,12),(3.6,3.4,3.4),x=70)+[z for v in(-1,1) for z in schlauch([(v*2.4,-5.4,-.8),(v*2.4,-4.6,4.4),(v*2.4,0,6.6),(v*2.4,4.6,4.4),(v*2.4,5.4,-.8)],.22,'stahl',4)]
    B.knochen['LADUNG01']=(tuple(P+ro@(K-P)),'ARM'); D(an(dr(leg(L,K)),'LADUNG01'))
    e=P+ro@(q(-KURZ+1)-P); B.knochen['GEWICHT']=(tuple(e),'ARM'); G=[z for v in(-1,1) for z in brett((0,v*7.4,1),(0,v*7.4,-8),1.6,1.,'rost')]+kiste((0,0,-13.4),(11,19,11),'schiff',farbe='marine',zwei=(-99,'mennige'),feld=(4,3.6),eigen=1)+kiste((0,0,-7.7),(12,20,.9),'warn')+kiste((0,0,-19),(12,20,.9),'warn')+[z for v in(-1,1) for z in kiste((v*5.7,0,-13.4),(.3,9,8.6),'team',seiten='xX'[(v+1)//2],wappen=1,hoehe=8,tinte=(38,32,30))]+leg(leg(halde(4.6,8,3,51,3,8),(0,0,0)),(0,0,-7.4))
    D(an(leg(G,e),'GEWICHT'))
    qy=lambda g:(0.,-math.sin(math.radians(g)/2),0.,math.cos(math.radians(g)/2)); lad=[SPANN*(.5-.5*math.cos(math.pi*i/89)) for i in range(90)]; wurf=[]
    for i in range(40):
        t=i/39; wurf.append(SPANN*(1-(t/.5)**2.1)-14*0 if t<.5 else -17*math.sin((t-.5)/.5*math.pi*2)*math.exp(-3.2*(t-.5)/.5)*(1-((t-.5)/.5)**6))
    wurf[0]=SPANN; wurf[-1]=0.; pend=lambda W:[qy(-g-.05*(W[min(i+1,len(W)-1)]-W[max(i-1,0)])*2) for i,g in enumerate(W)]
    B.anim['LAD']=(90,{'ARM':[('Q',[qy(g) for g in lad])],'GEWICHT':[('Q',pend(lad))]}); B.anim['WURF']=(40,{'ARM':[('Q',[qy(g) for g in wurf])],'GEWICHT':[('Q',pend(wurf))]}); B.stellung=wurf
    # Winde hinten, Ladebuehne, Munition
    D(kiste((-29,0,1.6),(10,24,2.6),'beton'),rohr((-29,-9,6.6),(-29,9,6.6),3.4,'seil',14),*[rohr((-29,v*9,6.6),(-29,v*10,6.6),5,'rost',16) for v in(-1,1)],kiste((-29,-14.4,5.4),(6,6,6),'motor'),rohr((-29,-15.4,8),(-29,-15.4,16),.6,'rost',8),kiste((-29,13.6,5),(5,4.4,5),'gitter'))
    D(kiste((-45,0,.7),(20,20,.6),'platte',feld=(5,5),eigen=1),*[kiste((-45,v*10.4,1.6),(20,.8,1.4),'warn') for v in(-1,1)])
    D(leg(halde(15,12,11,61,14,20),(-36,39,.2)),leg(halde(9,8,6,62,6,12),(-46,-33,.2)),leg(bus(30,'gelb'),(4,41,.2),z=6),leg(flach('mennige',3,r),(2,41,10.2),z=14))
    # Ladekran mit Autogreifer
    kx,ky=-24,-41; D(leg(wanne('oliv',22),(kx,ky,.2),z=12),rohr((kx,ky,6),(kx,ky,9),3,'stahl',12),kiste((kx-3,ky-1,12.4),(10,7,7),'lack',farbe='gelb'),kiste((kx+3.4,ky+1.4,12.4),(3.4,3.6,6),'glas',farbe='gelb'),traeger((kx+1,ky+3,14),(kx-11,ky+20 if 0 else ky+17,41),3,1.8,9,.28,'gelb','lack'),traeger((kx-11,ky+17,41),(kx-17,ky+25,39.4),1.8,1.4,3,.24,'gelb','lack'),seil((kx-17,ky+25,39.4),(kx-17,ky+25,26),0,.2)); D(leg(leg(auto('van','blau',False),m=.8),(kx-17,ky+25,19.4),z=40,y=6),*[seil((kx-17+a*3,ky+25+b*2.4,24.6),(kx-17,ky+25,27),0,.14) for a in(-1,1) for b in(-1,1)])
    # Leitstand vorn: Schiffsbruecke auf Containern, Schuppen, Tanks
    D(leg(container(24,'rot',text='13'),(40,-40,.2),z=90) if 0 else leg(container(24,'rot',text='13'),(24,-41,.2)),leg(container(24,'gruen'),(26,-41,9.8),z=4),kiste((25,-41,19.9),(22,12,.6),'platte'),leg(stumpf((-7,7,-4.6,4.6),(-6,6,-4,4),0,7.6,'glas','schiff',farbe='marine',rahmen=.8),(24,-41,20.2)),gelaender([(14.4,-46.6,20.2),(35.6,-46.6,20.2),(35.6,-35.4,20.2),(14.4,-35.4,20.2),(14.4,-46.6,20.2)],2.8),rohr((24,-41,27.8),(24,-41,36),.4,'stahl',6),leg(schirm(4),(24,-41,33),z=40,y=-20),leiter((37.8,-38,.2),(36.4,-38,20.2),2,'reling'),flagge((15.4,-45.6,20.2),17,10,7))
    B.strahler((35,-36,24),(-.6,.7,-.6),17); B.strahler((-4,22,36),(-.75,-.35,-.6),18)
    D(leg([dreh((-10,0,0),(1,0,0),[(0,.2),(.6,3),(1.8,4.2),(18.2,4.2),(19.4,3),(20,.2)],'lack',16,farbe='mennige',feld=(5,4),eigen=1,text='U-13',hoehe=3.4,ort=(.5,.25))],(41,34,5.6),z=84),*[leg(kiste((0,0,1.6),(1.6,7,3.2),'beton'),(41+a*.6,34+a*6,.2),z=84) for a in(-1,1)],leg(generator(),(28,38,.2),z=88),leg(auto('pickup','tuerkis'),(47,12,.2),z=100),leg(fass('rot'),(33,29,.2)),leg(fass('gelb'),(30.4,28.4,.2)),leg(fass('blau'),(32,26,.2)))
    for x,y in((49,-14),(50,-19),(46,-22),(-51,18),(-20,48)): D(leg(reifenstapel(2+int(x+y)%3,2.3,1.5,r),(x,y,.2)))
    D(leg(panzerturm('oliv',nr='4'),(48,0,.2),z=30),leg(triebwerk(13,3),(-6,-48,3.4),z=5))
    B.feuer(-48,14,.2); B.feuer(-14,-28,.2); B.feuer(42,-24,.2); B.feuer(14,30,.2)
    B.kette((0,-18.8,51),(24,-41,36),9,3); B.kette((0,18.8,51),(4,41,14),10,3); B.kette((-29,21,8),(-48,30,9),5,1.4)
    B.rauch((-29,-15.4,16.6),(-36,39,10),(24,-41,28)); B.brand((-29,8,10),(20,20,6)); B.fest=[(0,0,34)]; return B
# ---------------------------------------------------------------- Wurfstuecke
def klein(seed): B=Bau(seed); B.boden=False; return B
def schutt(B,R,n=9):
    r=B.rng
    for i in range(n): w,q=r.uniform(0,6.28),R*r.uniform(.7,1.1); B.dazu(leg(platte(r.uniform(1.4,3.6),r.uniform(1,2.6),('rost','lack','well')[i%3],.25),(q*math.cos(w),q*math.sin(w)*.7,r.uniform(.2,.9)),z=r.uniform(0,360),x=r.uniform(50,120)))
def JSBTEIL1(): B=klein(21); B.dazu(leg(auto('kombi','orange',True,.72,.4),(0,0,.6),z=0,y=11,x=14),leg(platte(4.4,3.6,'lack',.3,farbe='orange'),(4.5,-6,.8),x=80,z=20),leg(rad(1.6,1.1,12),(-6,6.4,.7),x=80)); schutt(B,8); return B
def JSBTEIL2(): B=klein(22); B.dazu(leg(container(26,'blau','X',text='40'),(0,0,1.8),y=9,x=13),leg(platte(4.4,9,'cont',.3,farbe='blau'),(15.4,3.4,2.4),z=70,x=62)); [B.dazu(leg(kiste((0,0,1.2),(2.8,2.6,2.4),'holz'),(14+i*1.7,-4+i*3,.1),z=i*31,x=8*i)) for i in range(3)]; schutt(B,12); return B
def JSBTEIL3():
    B=klein(23); Q=[]
    for x,w,u in((-13,7.4,1.),(-8,7.2,1.),(0,5.8,1.),(8,3.2,1.02),(13.4,.4,1.08)): Q.append([(x-1.2*(1-b)*(x>5)*1.8,a*w,b*13*u) for a,b in((-1,1),(-.94,.62),(-.62,.24),(-.08,0),(.08,0),(.62,.24),(.94,.62),(1,1))])
    M=dict(farbe='marine',zwei=(6.2,'mennige')); P=[Stueck(Q,'schiff',(0,0,13),glatt=False,eigen=1,text='13',hoehe=3,ort=(.6,.12),**M),Stueck([[(a[0][0],a[0][1],a[0][2]-.6),(a[-1][0],a[-1][1],a[-1][2]-.6)] for a in Q],'platte',('dir',0,0,1),eigen=1),Stueck([[(q[0],q[1],q[2]) for q in Q[0]],[(-12.6,0,7)]*8],'innen',('dir',-1,0,0))]+gelaender([(-12,-7,12.6),(0,-5.6,12.6),(8,-3.2,12.8)],2.4,'stahl')+gelaender([(-12,7,12.6),(0,5.6,12.6),(8,3.2,12.8)],2.4,'stahl')+rohr((3,-1.6,12.6),(3,1.6,12.6),1.1,'rost',10)+kiste((-6,0,13.2),(4,4,1.6),'rost')
    P+=[Stueck([[Q[-1][i],Q[-1][-1-i]] for i in range(4)],'schiff',('dir',1,0,0),feld=None,**M)]
    for i in range(7): P+=stachel((-12.8,-6.4+i*2.1,4+abs(i-3)*2.4),(-1,.2*(i%3-1),.2),2.6,.7,'rost')
    B.dazu(leg(P,(0,0,-1.4),y=-16,x=17)); schutt(B,11); return B
def JSBTEIL4():
    B=klein(24); b=bus(22,'gelb'); b=[s for s in b if s.P[...,0].max()<11.6 and not(s.stil=='stahl' and s.P[...,0].min()>10.5)]
    B.dazu(leg([s for s in b if not(abs(s.P[...,0]-11).max()<.3)]+[Stueck([[(11.02,-4.3,1.8),(11.02,-4.3,9.2)],[(11.02,4.3,1.8),(11.02,4.3,9.2)]],'schwarz',('dir',1,0,0))]+[q for i in range(10) for q in stachel((10.8,(-4.5,4.5)[i%2] if i<6 else -3+(i-6)*2,2+i*1.2 if i<6 else 9.8),(1,(-.2,.2)[i%2],.1*(i%3-1)),2.6,.6,'rost')]+[q for i in range(3) for q in kiste((8.6,-2.6+i*2.6,3.6),(1.8,1.8,3.4),'tuch',farben=('blau',))],(0,0,.6),y=13,x=-15)); schutt(B,10); return B
def JSBTEIL5(): B=klein(25); B.dazu(leg(panzerturm('sand',nr='07')+leg(kanone(15,.6),(6,0,2),y=4),(-3,0,1.6),y=-13,x=24),leg(igel(.6),(3,-7,0))); schutt(B,8); return B
