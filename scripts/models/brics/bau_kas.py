"""JBBKAS Kaserne: L-foermiger Betonblock mit Sechseck-Treppenturm, Exerzierhof, Kletterturm, Schiessbahn, Tarnnetz ueber Zelten"""
from bau_teile import *
def zelt(l=9.,b=7.,h=6.2,farbe=(132,126,92)):
    """Mannschaftszelt: Firstdach, senkrechte Seiten, offener Eingang nach +x, Abspannung"""
    U=[(-b/2,0),(b/2,0),(b/2,2.4),(0,h),(-b/2,2.4)]; O=zug(U,-l/2,l/2,'zelt','zelt','x',offen=(0,),farbe=farbe)+flaeche([(l/2+.06,-1.5,.1),(l/2+.06,1.5,.1),(l/2+.06,.6,4.6),(l/2+.06,-.6,4.6)],0,'schwarz',(1,0,0))
    for v in(-1,1): O+=blatt([[(l/2+.1,v*1.5,.1),(l/2+.1,v*.6,4.6)],[(l/2+1.1,v*2.7,.1),(l/2+.3,v*.9,4.6)]],'zelt',.08,farbe=farbe)+[s for x in(-l/2,0,l/2) for s in stab((x,v*b/2,2.4),(x,v*(b/2+1.7),.1),.06,'kabel',3)]
    return O+stab((-l/2-.3,0,h+.08),(l/2+.3,0,h+.08),.12,'holz')
