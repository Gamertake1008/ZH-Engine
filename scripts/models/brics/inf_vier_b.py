"""Die ersten vier BRICS-Soldaten und ihre Waffen. TRUPP: Modellname -> Bauplan; POSE_B: Bewegung und Bild fuer die Vorschau.
JBISCHUE Schuetze (Ranger), JBIPANZ Panzerjaeger (Missile Defender), JBIPION Pionier (Redguard), JBISANI Sanitaeter (Pilot); ..F = Fassung mit Fahne."""
from inf_kit import *
def matt(f): return dict(farbe=f)

# ---------------------------------------------------------------- Waffen (x zum Lauf)
def sturmgewehr():
    """langes Sturmgewehr: sandfarbene Schaftteile, Zielfernrohr auf Schiene, Granatwerfer unter dem Handschutz. Griff x 0.2, Vorderhand x 3.7, Muendung x 7.2"""
    K=dict(farbe=(172,150,104)); S=umriss([(-1.55,.36),(-1.55,-.16),(-.55,-.30),(2.15,-.34),(2.35,-.10),(2.35,.36)],.44,'stahl',farbe=(84,86,84))+quader((.55,0,.42),(3.7,.34,.20),'stahl',.05,rille=.16)                                      # Gehaeuse, Schiene
    S+=quader((.95,.235,.06),(1.0,.05,.26),'kunst',.02,farbe='schwarz')+quader((.95,-.235,.10),(1.0,.05,.30),'stahl',.02,farbe=(140,140,134))+walze((-1.0,.24,.02),(0,1,0),[(0,.10),(.07,.10),(.08,.02)],'stahl',6)
    S+=umriss([(-.12,-.26),(.52,-.26),(.36,-1.42),(-.30,-1.42)],.32,'kunst',**K)+strang([(.50,0,-.34),(.62,0,-.70),(1.00,0,-.74),(1.10,0,-.34)],.05,'stahl',4)                                                          # Griff, Buegel
    M=[(1.22,-.30),(2.02,-.30),(2.12,-.95),(2.34,-1.60),(2.62,-2.14),(1.86,-2.40),(1.60,-1.85),(1.36,-1.10)]; S+=umriss(M,.30,'kunst',farbe=(92,88,66),ring=())+[q for t in(.32,.58,.82) for q in quader((1.68+.52*t*t,0,-.34-1.72*t),(.74,.35,.09),'kunst',.02,neig=12+16*t,farbe=(70,68,52),dichte=.6)]     # gebogenes Magazin
    S+=umriss([(-1.5,.30),(-1.5,-.10),(-2.3,-.22),(-3.35,-.92),(-3.62,-.92),(-3.62,.34),(-2.4,.34)],.34,'kunst',**K)+quader((-3.72,0,-.28),(.22,.40,1.34),'kunst',.06,farbe='gummi')+quader((-2.55,0,.42),(1.35,.38,.20),'nylon',.07,farbe='dunkeloliv')     # Schaft, Kappe, Wangenauflage
    S+=[form.dreh((2.32,0,.06),(1,0,0),[(0,.30),(.08,.40),(2.72,.38),(2.84,.28)],'kunst',8,**K,rille=.42)]+quader((3.75,0,.44),(2.6,.26,.14),'stahl',.04,rille=.16)
    S+=roehre(5.1,6.35,.155,z=.06)+roehre(6.25,7.25,.235,z=.06,offen=1,rille=.22,farbe=(62,62,62))+quader((5.62,0,.34),(.30,.20,.62),'stahl',.04)+walze((5.62,0,.06),(1,0,0),[(-.2,.18),(-.18,.25),(.18,.25),(.2,.18)],'stahl',9,farbe=(120,116,104))
    S+=roehre(2.75,5.55,.30,z=-.56,offen=1,n=11,stoff='kunst',farbe='dunkeloliv',ring=((.06,.12,'bronze'),(.88,.95,'bronze')))+[q for x in(3.05,5.05) for q in quader((x,0,-.26),(.26,.40,.30),'stahl',.04)]+umriss([(2.55,-.40),(2.85,-.86),(2.72,-1.22),(2.50,-1.22),(2.45,-.62)],.18,'kunst',farbe='schwarz')     # Granatwerfer
    S+=roehre(-.95,1.95,.235,z=.96,n=11,stoff='kunst',farbe=(58,60,58))+roehre(1.75,2.65,.34,z=.96,n=12,stoff='kunst',farbe=(58,60,58))+roehre(-1.35,-.85,.29,z=.96,n=11,stoff='kunst',farbe=(44,44,44))
    S+=deckel((2.665,0,.96),(1,0,0),.27,'glas',11,farbe=(84,70,130),dichte=1.4)+deckel((-1.365,0,.96),(-1,0,0),.22,'glas',10)+walze((.55,0,.96),(0,0,1),[(.18,.17),(.40,.17),(.42,.02)],'kunst',8,farbe='schwarz',rille=.05)+walze((.55,0,.96),(0,-1,0),[(.18,.17),(.40,.17),(.42,.02)],'kunst',8,farbe='schwarz',rille=.05)+[q for x in(-.45,1.4) for q in quader((x,0,.66),(.26,.36,.40),'stahl',.04)]
    for q in S: q.k.setdefault('staub',.4)
    return S
