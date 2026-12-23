"""Stil 'Donnergott-Tempel': Rechnen, Oberflaechen und Vorschau fuer die Gebaeude des Generals Donner und Blitz.
Aus form.py kommt nur das Rechnen (Gitter, Drehkoerper, Quader, Rauschen, Packen). Alle Oberflaechen stehen hier.
Achsen: x vorn, y links, z oben.  Erste Achse eines Gitters = Bildspalten, zweite = Bildzeilen."""
import sys,os,math,copy,struct,numpy as np
_h=os.path.dirname(os.path.abspath(__file__))
for _p in(_h+'/../gla_luft',_h+'/../../renderer/terrainhd',_h+'/..',_h,'D:/ZH-Messung/modelle-hd'): _p=os.path.normpath(_p); sys.path.insert(0,_p)
import form
from form import Stueck,rauschen,packen
w=form.w; c=np.array
from bcenc_fast import encode
from terrainhd import write_png
# ---------------------------------------------------------------- Stuecke: Kopien teilen sich das Bild des Urstuecks
def rz(a): q=math.radians(a); return c([[math.cos(q),-math.sin(q),0],[math.sin(q),math.cos(q),0],[0,0,1.]])
def kopie(S,p=(0,0,0),a=0,g=1.,R=None,knochen=None):
    """verschobene, gedrehte, verkleinerte Abzuege"""
    M=rz(a) if R is None else c(R); O=[]
    for s in S:
        n=copy.copy(s); n.P=(s.P*g)@M.T+c(p,float); n.N=s.N@M.T; n.von=getattr(s,'von',s); n.k=dict(s.k)
        if knochen: n.knochen=knochen
        O.append(n)
    return O
def bewege(S,p=(0,0,0),a=0,g=1.,R=None):
    M=rz(a) if R is None else c(R)
    for s in S: s.P=(s.P*g)@M.T+c(p,float); s.N=s.N@M.T
    return S
def richte(ax):
    """Drehung, die die z-Achse auf ax legt"""
    z=c(ax,float); z/=np.linalg.norm(z); h=c((0,0,1.)) if abs(z[2])<.95 else c((1.,0,0)); x=np.cross(h,z); x/=np.linalg.norm(x); return np.stack([x,np.cross(z,x),z],1)
def wie(s,P,N=None):
    """anderes Gitter gleicher Teilung mit demselben Bild"""
    n=copy.copy(s); n.P=c(P,float); n.von=getattr(s,'von',s); q=Stueck.__new__(Stueck); n.k=dict(s.k)
    if N is None:
        du=np.gradient(n.P,axis=0); dv=np.gradient(n.P,axis=1); N=np.cross(du,dv)*(-1 if s.dreh else 1); N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-9)
    n.N=N; return n
def tri(s):
    """Dreiecke als Nummern im Gitter"""
    a,b=s.P.shape[:2]; i,j=np.meshgrid(np.arange(a-1),np.arange(b-1),indexing='ij'); o=(i*b+j).ravel(); T=np.concatenate([np.stack([o,o+b,o+b+1],1),np.stack([o,o+b+1,o+1],1)]); V=s.P.reshape(-1,3); A=np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1); T=T[A>1e-5]; return T[:,[0,2,1]] if s.dreh else T
def netz(S):
    V,N,U,F=[],[],[],[]; o=0
    for s in S:
        t=tri(s); P=s.P.reshape(-1,3); T=getattr(s,'von',s).T.reshape(-1,2)
        if s.glatt: V.append(P); N.append(s.N.reshape(-1,3)); U.append(T); F.append(t+o); o+=len(P)
        else:
            q=t.ravel(); A=P[t]; n=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
            V.append(P[q]); N.append(np.repeat(n,3,0)); U.append(T[q]); F.append(np.arange(len(q)).reshape(-1,3)+o); o+=len(q)
    return np.concatenate(V),np.concatenate(N),np.concatenate(U),np.concatenate(F)
def ndreiecke(S): return sum(len(tri(s)) for s in S)
# ---------------------------------------------------------------- Oberflaechen
class Z:     # Zustand beim Malen
    schaden=0.; schnee=0.; schatten=()
NACHT,LACK,KUPFER,GOLD,PORZ,KOBALT,STEIN=(22,32,66),(112,20,15),(180,92,46),(200,148,54),(222,228,236),(28,58,136),(126,133,143)
LEUCHTBLAU=(150,205,255)
_S=c([[int(q) for q in r] for r in ('11111111','10000001','10111101','10100101','10101101','10100001','10111111','10000000')],bool)
def leiwen(xx,yy,g):
    """Donnermuster: eckige Spiralen"""
    i=np.floor(xx/g).astype(int); u=((xx/g)%1); u=np.where(i%2,1-u,u); return _S[np.clip((yy/g%1*8).astype(int),0,7),np.clip((u*8).astype(int),0,7)]
