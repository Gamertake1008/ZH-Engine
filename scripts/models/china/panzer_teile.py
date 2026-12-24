"""Eigene Bauteile der China-Panzer: Gleiskette, Raeder, Rohrwaffen, Werfer, Radar, Daecher. Nichts von der GLA.

Knochen: K[name] = (Elternknochen, Ort im Raum[, Neigung in Grad]); ein geneigter Knochen gibt seine Neigung an die Kinder weiter,
damit Ruecklauf und Muendungsfeuer der Richtung des Rohrs folgen. Pieces mit Stil 'KETTE' bekommen das laufende Kettenbild."""
from stil import *
import stil
# ---------------------------------------------------------------- eigene Oberflaechen
def _gluehstreif(st,H,B,D,pos,nor,maske,rng):      # Warmes Rohr: vorn blau angelaufen
    x=np.linspace(0,1,B)[None,:,None]; return np.ones((H,B,3))*c((74,78,82.))*(1-x)+c((92,84,120.))*x*(.8+.4*rauschen(rng,H,B,D,3)[...,None])
def _trommelfell(st,H,B,D,pos,nor,maske,rng):       # Fell der grossen Trommel: Leder, goldener Drachenring, Naegel
    r=np.arange(B)[None,:]/max(1,B-1)*np.ones((H,1)); a=np.arange(H)[:,None]/H*2*math.pi*np.ones((1,B)); I=np.ones((H,B,3))*c((226,206,164.))*(.78+.34*rauschen(rng,H,B,D*1.5,4)[...,None])
    I=np.where(((r>.40)&(r<.46))[...,None],c((176,40,26.)),I); I=np.where((r<.24)[...,None],c((186,44,28.)),I); q=stil._stern(r/.24,a); I=np.where((q&(r<.24))[...,None],c((234,190,78.)),I)
    I=np.where((r>.84)[...,None],c((150,34,24.)),I); n=(np.abs((a*28/2/math.pi)%1-.5)<.27)&(r>.88)&(r<.96); I=np.where(n[...,None],c((236,196,92.)),I); return I
def _lack(st,H,B,D,pos,nor,maske,rng):              # rot lackiertes Holz mit Goldleisten
    yy,xx=np.mgrid[:H,:B]; I=np.ones((H,B,3))*c((158,38,26.))*(.74+.42*rauschen(rng,H,B,D*1.6,3)[...,None]); e=max(2,int(D*.16)); r=np.minimum(np.minimum(xx,B-1-xx),np.minimum(yy,H-1-yy)); return np.where(((r>=e)&(r<2*e))[...,None],c((220,172,66.)),I)
