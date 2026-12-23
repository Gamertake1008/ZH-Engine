"""Bauteile des Donnergott-Tempels: Spulen, Isolatoren, Pagodendaecher, Drachenkoepfe, Trommel, Gong, Raeder, Ketten.
Merkmale an Stuecken: s.zier = faellt bei Beschaedigung ab; Stil 'GLUT' = Leuchtnetz, 'KETTE' = laufende Kette, 'team' = Spielerfarbe."""
from fz_stil import *
def e_(v): v=c(v,float); return v/np.linalg.norm(v)
def an(S,kn):
    for s in S: s.knochen=kn
    return S
def zier(S):
    for s in S: s.zier=1
    return S
def beide(f): return f(1)+f(-1)
def basis(ax):
    a=e_(ax); h=c((0,0,1.)) if abs(a[2])<.95 else c((1.,0,0)); e=e_(np.cross(h,a)); return a,e,np.cross(a,e)
def bewege(S,R=None,d=(0,0,0),g=1.,o=(0,0,0)):
    """Stuecke um o drehen und vergroessern, dann verschieben"""
    R=np.eye(3) if R is None else R; o=c(o,float); sp=np.linalg.det(R)<0
    for s in S:
        s.P=(s.P-o)@R.T*g+o+c(d,float); s.N=s.N@R.T; s.gr=tuple(q*g for q in s.gr); s.dreh=s.dreh!=sp
    return S
def rx(g): q=math.radians(g); return c([[1,0,0],[0,math.cos(q),-math.sin(q)],[0,math.sin(q),math.cos(q)]])
def ry(g): return neig_(g)                                   # Nase g Grad hoch
def rz(g): q=math.radians(g); return c([[math.cos(q),-math.sin(q),0],[math.sin(q),math.cos(q),0],[0,0,1]])
def nach(ax): a,e,f=basis(ax); return np.stack([a,e,f],1)      # +x nach ax
# ---------------------------------------------------------------- Grundformen
def quader(x0,x1,y0,y1,z0,z1,st,oben=None,**k): return form.kiste(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(abs(x1-x0),abs(y1-y0),abs(z1-z0)),st,stile={'Z':oben or st},glatt=False,**k)
def stumpf(u,o,z0,z1,st,oben=None,vorn=None,hinten=None,boden=None,cy=0,**k):
    """Koerper mit rechteckiger Grund- und Deckflaeche: u,o = (x hinten, x vorn, halbe Breite hinten, halbe Breite vorn); Hoehen z0, z1 (z1 darf (hinten,vorn) sein)"""
    za,zb=z1 if isinstance(z1,tuple) else (z1,z1); P=lambda q,v,y,z:(q[0 if v<0 else 1],cy+y*q[2 if v<0 else 3],z); U=lambda v,y:P(u,v,y,z0); O=lambda v,y:P(o,v,y,za if v<0 else zb); V=lambda a,b,d,e,s,n:viereck(a,b,d,e,s,n,glatt=False,**k); S=[V(O(-1,1),O(1,1),O(1,-1),O(-1,-1),oben or st,(0,0,1)),V(U(1,1),U(1,-1),O(1,-1),O(1,1),vorn or st,(1,0,.01)),V(U(-1,1),U(-1,-1),O(-1,-1),O(-1,1),hinten or st,(-1,0,.01))]
    for v in(1,-1): S.append(V(U(-1,v),U(1,v),O(1,v),O(-1,v),st,(0,v,.01)))
    return S+([V(U(-1,1),U(1,1),U(1,-1),U(-1,-1),boden,(0,0,-1))] if boden else [])
def kugel(o,r,st,n=12,m=7,**k): r=c(r if np.ndim(r) else (r,)*3,float); return [Stueck([[c(o,float)+r*c((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e))) for a in np.linspace(0,2*pi,n+1)] for e in np.linspace(-pi/2+.02,pi/2-.02,m)],st,tuple(o),zu=True,**k)]
def ring(o,ax,R,r,st,n=20,m=8,**k):
    """Wulst (Torus)"""
    a,e,f=basis(ax); o=c(o,float); G=[[o+(R+r*math.cos(q))*(math.cos(p)*e+math.sin(p)*f)+a*r*math.sin(q) for p in np.linspace(0,2*pi,n+1)] for q in np.linspace(-pi,pi,m+1)]; s=Stueck(G,st,'aussen',zu=True,**k)
    M=c([[o+R*(math.cos(p)*e+math.sin(p)*f) for p in np.linspace(0,2*pi,n+1)]]*(m+1)); N=s.P-M; N/=np.linalg.norm(N,axis=2,keepdims=True); fn=np.cross(s.P[1,1]-s.P[0,0],s.P[0,1]-s.P[1,0]); s.dreh=bool(fn@(s.N[0,0]*0+N[0,0]+N[1,1])<0); s.N=N; return [s]
