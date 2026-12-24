"""Die vier Fusssoldaten von "Donner und Blitz" (Skelette und Bewegungen der Originale, China und keine GLA):
  JDIGARD  Funkengardist     NICNSC_SKL   hoher Spitzhelm mit Isolator, langer Lamellenrock, zweizackiger Blitzstab
  JDISPEER Blitzspeer        NIMSST_SKL   breitkrempiger Eisenhut, schwerer roter Mantel, Schiene auf der Schulter, Speerkoecher
  JDIMOEN  Erdungsmoench     NIHERO_SKL   fuenfblaettrige Krone, weissbaertig, Robe mit Ueberwurf, Ringstab (haengt an BONE_CASE)
  JDITOCHT Tochter des Donners NIOFCR_SKL Schlaufenfrisur, Trommelring, wehende Baender, zwei Elektroden
"""
from inf_teile import *
G=dict(farbe=GOLDD); K_=dict(farbe=KUPFER)
def ring_(o,ax,r,d,stoff='d_metall',n=28,m=7,von=0,bis=360,**k):
    ax,e,f=achsen(ax); return seil([vek(o)+r*(math.cos(q)*e+math.sin(q)*f) for q in np.radians(np.linspace(von,bis,n))],d,stoff,m,**k)
# ---------------------------------------------------------------- 1 Funkengardist
def blitzstab():
    """zweizackiger Stab, wie ein Gewehr gehalten: Gummigriff, Spule zwischen den Haenden, Trommelbund, Gabel"""
    z=-.42; o=lambda x:(x,0,z); X=(1,0,0); S=rohr(o(-4.9),o(6.0),.17,'d_metall',10,farbe=(92,30,30))
    S+=[dreh(o(-1.7),X,[(0,.18),(.05,.26),(1.8,.26),(1.85,.18)],'d_gummi',12,farbe=SCHWARZG),dreh(o(3.25),X,[(0,.18),(.05,.26),(1.7,.26),(1.75,.18)],'d_gummi',12,farbe=SCHWARZG)]
    S+=spule(o(.55),X,.42,2.4,NACHT)+[dreh(o(x),X,[(0,.18),(.04,.28),(.16,.28),(.20,.18)],'d_metall',12,**G) for x in(-3.6,-3.2,-2.0)]+isolator(o(-4.1),(-1,0,0),.44,2)+[kugel(o(-5.25),.24,'d_metall',10,6,**G)]
    S+=trommel(o(5.40),X,.62,.62)+isolator(o(5.75),X,.52,3,1.05)+[dreh(o(6.8),X,[(0,.14),(.05,.30),(.35,.34),(.55,.20)],'d_metall',12,**G)]
    w=math.radians(35); e=vek((0,math.cos(w),math.sin(w)))
    for v in(1,-1): P=glatt([vek(o(6.95)),vek(o(7.30))+e*v*.42,vek(o(7.95))+e*v*.74,vek(o(8.9))+e*v*.70,vek(o(9.9))+e*v*.44],12); S+=[schlange(P,np.r_[np.linspace(.17,.13,9),.10,.06,.015],'d_metall',8,**K_),dreh(vek(o(8.0))+e*v*.75,X,[(0,.15),(.03,.24),(.12,.24),(.15,.15)],'d_porz',10,ranken=0)]+[ring_(vek(o(8.35+.16*i))+e*v*(.745-.01*i),X,.17,.045,'d_metall',9,5,**G) for i in range(3)]
    q=[vek(o(9.05+.10*(i%2)))+e*(.60-.24*i)+vek((0,0,.10*(-1)**i)) for i in range(6)]; S.append(seil(q,.05,'d_blitz',5)); return S
