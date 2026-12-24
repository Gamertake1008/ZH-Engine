"""Waffen und Figuren der chinesischen Infanterie. ALLE: Name+Fassung -> Bauplan; POSE: Bild fuer die Vorschau je Figur."""
from inf_figur import *; from inf_figur import _grund
W_='waffe'; TIEF=(58,62,68); STAHL=(168,174,178); MESSING=(214,168,70)
def lauf(x0,x1,r=.13,y=0,z=0,stoff=W_,**k): return rohr((x0,y,z),(x1,y,z),r,stoff,8,**k)
def griff(x=0,z=-.25,l=1.0,b=.30,**k): return profil([(x+.28,z),(x-.28,z),(x-.62,z-l),(x-.10,z-l)],b,W_,**k)
def bajonett(x,z=0): return profil([(x,z-.05),(x+2.3,z+.02),(x,z+.16)],.07,'lack',farbe=(206,212,216))+[block((x-.1,0,z+.05),(.35,.30,.34),W_,.05)[0]]
# --- Gewehre
def qbz95(korpus=(74,80,78),magazin=(66,72,70),lang=0,bajo=0,zeichen_=None):
    """Bullpup: Magazin hinter dem Griff, Tragebuegel mit Visier"""
    S=profil([(-2.7,.42),(-2.7,-.95),(-2.2,-1.0),(-1.7,-.62),(1.6,-.62),(2.3,-.80),(4.5,-.62),(4.9,-.28),(4.9,.12),(2.6,.36)],.56,W_,farbe=korpus)+griff(.35,-.55,1.05,farbe=korpus)
    S+=profil([(-.5,.36),(-.1,.98),(2.5,.98),(3.1,.36),(2.7,.36),(2.3,.74),(.1,.74),(-.1,.36)],.24,W_,farbe=TIEF)+[block((2.45,0,1.05),(.18,.16,.26),W_,.03)[0]]
    S+=profil([(-.85,-.6),(-1.75,-.6),(-1.45,-1.55),(-1.0,-2.15),(-.35,-1.95),(-.68,-1.35)],.34,W_,farbe=magazin)+lauf(4.9,7.4+lang,.13,z=-.10)+[dreh((6.7+lang,0,-.10),(1,0,0),[(0,.13),(.05,.23),(.65,.23),(.7,.14)],W_,8,rillen=1)]+block((-2.75,0,-.25),(.20,.60,1.30),'lack',.06,farbe=(40,42,44))
    if zeichen_: S+=[s for v in(1,-1) for s in block((3.4,v*.30,-.30),(1.1,.05,.26),'lack',.02,farbe=zeichen_)]
    return S+(bajonett(7.3,-.10) if bajo else [])
def qbz191(korpus=(86,94,102),akzent=None,granat=0):
    """Sturmgewehr mit Schiene, Zielfernrohr und Schubschaft"""
    S=profil([(-.9,.35),(-.9,-.42),(2.1,-.42),(2.1,.35)],.50,W_,farbe=korpus)+block((3.7,0,-.02),(3.2,.50,.62),W_,.12,farbe=korpus)+griff(-.1,-.38,1.05,farbe=TIEF)+[s for z in(.34,) for s in block((2.0,0,z+.06),(5.6,.22,.14),W_,.03,farbe=TIEF,rillen=1)]
    S+=lauf(-2.2,-.9,.16,z=.0)+profil([(-2.9,.28),(-2.9,-.95),(-2.45,-.95),(-1.6,-.30),(-1.6,.20)],.36,W_,farbe=korpus)+profil([(.6,-.4),(1.5,-.4),(1.85,-1.3),(1.75,-2.0),(.95,-1.9),(.9,-1.2)],.30,W_,farbe=TIEF)
    S+=lauf(5.3,7.5,.12,z=0)+[dreh((6.8,0,0),(1,0,0),[(0,.12),(.05,.21),(.6,.21),(.65,.14)],W_,8,rillen=1)]+[dreh((.3,0,.78),(1,0,0),[(0,.20),(.02,.26),(.5,.26),(.7,.19),(1.3,.19),(1.5,.30),(1.95,.30),(1.97,.24)],W_,10,farbe=TIEF),scheibe((2.26,0,.78),(1,0,0),.24,'leuchtglas',10,farbe=(110,170,200))]
    if granat: S+=[dreh((2.6,0,-.62),(1,0,0),[(0,.28),(.1,.32),(2.6,.32),(2.7,.26)],W_,10,farbe=TIEF),scheibe((5.31,0,-.62),(1,0,0),.24,'schwarz',10)]
    if akzent: S+=[dreh((4.6,0,-.02),(1,0,0),[(0,.36),(.02,.40),(.34,.40),(.36,.36)],'lack',10,farbe=akzent)]
    return S
def gatling(rohre=6,r=.40,l=5.0,x=2.6,y=0,z=-.25,dick=.11):
    S=[dreh((x-1.0,y,z),(1,0,0),[(0,.35),(.05,r+.24),(.95,r+.24),(1.0,r+.05)],W_,14,farbe=(96,102,100))]
    for i in range(rohre): a=2*math.pi*i/rohre; S+=lauf(x,x+l,dick,y+r*.80*math.cos(a),z+r*.80*math.sin(a),farbe=STAHL)
    for q in(.30,.66,.94): S+=[dreh((x+l*q,y,z),(1,0,0),[(0,r*.4),(0,r+.10),(.22,r+.10),(.22,r*.4)],W_,14,farbe=TIEF)]
    return S
def minigun():
    """tragbare Gatling mit Gurtkasten"""
    S=gatling()+block((-.2,0,-.10),(2.6,.92,.96),W_,.16,farbe=(104,96,72))+griff(-.3,-.5,.95,farbe=TIEF)+lauf(-2.6,-1.4,.18,z=-.05)+block((-2.6,0,-.25),(.28,.45,1.25),'lack',.08,farbe=(48,46,42))
    S+=block((.7,-.95,-.95),(1.5,.85,1.15),'lack',.10,farbe=(124,104,60))+[seil([(.7,-.95,-.4),(.7,-.80,.10),(.6,-.40,.30)],.20,'lack',6,farbe=MESSING)]+profil([(1.0,.36),(1.2,.95),(3.0,.95),(3.2,.36),(2.9,.36),(2.8,.70),(1.4,.70),(1.3,.36)],.20,W_,farbe=TIEF)
    return S+[s for s in block((4.2,0,-.88),(.9,.24,.55),W_,.06,farbe=TIEF)]
def pistole(): return profil([(-.75,.34),(-.75,.02),(1.5,.02),(1.55,.34)],.26,W_)+profil([(-.35,.05),(-.80,.05),(-1.05,-.85),(-.58,-.90)],.24,'lack',farbe=(92,52,34))+lauf(1.5,1.75,.09,z=.18)+profil([(.0,.0),(.5,.0),(.4,-.25),(.05,-.25)],.08,W_)
def mpi():
    """kurze Maschinenpistole mit Schalldaempfer, einhaendig"""
    return profil([(-1.7,.42),(-1.7,-.15),(1.2,-.15),(1.3,.42)],.44,W_,farbe=(70,76,76))+griff(-.45,-.1,.95,.28)+profil([(.55,-.1),(1.0,-.1),(1.15,-1.5),(.72,-1.55)],.26,W_,farbe=TIEF)+[dreh((1.3,0,.14),(1,0,0),[(0,.14),(.05,.25),(1.9,.25),(1.95,.12)],W_,10,farbe=TIEF)]+block((-.2,0,.55),(1.3,.16,.18),W_,.03,farbe=TIEF)
def flammrohr(drache=0):
    """Lanze des Typ 74: Pistolengriff, Ventile, gelochter Hitzeschutz, Zuendflamme"""
    S=lauf(-1.6,6.6,.17,z=-.18,farbe=(126,130,126))+[dreh((3.0,0,-.18),(1,0,0),[(0,.2),(.05,.36),(3.0,.36),(3.05,.2)],'siebloch',12)]+[dreh((6.0,0,-.18),(1,0,0),[(0,.2),(.1,.30),(.9,.48),(1.4,.42),(1.35,.30)],W_,12,farbe=(70,58,50))]+griff(-.2,-.25,1.05)+block((0,0,-.05),(1.9,.44,.60),'lack',.10,farbe=(150,34,26))
    S+=lauf(-1.0,6.3,.07,y=0,z=.24,farbe=MESSING)+[scheibe((7.38,0,-.18),(1,0,0),.30,'glut',10),dreh((1.3,.0,.05),(0,0,1),[(0,.10),(.35,.10),(.36,.32),(.46,.32),(.47,.05)],'lack',10,farbe=(214,40,28))]+block((4.3,0,-.75),(.35,.26,.75),W_,.06)
    if drache:            # goldener Drachenkopf um die Muendung
        g=dict(farbe=(230,176,60)); S+=[kugel((5.9,0,-.05),(.95,.62,.62),'schuppen',12,5,farbe=(190,34,22))]+profil([(5.5,.35),(6.6,.45),(8.0,.42),(8.1,.18),(6.6,.05)],.80,'lack',**g)+profil([(5.6,-.45),(6.6,-.42),(7.7,-.62),(7.6,-.82),(6.2,-.80)],.66,'lack',**g)
        for v in(1,-1): S+=[seil([(5.9,v*.35,.45),(5.2,v*.55,.95),(4.5,v*.62,1.10)],.11,'lack',5,**g),kugel((6.6,v*.38,.50),.15,'leuchtglas',8,4,farbe=(255,210,90))]+[seil([(7.75,v*.36,.20),(8.05,v*.62,-.15),(7.9,v*.80,-.65)],.05,'lack',4,**g)]
        for x in(7.0,7.35,7.7): S+=[s for v in(1,-1) for s in profil([(x-.10,.15),(x+.10,.15),(x,-.16)],.07,'lack',cy=v*.30,farbe=(244,238,216))]
    return S
def qlz87():
    """automatischer Granatwerfer mit grosser Trommel"""
    S=block((.4,0,.05),(3.4,.80,.86),W_,.12,farbe=(92,98,76))+lauf(2.1,7.0,.26,z=.08)+[dreh((5.7,0,.08),(1,0,0),[(0,.26),(.05,.44),(1.3,.44),(1.35,.30)],W_,12,rillen=1),scheibe((7.06,0,.08),(1,0,0),.24,'schwarz',10)]+griff(-.6,-.3,.95)
    S+=[dreh((1.1,-.62,-1.10),(0,1,0),[(0,.05),(.01,.95),(.10,1.02),(1.14,1.02),(1.23,.95),(1.24,.05)],'lack',18,farbe=(108,112,72),ring=((.42,.58,(222,178,50)),)),scheibe((1.1,.63,-1.10),(0,1,0),.55,'zeichen',15,grund=(108,112,72)),scheibe((1.1,-.63,-1.10),(0,-1,0),.55,'zeichen',15,grund=(108,112,72))]
    S+=lauf(-2.7,-1.3,.15,z=.12)+block((-2.7,0,-.10),(.30,.52,1.25),'lack',.08,farbe=(46,46,44))+[dreh((.2,0,.80),(1,0,0),[(0,.24),(.05,.29),(1.2,.29),(1.6,.38),(1.62,.30)],W_,10,farbe=TIEF)]
    for v in(1,-1): S+=lauf(3.2,6.0,.07,y=v*.32,z=-.34)
    return S+block((3.1,0,-.45),(.34,.24,.70),W_,.05)
def strahlgewehr():
    """langes Strahlengewehr: Uranspulen, Kuehlringe, Schuessel an der Muendung"""
    S=profil([(-2.8,.40),(-2.8,-.90),(-2.2,-.90),(-1.4,-.42),(2.0,-.46),(2.6,.0),(2.4,.44)],.62,'lack',farbe=(226,228,218))+griff(-.1,-.42,1.05)+[dreh((2.3,0,-.02),(1,0,0),[(0,.30),(.05,.34),(4.4,.34)],'leuchtglas',12)]
    for x in np.linspace(2.5,6.5,6): S+=[dreh((x,0,-.02),(1,0,0),[(0,.34),(0,.52),(.26,.52),(.26,.34)],'lack',12,farbe=(74,80,84))]
    S+=[dreh((6.7,0,-.02),(1,0,0),[(0,.22),(.2,.22),(.55,.62),(.75,.74),(.70,.60),(.35,.12)],'lack',14,farbe=(232,190,40)),kugel((7.35,0,-.02),.20,'leuchtglas',10,5)]+[dreh((-.9,0,.62),(1,0,0),[(0,.05),(.01,.26),(.2,.30),(1.5,.30),(1.7,.26),(1.71,.05)],'urantank',12)]
    for v in(1,-1): S+=block((.4,v*.33,-.05),(2.2,.06,.34),'warn',.02)
    return S+[seil([(.8,0,.60),(1.7,.1,.75),(2.5,0,.40)],.09,'lack',5,farbe=(28,30,32))]+block((4.4,0,-.72),(.40,.30,.60),W_,.06)
def doppelgatling():
    """zwei Gatlings uebereinander, Raketenkasten an der Seite, Tigermaul vorn"""
    S=gatling(5,.33,4.6,2.8,0,.22,.10)+gatling(5,.33,4.6,2.8,0,-.72,.10)+block((.5,0,-.25),(2.9,.96,1.55),'tiger',.18)+griff(-.35,-.7,.85)+block((1.0,.95,-.10),(2.6,.72,1.0),'lack',.10,farbe=(150,28,22),ring=((.86,.96,GOLD),))
    for y in(.78,1.12):
        for z in(.14,-.34): S+=[scheibe((2.33,y,z),(1,0,0),.17,'schwarz',8),dreh((2.2,y,z),(1,0,0),[(0,.12),(.25,.11),(.5,.02)],'gefechtskopf',8)]
    S+=block((1.1,0,.86),(1.8,.22,.22),'lack',.05,farbe=GOLD)+lauf(-1.9,-.9,.16,z=-.1)+block((-1.9,0,-.25),(.28,.5,1.1),'lack',.08,farbe=(40,36,36)); return S+[dreh((2.6,0,-.25),(1,0,0),[(0,.75),(.05,.86),(.22,.86),(.26,.70)],'lack',14,farbe=GOLD)]
