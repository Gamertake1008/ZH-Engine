"""Chinesische Soldaten: Koerper, Gesicht, Kleidung und Ausruestung auf den Skeletten der Originale.

Vorbild ist die Volksbefreiungsarmee: Pixeltarnung Typ 07, Helm QGF-03, rote Kragenspiegel, Schirmmuetze mit rotem Band, Stern
mit goldenem Rand. Alles ist fuer China gezeichnet (nichts von der GLA); aus gla_inf kommt nur quelle.py, das Lesen der EA-Dateien.
Die Figur entsteht in der Ruhestellung des Skeletts (Arme zur Seite). Jede Punktreihe haengt an genau einem Knochen, wie im Spiel.
Koordinaten: x vorn, y links, z oben. Waffen: x zum Lauf, z nach oben, Ursprung am Waffenknochen.
"""
import os,sys,struct
from stil import *; import stil
_g=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../gla_inf')); sys.path.append(_g)
import quelle
from quelle import skelett,welt,lokal,w,lies,index
sys.path.remove(_g) if _g in sys.path else None
def animation(n):
    """wie quelle.animation, dazu die gepackten Bewegungen Chinas (Zeitmarken)"""
    for q in w.parse(lies(n+'.w3d')):
        if q.type!=w.COMPRESSED_ANIMATION: continue
        F,=struct.unpack_from('<I',[k for k in q.children if k.type==0x281][0].data,36); K={}
        for k in q.children:
            if k.type!=0x282: continue
            m,pi,vl,art=struct.unpack_from('<IHBB',k.data,0); D=np.frombuffer(k.data,'<u4',m*(vl+1),8).reshape(m,vl+1); t=(D[:,0]&0x7fffffff).astype(int); W=D[:,1:].copy().view('<f4').astype(float); X=np.zeros((F,vl))
            for f in range(F):
                i=max(0,np.searchsorted(t,f,'right')-1); j=min(i+1,m-1); a=0 if t[j]==t[i] or D[j,0]>>31 else (f-t[i])/(t[j]-t[i]); e=W[j] if vl<4 or W[i]@W[j]>=0 else -W[j]; X[f]=W[i]*(1-a)+e*a
                if vl==4: X[f]/=np.linalg.norm(X[f])
            K.setdefault(pi,{})[art]=(0,X)
        return F,30,K
    return quelle.animation(n)

# ---------------------------------------------------------------- Stoffe
STOFF=dict(    # je Fassung: Rock, Hose, Gurt, Stiefel, Helm, Handschuh, Abzeichen
 C=dict(rock=(108,136,70),hose=(108,136,70),gurt=(84,92,54),stiefel=(44,38,34),helm=(92,118,58),hand=(54,56,42),zier=(214,34,24)),
 P=dict(rock=(136,146,154),hose=(120,130,140),gurt=(62,66,70),stiefel=(36,37,40),helm=(150,158,164),hand=(46,48,52),zier=(240,122,24)),
 I=dict(rock=(190,162,104),hose=(190,162,104),gurt=(118,84,48),stiefel=(104,72,44),helm=(178,150,94),hand=(110,80,50),zier=(208,34,22)),
 N=dict(rock=(212,216,208),hose=(212,216,208),gurt=(70,74,78),stiefel=(48,52,56),helm=(228,230,220),hand=(56,60,64),zier=(244,196,30)))
PIXEL=dict(C=((58,84,42),(150,140,88),(38,40,30)),P=((92,102,112),(178,186,190),(52,58,66)),I=((138,102,58),(218,196,142),(84,62,40)),N=((184,190,184),(150,158,156),(232,234,228)))     # Typ 07: dunkel, hell, tiefe Tupfen
ROT=(206,30,20); GOLD=(240,190,66)
def _grund(rng,H,B,D): return rauschen(rng,H,B,D*1.5)[...,None],rauschen(rng,H,B,max(3,D*.28),3)[...,None]
class Stoff:                                           # kleiner Traeger fuer _farbe
    def __init__(s,f): s.k={'farbe':f}
def _farbe(st,sonst):
    f=st.k.get('farbe',sonst); return c(STOFF[stil.A][f] if isinstance(f,str) else f,float)
