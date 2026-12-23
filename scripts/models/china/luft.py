"""Chinas Luftwaffe nach echten Vorbildern: J-20, H-6K/H-6A, Wing Loong, Z-10, Sechsfach-Kopter; dazu Drachenluftschiff, Y-20, Z-18 und H-20.
Jede Funktion bekommt die Fassung (C, P, I, N) -> (Stuecke, Knochen). Lacke: C grau gezackt, P Stahlgrau, I Gruen und Sand, N Atomweiss."""
import stil
from stil import *
from form import FARBE
LACK=dict(C=dict(sand=(104,114,120),hell=(134,144,148),oliv=(78,86,92),graugruen=(92,102,106),grau=(128,134,134)),
          P=dict(sand=(74,80,84),hell=(100,108,112),oliv=(54,58,62),graugruen=(66,72,76),grau=(118,122,122)),
          I=dict(sand=(112,122,76),hell=(150,152,102),oliv=(84,94,58),graugruen=(100,108,72),grau=(130,130,112)),
          N=dict(sand=(172,177,174),hell=(190,193,189),oliv=(150,158,158),graugruen=(182,188,186),grau=(160,166,166)))
GRUEN=dict(C=dict(sand=(74,86,58),hell=(96,108,72),oliv=(56,66,44),graugruen=(66,76,54),grau=(108,112,102)))      # Hubschrauber des Heeres
ZACKEN=dict(C=((72,80,88),(124,134,138)),P=((52,56,60),),I=((84,72,48),(66,78,46)),N=())
def _zahl(s):
    """Ziffern aus 3x7 Punkten"""
    T=dict(zip('0123456789',('7555557','2622227','7117447','7117117','5557111','7447117','7447557','7112222','7557557','7557117'))); G=np.zeros((7,4*len(s)-1),bool)
    for i,z in enumerate(s):
        for y,q in enumerate(T[z]):
            for x in range(3): G[y,4*i+x]=int(q)>>(2-x)&1
    return G
def _lack(st,H,B,D,pos,nor,maske,rng):
    """Grundlack (wie das umgebende Blech) mit Zeichen darauf: Hoheitszeichen, Bordnummer oder Drachenauge"""
    I=stil.blech(Stueck(st.P,st.k.get('auf','sand'),('dir',0,0,1),platten=99,niet=0),H,B,D,pos,nor,np.ones_like(maske),rng,0); yy,xx=np.mgrid[:H,:B]; a,b=st.gr; u=xx/max(1,B-1); v=yy/max(1,H-1)       # Bild: x = hoch (o), y = nach rechts (q)
    #       # u laengs dv, v laengs du
    if st.stil=='hoheit':               # Stern zwischen zwei Balken, gold gerandet
        L=(v-.5)*b; Q=(u-.5)*a; r0=a*.5; r=np.hypot(L,Q); w=np.arctan2(L,Q)%(2*math.pi); q=np.abs(L)
        for f,g in(((226,178,56),0.),((184,28,20),a*.055)):
            m=stil._stern(r/r0,w,.98-g/r0*2.1)|((q>r0*.80+g)&(q<b*.5-g)&(np.abs(Q)<r0*.32-g)); I=np.where(m[...,None],c(f)*(.86+.2*rng.random((H,B,1))),I)
    else:
        G=_zahl(st.k['zahl']); 
        uu,vv=v,1-u; G=np.pad(G,1); m=G[np.clip((vv*G.shape[0]).astype(int),0,G.shape[0]-1),np.clip((uu*G.shape[1]).astype(int),0,G.shape[1]-1)]; I=np.where(m[...,None],c(st.k.get('farbe',(232,190,60))),I)
    return I
stil.EXTRA.update(hoheit=_lack,nummer=_lack)
def hoheit(m,ax,oben,h,**k):
    """Hoheitszeichen der Luftwaffe: m Mitte, ax nach aussen, oben = Richtung der Sternspitze, h Hoehe"""
    m,ax,o=c(m,float),c(ax,float),c(oben,float); ax/=np.linalg.norm(ax); o-=ax*(o@ax); o/=np.linalg.norm(o); q=np.cross(o,ax); m=m+ax*.05; l=h*1.05; return [Stueck([[m-o*h/2-q*l,m-o*h/2+q*l],[m+o*h/2-q*l,m+o*h/2+q*l]],'hoheit',('dir',*ax),dichte=1.9,**k)]
def nummer(m,ax,oben,h,zahl,**k):
    m,ax,o=c(m,float),c(ax,float),c(oben,float); ax/=np.linalg.norm(ax); o-=ax*(o@ax); o/=np.linalg.norm(o); q=np.cross(o,ax); m=m+ax*.05; l=h*.31*len(zahl); return [Stueck([[m-o*h/2-q*l,m-o*h/2+q*l],[m+o*h/2-q*l,m+o*h/2+q*l]],'nummer',('dir',*ax),dichte=1.7,zahl=zahl,**k)]
def lackieren(f,heer=False):
    """Farben des Baumusters einschalten (innerhalb von stil.fassung)"""
    FARBE.update((GRUEN if heer else {}).get(f) or LACK[f]); stil.PAL[f]['fleck'],alt=(ZACKEN[f] if not heer or f!='C' else ()),stil.PAL[f]['fleck']; return alt
NR=dict(C='78',P='61',I='54',N='20')
def wanne_(sek,stil,v,innen):
    """Einlaufkasten einer Seite: (x, unten, oben, Breite unten, Breite oben)"""
    S=[]
    for a,b in zip(sek,sek[1:]):
        S.append(viereck((a[0],v*a[3],a[1]),(b[0],v*b[3],b[1]),(b[0],v*b[4],b[2]),(a[0],v*a[4],a[2]),stil,(0,v,0))); S.append(viereck((a[0],v*innen,a[2]),(b[0],v*innen,b[2]),(b[0],v*b[4],b[2]),(a[0],v*a[4],a[2]),stil,(0,0,1))); S.append(viereck((a[0],v*innen*.6,a[1]),(b[0],v*innen*.6,b[1]),(b[0],v*b[3],b[1]),(a[0],v*a[3],a[1]),'dunkel',(0,0,-1),dichte=.5))
    return S
def antenne_(x,y,z,h,**k): return rohr((x,y,z),(x-.2*h,y,z+h),.05,'stahl',4,enden=False,**k)
def flosse(x0,c0,x1,c1,y,z,h,neig,stil,**k):
    """Seitenflosse, um neig Grad nach aussen geneigt (Vorzeichen von y)"""
    s=np.sign(y) or 1; a=math.radians(neig); return fluegel(x0,c0,x1,c1,0,h,lambda x,q,t:(x,y+s*q*math.sin(a)+t*math.cos(a),z+q*math.cos(a)-s*t*math.sin(a)),stil,.34,.16,ns=3,**k)

