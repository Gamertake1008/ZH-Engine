"""JBVLAST schwerer 8x8-Haubenlaster mit Hakenlift; Behaelter mit Vorraeten als eigenes Netz LADUNG01."""
from fz_kit import *
RX=(13.4,7.7,-8.3,-13.9); RR=2.55; RB=2.2; RY=5.75
def kotfluegel(x0,x1,z,v,y0=3.5,y1=6.95,fall=1.9,st='lack',**k):
    """eckiger Kotfluegel ueber dem Rad, Blech mit Saum"""
    a=1.15; A=[(x0-a*.55,z-fall),(x0+a*.25,z-.25),(x0+a,z),(x1-a,z),(x1-a*.25,z-.25),(x1+a*.55,z-fall)]; I=[(x0-a*.55+.26,z-fall),(x0+a*.42,z-.48),(x0+a+.10,z-.26),(x1-a-.10,z-.26),(x1-a*.42,z-.48),(x1+a*.55-.26,z-fall)]; return prisma(A+I[::-1],'xz',v*y0,v*y1,st,0,platten=0,**k)
def fahrgestell(K):
    S=raeder(K,RX,RY,RR,RB)
    for v in(1,-1):
        S+=block(-18.3,16.6,v*1.65,v*2.25,3.35,4.65,'oliv',.08,unten='oliv',platten=0,bolzen=1)
        for x in RX: S+=block(x-2.0,x+2.0,v*2.45,v*2.95,2.9,3.15,'stahl',.05,unten='stahl')+quader(x-1.7,x+1.7,v*2.45,v*2.95,3.2,3.4,'stahl')+pfosten((x+.9,v*3.15,2.4),(x+1.2,v*2.5,4.5),.2,'blank',6)      # Blattfedern, Daempfer
    for x in(-18.0,-11,-5.5,-1.5,3.0): S+=quader(x-.25,x+.25,-1.7,1.7,3.5,4.5,'oliv')
    S+=pfosten((8.6,0,3.3),(-13.,0,2.9),.26,'stahl',8)+block(3.6,6.3,-1.3,1.3,2.3,4.0,'stahl',.2,unten='stahl')      # Gelenkwelle, Verteilergetriebe
    return S