def schlauch(P,r,st,n=8,kappe=True,**k):
    """Rohr entlang einer Kurve, r = Zahl oder je Punkt"""
    P=c(P,float); m=len(P); R=np.broadcast_to(r,(m,)) if np.ndim(r)==0 else c(r,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); _,e,_=basis(T[0]); G=[]
    for i in range(m):
        e=e-T[i]*(e@T[i]); e/=np.linalg.norm(e); f=np.cross(T[i],e); G.append([P[i]+R[i]*(math.cos(q)*e+math.sin(q)*f) for q in np.linspace(0,2*pi,n+1)])
    S=[Stueck(G,st,'aussen',zu=True,**k)]
    if kappe: S+=[scheibe(P[j],d,R[j],st,n,dichte=.5) for j,d in((0,-T[0]),(-1,T[-1])) if R[j]>.06]
    return S
def kurve(P,n=12):
    """glatte Kurve durch Stuetzpunkte (Catmull-Rom)"""
    P=c(P,float); Q=np.r_[[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]]; O=[]
    for t in np.linspace(0,len(P)-1-1e-9,n): i=int(t); u=t-i; a,b,d,e=Q[i:i+4]; O.append(.5*(2*b+(d-a)*u+(2*a-5*b+4*d-e)*u*u+(3*b-a-3*d+e)*u**3))
    return c(O)
def stange(a,b,r,st,n=6,r2=None,**k): return [dreh(a,c(b,float)-c(a,float),[(0,r),(np.linalg.norm(c(b,float)-c(a,float)),r2 or r)],st,n,**k)]
def leib(sek,st,n=16,p=2,cy=0,**k): return [Stueck([form.ring(q[0],cy,q[1],q[2],q[3],q[4],q[5] if len(q)>5 else p,n) for q in sek],st,'aussen',zu=True,**k)]     # (x, z-Mitte, Breite, oben, unten[, p])
def blatt(P,B,q,st,dicke=.10,**k):
    """flaches, beidseitiges Blatt entlang der Kurve P, halbe Breite je Punkt B, Querrichtung q"""
    P=c(P,float); q=e_(q); T=np.gradient(P,axis=0); S=[]
    n=np.cross(T.mean(0),q); n/=np.linalg.norm(n)
    for v in(1,-1): S.append(Stueck([[p-q*b,p+n*v*dicke,p+q*b] for p,b in zip(P,B)],st,('dir',*(n*v)),**k))
    return S
def bildscheibe(o,ax,r,st,oben=(0,0,1),n=28,**k):
    """runde Tafel mit unverzerrtem Bild (x des Bildes = oben, y = rechts)"""
    a,u=e_(ax),c(oben,float); u=e_(u-a*(u@a)); q=np.cross(u,a); s=scheibe(o,ax,r,st,n,**k); d=s.P-c(o,float); s.UV=np.stack([(d@u)/r/2+.5,(d@q)/r/2+.5],2); s.gr=(2*r,2*r); return [s]
# ---------------------------------------------------------------- Hochspannung
def spule(o,ax,l,r,st='kupfer',n=14,wulst=.13,**k):
    """Drahtwicklung: r = Zahl oder (Anfang, Ende); gerundete Lagen"""
    r0,r1=r if np.ndim(r) else (r,r); m=max(2,int(round(l/(wulst*4)))); P=[(0,r0*.80)]
    for i in range(m): t=i/m; q=r0+(r1-r0)*t; P+=[(l*t+.01,q*(1-wulst*.5)),(l*(t+.5/m),q*(1+wulst*.35)),(l*(t+1/m)-.01,q*(1-wulst*.5))]
    return [dreh(o,ax,P+[(l,r1*.80)],st,n,**k)]
def reif(o,ax,R,r,st='gold',n=20,**k): return ring(o,ax,R,r,st,n,7,**k)
def isolator(o,ax,l,r,n=5,m=12,st='porz',**k):
    """Porzellanisolator mit Schirmen"""
    P=[(0,r*.5)]
    for i in range(n): t=l*i/n; d=l/n; P+=[(t+.10*d,r*.52),(t+.30*d,r),(t+.45*d,r*.95),(t+.80*d,r*.52)]
    return [dreh(o,ax,P+[(l,r*.5)],st,m,ringe=n,**k)]
def glimm(o,ax,l,r,n=12,**k): return [dreh(o,ax,[(0,r*.96),(l*.5,r),(l,r*.96)],'GLUT',n,**k)]
def glutkugel(o,r,**k): return kugel(o,r,'GLUT',12,7,**k)
def funkenspalt(o,ax,l,r,**k):
    """zwei Kugelelektroden mit leuchtendem Spalt dazwischen"""
    a=e_(ax); o=c(o,float); return stange(o,o+a*l*.3,r*.3,'gold',**k)+kugel(o+a*l*.32,r*.6,'gold',8,5,**k)+stange(o+a*l,o+a*l*.7,r*.3,'gold',**k)+kugel(o+a*l*.68,r*.6,'gold',8,5,**k)+glutkugel(o+a*l*.5,r*.75,**k)