def _gruenglas(st,H,B,D,pos,nor,maske,rng): return np.ones((H,B,3))*c((60,86,78.))*(.7+.6*rauschen(rng,H,B,D,3)[...,None])
def _antennenfeld(st,H,B,D,pos,nor,maske,rng):      # Flachantenne aus vielen Feldern
    g=max(4,int(D*.55)); yy,xx=np.mgrid[:H,:B]; I=np.ones((H,B,3))*c((74,86,96.))*(.85+.25*rauschen(rng,H,B,D*2,3)[...,None]); q=(yy%g<max(1,g//5))|(xx%g<max(1,g//5)); I[q]*=.45; k=(np.hypot(yy%g-g*.6,xx%g-g*.6)<g*.16); I[k]=c((206,160,74)); return I
def _waben(st,H,B,D,pos,nor,maske,rng):             # Muendungen eines Rohrpakets (quadratisch, st.k n=(b,h))
    n,m=st.k.get('n',(4,4)); y=(np.arange(H)+.5)[:,None]/H*m%1-.5; x=(np.arange(B)+.5)[None]/B*n%1-.5; r=np.hypot(x,y)[...,None]; F=form.FARBE; I=np.ones((H,B,3))*c(F['oliv'],float)*.9; I=np.where(r<.42,c((40,42,42.)),I); I=np.where(r<.34,c((180,44,28.)),I); return np.where(r<.14,c((226,182,80.)),I)
def _warnring(st,H,B,D,pos,nor,maske,rng):
    x=np.linspace(0,1,B)[None,:]; y=np.arange(H)[:,None]/H; return np.where((((x*3+y*st.k.get('m',10))%1)<.5)[...,None],c((228,176,34)),c((26,25,23)))*(.78+.3*rauschen(rng,H,B,D*2,3)[...,None])
def _keramik(st,H,B,D,pos,nor,maske,rng):           # glatte helle Kuppel mit feinen Segmentfugen
    yy,xx=np.mgrid[:H,:B]; I=np.ones((H,B,3))*c((224,226,220.))*(.86+.18*rauschen(rng,H,B,D*2.6,3)[...,None]); g=max(6,H//10); I[yy%g<max(1,int(D*.06))]*=.6; g=max(6,int(D*1.5)); I[xx%g<max(1,int(D*.06))]*=.7; return I
EXTRA.update(anlauf=_gluehstreif,trommelfell=_trommelfell,lack=_lack,gruenglas=_gruenglas,antennenfeld=_antennenfeld,waben=_waben,warnring=_warnring,keramik=_keramik)
# ---------------------------------------------------------------- Helfer
def beide(f): return f(1)+f(-1)
def quader(x0,x1,y0,y1,z0,z1,st,**k): return kiste(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(abs(x1-x0),abs(y1-y0),abs(z1-z0)),st,**k)
def _drehe(S,o,M):
    o=c(o,float)
    for s in S: s.P=(s.P-o)@M.T+o; s.N=s.N@M.T
    return S
def kipp(S,o,g):
    """hebt Stuecke um den Punkt o: Nase g Grad hoch"""
    q=math.radians(g); return _drehe(S,o,c([[math.cos(q),0,-math.sin(q)],[0,1,0],[math.sin(q),0,math.cos(q)]]))
def wende(S,o,g): q=math.radians(g); return _drehe(S,o,c([[math.cos(q),-math.sin(q),0],[math.sin(q),math.cos(q),0],[0,0,1]]))
def neige(p,o,g): q=math.radians(g); p,o=c(p,float),c(o,float); d=p-o; return tuple(o+c((d[0]*math.cos(q)-d[2]*math.sin(q),d[1],d[0]*math.sin(q)+d[2]*math.cos(q))))
def prisma(P,y0,y1,stil,oben=None,**k):
    """Profil in der Laengsebene (x,z), gegen den Uhrzeigersinn, von y0 bis y1; P darf nur nach aussen gewoelbt sein"""
    S=[]; m=c(P,float).mean(0)
    for (a,b),(d,e) in zip(P,P[1:]+P[:1]):
        n=(e-b,0,a-d); n=n if (n[0]*((a+d)/2-m[0])+n[2]*((b+e)/2-m[1]))>0 else (-n[0],0,-n[2]); S.append(viereck((a,y0,b),(d,y0,e),(d,y1,e),(a,y1,b),oben if oben and n[2]>abs(n[0]) else stil,n,glatt=False,**k))
    h=len(P)//2; o=sorted(P); u=None
    for y,v in((y0,-1),(y1,1)):
        A=[P[0]]+P[1:h+1]; B=[P[0]]+P[:h:-1]; n=max(len(A),len(B)); A+=[A[-1]]*(n-len(A)); B+=[B[-1]]*(n-len(B)); S.append(Stueck([[(p[0],y,p[1]) for p in A],[(p[0],y,p[1]) for p in B]],stil,('dir',0,v if y1>y0 else -v,0),uv=('x','z'),glatt=False,**k))
    return S
# ---------------------------------------------------------------- Gleiskette
PER=3.2        # so lang ist ein Kettenbild mit vier Gliedern
def kettenbild(n=128):
    """vier Glieder, Laufrichtung waagrecht: Stollen, Bolzen, zwei Fuehrungsreihen"""
    r=np.random.default_rng(88); x=np.arange(n)*4/n%1; y=np.abs(np.arange(n)/(n-1)-.5)*2; X,Y=np.meshgrid(x,y); I=np.ones((n,n,3))*c((74,76,77.)); I*=np.where(X<.12,.22,1)[...,None]; I*=np.where((X>.30)&(X<.52)&(Y<.86),1.55,1)[...,None]; I*=np.where((X>=.52)&(X<.60)&(Y<.86),.45,1)[...,None]
    I=np.where(((Y>.88)&(X>.2)&(X<.9))[...,None],c((112,112,110.)),I); I*=np.where(np.abs(Y-.44)<.05,.45,1)[...,None]; return np.clip(I*(.82+.3*r.random((n,n,1))),0,255).astype(np.uint8)
def _huelle(R,n=16):
    P=[(x+r*math.cos(q),z+r*math.sin(q),x,z,r) for x,z,r in R for q in np.linspace(0,2*math.pi,n,endpoint=False)]; P.sort(); K=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]); O=[]
    for Q in(P,P[::-1]):
        H=[]
        for p in Q:
            while len(H)>1 and K(H[-2],H[-1],p)<=1e-7: H.pop()
            H.append(p)
        O+=H[:-1]
    return O
def kette(v,y,b,R,lauf,nr=1,dick=.42,rolle='rolle',zahn=True,**k):
    """Kette auf der Seite v (+1 links) in Hoehe der Raeder R=(x,z,r); lauf: sichtbare Laufrollen (x,z,r)"""
    H=_huelle(R); H.append(H[0]); A,I,m=[],[],c((np.mean([r[0] for r in R]),v*y,np.mean([r[1] for r in R]))); 
    for p,q in zip(H,H[1:]):
        n=max(1,int(math.hypot(q[0]-p[0],q[1]-p[1])//5)+1); i=lambda p:(p[2]+(p[0]-p[2])*(1-dick/p[4]),p[3]+(p[1]-p[3])*(1-dick/p[4])); a,b_=i(p),i(q)
        for t in range(n): t/=n; A.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)); I.append((a[0]+(b_[0]-a[0])*t,a[1]+(b_[1]-a[1])*t))
    A.append(A[0]); I.append(I[0]); kn=f"TREADS{'L' if v>0 else 'R'}{nr:02}"; y0,y1=v*y-b/2,v*y+b/2
    W=np.r_[0,np.cumsum([math.hypot(q[0]-p[0],q[1]-p[1]) for p,q in zip(A,A[1:])])]; W=W/W[-1]*round(W[-1]/PER); band=Stueck([[(p[0],y0,p[1]),(p[0],y1,p[1])] for p in A],'KETTE',tuple(m),knochen=kn); band.T=np.stack([np.stack([-W,-W],1),np.tile([.02,.98],(len(A),1))],2); S=[band]
    for w,yy in((1,y1),(-1,y0)): S.append(Stueck([[(p[0],yy,p[1]) for p in A],[(p[0],yy,p[1]) for p in I]],'kettenrand',('dir',0,w,0),dichte=.7,**k))
    ya=y1 if v>0 else y0; M=[(p[0],v*y,p[1]) for p in I]
    for w in(1,-1): S.append(Stueck([M,[(m[0]+(p[0]-m[0])*.02,v*y,m[2]+(p[2]-m[2])*.02) for p in M]],'dunkel',('dir',0,w,0),dichte=.30,**k))
    S.append(Stueck([[(p[0],y0,p[1]),(p[0],y1,p[1])] for p in I],'dunkel','innen',dichte=.35,**k))
    for i,(x,z,r) in enumerate(lauf):
        r=r-dick-.03; g=ya-v*.12; S+=[dreh((x,g-v*b*.42,z),(0,v,0),[(0,r),(b*.42-.18,r),(b*.42,r*.90)],'reifen',16,dichte=.5,**k),scheibe((x,g,z),(0,v,0),r*.90,rolle,16,dichte=1.1,**k),dreh((x,g,z),(0,v,0),[(0,r*.30),(.20,r*.22),(.20,.02)],'stahl',8,dichte=.7,**k)]
        if zahn and i in(0,len(lauf)-1):       # Leit- und Treibrad mit Speichen
            for a in range(0,360,60): q=math.radians(a); S.append(rohr((x+r*.2*math.cos(q),g+v*.07,z+r*.2*math.sin(q)),(x+r*.86*math.cos(q),g+v*.07,z+r*.86*math.sin(q)),r*.07,'stahl',4,enden=False,dichte=.6,**k)[0])
    return S
def laufwerk(K,x0,x1,y,b,r,n,z1=None,z0=None,re=None,nr=1,seiten=(1,-1),stuetz=0,**k):
    """uebliches Laufwerk: Leitrad vorn, Treibrad hinten (hoch), n Laufrollen dazwischen"""
    z1=z1 or r*1.75; z0=z0 or z1; re=re or r*.92; d=math.copysign(r*1.55,x1-x0); X=np.linspace(x0+d,x1-d,n); lauf=[(x0,z0,re)]+[(x,r,r) for x in X]+[(x1,z1,re)]; S=[]
    for v in seiten:
        S+=kette(v,y,b,[lauf[0],(X[0],r,r),(X[-1],r,r),lauf[-1]],lauf,nr,**k)
        for i in range(stuetz): x=x0+(x1-x0)*(i+1)/(stuetz+1); S+=[scheibe((x,v*(y+b/2-.2),max(z0,z1)+re-1.0),(0,v,0),.5,'rolle',10)]
        K[f"TREADFX{(1 if v>0 else 2)+2*(nr-1):02}"]=('CHASSIS',(x0,v*y,.2))
    return S
def raeder(K,X,y,r,b,**k):
    S=[]
    for i,x in enumerate(X):
        for j,v in((1,1),(2,-1)): kn=f'TIRE{2*i+j:02}'; K[kn]=('CHASSIS',(x,v*y,r)); S+=rad((x,v*y,r),r,b,knochen=kn,**k)+[dreh((x,v*(y+b/2),r),(0,v,0),[(0,r*.34),(.22,r*.26),(.24,.02)],'stahl',8,knochen=kn)]
    return S
def kotfluegel(x,v,y0,y1,z,r,st='sand',n=8,a0=15,a1=165,**k):
    """Bogen ueber einem Rad: Oberseite und Stirnkante"""
    P=[(x+r*math.cos(math.radians(q)),z+r*math.sin(math.radians(q))) for q in np.linspace(a0,a1,n+1)]; return [Stueck([[(p,v*y0,q),(p,v*y1,q)] for p,q in P],st,(x,v*(y0+y1)/2,z),**k),Stueck([[(p,v*y1,q),(p,v*y1,q-.45)] for p,q in P],'dunkel',('dir',0,v,0),dichte=.6,**k)]
# ---------------------------------------------------------------- Kleinteile
def schein(x,y,z,r=.55,ax=(1,0,0),**k): o,a=c((x,y,z),float),c(ax,float); return [dreh(o-a*r*1.1,a,[(0,r*.5),(r*.5,r*.95),(r*1.1,r*1.05)],'graugruen',10,**k),scheibe(o-a*.05,a,r*.95,'leuchte',10,**k)]
def nebel(x,y,z,v,n=4,**k):
    """Reihe Nebelwerfer, faechert nach aussen"""
    S=[]
    for i in range(n): q=math.radians(20+18*i); o=c((x-.85*i,y+v*.10*i,z)); a=c((math.cos(q)*.8,v*math.sin(q)*.8,.6)); S+=[dreh(o,a,[(0,.26),(1.3,.30)],'oliv',8,**k),scheibe(o+a*1.17,a,.30,'schwarz',8,dichte=.5,**k)]
    return S
def antenne(x,y,z,h=9,**k): return rohr((x,y,z),(x-h*.10,y,z+h),.10,'stahl',4,.03,enden=False,**k)+[dreh((x,y,z),(0,0,1),[(0,.35),(.5,.28),(.9,.12)],'schwarz',8,**k)]
def auspuff(x,y,z,h=3,r=.5,ax=(0,0,1),**k): a=c(ax,float); a/=np.linalg.norm(a); o=c((x,y,z),float); return [dreh(o,a,[(0,r),(h*.25,r),(h*.27,r*1.35),(h*.75,r*1.35),(h*.77,r),(h,r)],'stahl',10,**k),scheibe(o+a*h*.98,a,r*.85,'schwarz',10,dichte=.5,**k)]
def kiste_(x,y,z,g,**k): return kiste((x,y,z),g,'munition',**k)
def plan(o,l,r,**k): o=c(o,float); return [dreh(o-c((0,l/2,0)),(0,1,0),[(0,.02),(.02,r),(l-.02,r),(l,.02)],'tarnnetz',8,**k)]+[dreh(o+c((0,q*l,0)),(0,1,0),[(-.12,r*1.08),(.12,r*1.08)],'braun',8,dichte=.6,**k) for q in(-.28,.28)]
def mg(x,y,z,l=3.2,schild=True,**k):
    S=quader(x-.9,x+.9,y-.28,y+.28,z,z+.62,'lauf',**k)+rohr((x+.8,y,z+.36),(x+.8+l,y,z+.36),.13,'lauf',6,**k)+rohr((x,y,z-1.2),(x,y,z+.1),.16,'stahl',6,enden=False,**k)+quader(x-.5,x+.4,y+.28,y+.95,z-.05,z+.6,'munition',**k)
    return S+(kiste((x+1.0,y+.55,z+.5),(.14,1.0,1.9),'sand',**k)+kiste((x+1.0,y-.55,z+.5),(.14,1.0,1.9),'sand',**k) if schild else [])
def gatling(o,l,r,kn,K,eltern,n=6,**k):
    """Revolverkanone: sechs Laeufe um eine drehende Achse (Knochen kn), feststehende Muendung liegt vor den Laeufen"""
    x,y,z=o; K[kn]=(eltern,o); S=[]
    for i in range(n): a=2*math.pi*i/n; p=c((0,math.cos(a)*r*.66,math.sin(a)*r*.66)); S+=[rohr(c(o)+p,c(o)+p+c((l,0,0)),r*.26,'lauf',6,enden=False,knochen=kn)[0],scheibe(c(o)+p+c((l,0,0)),(1,0,0),r*.24,'schwarz',6,dichte=.4,knochen=kn)]
    for q in(.30,.62,.94): S+=[dreh((x+l*q,y,z),(1,0,0),[(0,.05),(.01,r),(.34,r),(.35,.05)],'stahl',12,knochen=kn)]
    return S+[dreh((x-l*.42,y,z),(1,0,0),[(0,.05),(.02,r*1.05),(l*.36,r*1.2),(l*.42,r*.9)],'graugruen',12,niet=0,tarn=0,**k)]
def schuessel(o,r,ax,kn,rueck='hell',innen='antennenfeld',**k):
    """Radarschuessel mit Streben und Hornstrahler; Oeffnung in Richtung ax"""
    o,a=c(o,float),c(ax,float); a/=np.linalg.norm(a); prof=[(r*.34*q*q,max(.02,r*q)) for q in(0,.3,.55,.8,1.)]; S=[dreh(o,a,prof,innen,18,ref=('dir',*a),knochen=kn),dreh(o-a*.12,a,prof,rueck,18,ref=('dir',*-a),knochen=kn),dreh(o+a*r*.30,a,[(0,r*.99),(0,r*1.05),(.35,r*1.05),(.35,r*.99)],'stahl',18,knochen=kn)]; h=c((0,0,1.)); e=np.cross(h,a); e/=np.linalg.norm(e); f=np.cross(a,e)
    for q in(90,210,330): q=math.radians(q); S+=rohr(o+a*r*.30+(e*math.cos(q)+f*math.sin(q))*r*.93,o+a*r*.95,.12,'stahl',4,enden=False,knochen=kn)
    return S+[dreh(o+a*r*.85,a,[(0,.42),(.7,.30),(.9,.05)],'rot',8,knochen=kn)]
def pagode(x,y,z,l,b,h,st='CHASSIS',geschweift=.22,farbe=None,stufen=5,**k):
    """geschweiftes Walmdach mit First und vergoldeten Eckspitzen; Traufe bei z"""
    S=[]; F=lambda t:h*(t**1.55); k=dict(k,knochen=st); kf={'farbe':farbe} if farbe else {}; T=np.linspace(0,1,stufen); fl=max(l-b,l*.18)
    ecke=lambda s,w,t:c((x+s*(l/2+(fl/2-l/2)*t),y+w*b/2*(1-t),z+F(t)+(0 if t>.5 else geschweift*b*.30*(1-2*t)**2)))
    mitte=lambda u,p,q,t:p+(q-p)*u-c((0,0,1.))*(geschweift*b*.30*max(0,1-2*t)**2*(1-(2*u-1)**2))
    for w in(1,-1): S.append(Stueck([[mitte(u,ecke(-1,w,t),ecke(1,w,t),t) for t in T] for u in np.linspace(0,1,7)],'dachziegel',('dir',0,w,.8),**kf,**k))
    for s in(1,-1): S.append(Stueck([[mitte(u,ecke(s,-1,t),ecke(s,1,t),t) for t in T] for u in np.linspace(0,1,7)],'dachziegel',('dir',s,0,.8),**kf,**k))
    S.append(Stueck([[ecke(-1,-1,0)-c((0,0,.05)),ecke(-1,1,0)-c((0,0,.05))],[ecke(1,-1,0)-c((0,0,.05)),ecke(1,1,0)-c((0,0,.05))]],'holzrot',('dir',0,0,-1),dichte=.5,**k)); S+=rohr((x-fl/2-.3,y,z+h+.1),(x+fl/2+.3,y,z+h+.1),.30,'gold',6,**k)
    for s in(1,-1):
        S+=[dreh((x+s*(fl/2+.3),y,z+h),(s*.35,0,1),[(0,.35),(.6,.42),(1.5,.04)],'gold',6,**k)]
        for w in(1,-1):
            for a,b_ in zip(T,T[1:]): S+=rohr(ecke(s,w,a)+c((0,0,.1)),ecke(s,w,b_)+c((0,0,.1)),.20,'gold',5,enden=False,**k)
            S+=[dreh(ecke(s,w,0),(s*.7,w*.7,.8),[(0,.28),(.5,.24),(1.3,.03)],'gold',6,**k)]
    return S
def fahne(x,y,z,h,l=3.4,b=2.0,**k):
    """Stange mit rotem Banner nach hinten"""
    S=rohr((x,y,z),(x,y,z+h),.13,'stahl',5,**k)+[dreh((x,y,z+h),(0,0,1),[(0,.26),(.4,.26),(1.0,.02)],'gold',6,**k)]
    for v in(1,-1): S.append(Stueck([[(x-.1-l*s,y+v*.03+.35*math.sin(s*6),z+h-.3-b*w-.5*s*s) for w in(0,.5,1)] for s in np.linspace(0,1,7)],'banner',('dir',0,v,0),**k))
    return S
def reling(P,z,h=1.1,**k):
    S=[]
    for (a,b),(d,e) in zip(P,P[1:]): S+=rohr((a,b,z+h),(d,e,z+h),.09,'stahl',4,enden=False,**k)+rohr((a,b,z+h*.5),(d,e,z+h*.5),.07,'stahl',4,enden=False,**k)
    for a,b in P: S+=rohr((a,b,z),(a,b,z+h),.10,'stahl',4,enden=False,**k)
    return S
def leiter(x,y,z0,z1,v,**k):
    S=[]
    for q in(-.45,.45): S+=rohr((x+q,y,z0),(x+q,y,z1),.09,'stahl',4,enden=False,**k)
    for z in np.arange(z0+.3,z1,.75): S+=rohr((x-.45,y,z),(x+.45,y,z),.07,'stahl',4,enden=False,**k)
    return S
def scharten(X,y,z,v,b=1.5,h=.5,ax='y',**k):
    """Schiessscharten mit Stahlrahmen in einer Laengswand"""
    S=[]
    for x in X: S+=quader(x-b/2-.22,x+b/2+.22,y,y+v*.18,z-h/2-.2,z+h/2+.2,'graugruen',**k)+[viereck((x-b/2,y+v*.21,z-h/2),(x+b/2,y+v*.21,z-h/2),(x+b/2,y+v*.21,z+h/2),(x-b/2,y+v*.21,z+h/2),'schwarz',(0,v,0),dichte=.6,**k)]
    return S
def winden(o,ax,r,n,st='uran',l=.5,ab=1.1,**k):
    """leuchtende Ringe um ein Rohr"""
    o,a=c(o,float),c(ax,float); a/=np.linalg.norm(a); return [dreh(o+a*ab*i,a,[(0,r*.7),(.02,r),(l,r),(l+.02,r*.7)],st,14,**k) for i in range(n)]
# ---------------------------------------------------------------- Zeichen und Lacke nach dem Vorbild der Volksbefreiungsarmee
from form import FARBE
LACK=dict(C=dict(sand=(88,104,64),hell=(112,124,80),oliv=(64,78,48),graugruen=(78,92,60),grau=(112,114,104)),       # Pixeltarnung Gruen/Sand/Braun
          P=dict(sand=(92,100,106),hell=(122,130,134),oliv=(64,70,75),graugruen=(78,86,92),grau=(136,140,140)),        # Stahlgrau
          I=dict(sand=(104,116,66),hell=(140,138,88),oliv=(76,88,50),graugruen=(90,100,62),grau=(126,122,102)),        # Dreifarb-Flecken
          N=dict(sand=(180,185,181),hell=(202,206,201),oliv=(136,144,144),graugruen=(160,167,166),grau=(152,158,158))) # Atomweiss
FLECK=dict(C=((156,140,94),(74,60,42)),P=((70,77,82),),I=((166,138,82),(78,58,40)),N=())
@contextlib.contextmanager
def heer(f):
    """Fassung mit dem Lack der Landstreitkraefte"""
    with fassung(f):
        alt=stil.PAL[f]['fleck']; FARBE.update(LACK[f]); stil.PAL[f]['fleck']=FLECK[f]
        try: yield
        finally: stil.PAL[f]['fleck']=alt
_schrift=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'panzer_schrift.npz'))
def schriftbild(text,h=0):
    """chinesische Schrift als Maske: bayi (acht eins), dienst (Dem Volke dienen), mauer (Staehlerne Mauer), sicher (Sicher arbeiten), guete (Qualitaet zuerst), sieg (Unbesiegbar), werk (Stahlwerk)"""
    return _schrift[text]/255.
