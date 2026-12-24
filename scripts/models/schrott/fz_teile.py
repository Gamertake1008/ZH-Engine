"""Schrottbaron, Fahrzeuge: eigene Bauteile (Bleche mit Zackenrand, Schweissgestelle, Stacheln, Ketten, Raeder, Fachwerk, Faesser).

Achsen: x vorn, y links, z oben. Knochen: K[Name]=(Eltern, Ort im Raum). Stuecke haengen ueber 'knochen' an ihrem Knochen."""
import copy
from fz_stil import *
# ---------------------------------------------------------------- Flaechen
class Flaeche(Stueck):
    """ebenes Vieleck mit beliebigem Umriss; P: Punkte im Raum in Umlaufrichtung"""
    def __init__(s,P,stil,aus,knochen='CHASSIS',dichte=1.,**k):
        s.P=np.asarray(P,float)[:,None,:]; s.stil=stil; s.knochen=knochen; s.dichte=dichte; s.k=k; s.zu=False; s.glatt=False; s.dreh=False; p=s.P[:,0]; n=sum(np.cross(p[i]-p[0],p[(i+1)%len(p)]-p[0]) for i in range(1,len(p))); n/=max(1e-9,np.linalg.norm(n)); g=n@c(aus,float)<0; n=-n if g else n
        s.N=np.tile(n,(len(p),1))[:,None,:]; a=np.cross((0,0,1.),n) if abs(n[2])<.92 else np.cross(n,(0,1.,0)); a/=np.linalg.norm(a); b=np.cross(n,a); q=np.stack([p@a,p@b],1); mn=q.min(0); gr=np.maximum(q.max(0)-mn,1e-6); s.UV=((q-mn)/gr)[:,None,:]; s.gr=tuple(gr); s._t=_ohren(q)
    def dreiecke(s): return [((a,0),(b,0),(d,0)) for a,b,d in s._t]
def _ohren(q):
    """zerlegt ein einfaches Vieleck in Dreiecke, gegen den Uhrzeigersinn"""
    n=len(q); I=list(range(n)); x=lambda a,b,d:(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0]); A=sum(q[i][0]*q[(i+1)%n][1]-q[(i+1)%n][0]*q[i][1] for i in range(n)); I=I if A>0 else I[::-1]; T=[]; fehl=0
    while len(I)>3 and fehl<=len(I):
        i,j,k=I[0],I[1],I[2]; a,b,d=q[i],q[j],q[k]
        if x(a,b,d)>1e-9 and not any(x(a,b,q[m])>=-1e-9 and x(b,d,q[m])>=-1e-9 and x(d,a,q[m])>=-1e-9 for m in I[3:]): T.append((i,j,k)); I.pop(1); fehl=0
        elif abs(x(a,b,d))<=1e-9: I.pop(1); fehl=0
        else: I=I[1:]+I[:1]; fehl+=1
    if len(I)==3: T.append(tuple(I))
    return T
def viereck(a,b,d,e,stil,aus,**k): return [Flaeche([a,b,d,e],stil,aus,**k)]
def blech(o,u,v,P,t,stil,rueck=None,rand='rost',**k):
    """Blechtafel mit Dicke: Umriss P in der Ebene (o; u,v), Dicke t nach hinten"""
    o,u,v=c(o,float),c(u,float),c(v,float); u/=np.linalg.norm(u); v=v-u*(u@v); v/=np.linalg.norm(v); n=np.cross(u,v); A=[o+u*a+v*b for a,b in P]; B=[p-n*t for p in A]; kr={**k,'dichte':k.get('dichte',1)*.5}; m=sum(A)/len(A)-n*t/2; kr.pop('bild',None); kr.pop('muster',None)
    R=Stueck([[p,q] for p,q in zip(A+A[:1],B+B[:1])],rand,tuple(m),glatt=False,**kr); return [Flaeche(A,stil,n,**k),Flaeche(B,rueck or 'rostdunkel',-n,**kr),R]