# ------------------------------------------------------------------ J-20: lang, flach, Entenfluegel weit vorn, Rautenquerschnitt
def drache(f):
    Z=3.2; S=[]; A_=((-17,0,Z),(6,5,3),.6); W=(1,-1)
    S.append(rumpf([(23.6,Z+.05,.04,.03,.03,1.5),(22.4,Z+.08,.50,.32,.26,1.45),(19.6,Z+.15,1.22,.78,.62,1.45),(16.0,Z+.25,1.85,1.15,.98,1.5),(12.0,Z+.35,2.15,1.35,1.2,1.7),(8.6,Z+.35,2.4,1.38,1.35,2.2)],'sand',24,platten=5))
    S.append(rumpf([(8.8,Z+.35,2.4,1.38,1.35,2.2),(5.6,Z+.35,3.5,1.40,1.55,3.0),(0,Z+.35,3.75,1.42,1.65,3.4),(-8,Z+.35,3.7,1.30,1.55,3.6),(-14.0,Z+.4,3.2,1.10,1.25,3.4),(-16.6,Z+.4,2.7,.95,1.05,3.2)],'sand',24,platten=6,russ=[A_]))
    S.append(rumpf([(17.4,Z+1.05,.10,.10,.2,2),(16.2,Z+1.12,.62,.55,.3,2.1),(14.0,Z+1.3,1.0,1.10,.4,2.1),(11.6,Z+1.45,1.05,1.15,.4,2.1),(9.4,Z+1.5,.88,.80,.4,2.1),(7.8,Z+1.5,.6,.4,.4,2.1)],'glas',18,rahmen=(.995,),dichte=1.3))
    S.append(rumpf([(9.6,Z+1.4,.9,.75,.4,2.2),(4,Z+1.5,1.05,.62,.4,2.4),(-6,Z+1.4,.8,.42,.4,2.6),(-14,Z+1.2,.35,.2,.3,2.4)],'hell',12,platten=5))
    for v in W:
        # Einlauf ohne Spalt (Beule am Rumpf), nach vorn unten gezogen
        S+=wanne_([(10.8,Z-.95,Z+.85,2.0,3.05),(8.6,Z-1.2,Z+.95,2.35,3.55),(3.4,Z-1.3,Z+1.0,2.6,3.75)],'hell',v,1.7); S.append(viereck((10.82,v*1.75,Z-.92),(10.82,v*2.05,Z-.95),(10.82,v*3.0,Z+.82),(10.82,v*2.0,Z+.82),'schwarz',(1,0,0))); S.append(rumpf([(11.6,Z+.1,.05,.05,.05),(10.4,Z+.1,.42,.6,.6),(9.0,Z+.1,.2,.3,.3)],'sand',10,cy=v*1.95))
        L=links if v>0 else rechts
        S+=fluegel(11.6,4.6,7.4,1.5,2.6,8.0,L(Z+.95,.10),'oliv',.30,.12,ns=3,platten=3,kappe='oliv')
        l=L(Z+.55,-.035); S+=fluegel(4.6,17.4,-6.8,5.2,3.2,10.6,l,'sand',.60,.30,ns=6,platten=5,russ=[A_]); S+=fluegel(-6.8,5.2,-9.0,2.6,10.6,12.4,l,'team',.30,.16,ns=2,kappe='team')
        S+=flosse(-10.2,5.4,-14.2,2.6,v*3.35,Z+1.0,3.5,27,'sand',platten=3,kappe='sand'); a=math.radians(27); S+=flosse(-14.2,2.6,-15.4,1.7,v*(3.35+3.5*math.sin(a)),Z+1.0+3.5*math.cos(a),1.0,27,'team',kappe='team')
        n=(0,v*math.cos(a),-math.sin(a)); S+=hoheit((-13.6,v*(3.35+1.9*math.sin(a)+.18),Z+1.0+1.9*math.cos(a)-.05),n,(0,0,1),1.35)
        S+=flosse(-10.6,3.6,-12.8,1.8,v*3.0,-(-Z+1.0)+.0,.0001,0,'oliv') if 0 else fluegel(-11.4,3.6,-13.4,1.9,0,1.7,lambda x,s,t,v=v:(x,v*(3.0+s*.45)+t,Z-.75-s),'oliv',.2,.12,ns=1,kappe='oliv')
        S+=hoheit((-4.9,v*7.0,Z+.55-.035*7.4+.24),(0,v*.05,1),(1,0,0),1.8); S+=nummer((14.2,v*2.0,Z+.42),(.05,v,.35),(0,0,1),.85,NR[f]+'2'+('34' if f in'CP' else '06'))
        S+=[rumpf([(-16.4,Z+.4,1.28,1.08,1.08),(-17.8,Z+.4,1.20,1.04,1.04),(-19.4,Z+.4,.95,.86,.86)],'duese',18,cy=v*1.42),scheibe((-19.2,v*1.42,Z+.4),(-1,0,0),.84,'glut',14)]
        S+=kiste((-1.6,v*6.2,Z+.0),(4.4,.22,.55),'grau',seiten='xXyYz'); S+=lenkwaffe((-5.0,v*6.2,Z-.55),7.2,.30); S+=kiste((-3.8,v*8.7,Z-.05),(3.6,.2,.5),'grau',seiten='xXyYz'); S+=lenkwaffe((-7.0,v*8.7,Z-.52),6.2,.24)
        S+=rohr((-5.0,v*2.7,Z-1.0),(-5.4,v*3.0,1.0),.17,'stahl',6,enden=False)+rad((-5.4,v*3.15,.95),.95,.55)
    S+=rohr((13.0,0,Z-.7),(13.3,0,.8),.13,'stahl',6,enden=False)+rad((13.3,.24,.7),.7,.3)+rad((13.3,-.24,.7),.7,.3)
    if f=='P':
        for v in W: S+=kiste((12.6,v*2.35,Z+.35),(5.4,.2,1.0),'grau',dreh_=-v*5,platten=2.4)+rohr((7.4,v*4.0,Z-.4),(14.6,v*3.4,Z-.4),.18,'lauf',8)+kiste((6.6,v*4.0,Z-.35),(3.4,.9,.8),'grau',platten=2)+kiste((-2.4,v*5.2,Z+.72),(6.6,2.2,.16),'grau',dreh_=-v*18,seiten='xXyYZ',platten=2.4)
    if f=='I':
        for v in W: S+=[dreh((-4.6,v*4.4,Z-1.35),(1,0,0),[(0,.5),(.3,.72),(4.2,.72),(4.6,.62)],'oliv',14),scheibe((.02,v*4.4,Z-1.35),(1,0,0),.62,'siebloch',14,dichte=1.4)]
    if f=='N':
        S+=leucht((-7.4,0,Z+1.85),5.4,.50,(1,0,0))
        for v in W: S.append(scheibe((-8.6,v*4.9,Z+.86),(0,0,1),1.0,'strahlen',18,dichte=1.6))
    return S,dict(ENGINE01=(-18,0,Z),SMOKE01=(4,0,Z+2),SMOKE02=(-8,1,Z+1.6),WINGTIP01=(-11,12.4,Z+.1),WINGTIP02=(-11,-12.4,Z+.1),WEAPONA01=(-1,6.2,Z-.6),WEAPONA02=(-1,-6.2,Z-.6),WEAPONA03=(-3,8.7,Z-.6),WEAPONA04=(-3,-8.7,Z-.6))