def _setze(I,M,v0,v1,u0,u1,farbe):
    """legt die Maske M in das Feld (v von oben, u von links; Anteile) des Bildes I; Achsen: x = hoch, y = nach rechts"""
    H,B=I.shape[:2]; hoch=1-(np.arange(B)+.5)/B; r=(np.arange(H)+.5)/H; a=(hoch-v0)/(v1-v0); b=(r-u0)/(u1-u0); q=((a>=0)&(a<1))[None]&((b>=0)&(b<1))[:,None]; m=M[np.clip((a*M.shape[0]).astype(int),0,M.shape[0]-1)][:,np.clip((b*M.shape[1]).astype(int),0,M.shape[1]-1)].T; m=np.where(q,m,0)[...,None]; return I*(1-m)+c(farbe,float)*m
def _bayi(st,H,B,D,pos,nor,maske,rng):
    """roter Stern mit goldenem Rand und den Zeichen 'acht eins' auf dem Grundlack"""
    I=stil.blech(Stueck(st.P,st.k.get('auf','sand'),('dir',0,0,1),platten=99,niet=0),H,B,D,pos,nor,np.ones_like(maske),rng,0); u=(np.arange(B)+.5)[None]/B-.5; v=(np.arange(H)+.5)[:,None]/H-.5; r=np.hypot(u,v)*2; w=np.arctan2(v*np.ones_like(u),u*np.ones_like(v))%(2*math.pi)
    for f,g in(((232,186,60),1.),((190,26,18),.80)): I=np.where(stil._stern(r/g,w,.98)[...,None],c(f)*(.9+.14*rng.random((H,B,1))),I)
    return _setze(I,schriftbild('bayi'),.40,.60,.33,.67,(240,200,80))