def zacken(w,h,r,rau=.18,ecke=.5):
    """Umriss einer grob gebrannten Tafel w x h, Mitte im Ursprung"""
    P=[]
    for (a,b),(d,e) in zip(((-1,-1),(1,-1),(1,1),(-1,1)),((1,-1),(1,1),(-1,1),(-1,-1))):
        q=min(w,h)*ecke*.35*r.uniform(.4,1.3); L=w if b==e else h; dx,dy=(d-a)/2,(e-b)/2; P.append((a*w/2+dx*q,b*h/2+dy*q))
        for t in np.linspace(0,1,max(2,int(L/1.8))+1)[1:-1]: z=r.uniform(-rau,rau); P.append((a*w/2+dx*(q+(L-2*q)*t)+dy*z,b*h/2+dy*(q+(L-2*q)*t)-dx*z))
        P.append((d*w/2-dx*q,e*h/2-dy*q))
    return P
def eck(w,h,f=.3): return [(-w/2+f,-h/2),(w/2-f,-h/2),(w/2,-h/2+f),(w/2,h/2-f),(w/2-f,h/2),(-w/2+f,h/2),(-w/2,h/2-f),(-w/2,-h/2+f)]
def schraube(o,n,r=.16,**k):
    n=c(n,float); n/=np.linalg.norm(n); return [form.dreh(o,n,[(0,r),(r*.8,r*.85),(r*.95,.01)],'stahl',5,dichte=.5,bild='schraube',**k)]
def flick(o,u,v,w,h,stil,r=None,t=.16,schr=4,**k):
    """aufgesetzte Flickenplatte mit Schraubkoepfen"""
    P=zacken(w,h,r,.10) if r is not None else eck(w,h,min(w,h)*.14); u_,v_=c(u,float),c(v,float); u_/=np.linalg.norm(u_); v_-=u_*(u_@v_); v_/=np.linalg.norm(v_); n=np.cross(u_,v_); S=blech(o,u,v,P,t,stil,**k); kn={'knochen':k['knochen']} if 'knochen' in k else {}
    for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))[:schr]: S+=schraube(c(o)+u_*a*(w/2-.42)+v_*b*(h/2-.42),n,**kn)
    return S
# ---------------------------------------------------------------- Koerper
def kasten(x0,x1,y0,y1,z0,z1,stil,f=.22,deckel=None,**k):
    """Quader mit gebrochenen Kanten"""
    x0,x1,y0,y1,z0,z1=min(x0,x1),max(x0,x1),min(y0,y1),max(y0,y1),min(z0,z1),max(z0,z1); f=min(f,(x1-x0)*.4,(y1-y0)*.4,(z1-z0)*.4)
    def R(x,e): return [(x,y,z) for y,z in((y0+f+e,z0+e),(y1-f-e,z0+e),(y1-e,z0+f+e),(y1-e,z1-f-e),(y1-f-e,z1-e),(y0+f+e,z1-e),(y0+e,z1-f-e),(y0+e,z0+f+e))]
    A=[R(x0,f*.8),R(x0+f,0),R(x1-f,0),R(x1,f*.8)]; return [Stueck([q+q[:1] for q in A],stil,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),glatt=False,**k),Flaeche(A[0],deckel or stil,(-1,0,0),**k),Flaeche(A[3],deckel or stil,(1,0,0),**k)]
def zug(sek,stil,vorn=None,hinten=None,glatt=False,ref='aussen',offen=False,**k):
    """zieht Querschnitte [(x,[(y,z),...])] zu einem Koerper; gleiche Punktzahl je Schnitt"""
    G=[[(x,y,z) for y,z in P] for x,P in sek]; S=[Stueck([q+q[:1] for q in G],stil,ref,glatt=glatt,zu=glatt,**k)]; s=1 if sek[-1][0]>=sek[0][0] else -1
    if not offen: S+=[Flaeche(G[0],hinten or stil,(-s,0,0),**k),Flaeche(G[-1],vorn or stil,(s,0,0),**k)]
    return S