def startrohr():
    """Panzerabwehr: dickes Startrohr, Schutzpolster vorn und hinten, Zielgeraet links, Schulterstuetze, Griffstueck. Muendung x 8.1, hinten x -4.6"""
    r=.66; O=(106,112,72); S=walze((-4.4,0,0),(1,0,0),[(0,.62),(.05,.72),(.62,.72),(.70,r-.04),(1.4,r-.04),(1.45,r),(9.7,r),(9.75,r-.06),(11.6,r-.06)],'kunst',15,farbe=O,ring=((.17,.185,'schwarz'),(.40,.41,'schwarz'),(.70,.71,'schwarz')))
    S+=walze((6.35,0,0),(1,0,0),[(0,.62),(.06,.84),(.22,.94),(1.35,.94),(1.55,.86),(1.62,.66)],'nylon',14,farbe=(70,72,56),falten=.2)+deckel((7.985,0,0),(1,0,0),.66,'nylon',14,farbe=(70,72,56))+sechs((7.95,0,0),(1,0,0),.42,.14,'kunst',farbe=(176,64,40))      # vorderer Stosspuffer mit Deckel
    S+=walze((-4.62,0,0),(1,0,0),[(0,.70),(.05,.92),(.16,.98),(.92,.98),(1.08,.90),(1.14,.62)],'nylon',14,farbe=(70,72,56),falten=.2)+deckel((-4.60,0,0),(-1,0,0),.80,'kunst',14,farbe=(60,60,56))+[q for a in range(0,360,60) for q in quader((-4.62,.52*math.cos(rad_(a+30)),.52*math.sin(rad_(a+30))),(.10,.16,.16),'stahl',.02)]
    for x,b in((-2.45,.95),(4.85,.80)): S+=walze((x-b/2,0,0),(1,0,0),[(0,r-.02),(.03,r+.055),(b-.03,r+.055),(b,r-.02)],'team',15,hart=1)
    for x in(-1.55,1.15,3.9,5.7): S+=walze((x,0,0),(1,0,0),[(0,r),(.03,r+.10),(.19,r+.10),(.22,r)],'stahl',14,farbe=(124,118,98))+quader((x+.11,0,r+.13),(.20,.30,.16),'stahl',.03)
    # Zielgeraet links vorn: Kasten mit Waermebildkopf, Okular nach hinten, Bildschirmkante
    S+=quader((4.05,.98,.16),(1.55,.56,1.05),'kunst',.10,farbe=(92,96,70))+quader((4.95,1.0,.24),(.40,.66,.78),'kunst',.08,farbe=(66,68,56))+deckel((5.16,1.0,.36),(1,0,0),.25,'glas',11,farbe=(150,92,60),dichte=1.6)+deckel((5.16,.98,-.02),(1,0,0),.11,'glas',8,farbe=(70,110,120))
    S+=walze((3.35,1.02,.24),(-1,0,0),[(0,.24),(.35,.22),(.36,.30),(.62,.33),(.64,.24)],'kunst',10,farbe='schwarz')+deckel((2.70,1.02,.24),(-1,0,0),.22,'glas',9)+quader((4.05,.66,.10),(1.0,.30,.60),'stahl',.05)+quader((4.1,1.0,.74),(.9,.40,.12),'kunst',.03,farbe='bronze')+quader((4.0,1.29,.20),(1.0,.05,.55),'kunst',.02,farbe=(66,68,56))+[q for i in range(3) for q in walze((3.7+.3*i,1.31,.24),(0,1,0),[(0,.08),(.05,.08),(.06,.01)],'kunst',6,farbe=((180,60,40),'bronze','grau')[i])]
    # Griffe: rechts Pistolengriff mit Abzug, links Haltegriff
    S+=umriss([(2.75,-.56),(3.40,-.56),(3.22,-1.72),(2.60,-1.72)],.34,'kunst',cy=-.30,farbe='schwarz')+quader((3.3,-.22,-.70),(1.7,.44,.34),'kunst',.06,farbe=(80,84,62))+strang([(3.38,-.30,-.86),(3.85,-.30,-1.0),(3.85,-.30,-1.45),(3.24,-.30,-1.55)],.05,'stahl',4)
    S+=walze((6.05,.72,-.35),(.0,.35,-1),[(0,.15),(.04,.19),(1.10,.19),(1.14,.12)],'kunst',8,farbe='schwarz',rille=.14)+quader((6.05,.52,-.30),(.55,.42,.30),'stahl',.05)
    G=[[c((x,(r+q)*math.sin(w),-(r+q)*math.cos(w))) for w in np.radians(np.linspace(-80,80,9))] for x,q in((-1.35,.0),(-1.25,.26),(.55,.26),(.65,.0))]; S+=[Stueck(G,'nylon',(-.3,0,0),farbe='schwarz',falten=.2)]                                              # Schulterpolster
    S+=quader((.2,-.60,.42),(2.6,.12,.34),'kunst',.03,farbe='bronze',neig=0)
    for q in S: q.k.setdefault('staub',.4)
    return S
def ersatzrohr(l=6.6,r=.56):
    """geschlossener Behaelter mit Ersatzrakete, laengs z, Mitte im Ursprung"""
    S=walze((0,0,-l/2),(0,0,1),[(0,r-.10),(.05,r),(l-.05,r),(l,r-.10)],'kunst',14,farbe=(118,122,80),ring=((.30,.32,'bronze'),(.66,.68,'bronze'),(.40,.52,'warn')))
    for v in(1,-1): z=v*l/2; S+=walze((0,0,z-v*.55),(0,0,v),[(0,r-.02),(.03,r+.14),(.50,r+.14),(.66,r+.02),(.68,.03)],'team',14,hart=1)+sechs((0,0,z+v*.12),(0,0,v),.30,.08,'kunst',oben=(1,0,0),farbe='schwarz')
    return S+[q for z in(-1.4,1.3) for q in walze((0,0,z-.12),(0,0,1),[(0,r-.02),(.02,r+.09),(.22,r+.09),(.24,r-.02)],'band',13)]
def kurzflinte():
    """kurzes, dickes Gewehr mit Trommelmagazin hinter dem Griff, Klappgriff vorn, Lochmantel. Griff x 0.2, Vorderhand x 4.8, Muendung x 7.4"""
    K=dict(farbe=(76,80,60)); S=umriss([(-2.35,.40),(-2.35,-.62),(-1.65,-.62),(-1.2,-.34),(3.4,-.42),(3.75,-.12),(3.75,.30),(3.1,.52),(-1.6,.52)],.52,'kunst',**K)+quader((-2.45,0,-.10),(.24,.60,1.16),'kunst',.07,farbe='gummi')
    S+=walze((-.98,-.42,-.86),(0,1,0),[(0,.60),(.05,.74),(.38,.74),(.42,.68),(.46,.74),(.80,.74),(.84,.60)],'kunst',14,farbe=(58,58,54))+[q for v in(1,-1) for q in deckel((-.98,v*.425,-.86),(0,v,0),.60,'kunst',14,farbe=(92,88,66))+sechs((-.98,v*.43,-.86),(0,v,0),.30,.06,'kunst',farbe='bronze')]          # Trommel
    S+=umriss([(-.10,-.36),(.50,-.36),(.38,-1.55),(-.24,-1.55)],.34,'kunst',farbe='schwarz')+strang([(.48,0,-.42),(.60,0,-.85),(1.05,0,-.88),(1.18,0,-.42)],.055,'stahl',4)
    S+=roehre(3.6,7.4,.30,z=-.02,n=12,offen=1,rille=.36,farbe=(86,86,82))+roehre(3.6,6.2,.19,z=-.46,n=9,farbe=(64,66,66))+[q for x in(4.1,6.0) for q in quader((x,0,-.22),(.24,.50,.74),'stahl',.05)]+walze((6.95,0,-.02),(1,0,0),[(0,.30),(.05,.40),(.42,.40),(.47,.28)],'stahl',11,farbe=(52,52,52))
    S+=quader((4.85,0,-.50),(1.15,.62,.40),'kunst',.10,farbe=(150,132,92),rille=.18)+umriss([(4.62,-.66),(5.12,-.66),(5.02,-1.42),(4.62,-1.42)],.28,'kunst',farbe=(150,132,92))+quader((1.1,0,.62),(3.4,.28,.16),'stahl',.04,rille=.16)
    S+=quader((1.3,0,.92),(1.05,.44,.46),'kunst',.08,farbe='schwarz')+deckel((1.835,0,.96),(1,0,0),.15,'glas',8,farbe=(160,60,50),dichte=1.4)+deckel((.77,0,.96),(-1,0,0),.15,'glas',8)+quader((3.05,.33,.10),(.9,.16,.24),'kunst',.04,farbe='schwarz')+deckel((3.51,.33,.10),(1,0,0),.09,'glas',6,farbe=(240,230,180))
    S+=[q for i in range(4) for q in walze((-.05+.34*i,-.33,.12),(0,0,1),[(-.34,.11),(-.18,.12),(-.17,.10),(.26,.10),(.27,.02)],'kunst',7,farbe=(178,62,40),ring=((.0,.28,'bronze'),))]+quader((.46,-.29,.10),(1.5,.06,.26),'band',.02,farbe='dunkeloliv')          # Schrotpatronen
    for q in S: q.k.setdefault('staub',.4)
    return S
