"""Fassungen je Unterfraktion: andere Farben, andere Teile. Name '<modell>+<gift|tarn|bombe>'."""
import importlib,form; from form import *
PAL=dict(gift=dict(sand=(150,158,90),hell=(186,186,118),oliv=(84,112,54),graugruen=(98,134,86),braun=(90,88,46),grau=(128,136,116)),
         tarn=dict(sand=(96,95,76),hell=(120,114,90),oliv=(58,65,46),graugruen=(72,80,66),braun=(70,58,42),grau=(92,94,90)),
         bombe=dict(sand=(190,136,82),hell=(210,176,120),oliv=(124,64,42),graugruen=(142,112,90),braun=(118,60,36)))
TAUSCH=dict(gift=dict(sprengkopf='giftkopf',fassrot='fassgruen',fass='fassgruen',fassblau='fassgruen',sprengstoff='gifttank'),
            tarn=dict(wellblech='tarnnetz',sprengstoff='sandsack',sprengkopf='nachtkopf',fassrot='fassdunkel',fass='fassdunkel',fassgruen='fassdunkel',fassblau='fassdunkel'),
            bombe=dict(wellblech='warn',fassgruen='fassrot',fassblau='fass'))
def tank(o,l,r): return [dreh(o,(1,0,0),[(0,r*.3),(r*.35,r),(l-r*.35,r),(l,r*.3)],'gifttank',12)]
def bombe(o,l,r): return [dreh(o,(1,0,0),[(0,r*.4),(l*.12,r),(l*.7,r),(l*.9,r*.55),(l,.03)],'bombe',11)]
def netz_(f,na=6,nb=6): return [Stueck([[f(a,b) for b in np.linspace(0,1,nb)] for a in np.linspace(0,1,na)],'tarnnetz',('dir',0,0,1))]
def buendel(x,y,z,w=2.2,d=0): return kiste((x,y,z),(w,1.15,.8),'sprengstoff',dreh_=d)+kiste((x,y,z+.02),(.16,1.3,.95),'dunkel',seiten='xXyYZ',dichte=.6)
def dazu(n,f):
    S=[]; w_=lambda a,b:.12*math.sin(a*9+b*7)
    if n=='jaeger':
        if f=='gift':
            for v in(1,-1): S+=tank((-6.4,v*2.55,5.1),6.4,.85); S+=rohr((-1,v*2.5,5.8),(3.6,v*1.6,5.4),.12,'gift',5)
        if f=='tarn':
            for v in(1,-1): S+=netz_(lambda a,b:(2.0-a*8.2-b*2.4,v*(2.2+b*5.0),3.65-.05*(2.2+b*5)+.25*(1-b)+w_(a,b)))
        if f=='bombe':
            S+=buendel(1.2,0,6.0)+buendel(-1.4,0,5.8,d=5)+buendel(-4.0,0,5.45,d=-4)
            for v in(1,-1): S+=bombe((-2.0,v*2.6,1.15),5.2,.55)
    if n=='bomber':
        if f=='gift':
            for v in(1,-1): S+=tank((-1.6,v*1.55,8.6),10.4,1.35); S+=rohr((3,v*1.6,9.8),(3,v*3.6,7.6),.2,'gift',6); S+=tank((-1.2,v*14.4,5.7),6.4,.95); S+=kiste((1.8,v*14.4,7.0),(2,.3,1),'dunkel',seiten='xXyY')
            S+=kiste((4.0,0,9.9),(1.4,4.6,.3),'warn')
        if f=='tarn':
            for v in(1,-1): S+=netz_(lambda a,b:(6.2-a*8.6,v*(2.4+b*15.2),8.35+.03*(2.4+b*15.2)+.22*math.sin(a*3.1)+w_(a,b)),6,9)
            S+=netz_(lambda a,b:(-6.8-a*10.5,(b-.5)*(5.0-a*2.4),8.0-1.2*abs(b-.5)*2+w_(a,b)))
        if f=='bombe':
            for x in(8.6,5.0,1.4,-2.0): S+=buendel(x,.9,8.5,3.0,3)+buendel(x,-.9,8.5,3.0,-4)
            for v in(1,-1):
                for y in(13.2,16.2): S+=bombe((-2.2,v*y,5.9),7.2,.95); S+=kiste((1.4,v*y,7.1),(2.2,.24,.9),'dunkel',seiten='xXyY')
    if n=='drohne':
        if f=='gift':
            for v in(1,-1): S+=tank((-2.6,v*1.5,2.15),4.4,.55)
        if f=='tarn':
            for v in(1,-1): S+=netz_(lambda a,b:(1.6-a*5.2-b*1.6,v*(1.0+b*3.4),1.95+w_(a,b)*.6))
        if f=='bombe':
            for v in(1,-1): S+=buendel(-.6,v*1.75,2.15,2.4,v*8); S+=bombe((-2.4,v*3.4,1.05),3.6,.4)
    if n=='heli':
        if f=='gift':
            for v in(1,-1): S+=tank((-9.2,v*2.7,3.6),4.6,.95); S+=rohr((-4.8,v*2.8,3.7),(-3.2,v*3.4,4.0),.14,'gift',5)
            S+=rohr((6.4,-3.4,1.2),(6.4,3.4,1.2),.12,'fassgruen',6,zeichen=0)
            for y in(-3,-1.5,0,1.5,3): S+=rohr((6.4,y,1.2),(6.8,y,.75),.12,'gift',5)
        if f=='tarn':
            S+=netz_(lambda a,b:(-5.0-a*8.0,(b-.5)*(5.4-a*3.0),6.9-a*1.1-1.6*abs(b-.5)*2+w_(a,b)))
            for v in(1,-1): S+=netz_(lambda a,b:(7.6-a*7.6,v*(1.9+b*1.0),6.5-b*2.4+w_(a,b)))
        if f=='bombe':
            for x in(-6.4,-9.0): S+=buendel(x,0,6.7-(x<-8)*.55,2.2,4)
            for v in(1,-1): S+=bombe((-4.4,v*4.9,1.7),4.6,.5); S+=kiste((3.4,v*2.95,2.2),(5.4,.12,.5),'warn',seiten='xXyYzZ',dichte=.8)
    return S
def fertig(name,G=1024,schaden=0):
    n,f=name.split('+'); alt=dict(form.FARBE); seed=sum(map(ord,n))
    try:
        form.FARBE.update(PAL.get(f,{})); m=importlib.import_module(n); S,K=m.bau(f) if n=='quadro' else m.bau()
        for s in S: s.stil=TAUSCH.get(f,{}).get(s.stil,s.stil)
        S+=dazu(n,f); a=[s for s in S if s.stil!='team']; b=[s for s in S if s.stil=='team']; A,D=atlas(a,G,seed,schaden); B,_=atlas(b,G//2,seed+1,schaden); return a,b,A,B,D,K
    finally: form.FARBE.clear(); form.FARBE.update(alt)
