from form import *
def propeller(o,r,n,knochen,ax=(1,0,0),breit=.55,stil='blatt'):
    """n verdrehte Blaetter um die Achse ax"""
    o=np.array(o,float); ax=np.array(ax,float); h=np.array([0,0,1.]) if abs(ax[2])<.9 else np.array([1.,0,0]); e=np.cross(h,ax); e/=np.linalg.norm(e); f=np.cross(ax,e); O=[]
    for i in range(n):
        a=2*math.pi*i/n; q=math.cos(a)*e+math.sin(a)*f; t=np.cross(ax,q); G=[]
        for s,b,v in((.10,.5,.9),(.35,1.0,.62),(.75,.95,.38),(1.,.6,.28)):
            d=(math.cos(v)*t+math.sin(v)*ax)*breit*b; G.append([o+q*r*s-d,o+q*r*s+d])
        for s in(1,-1): O.append(Stueck(G,stil,('dir',*(ax*s)),knochen=knochen,dichte=.7))
    return O
def rad(m,r,b,stil='reifen',**k):
    m=np.array(m,float); return [dreh(m-(0,b/2,0),(0,1,0),[(0,r*.8),(b*.2,r),(b*.8,r),(b,r*.8)],stil,14,dichte=.7,**k)]+[scheibe(m+(0,v*b/2,0),(0,v,0),r*.8,'felge',14,dichte=1.,**k) for v in(1,-1)]