def suchgeraet():
    """Minensuchgeraet zusammengeklappt, Stiel laengs z: Suchspule oben, Elektronikkasten, Armbuegel unten; Mitte des Stiels im Ursprung"""
    S=walze((0,0,-3.3),(0,0,1),[(0,.10),(.03,.13),(3.2,.13),(3.22,.10),(6.6,.10)],'kunst',7,farbe=(62,64,62),ring=((.46,.50,'bronze'),))+walze((0,0,-.35),(0,0,1),[(0,.13),(.02,.20),(.40,.20),(.42,.13)],'kunst',8,farbe='schwarz',rille=.10)
    o=c((-.35,0,3.75)); ax=ein((-.55,0,.83)); n=ein(np.cross((0,1.,0),ax)); e=c((0,1.,0)); ring_=lambda r,t=0.:[o+ax*t+(e*math.cos(a)+n*math.sin(a))*r for a in np.linspace(0,2*math.pi,19)]
    G=[]                                                     # Spulenring mit rundem Querschnitt
    for a in np.linspace(0,2*math.pi,7): G.append([p for p in ring_(1.28+.26*math.cos(a),.17*math.sin(a))])
    S+=[Stueck([[G[j][i] for i in range(19)] for j in range(7)],'kunst','aussen' if 0 else tuple(o),zu=True,farbe='orange',staub=.2,dichte=1.1)]; q=S[-1]; m=c([[o+(p-o)/np.linalg.norm(p-o)*1.28 for p in ring_(1.28)]]); d=((q.P-m)*q.N).sum()
    if d<0: q.N=-q.N; q.dreh=not q.dreh
    S+=[Stueck([ring_(.55,.02),ring_(1.12,.02)],'kunst',('dir',*(ax*v)),zu=True,farbe=(70,72,70),rille=.24,dichte=.8) for v in(1,-1)]+walze(o-ax*.14,ax,[(0,.40),(.03,.58),(.30,.58),(.36,.40),(.37,.02)],'kunst',12,farbe='schwarz')+strang([o,o-ax*.35+c((.15,0,-.1)),(0,0,3.1)],.13,'kunst',6,farbe='schwarz')
    S+=quader((-.05,0,-1.5),(.60,.62,1.25),'kunst',.09,farbe=(210,186,96))+quader((-.37,0,-1.3),(.06,.42,.42),'glas',.02,farbe=(120,150,96))+[q for i in range(2) for q in walze((-.36,-.14+.28*i,-1.85),(-1,0,0),[(0,.09),(.08,.09),(.09,.01)],'kunst',7,farbe='schwarz')]
    G=[[c((.36*math.cos(w)-.0,.46*math.sin(w),z)) for w in np.radians(np.linspace(-120,120,8))] for z in(-3.35,-2.75)]; S+=beid(G,'kunst',(0,0,-3),innen='schwarz',farbe='schwarz')+strang(zug([(0,.10,-.9),(.20,.20,0),(.10,-.16,1.2),(-.05,.16,2.4),(-.2,0,3.4)],9),.05,'kunst',4,farbe='schwarz')
    return S
def suchgeraet_hand():
    """dasselbe Suchgeraet ausgeklappt, in den Koordinaten von BONE_MINED: rechte Faust um (-.04,-.15,1.09) laengs x, Unterarm nach +z, Boden quer zu (.66,0,.75)"""
    ax=ein((.66,0,.75)); o=c((.07,-.05,-6.86)); a0=ein((-.55,0,.83)); w_=math.degrees(math.atan2(ax[0],ax[2])-math.atan2(a0[0],a0[2])); R=matrix(0,w_); S=bewege(suchgeraet()[2:6],o-R@c((-.35,0,3.75)),R=R)
    y=-.12; A=c((-.95,y,.55)); E=c((-.80,y,4.55)); Fu=o+ax*.62; d=ein(Fu-A); L=np.linalg.norm(Fu-A); K=(62,64,62)          # Stange unter der Hand, vorn zur Spule geknickt
    S+=walze(A,d,[(0,.10),(.02,.15),(L*.48,.15),(L*.49,.20),(L*.55,.20),(L*.56,.12),(L,.12)],'kunst',9,farbe=K,ring=((.49,.55,'bronze'),))+walze(A,ein(E-A),[(0,.15),(3.98,.15),(4.0,.05)],'kunst',9,farbe=K)+[F_.kugel(A,.17,'kunst',8,5,farbe=K)]+strang([Fu-d*.25,Fu,o+ax*.20],.15,'kunst',7,farbe='schwarz')
    S+=walze((-.92,-.15,1.09),(1,0,0),[(0,.24),(.30,.24),(.34,.17),(1.45,.17),(1.48,.23),(1.60,.23),(1.63,.04)],'kunst',10,farbe='schwarz',rille=.12)          # Griff durch die Faust
    G=[[c((.40+.92*math.cos(w),y+.17+.86*math.sin(w),z)) for w in np.radians(np.linspace(105,255,8))] for z in(3.05,4.05)]; S+=beid(G,'kunst',(.4,.05,3.5),innen='schwarz',dicke=.07,farbe='schwarz')+quader((-.66,y,3.55),(.36,.34,.60),'kunst',.05,farbe='schwarz')          # Armschale
    S+=bewege(quader((0,0,0),(.62,.66,1.25),'kunst',.09,farbe=(210,186,96))+quader((-.33,0,.15),(.06,.42,.42),'glas',.02,farbe=(120,150,96))+[q for i in range(2) for q in walze((-.32,-.14+.28*i,-.38),(-1,0,0),[(0,.09),(.08,.09),(.09,.01)],'kunst',7,farbe='schwarz')],(-1.02,y,5.05))          # Elektronikkasten als Gegengewicht
    n=ein(np.cross(d,(0,1.,0))); H=[A+d*(.25+(L-.75)*t)+(n*math.cos(t*2*math.pi*11)+c((0,1.,0))*math.sin(t*2*math.pi*11))*.24 for t in np.linspace(0,1,89)]
    S+=strang([o+ax*.30,*H[::-1],A+c((-.22,0,.1)),c((-1.12,y,1.3)),c((-1.10,y,4.45))],.045,'kunst',4,farbe='schwarz')          # Spiralkabel Spule - Kasten
    return S
def spaten(): return walze((0,0,-1.9),(0,0,1),[(0,.11),(3.0,.10)],'kunst',7,farbe=(140,104,64))+walze((0,-.36,-2.0),(0,1,0),[(0,.08),(.02,.12),(.70,.12),(.72,.08)],'kunst',7,farbe='schwarz')+beid([[(.10-.10*abs(y)**2+q,y*b,z) for y in(-1,-.5,0,.5,1)] for z,b,q in((1.0,.56,0),(1.15,.60,0),(1.9,.56,0),(2.35,.32,.02),(2.55,.05,.04))],'stahl',('dir',1,0,0),innen='stahl',farbe=(120,122,116))+walze((0,0,.75),(0,0,1),[(0,.13),(.45,.17),(.46,.06)],'stahl',7)
def bolzenschneider():
    S=[]
    for v in(1,-1): S+=strang([(0,v*.42,-1.9),(0,v*.36,-.4),(0,v*.12,.9)],.085,'kunst',6,farbe=(182,60,38))+walze((0,v*.43,-2.0),(0,-v*.02,1),[(0,.09),(.02,.13),(.8,.13),(.82,.09)],'kunst',7,farbe='schwarz')+strang([(0,v*.10,.8),(0,v*.24,1.25),(0,v*.05,1.75)],.13,'stahl',5,farbe=(136,138,132))
    return S+quader((0,0,.92),(.26,.52,.30),'stahl',.05)

