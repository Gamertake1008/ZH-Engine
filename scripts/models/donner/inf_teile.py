"""Bauteile der Donner-Infanterie: Isolatoren, Spulen, Trommeln, Drachen, Baender, Stiefel; dazu das Setzen von Waffen in einer Pose."""
from inf_stoff import *
vek=lambda q:c(q,float)
def achsen(ax):
    ax=vek(ax); ax/=np.linalg.norm(ax); h=vek((0,0,1)) if abs(ax[2])<.9 else vek((1,0,0)); e=np.cross(h,ax); e/=np.linalg.norm(e); return ax,e,np.cross(ax,e)
def isolator(o,ax,r,n=3,l=None,kappe=1,m=12):
    """Stapel aus Porzellantellern auf einer Kupferkappe"""
    o=vek(o); ax,_,_=achsen(ax); l=l or n*r*.62; t=l/n; P=[(0,.05)]
    for i in range(n): q=r*(1-.10*i); P+=[(t*(i+.02),q*.50),(t*(i+.14),q),(t*(i+.34),q*.94),(t*(i+.72),q*.46)]
    P+=[(l,r*.40),(l+.01,.03)]; S=[dreh(o,ax,P,'d_porz',m,ranken=0,ring=[(i+.30)/n*.94+.02 for i in range(n)])]
    if kappe: S.append(dreh(o+ax*(l-.02),ax,[(0,r*.42),(r*.10,r*.46),(r*.36,r*.36),(r*.42,.03)],'d_metall',10,farbe=KUPFER))
    return S
def spule(o,ax,r,l,flansch=WEIN,m=14,draht=.11):
    """Kupferwicklung zwischen zwei Lackscheiben mit Goldrand"""
    o=vek(o); ax,_,_=achsen(ax); S=[dreh(o,ax,[(0,r*.86),(l*.06,r),(l*.94,r),(l,r*.86)],'d_spule',m,draht=draht)]
    for q in(-.10,l-.02): S+=[dreh(o+ax*q,ax,[(0,.03),(0,r*1.20),(.03,r*1.28),(.10,r*1.28),(.12,r*1.20),(.12,.03)],'d_metall',m,farbe=flansch,ring=((.40,.62,GOLDD),))]
    return S
def trommel(o,ax,r,t,m=18,farbe=WEIN,naegel=16):
    """kleine Kesseltrommel: roter Bauch, goldene Reifen, bemaltes Fell auf beiden Seiten"""
    o=vek(o); ax,e,f=achsen(ax); a=o-ax*t/2; return [dreh(a,ax,[(0,r*.96),(t*.05,r*1.03),(t*.16,r*1.03),(t*.20,r*.98),(t*.5,r*1.10),(t*.80,r*.98),(t*.84,r*1.03),(t*.95,r*1.03),(t,r*.96)],'d_metall',m,rund=1,farbe=farbe,ring=((.0,.20,GOLDD),(.44,.56,GOLDD),(.80,1.,GOLDD))),scheibe(o+ax*t/2,ax,r*.97,'d_fell',m,naegel=naegel,dichte=1.5),scheibe(o-ax*t/2,-ax,r*.97,'d_fell',m,naegel=naegel,dichte=1.1)]
def schlange(P,R,stoff,n=8,**k):
    """Schlauch mit wechselndem Radius"""
    P=vek(P); s=seil(P,1.,stoff,n,**k); m=P[:,None]; G=m+(s.P-m)*vek(R)[:,None,None]; return Stueck(G,stoff,'aussen',zu=True,**k)
def glatt(P,n=20):
    """Kurve durch die Stuetzpunkte (Catmull-Rom)"""
    P=vek(P); Q=np.concatenate([[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]]); O=[]
    for t in np.linspace(0,len(P)-1-1e-6,n): i=int(t); u=t-i; a,b,d,e=Q[i:i+4]; O.append(.5*(2*b+(d-a)*u+(2*a-5*b+4*d-e)*u*u+(3*b-a-3*d+e)*u**3))
    return vek(O)
