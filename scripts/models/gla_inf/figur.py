"""Baukasten fuer Infanterie: Koerper, Kopfbedeckung, Ausruestung und Waffen, gebunden an die Skelette des Spiels.
Koerperteile stehen in der Grundhaltung (Arme seitlich, Blick +x, z oben), Waffen im Raum des Waffenknochens (+x Lauf, +z oben).
Jeder Punkt haengt an einem Knochen (Stueck.kn). Skelette und Animationen liest das Spiel selbst; hier stehen nur ihre Namen."""
import re,math,numpy as np, quelle
from quelle import w,skelett,welt,animation,lokal
import malen; from malen import stoff,karo,schatten
import form; from form import Stueck,kiste,rauschen,vorschau,netz,atlas
c=np.array
FEIN=.60          # Anteil der Ecken je Rundung; Infanterie steht zu Dutzenden im Bild und wird vom Prozessor verbogen
n_=lambda n:max(5,int(round(n*FEIN))) if n>5 else 4 if n==5 else n
# ------------------------------------------------------------------ Farben
STOFF=dict(sand=(198,170,118),lehm=(160,124,78),erde=(112,86,56),oliv=(112,108,66),braun=(92,62,38),leder=(104,68,38),schwarz=(52,50,52),weiss=(206,198,178),grau=(120,118,112),
 giftanzug=(128,146,54),giftdunkel=(70,86,38),gummi=(56,62,50),gelb=(206,166,40),nacht=(92,106,134),nachtdunkel=(60,68,88),nachthell=(132,146,168),rost=(150,84,46),rostdunkel=(108,64,42),rot=(166,44,30),haut=(168,116,76),hautdunkel=(132,86,54),team=(206,206,206),khaki=(168,150,104))
