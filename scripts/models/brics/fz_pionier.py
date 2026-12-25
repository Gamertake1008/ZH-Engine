"""JBVBAU Pionierpanzer: Raeumschild, Baggerarm mit echter Hydraulik, versetzte Kabine links, Winde hinten."""
from fz_kit import *
D0=c((1.2,-4.4,8.4)); S0=c((1.7,-4.4,10.5)); E0=c((9.4,-4.4,15.0)); W0=c((13.1,-4.4,10.5)); CURL=-52
def _o(p,o,g): q=math.radians(g); d=c((p[0]-o[0],p[2]-o[2])); return c((o[0]+d[0]*math.cos(q)-d[1]*math.sin(q),p[1],o[2]+d[0]*math.sin(q)+d[1]*math.cos(q)))
_d=e_(W0-E0); _n=c((-_d[2],0,_d[0]))      # Stiel: Laufrichtung und Aussenseite
Z={1:(c((3.9,-4.4,9.7)),c((5.6,-4.4,13.75))),2:(c((3.5,-4.4,15.35)),E0-_d*1.55+_n*.25),3:(E0+_d*1.15+_n*1.15,_o(W0+c((1.30,0,.55)),W0,CURL))}
def haltung(dreh_=0,aus=0,stiel=0,loeffel=0):
    """Winkel gegen die Ruhelage -> Bewegung aller Armknochen; Zylinder zeigen immer aufeinander"""
    ga,gb,gc=aus,aus+stiel,aus+stiel+loeffel; A=lambda p:_o(p,S0,ga); E=A(E0); B=lambda p:_o(p-E0+E,E,gb); Wn=B(W0); C=lambda p:_o(p-W0+Wn,Wn,gc); wi=lambda v:math.degrees(math.atan2(v[2],v[0]))
    O={'DREH':quat((0,0,1),dreh_),'AUSLEGER':nick(ga),'STIEL':nick(stiel),'LOEFFEL':nick(loeffel)}
    for i,(f,g,p0,p1) in {1:(lambda p:p,A,0,ga),2:(A,B,ga,gb),3:(B,C,gb,gc)}.items():
        a,b=Z[i]; d=(wi(g(b)-f(a))-wi(b-a)+180)%360-180; O[f'ROHR{i}']=nick(d-p0); O[f'STANGE{i}']=nick(d-p1)
    return {k:((0,0,0),q) for k,q in O.items()}
TAKT=[(0,0,0,0,0),(8,-10,11,8,10),(17,-62,-8,16,66),(28,-66,-41,12,72),(43,-68,-41,0,10),(52,-74,-8,-6,-10),(64,-106,-4,6,64),(71,-102,-2,8,60),(81,-9,11,8,10),(90,0,0,0,0)]
def bagger(b):
    for p,q in zip(TAKT,TAKT[1:]):
        if b<=q[0]: t=(b-p[0])/(q[0]-p[0]); t=t*t*(3-2*t); return haltung(*[x+(y-x)*t for x,y in zip(p[1:],q[1:])])
