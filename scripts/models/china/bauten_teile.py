"""Bauteile und Oberflaechen der chinesischen Gebaeude (Vorbilder: Grosse Halle des Volkes, Tor des Himmlischen Friedens,
Grosse Mauer, Hofhaeuser, Pagoden). Zusammengesetzt werden sie in bauten.py, geschrieben von bauten_aus.py."""
import os
from stil import *; import stil
WARM,BLAU,ROT,GELB=(255,196,110),(90,190,255),(255,60,36),(255,206,60)
# ---------------------------------------------------------------- Oberflaechen
def _r(H,B,D,rng,z): return rauschen(rng,H,B,max(3,D*z),3)[...,None]
def _gitter(st,H,B,D,pos,nor,maske,rng):
    """Gitterfenster: rotes Holz im Maeandermuster vor hellem Papier"""
    n=st.k.get('n',2); yy,xx=np.mgrid[:H,:B]; u=(xx/B*n)%1; v=yy/H; r=np.minimum(np.minimum(u,1-u),np.minimum(v,1-v)); h={'C':(142,34,22),'P':(74,82,86),'I':(120,46,28),'N':(206,206,196)}[stil.A]; hg={'C':(214,192,134),'P':(70,96,108),'I':(196,172,118),'N':(70,104,122)}[stil.A]
    I=np.where((r>.09)[...,None],c(hg)*(.7+.35*_r(H,B,D,rng,1.5)),c(h)); I[(np.abs(r-.19)<.03)|(np.abs(r-.32)<.03)|(np.abs(u-.5)<.03)|(np.abs(v-.5)<.03)]=c(h)*.9; return I*(.8+.3*_r(H,B,D,rng,.5))
def _backstein(st,H,B,D,pos,nor,maske,rng):
    if st.k.get('steh'): st.k['steh']=0; I=_backstein(st,B,H,D,pos,nor,maske,rng).transpose(1,0,2); st.k['steh']=1; return I
    h=max(4,int(D*.62)); b=max(7,int(D*1.35)); yy,xx=np.mgrid[:H,:B]; z=yy//h; x=xx+(z%2)*(b//2); f=c(st.k.get('farbe') or form.FARBE['putz'],float); I=np.ones((H,B,3))*f*(.80+.26*(((x//b)*7+z*13)%5)/4)[...,None]; I[(yy%h<max(1,h//6))|(x%b<max(1,b//10))]*=.55; return I*(.72+.42*_r(H,B,D,rng,4))
def _marmor(st,H,B,D,pos,nor,maske,rng): q=_r(H,B,D,rng,3); return c((214,210,198))*(.80+.22*_r(H,B,D,rng,.6))*(1-.22*np.clip(1-np.abs(q-.5)*14,0,1))
def _tuch(farbe): return lambda st,H,B,D,pos,nor,maske,rng:c(farbe,float)*(.74+.34*_r(H,B,D,rng,2.2))*(.9+.2*_r(H,B,D,rng,.5))
def _rotwand(st,H,B,D,pos,nor,maske,rng):
    """zinnoberroter Putz der Kaiserstadt, unten verwittert"""
    I=np.ones((H,B,3))*c({'I':(150,58,40),'P':(140,48,36)}.get(stil.A,(168,42,28)),float)*(.80+.28*rauschen(rng,H,B,max(3,D*4),5)[...,None])*(.92+.14*_r(H,B,D,rng,.5)); z=pos[...,2:3]-pos[...,2].min(); return I*(.74+.26*np.clip(z*.4+.3*_r(H,B,D,rng,2),0,1))
def _orange(st,H,B,D,pos,nor,maske,rng): q=_r(H,B,D,rng,1.2); return np.where(q>.70,c((92,60,42)),c(form.FARBE['akzent'],float))*(.80+.3*_r(H,B,D,rng,.6))
def _well(st,H,B,D,pos,nor,maske,rng):
    g=max(4,int(D*.8)); yy,xx=np.mgrid[:H,:B]; f=c(st.k.get('farbe') or form.FARBE['ziegel'],float); q=(yy%g)/g; I=np.ones((H,B,3))*f*np.where(q<.12,.5,np.where(q<.5,1.16,.9))[...,None]; h=max(12,int(D*6)); I[xx%h<max(1,int(D*.1))]*=.55; k=np.clip((_r(H,B,D,rng,3)-.6)*4,0,1)*.4; return (I*(1-k)+c((112,66,36))*k)*(.84+.3*_r(H,B,D,rng,.6))
def _tuer(st,H,B,D,pos,nor,maske,rng):
    """Palasttor: zwei Fluegel, neun mal neun goldene Naegel, Loewenkoepfe mit Ring"""
    yy,xx=np.mgrid[:H,:B]; u=(xx/B*2)%1; v=yy/H; I=np.ones((H,B,3))*c({'P':(92,100,104),'N':(206,206,196),'I':(134,30,20)}.get(stil.A,(158,28,20)),float)*(.76+.34*_r(H,B,D,rng,1.5)); n=st.k.get('n',6); a,b=(u*n)%1-.5,(v*n*.9)%1-.5; r=np.hypot(a*B/2/n,b*H/n/.9)/max(1.,min(B/2/n,H/n/.9)); g=c({'P':(214,120,40)}.get(stil.A,(226,178,70)),float); I=np.where((r<.25)[...,None],g*(1.15-.5*(b+.5))[...,None],I); I=np.where(((r>=.25)&(r<.32))[...,None],I*.45,I)
    w=(xx/B-.5)*B/H; k=np.hypot(np.abs(w)-.10*B/H,v-.45); I=np.where((k<.07)[...,None],g*.95,I); I=np.where((np.abs(k-.085)<.012)[...,None],g*1.1,I); I[(np.minimum(u,1-u)<.025)|(np.minimum(v,1-v)<.02)]*=.4; return I
def _wellen(d,x): return np.sin(x*3.1+d)*.5
def _drache(st,H,B,D,pos,nor,maske,rng):
    """Relief: goldener Drache mit Schuppen, Kopf, Beinen und Perle ueber Wolken"""
    yy,xx=np.mgrid[:H,:B]; asp=B/H; x=xx/H; y=yy/H; g0=c(st.k.get('grund') or {'C':(150,30,22),'P':(62,70,74),'I':(116,96,70),'N':(214,212,202)}[stil.A],float); g1=c({'P':(214,120,44),'I':(196,160,96),'N':(196,146,48)}.get(stil.A,(230,182,74)),float); I=np.ones((H,B,3))*g0; f=2*math.pi*max(1.2,asp*.62)/asp; m=.5+.23*np.sin(x*f); dm=np.abs(y-m)*np.cos(np.arctan(.23*f*np.cos(x*f)*.75)); t=x/asp; w=.115*np.clip(np.minimum(t*5,1),0,1)*(t<.9); K=dm<w; s=np.sin(x*40)*np.sin((y-m)*40); I=np.where(((np.sin(x*22)*np.cos(y*26+np.sin(x*9)*2)>.72)&~K)[...,None],g0*1.5+16,I); I=np.where((K&(s>-.2))[...,None],g1*(1.12-3*dm)[...,None],np.where(K[...,None],g1*.55,I)); I=np.where((np.abs(dm-w)<.02)[...,None]&K[...,None],g1*1.2,I)
    for q in(.22,.45,.68):       # Beine mit Krallen
        x0=q*asp; y0=.5+.23*math.sin(x0*f); v=1 if y0<.5 else -1; e=np.abs((x-x0)-.6*(y-y0)*v)<.030; I=np.where((e&((y-y0)*v>0)&((y-y0)*v<.30))[...,None],g1,I); I=np.where((np.hypot(x-x0-.19,y-y0-v*.31)<.055)[...,None],g1*1.1,I)
    xk,yk=.90*asp,.5+.23*math.sin(.90*asp*f); k=np.hypot((x-xk)*.8,y-yk); I=np.where((k<.17)[...,None],g1*1.15,I); I=np.where((np.hypot(x-xk+.02,y-yk+.05)<.035)[...,None],c((30,20,14)),I); I=np.where(((np.abs(y-yk-.07)<.018)&(x>xk)&(k<.17))[...,None],c((40,16,10)),I)
    r=np.minimum(np.minimum(xx,B-1-xx),np.minimum(yy,H-1-yy))/H; return np.where((r<.05)[...,None],g1*.85,I)*(.78+.32*_r(H,B,D,rng,.8))
_Z=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'bauten_schrift.npz')); _Z={str(a):b/255. for a,b in zip(_Z['zeichen'],_Z['bilder'])}
def zeichen(text):
    """Schriftzeichen nebeneinander als Maske in 0..1"""
    return np.concatenate([_Z[t] for t in text],1)
def _losung(st,H,B,D,pos,nor,maske,rng):
    """Spruchband: goldene oder weisse Schriftzeichen auf Rot; erste Achse = Leserichtung, zweite = oben"""
    M=zeichen(st.k['text']); hoch_=st.k.get('hoch',0); yy,xx=np.mgrid[:H,:B]; u=xx/B; v=1-yy/H; g=c(st.k.get('grund',(178,26,20)),float); f=c(st.k.get('farbe',(244,206,92)),float)
    I=np.ones((H,B,3))*g*(.80+.28*_r(H,B,D,rng,2))
    if hoch_: M=np.concatenate(np.split(M,len(st.k['text']),1),0)
    r=.10; a=(u-(.5-.5*(1-2*r*min(1,H/B))))/(1-2*r*min(1,H/B)); b=(v-r)/(1-2*r); ok=(a>=0)&(a<1)&(b>=0)&(b<1); m=np.zeros((H,B)); m[ok]=M[(b[ok]*M.shape[0]).astype(int),(a[ok]*M.shape[1]).astype(int)]; I=I*(1-m[...,None])+f*m[...,None]; q=np.minimum(np.minimum(xx,B-1-xx),np.minimum(yy,H-1-yy)); return np.where((q<max(1,D*.16))[...,None],c((226,178,70)),I)
def _wandbild(st,H,B,D,pos,nor,maske,rng):
    """Wandbild: goldene Sonne mit Strahlen, Bergen und Mauer, Stern in der Mitte"""
    yy,xx=np.mgrid[:H,:B]; x=(xx/B-.5)*B/H; y=yy/H; a=np.arctan2(y-.46,x); r=np.hypot(x,y-.46); I=np.where((np.sin(a*14)>0)[...,None],c((206,44,28)),c((228,152,54))); I=np.where((r<.30)[...,None],c((240,200,90)),I); I=np.where(stil._stern(r/.26,math.pi/2-a)[...,None],c((190,30,22)),I)
    b=.22+.10*np.abs(((x*1.7)%1)-.5)*2; I=np.where((y<b)[...,None],c((62,100,72)),I); b2=.13+.05*np.sin(x*9); I=np.where((y<b2+((x*14)%1<.5)*.025)[...,None],c((150,128,96)),I); rd=np.minimum(np.minimum(xx,B-xx)/H,np.minimum(yy,H-yy)/H); I=np.where((rd<.05)[...,None],c((218,172,66)),I); return I*(.76+.34*_r(H,B,D,rng,2))
def _piste(st,H,B,D,pos,nor,maske,rng):
    yy,xx=np.mgrid[:H,:B]; v=yy/H; I=np.ones((H,B,3))*c((92,92,88))*(.70+.5*rauschen(rng,H,B,D*8,5)[...,None]); g=max(8,int(D*7)); I[(xx%g<1)|(yy%g<1)]*=.6; I*=1-.35*(np.exp(-((v-.38)/.05)**2)+np.exp(-((v-.62)/.05)**2))[...,None]*(.6+.6*_r(H,B,D,rng,5)); w=(np.abs(v-.5)<.018)&((xx/D)%9<5)|((np.abs(v-.05)<.014)|(np.abs(v-.95)<.014))|((B-xx<D*7)&(B-xx>D*1.5)&(np.abs((v*10)%1-.5)<.25)&(v>.1)&(v<.9)); return np.where(w[...,None],I*.3+c((206,196,164))*.65,I)
def _heli(st,H,B,D,pos,nor,maske,rng):
    r,a=stil._polar(H,B); I=np.ones((H,B,3))*c((96,96,92)); I=np.where(((r>.86)&(r<.94))[...,None],c((222,182,60)),I); I=np.where(stil._stern(r,a,.74)[...,None],c((226,186,80)),I); I=np.where(stil._stern(r,a,.64)[...,None],c((176,40,28)),I); return I*(.70+.4*_r(H,B,D,rng,2))
