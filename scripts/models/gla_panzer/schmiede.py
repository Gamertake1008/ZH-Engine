"""Panzerschmiede: grosse Montagehalle mit Portalkran, Hochofen, Schornsteinen und Schrott, je Fraktion eine eigene Fassung.
Ausfahrt nach +x. art: grund, gift, tarn, bombe"""
from teile import *; from platz import segel,pfosten,sandsaecke
def halle(x0,x1,ry,h,dach,wand,**k):
    """Halbtonne mit Spanten, vorn offen, innen hell erleuchtet"""
    S=[]; W=np.linspace(0,math.pi,17); f=lambda x,r:[(x,(ry-r)*math.cos(q),(h-r)*math.sin(q)**.72) for q in W]; X=np.linspace(x0,x1,6)
    for i,(a,b) in enumerate(zip(X,X[1:])): S.append(Stueck([f(a,0),f(b,0)],dach[i%len(dach)],((x0+x1)/2,0,0),**k))
    S.append(Stueck([f(x,1.2) for x in X],'dunkel',('gegen',(x0+x1)/2,0,4),dichte=.35)); S.append(Stueck([f(x1,0),f(x1,1.2)],'stahl',('dir',1,0,0)))
    for x in X[1:-1]: S.append(Stueck([f(x-.6,-.5),f(x+.6,-.5)],'rostplatte',((x0+x1)/2,0,0),dichte=.7))
    S.append(Stueck([f(x1+.2,-.6),f(x1-4.0,-.6)],'team',((x0+x1)/2,0,0))); S.append(Stueck([f(x1+.2,-.6),f(x1+.2,.6)],'team',('dir',1,0,0)))
    g=[(x0,0,0)]*len(W); S.append(Stueck([g,f(x0,0)],wand,('dir',-1,0,0),uv=('y','z'))); S.append(Stueck([[(x0+.5,0,0)]*len(W),[(q[0]+.5,q[1],q[2]) for q in f(x0,1.2)]],'dunkel',('dir',1,0,0),uv=('y','z'),dichte=.35)); return S
def kran(x,ry,h,**k):
    """Portalkran ueber der Ausfahrt mit haengendem Turm"""
    S=[]
    for v in(1,-1):
        for a in(-4,4): S+=rohr((x+a,v*ry,0),(x+a*.35,v*ry,h),.85,'stahl',8)
        for z in(8,16,24):
            q=1-.65*z/h; S+=rohr((x-4*q,v*ry,z),(x+4*q,v*ry,z),.35,'lauf',6,enden=False)
        S+=kiste((x,v*ry,.8),(12,4,1.6),'warn')
    for a in(-1.5,1.5): S+=kiste((x+a,0,h+.6),(1.1,2*ry+5,2.2),'warn',seiten='xXyYzZ')
    for y in np.linspace(-ry,ry,9): S+=kiste((x,y,h+.6),(3.2,.5,1.4),'stahl',seiten='yYZz',dichte=.6)
    S+=kiste((x,5,h+2.8),(5,6,2.6),'motor')+kiste((x,-ry+3,h-2.4),(4,4,4),'glas')+kiste((x,-ry+3,h-.2),(4.6,4.6,.6),'team')
    for a in(-1.8,1.8): S+=rohr((x+a,5,h),(x+a*.8,5,h-7),.14,'stahl',4,enden=False)
    return S
def turm(x,y,z,**k): return [dreh((x,y,z),(0,0,1),[(0,3.6),(.6,3.9),(3.0,3.0),(3.6,.4)],'sand',12,platten=2.4),scheibe((x,y,z),(0,0,-1),3.6,'dunkel',12)]+rohrz((x+2.6,y,z+1.6),(x+12,y,z+1.8),.55,1)
def rohbau(x,y):
    """halbfertiger Panzer in der Halle"""
    S=wanne([(-11,2.4,7,3.6,3.6),(6,2.4,7,3.6,3.6),(10.6,3.2,4.4,3.2,3.0)],'rostplatte')
    for v in(1,-1): S+=kette(v,(8.4,3.2,1.9),(-9.2,3.2,1.9),(-6.4,5.6,5,1.5),3.7,6.6,.65)
    S.append(scheibe((0,0,7.05),(0,0,1),2.8,'schwarz',12))
    for s in S: s.P=s.P+c((x,y,.4)); s.knochen='CHASSIS'; s.stil='kettenrand' if s.stil=='kette' else s.stil
    return S