def _losung(st,H,B,D,pos,nor,maske,rng):
    """rotes Spruchband mit gelber Schrift"""
    I=np.ones((H,B,3))*c((184,24,18.))*(.80+.26*rauschen(rng,H,B,D*2.4,3)[...,None]); t=st.k['text']; M=schriftbild(t,48); e=.10; I[:,:max(1,int(B*.05))]=c((230,184,64)); I[:,-max(1,int(B*.05)):]=c((230,184,64)); l=(B*(1-2*e))*M.shape[1]/M.shape[0]/H; l=min(.94,l*st.k.get('weit',1.)); return _setze(I,M,.5-(.5-e)*1.0,.5+(.5-e)*1.0,.5-l/2,.5+l/2,(250,214,70))
def _era(st,H,B,D,pos,nor,maske,rng):
    """Reaktivpanzer: Kacheln mit tiefen Fugen, heller Oberkante und Schrauben"""
    I=stil.blech(Stueck(st.P,st.k.get('auf','sand'),('dir',0,0,1),platten=99,niet=0),H,B,D,pos,nor,maske,rng,0); a,b=st.k.get('kachel',(1.5,1.15)); g,h=max(1,round(B/(a*D))),max(1,round(H/(b*D))); x=(np.arange(B)+.5)/B*g%1; y=(np.arange(H)+.5)/H*h%1; X,Y=np.meshgrid(x,y); d=np.minimum(np.minimum(X,1-X)*B/g,np.minimum(Y,1-Y)*H/h)/D; I=I*np.where(d<.07,.26,np.where(d<.16,1.32,1.))[...,None]; r=np.hypot((X-.5)*B/g,(Y-.5)*H/h)/D; return np.where((r<.13)[...,None],I*.45,I)