def gardist(flagge=0):
    f=Mensch('NICNSC_F_SKL' if flagge else 'NICNSC_SKL',breit=1.10,haut=(222,176,136)); f.rumpf('d_seide',farbe=NACHT); f.beine('d_seide',farbe=TIEFBLAU,schaft=2.9,sfarbe=(52,38,40),stoffst='d_gummi',weit=1.12,knie='d_metall',kniek=G); stiefel(f)
    f.schoss('d_lamelle',l=4.1,weit=.42,farbe=(44,52,92),band=3,saum=((.93,1.,WEIN),),naht=()); schale(f,f.hz+.55,f.sz+.05,.20,'d_lamelle',farbe=(44,52,92),band=3)
    f.arme(stoff='d_seide',farbe=WEIN,hand='d_gummi',handfarbe=GUMMI,dick=1.05,saum=((.84,.92),)); [stulpe(f,v,1.25,(.50,.76),farbe=GUMMI) for v in(1,-1)]
    f.kragen('d_seide',.62,.16,farbe=WEIN,strich=(.9,)); f.guertel('d_metall',r=.30,schnalle=None,farbe=(70,30,30),lei=.7)
    f.an(trommel(f.huelle(f.hz+.62,0,.42),(1,0,0),.56,.34),'BECKEN')
    # Vorderbahn in Spielerfarbe, Spiegel auf der Brust, Kupferleitung ueber Kreuz
    p=[f.huelle(f.hz+.3-q,0,.34+.10*q) for q in np.linspace(0,3.3,6)]; f.an(blatt(p,(0,.95,0),'d_team',(1,0,.1)),'BECKEN'); f.an([seil([q+vek((.03,v*.5,0)) for q in p],.06,'d_metall',5,**G) for v in(1,-1)]+[seil([p[-1]+vek((.03,v*.5,0)) for v in(1,-1)],.07,'d_metall',5,**G)],'BECKEN')
    m=f.huelle(f.sz-1.05,0,.26); f.an([dreh(m,(1,0,.05),[(0,.72),(.05,.78),(.14,.78),(.18,.66)],'d_metall',20,rund=1,**G),scheibe(m+(.15,0,0),(1,0,.05),.68,'d_fell',20,dichte=1.6)],'BRUST')
    for a in(1,-1): f.riemen(-62*a,58*a,f.hz+1.0,f.sz+.1,'d_spule',.10,.30,draht=.08)
    for v in(1,-1): panzerarm(f,v,(44,52,92),2.0,1.02,3,stoff='d_teamlack'); A=f.o['LO' if v>0 else 'RO']; f.an(isolator(A+(0,v*.30,.95),(0,v*.25,1),.40,2,.62),'LO' if v>0 else 'RO')
    f.kopf(bart='stoppel'); f.ringe([(1.18,-.06,.96,1.08,1.02),(1.40,-.06,1.02,1.12,1.06),(1.46,-.06,1.02,1.12,1.06),(1.85,-.07,.98,1.05,.99),(2.35,-.08,.78,.84,.80),(2.85,-.08,.42,.46,.43),(3.10,-.08,.24,.26,.25)],'d_metall',n=20,farbe=(44,52,92))
    f.ringe([(1.12,-.06,1.02,1.12,1.06),(1.16,-.06,1.10,1.20,1.14),(1.44,-.06,1.10,1.20,1.14),(1.50,-.06,1.02,1.12,1.06)],'d_metall',n=20,lei=.5,**G); [f.an(seil([f.kp(.98*math.cos(q)-.06,.99*math.sin(q),1.48),f.kp(.80*math.cos(q)-.08,.82*math.sin(q),2.35),f.kp(.26*math.cos(q)-.08,.26*math.sin(q),3.08)],.06,'d_metall',5,**G),'KOPF') for q in np.radians(range(0,360,45))]
    o=f.kp(-.08,0,3.05); f.an(isolator(o,(0,0,1),.36,3,.95)+[dreh(o+(0,0,1.0),(0,0,1),[(0,.13),(.15,.17),(.8,.02)],'d_metall',8,**K_)],'KOPF')
    f.an(schlange(glatt([o+(-.1,0,.10),o+(-.75,0,.45),o+(-1.5,.10,-.05),o+(-1.95,.05,-1.2),o+(-1.8,0,-2.3)],12),np.r_[.10,.22,np.linspace(.36,.30,6),.26,.20,.12,.03],'d_haar',9,farbe=(196,36,34)),'KOPF')
    a=np.radians(np.linspace(62,298,15)); N=[[f.kp(r*math.cos(q)-.08,r*.98*math.sin(q),z) for q in a] for z,r in((1.30,1.12),(.85,1.20),(.35,1.36),(-.12,1.62))]; f.an([Stueck(N,'d_lamelle',f.kp(0,0,.6),farbe=(44,52,92),band=2,breit=.24,hoch=.40),Stueck(N,'d_seide',('gegen',*f.kp(0,0,.6)),farbe=WEIN,muster=0,dichte=.4),seil(N[-1],.07,'d_metall',5,**G)],'KOPF')
    f.an(drachenkopf(f.kp(1.02,0,1.62),(1,0,.45),.60),'KOPF')
    # Batteriekasten: zwei Leidener Flaschen aus Porzellan in einem lackierten Traggestell
    m=f.ruecken(f.sz-1.3,.2)-(.62,0,0); f.an(block(m+(0,0,-1.25),(1.15,2.3,.34),'d_metall',.08,farbe=(70,30,30))+block(m+(.35,0,.1),(.22,2.0,2.7),'d_metall',.06,farbe=(70,30,30))+block(m+(0,0,1.0),(1.0,2.25,.22),'d_metall',.06,**G),'BRUST')
    for v in(1,-1): q=m+(-.08,v*.58,-1.1); f.an([dreh(q,(0,0,1),[(0,.05),(.02,.46),(.15,.52),(1.75,.52),(1.95,.40),(2.0,.22)],'d_porz',14,ranken=5,ring=(.10,.80)),dreh(q+(0,0,.62),(0,0,1),[(0,.54),(.05,.57),(.12,.54)],'d_metall',14,**K_)]+isolator(q+(0,0,2.12),(0,0,1),.34,2,.6)+[kugel(q+(0,0,2.92),.20,'d_metall',8,5,**G)],'BRUST')
    f.an(seil(glatt([m+(-.08,-.58,2.0),m+(-.1,0,2.45),m+(-.08,.58,2.0)],9),.07,'d_spule',6,draht=.07),'BRUST'); f.schlauch([m+(0,-1.0,-1.1),m+(.5,-1.65,-1.2),(f.x+.2,-1.75,f.hz+1.2)],(-1.9,0,-.5),.11,'d_gummi',farbe=SCHWARZG)
    f.waffe(blitzstab()); return f
def gardistf():
    """Fassung zum Besetzen: Fahnenmast des Originals, Glieder an ihren Knochen"""
    from inf_trupp import mast
    f=gardist(1); n=len(f.S); mast(f)
    for s in f.S[n:]: s.k={**s.k,'farbe':(200,60,50) if s.stil!='beton' else (150,150,160)}; s.stil='d_metall'
    return f
