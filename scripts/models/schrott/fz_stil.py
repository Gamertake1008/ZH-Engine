"""Schrottbaron, Fahrzeuge: Oberflaechen und Bildaufbau.

Alles eigene Oberflaechen: abgeblaetterter Lack ueber Grundierung und Rost, Schweissraupen, blankes Blech, Flugzeugalu, Wellblech ...
Verwitterung und Rostfahnen rechnen mit dem Ort im Raum und laufen darum ueber Stueckgrenzen hinweg. In jedes Bild wird die
Verschattung (Himmelslicht) eingebacken. Aus form.py kommt nur das Rechnen (Gitter, Packen, Netz)."""
import os,sys,math,numpy as np
_h=os.path.dirname(os.path.abspath(__file__))
sys.path[:0]=[os.path.normpath(os.path.join(_h,q)) for q in('.','..','../gla_luft','../../renderer/terrainhd')]
import w3dlib,form
from form import Stueck,raster,packen,netz
c=np.array
FARBE=dict(sand=(206,178,120),gelb=(226,170,48),orange=(222,116,40),rot=(190,58,38),tuerkis=(84,168,158),creme=(226,212,176),oliv=(126,132,76),
           tan=(200,176,132),blau=(84,120,156),grau=(150,156,156),marine=(124,142,154),weiss=(222,220,210),gruen=(98,136,84),braun=(146,100,60),pruned=(134,150,96),lila=(140,96,120))
ROST=[c(q,float) for q in((86,44,24),(142,74,36),(186,106,52))]
# ---------------------------------------------------------------- Rauschen
_T=np.random.default_rng(4711).random((24,24,24,6)).astype(np.float32)
def r3(p,s,k=0,okt=3):
    """weiches Rauschen im Raum, Zellgroesse s (Zahl oder je Achse), 0..1"""
    p=np.asarray(p,np.float32)/np.asarray(s,np.float32)+k*3.37; A=0; g=0
    for o in range(okt):
        q=p*2**o; i=np.floor(q).astype(np.int32); f=(q-i).astype(np.float32); f=f*f*(3-2*f); i%=24; j=(i+1)%24; t=_T[...,(k+o)%6]; X,Y,Z=(i[...,0],j[...,0]),(i[...,1],j[...,1]),(i[...,2],j[...,2]); fx,fy,fz=f[...,0],f[...,1],f[...,2]
        a=(t[X[0],Y[0],Z[0]]*(1-fx)+t[X[1],Y[0],Z[0]]*fx)*(1-fy)+(t[X[0],Y[1],Z[0]]*(1-fx)+t[X[1],Y[1],Z[0]]*fx)*fy
        b=(t[X[0],Y[0],Z[1]]*(1-fx)+t[X[1],Y[0],Z[1]]*fx)*(1-fy)+(t[X[0],Y[1],Z[1]]*(1-fx)+t[X[1],Y[1],Z[1]]*fx)*fy; A=A+.5**o*(a*(1-fz)+b*fz); g+=.5**o
    return A/g
st_=lambda x,a,b:np.clip((x-a)/(b-a),0,1)[...,None]
def mix(A,B,m): return A*(1-m)+B*m
def rostfarbe(p):
    a=r3(p,1.1,2,4); q=np.clip((a-.25)*2.2,0,1)[...,None]; return np.where(q<.5,mix(ROST[0],ROST[1],q*2),mix(ROST[1],ROST[2],q*2-1))*(.8+.4*r3(p,.28,4,2)[...,None])
# ---------------------------------------------------------------- Bleche
def felder(rng,x,y,b,h,g,mn):
    """unregelmaessige Aufteilung in Blechtafeln"""
    if b<g and h<g or (b<2*mn and h<2*mn): return [(x,y,b,h)]
    if b>=h and b>=2*mn: q=int(rng.uniform(max(mn,b*.28),min(b-mn,b*.72))); return felder(rng,x,y,q,h,g,mn)+felder(rng,x+q,y,b-q,h,g,mn)
    if h>=2*mn: q=int(rng.uniform(max(mn,h*.28),min(h-mn,h*.72))); return felder(rng,x,y,b,q,g,mn)+felder(rng,x,y+q,b,h-q,g,mn)
    return [(x,y,b,h)]