def haube():
    S=[]; Y=lambda x,w_,z0,z1,f:[(x,-w_,z0),(x,w_,z0),(x,w_,z1-f),(x,w_-f,z1),(x,-w_+f,z1),(x,-w_,z1-f)]
    A,B,C_=Y(10.0,4.1,4.7,9.55,1.25),Y(17.2,3.45,4.7,8.55,1.05),Y(17.5,3.2,4.95,8.30,1.0); S+=ringe([A,B,C_],'lack',None,'stahl',kanten=(1,),platten=5,bolzen=1,seiten={0:None})
    # Kuehlergrill: tiefer Rahmen mit schraegen Panzerlamellen
    g=[(17.5,-3.0,5.0),(17.5,3.0,5.0),(17.5,2.9,8.0),(17.5,-2.9,8.0)]; S+=tafel(g,.02,.98,.02,.98,'oliv',.7,.34,'gitter',rand=.32)
    for i in range(5): z=5.55+.52*i; S+=prisma([(17.55,z),(17.95,z-.16),(18.0,z-.05),(17.6,z+.14)],'xz',-2.62,2.62,'lack',0,platten=0)
    S+=prisma(sechseck(.80,0,6.6),'yz',17.7,18.14,'bronze',.08,unten='')
    q=[(10.0,2.85,9.55),(10.0,-2.85,9.55),(17.2,-2.4,8.55),(17.2,2.4,8.55)]
    S+=teamfeld([punkt(q,.12,.34),punkt(q,.88,.34),punkt(q,.88,.86),punkt(q,.72,.93),punkt(q,.28,.93),punkt(q,.12,.86)],(.1,0,1),.05)+tafel(q,.18,.82,.05,.28,'oliv',.35,.26,'lamellen',teil=.42)
    for v in(1,-1):
        p=[A[2 if v>0 else 5],B[2 if v>0 else 5],B[1 if v>0 else 0],A[1 if v>0 else 0]]; p=[(10.0,v*4.1,6.3),(17.2,v*3.45,6.3),(17.2,v*3.45,7.5),(10.0,v*4.1,8.3)]; p=p if v<0 else [p[1],p[0],p[3],p[2]]
        S+=[t for a,b in((.13,.34),(.39,.60),(.65,.86)) for t in tafel(p,*((a,b) if v<0 else (1-b,1-a)),.10,.92,'oliv',.22,.13,'lamellen',rand=.14,teil=.30)]
        for x in(11.2,15.8): w_=4.1-.65*(x-10)/7.2; zz=9.55-(x-10)/7.2-1.2; S+=quader(x-.16,x+.16,v*(w_-.02),v*(w_+.14),zz-.45,zz+.15,'stahl')      # Haubenspanner
        S+=kotfluegel(10.7,16.1,6.35,v,3.4,6.95)+block(15.9,17.3,v*3.5,v*6.9,4.55,6.0,'lack',.16,unten='dunkel',platten=0)+teamfeld([(12.0,v*3.9,6.35),(14.8,v*3.9,6.35),(14.8,v*6.7,6.35),(12.0,v*6.7,6.35)],(0,0,1),.04)
        S+=setze(scheinwerfer(.52),(17.5,v*5.9,5.35))+setze(scheinwerfer(.42,False),(17.5,v*4.55,5.35))+pfosten((16.6,v*6.7,6.0),(16.75,v*6.75,8.4),.05,'hell',5)+kugel((16.75,v*6.75,8.45),.13,'bronze',6,4)
        S+=setze(schmutzfaenger(2.6,1.4),(10.35,v*5.5,4.9))
    # Stossstange: sechseckig angeschraegt, mit Rammbuegel, Schaekeln und Seilfenster
    P=[(17.2,-6.6),(18.2,-6.6),(19.0,-4.6),(19.0,4.6),(18.2,6.6),(17.2,6.6)]; S+=prisma(P,'xy',2.35,4.35,'lack',.16,unten='dunkel',bolzen=1,platten=0)+tafel([(19.0,-4.6,2.4),(19.0,4.6,2.4),(19.0,4.6,4.3),(19.0,-4.6,4.3)],.36,.64,.18,.82,'stahl',.25,.14,'schwarz')
    for v in(1,-1):
        S+=ringe([[(18.22+h,v*6.55,2.6),(18.98+h,v*4.68,2.6),(18.98+h,v*4.68,4.1),(18.22+h,v*6.55,4.1)] for h in(.0,.05)],'warn',None,'warn',sinn=v,breit=.55)+setze(zughaken(),(19.0,v*3.1,3.35))
        S+=leitung([(18.6,v*3.3,4.3),(18.75,v*3.3,7.4),(18.45,v*2.7,8.1),(18.45,0,8.1)],.15,'stahl',7)+pfosten((18.7,v*1.3,4.3),(18.5,v*1.3,8.1),.12,'stahl',6)
    S+=pfosten((18.72,-3.3,6.2),(18.72,3.3,6.2),.12,'stahl',6)+walze((19.12,-1.0,3.0),(19.12,1.0,3.0),.13,'blank',n=8)
    return S
