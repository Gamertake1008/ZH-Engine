"""Die Bauwerke der drei Superwaffen (statt des Atomsilos) und der chinesische Drache aus Einzelteilen.

  NM_C  Taifun           Altes Observatorium: Ziegelbastion mit der goldenen Armillarsphaere, die das Wetter macht
  NM_P  Schienenkanone   Panzerbastion mit drehbarem Riesengeschuetz (Knochen TURRET, TURRETEL, ROHR01)
  NM_I  Drachenfeuer     runde Bergfestung, um deren Feuerschale sich ein gruen-goldener Drache windet
Nur Aufrufe innerhalb von stil.fassung(f)."""
import copy
from bauten_teile import *; import stil,form
from stil import EXTRA
def qa(ax,g): h=math.radians(g)/2; return tuple(math.sin(h)*q for q in ax)+(math.cos(h),)
def flaggen(B,*P):
    for p in P: B.S+=flagge(*p[:2],.3,p[2])
def lampen(B,*P):
    for p in P: lampe(B,p[0],p[1],p[2] if len(p)>2 else 8)
# ---------------------------------------------------------------- Oberflaechen
def _schuppen(st,H,B,D,pos,nor,maske,rng):
    """Schuppen in versetzten Reihen (Laenge = x, Umfang = y, Naht am Bauch); Bauch hell mit Querplatten. glut: aus Lava"""
    glut=st.k.get('glut'); f=c(st.k.get('farbe',(44,122,84)),float); g=c(st.k.get('rand',(226,182,74)),float); w_=max(5,int(D*st.k.get('gross',1.5))); h_=max(5,int(w_*1.15)); yy,xx=np.mgrid[:H,:B]; r_=yy//h_; y=(yy%h_)/h_-.5; x=((xx+(r_%2)*w_/2)%w_)/w_
    d=np.hypot(x*1.05,y*1.5); s=np.clip(1.15-d,0,1); rand=np.exp(-((d-.78)/.13)**2); n=_r_(H,B,D,rng); bauch=np.clip((np.abs(yy/H-.5)-.36)*22,0,1)[...,None]; p=max(5,int(D*1.3)); q=(xx%p)/p
    if glut:
        I=c((255,96,10))*(.35+.75*s[...,None])*(.6+.6*n)+c((255,214,90))*rand[...,None]*(.55+.6*n); return I*(1-bauch)+bauch*(c((255,190,70))*(1.1-.75*q)[...,None])
    I=f*(.42+.85*s)[...,None]*(.8+.35*n)+g*rand[...,None]*.62; return I*(1-bauch)+bauch*c((206,176,104))*(1.08-.6*q)[...,None]*(.85+.25*n)
def _r_(H,B,D,rng): return rauschen(rng,H,B,max(3,D*1.4),3)[...,None]
def _blauglut(st,H,B,D,pos,nor,maske,rng): f=rauschen(rng,H,B,max(3,D*1.6),4)[...,None]; return c(st.k.get('farbe',(90,190,255)),float)*(.7+.6*f)+60*np.clip((f-.55)*4,0,1)
def _kohle(st,H,B,D,pos,nor,maske,rng):
    """verbrannte Kohle, in den Rissen Glut"""
    f=_r_(H,B,D,rng); a,b=(rauschen(rng,H,B,max(3,D*q),3)[...,None] for q in(.9,1.7)); r_=np.exp(-((a-.5)/.045)**2)+.7*np.exp(-((b-.5)/.03)**2); heiss=np.clip((_r_(H,B,D*2.2,rng)-.32)*3,.15,1)
    return c((34,28,27))*(.6+.9*f)+c((255,96,18))*np.clip(r_*heiss,0,1)+c((255,190,80))*np.clip(r_*heiss-.62,0,1)*1.6
EXTRA.update(schuppen=_schuppen,blauglut=_blauglut,kohle=_kohle); stil.LEUCHTET=stil.LEUCHTET+('blauglut','kohle')
def brocken(o,g,rng):
    """unregelmaessiger Klumpen"""
    a=rng.normal(size=3); a/=np.linalg.norm(a); s=dreh(c(o)-a*g*.95,a,[(0,.05),(.12*g,.62*g),(.55*g,.95*g),(1.25*g,.9*g),(1.75*g,.5*g),(1.9*g,.05)],'kohle',7,glatt=False)
    P=s.P.copy(); m=P.reshape(-1,3).mean(0); k=rng.uniform(.7,1.2,3); q=P-m; return Stueck(m+q*k*(1+.22*np.sin(q@rng.normal(size=3)*2.3/g))[...,None],'kohle','aussen',zu=True,glatt=False)
# ---------------------------------------------------------------- Drache
def setze(S,o,M,g=1.):
    """Stuecke aus dem eigenen Raum (vorn +x, oben +z) an ihren Platz; M: Spalten vorn, links, oben"""
    M=np.asarray(M,float); o=c(o,float)
    for s in S: s.P=o+g*(s.P@M.T); s.N=s.N@M.T; s.gr=tuple(g*x for x in s.gr)
    return S