STRICH=dict(lei=[(.18,.07,.82,.07),(.10,.18,.90,.18),(.10,.18,.07,.40),(.90,.18,.86,.36),(.5,.07,.5,.47),(.22,.28,.38,.28),(.22,.38,.38,.38),(.62,.28,.78,.28),(.62,.38,.78,.38),(.20,.56,.80,.56),(.20,.56,.20,.95),(.80,.56,.80,.95),(.20,.95,.80,.95),(.5,.56,.5,.95),(.20,.755,.80,.755)],
    dian=[(.16,.20,.76,.20),(.16,.20,.16,.62),(.76,.20,.76,.62),(.16,.62,.76,.62),(.16,.41,.76,.41),(.46,.04,.46,.84),(.46,.84,.56,.93),(.56,.93,.90,.93),(.90,.93,.92,.76)])
def schrift(name,u,v,d=.042):
    """Abstand zu Pinselstrichen; u nach rechts, v nach unten, 0..1"""
    m=np.zeros(u.shape,bool)
    for x0,y0,x1,y1 in STRICH[name]: L=(x1-x0)**2+(y1-y0)**2; t=np.clip(((u-x0)*(x1-x0)+(v-y0)*(y1-y0))/L,0,1); m|=np.hypot(u-x0-t*(x1-x0),v-y0-t*(y1-y0))<d*(1.15-.35*t)
    return m
def zacke(u,v,n=4):
    """gezacktes Blitzzeichen, u quer, v laengs 0..1"""
    m=np.abs(u-(.5+.16*(2*np.abs((v*n/2+.25)%1-.5)*2-1)))<.075*(1.25-v); return m
MAT={}
def mat(f): MAT[f.__name__[1:]]=f; return f
class K: pass
@mat
def _ziegel(k):      # nachtblaue Glasur; Spalten = Hang hinab, Zeilen = entlang der Traufe
    q=(k.yy/.95)%1; r=(k.xx/.92)%1; i=np.floor(k.xx/.92)*7+np.floor(k.yy/.95)*13; I=k.f(k.s.k.get('farbe',NACHT))*(.78+.34*np.sin(i*2.31)**2)[...,None]; I*=(.55+.62*np.sin(q*math.pi))[...,None]*(1.10-.38*r**2)[...,None]; I+=c((52,74,112))*(np.exp(-((q-.42)/.10)**2)*(.35+.65*(r<.55))*.55)[...,None]; t=(np.sin(i*5.17)>.93)[...,None]; I=np.where(t,I*c((.8,1.35,1.3)),I); return I*(.88+.22*k.n(4))
@mat
def _rippe(k):
    r=(k.xx/1.05)%1; I=k.f(c(k.s.k.get('farbe',NACHT))*1.22)*(.9+.2*k.n(2)); I+=c((66,90,132))*(np.exp(-((k.v-.45)/.11)**2)*.8)[...,None]; I[r<.10]*=.5; I[(r>.10)&(r<.20)]*=1.35; e=k.uu<.42; I[e]=c(GOLD)*(.75+.4*np.sin(k.v[e]*math.pi))[:,None]; return I
@mat
def _traufe(k):      # runde Ziegelkoepfe an der Traufe: Gold auf Blau
    g=.95; a=(k.yy/g)%1-.5; b=k.v*0+k.u-.5; r=np.hypot(a,b*max(.6,k.L0/g)); I=k.f((22,38,90)); I=np.where((r<.42)[...,None],k.f(GOLD)*(1.1-.8*r)[...,None],I); return np.where((r<.17)[...,None],k.f((40,80,170)),I)
@mat
def _lack(k):
    I=k.f(k.s.k.get('farbe',LACK))*(.80+.3*k.n(3))*(.92+.14*k.n(.4)); I+=c((70,34,28))*(np.exp(-((k.v-.35)/.10)**2)*.7)[...,None]; return I
@mat
def _lackwand(k):    # Kassetten mit Goldleisten; Zeilen = Hoehe
    g=k.s.k.get('feld',4.); n=max(1,round(k.L0/g)); a=k.u*n%1; m=np.minimum(np.minimum(a,1-a)*k.L0/n,np.minimum(k.yy,k.L1-k.yy)); I=k.f(LACK)*(.78+.32*k.n(3))*(.92+.14*k.n(.4)); I[m<.22]*=.55; I=np.where(((m>.34)&(m<.52))[...,None],k.f(GOLD)*(.8+.3*k.n(1)),I); I[(m>.52)&(m<.66)]*=.6; return I
@mat
def _leiwen(k):      # Donnermuster als Fries, Gold auf Nachtblau
    q=k.L1>k.L0; g=min(k.L0,k.L1)*.80; n=max(1,int(g/2.6)); a,b=(k.yy,k.xx) if q else (k.xx,k.yy); h=min(k.L0,k.L1); m=(b>h*.1)&(b<h*.9)&leiwen(a,(b-h*.1),h*.8/n); I=k.f(k.s.k.get('grund',(24,40,92)))*(.85+.25*k.n(2)); I=np.where(m[...,None],k.f(GOLD)*(.8+.35*k.n(.8)),I); e=np.minimum(b,h-b)<h*.07; return np.where(e[...,None],k.f(GOLD)*.95,I)
