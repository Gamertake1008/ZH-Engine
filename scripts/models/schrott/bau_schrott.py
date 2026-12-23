"""Schrottteile des Schrottbarons: Autowracks, Bus, Container, Flugzeugrumpf, Panzerteile, Schiffsteile, Traeger, Halden.
Jedes Teil steht um den Ursprung auf z=0 und wird mit leg() gesetzt."""
from bau_kit import *
AUTOF=('rot','blau','weiss','gelb','tuerkis','gruen','orange','creme','braun','grau')
def stumpf(u,o,z0,z1,stil,dach=None,stile={},**k):
    """Pyramidenstumpf: u,o = (x0,x1,y0,y1) unten/oben"""
    E=lambda q,z:[A_((q[i],q[j],z),float) for i,j in((0,2),(1,2),(1,3),(0,3))]; a,b=E(u,z0),E(o,z1); S=[]
    for n,(i,j,r) in dict(y=(0,1,(0,-1,.2)),X=(1,2,(1,0,.2)),Y=(3,2,(0,1,.2)),x=(0,3,(-1,0,.2))).items(): S.append(Stueck([[a[i],b[i]],[a[j],b[j]]],stile.get(n,stil),('dir',*r),**k))
    kk={q:v for q,v in k.items() if q not in('rahmen',)}; S.append(Stueck([[b[0],b[3]],[b[1],b[2]]],dach or stil,('dir',0,0,1),**kk)); return S
def rad(r=1.5,b=1.1,n=12,felge=True):
    """liegt auf der y-Achse, Mitte im Ursprung"""
    S=[dreh((0,-b/2,0),(0,1,0),[(0,r*.62),(0,r*.86),(b*.16,r),(b*.84,r),(b,r*.86),(b,r*.62)],'reifen',n)]
    for v in(-1,1): S.append(scheibe((0,v*b*(.38 if felge else .1),0),(0,v,0),r*.64,'felge' if felge else 'schwarz',n))
    return S
def reifen(r=2.,b=1.3,n=12): return leg(rad(r,b,n,False),x=90)
def reifenstapel(k,r=2.,b=1.3,rng=None):
    S=[]
    for i in range(k): o=rng.uniform(-.25,.25,2) if rng is not None else (0,0); S+=leg(reifen(r,b),(o[0],o[1],b*(i+.5)))
    return S
def rahmenstab(L,r,stil,**k): return [q for a,b in L for q in stab(a,b,r,stil,**k)]
def auto(art='limo',farbe='rot',raeder=True,platt=1.,ab=.34):
    """Autowrack, 17 lang, vorn +x"""
    k=dict(farbe=farbe,ab=ab); w=3.7
    P=dict(limo=[(-8.4,1.5,3.2),(-8.1,1.1,3.7),(-4.6,1.,4.),(3.2,1.,3.9),(7.6,1.1,3.4),(8.4,1.5,2.7)],pickup=[(-9,1.6,3.9),(-8.9,1.2,4.1),(-1.6,1.1,4.1),(4,1.1,4.2),(8.2,1.2,3.8),(8.9,1.6,3.)],kombi=[(-8.6,1.5,3.4),(-8.4,1.1,4),(-2,1.,4.1),(3.6,1.,4.),(7.8,1.1,3.5),(8.5,1.5,2.7)],van=[(-9,1.5,4.2),(-8.8,1.,4.4),(0,1.,4.4),(6,1.,4.3),(8.6,1.1,3.7),(9,1.5,2.8)])[art]
    Q=[[(x,-w*.93,u),(x,-w,u+.8),(x,-w*.95,o-.25),(x,-w*.82,o),(x,w*.82,o),(x,w*.95,o-.25),(x,w,u+.8),(x,w*.93,u)] for x,u,o in P]; S=loft(Q,'lack',**k)
    K=dict(limo=((-5.4,3.,-3.2,3.2),(-3.9,.9,-2.7,2.7),4.,6.3),pickup=((-1.8,4.2,-3.3,3.3),(-1.4,2.2,-2.9,2.9),4.1,7.1),kombi=((-8.2,3.2,-3.2,3.2),(-7.4,1.,-2.8,2.8),4.1,6.7),van=((-8.7,6.6,-3.4,3.4),(-8.4,4.2,-3.1,3.1),4.4,8.2))[art]
    S+=stumpf(*K[:3],4+(K[3]-4)*platt,'glas','lack',farbe=farbe,rahmen=.55)
    if art=='pickup': S+=kiste((-5.4,0,4.12),(6.6,5.8,.05),'schwarz',seiten='Z')
    for x in(P[0][0]+3.1,P[-1][0]-2.9):
        for v in(-1,1):
            S.append(scheibe((x,v*(w+.03),1.75),(0,v,0),1.75,'schwarz',10))
            if raeder: S+=leg(rad(1.55,1.1,10),(x,v*(w-.25),1.5))
    for v in(-1,1): S.append(scheibe((P[-1][0]+.03,v*2.4,2.35),(1,0,0),.55,'glas' if v>0 else 'schwarz',7))
    S+=kiste((P[-1][0]+.2,0,1.6),(.5,7.2,.6),'stahl')+kiste((P[0][0]-.2,0,1.7),(.5,7.2,.6),'stahl'); return S