# ------------------------------------------------------------------ H-6: K mit Radarnase und Marschflugkoerpern, A (Atomgeneral) mit Glasnase in Weiss
def donner(f):
    Z=5.0; S=[]; W=(1,-1); T={v:((-7,v*3.4,Z+.4),(8,2.6,2.6),.6) for v in W}; k_=f!='N'
    S.append(rumpf([(17.4,Z-.0,2.35,2.35,2.35),(12,Z+.1,2.5,2.6,2.5),(0,Z+.1,2.5,2.6,2.5),(-10,Z+.4,2.2,2.3,2.05),(-19,Z+1.1,1.35,1.5,1.3),(-25,Z+1.7,.75,.95,.75)],'sand',22,platten=7,russ=list(T.values())))
    if k_: S+=[rumpf([(25.2,Z-.55,.05,.05,.05),(24.6,Z-.52,.72,.68,.70),(23.0,Z-.42,1.45,1.32,1.40),(20.6,Z-.2,2.05,1.95,2.0),(19.4,Z-.1,2.22,2.15,2.2)],'graugruen',22,platten=99,tarn=0),rumpf([(19.4,Z-.1,2.22,2.15,2.2),(17.4,Z,2.35,2.35,2.35)],'sand',22)]
    else: S+=[rumpf([(25.0,Z-.5,.05,.05,.05),(24.5,Z-.5,.80,.76,.80),(23.0,Z-.4,1.55,1.42,1.5),(21.6,Z-.3,1.9,1.78,1.85)],'glas',20,rahmen=(.05,.5,.97),laengs=(.05,.17,.3,.42,.55,.67,.8,.92),ref=(22,0,Z-.4)),rumpf([(21.6,Z-.3,1.9,1.78,1.85),(19.4,Z-.1,2.22,2.15,2.2),(17.4,Z,2.35,2.35,2.35)],'sand',22)]
    S.append(rumpf([(21.0,Z+1.6,.5,.2,.4,2.8),(19.8,Z+1.95,1.4,.90,.4,3),(17.8,Z+2.2,1.6,.95,.4,3),(15.4,Z+2.2,1.3,.6,.4,3)],'glas',18,rahmen=(.03,.42,.97),laengs=(.38,.46,.54,.62),dichte=1.2)); S.append(rumpf([(15.8,Z+2.2,1.3,.62,.4,3),(6,Z+2.3,1.1,.45,.4,3),(-13,Z+2.4,.6,.4,.4,2.6)],'hell',12,platten=6))
    for v in W:
        L=links if v>0 else rechts; l=L(Z+.45,-.02)
        # Triebwerk in der Fluegelwurzel: grosser ovaler Einlauf neben dem Rumpf
        S+=[rumpf([(8.7,Z+.35,1.62,1.5,1.5,2.4),(9.1,Z+.35,1.78,1.66,1.66,2.4),(8.4,Z+.35,1.95,1.85,1.85,2.4)],'stahl',18,cy=v*3.55,ref=(5,v*3.55,Z)),scheibe((8.2,v*3.55,Z+.35),(1,0,0),1.6,'rippen',18),rumpf([(8.4,Z+.35,1.95,1.85,1.85,2.4),(2,Z+.4,2.05,1.95,1.9,2.6),(-6,Z+.4,1.7,1.6,1.55,2.4),(-10.4,Z+.4,1.25,1.2,1.2,2.2)],'graugruen',18,cy=v*3.55,platten=4,tarn=0,russ=[T[v]]),rumpf([(-10.4,Z+.4,1.25,1.2,1.2),(-12.0,Z+.4,1.0,.98,.98)],'duese',16,cy=v*3.55),scheibe((-11.8,v*3.55,Z+.4),(-1,0,0),.92,'glut',14)]
        S+=fluegel(7.4,13.4,-3.4,8.0,4.6,14.0,l,'sand',1.30,.75,ns=6,platten=6.5,russ=[T[v]]); S+=fluegel(-3.4,8.0,-9.4,5.0,14.0,20.4,l,'sand',.75,.5,ns=3,platten=6); S+=fluegel(-9.4,5.0,-13.0,3.4,20.4,24.0,l,'team',.5,.25,ns=2,kappe='team')
        for y,x in((9.0,2.4),(15.6,-4.6)): S+=kiste((x-3.2,v*y,Z+1.0-.02*y),(8.6-.25*y,.16,.8),'grau')         # Grenzschichtzaeune
        S.append(rumpf([(-.4,Z+.2,.1,.1,.1),(-2.2,Z+.2,.80,.80,.80),(-9.6,Z+.2,.88,.88,.88),(-15.2,Z+.2,.1,.1,.1)],'graugruen',14,cy=v*12.2,platten=3,tarn=0))
        S+=fluegel(-19.4,5.4,-24.2,2.8,1.0,8.4,L(Z+2.0,.08),'sand',.5,.25,ns=3,platten=4,kappe='sand')
        S+=hoheit((-7.4,v*17.0,Z+.66),(0,0,1),(1,0,0),2.1); S+=hoheit((-14.2,v*1.95,Z+.8),(-.06,v,0),(0,0,1),1.75); S+=nummer((13.4,v*2.52,Z+.7),(0,v,.05),(0,0,1),1.35,('4' if k_ else '5')+NR[f]+'71')
        S+=rohr((-5.0,v*12.2,Z-.5),(-5.0,v*12.2,1.2),.22,'stahl',6,enden=False)
        for x in(-3.9,-6.1): S+=rad((x,v*12.2,1.1),1.1,.8)
        for y,x in((7.4,-1.0),(17.0,-7.6))[:2 if f in'CP' else 0]:           # Marschflugkoerper CJ-10
            S+=kiste((x,v*y,Z-.55),(3.2,.3,1.0),'grau',seiten='xXyY'); q='rakete' if f=='C' else 'gefechtskopf'; S+=[dreh((x-4.6,v*y,Z-1.6),(1,0,0),[(0,.35),(.4,.58),(7.6,.58),(8.8,.36),(9.4,.03)],q,14),scheibe((x-4.6,v*y,Z-1.6),(-1,0,0),.36,'schwarz',10)]
            for s in W: S+=fluegel(x+.6,1.3,x-.6,.9,.5,2.0,(links if s>0 else rechts)(Z-1.6),'grau',.14,.08,ns=1,kappe='grau') if 0 else [Stueck([[(x+.9,v*y+s*.5,Z-1.6),(x-.6,v*y+s*2.1,Z-1.6)],[(x-.4,v*y+s*.5,Z-1.6),(x-1.4,v*y+s*2.1,Z-1.6)]],'grau',('dir',0,0,o),dichte=.6) for o in W]
        if f=='I':
            for y,x in((7.4,-1.0),(17.0,-7.6)): S+=[q for d in(.75,-.75) for q in lenkwaffe((x-2.8,v*y+d,Z-1.4),5.6,.52,'bombe')]+kiste((x,v*y,Z-.6),(3.0,1.4,.7),'grau')
    h=hoch(); S+=fluegel(-13.4,10.4,-20.6,6.0,Z+2.3,Z+7.4,h,'sand',.75,.5,ns=3,platten=5,kappe='sand'); S+=fluegel(-20.6,6.0,-23.6,4.2,Z+7.4,Z+9.6,h,'team',.5,.3,ns=2,kappe='team')
    for v in W: S+=hoheit((-20.4,v*.34,Z+5.4),(0,v,0),(0,0,1),1.9)
    S+=[rumpf([(-24.8,Z+1.7,.78,.98,.78),(-26.2,Z+1.7,.82,.92,.76),(-27.0,Z+1.65,.3,.3,.3)],'glas' if not k_ else 'grau',14,rahmen=(.1,.6),laengs=(.3,.5,.7),ref=(-25.6,0,Z+1.7))]
    if not k_:
        for v in W: S+=rohr((-26.6,v*.25,Z+1.5),(-29.0,v*.25,Z+1.5),.10,'lauf',5)
    S+=rohr((18.2,0,Z-2.1),(18.4,0,1.0),.22,'stahl',6,enden=False)+rad((18.4,.5,.95),.95,.55)+rad((18.4,-.5,.95),.95,.55)
    if f=='N':
        S.append(viereck((9,-1.2,Z-2.34),(-7,-1.2,Z-2.2),(-7,1.2,Z-2.2),(9,1.2,Z-2.34),'schwarz',(0,0,-1),dichte=.4)); S+=leucht((-3.2,0,Z-3.25),8.4,1.15,(1,0,0),16)
        for v in W: S.append(viereck((9,v*1.25,Z-2.3),(-7,v*1.25,Z-2.1),(-7,v*2.3,Z-3.6),(9,v*2.3,Z-3.7),'sand',(0,v,-.3))); S.append(viereck((9,v*1.22,Z-2.3),(-7,v*1.22,Z-2.1),(-7,v*2.27,Z-3.6),(9,v*2.27,Z-3.7),'warn',(0,-v,.3),dichte=.6)); S.append(scheibe((6.6,v*2.62,Z-.2),(0,v,0),1.0,'strahlen',18,dichte=1.6))
    return S,dict(ENGINE01=(-9,3.5,Z+.4),ENGINE02=(-9,-3.5,Z+.4),SMOKE01=(-2,3.5,Z+2),SMOKE02=(-12,0,Z+2.4),WINGTIP01=(-16,24,Z),WINGTIP02=(-16,-24,Z),WEAPONA01=(1,0,Z-3))