def tesla(o,ax,l,r,kopf=1.7,n=14,**k):
    """stehende Spule: Sockel, Wicklung, Porzellanhals, Wulstkopf"""
    a=e_(ax); o=c(o,float); return [dreh(o,a,[(0,r*1.45),(l*.06,r*1.45),(l*.08,r*1.2),(l*.12,r*1.1)],'goldband',n,**k)]+spule(o+a*l*.12,a,l*.58,(r,r*.86),n=n,**k)+isolator(o+a*l*.70,a,l*.18,r*.8,2,n,**k)+reif(o+a*l*.92,a,r*kopf*.72,r*kopf*.30,'gold',n+4,**k)+[scheibe(o+a*l*.92,a,r*kopf*.72,'kupferblech',n,**k)]+kugel(o+a*l*.97,r*.42,'gold',8,5,**k)
def leitung(a,b,hang,r=.10,n=9,st='seil',**k): a,b=c(a,float),c(b,float); return schlauch([a+(b-a)*t-c((0,0,hang*4*t*(1-t))) for t in np.linspace(0,1,n)],r,st,5,False,**k)
def warnschild(m,ax,g=1.2,**k):
    """gelbes Hochspannungszeichen (Dreieck als Tafel)"""
    return tafel(m,ax,g,g,'warnschild',**k)
def tafel(m,ax,l,h,st='tafel',oben=(0,0,1),dichte=1.7,**k):
    m,a,o=c(m,float),e_(ax),c(oben,float); o=e_(o-a*(o@a)); q=np.cross(o,a); m=m+a*.05; return [Stueck([[m-o*h/2-q*l/2,m-o*h/2+q*l/2],[m+o*h/2-q*l/2,m+o*h/2+q*l/2]],st,('dir',*a),dichte=dichte,glatt=False,**k)]
# ---------------------------------------------------------------- Tempelbau
def _firstdrache(o,s,g,**k):
    """Chiwen: geschwungener Drachenschwanz am Firstende, s = Richtung in x"""
    o=c(o,float); return schlauch(kurve([o,o+c((s*.25,0,.9))*g,o+c((-s*.15,0,1.7))*g,o+c((-s*.75,0,1.9))*g],7),[.42*g,.38*g,.26*g,.20*g,.15*g,.10*g,.03*g],'gold',6,False,**k)
def pagode(x,y,z,lx,ly,h,tx=None,ty=0.,schwung=.9,hoch=2.0,glocken=True,quer=False,farbe=None,n=9,m=5,**k):
    """Walmdach mit weit hochgezogenen Ecken; Traufe (lx,ly) bei z, First (tx,ty) in Hoehe h. quer: First laeuft entlang y. hoch = Kruemmung"""
    if quer: return bewege(pagode(x,y,z,ly,lx,h,tx,ty,schwung,hoch,glocken,False,farbe,n,m,**k),rz(90),o=(x,y,0))
    tx=max(.4,lx-ly) if tx is None else tx; o=c((x,y,z),float); T=np.linspace(0,1,m); q={'farbe':farbe} if farbe else {}
    def pt(s,v,t,ax,d=0.):      # s in -1..1 entlang der Traufe, v = Seite
        a=(lx/2+(tx/2-lx/2)*t,ly/2+(ty/2-ly/2)*t); e=schwung*(1-t)**2*abs(s)**3; X=(s*a[0],v*a[1]) if ax=='x' else (v*a[0],s*a[1]); f=1+.05*e; return o+c((X[0]*f,X[1]*f,h*t**hoch+e-d))
    S=[]; U=np.linspace(-1,1,n)
    for ax in 'xy':
        for v in(1,-1):
            no=(0,v,.8) if ax=='x' else (v,0,.8); S+=[Stueck([[pt(s,v,t,ax) for t in T] for s in U],'ziegel',('dir',*no),uv=('x','y'),quer=int(ax=='y'),**q,**k),Stueck([[pt(s,v,0,ax),pt(s,v,0,ax,.34)] for s in U],'traufe',('dir',no[0],no[1],0),**k),Stueck([[pt(s,v,t,ax,.34) for t in(0,.55)] for s in U],'sparren',('dir',0,0,-1),dichte=.6,**k)]
    r=.20 if min(lx,ly)>5 else .13
    for s in(1,-1):
        for v in(1,-1):
            P=[pt(s,v,t,'x')+c((0,0,.10)) for t in np.linspace(0,1,6)]; d=e_(P[0]-P[1])*.8; P=[P[0]+d+c((0,0,.45))]+P; S+=zier(schlauch(P,[.05]+[r]*6,'gold',5,False,**k))
            if glocken: g=pt(s,v,0,'x')-c((0,0,.35)); S+=zier([dreh(g,(0,0,-1),[(0,.05),(.25,.05),(.27,.16),(.7,.26)],'gold',6,**k)])
    top=o+c((0,0,h))
    if ty>0: pass            # abgestumpftes Dach, oben liegt ein Deck
    elif tx>ty: S+=stange(top-c((tx/2+.2,0,-.05)),top+c((tx/2+.2,0,.05)),r*1.5,'gold',6,**k)+zier(_firstdrache(top+c((tx/2,0,0)),1,min(1.,h*.45),**k)+_firstdrache(top-c((tx/2,0,0)),-1,min(1.,h*.45),**k))
    elif tx<1: S+=knauf(top,min(1.,h*.35),**k)
    return S
