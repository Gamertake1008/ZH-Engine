"""JSIHUND, der Bluthund: Mopedmotor und Gasflasche als Rumpf, Kettensaege als Rueckgrat, Baerenfalle als Maul, Federbeine, ein rotes Auge,
Auspuff als Schwanz. Gebaut vierfach (etwa 64 lang, 38 hoch), im Spiel 16 lang."""
from mech_kit import *
def saege(x0,x1,z,h=2.6,seed=0):
    """Schwert mit Kette, Zaehne nach oben"""
    n=int((x1-x0)/2.1); S=prisma([(x0,z,z+h),(x1,z,z+h)],-.45,.45,'zink')+kiste(((x0+x1)/2,0,z+h+.25),(x1-x0,1.5,.7),'stahl',farbe='dunkel')
    for i in range(n): x=x0+(i+.5)*(x1-x0)/n; S+=prisma([(x-.75,z+h+.5,z+h+.7),(x+.35,z+h+.5,z+h+2.5),(x+.6,z+h+.5,z+h+.7)],-.5+.5*(i%2),.5*(i%2)+.05,'zink')
    return S
def falle(m,rx,ry_,z,v,zaehne=9,h=1.5):
    """halber Fallenbuegel, Zaehne nach v (1 oben, -1 unten)"""
    A=np.linspace(-math.pi/2,math.pi/2,11); P=lambda a,r=0.:(m[0]+(rx+r)*math.cos(a),m[1]+(ry_+r)*math.sin(a)); G=[[(*P(a,-.55),z-h/2),(*P(a,.55),z-h/2),(*P(a,.55),z+h/2),(*P(a,-.55),z+h/2),(*P(a,-.55),z-h/2)] for a in A]; S=[Stueck(G,'stahl','aussen',zu=True,glatt=False,ab=.55)]
    for i in range(zaehne): a=-1.35+2.7*i/(zaehne-1); l=3.6 if i%2 else 2.6; p=P(a); S+=[dreh((p[0],p[1],z+v*h*.4),(-.10*math.cos(a),-.10*math.sin(a),v),[(0,.85),(l,.03)],'zink',4,glatt=False)]
    return S