def spiegelP(P): return P+[(-y,z) for y,z in P[::-1]]
def profil(P,y0,y1,stil,seite=None,**k):
    """Umriss in der Laengsebene (x,z), von y0 bis y1 ausgezogen"""
    y0,y1=min(y0,y1),max(y0,y1); P=[tuple(p) for p in P]; A=sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P))); P=P if A>0 else P[::-1]
    G=[[(x,y0,z),(x,y1,z)] for x,z in P+P[:1]]; B=Stueck(G,stil,('dir',0,0,1),glatt=False,**k)
    if not B.dreh: B.dreh=True; B.N=-B.N
    return [B,Flaeche([(x,y0,z) for x,z in P],seite or stil,(0,-1,0),**k),Flaeche([(x,y1,z) for x,z in P],seite or stil,(0,1,0),**k)]
def rohr(a,b,r,stil='rost',n=6,r2=None,enden=True,**k):
    a,b=c(a,float),c(b,float); L=np.linalg.norm(b-a); S=[form.dreh(a,b-a,[(0,r),(L,r2 or r)],stil,n,**{'dichte':.7,**k})]
    return S+[form.scheibe(b,b-a,r2 or r,stil,n,**{'dichte':.6,**k}),form.scheibe(a,a-b,r,stil,n,**{'dichte':.6,**k})] if enden else S
def dreh(o,ax,P,stil,n=14,**k): return [form.dreh(o,ax,P,stil,n,**k)]
def scheibe(o,ax,r,stil,n=14,**k): return [form.scheibe(o,ax,r,stil,n,**k)]
def zyl(o,ax,l,r,stil,deckel=None,n=14,f=.12,r2=None,**k):
    """Walze mit gebrochenen Kanten"""
    ax=c(ax,float); ax/=np.linalg.norm(ax); q=r2 or r; f=min(f,r*.4,l*.3); d={x:y for x,y in k.items() if x!='muster'}; return dreh(o,ax,[(0,r-f),(f,r),(l-f,q),(l,q-f)],stil,n,**k)+scheibe(o,-ax,r-f,deckel or stil,n,**d)+scheibe(c(o,float)+ax*l,ax,q-f,deckel or stil,n,**d)
def kurve(P,n=4):
    """glatte Linie durch die Punkte"""
    P=[c(p,float) for p in P]; Q=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; O=[]
    for i in range(1,len(Q)-2):
        a,b,d,e=Q[i-1:i+3]
        for t in np.arange(n)/n: O.append(.5*(2*b+(d-a)*t+(2*a-5*b+4*d-e)*t*t+(3*b-a-3*d+e)*t**3))
    return O+[P[-1]]
def leitung(P,r,stil='rost',n=6,r2=None,enden=False,zu=False,**k):
    """Rohr oder Schlauch entlang einer Linie"""
    P=[c(p,float) for p in P]; P=P+[P[0]] if zu else P; m=len(P); r2=r if r2 is None else r2; G=[]; e=None
    for i,p in enumerate(P):
        a=(P[(i+1)%(m-1)]-P[(i-1)%(m-1)]) if zu else P[min(m-1,i+1)]-P[max(0,i-1)]; a=a/max(1e-9,np.linalg.norm(a))
        if e is None: e=np.cross((0,0,1.),a) if abs(a[2])<.9 else np.cross((1.,0,0),a)
        e=e-a*(a@e); e/=np.linalg.norm(e); f=np.cross(a,e); q=r+(r2-r)*i/max(1,m-1); G.append([p+q*(math.cos(w)*e+math.sin(w)*f) for w in np.linspace(0,2*math.pi,n+1)])
    S=[Stueck(G,stil,'aussen',zu=True,**{'dichte':.7,**k})]
    return S+[form.scheibe(P[-1],P[-1]-P[-2],r2,stil,n,**k),form.scheibe(P[0],P[0]-P[1],r,stil,n,**k)] if enden else S