def knauf(o,g=1.,licht=False,**k): return [dreh(o,(0,0,1),[(-.2*g,.75*g),(0,.80*g),(.25*g,.45*g),(.55*g,.42*g),(.75*g,.62*g),(1.0*g,.66*g),(1.35*g,.40*g),(1.5*g,.14*g),(2.6*g,.02)],'gold',10,**k)]+(glimm(c(o,float)+c((0,0,.62*g)),(0,0,1),.5*g,.70*g,10,**k) if licht else [])
def runddach(x,y,z,r,h,kant=24,schwung=.0,m=6,knauf_=1.,hoch=1.8,**k):
    """Kegeldach wie am Himmelstempel; kant=8 gibt ein Achteck mit gehobenen Ecken"""
    n=24; o=c((x,y,z),float); w_=2*pi/kant
    def pt(a,t,d=0.):
        q=(a%w_)-w_/2; f=math.cos(w_/2)/math.cos(q) if kant<20 else 1.; e=abs(q/(w_/2))**3*schwung*(1-t)**2 if kant<20 else 0; R=(r+(.12*r-r)*t)*f; return o+c((R*math.cos(a),R*math.sin(a),h*t**hoch+e-d))
    A=np.linspace(0,2*pi,n+1); T=np.linspace(0,1,m); S=[Stueck([[pt(a,t) for t in T] for a in A],'ziegel',tuple(o-c((0,0,h))),**k),Stueck([[pt(a,0),pt(a,0,.32)] for a in A],'traufe',tuple(o),**k),Stueck([[pt(a,0,.32),pt(a,.6,.32)] for a in A],'sparren',('dir',0,0,-1),dichte=.6,**k)]
    if kant<20:
        for i in range(kant): a=(i)*w_+1e-6; P=[pt(a,t)+c((0,0,.08)) for t in np.linspace(0,1,5)]; S+=zier(schlauch([P[0]+e_(P[0]-P[1])*.6+c((0,0,.35))]+P,[.04]+[.15]*5,'gold',5,False,**k))
    return S+(knauf(o+c((0,0,h)),knauf_,**k) if knauf_ else [])
def saeule(x,y,z0,z1,r=.32,**k): return [dreh((x,y,z0),(0,0,1),[(0,r*1.7),(.25,r*1.7),(.35,r),(z1-z0-.5,r),(z1-z0-.4,r*1.5),(z1-z0,r*1.6)],'lack',8,leiste=0,**k)]
def gelaender(P,z,h=1.2,st='lack',knopf='gold',ab=2.6,**k):
    """Bruestung mit Pfosten und durchbrochenem Feld"""
    S=[]
    for (a,b),(d,e) in zip(P,P[1:]):
        L=math.hypot(d-a,e-b); n=max(1,round(L/ab)); q=c((-(e-b),d-a,0))/L*.10
        for v in(1,-1): S.append(viereck(c((a,b,z+.1))+q*v,c((d,e,z+.1))+q*v,c((d,e,z+h*.8))+q*v,c((a,b,z+h*.8))+q*v,'fenster' if st=='lack' else st,tuple(q*v),glatt=False,n=n*2,m=1,**k))
        S+=stange((a,b,z+h*.86),(d,e,z+h*.86),.13,st,5,**k)
        for i in range(n+1): p=c((a+(d-a)*i/n,b+(e-b)*i/n,z)); S+=[dreh(p,(0,0,1),[(0,.18),(h,.18),(h+.05,.26),(h+.3,.22),(h+.5,.03)],knopf,6,**k)]
    return S
def trommel(o,ax,r,l,n=28,**k):
    """grosse Trommel: bauchiger Lackkoerper, zwei Felle, Nagelreihen, Goldreifen"""
    a=e_(ax); o=c(o,float); f=lambda t:r*(1+.16*math.sin(pi*t)); S=[dreh(o-a*l/2,a,[(l*t,f(t)) for t in(.10,.25,.4,.5,.6,.75,.90)],'lackwolke',n,g=max(1.6,r*.30),**k)]
    for v in(1,-1): S+=[*bildscheibe(o+a*v*l/2,a*v,r*1.02,'fell',(1,0,0) if abs(a[2])>.7 else (0,0,1),n,dichte=1.2,**k),dreh(o+a*v*l*.38,a*v,[(0,f(.12)*1.02),(.02,f(.12)*1.05),(l*.11,r*1.075),(l*.12+.05,r*1.02)],'goldband',n,**k)]
    return S
