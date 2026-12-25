"""Baukasten der BRICS-Infanterie: Oberflaechen, Koerper, Kleidung, Ausruestung und Waffen auf den Skeletten der Originale.

Gerechnet wird mit dem vorhandenen Werkzeug (Knochen, Schlaeuche, Atlas, Faltenlicht, Verschattung aus schrott/china/gla_inf);
Formen und Oberflaechen stehen alle hier. Leitform ist das Sechseck: Tarnmuster, Knieschoner, Abzeichen, Fahne.
Koordinaten: x vorn, y links, z oben, Ruhestellung mit seitlich gestreckten Armen. Waffen: x zum Lauf, z oben, Ursprung am Waffenknochen.

Eine Figur:  f=Soldat('AIRNGR_SKL',haut='braun'); f.rumpf_(...); f.hose(...); f.aermel(v,...); f.kopf_(...); f.helm(...); f.waffe_(...)
Alles mit dem Stoff 'team' wird Spielerfarbe. netz='NAME' an einem Stueck: eigenes Netz, das das Spiel ausblenden kann."""
import os,sys,math
_h=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.normpath(os.path.join(_h,'../schrott'))); sys.path.insert(0,_h) if _h not in sys.path else None
from inf_koerper import *                    # nur Rechnen: Mensch, loft, saeule, seil, block, Stueck, bewege, netzk, atlas, pose-Hilfen
import inf_koerper as _K, inf_malen as _M
F_.WAFFE.update({'AIRNGR_SKL':'BONE-GUN','AIRNGR_F_SKL':'BONE-GUN','NITHNT_SKL':'BONE_GUN'})

# ---------------------------------------------------------------- Farben
FARBE=dict(gruen=(134,138,98),oliv=(98,104,66),dunkeloliv=(66,71,47),khaki=(178,160,116),sand=(198,180,136),braun=(104,82,56),schwarz=(46,46,46),anthrazit=(66,68,68),bronze=(186,142,70),weiss=(232,230,218),kreuz=(34,132,70),orange=(222,122,34),grau=(126,132,130),gummi=(40,39,37),leder=(122,92,60),wildleder=(158,130,90),strick=(150,140,104))
HAUT=dict(hell=(222,172,134),oliv=(196,146,104),braun=(150,102,70),dunkel=(98,66,48))
TARN=dict(gruen=((134,138,98),(86,92,58),(176,164,118),(64,58,42)),sand=((172,152,108),(126,112,74),(192,174,128),(98,80,54)),wald=((96,104,66),(58,66,42),(136,132,88),(50,44,34)))     # Grund, Hauptfleck, heller Fleck, Tupfen
def fb(f): return c(FARBE.get(f,HAUT.get(f)) if isinstance(f,str) else f,float)
def _nn(rng,H,B,D): return welle(rng,H,B,D*1.7,D*1.7,3),welle(rng,H,B,D*.36,D*.36,3)
def _rand(st,maske,D,b=.10): return stil.kantenweite(st,maske,max(2,int(D*b*2)))[...,0]
def staub_(I,pos,n,k,hoch=3.6): a=np.clip((np.clip((hoch-pos[...,2])/hoch,0,1)*.62+.07)*(.35+1.1*n)*k,0,.70)[...,None]; return I*(1-a)+c((184,164,122))*a
def zellen(H,B,g):
    """Mitte der Sechseckzelle je Bildpunkt (Zeile, Spalte) und Abstand zum Rand"""
    yy,xx=np.mgrid[:H,:B].astype(float); a,b=xx/g,yy/(g*.866); j0=np.floor(b); best=np.full((H,B),1e9); z2=best.copy(); Y=np.zeros((H,B)); X=Y.copy()
    for dj in(0,1):
        j=j0+dj; i=np.round(a-(j%2)*.5)
        for di in(-1,0,1):
            cx,cy=(i+di+(j%2)*.5)*g,j*g*.866; d=np.hypot(xx-cx,yy-cy); m=d<best; z2=np.where(m,best,np.minimum(z2,d)); best=np.where(m,d,best); Y=np.where(m,cy,Y); X=np.where(m,cx,X)
    return np.clip(Y,0,H-1).astype(int),np.clip(X,0,B-1).astype(int),(z2-best)/g
def tarn_(pos,D,art,g=.19):
    """Tarnmuster aus Sechseckzellen; die Farbe kommt aus dem Ort am Koerper, darum laeuft es ueber Naehte weiter"""
    H,B=pos.shape[:2]; Y,X,_=zellen(H,B,max(3.,g*D)); q=pos[Y,X]; x,y,z=q[...,0],q[...,1],q[...,2]; F=TARN[art]; I=np.ones((H,B,3))*c(F[0],float); r=(np.sin(Y*12.9898+X*78.233)*43758.5453)%1-.5
    w=lambda u,o:np.sin(x*u*1.1+o)+np.sin(y*u+o*2.3+z*u*.55)+np.sin(z*u*1.25+o*.6-x*u*.5)
    for i,(u,o,gr,s) in enumerate(((1.7,1.3,.50,.8),(2.1,4.1,1.05,.8),(3.0,7.2,1.45,1.3))): I=np.where((w(u,o)+r*s>gr)[...,None],c(F[i+1],float),I)
    return I
def druck_(I,st,pos,nor,n2):
    """Aufdruck nach Ort: k['druck']=[(art,Mitte,Richtung,oben,Halbmesser)]: kreuz (weisses Feld, gruenes Kreuz), sechseck, feld"""
    for art,o,ax,ob,r,*f in st.k.get('druck',()):
        ax=ein(ax); u=c(ob,float); u=ein(u-ax*(u@ax)); e=np.cross(u,ax); q=pos-c(o,float); X,Y=np.abs(q@e)/r,np.abs(q@u)/r; m=((nor@ax)>.15)&(np.abs(q@ax)<r*1.6); s=np.maximum(X,X*.5+Y*.866); fein=(.86+.24*n2)[...,None]
        if art=='kreuz': I=np.where((m&(np.maximum(X,Y)<1.))[...,None],fb('weiss')*fein,I); I=np.where((m&(((X<.27)&(Y<.78))|((Y<.27)&(X<.78))))[...,None],fb('kreuz')*fein,I)
        elif art=='sechseck': I=np.where((m&(s<.90))[...,None],fb(f[0] if f else 'bronze')*fein,I); I=np.where((m&(s<.62))[...,None],fb(f[1])*fein if len(f)>1 else I*.6,I)
    return I
# ---------------------------------------------------------------- Oberflaechen
def b_tuch(st,H,B,D,pos,nor,maske,rng):
    """Kampfanzug: Tarnmuster oder glatt, Ripstop-Gewebe, Falten, Kappnaehte. k: farbe, tarn, naht, saum, streif, druck"""
    k=st.k; n1,n2=_nn(rng,H,B,D); yy,xx=np.mgrid[:H,:B]; I=tarn_(pos,D,k['tarn']) if k.get('tarn') else np.ones((H,B,3))*fb(k.get('farbe','gruen')); I=I*(.84+.30*n1)[...,None]*(.94+.12*n2)[...,None]; g=max(5,int(D*.20)); I*=np.where((xx%g==0)|(yy%g==0),.93,1.012)[...,None]; h=falten(st,H,B,D,rng)*k.get('falten',1.)
    for q in k.get('naht',(0.,.5)):
        d=np.abs((yy/H-q+.5)%1-.5)*H/D; h-=.04*strich(d,.05); I*=(1-.42*strich(d,.045))[...,None]; I*=(1+.22*(np.sin(xx*24/D)>0)*strich(np.abs(d)-.12,.03))[...,None]
    for q in k.get('saum',(0.,1.)): d=np.abs(xx-q*(B-1))/D; h+=.035*(d<.16); I*=(1-.45*strich(d-.18,.035))[...,None]
    for p,q,z in k.get('streif',()): e=slice(int(p*B),max(int(p*B)+2,int(q*B))); I[:,e]=fb(z)*(.8+.3*n2[:,e])[...,None]
    I=druck_(I,st,pos,nor,n2); L=licht(h,pos,D); I*=L[...,None]*(.86+1.4*np.clip(h,0,.11))[...,None]; I+=c((24,22,14))*np.clip(L-1.12,0,1)[...,None]
    o=np.clip((welle(rng,H,B,D*.8,D*.8,3)-.63)*6,0,1)*.40; I*=(1-.5*o)[...,None]; return staub_(I,pos,n1,k.get('staub',1.))
