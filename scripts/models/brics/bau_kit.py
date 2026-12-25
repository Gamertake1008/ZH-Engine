"""Baukasten der Fraktion BRICS fuer Gebaeude: Rechnen, Oberflaechen, Texturblatt, Verwitterung, Vorschau.

Aussehen: heller Sichtbeton, sandgruener Panzerstahl, graublaues Wellblech, ein Streifen Bronzegold, Leitform Sechseck.
Achsen: x vorn (Ausfahrt), y links, z oben, Boden z=0. Bauteile (Gelaender, Luefter, Container ...) stehen in bau_teile.py.

Ablauf: Ein Bauwerk ist eine Liste von Stuecken (Gitter mit Oberflaeche). Atlas packt sie in ein Bild und malt sie einmal;
Schaden und Schnee werden danach fuer das ganze Blatt aus Ort und Richtung jedes Bildpunkts gerechnet, darum laufen Russ und
Schnee ohne Naht ueber benachbarte Flaechen. Kleine gleiche Teile teilen sich ihren Platz im Bild."""
import os,sys,math,copy,struct,numpy as np
_h=os.path.dirname(os.path.abspath(__file__))
for _p in('D:/ZH-Messung/modelle-hd','../../renderer/terrainhd','..','.'): sys.path.insert(0,os.path.normpath(os.path.join(_h,_p)))
sys.dont_write_bytecode=True
import w3dlib as w
from bcenc_fast import encode
from terrainhd import write_png
A_=np.array; F4=np.float32
# ---------------------------------------------------------------- Flaechenstueck
class Stueck:
    """P: Gitter (a,b,3). aus: Richtung nach aussen (x,y,z), 'aussen' oder 'innen' (Koerper um die Mitte jeder Reihe).
    uv 'gitter' folgt dem Gitter, 'eben' projiziert auf die Ebene (Vielecke). zu: Reihe ist ein geschlossener Ring."""
    def __init__(s,P,stil,aus,uv='gitter',zu=False,glatt=True,dichte=1.,**k):
        s.P=P=A_(P,float); s.stil=stil; s.zu=zu; s.glatt=glatt; s.dichte=dichte; s.k=k; s.uvart=uv; s.knochen='CHASSIS'; s.nur='HDE'; s.gruppe=None
        a,b=P.shape[:2]; du=np.gradient(P,axis=0); dv=np.gradient(P,axis=1)
        if zu: q=np.concatenate([P[:,-2:-1],P,P[:,1:2]],1); dv=(q[:,2:]-q[:,:-2])/2
        N=np.cross(du,dv); l=np.linalg.norm(N,axis=2,keepdims=True); N=np.where(l>1e-9,N/np.maximum(l,1e-9),0)
        fn=np.cross(P[1:,1:]-P[:-1,:-1],P[:-1,1:]-P[1:,:-1]); mid=(P[1:,1:]+P[:-1,:-1]+P[1:,:-1]+P[:-1,1:])/4
        if isinstance(aus,str): c=P[:,:-1].mean(1) if zu else P.mean(1); r=mid-((c[1:]+c[:-1])/2)[:,None]; r=-r if aus=='innen' else r
        else: r=np.ones_like(mid)*A_(aus,float)
        s.dreh=bool((fn*r).sum()<0); N=-N if s.dreh else N
        for i in range(a):
            for j in range(b):
                if abs(N[i,j]).max()<1e-6: N[i,j]=N[min(i+1,a-1),j] if i==0 else N[i-1,j]
        s.N=N
        if uv=='gitter':
            du=np.linalg.norm(np.diff(P,axis=0),axis=2); dv=np.linalg.norm(np.diff(P,axis=1),axis=2); u=np.r_[0,np.cumsum(du.max(1))]; v=np.r_[0,np.cumsum(dv.max(0))]
            s.UV=np.stack(np.meshgrid(u/max(u[-1],1e-9),v/max(v[-1],1e-9),indexing='ij'),2); s.gr=(max(u[-1],1e-3),max(v[-1],1e-3))
        else:
            n=N.reshape(-1,3).mean(0); n/=np.linalg.norm(n); e=np.cross((0,0,1.),n) if abs(n[2])<.9 else A_((1.,0,0)); e-=n*(e@n); e/=np.linalg.norm(e); f=np.cross(n,e); q=np.stack([P@e,P@f],2); mn=q.reshape(-1,2).min(0); g=np.maximum(q.reshape(-1,2).max(0)-mn,1e-3); s.UV=(q-mn)/g; s.gr=tuple(g)
    def karte(s,H,W):
        """Ort und Richtung je Bildpunkt"""
        if s.uvart=='gitter': return bilin(s.P,H,W,s.UV),bilin(s.N,H,W,s.UV)
        U=s.UV.reshape(-1,2); M=np.linalg.lstsq(np.c_[U,np.ones(len(U))],s.P.reshape(-1,3),rcond=None)[0].astype(F4); x,y=np.meshgrid((np.arange(W,dtype=F4)+.5)/W,(np.arange(H,dtype=F4)+.5)/H); n=s.N.reshape(-1,3).mean(0); return x[...,None]*M[0]+y[...,None]*M[1]+M[2],np.ones((H,W,3),F4)*(n/np.linalg.norm(n)).astype(F4)
def bilin(P,H,W,UV):
    a,b=P.shape[:2]; u,v=UV[:,0,0],UV[0,:,1]; x=(np.arange(W)+.5)/W; y=(np.arange(H)+.5)/H; i=np.clip(np.searchsorted(u,x,'right')-1,0,a-2); j=np.clip(np.searchsorted(v,y,'right')-1,0,b-2)
    fu=np.clip((x-u[i])/np.maximum(u[i+1]-u[i],1e-9),0,1).astype(F4)[None,:,None]; fv=np.clip((y-v[j])/np.maximum(v[j+1]-v[j],1e-9),0,1).astype(F4)[:,None,None]; Q=P.astype(F4).transpose(1,0,2); A,B=Q[j],Q[j+1]; return (A[:,i]*(1-fu)+A[:,i+1]*fu)*(1-fv)+(B[:,i]*(1-fu)+B[:,i+1]*fu)*fv
# ---------------------------------------------------------------- Bewegen
def dm(z=0,y=0,x=0):
    z,y,x=(math.radians(q) for q in(z,y,x)); c,s=math.cos,math.sin
    return A_([[c(z),-s(z),0],[s(z),c(z),0],[0,0,1]])@A_([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]])@A_([[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]])
def leg(S,p=(0,0,0),z=0,y=0,x=0,m=1.,R=None):
    """Kopie, um x, dann y, dann z gedreht (Grad), vergroessert, verschoben"""
    R=dm(z,y,x) if R is None else R; O=[]
    for s in S: t=copy.copy(s); t.P=(s.P*m)@R.T+A_(p,float); t.N=s.N@R.T; t.gr=tuple(g*m for g in s.gr); O.append(t)
    return O
def an(S,kn):
    """an einen Knochen haengen (bewegliches Teil)"""
    for s in S: s.knochen=kn
    return S
def nur(S,z):
    """nur in diesen Zustaenden sichtbar: H heil, D beschaedigt, E fast zerstoert"""
    for s in S: s.nur=z
    return S
def gruppe(S,g):
    """Baugruppe, die im Zustand E als Ganzes kippt oder absackt (Bau.sturz)"""
    for s in S: s.gruppe=g
    return S
# ---------------------------------------------------------------- Grundformen
def eck(r,n=6,a0=30,x=0,y=0,sx=1.,sy=1.): a=np.radians(a0+np.arange(n)*360/n); return np.stack([x+r*sx*np.cos(a),y+r*sy*np.sin(a)],1)
def flaeche(U,z,stil,aus=(0,0,1),**k):
    """ebenes Vieleck; U: Umriss (n,2) mit Hoehe z oder (n,3)"""
    U=A_(U,float); U=np.c_[U,np.full(len(U),float(z))] if U.shape[1]==2 else U; return [Stueck([[U.mean(0)]*(len(U)+1),[*U,U[0]]],stil,aus,uv='eben',**k)]