def gongscheibe(o,ax,r,**k):
    """Bronzegong: gewoelbte Scheibe mit Buckel und umgelegtem Rand"""
    a=e_(ax); o=c(o,float); P=[(r*.13,.02),(r*.13,r*.12),(r*.10,r*.24),(r*.03,r*.30),(r*.02,r*.55),(0,r*.85),(-r*.04,r)]; S=[dreh(o,a,P,'gong',32,ref=('dir',*a),dichte=1.3,**k),dreh(o-a*.12,a,P,'gong',32,ref=('dir',*-a),dichte=.8,**k),dreh(o,a,[(-r*.04,r*.995),(-r*.05,r*1.03),(-r*.20,r*1.0),(-r*.20,r*.95)],'goldband',32,**k)]
    for s in S[:2]: s.UV[...,0]=(c([p[1] for p in P])/r)[:,None]
    return S
def kabeltrommel(o,ax,r,b,kern=.45,voll=.80,**k):
    a=e_(ax); o=c(o,float); S=[dreh(o-a*b/2,a,[(0,r*voll),(b,r*voll)],'kupfer',20,draht=.5,**k)]
    for v in(1,-1): p=o+a*v*b/2; S+=[dreh(p,a*v,[(-.05,r*.97),(0,r),(.35,r),(.40,r*.97)],'gold',20,**k),scheibe(p+a*v*.40,a*v,r*.98,'nabe',20,dichte=1.1,**k),scheibe(p-a*v*.02,-a*v,r*.98,'lack',20,r0=r*.5,dichte=.6,leiste=0,**k),dreh(p+a*v*.40,a*v,[(0,r*.20),(.35,r*.18),(.4,.02)],'gold',8,**k)]
    return S
# ---------------------------------------------------------------- Drache
def drachenkopf(o,g=1.,ax=(1,0,0),maul=22,farbe=(36,84,150),bart=True,maehne=True,horn=1.,knochen='CHASSIS',augen=True):
    """Kopf entlang +x, Halsansatz bei o, rund 6g lang; offenes Maul mit Zaehnen, Geweih, Barteln, Maehne"""
    k=dict(knochen=knochen); S=leib([(-.3,0,1.15,1.15,1.05),(.8,.20,1.55,1.40,1.05),(1.8,.28,1.62,1.32,.80),(2.7,.18,1.25,1.02,.55),(3.6,.02,.98,.70,.42),(4.6,.02,.98,.66,.42),(5.3,.10,.95,.80,.44),(5.8,.06,.62,.55,.40),(5.95,.02,.05,.05,.05)],'schuppe',16,2.3,g=.62,farbe=farbe,**k)
    S+=[Stueck([[(x,-b,z),(x,b,z)] for x,b,z in((.9,1.25,-.70),(2.4,1.1,-.42),(4,.85,-.40),(5.7,.45,-.36))],'lack',('dir',0,0,-1),leiste=0,dichte=.6,**k)]
    U=leib([(.2,-.75,1.0,.35,.55),(1.4,-.72,1.12,.30,.62),(3.0,-.62,.86,.22,.48),(4.4,-.60,.80,.24,.42),(5.0,-.55,.45,.20,.30),(5.1,-.52,.05,.05,.05)],'bauch',12,2.4,**k)+[Stueck([[(x,-b*.6,-.36),(x,0,-.30),(x,b*.6,-.36)] for x,b in((1.2,.8),(3,.75),(4.6,.4))],'lack',('dir',0,0,1),leiste=0,dichte=.5,**k)]
    for v in(1,-1):
        for i,(x,h) in enumerate(((5.35,.95),(4.6,.42),(3.9,.46),(3.2,.42),(2.6,.36))): S.append(dreh((x,v*(.80 if i else .62),-.28),(.05,0,-1),[(0,.17),(h,.015)],'marmor',5,dichte=.6,**k))
        for x,h in((4.75,.75),(4.0,.40),(3.3,.40)): U.append(dreh((x,v*.55,-.42),(0,0,1),[(0,.15),(h,.015)],'marmor',5,dichte=.6,**k))
        S+=kugel((5.35,v*.50,.72),(.42,.34,.34),'gold',8,5,**k)+schlauch(kurve([(4.4,v*.55,.62),(3.4,v*.85,.95),(2.5,v*1.30,1.50),(1.5,v*1.55,1.75),(.6,v*1.7,2.2)],9),[.12,.2,.26,.34,.36,.32,.24,.14,.04],'gold',6,False,**k)      # Nuestern, Brauen
        S+=kugel((2.35,v*1.20,.92),(.36,.26,.30),'marmor',8,5,**k)+(kugel((2.42,v*1.26,.92),(.36,.28,.31),'GLUT',8,5,**k) if augen else [])
        if horn:
            H=kurve([(.9,v*.75,1.35),(-.3,v*1.15,2.5),(-1.9,v*1.55,3.2),(-3.6,v*1.75,4.2)],9); H=H[0]+(H-H[0])*horn; S+=zier(schlauch(H,c([.34,.32,.29,.26,.23,.19,.15,.09,.02]),'gold',7,False,**k)); m=H[4]; S+=zier(schlauch([m,m+c((-.4,v*.5,.8))*horn,m+c((-1.1,v*.7,1.7))*horn],[.2,.14,.02],'gold',6,False,**k))
        if bart: S+=zier(schlauch(kurve([(5.3,v*.8,.2),(6.0,v*1.6,-.1),(5.2,v*2.5,-.9),(3.4,v*2.9,-.7),(1.6,v*3.3,-1.3)],11),np.linspace(.13,.02,11),'gold',5,False,**k))
        if maehne:
            for i,(y,z,a,l) in enumerate(((1.45,1.1,34,2.6),(1.6,.4,8,2.9),(1.45,-.35,-18,2.6),(1.0,-.95,-42,2.2))): d=c((-1.,v*.55*math.cos(math.radians(a)),.75*math.sin(math.radians(a)))); p=c((.8-.15*i,v*y,z)); S+=zier(blatt([p,p+d*l*.45,p+d*l*.8+c((0,0,.25)),p+d*l+c((0,0,.7))],[.55,.48,.26,.02],(0,-v*.5*math.sin(math.radians(a)),1),('kupferblech','gold')[i%2],dichte=.8,**k))
    if bart:
        for i,x in enumerate((3.6,2.7,1.8)): U+=blatt([(x,0,-.95),(x-.5,0,-1.7),(x-1.3,0,-2.3-.2*i)],[.30,.26,.02],(1,0,.4),'gold',dichte=.7,**k)
    if maehne:
        for i in range(4): p=c((1.2-.7*i,0,1.5-.05*i)); S+=blatt([p,p+c((-.5,0,.75)),p+c((-1.4,0,1.15))],[.5,.34,.02],(1,0,.3),'gold',dichte=.7,**k)
    bewege(U,ry(-maul),o=(.6,0,-.5)); return bewege(S+U,nach(ax) if tuple(ax)!=(1,0,0) else None,o,g)