def arm():
    y=-4.4; S=[]
    # Drehkranz und Drehstuhl
    F=walze(D0,D0+(0,0,.55),2.45,'stahl',n=18)
    for i in range(12): q=i*pi/6; F+=schraube(D0+c((2.2*math.cos(q),2.2*math.sin(q),.55)),(0,0,1),.14,.12)
    T=prisma(sechseck(2.05,D0[0]+.1,y,1.1),'xy',8.95,9.5,'lack',.12,unten='')
    for v in(1,-1): T+=prisma([(-.3,9.4),(4.4,9.4),(4.5,9.9),(3.9,10.25),(2.7,10.3),(2.35,11.1),(1.7,11.3),(1.0,11.1),(-.5,10.0)],'xz',y+v*.98,y+v*1.38,'lack',.08)
    T+=bolzenachse(S0,3.0,.42)+bolzenachse(Z[1][0],3.0,.30)+prisma([(-1.0,9.4),(-.2,9.4),(.9,10.9),(.4,11.2),(-1.0,10.6)],'xz',y-.9,y+.9,'oliv',.10)+[z for v in(1,-1) for z in leitung(kurve([(-.3,y+v*.5,10.8),(.2,y+v*.48,11.7),(1.1,y+v*.45,12.0),(1.9,y+v*.40,11.5),(2.2,y+v*.36,10.8)],10),.12)]; an(T,'DREH')
    # Ausleger: geknickter Kastentraeger
    A=prisma([(1.15,10.2),(1.9,9.95),(2.45,10.4),(4.7,12.95),(6.0,13.55),(9.5,14.35),(9.95,14.8),(9.8,15.4),(9.2,15.6),(5.6,15.05),(3.3,14.35),(1.3,11.1)],'xz',y-.72,y+.72,'lack',.12,bolzen=0)
    for v in(1,-1): A+=prisma([(3.5,13.0),(4.7,13.3),(6.3,14.0),(6.2,14.7),(4.5,14.45),(3.4,13.9)],'xz',y+v*.70,y+v*.84,'oliv',.0,bolzen=1,teilung=.7)+leitung(kurve([(1.9,y+v*.45,10.9),(1.75,y+v*.45,11.95),(3.0,y+v*.45,14.15),(3.35,y+v*.52,14.5),(5.6,y+v*.5,15.25),(8.6,y+v*.5,15.75),(9.4,y+v*.5,15.9)],9),.09)+teamfeld([(6.7,y+v*.72,14.0),(8.9,y+v*.72,14.5),(8.9,y+v*.72,15.2),(6.7,y+v*.72,14.88)],(0,v,0))
    A+=block(3.1,3.95,y-.42,y-.18,14.3,15.6,'stahl',.05)+block(3.1,3.95,y+.18,y+.42,14.3,15.6,'stahl',.05)+bolzenachse(E0,2.1,.44)+bolzenachse(Z[1][1],2.75,.26)+quader(5.0,5.35,y-.60,y+.60,15.0,15.35,'bronze'); an(A,'AUSLEGER')
    # Stiel mit Hebel fuer den Zylinder oben
    q=lambda l,h:tuple((E0+_d*l+_n*h)[[0,2]]); L=np.linalg.norm(W0-E0); B=[]
    B+=prisma([q(-1.95,.0),q(-1.75,.55),q(-1.2,.65),q(.2,.85),q(2.2,.72),q(L-.3,.42),q(L+.38,.25),q(L+.38,-.30),q(L-.4,-.42),q(1.6,-.62),q(-.3,-.62),q(-1.5,-.30)],'xz',y-.52,y+.52,'lack',.10)
    for v in(1,-1): B+=prisma([q(.55,.55),q(.75,1.35),q(1.45,1.40),q(1.95,.55)],'xz',y+v*.36,y+v*.16,'stahl',.0)+prisma([q(-.7,-.5),q(-.7,.62),q(.7,.72),q(.9,-.45)],'xz',y+v*.50,y+v*.62,'oliv',0,bolzen=1,teilung=.6)
    B+=bolzenachse(W0,2.5,.34)+bolzenachse(E0-_d*1.55+_n*.25,1.5,.26)+leitung([tuple(E0+_d*a+_n*b+(0,.60,0)) for a,b in((-.2,1.0),(1.4,.55),(3.4,.35),(4.8,.25))],.08); an(B,'STIEL')
    # Tiefloeffel: Mantel, Seitenbleche, Schneide mit fuenf Zaehnen, Lagerboecke
    P=[(-.55,.10),(1.15,.35),(2.05,-.55),(2.15,-1.75),(1.35,-2.75),(.15,-3.15),(-1.35,-2.95)]; I=[(-.45,-.08),(1.05,.15),(1.83,-.62),(1.93,-1.68),(1.25,-2.55),(.15,-2.93),(-1.25,-2.75)]; o=lambda p,yy:_o(c((W0[0]+p[0],yy,W0[2]+p[1])),W0,CURL); G=[]; m=o((.6,-1.4),y)
    G.append(Stueck([[o(p,y-1.55),o(p,y+1.55)] for p in P],'lack',tuple(m),glatt=False,platten=0)); G.append(Stueck([[o(p,y-1.5),o(p,y+1.5)] for p in I],'stahl',('gegen',*m),glatt=False))
    for v in(1,-1): Q=P+[(-1.05,-1.6)]; G+=ringe([[o(p,y+v*1.42) for p in Q],[o(p,y+v*1.62) for p in Q]],'lack','stahl','lack',platten=0)+[viereck(o(P[-1],y+v*1.64),o((-.5,-3.02),y+v*1.64),o((-.55,-1.8),y+v*1.64),o((-1.05,-1.6),y+v*1.64),'schneide',tuple(o((0,0),y+v)-o((0,0),y)))]
    G+=[viereck(o(P[0],y-1.6),o(P[0],y+1.6),o(I[0],y+1.6),o(I[0],y-1.6),'kante',(-1,0,.3)),viereck(o(P[-1],y-1.6),o(P[-1],y+1.6),o(I[-1],y+1.6),o(I[-1],y-1.6),'schneide',(-1,0,.3))]+ringe([[o(p,y-1.6) for p in((-.2,-3.24),(-1.45,-3.06),(-1.45,-2.90),(-.2,-3.10))],[o(p,y+1.6) for p in((-.2,-3.24),(-1.45,-3.06),(-1.45,-2.90),(-.2,-3.10))]],'schneide','schneide','schneide')
    for i in range(5):
        t=y+(i-2)*.72; G+=ringe([[o(p,t+s*.17) for p,s in(((-1.15,-3.16),-1),((-1.15,-3.16),1),((-1.15,-2.78),1),((-1.15,-2.78),-1))],[o((-2.15,-2.98),t+s*.09) for s in(-1,1)]+[o((-2.15,-2.90),t+s*.09) for s in(1,-1)]],'schneide','schneide','schneide')
    for v in(1,-1): G+=ringe([[o(p,y+v*.62) for p in((-.5,-.05),(-.45,.42),(.25,.45),(1.0,.92),(1.55,.80),(1.7,-.1))],[o(p,y+v*.90) for p in((-.5,-.05),(-.45,.42),(.25,.45),(1.0,.92),(1.55,.80),(1.7,-.1))]],'oliv','oliv','oliv',platten=0)
    G+=bolzenachse(Z[3][1],2.1,.24); an(G,'LOEFFEL')
    Y=[]
    for v in(1,-1): Y+=zylinder(Z[1][0]+(0,v*1.18,0),Z[1][1]+(0,v*1.08,0),.36,.60,kn=('ROHR1','STANGE1'))
    Y+=zylinder(*Z[2],.38,.60,kn=('ROHR2','STANGE2'))+zylinder(*Z[3],.30,.60,kn=('ROHR3','STANGE3'))
    return F+T+A+B+G+Y
