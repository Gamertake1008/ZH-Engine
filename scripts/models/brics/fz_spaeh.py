"""JBVSPAEH Spaehwagen: schmaler, hochbeiniger 4x4 mit V-Boden, Teleskopmast mit Radartafel und Kamerakugel, kleine MG-Station auf dem Dach."""
from fz_waffen import *
from fz_laster import kotfluegel
TR=c((1.5,0,10.95)); EL=c((1.5,0,12.35)); MU=c((6.3,0,12.35)); RX=(6.5,-6.5); RR=2.85; RB=2.1; RY=5.3
def fahrwerk(K):
    S=raeder(K,RX,RY,RR,RB)
    for x in RX:
        for v in(1,-1):
            S+=pfosten((x+1.0,v*3.9,2.7),(x+.7,v*2.9,6.6),.28,'blank',8)+[dreh((x+1.0,v*3.9,2.9),c((x+.7,v*2.9,6.6))-c((x+1.0,v*3.9,2.9)),[(q,.46+.10*(i%2)) for i,q in enumerate(np.linspace(0,2.6,9))],'stahl',9)]      # Federbeine
            for u in(1,-1): S+=pfosten((x,v*4.2,2.5),(x+u*1.9,v*1.7,3.7),.18,'oliv',6)
    S+=pfosten((5.4,0,3.0),(-5.4,0,3.0),.24,'stahl',8)
    return S