def kralle(o,ax,g=1.,finger=3,**k):
    """Drachenklaue als Greifer; oeffnet sich in Richtung ax"""
    S=kugel((0,0,0),.62,'gold',10,6,**k)
    for i in range(finger):
        q=2*pi*i/finger+.5; e=c((0,math.cos(q),math.sin(q))); x=c((1.,0,0)); S+=schlauch(kurve([e*.3,e*1.25+x*.7,e*1.45+x*1.9,e*.75+x*3.0],8),[.34,.36,.34,.31,.27,.22,.14,.03],'schuppe',7,False,g=.5,**k)+schlauch([e*1.38+x*2.2,e*.78+x*3.02,e*.25+x*3.45],[.26,.17,.02],'gold',6,False,**k)
    return bewege(S,nach(ax),o,g)
# ---------------------------------------------------------------- Raeder und Ketten
def rad(m,r,b,v,zwei=False,**k):
    m=c(m,float); S=[dreh(m-(0,b/2,0),(0,1,0),[(0,r*.80),(b*.06,r*.93),(b*.20,r),(b*.80,r),(b*.94,r*.93),(b,r*.80)],'reifen',18,dichte=.8,**k),dreh(m+(0,v*b/2,0),(0,-v,0),[(0,r*.80),(b*.12,r*.76)],'gold',18,ref='innen',dichte=.6,**k),scheibe(m+(0,v*b*.40,0),(0,v,0),r*.78,'nabe',18,dichte=1.1,**k),scheibe(m-(0,v*b/2,0),(0,-v,0),r*.80,'dunkel',14,dichte=.3,**k)]
    return S+[dreh(m+(0,v*b*.40,0),(0,v,0),[(0,r*.30),(b*.10,r*.27),(b*.16,r*.16),(b*.26,r*.12),(b*.28,.02)],'gold',10,**k)]
def raeder(K,X,y,r,b,ab=0):
    S=[]
    for i,q in enumerate(X):
        x,ra,ya=(q if isinstance(q,tuple) else (q,r,y))
        for j,v in((1,1),(2,-1)): kn=f'TIRE{2*(i+ab)+j:02}'; K[kn]=('CHASSIS',(x,v*ya,ra)); S+=rad((x,v*ya,ra),ra,b,v,knochen=kn)
        S+=stange((x,-ya,ra),(x,ya,ra),.32,'stahl',6,dichte=.5)
    return S
