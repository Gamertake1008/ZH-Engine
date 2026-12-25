"""JSBBERG, der grosse Schrottberg: drei Lagen uebereinander (BERG01 unten, BERG02, BERG03 oben), jede fuer sich ausblendbar.
Unten Busse, Panzerwannen, Container; darueber Autos und Waschmaschinen; oben ein Kran, ein Panzerturm und eine Flugzeugduese."""
from mech_kit import *
def waschmaschine(farbe='weiss',a=4.4,h=6.):
    k=dict(farbe=farbe,ab=.22,feld=None); return kiste((0,0,h/2),(a,a,h),'lack',**k)+[dreh((a/2,0,h*.44),(1,0,0),[(0,1.7),(.4,1.7),(.4,1.3)],'stahl',10,farbe='zink'),scheibe((a/2+.12,0,h*.44),(1,0,0),1.35,'glas',10,farbe='stahl')]+kiste((a/2+.05,0,h*.88),(.12,a*.9,.8),'stahl',seiten='X')
def kuehlschrank(farbe='creme'): return kiste((0,0,5),(4.4,5.,10),'lack',farbe=farbe,ab=.3,feld=None)+kiste((2.3,0,7.6),(.3,4.8,4.4),'lack',farbe=farbe,ab=.3,feld=None)+kiste((2.3,0,2.7),(.3,4.8,4.9),'lack',farbe=farbe,ab=.3,feld=None)+stab((2.7,1.9,6),(2.7,1.9,9),.16,'stahl',3)
def ibalken(l=22.,h=1.8,b=1.4,farbe='mennige'): k=dict(farbe=farbe,ab=.55,feld=None); return kiste((0,0,h/2),(l,b,.3),'lack',**k)+kiste((0,0,-h/2),(l,b,.3),'lack',**k)+kiste((0,0,0),(l,.3,h),'lack',seiten='xXyY',**k)
def badewanne(): return loft([[(x,-w_,z),(x,-w_*.8,0),(x,w_*.8,0),(x,w_,z)] for x,w_,z in((-4.6,1.5,2.4),(-3.8,2.1,2.9),(3.6,2.1,2.9),(4.8,1.4,2.6))],'lack',farbe='weiss',ab=.2,feld=None)+kiste((0,0,2.75),(7.4,3.4,.1),'schwarz',seiten='Z')
class Lage:
    """unregelmaessiger Huegel: Hoehe ueber Ort, daran werden die Teile gelegt"""
    def __init__(l,o,rx,ry_,z0,h,seed,steil,platt=0.): l.o=o; l.rx=rx; l.ry=ry_; l.z0=z0; l.h=h; r=np.random.default_rng(seed); l.p=r.uniform(0,6.3,6); l.st=steil; l.platt=platt
    def rand(l,a): p=l.p; return 1+.10*np.sin(2*a+p[0])+.08*np.sin(3*a+p[1])+.05*np.sin(7*a+p[2])
    def punkt(l,q,a):
        p=l.p; g=l.rand(a); z=l.h*(1-max(0,(q-l.platt)/(1-l.platt))**l.st)*(1+.13*math.sin(5*a+p[3])*q)*(1+.10*math.sin(q*8+p[4]+2*a)); return A_((l.o[0]+q*l.rx*g*math.cos(a),l.o[1]+q*l.ry*g*math.sin(a),l.z0+z*(1 if q<1 else 0)-(.5 if q==1 else 0)))
    def flaeche(l,n=16):
        """Gitter in x und y (kein Strahlenkranz, sonst laeuft das Bild im Gipfel zusammen)"""
        W=np.linspace(-1,1,n+1); return [Stueck([[l.punkt(max(abs(u),abs(v)),math.atan2(v,u)) for v in W] for u in W],'halde',('dir',0,0,1),eigen=1,dichte=.85)]
    def neig(l,q,a):
        e=.04; p,q1,a1=l.punkt(q,a),l.punkt(min(.99,q+e),a),l.punkt(q,a+.08); n=np.cross(q1-p,a1-p); n/=np.linalg.norm(n); return p,n if n[2]>0 else -n
def lege(l,T,q,a,dreh_,tief=1.2,m=1.,kipp=1.):
    """Teil auf den Hang: kippt mit dem Gelaende"""
    p,n=l.neig(q,math.radians(a)); n=A_((n[0]*kipp,n[1]*kipp,n[2])); n/=np.linalg.norm(n); e=A_((math.cos(math.radians(dreh_)),math.sin(math.radians(dreh_)),0)); e=e-n*(e@n); e/=np.linalg.norm(e); R=np.stack([e,np.cross(n,e),n],1); O=[]
    for s in T: t=copy.copy(s); t.P=(s.P*m-(0,0,tief))@R.T+p; t.N=s.N@R.T; t.gr=tuple(g*m for g in s.gr); O.append(t)
    return O
