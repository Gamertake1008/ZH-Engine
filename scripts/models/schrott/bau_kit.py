"""Baukasten des Schrottbarons (GLA) fuer Gebaeude: eigene Oberflaechen, eigene Schrottteile, Packen und Backen der Textur.

Aus gla_luft/form.py kommt nur das Rechnen (Flaechenstueck, Drehkoerper, Quader, Vorschau). Achsen: x vorn, y links, z oben.
Kleine gleiche Teile teilen sich ihren Platz in der Textur (drei Spielarten), so bleibt fuer die grossen Flaechen viel Aufloesung."""
import os,sys,math,copy,numpy as np
_h=os.path.dirname(os.path.abspath(__file__))
for _p in('../../renderer/terrainhd','../gla_luft','..','.'): sys.path.insert(0,os.path.normpath(os.path.join(_h,_p)))
import form; from form import Stueck,ring,dreh,scheibe,viereck,rohr,vorschau
A_=np.array
# ---------------------------------------------------------------- Bewegen, Verteilen
def dm(z=0,y=0,x=0):
    z,y,x=(math.radians(q) for q in(z,y,x)); c,s=math.cos,math.sin
    return A_([[c(z),-s(z),0],[s(z),c(z),0],[0,0,1]])@A_([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]])@A_([[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]])
def leg(S,p=(0,0,0),z=0,y=0,x=0,m=1.):
    """Kopie der Teile, um (x, dann y, dann z) gedreht, vergroessert und verschoben"""
    R=dm(z,y,x); O=[]
    for s in S: t=copy.copy(s); t.P=(s.P*m)@R.T+A_(p,float); t.N=s.N@R.T; t.gr=tuple(g*float(np.mean(m)) for g in s.gr); O.append(t)
    return O
def an(S,kn):
    for s in S: s.knochen=kn
    return S
def nur(S,z):
    """nur in den genannten Zustaenden: H heil, D beschaedigt, E fast zerstoert"""
    for s in S: s.nur=z
    return S
def kiste(m,g,stil,z=0,y=0,x=0,seiten='xXyYzZ',stile={},**k):
    h=A_(g,float)/2; O=[]
    for q in seiten:
        i='xyz'.index(q.lower()); v=1 if q.isupper() else -1; j,l=[a for a in range(3) if a!=i]; E=[]
        for a in(-1,1):
            r=[]
            for b in(-1,1): e=np.zeros(3); e[i]=v*h[i]; e[j]=a*h[j]; e[l]=b*h[l]; r.append(e)
            E.append(r)
        n=np.zeros(3); n[i]=v; O.append(Stueck(E,stile.get(q,stil),('dir',*n),**k))
    return leg(O,m,z,y,x)
def stab(a,b,r,stil='stahl',n=4,**k):
    a,b=A_(a,float),A_(b,float); k.setdefault('glatt',n>5); return [dreh(a,b-a,[(0,r),(np.linalg.norm(b-a),r)],stil,n,**k)]
def schlauch(L,r,stil='seil',n=5,**k):
    """Rohr entlang eines Streckenzugs"""
    L=A_(L,float); d=np.gradient(L,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); P=[]
    e=np.cross(d[0],(0,0,1.) if abs(d[0][2])<.9 else (1.,0,0))
    for p,t in zip(L,d): e=e-t*(e@t); e/=np.linalg.norm(e); f=np.cross(t,e); P.append([p+r*(math.cos(q)*e+math.sin(q)*f) for q in np.linspace(0,2*math.pi,n+1)])
    return [Stueck(P,stil,'aussen',zu=True,**k)]
def haenge(a,b,t,n=8): u=np.linspace(0,1,n+1)[:,None]; P=A_(a,float)*(1-u)+A_(b,float)*u; P[:,2]-=t*4*(u*(1-u))[:,0]; return P
def seil(a,b,t=0,r=.12,stil='seil',n=6): return schlauch(haenge(a,b,t,n) if t else [a,b],r,stil,3)
def blatt(P,stil,dick=.12,hinten=None,**k):
    """duenne Flaeche mit Vorder- und Rueckseite; P: Gitter"""
    P=A_(P,float); n=np.cross(P[-1,0]-P[0,0],P[0,-1]-P[0,0])+np.cross(P[-1,-1]-P[0,-1],P[-1,-1]-P[-1,0]); n/=np.linalg.norm(n); return [Stueck(P+n*dick/2,stil,('dir',*n),**k),Stueck(P-n*dick/2,hinten or stil,('dir',*-n),**k)]
def tuch(a,b,c,d,stil='tuch',hang=1.2,n=5,m=4,**k):
    """Plane zwischen vier Ecken (a-b eine Kante, d-c gegenueber), haengt durch"""
    a,b,c,d=(A_(q,float) for q in(a,b,c,d)); u=np.linspace(0,1,n+1)[:,None,None]; v=np.linspace(0,1,m+1)[None,:,None]; P=(a*(1-u)+b*u)*(1-v)+(d*(1-u)+c*u)*v; P[...,2]-=hang*(4*u*(1-u)*4*v*(1-v))[...,0]+.25*hang*np.sin(u*9)[...,0]*(v*(1-v)*4)[...,0]; return blatt(P,stil,.16,**k)