def schwinge(x,v,y0,y1,z,r,a0=10,a1=170,n=10,st='nachtwolke',**k):
    """Radlauf als geschwungene Welle: vorn und hinten nach oben gezogen"""
    A=np.radians(np.linspace(a0,a1,n+1)); s=lambda i:.55*abs(2*i/n-1)**4; P=[(x+(r+s(i))*math.cos(q),z+(r+s(i)*1.3)*math.sin(q)) for i,q in enumerate(A)]; return [Stueck([[(p,v*y0,q),(p,v*y1,q)] for p,q in P],st,(x,v*(y0+y1)/2,z-1),g=1.8,**k),Stueck([[(p,v*y1,q),(p,v*y1,q-.38)] for p,q in P],'gold',('dir',0,v,0),dichte=.7,**k),Stueck([[(p,v*y0,q-.1),(p,v*y1,q-.1)] for p,q in P],'dunkel',('gegen',x,v*(y0+y1)/2,z),dichte=.3,**k)]
PER=3.4
def kettenbild(n=128):
    """vier Glieder, Laufrichtung waagrecht: Wolkenstollen aus dunklem Stahl, Mittelzahn und Bolzen aus Bronze"""
    r=np.random.default_rng(77); X,Y=np.meshgrid(np.arange(n)*4/n%1,np.abs(np.arange(n)/(n-1)-.5)*2); I=np.ones((n,n,3))*c((62,66,80.)); X2=(X+.18*np.cos(Y*pi))%1; I*=np.where(X2<.13,.25,1)[...,None]; I*=np.where((X2>.34)&(X2<.60)&(Y<.84),1.65,1)[...,None]; I*=np.where((X2>=.60)&(X2<.68)&(Y<.84),.42,1)[...,None]
    I=np.where(((Y>.86)&(np.hypot((X2-.55)*1.3,(Y-.93)*5)<.33))[...,None],c((206,158,70.)),I); I=np.where(((Y<.10)&(X2>.25)&(X2<.72))[...,None],c((190,140,60.)),I); return np.clip(I*(.80+.34*r.random((n,n,1))),0,255).astype(np.uint8)
def _huelle(R,n=18):
    P=sorted((x+r*math.cos(q),z+r*math.sin(q),x,z,r) for x,z,r in R for q in np.linspace(0,2*pi,n,endpoint=False)); K=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]); O=[]
    for Q in(P,P[::-1]):
        H=[]
        for p in Q:
            while len(H)>1 and K(H[-2],H[-1],p)<=1e-7: H.pop()
            H.append(p)
        O+=H[:-1]
    return O
def kette(K,y,b,R,lauf,nr=1,dick=.5,V=(1,-1)):
    """Gleiskette auf beiden Seiten; R = Raeder (x,z,r) der Umhuellung, lauf = sichtbare Rollen; erstes und letztes Rad sind Zahnraeder"""
    S=[]
    for v in V:
        H=_huelle(R); H.append(H[0]); A,I=[],[]
        for p,q in zip(H,H[1:]):
            n=int(math.hypot(q[0]-p[0],q[1]-p[1])//5)+1; i_=lambda p:(p[2]+(p[0]-p[2])*(1-dick/p[4]),p[3]+(p[1]-p[3])*(1-dick/p[4])); a,d=i_(p),i_(q)
            for t in range(n): t/=n; A.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)); I.append((a[0]+(d[0]-a[0])*t,a[1]+(d[1]-a[1])*t))
        A.append(A[0]); I.append(I[0]); m=(np.mean([r[0] for r in R]),v*y,np.mean([r[1] for r in R])); y0,y1=v*y-b/2,v*y+b/2; L=np.r_[0,np.cumsum([math.hypot(q[0]-p[0],q[1]-p[1]) for p,q in zip(A,A[1:])])]; L=L/L[-1]*round(L[-1]/PER)
        s=Stueck([[(p[0],y0,p[1]),(p[0],y1,p[1])] for p in A],'KETTE',m,knochen=f"TREADS{'L' if v>0 else 'R'}{nr:02}"); s.T=np.stack([np.stack([-L,-L],1),np.tile([.02,.98],(len(A),1))],2); S.append(s)
        for q,yy in((1,y1),(-1,y0)): S.append(Stueck([[(p[0],yy,p[1]) for p in A],[(p[0],yy,p[1]) for p in I]],'kettenrand',('dir',0,q,0),dichte=.7))
        S.append(Stueck([[(p[0],y0,p[1]),(p[0],y1,p[1])] for p in I],'dunkel','innen',dichte=.35)); M=[(p[0],v*y,p[1]) for p in I]; S.append(Stueck([M,[(m[0]+(p[0]-m[0])*.02,v*y,m[2]+(p[2]-m[2])*.02) for p in M]],'dunkel',('dir',0,v,0),dichte=.3))
        for i,(x,z,r) in enumerate(lauf):
            r=r-dick-.03; g=v*(y+b/2-.10); e=i in(0,len(lauf)-1); S+=[dreh((x,g-v*b*.40,z),(0,v,0),[(0,r),(b*.40-.15,r),(b*.40,r*.92)],'gold' if e else 'reifen',16,dichte=.5),scheibe((x,g,z),(0,v,0),r*.92,'zahnrad' if e else 'rolle',16,dichte=1.1),dreh((x,g,z),(0,v,0),[(0,r*.26),(.24,r*.20),(.24,.02)],'gold',8,dichte=.7)]
        K[f"TREADFX{(1 if v>0 else 2)+2*(nr-1):02}"]=('CHASSIS',(max(r[0] for r in R),v*y,.2))
    return S