# ---------------------------------------------------------------- 2 Blitzspeer
def speer(x0=0.,wimpel=1,y=0.,z=0.):
    """geladener Speer laengs x: Schaft mit Wicklung, Porzellan, Blattspitze mit zwei Widerhaken; x0 = Schaftende"""
    o=lambda x:(x0+x,y,z); X=(1,0,0); S=[dreh(o(0),X,[(0,.03),(.02,.15),(.5,.17),(.55,.10),(8.3,.10)],'d_metall',9,farbe=(150,36,32),ring=((.0,.05,GOLDD),))]+spule(o(5.6),X,.24,1.2,GOLDD,10,.08)+isolator(o(7.0),X,.34,3,.9,m=10)
    U=[(0,.10),(.35,.44),(.75,.36),(1.5,.20),(2.2,.02)]; b=x0+8.1
    for v in(1,-1): S+=[Stueck([[(b+q,y,z+.09*(1-q/2.3)*v),(b+q,y+r,z)] for q,r in U],'d_metall',('dir',0,0,v),farbe=(226,226,236)),Stueck([[(b+q,y,z+.09*(1-q/2.3)*v),(b+q,y-r,z)] for q,r in U],'d_metall',('dir',0,0,v),farbe=(226,226,236)),schlange(glatt([(b-.1,y+v*.12,z),(b-.25,y+v*.52,z),(b+.35,y+v*.78,z)],6),np.linspace(.09,.02,6),'d_metall',5,**K_)]
    S.append(seil([(b+.10,y,z+.12),(b+.8,y,z+.12),(b+1.5,y,z+.08)],.05,'d_blitz',5))
    if wimpel: S+=band(glatt([(x0+5.4,y,z+.05),(x0+4.8,y+.18,z+.40),(x0+4.0,y-.1,z+.28),(x0+3.1,y+.15,z+.50)],7),.55,'d_seide',.6,.4,farbe=WEIN,muster=0)
    return S
def schiene():
    """offene Abschussschiene: zwei Kupferschienen auf Porzellan, darunter Tragrohr mit Spulen, hinten Trommel"""
    y=.3; X=(1,0,0); S=[dreh((-3.0,y,-.52),X,[(0,.20),(.05,.30),(9.7,.30),(9.75,.18)],'d_metall',12,farbe=(40,58,120),ring=((.30,.33,GOLDD),(.62,.65,GOLDD)))]
    for v in(1,-1): S+=block((1.95,y+v*.46,.02),(9.7,.17,.24),'d_metall',.05,**K_)+[kugel((6.9,y+v*.46,.02),.17,'d_metall',8,5,**G)]
    for x in(-2.4,.2,3.9,6.4):
        for v in(1,-1): S+=isolator((x,y+v*.18,-.50),(0,v*.62,.85),.26,2,.56,kappe=0,m=9)
    for x,l in((-1.5,1.2),(4.4,1.3)): S+=spule((x,y,-.52),X,.46,l,WEIN)
    S+=trommel((-3.3,y,-.30),X,.98,.72,20,naegel=20)+[seil(glatt([(-2.9,y+.7,.1),(-2.2,y+.75,.45),(-1.7,y+.50,.12)],7),.08,'d_spule',6)]
    S+=griff_(2.6,-.80,.80)+griff_(5.7,-.80,.75,.45)+block((3.3,y-.80,-.10),(1.1,.34,.62),'d_metall',.07,farbe=(40,58,120))+[dreh((3.2,y-.80,.40),X,[(0,.18),(.05,.24),(.9,.24),(1.2,.30),(1.25,.22)],'d_metall',12,**G),scheibe((4.46,y-.80,.40),X,.24,'d_rauchglas',12,farbe=(90,150,200)),scheibe((3.19,y-.80,.40),(-1,0,0),.18,'d_rauchglas',10)]+block((-.5,y,-.92),(1.8,.7,.28),'d_gummi',.10,farbe=SCHWARZG); return S+drachenkopf((6.95,y,-.52),X,.62)