def flach(farbe='rot',h=2.6,rng=None):
    """zusammengedruecktes Auto"""
    r=rng or np.random.default_rng(1); Q=[]
    for x in(-8,-4.5,-.8,3.2,8): w=3.6+r.uniform(-.35,.35); o=h+r.uniform(-.4,.4); Q.append([(x,-w,.1),(x,-w-.25,h*.5),(x,-w*.9,o),(x,w*.9,o+r.uniform(-.3,.3)),(x,w+.25,h*.5),(x,w,.1)])
    return loft(Q,'lack',farbe=farbe,ab=.5)+kiste((-.4,0,h*.55),(7,7.7,h*.26),'schwarz',seiten='yY')
def wuerfel(a=6.,farbe='braun'): return kiste((0,0,a*.36),(a,a,a*.72),'halde',seiten='xXyYZ',dichte=1.2)
def bus(l=34.,farbe='gelb',fenster=True):
    w,h=4.6,10.; k=dict(farbe=farbe,ab=.30); S=loft([[(x,-w,1.4),(x,-w,h-1.),(x,-w*.86,h),(x,w*.86,h),(x,w,h-1.),(x,w,1.4)] for x in(-l/2,-l/4,0,l/4,l/2)],'lack',**k); n=int((l-4)/3.6)
    if fenster:
        for i in range(n):
            x=-l/2+2.6+(i+.5)*(l-5)/n
            for v in(-1,1): S+=kiste((x,v*(w+.02),6.6),(2.7,.1,2.8),'glas',seiten='yY'[(v+1)//2],farbe=farbe,rahmen=.2)
        for v in(-1,1): S+=kiste((v*(l/2+.03),0,6.4),(.1,7.4,3.6),'glas',seiten='xX'[(v+1)//2],farbe=farbe,rahmen=.3)
    for v in(-1,1): S+=kiste((0,v*(w+.08),3.9),(l*.99,.16,.4),'stahl')+[q for x in(-l/2+6,l/2-7) for q in[scheibe((x,v*(w+.04),2.),(0,v,0),2.2,'schwarz',10)]+leg(rad(1.9,1.4,10),(x,v*(w-.5),1.9))]
    return S+kiste((l/2+.3,0,2.),(.7,9.,1.),'stahl')
def container(l=24.,farbe='blau',offen='',text=None,h=9.6,b=9.4):
    k=dict(farbe=farbe); S=[]; t=dict(text=text,hoehe=3.4) if text else {}
    for q in 'xXyYZ':
        if q in offen: continue
        S+=kiste((0,0,h/2),(l-.3,b-.3,h-.3),'cont',seiten=q,**k,**(t if q in'yY' else {}))
    if offen: S+=[*kiste((0,0,.35),(l-.5,b-.5,.1),'holz',seiten='Z'),*[Stueck([[(-l/2+.4,v*(b/2-.3),0),(-l/2+.4,v*(b/2-.3),h-.3)],[(l/2-.2,v*(b/2-.3),0),(l/2-.2,v*(b/2-.3),h-.3)]],'innen',('dir',0,-v,0)) for v in(-1,1)],Stueck([[(-l/2+.4,-b/2,h-.4),(-l/2+.4,b/2,h-.4)],[(l/2,-b/2,h-.4),(l/2,b/2,h-.4)]],'innen',('dir',0,0,-1)),*kiste((-l/2+.5,0,h/2),(.1,b-.4,h-.4),'innen',seiten='X')]
    e=.55; f=dict(farbe=farbe,ab=.35,feld=None)
    for x in(-1,1):
        for y in(-1,1): S+=kiste((x*(l-e)/2,y*(b-e)/2,h/2),(e,e,h),'lack',seiten='xXyYZ',**f)
        for z in(e/2,h-e/2): S+=kiste((x*(l-e)/2,0,z),(e,b,e),'lack',**f)
    for y in(-1,1):
        for z in(e/2,h-e/2): S+=kiste((0,y*(b-e)/2,z),(l,e,e),'lack',**f)
    if 'X' not in offen:
        for y in(-3.2,-1.2,1.2,3.2): S+=stab((l/2+.12,y,.6),(l/2+.12,y,h-.6),.14,'zink' if 0 else 'stahl')
    return S
def fass(farbe='rot',r=1.35,h=4.,deckel=True):
    k=dict(farbe=farbe,ab=.34); return [dreh((0,0,0),(0,0,1),[(0,r),(h*.32,r),(h*.335,r*1.07),(h*.36,r),(h*.65,r),(h*.665,r*1.07),(h*.69,r),(h*.97,r),(h,r*1.05)],'lack',10,feld=None,**k)]+([scheibe((0,0,h-.12),(0,0,1),r,'lack',10,feld=None,**k)] if deckel else [])
def feuerfass(): return fass('braun',1.5,4.2,False)+[scheibe((0,0,3.75),(0,0,1),1.45,'glut',10)]+[q for i in range(4) for q in stab((math.cos(i*1.7)*.7,math.sin(i*1.7)*.7,3.2),(math.cos(i*1.7)*1.35,math.sin(i*1.7)*1.2,5.),.14,'schwarz',3)]
def traeger(a,b,w=2.4,w2=None,n=6,r=.24,farbe='stahl',stil='stahl',quer=True):
    """Fachwerktraeger von a nach b, Querschnitt w (am Ende w2)"""
    a,b=A_(a,float),A_(b,float); w2=w if w2 is None else w2; d=(b-a)/np.linalg.norm(b-a); h=A_((0,0,1.)) if abs(d[2])<.95 else A_((1.,0,0)); e=np.cross(h,d); e/=np.linalg.norm(e); f=np.cross(d,e); E=[(-1,-1),(1,-1),(1,1),(-1,1)]
    p=lambda i,t:a+(b-a)*t+(w+(w2-w)*t)/2*(E[i][0]*e+E[i][1]*f); S=[]; k=dict(farbe=farbe)
    for i in range(4):
        j=(i+1)%4; S+=stab(p(i,0),p(i,1),r,stil,**k)
        for q in range(n):
            t0,t1=q/n,(q+1)/n; S+=stab(p(i,t0),p(j,t1),r*.62,stil,3,**k) if (q+i)%2 else stab(p(j,t0),p(i,t1),r*.62,stil,3,**k)
            if quer: S+=stab(p(i,t0),p(j,t0),r*.62,stil,3,**k)
        S+=stab(p(i,1),p(j,1),r,stil,**k)
    return S
def brett(a,b,br,d,stil='holz',**k):
    """Balken mit Rechteckquerschnitt von a nach b"""
    a,b=A_(a,float),A_(b,float); v=b-a; L=np.linalg.norm(v); z=math.degrees(math.atan2(v[1],v[0])); y=-math.degrees(math.asin(v[2]/L)); return leg(kiste((L/2,0,0),(L,br,d),stil,**k),a,z=z,y=y)
def platte(b,h,stil='rost',d=.25,**k): return kiste((0,0,0),(b,d,h),stil,**k)
def zeltdach(*a,**k): return tuch(*a,**k)
def leiter(a,b,w=1.8,stil='stahl'):
    a,b=A_(a,float),A_(b,float); d=b-a; q=np.cross(d,(0,0,1.)); q=q/np.linalg.norm(q)*w/2 if np.linalg.norm(q)>1e-6 else A_((0,w/2,0)); n=max(2,int(np.linalg.norm(d)/1.5)); return stab(a-q,b-q,.16,stil)+stab(a+q,b+q,.16,stil)+[s for i in range(1,n) for s in stab(a+d*i/n-q,a+d*i/n+q,.12,stil,3)]
def gelaender(L,h=2.6,stil='reling',**k):
    S=[]
    for a,b in zip(L,L[1:]):
        a,b=A_(a,float),A_(b,float); n=max(1,round(np.linalg.norm(b-a)/4)); u=A_((0,0,h)); S+=stab(a+u,b+u,.15,stil,3,**k)+stab(a+u*.55,b+u*.55,.11,stil,3,**k)+[s for i in range(n+1) for s in stab(a+(b-a)*i/n,a+(b-a)*i/n+u,.14,stil,3,**k)]
    return S
def stachel(p,d,l=2.5,r=.4,stil='stahl'): d=A_(d,float)/np.linalg.norm(d); return [dreh(p,d,[(0,r),(l,.03)],stil,4,glatt=False)]
def scheinwerfer(p,d,r=1.3):
    d=A_(d,float)/np.linalg.norm(d); p=A_(p,float); return [dreh(p-d*r*1.2,d,[(0,r*.4),(r*.5,r*.9),(r*1.2,r)],'stahl',10),scheibe(p-d*r*1.2,-d,r*.4,'stahl',10),scheibe(p-d*.1,d,r*.93,'lampe',10)]
def generator():
    """Dieselaggregat auf Kufen, 9 lang; der Auspuff steht bei (2.6,0,9)"""
    S=kiste((0,0,.4),(10,5,.5),'stahl')+kiste((1.2,0,3.),(5.6,3.8,4.6),'motor',eigen=1)+kiste((-3.4,0,2.8),(2.6,4.2,4.2),'gitter')+kiste((-1.6,0,2.6),(1.,3.,3.),'stahl')+rohr((2.6,0,5.2),(2.6,0,9),.45,'rost',8)+kiste((4.5,0,2.4),(.9,4,3.4),'gitter')
    for i in range(4): S+=rohr((-.4+i*1.1,-2.,4.6),(-.4+i*1.1,-2.6,3.),.28,'rost',6)
    S+=leg(leg(fass('gelb',1.1,4.4),(0,0,-2.2)),(.8,0,6.6),x=90); return S
def triebwerk(l=15.,r=3.4):
    """Strahltriebwerk entlang x"""
    S=[dreh((-l/2,0,0),(1,0,0),[(0,r*.5),(l*.16,r*.62),(l*.2,r*.8),(l*.5,r*.84),(l*.55,r),(l*.93,r*1.03),(l,r*.93)],'motor',14,eigen=1),scheibe((l/2-.8,0,0),(1,0,0),r*.92,'felge',14),scheibe((-l/2+.1,0,0),(-1,0,0),r*.5,'schwarz',12),dreh((l/2-.8,0,0),(1,0,0),[(0,r*.3),(1.6,.05)],'stahl',10)]
    for i in(.30,.42,.62,.85): S.append(dreh((-l/2+l*i,0,0),(1,0,0),[(0,r*.8),(0,r*(1.02 if i>.5 else .92)),(.4,r*(1.02 if i>.5 else .92)),(.4,r*.8)],'stahl',14))
    return S
def propeller(r=6.,n=4,schief=()):
    S=[dreh((-.4,0,0),(1,0,0),[(0,.95),(1.4,.9),(2.6,.08)],'lack',10,farbe='rot')]
    for i in range(n):
        a=2*math.pi*i/n+.4; l=r*(.55 if i in schief else 1); S+=leg(blatt([[(0,-.35,.6),(.0,.35,.6)],[(.15,-.75,l*.5),(-.15,.75,l*.5)],[(.1,-.5,l),(-.1,.5,l)]],'stahl',.14),(.6,0,0),x=math.degrees(a))
    return S
def schirm(r=6.,stil='lack',**k):
    """Schuessel, oeffnet nach +x"""
    p=[(-r*.32*(1-(q/r)**2),q) for q in(0.05,r*.35,r*.7,r)]; k=k or dict(farbe='weiss'); S=[dreh((0,0,0),(1,0,0),p,stil,14,ref=('dir',1,0,0),**k),dreh((-.25,0,0),(1,0,0),p,stil,14,ref=('dir',-1,0,0),**k)]
    for i in range(3): a=i*2.094+.5; S+=stab((-.1,r*.8*math.cos(a),r*.8*math.sin(a)),(r*.6,0,0),.12,'stahl',3)
    return S+kiste((r*.6,0,0),(1,.8,.8),'stahl')
def flagge(p,h=16.,b=9.,hh=6.,kn=None,schwarz=True):
    x,y,z=p; S=rohr((x,y,z),(x,y,z+h),.28,'stahl',6); u=np.linspace(0,1,8)[:,None]; v=np.linspace(0,1,3)[None]; P=np.stack([x-.3-b*u+0*v,y+np.sin(u*6)*(.25+.9*u)+0*v,z+h-.4-hh*(1-v)-u*u*1.2],2); S+=blatt(P,'team',.1,wappen=1,hoehe=hh*.8,tinte=(40,34,32)); return S
def panzerturm(farbe='sand',l=15.,nr='07'):
    """alter Kuppelturm; Rohr extra (kanone)"""
    k=dict(farbe=farbe,ab=.24); prof=[(0,1.),(.9,1.06),(2.2,1.),(3.4,.80),(4.2,.48),(4.4,.02)]; a=np.linspace(0,2*math.pi,19); P=[[(5.6*r*math.cos(q)*(1.08 if math.cos(q)>0 else 1),4.8*r*math.sin(q),z) for q in a] for z,r in prof]; S=[Stueck(P,'panzer','aussen',zu=True,feld=None,eigen=1,text=nr,hoehe=2.,ort=(.35,.27),quer=0,**k)]
    for x,y in((-1.2,1.9),(-1.2,-1.9)): S+=[dreh((x,y,3.4),(0,0,1),[(0,1.35),(1.1,1.3),(1.25,1.1)],'panzer',12,feld=None,**k),scheibe((x,y,4.6),(0,0,1),1.15,'panzer',12,feld=None,**k)]
    S+=kiste((-6.4,0,1.8),(2.2,6.6,2.4),'panzer',feld=None,**k)+kiste((5.4,0,1.9),(1.6,2.8,2.2),'panzer',feld=None,**k)
    for v in(-1,1): S+=gelaender([(-3.5,v*4.7,1.2),(1.5,v*4.9,1.2)],1.,'stahl')
    return S
def kanone(l=16.,r=.62,farbe='sand'): k=dict(farbe=farbe,ab=.3,feld=None); return [dreh((0,0,0),(1,0,0),[(0,r*1.5),(1.2,r*1.4),(1.3,r*1.1),(l*.62,r),(l*.63,r*1.55),(l*.77,r*1.55),(l*.78,r*.95),(l-1.,r*.9),(l-.95,r*1.25),(l,r*1.25)],'lack',10,**k),scheibe((l,0,0),(1,0,0),r*1.25,'rohrmund',10)]
def wanne(farbe='sand',l=26.,kette=True):
    k=dict(farbe=farbe,ab=.28); w=5.2; h=l/2; S=prisma([(-h,2.6,5.4),(-h+1.5,1.4,5.8),(h-7,1.4,5.8),(h-1.6,1.6,4.2),(h,3.,3.4)],-w,w,'panzer',**k)
    for v in(-1,1):
        S+=kiste((0,v*(w+1.9),5.),(l-1,3.8,.35),'panzer',**k); r=[]
        for x,z in((-h+1.4,2.6),(-h+3.2,.3),(h-4.2,.3),(h-1.6,2.6),(h-2.6,4.3),(-h+2.6,4.3)): r.append((x,z))
        P=[[(x,v*(w+1.9)+o*1.6,z) for o in(-1,1)] for x,z in r+r[:1]]; S.append(Stueck(P,'reifen',(0,v*(w+1.9),2.3),glatt=False))
        for i in range(5): S+=leg(rad(1.75,2.6,10),(-h+4.8+i*(l-10)/4,v*(w+1.9),2.1))
    return S+kiste((-h+3.6,0,5.9),(5.,7,.3),'gitter')
def halde(rx,ry,h,seed,teile=14,klein=20,steil=1.5,spitze=(0,0)):
    """Schrotthaufen: gemalte Halde, darin steckende Teile"""
    r=np.random.default_rng(seed); nr,na=9,26; ph=r.uniform(0,6.3,4); g=lambda a:1+.10*np.sin(3*a+ph[0])+.07*np.sin(5*a+ph[1]); H=lambda q,a:h*(1-q**steil)*(1+.16*np.sin(4*a+ph[2])*q)*(1+.12*np.sin(q*9+ph[3]+a*2)); P=[]
    for q in np.linspace(0,1,nr): P.append([(q*rx*g(a)*math.cos(a)+spitze[0]*(1-q),q*ry*g(a)*math.sin(a)+spitze[1]*(1-q),float(H(q,a))-(.4 if q==1 else 0)) for a in np.linspace(0,2*math.pi,na+1)])
    S=[Stueck(P,'halde',('dir',0,0,1),zu=True,eigen=1)]
    def ort(qm): q,a=qm*math.sqrt(r.uniform(.02,1)),r.uniform(0,6.28); return q*rx*g(a)*math.cos(a)+spitze[0]*(1-q),q*ry*g(a)*math.sin(a)+spitze[1]*(1-q),float(H(q,a)),math.degrees(a),q
    kr=min(1.,.45+h/26)
    for i in range(teile):
        x,y,z,a,q=ort(.80); f=AUTOF[r.integers(len(AUTOF))]; w=r.integers(6); m=r.uniform(.8,1.)*kr
        T=[lambda:auto(('limo','pickup','van','kombi')[r.integers(4)],f,r.random()<.4),lambda:auto('limo',f,False),lambda:flach(f,2.6,r),lambda:leg(rad(2.4,1.8,12),(0,0,1.2)),lambda:leg(traeger((-7,0,0),(7,0,0),2.,n=4),(0,0,1.4)),lambda:leg(fass(f),(0,0,0))][w](); S+=leg(T,(x,y,z-1.9*m),z=r.uniform(0,360),y=r.uniform(-32,32),x=r.uniform(-28,28),m=m)
    for i in range(klein):
        x,y,z,a,q=ort(.92); w=r.integers(4)
        T=[lambda:platte(r.uniform(2,5),r.uniform(1.5,3.5),('rost','lack','well','flug')[r.integers(4)]),lambda:stab((0,0,-1.5),(0,r.uniform(-1,1),r.uniform(2.5,5)),.2,'rost'),lambda:rad(1.5,1.,10),lambda:rohr((0,0,-1.5),(.6,0,3.4),.45,'rost',7)][w](); S+=leg(T,(x,y,z+.3),z=r.uniform(0,360),y=r.uniform(-50,50),x=r.uniform(-50,50))
    return S
def boden(bx,by,seed=1,rund=.55,h=.35,n=16,**k):
    """Schrottplatzboden mit unregelmaessigem Rand, der in die Karte abtaucht"""
    r=np.random.default_rng(seed); ph=r.uniform(0,6.3,5); P=[]
    for i in range(n+1):
        z=[]
        for j in range(n+1):
            u,v=2*i/n-1,2*j/n-1; q=max(abs(u),abs(v)); a=math.atan2(v,u); g=math.hypot(u,v)
            if g>0: f=(1-rund)+rund*q/g; u,v=u*f,v*f
            w=1+(.035*math.sin(5*a+ph[0])+.03*math.sin(9*a+ph[1])+.02*math.sin(14*a+ph[2]))*q**3; P_=(u*bx/2*w,v*by/2*w); z.append((*P_,h if q<.9 else -.6))
        P.append(z)
    return [Stueck(P,'erde',('dir',0,0,1),boden=1,**k)]
def sackwall(L,h=3.,b=2.2):
    S=[]
    for a,c in zip(L,L[1:]):
        a,c=A_((*a[:2],0.)),A_((*c[:2],0.)); v=c-a; l=np.linalg.norm(v); w=math.degrees(math.atan2(v[1],v[0])); Q=[[(x,-b/2,0),(x,-b/2*.96,h*.7),(x,-b*.3,h),(x,b*.3,h),(x,b/2*.96,h*.7),(x,b/2,0)] for x in(-.6,l+.6)]; S+=leg(loft(Q,'sack',eigen=1),a,z=w)
    return S
class Bau:
    """sammelt ein Bauwerk; S Teile, licht [(x,y,z,R,Farbe)], birnen [(x,y,z,R,Farbe)], knochen {Name:(Ort,Eltern)}, anim {Name:(Bilder,{Knochen:[(Art,Werte)]})}"""
    def __init__(b,seed): b.S=[]; b.licht=[]; b.birnen=[]; b.knochen={}; b.anim={}; b.fest=[]; b.rng=np.random.default_rng(seed); b.fallen=1.
    def dazu(b,*T): [b.S.extend(t) for t in T]; return b
    def feuer(b,x,y,z=0.): b.dazu(leg(feuerfass(),(x,y,z))); b.licht.append((x,y,z,15,(255,140,60))); b.birnen.append((x,y,z+5,5,(255,130,40)))
    def kette(b,p,q,n=7,t=2.5,bunt=False):
        """Lichterkette"""
        L=haenge(p,q,t,n+1); b.dazu(schlauch(L,.09,'seil',3)); F=((255,214,130),) if not bunt else ((255,90,60),(255,210,90),(90,220,140),(110,170,255))
        for i,(x,y,z) in enumerate(L[1:-1]): f=F[i%len(F)]; b.dazu(leg([dreh((0,0,-1.1),(0,0,1),[(0,.05),(.35,.42),(.75,.36),(1.,.12)],'lampe',5,licht=f)],(x,y,z))); b.birnen.append((x,y,z-.7,2.6,f))
    def strahler(b,p,d,R=16): b.dazu(scheinwerfer(p,d)); b.birnen.append((*p,5,(255,225,160))); d=A_(d,float); t=p[2]/max(.2,-d[2]) if d[2]<0 else 20; b.licht.append((p[0]+d[0]*t,p[1]+d[1]*t,0,R,(255,215,150)))
    def rauch(b,*L):
        for i,p in enumerate(L): b.knochen[f'SMOKE0{i+1}']=(p,None)
    def brand(b,*L):
        for i,p in enumerate(L): b.knochen[f'FIRE0{i+1}']=(p,None)