# ------------------------------------------------------------------ Wing Loong: dicke Nase, lange schmale Fluegel, V-Leitwerk, Druckschraube
def hornisse(f):
    Z=2.9; S=[]; W=(1,-1)
    S.append(rumpf([(9.0,Z+.25,.05,.05,.05),(8.6,Z+.25,.55,.50,.50),(7.4,Z+.35,.95,.98,.90),(5.4,Z+.35,1.08,1.18,1.0),(3.0,Z+.2,1.0,1.02,.95),(-1,Z,.88,.80,.85),(-6,Z,.72,.72,.70),(-9.4,Z,.50,.52,.50),(-10.0,Z,.3,.3,.3)],'sand',20,platten=4))
    S+=[dreh((7.3,0,Z-1.0),(0,0,1),[(0,.04),(.10,.36),(.45,.52),(.85,.42)],'dunkel',14),scheibe((7.75,0,Z-.62),(1,0,-.1),.24,'bildschirm',10)]
    S.append(rumpf([(-3.2,Z+.9,.15,.1,.2),(-3.8,Z+1.0,.45,.42,.3),(-6.6,Z+.9,.42,.36,.3),(-8.4,Z+.6,.2,.1,.2)],'hell',12)); S.append(scheibe((-3.75,0,Z+1.05),(1,0,.1),.36,'schwarz',10))
    for v in W:
        L=links if v>0 else rechts; l=L(Z+.05,.018); S+=fluegel(1.5,2.6,.55,1.5,.7,10.6,l,'sand',.38,.2,ns=5,platten=3.4,kappe='sand'); S+=fluegel(.55,1.5,.1,1.0,10.6,13.6,l,'team',.2,.12,ns=2,kappe='team')
        S+=flosse(-7.0,2.2,-9.3,1.2,v*.35,Z+.3,3.3,44,'sand',platten=2.4,kappe='team'); S+=hoheit((-.35,v*8.4,Z+.36),(0,0,1),(1,0,0),1.05); S+=nummer((1.6,v*.99,Z+.1),(0,v,.0),(0,0,1),.62,'0'+NR[f])
        for i,y in enumerate((3.4,5.4)):
            z=Z-.55; S+=kiste((.1,v*y,z+.25),(1.6,.16,.5),'grau',seiten='xXyY')
            if f in'CP' or i: S+=[q for d in(.24,-.24) for q in lenkwaffe((-1.7,v*y+d,z-.15),3.3,.17,'rakete' if f!='P' else 'gefechtskopf')]
            elif f=='I': S+=[dreh((-1.5,v*y,z-.35),(1,0,0),[(0,.32),(.15,.42),(2.6,.42),(2.8,.36)],'oliv',12),scheibe((1.32,v*y,z-.35),(1,0,0),.36,'siebloch',12,dichte=1.6)]
            else: S+=leucht((-1.5,v*y,z-.35),2.8,.34,(1,0,0),10)
        S+=rohr((-1.8,v*.6,Z-.6),(-2.0,v*1.5,.5),.09,'stahl',5,enden=False)+rad((-2.0,v*1.6,.5),.5,.28)
    S+=rohr((5.4,0,Z-.7),(5.5,0,.45),.09,'stahl',5,enden=False)+rad((5.5,0,.42),.42,.25); S+=[dreh((-10.0,0,Z),(-1,0,0),[(0,.34),(.5,.28),(.9,.03)],'stahl',10,knochen='PROP01')]+rotor((-10.3,0,Z),1.9,3,'PROP01',(-1,0,0),breit=.24,saebel=.03)
    S+=antenne_(-1,0,Z+.8,1.2)
    return S,dict(PROP01=(-10.3,0,Z),SMOKE01=(-5,0,Z+1),WEAPONA01=(1.6,3.4,Z-.8),WEAPONA02=(1.6,-3.4,Z-.8),WINGTIP01=(0,13.6,Z),WINGTIP02=(0,-13.6,Z))
# ------------------------------------------------------------------ Z-10: sehr schmal, kantig, zwei Mann hintereinander, Fuenfblattrotor
def wolf(f):
    Z=3.7; S=[]; W=(1,-1); A_=((-3.4,0,Z+1.8),(4,3,1.6),.6)
    S+=wanne([(13.0,Z-1.25,Z-.55,.45,.40),(11.6,Z-1.6,Z-.05,.80,.75),(8.6,Z-1.75,Z+.75,1.0,1.0),(3.6,Z-1.7,Z+1.5,1.15,1.15),(-3.0,Z-1.45,Z+1.5,1.15,1.05),(-7.2,Z-.7,Z+1.35,.80,.70),(-10.0,Z+.0,Z+1.3,.5,.42),(-17.6,Z+.6,Z+1.3,.32,.26)][::-1],'sand',platten=4)
    for (x0,z0),(x1,z1),(x2,z2),(x3,z3) in(((11.0,Z+.02),(9.6,Z+1.15),(7.9,Z+1.25),(7.5,Z+.7)),((7.7,Z+.75),(6.3,Z+2.15),(4.4,Z+2.25),(3.7,Z+1.45))):      # kantige Kanzeln: Scheibe, Dach, Seiten
        b0,b1=.80,.55; S.append(viereck((x0,-b0,z0),(x0,b0,z0),(x1,b1,z1),(x1,-b1,z1),'glas',(1,0,.7),rahmen=(.02,.98),laengs=(.03,.97),glatt=False)); S.append(viereck((x1,-b1,z1),(x1,b1,z1),(x2,b1,z2),(x2,-b1,z2),'glas',(0,0,1),rahmen=(.02,.98),laengs=(.03,.97),glatt=False)); S.append(viereck((x2,-b1,z2),(x2,b1,z2),(x3,b0,z3),(x3,-b0,z3),'hell',(-1,0,.6),glatt=False))
        for v in W: S.append(viereck((x0,v*b0,z0),(x3,v*(b0+.15),z3),(x2,v*b1,z2),(x1,v*b1,z1),'glas',(0,v,.2),rahmen=(.02,.5,.98),laengs=(.03,.97),glatt=False))
    S+=wanne([(-6.4,Z+1.2,Z+1.7,.5,.4),(-3.6,Z+1.4,Z+2.5,1.0,.7),(1.6,Z+1.4,Z+2.6,1.0,.75),(3.4,Z+1.4,Z+2.0,.7,.5)],'hell',platten=3)
    for v in W:
        S+=wanne([(-4.0,Z+.9,Z+2.1,.45,.35),(-2.6,Z+.7,Z+2.35,.62,.5),(2.2,Z+.7,Z+2.35,.62,.5)],'oliv',vorn='siebloch',cy=v*1.6,platten=2.4,russ=[A_]); S+=rohr((-3.4,v*1.7,Z+1.8),(-4.7,v*2.1,Z+2.6),.42,'duese',10,enden=False)+[scheibe((-4.7,v*2.1,Z+2.6),(-.8,v*.25,.5),.40,'schwarz',10)]
        L=links if v>0 else rechts; S+=fluegel(1.4,2.4,1.0,1.8,1.0,4.6,L(Z-.05,-.04),'sand',.4,.3,ns=1,platten=2.4,kappe='sand'); S+=fluegel(1.0,1.8,.8,1.6,4.6,5.2,L(Z-.05,-.04),'team',.3,.28,ns=1,kappe='team')
        S+=wanne([(8.0,Z-1.65,Z-.55,.18,.30),(-1.6,Z-1.4,Z-.2,.18,.34)][::-1],'graugruen',cy=v*1.18,platten=2.4)               # Backen fuer Munition
        S+=fluegel(-14.8,1.7,-15.2,1.4,.3,2.7,L(Z+1.0),'sand',.22,.16,ns=1,kappe='team')
        S+=hoheit((-6.2,v*.95,Z+.45),(-.10,v,.05),(0,0,1),1.0); S+=nummer((-12.6,v*.46,Z+.72),(-.03,v,.1),(0,0,1),.62,'LH'[0:0]+NR[f]+'10')
        y=v*3.0; z=Z-1.0; S+=kiste((.1,y,z+.75),(1.4,.2,.7),'grau',seiten='xXyY')
        if f in'CI': S+=[dreh((-1.7,y,z),(1,0,0),[(0,.42),(.2,.58),(2.9,.58),(3.2,.5)],'oliv',14),scheibe((1.52,y,z),(1,0,0),.5,'siebloch',14,dichte=1.5),scheibe((-1.7,y,z),(-1,0,0),.42,'dunkel',12)]
        if f=='P': S+=[q for d in(.36,-.36) for q in lenkwaffe((-2.2,y+d,z),4.6,.30,'gefechtskopf')]
        if f=='N': S+=leucht((-1.5,y,z),3.2,.5,(1,0,0),12)
        y=v*4.7; S+=kiste((-.1,y,Z-.75),(1.2,.9,.3),'grau'); S+=[q for d in(.34,-.34) for e in(.28,-.28) for q in lenkwaffe((-2.1,y+d,z-.10+e),3.8,.18)]      # acht HJ-10
        S+=rohr((2.4,v*.9,Z-1.4),(3.0,v*1.75,.85),.15,'stahl',6,enden=False)+rad((3.0,v*1.95,.8),.8,.45)
        if f=='P': S+=kiste((5.9,v*1.05,Z+.3),(3.6,.16,1.3),'grau',platten=1.8)
    h=hoch(); S+=fluegel(-15.4,2.9,-18.6,1.9,Z+1.1,Z+4.0,h,'team',.36,.24,ns=2,kappe='sand'); S+=fluegel(-15.6,1.8,-16.8,1.2,0,1.6,lambda x,s,t:(x,t,Z+.7-s),'oliv',.22,.14,ns=1,kappe='oliv'); S+=rohr((-16.4,0,Z+.2),(-16.8,0,.5),.12,'stahl',6,enden=False)+rad((-16.8,0,.5),.5,.3)
    S+=rohr((-18.4,.1,Z+3.2),(-18.4,.7,Z+3.2),.2,'stahl',7,knochen='ROTOR02')+rotor((-18.4,.7,Z+3.2),2.4,4,'ROTOR02',(0,1,0),breit=.26,saebel=.03)
    # Sensorkugel in der Nase, Kanone darunter
    S+=[dreh((12.6,0,Z-1.55),(0,0,1),[(0,.05),(.15,.45),(.6,.62),(1.0,.45)],'dunkel',14),scheibe((13.2,0,Z-1.0),(1,0,0),.28,'bildschirm',10),dreh((9.4,0,Z-2.35),(0,0,1),[(0,.35),(.2,.6),(.7,.65)],'dunkel',14)]+rohr((9.6,0,Z-2.1),(13.2,0,Z-2.25),.14,'lauf',8)+rohr((9.2,0,Z-2.1),(10.6,0,Z-2.15),.26,'stahl',8)
    S+=rohr((-.2,0,Z+2.5),(-.2,0,Z+3.7),.34,'stahl',10,knochen='ROTOR01')+rotor((-.2,0,Z+3.6),11.6,5,'ROTOR01',breit=.52,saebel=.05)+[dreh((-.2,0,Z+3.95),(0,0,1),[(0,.7),(.3,.7),(.5,.35),(.6,.02)],'dunkel',12,knochen='ROTOR01')]
    if f=='N': S.append(scheibe((-4.8,0,Z+2.12),(-.3,0,1),.5,'strahlen',16,dichte=1.8))
    return S,dict(ROTOR01=(-.2,0,Z+3.6),ROTOR02=(-18.4,.7,Z+3.2),ENGINE01=(-3,0,Z+2),SMOKE01=(-2,1,Z+2.4),SMOKE02=(-8,0,Z+1.4),WEAPONA01=(1.6,3.0,Z-1.0),WEAPONA02=(1.6,-3.0,Z-1.0),WEAPONB01=(13.2,0,Z-2.25))