def griff_(x,z,l,y=.3,b=.30): return profil([(x+.26,z+.2),(x-.26,z+.2),(x-.50,z-l),(x-.02,z-l)],b,'d_gummi',cy=y,farbe=SCHWARZG)
def speertraeger():
    f=Mensch('NIMSST_SKL',breit=1.34,haut=(208,158,116)); ro=(150,30,32); f.rumpf('d_seide',aus=.16,farbe=ro); f.beine('d_seide',farbe=(58,42,54),dick=1.22,weit=1.30,schaft=2.5,sfarbe=(150,84,34),stoffst='d_gummi',falten=1.3); stiefel(f,sohle=(40,30,28))
    f.schoss('d_seide',l=2.1,weit=.52,farbe=ro,saum=((.80,.98),),gold=1); f.arme(stoff='d_seide',farbe=ro,hand='d_gummi',handfarbe=SCHWARZG,dick=1.28,falten=1.3); [stulpe(f,v,1.7,(.52,.92),farbe=SCHWARZG) for v in(1,-1)]
    # Kupferner Plattenpanzer: breite Reifen, darauf Trommelspiegel; Ruecken- und Schulterplatte
    for i in range(4): z=f.hz+1.0+i*.62; schale(f,z,z+.70,.42-.03*i,'d_lamelle',n=2,m=22,farbe=(204,112,60),schnur=(120,26,30),hoch=.36,breit=.30); x,v,h,b=f.mass(z); f._sp([(z+d,f.x,0,v+.46-.03*i+e,h+.46-.03*i+e,b+.42-.03*i+e,'BRUST') for d,e in((-.05,0),(.0,.05),(.05,0))],'d_metall',n=22,**G)
    f.guertel('d_gummi',r=.48,schnalle=None,farbe=SCHWARZG); f.an(drachenkopf(f.huelle(f.hz+.62,0,.55),(1,0,-.1),.62),'BECKEN'); m=f.huelle(f.sz-.85,0,.52); f.an(trommel(m,(1,0,.1),.80,.30,22,naegel=20),'BRUST')
    for a in(-48,48): f.tasche(a,f.hz-.35,(.5,.8,1.0),'d_metall',farbe=(66,42,38),lei=.6)
    for a in(86,-86,130,-130): f.an(isolator(f.huelle(f.hz-.35,a,.62),(0,0,1),.34,3,.85),'BECKEN')
    # links ein grosser Schulterdrache, rechts unter der Schiene ein Polster
    A=f.o['LO']; f.an([kugel(A+(0,.42,.16),(1.35,1.05,1.02),'d_teamlack',16,6,-25,90),ring_(A+(0,.42,-.20),(0,0,1),1.06,.11,n=22,**G)],'LO'); f.S[-1].P=(f.S[-1].P-(A+(0,.42,-.20)))*(1.27,1,1)+(A+(0,.42,-.20)); f.an(drachenkopf(A+(.95,.55,.72),(1,.25,.25),.92),'LO'); f.an(kugel(f.o['RO']+(0,-.25,.10),(1.15,.90,.78),'d_gummi',14,5,-20,90,farbe=SCHWARZG),'RO'); panzerarm(f,-1,(196,108,58),1.9,1.18,3,schnur=(120,26,30),hoch=.34,breit=.28); f.armring(-1,'d_team',t=.80,l=.62,r=1.02)
    # Kopf: Eisenhut mit breiter Krempe in Spielerfarbe, Schutzbrille, Halstuch
    f.kopf(bart='kurz'); a=np.linspace(0,2*math.pi,29); Q=lambda r,z:[f.kp(r*math.cos(q)-.05,r*math.sin(q),z) for q in a]
    f.an([Stueck([Q(.92,1.92),Q(1.35,1.74),Q(1.95,1.50)],'d_teamlack',('dir',0,0,1),zu=True),Stueck([Q(.86,1.62),Q(1.35,1.58),Q(1.95,1.44)],'d_metall',('dir',0,0,-1),zu=True,farbe=(60,30,34)),seil(Q(1.96,1.47),.09,'d_metall',6,**G),seil(Q(.96,1.93),.09,'d_metall',6,**G)],'KOPF')
    f.ringe([(1.50,-.05,.90,1.0,.92),(1.90,-.05,.92,1.0,.94),(2.30,-.05,.78,.84,.80),(2.66,-.05,.42,.46,.44),(2.74,-.05,.05,.05,.05)],'d_metall',n=20,farbe=(196,108,58),lei=.9); o=f.kp(-.05,0,2.66); f.an(isolator(o,(0,0,1),.30,2,.5,m=10)+[schlange(glatt([o+(0,0,.55),o+(.0,.0,.95),o+(-.6*math.cos(q),.6*math.sin(q),.75),o+(-1.05*math.cos(q),1.05*math.sin(q),-.10)],8),np.r_[.05,.09,.12,.14,.14,.12,.08,.02],'d_haar',6,farbe=(206,40,34)) for q in np.radians((-100,-50,0,50,100,150,210))],'KOPF')
    f.an([x for v in(1,-1) for x in(dreh(f.kp(.62,v*.36,1.08),(1,v*.15,0),[(0,.30),(.05,.36),(.36,.36),(.40,.28)],'d_metall',14,**K_),scheibe(f.kp(1.0,v*.42,1.08),(1,v*.15,0),.29,'d_rauchglas',12,farbe=(30,70,120)))]+[ring_(f.kp(-.05,0,1.08),(0,0,1),.90,.09,'d_gummi',20,5,farbe=SCHWARZG)],'KOPF'); f.ringe([(-.62,-.12,1.02,1.12,1.22),(-.25,-.10,.92,1.04,1.06),(.12,-.08,.74,.98,.86),(.30,-.08,.70,.92,.80)],'d_seide',n=18,farbe=NACHT,muster=.8,kn='BRUST')
    # Koecher: links hinten, vier Speere, faechrig
    m=f.ruecken(f.sz-1.5,.30)-(.72,-.62,0); X=vek((-.10,.20,1)); X/=np.linalg.norm(X); f.an([dreh(m-X*2.0,X,[(0,.05),(.02,.62),(.12,.74),(3.4,.86),(3.5,.96),(3.72,.96),(3.74,.70)],'d_metall',18,farbe=NACHT,ring=((.17,.23,GOLDD),(.60,.66,GOLDD),(.90,.95,GOLDD))),scheibe(m+X*1.70,X,.86,'d_metall',16,farbe=(30,20,24)),dreh(m-X*1.0,X,[(0,.80),(.05,.86),(.5,.87),(.55,.82)],'d_spule',18),scheibe(m-X*2.0,-X,.62,'d_fell',16)],'BRUST')
    for i,(p,q) in enumerate(((.34,.30),(-.36,.34),(-.30,-.38),(.34,-.34))):
        w=vek((-.10+p*.10,.20+q*.22,1)); w/=np.linalg.norm(w); S=speer(-8.6+(.0,.7,.3,1.0)[i],0); y_=np.cross((1.,0,0),w); y_=np.cross(w,(1.,0,0)); y_/=np.linalg.norm(y_); bewege(S,m+X*1.7+vek((p,q,0))*.9,R=np.stack([w,y_,np.cross(w,y_)],1),g=.60); f.an(S,'BRUST')
    f.riemen(-60,55,f.hz+1.2,f.sz+.1,'d_gummi',.18,.62,farbe=(66,42,38)); f.waffe(schiene()); f.waffe(speer(-10.6,1,.3,.24),'BONE_WARHEAD'); return f
