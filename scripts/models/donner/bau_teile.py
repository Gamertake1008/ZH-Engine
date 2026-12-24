"""Bauteile des Donnergott-Tempels: Daecher mit echten Ziegelrippen, Kupferspulen, Porzellan-Isolatoren, Trommeln, Drachen."""
from bau_stil import *; from form import dreh,scheibe,viereck,kiste,rohr
# ---------------------------------------------------------------- Linienzuege und Profile
def recht(ax,ay,x=0,y=0): return c([(x+ax,y-ay),(x+ax,y+ay),(x-ax,y+ay),(x-ax,y-ay)],float)     # Seite 0 zeigt nach +x
def neck(n,r,x=0,y=0,a0=None): a0=-180/n if a0 is None else a0; return c([(x+r*math.cos(math.radians(a0+360*i/n)),y+r*math.sin(math.radians(a0+360*i/n))) for i in range(n)])
def weiter(P,d):
    """Vieleck um d nach aussen"""
    n=len(P); O=[]
    for i in range(n):
        a,b=P[i]-P[i-1],P[(i+1)%n]-P[i]; na,nb=(c((v[1],-v[0]))/np.linalg.norm(v) for v in(a,b)); m=na+nb; O.append(P[i]+m*d/max(.3,(m@na)))
    return c(O)
def aus_(P,i): v=P[(i+1)%len(P)]-P[i]; return c((v[1],-v[0],0.))/np.linalg.norm(v)
def zug(P,prof,stil,seiten=None,glatt=False,**k):
    """Profil [(nach aussen, z)] entlang eines Vielecks"""
    R=[weiter(P,d) if abs(d)>1e-6 else P for d,_ in prof]; n=len(P); O=[]
    for i in range(n) if seiten is None else seiten: j=(i+1)%n; O.append(Stueck([[(*R[q][e],z) for q,(_,z) in enumerate(prof)] for e in(i,j)],stil,('dir',*(aus_(P,i)+(0,0,.3))),glatt=glatt,**k))
    return O
def deckel(P,z,stil,innen=None,**k):
    """waagrechte Flaeche; innen = Vieleck fuer ein Loch, sonst Rechteck/Faecher"""
    n=len(P)
    if innen is None and n==4: return [viereck((*P[3],z),(*P[0],z),(*P[1],z),(*P[2],z),stil,(0,0,1),**k)]
    m=P.mean(0); I_=P*0+m if innen is None else innen; Q=[i%n for i in range(n+1)]; return [Stueck([[(*(I_[i]*(1-t)+P[i]*t),z) for i in Q] for t in(.02,.5,1)],stil,('dir',0,0,1),uv=('x','y'),**k)]
def schlauch(P,r,stil,n=7,zu=False,**k):
    """Rohr entlang von Punkten, r Zahl oder Liste"""
    P=c(P,float); m=len(P); r=np.broadcast_to(r,(m,)); T=np.gradient(P,axis=0); T/=np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-9); u=np.cross(T[0],(0,0,1.) if abs(T[0][2])<.9 else (1.,0,0)); G=[]; a=np.linspace(0,2*math.pi,n+1)
    for p,t,q in zip(P,T,r): u=u-t*(u@t); u/=np.linalg.norm(u); v=np.cross(t,u); G.append([p+q*(math.cos(x)*u+math.sin(x)*v) for x in a])
    return [Stueck(G,stil,'aussen',zu=True,**k)]
def kurve(P,n):
    """glatte Kurve durch Punkte (Catmull-Rom)"""
    P=c(P,float); Q=np.concatenate([[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]]); O=[]
    for t in np.linspace(0,len(P)-1-1e-9,n): i=int(t); u=t-i; a,b,d,e=Q[i:i+4]; O.append(.5*(2*b+(d-a)*u+(2*a-5*b+4*d-e)*u*u+(3*b-a-3*d+e)*u**3))
    return c(O)
