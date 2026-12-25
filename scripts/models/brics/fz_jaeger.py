"""JBFJAEG Mehrzweckjaeger: zwei weit getrennte Triebwerkskaesten mit sechseckigen Einlaeufen, Entenfluegel, Pfeilfluegel mit Saegezahn, zwei schraege Leitwerke."""
from fz_luft import *
EY,EZ=2.25,3.25; DX=-10.9; W=(1,-1)
def rumpf():
    R=[schnitt(14.2,.10,3.28,.16,3.42,.10,3.56),schnitt(12.4,.42,2.98,.72,3.40,.36,3.98),schnitt(9.8,.62,2.62,1.08,3.40,.58,4.42),schnitt(6.6,.80,2.42,1.30,3.42,.74,4.78),schnitt(3.6,1.0,2.32,1.45,3.45,.92,5.02),schnitt(-1.5,1.1,2.30,1.45,3.45,.98,4.92),schnitt(-7.5,.95,2.55,1.25,3.40,.72,4.45),schnitt(-11.4,.50,2.95,.70,3.40,.36,4.05),schnitt(-12.8,.22,3.15,.32,3.42,.20,3.75)]
    S=ringe(R[:3],'dunkelgruen','oliv',None,platten=0)+ringe(R[2:],'lack',None,'stahl',{0:'hell',1:'hell',5:'hell'},platten=3.6,bolzen=1,teilung=1.4)
    S+=ringe([schnitt(9.95,.64,2.60,1.11,3.40,.60,4.45),schnitt(9.65,.66,2.57,1.13,3.40,.62,4.49)],'bronze','bronze','bronze')
    S+=pfosten((14.1,0,3.42),(15.6,0,3.42),.07,'blank',6)+pfosten((14.1,0,3.42),(14.7,0,3.42),.13,'stahl',6)
    # Kanzel: kantige Scheiben zwischen Rahmen, dahinter der Ruecken mit Farbfeld
    G=[[(x,-w_,zb),(x,-t,zt-.18),(x,-t*.45,zt),(x,t*.45,zt),(x,t,zt-.18),(x,w_,zb)] for x,w_,zb,t,zt in((10.1,.34,4.36,.10,4.46),(8.3,.72,4.50,.46,5.42),(6.3,.80,4.72,.56,5.78),(4.0,.84,4.92,.50,5.62))]; S+=ringe(G,'glas',None,'stahl',seiten={5:None})
    for x,w_,zb,t,zt in((8.3,.72,4.50,.46,5.42),(6.35,.80,4.72,.56,5.78),(4.0,.84,4.92,.50,5.62)): S+=leitung([(x,-w_-.02,zb-.05),(x,-t-.03,zt-.16),(x,-t*.45,zt+.03),(x,t*.45,zt+.03),(x,t+.03,zt-.16),(x,w_+.02,zb-.05)],.085,'oliv',5)
    for v in W: S+=leitung([(10.1,v*.36,4.36),(8.3,v*.74,4.50),(6.3,v*.82,4.72),(4.0,v*.86,4.92)],.085,'oliv',5)
    B=[[(x,-w_,zb),(x,-t,zt),(x,t,zt),(x,w_,zb)] for x,w_,zb,t,zt in((4.0,.86,4.85,.48,5.60),(1.0,.84,4.85,.44,5.50),(-4.5,.66,4.60,.30,5.02),(-7.4,.40,4.40,.14,4.52))]; S+=ringe(B,'lack',None,None,seiten={3:None},platten=2.6)
    S+=teamfeld([(3.6,-.40,5.60),(1.0,-.38,5.51),(-4.3,-.26,5.04),(-4.3,.26,5.04),(1.0,.38,5.51),(3.6,.40,5.60)][::-1],(.05,0,1),.10)
    # Suchkopf, Fuehler, Antennen, Kanone rechts, Tankluke
    S+=kugel((10.7,.0,4.34),.27,'glas',8,5)+prisma([(10.3,4.2),(10.9,4.1),(10.9,4.3),(10.3,4.45)],'xz',-.22,.22,'stahl',0)+prisma([(-.6,5.3),(.5,5.35),(-.1,6.15),(-.6,6.15)],'xz',-.05,.05,'dunkelgruen',0)+prisma([(-3.0,2.3),(-2.0,2.3),(-2.5,1.75),(-3.0,1.75)],'xz',-.05,.05,'dunkelgruen',0)
    for v in W:
        S+=pfosten((11.4,v*.80,3.30),(11.9,v*1.12,3.28),.045,'stahl',4)+pfosten((8.9,v*1.12,3.75),(9.4,v*1.30,3.78),.04,'stahl',4)
        q=[(8.7,v*1.12,3.42),(5.6,v*1.33,3.42),(5.6,v*.86,4.62),(8.7,v*.66,4.46)]; q=q if v>0 else [q[1],q[0],q[3],q[2]]; X=lambda a,b:(a,b) if v>0 else (1-b,1-a)
        S+=tafel(q,*X(.06,.40),.16,.80,'lack',.18,.05,bolzen=1,teilung=.6,platten=0)+tafel(q,*X(.60,.70),.10,.90,'oliv',0,.06)
    S+=block(5.4,8.6,-1.42,-1.0,2.95,3.30,'oliv',.08,unten='oliv')+rohr((8.55,-1.21,3.13),[(0,.11),(.5,.10)],'stahl',7)
    g=len(S)      # ab hier Fahrwerk
    # Bugfahrwerk mit Klappen und Landescheinwerfer
    S+=prisma(rechteck(6.4,9.0,-.45,.45),'xy',2.38,2.62,'schwarz',0,unten='schwarz')+federbein((7.7,0,2.55),(8.05,0,.62),.17)+pfosten((7.0,0,2.4),(7.85,0,1.5),.09,'stahl',5)+setze(scheinwerfer(.17,False),(8.1,0,1.65))
    for v in W: S+=flugrad((8.05,v*.32,.55),.55,.34)+ringe([[(6.5,v*.50,2.50),(8.9,v*.50,2.55),(8.7,v*.72,1.62),(6.7,v*.72,1.58)],[(6.5,v*.56,2.50),(8.9,v*.56,2.55),(8.7,v*.78,1.62),(6.7,v*.78,1.58)]],'hell','hell','hell',platten=0)
    return S[:g]+marke(S[g:],'weg')
