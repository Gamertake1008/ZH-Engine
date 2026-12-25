"""BRICS-Fahrzeuge: gemeinsamer Baukasten (Oberflaechen, Grundformen, Bauteile, Bildblatt, Knochen, Vorschau).

Aus form.py kommt nur das Rechnen. Achsen: x vorn, y links, z oben, Boden z=0.
Ein Fahrzeug ist eine Funktion -> (Stuecke, Knochen, Bewegungen, Teile). Stil 'team' = Spielerfarbe, 'KETTE' = laufende Kette.
k-Werte an Stuecken: farbe (Grundton), bolzen=1 (Schraubenreihe am Rand), platten=n (Plattengroesse), zier=1 (faellt bei Schaden ab), bild=Schluessel (teilt sein Bild).
Bauteile stehen, wenn nichts anderes gesagt ist, in eigener Lage um den Ursprung und werden mit setze(S,ort,dreh=...) hingestellt."""
import os,sys,math,copy,numpy as np
_h=os.path.dirname(os.path.abspath(__file__))
for _p in('../../renderer/terrainhd','../../renderer/effecthd','../gla_luft','..'): sys.path.insert(0,os.path.normpath(os.path.join(_h,_p)))
import form
sys.path.insert(0,_h)
from form import Stueck,dreh,scheibe,raster,packen,netz
w=form.w; c=np.array; pi=math.pi
SAND=(130,126,90); HELL=(146,143,106); OLIV=(92,97,66); DUNKEL=(66,70,54); BRONZE=(176,132,62); STAHL=(126,126,120); BLECH=(118,134,146); STAUB=(178,158,116)
# ================================================================ Rauschen im Raum, damit Schmutz ueber Kanten weiterlaeuft
_r=np.random.default_rng(4711); _T=_r.random(4096).astype(np.float32); _P=_r.permutation(4096)
def r3(p,s=1.,k=0,okt=3):
    """Rauschen 0..1 an Raumpunkten p (...,3), s = Koernung in Einheiten"""
    A=0.; g=0.; p=c(p,np.float32)/np.float32(s)+k*17.3
    for o in range(okt):
        i=np.floor(p).astype(np.int64); f=(p-i).astype(np.float32); f=f*f*(3-2*f); H=lambda a,b,d:_T[_P[(_P[(_P[(i[...,0]+a)&4095]+i[...,1]+b)&4095]+i[...,2]+d)&4095]]
        x,y,z=f[...,0],f[...,1],f[...,2]; L=lambda b,d:H(0,b,d)*(1-x)+H(1,b,d)*x; A=A+.5**o*((L(0,0)*(1-y)+L(1,0)*y)*(1-z)+(L(0,1)*(1-y)+L(1,1)*y)*z); g+=.5**o; p=p*2.03+5.1
    return A/g
wo=lambda m,a,b:np.where(m[...,None],a,b)
def misch(A,B,m): m=m[...,None] if m.ndim==2 else m; return A*(1-m)+c(B,float)*m
auf=lambda v,a,b:np.clip((v-a)/(b-a),0,1)
# ================================================================ Oberflaechen
class Feld:
    def __init__(s,st,H,B,D,pos,nor,ao,rng):
        s.st,s.H,s.B,s.D,s.pos,s.nor,s.ao,s.rng,s.k=st,H,B,D,pos,nor,ao,rng,st.k; s.yy,s.xx=np.mgrid[:H,:B]; s.x=(s.xx+.5)/B; s.y=(s.yy+.5)/H
        if isinstance(st,Vieleck):      # Abstand zum echten Umriss
            Q=st.UV[0]*(B,H); s.rand=np.full((H,B),1e9)
            for a,b in zip(Q,np.roll(Q,-1,0)): e=b-a; t=np.clip(((s.xx+.5-a[0])*e[0]+(s.yy+.5-a[1])*e[1])/max(1e-9,e@e),0,1); s.rand=np.minimum(s.rand,np.hypot(s.xx+.5-a[0]-t*e[0],s.yy+.5-a[1]-t*e[1])/D)
        else: s.rand=np.minimum(np.minimum(s.xx,B-1-s.xx)+.5,1e9 if st.zu else np.minimum(s.yy,H-1-s.yy)+.5)/D
        s.kante=not st.glatt or not st.zu; s.n1=r3(pos,2.6,1); s.n2=r3(pos,.55,2); s.n3=r3(pos,.16,3,2)
    def e(s,f): return np.ones((s.H,s.B,3))*c(f,float)
    def polar(s): return s.x,s.y*2*pi
    def strom(s,a=.35,b=3.2):   # senkrechte Laeufer
        return r3(s.pos*c((1/a,1/a,1/b)),1.,5,3)
def staub(f,I,n=1.):
    """heller Staub: unten viel, auf waagrechten Flaechen etwas, in Ecken mehr"""
    z=f.pos[...,2]; m=np.clip(.62*np.exp(-np.clip(z-.6,0,99)/2.6)+.30*np.clip(f.nor[...,2],0,1)+.22*(1-f.ao)-.10,0,1)*auf(f.n1*.65+f.n2*.35,.30,.68)*n; return misch(I,STAUB,np.clip(m,0,.75))
def abrieb(f,I,n=1.,grund=(74,62,48)):
    """abgewetzte Kanten: erst Grundierung, darin blanker Stahl"""
    if not f.kante: return I
    t=(.07 if not f.k.get('fein') else .035)+.42*auf(f.n2*.6+f.n3*.4,.50,.80)*n; m=f.rand<t; I=wo(m,I*.45+c(grund)*.55*(.8+.5*f.n3[...,None]),I); return wo(f.rand<t*.55,c((158,156,146))*(.75+.45*f.n3[...,None]),I)
def lack(f,F=None):
    """geschweisster, sandgruen gestrichener Stahl"""
    k=f.k; F=k.get('farbe',F or SAND); H,B,D=f.H,f.B,f.D; I=f.e(F)*(.90+.20*f.n1)[...,None]*(.96+.08*f.n3)[...,None]; g=k.get('platten',5.5)
    I=misch(I,c(F)*1.16+10,auf(f.n1,.52,.75)*.45)      # ausgeblichen
    if min(H,B)/D>1.6 and not f.st.zu and g:
        n,m=max(1,round(H/D/g)),max(1,round(B/D/g/1.3)); a,b=(f.x*m)%1*B/m/D,(f.y*n)%1*H/n/D; i,j=(f.x*m).astype(int),(f.y*n).astype(int); I*=(.95+.10*((i*5+j*3+int(H))%4)/3)[...,None]
        for q,l,N,s in((np.minimum(a,B/m/D-a),f.yy/D,m,f.xx/B),(np.minimum(b,H/n/D-b),f.xx/D,n,f.yy/H)):     # Schweissraupen auf den Stoessen
            if N>1 and k.get('fein'): I=wo(q<max(.045,.7/D),I*.50,wo(q<max(.10,1.6/D),I*1.12,I))      # Flugzeughaut: feine Blechstoesse
            elif N>1: r=(q<.16)&(s*N>.5)&(s*N<N-.5); I=wo(r,I*(.72+.62*np.abs(np.sin(l*pi/.17)))[...,None],I); I=wo((q>=.16)&(q<.30)&(s*N>.5)&(s*N<N-.5),I*.80,I)
    if k.get('bolzen') and min(H,B)/D>.8:
        s=k.get('teilung',2.1); d=k.get('saum',.40); r=max(.105 if not k.get('fein') else .045,(.8 if not k.get('fein') else .62)/D)
        for u,v,L in((f.xx/D,f.rand_y,B/D),(f.yy/D,f.rand_x,H/D)):
            q=L/max(1,round(L/s)); a=((u+q/2)%q)-q/2; R=np.hypot(a,v-d); ok=(u>d*.6)&(u<L-d*.6); I=wo((R<r*1.6)&ok,I*.74,I); I=wo((R<r)&ok,I*1.42+8,I)
    v=1-np.abs(f.nor[...,2]); s=f.strom(); I*=(1-.34*auf(s,.55,.80)*v)[...,None]; I=misch(I,STAUB,.28*auf(1-s,.58,.80)*v)
    if f.kante: I*=(.80+.20*auf(f.rand,0,.5))[...,None]; I=wo((f.rand>.08)&(f.rand<.08+max(.09,1.2/D)),I*1.20+6,I)
    return abrieb(f,staub(f,I,k.get('staub',1.)),k.get('abrieb',1.))
S_={}
def stil(*n):
    def g(f):
        for q in n or(f.__name__.strip('_'),): S_[q]=f
        return f
    return g
stil('lack')(lack); S_['hell']=lambda f:lack(f,HELL); S_['oliv']=lambda f:lack(f,OLIV); S_['dunkelgruen']=lambda f:lack(f,DUNKEL)
@stil('kante')
def _kante(f): F=f.k.get('farbe',SAND); I=f.e(F)*1.30+8; m=auf(f.n2*.5+f.n3*.5,.44,.60); return misch(I*(.9+.2*f.n3)[...,None],(150,146,132),m*.8)
@stil('team')
def _team(f):
    I=f.e((222,)*3)*(.92+.12*f.n1)[...,None]; I*=(1-.16*auf(f.strom(),.55,.8)*(1-np.abs(f.nor[...,2])))[...,None]; I=wo(f.rand<.10,I*.62,I); t=.10+.30*auf(f.n2*.5+f.n3*.5,.56,.74); I=wo((f.rand<t),I*.58,I); return I
