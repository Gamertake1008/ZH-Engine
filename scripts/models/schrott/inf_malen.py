"""Oberflaechen der Infanterie des Schrottbarons: Flickentuch, rissiges Leder, Reifenprofil, Rostblech mit Schweissnaehten,
Verkehrsschilder, Messing, Gasflaschen. Alles neu; aus gla_inf/malen.py kommt nur das Rechnen (Wellen, Faltenhoehe, Licht, Verschattung)."""
import os,sys,math
_h=os.path.dirname(os.path.abspath(__file__))
for _q in('../gla_inf','../china','.'):
    _q=os.path.normpath(os.path.join(_h,_q)); sys.path.insert(0,_q) if _q not in sys.path else None
from inf_figur import *                       # nur Formen und Rechnen: loft, saeule, kugel, block, profil, seil, bewege, netzk ...
import malen
from malen import welle,falten,licht,strich
FARBEN=dict(sand=(186,154,102),lehm=(150,108,66),braun=(98,68,44),oel=(58,52,46),oliv=(104,102,62),grau=(126,122,112),creme=(206,192,160),rost=(152,78,38),blau=(70,98,118),senf=(192,144,50),rot=(158,44,30),leder=(112,72,42),dunkel=(52,46,42),teer=(44,42,41))
def fa(f): return c(FARBEN[f] if isinstance(f,str) else f,float)
def _u(H,B): return np.linspace(0,1,B)[None,:]*np.ones((H,1)),np.linspace(0,1,H)[:,None]*np.ones((1,B))
def _rausch(rng,H,B,D): return welle(rng,H,B,D*1.7,D*1.7,3),welle(rng,H,B,D*.38,D*.38,3)
def _kante(st,H,B,D,maske,b=.10):
    """Abstand zur Kante: 0 an der Kante, 1 innen"""
    t=max(2,int(D*b*2)); return stil.kantenweite(st,maske,t)[...,0]
def staub(I,pos,n,k,hoch=3.4):
    """Wuestenstaub, unten am meisten"""
    a=np.clip((hoch-pos[...,2])/hoch,0,1)*.55+.12; a=np.clip(a*(.35+1.1*n)*k,0,.72)[...,None]; return I*(1-a)+c((172,142,96))*a
def rostig(I,n1,n2,k,feucht=0):
    a=np.clip((n1*.65+n2*.5-.60+.22*k)*5.5,0,1)[...,None]*min(1.,.4+k); R=c((134,66,30))*(.55+.9*n2)[...,None]+c((40,16,4))*n1[...,None]; return I*(1-a)+R*a
def kratzer(I,rng,H,B,D,n=.8,hell=70):
    for _ in range(int(H*B/max(1,D*D)*n)):
        y,x=int(rng.integers(0,H)),int(rng.integers(0,B)); l=max(3,int(D*rng.uniform(.12,.5))); s=rng.uniform(-.5,.5)
        for i in range(l):
            q,p=int(y+s*i),x+i
            if 0<=q<H and p<B: I[q,p]=I[q,p]*.45+hell
    return I
def niet(I,h,y,x,r,H,B):
    a,b=np.s_[max(0,int(y-2*r)):int(y+2*r)+2],np.s_[max(0,int(x-2*r)):int(x+2*r)+2]; yy,xx=np.mgrid[a,b][:, :max(0,min(H,int(y+2*r)+2)-a.start), :max(0,min(B,int(x+2*r)+2)-b.start)]
    if not yy.size: return
    d=np.hypot(yy-y,xx-x)/r; h[a,b]=np.where(d<1.05,h[a,b]+.055*np.sqrt(np.clip(1.05-d**2,0,1)),h[a,b]); I[a,b]*=np.where(d<1,1.16,np.where(d<1.5,.55,1))[...,None]