def ringrohr(o,ax,R,r,stil='rost',n=14,m=5,**k):
    ax=c(ax,float); ax/=np.linalg.norm(ax); e=np.cross(ax,(0,0,1.) if abs(ax[2])<.9 else (1.,0,0)); e/=np.linalg.norm(e); f=np.cross(ax,e); return leitung([c(o,float)+R*(math.cos(q)*e+math.sin(q)*f) for q in np.arange(n)*2*math.pi/n],r,stil,m,zu=True,**k)
# ---------------------------------------------------------------- Lage aendern
def _um(S,o,M):
    o=c(o,float)
    for s in S: s.P=(s.P-o)@M.T+o; s.N=s.N@M.T
    return S
def kippe(S,o,g): q=math.radians(g); return _um(S,o,c([[math.cos(q),0,-math.sin(q)],[0,1,0],[math.sin(q),0,math.cos(q)]]))        # Nase g Grad hoch
def wende(S,o,g): q=math.radians(g); return _um(S,o,c([[math.cos(q),-math.sin(q),0],[math.sin(q),math.cos(q),0],[0,0,1]]))      # nach links
def rolle(S,o,g): q=math.radians(g); return _um(S,o,c([[1,0,0],[0,math.cos(q),-math.sin(q)],[0,math.sin(q),math.cos(q)]]))
def schieb(S,d):
    for s in S: s.P=s.P+c(d,float)
    return S
def gross(S,o,f):
    for s in S: s.P=(s.P-c(o,float))*f+c(o,float); s.gr=tuple(q*f for q in s.gr)
    return S
def kopie(S): return [copy.copy(s) for s in S]
def an(S,kn):
    for s in S: s.knochen=kn
    return S
def beide(f): return f(1)+f(-1)
# ---------------------------------------------------------------- Schrott-Zierrat
def stachel(o,ax,l=1.6,r=.28,stil='stahl',n=5,**k): return [form.dreh(o,ax,[(0,r),(l*.35,r*.72),(l,.01)],stil,n,dichte=.6,bild='stachel',**k)]
def stachelreihe(a,b,n,ax,l=1.6,r=.28,rng=None,**k):
    S=[]; a,b=c(a,float),c(b,float)
    for i in range(n): q=1 if rng is None else rng.uniform(.75,1.2); d=c(ax,float)+(0 if rng is None else rng.uniform(-.13,.13,3)); S+=stachel(a+(b-a)*(i/(n-1) if n>1 else .5),d,l*q,r,**k)
    return S
def gliederkette(P,g=.55,r=.12,**k):
    """Kette aus einzelnen Gliedern entlang der Linie P; g = Gliedlaenge"""
    P=[c(p,float) for p in P]; w=np.r_[0,np.cumsum([np.linalg.norm(b-a) for a,b in zip(P,P[1:])])]; n=max(1,int(round(w[-1]/(g*.78)))); O=[c([np.interp(t,w,[p[i] for p in P]) for i in range(3)]) for t in np.linspace(0,w[-1],n+1)]; S=[]
    for i,(a,b) in enumerate(zip(O,O[1:])):
        d=(b-a)/np.linalg.norm(b-a); e=np.cross(d,(0,0,1.) if abs(d[2])<.9 else (1.,0,0)); e/=np.linalg.norm(e); e=np.cross(d,e) if i%2 else e; m=(a+b)/2; h=g*.5; q=g*.27; S+=leitung([m+d*h*x+e*q*y for x,y in((-1,-.4),(-1,.4),(-.55,1),(.55,1),(1,.4),(1,-.4),(.55,-1),(-.55,-1))],r,'stahl',3,zu=True,bild='glied',**k)
    return S