def schild():
    """gewoelbtes Raeumschild mit Rippen, Seitenblechen, Schneide; dahinter Schubarme und zwei Hubzylinder"""
    P=[(16.75,7.35),(16.15,6.2),(15.85,4.9),(15.9,3.5),(16.4,2.2),(17.25,1.25)]; Q=[(x-.38,z-.05) for x,z in P]; y=9.15; Y=np.linspace(-y,y,5); S=[]
    S+=[Stueck([[(x,t,z) for t in Y] for x,z in P],'schild',('dir',1,0,.1),dichte=1.,platten=4.6),Stueck([[(x,t,z) for t in Y] for x,z in Q],'lack',('dir',-1,0,-.1),dichte=.6)]
    S+=[Stueck([[(P[0][0],t,P[0][1]) for t in(-y,y)],[(Q[0][0],t,Q[0][1]) for t in(-y,y)]],'kante',('dir',0,0,1),glatt=False)]+ringe([[(17.15,t,1.42),(17.0,t,1.10),(18.05,t,.42),(18.10,t,.62)] for t in(-y,y)],'schneide','schneide','schneide')
    for v in(1,-1):
        R=[(16.5,7.6),(17.0,7.6),(17.35,6.6),(16.95,4.9),(17.0,3.4),(17.55,2.0),(18.0,1.0),(17.0,1.0),(15.95,2.2),(15.4,3.5),(15.4,5.0)]; S+=prisma(R,'xz',v*y,v*(y+.24),'lack',0,platten=0,bolzen=0)
        S+=[Stueck([[(x+.05,v*(y-.1),z+.02),(x+.05,v*(y-l),z+.02)] for (x,z),l in zip(P[:4],(4.6,3.7,2.6,1.4))],'warn',('dir',1,0,.1),sinn=v,breit=1.05,glatt=False)]      # Warnstreifen folgen der Woelbung
        for t in(6.7,4.4,1.8): S+=prisma([(Q[0][0],7.2),(Q[1][0]+.05,6.2),(Q[2][0]+.05,4.9),(Q[3][0]+.05,3.5),(Q[4][0]+.05,2.2),(16.3,1.6),(15.4,2.0),(15.0,3.4),(15.0,5.2),(15.7,6.8)],'xz',v*t-.14,v*t+.14,'oliv',0,platten=0)
        # Schubarm mit Lagerbock am Bug
        S+=prisma([(11.6,3.0),(12.2,2.6),(15.4,2.4),(15.6,3.6),(12.2,4.1),(11.6,3.9)],'xz',v*3.0,v*3.75,'lack',.10,platten=0)+bolzenachse((12.2,v*3.4,3.4),1.9,.38)+[t for u in(2.72,4.02) for t in prisma([(10.6,2.3),(12.5,2.7),(12.8,3.4),(12.5,4.1),(11.4,4.6),(10.4,4.6)],'xz',v*u-.13,v*u+.13,'stahl',0)]
        S+=zylinder((12.3,v*1.8,6.75),(15.45,v*1.8,5.6),.40,.60)+[t for u in(1.34,2.26) for t in prisma([(11.3,6.0),(12.9,6.0),(12.7,7.0),(12.2,7.2),(11.3,7.6)],'xz',v*u-.10,v*u+.10,'stahl',0)]+bolzenachse((12.3,v*1.8,6.75),1.3,.22)
    S+=pfosten((16.55,-y,7.55),(16.55,y,7.55),.15,'stahl',6)
    return S