def richtung(v,oben):
    v=c(v,float); v/=np.linalg.norm(v); u=c(oben,float); u-=v*(u@v); u/=np.linalg.norm(u); return np.stack([v,np.cross(u,v),u],1)
def schlauch(P,R,st,n=12,oben=(0,0,1),stueck=0,**k):
    """Rohr mit wechselnder Dicke R entlang der Punkte P; Naht unten. stueck: laengstes Teil in Punkten (Platz im Bild)"""
    P=np.asarray(P,float); T=np.gradient(P,axis=0); G=[]; O=np.asarray(oben,float)*np.ones_like(P)
    for p,t,r,o in zip(P,T,R,O): M=richtung(t,o); a=np.linspace(0,2*math.pi,n+1)-math.pi; G.append([p+r*(math.cos(q)*M[:,2]+math.sin(q)*M[:,1]) for q in a])
    m=stueck or len(P); return [Stueck(G[i:i+m+1],st,'aussen',zu=True,**k) for i in range(0,len(P)-1,m)]
def drachenkopf(o,vorn,oben,g=1.,glut=False,maul=24):
    """Kopf mit Geweih, Maehne, Barteln und offenem Maul; g = Masstab (1: etwa 9 lang)"""
    k=dict(glut=1) if glut else {}; hell_=dict(farbe=(255,226,150)) if glut else {}; gold='leuchte' if glut else 'gold'; hk=dict(farbe=(255,176,60)) if glut else {}
    S=[form.rumpf([(-2.6,.1,2.2,2.2,1.8),(-1,.3,2.5,2.5,1.7),(.8,.4,2.3,2.2,1.2),(2.4,.3,1.7,1.4,.8),(4.2,.2,1.5,1.0,.7),(5.6,.35,1.6,1.15,.7),(6.4,.2,1.0,.7,.5),(6.7,.1,.1,.1,.1)],'schuppen',14,gross=.7,**k)]      # Oberkiefer
    q=math.radians(maul); M=[[math.cos(q),0,math.sin(q)],[0,1,0],[-math.sin(q),0,math.cos(q)]]
    U=[form.rumpf([(-.2,-.2,1.6,.3,.9),(2,-.2,1.4,.3,.8),(4,-.1,1.2,.35,.7),(5.2,0,.9,.3,.5),(5.6,0,.1,.1,.1)],'schuppen',12,gross=.7,**k)]+schlauch([(0,0,.3),(2,0,.7),(3.8,0,.7),(5.4,0,1.3)],[.6,.6,.45,.1],'leuchte' if glut else 'rot',6,**hell_)+[dreh((x,v*y,.2),(0,0,1),[(0,.22),(1.0,.02)],'weiss' if not glut else 'leuchte',5,**hell_) for x,y in((5,.55),(4.2,.95),(3.2,1.1),(2.2,1.2)) for v in(1,-1)]
    S+=setze(U,(.4,0,-1.0),M)
    for v in(1,-1):
        S+=[dreh((x,v*y,-.35),(0,0,-1),[(0,.26),(l,.02)],'leuchte' if glut else 'weiss',5,**hell_) for x,y,l in((5.9,.7,1.5),(5.0,1.2,.9),(4.0,1.3,.8),(3.0,1.4,.8))]
        S+=[t for t in kugel(1.6,v*1.75,1.7,.62,'leuchte',10,farbe=(255,244,180) if glut else (255,196,60))]+[t for t in kugel(5.9,v*.75,1.1,.5,'schuppen' if glut else 'gold',8,**k)]+schlauch([(2.6,v*1.5,2.1),(1.2,v*2.1,2.7),(-.6,v*2.5,2.5)],[.25,.5,.15],gold,6,**hk)
        S+=schlauch([(-.6,v*1.2,2.2),(-2.2,v*1.9,4.0),(-4.6,v*2.6,5.2),(-7.2,v*3.0,5.6),(-9.0,v*3.2,6.6)],[.55,.5,.42,.3,.05],gold,7,**hk)+schlauch([(-3.0,v*2.1,4.5),(-3.4,v*2.8,6.2),(-4.4,v*3.2,7.4)],[.36,.28,.04],gold,6,**hk)      # Geweih
        S+=schlauch([(5.8,v*1.1,.6),(7.4,v*2.8,1.4),(8.0,v*4.6,.6),(6.8,v*6.4,-.6),(5.6,v*7.6,.4)],[.24,.2,.16,.11,.03],gold,5,**hk)      # Barteln
    for i in range(16): a=2*math.pi*(i+.5)/16; r=c((0,math.cos(a),math.sin(a))); S.append(dreh(c((-1.4,0,.2))+r*1.7,r*1.0+c((-1.35,0,0)),[(0,.62),(2.0,.45),(5.2+1.2*math.sin(i*2.4),.03)],'leuchte' if glut else ('rot' if i%2 else 'gold'),5,**(dict(farbe=(255,130,30)) if glut else {})))      # Maehne
    return setze(S,o,richtung(vorn,oben),g)
