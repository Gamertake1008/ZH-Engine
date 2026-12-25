"""Knopfbilder der BRICS-Infanterie: python inf_knopf_b.py <Bild.png> [Feld ...]   Felder 256x204, Hintergrund staubige Weite im Abendlicht.
Reihenfolge im Blatt: Schuetze, Panzerjaeger, Pionier, Sanitaeter, Minenfeld."""
from inf_zeig import *
F_G=(256,204); BRONZE=(.86,.60,.20); FELD=['JBISCHUE','JBIPANZ','JBIPION','JBISANI','MINENFELD']; NAMEN=('Schuetze','Panzerjaeger','Pionier','Sanitaeter','Minenfeld')
# Bewegung, Bild, Winkel, Neigung, Hoehe im Bild, Mitte ab Kopf
STAND={'JBISCHUE':('AIRNGR_ATA',3,28,7,8.6,(1.3,.3,-1.2)),'JBIPANZ':('NITHNT_STA',0,30,7,8.8,(1.6,-.3,-.7)),'JBIPION':('NICNSC_STA',0,24,8,9.2,(.3,-.1,-1.1)),'JBISANI':('AIRPLT_STA',0,58,12,9.0,(-.3,.4,-1.75))}
def boden(st,H,B,D,pos,nor,maske,rng):
    """trockener Lehmboden: Risse, Kiesel, Reifenspur"""
    n1,n2=_nn(rng,H,B,D); g=welle(rng,H,B,D*4,D*4,4); I=np.ones((H,B,3))*c((122,90,58))*(.72+.5*g)[...,None]*(.86+.28*n2)[...,None]; r=np.abs(2*welle(rng,H,B,D*1.1,D*1.1,2)-1); I*=(1-.42*np.clip(1-r/.05,0,1)*np.clip((g-.40)*5,0,1))[...,None]; k=np.clip((welle(rng,H,B,D*.22,D*.22,1)-.80)*9,0,1); I=I*(1-k)[...,None]+c((150,122,88))*k[...,None]; return I
def schildbild(st,H,B,D,pos,nor,maske,rng):
    """dreieckiges Warnschild: gelb, dunkler Rand, Ausrufezeichen"""
    k=st.k; q=pos-c(k['o']); X,Y=q@c(k['e']),q@c(k['u']); n1,n2=_nn(rng,H,B,D); e=np.arange(B)[None,:]/max(1,B-1)*np.ones((H,1)); I=np.ones((H,B,3))*c((236,182,44)); I=np.where((e>.80)[...,None],c((36,32,30)),I); I=np.where(((np.abs(X)<.10-.03*(.5-Y))&(Y>-.12)&(Y<.62)|(np.hypot(X,Y+.32)<.11))[...,None],c((36,32,30)),I); return I*(.84+.26*n1)[...,None]
from inf_kit import _nn; MALER.update(boden=boden,warnbild=schildbild)
def himmel_(b,h,seed,horiz=.66):
    """tiefe Sonne im Staub, ferne Tafelberge in drei Tonstufen, flache Ebene mit Staubfahnen"""
    r=np.random.default_rng(seed); y,x=np.mgrid[:h,:b]; Y,X=y/h,x/h; t=np.clip(Y/horiz,0,1)[...,None]; I=np.where(t<.55,c((92,80,98))+(c((206,128,78))-c((92,80,98)))*t/.55,c((206,128,78))+(c((252,206,132))-c((206,128,78)))*(t-.55)/.45).astype(float)
    w_=welle(r,h,b,h*.045,h*.8,4); I+=c((58,30,10))*np.clip((w_-.50)*4,-.6,1)[...,None]*(1-.5*t); sx=r.uniform(.86,1.10); d=np.hypot(X-sx,(Y-horiz+.12)*1.05); I+=c((110,74,30))*np.exp(-(d/.34)**2)[...,None]; I=np.where((d<.075)[...,None],c((255,238,190)),I)
    for k,(z,amp,f) in enumerate(((0.,.15,(196,130,88)),(.012,.10,(158,98,66)),(.03,.05,(118,74,50)))):
        q=np.interp(x[0],np.linspace(0,b,16),np.repeat(r.uniform(0,1,8),2)[:16]); q=np.convolve(np.pad(q,6,mode='edge'),np.ones(13)/13,'valid'); m=Y>horiz+z-amp*np.clip(q*1.7-.7,0,1)-.008*welle(r,1,b,2,h*.04,3)[0]; I=np.where(m[...,None],c(f)*(.93+.14*welle(r,h,b,h*.012,h*.3,2))[...,None],I)
    m=Y>horiz+.035; e=np.clip((Y-horiz-.035)/(1-horiz),0,1)[...,None]; G=(c((206,146,92))*(1-e)+c((112,76,48))*e)*(.80+.40*welle(r,h,b,h*.02,h*.4,4))[...,None]; I=np.where(m[...,None],G,I); s=np.exp(-((Y-horiz-.03)/.05)**2)*welle(r,h,b,h*.06,h*.5,3); return np.clip(I+c((90,62,34))*s[...,None],0,255)