# ---------------------------------------------------------------- 3 Erdungsmoench
def ringstab(p):
    """Erdungsstab, senkrecht durch die Faust p: Kupferdorn unten, Porzellan, oben Bogen mit losen Ringen und Flamme"""
    x,y=p[0],p[1]; o=lambda z:(x,y,z); Z=(0,0,1); T=15.3; S=rohr(o(1.6),o(T-1.3),.15,'d_metall',10,farbe=(104,60,36))
    S+=[dreh(o(.02),Z,[(0,.02),(.55,.16),(1.1,.22),(1.15,.32),(1.35,.32),(1.4,.16)],'d_metall',10,**K_)]+spule(o(2.0),Z,.30,1.4,GOLDD,12,.09)+[dreh(o(p[2]-.75),Z,[(0,.16),(.05,.23),(1.5,.23),(1.55,.16)],'d_gummi',10,farbe=SCHWARZG)]
    S+=isolator(o(T-3.6),Z,.50,4,1.5,kappe=1)+[dreh(o(T-1.9),Z,[(0,.17),(.10,.40),(.25,.44),(.40,.40),(.55,.17)],'d_metall',14,lei=.5,**G)]
    B=glatt([(x,y,T-1.4),(x+.0,y+.85,T-1.0),(x,y+1.10,T-.2),(x,y+.62,T+.65),(x,y,T+1.0),(x,y-.62,T+.65),(x,y-1.10,T-.2),(x,y-.85,T-1.0),(x,y,T-1.4)],34); S+=[seil(B,.13,'d_metall',8,**G),dreh(o(T+.98),Z,[(0,.12),(.12,.24),(.40,.20),(.95,.02)],'d_metall',10,**G),dreh(o(T-1.4),Z,[(0,.12),(.7,.10),(.75,.26),(1.05,.30),(1.35,.02)],'d_porz',10,ranken=0),kugel(o(T-.05),.13,'d_blitz',8,5)]
    for v in(1,-1):
        for w,h in((.98,T-.62),(1.10,T-.05),(.86,T+.45)): S.append(ring_((x,y+v*w,h-.36),(1,.5*v,.15),.36,.055,n=16,m=5,farbe=KUPFER if h==T-.05 else GOLDD))
    return S+[x_ for v in(1,-1) for x_ in band(glatt([(x,y+v*.3,T-1.75),(x-.35,y+v*.55,T-2.4),(x-.25,y+v*.50,T-3.4),(x-.6,y+v*.6,T-4.3)],8),.36,'d_seide',.5,.7,farbe=(178,40,36),muster=0,rand=.07)]
