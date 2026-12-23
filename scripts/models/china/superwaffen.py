"""Was die drei Superwaffen Chinas ueber die Karte schicken:  python superwaffen.py [Vorschau.png]
  JCSSTURM   Wirbelsturm (drei Huellen aus Staub, Wolkenkranz, fliegende Truemmer), Bewegung JCSSTURM_A
  JCSBLITZ1..3  Blitze
  JCSDRACHE  Drache aus Feuer (Haut ueber einer Kette von Knochen), Bewegung JCSDRACHE_A
  JCSSCHUSS  Geschoss der Schienenkanone
Schreibt SUPER.p neben die Gebaeude; 'bauten_aus.py pack' nimmt es mit."""
import sys,pickle,struct
from bauten_aus import *; from bauten_super import *; from terrainhd import write_png
def tga32(I): h,b=I.shape[:2]; I=np.clip(I,0,255).astype(np.uint8); return struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,b,h,32,8)+I[::-1,:,[2,1,0,3]].tobytes()
def kachel(r,H,B,zy,zx,okt=4):
    """Rauschen, das sich in x wiederholt"""
    A=np.zeros((H,B)); g=0
    for o in range(okt):
        ny,nx=zy*2**o,zx*2**o; R=r.random((ny+2,nx)); y=np.arange(H)/H*ny; x=np.arange(B)/B*nx; i,j=y.astype(int),x.astype(int); fy,fx=(y-i)[:,None],(x-j)[None]; fy,fx=fy*fy*(3-2*fy),fx*fx*(3-2*fx); q=(j+1)%nx
        A+=.5**o*((R[i][:,j]*(1-fx)+R[i][:,q]*fx)*(1-fy)+(R[i+1][:,j]*(1-fx)+R[i+1][:,q]*fx)*fy); g+=.5**o
    return A/g
def sturmbild():
    """Staubstreifen, die sich schraeg um den Trichter ziehen"""
    r=np.random.default_rng(3); H,B=256,1024; A=kachel(r,H,B,7,5,5); yy=np.arange(H); S=np.stack([np.roll(A[y],int(y*1.9)) for y in yy]); F=np.stack([np.roll(kachel_[y],int(y*2.6)) for y in yy]) if (kachel_:=kachel(r,H,B,26,9,3)) is not None else 0
    q=np.clip((S*.62+F*.38-.36)*3.6,0,1); f=c((150,138,120))[None,None]*(.45+.8*F)[...,None]*(.7+.5*S)[...,None]; return np.dstack([f*(.62+.75*q[...,None]),255*np.clip(.30+.95*q,0,1)])
def wolkenbild():
    r=np.random.default_rng(9); G=512; y,x=np.mgrid[-1:1:G*1j,-1:1:G*1j]; d=np.hypot(x,y); a=np.arctan2(y,x); P=kachel(r,256,1024,5,9,5); u=((a/(2*math.pi)+.5+.38*np.sqrt(np.clip(d,0,1)))%1*1023).astype(int); v=(np.clip(d,0,.999)*255).astype(int); q=P[v,u]; m=np.clip((q-.34)*3.2,0,1)*np.clip((1-d)*3.2,0,1)*np.clip((d-.12)*7,0,1)
    return np.dstack([c((104,108,116))[None,None]*(.45+1.0*q)[...,None],255*np.clip(m*1.25,0,1)])
def blitzbild(): x=np.abs(np.linspace(-1,1,32)); k=np.exp(-(x/.16)**2)+.42*np.exp(-(x/.5)**2)*(1-x); return np.repeat(np.repeat(np.clip(k*255,0,255)[None,:,None],64,0),3,2).astype(np.uint8)
def flammenbild():
    r=np.random.default_rng(12); H,B=256,512; A=kachel(r,H,B,8,14,5); y=np.abs(np.linspace(-1,1,H))[:,None]; q=np.clip((A-.30-.34*y**2)*3.4,0,1); return np.clip(np.dstack([q*330,q**1.7*230,q**3.4*120]),0,255).astype(np.uint8)
