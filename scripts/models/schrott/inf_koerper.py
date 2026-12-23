"""Koerper und Ausruestung der Schrottbaron-Infanterie auf den GLA-Skeletten des Originals.
Aus china/inf_figur.py kommen die Zuordnung der Knochen (Mensch) und die Grundkoerper; Glieder, Kleidung, Reifen, Schilder stehen hier.
Koordinaten: x vorn, y links, z oben, Ruhestellung mit seitlich gestreckten Armen. Waffen: x zum Lauf, z nach oben, Ursprung am Waffenknochen."""
from inf_malen import *; import inf_figur as F_
F_.WAFFE.update({q:'BONE-GUN' for q in('UIRGRD_SKL','UIRGRD_F_SKL','UITUNF_SKL','UIWRKR_SKL','UIHERO_SKL')})
rad_=math.radians
# Dreiecke sparen: kleine Kloetze ohne Fase, Rundungen grober (Infanterie steht zu Dutzenden im Bild)
_block,_dreh,_scheibe,_kugel=block,dreh,scheibe,kugel
_n=lambda n:n if n<=6 else max(6,int(round(n*.78)))
def block(m,g,stoff,fase=.12,dreh_=0,neig=0,roll=0,**k): return _block(m,g,stoff,fase,dreh_,neig,roll,**k) if max(g)>.95 and min(g)>.2 else bewege(kiste((0,0,0),g,stoff,**{**k,'glatt':False}),m,dreh_,neig,roll)
def dreh(o,ax,P,stoff,n=12,**k): return _dreh(o,ax,P,stoff,_n(n),**k)
def scheibe(o,ax,r,stoff,n=12,**k): return _scheibe(o,ax,r,stoff,_n(n),**k)
def kugel(m,r,stoff,n=12,h=6,*a,**k): return _kugel(m,r,stoff,_n(n),max(3,h-1),*a,**k)
def ein(v): v=c(v,float); return v/np.linalg.norm(v)
def frei(S):
    for q in S: q.frei=True
    return S
def beid(G,stoff,m,innen=None,dicke=.05,K=None,**k):
    """Tuch oder Blech mit zwei Seiten; m = Punkt im Koerper oder ('dir',x,y,z)"""
    G=c(G,float); a=Stueck(G,stoff,m,**k); b=Stueck(G-a.N*dicke,innen or stoff,('gegen',*m) if m[0]!='dir' else ('dir',*[-q for q in m[1:]]),**{**k,'dichte':k.get('dichte',1.)*.55}); O=[a,b]
    for q in O:
        if K is not None: q.KP=K
    return O
def reifenstueck(o,ax,ea,R,b,von,bis,h=.42,n=9,weite=.40):
    """Stueck eines Reifens: Achse ax, Winkel ab ea (Grad)"""
    o,ax=c(o,float),ein(ax); ea=c(ea,float); ea=ein(ea-ax*(ea@ax)); eb=np.cross(ax,ea); T=[rad_(t) for t in np.linspace(von,bis,n)]; P=lambda t,y,r:o+ax*y+(math.cos(t)*ea+math.sin(t)*eb)*r; m=tuple(o)
    S=[Stueck([[P(t,y*b,R+z) for y,z in((-.5,-.10),(-.40,0),(0,.05),(.40,0),(.5,-.10))] for t in T],'reifen',m,weite=weite)]
    for v in(1,-1): S.append(Stueck([[P(t,v*y*b,R+z) for y,z in((.5,-.10),(.53,-h*.55),(.42,-h))] for t in T],'reifen',('dir',*(ax*v)),flanke=1,dichte=.7))
    S.append(Stueck([[P(t,y*b,R-h) for y in(-.42,.42)] for t in T],'reifen',('gegen',*m),flanke=1,dichte=.4))
    for t,v in((T[0],-1),(T[-1],1)): d=(-math.sin(t)*ea+math.cos(t)*eb)*v; S.append(Stueck([[P(t,-.5*b,R-.1),P(t,.5*b,R-.1)],[P(t,-.42*b,R-h),P(t,.42*b,R-h)]],'schwarz',('dir',*d),dichte=.4))
    return S