@stil('bronze')
def _bronze(f): I=f.e(BRONZE)*(.80+.36*f.n2)[...,None]; I=wo(f.rand<.07,I*.6,I); return staub(f,I,.5)
@stil('blank')
def _blank(f):      # Kolbenstange, blanker Stahl; Glanzstreifen laengs
    return f.e((176,178,180))*(.52+.62*np.abs(np.sin((f.y*2+.2)*pi))**2)[...,None]*(.92+.16*f.n3)[...,None]
@stil('stahl')
def _stahl(f): I=f.e(f.k.get('farbe',STAHL))*(.62+.55*f.n2)[...,None]*(.9+.2*f.n3)[...,None]; I=misch(I,(108,74,46),.40*auf(f.n1,.52,.78)); return staub(f,abrieb(f,I,.8,(60,56,52)),.9)
@stil('schneide')
def _schneide(f): I=f.e((168,164,152))*(.62+.5*r3(f.pos*c((1,3.,.5)),.5,7))[...,None]; return staub(f,I,.7)
@stil('schild')
def _schild(f):     # Raeumschild: unten blankgescheuert, oben gestrichen
    I=lack(f,SAND); z=f.pos[...,2]; s=r3(f.pos*c((1,.8,3.2)),.5,8); m=auf(5.6-z+2.6*(s-.5),0,2.6); J=f.e((150,144,128))*(.55+.75*s)[...,None]; J=misch(J,(126,92,58),.55*auf(f.n1,.45,.7)); return misch(I,J,m*.90)
@stil('gummi')
def _gummi(f): I=f.e((44,43,42))*(.75+.5*f.n2)[...,None]; return misch(I,(128,112,82),.52*auf(f.n1*.5+f.n2*.5,.42,.72))
@stil('stollen')
def _stollen(f): I=f.e((50,48,46))*(.75+.5*f.n2)[...,None]; return misch(I,(140,122,90),.50*auf(f.n2,.40,.75))
@stil('felge')
def _felge(f):
    """Radschuessel: x = Halbmesser, y = Winkel; sechs Loecher, zwoelf Bolzen, Farbe wie die Karosserie"""
    r,a=f.polar(); I=f.e(f.k.get('farbe',SAND))*(.82+.34*f.n2)[...,None]; q=np.abs((a*6/2/pi)%1-.5); I=wo((np.hypot((r-.63)*2.6,q*1.5)<.33),c((20,20,18)),I); I=wo((np.hypot((r-.63)*2.6,q*1.5)>=.33)&(np.hypot((r-.63)*2.6,q*1.5)<.41),I*1.35,I)
    t=np.abs((a*12/2/pi)%1-.5)*2*pi*r/12; I=wo(np.hypot(r-.36,t)<.045,I*1.9+12,wo(np.hypot(r-.36,t)<.075,I*.5,I)); I=wo((r>.85)&(r<.89),I*.42,I); I=wo(r>.95,I*.55,I); I=wo((r>.89)&(r<.95),I*1.22,I); return misch(I,STAUB,.34*auf(f.n2,.42,.72))
@stil('rolle')
def _rolle(f):
    """Laufrolle: Gummirand, Schuessel mit sechs Rippen"""
    r,a=f.polar(); I=f.e(SAND)*(.78+.34*f.n2)[...,None]; q=np.abs((a*6/2/pi)%1-.5); I=wo((q<.055)&(r>.34)&(r<.76),I*1.38,I); I=wo((q>.36)&(r>.44)&(r<.68),I*.42,I); I=wo((r>.76)&(r<.80),I*.40,I); I=wo(r>=.80,c((46,45,43))*(.8+.4*f.n3)[...,None],I); return misch(I,STAUB,.40*auf(f.n2,.38,.72))
@stil('zahnkranz')
def _zahnkranz(f): r,a=f.polar(); I=f.e((112,108,96))*(.72+.45*f.n2)[...,None]; q=np.abs((a*6/2/pi)%1-.5); I=wo(np.hypot((r-.62)*2.6,q*1.5)<.35,c((24,23,20)),I); I=wo((r>.80)&(r<.84),I*.5,I); I=wo(r<.36,c(SAND)*(.8+.3*f.n2)[...,None],I); return misch(I,STAUB,.36*auf(f.n2,.38,.72))
@stil('kettenrand')
def _kettenrand(f): u=((f.xx if f.B>f.H else f.yy)/f.D/.85)%1; I=wo(u<.76,c((104,99,88)),c((26,25,23)))*(.75+.5*f.n2)[...,None]; I=wo((np.abs(u-.38)<.13)&(np.abs((f.y if f.B>f.H else f.x)-.5)<.22),I*.5,I); return misch(I,STAUB,.38*auf(f.n1,.36,.66))
@stil('glas')
def _glas(f):       # Panzerglas: dunkel gruenblau, Himmel spiegelt sich oben
    v=f.y if f.k.get('hoch','y')=='y' else f.x; I=f.e((38,52,54))*(.75+.5*f.n1)[...,None]; I+=c((66,82,86))*np.exp(-((f.x*.6+v-.75)/.16)**2)[...,None]+c((34,44,46))*np.exp(-((f.x*.6+v-1.15)/.06)**2)[...,None]; I=misch(I,STAUB,.24*auf(f.n2,.45,.8)*(.4+.6*auf(.5-f.rand,0,.5))); return wo(f.rand<max(.10,1.2/f.D),c((22,23,20)),I)
@stil('linse')
def _linse(f): r,_=f.polar(); I=f.e((196,200,190))*(.62+.40*np.abs(np.cos(f.y*pi*10)))[...,None]*(1.05-.35*r)[...,None]; return wo(r>.88,c((58,58,50)),misch(I,STAUB,.25*f.n2))
@stil('orange')
def _orange(f): u=(f.y*10)%1; I=f.e((226,128,24))*(.72+.45*np.abs(u-.5)*2)[...,None]; I+=c((26,50,40))*np.exp(-((f.y-.35)/.05)**2)[...,None]; return misch(I,STAUB,.15*f.n2)
@stil('rotlicht')
def _rotlicht(f): I=f.e((150,34,24))*(.75+.4*np.abs(((f.xx+f.yy)/f.D/.18)%1-.5))[...,None]; return wo(f.rand<.05,c((40,38,34)),I)
@stil('warn')
def _warn(f): b=f.k.get('breit',1.1); s=f.k.get('sinn',1); q=((f.pos[...,1]*s+f.pos[...,2]+f.pos[...,0])/b)%2<1; I=wo(q,c((214,160,44.)),c((38,37,34.)))*(.80+.3*f.n2)[...,None]; return staub(f,abrieb(f,I,1.),.9)
@stil('lamellen')
def _lamellen(f): u=((f.yy if not f.k.get('quer') else f.xx)/f.D/f.k.get('teil',.52))%1; I=f.e(f.k.get('farbe',SAND))*(.16+1.12*u**1.4)[...,None]*(.88+.24*f.n2)[...,None]; I=wo(f.rand<min(.26,.10*min(f.H,f.B)/f.D),c(f.k.get('farbe',SAND))*(.9+.2*f.n2)[...,None],I); return staub(f,abrieb(f,I,.6),.8)
@stil('gitter')
def _gitter(f):     # Wabengitter
    g=max(.42,5/f.D); X,Y=f.xx/f.D/g,f.yy/f.D/g/.866; q=np.full((f.H,f.B),9.)
    for o in(0,1): j=np.round((Y-o)/2)*2+o; i=np.round(X-o*.5)+o*.5; dx,dy=np.abs(X-i),np.abs(Y-j)*.866; q=np.minimum(q,np.maximum(dx,dx*.5+dy*.866))
    I=wo(q<.36,c((16,17,15)),c((116,112,90))*(.8+.4*f.n2)[...,None]); return wo(f.rand<.22,c(SAND)*(.85+.3*f.n2)[...,None],I)
@stil('riffel')
def _riffel(f):     # Traenenblech
    g=max(.48,6/f.D); X,Y=f.xx/f.D/g,f.yy/f.D/g; i=(np.floor(X)+np.floor(Y))%2; a,b=X%1-.5,Y%1-.5; u=np.where(i>0,a+b,a-b)*.707; v=np.where(i>0,a-b,a+b)*.707; m=(np.abs(u)<.40)&(np.abs(v)<.11); I=f.e(f.k.get('farbe',(112,110,92)))*(.80+.30*f.n1)[...,None]; I=wo(m,I*1.42+8,wo((np.abs(u-.03)<.42)&(np.abs(v-.10)<.13),I*.70,I)); I=misch(I,(150,148,138),.45*auf(f.n1,.55,.72)*m); return staub(f,abrieb(f,I,.8),1.)
@stil('well')
def _well(f):       # graublaues Wellblech, Sicken senkrecht (quer=1: waagrecht)
    u=((f.xx if not f.k.get('quer') else f.yy)/f.D/f.k.get('teil',.95))%1; t=np.clip(np.abs(u-.5)*4-.5,0,1); s=np.where(u<.5,1,-1)*((t>0)&(t<1)); I=f.e(f.k.get('farbe',BLECH))*(.80+.22*t+.20*s)[...,None]*(.86+.28*f.n1)[...,None]; I=misch(I,(116,76,48),.55*auf(f.n1*.5+f.strom()*.5,.56,.74)); I*=(1-.25*auf(f.strom(),.55,.8))[...,None]; return staub(f,abrieb(f,I,.9),1.)
