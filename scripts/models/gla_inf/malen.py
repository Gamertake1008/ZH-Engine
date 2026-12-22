"""Bemalung der Infanterie: Stoff mit Falten als Hoehenbild, das beleuchtet wird, dazu Naehte, Knoepfe, Taschen, Schnuerung,
Schmutz und eine Verschattung aus der Form (Voxelgitter). Der Ort jedes Bildpunkts ist bekannt, darum sitzen Naehte richtig."""
import math,numpy as np
from form import rauschen
c=np.array
def welle(rng,H,B,zy,zx,okt=2):
    """weiches Rauschen mit verschiedener Zellgroesse in y und x"""
    A=np.zeros((H,B)); g=0
    for o in range(okt):
        a,b=max(2.,zy/2**o),max(2.,zx/2**o); R=rng.random((int(H/a)+3,int(B/b)+3)); y=np.arange(H)/a; x=np.arange(B)/b; i=y.astype(int); j=x.astype(int); fy=(y-i)[:,None]; fx=(x-j)[None]; fy=fy*fy*(3-2*fy); fx=fx*fx*(3-2*fx)
        A+=.5**o*((R[i][:,j]*(1-fx)+R[i][:,j+1]*fx)*(1-fy)+(R[i+1][:,j]*(1-fx)+R[i+1][:,j+1]*fx)*fy); g+=.5**o
    return A/g
def ziehen(A,dx,dy):
    """verschiebt die Abtastung um dx,dy Bildpunkte (Felder)"""
    H,B=A.shape; y,x=np.mgrid[:H,:B]; return A[np.clip((y+dy).astype(int),0,H-1),np.clip((x+dx).astype(int),0,B-1)]
def strich(d,b): return np.exp(-(d/b)**2)
def licht(h,pos,D):
    """Helligkeit eines Hoehenbilds (h in Spieleinheiten) bei Licht von oben; Arme zeigen im Spiel nach unten"""
    U=pos[...,2]-.6*np.abs(pos[...,1])+.25*pos[...,0]; H,B=h.shape
    if min(H,B)<3: return np.ones_like(h)
    gy,gx=np.gradient(U); n=np.hypot(gx,gy)+1e-6; hy,hx=np.gradient(h); return 1+np.clip(-(hx*gx+hy*gy)/n*D*1.25,-.55,.60)
def falten(st,H,B,D,rng):
    """Faltenwurf: rund um Arm und Bein kurz und schraeg, bei Tuechern lang nach unten"""
    lang=st.k.get('fall'); q=welle(rng,H,B,D*1.6,D*1.6)-.5; s=welle(rng,H,B,D*2.4,D*2.4)
    a=welle(rng,H,B,D*(.55 if lang else 1.9),D*(2.6 if lang else .62),2); a=ziehen(a,q*D*1.7,q*D*1.7); f=(1-np.abs(2*a-1))**3
    b=welle(rng,H,B,D*(.28 if lang else .8),D*(1.2 if lang else .28),2); b=ziehen(b,q*D*.9,-q*D*.9); g=(1-np.abs(2*b-1))**4
    return (.15*f*(.35+.9*s)+.05*g*s)*st.k.get('knitter',1.)
def naht(h,I,d,D,laengs=None,tief=.05):
    """Naht: Rille mit heller Steppung daneben"""
    h-=tief*strich(d,1.6/D+.018); I*=(1-.45*strich(d,1.1/D+.014))[...,None]
    if laengs is not None: s=(np.sin(laengs*34)>0)*strich(np.abs(d)-.085,.9/D+.008); I*=(1+.35*s)[...,None]
def knopf(h,I,dx,dz,r,farbe=(70,58,40)):
    q=np.hypot(dx,dz)/r; m=q<1; h+=.05*np.clip(1.15-q,0,1)*(q<1.15); I[m]=I[m]*.25+c(farbe)*.75; I[(q>=1)&(q<1.4)]*=.6
def feld(h,I,u,v,b,l,D,klappe=.36,kn=1,auf=.06):
    """aufgesetzte Tasche: u,v Abstand zur Mitte, b,l halbe Masse"""
    d=np.maximum(np.abs(u)-b,np.abs(v)-l); m=d<0; h+=auf*np.clip(-d*14,0,1)*(d<0); I[(d>=0)&(d<2.2/D+.03)]*=.55; I[m]*=1.05; s=(np.sin((u+v)*36)>0)*strich(d+.075,.9/D+.008); I*=(1+.32*s)[...,None]
    if klappe: z=l-2*l*klappe; k=m&(v>z); h+=k*.045; I*=(1-.5*m*strich(v-z+.02,1.3/D+.02))[...,None]; I[k]*=1.06
    if klappe and kn: knopf(h,I,u,v-z-.13,.07)