def b_nylon(st,H,B,D,pos,nor,maske,rng):
    """Taschen- und Westengewebe: grobe Webung, eingefasste Kante mit Steppnaht; molle: Schlaufenbaender in Reihen"""
    k=st.k; n1,n2=_nn(rng,H,B,D); yy,xx=np.mgrid[:H,:B]; I=tarn_(pos,D,k['tarn']) if k.get('tarn') else np.ones((H,B,3))*fb(k.get('farbe','oliv')); I=I*(.86+.26*n1)[...,None]*(.90+.20*n2)[...,None]*(1+.055*(((xx+yy)%2)*2-1))[...,None]; h=falten(st,H,B,D,rng)*k.get('falten',.30)
    if k.get('molle'):
        t=k['molle'] if k['molle']>.1 else .46; q=(pos[...,2]/t)%1; l=np.where(np.abs(nor[...,0])>np.abs(nor[...,1]),pos[...,1],pos[...,0]); v=np.abs(nor[...,2])<.6; b=v&(q>.12)&(q<.68); h+=.05*b; I[b]*=1.13; I*=np.where(v&(np.abs(q-.12)<.05)|v&(np.abs(q-.68)<.05),.55,1.)[...,None]; I*=np.where(b&(np.abs((l/.52)%1-.5)<.07),.58,1.)[...,None]
    I=druck_(I,st,pos,nor,n2); d=_rand(st,maske,D,.12); I=np.where((d<.30)[...,None],I*.66,np.where((d<.48)[...,None],I*1.22+6,I)); m=(d>.62)&(d<.80)&((np.sin(xx*22/D)+np.sin(yy*22/D))>.35); I[m]=I[m]*1.35+10; I*=licht(h,pos,D)[...,None]; return staub_(I,pos,n1,k.get('staub',.9))
def b_gurt(st,H,B,D,pos,nor,maske,rng):
    """Gurtband: Laengsrippen, dunkle Kanten"""
    n1,n2=_nn(rng,H,B,D); y=(np.arange(H)[:,None]/max(1,H-1) if H<=B else np.arange(B)[None,:]/max(1,B-1))*np.ones((H,B)); I=np.ones((H,B,3))*fb(st.k.get('farbe','dunkeloliv'))*(.84+.30*n2)[...,None]; r=np.minimum(y,1-y); I*=np.where(r<.13,.58,np.where(np.abs(r-.26)<.05,1.30,1.))[...,None]; return staub_(I,pos,n1,.8)