def polygon(L,aus,stil,**k):
    """ebene Flaeche aus Umriss (sternfoermig um die Mitte)"""
    L=A_(L,float); m=L.mean(0); k={**k,'glatt':True}; Q=np.concatenate([L,L[:1]]); return [Stueck([[m]*len(Q),Q],stil,('dir',*aus),**k)]
def prisma(U,y0,y1,stil,seite=None,**k):
    """Seitenansicht U [(x,unten,oben)] zwischen y0 und y1 ausgezogen"""
    U=A_(U,float); X=U[:,0]; o=lambda y,i:np.stack([X,np.full(len(X),float(y)),U[:,i]],1); k.setdefault('glatt',False); S=[]
    for y,n in((y0,(0,-1,0)),(y1,(0,1,0))): S.append(Stueck(np.stack([o(y,1),o(y,2)],1),seite or stil,('dir',*n),**k))
    for i,n in((2,(0,0,1)),(1,(0,0,-1))): S.append(Stueck(np.stack([o(y0,i),o(y1,i)],1),stil,('dir',*n),**k))
    for j,n in((0,(-1,0,0)),(-1,(1,0,0))): S.append(Stueck([[(X[j],y0,U[j,1]),(X[j],y0,U[j,2])],[(X[j],y1,U[j,1]),(X[j],y1,U[j,2])]],stil,('dir',*n),**k))
    return [s for s in S if min(s.gr)>1e-3]
def loft(Q,stil,ref='aussen',kappen=True,**k):
    """Querschnitte (je gleich viele Punkte, offen) zu einem Koerper"""
    P=[list(q)+[q[0]] for q in Q]; k.setdefault('glatt',False); S=[Stueck(P,stil,ref,zu=True,**k)]
    if kappen:
        for i,j in((0,1),(-1,-2)): S+=polygon(Q[i],A_(Q[i],float).mean(0)-A_(Q[j],float).mean(0),stil,**k)
    return S
# ---------------------------------------------------------------- Farbe
def rau(rng,H,W,cy,cx,okt=4):
    """Rauschen 0..1; Zellen cy/cx in Bildpunkten"""
    O=np.zeros((H,W),np.float32); g=0
    for o in range(okt):
        zy,zx=max(1.6,cy/2**o),max(1.6,cx/2**o); R=rng.random((int(H/zy)+3,int(W/zx)+3)).astype(np.float32); y=np.arange(H)/zy+rng.random(); x=np.arange(W)/zx+rng.random(); i,j=y.astype(int),x.astype(int); fy=(y-i).astype(np.float32); fx=(x-j).astype(np.float32); fy=(fy*fy*(3-2*fy))[:,None]; fx=(fx*fx*(3-2*fx))[None]
        a=R[i]; b=R[i+1]; O+=.55**o*((a[:,j]*(1-fx)+a[:,j+1]*fx)*(1-fy)+(b[:,j]*(1-fx)+b[:,j+1]*fx)*fy); g+=.55**o
    return O/g
