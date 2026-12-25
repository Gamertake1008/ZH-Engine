"""Zwei weitere Soldaten des Schrottbarons: Werfer (JSIWERF, Schulterkatapult fuer Saegeblaetter) und Sprengmeister (JSIBOMB).
Skelette: UISMSD_SKL (Geraet auf der Schulter, im Stand schraeg nach oben) und UIMOB02_SKL (Wurfarm, Buendel am Knochen BONE_BOTTLE).
Geschosse starr, Spitze +x: JSGSAEGE, JSGBATT, JSGSPRENG. NEU: Modellname -> Bauplan; POSE_NEU: Bewegung und Bild der Vorschau.
Vorschau: python inf_neu.py <Bild.png> <Spalten> Name[@Bewegung:Bild][=Winkel[,Neigung]] ..."""
from inf_leute import *
F_.WAFFE.update({'UISMSD_SKL':'BONE-GUN','UIMOB02_SKL':'BONE_BOTTLE'})
KALK=(212,204,186); GELB=(214,160,36); MATRATZE=(172,150,118); KABEL=(214,96,30); DYN=(186,44,30)

# ---------------------------------------------------------------- Oberflaechen
def kalkhaut(st,H,B,D,pos,nor,maske,rng):
    """mit Kalk geweisste Haut: Brust- und Bauchmuskeln (k: hz, sz), Risse im Kalk, Oelspuren, Narben"""
    k=st.k; n1,n2=welle(rng,H,B,D*1.7,D*1.7,3),welle(rng,H,B,D*.38,D*.38,3); I=np.ones((H,B,3))*c(k.get('farbe',KALK),float)*(.80+.30*n1)[...,None]*(.94+.12*n2)[...,None]
    r=np.abs(2*welle(rng,H,B,D*.5,D*.5,2)-1); a=np.clip((n1-.52)*6,0,1)[...,None]*.42; I=I*(1-a)+c((150,112,84))*a; I*=(1-.30*np.clip(1-r/.05,0,1))[...,None]
    if 'hz' in k:
        x,y,z=pos[...,0]-k['x'],np.abs(pos[...,1]),pos[...,2]; v=nor[...,0]>.05; h=nor[...,0]<-.05; s=np.zeros((H,B)); g=lambda d,b:np.exp(-(d/b)**2)
        br=k['sz']-1.45+.16*np.clip(y-.5,0,2)**2; s+=v*(g(z-br,.11)*(y<1.55)*.62+g(y,.07)*(z>k['hz']+.8)*.42)                 # Brust, Mittellinie
        for q in(1.05,1.6,2.1): s+=v*g(z-k['hz']-q*.72-.1,.06)*(y<.62)*.36
        s+=v*g(y-.66,.07)*(z<br)*(z>k['hz']+.7)*.34
        for q in range(4): s+=v*g(z-(br-.18-.34*q)-.22*(y-.9),.055)*(y>.8)*.26                                              # Rippen
        s+=h*(g(y,.10)*.5+g(z-k['sz']+1.5+.5*y,.12)*(y>.35)*.36); I*=(1-np.clip(s,0,.75))[...,None]
        o=np.clip(1-np.hypot(pos[...,1]-.62,pos[...,2]-k['sz']+.75)/.42,0,1); w=np.arctan2(pos[...,1]-.62,pos[...,2]-k['sz']+.75); I=np.where((v&(o>.15)&(o<.42)|v&(o>0)&(o<=.15)&(np.sin(w*9)>.1))[...,None],I*.28,I)   # Zahnrad als Brandzeichen
    q=np.clip((welle(rng,H,B,D*.8,D*.8,3)-.60)*6,0,1)*.6; return I*(1-q)[...,None]+c((42,36,34))*q[...,None]
def saegeblatt(st,H,B,D,pos,nor,maske,rng):
    """Kreissaegeblatt, aussen blank geschliffen, innen Rost, Dehnschlitze, Schliffringe"""
    x=np.linspace(0,1,B)[None,:]*np.ones((H,1)); y=np.linspace(0,1,H)[:,None]*np.ones((1,B)); n1,n2=welle(rng,H,B,D*1.5,D*1.5,3),welle(rng,H,B,D*.35,D*.35,3)
    I=np.ones((H,B,3))*c((168,166,160))*(.72+.34*n1)[...,None]*(.90+.14*np.sin(x*70))[...,None]; I*=(.80+.45*np.abs(np.sin(y*2*math.pi+.6))**3)[...,None]
    r=np.clip((.62-x)*2.2+(n1-.5)*1.6,0,1)[...,None]*.85; I=I*(1-r)+c((142,70,32))*(.6+.7*n2)[...,None]*r; s=(np.abs((y*6+x*.35)%1-.5)<.035)&(x>.46)&(x<.80); I[s]=(22,20,20); I=np.where((x>.86)[...,None],I*1.25+26,I); return np.where((x<.05)[...,None],c((40,36,34)),I)
