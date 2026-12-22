"""Baukasten fuer Kettenfahrzeuge: Wanne, Ketten, Raeder, Tuerme, Rohre und Anbauten (auf form.py der Luftwaffe).
x vorn, y links, z oben. Jedes Stueck haengt an einem Knochen; Knochen stehen als Name -> (Eltern, Ort) im Modell."""
import sys,math,numpy as np
sys.path[:0]=['D:/ZH-Messung/gla-luft']
import form; from form import *
from bomber import rad
c=np.array
_alt=form.male
def male(st,H,B,D,pos,nor,maske,rng,schaden=0):
    if st.stil not in('kettenrand','rolle','krater','leuchte','radarnetz','tuchstreif','ziegel','zahn','gasrohr','lochblech','rostplatte'): return _alt(st,H,B,D,pos,nor,maske,rng,schaden)
    n1=rauschen(rng,H,B,D*2.0)[...,None]; n2=rauschen(rng,H,B,D*.5,3)[...,None]; s=st.stil; x=np.linspace(0,1,B)[None,:,None]; y=np.linspace(0,1,H)[:,None,None]; E=np.ones((H,B,3))
    if s=='kettenrand': g=max(4,int(D*.8)); lang=B>=H; q=(np.arange(B if lang else H)%g)<g*.62; q=q[None,:,None] if lang else q[:,None,None]; I=np.where(q,c((92,84,72)),c((26,24,22)))*(.6+.6*n1)*E
    elif s=='rolle':      # Laufrolle: Gummi, Felge, Loecher, Nabe
        a=np.arange(H)/H*6%1; I=np.where(x>.80,c((44,41,38)),np.where(x>.70,c((92,82,64)),c((150,128,86))))*(.62+.5*n1)*E; m=((np.abs(a-.5)<.22)[:,None]&((x[0,:,0]>.36)&(x[0,:,0]<.60))[None]); I[m]*=.25; I=np.where(x<.24,c((108,98,80))*(.7+.4*n2),I); I=np.where((x>.24)&(x<.28),I*.3,I); I=I*(1-.35*n2)+c((116,90,54))*.3*n2
    elif s=='leuchte': I=E*c(st.k.get('farbe',(255,214,120)))*(1.05-.5*x)
    elif s=='radarnetz': g=max(4,int(D*.42)); yy,xx=np.ogrid[:H,:B]; I=np.where(((yy%g<max(1,g//4))|(xx%g<max(1,g//4)))[...,None],c((176,164,132)),c((58,54,46)))*(.7+.5*n2)
    elif s=='tuchstreif': I=np.where((np.arange(B)//max(3,int(D*.8))%2==0)[None,:,None],c((176,150,104)),c((128,62,40)))*(.6+.5*n1)*(.85+.3*n2)*E
    elif s=='ziegel':     # Reaktivpanzerung: Kaestchen
        g=max(7,int(D*1.5)); h=max(5,int(D*1.05)); yy,xx=np.mgrid[:H,:B]; u=np.minimum(xx%g,g-1-xx%g); v=np.minimum(yy%h,h-1-yy%h); t=((xx//g*7+yy//h*13)%5)/5; I=c(form.FARBE['sand'])*(.78+.3*t)[...,None]*(.75+.35*n1); I[(u<1)|(v<1)]*=.25; I[((u==1)|(v==1))]*=1.3; I=np.where((n1*n2>.40),I*.5+c((92,52,26))*.5,I)
    elif s=='zahn': I=E*c((132,124,112))*(.55+.7*(1-x))*(.75+.45*n2); I=I*.8+c((110,60,28))*.2*n1
    elif s=='gasrohr':
        I=E*c((120,132,92))*(.6+.5*n1); I*=(.6+.7*np.abs(np.sin(y*math.pi*2+.6))**2)
        for q in(.06,.5,.94): i=int(q*B); I[:,max(0,i-2):i+2]*=.35; I[:,i+2:i+4]*=1.6
        q=(x[0,:,0]>.62)&(x[0,:,0]<.78); I[:,q]=c((206,176,40))*(.6+.5*n1[:,q])
    elif s=='lochblech': g=max(5,int(D*.8)); yy,xx=np.ogrid[:H,:B]; r=np.hypot(yy%g-g/2,xx%g-g/2); I=np.where((r<g*.27)[...,None],c((22,20,18)),c((136,126,106)))*(.65+.5*n1)
    elif s=='rostplatte':
        I=E*c((126,74,42))*(.55+.75*n1)*(.85+.3*n2); m=np.clip((n1-.5)*6,0,1); I=I*(1-m*.5)+c((160,120,78))*m*.5; e=max(1,int(D*.12)); I[:e]*=.35; I[-e:]*=.35; I[:,:e]*=.35; I[:,-e:]*=.35
        for q in(.12,.88):
            for p in np.arange(D*.5,B-D*.3,D*1.6): niete(I,p,q*H,max(1,int(D*.09)),H,B)
    else: I=E*40
    I*=(.80+.20*nor[...,2:3])
    if schaden: q=rauschen(rng,H,B,D*3.0,3)[...,None]; b=np.clip((q-.47)*7,0,1)*.85*schaden; I=I*(1-b)+c((16,13,11))*b
    return np.clip(I,0,255)
form.male=male

# ------------------------------------------------------------------ Wanne und Aufbauten
def wanne(sek,stil,oben=None,vorn=None,hinten=None,seite=None,boden='dunkel',cy=0,**k):
    """kantiger Kasten aus Querschnitten (x, unten, oben, halbe Breite unten, halbe Breite oben[, Mitte: Breite, Hoehe])"""
    S=[]; q=sek; f=lambda i,j:Stueck
    def band(P,st,aus,**m): S.append(Stueck(P,st,('dir',*aus),glatt=False,**{**k,**m}))
    for a,b in zip(q,q[1:]):
        dx=b[0]-a[0]
        band([[(a[0],cy-a[4],a[2]),(a[0],cy+a[4],a[2])],[(b[0],cy-b[4],b[2]),(b[0],cy+b[4],b[2])]],oben or stil,(-(b[2]-a[2])*np.sign(dx),0,abs(dx)))
        for v in(1,-1): band([[(a[0],cy+v*a[3],a[1]),(a[0],cy+v*a[4],a[2])],[(b[0],cy+v*b[3],b[1]),(b[0],cy+v*b[4],b[2])]],seite or stil,(0,v,.05))
        if boden: band([[(a[0],cy-a[3],a[1]),(a[0],cy+a[3],a[1])],[(b[0],cy-b[3],b[1]),(b[0],cy+b[3],b[1])]],boden,(0,0,-1),dichte=.35)
    for e,o,st in((q[0],-1,hinten),(q[-1],1,vorn)):
        if (e[2]-e[1])>.05: band([[(e[0],cy-e[3],e[1]),(e[0],cy+e[3],e[1])],[(e[0],cy-e[4],e[2]),(e[0],cy+e[4],e[2])]],st or stil,(o,0,0))
    return S
def huelle(P):
    """konvexe Huelle, gegen den Uhrzeigersinn"""
    P=sorted(set((round(x,4),round(z,4)) for x,z in P)); h=lambda L:[L.pop() for _ in()] 
    def halb(P):
        L=[]
        for p in P:
            while len(L)>1 and (L[-1][0]-L[-2][0])*(p[1]-L[-2][1])-(L[-1][1]-L[-2][1])*(p[0]-L[-2][0])<=1e-9: L.pop()
            L.append(p)
        return L
    a,b=halb(P),halb(P[::-1]); return a[:-1]+b[:-1]
def kreis(x,z,r,n=14): return [(x+r*math.cos(2*math.pi*i/n),z+r*math.sin(2*math.pi*i/n)) for i in range(n)]
_nr=[0]
def kette(v,vorn,hinten,rollen,y0,y1,dick=.7,rolle=None,extra=(),deck=None,schuerze=None,**k):
    """Kette einer Seite (v=1 links, -1 rechts). vorn/hinten: (x,z,r) Umlenkrad; rollen: (x0,x1,Anzahl,r); y0..y1 Abstand von der Mitte"""
    a,b,n,r=rollen; X=np.linspace(a,b,n); L=huelle(kreis(*vorn[:2],vorn[2]+dick,16)+kreis(*hinten[:2],hinten[2]+dick,16)+[p for x in(a,b) for p in kreis(x,r+dick,r+dick,16)]+list(extra)); L=[(x,max(0,z)) for x,z in L]; P=c(L+[L[0]]); m=P[:-1].mean(0); S=[]
    s=Stueck([[(x,v*y0,z) for x,z in P],[(x,v*y1,z) for x,z in P]],'kette','aussen',zu=True,knochen='TREADSL01' if v>0 else 'TREADSR01'); s.weg=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; S.append(s)
    d=P-m; I=m+d*(1-dick*1.25/np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6)); 
    for y,o in((y1,v),(y0,-v)): S.append(Stueck([[(x,v*y,z) for x,z in P],[(x,v*y,z) for x,z in I]],'kettenrand',('dir',0,o,0),dichte=.6))
    S.append(Stueck([[(x,v*y1,z) for x,z in I],[(x,v*y0,z) for x,z in I]],'kettenrand','innen',zu=True,dichte=.4))
    S.append(Stueck([[(m[0],v*(y0+.35*(y1-y0)),m[1])]*len(I),[(x,v*(y0+.35*(y1-y0)),z) for x,z in I]],'dunkel',('dir',0,v,0),uv=('x','z'),dichte=.3))
    R=[(x,r+dick,r) for x in X]+[vorn,hinten]
    for i,(x,z,ra) in enumerate(R):
        w_=y1-y0; e=v*(y1-.10*w_) if i%2 or i>=n else v*(y1-.18*w_); S.append(scheibe((x,e,z),(0,v,0),ra*.98,'rolle',12,dichte=1.0)); S.append(dreh((x,v*(y0+.35*w_),z),(0,v,0),[(0,ra*.98),(abs(e)-(y0+.35*w_),ra*.98)],'reifen',12,dichte=.35)); S.append(dreh((x,e,z),(0,v,0),[(0,ra*.30),(w_*.10,ra*.26),(w_*.12,.01)],'stahl',8,dichte=.6))
    if deck:         # Kotfluegel ueber der Kette: (x0,x1,z,Stil)
        x0,x1,z,st=deck; S+=kiste(((x0+x1)/2,v*(y0+y1)/2,z),(x1-x0,y1-y0+.6,.35),st,seiten='xXyYzZ',platten=3)
        for x,g in((x1,1),(x0,-1)): S.append(viereck((x,v*(y0-.3),z+.17),(x,v*(y1+.3),z+.17),(x+g*1.8,v*(y1+.3),z-1.1),(x+g*1.8,v*(y0-.3),z-1.1),st,(g,0,1))); S.append(viereck((x,v*(y0-.3),z+.05),(x,v*(y1+.3),z+.05),(x+g*1.8,v*(y1+.3),z-1.2),(x+g*1.8,v*(y0-.3),z-1.2),'dunkel',(-g,0,-1),dichte=.3))
    if schuerze:     # Platten vor den Rollen: (x0,x1,z0,z1,Anzahl,[Stile])
        x0,x1,z0,z1,n_,st=schuerze; w_=(x1-x0)/n_
        for i in range(n_): S+=kiste((x0+w_*(i+.5),v*(y1+.42),(z0+z1)/2+.12*((i*7)%3-1)),(w_*.95,.28,z1-z0),st[i%len(st)],neig=1.6*((i*5)%3-1),platten=3)
    return S
def raeder(P,r,b,namen):
    """Raeder als eigene Knochen: P [(x,y)] -> Stuecke, Knochen"""
    S=[]; K={}
    for (x,y),n in zip(P,namen):
        q=rad((x,y,r),r,b); [setattr(s,'knochen',n) for s in q]; S+=q; K[n]=('CHASSIS',(x,y,r))
    return S,K
def an(S,kn):
    for s in S: s.knochen=kn
    return S
def rohrz(a,b,r,bremse=1,stil='lauf',hell='grau',n=12,**k):
    """Geschuetzrohr von a nach b mit Wiege, Rauchabzug und Muendungsbremse"""
    a,b=c(a,float),c(b,float); d=b-a; L=np.linalg.norm(d); S=[dreh(a,d,[(0,r*1.7),(L*.16,r*1.7),(L*.18,r*1.15),(L*.50,r*1.1),(L*.51,r*1.5),(L*.62,r*1.5),(L*.63,r*1.05),(L*.88,r),(L*.885,r*(1.7 if bremse else 1.2)),(L,r*(1.7 if bremse else 1.2))],stil,n,**k)]
    S.append(scheibe(b,d,r*(1.7 if bremse else 1.2),'stahl',n,**k)); S.append(scheibe(b+d/L*.04,d,r*.78,'schwarz',n,dichte=.6,**k)); return S
def kuppel(x,y,z,r,stil='sand',luke=True,**k):
    S=[dreh((x,y,z),(0,0,1),[(0,r),(r*.45,r*.94),(r*.55,r*.7)],stil,12,platten=2,**k),scheibe((x,y,z+r*.55),(0,0,1),r*.72,'motor',12,**k)]
    if luke: S+=kiste((x-r*1.0,y,z+r*.95),(.22,r*1.3,r*1.0),'grau',neig=-14,**k)
    return S
def mg(x,y,z,l=3.6,dreh_=0,**k):
    a=math.radians(dreh_); d=c((math.cos(a),math.sin(a),.05)); o=c((x,y,z)); return rohr(o,o+d*l,.13,'lauf',6,**k)+kiste(o-d*.3,(1.3,.42,.5),'motor',dreh_=dreh_,**k)+rohr(o-(0,0,.1),o-(0,0,1.1),.12,'stahl',5,enden=False,**k)+kiste(o+(0,.42*math.cos(a),-.1),(.6,.5,.6),'oliv',dreh_=dreh_,**k)
def antenne(x,y,z,h,**k): return rohr((x,y,z),(x-.12*h,y,z+h),.07,'stahl',4,enden=False,**k)
def saecke(P,z,h=1.1,b=1.0,**k):
    from platz import sandsaecke
    S=sandsaecke(P,h=h,b=b,**k)
    for s in S: s.P=s.P+c((0,0,z))
    return S
def zacken(x,y0,y1,z,n,l=1.6,r=.45,**k): return [dreh((x,y,z),(1,0,-.12),[(0,r),(l,.03)],'zahn',6,**k) for y in np.linspace(y0,y1,n)]
def auspuff(x,y,z,l=3,ax=(-1,0,.35),r=.42,**k):
    o=c((x,y,z)); a=c(ax,float); a/=np.linalg.norm(a); return rohr(o,o+a*l,r,'stahl',8,**k)+[scheibe(o+a*(l+.03),a,r*.75,'schwarz',8,**k)]
def dyn(x,y,z,w_=2.2,d=0,**k): return kiste((x,y,z),(w_,1.15,.8),'sprengstoff',dreh_=d,**k)+kiste((x,y,z+.02),(.16,1.3,.95),'dunkel',seiten='xXyYZ',dichte=.6,**k)
def tank(o,l,r,ax=(1,0,0),stil='gifttank',n=14,**k): return [dreh(o,ax,[(0,r*.3),(r*.35,r),(l-r*.35,r),(l,r*.3)],stil,n,**k),scheibe(c(o,float)+c(ax,float)*l,ax,r*.32,'stahl',n,**k),scheibe(o,-c(ax,float),r*.32,'stahl',n,**k)]
def bombe(o,ax,l,r,flossen=True,stil='bombe',**k):
    o,ax=c(o,float),c(ax,float); ax/=np.linalg.norm(ax); S=[dreh(o,ax,[(0,r*.42),(l*.12,r*.6),(l*.32,r),(l*.72,r),(l*.90,r*.6),(l,.04)],stil,16,**k)]; h=c((0,0,1.)) if abs(ax[2])<.9 else c((1.,0,0)); e=np.cross(h,ax); e/=np.linalg.norm(e); f=np.cross(ax,e)
    for a in((45,135,225,315) if flossen else ()):
        q=math.cos(math.radians(a))*e+math.sin(math.radians(a))*f; n=np.cross(ax,q)
        for s in(1,-1): S.append(viereck(o+ax*l*.22+q*r*.6,o-ax*l*.03+q*r*.4,o-ax*l*.06+q*r*1.3,o+ax*l*.10+q*r*1.3,'team',tuple(n*s),dichte=.7,**k))
    return S
def netzdach(x0,x1,b,z,durch=.5,n=6,rand=1.2,**k):
    rng=np.random.default_rng(int(abs(x0*7+b*3))); G=[[(x,y,z-abs(y/b)**2.4*rand-durch*(.5-.5*math.cos(4*math.pi*i/n))*.5+rng.uniform(-.12,.12)) for y in np.linspace(-b,b,n+1)] for i,x in enumerate(np.linspace(x0,x1,n+1))]
    return [Stueck(G,'tarnnetz',('dir',0,0,1),**k),Stueck(c(G)-(0,0,.08),'tarnnetz',('dir',0,0,-1),dichte=.4,**k)]
def schale(o,ax,r,tief,stil='radarnetz',n=16,**k):
    """Radarschuessel, Oeffnung in Richtung ax"""
    P=[(tief*(q*q),r*q) for q in(0.02,.35,.7,1.)]; S=[dreh(o,ax,P,stil,n,ref='innen',**k),dreh(c(o,float)-c(ax,float)*.12,ax,P,'grau',n,**k)]; a=c(ax,float)/np.linalg.norm(ax); f=c(o,float)+a*tief*1.7
    e=np.cross((0,0,1.),a); e/=np.linalg.norm(e); u=np.cross(a,e)
    for q in(90,210,330): p=c(o,float)+a*tief+(math.cos(math.radians(q))*e+math.sin(math.radians(q))*u)*r*.97; S+=rohr(p,f,.09,'stahl',4,enden=False,**k)
    return S+[dreh(f-a*.4,a,[(0,.1),(.1,.38),(.8,.38),(.9,.1)],'motor',8,**k)]
def raketen(x,y,z,l,r,neig=0,kopf='sprengkopf',**k):
    a=math.radians(neig); d=c((math.cos(a),0,math.sin(a))); o=c((x,y,z)); return [dreh(o,d,[(0,r*.7),(.1,r),(l*.72,r),(l*.88,r*.7),(l,.03)],'rakete' if kopf=='rakete' else kopf,8,**k)]
def turmplatte(x,y,z,r,h=.6,**k): return [dreh((x,y,z),(0,0,1),[(0,r),(h,r)],'motor',18,**k)]