def rumpf(K):
    S=[]; W=lambda x,y0,y1,z0,z1,z2:[(x,-.9,z0),(x,.9,z0),(x,y0,z1),(x,y1,z2),(x,-y1,z2),(x,-y0,z1)]
    # V-Wanne von Bug bis Heck
    S+=ringe([W(-10.2,3.4,3.7,4.4,5.8,8.1),W(-9.2,3.5,3.8,3.5,5.4,8.2),W(8.6,3.4,3.7,3.5,5.4,7.45),W(10.0,3.1,3.3,4.3,5.8,7.2)],'lack','lack','lack',platten=5,bolzen=1)
    # Haube
    h=[(10.0,-3.3,7.3),(10.0,3.3,7.3),(5.0,3.7,8.75),(5.0,-3.7,8.75)]; S+=ringe([[c(p)-(0,0,.6) for p in h],[c(p) for p in h]],'lack',None,'lack',bolzen=1,platten=0)
    S+=teamfeld([punkt(h,a,b) for a,b in((.14,.10),(.86,.10),(.90,.62),(.10,.62))],(.3,0,1),.06)+tafel(h,.28,.72,.68,.92,'oliv',.25,.16,'lamellen',teil=.34)
    # Bug: Grill, Lampen, Rammbuegel mit Winde
    g=[(10.0,-3.1,5.8),(10.0,3.1,5.8),(10.0,3.25,7.25),(10.0,-3.25,7.25)]; S+=tafel(g,.24,.76,.08,.92,'oliv',.3,.2,'gitter')+prisma(sechseck(.55,0,6.5),'yz',10.1,10.4,'bronze',.06,unten='')
    S+=prisma([(9.8,-4.6),(10.6,-4.6),(11.3,-3.2),(11.3,3.2),(10.6,4.6),(9.8,4.6)],'xy',4.1,5.4,'lack',.14,unten='dunkel',bolzen=1,platten=0)+walze((11.45,-.9,4.8),(11.45,.9,4.8),.24,'seil',n=8)
    for v in(1,-1): S+=setze(scheinwerfer(.45),(10.35,v*2.55,6.5))+setze(zughaken(),(11.3,v*2.1,4.7))+leitung([(10.9,v*3.0,5.4),(11.1,v*3.0,7.3),(10.5,v*2.6,8.1),(10.5,0,8.1)],.13,'stahl',6)+block(8.6,10.0,v*2.0,v*3.4,4.2,5.2,'stahl',.05,unten='stahl')
    # Kabine
    H=lambda x0,x1,y,yv,z:[(x0,-y,z),(x1-1.4,-y,z),(x1,-yv,z),(x1,yv,z),(x1-1.4,y,z),(x0,y,z)]
    r=[H(-3.2,5.4,3.9,2.9,7.6),H(-3.2,5.4,4.0,3.0,8.5),H(-2.7,3.4,3.35,2.5,10.7),H(-2.5,3.1,3.1,2.3,11.0)]; S+=ringe(r,'lack',None,'lack',kanten=(2,),platten=0,bolzen=1); f=lambda i,b=1:[r[b][i],r[b][(i+1)%6],r[b+1][(i+1)%6],r[b+1][i]]
    S+=tafel(f(2),.05,.48,.14,.84,'oliv',.25,.15,'glas')+tafel(f(2),.52,.95,.14,.84,'oliv',.25,.15,'glas')
    for i in(1,3): S+=tafel(f(i),.14,.86,.16,.82,'oliv',.22,.14,'glas')
    for i in(1,2,3): q=f(i); S+=ringe([[punkt(q,.03,.88,-.05),punkt(q,.97,.88,-.05),punkt(q,.97,.98,-.05),punkt(q,.03,.98,-.05)],[punkt(q,.04,.86,.5),punkt(q,.96,.86,.5),punkt(q,.96,.90,.5),punkt(q,.04,.90,.5)]],'oliv',None,'kante')
    for m in(0,1):
        v=1 if m else -1; q=f(4 if m else 0); X=lambda a,b:(1-b,1-a) if m else (a,b); S+=tafel(q,*X(.10,.40),.20,.80,'oliv',.22,.14,'glas')+tafel(q,*X(.52,.92),.18,.80,'oliv',.22,.14,'glas')
        # Tuer als Platte vor der Wanne, Farbfeld, Griff, Scharniere, Tritt
        d=[(2.9,v*3.72,5.6),(-1.0,v*3.72,5.6),(-1.0,v*4.0,8.35),(2.9,v*4.0,8.35)]; d=d if v>0 else [d[1],d[0],d[3],d[2]]
        S+=tafel(d,.0,1.,.0,1.,'lack',.4,.26,bolzen=1,teilung=1.1,platten=0)+teamfeld([punkt(d,a,b,.26) for a,b in((.14,.18),(.86,.18),(.86,.72),(.14,.72))],(0,v,0),.05)+griff(punkt(d,.90 if m else .10,.80,.26),punkt(d,.72 if m else .28,.80,.26),(0,v,0),.22)
        S+=quader(-.8,2.8,v*3.4,v*4.7,4.5,4.68,'riffel')+[t for x in(-.6,2.6) for t in pfosten((x,v*3.9,4.5),(x,v*3.4,6.0),.10,'stahl',5)]
        S+=kotfluegel(3.6,9.5,6.5,v,3.5,6.45)+kotfluegel(-9.6,-3.4,6.5,v,3.5,6.45)+teamfeld([(5.1,v*3.9,6.5),(8.0,v*3.9,6.5),(8.0,v*6.2,6.5),(5.1,v*6.2,6.5)],(0,0,1),.05)
        S+=setze(schmutzfaenger(2.3,1.7),(3.35,v*5.1,4.7))+setze(schmutzfaenger(2.3,1.7),(-9.85,v*5.1,4.7))
        S+=leitung([(4.2,v*3.7,8.7),(5.1,v*5.0,9.1),(5.1,v*5.05,10.6)],.08,'stahl',5)+block(4.95,5.2,v*4.7,v*5.4,9.3,10.8,'oliv',.06,unten='oliv')+[viereck((4.93,v*4.78,9.4),(4.93,v*5.32,9.4),(4.93,v*5.32,10.7),(4.93,v*4.78,10.7),'glas',(-1,0,0))]
    # Dach: MG vorn (Turm), dahinter Luke links und Ausguck
    S+=setze(luke(1.05,team=True),(-1.35,1.65,10.97))+setze(luke(1.05,team=True),(-1.35,-1.65,10.97))
    return S