def gepolstert(st,H,B,D,pos,nor,maske,rng):
    """abgesteppte Matratze: Rauten mit Knopf, Streifenstoff, Flicken und Brandflecken"""
    k=st.k; I=tuch(st,H,B,D,pos,nor,maske,rng); yy,xx=np.mgrid[:H,:B]; g=max(8.,.95*D); u,v=((xx+yy)%g)/g-.5,((xx-yy)%g)/g-.5; w=np.minimum(.5-np.abs(u),.5-np.abs(v)); I=I*(.50+.80*np.clip(w*3.4,0,1)**.6)[...,None]*(1+.18*(u-v))[...,None]
    d=np.minimum(np.hypot(.5-np.abs(u),.5-np.abs(v)),1); return np.where((d<.10)[...,None],c((206,176,110)),I)
def pappe(st,H,B,D,pos,nor,maske,rng):
    """Dynamitstange: rotes Wachspapier, heller Ring mit dunkler Schrift"""
    x=np.linspace(0,1,B)[None,:]*np.ones((H,1)); y=np.linspace(0,1,H)[:,None]*np.ones((1,B)); n1,n2=welle(rng,H,B,D*1.5,D*1.5,3),welle(rng,H,B,D*.35,D*.35,3); I=np.ones((H,B,3))*c(st.k.get('farbe',DYN),float)*(.70+.42*n1)[...,None]
    I=np.where(((x>.36)&(x<.62))[...,None],c((222,204,160))*(.8+.3*n2)[...,None],I); I=np.where(((np.abs(x-.49)<.055)&(np.sin(y*44+3*np.floor(y*7))>.0))[...,None],c((52,34,30)),I); I*=(.70+.62*np.exp(-((y-.36)/.15)**2))[...,None]; return np.where(((x<.04)|(x>.96))[...,None],I*.6,I)
def batterie(st,H,B,D,pos,nor,maske,rng):
    """Autobatterie: schwarzes Gehaeuse mit Rippen, gelbes Schild, weisser Saeurebelag oben"""
    n1,n2=welle(rng,H,B,D*1.6,D*1.6,3),welle(rng,H,B,D*.35,D*.35,3); yy,xx=np.mgrid[:H,:B]; x,y=xx/max(1,B-1),yy/max(1,H-1); I=np.ones((H,B,3))*c((54,54,58))*(.75+.5*n1)[...,None]; I*=np.where((xx%max(4,int(.34*D)))<max(1,.09*D),1.5,1.)[...,None]
    e=(np.abs(x-.5)<.36)&(np.abs(y-.5)<.27)&(st.P.shape[0]>2); I=np.where((e&(np.abs(nor[...,2])<.5))[...,None],c((220,170,40))*(.7+.45*n1)[...,None],I); I=np.where((e&(np.abs(y-.5)<.07)&(np.abs(nor[...,2])<.5))[...,None],c((170,34,26)),I); q=np.clip((n2*.5+n1*.6-.62)*7,0,1)*np.clip(nor[...,2]*1.5,.12,1); return I*(1-q)[...,None]+c((206,214,196))*q[...,None]
MALER.update(kalk=kalkhaut,saege=saegeblatt,polster=gepolstert,pappe=pappe,batterie=batterie)

# ---------------------------------------------------------------- Teile
def saege(o,ax,r,zaehne=18,d=.09,seiten=(1,-1),loch=.16,dreh0=0.,dichte=1.4):
    """Kreissaegeblatt mit schraegen Zaehnen"""
    o,ax=c(o,float),ein(ax); h=c((0,0,1.)) if abs(ax[2])<.9 else c((1.,0,0)); e=ein(np.cross(h,ax)); f=np.cross(ax,e); R=[]
    for i in range(zaehne): R+=[(2*math.pi*(i+q)/zaehne+dreh0,s) for q,s in((0,.84),(.80,1.),(.86,.98))]
    R.append((2*math.pi+dreh0,.84)); P=lambda a,s,y:o+ax*y+(math.cos(a)*e+math.sin(a)*f)*r*s; S=[Stueck([[P(a,s,-d/2) for a,s in R],[P(a,s,d/2) for a,s in R]],'stahl','aussen',zu=True,farbe=(196,190,178),rost=.1,dichte=.6)]
    for v in seiten: S.append(Stueck([[P(a,loch,v*d/2) for a,_ in R],[P(a,s,v*d/2) for a,s in R]],'saege',('dir',*(ax*v)),zu=True,dichte=dichte))
    return S
