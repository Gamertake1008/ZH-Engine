from form import *
def beide(G,stil,**k): return [Stueck(G,stil,('dir',0,0,v) if k.get('hoch',1) else ('dir',0,v,0),**{a:b for a,b in k.items() if a!='hoch'}) for v in(1,-1)]
def segel(a,b,c,d,stil,durch=1.2,n=5,**k):
    """Tuch zwischen vier Ecken, haengt durch"""
    a,b,c,d=(np.array(q,float) for q in(a,b,c,d)); G=[]
    for i in range(n+1):
        s=i/n; G.append([(a*(1-s)+b*s)*(1-t)+(d*(1-s)+c*s)*t-(0,0,durch*16*s*(1-s)*t*(1-t)) for t in np.linspace(0,1,n+1)])
    return beide(G,stil,**k)
def pfosten(x,y,z0,z1,r=.35,stil='pfosten'): return rohr((x,y,z0),(x+.15,y,z1),r,stil,6)
def sandsaecke(P,h=2.6,b=2.2,**k):
    O=[]
    for (x0,y0),(x1,y1) in zip(P,P[1:]):
        d=np.array((x1-x0,y1-y0,0.)); L=np.linalg.norm(d); d/=L; q=np.array((-d[1],d[0],0)); G=[]
        for s in(0,1): G.append([np.array((x0,y0,0))+d*L*s+q*b/2*u+(0,0,h*v) for u,v in((-1,0),(-.95,.55),(-.6,1),(.6,1),(.95,.55),(1,0))])
        O.append(Stueck(G,'sandsack',tuple(np.array(((x0+x1)/2,(y0+y1)/2,0.))),**k)); 
        for s,v in((0,-1),(1,1)): g=G[s]; O.append(Stueck([[g[0],g[5]],[g[1],g[4]],[g[2],g[3]]],'sandsack',('dir',*(d*v)),**k))
    return O
def bogenhangar(x0,x1,cy,ry,h,dach,wand,**k):
    """Wellblech-Halbtonne, vorn offen"""
    S=[]; W=np.linspace(0,math.pi,15); f=lambda x,r:[(x,cy+(ry-r)*math.cos(w_),(h-r)*math.sin(w_)**.85) for w_ in W]; X=np.linspace(x0,x1,5)
    S.append(Stueck([f(x,0) for x in X],dach,((x0+x1)/2,cy,0),**k)); S.append(Stueck([f(x,.9) for x in X],'dunkel',('gegen',(x0+x1)/2,cy,3),dichte=.4)); S.append(Stueck([f(x1,0),f(x1,.9)],'stahl',('dir',1,0,0)))
    S.append(Stueck([f(x1+.0,-.35),f(x1-2.6,-.35)],'team',((x0+x1)/2,cy,0))); S.append(Stueck([f(x1,-.35),f(x1,.0)],'team',('dir',1,0,0)))
    g=[(x0,cy,0)]*len(W); S.append(Stueck([g,f(x0,0)],wand,('dir',-1,0,0),uv=('y','z'))); S.append(Stueck([[(x0+.4,cy,0)]*len(W),[(q[0]+.4,q[1],q[2]) for q in f(x0,.9)]],'dunkel',('dir',1,0,0),uv=('y','z'),dichte=.4)); return S