@stil('plane')
def _plane(f): I=f.e(f.k.get('farbe',(108,104,74)))*(.72+.50*r3(f.pos*c((1.,.6,.8)),1.7,9))[...,None]*(.95+.10*f.n3)[...,None]; I*=(1-.22*auf(np.abs(r3(f.pos*c((.5,1.,1.)),1.3,12)-.5),.06,0))[...,None]; I=wo((f.rand>.22)&(f.rand<.30)&(f.k.get('saum',1)>0),I*.72,I); return staub(f,I,1.)
@stil('holz')
def _holz(f): L,Q=(f.xx,f.yy) if f.B>=f.H else (f.yy,f.xx); g=f.k.get('brett',1.1)*f.D; i=(Q/g).astype(int); I=f.e((142,112,74))*(.72+.28*((i*7)%5)/4)[...,None]*(.70+.55*r3(np.stack([L/f.D*.35,Q/f.D*4.,i*3.1],-1),1.,4))[...,None]; I=wo((Q%g)<max(1.2,.07*f.D),I*.35,I); return staub(f,I,.7)
@stil('sack')
def _sack(f): return f.e((158,142,104))*(.66+.55*f.n2)[...,None]*(.92+.12*np.sin(f.xx*2*pi/max(2.2,f.D*.16)))[...,None]
@stil('seil')
def _seil(f): u=((f.xx+f.yy*1.3)/max(3.,.30*f.D))%1; return f.e(f.k.get('farbe',(92,90,84)))*(.55+.75*np.sin(u*pi))[...,None]
@stil('schlauch')
def _schlauch(f): return f.e((40,40,38))*(.70+.55*np.abs(np.sin((f.y+.15)*pi)))[...,None]*(.9+.2*f.n2)[...,None]
@stil('russ')
def _russ(f): I=f.e((92,84,74))*(.6+.6*f.n2)[...,None]; return misch(I,(26,24,22),auf(f.x,.35,.95)*.85)
@stil('dunkel')
def _dunkel(f): return f.e((40,40,35))*(.6+.6*f.n1)[...,None]
@stil('schwarz')
def _schwarz(f): return f.e((14,14,13))
def male(st,H,B,D,pos,nor,ao,rng,schaden=0,brand=0):
    f=Feld(st,H,B,D,pos,nor,ao,rng); f.rand_x=np.minimum(f.xx,B-1-f.xx)/D; f.rand_y=np.minimum(f.yy,H-1-f.yy)/D; I=S_[st.stil](f)
    if st.stil=='team': I*=(.66+.34*ao)[...,None]
    else: I*=(.36+.70*ao)[...,None]*(.90+.10*nor[...,2:3])
    if schaden:
        q=r3(pos,3.4,21,4); b=auf(q,.50,.62)*.82*schaden; I=misch(I,(22,19,17),b*(.6 if st.stil=='team' else 1)); m=auf(.05-np.abs(q-.52),0,.03)*auf(f.n3*.5+f.n2*.5,.50,.60)*(st.stil!='team'); I=misch(I,(96,84,70),m*.7)      # abgeplatzter Lack am Brandrand
        for _ in range(int(H*B/(D*D)*.05)):       # Einschuesse mit aufgeworfenem Rand
            y,x=rng.integers(0,H),rng.integers(0,B); R=D*rng.uniform(.10,.24); n=int(R*2.4)+2; o=np.s_[max(0,y-n):y+n+1,max(0,x-n):x+n+1]; r=np.hypot(f.yy[o]-y,f.xx[o]-x); L=I[o]; L[r<R*1.9]*=.62; L[(r>=R)&(r<R*1.35)]=L[(r>=R)&(r<R*1.35)]*1.6+34; L[r<R]=10
    if brand and st.stil!='schwarz': t=I.mean(2,keepdims=True); I=I*.16+t*.20+c((24,20,17))*(.4+1.0*f.n1)[...,None]; I=misch(I,(98,64,42),.46*auf(f.n1*.5+f.n2*.5,.48,.66)); I=misch(I,(122,116,106),.30*auf(f.n2,.60,.78)*np.clip(nor[...,2],0,1))
    return np.clip(I,0,255)
# ================================================================ Grundformen
def e_(v): v=c(v,float); return v/np.linalg.norm(v)
def basis(ax): a=e_(ax); h=c((0,0,1.)) if abs(a[2])<.95 else c((1.,0,0)); e=e_(np.cross(h,a)); return a,e,np.cross(a,e)
def rx(g): q=math.radians(g); return c([[1,0,0],[0,math.cos(q),-math.sin(q)],[0,math.sin(q),math.cos(q)]])
def ry(g): q=math.radians(-g); return c([[math.cos(q),0,math.sin(q)],[0,1,0],[-math.sin(q),0,math.cos(q)]])      # Nase g Grad hoch
def rz(g): q=math.radians(g); return c([[math.cos(q),-math.sin(q),0],[math.sin(q),math.cos(q),0],[0,0,1]])
SPIEGEL=np.diag((1.,-1.,1.))
def bewege(S,R=None,d=(0,0,0),o=(0,0,0)):
    R=np.eye(3) if R is None else R; o=c(o,float); sp=np.linalg.det(R)<0
    for s in S: s.P=(s.P-o)@R.T+o+c(d,float); s.N=s.N@R.T; s.dreh=s.dreh!=sp
    return S
def setze(S,ort,dreh=0,neig=0,roll=0): return bewege(S,rz(dreh)@ry(neig)@rx(roll),ort)
def spiegle(S): return bewege([copy.copy(s) for s in S],SPIEGEL)
def an(S,kn):
    for s in S: s.knochen=kn
    return S
def zier(S):
    for s in S: s.k={**s.k,'zier':1}
    return S
def beide(f): return f(1)+f(-1)
class Vieleck(Stueck):
    """ebenes, beliebig (auch nach innen) geknicktes Vieleck mit unverzerrtem Bild"""
    def __init__(s,P,stil,aus,knochen='CHASSIS',dichte=1.,**k):
        P=c(P,float); q=np.roll(P,-1,0); n=np.cross(P-P[0],q-P[0]).sum(0); n/=max(1e-12,np.linalg.norm(n)); s.P=P[None]; s.stil,s.knochen,s.dichte,s.k=stil,knochen,dichte,k; s.zu=s.glatt=False; s.uvart='plan'
        if n@c(aus,float)<0: P=P[::-1]; s.P=P[None]; n=-n
        u=np.cross((0,0,1.),n) if abs(n[2])<.9 else c((1.,0,0)); u/=np.linalg.norm(u); v=np.cross(n,u); Q=np.stack([P@u,P@v],1); mn=Q.min(0); g=np.maximum(np.ptp(Q,0),1e-6); s.UV=((Q-mn)/g)[None]; s.gr=tuple(g); s.N=np.broadcast_to(n,s.P.shape).copy(); s.dreh=False; s.tri=_ohren(Q)
    def dreiecke(s): return [((0,a),(0,d),(0,b)) if s.dreh else ((0,a),(0,b),(0,d)) for a,b,d in s.tri]
def _ohren(Q):
    K=lambda a,b,d:(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0]); I=list(range(len(Q))); T=[]
    while len(I)>3:
        for i in range(len(I)):
            a,b,d=I[i-1],I[i],I[(i+1)%len(I)]
            if K(Q[a],Q[b],Q[d])<=1e-9: continue
            if any(K(Q[a],Q[b],Q[j])>=-1e-9 and K(Q[b],Q[d],Q[j])>=-1e-9 and K(Q[d],Q[a],Q[j])>=-1e-9 for j in I if j not in(a,b,d)): continue
            T.append((a,b,d)); I.pop(i); break
        else: I.pop(0) if abs(K(Q[I[-1]],Q[I[0]],Q[I[1]]))<1e-6 else T.append((I[0],I[1],I[2])) or I.pop(1)
    return T+[tuple(I)]
def viereck(a,b,d,e,st,aus,/,**k):
    q=c([a,b,d,e],float); g=np.linalg.norm(q[0]-q[1]+q[2]-q[3]); n=np.cross(q[1]-q[0],q[3]-q[0]); l=np.linalg.norm(n)
    if l>3 and g>.4 and st not in('lamellen','glas') and abs((q[2]-q[0])@n/l)<.02: return Vieleck(q,st,aus,**k)      # schiefe Vierecke unverzerrt bemalen
    return Stueck([[a,e],[b,d]],st,('dir',*aus),glatt=False,**k)
def _einwaerts(P,f):
    """Vieleck (2D) um f nach innen versetzen"""
    P=c(P,float); s=np.sign((P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]).sum()); e=np.roll(P,-1,0)-P; e/=np.linalg.norm(e,axis=1,keepdims=True); n=np.stack([-e[:,1],e[:,0]],1)*s; m=np.roll(n,1,0); return P+f*(n+m)/np.maximum(.35,1+(n*m).sum(1))[:,None]
_ORT={'xz':lambda q,h:(q[0],h,q[1]),'xy':lambda q,h:(q[0],q[1],h),'yz':lambda q,h:(h,q[0],q[1])}
def ringe(R,st,k0=None,k1=None,seiten={},kanten=(),**k):
    """Mantel ueber mehrere gleich lange Punktringe, dazu Deckel k0 (erster) und k1 (letzter); seiten: {Kante: Stil oder None}; kanten = schmale Fasen-Baender"""
    R=[c(r,float) for r in R]; S=[]; d=R[-1].mean(0)-R[0].mean(0); q=np.roll(R[-1],-1,0); a=np.cross(R[-1]-R[-1][0],q-R[-1][0]).sum(0)@d; k2={x:y for x,y in k.items() if x not in('bolzen',)}
    for b,(A,B) in enumerate(zip(R,R[1:])):
        for i in range(len(A)):
            j=(i+1)%len(A); s=seiten.get((b,i),seiten.get(i,st)) if b not in kanten else 'kante'
            if s is None or b in kanten and seiten.get(i,st) is None: continue
            n=np.cross(A[j]-A[i],B[i]-A[i])+np.cross(B[j]-B[i],B[i]-A[i]); n=n if a>0 else -n; S.append(viereck(A[i],A[j],B[j],B[i],s,tuple(n),**(k2 if b in kanten else k)))
    if k0: S.append(Vieleck(R[0],k0,-d,**k))
    if k1: S.append(Vieleck(R[-1],k1,d,**k))
    return S