def roh(m,name,kn,V,U,F,tex,shader,farben,kn_je=None):
    """Netz mit eigenen Eckfarben (mit Deckkraft)"""
    V=np.asarray(V,float); i=m.namen()[kn]; V=V-m.piv[i][1]; m.M.append(w.mesh(m.N,name,V.tolist(),[(0,0,1.)]*len(V),[tuple(map(float,u)) for u in U],[tuple(map(int,t)) for t in F],w.vertex_material('sturm',emissive=(90,90,90)),shader=shader,texture=tex,colors=farben,attrs=w.MESH_FLAG_TWO_SIDED)); m.H.append((i,f'{m.N}.{name}'))
# ---------------------------------------------------------------- Sturm
def sturm():
    P={}; m=Modell('JCSSTURM'); m.kn('CHASSIS',(0,0,0)); K={}; n=180; H=118.
    prof=lambda t:15+50*t**1.6+14*np.exp(-(t/.07)**2)
    for i,(f,tempo,biegung,deck) in enumerate(((1.0,3,7,205),(.76,5,9,240),(.5,7,11,255))):
        kn=f'WIRBEL0{i+1}'; m.kn(kn,(0,0,0),e='CHASSIS'); a,b=22,40; V=[];U=[];C=[];F=[]; w0=i*2.1
        for j in range(a+1):
            t=j/a; o=biegung*math.sin(t*3.6+.4)*(t+.12); R=prof(t)*f; al=deck*min(1,t*9+.25)*min(1,(1-t)*3.2); dunkel=(1.05-.35*t)*(.75 if i==2 else 1); fa=(np.array((214,190,156))*(1-t)+np.array((168,174,188))*t)*dunkel
            for k in range(b+1): q=2*math.pi*k/b; V.append((o*math.cos(w0)+R*math.cos(q),o*math.sin(w0)+R*math.sin(q),t*H)); U.append((k/b*2,1-t)); C.append((*fa,al))
        for j in range(a):
            for k in range(b): p=j*(b+1)+k; F+=[(p,p+1,p+b+2),(p,p+b+2,p+b+1)]
        roh(m,f'HUELLE{i}',kn,V,U,F,'JCSSTURM.tga',w.SHADER_ALPHA_BLEND,C); K[kn]=[('Q',[qa((0,0,1),360*tempo*j/(n-1)) for j in range(n)])]
    for i,(z,R,tempo,al) in enumerate(((H-8,92,1,215),(H+5,62,2,190),(5,66,4,190))):      # Wolkenkranz oben, Staubring unten
        kn=f'WOLKE0{i+1}'; m.kn(kn,(0,0,z),e='CHASSIS'); V=[(0,0,z)];U=[(.5,.5)];F=[]; fa=(124,130,144) if i<2 else (212,186,150)
        for k in range(33): q=2*math.pi*k/32; V.append((R*math.cos(q),R*math.sin(q),z+(10 if i<2 else 3))); U.append((.5+.5*math.cos(q),.5+.5*math.sin(q)))
        F=[(0,k,k+1) for k in range(1,33)]; roh(m,f'KRANZ{i}',kn,V,U,F,'JCSWOLKE.tga',w.SHADER_ALPHA_BLEND,[(*fa,al)]*len(V)); K[kn]=[('Q',[qa((0,0,1),360*tempo*j/(n-1)) for j in range(n)])]
    r=np.random.default_rng(4)
    with stil.fassung('C'):      # Truemmer
        S=[]
        for i in range(5):
            kn=f'SCHUTT0{i+1}'; m.kn(kn,(0,0,0),e='CHASSIS')
            for _ in range(8):
                t=r.uniform(.06,.75); q=r.uniform(0,6.28); R=prof(t)*r.uniform(.95,1.35)+3; p=(R*math.cos(q),R*math.sin(q),t*H); g=r.uniform(.6,1.5); art=r.integers(0,4)
                E=kiste(p,((5*g,1.1*g,.4),(2.6*g,2.6*g,.3),(1.6*g,1.4*g,1.5*g),(4*g,.5,.5))[art],('holz','well','backstein','stahl')[art],r.uniform(0,360),r.uniform(-60,60))
                for s in E: s.knochen=kn
                S+=E
            K[kn]=[('Q',[qa((0,0,1),360*(3+i)*j/(n-1)) for j in range(n)]),('Z',[6*math.sin(2*math.pi*(2*j/(n-1)+i/5)) for j in range(n)])]
        X,_=fertig_(S,256,7,0,0); P['Art/Textures/JCSSCHUTT.tga']=tga(X.astype(np.uint8)); fuelle(m,S,'JCSSCHUTT.tga','JCSSCHUTT.tga')
    P.update(m.datei()); P.update(m.bewegung('JCSSTURM_A',n,K)); P['Art/Textures/JCSSTURM.tga']=tga32(sturmbild()); P['Art/Textures/JCSWOLKE.tga']=tga32(wolkenbild()); return P,m