VIEL={'stop':(8,math.pi/8,16),'dreieck':(3,math.pi/2,12),'raute':(4,math.pi/2,12)}
def tafel(o,ax,r,art,oben=(0,0,1),woelb=.0,quer=.0,kipp=0,**k):
    """Verkehrsschild: Vorderseite bemalt, Rueckseite Blech; woelb biegt um die Hochachse, quer um die Querachse"""
    o,ax=c(o,float),ein(ax); u=c(oben,float); u=ein(u-ax*(u@ax)); e=np.cross(u,ax); q=rad_(kipp); u,e=u*math.cos(q)+e*math.sin(q),e*math.cos(q)-u*math.sin(q); n,v0,N=VIEL.get(art,(0,0,16)); f=lambda p:1. if not n else math.cos(math.pi/n)/math.cos((p-v0)%(2*math.pi/n)-math.pi/n)
    G=[]
    for t in(0,.72,1.):
        G.append([])
        for a in np.linspace(0,2*math.pi,N+1): p=a-math.pi/2; X,Y=t*r*f(p)*math.cos(p),t*r*f(p)*math.sin(p); G[-1].append(o+e*X+u*Y-ax*(woelb*X*X+quer*Y*Y))
    a=Stueck(G,'verkehr',('dir',*ax),zu=True,art=art,o=o,e1=e,e2=u,r=r,dichte=k.pop('dichte',1.7),**k); b=Stueck((c(G)-ax*.09)[::2],'blech',('dir',*-ax),zu=True,dichte=.7,rost=.7); a.UV=np.stack(np.meshgrid((0,.72,1.),np.linspace(0,1,N+1),indexing='ij'),2)
    return [a,b,Stueck([c(G)[-1],c(G)[-1]-ax*.09],'stahl','aussen',zu=True,dichte=.7)]
def zahnrad(o,ax,r,zaehne,d,stoff='stahl',loch=.35,seiten=(1,-1),**k):
    o,ax=c(o,float),ein(ax); h=c((0,0,1.)) if abs(ax[2])<.9 else c((1.,0,0)); e=ein(np.cross(h,ax)); f=np.cross(ax,e); R=[]
    for i in range(zaehne): R+=[(2*math.pi*(i+q)/zaehne,s) for q,s in((0,.82),(.22,1.),(.52,1.),(.74,.82))]
    R.append((2*math.pi,.82)); P=lambda a,s,y:o+ax*y+(math.cos(a)*e+math.sin(a)*f)*r*s; S=[Stueck([[P(a,s,-d/2) for a,s in R],[P(a,s,d/2) for a,s in R]],stoff,'aussen',zu=True,glatt=False,**k)]
    for v in seiten: S.append(Stueck([[P(a,loch,v*d/2) for a,_ in R],[P(a,s,v*d/2) for a,s in R]],stoff,('dir',*(ax*v)),zu=True,**k)); S.append(scheibe(o+ax*v*d*.2,ax*v,r*loch,'schwarz',8,dichte=.4))
    return S
def schluessel(o,l=1.7,R=None,b=.13):
    """Maulschluessel, Kopf oben"""
    S=block((0,0,0),(b*.7,.17,l),'stahl',.03)+profil([(-.10,l/2-.08),(.10,l/2-.08),(.27,l/2+.16),(.22,l/2+.44),(.07,l/2+.44),(.07,l/2+.20),(-.07,l/2+.20),(-.07,l/2+.44),(-.22,l/2+.44),(-.27,l/2+.16)],b,'stahl'); return bewege(S,o,R=np.eye(3) if R is None else R)
def beutel(o,g,farbe='leder',dreh_=0,klappe=1,stoff='leder',**k):
    """Tasche: unten bauchig, Klappe mit Schnalle"""
    x,y,z=[q/2 for q in g]; Z=[(-z,0,0,x*.55,x*.8,y*.80),(-z*.7,0,0,x*1.1,x,y*1.02),(z*.1,0,0,x*1.05,x,y),(z*.92,0,0,x*.8,x,y*.92),(z,0,0,.02,.02,.02)]; S=[saeule(Z,stoff,n=10,p=3.4,farbe=farbe,**k)]
    if klappe: S+=[Stueck([[(-x,q*y*1.04,z*1.02) for q in(-1,1)],[(x*.8,q*y*1.04,z*1.06) for q in(-1,1)],[(x*1.22,q*y*1.04,z*.45) for q in(-1,1)],[(x*1.26,q*y*.9,-z*.05) for q in(-1,1)]],stoff,(0,0,-z),farbe=farbe,**k)]+block((x*1.28,0,z*.02),(.07,.2,.24),'messing',.02)
    return bewege(S,o,dreh_)