# ---------------------------------------------------------------- Figuren
def schuetze(skl='AIRNGR_SKL'):
    f=Soldat(skl,1.0,'braun'); t=dict(tarn='gruen'); f.anzug(**t); f.jacke(1.05,**t); f.hose(**t); f.knie_((52,54,48))
    for v in(1,-1): f.aermel(v,**t,handfarbe=(92,84,62),schoner='kunst',schonerfarbe=(52,54,48)); f.schulterplatte(v,'team',hart=0)
    W='dunkeloliv'; f.weste(W); f.koppel(); f.kragen_(.42,.10,**t)
    for i,w in enumerate((-33,-11,11,33)): f.tasche_(w,f.hz+1.42,(.46,.58,1.22),.52,'BRUST',(104,106,70),.36)                       # vier Magazintaschen
    f.tasche_(-30,f.sz-1.02,(.32,.72,.62),.44,'BRUST',(104,106,70)); f.an_koerper(funkgeraet(2.7),40,f.sz-1.05,.60,'BRUST')            # Karte rechts, Funkgeraet links
    f.dazu(strang(zug([f.huelle(f.sz-.55,42,.62),f.huelle(f.sz-.15,30,.46),f.huelle(f.sz+.22,62,.20),f.kp(-.2,.95,.35)],8),.05,'kunst',4,farbe='schwarz'),'BRUST')
    for w in(62,78): f.an_koerper(granate_(),w,f.hz+1.55,.50,'BRUST')
    f.tasche_(-72,f.hz+1.45,(.40,.80,.95),.42,'BRUST','oliv')
    for w,g_,z in((74,(.52,.86,1.05),.12),(-56,(.44,.66,.80),.20),(118,(.52,.80,.95),.10)): f.tasche_(w,f.hz+z,g_,.34,'BECKEN','oliv')
    f.an_koerper(flasche_(1.2,.38),-118,f.hz+.05,.52); f.an_koerper(walze((0,0,-.75),(0,0,1),[(0,.05),(.03,.13),(.95,.15),(1.0,.20),(1.04,.10),(1.5,.11),(1.55,.05)],'kunst',7,farbe='schwarz'),-92,f.hz-.15,.42)          # Feldflasche, Messer
    m=f.rucksack((.95,2.0,2.1),f.sz-1.55,'oliv',.42,rolle='oben',rollenfarbe='khaki',front=1,tarn=None); f.dazu(quader(m+c((-.62,.0,.55)),(.10,.0+.62,.42),'team',.02,hart=1),'BRUST')
    f.tuch_hals('team',.20,1,1.45,muster=1); f.kopf_('stoppel'); f.helm('tuch',tarn='gruen',naht=(),saum=(),falten=.55,randfarbe=(60,64,46)); f.helmband(-2,8,.05,'band',farbe='dunkeloliv',a0=62,a1=298) ; f.helmfleck('team',30); f.brille_(27,26,55,(62,86,84))
    f.dazu(quader(f.hp(180,16,.06),(.10,.62,.36),'team',.02,hart=1),'KOPF')
    f.waffe_(sturmgewehr()); 
    if '_F_' in skl: f.fahne_()
    return f
