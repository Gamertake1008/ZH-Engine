"""JSIROBO, der Schrottroboter: Heizkessel mit gluehendem Rost als Rumpf, rechts eine dreilaeufige Nagelkanone, links Rammzylinder mit Greifer,
links ein Traktorreifen, rechts eine Autotuer als Schulter. Gebaut dreifach (66 hoch), im Spiel 22."""
from mech_kit import *
def bogen(r,z0,z1,a0,a1,stil,o=(0,0),n=8,d=.3,nz=2,**k):
    """Blech um den Kessel gebogen"""
    A=np.radians(np.linspace(a0,a1,n)); Z=np.linspace(z0,z1,nz); G=lambda r_:[[(o[0]+r_*math.cos(a),o[1]+r_*math.sin(a),z) for z in Z] for a in A]; m=(o[0],o[1],(z0+z1)/2); S=[Stueck(G(r+d),stil,m,**k),Stueck(G(r),'schwarz',('gegen',*m))]
    for i,q in((0,z0),(-1,z1)): S.append(Stueck([[(o[0]+s*math.cos(a),o[1]+s*math.sin(a),q) for s in(r,r+d)] for a in A],'stahl',('dir',0,0,1 if i else -1)))
    return S
def robo():
    b=Mech('JSIROBO',1/3.,11); r=b.rng; b.rad=40
    b.kn('BECKEN',(0,0,32)); b.kn('TORSO',(0,0,36),'BECKEN'); b.kn('KOPF',(4,0,56),'TORSO')
    for q,v in(('L',1),('R',-1)): b.kn('BEIN'+q,(0,8.5*v,32),'BECKEN'); b.kn('SCH'+q,(2.,9.5*v,18.5),'BEIN'+q); b.kn('FUSS'+q,(-1.,9.5*v,5),'SCH'+q)
    b.kn('OARMR',(0,-15,51),'TORSO'); b.kn('UARMR',(-1,-17,38),'OARMR'); b.kn('LAUF',(10,-17,38.5),'UARMR'); b.kn('MUZZLE',(25.5,-17,38.5),'UARMR'); b.kn('MUZZLEFX',(25.5,-17,38.5),'MUZZLE')
    b.kn('OARML',(0,15.5,51),'TORSO'); b.kn('UARML',(-1,18.5,37),'OARML'); b.kn('FAUST',(12,18.5,37),'UARML'); b.kn('KLAUE1',(16,18.5,40.2),'FAUST'); b.kn('KLAUE2',(16,18.5,33.8),'FAUST')
    b.kn('SMOKE01',(-9.5,4.5,67),'TORSO'); b.kn('SMOKE02',(-9.5,-3.5,62),'TORSO')
    # Becken: Lastwagenachse mit Differential, vorn eine Stossstange mit Warnstreifen
    b.teil('BECKEN',[dreh((0,-8,32),(0,1,0),[(0,2.),(3.5,2.2),(4.6,4.2),(7.6,5.),(10.6,4.2),(11.6,2.2),(16,2.)],'panzer',12,farbe='grau',feld=None)],leg(kiste((0,0,0),(1.2,13,3.6),'warn',breit=1.6),(5.4,0,31.5),y=8),
        kiste((-4.6,0,31),(2.,9,5),'rost'),[dreh((0,0,34),(0,0,1),[(0,4.8),(2.6,4.8)],'stahl',10)],*[blatt([[(5.8,y-1.7,30.2),(6.2,y-1.4,24.4+abs(y)*.3)],[(5.8,y+1.7,30.2),(6.2,y+1.3,24.8+abs(y)*.3)]],'rost',.3) for y in(-3.6,0,3.6)])
    # Beine
    for q,v in(('L',1),('R',-1)):
        y=9.5*v; O,U,F='BEIN'+q,'SCH'+q,'FUSS'+q; L=v>0
        b.teil(O,nabe((0,8.7*v,32),3.6,4.,'lack',12,farbe='orange' if L else 'grau',feld=None),brett((0,y,31.5),(2,y,19),4.4,5.8,'panzer',farbe='oliv' if L else 'mennige',feld=(3,3)),kolben((-3.4,y,29.5),(-2.2,y,19.6),1.),
            blatt([[(-2.6,y+3.*v,31),(-.6,y+3.3*v,20.6)],[(3.6,y+3.*v,30.6),(5.2,y+3.3*v,21.6)]],'team' if L else 'lack',.4,**({'wappen':1,'hoehe':5.2,'tinte':(44,38,36)} if L else dict(farbe='tuerkis',ab=.5))))
        b.teil(U,nabe((2,y,18.5),2.9,5.4,'stahl',10),loft([[(x0,y-h,z),(x1,y-h*.75,z),(x1,y+h*.75,z),(x0,y+h,z)] for z,x0,x1,h in((17.5,-.4,3.8,1.7),(13,-2.6,4.2,2.5),(8.5,-3.2,2.8,2.7),(5.5,-2.2,1.2,1.9))],'panzer',farbe='stahl' if L else 'sand',feld=(3,3)),
            leg(prisma([(-5.4,0,.5),(-3,0,1.2),(3,0,1.2),(5.4,0,.5)],-2.7,2.7,'lack',farbe='gelb' if L else 'rot',ab=.4),(3.9,y,12.6),y=83),feder((-4.4,y,17),(-3.6,y,7),1.25,4,.36,6),stab((-4.4,y,18),(-3.6,y,5.6),.55,'zink',5),
            *[stachel((5.6,y+o,17.6),(.9,0,.6),2.2,.45) for o in(-1.4,1.4)])
        b.teil(F,nabe((-1,y,5),2.1,4.6,'stahl',8),prisma([(-6,.9,2.6),(-4.6,.9,4.),(1,.9,4.6),(5,.9,3.4),(7.6,.9,2.)],y-3.6,y+3.6,'panzer',farbe='braun' if L else 'stahl',feld=(4,4)),kiste((.6,y,.5),(13.,7.6,1.),'reifen'),
            *[prisma([(6.6,0,2.6),(8.4,0,2.3),(10.8,0,.35)],y+o-1.,y+o+1.,'stahl') for o in(-2.7,0,2.7)],prisma([(-8.4,0,.5),(-6,0,2.2)],y-1.4,y+1.4,'stahl'))
    # Rumpf: stehender Kessel, leicht nach vorn geneigt
    K=[dreh((0,0,34.5),(0,0,1),[(0,5.5),(1.2,8.),(3.4,9.),(9,9.4),(16,9.4),(18.6,8.4),(20.6,5.),(21.2,.02)],'rost',16,feld=(5,3.6),ab=.62,farbe='mennige',eigen=1)]
    for z,rr in((38.6,9.25),(44.6,9.55),(50.2,9.55)): K.append(dreh((0,0,z),(0,0,1),[(0,rr-.2),(.55,rr+.45),(1.1,rr-.2)],'stahl',16))
    T=[dreh((8.2,0,42.4),(1,0,0),[(0,5.4),(1.9,5.4),(2.5,4.9),(2.5,4.1)],'stahl',14),scheibe((9.6,0,42.4),(1,0,0),4.4,'glut',14)]+[q for y in(-2.7,-.9,.9,2.7) for q in stab((10.5,y,42.4-math.sqrt(19-y*y)),(10.5,y,42.4+math.sqrt(19-y*y)),.42,'stahl',4)]+stab((10.7,-4.2,41.4),(10.7,4.2,41.4),.42,'stahl',4)+kiste((10.4,5.4,42.4),(1.4,1.6,3.),'stahl')
    T+=bogen(9.9,51.0-.0,55.4,-62,34,'team',n=8,d=.5,wappen=1,hoehe=4.2,ort=(.64,.5),tinte=(44,38,36))+bogen(9.7,45.9,49.8,-150,-60,'lack',farbe='gelb',ab=.5,feld=None)+bogen(9.7,39.8,44.4,95,150,'well',ril=.9)
    T+=bogen(9.7,39.9,49.6,48,88,'lack',n=5,farbe='blau',ab=.4,feld=None)       # Kofferraumklappe
    T+=[dreh((9.2,-6.0,48.2),(1,-.6,0),[(0,1.5),(.7,1.5),(.7,1.25)],'zink',9),scheibe((9.7,-6.3,48.2),(1,-.6,0),1.25,'lampe',9,licht=(226,214,180))]                # Manometer
    # Schultertraeger, Ruecken mit Kuehler, Tank und zwei ungleichen Auspuffrohren
    T+=brett((-1,-14.5,51.5),(-1,14.5,51.5),4.4,4.2,'panzer',farbe='gelb',feld=(5,4))+kiste((-9.6,.6,44),(2.6,12,12),'gitter')+kiste((-9.4,.6,50.4),(3.4,13,1.4),'stahl')+kiste((-9.4,.6,37.6),(3.4,13,1.4),'stahl')+leg(tonne(2.4,9.5,'rot'),(-12.6,-4.4,38))+leg(tonne(1.5,8.,'zink'),(-12.3,1.4,38.6))
    T+=schlauch([(-9.4,5.4,46),(-12,5.6,48),(-11,5,54),(-9.5,4.5,60),(-9.5,4.5,66.5)],1.25,'rost',8)+[dreh((-9.5,4.5,65),(0,0,1),[(0,1.3),(.3,1.7),(2.,1.9),(2.,1.4),(.6,1.2)],'stahl',8),scheibe((-9.5,4.5,65.8),(0,0,1),1.3,'schwarz',8)]
    T+=schlauch([(-9.4,-3,50),(-10.4,-3.4,54),(-9.5,-3.5,58),(-9.5,-3.5,61.6)],1.05,'rost',7)+[dreh((-9.5,-3.5,60),(0,0,1),[(0,1.1),(.3,1.45),(1.8,1.55),(1.8,1.1)],'stahl',7),scheibe((-9.5,-3.5,61.3),(0,0,1),1.2,'schwarz',7)]
    T+=schlauch([(-9,7,40),(-4,11,41),(3,10.4,39),(7.6,6.6,38)],.6,'seil',5)
    b.teil('TORSO',K,T)
    # Kopf: Schnauze eines Kleinwagens mit ungleichen Scheinwerfern und Haifischzaehnen
    k=dict(farbe='tuerkis',ab=.42,feld=None); H_=loft([[(x,-h,z0),(x,-h,z1),(x,-h*.72,z2),(x,h*.72,z2),(x,h,z1),(x,h,z0)] for x,h,z0,z1,z2 in((-2.4,3.6,55.4,58.6,60.4),(2,4.6,55.2,59.2,61.4),(5.2,4.9,55.2,59.,60.8),(8.2,4.5,55.6,58.4,59.4))],'lack',**k)
    H_+=kiste((8.4,0,56.6),(.5,8.4,1.8),'gitter')+kiste((8.2,0,55.2),(1.6,9.8,.9),'stahl')+[q for i in range(6) for q in stachel((8.8,-3.75+1.5*i,55.),(.25,0,-1),1.9,.42)]+scheinwerfer((9.6,2.7,59.4),(1,.08,-.12),2.2)+scheinwerfer((9.2,-2.9,59.),(1,-.1,-.12),1.25)
    H_+=prisma([(3,60.8,61.8),(9.4,60.9,61.5)],-.2,4.9,'rost')+stab((-1.6,-3,60),(-3.4,-3.6,66),.16,'stahl',3)+[dreh((0,0,53.4),(0,0,1),[(0,3.4),(1.,2.8),(2.2,3.4)],'reifen',9)]+[q for x in(-1.6,.8,3.2) for q in stachel((x,0,60.6+(x>0)*.5),(-.35,0,1),2.6,.55)]
    b.teil('KOPF',H_)
    # rechter Arm: Nagelkanone, Autotuer als Schulter
    b.teil('OARMR',nabe((0,-15.6,51),3.2,4.4,'stahl',10),brett((0,-17,50),(-1,-17,39),3.2,4.,'panzer',farbe='stahl',feld=(3,3)),kolben((2.6,-17,49),(2.,-17,40.4),.8,farbe='rot'),
        leg(blatt([[(-6.4,0,-5.6),(-6.2,-.6,.6),(-4.2,-.1,4.6)],[(0,-.5,-6.),(0,-1.2,.6),(0,-.6,5.4)],[(6.2,0,-5.4),(6.4,-.5,.6),(5.4,0,4.)]],'team',.5,wappen=1,hoehe=7.4,tinte=(44,38,36)),(0,-20.2,52.4),x=14),leg(kiste((3.6,-.9,.6),(1.8,.5,.5),'zink'),(0,-20.4,52.4),x=14),*[leg(stachel((x,-.45,3.9),(0,-.1,1),3.8,.6),(0,-20.2,52.4),x=14) for x in(-3,0,3.2)])
    y=-17
    b.teil('UARMR',nabe((-1,y,38),2.7,5.6,'stahl',10),kiste((4,y,38.4),(12,5.,5.4),'panzer',farbe='gelb',feld=(4,3),ab=.3),[dreh((3.2,y-3.4,33.4),(0,1,0),[(0,.02),(0,4.),(.5,4.4),(6.3,4.4),(6.8,4.),(6.8,.02)],'zink',12,eigen=1),scheibe((3.2,y-3.5,33.4),(0,-1,0),2.6,'glas',10,farbe='stahl'),scheibe((3.2,y+3.5,33.4),(0,1,0),2.2,'schwarz',8)],
        leg(leg(tonne(1.7,10.,'blau'),(0,0,-5)),(3.4,y+.4,43.),y=90),rohr((9,y,41.4),(9,y,43),.5,'stahl',5),[dreh((8.6,y,38.5),(1,0,0),[(0,3.1),(.4,3.4),(1.8,3.4),(2.2,2.9),(2.2,.02)],'stahl',10)],schlauch([(-2.4,y+.6,43),(-5,y,41),(-4.4,y,36),(-.6,y,33.6)],.55,'seil',5),stab((12,y,42.8),(12,y,45.2),.25,'stahl',3),kiste((2,y-2.7,39),(6,.3,2.2),'warn'))
    LL=[q for i in range(3) for q in [dreh((10.4,y+1.7*math.cos(i*2.094+.5),38.5+1.7*math.sin(i*2.094+.5)),(1,0,0),[(0,.85),(13.2,.85),(13.2,1.15),(14.8,1.15)],'stahl',7),scheibe((25.2,y+1.7*math.cos(i*2.094+.5),38.5+1.7*math.sin(i*2.094+.5)),(1,0,0),1.12,'rohrmund',7)]]
    b.teil('LAUF',LL,*[[dreh((x,y,38.5),(1,0,0),[(0,1.),(0,2.9),(.8,2.9),(.8,1.)],'rost',8)] for x in(14.5,20.5)])
    # linker Arm: Rammzylinder mit Greifer, Traktorreifen als Schulter
    y=18.5
    b.teil('OARML',nabe((0,16,51),3.6,5.,'stahl',10),brett((0,18.5,50),(-1,18.5,38),4.2,5.,'panzer',farbe='rot',feld=(4,4)),kolben((3.4,18.5,48),(2.4,18.5,39.6),1.05),leg([dreh((0,-2.6,0),(0,1,0),[(0,3.6),(0,6.),(.9,7.3),(4.3,7.3),(5.2,6.),(5.2,3.6)],'reifen',14),scheibe((0,2.2,0),(0,1,0),3.8,'felge',12),scheibe((0,-2.2,0),(0,-1,0),3.8,'felge',12)],(0,19.5,54.6),x=62),*[leg(stachel((5*math.cos(a),2.2,5*math.sin(a)),(.5*math.cos(a),1,.5*math.sin(a)),3.6,.7),(0,19.5,54.6),x=62) for a in(.3,1.35,2.4,3.44,4.5,5.55)])
    b.teil('UARML',nabe((-1,y,37),3.2,6.4,'stahl',10),[dreh((-3.6,y,37),(1,0,0),[(0,.02),(0,3.2),(.5,3.9),(3,3.9),(3.2,3.4),(12.6,3.4),(12.8,4.1),(15,4.1),(15.4,3.3),(15.4,.02)],'lack',12,farbe='orange',ab=.34,feld=None,eigen=1)],
        *[kolben((-1,y+3.9*c_,37+3.9*s_),(11,y+3.7*c_,37+3.7*s_),.75,.7,'stahl') for c_,s_ in((.72,.72),(-.72,.72))],kiste((4,y,41.3),(5,3,1.6),'warn'),bogen(3.7,-3,3,0,1,'stahl',n=2)[:0],schlauch([(-3,y,40),(-6,y,42),(-5.6,y,36),(-3.6,y,34.6)],.6,'seil',5))
    b.teil('FAUST',rohr((4,y,37),(12.5,y,37),2.2,'zink',9),[dreh((11.6,y,37),(1,0,0),[(0,2.4),(.3,4.4),(3.4,4.8),(3.8,4.2),(3.8,.02)],'stahl',10),dreh((15.2,y,37),(1,0,0),[(0,2.4),(2.4,2.1),(4.6,.02)],'rost',6)],*[kiste((16,y+o,37+z),(2.6,1.1,2.6),'panzer',farbe='gelb',feld=None) for o in(-2.9,2.9) for z in(3.2,-3.2)])
    for n,v in(('KLAUE1',1),('KLAUE2',-1)):
        z=37+3.2*v; Q=[]
        for o in((-2.5,0,2.5) if v>0 else (-1.3,1.3)):
            U=[(15.2,z-1.,z+1.2),(18.4,z+(.2 if v>0 else -2.2),z+(2.6 if v>0 else -.2)),(21.8,z+(.2 if v>0 else -1.9),z+(1.9 if v>0 else -.2)),(24.4,z-(2. if v>0 else .4),z+(.4 if v>0 else 2.)),(25.6,z-(4.2 if v>0 else -3.8),z-(3.8 if v>0 else -4.2))]; Q+=prisma(U,y+o-.75,y+o+.75,'stahl')
        b.teil(n,Q,brett((17,y-3.4,z),(17,y+3.4,z),1.4,1.4,'stahl'),brett((21,y-3.2,z+v*.9),(21,y+3.2,z+v*.9),1.2,1.,'rost'))
    # ------------------------------------------------ Bewegungen
    sn=lambda t,k=1,p=0:math.sin(2*math.pi*(k*t+p)); KN=lambda q:A_(b.knochen[q][0])
    def stand(P,dz=-1.6,vor=2.5,breit=1.2):
        for q,v in(('L',1),('R',-1)): b.ik(P,'BEIN'+q,'SCH'+q,'FUSS'+q,KN('FUSS'+q)+(vor*v,breit*v,0),1)
    def sta(t):
        z=.35*sn(t)+.10*sn(t,10); P={'BECKEN':(I3,(0,0,-1.8+z*.6)),'TORSO':(dm(1.2*sn(t),5+1.1*sn(t,1,.1),.35*sn(t,9)),(0,0,z*.4+.12*sn(t,15))),'KOPF':(dm(13*sn(t,1,.2)*abs(sn(t,.5)),-3+2*sn(t,2),0),(0,0,.1*sn(t,12))),
            'OARMR':(dm(0,8+1.5*sn(t),4),0),'UARMR':(ry(14+2*sn(t,1,.15)),0),'OARML':(dm(0,6-1.5*sn(t),-4),0),'UARML':(ry(38+2.5*sn(t,1,.3)),0),'KLAUE1':(ry(-6-9*max(0,sn(t,2))**3),0),'KLAUE2':(ry(6+9*max(0,sn(t,2))**3),0)}; stand(P); return P
    A=11.; D=.56
    def fuss(u):
        """Fussweg: u 0..D am Boden, dann Schwung; -> x, z, Neigung"""
        u%=1
        if u<D: s=u/D; return A-2*A*s,0.,-0.
        s=(u-D)/(1-D); return -A+2*A*weich(s),5.2*math.sin(math.pi*s)**.8,26*math.sin(math.pi*min(1,s*1.35))*(1 if s<.74 else 0)-13*puls(s,.45,.8,1.)
    def wal(t):
        P={'BECKEN':(dm(5*sn(t,1,.25-D/2+.0),4,2.4*sn(t,1,-.02)),(0,1.7*sn(t,1,-.02),-3.6+.95*sn(t,2,.06))),'TORSO':(dm(-10*sn(t,1,.25-D/2),7+1.8*sn(t,2,.1),-2.4*sn(t,1,-.02)),(0,0,.25*sn(t,2,.3))),'KOPF':(dm(4*sn(t,1,.25-D/2),-6-1.6*sn(t,2,.1),0),0),
            'OARMR':(dm(0,4+13*sn(t,1,.25-D/2),4),0),'UARMR':(ry(6+5*sn(t,1,.15)),0),'OARML':(dm(0,4-17*sn(t,1,.25-D/2),-4),0),'UARML':(ry(26-9*sn(t,1,.1)),0),'KLAUE1':(ry(-8),0),'KLAUE2':(ry(8),0)}
        for q,v,o in(('L',1,0.),('R',-1,.5)): x,z,n=fuss(t+o); b.ik(P,'BEIN'+q,'SCH'+q,'FUSS'+q,KN('FUSS'+q)+(x,-1.6*v,z),1,n)
        return P
    def ata(t):
        st=abs(sn(t,2)); zz=.5*sn(t,4); P={'BECKEN':(dm(-7,3,0),(-.5*st,0,-3.2+.15*sn(t,4))),'TORSO':(dm(-9+.7*sn(t,4),2-1.1*st,.4*zz),(-.45*st,0,.15*zz)),'KOPF':(dm(12,-2+.8*zz,0),0),
            'OARMR':(dm(3,-2+1.1*zz,3),(-.8*st,0,0)),'UARMR':(dm(13,-3+1.*zz,0),(-1.2*st,0,0)),'LAUF':(dm(0,0,240*t),(-.9*st,0,0)),'OARML':(dm(0,22,-9),0),'UARML':(ry(6+zz),0),'KLAUE1':(ry(-24),0),'KLAUE2':(ry(24),0)}; stand(P,vor=5.,breit=2.); return P
    def schlag(t):
        """Ramme: ausholen, zustossen, zurueck"""
        a=puls(t,0,.32,.44); s=puls(t,.38,.48,.80); P={'BECKEN':(dm(12*a-10*s,3+7*s,0),(-2*a+3*s,0,-2.6-1.4*s)),'TORSO':(dm(20*a-26*s,5+6*s-3*a,0),0),'KOPF':(dm(-14*a+20*s,-4,0),0),'OARMR':(dm(0,10+14*s,4),0),'UARMR':(ry(14),0),
            'OARML':(dm(0,30*a-46*s+6*(1-a-s),-4-6*a),0),'UARML':(ry(38*(1-a)*(1-s)-14*a+48*s),0),'FAUST':(I3,(7*s-1.5*a,0,0)),'KLAUE1':(ry(-6-30*a+10*s),0),'KLAUE2':(ry(6+30*a-10*s),0)}; stand(P,vor=5.); return P
    b.bewegung('STA',61,sta); b.bewegung('WAL',29,wal); b.bewegung('ATA',13,ata); b.bewegung('ATB',37,schlag); b.zerfall('DIE',55,ata(0),seed=5,wurf=(4,15),v0=20,verz=.35)
    b.weg={'WAL':2*A/D*b.f}; return b
if __name__=='__main__':
    t0=time.time(); b=robo(); b.bemalen(int(os.environ.get('G',1024))); print('gemalt %.0f s'%(time.time()-t0)); S=b.anim; g=lambda a,i:S[a][1][i]; Z='D:/ZH-Messung/general/bilder/mech_robo_'; m=(0,0,31)
    zeige(Z+'rund.png',[(b,g('STA',0),wi,ne,1.2,m) for wi,ne in((30,15),(-35,15),(150,15),(-145,20),(0,5),(90,5),(35,50),(-60,50))],560,560)
    zeige(Z+'gehen.png',[(b,g('WAL',i),-80,5,1.1,m) for i in(0,4,8,12,16,20,24,28)],400,400)
    zeige(Z+'kampf.png',[(b,g('ATA',i),-40,20,1.05,m) for i in(0,3,6)]+[(b,g('ATB',i),50,15,1.05,m) for i in(0,11,17,24)]+[(b,g('DIE',i),-40,30,.9,(0,0,22)) for i in(6,14,24,36,54)],400,400); print(b.weg,'%.0f s'%(time.time()-t0))