def durchhang(a,b,t,n=8): a,b=c(a,float),c(b,float); return [a+(b-a)*s-c((0,0,4*t*s*(1-s))) for s in np.linspace(0,1,n+1)]
def reifen(m,r,b,felge='creme',stollen=.09,n=18,ax=(0,1,0),**k):
    """Gelaendereifen mit Stollen, gewoelbter Flanke und tiefer Stahlfelge"""
    m,ax=c(m,float),c(ax,float); ax/=np.linalg.norm(ax); h=b/2; f=k.pop('bild',''); S=dreh(m-ax*h,ax,[(b*.10,r*.60),(0,r*.72),(b*.05,r*.90),(b*.16,r)],'gummi',n,dichte=.55,bild='flanke'+f,**k)+dreh(m-ax*h,ax,[(b*.84,r),(b*.95,r*.90),(b,r*.72),(b*.90,r*.60)],'gummi',n,dichte=.55,bild='flanke'+f,**k); q=dreh(m-ax*h,ax,[(b*.16,r),(b*.5,r*(1+stollen*.3)),(b*.84,r)],'gummi',n*2,dichte=.6,bild='lauf'+f,**k)
    for s in q:
        for i in range(3): 
            w=(np.arange(s.P.shape[1])+(i==1))%2; o=m-ax*h; p=s.P[i]; t=((p-o)@ax)[:,None]*ax; s.P[i]=o+t+(p-o-t)*(1-stollen*w)[:,None]
        s.glatt=False
    S+=q
    for v in(1,-1): S+=dreh(m+ax*v*h*.80,-ax*v,[(0,r*.60),(b*.16,r*.52),(b*.17,.02)],'felge',14,ref=('dir',*(ax*v)),dichte=1.1,farbe=felge,bild='felge'+felge+f,**k)+dreh(m+ax*v*(h*.80-b*.17),ax*v,[(0,r*.20),(b*.17,r*.17),(b*.19,.02)],'stahl',8,dichte=.6,bild='nabe'+f,**k)
    return S
def raeder(K,X,y,r,b,felge=('creme','rot','gelb','oliv'),stachel_=0,kn='TIRE',ab=1,**k):
    """Raeder paarweise als eigene Knochen; die Felgen sind zusammengesucht"""
    S=[]
    for i,x in enumerate(X):
        for j,v in enumerate((1,-1)):
            n=f'{kn}{2*i+j+ab:02}'; ri=r[i] if isinstance(r,(tuple,list)) else r; K[n]=('CHASSIS',(x,v*y,ri)); S+=reifen((x,v*y,ri),ri,b,felge[(i*2+j)%len(felge)],knochen=n,bild=f'{ri:.1f}',**k)
            if stachel_: S+=stachel((x,v*(y+b*.36),ri),(0,v,0),stachel_,ri*.16,knochen=n)
    return S
def feder(x,y,z0,z1,r=.35,**k): return rohr((x,y,z0),(x,y,z1),r*.45,'stahl',5,enden=False,**k)+leitung([(x+r*math.cos(q),y+r*math.sin(q),z0+(z1-z0)*q/(10*math.pi)) for q in np.linspace(0,10*math.pi,31)],r*.22,'rot',3,**k)
def bogenblech(x,v,y0,y1,z,r,stil,a0=10,a1=170,n=8,t=.14,**k):
    """Kotfluegel aus gerolltem Blech"""
    W=np.radians(np.linspace(a0,a1,n+1)); G=[[(x+q*math.cos(w),v*y,z+q*math.sin(w)) for y,q in((y0,r-t),(y0,r),(y1,r),(y1,r-t),(y0,r-t))] for w in W]; m=(x,v*(y0+y1)/2,z); S=[Stueck([g[1:3] for g in G],stil,m,**k),Stueck([[g[3],g[0]] for g in G],'rostdunkel',('gegen',*m),dichte=.4,**{q:w for q,w in k.items() if q!='dichte'})]
    for i,vv in((0,-v),(1,v)): S.append(Stueck([[(x+q*math.cos(w),v*(y0,y1)[i],z+q*math.sin(w)) for q in(r-t,r)] for w in W],'rost',('dir',0,vv,0),dichte=.5,**{q:w for q,w in k.items() if q!='dichte'}))
    return S