def _panzerglas(st,H,B,D,pos,nor,maske,rng):
    y=np.linspace(0,1,B)[None,:,None]; return np.ones((H,B,3))*c((30,44,52.))*(.8+.3*rauschen(rng,H,B,D,3)[...,None])+c((90,120,132.))*np.exp(-((y-.7)/.10)**2)*.7
EXTRA.update(bayi=_bayi,losung=_losung,era=_era,panzerglas=_panzerglas)
def _tafel(m,ax,oben,l,h,st,dichte,**k):
    m,ax,o=c(m,float),c(ax,float),c(oben,float); ax/=np.linalg.norm(ax); o-=ax*(o@ax); o/=np.linalg.norm(o); q=np.cross(o,ax); m=m+ax*.06; return [Stueck([[m-o*h/2-q*l/2,m+o*h/2-q*l/2],[m-o*h/2+q*l/2,m+o*h/2+q*l/2]] if False else [[m-o*h/2-q*l/2,m-o*h/2+q*l/2],[m+o*h/2-q*l/2,m+o*h/2+q*l/2]],st,('dir',*ax),dichte=dichte,glatt=False,**k)]
def bayi(m,ax,oben,h,**k): return _tafel(m,ax,oben,h,h,'bayi',2.0,**k)
def losung(m,ax,oben,l,h,text,**k): return _tafel(m,ax,oben,l,h,'losung',k.pop('dichte',1.6),text=text,**k)
def turmnr(m,ax,oben,h,zahl,**k):
    import luft; return luft.nummer(m,ax,oben,h,zahl,**{'farbe':(238,238,228),**k})