TARN={'tarnsand':('sand','lehm','khaki'),'tarngift':('giftanzug','giftdunkel','oliv'),'tarnnacht':('nacht','nachtdunkel','nachthell'),'tarnrost':('rost','rostdunkel','lehm'),'tarnoliv':('oliv','erde','khaki')}
_alt=form.male
def male(st,H,B,D,pos,nor,maske,rng,schaden=0):
    s=st.stil
    if s in('metall','laufrohr','holz','patronen','gesicht','bartgesicht','linse','gurt','dynamit','karo','fassrot2','tank','tankgelb','warnrot') or s in STOFF or s in TARN: pass
    else: return _alt(st,H,B,D,pos,nor,maske,rng,schaden)
    n1=rauschen(rng,H,B,D*2.0)[...,None]; n2=rauschen(rng,H,B,D*.45,3)[...,None]; n3=rng.random((H,B,1)); y=np.linspace(-1,1,H)[:,None,None]; x=np.linspace(0,1,B)[None,:,None]; E=np.ones((H,B,3))
    if s in STOFF or s in TARN:
        if s in TARN:
            a,b,d=(c(STOFF[q],float) for q in TARN[s]); m1=rauschen(rng,H,B,D*1.1,3)[...,None]; m2=rauschen(rng,H,B,D*.9,3)[...,None]; F=np.where(m1>.55,b,np.where(m2>.56,d,a))*E; F=np.where((m1>.53)&(m1<=.55),F*.72,F)
        else: F=c(STOFF[s],float)
        if s in('haut','hautdunkel'):
            q=malen.welle(rng,H,B,D*.9,D*.9,3)[...,None]; I=F*E*(.80+.40*q); I[...,0]*=1.03
            if st.k.get('rolle')=='arm': h=malen.falten(st,H,B,D,rng)*.35; I*=malen.licht(h,pos,D)[...,None]     # Sehnen
        elif s=='team':
            I=stoff(st,H,B,D,pos,nor,rng,F,dreck=0)
            if st.k.get('muster',1): I*=(karo(st,H,B,D,pos,rng) if st.k.get('muster',1)==1 else np.where((np.arange(B)[None]/D%.5<.09)|(np.arange(B)[None]/D%.5>.42),.45,1.)*np.ones((H,B)))[...,None]
            I=I.mean(2,keepdims=True)*c((1,1,1.))
        else: I=stoff(st,H,B,D,pos,nor,rng,F,glatt=s in('gummi','leder') or bool(st.k.get('glanz')))
        if st.k.get('rolle')=='stiefel':     # Sohle, Schnuerung, Staub
            zz=pos[...,2]-st.k['m'][2]; v=nor[...,0]>.05; u=np.abs(pos[...,1]-st.k['m'][1]); I[zz<.20]=c((44,38,32))*(.8+.4*n2[zz<.20]); I[(zz>=.20)&(zz<.26)]*=.45
            if st.k.get('schnur',1):
                a=v&(u<.27)&(zz>.62); I[a]*=.62; w0=zz*1.5+pos[...,0]*.0-(pos[...,0]-st.k['m'][0])*1.1; q=(w0*3.0+(pos[...,1]-st.k['m'][1])*1.9)%1; q2=(w0*3.0-(pos[...,1]-st.k['m'][1])*1.9)%1; I[a&((q<.17)|(q2<.17))]=c((140,122,92)); I[v&(np.abs(u-.27)<.035)&(zz>.62)]*=.5
            w_=np.clip(.75-zz*.7,0,.55)[...,None]*(.5+n1); I=I*(1-w_)+c((132,110,74))*w_*.9
        if st.k.get('rolle')=='hose': w_=np.clip((st.k['m'][5]-pos[...,2])*.16,0,.42)[...,None]*(.4+n2) if len(st.k['m'])>5 else 0; I=I*(1-w_)+c((132,110,74))*w_*.85
        if st.k.get('rolle') in('tasche','ruck'):
            lo,hi=pos.reshape(-1,3).min(0),pos.reshape(-1,3).max(0); q=(pos-(lo+hi)/2)/np.maximum(hi-lo,1e-6); f=np.maximum(np.abs(np.linspace(-1,1,H))[:,None],np.abs(np.linspace(-1,1,B))[None]); I*=np.where(f>.90,.62,1)[...,None]; seite=(hi-lo)[2]>.05
            if seite and st.k.get('rolle')=='tasche': I*=(1-.55*malen.strich(q[...,2]-.10,.035))[...,None]; I[q[...,2]>.12]*=1.10; w=np.abs(q[...,1] if (hi-lo)[1]>(hi-lo)[0] else q[...,0]); I[(w<.07)&(np.abs(q[...,2]-.02)<.12)]=c((58,46,32)); I[(w<.035)&(np.abs(q[...,2]+.02)<.04)]=c((170,150,100))
            if seite and st.k.get('rolle')=='ruck':
                y_=np.abs(pos[...,1]-(lo[1]+hi[1])/2); I*=(1-.5*malen.strich(q[...,2]-.17,.02))[...,None]
                for g in(.45,): a=np.abs(y_-g)<.10; I[a]*=(.62,.60,.58); I[a&(np.abs(q[...,2]-.02)<.035)]=c((150,140,112))
    elif s=='karo':                      # Karotuch
        g=max(3,int(D*.30)); yy,xx=np.ogrid[:H,:B]; k=(((yy//g)%2)&((xx//g)%2))|((((xx+yy)//max(2,g//2))%4==0)); I=np.where(k[...,None],c((60,52,48)),c((214,204,184)))*(.68+.5*n1)
    elif s in('metall','laufrohr'):
        I=E*c((92,94,96) if s=='metall' else (58,60,62)); I*=(.72+.5*np.exp(-((np.abs(y)-.45)/.18)**2))*(.8+.35*n2); I[:,:2]*=.5; I[:,-2:]*=.5; I[:2]*=1.45; I[-2:]*=1.45; k_=malen.welle(rng,H,B,D*.12,D*1.4)[...,None]; I*=np.where(k_>.80,1.35,1); r=np.clip((n1-.6)*5,0,1)*.4; I=I*(1-r)+c((104,66,40))*r
        for q in st.k.get('ringe',()): i=int(q*B); I[:,max(0,i-1):i+2]*=.35; I[:,i+2:i+4]*=1.5
    elif s=='holz': I=E*c((124,76,40)); I*=(.72+.4*np.sin(pos[...,2:3]*9+n1*14)*.5+.2*n2); I[:,:2]*=.5; I[:,-2:]*=.5
    elif s=='patronen': g=max(4,int(D*.34)); a=(np.arange(B)%g)/g; I=E*c((206,158,62))*(.45+.95*np.sin(a*math.pi))[None,:,None]; I[(np.abs(y)[:,0,0]>.72)]*=c((.36,.30,.26)); I*=.85+.3*n2
    elif s=='gurt': I=E*c(STOFF[st.k.get('farbe','erde')],float)*(.72+.4*n2); t=max(1,H//7); I[:t]*=.45; I[-t:]*=.45; I[:,::max(3,int(D*.16))]*=.86
    elif s=='linse': r=x; I=np.where(r<.80,c(st.k.get('glas',(120,190,170)),float)*(.35+.9*np.clip(.5-y*.5,0,1)),c((34,34,32)))*E
    elif s in('dynamit','warnrot'):
        if s=='dynamit': g=max(5,int(D*.55)); a=(np.arange(H)%g)/g; I=E*c((178,44,30))*(.4+.8*np.sin(a*math.pi))[:,None,None]; 
        else: t=((np.arange(H)[:,None]+np.arange(B)[None])//max(3,int(D*.5)))%2; I=np.where(t[...,None],c((206,160,36)),c((34,30,28)))*1.
        for q in(.25,.75): i=int(q*B); I[:,max(0,i-2):i+3]=c((40,38,36))
        I*=.8+.35*n2
    elif s=='fassrot2': I=E*c((168,42,28))*(.7+.45*n1); I[:,int(.44*B):int(.56*B)]=c((210,170,44)); [I.__setitem__((slice(None),slice(max(0,int(q*B)-2),int(q*B)+2)),I[:,max(0,int(q*B)-2):int(q*B)+2]*.45) for q in(.04,.33,.67,.96)]; r=np.clip((n1-.5)*4,0,1)*.5; I=I*(1-r)+c((96,54,30))*r
    elif s in('tank','tankgelb'):
        I=E*c((96,116,64) if s=='tank' else (206,170,44))*(.70+.45*n1); I*=(.75+.5*np.exp(-((y-.2)/.3)**2)); a=(x[0,:,0]>.36)&(x[0,:,0]<.62); I[:,a]=c((92,214,44))*(.6+.6*n1[:,a]); 
        for q in(.05,.34,.64,.95): i=int(q*B); I[:,max(0,i-1):i+2]*=.35
    elif s in('gesicht','bartgesicht'):   # vorn (+x): Augen, Brauen, Bart
        I=E*c(STOFF[st.k.get('haut','haut')],float)*(.86+.24*n1); p=pos-c(st.k['mitte']); v=nor[...,0]>.15; z=p[...,2]; ay=np.abs(p[...,1])
        a=v&(((ay-.30)/.17)**2+((z-.10)/.09)**2<1); I[v&(((ay-.30)/.24)**2+((z-.12)/.16)**2<1)]*=.62; I[a]=(214,206,190); I[v&(((ay-.29)/.08)**2+((z-.10)/.09)**2<1)]=(26,20,16)
        I[v&(np.abs(ay-.32)<.24)&(np.abs(z-.30-.05*(ay-.3))<.055)]=(34,24,18); I[v&(ay<.11)&(z>-.28)&(z<.12)]*=1.18; I[v&(ay<.26)&(np.abs(z+.47)<.045)]=(96,48,40)
        if s=='bartgesicht': b=((z<-.24)&~(v&(ay<.24)&(np.abs(z+.45)<.08)))|((~v)&(z<-.05)&(nor[...,0]>-.4)); I[b]=c((42,30,22))*(.7+.7*n2[b])
    I*=.80+.22*np.clip(nor[...,2:3]*.8+.55,0,1.25)
    J=schatten(I,pos,nor,D,getattr(st,'frei',False)); I=np.maximum(J,I*.72) if st.k.get('rolle')=='arm' else J      # Ellbogen liegen gestreckt innen, gebeugt aussen
    return np.clip(I,0,255)
form.male=male

# ------------------------------------------------------------------ Skelette
KURZ=dict(BECKEN=None,SPINE=' SPINE$',BRUST=' SPINE1$',HEAD=' HEAD$',LARM=' L UPPE',LUNTER=' L FORE',LHAND=' L HAND',RARM=' R UPPE',RUNTER=' R FORE',RHAND=' R HAND',LBEIN=' L THIG',LWADE=' L CALF',LFUSS=' L FOOT',LZEH=' L TOE',RBEIN=' R THIG',RWADE=' R CALF',RFUSS=' R FOOT',RZEH=' R TOE')
ERSATZ=dict(SPINE='BECKEN',LUNTER='LARM',RUNTER='RARM',LWADE='LBEIN',RWADE='RBEIN',LZEH='LFUSS',RZEH='RFUSS')
class Skelett:
    def __init__(s,name,waffe=None):
        s.name=name; s.P=skelett(name); s.N=[p['name'] for p in s.P]; s.R=welt(s.P); s.i={}
        for k,m in KURZ.items():
            if m: t=[j for j,n in enumerate(s.N) if re.search(m,n)]; s.i[k]=t[0] if t else None
        s.i['BECKEN']=s.P[s.i['LBEIN']]['parent'] if s.i['SPINE'] is None else next(j for j,n in enumerate(s.N) if s.N[s.i['LBEIN']].startswith(n+' ') )
        for k,e in ERSATZ.items():
            if s.i[k] is None: s.i[k]=s.i[e]
        s.i['WAFFE']=s.N.index(waffe) if waffe else next((j for j,n in enumerate(s.N) if n in('BONE-GUN','BONE_GUN','BONE-AK47','BONE-GUN01')),None)
        for j,n in enumerate(s.N): s.i.setdefault(n,j)
        s.o={k:s.R[j][:3,3].copy() for k,j in s.i.items() if j is not None}
        for q in 'LR':
            if s.i[q+'UNTER']==s.i[q+'ARM']: s.o[q+'UNTER']=(s.o[q+'ARM']+s.o[q+'HAND'])/2
            if s.i[q+'WADE']==s.i[q+'BEIN']: s.o[q+'WADE']=s.o[q+'BEIN']*.47+s.o[q+'FUSS']*.53
    def lokal(s,V,N,k): M=np.linalg.inv(s.R)[k]; return np.einsum('nij,nj->ni',M[:,:3,:3],V)+M[:,:3,3],np.einsum('nij,nj->ni',M[:,:3,:3],N)

def an(S,kn,frei=False):
    """bindet Stuecke an Knochen: Name, Liste je Ring oder Feld je Punkt; frei = Punkte liegen schon im Knochenraum"""
    for s in S if isinstance(S,(list,tuple)) else [S]:
        a,b=s.P.shape[:2]
        s.kn=np.full((a,b),kn,object) if isinstance(kn,str) else np.repeat(np.array(kn,object)[:,None],b,1) if not isinstance(kn,np.ndarray) else kn; s.frei=frei
    return S if isinstance(S,(list,tuple)) else [S]
def dreh(o,ax,prof,stil,n=12,**k): return form.dreh(o,ax,prof,stil,n_(n),**k)
def scheibe(o,ax,r,stil,n=12,**k): return form.scheibe(o,ax,r,stil,n_(n),**k)
def rohr(a,b,r,stil,n=8,**k): return form.rohr(a,b,r,stil,n_(n),**k)
def oval(m,rx,ry,n,p=2,ax='z'):
    n=n_(n) if n!=14 else 9; a=np.linspace(0,2*math.pi,n+1)+math.pi; f=lambda t:np.sign(t)*np.abs(t)**(2/p); u,v=rx*f(np.cos(a)),ry*f(np.sin(a)); m=np.array(m,float)
    return m+np.stack({'z':(u,v,0*u),'x':(0*u,v,u),'y':(u,0*u,v)}[ax],1)
def turm(sek,stil,n=12,ax='z',**k):
    """sek: (Mitte xyz, Radius a, Radius b[, Eckigkeit]) entlang einer Achse"""
    w,kipp=k.pop('welle',None),k.pop('kipp',0); G=np.array([oval(q[0],q[1],q[2],n,q[3] if len(q)>3 else 2,ax) for q in sek])
    if w: M=np.array([q[0] for q in sek],float)[:,None]; a=np.linspace(0,2*math.pi,G.shape[1]); G=M+(G-M)*(1+np.outer(np.linspace(w[0],w[1],len(sek)),np.cos(w[2]*a+w[3] if len(w)>3 else w[2]*a)))[...,None]
    if kipp: a=np.linspace(0,2*math.pi,G.shape[1]); G[...,2]+=kipp*np.cos(a)
    return Stueck(G,stil,k.pop('ref','aussen'),zu=True,**k)
def polster(m,g,stil,n=8,**k):
    """weicher Quader: Rucksack, Tasche"""
    m=np.array(m,float); a,b,h=g[0]/2,g[1]/2,g[2]/2; return turm([(m+(0,0,z*h),a*q,b*q,3.6) for z,q in((-1,.05),(-1,.78),(-.80,1.),(.0,1.05),(.72,1.),(1,.80),(1.03,.05))],stil,n,**k)

# ------------------------------------------------------------------ Koerper
class Figur:
    def __init__(s,skl,waffe=None,breit=1.0): s.K=Skelett(skl,waffe); s.S=[]; s.o=s.K.o; s.b=breit
    def dazu(s,S,kn,frei=False): s.S+=an(S,kn,frei); return s
    PROF=((-.35,1.08,1.24),(.05,1.03,1.18),(.50,1.05,1.24),(.90,1.13,1.38),(1.6,1.07,1.36))
    def rumpf(s,stil,hose,kragen=None,dick=1.0,schoss=True):
        o=s.o; zb=o['BECKEN'][2]; zs=o['LARM'][2]; x0=o['BRUST'][0]; b=s.b*dick; h=zs-zb; J=dict(rolle='jacke',zb=zb,zs=zs,m=(x0+.05,0,0))
        q=[(.05,.98,1.12,0),(.46,1.02,1.20,0),(.84,1.13,1.38,.02),(.46*h,1.06,1.34,.02),(.64*h,1.12,1.50,.05),(.82*h,1.15,1.60,.05),(h+.12,1.0,1.60,0),(h+.42,.80,1.26,-.04),(h+.70,.54,.74,-.05),(h+.84,.46,.56,-.04)]
        s.dazu(turm([((x0+.05+x*b,0,zb+z),rx*b,ry*b,2.4) for z,rx,ry,x in q],stil,20,dichte=1.15,**J),['BECKEN','BECKEN','SPINE','SPINE']+['BRUST']*6)
        if schoss: s.dazu(turm([((x0+.03,0,zb+z),rx*b,ry*b,2.4) for z,rx,ry in((.16,1.08,1.24),(-.25,1.17,1.36),(-.62,1.20,1.41),(-.66,1.05,1.25))],stil,16,welle=(0,.035,4),saum=0),'BECKEN')
        s.dazu(turm([((x0,0,zb+z),rx*b,ry*b,2.4) for z,rx,ry in((.35,.96,1.12),(-.1,1.06,1.26),(-.65,1.0,1.26),(-1.05,.6,.9))],hose,14,saum=0),'BECKEN')
        s.dazu(turm([((x0+.05,0,zb+z),rx*b,ry*b,2.4) for z,rx,ry in((.09,1.0,1.2),(.10,1.14,1.32),(.46,1.13,1.31),(.47,1.0,1.2))],'leder',16,saum=0,knitter=.3),'BECKEN'); s.dazu(kiste((x0+1.19*b,0,zb+.28),(.10,.52,.42),'metall'),'BECKEN')
        s.dazu(turm([((x0-.02,0,zb+h+z),rx,ry,2.2) for z,rx,ry in((.50,.66,.92),(.78,.68,.80),(1.02,.72,.80),(1.03,.55,.6))],kragen or stil,14,saum=0),'BRUST')          # Kragen
        return s
    def beine(s,hose,stiefel='leder',knie=None,weit=1.0,schaft=2.1):
        for q in 'LR':
            h,k,f,t=(s.o[q+n] for n in('BEIN','WADE','FUSS','ZEH')); b=s.b*weit; m=1 if q=='L' else -1; wade=s.K.i[q+'WADE']!=s.K.i[q+'BEIN']; z0=f[2]-.72; y=f[1]+m*.06
            L=lambda a,e,u:a*(1-u)+e*u
            A=[(h+(0,m*.10,.28),.92),(L(h,k,.18)+(.05,m*.14,0),.95),(L(h,k,.45)+(.08,m*.15,0),.86),(L(h,k,.72)+(.06,m*.15,0),.77),(k+(.02,m*.15,.42),.72),(k+(.05,m*.15,.12),.77),(k+(.02,m*.15,-.22),.70)]
            U=[(L(k,f,.24)+(-.10,m*.14,0),.74),(L(k,f,.42)+(-.12,m*.13,0),.73)]; hoch=schaft>2.4 or not wade; E=[(f+(-.02,m*.09,schaft+.18-.72),.76),(f+(-.02,m*.09,schaft-.10-.72),.77),(f+(0,m*.08,schaft-.30-.72),.58)] if wade else [(f+(0,m*.08,1.25),.76),(f+(0,m*.08,.88),.76),(f+(0,m*.08,.66),.56)]
            U=[p for p in U if p[0][2]>E[0][0][2]+.25] if wade else []; P=A+U+E; kn=[q+'BEIN']*6+[q+'WADE']*(1+len(U)+3) if wade else [q+'BEIN']*7+[q+'FUSS']*3
            s.dazu(turm([(p,r*b,r*b*.96,2.1) for p,r in P],hose,15,saum=0,rolle='hose',m=(float(L(h,k,.5)[0]),float(k[1]+m*.15),float(L(h,k,.52)[2]),m,float(k[2]+.05),float(k[2]+.5)),dichte=1.1),kn)
            sch=schaft-.12 if wade else 1.55; M=(f[0],y,z0); kw=dict(rolle='stiefel',m=M,saum=0,glanz=1,knitter=.6,schnur=stiefel!='gummi'); sk=q+('WADE' if wade else 'FUSS')
            s.dazu(turm([((f[0]+x,y,z0+z),r*1.06,r,2.1) for z,r,x in((.50,.58,-.06),(1.0,.55,-.04),(L(1.0,sch,.6),.60,-.04),(sch-.08,.63,-.03),(sch,.60,-.03),(sch+.01,.48,-.03))],stiefel,14,**kw),[q+'FUSS',q+'FUSS',sk,sk,sk,sk])
            G=[form.ring(f[0]+x,y+m*.07*max(0,x),z0+.22,w_,top-.22,.22 if w_>.02 else .012,2.7,n_(16)) for x,w_,top in((-.86,.012,.234),(-.84,.34,.62),(-.66,.47,.96),(-.1,.50,1.14),(.42,.51,1.02),(.95,.57,.80),(1.55,.61,.66),(2.05,.52,.54),(2.28,.32,.42),(2.33,.012,.234))]
            s.dazu([Stueck(G,stiefel,'aussen',zu=True,**kw)],[q+'FUSS']*6+[q+'ZEH']*4)
            if knie: s.dazu(turm([((k[0]+.60,k[1]+m*.15,k[2]+z),rx,ry,3) for z,rx,ry in((-.60,.08,.25),(-.42,.30,.46),(-.05,.40,.52),(.34,.32,.48),(.58,.08,.26))],knie,11,saum=0,dichte=1.2),q+'BEIN')
        return s
    def arme(s,aermel,unter=None,hand='haut',schulter=None,kurz=False,dick=1.0):
        for q in 'LR':
            a,e,h=(s.o[q+n] for n in('ARM','UNTER','HAND')); d=(h-a)/np.linalg.norm(h-a); b=s.b*dick; eb=q+'UNTER'; ell=s.K.i[eb]!=s.K.i[q+'ARM']; m=1 if q=='L' else -1; M=dict(m=(float(e[0]),0,0),saum=0); l1=np.linalg.norm(e-a); l2=np.linalg.norm(h-e)
            haut=bool(unter) and unter.startswith('haut'); stoff_=[(-.50,.05),(-.36,.50),(-.05,.72),(.35,.77),(.42*l1,.70),(.66*l1,.64)]+([(l1-.95,.66)] if haut else [(l1-.55,.68),(l1-.18,.64),(l1+.08,.56),(l1+.32,.42),(l1+.46,.22),(l1+.49,.03)])
            s.dazu(turm([(a+d*t,r*b,r*b) for t,r in stoff_],aermel,14,ax='y',rolle='arm',**M),q+'ARM')
            if haut: s.dazu(turm([(a+d*t,r*b,r*b) for t,r in((l1-1.02,.60),(l1-1.0,.74),(l1-.78,.78),(l1-.56,.75),(l1-.54,.56))],aermel,14,ax='y',knitter=1.4,**M),q+'ARM'); s.dazu(turm([(a+d*t,r*b,r*b) for t,r in((l1-.9,.54),(l1-.35,.53),(l1+.02,.50),(l1+.26,.40),(l1+.40,.20),(l1+.43,.03))],unter,12,ax='y',rolle='arm',**M),q+'ARM')
            if ell: s.dazu(turm([(e+d*t,r*b,r*b*.97) for t,r in((-.46,.08),(-.36,.32),(-.12,.49),(.18,.53),(.40*l2,.54),(.62*l2,.48),(.82*l2,.41 if haut else .49),(l2-.16,.38 if haut else .48),(l2-.02,.38))],unter or aermel,14,ax='y',rolle='arm',**M),(eb,)*8+(q+'HAND',))
            else:          # ohne Ellbogenknochen (UIRGRD) wie bei EA: Schlauch vom Ellbogen am Oberarm bis zur Hand; der Ring liegt schraeg, weil der Arm immer nach vorn knickt
                S=turm([(e+d*t,r*b,r*b*.97) for t,r in((-.46,.08),(-.36,.34),(-.10,.52),(.16,.55),(l2-.86,.51 if haut else .54),(l2-.50,.43 if haut else .51),(l2-.16,.38 if haut else .48),(l2-.02,.38))],unter or aermel,14,ax='y',rolle='arm',**M)
                S.P[:4]-=.7*(S.P[:4,:,0]-e[0])[...,None]*d; s.dazu(S,(q+'ARM',)*4+(q+'HAND',)*4)
            s.dazu(turm([(h+d*t+(x,0,z),rx,rz,2.6) for t,x,z,rx,rz in((-.20,0,0,.31,.29),(.05,.04,0,.38,.31),(.45,.08,-.03,.47,.27),(.86,.09,-.08,.45,.22),(.92,.09,-.10,.30,.12))],hand,12,ax='y',saum=0),q+'HAND')
            for i,x in enumerate((-.28,-.04,.20,.43)):          # vier Finger, leicht gekruemmt
                w_=(.34,.38,.38,.32)[i]; s.dazu(turm([(h+d*(.80+t*w_*2)+(x,0,z),rr,rr*1.05) for t,z,rr in((0,-.08,.12),(.42,-.17,.13),(.66,-.38,.12),(.66,-.62,.10),(.62,-.70,.02))],hand,5,ax='y',saum=0,dichte=.8),q+'HAND')
            s.dazu(turm([(h+d*t+(x,0,z),r,r) for t,x,z,r in((.10,.30,-.04,.16),(.42,.58,-.12,.15),(.72,.66,-.28,.13),(.90,.64,-.38,.03))],hand,6,ax='y',saum=0),q+'HAND')
            if not haut and hand!='haut': s.dazu(turm([(h+d*t,r,r) for t,r in((-.52,.42),(-.50,.54),(-.12,.48),(-.10,.34))],hand,12,ax='y',saum=0),eb if ell else q+'HAND')          # Handschuhstulpe
            if schulter: s.dazu(turm([(a+d*t+(0,0,.10),rx*b,rz*b,2.6) for t,rx,rz in((-.55,.3,.2),(-.35,.82,.72),(.1,.92,.82),(.45,.88,.78),(.82,.76,.66),(.85,.6,.5))],schulter,14,ax='y',dichte=1.2),q+'ARM')
        return s
    # ---------------------------------------------------------------- Kopf
    def kopf(s,art,haut='haut',bart=False,tuch='team',z=0):
        k_=0; H=s.o['HEAD']; m=H+(.22,0,.98+z); r=.80; o=lambda *q:turm([((m[0]+x,m[1],m[2]+zz),rx,ry,p) for zz,x,rx,ry,p in q],stil_,12,**kw_)
        kw_={}; stil_=haut; s.dazu(o((-1.35,-.18,.42,.42,2),(-.55,-.12,.44,.42,2)),['BRUST','HEAD'])
        stil_='bartgesicht' if bart else 'gesicht'; kw_=dict(mitte=tuple(m),haut=haut,dichte=1.6); s.dazu(o((-.92,.14,.14,.18,2),(-.80,.12,.42,.38,2),(-.48,.04,.64,.54,2.2),(-.12,0,.74,.64,2.2),(.12,-.01,.76,.67,2.2),(.34,0,.82,.68,2.2),(.72,-.05,.68,.59,2),(.98,-.06,.2,.2,2)),'HEAD'); s.dazu(turm([(m+(x,0,zz),a_,b_,2) for zz,x,a_,b_ in((-.22,.76,.03,.05),(-.18,.80,.15,.15),(.02,.80,.11,.10),(.24,.74,.05,.06))],haut,6,saum=0),'HEAD'); kw_=dict(saum=0)
        D=lambda S,kn='HEAD': s.dazu(S,kn)
        def tuchhals(st=tuch): nonlocal stil_,kw_; stil_=st; kw_=dict(fall=0,rolle='saumtuch',knitter=1.6,welle=(.07,.03,5)); D(o((-1.86,.18,1.02,1.16,2.2),(-1.55,.02,1.12,1.28,2.2),(-1.22,-.02,1.06,1.12,2),(-1.0,0,.84,.88,2),(-.84,.02,.92,.88,2),(-.62,0,.78,.76,2),(-.60,0,.5,.5,2)),['BRUST','BRUST','BRUST','BRUST','BRUST','HEAD','HEAD']); kw_=dict(saum=0)
        if art in('kufiya','kufiyamaske'):       # Tuch ueber dem Kopf, faellt auf die Schultern
            tuchhals(); stil_=tuch; g=[]
            for zz,x,rx,ry in((-1.75,-.62,1.16,1.42),(-1.2,-.52,1.06,1.22),(-.6,-.38,.94,1.02),(.05,-.20,.93,.91),(.55,-.06,.92,.84),(.95,-.08,.62,.58),(1.10,-.1,.12,.12)):
                a=np.linspace(math.radians(46),math.radians(314),15); f_=.085*np.clip(.6-zz,0,1.6)/1.6; g.append([(m[0]+x+rx*(1+f_*math.cos(i*2.1))*math.cos(t),ry*(1+f_*math.cos(i*2.1))*math.sin(t),m[2]+zz-.10*math.cos(i*1.7)*(zz<-1)) for i,t in enumerate(a)])
            D([Stueck(g,stil_,tuple(m),zu=False,fall=1,knitter=1.5,rolle='saumtuch',dichte=1.2)],['BRUST','BRUST','HEAD','HEAD','HEAD','HEAD','HEAD'])
            stil_=tuch; D(o((.46,0,.90,.80,2.1),(.72,0,.88,.78,2),(1.0,-.06,.62,.56,2),(1.14,-.08,.10,.10,2))); stil_='schwarz'; [D(o((q-.09,0,.88,.80,2),(q,0,.99,.90,2),(q+.09,0,.88,.80,2))) for q in(.46,.64)]
            if art=='kufiyamaske': stil_=tuch; D(o((-.92,.12,.40,.40,2),(-.78,.10,.62,.58,2),(-.20,.05,.80,.72,2.2),(-.04,.05,.82,.72,2.2),(-.02,.03,.6,.5,2)))
        elif art in('turban','turbanmaske'):
            for zz,rx,x,sg in((.22,.97,-.02,1),(.46,1.07,-.05,-1),(.70,1.04,-.08,1),(.92,.86,-.10,-1)):
                stil_=tuch; D(turm([((m[0]+x,0,m[2]+zz+q),rx*f,rx*f*.93,2) for q,f in((-.22,.82),(-.12,.97),(.04,1.0),(.16,.95),(.24,.80))],tuch,16,kipp=.12*sg,knitter=1.3,muster=2,saum=0))
            D(turm([((m[0]-.1,0,m[2]+zz),r_,r_,2) for zz,r_ in((1.02,.72),(1.20,.52),(1.30,.08))],tuch,12,knitter=1.4,muster=2,saum=0)); D([Stueck([[(m[0]-.98-.12*k_+.05*math.cos(y_*9),.32+y_,m[2]+.25-.62*k_) for y_ in(-.26,0,.26)] for k_ in range(5)],tuch,('dir',v_,0,0),fall=1) for v_ in(-1,1)])
            if art=='turbanmaske': stil_=tuch; D(o((-.92,.12,.40,.40,2),(-.78,.10,.62,.58,2),(-.22,.05,.80,.72,2.2),(-.08,.05,.82,.72,2.2),(-.06,.03,.6,.5,2)))
        elif art=='sturmhaube':
            stil_=tuch; D(o((-.95,.05,.44,.46,2),(-.75,.06,.62,.58,2),(-.25,.03,.80,.70,2.2),(-.06,.03,.82,.71,2.2),(-.05,.0,.5,.5,2))); D(o((.24,-.01,.70,.6,2.2),(.26,-.01,.88,.76,2.2),(.62,-.04,.80,.70,2),(.96,-.06,.44,.42,2),(1.07,-.06,.06,.06,2)))
        elif art=='gasmaske':                    # Gummihaube, zwei Glaeser, Filter
            stil_=tuch; D(o((-1.30,-.10,.86,1.02,2),(-.92,.0,.66,.66,2),(-.30,0,.84,.74,2.2),(.30,-.02,.94,.82,2.1),(.76,-.06,.76,.68,2),(1.06,-.08,.12,.12,2)),['BRUST','HEAD','HEAD','HEAD','HEAD','HEAD'])
            D(turm([((m[0]+x,0,m[2]-.12+z_),rz,ry,2.6) for x,z_,rz,ry in((.55,.05,.66,.62),(.86,0,.52,.54),(1.02,-.1,.30,.36))],'gummi',10,ax='x',glanz=1))
            for y in(-.34,.34): D(rohr((m[0]+.80,y,m[2]+.16),(m[0]+1.06,y*1.18,m[2]+.16),.27,'gummi',10,enden=False)); D(scheibe((m[0]+1.07,y*1.18,m[2]+.16),(1,y*.35,.05),.27,'linse',10,glas=(150,220,90)))
            D(rohr((m[0]+.80,-.18,m[2]-.42),(m[0]+1.52,-.40,m[2]-.72),.31,'metall',10,ringe=(.3,.6)))
        elif art in('helm','helmbrille'):
            st=s.k.get('helm','oliv'); D(turm([((m[0]-.06+x,0,m[2]+zz),rx,ry,2) for zz,x,rx,ry in((.16,0,.84,.78),(.10,0,1.08,1.0),(.20,0,1.04,.96),(.62,-.02,.92,.86),(.98,-.04,.60,.58),(1.16,-.05,.1,.1))],st,14)); tuchhals()
            if art=='helmbrille': D(turm([((m[0]-.03,0,m[2]+zz),1.05,.96) for zz in(.34,.62)],'schwarz',14)); [D(rohr((m[0]+.92,y,m[2]+.48),(m[0]+1.12,y,m[2]+.48),.27,'gummi',10,enden=False)+[scheibe((m[0]+1.13,y,m[2]+.48),(1,0,.1),.27,'linse',10,glas=(220,150,60))]) for y in(-.32,.32)]
        elif art=='barett':
            D(turm([((m[0]-.04,0,m[2]+zz),rx,ry) for zz,rx,ry in((.38,.86,.76),(.58,.88,.78))],'leder',14)); D(turm([((m[0]-.10+x,y,m[2]+zz),rx,ry) for zz,x,y,rx,ry in((.56,0,0,.86,.78),(.70,0,-.16,1.06,1.02),(.92,-.04,-.24,.98,.98),(1.10,-.08,-.2,.5,.5),(1.14,-.08,-.2,.05,.05))],tuch,14)); D(kiste((m[0]+.86,.12,m[2]+.72),(.1,.26,.30),'patronen')); tuchhals()
        elif art=='kapuze':                      # Kapuze mit Maske und Nachtsichtgeraet
            D(turm([((m[0]-.02,0,m[2]+zz),rx,ry) for zz,rx,ry in((.26,.70,.6),(.27,.90,.78),(.64,.82,.74),(1.02,.40,.36))],s.k.get('haube','nachtdunkel'),12))
            g=[]
            for zz,x,rx,ry in((-1.55,-.30,1.15,1.45),(-.85,-.22,.96,1.02),(-.1,-.10,1.0,.92),(.5,-.05,1.02,.86),(.98,-.12,.72,.62),(1.16,-.2,.12,.12)):
                a=np.linspace(math.radians(38),math.radians(322),9); g.append([(m[0]+x+rx*math.cos(t),ry*math.sin(t),m[2]+zz) for t in a])
            D([Stueck(g,s.k.get('haube','nachtdunkel'),tuple(m),zu=False)],['BRUST','HEAD','HEAD','HEAD','HEAD','HEAD']); stil_=tuch; D(o((-.95,.10,.44,.46,2),(-.76,.10,.66,.60,2),(-.2,.05,.82,.72,2.2),(-.04,.05,.84,.73,2.2),(-.03,0,.5,.5,2))); tuchhals(s.k.get('haube','nachtdunkel'))
            if s.k.get('nvg',1): D(kiste((m[0]+.80,0,m[2]+.52),(.22,.5,.30),'schwarz')); [D(rohr((m[0]+.78,y,m[2]+.18),(m[0]+1.42,y,m[2]+.14),.21,'laufrohr',9,enden=False)+[scheibe((m[0]+1.43,y,m[2]+.14),(1,0,0),.21,'linse',9,glas=(70,240,120))]) for y in s.k.get('rohre',(-.26,.26))]
        elif art=='haar': D(turm([((m[0]-.10+x,0,m[2]+zz),rx,ry) for zz,x,rx,ry in((-.35,-.25,.62,.66),(.30,-.10,.84,.75),(.72,-.06,.76,.68),(1.02,-.08,.36,.36),(1.08,-.08,.05,.05))],'schwarz',12)); tuchhals()
        if s.k.get('sonnenbrille'): [D(kiste((m[0]+.80,y,m[2]+.10),(.14,.44,.28),'schwarz')) for y in(-.29,.29)]; D(kiste((m[0]+.80,0,m[2]+.16),(.12,.3,.08),'schwarz'))
        return s
    # ---------------------------------------------------------------- Ausruestung
    def _huelle(s,z,a,ab=0):
        zb=s.o['BECKEN'][2]; h=s.o['LARM'][2]-zb; t=[-.62,.10,.46,.84,.46*h,.64*h,.82*h,h+.12,h+.42,h+.84]; rx=np.interp(z-zb,t,[1.22,1.15,1.14,1.15,1.08,1.17,1.20,1.02,.80,.48])*s.b+ab; ry=np.interp(z-zb,t,[1.42,1.33,1.32,1.40,1.36,1.52,1.62,1.62,1.26,.6])*s.b+ab
        f=lambda q:np.sign(q)*np.abs(q)**.8; return np.array([s.o['BRUST'][0]+.05+rx*f(math.cos(a)),ry*f(math.sin(a)),z])
    def schaerpe(s,stil='patronen',links=True,breite=.55,n=14,**k):
        """Band schraeg ueber Brust und Ruecken"""
        zb=s.o['BECKEN'][2]; zs=s.o['LARM'][2]; m=1 if links else -1; G=[]
        for i in range(n+1):
            a=2*math.pi*i/n; z=(zb+zs)/2+.25+m*math.sin(a)*(zs-zb)*.50; G.append([s._huelle(z+d*breite/2,a,.13) for d in(-1,1)])
        G=np.array(G); kn=np.where(G[...,2]>(zb*.45+zs*.55),'BRUST','SPINE').astype(object); s.dazu([Stueck(G,stil,(s.o['BRUST'][0],0,(zb+zs)/2),dichte=1.3,saum=0,**k)],kn); return s
    def weste(s,stil,von=.7,bis=3.6,ab=.16,**k):
        zb=s.o['BECKEN'][2]; zs=s.o['LARM'][2]; bis=min(bis,zs-zb+.1); G=[[s._huelle(zb+z,a,ab-(.14 if z in(von-.01,bis+.01) else 0)) for a in np.linspace(0,2*math.pi,13)] for z in(von-.01,von,(von+bis)/2,bis,bis+.01)]
        s.dazu([Stueck(G,stil,'aussen',zu=True,**k)],['SPINE','SPINE','BRUST','BRUST','BRUST']); return s
    def taschen(s,stil='erde',z=1.35,w_=(-48,-16,16,48),g=(.42,.62,.85),kn='SPINE'):
        zb=s.o['BECKEN'][2]
        for a in w_: p=s._huelle(zb+z,math.radians(a),.32); s.dazu(kiste(p,g,stil,dreh_=a,saum=0,rolle='tasche',dichte=1.3),kn); s.dazu(kiste(p+(0,0,g[2]*.36),(g[0]+.10,g[1]+.08,g[2]*.34),stil,dreh_=a,saum=0,neig=-4),kn)
        return s
    def hueft(s,stil='erde',w_=(100,-100,150),g=(.55,.8,.85)):
        zb=s.o['BECKEN'][2]
        for a in w_: p=s._huelle(zb-.05,math.radians(a),.36); s.dazu(kiste(p,g,stil,dreh_=a,saum=0,rolle='tasche',dichte=1.2),'BECKEN'); s.dazu(kiste(p+(0,0,g[2]*.36),(g[0]+.10,g[1]+.08,g[2]*.34),stil,dreh_=a,saum=0),'BECKEN')
        return s
    def rucksack(s,stil='erde',g=(1.0,2.0,2.5),rolle='team',z=2.0):
        p=c((s.o['BRUST'][0]-1.10-g[0]/2,0,s.o['BECKEN'][2]+z)); s.dazu(polster(p,(g[0]*1.1,g[1]*1.04,g[2]),stil,14,saum=0,rolle='ruck',dichte=1.1),'BRUST'); s.dazu(polster(p+(-g[0]*.60,0,-g[2]*.18),(g[0]*.55,g[1]*.62,g[2]*.46),stil,10,saum=0,rolle='tasche'),'BRUST'); [s.dazu(polster(p+(-.05,v_*g[1]*.60,-g[2]*.20),(g[0]*.62,g[1]*.26,g[2]*.44),stil,10,saum=0,rolle='tasche'),'BRUST') for v_ in(-1,1)]
        if rolle: s.dazu(rohr(p+(0,-g[1]*.62,g[2]*.5+.32),p+(0,g[1]*.62,g[2]*.5+.32),.42,rolle,9),'BRUST')
        for y in(-.75,.75): s.dazu([Stueck([[s._huelle(s.o['BECKEN'][2]+zz,a_,.14)+(0,q,0) for q in(-.16,.16)] for zz,a_ in((1.2,math.copysign(.55,y)),(2.6,math.copysign(.50,y)),(s.o['LARM'][2]-s.o['BECKEN'][2]+.45,math.copysign(.75,y)))],'gurt',(s.o['BRUST'][0],0,s.o['BRUST'][2]))],'BRUST')
        return s
    def tanks(s,stil='tank',r=.62,h=2.7,y=(-.66,.66)):
        x=s.o['BRUST'][0]-1.15-r; z=s.o['BECKEN'][2]+.75
        for q in y: s.dazu([dreh((x,q,z),(0,0,1),[(0,.12),(.04,r*.75),(.22,r),(h-.22,r),(h-.04,r*.7),(h,.2),(h+.3,.18),(h+.32,.02)],stil,12)],'BRUST')
        s.dazu(kiste((x+r*.7,0,z+h*.5),(.3,1.6,.36),'metall'),'BRUST'); s.dazu(rohr((x,y[0],z+h+.24),(x,y[-1],z+h+.24),.10,'metall',6),'BRUST'); return s
    def rock(s,stil,laenge=2.6,weit=1.0,offen=True,oben=.6):
        """Mantelschoss: oben am Becken, unten an den Beinen"""
        zb=s.o['BECKEN'][2]; x0=s.o['BRUST'][0]+.05; G=[]; A=np.linspace(math.radians(20 if offen else 0),math.radians(340 if offen else 360),17)
        for i,t in enumerate((0,.35,.7,1)):
            z=zb+oben-t*(laenge+oben); r=1+t*.30*weit; G.append([(x0+1.16*r*(1+.07*t*math.cos(i_*2.2))*s.b*math.cos(a)-.10*t,1.38*r*(1+.07*t*math.cos(i_*2.2))*s.b*math.sin(a),z+.08*t*math.sin(i_*1.3)) for i_,a in enumerate(A)])
        G=np.array(G); kn=np.full(G.shape[:2],'BECKEN',object)
        for i in(2,3): kn[i]=np.where(G[i,:,1]>.35,'LBEIN',np.where(G[i,:,1]<-.35,'RBEIN','BECKEN'))
        H=G.copy(); H[...,:2]=(H[...,:2]-(x0,0))*.94+(x0,0); s.dazu([Stueck(G,stil,'aussen',zu=not offen,fall=1,knitter=1.5)],kn); s.dazu([Stueck(H,stil,'innen',zu=not offen,dichte=.5)],kn); return s
    def binde(s,q='L',stil='team'):
        a,e=s.o[q+'ARM'],s.o[q+'UNTER']; d=(e-a)/np.linalg.norm(e-a); s.dazu(turm([(a+d*t,r*s.b,r*s.b) for t,r in((.80,.5),(.82,.80),(1.15,.83),(1.50,.80),(1.52,.5))],stil,14,ax='y',saum=0),q+'ARM'); return s
    def waffe(s,S): return s.dazu(S,'WAFFE',True)

# ------------------------------------------------------------------ Waffen (Knochenraum: +x Lauf, +z oben, Griff bei x=-.6)
R_=lambda x0,x1,r,st='laufrohr',z=0.,y=0.,n=8,**k: rohr((x0,y,z),(x1,y,z),r,st,n,**k)
def magazin(x,z,l=1.3,neig=14,st='metall',b=.24,t=.42): return kiste((x+.22,0,z-l/2),(t,b,l),st,neig=-neig)
def waffe(art,**k):
    if art=='ak': return R_(1.6,7.0,.13)+R_(1.7,4.6,.10,'metall',z=.32)+kiste((.3,0,.05),(3.0,.34,.62),'metall')+kiste((2.7,0,.02),(2.2,.44,.50),'holz')+kiste((-2.3,0,-.18),(2.6,.34,.66),'holz',neig=6)+kiste((-.7,0,-.7),(.42,.3,.95),'holz',neig=20)+magazin(1.1,-.25,1.7,18)+kiste((6.5,0,.38),(.14,.1,.5),'metall')
    if art=='mg': return R_(1.9,8.2,.19,n=9)+R_(7.7,8.5,.30,'metall')+R_(1.9,6.0,.13,'metall',z=-.34)+kiste((.2,0,.05),(3.8,.62,.86),'metall')+kiste((.2,0,.56),(3.0,.56,.22),'laufrohr')+kiste((-2.9,0,-.12),(2.4,.42,.92),'holz',neig=5)+kiste((-.8,0,-.8),(.46,.34,1.0),'holz',neig=18)+kiste((.8,.62,-.62),(1.35,1.0,1.15),k.get('kiste','oliv'))+kiste((1.0,.35,.30),(.85,.75,.24),'patronen')+rohr((6.6,.1,-.25),(5.0,.65,-1.5),.10,'metall',6)+rohr((6.6,-.1,-.25),(5.0,-.65,-1.5),.10,'metall',6)+kiste((3.4,0,.72),(1.5,.16,.16),'metall')
    if art=='sniper': return R_(2.0,8.8,.14)+R_(8.3,9.6,k.get('daempfer',.26),'metall',n=9)+kiste((.2,0,0),(3.8,.38,.58),k.get('schaft','holz'))+kiste((-2.4,0,-.22),(2.4,.36,.86),k.get('schaft','holz'),neig=6)+R_(-.9,1.9,.24,'laufrohr',z=.74,n=9)+[scheibe((1.92,0,.74),(1,0,0),.25,'linse',9),scheibe((-.92,0,.74),(-1,0,0),.25,'linse',9)]+kiste((.0,0,.45),(.3,.2,.35),'metall')+kiste((1.1,0,.45),(.3,.2,.35),'metall')+magazin(.9,-.2,.8,4)+kiste((-.8,0,-.62),(.4,.3,.85),k.get('schaft','holz'),neig=20)+kiste((3.1,0,-.05),(2.4,.40,.44),k.get('schaft','holz'))
    if art=='smg': return R_(1.4,3.4,.13)+R_(2.6,6.2,.30,'laufrohr',n=10,ringe=(.05,.95))+kiste((.3,0,.06),(3.0,.40,.68),'metall')+kiste((.4,0,.52),(2.2,.24,.24),'schwarz')+R_(-.1,1.0,.2,'laufrohr',z=.82)+[scheibe((1.02,0,.82),(1,0,0),.2,'linse',8,glas=(240,60,40))]+magazin(1.4,-.25,1.8,3)+kiste((-.7,0,-.68),(.4,.32,.95),'schwarz',neig=16)+kiste((-2.1,0,.0),(1.9,.16,.2),'metall')+kiste((-3.0,0,-.25),(.22,.32,.95),'schwarz')+kiste((2.9,.12,-.62),(.34,.30,.75),'schwarz')
    if art=='spritze': return R_(.2,5.6,.17,'metall')+R_(5.2,6.8,.36,'metall',n=10,ringe=(.2,.5,.8))+R_(6.7,7.1,.22,'laufrohr')+kiste((-.2,0,.02),(2.2,.52,.70),k.get('farbe','gelb'))+kiste((-.7,0,-.72),(.42,.34,1.0),'schwarz',neig=16)+rohr((2.2,0,-.15),(2.2,0,-1.15),.17,'schwarz',7)+[dreh((1.1,0,.42),(0,0,1),[(0,.40),(.5,.46),(1.0,.40),(1.1,.1)],'tank',10)]+rohr((-1.2,0,-.1),(-2.7,.5,-1.3),.15,'gummi',7)
    if art=='werfer': return R_(1.4,5.6,.34,'metall',n=11,ringe=(.1,.5,.9))+[scheibe((5.62,0,0),(1,0,0),.26,'schwarz',10)]+[dreh((-.2,0,-.10),(1,0,0),[(0,.2),(.02,.80),(1.5,.80),(1.52,.2)],'metall',12,ringe=(.2,.5,.8))]+kiste((-2.4,0,-.15),(2.8,.36,.78),'holz',neig=5)+kiste((-.7,0,-.98),(.44,.34,1.0),'holz',neig=18)+rohr((3.1,0,-.3),(3.1,0,-1.35),.18,'holz',7)+kiste((2.6,0,.55),(.9,.14,.5),'metall')
    if art=='rpg': return R_(-4.6,5.2,.36,k.get('rohr','oliv'),n=11)+R_(-1.0,2.6,.46,'holz',n=11)+[dreh((-4.6,0,0),(-1,0,0),[(0,.36),(.9,.66),(.92,.4)],'metall',11)]+kiste((1.2,0,-.75),(.4,.3,.95),'holz',neig=12)+kiste((3.0,0,-.70),(.36,.3,.85),'holz',neig=12)+kiste((1.9,.45,.62),(1.0,.2,.42),'schwarz')
    if art=='moerser': return R_(-4.4,5.4,.62,k.get('rohr','oliv'),n=13,ringe=(.05,.35,.65,.95))+[scheibe((5.42,0,0),(1,0,0),.50,'schwarz',12)]+[dreh((-4.4,0,0),(-1,0,0),[(0,.62),(.3,.55),(.5,.25)],'metall',12)]+kiste((-4.9,0,-.1),(.22,2.0,1.9),'metall')+rohr((3.6,.3,-.5),(-1.0,.95,-1.0),.12,'metall',6)+rohr((3.6,-.3,-.5),(-1.0,-.95,-1.0),.12,'metall',6)+R_(3.2,3.8,.76,'metall',n=13)+kiste((1.9,.8,.45),(.6,.3,.7),'schwarz')
    if art=='vierling':
        S=[]
        for y in(-.48,.48):
            for z in(-.05,.90): S+=R_(-3.6,5.0,.44,'rostdunkel',z=z,y=y,n=11)+[dreh((4.6,y,z),(1,0,0),[(0,.40),(.5,.40),(1.5,.05)],'warnrot' if 0 else 'rot',11)]+[scheibe((-3.62,y,z),(-1,0,0),.42,'schwarz',10)]
        for x in(-2.4,.6,3.6): S+=kiste((x,0,.43),(.42,2.05,2.0),'metall')
        return S+kiste((1.2,0,-1.0),(.44,.36,.9),'holz',neig=12)+kiste((3.2,0,-1.0),(.40,.34,.8),'holz',neig=12)+kiste((1.4,1.2,.7),(1.0,.3,.7),'schwarz')
    if art=='nebel': return R_(.3,3.7,.30,'metall',n=10,ringe=(.2,.5,.8))+[dreh((3.5,0,0),(1,0,0),[(0,.30),(.5,.40),(1.3,.72),(1.9,1.02),(2.0,1.04),(2.02,.90)],k.get('farbe','gelb'),14),dreh((3.6,0,0),(1,0,0),[(0,.10),(.6,.34),(1.9,.92)],'schwarz',12,ref='innen')]+[dreh((-1.9,0,.05),(1,0,0),[(0,.2),(.05,.60),(.2,.70),(2.0,.70),(2.15,.60),(2.2,.2)],'tank',13)]+kiste((-.7,0,-.95),(.42,.34,.9),'schwarz',neig=16)+kiste((2.3,0,-.62),(.36,.32,.8),'schwarz')+[scheibe((.6,.42,.42),(0,1,.5),.26,'linse',9,glas=(220,210,170))]+rohr((.6,.1,.3),(.6,.42,.42),.08,'metall',5)+rohr((-1.8,0,-.3),(-3.0,.5,-1.5),.17,'gummi',7)+rohr((-.2,-.62,.3),(2.6,-.34,.2),.09,'gummi',6)
    if art=='armbrust':
        S=kiste((-.1,0,-.05),(4.6,.34,.46),'schwarz')+kiste((-3.0,0,-.22),(1.8,.36,.92),'giftdunkel',neig=6)+R_(1.6,4.4,.13,'metall',z=.02)+kiste((-.7,0,-.7),(.42,.32,.9),'schwarz',neig=18)+kiste((3.7,0,.0),(.6,.56,.52),'metall')
        for y in(-1,1): S+=rohr((3.7,y*.2,.05),(3.45,y*1.35,.08),.15,'metall',7,r2=.13)+rohr((3.45,y*1.35,.08),(2.65,y*2.25,.05),.13,'giftanzug',7,r2=.07)+[dreh((2.65,y*2.25,-.08),(0,0,1),[(0,.05),(.03,.17),(.26,.17),(.29,.05)],'metall',8)]+rohr((2.65,y*2.25,.05),(.5,0,.24),.035,'weiss',4)
        S+=R_(.5,4.6,.06,'holz',z=.25)+[dreh((4.3,0,.25),(1,0,0),[(0,.06),(.1,.17),(.7,.17),(.85,.05),(1.35,.01)],'tank',8)]+[dreh((1.5,0,-.30),(0,0,-1),[(0,.2),(.02,.50),(.75,.50),(.8,.2)],'tank',11)]
        return S+R_(-1.3,1.0,.24,'laufrohr',z=.72,n=10)+[scheibe((1.02,0,.72),(1,0,0),.24,'linse',9,glas=(120,240,60)),scheibe((-1.32,0,.72),(-1,0,0),.24,'linse',9)]+kiste((-.6,0,.42),(.26,.2,.4),'metall')+kiste((.4,0,.42),(.26,.2,.4),'metall')
    if art=='giftgewehr': return R_(1.8,8.6,.15,'metall')+R_(7.4,8.9,.28,'laufrohr',n=9,ringe=(.3,.7))+kiste((.2,0,0),(3.6,.44,.64),'giftdunkel')+kiste((-2.5,0,-.2),(2.6,.38,.9),'giftdunkel',neig=6)+R_(-.8,1.6,.26,'laufrohr',z=.82,n=9)+[scheibe((1.62,0,.82),(1,0,0),.26,'linse',9,glas=(120,240,60))]+R_(1.9,4.6,.34,'tank',z=-.42,n=10)+kiste((-.8,0,-.66),(.42,.32,.9),'schwarz',neig=18)+rohr((1.9,0,-.4),(.4,.3,-.7),.09,'gummi',6)
    if art=='schwermg': return waffe('mg',kiste='erde')+kiste((2.9,.12,-.72),(.36,.30,.95),'holz')+[dreh((3.6,0,0),(1,0,0),[(0,.2),(.02,.42),(2.6,.42),(2.62,.2)],'metall',11,ringe=(.1,.25,.4,.55,.7,.85))]
    raise ValueError(art)
def schieb(S,x,z=0):
    for q in S: q.P=q.P+(x,0,z)
    return S
def stinger(): return R_(-4.4,5.2,.44,'oliv',n=12,ringe=(.1,.9))+R_(4.9,5.6,.55,'metall',n=12)+[scheibe((5.62,0,0),(1,0,0),.40,'linse',10)]+kiste((1.9,.0,-.75),(1.2,.5,.9),'metall')+kiste((1.2,0,-1.1),(.4,.3,.9),'schwarz',neig=12)+kiste((2.6,.55,.55),(1.2,.3,.8),'schwarz')

# ------------------------------------------------------------------ Ausgabe
def daten(F,S):
    """Netz eines Teils: Punkte und Normalen im Knochenraum, UV, Dreiecke, Knochen"""
    V,N,T,Fl=[],[],[],[]; K=[]
    for s in S:
        o=sum(map(len,V)); k=s.kn.reshape(-1); idx=np.array([F.K.i[q] for q in k]); P=s.P.reshape(-1,3); No=s.N.reshape(-1,3)
        if not s.frei: P,No=F.K.lokal(P,No,idx)
        b=s.P.shape[1]; V.append(P); N.append(No); T.append(s.T.reshape(-1,2)); K.append(idx); Fl+=[tuple(o+q[0]*b+q[1] for q in t) for t in s.dreiecke()]
    return np.concatenate(V),np.concatenate(N),np.concatenate(T),Fl,np.concatenate(K)
def fass(*a,**k): return form.fass(*a[:-1],8,**k)
def fertig(F,name,G=512):
    a=[s for s in F.S if s.stil!='team']; b=[s for s in F.S if s.stil=='team']; seed=sum(map(ord,name)); fr=[s for s in F.S if s.frei]; malen.AKT=(malen.Gitter([s for s in F.S if not s.frei]),malen.Gitter(fr) if fr else None); A,D=atlas(a,G,seed,rand=2); B,D2=atlas(b,G//2,seed+1,rand=2); F.D=(D,D2); return daten(F,a),daten(F,b),A,B,D
def pose(F,X,anim=None,f=0,farbe=(.86,.60,.16)):
    M=welt(F.K.P,lokal(animation(anim),f)) if anim else F.K.R; O=[]
    for (V,N,T,Fl,K),B,fa in((X[0],X[2],(1,1,1)),(X[1],X[3],farbe)): O.append((np.einsum('nij,nj->ni',M[K][:,:3,:3],V)+M[K][:,:3,3],np.einsum('nij,nj->ni',M[K][:,:3,:3],N),T,Fl,B,fa))
    return O