@mat
def _kupfer(k):      # Wicklung: k 'w' Windungen entlang der ersten Achse
    W=k.s.k.get('w',0); I=k.f(k.s.k.get('farbe',KUPFER))*(.86+.24*k.n(2)); 
    if W: q=(k.u*W)%1; I*=(.30+.85*np.sin(q*math.pi)**.6)[...,None]; I+=c((90,66,44))*(np.exp(-((q-.38)/.12)**2)*.7)[...,None]
    else: I+=c((80,60,42))*(np.exp(-((k.v-.3)/.09)**2)*.7)[...,None]; p=np.clip((k.n(1.6)-.60)*5,0,1)*.45; I=I*(1-p)+c((92,146,128))*p
    return I
@mat
def _porzellan(k):   # Isolator: weiss, blauer Rand je Scheibe
    I=k.f(PORZ)*(.90+.12*k.n(1.5)); n=k.s.k.get('d',0)
    if n: q=(k.u*n)%1; I=np.where(((q>.30)&(q<.52))[...,None],k.f(KOBALT)*(.9+.3*k.n(.6)),I); I=np.where((q>.80)[...,None],I*.62,I)
    I+=c((26,22,14))*(np.exp(-((k.v-.35)/.05)**2))[...,None]; return I
@mat
def _blauweiss(k):   # bemaltes Porzellan: Wolkenranken und Bluetenband
    I=k.f(PORZ)*(.92+.1*k.n(2)); g=k.s.k.get('g',2.4); a=k.yy/g*2*math.pi; b=k.xx/g*2*math.pi; m=np.sin(a+1.6*np.sin(b*.5))*np.sin(b+1.3*np.cos(a*.5)); K_=k.f(KOBALT)*(.85+.4*k.n(.5)); I=np.where((np.abs(m)<.16)[...,None],K_,I); I=np.where((m>.80)[...,None],K_*1.25,I); e=np.minimum(k.u,1-k.u); I=np.where((e<.07)[...,None],K_,I); I=np.where(((e>.09)&(e<.11))[...,None],K_,I); return I
@mat
def _gold(k): I=k.f(k.s.k.get('farbe',GOLD))*(.78+.34*k.n(2))*(.92+.16*k.n(.3)); I+=c((60,58,40))*(np.exp(-((k.v-.33)/.09)**2)*.9)[...,None]; return I
@mat
def _trommel(k):     # Zarge: vergoldet, Naegel an beiden Raendern, Drachenwolken dazwischen; Spalten = Achse
    g=max(.9,k.L1/round(k.L1/1.3)); a=(k.yy/g)%1-.5; I=k.f(GOLD)*(.80+.3*k.n(3)); t=k.yy/(g*4)*2*math.pi; z=np.sin(t+2.2*np.sin(k.u*9))*np.sin(k.u*k.L0*1.1+1.5*np.cos(t)); m=(k.u>.2)&(k.u<.8); I=np.where((m&(z>.35))[...,None],k.f((150,30,20)),I); I=np.where((m&(np.abs(z-.35)<.10))[...,None],k.f((120,78,20)),I)
    for q in(.10,.90): r=np.hypot(a*g,(k.u-q)*k.L0); I=np.where((r<.42)[...,None],k.f((250,214,120))*(1.15-1.2*r)[...,None],I); I=np.where(((r>.42)&(r<.55))[...,None],I*.4,I)
    for q in(.19,.81): I[np.abs(k.u-q)<.012]*=.35
    return I
@mat
def _fell(k):        # Trommelfell: Spalten = Radius, Zeilen = Winkel. Schriftzeichen Donner im Ring aus Donnermuster
    x,y=k.u*2-1,k.v*2-1; r=np.hypot(x,y); a=np.arctan2(y,x); I=k.f((226,206,164))*(.86+.2*k.n(3)); R=k.L0/2; z=(r>.66)&(r<.88); n=max(8,round(2*math.pi*.77*R/(R*.22))); g=a/2/math.pi*n; m=_S[np.clip(((r-.66)/.22*8).astype(int),0,7),np.clip(((g%1)*8).astype(int),0,7)]; I=np.where((z&m)[...,None],k.f((30,54,128)),I); I=np.where((np.abs(r-.645)<.012)[...,None],k.f((30,54,128)),I)
    q=.50/k.s.k.get('zg',1.); s=schrift(k.s.k.get('z','lei'),x/2/q+.5,.5-y/2/q); I=np.where((s&(r<.62))[...,None],k.f((132,20,16)),I); I=np.where((r>.93)[...,None],k.f((150,104,52)),I); I*=(1-.25*np.exp(-(r/.25)**2)*k.n(2)[...,0])[...,None]; return I
@mat
def _stein(k):       # Quader der Terrassen
    h,b=1.55,3.4; i=np.floor(k.yy/h); x=k.xx+(i%2)*b/2; j=np.floor(x/b); I=k.f(k.s.k.get('farbe',STEIN))*(.86+.24*np.sin(i*3.7+j*5.1)**2)[...,None]*(.80+.36*k.n(1.6)); f=((k.yy%h)<.13)|((x%b)<.13); I[f]*=.55; f=(((k.yy%h)>.13)&((k.yy%h)<.24)); I[f]*=1.16; return I
