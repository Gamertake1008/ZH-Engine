"""JBFHELI Transporthubschrauber: bulliger kantiger Rumpf mit Heckrampe, zwei gegenlaeufige Rotoren uebereinander, Doppelleitwerk, Radfahrwerk, Lasthaken."""
from fz_luft import *
W=(1,-1); MX=.6; ZU,ZO=12.7,15.1; RR=17.0
def ring(x,zb,zu,zo,zt,b,w_,t): return [(x,-b,zb),(x,b,zb),(x,w_,zu),(x,w_,zo),(x,t,zt),(x,-t,zt),(x,-w_,zo),(x,-w_,zu)]
def rumpf():
    R=[ring(14.2,3.0,3.4,4.3,4.7,.8,1.4,.9),ring(12.4,2.0,2.7,4.9,5.4,1.6,2.7,1.7),ring(8.6,1.7,2.5,7.0,8.3,2.3,3.6,2.4),ring(-6.5,1.7,2.5,7.0,8.3,2.3,3.6,2.4),ring(-12.6,5.0,5.4,7.1,8.1,1.7,2.4,1.6),ring(-15.8,6.3,6.5,7.3,7.8,.8,1.1,.8)]
    S=ringe(R,'lack','oliv','lack',{0:'hell'},platten=3.4,bolzen=1,teilung=1.); X=lambda v,a,b:(a,b) if v>0 else (1-b,1-a)
    # Cockpit: Frontscheiben, Eckscheiben, Seitenfenster, Bodenfenster
    f=flaeche(R,1,4); f=[f[1],f[0],f[3],f[2]] if np.cross(c(f[1])-c(f[0]),c(f[3])-c(f[0]))[2]<0 else f
    S+=tafel(f,.03,.48,.10,.90,'oliv',.28,.13,'glas')+tafel(f,.52,.97,.10,.90,'oliv',.28,.13,'glas')
    q=flaeche(R,0,4); q=[q[1],q[0],q[3],q[2]] if np.cross(c(q[1])-c(q[0]),c(q[3])-c(q[0]))[2]<0 else q; S+=tafel(q,.16,.84,.2,.85,'oliv',.2,.10,'gitter')
    for v in W:
        for i,g in((3 if v>0 else 5,(.10,.90,.10,.88)),(2 if v>0 else 6,(.14,.86,.44,.94))):
            q=[c(p) for p in flaeche(R,1,i)]; n=np.cross(q[1]-q[0],q[3]-q[0]); q=q if n@c((.3,v,.2))>0 else [q[1],q[0],q[3],q[2]]; S+=tafel(q,*g,'oliv',.28,.13,'glas')
        w_=lambda x0,x1,z0,z1:[(x1,v*3.6,z0),(x0,v*3.6,z0),(x0,v*3.6,z1),(x1,v*3.6,z1)] if v>0 else [(x0,v*3.6,z0),(x1,v*3.6,z0),(x1,v*3.6,z1),(x0,v*3.6,z1)]
        # Schiebetuer mit Laufschienen, Farbfeld, Fenster, Griff; vorn Einstieg der Besatzung
        d=w_(2.4,6.6,2.55,6.9); S+=tafel(d,0,1,0,1,'lack',.35,.22,bolzen=1,platten=0); p=[punkt(d,a,b,.22) for a,b in((0,0),(1,0),(1,1),(0,1))]; S+=tafel(p,.20,.80,.56,.90,'oliv',.3,.12,'glas')+teamfeld([punkt(p,a,b) for a,b in((.12,.10),(.88,.10),(.88,.46),(.12,.46))],(0,v,0),.05)+griff(punkt(p,*(X(v,.88,.94)[:1]),.50),punkt(p,X(v,.88,.94)[0],.66),(0,v,0),.2)
        for z in(2.45,6.98): S+=block(-1.4,6.9,v*3.55,v*3.82,z-.10,z+.10,'stahl',.03,unten='stahl')
        d=w_(7.0,8.5,2.7,6.6); S+=tafel(d,0,1,0,1,'lack',.3,.10,bolzen=1,platten=0)+tafel(d,.18,.82,.55,.90,'oliv',.2,.2,'glas')+quader(7.1,8.4,v*3.3,v*4.2,2.0,2.14,'riffel')+[t for x in(7.2,8.3) for t in pfosten((x,v*4.0,2.1),(x,v*3.3,2.7),.06,'stahl',5)]+leitung([(8.8,v*3.5,6.2),(9.3,v*4.3,6.4),(9.3,v*4.3,7.2)],.06,'stahl',5)+block(9.2,9.38,v*4.05,v*4.6,6.3,7.4,'oliv',.05,unten='oliv')
        # sechseckige Kabinenfenster, Rippen, Bronzestreifen
        for x in(.6,-1.8,-4.2):
            H=lambda r,h:[(x+r*math.cos(a),v*(3.6+h),5.5+r*math.sin(a)) for a in np.radians(60*np.arange(6))]; S+=ringe([H(.78,-.02),H(.78,.16),H(.60,.16),H(.60,.07)],'oliv',None,'glas',kanten=(1,))
        S+=ringe([[(-6.4,v*(3.6+h),4.05),(2.2,v*(3.6+h),4.05),(2.2,v*(3.6+h),4.25),(-6.4,v*(3.6+h),4.25)] for h in(-.05,.07)],'bronze',None,'bronze')
        for x in(1.8,-.6,-3.0,-5.6): S+=block(x-.10,x+.10,v*3.5,v*3.70,4.3,7.0,'lack',.03,platten=0)
        # Ausleger mit Tank und Hauptfahrwerk
        P=[(-8.0,2.3),(-7.4,1.55),(.4,1.55),(1.8,2.3),(1.3,3.5),(.2,3.95),(-7.0,3.95),(-8.0,3.4)]; S+=prisma(P,'xz',v*3.4,v*5.3,'lack',.26,bolzen=1,platten=3)+teamfeld([(1.0,v*5.3,2.5),(-3.0,v*5.3,2.5),(-3.0,v*5.3,3.4),(.7,v*5.3,3.4)],(0,v,0),.05)+prisma(sechseck(.38,-5.8,v*4.4),'xy',3.9,4.1,'stahl',.05,unten='')+ringe([[(p,v*q,z) for p,q in eckig(-3.6,-.6,3.8,5.0,.2)] for z in(3.92,4.06)],'riffel',None,'riffel')
        g=len(S); S+=quader(-6.6,-3.2,v*3.7,v*5.0,1.50,1.60,'schwarz')+federbein((-4.6,v*4.3,1.7),(-4.9,v*4.3,1.05),.24,False)+flugrad((-4.9,v*4.75,1.05),1.05,.62)+flugrad((-4.9,v*3.85,1.05),1.05,.62); marke(S[g:],'weg')
        S+=setze(scheinwerfer(.26,False),(1.6,v*4.4,2.75))
    # Bugrad, Landelicht, Drahtabweiser, Fuehler, Suchkopf unter dem Bug
    g=len(S); S+=quader(8.2,10.8,-.7,.7,1.68,1.80,'schwarz')+federbein((9.6,0,1.9),(9.9,0,.75),.20)+[t for v in W for t in flugrad((9.9,v*.48,.75),.75,.42)]; marke(S[g:],'weg')
    S+=walze((12.9,0,2.5),(12.9,0,2.05),.42,'stahl',n=10)+kugel((12.9,0,1.75),.52,'hell',10,7)+[scheibe((13.38,y,1.72),(1,0,0),r,'glas',10) for y,r in((.14,.22),(-.24,.13))]
    S+=prisma([(12.2,5.4),(13.0,5.2),(12.6,6.5),(12.4,6.5)],'xz',-.05,.05,'stahl',0)+[t for v in W for t in pfosten((14.0,v*.8,3.9),(15.6,v*.9,3.9),.05,'blank',5)]+[t for v in W for t in pfosten(punkt(f,.42 if v>0 else .58,.04,.16),punkt(f,.30 if v>0 else .70,.70,.16),.05,'schwarz',4)]
    # Lasthaken mit Rahmen unter dem Boden
    g=len(S); S+=[t for v in W for t in pfosten((1.8,v*.9,1.75),(MX,0,1.15),.08,'stahl',5)+pfosten((-.6,v*.9,1.75),(MX,0,1.15),.08,'stahl',5)]+walze((MX,-.25,1.12),(MX,.25,1.12),.20,'stahl',n=8)+leitung(kurve([(MX,0,1.0),(MX,0,.78),(MX+.24,0,.55),(MX,0,.32),(MX-.26,0,.50)],10),.10,'orange',6,True); marke(S[g:],'weg')
    # Heckrampe mit Rippen, Scharnier und zwei Zylindern
    r=[(-12.35,1.62,4.88),(-12.35,-1.62,4.88),(-6.7,-2.2,1.80),(-6.7,2.2,1.80)]; r=[c(p) for p in r]; n=np.cross(r[1]-r[0],r[3]-r[0]); r=r if n[2]<0 else [r[1],r[0],r[3],r[2]]
    S+=tafel(r,.01,.99,.01,.99,'stahl',.3,.12)+tafel(r,.06,.94,.04,.96,'lack',.35,.28,platten=0,bolzen=1); p=[punkt(r,a,b,.28) for a,b in((.06,.04),(.94,.04),(.94,.96),(.06,.96))]; S+=[t for b in(.16,.32,.68,.84) for t in tafel(p,.10,.90,b-.025,b+.025,'oliv',0,.12)]+teamfeld([punkt(p,a,b) for a,b in((.2,.38),(.8,.38),(.8,.62),(.2,.62))],(-.5,0,-1),.06)+walze((-6.5,-2.1,1.75),(-6.5,2.1,1.75),.20,'stahl',n=8)
    for v in W: S+=zylinder((-7.4,v*2.95,3.4),(-10.6,v*2.25,4.9),.15,.55)
    return S