def kastenhangar(x0,x1,cy,b,h,wand,dach,**k):
    S=[]; mx=(x0+x1)/2; L=x1-x0
    for v in(1,-1): S+=kiste((mx,cy+v*(b/2-.9),h/2),(L,1.8,h),wand,seiten='xXyY')
    S+=kiste((x0+.9,cy,h/2),(1.8,b-3.6,h),wand,seiten='xX'); S+=kiste((x1-1.2,cy,h-1.6),(2.4,b-3.6,3.2),wand,seiten='xXz')
    S.append(viereck((x0+1,cy-b/2+1,h-.7),(x1-1,cy-b/2+1,h-.7),(x1-1,cy+b/2-1,h-1.1),(x0+1,cy+b/2-1,h-1.1),dach,(0,0,1))); S.append(viereck((x0+1,cy-b/2+1,h-1.6),(x1-1,cy-b/2+1,h-1.6),(x1-1,cy+b/2-1,h-1.6),(x0+1,cy+b/2-1,h-1.6),'dunkel',(0,0,-1),dichte=.4))
    for v in(1,-1): S+=kiste((mx,cy+v*(b/2-.7),h+.5),(L+.4,1.7,1.),'team',seiten='xXyYZ')
    S+=kiste((x1-.8,cy,h+.5),(1.7,b-3,1.),'team',seiten='xXZ'); S+=kiste((x1+.06,cy,h-1.0),(.14,b-.4,1.3),'kacheln',seiten='XzZ')
    for y in(cy-b*.28,cy+b*.02,cy+b*.3): S+=kiste((x0-.05,y,h*.55),(.12,1.4,3.2),'schwarz',seiten='x')
    return S