def prisma(P,ebene,a,b,st,fase=0.,oben=None,unten=None,seiten={},**k):
    """Vieleck P in einer Ebene ('xz','xy','yz') von a bis b gezogen, mit gebrochenen Kanten; oben/unten = Stil der Deckel ('' = offen)"""
    o=_ORT[ebene]; a,b=min(a,b),max(a,b); X=lambda Q,h:[o(q,h) for q in Q]; ob=st if oben is None else oben; un=st if unten is None else unten
    if not fase: return ringe([X(P,a),X(P,b)],st,un,ob,seiten,**k)
    Q=_einwaerts(P,fase); r=[]; ka=[]
    if un: r.append(X(Q,a)); ka.append(0)
    r+=[X(P,a+(fase if un else 0)),X(P,b-(fase if ob else 0))]
    if ob: ka.append(len(r)-1); r.append(X(Q,b))
    return ringe(r,st,un,ob,seiten,ka,**k)
def rechteck(x0,x1,y0,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def eckig(x0,x1,y0,y1,f):
    """Rechteck mit abgeschraegten Ecken"""
    return [(x0+f,y0),(x1-f,y0),(x1,y0+f),(x1,y1-f),(x1-f,y1),(x0+f,y1),(x0,y1-f),(x0,y0+f)]
def sechseck(r,x=0,y=0,sx=1.,dreh_=0): return [(x+sx*r*math.cos(q),y+r*math.sin(q)) for q in np.radians(dreh_+60*np.arange(6))]
def block(x0,x1,y0,y1,z0,z1,st='lack',fase=.14,oben=None,unten='',**k):
    """Kasten mit gebrochenen Kanten, unten offen, wenn nicht anders gesagt"""
    x0,x1=sorted((x0,x1)); y0,y1=sorted((y0,y1)); sn=k.pop('seiten',{}); return prisma(rechteck(x0,x1,y0,y1),'xy',z0,z1,st,fase,oben,unten,sn,**k)
def quader(x0,x1,y0,y1,z0,z1,st,oben=None,unten=None,**k): return block(x0,x1,y0,y1,z0,z1,st,0,oben,unten if unten is not None else st,**k)
def pfosten(a,b,r,st,n=6,r2=None,kappe=False,**k):
    a,b=c(a,float),c(b,float); l=np.linalg.norm(b-a); return [dreh(a,b-a,[(0,r),(l,r2 or r)],st,n,**k)]+([scheibe(b,b-a,r2 or r,st,n,**k),scheibe(a,a-b,r,st,n,**k)] if kappe else [])
def walze(a,b,r,st,deckel=None,n=12,rille=0.,**k):
    """Zylinder mit Deckeln und gebrochenen Kanten"""
    a,b=c(a,float),c(b,float); l=np.linalg.norm(b-a); f=min(.10,l*.2,r*.3); return [dreh(a,b-a,[(0,r-f),(f,r),(l-f,r),(l,r-f)],st,n,**k),scheibe(b,b-a,r-f,deckel or st,n,**k),scheibe(a,a-b,r-f,deckel or st,n,**k)]
def leitung(P,r,st='schlauch',n=6,kappe=False,**k):
    """Rohr oder Schlauch entlang von Punkten"""
    P=c(P,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); _,e,_=basis(T[0]); G=[]
    for p,t in zip(P,T): e=e-t*(e@t); e/=np.linalg.norm(e); f=np.cross(t,e); G.append([p+r*(math.cos(q)*e+math.sin(q)*f) for q in np.linspace(0,2*pi,n+1)])
    S=[Stueck(G,st,'aussen',zu=True,**k)]
    if kappe: S+=[scheibe(P[j],d,r,st,n,**k) for j,d in((0,-T[0]),(-1,T[-1]))]
    return S
def kurve(P,n=10):
    P=c(P,float); Q=np.r_[[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]]; O=[]
    for t in np.linspace(0,len(P)-1-1e-9,n): i=int(t); u=t-i; a,b,d,e=Q[i:i+4]; O.append(.5*(2*b+(d-a)*u+(2*a-5*b+4*d-e)*u*u+(3*b-a-3*d+e)*u**3))
    return c(O)
def kugel(o,r,st,n=8,m=5,**k): r=c(r if np.ndim(r) else (r,)*3,float); return [Stueck([[c(o,float)+r*c((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e))) for a in np.linspace(0,2*pi,n+1)] for e in np.linspace(-pi/2+.02,pi/2-.02,m)],st,tuple(o),zu=True,**k)]
# ================================================================ Bauteile
KL=dict(bild='klein')     # Kleinteile teilen sich ihr Bild
def schraube(o,ax,r=.16,h=.14,st='stahl',**k): a=e_(ax); o=c(o,float); return [dreh(o,a,[(0,r),(h,r*.92)],st,6,glatt=False,bild='schr',**k),scheibe(o+a*h,a,r*.92,st,6,bild='schr',**k)]
def luke(r=1.7,st='lack',team=False,griff=True,**k):
    """sechseckige Einstiegsluke auf z=0: Kragen, dicker Deckel, zwei Scharniere hinten, Buegelgriff"""
    S=prisma(sechseck(r*1.16),'xy',0,.28,'stahl',.08,unten='',**k)+prisma(sechseck(r),'xy',.28,.62,'team' if team else st,.12,unten='',bolzen=1,teilung=.8,**k)
    for v in(1,-1): S+=block(-r*1.18,-r*.45,v*r*.42-.17,v*r*.42+.17,.30,.86,'stahl',.05,**k)
    S+=pfosten((-r*1.05,-r*.66,.62),(-r*1.05,r*.66,.62),.13,'blank',6,**k)
    if griff: S+=leitung([(r*.35,-.45,.60),(r*.35,-.45,.92),(r*.35,.45,.92),(r*.35,.45,.60)],.07,'stahl',5,**k)
    return S
def scheinwerfer(r=.55,gitter=True,**k):
    """Scheinwerfer nach +x: sechseckiges Gehaeuse, Linse, Schutzbuegel; Fuss unten bei z=-r"""
    S=[dreh((-r*1.3,0,0),(1,0,0),[(0,r*.55),(r*.35,r*1.05),(r*1.35,r*1.18),(r*1.45,r*1.10)],'oliv',6,glatt=False,bild='sw',**k),scheibe((-r*1.3,0,0),(-1,0,0),r*.55,'oliv',6,bild='sw',**k),scheibe((r*.06,0,0),(1,0,0),r*1.02,'linse',12,bild='swl',dichte=1.6,**k)]+quader(-r*.7,-r*.1,-r*.22,r*.22,-r*1.5,-r*.8,'stahl',**k)
    if gitter:
        for y in(-r*.42,r*.42): S+=leitung([(0,y,-r*1.05),(r*.42,y,-r*.9),(r*.42,y,r*.9),(0,y,r*1.05)],.05,'stahl',4,**k)
    return S
def winkelspiegel(b=1.0,**k):
    """Winkelspiegel mit Blick nach +x, steht auf z=0"""
    return prisma([(-.35,0),(.30,0),(.30,.18),(.24,.62),(.05,.72),(-.35,.60)],'xz',-b/2,b/2,'oliv',0,seiten={0:None,2:'glas'},hoch='x',**k)
def spaten(l=4.2,**k):
    """Klappspaten entlang x auf z=0, mit zwei Haltern"""
    S=pfosten((-l*.5,0,.22),(l*.22,0,.22),.10,'holz',6,**k)+pfosten((-l*.5,-.32,.22),(-l*.5,.32,.22),.09,'stahl',5,kappe=True,**k)+prisma([(l*.20,-.18),(l*.28,-.52),(l*.44,-.52),(l*.52,0),(l*.44,.52),(l*.28,.52),(l*.20,.18)],'xy',.14,.26,'stahl',0,**k)
    for x in(-l*.32,l*.10): S+=quader(x-.12,x+.12,-.26,.26,0,.38,'oliv',**k)
    return S
def spitzhacke(l=4.,**k): return pfosten((-l/2,0,.22),(l/2,0,.22),.10,'holz',6,**k)+leitung(kurve([(l*.36,-1.15,.18),(l*.44,0,.24),(l*.36,1.15,.18)],6),.12,'stahl',5,True,**k)+[s for x in(-l*.3,l*.12) for s in quader(x-.12,x+.12,-.24,.24,0,.38,'oliv',**k)]
def brechstange(l=4.4,**k): return leitung([(-l/2,0,.2),(l*.42,0,.2),(l*.5,.10,.34)],.085,'stahl',5,True,**k)+[s for x in(-l*.28,l*.2) for s in quader(x-.10,x+.10,-.2,.2,0,.34,'oliv',**k)]
def kanister(st='oliv',**k):
    """Kraftstoffkanister, steht auf z=0, 1.5 lang (x), .75 breit, 2.1 hoch"""
    S=prisma([(-.78,0),(.78,0),(.78,1.55),(.48,1.88),(-.78,1.88)],'xz',-.36,.36,st,.10,unten=st,bild='kan',staub=.6,**k); 
    for v in(1,-1): S+=[viereck((-.52,v*.38,.35),(.50,v*.38,1.45),(.50,v*.38,1.62),(-.52,v*.38,.52),'kante',(0,v,0),bild='kanx',**k),viereck((-.52,v*.385,1.45),(.50,v*.385,.35),(.50,v*.385,.52),(-.52,v*.385,1.62),'kante',(0,v,0),bild='kanx',**k)]
    return S+leitung([(-.60,0,1.86),(-.60,0,2.12),(.20,0,2.12),(.20,0,1.86)],.07,'stahl',4,**k)+pfosten((.60,0,1.70),(.82,0,1.98),.16,'stahl',6,kappe=True,**k)