def stange(a,b,r=.17,n=7,**k): a,b=c(a,float),c(b,float); return [dreh(a,b-a,[(0,r*.86),(.04,r),(np.linalg.norm(b-a)-.04,r),(np.linalg.norm(b-a),r*.86)],'pappe',n,**k),scheibe(b,b-a,r*.86,'creme' if 0 else 'holz',n,farbe=(206,184,136),dichte=.7),scheibe(a,a-b,r*.86,'holz',n,farbe=(206,184,136),dichte=.5)]
def buendel(l=2.2,r=.20,glut_=True):
    """sieben Stangen Dynamit laengs z, zwei Klebebaender, Zuender mit Draht, brennende Lunte; Mitte im Ursprung"""
    S=[]; o=[(0,0)]+[(2.04*r*math.cos(i*math.pi/3),2.04*r*math.sin(i*math.pi/3)) for i in range(6)]
    for i,(x,y) in enumerate(o): q=.06*math.sin(i*2.3); S+=stange((x,y,-l/2+q),(x,y,l/2+q),r,farbe=(DYN,(170,52,34),(196,58,36))[i%3])
    for z in(-.30*l,.28*l): S.append(dreh((0,0,z-.13),(0,0,1),[(0,r*3.02),(.02,r*3.18),(.24,r*3.18),(.26,r*3.02)],'klebeband',10,farbe=(66,62,58)))
    S+=block((r*3.3,0,-.02),(.22,.44,.62),'blech',.05,farbe=(70,86,60),rost=.3)+[seil([(r*3.4,.1,.25),(r*3.1,.16,l*.42),(.12,.10,l*.60),(0,0,l*.48)],.045,'messing',4),seil([(r*3.4,-.1,.25),(r*3.3,-.2,l*.38),(.2,-.24,l*.58),(.16,-.12,l*.49)],.045,'seilstrick',4,farbe=(40,80,150),schlauch=1)]
    S+=[seil([(0,0,l*.48),(-.04,.06,l*.62),(-.18,.10,l*.74),(-.32,.04,l*.82)],.055,'seilstrick',5,farbe=(206,190,150))]
    if glut_: S+=[kugel((-.36,.02,l*.84),.13,'glut',7,4,farbe=(255,190,80))]
    return S
def akku(g=(1.5,1.0,1.15),kabel=True):
    """Autobatterie, lang in x: Gehaeuse, Deckel, sechs Stopfen, zwei Pole mit Klemmen und Kabel"""
    x,y,z=g; S=block((0,0,0),(x,y,z*.80),'batterie',.05,dichte=1.5)+block((0,0,z*.44),(x*1.05,y*1.05,z*.13),'batterie',.04)
    for i in range(3): S.append(dreh((-x*.26+x*.26*i,0,z*.50),(0,0,1),[(0,.11),(.07,.10),(.08,.01)],'blech',6,farbe=(196,176,60),rost=.1))
    for v,f in((1,(176,36,26)),(-1,(38,60,110))): p=c((x*.34*v,y*.30,z*.50)); S+=[dreh(p,(0,0,1),[(0,.12),(.20,.10),(.21,.01)],'messing',6),ringband(p+(0,0,.11),(0,0,1),.13,.12,'messing',7,d=.05)]+([seil([p+(0,0,.13),p+(.12*v,.20,.30),p+(.10*v,.48,.10),p+(-.12*v,.60,-.42),p+(-.36*v,.52,-.74)],.065,'seilstrick',5,schlauch=1,farbe=f)] if kabel else [])
    return S