def drachenkopf(o,ax,g=1.,hoch_=(0,0,1),farbe=GOLDD,zunge=1):
    """goldener Drachenkopf, Maul offen in Richtung ax: Schaedel, Schnauze, Kiefer, Hoerner, Barteln, Kamm"""
    x,_,_=achsen(ax); z=vek(hoch_)-x*(vek(hoch_)@x); z/=np.linalg.norm(z); y=np.cross(z,x); k=dict(farbe=farbe); S=[kugel((0,0,0),(.52,.62,.44,.42),'d_schuppe',12,6,**k),kugel((.52,0,.10),(.52,.40,.30,.21),'d_schuppe',12,5,**k),kugel((.92,0,.24),(.16,.18,.22,.13),'d_metall',8,4,**k)]
    S+=profil([(.0,-.16),(.0,-.34),(.92,-.42),(1.02,-.26),(.5,-.20)],.44,'d_metall',**k)
    if zunge: S+=[schlange([(.3,0,-.10),(.8,0,-.08),(1.15,0,-.02)],(.10,.08,.03),'d_metall',5,farbe=(190,30,30))]
    for v in(1,-1):
        S+=[schlange(glatt([(-.10,v*.24,.30),(-.5,v*.40,.62),(-1.0,v*.46,.76),(-1.35,v*.36,1.02)],7),np.linspace(.11,.03,7),'d_metall',5,**k),schlange([(-.55,v*.42,.68),(-.62,v*.62,.95)],(.06,.02),'d_metall',5,**k),kugel((.30,v*.27,.26),.10,'d_blitz',8,4),schlange(glatt([(.86,v*.20,.12),(1.12,v*.48,-.02),(1.0,v*.66,-.42),(.70,v*.72,-.62)],7),np.linspace(.05,.015,7),'d_metall',4,**k),schlange([(-.25,v*.40,-.05),(-.85,v*.72,.05)],(.12,.02),'d_metall',5,farbe=WEIN)]
        S+=[s for q in(.62,.82) for s in profil([(q-.06,.0),(q+.06,.0),(q,-.17)],.05,'d_metall',cy=v*.20,farbe=(246,240,222))]
    R=np.stack([x,y,z],1); return bewege(S,vek(o),R=R,g=g)
def blatt(P,br,stoff,aus,n=None,**k):
    """Band entlang P mit Breitenrichtung br (Vektor oder je Punkt), beidseitig"""
    P=vek(P); br=vek(br)*np.ones_like(P); G=np.stack([P-br/2,P,P+br/2],1); return [Stueck(G,stoff,('dir',*(vek(aus)*v)),**k) for v in(1,-1)]
def band(P,breite,stoff,dreh_=0.,ende=1.,**k):
    """wehendes Band: Breite quer zur Kurve, mit Verdrehung; ende = Breite am Schluss; beidseitig, Vorderseiten folgen der Kurve"""
    P=vek(P); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); W=np.cross(T,vek((0,1,0))*np.ones_like(T)); W/=np.maximum(np.linalg.norm(W,axis=1,keepdims=True),1e-6); U=np.cross(W,T); n=len(P); G=[]
    for i in range(n): a=dreh_*i/(n-1)+.35*math.sin(i*.9); b=breite*(1+(ende-1)*i/(n-1))/2; q=U[i]*math.cos(a)+W[i]*math.sin(a); G.append([P[i]-q*b,P[i],P[i]+q*b])
    s=Stueck(G,stoff,('dir',0,0,1),**k); t=Stueck(G,stoff,('dir',0,0,1),**k); t.dreh=not s.dreh; t.N=-s.N; return [s,t]
# ---------------------------------------------------------------- Setzen in einer Pose
def faust(f,v,anim,bild):
    """Mitte der geschlossenen Hand (v=1 links) in einer Bewegung, Weltkoordinaten"""
    a,b,h,A,H,d,e1,e2=f.achse(v); ob=vek((0,0,1))-d*d[2]; m=H+(d*.86-ob*.30); W=welt(f.P,lokal(animation(anim),bild)); j=f.i[h]; T=W[j]@np.linalg.inv(f.M[j]); return T[:3,:3]@m+T[:3,3]
def setze(f,S,ziel,anim,bild):
    """Stuecke, die in der Pose (anim,bild) in Weltkoordinaten gebaut sind, an einen Knochen haengen"""
    j=f.i[ziel] if ziel in f.i else f.nm.index(ziel); W=welt(f.P,lokal(animation(anim),bild))[j]; I=f.M[j]@np.linalg.inv(W); bewege(S,I[:3,3],R=I[:3,:3])
    for q in S: q.K=[j]*q.P.shape[0]; f.S.append(q)
def schale(f,z0,z1,aus,stoff,n=5,m=20,oben=None,**k):
    """Panzer um den Rumpf zwischen zwei Hoehen"""
    f._sp([(z,f.x,0,v+aus,h+aus,b+aus*.9,'BRUST' if z>f.hz+1.0 else 'BECKEN') for z,(x,v,h,b) in((q,f.mass(min(q,f.sz+.2))) for q in np.linspace(z0,z1,n))],stoff,n=m,**k)