def fertigbild(V,s=2):
    """verkleinern, Rand abdunkeln, Rahmen in Oliv mit Bronzelinie und Sechseckecken"""
    V=np.clip(V,0,255).reshape(F_G[1],s,F_G[0],s,3).mean((1,3)); y,x=np.mgrid[-1:1:F_G[1]*1j,-1:1:F_G[0]*1j]; V=V*(1.06-.26*(x*x+y*y))[...,None]; h,b=V.shape[:2]; yy,xx=np.mgrid[:h,:b]; d=np.minimum(np.minimum(xx,b-1-xx),np.minimum(yy,h-1-yy)); ec=np.minimum.reduce([(np.minimum(xx,b-1-xx)*.866+np.minimum(yy,h-1-yy)*.5)-7]); d=np.minimum(d,ec); V=np.where((d<5)[...,None],c((62,66,46)),V); V=np.where((d<1)[...,None],c((26,28,20)),V); V=np.where(((d>=3)&(d<4.4))[...,None],c((196,150,76)),V); V=np.where(((d>=5)&(d<6))[...,None],V*.35,V); return np.clip(V,0,255)
def setze_vor(O,wi,ne,ho,mitte,seed,s=2,horiz=.66,kante=1):
    G=(255,0,255); V=aufnahme_(O,F_G[0]*s,F_G[1]*s,wi,ne,ho,mitte,G).astype(float); w_=(V==c(G)).all(2); V=V*c((1.20,1.08,.95))+6
    if kante: f=np.zeros(w_.shape,bool); f[1:-1,1:-1]=(~w_)[1:-1,1:-1]&(w_[1:-1,2:]|w_[:-2,1:-1]|w_[:-2,2:]); V=np.where(f[...,None],V*.5+c((255,204,130))*.55,V)       # Abendsonne von hinten rechts
    V[w_]=himmel_(F_G[0]*s,F_G[1]*s,seed,horiz)[w_]; return V