@mat
def _werkstein(k): return k.f(k.s.k.get('farbe',(170,176,182)))*(.84+.26*k.n(2.5))*(.92+.14*k.n(.4))
@mat
def _hof(k):         # Plattenhof mit Erdungsbaendern aus Kupfer
    x,y=k.pos[...,0],k.pos[...,1]; g=5.; i,j=np.floor(x/g),np.floor(y/g); I=k.f((104,110,122))*(.84+.26*np.sin(i*7.3+j*3.9+i*j)**2)[...,None]*(.72+.5*k.n(7))*(.9+.18*k.n(.5)); u,v=x%g,y%g; I[(u<.16)|(v<.16)]*=.5; I[((u>.16)&(u<.3))|((v>.16)&(v<.3))]*=1.14
    if k.s.k.get('band',1):
        G=20.; m=(np.abs((x+G/2)%G-G/2)<.42)|(np.abs((y+G/2)%G-G/2)<.42); I=np.where(m[...,None],k.f((150,92,56))*(.75+.4*k.n(1)),I)
    return I
@mat
def _piste(k):
    y=k.v; I=k.f((62,66,76))*(.70+.5*k.n(8))*(.9+.18*k.n(.5)); u=k.xx; I[(u%8)<.14]*=.6; I*=(1-.33*(np.exp(-((y-.36)/.05)**2)+np.exp(-((y-.64)/.05)**2)))[...,None]; m=(np.abs(y-.5)<.018)&(u%9<5)&(k.L0-u>9)|(np.abs(np.abs(y-.5)-.455)<.012); e=k.L0-u; m|=(e>1.5)&(e<7.5)&(np.abs((y*10)%1-.5)<.25)&(y>.1)&(y<.9); I=np.where(m[...,None],I*.25+c((206,214,226))*.72,I); q=(np.abs(np.abs(y-.5)-.485)<.012); return np.where(q[...,None],k.f((170,102,60)),I)
@mat
def _landekreis(k):
    x,y=k.u*2-1,k.v*2-1; r=np.hypot(x,y); a=np.arctan2(y,x)/2/math.pi; I=k.f((70,74,86))*(.72+.45*k.n(4)); m=((r>.80)&(r<.93))&_S[np.clip(((r-.80)/.13*8).astype(int),0,7),np.clip(((a*24)%1*8).astype(int),0,7)]; I=np.where(m[...,None],k.f(GOLD)*.95,I); z=schrift('dian',x/1.15+.5,.5-y/1.15,.05); return np.where((z&(r<.75))[...,None],k.f((196,208,226)),I)
@mat
def _fenster(k):     # Gitterfenster: goldenes Rautengitter vor blauem Papier
    n=k.s.k.get('n',max(1,round(k.L0/3))); a=k.u*n%1; b=k.v; I=k.f((44,84,140))*(.75+.5*k.n(2)); I+=c((60,80,90))*np.exp(-((b-.45)/.3)**2)[...,None]*.7; s=k.L1/(k.L0/n); p=(a*3+b*3*s)%1; q=(a*3-b*3*s)%1; m=(np.abs(p-.5)<.09)|(np.abs(q-.5)<.09); I=np.where(m[...,None],k.f((150,104,42)),I); r=np.minimum(np.minimum(a,1-a)*k.L0/n,np.minimum(b,1-b)*k.L1); I=np.where((r<.30)[...,None],k.f((92,18,14)),I); return np.where(((r>.30)&(r<.40))[...,None],k.f(GOLD),I)
@mat
def _tuer(k):        # Torfluegel: rotes Lackholz, Kupferbaender, Blitzzeichen aus Gold; Zeilen = Hoehe
    I=k.f((112,20,15))*(.78+.34*k.n(2)); I[(k.xx%1.5)<.10]*=.5; b=k.v; q=(np.abs(b-.16)<.035)|(np.abs(b-.84)<.035)|(np.abs(b-.5)<.03); g=(k.xx/1.3)%1-.5; I=np.where(q[...,None],k.f(KUPFER)*(.8+.3*k.n(1)),I); r=np.hypot(g*1.3,(np.minimum(np.minimum(np.abs(b-.16),np.abs(b-.84)),np.abs(b-.5)))*k.L1); I=np.where((r<.26)[...,None],k.f((250,206,110)),I); m=zacke(k.u,1-(b-.2)/.6)&(b>.2)&(b<.8)&(np.abs(b-.5)>=.03); I=np.where(m[...,None],k.f(GOLD)*1.05,I); e=np.minimum(np.minimum(k.xx,k.L0-k.xx),np.minimum(k.yy,k.L1-k.yy)); return np.where((e<.3)[...,None],k.f(GOLD)*.8,I)
@mat
def _haut(k):        # Drachenschuppen: Spalten = Laenge, Zeilen = Umfang
    n=8; g=k.L1/n; r=k.xx/g; i=np.floor(r); a=(k.v*n+.5*(i%2))%1-.5; q=r%1; d=np.hypot(a,q-.1); I=k.f(k.s.k.get('farbe',(232,176,64)))*(1.08-.75*np.clip(d,0,1)**2)[...,None]; I=np.where((d>.60)[...,None],k.f((112,62,22)),I); b=np.exp(-((k.v-.5)/.10)**2)[...,None]; return I*(.85+.25*k.n(2))