# ---------------------------------------------------------------- Stoffe
def tuch(st,H,B,D,pos,nor,maske,rng):
    """abgetragener Stoff: Falten, aufgenaehte Flicken mit Zickzackstich, Oelflecken, Staub. k: farbe, flicken, muster"""
    k=st.k; F=fa(k.get('farbe','sand')); n1,n2=_rausch(rng,H,B,D); I=np.ones((H,B,3))*F*(.78+.40*n1)[...,None]; yy,xx=np.mgrid[:H,:B]; h=falten(st,H,B,D,rng)
    m=k.get('muster')
    if m=='streif': w=np.abs(((xx/D+.12*np.sin(yy/D*2))/.62)%1-.5)<.17; I=np.where(w[...,None],fa(k.get('farbe2','braun'))*(.75+.4*n1)[...,None],I)
    if m=='karo':
        a=((xx/D)%.62<.20).astype(float)+((yy/D)%.62<.20); I=I*(1-.30*a)[...,None]+fa(k.get('farbe2','rot'))*(.30*a)[...,None]
    I*=(1+.05*(((xx+yy)%2)*2-1)+.14*(n2-.5))[...,None]
    for _ in range(int(round(H*B/(D*D)*k.get('flicken',.10)))):
        b,l=rng.uniform(.45,1.1)*D/2,rng.uniform(.4,.9)*D/2; y,x=rng.uniform(l,max(l+1,H-l)),rng.uniform(b,max(b+1,B-b)); w=rng.uniform(-.5,.5); u=(xx-x)*math.cos(w)+(yy-y)*math.sin(w); v=-(xx-x)*math.sin(w)+(yy-y)*math.cos(w); d=np.maximum(np.abs(u)-b,np.abs(v)-l)/D; q=d<0
        G=fa(('lehm','grau','braun','oliv','creme','rost')[rng.integers(0,6)])*(.7+.45*n1)[...,None]; I=np.where(q[...,None],G,I); h=np.where(q,h+.05,h); I[(d>=0)&(d<.06)]*=.45
        s=(np.abs(d+.03)<.075)&((np.sin(np.where(np.abs(np.abs(u)-b)<np.abs(np.abs(v)-l),v,u)*22/D))>.2); I[s]=c((214,198,160))*.9
    for q in k.get('naht',(.0,.5)):
        d=np.abs((yy/H-q+.5)%1-.5)*H/D; h-=.05*strich(d,.05); I*=(1-.4*strich(d,.045))[...,None]; I*=(1+.35*(np.sin(xx*26/D)>0)*strich(np.abs(d)-.12,.03))[...,None]
    if k.get('saum',1):
        for d in(xx/D,(B-1-xx)/D): h+=.03*(d<.18); I*=(1-.45*strich(d-.19,.035))[...,None]; I*=np.where(d<.05,.7,1)[...,None]
    I*=licht(h,pos,D)[...,None]*(.86+1.3*np.clip(h,0,.11))[...,None]
    o=np.clip((welle(rng,H,B,D*.9,D*.9,3)-.62)*6,0,1)*k.get('oel',.55); I*=(1-.62*o)[...,None]
    for p,q,z in k.get('streif',()): e=slice(int(p*B),max(int(p*B)+2,int(q*B))); I[:,e]=fa(z)*(.6+.6*n2[:,e])[...,None]*licht(h,pos,D)[:,e,None]
    return staub(I,pos,n1,k.get('dreck',1.))
def team(st,H,B,D,pos,nor,maske,rng):
    """Spielerfarbe: grobes Tuch mit Falten oder lackiertes Blech ('blech'); nur Helligkeit zaehlt"""
    n1,n2=_rausch(rng,H,B,D); I=np.ones((H,B))*216*(.88+.18*n1)*(.94+.12*n2)
    if st.k.get('blech'): I*=np.where(_kante(st,H,B,D,maske)<.3,1.15,1.); I*=1-.45*np.clip((n1-.66)*8,0,1)
    else: h=falten(st,H,B,D,rng); I*=licht(h,pos,D)*(.9+1.*np.clip(h,0,.1)); I*=np.where(_kante(st,H,B,D,maske,.12)<.45,.72,1.)
    return np.repeat(np.clip(I,60,250)[...,None],3,2)