def blitze():
    P={'Art/Textures/JCSBLITZ.tga':tga(blitzbild())}
    for i in range(3):
        g=np.random.default_rng(20+i); m=Modell(f'JCSBLITZ{i+1}'); m.kn('CHASSIS',(0,0,0)); o=c((g.uniform(-26,26),g.uniform(-26,26),170.)); T=[zackenblitz(o,(0,0,0),11,g,12,2.6)]
        for t in(.35,.55,.7): a=o*(1-t); T.append(zackenblitz(a,a+(g.uniform(-34,34),g.uniform(-34,34),-g.uniform(24,46)),6,g,6,1.2))
        glanz(m,[('CHASSIS',dazu(*T),'JCSBLITZ.tga',(205,225,255)),('CHASSIS',dazu(kreuzglanz((0,0,4),26)),'JCBSCHEIN.tga',(120,170,255))]); P.update(m.datei())
    return P
# ---------------------------------------------------------------- Drache aus Feuer
def feuerdrache():
    n=52; L=190.; x=np.linspace(-L/2-20,L/2-20,n); t=np.linspace(0,1,n); R=np.interp(t,[0,.08,.3,.62,.86,1],[.5,2.2,5.6,7.2,5.8,4.6]); Pk=np.stack([x,0*x,0*x],1); P={}
    with stil.fassung('I'):
        S=drache(Pk,R,(0,0,1),2.7,((.36,2.1),(.76,2.1)),glut=True,maul=34,n=16,zacken=2); X,D=atlas(S,2048,31,rand=2); P['Art/Textures/JCSDRACHE.dds']=dds(np.clip(X*1.12,0,255)); V,No,U,F=netz(S)
    F=np.asarray(F); N='JCSDRACHE'; m=Modell(N); m.kn('CHASSIS',(0,0,0))
    for i in range(n): m.kn(f'GLIED{i:02d}',(x[i],0,0),e='CHASSIS')
    k0=m.namen()['GLIED00']; je=lambda V:np.clip(np.rint((V[:,0]-x[0])/(x[1]-x[0])),0,n-1).astype(int)
    def haut(name,V,No,U,F,tex,mat,**k):
        for j in range(0,len(F),TEIL):
            q,f=np.unique(np.asarray(F)[j:j+TEIL],return_inverse=True); b=je(V[q]); W=V[q]-Pk[b]; m.M.append(w.mesh(N,f'{name}{j//TEIL}',W.tolist(),No[q].tolist(),U[q].tolist(),[tuple(int(a) for a in g) for g in f.reshape(-1,3)],mat,texture=tex,bones=(b+k0).tolist(),**k)); m.H.append((0,f'{N}.{name}{j//TEIL}'))
    haut('LEIB',V,No,U*(1,-1)+(0,1),F,'JCSDRACHE.tga',w.vertex_material('glut',emissive=(150,150,150)))
    A,B_=[],[]; Fl=[]      # Flammenmantel: laengs laufende Baender, hinten hoeher als der Leib
    for q in np.linspace(0,2*math.pi,9)[:-1]:
        d=c((0,math.sin(q),math.cos(q))); hoch_=1+.55*max(0,math.cos(q)); o=len(A)
        for i in range(n):
            for v in(0,1): A.append(Pk[i]+d*(R[i]*.8+v*(R[i]*1.5*hoch_+2.5))-c((v*5.,0,0))); B_.append((i/n*3+q,.5-.48*v))
        for i in range(n-1): p=o+2*i; Fl+=[(p,p+1,p+3),(p,p+3,p+2),(p+3,p+1,p),(p+2,p+3,p)]
    A=np.array(A); haut('FLAMME',A,np.tile((0,0,1.),(len(A),1)),np.array(B_),Fl,'JCSFLAMME.tga',w.vertex_material('flamme'),shader=w.SHADER_ADDITIVE,colors=None)
    P['Art/Textures/JCSFLAMME.tga']=tga(flammenbild())
    b=60; ph=np.arange(b)/b*2*math.pi; kx=2*math.pi/98.; K={}      # laufende Welle, zum Schwanz hin weiter; letztes Bild = erstes Bild minus eins
    am=np.interp(t,[0,.55,.9,1],[17,13,6,3.5]); az=np.interp(t,[0,.6,1],[9,7,2.5])
    y=lambda xx,a,p:a*math.sin(kx*xx+p); zf=lambda xx,a,p:a*math.sin(kx*.8*xx+p+1.1)
    for i in range(n):
        Y=[y(x[i],am[i],p) for p in ph]; Z=[zf(x[i],az[i],p) for p in ph]; Q=[]
        for p in ph: g=math.degrees(math.atan(am[i]*kx*math.cos(kx*x[i]+p))); s=math.degrees(math.atan(az[i]*kx*.8*math.cos(kx*.8*x[i]+p+1.1))); Q.append(tuple(float(v) for v in qm(qa((0,0,1),g*(1 if i<n-1 else .5)),qa((0,1,0),-s))))
        K[f'GLIED{i:02d}']=[('Y',Y),('Z',Z),('Q',Q)]
    P.update(m.datei()); P.update(m.bewegung(N+'_A',b,K)); return P,(V,No,U,F,X)