@mat
def _flosse(k): I=k.f((60,120,170))*(.8+.3*k.n(1)); I*=(.7+.5*k.v)[...,None]; I[(k.xx%.7)<.12]*=.6; return I
@mat
def _dunkel(k): return k.f((34,36,44))*(.7+.6*k.n(2))
@mat
def _schwarz(k): return k.f((12,13,17))
@mat
def _kabel(k): return k.f((74,50,38))*(.8+.3*k.n(1))+c((60,44,34))*(np.exp(-((k.v-.4)/.1)**2)*.6)[...,None]
@mat
def _eisen(k): I=k.f(k.s.k.get('farbe',(92,98,110)))*(.80+.3*k.n(2)); e=np.minimum(np.minimum(k.xx,k.L0-k.xx),np.minimum(k.yy,k.L1-k.yy)); I[e<.12]*=1.35; return I
@mat
def _kuehler(k): q=(k.xx/.62)%1; return k.f((70,86,116))*(.35+.95*np.sin(q*math.pi))[...,None]*(.85+.25*k.n(2))
@mat
def _untersicht(k):  # Sparren unter der Traufe; Spalten = Umfang
    q=(k.xx/1.1)%1; I=k.f((36,74,96))*(.8+.3*k.n(2)); I=np.where((q<.42)[...,None],k.f((128,28,20)),I); return I*.8
@mat
def _konsole(k):     # gemaltes Gebaelk: gruen-blaue Felder mit Goldrand
    g=2.2; a=(k.xx/g)%1; i=np.floor(k.xx/g)%2; I=np.where((i<1)[...,None],k.f((26,60,132)),k.f((30,108,110))); r=np.minimum(np.minimum(a,1-a)*g,np.minimum(k.yy,k.L1-k.yy)); I=np.where((r<.16)[...,None],k.f(GOLD),I); m=np.hypot((a-.5)*g,k.yy-k.L1/2)<min(.45,k.L1*.28); return np.where(m[...,None],k.f((214,196,150)),I)*(.8+.25*k.n(1))
@mat
def _team(k): I=k.f((214,214,214))*(.82+.22*k.n(2)); e=np.minimum(np.minimum(k.xx,k.L0-k.xx),np.minimum(k.yy,k.L1-k.yy)); I[(e>.2)&(e<.38)]*=.62; return I
@mat
def _banner(k):      # Spielerfarbe mit Blitzzeichen; Spalten = Breite, Zeilen = Hoehe
    I=k.f((208,208,208))*(.80+.24*k.n(1.6)); e=np.minimum(np.minimum(k.xx,k.L0-k.xx),np.minimum(k.yy,k.L1-k.yy)); d=min(k.L0,k.L1); I=np.where(((e>d*.06)&(e<d*.11))[...,None],k.f((255,255,255)),I); m=zacke(k.u,1-(k.v-.15)/.7)&(k.v>.15)&(k.v<.85); return np.where(m[...,None],k.f((255,255,255)),I)
@mat
def _kiste(k): I=k.f((92,64,42))*(.66+.5*k.n(2)); I[(k.yy%.75)<.1]*=.4; e=np.minimum(np.minimum(k.xx,k.L0-k.xx),np.minimum(k.yy,k.L1-k.yy)); I=np.where((e<.34)[...,None],k.f((126,72,40))*(.7+.35*k.n(1)),I); m=zacke(k.u,k.v)&(k.v>.25)&(k.v<.75); return np.where(m[...,None],k.f((196,164,88)),I)
@mat
def _bohlen(k): I=k.f((96,60,40))*(.72+.45*k.n(2.4)); I[(k.yy%.95)<.11]*=.4; return I
@mat
def _elektrode(k): I=k.f((206,158,82))*(.9+.14*k.n(3)); I+=c((30,40,60))*(np.exp(-((k.v-.35)/.12)**2))[...,None]; return I
@mat
def _schutt(k): q=k.n(1.1); return np.where(q>.56,k.f((58,58,66)),np.where(q>.47,k.f((92,40,32)),k.f((44,50,78))))*(.6+.7*k.n(.4))
@mat
def _schild(k):      # Tafel mit Schriftzeichen Donner und Blitz; Spalten = Leserichtung, Zeilen = Hoehe
    I=k.f((20,34,84))*(.85+.25*k.n(2)); L=k.L0; H_=k.L1; g=H_*.74; m=np.zeros(k.xx.shape,bool); Zn=k.s.k.get('text',('lei','dian'))
    for i,z in enumerate(Zn): u=(k.xx-L/2)/g-(i-len(Zn)/2)*1.12-.06; v=1-(k.yy-H_*.13)/g; m|=schrift(z,u,v,.052)&(u>-.05)&(u<1.05)&(v>-.05)&(v<1.05)
    I=np.where(m[...,None],k.f((250,206,96)),I); e=np.minimum(np.minimum(k.xx,L-k.xx),np.minimum(k.yy,H_-k.yy)); return np.where((e<H_*.08)[...,None],k.f(GOLD)*(.8+.3*k.n(.8)),I)