def kanisterhalter(n=2,**k):
    """n Kanister nebeneinander (y) im Rahmen; Mitte bei y=0, Rueckwand bei x=-.95"""
    S=[]; b=.92*n
    for i in range(n): S+=setze(kanister(**k),(0,(i-(n-1)/2)*.92,.12))
    S+=block(-.98,.98,-b/2-.06,b/2+.06,0,.14,'stahl',0,unten='stahl',**k)
    for z in(.75,): S+=quader(.80,.90,-b/2-.08,b/2+.08,z,z+.20,'stahl',**k)+quader(-.95,.90,b/2,b/2+.09,z,z+.2,'stahl',**k)+quader(-.95,.90,-b/2-.09,-b/2,z,z+.2,'stahl',**k)
    return S
def kiste(l=3.,b=1.8,h=1.5,st='lack',griffe=True,deckel=None,**k):
    """Staukasten auf z=0, Vorderseite +y: ueberstehender Deckel, zwei Verschluesse, Griff"""
    d=h*.72; S=block(-l/2,l/2,-b/2,b/2,0,d+.02,st,.07,oben='',platten=0,**k)+block(-l/2-.08,l/2+.08,-b/2-.08,b/2+.08,d,h,deckel or st,.10,unten='dunkel',platten=0,**k)
    for x in(-l*.28,l*.28): S+=quader(x-.13,x+.13,b/2,b/2+.16,d-.34,d+.20,'stahl',bild='kl',**k)
    if griffe: S+=leitung([(-.36,b/2,d*.45),(-.36,b/2+.2,d*.45),(.36,b/2+.2,d*.45),(.36,b/2,d*.45)],.06,'stahl',4,**k)
    return S
def auspuff(h=3.4,r=.42,schild=True,**k):
    """stehendes Auspuffrohr mit gelochtem Hitzeschutz, schraege Muendung nach hinten; z=0 = Fuss"""
    S=[dreh((0,0,0),(0,0,1),[(0,r*1.2),(.15,r*1.2),(.2,r),(h*.86,r)],'russ',10,**k)]+leitung([(0,0,h*.84),(-.10*h,0,h*.96),(-.24*h,0,h*1.02)],r,'russ',10,**k); S.append(scheibe((-.235*h,0,h*1.018),(-.92,0,.4),r*.86,'schwarz',10,bild='schw',**k))
    if schild: S+=[dreh((0,0,h*.18),(0,0,1),[(0,r*1.15),(.02,r*1.5),(h*.50,r*1.5),(h*.52,r*1.15)],'gitter',10,**k)]
    return S
def antenne(h=9.,neig=8,**k):
    """Stabantenne mit Federfuss"""
    q=math.radians(neig); return [dreh((0,0,0),(0,0,1),[(0,.30),(.22,.30),(.28,.16),(.40,.22),(.52,.15),(.64,.21),(.76,.14),(.90,.12)],'stahl',8,**k)]+pfosten((0,0,.85),(-math.sin(q)*h*.5,0,math.cos(q)*h*.5+.4),.065,'dunkelgruen',4,**k)+pfosten((-math.sin(q)*h*.5,0,math.cos(q)*h*.5+.4),(-math.sin(q)*h*1.12,0,math.cos(q)*h),.045,'dunkelgruen',4,.02,**k)
def schmutzfaenger(b=2.2,h=2.,**k):
    """Gummilappen quer (Normale x), Oberkante z=0, mit Klemmleiste"""
    return [t for v in(1,-1) for t in [Stueck([[(v*.04-.25*q*q,y,-h*q) for q in(0,.5,1)] for y in(-b/2,b/2)],'gummi',('dir',v,0,0),**k)]]+quader(-.10,.10,-b/2,b/2,-.18,.06,'stahl',**k)
def rohrgelaender(P,h=1.4,r=.09,mitte=True,**k):
    """Gelaender: P = Fusspunkte; Pfosten, Handlauf, Knieleiste"""
    P=c(P,float); o=c((0,0,h)); S=[]
    for p in P: S+=pfosten(p,p+o,r,'hell',5,**k)
    for a,b in zip(P,P[1:]): S+=pfosten(a+o,b+o,r*1.1,'hell',5,**k)+(pfosten(a+o*.5,b+o*.5,r*.8,'hell',4,**k) if mitte else [])
    return S
def griff(a,b,aus,t=.35,r=.075,**k): a,b,n=c(a,float),c(b,float),e_(aus)*t; return leitung([a,a+n,b+n,b],r,'stahl',5,**k)
def leiter(l=4.,b=1.5,n=5,**k):
    """Leiter in der yz-Ebene, z 0..l"""
    S=[t for v in(1,-1) for t in pfosten((0,v*b/2,0),(0,v*b/2,l),.10,'hell',5,**k)]
    for i in range(n): z=l*(i+.5)/n; S+=pfosten((0,-b/2,z),(0,b/2,z),.075,'stahl',5,**k)
    return S
def rundumleuchte(r=.42,buegel=True,**k):
    """orangegelbe Warnleuchte auf Sockel (leuchtet nicht)"""
    S=[dreh((0,0,0),(0,0,1),[(0,r*1.25),(.22,r*1.25),(.26,r*.95)],'stahl',10,**k),dreh((0,0,.26),(0,0,1),[(0,r),(r*1.5,r*.94),(r*1.85,r*.6),(r*1.9,.02)],'orange',10,dichte=1.5,**k)]
    if buegel:
        for q in(45,135): d=c((math.cos(math.radians(q)),math.sin(math.radians(q)),0))*r*1.45; S+=leitung([d,d+(0,0,r*2.),d*.4+(0,0,r*2.75),-d*.4+(0,0,r*2.75),-d+(0,0,r*2.),-d],.05,'stahl',4,**k)
    return S
def nebelwerfer(n=3,**k):
    """Reihe schraeger Nebelbecher nach +x auf Sockel"""
    S=block(-.35,.35,-n*.36,n*.36,0,.36,'oliv',.06,**k)
    for i in range(n): y=(i-(n-1)/2)*.70; a=c((-.12,y,.40)); d=e_((.80,(i-(n-1)/2)*.16,.62)); S+=pfosten(a,a+d*1.0,.27,'oliv',8,**k)+[scheibe(a+d*.96,d,.25,'schwarz',8,bild='schw',**k)]
    return S
def zughaken(**k):
    """Abschleppoese nach +x"""
    return block(-.1,.25,-.55,.55,-.5,.5,'stahl',.06,unten='stahl',**k)+leitung([(.2,-.30,0),(.62,-.34,0),(.92,0,0),(.62,.34,0),(.2,.30,0)],.13,'blank',6,**k)
def seilzug(P,r=.13,**k):
    """Abschleppseil mit Kauschen an den Enden, P = Verlauf"""
    P=kurve(P,3*len(P)); return leitung(P,r,'seil',5,**k)+kugel(P[0],r*2.,'stahl',6,4,**k)+kugel(P[-1],r*2.,'stahl',6,4,**k)
def zylinder(a,b,r,anteil=.62,ohr=.0,st='oliv',kn=(None,None),**k):
    """Hydraulikzylinder von a nach b: Rohr (Knochen kn[0]) mit Verschraubung, Kolbenstange (kn[1]) laeuft tief ins Rohr, Gelenkaugen quer (y)"""
    a,b=c(a,float),c(b,float); l=np.linalg.norm(b-a); d=(b-a)/l; q=c((0,1.,0)); A=walze(a-q*r*.9,a+q*r*.9,r*.95,'stahl',n=8,**k)+[dreh(a,d,[(0,r*.85),(l*.05,r),(l*anteil-.35,r),(l*anteil-.33,r*1.22),(l*anteil-.02,r*1.22),(l*anteil,r*.6)],st,10,**k)]; B=[dreh(a+d*l*anteil*.55,d,[(0,r*.52),(l*(1-anteil*.55),r*.52)],'blank',8,**k)]+walze(b-q*r*.9,b+q*r*.9,r*.95,'stahl',n=8,**k)
    if kn[0]: an(A,kn[0])
    if kn[1]: an(B,kn[1])
    return A+B
def bolzenachse(p,b,r,**k):
    """Gelenkbolzen quer durch, mit Sechskantkoepfen"""
    p=c(p,float); return walze(p-(0,b/2,0),p+(0,b/2,0),r,'stahl',n=10,**k)+[t for v in(1,-1) for t in schraube(p+(0,v*b/2,0),(0,v,0),r*.62,.16,'blank',**k)]