def leitwerk():
    S=[]; P=[((-12.9,0,7.45),(-15.9,0,7.45),.20),((-13.4,5.3,7.45),(-15.6,5.3,7.45),.14)]
    for v in W:
        Q=[((a[0],v*a[1],a[2]),(b[0],v*b[1],b[2]),d) for a,b,d in P]; S+=fluegel(Q,(0,0,1),platten=2.4,bolzen=1)+felder(Q,(0,0,1),0,.05,.95,.46,.92)
        n=(0,v,0); y=v*5.35; L=[((-13.6,y,5.6),(-15.4,y,5.6),.10),((-12.9,y,7.4),(-15.9,y,7.4),.20),((-14.6,y,10.7),(-16.6,y,10.7),.11)]; S+=fluegel(L,n,unten='lack',platten=2.2,bolzen=1)
        for s in W: S+=felder(L,n,1,.04,.96,.12,.92,s)
        S+=block(-16.6,-14.5,y-.10,y+.10,10.66,10.90,'oliv',.05,unten='oliv')+kugel((-16.65,y,10.78),.12,'rotlicht' if v>0 else 'orange',6,4)+pfosten((-14.0,v*1.5,6.8),(-14.4,v*4.0,7.35),.10,'stahl',6)
    S+=setze(antenne(4.6,20),(-11.2,.0,8.2))+prisma([(-9.4,8.2),(-7.9,8.2),(-8.6,9.3),(-9.2,9.3)],'xz',-.05,.05,'dunkelgruen',0)
    return S