def panzerjaeger():
    f=Soldat('NITHNT_SKL',1.04,'oliv'); s_=dict(tarn='sand'); K='khaki'; f.anzug(**s_); f.jacke(.95,**s_); f.hose(**s_,stiefel=(112,84,56),weit=1.04); f.knie_((96,82,58),gurt=(120,104,72),seite=(1,-1))
    for v in(1,-1): f.aermel(v,**s_,lang=1. if v<0 else .45,handfarbe=(70,60,48),hand='leder')
    W=(128,104,68); f.tafel_(f.hz+.9,f.sz-.95,-60,60,.12,.18,'nylon',oben=.9,farbe=W,molle=.46); f.tafel_(f.hz+.9,f.sz-.35,140,220,.12,.18,'nylon',farbe=W,molle=.46); f.traeger(.80,.24,.20,'band',farbe=W); f.schlauch_(f.hz+1.0,f.hz+1.9,.14,'nylon',farbe=W,molle=.46); f.koppel(farbe=(92,74,48)); f.kragen_(.46,.12,**s_)
    # Schulterpolster rechts unter dem Rohr, Armbinde links in Spielerfarbe
    f.schulterplatte(-1,'nylon',1.4,.95,farbe=(92,74,48),falten=.3); f.armband(1,.36,.95,.86,'team'); f.schulterplatte(1,'team',1.0,.90,rand=0)
    f.dazu([Stueck([[f.huelle(z,w,.36) for w in np.linspace(-46,46,7)] for z in(f.sz-1.75,f.sz-1.70,f.sz-1.12,f.sz-1.07)],'team',(f.x,0,f.sz-1.4),muster=1)],'BRUST')
    for w in(-40,-14,14,40): f.tasche_(w,f.hz+1.40,(.50,.72,.80),.44,'BRUST',(150,126,84),.5)
    f.an_koerper(quader((0,0,0),(.42,1.15,.70),'kunst',.09,farbe=(84,88,64))+[q for y in(-.28,.28) for q in walze((.18,y,0),(1,0,0),[(0,.24),(.16,.24),(.17,.18)],'kunst',9,farbe='schwarz')+deckel((.40,y,0),(1,0,0),.19,'glas',9,farbe=(110,80,120))],0,f.sz-.70,.52,'BRUST')      # Fernglas auf der Brust
    f.dazu(strang(zug([f.huelle(f.sz-.55,14,.40),f.huelle(f.sz+.05,24,.24),f.huelle(f.sz+.42,60,.16)],6),.05,'band',4)+strang(zug([f.huelle(f.sz-.55,-14,.40),f.huelle(f.sz+.05,-24,.24),f.huelle(f.sz+.42,-60,.16)],6),.05,'band',4),'BRUST')
    f.tasche_(66,f.hz-.25,(.85,1.30,1.35),.42,'BECKEN',(150,126,84),.40); f.tasche_(-62,f.hz+.1,(.46,.72,.85),.36,'BECKEN',(150,126,84)); f.tasche_(-105,f.hz+.05,(.50,.80,.95),.36,'BECKEN',(128,104,68)); f.an_koerper(flasche_(1.2,.38,(112,104,70)),112,f.hz+.05,.56)
    # Tragegestell mit Ersatzrohr, schraeg ueber der linken Schulter, damit das Startrohr rechts frei bleibt
    m=f.ruecken(f.sz-1.5,.30); f.dazu(quader(m+c((-.18,.05,-.15)),(.36,1.9,2.9),'nylon',.12,farbe=W,molle=.46)+[q for z in(-1.35,1.0) for q in quader(m+c((-.42,.25,z)),(.22,2.0,.20),'stahl',.05,farbe=(96,92,72))],'BRUST'); f.dazu(bewege(ersatzrohr(6.4,.54),m+c((-1.10,.62,.75)),roll=-13),'BRUST'); f.dazu(bewege(packtasche((.55,.95,1.5),'nylon',.36,farbe=(150,126,84)),m+c((-.68,-.62,-.55)),180),'BRUST'); f.dazu(walze(m+c((-.55,-.95,-1.75)),(0,1,0),[(0,.05),(.01,.36),(.1,.40),(1.8,.40),(1.89,.36),(1.9,.05)],'nylon',10,farbe='dunkeloliv',falten=1.),'BRUST')
    # Kopf: Feldmuetze mit Schirm in Spielerfarbe, grosser Gehoerschutz mit Sprechbuegel, Schutzbrille auf den Augen
    f.kopf_('schnauz',falten=1); K_=lambda a,z,r:f.kp(-.06+(r*.86 if math.cos(a)>0 else r*1.02)*math.cos(a),r*.86*math.sin(a),z); A=np.linspace(-math.pi,math.pi,19); o=tuple(f.kp(0,0,1.7))
    f.dazu([Stueck([[K_(a,z+.05*math.cos(a),r) for a in A] for z,r in((1.42,.94),(1.46,1.02),(1.78,1.03),(1.80,.98))],'tuch',o,zu=True,tarn='sand',naht=()),Stueck([[K_(a,z+.05*math.cos(a)+(.06 if math.cos(a)>.5 else 0),r) for a in A] for z,r in((1.79,1.00),(2.04,1.055),(2.24,1.03),(2.33,.90),(2.37,.45),(2.38,.02))],'team',o,zu=True,dichte=1.3,falten=.45)],'KOPF')
    sch=lambda t,d:[f.kp(-.06+.80*math.cos(a)+t*.50*math.cos(a)**.6,(.80+.10*t)*math.sin(a),1.62-.13*t*t-.10*math.sin(a)**2+d) for a in np.radians(np.linspace(-64,64,13))]        # fester Schirm: eine geschlossene Schale
    f.dazu([Stueck([sch(0,.05),sch(.5,.05),sch(.92,.045),sch(1.,.0),sch(.92,-.045),sch(.5,-.05),sch(0,-.05)],'nylon',tuple(c(f.kp(.62,0,1.57))),farbe=(116,94,60),naht=(),dichte=1.3)]+strang(sch(1.,0),.04,'band',4,farbe=(84,68,44)),'KOPF'); f.dazu(sechs(f.kp(.88,0,2.02),(1,0,.05),.20,.06,'kunst',farbe='bronze'),'KOPF')
    for v in(1,-1): p=f.kp(-.02,v*.84,1.0); f.dazu(walze(p,(0,v,.0),[(-.12,.40),(-.02,.50),(.10,.52),(.12,.46),(.34,.44),(.42,.34),(.43,.02)],'kunst',12,farbe=(204,160,58) if 1 else 0,ring=((.0,.36,'schwarz'),),staub=.2),'KOPF')
    f.dazu([Stueck([[f.kp(-.02+q,1.06*np.sign(math.cos(a))*abs(math.cos(a))**.5,1.02+1.46*math.sin(a)**.5) for a in np.radians(np.linspace(3,177,15))] for q in(-.15,.15)],'kunst',tuple(f.kp(0,0,1)),farbe='schwarz')]+strang(zug([f.kp(.1,1.10,.82),f.kp(.55,1.02,.42),f.kp(.90,.45,.30)],6),.045,'kunst',4,farbe='schwarz')+[F_.kugel(f.kp(.93,.36,.31),.10,'strick',6,3,farbe='schwarz')],'KOPF')
    W_=np.radians(np.linspace(-68,68,9)); f.dazu([Stueck([[f.kp(.86*math.cos(a)**.8,.84*math.sin(a),z) for a in W_] for z in(.90,1.28)],'glas',tuple(f.kp(0,0,1.1)),farbe=(104,72,30),dichte=1.7)]+strang([f.kp(.90,0,1.27),f.kp(.93,0,1.12),f.kp(.95,0,.96)],.05,'kunst',5,farbe='schwarz')+strang([f.kp(.88*math.cos(a)**.8,.86*math.sin(a),.90) for a in W_],.035,'kunst',4,farbe='schwarz')+strang([f.kp(.88*math.cos(a)**.8,.86*math.sin(a),1.29) for a in W_],.045,'kunst',4,farbe='schwarz'),'KOPF')
    f.waffe_(startrohr()); return f
