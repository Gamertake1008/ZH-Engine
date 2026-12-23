"""Bilder des chinesischen Forschungsfensters: Hintergrund (Karstberge im Dunst, Wolkenbänder und eine Sonne auf rotem Lack), sieben Zeichen
und acht Symbole der neuen Fähigkeiten. aus_luft.py legt sie in ChinaLuftwaffeZH.big. Vorschau: python forschung.py <Bild.png>"""
from luft import *
def _wolke(X,Y,x,y,g):
    """glueckverheissende Wolke: drei Spiralen und ein langer Schweif (Abstand zur Linie)"""
    d=np.full(X.shape,9.)
    for dx,r in((-.9,.42),(0,.62),(.95,.40)):
        t=np.linspace(0,4.4*math.pi,90); q=r*(1-t/t[-1]*.86)
        for a,b in zip(t,q): d=np.minimum(d,np.hypot(X-(x+(dx+b*math.cos(a+2.4))*g),Y-(y-(r*.5+b*math.sin(a+2.4))*g)))
    for k in range(4): d=np.where((X>x-(2.2-k*.3)*g)&(X<x+(2.4+k*.5)*g),np.minimum(d,abs(Y-(y+(.12+k*.16)*g+.05*g*np.sin((X-x)/g*2+k)))),d)
    return d
def hintergrund(h=512,b=1024):
    r=np.random.default_rng(88); y,x=np.mgrid[:h,:b]/h; I=c((96,16,14))*(1.05-.5*y)[...,None]+c((60,22,8))*np.clip(1-np.hypot(x-1.52,y-.30)*1.5,0,1)[...,None]
    s=np.hypot(x-1.52,y-.30); I=np.where((s<.17)[...,None],I*.35+c((196,92,34))*.6,I); I=np.where((abs(s-.185)<.004)[...,None],c((170,120,46)),I)
    for e,(t,f,a) in enumerate(((.66,(112,34,28),.5),(.78,(78,22,20),.7),(.92,(44,12,14),.9))):
        k=np.zeros(b); X=np.arange(b)/h
        for _ in range(11): m,w_=r.uniform(-.05,2.05),r.uniform(.03,.10); k=np.maximum(k,r.uniform(.12,.40)*np.exp(-np.abs((X-m)/w_)**2.4)*(1+.05*np.sin(X*90)))
        o=t-k[None,:]; M=y>o; g=np.clip((y-o)/.34,0,1)[...,None]; I=np.where(M[...,None],(I*(1-a)+c(f)*a)*(1-.0*g)+c((120,54,34))*g*.42*(1-e*.25),I)
        I=np.where((M&(y<o+.006))[...,None],I*.5+c((190,120,60))*.32,I)
    for wx,wy,g in((.30,.20,.085),(1.05,.13,.06),(1.78,.60,.075),(.72,.52,.05)):
        d=_wolke(x,y,wx,wy,g); I=I*(1-(np.clip(1-d/.007,0,1)*.62)[...,None])+c((206,156,66))*(np.clip(1-d/.007,0,1)*.62)[...,None]
    I*=(.90+.2*rauschen(r,h,b,24,3))[...,None]*np.clip(1.10-.30*((x-1)**2*.8+(y-.5)**2*2),.4,1.2)[...,None]
    return np.clip(I*.72,0,255)