def bau(art='grund'):
    """Flugplatz: zwei Pisten, vier Hangars, Turm. art: grund, gift, tarn, bombe"""
    gift,tarn,bomb=(art==q for q in('gift','tarn','bombe')); S=[]; rng=np.random.default_rng(11)
    wand=dict(grund='putz',gift='putzgruen',tarn='putzdunkel',bombe='putz')[art]; tuch=dict(grund='tuch',gift='tuchgruen',tarn='tuchgrau',bombe='tuchrot')[art]; YP=42; HK,HB=25.6,59.2   # Mitte der Lehm- und der Bogenhangars
    # Boden und Pisten
    S.append(viereck((-98,-79,.12),(26,-79,.12),(26,79,.12),(-98,79,.12),dict(gift='bodengift',tarn='boden_dunkel').get(art,'boden'),(0,0,1),dichte=.55))
    S.append(viereck((26,-20,.12),(80,-20,.12),(80,20,.12),(26,20,.12),dict(gift='bodengift',tarn='boden_dunkel').get(art,'boden'),(0,0,1),dichte=.55))
    for v in(1,-1): S.append(viereck((-50,v*YP-13,.3),(98,v*YP-13,.3),(98,v*YP+13,.3),(-50,v*YP+13,.3),'piste',(0,0,1),dichte=.6)); S+=kiste((98.4,v*YP,.3),(.8,26,.6),'lehm',seiten='xXyYZ',dichte=.5)
    # Hangars
    dach='tarnblech' if False else 'wellblech'
    for v in(1,-1): S+=bogenhangar(-95,-55,v*HB,16,16,dach,wand); S+=kastenhangar(-95,-56,v*HK,32,14.5,wand,'wellblech')
    for v in(1,-1):      # Vordach aus Stoff an den Lehmhangars
        y=v*HK
        if not tarn: S+=segel((-56,y-13.6,14),(-46,y-15,12),(-46,y+15,12),(-56,y+13.6,14),tuch,.8)
        if not tarn: S+=pfosten(-46,y-15,0,12.2)+pfosten(-46,y+15,0,12.2)
    # Turm in der Mitte
    if not tarn:
        S+=kiste((-70,0,9),(17,17,18),wand); S+=kiste((-70,0,18.6),(18,18,1.4),'team',seiten='xXyY'); S+=kiste((-70,0,17.2),(17.3,17.3,1.5),'kacheln',seiten='xXyY',dichte=.9); S.append(viereck((-78,-8,19.1),(-62,-8,19.1),(-62,8,19.1),(-78,8,19.1),'lehm',(0,0,1)))
        S+=kiste((-72,0,29),(10,10,20),wand); S+=kiste((-72,0,39.4),(12.6,12.6,1.0),'bohlen')
        for a in(-5.6,5.6):
            for b in(-5.6,5.6): S+=pfosten(-72+a,b,39.5,46.4,.32)
        S+=kiste((-72,0,41.6),(11.6,11.6,3.0),'bohlen',seiten='xXyY'); S+=kiste((-72,0,44.4),(8.8,8.8,2.6),'glas',seiten='xXyY',rahmen=(0,.33,.66,1),loecher=1)
        for v in((1,1),(1,-1),(-1,1),(-1,-1)): pass
        P=lambda x,y,z:(-72+x*8,y*8,z); O=(-72,0,51.2); E=[P(1,-1,46),P(1,1,46),P(-1,1,46),P(-1,-1,46)]
        for i in range(4): a,b=E[i],E[(i+1)%4]; m=np.array(a)+np.array(b)-2*np.array(O); S+=beide([[a,O],[b,O]],tuch)
        S+=rohr((-72,0,50),(-72,0,60),.16,'stahl',5); S+=kiste((-70.8,0,58.2),(2.6,.1,1.9),'team'); S+=kiste((-61.4,0,4.6),(.3,4.4,9),'bohlen',seiten='XyYZ')
        for y in(-5.5,5.5): S+=kiste((-61.45,y,11),(.12,1.6,3.6),'schwarz',seiten='X')
        for z in(26,33): S+=kiste((-66.95,1.8,z),(.12,1.5,2.8),'schwarz',seiten='X'); S+=kiste((-72,5.05,z),(1.5,.12,2.8),'schwarz',seiten='Y'); S+=kiste((-72,-5.05,z),(1.5,.12,2.8),'schwarz',seiten='y')
        S.append(dreh((-65,-4.5,21.2),(.5,-.25,.55),[(0,.4),(.3,2.0),(1.1,3.0)],'gitter',12)); S.append(dreh((-65,-4.5,21.2),(.5,-.25,.55),[(0.05,.3),(.35,1.9),(1.1,2.95)],'grau',12,ref='innen')); S+=rohr((-65.6,-4.2,19),(-65,-4.5,21.3),.3,'stahl',6)
    # Werkstatt-Ecke zwischen Turm und Landeplatz
    if not tarn: S+=segel((-60,-10,9.6),(-44,-11,8),(-44,7,8.4),(-60,8,10),dict(bombe='tuchrot',gift='tuchgruen').get(art,'tuch'),1.6); S+=pfosten(-44,-10.8,0,8.4)+pfosten(-44,6.8,0,8.8)
    for x,y,g,a in((-52,-5,3.2,12),(-52,-1.4,2.6,-8),(-51.6,-4.6,2.2,30)): S+=kiste((x,y,g/2+(3.2 if g==2.2 else 0)),(g,g,g),'kistenholz',dreh_=a,seiten='xXyYZ')
    FS=dict(gift=('fassgruen',),bombe=('fassrot','fass')).get(art,('fass','fassrot','fassblau','fassgruen'))
    for i,(x,y) in enumerate(((-34,-9.4),(-31.6,-9.8),(-32.8,-7.4),(-29.2,-9.6),(-34,9.4),(-31.4,9.8),(-20,9.6),(-49,4),(-47,5.6),(-17.6,9.2))): S+=fass((x,y,1.75),(0,0,1),1.12,3.4,FS[i%len(FS)],10,dichte=.8)
    S+=fass((-22,-10.2,1.2),(1,.3,0),1.12,3.4,FS[0],10,dichte=.8)
    # Hubschrauber-Landeplatz
    L=(55,0); S.append(scheibe((L[0],L[1],.55),(0,0,1),17,'landekreis',28,dichte=.8)); S.append(dreh((L[0],L[1],.1),(0,0,1),[(0,17.6),(.45,17)],'lehm',28,dichte=.5))
    # Reifen und Tonnen als Pistenlichter
    for v in(1,-1):
        for i,x in enumerate((-8,20,48,76,97)):
            for q in(1,-1):
                y=v*YP+q*14.2
                if (i+(q>0))%2: S.append(dreh((x,y,.1),(0,0,1),[(0,1.4),(.3,1.75),(.9,1.75),(1.2,1.4)],'reifen',10,dichte=.6)); S.append(scheibe((x,y,1.25),(0,0,1),1.4,'felge',10,dichte=.6))
                else: S.append(dreh((x,y,0),(0,0,1),[(0,.95),(2.2,.95)],'fassrot' if not gift else 'fassgruen',9,dichte=.7,zeichen=0)); S.append(scheibe((x,y,2.1),(0,0,1),.95,'gift' if gift else 'glut',9,dichte=.6))
    # Schutzwaelle
    for v in(1,-1): S+=sandsaecke([(-46,v*9.6),(-38,v*12.2),(-28,v*12.2)]); S+=sandsaecke([(24,v*22),(24,v*13)]); S+=sandsaecke([(-97,v*77.6),(-70,v*77.6)],h=3.4)
    # Windsack
    S+=rohr((82,16,0),(82,16,13),.2,'stahl',6); S.append(dreh((82,16,12.4),(-.9,.25,-.25),[(0,.95),(2.6,.75),(5.2,.4)],'team',8)); S.append(dreh((82,16,12.4),(-.9,.25,-.25),[(0,.9),(5.2,.35)],'dunkel',8,ref='innen',dichte=.3))
    if gift:   # ---------------- Toxin: Tanks, Rohre, Becken
        for i,(x,y,r,h) in enumerate(((-84,-6.2,5.0,19),(-84,6.2,5.0,24),(-41,-9,3.0,11),(-41,9,3.0,11),(-26,0,4.2,15))):
            S.append(dreh((x,y,1.2),(0,0,1),[(0,r*.92),(.5,r),(h,r),(h+r*.45,r*.55),(h+r*.55,.3)],'gifttank',16)); 
            for a in range(4): q=math.radians(45+90*a); S+=rohr((x+r*.95*math.cos(q),y+r*.95*math.sin(q),0),(x+r*.9*math.cos(q),y+r*.9*math.sin(q),3),.35,'stahl',5,enden=False)
        for a,b,r in(((-26,0,17),(-41,-9,12.8),.5),((-26,0,17),(-41,9,12.8),.5),((-41,-9,9),(-56,-12,12.5),.45),((-41,9,9),(-56,12,12.5),.45),((-26,0,4),(38,0,1.6),.45)): S+=rohr(a,b,r,'gifttank' if r>.45 else 'stahl',8,dichte=.8)
        S+=kiste((2,0,1.1),(24,15,2.2),'putzgruen',seiten='xXyY'); S.append(viereck((-9,-6.6,1.9),(13,-6.6,1.9),(13,6.6,1.9),(-9,6.6,1.9),'gift',(0,0,1)))
        for q in((2,7,2.3,24,1.0),(2,-7,2.3,24,1.0)): S+=kiste((q[0],q[1],q[2]),(q[3],q[4],.5),'warn',seiten='xXyYZ')
        for q in(-10.2,14.2): S+=kiste((q,0,2.3),(1,15,.5),'warn',seiten='xXyYZ')
        for v in(1,-1):
            S+=kiste((-75,v*HK,16.2),(9,7,3.4),'grau',platten=4); S.append(dreh((-66,v*HK,14),(0,0,1),[(0,1.9),(4.5,1.9),(5.2,1.2)],'gifttank',10))
            for x in(-88,-74,-62): S.append(dreh((x,v*HB,15.2),(0,0,1),[(0,1.0),(2.4,1.0),(2.4,1.7),(3.1,1.7),(3.6,.2)],'stahl',8))
    if bomb:   # ---------------- Demolition: Bombenlager, Kran, Splitterwaende
        def bombe(m,ax,r,l):
            m,ax=np.array(m,float),np.array(ax,float); ax/=np.linalg.norm(ax); o=m-ax*l/2; O=[dreh(o,ax,[(0,r*.45),(l*.12,r*.62),(l*.34,r),(l*.72,r),(l*.9,r*.6),(l,.05)],'bombe',12)]; h=np.array([0,0,1.]) if abs(ax[2])<.9 else np.array([1.,0,0]); e=np.cross(h,ax); e/=np.linalg.norm(e); f=np.cross(ax,e)
            for a in(45,135,225,315):
                q=math.cos(math.radians(a))*e+math.sin(math.radians(a))*f; n=np.cross(ax,q)
                for s in(1,-1): O.append(viereck(o+ax*l*.24+q*r*.5,o-ax*l*.03+q*r*.4,o-ax*l*.05+q*r*1.25,o+ax*l*.1+q*r*1.25,'oliv',n*s,dichte=.7,flicken=0))
            return O
        for i in range(5): S+=bombe((-14+6.2*i,-3.4,2.0),(0,1,0),1.55,9.5)
        for i in range(4): S+=bombe((-10.9+6.2*i,-3.4,4.7),(0,1,0),1.55,9.5)
        for y in(-6.2,-.6): S+=kiste((-1.6,y,.45),(30,.7,.7),'bohlen',dichte=.6)
        for i in range(3):
            for j in range(3-i): S+=kiste((-15+j*3.4+i*1.7,11,1.2+2.1*i),(3.1,4.6,2.0),'sprengstoff',dreh_=3*(j-i))
        # Kran mit Riesenbombe
        S+=kiste((8,11,1.2),(8,7,2.4),'warn'); S+=rohr((8,11,2.4),(8,11,24),.9,'stahl',8); S+=rohr((4,11,23.4),(30,3,27),.6,'lauf',6); S+=rohr((8,11,14),(18,7.9,25.2),.35,'stahl',5); S+=rohr((27.5,3.8,26.6),(27.5,3.8,16),.14,'stahl',4,enden=False); S+=bombe((27.5,3.8,9.6),(0,0,-1),2.9,13); S+=kiste((3.4,12.1,22.4),(3.4,3,3),'grau')
        for v in(1,-1):
            S+=kiste((-53,v*42.45,4),(6,1.8,8),'russwand',seiten='xXyYZ'); S+=kiste((-53,v*42.45,8.2),(6.3,2.1,.7),'warn')
            S+=kiste((-55.7,v*HK,10.1),(.5,28.2,1.0),'warn',seiten='XzZ')
            for i in range(3): S+=bombe((-90+9*i,v*HK,15.4),(0,1,0),1.4,9)
        S.append(viereck((-62,-3.2,22.6),(-62,3.2,22.6),(-62,3.2,27),(-62,-3.2,27),'warn',(1,0,0)))
    if tarn:   # ---------------- Stealth: flach, eingegraben, unter Netzen
        for v in(1,-1):
            y=v*HB; G=[]
            for x in(-97,-86,-75,-64,-58):       # Netz ueber dem Bogenhangar
                h=1; G.append([(x+rng.uniform(-.8,.8),y+q*19,max(.2,18.2*h*(1-abs(q)**2.4)+rng.uniform(-.5,.5))) for q in np.linspace(-1,1,11)])
            S.append(Stueck(G,'tarnnetz',(-75,y,-20))); S.append(Stueck(np.array(G)-(0,0,.12),'tarnnetz',('gegen',-75,y,-20),dichte=.4))
            y=v*HK; S+=segel((-97,y-16.4,16.6),(-60,y-16.2,16.4),(-60,y+16.2,16.8),(-97,y+16.4,16.9),'tarnnetz',-1.8,7); S+=segel((-55.6,y-15.6,13.6),(-45,y-15.6,12),(-45,y+15.6,12.4),(-55.6,y+15.6,13.6),'tarnnetz',.7,5)
            for x in(-45,): S+=pfosten(x,y-15.4,0,12.2)+pfosten(x,y+15.4,0,12.6)
            for a in(-96,-61):
                for b in(-15.4,15.4): S+=pfosten(a,y+b,14,16.8)
            for a in(-1,1): S+=kiste((-76,v*HB+a*17.2,2.6),(40,3.2,5.2),'lehm',seiten='xXyYZ',dichte=.6)
            S+=kiste((-20,v*12.0,1.2),(3,6,2.4),'putzdunkel',seiten='xXyYZ')
        # flacher Bunker statt Turm, Antennen, Horchschirme
        S+=kiste((-72,0,4),(26,21,8),'putzdunkel',seiten='xXyYZ'); S+=kiste((-72,0,8.5),(27,22,1.2),'team',seiten='xXyY'); S.append(viereck((-85,-10.6,8.9),(-59,-10.6,8.9),(-59,10.6,8.9),(-85,10.6,8.9),'lehm',(0,0,1)))
        S+=kiste((-58.9,0,5.6),(.2,15,1.7),'schwarz',seiten='X'); S+=kiste((-58.8,-0,2.0),(.2,3.6,4),'bohlen',seiten='X'); S+=segel((-86,-11.5,11.4),(-52,-12.5,9.6),(-52,12.5,9.2),(-86,11.5,12),'tarnnetz',-2.4,7); 
        for a,b in((-86,-11.4),(-86,11.4),(-52,-12.4),(-52,12.4)): S+=pfosten(a,b,0,10.6)
        for x,y,h in((-80,7,27),(-79,-7,24)): S+=rohr((x,y,8),(x,y,h),.2,'stahl',5); [S.extend(rohr((x-2.2+.5*i,y,h-2-2*i),(x+2.2-.5*i,y,h-2-2*i),.09,'stahl',4)) for i in range(3)]
        for v in(1,-1): c=(-18,v*4.8,3.2); S+=rohr((-18,v*4.8,0),c,.4,'stahl',6); S.append(dreh(c,(.7,v*.2,.7),[(0,.5),(.5,2.5),(1.6,3.8)],'graugruen',14,platten=2.5)); S.append(dreh(c,(.7,v*.2,.7),[(.08,.4),(.55,2.4),(1.6,3.7)],'gitter',14,ref='innen'))
        S+=segel((-34,-9.4,9),(-8,-10,8),(-8,10,8.6),(-34,9.4,9.4),'tarnnetz',1.2,6)
        for a,b in((-34,-9.4),(-34,9.4),(-8,-10),(-8,10)): S+=pfosten(a,b,0,9.2)
    # Knochen: Park..Han = im Hangar gebaut, Parking = Stellplatz davor im Freien, Prep/Start/End = Rollbahn
    K={}
    for r,v in((1,-1),(2,1)):
        for p,y,x,x2 in((1,30,-29,-4),(2,61,-38,-14)): K[f'RUNWAY{r}PARK{p}HAN']=(-76,v*(HK if p==1 else HB),0); K[f'RUNWAY{r}PARKING{p}']=(x,v*y,0); K[f'RUNWAY{r}PREP{p}']=(x2,v*YP,0)
        K[f'RUNWAYSTART{r}']=(2,v*YP,0); K[f'RUNWAYEND{r}']=(94,v*YP,0)
    K['HELIPARK01']=(L[0],L[1],.6); K['SMOKE01']=(-72,0,20); K['SMOKE02']=(-75,-HK,14); K['SMOKE03']=(-75,HB,15)
    return S,K
def lichter(S):
    """Nacht: erleuchtete Fenster und Lampen (leuchten selbst) und Lichtscheine am Boden (x,y,z,Radius,Farbe)"""
    F=[s for s in S if s.stil in('schwarz','glut','glas') or s.stil=='gift' and np.ptp(s.P[...,2])<.05 and np.ptp(s.P[...,0])<3]
    W=(255,176,84); O=[(-50,v*y,.5,17,W) for v in(1,-1) for y in(25.6,59.2)]+[(-52,0,.5,14,W),(55,0,.8,20,(255,206,120))]
    for s in F:
        if s.stil in('glut','gift') and np.ptp(s.P[...,2])<.05: c=s.P.reshape(-1,3).mean(0); O.append((c[0],c[1],.7,7.5,(255,120,40) if s.stil=='glut' else (90,255,60)))
    return F,O