def triebwerk(v):
    """Kasten mit rautenfoermig angeschraegtem Einlauf, Grenzschichtschneide, Klappen, Duese, Hauptfahrwerk"""
    y=lambda q:v*q; S=[]; H=lambda x,a,b,z0,z1,f,rake=0:[(x+rake*(z-z0)/(z1-z0),y(q),z) for q,z in eckig(a,b,z0,z1,f)]
    R=[H(4.0,1.62,3.55,2.00,4.30,.55,1.5),H(2.2,1.45,3.60,1.92,4.42,.58),H(-3.5,1.15,3.55,1.95,4.42,.62),H(-8.5,1.08,3.42,2.10,4.36,.66),H(DX+.1,1.14,3.36,2.14,4.36,.70)]
    S+=ringe(R,'lack',None,'stahl',{0:'hell',1:'hell',7:'hell'},platten=3.2,bolzen=1,teilung=1.4)
    I=H(4.0,1.78,3.39,2.16,4.14,.48,1.42); S+=ringe([R[0],I],'kante',None,None)
    T=[c(p)-(1.7,0,0) for p in I]
    for i in range(8): j=(i+1)%8; m=(c(I[i])+c(I[j]))/2-c((4,y(2.6),3.15)); m[0]=0; S.append(viereck(I[i],I[j],T[j],T[i],'dunkel',tuple(-m)))
    S+=[Vieleck(T,'schwarz',(1,0,0))]+[t for q in(2.2,2.6,3.0) for t in quader(3.0,3.12,y(q-.05),y(q+.05),2.25,4.1,'dunkel')]
    S+=ringe([[(5.7,y(q),4.25) for q in(1.36,1.46)]+[(4.1,y(q),2.15) for q in(1.46,1.36)],[(2.0,y(q),4.30) for q in(1.36,1.46)]+[(2.0,y(q),2.05) for q in(1.46,1.36)]],'oliv','kante',None)      # Schneide vor dem Rumpf
    # Dachgitter, Wartungsklappen, Farbfeld auf dem Kasten
    S+=ringe([[(p,y(q),z) for p,q in eckig(-.4,1.6,1.95,3.0,.2)] for z in(4.36,4.56)],'oliv',None,'lamellen',teil=.3)
    S+=teamfeld([(-1.2,y(1.85),4.42),(-1.2,y(2.92),4.42),(-5.2,y(2.85),4.40),(-5.2,y(1.80),4.40)],(0,0,1),.07)+ringe([[(p,y(q),z) for p,q in eckig(-10.2,-6.6,1.80,2.70,.2)] for z in(4.30,4.45)],'stahl',None,'gitter')
    for x in(1.2,-1.6,-6.8): S+=tafel([(x+.9,y(3.60),2.62),(x-.9,y(3.60),2.62),(x-.9,y(3.58),3.70),(x+.9,y(3.58),3.70)] if v>0 else [(x-.9,y(3.60),2.62),(x+.9,y(3.60),2.62),(x+.9,y(3.58),3.70),(x-.9,y(3.58),3.70)],.1,.9,.08,.42,'hell',.12,.05,bolzen=1,teilung=.5,platten=0)
    S+=duese((DX,y(EY),EZ),1.06,2.5)
    g=len(S)      # Hauptfahrwerk
    S+=quader(-4.6,-1.4,y(1.85),y(2.95),1.90,2.02,'schwarz')+federbein((-2.7,y(2.35),2.1),(-3.05,y(2.75),.85),.19)+pfosten((-1.7,y(2.35),2.0),(-2.9,y(2.6),1.35),.10,'stahl',5)+pfosten((-3.05,y(2.65),.85),(-3.05,y(3.15),.85),.13,'stahl',7)+flugrad((-3.05,y(3.15),.85),.85,.56)
    S+=ringe([[(-1.5,y(q),z) for q,z in((3.02,2.02),(3.10,2.02),(3.72,.98),(3.64,.98))],[(-4.4,y(q),z) for q,z in((3.02,2.02),(3.10,2.02),(3.72,.98),(3.64,.98))]],'hell','hell','hell',platten=0)
    return S[:g]+marke(S[g:],'weg')