def pionier(skl='NICNSC_SKL',suche=False):
    """suche: beim Minenraeumen auf dem Skelett des Arbeiters, Suchgeraet in der rechten Hand, Gewehr quer auf dem Ruecken"""
    f=Soldat(skl,1.12,'dunkel'); t=dict(tarn='wald'); P=(92,94,78); f.anzug(aus=.06,**t); f.hose(**t,stiefel=(70,58,46),weit=1.10,dick=1.06,schaft=1.35 if suche else 2.2); f.knie_((206,170,64),gurt=(58,60,48),g=1.06)
    for v in(1,-1):
        f.aermel(v,**t,weit=1.05,handfarbe=(196,158,92),handg=1.12); f.schulterplatte(v,'team',1.7,1.12,hart=1)
        T=('LS','LW') if v>0 else ('RS','RW')                                                   # Oberschenkelschutz an der Weste
        A=f.o[T[0]]; G=[[A+c((( .98+q)*math.cos(w)-.02,v*.12+(.94+q)*math.sin(w)*v,z)) for w in np.radians((-34,-10,20,50,80,104))] for z,q in((-.35,-.02),(-.40,.12),(-1.4,.13),(-2.35,.08),(-2.42,-.04))]; f.dazu([Stueck(G,'nylon',tuple(A+c((0,0,-1.2))),farbe=P,molle=.50)]+[Stueck([[A+c(((1.02)*math.cos(w)-.02,v*.12+(.98)*math.sin(w)*v,z)) for w in np.radians(np.linspace(-170,170,13))] for z in(-1.95,-1.72)],'band',tuple(A+c((0,0,-1.8))),dichte=.7)],T[0])
    # dicke Splitterschutzweste: Rumpfmantel, Brustplatte, Unterleibsschutz, hoher Kragen
    f.schlauch_(f.hz+.55,f.sz-.35,.24,'nylon',farbe=P,falten=.6); f.tafel_(f.hz+1.05,f.sz-.25,-50,50,.20,.40,'nylon',oben=.78,farbe=P,molle=.50); f.tafel_(f.hz+.9,f.sz+.0,132,228,.20,.26,'nylon',oben=.85,farbe=P)
    f._sp([(f.sz-.45,f.x,0,1.32,1.34,1.86,'BRUST'),(f.sz+.05,f.x,0,1.10,1.18,1.68,'BRUST'),(f.sz+.42,f.x+.05,0,.90,1.02,1.16,'BRUST'),(f.sz+.58,f.x+.08,0,.60,.70,.72,'BRUST')],'nylon',n=18,farbe=P)
    x=(f.o['BRUST'][0]+f.k[0])/2; A=np.linspace(-math.pi,math.pi,19); kr=lambda r,z,b=0:[c((x+(r+.06)*math.cos(a)*(1.10 if math.cos(a)<0 else 1.),r*1.10*math.sin(a),f.sz+z+.30*max(0,-math.cos(a))-.22*max(0,math.cos(a))**2)) for a in A]; f.dazu([Stueck([kr(.98,.30),kr(1.12,.42),kr(1.18,.95),kr(1.10,1.10),kr(.98,1.08)],'nylon',(x,0,f.sz+.6),zu=True,farbe=P),Stueck([kr(.98,1.08),kr(.90,.4)],'nylon','innen',zu=True,farbe=(60,62,50),dichte=.6)],'BRUST')
    G=[[f.huelle(max(z,f.hz-.7),w,q)*c((1,1,0))+c((0,0,z)) for w in np.linspace(-b,b,7)] for z,b,q in((f.hz+.70,40,.30),(f.hz+.60,40,.42),(f.hz-.5,36,.46),(f.hz-1.55,26,.52),(f.hz-1.65,24,.40))]; f.dazu([Stueck(G,'nylon',(f.x,0,f.hz-.4),farbe=P,druck=[('sechseck',(f.x+1.5,0,f.hz-.45),(1,0,0),(0,0,1),.42,'bronze',(92,94,78))])],'BECKEN')
    f.koppel(r=.34,b=.36,farbe=(58,60,48),schnalle=None)
    for w,g_ in((-26,(.50,.66,1.0)),(0,(.50,.66,1.0)),(26,(.50,.66,1.0))): f.tasche_(w,f.hz+1.55,g_,.76,'BRUST',(118,116,88),.40)
    f.an_koerper(funkgeraet(2.0),-42,f.sz-1.0,.74,'BRUST'); f.an_koerper(walze((0,0,-.5),(.25,0,1),[(0,.10),(.02,.15),(.7,.15),(.75,.22),(1.05,.22),(1.07,.15)],'kunst',9,farbe='anthrazit')+deckel((.27,0,.56),(.25,0,1),.17,'glas',9,farbe=(236,226,180)),38,f.sz-.95,.68,'BRUST')          # Taschenlampe
    # Koppel: Drahtrolle, Zangentasche, Markierfaehnchen
    f.an_koerper(walze((0,-.30,0),(0,1,0),[(0,.62),(.06,.62),(.07,.42),(.53,.42),(.54,.62),(.60,.62)],'kunst',13,farbe=(206,120,48),rille=.09)+[q for v in(1,-1) for q in deckel((0,v*.305,0),(0,v,0),.60,'kunst',13,farbe=(70,66,56))],96,f.hz-.05,.92,dreh=0) ; f.tasche_(-74,f.hz-.05,(.60,1.0,1.15),.46,'BECKEN',(118,116,88))
    for i in range(4): p=f.huelle(f.hz-.2,-108-7*i,.62); f.dazu(strang([p+c((0,0,-.6)),p+c((-.06,-.02*i,1.5+.12*i))],.035,'stahl',4)+beid([[p+c((-.06,-.02*i,1.10+.12*i)),p+c((-.62,-.05*i,1.18+.12*i))],[p+c((-.06,-.02*i,1.5+.12*i)),p+c((-.60,-.05*i,1.5+.12*i))]],'kunst',('dir',0,-1,0),farbe=(196,62,42) if i%2 else (226,196,70),staub=.1),'BECKEN')
    # Werkzeugrucksack: harter Kasten mit Warnstreifen, Suchgeraet, Spaten, Bolzenschneider
    m=f.ruecken(f.sz-1.55,.44)-c((.60,0,0)); f.dazu(quader(m,(1.15,2.35,2.7),'kunst',.16,farbe=(112,108,82))+quader(m+c((-.02,0,1.42)),(1.25,2.45,.34),'team',.10,hart=1)+quader(m+c((-.62,0,-.95)),(.12,2.1,.40),'kunst',.03,farbe=(206,170,64),ring=((.0,1.,'warn'),))+[q for v in(1,-1) for q in quader(m+c((-.62,v*.72,.45)),(.10,.24,1.5),'band',.02)+quader(m+c((-.66,v*.72,1.05)),(.10,.32,.24),'stahl',.03,farbe='bronze')]+quader(m+c((0,0,-1.42)),(1.0,2.1,.20),'stahl',.05,farbe=(76,76,70)),'BRUST')
    if suche:
        w_=math.radians(42); gx=c((0,math.sin(w_),math.cos(w_))); gy=c((1.,0,0)); gz=np.cross(gx,gy); o=m+c((-1.20,-.15,.15)); f.dazu(bewege(kurzflinte(),o-gx*2.5,R=np.stack([gx,gy,gz],1)),'BRUST')
        for x_ in(.9,4.3): f.dazu(bewege(quader((x_,0,0),(.24,.98,1.30),'band',.03,farbe=(58,60,48)),o-gx*2.5,R=np.stack([gx,gy,gz],1)),'BRUST')
    else: f.dazu(bewege(suchgeraet(),m+c((-.92,-.80,-.62)),roll=7),'BRUST')
    f.dazu(bewege(spaten(),m+c((-.88,.62,.35)),dreh_=180,roll=-5),'BRUST'); f.dazu(bewege(bolzenschneider(),m+c((.05,1.36,.15)),90,roll=0),'BRUST')
    f.dazu([q for z in(-.55,.75) for q in quader(m+c((-.98,.05,z)),(.16,2.0,.22),'band',.03)],'BRUST')
    # Helm: hart, Spielerfarbe, Schweissbrille mit zwei runden Glaesern, Ohrenschutz an der Schiene
    f.kopf_('voll'); f.helm('team','kunst',(58,60,48),vorn=10,ohr=-26,nacken=-34,halter=0,hart=1); f.helmband(12,8,.045,'band',farbe='schwarz',a0=40,a1=320); f.tuch_hals('strick',.10,0,farbe=(120,112,86))
    for v in(1,-1): p=f.hp(v*22,27,.05); d=ein(p-f.kp(-.07,0,1.0)); d=ein(d+c((.5,0,0))); f.dazu(walze(p-d*.12,d,[(0,.42),(.05,.47),(.34,.45),(.38,.49),(.48,.49),(.50,.38)],'kunst',12,farbe=(92,66,44),ring=((.55,1.,'bronze'),),staub=.2)+deckel(p+d*.36,d,.39,'glas',12,farbe=(38,84,62),dichte=1.7),'KOPF')
    f.dazu(strang([f.hp(-6,28,.14),f.hp(6,28,.14)],.10,'kunst',5,farbe='bronze'),'KOPF'); f.dazu([Stueck([[f.hp(a,p+27*0,.055+q) for a in np.linspace(v*40,v*62,4)] for p,q in((20,-.03),(22,.02),(32,.02),(34,-.03))],'leder',tuple(f.kp(0,0,1.2)),farbe=(92,66,44)) for v in(1,-1)],'KOPF')
    if suche:
        B=f.nm.index('BONE_MINED'); f.starr.append(('MINED_SKIN','BONE_MINED',bewege(suchgeraet_hand(),f.M[B][:3,3],R=f.M[B][:3,:3])))
    else: f.waffe_(kurzflinte())
    if '_F_' in skl: f.fahne_()
    return f