def pfeilturm(x0,xs,xn,b,bh,z0,z1,st='sand',era='era',innen=1.35,**k):
    """Turm nach Art des Type 99: gekeilte Pfeilfront beiderseits der Kanone, breite Schultern, Heck mit Breite bh"""
    zm=z0+(z1-z0)*.42; S=[]; h=z1-zm; xr=xn-h*1.75; xu=xn-(zm-z0)*1.5; V=lambda a,b_,c_,d,s,n,**q: viereck(a,b_,c_,d,s,n,glatt=False,**{**k,**q})
    for v in(1,-1):
        S+=[V((xn,v*innen,zm),(xs,v*b,zm),(xs-.5,v*(b-h*.55),z1),(xr,v*innen,z1),era,(1,v*.6,.8)),V((xn,v*innen,zm),(xs,v*b,zm),(xs-.5,v*(b-1.0),z0),(xu,v*innen,z0),st,(1,v*.6,-.8)),V((xs,v*b,zm),(x0,v*bh,zm),(x0+.3,v*(bh-h*.40),z1),(xs-.5,v*(b-h*.55),z1),st,(0,v,.4)),V((xs,v*b,zm),(x0,v*bh,zm),(x0+.8,v*(bh-.9),z0),(xs-.5,v*(b-1.0),z0),st,(0,v,-.5)),V((xn,v*innen,zm),(xr,v*innen,z1),(xr-1.5,v*innen,z0),(xu,v*innen,z0),'dunkel',(0,-v,0),dichte=.5)]
        S+=[V((xr,v*innen,z1),(xs-.5,v*(b-h*.55),z1),(xs-.5,0,z1),(xr,0,z1),st,(0,0,1)),V((xs-.5,v*(b-h*.55),z1),(x0+.3,v*(bh-h*.40),z1),(x0+.3,0,z1),(xs-.5,0,z1),st,(0,0,1))]
    S+=[V((x0,-bh,zm),(x0,bh,zm),(x0+.3,bh-h*.4,z1),(x0+.3,-(bh-h*.4),z1),st,(-1,0,.1)),V((x0,-bh,zm),(x0,bh,zm),(x0+.8,bh-.9,z0),(x0+.8,-(bh-.9),z0),st,(-1,0,-.3)),V((x0+.8,-(bh-.9),z0),(x0+.8,bh-.9,z0),(xs-.5,b-1,z0),(xs-.5,-(b-1),z0),'dunkel',(0,0,-1),dichte=.3)]
    return S+quader(xr-.6,xr+.3,-innen,innen,z0+.1,z1-.1,'graugruen',**k)