def bau():
    """Umgebautes Propeller-Frachtflugzeug: offener Bombenrost mit Faessern, geschweisste Panzerung, Vierlingsgeschuetz-Turm"""
    Z=4.6; S=[]; A=((-2,9.5,Z+3),(9,3,3),.7); C=((-2,-9.5,Z+3),(9,3,3),.7); R=[A,C]
    S.append(rumpf([(22.6,Z-.3,1.1,1.0,1.1,2.4),(21.4,Z-.1,2.0,1.8,1.9,2.6),(19,Z,2.7,2.5,2.6,2.8),(15,Z,3.0,3.0,2.9,3),(8,Z,3.1,3.2,3.0,3.2),(-2,Z,3.1,3.2,3.0,3.2),(-9,Z+.2,2.8,2.9,2.7,3),(-16,Z+.8,1.9,2.0,1.9,2.6),(-22,Z+1.4,1.0,1.15,1.1,2.2)],'sand',20,platten=6.5,flicken=.06,russ=R))
    S.append(rumpf([(24.4,Z-.35,.25,.25,.25,2),(24.0,Z-.35,.75,.7,.75,2),(22.6,Z-.3,1.1,1.0,1.1,2.4)],'glas',14,rahmen=(0,.45,.97),laengs=(.12,.37,.62,.87),loecher=2,ref=(23,0,Z-.3)))
    # Kanzel
    S.append(rumpf([(19.4,Z+2.2,1.4,.3,.6,3),(17.4,Z+2.6,1.9,1.55,.6,3),(15.2,Z+2.8,2.0,1.7,.6,3),(13.4,Z+2.8,1.9,.9,.6,3)],'glas',16,rahmen=(.02,.4,.72,.98),laengs=(.36,.5,.64),loecher=4,dichte=1.2,ref=(16,0,Z+2)))
    # Panzerung an der Kanzel und am Rumpf
    for v in(1,-1):
        S+=kiste((15.4,v*3.12,Z+.5),(5.2,.2,3.2),'grau',dreh_=v*1,seiten='xXyYzZ',platten=4); S+=kiste((3.2,v*3.25,Z-.6),(6.4,.18,3.0),'wellblech',neig=2,seiten='xXyYzZ'); S+=kiste((-6.4,v*3.0,Z+.9),(4.0,.18,2.3),'oliv',dreh_=v*-6,neig=-3,seiten='xXyYzZ',platten=2.6)
        for i in range(3): S.append(viereck((9.6-1.6*i,v*3.17,Z+1.5),(8.6-1.6*i,v*3.17,Z+1.5),(8.6-1.6*i,v*3.13,Z+2.3),(9.6-1.6*i,v*3.13,Z+2.3),'schwarz',(0,v,0)))
    # Hochdecker-Fluegel
    for v,l,K in((1,links(Z+3.0,.03),A),(-1,rechts(Z+3.0,.03),C)):
        S+=fluegel(6.4,9.6,5.4,7.6,0,18,l,'sand',1.35,.9,ns=5,platten=6.2,flicken=.045,russ=[K]); S+=fluegel(5.4,7.6,5.0,6.8,18,22.5,l,'team',.9,.7,ns=2,stile=(None,'sand')); S+=fluegel(5.0,6.8,3.4,4.0,22.5,26.4,l,'oliv' if v>0 else 'graugruen',.7,.35,ns=3,platten=3)
        S+=kiste((1.6,v*14.6,Z+4.0),(4.2,3.4,.16),'wellblech',dreh_=v*6,seiten='xXyYZ')
        # Motorgondel mit Sternmotor
        y=v*9.5; z=Z+2.6; o=(7.6,y,z)
        S.append(rumpf([(8.6,z,1.75,1.75,1.75),(8.2,z,1.98,1.98,1.98),(6.4,z,2.0,2.0,2.0),(2.0,z,1.7,1.75,1.7),(-2.2,z+.3,.9,1.0,.9),(-4.6,z+.6,.12,.2,.15)],'hell' if v>0 else 'graugruen',16,cy=y,platten=3,flicken=.1,russ=[K]))
        S.append(scheibe((8.35,y,z),(1,0,0),1.75,'stern',20)); S.append(dreh((8.3,y,z),(1,0,0),[(0,.62),(.7,.55),(1.3,.38),(1.9,.04)],'stahl',10,knochen='PROP0'+('1' if v>0 else '2')))
        S+=propeller((9.2,y,z),4.4,3,'PROP0'+('1' if v>0 else '2'))
        for q in(-1,1): S+=rohr((4.6,y+q*1.75,z-.7),(1.0,y+q*2.0,z-1.0),.22,'lauf',7)
        S+=rohr((2.6,y,z-1.5),(2.0,y*.98,Z-3.0),.24,'stahl',6,enden=False); S+=rohr((-1.0,y,z-1.0),(1.7,y*.98,Z-2.8),.16,'stahl',5,enden=False)
        S+=rad((2.0,y*.98+v*.62,1.35),1.35,.8)
    S+=rohr((16.6,0,Z-2.2),(17.2,0,.9),.2,'stahl',6,enden=False)
    for y in(.42,-.42): S+=rad((17.2,y,.95),.95,.45)
    # Leitwerk
    h=hoch(); S+=fluegel(-14.0,8.2,-17.0,5.8,Z+2.3,Z+6.0,h,'sand',.7,.5,ns=2,platten=4.4,flicken=.06); S+=fluegel(-17.0,5.8,-18.8,4.4,Z+6.0,Z+8.6,h,'team',.5,.4,ns=2); S+=fluegel(-18.8,4.4,-20.0,2.9,Z+8.6,Z+9.7,h,'graugruen',.4,.25,ns=1,platten=2)
    for l in(links(Z+1.8,.08),rechts(Z+1.8,.08)): S+=fluegel(-15.8,5.6,-18.2,3.4,1.0,9.2,l,'sand',.5,.25,ns=3,platten=4.4,flicken=.06)
    # Turm mit Vierlingsgeschuetz auf dem Ruecken
    T=(-4.4,0,Z+3.1); S.append(dreh(T,(0,0,1),[(-.2,1.75),(.3,1.75),(.45,1.5)],'stahl',14)); S.append(scheibe((T[0],0,T[2]+.45),(0,0,1),1.5,'dunkel',14)); S+=kiste((T[0]-.3,0,T[2]+1.0),(1.4,1.3,1.1),'grau',platten=3); S+=kiste((T[0]+.5,0,T[2]+1.4),(.14,2.7,1.7),'oliv',neig=-14,platten=3)
    for y in(-.85,.85):
        for z in(1.15,1.6): S+=rohr((T[0]+.2,y,T[2]+z),(T[0]-4.6,y,T[2]+z+1.0),.13,'lauf',6)
    # Heckschuetze
    S.append(rumpf([(-22,Z+1.4,1.0,1.15,1.1,2.2),(-23.2,Z+1.45,.75,.85,.8,2),(-23.9,Z+1.45,.2,.25,.2,2)],'glas',12,rahmen=(.05,.55),laengs=(.25,.5,.75),ref=(-22,0,Z+1.4)))
    for y in(-.25,.25): S+=rohr((-23.4,y,Z+1.4),(-26,y,Z+1.2),.1,'lauf',5)
    # Offener Bombenrost unter dem Bauch
    for x in(9.4,5.6,1.8,-2.0):
        S+=kiste((x,0,Z-3.3),(.28,4.6,.28),'stahl',dichte=.6); 
        for y in(-2.2,2.2): S+=kiste((x,y,Z-2.6),(.24,.24,1.5),'stahl',seiten='xXyY',dichte=.6)
    for i,x in enumerate((7.5,3.7,-.1)):
        for j,y in enumerate((-1.15,1.15)): S+=fass((x,y,Z-3.0+.02*i),(1,.03*(i-1),0),.95,2.9,('fassrot','fassgruen','fass','fassblau')[(i*2+j)%4],12,dichte=.9)
    S+=fass((-7.0,3.35,Z-1.2),(1,0,.06),.75,2.4,'fassblau',10,dichte=.8)
    return S,dict(PROP01=(8.3,9.5,Z+2.6),PROP02=(8.3,-9.5,Z+2.6),ENGINE01=(7,9.5,Z+2.6),ENGINE02=(7,-9.5,Z+2.6),SMOKE01=(2,9.5,Z+4),SMOKE02=(-8,1,Z+3),SMOKE03=(2,-9.5,Z+4),WINGTIP01=(2,26,Z+3.8),WINGTIP02=(2,-26,Z+3.8),WEAPONA01=(3.7,0,Z-3.5),WEAPONB01=(-9,0,Z+5.2))