# ---------------------------------------------------------------- Raeder
def rad(m,r,b,v,stollen=11,felge=SAND,name='rad',**k):
    """Gelaendereifen mit echten, versetzten Stollen; Schuessel nach aussen (v), sechseckige Nabe. Gleiche Raeder teilen ihr Bild (name)"""
    m=c(m,float); n=stollen; h=r*.085; ri=r-h; W=[]; R=[]
    for i in range(n): W+=[(i+t)/n*2*pi for t in(0,.09,.50,.59)]; R+=[ri,r,r,ri]
    W.append(2*pi); R.append(ri); W,R=c(W),c(R); S=[]; P=lambda q,rr,y:m+c((rr*math.sin(q),y,rr*math.cos(q)))
    for s in(1,-1):
        o=0 if s>0 else pi/n; f=lambda y,u:[P(q+o,a*u,s*y) for q,a in zip(W,R)]
        S.append(Stueck([f(b*.46,.90),f(b*.40,1.),f(.0,.995)],'stollen',tuple(m),zu=True,glatt=False,bild=(name,'st'),**k)); q=np.linspace(0,2*pi,25); S.append(Stueck([[P(a,ri*u,s*y) for a in q] for y,u in((b*.43,.955),(b*.50,.86),(b*.47,.66))],'gummi',('dir',0,s,0),zu=True,bild=(name,'fl'),**k))
    y=lambda t:m+c((0,v*b*t,0)); a=(0,v,0); S+=[dreh(y(.47),a,[(0,r*.665),(b*.02,r*.64),(-b*.10,r*.60)],'kante',20,ref=('dir',*a),farbe=felge,bild=(name,'kr'),**k),dreh(y(0),a,[(b*.37,r*.61),(b*.24,r*.40),(b*.27,r*.24)],'felge',20,ref=('dir',*a),farbe=felge,bild=(name,'fe'),dichte=1.6,**k)]
    S[-1].UV[...,0]=c([1.,.52,.0])[:,None]; S+=[dreh(y(.26),a,[(0,r*.26),(b*.14,r*.24),(b*.16,r*.13),(b*.24,r*.12),(b*.24,.02)],'stahl',6,glatt=False,bild=(name,'na'),**k),scheibe(y(-.40),(0,-v,0),r*.68,'dunkel',14,bild=(name,'in'),dichte=.4,**k)]
    return S
def raeder(K,X,y,r,b,ab=0,achse=True,**k):
    """Achsen von vorn nach hinten; TIRE01 links vorn, TIRE02 rechts vorn ..."""
    S=[]
    for i,x in enumerate(X):
        for j,v in((1,1),(2,-1)): kn=f'TIRE{2*(i+ab)+j:02}'; K[kn]=('CHASSIS',(x,v*y,r)); S+=rad((x,v*y,r),r,b,v,knochen=kn,**k)
        if achse: S+=pfosten((x,-y+b*.3,r),(x,y-b*.3,r),.34,'stahl',8)+kugel((x,0,r),(.95,.80,.85),'oliv',8,5)+[t for v in(1,-1) for t in block(x-.45,x+.45,v*(y-b*.5-.75),v*(y-b*.5-.15),r-.55,r+.75,'stahl',.08,unten='stahl')]
    return S
# ---------------------------------------------------------------- Kettenlaufwerk
PER=3.4; KETTE='JBVKETTE.tga'
def kettenbild(n=128):
    """vier Glieder, Laufrichtung waagrecht: breite Stege mit Gummipolstern, Verbinder aussen, Fuehrungszahn in der Mitte"""
    r=np.random.default_rng(31); X,Y=np.meshgrid(np.arange(n)*4/n%1,np.abs(np.arange(n)/(n-1)-.5)*2); I=np.ones((n,n,3))*c((112,106,92.)); I[X<.12]=c((24,23,21)); m=(X>.26)&(X<.80)&(Y>.16)&(Y<.80); I[m]=c((58,56,53)); I[(X>.26)&(X<.34)&(Y>.16)&(Y<.80)]=c((92,88,80)); I[(X>.74)&(X<.80)&(Y>.16)&(Y<.80)]=c((34,33,31)); I[(Y>.86)&((X<.20)|(X>.92))]=c((158,150,130)); I[(Y>.80)&(Y<.86)]*=.55; I[(Y<.10)&(X>.30)&(X<.72)]=c((164,156,136)); g=r.random((n//8,n//8)).repeat(8,0).repeat(8,1)[...,None]; I=I*(1-.30*g)+c(STAUB)*.30*g; return np.clip(I*(.84+.30*r.random((n,n,1))),0,255).astype(np.uint8)
def _huelle(R,n=20):
    P=sorted((x+r*math.cos(q),z+r*math.sin(q),x,z,r) for x,z,r in R for q in np.linspace(0,2*pi,n,endpoint=False)); K=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]); O=[]
    for Q in(P,P[::-1]):
        H=[]
        for p in Q:
            while len(H)>1 and K(H[-2],H[-1],p)<=1e-7: H.pop()
            H.append(p)
        O+=H[:-1]
    return O
def kette(K,y,b,R,lauf,rollen=(),dick=.45,nr=1,treib=-1):
    """Gleisketten beidseits. R = Umlenkraeder (x,z,r der Kettenaussenseite), lauf = sichtbare Laufrollen (x,z,r), rollen = Stuetzrollen, treib = Treibrad in R"""
    S=[]
    for v in(1,-1):
        H=_huelle(list(R)+list(lauf)); H.append(H[0]); A,I=[],[]
        for p,q in zip(H,H[1:]):
            n=int(math.hypot(q[0]-p[0],q[1]-p[1])//5)+1; i_=lambda p:(p[2]+(p[0]-p[2])*(1-dick/p[4]),p[3]+(p[1]-p[3])*(1-dick/p[4])); a,d=i_(p),i_(q)
            for t in range(n): t/=n; A.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)); I.append((a[0]+(d[0]-a[0])*t,a[1]+(d[1]-a[1])*t))
        A.append(A[0]); I.append(I[0]); m=(np.mean([r[0] for r in R]),v*y,np.mean([r[1] for r in R])); y0,y1=v*y-b/2,v*y+b/2; L=np.r_[0,np.cumsum([math.hypot(q[0]-p[0],q[1]-p[1]) for p,q in zip(A,A[1:])])]; L=L/L[-1]*round(L[-1]/PER)
        s=Stueck([[(p[0],y0,p[1]),(p[0],y1,p[1])] for p in A],'KETTE',m,knochen=f"TREADS{'L' if v>0 else 'R'}{nr:02}"); s.T=np.stack([np.stack([-L,-L],1),np.tile([.02,.98],(len(A),1))],2); S.append(s)
        for q,yy in((1,y1),(-1,y0)): S.append(Stueck([[(p[0],yy,p[1]) for p in A],[(p[0],yy,p[1]) for p in I]],'kettenrand',('dir',0,q,0),dichte=.8))
        S.append(Stueck([[(p[0],y0,p[1]),(p[0],y1,p[1])] for p in I],'dunkel','innen',dichte=.3)); g=v*(y+b/2-.12)
        for x,z,r in lauf:
            r-=dick+.02
            S+=[dreh((x,g-v*b*.30,z),(0,v,0),[(0,r),(b*.30-.08,r),(b*.30,r*.95)],'gummi',16,dichte=.6,bild='lr1'),scheibe((x,g,z),(0,v,0),r*.95,'rolle',16,dichte=1.4,bild='lr2'),dreh((x,g-v*b*.86,z),(0,v,0),[(0,r),(b*.30,r)],'gummi',10,dichte=.4,bild='lr1i')]
            S+=[dreh((x,g,z),(0,v,0),[(0,r*.34),(.22,r*.30),(.26,r*.18),(.26,.02)],'stahl',6,glatt=False,bild='lr3'),scheibe((x,g-v*b*.86,z),(0,-v,0),r*.95,'rolle',12,bild='lr2',dichte=1.4)]
        for i,(x,z,r) in enumerate(R):
            r-=dick+.02; t=i==(treib%len(R)); S+=[dreh((x,g-v*b*.80,z),(0,v,0),[(0,r*.9),(.1,r*.97),(b*.8-.1,r*.97),(b*.8,r*.92)],'stahl',16,dichte=.6,bild=('ur',i)),scheibe((x,g,z),(0,v,0),r*.93,'zahnkranz' if t else 'rolle',18,dichte=1.4,bild=('us',i)),dreh((x,g,z),(0,v,0),[(0,r*.36),(.26,r*.30),(.30,r*.18),(.30,.02)],'oliv',6,glatt=False,bild='lr4')]
            if t:
                for j in range(12): q=2*pi*j/12; d=c((math.cos(q),0,math.sin(q))); e=c((-math.sin(q),0,math.cos(q))); p=c((x,g+v*.02,z)); S.append(Vieleck([p+d*r*.88-e*.22,p+d*r*.88+e*.22,p+d*(r+.30)+e*.10,p+d*(r+.30)-e*.10],'stahl',(0,v,0),bild='zahn'))
        for x,z,r in rollen: S+=walze((x,v*(y-b*.35),z),(x,v*(y+b*.35),z),r,'gummi','rolle',10)
        K[f"TREADFX{(1 if v>0 else 2)+2*(nr-1):02}"]=('CHASSIS',(min(r[0] for r in R),v*y,.2))
    return S
def kettenglieder(n=4,b=2.6,**k):
    """Ersatzkettenglieder als Zusatzschutz, Reihe entlang x in der xz-Ebene, Aussenseite +y"""
    S=[]
    for i in range(n): x=(i-(n-1)/2)*.98; S+=block(x-.40,x+.40,0,.34,-b/2,b/2,'stahl',.07,unten='stahl',bild='ekg',**k)+quader(x-.26,x+.26,.32,.48,-b*.40,-b*.08,'gummi',bild='ekp',**k)+quader(x-.26,x+.26,.32,.48,b*.08,b*.40,'gummi',bild='ekp',**k)
    return S+pfosten((-n*.49-.1,.17,b*.42),(n*.49+.1,.17,b*.42),.10,'blank',5,**k)+pfosten((-n*.49-.1,.17,-b*.42),(n*.49+.1,.17,-b*.42),.10,'blank',5,**k)