def leder(st,H,B,D,pos,nor,maske,rng):
    """rissiges Leder: helle Bruchlinien, abgeriebene Kanten, Naht am Rand"""
    k=st.k; n1,n2=_rausch(rng,H,B,D); I=np.ones((H,B,3))*fa(k.get('farbe','leder'))*(.66+.55*n1)[...,None]*(.86+.28*n2)[...,None]; r=np.abs(2*welle(rng,H,B,D*.42,D*.42,2)-1); I*=(1-.50*np.clip(1-r/.07,0,1))[...,None]; h=falten(st,H,B,D,rng)*.45; L=licht(h,pos,D); I*=L[...,None]; I+=(c((60,48,34))*np.clip(L-1.08,0,1)[...,None]*2)
    d=_kante(st,H,B,D,maske,.16); I=np.where((d<.22)[...,None],I*1.55+14,I); yy,xx=np.mgrid[:H,:B]; I=np.where(((d>.42)&(d<.62)&((np.sin(xx*24/D)+np.sin(yy*24/D))>.35))[...,None],c((198,170,120)),I)
    return staub(I,pos,n1,k.get('dreck',.7))
def haut(st,H,B,D,pos,nor,maske,rng):
    n1,n2=_rausch(rng,H,B,D); I=np.ones((H,B,3))*fa(st.k.get('farbe',(176,120,80)))*(.80+.32*n1)[...,None]*(.94+.12*n2)[...,None]; o=np.clip((welle(rng,H,B,D*.7,D*.7,3)-.56)*5,0,1)*.45; return I*(1-o)[...,None]+c((62,48,38))*o[...,None]
def wickel(st,H,B,D,pos,nor,maske,rng):
    """Bandagen: schraege Lagen mit Schatten an jeder Kante"""
    n1,n2=_rausch(rng,H,B,D); yy,xx=np.mgrid[:H,:B]; g=st.k.get('weite',.34)*D; q=((xx+(yy/max(1,H))*g+(n1-.5)*g*.5)%g)/g; I=np.ones((H,B,3))*fa(st.k.get('farbe','creme'))*(.72+.42*n1)[...,None]*(1.12-.60*q**3)[...,None]*(.88+.24*n2)[...,None]; I[q<.09]*=.42; return staub(I,pos,n1,.9)
def haar(st,H,B,D,pos,nor,maske,rng):
    """verfilzte Straehnen, laengs"""
    n1,n2=_rausch(rng,H,B,D); y=np.arange(H)[:,None]/D; x=np.arange(B)[None,:]/D; s=np.abs(np.sin(y*13+n1*7))*.6+.4*np.abs(np.sin(x*9+y*5+n1*5)); return np.ones((H,B,3))*fa(st.k.get('farbe','rot'))*(.42+.85*s)[...,None]*(.85+.3*n2)[...,None]

# ---------------------------------------------------------------- Gummi und Metall
def reifen(st,H,B,D,pos,nor,maske,rng):
    """Laufflaeche: Pfeilprofil mit tiefen Rillen; 'flanke': Seitenwand mit Ringen"""
    n1,n2=_rausch(rng,H,B,D); yy,xx=np.mgrid[:H,:B]; v=yy/max(1,H-1); u=xx/D
    if st.k.get('quer'): v,u=xx/max(1,B-1),yy/D
    if st.k.get('flanke'): I=np.ones((H,B,3))*c((62,59,56))*(.8+.3*n1)[...,None]; a=np.abs(np.sin(u*8)); I*=(.75+.4*a)[...,None]
    else:
        g=st.k.get('weite',.40); q=((u+np.abs(v-.5)*1.1)/g)%1; tief=(q<.30)|(np.abs(v-.5)<.05)|(np.abs(np.abs(v-.5)-.30)<.03); I=np.where(tief[...,None],c((24,22,21)),c((84,80,75)))*(.74+.4*n1)[...,None]; I=np.where(((q>.30)&(q<.42)&~tief)[...,None],I*1.45,I)
    return staub(I*(.9+.2*n2)[...,None],pos,n1,st.k.get('staub',.8),6.)