def aufbau():
    """Heckdeck: Mastfuss, Geraeteschraenke mit Kuehlung, Kabeltrommel, Reserverad, Sensorfuehler an den Ecken"""
    S=block(-10.0,-3.2,-3.75,3.75,8.05,8.55,'lack',.12,platten=0,bolzen=1); mx=-5.6
    for v in(1,-1):
        S+=block(-9.6,-3.6,v*1.75,v*3.75,8.5,10.3,'lack',.16,platten=0,bolzen=1)+teamfeld([(-9.2,v*2.05,10.3),(-4.0,v*2.05,10.3),(-4.0,v*3.45,10.3),(-9.2,v*3.45,10.3)],(0,0,1),.05); q=[(-3.6,v*3.75,8.5),(-9.6,v*3.75,8.5),(-9.6,v*3.75,10.3),(-3.6,v*3.75,10.3)]; q=q if v>0 else [q[1],q[0],q[3],q[2]]
        S+=tafel(q,.06,.46,.12,.88,'oliv',.2,.12,'lamellen',teil=.34)+tafel(q,.54,.94,.12,.88,'lack',.2,.12,platten=0,bolzen=1,teilung=.8)+griff(punkt(q,.70,.5,.12),punkt(q,.80,.5,.12),(0,v,0),.2)
        S+=pfosten((-9.7,v*3.3,10.2),(-9.7,v*3.3,11.0),.12,'stahl',6)+setze(prisma(sechseck(.75),'yz',-.12,.12,'hell',.05,unten='hell'),(-9.75,v*3.3,11.6),180-v*35)+setze(rueckleuchte(-10.25,v*2.9,6.4),(0,0,0))+setze(zughaken(),(-10.1,v*1.5,5.0),180)      # kleine Richtantennen
    # Mast: Fuss, vier sechseckige Schuesse, Verriegelungen, Spiralkabel
    S+=block(mx-1.5,mx+1.5,-1.55,1.55,8.5,9.6,'oliv',.18,platten=0,bolzen=1)+[t for u in(1,-1) for t in winkelstrebe((mx+u*.8,0,9.6),u*.65,.5,1.5,'stahl')]
    z=9.5
    for i,(r,l,st) in enumerate(((.98,3.3,'lack'),(.76,2.5,'hell'),(.56,2.3,'lack'),(.38,1.6,'hell'))):
        S+=prisma(sechseck(r,mx,0),'xy',z,z+l,st,0,unten='',platten=0)+prisma(sechseck(r*1.22,mx,0),'xy',z+l-.42,z+l,'stahl',.06,unten='stahl')+block(mx+r*.7,mx+r*1.45,-.2,.2,z+l-.7,z+l-.1,'bronze',.04,unten='bronze'); z+=l
    S+=leitung([(mx-1.25*(1-.35*t)*1.0+.24*math.cos(t*2*pi*11),.30*math.sin(t*2*pi*11),9.6+t*(z-10.0)) for t in np.linspace(0,1,120)],.085,'schwarz',4)
    # Kopf: Querhaupt, links Radartafel (Sechseck, geneigt), rechts Kamerakugel mit zwei Augen, oben Rundfuehler
    S+=block(mx-.7,mx+.7,-2.3,2.3,z,z+.75,'lack',.12,unten='lack',platten=0,bolzen=1)
    P=prisma(sechseck(2.15),'yz',-.22,.22,'lack',.10,unten='lack',platten=0,bolzen=1)+[Vieleck([(.24,y*.84,zz*.84) for y,zz in sechseck(2.15)],'gitter',(1,0,0),dichte=1.4)]+teamfeld([(-.22,y*.80,zz*.80) for y,zz in sechseck(2.15)],(-1,0,0),.05)
    S+=setze(P,(mx+.55,2.55,z+1.75),14,10)+pfosten((mx,2.0,z+.6),(mx+.4,2.5,z+1.6),.30,'stahl',7)+pfosten((mx,1.4,z+.6),(mx+.4,1.9,z+1.9),.16,'stahl',6)
    k=c((mx+.35,-2.55,z+1.55)); S+=[t for v in(1,-1) for t in block(k[0]-.35,k[0]+.35,k[1]+v*1.12-.13,k[1]+v*1.12+.13,z+.3,z+1.9,'oliv',.05,unten='oliv')]+block(k[0]-.5,k[0]+.5,k[1]-1.25,k[1]+1.25,z+.1,z+.5,'oliv',.08,unten='oliv')+kugel(k,1.0,'hell',12,8)+[t for y,r in((-.36,.42),(.42,.30)) for t in (dreh(k+(.72,y,.05),(1,0,0),[(0,r*1.1),(.34,r*1.1)],'dunkel',10),scheibe(k+(1.0,y,.05),(1,0,0),r,'glas' if r>.4 else 'linse',10))]+walze(k-(0,1.2,0),k+(0,1.2,0),.22,'stahl',n=8)
    S+=walze((mx,0,z+.7),(mx,0,z+1.7),.42,'oliv',n=10)+[dreh((mx,0,z+1.7),(0,0,1),[(0,.75),(.35,.80),(.8,.62),(1.05,.02)],'hell',12,platten=0)]
    # Heck: Reserverad, Kabeltrommel, Kanister, Antennen
    S+=setze([t for t in rad((0,0,0),2.0,1.5,-1,name='ers')],(-10.95,0,7.0),-90)+block(-10.5,-10.1,-.6,.6,6.3,7.7,'stahl',.05,unten='stahl')
    S+=walze((-8.6,-1.2,9.45),(-8.6,1.2,9.45),.85,'seil',n=12)+[t for v in(1,-1) for t in walze((-8.6,v*1.2,9.45),(-8.6,v*1.4,9.45),1.05,'stahl',n=12)+quader(-8.9,-8.3,v*1.2,v*1.42,8.5,9.4,'stahl')]
    S+=setze(antenne(7.0,14),(-9.2,3.0,10.3))+setze(antenne(5.5,14),(-9.2,-3.0,10.3))+zier(setze(kanister(),(-4.4,-4.6+.0,6.5),0))+zier(setze(kanister(),(-8.6,4.6,6.5),0))
    # Auspuff links hoch hinter der Kabine
    S+=setze(auspuff(3.8,.30),(-2.95,4.35,7.6))+leitung([(-2.95,4.35,7.7),(-2.95,4.3,6.9),(-2.6,3.5,6.0)],.28,'russ',8)
    return S