def triebwerke():
    S=[]
    for v in W:
        H=lambda x,a,b,z0,z1,f:[(x,v*q,z) for q,z in eckig(a,b,z0,z1,f)]; R=[H(5.6,.75,2.30,8.15,9.65,.42),H(5.0,.62,2.45,8.05,9.85,.45),H(-1.0,.62,2.45,8.05,9.95,.45),H(-3.0,.80,2.25,8.1,9.55,.45)]
        S+=ringe(R,'lack','dunkel','lack',platten=2.6,bolzen=1)+[dreh((5.62,v*1.52,8.9),(1,0,0),[(0,.62),(.42,.70),(.5,.62)],'stahl',12),dreh((5.6,v*1.52,8.9),(1,0,0),[(.50,.62),(.1,.50)],'dunkel',12,ref='innen'),scheibe((5.72,v*1.52,8.9),(1,0,0),.56,'gitter',12),dreh((5.7,v*1.52,8.9),(1,0,0),[(0,.24),(.35,.20),(.6,.02)],'stahl',8)]
        S+=leitung([(-2.6,v*1.6,8.9),(-3.4,v*1.9,8.95),(-4.0,v*2.6,9.05),(-4.3,v*3.3,9.15)],.52,'russ',10)+[scheibe((-4.31,v*3.33,9.155),(-.35,v,.1),.44,'schwarz',10)]
        S+=teamfeld([(4.4,v*1.0,9.85),(4.4,v*2.05,9.85),(1.0,v*2.05,9.90),(1.0,v*1.0,9.90)],(0,0,1),.08)+ringe([[(p,v*q,z) for p,q in eckig(-.9,.6,1.0,2.05,.2)] for z in(9.9,10.05)],'oliv',None,'lamellen',teil=.3)
        for x in(3.4,1.2): S+=tafel([(x+.9,v*2.45,8.55),(x-.9,v*2.45,8.55),(x-.9,v*2.45,9.4),(x+.9,v*2.45,9.4)] if v>0 else [(x-.9,v*2.45,8.55),(x+.9,v*2.45,8.55),(x+.9,v*2.45,9.4),(x-.9,v*2.45,9.4)],.05,.95,.05,.95,'lamellen' if x<2 else 'oliv',.15,.06,platten=0)
        S+=[t for x in(7.6,6.6) for t in leitung([(x,v*1.6,8.25),(x,v*1.6,8.6),(x-.5,v*1.6,8.6),(x-.5,v*1.6,8.25)],.06,'stahl',4)]
        # Seilwinde ueber der Tuer
        S+=block(2.6,6.9,v*3.3,v*4.35,7.25,7.45,'stahl',.05,unten='stahl')+walze((4.2,v*3.95,7.75),(5.4,v*3.95,7.75),.30,'seil',n=10)+[t for x in(4.1,5.4) for t in quader(x,x+.12,v*3.6,v*4.3,7.4,8.1,'oliv')]+[t for x in(2.9,6.6) for t in walze((x,v*4.2,7.05),(x,v*4.2,7.25),.13,'stahl',n=7)]+pfosten((3.0,v*3.4,7.3),(3.0,v*2.8,8.1),.09,'stahl',5)+pfosten((6.5,v*3.4,7.3),(6.5,v*2.8,8.1),.09,'stahl',5)
    # Rueckendeck: Getriebehaube, Farbfeld, Klappen
    S+=prisma([(-6.0,8.2),(4.4,8.2),(3.4,10.1),(1.8,10.7),(-.8,10.7),(-3.4,9.9)],'xz',-.66,.66,'lack',.14,platten=3,bolzen=1)+teamfeld([(-4.2,-1.9,8.3),(-4.2,1.9,8.3),(-6.4,2.0,8.3),(-6.4,-2.0,8.3)],(0,0,1),.06)+teamfeld([(8.2,-1.9,8.3),(8.2,1.9,8.3),(6.9,1.9,8.3),(6.9,-1.9,8.3)][::-1],(0,0,1),.06)
    S+=setze(luke(.62),(-8.0,.95,8.22))+teamfeld([(-9.6,-1.5,8.20),(-9.6,-.5,8.20),(-7.0,-.5,8.31),(-7.0,-1.8,8.31)],(0,0,1),.08)
    # feststehender Mast mit Taumelscheiben und Steuerstangen
    S+=[dreh((MX,0,10.5),(0,0,1),[(0,1.05),(.35,.95),(.8,.62),(1.6,.42),(5.0,.32)],'stahl',12)]
    return S