def katapult():
    """Schulterkatapult: Fuehrungsbahn aus T-Traeger, Bogen aus zwei Blattfederpaketen, Gummizuege aus Reifenschlauch, Schlitten, Autowinde mit Kurbel"""
    BO=4.9; z0=.62; S=block((-.4,0,.30),(11.2,.62,.20),'stahl',.04,farbe=(116,106,96),rost=.5)+block((-.4,0,-.02),(11.0,.16,.58),'blech',.03,farbe=(120,72,44),niet=.6,rost=.6)
    for v in(1,-1): S+=block((.3,v*.27,.46),(9.6,.10,.16),'stahl',.02,farbe=(150,144,134),rost=.3)
    # Bogen: vier Federblaetter je Seite, immer kuerzer, mit Briden; an den Spitzen Rollen
    B=lambda t:c((BO+.10-1.15*t**1.7,3.45*t,z0-.10+.42*t*t))
    for v in(1,-1):
        for j,l in enumerate((1.,.80,.60,.40)):
            T=np.linspace(.02,l,6); q=[B(t)*(1,v,1)-(.135*j,0,0) for t in T]; b=.30
            for s_,dx in((1,.055),(-1,-.055)): S.append(Stueck([[p+(dx,0,-b*(1-.25*t)),p+(dx,0,b*(1-.25*t))] for p,t in zip(q,T)],'stahl',('dir',s_,0,0),farbe=(130,124,118) if j%2 else (104,98,96),rost=.35,dichte=1.1))
            for s_ in(1,-1): S.append(Stueck([[p+(-.055,0,s_*b*(1-.25*t)),p+(.055,0,s_*b*(1-.25*t))] for p,t in zip(q,T)],'stahl',('dir',0,0,s_),farbe=(150,142,130),dichte=.6))
            S.append(Stueck([[q[-1]+(-.055,0,-b*.8),q[-1]+(.055,0,-b*.8)],[q[-1]+(-.055,0,b*.8),q[-1]+(.055,0,b*.8)]],'stahl',('dir',0,v,0),dichte=.5))
        for t in(.30,.52): p=B(t)*(1,v,1)-(.17,0,0); S+=block(p,(.62,.20,.74),'stahl',.03,dreh_=-v*18*t/.5,farbe=(170,140,84))
        p=B(1.)*(1,v,1); S+=[dreh(p-(0,0,.42),(0,0,1),[(0,.16),(.05,.24),(.18,.24),(.24,.15),(.60,.15),(.66,.24),(.80,.24),(.84,.14)],'messing',9)]
    S+=block((BO-.12,0,.42),(1.05,1.05,1.05),'blech',.10,farbe=GELB,niet=.34,rost=.45,streif=((.0,.5,'warn'),))+[zahnrad((BO-.12,0,1.0),(0,0,1),.40,8,.16,'messing')[0],scheibe((BO-.12,0,1.09),(0,0,1),.33,'messing',9)]
    S+=pro([(5.55,.36),(5.55,-.30),(6.15,-.62),(6.9,-.18),(6.35,.02),(6.1,.30)],.34,'stahl',farbe=(150,142,130),rost=.5)                   # Rammsporn vorn
    # Schlitten und Gummizuege
    X=1.05; S+=block((X-.15,0,.62),(.72,.86,.26),'messing',.05,niet=.2)+block((X-.42,0,.86),(.18,.80,.40),'stahl',.04)
    for v in(1,-1):
        p=B(1.)*(1,v,1)
        for dz in(.16,-.14): S.append(seil([p+(-.10,v*.05,dz),p*.66+c((X,v*.40,.78))*.34+(-.06,0,dz*.8),p*.33+c((X,v*.40,.78))*.67+(-.04,0,dz*.6),(X-.10,v*.38,.80+dz*.5)],.115,'seilstrick',6,schlauch=1,farbe=(44,41,40)))
        S+=[dreh(c((X-.10,v*.30,.80)),(.75,v*.7,0),[(0,.20),(.34,.20)],'klebeband',8,farbe=(176,150,60))]
    # Winde hinten, Seil zum Schlitten, Kurbel rechts, Akku als Gegengewicht
    S+=[seil([(X-.45,0,.80),(-2.45,0,.78)],.07,'seilstrick',5,farbe=(170,160,140)),dreh((-2.9,-.40,.62),(0,1,0),[(0,.44),(.80,.44)],'seilwickel',12,weite=.16)]
    for v in(1,-1): S+=zahnrad((-2.9,v*.50,.62),(0,1,0),.72,12,.12,'stahl',seiten=(v,),farbe=(150,112,70))+block((-2.9,v*.36,.22),(1.2,.12,.62),'blech',.03,farbe=GELB)
    S+=rohr_((-2.9,-.55,.62),(-2.9,-.98,.62),.10)+rohr_((-2.9,-.92,.62),(-3.45,-.92,1.55),.08)+rohr_((-3.45,-.90,1.55),(-3.45,-1.5,1.55),.13,'holz',7)
    S+=bewege(akku((1.5,.95,1.0),False),(-4.95,0,.86))+[ringband((-4.95,0,.80),(1,0,0),.80,.16,'leder',8)]+[seil([(-4.4,.28,1.40),(-3.9,.5,1.7),(-3.3,.45,1.35),(-3.0,.40,1.0)],.07,'seilstrick',5,schlauch=1,farbe=(176,36,26))]
    # Griffe, Abzug, Schulterstuetze, Visier
    S+=bewege(pro([(.62,-.20),(1.22,-.20),(1.06,-1.75),(.52,-1.75)],.34,'holz'),(0,-.12,0))+[seil([(1.2,-.12,-.25),(1.62,-.12,-.55),(1.6,-.12,-1.0),(1.1,-.12,-1.2)],.06,'messing',5)]
    S+=[s_ for x in(2.25,4.15) for s_ in rohr_((x,.10,-.05),(x,.98,-1.32),.11,'stahl',6,rost=.4)]+rohr_((2.05,.98,-1.32),(4.35,.98,-1.32),.13,'stahl',7)+[dreh((2.5,.98,-1.32),(1,0,0),[(0,.19),(.05,.23),(1.4,.23),(1.45,.19)],'wickel',9,farbe=(150,120,84))]      # Tragbuegel fuer die linke Hand
    S+=reifenstueck((-1.2,0,.25),(1,0,0),(0,0,-1),.78,1.7,-80,80,.30,7)+block((3.0,-.42,.70),(.12,.10,1.2),'stahl',.02)+[ringband((3.0,-.42,1.50),(1,0,0),.28,.10,'messing',10)]
    S+=[dreh((-.6,0,.30),(1,0,0),[(0,.46),(.02,.52),(.62,.52),(.64,.46)],'team',10,blech=1),dreh((-6.05,0,.2),(1,0,0),[(0,.34),(.06,.44),(.46,.44),(.5,.34)],'team',9,blech=1)]
    return S
def ladung():
    """eingelegtes Saegeblatt (Netz SAEGE01, verschwindet beim Schuss)"""
    return saege((2.05,0,.70),(0,0,1),1.30,16,.10)