def armkanone():
    """Maschinenkanone des Exoskeletts: Vierkantgehaeuse, langes Rohr, Trommelzufuhr"""
    S=block((.6,0,.05),(4.0,1.30,1.30),'grau',.16,niet=1)+block((2.9,0,.05),(.7,1.05,1.05),'lack',.14,farbe=(236,120,26))+[dreh((3.2,0,.10),(1,0,0),[(0,.44),(.1,.46),(1.5,.40),(1.55,.27),(3.4,.24),(3.45,.42),(4.2,.42),(4.25,.30)],W_,14,farbe=(108,116,124)),scheibe((7.46,0,.10),(1,0,0),.24,'schwarz',10)]
    S+=[dreh((.5,-1.35,.0),(0,1,0),[(0,.05),(.01,.80),(.9,.80),(.91,.05)],'lack',16,farbe=(120,130,138),ring=((.4,.6,(236,120,26)),))]+block((1.0,0,.80),(2.0,.30,.24),W_,.05)+[marke((1.0,.67,.10),(0,1,0),.46,(196,202,204))]
    for v in(1,-1): S+=lauf(2.8,4.9,.11,y=v*.42,z=.42,farbe=STAHL)
    return S+griff(-.55,-.45,.55)
# --- auf der Schulter (Rohrachse y=.3, z=0; Haende bei x 2.5 und 5.6)
def pf98(farbe=(96,118,62),kopf=(196,40,26),dick=.50,ring=GOLD):
    """Panzerfaust PF-98: glattes Rohr, Trichter hinten, Zielfernrohr, zwei Griffe"""
    y=.3; S=[dreh((-3.0,y,0),(1,0,0),[(0,dick*1.42),(.05,dick*1.45),(.7,dick*1.08),(.72,dick),(4.0,dick),(4.02,dick*1.14),(4.6,dick*1.14),(4.62,dick),(9.6,dick),(9.62,dick*1.16),(10.6,dick*1.16)],'lack',14,farbe=farbe,ring=((.905,.925,ring),)),scheibe((-3.0,y,0),(-1,0,0),dick*1.40,'schwarz',14),scheibe((7.58,y,0),(1,0,0),dick*1.1,'schwarz',14)]
    S+=griff(2.7,-.45,.90)+profil([(5.5,-.4),(6.0,-.4),(5.95,-1.15),(5.55,-1.15)],.30,W_,cy=.5)+block((3.3,-.45,.35),(1.7,.42,.50),W_,.08,farbe=TIEF)+[dreh((2.6,-.45,.72),(1,0,0),[(0,.22),(1.3,.22),(1.35,.30),(1.6,.30)],W_,10,farbe=TIEF),scheibe((4.21,-.45,.72),(1,0,0),.26,'leuchtglas',10,farbe=(120,180,210))]+block((-.6,y,-.62),(1.9,.55,.35),'leder',.12); return S
def spitze(farbe=(196,40,26),r=.62,l=2.5):
    """Gefechtskopf am eigenen Knochen: verschwindet nach dem Schuss"""
    y=.3; return [dreh((-.6,y,0),(1,0,0),[(0,.30),(.5,.34),(.8,r),(1.15,r),(l-.55,r*.42),(l,.06)],'lack',14,farbe=farbe,ring=((.42,.50,GOLD),))]
def hj12():
    """HJ-12: kantiger Startbehaelter mit dicken Enden und Suchkopf-Geraet"""
    y=.3; S=block((2.4,y,0),(8.2,1.15,1.15),'lack',.24,farbe=(138,148,156),ring=((.30,.33,(236,120,26)),(.66,.69,(236,120,26))))
    for x in(-2.0,6.9): S+=block((x,y,0),(1.4,1.62,1.62),'lack',.26,farbe=(66,72,78))
    S+=[scheibe((7.62,y,0),(1,0,0),.62,'leuchtglas',12,farbe=(70,96,110)),scheibe((-2.72,y,0),(-1,0,0),.62,'schwarz',12)]+block((3.4,-.62,.30),(2.2,.80,1.10),W_,.12,farbe=TIEF)+[scheibe((4.52,-.62,.45),(1,0,0),.30,'leuchtglas',10,farbe=(120,190,220))]+block((2.1,-.62,.42),(.5,.5,.5),'leder',.12,farbe=(40,40,42)); return S+griff(2.7,-.6,.80)+profil([(5.4,-.55),(5.9,-.55),(5.85,-1.2),(5.45,-1.2)],.30,W_,cy=.5)
def doppelrohr():
    y=.3; S=[]
    for z in(-.36,.42): S+=[dreh((-2.6,y,z),(1,0,0),[(0,.48),(.06,.50),(.5,.38),(9.0,.38),(9.05,.46),(9.9,.46)],'lack',12,farbe=(168,140,84),ring=((.60,.64,ROT),)),scheibe((-2.6,y,z),(-1,0,0),.47,'schwarz',12),scheibe((7.28,y,z),(1,0,0),.42,'schwarz',12)]
    for x in(-.6,3.0,6.0): S+=block((x,y,.03),(.36,.95,1.75),'lack',.10,farbe=(120,84,46))
    return S+griff(2.7,-.6,.80)+profil([(5.5,-.6),(6.0,-.6),(5.95,-1.2),(5.55,-1.2)],.30,W_,cy=.5)+block((3.4,-.5,.45),(1.2,.36,.6),W_,.08,farbe=TIEF)
def rueckstossfrei():
    """schweres rueckstossfreies Geschuetz: geripptes Rohr, Muendungsbremse, Verschluss, Schutzblech"""
    y=.3; S=[dreh((-3.2,y,0),(1,0,0),[(0,.95),(.05,1.0),(1.0,.55),(1.05,.80),(2.4,.80),(2.45,.56)],'lack',16,farbe=(118,128,136)),dreh((-.8,y,0),(1,0,0),[(0,.56),(6.6,.50)],W_,14,farbe=(128,136,142),rillen=1),dreh((5.7,y,0),(1,0,0),[(0,.52),(.05,.86),(.7,.86),(.72,.60),(.95,.60),(.97,.86),(1.6,.86),(1.62,.60),(2.0,.60),(2.02,.82),(2.4,.82),(2.42,.55)],'lack',14,farbe=(236,120,26)),scheibe((8.10,y,0),(1,0,0),.50,'schwarz',12),scheibe((-3.2,y,0),(-1,0,0),.92,'schwarz',14)]
    return S+griff(2.7,-.5,.85)+profil([(5.3,-.5),(5.8,-.5),(5.75,-1.15),(5.35,-1.15)],.30,W_,cy=.5)+profil([(4.0,-.85),(4.12,-.85),(4.12,1.35),(4.0,1.35)],2.3,'lack',cy=y,farbe=(150,158,164))+[dreh((2.4,-.6,.55),(1,0,0),[(0,.25),(1.2,.25),(1.25,.34),(1.5,.34)],W_,10,farbe=TIEF)]+block((-.2,y,-.80),(1.6,.7,.35),'leder',.12)
def uranmoerser():
    """kurzes dickes Rohr, leuchtende Ladekammer, Warnringe"""
    y=.3; S=[dreh((-2.0,y,0),(1,0,0),[(0,.4),(.05,.80),(1.2,.86),(1.25,.62)],'lack',16,farbe=(74,80,84)),dreh((-.8,y,0),(1,0,0),[(0,.66),(2.4,.66)],'leuchtglas',16),dreh((1.55,y,0),(1,0,0),[(0,.70),(.05,.92),(.6,.92),(.65,.78),(4.6,.92),(4.65,1.08),(5.6,1.12),(5.62,.85)],'lack',18,farbe=(226,228,218),ring=((.12,.17,(26,26,26)),(.17,.22,(244,196,30)),(.86,.93,(244,196,30)))),scheibe((7.12,y,0),(1,0,0),.90,'schwarz',16),scheibe((-2.0,y,0),(-1,0,0),.75,'strahlen',18)]
    for a in(0,90,180,270): q=math.radians(a+45); S+=lauf(-.9,1.8,.10,y=y+.80*math.cos(q),z=.80*math.sin(q),farbe=(60,66,70))
    return S+griff(2.7,-.75,.70)+profil([(5.4,-.85),(5.9,-.85),(5.85,-1.4),(5.45,-1.4)],.30,W_,cy=.5)
def sonnenwerfer():
    """Kleinst-Atomwerfer: Schiene, dicke Bombe vorn, Reaktorkammer, goldene Strahlen"""
    S=block((-.3,0,-.15),(3.0,.86,.96),'lack',.16,farbe=(230,232,222))+griff(-.35,-.6,.85)+[dreh((-1.5,0,.60),(1,0,0),[(0,.05),(.01,.32),(.2,.36),(1.9,.36),(2.1,.32),(2.11,.05)],'urantank',12)]+lauf(1.0,4.8,.16,y=.42,z=-.30,farbe=STAHL)+lauf(1.0,4.8,.16,y=-.42,z=-.30,farbe=STAHL)+lauf(.8,4.6,.22,z=-.1)
    S+=[dreh((3.9,0,.05),(1,0,0),[(0,.2),(.05,.80),(.35,.95),(.40,.62)],'lack',16,farbe=(232,180,48)),dreh((4.4,0,.05),(1,0,0),[(0,.35),(.5,.42),(.9,.95),(1.7,1.12),(2.5,.98),(3.1,.52),(3.35,.05)],'lack',18,farbe=(236,238,228),ring=((.40,.46,(26,26,26)),(.46,.54,(244,196,30)),(.88,1.,(214,34,24)))),scheibe((6.1,1.13,.05),(0,1,0),.62,'strahlen',18),scheibe((6.1,-1.13,.05),(0,-1,0),.62,'strahlen',18)]
    for a in range(0,360,90): q=math.radians(a+45); d=c((0,math.cos(q),math.sin(q))); n=np.cross(d,(1,0,0)); S+=[viereck(c((4.4,0,.05))+d*.4,c((5.2,0,.05))+d*.5,c((4.7,0,.05))+d*1.35,c((4.1,0,.05))+d*1.35,'lack',tuple(n*v),farbe=(244,196,30)) for v in(1,-1)]
    return S+block((2.8,0,-.75),(.40,.30,.75),W_,.06)
# --- Ausruestung am Koerper
def koffer(f,farbe,licht=(90,220,150),b=5.6,t=3.2):
    """Rechnerkoffer; Hauptteil und Deckel haengen an ihren Knochen"""
    K,D=('BONE_CASE_MAIN','BONE_CASE_LID') if f.skl=='NIHCKR_SKL' else ('BONE_CASE','BONE_CASELID'); M=f.M[f.nm.index(K)][:3,3]; L=f.M[f.nm.index(D)][:3,3]; z=L[2]
    f.an(block((M[0],M[1],(M[2]-.62+z)/2-.05),(b,t,z-M[2]+.52),'lack',.10,farbe=farbe)+[viereck((M[0]-b*.44,M[1]-t*.40,z+.02),(M[0]+b*.44,M[1]-t*.40,z+.02),(M[0]+b*.44,M[1]+t*.40,z+.02),(M[0]-b*.44,M[1]+t*.40,z+.02),'tasten',(0,0,1),dichte=1.4)],K)
    f.an(block((M[0],L[1]+t*.5,z+.12),(b,t,.18),'lack',.05,farbe=farbe)+[viereck((M[0]-b*.42,L[1]+.25,z+.02),(M[0]+b*.42,L[1]+.25,z+.02),(M[0]+b*.42,L[1]+t-.25,z+.02),(M[0]-b*.42,L[1]+t-.25,z+.02),'schirm',(0,0,-1),dichte=1.4,farbe=licht),marke((M[0],L[1]+t*.5,z+.23),(0,0,1),.75,farbe)],D)
