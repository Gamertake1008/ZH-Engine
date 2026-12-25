"""JBBWERKT: Teleskop-Schiebetor des Panzerwerks als eigenes Modell. Vier Panzerblaetter, je zwei fahren nach links und rechts in die Taschen der Torpfeiler; zwei gelbe Drehleuchten.
Bewegungen AUF und ZU, je 45 Bilder. Die Masse gelten auch fuer den Torbau in bau_werk.py."""
from bau_teile import *
CY=13.; WEIT=12.1; FRONT=26.6; HOCH=17.8; INNEN_X=-14.; TX=(23.75,24.95); BW=6.35; ZU_,ZO=.52,18.7; TASCHE=7.; HUB_=(12.45,6.45)      # Mitte y, halbe Weite, Vorderkante, Sturz, Tiefe frei, Ebenen (innen, aussen), Blattbreite, Hoehen, Taschentiefe, Weg der Blaetter
LEUCHTE=[(FRONT+1.0,CY-WEIT-4.,20.6),(FRONT+1.0,CY+WEIT+4.,20.6)]
def ort(i):
    """Blatt i: 0/1 rechts (-y) innen/aussen, 2/3 links (+y)"""
    v=-1 if i<2 else 1; k=i%2; return TX[k],CY+v*(BW/2-.02+k*(WEIT-BW+.12)),v
def drehleuchte(x,y,z):
    fest=kiste((x-.2,y,z-.35),(1.5,1.3,.3),'glattstahl',farbe='dunkel')+drehk((x,y,z-.2),(0,0,1),[(0,.62),(.3,.62)],'glattstahl',10,farbe='dunkel')+scheibe((x,y,z+.1),(0,0,1),.62,'metall',10); O=[]
    for k in range(10): a0,a1=2*math.pi*k/10,2*math.pi*(k+1)/10; O.append(Stueck([[(.55*math.cos(a0),.55*math.sin(a0),.1),(.5*math.cos(a0),.5*math.sin(a0),1.15)],[(.55*math.cos(a1),.55*math.sin(a1),.1),(.5*math.cos(a1),.5*math.sin(a1),1.15)]],'lampe',(math.cos(a0),math.sin(a0),0),farbe=(255,176,40) if k<5 else (150,84,20)))
    return fest,leg(O+scheibe((0,0,1.15),(0,0,1),.5,'lampe',10,farbe=(214,136,34)),(x,y,z))
def blatt_(v,k):
    """ein Torblatt, Mitte in 0: Panzerplatte, Rippen, Warnkante, Rollen"""
    h=ZO-ZU_; O=kiste((0,0,0),(.5,BW,h),'stahl',stile={'x':'glattstahl'},farbe='gruen',platte=(3.1,3.),eigen=1)
    for z in(-6.2,-1.,4.2): O+=kiste((.33,0,z),(.18,BW-.3,.42),'glattstahl',farbe='hell')
    O+=kiste((.32,0,-h/2+.75),(.16,BW-.1,1.3),'warn',seiten='XyYzZ',breit=2.2)+[s for y in(-2.6,0,2.6) for s in kiste((-.36,y,0),(.22,.5,h-.4),'glattstahl',farbe='dunkel')]
    O+=kiste((.33,0,1.55),(.16,BW-1.,4.),'team',seiten='XyYzZ')
    if k==0: O+=kiste((.05,-v*BW/2,0),(.72,.26,h-.1),'warn',breit=1.6)+kiste((.34,-v*(BW/2-1.1),-3.6),(.14,.9,1.6),'glas',seiten='XyYzZ',rahmen=.12)
    else: O+=kiste((.05,-v*BW/2,0),(.7,.24,h-.1),'glattstahl',farbe='hell')
    return O+[s for y in(-2.3,2.3) for s in kiste((0,y,h/2+.12),(.36,1.1,.4),'metall')]
def bau():
    B=Bau('JBBWERKT'); zm=(ZU_+ZO)/2
    for i in range(4): x,y,v=ort(i); kn=f'TOR{i+1:02d}'; B.knochen[kn]=((x,y,zm),None); B.dazu(leg(blatt_(v,i%2),(x,y,zm)),kn=kn)
    for i,p in enumerate(LEUCHTE): kn=f'LICHT{i+1:02d}'; B.knochen[kn]=(p,None); f,d=drehleuchte(*p); B.dazu(f); B.dazu(d,kn=kn)
    N=45; e=lambda t:t*t*(3-2*t); W=[e(t/(N-1)) for t in range(N)]
    for name,w_ in(('AUF',W),('ZU',W[::-1])):
        K={f'TOR{i+1:02d}':[('Y',[ort(i)[2]*max(0.,HUB_[0]*q-(HUB_[0]-HUB_[1]) if i%2 else HUB_[0]*q) for q in w_])] for i in range(4)}      # das aeussere Blatt wird erst mitgenommen, wenn das innere dahinter steht
        for i in(0,1): K[f'LICHT{i+1:02d}']=[('Q',[(0,0,math.sin(a/2),math.cos(a/2)) for a in(2*math.pi*2*t/(N-1)*(1-2*i) for t in range(N))])]
        B.anim[name]=(N,K)
    return B