def stulpe(f,v,l=1.2,r=(.50,.78),stoff='d_gummi',**k):
    """weite Handschuhstulpe, oeffnet sich zum Ellbogen"""
    a,b,h,A,H,d,e1,e2=f.achse(v); kn=b if f.i[b] is not None else h; D=.88 if f.frau else 1.; R=lambda t,q:(H-d*t,e1,e2,q*D,q*D,q*D,2.1,f.i[kn if t>.3 else h]); f.an(loft([R(-.10,r[0]*.86),R(.12,r[0]),R(l*.92,r[1]),R(l,r[1]*1.10),R(l*1.05,r[1]*1.10),R(l*1.02,r[1]*.8)],stoff,14,**k),h)
def bluse(f,v,l,r0,r1,stoff,haengt=.0,ab=.35,**k):
    """weiter Aermel, der sich zur Hand hin oeffnet (Trichter), unten laenger"""
    a,b,h,A,H,d,e1,e2=f.achse(v); hat=f.i[b] is not None; E=f.o[b] if hat else A+(H-A)*.55; Z=[]; n=6
    for i,t in enumerate(np.linspace(0,1,n)): q=E+(H-E)*(ab*(1-t)-.10*(1-t)+l*t); r=r0+(r1-r0)*t**1.4; Z.append((q-vek((0,0,1))*haengt*t**1.5,e1,e2,r*.80,r*.80,r*(1+.5*haengt*t),2.1,f.i[b if hat else (a if t<.25 else h)]))
    s=loft(Z,stoff,14,**k); f.an(s,a); i=Stueck(s.P*1.,'d_seide','innen',zu=True,farbe=(60,20,24),muster=0,dichte=.4); i.K=list(s.K); f.S.append(i)
def stiefel(f,farbe=SCHWARZG,spitze=0,sohle=(26,26,30),rand=GOLDD):
    """Zierrat an den Stiefeln: dicke Gummisohle, Goldband am Schaft, aufgebogene Spitze"""
    for v,Fk,Z in((1,'LF','LZ'),(-1,'RF','RZ')):
        o=f.o[Fk]; z=Z if f.i[Z] is not None else Fk; f.an(block((o[0]+.10,o[1],.13),(1.55,1.34,.30),'d_gummi',.10,farbe=sohle),Fk); f.an(block((o[0]+1.42,o[1],.13),(1.30,1.30,.30),'d_gummi',.12,farbe=sohle),z)
        if spitze: f.an(schlange(glatt([(o[0]+1.55,o[1],.45),(o[0]+2.15,o[1],.50),(o[0]+2.50,o[1],.85),(o[0]+2.35,o[1],1.15)],7),np.linspace(.36,.08,7),'d_metall',8,farbe=rand),z)
def panzerarm(f,v,farbe,l=1.7,r=1.0,reihen=3,stoff='d_lamelle',rand=GOLDD,**k):
    """Schulterklappe aus uebereinander liegenden Lagen, die am Oberarm herabhaengen"""
    a,b,h,A,H,d,e1,e2=f.achse(v); ob=vek((0,0,1))-d*d[2]; ob/=np.linalg.norm(ob)
    for i in range(reihen):
        t0=-.35+i*l/reihen*.86; t1=t0+l/reihen*1.25; G=[[A+d*t+(e1*math.sin(w)*.92+ob*math.cos(w))*(r+.10*(reihen-i)*.5+.12*(t-t0)) for w in np.radians(np.linspace(-108,108,11))] for t in np.linspace(t0,t1,4)]
        f.an([Stueck(G,stoff,tuple(A+d*(t0+t1)/2-ob*.2),**({'farbe':farbe} if farbe else {}),**k),seil([g+0 for g in G[-1]],.065,'d_metall',5,farbe=rand)],a)
def ueberarm(f,v,stoff,l=2.5,r=(.80,1.28),**k):
    """Tuch, das ueber Schulter und Oberarm faellt (weiter Schlauch mit Goldsaum)"""
    a,b,h,A,H,d,e1,e2=f.achse(v); Z=[(A+d*t-vek((0,0,1))*s,e1,e2,q,q,q*1.05,2.1,f.i[a]) for t,q,s in((-.80,.02,-.05),(-.76,.40,-.05),(-.60,.66,-.04),(-.25,r[0]+.06,0),(.3,r[0]+.10,.02),(1.2,(r[0]+r[1])/2+.02,.10),(l,r[1],.26))]; s=loft(Z,stoff,16,**k); f.an(s,a); i=Stueck(s.P[3:]*1.,'d_seide','innen',zu=True,farbe=(56,26,30),muster=0,dichte=.4); i.K=list(s.K[3:]); f.S.append(i); f.an(seil(s.P[-1],.065,'d_metall',5,farbe=GOLDD),a)