def fahrerhaus():
    H=lambda x0,x1,y,f,g,z:[(x0,-y,z),(x1-g,-y,z),(x1,-y+f,z),(x1,y-f,z),(x1-g,y,z),(x0,y,z)]
    R=[H(2.3,9.6,6.1,1.9,1.5,5.45),H(2.3,10.3,6.3,2.0,1.6,6.6),H(2.3,10.4,6.3,2.0,1.6,9.35),H(2.5,8.7,5.5,1.7,1.3,12.45),H(2.8,8.2,5.1,1.6,1.2,12.95)]; S=ringe(R,'lack','dunkel','lack',kanten=(3,),platten=4.4,bolzen=1); f=lambda i,b=2:[R[b][i],R[b][(i+1)%6],R[b+1][(i+1)%6],R[b+1][i]]
    q=f(2); S+=tafel(q,.03,.485,.12,.86,'oliv',.32,.17,'glas')+tafel(q,.515,.97,.12,.86,'oliv',.32,.17,'glas')
    for i in(1,3): S+=tafel(f(i),.12,.88,.14,.84,'oliv',.28,.17,'glas')
    for i,m in((0,0),(4,1)):
        q=f(i); X=lambda a,b:(1-b,1-a) if m else (a,b); S+=tafel(q,*X(.56,.90),.14,.84,'oliv',.30,.17,'glas')+tafel(q,*X(.12,.42),.22,.80,'oliv',.28,.17,'glas')
        d=f(i,1); v=1 if m else -1; S+=[z for a in(.50,.955) for z in tafel(d,*X(a-.008,a+.008),.02,.98,'stahl',0,.05)]+tafel(d,*X(.56,.90),.30,.86,'oliv',.32,.10,bolzen=1,teilung=.9)+griff(punkt(d,X(.52,.6)[0],.62),punkt(d,X(.52,.6)[0],.9),(0,v,0))+teamfeld([punkt(d,X(.08,.1)[0],.22),punkt(d,X(.46,.5)[0] if not m else 1-.46,.22),punkt(d,X(.46,.5)[0] if not m else 1-.46,.84),punkt(d,X(.08,.1)[0] if not m else 1-.08,.84)] if not m else [punkt(d,1-.46,.22),punkt(d,1-.08,.22),punkt(d,1-.08,.84),punkt(d,1-.46,.84)],(0,v,0),.05)
        S+=[z for a in(.60,.86) for z in tafel(d,*X(a-.03,a+.03),.90,1.0,'stahl',0,.18)]+quader(2.6,4.9,v*5.5,v*6.7,3.0,3.2,'riffel')+quader(2.6,4.9,v*5.7,v*6.8,4.2,4.4,'riffel')+[z for x in(2.75,4.75) for z in pfosten((x,v*5.9,3.1),(x,v*5.9,5.6),.12,'stahl',5)]+griff((2.6,v*6.32,6.8),(2.45,v*6.0,10.2),(0,v,0),.45)
        S+=leitung([(9.0,v*6.1,8.9),(10.0,v*7.0,9.4),(10.0,v*7.05,11.6),(8.4,v*5.75,11.9)],.09,'stahl',5)+block(9.8,10.1,v*6.75,v*7.5,9.6,11.5,'oliv',.07,unten='oliv')+[viereck((9.79,v*6.85,9.75),(9.79,v*7.4,9.75),(9.79,v*7.4,11.35),(9.79,v*6.85,11.35),'glas',(-1,0,0))]      # Spiegel
    # Bronzestreifen unter den Scheiben, Blendschutz
    for i in range(5): q=f(i,1); S+=ringe([[punkt(q,.0,.865,h),punkt(q,1,.865,h),punkt(q,1,.985,h),punkt(q,.0,.985,h)] for h in(-.05,.10)],'bronze',None,'bronze')
    for i in(1,2,3): q=f(i); S+=ringe([[punkt(q,.02,.89,-.05),punkt(q,.98,.89,-.05),punkt(q,.98,.99,-.05),punkt(q,.02,.99,-.05)],[punkt(q,.03,.86,.62),punkt(q,.97,.86,.62),punkt(q,.97,.90,.62),punkt(q,.03,.90,.62)]],'oliv',None,'kante')
    for v in(1,-1): S+=pfosten(punkt(f(2),.30 if v>0 else .70,.10,.2),punkt(f(2),.18 if v>0 else .60,.62,.2),.05,'schwarz',4)
    # Rueckwand: vergittertes Fenster, Steigleiter, Kabelkasten
    q=[(2.3,3.4,9.6),(2.3,-3.4,9.6),(2.46,-3.4,11.9),(2.46,3.4,11.9)]; S+=tafel(q,.30,.70,.05,.95,'oliv',.3,.15,'glas')+[t for a in(.38,.46,.54,.62) for t in pfosten(punkt(q,a,.08,.14),punkt(q,a,.92,.14),.05,'stahl',4)]
    S+=setze(leiter(5.6,1.2,6),(1.95,3.35,7.2),0,-2)+block(1.95,2.35,-4.3,-3.0,9.2,11.0,'oliv',.08,unten='oliv')+leitung([(2.1,-3.6,9.3),(2.1,-3.6,6.2),(1.6,-2.2,5.7)],.09)
    # Dach
    z=12.93; S+=setze(luke(1.6,team=True),(6.0,-2.0,z))+block(3.4,6.4,1.0,4.2,z,z+.95,'hell',.18,platten=0,bolzen=1)+[scheibe((4.9,2.6,z+.97),(0,0,1),1.05,'gitter',14)]+quader(7.7,8.0,-3.6,3.6,z,z+.25,'stahl')+[q for y in(-3.0,-1.0,1.0,3.0) for q in setze(scheinwerfer(.40,False),(7.95,y,z+.80))]
    S+=setze(antenne(6.0,12),(3.2,-4.3,z))+setze(antenne(4.6,12),(3.2,.0,z))
    return S