@mat
def _wolken(k):      # Wolkenband: weisse Schnecken auf Blau
    g=k.L1*.86; a=(k.xx/g)%1-.5; i=np.floor(k.xx/g)%2; b=k.v-.5; a=np.where(i<1,a,-a); r=np.hypot(a,b); w_=np.arctan2(b,a); m=(np.sin(w_+r*21)>.05)&(r<.47); I=k.f((26,48,108))*(.85+.25*k.n(2)); I=np.where(m[...,None],k.f((206,214,226))*(.9+.15*k.n(1)),I); m=np.abs(b+.40-.05*np.sin(k.xx/g*4*math.pi))<.035; I=np.where(m[...,None],k.f(GOLD),I); return np.where((np.abs(b)>.46)[...,None],k.f(GOLD),I)
GLAENZT=('schwarz',)
def male(s,H,B,D,rng):
    k=K(); k.s=s; k.L0,k.L1=s.gr; k.u=np.broadcast_to((np.arange(B)[None]+.5)/B,(H,B)); k.v=np.broadcast_to((np.arange(H)[:,None]+.5)/H,(H,B)); k.xx=k.u*k.L0; k.yy=k.v*k.L1; k.uu=k.xx; k.n=lambda z,o=3:rauschen(rng,H,B,max(3,D*z),o)[...,None]; k.f=lambda f:np.ones((H,B,3))*c(f,float)
    # Ort und Richtung je Bildpunkt aus dem Gitter
    U,V=(s.UV[:,0,0],s.UV[0,:,1]) if s.uvart=='gitter' else (np.arange(s.P.shape[0])/9.,np.arange(s.P.shape[1])/9.); a,b=s.P.shape[:2]; fu=np.interp(k.u[0],U,np.arange(a)); fv=np.interp(k.v[:,0],V,np.arange(b)); i=np.minimum(fu.astype(int),a-2); j=np.minimum(fv.astype(int),b-2); fu=(fu-i)[None,:,None]; fv=(fv-j)[:,None,None]
    def zieh(A): Q=lambda p,q:A[p][:,q].transpose(1,0,2); return (Q(i,j)*(1-fu)+Q(i+1,j)*fu)*(1-fv)+(Q(i,j+1)*(1-fu)+Q(i+1,j+1)*fu)*fv
    if s.uvart=='gitter': pos=k.pos=zieh(s.P); nor=zieh(s.N)
    else: q=s.P.reshape(-1,3); mn,mx=q.min(0),q.max(0); pos=k.pos=np.stack([mn[0]+k.u*(mx[0]-mn[0]),mn[1]+k.v*(mx[1]-mn[1]),k.u*0+mn[2]],2); nor=np.zeros_like(pos); nor[...,2]=1     # ebene Flaeche, Bild von oben
    I=c(MAT[s.stil](k),float); n=nor[...,2:3]; I=I*np.where(n<-.2,.62,.84+.16*n)
    if s.uvart=='gitter' and s.stil in('stein','lackwand','lack','fenster','werkstein','eisen'): I*=.72+.28*np.clip((pos[...,2:3]-s.k.get('z0',.3))/5+.25*k.n(2),0,1)       # unten schmutziger
    for x,y,rx,ry,z0,rund in Z.schatten:                # weicher Schatten am Fuss der Bauten
        if s.stil in('fell','landekreis'): continue
        if n.max()>.7 and s.P[...,2].min()<z0+.8 and s.P[...,2].max()>z0-.8:
            dx,dy=np.abs(pos[...,0]-x),np.abs(pos[...,1]-y); d=np.hypot(dx,dy)-rx if rund else np.hypot(np.maximum(dx-rx,0),np.maximum(dy-ry,0)); I*=1-(.50*np.exp(-np.maximum(d,0)/2.6)*(np.abs(pos[...,2]-z0)<.8)*(n[...,0]>.7))[...,None]
    if Z.schaden: q=k.n(7)*.55+k.n(1.3,4)*.45; b_=np.clip((q-.47+.10*max(0,Z.schaden-.85))*6,0,1)*min(.93,.88*Z.schaden); I=I*(1-b_)+c((20,18,19))*b_; I*=1-(.10 if Z.schaden<.9 else .24)*Z.schaden
    if Z.schnee and s.stil not in GLAENZT:
        q=k.n(3.2,4); m=np.clip((n-.28)*2.8,0,1); r=s.stil; m=m*(np.clip((q-.56)*7,0,1)*.8 if r in('piste','landekreis') else np.clip((q-.62)*7,0,1)*.6 if r=='fell' else np.clip((q-.34)*5,.05,1)*.92 if r=='hof' else np.clip(.70+(q-.42)*3,0,1)*.95); I=I*(1-m)+c((222,230,242))*(.88+.14*k.n(.6))*m
    return np.clip(I,0,255)