# ---------------------------------------------------------------- Figuren
def werfer():
    """hagerer Fanatiker: Kopf kahl und weiss gekalkt, Augen in Russ, nackte Brust mit Riemen und Ketten, Reifenschurz"""
    f=Figur('UISMSD_SKL',1.06,'mager',haut=KALK); f.rumpf('kalk',x=f.x,hz=f.hz,sz=f.sz,farbe=KALK); H_=(66,60,58)
    f.beine(H_,stiefel='leder',stfarbe=(58,48,42),schaft=3.0,weit=1.18,flicken=.30); f.knie('stahl',(.44,.66,.72),(1,),farbe=(176,170,156),rost=.4); f.knie('reifen',(.42,.68,.70),(-1,),quer=1)
    for v in(1,-1): W=f.o['LW' if v>0 else 'RW']; f.dazu([ringband((W[0]-.02,W[1]+v*.10,W[2]-q),(0,0,1),.74-.03*q,.20,'leder',10,farbe='braun') for q in(.9,1.5,2.1)],'LW' if v>0 else 'RW')
    for v in(1,-1):
        f.arm(v,'kalk',farbe=KALK,lang=1.,hand='haut',handfarbe=KALK,dick=.90,unter='wickel' if v>0 else 'kalk',unterfarbe=(120,108,92) if v>0 else KALK); f.ring_arm(v,.42,.30,.80,'nietgurt'); f.ring_arm(v,.62,.46,.70,'leder','unten',farbe=(84,54,38))
    # Hueftschurz: Tuch in Spielerfarbe vorn und hinten, Reifenbahnen seitlich
    f.lappen(-26,26,3.3,stoff='team',n=6,seed=5,weit=.30,zacken=.5,aus=.20); f.lappen(152,208,3.0,stoff='team',n=6,seed=9,weit=.36,zacken=.5,aus=.18)
    for a,b_,s in((36,84,3),(96,142,4),(-84,-36,6),(-142,-96,7)): f.lappen(a,b_,1.75,(70,66,62),'reifen',n=5,weit=.26,zacken=.10,seed=s,aus=.20)
    f.gurt(r=.22,b=.46,farbe=(58,42,34)); p=f.huelle(f.hz+.62,0,.42); f.dazu(saege(p,(1,0,0),.62,12,.09,(1,),dichte=1.6)+[kugel(p+(.06,0,0),.15,'messing',8,4)],'BECKEN')
    # Riemen ueber Kreuz, Kette, Schluessel als Anhaenger
    f.band(-58,52,f.hz+.95,f.sz+.10,'leder',.18,.12,farbe=(74,48,34)); f.band(58,-52,f.hz+.95,f.sz+.10,'nietgurt',.20,.18); a0=f.huelle(f.sz-.95,0,.26); f.dazu(zahnrad(a0,(1,0,0),.44,9,.14,'messing',seiten=(1,)),'BRUST')
    f._sp([(f.sz+.34,f.x+.02,0,.72,.86,.92,'BRUST'),(f.sz+.44,f.x+.02,0,.90,1.00,1.06,'BRUST'),(f.sz+.78,f.x+.06,0,.84,.88,.92,'BRUST'),(f.sz+.86,f.x+.06,0,.62,.70,.72,'BRUST')],'team',n=14)
    # linke Schulter: Saegeblatt als Schild ueber einem Reifen; rechte Schulter: Polster in Spielerfarbe unter dem Geraet
    A=f.o['LO']; f.dazu(reifenstueck(A+(0,.05,.02),(0,1,0),(0,0,1),1.06,1.0,-95,95,.36,8)+saege(A+(.05,.72,.72),(.10,.52,.85),1.42,16,.10,(1,-1),dichte=1.3)+[kugel(A+(.07,.80,.84),(.26,.26,.22),'messing',8,4)],'LO')
    A=f.o['RO']; f.dazu([kugel(A+(0,.10,.05),(.98,.98,.98),'team',12,4,-20,90),ringband(A+(0,-.70,0),(0,1,0),.72,.20,'leder',10,farbe='braun')],'RO')
    # Kopf: kahl, Russ um die Augen, Kiefer aus Stahlzaehnen, zwei Autoscheinwerfer als Schlaefenlampen, Drahtkrone
    f.kopf(russ=1.6,auge=(150,196,210),mund=(60,30,28),brauen=(40,34,32)); K=lambda z,r,b=78:[f.kp(.05+r*math.cos(q)**.8,.98*r*math.sin(q),z) for q in np.radians(np.linspace(-b,b,8))]
    f.dazu(beid([K(-.08,.62),K(.16,.88),K(.46,.94),K(.58,.88)],'stahl',tuple(f.kp(0,0,.3)),innen='schwarz',farbe=(150,144,134),rost=.45,dichte=1.5),'KOPF')
    for i in range(6): q=rad_(-45+18*i); f.dazu([dreh(f.kp(.02+.93*math.cos(q),.92*math.sin(q),.52),(.15*math.cos(q),.15*math.sin(q),1),[(0,.075),(.24,.01)],'stahl',4,farbe=(206,200,186))],'KOPF')
    f.ringe([(1.50,-.04,.84,1.00,.82),(1.56,-.04,.92,1.06,.90),(1.78,-.05,.88,1.04,.88),(1.84,-.05,.74,.94,.76)],'leder',farbe=(64,46,36))
    for v in(1,-1): p=f.kp(.12,v*.92,1.66); d=ein((1,v*.25,.05)); f.dazu([dreh(p-d*.34,d,[(0,.10),(.10,.26),(.48,.36),(.56,.36),(.57,.30)],'messing',10),scheibe(p+d*.22,d,.30,'glas',10,farbe=(250,226,150),dichte=1.5)],'KOPF')
    for w,l in((150,.8),(180,1.15),(-150,.8)): q=rad_(w); o=f.kp(-.05+.98*math.cos(q),.88*math.sin(q),1.68); f.dazu([dreh(o,(.55*math.cos(q),.55*math.sin(q),1),[(0,.09),(l,.015)],'stahl',5,farbe=(176,168,152))],'KOPF')
    # Blaetterstapel am Ruecken auf einer Radachse
    m=f.ruecken(f.sz-1.75)+(0,.22,0); f.dazu(block(m-(.22,0,0),(.34,1.5,2.3),'blech',.06,farbe=(96,88,78),niet=.5,rost=.5)+[dreh(m-(.3,0,0),(-1,0,0),[(0,.15),(1.95,.15)],'stahl',8)],'BRUST')
    for i,(r,n) in enumerate(((1.62,14),(1.50,13),(1.66,15),(1.42,12),(1.56,16))): f.dazu(saege(m-(.55+.24*i,-.05*math.sin(i*2.1),.04*math.cos(i)),(-1,.02*(i%3-1),.04*(i%2)),r,n,.10,(1,) if i==4 else (1,-1) if i==0 else (1,),dreh0=i*.37,dichte=1.5 if i==4 else .55),'BRUST')
    f.dazu([dreh(m-(1.60,0,0),(-1,0,0),[(0,.44),(.12,.44),(.13,.26),(.42,.24),(.43,.02)],'messing',9)]+[s for a in(45,225) for s in rohr_(m-(1.70,.14*math.cos(rad_(a)),.14*math.sin(rad_(a))),m-(1.86,.80*math.cos(rad_(a)),.80*math.sin(rad_(a))),.09,'stahl',5)],'BRUST')
    # Akkus am Guertel, Kabel zum Ruecken
    for w,dz in((74,0),(112,.02),(-104,0)): p=f.huelle(f.hz+.18,w,.62); f.dazu(bewege(akku((1.15,.72,1.0),False),p,dreh_=w+90),'BECKEN')
    p=f.huelle(f.hz+.18,112,.62); s=seil([p+(0,.1,.55),p+(-.6,.35,.95),p+(-1.1,-.2,1.6),m+(-.4,.5,.2)],.09,'seilstrick',5,schlauch=1,farbe=(176,36,26)); s.K=[f.i[x] for x in('BECKEN','BECKEN','BRUST','BRUST')]; f.dazu(s,'BRUST')
    f.waffe(katapult()); f.waffe(ladung(),netz='SAEGE01'); return f