def fass(m,ax,r=1.05,l=3.2,farbe='rot',zeichen=0,**k):
    m,ax=c(m,float),c(ax,float); ax/=np.linalg.norm(ax); o=m-ax*l/2; P=[(0,r*1.04),(.05*l,r*1.04),(.07*l,r)]
    for q in(.33,.67): P+=[((q-.03)*l,r),(q*l,r*1.06),((q+.03)*l,r)]
    P+=[(.93*l,r),(.95*l,r*1.04),(l,r*1.04)]; S=dreh(o,ax,P,'fass',12,farbe=farbe,zeichen=zeichen,bild=f'fass{farbe}{l:.1f}{zeichen}',**k)
    for t,v in((.04,-1),(.96,1)): S+=scheibe(o+ax*l*t,ax*v,r,'lack',12,farbe=farbe,dichte=.8,bild='deckel'+farbe,platten=99,**k)
    return S
def kanister(x,y,z,farbe='oliv',ax='x',**k):
    l,b=(1.5,.7) if ax=='x' else (.7,1.5); S=kasten(x-l/2,x+l/2,y-b/2,y+b/2,z,z+1.9,farbe,.18,bild='kan'+farbe+ax,platten=99,**k); return S+leitung([(x-l*.3,y-b*.3,z+1.85),(x-l*.25,y-b*.25,z+2.2),(x+l*.25,y+b*.25,z+2.2),(x+l*.3,y+b*.3,z+1.85)],.10,'rost',4,**k)
def auspuff(P,r=.34,**k):
    P=[c(p,float) for p in P]; return leitung(kurve(P,3),r,'rost',8,**k)+scheibe(P[-1],P[-1]-P[-2],r*.98,'schwarz',8,dichte=.5,**k)
def lampe(o,r=.5,ax=(1,0,0),gitter=True,**k):
    o,ax=c(o,float),c(ax,float); ax/=np.linalg.norm(ax); S=dreh(o-ax*r*1.1,ax,[(0,r*.35),(r*.5,r*.9),(r*1.05,r*1.08),(r*1.2,r*1.08),(r*1.2,r*.92)],'stahl',10,**k)+scheibe(o-ax*.02,ax,r*.95,'leuchte',10,dichte=1.2,bild='lampe',**k)
    return S
def gelaender(P,z,h=1.4,r=.10,**k):
    S=[]
    for a,b in zip(P,P[1:]): S+=rohr((*a,z+h),(*b,z+h),r,'rost',4,enden=False,**k)+rohr((*a,z+h*.5),(*b,z+h*.5),r*.8,'rost',4,enden=False,**k)
    for a in P: S+=rohr((*a,z-.1),(*a,z+h+.1),r*1.1,'rost',4,enden=False,**k)
    return S
def leiter(a,b,u,w=.55,**k):
    a,b,u=c(a,float),c(b,float),c(u,float)*w; S=rohr(a-u,b-u,.10,'rost',4,enden=False,**k)+rohr(a+u,b+u,.10,'rost',4,enden=False,**k); n=max(2,int(np.linalg.norm(b-a)/.9))
    for i in range(n): p=a+(b-a)*(i+.5)/n; S+=rohr(p-u,p+u,.08,'stahl',4,enden=False,**k)
    return S