def hakenlift():
    S=[]
    # Hilfsrahmen, Querlager, seitliche Pritschenbleche
    for v in(1,-1):
        S+=block(-18.6,1.4,v*1.35,v*1.75,4.65,5.35,'lack',.06,platten=0)
        S+=[viereck((-18.0,v*2.3,5.78),(1.2,v*2.3,5.78),(1.2,v*6.5,5.78),(-18.0,v*6.5,5.78),'riffel',(0,0,1)),viereck((-18.0,v*2.3,5.5),(1.2,v*2.3,5.5),(1.2,v*6.5,5.5),(-18.0,v*6.5,5.5),'dunkel',(0,0,-1)),viereck((-18.0,v*2.3,5.5),(1.2,v*2.3,5.5),(1.2,v*2.3,5.78),(-18.0,v*2.3,5.78),'stahl',(0,-v,0))]
        S+=block(-18.2,1.4,v*6.45,v*6.8,5.15,6.05,'lack',.07,unten='lack',platten=0,bolzen=1)
        for x in(-1.7,-6.1,-10.5,-14.9): S+=teamfeld([(x+1.8,v*6.8,5.3),(x-1.8,v*6.8,5.3),(x-1.8,v*6.8,5.92),(x+1.8,v*6.8,5.92)],(0,v,0),.04)
        for x in(-3.9,-8.3,-12.7,-17.1): S+=quader(x-.2,x+.2,v*6.8,v*6.9,5.4,5.8,'orange')+quader(x-.28,x+.28,v*2.2,v*6.5,5.08,5.5,'oliv')
        for x in(-.6,-9.0,-16.6): S+=block(x-.35,x+.35,v*1.9,v*5.9,5.78,6.12,'stahl',.05)      # Auflager fuer den Behaelter
        for x in(-5.4,-11.1): S+=setze(schmutzfaenger(2.3,2.0),(x,v*5.7,5.1))
        S+=setze(schmutzfaenger(2.3,2.6),(-17.0,v*5.7,5.1))
        for x in(-3.2,-13.0): S+=leitung([(x-.3,v*6.1,5.8),(x-.25,v*6.1,6.12),(x+.25,v*6.1,6.12),(x+.3,v*6.1,5.8)],.08,'blank',5)
    # Kipparm mit Haken: liegt im Rahmen, Mast hinter dem Fahrerhaus
    S+=block(-12.6,1.35,-.62,.62,5.0,5.95,'hell',.12,unten='hell',platten=5,bolzen=0)+bolzenachse((-12.2,0,5.2),3.9,.42)+prisma([(-.1,5.3),(1.55,5.3),(1.55,9.7),(1.2,10.9),(.55,10.9),(.55,7.2),(-.1,6.5)],'xz',-.58,.58,'hell',.10,platten=0)+[t for v in(1,-1) for t in prisma([(-2.2,5.9),(.6,5.9),(.6,7.6)],'xz',v*.66-.07,v*.66+.07,'hell',0,platten=0)]
    S+=prisma([(1.25,10.4),(1.35,11.3),(.85,11.75),(.05,11.6),(-.50,11.05),(-.55,10.75),(-.35,10.7),(-.05,11.0),(.40,11.05),(.60,10.75),(.60,10.4)],'xz',-.26,.26,'stahl',.05)+bolzenachse((.95,0,10.75),1.5,.2)
    for v in(1,-1): S+=zylinder((-10.6,v*.98,4.85),(-1.6,v*.98,5.6),.34,.60)+block(-2.0,-1.2,v*.60,v*1.35,5.25,5.95,'stahl',.05,unten='stahl')+leitung(kurve([(-9.0,v*.75,5.3),(-4,v*.72,6.02),(-.6,v*.5,6.1),(.3,v*.45,7.3)],9),.08)
    for v in(1,-1): S+=walze((-18.3,v*.95,5.3),(-18.3,v*2.0,5.3),.62,'stahl',n=12)
    S+=prisma([(-17.5,4.6),(-18.9,4.6),(-18.9,5.2),(-18.0,5.8),(-17.5,5.8)],'xz',-.8,.8,'oliv',.06)
    # Heck: Unterfahrschutz, Leuchten, Kupplung
    S+=block(-18.9,-18.5,-6.2,6.2,3.0,3.65,'stahl',.06,unten='stahl')+block(-18.6,-18.2,-6.5,6.5,4.55,5.5,'lack',.07,unten='lack',bolzen=1,platten=0)+setze(zughaken(),(-18.6,0,4.0),180)
    for v in(1,-1):
        S+=pfosten((-18.3,v*2.0,3.6),(-18.6,v*2.6,3.3),.2,'stahl',6)+pfosten((-18.4,v*4.8,4.6),(-18.65,v*4.8,3.6),.16,'stahl',6)+ringe([[(-18.90-h,v*a,z) for a,z in((3.2,3.05),(6.1,3.05),(6.1,3.6),(3.2,3.6))] for h in(0,.04)],'warn',None,'warn',sinn=v,breit=.6)
        for i,y in enumerate((5.9,5.0,4.1)): S.append(viereck((-18.62,v*(y-.36),4.72),(-18.62,v*(y+.36),4.72),(-18.62,v*(y+.36),5.32),(-18.62,v*(y-.36),5.32),'rotlicht' if i<2 else 'orange',(-1,0,0)))
    return S