def tasten(st,H,B,D,pos,nor,maske,rng): g=max(4,int(D*.32)); yy,xx=np.mgrid[:H,:B]; I=np.ones((H,B,3))*c((44,48,50)); I[(yy%g>g*.22)&(xx%g>g*.22)]=(150,154,150); return I
def schirm(st,H,B,D,pos,nor,maske,rng):
    I=np.ones((H,B,3))*c((10,34,30)); f=_f(st); g=max(4,int(D*.30))
    for z in range(g,(H if H<B else B)-g,g):
        for q in range(g,int((B if H<B else H)*rng.uniform(.4,.95)),g):
            if rng.random()<.8: (I[z:z+g//2,q:q+g*2//3] if H<B else I[q:q+g*2//3,z:z+g//2])[:]=f*rng.uniform(.6,1.1)
    return I
def _f(st): return c(st.k.get('farbe',(90,220,150)),float)
def schildmitte(st,H,B,D,pos,nor,maske,rng):
    r,a=stil._polar(H,B); n1,n2=_grund(rng,H,B,D); I=np.ones((H,B,3))*c((204,28,20))*(.84+.26*n1); return np.where(stil._stern(r,a,.88)[...,None],c((252,208,70))*(.9+.15*n2),I)
stil.EXTRA.update(schildmitte=schildmitte,tasten=tasten,schirm=schirm); stil.LEUCHTET=(*stil.LEUCHTET,'schirm','leuchtglas')
def schuessel(f,kn,farbe,r=1.45,hoch_=0.):
    """zusammengeklappte Satellitenschuessel an ihrem Knochen; Achsen wie im Original (x zur Seite, z hoch)"""
    M=f.M[f.nm.index(kn)]; S=[dreh((.05,0,hoch_),(1,0,0),[(0,.05),(.12,r*.45),(.45,r*.85),(.62,r),(.55,r*.9),(.18,.10)],'lack',16,farbe=farbe,ring=((.55,.62,ROT),)),scheibe((.18,0,hoch_),(1,0,0),r*.72,'gitter',14)]+rohr((.2,0,hoch_),(1.0,0,hoch_),.07,W_,6)+[kugel((1.05,0,hoch_),.16,'leuchtglas',8,4,farbe=(255,90,60))]
    if hoch_: S+=rohr((0,0,-.1),(0,0,hoch_),.10,W_,6)
    bewege(S,M[:3,3],R=M[:3,:3]); f.an(S,kn)
def flaschen(f,stoff,r=.52,h=2.9,y=(-.58,.58),z=None,farbe=None,ring=(),kappe=MESSING):
    """zwei Druckflaschen auf Tragegestell"""
    m=f.ruecken()-(r+.12,0,0); z=f.hz+1.0 if z is None else z; f.an(block((m[0]+r*.6,0,z+h*.5),(.16,1.9,h*.92),'lack',.05,farbe=(60,62,58)),'BRUST')
    for q in y: f.an([dreh((m[0],q,z),(0,0,1),[(0,.05),(.02,r*.72),(.25,r),(h-.35,r),(h-.05,r*.60),(h,.05)],stoff,14,**({'farbe':farbe} if farbe else {}),ring=ring),dreh((m[0],q,z+h),(0,0,1),[(-.05,.14),(.22,.14),(.23,.22),(.36,.22),(.37,.03)],'lack',8,farbe=kappe)]+[dreh((m[0],q,z+h*t),(0,0,1),[(0,r*1.05),(.16,r*1.05)],'gurt',14) for t in(.24,.70)],'BRUST')
    f.an(seil([(m[0],y[0],z+h+.25),(m[0],0,z+h+.42),(m[0],y[1],z+h+.25)],.08,'lack',5,farbe=kappe),'BRUST'); return m,z
def drachenkamm(f,farbe=(232,180,56)):
    """goldener Drache vorn auf dem Helm, Hoerner nach hinten"""
    g=dict(farbe=farbe); k=f.kp; S=[]
    for v in(1,-1): S+=[seil([k(.55,v*.42,2.05),k(.25,v*.80,2.55),k(-.35,v*1.05,2.95),k(-1.0,v*1.02,3.05)],.13,'lack',5,**g),seil([k(.2,v*.70,2.2),k(-.1,v*1.1,2.35),k(-.5,v*1.3,2.65)],.09,'lack',5,**g)]
    for i,x in enumerate((.35,-.10,-.55,-.95)): p=k(x,0,2.42-.12*i*i*.6); S+=[s for s in profil([(p[0]+.25,p[2]-.1),(p[0]-.30,p[2]+.55),(p[0]-.25,p[2]-.15)],.16,'lack',**g)]
    f.an(S,'KOPF')
# --- Koepfe
def qgf03(f,stoff='lack',tarn=1,deckel=1,brille=0,farbe='helm',stern=1,**k):
    """Helm QGF-03: tief ueber Ohren und Nacken, kurzer Schirm vorn, Kinnriemen"""
    f.ringe([(.62,-.30,.42,.86,.98),(.80,-.16,.72,1.06,1.03),(1.18,-.08,.94,1.08,1.03),(1.48,-.07,1.08,1.06,1.01),(1.58,-.06,1.00,1.05,.99),(1.95,-.08,.90,.94,.88),(2.28,-.10,.66,.70,.64),(2.46,-.10,.34,.36,.33),(2.50,-.10,.03,.03,.03)],stoff,tarn=tarn,farbe=farbe,p=2.15,**k)
    f.an([seil([f.kp(-.02,v*.80,1.0),f.kp(.20,v*.66,.45),f.kp(.45,v*.22,.0)],.055,'gurt',5) for v in(1,-1)],'KOPF')
    if stern: f.an(marke(f.kp(.93,0,1.88),(1,0,.38),.30*f.g,farbe),'KOPF')
    if brille:
        f.ringe([(1.50,-.06,1.10,1.10,1.05),(1.74,-.07,1.04,1.06,1.01)],'gurt',farbe=(44,44,42)); f.an(block(f.kp(.98,0,1.68),(.30,1.30,.44),'visier',.10,farbe=brille if isinstance(brille,tuple) else (60,70,70)),'KOPF')
def schirmmuetze(f,farbe=(96,122,60),band=ROT):
    """Schirmmuetze: hoher Teller, rotes Band, Goldkordel, grosser Stern"""
    f.ringe([(1.50,-.04,.90,.98,.90),(1.82,-.04,.92,1.0,.92)],'lack',farbe=band); f.ringe([(1.80,-.04,.94,1.02,.94),(1.88,-.04,.95,1.03,.95)],'lack',farbe=GOLD); f.ringe([(1.86,-.04,.94,1.0,.94),(2.10,.02,1.24,1.22,1.24),(2.24,.02,1.30,1.28,1.30),(2.40,-.02,1.10,1.12,1.12),(2.44,-.02,.05,.05,.05)],'uni',farbe=farbe,naht=())
    a=np.radians(np.linspace(-58,58,9)); S=[Stueck([[f.kp(.86*math.cos(q)-.02,.90*math.sin(q),1.56) for q in a],[f.kp(1.38*math.cos(q)-.05,1.02*math.sin(q),1.34) for q in a]],'lack',('dir',.3,0,v),farbe=(24,24,26)) for v in(1,-1)]; f.an(S+[marke(f.kp(1.16,0,2.02),(1,0,-.35),.36*f.g,farbe)],'KOPF')
def feldmuetze(f,farbe=(104,132,66)):
    """gruene Muetze mit weichem Schirm und Stern"""
    f.ringe([(1.42,-.04,.90,.98,.90),(1.86,-.04,.93,1.0,.94),(2.22,-.05,.92,.98,.92),(2.40,-.06,.70,.76,.72),(2.42,-.06,.04,.04,.04)],'uni',farbe=farbe,naht=()); a=np.radians(np.linspace(-55,55,9)); f.an([Stueck([[f.kp(.86*math.cos(q),.90*math.sin(q),1.50) for q in a],[f.kp(1.42*math.cos(q),.98*math.sin(q),1.36) for q in a]],'uni',('dir',.3,0,v),farbe=farbe,naht=()) for v in(1,-1)]+[marke(f.kp(.95,0,1.88),(1,0,0),.36*f.g,farbe)],'KOPF')
def wintermuetze(f,farbe=(108,132,72),pelz=(122,88,58)):
    """Wintermuetze mit hochgeklappten Fellklappen, Stern auf der Stirn"""
    f.ringe([(1.40,-.06,.94,1.02,.98),(1.80,-.06,1.0,1.06,1.03),(2.30,-.08,.94,1.0,.96),(2.52,-.08,.60,.66,.62),(2.54,-.08,.04,.04,.04)],'uni',farbe=farbe,naht=()); f.ringe([(1.38,-.06,1.0,1.10,1.06),(1.48,-.06,1.14,1.20,1.18),(1.98,-.06,1.14,1.20,1.18),(2.08,-.06,1.0,1.08,1.05)],'fell',farbe=pelz)
    f.an([kugel(f.kp(-.12,v*.94,1.05),(.42,.20,.62),'fell',10,5,farbe=pelz) for v in(1,-1)]+[marke(f.kp(1.10,0,1.73),(1,0,0),.36*f.g,farbe)],'KOPF')
def anzugkopf(f,farbe='rock',glas=(40,60,72),filter_=1):
    """Haube des Schutzanzugs mit grosser Scheibe und zwei Filtern"""
    f.ringe([(-.45,-.1,1.05,1.10,1.20),(-.05,-.1,.98,1.06,1.06),(.5,-.08,1.02,1.12,1.02),(1.2,-.08,1.06,1.18,1.06),(1.9,-.10,.92,1.06,.94),(2.35,-.12,.60,.70,.62),(2.52,-.12,.04,.04,.04)],'gummi',farbe=farbe,streif=((.0,.10,'warn'),)); g=f.g; a=np.radians(np.linspace(-62,62,9)); f.an(Stueck([[f.kp(1.12*math.cos(q)*r-.06,1.12*math.sin(q)*r,z) for q in a] for z,r in((.62,.98),(.80,1.03),(1.45,1.03),(1.72,.94))],'visier',f.kp(0,0,1.1),farbe=glas,dichte=1.4),'KOPF')
    R=[[f.kp(1.16*math.cos(q)*r-.06,1.16*math.sin(q)*r,z) for q in a] for z,r in((.50,.97),(.64,1.01))]; f.an(Stueck(R,'lack',f.kp(0,0,1),farbe=(40,42,44)),'KOPF')
    if filter_: f.an([dreh(f.kp(.74,v*.46,.34),(.75,v*.62,-.35),[(0,.20),(.1,.32),(.5,.32),(.52,.24),(.60,.05)],'lack',10,farbe=(52,56,60),ring=((.45,.62,(244,196,30)),)) for v in(1,-1)],'KOPF')
def pferdeschwanz(f,lang=3.0,band=ROT):
    f.ringe([(1.05,-.20,.40,.86,.86),(1.45,-.10,.66,.96,.88),(1.72,-.08,.84,.97,.84),(2.05,-.10,.70,.86,.72),(2.36,-.12,.36,.50,.42),(2.42,-.12,.03,.03,.03)],'haar',n=16); p=f.kp(-.95,0,1.85); f.an([seil([p+(.15,0,.0),p+(-.35,0,.20),p+(-.75,0,-.35),p+(-.80,0,-lang*.6),p+(-.55,0,-lang)],.30,'haar',7),dreh(p+(-.05,0,.02),(-1,0,.3),[(0,.30),(.05,.38),(.3,.38),(.34,.28)],'lack',9,farbe=band)]+[Stueck([[p+(-.28,v*.12,.05),p+(-.28,v*.42,.10)],[p+(-.75,v*.55,-1.0),p+(-.75,v*.95,-.9)]],'fahne',('dir',s,0,.2),sterne=()) for v in(1,-1) for s in(1,-1)],'KOPF')

def panzerhaube(f,farbe=(52,54,58)):
    """gepolsterte Haube der Panzerbesatzung: drei Wuelste laengs, Hoermuscheln, Brille auf der Stirn"""
    f.ringe([(.55,-.36,.40,.74,.84),(1.0,-.20,.60,.92,.92),(1.40,-.08,.92,1.0,.92),(1.75,-.08,.88,.98,.90),(2.12,-.10,.70,.82,.74),(2.40,-.12,.36,.44,.38),(2.45,-.12,.03,.03,.03)],'leder',farbe=farbe)
    for y,h in((0,0),(.36,.07),(-.36,.07)): f.an(seil([f.kp(.86,y,1.62-h),f.kp(.55,y,2.22-h),f.kp(-.10,y,2.52-h),f.kp(-.75,y,2.24-h),f.kp(-1.02,y,1.55)],.17,'leder',7,farbe=farbe),'KOPF')
    f.an([dreh(f.kp(-.10,v*.80,1.0),(0,v,0),[(0,.46),(.10,.50),(.32,.44),(.36,.05)],'leder',12,farbe=tuple(q*.7 for q in farbe)) for v in(1,-1)]+[dreh(f.kp(.80,v*.36,1.74),(1,v*.25,.35),[(0,.30),(.22,.32),(.24,.24)],'lack',10,farbe=(150,110,60)) for v in(1,-1)]+[scheibe(f.kp(1.0,v*.40,1.82),(1,v*.25,.35),.25,'visier',10,farbe=(90,120,120)) for v in(1,-1)]+[marke(f.kp(.98,0,2.12),(1,0,.7),.22,farbe),seil([f.kp(-.05,.95,.8),f.kp(.45,.90,.42),f.kp(.86,.40,.30)],.05,W_,5)],'KOPF')
def buschhut(f):
    """breitkrempiger Tarnhut"""
    f.ringe([(1.42,-.05,.92,1.0,.92),(1.95,-.05,.88,.96,.90),(2.35,-.06,.74,.80,.76),(2.42,-.06,.04,.04,.04)],'uni',naht=()); a=np.linspace(0,2*math.pi,19); G=[[f.kp(r*math.cos(q)-.05,r*.96*math.sin(q),z+.10*math.cos(2*q)*(r-.9)) for q in a] for r,z in((.90,1.50),(1.35,1.44),(1.75,1.28))]; f.an([Stueck(G,'uni',('dir',0,0,v),zu=True,naht=()) for v in(1,-1)]+[marke(f.kp(.95,0,1.86),(1,0,0),.32*f.g,'rock')],'KOPF'); f.ringe([(1.48,-.05,.94,1.02,.94),(1.66,-.05,.94,1.02,.94)],'gurt')
def stirnband(f,farbe=ROT,kurz=1):
    """kurzes Haar, rotes Stirnband mit wehenden Enden"""
    f.ringe([(1.25,-.14,.66,.96,.86),(1.70,-.08,.82,.98,.84),(2.12,-.10,.66,.82,.70),(2.40,-.10,.34,.44,.36),(2.44,-.10,.03,.03,.03)],'haar'); f.ringe([(1.42,-.05,.86,.98,.86),(1.70,-.05,.86,.99,.86)],'lack',farbe=farbe); p=f.kp(-1.0,0,1.55); f.an([marke(f.kp(.84,0,1.56),(1,0,.05),.26,farbe)]+[Stueck([[p,p+(0,.05*v,.26)],[p+(-.9,.45*v,-.15),p+(-.85,.55*v,.18)],[p+(-1.8,.35*v,-.75),p+(-1.7,.50*v,-.42)]],'fahne',('dir',0,s,.1),sterne=()) for v in(1,-1) for s in(1,-1)],'KOPF')
def kapuze(f,farbe,schirm=1):
    """Kapuzenpulli, Kapuze oben"""
    f.ringe([(-.30,-.25,.95,1.10,1.15),(.10,-.25,.60,1.10,1.02),(.70,-.22,.62,1.16,1.0),(1.3,-.16,.84,1.18,1.0),(1.75,-.12,1.02,1.10,.98),(2.15,-.14,.86,.94,.82),(2.48,-.16,.46,.54,.44),(2.54,-.16,.03,.03,.03)],'uni',farbe=farbe,naht=(.5,)); a=np.radians(np.linspace(-50,50,7)); schirm and f.an([Stueck([[f.kp(.88*math.cos(q),.86*math.sin(q),1.66) for q in a],[f.kp(1.46*math.cos(q),.94*math.sin(q),1.50) for q in a]],'lack',('dir',.3,0,v),farbe=ROT) for v in(1,-1)],'KOPF')
def dutt(f,nadeln=GOLD,knoten=((-.55,0,2.40,.52),)):
    f.ringe([(1.05,-.22,.40,.86,.84),(1.45,-.10,.68,.98,.88),(1.72,-.08,.84,.98,.85),(2.08,-.10,.70,.86,.72),(2.38,-.12,.36,.50,.42),(2.43,-.12,.03,.03,.03)],'haar')
    for x,y,z,r in knoten: p=f.kp(x,y,z); f.an([kugel(p,r,'haar',10,6),dreh(p-(0,0,r*.75),(0,0,1),[(0,r*.72),(.14,r*.80),(.2,r*.6)],'lack',10,farbe=nadeln)]+[x_ for v in(1,-1) for x_ in rohr(p+(v*.15,-1.15,-.35*v),p+(-v*.15,1.15,.35*v),.055,'lack',5,farbe=nadeln)]+[kugel(p+(-.15,1.18,.36),.13,'lack',6,4,farbe=ROT)],'KOPF')
def motorradhelm(f,farbe,streif=(236,120,26)):
    f.ringe([(-.10,-.02,.92,.90,.86),(.35,.0,1.12,1.10,1.0),(1.0,-.04,1.12,1.18,1.05),(1.6,-.06,1.10,1.16,1.03),(2.12,-.08,.86,.94,.82),(2.45,-.10,.44,.50,.42),(2.52,-.10,.03,.03,.03)],'lack',farbe=farbe); a=np.radians(np.linspace(-68,68,9)); f.an([Stueck([[f.kp(1.18*math.cos(q)*r-.04,1.10*math.sin(q)*r,z) for q in a] for z,r in((.70,.99),(.90,1.03),(1.45,1.02),(1.62,.98))],'visier',f.kp(0,0,1.1),farbe=(24,30,38),dichte=1.4)]+[seil([f.kp(1.02,y,1.80),f.kp(.55,y,2.36),f.kp(-.2,y,2.56),f.kp(-.9,y,2.12)],.07,'lack',5,farbe=streif) for y in(-.18,.18)]+[scheibe(f.kp(-.05,v*1.06,1.05),(0,v,0),.36,'zeichen',14,grund=farbe) for v in(1,-1)],'KOPF')
def glaskuppel(f):
    """runder Helm wie bei Raumanzuegen: Halsring, weisse Schale hinten, grosse Scheibe vorn"""
    f.ringe([(-.40,-.05,1.35,1.35,1.42),(-.05,-.05,1.40,1.40,1.46),(.0,-.05,1.20,1.20,1.24)],'lack',farbe=(244,196,30)); m=f.kp(-.02,0,1.12); f.an([kugel(m,(1.42,1.42,1.42),'lack',18,9,-62,90,farbe=(228,230,222))],'KOPF'); a=np.radians(np.linspace(-66,66,11)); h=np.radians(np.linspace(-44,50,7)); f.an(Stueck([[m+c((math.cos(q)*math.cos(t),math.sin(q)*math.cos(t),math.sin(t)))*(1.52-.06*(abs(q)>1.1 or t in(h[0],h[-1]))) for q in a] for t in h],'visier',tuple(m),farbe=(50,130,170),dichte=1.3),'KOPF'); f.an([dreh(m+(-.1,v*1.30,.1),(0,v,0),[(0,.42),(.25,.42),(.27,.05)],'lack',12,farbe=(70,76,80)) for v in(1,-1)]+[scheibe(m+(-1.38,0,.3),(-1,0,.2),.55,'strahlen',18)],'KOPF')
def bleihelm(f,farbe):
    """kantiger Bleihelm mit Sehschlitz, ohne Hals"""
    f.an(block(f.kp(-.05,0,.95),(2.7,2.7,3.0),'lack',.42,farbe=farbe)+block(f.kp(1.34,0,1.25),(.16,1.9,.74),'lack',.10,farbe=(60,64,66))+block(f.kp(1.42,0,1.25),(.12,1.6,.46),'leuchtglas',.05,farbe=(255,190,70))+block(f.kp(-.05,0,2.50),(2.2,.36,.30),'warn',.08)+[x for v in(1,-1) for x in(dreh(f.kp(1.25,v*.55,.05),(1,v*.3,-.3),[(0,.34),(.55,.38),(.6,.05)],'lack',12,farbe=(60,64,66),ring=((.5,.7,(244,196,30)),)),)],'KOPF')
def gasmaske(f,farbe=(52,56,58),glas=(200,180,90)):
    """Vollmaske mit zwei runden Glaesern und seitlichem Filter"""
    f.an([kugel(f.kp(.32,0,.86),(.66,.80,.92),'leder',14,6,farbe=farbe)]+[dreh(f.kp(.80,v*.36,1.14),(1,v*.35,0),[(0,.34),(.14,.36),(.16,.28)],'lack',12,farbe=(30,32,34)) for v in(1,-1)]+[scheibe(f.kp(.94,v*.41,1.14),(1,v*.35,0),.28,'leuchtglas',12,farbe=glas) for v in(1,-1)]+[dreh(f.kp(.70,-.35,.34),(.65,-.75,-.25),[(0,.26),(.1,.40),(.62,.40),(.66,.05)],'lack',12,farbe=(96,104,96),ring=((.35,.55,(244,196,30)),)),dreh(f.kp(.88,.05,.42),(1,0,-.3),[(0,.24),(.22,.26),(.25,.05)],'siebloch',10)],'KOPF')
def poncho(f,l=5.0,weit=1.5,stoff='uni',**k):
    """Regenumhang ueber Schultern und Ruecken, vorn geteilt"""
    z=f.sz+.55; a=np.radians(np.linspace(38,322,19)); G=[]
    for t in(0,.16,.40,.70,1.): r=.85+(weit+.9)*t**.62; G.append([(f.x+(r*.80)*math.cos(q)-.1,(r*1.04+.55*min(1,t*4))*math.sin(q),z-l*t+.16*math.sin(q*7)*t) for q in a])
    T=[Stueck(G,stoff,('dir',0,0,1) if 0 else (f.x,0,z-l*.6),naht=(.5,),**k),Stueck(G,stoff,('gegen',f.x,0,z-l*.6),farbe=(50,54,58),dichte=.4)]; f.an(T,'BRUST')

# ---------------------------------------------------------------- Figuren
GES=[dict(haut=(226,182,142)),dict(haut=(214,164,122)),dict(haut=(232,190,152)),dict(haut=(204,152,112))]
def M_(skl,i=0,**k): return Mensch(skl,**{**GES[i%4],**k})
def grund(f,tasche_=1,weste=1,armfarbe=1,knie=None,schaft=2.4,**k):
    """Felduniform Typ 07 mit Kragenspiegeln, Koppel, Weste"""
    f.rumpf(saum=(.02,)); f.schoss(l=.95,weit=.06); f.beine(knie=knie,schaft=schaft,**k); f.kragen(); f.spiegel()
    if weste: weste_(f)
    f.guertel()
    if armfarbe: f.armring(1); f.armring(-1,'spiegel',t=.40,l=.34)
def weste_(f,platte=0,stoff='tasche'):
    """Tragweste mit Magazintaschen vorn"""
    f._sp([(z,f.x,0,v+.13,h+.13,b+.10,'BRUST') for z,(x,v,h,b) in((q,f.mass(q)) for q in np.linspace(f.hz+1.35,f.sz-.55,4))],stoff,n=18); f.traeger(stoff='gurt',z0=f.sz-1.0,aus=.15)
    for a in(-46,-16,16,46): f.tasche(a,f.hz+1.75,(.34,.52,.98),stoff,'BRUST',.28)
    if platte: f.an(block(f.huelle(f.sz-.95,0,.20),(.26,1.5,1.1),'lack',.08),'BRUST')
def rotgardist(f_,flagge=0):
    """je General ein anderer Mann: C Schuetze der Volksbefreiungsarmee, P Panzerfahrer, I Milizionaer im Mantel, N Strahlentrupp"""
    f=M_('NICNSC_F_SKL' if flagge else 'NICNSC_SKL','CPIN'.index(f_),breit=dict(C=1.06,P=.96,I=1.16,N=1.02)[f_])
    if f_=='C':
        grund(f,knie='lack'); f.arme(); f.kopf(); qgf03(f,brille=(70,84,60)); f.tornister((1.5,2.2,2.7)); f.an(seil([f.ruecken(f.sz-.4,.4)+(0,.8,0),f.ruecken(f.sz-.4,.5)+(-.1,.8,2.4),f.ruecken(f.sz-.4,.7)+(-.5,.8,3.6)],.05,W_,5),'BRUST'); f.tasche(105); f.tasche(-105); G=qbz95()
    elif f_=='P':
        o=(64,72,86); f.rumpf('uni',farbe=o); f.beine('uni',farbe=o,weit=.95,schaft=2.8,biese=(236,120,26)); f.schoss('uni',l=.6,weit=.02,farbe=o); f.arme(stoff='uni',farbe=o,stulpe='leder',dick=.95); f.kragen('fell',.45,.22,farbe=(120,104,84)); f.spiegel(); f.guertel('leder',farbe=(92,58,34)); f.riemen(-52,48,f.hz+.9,f.sz+.1,'leder',.12,farbe=(92,58,34)); f.kopf(bart='stoppel'); panzerhaube(f); f.tasche(-88,f.hz-.35,(.5,.55,1.3),'leder',farbe=(92,58,34)); f.tasche(80,f.hz+.2,(.5,.8,.7),'lack',farbe=(150,158,164)); f.armring(1,t=.60,l=.6); f.armring(-1,'lack',t=.6,l=.3,farbe=(236,120,26))
        f.an([s for v in(1,-1) for s in block(f.huelle(f.sz-1.0,v*30,.12),(.16,.62,.6),'uni',.05,dreh_=v*24,farbe=o)],'BRUST'); G=qbz191(akzent=(236,120,26),granat=1)
    elif f_=='I':
        g=(150,128,78); f.rumpf('uni',aus=.20,farbe=g,falten=1.5,knopf=[f.hz+q for q in(1.0,1.7,2.4,3.1)],reihe=.45); f.schoss('uni',l=5.2,weit=.50,farbe=g,falten=1.4); f.beine('uni',farbe=(110,90,56),schaft=2.9); f.arme(stoff='uni',farbe=g,falten=1.6,dick=1.18,hand='haut'); f.kragen('fell',.75,.34,farbe=(120,84,52)); f.guertel('leder',r=.30,farbe=(84,52,30)); f.kopf(bart='kurz'); wintermuetze(f,(146,124,76)); f.armring(1,t=.55,l=.7,r=.92); f.armring(-1,'fahne',t=.55,l=.7,r=.92,sterne=((.25,.5,.5),))
        m=f.ruecken(aus=.2)-(.95,0,.2); f.an([dreh(m+(0,-1.15,0),(0,1,0),[(0,.05),(.01,1.30),(.12,1.42),(2.18,1.42),(2.29,1.30),(2.3,.05)],'lack',20,farbe=(124,104,60),ring=((.46,.54,ROT),))]+[scheibe(m+(0,v*1.17,0),(0,v,0),.85,'zeichen',18,grund=(124,104,60)) for v in(1,-1)]+[dreh(m+(0,y,0),(0,1,0),[(0,1.46),(.18,1.46)],'gurt',20) for y in(-.75,.55)],'BRUST'); f.schlauch([m+(.6,-1.2,-.9),m+(1.2,-1.9,-1.2)],(.2,-.6,-.4),.24,'lack',farbe=MESSING,ring=[(q,q+.04,(92,64,28)) for q in np.arange(0,1,.08)]); f.riemen(-65,60,f.hz+.9,f.sz+.1,'lack',.24,.30,farbe=MESSING,ring=[(q,q+.03,(92,64,28)) for q in np.arange(.04,.97,.07)]); G=minigun()
    else:
        f.rumpf('gummi',aus=.10); f.schoss('gummi',l=1.9,weit=.30,streif=((.80,.97,'warn'),)); f.beine('gummi',schaft=2.8,sfarbe=(244,196,30)); f.arme(stoff='gummi',streif=((.34,.44,'warn'),),stulpe='leder'); f.kopf(); f.ringe([(-.45,-.1,1.0,1.08,1.18),(-.05,-.14,.74,1.02,.98),(.6,-.24,.50,1.0,.98),(1.3,-.16,.72,1.08,1.0),(1.75,-.10,.90,1.04,.94),(2.2,-.12,.68,.80,.70),(2.48,-.12,.04,.04,.04)],'gummi'); gasmaske(f); f.guertel(farbe=(44,46,48)); f.armring(1,t=.62,l=.6)
        m=f.ruecken()-(.90,0,0); f.an([dreh(m+(0,0,-1.5),(0,0,1),[(0,.05),(.02,.70),(.3,.98),(3.5,.98),(4.1,.60),(4.15,.30),(4.6,.30),(4.62,.05)],'lack',16,farbe=(244,196,30),ring=((.45,.52,(26,26,26)),(.58,.65,(26,26,26)))),scheibe(m+(-1.0,0,.0),(-1,0,0),.60,'strahlen',18),seil([m+(0,0,3.0),m+(.1,-.8,2.5),m+(1.0,-1.1,1.2),f.kp(.7,-.75,.1)],.12,'leder',6,farbe=(44,46,48))],'BRUST'); f.tasche(100,g=(.6,.7,.8),stoff='lack',farbe=(244,196,30)); G=qbz95((206,210,202),(66,70,74),zeichen_=(244,196,30))
    f.waffe(G)
    if flagge: mast(f)
    return f
def mast(f):
    """Fahnenmast zum Besetzen: jedes Glied an seinem Knochen wie im Original"""
    P=lambda n:f.M[f.nm.index(n)]
    def lokal_(n,S): bewege(S,P(n)[:3,3],R=P(n)[:3,:3]); f.an(S,n)
    b=P('BOX01')[:3,3]; f.an(block(b+(0,0,.8),(3.2,3.0,1.4),'beton',.2),'BOX01')
    for n,(h,l) in zip(('BIGPOLE02','BIGPOLE03','BIGPOLE01'),((0,7.6),(0,6.2),(0,9.4))): p=P(n)[:3,3]; f.an(rohr(p,p+(0,0,l),.30,'lack',8,farbe=(206,210,206)),n)
    f.verweis+=[(f'NICNSC_F_SKN.{n}',n) for n in('FLAG01AN','FLAG01BN','FLAG01CN')]
def panzerjaeger(f_):
    """C Jaeger mit Buschhut und Koecher, P Mann im Regenumhang mit HJ-12, I Draufgaenger mit blossen Armen, N Anzug mit Kugeltank"""
    f=M_('NIMSST_SKL','PINC'.index(f_),breit=dict(C=1.02,P=1.08,I=1.24,N=1.06)[f_]); m=f.ruecken()-(.55,0,0)
    if f_=='C':
        grund(f,weste=0); f.traeger(); f.arme(aermel=.45,hand='haut'); f.kopf(); buschhut(f); f.an([dreh(m+(0,0,-1.6),(-.12,0,1),[(0,.05),(.02,.80),(.3,.88),(2.4,.92),(2.45,.80)],'tasche',14)],'BRUST')
        for x,y in((.2,0),(-.28,.42),(-.28,-.42)): f.an([dreh(m+(x-.1,y,.4),(-.12,0,1),[(0,.20),(1.3,.20),(1.35,.36),(1.8,.36),(2.7,.04)],'lack',10,farbe=(104,122,70),ring=((.62,.72,ROT),))],'BRUST')
        f.tasche(100); f.tasche(-100); f.tasche(140,g=(.5,.7,1.0)); f.waffe(pf98()); f.waffe(spitze(),'BONE_WARHEAD')
    elif f_=='P':
        f.rumpf(); f.beine(knie='lack',schaft=2.8); f.arme(); f.kragen(); f.guertel(); f.kopf(); poncho(f,5.6,1.35); qgf03(f,stern=1,brille=(236,130,40)); f.ringe([(-.75,-.15,1.15,1.35,1.45),(-.25,-.25,.95,1.35,1.25),(.10,-.40,.70,1.15,1.0)],'uni'); f.armring(1,t=.70,l=.5); f.an(marke(f.huelle(f.sz-1.0,0,.12),(1,0,0),.4,'rock'),'BRUST'); f.waffe(hj12())
    elif f_=='I':
        f.rumpf('uni',farbe=(196,66,44),bis=7); f.beine(weit=1.35,schaft=2.3,falten=1.6); f.guertel('fahne',r=.22,schnalle=None,sterne=()); f.kopf(bart='kurz',narbe=1); stirnband(f)
        for v in(1,-1): a,b,h,A,H,d,e1,e2=f.achse(v); L=lambda t,r,kn:(A+d*t,e1,e2,r,r,r,2.1,f.i[kn]); f.an([loft([L(-.5,.66,a),L(-.1,.86,a),L(.5,.88,a),L(1.2,.74,a),L(2.3,.60,a),L(2.65,.62,a),(H-d*.14,e1,e2,.42,.42,.42,2.1,f.i[h])],'haut',12,farbe=f.hautf)],a)
        P=len(f.S); f.arme(hand='haut',aermel=1.); f.S=f.S[:P]+[q for q in f.S[P:] if q.stil=='haut']            # nur die Haende, Arme sind bloss
        f.armring(1,t=.46,l=.55,r=.90); f.armring(-1,'fahne',t=.46,l=.4,r=.90,sterne=())
        for a in(1,-1): f.riemen(-60*a,58*a,f.hz+1.0,f.sz+.15,'lack',.26,.12,farbe=MESSING,ring=[(q,q+.03,(92,64,28)) for q in np.arange(.04,.97,.07)])
        f.an([s for y in(-.65,.65) for s in [dreh(m+(-.1,y,-1.8),(0,-y*.25,1),[(0,.05),(.02,.42),(3.6,.42),(3.65,.54),(4.3,.54),(4.32,.05)],'lack',12,farbe=(168,140,84),ring=((.42,.48,ROT),))]],'BRUST'); f.tasche(95,g=(.6,.9,.9),stoff='leder'); f.tasche(-95,g=(.6,.9,.9),stoff='leder'); f.waffe(doppelrohr()); f.waffe([s for z in(-.36,.42) for s in bewege(spitze(r=.44,l=2.0),(0,0,z))],'BONE_WARHEAD')
    else:
        f.rumpf('gummi',aus=.08); f.schoss('gummi',l=.7,weit=.05); f.beine('gummi',schaft=2.6,weit=1.15,streif=((.30,.36,'warn'),)); f.arme(stoff='gummi',streif=((.34,.44,'warn'),),stulpe='leder',dick=1.1); f.kopf(); anzugkopf(f,glas=(60,130,170)); f.guertel(farbe=(44,46,48)); f.armring(1,t=.62,l=.6,r=.80); q=m+(-.55,0,-.1); f.an([kugel(q,1.35,'lack',18,10,farbe=(228,230,220)),dreh(q-(0,0,.22),(0,0,1),[(0,1.34),(0,1.42),(.44,1.42),(.44,1.34)],'warn',20),scheibe(q+(-1.25,0,.75),(-1,0,.6),.45,'strahlen',18),dreh(q+(0,0,1.25),(0,0,1),[(0,.4),(.4,.4),(.42,.05)],'lack',10,farbe=(70,76,80))]+rohr(q+(0,1.2,.6),q+(.9,1.35,1.4),.12,'lack',6,farbe=(70,76,80)),'BRUST')
        f.waffe(pf98((222,224,214),dick=.56,ring=(244,196,30))); f.waffe([dreh((-.6,.3,0),(1,0,0),[(0,.30),(.5,.36),(.8,.66),(1.0,.66)],'lack',14,farbe=(74,80,84)),dreh((.4,.3,0),(1,0,0),[(0,.62),(.8,.60),(1.6,.36),(2.1,.05)],'leuchtglas',14)],'BONE_WARHEAD')
    return f
def hacker(f_):
    """C Funker in Uniform, P Techniker mit Generator, I Junge im Kapuzenpulli, N Wissenschaftler im Kittel"""
    f=M_('NIHCKR_SKL','NCPI'.index(f_),breit=dict(C=1.02,P=1.16,I=.90,N=.94)[f_]); fa=dict(C=(98,120,62),P=(132,142,150),I=(44,48,56),N=(224,226,216))[f_]; g=(255,170,60) if f_=='P' else (70,210,255); m=f.ruecken()-(.55,0,0); a,b,t=[f.M[f.nm.index(q)][:3,3] for q in('BONE_ANT_BOT','BONE_ANT_TOP','BONE_TOLIGHT')]
    if f_=='C':
        f.rumpf(); f.schoss(l=1.1,weit=.1); f.beine(schaft=2.2); f.arme(aermel=.45,hand='haut'); f.kragen(); f.spiegel(); f.traeger(); [f.tasche(q,f.hz+1.9,(.3,.6,.8),'tasche','BRUST',.2) for q in(-35,35)]; f.guertel(); f.kopf(); feldmuetze(f); f.an([dreh(f.kp(-.08,v*.72,1.02),(0,v,0),[(0,.42),(.05,.46),(.34,.42),(.36,.05)],'lack',12,farbe=(46,50,54)) for v in(1,-1)]+[seil([f.kp(-.08,v*1.0,1.35) if abs(v)==1 else f.kp(-.08,v,2.55-.9*abs(v)) for v in(1,.7,.3,-.3,-.7,-1)],.09,W_,5),seil([f.kp(-.05,.95,.8),f.kp(.45,.90,.42),f.kp(.86,.40,.30)],.05,W_,5)],'KOPF'); f.an(block(m,(1.0,2.0,2.4),'lack',.16,farbe=fa)+[viereck(m+(-.52,-.7,-.2),m+(-.52,.7,-.2),m+(-.52,.7,.8),m+(-.52,-.7,.8),'schirm',(-1,0,0))],'BRUST')
    elif f_=='P':
        f.rumpf('leder',aus=.12,farbe=(116,84,54)); f.schoss('leder',l=.8,weit=.08,farbe=(116,84,54)); f.beine(schaft=2.6,knie='lack',weit=1.15); f.arme(stoff='leder',farbe=(116,84,54),stulpe='leder',dick=1.12); f.kragen('fell',.6,.30,farbe=(214,196,160)); f.guertel(); f.kopf(bart='stoppel'); panzerhaube(f,(84,62,44)); q=m+(-.35,0,-.1); f.an([dreh(q+(0,-1.35,0),(0,1,0),[(0,.05),(.02,.85),(.2,1.0),(2.5,1.0),(2.68,.85),(2.7,.05)],'grau',16,niet=1),scheibe(q+(0,1.36,0),(0,1,0),.8,'kuehler',16),scheibe(q+(0,-1.36,0),(0,-1,0),.8,'kuehler',16)]+[dreh(q+(0,y,0),(0,1,0),[(0,1.04),(.22,1.04)],'lack',16,farbe=(236,120,26)) for y in(-.95,.72)]+rohr(q+(-.3,-.7,.8),q+(-.5,-.7,2.1),.16,W_,8,farbe=(90,80,72)),'BRUST')
    elif f_=='I':
        o=(62,70,86); f.rumpf('uni',farbe=o,aus=.08,falten=1.5); f.schoss('uni',l=1.0,weit=-.02,farbe=o); f.beine('uni',farbe=(70,96,136),schaft=.9,weit=1.2,sfarbe=(226,226,220),falten=1.3); f.arme(stoff='uni',farbe=o,hand='haut',falten=1.6,dick=1.1); f.kopf(); kapuze(f,o); f.an(block(f.kp(.76,0,1.10),(.16,1.30,.26),'visier',.08,farbe=(40,60,70)),'KOPF'); f.an([marke(f.huelle(f.sz-1.1,0,.12),(1,0,0),.60,o)],'BRUST'); f.riemen(50,-50,f.hz+1.0,f.sz+.1,'gurt',.14,.14); f.tasche(-120,f.hz+.1,(.9,1.6,1.3),'tasche'); f.an(block(m+(.25,0,.1),(.5,1.3,1.7),'leder',.2,farbe=ROT),'BRUST')
    else:
        w_=(230,232,226); f.rumpf('uni',farbe=w_,aus=.06,knopf=[f.hz+q for q in(1.0,1.7,2.4)]); f.schoss('uni',l=4.4,weit=.40,farbe=w_); f.beine('uni',farbe=(64,70,78),schaft=1.2); f.arme(stoff='uni',farbe=w_,hand='leder',handfarbe=(70,120,150)); f.kragen('uni',.4,.08,farbe=w_); f.kopf(); f.ringe([(1.25,-.14,.62,.98,.88),(1.70,-.08,.88,1.0,.88),(2.15,-.08,.74,.86,.74),(2.46,-.08,.30,.38,.32),(2.50,-.08,.03,.03,.03)],'haar'); f.an([x for v in(1,-1) for x in(dreh(f.kp(.74,v*.33,1.08),(1,0,0),[(0,.24),(.02,.29),(.08,.29),(.09,.24)],'lack',12,farbe=(30,30,32)),scheibe(f.kp(.80,v*.33,1.08),(1,0,0),.23,'leuchtglas',10,farbe=(150,210,230)))],'KOPF'); f.an([dreh(m+(-.1,0,-1.3),(0,0,1),[(0,.05),(.02,.50),(.2,.62),(2.2,.62),(2.5,.42),(2.55,.05)],'urantank',14)]+block(m+(.3,0,0),(.25,1.4,2.0),'lack',.06,farbe=(70,76,80)),'BRUST'); f.an(scheibe(f.huelle(f.sz-1.0,-32,.14),(.85,-.5,0),.34,'strahlen',18),'BRUST'); f.guertel('warn',schnalle=None,r=.12)
    f.armring(1,t=.30,l=.5,r=.84);
    if f_=='I': f.an([s for v in(1,-1) for s in rohr(a+(0,v*.45,0),a+(-.1,v*.75,1.5),.13,W_,6)],'BONE_ANT_BOT')
    elif f_=='N': f.an(rohr(a,b,.10,W_,6)+[dreh(b,(b-a),[(0,.95),(-.0,1.15),(.16,1.15),(.16,.95),(0,.95)],'lack',16,farbe=(230,232,222)),kugel(b+(b-a)*.03,.40,'leuchtglas',10,5)],'BONE_ANT_BOT')
    else: f.an(rohr(a,b,.10,W_,6),'BONE_ANT_BOT'); f.an(rohr(b,t,.055,W_,5)+[kugel(t,.17,'leuchtglas',8,4,farbe=(255,70,50))],'BONE_ANT_TOP')
    if f_=='P': f.an([dreh(b+(b-a)*k_*.3,b-a,[(0,.05),(0,.55-.1*k_),(.1,.55-.1*k_),(.1,.05)],'lack',10,farbe=(236,120,26)) for k_ in(-1,0,1)],'BONE_ANT_BOT')
    koffer(f,fa,g); schuessel(f,'BONE_SATCOM',(222,224,216) if f_!='P' else STAHL); return f
def lotus(f_):
    """C schwarzer Anzug und Pferdeschwanz, P Motorradhelm und Lederjacke, I Kleid mit Schlitz und Haarknoten, N weisser Kapuzenumhang"""
    f=M_('NIHERO_SKL','CNIP'.index(f_),frau=True,breit=.92,haut=(236,196,162)); F=dict(C=((34,34,40),ROT),P=((66,72,82),(236,120,26)),I=((178,30,24),GOLD),N=((226,228,220),(60,170,255)))[f_]; A_,B_=F; g=dict(farbe=A_,falten=.6); m=f.ruecken()-(.35,0,0); tief=tuple(q*.6 for q in A_)
    weste=lambda st,aus,von,**k:f._sp([(z,f.x,0,v+aus,h+aus,b+aus,'BRUST') for z,(x,v,h,b) in((q,f.mass(q)) for q in np.linspace(f.hz+von,f.sz-.4,5))],st,n=16,**k)
    if f_=='C':
        f.rumpf('uni',**g); f.beine('uni',schaft=2.9,sfarbe=(24,22,24),knie='lack',kniek=dict(farbe=B_),**g); f.arme(stoff='uni',hand='leder',handfarbe=(30,30,34),stulpe='leder',**g); f.kragen('uni',.55,.04,farbe=B_); weste('leder',.09,1.6,farbe=tief); f.riemen(-50,42,f.hz+1.3,f.sz+.1,'lack',.13,.16,farbe=B_); f.guertel('lack',farbe=B_); f.tasche(80,f.hz+.1,(.4,.5,.9),'leder'); f.tasche(-80,f.hz+.1,(.4,.5,.9),'leder'); [f.schulterschale(v,'schuppen',(.84,.62,.56),farbe=ROT) for v in(1,-1)]; [f.armschiene(v,'lack',(.54,.44),farbe=B_) for v in(1,-1)]; f.kopf(); pferdeschwanz(f,3.4,B_); f.an(marke(f.huelle(f.sz-.75,0,.16),(1,0,.1),.42,A_),'BRUST'); f.an(block(m,(.62,1.35,1.8),'leder',.14,farbe=(40,38,42))+[marke(m+(-.33,0,.2),(-1,0,0),.45,A_)],'BRUST')
    elif f_=='P':
        L=(58,60,66); f.rumpf('uni',farbe=(150,158,164)); f.beine('leder',farbe=(48,50,56),schaft=2.9,sfarbe=(30,30,32),knie='lack',kniek=dict(farbe=B_),dick=1.06); f.arme(stoff='leder',farbe=L,stulpe='leder',dick=1.22,handfarbe=(30,30,32),streif=((.40,.46,B_),)); weste('leder',.22,1.0,farbe=L); f.kragen('leder',.6,.24,farbe=L); f.guertel('lack',farbe=B_); [f.schulterschale(v,'lack',(1.0,.78,.66),farbe=STAHL) for v in(1,-1)]; f.kopf(); motorradhelm(f,(150,158,166)); f.an(block(m+(-.1,0,-.1),(.8,1.7,1.5),'grau',.2,niet=1)+[marke(m+(-.52,0,0),(-1,0,0),.5,STAHL)]+[dreh(m+(-.1,v*.6,.7),(0,0,1),[(0,.26),(.6,.26),(.62,.34),(.9,.34)],W_,10) for v in(1,-1)],'BRUST')
    elif f_=='I':
        f.rumpf('schuppen',farbe=A_,weite=.34); f.schoss('uni',l=5.4,weit=.10,farbe=A_,streif=((.90,.95,GOLD),(.03,.06,GOLD))); f.beine('uni',farbe=(40,34,34),schaft=2.6,sfarbe=(60,34,26)); f.arme(stoff='uni',farbe=A_,streif=((.80,.92,GOLD),),hand='haut',dick=.96); f.kragen('lack',.60,.02,farbe=GOLD); f.guertel('lack',farbe=GOLD,r=.10); f.riemen(5,60,f.hz+1.9,f.sz+.2,'lack',.07,.08,farbe=GOLD); f.kopf(); dutt(f,GOLD,((-.35,.62,2.35,.44),(-.35,-.62,2.35,.44)))
        f.an([dreh(m+(.05,1.0,-1.7),(-.05,-.62,1),[(0,.05),(.02,.24),(4.4,.22),(4.42,.30),(4.6,.30),(4.62,.13),(5.5,.13),(5.52,.05)],'lack',8,farbe=(70,40,28),ring=((.78,.84,GOLD),))],'BRUST'); [f.armschiene(v,'lack',(.50,.42),.5,farbe=GOLD) for v in(1,-1)]
    else:
        f.rumpf('gummi',**g); f.beine('gummi',schaft=2.9,sfarbe=(70,76,82),streif=((.32,.38,B_),),**g); f.arme(stoff='gummi',hand='leder',handfarbe=(60,66,72),**g); weste('lack',.10,1.5,farbe=(70,76,82)); f.kragen('lack',.5,.05,farbe=B_); f.guertel('warn',schnalle=None); f.kopf(); f.ringe([(1.0,-.16,.52,.92,.86),(1.70,-.10,.86,1.0,.88),(2.15,-.10,.70,.84,.72),(2.42,-.10,.03,.03,.03)],'haar'); poncho(f,6.2,.75,'gummi',farbe=A_); f.ringe([(-.60,-.2,1.0,1.15,1.2),(-.05,-.30,.62,1.14,1.02),(.7,-.26,.66,1.20,1.02),(1.4,-.18,.98,1.20,1.04),(1.9,-.10,1.12,1.10,.94),(2.3,-.14,.76,.90,.70),(2.66,-.30,.20,.44,.25),(2.7,-.35,.02,.02,.02)],'gummi',farbe=A_); f.an(block(f.kp(.80,0,1.10),(.22,1.36,.34),'leuchtglas',.08,farbe=B_),'KOPF'); f.an([scheibe(f.huelle(f.sz-.9,0,.14),(1,0,0),.42,'strahlen',18)],'BRUST')
    f.armring(1,t=.34,l=.55,r=.92); koffer(f,A_ if f_!='I' else (110,60,36),(255,90,70) if f_!='N' else (90,200,255)); schuessel(f,'BONE_COMSAT',A_ if f_!='I' else GOLD,1.4,3.6); return f
def mantel(f,farbe,l=4.6,knoepfe=1,stoff='uni'):
    """Uniformmantel mit goldenen Knopfreihen"""
    f.rumpf(stoff,aus=.10,farbe=farbe,knopf=[f.hz+q for q in(.9,1.5,2.1,2.7)] if knoepfe else (),reihe=.42); f.schoss(stoff,l=l,weit=.42,farbe=farbe); f.kragen(stoff,.62,.14,farbe=farbe); f.spiegel(); f.guertel('leder',farbe=(74,44,28))
def offizier(f_='C'):
    f=M_('NIOFCR_SKL',0,breit=1.02); g=(92,118,58); mantel(f,g); f.beine('uni',farbe=(82,104,54),biese=ROT,schaft=2.9,sfarbe=(26,24,24)); f.arme(stoff='uni',farbe=g,streif=((.88,.93,GOLD),(.94,.98,ROT)),hand='leder',handfarbe=(228,226,214)); f.kopf(bart='kurz'); schirmmuetze(f,g); f.armring(1); f.riemen(-55,52,f.hz+.8,f.sz+.1,'leder',.17,.15,farbe=(74,44,28)); f.tasche(-82,f.hz+.2,(.45,.6,.9),'leder',farbe=(74,44,28)); f.waffe(pistole())
    f.an([s for i in range(3) for s in block(f.huelle(f.sz-.62,38,.16)+(0,(i-1)*.34,0),(.08,.28,.20),'lack',.02,dreh_=20,farbe=(ROT,GOLD,(60,110,190))[i])],'BRUST'); return f
def agent(f_='C'):
    f=M_('AIRNGR_SKL',2,breit=1.0); g=(42,44,52); f.rumpf('uni',farbe=g,aus=.06,knopf=[f.hz+1.0,f.hz+1.6]); f.schoss('uni',l=1.5,weit=.12,farbe=g); f.beine('uni',farbe=(36,38,44),schaft=1.,sfarbe=(22,22,24)); f.arme(stoff='uni',farbe=g,hand='haut'); f.kragen('uni',.4,.04,farbe=(226,226,220)); f.an(block(f.huelle(f.sz-.55,0,.14),(.10,.34,1.6),'lack',.04,farbe=ROT),'BRUST'); f.kopf(); f.an(block(f.kp(.74,0,1.10),(.18,1.30,.30),'visier',.06,farbe=(18,18,22)),'KOPF'); f.ringe([(1.35,-.10,.72,1.0,.86),(1.72,-.08,.86,1.0,.86),(2.12,-.10,.66,.82,.68),(2.38,-.10,.04,.04,.04)],'haar'); f.guertel('leder',farbe=(30,28,28)); f.armring(1); f.an(marke(f.huelle(f.sz-.7,36,.14),(.8,.6,.1),.2,ROT),'BRUST'); f.waffe(qbz95((60,62,66))); return f
# --- neue Einheiten
def flammenwerfer():
    f=M_('NICNSC_SKL',1,breit=1.12); L=(150,106,58); f.rumpf('leder',aus=.08,farbe=L,dichte=1.); f.schoss('leder',l=2.0,weit=.22,farbe=L); f.beine(schaft=2.9,knie='lack',kniek=dict(farbe=(120,60,40))); f.arme(stoff='leder',farbe=L,stulpe='leder',dick=1.1,handfarbe=(86,60,38)); f.kragen('leder',.7,.2,farbe=(120,80,42)); f.spiegel(); f.guertel()
    f.kopf(); qgf03(f); f.an([kugel(f.kp(.66,0,.62),(.52,.74,.62),'leder',12,5,farbe=(52,54,50))]+[dreh(f.kp(.62,v*.31,1.12),(1,v*.18,0),[(0,.34),(.42,.34),(.46,.27)],W_,12,farbe=(60,62,60)) for v in(1,-1)]+[scheibe(f.kp(1.05,v*.38,1.12),(1,v*.18,0),.27,'leuchtglas',12,farbe=(230,140,50)) for v in(1,-1)]+[dreh(f.kp(1.0,0,.42),(1,0,-.45),[(0,.28),(.1,.34),(.5,.34),(.55,.05)],'lack',12,farbe=(110,124,70),ring=((.3,.5,ROT),))],'KOPF'); f.armring(1,t=.62,l=.7,r=.80); f.armring(-1,'spiegel',t=.6,l=.4,r=.80)
    m,z=flaschen(f,'lack',.62,3.5,(-.68,.68),farbe=(178,34,24),ring=((.34,.42,GOLD),(.60,.66,(236,230,214)))); f.an([dreh((m[0]-.55,0,z+.3),(0,0,1),[(0,.05),(.02,.30),(.2,.36),(2.0,.36),(2.2,.28),(2.21,.05)],'lack',12,farbe=(206,206,196))],'BRUST'); f.schlauch([(m[0],-.6,z),(m[0]+.2,-1.5,z-.45),(f.x,-1.75,z)],(-1.5,0,-.3),.15,farbe=(52,50,46)); f.waffe(flammrohr()); return f
def fahnentraeger():
    f=M_('NIOFCR_SKL',0,breit=1.06); g=(98,126,62); mantel(f,g,3.6); f.beine('uni',farbe=(86,108,56),biese=ROT,schaft=2.9,sfarbe=(26,24,24)); f.arme(stoff='uni',farbe=g,streif=((.88,.93,GOLD),(.94,.98,ROT)),hand='leder',handfarbe=(232,230,218)); f.kopf(); schirmmuetze(f,g); f.armring(1); f.armring(-1,'fahne',l=.9,sterne=((.25,.5,.5),))
    f.riemen(55,-52,f.hz+.8,f.sz+.1,'lack',.26,.17,farbe=GOLD); m=f.ruecken(aus=.15); F0=m+(-.35,0,-1.9); H=11.5; f.an([dreh(F0,(0,0,1),[(0,.05),(.02,.17),(H,.13),(H+.02,.26),(H+.25,.30),(H+.4,.10),(H+1.3,.02)],'lack',8,farbe=(222,176,66))]+block(m+(-.2,0,.2),(.55,.9,1.3),'leder',.1,farbe=(74,44,28))+block(m+(-.2,0,-1.3),(.55,.7,.6),'leder',.1,farbe=(74,44,28)),'BRUST')
    G=[[F0+(-.1-6.6*t,.62*math.sin(t*6.5)*t**.5+.12,H-.15-4.6*s_-.55*t*(1-.3*s_)) for t in np.linspace(0,1,13)] for s_ in np.linspace(0,1,5)]; f.an([Stueck(G,'fahne',('dir',0,v,0),dichte=1.2) for v in(1,-1)],'BRUST')
    w_=[[F0+(-.1-3.2*t,.5*math.sin(t*5+1)*t**.5+.15,H-5.0-1.1*s_-.4*t) for t in np.linspace(0,1,7)] for s_ in(0,1)]; f.an([Stueck(w_,'teamtuch',('dir',0,v,0)) for v in(1,-1)],'BRUST')           # Wimpel in Spielerfarbe
    f.an([lautsprecher(f.huelle(f.hz+1.9,150,.7),(-.3,.9,.2),.62)[i] for i in range(3)],'BRUST'); f.tasche(-82,f.hz+.2,(.45,.6,.9),'leder',farbe=(74,44,28)); f.waffe(pistole()); return f
def tigerin():
    f=M_('AIHERO_SKL',2,frau=True,breit=.98,haut=(232,188,150)); r=(196,30,24); f.rumpf('tiger'); f.beine('uni',farbe=(40,38,42),schaft=2.9,sfarbe=(120,24,20),knie='lack',kniek=dict(farbe=GOLD),falten=.6); f.arme(stoff='tiger',hand='leder',handfarbe=(34,30,32),aermel=.45); f.schoss('fahne',l=3.4,weit=.35,sterne=()); f.guertel('lack',farbe=GOLD)
    f._sp([(z,f.x,0,v+.12,h+.12,b+.10,'BRUST') for z,(x,v,h,b) in((q,f.mass(q)) for q in np.linspace(f.hz+1.7,f.sz-.35,5))],'schuppen',n=18,farbe=r); f.kragen('lack',.5,.10,farbe=GOLD); f.traeger(.80,'leder',.2,farbe=(60,24,20),aus=.17)
    for v in(1,-1):
        f.schulterschale(v,'lack',(1.05,.85,.72),.16,farbe=GOLD); f.armschiene(v,'schuppen',(.66,.50),farbe=r); A=f.o['LO' if v>0 else 'RO']      # Tigerkopf auf der Schulter: Ohren, Augen, Zaehne
        f.an([kugel(A+(x,v*.55,.95),(.16,.14,.24),'tiger',8,4) for x in(-.42,.42)]+[kugel(A+(.80,v*(.30+q),.52),.13,'leuchtglas',8,4,farbe=(120,255,120)) for q in(-.22,.26)]+[s for q in(-.2,.05,.3) for s in profil([(A[0]+.80,A[2]+.22),(A[0]+1.02,A[2]+.22),(A[0]+.93,A[2]-.18)],.12,'lack',cy=A[1]+v*(.2+q),farbe=(246,240,220))],'LO' if v>0 else 'RO')
    f.armring(1,t=.72,l=.5,r=.72); f.kopf(narbe=1); pferdeschwanz(f,3.8); f.ringe([(1.46,-.05,.88,.98,.88),(1.72,-.06,.88,.99,.88)],'lack',farbe=ROT); f.an(marke(f.kp(.88,0,1.60),(1,0,.1),.30,ROT),'KOPF')
    m=f.ruecken()-(.65,0,0); f.an(block(m,(1.1,1.9,2.1),'lack',.2,farbe=r,ring=((.1,.2,GOLD),(.8,.9,GOLD)))+[marke(m+(-.58,0,0),(-1,0,0),.75,r)],'BRUST'); f.schlauch([m+(0,-.95,-.4),m+(.5,-1.6,-.9)],(-.6,-.45,-.3),.20,'lack',farbe=MESSING,ring=[(q,q+.04,(92,64,28)) for q in np.arange(0,1,.08)]); f.waffe(doppelgatling()); return f
def panzerknacker():
    f=M_('NIMSST_SKL',3,breit=1.22); grund(f,weste=0,knie='lack'); f.arme(dick=1.08); f.kopf(bart='stoppel'); qgf03(f,brille=(240,150,50)); f._sp([(z,f.x,0,v+.24,h+.24,b+.18,'BRUST') for z,(x,v,h,b) in((q,f.mass(q)) for q in np.linspace(f.hz+1.0,f.sz-.2,4))],'grau',n=18,niet=1,platten=3.)
    f.an([marke(f.huelle(f.sz-1.0,0,.32),(1,0,.05),.55,(150,158,164))]+[s for v in(1,-1) for s in block(f.huelle(f.hz+1.3,v*28,.30),(.16,.85,.26),'lack',.04,dreh_=v*24,farbe=(236,120,26))],'BRUST'); [f.schulterschale(v,'grau',(1.05,.90,.78),.14,niet=1) for v in(1,-1)]; f.an(kugel(f.o['RO']+(0,-.24,.32),(1.12,.95,.62),'lack',12,3,10,60,farbe=(236,120,26)),'RO')
    m=f.ruecken()-(.75,0,.2); f.an(block(m,(1.1,2.5,2.4),'lack',.12,farbe=(120,130,138),ring=((.0,.2,(236,120,26)),)),'BRUST'); [f.an([dreh(m+(-.05,q,.9),(0,0,1),[(0,.33),(.9,.33),(1.0,.28),(1.7,.05)],'lack',10,farbe=MESSING if i%2 else (196,40,26))],'BRUST') for i,q in enumerate((-.88,-.30,.30,.88))]; f.tasche(100); f.tasche(-100); f.waffe(rueckstossfrei()); return f
def mechaniker():
    f=M_('NIHCKR_SKL',1,breit=1.10); o=(226,116,34); f.rumpf('uni',farbe=o); f.schoss('uni',l=.7,weit=.05,farbe=o); f.beine('uni',farbe=o,schaft=2.4,knie='lack',streif=((.62,.66,(232,236,228)),)); f.arme(stoff='uni',farbe=o,streif=((.30,.36,(232,236,228)),),stulpe='leder',handfarbe=(110,78,48)); f.kragen('uni',farbe=o); f.spiegel(); f.guertel('leder',farbe=(92,58,34)); f.traeger(farbe=(60,62,64)); f.armring(1,t=.62,l=.5)
    f.kopf(); f.ringe([(1.34,-.05,.98,1.04,1.0),(1.50,-.05,1.22,1.12,1.06),(1.56,-.05,1.0,1.03,.98),(1.95,-.07,.90,.94,.88),(2.30,-.09,.60,.64,.58),(2.46,-.09,.03,.03,.03)],'lack',farbe=(240,196,40)); f.an([marke(f.kp(.95,0,1.86),(1,0,.35),.28,(240,196,40)),kugel(f.kp(.55,0,2.15),(.85,.95,.62),'lack',12,4,0,70,farbe=(66,72,78)),block(f.kp(1.22,0,2.40),(.14,.9,.42),'visier',.05,neig=-30,farbe=(40,90,60))[0]],'KOPF')
    for a,z in((-34,1.2),(34,1.2)): f.tasche(a,f.hz+z,(.35,.7,.8),'leder','BRUST',.2,farbe=(92,58,34))
    for i,a in enumerate((62,84,-62,-84)): p=f.huelle(f.hz+.2,a,.38); f.an(rohr(p+(0,0,-.7),p+(0,0,.5),.09,'lack',6,farbe=(STAHL,(210,40,30))[i%2])+block(p+(0,0,.62),(.34,.16,.34),'lack',.05,farbe=STAHL),'BECKEN')
    m=f.ruecken()-(.7,0,.1); f.an(block(m,(1.2,2.1,2.5),'grau',.14,niet=1)+[dreh(m+(-.15,v*1.35,-1.1),(0,0,1),[(0,.05),(.02,.34),(1.7,.34),(1.95,.12),(2.0,.05)],'lack',12,farbe=(60,120,190) if v>0 else (206,44,30)) for v in(1,-1)],'BRUST')
    for v in(1,-1):                         # zwei Greifarme ueber den Schultern
        P=[m+(-.2,v*.8,1.2),m+(-.4,v*1.5,3.2),m+(1.5,v*1.9,4.4),m+(3.3,v*1.6,3.5)]; S=[]
        for p,q in zip(P,P[1:]): S+=rohr(p,q,.20,'lack',8,farbe=(236,120,26))+rohr(p+c((0,0,.28)),q+c((0,0,.28)),.07,W_,5)+[kugel(q,.34,'grau',10,5)]
        q=P[-1]; S+=[s for w_ in(1,-1) for s in(seil([q,q+(.55,w_*.42,-.15),q+(1.05,w_*.12,-.45)],.12,'lack',5,farbe=STAHL),)]+([kugel(q+(1.05,0,-.45),.20,'leuchtglas',8,4,farbe=(150,220,255))] if v>0 else []); f.an(S,'BRUST')
    koffer(f,(206,44,30),(255,190,70)); schuessel(f,'BONE_SATCOM',(236,120,26),1.1); a=f.M[f.nm.index('BONE_ANT_BOT')][:3,3]; t=f.M[f.nm.index('BONE_ANT_TOP')][:3,3]; f.an(rohr(a,t,.08,W_,6)+[kugel(t,.24,'leuchtglas',8,4,farbe=(255,170,40))],'BONE_ANT_BOT'); return f
def stahlfaust():
    f=M_('AIRNGR_SKL',3,breit=1.42); o=(236,120,26); f.rumpf('grau',aus=.18,niet=1,platten=2.6); f.schoss('grau',l=1.1,weit=.22,niet=1,platten=2.); f.beine('lack',farbe=(92,100,108),dick=1.40,weit=1.35,schaft=2.9,sfarbe=(150,158,164),stoffst='lack',knie='lack',kniek=dict(farbe=o)); [f.an(block(f.o[F]+(.0,0,1.15),(1.75,1.65,1.5),'grau',.26,niet=1,platten=1.4)+block(f.o[F]+(.92,0,1.15),(.2,.9,.9),'lack',.08,farbe=o),F) for F in('LF','RF')]; f.arme(stoff='lack',farbe=(92,100,108),dick=1.30,hand='lack',handfarbe=(150,158,164))
    f._sp([(z,f.x,0,v+.55,h+.40,b+.34,'BRUST') for z,(x,v,h,b) in((q,f.mass(min(q,f.sz+.1))) for q in np.linspace(f.hz+1.5,f.sz+.62,5))],'grau',n=20,niet=1,platten=2.4); f.guertel('lack',farbe=o,r=.34,z=f.hz+.8)
    f.an([marke(f.huelle(f.sz-.75,0,.62),(1,0,.05),.80,(150,158,164))]+[s for v in(1,-1) for s in block(f.huelle(f.sz-1.7,v*24,.58),(.20,1.0,.34),'lack',.05,dreh_=v*20,farbe=o)],'BRUST')
    for v in(1,-1):
        kn='LO' if v>0 else 'RO'; A=f.o[kn]; f.an([kugel(A+(0,v*.35,.25),(1.45,1.15,1.10),'grau',14,5,-30,90,niet=1,platten=2.),kugel(A+(0,v*.36,.40),(1.52,1.20,.90),'lack',14,3,2,24,farbe=o),scheibe(A+(1.25,v*.55,.55),(1,v*.2,.3),.42,'zeichen',15,grund=(150,158,164))],kn); f.armring(v,'grau',t=.80,l=1.0,r=1.02,niet=1)
        p=f.huelle(f.hz+1.6,v*140,.35); f.an(rohr(p,(p[0],p[1]*1.02,f.sz+.5),.20,'lack',8,farbe=STAHL),'BRUST')
    f.armring(1,'team',t=.36,l=.4,r=1.12); f.kopf(); f.ringe([(-.35,-.05,1.15,1.2,1.35),(.30,0,1.32,1.25,1.36),(1.0,0,1.36,1.28,1.36),(1.55,-.05,1.26,1.22,1.30),(1.95,-.08,.98,1.05,1.06),(2.10,-.1,.60,.66,.66),(2.14,-.1,.03,.03,.03)],'grau',p=3.2,niet=1,platten=2.2); f.an(block(f.kp(1.30,0,1.18),(.22,1.9,.34),'leuchtglas',.06,farbe=(255,150,50))+block(f.kp(1.34,0,.42),(.34,1.1,.62),'kuehler',.08)+block(f.kp(1.28,0,1.52),(.30,2.1,.22),'grau',.07,niet=0)+block(f.kp(-.2,0,2.12),(1.7,.9,.26),'lack',.10,farbe=o)+[x for v in(1,-1) for x in rohr(f.kp(-.7,v*1.15,1.2),f.kp(-1.1,v*1.3,3.6-.8*(v<0)),.06,W_,5)+block(f.kp(-.05,v*1.42,1.0),(1.1,.34,1.1),'lack',.10,farbe=(92,100,108))]+[marke(f.kp(1.24,0,1.68),(1,0,.35),.34,ROT)],'KOPF')
    m=f.ruecken()-(1.1,0,-.1); f.an(block(m,(1.7,2.9,3.0),'grau',.22,niet=1,platten=2.4)+[x for v in(1,-1) for x in(dreh(m+(-.3,v*.85,1.4),(-.2,0,1),[(0,.38),(1.1,.38),(1.15,.46),(1.5,.46)],W_,12,farbe=(90,80,72)),scheibe(m+(-.6,v*.85,2.88),(-.2,0,1),.38,'glut',12))]+block(m+(-.88,0,-.2),(.14,1.9,1.5),'kuehler',.05),'BRUST'); f.schlauch([m+(.2,-1.45,-.6),m+(.9,-2.2,-1.1)],(-.9,-.6,-.2),.26,'lack',farbe=MESSING,ring=[(q,q+.04,(92,64,28)) for q in np.arange(0,1,.08)]); f.waffe(armkanone()); return f
def sturmgardist():
    f=M_('NIOFCR_SKL',1,breit=1.16); grund(f,weste=0,knie='lack',schaft=2.6); f.arme(stulpe='leder'); f.kopf(); qgf03(f,stern=1); a=np.radians(np.linspace(-64,64,9)); f.an(Stueck([[f.kp(1.26*math.cos(q)*r-.04,1.16*math.sin(q)*r,z) for q in a] for z,r in((.05,.92),(.5,1.0),(1.50,1.0))],'visier',f.kp(0,0,.9),farbe=(120,134,130)),'KOPF')
    f._sp([(z,f.x,0,v+.24,h+.22,b+.18,'BRUST') for z,(x,v,h,b) in((q,f.mass(q)) for q in np.linspace(f.hz+1.0,f.sz-.2,4))],'lack',n=18,tarn=1); [f.schulterschale(v,'lack',(1.0,.85,.70),tarn=1) for v in(1,-1)]; [f.tasche(q,f.hz+1.4,(.34,.6,.9),'tasche','BRUST',.36) for q in(-40,-12)]; f.riemen(-60,58,f.hz+1.1,f.sz+.05,'lack',.22,.34,farbe=ROT); f.tornister((.8,1.8,1.9),rolle='uni')
    # runder Schild am linken Unterarm, nach dem Rattanschild der alten Heere; in der Schusshaltung steht er aufrecht vor der Brust
    j=f.i['LU']; Mp=welt(f.P,lokal(animation('NIOFCR_ATALP'),20))[j]; o=Mp[:3,3]+Mp[:3,0]*.8+c((.85,.55,-.9)); r=2.75; S=[]; q=np.linspace(0,2*math.pi,25)+math.pi; W=lambda t,a,v:o+c((v-.62*t*t,r*t*math.sin(a),r*t*math.cos(a)))
    S.append(Stueck([[W(t,a,.15) for a in q] for t in(0,.3,.62,.62)],'schildmitte',('dir',1,0,0),zu=True,dichte=1.5)); S.append(Stueck([[W(t,a,.15) for a in q] for t in(.60,.80,.97)],'schuppen',('dir',1,0,0),zu=True,farbe=(178,40,24),weite=.6)); S.append(Stueck([[W(t,a,0) for a in q] for t in(0,.5,.97)],'leder',('dir',-1,0,0),zu=True,farbe=(110,76,44)))
    for t,d in((.62,.12),(.98,.17)): S.append(seil([W(t,a,.14) for a in q],d,'lack',6,farbe=GOLD))
    for a in q[:-1:3]: S.append(kugel(W(.80,a,.18),.17,'lack',8,4,farbe=GOLD))
    S.append(Stueck([[W(t,a,.19) for a in np.linspace(.35,2.8,9)] for t in(.70,.90)],'teamtuch',('dir',1,0,0)))
    I=f.M[j]@np.linalg.inv(Mp); bewege(S,I[:3,3],R=I[:3,:3]); f.an(S,'LU')
    f.tasche(100); f.tasche(-100); f.waffe(mpi()); return f
def granatschuetze():
    f=M_('AIRNGR_SKL',0,breit=1.12); grund(f,weste=0,knie='lack'); f.arme(aermel=.45,hand='leder'); f.kopf(bart='kurz'); feldmuetze(f,(176,146,88)); f.an(kugel(f.kp(0,0,-.35),(.86,.86,.98,.42),'lack',14,5,farbe=ROT),'KOPF'); f.traeger()
    for a in(1,-1):                         # Granatengurte ueber Kreuz
        f.riemen(-58*a,55*a,f.hz+1.0,f.sz+.1,'gurt',.24,.14)
        for t in np.linspace(.12,.90,5): p=f.huelle(f.hz+1.0+(f.sz-.9-f.hz)*t,(-58+113*t)*a,.36); f.an([dreh(p+(0,0,-.34),(0,0,1),[(0,.05),(.01,.19),(.40,.19),(.44,.16),(.70,.04)],'lack',8,farbe=MESSING if t<.9 else ROT)],'BRUST')
    m=f.tornister((1.2,2.1,2.4),rolle=None); [f.an([dreh(m+(-.1,q,1.0),(-.05,q*.1,1),[(0,.40),(.9,.40),(1.0,.34),(1.35,.06)],'lack',12,farbe=(108,112,72),ring=((.5,.62,(222,178,50)),))],'BRUST') for q in(-.62,.62)]; f.tasche(70,g=(.5,.9,1.0)); f.tasche(-70,g=(.5,.9,1.0)); f.tasche(125); f.tasche(-125); f.waffe(qlz87()); return f
def drache():
    f=M_('AIHERO_SKL',1,breit=1.24); r=(188,28,20); g=dict(farbe=GOLD); f.rumpf('schuppen',farbe=r); f.schoss('schuppen',l=3.0,weit=.38,farbe=r); f.beine('uni',farbe=(62,44,34),schaft=2.9,sfarbe=(70,36,26),knie='lack',schiene='schuppen',kniek=dict(farbe=GOLD)); f.arme(stoff='uni',farbe=(62,44,34),stulpe='leder',handfarbe=(54,34,26)); f.guertel('lack',r=.26,**g)
    f._sp([(z,f.x,0,v+.24,h+.22,b+.16,'BRUST') for z,(x,v,h,b) in((q,f.mass(q)) for q in np.linspace(f.hz+1.4,f.sz-.1,5))],'schuppen',n=20,farbe=r,weite=.52); f.kragen('lack',.45,.26,**g); f.an([scheibe(f.huelle(f.sz-1.0,0,.32),(1,0,.05),.82,'zeichen',18,grund=(222,170,58),dichte=1.6)],'BRUST')
    for v in(1,-1):
        kn='LO' if v>0 else 'RO'; A=f.o[kn]; f.an([kugel(A+(0,v*(.25+.42*i),.30-.20*i),(1.20-.10*i,.80,.80-.08*i),'schuppen' if i%2==0 else 'lack',14,4,-20,90,farbe=r if i%2==0 else GOLD) for i in(2,1,0)]+[seil([A+(x,v*.55,.85),A+(x*1.4,v*.85,1.35),A+(x*1.9-.2,v*.80,1.85)],.13,'lack',5,**g) for x in(-.45,.35)],kn); f.armschiene(v,'schuppen',(.76,.60),farbe=r)
    f.armring(1,t=.74,l=.46,r=.76); f.kopf(bart='kurz',narbe=1); qgf03(f,'schuppen',0,stern=0,farbe=r); f.ringe([(1.50,-.06,1.11,1.10,1.05),(1.72,-.07,1.02,1.05,1.0)],'lack',**g); f.an(marke(f.kp(1.02,0,1.92),(1,0,.35),.38,r),'KOPF'); drachenkamm(f); f.an(kugel(f.kp(.62,0,.42),(.42,.62,.46),'lack',12,5,**g),'KOPF')
    m,z=flaschen(f,'lack',.56,3.2,(-.62,.62),farbe=r,ring=((.30,.38,GOLD),(.64,.72,GOLD)))
    for v in(1,-1):                         # Raketenkaesten hinter den Schultern
        q=m+(-.1,v*1.75,2.5); f.an(block(q,(2.3,1.15,1.15),'lack',.12,neig=-12,farbe=r,ring=((.0,.10,GOLD),(.88,1.,GOLD)))+[x for a in(-.27,.27) for b in(-.27,.27) for x in(dreh(q+matrix(0,-12)@c((1.05,a,b)),matrix(0,-12)[:,0],[(0,.20),(.25,.19),(.65,.02)],'gefechtskopf',8),)]+rohr(m+(0,v*.6,1.6),q,.14,W_,6),'BRUST')
    U=[[m+(-.45-.5*t,(u-.5)*(2.4+1.0*t),1.0-t*6.6) for u in np.linspace(0,1,7)] for t in np.linspace(0,1,5)]; f.an([Stueck(U,'fahne',('dir',v,0,.1),sterne=((.62,.5,.24),)) for v in(1,-1)],'BRUST')
    f.schlauch([(m[0],-.6,z),(f.x-.3,-1.6,z-.2)],(-1.5,0,-.3),.15,farbe=GOLD); f.waffe(flammrohr(1)); return f
def strahlenschuetze():
    f=M_('NICNSC_SKL',2,breit=1.12); f.rumpf('gummi',aus=.10); f.schoss('gummi',l=1.0,weit=.12,streif=((.72,.96,'warn'),)); f.beine('gummi',schaft=2.8,streif=((.26,.33,'warn'),),dick=1.08); f.arme(stoff='gummi',streif=((.30,.42,'warn'),),stulpe='leder',dick=1.1); f.kopf(); glaskuppel(f); f.guertel(farbe=(44,46,48)); f.riemen(-60,55,f.hz+1.0,f.sz+.05,'warn',.24,.16); f.armring(1,t=.66,l=.7,r=.82)
    m=f.ruecken()-(.6,0,0); f.an(block(m,(1.0,2.2,2.6),'lack',.2,farbe=(226,228,218))+[s for v in(1,-1) for s in leucht(m+(-.55,v*.62,-1.2),2.6,.34)]+[scheibe(m+(-.53,0,.5),(-1,0,0),.36,'strahlen',18)],'BRUST'); f.an([marke(f.huelle(f.sz-.8,30,.18),(.9,.4,.1),.34,(226,228,218)),scheibe(f.huelle(f.sz-.8,-30,.18),(.9,-.4,.1),.36,'strahlen',18)],'BRUST'); f.schlauch([m+(.1,-1.1,-.6),m+(.7,-1.8,-1.0)],(-1.6,0,-.3),.15,'leuchtglas'); f.waffe(strahlgewehr()); return f
def uranwerfer():
    f=M_('NIMSST_SKL',3,breit=1.42); d=(86,94,98); f.rumpf('gummi',aus=.08,farbe=(244,196,40),band=(30,30,30)); f.schoss('lack',l=2.1,weit=.30,farbe=(222,224,214)); f.beine('gummi',schaft=2.9,dick=1.25,farbe=(244,196,40),band=(30,30,30),streif=((.30,.36,(30,30,30)),)); f.arme(stoff='gummi',farbe=(244,196,40),band=(30,30,30),stulpe='leder',dick=1.3); f.kopf(); bleihelm(f,(244,196,40)); f._sp([(z,f.x,0,v+.24,h+.24,b+.18,'BRUST') for z,(x,v,h,b) in((q,f.mass(q)) for q in np.linspace(f.hz+1.0,f.sz-.2,4))],'lack',n=18,farbe=(222,224,214)); f.an(scheibe(f.huelle(f.sz-1.0,0,.32),(1,0,.05),.66,'strahlen',18),'BRUST'); f.guertel(farbe=(44,46,48)); f.armring(1,t=.62,l=.7,r=.82); [f.schulterschale(v,'lack',(1.05,.88,.74),farbe=(222,224,214)) for v in(1,-1)]
    m=f.ruecken()-(.7,0,.1); f.an(block(m,(1.1,2.5,1.5),'lack',.14,farbe=d),'BRUST')
    for q in(-.78,0,.78): f.an([dreh(m+(-.1,q,.55),(0,0,1),[(0,.36),(.5,.36),(.52,.33),(1.2,.33),(1.22,.37),(1.5,.30),(1.75,.05)],'urantank',12)],'BRUST')
    f.an(marke(m+(-.58,0,-.2),(-1,0,0),.5,d),'BRUST'); f.tasche(100,stoff='leder'); f.tasche(-100,stoff='leder'); f.waffe(uranmoerser()); return f
def sonne():
    f=M_('AIHERO_SKL',2,breit=1.10,haut=(230,190,154)); w_=(232,234,226); f.rumpf('uni',farbe=w_,aus=.10,knopf=[f.hz+q for q in(.9,1.5,2.1,2.7)],reihe=.42); f.schoss('uni',l=4.8,weit=.55,farbe=w_,streif=((.90,.94,GOLD),(.94,.99,ROT))); f.beine('uni',farbe=(56,62,68),schaft=2.9,sfarbe=(34,36,40)); f.arme(stoff='uni',farbe=w_,streif=((.86,.90,GOLD),(.90,.96,ROT)),stulpe='leder',handfarbe=(40,44,48)); f.kragen('uni',.85,.16,farbe=ROT); f.spiegel(); f.guertel('lack',farbe=GOLD); f.armring(1)
    f.kopf(haar=(196,196,196)); f.ringe([(1.10,-.24,.40,.84,.88),(1.45,-.12,.62,.98,.90),(1.74,-.08,.86,1.0,.86),(2.10,-.10,.72,.88,.74),(2.42,-.12,.36,.46,.38),(2.47,-.12,.03,.03,.03)],'haar',farbe=(200,202,204)); f.an([dreh(f.kp(.66,v*.33,1.10),(1,v*.12,0),[(0,.30),(.05,.34),(.34,.34),(.38,.26)],'lack',12,farbe=GOLD) for v in(1,-1)]+[scheibe(f.kp(1.02,v*.375,1.10),(1,v*.12,0),.27,'leuchtglas',12) for v in(1,-1)],'KOPF')
    f._sp([(f.k[2]+1.0,f.k[0]-.05,0,.84,.96,.84,'KOPF'),(f.k[2]+1.22,f.k[0]-.05,0,.84,.96,.84,'KOPF')],'leder',n=16,farbe=(48,40,36)); f.riemen(-55,52,f.hz+.9,f.sz+.1,'lack',.24,.18,farbe=ROT); f.an([scheibe(f.huelle(f.sz-.95,-28,.28),(.9,-.4,.05),.55,'strahlen',18)],'BRUST')
    m=f.ruecken()-(.95,0,-.1); f.an([dreh(m+(0,0,-1.7),(0,0,1),[(0,.3),(.05,.95),(.6,1.02),(.62,.80)],'lack',18,farbe=(226,228,218)),dreh(m+(0,0,-1.1),(0,0,1),[(0,.74),(2.2,.74)],'leuchtglas',18),dreh(m+(0,0,1.05),(0,0,1),[(0,.80),(.02,1.02),(.5,.95),(.8,.5),(.82,.05)],'lack',18,farbe=(226,228,218),ring=((.1,.4,(244,196,30)),))]+[x for a in range(0,360,60) for x in rohr(m+(.92*math.cos(math.radians(a)),.92*math.sin(math.radians(a)),-1.2),m+(.92*math.cos(math.radians(a)),.92*math.sin(math.radians(a)),1.2),.09,'lack',6,farbe=GOLD)],'BRUST')
    R=m+(-.35,0,2.6); S=[dreh(R,(1,0,0),[(-.12,1.25),(-.12,1.65),(.12,1.65),(.12,1.25),(-.12,1.25)],'lack',24,farbe=GOLD)]          # Sonnenrad ueber dem Ruecken
    for a in range(0,360,30): q=math.radians(a); e=c((0,math.cos(q),math.sin(q))); t=c((0,-math.sin(q),math.cos(q))); L=1.1 if a%60==0 else .7; S+=[Stueck([[R+e*1.6-t*.24,R+e*1.6+t*.24],[R+e*(1.6+L)-t*.02,R+e*(1.6+L)+t*.02]],'lack',('dir',v,0,0),farbe=GOLD if a%60==0 else ROT) for v in(1,-1)]
    S+=rohr(m+(-.3,0,1.6),R+(0,0,-1.3),.16,'lack',6,farbe=GOLD)+[kugel(R,.55,'leuchtglas',12,6)]+[x for a in(0,60,120) for x in rohr(R-c((0,math.cos(math.radians(a)),math.sin(math.radians(a))))*1.3,R+c((0,math.cos(math.radians(a)),math.sin(math.radians(a))))*1.3,.06,W_,5,enden=False)]; f.an(S,'BRUST')
    f.schlauch([m+(.1,-.95,-.9),m+(.9,-1.7,-1.3)],(-1.5,0,-.2),.17,'leuchtglas'); f.waffe(sonnenwerfer()); return f

NEU={'flammenwerfer+C':flammenwerfer,'fahnentraeger+C':fahnentraeger,'tigerin+C':tigerin,'panzerknacker+P':panzerknacker,'mechaniker+P':mechaniker,'stahlfaust+P':stahlfaust,'sturmgardist+I':sturmgardist,'granatschuetze+I':granatschuetze,'drache+I':drache,'strahlenschuetze+N':strahlenschuetze,'uranwerfer+N':uranwerfer,'sonne+N':sonne}
ALT={**{f'rotgardist+{v}':(lambda v=v:rotgardist(v)) for v in FASSUNG},**{f'rotgardistf+{v}':(lambda v=v:rotgardist(v,1)) for v in FASSUNG},**{f'panzerjaeger+{v}':(lambda v=v:panzerjaeger(v)) for v in FASSUNG},**{f'hacker+{v}':(lambda v=v:hacker(v)) for v in FASSUNG},**{f'lotus+{v}':(lambda v=v:lotus(v)) for v in FASSUNG},'offizier+C':offizier,'agent+C':agent}
ALLE={**NEU,**ALT}
POSE={'NICNSC_SKL':('NICNSC_ATA',5),'NICNSC_F_SKL':('NICNSC_F_FDP2',150),'NIMSST_SKL':('NIMSST_STA',3),'NIOFCR_SKL':('NIOFCR_ATALP',5),'AIHERO_SKL':('AIHERO_ATA',5),'AIRNGR_SKL':('AIRNGR_ATA',3),'NIHCKR_SKL':('NIHCKR_ATB2',5),'NIHERO_SKL':('NIHERO_STA',5)}