def flaechen(v):
    S=[]; y=lambda q:v*q
    # Tragflaeche: Wurzelverlaengerung, Innenteil, Saegezahn, Aussenteil, Spitze
    P=[((4.6,y(3.45),3.80),(-7.4,y(3.45),3.70),.34),((1.0,y(5.3),3.76),(-7.9,y(5.3),3.66),.28)]; Q=[((1.6,y(5.3),3.76),(-7.9,y(5.3),3.66),.28),((-3.0,y(8.7),3.68),(-8.7,y(8.7),3.60),.16)]
    S+=fluegel(P,(0,0,1),kappe='oliv',platten=2.8,bolzen=1,teilung=1.2)+fluegel(Q,(0,0,1),kappe='oliv',platten=2.8,bolzen=1,teilung=1.2)
    S+=felder(Q,(0,0,1),0,.06,.94,.40,.94)+felder(P,(0,0,1),0,.38,.92,.20,.88)+felder(Q,(0,0,1),0,.1,.9,.45,.9,-1)
    # Grenzschichtzaun, Wartungsdeckel
    S+=prisma([(-3.6,3.6),(1.5,3.75),(.7,4.35),(-3.2,4.15)],'xz',y(5.3)-.04,y(5.3)+.04,'oliv',0,platten=0)
    for xx,q in((-6.6,4.5),(-6.9,6.4)): S+=prisma(sechseck(.34,xx,y(q)),'xy',3.78,3.95,'stahl',.03,unten='')
    # Klappenspalte und Stellantriebe, Fluegelspitzenschiene mit Lenkwaffe, Lichter
    for q in(4.4,6.2,7.7): x=-6.0-.24*(q-3.4); S+=block(x-1.6,x+1.4,y(q-.11),y(q+.11),3.22,3.52,'oliv',.06,unten='oliv')
    S+=block(-8.6,-3.2,y(8.66),y(8.92),3.50,3.80,'oliv',.06,unten='oliv')+rakete((-5.6,y(9.12),3.64),5.2,.19)+kugel((-3.1,y(8.8),3.65),.14,'rotlicht' if v>0 else 'orange',6,4)
    for q,xx in((7.0,-8.3),(8.0,-8.55)): S+=pfosten((xx,y(q),3.62),(xx-.9,y(q),3.60),.03,'schwarz',3)
    marke(S,'fluegel'); g=len(S)
    # Lasten: Zusatztank innen, zwei schwere Lenkwaffen aussen
    S+=traeger(-3.4,.6,y(4.75),2.85,3.62)+tank((-1.4,y(4.75),2.30),7.6,.58)
    for q,x in((6.35,-3.3),(7.75,-4.8)): S+=traeger(x-1.3,x+1.4,y(q),3.0,3.6,.13)+block(x-1.6,x+1.5,y(q-.12),y(q+.12),2.86,3.06,'stahl',.05,unten='stahl')+rakete((x,y(q),2.58),5.4,.28)
    marke(S[g:],'weg')      # Entenfluegel auf Drehzapfen
    n=(0,-v*.12,1); E=[((8.5,y(1.42),4.02),(5.2,y(1.42),4.00),.16),((5.6,y(4.55),4.40),(4.2,y(4.55),4.39),.07)]; S+=fluegel(E,n,platten=0,bolzen=1,teilung=1.)+felder(E,n,0,.06,.94,.22,.86)+walze((6.6,y(1.15),4.0),(6.6,y(1.62),4.03),.42,'stahl',n=10)
    # Seitenleitwerk, nach aussen geneigt, mit Ruder und Fuehlerkopf; Kielflosse unten
    n=e_((0,v*3.9,-1.45)); L=[((-5.2,y(2.95),4.15),(-10.8,y(2.95),4.15),.22),((-8.9,y(4.25),7.65),(-11.7,y(4.25),7.65),.10)]; S+=fluegel(L,n,unten='lack',platten=2.4,bolzen=1,teilung=1.1)+felder(L,n,0,.02,.98,.42,.93)+felder(L,n,0,.02,.98,.42,.93,-1)
    S+=block(-12.0,-8.8,y(4.25)-.12,y(4.25)+.12,7.62,7.92,'oliv',.06,unten='oliv')+kugel((-12.0,y(4.25),7.77),.12,'rotlicht',6,4)+prisma([(-4.9,4.2),(-10.9,4.2),(-10.9,4.42),(-5.6,4.42)],'xz',y(2.95)-.28,y(2.95)+.28,'stahl',.05)
    S+=fluegel([((-7.2,y(3.0),2.3),(-9.8,y(3.0),2.3),.10),((-8.6,y(3.55),1.35),(-9.9,y(3.55),1.35),.05)],(0,v,.5),platten=0)
    return S