def mine(o,r=1.55,seed=0,tief=.0):
    """flache Panzermine: Topf mit Rippen, sechseckiger Druckteller, Tragegriff; Erdwulst ringsum"""
    o=c(o,float); S=walze(o-c((0,0,.25+tief)),(0,0,1),[(0,r*.96),(.05,r),(.60,r),(.68,r*.93),(.70,r*.70)],'kunst',24,farbe=(80,86,58),ring=((.55,.66,(150,130,70)),))+deckel(o+c((0,0,.44-tief)),(0,0,1),r*.72,'kunst',24,farbe=(70,76,52))+sechs(o+c((0,0,.42-tief)),(0,0,1),r*.56,.20,'kunst',oben=(1,.3,0),farbe=(98,102,70))+sechs(o+c((0,0,.60-tief)),(0,0,1),r*.22,.12,'kunst',oben=(1,.3,0),farbe=(170,66,44))
    S+=[q for i in range(6) for q in walze(o+c((r*.80*math.cos(i*math.pi/3+.3),r*.80*math.sin(i*math.pi/3+.3),.42-tief)),(0,0,1),[(0,.12),(.08,.12),(.10,.02)],'stahl',7)]+strang(zug([o+c((r*.98,-.35,.12)),o+c((r*1.22,-.2,.2)),o+c((r*1.22,.2,.2)),o+c((r*.98,.35,.12))],7),.06,'stahl',5)
    g=np.random.default_rng(seed); A=np.linspace(0,2*math.pi,25); z=[g.uniform(.6,1.3,24) for _ in range(1)][0]; z=np.r_[z,z[:1]]; S+=[Stueck([[o+c((q*r*math.cos(a),q*r*math.sin(a),h_*z[i])) for i,a in enumerate(A)] for q,h_ in((1.0,.12),(1.10,.34),(1.28,.26),(1.62,-.06))],'boden',('dir',0,0,1),zu=True)]; return S
def minenfeld():
    X=np.linspace(-13,16,20); Y=np.linspace(-24,24,20); g=np.random.default_rng(4); Z=g.uniform(-.12,.12,(20,20)); S=[Stueck([[(x,y,-.05+Z[i,j]) for j,y in enumerate(Y)] for i,x in enumerate(X)],'boden',('dir',0,0,1),dichte=.45)]
    for i,(p,t) in enumerate((((4.6,-2.5,0),.0),((1.2,2.7,0),.08),((-3.2,-3.6,0),.05),((-5.6,1.2,0),.10),((-8.6,-6.0,0),.05),((-10.6,-1.2,0),.12),((-9.4,5.4,0),.05),((7.2,-6.6,0),.1))): S+=mine(p,1.55,i,t)
    b=c((5.6,3.1,0)); ax=ein((1,.0,.12)); u=ein(c((-.12,.04,1.))); u=ein(u-ax*(u@ax)); e=np.cross(u,ax); o=b+u*3.35+ax*.12; R=lambda q,t=0.:[o+ax*t+(e*math.cos(a)+u*math.sin(a))*q for a in np.radians((90,210,330,450))]
    S+=walze(b-c((0,0,.4)),u,[(0,.12),(.03,.15),(3.9,.15),(3.95,.10)],'kunst',7,farbe=(120,92,60))+[Stueck([R(.02,.05),R(1.42,.05)],'warnbild',('dir',*ax),zu=True,glatt=False,o=tuple(o),e=tuple(e),u=tuple(u),dichte=1.8),Stueck([R(1.42,.05),R(1.42,-.05)],'kunst','aussen',zu=True,glatt=False,farbe='schwarz')]
    for q in S: q.K=[0]*q.P.shape[0]; q.k.setdefault('staub',.5)
    malen.AKT=(malen.Gitter(S[1:],.25),None); A,_=atlas(S,1024,5); V,N,T,Fl,_=netzk(S); return setze_vor([(V,N,T,Fl,ton_(A),(1,1,1))],4,16,10.0,(0,.2,1.7),7,horiz=.30,kante=0)
def feld_(n,f=None,X=None):
    if n=='MINENFELD': return fertigbild(minenfeld())
    if f is None: f=TRUPP[n](); X=fertig_(f,1024,7)
    a,b,wi,ne,ho,dm=STAND[n]; k=welt(f.P,lokal(animation(a),b))[f.i['KOPF']][:3,3]; return fertigbild(setze_vor(pose_(f,X,a,b,BRONZE),wi,ne,ho,k+c(dm),FELD.index(n)+11))
def blatt_(B):
    I=np.zeros((256,2048,3),np.uint8)
    for i,n in enumerate(FELD): I[:F_G[1],i*256:i*256+F_G[0]]=B[n]
    return I
if __name__=='__main__': write_png(sys.argv[1],reihe([feld_(n) for n in sys.argv[2:] or FELD],3))