def sanitaeter():
    f=Soldat('AIRPLT_SKL',1.10,'oliv'); H=(196,182,146); t=dict(farbe=H); K_='weiss'; f.anzug(farbe=H,aus=.05); f.hose(farbe=(168,154,118),stiefel=(134,106,72),weit=1.12,dick=1.05); f.knie_((210,204,186),gurt=(140,126,94),g=.94)
    # langer weicher Parka: Schoss in zwei Haelften, die den Beinen folgen, mit hellem Futter
    for v,q in((1,'LS'),(-1,'RS')):
        Z=[(f.hz+.70,.06,'BECKEN'),(f.hz+.1,.20,'BECKEN'),(f.hz-.75,.30,q),(f.hz-1.7,.38,q),(f.hz-2.35,.40,q)]; G=[[(f.x+(1.04+r)*math.cos(w),v*((1.18+r)*math.sin(w)-.03),z+.06*math.sin(w*7)*(z<f.hz-1.6)) for w in np.linspace(.0,math.pi,11)] for z,r,_ in Z]
        for inn in(0,1): T=Stueck(G,'tuch',('gegen',f.x,0,f.hz-1) if inn else (f.x,0,f.hz-1),farbe=(120,108,80) if inn else H,dichte=.4 if inn else 1.,naht=(),saum=(1.,),falten=1.4); T.K=[z[2] for z in Z]; f.dazu(T,'BECKEN')
    KR=lambda o,ax,r,ob=(0,0,1):('kreuz',tuple(o),ax,ob,r)
    for v in(1,-1):
        f.aermel(v,'tuch',farbe=H,weit=1.14,dick=1.05,hand='leder',handfarbe=(150,128,92),handg=1.06,schoner='kunst',schonerfarbe=(206,200,182),falten=1.2); a,b,h,A,H_,d,e1,e2=f.achse(v); ob=ein(c((0,0,1.))-d*d[2]); E=f.o[b]; m=A+(E-A)*.60; f.armband(v,.60,1.05,.90,'nylon',farbe='weiss',falten=.2,staub=.1,druck=[KR(m+ob*.90,ob,.50,e1)],dichte=1.4)
    # Schulterumhang mit Kapuze im Nacken, beides Spielerfarbe
    x=f.x; A_=np.linspace(-math.pi,math.pi,23); U=[(f.sz+.74,.62,.70,.78),(f.sz+.52,.90,1.00,1.12),(f.sz+.18,1.12,1.26,1.72),(f.sz-.30,1.34,1.46,2.02),(f.sz-.95,1.46,1.62,2.08),(f.sz-1.02,1.36,1.52,1.96)]
    G=[[(x+(vo if math.cos(a)>0 else hi)*np.sign(math.cos(a))*abs(math.cos(a))**.9,se*np.sign(math.sin(a))*abs(math.sin(a))**.9,z+(.05*math.sin(a*6) if i>2 else 0)-(.30*max(0,-math.cos(a)) if i>3 else 0)+(.42*max(0,math.cos(a))**2 if i>3 else 0)) for a in A_] for i,(z,vo,hi,se) in enumerate(U)]; f.dazu([Stueck(G,'team',(x,0,f.sz-.6),zu=True,falten=1.3,dichte=1.1)],'BRUST')
    kx=f.k[0]-.35; G=[]                                          # Kapuze: weicher Beutel, offen nach oben
    for i,(t,r,dz) in enumerate(((0,.62,.10),(.25,.98,.34),(.5,1.10,.12),(.75,1.0,-.34),(1.,.62,-.66))): G.append([(kx-.55-.30*math.sin(t*3.14)+ (-.62*r*math.cos(w)),1.08*r*math.sin(w)*(1-.12*t),f.sz+.74+dz-.22*math.cos(w)) for w in np.linspace(-1.9,1.9,11)])
    f.dazu(beid(G,'team',(kx-.2,0,f.sz+.55),innen='team',dicke=.10,falten=1.2),'BRUST'); f._sp([(f.sz+.42,x+.02,0,.80,.92,.96,'BRUST'),(f.sz+.72,x+.05,0,.92,1.0,1.02,'BRUST'),(f.sz+1.0,x+.08,0,.84,.90,.92,'BRUST'),(f.sz+1.04,x+.08,0,.60,.66,.66,'BRUST')],'team',n=14,falten=1.2)
    f.koppel(farbe=(120,104,74),r=.24)
    # Schutzweste mit Taschen, Verbandspaeckchen, Schere, Leuchte
    W=(158,146,110); TA=(186,172,132); f.weste(W,aus=.20); f.schlauch_(f.hz+.86,f.hz+1.06,.40,'band',farbe=(120,104,74))
    for w_ in(-40,-14,14,40): f.tasche_(w_,f.hz+1.52,(.46,.68,.92),.56,'BRUST',TA,.42)
    for w_ in(-66,66): q=f.huelle(f.hz+1.62,w_,.66); R_=matrix(w_); f.dazu(bewege(packtasche((.42,.86,.92),'nylon',0,0,4,10,farbe='weiss',druck=[KR(q+R_@c((.2,0,0)),R_@c((1.,0,0)),.34)],dichte=1.6,staub=.2),q,w_)+bewege(quader((.0,0,.0),(.50,.90,.10),'band',.02,farbe=(120,104,74)),q-c((0,0,.36)),w_),'BRUST')
    for w_ in(-112,112): f.tasche_(w_,f.hz+1.5,(.46,.86,1.05),.46,'BRUST',TA,.40)
    S_=strang([(0,-.10,.42),(0,-.17,.62),(0,-.05,.74),(0,.0,.40),(0,.05,.74),(0,.17,.62),(0,.10,.42)],.05,'kunst',5,farbe=(196,84,44))+quader((0,0,.05),(.10,.16,.80),'stahl',.03,farbe=(176,178,174)); f.an_koerper(S_,-27,f.hz+1.72,.86,'BRUST')      # Verbandschere
    for v,T in((1,'LS'),(-1,'RS')): A=f.o[T]; f.dazu(bewege(packtasche((.36,1.0,1.15),'nylon',.40,farbe=TA),A+c((-.08,v*1.12,-2.35)),v*90),T)
    # Umhaengetasche links vor der Huefte, Riemen quer, weisses Feld mit gruenem Kreuz
    w=72; p=f.huelle(f.hz-.55,w,.72); R_=matrix(w); f.dazu(bewege(packtasche((.95,1.75,1.55),'nylon',.0,0,4.5,12,farbe=(176,160,118),druck=[KR(p+R_@c((.45,0,-.16)),R_@c((1.,0,0)),.60)],dichte=1.5),p,w)+bewege([Stueck([[(-.45,q*.92,.82) for q in(-1,0,1)],[(.40,q*.94,.86) for q in(-1,0,1)],[(.58,q*.94,.66) for q in(-1,0,1)]],'nylon',(0,0,0),farbe=(150,134,96))]+quader((.60,.52,.62),(.08,.20,.26),'kunst',.02,farbe='bronze')+quader((.60,-.52,.62),(.08,.20,.26),'kunst',.02,farbe='bronze'),p,w),'BECKEN')
    f.band(58,-40,f.hz+.75,f.sz-1.0,'band',.20,.50,farbe=(150,134,96),n=10); f.band(122,212,f.hz+.75,f.sz-1.0,'band',.20,.50,farbe=(150,134,96),n=8)
    f.tasche_(-66,f.hz-.15,(.60,1.05,1.05),.40,'BECKEN',(176,160,118)); f.an_koerper(flasche_(1.3,.40,(150,140,104)),-108,f.hz-.1,.60); f.an_koerper([q for i in range(2) for q in walze((0,-.22+.44*i,-.36),(0,0,1),[(0,.19),(.02,.21),(.72,.21),(.74,.17),(.75,.02)],'strick',8,farbe='weiss')],-30,f.hz+.22,.50)          # Verbandrollen
    f.dazu(strang(zug([f.huelle(f.sz-.70,24,.72),f.huelle(f.sz-1.25,14,.74),f.huelle(f.sz-1.75,2,.74),f.huelle(f.sz-1.25,-12,.74),f.huelle(f.sz-.70,-24,.72)],11),.07,'kunst',5,farbe=(58,62,64))+walze(f.huelle(f.sz-1.8,2,.72),(1,0,0),[(0,.20),(.02,.23),(.12,.23),(.13,.02)],'stahl',10,farbe=(190,190,184)),'BRUST')            # Stethoskop
    # grosser heller Rucksack, Trage darueber, Kreuz auf der Rueckseite und auf dem Deckel
    m=f.ruecken(f.sz-1.60,.52)-c((.68,0,0)); n0=len(f.S); f.rucksack((1.35,2.75,3.0),f.sz-1.60,(206,194,160),.52,seiten=0,front=0,gurte=0); m=f.ruecken(f.sz-1.60,.52)-c((.675,0,0))
    f.S[n0].k['druck']=[KR(m+c((-.70,0,-.20)),(-1,0,0),1.0)]; f.S[n0+1].k['druck']=[KR(m+c((-.05,0,1.72)),(0,0,1),.62,(1,0,0))]; f.S[n0].dichte=f.S[n0+1].dichte=1.25
    f.dazu([q for v in(1,-1) for q in [Stueck([[m+c((-.68,v*1.02+d,-1.35)),m+c((-.74,v*1.02+d,0)),m+c((-.79,v*1.02+d,1.15)),m+c((-.40,v*1.02+d,1.74))] for d in(-.11,.11)],'band',('dir',-1,0,.3),farbe=(120,104,74))]+quader(m+c((-.76,v*1.02,.75)),(.10,.30,.24),'kunst',.02,farbe='bronze')],'BRUST')
    z_=m+c((.02,0,2.12)); f.dazu([q for dx,dz in((.24,.02),(-.24,-.02)) for q in walze(z_+c((dx,-2.35,dz)),(0,1,0),[(0,.08),(.02,.12),(.50,.12),(.52,.09),(4.18,.09),(4.20,.12),(4.68,.12),(4.7,.08)],'kunst',8,farbe=(150,112,70))]+walze(z_+c((0,-1.72,0)),(0,1,0),[(0,.05),(.01,.44),(.10,.50),(1.1,.51),(2.3,.51),(3.34,.50),(3.43,.44),(3.44,.05)],'team',14,falten=1.2)+[q for y in(-1.15,.0,1.15) for q in walze(z_+c((0,y-.10,0)),(0,1,0),[(0,.46),(.02,.55),(.18,.55),(.20,.46)],'band',14,farbe=(120,104,74))],'BRUST')          # zusammengerollte Trage quer oben auf dem Rucksack
    f.dazu(walze(m+c((-.05,-1.25,-1.86)),(0,1,0),[(0,.05),(.01,.34),(.08,.40),(2.42,.40),(2.49,.34),(2.5,.05)],'nylon',11,farbe=(150,134,96),falten=1.)+[q for y in(-.8,.8) for q in walze(m+c((-.05,y-.08,-1.86)),(0,1,0),[(0,.36),(.02,.44),(.14,.44),(.16,.36)],'band',11,farbe=(120,104,74))],'BRUST')      # Decke unten
    # rechts Sauerstoffflasche in Schlaufen, links Infusionsbeutel und Tasche
    o=m+c((-.05,-1.86,-1.35)); f.dazu(walze(o,(0,0,1),[(0,.05),(.01,.34),(.08,.41),(1.75,.41),(1.98,.32),(2.10,.16),(2.22,.15)],'kunst',13,farbe=(222,220,208),ring=((.62,.72,(40,132,84)),))+walze(o+c((0,0,2.18)),(0,0,1),[(0,.13),(.20,.13),(.22,.05)],'stahl',8,farbe='bronze')+walze(o+c((-.02,0,2.30)),(-1,0,0),[(0,.08),(.34,.08),(.35,.17),(.45,.17),(.46,.02)],'stahl',8,farbe=(150,152,150))+[q for z in(.35,1.25) for q in walze(o+c((0,0,z)),(0,0,1),[(0,.36),(.02,.45),(.18,.45),(.20,.36)],'band',13,farbe=(120,104,74))]+strang(zug([o+c((.05,.05,2.34)),o+c((.35,.15,2.55)),o+c((.75,.45,2.2)),o+c((1.0,.75,1.7))],8),.05,'kunst',5,farbe=(70,120,96)),'BRUST')
    o=m+c((-.05,1.62,-.55)); f.dazu(bewege(packtasche((.62,1.15,1.45),'nylon',.36,farbe=TA),o,90),'BRUST'); o=m+c((-.05,1.66,.85)); f.dazu(quader(o,(.80,.26,1.0),'glas',.10,farbe=(206,216,206))+quader(o+c((0,.14,-.05)),(.46,.03,.50),'kunst',.01,farbe=(40,132,84))+quader(o+c((0,0,.54)),(.40,.16,.14),'kunst',.03,farbe='weiss')+strang(zug([o+c((0,0,-.5)),o+c((.3,.25,-.75)),o+c((.62,.1,-.4)),o+c((.70,-.2,.2))],8),.04,'kunst',5,farbe=(214,220,210)),'BRUST')
    # Helm mit hellem Ueberzug: Kreuz vorn, oben und hinten; Brille mit klaren Glaesern im Gesicht
    f.kopf_('stoppel',haar=(52,40,32)); o=f.kp(-.07,0,1.12); f.helm('tuch',farbe=(212,202,172),naht=(),saum=(),falten=.45,randfarbe=(140,126,94),halter=0,schiene=0,druck=[KR(f.hp(0,30),(1,0,.62),.40),KR(f.hp(0,90),(0,0,1),.52,(1,0,0)),KR(f.hp(180,22),(-1,0,.45),.40)],staub=.3); f.helmband(0,9,.05,'band',farbe=(140,126,94))
    for v in(1,-1): q=f.kp(.80,v*.32,1.08); f.dazu(deckel(q,(1,v*.22,0),.21,'glas',10,farbe=(170,190,190),dichte=1.3)+strang([q+c((0,.225*math.cos(a),.225*math.sin(a))) for a in np.linspace(0,2*math.pi,9)],.03,'kunst',4,farbe='schwarz'),'KOPF')
    return f
TRUPP={'JBISCHUE':schuetze,'JBISCHUEF':lambda:schuetze('AIRNGR_F_SKL'),'JBIPANZ':panzerjaeger,'JBIPION':pionier,'JBIPIONF':lambda:pionier('NICNSC_F_SKL'),'JBISANI':sanitaeter,'JBIPIOS':lambda:pionier('UIWRKR_SKL',True)}
POSE_B={'JBISCHUE':('AIRNGR_ATA',3),'JBISCHUEF':('AIRNGR_F_FDP2',60),'JBIPANZ':('NITHNT_STA',0),'JBIPION':('NICNSC_STA',0),'JBIPIONF':('NICNSC_F_FDP2',60),'JBISANI':('AIRPLT_STA',0),'JBIPIOS':('UIWRKR_MS',0)}