def jaeger():
    K={'CHASSIS':(None,(0,0,0))}
    for i,(x,q) in enumerate(((-4.8,-7.75),(-3.3,-6.35),(-3.3,6.35),(-4.8,7.75)),1): K[f'WEAPONA{i:02}']=('CHASSIS',(x+2.7,q,2.58))
    for i,v in((1,1),(2,-1)): K[f'WINGTIP{i:02}']=('CHASSIS',(-8.6,v*8.9,3.6)); K[f'ENGINE{i:02}']=('CHASSIS',(DX-.4,v*EY,EZ)); K[f'EXHAUST{i:02}']=('CHASSIS',(DX-2.6,v*EY,EZ)); K[f'BURNERFX{i:02}']=('CHASSIS',(DX-2.0,v*EY,EZ)); K[f'FLARE{i:02}']=('CHASSIS',(-9.6,v*1.0,2.5))
    K['SMOKE01']=('CHASSIS',(-3.0,0,4.9)); K['SMOKE02']=('CHASSIS',(-8.5,2.25,4.5)); S=rumpf()+beide(triebwerk)+beide(flaechen)
    for v in W: S+=block(-10.6,-8.8,v*.72,v*1.12,2.35,2.75,'stahl',.05,unten='stahl')+[Vieleck([(-10.62,v*.76,2.4),(-10.62,v*1.08,2.4),(-10.62,v*1.08,2.7),(-10.62,v*.76,2.7)],'gitter',(-1,0,0))]
    return haut(S),K,{},{}
def wrack(S,K):
    """abgestuerzt: ohne Fahrwerk auf dem Bauch, rechter Fluegel abgerissen daneben, Bug eingedrueckt"""
    O=[s for s in S if s.k.get('gruppe')!='weg']; f=[s for s in O if s.k.get('gruppe')=='fluegel' and s.P[...,1].mean()<0]; r=[s for s in O if not any(s is t for t in f)]
    bewege(f,rz(-24)@rx(1),(-2.4,-2.9,-3.35),(0,-4,3.7)); bewege(r,rx(-3)@ry(-3),(0,0,-2.0))
    for s in r: x=s.P[...,0:1]; s.P=s.P+np.clip(x-8,0,9)*c((-.25,.16,-.05))
    beule(O,17,.55,.6)
    for s in O: s.P=np.concatenate([s.P[...,:2],np.maximum(s.P[...,2:],.02)],-1)
    return ohne_glas(O)