def stoff(st,H,B,D,pos,nor,rng,farbe,glatt=False,dreck=1.):
    x,y,z=pos[...,0],pos[...,1],pos[...,2]; nx,ny=nor[...,0],nor[...,1]; r=st.k.get('rolle'); m=st.k.get('m',(0,0,0)); I=np.array(farbe,float)*np.ones((H,B,3)); h=falten(st,H,B,D,rng)*(.55 if glatt else 1)
    gross=welle(rng,H,B,D*2.6,D*2.6,3); fein=rng.random((H,B)); I*=(.80+.36*gross)[...,None]
    if not glatt: yy,xx=np.mgrid[:H,:B]; I*=(1+.045*(((xx+yy)%2)*2-1)+.10*(fein-.5))[...,None]
    if r=='jacke':
        zb,zs=st.k['zb'],st.k['zs']; v=nx>.2; t=np.where(v,np.abs(y),9.); naht(h,I,t-.20,D,z); h+=.035*(t<.2)
        for q in np.arange(zb+.75,zs+.3,.62): knopf(h,I,np.where(v,y,9.),z-q,.075)
        for s in(-1,1): feld(h,I,np.where(v,y-s*.72,9.),z-(zb+(zs-zb)*.66),.36,.42,D)
        naht(h,I,np.where(nx<-.1,z-(zs-.35),9.),D,y); naht(h,I,np.where(np.abs(ny)>.55,x-m[0]+.05,9.),D,z); naht(h,I,np.where(nor[...,2]>.35,x-m[0],9.),D,y)
    elif r=='hose':
        naht(h,I,np.where(np.abs(ny)>.6,x-m[0],9.),D,z); a=m[3] if len(m)>3 else 1
        feld(h,I,np.where(ny*a>.25,x-m[0]+.05,9.),z-m[2],.44,.60,D,.34)                      # Beintasche aussen
        k=np.where(nx>.2,z-m[4],9.) if len(m)>4 else None
        if k is not None: e=np.maximum(np.abs(k)-.55,np.abs(y-m[1])-.44); h+=.045*(e<0); I[(e<0)]*=(.86,.84,.82); naht(h,I,e,D,k+y,.03)
    elif r=='arm': naht(h,I,np.where(nor[...,2]<-.5,x-m[0],9.),D,y)
    elif r=='saumtuch': t=max(2,int(D*.10)); I[:,:t]*=.7; I[:,-t:]*=.7
    if r!='jacke' and st.k.get('saum',1) and r!='saumtuch':
        L=np.linspace(0,st.gr[0],B)[None]; naht(h,I,L-.13+0*h,D,None); naht(h,I,st.gr[0]-L-.13+0*h,D,None)
    L=licht(h,pos,D); I*=L[...,None]; I*=(.84+1.5*np.clip(h,0,.11))[...,None]
    if glatt: I+=c((58,56,50))*np.clip(L-1.12,0,1)[...,None]*1.3
    s=np.clip((welle(rng,H,B,D*1.3,D*1.3,4)-.52)*4,0,1)*.30*dreck; I=I*(1-s[...,None])+c((122,100,66))*s[...,None]*(.75 if I.mean()<90 else 1)
    f=np.clip((welle(rng,H,B,D*.5,D*.5,2)-.70)*7,0,1)*.45*dreck; I*=(1-f*.55)[...,None]                       # Oelflecken
    return I
def karo(st,H,B,D,pos,rng,hell=1.,dunkel=.42,weite=.27):
    """Muster der Tuecher (Kufiya): Netz aus Rauten mit Streifen am Rand; Werte statt Farbe"""
    yy,xx=np.mgrid[:H,:B]/D; q=welle(rng,H,B,D*1.4,D*1.4)-.5; u=(xx+q*.35)/weite; v=(yy-q*.35)/weite; a=np.abs((u+v)%2-1); b=np.abs((u-v)%2-1); W=np.where((a<.26)|(b<.26),dunkel,hell); W=np.where((a>.80)&(b>.80),dunkel*1.2,W); L=np.linspace(0,st.gr[0],B)[None]
    for e in(L,st.gr[0]-L):
        W=np.where((e<.34)&(e>.22)|(e<.12),dunkel,W); W=np.where((e<.22)&(e>.12),hell,W)
    return W
# ------------------------------------------------------------------ Verschattung aus der Form
class Gitter:
    def __init__(s,S,z=.17):
        P=[]
        for q in S:
            for t in q.dreiecke():
                A,B,C=(q.P[i] for i in t); n=int(max(np.linalg.norm(B-A),np.linalg.norm(C-A),np.linalg.norm(C-B))/z*1.6)+1; a,b=np.mgrid[:n+1,:n+1]/n; m=a+b<=1; P.append(A+a[m][:,None]*(B-A)+b[m][:,None]*(C-A))
        P=np.concatenate(P); s.o=P.min(0)-1; s.z=z; s.G=np.zeros(((P.max(0)-s.o+1)/z).astype(int)+2,bool); i=((P-s.o)/z).astype(int); s.G[i[:,0],i[:,1],i[:,2]]=1
        r=np.random.default_rng(7); R=r.normal(size=(26,3)); s.R=R/np.linalg.norm(R,axis=1,keepdims=True)
    def frei(s,P,N,weit=2.3):
        """Anteil freier Himmel je Punkt, Licht kommt eher von oben"""
        W=0; G=0; sh=c(s.G.shape)-1
        for d in s.R:
            e=np.where((N@d)[:,None]<0,-d,d); g=(.25+np.abs(N@d))*(1+.55*e[:,2]); zu=np.zeros(len(P))
            for t in np.arange(.34,weit,.17): i=np.clip(((P+N*.12+e*t-s.o)/s.z).astype(int),0,sh); zu=np.maximum(zu,s.G[i[:,0],i[:,1],i[:,2]]*(1-(t-.3)/weit))
            W+=g*(1-zu); G+=g
        return W/G
AKT=None
def schatten(I,pos,nor,D,frei_raum):
    """legt die Verschattung auf ein fertiges Bild"""
    G=AKT and AKT[1 if frei_raum else 0]
    if not G: return I
    H,B=I.shape[:2]; k=max(2,int(D*.22)); y=np.unique(np.r_[np.arange(0,H,k),H-1]); x=np.unique(np.r_[np.arange(0,B,k),B-1]); P=pos[y][:,x].reshape(-1,3); N=nor[y][:,x].reshape(-1,3); N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-6)
    A=G.frei(P,N).reshape(len(y),len(x)); A=np.array([np.interp(np.arange(B),x,a) for a in A]); A=np.array([np.interp(np.arange(H),y,a) for a in A.T]).T; return I*np.clip(.30+.92*A**1.15,.28,1.12)[...,None]