def koerper(Q,stil,oben=None,unten=None,seiten=None,**k):
    """gestapelte Umrisse Q [(Umriss, z)] mit gleicher Eckenzahl: je Seite ein ebenes Stueck. stil: ein Name oder je Abschnitt einer (None = offen, (Name,{Angaben}) erlaubt)"""
    O=[]; n=len(Q[0][0]); L=[np.c_[A_(U,float),np.full(n,float(z))] for U,z in Q]
    for i,(a,b) in enumerate(zip(L,L[1:])):
        st=stil[i] if isinstance(stil,(list,tuple)) and not(len(stil)==2 and isinstance(stil[1],dict)) else stil
        if st is None or np.abs(a-b).max()<1e-6: continue
        st,kk=st if isinstance(st,tuple) else (st,{}); mi=(a.mean(0)+b.mean(0))/2; flach=abs(Q[i][1]-Q[i+1][1])<1e-6; f=np.linalg.norm(a[:,:2]-a[:,:2].mean(0),axis=1).mean()-np.linalg.norm(b[:,:2]-b[:,:2].mean(0),axis=1).mean()
        for j in(range(n) if seiten is None else seiten):
            q=(j+1)%n; m=(a[j]+a[q]+b[j]+b[q])/4-mi; aus=(0,0,1. if f>0 else -1.) if flach else (m[0],m[1],0.)
            O.append(Stueck([[a[j],b[j]],[a[q],b[q]]],st,aus,uv='eben',**{**k,**kk}))
    if oben: O+=flaeche(Q[-1][0],Q[-1][1],oben,**k)
    if unten: O+=flaeche(Q[0][0],Q[0][1],unten,(0,0,-1),**k)
    return O
def kiste(m,g,stil,z=0,y=0,x=0,seiten='xXyYzZ',stile={},**k):
    """Quader, Mitte m, Groesse g"""
    h=A_(g,float)/2; O=[]
    for q in seiten:
        i='xyz'.index(q.lower()); v=1 if q.isupper() else -1; j,l=[a for a in range(3) if a!=i]; E=np.zeros((2,2,3)); E[...,i]=v*h[i]; E[0,:,j]=-h[j]; E[1,:,j]=h[j]; E[:,0,l]=-h[l]; E[:,1,l]=h[l]; n=np.zeros(3); n[i]=v; O.append(Stueck(E,stile.get(q,stil),n,**k))
    return leg(O,m,z,y,x)
def auf(x,y,z,a,b,h,stil,dreh=0,seiten='xXyYZ',**k): return kiste((x,y,z+h/2),(a,b,h),stil,z=dreh,seiten=seiten,**k)
def drehk(o,ax,prof,stil,n=12,aus='aussen',a0=0,a1=360,**k):
    """Drehkoerper um die Achse ax durch o; prof [(Weg, Radius)]"""
    ax=A_(ax,float); ax/=np.linalg.norm(ax); h=A_((0,0,1.)) if abs(ax[2])<.9 else A_((1.,0,0)); e=np.cross(h,ax); e/=np.linalg.norm(e); f=np.cross(ax,e); a=np.radians(np.linspace(a0,a1,n+1)); R=np.outer(np.cos(a),e)+np.outer(np.sin(a),f); return [Stueck([A_(o,float)+ax*t+r*R for t,r in prof],stil,aus,zu=a1-a0>=360,**k)]
def scheibe(o,ax,r,stil,n=12,a0=0,**k):
    ax=A_(ax,float); ax/=np.linalg.norm(ax); h=A_((0,0,1.)) if abs(ax[2])<.9 else A_((1.,0,0)); e=np.cross(h,ax); e/=np.linalg.norm(e); f=np.cross(ax,e); a=np.radians(a0+np.arange(n)*360/n); return flaeche(A_(o,float)+r*(np.outer(np.cos(a),e)+np.outer(np.sin(a),f)),0,stil,ax,**k)
def stab(a,b,r,stil='stahl',n=4,enden=False,**k):
    """Stange; n=4 kantig"""
    a,b=A_(a,float),A_(b,float); L=np.linalg.norm(b-a); k.setdefault('glatt',n>5); O=drehk(a,b-a,[(0,r),(L,r)],stil,n,a0=45 if n==4 else 0,a1=405 if n==4 else 360,**k)
    if enden: O+=scheibe(b,b-a,r,stil,n,45 if n==4 else 0)+scheibe(a,a-b,r,stil,n,45 if n==4 else 0)
    return O
def rohrzug(L,r,stil='rohr',n=8,bogen=None,enden=False,**k):
    """Rohr entlang der Punkte L mit runden Kruemmern"""
    L=[A_(p,float) for p in L]; bogen=r*2.2 if bogen is None else bogen; P=[L[0]]
    for a,b,c in zip(L,L[1:],L[2:]):
        u,v=a-b,c-b; lu,lv=np.linalg.norm(u),np.linalg.norm(v); g=min(bogen,lu*.45,lv*.45); p,q=b+u/lu*g,b+v/lv*g; P+=[(1-t)**2*p+2*t*(1-t)*b+t*t*q for t in(0,.33,.67,1)]
    P=A_(P+[L[-1]]); d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); e=np.cross(d[0],(0,0,1.) if abs(d[0][2])<.9 else (1.,0,0)); Q=[]; w_=np.linspace(0,2*math.pi,n+1)
    for p,t in zip(P,d): e=e-t*(e@t); e/=np.linalg.norm(e); f=np.cross(t,e); Q.append(p+r*(np.outer(np.cos(w_),e)+np.outer(np.sin(w_),f)))
    O=[Stueck(Q,stil,'aussen',zu=True,**k)]
    if enden: O+=scheibe(P[0],-d[0],r,stil,n)+scheibe(P[-1],d[-1],r,stil,n)
    return O
def kabel(a,b,t=1.5,r=.14,stil='kabel',n=7): u=np.linspace(0,1,n+1)[:,None]; P=A_(a,float)*(1-u)+A_(b,float)*u; P[:,2]-=t*4*(u*(1-u))[:,0]; return rohrzug(P,r,stil,4,bogen=.01)
def blatt(P,stil,dick=.1,hinten=None,**k):
    """duenne Flaeche mit Vorder- und Rueckseite"""
    P=A_(P,float); n=np.cross(P[-1,0]-P[0,0],P[0,-1]-P[0,0])+np.cross(P[-1,-1]-P[0,-1],P[-1,-1]-P[-1,0]); n/=np.linalg.norm(n); return [Stueck(P+n*dick/2,stil,n,**k),Stueck(P-n*dick/2,hinten or stil,-n,**k)]
def zug(U,y0,y1,stil,stirn=None,achse='y',offen=(),**k):
    """Querschnitt U [(x,z)] gegen den Uhrzeigersinn, laengs y ausgezogen (achse 'x': U ist (y,z), laengs x)"""
    U=A_(U,float); n=len(U); m=U.mean(0); f=(lambda p,t:(p[0],t,p[1])) if achse=='y' else (lambda p,t:(t,p[0],p[1])); O=[]
    for i in range(n):
        if i in offen: continue
        a,b=U[i],U[(i+1)%n]; d=b-a; q=A_((d[1],-d[0])); q=q if q@((a+b)/2-m)>0 else -q; st=stil[i%len(stil)] if isinstance(stil,list) else stil; O.append(Stueck([[f(a,y0),f(b,y0)],[f(a,y1),f(b,y1)]],st,f(q,0),**k))
    if stirn!='':
        for t,v in((y0,-1),(y1,1)): O+=flaeche([f(p,t) for p in U],0,stirn or (stil if isinstance(stil,str) else stil[0]),f((0,0),v),**k)
    return O
# ---------------------------------------------------------------- Rauschen
def rau(rng,H,W,cy,cx=None,okt=4):
    """glattes Rauschen 0..1, Zellen in Bildpunkten"""
    cx=cy if cx is None else cx; O=np.zeros((H,W),F4); g=0
    for o in range(okt):
        zy,zx=max(1.6,cy/2**o),max(1.6,cx/2**o); R=rng.random((int(H/zy)+3,int(W/zx)+3)).astype(F4); y=np.arange(H)/zy+rng.random(); x=np.arange(W)/zx+rng.random(); i,j=y.astype(int),x.astype(int); fy=(y-i).astype(F4); fx=(x-j).astype(F4); fy=(fy*fy*(3-2*fy))[:,None]; fx=(fx*fx*(3-2*fx))[None]; a,b=R[i],R[i+1]; O+=.55**o*((a[:,j]*(1-fx)+a[:,j+1]*fx)*(1-fy)+(b[:,j]*(1-fx)+b[:,j+1]*fx)*fy); g+=.55**o
    return O/g
_R=np.random.default_rng(77).random(1<<18).astype(F4)
def rau3(P,z,okt=3,s=0):
    """Rauschen im Raum: gleicher Ort, gleicher Wert, darum ohne Naht ueber alle Flaechen (Tabelle 64x64x64, wiederholt sich)"""
    form=P.shape[:-1]; P=P.reshape(-1,3); O=np.empty(len(P),F4); n=1<<18
    for a in range(0,len(P),n):
        Q=P[a:a+n].astype(F4); S=np.zeros(len(Q),F4); g=0
        for o in range(okt):
            q=Q*F4(2**o/z)+F4(37.3*(o+1)+s*11.7+512); i=q.astype(np.int32); f=q-i; f=f*f*(3-2*f); i&=63; j=(i+1)&63; X=(i[:,0]<<12,j[:,0]<<12); Y=(i[:,1]<<6,j[:,1]<<6); Z=(i[:,2],j[:,2]); fx,fy,fz=f.T
            e=lambda u,v:(lambda k:_R[k+Z[0]]*(1-fz)+_R[k+Z[1]]*fz)(X[u]+Y[v]); S+=F4(.55**o)*((e(0,0)*(1-fy)+e(0,1)*fy)*(1-fx)+(e(1,0)*(1-fy)+e(1,1)*fy)*fx); g+=.55**o
        O[a:a+n]=S/g
    return O.reshape(form)