def urstuecke(S): return list({id(getattr(s,'von',s)):getattr(s,'von',s) for s in S}.values())
def atlas(S,G,seed,rand=2):
    """bemalt alle Urstuecke in ein G*G-Bild; setzt .T; -> Bild, Punkte je Einheit"""
    O=urstuecke(S); lo,hi=1.,90.
    def mass(D): return [(max(6,int(s.gr[0]*D*s.dichte)),max(6,int(s.gr[1]*D*s.dichte))) for s in O]
    def pack(D): m=mass(D); P=packen([(max(a),min(a)) for a in m],G,rand); return P and (m,P)
    for _ in range(15):
        D=(lo+hi)/2; lo,hi=(D,hi) if pack(D) else (lo,D)
    D=lo; m,P=pack(D); X=np.zeros((G,G,3),np.uint8)
    for i,(s,(b,h),(px,py)) in enumerate(zip(O,m,P)):
        I=np.pad(male(s,h,b,D*s.dichte,np.random.default_rng(seed*1000+i)),((rand,rand),(rand,rand),(0,0)),mode='edge'); q=h>b; I=I.transpose(1,0,2) if q else I; X[py-rand:py-rand+I.shape[0],px-rand:px-rand+I.shape[1]]=np.clip(255*(I/255)**.90*1.14,0,255); T=np.clip(s.UV*(b,h),.5,(b-.5,h-.5)); T=T[...,::-1] if q else T; s.T=(T+(px,py))/G
    return X,D