# ------------------------------------------------------------------ Kunpeng (Panzergeneral): Y-20 als Kanonenflugzeug
def kunpeng(f):
    Z=5.6; S=[]; W=(1,-1)
    S.append(rumpf([(23.8,Z-.9,.05,.05,.05),(23.2,Z-.85,.95,.85,.85),(21.6,Z-.5,2.0,1.7,1.75,2.2),(19.0,Z,2.9,2.6,2.6,2.4),(15,Z+.1,3.3,3.2,3.1,2.6),(-6,Z+.1,3.3,3.2,3.1,2.8),(-13,Z+.9,2.6,2.5,2.2,2.6),(-20,Z+2.1,1.3,1.4,1.0,2.4),(-24.6,Z+2.9,.45,.6,.4,2)],'sand',24,platten=7))
    S.append(rumpf([(21.4,Z+1.05,1.0,.2,.4,3),(20.2,Z+1.55,1.75,.75,.5,3),(18.4,Z+2.0,2.1,.85,.6,3),(17.4,Z+2.2,2.0,.75,.6,3)],'glas',18,rahmen=(.03,.97),laengs=(.36,.45,.55,.64),dichte=1.2))
    S.append(rumpf([(8.6,Z+3.1,.9,.3,.4,3),(6.8,Z+3.4,1.9,.95,.5,3.2),(-2.6,Z+3.4,1.9,.95,.5,3.2),(-6.4,Z+3.0,.8,.3,.4,3)],'hell',14,platten=4))
    for v in W:
        L=links if v>0 else rechts; l=L(Z+4.1,-.055); S+=fluegel(6.4,9.0,-.6,5.0,1.2,14.6,l,'sand',1.1,.65,ns=6,platten=6); S+=fluegel(-.6,5.0,-3.6,3.6,14.6,20.6,l,'sand',.65,.42,ns=3,platten=5); S+=fluegel(-3.6,3.6,-5.4,2.4,20.6,23.6,l,'team',.42,.2,ns=2,kappe='team')
        for y,x in((7.4,6.6),(13.8,3.6)): S+=kiste((x-3.6,v*y,Z+3.1-.055*y),(4.4,.3,1.4),'grau',neig=8)+trieb(x,v*y,Z+2.2-.055*y,6.6,1.32,mantel='graugruen')
        S+=wanne([(-7,Z-3.0,Z-1.2,.4,.7),(-4.6,Z-3.4,Z-.9,.9,1.0),(3.6,Z-3.4,Z-.9,.9,1.0),(6.4,Z-3.0,Z-1.2,.4,.7)],'graugruen',cy=v*3.1,platten=4)
        for x in(2.6,.4,-1.8,-4.0): S+=rad((x,v*3.3,1.05),1.05,.8)
        S+=fluegel(-23.4,3.6,-26.4,2.0,0,7.4,L(Z+11.5,-.03),'sand',.4,.2,ns=3,platten=4,kappe='team')
        S+=hoheit((-1.6,v*17.6,Z+3.55),(0,0,1),(1,0,0),2.3); S+=hoheit((-22.0,v*.38,Z+7.6),(0,v,0),(0,0,1),1.9); S+=nummer((13.6,v*3.38,Z+.6),(0,v,.04),(0,0,1),1.5,'11'+NR[f]+'1')
        # vordere Kanzel aus Panzerplatten und Kinnrohr
        S+=kiste((16.4,v*3.22,Z-.4),(5.0,.2,2.6),'grau',dreh_=-v*4,platten=2.6)
    h=hoch(); S+=fluegel(-15.6,9.6,-21.8,6.6,Z+3.0,Z+10.0,h,'sand',.8,.6,ns=3,platten=5,kappe='sand'); S+=fluegel(-21.8,6.6,-23.0,5.6,Z+10.0,Z+11.6,h,'team',.6,.5,ns=1,kappe='team')
    # zwei lange Panzerkanonen unter dem Bug, links Fenster mit Gatling
    S+=wanne([(6.0,Z-4.2,Z-2.6,1.2,1.7),(8.0,Z-4.7,Z-2.6,1.7,2.0),(14.0,Z-4.6,Z-2.4,1.6,1.9),(15.6,Z-4.2,Z-2.4,1.2,1.5)],'grau',platten=2.6)
    for v in W: S+=geschuetz((15.0,v*.85,Z-3.5),(25.4,v*.85,Z-3.6),.38)
    S+=rad((19.4,.5,.85),.85,.55)+rad((19.4,-.5,.85),.85,.55)+rohr((19.2,0,Z-2.2),(19.4,0,.9),.22,'stahl',6,enden=False)
    return S,dict(ENGINE01=(-1,7.4,Z+2),ENGINE02=(-1,-7.4,Z+2),SMOKE01=(4,7,Z+3),SMOKE02=(-10,0,Z+3.5),WINGTIP01=(-8,23.6,Z+2.8),WINGTIP02=(-8,-23.6,Z+2.8),WEAPONA01=(25.6,.85,Z-3.6),WEAPONA02=(25.6,-.85,Z-3.6))