def korb(x0,x1,b,z0,z1,n=4,**k):
    """Gitterkorb am Turmheck, x0 hinten"""
    S=[]
    for i in range(n):
        z=z0+(z1-z0)*i/(n-1); P=[(x1,b,z),(x0,b*.92,z),(x0,-b*.92,z),(x1,-b,z)]
        for p,q in zip(P,P[1:]): S+=rohr(p,q,.10,'hell',4,enden=False,**k)
    for p in((x1,b),(x0,b*.92),(x0,b*.31),(x0,-b*.31),(x0,-b*.92),(x1,-b)): S+=rohr((*p,z0),(*p,z1),.11,'hell',4,enden=False,**k)
    return S+quader(x0+.3,x1-.1,-b*.8,b*.8,z0,z0+(z1-z0)*.62,'oliv',**k)+plan(((x0+x1)/2,0,z0+(z1-z0)*.80),b*1.5,(z1-z0)*.24,**k)
def schuerzen(y,X,z0,z1,V=(1,-1),st=('sand','sand'),vorn=0,schraeg=.18,gummi=True):
    """Kettenschuerzen: Platten zwischen den Stellen X (hinten nach vorn); die letzten 'vorn' tragen Reaktivpanzer"""
    S=[]
    for v in V:
        for i,(a,b) in enumerate(zip(X,X[1:])):
            era=i>=len(X)-1-vorn; d=.5 if era else .12; S+=[t for t in quader(a+.06,b-.06,v*y,v*(y+d),z0,z1,'era' if era else st[i%2],seiten='xX'+('Y' if v>0 else 'y')+'Zz')]
        if gummi: S.append(viereck((X[0],v*(y+.02),z0-.7),(X[-1],v*(y+.02),z0-.7),(X[-1],v*(y+.02),z0+.05),(X[0],v*(y+.02),z0+.05),'schwarz',(0,v,0),dichte=.4))
    return S