def zeichen(n=128,s=4):
    N=n*s; y,x=np.mgrid[:N,:N]/N*2-1; r=np.hypot(x,y); w_=np.arctan2(y,x)
    def st(ax,ay,bx,by,d): t=np.clip(((x-ax)*(bx-ax)+(y-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2),0,1); return np.hypot(x-ax-t*(bx-ax),y-ay-t*(by-ay))<d
    B=[]; ws=np.ones(3)*255; q=np.maximum(abs(x),abs(y))
    m=(r<.88)&(q>.24); f=np.where((r>.74)[...,None]|((q<.34)[...,None]),(150,96,24),(222,166,60))*np.clip(1.08-.34*(x+y),.55,1.4)[...,None]; z=(abs(abs(x)-.54)<.05)&(abs(y)<.20)|(abs(abs(y)-.54)<.05)&(abs(x)<.20)|(abs(y)<.05)&(abs(abs(x)-.54)<.14)|(abs(x)<.05)&(abs(abs(y)-.54)<.14); B.append((m,np.where(z[...,None],c((108,64,14)),f)))   # Kaesch-Muenze mit eckigem Loch
    B.append((st(-.66,.06,-.20,.54,.10)|st(-.20,.54,.12,.12,.13)|st(.12,.12,.74,-.60,.08),ws))                                      # Haken, wie mit dem Pinsel
    k=np.zeros_like(m)
    for ex,ey in((0,-.62),(-.62,0),(.62,0),(0,.62),(0,0)): k|=np.maximum(abs(x-ex),abs(y-ey))<.20
    B.append((k|st(0,-.6,0,.6,.05)|st(-.6,0,.6,0,.05),ws))                                                                    # Alle: fuenf Felder
    dach=(y>-.62+.0*x)&(y<-.16)&(abs(x)<.30+(y+.62)*1.05+.5*np.clip(y+.36,0,1)**1.0); B.append((dach|(abs(y+.06)<.05)&(abs(x)<.66)|(abs(abs(x)-.50)<.07)&(y>-.1)&(y<.62)|(abs(abs(x)-.17)<.06)&(y>-.1)&(y<.62)|(abs(y-.68)<.08)&(abs(x)<.78),ws))   # Grundlagen: Tempel
    fl=np.zeros_like(m)
    for a in range(3):
        t=np.clip((.75-y)/1.5,0,1); m_=(a-1)*.42*(1-.4*t)+.13*np.sin(t*7+a*1.9); fl|=(abs(x-m_)<.27*np.sin(np.clip(t/(1.,.8,.9)[a],0,1)*math.pi)**.8*(1-.45*t))&(t<(1.,.8,.9)[a])&(t>0)
    B.append((fl,ws))                                                                                                          # Roter Sturm: Flammen
    zin=(y>-.30)&(y<.66)&(abs(x)<.86)|(y>-.58)&(y<=-.30)&(np.floor((x+.86)/.246)%2==0)&(abs(x)<.86); f_=((abs((y+.30)%.24)<.03)|(abs((x+.123*(np.floor((y+.3)/.24)%2))%.43)<.03))&(y>-.28); tor=(abs(x)<.22)&(y>.18)|(np.hypot(x,y-.18)<.22); B.append((zin&~f_&~tor,ws))   # Grosse Mauer
    v=np.zeros_like(m)
    for a in(-.42,0,.42): v|=abs(y-(a+.20*np.sin(x*4.2)))<.115
    B.append((v&(abs(x)<.82)|(np.hypot(x-.0,y+.0)<.0),ws))                                                                    # Seidenstrasse: wehende Baender
    A=np.zeros((n,8*n,4))
    for i,(m,f) in enumerate(B):
        a=np.broadcast_to(m.astype(float),(N,N)); f=np.broadcast_to(f,(N,N,3)); d=a.reshape(n,s,n,s).mean((1,3)); q=(f*a[...,None]).reshape(n,s,n,s,3).mean((1,3))/np.maximum(d,1e-3)[...,None]; A[:,i*n:(i+1)*n]=np.dstack([np.where(d[...,None]>0,q,255),d*255])
    return np.clip(A,0,255)
def gegenstand(n,b,h,winkel,neig,zoom=1.):
    a,t,A,B,D,K=fertig(n,512); N=[(*netz(a),np.clip(255*(A/255.)**.88*1.3,0,255),(1,1,1))]+([(*netz(t),B,(.82,.12,.08))] if t else []); G=(255,0,255); V=vorschau(N,B=b*2,H=h*2,grund=G,winkel=winkel,neig=neig,zoom=zoom).astype(float); m=~(V==c(G,float)).all(2)
    return np.where(m[...,None],V,0).reshape(h,2,b,2,3).mean((1,3)),m.reshape(h,2,b,2).mean((1,3))
def kleben(I,g,x,y):
    V,m=g; h,b=m.shape; y0,x0=int(y-h/2),int(x-b/2); a0,b0=max(0,-y0),max(0,-x0); a1,b1=min(h,I.shape[0]-y0),min(b,I.shape[1]-x0)
    if a1>a0 and b1>b0: T=I[y0+a0:y0+a1,x0+b0:x0+b1]; q=m[a0:a1,b0:b1,None]; T[:]=T*(1-q)+V[a0:a1,b0:b1]
def himmel(f0,f1,seed,h=204,b=256):
    r=np.random.default_rng(seed); y=np.linspace(0,1,h)[:,None,None]; return (np.broadcast_to(c(f0,float)*(1-y)+c(f1,float)*y,(h,b,3))*(.8+.4*rauschen(r,h,b,5,4))[...,None]).copy()
def feuer(I,x,y,g,f=(255,190,90),k=(255,250,210)):
    Y,X=np.mgrid[:I.shape[0],:I.shape[1]]; d=np.hypot(X-x,(Y-y)*1.15)/g; I+=np.clip(1-d,0,1)[...,None]**1.6*c(f,float)*1.1; I[:]=np.where((d<.22)[...,None],c(k,float),I)
def schweif(I,x0,y0,x1,y1,g,f=(255,170,70)):
    for t in np.linspace(0,1,40): Y,X=np.mgrid[:I.shape[0],:I.shape[1]]; I+=(np.exp(-((X-x0-(x1-x0)*t)**2+(Y-y0-(y1-y0)*t)**2)/(g*(.25+t))**2)*(1-t)*.16)[...,None]*c(f,float)
def bild(i):
    r=np.random.default_rng(i)
    if i<3:      # Drohnenschwarm
        I=himmel((150,56,34),(240,170,96),1); n=(3,6,11)[i]
        for k in range(n): t=k/max(1,n-1); g=(118,86,64)[i]*(.7+.5*r.random()); kleben(I,gegenstand('hornisse+C' if k%2 else 'hornisse+I',int(g),int(g*.75),35,-14-8*r.random()),34+188*((k*.618+.2)%1),36+132*t)
    elif i==3:   # Satellit ueber der Erde
        I=himmel((8,10,26),(20,26,54),2); Y,X=np.mgrid[:204,:256]; d=np.hypot(X-128,Y-330)/190; I=np.where((d<1)[...,None],c((40,96,150),float)*(.7+.6*rauschen(r,204,256,9,4))[...,None]*np.clip(1.25-d*.5,0,1)[...,None],I); I+=np.clip(1-abs(d-1)*14,0,1)[...,None]*c((90,150,220),float)
        for _ in range(60): I[r.integers(0,110),r.integers(0,256)]=200
        I[96:140]+=0; S=lambda x0,x1,y0,y1,f: I.__setitem__((slice(y0,y1),slice(x0,x1)),f)
        for x0,x1 in((22,98),(158,234)):
            S(x0,x1,62,104,(24,44,104)); [S(q,q+2,62,104,(120,150,210)) for q in range(x0,x1,12)]; S(x0,x1,82,84,(120,150,210))
        S(98,158,79,87,(150,150,156)); S(108,148,52,114,(206,164,72)); S(114,142,58,108,(236,200,110)); S(122,134,114,128,(190,190,196)); M=(np.hypot((X-128)/20,(Y-134)/9)<1); I[M]=(220,60,40)
    elif i==4:   # Dongfeng
        I=himmel((60,20,30),(220,120,60),3)
        for x,y,g in((64,70,96),(136,52,110),(206,84,96)): schweif(I,x,y+34,x-6,y+130,15); V,m=gegenstand('marsch+C',g+20,g//2,90,4,.95); kleben(I,(np.rot90(V,3),np.rot90(m,3)),x,y)
        for x in(40,120,196): feuer(I,x,196,46)
    elif i==5:   # Stahlregen
        I=himmel((60,66,74),(150,120,90),4)
        for k in range(16): x,y=14+230*((k*.618)%1),16+132*((k*.37)%1); schweif(I,x,y,x-16,y-50,5,(230,200,150)); Y,X=np.mgrid[:204,:256]; I[np.hypot((X-x)*1.6-(Y-y)*.4,Y-y)<8]=(60,62,66)
        for x in(30,92,150,222): feuer(I,x,190,34)
    elif i==6:   # Feuerdrachen
        I=himmel((40,10,34),(190,50,26),5)
        for k in range(13): x,y=20+220*((k*.618)%1),18+116*((k*.41)%1); schweif(I,x,y,x-34,y+40,7,(255,140,50)); feuer(I,x,y,15,((255,120,50),(255,210,80),(255,90,60))[k%3])
        for x in(22,70,124,180,236): feuer(I,x,198,44,(255,130,40))
    else:        # Atompilz
        I=himmel((52,60,40),(230,190,90),6); Y,X=np.mgrid[:204,:256]; R=rauschen(r,204,256,10,4)-.5
        def ball(x,y,a,b,f): d=np.hypot((X-x)/a,(Y-y)/b)+R*.55; q=np.clip((1-d)*5,0,1)[...,None]; I[:]=I*(1-q)+c(f,float)*np.clip(1.25-.7*d+(-(X-x)/a-(Y-y)/b)*.18,.3,1.5)[...,None]*q
        feuer(I,128,190,150,(255,200,90)); ball(128,150,20,64,(214,120,60)); ball(128,196,92,18,(190,120,80)); ball(128,74,78,42,(226,120,54)); ball(128,60,54,30,(250,190,100)); ball(128,106,46,10,(200,110,66))
    y,x=np.mgrid[-1:1:204j,-1:1:256j]; return np.clip(np.clip(I,0,255)*(1.05-.28*(x*x+y*y))[...,None],0,255)
def bilder(vorschau_=None):
    B=np.zeros((512,1024,3))
    for i in range(8): B[i//4*256:i//4*256+204,i%4*256:i%4*256+256]=bild(i)
    H,Z=hintergrund(),zeichen(); a=lambda q: q.astype(np.uint8) if q.shape[2]==4 else np.dstack([q,np.full(q.shape[:2],255)]).astype(np.uint8)
    if vorschau_:
        from terrainhd import write_png; z=Z[...,:3]*(Z[...,3:]/255)+c((90,24,20))*(1-Z[...,3:]/255); write_png(vorschau_,np.ascontiguousarray(np.vstack([H,z,B]).astype(np.uint8)))
    return a(H),a(Z),a(B)
if __name__=='__main__': bilder(sys.argv[1])