def ringband(o,ax,r,b,stoff,n=12,d=.06,**k): ax=ein(ax); return dreh(c(o,float)-ax*b/2,ax,[(0,r-d*.5),(b*.12,r+d),(b*.88,r+d),(b,r-d*.5)][:4] if b>.25 else [(0,r-d*.5),(b/2,r+d),(b,r-d*.5)],stoff,n,**k)
def locke(P,r0,r1,stoff='haar',n=5,**k):
    """Straehne: Schlauch, der duenner wird"""
    q=seil(P,1.,stoff,n,**k); P=c(P,float); W=np.linspace(0,1,len(P)); return Stueck([p+(g-p)*(r0+(r1-r0)*w**1.4) for p,g,w in zip(P,q.P,W)],stoff,'aussen',zu=True,**k)
def flaschenkoerper(o,r,l,ax=(0,0,1),n=14,**k): return dreh(o,ax,[(0,r*.55),(r*.12,r*.94),(r*.3,r),(l-r*1.0,r),(l-r*.55,r*.86),(l-r*.2,r*.50),(l,r*.28)],'flasche',n,**k)

class Figur(Mensch):
    ART=dict(normal=None,stark=((-.75,1.02,1.06,1.20),(.05,1.10,1.10,1.28),(1.15,1.16,.98,1.26),(1.9,1.20,1.02,1.38),(2.75,1.24,1.16,1.56)),mager=((-.75,.84,.88,1.02),(.05,.86,.90,1.06),(1.15,.78,.76,.94),(1.9,.92,.84,1.14),(2.75,1.04,1.00,1.40)))
    def __init__(s,skl,breit=1.,art='normal',frau=False,haut=(176,120,80)): super().__init__(skl,breit,frau,haut); s.art=art
    def linie(s):
        L=super().linie(); A=s.ART[s.art]; return L if not A else [(s.hz+z,s.x,v,h,b*s.b) for z,v,h,b in A]+L[-3:]
    def dazu(s,S,kn): s.an(S if isinstance(S,(list,tuple)) else [S],kn); return s
    def kx(s,n): return s.i[n] if n in s.i else s.nm.index(n)
    # ------------------------------------------------------------ Glieder
    def arm(s,v,stoff='tuch',farbe='sand',lang=1.,hand='haut',handfarbe=None,dick=1.,unter=None,unterfarbe='creme',weit=1.,handg=1.,**k):
        """lang 1: Aermel bis zum Handgelenk; .5: aufgekrempelt; unter: Stoff des Unterarms (Wickel, Leder)"""
        a,b,h,A,H,d,e1,e2=s.achse(v); hat=s.i[b] is not None; E=s.o[b] if hat else (A+H)/2; D=dick*(.80 if s.frau else 1.); L1,L2=np.linalg.norm(E-A),np.linalg.norm(H-E); R=lambda m,r,kn,p=2.1:(m,e1,e2,r*D,r*D,r*D,p,s.i[kn]); hf=handfarbe or s.hautf
        if lang>=1:
            O=[R(A-d*.48,.18,a),R(A-d*.36,.52,a),R(A-d*.04,.76*weit,a),R(A+d*.40,.80*weit,a),R(A+d*L1*.42,.70*weit,a),R(A+d*L1*.58,.72*weit,a),R(A+d*L1*.74,.62*weit,a),R(E-d*.16,.64*weit,a),R(E+d*.12,.55*weit,a),R(E+d*.34,.36,a),R(E+d*.42,.05,a)]
        else:
            O=[R(A-d*.48,.18,a),R(A-d*.36,.50,a),R(A-d*.04,.74*weit,a),R(A+d*.40,.78*weit,a),R(A+d*L1*.50,.74*weit,a)]
            s.dazu([loft([R(A+d*L1*t,r,a) for t,r in((.47,.60),(.47,.84*weit),(.56,.88*weit),(.64,.82*weit),(.64,.58))],stoff,12,farbe=farbe,saum=0,**k),loft([R(A+d*L1*.44,.55,a),R(E-d*.45,.56,a),R(E-d*.05,.53,a),R(E+d*.22,.44,a),R(E+d*.36,.22,a),R(E+d*.42,.04,a)],'haut',11,farbe=s.hautf)],a)
        s.dazu(loft(O,stoff,12,farbe=farbe,**k),a); us,uf=(unter,unterfarbe) if unter else (stoff,farbe) if lang>=1 else ('haut',s.hautf)
        U=[R(E+d*t,r,b if hat else a) for t,r in((-.44,.10),(-.34,.36),(-.10,.53),(.20,.58))]+[R(E+d*L2*.42,.57 if us!='haut' else .52,b if hat else h),R(E+d*L2*.62,.52 if us!='haut' else .46,b if hat else h),R(H-d*.26,.45 if us!='haut' else .38,b if hat else h),R(H-d*.02,.37,h)]
        S=loft(U,us,12,farbe=uf,**(k if us==stoff else {}))
        if not hat: S.P[:4]-=.7*((S.P[:4]-E)@c((1.,0,0)))[...,None]*d
        s.dazu(S,b if hat else a)
        g=handg*(.86 if s.frau else 1.08); ob=ein(c((0,0,1.))-d*d[2]); K_=s.i[h]; Q=[loft([(H+d*x*g+ob*z*g,e1,ob,r1*g,r1*g,r2*g,2.7,K_) for x,z,r1,r2 in((-.16,0,.31,.28),(.10,.02,.40,.27),(.48,.03,.47,.26),(.80,-.03,.45,.22),(.86,-.05,.28,.10))],hand,10,farbe=hf,dichte=1.2)]
        for i in range(4): m=H+e1*(.34-.225*i)*g; w=(1.,1.06,1.02,.9)[i]; Q.append(seil([m+(d*x*w+ob*z)*g for x,z in((.66,.0),(1.10,-.06),(1.18,-.46),(.86,-.62))],.13*g,hand,4,farbe=hf,dichte=.9)); 
        Q.append(seil([H+(e1*y+d*x+ob*z)*g for y,x,z in((.26,.08,-.02),(.54,.34,-.12),(.60,.66,-.30),(.46,.88,-.44))],.145*g,hand,5,farbe=hf)); s.dazu(Q,h)
        if hand=='leder' and lang<1.01: s.dazu(loft([R(H-d*.62,.42,b if hat else h),R(H-d*.60,.58,b if hat else h),R(H-d*.10,.46,h),R(H-d*.04,.34,h)],'leder',12,farbe=hf),h)
        return s
    def ring_arm(s,v,t,l,r,stoff,ort='oben',**k):
        """Band um Ober- (oben) oder Unterarm (unten), t = Lage 0..1"""
        a,b,h,A,H,d,e1,e2=s.achse(v); E=s.o[b] if s.i[b] is not None else (A+H)/2; D=.80 if s.frau else 1.; o,z,kn=(A,E,a) if ort=='oben' else (E,H,b if s.i[b] is not None else h); m=o+(z-o)*t; s.dazu(loft([(m+d*q,e1,e2,w*D,w*D,w*D,2.2,s.i[kn]) for q,w in((-l/2,r-.10),(-l/2,r),(l/2,r),(l/2,r-.10))],stoff,12,**k),kn); return m,d,kn
    def beine(s,farbe='braun',stiefel='leder',stfarbe='dunkel',schaft=2.2,dick=1.,weit=1.,sohle=.26,**k):
        """Hose, Stiefel mit Reifensohle, Schnallenriemen"""
        for v,T,W,Fu,Z in((1,'LS','LW','LF','LZ'),(-1,'RS','RW','RF','RZ')):
            A,Fo=s.o[T],s.o[Fu]; hat=s.i[W] is not None; Kn=s.o[W] if hat else A+(Fo-A)*.52+(.25,0,0); D=dick*(.88 if s.frau else 1.); zz=Z if s.i[Z] is not None else Fu; wk=W if hat else Fu; R=lambda m,r,h,q,kn,p=2.2:(m,(1,0,0),(0,1,0),r*D,h*D,q*D,p,s.i[kn]); l=lambda t:A+(Kn-A)*t+(0,v*.10,0); u=lambda t:Kn+(Fo-Kn)*t+(0,v*.08,0); w=weit
            O=[R(l(-.07),.82,.98,.76,'BECKEN'),R(l(.12),.86,.98,.80,T),R(l(.40),.80,.82,.74*w,T),R(l(.66),.72*w,.74*w,.68*w,T),R(l(.86),.66*w,.66*w,.64*w,T),R(l(.98),.70*w,.62*w,.66*w,T)]
            U=[R(u(.10),.62*w,.68*w,.63*w,W),R(u(.30),.58*w,.78*w,.66*w,W),R(u(.52),.58*w,.76*w,.64*w,W),R(u(.66),.50,.58,.52,W)] if hat else [R(u(.12),.62*w,.68*w,.63*w,T),R(u(.60),.56,.62,.57,Fu),R(u(.74),.48,.52,.48,Fu)]
            s.dazu(loft(O+U,'tuch',13,farbe=farbe,**{**dict(naht=(0,.5),dreck=1.25),**k}),T); q=s.S[-1]
            if not hat:                    # Skelett ohne Schienbein: Ringe am Knie schraeg, damit das gebeugte Bein nicht duenn wird
                for i,e in((4,.25),(5,.50),(6,.80),(7,-.35)): m=q.P[i,:-1].mean(0); q.P[i,:,2]-=e*(q.P[i,:,0]-m[0])
            q=None; 
            t0=1-(schaft if hat else min(schaft,1.15))/np.linalg.norm(Fo-Kn); B=[R(u(max(.06,t0)+q),a,b_,e,wk) for q,a,b_,e in((0,.52,.60,.54),(.0,.68,.82,.70),(.05,.70,.84,.72),(.06,.62,.76,.64))]+[R(u(max(.80,t0+.10)),.56,.62,.56,wk),R(u(.97),.54,.58,.54,Fu),R(u(1.05),.50,.54,.50,Fu)]
            kb=dict(farbe=stfarbe); s.dazu(loft(B,stiefel,10,**kb),wk); X=[]
            for x,o,b_ in((-.76,.30,.03),(-.72,.50,.34),(-.52,.84,.50),(.02,1.02,.58),(.50,.84,.66),(1.05,.70,.74),(1.62,.62,.68),(2.02,.42,.46),(2.10,.20,.30)): h=o*D*.95-.02; X.append([(Fo[0]+x*D,Fo[1]+v*.06+b_*D*.90*np.sign(math.cos(t))*abs(math.cos(t))**.75,sohle-.06+(h-sohle+.22)*max(0,math.sin(t))**.7) for t in np.linspace(0,2*math.pi,10)])
            st=Stueck(X,stiefel,(Fo[0]+.4,Fo[1],.3),zu=True,**kb); st.K=[s.i[Fu]]*6+[s.i[zz]]*3; s.dazu(st,Fu)
            U_=[(-.84,.30),(-.70,.44),(0,.56),(.55,.66),(1.20,.72),(1.75,.68),(2.10,.46),(2.20,.20)]; Q=[(x,b_) for x,b_ in U_]+[(x,-b_) for x,b_ in U_[::-1]]; Q.append(Q[0]); q=Stueck([[(Fo[0]+x*D,Fo[1]+v*.06+b_*D*.96,z) for x,b_ in Q] for z in(-.06,sohle)],'reifen',(Fo[0]+.6,Fo[1],sohle/2),zu=True,quer=1,weite=.34,staub=.3); q.KP=c([[s.i[zz if x>1.1 else Fu] for x,_ in Q]]*2); s.dazu(q,Fu)
            for q in((.80,.90) if hat else (.86,)): m=u(q); s.dazu([dreh(m-(0,0,.08),(0,0,1),[(0,.60*D),(.16,.60*D)],'leder',10,farbe='braun',dichte=.7)]+block(m+(.06,v*.61*D,0),(.26,.08,.22),'messing',.02,dichte=.7),wk)
        return s
    def knie(s,stoff,g=(.50,.66,.74),seite=(1,-1),**k):
        for v in seite:
            T,W=('LS','LW') if v>0 else ('RS','RW'); A,Fo=s.o[T],s.o['LF' if v>0 else 'RF']; K_=s.o[W] if s.i[W] is not None else A+(Fo-A)*.52+(.25,0,0); s.dazu([kugel((K_[0]+.38,K_[1]+v*.10,K_[2]+.12),g,stoff,10,5,-75,75,**k)]+[ringband((K_[0]+.02,K_[1]+v*.10,K_[2]+q),(0,0,1),.70,.16,'leder',9,farbe='braun',dichte=.6) for q in(-.16,.42)],T)
        return s
    def lappen(s,von,bis,l,farbe='sand',stoff='tuch',n=7,weit=.25,oben=.62,seed=1,zacken=.45,aus=.16,**k):
        """Tuchbahn unter dem Guertel von Winkel zu Winkel, unten zerrissen; folgt dem Bein ihrer Seite"""
        r=np.random.default_rng(seed); W=np.linspace(von,bis,n); G=[]; K=[]
        for i,t in enumerate((0,.30,.65,1.)):
            z=s.hz+oben-(oben+l)*t; zz=[z-(r.uniform(-zacken,zacken) if t==1 else 0) for _ in W]; G.append([s.huelle(max(z,s.hz-.7),w,aus+weit*t+(.10*math.sin(w*.21+seed) if t else 0))*(1,1,0)+(0,0,q) for w,q in zip(W,zz)]); K.append([s.i['BECKEN' if t<.31 or 150<abs(w)%360<210 else 'LS' if math.sin(rad_(w))>0 else 'RS'] for w in W])
        s.dazu(beid(G,stoff,(s.x,0,s.hz-1.),K=c(K),farbe=farbe,**k),'BECKEN'); return s
    def gurt(s,z=None,r=.16,b=.42,farbe='braun',schnalle=1):
        z=s.hz+.62 if z is None else z; x,v,h,q=s.mass(z); s.dazu(saeule([(z+d,x,0,v+r_,h+r_,q+r_) for d,r_ in((-b/2,r*.4),(-b/2,r),(b/2,r),(b/2,r*.4))],'leder',n=18,farbe=farbe),'BECKEN')
        if schnalle: s.dazu(zahnrad(s.huelle(z,0,r+.09),(1,0,0),.40,8,.14,'messing',seiten=(1,)),'BECKEN')
        return s
    def band(s,a,b,z0,z1,stoff='leder',br=.20,aus=.10,n=9,kn='BRUST',**k):
        R=[[s.huelle(z0+(z1-z0)*t+d,a+(b-a)*t,aus) for t in np.linspace(0,1,n)] for d in(-br,br)]; s.dazu(Stueck(R,stoff,(s.x,0,(z0+z1)/2),**k),kn); return s
    def traeger(s,y=.75,br=.2,aus=.1,stoff='leder',**k): F_.Mensch.traeger(s,y,stoff,br,None,aus,**k); return s
    def schale(s,von,bis,aus,stoff,w0=-180,w1=180,kn='BRUST',n=18,innen=None,**k):
        """Platte, die dem Rumpf folgt: Hoehe von..bis, Winkel w0..w1"""
        G=[[s.huelle(z,w,aus) for w in np.linspace(w0,w1,n)] for z in np.linspace(von,bis,5)]; s.dazu(beid(G,stoff,(s.x,0,(von+bis)/2),innen=innen or 'schwarz',dicke=.12,**k),kn); return s
    def halstuch(s,stoff='team',r=.22,z=0,**k):
        """dicker Tuchwulst um den Hals, vorn mit Zipfel"""
        x=(s.o['BRUST'][0]+s.k[0])/2-.02; h=s.sz+.50+z; s._sp([(h-.30,x-.05,0,.86+r,.96+r,1.02+r,'BRUST'),(h+.02,x,0,.92+r,.98+r,1.06+r,'BRUST'),(h+.30,x+.02,0,.80+r,.84+r,.86+r,'BRUST'),(h+.42,x+.02,0,.66+r,.70+r,.72+r,'BRUST'),(h+.40,x,0,.5,.5,.5,'BRUST')],stoff,n=14,**k); return s
    def hals(s,farbe=None): o=s.k; s._sp([(s.sz+.45,(s.o['BRUST'][0]+o[0])/2-.10,0,.52,.58,.58,'BRUST'),(o[2]+.35*s.g,o[0]-.10,0,.46,.56,.48,'KOPF')],'haut' if not farbe else 'leder',n=12,farbe=farbe or s.hautf); return s
    def kopf(s,**k): F_.Mensch.kopf(s,**k); return s
    # ------------------------------------------------------------ Waffe
    def waffe(s,S,ziel='WAFFE',netz=None):
        """netz: eigener Netzname, damit das Spiel das Teil ein- und ausblenden kann"""
        F_.Mensch.waffe(s,S,ziel); frei(S)
        for q in S: q.netz=netz
        return s
    def leitung(s,von,nach,r,kn='BRUST',stoff='seilstrick',n=6,lang=.6,**k):
        """Schlauch: Weltpunkte am Koerper, dann Punkt an der Waffe (Waffenkoordinaten)"""
        M=s.M[s.i['WAFFE']]; b=M[:3,:3]@c(nach,float)+M[:3,3]; G=np.concatenate([seil(von,r,stoff,n).P,seil([b,b+M[:3,0]*lang],r,stoff,n).P]); t=Stueck(G,stoff,'aussen',zu=True,**{**dict(schlauch=1),**k}); t.K=[s.i[kn]]*len(von)+[s.i['WAFFE']]*2; t.gr=(4.5,t.gr[1]); t.frei=True; s.S.append(t); return s