def flanken():
    """zwischen den Achsen: Tank, Reserverad, Werkzeug; Auspuff und Ansaugkamin hinter dem Fahrerhaus"""
    S=[]
    S+=prisma([(4.0,2.3),(4.6,1.75),(5.9,1.75),(6.5,2.3),(6.5,4.3),(5.9,4.9),(4.6,4.9),(4.0,4.3)],'yz',-4.3,1.7,'oliv',.14,bolzen=0)+[t for x in(-3.3,-1.3,.7) for t in ringe([[(x+h,y,z) for y,z in((3.94,2.27),(4.57,1.68),(5.93,1.68),(6.57,2.27),(6.57,4.33),(5.93,4.97),(4.57,4.97),(3.94,4.33))] for h in(-.14,.14)],'stahl','stahl','stahl')]+walze((-3.6,5.2,4.8),(-3.6,5.2,5.3),.38,'stahl',n=8)+quader(-4.0,1.4,2.2,4.1,3.7,4.1,'stahl')
    S+=[t for t in rad((-2.7,-5.3,3.25),2.0,1.7,-1,name='ers')]+quader(-3.0,-2.4,-4.5,-2.2,3.6,4.2,'stahl')+setze(kiste(2.6,1.9,2.5),(.6,-5.5,2.2),180)+quader(-.6,1.8,-4.7,-2.2,2.6,3.1,'stahl')
    # Auspuff rechts, Ansaugkamin links
    S+=block(.7,2.1,-5.9,-4.3,5.78,6.9,'oliv',.10)+setze(auspuff(7.0,.44),(1.4,-5.1,6.8))+quader(1.7,2.5,-5.3,-4.9,10.2,10.5,'stahl')
    S+=block(.6,2.1,4.2,5.9,5.78,8.6,'lack',.14,platten=0,bolzen=1)+pfosten((1.35,5.05,8.5),(1.35,5.05,12.3),.42,'oliv',10)+prisma(sechseck(.85,1.35,5.05),'xy',12.1,13.1,'oliv',.14,unten='dunkel')+quader(1.6,2.5,4.85,5.25,10.6,10.9,'stahl')+tafel([(2.1,5.9,5.9),(.6,5.9,5.9),(.6,5.9,8.5),(2.1,5.9,8.5)],.12,.88,.40,.92,'oliv',.2,.10,'lamellen')
    S+=zier(setze(kanisterhalter(2),(1.4,-2.7,5.78),90))+zier(setze(kanisterhalter(1),(1.4,2.9,5.78),90))+quader(.5,2.2,-3.9,-1.7,5.6,5.8,'riffel')+quader(.5,2.2,1.7,4.1,5.6,5.8,'riffel')
    return S