def station():
    S=drehkranz(TR[0],0,10.95,.95,.25,12)+block(.7,2.3,-.62,.62,11.15,11.7,'oliv',.12,platten=0)+[t for v in(1,-1) for t in prisma([(.95,11.6),(2.05,11.6),(1.85,12.6),(1.15,12.6)],'xz',v*.52-.09,v*.52+.09,'lack',.0,platten=0)]; an(S,'TURRET')
    G=setze(mg(4.8,1),EL)+walze(EL-(0,.75,0),EL+(0,.75,0),.20,'stahl',n=8)+setze(optik(.62,.62,.95),EL+c((.1,-1.05,-.3)))+block(.95,1.9,-.95,-.6,12.2,12.5,'stahl',.04,unten='stahl')
    return S+an(G,'TURRETEL')
def spaeh():
    K={'CHASSIS':(None,(0,0,0)),'TURRET':('CHASSIS',TR),'TURRETEL':('TURRET',EL),'MUZZLE':('TURRETEL',MU),'MUZZLEFX':('MUZZLE',MU),'SMOKE01':('CHASSIS',(-3.9,4.35,11.6))}
    S=fahrwerk(K)+rumpf(K)+aufbau()+station(); return S,K,{},{}
def wrack(S,K):
    """ausgebrannt: Mast nach hinten rechts umgeknickt, Vorderrad links fort"""
    S=[s for s in S if s.knochen!='TIRE01' and not s.k.get('zier') and s.stil!='orange']; S=pose(S,K,{'TURRET':((0,0,0),tuple(quat((0,0,1),70))),'TURRETEL':((0,0,0),nick(-12))}); o=c((-5.6,0,12.6)); R0=rz(-28)@ry(74)@rz(28); rad_=lambda s:(s.knochen or '')[:4]=='TIRE'
    for s in S:
        p=s.P.reshape(-1,3); m=p.mean(0)
        if m[2]>12.7 and abs(m[0]+5.4)<3.2 and s.knochen=='CHASSIS' or np.ptp(p[:,2])>6 and abs(m[0]+6.6)<1.2: s.P=(s.P-o)@R0.T+o; s.N=s.N@R0.T
    beule([s for s in S if not rad_(s)],13,.9,3.); R=rx(-6)@ry(-5)
    for s in S:
        if not rad_(s): s.P=s.P@R.T-c((0,0,.35)); s.N=s.N@R.T
        s.P=np.concatenate([s.P[...,:2],np.maximum(s.P[...,2:],.02)],-1)
    return ohne_glas(S)