def _rand(st,H,B,D,maske,I,hell=1.35,tief=.55,breit=.13):
    t=max(2,int(D*breit)); d=kantenweite(st,maske,t); return np.where(d<=0,I*tief,np.where(d<=1.01/t*max(1,t//2),I*hell+8,I))
def pixel(I,pos,fein=6.0):
    """Pixeltarnung: Flecken aus drei Wellen, auf ein Wuerfelgitter gerundet, damit Kanten eckig sind und ueber Naehte laufen"""
    q=np.floor(pos*fein+1e-4)/fein; g=np.floor(pos*fein+1e-4).astype(int); streu=(((g[...,0]*73856093)^(g[...,1]*19349663)^(g[...,2]*83492791))&255)/255.
    s=lambda u,o:np.sin(q[...,0]*u+o)+np.sin(q[...,1]*u*1.23+o*2.3+q[...,2]*u*.5)+np.sin(q[...,2]*u*1.1+o*.6+q[...,0]*u*.45)+(streu-.5)*1.1
    for i,(u,o,gr) in enumerate(((2.0,1.1,.55),(2.5,3.9,.90),(3.3,6.4,1.35))): I=np.where((s(u,o)>gr)[...,None],c(PIXEL[stil.A][i],float),I)
    return I
def tuch(st,H,B,D,pos,nor,maske,rng):
    """Uniformstoff: Pixeltarnung, Falten quer zum Glied, Naehte"""
    n1,n2=_grund(rng,H,B,D); I=np.ones((H,B,3))*_farbe(st,'rock')
    if st.k.get('tarn',1) and 'farbe' not in st.k: I=pixel(I,pos)
    x=np.arange(B)[None,:]/max(1,D); y=np.arange(H)[:,None]/max(1,D); a=st.k.get('falten',1.)
    w_=np.sin(x*5.2+6.8*n1[...,0]+1.3*np.sin(y*1.9+n1[...,0]*3)); I*=(1+.16*a*w_)[...,None]; I*=(1-.45*a*np.clip(-w_-.55,0,1))[...,None]; I*=.86+.28*n2
    g=max(1,int(D*.035)); m=np.zeros((H,B),bool)      # Naht
    for q in st.k.get('naht',(.25,.75)): i=int(q*H); m[max(0,i-g):i+g]=1
    I[m]*=.62
    for q in st.k.get('saum',()): i=int(q*(B-1)); I[:,max(0,i-2*g):i+2*g]*=.58; I[:,max(0,i-4*g):max(0,i-2*g)]*=1.22
    for p,q,z in st.k.get('streif',()): e=slice(int(p*B),max(int(p*B)+2,int(q*B))); I[:,e]=_farbe(Stoff(z),z)*(.80+.30*n2[:,e])*(1+.12*w_[:,e,None])
    if 'biese' in st.k: i=int(.5*H); e=max(2,int(D*.10)); I[max(0,i-e):i+e]=_farbe(Stoff(st.k['biese']),'zier')*(.8+.3*n2[max(0,i-e):i+e])
    if 'knopf' in st.k:                                # Knopfleiste vorn: goldene Knoepfe
        yy=pos[...,1]; vorn=nor[...,0]>.3; I=np.where(((np.abs(yy)<.045)&vorn)[...,None],I*.5,I)
        for z in st.k['knopf']: I=np.where(((np.hypot(np.abs(yy)-st.k.get('reihe',.0),pos[...,2]-z)<.10)&vorn)[...,None],c(GOLD,float),I)
    k=np.clip((n1-.55)*4,0,1)*st.k.get('dreck',.26)*np.clip((3.6-pos[...,2:3])/3.6,.10,1); return I*(1-k)+c((92,74,48))*k
def teamtuch(st,H,B,D,pos,nor,maske,rng):
    n1,n2=_grund(rng,H,B,D); I=np.ones((H,B,3))*214.*(.80+.30*n2)*(.86+.22*np.sin(np.arange(B)*5./max(1,D)+n1[...,0]*6))[...,None]; return _rand(st,H,B,D,maske,I,1.12,.6)
def leder(st,H,B,D,pos,nor,maske,rng):
    n1,n2=_grund(rng,H,B,D); I=np.ones((H,B,3))*_farbe(st,'gurt')*(.70+.40*n1)*(.80+.40*n2); I=I+26*np.clip((n1-.58)*5,0,1); return _rand(st,H,B,D,maske,I,1.5,.5)
def tasche(st,H,B,D,pos,nor,maske,rng):
    """Taschenstoff mit Pixeltarnung und Steppnaht"""
    n1,n2=_grund(rng,H,B,D); I=pixel(np.ones((H,B,3))*_farbe(st,'rock'),pos)*.90*(.84+.30*n2); return _rand(st,H,B,D,maske,I,1.4,.42,.16)
def gurt(st,H,B,D,pos,nor,maske,rng):
    n1,n2=_grund(rng,H,B,D); y=np.linspace(0,1,H)[:,None,None] if H<=B else np.linspace(0,1,B)[None,:,None]; I=np.ones((H,B,3))*_farbe(st,'gurt')*(.80+.35*n2); I*=np.where(np.minimum(y,1-y)<.12,.60,1); L=np.arange(B)[None,:,None] if H<=B else np.arange(H)[:,None,None]; g=max(4,int(D*.22)); return np.where((np.abs(np.minimum(y,1-y)-.20)<.05)&(L%g<g*.55),I*1.55,I)
def haut(st,H,B,D,pos,nor,maske,rng):
    n1,n2=_grund(rng,H,B,D); return np.ones((H,B,3))*_farbe(st,(224,178,138))*(.86+.18*n1)*(.92+.12*n2)
def gesicht(st,H,B,D,pos,nor,maske,rng):
    """Kopf mit Gesicht, aus dem Ort am Kopf gemalt; k: o (Kopfpunkt), g (Groesse), haar, bart, frau, narbe"""
    k=st.k; o=c(k['o']); g=k.get('g',1.); n1,n2=_grund(rng,H,B,D); x,y,z=((pos-o)/g)[...,0],((pos-o)/g)[...,1],((pos-o)/g)[...,2]; vorn=nor[...,0]>.12; F=_farbe(st,(224,178,138)); I=np.ones((H,B,3))*F*(.90+.12*n1); ha=c(k.get('haar',(24,21,21)),float)
    def tupf(cy,cz,ry,rz,f,s=1.,weich=.35):
        nonlocal I
        d=np.hypot((y-cy)/ry,(z-cz)/rz); q=np.clip((1-d)/weich,0,1)*vorn*s; I=I*(1-q[...,None])+c(f,float)*q[...,None]
    dunkel=F*.60; rot=np.minimum(F*c((1.04,.82,.76)),255)
    for v in(1,-1):
        tupf(v*.44,.64,.26,.24,rot,.5,.9); tupf(v*.31,1.12,.27,.18,dunkel,.55,.8); tupf(v*.74,.72,.16,.55,dunkel,.5,.9)     # Wange, Lid, Schlaefe
        tupf(v*.31,1.08,.20,.075,(240,234,224)); tupf(v*.30,1.08,.085,.085,(36,24,18)); tupf(v*.31,1.155,.23,.032,(40,26,22)); tupf(v*.33,1.32,.25,.055 if not k.get('frau') else .036,ha,.95); tupf(v*.13,.70,.07,.05,F*.48,.9)
    tupf(0,.92,.10,.30,np.minimum(F*1.12,255),.6,.9); tupf(0,.34,.30,.065,(184,66,58) if k.get('frau') else (170,104,86)); tupf(0,.36,.28,.017,(78,36,32),.9); tupf(0,.22,.20,.06,dunkel,.5,.9)
    if k.get('bart')=='kurz': tupf(0,.50,.30,.05,ha,.9)
    if k.get('bart')=='stoppel': tupf(0,.25,.62,.42,F*.66,.45,.8)
    if k.get('narbe'): I[(np.abs((y+.34)+(z-1.0)*.28)<.035)&(np.abs(z-.95)<.42)&vorn]=(172,96,84)
    h=(z>1.62+.18*np.abs(y))|((x<.02)&(z>.42))|((np.abs(y)>.60)&(x<.28)&(z>1.0)); return np.where(h[...,None],ha*(.7+.9*n2),I)
def haar(st,H,B,D,pos,nor,maske,rng):
    n1,n2=_grund(rng,H,B,D); return np.ones((H,B,3))*_farbe(st,(26,23,25))*(.6+.9*np.abs(np.sin(np.arange(H)[:,None]*9./max(1,D)+n1[...,0]*4)))[...,None]*(.8+.4*n2)+10
def fell(st,H,B,D,pos,nor,maske,rng):
    n1,n2=_grund(rng,H,B,D); return np.ones((H,B,3))*_farbe(st,(112,84,58))*(.45+.55*n1+.55*n2)
def gummi(st,H,B,D,pos,nor,maske,rng):
    """Schutzanzug: Folie mit harten Glanzfalten, verklebte Naehte, Baender in Warnstreifen ('warn')"""
    n1,n2=_grund(rng,H,B,D); I=np.ones((H,B,3))*_farbe(st,'rock')*(.86+.16*n1); x=np.arange(B)[None,:]/max(1,D); y=np.arange(H)[:,None]/max(1,D); w_=np.sin(x*4.1+5*n1[...,0]+np.sin(y*2.3)*1.2); I*=(1+.08*w_)[...,None]; I=I+(190*np.clip(w_-.80,0,1))[...,None]; I=I*(1-.80*np.clip(-w_-.70,0,1)[...,None]); g=max(1,int(D*.06)); yy,xx=np.mgrid[:H,:B]
    for q in st.k.get('naht',(.25,.75)): i=int(q*H); I[max(0,i-g):i+g]=_farbe(Stoff(st.k.get('band','zier')),'zier')*(.8+.3*n2[max(0,i-g):i+g])
    for p,q,z in st.k.get('streif',()):
        e=slice(int(p*B),max(int(p*B)+2,int(q*B))); I[:,e]=np.where((((yy+xx)//max(3,int(D*.26)))%2==0)[:,e,None],c((246,198,28)),c((26,26,26)))*(.85+.2*n2[:,e]) if z=='warn' else _farbe(Stoff(z),z)*(.8+.3*n2[:,e])
    return I
def lack(st,H,B,D,pos,nor,maske,rng):
    """bemalter Stahl oder Kunststoff kleiner Teile: satte Farbe, Kratzer, blanke Kanten"""
    n1,n2=_grund(rng,H,B,D); I=np.ones((H,B,3))*_farbe(st,'helm')
    if st.k.get('tarn',0): I=pixel(I,pos,5.)
    I=I*(.84+.22*n1)*(.92+.12*n2)
    for _ in range(int(H*B/max(1,D*D)*.5)): y,x=int(rng.integers(0,H)),int(rng.integers(0,B)); l=max(3,int(D*rng.uniform(.1,.35))); I[y,x:x+l]=I[y,x:x+l]*.4+118
    for p,q,z in st.k.get('ring',()): e=slice(int(p*B),max(int(p*B)+2,int(q*B))); I[:,e]=_farbe(Stoff(z),z)*(.82+.25*n2[:,e])
    return _rand(st,H,B,D,maske,I,1.45,.52,.10)
def waffe(st,H,B,D,pos,nor,maske,rng):
    """bruenierter Stahl und schwarzer Kunststoff: Rillen, blanke Kanten"""
    n1,n2=_grund(rng,H,B,D); I=np.ones((H,B,3))*_farbe(st,(84,90,98))*(.78+.34*n2); g=max(4,int(D*.36))
    if st.k.get('rillen'): I*=np.where((np.arange(B)%g<g*.42)[None,:,None],.45,1.12)
    y=np.linspace(0,1,H)[:,None,None]; I*=.80+.55*np.exp(-((y-.30)/.16)**2) if st.zu else 1.
    return _rand(st,H,B,D,maske,I,1.75,.5,.12)
def leuchtglas(st,H,B,D,pos,nor,maske,rng):
    n1,n2=_grund(rng,H,B,D); I=np.ones((H,B,3))*_farbe(st,URAN)*(.62+.6*n1); y=np.linspace(0,1,H)[:,None,None]; return I+c((150,150,150))*np.exp(-((y-.35)/.10)**2)*.6
def visier(st,H,B,D,pos,nor,maske,rng):
    n1,n2=_grund(rng,H,B,D); I=np.ones((H,B,3))*_farbe(st,(34,40,48))*(.8+.4*n1); q=(np.arange(B)[None,:]/max(1,B)+np.arange(H)[:,None]/max(1,H)); return I+(130*np.clip(1-np.abs(q-.8)/.10,0,1)+70*np.clip(1-np.abs(q-1.15)/.05,0,1))[...,None]
def fahne(st,H,B,D,pos,nor,maske,rng):
    """rotes Tuch, goldener Rand, grosser Stern und vier kleine"""
    n1,n2=_grund(rng,H,B,D); I=np.ones((H,B,3))*c(ROT)*(.84+.26*n1); I*=(.88+.18*np.sin(np.arange(B)*2.2/max(1,D)))[None,:,None]; yy,xx=np.mgrid[:H,:B]; r=np.minimum(np.minimum(xx,B-1-xx),np.minimum(yy,H-1-yy)); m=min(H,B); I=np.where((r<max(2,int(m*.04)))[...,None],c(GOLD)*(.85+.25*n2),I)
    for cy,cx,s in st.k.get('sterne',((.30,.28,.22),(.14,.48,.075),(.27,.57,.075),(.42,.57,.075),(.55,.48,.075))): dy,dx=yy-cy*H,xx-cx*B; I=np.where(stil._stern(np.hypot(dy,dx)/(s*m),np.arctan2(dx,dy)+math.pi,1.)[...,None],c((252,210,72)),I)
    return I
def zeichen(st,H,B,D,pos,nor,maske,rng):
    """Scheibe: roter Stern mit goldenem Rand auf dem Stoff ('grund')"""
    r,a=stil._polar(H,B); n1,n2=_grund(rng,H,B,D); I=np.ones((H,B,3))*_farbe(Stoff(st.k.get('grund','helm')),'helm'); I=np.where(stil._stern(r,a,1.0,innen=.46)[...,None],c(GOLD,float),I); return np.where(stil._stern(r,a,.72,innen=.44)[...,None],c((212,24,18)),I)*(.88+.2*n2)
def spiegel(st,H,B,D,pos,nor,maske,rng):
    """roter Kragenspiegel oder Schulterstueck mit goldenem Rand und Mittelstreif"""
    n1,n2=_grund(rng,H,B,D); I=np.ones((H,B,3))*c((214,28,20))*(.88+.2*n2); x=np.linspace(0,1,B)[None,:,None]; y=np.linspace(0,1,H)[:,None,None]; r=np.minimum(np.minimum(x,1-x),np.minimum(y,1-y)); return np.where((r<.13)|((np.abs((y if H<B else x)-.5)<.07)&(r>.2)),c(GOLD)*(.9+.2*n2),I)
def schuppen(st,H,B,D,pos,nor,maske,rng):
    """Drachenschuppen: versetzte Boegen mit goldenem Rand"""
    n1,n2=_grund(rng,H,B,D); g=max(6,int(D*st.k.get('weite',.42))); yy,xx=np.mgrid[:H,:B]; z=xx//(g//2+1); u=((yy+(z%2)*g/2)%g)/g-.5; v=(xx%(g//2+1))/(g/2+1); r=np.hypot(u*1.15,v*.62); I=np.ones((H,B,3))*_farbe(st,(190,28,20))*(1.18-.75*v)[...,None]*(.84+.26*n2); return _rand(st,H,B,D,maske,np.where((np.abs(r-.50)<.075)[...,None],c(GOLD)*(.85+.25*n2),np.where((r>.575)[...,None],I*.55,I)),1.2,.5)
def tiger(st,H,B,D,pos,nor,maske,rng):
    """Tigerstreifen auf rotem Grund"""
    n1,n2=_grund(rng,H,B,D); s=np.sin(pos[...,2]*4.6+1.5*np.sin(pos[...,1]*2.3+pos[...,0]*1.1)+2.6*(n1[...,0]-.5)+np.abs(pos[...,1])*1.7); br=.52+.30*np.sin(pos[...,1]*3.1+pos[...,2]*.9); I=np.ones((H,B,3))*_farbe(st,(214,44,24))*(.84+.26*n2); I=np.where((s>br)[...,None],c((26,22,22)),I); return np.where((np.abs(s-br)<.12)[...,None],c((244,150,50)),I)
def schild(st,H,B,D,pos,nor,maske,rng):
    """Schildflaeche: Tarnstahl, roter Balken, grosser Stern mit goldenem Rand"""
    I=lack(st,H,B,D,pos,nor,maske,rng); n1,n2=_grund(rng,H,B,D); y=(np.arange(H)[:,None]/max(1,H-1)-.5)*st.k['hb'][1]*np.ones((1,B)); z=(np.arange(B)[None,:]/max(1,B-1)-.5)*st.k['hb'][0]*np.ones((H,1)); q=np.abs(z); I=np.where((q<.86)[...,None],c(GOLD),I); I=np.where((q<.76)[...,None],c((204,28,20))*(.85+.25*n1),I); r=np.hypot(y,z); a=np.arctan2(y,z)+math.pi*st.k.get('kopf',0); I=np.where(stil._stern(r/.82,a,1.)[...,None],c((252,208,70)),I); return I
stil.EXTRA.update({'uni':tuch,'teamtuch':teamtuch,'leder':leder,'tasche':tasche,'gurt':gurt,'haut':haut,'gesicht':gesicht,'haar':haar,'fell':fell,'gummi':gummi,'lack':lack,'waffe':waffe,'leuchtglas':leuchtglas,'visier':visier,'fahne':fahne,'zeichen':zeichen,'spiegel':spiegel,'schuppen':schuppen,'tiger':tiger,'schild':schild})
TEAM=('team','teamtuch')

# ---------------------------------------------------------------- Formen
def loft(Z,stoff,n=12,**k):
    """Schlauch aus Querschnitten (Mitte, e1, e2, r1 vorn, r1 hinten, r2, Rundung, Knochen)"""
    a=np.linspace(0,2*math.pi,n+1); G=[]
    for m,e1,e2,rv,rh,r2,p,_ in Z: f=lambda t:np.sign(t)*np.abs(t)**(2/p); co,si=f(np.cos(a)),f(np.sin(a)); G.append([c(m)+c(e1)*(rv if u>0 else rh)*u+c(e2)*r2*v for u,v in zip(co,si)])
    s=Stueck(G,stoff,'aussen',zu=True,**k); s.K=[z[7] for z in Z]; return s
def saeule(Z,stoff,kn=None,n=14,p=2.3,**k):
    """senkrechter Schlauch: (z, x, y, vorn, hinten, seitlich[, Knochen[, Rundung]])"""
    return loft([((q[1],q[2],q[0]),(1,0,0),(0,1,0),q[3],q[4],q[5],q[7] if len(q)>7 else p,q[6] if len(q)>6 else kn) for q in Z],stoff,n,**k)
def kugel(m,r,stoff,n=12,h=6,von=-90,bis=90,**k):
    """Ellipsoid; r = Zahl, (x,y,z) oder (vorn,hinten,y,z)"""
    r=[r]*3 if np.ndim(r)==0 else list(r); v,hi,b,o=(r[0],r[0],r[1],r[2]) if len(r)==3 else r; Z=[]
    for t in np.linspace(von,bis,h+1): q=math.radians(t); C=math.cos(q)+1e-4; Z.append((m[2]+o*math.sin(q),m[0],m[1],v*C,hi*C,b*C,None,2.0))
    return saeule(Z,stoff,n=n,**k)
def matrix(dreh_=0,neig=0,roll=0):
    a,b,g=[math.radians(q) for q in(dreh_,neig,roll)]; X=np.array([[1,0,0],[0,math.cos(g),-math.sin(g)],[0,math.sin(g),math.cos(g)]]); Y=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]); Z=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]); return Z@Y@X
def bewege(S,t=(0,0,0),dreh_=0,neig=0,roll=0,R=None,g=1.):
    R=matrix(dreh_,neig,roll) if R is None else R
    for s in S: s.P=s.P@R.T*g+c(t,float); s.N=s.N@R.T; s.gr=tuple(q*g for q in s.gr)
    return S
def block(m,g,stoff,fase=.12,dreh_=0,neig=0,roll=0,**k):
    """Kasten mit gebrochenen Kanten, laengs x"""
    x,y,z=[q/2 for q in g]; f=min(fase,.45*min(g)); E=[(y-f,z),(y,z-f),(y,-z+f),(y-f,-z),(-y+f,-z),(-y,-z+f),(-y,z-f),(-y+f,z),(y-f,z)]
    G=[[(p,a*q,b*q) for a,b in E] for p,q in((-x,.86),(-x+f,1),(x-f,1),(x,.86))]; S=[Stueck(G,stoff,'aussen',zu=True,glatt=False,**k)]
    for v in(1,-1): S.append(Stueck([[(v*x,0,0)]*9,[(v*x,a*.86,b*.86) for a,b in E]],stoff,('dir',v,0,0),zu=True,glatt=False,**k))
    return bewege(S,m,dreh_,neig,roll)
def seil(P,r,stoff,n=6,**k):
    """Schlauch entlang eines Linienzugs"""
    P=c(P,float); G=[]
    for i,p in enumerate(P):
        d=P[min(i+1,len(P)-1)]-P[max(i-1,0)]; d/=np.linalg.norm(d); h=c((0,0,1.)) if abs(d[2])<.9 else c((1.,0,0)); e=np.cross(h,d); e/=np.linalg.norm(e); f=np.cross(d,e); G.append([p+r*(math.cos(a)*e+math.sin(a)*f) for a in np.linspace(0,2*math.pi,n+1)])
    return Stueck(G,stoff,'aussen',zu=True,**k)
def profil(U,y,stoff,cy=0,**k):
    """Platte aus einem Umriss in der x-z-Ebene (gegen den Uhrzeigersinn), Dicke y: Gehaeuse von Waffen"""
    U=c(U,float); m=U.mean(0); S=[Stueck([[(a,cy+v*y/2,b) for v in(-1,1)] for a,b in np.r_[U,U[:1]]],stoff,(m[0],cy,m[1]),glatt=False,**k)]
    n=len(U)
    for v in(1,-1): S.append(Stueck([[(U[i][0],cy+v*y/2,U[i][1]),(U[-1-i][0],cy+v*y/2,U[-1-i][1])] for i in range((n+1)//2)] if n%2==0 else [[(U[i][0],cy+v*y/2,U[i][1]),(U[(n-i)%n][0],cy+v*y/2,U[(n-i)%n][1])] for i in range((n+1)//2)],stoff,('dir',0,v,0),uv=('x','z'),glatt=False,**k))
    return S
def marke(o,ax,r,grund='helm',**k): return scheibe(o,ax,r,'zeichen',15,grund=grund,dichte=1.7,**k)

# ---------------------------------------------------------------- Mensch
WAFFE={'NICNSC_SKL':'BONE-GUN','NICNSC_F_SKL':'BONE-GUN','NIMSST_SKL':'BONE_GUN','NIOFCR_SKL':'BONE_GUN','AIHERO_SKL':'BONE_GUN','AIRNGR_SKL':'BONE-GUN'}
class Mensch:
    def __init__(s,skl,breit=1.,frau=False,haut=(224,178,138)):
        s.skl=skl; s.P=skelett(skl); s.M=welt(s.P); s.nm=[p['name'].upper() for p in s.P]; s.S=[]; s.b=breit; s.frau=frau; s.hautf=haut; s.verweis=[]; s.lang=False; s.g=.92 if frau else 1.
        def f(*t,ohne=()): return next((i for i,x in enumerate(s.nm) if any(q in x for q in t) and not any(q in x for q in ohne)),None)
        i=dict(BRUST=f('SPINE1'),BAUCH=f('SPINE',ohne=('SPINE1',)),KOPF=f(' HEAD'),LO=f(' L UPPER'),LU=f(' L FOREA'),LH=f(' L HAND'),RO=f(' R UPPER'),RU=f(' R FOREA'),RH=f(' R HAND'),LS=f(' L THIGH'),LW=f(' L CALF'),LF=f(' L FOOT'),LZ=f(' L TOE'),RS=f(' R THIGH'),RW=f(' R CALF'),RF=f(' R FOOT'),RZ=f(' R TOE'))
        i['BECKEN']=s.P[i['BAUCH'] if i['BAUCH'] is not None else i['BRUST']]['parent']; i['BAUCH']=i['BECKEN'] if i['BAUCH'] is None else i['BAUCH']; i['WAFFE']=s.nm.index(WAFFE[skl]) if skl in WAFFE else None
        s.i=i; s.o={k:s.M[v][:3,3] for k,v in i.items() if v is not None}; b=s.o['BECKEN']; s.x=(b[0]+s.o['BRUST'][0])/2; s.hz=b[2]; s.sz=s.o['LO'][2]; s.k=s.o['KOPF']+(.18,0,-.02)
    def an(s,S,kn):
        """fuegt Stuecke an; kn: Rolle oder Knochenname. Stuecke mit eigenen Knochen je Reihe behalten sie"""
        j=s.i[kn] if kn in s.i else s.nm.index(kn)
        for q in(S if isinstance(S,(list,tuple)) else [S]): q.K=[j]*q.P.shape[0] if not getattr(q,'K',None) or q.K[0] is None else [s.i[z] if isinstance(z,str) else z for z in q.K]; s.S.append(q)
    def _sp(s,Z,stoff,**k): q=saeule(Z,stoff,**k); s.an(q,'BRUST'); return q
    def linie(s):
        """Umriss des Rumpfs: Hoehe, x, vorn, hinten, seitlich"""
        x=s.x; h=s.hz; S=s.sz; b=s.b
        if s.frau: return [(h-.75,x,.86,1.02,1.12*b),(h+.05,x,.88,1.06,1.20*b),(h+1.15,x,.64,.68,.80*b),(h+1.9,x,.86,.72,.96*b),(h+2.75,x,1.22,.80,1.16*b),(S-.35,x,.90,.86,1.30*b),(S+.30,x,.60,.72,1.20*b),(S+.72,x,.40,.52,.62*b)]
        return [(h-.75,x,.92,.98,1.12*b),(h+.05,x,.96,1.00,1.16*b),(h+1.15,x,.94,.86,1.08*b),(h+1.9,x,1.06,.94,1.26*b),(h+2.75,x,1.18,1.08,1.50*b),(S-.35,x,1.06,1.10,1.62*b),(S+.30,x,.74,.90,1.44*b),(S+.75,x,.48,.62,.74*b)]
    def mass(s,z): L=c(s.linie()); return [np.interp(z,L[:,0],L[:,j]) for j in(1,2,3,4)]
    def huelle(s,z,winkel=0,aus=0.):
        """Punkt auf der Oberflaeche des Rumpfs; Winkel 0 vorn, 90 links"""
        x,v,h,b=s.mass(z); a=math.radians(winkel); p,q=math.cos(a),math.sin(a); return c((x+(v if p>0 else h)*np.sign(p)*abs(p)**.87+aus*p,b*np.sign(q)*abs(q)**.87+aus*q,z))
    def rumpf(s,stoff='uni',aus=.0,von=0,bis=8,**k):
        F=lambda z:'BECKEN' if z<s.hz+.6 else 'BAUCH' if z<s.hz+1.6 else 'BRUST'
        return s._sp([(z,x,0,v+aus,h+aus,b+aus,F(z)) for z,x,v,h,b in s.linie()[von:bis]],stoff,n=18,**{**dict(naht=(.25,.75),russ=[((s.x,v*1.75*s.b,s.sz-1.0),(1.1,.7,1.1),.45) for v in(1,-1)]),**k})
    def schoss(s,stoff='uni',l=1.6,weit=.30,**k):
        """Rockschoss unter dem Guertel; lang: zwei Haelften, die ihren Beinen folgen"""
        h=s.hz; x=s.x; B=1.16*s.b
        if l<2.2: return s._sp([(h+.75,x,0,1.08,1.06,B+.06,'BECKEN'),(h-.1,x,0,1.14,1.18,B+.16,'BECKEN'),(h-l,x,0,1.12+weit,1.16+weit,B+.12+weit,'BECKEN')],stoff,n=20,**{**dict(saum=(.97,)),**k})
        s.lang=True
        for v,q in((1,'LS'),(-1,'RS')):
            Z=[(h+.75,.02,'BECKEN'),(h+.1,.16,'BECKEN'),(h-.75,.26,q),(h-1.9,.32,q),(h-(1.9+l)/2,.30+weit*.5,q),(h-l,.28+weit,q)]; G=[[(x+(1.06+r)*math.cos(t),v*(B+r)*math.sin(t),z) for t in np.linspace(0,math.pi,11)] for z,r,_ in Z]
            for inn in(0,1): T=Stueck(G,stoff,('gegen',x,0,h-1) if inn else (x,0,h-1),**({**k,'farbe':(46,42,36),'dichte':.4} if inn else {**dict(saum=(.97,),naht=(.5,)),**k})); T.K=[z[2] for z in Z]; s.an(T,'BECKEN')
    def guertel(s,stoff='gurt',z=None,r=.16,schnalle='gold',stern=True,**k):
        z=s.hz+.62 if z is None else z; x,v,h,b=s.mass(z); s.an(saeule([(z+d,x,0,v+r,h+r,b+r) for d in(-.24,.24)],stoff,n=18,**k),'BECKEN')
        if schnalle: s.an(block(s.huelle(z,0,r+.06),(.12,.66,.54),schnalle,.05,dichte=1.3),'BECKEN'); stern and s.an(marke(s.huelle(z,0,r+.14),(1,0,0),.24,(214,168,60)),'BECKEN')
    def tasche(s,winkel,z=None,g=(.42,.62,.72),stoff='tasche',kn='BECKEN',aus=.30,**k):
        z=s.hz+.35 if z is None else z; p=s.huelle(z,winkel,aus); s.an(block(p,g,stoff,.09,dreh_=winkel,**k)+block(p+matrix(winkel)@c((.06,0,g[2]*.28)),(g[0],g[1]+.08,g[2]*.42),stoff,.08,dreh_=winkel,**k),kn)
    def riemen(s,a,b,z0,z1,stoff='gurt',br=.20,aus=.10,kn='BRUST',n=9,**k):
        """Band auf dem Rumpf von (Winkel a, Hoehe z0) nach (b, z1)"""
        R=[[s.huelle(z0+(z1-z0)*t+d,a+(b-a)*t,aus) for t in np.linspace(0,1,n)] for d in(-br,br)]; s.an(Stueck(R,stoff,(s.x,0,(z0+z1)/2),**k),kn)
    def traeger(s,y=.72,stoff='gurt',br=.22,z0=None,aus=.09,**k):
        z0=s.hz+.8 if z0 is None else z0
        for v in(1,-1):
            for e in(1,-1):
                R=[[],[]]
                for z in np.linspace(z0,s.sz+.42,7):
                    x,f,h,b=s.mass(z)
                    for q,O in((y-br,R[0]),(y+br,R[1])): u=min(.98,q/(b+aus)); O.append((x+e*((f if e>0 else h)+aus)*(1-u**2.3)**(1/2.3),v*q,z))
                s.an(Stueck(R,stoff,('dir',e,0,.3),**k),'BRUST')
    def spiegel(s,**k):
        """rote Kragenspiegel und Schulterstuecke"""
        for v in(1,-1):
            p=s.huelle(s.sz+.36,v*30,.13); s.an(block(p,(.10,.46,.30),'spiegel',.03,dreh_=v*24,neig=-38,dichte=1.5),'BRUST'); A=s.o['LO' if v>0 else 'RO']; s.an(block((A[0]+.02,v*(1.22*s.b),s.sz+.66),(.46,.92,.10),'spiegel',.03,roll=-v*24,dichte=1.4),'BRUST')
    # Arme und Beine
    def achse(s,v):
        a,b,h=('LO','LU','LH') if v>0 else ('RO','RU','RH'); A,H=s.o[a],s.o[h]; d=(H-A)/np.linalg.norm(H-A); e1=c((1.,0,0))-d*d[0]; e1/=np.linalg.norm(e1); return a,b,h,A,H,d,e1,np.cross(d,e1)*v
    def arm(s,v,stoff='uni',hand='leder',dick=1.,stulpe=None,aermel=1.,handfarbe='hand',**k):
        """v=1 links, -1 rechts; aermel: 1 lang, .45 aufgekrempelt; hand 'haut' = blosse Hand"""
        a,b,h,A,H,d,e1,e2=s.achse(v); hat=s.i[b] is not None; E=s.o[b] if hat else A+d*2.6; D=.86*dick if s.frau else dick; R=lambda m,r,kn,p=2.1:(m,e1,e2,r*D,r*D,r*D,p,s.i[kn]); n_=np.linalg.norm(E-A); f_=np.linalg.norm(H-E)
        O=[R(A-d*.46,.20,a),R(A-d*.36,.50,a),R(A-d*.06,.74,a),R(A+d*.45,.80,a),R(A+d*n_*.45,.66,a),R(A+d*n_*.62,.60,a),R(E-d*.22,.56,a)]
        U=[R(E+d*.22,.57,b),R(E+d*f_*.42,.54,b),R(E+d*f_*.70,.44,b),R(H-d*.10,.38,b)] if hat else [R(E+d*.05,.57,a),R(H-d*.14,.40,h)]
        if aermel>=1: s.an(loft(O+U,stoff,12,**k),a)
        else: s.an([loft(O[:5],stoff,12,**k),loft([R(A+d*n_*.40,.72,a),R(A+d*n_*.49,.74,a)],stoff,12,**k),loft([R(A+d*n_*.40,.54,a)]+[(*q[:3],q[3]*.92,q[4]*.92,q[5]*.92,*q[6:]) for q in O[5:]+U],'haut',12,farbe=s.hautf)],a)
        s.an(kugel(E,(.55*D,.50*D,.55*D),stoff if aermel>=1 else 'haut',10,6,**(k if aermel>=1 else dict(farbe=s.hautf))),a)
        hf=dict(farbe=s.hautf if hand=='haut' else handfarbe)
        if stulpe: s.an(loft([R(H-d*(.62 if hat else .20),.50,b if hat else h),R(H-d*.02,.47,h),R(H+d*.12,.40,h)],stulpe,12,farbe=handfarbe),h)
        ob=c((0,0,1.))-d*d[2]; g=.90 if s.frau else 1.05; Q=[loft([(H+d*x*g+ob*z*g,e1,ob,r1*g,r1*g,r2*g,2.6,s.i[h]) for x,z,r1,r2 in((-.12,0,.30,.26),(.12,.02,.40,.25),(.52,.02,.46,.24),(.82,-.04,.42,.20))],hand,10,dichte=1.2,**hf)]
        for i in range(4): m=H+e1*(.33-.22*i)*g; Q.append(seil([m+(d*x+ob*z)*g for x,z in((.70,0),(1.06,-.06),(1.20,-.30),(1.08,-.54),(.84,-.60))],.115*g,hand,5,dichte=.9,**hf))
        Q.append(seil([H+(e1*y+d*x+ob*z)*g for y,x,z in((.30,.12,-.04),(.56,.38,-.14),(.58,.68,-.30),(.44,.86,-.42))],.13*g,hand,5,**hf)); s.an(Q,h)
    def arme(s,**k): [s.arm(v,**k) for v in(1,-1)]
    def armring(s,v,stoff='teamtuch',t=.44,l=.72,r=.77,**k):
        """Band um den Oberarm; t = Lage zwischen Schulter und Ellbogen"""
        a,b,h,A,H,d,e1,e2=s.achse(v); D=.86 if s.frau else 1.; s.an(loft([(A+d*(2.6*t+x),e1,e2,r*D,r*D,r*D,2.1,s.i[a]) for x in(-l/2,l/2)],stoff,12,**k),a)
    def armschiene(s,v,stoff,r=(.64,.50),von=.15,bis=.92,**k):
        """Schiene am Unterarm (nur Skelette mit Unterarm)"""
        a,b,h,A,H,d,e1,e2=s.achse(v); E=s.o[b]; s.an(loft([(E+(H-E)*t,e1,e2,q,q,q,2.4,s.i[b]) for t,q in((von,r[0]*.8),(von+.04,r[0]),(bis-.04,r[1]),(bis,r[1]*.85))],stoff,12,**k),b)
    def schulterschale(s,v,stoff,r=(.95,.74,.66),dz=.12,**k): a='LO' if v>0 else 'RO'; s.an(kugel(s.o[a]+(0,v*.24,dz),r,stoff,12,4,-25,90,**k),a)
    def beine(s,stoff='uni',schaft=2.4,weit=1.,knie=None,sfarbe='stiefel',stoffst='leder',dick=1.,schiene=None,kniek={},**k):
        for v,T,W,F,Z in((1,'LS','LW','LF','LZ'),(-1,'RS','RW','RF','RZ')):
            A,Fo=s.o[T],s.o[F]; hat=s.i[W] is not None; K_=s.o[W] if hat else A+(Fo-A)*.60; D=(.90 if s.frau else 1.)*dick; R=lambda m,r,h,q,kn,p=2.2:(m,(1,0,0),(0,1,0),r*D,h*D,q*D,p,s.i[kn]); l=lambda t:A+(K_-A)*t; u=lambda t:K_+(Fo-K_)*t; kw=W if hat else T; zz=Z if s.i[Z] is not None else F; g=dict(farbe=sfarbe)
            O=[R(l(-.06)-(0,.08*v,0),.80,.96,.72,'BECKEN'),R(l(.14),.84,.96,.76,T),R(l(.45),.78,.80,.70,T),R(l(.75),.66,.68,.62,T),R(l(.95),.62,.60,.58,T)]
            U=[R(u(.06),.60,.62,.58,W),R(u(.30),.54*weit,.72*weit,.60*weit,W),R(u(.62),.46*weit,.56*weit,.50*weit,W),R(u(.90),.40,.42,.42,W)] if hat else [R(u(.04),.60,.62,.58,T),R(u(.78),.50*weit,.56*weit,.52*weit,F)]
            s.an(loft(O+U,stoff,12,**{**dict(russ=[((s.x,0,s.hz-1.3),(1.2,.45,1.6),.55)]),**k}),T); s.S[-1].bein=1; t0=1-min(schaft,2.9)/np.linalg.norm(Fo-K_)
            if hat: s.an(loft([R(u(t0+(1-t0)*q),a,b_,e,kn) for q,a,b_,e,kn in((0,.64*weit,.80*weit,.69*weit,W),(.08,.60*weit,.77*weit,.66*weit,W),(.5,.54*weit,.64*weit,.58*weit,W),(.93,.50,.50,.50,W),(1.03,.52,.52,.50,F))],stoffst,12,**g),W)
            else: s.an(loft([R(u(.62 if schaft>2.5 else .72),.50*weit,.56*weit,.54*weit,F),R(u(.64 if schaft>2.5 else .74),.55*weit,.62*weit,.58*weit,F),R(u(.93),.50,.52,.50,F),R(u(1.03),.52,.52,.50,F)],stoffst,12,**g),F)
            X=[]
            for x,o,b_ in((-.62,.52,.36),(-.40,.80,.50),(.10,1.02,.62),(.55,.86,.70),(1.10,.66,.76),(1.62,.56,.66),(1.98,.34,.42)): h=max(.02,o*D*.92-.06); X.append([(Fo[0]+x*D,Fo[1]+b_*D*.86*np.sign(math.cos(t))*abs(math.cos(t))**.8,.12+h*max(0,math.sin(t))**.75) for t in np.linspace(0,math.pi*2,13)])
            st=Stueck(X,stoffst,(Fo[0]+.4,Fo[1],.3),zu=True,**g); st.K=[s.i[F]]*4+[s.i[zz]]*3; s.an(st,F)
            for x0,x1,b_,h,kn in((-.74,.02,.40,.30,F),(.02,1.2,.60,.20,F),(1.2,2.10,.54,.20,zz)): s.an(block((Fo[0]+(x0+x1)/2*D,Fo[1],h/2-.02),((x1-x0)*D,b_*1.86*D,h),'leder',.06,farbe=(30,28,26),dichte=.6),kn)
            if knie: s.an(kugel((K_[0]+.36*D,K_[1],K_[2]+.12),(.46,.58*D,.68),knie,10,5,-80,80,**kniek),T)
            if schiene: s.an(loft([R(u(q),a,b_,e,W if hat else kn) for q,a,b_,e,kn in((.05,.76*weit,.84*weit,.76*weit,T),(.80,.64*weit,.68*weit,.64*weit,F))],schiene,12,**kniek),W if hat else T)
    # Kopf
    def kp(s,x,y,z): return s.k+c((x,y,z))*s.g
    def ringe(s,Z,stoff,n=18,p=2.2,kn='KOPF',**k):
        """Kopfbedeckung aus Ringen (z,x,vorn,hinten,seitlich)"""
        g=s.g; s.an(saeule([(s.k[2]+z*g,s.k[0]+x*g,0,v*g,h*g,b*g) for z,x,v,h,b in Z],stoff,n=n,p=p,**k),kn)
    def kopf(s,hals='haut',halsfarbe=None,**k):
        o=s.k; g=s.g; Z=[(-.02,.10,.20,.34,.26),(.06,.10,.50,.46,.40),(.30,.06,.66,.60,.56),(.52,.02,.74,.72,.66),(.80,0,.76,.84,.71),(1.10,0,.71,.90,.74),(1.32,0,.77,.92,.75),(1.65,-.02,.72,.92,.73),(1.98,-.06,.56,.78,.60),(2.22,-.08,.32,.50,.36),(2.30,-.08,.02,.02,.02)]; s.ringe(Z,'gesicht',farbe=s.hautf,o=tuple(o),g=g,dichte=2.0,frau=s.frau,**k)
        h=lambda q:tuple(x*q for x in s.hautf); n_=[Stueck(c([[(.72,-.03,1.14),(.72,.03,1.14)],[(.82,-.09,.92),(.82,.09,.92)],[(.94,-.13,.75),(.94,.13,.75)],[(.74,-.15,.67),(.74,.15,.67)]])*g+o,'haut',('dir',1,0,.3),farbe=h(1.03))]
        for v in(1,-1): n_+=[Stueck(c([[(.72,v*.03,1.14),(.62,v*.16,1.10)],[(.82,v*.09,.92),(.66,v*.20,.88)],[(.94,v*.13,.75),(.68,v*.26,.71)],[(.74,v*.15,.67),(.68,v*.22,.64)]])*g+o,'haut',('dir',.2,v,0),farbe=h(.88)),kugel(o+c((-.06,v*.76,1.0))*g,(.20,.10,.30),'haut',8,4,farbe=h(.92),dichte=.8)]
        s.an(n_,'KOPF'); s._sp([(s.sz+.45,(s.o['BRUST'][0]+o[0])/2-.10,0,.50,.56,.56,'BRUST'),(o[2]+.35*g,o[0]-.10,0,.44,.54,.46,'KOPF')],hals,n=12,farbe=s.hautf if hals=='haut' else halsfarbe or 'rock')
    def kragen(s,stoff='uni',h=.50,weit=.10,**k): s._sp([(s.sz+.42,s.x,0,.64+weit,.80+weit,.84+weit,'BRUST'),(s.sz+.42+h,s.x+.05,0,.62+weit,.68+weit,.66+weit,'BRUST')],stoff,n=14,**k)
    # Ruecken
    def ruecken(s,z=None,aus=0.): return s.huelle(s.sz-1.3 if z is None else z,180,aus)
    def tornister(s,g=(1.0,2.0,2.3),stoff='tasche',rolle='uni',z=None,seiten=True,**k):
        m=s.ruecken(z)-(g[0]/2,0,0); s.an(block(m,g,stoff,.20,**k)+block(m+(-.05,0,g[2]*.30),(g[0]+.12,g[1]+.10,g[2]*.40),stoff,.16,**k),'BRUST')
        for v in(1,-1): s.an(block(m+(-g[0]/2-.05,v*g[1]*.26,-.1),(.10,.20,g[2]*.98),'gurt',.03),'BRUST'); seiten and s.an(block(m+(0,v*(g[1]/2+.18),-.35),(.62,.40,1.1),stoff,.12,**k),'BRUST')
        if rolle: r=.44; q=m+(0,-g[1]/2-.25,g[2]/2+r*.8); s.an([dreh(q,(0,1,0),[(0,.05),(.01,r*.92),(.15,r),(g[1]+.35,r),(g[1]+.49,r*.92),(g[1]+.5,.05)],rolle,12)]+[dreh(q+(0,y,0),(0,1,0),[(0,r*1.06),(.16,r*1.06)],'gurt',12) for y in(.45,g[1]-.1)],'BRUST')
        return m
    # Waffe
    def waffe(s,S,ziel='WAFFE'):
        """Stuecke in Waffenkoordinaten an den Waffenknochen (oder einen zweiten Knochen) setzen"""
        j=s.i[ziel] if ziel in s.i else s.nm.index(ziel); M=s.M[j]; Q=c(((1.,0,0),(0,0,1),(0,-1,0))) if s.skl=='NIMSST_SKL' else np.eye(3); bewege(S,M[:3,3],R=M[:3,:3]@Q)
        for q in S: q.K=[j]*q.P.shape[0]; s.S.append(q)
    def schlauch(s,von,nach,r=.12,stoff='waffe',kn='BRUST',**k):
        """Leitung vom Koerper (Weltpunkte) zur Waffe (Waffenkoordinaten): dehnt sich mit der Bewegung"""
        M=s.M[s.i['WAFFE']]; b=M[:3,:3]@c(nach,float)+M[:3,3]; G=np.concatenate([seil(von,r,stoff,6).P,seil([b,b+M[:3,0]*.4],r,stoff,6).P]); t=Stueck(G,stoff,'aussen',zu=True,**k); t.K=[s.i[kn]]*len(von)+[s.i['WAFFE']]*2; t.gr=(4.,t.gr[1]); s.S.append(t)

# ---------------------------------------------------------------- Netz und Pose
def netzk(S):
    """wie form.netz, dazu der Knochen je Punkt"""
    V,N,T,F,K=[],[],[],[],[]
    for s in S:
        b=s.P.shape[1]
        if s.glatt: o=len(V); V+=list(s.P.reshape(-1,3)); N+=list(s.N.reshape(-1,3)); T+=list(s.T.reshape(-1,2)); K+=[k for k in s.K for _ in range(b)]; F+=[tuple(o+q[0]*b+q[1] for q in t) for t in s.dreiecke()]
        else:
            for t in s.dreiecke():
                A,B_,C=(s.P[q] for q in t); n=np.cross(B_-A,C-A); n/=np.linalg.norm(n); F.append((len(V),len(V)+1,len(V)+2))
                for q in t: V.append(s.P[q]); N.append(n); T.append(s.T[q]); K.append(s.K[q[0]])
    return np.array(V),np.array(N),np.array(T),F,np.array(K,int)
def fertig(f,G=1024,seed=1):
    """-> (Netz, Netz Spielerfarbe, Bild, Bild Spielerfarbe, Dichte)"""
    if f.lang:                             # unter langen Roecken schmalere Schenkel, damit nichts durchsticht
        for s in f.S:
            if getattr(s,'bein',0): m=s.P[:4,:-1].mean(1,keepdims=True); s.P[:4]=m+(s.P[:4]-m)*.66
    a=[s for s in f.S if s.stil not in TEAM]; b=[s for s in f.S if s.stil in TEAM]; A_,D=atlas(a,G,seed); B_,_=atlas(b,G//4,seed+1,rand=2); return netzk(a),netzk(b),A_,B_,D
def pose(f,X,anim,bild,farbe=(.10,.42,1.05)):
    M=welt(f.P,lokal(animation(anim),bild) if anim else None); I=np.linalg.inv(f.M); O=[]
    for (V,N,T,F,K),t,fa in((X[0],np.clip(255*(X[2]/255.)**.92*1.17,0,255),(1,1,1)),(X[1],X[3],farbe)): Q=M[K]@I[K]; O.append((np.einsum('nij,nj->ni',Q[:,:3,:3],V)+Q[:,:3,3],np.einsum('nij,nj->ni',Q[:,:3,:3],N),T,F,t,fa))
    return O