def klein(l,r,n,von=.1,bis=1.):
    S=[]
    for i in range(n):
        q=math.sqrt(r.uniform(von*von,bis*bis)); q=min(q,.98); a=r.uniform(0,360); f=AUTOF[r.integers(len(AUTOF))]; w_=r.integers(9)
        T=[lambda:leg(platte(r.uniform(3,6),r.uniform(2,4),('rost','lack','well','flug')[r.integers(4)]),x=90+r.uniform(-25,25)),lambda:leg(rad(1.7,1.2,9),(0,0,1.),x=r.uniform(40,90)),lambda:stab((0,0,-1.5),(r.uniform(-2,2),r.uniform(-2,2),r.uniform(3,6)),.24,'rost',3),lambda:waschmaschine(('weiss','creme','zink')[r.integers(3)]),lambda:leg(fass(f),(0,0,1.4),x=r.uniform(0,90)),
           lambda:leg(kiste((0,0,0),(3.6,.5,5.),'lack',farbe=f,ab=.45),(0,0,1),x=r.uniform(50,85)),lambda:rohr((-3,0,.8),(3,.6,1.6),.55,'rost',6),lambda:leg(reifen(2.3,1.6,10),(0,0,1.2),x=r.uniform(-30,30)),lambda:brett((-3.4,0,1),(3.4,0,1.6),1.,1.,'stahl')][w_](); S+=lege(l,T,q,a,r.uniform(0,360),.9,r.uniform(.8,1.1))
    return S
def berg():
    b=Mech('JSBBERG',1.,31); r=b.rng; b.rad=46
    for k in('BERG01','BERG02','BERG03'): b.kn(k,(0,0,0))
    A=Lage((0,0),40,35,0,14.5,4,1.35,.30); B_=Lage((-2,1),27,23.5,9.5,14.5,8,1.5,.22); C=Lage((-3,2.5),15.5,14,20,11.5,15,1.35,.05)
    # unten: das Schwere
    S=A.flaeche(18); L=lambda *a,**k:S.extend(lege(A,*a,**k))
    L(bus(32,'gelb'),.76,-62,-6,1.6,.92); L([s for s in wanne('oliv',25) if s.stil!='felge' and not(s.stil=='reifen' and s.zu)],.74,28,118,1.8,.92); L(container(22,'blau',text='88'),.78,150,64,1.8,.86); L(leg(auto('van','weiss',False),(0,0,0)),.80,-112,20,1.,.95); L(auto('limo','rot'),.84,-18,75,1.,.95); L(flach('gruen',2.6,r),.90,75,160,.6); L(auto('pickup','orange',False),.80,95,190,1.1,.95); L(flach('tuerkis',2.6,r),.92,205,110,.6)
    L(leg(panzerturm('sand',nr='41')+leg(kanone(14),(6,0,2),y=-3),(0,0,0),x=8),.92,238,205,1.,.85); L(auto('kombi','blau',False),.80,-145,115,1.1,.95); L(leg(triebwerk(14,3.),(0,0,2.4)),.92,4,100,.8); L(reifenstapel(3,2.6,1.7,r),.97,52,0,.6); L(reifenstapel(2,2.6,1.7,r),1.-.02,-35,0,.5); L(reifenstapel(3,2.4,1.5,r),.97,178,0,.4)
    L(ibalken(26),.70,58,20,-1.6,kipp=.6); L(ibalken(20,farbe='gelb'),.86,-88,-20,-3.,kipp=1.3); L(leg(traeger((-10,0,0),(10,0,0),2.6,n=4,farbe='gelb',quer=False),(0,0,1.)),.88,122,20,.2); L(badewanne(),.97,-52,40,.4); L(kuehlschrank(),.93,18,-10,1.,kipp=1.6); L(flach('rot',2.6,r),.12,20,35,.9); L(flach('creme',2.6,r),.36,190,120,1.); L(leg(kiste((0,0,0),(5,.5,5),'lack',farbe='gelb',ab=.45),(0,0,1),x=80),.30,-70,10,.3); L(leg(reifen(2.6,1.7,10),(0,0,1.)),.34,80,0,.3); S+=klein(A,r,28,.62,1.02); b.teil('BERG01',S)
    # Mitte: Autos kreuz und quer, Haushaltsgeraete
    S=B_.flaeche(14); L=lambda *a,**k:S.extend(lege(B_,*a,**k))
    L(auto('kombi','creme',False),.68,-50,12,1.2,.95); L(auto('limo','tuerkis',False),.66,35,95,1.2,.95); L(auto('van','orange',False),.66,128,160,1.3,.95); L(leg(auto('limo','gelb'),x=172),.66,-125,-30,-4.6,.95); L(flach('rot',2.6,r),.84,82,10,.5); L(flach('weiss',2.6,r),.86,-88,-8,.5); L(flach('blau',3.,r),.80,185,95,.5); L(leg(wuerfel(6.5,'blau')),.86,-14,20,1.); L(leg(wuerfel(6),z=20),.90,158,40,1.)
    L(ibalken(24,farbe='mennige'),.60,-8,60,-2.4,kipp=.4); L(leg(traeger((-9,0,0),(9,0,0),2.2,n=4,farbe='rot',quer=False),(0,0,1.),y=-14),.70,205,30,0.); L(kuehlschrank('weiss'),.80,60,45,1.); L(flach('orange',2.6,r),.10,0,80,1.); L(leg(reifen(2.4,1.6,10),(0,0,1.)),.36,-160,0,.3); L(leg(propeller(6.5),(0,0,2),y=-50),.86,-32,-32,0.); S+=klein(B_,r,20,.45,1.); b.teil('BERG02',S)
    # oben: Kranausleger als Wahrzeichen, Panzerturm auf dem Gipfel, haengendes Auto
    S=C.flaeche(10); L=lambda *a,**k:S.extend(lege(C,*a,**k))
    S+=leg(panzerturm('oliv',nr='13')+leg(kanone(15),(6,0,2),y=-10),(-2.5,2,30.4),z=-52,x=9,y=6); L(auto('pickup','rot',False),.62,-70,25,1.3,.95); L(auto('limo','blau',False),.66,140,60,1.2,.92); L(leg(auto('limo','creme',False),x=90),.70,28,110,-2.6,.9); L(flach('gelb',2.6,r),.82,215,125,.4)
    t0,t1=A_((-9,6,26.)),A_((-16.5,14,45.)); S+=traeger(t0,t1,3.,2.,6,.28,'gelb',stil='stahl')+traeger(t1,t1+(12,-9,3.6),2.,1.3,5,.24,'gelb')+seil(t1+(12,-9,3.6),(-4.5,5,40.2),0,.16)+leg([dreh((0,0,0),(0,0,1),[(0,1.),(.6,2.7),(1.8,2.7),(2.3,.8),(3.2,.4)],'stahl',10)],(-4.5,5,37.2))
    S+=klein(C,r,11,.35,1.); b.teil('BERG03',S)
    return b