def rotoren():
    S=[]
    for kn,z,d,o in(('PROPELLER01',ZO,1,0.),('PROPELLER02',ZU,-1,pi/3)):
        N=[dreh((MX,0,z-.38),(0,0,1),[(0,.70),(.12,.95),(.55,.95),(.75,.60)],'stahl',12)]+prisma(sechseck(1.12,MX,0),'xy',z-.14,z+.16,'oliv',.05,unten='oliv')+[dreh((MX,0,z-1.15),(0,0,1),[(0,.72),(.16,.86),(.32,.72)],'blank',12)]
        for i in range(3): q=o+2*pi*i/3; e=c((math.cos(q+.35),math.sin(q+.35),0)); N+=pfosten(c((MX,0,z-1.0))+e*.74,c((MX,0,z-.02))+e*1.0,.07,'blank',5)
        if kn[-1]=='1': N+=[dreh((MX,0,z+.36),(0,0,1),[(0,.60),(.3,.50),(.55,.05)],'oliv',10)]
        S+=an(N,kn)
        for i in range(3): S+=blatt((MX,0,z),RR,o+2*pi*i/3,d,kn)
    return S
def lauf(i): t=i/20*360; return {'PROPELLER01':((0,0,0),quat((0,0,1),t)),'PROPELLER02':((0,0,0),quat((0,0,1),-t))}
def heli():
    K={'CHASSIS':(None,(0,0,0)),'PROPELLER01':('CHASSIS',(MX,0,ZO)),'PROPS01':('PROPELLER01',(MX,0,ZO+.22)),'PROPELLER02':('CHASSIS',(MX,0,ZU)),'PROPS02':('PROPELLER02',(MX,0,ZU+.22)),'SMOKE01':('CHASSIS',(-2.6,1.6,9.9)),'SMOKE02':('CHASSIS',(-9.,0,8.2))}
    for i,v in((1,1),(2,-1)): K[f'ENGINE{i:02}']=('CHASSIS',(-4.4,v*3.4,9.2)); K[f'EXHAUST{i:02}']=('CHASSIS',(-4.4,v*3.4,9.2))
    for i,(x,v) in enumerate(((6.6,1),(2.9,1),(6.6,-1),(2.9,-1)),1): K[f'ROPESTART{i:02}']=('CHASSIS',(x,v*4.2,7.0)); K[f'ROPEEND{i:02}']=('CHASSIS',(x,v*4.2,-10.5))
    for n in('','01'): K['EXITSTART'+n]=('CHASSIS',(-8.0,0,2.2)); K['EXITEND'+n]=('CHASSIS',(-25.0,0,0))
    for n,v in(('02',1),('03',-1)): K['EXITSTART'+n]=('CHASSIS',(4.5,v*3.0,2.6)); K['EXITEND'+n]=('CHASSIS',(4.5,v*10.5,0))
    S=haut(rumpf()+leitwerk()+triebwerke()+rotoren()); return S,K,{'A':(21,lauf)},{}
def wrack(S,K):
    """abgestuerzt: ohne Fahrwerk schraeg auf Bauch und Ausleger, Rotorblaetter bis auf Stummel weg, Heck abgeknickt"""
    O=[s for s in S if not(s.knochen in('PROPELLER01','PROPELLER02') and np.hypot(s.P[...,0]-MX,s.P[...,1]).max()>6.5) and s.k.get('gruppe')!='weg']; r=rx(11)
    for s in O: x=s.P[...,0:1]; s.P=s.P+np.clip(-10-x,0,7)*c((0,.10,-.20))
    bewege(O,r@ry(-1.5)); lo=np.percentile(np.concatenate([s.P.reshape(-1,3)[:,2] for s in O]),6)
    for s in O: s.P=s.P-c((0,0,lo)); s.P=np.concatenate([s.P[...,:2],np.maximum(s.P[...,2:],.02)],-1)
    beule(O,23,.8,.8); return ohne_glas(O)