def pionier():
    K={'CHASSIS':(None,(0,0,0)),'DREH':('CHASSIS',D0),'AUSLEGER':('DREH',S0),'STIEL':('AUSLEGER',E0),'LOEFFEL':('STIEL',W0),'ROHR1':('DREH',Z[1][0]),'STANGE1':('AUSLEGER',Z[1][1]),'ROHR2':('AUSLEGER',Z[2][0]),'STANGE2':('STIEL',Z[2][1]),'ROHR3':('STIEL',Z[3][0]),'STANGE3':('LOEFFEL',Z[3][1]),'SMOKE01':('CHASSIS',(-3.6,7.0,14.0))}
    S=kette(K,7.0,3.5,[(11.7,3.45,2.35),(-14.6,3.55,2.45)],[(x,2.12,2.12) for x in(8.2,4.3,.4,-3.5,-7.4,-11.3)],[(x,4.85,.5) for x in(6.2,-1.5,-9.2)],.42)
    # Wanne zwischen den Ketten, darueber der breite Kasten
    S+=prisma([(-16.9,3.4),(-15.6,1.75),(9.4,1.75),(13.2,4.3),(12.6,6.1),(-16.9,6.1)],'xz',-5.15,5.15,'lack',.18,bolzen=1,seiten={4:None})
    R=lambda x0,x1,y,f,z:[(p,q,z) for p,q in eckig(x0,x1,-y,y,f)]; S+=ringe([R(-16.9,13.4,8.6,.5,5.95),R(-16.9,13.6,8.7,.5,6.15),R(-16.9,13.4,8.7,.5,6.75),R(-16.5,9.6,8.15,.5,8.40)],'lack','dunkel','lack',kanten=(0,),bolzen=1,platten=6)
    gl=[(13.4,-8.2,6.75),(13.4,8.2,6.75),(9.6,7.65,8.40),(9.6,-7.65,8.40)]      # Bugplatte
    S+=tafel(gl,.30,.42,.15,.8,'riffel',.2)+tafel(gl,.58,.70,.15,.8,'riffel',.2)+tafel(gl,.445,.555,.25,.85,'bronze',.25,.08)
    for v in(1,-1):
        S+=setze(scheinwerfer(.58),(11.9,v*7.5,8.35))+prisma([(11.0,7.2),(12.5,7.1),(12.0,7.75),(11.2,7.75)],'xz',v*7.5-.35,v*7.5+.35,'oliv',.0)+setze(zughaken(),(12.75,v*1.0,4.9),neig=10)
        # Kettenschuerzen: sechs Platten mit gebrochenen Ecken, an Haltern
        for i in range(6):
            x=12.9-4.85*i; u=x-4.65; P=[(x,6.45),(x,4.3 if i else 5.1),(x-.7 if i else x-1.6,3.55),(u+.7,3.55),(u,4.3),(u,6.45)]; te=i in(1,2,4); Q=prisma(P,'xz',v*8.72,v*9.0,'lack',.07,bolzen=1,platten=0,teilung=1.7); S+=zier(Q) if i in(0,3,5) else Q
            if te: S+=teamfeld([(x-.75,v*9.0,6.0),(x-.75,v*9.0,4.5),(x-1.2,v*9.0,4.0),(u+1.2,v*9.0,4.0),(u+.75,v*9.0,4.5),(u+.75,v*9.0,6.0)],(0,v,0),.04)
            for t in(x-.9,u+.9): S+=block(t-.22,t+.22,v*8.6,v*9.10,6.35,6.75,'stahl',.05)
        S+=setze(schmutzfaenger(3.3,2.6),(-17.05,v*7.0,6.0))
    # Kabine links: Sockel, Fensterband, Dach
    H=lambda x0,x1,y0,y1,f,g,z:[(x0,y0,z),(x1-g,y0,z),(x1,y0+g,z),(x1,y1-f,z),(x1-f,y1,z),(x0+f*.6,y1,z),(x0,y1-f*.6,z)]
    r0,r1,r2,r3_=H(.6,9.5,.5,8.05,1.7,.9,8.35),H(.6,9.7,.5,8.15,1.7,.9,10.3),H(1.1,8.3,1.0,7.45,1.35,.8,13.0),H(1.4,7.8,1.3,7.1,1.2,.7,13.45); S+=ringe([r0,r1,r2,r3_],'lack',None,'lack',kanten=(2,),platten=4.2,bolzen=1)
    f=lambda i,a=r1,b=r2:[a[i],a[(i+1)%7],b[(i+1)%7],b[i]]; g=lambda i:f(i,r0,r1)
    S+=tafel(f(2),.05,.48,.16,.86,'oliv',.28,.16,'glas')+tafel(f(2),.52,.95,.16,.86,'oliv',.28,.16,'glas')+tafel(f(3),.12,.88,.16,.86,'oliv',.28,.16,'glas')+tafel(f(1),.10,.90,.20,.86,'oliv',.2,.14,'glas')+tafel(f(4),.10,.44,.18,.84,'oliv',.28,.16,'glas')+tafel(f(4),.62,.90,.40,.82,'oliv',.22,.14,'glas')+tafel(f(0),.45,.85,.20,.84,'oliv',.28,.16,'glas')+tafel(f(6),.25,.75,.25,.80,'oliv',.25,.14,'glas')
    for i,a,b in((2,.02,.98),(3,.05,.95),(4,.06,.48)):      # Blendschutz ueber den Scheiben
        q=f(i); S+=ringe([[punkt(q,a,.90,-.05),punkt(q,b,.90,-.05),punkt(q,b,.99,-.05),punkt(q,a,.99,-.05)],[punkt(q,a+.02,.88,.62),punkt(q,b-.02,.88,.62),punkt(q,b-.02,.92,.62),punkt(q,a+.02,.92,.62)]],'oliv',None,'kante')
    t=[r0[4],r0[5],r2[5],r2[4]]; S+=tafel(t,.50,.56,.02,.92,'stahl',0,.06)+[z for v in(.18,.44) for z in tafel(t,.90,.98,v-.03,v+.03,'stahl',0,.22)]+griff(punkt(t,.62,.30),punkt(t,.62,.46),(0,1,.1))+teamfeld([punkt(g(4),.10,.20),punkt(g(4),.47,.20),punkt(g(4),.47,.82),punkt(g(4),.10,.82)],(0,1,0),.04)+teamfeld([punkt(g(2),.08,.22),punkt(g(2),.92,.22),punkt(g(2),.92,.80),punkt(g(2),.08,.80)],(1,0,0),.04)
    S+=quader(3.0,7.6,8.1,8.95,8.0,8.2,'riffel')+griff((9.3,8.05,9.0),(8.0,8.15,10.1),(.5,1,0))      # Trittbrett
    # Dach: Luke in Spielerfarbe, Leuchte, Scheinwerferleiste, Winkelspiegel, Nebelbecher
    S+=setze(luke(1.75,team=True),(4.0,3.6,13.42))+setze(rundumleuchte(.48),(2.35,6.3,13.42))+quader(7.2,7.5,1.8,6.2,13.42,13.72,'stahl')+[z for y in(2.2,3.55,4.9,6.0)[:3] for z in setze(scheinwerfer(.40,False),(7.45,y+.1,14.25))]+[z for y,a in((5.6,0),(6.4,55)) for z in setze(winkelspiegel(.95),(6.4,y,13.44),a)]+setze(nebelwerfer(3),(1.9,1.9,13.44),180)+setze(antenne(7.4,10),(1.5,4.2,13.2))
    # Deck zwischen Kabine und Arm: Trittbleche, Zurroesen, Kabelkanal, Klappe
    for x in(4.6,7.6): S+=block(x-1.35,x+1.35,-1.75,-.05,8.36,8.46,'riffel',.04)
    S+=block(-2.9,.2,-1.0,.2,8.38,8.86,'oliv',.10)+leitung([(-3.2,-.4,9.3),(-2.6,-.4,9.3),(-2.3,-.4,8.8)],.14)+leitung([(-3.3,-2.2,8.9),(-2.6,-2.2,8.62),(-.9,-3.0,8.55),(-.6,-3.3,8.6)],.13)+leitung([(-3.3,-1.8,8.9),(-2.5,-1.8,8.62),(-.7,-2.5,8.55),(-.2,-3.0,8.6)],.13)
    for x,yy in((9.0,-7.0),(9.0,-1.0),(-2.0,-7.4),(-16.0,-7.6),(-16.0,7.9),(0.,7.7)): S+=leitung([(x-.32,yy,8.38),(x-.28,yy,8.75),(x+.28,yy,8.75),(x+.32,yy,8.38)],.09,'blank',5)
    S+=tafel([(9.6,-8.0,8.40),(9.6,-6.0,8.40),(6.4,-6.0,8.40),(6.4,-8.0,8.40)],.06,.94,.05,.95,'oliv',.4,.14,bolzen=1,teilung=.9)
    # Motorraum hinter Kabine und Arm
    M=[(-15.6,-3.6),(-4.2,-3.6),(-3.2,-2.6),(-3.2,7.0),(-4.0,7.8),(-15.6,7.8),(-16.2,7.0),(-16.2,-2.8)]; S+=prisma(M,'xy',8.35,10.15,'lack',.22,unten='',bolzen=1,platten=5)
    for x in(-13.7,-10.7): S+=ringe([[(p,q,z) for p,q in eckig(x-1.25,x+1.25,3.4,7.2,.4)] for z in(10.1,10.4)],'oliv',None,'lamellen',teil=.55)+ringe([[(p,q,z) for p,q in eckig(x-1.25,x+1.25,-3.0,1.0,.4)] for z in(10.1,10.4)],'oliv',None,'lamellen',teil=.55)
    S+=ringe([[(x,7.82,8.9),(x-3.4,7.82,8.9),(x-3.4,7.82,9.9),(x,7.82,9.9)] for x in(-5.4,)]+[[(x,7.98,8.9),(x-3.4,7.98,8.9),(x-3.4,7.98,9.9),(x,7.98,9.9)] for x in(-5.4,)],'oliv',None,'lamellen',teil=.34)
    S+=setze(luke(1.95,team=True),(-6.3,1.9,10.12),90)+prisma(sechseck(1.05,-12.2,2.2),'xy',10.1,10.75,'oliv',.12,unten='')+[scheibe((-12.2,2.2,10.77),(0,0,1),.80,'gitter',12)]
    S+=setze(auspuff(3.9,.46),(-3.6+1.0,7.0-.0,10.0),0)+prisma(sechseck(.9,-2.6,7.0),'xy',8.35,10.05,'stahl',.08,unten='')
    S+=rohrgelaender([(-15.8,7.3,10.1),(-15.8,-2.9,10.1)],1.3)
    # rechte Laengsseite: Staukaesten, Hydraulikhammer, Werkzeug
    S+=setze(kiste(4.2,3.0,1.9),(-13.9,-6.1,8.38),180)+setze(kiste(3.4,3.0,1.6,'oliv'),(-9.9,-6.1,8.38),180)
    ham=[z for q in(walze((-7.6,-6.4,9.35),(-3.6,-6.4,9.35),.72,'oliv',n=10),walze((-3.6,-6.4,9.35),(-1.9,-6.4,9.35),.36,'blank',n=8),block(-8.3,-7.5,-7.1,-5.7,8.7,10.0,'stahl',.08,unten='stahl'),prisma(rechteck(-7.2,-6.4,-7.3,-5.5),'xy',8.38,8.8,'stahl',.05,unten=''),prisma(rechteck(-4.6,-3.8,-7.3,-5.5),'xy',8.38,8.8,'stahl',.05,unten='')) for z in q]; S+=ham+[z for x in(-6.8,-4.2) for z in leitung([(x,-7.3,8.8),(x,-7.2,9.9),(x,-6.4,10.16),(x,-5.6,9.9),(x,-5.5,8.8)],.09,'gummi',4)]
    S+=setze(spaten(4.4),(-1.0+.2,.0-1.4,8.40),90)
    S+=zier(setze(kettenglieder(4,2.2),(7.4,-8.0,7.55),180,roll=-16))
    S+=zier(seilzug([(11.6,-6.0,8.05),(8.0,-6.9,8.55),(4.5,-7.6,8.55),(-1.0,-7.75,8.55)],.14))
    # Heck: Seilwinde zwischen Wangen, Kanister, Kaesten, Anhaengerkupplung, Rueckleuchten
    for v in(1,-1): S+=prisma([(-16.8,4.2),(-18.0,4.6),(-18.5,5.6),(-18.3,7.2),(-17.4,7.8),(-16.8,7.8)],'xz',v*2.55-.16,v*2.55+.16,'lack',.05,platten=0)+[scheibe((-17.55,v*2.2,6.0),(0,-v,0),1.35,'stahl',14)]+[scheibe((-17.55,v*2.15,6.0),(0,v,0),1.35,'stahl',14)]+walze((-17.55,v*2.7,6.0),(-17.55,v*3.25,6.0),.55,'oliv',n=6)
    S+=[dreh((-17.55,-2.2,6.0),(0,1,0),[(0,1.02),(4.4,1.02)],'seil',14)]+quader(-18.35,-18.0,-2.5,2.5,4.45,4.75,'stahl')+[z for y in(-.35,.35) for z in pfosten((-18.4,y,4.7),(-18.4,y,5.5),.13,'blank',6)]+leitung([(-17.5,0,4.98),(-18.2,0,5.05),(-18.5,0,5.0),(-18.55,0,4.2)],.12,'seil',5)+leitung(kurve([(-18.55,0,4.2),(-18.75,0,3.7),(-18.5,0,3.3),(-18.2,0,3.6)],7),.14,'blank',6,True)
    for v in(1,-1):
        S+=block(-17.15,-16.8,v*3.5,v*4.4,6.9,7.7,'stahl',.05,unten='stahl')+[viereck((-17.17,v*3.6,7.0),(-17.17,v*4.3,7.0),(-17.17,v*4.3,7.6),(-17.17,v*3.6,7.6),'rotlicht',(-1,0,0))]
        S+=setze(zughaken(),(-16.85,v*3.4,3.7),180)
    S+=zier(setze(kanisterhalter(3),(-17.75,6.2,6.55),180))+block(-18.4,-16.8,4.6,7.8,6.35,6.6,'stahl',.05,unten='stahl')+setze(kiste(3.0,1.5,1.7),(-17.65,-6.2,6.5),90+90)+block(-18.4,-16.8,-7.8,-4.6,6.3,6.52,'stahl',.05,unten='stahl')
    S+=arm()+schild()
    return S,K,{'A':(91,bagger)},{}
def wrack(S,K):
    """ausgebrannt: Arm auf den Bug gestuerzt, Anbauten und eine Kette fort, Luken offen"""
    S=[s for s in S if not s.k.get('zier') and s.knochen!='TREADSL01' and s.stil!='orange']; S=pose(S,K,haltung(11,-7,-8,22))
    return beule(ohne_glas(S),5,1.1,2.5)