class Lagen:
    """Kontaktschatten je Lage: die unteren wissen nichts von den oberen, sonst blieben nach dem Abtragen dunkle Flecken"""
    def __init__(l,b,at): H={}; [H.__setitem__(k,Hoehe([s for s in b.S if s.knochen<=k])) for k in b.knochen]; l.i=iter([H[s.knochen] for i,s in enumerate(at.L) if not at.geteilt[i]])
    def ao(l,p,n): return next(l.i).ao(p,n)
def dateien(b,G=2048):
    P={}; at=Atlas(b.S,G); b.bild=None
    for z in('','S'):
        X=at.male(7,0,z=='S',Lagen(b,at)); n=b.N+('_S' if z else ''); P[f'Art/Textures/{n}.dds']=dds(X); b.__dict__['bild'+z]=X; m=Modell(n,b); zahl={}
        for k in b.knochen: D=netz([s for s in b.S if s.knochen==k]); zahl[k]=len(D[3]); m.netz(k,k,D,'blech',n+'.tga',attrs=w.MESH_FLAG_CAST_SHADOW)
        P.update(m.datei())
    al=np.concatenate([s.P.reshape(-1,3) for s in b.S]); print(b.N,zahl,sum(zahl.values()),'Dreiecke, Masse',al.min(0).round(1),al.max(0).round(1),{k:round(max(s.P[...,2].max() for s in b.S if s.knochen==k),1) for k in b.knochen},'Pkt/E %.1f'%at.D,flush=True); return P
def schau(b,datei,L,B=700,H=520,spalten=3):
    I=[]
    for wi,ne,bis,sch in L: V,N,U,F=netz([s for s in b.S if s.knochen<='BERG0%d'%bis]); V=np.concatenate([V,A_([(46,46,0),(-46,-46,0),(0,0,48)],float)]); N=np.concatenate([N,np.zeros((3,3))]); U=np.concatenate([U,np.zeros((3,2))]); I.append(vorschau([(V,N,U,F,b.bildS if sch else b.bild,(1.05,1.04,1.02))],B=B,H=H,winkel=wi,neig=ne,zoom=1.2,mitte=(0,0,16),grund=(150,128,92) if not sch else (205,210,220)))
    write_png(datei,np.ascontiguousarray(np.concatenate([np.concatenate(I[i:i+spalten],1) for i in range(0,len(I),spalten)])))
if __name__=='__main__':
    t0=time.time(); b=berg(); dateien(b,int(os.environ.get('G',2048))); schau(b,'D:/ZH-Messung/general/bilder/mech_berg.png',[(-40,35,3,0),(50,35,3,0),(140,35,3,0),(-130,35,3,0),(-40,35,2,0),(-40,35,1,0),(50,35,1,0),(140,30,2,0),(-40,35,3,1)]); print('%.0f s'%(time.time()-t0))