def stufe(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
# ---------------------------------------------------------------- Farben und Oberflaechen
FARBE=dict(gruen=(120,122,90),hell=(152,149,114),dunkel=(82,86,65),beton=(172,167,154),betond=(134,131,122),blech=(112,125,136),grau=(126,128,126),zink=(156,160,160),bronze=(176,134,64),gelb=(196,154,50),weiss=(202,200,190),rot=(142,58,44),blau=(66,92,116),oliv=(92,96,62),sand=(178,158,116),schwarz=(38,38,38),holz=(146,116,78),erde=(136,116,84),orange=(178,98,48))
MAT={}; BODEN=set(); OHNE={'lampe','schwarz'}
def mat(f): MAT[f.__name__[1:]]=f; return f
class K:
    """Angaben beim Malen: u,v 0..1; a,b Ort auf der Flaeche in Spieleinheiten (Waende: a waagrecht, b Hoehe); e Abstand zum Rand"""
    def __init__(k,s,H,W,D,rng,pos,nor):
        k.s=s; k.H,k.W,k.D,k.rng,k.pos,k.nor=H,W,D,rng,pos,nor; k.L0,k.L1=s.gr; x=(np.arange(W,dtype=F4)+.5)/W; y=(np.arange(H,dtype=F4)+.5)/H; k.u,k.v=np.meshgrid(x,y); k.xx,k.yy=k.u*k.L0,k.v*k.L1; k.e=np.minimum(np.minimum(k.xx,k.L0-k.xx),np.minimum(k.yy,k.L1-k.yy)) if not s.zu else np.minimum(k.xx,k.L0-k.xx)
        n=nor.reshape(-1,3).mean(0); k.wand=abs(n[2])<.72 and not s.zu
        if s.zu: k.a,k.b=k.yy,k.xx
        elif s.k.get('lokal'): k.a,k.b=k.xx,k.yy
        elif k.wand: t=A_((-n[1],n[0])); t/=max(1e-6,np.linalg.norm(t)); k.a=pos[...,0]*t[0]+pos[...,1]*t[1]; k.b=pos[...,2]
        else: k.a,k.b=pos[...,0],pos[...,1]
    def n(k,z,o=4,zx=None): return rau(k.rng,k.H,k.W,k.D*z,k.D*(zx or z),o)[...,None]
    def f(k,c): return np.ones((k.H,k.W,3),F4)*A_(FARBE.get(c,c) if isinstance(c,str) else c,F4)
    def farbe(k,st): return k.f(k.s.k.get('farbe',st))
    def lauf(k,z=.5,l=5.): return k.n(l,3,z) if not k.quer() else k.n(z,3,l)      # senkrechte Laeufer
    def quer(k): return k.s.uvart=='gitter' and k.wand and abs(np.ptp(k.pos[:,0,2]))<abs(np.ptp(k.pos[0,:,2]))
def misch(I,f,m): m=m if m.ndim==3 else m[...,None]; return I*(1-m)+A_(f,F4)*m
def zell(i,j,s=0): return (np.sin(i*12.9898+j*78.233+s*3.1)*43758.5453)%1
def altern(k,I,kanten=.55,laeufer=.30,staub=.30):
    """Staub, Laeufer, abgewetzte Kanten: gemeinsame Alterung aller Bleche und Waende"""
    n=k.n(3.,4)
    if k.wand and laeufer: l=stufe(k.lauf()[...,0],.56,.80)*laeufer; I=misch(I,I*.58+A_((22,17,9)),l)
    if staub:
        d=staub*(np.clip(1.15-(k.b-k.pos[...,2].min())/3.2,0,1)*.9 if k.wand else .55*stufe(n[...,0],.38,.72)); I=misch(I,A_((164,146,112))*(.7+.6*n),np.clip(d,0,.8))
    if kanten: m=(k.e<.17+.12*n[...,0])&(k.n(.8,3)[...,0]>1-kanten); I=np.where(m[...,None],I*.55+A_((86,84,74)),I)
    return I*(1-.30*np.exp(-k.e/.07))[...,None]
def fugen(k,I,g,h,ver=.5,b=.085,ton=.06,licht=.12):
    """Plattenraster in Weltlage: Fuge dunkel, Kante darunter hell"""
    j=np.floor(k.b/h); a=k.a+(j%2)*g*ver; i=np.floor(a/g); I=I*(1-ton+2*ton*zell(i,j))[...,None]; p,q=(a/g-i)*g,(k.b/h-j)*h; t=np.minimum(p,q); m=t<b; I=np.where(m[...,None],I*.52,I); return np.where(((t>=b)&(t<2.2*b))[...,None],I*(1+licht),I),p,q,g,h
@mat
def _beton(k):       # Sichtbeton: Schaltafeln, Spannloecher, Wasserfahnen
    I=k.farbe('beton')*(.84+.30*k.n(5,5))*(.95+.10*k.n(.35,2)); g,h=k.s.k.get('tafel',(5.2,3.4))
    if k.s.k.get('glatt_'): return altern(k,I,.45,.25,.22)
    I,p,q,g,h=fugen(k,I,g,h,.0 if k.wand else .5)
    if k.wand:
        for x in(.22,.78):
            r=np.hypot(p-g*x,q-h*.5); I=np.where((r<.17)[...,None],I*.42,I); I=np.where(((r>=.17)&(r<.27))[...,None],I*1.09,I)
    m=stufe(k.n(6,5)[...,0],.60,.72)*.20; I=misch(I,(118,112,98),m); return altern(k,I,.40,.36,.30)
@mat
def _betond(k): k.s.k={'farbe':'betond',**k.s.k}; return _beton(k)
@mat
def _stahl(k):       # dick geschweisste Panzerplatten: Naehte als Raupe, Bolzen, Abrieb
    I=k.farbe('gruen')*(.88+.22*k.n(6,4))*(.95+.10*k.n(.5,2)); g,h=k.s.k.get('platte',(6.2,4.4))
    if min(k.L0,k.L1)>1.6:
        j=np.floor(k.b/h); a=k.a+(j%2)*g*.4; i=np.floor(a/g); I*=(.92+.16*zell(i,j))[...,None]; p,q=(a/g-i)*g,(k.b/h-j)*h; t=np.minimum(p,q); l=np.where(p<q,k.b,k.a); I=np.where((t<.22)[...,None],I*(.66+.40*np.exp(-((t-.11)/.055)**2)*(1+.35*np.sin(l*17)))[...,None],I); I=np.where(((t>.22)&(t<.33))[...,None],I*1.13,I)
        if k.s.k.get('bolzen',1):
            x=np.minimum(p,g-p)-.55; y=((q/.95)%1-.5)*.95; r=np.hypot(x,y); I=np.where((r<.15)[...,None],I*1.32,I); I=np.where(((r>=.15)&(r<.23))[...,None],I*.62,I)
    c=stufe(k.n(1.6,4)[...,0],.70,.80)*.45; I=misch(I,(158,152,128),c*(k.n(4,2)[...,0]>.5)); return altern(k,I,.62,.34,.32)
@mat
def _glattstahl(k): I=k.farbe('gruen')*(.90+.18*k.n(3,3)); return altern(k,I,.6,.25,.2)
@mat
def _well(k):        # Trapezblech; k quer=1 dreht die Rippen
    r=k.s.k.get('rippe',1.05); t=((k.b if k.s.k.get('quer') else k.a)/r)%1; I=k.farbe('blech')*(.90+.18*k.n(6,4)); I*=(1.10-.34*stufe(t,.42,.55)*(1-stufe(t,.86,.98))-.30*np.exp(-((t-.50)/.05)**2)+.16*np.exp(-((t-.97)/.05)**2))[...,None]; q=((k.a if k.s.k.get('quer') else k.b)/7.)%1; I=np.where((q<.018)[...,None],I*.6,I); m=(np.abs(q-.03)<.014)&(np.abs(t-.2)<.12); I=np.where(m[...,None],I*.55,I); return altern(k,I,.35,.34,.26)
@mat
def _container(k):
    t=(k.a/.92)%1 if k.wand else (k.a/.92)%1; I=k.farbe('gruen')*(.88+.22*k.n(4,4)); I*=(1.08-.36*stufe(t,.45,.56)*(1-stufe(t,.84,.95))-.22*np.exp(-((t-.50)/.05)**2))[...,None]; I=misch(I,(120,78,48),stufe(k.n(1.4,4)[...,0],.72,.80)*.55); return altern(k,I,.55,.40,.25)
@mat
def _tuerblatt(k):   # Containertuer: Verriegelungsstangen
    I=k.farbe('gruen')*(.88+.2*k.n(3,3)); I[np.abs(k.u-.5)<.02]*=.4
    for x in(.14,.38,.62,.86): d=np.abs(k.u-x)*k.L0; I=np.where((d<.13)[...,None],k.f('zink')*.95,I); I=np.where(((d>=.13)&(d<.22))[...,None],I*.55,I); I=np.where(((np.abs(k.v-.42)<.03)&(d<.5))[...,None],k.f('zink')*.8,I)
    return altern(k,I,.6,.35,.25)
@mat
def _glas(k):        # Glas mit Stahlsprossen: k n=(Spalten,Reihen), rahmen=Breite
    I=k.f((44,66,74))*(.8+.4*k.n(3,3)); s=((k.xx*.8+k.yy)/k.s.k.get('spiegel',9.)+.15)%1; I+=(np.exp(-((s-.4)/.12)**2)*46+np.exp(-((s-.72)/.04)**2)*30)[...,None]*A_((.8,1.,1.05),F4); I*=(1.15-.35*k.v if not k.s.dreh else .85+.3*k.v)[...,None]; n,m=k.s.k.get('n',(1,1)); a=(k.u*n)%1; b=(k.v*m)%1; r=np.minimum(np.minimum(a,1-a)*k.L0/n,np.minimum(b,1-b)*k.L1/m); z=zell(np.floor(k.u*n),np.floor(k.v*m)); I*=(.82+.36*z)[...,None]; q=k.s.k.get('rahmen',.16); I=np.where((r<q)[...,None],k.f(k.s.k.get('farbe','dunkel'))*(.8+.3*k.n(1,2)),I); return np.where(((r>=q)&(r<q*1.7))[...,None],I*.55,I)
@mat
def _schlitz(k):     # Panzerglas hinter dem Sehschlitz
    a=(k.a/2.6)%1; I=k.f((36,50,54))*(.7+.5*k.n(2,3)); I+=(np.exp(-((k.v-.62)/.12)**2)*34)[...,None]; I=np.where((np.minimum(a,1-a)<.09)[...,None],k.f((58,60,50)),I); return I*(.65+.4*(k.v if not k.s.dreh else k.v))[...,None]
@mat
def _lamelle(k):     # Lueftungsgitter
    t=(k.b/k.s.k.get('teil',.72))%1; I=k.farbe('grau')*(.42+.78*stufe(t,.15,.8))[...,None]*(.9+.2*k.n(2,3)); I=np.where((k.e<.26)[...,None],k.farbe('grau')*.9,I); return altern(k,I,.4,.3,.25)
@mat
def _filter(k):      # Ansaugfilter: Taschen im Raster
    g=k.s.k.get('tasche',2.1); p,q=(k.xx/g)%1,(k.yy/g)%1; r=np.minimum(np.minimum(p,1-p),np.minimum(q,1-q)); I=k.f((92,96,92))*(.35+1.1*stufe(r,.05,.5))[...,None]; I*=(.84+.3*np.sin(k.yy*2*math.pi/.42))[...,None]; I=np.where((r<.09)[...,None],k.f('zink')*.82,I); return altern(k,I,.3,.4,.3)
@mat
def _rohr(k):        # lackiertes Rohr mit Schellen; Achse = xx
    I=k.farbe('zink')*(.88+.2*k.n(2,3)); L=k.s.k.get('schelle',5.); q=(k.xx+L*.3)%L; I=np.where((q<.42)[...,None],I*.74,I); I=np.where((np.abs(q-.21)<.05)[...,None],I*1.5,I); b=k.s.k.get('band')
    if b: q=(k.xx/11.+.4)%1; I=np.where((q<.10)[...,None],k.f(b)*(.8+.3*k.n(1,2)),I)
    l=stufe(k.n(.5,3,2.)[...,0],.62,.82)*.35; return misch(I,(96,78,56),l)
@mat
def _metall(k): I=k.farbe('zink')*(.86+.24*k.n(1.2,3)); return I*(1-.28*np.exp(-k.e/.06))[...,None]
@mat
def _kabel(k): return k.f((46,44,42))*(.8+.4*k.n(1,2))
@mat
def _schwarz(k): return k.f((20,20,21))*(.8+.4*k.n(2,2))
@mat
def _tief(k): return k.f(k.s.k.get('farbe',(48,48,45)))*(.7+.5*k.n(2.5,4))
@mat
def _gummi(k): t=(k.yy/.7)%1; I=k.f((52,50,47))*(.75+.4*k.n(1,3)); I=np.where(((t<.4)&(np.abs(k.u-.5)<.45))[...,None],I*.55,I); return misch(I,(140,122,92),stufe(k.n(2,3)[...,0],.5,.8)*.5)
@mat
def _felge(k): I=k.f('gruen')*(.8+.3*k.n(1,2)); r=np.hypot(k.u-.5,k.v-.5)*2; I=np.where((r>.62)[...,None],k.f((50,48,46))*(.8+.3*k.n(1,2)),I); I=np.where((np.abs(r-.60)<.05)[...,None],I*.5,I); a=np.arctan2(k.v-.5,k.u-.5)*6/2/math.pi%1; I=np.where(((np.abs(r-.36)<.07)&(np.abs(a-.5)<.2))[...,None],I*.45,I); return np.where((r<.16)[...,None],I*1.3,I)
@mat
def _warn(k): t=((k.a+k.b)/k.s.k.get('breit',1.7))%1; I=np.where((t<.5)[...,None],k.f((202,160,48)),k.f((44,42,40)))*(.8+.3*k.n(2,3)); I=misch(I,(126,118,98),stufe(k.n(1,4)[...,0],.60,.70)*.7); return I
@mat
def _bronze(k): I=k.f('bronze')*(.84+.28*k.n(2,3)); I*=(1+.16*np.exp(-((k.v-.65)/.12)**2))[...,None]; return I*(1-.35*np.exp(-k.e/.08))[...,None]
@mat
def _gitter(k):      # Gitterrost
    p,q=(k.a/.62)%1,(k.b/.62)%1; m=(p<.30)|(q<.30); I=np.where(m[...,None],k.farbe('zink')*.92,k.f((50,50,46))); I=np.where((k.e<.22)[...,None],k.farbe('zink')*.85,I); return I*(.85+.25*k.n(2,3))
@mat
def _riffel(k):      # Riffelblech, waagrechte Laufflaechen
    p,q=(k.a+k.b)/.62,(k.a-k.b)/.62; m=((p%1<.30)&(q%2<1))|((q%1<.30)&(p%2>1)); I=k.farbe('gruen')*(.88+.2*k.n(3,3)); I=np.where(m[...,None],I*1.16,I*.94); return altern(k,I,.6,0,.35)
@mat
def _dach(k):        # Dachbahn mit Kies und Bahnenfugen
    I=k.farbe((132,130,120))*(.80+.34*k.n(4,5))*(.88+.24*k.n(.25,2)); q=(k.a/6.)%1; I=np.where((q<.022)[...,None],I*.62,I); I=misch(I,(104,100,90),stufe(k.n(7,4)[...,0],.56,.70)*.42); return altern(k,I,0,0,.35)
@mat
def _netz(k):        # Tarnnetz: Lappen in vier Toenen
    I=k.f((104,106,70)); 
    for c,z,t in(((78,86,54),2.2,.52),((146,132,92),1.8,.56),((60,64,44),1.3,.60)): I=np.where((k.n(z,3)>t),k.f(c),I)
    p,q=(k.xx+k.yy)/.55%1,(k.xx-k.yy)/.55%1; I=np.where(((p<.16)|(q<.16))[...,None],I*.70,I); I=np.where((k.n(.7,2)<.30),I*.42,I); return I*(.78+.44*k.n(.5,2))
@mat
def _zelt(k): I=k.farbe((132,126,92))*(.84+.3*k.n(3,4)); I*=(1+.10*np.sin(k.a*1.7+3*k.n(5,2)[...,0]))[...,None]; I=np.where((((k.a/5.)%1)<.03)[...,None],I*.6,I); return altern(k,I,0,.3,.35)
@mat
def _holz(k):
    g=k.s.k.get('brett',1.05); l=k.L0>=k.L1; q=(k.yy if l else k.xx)/g; i=np.floor(q); I=k.farbe('holz')*(.76+.38*zell(i,3.))[...,None]*(.80+.4*(k.n(.35,3,4.) if l else k.n(4.,3,.35))); I=np.where(((q-i)<.09)[...,None],I*.4,I); return altern(k,I,.2,0,.2)
@mat
def _kistenholz(k):
    I=_holz(k); r=.42; I=np.where((k.e<r)[...,None],k.f('holz')*(.85+.3*k.n(1,3))*.92,I); I=np.where(((k.e>=r)&(k.e<r+.13))[...,None],I*.5,I); d=np.abs(k.u-k.v)*min(k.L0,k.L1)*.7; m=(d<.24)&(k.e>=r); I=np.where(m[...,None],k.f('holz')*.98,I); return I
@mat
def _munkiste(k): I=k.farbe('oliv')*(.86+.24*k.n(1.5,3)); I=np.where((np.abs(k.v-.62)<.035)[...,None],I*.5,I); I=np.where((np.abs(k.u-.5)<.06)[...,None]&(np.abs(k.v-.62)<.13)[...,None],k.f('zink')*.8,I); return altern(k,I,.6,.2,.3)
@mat
def _tor(k):         # Rolltor aus Panzerlamellen
    q=(k.b/1.5)%1; I=k.farbe('hell')*(.86+.2*k.n(3,3))*(.74+.38*stufe(q,.04,.34))[...,None]; I=np.where((q<.07)[...,None],I*.5,I); I=np.where((k.v<.10)[...,None],_warn(k),I); return altern(k,I,.4,.4,.3)
@mat
def _tuer(k): I=k.farbe('dunkel')*(.9+.2*k.n(2,3)); m=(np.abs(k.u-.5)<.20)&(np.abs(k.v-.74)<.10); I=np.where(m[...,None],k.f((54,76,82)),I); I=np.where((k.e<.26)[...,None],I*1.35,I); I=np.where((np.hypot((k.u-.84)*k.L0,(k.v-.46)*k.L1)<.22)[...,None],k.f('zink'),I); return altern(k,I,.5,.2,.3)
@mat
def _fenster(k):     # Fensterband: n Felder, Laibung aus Beton
    n=k.s.k.get('n',max(1,round(k.L0/3.4))); a=(k.u*n)%1; r=np.minimum(np.minimum(a,1-a)*k.L0/n,np.minimum(k.yy,k.L1-k.yy)); I=k.f((48,68,76))*(.72+.55*zell(np.floor(k.u*n),1.))[...,None]; I+=(np.exp(-(((a*.7+k.v)-.95)/.12)**2)*48)[...,None]; I=np.where((np.abs(a-.5)*k.L0/n<.09)[...,None],k.f('dunkel'),I); I=np.where((r<.30)[...,None],k.f('dunkel')*.95,I); return np.where((r<.12)[...,None],I*.55,I)
@mat
def _porz(k): q=(k.xx/.8)%1; return k.f((150,92,66))*(.55+.75*np.sin(q*math.pi))[...,None]*(.9+.2*k.n(1,2))
@mat
def _rippen(k):      # Kuehlrippen des Transformators
    t=((k.a)/.62)%1; I=k.farbe('grau')*(.34+.92*np.sin(t*math.pi)**.7)[...,None]*(.9+.2*k.n(2,3)); return altern(k,I,.3,.4,.2)
@mat
def _lampe(k): return k.f(k.s.k.get('farbe',(236,226,196)))*(.92+.1*k.n(.6,2))
@mat
def _schirm(k): I=k.f((40,70,66))*(.8+.4*k.n(1,2)); return I
@mat
def _schutt(k):
    q=k.n(1.3,4)[...,0]; r=k.n(.55,3)[...,0]; I=k.f((148,142,128))*(.62+.7*k.n(.8,3)); I=np.where((q>.56)[...,None],k.f((112,106,94))*(.7+.5*k.n(.5,2)),I); I=np.where((r>.62)[...,None],I*.45,I); I=np.where((r<.30)[...,None],I*1.25,I); return I
@mat
def _bruch(k): I=k.f((150,142,124))*(.60+.7*k.n(.7,4)); return np.where((k.n(.4,2)>.62),I*.6,I)
@mat
def _ziel(k): r=np.hypot((k.u-.5)*k.L0,(k.v-.55)*k.L1)/(k.L0/2); I=np.where(((r*3.2)%1<.5)[...,None],k.f((206,200,184)),k.f((46,46,44))); I=np.where((r>.95)[...,None],k.f((190,184,166)),I); return I*(.8+.3*k.n(1,3))
@mat
def _sandsack(k):
    h=1.0; b=2.0; j=np.floor(k.b/h); a=k.a+(j%2)*b/2; i=np.floor(a/b); p,q=np.abs((a/b-i)-.5)*2,np.abs((k.b/h-j)-.5)*2; return k.f((172,154,116))*(1.10-.62*np.maximum(p**5,q**3))[...,None]*(.86+.26*zell(i,j))[...,None]*(.84+.3*k.n(.6,3))
@mat
def _team(k):        # Spielerfarbe: Graustufen, das Spiel faerbt
    I=k.f((222,222,222))*(.86+.18*k.n(3,4)); g=k.s.k.get('platte',(6.,5.)); 
    if min(k.L0,k.L1)>2.4: I,*_=fugen(k,I,*g,.5,.07,.03,.05)
    m=stufe(k.n(1.1,4)[...,0],.68,.76)*.35*(k.n(5,2)[...,0]>.46); I=misch(I,(146,146,146),m); return I*(1-.35*np.exp(-k.e/.10))[...,None]
@mat
def _fahne(k): I=k.f((226,226,226))*(.84+.24*np.sin(k.xx*1.5+.8*k.yy*.3)[...,None]**2)*(.95+.1*k.n(1,2)); return zeichen(k,I,.5,.5,.36*k.L1,(255,255,255),.0) if k.s.k.get('zeichen') else I
def sechszeichen(X,Y):
    """eigenes Zeichen: sechs getrennte Keile um eine leere Mitte (kein echtes Hoheitszeichen); X,Y in -1..1"""
    a=np.arctan2(Y,X); q=(a/(math.pi/3))%1; r=np.hypot(X,Y)*np.cos((q-.5)*math.pi/3)/.866; g=np.minimum(q,1-q)*math.pi/3*np.hypot(X,Y); return (r<1)&(r>.42)&(g>.055)
def zeichen(k,I,u,v,r,f,m0=.9): m=sechszeichen((k.u-u)*k.L0/r,(k.v-v)*k.L1/r); m=m&(k.n(.6,3)[...,0]<.72); return np.where(m[...,None],A_(f,F4)*(.82+.2*k.n(1,2)),I)
@mat
def _tafel(k): I=k.farbe('gruen')*(.9+.2*k.n(3,3)); I=zeichen(k,I,.5,.5,min(k.L0,k.L1)*.42,FARBE['bronze']); return I*(1-.4*np.exp(-k.e/.14))[...,None]
# ---------------------------------------------------------------- Boden; Markierungen in Weltlage als k marken=[...]
def boden(f): BODEN.add(f.__name__[1:]); return mat(f)
def marken(k,I):
    x,y=k.pos[...,0],k.pos[...,1]; ab=k.n(.9,4)[...,0]; ab2=k.n(5,3)[...,0]
    def leg_(I,m,f,st=.85): q=np.clip(m,0,1)*st*np.clip((.74-ab)*6,0,1)*np.clip(1.5-ab2*1.1,.35,1); return misch(I,FARBE.get(f,f) if isinstance(f,str) else f,q)
    w_=.6/k.D; kante=lambda d:np.clip(-d/w_/2+.5,0,1)
    for art,*z in k.s.k.get('marken',()):
        if art=='linie':
            x0,y0,x1,y1,b,f,*r=z; L=math.hypot(x1-x0,y1-y0); a=((x-x0)*(x1-x0)+(y-y0)*(y1-y0))/L; q=np.abs((y-y0)*(x1-x0)-(x-x0)*(y1-y0))/L; d=np.maximum(q-b/2,np.maximum(-a,a-L)); m=kante(d)
            if r: m=m*((a%(r[0]*2))<r[0])
            I=leg_(I,m,f)
        elif art=='kreis': x0,y0,r,b,f=z; I=leg_(I,kante(np.abs(np.hypot(x-x0,y-y0)-r)-b/2),f)
        elif art=='sechseck': x0,y0,r,b,f,*a0=z; I=leg_(I,kante(np.abs(sechs(x-x0,y-y0,a0[0] if a0 else 30)-r*.866)-b/2),f)
        elif art=='feld': x0,y0,x1,y1,f,*st=z; I=leg_(I,kante(np.maximum(np.maximum(x0-x,x-x1),np.maximum(y0-y,y-y1))),f,st[0] if st else .8)
        elif art=='zeichen': x0,y0,r,f=z; I=leg_(I,sechszeichen((x-x0)/r,(y-y0)/r)*1.,f)
        elif art=='schraeg': x0,y0,x1,y1,b,f=z; I=leg_(I,kante(np.maximum(np.maximum(x0-x,x-x1),np.maximum(y0-y,y-y1)))*(((x+y)/b%1)<.5),f)
        elif art=='pfeil': x0,y0,l,b,f,*a=z; a=math.radians(a[0] if a else 0); p=(x-x0)*math.cos(a)+(y-y0)*math.sin(a); q=np.abs(-(x-x0)*math.sin(a)+(y-y0)*math.cos(a)); m=((p>0)&(p<l*.6)&(q<b*.22))|((p>=l*.6)&(p<l)&(q<(l-p)/(l*.4)*b*.5)); I=leg_(I,m*1.,f)
        elif art=='h': x0,y0,g,f,*a=z; a=math.radians(a[0] if a else 0); p=np.abs((x-x0)*math.cos(a)+(y-y0)*math.sin(a)); q=np.abs(-(x-x0)*math.sin(a)+(y-y0)*math.cos(a)); m=((np.abs(q-g*.36)<g*.10)&(p<g*.5))|((p<g*.10)&(q<g*.36)); I=leg_(I,m*1.,f,.95)
        elif art=='spur':       # Reifenspur entlang eines Linienzugs, zwei Raeder
            P,b,st=z; D_=np.full(x.shape,1e9,F4); S_=np.zeros(x.shape,F4); A0=np.zeros(x.shape,F4); g=0.
            for (x0,y0),(x1,y1) in zip(P,P[1:]):
                L=math.hypot(x1-x0,y1-y0); t=np.clip(((x-x0)*(x1-x0)+(y-y0)*(y1-y0))/L/L,0,1); d=np.hypot(x-x0-t*(x1-x0),y-y0-t*(y1-y0)); n=d<D_; D_=np.where(n,d,D_); A0=np.where(n,g+t*L,A0); g+=L
            m=np.exp(-((D_-b/2)/.75)**4)*(.55+.45*(np.sin(A0*5.2)>-.1))*np.clip(1.5-1.5*ab2,.2,1)*stufe(A0,0,5)*(1-stufe(A0,g-5,g)); I=misch(I,I*.52,m*st)
        elif art=='fleck': x0,y0,r,st=z; I=misch(I,(46,42,38),np.clip(1.25-np.hypot(x-x0,y-y0)/r-.6*ab2,0,1)*st)
    return I
def sechs(X,Y,a0=30):
    """Abstand von der Mitte im Mass eines Sechsecks (Apothem)"""
    a=np.radians(a0-30+60*np.arange(3)); return np.maximum.reduce([np.abs(X*math.cos(q)+Y*math.sin(q)) for q in a])
def bodenrand(k,I): n=k.n(7,5)[...,0]; o=stufe(k.n(4,4)[...,0],.66,.80)*.35; I=misch(I,(62,56,48),o); s=stufe(n,.50,.74)*.42; return misch(I,A_((168,148,112))*(.8+.35*k.n(.4,2)),s)
@boden
def _hexbeton(k):    # grosse Sechseckplatten aus Beton
    R=k.s.k.get('r',5.2); x,y=k.pos[...,0]-k.s.k.get('mx',0),k.pos[...,1]; h=R*math.sqrt(3); X=np.stack([x%(1.5*R*2),y%h],2); 
    def zelle(ox,oy): i=np.round((x-ox)/(3*R)); j=np.round((y-oy)/h); return x-ox-i*3*R,y-oy-j*h,i*2+(ox>0),j*2+(oy>0)
    a,b=zelle(0,0),zelle(1.5*R,h/2); m=np.hypot(a[0],a[1])<np.hypot(b[0],b[1]); p,q,i,j=(np.where(m,s,t) for s,t in zip(a,b)); d=h/2-sechs(p,q,0+60); I=k.farbe((158,153,140))*(.80+.36*k.n(5,5))*(.93+.14*k.n(.3,2)); I*=(.90+.20*zell(i,j))[...,None]; I=np.where((d<.13)[...,None],I*.48,I); I=np.where(((d>=.13)&(d<.30))[...,None],I*1.10,I); return marken(k,bodenrand(k,I))
@boden
def _asphalt(k):
    I=k.farbe((92,91,88))*(.80+.36*k.n(6,5))*(.86+.28*k.n(.22,2)); rng=k.rng; x,y=k.pos[...,0],k.pos[...,1]
    for _ in range(int(k.L0*k.L1/260)):
        a,b=rng.uniform(3,9),rng.uniform(2,6); p,q=rng.uniform(x.min(),x.max()),rng.uniform(y.min(),y.max()); d=np.maximum(np.abs(x-p)-a/2,np.abs(y-q)-b/2); I=np.where((d<0)[...,None],I*rng.uniform(.78,1.14),I); I=np.where((np.abs(d)<.09)[...,None],I*.6,I)
    r=np.abs(k.n(9,4)[...,0]-.5)<.0035; I=np.where(r[...,None],I*.5,I); return marken(k,bodenrand(k,I))
@boden
def _estrich(k): I=k.farbe((164,160,148))*(.82+.32*k.n(6,5))*(.94+.12*k.n(.3,2)); I,*_=fugen(k,I,*k.s.k.get('platte',(9.,9.)),.0,.13,.05,.08); return marken(k,bodenrand(k,I))
@boden
def _kies(k): g=k.n(.35,2); I=k.farbe((150,138,112))*(.74+.4*k.n(6,5))*(.55+.9*g); return marken(k,I)
@boden
def _erdwall(k): I=k.f((132,118,84))*(.70+.55*k.n(4,5))*(.8+.4*k.n(.4,2)); g=stufe(k.n(3,5)[...,0],.47,.60)*.75; I=misch(I,A_((96,104,60))*(.7+.6*k.n(.5,3)),g); return marken(k,I)
# ---------------------------------------------------------------- Kontaktschatten aus einem Hoehenbild
class Hoehe:
    def __init__(h,S,r=.5):
        al=np.concatenate([s.P.reshape(-1,3) for s in S]); h.o=al[:,:2].min(0)-12; h.r=r; h.n=((al[:,:2].max(0)+12-h.o)/r).astype(int)+2; h.Z=np.zeros(h.n[0]*h.n[1],F4)
        for s in S:
            if min(s.gr)<1.5 or s.k.get('keinschatten'): continue
            Q=s.karte(max(2,int(s.gr[1]/r*1.6)+1),max(2,int(s.gr[0]/r*1.6)+1))[0].reshape(-1,3)
            if s.uvart=='eben' and s.P.shape[0]==2 and s.P.shape[1]>2: U=s.P[1,:-1]; m=innen(Q,U); Q=Q[m]
            i=((Q[:,:2]-h.o)/r).astype(int); np.maximum.at(h.Z,i[:,0]*h.n[1]+i[:,1],Q[:,2])
    def __call__(h,x,y): i=np.clip(((x-h.o[0])/h.r).astype(int),0,h.n[0]-1); j=np.clip(((y-h.o[1])/h.r).astype(int),0,h.n[1]-1); return h.Z[i*h.n[1]+j]
    def ao(h,pos,nor):
        x,y,z=(pos[...,i]+nor[...,i]*.7 for i in range(3)); s=np.zeros(x.shape,F4); g=np.zeros_like(s)
        for a in range(8):
            dx,dy=math.cos(a*math.pi/4+.3),math.sin(a*math.pi/4+.3); q=np.clip(nor[...,0]*dx+nor[...,1]*dy+nor[...,2]*.8+.25,0,1); m=np.zeros_like(s)
            for t in(1.2,3.,7.5): m=np.maximum(m,np.clip((h(x+dx*t,y+dy*t)-z)/t,0,2.2)/2.2)
            s+=q*np.sqrt(m); g+=q
        return (np.clip(1-.56*s/np.maximum(g,1e-3),.46,1)*np.where(h(x,y)>z+2.2,.84,1.)).astype(F4)
def innen(Q,U):
    """Punkte im ebenen Vieleck? Projektion auf die zwei staerksten Achsen"""
    n=np.abs(np.cross(U[1]-U[0],U[2]-U[0])); i,j=[a for a in range(3) if a!=int(n.argmax())]; x,y=Q[:,i],Q[:,j]; m=np.zeros(len(Q),bool)
    for a,b in zip(U,np.roll(U,-1,0)):
        d=b[j]-a[j]
        if abs(d)>1e-9: m^=((a[j]>y)!=(b[j]>y))&(x<(b[i]-a[i])*(y-a[j])/d+a[i])
    return m
# ---------------------------------------------------------------- Texturblatt
def schluessel(s):
    if s.k.get('eigen') or s.gr[0]*s.gr[1]>46: return None
    n=s.N; a,b=n.shape[:2]; r=lambda g:round(math.log(max(g,.15))/math.log(1.35)); return (s.stil,repr(sorted((q,v) for q,v in s.k.items())),r(s.gr[0]),r(s.gr[1]),a,b if b>2 else 2,tuple(int(round(float(n[i,j,2])*1.4)) for i,j in((0,0),(0,b//2),(a-1,b//4),(a-1,3*b//4))),s.dreh,s.uvart,round(s.dichte,2),repr(np.round(s.UV,1).tolist()) if s.uvart=='eben' else '')
def packen(gr,G,r):
    o=sorted(range(len(gr)),key=lambda i:-gr[i][1]); x=y=z=0; P=[None]*len(gr)
    for i in o:
        b,h=gr[i][0]+2*r,gr[i][1]+2*r
        if b>G: return None
        if x+b>G: x=0; y+=z; z=0
        if y+h>G: return None
        P[i]=(x+r,y+r); x+=b; z=max(z,h)
    return P
class Atlas:
    def __init__(q,S,G,rand=2,spiel=3,deckel=60.):
        q.G=G; q.r=rand; q.S=S; Gr={}; z={}; q.L=[]; q.zahl=[]
        for s in S:
            k=schluessel(s); k=('x',len(q.L)) if k is None else k+(z.get(k,0)%spiel,)
            if k[0]!='x': z[k[:-1]]=z.get(k[:-1],0)+1
            if k not in Gr: Gr[k]=len(q.L); q.L.append(s); q.zahl.append(0)
            s.nr=Gr[k]; q.zahl[s.nr]+=1
        lo,hi=1.5,deckel; m=lambda D:[(max(4,int(s.gr[0]*D*s.dichte)),max(4,int(s.gr[1]*D*s.dichte))) for s in q.L]
        def p(D): a=m(D); P=packen([(max(b),min(b)) for b in a],G,rand); return P and (a,P)
        for _ in range(16): D=(lo+hi)/2; lo,hi=(D,hi) if p(D) else (lo,D)
        q.D=lo; q.m,q.P=p(lo)
        for s in S: b,h=q.m[s.nr]; T=np.clip(s.UV*(b,h),.5,(b-.5,h-.5)); T=T[...,::-1] if h>b else T; s.T=(T+q.P[s.nr])/G
    def malen(q,seed,hoehe=None):
        """malt das heile Blatt und merkt sich Ort, Richtung und Art je Bildpunkt"""
        G,r=q.G,q.r; q.I=np.zeros((G,G,3),F4); q.pos=np.zeros((G,G,3),F4); q.nz=np.zeros((G,G),F4); q.ao=np.ones((G,G),F4); q.art=np.zeros((G,G),np.uint8)
        for i,(s,(b,h),(x,y)) in enumerate(zip(q.L,q.m,q.P)):
            D=q.D*s.dichte; pos,nor=s.karte(h,b); k=K(s,h,b,D,np.random.default_rng(seed*1000+i),pos,nor); I=np.clip(MAT[s.stil](k),0,255); ao=np.ones((h,b),F4)
            if hoehe is not None and q.zahl[i]==1 and s.knochen=='CHASSIS':
                f=3 if min(b,h)>12 else 1; a=hoehe.ao(pos[::f,::f],nor[::f,::f]); yy=np.minimum(np.arange(h)/f,a.shape[0]-1); xx=np.minimum(np.arange(b)/f,a.shape[1]-1); i0,j0=yy.astype(int),xx.astype(int); i1,j1=np.minimum(i0+1,a.shape[0]-1),np.minimum(j0+1,a.shape[1]-1); fy=(yy-i0)[:,None].astype(F4); fx=(xx-j0)[None].astype(F4); ao=(a[i0][:,j0]*(1-fx)+a[i0][:,j1]*fx)*(1-fy)+(a[i1][:,j0]*(1-fx)+a[i1][:,j1]*fx)*fy
            nz=nor[...,2]; art=np.full((h,b),1 if s.stil in BODEN else 2 if s.stil in OHNE else 3 if s.stil in('glas','schlitz','fenster') else 4 if s.stil in('team','fahne') else 0,np.uint8)
            for Z,W_ in((q.I,I),(q.pos,pos),(q.nz,nz),(q.ao,ao),(q.art,art)):
                W_=np.pad(W_,((r,r),(r,r))+((0,0),)*(W_.ndim-2),mode='edge'); W_=W_.swapaxes(0,1) if h>b else W_; Z[y-r:y-r+W_.shape[0],x-r:x-r+W_.shape[1]]=W_
        return q
    def blatt(q,schaden=0.,schnee=False,seed=1,raeum=None):
        """raeum(x,y,z): (geraeumt 0..1, Raeumrichtung laengs y 0/1) fuer Bodenflaechen; dort bleiben nur duenne Schneereste und Raeumspuren"""
        I=q.I.copy(); nz=q.nz; P=q.pos; a=q.art; fest=a!=2; bo=a==1
        if schaden:
            n=rau3(P,11,3,seed)*.55+rau3(P,2.6,3,seed+5)*.45; t=np.where(bo,.56,.53)-.07*(schaden-.8); m=stufe(n,t,t+.13)*np.where(a==4,.40,np.where(bo,.62,.80))*fest; r=np.exp(-((n-t)/.018)**2)*.30*fest*(~bo); I=misch(I,(122,92,64),r); I=misch(I,(30,28,26),m*min(1,schaden+.1))
            ab=stufe(rau3(P,5,4,seed+9),.62,.66)*(a==0)*(1-m)*.55*schaden; I=misch(I,I*.72+A_((26,24,20)),ab)
            I=I*(1-.10*schaden); rng=np.random.default_rng(seed); G=q.G; D=q.D; yy,xx=np.mgrid[-1:1:33j,-1:1:33j]
            for _ in range(int(G*G/(D*D)*.05*schaden)):        # Einschuesse
                R=max(2,int(D*rng.uniform(.25,.75))); y,x=rng.integers(R,G-R,2)
                if a[y,x] in(0,3,4): g=np.linspace(0,32,2*R).astype(int); d=np.hypot(yy,xx)[g][:,g]; J=I[y-R:y+R,x-R:x+R]; J*=(1-.85*np.clip(1.4-d*3,0,1))[...,None]; J+=(34*np.exp(-((d-.55)/.12)**2))[...,None]
        if schnee:
            n=rau3(P,6,4,seed+3); m=stufe(nz,.30,.75)*np.where(bo,stufe(n,.30,.52),stufe(n,.22,.40))*np.where(a==4,.55,.93)*fest; m=np.maximum(m,.5*stufe(n,.6,.75)*(np.abs(nz)<.3)*(a==0))
            if raeum:
                c,qu=raeum(P[...,0],P[...,1],P[...,2]); c=c*bo; X=np.where(qu[...,None]>.5,P*A_((1.,.07,1.),F4),P*A_((.07,1.,1.),F4)); s=rau3(X,.55,2,seed+11); g=rau3(P,8,3,seed+12); rest=.10*stufe(g,.40,.62)+.27*stufe(s,.60,.74)*stufe(g,.38,.60)+.42*stufe(rau3(P,2.2,3,seed+13),.69,.77); I=I*(1-.05*c*(.5+g))[...,None]; m=m*(1-c)+np.minimum(rest,.62)*c
            f=A_((206,213,224),F4)*(.90+.12*rau3(P,1.2,2,seed)[...,None]); m=m*(1-.35*bool(schaden)); I=I*(1-m[...,None])+f*m[...,None]
        I=I*np.where(fest,q.ao*(.88+.12*np.clip(nz,-.6,1)),1)[...,None]; return np.clip(I*1.12,0,255).astype(np.uint8)
# ---------------------------------------------------------------- Netz
def netz(S):
    V,N,T,F=[],[],[],[]; o=0
    for s in S:
        a,b=s.P.shape[:2]; i,j=np.meshgrid(np.arange(a-1),np.arange(b-1),indexing='ij'); q=(i*b+j).ravel(); f=np.concatenate([np.stack([q,q+b,q+b+1],1),np.stack([q,q+b+1,q+1],1)]); f=f[:,[0,2,1]] if s.dreh else f; P=s.P.reshape(-1,3); U=s.T.reshape(-1,2)
        if s.k.get('loch') is not None: f=f[~np.tile(s.k['loch'].ravel(),2)]
        n=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]); l=np.linalg.norm(n,axis=1); g=l>1e-6; f=f[g]
        if not len(f): continue
        if s.glatt: k,f=np.unique(f,return_inverse=True); f=f.reshape(-1,3); V.append(P[k]); N.append(s.N.reshape(-1,3)[k]); T.append(U[k]); F.append(f+o); o+=len(k)
        else: V.append(P[f].reshape(-1,3)); N.append(np.repeat(n[g]/l[g][:,None],3,0)); T.append(U[f].reshape(-1,2)); F.append(np.arange(3*len(f)).reshape(-1,3)+o); o+=3*len(f)
    return np.concatenate(V),np.concatenate(N),np.concatenate(T),np.concatenate(F)
# ---------------------------------------------------------------- Vorschau mit Sonnenschatten
def _frag(p,B,H):
    """Bildpunkte aller Dreiecke: (Zeile*B+Spalte, Dreieck, b, c)"""
    d=(p[:,1,0]-p[:,0,0])*(p[:,2,1]-p[:,0,1])-(p[:,2,0]-p[:,0,0])*(p[:,1,1]-p[:,0,1]); x0=np.clip(np.floor(p[:,:,0].min(1)).astype(int),0,B); x1=np.clip(np.ceil(p[:,:,0].max(1)).astype(int)+1,0,B); y0=np.clip(np.floor(p[:,:,1].min(1)).astype(int),0,H); y1=np.clip(np.ceil(p[:,:,1].max(1)).astype(int)+1,0,H); g=np.maximum(x1-x0,y1-y0); ok=(np.abs(d)>1e-9)&(x1>x0)&(y1>y0); lo=0
    for hi in(3,5,8,12,20,32,56,96,160,300,600,1200,5000):
        I=np.nonzero(ok&(g>lo)&(g<=hi))[0]; lo=hi; st=max(1,int(3e6/hi/hi)); o=np.arange(hi)
        for a in range(0,len(I),st):
            i=I[a:a+st]; X=x0[i][:,None,None]+o[None,None]; Y=y0[i][:,None,None]+o[None,:,None]; q=p[i]; D=d[i][:,None,None]; dx=X+.5-q[:,0,0][:,None,None]; dy=Y+.5-q[:,0,1][:,None,None]; e=lambda k,l:(q[:,k,l]-q[:,0,l])[:,None,None]; b=(dx*e(2,1)-e(2,0)*dy)/D; c=(e(1,0)*dy-dx*e(1,1))/D; m=(b>=0)&(c>=0)&(b+c<=1)&(X<B)&(Y<H); k,yy,xx=np.nonzero(m); yield (y0[i][k]+yy)*B+x0[i][k]+xx,i[k],b[m],c[m]
def tiefe(p,B,H):
    Z=np.full(B*H,1e9)
    for o,i,b,c in _frag(p[...,:2],B,H): np.minimum.at(Z,o,p[i,0,2]*(1-b-c)+p[i,1,2]*b+p[i,2,2]*c)
    return Z
def vorschau(N,B=1100,H=800,winkel=-45,neig=38,zoom=1.,mitte=None,grund=(136,122,92),licht=(.30,-.62,.72),ss=2,himmel=None,schatten=True,glut=None,dunkel=1.,farbe=None,karte=2600):
    """N: [(V,N,T,F,Bild,Farbe)]. glut: additive Flaechen (V,F,C) fuer die Nacht"""
    B*=ss; H*=ss; a,b=math.radians(winkel),math.radians(neig); f=-A_([math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)]); r=np.cross(f,(0,0,1.)); r/=np.linalg.norm(r); u=np.cross(r,f); M=np.stack([r,u,f],1); L=A_(licht)/np.linalg.norm(licht); al=np.concatenate([n[0] for n in N]); q=al@M; m0=(q.min(0)+q.max(0))/2 if mitte is None else A_(mitte)@M; z=zoom*.95*min(B/np.ptp(q[:,0]),H/np.ptp(q[:,1]))
    P=[]; No=[]; UV=[]; Nr=[]
    for i,(V,n,T,F,X,fa) in enumerate(N): P.append(V[F]); No.append(n[F]); UV.append(T[F]); Nr.append(np.full(len(F),i))
    P,No,UV,Nr=(np.concatenate(x) for x in(P,No,UV,Nr)); C=P@M; p=np.stack([B/2+z*(C[...,0]-m0[0]),H/2-z*(C[...,1]-m0[1]),C[...,2]],2); vor=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])@f<0; Z=tiefe(p[vor],B,H); idx=np.nonzero(vor)[0]; T_=np.full(B*H,-1); BC=np.zeros((B*H,2))
    for o,i,b_,c_ in _frag(p[vor][...,:2],B,H): i=idx[i]; t=p[i,0,2]*(1-b_-c_)+p[i,1,2]*b_+p[i,2,2]*c_; g=t<=Z[o]+1e-9; T_[o[g]]=i[g]; BC[o[g]]=np.stack([b_[g],c_[g]],1)
    I=(np.ones((B*H,3))*grund if himmel is None else np.repeat(np.repeat(himmel,ss,0),ss,1).reshape(-1,3).astype(float)); g=T_>=0; t=T_[g]; b_,c_=BC[g].T; a_=1-b_-c_; mi=lambda A:A[t,0]*a_[:,None]+A[t,1]*b_[:,None]+A[t,2]*c_[:,None]; po,no,uv=mi(P),mi(No),mi(UV); li=np.clip(no@L,0,1); col=np.zeros((len(t),3))
    for i,n in enumerate(N): m=Nr[t]==i; G=n[4].shape[0]; q=np.clip((uv[m]*G).astype(int),0,G-1); col[m]=n[4][q[:,1],q[:,0]].astype(float)*A_(n[5])
    if schatten:
        r2=np.cross(L,(0,0,1.)); r2/=np.linalg.norm(r2); M2=np.stack([r2,np.cross(r2,L),-L],1); q=P@M2; mn=q.reshape(-1,3).min(0); G=karte; s=(G-8)/np.ptp(q.reshape(-1,3),axis=0)[:2].max(); q[...,:2]=(q[...,:2]-mn[:2])*s+4; Zs=tiefe(q,G,G); q=(po+no*.12)@M2; x=(q[:,:2]-mn[:2])*s+4; sch=0.
        for dx,dy in((0,0),(1,.4),(-.4,1),(-1,-.4),(.4,-1)): j=np.clip(x+(dx,dy),0,G-1).astype(int); sch=sch+(Zs[j[:,1]*G+j[:,0]]>q[:,2]-.12)
        li=li*sch/5
    I[g]=col*((.50+.68*li+.10*np.clip(no[:,2],0,1))*dunkel)[:,None]*(1 if farbe is None else A_(farbe))
    if glut is not None:
        V,F,C=glut; q=V@M; q=np.stack([B/2+z*(q[:,0]-m0[0]),H/2-z*(q[:,1]-m0[1]),q[:,2]],1)[F]
        for o,i,b_,c_ in _frag(q[...,:2],B,H): t=q[i,0,2]*(1-b_-c_)+q[i,1,2]*b_+q[i,2,2]*c_; m=t<Z[o]+.05; np.add.at(I,o[m],(C[F[i,0]]*(1-b_-c_)[:,None]+C[F[i,1]]*b_[:,None]+C[F[i,2]]*c_[:,None])[m])
    return np.clip(I.reshape(H//ss,ss,B//ss,ss,3).mean((1,3)),0,255).astype(np.uint8)
# ---------------------------------------------------------------- Dateien
def halb(a): a=a.astype(F4); return (a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2])/4
def dds(X):
    L=[]; a=X.astype(F4); g=X.shape[0]
    while a.shape[0]>=4: L.append(encode(np.dstack([np.clip(np.rint(a),0,255).astype(np.uint8),np.full(a.shape[:2],255,np.uint8)]),'DXT1')); a=halb(a) if a.shape[0]>4 else a[:0]
    return b'DDS '+struct.pack('<7I44x',124,0xA1007,g,g,len(L[0]),0,len(L))+struct.pack('<2I4s5I',32,4,b'DXT1',0,0,0,0,0)+struct.pack('<5I',0x401008,0,0,0,0)+b''.join(L)
def tga(b): return struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,b.shape[1],b.shape[0],24,0)+np.ascontiguousarray(b[::-1,:,::-1]).tobytes()
def big(D,ziel):
    it=sorted((k.replace('/','\\').encode(),v) for k,v in D.items()); kopf=16+sum(9+len(k) for k,_ in it); o=kopf; h=b''
    for k,v in it: h+=struct.pack('>II',o,len(v))+k+b'\0'; o+=len(v)
    with open(ziel,'wb') as f: f.write(b'BIGF'+struct.pack('<I',o)+struct.pack('>II',len(it),kopf)+h); [f.write(v) for _,v in it]
    print(ziel,len(it),'Dateien','%.1f MB'%(o/1e6))
