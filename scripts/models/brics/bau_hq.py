"""JBBHQ Hauptquartier: in einen Graben gesetzter Sechseck-Bunker in drei Stufen, Lagekuppel, Radarturm, sechs Fahnen, Tor mit Rampe, Landeplatz"""
from bau_teile import *
from bau_hqtor import torbau,ausschneiden,CY,FRONT
MX,MY=-9.,0.        # Mitte des Bunkers
def ring(r,z,a0=30): return (eck(r,6,a0,MX,MY),z)
def aufseite(i,t,r,z,vor=0.):
    """Ort auf Seite i (Richtung 60*i Grad), t laengs -.5...5, r Eckradius"""
    a=math.radians(60*i); n=A_((math.cos(a),math.sin(a))); q=A_((-n[1],n[0])); p=A_((MX,MY))+n*(r*.866+vor)+q*t*r; return (*p,z)
def bau():
    B=Bau('JBBHQ'); r=np.random.default_rng(4)
    # Grundplatte: grosses Sechseck, daran Ausfahrt und Landeplatz
    rampe=[(6,37.),(10,18.),(54,17.),(54,36.),(50,38.)]
    M=[('spur',[(38,24),(36,4),(30,-14)],6.,.4),('linie',40,22.,40,-14,.5,'weiss',2.),('fleck',22,-32,3,.4)]
    B.dazu(platte([(-53,-14),(-38,-44),(-14,-49),(18,-49),(47,-45),(53,-30),(54.5,21),(54.5,47),(51.5,50),(-22,50),(-46,45),(-53,22)],.35,marken=M,r=5.4,mx=MX,dichte=1.))
    B.dazu(kiste((FRONT/2+27.2,CY,.42),(54.4-FRONT+1.6,22.4,.16),'asphalt',seiten='xXyYZ',marken=[('spur',[(20,CY-6),(56,CY-6)],5.,.9),('spur',[(20,CY+6),(56,CY+6)],5.,.8),('linie',24,CY-10.6,54,CY-10.6,.45,'gelb'),('linie',24,CY+10.6,54,CY+10.6,.45,'gelb'),('schraeg',46.5,CY-10.2,52.5,CY+10.2,3.,'gelb'),('pfeil',38,CY,10,5.,'weiss'),('fleck',32,CY+3,5,.6)]))
    # Erdwall mit Stuetzmauern, der Bunker sitzt im Graben dahinter
    for i in(2,3,4,5,0):
        a=60*i; L0,L1={2:(-.5,.5),0:(-.5,.20),5:(-.5,.5)}.get(i,(-.5,.5)); f=lambda rr,t,z:aufseite(i,t,rr,z)
        A,C,D,E=43.,38.,36.4,36.4; n=(math.cos(math.radians(a)),math.sin(math.radians(a)))
        q=lambda t,k_:t if abs(t)==.5 else t*43./k_
        B.dazu([Stueck([[f(A,q(L0,A),.3),f(C,q(L0,C),5.6)],[f(A,q(L1,A),.3),f(C,q(L1,C),5.6)]],'erdwall',(*n,1.),uv='eben'),Stueck([[f(C,q(L0,C),5.6),f(D,q(L0,D),5.6)],[f(C,q(L1,C),5.6),f(D,q(L1,D),5.6)]],'erdwall',(0,0,1),uv='eben')])
        U0,U1=36.4,35.2; w_=lambda rr,t,z:f(rr,q(t,rr),z)
        B.dazu([Stueck([[w_(U0,L0,6.4),w_(U1,L0,6.4)],[w_(U0,L1,6.4),w_(U1,L1,6.4)]],'beton',(0,0,1),uv='eben',glatt_=1),Stueck([[w_(U1,L0,.3),w_(U1,L0,6.4)],[w_(U1,L1,.3),w_(U1,L1,6.4)]],'beton',(-n[0],-n[1],0),uv='eben'),Stueck([[w_(U0,L0,5.5),w_(U0,L0,6.4)],[w_(U0,L1,5.5),w_(U0,L1,6.4)]],'beton',(*n,0),uv='eben',glatt_=1)])
        if i==0:      # Wangenmauer am Ende des Walls zur Ausfahrt
            g=[f(43.4,q(L1,43.4),.3),f(38,q(L1,38),6.4),f(35.2,q(L1,35.2),6.4),f(35.2,q(L1,35.2),.3)]; B.dazu(flaeche(g,0,'beton',(-n[1],n[0],0))); h=[A_(x)-A_((-n[1],n[0],0))*1.2 for x in g]; B.dazu(flaeche(h,0,'beton',(n[1],-n[0],0))+[Stueck([[g[0],h[0]],[g[1],h[1]]],'beton',(*n,1),glatt_=1),Stueck([[g[1],h[1]],[g[2],h[2]]],'beton',(0,0,1),glatt_=1)])
        L0=-.25 if i==2 else L0; B.dazu(gelaender([w_(35.8,L0+.02,6.4),w_(35.8,L1-.02,6.4)],2.3,teil=4.4,fuss=False),'gel%d'%i,'HD' if i==5 else None)
    # Graben: Rostabdeckung und Entwaesserung
    for i in(2,3,4,5,0):
        for t in(-.3,0,.3)[i==2:]: x,y,_=aufseite(i,t,33.4,.4); B.dazu(kiste((x,y,.46),(1.8,4.2,.12),'gitter',z=60*i,seiten='xXyYZ',lokal=1))
    # Stufe 1 bis 3: geneigte Wand, umlaufender Sehschlitz, ueberkragende Decke mit Stahlkante
    def stufe_(R,z0,h1,hs,h2,g,pf):
        z1=z0+h1; z2=z1+hs; z3=z2+h2
        B.dazu(koerper([ring(R+1.1,z0),ring(R,z1),ring(R-1.5,z1+.25)],['beton','beton'],tafel=(5.0,h1/1.5)),g); B.dazu(koerper([ring(R-1.5,z1+.25),ring(R-1.5,z2)],'schlitz'),g)
        B.dazu(koerper([ring(R-1.5,z2),ring(R+.9,z2+.2),ring(R+.9,z2+1.0),ring(R+.45,z2+1.2),ring(R+.45,z3-.5),ring(R-.1,z3)],['tief',('glattstahl',dict(farbe='gruen')),('glattstahl',dict(farbe='gruen')),('beton',dict(tafel=(5.,9.))),('beton',dict(glatt_=1))]),g)
        for i in range(6):
            for j in range(pf): t=(j+.5)/pf-.5; x,y,_=aufseite(i,t*(R-1)/R,R,0,-.85); B.dazu(kiste((x,y,z1+hs/2),(1.5,.9,hs+.3),'stahl',z=60*i,seiten='XyY',bolzen=0,farbe='hell'),g)
            a=math.radians(60*i+30); B.dazu(kiste((MX+(R-.35)*math.cos(a),MY+(R-.35)*math.sin(a),z1+hs/2-.1),(2.2,2.8,hs+.5),'beton',z=60*i+30,seiten='XyYZ',glatt_=1),g)
        return z3
    z=stufe_(30.5,.3,5.2,1.7,2.7,'s1',4); B.dazu(koerper([ring(30.4,z),ring(24.,z)],'dach'),'s1')
    z2=stufe_(23.5,z,3.1,1.6,2.3,'s2',3); B.dazu(koerper([ring(23.4,z2),ring(16.,z2)],'dach'),'s2')
    B.dazu(koerper([ring(23.5+.52,z2-1.35),ring(23.5+.52,z2-.75)],'bronze'),'s2')
    z3=stufe_(16.8,z2,2.6,1.5,1.7,'s3',2); B.dazu(koerper([ring(16.7,z3),ring(12.,z3)],'dach'),'s3')
    # Spielerfarbe: breite Felder auf der ersten Stufe, Kranz auf der dritten
    for i in range(6):
        if i in(4,5,2):
            q=[aufseite(i,t,rr,z+.18)[:2] for rr,t in((29.2,-.36 if i!=2 else -.12),(29.2,.36),(25.6,.36),(25.6,-.36 if i!=2 else -.12))]; B.dazu(koerper([(q,z-.1),(q,z+.2)],'team','team'),'s1')
        q=[aufseite(i,t,rr,0)[:2] for rr,t in((16.1,-.44),(16.1,.44),(13.7,.44),(13.7,-.44))]; B.dazu(koerper([(q,z3-.1),(q,z3+.2)],'team','team'),'s3')
    # Lagekuppel: flache Glaskuppel mit zwoelf Rippen auf Stahlkranz
    n=12; R=11.8; B.dazu(koerper([(eck(R+.8,n,15,MX,MY),z3),(eck(R+.8,n,15,MX,MY),z3+1.5),(eck(R,n,15,MX,MY),z3+1.9)],['stahl','glattstahl'],farbe='hell'),'kuppel')
    pr=[(R,0.),(R*.93,2.3),(R*.72,4.5),(R*.42,5.9),(R*.17,6.4)]; zk=z3+1.9
    for (a,h0),(b,h1) in zip(pr,pr[1:]): B.dazu(koerper([(eck(a-.12,n,15,MX,MY),zk+h0),(eck(b-.12,n,15,MX,MY),zk+h1)],'glas',n=(2,1) if a>R*.5 else (1,1),rahmen=.13),'kuppel')
    B.dazu(flaeche(eck(R-.6,n,15,MX,MY),z3+1.2,'tief'),'kuppel')
    for s in B.S:
        if s.stil=='glas' and r.random()<.52: s.nur='HD'          # geborstene Scheiben
    for i in range(n):
        for (a,h0),(b,h1) in zip(pr,pr[1:]): c_,s_=math.cos(math.radians(15+30*i)),math.sin(math.radians(15+30*i)); B.dazu(stab((MX+a*c_,MY+a*s_,zk+h0),(MX+b*c_,MY+b*s_,zk+h1),.30,'glattstahl',4,farbe='hell'),'kuppel')
    for a,h in pr[1:4]: u=eck(a+.02,n,15,MX,MY); B.dazu([s for i in range(n) for s in stab((*u[i],zk+h),(*u[(i+1)%n],zk+h),.22,'glattstahl',4,farbe='hell')],'kuppel')
    B.dazu(koerper([(eck(R*.2,6,0,MX,MY),zk+6.2),(eck(R*.2,6,0,MX,MY),zk+7.),(eck(R*.13,6,0,MX,MY),zk+7.4)],'glattstahl','glattstahl',farbe='bronze'),'kuppel'); B.dazu(antenne(MX,MY,zk+7.4,7.),'kuppel')
    # Dachaufbauten der Stufen
    for i,t in((0,-.28),(3,.3),(4,.44)): x,y,_=aufseite(i,t,27.4,z); B.dazu(leg(klima(4.6,3.2,2.2),(x,y,z),60*i+90),'s1')
    for i,t in((0,.18),(3,-.12)): x,y,_=aufseite(i,t,27.2,z); B.dazu(sechseckluke(x,y,z,1.7),'s1')
    for i,t in((5,-.3),(1,.3),(3,0),(0,.3)): x,y,_=aufseite(i,t,20.2,z2); B.dazu(leg(lueftungshaube(.9,2.),(x,y,z2)),'s2')
    for i,t in((5,.18),(2,.1)): x,y,_=aufseite(i,t,20.2,z2); B.dazu(sechseckluke(x,y,z2,1.6),'s2')
    x,y,_=aufseite(4,-.1,20.4,z2); B.dazu(leg(schuessel(2.3,42),(x,y,z2),-60),'s2'); x,y,_=aufseite(4,.28,20.2,z2); B.dazu(leg(schuessel(1.7,30),(x,y,z2),-100),'s2')
    x,y,_=aufseite(0,-.05,20.4,z2); B.dazu(leg(klima(3.8,2.8,1.9),(x,y,z2),90),'s2')
    for i,t in((2,.2),(4,-.33)): x,y,_=aufseite(i,t,20,z2); B.dazu(antenne(x,y,z2,8.),'s2')
    B.dazu(leiter(aufseite(5,.12,24.1,z),7.2,(math.cos(math.radians(300)),math.sin(math.radians(300))),korb=False),'s2'); B.dazu(leiter(aufseite(5,-.18,17.4,z2),6.,(math.cos(math.radians(300)),math.sin(math.radians(300))),korb=False),'s3')
    for i in(3,5,0): a=aufseite(i,-.42,29.6,z+.02); b_=aufseite(i,.42,29.6,z+.02); B.dazu(gelaender([a,b_],2.2,teil=4.5,fuss=False),'s1','HD' if i==5 else None)
    # Kabeltrasse vom Bunker zum Radarturm
    # Eingang fuer Personal: Steg ueber den Graben auf Seite 5
    a=math.radians(300); d=A_((math.cos(a),math.sin(a))); p=A_(aufseite(5,.10,30.5,0)[:2])
    B.dazu(steg((*(p+d*.6),4.6),(*(p+d*9.2),4.6),5.),'steg'); B.dazu(leg(tuer((0,0,0),(1,0),3.6,6.4),(*(p+d*1.0),4.6),-60),'steg'); B.dazu(leg(treppe((0,0,0),6.4,4.3,4.6),(*(p+d*15.4),.3),120),'steg')
    B.lampe(*(p+d*4),4.8,5.)
    # Torbau mit Garage (bau_hqtor.py); was vom Bunker und Graben hineinragt, wird weggeschnitten
    B.S=ausschneiden(B.S); torbau(B)
    for x,y in((36,CY-12.2),(41,CY-12.2),(46,CY-12.2),(36,CY+12.2),(41,CY+12.2),(46,CY+12.2)): B.dazu(poller(x,y,2.4,.4))
    B.lampe(32,CY,.6,11.); B.lampe(12,CY,.7,9.)
    # Radarturm
    X,Y=-38.,33.; q=lambda b,c=1.2:A_([(X-b,Y-b+c),(X-b+c,Y-b),(X+b-c,Y-b),(X+b,Y-b+c),(X+b,Y+b-c),(X+b-c,Y+b),(X-b+c,Y+b),(X-b,Y+b-c)])
    B.dazu(koerper([(q(8.6,2.2),.3),(q(8.2,2.2),5.5),(q(7.4,2.),6.)],['beton','beton'],'dach')); B.dazu(koerper([(q(6.6,1.8),6.),(q(4.9,1.4),27.)],'stahl','tief',platte=(4.6,4.2),farbe='gruen'),'turm')
    for sx in(-1,1):
        for sy in(-1,1): B.dazu(stab((X+sx*6.1,Y+sy*6.1,6.),(X+sx*4.6,Y+sy*4.6,27.),.55,'glattstahl',4,farbe='hell'),'turm')
    for zz,b in((13.,6.15),(20.,5.6)): B.dazu(koerper([(q(b+.3,1.7),zz),(q(b+.3,1.7),zz+.7)],'glattstahl',farbe='hell'),'turm')
    B.dazu(koerper([(q(5.95,1.6),15.),(q(5.62,1.5),19.)],'team'),'turm'); B.dazu(koerper([(q(5.2,1.4),23.2),(q(5.05,1.4),25.6)],'schlitz'),'turm')
    B.dazu(koerper([(q(5.4),26.4),(q(7.8,2.2),28.2),(q(7.8,2.2),29.)],['stahl','glattstahl'],'riffel',farbe='hell',bolzen=0,keinschatten=1),'turm'); B.dazu(gelaender([(*p,29.) for p in q(7.4,2.1)],2.4,True,teil=4.6),'turm')
    B.dazu(tuer((X+8.4,Y+1.6,.3),(1,0),3.4,5.),None); B.dazu(leiter((X,Y-6.2,6.),23.,(0,-1)),'turm'); B.dazu(leg(klima(3.4,2.6,1.8),(X-5.,Y+5.,29.)),'turm'); B.dazu(antenne(X+5.8,Y+5.8,29,9.),'turm','E')      # nur im zerstoerten Zustand, sonst streift die Radarplatte daran
    B.dazu(koerper([(eck(2.6,6,0,X,Y),29.),(eck(2.2,6,0,X,Y),30.6)],'stahl','glattstahl',bolzen=0),'turm')
    # drehende Flachantenne
    zr=30.6; D=drehk((X,Y,zr),(0,0,1),[(0,2.),(.7,2.),(.7,1.1),(3.2,.9)],'glattstahl',12,farbe='hell',glatt=False)+kiste((X,Y,zr+3.5),(3.4,5.4,1.6),'stahl',bolzen=0)
    F=kiste((0,0,0),(1.3,19.,8.6),'stahl',stile={'X':'glattstahl'},platte=(4.75,4.3),farbe='gruen')+kiste((.72,0,0),(.2,18.2,7.8),'lamelle',seiten='XyYzZ',farbe=(176,172,150),teil=.65,lokal=1)
    for y in(-6.2,0,6.2): F+=kiste((-1.1,y,0),(1.,.7,8.),'glattstahl',farbe='hell')
    for v in(-1,1): F+=kiste((-1.1,0,v*2.6),(.8,17.6,.6),'glattstahl',farbe='hell')+kiste((-1.2,v*3.1,-.4),(1.6,3.6,2.6),'stahl',bolzen=0,farbe='dunkel')
    F+=kiste((.1,0,4.55),(1.6,19.4,.5),'team')+[s for y in(-9.6,9.6) for s in kiste((.1,y,0),(1.6,.4,8.8),'bronze')]
    D+=leg(F,(X+1.2,Y,zr+7.9),y=-14)+[s for v in(-1,1) for s in stab((X-1,Y+v*2.2,zr+4.2),(X-.8,Y+v*3.,zr+8.6),.3,'metall')]
    B.dazu(D,n='HD',kn='RADAR'); B.knochen['RADAR']=((X,Y,zr),None); B.dazu(leg(leg(F,y=-80),(X+12.5,Y-13,2.6),z=-35,x=12),n='E')
    B.dazu(rohrbuendel([(X+7,Y-5.5,1.),(X+11,Y-5.5,1.),(X+11,Y-5.5,6.9),(X+17,Y-11.5,6.9)],3,.32,.9,('zink','dunkel','gruen'),(.5,.86)),None)
    # Landeplatz
    HX,HY=33.,-29.5; B.dazu(sechseckplatte(HX,HY,16.2,1.7,.3,'asphalt',a0=0,fase=.4,farbe=(104,104,98),marken=[('kreis',HX,HY,11.2,.9,'weiss'),('sechseck',HX,HY,15.,.7,'gelb',0),('h',HX,HY,8.6,'weiss',-45),('fleck',HX+3,HY+2,5,.4)]))
    for i in range(6):
        a=math.radians(60*i+30); L=15.2; p=A_((HX,HY))+A_((math.cos(a),math.sin(a)))*(L*.866+.0); B.dazu(kiste((*(p-.0*p),2.06),(1.5,9.2,.16),'team',z=60*i+30,seiten='xXyYZ'))
        a=math.radians(60*i); p=(HX+15.1*math.cos(a),HY+15.1*math.sin(a)); B.dazu(koerper([(eck(.6,6,0,*p),2.),(eck(.45,6,0,*p),2.5)],'glattstahl','lampe',farbe='dunkel')); B.lampe(*p,2.5,2.4,(255,170,80),.7)
    B.dazu(treppe((HX-19.6,HY+3.,.3),3.4,1.7,4.,0,gel=False)); w_=(HX+9.6,HY-13.4); B.dazu(drehk((*w_,.3),(0,0,1),[(0,.3),(8.6,.2)],'metall',6)); B.dazu(leg(drehk((0,0,0),(1,0,0),[(0,.85),(1.6,.72),(1.6,.72),(3.2,.58),(3.2,.58),(4.8,.42)],'zelt',8,farbe='orange'),(*w_,8.4),-70,8))
    # Fahnenreihe
    for i in range(6): fahne(B,i+1,46.5,-9.8+i*4.9,.35,19.5)
    B.dazu(kiste((46.5,2.5,.55),(3.,29.,.4),'beton',seiten='xXyYZ',glatt_=1)); B.dazu(kiste((44.6,2.5,.72),(.6,28.4,.5),'bronze',seiten='xXyYZ'))
    # Umfeld: Generator, Kisten, Sperren, Masten
    B.dazu(leg(container(12.,'gruen',5.4,5.6),(-22,-43.2,.35),8)); B.dazu(leg(lueftungshaube(.8,2.6),(-26,-43.8,5.9))); B.dazu(leg(klima(3.6,3.,1.8),(-19.6,-42.8,5.9),8)); B.dazu(kabel((-16.4,-42.,2.),(-9.,-38.4,1.6),.6)); 
    for x,y,s_,d in((-6,-45.,0,10),(0.5,-45.4,1,-6),(6.5,-44.6,2,4),(-38,-37.,1,34),(26.4,17.4,0,5),(32.6,17.8,1,-8),(26.8,11.8,2,0)): B.dazu(leg(stapel(s_),(x,y,.35),d))
    for x,y,d in((51,-13,0),(51.2,-5.4,2),(-50.5,-3,0),(-50.7,5,-3),(-50.4,13,0),(38.6,19.4,88)): B.dazu(leg(sperre(7.),(x,y,.35),d))
    lampenmast(B,-46,-22,17,35); lampenmast(B,51.,21.4,16,150,1); lampenmast(B,14,-45.5,17,75); lampenmast(B,-24,45,16,-60)
    # Schaden
    a5=lambda t,R,z_:aufseite(5,t,R,z_); nn=lambda i:(math.cos(math.radians(60*i)),math.sin(math.radians(60*i)),0)
    B.dazu(bresche(aufseite(0,-.2,30.9,5.),nn(0),3.6,1,.8),n='DE'); B.dazu(schutt(*aufseite(0,-.2,33.5,0)[:2],4.4,2.6,2),n='DE'); B.dazu(bresche(aufseite(4,.15,23.9,11.4),nn(4),2.4,4,.7),n='DE'); B.dazu(schutt(*aufseite(4,.15,26.6,0)[:2],3.,1.5,5,z=z),n='DE'); B.dazu(schutt(42,-12,3.4,1.1,6),n='DE')
    B.dazu(bresche(aufseite(5,-.25,31.,4.6),nn(5),4.6,8,.75),n='E'); B.dazu(schutt(*aufseite(5,-.25,34,0)[:2],5.6,3.6,9),n='E'); B.dazu(schutt(MX+3,MY-3,9.,3.6,12,z=z3),n='E'); B.dazu(bresche(aufseite(5,-.16,27.2,z+.05),(0,0,1),3.6,13),n='E'); B.dazu(bresche(aufseite(5,-.22,24.,12.2),nn(5),4.6,21,.8),n='E'); B.dazu(schutt(*aufseite(5,-.22,27.4,0)[:2],4.2,2.6,22,z=z),n='E'); B.dazu(bresche(aufseite(0,.12,24.,12.4),nn(0),4.2,23,.8),n='E'); B.dazu(schutt(*aufseite(0,.12,27.4,0)[:2],3.8,2.4,24,z=z),n='E'); B.dazu(bresche(aufseite(0,-.1,20.4,z2+.05),(0,0,1),2.8,25),n='E'); B.dazu(schutt(HX-2,HY+2,5.4,1.2,14,z=2.),n='E'); B.dazu(schutt(X+8,Y-9,6.,3.,15),n='E')
    B.sturz.update(kuppel=((MX,MY,z3),(12,-9,14),(2,-2.,-3.6)),s3=((MX,MY,z2),(3,4,-6),(1,-1,-1.6)),turm=((X,Y,6.),(6,-9,11),(1.,-1.,-3.)),tor=((-10,CY,.3),(0,2.6,1.),(0,0,-.5)),gel5=((MX,MY-30,6),(4,0,-24),(0,0,-1.)),steg=((MX+14,MY-32,4),(3,12,0),(0,0,-1.2)))
    B.rauch((MX+4,MY-6,z3+2),(X,Y,24.),(5.,33.,22.)); B.altpunkt={'SMOKE03':(10,27,14.)}      # Bewegung JBBHQ_A bleibt damit Byte fuer Byte gleich
    N=300; B.anim['A']=(N,{'RADAR':drehung(N),**{f'FAHNE{i+1:02d}':[('Q',[(0,0,math.sin(q/2),math.cos(q/2)) for q in(math.radians(-58+9*math.sin(2*math.pi*(3*t/N)+i*1.1)+4*math.sin(2*math.pi*(7*t/N)+i)) for t in range(N))])] for i in range(6)}})
    B.masse=(54,50,45); return B