def blech(st,H,B,D,pos,nor,maske,rng):
    """Schrottblech: alter Lack (farbe) blaettert, Rost, Kratzer; k: rost, niet (Abstand), naht (Lagen der Schweissnaht), streif"""
    k=st.k; n1,n2=_rausch(rng,H,B,D); I=np.ones((H,B,3))*fa(k.get('farbe',(132,126,114)))*(.78+.40*n1)[...,None]*(.9+.2*n2)[...,None]; h=np.zeros((H,B)); yy,xx=np.mgrid[:H,:B]
    if k.get('welle'): w=np.sin((xx if k['welle']>0 else yy)*2*math.pi/(abs(k['welle'])*D)); h+=.05*w; I*=(.88+.22*w)[...,None]
    for p,q,z in k.get('streif',()):
        e=np.s_[:,int(p*B):max(int(p*B)+2,int(q*B))]
        if z=='warn': I[e]=np.where((((yy+xx)//max(3,int(D*.30)))%2==0)[e][...,None],c((222,170,34)),c((34,31,28)))*(.75+.4*n1[e])[...,None]
        else: I[e]=fa(z)*(.75+.4*n1[e])[...,None]
    ab_=np.clip((n1*.5+n2*.6-.62)*9,0,1)[...,None]*k.get('ab',.8); I=I*(1-ab_)+c((150,140,126))*(.6+.6*n2)[...,None]*ab_*.9
    I=rostig(I,n1,n2,k.get('rost',.5)); I=kratzer(I,rng,H,B,D,.9)
    for q in k.get('naht',()):
        d=(xx/B-q)*B/D+.04*np.sin(yy*11/D); m=np.abs(d)<.12; h+=.05*m*(1-(d/.12)**2)*(.6+.4*np.sin(yy*34/D)); I=np.where(m[...,None],c((112,104,100))*(.75+.5*np.abs(np.sin(yy*17/D)))[...,None],I); I*=(1-.45*strich(np.abs(d)-.18,.08))[...,None]
    if k.get('niet'):
        r=max(1.6,D*.075); s=max(6,k['niet']*D); e=max(2.4*r,D*.17)
        if min(H,B)>3.2*e:
            for x in np.linspace(e,B-e,max(2,int((B-2*e)/s)+1)): niet(I,h,e,x,r,H,B); niet(I,h,H-e,x,r,H,B)
            for y in np.linspace(e,H-e,max(2,int((H-2*e)/s)+1))[1:-1]: niet(I,h,y,e,r,H,B); niet(I,h,y,B-e,r,H,B)
    I*=licht(h,pos,D)[...,None] if h.any() else 1
    d=_kante(st,H,B,D,maske,.09); return np.where((d<.35)[...,None],I*1.25+28,np.where((d<.75)[...,None],I*.72,I))
def stahl(st,H,B,D,pos,nor,maske,rng):
    """blanker, oeliger Stahl fuer Laeufe und Werkzeug: Laengsglanz, Ringe, Anlassfarben ('blau': Stelle)"""
    k=st.k; n1,n2=_rausch(rng,H,B,D); x,y=_u(H,B); I=np.ones((H,B,3))*fa(k.get('farbe',(104,104,104)))*(.70+.36*n2)[...,None]
    if st.zu: I*=(.70+.75*np.exp(-((y-.36)/.13)**2)+.25*np.exp(-((y-.80)/.08)**2))[...,None]
    if k.get('rille'): q=((x*B/D)/k['rille'])%1; I*=np.where(q<.42,.38,1.12)[...,None]
    for p in k.get('ringe',()): d=np.abs(x-p)*B/D; I*=(1-.6*strich(d,.05))[...,None]; I+=60*strich(d-.10,.03)[...,None]
    if 'blau' in k:
        d=(x-k['blau'])*B/D
        for o,f in((0,(66,74,140)),(.35,(120,66,110)),(.7,(180,124,50))): a=strich(d+o,.24)[...,None]*.65; I=I*(1-a)+c(f)*a
    I=rostig(I,n1,n2,k.get('rost',.12)); I=kratzer(I,rng,H,B,D,.7,60); d=_kante(st,H,B,D,maske,.07); return np.where((d<.5)[...,None],I*1.5+22,I)
def messing(st,H,B,D,pos,nor,maske,rng):
    k=st.k; n1,n2=_rausch(rng,H,B,D); x,y=_u(H,B); I=np.ones((H,B,3))*fa(k.get('farbe',(202,148,62)))*(.72+.4*n1)[...,None]
    if st.zu: I*=(.74+.7*np.exp(-((y-.36)/.12)**2))[...,None]
    g=np.clip((n1*.6+n2*.5-.60)*6,0,1)[...,None]*.7; I=I*(1-g)+c((74,126,104))*(.6+.5*n2)[...,None]*g; I=I*(.86+.2*n2)[...,None]; h=np.zeros((H,B))
    if k.get('niet'):
        r=max(1.6,D*.085); e=max(2.4*r,D*.18); s=k['niet']*D
        for yv in((e,H-e) if H>3*e else (H/2,)):
            for xv in np.linspace(e,B-e,max(2,int((B-2*e)/s)+1)): niet(I,h,yv,xv,r,H,B)
        I*=licht(h,pos,D)[...,None]
    if k.get('nietring'):                       # Nieten rundum (Flansch)
        r=max(1.6,D*.085)
        for p in k['nietring']:
            for yv in np.arange(0,H,max(5,.42*D)): niet(I,h,yv+r,p*B,r,H,B)
        I*=licht(h,pos,D)[...,None]
    d=_kante(st,H,B,D,maske,.07); return np.where((d<.5)[...,None],I*1.35+24,I)
def flasche(st,H,B,D,pos,nor,maske,rng):
    """Gasflasche: Lack mit Farbring, abgeschlagenes Blech, Rautenzeichen"""
    I=blech(st,H,B,D,pos,nor,maske,rng); x,y=_u(H,B); n1,n2=_rausch(rng,H,B,D); I*=(.72+.55*np.exp(-((y-.36)/.16)**2))[...,None]
    for yo in(.12,.62): d=np.abs(x-.40)*B/D+np.abs(y-yo)*H/D; I=np.where((d<.42)[...,None],c((226,214,180)),I); I=np.where((d<.32)[...,None],fa(st.k.get('raute',(196,50,30))),I)
    return I
def glas(st,H,B,D,pos,nor,maske,rng):
    n1,_=_rausch(rng,H,B,D); x,y=_u(H,B); I=np.ones((H,B,3))*fa(st.k.get('farbe',(206,120,34)))*(.55+.5*n1)[...,None]; r=x if st.k.get('rund',1) else np.maximum(np.abs(x-.5),np.abs(y-.5))*2; 
    s=np.exp(-((y-.30)/.09)**2)*np.exp(-((r-.55)/.22)**2) if st.k.get('rund',1) else np.exp(-((x+y-.75)/.09)**2); I=I+c((190,190,176))*s[...,None]; return np.where((r>.88)[...,None],c((30,28,26)),I)
def tacho(st,H,B,D,pos,nor,maske,rng):
    """Druckmesser: helles Blatt, Teilstriche, roter Bereich, Zeiger"""
    r,a=stil._polar(H,B); I=np.ones((H,B,3))*c((226,218,190)); I=np.where(((r>.62)&(r<.80)&(np.abs((a*12/2/math.pi)%1-.5)<.10))[...,None],c((30,28,26)),I); I=np.where(((r>.62)&(r<.80)&(a>.3)&(a<1.5))[...,None],c((206,40,26)),I); I=np.where(((np.abs(a-1.9)*r<.09)&(r<.72))[...,None],c((190,30,20)),I); return np.where((r>.84)[...,None],c((170,124,54)),I)
def glut(st,H,B,D,pos,nor,maske,rng): x,y=_u(H,B); return c(st.k.get('farbe',(120,200,255)))*(1.1-.5*x)[...,None]+c((90,60,20))*(1-x)[...,None]
def schwarz(st,H,B,D,pos,nor,maske,rng): return np.ones((H,B,3))*c((20,18,17),float)
def seilwickel(st,H,B,D,pos,nor,maske,rng):
    """aufgewickeltes Stahlseil: Lagen quer zur Achse, jede Lage gedreht"""
    n1,n2=_rausch(rng,H,B,D); yy,xx=np.mgrid[:H,:B]; g=max(4.,st.k.get('weite',.20)*D); q=(xx%g)/g; I=np.ones((H,B,3))*fa(st.k.get('farbe',(150,140,122)))*(.30+.95*np.sin(q*math.pi))[...,None]; I*=(.75+.35*(np.sin((yy+q*g*1.4)*2*math.pi/(g*.8))>0))[...,None]; return rostig(I,n1,n2,.25)
def seilstrick(st,H,B,D,pos,nor,maske,rng):
    """Seil oder Schlauch laengs: gedrehte Litzen ('schlauch': glatt mit Gewebe)"""
    n1,n2=_rausch(rng,H,B,D); x,y=_u(H,B); g=max(4.,.26*D); q=((x*B+y*g)%g)/g; I=np.ones((H,B,3))*fa(st.k.get('farbe','dunkel')); I*=(.62+.6*np.sin(q*math.pi))[...,None] if not st.k.get('schlauch') else ((.8+.6*np.exp(-((y-.35)/.12)**2))*(.94+.12*(q<.5)))[...,None]; return I*(.8+.4*n1)[...,None]
def holz(st,H,B,D,pos,nor,maske,rng):
    n1,n2=_rausch(rng,H,B,D); yy=np.arange(H)[:,None]/D; I=np.ones((H,B,3))*fa(st.k.get('farbe',(134,86,46)))*(.62+.5*np.abs(np.sin(yy*9+n1*6)))[...,None]*(.85+.3*n2)[...,None]; return kratzer(I,rng,H,B,D,.5,40)
def klebeband(st,H,B,D,pos,nor,maske,rng): n1,n2=_rausch(rng,H,B,D); x,_=_u(H,B); q=((x*B/D)/.22)%1; I=np.ones((H,B,3))*fa(st.k.get('farbe',(164,164,158)))*(.78+.3*n1)[...,None]; I[q<.12]*=.55; return I
def zahnstange(st,H,B,D,pos,nor,maske,rng): n1,n2=_rausch(rng,H,B,D); return np.ones((H,B,3))*c((120,112,104))*(.6+.6*n2)[...,None]
def nietgurt(st,H,B,D,pos,nor,maske,rng):
    """Gurt voller Nieten: dicke Rundkoepfe nebeneinander auf Leder"""
    n1,n2=_rausch(rng,H,B,D); lang=B>=H; L=max(H,B); q=min(H,B); g=max(5.,q*.62); yy,xx=np.mgrid[:H,:B]; u,v=(xx,yy) if lang else (yy,xx); I=np.ones((H,B,3))*fa('braun')*(.7+.5*n1)[...,None]; d=np.hypot((u%g)-g/2,v-q/2)/(g*.43); k=np.clip(1-d*d,0,1)**.5; return np.where((d<1)[...,None],(c((196,176,140))*(.35+.85*k)[...,None])+70*np.clip(1-np.hypot((u%g)-g*.40,v-q*.38)/(g*.16),0,1)[...,None],np.where((d<1.25)[...,None],I*.4,I))

# ---------------------------------------------------------------- Gesicht
def gesicht(st,H,B,D,pos,nor,maske,rng):
    """Kopf aus dem Ort am Kopf gemalt; k: o Kopfpunkt, g Groesse, farbe, russ (Streifen quer ueber die Augen), bart, haar"""
    k=st.k; o=c(k['o']); g=k.get('g',1.); n1,n2=_rausch(rng,H,B,D); x,y,z=((pos-o)/g)[...,0],((pos-o)/g)[...,1],((pos-o)/g)[...,2]; vorn=nor[...,0]>.10; F=fa(k.get('farbe',(184,128,88))); I=np.ones((H,B,3))*F*(.86+.24*n1)[...,None]
    def fleck(cy,cz,ry,rz,f,s=1.,weich=.4):
        nonlocal I
        q=(np.clip((1-np.hypot((y-cy)/ry,(z-cz)/rz))/weich,0,1)*vorn*s)[...,None]; I=I*(1-q)+c(f,float)*q
    if k.get('russ'): b=np.clip((.24-np.abs(z-1.08+.05*np.sin(y*9)))*9,0,1)*vorn*k['russ']; I=I*(1-b[...,None])+c((34,28,26))*b[...,None]
    for v in(1,-1):
        fleck(v*.42,.66,.30,.16,F*.72,.7,.9); fleck(v*.31,1.09,.25,.15,F*.45,.7,.7); fleck(v*.31,1.08,.18,.085,(238,232,218),1.,.25); fleck(v*.30,1.08,.085,.09,k.get('auge',(70,120,110)),1.,.3); fleck(v*.30,1.08,.045,.05,(14,12,12)); fleck(v*.31,1.17,.24,.035,(26,18,16)); fleck(v*.34,1.33,.26,.05,k.get('brauen',(74,30,20)),.95); fleck(v*.12,.70,.06,.045,F*.4)
    fleck(0,.95,.08,.30,np.minimum(F*1.2,255),.6,.9); fleck(0,.36,.30,.085,k.get('mund',(140,62,50)),1.,.4); fleck(0,.37,.28,.018,(60,26,24)); fleck(0,.20,.22,.05,F*.62,.6,.9)
    if k.get('narbe'): I[(np.abs((y-.40)+(z-.8)*.30)<.03)&(np.abs(z-.72)<.36)&vorn]=(206,140,112)
    if k.get('bart'): b=((z<.50)&~((np.abs(z-.37)<.07)&(np.abs(y)<.26)&vorn))|((np.abs(y)>.5)&(z<1.0)&(x<.5)); I=np.where(b[...,None],c(k['bart'],float)*(.5+.9*n2)[...,None],I)
    s=(z>1.60+.15*np.abs(y))|((x<.05)&(z>.5)); I=np.where(s[...,None],fa(k.get('haar','rot'))*(.45+.8*n2)[...,None],I) if k.get('haar') else I
    r=np.clip((welle(rng,H,B,D*.55,D*.55,3)-.60)*5,0,1)*.5; return I*(1-r)[...,None]+c((56,44,36))*r[...,None]

# ---------------------------------------------------------------- Verkehrsschilder
GLYPH=dict(S='01110 10001 10000 01110 00001 10001 01110',T='11111 00100 00100 00100 00100 00100 00100',O='01110 10001 10001 10001 10001 10001 01110',P='11110 10001 10001 11110 10000 10000 10000',**{'6':'01110 10000 10000 11110 10001 10001 01110','0':'01110 10001 10011 10101 11001 10001 01110','3':'11110 00001 00001 01110 00001 00001 11110'})
def schrift(X,Y,t,b,h):
    """Maske eines kurzen Worts, Mitte 0, halbe Breite b, halbe Hoehe h"""
    M=np.zeros(X.shape,bool); n=len(t)*6-1; i=np.floor((X+b)/(2*b)*n).astype(int); j=np.floor((h-Y)/(2*h)*7).astype(int); ok=(i>=0)&(i<n)&(j>=0)&(j<7)
    for q,z in enumerate(t):
        G=np.array([[a=='1' for a in r] for r in GLYPH[z].split()]); s=i-6*q; m=ok&(s>=0)&(s<5); M[m]=G[j[m],s[m]]
    return M
def verkehr(st,H,B,D,pos,nor,maske,rng):
    """Schild als Scheibe (Halbmesser, Winkel): stop, einfahrt, tempo, dreieck, raute, pfeil; verbeult, rostig, durchschossen"""
    k=st.k; e=_u(H,B)[0]; q=(pos-k['o'])/k['r']; X,Y=q@k['e1'],q@k['e2']; n1,n2=_rausch(rng,H,B,D); art=k['art']; R,W,S,G_,L=c((196,34,24)),c((232,226,208)),c((30,28,28)),c((236,182,36)),c((34,92,164))      # e = 1 am Rand
    I=np.ones((H,B,3))
    if art=='stop': I=I*R; I=np.where((e>.88)[...,None],W,I); I=np.where(schrift(X,Y,'STOP',.66,.27)[...,None],W,I)
    elif art=='einfahrt': I=I*R; I=np.where((e>.92)[...,None],W,I); I=np.where(((np.abs(X)<.66)&(np.abs(Y)<.17))[...,None],W,I)
    elif art=='tempo': I=I*W; I=np.where((e>.72)[...,None],R,I); I=np.where(schrift(X,Y,k.get('zahl','60'),.42,.36)[...,None],S,I)
    elif art=='dreieck': I=I*W; I=np.where((e>.70)[...,None],R,I); I=np.where(((np.abs(X)<.07)&(Y>-.12)&(Y<.34)|(np.hypot(X,Y+.24)<.075))[...,None],S,I)
    elif art=='raute': I=I*G_; I=np.where((e>.74)[...,None],W,I); I=np.where((e>.94)[...,None],S,I)
    elif art=='pfeil': I=I*L; I=np.where((e>.92)[...,None],W,I); I=np.where((((np.abs(X)<.13)&(Y<.25)&(Y>-.62))|((Y>.05)&(np.abs(X)<(.66-Y)*.85)&(Y<.66)))[...,None],W,I)
    I=I*(.80+.30*n1)[...,None]; q=np.clip((n1*.6+n2*.6-.68)*8+np.clip(e-.86,0,1)*3*n2,0,1)[...,None]; I=I*(1-q)+c((140,72,34))*(.6+.7*n2)[...,None]*q
    for _ in range(k.get('loch',2)): p=rng.uniform(-.62,.62,2); d=np.hypot(X-p[0],Y-p[1])/k.get('lg',.075); I=np.where((d<1)[...,None],c((14,12,12)),np.where((d<1.7)[...,None],c((178,168,154)),I))
    return I
MALER=dict(tuch=tuch,team=team,leder=leder,haut=haut,wickel=wickel,haar=haar,reifen=reifen,blech=blech,stahl=stahl,messing=messing,flasche=flasche,glas=glas,tacho=tacho,glut=glut,schwarz=schwarz,seilwickel=seilwickel,seilstrick=seilstrick,holz=holz,klebeband=klebeband,nietgurt=nietgurt,gesicht=gesicht,verkehr=verkehr)
def male(st,H,B,D,pos,nor,maske,rng,schaden=0):
    I=MALER[st.stil](st,H,B,D,pos,nor,maske,rng)
    if st.stil not in('glut','schwarz'): I=malen.schatten(I*(.84+.20*np.clip(nor[...,2:3]*.8+.4,0,1.2)),pos,nor,D,getattr(st,'frei',False))
    return np.clip(I,0,255)
form.male=male
