"""Oberflaechen der Infanterie von "Donner und Blitz": Lamellenpanzer, Donnermuster (Leiwen), Kupferspulen, Porzellan, Trommelfell.

Aus china/ kommt nur das Rechnen (Skelette lesen, Glieder als Schlauch, Atlas packen); alle Oberflaechen hier sind neu (Vorsilbe d_).
Eine Oberflaeche malt H Zeilen (quer, um das Teil herum) mal B Spalten (laengs); D = Bildpunkte je Spieleinheit.
"""
import os,sys
_c=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../china')); sys.path.append(_c)
import stil; from inf_figur import *; from inf_figur import _grund,STOFF
NACHT=(30,44,92); TIEFBLAU=(20,30,62); WEIN=(132,24,30); KUPFER=(214,122,62); GOLDD=(236,186,74); PORZ=(234,240,246); KOBALT=(30,70,170); GUMMI=(196,104,34); SCHWARZG=(44,44,50); BLITZ=(150,214,255); ELFENBEIN=(236,222,186)
stil.PAL['D']=dict(sand=NACHT,hell=(70,90,150),oliv=TIEFBLAU,graugruen=(60,74,110),braun=(110,60,40),grau=(150,154,166),fleck=(),ziegel=NACHT,akzent=WEIN,putz=PORZ,beton=(140,144,150),boden=(110,112,118))
STOFF['D']=dict(rock=NACHT,hose=TIEFBLAU,gurt=(66,42,34),stiefel=SCHWARZG,helm=NACHT,hand=GUMMI,zier=GOLDD)
LEI=np.array([[int(x) for x in z] for z in('11111110','10000010','10111010','10101010','10100010','10111110','10000000','11111111')],bool)
F=lambda st,s:c(st.k.get('farbe',s),float)
def lei(H,B,g,quer=0):
    """Donnermuster als Maske, g = Bildpunkte je Kaestchen"""
    y=(np.arange(H)/g).astype(int)%8; x=(np.arange(B)/g).astype(int)%8; return LEI[y][:,x] if not quer else LEI[x][:,y].T
def kante(st,H,B,D,maske,I,hell=1.5,tief=.5,breit=.07):
    t=max(2,int(D*breit)); d=stil.kantenweite(st,maske,t); return np.where(d<=0,I*tief,np.where(d<=.55,I*hell+10,I))
def goldband(I,e,H,B,D,n2,grund=TIEFBLAU,quer=1):
    """Saum mit Donnermuster in den Spalten e: goldene Raender, goldene Maeander auf dunklem Grund"""
    a,b=e; w=b-a
    if w<3: return
    m=lei(H,w,max(1.,w/10.)); u=np.arange(w)/w; r=(u<.12)|(u>.88); Q=np.where((m|r[None])[...,None],c(GOLDD,float),c(grund,float)); I[:,a:b]=Q*(.80+.34*n2[:,a:b])