# ------------------------------------------------------------------ Sturmtraeger (Infanteriegeneral): Z-18, Bootsrumpf, drei Triebwerke, offene Tueren
def kranich(f):
    Z=4.2; S=[]; W=(1,-1); A_=((-1,0,Z+3.6),(6,3,2),.55)
    S.append(rumpf([(15.6,Z-.7,.05,.05,.05),(15.0,Z-.7,.95,.75,.7,2.4),(13.2,Z-.35,1.8,1.4,1.45,2.6),(10.8,Z,2.25,2.1,1.9,3),(6,Z+.1,2.4,2.3,2.05,3.6),(-6,Z+.1,2.4,2.3,2.05,3.6),(-9.6,Z+.7,1.9,1.75,1.4,3),(-14,Z+1.7,.95,1.0,.7,2.4),(-21.4,Z+2.6,.45,.55,.4,2)],'sand',22,platten=5,russ=[A_]))
    S.append(rumpf([(14.2,Z+.45,.9,.25,.5,3),(12.8,Z+.95,1.65,.95,.6,3.2),(10.6,Z+1.35,2.0,1.0,.6,3.4)],'glas',18,rahmen=(.03,.5,.97),laengs=(.3,.42,.5,.58,.7),dichte=1.2))
    S.append(rumpf([(8.4,Z+2.6,.9,.4,.5,3),(6.6,Z+2.9,1.75,1.15,.6,3.2),(-3.6,Z+2.9,1.7,1.15,.6,3.2),(-8.0,Z+2.4,.7,.4,.5,3)],'hell',14,platten=3,russ=[A_]))
    for y in(1.0,0,-1.0): S+=[dreh((7.0,y,Z+3.35-.0*abs(y)),(1,0,0),[(0,.62),(.8,.62),(.95,.5)],'graugruen',12),scheibe((7.96,y,Z+3.35),(1,0,0),.5,'siebloch',12,dichte=1.4)]
    for v in W:
        S+=rohr((-2.4,v*1.3,Z+3.2),(-3.6,v*2.1,Z+3.6),.45,'duese',10,enden=False)
        S.append(viereck((4.6,v*2.44,Z-1.2),(1.4,v*2.44,Z-1.2),(1.4,v*2.44,Z+1.35),(4.6,v*2.44,Z+1.35),'schwarz',(0,v,0)))
        for x in(8.4,6.4,-1.0,-3.2,-5.4): S.append(scheibe((x,v*2.42,Z+.75),(0,v,0),.42,'glas',12,dichte=1.2)); S+=rohr((x,v*2.3,Z+.7),(x+.4,v*3.7,Z+.6),.085,'lauf',6) if x<0 else []
        S+=kiste((3.0,v*2.6,Z-1.1),(3.4,.3,.5),'grau')+rohr((3.0,v*2.3,Z-.1),(4.2,v*4.4,Z-.2),.12,'lauf',6)+kiste((2.9,v*2.5,Z-.1),(.6,.7,.5),'motor')
        S+=wanne([(-4.6,Z-2.0,Z-.4,.35,.5),(-3.4,Z-2.2,Z-.3,.6,.7),(1.0,Z-2.2,Z-.3,.6,.7),(2.4,Z-1.9,Z-.5,.3,.5)],'oliv',cy=v*2.9,platten=3); S+=rad((-3.2,v*3.1,.95),.95,.7)
        S+=kiste((-1.6,v*3.7,Z-.9),(1.6,1.2,.25),'grau')+[dreh((-3.4,v*4.2,Z-1.3),(1,0,0),[(0,.4),(.2,.55),(3.6,.55),(3.9,.48)],'oliv',14),scheibe((.52,v*4.2,Z-1.3),(1,0,0),.48,'siebloch',14,dichte=1.5)]
        S+=hoheit((-7.9,v*2.24,Z+.95),(-.16,v,.05),(0,0,1),1.35); S+=nummer((-14.6,v*.98,Z+1.85),(-.08,v,.05),(0,0,1),.95,NR[f]+'18'); S+=banner_((-1.8,v*2.44,Z-.05),(5.4,1.1),v)
    h=hoch(); S+=fluegel(-18.6,4.4,-22.6,2.6,Z+2.8,Z+6.6,h,'team',.5,.34,ns=2,kappe='sand'); S+=fluegel(-20.8,2.2,-21.4,1.6,.2,3.8,rechts(Z+5.8,.08),'sand',.28,.18,ns=1,kappe='sand')
    S+=rohr((-22.0,.1,Z+5.8),(-22.0,.8,Z+5.8),.24,'stahl',7,knochen='ROTOR02')+rotor((-22.0,.8,Z+5.8),2.9,5,'ROTOR02',(0,1,0),breit=.28,saebel=.03)
    S+=rohr((0,0,Z+3.9),(0,0,Z+5.3),.42,'stahl',10,knochen='ROTOR01')+rotor((0,0,Z+5.2),14.6,6,'ROTOR01',breit=.60,saebel=.04)+[dreh((0,0,Z+5.5),(0,0,1),[(0,.9),(.35,.9),(.6,.3)],'dunkel',12,knochen='ROTOR01')]
    S+=rad((11.6,.4,.8),.8,.45)+rad((11.6,-.4,.8),.8,.45)+rohr((11.4,0,Z-1.7),(11.6,0,.8),.17,'stahl',6,enden=False)+[dreh((13.6,0,Z-2.0),(0,0,1),[(0,.05),(.15,.4),(.55,.55),(.9,.5)],'dunkel',12)]+rohr((13.8,.0,Z-1.5),(16.8,.0,Z-1.6),.12,'lauf',6)
    return S,dict(ROTOR01=(0,0,Z+5.2),ROTOR02=(-22.0,.8,Z+5.8),SMOKE01=(-1,1,Z+4),SMOKE02=(-9,0,Z+2.6),WEAPONA01=(16.8,0,Z-1.6))
# ------------------------------------------------------------------ Sonnenwagen (Atomgeneral): H-20, geknickter Nurfluegler
def sonne(f):
    Z=3.6; S=[]; W=(1,-1); P=[(0,17.6,-5.4,2.4),(3.0,12.6,-7.4,2.2),(7.4,6.6,-6.0,1.5),(13.0,1.0,-7.4,.8),(21.6,-7.6,-12.0,.32)]          # y, Vorderkante, Hinterkante (gezackt), Dicke
    for v in W:
        for (ya,va,ha,da),(yb,vb,hb,db) in zip(P,P[1:]):
            F_=(0,.04,.14,.32,.60,1); tp=(0,.42,.86,1.,.68,.04)
            for o in W: S.append(Stueck([[(va+(ha-va)*q,v*ya,Z+o*da*t*(.62 if o>0 else .38)),(vb+(hb-vb)*q,v*yb,Z+o*db*t*(.62 if o>0 else .38))] for q,t in zip(F_,tp)],'sand' if o>0 else 'oliv',('dir',0,0,o),platten=6))
        S.append(Stueck([[(P[-1][1],v*21.6,Z),(P[-1][1]-1,v*22.6,Z)],[(P[-1][2],v*21.6,Z),(P[-1][2]-.4,v*22.6,Z)]],'team',('dir',0,0,1)))
        S.append(viereck((-3.6,v*15.8,Z+.42),(-5.6,v*18.8,Z+.32),(-10.0,v*18.8,Z+.22),(-7.4,v*15.8,Z+.25),'team',(0,0,1)))
        S+=[rumpf([(7.8,Z+1.15,1.3,.25,.5,3),(6.8,Z+1.3,1.55,.85,.5,3.4),(0,Z+1.2,1.5,.75,.5,3.4),(-5.4,Z+.5,1.1,.2,.4,3)],'hell',14,cy=v*3.8,platten=4),viereck((7.82,v*3.8-1.1,Z+1.05),(7.82,v*3.8+1.1,Z+1.05),(7.0,v*3.8+1.25,Z+2.0),(7.0,v*3.8-1.25,Z+2.0),'schwarz',(1,0,.5)),viereck((-5.0,v*3.8-1.1,Z+.60),(-5.0,v*3.8+1.1,Z+.60),(-6.4,v*3.8+.9,Z+.42),(-6.4,v*3.8-.9,Z+.42),'glut',(-.2,0,1))]
        S+=hoheit((-1.6,v*11.6,Z+.80),(0,v*.08,1),(1,0,0),2.7); S.append(scheibe((-1.2,v*7.4,Z+1.12),(0,v*.05,1),1.05,'strahlen',20,dichte=1.6)); S+=nummer((10.2,v*2.1,Z+1.35),(.15,v*.45,1),(1,0,0),.95,NR[f]+'20')
        S+=rohr((-2.6,v*4.6,Z-.6),(-2.8,v*4.8,1.0),.18,'stahl',6,enden=False)+rad((-2.8,v*4.8,.95),.95,.6)+rad((-4.6,v*4.8,.95),.95,.6)
    S.append(rumpf([(15.4,Z+.75,.25,.12,.3),(13.8,Z+1.15,1.25,.70,.4,2.4),(11.2,Z+1.45,1.5,.95,.5,2.4),(8.8,Z+1.5,1.35,.65,.5,2.4)],'glas',18,rahmen=(.97,),laengs=(.40,.5,.60),dichte=1.2)); S.append(rumpf([(9.4,Z+1.5,1.4,.7,.5,2.4),(4,Z+1.5,1.3,.55,.5,2.6),(-5,Z+.7,.6,.15,.3,2.6)],'hell',12,platten=5))
    S+=[dreh((1.6,0,Z+1.75),(0,0,1),[(0,1.25),(.35,1.2),(.45,.95)],'grau',20),scheibe((1.6,0,Z+2.18),(0,0,1),.95,'uran',20)]; S+=leucht((-3.6,0,Z-1.75),8.0,.95,(1,0,0),14)+kiste((.4,0,Z-.9),(6,1.2,.8),'grau')
    S+=rohr((10.4,0,Z-.6),(10.6,0,.9),.16,'stahl',6,enden=False)+rad((10.6,.35,.8),.8,.4)+rad((10.6,-.35,.8),.8,.4)
    return S,dict(ENGINE01=(-6,0,Z+.6),SMOKE01=(-1,3.8,Z+2),SMOKE02=(-3,-4,Z+1.6),WINGTIP01=(-10,21.6,Z),WINGTIP02=(-10,-21.6,Z),WEAPONA01=(0,0,Z-2))
