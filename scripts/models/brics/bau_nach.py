"""JBBNACH Nachschubhof: Containerterminal mit fahrendem Portalkran auf Schienen, Stapel, Buero, Palettendach, Stapler; Fahrspur in der Mitte frei"""
from bau_teile import *
def rad(x,y,z,r,b): return drehk((x,y-b/2,z),(0,1,0),[(0,r*.86),(b*.12,r),(b*.88,r),(b,r*.86)],'gummi',14)+scheibe((x,y+b/2+.01,z),(0,1,0),r*.86,'felge',14)+scheibe((x,y-b/2-.01,z),(0,-1,0),r*.86,'felge',14)
def stapler(farbe='gelb',last=True):
    """Gabelstapler"""
    O=kiste((-1.6,0,2.1),(4.8,3.8,1.9),'glattstahl',farbe=farbe)+kiste((-3.6,0,2.7),(1.3,3.8,3.),'glattstahl',farbe='dunkel')+kiste((-1.4,0,3.5),(1.8,1.8,.7),'tief')+kiste((-2.2,0,4.6),(.5,1.8,2.),'tief')
    for x in(-3.4,.6):
        for v in(-1,1): O+=stab((x,v*1.6,3.),(x*.8-.1,v*1.5,7.2),.16,'metall')
    O+=kiste((-1.2,0,7.3),(3.6,3.5,.25),'gitter')
    for v in(-1,1): O+=kiste((1.5,v*1.15,4.),(.4,.35,7.6),'glattstahl',farbe='dunkel')+kiste((3.4,v*.9,.8),(3.8,.45,.2),'metall')+rad(.6,v*1.6,1.05,1.05,.9)+rad(-3.2,v*1.5,.9,.9,.8)
    O+=[s for z in(1.2,4.2,7.4) for s in kiste((1.5,0,z),(.3,2.6,.35),'metall')]; return O+(leg(stapel(1),(3.9,0,.6)) if last else [])