def bau():
    B=Bau('JBBKAS'); r=np.random.default_rng(12)
    U=[(-36,-20),(-25,-32),(26,-32),(36,-21),(36,22),(26,32),(-36,32)]
    B.dazu(platte(U,.35,r=4.6,marken=[('linie',-20,-4.6,36,-4.6,.4,'weiss'),('linie',-20,4.6,36,4.6,.4,'weiss'),('spur',[(-20,0),(36,0)],3.,.35),*[('linie',x,y,x+3.2,y,.4,'gelb') for y in(7.2,11.,14.8) for x in range(-14,14,5)],('pfeil',24,0,8,3.6,'weiss'),('fleck',10,-3,3,.4),('fleck',-8,12,3,.3)]))
    # Gebaeudefluegel: Erdgeschoss, vorspringendes Obergeschoss mit Fensterband, Attika
    def fluegel_(V,g):
        m=A_(V).mean(0); f=lambda d:A_([p+np.sign(p-m)*d for p in A_(V,float)]); t=('beton',dict(tafel=(4.6,3.2)))
        B.dazu(koerper([(f(.5),.3),(f(.5),1.5),(f(0),1.8),(f(0),3.4)],['beton','beton',t]),g); B.dazu(koerper([(f(0),3.4),(f(0),6.2)],'fenster'),g)
        B.dazu(koerper([(f(0),6.2),(f(0),8.4),(f(.8),8.8),(f(.8),9.6),(f(.1),9.9)],[t,'tief',('stahl',dict(platte=(5.,4.),bolzen=0)),('beton',dict(glatt_=1))]),g)
        B.dazu(koerper([(f(.1),9.9),(f(.1),11.2)],'beton',tafel=(4.6,3.)),g); B.dazu(koerper([(f(.1),11.2),(f(.1),14.)],'fenster'),g); B.dazu(koerper([(f(.1),14.),(f(.1),15.2),(f(.9),15.6),(f(.9),17.),(f(.3),17.)],['beton','tief','beton','beton'],glatt_=1),g)
        i=f(.3); mi=i.mean(0); [B.dazu([Stueck([[(*i[j],16.),(*i[j],17.)],[(*i[(j+1)%4],16.),(*i[(j+1)%4],17.)]],'beton',(*(mi-(i[j]+i[(j+1)%4])/2),0),uv='eben',glatt_=1)],g) for j in range(4)]; B.dazu(flaeche(i,16.,'dach'),g)
    fluegel_([(-35,-19.),(-23,-19.),(-23,30.6),(-35,30.6)],'w1'); fluegel_([(-23.,19.6),(12.5,19.6),(12.5,30.6),(-23.,30.6)],'w2')
    # Wandpfeiler aus Stahl gliedern die Fronten
    for y in(-15.9,-9.8,-5.9,5.9,10.6,15.3): B.dazu(kiste((-22.6,y,7.9),(.9,.9,15.2),'glattstahl',farbe='hell'),'w1')
    for x in(-18.2,-12.2,-6.2,-.2,5.8,11.4): B.dazu(kiste((x,19.2,7.9),(.9,.9,15.2),'glattstahl',farbe='hell'),'w2')
    # Haupteingang nach +x mit Vordach
    B.dazu(kiste((-22.3,0,5.),(1.2,10.4,9.6),'beton',glatt_=1),'w1'); B.dazu(leg(tor((0,0,0),(1,0),6.4,7.4),(-21.6,0,.35)),'w1'); B.dazu(kiste((-19.,0,10.),(7.4,12.6,.8),'stahl',farbe='gruen',bolzen=0,keinschatten=1),'w1'); B.dazu(kiste((-19.,0,10.5),(6.4,11.4,.24),'team',seiten='xXyYZ'),'w1'); B.dazu(kiste((-15.24,0,10.),(.14,12.7,.5),'bronze'),'w1')
    for v in(-1,1): B.dazu(stuetze(-16.2,v*5.6,.35,9.3,.9),'w1'); B.dazu(kiste((-15.4,v*8.4,1.3),(1.5,4.,2.),'sandsack'))
    B.dazu(kiste((-21.9,0,13.),(.3,5.,5.),'tafel',seiten='xXyYzZ'),'w1')
    # Dach: Spielerfarbe, Technik
    for y0,y1 in((-16.6,-8.6),(6.6,14.)): B.dazu(kiste((-29.,(y0+y1)/2,16.15),(9.4,y1-y0,.4),'team',seiten='xXyYZ'),'w1')
    B.dazu(kiste((-3.6,25.1,16.15),(12.,8.4,.4),'team',seiten='xXyYZ'),'w2')
    B.dazu(leg(klima(5.4,3.8,2.4),(-29.6,-3.6,16.),90),'w1'); B.dazu(leg(klima(4.4,3.4,2.2),(-26.4,2.6,16.)),'w1'); B.dazu(sechseckluke(-31.6,2.8,16.,1.6),'w1'); B.dazu(leg(klima(4.6,3.6,2.4),(6.6,26.4,16.),90),'w2'); B.dazu(leg(lueftungshaube(.9,2.2),(6.4,21.6,16.)),'w2'); B.dazu(leg(lueftungshaube(.9,2.2),(-12.4,22.6,16.)),'w2'); B.dazu(sechseckluke(-12.6,27.4,16.,1.5),'w2'); B.dazu(leg(schuessel(1.9,38),(10.2,29,16.),-70),'w2')
    B.dazu(rohrzug([(-31.6,-3.6,17.),(-34.,-3.6,17.),(-34.,5.,17.),(-34.,5.,16.)],.3,'rohr',6),'w1')
    # Treppenturm auf Sechseckgrundriss im Winkel des L
    X,Y=-26.5,23.4; q=lambda R:eck(R,6,30,X,Y); B.dazu(koerper([(q(8.4),.3),(q(8.4),18.2)],'beton',tafel=(4.2,3.4)),'treppe'); B.dazu(koerper([(q(8.4),18.2),(q(7.8),18.4),(q(7.8),20.8)],['beton','schlitz']),'treppe'); B.dazu(koerper([(q(7.8),20.8),(q(9.1),21.1),(q(9.1),22.4),(q(8.4),22.8)],['tief','stahl','stahl'],'dach',bolzen=0),'treppe'); B.dazu(koerper([(q(9.16),21.5),(q(9.16),22.)],'bronze'),'treppe'); B.dazu(koerper([(q(6.2),22.8),(q(6.2),23.15)],'team','team'),'treppe'); B.dazu(antenne(X-4.,Y+5.4,22.8,8.),'treppe'); B.dazu(antenne(X+4.6,Y+5.2,22.8,5.5),'treppe')
    for i in range(6): a=math.radians(60*i+30); B.dazu(kiste((X+7.9*math.cos(a),Y+7.9*math.sin(a),19.6),(1.5,1.6,2.6),'beton',z=60*i+30,glatt_=1),'treppe')
    # Seiteneingaenge, Feuerleiter
    B.dazu(tuer((2.8,19.6,.35),(0,-1),3.6,7.),'w2'); B.dazu(tuer((-9.2,19.6,.35),(0,-1),3.6,7.),'w2'); B.dazu(tuer((-29.,-19.5,.35),(0,-1),3.6,7.),'w1'); B.dazu(leiter((13.3,27.,.3),17.,(1,0)),'w2')
    # Kletterturm: Stahlgeruest mit drei Buehnen, Kletterwand, Netz, Seile
    X,Y=25.2,19.8; b=4.8; B.dazu(koerper([(eck(9.4,6,0,X,Y),.35),(eck(9.4,6,0,X,Y),.8)],'holz','kies'))
    for sx in(-1,1):
        for sy in(-1,1): B.dazu(kiste((X+sx*b,Y+sy*b,12.4),(.9,.9,24.),'glattstahl',farbe='gruen'),'kletter'); B.dazu(auf(X+sx*b,Y+sy*b,.6,2.,2.,.8,'beton',glatt_=1))
    for z in(8.4,16.4,23.2):
        B.dazu(kiste((X,Y,z),(2*b+1.,2*b+1.,.5),'holz',brett=1.2,keinschatten=1),'kletter')
        for v in(-1,1): B.dazu(kiste((X,Y+v*b,z-.7),(2*b,.5,.9),'glattstahl')+kiste((X+v*b,Y,z-.7),(.5,2*b,.9),'glattstahl'),'kletter')
        L=[(X-b,Y-b,z+.25),(X-b,Y+b,z+.25),(X+b,Y+b,z+.25)]; B.dazu(gelaender(L if z<23 else L+[(X+b,Y-b,z+.25),(X-b,Y-b,z+.25)],2.4,teil=3.4),'kletter')
    for z0,z1 in((1.,8.),(8.6,16.),(16.6,22.8)): B.dazu(stab((X-b,Y+b,z0),(X+b,Y+b,z1),.2,'glattstahl')+stab((X+b,Y+b,z0),(X-b,Y+b,z1),.2,'glattstahl')+stab((X-b,Y-b,z0),(X-b,Y+b,z1),.2,'glattstahl')+stab((X-b,Y+b,z0),(X-b,Y-b,z1),.2,'glattstahl'),'kletter')
    # Kletterwand auf der Seite -y, leicht ueberhaengend, mit bunten Griffen
    w0,w1=Y-b-.5,Y-b-1.9; B.dazu(blatt([[(X-b-.4,w0,.9),(X-b-.4,w0-.3,12.),(X-b-.4,w1,23.4)],[(X+.6,w0,.9),(X+.6,w0-.3,12.),(X+.6,w1,23.4)]],'glattstahl',.4,'holz',farbe=(176,168,140)),'kletter')
    for i in range(34): x,z=r.uniform(X-b,X+.2),r.uniform(1.8,22.6); y=np.interp(z,(.9,12.,23.4),(w0,w0-.3,w1))-.34; B.dazu(kiste((x,y,z),(.62,.4,.5),'glattstahl',z=r.uniform(-20,20),y=r.uniform(0,90),farbe=('rot','gelb','blau','orange','weiss')[i%5]),'kletter')
    B.dazu(kiste((X-b/2,w1-.2,24.2),(b+1.6,.5,1.6),'team'),'kletter')
    for i in range(3): x=X+1.9+i*1.3; B.dazu(rohrzug([(x,Y-b-.4,22.6),(x,Y-b-1.2,8.),(x+.2,Y-b-.9,1.)],.17,'holz',5,farbe=(178,150,104)),'kletter')
    # Kletternetz auf der Seite +x
    P=lambda u,v:A_((X+b+.5+2.4*(1-v),Y-b+2*b*u,1.+15.*v)); B.dazu([s for i in range(7) for s in stab(P(i/6,0),P(i/6,1),.11,'holz',3,farbe=(170,146,104))]+[s for i in range(10) for s in stab(P(0,(i+.5)/10),P(1,(i+.5)/10),.11,'holz',3,farbe=(170,146,104))],'kletter')
    B.dazu(leiter((X-b,Y,1.),22.6,(-1,0),korb=False),'kletter'); B.dazu(koerper([(eck(3.4,6,0,X,Y),23.5),(eck(3.4,6,0,X,Y),23.7)],'team','team'),'kletter')
    # Schiessbahn an der Vorderkante: Kugelfang, Bahnen, Schuetzenstand
    B.dazu(kiste((4.,-26.3,.42),(48.,10.4,.16),'kies',seiten='xXyYZ',marken=[*[('linie',-18,y,28,y,.35,'weiss') for y in(-23,-26.3,-29.6)],*[('linie',x,-31.3,x,-21.3,.25,'gelb') for x in(-8,2,12)]]))
    B.dazu(zug([(-24.4,.3),(-15.6,.3),(-19.2,7.8),(-21.4,7.8)],-31.3,-21.3,'erdwall',offen=(0,))); B.dazu(kiste((-22.6,-26.3,4.6),(1.2,11.,9.),'beton'))
    for y in(-20.9,-31.5): B.dazu(kiste((-4.,y,1.6),(24.,.8,2.6),'holz')); B.dazu([s for x in(-15.4,-9.7,-4.,1.7,7.4) for s in kiste((x,y,1.8),(.7,1.2,3.2),'holz')])
    for x,y in((-13.6,-22.4),(-13.6,-25.),(-13.6,-27.6),(-13.6,-30.2),(-4,-24.7),(3,-28.),(-4.,-30.)): B.dazu([s for v in(-1,1) for s in stab((x,y+v*.8,.4),(x,y+v*.8,3.),.13,'holz')]+blatt([[(x+.2,y-1.1,1.6),(x+.2,y-1.1,4.6)],[(x+.2,y+1.1,1.6),(x+.2,y+1.1,4.6)]],'ziel',.14,'holz'))
    X=23.2
    for x in(-3.6,3.6):
        for y in(-31.,-26.3,-21.6): B.dazu(stuetze(X+x,y,.4,8.+(x<0)*1.1,.7),'stand')
    B.dazu(blatt([[(X-5.2,-32.,9.75),(X-5.2,-20.6,9.75)],[(X+5.2,-32.,8.1),(X+5.2,-20.6,8.1)]],'well',.26,'tief',quer=1,keinschatten=1),'stand'); B.dazu(blatt([[(X-5.2,-28.6,9.97),(X-5.2,-24.,9.97)],[(X+5.2,-28.6,8.32),(X+5.2,-24.,8.32)]],'team',.12,'tief'),'stand')
    for y in(-29.6,-26.3,-23.): B.dazu(kiste((X-3.4,y,2.),(1.2,2.8,.3),'holz')+kiste((X-3.4,y,1.1),(.8,2.2,1.6),'sandsack'))
    for y in(-27.95,-24.65): B.dazu(kiste((X-.2,y,3.),(4.6,.2,5.),'holz'))
    B.dazu(leg(munkiste(),(X+2.4,-29.4,.5),90)+leg(munkiste(),(X+2.4,-29.4,2.),84)+leg(munkiste(),(X+2.6,-24.,.5),95))
    # Tarnnetz ueber drei Zelten: haengt zwischen Masten durch, Rand ausgefranst, Loecher
    X0,X1,Y0,Y1=-19.6,16.6,-20.2,-5.6; nx,ny=36,14; M=[(-19.6,-20.2,8.6),(-7.5,-20.2,10.),(4.5,-20.2,10.),(16.6,-20.2,8.4),(-19.6,-5.6,9.4),(-7.5,-5.6,11.),(4.5,-5.6,11.),(16.6,-5.6,9.2),(-13.5,-12.9,12.4),(-1.5,-12.9,13.),(10.5,-12.9,12.2)]
    A=A_(M); gx,gy=np.meshgrid(np.linspace(X0-1.2,X1+1.2,nx+1),np.linspace(Y0-1.1,Y1+1.1,ny+1),indexing='ij'); d=np.hypot(gx[...,None]-A[:,0],gy[...,None]-A[:,1]); w_=1/(d+.35)**2.2; Z=(w_*A[:,2]).sum(2)/w_.sum(2)-1.9*(1-np.exp(-d.min(2)/3.4)); Z+=r.normal(0,.16,Z.shape); gx=gx+r.normal(0,.16,gx.shape); gy=gy+r.normal(0,.16,gy.shape)
    ed=np.minimum(np.minimum(np.arange(nx),nx-1-np.arange(nx))[:,None],np.minimum(np.arange(ny),ny-1-np.arange(ny))[None]); lo=(r.random((nx,ny))<np.where(ed==0,.34,np.where(ed==1,.10,.035))); G=np.stack([gx,gy,Z],2)
    for v in(0,1): B.dazu([Stueck(G-(0,0,.12*v),'netz',(0,0,1-2*v),glatt=False,eigen=1,loch=lo,keinschatten=1,dichte=1.-.5*v)],'netz')
    for x,y,z in M: B.dazu(drehk((x,y,.3),(0,0,1),[(0,.24),(z-.2,.17)],'holz',6)+drehk((x,y,z),(0,0,1),[(-.1,.75),(.12,.75),(.3,.1)],'holz',8),'netz')
    for x,y,z in M[:8]: s_=-1 if y<-12 else 1; q=(x+(1.4 if x>0 else -1.4),y+s_*.9,.35); B.dazu(stab((x,y,z),q,.07,'kabel',3),'netz'); B.dazu(stab(A_(q)-(0,0,.2),A_(q)+(0,0,.5),.12,'metall'))
    for i,x in enumerate((-12.6,-.6,10.4)): B.dazu(leg(zelt(farbe=((132,126,92),(120,118,86),(140,130,96))[i]),(x,-13.4,.35),r.uniform(-3,3)))
    for x,y,s_,d in((-6.8,-10.2,0,0),(5.2,-16.6,1,90),(4.8,-9.6,2,20)): B.dazu(leg(stapel(s_),(x,y,.35),d))
    # Hof: Reckstangen, Podest, Fahnen, Sperren
    for i in range(4): B.dazu(stab((16.6,7.6+i*2.6,.3),(16.6,7.6+i*2.6,6.),.2,'metall')); B.dazu(stab((16.6,7.6+i*2.6,5.-.6*i),(16.6,10.2+i*2.6,5.-.6*i),.14,'metall') if i<3 else [])
    B.dazu(kiste((-16.6,12.4,.9),(5.,6.4,1.1),'holz',seiten='xXyYZ')); B.dazu(leg(treppe((0,0,0),1.6,1.1,3.,gel=False),(-12.6,12.4,.35),180)); B.dazu(kiste((-15.2,12.4,2.6),(.9,1.6,2.4),'holz')); B.dazu(gelaender([(-19,9.4,1.45),(-19,15.4,1.45)],2.2,fuss=False))
    fahne(B,1,31.6,8.2,.35,18.,6.6,4.2); fahne(B,2,31.6,-8.2,.35,18.,6.6,4.2)
    for v in(-1,1): B.dazu(leg(sperre(6.),(33.4,v*13.,.35),0)); B.dazu(poller(32.8,v*5.8,2.4))
    lampenmast(B,30.,-17.2,16,150); lampenmast(B,14.4,16.6,17,-120); lampenmast(B,-33.,-23.4,15,20,1); B.lampe(-17,0,.4,7); B.lampe(23,-26,.6,7); B.lampe(-1,-13,.6,9,(255,190,110),.35)
    # Schaden
    B.dazu(bresche((-22.95,-12.6,8.),(1,0,0),3.,1),n='DE'); B.dazu(schutt(-20.4,-12.6,2.6,1.4,2,sy=1.3),n='DE'); B.dazu(bresche((-6.,19.55,11.),(0,-1,0),2.6,3),n='DE'); B.dazu(schutt(-6.,17.4,3.,1.5,4,sx=1.3),n='DE'); B.dazu(bresche((8.6,25.,16.05),(0,0,1),2.2,5),n='DE'); B.dazu(schutt(24,3,2.4,.8,6),n='D')
    B.dazu(bresche((-22.95,11.,9.),(1,0,0),4.6,7),n='E'); B.dazu(schutt(-19.,10.4,4.8,3.,8),n='E'); B.dazu(bresche((-29.,-12.,16.4),(0,0,1),3.8,9),n='E'); B.dazu(bresche((1.,19.1,12.),(0,-1,0),5.2,10,.8),n='E'); B.dazu(schutt(1.,16.,5.8,3.8,11,sx=1.3),n='E'); B.dazu(schutt(23.,17.,4.6,1.8,13),n='E'); B.dazu(bresche((-29.,-19.05,9.),(0,-1,0),3.6,14),n='E'); B.dazu(schutt(-29.,-22.4,4.4,2.4,15),n='E')
    B.sturz.update(w1=((-35,0,0),(0,3.,0),(0,0,-.5)),w2=((-22,30,0),(0,5.5,2.),(0,0,-.4)),treppe=((-30,28,0),(0,4,-3),(0,0,-1.6)),kletter=((25.6,20.4,1),(5,-9,13),(0,0,-1.)),netz=((-2,-20,.3),(0,0,-24),(0,0,-.4)),stand=((27,-26,.4),(3,-17,3),(0,0,-.4)))
    B.rauch((-28.,-11.,16.),(-4.,24.,16.),(-26.,23.,22.))
    N=240; B.anim['A']=(N,{f'FAHNE{i+1:02d}':[('Q',[(0,0,math.sin(q/2),math.cos(q/2)) for q in(math.radians(-58+9*math.sin(2*math.pi*(3*t/N)+i*1.6)+4*math.sin(2*math.pi*(7*t/N)+i)) for t in range(N))])] for i in range(2)})
    B.masse=(36,32,26); return B