def moench():
    f=Mensch('NIHERO_SKL',breit=1.02,haut=(214,164,122)); ob=(104,28,34); hell=(116,132,170); f.rumpf('d_seide',farbe=hell,muster=0); f.beine('d_seide',farbe=(58,64,92),muster=0,schaft=2.6,sfarbe=(168,166,172),stoffst='d_gummi',falten=1.4)
    f.schoss('d_seide',l=6.1,weit=.62,farbe=ob,saum=((.86,.97),),laengs=1,falten=1.2,naht=()); f.schoss('d_seide',l=6.6,weit=.40,farbe=hell,muster=0,laengs=1,naht=())
    for v in(1,-1): f.arm(v,'d_seide',hand='d_haut',handfarbe=f.hautf,farbe=hell,muster=0,dick=.98); bluse(f,v,.84,.70,1.30,'d_seide',.85,farbe=ob,saum=((.80,.96),),laengs=1); ueberarm(f,v,'d_team' if v>0 else 'd_seide',**({} if v>0 else dict(farbe=ob,laengs=1,naht=())))
    for v,Fk in((1,'LF'),(-1,'RF')): o=f.o[Fk]; f.an([seil(glatt([(o[0]+.7,o[1]-.66,.35),(o[0]+.8,o[1],.86),(o[0]+.7,o[1]+.66,.35)],7),.09,'d_gummi',5,farbe=(150,96,40)),seil(glatt([(o[0]+1.3,o[1],.55),(o[0]+.8,o[1],.90),(o[0]-.3,o[1],1.05)],6),.08,'d_gummi',5,farbe=(150,96,40))],Fk)
    # Schoesse vorn und hinten schliessen die Robe zwischen den Beinen
    for w,L in((0,5.7),(180,5.9)):
        n=vek((math.cos(math.radians(w)),0,0)); p=[f.huelle(f.hz+.4-q,w,.20+.13*q) for q in np.linspace(0,L,8)]; f.an([Stueck([[q+vek((0,y*(1+.10*i),0))-n*.10*abs(y)**2 for y in(-1.05,-.5,0,.5,1.05)] for i,q in enumerate(p)],'d_seide',('dir',*(n*v)),farbe=ob if v>0 else (56,20,24),saum=((.84,.96),),rand=.16,laengs=1) for v in(1,-1)],'BECKEN')
    # Ueberwurf in Spielerfarbe: von der linken Schulter unter den rechten Arm, mit Goldnaehten wie ein Flickengewand
    W=np.radians(np.linspace(0,360,29)); zo=lambda a:f.sz-.55+1.0*math.sin(a)-.10*math.cos(a); zu=lambda a:f.hz-1.0-.75*math.sin(a+.5)
    def pt(a,t,aus): z=zo(a)+(zu(a)-zo(a))*t; x,v,h,b=f.mass(min(max(z,f.hz-.75),f.sz+.25)); w_=max(0,f.hz-.4-z)*.16; p,q=math.cos(a),math.sin(a); return vek((x+(v if p>0 else h)*np.sign(p)*abs(p)**.87+(aus+w_)*p,b*np.sign(q)*abs(q)**.87+(aus+w_)*q,z))
    T=np.linspace(0,1,8); s=Stueck([[pt(a,t,.26) for a in W] for t in T],'d_team',(f.x,0,f.sz-2.2),zu=True); zs=[np.mean([zo(a)+(zu(a)-zo(a))*t for a in W]) for t in T]; s.K=[f.i['BRUST' if z>f.hz+1.0 else 'BECKEN'] for z in zs]; f.S.append(s)
    for t in(0,.34,.67,1.): q=seil([pt(a,t,.29) for a in W],.085 if t in(0,1.) else .05,'d_metall',5,**G); f.an(q,'BRUST' if zs[int(t*7)]>f.hz+1.0 else 'BECKEN')
    for i,a in enumerate(W[:-1:3]):
        for t0,t1 in((0,.34),(.34,.67),(.67,1.)): p,q=pt(a+(.16 if t0==.34 else 0),t0,.29),pt(a+(.16 if t0==.34 else 0),t1,.29); s=seil([p,(p+q)/2+vek((math.cos(a),math.sin(a),0))*.05,q],.04,'d_metall',4,**G); s.K=[f.i['BRUST' if z[2]>f.hz+1.0 else 'BECKEN'] for z in(p,(p+q)/2,q)]; f.S.append(s)
    f.an([ring_(pt(math.radians(52),.02,.42),(.7,.6,.4),.36,.09,n=18,**G),kugel(pt(math.radians(52),.02,.44),.17,'d_porz',8,5,ranken=0)],'BRUST')
    # Kupfergeflecht als Schulterkragen, daran Erdungslitzen; Porzellanperlen
    a=np.radians(np.linspace(0,360,25)); R=[[(f.x+r*.80*math.cos(q)-.02,r*1.12*math.sin(q),z-.10*r*abs(math.sin(q))) for q in a] for z,r in((f.sz+.98,.62),(f.sz+.80,.95),(f.sz+.52,1.32),(f.sz+.12,1.62))]; f.an([Stueck(R,'d_geflecht',(f.x,0,f.sz-1.),zu=True,masche=.20,saum=((.86,1.),)),seil([vek(q) for q in R[-1]],.07,'d_metall',5,**G)]+[seil([vek(R[-1][i]),vek(R[-1][i])*(1.04,1.04,1)+(0,0,-.55)],.05,'d_spule',4,draht=.05) for i in range(0,24)]+[kugel(vek(R[-1][i])*(1.05,1.05,1)+(0,0,-.62),.10,'d_porz',6,4,ranken=0) for i in range(0,24,2)],'BRUST')
    for i in range(25): t=-1+2*i/24; q=math.pi*(t*.5+.5); y=1.02*math.cos(q)*(1+.05*math.sin(q)); z=f.sz+.50-2.75*math.sin(q)**.85; x=f.huelle(min(z,f.sz+.2),0,.52)[0]-.55*abs(math.cos(q))**2; f.an(kugel((x,y,z),.19 if i!=12 else .32,'d_porz' if i%4 else 'd_metall',8,5,**(dict(ranken=0) if i%4 else G)),'BRUST')
    f.guertel('d_seide',r=.36,schnalle=None,farbe=(178,40,36),muster=0,strich=(.5,)); [f.armschiene(v,'d_geflecht',(.60,.50),.45,.95,masche=.18) for v in(1,-1)]
    # Kopf: kahl, weisser Bart und Brauen, fuenfblaettrige Krone aus Kupfer und Gold
    f.kopf(haar=(188,142,106)); k=f.kp; w_=dict(farbe=(232,232,236)); f.an([schlange(glatt([k(.70,v*.10,.58),k(.80,v*.36,.42),k(.78,v*.44,-.10),k(.86,v*.36,-.75)],8),np.linspace(.09,.02,8),'d_haar',6,**w_) for v in(1,-1)]+[schlange(glatt([k(.55,0,.26),k(.86,0,-.25),k(.95,0,-1.1),k(1.10,.05,-2.0),k(1.02,0,-2.8)],12),np.r_[.24,.34,.36,np.linspace(.35,.03,9)],'d_haar',10,**w_)]+[schlange([k(.74,v*.14,1.30),k(.74,v*.42,1.38),k(.52,v*.74,1.16),k(.50,v*.84,.80)],(.05,.09,.07,.02),'d_haar',5,**w_) for v in(1,-1)],'KOPF')
    f.ringe([(1.50,-.05,.80,.96,.80),(1.54,-.05,.90,1.04,.90),(1.78,-.05,.90,1.04,.90),(1.82,-.05,.80,.96,.80)],'d_metall',n=20,lei=.4,**G)
    for w,h,b in((0,1.45,.50),(-46,1.20,.44),(46,1.20,.44),(-92,.98,.40),(92,.98,.40)):
        q=math.radians(w); n=vek((math.cos(q),math.sin(q),0)); t=vek((-math.sin(q),math.cos(q),0)); o=k(-.05,0,1.72)+n*(.92 if abs(w)<60 else .90)*f.g; U=[(0,.72),(.30,1.),(.62,.86),(.86,.42),(1.,.03)]; L=[[o+t*b*r*s+vek((0,0,1))*h*z+n*(.10+.34*z*z-.10*abs(s)) for s in(-1,-.5,0,.5,1)] for z,r in U]
        f.an([Stueck(L,'d_metall',('dir',*(n*v)),farbe=KUPFER if w else GOLDD,lei=.45) for v in(1,-1)]+[seil([L[i][0] for i in range(5)]+[L[i][4] for i in range(3,-1,-1)],.05,'d_metall',5,**G),kugel(o+vek((0,0,h*.36))+n*.20,.16,'d_porz',8,5,ranken=0)],'KOPF')
    f.an([kugel(k(v*0-.06,v*.82,.62),(.10,.07,.24),'d_metall',8,4,**G) for v in(1,-1)],'KOPF')
    # Erdungskabel vom Ruecken: Rolle mit Litze
    m=f.ruecken(f.sz-1.9,.62)-(.25,0,0); f.an(spule(m-(0,.62,0),(0,1,0),.62,1.24,WEIN,16)+[ring_(m+(-.05,0,-.05),(0,1,0),.70,.08,'d_metall',18,5,**G)],'BRUST')
    p=faust(f,-1,'NIHERO_STA',0); setze(f,ringstab(p),'BONE_CASE','NIHERO_STA',0); return f