def rohr125(a,b,r,kn,absauger=.52,**k):
    """glatte Panzerkanone der PLA: Waermeschutzhuelle, dicker Rauchabsauger in der Mitte, Muendungsspiegel"""
    a,b=c(a,float),c(b,float); d=b-a; L=np.linalg.norm(d); d/=L; P=[(0,r*1.7),(L*.05,r*1.7),(L*.07,r*1.25),(L*.24,r*1.22),(L*.245,r*1.36),(L*.265,r*1.36),(L*.27,r*1.2),(L*(absauger-.09),r*1.16),(L*(absauger-.07),r*1.95),(L*(absauger+.06),r*1.95),(L*(absauger+.08),r*1.12),(L*.80,r*1.06),(L*.805,r*1.2),(L*.825,r*1.2),(L*.83,r*1.03),(L*.965,r),(L*.97,r*1.25),(L,r*1.25)]
    return [dreh(a,d,P,'graugruen',14,niet=0,tarn=0,platten=30,knochen=kn,**k),scheibe(b,d,r*1.25,'stahl',14,knochen=kn),scheibe(b+d*.05,d,r*.8,'schwarz',14,dichte=.6,knochen=kn)]+quader(b[0]-.7,b[0]-.2,b[1]-.2,b[1]+.2,b[2]+r*1.2,b[2]+r*1.2+.45,'dunkel',knochen=kn)
def bremse(b,d,r,kn,n=2):
    """Mehrkammer-Muendungsbremse der Haubitzen; b = Muendung"""
    b,d=c(b,float),c(d,float); d/=np.linalg.norm(d); o=np.cross(d,(0,0,1.)); o/=np.linalg.norm(o); S=[dreh(b-d*r*4.4,d,[(0,r),(r*.3,r*1.75),(r*1.8,r*1.75),(r*2.0,r*1.3),(r*2.4,r*1.3),(r*2.6,r*1.75),(r*4.2,r*1.75),(r*4.4,r*1.3)],'lauf',14,knochen=kn),scheibe(b,d,r*1.3,'stahl',14,knochen=kn),scheibe(b+d*.05,d,r*.85,'schwarz',14,knochen=kn)]
    for q in(1.05,3.4):
        for v in(1,-1): S.append(scheibe(b-d*r*(4.4-q)+o*v*r*1.76,o*v,r*.62,'schwarz',8,dichte=.6,knochen=kn))
    return S
def laterne(x,y,z,r,**k):
    """roter Lampion mit goldenen Kappen und Quaste"""
    return [dreh((x,y,z-r),(0,0,1),[(0,r*.42),(r*.25,r*.80),(r*.7,r*1.08),(r*1.3,r*1.08),(r*1.75,r*.80),(r*2,r*.42)],'leuchte',12,farbe=(226,44,28),**k),dreh((x,y,z+r),(0,0,1),[(0,r*.46),(r*.2,r*.46),(r*.22,.03),(r*.9,.05)],'gold',10,**k),dreh((x,y,z-r),(0,0,-1),[(0,r*.46),(r*.2,r*.46),(r*.22,r*.14),(r*1.2,r*.2)],'gold',8,**k)]