# ------------------------------------------------------------------ Libelle: Sechsfach-Kopter wie ein Werksgeraet, je General ein anderes Geraet
def libelle(f):
    Z=2.3; S=[dreh((0,0,Z-.55),(0,0,1),[(0,.5),(.15,1.35),(.7,1.75),(1.1,1.65),(1.45,1.0),(1.55,.05)],'sand',18,platten=1.8),dreh((0,0,Z-.05),(0,0,1),[(0,1.78),(.3,1.78)],'team',18)]; K={}; R=3.9
    for i in range(6):
        a=math.radians(30+60*i); o=c((R*math.cos(a),R*math.sin(a),Z+.35)); k=f'ROTOR0{i+1}'; S+=rohr((1.3*math.cos(a),1.3*math.sin(a),Z+.1),o-(0,0,.1),.13,'grau',6,enden=False)+rohr(o-(0,0,.35),o+(0,0,.25),.30,'motor',9)+rotor(o+(0,0,.35),1.62,2,k,breit=.30,saebel=.05); K[k]=tuple(o+(0,0,.35))
    S+=[dreh((1.5,0,Z-.35),(1,0,-.25),[(0,.42),(.3,.42)],'dunkel',10),scheibe((1.8,0,Z-.42),(1,0,-.25),.34,'bildschirm',10)]
    for v in(1,-1): S+=rohr((1.6,v*1.1,Z-.4),(2.2,v*1.8,.12),.09,'stahl',5,enden=False)+rohr((-1.6,v*1.1,Z-.4),(-2.2,v*1.8,.12),.09,'stahl',5,enden=False)+rohr((3.0,v*1.8,.12),(-3.0,v*1.8,.12),.10,'stahl',5)
    if f=='C':
        for a in range(4): q=math.radians(45+90*a); S+=lautsprecher((1.7*math.cos(q),1.7*math.sin(q),Z+1.35),(math.cos(q),math.sin(q),-.1),.72)
        S.append(scheibe((0,0,Z+1.02),(0,0,1),.75,'sternrot',18,dichte=2))
    if f=='P':          # zwei Greifarme mit Schweissgeraet
        for v in(1,-1): S+=rohr((1.0,v*.8,Z-.6),(2.6,v*1.0,Z-1.3),.15,'warn',6)+rohr((2.6,v*1.0,Z-1.3),(3.9,v*.5,Z-1.0),.12,'stahl',6)+[dreh((3.9,v*.5,Z-1.0),(1,-v*.3,0),[(0,.1),(.5,.03)],'leuchte',6,farbe=(150,210,255))]
        S+=kiste((-1.0,0,Z-.95),(1.8,1.6,.8),'braun',platten=1.4)+[dreh((-.9,v*.5,Z+1.0),(0,0,1),[(0,.32),(.9,.32),(1.1,.12)],'rot' if v>0 else 'grau',9) for v in(1,-1)]
    if f=='I':          # sechslaeufige Gatling
        S+=[q for a in range(6) for q in rohr((.4,.22*math.cos(a*1.047),Z-1.0+.22*math.sin(a*1.047)),(4.2,.22*math.cos(a*1.047),Z-1.05+.22*math.sin(a*1.047)),.08,'lauf',5)]+[dreh((x,0,Z-1.02),(1,0,0),[(0,.38),(.2,.38)],'stahl',12) for x in(1.6,3.6)]+[dreh((-1.0,0,Z-1.0),(1,0,0),[(0,.3),(.2,.55),(1.4,.55),(1.6,.35)],'dunkel',12)]+kiste((-1.2,.95,Z-.95),(1.6,.7,.9),'munition')
    if f=='N': S+=leucht((0,0,Z+.7),1.9,.62,(0,0,1),12)+[dreh((0,0,Z-1.2),(0,0,1),[(0,.95),(.5,.5),(.7,.3)],'grau',14),scheibe((0,0,Z-1.2),(0,0,-1),.9,'uran',14)]
    return S,{**K,'SMOKE01':(0,0,Z+1),'WEAPONA01':(4.2 if f=='I' else 1.8,0,Z-1.0)}