# ---------------------------------------------------------------- Spielerfarbe
def teamfeld(P,aus,h=.07,**k): n=e_(aus)*max(h,.07); return [Vieleck([c(p,float)+n for p in P],'team',aus,**k)]
# ================================================================ Himmelslicht und Bildblatt
def wolke(S,dichte=9.,seed=1):
    r=np.random.default_rng(seed); T=c([[s.P[q] for q in t] for s in S for t in s.dreiecke()]); A=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2; n=np.maximum(1,np.ceil(A*dichte)).astype(int); T=np.repeat(T,n,0); a,b=r.random((2,len(T),1)); k=(a+b)>1; a=np.where(k,1-a,a); b=np.where(k,1-b,b); return T[:,0]+a*(T[:,1]-T[:,0])+b*(T[:,2]-T[:,0])
def himmel(W,p,n,zelle=.40,N=30):
    """Anteil des Himmels, den Punkt p mit Richtung n sieht (Tiefenkarten aus N Richtungen)"""
    W=W.astype(np.float32); n=n.astype(np.float32); p=p.astype(np.float32)+n*.12; g=np.zeros(len(p),np.float32); v=g.copy()
    for i in range(N):
        z=.05+.95*(i+.5)/N; q=i*2.399963; d=c((math.sqrt(1-z*z)*math.cos(q),math.sqrt(1-z*z)*math.sin(q),z),np.float32); e=np.cross(d,(.3,.9,.1)); e=(e/np.linalg.norm(e)).astype(np.float32); f=np.cross(d,e).astype(np.float32); a=np.stack([W@e,W@f],1); mn=a.min(0)-1; m=((a.max(0)-mn)/zelle).astype(int)+3; j=((a-mn)/zelle).astype(int); G=np.full(m[0]*m[1],-1e9,np.float32); np.maximum.at(G,j[:,0]*m[1]+j[:,1],W@d)
        b=np.stack([p@e,p@f],1); j=np.clip(((b-mn)/zelle).astype(int),0,m-1); t=G[j[:,0]*m[1]+j[:,1]]-p@d; u=np.clip(n@d,0,1)+.05; g+=u*np.clip(1-(t-.40)/.6,0,1); v+=u
    return np.clip(g/v*(.62+.38*np.clip(n[:,2]*.5+.75,0,1)),0,1)
