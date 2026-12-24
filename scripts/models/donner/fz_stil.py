"""Fahrzeuge des Generals 'Donner und Blitz': Oberflaechen des Donnergott-Tempels, Packen, Vorschau.

Aus form.py kommt nur das Rechnen (Gitter, Drehkoerper, Packen). Alle Farben, Muster und Bauteile dieses Generals stehen hier und in fz_teile.py.
Achsen: x vorn, y links, z oben. In einem Gitterstueck laeuft x des Bildes entlang der ersten, y entlang der zweiten Gitterrichtung;
bei Scheiben ist x der Halbmesser und y der Winkel."""
import os,sys,math,numpy as np
_h=os.path.dirname(os.path.abspath(__file__))
for _p in('../../renderer/terrainhd','../../renderer/effecthd','../gla_luft','..','.'): sys.path.insert(0,os.path.normpath(os.path.join(_h,_p)))
import form
sys.path.insert(0,_h)
from form import Stueck,dreh,scheibe,viereck,rauschen,raster,packen,netz
w=form.w; c=np.array; pi=math.pi
LACK=(134,24,20); NACHT=(34,48,86); NACHTH=(62,84,132); GOLD=(222,170,62); KUPFER=(196,104,54); BRONZE=(176,128,56); KOBALT=(26,62,150); WEISS=(232,236,240); ZIEGEL=(30,66,134)
# ---------------------------------------------------------------- Muster
_M=c([[int(z) for z in q] for q in('11111110','00000010','01111010','01001010','01011010','01000010','01111110','00000000')])
def leiwen(yy,xx,g):
    """Donnermuster: eckige Spiralen, jede zweite gespiegelt; g = Kachel in Punkten"""
    g=max(6,g); k=(xx//g)%2; a=((xx%g)*8/g).astype(int)%8; b=((yy%g)*8/g).astype(int)%8; return _M[b,np.where(k==1,7-a,a)]>0
def wolken(yy,xx,g):
    """Gluecksswolken: Spiralen mit wehendem Schweif"""
    g=max(12,g); r=(yy//g)%2; u=((xx+r*g*.8)%(g*1.6))/g-.55; v=(yy%g)/g-.5; m=np.zeros(u.shape,bool)
    for a,b,R,s in((0,0,.36,1),(.42,.10,.22,-1),(-.36,.16,.18,1)):
        d=np.hypot(u-a,v-b); q=(d/.13-s*np.arctan2(v-b,u-a)/(2*pi))%1; m|=(d<R)&(q<.42)
    return m|((np.abs(v-.30-.05*np.sin(u*9))<.035)&(u>-.5)&(u<.95))
def strich(X,Y,L,b):
    m=np.zeros(np.broadcast(X,Y).shape,bool)
    for x0,y0,x1,y1 in L: dx,dy=x1-x0,y1-y0; t=np.clip(((X-x0)*dx+(Y-y0)*dy)/(dx*dx+dy*dy),0,1); m|=np.hypot(X-x0-t*dx,Y-y0-t*dy)<b
    return m
LEI=[(.24,.07,.76,.07),(.12,.20,.90,.20),(.12,.20,.07,.36),(.90,.20,.84,.35),(.5,.07,.5,.47),(.23,.30,.38,.31),(.23,.41,.38,.42),(.62,.31,.77,.30),(.62,.42,.77,.41),(.21,.55,.79,.55),(.21,.93,.79,.93),(.21,.55,.21,.93),(.79,.55,.79,.93),(.21,.74,.79,.74),(.5,.55,.5,.93)]
DIAN=[(.5,.03,.5,.84),(.5,.84,.62,.94),(.62,.94,.92,.94),(.92,.94,.92,.80),(.2,.20,.8,.20),(.2,.45,.8,.45),(.2,.70,.8,.70),(.2,.20,.2,.76),(.8,.20,.8,.70)]
def zeichen(X,Y,art=LEI,b=.045): return strich(X,Y,art,b)      # X rechts, Y unten, 0..1: 'Donner' oder 'Elektrizitaet'
def blitz(X,Y): return strich(X,Y,[(.62,.08,.34,.52),(.34,.52,.64,.48),(.64,.48,.38,.94)],.055)
# ---------------------------------------------------------------- Oberflaechen
class Feld:
    """alles, was eine Oberflaeche zum Malen braucht"""
    def __init__(s,st,H,B,D,pos,nor,maske,rng):
        s.st,s.H,s.B,s.D,s.pos,s.nor,s.maske,s.rng,s.k=st,H,B,D,pos,nor,maske,rng,st.k; s.yy,s.xx=np.mgrid[:H,:B]; s.x=(s.xx+.5)/B; s.y=(s.yy+.5)/H; s.n1=rauschen(rng,H,B,D*2.4)[...,None]; s.n2=rauschen(rng,H,B,D*.5,3)[...,None]; s.rand=np.minimum(np.minimum(s.xx,B-1-s.xx),1e9 if st.zu else np.minimum(s.yy,H-1-s.yy))/D
    def e(s,f): return np.ones((s.H,s.B,3))*c(f,float)
    def polar(s): return s.x,s.y*2*pi
    def rund(s): return s.x*np.cos(s.y*2*pi),s.x*np.sin(s.y*2*pi)
wo=lambda m,a,b:np.where(m[...,None],a,b)
def platten(f,I,gr,niet=True):
    """grosse Stahlplatten mit Fuge, Lichtkante und Nietreihe"""
    H,B,D=f.H,f.B,f.D; g=max(10,gr*D); n,m=max(1,round(H/g)),max(1,round(B/g/1.4)); Y=f.y*n; j=Y.astype(int); X=f.x*m+(j%2)*.5*(m>1); i=X.astype(int); a,b=(X%1)*B/m/D,(Y%1)*H/n/D; A,C=B/m/D-a,H/n/D-b; d=np.minimum(np.minimum(a,A),np.minimum(b,C)); e=max(.05,1/D)
    I=I*(.93+.14*(((i*7+j*13)%5)/4))[...,None]; I=I*np.where(d<e,.45,np.where((np.minimum(a,b)<2*e),1.30,1.))[...,None]
    if niet and min(H/n,B/m)/D>1.2: s=.8; r=max(.09,.9/D); q=lambda u,t:(np.abs(u-.30)<r)&(np.abs((t+.4)%s-s/2)<r); N=q(a,b)|q(A,b)|q(b,a)|q(C,a); I=wo(N&(d>.15),I*1.55+12,I)
    return I
def fassung_(f,I,rgb=GOLD,a=.14,b=.34): return wo((f.rand>a)&(f.rand<b),c(rgb,float)*(.85+.3*f.n2),I)      # goldene Leiste rundum
def _nacht(f): I=platten(f,f.e(f.k.get('ton',NACHT))*(.86+.26*f.n1),f.k.get('platten',5.0)); return I*(.90+.2*f.n2)
def _stahlblau(f): f.k={'ton':NACHTH,**f.k}; return _nacht(f)
def _lack(f):
    I=f.e(LACK)*(.78+.40*rauschen(f.rng,f.H,f.B,f.D*3,3)[...,None])*(.92+.16*np.sin(f.yy*2.2/max(3,f.D*.25)+4*f.n1[...,0])[...,None]); I+=c((70,34,26))*(np.clip(f.n1-.60,0,1)*2.2); return fassung_(f,I) if f.k.get('leiste',1) and min(f.H,f.B)>f.D*1.1 else I
def _lackwolke(f): I=_lack(f); g=int(f.k.get('g',2.2)*f.D); return wo(wolken(f.yy,f.xx,g)&(f.rand>.55),c(GOLD)*(.75+.4*f.n2),I)
def _nachtwolke(f): I=f.e(NACHT)*(.86+.3*f.n1); g=int(f.k.get('g',2.2)*f.D); I=wo(wolken(f.yy,f.xx,g)&(f.rand>.55),c((150,176,214))*(.7+.4*f.n2),I); return fassung_(f,I)
def _gold(f): I=f.e(GOLD)*(.70+.5*np.abs(np.sin((f.y*2+.2)*pi)))[...,None]*(.84+.3*f.n1); return I*(.88+.24*f.n2)
def _band(f,grund,muster=GOLD):
    """Zierband: eine Reihe Donnermuster zwischen zwei Leisten"""
    q=f.B>=f.H*(1.0) and not f.k.get('quer'); L,Q,n=(f.xx,f.yy,f.H) if q else (f.yy,f.xx,f.B); g=max(6,int(n*.70)); r=int(n*.15); m=leiwen(np.clip(Q-r,0,g-1),L,g)&(Q>=r)&(Q<r+g); I=f.e(grund)*(.8+.35*f.n1); I=wo(m,c(muster)*(.85+.3*f.n2),I); u=Q/n; return wo((u<.10)|(u>.90),c(GOLD)*(.9+.25*f.n2),I)
_leiwen=lambda f:_band(f,(92,16,14)); _leiwenb=lambda f:_band(f,(22,34,68)); _goldband=lambda f:_band(f,GOLD,(120,72,20))
def _kupfer(f):
    """dicht gewickelter Kupferdraht: Rillen quer zur Achse"""
    g=max(3.,f.k.get('draht',.36)*f.D); u=(f.xx/g)%1; I=f.e(KUPFER)*(.42+.85*np.sin(u*pi))[...,None]; I+=c((90,70,50))*np.clip(np.sin((f.y+.12)*2*pi),0,1)[...,None]**3*np.sin(u*pi)[...,None]; return I*(.86+.28*f.n1)
def _kupferblech(f): I=f.e(KUPFER)*(.76+.42*f.n1)*(.9+.2*f.n2); I+=c((60,46,34))*np.clip(np.sin((f.y+.12)*2*pi),0,1)[...,None]**2; k=np.clip((f.n1-.62)*5,0,1)*.45; return I*(1-k)+c((70,132,116))*k
def _bronze(f): I=f.e(BRONZE)*(.74+.44*f.n1)*(.9+.2*f.n2); k=np.clip((f.n1*f.n2-.33)*8,0,1)*.5; return I*(1-k)+c((64,120,104))*k
def _gong(f):
    r,a=f.polar(); I=f.e((206,150,62))*(.80+.32*np.abs(np.sin(r*46+3*f.n1[...,0])))[...,None]*(.84+.3*f.n1); h=(rauschen(f.rng,f.H,f.B,max(3,f.D*.34),2)>.56); I=wo(h,I*1.16,I)          # Hammerschlag und Drehrillen
    I=wo((r>.30)&(r<.33)|(r>.86)&(r<.90),I*.42,I); m=leiwen(((r-.70)/.13*8*3).astype(int).clip(0,23),(a/(2*pi)*24*28).astype(int),28)&(r>.70)&(r<.83); return wo(m,c((92,54,20))*(.8+.4*f.n2),wo(r<.30,I*1.18,I))
def _fell(f):
    """Trommelfell: Leder, blau-goldener Wolkenring, Zeichen Donner in der Mitte, Naegel am Rand"""
    X,Y=f.x*2-1,1-f.y*2; r=np.hypot(X,Y); a=np.arctan2(Y,X)%(2*pi); I=f.e((236,218,180))*(.80+.30*rauschen(f.rng,f.H,f.B,f.D*1.8,4)[...,None]); u=np.hypot(X,Y); I=wo((r>.52)&(r<.55)|(r>.74)&(r<.765),c((176,40,26)),I); W=wolken(((r-.55)*9*40).astype(int),(a/(2*pi)*40*12*1.6).astype(int),40); I=wo(W&(r>.565)&(r<.735),c(KOBALT)*(.9+.2*f.n2),I)
    I=wo(r<.40,c((158,30,22))*(.85+.3*f.n1),I); I=wo((r>.37)&(r<.40),c(GOLD),I); q=.52; return wo(zeichen(-Y/q*.5*1.35+.5,-X/q*.5*1.35+.5,b=.055)&(u<.36),c((246,204,92)),wo((r>.90)&(np.abs((a*40/2/pi)%1-.5)<.30)&(r<.97),c((244,200,96)),wo(r>.88,c((120,22,18)),I)))
def _porz(f):
    """Isolator-Porzellan: weisse Glasur, kobaltblaue Ringe und Ranken; x laeuft die Achse entlang"""
    n=f.k.get('ringe',5); u=(f.x*n)%1; I=f.e(WEISS)*(.84+.18*f.n1); I=wo((u<.16),c(KOBALT)*(.95+.3*f.n1),I); s=np.abs(u-.58-.16*np.sin(f.y*2*pi*f.k.get('wellen',4)))<.07; I=wo(s,c((60,104,190)),I); return I+c((40,44,52))*(np.clip(np.sin((f.y+.1)*2*pi),0,1)[...,None]**6)
def _porzblau(f): I=f.e(KOBALT)*(.86+.34*f.n1); I=wo(wolken(f.yy,f.xx,int(1.6*f.D)),c((206,222,244)),I); return I+c((60,66,80))*(np.clip(np.sin((f.y+.1)*2*pi),0,1)[...,None]**6)
def _ziegel(f):
    """blau glasierte Roehrenziegel, Rippen laufen den Hang hinab (Gitter: erste Richtung = Traufe entlang)"""
    q=f.k.get('quer',0); L,W=(f.yy,f.xx) if q else (f.xx,f.yy); g=max(4.,f.D*.62); h=max(4.,f.D*.9); u=(L/g)%1; I=f.e(f.k.get('farbe',ZIEGEL))*(.45+.80*np.sin(u*pi)**.8)[...,None]; I*=(1.10-.36*((W/h)%1)**3)[...,None]*(.84+.32*((((L//g)*7+(W//h)*11)%5)/4))[...,None]; I+=c((90,120,160))*(np.clip(np.sin(u*pi)-.86,0,1)*2.4)[...,None]*(f.n2>.45); return I*(.88+.24*f.n1)
def _sparren(f): u=(f.xx/max(4,f.D*.7))%1; return wo(u<.45,c(LACK)*(.7+.4*f.n1),c((24,40,66))*(.7+.4*f.n1))
def _traufe(f): u=(f.xx/max(4.,f.D*.62))%1-.5; v=f.y-.5; return wo(np.hypot(u,v*.9)<.40,c(GOLD)*(.8+.4*f.n2),c((22,40,84)))
def _schuppe(f):
    """Drachenschuppen: Reihen gerundeter Schilde mit goldenem Rand"""
    g=max(5.,f.k.get('g',.75)*f.D); X=f.xx/g; r=np.floor(X); Y=f.yy/g*.9+(r%2)*.5; u,v=X%1,(Y%1)-.5; d=np.hypot(1-u,v*1.25); F=c(f.k.get('farbe',(36,84,150)),float); I=F*(.58+.75*(1-d))[...,None]*(.84+.3*f.n1); I=wo((d>.72)&(d<.90),c(f.k.get('saum',GOLD))*(.75+.4*f.n2),I); return wo(d>=.90,F*.42,I)
def _bauch(f): u=(f.xx/max(4.,f.D*.8))%1; return f.e((226,196,120))*(1.10-.55*u**3)[...,None]*(.84+.3*f.n1)
def _feder(f):
    """Gefieder: helle Deckfedern, zur Hinterkante lange Schwungfedern mit dunklen Spitzen (y = Tiefe von vorn nach hinten)"""
    t=f.x if not f.k.get('quer') else f.y; s=f.yy if not f.k.get('quer') else f.xx; g=max(4.,f.k.get('g',1.0)*f.D); u=(s/g)%1; I=f.e(f.k.get('farbe',(222,230,240)))*(.86+.2*f.n1); v=(t*7)%1; q=np.hypot((u-.5)*1.7,v-.1); I=wo((t<.5)&(q>.78)&(q<.95),I*.74,I); k=t>=.5; I=wo(k&(np.abs(u-.5)>.42),I*.42,I); I=wo(k&(np.abs(u-.5)<.05),I*.78,I); a=f.k.get('spitze',.80); return wo(k&(t>a-.10*np.abs(u-.5)),c(f.k.get('dunkel',(30,44,86)))*(.8+.4*f.n1),I)
def _fenster(f):
    """dunkles Glas hinter vergoldetem Gitterwerk"""
    n=f.k.get('n',max(1,round(f.B/f.D/1.3))); m=f.k.get('m',max(1,round(f.H/f.D/1.3))); u,v=(f.x*n)%1,(f.y*m)%1; I=f.e((20,38,66))*(.7+.4*f.n1)+c((70,120,170))*np.clip(1-np.abs((f.x+f.y)*1.2-.9)*5,0,1)[...,None]; e=f.k.get('steg',.10); q=(np.minimum(u,1-u)<e)|(np.minimum(v,1-v)<e)
    if f.k.get('muster',1): d=np.maximum(np.abs(u-.5),np.abs(v-.5)); q|=(np.abs(d-.24)<e*.6)
    return wo(q|(f.rand<.12),c(GOLD)*(.70+.35*f.n2),I)
def _membran(f):
    """Flughaut: rotes Lackleder, zur Hinterkante heller, feine Adern"""
    v=np.abs(rauschen(f.rng,f.H,f.B,f.D*2.6,4)-.5)[...,None]; I=f.e((142,30,26))*(.70+.45*f.x)[...,None]*(.80+.34*f.n1); I=I*np.where(v<.018,.60,1.); I=wo((f.x>.955),c(GOLD)*(.85+.3*f.n2),I); return wo(wolken(f.yy,f.xx,int(3.2*f.D))&(f.x>.18)&(f.x<.62),I*.35+c(GOLD)*.62,I)
def _glas(f):
    I=f.e((22,44,78))*(.78+.4*f.n1)+c((110,160,200))*(np.exp(-((f.y-.35)/.07)**2)*.7+np.exp(-((f.y-.62)/.04)**2)*.3)[...,None]
    for q in f.k.get('rahmen',(0,1)): I=wo(np.abs(f.xx-q*(f.B-1))<max(2,.10*f.D),c(GOLD)*.8,I)
    return I
def _marmor(f): v=np.abs(rauschen(f.rng,f.H,f.B,f.D*2.2,5)-.5)[...,None]; I=f.e((214,216,220))*(.86+.16*f.n1)-c((60,56,50))*np.clip(.06-v,0,.06)*12; return wo(f.rand<.10,I*.6,I)
def _dunkel(f): return f.e((36,38,46))*(.65+.6*f.n1)
def _schwarz(f): return f.e((12,13,17))
def _stahl(f): return f.e((128,136,150))*(.52+.75*np.abs(np.sin((f.y*2+.2)*pi))**2)[...,None]*(.86+.26*f.n2)
def _reifen(f): g=max(4.,.62*f.D); q=((f.yy+np.abs(f.xx-f.B/2)*.9)/g)%1<.55; m=np.abs(f.x-.5)<.36; return wo(q&m,c((66,66,70)),c((32,32,36)))*(.8+.35*f.n2)
def _nabe(f):
    """Radscheibe: Gummi, blaue Felge, acht goldene Speichen in Donnerrad-Form"""
    r,a=f.polar(); I=f.e((40,40,44)); I=wo(r<.74,c(NACHTH)*(.75+.3*f.n1),I); s=np.abs(((a*8/2/pi+.10*np.sin(r*9))%1)-.5)<.15+.06*(r>.55); I=wo(s&(r<.68),c(GOLD)*(.85+.3*f.n2),I); I=wo((r>.66)&(r<.74),c(GOLD)*.85,I); I=wo((r>.71)&(r<.76),I*.5,I); return wo(r<.28,c(KUPFER)*(.9+.3*f.n2),I)
def _rolle(f): r,a=f.polar(); I=wo(r<.80,c(NACHTH)*(.8+.3*f.n1),f.e((38,38,42))); I=wo((np.abs((a*6/2/pi)%1-.5)<.22)&(r>.38)&(r<.66),c((14,16,24)),I); I=wo((r>.76)&(r<.82),c(GOLD)*.8,I); return wo(r<.30,c(GOLD)*(.8+.35*f.n2),I)
def _zahnrad(f): r,a=f.polar(); I=f.e(GOLD)*(.75+.35*f.n1); I=wo((np.abs((a*12/2/pi)%1-.5)<.26)&(r>.80),c((20,22,30)),I); I=wo((np.abs((a*5/2/pi)%1-.5)<.27)&(r>.36)&(r<.66),c((20,22,30)),I); return wo((r>.68)&(r<.72),I*.5,I)
def _kettenrand(f): u=(f.xx/max(4.,.62*f.D))%1; return wo(u<.72,c((92,92,102)),c((22,22,26)))*(.75+.4*f.n1)
def _lamellen(f): u=((f.yy if not f.k.get('quer') else f.xx)/max(4.,.5*f.D))%1; return fassung_(f,f.e((54,66,96))*(.30+.95*u)[...,None]*(.85+.3*f.n2),GOLD,0,.14)
def _gitter(f): g=max(5.,.8*f.D); q=(np.abs(((f.xx+f.yy)/g)%1-.5)<.12)|(np.abs(((f.xx-f.yy)/g)%1-.5)<.12); return wo(q,c(GOLD)*(.75+.3*f.n2),c((18,24,42)))
def _holz(f): u=(f.yy/max(4.,.9*f.D))%1; return f.e((120,66,38))*(.72+.5*rauschen(f.rng,f.H,f.B,f.D*1.5,3)[...,None])*np.where(u<.12,.4,1)[...,None]
def _seil(f): u=((f.xx*1.+f.yy*1.2)/max(3.,.35*f.D))%1; return f.e(f.k.get('farbe',(52,50,56)))*(.6+.7*np.sin(u*pi))[...,None]
def _seide(f): return fassung_(f,f.e((168,30,26))*(.72+.40*f.n1)*(.90+.14*np.sin(f.xx*2*pi/max(6,f.D*1.6)))[...,None])
def _warnschild(f): X,Y=f.y,1-f.x; I=f.e((240,190,40))*(.85+.2*f.n1); I=wo(f.rand<.12,c((24,22,20)),I); return wo(blitz(X,Y),c((24,22,20)),I)
def _tafel(f):
    """Schild mit goldenem Zeichen; Gitter: erste Richtung nach oben, zweite nach rechts"""
    I=f.e(f.k.get('grund',(150,28,22)))*(.82+.3*f.n1); I=wo(zeichen((f.y-.5)*1.25+.5,.5-(f.x-.5)*1.25,DIAN if f.k.get('art')=='dian' else LEI,.052),c((250,206,92)),I); return fassung_(f,I)
def _medaillon(f): X,Y=f.x*2-1,1-f.y*2; r=np.hypot(X,Y); I=f.e((150,28,22))*(.85+.3*f.n1); q=.60; I=wo(zeichen(-Y/q*.5+.5,-X/q*.5+.5,b=.055)&(r<.76),c((250,206,92)),I); return wo((r>.80),c(GOLD)*(.8+.35*f.n2),I)
def _duese(f): u=(f.yy/max(3,f.H//20))%1; return f.e((116,112,122))*(.5+.6*np.sin(f.x*pi))[...,None]*np.where(u<.2,.6,1)[...,None]+c((20,40,110))*np.clip(f.x-.5,0,1)[...,None]
def _team(f): g=f.k.get('muster',0); I=f.e((214,)*3)*(.88+.16*f.n1)*(.95+.1*f.n2); I=wo(f.rand<.10,I*.55,wo(f.rand<.20,I*1.14,I)); return np.repeat(I.mean(2,keepdims=True),3,2)
STILE={k[1:]:v for k,v in list(globals().items()) if k[0]=='_' and k[1:2]!='_' and callable(v) and k not in('_band',)}; ZIER={}       # ZIER: Oberflaechen anderer Dateien
SELBST=('schwarz','team')
def male(st,H,B,D,pos,nor,maske,rng,schaden=0):
    f=Feld(st,H,B,D,pos,nor,maske,rng); I=(STILE.get(st.stil) or ZIER[st.stil])(f)
    if st.stil not in SELBST: I=I*(.78+.22*nor[...,2:3])*(.80+.20*np.clip(pos[...,2:3]/5+.2+.3*f.n1,0,1)); d=np.clip(f.rand/.30,0,1)[...,None]; I*=.70+.30*d
    if schaden:
        q=rauschen(rng,H,B,D*3.0,4)[...,None]; b=np.clip((q-.45)*7,0,1)*.88*min(1,schaden); I=I*(1-b)+c((17,14,13))*b; I=wo((np.abs(q[...,0]-.44)<.012)&(st.stil!='team'),I*1.5+14,I)
    if schaden>1: t=I.mean(2,keepdims=True); I=(I*.18+t*.16)+c((26,20,17))*(.4+.9*f.n1); r=np.clip((f.n1*f.n2-.27)*8,0,1)*.6; I=I*(1-r)+c((96,50,26))*r      # ausgebrannt
    return np.clip(I,0,255)
# ---------------------------------------------------------------- Packen: gleiche Bauteile teilen sich ihr Bild
def atlas(S,G,seed,schaden=0,rand=3):
    E={}; U=[]
    for s in S:
        n=s.N[...,2].mean(); q=(s.stil,s.P.shape,tuple(np.round(c(s.gr),1)),np.round(s.UV,1).tobytes(),repr(sorted(s.k.items())),s.dichte,round(float(n)) if s.gr[0]*s.gr[1]>9 else 0); E.setdefault(q,[]).append(s)
    U=[v[0] for v in E.values()]; lo,hi=2.,160.; mass=lambda D:[(max(7,int(s.gr[0]*D*s.dichte)),max(7,int(s.gr[1]*D*s.dichte))) for s in U]
    def pack(D): m=mass(D); P=packen([(max(a),min(a)) for a in m],G,rand); return P and (m,P)
    for _ in range(18):
        D=(lo+hi)/2
        if pack(D): lo=D
        else: hi=D
    D=lo; m,P=pack(D); bild=np.zeros((G,G,3))
    for i,(L,(b,h),(px,py)) in enumerate(zip(E.values(),m,P)):
        s=L[0]; n=s.P.shape[1]; idx=[tuple(q[0]*n+q[1] for q in t) for t in s.dreiecke()]; R,mk=raster(idx,s.UV.reshape(-1,2)*(b,h),b,h,np.c_[s.P.reshape(-1,3),s.N.reshape(-1,3)]); I=male(s,h,b,D*s.dichte,R[...,:3],R[...,3:],mk,np.random.default_rng(seed*1000+i),schaden); I=np.pad(I,((rand,rand),(rand,rand),(0,0)),mode='edge'); quer=h>b
        if quer: I=I.transpose(1,0,2)
        bild[py-rand:py-rand+I.shape[0],px-rand:px-rand+I.shape[1]]=I
        for t in L: T=np.clip(t.UV*(b,h),.5,(b-.5,h-.5)); T=T[...,::-1] if quer else T; t.T=(T+(px,py))/G
    return bild.astype(np.uint8),D
# ---------------------------------------------------------------- Knochen
def neig_(g): q=math.radians(-g); return c([[math.cos(q),0,math.sin(q)],[0,1,0],[-math.sin(q),0,math.cos(q)]])      # Nase g Grad hoch
def quat(ax,g): h=math.radians(g)/2; a=c(ax,float); a/=np.linalg.norm(a); return (*(a*math.sin(h)),math.cos(h))
def qmat(q): x,y,z,s=q; return c([[1-2*(y*y+z*z),2*(x*y-z*s),2*(x*z+y*s)],[2*(x*y+z*s),1-2*(x*x+z*z),2*(y*z-x*s)],[2*(x*z-y*s),2*(y*z+x*s),1-2*(x*x+y*y)]])
def baum(K):
    """K[name]=(Eltern, Ort im Raum[, Neigung]) -> Pivotliste, Index, Lage"""
    piv=[('ROOTTRANSFORM',-1,(0,0,0),(0,0,0,1))]; ix={None:0}; lage={None:(np.zeros(3),0.)}
    for k,v in K.items(): e,o,g=v[0],c(v[1],float),float(v[2]) if len(v)>2 else 0.; assert e in ix,(k,e); eo,eg=lage[e]; piv.append((k,ix[e],tuple(float(q) for q in neig_(eg).T@(o-eo)),tuple(float(q) for q in quat((0,1,0),-(g-eg))))); ix[k]=len(piv)-1; lage[k]=(o,g)
    return piv,ix,lage
def pose(S,K,A):
    """A[knochen]=(Verschiebung, Quaternion) wie im Spiel: Grundlage mal Bewegung; gibt bewegte Kopien"""
    import copy; W={None:(np.eye(3),np.zeros(3))}; G={None:(np.eye(3),np.zeros(3))}; P,ix,_=baum(K); nm=[None]+list(K)
    for k,(_,e,t,q) in zip(nm[1:],P[1:]): e=nm[e]; R=qmat(q); G[k]=(G[e][0]@R,G[e][1]+G[e][0]@c(t)); d,p=A.get(k,((0,0,0),(0,0,0,1))); M=W[e][0]@R; W[k]=(M@qmat(p),W[e][1]+W[e][0]@c(t)+M@c(d,float))
    O=[]
    for s in S:
        s=copy.copy(s); k=s.knochen if s.knochen in K else 'CHASSIS'; R=W[k][0]@G[k][0].T; s.P=(s.P-G[k][1])@R.T+W[k][1]; s.N=s.N@R.T; O.append(s)
    return O
# ---------------------------------------------------------------- Vorschau mit Bodenschatten und additivem Leuchten
def zeige(netze,B=900,H=640,winkel=40,neig=38,zoom=1.,mitte=None,grund=(122,116,92),boden=0.,s=2):
    """netze: [(V,N,T,F,Bild,Farbe,leuchtet)]"""
    B*=s; H*=s; a,b=math.radians(winkel),math.radians(neig); v=-c([math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b)]); r=np.cross(v,(0,0,1.)); r/=np.linalg.norm(r); u=np.cross(r,v); L=c((.35,-.45,.82)); L/=np.linalg.norm(L)
    al=np.concatenate([n[0] for n in netze]); m=(al.min(0)+al.max(0))/2 if mitte is None else c(mitte,float); q=np.c_[(al-m)@r,(al-m)@u]; o=(q.min(0)+q.max(0))/2 if mitte is None else np.zeros(2); q=q-o; M=zoom*.90*min(B/2/np.abs(q[:,0]).max(),H/2/np.abs(q[:,1]).max()); pr=lambda V:np.c_[B/2+M*((V-m)@r-o[0]),H/2-M*((V-m)@u-o[1]),(V-m)@v]
    I=np.ones((H,B,3))*c(grund,float) if np.ndim(grund)==1 else c(grund,float).copy(); Z=np.full((H,B),1e9); Sch=np.zeros((H,B),bool)
    def mal(q,z=None):
        x0,x1=max(0,int(q[:,0].min())),min(B,int(q[:,0].max())+2); y0,y1=max(0,int(q[:,1].min())),min(H,int(q[:,1].max())+2); d=(q[1,0]-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(q[1,1]-q[0,1])
        if x1<=x0 or y1<=y0 or abs(d)<1e-6: return None
        X,Y=np.arange(x0,x1)[None]+.5,np.arange(y0,y1)[:,None]+.5; e=((X-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(Y-q[0,1]))/d; f=((q[1,0]-q[0,0])*(Y-q[0,1])-(X-q[0,0])*(q[1,1]-q[0,1]))/d; return d,(slice(y0,y1),slice(x0,x1)),1-e-f,e,f
    if boden is not None:
        for V,N,T,F,tex,fa,g in netze:
            if g: continue
            q=pr(V-np.outer((V[:,2]-boden)/L[2],L))
            for t in F:
                o_=mal(q[list(t)])
                if o_: Sch[o_[1]]|=(o_[2]>=0)&(o_[3]>=0)&(o_[4]>=0)
        I[Sch]*=.52
    for V,N,T,F,tex,fa,g in sorted(netze,key=lambda n:n[6]):
        p=pr(V); l=.42+.74*np.clip(N@L,0,1); h=2*np.clip(N@L,0,1)[:,None]*N-L; sp=np.clip(-(h@v),0,1)**22*.20*255; Gx=tex.shape[0]; fa=c(fa,float)
        for t in F:
            t=list(t); o_=mal(p[t])
            if not o_ or o_[0]>=0 and not g: continue
            _,sl,a_,b_,c_=o_; z=a_*p[t[0],2]+b_*p[t[1],2]+c_*p[t[2],2]; k=(a_>=0)&(b_>=0)&(c_>=0)&(z<Z[sl]+(.02 if g else 0))
            if not k.any() or (g and o_[0]>=0): continue
            uv=a_[...,None]*T[t[0]]+b_[...,None]*T[t[1]]+c_[...,None]*T[t[2]]; xi=np.floor(uv*Gx).astype(int)%Gx; col=tex[xi[...,1],xi[...,0]]*fa
            if g: I[sl][k]=I[sl][k]+col[k]
            else: li=a_*l[t[0]]+b_*l[t[1]]+c_*l[t[2]]; w_=a_*sp[t[0]]+b_*sp[t[1]]+c_*sp[t[2]]; I[sl][k]=(col*li[...,None]+w_[...,None])[k]; Z[sl][k]=z[k]
    I=np.clip(I,0,255).reshape(H//s,s,B//s,s,3).mean((1,3)); return I.astype(np.uint8)