def ladung():
    """Abrollbehaelter: Wellblechwaende zwischen Stahlrungen, Hakenbock vorn; darin Kisten, Faesser, Saecke, Planenstapel"""
    S=[]; x0,x1,y,z0,z1=-17.9,-.75,6.1,6.12,10.0
    for v in(1,-1): S+=block(x0,x1,v*1.2,v*1.7,z0,z0+.7,'stahl',.06,unten='stahl')+block(x0,x1,v*(y-.25),v*(y+.12),z0+.55,z0+1.05,'lack',.07,unten='lack',farbe=(98,112,122),platten=0)+block(x0-.05,x1+.05,v*(y-.22),v*(y+.14),z1-.40,z1,'lack',.08,unten='lack',farbe=(98,112,122),platten=0)
    S+=quader(x0,x1,-y,y,z0+.65,z0+.95,'stahl',oben='holz'); n=7; X=np.linspace(x0+.2,x1-.2,n+1)
    for v in(1,-1):
        for a,b in zip(X,X[1:]): S+=[viereck((a,v*y,z0+1.0),(b,v*y,z0+1.0),(b,v*y,z1-.35),(a,v*y,z1-.35),'well',(0,v,0),teil=.80),viereck((a,v*(y-.12),z0+.95),(b,v*(y-.12),z0+.95),(b,v*(y-.12),z1-.35),(a,v*(y-.12),z1-.35),'well',(0,-v,0),teil=.80,dichte=.6)]
        for a in X: S+=block(a-.20,a+.20,v*(y-.18),v*(y+.20),z0+1.0,z1-.38,'lack',.05,oben='',farbe=(98,112,122),platten=0)
        for a in X[1::2]: S+=leitung([(a,v*(y+.18),z0+1.2),(a,v*(y+.42),z0+1.3),(a,v*(y+.42),z0+1.7),(a,v*(y+.18),z0+1.8)],.07,'stahl',4)
        for a in(X[0]-.1,X[-1]+.1): S+=block(a-.28,a+.28,v*(y-.30),v*(y+.20),z0+.6,z1+.12,'lack',.07,farbe=(98,112,122),platten=0)
        S+=walze((x0+.3,v*1.75,z0+.42),(x0+.3,v*2.5,z0+.42),.52,'stahl',n=10)
    # Stirnwand mit Hakenbock und Buegel; Heckklappe mit Riegelstangen
    S+=[viereck((x1,-y,z0+.9),(x1,y,z0+.9),(x1,y,z1),(x1,-y,z1),'well',(1,0,0),teil=.8),viereck((x1-.12,-y,z0+.9),(x1-.12,y,z0+.9),(x1-.12,y,z1),(x1-.12,-y,z1),'well',(-1,0,0),teil=.8,dichte=.5),viereck((x0,-y,z0+.9),(x0,y,z0+.9),(x0,y,z1),(x0,-y,z1),'well',(-1,0,0),teil=.8),viereck((x0+.12,-y,z0+.9),(x0+.12,y,z0+.9),(x0+.12,y,z1),(x0+.12,-y,z1),'well',(1,0,0),teil=.8,dichte=.5)]
    for v in(1,-1): S+=prisma([(-.75,z0+.3),(-.35,z0+.3),(-.12,10.9),(-.12,11.35),(-.55,11.35),(-.75,10.8)],'xz',v*1.0-.16,v*1.0+.16,'stahl',.0)
    S+=pfosten((-.34,-1.1,11.08),(-.34,1.1,11.08),.17,'blank',8,kappe=True)+block(x1-.15,x1+.1,-y,y,z1-.4,z1,'lack',.06,unten='lack',farbe=(98,112,122),platten=0)+block(x0-.1,x0+.15,-y,y,z1-.4,z1,'lack',.06,unten='lack',farbe=(98,112,122),platten=0)+block(x0-.12,x0+.0,-.2,.2,z0+.9,z1-.3,'lack',.04,farbe=(98,112,122),platten=0)
    for yy in(-4.2,-1.3,1.3,4.2): S+=pfosten((x0-.22,yy,z0+.8),(x0-.22,yy,z1-.1),.10,'blank',6)+[t for z in(z0+1.2,z1-.7) for t in quader(x0-.32,x0,yy-.22,yy+.22,z-.12,z+.12,'stahl')]+quader(x0-.36,x0-.18,yy-.1,yy+.9,z0+2.1,z0+2.3,'stahl')
    b=z0+.95      # Ladeboden
    # vorn: Transportkisten gestapelt
    for yy,h,st in((3.05,3.0,'oliv'),(-3.05,3.6,'lack')): S+=setze(kiste(5.4,3.9,h,st),(-3.3,yy,b),90 if yy>0 else -90)+[t for u in(1,-1) for t in quader(-3.3+u*1.6-.25,-3.3+u*1.6+.25,yy-2.7,yy+2.7,b+h,b+h+.18,'holz')]
    S+=setze(kiste(5.2,3.6,2.2,'hell'),(-3.3,3.05,b+3.18),90)+setze(kiste(3.0,1.7,1.35,'oliv'),(-2.5,-3.4,b+3.78),-84)+setze(kiste(2.6,1.5,1.2,'lack'),(-4.3,-2.9,b+3.78),-95)
    # Mitte: Faesser im Sechseckverband auf Palette
    S+=[t for yy in(-4.6,-1.6,1.6,4.6) for t in quader(-10.4,-5.8,yy-.3,yy+.3,b,b+.35,'holz')]+quader(-10.4,-5.8,-5.4,5.4,b+.35,b+.6,'holz')
    F=[(x,yy,b+.6,(-1)**(i+j)) for i,x in enumerate((-6.95,-9.1)) for j,yy in enumerate((-4.2,-2.05,.1,2.25,4.4))]
    for x,yy,z,q in F: f=BLECH if q>0 else (140,96,54); S+=[dreh((x,yy,z),(0,0,1),[(0,1.0),(2.05,1.0),(2.12,1.06),(2.2,1.0),(3.12,1.04),(3.2,1.0)],'stahl',12,farbe=f,bild=('fass',q)),scheibe((x,yy,z+3.12),(0,0,1),.98,'stahl',12,farbe=f,bild=('fd',q)),*walze((x+.55,yy,z+3.1),(x+.55,yy,z+3.24),.16,'blank',n=6)]
    for z in(b+1.5,b+3.0): S+=leitung([(-5.86,-5.2,z),(-5.86,5.4,z),(-10.2,5.4,z),(-10.2,-5.2,z),(-5.86,-5.2,z)],.07,'gummi',4)
    S+=[t for i in range(3) for t in setze(kanister('oliv'),(-8.0-.0*i,-2.2+1.0*i,b+3.82),12*(i-1))]
    # hinten: Planenstapel mit Zurrgurten, davor Saecke
    P=[(-4.9,b),(4.9,b),(5.05,b+2.9),(4.2,b+4.15),(1.6,b+4.6),(-1.6,b+4.45),(-4.4,b+4.0),(-5.05,b+2.7)]; q=[[(x,yy*(.97 if e else 1),b+(z-b)*(.95 if e else 1)) for yy,z in P] for x,e in((-16.6,1),(-16.2,0),(-14.6,0),(-13.0,0),(-11.6,0),(-11.2,1))]; S+=ringe(q,'plane','plane','plane',saum=0)
    for x in(-15.4,-12.4): S+=leitung([(x,yy*1.012,b+(z-b)*1.012) for yy,z in P[1:]+P[:1]],.11,'gummi',4)
    return S
def laster():
    K={'CHASSIS':(None,(0,0,0)),'LADUNG01':('CHASSIS',(-9.,0,6.1)),'SMOKE01':('CHASSIS',(-.3,-5.1,13.95))}
    S=fahrgestell(K)+haube()+fahrerhaus()+hakenlift()+flanken()
    return S,K,{},{'LADUNG01':an(ladung(),'LADUNG01')}
def wrack(S,K):
    """ausgebrannt: zwei linke Raeder fehlen, der Laster liegt schief auf den Naben"""
    S=ohne_glas([s for s in S if s.knochen not in('TIRE01','TIRE07') and not s.k.get('zier') and s.stil!='orange']); R=rx(-6.5)@ry(-1.2); rad_=lambda s:s.knochen[:4]=='TIRE'; beule([s for s in S if not rad_(s)],8,1.1,3.)
    for s in S:
        if rad_(s): d=c((0,0,-.75 if K[s.knochen][1][1]>0 else -.15)); s.P=s.P+d
        else: s.P=s.P@R.T-c((0,0,.95)); s.N=s.N@R.T
        s.P=np.concatenate([s.P[...,:2],np.maximum(s.P[...,2:],.02)],-1)
    return S