# ---------------------------------------------------------------- Leuchten: ein Bild fuer alle, links Blitzband, rechts Schein
def glutbild(n=128):
    x=(np.arange(n)+.5)/n; X=np.zeros((n,n,3)); u=np.clip(x[:n//2]*2,0,1); q=np.exp(-((u-.5)/.10)**2)+.42*np.exp(-((u-.5)/.22)**2)-.03; X[:,:n//2]=np.clip(q,0,1)[None,:,None]; yy,xx=np.mgrid[:n,:n//2]; r=np.hypot((xx+.5)/(n//2)*2-1,(yy+.5)/n*2-1); X[:,n//2:]=(np.clip(1-r,0,1)**2.2)[...,None]; X[:,[0,n//2-1,n//2,n-1]]=0; return np.clip(X*255,0,255).astype(np.uint8)
class Glut:
    """sammelt additive Flaechen: Punkte, UV, Dreiecke, Farbe"""
    def __init__(s): s.V=[]; s.U=[]; s.F=[]; s.C=[]
    def feld(s,P,U,f): o=len(s.V); s.V+=[c(p,float) for p in P]; s.U+=U; s.F+=[(o,o+1,o+2),(o,o+2,o+3)]; s.C+=[f]*4
    def blitz(s,p,q,b=.9,zack=.16,n=8,seed=1,f=LEUCHTBLAU,st=1.):
        """gezackter Lichtbogen von p nach q"""
        r=np.random.default_rng(seed); p,q=c(p,float),c(q,float); d=q-p; L=np.linalg.norm(d); d/=L; M=richte(d); t=np.linspace(0,1,n+1); A=[p+d*L*u+(M[:,0]*r.normal(0,zack*L*.5)+M[:,1]*r.normal(0,zack*L*.5))*min(1,4*u*(1-u)) for u in t]; A[0],A[-1]=p,q; f=tuple(st*x for x in f)
        for e in(M[:,0],M[:,1]):
            for i,(a,z) in enumerate(zip(A,A[1:])): b0,b1=(b*(1.15-.5*abs(2*u-1)) for u in(t[i],t[i+1])); s.feld([a-e*b0,a+e*b0,z+e*b1,z-e*b1],[(.01,.2),(.49,.2),(.49,.8),(.01,.8)],f)
        return A
    def schein(s,p,r,f=LEUCHTBLAU,st=.6,flach=False):
        p=c(p,float); f=tuple(st*x for x in f); U=[(.51,.01),(.99,.01),(.99,.99),(.51,.99)]
        for a,b in(((1,0,0),(0,1,0)),) if flach else (((1,0,0),(0,1,0)),((.707,.707,0),(0,0,1)),((.707,-.707,0),(0,0,1))): a,b=c(a)*r,c(b)*r; s.feld([p-a-b,p+a-b,p+a+b,p-a+b],U,f)
    def ring(s,p,r,h,f=LEUCHTBLAU,st=.8,n=20,ax=(0,0,1)):
        """leuchtendes Band um einen Zylinder"""
        M=richte(ax); p=c(p,float); f=tuple(st*x for x in f); w_=np.linspace(0,2*math.pi,n+1); K_=lambda a,z:p+M@c((r*math.cos(a),r*math.sin(a),z))
        for a,b in zip(w_,w_[1:]): s.feld([K_(a,-h/2),K_(a,h/2),K_(b,h/2),K_(b,-h/2)],[(.01,.2),(.49,.2),(.49,.8),(.01,.8)],f)
    def flaeche(s,P,f=LEUCHTBLAU,st=.5): f=tuple(st*x for x in f); s.feld(P,[(.24,.3),(.26,.3),(.26,.7),(.24,.7)],f)
    def daten(s,M=None): V=c(s.V); return V,c(s.U,float),c(s.F),c(s.C,float)
# ---------------------------------------------------------------- Vorschau
def vorschau(N,GL=(),B=900,H=640,winkel=-38,neig=38,zoom=1.,mitte=None,grund=(92,98,72),licht=(.45,-.40,.80),s=2,himmel=None):
    """N: [(V,N,U,F,Bild,Farbe)], GL: [(V,U,F,C)] additiv; s-fache Ueberabtastung"""
    B*=s; H*=s; a,b=math.radians(winkel),math.radians(neig); f=-c([math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)]); r=np.cross(f,(0,0,1.)); r/=np.linalg.norm(r); u=np.cross(r,f); L=c(licht)/np.linalg.norm(licht); al=np.concatenate([n[0] for n in N]); q=np.c_[al@r,al@u]; m0=(q.min(0)+q.max(0))/2 if mitte is None else c([c(mitte)@r,c(mitte)@u]); M=zoom*.94*min(B/np.ptp(q[:,0]),H/np.ptp(q[:,1])); I=np.ones((H,B,3))*grund if himmel is None else np.repeat(np.repeat(himmel,s,0),s,1).astype(float); Zb=np.full((H,B),1e9)
    for add,(V,No,U,F,T,fa) in [(0,n) for n in N]+[(1,(g[0],None,g[1],g[2],GB,g[3])) for g in GL]:
        p=np.c_[B/2+M*(V@r-m0[0]),H/2-M*(V@u-m0[1]),V@f]; l=None if add else .46+.70*np.clip(No@L,0,1)+.10*No[:,2]; G=T.shape[0]; Q=p[F]; d=(Q[:,1,0]-Q[:,0,0])*(Q[:,2,1]-Q[:,0,1])-(Q[:,2,0]-Q[:,0,0])*(Q[:,1,1]-Q[:,0,1]); ok=np.abs(d)>1e-6 if add else d<-1e-6
        for i in np.nonzero(ok)[0]:
            q=Q[i]; x0,x1=max(0,int(q[:,0].min())),min(B,int(q[:,0].max())+2); y0,y1=max(0,int(q[:,1].min())),min(H,int(q[:,1].max())+2)
            if x1<=x0 or y1<=y0: continue
            X=np.arange(x0,x1)[None]+.5; Y=np.arange(y0,y1)[:,None]+.5; b_=((X-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(Y-q[0,1]))/d[i]; c_=((q[1,0]-q[0,0])*(Y-q[0,1])-(X-q[0,0])*(q[1,1]-q[0,1]))/d[i]; a_=1-b_-c_; z=a_*q[0,2]+b_*q[1,2]+c_*q[2,2]; m=(a_>=0)&(b_>=0)&(c_>=0)&(z<Zb[y0:y1,x0:x1])
            if not m.any(): continue
            t=F[i]; A,B_,C=a_[m],b_[m],c_[m]; uv=np.clip(((A[:,None]*U[t[0]]+B_[:,None]*U[t[1]]+C[:,None]*U[t[2]])*G).astype(int),0,G-1); col=T[uv[:,1],uv[:,0]].astype(float)
            if add: I[y0:y1,x0:x1][m]+=col*fa[t[0]][None]/255
            else: I[y0:y1,x0:x1][m]=col*c(fa)*(A*l[t[0]]+B_*l[t[1]]+C*l[t[2]])[:,None]; Zb[y0:y1,x0:x1][m]=z[m]
    return np.clip(I.reshape(H//s,s,B//s,s,3).mean((1,3)),0,255).astype(np.uint8)
GB=glutbild()
# ---------------------------------------------------------------- Dateiformate
def halb(a): a=a.astype(np.float32); return (a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2])/4
def dds(X):
    L=[]; a=X.astype(np.float32); g=X.shape[0]
    while a.shape[0]>=4: L.append(encode(np.dstack([np.clip(np.rint(a),0,255).astype(np.uint8),np.full(a.shape[:2],255,np.uint8)]),'DXT1')); a=halb(a) if a.shape[0]>4 else a[:0]
    return b'DDS '+struct.pack('<7I44x',124,0xA1007,g,g,len(L[0]),0,len(L))+struct.pack('<2I4s5I',32,4,b'DXT1',0,0,0,0,0)+struct.pack('<5I',0x401008,0,0,0,0)+b''.join(L)
def tga(b): return struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,b.shape[1],b.shape[0],24,0)+np.ascontiguousarray(b[::-1,:,::-1]).tobytes()
def big(D,ziel):
    it=sorted((k.replace('/','\\').encode(),v) for k,v in D.items()); kopf=16+sum(9+len(k) for k,_ in it); o=kopf; h=b''
    for k,v in it: h+=struct.pack('>II',o,len(v))+k+b'\0'; o+=len(v)
    with open(ziel,'wb') as f:
        f.write(b'BIGF'+struct.pack('<I',o)+struct.pack('>II',len(it),kopf)+h); [f.write(v) for _,v in it]
    print(ziel,len(it),'Dateien','%.1f MB'%(o/1e6))