def fachwerk(a,b,w0,w1,n,stil='gelb',r=.22,h=(0,0,1),d=.12,**k):
    """viereckiger Gittermast von a nach b, Kantenlaenge w0 -> w1, n Felder"""
    a,b=c(a,float),c(b,float); ax=(b-a)/np.linalg.norm(b-a); u=np.cross(h,ax); u/=np.linalg.norm(u); v=np.cross(ax,u); E=lambda t,i:a+(b-a)*t+(u*(-1,1,1,-1)[i%4]+v*(-1,-1,1,1)[i%4])*(w0+(w1-w0)*t)/2; S=[]
    for i in range(4):
        S+=rohr(E(0,i),E(1,i),r,stil,5,**k)
        for j in range(n): s,t=j/n,(j+1)/n; p,q=(E(s,i),E(t,i+1)) if (i+j)%2 else (E(s,i+1),E(t,i)); S+=rohr(p,q,d,stil,4,enden=False,bild=f'strebe{j}',**k)+rohr(E(t,i),E(t,i+1),d,stil,4,enden=False,bild=f'quer{j}',**k)
    return S
def fahne(x,y,z,h=7,l=4.2,b=2.6,**k):
    """zerfetzte Fahne in Spielerfarbe, weht nach hinten"""
    S=rohr((x,y,z),(x-.3,y,z+h),.12,'rost',5,**k)+stachel((x-.3,y,z+h),(0,0,1),1.0,.2,**k); r=np.random.default_rng(int(x*7+z)&255); E=r.uniform(.72,1.05,5); W=np.linspace(0,1,5)
    G=lambda e:[[(x-.35-l*s*E[j],y+e+.45*math.sin(s*6.2+w*1.2)*s,z+h-.35-b*w-.9*s*s*.6) for j,w in enumerate(W)] for s in np.linspace(0,1,7)]
    return S+[Stueck(G(.04*v),'team',('dir',0,v,0),tuch=1,**k) for v in(1,-1)]
def farbtafel(o,u,v,w,h,t=.14,f=.35,**k):
    """Blechtafel in Spielerfarbe"""
    S=blech(o,u,v,eck(w,h,f),t,'team',rueck='rostdunkel',rand='rost',**k); return S
def sack(o,g,ax=0,**k):
    l,b,h=g; S=[Stueck([[(o[0]+(l/2*x if ax==0 else b/2*y*q),o[1]+(b/2*y*q if ax==0 else l/2*x),o[2]+h/2+h/2*z*q) for y,z in((-1,-.6),(1,-.6),(1.1,.1),(.7,.9),(-.7,.9),(-1.1,.1),(-1,-.6))] for x,q in((-1,.35),(-.85,.9),(0,1.05),(.85,.9),(1,.35))],'sack',(o[0],o[1],o[2]+h/2),bild=f'sack{ax}',**k)]; return S
# ---------------------------------------------------------------- Gleiskette
PER=4.4        # so lang ist ein Kettenbild mit vier Gliedern
def huelle(P):
    P=sorted(set((round(float(x),4),round(float(z),4)) for x,z in P))
    def halb(P):
        L=[]
        for p in P:
            while len(L)>1 and (L[-1][0]-L[-2][0])*(p[1]-L[-2][1])-(L[-1][1]-L[-2][1])*(p[0]-L[-2][0])<=1e-9: L.pop()
            L.append(p)
        return L
    a,b=halb(P),halb(P[::-1]); return a[:-1]+b[:-1]