def hund():
    b=Mech('JSIHUND',.25,21); b.rad=34
    b.kn('RUMPF',(-8,0,25)); b.kn('BRUST',(1,0,26),'RUMPF'); b.kn('HALS',(11.5,0,28),'BRUST'); b.kn('KOPF',(18.5,0,33),'HALS'); b.kn('KIEFER',(19.5,0,31.2),'KOPF'); b.kn('MAUL',(30,0,32),'KOPF')
    for q,v in(('L',1),('R',-1)):
        b.kn('VO'+q,(8,6*v,26),'BRUST'); b.kn('VU'+q,(3.4,7*v,15.5),'VO'+q); b.kn('VF'+q,(7,7*v,3.6),'VU'+q); b.kn('HO'+q,(-12,6*v,25.5),'RUMPF'); b.kn('HU'+q,(-6.4,7*v,16),'HO'+q); b.kn('HF'+q,(-15.4,7*v,8),'HU'+q)
    b.kn('SCHWANZ',(-17.5,0,28),'RUMPF'); b.kn('SMOKE01',(-31,0,38.5),'SCHWANZ')
    # Hinterleib: Motorblock mit Zylinder, Tank in Spielerfarbe
    b.teil('RUMPF',kiste((-9.4,0,24.6),(13,7.4,7.6),'motor',eigen=1),[dreh((-8,0,24),(-.35,v,.28),[(0,2.4),(4.2,2.4)]+[q for i in range(3) for q in((4.4+i*1.05,3.1),(4.9+i*1.05,3.1),(4.9+i*1.05,2.3))]+[(7.6,2.6),(7.6,.02)],'zink',8) for v in(1,-1)][0:1],
        nabe((-12,0,25.5),2.8,10.8,'stahl',10),[dreh((-6.5,-5.4,23.4),(0,1,0),[(0,.02),(0,3.),(.6,3.5),(1.8,3.5)],'zink',11)],loft([[(x,-h,29),(x,-h*.95,z),(x,0,z+1.),(x,h*.95,z),(x,h,29)] for x,h,z in((-16.4,2.,30.),(-13,3.9,31.6),(-7,4.2,31.8),(-3.2,2.6,30.4))],'team'),saege(-17,-2.4,32.),
        schlauch([(-4,-3.8,22),(-6,-5.6,19.6),(-13,-5.4,19.8),(-18,-3,23),(-18.4,-.6,27)],1.05,'rost',7),kiste((-16.6,0,24),(1.6,6,5),'gitter'))
    # Brustkorb: gluehende Gasflasche hinter Blattfeder-Rippen
    b.teil('BRUST',[dreh((-3.4,0,26),(1,0,.06),[(0,.02),(0,2.4),(1.4,3.9),(11,3.9),(13.2,2.6),(14.4,1.4),(15.6,1.4)],'lack',12,farbe='rot',ab=.4,feld=None,eigen=1),dreh((-4.4,0,26),(1,0,0),[(0,2.6),(2.4,2.6)],'reifen',9)],
        *[[dreh((x,0,25.6),(1,0,.05),[(0,r-.35),(0,r+.25),(1.1,r+.25),(1.1,r-.35)],'stahl',12,ab=.7)] for x,r in((-1.2,5.),(2.0,5.6),(5.2,5.9))],[scheibe((9.6,0,22.6),(1,0,-.6),1.9,'glut',8)],[dreh((9.3,0,22.8),(1,0,-.6),[(0,2.5),(.7,2.5),(.7,1.8)],'stahl',8)],saege(-1.4,10.4,32.),brett((-1,0,30.4),(10,0,30.4),2.4,2.2,'stahl'),
        nabe((8,0,26),2.9,10.8,'stahl',10),*[leg(blatt([[(-4.6,0,-3.6),(-3.6,.9*v,3.4)],[(0,.5*v,-5.),(0,1.6*v,4.6)],[(4.8,0,-3.2),(3.8,.7*v,3.6)]],'team' if v>0 else 'lack',.45,**(dict(wappen=1,hoehe=5.6,tinte=(44,38,36)) if v>0 else dict(farbe='gelb',ab=.45))),(7.6,8.6*v,27.4),y=8) for v in(1,-1)],*[stachel((7+3*i,9.4*v,31.2),(-.2,.35*v,1),2.8,.55) for v in(1,-1) for i in(-1,0,1)])
    b.teil('HALS',nabe((11.8,0,28),2.5,5,'stahl',9),feder((11,0,28),(19,0,33.4),2.3,3,.55,7),stab((11.4,0,28),(18.6,0,33),1.1,'zink',7),kolben((12.4,2.9,26.4),(19,2.5,31.4),.75),[dreh((13.8,0,29.6),(8,0,5),[(0,3.),(0,3.7),(1.3,3.7),(1.3,3.)],'team',10)],*[stachel((14.6+1.6*math.cos(a)*-.5,3.6*math.sin(a),30.2+3.6*math.cos(a)),(-.5*math.cos(a),math.sin(a),math.cos(a)),1.9,.5) for a in(-1.7,-.85,0,.85,1.7)])
    # Kopf: Fallenbuegel oben, Auge in der Mitte, Blechohren
    b.teil('KOPF',nabe((19.2,0,32.6),2.3,10.6,'stahl',9),loft([[(x,-h,z0),(x,-h*.9,z1),(x,h*.9,z1),(x,h,z0)] for x,h,z0,z1 in((16.6,2.6,32,36.4),(20,3.9,33.2,38.6),(24.4,3.4,33.8,37.6),(29.4,1.6,33.8,35.4))],'panzer',farbe='stahl',feld=(4,3)),falle((20,0),13,5.6,33.4,-1),scheinwerfer((27.6,0,38.4),(1,0,-.12),2.7)[:2],[scheibe((27.5,0,38.4),(1,0,-.12),2.5,'lampe',12,licht=(255,54,26)),dreh((27.3,0,38.4),(1,0,-.12),[(0,2.5),(1.1,2.95),(1.1,2.5)],'stahl',10)],
        *[blatt([[(17.6,2.6*v,37),(20.6,3.4*v,37.6)],[(13.6,5.2*v,43.2),(15.4,5.6*v,43.6)]],'rost',.35) for v in(1,-1)],kiste((20,0,39.),(5,1.1,1.4),'warn'))
    b.teil('KIEFER',falle((20,0),11.8,4.9,30.4,1,8),brett((19.6,-4.6,30.6),(19.6,4.6,30.6),1.5,1.6,'stahl'),brett((20,0,30.2),(31,0,30.2),1.5,.8,'rost'),kolben((16.4,1.4,29.),(25,1.2,30.),.6,.6,'rot'))
    # Beine: Blattfeder oben, Schraubenfeder unten, Pfoten aus Klauenhaemmern
    for q,v in(('L',1),('R',-1)):
        for n,o,u,f,z in(('V',(8,7*v,26),(3.4,7*v,15.5),(7,7*v,3.6),0),('H',(-12,7*v,25.5),(-6.4,7*v,16),(-15.4,7*v,8),0)):
            o,u,f=map(A_,(o,u,f)); hi=n=='H'; d=f-u; d=d/np.linalg.norm(d)
            b.teil(n+'O'+q,nabe(o,2.7 if hi else 2.4,3.2,'stahl',9),brett(o,u,2.6,4.4 if hi else 3.4,'panzer',farbe=('orange' if v>0 else 'oliv') if hi else 'stahl',feld=(3,3),ab=.4),kolben(o+(2.6,0,-1.6) if not hi else o+(3.4,0,-.4),u+(1.6,0,1.8),.6,.6,'gelb'))
            b.teil(n+'U'+q,nabe(u,2.,3.4,'stahl',9),stab(u,f,.95,'zink',6),feder(u+d*2.2,f-d*.8,1.75,4,.42,6,'stahl' if v>0 else 'rost'),[dreh(u+d*1.6,d,[(0,.9),(0,2.2),(.8,2.2),(.8,.9)],'stahl',8)])
            if not hi: b.teil(n+'F'+q,nabe(f,1.6,3.,'stahl',8),prisma([(5,.3,2.),(6.4,.2,4.6),(8.6,.2,3.6),(10.6,.2,1.6)],7*v-1.9,7*v+1.9,'reifen'),*[prisma([(9.8,.5,2.6),(11.6,.6,2.1),(13.4,0,.3)],7*v+k-.45,7*v+k+.45,'zink') for k in(-1.4,0,1.4)])
            else: b.teil(n+'F'+q,nabe(f,1.7,3.,'stahl',8),brett(f,(-12.6,7*v,1.8),2.2,2.6,'panzer',farbe='stahl',feld=None),prisma([(-14.6,.3,1.8),(-13,.2,3.8),(-10.6,.2,3.2),(-8.8,.2,1.4)],7*v-1.9,7*v+1.9,'reifen'),*[prisma([(-9.6,.5,2.4),(-7.8,.6,2.),(-6,0,.3)],7*v+k-.45,7*v+k+.45,'zink') for k in(-1.4,0,1.4)])
    b.teil('SCHWANZ',schlauch([(-17.6,0,27.6),(-20.6,0,28.4),(-24.4,0,31),(-27.6,0,34.4),(-30.4,0,38)],1.15,'rost',7),[dreh((-26.2,0,32.8),(-1,0,1.2),[(0,1.2),(.4,1.9),(3.6,1.9),(4.,1.2)],'zink',8),dreh((-29.6,0,37.),(-1,0,1.2),[(0,1.2),(1.8,1.8),(1.8,1.2)],'stahl',8),scheibe((-30.4,0,38.),(-1,0,1.2),1.2,'schwarz',8)])
    # ------------------------------------------------ Bewegungen
    sn=lambda t,k=1,p=0:math.sin(2*math.pi*(k*t+p)); KN=lambda q:A_(b.knochen[q][0]); BEINE=[(n,q,v) for n in'VH' for q,v in(('L',1),('R',-1))]
    def beine(P,wo):
        for n,q,v in BEINE: x,z,w_=wo(n,q,v); b.ik(P,n+'O'+q,n+'U'+q,n+'F'+q,KN(n+'F'+q)+(x,0,z),-1 if n=='V' else 1,w_)
    def sta(t):
        P={'RUMPF':(dm(0,1.0*sn(t),.6*sn(t,7)),(0,0,-1.4+.5*sn(t)+.12*sn(t,9))),'BRUST':(dm(3*sn(t,1,.2),-1.2*sn(t),0),0),'HALS':(dm(12*sn(t,1,.1),4*sn(t,2),0),0),'KOPF':(dm(14*sn(t,1,.02),6+3*sn(t,2,.2),9*sn(t,1,.3)),0),'KIEFER':(ry(7+4*sn(t,2,.1)+1.6*sn(t,8)),0),'SCHWANZ':(dm(16*sn(t,3),4*sn(t,2),0),(0,0,.1*sn(t,10)))}
        beine(P,lambda n,q,v:((1.5*v,0,0) if n=='V' else (-1.5*v,0,0))); return P
    A=12.5; D=.27; PH={('H','L'):0.,('H','R'):.09,('V','L'):.56,('V','R'):.46}
    def wal(t):
        c=sn(t,1,.30)                      # +1 gesammelt, -1 gestreckt
        P={'RUMPF':(dm(1.5*sn(t),6*sn(t,1,.62)+7*c,0),(0,0,-3.2+2.2*sn(t,2,.10))),'BRUST':(dm(-2*sn(t),-13*c,0),0),'HALS':(ry(8+9*c),0),'KOPF':(dm(0,6-2*sn(t,1,.62)-3*c,2*sn(t)),0),'KIEFER':(ry(13+7*sn(t,1,.4)),0),'SCHWANZ':(dm(6*sn(t),-16*c-6,0),0)}
        def wo(n,q,v):
            u=(t+PH[n,q])%1; m=0 if n=='V' else 2.
            if u<D: s=u/D; return m+A-2*A*s,0.,14*weich(s,.6,1.)
            s=(u-D)/(1-D); return m-A+2*A*weich(s),9.5*math.sin(math.pi*s)**.8,55*math.sin(math.pi*min(1,s*1.25))*(1 if s<.8 else 0)+14*(1-weich(s,0,.15))
        beine(P,wo); return P
    def ata(t):
        d=puls(t,0,.22,.36); s=weich(t,.26,.42)*(1-weich(t,.70,1.)); m=puls(t,.16,.40,.50); r=puls(t,.46,.60,.78)*sn(t,7)
        P={'RUMPF':(dm(3*r,-7*s+5*d,0),(-5*d+13*s,0,-1.4-3.8*d+3.*s)),'BRUST':(dm(6*r,-6*s+6*d,0),0),'HALS':(dm(8*r,10*d+12*s-10*m,0),0),'KOPF':(dm(15*r,3-20*m+8*s,16*r),0),'KIEFER':(ry(5+46*m-6*s*(1-m)),0),'SCHWANZ':(dm(10*r,-14*s,0),0)}
        def wo(n,q,v):
            if n=='V': h=weich(t,.26,.36)*(1-weich(t,.44,.54)); return 14*s,6*h,-20*h+0.
            return 0,0,16*s
        beine(P,wo); return P
    b.bewegung('STA',49,sta); b.bewegung('WAL',15,wal); b.bewegung('ATA',25,ata); b.zerfall('DIE',45,sta(0),seed=9,wurf=(6,20),v0=30,verz=.12); b.weg={'WAL':2*A/D*b.f}; return b
if __name__=='__main__':
    t0=time.time(); b=hund(); b.bemalen(int(os.environ.get('G',1024))); S=b.anim; g=lambda a,i:S[a][1][i]; Z='D:/ZH-Messung/general/bilder/mech_hund_'; m=(0,0,19)
    zeige(Z+'rund.png',[(b,g('STA',0),wi,ne,1.05,m) for wi,ne in((30,18),(-35,18),(150,15),(-90,5),(0,10),(90,5),(35,50),(-60,50))],560,460)
    zeige(Z+'gehen.png',[(b,g('WAL',i),-90,5,1.05,m) for i in range(0,16,2)],400,320)
    zeige(Z+'kampf.png',[(b,g('ATA',i),-60,14,1.,m) for i in(0,5,8,10,12,14,18,22)]+[(b,g('DIE',i),-40,30,.9,(0,0,12)) for i in(3,8,16,44)],400,320); print(b.weg,'%.0f s'%(time.time()-t0))