def _wasser(st,H,B,D,pos,nor,maske,rng): q=_r(H,B,D,rng,2.2); return c((46,140,190))*(.55+.7*q)+c((120,90,40))*np.clip((q-.6)*4,0,1)
def _laterne(st,H,B,D,pos,nor,maske,rng): x=np.linspace(0,1,B)[None,:,None]; q=np.abs(np.sin(np.arange(H)*math.pi*8/H))[:,None,None]; return np.where((x<.12)|(x>.88),c((226,178,64)),np.ones((H,B,3))*c((232,52,30))*(.75+.4*q))
def _holz(st,H,B,D,pos,nor,maske,rng): g=max(4,int(D*.7)); yy=np.arange(H)[:,None,None]; I=np.ones((H,B,3))*c((124,88,54))*(.66+.5*rauschen(rng,H,B,max(3,D*2.4),3)[...,None])*(.88+.2*((yy//g)*5%4)/3); I[np.arange(H)%g<max(1,g//8)]*=.4; return I
def _schirm(st,H,B,D,pos,nor,maske,rng):
    yy,xx=np.mgrid[:H,:B]; q=rauschen(rng,H,B,max(6,H/3),4); g=max(3,int(D*.34)); I=np.where((q>.52)[...,None],c((80,220,190)),c((14,50,66)))*np.where((yy%g<g*.7)&(xx%g<g*.7),1,.35)[...,None]; r=np.minimum(np.minimum(xx,B-1-xx),np.minimum(yy,H-1-yy)); return np.where((r<max(2,D*.3))[...,None],c((40,44,46)),I)
def _solar(st,H,B,D,pos,nor,maske,rng):
    g=max(4,int(D*1.1)); yy,xx=np.mgrid[:H,:B]; q=((yy//g)*7+(xx//g)*13)%5/4; I=np.ones((H,B,3))*c((30,58,126))*(.80+.34*q)[...,None]*(.9+.2*_r(H,B,D,rng,3)); I[(yy%g<max(1,g//9))|(xx%g<max(1,g//9))]=(150,166,190); r=np.minimum(np.minimum(xx,B-1-xx),np.minimum(yy,H-1-yy)); I[r<max(2,int(D*.22))]=(186,190,192); return I
def _zierband(st,H,B,D,pos,nor,maske,rng):
    """Malerei unter der Traufe: gruen-blau-goldene Felder"""
    g=max(6,int(D*1.5)); yy,xx=np.mgrid[:H,:B]; k=(xx//g)%3; F={'C':((38,112,98),(44,76,136),(158,36,26)),'P':((70,78,82),(196,100,30),(96,104,106)),'I':((60,98,70),(140,46,30),(92,82,60)),'N':((206,206,196),(44,96,140),(200,150,46))}[stil.A]; I=np.where((k==0)[...,None],c(F[0]),np.where((k==1)[...,None],c(F[1]),c(F[2]))); u=(xx%g)/g-.5; v=yy/H-.5; I=np.where((np.hypot(u,v)<.24)[...,None],c((226,184,74)),I); I=np.where((np.abs(v)>.38)[...,None],c((206,160,60)) if stil.A!='P' else c((58,62,64)),I); return I*(.8+.3*_r(H,B,D,rng,.6))
EXTRA.update(gitterfenster=_gitter,backstein=_backstein,marmor=_marmor,rotwand=_rotwand,orange=_orange,well=_well,tuer=_tuer,drache=_drache,losung=_losung,wandbild=_wandbild,piste=_piste,heli=_heli,wasser=_wasser,laterne=_laterne,holz=_holz,schirm=_schirm,solar=_solar,zierband=_zierband,bronze=_tuch((122,104,58)),stein=_tuch((158,154,142)),weiss=_tuch((214,214,204)),gruenrot=_tuch((60,110,78)))
stil.LEUCHTET=stil.LEUCHTET+('wasser','schirm','laterne')
#      Dach: Stil und Farbe, First, Untersicht, Traufbrett | Saeulen | Wand | Sockel
WERK=dict(C=dict(dach='dachziegel',first='gold',unten='holzrot',saeule='rotwand',wand='rotwand',sockel='marmor',kante='gold'),
          P=dict(dach='well',first='orange',unten='dunkel',saeule='grau',wand='sand',sockel='betond',kante='orange'),
          I=dict(dach='dachziegel',first='gruenrot',unten='holz',saeule='holzrot',wand='backstein',sockel='stein',kante='holz'),
          N=dict(dach='dachziegel',first='weiss',unten='grau',saeule='weiss',wand='weiss',sockel='beton',kante='warn'))
W_=lambda q:WERK[stil.A][q]
# ---------------------------------------------------------------- Grundformen
_dreh,_scheibe=dreh,scheibe
def dreh(o,ax,prof,st,n=12,ref='aussen',fen=None,**k):
    """wie form.dreh; fen = Zahl der Felder einer Fensterflaeche"""
    k=dict(k,steh=1) if st=='backstein' else k; s=_dreh(o,ax,prof,st,n,ref,**k); s.k.update({'n':fen} if fen else {}); return s
def scheibe(o,ax,r,st,n=12,r0=0,fen=None,**k): s=_scheibe(o,ax,r,st,n,r0,**k); s.k.update({'n':fen} if fen else {}); return s
def flach_(x0,y0,x1,y1,z,st='hof',**k): return [viereck((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),st,(0,0,1),**k)]
def q_(x,y,z,lx,ly,h,st,seiten='xXyYZ',**k): return kiste((x,y,z+h/2),(lx,ly,h),st,seiten=seiten,**k)
def wandteil(p,q,z0,z1,st,aus,vor=.08,**k):
    """senkrechte Flaeche von p nach q (von aussen gesehen links nach rechts), um vor nach aussen gerueckt"""
    n=c((*aus,0.)); n/=np.linalg.norm(n); a,b=c((*p,z0),float)+n*vor,c((*q,z0),float)+n*vor; h=c((0,0,z1-z0)); return viereck(a,b,b+h,a+h,st,tuple(n),glatt=False,**k)
def seiten_(x,y,lx,ly):      # Anfang links, Ende rechts, von aussen gesehen
    a,b=lx/2,ly/2; return dict(X=((x+a,y-b),(x+a,y+b),(1,0)),x=((x-a,y+b),(x-a,y-b),(-1,0)),Y=((x+a,y+b),(x-a,y+b),(0,1)),y=((x-a,y-b),(x+a,y-b),(0,-1)))
def auf_(p,q,a,b): p,q=c(p,float),c(q,float); return p+(q-p)*a,p+(q-p)*b
def rechts_(aus): a=c((*aus,0.)); a/=np.linalg.norm(a); return a,c((-a[1],a[0],0.))     # nach aussen, nach rechts (von aussen gesehen)
def vieleck(x,y,r,z0,z1,st,n=8,r1=None,oben=None,fen=None,**k):
    k=dict(k,n=fen) if fen else k
    r1=r if r1 is None else r1; S=[]; w=[math.radians(360/n*(i+.5)) for i in range(n+1)]
    for a,b in zip(w,w[1:]): m=(a+b)/2; S.append(viereck((x+r*math.cos(a),y+r*math.sin(a),z0),(x+r*math.cos(b),y+r*math.sin(b),z0),(x+r1*math.cos(b),y+r1*math.sin(b),z1),(x+r1*math.cos(a),y+r1*math.sin(a),z1),st,(math.cos(m),math.sin(m),.01),glatt=False,**k))
    if oben: S.append(Stueck([[(x+r1*q*math.cos(a),y+r1*q*math.sin(a),z1) for a in w] for q in(.01,.5,1)],oben,('dir',0,0,1),glatt=False))
    return S
def figuren(P,first):
    """Reiter und Tiere auf dem Grat, P: Punkte des Grats von der Ecke aufwaerts"""
    S=[]; d=P[1]-P[0]; L=np.linalg.norm(d); d/=L
    for i in range(4 if L>3 else 3): p=P[0]+d*(.35+.85*i)*min(1,L/3.6); S+=[dreh(p,(0,0,1),[(0,.30),(.35,.24),(.55,.30),(.95,.03)],first,5,niet=0,dichte=.8)]
    return S
def dach(x,y,lx,ly,z,h,auf=1.8,laenge=None,grat=.28,st=None,first=None,fig=True,unten=True,**k):
    """geschwungenes Walmdach: Hang unten flach, oben steil, Ecken hochgezogen; Drachenkoepfe am First, Tiere auf den Graten"""
    st=st or W_('dach'); first=first or W_('first'); S=[]; quer=ly>lx; a,b=(ly/2,lx/2) if quer else (lx/2,ly/2); r=max(.25,a-b*.72 if laenge is None else laenge); t_=(0,.12,.28,.5,.75,1); s_=(-1,-.93,-.8,-.55,0,.55,.8,.93,1); w=lambda u,v,z_:(x+(v if quer else u),y+(u if quer else v),z_)
    def pk(s,t,lang,vz):
        ho=z+h*(.36*t+.64*t*t)+auf*abs(s)**5*(1-t)**1.7; e=1+.07*abs(s)**6*(1-t)**2; return w(s*(a+(r-a)*t)*e,vz*b*(1-t)*e,ho) if lang else w(vz*(a+(r-a)*t)*e,s*b*(1-t)*e,ho)
    for lang in(1,0):
        for vz in(1,-1):
            o=c(w(0,vz,0) if lang else w(vz,0,0))-(x,y,0); S.append(Stueck([[pk(s,t,lang,vz) for s in s_] for t in t_],st,('dir',o[0],o[1],.8),**k))
            if unten: S.append(Stueck([[c(pk(s,0,lang,vz))-(0,0,d) for s in s_] for d in(.6,0)],'zierband',('dir',o[0],o[1],0),glatt=False,dichte=.9)); S.append(Stueck([[c(pk(s,0,lang,vz))-(0,0,.6) for s in s_],[c(w(s*a*.8,vz*b*.78,z-.2)) if lang else c(w(vz*a*.8,s*b*.78,z-.2)) for s in s_]],W_('unten'),('dir',0,0,-1),dichte=.45))
    S+=rohr(w(-r-.3,0,z+h+.15),w(r+.3,0,z+h+.15),grat*1.5,first,6,niet=0)
    for u in(1,-1):
        e=c(w(u,0,0))-(x,y,0); g=min(1.5,.5+h*.16)
        for q,s in((.42,1),(-.42,-1)): S.append(Stueck([[c(w(u*(r+d*g),0,z+h+zz*g))+(e[1]*v*w_*g,e[0]*v*w_*g,0) for v in(-1,1)] for d,zz,w_ in((.1+q,-.2,.4),(.5+q*.9,.6,.45),(.2+q*.8,1.5,.4),(-.5+q*.4,2.0,.28),(-.7,1.6,.1))],first,('dir',*(e*s)),niet=0))
        for s in(1,-1): S.append(Stueck([[c(w(u*(r+d*g),0,z+h+zz*g))+(e[1]*s*w_*g,e[0]*s*w_*g,0) for d,zz,w_ in Q] for Q in(((-.32,-.2,.4),(.12,.6,.45),(-.14,1.5,.4),(-.67,2.,.28)),((.52,-.2,.4),(.88,.6,.45),(.54,1.5,.4),(-.33,2.,.28)))],first,('dir',e[1]*s,e[0]*s,0),niet=0,dichte=.7))
        for v in(1,-1):
            P=[c(pk(u,t,1,v))+(0,0,.12) for t in(0,.12,.35,.65,1)]
            for p,q in zip(P,P[1:]): S+=rohr(p,q,grat,first,5,enden=False,niet=0)
            S.append(dreh(P[0]-(P[1]-P[0])*.25,P[0]-P[1]+(0,0,.8),[(0,grat*1.3),(.5,grat*1.1),(1.1,.03)],first,5,niet=0)); S+=figuren(P,first) if fig and grat>.2 else []
    return S
def sattel(x,y,lx,ly,z,h,giebel=None,auf=1.0,ueber=1.4,st=None,**k):
    """Hofhausdach: Satteldach mit durchhaengendem First, geschwungenen Giebelwangen; First entlang der laengeren Seite"""
    st=st or W_('dach'); first=W_('first'); giebel=giebel or W_('wand'); quer=ly>lx; a,b=(ly/2,lx/2) if quer else (lx/2,ly/2); w=lambda u,v,z_:(x+(v if quer else u),y+(u if quer else v),z_); S=[]; s_=np.linspace(-1,1,9); f=lambda s,t,vz:w(s*(a+ueber),vz*(b+ueber)*(1-t),z+h*(.42*t+.58*t*t)-ueber*.15+auf*abs(s)**4*(.35+.65*t))
    for vz in(1,-1):
        o=c(w(0,vz,0))-(x,y,0); S.append(Stueck([[f(s,t,vz) for s in s_] for t in(0,.15,.4,.7,1)],st,('dir',o[0],o[1],1),**k)); S.append(Stueck([[c(f(s,t,vz))-(0,0,.35) for s in(-1,0,1)] for t in(0,.5,1)],W_('unten'),('dir',-o[0],-o[1],-1),dichte=.4)); S.append(Stueck([[c(f(s,0,vz))-(0,0,d) for s in s_] for d in(.45,0)],'zierband',('dir',o[0],o[1],0),dichte=.8))
        for u in(1,-1):
            e=c(w(u,0,0))-(x,y,0); T=(0,.15,.4,.7,1); S.append(Stueck([[c(f(u,t,vz))+e*.02-(0,0,d) for d in(.7,-.25)] for t in T],first,('dir',e[0],e[1],0),dichte=.8,niet=0)); P=[c(f(u*.985,t,vz))+(0,0,.12) for t in T]
            for p,q in zip(P,P[1:]): S+=rohr(p,q,.30,first,5,enden=False,niet=0)
            S.append(dreh(P[0],P[0]-P[1]+(0,0,1.1),[(0,.36),(.6,.3),(1.2,.03)],first,5,niet=0))
    for u in(1,-1): e=c(w(u,0,0))-(x,y,0); S.append(viereck(w(u*a,-b,z-.3),w(u*a,b,z-.3),w(u*a,.4,z+h*.93),w(u*a,-.4,z+h*.93),giebel,(e[0],e[1],0),glatt=False)); S.append(scheibe(c(w(u*(a+.12),0,z+h*.40)),(e[0],e[1],0),h*.18,'sternrot',14))
    P=[c(f(s,1,1))+(0,0,.2) for s in s_]
    for p,q in zip(P,P[1:]): S+=rohr(p,q,.50,first,6,enden=False,niet=0)
    for u,p,q in((1,P[-1],P[-2]),(-1,P[0],P[1])): S.append(dreh(p,p-q+(0,0,1.4),[(0,.55),(.9,.5),(1.9,.05)],first,6,niet=0))
    return S
def zelt(x,y,r,z,h,n=8,auf=1.2,spitze=True,st=None,first=None,unten=True,**k):
    """geschwungenes Vieleckdach (Pagode)"""
    st=st or W_('dach'); first=first or W_('first'); S=[]; w=[math.radians(360/n*(i+.5)) for i in range(n+1)]; t_=(0,.15,.4,.7,1)
    P=lambda q,t,e:c((x+r*(1-t)*(1+.07*e*(1-t)**2)*math.cos(q),y+r*(1-t)*(1+.07*e*(1-t)**2)*math.sin(q),z+h*(.36*t+.64*t*t)+auf*e*(1-t)**1.7))
    for a,b in zip(w,w[1:]):
        m=(a+b)/2; G=[]
        for t in t_:
            A,B,Z=P(a,t,1),P(b,t,1),P(a,t,0)[2]; G.append([A,A*.85+B*.15-(0,0,(A[2]-Z)*.62),(A+B)/2-(0,0,A[2]-Z),A*.15+B*.85-(0,0,(A[2]-Z)*.62),B])
        S.append(Stueck(G,st,('dir',math.cos(m),math.sin(m),.8),**k))
        if unten: S+=[Stueck([[q-(0,0,.55) for q in G[0]],G[0]],'zierband',('dir',math.cos(m),math.sin(m),0),glatt=False),viereck(G[0][0]-(0,0,.55),G[0][4]-(0,0,.55),(x+r*.7*math.cos(b),y+r*.7*math.sin(b),z-.3),(x+r*.7*math.cos(a),y+r*.7*math.sin(a),z-.3),W_('unten'),(0,0,-1),dichte=.45)]
        Q=[P(a,t,1)+(0,0,.1) for t in(0,.15,.5,1)]
        for p,q in zip(Q,Q[1:]): S+=rohr(p,q,.22,first,5,enden=False,niet=0)
        S.append(dreh(Q[0],Q[0]-Q[1]+(0,0,.8),[(0,.26),(.45,.2),(.9,.03)],first,5,niet=0))
    if spitze: g=min(1.,.35+r*.09); S+=[dreh((x,y,z+h-.4),(0,0,1),[(q*g,v*g) for q,v in((0,.9),(.5,1.0),(.9,.5),(1.5,.8),(2.1,.45),(2.6,.3),(4.2,.03))],'gold' if stil.A!='P' else 'orange',8,niet=0)]
    return S
def stufengiebel(x,y,lx,z,h,**k): return []
def saeule(x,y,z,h,r=.55,st=None): return [dreh((x,y,z),(0,0,1),[(0,r*1.7),(.45,r*1.7),(.65,r)],'marmor' if stil.A in'CN' else 'grau',8,dichte=.7,niet=0),dreh((x,y,z+.65),(0,0,1),[(0,r),(h-1.4,r*.94)],st or W_('saeule'),8,niet=0,tarn=0,platten=30),dreh((x,y,z+h-.8),(0,0,1),[(0,r*1.05),(.35,r*1.5),(.8,r*1.6)],'zierband' if stil.A!='P' else 'orange',8,dichte=.8)]
def konsolen(p,q,z,aus,abstand=2.4):
    """Kragkonsolen (Dougong) unter der Traufe"""
    a,t=rechts_(aus); L=np.linalg.norm(c(q)-c(p)); n=max(2,round(L/abstand)); S=[]; d=math.degrees(math.atan2(a[1],a[0]))
    for i in range(n): m=c((*auf_(p,q,(i+.5)/n,1)[0],z)); S+=kiste(m+a*.55,(1.1,.45,.45),'gruenrot' if stil.A in'CI' else 'grau',d,seiten='XyYz',dichte=.7,niet=0)+kiste(m+a*.85+(0,0,.5),(.5,1.5,.4),'gold' if stil.A in'CN' else W_('kante'),d,seiten='XyYz',dichte=.7,niet=0)
    return S
def gelaender(P,z,h=1.5,abstand=2.6):
    """Balustrade: weisser Marmor (C,N), Stahlrohr (P), Holz (I)"""
    S=[]; f=stil.A; st={'C':'marmor','N':'weiss','P':'stahl','I':'holzrot'}[f]
    for (x0,y0),(x1,y1) in zip(P,P[1:]):
        L=math.hypot(x1-x0,y1-y0); 
        if L<.5: continue
        u=c((x1-x0,y1-y0,0.))/L; d=math.degrees(math.atan2(u[1],u[0])); n=max(1,round(L/abstand)); m=c(((x0+x1)/2,(y0+y1)/2,z)); S+=kiste(m+(0,0,h*.80),(L,.32,.26),st,d,seiten='yYZ',dichte=.7,niet=0)
        if f in'CN': S+=kiste(m+(0,0,h*.34),(L,.22,h*.50),st,d,seiten='yY',dichte=.8)
        else: S+=kiste(m+(0,0,h*.42),(L,.16,.16),st,d,seiten='yY',dichte=.6,niet=0)
        for i in range(n+1): p=c((x0,y0,z))+u*L*i/n; S+=[dreh(p,(0,0,1),[(0,.29),(h*1.05,.29),(h*1.35,.05)],st,5,dichte=.8,niet=0)]
    return S
def treppe(x,y,b,z,n=4,aus=(1,0),relief=True,z0=.3):
    """Freitreppe mit Drachenrampe in der Mitte; (x,y) = Fuss der Wand"""
    a,t=rechts_(aus); S=[]; d=math.degrees(math.atan2(a[1],a[0])); st=W_('sockel'); H=z-z0; T=n*.85
    for i in range(n): S+=kiste(c((x,y,z0))+a*(n-i-.5)*.85+(0,0,H*(i+1)/n/2),(.85,b,H*(i+1)/n),st,d,seiten='XyYZ')
    if relief and b>5: w=b*.14; p=c((x,y,0)); S.append(viereck(p+a*(T+.2)-t*w+(0,0,z0+.1),p+a*(T+.2)+t*w+(0,0,z0+.1),p+t*w+(0,0,z+.25),p-t*w+(0,0,z+.25),'drache',tuple(a*H+(0,0,T)),glatt=False,grund=(186,182,168) if stil.A in'CN' else None,dichte=1.2))
    for v in(1,-1): p=c((x,y,0))+t*v*(b/2+.35); S+=[viereck(*(q[::1] for q in(p+a*(T+.3)+t*v*.35+(0,0,z0),p+t*v*.35+(0,0,z0),p+t*v*.35+(0,0,z+.9),p+a*(T+.3)+t*v*.35+(0,0,z0+.9))),st,tuple(t*v),glatt=False),viereck(p+a*(T+.3)-t*.35+(0,0,z0+.9),p+a*(T+.3)+t*.35+(0,0,z0+.9),p+t*.35+(0,0,z+.9),p-t*.35+(0,0,z+.9),st,(a[0],a[1],1),glatt=False)]+[dreh(p+a*(T+.3)+(0,0,z0),(0,0,1),[(0,.45),(1.3,.45),(1.5,.55),(2.0,.05)],st,6)]
    return S
def loewe(x,y,aus=(1,0),g=1.,st='stein',z=.3):
    """sitzender Steinloewe auf Sockel"""
    a,t=rechts_(aus); d=math.degrees(math.atan2(a[1],a[0])); p=c((x,y,z)); st=dict(C='stein',P='grau',I='stein',N='marmor')[stil.A] if st=='stein' else st; S=kiste(p+(0,0,.8*g),(3.*g,2.2*g,1.6*g),W_('sockel'),d,seiten='xXyYZ')+kiste(p+(0,0,1.7*g),(2.6*g,1.8*g,.3*g),'rot' if stil.A=='C' else W_('kante'),d,seiten='xXyYZ',niet=0); z0=c((0,0,1.85*g)); E=lambda o,r,h,ax=(0,0,1),n=8:[dreh(p+z0+c(o)*0+a*o[0]*g+t*o[1]*g+(0,0,o[2]*g),ax,[(0,r*.75*g),(h*.3*g,r*g),(h*.75*g,r*.85*g),(h*g,.05)],st,n,niet=0,tarn=0)]
    S+=E((-.5,0,0),.85,2.3,tuple(a*.35+(0,0,1))); S+=E((.25,0,1.5),.95,1.7); S+=E((.85,0,1.8),.5,.9,tuple(a)); 
    for v in(1,-1): S+=rohr(p+z0+a*.9*g+t*v*.5*g,p+z0+a*.35*g+t*v*.45*g+(0,0,1.8*g),.28*g,st,6,niet=0)+[dreh(p+z0+a*1.05*g+t*v*.5*g,(0,0,1),[(0,.36*g),(.4*g,.05)],st,6,niet=0)]
    for q in range(0,360,45): w=math.radians(q); S.append(dreh(p+z0+a*.15*g+(0,0,2.2*g)+(t*math.cos(w)+c((0,0,math.sin(w))))*.75*g,(t*math.cos(w)+c((0,0,math.sin(w)))-a*.3),[(0,.26*g),(.35*g,.05)],st,5,niet=0,dichte=.7))
    return S
def laterne(x,y,z,r=.75): return rohr((x,y,z+r*2.4),(x,y,z+r),.06,'dunkel',4)+[dreh((x,y,z-r),(0,0,1),[(0,r*.45),(r*.35,r*.9),(r,r*1.12),(r*1.65,r*.9),(r*2,r*.45)],'laterne',10,dichte=1.2),dreh((x,y,z-r*1.9),(0,0,1),[(0,.05),(r*.9,.14)],'gold',5,dichte=.6)]
def zinnen(P,z,h=1.7,dick=.9,st=None,zu=False,schritt=2.6,**k):
    """Bruestung mit Zinnen entlang eines Linienzugs"""
    st=st or ('backstein' if stil.A in'CI' else 'graugruen' if stil.A=='P' else 'beton'); S=[]; k=dict(k) if stil.A!='P' else {}
    for (x0,y0),(x1,y1) in zip(P,P[1:]):
        L=math.hypot(x1-x0,y1-y0); u=c((x1-x0,y1-y0,0.))/L; d=math.degrees(math.atan2(u[1],u[0])); m=c(((x0+x1)/2,(y0+y1)/2,z)); S+=kiste(m+(0,0,h*.27),(L+dick,dick,h*.54),st,d,seiten='xXyYZ',**k); n=max(1,round(L/schritt))
        for i in range(n+1): p=c((x0,y0,z))+u*L*i/n; S+=kiste(p+(0,0,h*.77),(schritt*.52,dick,h*.46),st,d,seiten='xXyY',**k)+kiste(p+(0,0,h*1.04),(schritt*.60,dick*1.2,h*.10),{'C':'stein','I':'stein','P':'orange','N':'warn'}[stil.A],d,dichte=.8)
    return S
def spruch(x,y,z,b,h,text,aus=(1,0),hoch_=0,**k):
    """Spruchband, Mitte (x,y,z)"""
    a,t=rechts_(aus); p=c((x,y,z)); u=c((0,0,1.)); return [viereck(p-t*b/2-u*h/2,p+t*b/2-u*h/2,p+t*b/2+u*h/2,p-t*b/2+u*h/2,'losung',tuple(a),glatt=False,text=text,hoch=hoch_,dichte=1.5,**k)]+rohr(p-t*b/2+u*h/2,p+t*b/2+u*h/2,.14,'gold',5,niet=0)
def flagge(x,y,z,h,l=7.5,b=4.6,st='team'):
    return [dreh((x,y,z),(0,0,1),[(0,.55),(.5,.5),(.6,.17),(h,.10),(h,.30),(h+.45,.02)],'gold' if stil.A!='P' else 'stahl',6,niet=0)]+[Stueck([[(x+.45*math.sin(s*5)*s,y+.12+s*l,z+h-.4-t*b-.5*s*math.sin(s*3)) for t in(0,.5,1)] for s in np.linspace(0,1,7)],st,('dir',u,0,0)) for u in(1,-1)]
def abluft(x,y,z,r=1.2,h=3.4): return [dreh((x,y,z),(0,0,1),[(0,r),(h,r),(h,r*1.25),(h+.5,r*1.25)],'grau',12),scheibe((x,y,z+h+.4),(0,0,1),r*1.2,'rippen',12)]
def antenne(x,y,z,h): return rohr((x,y,z),(x,y,z+h),.16,'stahl',5,.05)+[t for q in(.5,.7,.86) for t in rohr((x,y-h*.16*(1.2-q),z+h*q),(x,y+h*.16*(1.2-q),z+h*q),.05,'stahl',4)]+[dreh((x,y,z+h),(0,0,1),[(0,.05),(.15,.25),(.4,.25),(.55,.05)],'leuchte',6,farbe=(255,70,50))]
def schuessel(o,r,ax=(1,0,.7),st='hell',**k):
    o=c(o,float); a=c(ax,float); a/=np.linalg.norm(a); R=[(t*t*r*.42,r*max(t,.03)) for t in(0,.35,.65,.86,1)]; S=[dreh(o,a,R,st,18,ref='innen',niet=0,tarn=0,platten=r*.8,**k),dreh(o-a*.12,a,R,'grau',18,niet=0,platten=r,**k),dreh(o+a*r*.42,a,[(-.12,r*1.0),(-.12,r*1.05),(.1,r*1.05),(.1,r)],'rot' if stil.A in'CI' else 'orange' if stil.A=='P' else 'gold',18,niet=0,**k)]; h=np.cross(a,(0,1,0) if abs(a[1])<.9 else (1,0,0)); h/=np.linalg.norm(h); g=np.cross(a,h); F=o+a*r*.95
    for i in range(3): q=2*math.pi*i/3; S+=rohr(o+a*r*.42+(math.cos(q)*h+math.sin(q)*g)*r*.98,F,.09,'stahl',4,enden=False,**k)
    return S+[dreh(F-a*.3,a,[(0,.15),(.1,.45),(.8,.45),(1.0,.1)],'gold',8,niet=0,**k)]
# ---------------------------------------------------------------- Bauten; B ist der Bau, in den gelegt wird
class Bau:
    def __init__(s): s.S=[]; s.wand=[]; s.platz=[]; s.licht=[]; s.teile={}; s.fest=[]
def lampe(B,x,y,h=8,aus=(1,0),z=.3):
    f=stil.A; a,t=rechts_(aus); S=[dreh((x,y,z),(0,0,1),[(0,.75),(.5,.65),(.7,.28),(h,.2)],'rotwand' if f=='C' else 'holzrot' if f=='I' else 'dunkel' if f=='P' else 'weiss',7)]; p=c((x,y,z+h))
    if f=='P': S+=rohr(p-(0,0,.4),p+a*2.4+(0,0,.4),.13,'stahl',5)+kiste(p+a*2.6+(0,0,.35),(1.7,.9,.4),'orange',math.degrees(math.atan2(a[1],a[0])))+[viereck(*(p+a*(2.6+u)+t*v+(0,0,.12) for u,v in((-.8,-.4),(.8,-.4),(.8,.4),(-.8,.4))),'leuchte',(0,0,-1))]
    else:
        S+=rohr(p-t*1.6+(0,0,.1),p+t*1.6+(0,0,.1),.14,'gold' if f!='I' else 'holz',5)
        for v in(1,-1): S+=laterne(*(p+t*v*1.4-(0,0,1.7)),.72) if f!='N' else [dreh(p+t*v*1.4-(0,0,1.2),(0,0,1),[(0,.3),(.2,.55),(1.0,.55),(1.2,.3)],'leuchte',8,farbe=(210,232,255))]
        S+=[dreh(p+(0,0,.1),(0,0,1),[(0,.3),(.4,.35),(1.1,.03)],'gold',6)]
    B.S+=S; B.licht.append((x,y,.5,h*.95,(255,110,60) if f in'CI' else WARM if f=='P' else (190,220,255)))
def mauer(B,P,h=4.2,pfosten=9.):
    """Hofmauer: C rot mit Ziegelhaube, P Panzerplatten, I Grosse Mauer mit Zinnen und Sandsaecken, N weiss mit Ockerhaube"""
    f=stil.A; S=[]
    for (x0,y0),(x1,y1) in zip(P,P[1:]):
        L=math.hypot(x1-x0,y1-y0); u=c((x1-x0,y1-y0,0.))/L; d=math.degrees(math.atan2(u[1],u[0])); m=c(((x0+x1)/2,(y0+y1)/2,0.)); n=max(1,round(L/pfosten)); q=c((-u[1],u[0],0.))
        if f in'CN':
            S+=kiste(m+(0,0,h/2+.3),(L,1.0,h),'rotwand' if f=='C' else 'weiss',d,seiten='yY')+kiste(m+(0,0,.8),(L,1.4,1.0),W_('sockel'),d,seiten='yYZ')+rohr(c((x0,y0,h+1.35)),c((x1,y1,h+1.35)),.24,W_('first'),5)
            for v in(1,-1): S.append(viereck(c((x0,y0,h+.2))+q*v*1.25,c((x0,y0,h+1.3)),c((x1,y1,h+1.3)),c((x1,y1,h+.2))+q*v*1.25,'dachziegel',(q[0]*v,q[1]*v,1),glatt=False)); S+=[wandteil(tuple((c((x0,y0,0))+u*L*(i+.22)/n+q*v*.5)[:2]),tuple((c((x0,y0,0))+u*L*(i+.78)/n+q*v*.5)[:2]),1.7,h-.5,'drache',tuple(q[:2]*v),dichte=.9) for i in range(n) if f=='C' and L/n>6 and i%2==0]
        elif f=='P':
            for v in(1,-1): S.append(viereck(c((x0,y0,.3))+q*v*.9,c((x1,y1,.3))+q*v*.9,c((x1,y1,h))+q*v*.45,c((x0,y0,h))+q*v*.45,'graugruen',(q[0]*v,q[1]*v,.1),glatt=False,platten=4))
            S+=kiste(m+(0,0,h+.12),(L,1.3,.35),'orange',d)
        else: S+=kiste(m+(0,0,h*.36+.3),(L,1.7,h*.72),'backstein',d,seiten='yYZ',farbe=(142,130,108))+zinnen([(x0,y0),(x1,y1)],h*.72+.3,1.7,1.0,farbe=(142,130,108))
        for i in range(n+1):
            p=c((x0,y0,0.))+u*L*i/n
            if f=='C': S+=kiste(p+(0,0,h/2+.7),(1.5,1.5,h+.8),'backstein',d,seiten='xXyY',farbe=(130,126,118))+zelt(p[0],p[1],1.6,h+1.0,1.1,4,auf=.5,spitze=False,unten=False)+[dreh(p+(0,0,h+2.0),(0,0,1),[(0,.3),(.35,.4),(.8,.05)],'gold',6)]
            elif f=='P': S+=kiste(p+(0,0,h/2+.5),(.9,1.9,h+.9),'grau',d,platten=3)+[dreh(p+(0,0,h+.9),(0,0,1),[(0,.5),(.5,.5),(1.0,.05)],'orange',4)]
            elif f=='N': S+=[dreh(p+(0,0,.3),(0,0,1),[(0,.8),(h+1.0,.7)],'weiss',8),dreh(p+(0,0,h+1.3),(0,0,1),[(0,.72),(.15,.72),(1.0,.6),(1.1,.1)],'uran' if i%2 else 'gold',8)]
    B.S+=S
def haus(B,x,y,lx,ly,h,z=.3,dachh=None,auf=1.8,ueber=None,fenster='xXyY',tor=(),stock=1,wand=True,sockel=1.8,form_='walm',treppen='',halle=''):
    """Hauptbaukoerper mit geschwungenem Dach. tor: [(Seite, Lage 0..1, Breite, Hoehe)] bleibt frei; halle: Seiten mit vorgestellter
    Saeulenreihe; treppen: Seiten mit Freitreppe. -> Hoehe der Traufe"""
    f=stil.A; S=B.S; W=seiten_(x,y,lx,ly); zt=z+sockel; zo=z+h; dachh=dachh or min(lx,ly)*.34; L=lambda s:ly if s in'xX' else lx; frei=lambda s,a,b:not any(t[0]==s and a<t[1]+t[2]/L(s)/2 and b>t[1]-t[2]/L(s)/2 for t in tor); fs=lambda s,a,b,z0,z1,st,**k:S.append(wandteil(*auf_(W[s][0],W[s][1],a,b),z0,z1,st,W[s][2],**k)); u=(2.6+h*.05 if f!='P' else 2.0) if ueber is None else ueber
    # Sockel: Stein mit Balustrade
    if sockel>.6:
        S+=q_(x,y,z,lx+3.6,ly+3.6,sockel,W_('sockel')); 
        if sockel>1.2:
            for s,(p,q,o) in seiten_(x,y,lx+3.1,ly+3.1).items():
                a=[t for t in tor if t[0]==s]; w=[(0,1)] if not a and s not in treppen else [(0,max(0,(a[0][1] if a else .5)-(a[0][2]/2+1.5 if a else L(s)*.16)/L(s))),(min(1,(a[0][1] if a else .5)+(a[0][2]/2+1.5 if a else L(s)*.16)/L(s)),1)]
                for e,g in w: (S.extend(gelaender([tuple(t) for t in auf_(p,q,e,g)],zt,1.4)) if g-e>.08 else None)
            for s in treppen: p,_=auf_(*seiten_(x,y,lx+3.6,ly+3.6)[s][:2],.5,1); S+=treppe(p[0],p[1],L(s)*.30,zt,max(3,int(sockel/.5)),W[s][2])
    k=min(1.4,h*.08) if f=='P' else 0
    if f=='P':
        for s,(p,q,o) in W.items():
            a,t=rechts_(o); p_,q__=c((*p,0.)),c((*q,0.)); S.append(viereck(p_+(0,0,zt),q__+(0,0,zt),q__-a*k-t*k+(0,0,zo),p_-a*k+t*k+(0,0,zo),'sand',(*o,.1),glatt=False,platten=5))
    else:
        S+=q_(x,y,zt,lx,ly,h-sockel,W_('wand'),'xXyY',**({'farbe':(146,134,110)} if f=='I' else {}))
        if f in'CI': S+=q_(x,y,zt,lx+.5,ly+.5,1.0,'stein','xXyYZ')
    for s,(p,q,o) in W.items():
        a,t=rechts_(o); n=max(2,round(L(s)/6.4)); hs=(h-sockel)
        for i in range(n+1):
            m=c((*auf_(p,q,min(max(i/n,.012),.988),1)[0],0.))
            if frei(s,i/n-.02,i/n+.02):
                if f=='P': S+=[viereck(m+a*1.1-t*.5+(0,0,zt),m+a*1.1+t*.5+(0,0,zt),m-a*(k-.45)+t*.5+(0,0,zo),m-a*(k-.45)-t*.5+(0,0,zo),'grau',(*o,.2),glatt=False,platten=3)]+[viereck(m+a*1.1+t*v*.5+(0,0,zt),m-a*.1+t*v*.5+(0,0,zt),m-a*k+t*v*.5+(0,0,zo),m-a*(k-.45)+t*v*.5+(0,0,zo),'orange',tuple(t*v),glatt=False,dichte=.7) for v in(1,-1)]
                else: S+=saeule(*(m+a*(.8 if s not in halle else 2.6))[:2],zt if s not in halle else (z if sockel<.6 else zt),hs,.62 if f!='N' else .72)
        if s in fenster and hs>4:
            for i in range(n):
                e,g=(i+.17)/n,(i+.83)/n
                if frei(s,e,g):
                    for j in range(stock):
                        zz=zt+1.3+(hs-1.8)*j/stock; hh=(hs-2.9)/stock-.4
                        if f=='P': v=(zz+hh/2-zt)/hs*k; (pp,qq)=auf_(p,q,e+.03/n*2,g-.03/n*2); S.append(viereck(*(c((*r,zz+w))-a*(v-.2) for r,w in((pp,hh*.25),(qq,hh*.25),(qq,hh),(pp,hh))),'gitterfenster',tuple(o)+(0,),glatt=False,n=3)); S+=kiste((c((*pp,0.))+c((*qq,0.)))/2-a*(v-.3)+(0,0,zz+hh+.25),(1.1,np.linalg.norm(qq-pp)+.6,.35),'orange',math.degrees(math.atan2(a[1],a[0])),seiten='XyYZz')
                        else: fs(s,e,g,zz,zz+hh,'gitterfenster',n=2,vor=.1); fs(s,e-.03/n,g+.03/n,zz-.35,zz,'gold' if f=='C' else 'holz' if f=='I' else 'warn' if j==0 else 'grau',vor=.22,dichte=.8)
        fs(s,0,1,zo-1.5,zo-.2,'zierband',vor=.24-k)
        S+=konsolen(*auf_(p,q,.03,.97),zo-1.0,o) if hs>5 else []
        if f=='I' and s in fenster and min(lx,ly)>14 and z<1 and s not in treppen:
            for e,g in((0,.34),(.66,1)):
                if frei(s,e,g): r,w=auf_(p,q,e,g); S+=saecke_([tuple(r+c(o)*2.6),tuple(w+c(o)*2.6)],.3,2.2,1.5)
    if form_=='sattel': S+=sattel(x,y,lx,ly,zo,dachh,ueber=u*.6,auf=auf*.6)
    elif form_=='walm': S+=dach(x,y,lx+2*u,ly+2*u,zo-.1,dachh,auf=auf)
    else: S+=flach_(x-lx/2,y-ly/2,x+lx/2,y+ly/2,zo,'betond')
    if wand and z<1: B.wand.append((x,y,lx,ly,zt,h-sockel,tuple(tor),k))
    return zo
def palast(B,x,y,lx,ly,h,h2=7.,dachh=None,stern_=True,**k):
    """doppelstoeckiges Walmdach: unterer Dachkranz, Obergeschoss, Hauptdach mit Stern"""
    f=stil.A; u=dict(k); zo=haus(B,x,y,lx,ly,h,dachh=min(lx,ly)*.22,**u); a,b=lx*.66,ly*.66; z1=zo+min(lx,ly)*.055; zz=haus(B,x,y,a,b,h2,z1,dachh=dachh or min(a,b)*.42,auf=2.2,sockel=.5,wand=False); dh=dachh or min(a,b)*.42
    if stern_: B.S+=[dreh((x,y,zz+dh),(0,0,1),[(0,1.0),(1.2,.8),(1.3,.35),(3.0,.3)],'gold',8,niet=0)]+grossstern(x,y,zz+dh+4.6,2.3)
    return zz+dh
def grossstern(x,y,z,r,aus=(1,0)):
    """plastischer roter Stern mit Goldrand auf einer Spitze"""
    a,t=rechts_(aus); S=[]; P=[c((x,y,z))+(t*math.sin(i*math.pi/5)+c((0,0,math.cos(i*math.pi/5))))*r*(1 if i%2==0 else .42) for i in range(11)]
    for v in(1,-1):
        for i in range(10): S.append(Stueck([[P[i],P[i+1]],[c((x,y,z))+a*v*r*.26]*2],'rot' if i%2==0 else 'gold',('dir',*(a*v)),glatt=False,niet=0,dichte=1.0))
    return S
def torflaeche(B,x,y,b,h,aus=(1,0),st='tuer',rahmen=True,loewen=False,text=None):
    """Tor mit rotem Rahmen, Vordach und Laternen, Mitte unten (x,y)"""
    a,t=rechts_(aus); f=stil.A; p=c((x,y,.3)); d=math.degrees(math.atan2(a[1],a[0]))
    if st: B.S.append(viereck(p-t*b/2,p+t*b/2,p+t*b/2+(0,0,h),p-t*b/2+(0,0,h),st,tuple(a),glatt=False,dichte=1.2))
    if rahmen:
        for v in(1,-1): B.S+=kiste(p+t*v*(b/2+.6)+(0,0,h/2),(1.6,1.2,h),{'C':'rotwand','P':'orange','I':'holzrot','N':'warn'}[f],d)
        B.S+=kiste(p+(0,0,h+.7),(2.0,b+3.0,1.5),'zierband',d)
        if text: B.S+=spruch(*(p+a*1.15+(0,0,h+2.4)),min(b*.8,len(text)*2.4),2.0,text,aus)
        if f!='P': B.S+=[q for v in(1,-1) for q in laterne(*(p+a*1.9+t*v*(b/2-.2)+(0,0,h-1.6)),.85)]
        else: B.S+=[q for v in(1,-1) for q in kiste(p+a*1.2+t*v*b*.3+(0,0,h+.2),(.5,1.4,.5),'leuchte',d,seiten='Xz')]
        B.licht.append((x+a[0]*5,y+a[1]*5,.5,b*.7,(255,110,60) if f in'CI' else WARM if f=='P' else (190,220,255)))
    if loewen: B.S+=[q for v in(1,-1) for q in loewe(*(p+a*3.5+t*v*(b/2+3.0))[:2],aus,1.15)]
def bogen(B,x,y,b,h,ax='x',text='为人民服务'):
    """Paifang: Prunktor mit drei Daechern ueber der Einfahrt"""
    f=stil.A; w=(lambda u,v,z:(x+u,y+v,z)) if ax=='x' else (lambda u,v,z:(x+v,y+u,z)); g=(lambda u,v:(u,v)) if ax=='x' else (lambda u,v:(v,u)); S=B.S; aus=(1,0) if ax=='x' else (0,1); ps=lambda p,hh,r:(q_(p[0],p[1],.3,2.4,2.4,1.8,W_('sockel'))+saeule(p[0],p[1],2.1,hh-1.8,r) if f!='P' else q_(p[0],p[1],.3,2.6,2.6,1.6,'warn')+q_(p[0],p[1],1.9,1.8,1.8,hh-1.6,'graugruen',platten=3))
    for v in(1,-1):
        for q,hh in((b/2+1.2,h),(b/2+6.2,h*.76)): S+=ps(w(0,v*q,0),hh,.85)
        S+=kiste(w(0,v*(b/2+3.7),h*.66),(*g(.9,5),1.8),'zierband')+kiste(w(0,v*(b/2+3.7),h*.48),(*g(.7,4.2),1.6),'drache')+dach(*w(0,v*(b/2+4.0),0)[:2],*g(4.4,8.6),h*.78,2.0,auf=1.1,grat=.19)
    S+=kiste(w(0,0,h*.74),(*g(1.0,b+3),1.2),'zierband')+kiste(w(0,0,h*.90),(*g(.8,b+2),2.2),'rotwand' if f!='P' else 'sand')+dach(*w(0,0,0)[:2],*g(5.8,b+7),h+.4,3.0,auf=1.8)
    for u in(1,-1): S+=spruch(*w(u*.6,0,h*.90),min(b*.8,len(text)*2.1),1.9,text,(u,0) if ax=='x' else (0,u))
    if f!='P': S+=[q for v in(1,-1) for q in laterne(*w(0,v*b*.32,h*.74-2.4),.95)]
def banner(B,x,y,z,b,h,aus=(1,0)):
    a,t=rechts_(aus); p=c((x,y,z)); B.S+=[Stueck([[p+t*b*(s-.5)+a*(.12+.22*math.sin(s*7+w*3)*w)-(0,0,h*w) for w in(0,.33,.66,1)] for s in np.linspace(0,1,7)],'banner',('dir',*a)),scheibe(p+a*.42-(0,0,h*.36),a,b*.30,'sternrot',16)]+rohr(p-t*b*.56+a*.1,p+t*b*.56+a*.1,.14,'gold',5)
def teamband(B,x,y,b,z0,z1,aus=(1,0),vor=.25):
    a,t=rechts_(aus); p=c((x,y,0.)); B.S.append(wandteil(tuple((p-t*b/2)[:2]),tuple((p+t*b/2)[:2]),z0,z1,'team',aus,vor=vor))
def hof(B,lx,ly,st='hof',z=.3):
    B.S+=flach_(-lx,-ly,lx,ly,z,st,dichte=.62); s={'C':'marmor','P':'warn','I':'stein','N':'beton'}[stil.A]
    for v in(1,-1): B.S+=q_(0,v*(ly-.35),0,2*lx,.7,.62,s)+q_(v*(lx-.35),0,0,.7,2*ly,.62,s)
def pagode(B,x,y,r,h,n=3,z=.3,ecken=8,spitze=True,sockel=True):
    """Pagode mit n Geschossen"""
    f=stil.A; S=B.S; hh=h/(n+.35); S+=vieleck(x,y,r*1.25,z,z+1.2,W_('sockel'),ecken,oben=W_('sockel')) if sockel else []; zz=z+1.2
    for i in range(n):
        q=r*(1-.17*i); H=hh-(1.2 if i==0 else 0); st={'C':'rotwand','P':'graugruen','I':'backstein','N':'weiss'}[f]; S+=vieleck(x,y,q*.82,zz,zz+H,st,ecken,**({'farbe':(150,138,114)} if f=='I' else {})); w=[math.radians(360/ecken*(j+.5)) for j in range(ecken)]
        for j,a in enumerate(w): S+=[dreh((x+q*.86*math.cos(a),y+q*.86*math.sin(a),zz),(0,0,1),[(0,.3),(H,.3)],W_('saeule'),6,niet=0,dichte=.7)]; m=a+math.pi/ecken; p=c((x+q*.82*math.cos(math.pi/ecken)*math.cos(m),y+q*.82*math.cos(math.pi/ecken)*math.sin(m))); t=c((-math.sin(m),math.cos(m)))*q*.82*math.sin(math.pi/ecken)*.62; S.append(wandteil(tuple(p-t),tuple(p+t),zz+H*.22,zz+H*.72,'gitterfenster',(math.cos(m),math.sin(m)),vor=.08,n=1))
        zz+=H; S+=zelt(x,y,q*1.32,zz-.15,hh*.36 if i<n-1 else hh*.62,ecken,auf=.9*r/6+.3,spitze=spitze and i==n-1); zz+=hh*.12 if i<n-1 else 0
    return zz+hh*.62
def turm(B,x,y,h,b=6.,z=.3):
    """Wachturm: C Pagode, P Panzerturm mit Dach, I Wachturm der Grossen Mauer, N Kontrollturm mit Ockerdach"""
    f=stil.A; S=B.S
    if f=='C': pagode(B,x,y,b*.62,h,3,z)
    elif f=='P': S+=vieleck(x,y,b*.62,z,z+h*.62,'graugruen',8,b*.5,platten=4)+vieleck(x,y,b*.5,z+h*.62,z+h*.68,'orange',8,b*.74)+vieleck(x,y,b*.74,z+h*.68,z+h*.82,'gitterfenster',8,b*.70,n=2)+zelt(x,y,b*.98,z+h*.82,h*.18,8,auf=.9)
    elif f=='I':
        k=dict(farbe=(146,134,110)); g=b*.5
        for s,(p,q,o) in seiten_(x,y,b*1.12,b*1.12).items(): a,t=rechts_(o); S.append(viereck(c((*p,z)),c((*q,z)),c((*q,z+h*.62))-a*.4-t*.4,c((*p,z+h*.62))-a*.4+t*.4,'backstein',(*o,.1),glatt=False,**k)); m,_=auf_(p,q,.5,1); S+=[wandteil(tuple(c(m)+t[:2]*(v-.6)),tuple(c(m)+t[:2]*(v+.6)),z+h*.36,z+h*.48,'dunkel',o,vor=-.1) for v in((-1.5,1.5) if b>5 else (0,))]
        S+=flach_(x-g,y-g,x+g,y+g,z+h*.62,'stein')+zinnen([(x-g,y-g),(x+g,y-g),(x+g,y+g),(x-g,y+g),(x-g,y-g)],z+h*.62,1.6,.7,schritt=2.,**k); S+=q_(x,y,z+h*.62,b*.62,b*.62,h*.18,'backstein','xXyY',**k)+dach(x,y,b*1.05,b*.95,z+h*.80,h*.18,auf=.9,grat=.2,fig=False)
    else: S+=[dreh((x,y,z),(0,0,1),[(0,b*.55),(1,b*.5),(h*.62,b*.40)],'weiss',14),dreh((x,y,z+h*.62),(0,0,1),[(0,b*.42),(1,b*.62)],'gold',14,niet=0),dreh((x,y,z+h*.62+1),(0,0,1),[(0,b*.62),(h*.16,b*.62)],'fenster',14,fen=1)]+zelt(x,y,b*.95,z+h*.78+1,h*.16,8,auf=.8)+[dreh((x,y,z+h*.30),(0,0,1),[(0,b*.5),(1.6,b*.49)],'warn',14)]
def schornstein(B,x,y,h,r=2.2,z=.3):
    f=stil.A
    if f in'CI': B.S+=vieleck(x,y,r*1.5,z,z+3,W_('sockel'),8,oben=W_('sockel'))+[dreh((x,y,z+3),(0,0,1),[(0,r*1.25),(h*.5,r),(h-3,r*.85)],'backstein',14,farbe=(158,72,52) if f=='C' else (146,132,106)),dreh((x,y,z+h-2.2),(0,0,1),[(0,r*.9),(.3,r*1.15),(1.0,r*1.15),(1.2,r*.9),(2.4,r*.9)],'gold' if f=='C' else 'gruenrot',14,niet=0),scheibe((x,y,z+h),(0,0,1),r*.85,'schwarz',14)]+[dreh((x,y,z+h*q),(0,0,1),[(0,r*1.12),(.8,r*1.12)],'rot',14,niet=0) for q in(.35,.6)]
    elif f=='P':
        B.S+=q_(x,y,z,r*3.2,r*3.2,2.4,'grau')+[dreh((x,y,z+2.4),(0,0,1),[(0,r*1.1),(h*.4,r),(h-2.4,r*.92)],'graugruen',14,platten=4),dreh((x,y,z+h-3),(0,0,1),[(0,r*1.0),(3.2,r*1.0)],'warn',14),scheibe((x,y,z+h),(0,0,1),r*.92,'schwarz',14)]+[dreh((x,y,z+h*q),(0,0,1),[(0,r*1.2),(.5,r*1.2)],'orange',14) for q in(.3,.5,.7)]
        for a in(45,135,225,315): q=math.radians(a); d=c((math.cos(q),math.sin(q),0)); B.S+=rohr(c((x,y,z))+d*r*2.6,c((x,y,z+h*.5))+d*r*1.1,.16,'stahl',4)
    else: B.S+=[dreh((x,y,z),(0,0,1),[(0,r*1.5),(1.5,r*1.4),(1.6,r),(h,r*.8)],'weiss',16)]+[dreh((x,y,z+h*q),(0,0,1),[(0,r*1.04),(h*.10,r*1.0)],'rot',16,niet=0) for q in(.62,.82)]+[scheibe((x,y,z+h-.02),(0,0,1),r*.8,'schwarz',14)]
def kuehlturm(B,x,y,r,h,z=.3):
    p=[(0,r),(h*.12,r*.92),(h*.35,r*.74),(h*.62,r*.62),(h*.82,r*.62),(h,r*.68)]; f=stil.A; st=dict(C='beton',P='well',I='backstein',N='weiss')[f]; pr=lambda q:np.interp(q*h,[a for a,_ in p],[b for _,b in p])
    B.S+=[dreh((x,y,z+h*.10),(0,0,1),[(a*.9,b) for a,b in p],st,22,**({'farbe':(118,126,128)} if st=='well' else {})),dreh((x,y,z+h),(0,0,1),[(-1.3,r*.70),(.15,r*.73),(.15,r*.60)],dict(C='gold',P='orange',I='rot',N='warn')[f],22,niet=0),dreh((x,y,z+h),(0,0,1),[(0,r*.60),(-h*.25,r*.56)],'betond',20,ref='innen'),scheibe((x,y,z+h*.76),(0,0,1),r*.6,'wasser' if f=='N' else 'dunkel',16)]
    B.S+=[dreh((x,y,z+h*.10+q*h*.9),(0,0,1),[(0,pr(q)*1.03),(h*.045,pr(q+.05)*1.03)],dict(C='rot',P='orange',I='rot',N='gold')[f],22,niet=0) for q in(.30,.72)]
    for v in(0,120,240): a=math.radians(v+10); R=pr(.52)*1.03+.1; B.S+=[scheibe((x+R*math.cos(a),y+R*math.sin(a),z+h*.57),(math.cos(a),math.sin(a),.05),r*.30,'sternrot' if f!='N' else 'strahlen',18)]
    for i in range(12): a=2*math.pi*i/12; B.S+=rohr((x+r*1.06*math.cos(a),y+r*1.06*math.sin(a),z),(x+r*.97*math.cos(a+.26),y+r*.97*math.sin(a+.26),z+h*.13),.28,W_('sockel'),5,enden=False)
    B.S+=[dreh((x,y,z),(0,0,1),[(0,r*1.15),(.8,r*1.15),(.8,r*.5)],W_('sockel'),22),scheibe((x,y,z+.5),(0,0,1),r*1.0,'wasser',20,dichte=.6)]
def tank_(B,x,y,r,h,z=.3,st=None):
    st=st or dict(C='rot',P='grau',I='oliv',N='hell')[stil.A]; B.S+=[dreh((x,y,z),(0,0,1),[(0,r*1.05),(.5,r*1.05),(.5,r),(h,r)],st,16,tarn=0),dreh((x,y,z+h),(0,0,1),[(0,r*1.03),(.3,r*1.03),(r*.30,r*.7),(r*.42,.05)],st,16,tarn=0),dreh((x,y,z+h*.55),(0,0,1),[(0,r*1.02),(h*.14,r*1.02)],'team',16)]+[t for v in(.4,-.4) for t in rohr((x+r*1.1,y+v,z),(x+r*1.1,y+v,z+h+.6),.09,'stahl',4)]+[t for q in np.arange(1,h,1.2) for t in rohr((x+r*1.1,y-.4,z+q),(x+r*1.1,y+.4,z+q),.06,'stahl',3,enden=False)]
def leitung(B,P,r=.5,st='stahl'):
    for a,b in zip(P,P[1:]):
        B.S+=rohr(a,b,r,st,8,niet=0,tarn=0); d=c(b,float)-c(a,float); L=np.linalg.norm(d); B.S+=[dreh(c(a)+d/L*t,d,[(0,r*1.35),(.35,r*1.35)],'grau',8,niet=0,dichte=.7) for t in np.arange(3,L-1,5)]
    for p in P[1:-1]: B.S+=[dreh(c(p)-(0,0,r*1.1),(0,0,1),[(0,r*.7),(r*.4,r*1.15),(r*1.1,r*1.32),(r*1.8,r*1.15),(r*2.2,r*.7)],'grau',8,niet=0,dichte=.7)]+(rohr((p[0],p[1],.3),(p[0],p[1],p[2]-r),.22,'dunkel',5,enden=False) if p[2]>2 else [])
def kisten(B,x,y,n=5,z=.3,seed=1,r=5):
    q=np.random.default_rng(seed); st=dict(C='holzrot',P='grau',I='holz',N='hell')[stil.A]
    for i in range(n):
        a,b=q.uniform(-r,r,2); g=q.uniform(1.6,2.8); w=q.uniform(-20,20); B.S+=kiste((x+a,y+b,z+g*.4),(g*1.3,g,g*.8),'munition' if i%3==1 else st,w,seiten='xXyYZ',dichte=.8)
        if i%2: B.S+=kiste((x+a,y+b,z+g*1.1),(g*.9,g*.8,g*.6),st,w+15,seiten='xXyYZ',dichte=.8)
    for i in range(n//2+1): a,b=q.uniform(-r,r,2); B.S+=[dreh((x+a,y+b,z),(0,0,1),[(0,.72),(.9,.76),(1.0,.72),(1.8,.76),(1.95,.70)],dict(C='rot',P='orange',I='oliv',N='urantank')[stil.A],10,niet=0),scheibe((x+a,y+b,z+1.9),(0,0,1),.7,'grau',10,niet=0)]
def reaktor(B,x,y,r,h,z=.3):
    """Reaktorgebaeude; C Himmelstempel, P Druckkessel mit Dachkranz, I Rundturm der Mauer, N weisse Kuppel"""
    f=stil.A; S=B.S; z1=z+h
    if f=='C': S+=vieleck(x,y,r*1.2,z,z+1.6,'marmor',12,oben='marmor')+gelaender([(x+r*1.14*math.cos(q),y+r*1.14*math.sin(q)) for q in np.linspace(0,2*math.pi,13)],z+1.6,1.3)+[dreh((x,y,z+1.6),(0,0,1),[(0,r*.9),(h-1.6,r*.9)],'rotwand',24)]+[t for i in range(12) for t in saeule(x+r*.97*math.cos(i*math.pi/6),y+r*.97*math.sin(i*math.pi/6),z+1.6,h-1.6,.45)]+zelt(x,y,r*1.30,z1,r*.30,12,auf=.6,spitze=False)+[dreh((x,y,z1+r*.12),(0,0,1),[(0,r*.70),(2.6,r*.70)],'gitterfenster',24,fen=1)]+zelt(x,y,r*1.0,z1+r*.12+2.6,r*.28,12,auf=.6,spitze=False)+[dreh((x,y,z1+r*.24+2.6),(0,0,1),[(0,r*.46),(2.4,r*.46)],'gitterfenster',24,fen=1)]+zelt(x,y,r*.74,z1+r*.24+5.0,r*.52,12,auf=.6)
    elif f=='P': S+=vieleck(x,y,r*1.12,z,z1,'sand',10,r*.95,platten=4)+zelt(x,y,r*1.32,z1-.2,r*.30,10,auf=.9,spitze=False)+[dreh((x,y,z1+r*.10),(0,0,1),[(r*.70*math.sin(q),r*.76*math.cos(q)) for q in np.linspace(0,1.5,7)],'graugruen',20,platten=3.5)]+[dreh((x,y,z1+r*.12),(0,0,1),[(0,r*.80),(1.2,r*.78)],'orange',20)]+[t for i in range(5) for t in rohr((x+r*1.35*math.cos(i*1.2566),y+r*1.35*math.sin(i*1.2566),z),(x+r*1.0*math.cos(i*1.2566),y+r*1.0*math.sin(i*1.2566),z1*.9),.4,'grau',6)]
    elif f=='I': S+=[dreh((x,y,z),(0,0,1),[(0,r*1.12),(h,r)],'backstein',22,farbe=(146,134,110)),scheibe((x,y,z1),(0,0,1),r,'stein',22)]+zinnen([(x+r*math.cos(q),y+r*math.sin(q)) for q in np.linspace(0,2*math.pi,13)],z1,1.7,.8,schritt=2.2,farbe=(146,134,110))+[dreh((x,y,z1),(0,0,1),[(0,r*.62),(3,r*.62)],'gitterfenster',20,fen=1)]+zelt(x,y,r*.98,z1+3,r*.62,8,auf=.9)
    else: S+=[dreh((x,y,z),(0,0,1),[(0,r*1.12),(1.2,r*1.12),(1.2,r),(h,r)],'weiss',26),dreh((x,y,z1),(0,0,1),[(r*.78*math.sin(q),r*math.cos(q)) for q in np.linspace(0,1.5,8)],'hell',26,platten=3),dreh((x,y,z1-1.4),(0,0,1),[(0,r*1.05),(1.6,r*1.05),(1.6,r*.98)],'warn',26),dreh((x,y,z+h*.42),(0,0,1),[(0,r*1.02),(1.5,r*1.02)],'uran',26)]+[t for i in range(8) for t in kiste((x+r*1.02*math.cos(i*math.pi/4),y+r*1.02*math.sin(i*math.pi/4),z+h/2),(1.2,1.6,h),'beton',i*45,seiten='XyYZ')]+zelt(x,y,r*1.28,z1-.6,r*.18,16,auf=.4,spitze=False)+leucht((x,y,z1+r*.72),2.6,r*.16)
def wende(S,o,g):
    """dreht fertige Stuecke um die Hochachse durch o"""
    q=math.radians(g); M=c([[math.cos(q),-math.sin(q),0],[math.sin(q),math.cos(q),0],[0,0,1]]); o=c(o,float)
    for s in S: s.P=(s.P-o)@M.T+o; s.N=s.N@M.T
    return S
def zyl(x,y,r,z0,z1,st,n=20,r1=None,oben=None,**k): return [dreh((x,y,z0),(0,0,1),[(0,r),(z1-z0,r if r1 is None else r1)],st,n,**k)]+([scheibe((x,y,z1),(0,0,1),r if r1 is None else r1,oben,n)] if oben else [])
def kuppel(x,y,r,z,h,st,n=24,**k): return [dreh((x,y,z),(0,0,1),[(h*math.sin(q),max(.03,r*math.cos(q))) for q in np.linspace(0,math.pi/2,8)],st,n,**k)]
def kugel(x,y,z,r,st,n=20,**k): return [dreh((x,y,z),(0,0,1),[(r*math.sin(q),max(.03,r*math.cos(q))) for q in np.linspace(-math.pi/2,math.pi/2,13)],st,n,**k)]
def tonne(x,y,lx,ly,z,h,st='well',laengs='x',giebel=None,rippe=None,n=12,**k):
    """Tonnendach; Achse laengs; z = Fuss"""
    a=np.linspace(0,math.pi,n+1); w=(lambda u,v,z_:(x+u,y+v,z_)) if laengs=='x' else (lambda u,v,z_:(x+v,y+u,z_)); L,B_=(lx,ly) if laengs=='x' else (ly,lx); p=lambda u,q,e=0.:w(u*L/2,math.cos(q)*(B_/2+e),z+math.sin(q)*(h+e)); S=[Stueck([[p(u,q) for u in(-1,0,1)] for q in a],st,(x,y,z-B_),**k)]
    for u in(1,-1):
        e=c(w(u,0,0))-(x,y,0)
        if giebel: S.append(Stueck([[w(u*L/2,math.cos(q)*B_/2,z) for q in a],[p(u,q) for q in a]],giebel,('dir',*e),glatt=False))
    if rippe:
        for u in np.linspace(-1,1,max(3,int(L/8)+1)): S+=[Stueck([[p(u+v/L*2,q,.55) for v in(-.6,.6)] for q in a],rippe,(x,y,z-B_))]+[Stueck([[p(u+v/L*2,q,e) for e in(0,.55)] for q in a],rippe,('dir',*(c(w(v,0,0))-(x,y,0))),dichte=.6) for v in(-.6,.6)]
    return S
def shed(x,y,lx,ly,z,h,n):
    """Sheddach mit geschwungenen Blechen; steile Seite verglast (nach +y)"""
    S=[]; d=ly/n; T=np.linspace(0,1,5); g=lambda t:z+h*(.45*t+.55*t*t)
    for i in range(n):
        y0=y-ly/2+i*d; y1=y0+d; S.append(Stueck([[(x+u*(lx/2+1),y0+t*d*.84,g(t)) for u in(-1,-.5,0,.5,1)] for t in T],'well',('dir',0,-h,d),glatt=False)); S.append(viereck((x+lx/2,y1,z),(x-lx/2,y1,z),(x-lx/2,y1-d*.16,z+h),(x+lx/2,y1-d*.16,z+h),'gitterfenster',(0,1,.2),glatt=False,n=max(3,int(lx/3))))
        for u in(1,-1): S.append(Stueck([[(x+u*lx/2,y0+t*d*.84,z) for t in T]+[(x+u*lx/2,y1,z)],[(x+u*lx/2,y0+t*d*.84,g(t)) for t in T]+[(x+u*lx/2,y1,z+.01)]],'graugruen',('dir',u,0,0),glatt=False)); S+=[dreh((x+u*(lx/2+1),y1-d*.16,z+h),(u,0,1.2),[(0,.45),(.9,.35),(1.9,.04)],'orange',6)]
        S+=rohr((x-lx/2-1,y1-d*.16,z+h),(x+lx/2+1,y1-d*.16,z+h),.38,'orange',6)
    return S
def halle(B,x0,x1,y,by,h,tb,th,form_,dachh=None,text=None,wand=True,ueber=2.2,W=None):
    """Halle mit offenem Tor nach +x, innen Boden und dunkle Waende. form_: walm sattel shed tonne zinnen flach bunker keins"""
    f=stil.A; S=B.S; lx=x1-x0; x=(x0+x1)/2; zo=h+.3; a,b=y-tb/2,y+tb/2; y0,y1=y-by/2,y+by/2; W=W or W_('wand'); k={'farbe':(146,134,110)} if W=='backstein' else {'platten':5} if f=='P' else {}; e=h*.32 if form_=='bunker' else 0
    if e:      # geschuetzter Unterstand: dicke schraege Panzerwaende
        for v,yy in((1,y1),(-1,y0)): S+=[viereck((x0,yy+v*1.5,.3),(x1,yy+v*1.5,.3),(x1,yy-v*e,zo),(x0,yy-v*e,zo),W,(0,v,.5),glatt=False,**k),viereck((x1,yy+v*1.5,.3),(x1,y+v*tb/2,.3),(x1,y+v*tb/2,zo),(x1,yy-v*e,zo),W,(1,0,0),glatt=False,**k)]+[t for xx in np.linspace(x0+2,x1-2,max(2,round(lx/9))) for t in [viereck((xx-.6,yy+v*3,.3),(xx+.6,yy+v*3,.3),(xx+.6,yy-v*(e-.7),zo-.2),(xx-.6,yy-v*(e-.7),zo-.2),'orange' if f=='P' else 'grau',(0,v,.4),glatt=False)]+[viereck((xx+u*.6,yy+v*3,.3),(xx+u*.6,yy+v*1.4,.3),(xx+u*.6,yy-v*e,zo-.2),(xx+u*.6,yy-v*(e-.7),zo-.2),'grau',(u,0,0),glatt=False,dichte=.6) for u in(1,-1)]]
        S+=[viereck((x0,y0-1.5,.3),(x0,y1+1.5,.3),(x0,y1-e,zo),(x0,y0+e,zo),W,(-1,0,0),glatt=False,**k),viereck((x1,a,th+.3),(x1,b,th+.3),(x1,b,zo),(x1,a,zo),W,(1,0,0),glatt=False,**k),viereck((x0,y0+e,zo),(x1,y0+e,zo),(x1,y1-e,zo),(x0,y1-e,zo),'graugruen',(0,0,1),glatt=False,platten=5)]
    else:
        S+=q_(x,y,.3,lx,by,h,W,'xyY',**k)+q_(x,y,.3,lx+1.2,by+1.2,1.3,W_('sockel'),'xyY')
        for p,q,u,v in((y0,a,.3,zo),(b,y1,.3,zo),(a,b,th+.3,zo)):
            if q-p>.2 and v-u>.2: S.append(viereck((x1,p,u),(x1,q,u),(x1,q,v),(x1,p,v),W,(1,0,0),glatt=False,**k))
        n=max(2,round(lx/7))
        for s,yy in((1,y1),(-1,y0)):
            for i in range(n+1):
                xx=x0+.8+(lx-1.6)*i/n; S+=saeule(xx,yy+s*.7,.3,h,.6) if f=='C' else kiste((xx,yy+s*.5,h/2+.3),(1.0,1.2,h),{'P':'grau','I':'stein','N':'beton'}[f])
                if i<n and h>8 and f!='I': S.append(wandteil(*(((xx+(lx-1.6)/n*(.2 if s<0 else .8)),yy),((xx+(lx-1.6)/n*(.8 if s<0 else .2)),yy)),h*.40,h*.76,'gitterfenster',(0,s),vor=.1,n=2))
            if form_ in('walm','sattel'): S.append(wandteil(*(((x0,yy),(x1,yy)) if s<0 else ((x1,yy),(x0,yy))),zo-1.5,zo-.1,'zierband',(0,s),vor=.2))
    inn='backstein' if f in'CI' else 'graugruen' if f=='P' else 'hell'; S+=[viereck((x0+1,a,.36),(x1,a,.36),(x1,b,.36),(x0+1,b,.36),'strasse' if f in'PN' else 'hof',(0,0,1),dichte=.6),viereck((x0+1,a,.3),(x0+1,b,.3),(x0+1,b,th+.3),(x0+1,a,th+.3),inn,(1,0,0),glatt=False,dichte=.6),viereck((x0+1,a,th+.3),(x1,a,th+.3),(x1,b,th+.3),(x0+1,b,th+.3),'dunkel',(0,0,-1),dichte=.4)]+[viereck((x0+1,q,.3),(x1,q,.3),(x1,q,th+.3),(x0+1,q,th+.3),inn,(0,v,0),glatt=False,dichte=.6) for q,v in((a,1),(b,-1))]
    torflaeche(B,x1,y,tb,th,(1,0),st=None,text=text); d=dachh or min(lx,by)*.28
    if form_=='walm': S+=dach(x,y,lx+2*ueber,by+2*ueber,zo-.1,d)
    elif form_=='sattel': S+=sattel(x,y,lx,by,zo,d,ueber=ueber*.7)
    elif form_=='shed': S+=shed(x,y,lx,by,zo,min(d,5.),max(2,round(by/11)))
    elif form_=='tonne': S+=tonne(x,y,lx,by,zo,d,'weiss' if f=='N' else 'well','x','fenster' if f=='N' else W,'gold' if f=='N' else 'grau')
    elif form_=='zinnen': S+=flach_(x0,y0,x1,y1,zo,'stein')+zinnen([(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0)],zo,2.3,1.1,schritt=3.0,**(dict(farbe=(146,134,110)) if f=='I' else {}))
    elif form_=='flach': S+=flach_(x0,y0,x1,y1,zo,'betond')+[t for v in(1,-1) for t in q_(x,y+v*(by/2-.4),zo-.3,lx,1,1.1,W_('kante'))]
    if wand and not e: B.wand.append((x,y,lx,by,.3,h,(('X',.5,tb,th),),0))
    return zo+d
def ringbau(x,y,R,r,z,h,st,dh,ueber=2.,luecke=None,n=32,innen=None,tile=None,**k):
    """Ringhaus: Aussen- und Innenwand, Ringdach mit First; luecke=(Winkel0,Winkel1) offen"""
    a0,a1=luecke or(0,360); a1=a0-0 if 0 else a1; q=np.radians(np.linspace(a1,a0+360,n+1)) if luecke else np.radians(np.linspace(0,360,n+1)); m=(R+r)/2; P=lambda e,zz:[(x+e*math.cos(w),y+e*math.sin(w),zz) for w in q]; S=[]; t=tile or W_('dach'); o=(x,y,z)
    S+=[Stueck([P(R,z),P(R,z+h)],st,(x,y,z+h/2),glatt=True,**k),Stueck([P(r,z),P(r,z+h)],innen or W_('saeule'),('gegen',x,y,z+h/2))]
    for e,s in((R,1),(r,-1)): S+=[Stueck([[(x+(e+s*ueber*(1-t_)+(m-e)*t_)*math.cos(w),y+(e+s*ueber*(1-t_)+(m-e)*t_)*math.sin(w),z+h-.6*(1-t_)+dh*(.4*t_+.6*t_*t_)) for w in q] for t_ in(0,.3,.65,1)],t,('dir',0,0,1)),Stueck([P(e+s*ueber,z+h-1.2),P(e+s*ueber,z+h-.6)],'zierband',(x,y,z+h) if s>0 else ('gegen',x,y,z+h),dichte=.9),Stueck([P(e+s*ueber,z+h-1.2),P(e,z+h-.6)],W_('unten'),('dir',0,0,-1),dichte=.4)]
    F=P(m,z+h+dh+.2); S+=[t for p,w in zip(F,F[1:]) for t in rohr(p,w,.5,W_('first'),6,enden=False,niet=0)]
    if luecke:
        for w,s in((q[0],-1),(q[-1],1)): d=c((math.cos(w),math.sin(w),0)); e=c((-math.sin(w),math.cos(w),0))*s; p=c((x,y,0)); S.append(viereck(p+d*r+(0,0,z),p+d*R+(0,0,z),p+d*R+(0,0,z+h),p+d*r+(0,0,z+h),st,tuple(e),glatt=False,**k)); S.append(viereck(p+d*r+(0,0,z+h),p+d*R+(0,0,z+h),p+d*(m+.1)+(0,0,z+h+dh),p+d*(m-.1)+(0,0,z+h+dh),W_('unten'),tuple(e),glatt=False))
    return S
def bastion(x,y,lx,ly,z,h,n,st=None,oben='graugruen',**k):
    """Baukoerper mit abgeschraegten Ecken und schraegen Waenden (n = Neigung nach innen)"""
    st=st or W_('wand'); f_=min(lx,ly)*.2; P=lambda e,zz:[(x+a*(lx/2-e)-(a*f_ if t else 0),y+b*(ly/2-e)-(0 if t else b*f_),zz) for a,b,t in((1,-1,0),(1,1,0),(1,1,1),(-1,1,1),(-1,1,0),(-1,-1,0),(-1,-1,1),(1,-1,1))]; U,O=P(0,z),P(n,z+h); S=[viereck(U[i],U[(i+1)%8],O[(i+1)%8],O[i],st,((U[i][0]+U[(i+1)%8][0])/2-x,(U[i][1]+U[(i+1)%8][1])/2-y,.1),glatt=False,**k) for i in range(8)]; m=(x,y,z+h); return S+[Stueck([[*O,O[0]],[m]*9],oben,('dir',0,0,1),glatt=False,uv=('x','y'))]
def geschuetzkuppel(x,y,z,r,aus=(1,0),rohre=2,st='graugruen'):
    a,t=rechts_(aus); o=c((x,y,z)); S=zyl(x,y,r*1.1,z,z+r*.22,'orange' if stil.A=='P' else 'grau',20)+kuppel(x,y,r,z+r*.22,r*.72,st,20,platten=2.5); 
    for v in np.linspace(-1,1,rohre)*r*.32 if rohre>1 else(0,): p=o+t*v+(0,0,r*.50); S+=rohr(p+a*r*.6,p+a*r*1.25,r*.13,'grau',10)+rohr(p+a*r*1.2,p+a*r*2.5,r*.075,'lauf',10)+[dreh(p+a*r*2.35,a,[(0,r*.11),(r*.22,r*.11)],'dunkel',10)]
    return S+luke(x-a[0]*r*.2,y-a[1]*r*.2,z+r*.93,r*.22)
def kran(x,y,z,h,l,aus=(1,0),st=None):
    """Turmkran"""
    st=st or('orange' if stil.A=='P' else 'gold'); a,t=rechts_(aus); S=mast(x,y,z,h,1.6,st); p=c((x,y,z+h)); S+=kiste(p+(0,0,1),(3,3,2.2),'fenster',math.degrees(math.atan2(a[1],a[0]))); q=p+(0,0,2.6)
    for v in(-.7,.7): S+=rohr(q-a*l*.35+t*v,q+a*l+t*v,.2,st,5)
    S+=rohr(q+(0,0,2.4),q+a*l*.95+(0,0,.5),.18,st,5)+[u for i in range(int(l/2.4)) for u in rohr(q+a*2.4*i+t*(-.7 if i%2 else .7),q+a*2.4*(i+1)+t*(.7 if i%2 else -.7),.1,st,4,enden=False)]+rohr(q,q+(0,0,5),.3,st,5)+rohr(q+(0,0,5),q+a*l*.7+(0,0,.6),.07,'schwarz',4)+rohr(q+(0,0,5),q-a*l*.33,.07,'schwarz',4)+kiste(q-a*l*.32,(3,2.4,2.4),'beton',math.degrees(math.atan2(a[1],a[0])))+rohr(q+a*l*.75,q+a*l*.75-(0,0,h*.4),.07,'schwarz',4)+kiste(q+a*l*.75-(0,0,h*.4),(1.4,1.4,1.4),'warn'); return S
def mast(x,y,z,h,b,st=None,r1=None):
    """Gittermast, b = halbe Breite unten"""
    st=st or 'stahl'; b1=b if r1 is None else r1; S=[]; n=max(2,round(h/(b+b1)/1.1)); E=[(1,1),(-1,1),(-1,-1),(1,-1)]; p=lambda i,j:c((x+E[j%4][0]*(b+(b1-b)*i/n),y+E[j%4][1]*(b+(b1-b)*i/n),z+h*i/n))
    for j in range(4):
        S+=rohr(p(0,j),p(n,j),.24,st,5)
        for i in range(n): S+=rohr(p(i,j+i%2),p(i+1,j+1-i%2),.12,st,4,enden=False)+(rohr(p(i,j),p(i,j+1),.12,st,4,enden=False) if i else [])
    return S
def band_(a,b,g=2.6,st='well'):
    """Foerderbruecke von a nach b auf Stuetzen"""
    a,b=c(a,float),c(b,float); d=b-a; L=np.linalg.norm(d); w=math.degrees(math.atan2(d[1],d[0])); nz=-math.degrees(math.asin(d[2]/L)); S=kiste((a+b)/2,(L,g,g),st,w,nz)+kiste((a+b)/2+(0,0,g*.05),(L*.96,g+.12,g*.35),'gitterfenster',w,nz,seiten='yY',n=max(3,int(L/3)))
    for t in np.arange(.15,.99,.27): p=a+d*t; S+=[u for v in(1,-1) for u in rohr((p[0]-d[1]/L*v*2,p[1]+d[0]/L*v*2,.3),(p[0]-d[1]/L*v,p[1]+d[0]/L*v,p[2]-g*.4),.26,'stahl',5)] if p[2]>3 else []
    return S
def windrad(x,y,z,h,r,aus=(1,0),w0=20):
    a,t=rechts_(aus); S=[dreh((x,y,z),(0,0,1),[(0,1.5),(h,.75)],'weiss',12)]; p=c((x,y,z+h)); S+=kiste(p,(4,1.7,1.8),'weiss',math.degrees(math.atan2(a[1],a[0])))+[dreh(p+a*1.8,a,[(0,.95),(.9,.8),(1.5,.05)],'rot',10)]
    for i in range(3): q=math.radians(w0+120*i); d=t*math.sin(q)+c((0,0,math.cos(q))); e=np.cross(a,d); o=p+a*2.3; S+=[Stueck([[o+d*r*s+e*b*v for v in(-1,1)] for s,b in((.05,.35),(.2,.8),(.55,.6),(.98,.2))],st,('dir',*(a*v_))) for v_,st in((1,'weiss'),(-1,'grau'))]
    return S
def windrad_(B,nr,x,y,z,h,r,aus=(1,0),w0=20,runden=1,b=120):
    """grosses Windrad mit gemauertem Fuss; der Laeufer dreht sich (eigenes Teil W<nr>, runden Drittelumdrehungen in b Bildern)"""
    S=windrad(x,y,z,h,r,aus,w0); a,t=rechts_(aus); p=c((x,y,z+h)); L=S[-6:]; k=r/12
    N=[dreh(p+a*1.7,a,[(0,1.5*k),(1.2,1.35*k),(2.6,.06)],'rot',14),dreh(p+a*1.2,a,[(0,1.2*k),(.6,1.5*k)],'gold',14)]
    B.S+=S[:-7]+kiste(p-a*.8,(6.2*k,2.5*k,2.7*k),'weiss',math.degrees(math.atan2(a[1],a[0])))+[dreh((x,y,z),(0,0,1),[(0,3.6*k),(h*.10,2.9*k)],'backstein',16,**W0_),dreh((x,y,z+h*.10),(0,0,1),[(0,3.3*k),(.8,3.3*k),(1.0,1.6*k)],'gold',16)]
    kn=f'LAUF0{nr}'; an=[s for s in L+N]
    for s in an: s.knochen=kn
    B.teile[f'W{nr}']=dict(S=an,knochen={kn:(tuple(p),None)},anim={'A':(b,{kn:[('Q',[tuple(math.sin(w/2)*float(v) for v in a)+(math.cos(w/2),) for w in(2*math.pi/3*runden*i/(b-1) for i in range(b))])]})})
W0_=dict(farbe=(146,134,110))
def hochofen(B,x,y,h,r):
    """Hochofen mit Schraegaufzug, Winderhitzern und Glut"""
    S=B.S; S+=zyl(x,y,r*1.5,.3,3,'beton',16,oben='beton')+[dreh((x,y,3),(0,0,1),[(0,r*1.05),(h*.12,r*1.1),(h*.30,r*1.22),(h*.62,r*.72),(h*.74,r*.72)],'graugruen',18,platten=3)]+[dreh((x,y,3+h*q),(0,0,1),[(0,r*w*1.05),(.7,r*w*1.05)],'orange',18) for q,w in((.02,1.05),(.30,1.22),(.62,.74))]+zyl(x,y,r*1.15,4.2,5.6,'glut',18)+[dreh((x,y,3+h*.74),(0,0,1),[(0,r*1.3),(.5,r*1.3),(.5,r*.5),(h*.12,r*.5),(h*.18,r*.7),(h*.22,.1)],'grau',16)]+gelaender([(x+r*1.25*math.cos(q),y+r*1.25*math.sin(q)) for q in np.linspace(0,2*math.pi,9)],3.5+h*.74,1.3)
    B.licht.append((x,y,.5,r*3.2,(255,120,40)))
def pferdekopf(x,y,lx,ly,h,z=.3,dh=None,st='backstein',**k):
    """Hofhaus mit gestuften Feuergiebeln (Matouqiang), First entlang x"""
    dh=dh or ly*.32; S=q_(x,y,z,lx,ly,h,st,'xXyY',**k)+q_(x,y,z,lx+.8,ly+.8,1.2,'stein','xXyYZ')+[Stueck([[(x+u,y+v*(ly/2+1.6)*(1-t),z+h-.5*(1-t)+dh*(.45*t+.55*t*t)) for u in np.linspace(-lx/2+.5,lx/2-.5,5)] for t in(0,.3,.65,1)],W_('dach'),('dir',0,v,1)) for v in(1,-1)]+rohr((x-lx/2,y,z+h+dh+.1),(x+lx/2,y,z+h+dh+.1),.5,W_('first'),6)
    for v in(1,-1): S+=[wandteil(*(((x+v*lx/2,y+v*ly/2),(x-v*lx/2,y+v*ly/2))),z+h-1.6,z+h-.4,'zierband',(0,v),vor=.2)]
    for u in(1,-1):
        for i,(b,q) in enumerate(((1.16,.22),(.76,.66),(.36,1.12))): S+=q_(x+u*(lx/2+.2),y,z+h-.2 if i==0 else z+h-.2+dh*(.22 if i==1 else .66),1.5,ly*b,dh*(q if i==0 else q-(.22 if i==1 else .66))+.2,st,'xXyY',**k)+[viereck((x+u*(lx/2+.2)-1.2*w,y-ly*b/2-.6,z+h+dh*q),(x+u*(lx/2+.2)-1.2*w,y+ly*b/2+.6,z+h+dh*q),(x+u*(lx/2+.2),y+ly*b/2+.6,z+h+dh*q+.8),(x+u*(lx/2+.2),y-ly*b/2-.6,z+h+dh*q+.8),W_('dach'),(-w,0,1),glatt=False) for w in(1,-1)]+[dreh((x+u*(lx/2+.2),y+w*(ly*b/2+.4),z+h+dh*q+.4),(0,w,1.1),[(0,.5),(1.5,.05)],W_('first'),5) for w in(1,-1)]
    return S
def traufe(x,y,lx,ly,z,h=3.2,auf=1.8,**k):
    """geschwungener Dachkranz um einen Turmabsatz (das Dach verschwindet im naechsten Absatz)"""
    return dach(x,y,lx,ly,z,h*2.6,auf=auf,laenge=max(lx,ly)*.30,grat=.32,fig=False,**k)
def teambaender(B):
    """Streifen in der Spielerfarbe unter der Traufe aller Hauptwaende"""
    for x,y,lx,ly,z,h,tor,n in B.wand:
        if h<4: continue
        for s,(p,q,o) in seiten_(x,y,lx,ly).items():
            a,b=(.0,1.) if not n else (.24,.76); L=ly if s in'xX' else lx; f=min(1.,.80) if h<9 else .82; zz=z+h*f-.6
            if any(t[0]==s and z+t[3]>zz-.4 for t in tor): continue
            B.S.append(wandteil(*auf_(p,q,a,b),zz,zz+min(1.5,h*.12),'team',o,vor=.34-n*(f+.02)))