def bau(art='grund'):
    gift,tarn,bomb=(art==q for q in('gift','tarn','bombe')); S=[]; wand=dict(grund='putz',gift='putzgruen',tarn='putzdunkel',bombe='putz')[art]; tuch=dict(grund='tuch',gift='tuchgruen',tarn='tarnnetz',bombe='tuchrot')[art]; bod=dict(gift='bodengift',tarn='boden_dunkel').get(art,'boden')
    S.append(viereck((-56,-50,.12),(56,-50,.12),(56,50,.12),(-56,50,.12),bod,(0,0,1),dichte=.55)); S.append(viereck((-44,-24,.3),(56,-24,.3),(56,24,.3),(-44,24,.3),'piste',(0,0,1),dichte=.6))
    H=26 if tarn else 34; S+=halle(-46,12,30,H,('wellblech','rostplatte','wellblech','graugruen') if not tarn else ('graugruen','wellblech'),wand)
    S+=kiste((-46.3,0,9),(1,15,18),'wellblech',seiten='xyYZ')+kiste((-46.6,0,18.6),(1.4,17,1.4),'warn',seiten='xyYZ')
    for v in(1,-1): S+=kiste((-46.2,v*14,17),(.4,5,4),'schwarz',seiten='x'); S+=kiste((9,v*31.4,5),(9,3.4,10),wand)+kiste((9,v*31.4,10.4),(9.8,4.2,1.0),'team')
    S+=rohbau(-24,0)
    for v in(1,-1): S+=kiste((-20,v*20,2),(26,3,.5),'bohlen')+[q for i in range(4) for q in rohr((-31+7.4*i,v*20,0),(-31+7.4*i,v*20,1.8),.3,'stahl',5,enden=False)]; S+=kiste((-26,v*20,3.2),(3,2.4,2),'motor')+kiste((-15,v*20,3.0),(4,2.0,1.4),'kistenholz')
    if not tarn: S+=kran(30,27,30)+turm(29,5,19)
    # Giesserei an der rechten Seite
    if not tarn:
        S+=kiste((-28,-40,8),(32,17,16),wand)+kiste((-28,-40,16.6),(33,18,1.2),'team',seiten='xXyY')+[viereck((-44,-48,16.9),(-12,-48,16.9),(-12,-32,16.9),(-44,-32,16.9),'lehm',(0,0,1))]
        S+=kiste((-11.9,-40,5.4),(.4,9,8),'glut',seiten='X')+kiste((-11.6,-40,10),(.8,11,1.2),'stahl',seiten='XyYZz')
        for x in(-36,-28,-20): S+=kiste((x,-48.6,9),(3.4,.3,4),'schwarz',seiten='y')
        for x,r,h in((-37,2.9,46),(-26,2.5,38)):
            S.append(dreh((x,-41,16),(0,0,1),[(0,r*1.25),(h*.34,r*1.1),(h-16,r*.86)],'ziegel' if not gift else 'gifttank',14)); S.append(dreh((x,-41,h-1.6),(0,0,1),[(0,r*1.0),(2,r*1.0)],'warn',14)); S.append(scheibe((x,-41,h+.2),(0,0,1),r*.8,'schwarz',14))
            for q in(.35,.7): S.append(dreh((x,-41,16+(h-16)*q),(0,0,1),[(0,r*1.16),(.8,r*1.12)],'stahl',14))
        S.append(dreh((-4,-40,0),(0,0,1),[(0,6.0),(9,5.4),(13,3.2),(17,2.8)],'rostplatte',14)); S.append(scheibe((-4,-40,17),(0,0,1),2.7,'glut',14)); S+=rohr((-4,-40,11.5),(-14,-40,14),1.1,'stahl',9)+rohr((1.5,-40,3),(9,-38,1.2),.9,'glut',8)+kiste((11,-37.6,1.0),(7,5,2),'rostplatte',stile={'Z':'glut'})
    # Lager an der linken Seite: Ketten, Raeder, Rohre, Schrott
    for i in range(3): S+=[dreh((-38+7*i,40,0),(0,0,1),[(0,3.0),(4.4,3.0)],'kettenrand',14),scheibe((-38+7*i,40,4.4),(0,0,1),3.0,'rolle',14)]
    S+=[dreh((-34.5+7*i,40,4.4),(0,0,1),[(0,2.8),(3.8,2.8)],'kettenrand',14) for i in range(2)]+[scheibe((-34.5+7*i,40,8.2),(0,0,1),2.8,'rolle',14) for i in range(2)]
    for i,(y,z) in enumerate(((36,1.0),(38.2,1.0),(40.4,1.0),(37.1,2.8),(39.3,2.8))): S+=rohr((-14,y,z),(8,y,z),.95,'lauf',9)
    for x in(-10,4): S+=kiste((x,38,.4),(.8,9,.8),'bohlen',dichte=.6)
    for i,(x,y,g,a) in enumerate(((14,41,4.4,10),(19,40,3.8,-14),(16,40.5,3,30),(22,44,3.4,5))): S+=kiste((x,y,g/2+(4.2 if i==2 else 0)),(g,g,g),'kistenholz',dreh_=a)
    F=dict(gift=('fassgruen',),bombe=('fassrot','fass')).get(art,('fass','fassrot','fassblau')); [S.extend(fass((x,y,1.75),(0,0,1),1.12,3.4,F[i%len(F)],10,dichte=.8)) for i,(x,y) in enumerate(((42,-34),(44.6,-34.6),(43.2,-31.6),(47,-33),(42,36),(44.8,35)))]
    S+=turm(40,-41,.5)[:3]+[q for q in wanne([(-7,0,4,2.4,2.4),(7,0,3,2.4,2.0)],'rostplatte',cy=-42) if not setattr(q,'P',q.P+c((22,0,0)))]
    S+=segel((-46,31,15),(-8,31,13),(-8,47,9),(-46,47,10),tuch,1.2); 
    for x in(-46,-27,-8): S+=pfosten(x,47,0,10)
    for v in(1,-1): S+=sandsaecke([(36,v*48),(54,v*48),(54,v*34)],h=3)
    S+=rohr((53,29,0),(53,29,15),.3,'stahl',6)+kiste((53,29,15.4),(2,2,.8),'stahl')+[scheibe((53,29,14.9),(0,0,-1),.9,'glut',8)]+rohr((53,-29,0),(53,-29,15),.3,'stahl',6)+kiste((53,-29,15.4),(2,2,.8),'stahl')+[scheibe((53,-29,14.9),(0,0,-1),.9,'glut',8)]
    if gift:
        for x,y,r,h in((26,-42,5,18),(-49.5,-26,4.2,20),(-49.5,26,4.2,24)): 
            S.append(dreh((x,y,.6),(0,0,1),[(0,r*.92),(.5,r),(h,r),(h+r*.45,r*.55),(h+r*.55,.3)],'gifttank',16)); S.append(dreh((x,y,h*.6),(0,0,1),[(0,r*1.06),(.8,r*1.06)],'stahl',16))
        S+=rohr((-49,-26,22),(-37,-40,24),.6,'gasrohr',8)+rohr((-49,26,24),(-36,20,27),.6,'gasrohr',8)+rohr((26,-37,8),(26,-27,8),.6,'gift',8)
        S+=kiste((30,40,1.2),(14,12,2.4),'putzgruen',seiten='xXyY')+[viereck((23.6,34.6,2.0),(36.4,34.6,2.0),(36.4,45.4,2.0),(23.6,45.4,2.0),'gift',(0,0,1))]+kiste((30,33.8,2.5),(15,1,.5),'warn')+kiste((30,46.2,2.5),(15,1,.5),'warn')+kiste((22.8,40,2.5),(1,13,.5),'warn')+kiste((37.2,40,2.5),(1,13,.5),'warn')
        for x in(-34,-22,-10): S.append(dreh((x,0,H-.4),(0,0,1),[(0,2.0),(3,2.0),(3,2.9),(4.2,2.9),(5,.3)],'stahl',10))
    if bomb:
        for i in range(4): S+=bombe((-32+9*i,-6,H+.6),(0,1,0),12,1.7)
        for i in range(3):
            for j in range(3-i): S+=kiste((26+4.2*j+2.1*i,41,1.5+2.9*i),(3.9,6,2.8),'sprengstoff',dreh_=3*(j-i))
        S+=bombe((25,-41,2.4),(1,.1,0),17,2.6)+kiste((30,-40.6,.4),(2,6,.8),'bohlen')+kiste((36,-39.8,.4),(2,6,.8),'bohlen')
        for v in(1,-1): S+=kiste((12.6,v*27.4,6),(1,5,12),'warn'); S+=[dreh((14,v*(24.6+2*i),1.6+3*i),(1,0,.1),[(0,.6),(3.4,.04)],'zahn',6) for i in range(3)]
    if tarn:
        rng=np.random.default_rng(4); f=lambda x,q:(x+rng.uniform(-.8,.8),q*36,max(.3,(H+3.5)*(1-abs(q)**2.6)+rng.uniform(-.6,.6))); G=[[f(x,q) for q in np.linspace(-1,1,13)] for x in(-49,-36,-24,-12,0,9)]
        S+=[Stueck(G,'tarnnetz',(-18,0,-30)),Stueck(c(G)-(0,0,.15),'tarnnetz',('gegen',-18,0,-30),dichte=.4)]; S+=segel((13,-29,20),(38,-27,15),(38,27,15),(13,29,20),'tarnnetz',1.6,8)
        for v in(1,-1): S+=pfosten(38,v*27,0,15.2)+pfosten(25,v*28,0,17); S+=kiste((-20,v*34.6,3),(50,7,6),'lehm',seiten='xXyYZ',dichte=.6)
        S+=kiste((-26,-42,4),(30,12,8),'putzdunkel',seiten='xXyYZ')+kiste((-26,-42,8.5),(31,13,1.2),'team',seiten='xXyYZ')+kiste((-10.9,-42,3.6),(.3,7,4),'glut',seiten='X'); S+=segel((-44,-50,11),(-6,-50,9),(-6,-35,12),(-44,-35,13),'tarnnetz',1.4,6)
        for x in(-44,-6): S+=pfosten(x,-50,0,10.6)
        for x in(-34,-30): S+=rohr((x,-42,9),(x,-42,17),.9,'stahl',8)
        for y,h in((-30,34),(30,38)): S+=rohr((-44,y,0),(-44,y,h),.22,'stahl',5)+[q for i in range(3) for q in rohr((-46.4+.5*i,y,h-2-2*i),(-41.6-.5*i,y,h-2-2*i),.1,'stahl',4)]
        S+=kiste((30,36,2),(10,8,4),'kistenholz')+turm(24,-40,.4)
    K=dict(SMOKE01=(-37,-41,48 if not tarn else 18),SMOKE02=(-26,-41,40 if not tarn else 16),SMOKE03=(-20,0,H),FIRE01=(-4,-40,18 if not tarn else 9),FIRE02=(-10,10,H*.8),SPARK01=(-20,0,9))
    return S,K
def lichter(S):
    F=[s for s in S if s.stil in('schwarz','glut','glas') or s.stil=='gift' and np.ptp(s.P[...,2])<.05]; W=(255,176,84); O=[(12,0,.6,24,W),(53,29,.6,13,W),(53,-29,.6,13,W),(-8,-40,.6,17,(255,120,40))]
    if any(s.stil=='gift' for s in F): O.append((30,40,2.4,13,(90,255,60)))
    return F,O