def sprengmeister():
    """dicker Entschaerfer im Anzug aus Matratzen und Reifen: Kragenwulst, Tonne als Helm mit Sehschlitz und Warnlampe, Holzhaspel, Zuendkasten"""
    f=Figur('UIMOB02_SKL',1.30,'stark',haut=(150,104,74)); Q=MATRATZE; U=(92,90,72); D=dict(muster='streif',farbe2=(112,72,60),flicken=.12)
    f.rumpf('polster',farbe=Q,aus=.26,**D); f.beine(U,stiefel='leder',stfarbe=(66,50,40),schaft=1.7,dick=1.34,weit=1.14,sohle=.42,flicken=.25)
    for v in(1,-1):
        kn='LO' if v>0 else 'RO'; f.arm(v,'polster',farbe=Q,lang=1.,hand='leder',handfarbe=(196,132,58),dick=1.30,unter='leder',unterfarbe=(150,96,52),handg=1.24,**D); f.ring_arm(v,.30,.34,.86,'klebeband','unten',farbe=(170,166,152)); A=f.o[kn]
        f.dazu([kugel(A+(0,v*.10,.04),(1.12,1.02,1.04),'team',12,4,-30,90)]+[ringband(A+(0,v*.80,0),(0,1,0),.92,.24,'leder',10,farbe=(80,54,38))],kn); Fo=f.o['LF' if v>0 else 'RF']; f.dazu([kugel(Fo+(1.35,v*.06,-.05),(1.0,.92,.74),'stahl',12,4,-10,85,farbe=(150,142,130),rost=.5)],'LZ' if v>0 else 'RZ')
        W,T=f.o['LW' if v>0 else 'RW'],'LW' if v>0 else 'RW'; f.dazu(beid([[(W[0]+.02+r*math.cos(t),W[1]+v*.07+r*math.sin(t),z) for t in np.linspace(-1.25,1.25,7)] for z,r in((W[2]+.30,.86),(W[2]-.5,.98),(W[2]-1.9,.84))],'reifen',(W[0],W[1],W[2]-.8),innen='schwarz',quer=1),T)      # Schienbein aus Reifen
    # Schuerze: vier Lagen uebereinander, unten folgt sie den Beinen
    f.dazu(beid([[f.huelle(z,w,.42) for w in np.linspace(-b,b,9)] for z,b in((f.hz+.2,72),(f.hz+1.3,68),(f.hz+2.3,58),(f.sz-.25,46))],'leder',(f.x,0,f.hz+2),farbe=(104,76,50)),'BRUST')
    f.lappen(-82,82,3.5,(104,76,50),'leder',n=11,weit=.34,zacken=.05,seed=4,aus=.40); f.lappen(-60,60,2.35,(70,66,62),'reifen',n=9,weit=.36,zacken=.04,seed=2,aus=.54); f.lappen(-34,34,1.5,stoff='team',n=7,weit=.36,zacken=.30,seed=6,aus=.68,oben=.7)
    f.lappen(98,262,2.0,U,n=11,weit=.24,zacken=.2,seed=3,aus=.26); f.dazu(tafel(f.huelle(f.sz-1.25,0,.66),(1,0,.02),.86,'dreieck',woelb=.12,loch=1,dichte=2.),'BRUST')
    # Dynamit: Brustgurt quer, Reihen am Guertel
    f.gurt(r=.60,b=.50,farbe=(70,48,34),schnalle=0)
    for w in(-66,-55,-44,-33,33,44,55,66): p=f.huelle(f.hz+.62,w,.92); f.dazu(stange(p-(0,0,.62),p+(0,0,.72),.19),'BECKEN')
    for v in(1,-1): f.dazu([Stueck([[f.huelle(f.hz+.62+d,v*w,1.14) for w in np.linspace(26,72,5)] for d in(-.10,.10)],'klebeband',(f.x,0,f.hz+.62),farbe=(60,56,52))],'BECKEN')
    # Kragenwulst und Tonnenhelm
    x=f.x+.10; f._sp([(f.sz+.02,x,0,1.30,1.44,1.90,'BRUST'),(f.sz+.40,x+.05,0,1.56,1.50,1.86,'BRUST'),(f.sz+.86,x+.10,0,1.62,1.46,1.74,'BRUST'),(f.sz+1.16,x+.10,0,1.50,1.36,1.60,'BRUST'),(f.sz+1.20,x+.10,0,1.20,1.10,1.28,'BRUST')],'polster',n=18,farbe=Q,**D)
    f._sp([(f.sz+.52,x+.07,0,1.60,1.52,1.84,'BRUST'),(f.sz+.60,x+.07,0,1.69,1.60,1.92,'BRUST'),(f.sz+.80,x+.09,0,1.69,1.58,1.88,'BRUST'),(f.sz+.86,x+.09,0,1.58,1.46,1.74,'BRUST')],'nietgurt',n=18)
    R=1.22; f.ringe([(-.30,.04,R*.94,R*.94,R*.94),(-.26,.04,R+.05,R+.05,R+.05),(-.12,.04,R+.05,R+.05,R+.05),(-.08,.04,R,R,R),(.52,.04,R,R,R)],'blech',p=2.0,farbe=GELB,rost=.45)
    f.ringe([(.52,.04,R,R,R),(1.30,.04,R,R,R)],'blech',p=2.0,farbe=(88,84,78),rost=.5)
    f.ringe([(1.30,.04,R,R,R),(1.36,.04,R+.07,R+.07,R+.07),(1.48,.04,R+.07,R+.07,R+.07),(1.54,.04,R,R,R),(2.02,.04,R,R,R)],'blech',p=2.0,farbe=GELB,rost=.4,streif=((.52,.98,'warn'),),dichte=1.3)
    f.ringe([(2.02,.04,R,R,R),(2.08,.04,R+.08,R+.08,R+.08),(2.24,.04,R+.08,R+.08,R+.08),(2.26,.04,R*.94,R*.94,R*.94),(2.18,.04,R*.92,R*.92,R*.92),(2.20,.04,.02,.02,.02)],'team',p=2.0,blech=1)
    V=lambda z,r,b:[f.kp(.04+r*math.cos(q),r*math.sin(q),z) for q in np.radians(np.linspace(-b,b,11))]; o=tuple(f.kp(0,0,.9))
    f.dazu([Stueck([V(.58,R+.10,62),V(.92,R+.17,62),V(1.24,R+.10,62)],'glas',o,farbe=(64,150,120),rund=0,dichte=1.5)]+[seil(V(z,R+.10,66),.09,'stahl',5,farbe=(130,122,112)) for z in(.54,1.29)]+[seil([f.kp(.04+(R+q)*math.cos(w),(R+q)*math.sin(w),z) for z,q in((.54,.12),(.92,.20),(1.28,.12))],.06,'stahl',4) for w in np.radians((-66,-22,22,66))],'KOPF')
    for v in(1,-1): p=f.kp(.55,v*(R-.10),.10); d=ein((.75,v*.7,-.25)); f.dazu([dreh(p-d*.1,d,[(0,.30),(.34,.30),(.35,.36),(.52,.36),(.53,.26)],'blech',10,farbe=(96,104,84),rost=.3),scheibe(p+d*.43,d,.30,'tacho' if 0 else 'schwarz',10)],'KOPF')      # Atemfilter
    p=f.kp(-.20,.42,2.2); f.dazu([dreh(p,(0,0,1),[(0,.34),(.12,.34),(.13,.27)],'stahl',10),kugel(p+(0,0,.13),(.26,.26,.46),'glut',10,5,0,90,farbe=(255,70,40))]+[seil([p+(.33*math.cos(a),.33*math.sin(a),.1),p+(.33*math.cos(a),.33*math.sin(a),.5),p+(0,0,.72)],.035,'stahl',4) for a in(0,2.1,4.2)]+[dreh(f.kp(-.55,-.70,2.2),(-.12,0,1),[(0,.07),(1.9,.025)],'stahl',5),kugel(f.kp(-.78,-.70,4.1),.10,'messing',6,3)],'KOPF')
    # Holzhaspel am Ruecken, Achse senkrecht, orangenes Zuendkabel
    m=f.ruecken(f.sz-1.65,.3)-(1.12,0,0); r=1.36; f.dazu([dreh(m-(0,0,.72),(0,0,1),[(0,.96),(1.44,.96)],'seilwickel',16,weite=.21,farbe=KABEL)],'BRUST')
    for v in(1,-1):
        S=[dreh(m+(0,0,v*.72),(0,0,v),[(0,r),(.18,r)],'holz',16,farbe=(166,118,70)),scheibe(m+(0,0,v*.90),(0,0,v),r,'holz',16,farbe=(178,130,80)),scheibe(m+(0,0,v*.72),(0,0,-v),r,'holz',16,dichte=.5),dreh(m+(0,0,v*.90),(0,0,v),[(0,.36),(.08,.36),(.09,.20),(.30,.18),(.31,.02)],'stahl',9)]
        for a in range(6): t=a*math.pi/3; S.append(kugel(m+(.92*math.cos(t),.92*math.sin(t),v*.90),.10,'stahl',6,3,-90 if v<0 else 0,0 if v<0 else 90))
        f.dazu(S+[q for y in(-.5,.5) for q in block(m+(.60,y,v*1.02),(2.3,.22,.16),'stahl',.03,farbe=(120,100,80))],'BRUST')
    f.dazu(block(m+(1.62,0,0),(.22,1.7,2.5),'blech',.05,farbe=(104,96,84),niet=.5,rost=.5),'BRUST')
    f.dazu(tafel(m+(-.05,0,.94),(0,0,1),.70,'einfahrt',oben=(1,0,0),dichte=1.3,loch=0)[:1],'BRUST')
    # Zuendkasten links an der Huefte mit T-Griff, Kabel zur Haspel; rechts Zange und Tasche
    p=f.huelle(f.hz-.35,100,1.05); f.dazu(block(p,(1.35,1.0,1.55),'holz',.06,farbe=(150,58,38))+block(p+(0,0,.80),(1.45,1.10,.14),'blech',.03,farbe=(120,112,98),niet=.3)+[s for v in(1,-1) for s in block(p+(v*.60,0,0),(.12,1.06,1.60),'stahl',.02,farbe=(140,120,92))]+rohr_(p+(0,0,.8),p+(0,0,1.75),.09,'messing',7)+rohr_(p+(-.62,0,1.75),p+(.62,0,1.75),.14,'holz',8)+[scheibe(p+(.0,.52,.05),(0,1,0),.32,'tacho',12,dichte=1.5),ringband(p+(0,.52,.05),(0,1,0),.34,.10,'messing',12)]+[dreh(p+(v*.42,.2,.86),(0,0,1),[(0,.10),(.18,.10),(.19,.02)],'messing',6) for v in(1,-1)],'BECKEN')
    s=seil([p+(-.42,.2,1.0),p+(-1.0,.45,.6),m+(.1,1.55,-.9),m+(-.2,.96,-.2)],.09,'seilstrick',6,schlauch=1,farbe=KABEL); s.K=[f.i[x] for x in('BECKEN','BECKEN','BRUST','BRUST')]; f.dazu(s,'BRUST')
    f.dazu(beutel(f.huelle(f.hz-.05,-100,.70),(.60,.95,1.15),(112,76,46),-100)+schluessel(f.huelle(f.hz-.1,-128,.60),1.5,matrix(-128)),'BECKEN')
    f.waffe(bewege(buendel(2.3,.22),(0,0,1.25)),netz='SPRENG01'); return f