def atlas(S,G,seed,schaden=0,brand=0,rand=2,W=None):
    """bemalt die Stuecke und setzt s.T. Kleine und mit bild= gekennzeichnete Stuecke gleicher Art teilen ihr Bild"""
    E={}
    for s in S:
        g=tuple(np.round(c(s.gr)*2)/2) if s.stil=='kante' or s.gr[0]*s.gr[1]<1.2 or 'bild' in s.k else None; h=int(np.round(s.N[...,2].mean())) if s.stil!='kante' else 0; q=(type(s),s.stil,s.P.shape,g,h,s.k.get('bild'),s.k.get('farbe'),s.k.get('bolzen'),s.dichte,np.round(s.UV,1).tobytes()) if g else id(s); E.setdefault(q,[]).append(s)
    U=[v[0] for v in E.values()]; W=wolke(S) if W is None else W; pr=[]      # kaum sichtbare Flaechen (unten, innen, verdeckt) bekommen weniger Bildpunkte
    for s in U: Q=s.P; q=(Q[1:,1:]+Q[:-1,:-1]+Q[1:,:-1]+Q[:-1,1:]).reshape(-1,3)/4 if len(Q)>1 else c([(Q[0,a]+Q[0,b]+Q[0,d])/3 for (_,a),(_,b),(_,d) in s.dreiecke()] or [Q[0,0]]); q=q[::max(1,len(q)//12)]; pr.append((q,np.broadcast_to(s.N.reshape(-1,3).mean(0) if not s.zu else s.N.reshape(-1,3)[0],q.shape)))
    hh=himmel(W,np.concatenate([q[0] for q in pr]),np.concatenate([q[1] for q in pr])); o=0; dd=[]
    for s,(q,_) in zip(U,pr): h=hh[o:o+len(q)]; o+=len(q); u=float(s.N[...,2].mean()); dd.append(s.dichte*(1. if s.zu or 'bild' in s.k else .30 if h.max()<.05 else (.35 if u<-.7 else .65 if u<-.3 else 1.)*(.6 if h.mean()<.12 else 1.)))
    mass=lambda D:[(max(5,int(s.gr[0]*D*q)),max(5,int(s.gr[1]*D*q))) for s,q in zip(U,dd)]
    def pack(D): m=mass(D); P=packen([(max(a),min(a)) for a in m],G,rand); return P and (m,P)
    lo,hi=1.,90.
    for _ in range(18):
        D=(lo+hi)/2
        if pack(D): lo=D
        else: hi=D
    D=lo; m,P=pack(D); bild=np.zeros((G,G,3)); L=[]
    for s,(b,h) in zip(U,m):
        n=s.P.shape[1]; idx=[tuple(q[0]*n+q[1] for q in t) for t in s.dreiecke()]; R,mk=raster(idx,s.UV.reshape(-1,2)*(b,h),b,h,np.c_[s.P.reshape(-1,3),s.N.reshape(-1,3)])
        if mk.any() and not mk.all():
            for _ in range(400):            # Rand auffuellen: Nachbarn wachsen nach aussen
                if mk.all(): break
                q=mk.copy()
                for ax,d in((0,1),(0,-1),(1,1),(1,-1)):
                    k=np.roll(mk,d,ax); X=np.roll(R,d,ax)
                    if d>0: k[(slice(None),)*ax+(0,)]=False
                    else: k[(slice(None),)*ax+(-1,)]=False
                    k&=~q; R[k]=X[k]; q|=k
                mk=q
        L.append(R.astype(np.float32))
    p=np.concatenate([r[...,:3].reshape(-1,3) for r in L]); no=np.concatenate([r[...,3:].reshape(-1,3) for r in L]); ao=np.concatenate([himmel(W,p[i:i+300000],no[i:i+300000]) for i in range(0,len(p),300000)]); o=0
    for i,(X,s,(b,h),(px,py),R) in enumerate(zip(E.values(),U,m,P,L)):
        A=ao[o:o+h*b].reshape(h,b); o+=h*b; A=.35*A+.45 if len(X)>1 else A; q=np.pad(A,1,mode='edge'); A=(q[1:-1,1:-1]*2+q[:-2,1:-1]+q[2:,1:-1]+q[1:-1,:-2]+q[1:-1,2:])/6; I=male(s,h,b,D*dd[i],R[...,:3],R[...,3:],A,np.random.default_rng(seed*1000+i),schaden,brand); I=np.pad(I,((rand,rand),(rand,rand),(0,0)),mode='edge'); quer=h>b
        if quer: I=I.transpose(1,0,2)
        bild[py-rand:py-rand+I.shape[0],px-rand:px-rand+I.shape[1]]=I
        for t in X: T=np.clip(t.UV*(b,h),.5,(b-.5,h-.5)); t.T=((T[...,::-1] if quer else T)+(px,py))/G
    return bild.astype(np.uint8),D
def heller(A): return np.clip(255*(A/255.)**.88*1.12,0,255).astype(np.uint8)
def weiss(B): x=B.astype(float); return np.clip(x*250/max(1,np.percentile(x,99)),0,255).astype(np.uint8)
# ================================================================ Knochen und Bewegung
def quat(ax,g): h=math.radians(g)/2; a=e_(ax); return (*(a*math.sin(h)),math.cos(h))
def nick(g): return quat((0,1,0),-g)           # Nase g Grad hoch
def qmat(q): x,y,z,s=q; return c([[1-2*(y*y+z*z),2*(x*y-z*s),2*(x*z+y*s)],[2*(x*y+z*s),1-2*(x*x+z*z),2*(y*z-x*s)],[2*(x*z-y*s),2*(y*z+x*s),1-2*(x*x+y*y)]])
def baum(K):
    """K[name]=(Eltern, Ort im Raum[, Nase hoch in Grad]) -> Pivotliste, Index, Lage"""
    piv=[('ROOTTRANSFORM',-1,(0,0,0),(0,0,0,1))]; ix={None:0}; lage={None:(np.zeros(3),0.)}
    for k,v in K.items(): e,o,g=v[0],c(v[1],float),float(v[2]) if len(v)>2 else 0.; eo,eg=lage[e]; piv.append((k,ix[e],tuple(float(q) for q in ry(eg).T@(o-eo)),tuple(float(q) for q in nick(g-eg)))); ix[k]=len(piv)-1; lage[k]=(o,g)
    return piv,ix,lage
def pose(S,K,A):
    """A[Knochen]=(Verschiebung, Quaternion) wie im Spiel (Grundlage mal Bewegung); gibt bewegte Kopien"""
    W={None:(np.eye(3),np.zeros(3))}; G={None:W[None]}; P,_,_=baum(K); nm=[None]+list(K)
    for k,(_,e,t,q) in zip(nm[1:],P[1:]): e=nm[e]; R=qmat(q); G[k]=(G[e][0]@R,G[e][1]+G[e][0]@c(t)); d,p=A.get(k,((0,0,0),(0,0,0,1))); M=W[e][0]@R; W[k]=(M@qmat(p),W[e][1]+W[e][0]@c(t)+M@c(d,float))
    O=[]
    for s in S: s=copy.copy(s); k=s.knochen if s.knochen in K else 'CHASSIS'; R=W[k][0]@G[k][0].T; s.P=(s.P-G[k][1])@R.T+W[k][1]; s.N=s.N@R.T; O.append(s)
    return O
# ================================================================ Zusammenbau eines Fahrzeugs
def ohne_glas(S):
    """fuers Wrack: Scheiben und Lampen sind fort, dahinter ist es schwarz"""
    for s in S:
        if s.stil in('glas','linse'): s.stil='schwarz'; s.P=s.P+s.N.reshape(-1,3).mean(0)*.10
    return S
def beule(S,seed,st=1.,ab=2.):
    """verbogene Bleche: stetige Verschiebung im Raum, damit nichts auseinanderklafft"""
    r=np.random.default_rng(seed); w_=[(r.uniform(.12,.5)*e_((math.cos(q),math.sin(q),r.uniform(-.6,.6))),r.uniform(0,6)) for q in r.uniform(0,6.3,7)]
    for s in S: h=np.clip((s.P[...,2:3]-ab)/8,0,1); f=[sum(np.sin(s.P@q+p+i*2.1) for q,p in w_)/3 for i in range(3)]; s.P=s.P+h*np.stack(f,-1)*c((.5,.6,.5))*st
    return S
def fertig(f,name,G=1024,schaden=0,anim=None,bild=0,wrack=None):
    """schaden 0 heil, 1 beschaedigt, 2 Wrack. f() -> (S,K,A,T); wrack(S,K) -> Stuecke des Wracks. T = {Mesh: Stuecke}, die das Spiel ein- und ausblendet"""
    S,K,A,T=f(); seed=sum(map(ord,name)); r=np.random.default_rng(seed)
    if schaden==2: S=wrack(S,K); S=[s for s in S if s.stil!='team' or 1]; K={'CHASSIS':K['CHASSIS']}; T={}; A={}
    if schaden==1: S=[s for s in S if not s.k.get('zier') or hash_(s)>.4]; beule(S,seed,.18,3.)
    if schaden==2:
        for s in S: s.knochen='CHASSIS'; s.stil={'KETTE':'kettenrand','team':'lack'}.get(s.stil,s.stil)
    a=[s for s in S if s.stil not in('team','KETTE')]; te=[s for s in S if s.stil=='team']; ke=[s for s in S if s.stil=='KETTE']; W=wolke(S); X=dict(name=name,a=a,te=te,ke=ke,K=K,A=A,teile=T); d,b=schaden==1,schaden==2
    X['B'],X['D']=atlas(a,G,seed,d,b,W=W); X['TB']=atlas(te,256,seed+1,d,W=W)[0] if te else None
    if T: L=[s for q in T.values() for s in q]; X['LB'],X['LD']=atlas(L,G,seed+2,d,W=np.concatenate([W,wolke(L)]))
    if anim: Q=A[anim][1](bild); X.update({k:pose(X[k],K,Q) for k in('a','te','ke')})
    return X
_z={}
def hash_(s):
    """Zufallszahl je Bauteilgegend, damit ganze Anbauten verschwinden statt halber"""
    return float(r3(s.P.reshape(-1,3).mean(0)[None],3.,33,1)[0])*1.3-.15
def netze(X,teile=(),farbe=(.88,.24,.16)):
    O=[(*netz(X['a']),heller(X['B']),(1,1,1),0)]
    if X['te']: O.append((*netz(X['te']),weiss(X['TB']),farbe,0))
    if X['ke']: O.append((*netz(X['ke']),kettenbild(),(1,1,1),0))
    for t in teile: O.append((*netz(X['teile'][t]),heller(X['LB']),(1,1,1),0))
    return O
def zeige(netze,B=900,H=640,winkel=40,neig=38,zoom=1.,mitte=None,grund=(150,134,100),boden=0.,s=2,rahmen=None):
    """Bild von schraeg oben mit Bodenschatten; rahmen = Punkte, nach denen der Ausschnitt gewaehlt wird"""
    B*=s; H*=s; a,b=math.radians(winkel),math.radians(neig); v=-c([math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)]); r=np.cross(v,(0,0,1.)); r/=np.linalg.norm(r); u=np.cross(r,v); L=e_((.35,-.45,.82)); al=np.concatenate([n[0] for n in netze]) if rahmen is None else rahmen; m=(al.min(0)+al.max(0))/2 if mitte is None else c(mitte,float); q=np.c_[(al-m)@r,(al-m)@u]; o=(q.min(0)+q.max(0))/2 if mitte is None else np.zeros(2); q=q-o; M=zoom*.90*min(B/2/np.abs(q[:,0]).max(),H/2/np.abs(q[:,1]).max()); pr=lambda V:np.c_[B/2+M*((V-m)@r-o[0]),H/2-M*((V-m)@u-o[1]),(V-m)@v]
    I=np.ones((H,B,3))*c(grund,float) if np.ndim(grund)==1 else c(grund,float).copy(); Z=np.full((H,B),1e9); Sch=np.zeros((H,B),bool)
    def mal(q):
        x0,x1=max(0,int(q[:,0].min())),min(B,int(q[:,0].max())+2); y0,y1=max(0,int(q[:,1].min())),min(H,int(q[:,1].max())+2); d=(q[1,0]-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(q[1,1]-q[0,1])
        if x1<=x0 or y1<=y0 or abs(d)<1e-6: return None
        X,Y=np.arange(x0,x1)[None]+.5,np.arange(y0,y1)[:,None]+.5; e=((X-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(Y-q[0,1]))/d; f=((q[1,0]-q[0,0])*(Y-q[0,1])-(X-q[0,0])*(q[1,1]-q[0,1]))/d; return d,(slice(y0,y1),slice(x0,x1)),1-e-f,e,f
    if boden is not None:
        for V,N,T,F,*_ in netze:
            if _ and _[0].shape[2]==4: continue      # durchscheinend: kein Schatten
            q=pr(V-np.outer((V[:,2]-boden)/L[2],L))
            for t in F:
                o_=mal(q[list(t)])
                if o_: Sch[o_[1]]|=(o_[2]>=0)&(o_[3]>=0)&(o_[4]>=0)
        I[Sch]*=.52
    for V,N,T,F,tex,fa,g in netze:
        p=pr(V); l=.42+.74*np.clip(N@L,0,1); h=2*np.clip(N@L,0,1)[:,None]*N-L; sp=np.clip(-(h@v),0,1)**22*.12*255; Gx=tex.shape[0]; fa=c(fa,float)
        for t in F:
            t=list(t); o_=mal(p[t])
            if not o_ or o_[0]>=0: continue
            _,sl,a_,b_,c_=o_; z=a_*p[t[0],2]+b_*p[t[1],2]+c_*p[t[2],2]; k=(a_>=0)&(b_>=0)&(c_>=0)&(z<Z[sl])
            if not k.any(): continue
            uv=a_[...,None]*T[t[0]]+b_[...,None]*T[t[1]]+c_[...,None]*T[t[2]]; xi=np.floor(uv*Gx).astype(int)%Gx; col=tex[xi[...,1],xi[...,0]]
            if tex.shape[2]==4: al_=col[...,3:]/255.; alt=I[sl][k]; I[sl][k]=(alt+(col[...,:3]*al_*fa)[k]) if g else (alt*(1-al_[k])+(col[...,:3]*fa*al_)[k]); continue      # Rotorscheibe oder (g=1) leuchtend
            col=col*fa; li=a_*l[t[0]]+b_*l[t[1]]+c_*l[t[2]]; w_=a_*sp[t[0]]+b_*sp[t[1]]+c_*sp[t[2]]; I[sl][k]=(col*li[...,None]+w_[...,None])[k]; Z[sl][k]=z[k]
    return np.clip(I,0,255).reshape(H//s,s,B//s,s,3).mean((1,3)).astype(np.uint8)
# ================================================================ Aufbauten auf schraegen Flaechen
def punkt(Q,u,v,h=0.):
    """Punkt auf der Flaeche Q=(unten links, unten rechts, oben rechts, oben links), h ueber ihr"""
    Q=c(Q,float); n=np.cross(Q[1]-Q[0],Q[3]-Q[0]); n/=np.linalg.norm(n); return (Q[0]*(1-u)+Q[1]*u)*(1-v)+(Q[3]*(1-u)+Q[2]*u)*v+n*h
def tafel(Q,u0,u1,v0,v1,st,f=.0,h=.10,innen=None,rand=.22,**k):
    """aufgesetzte Platte (innen=None) oder Fenster (innen='glas': erhabener Rahmen, Scheibe zurueckgesetzt) mit abgeschraegten Ecken f (Einheiten)"""
    Q=c(Q,float); b=np.linalg.norm(Q[1]-Q[0]); l=np.linalg.norm(Q[3]-Q[0])
    def r(d,h): x0,x1,y0,y1=u0+d/b,u1-d/b,v0+d/l,v1-d/l; g=max(.001,f-d*.45); return [punkt(Q,x,y,h) for x,y in eckig2(x0,x1,y0,y1,g/b,g/l)] if f else [punkt(Q,x,y,h) for x,y in rechteck(x0,x1,y0,y1)]
    if innen: return ringe([r(0,-.02),r(0,h),r(rand,h),r(rand,.07)],st,None,innen,kanten=(1,),hoch='y',**k)
    return ringe([r(0,-.02),r(0,h-.03),r(.05,h)],st,None,st,kanten=(1,),**k)
def eckig2(x0,x1,y0,y1,f,g): return [(x0+f,y0),(x1-f,y0),(x1,y0+g),(x1,y1-g),(x1-f,y1),(x0+f,y1),(x0,y1-g),(x0,y0+g)]
def winkelstrebe(p,q,b,h,st='stahl',**k):
    """Knotenblech in der xz-Ebene bei y=p[1]: rechtwinkliges Dreieck von p, Schenkel q (dx) und h (dz), Dicke b"""
    return prisma([(p[0],p[2]),(p[0]+q,p[2]),(p[0],p[2]+h)],'xz',p[1]-b/2,p[1]+b/2,st,0,**k)