# ---------------------------------------------------------------- Anbauten
def laterne(x,y,z,r=.5,**k):
    """Porzellanlicht: weiss-blaue Kugel mit Goldkappen, innen leuchtend"""
    return kugel((x,y,z),(r,r,r*1.1),'porz',10,6,ringe=3,**k)+kugel((x,y,z),(r*1.05,r*1.05,r*.72),'GLUT',10,5,**k)+[dreh((x,y,z+r*.85),(0,0,1),[(0,r*.62),(r*.25,r*.62),(r*.30,r*.2),(r*.7,r*.12)],'gold',8,**k),dreh((x,y,z-r*.85),(0,0,-1),[(0,r*.62),(r*.25,r*.62),(r*.30,r*.2),(r*.8,.02)],'gold',8,**k)]
def scheinwerfer(x,y,z,r=.5,ax=(1,0,0),**k): a=e_(ax); o=c((x,y,z),float); return [dreh(o-a*r*1.3,a,[(0,r*.4),(r*.6,r*.95),(r*1.2,r*1.1),(r*1.3,r*1.1)],'gold',10,**k),scheibe(o-a*.04,a,r,'marmor',10,**k),scheibe(o+a*.04,a,r*.92,'GLUT',10,**k)]
def auspuff(x,y,z,h=2.6,r=.42,ax=(0,0,1),**k): a=e_(ax); o=c((x,y,z),float); return [dreh(o,a,[(0,r),(h*.3,r),(h*.32,r*1.3),(h*.72,r*1.3),(h*.74,r),(h*.9,r),(h,r*1.35)],'kupferblech',10,**k),scheibe(o+a*h*.97,a,r*1.1,'schwarz',10,dichte=.4,**k)]
def teamfeld(a,b,d,e,aus,**k): return [viereck(a,b,d,e,'team',aus,glatt=False,**k)]
def teamseite(x0,x1,y,z0,z1,v,y1=None,**k): y1=y if y1 is None else y1; return teamfeld((x0,v*y,z0),(x1,v*y,z0),(x1,v*y1,z1),(x0,v*y1,z1),(0,v,.1),**k)
def teamdeck(x0,x1,y0,y1,z,z1=None,**k): z1=z if z1 is None else z1; return teamfeld((x0,y0,z),(x1,y0,z1),(x1,y1,z1),(x0,y1,z),(0,0,1),**k)
def teamring(o,ax,r0,r1,n=20,**k): return [scheibe(o,ax,r1,'team',n,r0=r0,**k)]
def fahne(x,y,z,h,l=3.,b=1.6,**k):
    """Banner in Spielerfarbe an goldener Stange, weht nach hinten"""
    S=stange((x,y,z),(x,y,z+h),.12,'gold',5,**k)+kugel((x,y,z+h+.2),.26,'gold',6,4,**k)
    for v in(1,-1): S.append(Stueck([[(x-.1-l*s,y+v*.03+.3*math.sin(s*6),z+h-.3-b*q*(1-.35*s)-.4*s*s) for q in(0,.5,1)] for s in np.linspace(0,1,7)],'team',('dir',0,v,0),**k))
    return zier(S)
def zierband(x0,x1,b0,b1,z,h,st='leiwen',**k):
    """umlaufendes Donnermusterband an einem rechteckigen Kasten (halbe Breiten b0 hinten, b1 vorn)"""
    P=[(x0,-b0),(x1,-b1),(x1,b1),(x0,b0),(x0,-b0)]; m=c(((x0+x1)/2,0)); S=[]
    for a,b in zip(P,P[1:]): n=c((b[1]-a[1],-(b[0]-a[0]),0.)); n/=np.linalg.norm(n); a,b=c((*a,z))+n*.05,c((*b,z))+n*.05; S.append(viereck(a,b,b+c((0,0,h)),a+c((0,0,h)),st,tuple(n),glatt=False,**k))
    return S