def schuss():
    P={}
    with stil.fassung('P'):
        S=[dreh((-7,0,0),(1,0,0),[(0,.9),(.6,1.5),(10,1.5),(14,.9),(18,.05)],'stahl',14),scheibe((-7,0,0),(-1,0,0),.9,'leuchte',12),dreh((-3,0,0),(1,0,0),[(0,1.9),(1.2,1.9)],'orange',14),dreh((2,0,0),(1,0,0),[(0,1.7),(.7,1.7)],'blauglut',14)]+[t for q in range(4) for t in kiste((-5.4,2.2*math.cos(q*1.571),2.2*math.sin(q*1.571)),(3.4,.25 if q%2 else 2.2,2.2 if q%2 else .25),'orange')]
        X,_=fertig_(S,256,3,0,0); P['Art/Textures/JCSSCHUSS.tga']=tga(np.clip(hell(X),0,255).astype(np.uint8)); m=Modell('JCSSCHUSS'); m.kn('CHASSIS',(0,0,0)); m.kn('SPUR01',(-9,0,0)); fuelle(m,S,'JCSSCHUSS.tga','JCSSCHUSS.tga')
        V=[];U=[];F=[]
        for a_ in((0,1,0),(0,0,1)): o=len(V); a_=c(a_,float); V+=[c((8.,0,0))-a_*4.5,c((8.,0,0))+a_*4.5,c((-48.,0,0))+a_*1.2,c((-48.,0,0))-a_*1.2]; U+=[(0,.5),(1,.5),(1,.5),(0,.5)]; F+=[(o,o+1,o+2),(o,o+2,o+3),(o+2,o+1,o),(o+3,o+2,o)]
        glanz(m,[('CHASSIS',(V,U,F),'JCSBLITZ.tga',(120,190,255)),('CHASSIS',kreuzglanz((3,0,0),11),'JCBSCHEIN.tga',(120,180,255))]); P.update(m.datei())
    return P
# ---------------------------------------------------------------- was sich ueber der Feuerschale zusammenbraut
def glutwirbel():
    """Glutstreifen, die sich spiralig zur Mitte ziehen"""
    r=np.random.default_rng(15); G=512; y,x=np.mgrid[-1:1:G*1j,-1:1:G*1j]; d=np.hypot(x,y); a=np.arctan2(y,x); u=((a/(2*math.pi)+.5+.62*np.sqrt(np.clip(d,0,1)))%1*1023).astype(int); v=(np.clip(d,0,.999)*255).astype(int)
    q=.6*kachel(r,256,1024,3,9,5)[v,u]+.4*kachel(r,256,1024,9,22,3)[v,u]; q=np.clip((q-.40)*3.4,0,1)*np.clip((1-d)*3.2,0,1)*np.clip(d*7,.25,1); return np.clip(np.dstack([q*300,q**1.6*190,q**3.2*110]),0,255).astype(np.uint8)