# ---------------------------------------------------------------- 4 Tochter des Donners
def elektrode(p,ax,g=1.):
    """Handelektrode: Gummigriff mit Korb, Porzellan, Spule, kupferner Schlegel mit Kugel"""
    p=vek(p); ax,e,q=achsen(ax); o=lambda t:p+ax*t*g; S=[dreh(o(-.75),ax,[(0,.03),(.02,.16),(.12,.20),(1.45,.20),(1.5,.12)],'d_gummi',10,farbe=(150,26,34)),kugel(o(-.88),.21,'d_metall',10,6,**G),dreh(o(.70),ax,[(0,.14),(.05,.46),(.14,.50),(.20,.44),(.22,.14)],'d_metall',14,lei=.4,**G)]
    S+=isolator(o(.90),ax,.40,3,.95,kappe=0)+spule(o(1.95),ax,.25,.85,GOLDD,10,.08)+[dreh(o(2.85),ax,[(0,.14),(.6,.11),(1.0,.10),(1.05,.05)],'d_metall',8,**K_),kugel(o(4.05),.30,'d_blitz',12,7),ring_(o(4.05),e,.38,.05,n=16,m=5,**G),ring_(o(4.05),q,.38,.05,n=16,m=5,**G)]; return S
def tochter():
    f=Mensch('NIOFCR_SKL',breit=.98,frau=True,haut=(240,206,176)); we=(206,220,240); ro=(168,28,36); f.rumpf('d_seide',farbe=we,falten=.5); f.beine('d_seide',farbe=(222,228,240),muster=0,schaft=2.9,sfarbe=(34,46,96),stoffst='d_seide'); stiefel(f,spitze=1)
    f.schoss('d_seide',l=5.7,weit=.80,farbe=(36,54,116),saum=((.84,.96),(.05,.09)),laengs=1,gold=1,naht=()); f.schoss('d_seide',l=6.2,weit=.72,farbe=we,muster=0,laengs=1,naht=())
    # Mieder aus vergoldeten Lamellen, Guertelplatten, Vorderbahn in Spielerfarbe
    schale(f,f.hz+1.0,f.sz-.42,.12,'d_lamelle',farbe=(206,150,58),schnur=(170,30,36),hoch=.40,breit=.22); f.guertel('d_seide',z=f.hz+.95,r=.22,schnalle=None,farbe=ro,muster=0,strich=(.2,.8)); f.an(trommel(f.huelle(f.hz+.95,0,.30),(1,0,0),.46,.26,18,naegel=12),'BAUCH')
    p=[f.huelle(f.hz+.55-q,0,.34+.13*q) for q in np.linspace(0,5.0,8)]; f.an(blatt(p,(0,.86,0),'d_team',(1,0,.1)),'BECKEN'); f.an([seil([q+vek((.03,v*.45,0)) for q in p],.055,'d_metall',5,**G) for v in(1,-1)]+isolator(p[-1]+vek((.05,0,-.02)),(0,0,-1),.24,2,.4,m=9),'BECKEN')
    for w in(-58,58,-118,118): q=f.huelle(f.hz+.35,w,.30); n=vek((math.cos(math.radians(w)),math.sin(math.radians(w)),0)); t=vek((-n[1],n[0],0)); L=[[q+t*r*s+n*(.12+.16*z)+vek((0,0,-z)) for s in(-1,-.5,0,.5,1)] for z,r in((0,.52),(.5,.62),(1.1,.55),(1.5,.30),(1.7,.03))]; f.an([Stueck(L,'d_metall',('dir',*(n*v)),lei=.5,farbe=GOLDD) for v in(1,-1)],'BECKEN')
    for v in(1,-1):
        f.arm(v,'d_seide',hand='d_gummi',handfarbe=(150,26,34),farbe=we,falten=.7); bluse(f,v,.62,.62,1.15,'d_seide',.50,farbe=(36,54,116),saum=((.76,.94),),laengs=1,gold=1); stulpe(f,v,.80,(.44,.58),farbe=(150,26,34)); kn='LO' if v>0 else 'RO'; A=f.o[kn]
        for i in range(3): f.an(kugel(A+(0,v*(.16+.34*i),.16-.16*i),(.96-.06*i,.62,.70-.05*i),'d_metall' if i%2 else 'd_lamelle',14,4,-10,90,farbe=GOLDD if i%2 else (206,150,58),**({} if i%2 else dict(schnur=(170,30,36),hoch=.3,breit=.2))),kn)
        f.an(drachenkopf(A+(.45,v*.42,.72),(.75,v*.65,.35),.55),kn)
    f.kragen('d_metall',.40,.06,lei=.4,**G)
    # Kopf: zwei hohe Haarschlaufen, Goldkrone mit Blitzgabel, Porzellannadeln
    f.kopf(haar=(30,28,40)); k=f.kp; f.ringe([(1.05,-.22,.40,.88,.86),(1.45,-.10,.68,1.0,.90),(1.72,-.08,.86,1.0,.87),(2.10,-.10,.74,.90,.76),(2.45,-.12,.42,.56,.48),(2.55,-.12,.03,.03,.03)],'d_haar'); f.ringe([(.30,-.42,.25,.80,.66),(.90,-.32,.36,.84,.84),(1.2,-.2,.5,.9,.88)],'d_haar')
    for v in(1,-1): f.an([schlange(glatt([k(-.20,v*.22,2.35),k(-.22,v*.42,3.15),k(-.28,v*.98,3.75),k(-.34,v*1.42,3.35),k(-.34,v*1.22,2.65),k(-.28,v*.50,2.30)],18),np.r_[np.linspace(.26,.22,9),np.linspace(.22,.28,9)],'d_haar',9),ring_(k(-.22,v*.34,2.70),(.1,v*.3,1),.28,.09,n=14,**G)]+isolator(k(-.15,v*.95,2.05),(0,v,.35),.20,2,.36,m=9)+[kugel(k(-.12,v*1.52,2.28),.12,'d_blitz',8,5),schlange([k(.10,v*.86,1.35),k(.12,v*.92,.60),k(.06,v*.90,-.35)],(.13,.11,.03),'d_haar',6)],'KOPF')
    f.an([kugel(k(.80,0,1.50),(.05,.09,.13),'d_metall',8,4,farbe=(214,30,40))]+[x for v in(1,-1) for x in(kugel(k(-.02,v*.86,.62),.10,'d_metall',7,4,**G),kugel(k(-.02,v*.88,.36),(.11,.11,.17),'d_porz',8,5,ranken=0))],'KOPF')
    f.ringe([(1.66,-.06,.88,1.02,.90),(1.70,-.06,.95,1.08,.96),(1.88,-.06,.94,1.06,.95),(1.92,-.06,.86,1.0,.88)],'d_metall',lei=.35,**G); o=k(.86,0,1.86)
    f.an([schlange(glatt([o+(0,v*.05,0),o+(.10,v*.34,.42),o+(.02,v*.36,.95),o+(-.05,v*.20,1.45)],8),np.linspace(.10,.02,8),'d_metall',6,**G) for v in(1,-1)]+[kugel(o+(.10,0,.12),.18,'d_porz',10,6,ranken=0)]+[s for v in(1,-1) for s in blatt([o+(-.18,v*.50,-.02),o+(-.22,v*.66,.38),o+(-.40,v*.86,.80)],(.0,.30,.0),'d_metall',(1,0,0),lei=.3,farbe=GOLDD)],'KOPF')
    # Trommelring: offener Kupferreif, acht Trommeln, unten zwei Drachenkoepfe, Streben zum Rueckenkasten
    m=f.ruecken(f.sz-1.0,.16)-(.45,0,0); C=vek((m[0]-.75,0,f.sz+1.35)); R=3.25; X=(1,0,.0); Pr=lambda w,r=R:C+vek((0,r*math.sin(math.radians(w)),r*math.cos(math.radians(w))))
    B=[Pr(w) for w in np.linspace(-148,148,46)]; f.an([seil(B,.17,'d_spule',8,draht=.10)]+[seil([Pr(w,R+d)+vek((.0,0,0)) for w in np.linspace(-148,148,46)],.06,'d_metall',5,**G) for d in(-.24,.24)],'BRUST')
    for i in range(8): w=-126+36*i; f.an(trommel(Pr(w),X,.82,.62,18,naegel=14)+isolator(Pr(w,R+.80),Pr(w)-C,.24,2,.40,m=9)+[ring_(Pr(w),X,.88,.07,n=20,m=5,**G)],'BRUST')
    for v in(1,-1): f.an(drachenkopf(Pr(v*150),(0,-v*.80,-.25),.80,(0,v*.3,1)),'BRUST')
    f.an(block(m,(.62,1.35,1.9),'d_metall',.14,farbe=(120,22,26),lei=.8)+block(m+(-.05,0,.86),(.70,1.45,.18),'d_metall',.05,**G)+block(m+(-.05,0,-.86),(.70,1.45,.18),'d_metall',.05,**G)+[scheibe(m+(-.33,0,0),(-1,0,0),.55,'d_fell',18,dichte=1.5)]+[x for w in(-90,-54,54,90) for x in rohr(m+(-.2,.5*math.sin(math.radians(w)),.35),Pr(w,R-.75),.085,'d_metall',6,**G)]+[x for w in(-18,18) for x in rohr(m+(-.2,.6*math.sin(math.radians(w)),.9),Pr(w,R-.75),.085,'d_metall',6,**G)],'BRUST')
    # wehende Baender in Spielerfarbe, vom Guertel ueber die Schultern hinter dem Ring empor
    for v in(1,-1):
        P=glatt([f.huelle(f.hz+1.3,v*112,.30),(C[0]-.2,v*2.6,f.sz-1.2),(C[0]-.9,v*4.4,f.sz+1.4),(C[0]-1.3,v*4.0,f.sz+4.2),(C[0]-1.9,v*2.2,f.sz+5.2),(C[0]-3.0,v*1.3,f.sz+3.6),(C[0]-3.7,v*2.0,f.sz+.8),(C[0]-4.7,v*1.4,f.sz-1.6)],34); f.an(band(P,.72,'d_team',2.6*v,.75),'BRUST')
        P=glatt([f.huelle(f.hz+.9,v*150,.30),(m[0]-1.0,v*1.0,f.hz-.4),(m[0]-1.9,v*1.5,f.hz-2.2),(m[0]-2.6,v*1.0,f.hz-4.4)],14); f.an(band(P,.60,'d_seide',1.0*v,.8,farbe=ro,muster=0,rand=.09),'BECKEN')
    # Elektroden: in der Schusshaltung wie die Hoerner eines Blitzableiters gespreizt
    for v,ax,kn in((1,(1,.30,.42),'LH'),(-1,(1,-.22,.30),'RH')): setze(f,elektrode(faust(f,v,'NIOFCR_ATALP',0),ax),kn,'NIOFCR_ATALP',0)
    return f
ALLED={'JDIGARD':gardist,'JDISPEER':speertraeger,'JDIMOEN':moench,'JDITOCHT':tochter,'JDIGARDF':gardistf}
POSED={'JDIGARD':('NICNSC_ATA',5),'JDISPEER':('NIMSST_STA',3),'JDIMOEN':('NIHERO_STA',0),'JDITOCHT':('NIOFCR_ATALP',0),'JDIGARDF':('NICNSC_F_FDP2',150)}