def b_kunst(st,H,B,D,pos,nor,maske,rng):
    """lackierter Kunststoff und Blech: Farbe, Kratzer, blanke Kanten, 'ring': Farbringe, 'warn' Warnstreifen, 'rille' Griffrillen"""
    k=st.k; n1,n2=_nn(rng,H,B,D); yy,xx=np.mgrid[:H,:B]; I=(tarn_(pos,D,k['tarn'],.24) if k.get('tarn') else np.ones((H,B,3))*fb(k.get('farbe','oliv')))*(.86+.22*n1)[...,None]*(.94+.12*n2)[...,None]
    if k.get('rille'): q=(xx/D/k['rille'])%1; I*=np.where(q<.40,.52,1.10)[...,None]
    for p,q,z in k.get('ring',()):
        e=np.s_[:,int(p*B):max(int(p*B)+2,int(q*B))]; I[e]=np.where((((yy+xx)//max(3,int(D*.34)))%2==0)[e][...,None],c((226,176,44)),c((36,34,32)))*(.82+.3*n2[e])[...,None] if z=='warn' else fb(z)*(.84+.28*n2[e])[...,None]
    I=druck_(I,st,pos,nor,n2)
    for _ in range(int(H*B/max(1,D*D)*k.get('kratzer',.5))): y,x=int(rng.integers(0,H)),int(rng.integers(0,B)); l=max(3,int(D*rng.uniform(.10,.34))); I[y,x:x+l]=I[y,x:x+l]*.55+76
    if st.zu and k.get('glanz',1): y=yy/max(1,H-1); I*=(.88+.30*np.exp(-((y-.34)/.16)**2))[...,None]
    d=_rand(st,maske,D,.08); I=np.where((d<.35)[...,None],I*1.32+20,np.where((d<.75)[...,None],I*.74,I)); return staub_(I,pos,n1,k.get('staub',.6))
def b_stahl(st,H,B,D,pos,nor,maske,rng):
    """bruenierter Stahl: Laengsglanz, blanke Kanten; farbe, rille, ringe"""
    k=st.k; n1,n2=_nn(rng,H,B,D); yy,xx=np.mgrid[:H,:B]; I=np.ones((H,B,3))*fb(k.get('farbe',(76,79,82)))*(.76+.36*n2)[...,None]
    if st.zu: y=yy/max(1,H-1); I*=(.72+.74*np.exp(-((y-.36)/.13)**2))[...,None]
    if k.get('rille'): q=(xx/D/k['rille'])%1; I*=np.where(q<.42,.42,1.14)[...,None]
    for p in k.get('ringe',()): I*=(1-.6*strich(np.abs(xx-p*B)/D,.05))[...,None]
    d=_rand(st,maske,D,.07); I=np.where((d<.5)[...,None],I*1.55+26,I); return staub_(I,pos,n1,.45)
def b_leder(st,H,B,D,pos,nor,maske,rng):
    """Wildleder der Stiefel und Handschuhe; 'schnur': Schnuerung vorn"""
    k=st.k; n1,n2=_nn(rng,H,B,D); I=np.ones((H,B,3))*fb(k.get('farbe','wildleder'))*(.76+.40*n1)[...,None]*(.90+.20*n2)[...,None]; h=falten(st,H,B,D,rng)*.42; I*=licht(h,pos,D)[...,None]
    if 'schnur' in k:
        y0=k['schnur']; v=(nor[...,0]>.45)&(np.abs(pos[...,1]-y0)<.26); q=(pos[...,2]*3.4+np.abs(pos[...,1]-y0)*1.2)%1; I=np.where(v[...,None],I*.62,I); I=np.where((v&(q<.34))[...,None],c((58,50,38)),I)
    d=_rand(st,maske,D,.12); I=np.where((d<.28)[...,None],I*1.25+8,I); return staub_(I,pos,n1,k.get('staub',.55),2.6)
def b_sohle(st,H,B,D,pos,nor,maske,rng): n1,n2=_nn(rng,H,B,D); yy,xx=np.mgrid[:H,:B]; g=max(4,int(D*.30)); I=np.ones((H,B,3))*fb('gummi')*(.8+.4*n2)[...,None]; I*=np.where(((xx+yy)%g)<g*.35,.5,1.15)[...,None]; return staub_(I,pos,n1,.6,3.)
def b_strick(st,H,B,D,pos,nor,maske,rng):
    """Strick oder Vlies: Rippen quer"""
    n1,n2=_nn(rng,H,B,D); xx=np.arange(B)[None,:]/D; I=np.ones((H,B,3))*fb(st.k.get('farbe','strick'))*(.80+.25*n1)[...,None]*(.80+.34*np.abs(np.sin(xx*16)))[...,None]*(.86+.28*n2)[...,None]; return I
def b_haut(st,H,B,D,pos,nor,maske,rng): n1,n2=_nn(rng,H,B,D); return np.ones((H,B,3))*fb(st.k.get('farbe',HAUT['oliv']))*(.86+.24*n1)[...,None]*(.94+.10*n2)[...,None]
def b_glas(st,H,B,D,pos,nor,maske,rng):
    """Brillen- und Zielglas: dunkel getoent, schraege Spiegelung"""
    n1,n2=_nn(rng,H,B,D); x=np.arange(B)[None,:]/max(1,B-1); y=np.arange(H)[:,None]/max(1,H-1); I=np.ones((H,B,3))*fb(st.k.get('farbe',(48,62,66)))*(.75+.5*n1)[...,None]; q=x+y*.8
    if st.zu: m=st.P.reshape(-1,3); a=m.mean(0); r=np.linalg.norm(m-a,axis=1).max(); q=((pos-a)@c((.0,.55,.85)))/r*.75+.45; I*=np.where(np.linalg.norm(pos-a,axis=2)>r*.86,.5,1.)[...,None]      # runde Linse: gerade Spiegelung nach Ort
    s=np.exp(-((q-.62)/.09)**2)+.55*np.exp(-((q-1.02)/.05)**2); return I+c((150,166,166))*(s*np.ones((H,B)))[...,None]
def b_team(st,H,B,D,pos,nor,maske,rng):
    """Spielerfarbe: Tuch mit Falten, 'hart': lackierte Flaeche, 'streif': dunkle Linien. Nur Helligkeit"""
    k=st.k; n1,n2=_nn(rng,H,B,D); I=np.ones((H,B))*222*(.90+.15*n1)*(.95+.10*n2); d=_rand(st,maske,D,.10)
    if k.get('hart'): I=np.where(d<.35,I*1.12,np.where(d<.75,I*.78,I)); I*=1-.12*np.clip((n2-.68)*8,0,1)
    else: h=falten(st,H,B,D,rng)*k.get('falten',1.); I*=1+.62*(licht(h,pos,D)-1); I=np.where(d<.40,I*.74,I)
    if k.get('muster'): Y,X,r=zellen(H,B,max(6.,.42*D)); I*=np.where(r<.16,.82,1.)       # Tuch mit Wabenlinien
    return np.repeat(np.clip(I,56,252)[...,None],3,2)
def b_gesicht(st,H,B,D,pos,nor,maske,rng):
    """Gesicht nach Ort gemalt; k: o, g, farbe, haar, bart ('voll','stoppel','schnauz'), falten"""
    k=st.k; o=c(k['o']); g=k.get('g',1.); n1,n2=_nn(rng,H,B,D); x,y,z=[((pos-o)/g)[...,i] for i in range(3)]; v=nor[...,0]>.10; F=fb(k.get('farbe','oliv')); I=np.ones((H,B,3))*F*(.90+.16*n1)[...,None]; ha=c(k.get('haar',(34,27,23)),float)
    def t(cy,cz,ry,rz,f,s=1.,w_=.4):
        nonlocal I
        q=(np.clip((1-np.hypot((y-cy)/ry,(z-cz)/rz))/w_,0,1)*v*s)[...,None]; I=I*(1-q)+c(f,float)*q
    for e in(1,-1):
        t(e*.42,.68,.26,.22,np.minimum(F*c((1.12,.88,.82)),255),.5,.9); t(e*.31,1.10,.27,.17,F*.55,.75,.8); t(e*.72,.62,.18,.5,F*.62,.55,.9)
        t(e*.31,1.08,.19,.075,(236,230,220),1.,.25); t(e*.30,1.08,.085,.082,(62,42,28),1.,.3); t(e*.30,1.085,.04,.045,(12,10,10)); t(e*.31,1.155,.23,.034,(30,22,20)); t(e*.33,1.31,.25,.052,ha,.95); t(e*.12,.69,.065,.045,F*.42)
        if k.get('falten'): t(e*.36,.50,.05,.20,F*.62,.7,.8)
    t(0,.94,.085,.30,np.minimum(F*1.20,255),.6,.9); t(0,.35,.29,.075,F*c((.92,.62,.58)),1.,.4); t(0,.36,.27,.017,F*.35)
    ba=k.get('bart')
    if ba=='voll': b=((z<.52)&~((np.abs(z-.35)<.075)&(np.abs(y)<.27)&v))|((np.abs(y)>.52)&(z<1.0)&(x<.45)); I=np.where(b[...,None],ha*(.7+.9*n2)[...,None],I)
    if ba in('voll','schnauz'): t(0,.515,.34,.075,ha*1.05,1.,.3)
    if ba=='stoppel': t(0,.28,.66,.46,F*.52+ha*.12,.6,.7)
    s=(z>1.60+.15*np.abs(y))|((x<.03)&(z>.5))|((np.abs(y)>.62)&(x<.25)&(z>1.0)); I=np.where(s[...,None],ha*(.7+.8*n2)[...,None],I); return I
def b_haar(st,H,B,D,pos,nor,maske,rng): n1,n2=_nn(rng,H,B,D); y=np.arange(H)[:,None]/D; return np.ones((H,B,3))*fb(st.k.get('farbe',(34,27,23)))*(.6+.8*np.abs(np.sin(y*14+n1*6)))[...,None]*(.8+.4*n2)[...,None]
_M.MALER.update(tuch=b_tuch,nylon=b_nylon,band=b_gurt,kunst=b_kunst,stahl=b_stahl,leder=b_leder,sohle=b_sohle,strick=b_strick,haut=b_haut,glas=b_glas,team=b_team,gesicht=b_gesicht,haar=b_haar)

# ---------------------------------------------------------------- Teile
def T_(S): return S if isinstance(S,list) else [S]
def walze(o,ax,P,stoff,n=12,**k): return [form.dreh(o,ax,P,stoff,n,**k)]
def deckel(o,ax,r,stoff,n=12,**k): return [form.scheibe(o,ax,r,stoff,n,**k)]
def roehre(x0,x1,r,stoff='stahl',y=0,z=0,n=10,offen=0,f=.05,**k):
    """Rohr laengs x mit gebrochenen Kanten und Stirnflaechen"""
    S=walze((x0,y,z),(1,0,0),[(0,r-f),(f,r),(x1-x0-f,r),(x1-x0,r-f)],stoff,n,**k)+deckel((x0,y,z),(-1,0,0),r-f,stoff,n,dichte=.5,**({q:k[q] for q in k if q=='farbe'})); return S+(deckel((x1,y,z),(1,0,0),r-f,stoff,n,dichte=.6,**({q:k[q] for q in k if q=='farbe'}))+deckel((x1+.012,y,z),(1,0,0),(r-f)*.68,'schwarz',8,dichte=.4) if offen else deckel((x1,y,z),(1,0,0),r-f,stoff,n,dichte=.5,**({q:k[q] for q in k if q=='farbe'})))
def quader(m,g,stoff,fase=.08,**k): return F_.block(m,g,stoff,fase,**k) if min(g)>.16 else bewege(form.kiste((0,0,0),g,stoff,glatt=False,**{q:v for q,v in k.items() if q not in('dreh_','neig','roll')}),m,k.get('dreh_',0),k.get('neig',0),k.get('roll',0))
def umriss(U,b,stoff,cy=0,**k): return F_.profil(U,b,stoff,cy,**k)
def strang(P,r,stoff='kunst',n=5,**k): return [F_.seil(P,r,stoff,n,**k)]
def zug(P,n):
    """glatte Kurve durch die Punkte"""
    P=c(P,float); Q=np.concatenate([[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]]); O=[]
    for t in np.linspace(0,len(P)-1-1e-6,n): i=int(t); u=t-i; a,b,d,e=Q[i:i+4]; O.append(.5*(2*b+(d-a)*u+(2*a-5*b+4*d-e)*u*u+(3*b-a-3*d+e)*u**3))
    return c(O)
def sechs(o,ax,r,d,stoff,oben=(0,0,1),rand=None,tief=.04,**k):
    """sechseckige Platte: Flaeche, Fase, Rand"""
    o,ax=c(o,float),ein(ax); u=c(oben,float); u=ein(u-ax*(u@ax)); e=np.cross(u,ax); R=lambda q,t:[o+ax*t+(e*math.cos(a)+u*math.sin(a))*q for a in np.linspace(0,2*math.pi,7)]
    return [Stueck([R(.02,d),R(r*.84,d),R(r,d*.45)],stoff,('dir',*ax),zu=True,glatt=False,**k),Stueck([R(r,d*.45),R(r*.97,-tief)],rand or stoff,'aussen',zu=True,glatt=False,**{**k,'dichte':.5})]
def packtasche(g,stoff='nylon',klappe=.42,schnalle=1,rund=3.6,n=10,**k):
    """Tasche, Vorderseite +x: Koerper unten bauchig, Deckel mit Einfassung, Schnalle"""
    x,y,z=[q/2 for q in g]; S=[saeule([(-z,0,0,x*.5,x*.8,y*.84),(-z*.80,0,0,x*1.08,x,y*1.02),(z*.55,0,0,x,x,y),(z*.94,0,0,x*.90,x,y*.96),(z,0,0,.03,x*.9,y*.90)],stoff,n=n,p=rund,**k)]
    if klappe: u=z*2*klappe; S+=[Stueck([[(-x*.8,q*y*1.05,z*1.03) for q in(-1,0,1)],[(x*.75,q*y*1.07,z*1.05) for q in(-1,0,1)],[(x*1.20,q*y*1.07,z*.80) for q in(-1,0,1)],[(x*1.26,q*y*1.03,z-u) for q in(-1,0,1)]],stoff,(0,0,-z),**{q:v for q,v in k.items() if q!='druck'})]
    if schnalle: S+=quader((x*1.28,0,z*(1-2*klappe)+.03),(.09,min(.24,y*.6),.20),'kunst',.02,farbe='schwarz',dichte=.6)
    return S
def flasche_(l=1.1,r=.36,farbe='dunkeloliv'): return walze((0,0,-l/2),(0,0,1),[(0,r*.6),(.06,r),(l*.72,r),(l*.86,r*.55)],'nylon',9,farbe=farbe)+walze((0,0,l*.34),(0,0,1),[(0,r*.5),(.20,r*.5),(.24,r*.3)],'kunst',8,farbe='schwarz')
def funkgeraet(ant=2.6): return quader((0,0,0),(.42,.66,1.35),'kunst',.07,farbe='anthrazit')+quader((.22,0,.28),(.05,.42,.34),'glas',.02,farbe=(120,140,90))+walze((0,.20,.66),(0,0,1),[(0,.09),(.2,.08),(ant*.5,.045),(ant,.03)],'kunst',5,farbe='schwarz')+walze((0,-.18,.66),(0,0,1),[(0,.10),(.16,.10)],'kunst',7,farbe='schwarz',rille=.05)
def granate_(): return walze((0,0,-.34),(0,0,1),[(0,.10),(.08,.24),(.40,.27),(.58,.16),(.72,.13)],'kunst',8,farbe='dunkeloliv',ring=((.34,.46,(196,166,60)),))+strang([(.0,.12,.38),(.05,.24,.30),(.05,.27,-.05)],.045,'stahl',4)

class Soldat(Figur):
    def __init__(s,skl,breit=1.,haut='oliv',frau=False): super().__init__(skl,breit,'normal',frau,HAUT[haut] if isinstance(haut,str) else haut); s.starr=[]; s.hr=(.98,1.14,1.00,1.12,2.60)
    def linie(s):
        x,h,S,b=s.x,s.hz,s.sz,s.b; return [(h-.75,x,.90,1.00,1.10*b),(h+.05,x,.95,1.03,1.16*b),(h+1.1,x,.93,.88,1.11*b),(h+1.9,x,1.05,.95,1.27*b),(h+2.75,x,1.15,1.07,1.46*b),(S-.35,x,1.03,1.08,1.56*b),(S+.30,x,.74,.88,1.38*b),(S+.72,x,.50,.62,.76*b)]
    # ------------------------------------------------------------ Kleidung
    def anzug(s,aus=0,**k): s.rumpf('tuch',aus=aus,**k); s.rueckhals(); return s
    def rueckhals(s): return s
    def jacke(s,l=1.0,weit=.10,oben=.62,**k):
        """Schoss der Feldbluse unter dem Koppel"""
        s._sp([(s.hz+oben,s.x,0,1.03,1.05,1.18*s.b,'BECKEN'),(s.hz-.05,s.x,0,1.08+weit*.5,1.14+weit*.5,1.24*s.b+weit*.5,'BECKEN'),(s.hz-l,s.x,0,1.06+weit,1.14+weit,1.24*s.b+weit,'BECKEN'),(s.hz-l-.02,s.x,0,.86,.94,1.02*s.b,'BECKEN')],'tuch',n=18,**{**dict(naht=(.25,.75),saum=()),**k}); return s
    def kragen_(s,h=.42,weit=.08,stoff='tuch',offen=.0,**k):
        x=(s.o['BRUST'][0]+s.k[0])/2-.02; z=s.sz+.42; s._sp([(z,x-.06,0,.68+weit,.76+weit,.82+weit,'BRUST'),(z+h,x+.02,0,.66+weit-offen,.70+weit,.72+weit,'BRUST'),(z+h+.02,x+.02,0,.54,.58,.60,'BRUST'),(z+h*.4,x,0,.50,.54,.56,'BRUST')],stoff,n=14,**k); return s
    def tuch_hals(s,stoff='team',r=.20,knoten=1,zipfel=0,**k):
        """gewickeltes Halstuch: zwei Wuelste, Knoten, vorn ein Dreieck auf der Brust"""
        x=(s.o['BRUST'][0]+s.k[0])/2-.02; h=s.sz+.44
        for i,(dz,q) in enumerate(((0,.12),(.26,.0))): s._sp([(h+dz-.20,x-.04,0,.80+q,.90+q,.92+q,'BRUST'),(h+dz-.04,x-.01+.02*i,0,.90+r+q,.94+r+q,.98+r+q,'BRUST'),(h+dz+.12,x+.01,0,.88+r+q,.90+r+q,.94+r+q,'BRUST'),(h+dz+.26,x+.02,0,.70+q,.74+q,.76+q,'BRUST')],stoff,n=14,**k)
        if zipfel: G=[[s.huelle(s.sz+.25-t*zipfel,w*(1-t*.88),.30-.05*t+.05*math.sin(w*.2)) for w in np.linspace(-52,52,7)] for t in(0,.35,.7,1.)]; s.dazu(beid(G,stoff,(s.x,0,s.sz-.8),**k),'BRUST')
        if knoten: p=c((x-1.12,.25,h+.05)); s.dazu([F_.kugel(p,(.26,.30,.24),stoff,8,4,**k)]+[q for v in(-1,1) for q in beid([[p+(-.10,v*.05,.0),p+(-.10,v*.30,.05)],[p+(-.42,v*.10-.05,-.55),p+(-.42,v*.10+.32,-.50)],[p+(-.40,v*.18-.02,-1.15),p+(-.40,v*.18+.26,-1.0)]],stoff,('dir',-1,0,.2),**k)],'BRUST')
        return s
    def aermel(s,v,stoff='tuch',lang=1.,weit=1.,dick=1.,hand='leder',handfarbe='leder',schoner=None,schonerfarbe='schwarz',manschette=1,handg=1.,**k):
        """Aermel mit Stauchfalten; lang<1 aufgekrempelt; Handschuh mit Knoechelschutz; schoner: Ellbogenschoner"""
        a,b,h,A,H,d,e1,e2=s.achse(v); hat=s.i[b] is not None; E=s.o[b] if hat else (A+H)/2+c((-.10,0,0)); D=dick*(.86 if s.frau else 1.); L1,L2=np.linalg.norm(E-A),np.linalg.norm(H-E); ub=b if hat else h; R=lambda m,r,kn,p=2.15:(m,e1,e2,r*D,r*D,r*D,p,s.i[kn]); w=weit
        S=loft([R(A-d*.50,.16,a),R(A-d*.38,.52,a),R(A-d*.05,.78*w,a),R(A+d*.42,.80*w,a),R(A+d*L1*.36,.72*w,a),R(A+d*L1*.52,.75*w,a),R(A+d*L1*.70,.65*w,a),R(A+d*L1*.88,.68*w,a),R(E+d*.10,.58*w,a),R(E+d*.32,.34,a),R(E+d*.40,.04,a)],stoff,12,**{**dict(naht=(.75,)),**k}); s.dazu(S,a)
        if lang>=1: U=[R(E-d*.40,.10,ub if hat else a),R(E-d*.30,.40,ub if hat else a),R(E-d*.06,.56*w,ub if hat else a),R(E+d*L2*.22,.62*w,ub if hat else a),R(E+d*L2*.40,.55*w,ub),R(E+d*L2*.58,.57*w,ub),R(E+d*L2*.76,.46*w,ub),R(H-d*.26,.44,ub),R(H-d*.22,.30,ub)]
        else:
            U=[R(E-d*.40,.10,ub if hat else a),R(E-d*.30,.38,ub if hat else a),R(E-d*.06,.50,ub if hat else a),R(E+d*L2*.25,.52,ub if hat else a),R(E+d*L2*.60,.42,ub),R(H-d*.05,.35,h)]
        q=loft(U,stoff if lang>=1 else 'haut',12,**({**dict(naht=(.75,)),**k} if lang>=1 else dict(farbe=s.hautf)))
        if not hat: q.P[:4]-=.6*((q.P[:4]-E)@c((1.,0,0)))[...,None]*d
        s.dazu(q,ub)
        if lang<1: s.dazu(loft([R(E+d*t,r*w,ub if hat else a) for t,r in((-.10,.52),(-.08,.66),(.14,.70),(.36,.66),(.38,.50))],stoff,12,**{**k,'naht':()}),a)
        g=handg*(.88 if s.frau else 1.06); ob=ein(c((0,0,1.))-d*d[2]); K_=s.i[h]; hf=s.hautf if hand=='haut' else fb(handfarbe); X=lambda x,y,z:H+(d*x+e1*y+ob*z)*g
        Q=[loft([(X(x,0,z),e1,ob,r1*g,r1*g,r2*g,2.8,K_) for x,z,r1,r2 in((-.30,0,.40,.37),(-.10,0,.36,.33),(.10,.02,.42,.28),(.46,.03,.48,.27),(.78,-.02,.46,.23),(.86,-.05,.28,.10))],hand,10,farbe=hf,dichte=1.2)]
        for i in range(4): y=.345-.23*i; l=(1.,1.07,1.03,.90)[i]; Q+=strang([X(.66*l,y,.01),X(1.06*l,y,-.04),X(1.20*l,y,-.36),X(.94*l,y,-.62)],.128*g,hand,5,farbe=hf,dichte=.9)
        Q+=strang([X(.08,.26,-.02),X(.36,.56,-.12),X(.68,.60,-.32),X(.88,.42,-.46)],.145*g,hand,5,farbe=hf)
        if hand!='haut': Q+=quader(X(.62,0,.26),(.34*g,.86*g,.12),'kunst',.03,farbe='schwarz',dreh_=math.degrees(math.atan2(d[1],d[0])),dichte=.7)+([loft([R(H-d*.50,.40,h),R(H-d*.48,.51,h),R(H-d*.22,.49,h),R(H-d*.20,.36,h)],hand,11,farbe=hf*.8)] if manschette else [])
        s.dazu(Q,h)
        if schoner:
            hn=ein(-e1-ob*.10); G=[[E+d*t+(hn*math.cos(w_)+ob*math.sin(w_))*(.64*w*D+q) for w_ in np.radians((-78,-50,0,50,78))] for t,q in((-.46,.02),(-.34,.13),(0,.17),(.34,.13),(.46,.02))]; s.dazu([Stueck(G,schoner,tuple(E),farbe=schonerfarbe)],a)
        return s
    def armband(s,v,t=.42,l=.75,r=.80,stoff='team',**k):
        a,b,h,A,H,d,e1,e2=s.achse(v); E=s.o[b] if s.i[b] is not None else (A+H)/2; m=A+(E-A)*t; s.dazu(loft([(m+d*q,e1,e2,w,w,w,2.15,s.i[a]) for q,w in((-l/2-.02,r-.12),(-l/2,r),(l/2,r),(l/2+.02,r-.12))],stoff,13,**k),a); return m+ein(c((0,0,1.))-d*d[2])*r
    def schulterplatte(s,v,stoff='team',l=1.55,r=.98,von=-105,bis=105,rand='band',**k):
        """gewoelbte Platte ueber Schulter und Oberarm; haengt im Stand aussen und ist von oben zu sehen"""
        a,b,h,A,H,d,e1,e2=s.achse(v); ob=ein(c((0,0,1.))-d*d[2]); W=np.radians(np.linspace(von,bis,9)); G=[[A+d*t+(e1*math.sin(w)+ob*math.cos(w))*q*(1-.10*abs(math.sin(w))) for w in W] for t,q in((-.52,.56),(-.34,.86),(.05,r),(.6,r),(l-.10,r-.04),(l,r-.12))]
        s.dazu(beid(G,stoff,tuple(A+d*.4-ob*.2),innen='schwarz',dicke=.09,**k),a)
        if rand: q=c(G[4]); s.dazu([Stueck([q+(q-A-d*(l-.1))*.05-d*.10,q+(q-A-d*(l-.1))*.05+d*.10],rand,tuple(A+d*l),dichte=.8)],a)
        return s
    def hose(s,stoff='tuch',weit=1.,dick=1.,schaft=1.9,stiefel='wildleder',sohle=.30,taschen=1,ueber=1,gamasche=None,**k):
        """Feldhose mit Beintaschen, ueber dem Stiefel gebauscht; Schnuerstiefel mit Gummikappe"""
        for v,T,W,Fu,Z in((1,'LS','LW','LF','LZ'),(-1,'RS','RW','RF','RZ')):
            A,Fo=s.o[T],s.o[Fu]; hat=s.i[W] is not None; Kn=s.o[W] if hat else A+(Fo-A)*.52+c((.24,0,0)); D=dick*(.90 if s.frau else 1.); zz=Z if s.i[Z] is not None else Fu; wk=W if hat else Fu; R=lambda m,r,h,q,kn,p=2.25:(m,(1,0,0),(0,1,0),r*D,h*D,q*D,p,s.i[kn]); l=lambda t:A+(Kn-A)*t+c((0,v*.10,0)); u=lambda t:Kn+(Fo-Kn)*t+c((0,v*.08,0)); w=weit; LU=np.linalg.norm(Fo-Kn); t0=max(.18,1-(schaft if hat else min(schaft,1.25))/LU)
            O=[R(l(-.07),.84,1.00,.76,'BECKEN'),R(l(.12),.87,1.00,.81,T),R(l(.34),.82*w,.86*w,.78*w,T),R(l(.54),.78*w,.82*w,.76*w,T),R(l(.70),.70*w,.76*w,.70*w,T),R(l(.86),.72*w,.70*w,.70*w,T),R(l(.99),.68*w,.64*w,.66*w,T)]
            U=[R(u(.12),.64*w,.70*w,.65*w,wk if hat else T),R(u(t0*.62),.60*w,.76*w,.66*w,wk if hat else T),R(u(t0*.88),.66*w,.84*w,.72*w,wk),R(u(t0+.05),.64*w,.80*w,.70*w,wk),R(u(t0+.10),.48,.56,.50,wk)]
            if not hat:                                         # kein Wadenknochen: Oberschenkel endet am Knie, ab Stiefelrand fest am Fuss; dazwischen gerade Bahn, kein Ring ragt ueber das Knie hinaus
                O[5:]=[R(l(.84),.70*w,.70*w,.70*w,T),R(l(.93),.70*w,.68*w,.68*w,T)]; U=[R(u(.03),.68*w,.68*w,.68*w,T),R(u(t0-.03),.64*w,.78*w,.70*w,wk),R(u(t0+.04),.65*w,.78*w,.70*w,wk),R(u(t0+.09),.63*w,.74*w,.67*w,wk),R(u(t0+.12),.60*w,.70*w,.64*w,wk),R(u(t0+.15),.46,.54,.48,wk)]
            q=loft(O+U,stoff,13,**{**dict(naht=(.25,.75),saum=(0.,)),**k}); s.dazu(q,T)
            if not hat:
                for i,e in((5,.20),(6,.50),(7,.92),(8,-.12)): m=q.P[i,:-1].mean(0); q.P[i,:,2]-=e*(q.P[i,:,0]-m[0])
                s.dazu(F_.kugel(tuple(Kn+c((-.02,v*.09,0))),(.64*w*D,.62*w*D,.66*w*D),stoff,11,7,**{**k,'naht':(),'saum':()}),T)      # Kniekugel fuellt den Knick
            if taschen: S=packtasche((.26,.92,1.05),'tuch' if stoff=='tuch' else stoff,.34,0,4,8,**{**k,'naht':(),'saum':()}); s.dazu(bewege(S,l(.60)+c((-.05,v*.80*w*D,0)),v*90),T)
            B=[R(u(t0-.02),.50,.58,.52,wk),R(u(t0+.04),.58,.68,.60,wk),R(u(t0+(1-t0)*.5),.54,.60,.54,wk),R(u(.95),.56,.60,.55,Fu),R(u(1.06),.52,.56,.52,Fu)]; s.dazu(loft(B,'leder',11,farbe=stiefel,schnur=u(.8)[1]),wk); X=[]
            for x,o,b_ in((-.78,.34,.05),(-.74,.60,.38),(-.52,.92,.52),(.02,1.06,.58),(.50,.86,.66),(1.05,.68,.74),(1.60,.60,.69),(2.0,.42,.48),(2.10,.20,.30)): h=o*D*.95; X.append([(Fo[0]+x*D,Fo[1]+v*.06+b_*D*.90*np.sign(math.cos(t))*abs(math.cos(t))**.75,sohle-.08+(h-sohle+.24)*max(0,math.sin(t))**.70) for t in np.linspace(0,2*math.pi,11)])
            st=Stueck(X,'leder',(Fo[0]+.4,Fo[1],.3),zu=True,farbe=stiefel,schnur=Fo[1]+v*.06); st.K=[s.i[Fu]]*6+[s.i[zz]]*3; s.dazu(st,Fu)
            U_=[(-.86,.30),(-.72,.46),(0,.56),(.55,.67),(1.20,.74),(1.75,.70),(2.12,.47),(2.24,.20)]; Q=[(x,b_) for x,b_ in U_]+[(x,-b_) for x,b_ in U_[::-1]]; Q.append(Q[0]); q=Stueck([[(Fo[0]+x*D,Fo[1]+v*.06+b_*D*f_,z) for x,b_ in Q] for z,f_ in((-.08,.92),(.04,.98),(sohle,.96))],'sohle',(Fo[0]+.6,Fo[1],sohle/2),zu=True); q.KP=c([[s.i[zz if x>1.1 else Fu] for x,_ in Q]]*3); s.dazu(q,Fu)
            k_=F_.kugel((Fo[0]+1.62*D,Fo[1]+v*.06,sohle-.05),(.62*D,.70*D,.42*D),'sohle',9,3,0,80); s.dazu([k_],zz)          # Gummikappe
        return s
    def knie_(s,farbe='schwarz',stoff='kunst',gurt='dunkeloliv',seite=(1,-1),g=1.,**k):
        """Knieschoner: sechseckige Schale auf Polster, zwei Baender"""
        for v in seite:
            T,W,Fu=('LS','LW','LF') if v>0 else ('RS','RW','RF'); A,Fo=s.o[T],s.o[Fu]; K_=s.o[W] if s.i[W] is not None else A+(Fo-A)*.52+c((.24,0,0)); m=K_+c((.02,v*.10,.10))
            P=[[m+c(((.78*g+q)*math.cos(w),(.78*g+q)*math.sin(w),z)) for w in np.radians((-62,-34,0,34,62))] for z,q in((-.72,-.02),(-.55,.08),(0,.13),(.50,.08),(.68,-.02))]; s.dazu([Stueck(P,'nylon',tuple(m),farbe=gurt)]+sechs(m+c((.84*g,0,.0)),(1,0,.04),.60*g,.18,stoff,tief=.36,farbe=farbe,**k),T)
            for z in(-.40,.36): s.dazu(walze(m+c((0,0,z-.09)),(0,0,1),[(0,.70*g),(.02,.755*g),(.16,.755*g),(.18,.70*g)],'band',11,farbe=gurt,dichte=.7),T)
        return s
    # ------------------------------------------------------------ Weste, Gurte, Taschen
    def tafel_(s,z0,z1,w0,w1,aus,dick,stoff,n=5,m=9,oben=1.,kn='BRUST',**k):
        """feste Platte auf dem Rumpf mit umgelegtem Rand; oben: Breite oben zu unten"""
        Z=np.linspace(z0,z1,n); W=np.linspace(0,1,m); mi,h=(w0+w1)/2,(w1-w0)/2; G=[]
        for i in range(-1,n+1):
            z=Z[min(max(i,0),n-1)]; t=(z-z0)/(z1-z0); f=1+(oben-1)*max(0,(t-.45)/.55); G.append([s.huelle(z,mi+(W[min(max(j,0),m-1)]*2-1)*h*f,aus+(dick if 0<=i<n and 0<=j<m else 0)) for j in range(-1,m+1)])
        s.dazu([Stueck(G,stoff,(s.x,0,(z0+z1)/2),**k)],kn); return s
    def weste(s,farbe='dunkeloliv',vorn=(.95,-.30),hinten=(.85,.02),aus=.16,dick=.24,seite=1,molle=.46,traeger=.36,**k):
        """Plattenweste: Brust- und Ruecktafel, Bauchgurt, gepolsterte Traeger, Tragegriff im Nacken"""
        a,b=s.hz+vorn[0],s.sz+vorn[1]; s.tafel_(a,b,-52,52,aus,dick,'nylon',oben=.74,farbe=farbe,molle=molle,**k); a2,b2=s.hz+hinten[0],s.sz+hinten[1]; s.tafel_(a2,b2,130,230,aus,dick,'nylon',oben=.80,farbe=farbe,molle=molle,**k)
        if seite: s.schlauch_(s.hz+.98,s.hz+2.05,aus+.08,'nylon',farbe=farbe,molle=molle,**k)
        for v in(1,-1):
            for e in(1,-1):
                R=[[],[],[],[]]
                for z in np.linspace(s.sz-1.15,s.sz+.44,6):
                    x,f,h,q=s.mass(z)
                    for i,(y,o_) in enumerate(((.92-traeger,.05),(.92-traeger*.7,.17),(.92+traeger*.7,.17),(.92+traeger,.05))): u=min(.985,y/(q+aus)); R[i].append((x+e*((f if e>0 else h)+aus+o_)*(1-u**2.15)**(1/2.15),v*y,z+o_*.5))
                s.dazu([Stueck(R,'nylon',('dir',e,0,.5),farbe=farbe,**k)],'BRUST')
        z=s.sz+.10; p=[s.huelle(z,180+q,aus+.14) for q in(-13,13)]; s.dazu(strang([p[0],p[0]+c((-.22,0,.22)),p[1]+c((-.22,0,.22)),p[1]],.09,'band',5,farbe=farbe),'BRUST'); return s
    def schlauch_(s,z0,z1,aus,stoff,kn='BRUST',n=18,**k):
        Z=[]
        for z,d in((z0,-.10),(z0+.05,0),((z0+z1)/2,.02),(z1-.05,0),(z1,-.10)): x,v,h,b=s.mass(z); Z.append((z,x,0,v+aus+d,h+aus+d,b+aus+d))
        s.dazu(saeule(Z,stoff,n=n,**k),kn); return s
    def koppel(s,z=None,r=.15,b=.40,farbe='dunkeloliv',schnalle='bronze'):
        z=s.hz+.60 if z is None else z; s.schlauch_(z-b/2,z+b/2,r,'band','BECKEN',farbe=farbe)
        if schnalle: s.dazu(sechs(s.huelle(z,0,r+.02),(1,0,0),.34,.12,'kunst',farbe=schnalle),'BECKEN')
        return s
    def tasche_(s,w,z,g=(.42,.62,.85),aus=.34,kn='BECKEN',farbe='oliv',klappe=.42,**k): s.dazu(bewege(packtasche(g,'nylon',klappe,farbe=farbe,**k),s.huelle(z,w,aus),w),kn); return s
    def an_koerper(s,S,w,z,aus,kn='BECKEN',dreh=None,**k): s.dazu(bewege(T_(S),s.huelle(z,w,aus),w if dreh is None else dreh,**k),kn); return s
    def bandolier(s,a,b,z0,z1,aus=.42,br=.22,farbe='dunkeloliv',**k): s.band(a,b,z0,z1,'band',br,aus,farbe=farbe,**k); return s
    def rucksack(s,g=(1.15,2.2,2.7),z=None,farbe='oliv',aus=.42,deckel_=1,seiten=1,front=1,gurte=1,rolle=None,rollenfarbe='khaki',deckelstoff='nylon',**k):
        """weicher Rucksack: Hauptfach, Deckelfach, Seitentaschen, Vorfach, Packriemen, Matte. Rueckgabe: Mitte"""
        m=s.ruecken(s.sz-1.35 if z is None else z,aus)-c((g[0]/2,0,0)); x,y,h=[q/2 for q in g]; B=dict(farbe=farbe,falten=.6,**k)
        s.dazu([saeule([(m[2]-h,m[0],0,x*.7,x*.6,y*.80),(m[2]-h*.86,m[0],0,x,x*1.02,y*.98),(m[2]-h*.1,m[0],0,x,x*1.10,y*1.03),(m[2]+h*.62,m[0],0,x,x*.98,y*.96),(m[2]+h*.88,m[0],0,x*.85,x*.8,y*.82)],'nylon',n=14,p=3.4,**B)],'BRUST')
        if deckel_: s.dazu([saeule([(m[2]+h*.66,m[0]-.03,0,x*.9,x*1.06,y*.92),(m[2]+h*.72,m[0]-.03,0,x*1.08,x*1.20,y*1.08),(m[2]+h*.96,m[0]-.03,0,x*1.02,x*1.12,y*1.02),(m[2]+h*1.12,m[0],0,x*.70,x*.72,y*.76),(m[2]+h*1.16,m[0],0,.03,.03,.03)],deckelstoff,n=14,p=3.2,**({} if deckelstoff=='team' else B))],'BRUST')
        if seiten:
            for v in(1,-1): s.dazu(bewege(packtasche((.55,x*1.5,h*1.05),'nylon',.34,1,4,9,farbe=farbe),m+c((.0,v*(y+.22),-h*.32)),v*90),'BRUST')
        if front: s.dazu(bewege(packtasche((.46,y*1.35,h*.95),'nylon',.36,1,4,9,farbe=farbe,molle=.40),m+c((-x*1.05-.18,0,-h*.34)),180),'BRUST')
        if gurte:
            for v in(1,-1): q=v*y*.52; s.dazu([Stueck([[m+c((-x*1.13+.02,q+d,-h*.80)),m+c((-x*1.18,q+d,0)),m+c((-x*1.26,q+d,h*.80)),m+c((-x*.75,q+d,h*1.19))] for d in(-.10,.10)],'band',('dir',-1,0,.3),dichte=.8)]+quader(m+c((-x*1.26,q,h*.42)),(.10,.28,.22),'kunst',.02,farbe='schwarz'),'BRUST')
        if rolle:
            r=.42; z_=-h-r*.75 if rolle=='unten' else h*1.18+r*.8; o=m+c((-.05,-y*1.05,z_)); L=y*2.1; s.dazu(walze(o,(0,1,0),[(0,.04),(.01,r*.90),(.10,r),(L-.10,r),(L-.01,r*.90),(L,.04)],'team' if rollenfarbe=='team' else 'nylon',11,**({} if rollenfarbe=='team' else dict(farbe=rollenfarbe,falten=1.)))+[q for t in(.24,.76) for q in walze(o+c((0,L*t-.09,0)),(0,1,0),[(0,r*.96),(.02,r*1.07),(.16,r*1.07),(.18,r*.96)],'band',11,dichte=.7)],'BRUST')
        return m
    # ------------------------------------------------------------ Kopf
    def kopf_(s,bart=None,haar=(34,27,23),falten=0,**k): s.kopf(bart=bart,haar=haar,falten=falten,**k); return s
    def hp(s,a,phi,aus=0.):
        """Punkt auf dem Helm: Winkel a (0 vorn, 90 links), Hoehenwinkel phi (90 = Scheitel, unter 0 der gerade Rand)"""
        v,h,b,z0,zt=s.hr; q,p=math.radians(a),math.radians(phi); C=math.cos(p)**.86 if p>0 else 1.; r=(v if math.cos(q)>0 else h); z=z0+(zt-z0+aus)*math.sin(p) if p>0 else z0+p*.95; C_=C*(1-.05*max(0,-p)); return s.kp(-.07+(r+aus)*C_*math.cos(q),(b+aus)*C_*math.sin(q),z)
    def helm(s,stoff='nylon',rand='kunst',randfarbe='dunkeloliv',vorn=14,ohr=-22,nacken=-30,schiene=1,halter=1,kinn=1,naht=1,**k):
        """Gefechtshelm mit Stoffueberzug, Randwulst, Seitenschiene, Halter vorn, Kinnriemen"""
        def tief(a): a=abs((a+180)%360-180); return np.interp(a,(0,38,66,96,125,180),(vorn,vorn-3,ohr*.8,ohr,nacken*.8,nacken))
        N=22; A=np.linspace(-180,180,N+1); s.tief=tief; o=tuple(s.kp(0,0,1.2)); G=[[s.hp(a,p0+(90-p0)*t*.999) for a in A for p0 in(tief(a),)] for t in(0,.13,.30,.50,.70,.86,1.)]
        s.dazu([Stueck(G,stoff,o,zu=True,dichte=1.5,**k),Stueck([[s.hp(a,tief(a)+3,.0) for a in A],[s.hp(a,tief(a)+1,.065) for a in A],[s.hp(a,tief(a)-3,.05) for a in A],[s.hp(a,tief(a)-3,-.10) for a in A]],rand,o,zu=True,farbe=randfarbe,dichte=.7),Stueck([[s.hp(a,tief(a)-3,-.10) for a in A],[s.hp(a,30,-.16) for a in A]],'schwarz','innen',zu=True,dichte=.3)],'KOPF')
        if schiene:
            for v in(1,-1): R=[[s.hp(v*a,p,q) for a in(58,76,94,112,126)] for p,q in((-9,.02),(-7,.09),(5,.09),(7,.02))]; s.dazu([Stueck(R,'kunst',o,farbe='schwarz')],'KOPF')
        if halter: p=s.hp(0,24,.02); s.dazu(quader(p+c((.04,0,0)),(.14,.42,.46),'kunst',.03,neig=-22,farbe='schwarz'),'KOPF')
        if kinn:
            for v in(1,-1): s.dazu(strang([s.hp(v*70,-20,-.08),s.kp(.36,v*.70,.30),s.kp(.52,v*.30,-.02)],.06,'band',4)+strang([s.hp(v*112,-24,-.08),s.kp(.30,v*.72,.28)],.055,'band',4),'KOPF')
            s.dazu([F_.kugel(s.kp(.52,0,.03),(.24,.32,.14),'band',8,3)],'KOPF')
        return s
    def helmfleck(s,stoff='team',r=34,aus=.05,mitte=None,sechs_=1,**k):
        """sechseckiges Feld auf dem Scheitel des Helms"""
        G=[]
        for t in(.02,.5,.94,1.): G.append([s.hp(a,90-r*t*(math.cos(math.pi/6)/math.cos((math.radians(a)%(math.pi/3))-math.pi/6) if sechs_ else 1),aus if t<.97 else -.01) for a in np.linspace(-180,180,19)])
        s.dazu([Stueck(G,stoff,tuple(s.kp(0,0,1.2)),zu=True,**k)],'KOPF'); return s
    def helmband(s,phi=16,b=9,aus=.05,stoff='band',a0=-180,a1=180,n=20,**k):
        s.dazu([Stueck([[s.hp(a,phi+q,aus+e) for a in np.linspace(a0,a1,n+1)] for q,e in((-b/2,-.03),(-b/2+1,0),(b/2-1,0),(b/2,-.03))],stoff,tuple(s.kp(0,0,1.2)),zu=(a1-a0)>=360,**k)],'KOPF'); return s
    def brille_(s,phi=26,h=25,breit=56,glas=(58,74,70),rahmen='schwarz',band_=1,aus=.10,bandfarbe='dunkeloliv'):
        """Schutzbrille auf dem Helm: gewoelbte Scheibe im Rahmen, Schaumpolster, Band um den Helm"""
        o=tuple(s.kp(0,0,1.3)); W=np.linspace(-breit,breit,9); f=lambda a:h/2*(1-.30*(abs(a)/breit)**4)*(1-.22*math.exp(-(a/13)**2)*0); s.dazu([Stueck([[s.hp(a,phi+q*f(a)*.80,aus+.19) for a in W*.93] for q in(-1,0,1)],'glas',o,farbe=glas,dichte=1.6)],'KOPF')
        L=[(a,phi+f(a)) for a in W]+[(breit*1.06,phi)]+[(a,phi-f(a)) for a in W[::-1]]+[(-breit*1.06,phi)]; L.append(L[0]); s.dazu(strang([s.hp(a,p,aus+.13) for a,p in L],.095,'kunst',6,farbe=rahmen)+strang([s.hp(a,p,.05) for a,p in L],.10,'strick',5,farbe='anthrazit',dichte=.5),'KOPF')
        if band_: s.helmband(phi-3,11,.04,'band',breit+2,358-breit,14,farbe=bandfarbe)
        return s
    def waffe_(s,S,netz=None): s.waffe(S,netz=netz); return s
    def hals_(s,farbe=None): return s
    def fahne_(s,A=('FLAG01AN','FLAG01BN','FLAG01CN'),M=('BIGPOLE02','BIGPOLE03','BIGPOLE01'),fuss='BOX01'):
        """Mast und Fahne zum Besetzen, starre Netze an den Knochen des Originals: Tuch in Spielerfarbe, bronzenes Sechseck, Betonfuss"""
        o=lambda n:s.M[s.nm.index(n)][:3,3]; y0=o(M[0])[1]; x0=o(M[0])[0]
        for n,(z0,z1,r) in zip(M,((1.3,9.4,.30),(9.,14.8,.23),(14.6,26.2,.15))): s.starr.append((n,n,walze((x0,y0,z0),(0,0,1),[(0,r),(.05,r+.05),(.40,r+.05),(.45,r),(z1-z0-.05,r),(z1-z0,r*.6)],'kunst',8,farbe='grau' if r>.2 else 'anthrazit',staub=0,dichte=.7)+(walze((x0,y0,z1-.05),(0,0,1),[(0,.12),(.10,.30),(.30,.30),(.42,.02)],'kunst',6,farbe='bronze',staub=0) if r<.2 else [])))
        s.starr.append((fuss,fuss,sum((sechs((x0,y0,z),(0,0,1),r,d,'kunst',oben=(1,0,0),farbe=f,rand='kunst',dichte=.8) for z,r,d,f in((.0,1.9,.85,(168,164,150)),(.80,1.25,.55,'oliv'))),[])))
        F=lambda x,z,v=0:c((x0+x,y0+.20*math.sin(-x*1.5)*min(1,-x/2)+v*.05,z)); C6=lambda w:math.cos(math.pi/6)/math.cos(math.radians(w%60-30))
        for i,n in enumerate(A):                                # drei Bahnen mit Ueberlappung, damit an den Gelenken kein Spalt aufgeht
            xa,xb=((-.02,-3.15),(-2.55,-5.35),(-4.80,-7.1))[i]; X=np.linspace(xa,xb,6); q=.012*i; G=[[F(x,25.9-t*4.7-.10*-x*(1-t*.4)) for x in X] for t in np.linspace(0,1,5)]; H=[Stueck(c(G)+c((0,v*q,0)),'team',('dir',0,v,0),muster=0,dichte=.9) for v in(1,-1)]
            if i==1:                                            # Sechseckring ganz auf der mittleren Bahn
                for v in(1,-1): H.append(Stueck([[F(-3.95+q_*math.cos(math.radians(w_))*C6(w_),23.2+q_*math.sin(math.radians(w_))*C6(w_),v) for w_ in np.linspace(0,360,13)] for q_ in(1.24,.86)],'kunst',('dir',0,v,0),zu=True,farbe='bronze',staub=0,dichte=.9))
            s.starr.append((n,n,H))
        return s

# ---------------------------------------------------------------- Netze, Vorschau
def ist_team(q): return q.stil=='team'
def fertig_(f,G=1024,seed=1):
    """-> dict: netze [(Name, Knochen oder None, (V,N,T,F,K), team)], bild, teambild, dichte"""
    for n,kn,S in f.starr:
        for q in S: q.netz=n; q.frei=True; q.K=[f.nm.index(kn)]*q.P.shape[0]
    X=f.S+[q for _,_,S in f.starr for q in S]; koerp=[q for q in f.S if not getattr(q,'frei',False)]; frei_=[q for q in X if getattr(q,'frei',False)]; malen.AKT=(malen.Gitter(koerp),malen.Gitter(frei_) if frei_ else None)
    a=[q for q in X if not ist_team(q)]; b=[q for q in X if ist_team(q)]; A_,D=atlas(a,G,seed); B_,_=atlas(b,G//4,seed+1,rand=2); fest={n:kn for n,kn,_ in f.starr}; O=[]
    for t,L in((False,a),(True,b)):
        for n in [None]+sorted({q.netz for q in L if getattr(q,'netz',None)}):
            S=[q for q in L if getattr(q,'netz',None)==n]
            if S: O.append((n,fest.get(n),netzk(S),t))
    return dict(netze=O,bild=A_,teambild=B_,dichte=D,dreiecke=sum(len(o[2][3]) for o in O))
def ton_(A): return np.clip(255*(A/255.)**.90*1.20,0,255)
def pose_(f,X,anim=None,bild=0,farbe=(.12,.40,1.02),ohne=()):
    M=welt(f.P,lokal(animation(anim),bild) if anim else None); I=np.linalg.inv(f.M); O=[]; bb=ton_(X['bild'])
    for n,kn,(V,N,T,F,K),t in X['netze']:
        if n in ohne: continue
        Q=M[K]@I[K]; O.append((np.einsum('nij,nj->ni',Q[:,:3,:3],V)+Q[:,:3,3],np.einsum('nij,nj->ni',Q[:,:3,:3],N),T,F,X['teambild'] if t else bb,farbe if t else (1,1,1)))
    return O
def aufnahme_(O,B,H,wi,ne,hoehe,mitte,grund=(112,108,94)):
    """fester Massstab: hoehe Spieleinheiten auf die Bildhoehe, Mitte in Weltkoordinaten"""
    O=[(np.where(o[0][:,2:3]<-50,c(mitte,float),o[0]),*o[1:]) for o in O]; al=np.concatenate([o[0] for o in O]); m=c(mitte,float); a,b=rad_(wi),rad_(ne); fw=-c((math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b))); r=ein(np.cross(fw,(0,0,1.))); u=np.cross(r,fw); p=np.abs(np.c_[(al-m)@r,(al-m)@u]).max(0); M=.92*min(B/2/p[0],H/2/p[1]); return vorschau(O,B=B,H=H,winkel=wi,neig=ne,mitte=m,zoom=(H/hoehe)/M,grund=grund)