def brau():
    """JCSBRAU1..3: Glutwirbel, der mit dem Countdown waechst; ab Stufe 2 steigen Feuerschlangen auf, in Stufe 3 haengt eine gluehende Wolke darueber.
    Lage wie im Gebaeude (SCHALE in bauten_super.py)"""
    P={'Art/Textures/JCSGLUT.tga':tga(glutwirbel())}; ox,oy,oz=SCHALE; n=120
    #        Scheiben: (Hoehe, Radius, Trichtertiefe, Umlaeufe, Helligkeit);  Schlangen: (Zahl, Hoehe, Radius unten, oben, Breite)
    STUFE=(([(2.5,12,1.5,1,120),(4.5,8,1,2,105)],None,None),
           ([(3,15,2.5,1,175),(7,12,2.5,2,150),(11,8,2,2,120)],(2,20,9.5,5.5,1.5),(24,17,150)),
           ([(3,18,3,2,165),(8,16,3,2,135),(14,13,3,3,110),(21,10,3,3,95)],(3,33,11.5,6.5,1.7),(38,33,250)))
    for i,(L,schlange,wolke) in enumerate(STUFE):
        N=f'JCSBRAU{i+1}'; m=Modell(N); m.kn('CHASSIS',(0,0,0)); K={}
        def dreht(kn,z,um,V,U,F,tex,sh,C,auf=0):
            m.kn(kn,(ox,oy,oz+z),e='CHASSIS'); roh(m,'N'+kn[-8:],kn,V,U,F,tex,sh,C); K[kn]=[('Q',[qa((0,0,1),360*um*j/(n-1)) for j in range(n)])]
            if auf: K[kn].append(('Z',[auf*math.sin(2*math.pi*j/(n-1)) for j in range(n)]))
        for k,(z,R,tief,um,hell_) in enumerate(L):
            V=[(ox,oy,oz+z-tief)];U=[(.5,.5)];C=[(hell_,)*3+(255,)]
            for e in(.5,1.):
                for q in np.linspace(0,2*math.pi,33): V.append((ox+R*e*math.cos(q),oy+R*e*math.sin(q),oz+z-tief*(1-e))); U.append((.5+.5*e*math.cos(q),.5+.5*e*math.sin(q))); C.append((hell_,)*3+(255,))
            F=[(0,j,j+1) for j in range(1,33)]+[f for j in range(1,33) for f in((j,j+33,j+34),(j,j+34,j+1))]; dreht(f'SCHEIBE{k}',z,um,V,U,F,'JCSGLUT.tga',w.SHADER_ADDITIVE,C,.5)
        if schlange:
            zahl,H,r0,r1,br=schlange
            for s_ in range(zahl):
                V,U,F,C=[],[],[],[]; t=np.linspace(0,1,30); q=2*math.pi*(s_/zahl+1.35*t); r=r0+(r1-r0)*t; Q=np.stack([ox+r*np.cos(q),oy+r*np.sin(q),oz+1+t*H],1); T=np.gradient(Q,axis=0)
                for quer in(0,1):
                    o=len(V)
                    for j in range(30):
                        a_=np.array((math.cos(q[j]),math.sin(q[j]),0.)) if quer else np.cross(T[j]/np.linalg.norm(T[j]),(math.cos(q[j]),math.sin(q[j]),0)); b_=br*(.35+1.5*math.sin(math.pi*min(1,t[j]*.9+.06)))
                        h=255*min(1,t[j]*6)*min(1,(1-t[j])*3.2)
                        for v in(-1,1): V.append(Q[j]+a_*b_*v); U.append((.5+.48*v,t[j])); C.append((h*.85,h*.40,h*.12,255))
                    F+=[f for j in range(29) for p in(o+2*j,) for f in((p,p+1,p+3),(p,p+3,p+2))]
                dreht(f'SCHLANGE{s_}',0,2,V,U,F,'JCSBLITZ.tga',w.SHADER_ADDITIVE,C)
        if wolke:
            z,R,al=wolke; ring=[(0,-2),(.45,-1),(.8,1.5),(1,4.5)]
            def schirm(dz,R,C0,C1): 
                V=[];U=[];C=[]; F=[]
                for j,(e,h) in enumerate(ring):
                    for q in np.linspace(0,2*math.pi,33): V.append((ox+R*e*math.cos(q),oy+R*e*math.sin(q),oz+z+h+dz)); U.append((.5+.5*e*math.cos(q),.5+.5*e*math.sin(q))); C.append(tuple(np.array(C0)*(1-e)+np.array(C1)*e))
                F=[f for j in range(3) for k in range(32) for p in(j*33+k,) for f in((p,p+33,p+34),(p,p+34,p+1))]; return V,U,F,C
            V,U,F,C=schirm(0,R,(255,120,50,al),(74,44,40,al)); dreht('WOLKE0',z,1,V,U,F,'JCSWOLKE.tga',w.SHADER_ALPHA_BLEND,C,.8)
            V,U,F,C=schirm(-1.2,R*.8,(al,al*.8,al*.7,255),(al*.5,al*.3,al*.2,255)); dreht('WOLKE1',z,2,V,U,F,'JCSGLUT.tga',w.SHADER_ADDITIVE,C,.8)
        glanz(m,[('CHASSIS',kreuzglanz((ox,oy,oz+(3,6,10)[i]),(9,15,23)[i]),'JCBSCHEIN.tga',((90,38,10),(150,62,18),(165,66,18))[i])])
        for kn,z in(('GLUT01',(4,7,11)[i]),('GLUT02',1),('GLUT03',(5,20,38)[i])): m.kn(kn,(ox,oy,oz+z),e='CHASSIS')
        P.update(m.datei()); P.update(m.bewegung(N+'_A',n,K))
    return P