def gleis(K,v,y,b,R,rollen,nr=1,dick=.5,farben=('oliv','tan','rost_','gelb'),zahn=(0,-1),speiche=6,**k):
    """Gleiskette einer Seite (v=1 links). R: Umlenkpunkte (x,z,Radius aussen), rollen: sichtbare Raeder (x,z,Radius)"""
    P=huelle([(x+r*math.cos(q),z+r*math.sin(q)) for x,z,r in R for q in np.arange(16)*math.pi/8]); P=P+P[:1]; A=[]
    for p,q in zip(P,P[1:]):
        n=max(1,int(math.dist(p,q)//6)+1); A+=[(p[0]+(q[0]-p[0])*t/n,p[1]+(q[1]-p[1])*t/n) for t in range(n)]
    A.append(A[0]); m=c((np.mean([p[0] for p in A]),v*y,np.mean([p[1] for p in A]))); kn=f"TREADS{'L' if v>0 else 'R'}{nr:02}"; y0,y1=v*y-b/2,v*y+b/2; N=[]
    for i in range(len(A)-1): p,q,s=A[i-1 if i else -2],A[i],A[i+1]; d=c((s[0]-p[0],s[1]-p[1])); d/=np.linalg.norm(d); N.append((-d[1],d[0]))
    N.append(N[0]); I=[(p[0]+n[0]*dick,p[1]+n[1]*dick) for p,n in zip(A,N)]; I=I if (I[0][0]-m[0])**2+(I[0][1]-m[2])**2<(A[0][0]-m[0])**2+(A[0][1]-m[2])**2 else [(p[0]-n[0]*dick,p[1]-n[1]*dick) for p,n in zip(A,N)]
    w=np.r_[0,np.cumsum([math.dist(p,q) for p,q in zip(A,A[1:])])]; w=w/w[-1]*round(w[-1]/PER); B=Stueck([[(p[0],y0,p[1]),(p[0],y1,p[1])] for p in A],'KETTE',tuple(m),knochen=kn); B.T=np.stack([np.stack([-w,-w],1),np.tile([.02,.98],(len(A),1))],2); S=[B]
    for vv,yy in((1,y1),(-1,y0)): S.append(Stueck([[(p[0],yy,p[1]) for p in A],[(p[0],yy,p[1]) for p in I]],'kettenseite',('dir',0,vv,0),dichte=.7,**k))
    S.append(Stueck([[(p[0],y0,p[1]),(p[0],y1,p[1])] for p in I],'rostdunkel',('gegen',*m),dichte=.35,glatt=False,**k)); S+=[Flaeche([(p[0],v*y,p[1]) for p in I[:-1]],'dunkel',(0,vv,0),dichte=.35,**k) for vv in(1,-1)]
    ya=v*(y+b/2)
    for i,(x,z,r) in enumerate(rollen):
        f=farben[i%len(farben)]; f='orange' if f=='rost_' else f; g=ya-v*(.12+.22*(i%2)); z_=[q%len(rollen) for q in zahn]; bi=f'rolle{r:.2f}{f}'
        if i in z_:                      # Treib- und Leitrad: Zahnkranz mit Speichen
            S+=dreh((x,g-v*b*.30,z),(0,v,0),[(0,r),(b*.30,r)],'rost',18,dichte=.5,**k)+dreh((x,g,z),(0,v,0),[(0,r),(.02,r*.80),(-.35,r*.78)],'stahl',18,ref=('dir',0,v,0),bild='kranz'+bi,**k)+scheibe((x,g-v*.36,z),(0,v,0),r*.8,'dunkel',14,dichte=.5,**k)+dreh((x,g-v*.3,z),(0,v,0),[(0,r*.34),(.42,r*.30),(.50,.02)],f,10,platten=99,bild='nabe'+bi,**k)
            for a in range(speiche): q=2*math.pi*a/speiche; S+=rohr((x+r*.25*math.cos(q),g-v*.12,z+r*.25*math.sin(q)),(x+r*.86*math.cos(q),g-v*.12,z+r*.86*math.sin(q)),r*.10,f,4,enden=False,bild='sp'+bi,platten=99,**k)
        else: S+=dreh((x,g-v*b*.40,z),(0,v,0),[(0,r),(b*.40-.12,r),(b*.40,r*.93)],'gummi',16,dichte=.45,bild='rl'+bi,**k)+dreh((x,g,z),(0,v,0),[(0,r*.93),(-.16,r*.66),(-.05,r*.30),(.16,r*.26),(.20,.02)],'rolle',16,ref=('dir',0,v,0),dichte=1.2,farbe=f,loecher=5+i%3,bild=bi,**k)
    K[f"TREADFX{(1 if v>0 else 2)+2*(nr-1):02}"]=('CHASSIS',(min(r[0] for r in R),v*y,.2)); return S
def kn(**k): return {'CHASSIS':(None,(0,0,0)),**k}