# ---------------------------------------------------------------- Netz, Bild, Pose
def netzk(S):
    V,N,T,F,K=[],[],[],[],[]
    for s in S:
        a,b=s.P.shape[:2]; KP=getattr(s,'KP',None); KP=np.repeat(c(s.K)[:,None],b,1) if KP is None else c(KP)
        if s.glatt: o=len(V); V+=list(s.P.reshape(-1,3)); N+=list(s.N.reshape(-1,3)); T+=list(s.T.reshape(-1,2)); K+=list(KP.reshape(-1)); F+=[tuple(o+q[0]*b+q[1] for q in t) for t in s.dreiecke()]
        else:
            for t in s.dreiecke():
                A,B_,C=(s.P[q] for q in t); n=ein(np.cross(B_-A,C-A)); F.append((len(V),len(V)+1,len(V)+2))
                for q in t: V.append(s.P[q]); N.append(n); T.append(s.T[q]); K.append(KP[q])
    return c(V),c(N),c(T),F,c(K,int)
def istteam(s): return s.stil=='team'
def fertig(f,G=1024,seed=1):
    a=[s for s in f.S if not istteam(s)]; b=[s for s in f.S if istteam(s)]; w_=[s for s in f.S if getattr(s,'frei',False)]; malen.AKT=(malen.Gitter([s for s in f.S if not getattr(s,'frei',False)]),malen.Gitter(w_) if w_ else None)
    A_,D=atlas(a,G,seed); B_,_=atlas(b,G//4,seed+1,rand=2); E={getattr(s,'netz',None) for s in a}-{None}; f.zusatz={n:netzk([s for s in a if getattr(s,'netz',None)==n]) for n in sorted(E)}; return netzk([s for s in a if not getattr(s,'netz',None)]),netzk(b),A_,B_,D
def ton(A): return np.clip(255*(A/255.)**.88*1.16,0,255)
def pose(f,X,anim,bild,farbe=(.86,.60,.14)):
    M=welt(f.P,lokal(animation(anim),bild) if anim else None); I=np.linalg.inv(f.M); O=[]
    for (V,N,T,F,K),t,fb in((X[0],ton(X[2]),(1,1,1)),(X[1],X[3],farbe),*[(z,ton(X[2]),(1,1,1)) for z in f.zusatz.values()]): Q=M[K]@I[K]; O.append((np.einsum('nij,nj->ni',Q[:,:3,:3],V)+Q[:,:3,3],np.einsum('nij,nj->ni',Q[:,:3,:3],N),T,F,t,fb))
    return O