NEU={'JSIWERF':werfer,'JSIBOMB':sprengmeister}; ALLE.update(NEU)
POSE_NEU={'JSIWERF':('UISMSD_STA',0),'JSIBOMB':('UIMOB02_STB',0)}; POSE.update(POSE_NEU)

# ---------------------------------------------------------------- Geschosse (Ursprung Mitte, Spitze +x)
def geschoss_teile():
    """Saegeblatt: liegt flach (Drehung macht das Spiel); Akku mit wehenden Kabeln und Funken am Pol; Dynamitbuendel"""
    A=saege((0,0,0),(0,0,1),1.75,16,.16,dichte=1.6)+[kugel((0,0,0),(.32,.32,.16),'messing',8,4)]
    B=akku((2.1,1.4,1.5),False)
    for v,f in((1,(186,36,26)),(-1,(38,60,120))): p=c((-.55,.42*v,.78)); B+=[seil([p,p+(-.4,.1*v,.40),p+(-1.2,.30*v,.25),p+(-1.9,.15*v,.55),p+(-2.6,.40*v,.30)],.09,'seilstrick',5,schlauch=1,farbe=f),*block(p+(-2.75,.42*v,.30),(.5,.20,.22),'messing',.03)]
    B+=[kugel((.71,.42,1.12),.20,'glut',7,4,farbe=(150,210,255))]
    D=bewege(buendel(2.6,.27),neig=90); D=bewege(D,(0,0,0))
    return {'JSGSAEGE':A,'JSGBATT':B,'JSGSPRENG':D}
if __name__=='__main__':
    import sys,time; from inf_bild import eins,zusammen; from terrainhd import write_png
    t=time.time(); G={}
    for q in sys.argv[3:]: G.setdefault(q.partition('=')[0].partition('@')[0],[]).append(q)
    write_png(sys.argv[1],zusammen([b for L in G.values() for b in eins(L)[0]],int(sys.argv[2]))); print('%.0f s'%(time.time()-t))