def kugel(p,r,stil,n=16,**k): return [dreh(p,(0,0,1),[(-r*math.cos(a),max(.01,r*math.sin(a))) for a in np.linspace(0,math.pi,max(5,n//2+1))],stil,n,**k)]
def wulst(p,R,r,stil,n=24,m=8,ax=(0,0,1),**k): return [dreh(p,ax,[(r*math.sin(a),R-r*math.cos(a)) for a in np.linspace(0,2*math.pi,m+1)],stil,n,ref='aussen' if 0 else ('dir',0,0,0),**k)] if 0 else _wulst(p,R,r,stil,n,m,ax,**k)
def _wulst(p,R,r,stil,n,m,ax,**k):
    M=richte(ax); p=c(p,float); return [Stueck([[p+M@c(((R+r*math.cos(b))*math.cos(a),(R+r*math.cos(b))*math.sin(a),r*math.sin(b))) for b in np.linspace(0,2*math.pi,m+1)] for a in np.linspace(0,2*math.pi,n+1)],stil,'aussen',zu=True,**k)]
# ---------------------------------------------------------------- Dach
def dach(P,In,z,h,wand=None,auf=1.6,rund=False,rippe=1.9,grat=.34,first='gold',spitzen=True,traufe=.8,stil='ziegel',bauch=.38,**k):
    """geschwungenes Dach vom Traufvieleck P zum oberen Vieleck In; wand = Vieleck darunter (Untersicht)"""
    n=len(P); m=P.mean(0); O=[]; t_=(0,.12,.3,.55,.8,1); s_=(0,.04,.12,.28,.5,.72,.88,.96,1) if not rund else (0,.5,1); pr=lambda t:bauch*t+(1-bauch)*t*t; U=[]
    def ort(i,s,t):
        j=(i+1)%n; e=0 if rund else abs(2*s-1); q=(P[i]*(1-s)+P[j]*s)*(1-t)+(In[i]*(1-s)+In[j]*s)*t; q=m+(q-m)*(1+.055*e**6*(1-t)**2); return c((*q,z+h*pr(t)+auf*e**5*(1-t)**1.8))
    if rund:      # ein Mantel ringsum
        S_=[(i,0.) for i in range(n)]+[(0,0.)]; O.append(Stueck([[ort(i,s,t) for i,s in S_] for t in t_],stil,'aussen',zu=True,**k)); tr=[ort(i,s,0) for i,s in S_]; O.append(Stueck([[q-(0,0,traufe) for q in tr],tr],'traufe','aussen',zu=True,glatt=True))
        if wand is not None: W=[(*wand[i%n],z-.1) for i in range(n+1)]; O.append(Stueck([[tr[a]-(0,0,traufe),c(W[a])] for a in range(n+1)],'untersicht',('dir',0,0,-1),dichte=.5))
    for i in range(n) if not rund else ():
        a=aus_(P,i); O.append(Stueck([[ort(i,s,t) for s in s_] for t in t_],stil,('dir',*(a+(0,0,.8))),**k)); tr=[ort(i,s,0) for s in s_]; O.append(Stueck([[q-(0,0,traufe) for q in tr],tr],'traufe',('dir',*a),glatt=False))
        if wand is not None: j=(i+1)%n; O.append(Stueck([[q-(0,0,traufe),c((*(wand[i]*(1-s)+wand[j]*s),z-.1))] for q,s in zip(tr,s_)],'untersicht',('dir',0,0,-1),dichte=.5))
    # Rippen
    RI=[]
    def lege(L,q):     # L: Punkte auf dem Dach, q: Richtung quer
        L=c(L); d=np.gradient(L,axis=0); o=np.cross(d,q); o/=np.linalg.norm(o,axis=1,keepdims=True); o*=np.sign(o[:,2:3]); b=.30; G=np.stack([L-q*b-o*.05,L+o*.40,L+q*b-o*.05],1)
        RI.append(Stueck(G,'rippe',('dir',*o.mean(0)),farbe=k.get('farbe',NACHT),dichte=.8))
    def eins_():
        u=max(RI,key=lambda s:s.gr[0])
        for s in RI:
            if s is not u: s.von=u
        O.extend(RI)
    if rund:
        R=np.linalg.norm(P-m,axis=1).max(); N_=max(8,int(2*math.pi*R/rippe)); N_-=N_%4
        for a in range(N_):
            f=a/N_*n; i=int(f); s=f-i; te=1. if a%4==0 else .72 if a%2==0 else .42; L=[ort(i,s,te*t) for t in(0,.22,.55,1)]; q=np.cross((0,0,1.),L[0]-L[-1]); lege(L,q/np.linalg.norm(q))
        eins_()
    else:
        for i in range(n):
            j=(i+1)%n; la,lb=np.linalg.norm(P[j]-P[i]),np.linalg.norm(In[j]-In[i]); q=c((*(P[j]-P[i]),0.))/la; N_=max(1,int((la-1.2)/rippe))
            for a in range(N_):
                o=(a-(N_-1)/2)*rippe; te=1. if abs(o)<lb/2-.2 or la<=lb else min(1,(la/2-abs(o)-.25)/(la/2-lb/2)); 
                if te>.08: L=[ort(i,.5+o/(la+(lb-la)*te*t),te*t) for t in(0,.2,.5,1)]; lege(L,q)
        if RI: eins_()
        for i in range(n):  # Grate mit hochgezogenen Hoernern
            L=[ort(i,0,t)+(0,0,.15) for t in(0,.12,.3,.55,.8,1)]; d=L[0]-L[1]; d[2]=0; d/=np.linalg.norm(d); O+=schlauch([L[0]+d*grat*4.4+(0,0,grat*5.2),L[0]+d*grat*3.0+(0,0,grat*2.4),L[0]+d*grat*1.2+(0,0,grat*.6)]+L,[.05,grat*.55,grat*.9]+[grat]*6,first,6)
            if spitzen: O+=kugel(L[1]+(0,0,grat*2.2),grat*1.15,'porzellan',8)+rohr(L[1],L[1]+(0,0,grat*1.4),grat*.5,'gold',5,enden=False)
    return O
def walm(ax,ay,z,h,x=0,y=0,wand=None,first='team',kurz=.80,hoerner=True,fh=1.0,**k):
    """Walmdach; First entlang der laengeren Seite, an den Enden kupferne Fanghoerner mit Porzellankugel"""
    q=ay>ax; a,b=(ay,ax) if q else (ax,ay); r=max(.4,a-b*kurz); In=recht(.3,r,x,y) if q else recht(r,.3,x,y); O=dach(recht(ax,ay,x,y),In,z,h,wand,**k); e=(lambda u,v:c((x+v,y+u,0.))) if q else (lambda u,v:c((x+u,y+v,0.))); O+=kiste(e(0,0)+(0,0,z+h+fh*.45),(1.2,2*r+.6,fh) if q else (2*r+.6,1.2,fh),first,seiten='xXyYZ')+[t for v in(1,-1) for t in kiste(e(0,v*.62)+(0,0,z+h+fh*.12),(.34,2*r+.8,.5) if q else (2*r+.8,.34,.5),'gold',seiten='xXyYZ')]
    if hoerner:
        for s in(1,-1): p=e(s*(r+.3),0)+(0,0,z+h+fh*.8); d=e(s,0)-e(0,0); g=fh; O+=schlauch(kurve([p-d*.8*g,p+d*.5*g+(0,0,.7*g),p+d*.9*g+(0,0,2.*g),p+d*.1*g+(0,0,3.0*g),p-d*.5*g+(0,0,2.4*g)],9),[.62*g,.6*g,.55*g,.5*g,.42*g,.35*g,.28*g,.2*g,.08*g],'kupfer',7)+rohr(p+(0,0,0),p+(0,0,2.2*g),.14*g,'gold',5,enden=False)
    return O
def satteldach(ax,ay,z,h,x=0,y=0,giebel='lackwand',first='team',auf=1.1,rippe=1.9,fh=1.,**k):
    """zwei Haenge, First entlang x; Giebel sichtbar"""
    P=recht(ax,ay,x,y); O=[]; In=recht(ax,.3,x,y); q=dach(P,In,z,h,None,auf,rippe=rippe,spitzen=False,**k); O=[]
    s_=(0,.04,.12,.28,.5,.72,.88,.96,1)
    f=lambda u,v,t:c((x+u*ax,y+v*(ay*(1-t)+.3*t),z+h*(.38*t+.62*t*t)+auf*abs(u)**4*(1-t)**1.5)); t_=(0,.12,.3,.55,.8,1); U=np.linspace(-1,1,9); vor=None
    for v in(1,-1):
        O.append(Stueck([[f(u,v,t) for u in U] for t in t_],'ziegel',('dir',0,v,.8))); tr=[f(u,v,0) for u in U]; O.append(Stueck([[p-(0,0,.8) for p in tr],tr],'traufe',('dir',0,v,0),glatt=False)); O.append(Stueck([[p-(0,0,.8) for p in tr],[c((p[0],y+v*ay*.7,z-.2)) for p in tr]],'untersicht',('dir',0,0,-1),dichte=.5)); N_=int(2*ax/rippe)
        for a in range(N_):
            u=(a-(N_-1)/2)*rippe/ax; L=c([f(u,v,t) for t in(0,.2,.5,1)]); d=np.gradient(L,axis=0); o=np.cross(d,(1.,0,0)); o/=np.linalg.norm(o,axis=1,keepdims=True); o*=np.sign(o[:,2:3]); e=c((.3,0,0)); G=np.stack([L-e-o*.05,L+o*.4,L+e-o*.05],1)
            if vor is None: vor=Stueck(G,'rippe',('dir',0,v,1),dichte=.8); O.append(vor)
            else: n=Stueck(G,'rippe',('dir',0,v,1)); n.von=vor; O.append(n)
        for u in(1,-1): L=[f(u,v,t)+(0,0,.15) for t in t_]; O+=schlauch([L[0]+(0,v*1.5,1.9),L[0]+(0,v*.9,.8)]+L,[.05,.3]+[.36]*6,'gold',6); O.append(Stueck([[f(u,v,t)-(0,0,d) for d in(1.0,-.1)] for t in t_],'lack',('dir',u,0,0),dichte=.7))
    for u in(1,-1):
        X=x+u*(ax-1.6); T=(0,.25,.5,.75,1); O.append(Stueck([[(X,y+v*(ay*.9*(1-t)+.05),z-.6+(h+.4)*(.38*t+.62*t*t)) for v in(-1,1)] for t in T],giebel,('dir',u,0,0),glatt=False)); O+=scheibe_blitz((X+u*.12,y,z+h*.30),(u,0,0),h*.21)
    O+=kiste((x,y,z+h+fh*.45),(2*ax-.6,1.1,fh),first,seiten='xXyYZ')+[t for v in(1,-1) for t in kiste((x,y+v*.62,z+h+fh*.12),(2*ax-.4,.34,.5),'gold',seiten='xXyYZ')]
    for s in(1,-1): p=c((x+s*(ax-.3),y,z+h+fh*.8)); d=c((s,0,0)); O+=schlauch(kurve([p-d*.8,p+d*.5+(0,0,.7),p+d*.9+(0,0,2.),p+d*.1+(0,0,3.),p-d*.5+(0,0,2.4)],9),c((.62,.6,.55,.5,.42,.35,.28,.2,.08))*fh,'kupfer',7)
    return O
def scheibe_blitz(p,ax,r): M=richte(ax); p=c(p,float); return [dreh(p,ax,[(0,r*1.12),(.25,r*1.12),(.3,r*.95)],'gold',18),*bewege([scheibe((0,0,0),(0,0,1),r,'fell',18,zg=1.1,z='dian',uv=('x','y'))],p+M[:,2]*.2,R=M)]
def knauf(p,g,n=10):
    """Spitze: goldene Knolle, Porzellanscheiben, Fangspitze"""
    x,y,z=p; return [dreh(p,(0,0,1),[(q*g,v*g) for q,v in((-.4,1.3),(0,1.35),(.4,1.0),(.7,.6))],'gold',n)]+iso((x,y,z+.7*g),1.8*g,.85*g,3)+[dreh((x,y,z+2.5*g),(0,0,1),[(q*g,v*g) for q,v in((0,.35),(.3,.8),(.8,.95),(1.3,.55),(1.6,.18),(3.6,.03))],'elektrode',n)]
# ---------------------------------------------------------------- Hochspannung
_iso={}
def iso(p,l,r,d=4,ax=(0,0,1),n=8):
    """Porzellan-Isolator aus d Scheiben zwischen zwei Kupferkappen"""
    key=(d,n,round(l/r*2)); 
    if key not in _iso:
        q=.84/d; pr=[(.08,.36)]
        for i in range(d): a=.08+i*q; pr+=[(a+q*.25,.38),(a+q*.38,1-.05*i),(a+q*.62,.9-.05*i)]
        pr+=[(.92,.36)]; L=round(l/r*2)/2; _iso[key]=[dreh((0,0,0),(0,0,1),[(t*L,v) for t,v in pr],'porzellan',n,d=d,dichte=1.3),dreh((0,0,0),(0,0,1),[(0,.5),(.09*L,.5),(.09*L,.3)],'kupfer',6,dichte=.7),dreh((0,0,0),(0,0,1),[(.9*L,.3),(.9*L,.46),(L,.46),(L,.02)],'kupfer',6,dichte=.7)]
    O=kopie(_iso[key],p,R=richte(ax),g=1.); L=round(l/r*2)/2; M=richte(ax); p=c(p,float); O=[]
    for s in _iso[key]:
        m=kopie([s])[0]; V=s.P*c((r,r,l/L)); m.P=V@M.T+p; m.N=s.N@M.T; O.append(m)
    return O
def spule(p,r,h,w,n=24,ax=(0,0,1),stil='kupfer',farbe=KUPFER,grob=False,**k):
    """dicke Kupferwicklung mit w Windungen, echte Wuelste"""
    pr=[]
    for i in range(w): a,b=i/w,(i+1)/w; e=(b-a)*h; pr+=[(a*h+.02*e,r*.955),(a*h+.5*e,r*1.0)] if grob else [(a*h+.02*e,r*.955),(a*h+.28*e,r*1.0),(a*h+.72*e,r*1.0)]
    pr+=[(h,r*.955)]; return [dreh(p,ax,pr,stil,n,w=w,farbe=farbe,**k)]
def teslaspule(p,r,h,w,n=22,fuss=True,ring=1.45,kopf='ring',staebe=6,grob=False):
    """stehende Spule: Porzellanfuss, Primaerring, Wicklung, Fuehrungsstaebe, Kopfelektrode"""
    x,y,z=p; O=[]
    if fuss: f=h*.10; O+=[dreh(p,(0,0,1),[(0,r*1.35),(f*.35,r*1.35),(f*.4,r*1.1),(f*.6,r*1.32),(f*.85,r*1.32),(f,r*1.05),(f*1.02,r*.85)],'blauweiss',n,dichte=.9)]; z+=f; h-=f
    O+=spule((x,y,z),r,h*.86,w,n,grob=grob); O+=_wulst((x,y,z+h*.10),r*1.32,r*.13,'kupfer',n,6,(0,0,1)); O+=[dreh((x,y,z+h*.86),(0,0,1),[(0,r*1.10),(h*.05,r*1.10),(h*.05,r*.7),(h*.14,r*.42)],'gold',n)]
    Q=[]
    for i in range(staebe): a=2*math.pi*(i+.5)/staebe; q=(x+r*1.10*math.cos(a),y+r*1.10*math.sin(a)); Q+=kopie(Q[:1],(q[0],q[1],z)) if 0 else rohr((*q,z),(*q,z+h*.87),r*.07,'porzellan',5,enden=False,dichte=.5)
    O+=Q; zt=z+h
    if kopf=='ring': O+=_wulst((x,y,zt+r*.18),r*ring*.78,r*.30,'elektrode',n,8,(0,0,1))+[dreh((x,y,zt-r*.05),(0,0,1),[(0,r*.42),(r*.1,r*.85),(r*.26,r*.85),(r*.4,.02)],'gold',n)]
    if kopf=='kugel': O+=kugel((x,y,zt+r*.75),r*.95,'elektrode',n)
    return O
def kabel(a,b,durch=1.5,r=.16,n=9): a,b=c(a,float),c(b,float); return schlauch([a+(b-a)*t-(0,0,4*durch*t*(1-t)) for t in np.linspace(0,1,n)],r,'kabel',5,dichte=.6)
def trafo(x,y,z,l=8,b=5,h=5,a=0,iso_=3):
    """Umspanner: Kessel mit Kuehlrippen, Durchfuehrungen aus Porzellan, Ausdehnungsgefaess"""
    O=kiste((0,0,h/2+.6),(l,b,h),'eisen',farbe=(58,66,92))+kiste((0,0,.3),(l+1,b+1,.6),'werkstein',seiten='xXyYZ')+[t for v in(1,-1) for t in kiste((0,v*(b/2+.55),h/2+.7),(l*.84,1.1,h*.78),'kuehler',seiten='xXyYZ')]+kiste((0,0,h+.7),(l+.5,b+.5,.35),'gold',seiten='xXyYZ')+rohr((-l*.3,-b*.25,h+2.3),(l*.3,-b*.25,h+2.3),.85,'eisen',10,farbe=(120,30,24))+[t for u in(-1,1) for t in rohr((u*l*.2,-b*.25,h+.8),(u*l*.2,-b*.25,h+1.6),.2,'eisen',5)]
    for i in range(iso_): O+=iso(((i-(iso_-1)/2)*l*.8/max(1,iso_-1),b*.22,h+.8),3.0,.75,4,ax=(0,.18,1))
    return bewege(O,(x,y,z),a)
# ---------------------------------------------------------------- Trommel, Drache
def trommel(r,l,n=32,z='lei',dreh_=0,kette=True):
    """Trommel, Achse z, Mitte im Ursprung"""
    O=[dreh((0,0,-l/2),(0,0,1),[(l*t,r*(1+.13*math.sin(math.pi*t))) for t in np.linspace(0,1,9)],'trommel',n)]
    for v in(1,-1): O+=[scheibe((0,0,v*(l/2+.02*r)),(0,0,v),r*.985,'fell',n,z=z,uv=('x','y'))]+_wulst((0,0,v*l*.49),r*1.0,r*.045,'kupfer',n,6 if kette else 4,(0,0,1))
    for i in range(4) if kette else ():
        a=math.pi/4+i*math.pi/2; e=c((math.cos(a),math.sin(a),0)); O+=kugel(e*r*1.13,r*.075,'gold',8)
        if kette: O+=_wulst(e*r*1.18-(0,0,r*.12),r*.13,r*.03,'gold',12,5,tuple(e))
    return O
def drache(P,r,rueck=(0,0,1),n=44,beine=((.24,1),(.24,-1),(.62,1),(.62,-1)),farbe=(232,176,64),kopfr=1.,achse=None,maul=None):
    """Drache entlang der Stuetzpunkte P, letzter Punkt = Kopf; rueck = Richtung des Kamms oder achse=(x,y): Kamm weg von der Saeule"""
    K_=kurve(P,n); T=np.gradient(K_,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); t=np.linspace(0,1,n); R=r*np.interp(t,(0,.12,.45,.8,1),(.12,.55,1.,.92,.72)); O=schlauch(K_,R,'haut',8,farbe=farbe)
    U=np.array([(*(p[:2]-c(achse)),0.) for p in K_]) if achse is not None else np.tile(c(rueck,float),(n,1)); U=U-T*(U*T).sum(1,keepdims=True); U/=np.maximum(np.linalg.norm(U,axis=1,keepdims=True),1e-6); S_=np.cross(T,U)
    G=[]     # gezackter Rueckenkamm
    for i in range(n): G.append([K_[i]+U[i]*R[i]*.8,K_[i]+U[i]*R[i]*(1.9 if i%2 else 1.15)-T[i]*R[i]*.5])
    for v in(1,-1): O.append(Stueck(G,'flosse',('dir',*(S_.mean(0)*v+c((0,0,1e-4)))),glatt=False)); q=O[-1]; q.dreh=(v>0); q.N=np.repeat(S_[:,None],2,1)*v
    # Schwanzquaste
    for a in(-.6,0,.6): d=-T[0]+S_[0]*a; O+=[dreh(K_[0],d,[(0,r*.16),(r*.9,r*.24),(r*2.0,.02)],'flosse',5)]
    for q,v in beine:      # Beine mit Krallen
        i=int(q*(n-1)); p=K_[i]; s=S_[i]*v; a=p+s*R[i]*.7; k_=a+s*r*1.1-U[i]*r*.5-T[i]*r*.4; f=k_-U[i]*r*.9+T[i]*r*1.0+s*r*.2; O+=schlauch([a,k_,f],[r*.42,r*.30,r*.20],'haut',6,farbe=farbe,dichte=.8)
        for e in(-.5,0,.5): O+=[dreh(f,T[i]+s*e-U[i]*.45,[(0,r*.12),(r*.7,.01)],'elektrode',5,dichte=.6)]
    # Kopf
    t_,u,s=T[-1],U[-1],S_[-1]; p=K_[-1]; g=r*kopfr; M=np.stack([t_,s,u],1) if np.dot(np.cross(t_,s),u)>0 else np.stack([t_,-s,u],1); L=lambda x,y,z:p+M@c((x*g,y*g,z*g)); from form import rumpf
    H_=[rumpf([(-.5,0,.8,.8,.8),(.2,.15,1.15,1.0,.9),(.9,.2,1.0,.85,.6),(1.7,.05,.72,.55,.25),(2.4,.12,.66,.55,.22),(2.75,.1,.3,.25,.15)],'haut',10,p=2.6,farbe=farbe),rumpf([(.2,-.55,.8,.2,.4),(1.2,-.75,.62,.15,.3),(2.2,-.85,.46,.12,.22),(2.45,-.85,.15,.08,.1)],'haut',8,farbe=farbe,dichte=.8)]
    H_+=[viereck((.4,-.7,-.45),(2.3,-.5,-.62),(2.3,.5,-.62),(.4,.7,-.45),'lack',(0,0,1),dichte=.6)]
    for v in(1,-1):
        H_+=schlauch(kurve([(.3,v*.6,.8),(-.5,v*.9,1.5),(-1.5,v*1.1,1.8),(-2.2,v*1.0,2.5)],7),[.22,.2,.18,.15,.12,.08,.02],'elektrode',5)+schlauch([(-.7,v*.95,1.6),(-.9,v*1.3,2.3),(-.8,v*1.35,2.9)],[.12,.09,.02],'elektrode',5)+kugel((1.0,v*.62,.72),.26,'porzellan',7)+kugel((2.35,v*.35,.5),.22,'gold',6)
        H_+=schlauch(kurve([(2.4,v*.5,.1),(3.2,v*1.2,.3),(3.4,v*2.0,-.3),(2.8,v*2.6,-.9)],7),[.09,.08,.07,.06,.05,.04,.01],'gold',4)
        for a in range(5): H_+=[dreh((-.2-.1*a,v*(.75+.05*a),.75-.4*a),(-1.2,v*(.7),.7-.45*a),[(0,.24),(.6,.18),(1.35,.01)],'flosse',5,dichte=.8)]
        for a in(.0,.5): H_+=[dreh((2.0-a*1.4,v*.45,-.1),(0,0,-1),[(0,.10),(.42,.01)],'porzellan',4,dichte=.6)]
    for h in H_: h.P=h.P*g@M.T+p; h.N=h.N@M.T
    return O+H_,L(3.3,0,-.2)
# ---------------------------------------------------------------- Terrassen, Saeulen, Waende
def saeule(p,h,r=.6,stil='lack',n=8):
    x,y,z=p; return [dreh(p,(0,0,1),[(0,r*1.6),(r*.8,r*1.6),(r*1.3,r)],'werkstein',n,dichte=.8),dreh((x,y,z+r*1.3),(0,0,1),[(0,r),(h-r*1.3,r*.92)],stil,n),dreh((x,y,z+h-r*2.6),(0,0,1),[(0,r*1.02),(r*.4,r*1.3),(r*1.6,r*1.3),(r*2.2,r*1.7)],'gold',n,dichte=.8)]
_gel=[]
def gelaender(P,z,h=1.7,ab=4.4,auf=None):
    """Bruestung: Steinpfosten mit Porzellankugel, Donnermuster in den Feldern"""
    if not _gel: _gel.extend(kiste((0,0,.75),(.6,.6,1.5),'werkstein',seiten='xXyY')+[dreh((0,0,1.5),(0,0,1),[(0,.40),(.25,.22),(.5,.46),(1.0,.04)],'blauweiss',6,g=1.2)])
    O=[]
    for nr,(a,b) in enumerate(zip(P,P[1:])):
        a,b=c(a,float),c(b,float); L=np.linalg.norm(b-a); letzt=nr==len(P)-2 and np.linalg.norm(c(P[0],float)-c(P[-1],float))>.1
        if L<.6: continue
        d=math.degrees(math.atan2(*(b-a)[::-1])); m=(a+b)/2; O+=kiste((*m,z+h*.44),(L,.24,h*.62),'leiwen',d,seiten='yY',grund=(118,126,138))+kiste((*m,z+h*.82),(L,.46,.26),'werkstein',d,seiten='yYZ',dichte=.7); n=max(1,round(L/ab))
        for i in range(n+letzt): O+=kopie(_gel,(*(a+(b-a)*i/n),z))
    return O
def terrasse(B,P,z0,z1,gel=(),boden='hof',innen=None,rund=False,**k):
    """Steinsockel mit Gesims; gel: Liste von Linienzuegen der Bruestung"""
    h=z1-z0; B.S+=zug(P,[(0,z0),(0,z1-.55)],'stein',**k)+zug(P,[(0,z1-.6),(.45,z1-.45),(.45,z1),(0,z1)],'werkstein',dichte=.8)+zug(P,[(.5,z0),(.5,z0+.5),(0,z0+.7)],'werkstein',dichte=.7)+deckel(P,z1,boden,innen,dichte=.8)
    for g in gel: B.S+=gelaender(g,z1)
def treppe(p,b,z0,z1,a=0,laeufer=True,tiefe=1.0,wange=True):
    """Freitreppe, p = Oberkante an der Wand, laeuft nach +x (gedreht um a); in der Mitte ein Laeufer in Spielerfarbe"""
    H_=z1-z0; n=max(2,round(H_/.85)); O=[]; L=n*tiefe
    G=[]; [G.extend([(i*tiefe,H_*(n-i)/n),((i+1)*tiefe,H_*(n-i)/n),((i+1)*tiefe,H_*(n-i-1)/n)]) for i in range(n)]; O.append(Stueck([[(x,v*b/2,z) for v in(-1,1)] for x,z in G],'werkstein',('dir',.7,0,.7),glatt=False))
    if laeufer: O.append(Stueck([[(x+.05,v*b*.21,z+.07) for v in(-1,1)] for x,z in G],'team',('dir',.7,0,.7),glatt=False))
    if wange:
        for v in(1,-1):
            for q in(1,-1): Y=v*(b/2+.45)+q*.45; O.append(Stueck([[(0,Y,0),(0,Y,H_+.9)],[(L+.5,Y,0),(L+.5,Y,.9)]],'stein',('dir',0,q,0),glatt=False))
            O+=[viereck((0,v*(b/2+.45)-.45,H_+.9),(L+.5,v*(b/2+.45)-.45,.9),(L+.5,v*(b/2+.45)+.45,.9),(0,v*(b/2+.45)+.45,H_+.9),'werkstein',(.5,0,1)),viereck((L+.5,v*(b/2+.45)-.45,0),(L+.5,v*(b/2+.45)+.45,0),(L+.5,v*(b/2+.45)+.45,.9),(L+.5,v*(b/2+.45)-.45,.9),'werkstein',(1,0,0))]
    return bewege(O,(p[0],p[1],z0),a)
def halle(B,x,y,ax,ay,z,h,feld=5.5,fenster=(0,1,2,3),tor=None,saeulen=True,ueber=3.2,r=.62,dach_=None,schatten=True,gang=1.6):
    """Saal aus rotem Lackholz: Wand, Gitterfenster, Saeulenreihe davor, bemaltes Gebaelk. tor=(Seite, Breite, Hoehe): dunkle Oeffnung"""
    P=recht(ax,ay,x,y); S=B.S; S+=zug(P,[(0,z),(0,z+h)],'lackwand',feld=4); S+=zug(weiter(P,gang+r),[(-.1,z+h-1.5),(0,z+h-1.4),(0,z+h-.1)],'konsole',dichte=.9)+zug(P,[(gang+r,z+h-1.5),(0,z+h-1.5)],'untersicht',dichte=.4)
    if saeulen:
        W=weiter(P,gang); vor=saeule((0,0,0),h-1.2,r)
        for i in range(4):
            a,b=W[i],W[(i+1)%4]; n=max(1,round(np.linalg.norm(b-a)/feld))
            for j in range(n):
                q=a+(b-a)*j/n
                if tor and i==tor[0] and np.linalg.norm(q-(a+b)/2)<tor[1]/2+.3: continue
                S+=kopie(vor,(*q,z))
    for i in range(4):
        a,b=P[i],P[(i+1)%4]; L=np.linalg.norm(b-a); n=max(1,round(L/feld)); o=aus_(P,i)[:2]; d=(b-a)/L
        for j in range(n):
            m=a+(b-a)*(j+.5)/n; e=L/n*.36
            if tor and i==tor[0] and np.linalg.norm(m-(a+b)/2)<tor[1]/2+e: continue
            if i in fenster: S.append(viereck((*(m-d*e+o*.12),z+h*.26),(*(m+d*e+o*.12),z+h*.26),(*(m+d*e+o*.12),z+h*.80),(*(m-d*e+o*.12),z+h*.80),'fenster',(*o,0),glatt=False,n=1)); B.wandlicht.append((m+o*.5,o,e*2,z,h))
        if tor and i==tor[0]: m=(a+b)/2; e=tor[1]/2; S+=[viereck((*(m-d*e+o*.15),z),(*(m+d*e+o*.15),z),(*(m+d*e+o*.15),z+tor[2]),(*(m-d*e+o*.15),z+tor[2]),'dunkel',(*o,0),glatt=False)]+rahmen((*m,z),o,tor[1],tor[2])
    if schatten: B.schatten.append((x,y,ax+gang,ay+gang,z,0))
    return weiter(P,gang+r)
def rahmen(m,o,b,h,d=.9,stil='lack'):
    """Tuerrahmen mit goldener Schwelle; m = Mitte unten, o = Richtung nach aussen"""
    o=c((*o,0.)) if len(o)==2 else c(o,float); a=math.degrees(math.atan2(o[1],o[0])); O=[t for v in(1,-1) for t in kiste((.5,v*(b/2+d/2),h/2),(1.2,d,h),stil,seiten='xXyY')]+kiste((.5,0,h+d/2),(1.4,b+2*d+.8,d*1.1),stil)+kiste((.75,0,h+d*1.25),(1.2,b+2*d+1.6,.35),'gold')+[t for v in(1,-1) for t in kiste((.6,v*(b/2+d/2),h*.5),(1.3,d*1.15,.3),'gold',seiten='XyYZz')]; return bewege(O,m,a)
def banner(x,y,z,h,b=3.2,a=0,fahne=True):
    """stehendes Banner in Spielerfarbe an einem Lackmast mit Querstange, Spitze als Blitzableiter"""
    O=[dreh((0,0,0),(0,0,1),[(0,.7),(.6,.7),(.8,.3)],'werkstein',7),*rohr((0,0,.5),(0,0,h),.24,'lack',7,.15),dreh((0,0,h),(0,0,1),[(0,.15),(.2,.45),(.7,.45),(1.,.12),(2.2,.02)],'elektrode',7),*rohr((0,-.3,h-1),(0,b+.4,h-1),.12,'gold',5)]
    if fahne:
        G=[[(.18*math.sin(t*5)*t,.25+b*s,h-1.1-t*h*.52) for t in(1,.75,.5,.25,0)] for s in(0,.5,1)]
        for v in(1,-1): O.append(Stueck(G,'banner',('dir',v,0,0)))
    return bewege(O,(x,y,z),a)
def wandtuch(m,o,b,h):
    """haengendes Tuch an einer Wand, m = Mitte oben"""
    a=math.degrees(math.atan2(o[1],o[0])); O=[Stueck([[(.1+.12*math.sin(t*4),b*s,-h*t) for t in(1,.66,.33,0)] for s in(-.5,.5)],'banner',('dir',1,0,0)),*rohr((.15,-b*.58,0),(.15,b*.58,0),.14,'gold',5)]; return bewege(O,m,a)
def leuchtsaeule(B,x,y,z=.3,h=8,licht=True):
    """Hoflampe: Lacksaeule, Porzellan, Kugel; gibt nachts Licht"""
    B.S+=[dreh((x,y,z),(0,0,1),[(0,.9),(.7,.9),(.9,.35),(h-2.2,.28)],'lack',7)]+iso((x,y,z+h-2.2),1.6,.62,3)+kugel((x,y,z+h),.62,'elektrode',9)
    if licht: B.licht.append((x,y,z,9))
def wolke(p,r,a=0,g=.32,o=(1,0,0)):
    """steinerne Wolkenspirale an einer Wand"""
    M=np.stack([c(o,float),np.cross((0,0,1.),c(o,float)),c((0,0,1.))],1); O=[]
    for v in(1,-1): W=np.linspace(0,1,14); O+=schlauch([M@c((.1,v*(r*.55+r*(.12+.45*t)*math.cos(t*8.5)),r*.6+r*(.12+.45*t)*math.sin(t*8.5))) for t in W],[g*r*(.35+.3*t) for t in W],'werkstein',5,farbe=(196,204,216))
    return bewege(O,p)
def tafel(m,o,b,h,text=('lei','dian')): 
    o=c((*o,0.))/np.linalg.norm(o); t=c((-o[1],o[0],0)); m=c(m,float); u=c((0,0,1.)); return [viereck(m-t*b/2-u*h/2+o*.25,m+t*b/2-u*h/2+o*.25,m+t*b/2+u*h/2+o*.25,m-t*b/2+u*h/2+o*.25,'schild',tuple(o),glatt=False,text=text,dichte=1.5)]+bewege(kiste((0,0,0),(.4,b+.4,h+.4),'lack',seiten='xyYzZ'),m,math.degrees(math.atan2(o[1],o[0])))
def schutt(B,x,y,r,seed,z=.3):
    """Truemmerhaufen, nur im fast zerstoerten Zustand"""
    q=np.random.default_rng(seed); O=[Stueck([[(x+r*t*math.cos(a)*(1+.2*math.sin(a*3)),y+r*t*math.sin(a),z+r*.30*(1-t)**1.2*(1+.3*math.sin(a*5+t*9))) for a in np.linspace(0,2*math.pi,13)] for t in(.02,.3,.6,1)],'schutt',('dir',0,0,1),glatt=False,zu=True)]
    for _ in range(int(5+r)): a,t=q.uniform(0,6.3),q.uniform(.1,.95); O+=bewege(kiste((0,0,0),(q.uniform(1,3.4),q.uniform(.5,1.2),q.uniform(.4,.9)),str(q.choice(['lack','stein','eisen','gold'])),seiten='xXyYZ'),(x+r*t*math.cos(a),y+r*t*math.sin(a),z+r*.28*(1-t)+.3),R=rz(q.uniform(0,360))@richte((q.normal(0,.5),q.normal(0,.5),1)))
    B.schutt+=O
class Bau:
    def __init__(s): s.S=[]; s.glut=[]; s.kn={}; s.licht=[]; s.wandlicht=[]; s.schatten=[]; s.schutt=[]; s.fest=[]; s.anim={}; s.weg_d=[]; s.weg_e=[]; s.teile={}; s.neigung=0; s.beulen=[]; s.verlust=[]
    def leuchte(s,kn='CHASSIS'): g=Glut(); s.glut.append((g,kn)); return g
    def knochen(s,n,p,q=(0,0,0,1),e='CHASSIS'): s.kn[n]=(c(p,float),q,e)