def bau():
    B=Bau('JBBNACH'); FA=('gruen','blech','sand','rot','oliv','weiss','blau','orange'); r=np.random.default_rng(8)
    U=[(-46,-27),(-33,-40),(33,-40),(46,-29),(46,30),(35,40),(-34,40),(-46,28)]
    S1,S2=-14.,31.6      # Kranschienen
    B.dazu(platte(U,.35,oben='estrich',platte=(9.2,9.2),marken=[('spur',[(46,2),(20,1),(0,0),(-22,0)],7.4,.8),('spur',[(46,-3),(20,-1),(4,0)],7.4,.6),('spur',[(-6,-2),(10,-20),(22,-26),(38,-24)],4.,.5),('linie',-34,-10.6,46,-10.6,.5,'gelb'),('linie',-34,9.4,46,9.4,.5,'gelb'),('sechseck',0,-.6,8.6,.7,'weiss'),('zeichen',0,-.6,5.4,'weiss'),('pfeil',16,-.6,9,4.4,'weiss'),('pfeil',31,-.6,9,4.4,'weiss'),('schraeg',-33,-9.4,-27,8.2,2.8,'gelb'),
        *[('linie',x,11.4,x,30.,.35,'weiss') for x in(-40,-22.6,-5.2,12.2,29.6)],*[('linie',-40,y,29.6,y,.35,'weiss') for y in(11.4,20.7,30)],('fleck',10,3,4,.5),('fleck',-12,-4,5,.45),('fleck',26,-30,4,.5),('linie',10,-37,38,-37,.4,'weiss',2.)]))
    # Schienen in Betonschwellen
    for y in(S1,S2): B.dazu(kiste((-1.,y,.5),(84.,2.6,.34),'beton',seiten='xXyYZ',glatt_=1)); B.dazu(kiste((-1.,y,.85),(83.,.5,.4),'metall',seiten='xXyYZ')); [B.dazu(kiste((x,y,1.3),(1.2,2.,1.4),'warn')) for x in(-42.6,40.6)]
    # Containerstapel im Kranbereich: drei Reihen, unterschiedlich hoch
    H=7.; k=0; hoch={(0,0):2,(0,1):3,(1,0):1,(1,1):2,(2,0):0,(2,1):1,(3,0):2,(3,1):3}
    for (i,j),n in hoch.items():
        x,y=-31.3+17.4*i,16.+9.3*j
        for z in range(n): f=FA[(k*3+i)%8]; k+=1; B.dazu(leg(container(16.,f,tuer=1 if (i+z)%2 else -1),(x+r.uniform(-.3,.3),y+r.uniform(-.2,.2),.35+z*H),r.uniform(-.6,.6)),'st%d%d%d'%(i,j,z))
    x0,y0=-31.3+17.4*2,16.          # freier Platz: hier setzt der Kran ab
    # zusaetzliche Stapel ausserhalb der Fahrspur
    for i,(x,y,z,f,d) in enumerate(((38.6,20.,0,'oliv',90),(38.6,20.,1,'weiss',90),(-40.6,1.,0,'blech',90))): B.dazu(leg(container(16. if x>0 else 12.,f),(x,y,.35+z*H),d+r.uniform(-1,1)),'neben%d'%i)
    # Portalkran: faehrt in x (Knochen KRAN), Katze in y (KATZE), Hubwerk in z (HUB, Seile in drei Lagen)
    KX=-13.9; ZB=24.4; K_=[]; BE={}
    for y in(S1,S2):
        K_=BE[y]=[]
        K_+=kiste((KX,y,2.6),(15.4,1.7,1.7),'stahl',farbe='gelb',bolzen=0)+[s for x in(-6.2,-3.4,3.4,6.2) for s in drehk((KX+x,y-.5,1.75),(0,1,0),[(0,.9),(1.,.9)],'metall',12)+scheibe((KX+x,y+.5,1.75),(0,1,0),.9,'metall',12)+scheibe((KX+x,y-.5,1.75),(0,-1,0),.9,'metall',12)]
        for v in(-1,1): K_+=koerper([([(KX+v*6.-1.1,y-1.1),(KX+v*6.+1.1,y-1.1),(KX+v*6.+1.1,y+1.1),(KX+v*6.-1.1,y+1.1)],3.4),([(KX+v*3.6-.9,y-.9),(KX+v*3.6+.9,y-.9),(KX+v*3.6+.9,y+.9),(KX+v*3.6-.9,y+.9)],ZB)],'stahl',farbe='gelb',platte=(9.,5.),bolzen=0)+kiste((KX+v*7.4,y,2.6),(.5,1.9,1.9),'warn')
        K_+=kiste((KX,y,14.),(8.6,.9,1.1),'glattstahl',farbe='gelb')+stab((KX-5.6,y,4.4),(KX+4.6,y,13.6),.3,'glattstahl',farbe='gelb')+stab((KX+5.6,y,4.4),(KX-4.6,y,13.6),.3,'glattstahl',farbe='gelb')+kiste((KX,y,ZB-.2),(9.6,1.8,1.6),'stahl',farbe='gelb',bolzen=0)
    K_=[]
    for v in(-1,1): K_+=kiste((KX+v*3.6,(S1+S2)/2,ZB+1.4),(1.5,S2-S1+7.,2.6),'stahl',farbe='gelb',platte=(6.,2.6))+kiste((KX+v*3.6,(S1+S2)/2,ZB+2.85),(.5,S2-S1+6.,.3),'metall')+gelaender([(KX+v*5.7,S1-2.6,ZB+.7),(KX+v*5.7,S2+2.6,ZB+.7)],2.4,teil=5.)+kiste((KX+v*5.05,(S1+S2)/2,ZB+.6),(1.5,S2-S1+5.4,.2),'gitter')
    for v in(-1,1): K_+=kiste((KX,S1+(S2-S1)*(v>0)+v*2.9,ZB+1.4),(8.6,1.2,2.2),'stahl',farbe='gelb',bolzen=0)
    K_+=kiste((KX-3.6-.82,8.8,ZB+1.5),(.16,16.,1.9),'team')+kiste((KX+3.6+.82,8.8,ZB+1.5),(.16,16.,1.9),'team')+kiste((KX+3.65,8.8,ZB+3.1),(1.7,15.,.16),'team',seiten='xXyYZ')+kiste((KX-3.65,8.8,ZB+3.1),(1.7,15.,.16),'team',seiten='xXyYZ')
    # Fuehrerhaus, Schaltschrank, Leiter
    K_+=kiste((KX+3.6,S1+5.4,ZB-2.6),(3.6,4.4,4.4),'glas',stile={'Z':'stahl','z':'stahl','x':'stahl'},n=(2,2),rahmen=.2,farbe='gelb')+kiste((KX+3.6,S1+5.4,ZB-.15),(4.2,5.,.4),'glattstahl',farbe='gelb')+leiter((KX+4.7,S1-1.,3.4),ZB-3.,(0,-1))+kiste((KX-.2,S1,5.8),(3.6,2.2,3.6),'lamelle',farbe='grau',lokal=1)
    K_+=[s for v in(-1,1) for y in(S1,S2) for s in drehk((KX+v*3.6,y+3.2*(1 if y>0 else -1),ZB+2.8),(0,0,1),[(0,.4),(.7,.4),(.9,.2)],'lampe',8,farbe=(230,130,50))]
    BR=leg(K_); BN,BF=leg(BE[S1]),leg(BE[S2]); K_=K_+BE[S1]+BE[S2]; B.dazu(K_,n='HD',kn='KRAN'); B.knochen['KRAN']=((KX,(S1+S2)/2,ZB),None)
    KY=16.; T=kiste((KX,KY,ZB+3.6),(9.4,6.4,1.),'stahl',farbe='hell',bolzen=0)+kiste((KX-1.4,KY-.4,ZB+5.3),(4.4,4.6,2.6),'stahl',farbe='gruen',platte=(2.2,2.6))+drehk((KX+1.8,KY-2.,ZB+5.1),(0,1,0),[(0,1.3),(.2,1.3),(.2,.95),(3.8,.95),(3.8,1.3),(4.,1.3)],'metall',14)+scheibe((KX+1.8,KY-2.,ZB+5.1),(0,-1,0),1.3,'metall',14)+scheibe((KX+1.8,KY+2.,ZB+5.1),(0,1,0),1.3,'metall',14)+kiste((KX+3.6,KY,ZB+4.9),(1.2,2.2,1.6),'lamelle',lokal=1)+[s for a in(-1,1) for b in(-1,1) for s in kiste((KX+a*3.6,KY+b*2.6,ZB+3.1),(.8,1.2,.7),'metall')]
    B.dazu(T,n='HD',kn='KATZE'); B.knochen['KATZE']=((KX,KY,ZB+3.),'KRAN')
    z0=ZB-1.4; hub0=16.2       # Spreader in der Ausgangslage: Unterkante haengt den Container bei z=hub0-7 bis hub0
    Q=[(KX+a*2.2,KY+b*1.7) for a in(-1,1) for b in(-1,1)]
    B.dazu([s for x,y in Q for s in stab((x,y,hub0+1.9),(x,y,ZB+3.2),.13,'kabel',4)],n='HD',kn='KATZE')
    ls=ZB+3.2-hub0-1.9
    B.dazu([s for x,y in Q for s in stab((x,y,hub0+1.9),(x,y,hub0+1.9+ls),.128,'kabel',4)],n='HD',kn='SEIL'); B.knochen['SEIL']=((KX,KY,hub0+2.),'KATZE')
    SP=kiste((KX,KY,hub0+.55),(15.4,1.5,.8),'glattstahl',farbe='gelb')+kiste((KX,KY,hub0+1.3),(5.6,4.4,.9),'stahl',farbe='gelb',bolzen=0)+[s for v in(-1,1) for s in kiste((KX+v*7.6,KY,hub0+.5),(.8,6.2,.8),'glattstahl',farbe='gelb')]+[s for a in(-1,1) for b in(-1,1) for s in kiste((KX+a*7.6,KY+b*3.,hub0+.1),(.9,.8,1.1),'warn')]+leg(container(16.,'orange'),(KX,KY,hub0-7.))
    B.dazu(SP,n='HD',kn='HUB'); B.knochen['HUB']=((KX,KY,hub0),'KATZE')
    # zerstoerter Kran: Portal eingeknickt, Bruecke haengt schraeg auf den Stapeln
    B.dazu(leg(leg(BR,(-KX,-S2,-ZB)),(KX+1.,S2+.6,ZB-1.),x=26,z=4),n='E'); B.dazu(leg(leg(BF,(-KX,-S2,0)),(KX,S2,.2),x=4,y=-3),n='E'); B.dazu(leg(leg(BN,(-KX,-S1,0)),(KX-1.,S1+1.,2.4),y=-84,z=5),n='E'); B.dazu(leg(leg(T,(-KX,-KY,-ZB-3)),(KX+6,-20,2.2),z=25,x=9),n='E'); B.dazu(leg(leg(SP,(-KX,-KY,-hub0)),(3.6,20.,8.),z=14,y=13,x=5),n='E')
    # Buero auf Stelzensockel, Aussentreppe
    X,Y=-32.4,-26.; V=[(X-8.6,Y-5.8),(X+6.,Y-5.8),(X+8.6,Y-3.2),(X+8.6,Y+5.8),(X-8.6,Y+5.8)]; W=lambda f:A_([X,Y])+(A_(V)-(X,Y))*f
    B.dazu(koerper([(V,.3),(V,7.6)],'beton'),'buero'); B.dazu(koerper([(W(1.05),7.6),(W(1.05),8.3)],'bronze',unten='tief'),'buero'); B.dazu(koerper([(W(1.),8.3),(W(1.),10.4)],'well'),'buero'); B.dazu(koerper([(W(1.),10.4),(W(1.),14.)],'fenster'),'buero'); B.dazu(koerper([(W(1.),14.),(W(1.10),14.3),(W(1.10),15.5),(W(1.02),15.7)],['tief','stahl','stahl'],'dach',farbe='gruen',bolzen=0),'buero')
    B.dazu(kiste((X-1.5,Y,15.9),(9.,7.6,.4),'team',seiten='xXyYZ'),'buero'); B.dazu(leg(klima(4.,3.,2.),(X+5.4,Y+1.6,15.7),90),'buero'); B.dazu(antenne(X-7,Y+4.4,15.7,9.),'buero'); B.dazu(leg(schuessel(1.7,35),(X-6.4,Y-3.6,15.7),-60),'buero')
    B.dazu(tuer((X+2.,Y+5.8,.35),(0,1),3.4,6.2),'buero'); B.dazu(kiste((X-3.8,Y-5.9,4.3),(6.,.3,3.),'fenster',seiten='xXyYzZ',n=2),'buero')
    B.dazu(steg((X+8.6,Y-1.2,8.3),(X+13.2,Y-1.2,8.3),4.6,(0,1)),'buero'); B.dazu(leg(tuer((0,0,0),(1,0),3.2,5.4,dach=False),(X+8.6,Y-.6,8.3)),'buero'); B.dazu(leg(treppe((0,0,0),9.,7.9,3.4),(X+11.4,Y-12.4,.35),90),'buero'); B.dazu(stuetze(X+12.8,Y+.6,.3,7.6,.7),'buero')
    # Palettendach: offenes Wellblechdach auf Stahlstuetzen
    X,Y=4.,-29.4
    for x in(-11.,0.,11.):
        for v in(-1,1): B.dazu(stuetze(X+x,Y+v*6.6,.3,9.4+(v>0)*2.,.9),'dach')
        B.dazu(itraeger((X+x,Y-7.8,9.6),(X+x,Y+7.8,11.95),1.,.8),'dach')
    f=lambda x,y:(X+x,Y+y,10.3+(y+8.4)*.15); B.dazu(blatt([[f(-12.6,-8.4),f(-12.6,8.4)],[f(-4.4,-8.4),f(-4.4,8.4)]],'well',.24,'tief'),'dach'); B.dazu(blatt([[f(4.4,-8.4),f(4.4,8.4)],[f(12.6,-8.4),f(12.6,8.4)]],'well',.24,'tief'),'dach'); B.dazu(blatt([[f(-4.4,-8.4),f(-4.4,8.4)],[f(4.4,-8.4),f(4.4,8.4)]],'team',.24,'tief'),'dach')
    for y in(-8.4,8.4): B.dazu(kiste((X,Y+y,10.2+(y+8.4)*.15),(25.6,.4,.7),'glattstahl',farbe='hell'),'dach')
    for i,(x,y) in enumerate(((-8.4,-3.4),(-8.4,2.4),(-2.6,-3.2),(-2.4,2.6),(3.4,-3.4),(8.8,-3.2),(8.6,2.4))): B.dazu(leg(stapel(i),(X+x,Y+y,.35),r.uniform(-4,4)))
    # Stapler, Waage, freie Paletten
    B.dazu(leg(stapler(),(24.6,-21.6,.35),-158)); B.dazu(leg(stapler('orange',False),(36.6,-23.,.35),100))
    for i,(x,y,d) in enumerate(((24.,-31.4,4),(30.4,-31.8,-5),(36.6,-31.,8),(24.2,-36.6,0),(30.4,-37.,3))): B.dazu(leg(stapel(i+2),(x,y,.35),d))
    B.dazu([s for i in range(5) for s in leg(palette(),(-15.6,-36.2,.35+i*.7),i*3)])
    # Ausfahrt: Pfosten mit gehobenen Schranken, Leitplanken
    for v in(-1,1): B.dazu(auf(43.6,v*12.2,.35,2.2,2.2,4.6,'stahl',farbe='gelb',bolzen=0)); B.dazu(leg(kiste((0,0,6.4),(.5,.7,12.8),'warn'),(43.6,v*12.2,3.8),x=-v*9)); B.dazu(kiste((43.6,v*12.2,5.1),(2.5,2.5,.3),'team'))
    for x in(29.,36.6): B.dazu(leg(sperre(7.),(x,-12.3,.35),90))
    for x,y in((-24.5,-11.8),(-36.,-11.8),(-36,10.)): B.dazu(poller(x,y,2.4))
    lampenmast(B,-42,22,19,-20); lampenmast(B,42.6,-17.6,18,160,1); lampenmast(B,18.6,-36.8,17,100); lampenmast(B,8,36.8,18,-90); lampenmast(B,-22.4,-19.4,17,60,1); B.lampe(2,-.6,.4,13); B.lampe(26,-.6,.4,11); B.lampe(4,-29,.5,9)
    # Schaden
    B.dazu(bresche((-32.,-20.15,5.),(0,1,0),2.2,1,.9),n='DE'); B.dazu(bresche((-37.4,-31.85,5.),(0,-1,0),2.6,2,.9),n='DE'); B.dazu(schutt(-34.6,-34.6,2.4,1.4,3),n='DE'); B.dazu(schutt(17,14,3.4,1.2,4),n='DE'); B.dazu(schutt(32,-27,2.4,.9,5),n='DE'); B.dazu(bresche((-7.,-29.,12.),(0,-.15,1),2.,6),n='DE')
    B.dazu(schutt(-22,-18.5,3.6,2.,7),n='E'); B.dazu(bresche((-33.,-25.6,16.15),(0,0,1),3.2,8),n='E'); B.dazu(schutt(8,-22,5,2.,9),n='E'); B.dazu(schutt(20,20,5.4,2.6,10),n='E'); B.dazu(schutt(-4,2,3.4,.8,12),n='E')
    B.sturz.update(st012=((-31.3,25.3,14),(14,12,-9),(2,-3,-1.)),st002=((0,0,0),(0,0,0),(0,0,0)),st312=((20.9,25.3,14),(-22,-16,12),(5,-2,-2.)),st301=((20.9,16,7),(9,10,18),(1,-5.5,-3.6)),neben1=((38.6,20,7.4),(12,8,-10),(-1,-2,-.4)),dach=((4,-37,.3),(0,1.5,-15),(0,0,-.6)),buero=((-42,-27.4,.3),(0,4,2.),(0,0,-.8)))
    B.rauch((-33,-26,16.),(3,16,8.),(6.,-29.,12.))
    # Bewegung: Container vom freien Platz heben, zwei Plaetze weiterfahren, ablassen, wieder zurueck (Kran 24 s, nahtlos)
    N=720; t=np.arange(N)/N; w_=lambda a,b:stufe(t,a,b); X1=x0-KX       # Ausgang: hoch ueber x=-13.9 (einfacher Stapel), abgesetzt wird auf dem freien Platz
    fahr=X1*(w_(.06,.34)-w_(.66,.94)); hub=-(hub0-7.-.45)*(w_(.38,.48)-w_(.54,.64)); kz=-4.*(w_(.03,.13)-w_(.24,.36)+w_(.66,.76)-w_(.87,.97))
    B.anim['A']=(N,{'KRAN':[('X',list(fahr))],'KATZE':[('Y',list(kz))],'HUB':[('Z',list(hub))],'SEIL':[('Z',list(hub))]}); B.masse=(46,40,30); return B