# ---------------------------------------------------------------- Symbole der drei Abschuss-Knoepfe (Reihenfolge wie NAME in china_superwaffen.py)
def symbole_(D):
    s=2; B,H=F_[0]*s,F_[1]*s; g=np.array((255,0,255)); y,x=np.mgrid[:H,:B].astype(float); aus=np.zeros((256,1024,3))
    glut=lambda mx,my,r:np.exp(-((x-mx)**2+(y-my)**2)/r**2)[...,None]
    def fertig(I): I=I.reshape(F_[1],s,F_[0],s,3).mean((1,3)); v,u=np.mgrid[-1:1:F_[1]*1j,-1:1:F_[0]*1j]; return np.clip(I*(1.06-.24*(u*u+v*v))[...,None],0,255)
    # Taifun: Trichter vor dunklem Himmel, Dorf am Horizont, Blitz
    r=np.random.default_rng(2); q=kachel(r,H,B,4,4,5)[...,None]; t=y/H; I=c((38,44,60))*(1-t[...,None])+c((150,150,140))*t[...,None]; I*=.55+.8*q; W=sturmbild(); m_=B*.56+26*np.sin(t*5)*(1-t); br=18+150*np.clip(1-t/.86,0,1)**1.7; u=(x-m_)/br; in_=(np.abs(u)<1)&(t<.88); w_=np.arcsin(np.clip(u,-1,1))/math.pi
    T=W[np.clip((t*255/.9).astype(int),0,255),((w_*.5+t*.9)%1*1023).astype(int)]; k=(.30+.70*np.clip(T[...,3:]/255*1.3,0,1))*np.clip((1-np.abs(u))*3,0,1)[...,None]*in_[...,None]; I=I*(1-k)+k*(T[...,:3]*(1.25-.75*np.clip(u+.2,0,1))[...,None]+20)
    I=I*(1-.75*glut(B*.56,H*.9,90))+c((170,146,112))*.75*glut(B*.56,H*.9,90)*(.6+.7*q)
    for a in range(7): X=a*78-20; Y=H*.93-(a*37%5)*5; I[(np.abs(x-X-34)<30)&(y>Y)]=(30,20,20); I[(y>Y-22+np.abs(x-X-34)*.35)&(y<Y+2)&(np.abs(x-X-34)<46)]=(112,30,22)
    p=[(B*.17,0)]
    for a in range(1,9): p.append((B*.17+r.uniform(-26,26),H*.88*a/8))
    d=np.full((H,B),1e9)
    for (x0,y0),(x1,y1) in zip(p,p[1:]): L=(x1-x0)**2+(y1-y0)**2; v=np.clip(((x-x0)*(x1-x0)+(y-y0)*(y1-y0))/L,0,1); d=np.minimum(d,np.hypot(x-x0-v*(x1-x0),y-y0-v*(y1-y0)))
    I=I+np.exp(-(d/4.5)**2)[...,None]*255+np.exp(-(d/26))[...,None]*c((90,130,220)); aus[:F_[1],:256]=fertig(np.clip(I,0,255))
    # Schienenkanone im Moment des Schusses
    with stil.fassung('P'): G=bau('NM','P'); S=G.teile['T']['S']; X,_=atlas(S,1024,5,rand=2)
    V=vorschau([(*netz(S),np.clip(255*(X/255.)**.86*1.3,0,255),(1,1,1))],B=B,H=H,grund=tuple(g),winkel=-62,neig=10,zoom=1.18).astype(float); m=(V==g).all(2); V[m]=himmel('P',B,H)[m]
    i=np.argwhere(~m); s_=i[i[:,1]>i[:,1].max()-6].mean(0); my,mx=s_; V=V+255*glut(mx,my,34)*c((.9,.97,1))+c((90,160,255))*glut(mx,my,110)+c((120,170,255))*np.exp(-((y-my)/7)**2-((x-mx)/150)**2)[...,None]; aus[:F_[1],256:512]=fertig(np.clip(V,0,255))
    # Feuerdrache: Kopf und Hals vor Flammen
    V_,No,U,F,X=D; A=np.array(V_,float); nz=np.array(No,float); b=A[:,0]; dy=22*np.sin((b-75)*.045); dz=9*np.sin((b-75)*.05+.6); A[:,1]+=dy; A[:,2]+=dz; f_=[t_ for t_ in F if b[t_[0]]>-20]; j,f2=np.unique(np.array(f_),return_inverse=True)
    V=vorschau([(A[j],nz[j],np.asarray(U)[j],[tuple(t_) for t_ in f2.reshape(-1,3)],np.clip(X*1.25,0,255),(1,1,1))],B=B,H=H,grund=tuple(g),winkel=-48,neig=16,zoom=1.12).astype(float); m=(V==g).all(2); q=kachel(np.random.default_rng(6),H,B,5,6,5); h=np.clip((q-.62+.62*(y/H))*2.6,0,1)[...,None]; I=c((34,8,10))+h*c((235,120,30))+h**3*c((40,110,50)); n_=np.zeros((H,B)); n_[~m]=1
    for _ in range(9): n_=(n_+np.roll(n_,5,0)+np.roll(n_,-5,0)+np.roll(n_,5,1)+np.roll(n_,-5,1))/5
    I=I+n_[...,None]*c((210,110,30)); V[m]=I[m]; aus[:F_[1],512:768]=fertig(np.clip(V,0,255)); return np.clip(aus,0,255).astype(np.uint8)
if __name__=='__main__':
    P,_=sturm(); P.update(blitze()); P.update(schuss()); P.update(brau()); D,(V,No,U,F,X)=feuerdrache(); P.update(D); I=symbole_((V,No,U,F,X)); P['Art/Textures/JCSSYMB.tga']=tga(I); write_png('D:/ZH-Messung/china/super_symbole.png',np.ascontiguousarray(I[:204,:768])); pickle.dump(P,open(ARB+'/SUPER.p','wb')); print('%.1f MB'%(sum(map(len,P.values()))/1e6),len(P),'Drache',len(F),'Dreiecke')
    if len(sys.argv)>1:
        a=vorschau([(V,No,U,F,np.clip(X*1.12,0,255),(1,1,1))],B=1100,H=600,winkel=-50,neig=30); b=sturmbild(); q=np.zeros((600,1024,3)); q[:256]=b[...,:3]*b[...,3:]/255+90*(1-b[...,3:]/255); W=wolkenbild(); q[256:600,:344]=(W[...,:3]*W[...,3:]/255+90*(1-W[...,3:]/255))[84:428,84:428]; q[300:556,400:912]=flammenbild(); write_png(sys.argv[1],np.ascontiguousarray(np.concatenate([a,q.astype(np.uint8)],1)))