def drachenbein(o,aus,unten,g=1.,glut=False):
    o,a,u=c(o,float),c(aus,float),c(unten,float); k=dict(glut=1) if glut else {}; kn=o+(a*1.5+u*.9)*g*2; f=kn+(u*1.4-a*.1)*g*2.4; S=schlauch([o,(o+kn)/2+a*g*.4,kn,(kn+f)/2,f],[1.7*g,1.5*g,1.0*g,.75*g,.8*g],'schuppen',8,gross=.8,oben=a,**k); v=np.cross(a,u)
    return S+[t for w_ in(-1,-.33,.33,1) for t in schlauch([f,f+(a*.8+v*w_*.8)*g*1.4+u*.2*g,f+(a*1.2+v*w_*1.1)*g*1.8+u*g*1.3],[.5*g,.38*g,.04*g],'leuchte' if glut else 'gold',5,oben=u,**(dict(farbe=(255,200,90)) if glut else {}))]
def drache(P,R,oben,kopf=1.,beine=(),glut=False,farbe=None,maul=24,kopfoben=None,n=14,zacken=3):
    """P: Punkte vom Schwanz zum Hals, R: Dicke, oben: Richtung des Rueckens je Punkt; beine: (Stelle 0..1, Masstab)"""
    P=np.asarray(P,float); O=np.asarray(oben,float)*np.ones_like(P); k=dict(glut=1) if glut else dict(farbe=farbe) if farbe else {}
    S=schlauch(P,R,'schuppen',n,O,stueck=max(4,len(P)//7),gross=1.1,**k); T=np.gradient(P,axis=0)
    for i in range(2,len(P)-2,zacken): M=richtung(T[i],O[i]); h=R[i]*1.25+.6; S.append(dreh(P[i]+M[:,2]*R[i]*.86,M[:,2]*1.-M[:,0]*.75,[(0,R[i]*.38+.12),(h*1.25,.03)],'leuchte' if glut else 'gold',4,**(dict(farbe=(255,150,40)) if glut else {})))
    for t,g in beine:
        i=int(t*(len(P)-1)); M=richtung(T[i],O[i])
        for v in(1,-1): S+=drachenbein(P[i]+M[:,1]*v*R[i]*.75-M[:,2]*R[i]*.3,M[:,1]*v*.75+M[:,0]*.35,-M[:,2],g,glut)
    M=richtung(T[1],O[1]); S+=[dreh(P[1],-M[:,0]*1.2+M[:,2]*a+M[:,1]*b,[(0,R[1]*1.3),(R[1]*4+1.2,R[1]*.9),(R[1]*9+4,.03)],'leuchte' if glut else 'rot',5,**(dict(farbe=(255,130,30)) if glut else {})) for a,b in((0,0),(.8,0),(-.6,0),(0,.8),(0,-.8))]      # Schwanzquaste
    return S+drachenkopf(P[-1]+c(T[-1])/np.linalg.norm(T[-1])*kopf*1.6,T[-1],kopfoben if kopfoben is not None else O[-1],kopf,glut,maul)
def drachensaeule(x,y,z,h,r):
    """Goldsaeule, um die sich ein Drache windet"""
    q=np.linspace(0,1,34); P=[(x+(r+.35)*math.cos(6.283*2.6*t),y+(r+.35)*math.sin(6.283*2.6*t),z+1.2+t*(h-3.4)) for t in q]; A=[(p[0]-x,p[1]-y,.3) for p in P]
    return [dreh((x,y,z),(0,0,1),[(0,r*2.1),(.8,r*2.1),(1.1,r),(h-1.4,r*.86),(h-1.2,r*1.7),(h,r*2)],'bronze',12)]+schlauch(P,np.interp(q,[0,.3,.85,1],[.12,.55,.6,.5])*r/1.1,'gold',7,A)+drachenkopf(P[-1],(-(P[-1][1]-y),P[-1][0]-x,.5),A[-1],.24*r/1.1)
def ringstueck(o,ax,R,dick,breit,st,n=48):
    """Reifen: Achse ax durch o, Aussenradius R"""
    ax=c(ax,float); ax/=np.linalg.norm(ax); a=c(o,float)-ax*breit/2; b=a+ax*breit
    return [dreh(a,ax,[(0,R),(breit,R)],st,n),dreh(a,ax,[(0,R-dick),(breit,R-dick)],st,n,ref='innen'),scheibe(b,ax,R,st,n,r0=R-dick),scheibe(a,-ax,R,st,n,r0=R-dick)]
def zackenblitz(a,b,r,rng,n=7,breit=.5):
    """leuchtender Blitz als gekreuzte Baender -> (Punkte, UV, Dreiecke), Textur JCSBLITZ quer"""
    a,b=c(a,float),c(b,float); d=b-a; L=np.linalg.norm(d); d/=L; M=richtung(d,(0,0,1) if abs(d[2])<.9 else (1,0,0)); P=[a+d*L*t+(M[:,1]*rng.uniform(-r,r)+M[:,2]*rng.uniform(-r,r))*math.sin(math.pi*t)**.5 for t in np.linspace(0,1,n+1)]; V,U,F=[],[],[]
    for q in(M[:,1],M[:,2]):
        for i in range(n):
            o=len(V); w0,w1=(breit*(1-.55*t/n) for t in(i,i+1)); V+=[P[i]-q*w0,P[i]+q*w0,P[i+1]+q*w1,P[i+1]-q*w1]; U+=[(0,.02),(1,.02),(1,.98),(0,.98)]; F+=[(o,o+1,o+2),(o,o+2,o+3),(o+2,o+1,o),(o+3,o+2,o)]
    return V,U,F
def kreuzglanz(o,r):
    """drei gekreuzte Lichtscheiben -> (Punkte, UV, Dreiecke), Textur JCBSCHEIN"""
    V,U,F=[],[],[]; E=np.eye(3)*r
    for i,j in((0,1),(1,2),(0,2)): k=len(V); V+=[c(o)-E[i]-E[j],c(o)+E[i]-E[j],c(o)+E[i]+E[j],c(o)-E[i]+E[j]]; U+=[(0,0),(1,0),(1,1),(0,1)]; F+=[(k,k+1,k+2),(k,k+2,k+3),(k+2,k+1,k),(k+3,k+2,k)]
    return V,U,F
def dazu(*T):
    V,U,F=[],[],[]
    for v,u,f in T: o=len(V); V+=list(v); U+=list(u); F+=[tuple(o+x for x in t) for t in f]
    return V,U,F
# ---------------------------------------------------------------- China: Wettermaschine
ZIEGEL=dict(farbe=(124,118,108))
def NM_C(B):
    S=B.S; hof(B,44,54); x0,y0,lx,ly,h=-14,0,58,84,14; z=h+.3; S+=bastion(x0,y0,lx,ly,.3,h,3,'backstein','marmor',**ZIEGEL); f=min(lx,ly)*.2; a,b=lx/2-3,ly/2-3
    R=[(x0+u*a-(u*f if t else 0),y0+v*b-(0 if t else v*f)) for u,v,t in((1,-1,0),(1,1,0),(1,1,1),(-1,1,1),(-1,1,0),(-1,-1,0),(-1,-1,1),(1,-1,1))]; S+=zinnen(R[1:]+R[:1],z,2.4,1.,schritt=3.4,**ZIEGEL)+zinnen([R[0],(R[0][0],-9)],z,2.4,1.,schritt=3.4,**ZIEGEL)+zinnen([(R[0][0],9),R[1]],z,2.4,1.,schritt=3.4,**ZIEGEL)
    S+=treppe(x0+a+13,0,14,z,9,z0=.3); C=(x0,y0,42.5); r=19.
    for q,z1,z2 in((24.5,z,z+1.6),(22.4,z+1.6,z+3.)): S+=zyl(x0,y0,q,z1,z2,'marmor',36,oben='marmor')
    S+=[dreh((x0,y0,z+3),(0,0,1),[(0,9),(1.2,9),(1.5,5),(5,3.4),(5.6,5.4),(6.4,5.4),(6.6,1.2)],'gold',24)]+gelaender([(x0+23.8*math.cos(q),y0+23.8*math.sin(q)) for q in np.linspace(.3,2*math.pi-.3,25)],z+1.6,1.3)
    for i in range(4): q=math.pi/4+i*math.pi/2; S+=drachensaeule(x0+(r+1.2)*math.cos(q),y0+(r+1.2)*math.sin(q),z+3,C[2]-z-3-.7,1.5)
    S+=ringstueck(C,(0,0,1),r+2.8,3.2,1.6,'gold',56)+ringstueck(C,(0,1,0),r,1.5,1.5,'bronze',56)+ringstueck(C,(1,0,0),r-.1,1.4,1.4,'bronze',56)      # Horizont, zwei Meridiane
    T=[]; K={}; A={}; n=360
    for kn,ax,kipp,ringe in(('RING01',(0,0,1),0,(((1,0,0),r-2.2,1.5),((0,1,0),r-2.3,1.4),((0,0,1),r-2.4,1.3))),('RING02',(.42,0,.91),0,(((.91,0,-.42),r-5.4,1.6),((.42,0,.91),r-5.5,1.8)))):
        E=[t for a_,q,d in ringe for t in ringstueck(C,a_,q,d*.8,d,'gold',44)]
        if kn=='RING02': E+=kugel(*C,5.4,'blauglut',22)+rohr(c(C)-c((.42,0,.91))*(r-5.6),c(C)+c((.42,0,.91))*(r-5.6),.5,'gold',8)+ringstueck(C,(.42,0,.91),7.2,.8,.8,'bronze',30)
        for s in E: s.knochen=kn
        v=1 if kn=='RING01' else -2; T+=E; K[kn]=(C,None); A[kn]=[('Q',[qa(ax,360*v*i/(n-1)) for i in range(n)])]
    B.teile['T']=dict(S=T,knochen=K,anim={'A':(n,A)}); g=np.random.default_rng(5); W=[]
    for j in range(2):      # bereit: Blitze vom Kern zu den Reifen, zwei Saetze, die sich drehen
        L=[]
        for i in range(6): d=g.normal(size=3); d/=np.linalg.norm(d); L.append(zackenblitz(c(C)+d*5,c(C)+d*(r-2),2.6,g,6,.75))
        W.append((f'FUNKE0{j+1}',dazu(*L),'JCSBLITZ.tga',(170,215,255)))
    W.append(('FUNKE01',kreuzglanz(C,15),'JCBSCHEIN.tga',(90,170,255)))
    zappel=lambda v,s:[qa((s,.5,1) if 0 else (0,0,1),(v*((i//3)*67)%360)) for i in range(60)]
    B.teile['M']=dict(S=[],glanz=W,knochen={'FUNKE01':(C,None),'FUNKE02':(C,None)},anim={'A':(60,{'FUNKE01':[('Q',zappel(1,0))],'FUNKE02':[('Q',zappel(-1.7,0))]})})
    # kleinere Geraete des Observatoriums
    for x,y in((x0+15,31),(x0-18,30)): S+=vieleck(x,y,4.4,z,z+1.4,'marmor',8,oben='marmor')+[t for q in range(4) for t in rohr((x+3*math.cos(q*1.571),y+3*math.sin(q*1.571),z+1.4),(x+2.6*math.cos(q*1.571),y+2.6*math.sin(q*1.571),z+5),.4,'gold',6)]+ringstueck((x,y,z+5.4),(0,0,1),4.2,.9,.8,'gold',24)
    S+=kugel(x0+15,31,z+6.6,3.5,'bronze',18)+ringstueck((x0-18,30,z+7),(0,1,0),4.6,.6,.8,'gold',28)+ringstueck((x0-18,30,z+7),(1,0,.6),3.8,.5,.7,'bronze',26)
    for x,y in((x0+15,-31),(x0-18,-30)): S+=vieleck(x,y,4.4,z,z+1.4,'marmor',8,oben='marmor')+rohr((x,y,z+1.4),(x,y,z+11),.5,'gold',8)
    S+=schuessel((x0+15,-31,z+10),4.6,(1,0,.9),'gold')+ringstueck((x0-18,-30,z+9.5),(1,1,0),4.4,.7,.8,'gold',26)+[t for v in(-1,1) for t in rohr((x0-18,-30,z+9.5),(x0-18+v*2.9,-30-v*2.9,z+9.5+2),.3,'bronze',6)]
    haus(B,31,33,20,30,11,sockel=2,dachh=7,treppen='X',tor=(('X',.5,7,7),)); torflaeche(B,41.2,33,6,7,text='东风'); haus(B,31,-35,20,28,10,sockel=2,dachh=6.4,treppen='X'); bogen(B,41,0,15,14,text='东风'); mauer(B,[(42,-52),(-40,-52)]); mauer(B,[(-40,52),(42,52)]); [S.extend(loewe(34,v*10,(1,0),1.3)) for v in(-1,1)]; lampen(B,(24,-13),(24,13)); flaggen(B,(37,16,22),(37,-16,22))
    B.platz=[(20,46,.3),(20,-48,.3)]; B.fest=[(x0,y0,30)]; B.dampf=[C,(x0,y0,C[2]+r)]
# ---------------------------------------------------------------- Panzer: Riesen-Schienenkanone
KANONE=dict(turm=(-18.,-6.,19.6),zapfen=(-18.,-6.,30.),laenge=76.)
def NM_P(B):
    S=B.S; hof(B,44,54,'strasse'); tx,ty,tz=KANONE['turm']; zz=KANONE['zapfen'][2]; S+=bastion(tx,ty,50,78,.3,11.7,4,platten=6); S+=vieleck(tx,ty,24,12,17.4,'graugruen',12,21.5,oben='stahl',platten=3)+[dreh((tx,ty,17.4),(0,0,1),[(0,20.2),(1.8,20.2)],'warn',36),scheibe((tx,ty,19.2),(0,0,1),20.2,'stahl',36)]
    S+=[t for i in range(12) for t in kiste((tx+22.2*math.cos(i*.5236),ty+22.2*math.sin(i*.5236),15),(3.4,3.4,6),'orange',30*i)]
    for v in(-1,1): S+=[viereck((tx-20,ty+v*39.4,.4),(tx+20,ty+v*39.4,.4),(tx+17,ty+v*35.6,12),(tx-17,ty+v*35.6,12),'rippen',(0,v,.4),glatt=False)]+[t for x in(-15,-5,5,15) for t in rohr((tx+x,ty+v*40,.4),(tx+x*.8,ty+v*34,12.6),1.1,'orange',8)]
    # Turm: Drehkranz, zwei Wangen, Gegengewicht
    T=[]; o=c((tx,ty,0.)); E=[dreh((tx,ty,tz-.4),(0,0,1),[(0,18.6),(3,18.6),(4.6,16.4)],'graugruen',36,platten=3),scheibe((tx,ty,tz+4.2),(0,0,1),16.4,'sand',36)]
    for v in(-1,1):
        w_=[(-15,tz+4),(11,tz+4),(7,zz+5.4),(-3,zz+7.4),(-13,zz+2)]; y0,y1=v*8.6,v*12.4
        for y,n_ in((y0,-v),(y1,v)): E.append(Stueck([[o+(x,y,z) for x,z in w_+w_[:1]],[o+(-2,y,zz-2)]*6],'sand',('dir',0,n_,0),glatt=False,platten=3))
        E+=[viereck(o+(a[0],y0,a[1]),o+(a[0],y1,a[1]),o+(b[0],y1,b[1]),o+(b[0],y0,b[1]),'orange' if i==2 else 'graugruen',(a[1]-b[1] if 0 else (b[1]-a[1]),0,a[0]-b[0]),glatt=False) for i,(a,b) in enumerate(zip(w_,w_[1:]))]
        E+=zyl_y(tx,ty+v*12.4,zz,4.6,v*1.2,'orange')+zyl_y(tx,ty+v*13.6,zz,2.6,v*.8,'stahl')+stern((tx-7,ty+v*12.6,tz+8),(0,v,0),3,'sternrot')
        E+=[dreh((tx+x,ty+v*15,tz+4),(0,0,1),[(0,2),(.6,2),(.7,1.5),(7.5,1.5),(7.6,2),(8.4,2),(9.2,.8)],'orange',14) for x in(-7,-2.4)]
    E+=kiste((tx-14.5,ty,tz+7),(7,19,7),'graugruen',platten=3)+kiste((tx-18.2,ty,tz+7),(.6,15,5),'kuehler')+kiste((tx+9,ty+14.6,tz+7.4),(7,5,5.6),'hell')+kiste((tx+12.6,ty+14.6,tz+8.2),(.3,3.8,2.2),'fenster')+kiste((tx-14.5,ty,tz+11.2),(4,20,1.6),'warn')
    for s in E: s.knochen='TURRET'
    T+=E; E=kiste((tx-6,ty,zz),(24,15.6,8),'graugruen',platten=3)+[t for v in(-1,1) for t in kiste((tx+8,ty+v*5.7,zz-3.4),(22,2.6,3),'grau')+rohr((tx-4,ty+v*5.4,zz+4.8),(tx+17,ty+v*5.4,zz+4.8),1.0,'orange',10)]+zyl_y(tx,ty-9,zz,3.4,18,'stahl')      # Wiege
    for s in E: s.knochen='TURRETEL'
    T+=E; L=KANONE['laenge']; E=[]; x1=tx+L
    for v in(-1,1): E+=kiste(((tx-10+x1)/2,ty,zz+v*3.3),(L+10,3.6,2.3),'stahl')+kiste(((tx+14+x1)/2,ty,zz+v*4.7),(L-18,2.0,.7),'orange')+[viereck((x1,ty-1.8,zz+v*2.1),(x1,ty+1.8,zz+v*2.1),(x1+6,ty+.9,zz+v*3.6),(x1+6,ty-.9,zz+v*3.6),'stahl',(1,0,-v),glatt=False),viereck((x1,ty-1.8,zz+v*4.5),(x1,ty+1.8,zz+v*4.5),(x1+6,ty+.9,zz+v*3.7),(x1+6,ty-.9,zz+v*3.7),'stahl',(.3,0,v),glatt=False)]+[viereck((x1,ty+w_*1.8,zz+v*2.1),(x1,ty+w_*1.8,zz+v*4.5),(x1+6,ty+w_*.9,zz+v*3.7),(x1+6,ty+w_*.9,zz+v*3.6),'stahl',(0,w_,0),glatt=False) for w_ in(1,-1)]
    E+=kiste(((tx+10+x1)/2,ty,zz),(L-12,.9,3.4),'blauglut')
    for i,x in enumerate(np.linspace(tx+17,x1-2,8)):
        q=6.2-.32*i; w_=3.2-.14*i
        for v in(-1,1): E+=kiste((x,ty,zz+v*(q-.8)),(w_,2*q-1,1.6),'graugruen')+kiste((x,ty+v*(q-1.3),zz),(w_,1.6,2*q-.4),'graugruen')+kiste((x,ty+v*q*.92,zz),(w_*.5,.8,q),'blauglut')
    E+=[t for v in(-1,1) for t in rohr((tx+17,ty+v*3.6,zz+4.6),(x1-14,ty+v*2.8,zz+4.2),.45,'orange',6)]+spruch(tx+6,ty-7.95,zz+.4,11,4.4,'钢铁长城',aus=(0,-1),grund=(82,94,98),farbe=(236,160,60))+spruch(tx-6,ty+7.95,zz+.4,11,4.4,'钢铁长城',aus=(0,1),grund=(82,94,98),farbe=(236,160,60))
    for s in E: s.knochen='ROHR01'
    T+=E; ku=[-9*math.exp(-i/5.)*min(1,i/1.5) if i<26 else 0 for i in range(30)]
    KN={'TURRET':((tx,ty,tz),None),'TURRETEL':((tx,ty,zz),'TURRET'),'ROHR01':((tx,ty,zz),'TURRETEL')}
    B.teile['T']=dict(S=T,knochen=KN,anim={'A':(30,{'ROHR01':[('X',ku)]})}); g=np.random.default_rng(8)
    W=[('FUNKE01',dazu(*[zackenblitz((x,ty+v*2.2,zz-2.2),(x+7,ty-v*2.2,zz+2.2),1.6,g,5,.55) for x in np.linspace(tx+18,x1-8,7) for v in(1,-1)]),'JCSBLITZ.tga',(150,215,255)),('ROHR01',dazu(*[kreuzglanz((x,ty,zz),7) for x in np.linspace(tx+20,x1,6)]),'JCBSCHEIN.tga',(50,110,190))]
    B.teile['M']=dict(S=[],glanz=W,knochen={**KN,'FUNKE01':((tx,ty,zz),'ROHR01')},anim={'A':(24,{'FUNKE01':[('Q',[qa((1,0,0),(i//2)*77%360) for i in range(24)])]})})
    # Halle, Speicherbank, Munition
    S+=bastion(24,28,32,40,.3,12,3,platten=5)+geschuetzkuppel(24,30,12.3,5.4)+traufe(24,28,36,44,11.4,2.4); S+=kiste((39,28,4.6),(4,13,8.6),'sand',platten=3); torflaeche(B,41.2,28,8,7.6,text='钢铁'); B.wand.append((24,28,22,28,.3,10,(('X',.5,12,9),),2))
    for i in range(3):
        for j in range(2): x,y=16+i*10,-30-j*13; S+=zyl(x,y,3.9,.3,2,'betond',16,oben='betond')+[dreh((x,y,2),(0,0,1),[(0,3.2),(9,3.2),(9.2,2.2),(10,2.2)],'orange' if (i+j)%2 else 'grau',18)]+[dreh((x,y,2.8+k*2),(0,0,1),[(0,3.7),(.7,3.7)],'stahl',18) for k in range(4)]+kugel(x,y,13.2,1.9,'blauglut',14)
    leitung(B,[(16,-30,13),(16,-20,13),(4,-14,14)],.7); leitung(B,[(26,-30,13),(26,-17,13),(4,-9,14)],.7); leitung(B,[(36,-43,13),(36,-14,13),(5,-3,14)],.7)
    S+=[t for i in range(4) for t in [dreh((-40+i*5.4,45,2.4),(0,0,1),[(-2,1.9),(7,1.9),(12,.9),(14,.05)],'stahl',12),dreh((-40+i*5.4,45,4),(0,0,1),[(0,2.05),(1,2.05)],'orange',12)]]+q_(-32,45,.3,24,6,1.2,'warn')+kran(-8,46,.3,26,18,(-1,0)); bogen(B,40,-8,14,13,text='钢铁长城'); mauer(B,[(42,-52),(-40,-52)],5); lampen(B,(12,-10),(34,2)); flaggen(B,(40,-20,22))
    B.platz=[(12,50,.3),(38,2,.3)]; B.fest=[(tx,ty,31)]; B.dampf=[(tx-15,ty+8,tz+11),(tx-15,ty-8,tz+11)]
def zyl_y(x,y,z,r,l,st,n=18): return [dreh((x,y,z),(0,1 if l>0 else -1,0),[(0,r),(abs(l),r)],st,n),scheibe((x,y+l,z),(0,1 if l>0 else -1,0),r,st,n)]
# ---------------------------------------------------------------- Infanterie: Drachenfestung
SCHALE=(-8.,0.,48.)
def NM_I(B):
    S=B.S; hof(B,44,54); x,y,zs=SCHALE; K=dict(farbe=(146,134,110))
    for r,r1,z,h in((36.,34.,.3,7.7),(28.5,26.5,8.,6.),(20.,18.4,14.,6.)):
        S+=[dreh((x,y,z),(0,0,1),[(0,r),(h,r1)],'backstein',44,**K),dreh((x,y,z+h),(0,0,1),[(0,8),(0,r1)],'stein',44,ref=('dir',0,0,1))]
        q=np.linspace(.26,2*math.pi-.26,40 if r>30 else 30); S+=zinnen([(x+(r1-.6)*math.cos(a),y+(r1-.6)*math.sin(a)) for a in q],z+h,1.9,.9,schritt=2.8,**K)
    S+=treppe(x+42,0,9,8,6,z0=.3)+treppe(x+33,0,8,14,5,z0=8)+treppe(x+24,0,7,20,5,z0=14)
    # Turm mit Feuerschale
    S+=[dreh((x,y,20),(0,0,1),[(0,9.4),(3,8.2),(16,6.6),(17,8.4),(18,8.4)],'backstein',20,**K)]+[t for i in range(8) for t in saeule(x+7.6*math.cos(i*.7854),y+7.6*math.sin(i*.7854),23,15,.7)]; S+=zelt(x,y,12.5,36.6,3.4,8,auf=1.4,spitze=False)
    S+=[dreh((x,y,38),(0,0,1),[(0,3.6),(3,2.8),(4.4,3.6),(6,8.6),(8.6,12.0),(10.4,12.6),(10.9,12.6)],'bronze',28),dreh((x,y,48.9),(0,0,1),[(0,12.6),(0,11.4)],'gold',28,ref=('dir',0,0,1)),dreh((x,y,48.9),(0,0,1),[(0,11.4),(-3,9.4)],'dunkel',28,ref='innen'),scheibe((x,y,46.6),(0,0,1),9.8,'glut',24),dreh((x,y,45.6),(0,0,1),[(0,12.75),(1.2,12.85)],'gold',28)]+[brocken((x+8.6*math.sqrt((i+.5)/34)*math.cos(i*2.4),y+8.6*math.sqrt((i+.5)/34)*math.sin(i*2.4),46.9+1.3*(1-i/34)+.3*(i%3)),kr.uniform(1.0,1.75),kr) for kr in(np.random.default_rng(8),) for i in range(34)]
    # der Drache: vom Boden in zweieinhalb Windungen zur Schale, der Kopf blickt darueber nach vorn
    n=110; t=np.linspace(0,1,n); W=2*math.pi*(-2.42+2.42*t)+.1; r=np.interp(t,[0,.36,.40,.68,.72,.93,1],[31.5,31.2,29.,23.4,21.5,15.5,16.5]); z=np.interp(t,[0,.05,.36,.46,.68,.78,1],[9.6,11.6,12.6,18.,20.4,27,50.]); g_=np.ones(9)/9; gl=lambda v:np.convolve(np.r_[[v[0]]*4,v,[v[-1]]*4],g_,'valid'); r,z=gl(r),gl(z); P=np.stack([x+r*np.cos(W),y+r*np.sin(W),z],1); A=np.stack([np.cos(W)*.55,np.sin(W)*.55,np.ones(n)*.8],1)
    e=P[-1]; hals=np.array([e+(1.2,3.4,3.6),e+(4.4,4.6,6.2),e+(8.6,3.4,7.2)]); P=np.r_[P,hals]; A=np.r_[A,[(0,0,1.)]*3]
    R=np.interp(np.linspace(0,1,len(P)),[0,.06,.25,.6,.88,1],[.5,1.6,3.6,4.3,3.6,2.9]); S+=drache(P,R,A,1.55,((.36,1.25),(.80,1.25)),maul=26,kopfoben=(0,0,1))
    kopf=P[-1]+c((1,-.12,.1))*9; perle=(float(kopf[0]+12),float(kopf[1]-1.5),float(kopf[2]-2))
    B.teile['M']=dict(S=[],glanz=[('PERLE01',dazu(kreuzglanz(perle,5.5),kreuzglanz(perle,3.2)),'JCBSCHEIN.tga',(255,150,50)),('PERLE02',kreuzglanz((x,y,51),17),'JCBSCHEIN.tga',(255,110,30))],knochen={'PERLE01':(perle,None),'PERLE02':((x,y,51),None)},anim={'A':(60,{'PERLE01':[('Z',[.8*math.sin(i*2*math.pi/60) for i in range(60)])]})})
    haus(B,33,40,18,20,9,sockel=1.6,dachh=6,treppen='X'); haus(B,33,-40,18,20,9,sockel=1.6,dachh=6,treppen='X'); bogen(B,41,0,14,13,text='万里长城'); turm(B,-37,-46,24,9); turm(B,-37,46,24,9); mauer(B,[(42,-52),(-30,-52)],5); [banner(B,x+35.4,v*q,7.6,3,6.6) for v in(-1,1) for q in(9,)]; lampen(B,(37,-18),(37,18)); flaggen(B,(36,-26,22),(36,26,22)); kisten(B,12,-46,5,seed=6,r=3)
    B.platz=[(14,46,.3),(38,-24,.3)]; B.fest=[(x,y,30)]; B.dampf=[(x,y,49),(x,y,47)]