# ------------------------------------------------------------------ Drachenluftschiff
def himmelsstimme(f):
    """China: rotes Drachenluftschiff mit Lautsprechern, Bannern und Gatlingtuermen"""
    Z=11; S=[]; P=[(24,.1),(23.2,1.5),(21,3.2),(17,4.9),(11,6.1),(3,6.6),(-6,6.3),(-14,5.0),(-20,3.1),(-24,1.2),(-25,.1)]; S.append(rumpf([(x,Z,r,r*.94,r*.94) for x,r in P],'rot',24,platten=6)); r_=lambda x:np.interp(-x,[-p[0] for p in P],[p[1] for p in P])
    for x in(16,8,-1,-10): R=r_(x); S.append(rumpf([(x+.45,Z,R*1.012+.02,R*.95+.05,R*.95+.05),(x-.45,Z,R*1.012+.02,R*.95+.05,R*.95+.05)],'gold',24))
    for v in(1,-1):
        S.append(Stueck([[(x,v*(r_(x)*math.cos(w)*1.02+.03),Z+r_(x)*.96*math.sin(w)+.02) for w in np.linspace(-.42,.42,6)] for x in np.linspace(7.2,-.2,6)],'team',('dir',0,v,0))); S.append(scheibe((12,v*(r_(12)+.10),Z+.2),(-.12,v,0),2.6,'sternrot',20,dichte=1.5)); S.append(scheibe((-5.6,v*(r_(-5.6)+.12),Z+.2),(.03,v,0),2.6,'sternrot',20,dichte=1.5))
        S+=fluegel(-15.5,8.2,-20.2,5.0,2.6,8.4,(links if v>0 else rechts)(Z),'rot',.55,.35,ns=2,kappe='gold')
        y=v*6.2; S+=rohr((-1,v*3.4,Z-5),(-1.4,y,Z-4.3),.3,'stahl',7,enden=False)+trieb(1.6,y,Z-4.2,5.6,1.0,mantel='oliv'); S+=rohr((-7.5,v*3.2,Z-4.8),(-7.9,y-.6*v,Z-4.3),.3,'stahl',7,enden=False)
        for x in(7.4,3.8,-3.6): S+=lautsprecher((x,v*3.0,Z-7.4),(.15,v,-.35),1.15)
        S+=[q for d_ in(0,1) for q in rohr((10.6,v*(.5+.4*d_),Z-9.0),(14.4,v*(.5+.4*d_),Z-9.3),.13,'lauf',6)]
    # Drachenkopf: Schnauze, Kiefer mit Zaehnen, Augen, Hoerner, Bart, Rueckenkamm
    S+=[rumpf([(29.6,Z-.5,.3,.3,.3),(29.2,Z-.4,1.5,.9,.7,2.6),(27.4,Z-.2,1.9,1.3,.9,2.8),(25.0,Z+.4,2.1,2.0,1.4,2.6),(21.6,Z+.6,3.1,3.0,2.2,2.4)],'rot',18,platten=99),rumpf([(28.6,Z-2.2,.3,.2,.3),(28.0,Z-2.2,1.35,.45,.6,2.6),(24.6,Z-2.0,1.8,.7,.9,2.6),(21.0,Z-1.4,2.4,1.2,1.5,2.4)],'rot',16,platten=99),kiste((25.4,0,Z-1.45),(5.4,2.4,.5),'gold')[4]]
    for v in(1,-1):
        S+=[dreh((25.6,v*1.55,Z+1.9),(.45,v*.8,.3),[(0,.95),(.35,.85),(.6,.3)],'hell',14),scheibe((25.6+.29,v*(1.55+.52),Z+1.9+.2),(.45,v*.8,.3),.52,'leuchte',12,farbe=(255,206,70)),dreh((29.0,v*.75,Z+.35),(.6,v*.3,.7),[(0,.5),(.4,.42),(.5,.2)],'gold',10)]
        for x in(28.4,27.4,26.4,25.4): S+=[dreh((x,v*1.25,Z-1.15),(0,v*.1,-1),[(0,.24),(.95,.02)],'putzc',6),dreh((x-.4,v*1.15,Z-1.8),(0,v*.1,1),[(0,.20),(.75,.02)],'putzc',6)]
        p=c((24.2,v*1.5,Z+2.9)); 
        for q,r0,r1 in(((-3.2,v*1.6,2.2),.55,.42),((-3.0,v*.9,.6),.42,.26),((-1.6,v*.2,1.6),.26,.05)): S+=[dreh(p,q,[(0,r0),(np.linalg.norm(q),r1)],'gold',9)]; p=p+c(q)
        p=c((28.8,v*1.4,Z-.6))
        for q in((-1.0,v*2.4,-1.2),(-3.4,v*1.6,-1.0),(-4.0,v*.2,.6)): S+=rohr(p,p+c(q),.13,'gold',5,enden=False); p=p+c(q)
        S+=[Stueck([[(22.6,v*(2.6+i*.55),Z+2.2-i*1.5),(22.6,v*(3.4+i*.35),Z+1.0-i*1.5)],[(19.0-i*.6,v*(4.6+i*.55),Z+2.9-i*1.5),(20.4-i*.6,v*(4.5+i*.35),Z+1.2-i*1.5)]],'gold',('dir',.3,v,.3)) for i in range(3)]
    for x in np.linspace(19,-15,13): R=r_(x)*.94; S+=[viereck((x+1.0,0,Z+R-.25),(x-1.2,0,Z+R-.25),(x-1.5,0,Z+R+1.7),(x-1.2,0,Z+R+1.7),'gold',(0,o,0)) for o in(1,-1)]
    h=hoch(); S+=fluegel(-15.5,8.2,-20.2,5.0,Z+2.4,Z+8.2,h,'rot',.55,.35,ns=2,kappe='gold'); S+=fluegel(-15.5,8.2,-19.4,5.4,-(Z-2.4),-(Z-6.8),lambda x,s,t:(x,t,-s),'rot',.55,.35,ns=2,kappe='gold')
    # Gondel mit geschwungenem Dach
    S+=wanne([(-9,Z-9,Z-6.2,1.8,2.2),(-7.5,Z-9.4,Z-6.0,2.2,2.6),(8.0,Z-9.4,Z-6.0,2.2,2.6),(10.8,Z-8.8,Z-6.2,1.5,2.0)],'holzrot',oben='oliv',vorn='fenster',boden='dunkel')
    for v in(1,-1): S.append(viereck((7.6,v*2.52,Z-7.7),(-7.0,v*2.52,Z-7.7),(-7.0,v*2.66,Z-6.5),(7.6,v*2.66,Z-6.5),'fenster',(0,v,0),n=9)); S.append(viereck((9.2,v*2.5,Z-6.0),(-9.6,v*2.5,Z-6.0),(-9.2,v*3.7,Z-6.5),(9.0,v*3.7,Z-6.5),'dachziegel',(0,v*.4,1)))
    S+=[dreh((11.0,0,Z-8.9),(0,0,-1),[(0,.8),(.5,.75),(.9,.3)],'dunkel',12)]+rohr((-7,0,Z-9.4),(-7,0,Z-10.8),.18,'stahl',6)+rad((-7,0,Z-10.6),.5,.4)+rohr((7,0,Z-9.4),(7,0,Z-10.8),.18,'stahl',6)+rad((7,0,Z-10.6),.5,.4)
    return S,dict(SMOKE01=(4,0,Z+5),SMOKE02=(-10,0,Z+4),WEAPONA01=(14.4,.7,Z-9.3),WEAPONA02=(14.4,-.7,Z-9.3),ENGINE01=(-4,6.2,Z-4.2))

HEER=('wolf','kranich')
ALLE=dict(drache=drache,donner=donner,hornisse=hornisse,wolf=wolf,libelle=libelle,himmelsstimme=himmelsstimme,kunpeng=kunpeng,kranich=kranich,sonne=sonne)
# ------------------------------------------------------------------ Geschosse und Bomben
def pfeil(f): return lenkwaffe((-2.6,0,0),5.2,.26),{}
def marsch(f):
    S=[dreh((-4.6,0,0),(1,0,0),[(0,.35),(.4,.58),(7.6,.58),(8.8,.36),(9.4,.03)],'rakete' if f=='C' else 'gefechtskopf',16),scheibe((-4.6,0,0),(-1,0,0),.36,'glut',12)]
    for s in(1,-1): S+=[Stueck([[(.9,s*.5,0),(-.6,s*2.6,0)],[(-.4,s*.5,0),(-1.4,s*2.6,0)]],'grau',('dir',0,0,o)) for o in(1,-1)]+[Stueck([[(-3.4,s*.4,0),(-4.2,s*1.3,.5)],[(-4.4,s*.4,0),(-4.6,s*1.3,.5)]],'rot',('dir',0,0,o)) for o in(1,-1)]
    return S+[Stueck([[(-3.2,0,.4),(-4.2,0,1.5)],[(-4.4,0,.4),(-4.7,0,1.5)]],'rot',('dir',0,o,0)) for o in(1,-1)],{}
def bombe(f):
    if f=='N': return leucht((-1.8,0,0),3.6,.80,(1,0,0),16)+[dreh((1.8,0,0),(1,0,0),[(0,.80),(.8,.62),(1.3,.04)],'warn',16)]+[Stueck([[(-1.6,0,0),(-1.8,1.5*math.cos(a),1.5*math.sin(a))],[(-2.8,0,0),(-3.0,1.5*math.cos(a),1.5*math.sin(a))]],'warn',('dir',0,-o*math.sin(a),o*math.cos(a))) for a in(.785,2.356,3.927,5.498) for o in(1,-1)],{}
    return lenkwaffe((-2.4,0,0),4.8,.62,'bombe'),{}
def kapsel(f): return leucht((-.7,0,0),1.4,.42,(1,0,0),10),{}
ALLE.update(pfeil=pfeil,marsch=marsch,bombe=bombe,kapsel=kapsel)
import luft2 as _l
_C=dict(drache=drache,donner=donner,hornisse=hornisse,wolf=wolf,libelle=libelle)
MUSTER=dict(drache=dict(P=_l.j16,I=_l.j7,N=_l.j36),donner=dict(P=_l.jh7,I=_l.y5,N=_l.ueberschall),hornisse=dict(P=_l.gj11,I=_l.tandem,N=_l.ringdrache),wolf=dict(P=_l.tieger,I=_l.z9,N=_l.untertasse),libelle=dict(P=_l.werkkopter,I=_l.kugelfisch,N=_l.urankugel))
ALLE.update({n:(lambda f,n=n:(MUSTER[n].get(f) or _C[n])(f)) for n in _C})        # jeder General fliegt ein anderes Muster
def fertig(n,G=1024,schaden=0):
    """'name+F' -> (Blech, Spielerfarbe, Bild, Bild der Spielerfarbe, Punkte je Einheit, Knochen)"""
    nm,f=n.split('+')
    with fassung(f):
        alt=lackieren(f,nm in HEER)
        try: S,K=ALLE[nm](f); a=[s for s in S if s.stil!='team']; b=[s for s in S if s.stil=='team']; seed=sum(map(ord,nm)); A_,D=atlas(a,G,seed,schaden); B=atlas(b,G//4,seed+1,schaden)[0] if b else np.full((8,8,3),200,np.uint8); return a,b,A_,B,D,K
        finally: stil.PAL[f]['fleck']=alt