def bolzen(I,x,y,r):
    H,B=I.shape[:2]; x,y,r=int(x),int(y),max(1,int(r))
    if r<x<B-r-1 and r<y<H-r-1: I[y-r:y+r+1,x-r:x+r+1]*=.45; I[y-r:y+max(1,r//2),x-r:x+max(1,r//2)]*=2.9; I[y+r+1,x-r:x+r+1]*=.55
def raupe(I,x0,y0,x1,y1,D,rng):
    """Schweissraupe (waagrecht oder senkrecht): schuppig, hell und angelaufen"""
    e=max(1,int(D*.10)); H,B=I.shape[:2]; quer=x1==x0; A=I[max(0,y0-e):y1+e+(0 if quer else 1),max(0,x0-e):x1+e+(1 if quer else 0)]
    if min(A.shape[:2])<1: return
    n=A.shape[0 if quer else 1]; w=(np.arange(n)%max(2,int(D*.2)))/max(2,int(D*.2)); f=(.55+.75*np.abs(np.sin(w*math.pi)))*(.9+.2*rng.random(n)); F=c((168,140,112)) if rng.random()<.5 else c((150,92,54)); A[:]=A*.25+(F*.8)*(f[:,None,None] if quer else f[None,:,None])
def lack(st,H,B,D,pos,nor,maske,rng):
    """alter Lack: Tafeln in Farbe, teils aus anderem Fahrzeug, blaettert ueber Grundierung auf Rost"""
    f=st.k.get('farbe') or FARBE.get(st.stil) or FARBE['sand']; f=FARBE[f] if isinstance(f,str) else f; I=np.ones((H,B,3))*c(f,float); g=st.k.get('platten',5.5)*D; fremd=st.k.get('fremd',('creme','tuerkis','rot','gelb','oliv','grau')); q=st.k.get('misch',.13); ab=st.k.get('ab',.40)
    F=felder(rng,0,0,B,H,g,max(9,int(g*.36))) if g<max(H,B)*1.6 and min(H,B)>D*1.4 else [(0,0,B,H)]
    for x,y,b,h in F:
        A=I[y:y+h,x:x+b]
        if rng.random()<q and len(F)>1: A[:]=c(FARBE[fremd[rng.integers(len(fremd))]])
        A*=rng.uniform(.88,1.10)
    m=st.k.get('muster')
    if m: I=MUSTER[m](st,I,H,B,D,pos,nor,rng)
    n=r3(pos,3.2,1,4); fein=r3(pos,.42,5,3); I*=(.90+.22*r3(pos,5.,3,3)[...,None])*(.94+.12*fein[...,None])
    d=n*.68+fein*.32+(.05 if st.k.get('alt') else 0); I=mix(I,c((206,194,170)),.35*st_(d,.62-ab*.35,.66-ab*.35))         # ausgeblichen, dann Grundierung, dann Rost
    I=np.where((d>.735-ab*.35)[...,None],c((176,112,86))*(.85+.3*fein[...,None]),I); R=rostfarbe(pos); I=np.where((d>.755-ab*.35)[...,None],R,I)
    k=(d>.725-ab*.35)&(d<=.735-ab*.35); I[k]=I[k]*1.18+14
    e=max(1,int(D*.05)); r=max(1,D*.075)
    for x,y,b,h in F:
        if len(F)==1 and min(b,h)<D*1.6: continue
        x2,y2=min(B,x+b),min(H,y+h); A=I[y:y2,x:x2]; A[:e]*=.45; A[:,:e]*=.45
        if A.shape[0]>4*e and A.shape[1]>4*e: A[e:2*e]*=1.25; A[:,e:2*e]*=1.18
        art=rng.random()
        if art<.42 and len(F)>1:
            if y>0: raupe(I,x,y,x2,y,D,rng)
            if x>0: raupe(I,x,y,x,y2,D,rng)
        elif min(b,h)>D*1.1:
            s=max(5,int(D*(1.0 if art<.75 else 1.9))); o=max(2,int(D*.26))
            for p in range(x+o,x2-o+1,s): bolzen(I,p,y+o,r); bolzen(I,p,y2-o,r)
            for p in range(y+o+s,y2-o-s//2,s): bolzen(I,x+o,p,r); bolzen(I,x2-o,p,r)
    return I
def fahnen(I,pos,nor,D):
    """Rost- und Schmutzfahnen laufen an Waenden nach unten"""
    s=np.stack([pos[...,0],pos[...,1],pos[...,2]*.13],-1); a=r3(s,.55,3,2)*.6+r3(pos,3.4,5,2)*.4; w=np.clip(1-np.abs(nor[...,2])*1.6,0,1)[...,None]; I=mix(I,c((118,66,34)),.62*w*st_(a,.55,.70)); a=r3(s,.35,1,2); return I*(1-.30*w*st_(a,.62,.72))
# ---------------------------------------------------------------- Muster auf dem Lack (Ort im Raum oder im Stueck)
def _flammen(st,I,H,B,D,pos,nor,rng):
    """Flammenlack: Zungen laufen von x0 nach hinten"""
    x0,l=st.k.get('von',(10,14)); u=(x0-pos[...,0])/l; w=pos[...,2]*st.k.get('weite',1.)+pos[...,1]*.8; z=.55+.42*np.abs(((w*.42+.9*np.sin(u*5+w*.5)*.16)%1)*2-1); z2=z*.66; z3=z*.36; I=np.where((u<z)[...,None],c((60,20,14.)),I); I=np.where((u<z-.05)[...,None],c((204,52,24.)),I); I=np.where((u<z2)[...,None],c((234,130,34.)),I); return np.where((u<z3)[...,None],c((246,206,84.)),I)
def _zweiton(st,I,H,B,D,pos,nor,rng):
    z,f=st.k.get('ton',(8,'creme')); w=pos[...,2]+.25*np.sin(pos[...,0]*.25); I=np.where((w>z)[...,None],c(FARBE[f],float),I); return np.where((np.abs(w-z)<.22)[...,None],c((206,96,48.)),I)
def _streifen(st,I,H,B,D,pos,nor,rng):
    a=st.k.get('achse',1); m,b=st.k.get('band',(0,1.)); q=np.abs(pos[...,a]-m); return np.where((q<b)[...,None],c(FARBE[st.k.get('zweit','rot')],float),I)
def _warnfeld(st,I,H,B,D,pos,nor,rng): q=((pos[...,0]*st.k.get('rx',1.)+pos[...,1]+pos[...,2])/st.k.get('b',1.5))%2<1; return np.where(q[...,None],c((236,182,44.)),c((44,40,36.)))
def _hai(st,I,H,B,D,pos,nor,rng):
    """Haifischmaul an der Schnauze: (x vorn, z Mitte, Laenge, Hoehe)"""
    x1,zm,l,h=st.k['maul']; u=(x1-pos[...,0])/l; v=(pos[...,2]-zm)/h; o=np.sqrt(np.clip(1-u,0,1)); m=(np.abs(v)<.55*o+.05)&(u<1)&(u>-.4); z=np.abs(((pos[...,0]/l*7)%1)*2-1); zahn=(np.abs(v)>(.55*o)*(.45+.55*z))&m; I=np.where((np.abs(v)<.55*o+.17)[...,None]&(u<1.08)[...,None]&(u>-.4)[...,None],c((176,34,28.)),I); I=np.where(m[...,None],c((36,16,16.)),I); I=np.where(zahn[...,None],c((240,236,220.)),I)
    r=np.hypot((pos[...,0]-(x1-l*.62))/h,(pos[...,2]-(zm+h*.95))/h); I=np.where((r<.34)[...,None],c((240,236,220.)),I); return np.where((r<.17)[...,None],c((24,20,20.)),I)
MUSTER=dict(flammen=_flammen,zweiton=_zweiton,streifen=_streifen,warnfeld=_warnfeld,hai=_hai)
# ---------------------------------------------------------------- uebrige Oberflaechen
def _pol(H,B): return np.linspace(0,1,B)[None]*np.ones((H,1)),(np.arange(H)[:,None]+.5)/H*np.ones((1,B))          # Scheibe: Radius 0..1, Umlauf 0..1
def schaedel(u,v):
    """Totenschaedel in Feldkoordinaten -1..1 (v nach oben): 0 nichts, 1 Knochen, 2 Loch"""
    M=((u/.62)**2+((v-.22)/.60)**2<1)|((np.abs(u)<.40)&(v>-.62)&(v<.1)); L=((np.abs(u)-.27)/.19)**2+((v-.12)/.20)**2<1; N=(np.abs(u)<.10*(1.2-(v+.30)*4))&(v<-.10)&(v>-.30); Z=(v<-.38)&((np.abs(((u*5.0)%1)-.5)>.40)); return np.where(M&(L|N|Z),2,np.where(M,1,0))
def andere(st,H,B,D,pos,nor,maske,rng):
    s=st.stil; E=np.ones((H,B,3)); x=np.linspace(0,1,B)[None,:,None]; y=np.linspace(0,1,H)[:,None,None]; yy,xx=np.mgrid[:H,:B]; g1=r3(pos,2.2,1,3)[...,None]; g2=r3(pos,.4,4,2)[...,None]; R=rostfarbe(pos); rand=np.minimum(np.minimum(xx,B-1-xx),np.minimum(yy,H-1-yy))/D
    if s=='rost': 
        I=R*1.05; a=r3(pos,1.7,0,4); I=mix(I,c((196,150,104)),.5*st_(a,.55,.7)); e=max(1,int(D*.06)); 
        if min(H,B)>D*1.5: I[rand<.1]*=1.45
        return I
    if s=='rostdunkel': return R*.62+10
    if s=='blank':           # rohes Blech, geschliffen, an Kanten Rost
        I=E*c((178,176,170))*(.80+.25*r3(np.stack([pos[...,0]*.2,pos[...,1],pos[...,2]*3],-1),.5,2,3)[...,None]); return mix(I,R,.9*st_(g1[...,0]*.7+g2[...,0]*.3,.50,.60))
    if s in('alu','alub'):   # Flugzeughaut: Tafeln, dichte Nietreihen, Oelstreifen
        I=E*c(st.k.get('farbe',(196,200,200)))*(.88+.2*g1); g=max(8,int(D*3.4)); h=max(8,int(D*2.5)); I*=(.92+.16*(((yy//h)*7+(xx//g)*11)%5)/4)[...,None]; I[(yy%h<1)|(xx%g<1)]*=.5; n=max(3,int(D*.42)); q=((yy%h==max(1,int(D*.2)))&(xx%n<max(1,n//3)))|((xx%g==max(1,int(D*.2)))&(yy%n<max(1,n//3))); I[q]*=.55
        return mix(I,R,.75*st_(g1[...,0]*.6+g2[...,0]*.4,.60,.66))
    if s=='well':            # Wellblech, zinkgrau mit Rost
        a=(pos@c(st.k.get('welle',(1,1,0)),dtype=float)) if 1 else 0; w=np.sin(a*2*math.pi/st.k.get('per',.62))[...,None]; f=st.k.get('farbe'); I=E*c(FARBE.get(f,f) if f else (182,180,172),float)*(.80+.34*w); return mix(I,R*(.8+.35*w),st_(g1[...,0]*.75+g2[...,0]*.25,.47,.58))
    if s=='riffel':          # Riffelblech
        g=max(4,int(D*.5)); a=((xx//g+yy//g)%2==0); u=np.abs(((xx+yy) if 1 else 0)%g/g-.5)*2; v=np.abs(((xx-yy)%g)/g-.5)*2; I=E*c((152,146,134))*(.72+.25*g1); I=np.where(np.where(a,u,v)[...,None]<.28,I*1.4,I); return mix(I,R*.95,.8*st_(g1[...,0],.50,.64))
    if s=='gitter': 
        g=max(4,int(D*.6)); q=((yy+xx)%g<max(1,g//4))|((yy-xx)%g<max(1,g//4)); return np.where(q[...,None],c((176,140,104))*(.7+.6*g2),c((30,26,22)))
    if s=='loch': g=max(5,int(D*.8)); r=np.hypot(yy%g-g/2,xx%g-g/2); return np.where((r<g*.28)[...,None],c((26,22,20)),c((170,158,136))*(.75+.4*g1))
    if s=='gummi': I=E*c((66,62,58))*(.75+.4*g2); return mix(I,c((150,124,86)),.55*st_(g1[...,0],.45,.75))
    if s=='lauf': I=E*c((108,106,104))*(.80+.35*g1); return mix(I,R*.9,.55*st_(g1[...,0]*.5+g2[...,0]*.5,.52,.64))
    if s=='stahl': I=E*c((150,146,138))*(.82+.3*g2); return mix(I,R,.75*st_(g1[...,0]*.5+g2[...,0]*.5,.50,.60))
    if s=='schwarz': return E*c((16,14,13))
    if s=='dunkel': return E*c((52,46,40))*(.7+.6*g1)
    if s=='russ': return E*c((62,52,46))*(.6+.8*g1)
    if s=='holz': g=max(4,int(D*.85)); q=(yy if H<B else xx); I=E*c((172,134,84))*(.72+.5*(((q//g)*37%11)/10))[...,None]*(.8+.35*g1); I[q%g<max(1,g//7)]*=.35; return I
    if s=='plane': I=E*c(FARBE.get(st.k.get('farbe'),(168,150,104)),float)*(.68+.6*g1); return I*(.9+.14*np.sin(pos@c((1.3,.7,2.1)))[...,None])
    if s=='kupfer':          # Wicklung
        g=max(3,int(D*.3)); q=(xx%g)/g; I=E*c((206,120,62))*(.55+.75*np.sin(q*math.pi))[...,None]*(.85+.3*g1); return I
    if s=='warn': q=((yy+xx)//max(3,int(D*st.k.get('b',.9))))%2==0; I=np.where(q[...,None],c((236,182,44)),c((42,38,34)))*(.85+.3*g1); return mix(I,R,.9*st_(g1[...,0]*.6+g2[...,0]*.4,.55,.60))
    if s=='glas': 
        I=E*c((50,70,76))*(.8+.5*g1)+c((120,140,140))*np.exp(-(((x*.7+y*.6)-.55)/.12)**2)*.6; d=rand; I=np.where((d<.16)[...,None],c((120,96,66)),I)
        if st.k.get('riss',1):
            u,v=rng.uniform(.3,.7)*B,rng.uniform(.3,.7)*H; a=np.arctan2(yy-v,xx-u); r=np.hypot(yy-v,xx-u)/D; q=(np.abs(np.sin(a*4.5+np.sin(r*3)*.3))<.10/(r+.25))&(r<1.6); I[q]=I[q]*.5+90
        return I
    if s=='kanzel':          # Flugzeugglas mit Rahmen im Raum: (Achse, Abstand)
        I=E*c((58,86,98))*(.8+.4*g1)+c((150,176,180))*np.clip(nor[...,2:3]*1.3-.35,0,1)*.6; q=np.zeros((H,B),bool)
        for a,t,o in st.k.get('rahmen',()): q|=np.abs(((pos@c(a,float))-o+t/2)%t-t/2)<.17
        return np.where(q[...,None],c((206,206,196))*(.7+.4*g2),I)
    if s=='leuchte': return E*c(st.k.get('farbe',(255,226,160)))*(1.05-.45*x)
    if s=='glut': return E*(c((255,176,80))*np.clip(1.15-x,0,1)+c((70,18,6)))
    if s=='linse': return E*c((70,190,255))*(1.15-.75*x)+c((120,40,0))*np.clip(.3-x,0,1)
    if s=='gift': return E*c((120,216,46))*(.65+.6*g1)
    if s=='motor': 
        I=E*c((122,116,106))*(.6+.6*g1); g=max(3,int(D*.36)); I[(yy if H<B else xx)%g<g*.45]*=.5; return mix(I,R,.8*st_(g1[...,0],.5,.6))
    if s=='kuehler': g=max(3,int(D*.42)); q=(yy if st.k.get('quer') else xx)%g; return np.where((q<g*.45)[...,None],c((34,29,25)),c((186,170,140)))*(.7+.45*g2)
    if s=='felge':           # Stahlfelge: Wulst, Loecher, Muttern, Nabe; Farbe k farbe
        r,a=_pol(H,B); F=c(FARBE.get(st.k.get('farbe','creme')),float); I=E*F*(.75+.4*g1); I[(r>.86)]*=.55; I[(r>.80)&(r<.86)]*=1.25; q=(np.abs((a*8)%1-.5)<.24)&(r>.52)&(r<.72); I[q]=c((34,28,24)); q=(np.abs((a*5)%1-.5)<.14)&(r>.30)&(r<.40); I[q]=c((196,186,166)); I[(r<.22)]*=.75; I[(r>.22)&(r<.25)]*=.4; return mix(I,R,.9*st_(g2[...,0]*.6+r*.25+.1*g1[...,0],.50,.58))
    if s=='rolle':           # Laufrolle des Panzers
        r,a=_pol(H,B); F=c(FARBE.get(st.k.get('farbe','oliv')),float); I=E*F*(.8+.35*g1); I[r>.80]=c((70,64,58)); I[(r>.74)&(r<.80)]*=.45; n=st.k.get('loecher',5); q=(np.abs((a*n)%1-.5)<.20)&(r>.42)&(r<.66); I[q]*=.30; I[r<.26]=c((176,160,134)); I[(r>.26)&(r<.30)]*=.4; return mix(I,R,.85*st_(g1[...,0]*.6+g2[...,0]*.4,.52,.60))
    if s=='kettenseite': g=max(3,int(D*.8)); q=((xx if B>=H else yy)%g)<g*.66; return np.where(q[...,None],c((146,122,98)),c((44,36,30)))*(.65+.6*g1)
    if s in('fass',): 
        F=c(FARBE.get(st.k.get('farbe','rot')),float); I=E*F*(.75+.45*g1); 
        for q in(.02,.34,.66,.98): i=int(q*(B-1)); w=max(1,int(D*.09)); I[:,max(0,i-w):i+w]*=1.35; I[:,i+w:i+2*w]*=.45
        z=st.k.get('zeichen')
        if z: q=(x[0,:,0]>.40)&(x[0,:,0]<.60); I[:,q]=np.where((((yy+xx)//max(2,int(D*.35)))%2==0)[:,q][...,None],c((240,190,50)),c((36,32,30)))
        return mix(I,R,.95*st_(g1[...,0]*.6+g2[...,0]*.4,.50,.56))
    if s=='waben':           # Stirnseite eines Raketenbehaelters: Ringe von Loechern
        r,a=_pol(H,B); I=E*c((186,180,158))*(.8+.3*g1)
        for ra,n,w in((.0,1,.13),(.40,6,.13),(.76,12,.13)):
            q=((a*n)%1-.5)/n*2*math.pi*max(ra,1e-3); d=np.hypot(r-ra,q) if ra else r; voll=(np.floor(a*n)*7%5)>1; I=np.where((d<w)[...,None],c((30,26,24)),I); I=np.where(((d<w*.68)&(voll|(ra==0)))[...,None],c((206,70,40))*(1.1-d[...,None]*3),I)
        I[r>.94]*=.5; return I
    if s=='magnet':          # Unterseite des Elektromagneten: Polringe
        r,a=_pol(H,B); I=E*c((150,146,140))*(.8+.3*g1); I[(r>.34)&(r<.40)|(r>.84)&(r<.90)]=c((40,34,30)); q=(r>=.40)&(r<=.84); I[q]=(c((206,120,62))*(.6+.5*np.abs(np.sin(r*60)))[...,None])[q]; return I
    if s=='ladestreif':      # abgewetzter Munitionsgurt
        g=max(3,int(D*.34)); q=(xx if B>=H else yy)%g; I=E*c((214,166,72))*(.45+.8*np.sin(q*math.pi/g))[...,None]; return I
    if s=='schild':          # Emblem: Zahnrad mit Schaedel auf Lackresten
        F=c(FARBE.get(st.k.get('farbe','rot')),float); I=E*F*(.75+.4*g1); u=(xx+.5)/B*2-1; v=(yy+.5)/H*2-1; u,v=(v,-u) if st.k.get('quer') else (u,v); r=np.hypot(u,v); a=np.arctan2(v,u); q=(r<.82+.10*(np.sin(a*10)>0))&(r>.0); I=np.where(q[...,None],c((44,38,34)),I); k=schaedel(u*1.32,v*1.32+.02); I=np.where((k==1)[...,None],c((236,226,200)),np.where((k==2)[...,None],c((30,24,22)),I)); d=g1[...,0]*.6+g2[...,0]*.4; return np.where((d>.585)[...,None],R,I)
    if s=='stern':           # roter Stern (chinesische Beute), Scheibe
        r,a=_pol(H,B); w=math.pi/5; t=a*2*math.pi; q=np.abs((t+w)%(2*w)-w); m=r*(np.sin(q)*(.9-.36*math.cos(w))+np.cos(q)*.36*math.sin(w))<.9*.36*math.sin(w); return np.where(m[...,None],c((206,40,26)),c((98,122,72))*(.8+.35*g1))
    if s=='usstern':         # weisser Stern (amerikanische Beute)
        r,a=_pol(H,B); w=math.pi/5; t=a*2*math.pi; q=np.abs((t+w)%(2*w)-w); m=r*(np.sin(q)*(.9-.36*math.cos(w))+np.cos(q)*.36*math.sin(w))<.9*.36*math.sin(w); return np.where(m[...,None],c((236,232,220)),c(FARBE[st.k.get('farbe','tan')])*(.8+.35*g1))
    if s=='sack': h=max(4,int(D*.9)); b=max(8,int(D*1.8)); z=yy//h; u=np.abs((yy%h)/h-.5)*2; v=np.abs(((xx+(z%2)*b//2)%b)/b-.5)*2; return E*c((196,172,120))*(1.12-.55*np.maximum(u**4,v**6))[...,None]*(.8+.35*g1)
    raise ValueError(f'Oberflaeche {s} gibt es nicht')
LEUCHTET=('leuchte','glut','linse','schwarz','gift')
def kantennah(st,maske,t):
    k=np.pad(maske,1,constant_values=False); d=np.zeros(maske.shape)
    if st.zu: k[0]=k[1]; k[-1]=k[-2]
    for _ in range(t):
        q=k.copy(); q[1:-1,1:-1]=k[1:-1,1:-1]&k[:-2,1:-1]&k[2:,1:-1]&k[1:-1,:-2]&k[1:-1,2:]
        if st.zu: q[0]=q[1]; q[-1]=q[-2]
        k=q; d+=k[1:-1,1:-1]
    return np.where(maske,d/t,1)
def male(st,H,B,D,pos,nor,maske,ao,rng,schaden,brand):
    s=st.stil; blech=s in FARBE or s in('lack','team')
    if s=='team':
        n=r3(pos,2.6,1,3)[...,None]; q=r3(pos,.5,4,2)[...,None]; I=np.ones((H,B,3))*214*(.86+.2*n)*(.93+.14*q); d=n[...,0]*.65+q[...,0]*.35; I=np.where((d>.60)[...,None],I*.62,I); k=(d>.585)&(d<=.60); I[k]*=1.15
        e=max(1,int(D*.06)); r=max(1,D*.075); o=max(2,int(D*.28))
        if min(H,B)>D*1.2 and not st.k.get('tuch'):
            for p in range(o,B-o+1,max(5,int(D*1.4))): bolzen(I,p,o,r); bolzen(I,p,H-1-o,r)
    elif blech: I=lack(st,H,B,D,pos,nor,maske,rng)
    else: I=andere(st,H,B,D,pos,nor,maske,rng)
    I=np.asarray(I,float)
    if s in FARBE or s in('lack','alu','well','blank','creme','rost') and not st.k.get('bild'): I=fahnen(I,pos,nor,D)
    if s not in LEUCHTET and s not in('gummi','glas') and min(H,B)>D*.8:       # blank gescheuerte Kanten
        t=max(2,int(D*.32)); d=kantennah(st,maske,t); q=r3(pos,.6,2,2); I*=(.72+.28*np.clip(d*1.4,0,1))[...,None]; k=(d>0)&(d<=1.6/t)&(q>.44); I[k]=I[k]*.45+(c((206,190,160)) if s!='team' else 200)*.62
    if s not in LEUCHTET:
        staub=np.clip(nor[...,2],0,1)*np.clip(r3(pos,2.8,0,3)*1.8-.55,0,1)
        if s!='team': I=mix(I,c((206,176,124)),(.40*staub)[...,None]); z=np.clip(1-pos[...,2]/4.5,0,1)*np.clip(r3(pos,1.6,3,3)*2-.5,0,1); I=mix(I,c((178,146,98)),(.45*z)[...,None])
        I*=(.40+.68*ao)[...,None]
        I=mix(I,I*c((.92,.80,.68)),np.clip(.7-ao,0,.6)[...,None])
    if schaden:
        q=r3(pos,3.0,2,3); b=np.clip((q-.47)*7,0,1)[...,None]*.80*schaden; I=I*(1-b)+c((24,19,16))*b; yy,xx=np.ogrid[:H,:B]
        for _ in range(int(H*B/(D*D)*.16)):
            y,x=rng.integers(0,H),rng.integers(0,B); R=D*rng.uniform(.08,.22); w=int(R*2.4)+2; o=np.s_[max(0,y-w):y+w+1,max(0,x-w):x+w+1]; r=np.hypot(yy[o[0]]-y,xx[:,o[1]]-x); L=I[o]; L[r<R]=12; L+=(90*np.exp(-((r-R*1.3)/(R*.25))**2))[...,None]
    if brand:                 # ausgebrannt: Rost in Orange, Russ, weisse Asche
        g=I.mean(2,keepdims=True)/150; q=r3(pos,4.0,3,4); R=rostfarbe(pos)*1.0+c((26,8,0)); I=mix(I*.22,R*(.45+.6*g)*(.45+.6*ao)[...,None],.86); I=mix(I,c((34,29,27))*(.7+.5*g),.88*st_(q,.44,.56)); I=mix(I,c((176,168,158))*(.5+.5*ao)[...,None],.55*st_(r3(pos,1.6,5,4),.60,.72))
    return np.clip(I,0,255)
# ---------------------------------------------------------------- Himmelslicht
def wolke(S,dichte=9.,seed=1):
    """Punkte gleichmaessig auf allen Flaechen (als Schattenwerfer)"""
    r=np.random.default_rng(seed); T=[]
    for s in S:
        for t in s.dreiecke(): T.append([s.P[q] for q in t])
    T=np.array(T); A=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2; n=np.maximum(1,np.ceil(A*dichte)).astype(int); T=np.repeat(T,n,0); a,b=r.random((2,len(T),1)); k=(a+b)>1; a=np.where(k,1-a,a); b=np.where(k,1-b,b); return T[:,0]+a*(T[:,1]-T[:,0])+b*(T[:,2]-T[:,0])
def himmel(W,p,n,zelle=.42,N=26):
    """Anteil des Himmels, den jeder Punkt p mit Richtung n sieht"""
    g=np.zeros(len(p),np.float32); v=np.zeros(len(p),np.float32); W=W.astype(np.float32); p=p.astype(np.float32)+n.astype(np.float32)*.12
    for i in range(N):
        z=.06+.94*(i+.5)/N; q=i*2.399963; d=c((math.sqrt(1-z*z)*math.cos(q),math.sqrt(1-z*z)*math.sin(q),z),np.float32); e=np.cross(d,(.3,.9,.1)); e/=np.linalg.norm(e); f=np.cross(d,e); a=np.stack([W@e,W@f],1); mn=a.min(0)-1; m=((a.max(0)-mn)/zelle).astype(int)+3; j=((a-mn)/zelle).astype(int); G=np.full(m[0]*m[1],-1e9,np.float32); np.maximum.at(G,j[:,0]*m[1]+j[:,1],W@d)
        b=np.stack([p@e,p@f],1); j=np.clip(((b-mn)/zelle).astype(int),0,m-1); t=G[j[:,0]*m[1]+j[:,1]]-p@d; w=np.clip(n@d,0,1)+.04; s=np.clip(1-(t-.45)/.6,0,1); g+=w*s; v+=w
    return np.clip(g/v*(.55+.45*np.clip(n[:,2]*.5+.75,0,1)),0,1)
def atlas(S,G,seed,schaden=0,brand=0,rand=3,W=None,seele=1):
    """legt die Stuecke in ein G*G-Bild und bemalt sie. Stuecke mit gleichem k['bild'] teilen sich eine Stelle im Bild."""
    ein={}; U=[]
    for s in S:
        b=s.k.get('bild'); b=(b,s.P.shape,s.stil,s.k.get('farbe')) if b else None
        if b is None or b not in ein: U.append(s); ein[b]=s
    W=wolke(S) if W is None else W
    def pack(D):
        m=[(max(6,int(s.gr[0]*D*s.dichte)),max(6,int(s.gr[1]*D*s.dichte))) for s in U]; P=packen([(max(a),min(a)) for a in m],G,rand); return P and (m,P)
    lo,hi=1.,90.
    for _ in range(18):
        D=(lo+hi)/2
        if pack(D): lo=D
        else: hi=D
    D=lo; m,P=pack(D); bild=np.zeros((G,G,3)); L=[]
    for s,(b,h) in zip(U,m):
        n=s.P.shape[1]; V=s.UV.reshape(-1,2)*(b,h); idx=[tuple(q[0]*n+q[1] for q in t) for t in s.dreiecke()]; R,mk=raster(idx,V,b,h,np.c_[s.P.reshape(-1,3),s.N.reshape(-1,3)])
        if not mk.all() and mk.any():        # ausserhalb der Form: naechster Wert der Zeile, sonst Mitte
            R[~mk]=R[mk].mean(0)
        L.append((R.astype(np.float32),mk))
    p=np.concatenate([r[0][...,:3].reshape(-1,3) for r in L]); no=np.concatenate([r[0][...,3:].reshape(-1,3) for r in L]); ao=np.concatenate([himmel(W,p[i:i+400000],no[i:i+400000]) for i in range(0,len(p),400000)]); o=0
    for i,(s,(b,h),(px,py),(R,mk)) in enumerate(zip(U,m,P,L)):
        A=ao[o:o+h*b].reshape(h,b); o+=h*b; A=.45*A+.42 if s.k.get('bild') else A; q=np.pad(A,1,mode='edge'); A=(q[1:-1,1:-1]*2+q[:-2,1:-1]+q[2:,1:-1]+q[1:-1,:-2]+q[1:-1,2:])/6
        I=male(s,h,b,D*s.dichte,R[...,:3],R[...,3:],mk,A,np.random.default_rng(seed*1000+i),schaden,brand); I=np.pad(I,((rand,rand),(rand,rand),(0,0)),mode='edge'); quer=h>b
        if quer: I=I.transpose(1,0,2)
        bild[py-rand:py-rand+I.shape[0],px-rand:px-rand+I.shape[1]]=I; T=np.clip(s.UV*(b,h),.5,(b-.5,h-.5)); s.T=((T[...,::-1] if quer else T)+(px,py))/G
    for s in S:
        b=s.k.get('bild')
        if b: s.T=ein[(b,s.P.shape,s.stil,s.k.get('farbe'))].T
    return np.clip(255*(bild/255.)**.90*1.16,0,255).astype(np.uint8),D
def kettenbild(n=128):
    """vier Glieder einer rostigen Panzerkette, Laufrichtung waagrecht: Winkelstollen, Bolzen, Fuehrungszahn"""
    r=np.random.default_rng(5); X,Y=np.meshgrid(np.arange(n)*4/n%1,np.abs(np.arange(n)/(n-1)-.5)*2); I=np.ones((n,n,3))*c((150,122,94.)); w=(X-.30*Y)%1; I[w<.13]=c((40,33,28)); I[(w>.34)&(w<.62)&(Y<.9)]*=1.42; I[(w>=.62)&(w<.70)&(Y<.9)]*=.48; I[(Y>.90)]=c((186,168,140)); I[(Y>.90)&(X<.22)]=c((40,33,28)); I[(np.abs(Y-.42)<.045)]*=.5; i=np.arange(n)*4//n; I*=c((1.,.86,1.08,.93))[i][None,:,None]; I=mix(I,c((150,78,38)),.45*(r.random((n//4,n//4)).repeat(4,0).repeat(4,1)>.62)[...,None]); return np.clip(I*(.84+.3*r.random((n,n,1))),0,255).astype(np.uint8)