def gleich(q):
    """Rauschen auf gleich verteilte Werte 0..1 bringen: so ist der Anteil einer Schwelle genau bekannt"""
    f=np.sort(q[::max(1,q.shape[0]//60),::max(1,q.shape[1]//60)].ravel()); return np.interp(q,f,np.linspace(0,1,len(f))).astype(np.float32)
FARBEN=dict(blau=(62,98,128),rot=(158,52,36),gelb=(206,158,52),gruen=(82,112,70),orange=(196,100,38),weiss=(196,190,172),oliv=(98,100,62),sand=(182,152,100),grau=(134,136,132),tuerkis=(78,138,132),alu=(172,174,170),dunkel=(70,66,62),marine=(116,128,136),creme=(204,188,144),stahl=(104,100,96),zink=(158,158,152),mennige=(142,58,40),braun=(116,82,54))
STANDARD=dict(flug=('alu',(6.5,4.2),.10,1),flugo=('oliv',(6.5,4.2),.16,1),schiff=('marine',(9,3.6),.24,1),cont=('blau',None,.20,0),well=('zink',None,.42,0),lack=('rot',None,.26,0),rost=('braun',(5,3.4),.86,1),stahl=('stahl',None,.42,0),panzer=('sand',(7,5),.20,1),platte=('grau',(4.5,3.4),.40,1),reling=('gelb',None,.4,0))
_5=lambda s:[[int(c) for c in f'{int(z,16):05b}'] for z in s.split()]
SCHRIFT={k:A_(_5(v)) for k,v in {'0':'E 11 11 11 11 11 E','1':'4 C 4 4 4 4 E','2':'E 11 1 6 8 10 1F','3':'1E 1 1 E 1 1 1E','4':'2 6 A 12 1F 2 2','5':'1F 10 1E 1 1 11 E','6':'6 8 10 1E 11 11 E','7':'1F 1 2 4 8 8 8','8':'E 11 11 E 11 11 E','9':'E 11 11 F 1 2 C','-':'0 0 0 E 0 0 0','A':'E 11 11 1F 11 11 11','B':'1E 11 11 1E 11 11 1E','C':'F 10 10 10 10 10 F','H':'11 11 11 1F 11 11 11','K':'11 12 14 18 14 12 11','R':'1E 11 11 1E 14 12 11','S':'F 10 10 E 1 1 1E','T':'1F 4 4 4 4 4 4','O':'E 11 11 11 11 11 E','X':'11 11 A 4 A 11 11','E':'1F 10 10 1E 10 10 1F','N':'11 19 15 13 11 11 11','L':'10 10 10 10 10 10 1F','U':'11 11 11 11 11 11 E'}.items()}
def wappen(X,Y):
    """Zeichen des Schrottbarons: Totenkopf im Zahnrad. X,Y in -1..1, Y nach oben"""
    r=np.hypot(X,Y); a=np.arctan2(Y,X); rad=(r<np.where(np.sin(a*9)>0,.98,.82))&(r>.64); kopf=(np.hypot(X/.42,(Y-.10)/.40)<1)|((np.abs(X)<.23)&(Y<-.05)&(Y>-.46)); augen=(np.hypot((np.abs(X)-.18)/.12,(Y-.03)/.13)<1)|((np.abs(X)<.05)&(np.abs(Y+.17)<.07))|((np.abs((X*9)%1-.5)<.14)&(Y<-.30)&(Y>-.5)); return rad|(kopf&~augen)
def stempel(I,s,H,W,D,rng):
    """Schablonenschrift und Wappen; k: text, wappen=True, ort=(u,v), hoehe (Einheiten), tinte"""
    k=s.k
    if 'text' not in k and not k.get('wappen'): return I
    f=A_(k.get('tinte',(222,214,190)),np.float32); u,v=k.get('ort',(.5,.5)); h=k.get('hoehe',3.); y,x=np.mgrid[:H,:W].astype(np.float32); X=(x-u*W)/D; Y=(y-v*H)/D
    if k.get('quer'): X,Y=Y,-X
    if s.dreh: X=-X
    if k.get('um'): X,Y=-X,-Y
    if k.get('wappen'): m=wappen(X/(h/2),Y/(h/2))
    else:
        T=np.concatenate([np.pad(SCHRIFT[q],((0,0),(0,1))) for q in k['text']],1)[::-1]; z=h/7; i=np.floor(Y/z+3.5).astype(int); j=np.floor(X/z+T.shape[1]/2).astype(int); g=(i>=0)&(i<7)&(j>=0)&(j<T.shape[1]); m=np.zeros((H,W),bool); m[g]=T[i[g],j[g]]>0
    q=gleich(rau(rng,H,W,D*.7,D*.7,3)); m=(m&(q<.82))[...,None]*.86; return I*(1-m)+f*(I.mean(2,keepdims=True)/150*.4+.6)*m
def felder(rng,W,H,gx,gy):
    n=max(1,round(H/gy)); O=[]
    for i in range(n):
        a,b=H*i//n,H*(i+1)//n; m=max(1,round(W/(gx*rng.uniform(.8,1.3)))); X=[0]+sorted(int(W*(j+rng.uniform(-.2,.2))/m) for j in range(1,m))+[W]; O+=[(p,a,q,b) for p,q in zip(X,X[1:]) if q-p>2]
    return O
def rosttoene(rng,H,W,D): t=gleich(rau(rng,H,W,D*2.4,D*2.4,5))[...,None]; a,b,c_=A_((66,40,28)),A_((122,68,36)),A_((172,104,54)); return np.where(t<.5,a+(b-a)*t*2,b+(c_-b)*(t*2-1)).astype(np.float32)
def blech(s,H,W,D,rng,pos,col,feld,ab,niet):
    k=s.k; n1=rau(rng,H,W,D*5,D*5); n2=rau(rng,H,W,D*1.1,D*1.1,3); y=np.arange(H)[:,None]/D; x=np.arange(W)[None]/D
    L=np.ones((H,W,3),np.float32)*A_(col,np.float32)
    if 'zwei' in k: z0,f2=k['zwei']; L=np.where((pos[...,2]+.8*(n1-.5)<z0)[...,None],A_(FARBEN[f2],np.float32),L)       # Unterwasserschiff, zweite Farbe
    if 'band' in k:
        for a,b,f2 in k['band']: L[:,int(a*W):int(b*W)]=FARBEN[f2]
    L*=(.80+.40*n1)[...,None]; aus=np.clip((rau(rng,H,W,D*8,D*8,3)-.45)*2.2,0,.45)[...,None]; L=L*(1-aus)+(L.mean(2,keepdims=True)*.6+A_((190,170,132))*.42)*aus
    F=felder(rng,W,H,feld[0]*D,feld[1]*D) if feld else []
    for a,b,c_,d in F:
        q=rng.random(); L[b:d,a:c_]*=rng.uniform(.86,1.12)
        if q<k.get('flick',.07): L[b:d,a:c_]=A_(FARBEN[('zink','oliv','creme','braun','grau')[int(q*997)%5]])*rng.uniform(.8,1.)
    e=np.minimum(np.minimum(x,W/D-x),np.minimum(y,H/D-y)); q=gleich(n1*.45+n2*.55+.13*np.exp(-e/.4)); t=1-ab; m=np.clip((q-t)*22,0,1)[...,None]; R=rosttoene(rng,H,W,D)
    I=L*(1-m)+R*m; rand=((q>t-.035)&(q<=t+.005))[...,None]; I=np.where(rand,I*1.0+46,I)
    lauf=np.clip((gleich(rau(rng,H,W,D*7,D*.4,3))-.80)*4,0,.55)[...,None]; I=I*(1-lauf)+A_((92,54,32))*lauf
    if k.get('ril',0): w_=np.sin((y if k.get('rv') else x)*2*math.pi/k['ril']); I*=(.80+.30*w_)[...,None] if w_.shape==(H,W) else np.broadcast_to(.80+.30*w_,(H,W))[...,None]
    r=max(1,int(round(D*.10)))
    for a,b,c_,d in F:
        I[b:d,a:a+1]*=.42; I[b:b+1,a:c_]*=.42; I[b:d,min(W-1,a+1):a+2]*=1.22; I[min(H-1,b+1):b+2,a:c_]*=1.22
        if niet and D>6:
            g=max(4,int(D*.95)); o=int(D*.32)+1
            for yy in(b+o,d-o):
                for xx in range(a+o,c_-o,g): I[yy:yy+r,xx:xx+r]*=1.45; I[max(0,yy-1):yy,xx:xx+r]*=.6
            for xx in(a+o,c_-o):
                for yy in range(b+o,d-o,g): I[yy:yy+r,xx:xx+r]*=1.45; I[max(0,yy-1):yy,xx:xx+r]*=.6
    I*=(.90+.20*n2)[...,None]; kn=np.exp(-e/.13)[...,None]; return I*(1-.45*kn)
def erde(s,H,W,D,rng,pos):
    n=rau(rng,H,W,D*14,D*14,6); f=rau(rng,H,W,D*2,D*2,4); t=gleich(n)[...,None]; I=A_((150,122,80))*(1-t)+A_((190,162,112))*t; I=I*(.80+.4*f[...,None]); X,Y=pos[...,0],pos[...,1]
    oel=np.clip((gleich(rau(rng,H,W,D*6,D*6,4))-.94)*14,0,.55)[...,None]; I=I*(1-oel)+A_((58,46,36))*oel
    ros=np.clip((gleich(rau(rng,H,W,D*7,D*7,5))-.80)*2.5,0,.32)[...,None]; I=I*(1-ros)+A_((128,74,42))*ros
    for (x0,y0,x1,y1) in s.k.get('spur',()):          # Fahrspuren
        d=A_((x1-x0,y1-y0),float); L=np.linalg.norm(d); d/=L; a=(X-x0)*d[0]+(Y-y0)*d[1]; q=(Y-y0)*d[0]-(X-x0)*d[1]+.9*np.sin(a*.11+x0)
        for o in(-4.6,4.6): m=(np.clip(1.5-np.abs(q-o),0,1)*np.clip(np.minimum(a,L-a)/4,0,1)*(.5+.5*(np.sin(a*5)>-.2))*(.35+.8*f))[...,None]*.55; I=I*(1-m)+A_((104,82,54))*m
    K=rng.random((H,W)); I=np.where((K>.9965)[...,None],I*.5,np.where((K<.004)[...,None],I*1.35,I)); return I
def haldenbild(H,W,D,rng):
    """Oberflaeche eines Schrotthaufens: tausend verkeilte Stuecke, je Stueck eigene Farbe, dunkle Spalten"""
    I=np.ones((H,W,3),np.float32)*A_((40,30,24)); F=[FARBEN[k] for k in('braun','braun','mennige','stahl','zink','blau','oliv','orange','weiss','gelb','rot','tuerkis','marine')]; R=rosttoene(rng,H,W,D)
    for i in range(int(H*W/(D*D)*1.5)):
        l,b=rng.uniform(.8,4.2)*D/2,rng.uniform(.3,1.6)*D/2; a=rng.uniform(0,math.pi); x,y=rng.uniform(0,W),rng.uniform(0,H); r=int(l+b)+1; x0,x1,y0,y1=max(0,int(x)-r),min(W,int(x)+r),max(0,int(y)-r),min(H,int(y)+r)
        if x1-x0<2 or y1-y0<2: continue
        yy,xx=np.mgrid[y0:y1,x0:x1]; u=(xx-x)*math.cos(a)+(yy-y)*math.sin(a); v=-(xx-x)*math.sin(a)+(yy-y)*math.cos(a); m=(np.abs(u)<l)&(np.abs(v)<b); sch=(np.abs(u)<l+1.5)&(np.abs(v+1.5)<b+1.5); J=I[y0:y1,x0:x1]; J[sch&~m]*=.42; g=rng.uniform(.6,1.15)*(.75+.5*(v[m]/b*.5+.5)); w_=rng.uniform(0,1)**.6; J[m]=(A_(F[rng.integers(len(F))])*(1-w_)+R[y0:y1,x0:x1][m]*w_)*g[:,None]
    return I
def male(s,H,W,D,rng,pos,nor):
    st,k=s.stil,s.k; n1=lambda c_=2.5,o=4:rau(rng,H,W,D*c_,D*c_,o)[...,None]; x=np.arange(W)[None]/max(1,W-1)*np.ones((H,1)); y=np.arange(H)[:,None]/max(1,H-1)*np.ones((1,W)); c=lambda *f:np.ones((H,W,3),np.float32)*A_(f,np.float32)
    if st in STANDARD:
        f,feld,ab,ni=STANDARD[st]; f=k.get('farbe',f); kk=dict(cont=1.15,well=.62); 
        if st in kk and 'ril' not in k: s.k=k={**k,'ril':kk[st]}
        I=blech(s,H,W,D,rng,pos,FARBEN[f] if isinstance(f,str) else f,k.get('feld',feld),k.get('ab',ab),ni)
    elif st=='team': q=gleich(rau(rng,H,W,D*2.5,D*2.5,4))[...,None]; I=c(226,226,226)*(.80+.26*n1(4)); m=np.clip((q-.90)*16,0,.6); I=I*(1-m)+A_((92,92,92))*m; I*=(.90+.1*np.sin(np.arange(W)*2*math.pi/(D*k.get('ril',1e9)+1e-9)))[None,:,None] if 'ril' in k else 1; I=stempel(I,s,H,W,D,rng); I=np.repeat(I.mean(2,keepdims=True),3,2); return I
    elif st=='erde': I=erde(s,H,W,D,rng,pos)
    elif st=='halde': I=haldenbild(H,W,D,rng)
    elif st=='beton':
        I=c(156,148,132)*(.72+.5*n1(4,5)); g=n1(1,3); I*=.86+.28*g; m=np.clip((n1(3,5)-.60)*9,0,.6); I=I*(1-m)+A_((108,96,80))*m; q=rau(rng,H,W,D*3,D*3,5); ri=np.abs(q-.5)<.006; I[ri]*=.4; l=np.clip((rau(rng,H,W,D*5,D*.3,3)-.62)*5,0,.5)[...,None]; I=I*(1-l)+A_((116,70,42))*l
    elif st=='reifen':      # u quer ueber die Laufflaeche, v um die Achse
        I=c(52,49,46)*(.7+.6*n1(1.2,3)); z=max(6,round(H/max(3,D*.55))); a=(np.arange(H)*z/H)%1; mi=np.abs(x-.5)<.24; I=np.where((mi&(np.where(x<.5,a[:,None],(a[:,None]+.5)%1)<.34))[...,None],I*.45,I); I=np.where((np.abs(np.abs(x-.5)-.36)<.02)[...,None],I*1.6,I); m=np.clip((n1(3)-.5)*3,0,.6); I=I*(1-m)+A_((146,118,80))*m*.8
    elif st=='felge': I=c(128,120,108)*(.65+.6*n1(1,3)); a=(y*5)%1; I=np.where(((x>.35)&(x<.72)&(np.abs(a-.5)<.30))[...,None],A_((30,26,24)),I); I[:,x[0]>.9]*=.55; I=np.where((x<.2)[...,None],A_((110,66,40)),I)
    elif st=='holz':
        g=max(3,int(D*k.get('brett',1.1))); q=np.arange(H)//g; to=rng.uniform(.70,1.15,q.max()+1)[q]; I=c(150,118,78)*to[:,None,None]*(.78+.42*rau(rng,H,W,D*.35,D*4,4)[...,None]); I[np.arange(H)%g<max(1,g//8)]*=.32; m=np.clip((n1(3)-.55)*4,0,.5); I=I*(1-m)+A_((112,100,84))*m
    elif st=='tuch':
        F=k.get('farben',('rot','creme')); b=k.get('bahn',3.2)*D; q=((np.arange(W)//b).astype(int)%len(F)); I=np.stack([A_(FARBEN[f],np.float32) for f in F])[q][None]*np.ones((H,1,1)); I=I*(.72+.42*n1(5))*(.90+.2*rau(rng,H,W,D*.25,D*.25,2)[...,None]); fa=rau(rng,H,W,D*7,D*1.6,3)[...,None]; I*=.74+.52*fa
        for _ in range(int(H*W/(D*D)*.022)+(H*W>400*D)):      # Flicken
            b_,h_=int(rng.uniform(1,2.6)*D),int(rng.uniform(1,2.2)*D)
            if b_<W-4 and h_<H-4: a,d=rng.integers(1,W-b_-1),rng.integers(1,H-h_-1); J=I[d:d+h_,a:a+b_]; J[:]=J.mean(2,keepdims=True)*.5+A_(FARBEN[('braun','oliv','creme','blau','grau')[rng.integers(5)]])*.55; J[[0,-1]]*=.5; J[:,[0,-1]]*=.5
        ab=k.get('saum',.35); m=np.minimum(np.minimum(x*W,(1-x)*W),np.minimum(y*H,(1-y)*H))/D<ab; I[m]*=.66; lo=(gleich(rau(rng,H,W,D*1.2,D*1.2,3))>.992); I[lo]=(34,26,22)
        m=np.clip((n1(4)-.55)*3,0,.4); I=I*(1-m)+A_((150,126,88))*m
    elif st=='glas': I=c(44,56,58)*(.6+.7*n1(2)); s_=np.clip(1-np.abs(((x*W+y*H)/D/6)%1-.5)*5,0,1)[...,None]; I+=A_((70,80,78))*s_*.55; e=np.minimum(np.minimum(x*W,(1-x)*W),np.minimum(y*H,(1-y)*H))/D; I=np.where((e<k.get('rahmen',.3))[...,None],A_(FARBEN[k.get('farbe','stahl')])*.8,I); m=np.clip((n1(3)-.5)*3,0,.6); I=I*(1-m)+A_((140,116,82))*m
    elif st=='schwarz': I=c(24,20,18)*(.7+.6*n1())
    elif st=='innen': I=c(84,82,70)*(.55+.6*n1(3)); q=np.arange(W)%max(4,int(D*3))<max(1,int(D*.35)); I[:,q]*=1.35; I[np.arange(H)%max(4,int(D*4))<1]*=.5
    elif st=='seil': I=c(74,66,56)*(.7+.6*n1(.5,2))
    elif st=='glut': I=c(255,140,40)*(.5+.9*n1(1,3)); I=np.minimum(I+A_((0,60,30))*np.clip((n1(.8,3)-.5)*5,0,1),255)
    elif st=='lampe': f=A_(k.get('licht',(255,214,130)),np.float32); I=c(1,1,1)*f*(.85+.2*n1(1,2))
    elif st=='sack':
        h_=max(4,D*1.15); b=h_*2.1; yy,xx=np.mgrid[:H,:W]; z=(yy//h_).astype(int); u=np.abs((yy%h_)/h_-.5)*2; q=(xx+(z%2)*b/2); v=np.abs((q%b)/b-.5)*2; I=c(178,152,106)*(1.10-.62*np.maximum(u**3,v**6))[...,None]*(.84+.3*((z*7+(q//b).astype(int)*13)%5)/4)[...,None]*(.78+.4*n1(.8,3))
    elif st=='warn': t=np.floor((np.arange(H)[:,None]+np.arange(W)[None])/(D*k.get('breit',1.4)))%2; I=np.where(t[...,None],A_((212,164,44)),A_((38,34,30)))*(.62+.6*n1(3)); m=np.clip((gleich(n1(1.4)[...,0])-.72)*9,0,1)[...,None]; I=I*(1-m)+rosttoene(rng,H,W,D)*m
    elif st=='gitter': g=max(3,D*.55); yy,xx=np.mgrid[:H,:W]; m=(((xx+yy)%g)<g*.3)|(((xx-yy)%g)<g*.3); I=np.where(m[...,None],A_((126,104,82)),A_((30,25,22)))*(.7+.5*n1(3))
    elif st=='motor':
        I=c(66,58,52)*(.6+.8*n1(.8,3))
        for a,b,p,q in felder(rng,W,H,D*1.3,D*1.): I[b:q,a:p]*=rng.uniform(.6,1.9); I[b:q,a:a+1]*=.4; I[b:b+1,a:p]*=.4
        m=np.clip((n1(2)-.5)*4,0,.7); I=I*(1-m)+A_((122,70,40))*m
    elif st=='rohrmund': I=np.where((x<.62)[...,None],A_((16,14,13)),A_((112,106,98)))*(.8+.4*n1(1))
    elif st=='karte': I=c(206,190,146)*(.8+.3*n1(2)); q=np.abs(rau(rng,H,W,D*2,D*2,4)-.5)<.02; I[q]=(110,70,44); I[(np.abs(x-.3)<.03)&(np.abs(y-.4)<.05)]=(190,30,20); I[(np.abs(x-.7)<.03)&(np.abs(y-.6)<.05)]=(190,30,20)
    elif st=='schirm': I=c(30,90,64)*(.7+.5*n1(1)); I[np.arange(H)%3==0]*=.6; r=np.hypot(x-.5,y-.5); I[np.abs(r-.35)<.03]=(120,255,170)
    else: raise ValueError('unbekannte Oberflaeche '+st)
    return stempel(I,s,H,W,D,rng)
LEUCHT=('glut','lampe','schirm')
def wetter(I,s,H,W,D,rng,pos,nor,ao,schaden,schnee,geteilt):
    if s.stil in LEUCHT: return I
    nz=nor[...,2]; n=rau(rng,H,W,D*3,D*3,4); boden=s.stil=='erde'
    if not boden and s.stil!='team':          # Sand: am Fuss angeweht, auf waagrechten Flaechen liegengeblieben
        m=np.clip((nz-.55)*2,0,1)*np.clip((n-.40)*2.4,0,.42)
        if not geteilt: m=np.maximum(m,np.clip(1-pos[...,2]/5,0,1)*(.30+.6*n)*.8)
        m=m[...,None]; I=I*(1-m)+A_((184,154,106))*m
    if schaden and s.stil!='team':
        a=rau(rng,H,W,D*(17 if boden else 9),D*(17 if boden else 9),3)*.80+rau(rng,H,W,D*1.6,D*1.6,4)*.20; q=gleich(a); an_=(.42 if boden else .52)*schaden; m=np.clip((q-(1-an_))*2.6,0,1)[...,None]**1.2*(.62 if boden else .80); r=np.clip(1-np.abs(q-(1-an_)+.02)*9,0,1)[...,None]*.35*(not boden); I=I*(1-r)+A_((138,72,34))*r; I=I*(1-m)+A_((26,22,20))*m
        for _ in range(int(H*W/(D*D)*(.010 if boden else .10))):
            y,x=int(rng.integers(0,H)),int(rng.integers(0,W)); R=D*rng.uniform(.10,.28)*(3 if boden else 1); w_=int(R*2)+1; o=np.s_[max(0,y-w_):y+w_+1,max(0,x-w_):x+w_+1]; yy,xx=np.mgrid[o[0].start:min(H,o[0].stop),o[1].start:min(W,o[1].stop)]; r_=np.hypot(yy-y,xx-x); J=I[o]; J*=1-.8*np.clip(1.7-r_/R,0,1)[...,None]; J[(r_>=R*1.05)&(r_<R*1.45)]*=1.0 if boden else 1.6
    if schnee:
        k=np.clip((nz-.28)*2.4,0,1); q=gleich(rau(rng,H,W,D*4,D*4,4))
        k=k*np.clip((q-(.24 if boden else .12))*5,.10,1)*.95+np.clip(.2-np.abs(nz),0,1)*np.clip((q-.8)*4,0,1); k=np.clip(k,0,.95)*(.55 if s.stil=='team' else 1); k=k[...,None]*(1-.25*bool(schaden)); I=I*(1-k)+A_((222,228,238))*(.88+.14*n[...,None])*k
    return I*ao[...,None]*(.86+.14*np.clip(nz,-.5,1))[...,None]
# ---------------------------------------------------------------- Hoehenbild fuer Kontaktschatten
def bilin(P,H,W,UV):
    """Werte P (a,b,n) auf H*W Bildpunkte bringen; UV wie im Stueck: u nur von i, v nur von j abhaengig"""
    a,b=P.shape[:2]; u=UV[:,0,0]; v=UV[0,:,1]; x=(np.arange(W)+.5)/W; y=(np.arange(H)+.5)/H; i=np.clip(np.searchsorted(u,x,'right')-1,0,a-2); j=np.clip(np.searchsorted(v,y,'right')-1,0,b-2); fu=np.clip((x-u[i])/np.maximum(u[i+1]-u[i],1e-9),0,1)[None,:,None]; fv=np.clip((y-v[j])/np.maximum(v[j+1]-v[j],1e-9),0,1)[:,None,None]
    P=P.astype(np.float32); Q=P.transpose(1,0,2); A,B=Q[j],Q[j+1]; return ((A[:,i]*(1-fu)+A[:,i+1]*fu)*(1-fv)+(B[:,i]*(1-fu)+B[:,i+1]*fu)*fv).astype(np.float32)
class Hoehe:
    def __init__(h,S,r=.5):
        al=np.concatenate([s.P.reshape(-1,3) for s in S]); h.o=al[:,:2].min(0)-12; h.r=r; n=((al[:,:2].max(0)+12-h.o)/r).astype(int)+2; h.Z=np.zeros(n[0]*n[1],np.float32); h.n=n
        for s in S:
            if min(s.gr)<2.4 and s.P[...,2].min()>6: continue       # Gestaenge hoch oben wirft hier keinen Schatten
            Q=bilin(s.P,max(2,int(s.gr[1]/r*1.6)+1),max(2,int(s.gr[0]/r*1.6)+1),s.UV).reshape(-1,3); i=((Q[:,:2]-h.o)/r).astype(int); np.maximum.at(h.Z,i[:,0]*n[1]+i[:,1],Q[:,2])
    def __call__(h,x,y): i=np.clip(((x-h.o[0])/h.r).astype(int),0,h.n[0]-1); j=np.clip(((y-h.o[1])/h.r).astype(int),0,h.n[1]-1); return h.Z[i*h.n[1]+j]
    def ao(h,pos,nor):
        x,y,z=(pos[...,i]+nor[...,i]*.7 for i in range(3)); s=np.zeros(x.shape,np.float32); g=np.zeros_like(s)
        for a in range(8):
            dx,dy=math.cos(a*math.pi/4+.3),math.sin(a*math.pi/4+.3); w=np.clip(nor[...,0]*dx+nor[...,1]*dy+nor[...,2]*.8+.25,0,1); m=np.zeros_like(s)
            for t in(1.4,3.5,8.5): m=np.maximum(m,np.clip((h(x+dx*t,y+dy*t)-z)/t,0,2.2)/2.2)
            s+=w*np.sqrt(m); g+=w
        d=np.where(h(x,y)>z+2.5,.84,1.); return (np.clip(1-.54*s/np.maximum(g,1e-3),.48,1)*d).astype(np.float32)
# ---------------------------------------------------------------- Textur packen und backen
def schluessel(s):
    if s.k.get('eigen') or s.gr[0]*s.gr[1]>70 or s.k.get('boden'): return None
    n=s.N; a,b=n.shape[:2]; r=lambda g:round(math.log(max(g,.15))/math.log(1.35)); return (s.stil,repr(sorted((k,v) for k,v in s.k.items())),r(s.gr[0]),r(s.gr[1]),a,b if b>2 else 2,tuple(int(round(float(n[i,j,2])*1.4)) for i,j in((0,0),(0,b//2),(a-1,b//4),(a-1,3*b//4))),s.dreh,round(s.dichte,2))
def einteilen(S,spiel=3):
    """-> [(Stueck, Gruppe)]; Gruppen teilen sich ein Bild"""
    G={}; L=[]; z={}
    for s in S:
        k=schluessel(s); k=('x',len(L)) if k is None else k+(z.setdefault(k,0)%spiel,); z[k[:-1]]=z.get(k[:-1],0)+1 if k[0]!='x' else 0
        if k not in G: G[k]=len(L); L.append(s)
        s.gruppe=G[k]
    return L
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
    def __init__(q,S,G,rand=2):
        q.G=G; q.r=rand; q.L=einteilen(S); q.S=S; lo,hi=1.5,60.
        q.geteilt=np.bincount([s.gruppe for s in S],minlength=len(q.L))>1
        m=lambda D:[(max(4,int(s.gr[0]*D*s.dichte*(.45 if s.k.get('boden') else 1))),max(4,int(s.gr[1]*D*s.dichte*(.45 if s.k.get('boden') else 1)))) for s in q.L]
        def p(D): a=m(D); P=packen([(max(b),min(b)) for b in a],G,rand); return P and (a,P)
        for _ in range(16):
            D=(lo+hi)/2; lo,hi=(D,hi) if p(D) else (lo,D)
        q.D=lo; q.m,q.P=p(lo)
        for s in S:
            b,h=q.m[s.gruppe]; T=np.clip(s.UV*(b,h),.5,(b-.5,h-.5)); T=T[...,::-1] if h>b else T; s.T=(T+q.P[s.gruppe])/G
    def male(q,seed,schaden=0,schnee=0,hoehe=None):
        B=np.zeros((q.G,q.G,3),np.uint8); r=q.r
        for i,(s,(b,h),(x,y)) in enumerate(zip(q.L,q.m,q.P)):
            D=q.D*s.dichte*(.45 if s.k.get('boden') else 1); rng=np.random.default_rng(seed*1000+i); pos=bilin(s.P,h,b,s.UV); nor=bilin(s.N,h,b,s.UV); I=male(s,h,b,D,rng,pos,nor)
            ao=np.ones((h,b),np.float32)
            if hoehe is not None and not(q.geteilt[i]):
                f=3 if min(b,h)>12 else 1; a=hoehe.ao(pos[::f,::f],nor[::f,::f]); yy=np.minimum(np.arange(h)/f,a.shape[0]-1); xx=np.minimum(np.arange(b)/f,a.shape[1]-1); i0,j0=yy.astype(int),xx.astype(int); i1,j1=np.minimum(i0+1,a.shape[0]-1),np.minimum(j0+1,a.shape[1]-1); fy=(yy-i0)[:,None]; fx=(xx-j0)[None]; ao=(a[i0][:,j0]*(1-fx)+a[i0][:,j1]*fx)*(1-fy)+(a[i1][:,j0]*(1-fx)+a[i1][:,j1]*fx)*fy
            I=np.clip(wetter(I,s,h,b,D,rng,pos,nor,ao,schaden,schnee,q.geteilt[i])*1.10,0,255).astype(np.uint8); I=np.pad(I,((r,r),(r,r),(0,0)),mode='edge'); I=I.transpose(1,0,2) if h>b else I; B[y-r:y-r+I.shape[0],x-r:x-r+I.shape[1]]=I
        return B
_g={}
def gitterdreiecke(a,b,d):
    if (a,b,d) not in _g:
        i,j=np.meshgrid(np.arange(a-1),np.arange(b-1),indexing='ij'); o=(i*b+j).ravel(); p,q,r,t=o,o+b,o+b+1,o+1; F=np.concatenate([np.stack([p,q,r],1),np.stack([p,r,t],1)]); _g[a,b,d]=F[:,[0,2,1]] if d else F
    return _g[a,b,d]
def netz(S):
    V,N,T,F=[],[],[],[]; o=0
    for s in S:
        a,b=s.P.shape[:2]; f=gitterdreiecke(a,b,s.dreh); P=s.P.reshape(-1,3); U=s.T.reshape(-1,2); n=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]); l=np.linalg.norm(n,axis=1); g=l>1e-5; f=f[g]
        if not len(f): continue
        if s.glatt: k,f=np.unique(f,return_inverse=True); f=f.reshape(-1,3); V.append(P[k]); N.append(s.N.reshape(-1,3)[k]); T.append(U[k]); F.append(f+o); o+=len(k)
        else: V.append(P[f].reshape(-1,3)); N.append(np.repeat(n[g]/l[g][:,None],3,0)); T.append(U[f].reshape(-1,2)); F.append(np.arange(3*len(f)).reshape(-1,3)+o); o+=3*len(f)
    return np.concatenate(V),np.concatenate(N),np.concatenate(T),np.concatenate(F)