def d_seide(st,H,B,D,pos,nor,maske,rng):
    """Seide mit Wolkenspiralen Ton in Ton, Falten und Saeumen; saum=((von,bis[,Grund]),...) laengs, rand=1 laengs der Kanten quer"""
    n1,n2=_grund(rng,H,B,D); f=F(st,NACHT); I=np.ones((H,B,3))*f; g=st.k.get('muster',1.15)*D
    if g>6:
        yy,xx=np.mgrid[:H,:B]; z=(yy//(g*.86)).astype(int); u=((xx+(z%2)*g/2)%g)/g-.5; v=((yy%(g*.86))/(g*.86)-.5)*.86; r=np.hypot(u,v); a=np.arctan2(v,u)/(2*math.pi)+.5; q=np.abs(((r-.10*a)%.10)-.05)<.022; m=q&(r<.36); I=np.where(m[...,None],f*1.42+c((16,14,8)),I)
        if st.k.get('gold'): I=np.where((np.abs(r-.40)<.022)[...,None],c(GOLDD)*.9,I)
    x=np.arange(B)[None,:]/D; y=np.arange(H)[:,None]/D; a=st.k.get('falten',1.); s=np.sin(y*3.6+2.2*np.sin(x*.8+3*n1[...,0])) if st.k.get('laengs') else np.sin(x*4.6+6*n1[...,0]+np.sin(y*1.7)); I*=(1+.20*a*s)[...,None]; I*=(1-.5*a*np.clip(-s-.55,0,1))[...,None]; I*=.86+.26*n2; I+=(26*a*np.clip(s-.7,0,1))[...,None]
    for q in st.k.get('saum',()):
        if np.ndim(q): goldband(I,(int(q[0]*B),int(q[1]*B)),H,B,D,n2,q[2] if len(q)>2 else tuple(f*.45))
        else: i=int(q*(B-1)); I[:,max(0,i-2):i+2]*=.6
    for q in st.k.get('strich',()): i=int(q*B); e=max(2,int(D*.05)); I[:,max(0,i-e):i+e]=c(GOLDD)*(.8+.3*n2[:,max(0,i-e):i+e])
    if st.k.get('rand'):
        e=max(3,int(D*st.k['rand'])); T=np.zeros((B,H,3)); goldband(T,(0,min(e,H)),B,H,D,n2.transpose(1,0,2),tuple(f*.45)); goldband(T,(max(0,H-e),H),B,H,D,n2.transpose(1,0,2),tuple(f*.45)); T=T.transpose(1,0,2); m=T.sum(2)>0; I[m]=T[m]
    return I
def d_lamelle(st,H,B,D,pos,nor,maske,rng):
    """Lamellenpanzer: Reihen schmaler Lackplaettchen, nach unten uebereinander, mit Kupferschnur; band = jede n-te Reihe mit Goldrand"""
    n1,n2=_grund(rng,H,B,D); h=max(8,st.k.get('hoch',.50)*D); b=max(5,st.k.get('breit',.27)*D); auf=pos[H//2,-1,2]>pos[H//2,0,2]; x=np.arange(B)[None,:]*np.ones((H,1)); x=x if not auf else B-1-x; y=np.arange(H)[:,None]*np.ones((1,B)); z=(x//h).astype(int); u=(x%h)/h; v=((y+(z%2)*b/2)%b)/b; f=F(st,NACHT); t=(((z*37+((y+(z%2)*b/2)//b).astype(int)*101)%7)/7.)
    I=np.ones((H,B,3))*f*(.84+.30*t)[...,None]*(.55+.85*np.sin(np.clip(v,0,1)*math.pi)**.7)[...,None]*(.50+.72*u)[...,None]; I=np.where(((v<.10)|(v>.94))[...,None],I*.35,I); r=np.hypot((v-.5)*b,(u-.93)*h); I=np.where(((u>.86)&(v>.12)&(v<.90))[...,None],I*1.5+26,I)
    s=F(Stoff_(st.k.get('schnur',KUPFER)),KUPFER)
    for a in(.30,.70): I=np.where(((np.abs(v-a)<.10)&(np.abs(u-.52)<.13))[...,None],s*(.7+.5*n2),I)
    I=np.where((np.abs(u-.20)<.045)[...,None],s*(.62+.5*n2),I); n=st.k.get('band',0)
    if n: I=np.where(((z%n==n-1)&(u>.80))[...,None],c(GOLDD)*(.75+.4*n2),I)
    for q in st.k.get('saum',()): goldband(I,(int(q[0]*B),int(q[1]*B)),H,B,D,n2,WEIN)
    return I*(.88+.22*n2)
class Stoff_:
    def __init__(s,f): s.k={'farbe':f}
def d_spule(st,H,B,D,pos,nor,maske,rng):
    """Wicklung aus Kupferdraht, Lage fuer Lage, mit Glanzstreif"""
    n1,n2=_grund(rng,H,B,D); g=max(3.,st.k.get('draht',.11)*D); s=np.abs(np.sin(np.arange(B)*math.pi/g)); y=np.linspace(0,1,H)[:,None]; I=np.ones((H,B,3))*F(st,KUPFER)*(.36+.86*s**.7)[None,:,None]; I*=(.74+.55*np.exp(-((y-.62)/.10)**2)+.35*np.exp(-((y-.12)/.08)**2))[...,None]; return I*(.86+.24*n2)
def d_porz(st,H,B,D,pos,nor,maske,rng):
    """weisses Porzellan mit kobaltblauen Ringen und Ranken, Glasurglanz"""
    n1,n2=_grund(rng,H,B,D); I=np.ones((H,B,3))*F(st,PORZ)*(.92+.10*n1); x=np.linspace(0,1,B)[None,:]; y=np.linspace(0,1,H)[:,None]; k=c(KOBALT,float)
    for q in st.k.get('ring',(.06,.94)): I=np.where((np.abs(x-q)<max(.035,1.2/B))[...,None],k,I)
    n=st.k.get('ranken',6)
    if n: u=(y*n)%1-.5; w_=np.abs(x-.5-.24*np.cos(u*2*math.pi)); I=np.where((w_<.045)[...,None],k*1.15,I); r=np.hypot(u*.8,(x-.5)*1.3); I=np.where(((r<.13)|((r>.19)&(r<.23)))[...,None],k,I)
    I=I+(70*np.exp(-((y-.62)/.05)**2))[...,None]; return kante(st,H,B,D,maske,I,1.05,.72,.04)
def d_metall(st,H,B,D,pos,nor,maske,rng):
    """Lack, Gold oder Kupfer kleiner Teile: gehaemmert, blanke Kanten; lei=1 graviert das Donnermuster; ring=((von,bis,Farbe),...)"""
    n1,n2=_grund(rng,H,B,D); f=F(st,GOLDD); I=np.ones((H,B,3))*f*(.80+.28*n1)*(.86+.24*n2)
    if st.k.get('lei'): g=max(1.,st.k['lei']*D/8); m=lei(H,B,g); I=np.where(m[...,None],I*1.16+8,I*.50)
    if st.zu: y=np.linspace(0,1,H)[:,None,None]; I*=.80+.50*np.exp(-((y-.60)/.13)**2)
    for p,q,z in st.k.get('ring',()): e=slice(int(p*B),max(int(p*B)+2,int(q*B))); I[:,e]=c(z,float)*(.82+.3*n2[:,e])
    return kante(st,H,B,D,maske,I,1.42,.48,.05)
def d_gummi(st,H,B,D,pos,nor,maske,rng):
    """Isoliergummi: satt, weicher Glanz, Wulste quer"""
    n1,n2=_grund(rng,H,B,D); x=np.arange(B)[None,:]/D; s=np.sin(x*9+3*n1[...,0]); I=np.ones((H,B,3))*F(st,GUMMI)*(.86+.20*n1)*(1+.10*s)[...,None]*(.94+.10*n2); I+=(58*np.clip(s-.72,0,1))[...,None]; return kante(st,H,B,D,maske,I,1.25,.6,.05)
def d_geflecht(st,H,B,D,pos,nor,maske,rng):
    """Kupfergeflecht: zwei schraege Lagen Litze ueber dunklem Grund"""
    n1,n2=_grund(rng,H,B,D); g=max(5.,st.k.get('masche',.22)*D); yy,xx=np.mgrid[:H,:B]; p,q=((xx+yy)/g),((xx-yy)/g); a,b=np.abs(p%1-.5),np.abs(q%1-.5); o=(np.floor(p)+np.floor(q))%2==0; A_,B_=a<.30,b<.30; f=F(st,KUPFER); I=np.ones((H,B,3))*c((40,26,26),float); hell=lambda t:(1.25-2.2*t)[...,None]
    I=np.where(A_[...,None],f*hell(a),I); I=np.where((B_&(o|~A_))[...,None],f*c((1.,.94,.86))*hell(b),I)
    for r in st.k.get('saum',()): goldband(I,(int(r[0]*B),int(r[1]*B)),H,B,D,n2,WEIN)
    return I*(.84+.3*n2)
def d_fell(st,H,B,D,pos,nor,maske,rng):
    """Trommelfell (Scheibe): goldener Nagelkranz, Wolkenring, Wirbel aus Rot und Blau in der Mitte"""
    r,a=stil._polar(H,B); n1,n2=_grund(rng,H,B,D); I=np.ones((H,B,3))*c(ELFENBEIN,float)*(.88+.16*n1); I=np.where((np.abs(r-.60)<.018)[...,None]|(np.abs(r-.72)<.012)[...,None],c(WEIN,float),I)
    s=(a+r*3.6)%(2*math.pi); i=r<.52; I=np.where((i&(s<math.pi))[...,None],c((176,30,30)),I); I=np.where((i&(s>=math.pi))[...,None],c((34,58,140)),I); I=np.where(((np.abs(r-.52)<.022)|(i&(np.abs(np.sin(s/1.))<.09)&(r>.06)))[...,None],c(GOLDD),I); I=np.where((r<.09)[...,None],c(GOLDD)*1.05,I)
    m=(np.abs(((a*8/(2*math.pi))%1)-.5)<.22)&(np.abs(r-.66)<.028); I=np.where(m[...,None],c((34,58,140)),I); k=r>.80; I=np.where(k[...,None],c((120,22,26))*(.8+.3*n2),I); q=(a*st.k.get('naegel',16)/(2*math.pi))%1-.5; d=np.hypot(q*2*math.pi*r/st.k.get('naegel',16),r-.895); I=np.where((d<.062)[...,None],c(GOLDD)*np.clip(1.35-d*9,.6,1.4)[...,None],I); return np.where((r>.972)[...,None],c(GOLDD)*.8,I)
def d_blitz(st,H,B,D,pos,nor,maske,rng): n1,_=_grund(rng,H,B,D); return np.ones((H,B,3))*F(st,BLITZ)*(.86+.2*n1)+40
def d_haut(st,H,B,D,pos,nor,maske,rng): n1,n2=_grund(rng,H,B,D); return np.ones((H,B,3))*F(st,(224,178,138))*(.88+.16*n1)*(.94+.10*n2)
def d_haar(st,H,B,D,pos,nor,maske,rng):
    n1,n2=_grund(rng,H,B,D); y=np.arange(H)[:,None]/D; s=np.sin(y*26+5*n1[...,0]); x=np.linspace(0,1,B)[None,:]; I=np.ones((H,B,3))*F(st,(30,28,40))*(.70+.40*s+.2*n2[...,0])[...,None]; return I+(34*np.exp(-((x-.45)/.12)**2)*(.6+.4*s))[...,None]*c((.7,.8,1.1))
def d_rauchglas(st,H,B,D,pos,nor,maske,rng):
    n1,n2=_grund(rng,H,B,D); q=np.arange(B)[None,:]/B+np.arange(H)[:,None]/H; return np.ones((H,B,3))*F(st,(26,46,70))*(.8+.4*n1)+(150*np.clip(1-np.abs(q-.8)/.10,0,1))[...,None]
def d_schuppe(st,H,B,D,pos,nor,maske,rng):
    """goldene Drachenhaut: spitze Schuppen"""
    n1,n2=_grund(rng,H,B,D); g=max(5,st.k.get('weite',.22)*D); yy,xx=np.mgrid[:H,:B]; z=(xx//(g*.6)).astype(int); u=np.abs(((yy+(z%2)*g/2)%g)/g-.5); v=(xx%(g*.6))/(g*.6); return np.ones((H,B,3))*F(st,GOLDD)*(np.where(u*1.1+.12>v*.62+.0,1.12,.62)-.22*v)[...,None]*(.84+.28*n2)
def d_team(st,H,B,D,pos,nor,maske,rng):
    """Spielerfarbe: helle Seide mit leisem Donnermuster"""
    n1,n2=_grund(rng,H,B,D); I=np.ones((H,B,3))*224.*(.88+.18*n2); m=lei(H,B,max(1.,D*.09)); I=np.where(m[...,None],I,I*.86); s=np.sin(np.arange(B)[None,:]*3.4/D+5*n1[...,0]); I*=(1+.10*s)[...,None]; return kante(st,H,B,D,maske,I,1.10,.62,.06)
def d_teamlack(st,H,B,D,pos,nor,maske,rng):
    """Spielerfarbe als Lack: glatt, Goldrand bleibt den Nachbarteilen ueberlassen"""
    n1,n2=_grund(rng,H,B,D); I=np.ones((H,B,3))*228.*(.90+.14*n1)*(.94+.1*n2); return kante(st,H,B,D,maske,I,1.12,.55,.07)
TEAMD=('d_team','d_teamlack')
stil.EXTRA.update({k:v for k,v in globals().items() if k.startswith('d_') and callable(v)}); stil.LEUCHTET=(*stil.LEUCHTET,'d_blitz')

def sparen(S,kante=.30):
    """nimmt kleinen runden Teilen Ecken und dichten Kurven Reihen weg: was im Spiel keinen Bildpunkt gross ist, braucht sie nicht"""
    for s in S:
        a,b=s.P.shape[:2]; i,j=np.arange(a),np.arange(b)
        if s.zu and s.glatt:
            m=b-1; u=np.linalg.norm(np.diff(s.P,axis=1),axis=2).sum(1).max(); q=min(m,max(4 if u<.9 else 5 if u<1.5 else 6,round(u/kante),12 if s.stil in('d_fell','d_rauchglas') or s.k.get('rund') else 0)); j=np.unique(np.round(np.linspace(0,m,q+1)).astype(int)); l=np.linalg.norm(np.diff(s.P.mean(1),axis=0),axis=1).mean()
            if not s.k.get('bein') and (a>=8 and l<kante*.85 or a in(5,6,7) and u<1.4 and l<.10): i=np.unique(np.r_[0:a:2,a-1])
        if len(i)<a or len(j)<b:
            s.P,s.N,s.UV=(q[i][:,j] for q in(s.P,s.N,s.UV)); s.K=[s.K[t] for t in i]
def fertigd(f,G=2048,seed=1):
    """-> (Netz, Netz Spielerfarbe, Bild, Bild Spielerfarbe, Dichte)"""
    for s in f.S:                          # Futter der geteilten Roecke statt Erdbraun in dunklem Rot
        if s.k.get('farbe')==(46,42,36): s.k={**s.k,'farbe':(96,34,40),'muster':0}
    if f.lang:
        for s in f.S:
            if getattr(s,'bein',0): m=s.P[:4,:-1].mean(1,keepdims=True); s.P[:4]=m+(s.P[:4]-m)*.66
    sparen(f.S,.38 if f.frau else .50); a=[s for s in f.S if s.stil not in TEAMD]; b=[s for s in f.S if s.stil in TEAMD]; A_,D=atlas(a,G,seed); B_,_=atlas(b,G//4,seed+1,rand=2); return netzk(a),netzk(b),A_,B_,D
