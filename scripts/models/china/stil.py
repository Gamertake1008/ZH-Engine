"""Der Stil Chinas: Farben je General, eigene Oberflaechen und eigene Bauteile.

Vorgabe des Nutzers: nichts von der GLA wiederverwenden. Aus form.py kommt darum nur das Rechnen (Gitter, Drehkoerper, Quader,
Packen, Vorschau); jede Oberflaeche und jedes Bauteil steht hier. Eine unbekannte Oberflaeche ist ein Fehler, kein Rueckfall.

Fassungen (Kuerzel am Ende der Modellnamen):
  C  China       Heeresgruen mit Tarnflecken, rote Ziegeldaecher, Gold, Lautsprecher
  P  Panzer      blanker Stahl, dicke genietete Platten, Orange als Warnfarbe, graue Daecher
  I  Infanterie  Khaki, Sandsaecke, rote Banner, gruene Daecher
  N  Atom        helles Grau, gelb-schwarze Warnstreifen, blau leuchtende Reaktoren, ockergelbe Daecher
"""
import os,sys,math,contextlib,numpy as np
_h=os.path.dirname(os.path.abspath(__file__))
for _p in('../gla_luft','../../renderer/terrainhd','..','.'):       # gla_luft: nur form.py (Rechnen)
    _q=os.path.normpath(os.path.join(_h,_p)); sys.path.remove(_q) if _q in sys.path else None; sys.path.insert(0,_q)
import form
from form import Stueck,ring,rumpf,dreh,scheibe,viereck,kiste,fluegel,links,rechts,hoch,rohr,rauschen,atlas,netz,vorschau
c=np.array
FASSUNG='CPIN'
PAL=dict(
 C=dict(sand=(102,118,68),hell=(134,146,92),oliv=(76,90,50),graugruen=(90,104,74),braun=(96,82,52),grau=(122,124,116),fleck=((64,76,42),(124,108,66)),ziegel=(158,50,34),akzent=(176,38,26),putz=(168,162,138),beton=(142,142,130),boden=(118,116,98)),
 P=dict(sand=(98,106,106),hell=(132,140,138),oliv=(66,74,76),graugruen=(82,94,98),braun=(122,76,40),grau=(146,148,144),fleck=(),ziegel=(70,82,94),akzent=(214,110,26),putz=(128,132,130),beton=(116,120,120),boden=(96,98,98)),
 I=dict(sand=(150,132,84),hell=(178,160,112),oliv=(112,106,62),graugruen=(130,122,86),braun=(106,78,48),grau=(136,130,114),fleck=((116,92,56),(98,100,58)),ziegel=(56,104,74),akzent=(184,36,26),putz=(188,170,130),beton=(150,142,118),boden=(132,118,88)),
 N=dict(sand=(166,170,158),hell=(198,200,188),oliv=(104,114,108),graugruen=(134,142,136),braun=(182,148,48),grau=(150,154,152),fleck=(),ziegel=(188,138,42),akzent=(226,176,30),putz=(196,198,188),beton=(160,164,160),boden=(124,126,122)))
A='C'          # Fassung, die gerade gemalt wird
@contextlib.contextmanager
def fassung(f):
    global A
    alt=dict(form.FARBE),A
    try: form.FARBE.update({k:v for k,v in PAL[f].items() if k!='fleck'}); A=f; yield
    finally: form.FARBE.clear(); form.FARBE.update(alt[0]); A=alt[1]
def _polar(H,B): return np.arange(B)[None,:]/max(1,B-1)*np.ones((H,1)),(np.arange(H)[:,None]/H*2*math.pi)*np.ones((1,B))      # Scheiben: Radius, Winkel
def _stern(r,a,gross=.86,spitzen=5,innen=.40):
    """Maske eines Sterns in Polarkoordinaten"""
    w=math.pi/spitzen; q=np.abs((a+w)%(2*w)-w); R,i=gross,gross*innen; return r*(np.sin(q)*(R*math.cos(0)-i*math.cos(w))+np.cos(q)*i*math.sin(w))<R*i*math.sin(w)
def felder(rng,b,h,gr):
    """Reihen gleich hoher Platten, je Reihe versetzt"""
    n=max(1,round(h/gr)); O=[]
    for i in range(n):
        y0,y1=h*i//n,h*(i+1)//n; m=max(1,round(b/(gr*rng.uniform(1.0,1.7)))); X=[0]+[int(b*(j+rng.uniform(-.18,.18))/m) for j in range(1,m)]+[b]; O+=[(p,y0,q-p,y1-y0) for p,q in zip(X,X[1:])]
    return O
def niete(I,x,y,r,H,B):
    if r<=x<B-r and r<=y<H-r: I[y-r:y+r+1,x-r:x+r+1]*=.55; I[max(0,y-r):y,max(0,x-r):x+1]*=2.1
def _schaden(I,H,B,D,rng,schaden):
    if schaden: q=rauschen(rng,H,B,D*3.0,3)[...,None]; b=np.clip((q-.47)*7,0,1)*.86*schaden; I=I*(1-b)+c((16,13,11))*b
    return I
METALL=('sand','hell','oliv','graugruen','braun','team','grau','bug','rot','gold')
def blech(st,H,B,D,pos,nor,maske,rng,schaden):
    """Werksfrisches Blech: grosse Platten mit Fugen und Nietreihen, Tarnflecken, blanke Kanten; kein Flickwerk"""
    s=st.stil; F=form.FARBE; f={'rot':(168,34,24),'gold':(212,164,58),'bug':F['sand']}.get(s) or F[s]; I=np.ones((H,B,3))*c(f,float); n1=rauschen(rng,H,B,D*2.4)[...,None]; n2=rauschen(rng,H,B,D*.5,3)[...,None]
    fl=PAL[A]['fleck'] if s in('sand','hell','oliv','graugruen') and st.k.get('tarn',1) else ()
    if fl:                              # Tarnflecken aus Ort im Raum, damit sie ueber Stueckgrenzen laufen
        p=np.floor(pos*2.2)/2.2 if A=='C' else pos; w=lambda q,o:np.sin(p[...,0]*q+o)+np.sin(p[...,1]*q*1.27+o*2.1+p[...,0]*q*.4)+np.sin(p[...,2]*q*1.1+o*.7+p[...,1]*q*.5)
        for i,g in enumerate(fl): I=np.where((w(.62+.17*i,1.7+2.9*i)>.95+.1*i)[...,None],c(g,float)*(1.12 if s=='hell' else .85 if s=='oliv' else 1.),I)
    gr=st.k.get('platten',6.0)*D; e=max(1,int(D*.05)); niet=st.k.get('niet',A in'PN' or s=='grau')
    for x,y,b,h in felder(rng,B,H,max(8,gr)):
        x2,y2=min(B,x+b),min(H,y+h); Q=I[y:y2,x:x2]; 
        if Q.shape[0]<5 or Q.shape[1]<5: continue
        Q*=rng.uniform(.93,1.07); Q[:e]*=.42; Q[:,:e]*=.42; Q[e:2*e+1]*=1.20; Q[:,e:2*e+1]*=1.14
        if niet and min(b,h)>D*1.0:
            r=max(1,int(D*.07)); d=max(3,int(D*.24)); sp=max(6,int(D*.85))
            for p in range(x+d,x2-d+1,sp): niete(I,p,y+d,r,H,B); niete(I,p,y2-d,r,H,B)
            for p in range(y+d+sp,y2-d-sp//2,sp): niete(I,x+d,p,r,H,B); niete(I,x2-d,p,r,H,B)
    I*=.84+.28*n2; k=np.clip((n1-.46)*3,0,1)*.24; I=I*(1-k)+c((70,60,44))*k
    for _ in range(int(H*B/(D*D)*.14)):      # Regenlaeufer
        y,x=int(rng.integers(0,H)),int(rng.integers(0,B)); l=int(rng.uniform(.5,2)*D); q=I[y:y+max(1,int(D//16)),max(0,x-l):x]; q*=np.linspace(1,.78,q.shape[1])[None,:,None]
    if s=='gold': I*=(.75+.5*np.abs(np.sin(np.arange(H)*math.pi/max(2,H-1))))[:,None,None]
    if s=='team': I=np.repeat(I.mean(2,keepdims=True),3,2)
    d=kantenweite(st,maske,max(3,int(D*.5))); I*=.62+.38*np.clip(d*1.5,0,1); I=np.where((d>0)&(d<=2.0/max(3,int(D*.5)))&(n2>.46),I*1.55+(26 if s!='team' else 14),I); return I
def kantenweite(st,maske,t):
    kant=np.pad(maske,1,constant_values=False); d=np.zeros(maske.shape)
    if st.zu: kant[0]=kant[1]; kant[-1]=kant[-2]
    for _ in range(t):
        k=kant.copy(); k[1:-1,1:-1]=kant[1:-1,1:-1]&kant[:-2,1:-1]&kant[2:,1:-1]&kant[1:-1,:-2]&kant[1:-1,2:]
        if st.zu: k[0]=k[1]; k[-1]=k[-2]
        kant=k; d+=kant[1:-1,1:-1]
    return np.where(maske,d/t,1)[...,None]
URAN=(84,196,255)
EXTRA={}        # weitere Oberflaechen anderer Dateien: Name -> f(st,H,B,D,pos,nor,maske,rng) -> Bild
LEUCHTET=('uran','bildschirm','leuchte','glut','schwarz','glas','nachtlicht')
def male(st,H,B,D,pos,nor,maske,rng,schaden=0):
    s=st.stil
    F=form.FARBE
    if s in METALL: I=blech(st,H,B,D,pos,nor,maske,rng,schaden)
    else:
        n1=rauschen(rng,H,B,D*2.4)[...,None]; n2=rauschen(rng,H,B,D*.5,3)[...,None]; E=np.ones((H,B,3)); x=np.linspace(0,1,B)[None,:,None]; y=np.linspace(0,1,H)[:,None,None]; yy,xx=np.mgrid[:H,:B]
        if s in('beton','betond','putzc'):      # Fertigteile mit Fugen und Ankerloechern, unten dunkler
            I=E*c(F['putz' if s=='putzc' else 'beton'],float)*(.66 if s=='betond' else 1); I*=(.80+.34*rauschen(rng,H,B,D*4,5)[...,None])*(.90+.18*n2); g=max(8,int(D*5.2)); h=max(8,int(D*3.8))
            if s!='putzc':
                I[(yy%h<max(1,int(D*.08)))|(xx%g<max(1,int(D*.08)))]*=.52; I[((yy%h)==max(1,int(D*.08)))|((xx%g)==max(1,int(D*.08)))]*=1.18; r=np.hypot((yy%h)-h*.22,(xx%(g//2+1))-g*.25); I[r<max(1,D*.11)]*=.5
            z=pos[...,2:3]-pos[...,2].min()
            if np.ptp(pos[...,2])>2: I*=.70+.30*np.clip(z*.30+.3*n1,0,1); q=np.clip((np.sin(xx*7.1/max(4,D)+3*n1[...,0])-.72)*3,0,1)[...,None]*.22*np.clip(z/6,0,1); I*=1-q
        elif s=='dachziegel':                   # Mönch und Nonne: Rippen laufen den Hang hinab
            u=np.arange(B)/max(1,B-1); quer=st.k.get('quer',0); L=(yy if quer else xx); W=(xx if quer else yy); g=max(4,int(D*.95)); h=max(4,int(D*.80)); I=E*c(st.k.get('farbe') or F['ziegel'],float); I*=(.52+.72*np.abs(np.sin(L*math.pi/g)))[...,None]; I*=(1.12-.42*((W%h)/h)**2)[...,None]; I*=(.86+.24*(((L//g)*7+(W//h)*13)%5)/4)[...,None]*(.84+.3*n2); I*=.86+.26*n1
        elif s=='banner':                       # rotes Tuch mit goldenem Rand
            I=E*c((172,30,22),float)*(.72+.42*n1)*(.9+.2*n2); r=np.minimum(np.minimum(xx,B-1-xx),np.minimum(yy,H-1-yy)); e=max(2,int(D*.22)); I=np.where(((r>e)&(r<=2*e))[...,None],c((222,176,62))*(.8+.3*n2),I); I*=(.92+.10*np.sin(xx*2*math.pi/max(6,D*1.7)))[...,None]
        elif s in('sternrot','sterngold'):      # Scheibe mit Stern
            r,a=_polar(H,B); I=np.where((r>.90)[...,None],c((216,170,60)),E*c((166,32,22) if s=='sternrot' else F['sand'],float)); I=np.where(_stern(r,a)[...,None],c((236,190,70)) if s=='sternrot' else c((176,34,24)),I); 
            if s=='sterngold': I=np.where((_stern(r,a,.95)&~_stern(r,a,.82))[...,None],c((226,180,64)),I)
            I=I*(.78+.34*n2)
        elif s=='strahlen':                     # Warnzeichen Radioaktivitaet
            r,a=_polar(H,B); q=((a%(2*math.pi/3))<math.pi/3)&(r>.26)&(r<.82)|(r<.17); I=np.where(q[...,None],c((24,22,18)),c((230,182,30)))*(.74+.36*n1); I=np.where((r>.92)[...,None],c((24,22,18)),I)
        elif s=='lautsprecher': r,a=_polar(H,B); I=E*(.55+.6*np.abs(np.sin(r*9)))[...,None]*c((66,64,60)); I=np.where((r<.30)[...,None],c((150,140,112)),I); I=np.where((r>.90)[...,None],c((176,172,160)),I)*(.75+.4*n2)
        elif s=='uran': f=rauschen(rng,H,B,D*1.8,4)[...,None]; I=c(URAN)*(.62+.62*f)+c((120,60,0))*np.clip((n1-.55)*5,0,1)*.5
        elif s=='urantank':                     # Behaelter: helles Blech, leuchtendes Band, Warnring
            I=E*c((184,188,182))*(.72+.4*n1)*(.86+.24*n2); u=x[0,:,0]; I[:,(u>.42)&(u<.62)]=(c(URAN)*(.75+.5*n1))[:,(u>.42)&(u<.62)]; q=(u>.70)&(u<.80); I[:,q]=np.where((((yy+xx)//max(3,int(D*.5)))%2==0)[:,q][...,None],c((226,176,30)),c((28,26,22)))
            for p in(0,.40,.62,.985): i=int(p*B); I[:,i:i+max(2,int(D*.22))]=c((84,86,86))*(.8+.4*n2[:,i:i+max(2,int(D*.22))])
        elif s=='fenster':                      # Fensterband: k 'n' Felder
            n=st.k.get('n',4); I=E*c((40,56,64))*(.8+.5*n2)+c((50,70,76))*np.clip(1-np.abs(y-.35)*4,0,1); u=(x[0,:,0]*n)%1; v=y[:,0,0]; m=(np.minimum(u,1-u)<.09)[None]|((v<.10)|(v>.90)|(np.abs(v-.5)<.035))[:,None]; I=np.where(m[...,None],c(F['hell'])*.72,I)
        elif s=='tor': g=max(4,int(D*.75)); I=E*c(F['oliv'],float)*(.8+.3*n1); I*=(.62+.5*((yy%g)/g))[...,None]; I[yy%g<max(1,g//7)]*=.4; m=(yy>H*.80); I[m]=np.where((((yy+xx)//max(3,int(D*.8)))%2==0)[m][:,None],c((214,166,34)),c((28,26,22)))*.85
        elif s in('hof','strasse'):             # Platten im Hof, Asphalt mit Rand
            I=E*c(F['boden'] if s=='hof' else (78,78,76),float)*(.66+.62*rauschen(rng,H,B,D*9,5)[...,None])*(.88+.22*n2)
            if s=='hof': g=max(8,int(D*6)); m=(yy%g<max(1,int(D*.12)))|(xx%g<max(1,int(D*.12))); I[m]*=.55; I*=(.90+.18*(((yy//g)*7+(xx//g)*13)%5)/4)[...,None]
            else:
                for q in(.06,.94): i=int(q*H); w=max(1,int(D*.22)); I[max(0,i-w):i+w]=I[max(0,i-w):i+w]*.4+c((190,160,60))*.6
                w=max(1,int(D*.25)); i=H//2; m=(xx[0]%max(8,int(D*7)))<D*3.6; I[i-w:i+w,m]=I[i-w:i+w,m]*.4+c((196,190,170))*.55
        elif s=='holzrot': g=max(4,int(D*.8)); I=E*c((142,38,26),float)*(.72+.45*rauschen(rng,H,B,D*1.3,3)[...,None]); I[yy%g<max(1,g//8)]*=.4
        elif s=='rippen': g=max(4,int(D*.7)); q=(xx if B>=H else yy)%g; I=E*c(F['grau'],float)*(.45+.8*np.sin(q*math.pi/g))[...,None]*(.8+.35*n2)
        elif s=='kuehler': g=max(4,int(D*.55)); I=np.where((yy%g<g*.45)[...,None],c((26,25,24)),c(F['graugruen'],float))*(.7+.45*n2)
        elif s=='nachtlicht': I=E*c((255,214,140))
        elif s=='bildschirm': I=E*c((60,150,170))*(.6+.5*n1); I[yy%max(3,int(D*.3))==0]*=.5; I=np.where((np.minimum(np.minimum(x,1-x),np.minimum(y,1-y))<.06),30,I)
        elif s=='dornen': I=E*c((150,146,138))*(1.1-.7*x)*(.7+.5*n2)
        elif s in('stahl','lauf'): I=E*c((138,142,142) if s=='stahl' else (62,66,68),float)*(.55+.85*np.abs(np.sin(y*2*math.pi+.6))**2)*(.84+.28*n2)
        elif s=='schwarz': I=E*c((13,14,15),float)
        elif s=='dunkel': I=E*c((38,40,41),float)*(.7+.6*n1)
        elif s=='glut': I=E*(c((255,170,80))*np.clip(1.15-x,0,1)+c((60,14,4)))*(.8+.4*n2)
        elif s=='leuchte': I=E*c(st.k.get('farbe',(255,232,170)))*(1.05-.4*x)
        elif s=='duese': r=max(3,H//24); I=E*c((104,104,108))*(.5+.7*np.sin(x*math.pi))*(1-.5*((yy%r)<max(1,r//4)))[...,None]+c((40,24,60))*np.clip(x-.5,0,1); I=I*(.85+.3*n2)
        elif s=='glas':                         # getoente Kanzel mit Streben
            I=E*c((26,44,58))*(.8+.4*n2)+c((110,150,170))*(np.exp(-((y-.36)/.06)**2)*.8+np.exp(-((y-.62)/.04)**2)*.35)
            for q in st.k.get('rahmen',(0,1)): i=int(q*(B-1)); e=max(2,int(D*.10)); I[:,max(0,i-e):i+e]=c(F['hell'])*.72
            for q in st.k.get('laengs',()): i=int(q*(H-1)); e=max(2,int(D*.08)); I[max(0,i-e):i+e]=c(F['hell'])*.72
        elif s=='reifen': g=max(4,int(D*.36)); q=((yy+np.abs(xx-B/2)*.8)%g<g*.5); I=np.where(q[...,None],c((58,58,58)),c((32,32,33)))*(.8+.4*n2)
        elif s in('felge','rolle'):             # Rad: Felge in Fahrzeugfarbe, sechs Schrauben; Rolle mit Gummirand
            r,a=_polar(H,B); I=np.where((r>.72)[...,None],c((42,42,43)),E*c(F['oliv'],float)*1.15); I=np.where(((r>.40)&(r<.46)|(r>.68)&(r<.72))[...,None],I*.5,I); q=(np.abs((a*6/2/math.pi)%1-.5)<.16)&(r>.52)&(r<.62); I[q]*=.35; I=np.where((r<.24)[...,None],c((150,146,132)),I)*(.8+.35*n2)
        elif s=='kettenrand': g=max(4,int(D*.7)); q=((xx if B>=H else yy)%g)<g*.7; I=np.where(q[...,None],c((86,88,88)),c((24,24,25)))*(.75+.4*n1)
        elif s=='kettenglied': g=max(6,H//8); q=yy%g; I=E*c((84,86,86))*(.75+.35*n2); I[q<g*.22]*=.25; I[(q>g*.45)&(q<g*.62)]*=1.45; I=np.where((np.abs(x-.5)<.09)&((q>g*.3)[...,None]),I*1.3,I); I=np.where((np.abs(x-.2)<.02)|(np.abs(x-.8)<.02),I*.4,I)
        elif s=='motor': I=E*c((70,74,74))*(.6+.7*n1); g=max(4,int(D*.5)); I[yy%g<g*.4]*=.55; I[:,(np.arange(B)%max(8,int(D*1.8)))<max(1,int(D*.12))]=c((150,96,54))
        elif s=='gitter': g=max(5,int(D*.6)); q=((yy+xx)%g<max(1,g//4))|((yy-xx)%g<max(1,g//4)); I=np.where(q[...,None],c((150,152,148)),c((22,23,24)))*(.8+.3*n2)
        elif s=='warn': I=np.where((((yy+xx)//max(3,int(D*.9)))%2==0)[...,None],c((228,176,34)),c((26,25,23)))*(.78+.3*n1)
        elif s=='blatt': I=E*c((66,70,72))*(.8+.35*n2); I=np.where((x>.86)&(x<.93),c((186,40,28)),I); I=np.where(x>.95,c((214,170,60)),I)
        elif s in('rakete','bombe','gefechtskopf'):   # Rumpf hell, rote Ringe, goldene Spitze
            I=E*c((206,206,196) if s=='rakete' else F['oliv'] if s=='bombe' else (178,36,24),float)*(.80+.3*n1); I=np.where((x>.60)&(x<.66)|(x>.12)&(x<.15),c((176,34,24)),I); I=np.where(x>.86,c((214,168,58)),I)*(.88+.2*n2)
        elif s=='sandsack': h=max(5,int(D*.8)); b=max(9,int(D*1.7)); z=yy//h; u=np.abs((yy%h)/h-.5)*2; v=np.abs(((xx+(z%2)*b//2)%b)/b-.5)*2; I=E*c((150,146,112))*(1.1-.6*np.maximum(u**4,v**6))[...,None]*(.82+.3*n1)
        elif s=='tarnnetz': q=rauschen(rng,H,B,D*1.5,3)[...,None]; I=np.where(q>.55,c(F['oliv']),np.where(q>.42,c(F['sand']),c(F['oliv'])*.55))*(.75+.4*n2); g=max(3,int(D*.4)); I[(yy%g<1)|(xx%g<1)]*=.5
        elif s=='munition': g=max(4,int(D*.8)); I=E*c(F['oliv'],float)*(.85+.3*n1); I[(np.minimum(np.minimum(xx,B-1-xx),np.minimum(yy,H-1-yy))<max(1,g//5))]*=.5; I=np.where((np.abs(y-.5)<.10)&(x>.2)&(x<.8),c((222,180,60)),I)
        elif s in EXTRA: I=EXTRA[s](st,H,B,D,pos,nor,maske,rng)
        elif s!='siebloch': raise ValueError(f'Oberflaeche {s} gibt es fuer China nicht')
        else: g=max(5,int(D*.8)); r=np.hypot(yy%g-g/2,xx%g-g/2); I=np.where((r<g*.27)[...,None],c((20,19,18)),c(F['grau'],float))*(.65+.5*n1)
    if s not in LEUCHTET: I=I*(.80+.20*nor[...,2:3])
    for (o,r,q) in st.k.get('russ',()): dd=np.linalg.norm((pos-c(o))/c(r),axis=2)[...,None]; I=I*(1-q*np.clip(1.25-dd,0,1)*.8)
    I=_schaden(I,H,B,D,rng,schaden)
    if form.SCHNEE and s not in LEUCHTET:
        q=rauschen(rng,H,B,D*3.4,4)[...,None]; k=np.clip((nor[...,2:3]-.30)*2.6,0,1); k=k*np.clip((q-.52)*7,0,1)*.85 if s=='strasse' else k*np.clip((q-.30)*6,.12,1)*.93 if s=='hof' else np.clip(k*1.25-np.clip((.42-q)*5,0,.7),0,1)*.95; I=I*(1-k)+c((214,220,230))*.94*k*(1-.25*schaden)
    return np.clip(I,0,255)
form.male=male
# ---------------------------------------------------------------- kleine Zeichen und Anbauten fuer alles
def stern(o,ax,r,stil='sterngold',**k): return [scheibe(o,ax,r,stil,20,dichte=1.5,**k)]
def leucht(o,l,r,ax=(0,0,1),n=12,**k):
    """leuchtender Uranbehaelter zwischen zwei Kappen"""
    o,ax=c(o,float),c(ax,float); ax/=np.linalg.norm(ax); S=[dreh(o,ax,[(0,r*1.12),(l*.16,r*1.12),(l*.17,r)],'grau',n,**k),dreh(o+ax*l*.17,ax,[(0,r*.94),(l*.66,r*.94)],'uran',n,**k),dreh(o+ax*l*.83,ax,[(0,r),(.01,r*1.12),(l*.16,r*1.12)],'grau',n,**k),scheibe(o+ax*l,ax,r*1.12,'grau',n,**k),scheibe(o,-ax,r*1.12,'grau',n,**k)]; h=c((0,0,1.)) if abs(ax[2])<.9 else c((1.,0,0)); e=np.cross(h,ax); e/=np.linalg.norm(e); f=np.cross(ax,e)
    for i in range(4): q=math.radians(45+90*i); p=o+(math.cos(q)*e+math.sin(q)*f)*r*1.04; S+=rohr(p,p+ax*l,r*.10,'stahl',4,enden=False,**k)
    return S
def lautsprecher(o,ax,r,l=None,**k):
    """Trichterlautsprecher, Oeffnung in Richtung ax"""
    o,ax=c(o,float),c(ax,float); ax/=np.linalg.norm(ax); l=l or r*1.5; return [dreh(o-ax*l,ax,[(0,r*.36),(l*.35,r*.40),(l*.75,r*.72),(l,r)],'hell',12,**k),scheibe(o-ax*.04*r,ax,r*.97,'lautsprecher',12,dichte=1.2,**k),scheibe(o-ax*l,-ax,r*.36,'dunkel',8,dichte=.5,**k)]

# ---------------------------------------------------------------- Bauteile fuer Fahrzeuge und Flugzeuge
def an(S,kn):
    for s in S: s.knochen=kn
    return S
def rotor(o,r,n,kn,ax=(0,0,1),breit=.6,saebel=.10,**k):
    """Rotor mit saebelfoermigen Blaettern und Nabe"""
    o,ax=c(o,float),c(ax,float); h=c((0,0,1.)) if abs(ax[2])<.9 else c((1.,0,0)); e=np.cross(h,ax); e/=np.linalg.norm(e); f=np.cross(ax,e); S=[dreh(o-ax*.3,ax,[(0,r*.07),(.45,r*.06),(.6,.02)],'stahl',10,knochen=kn)]
    for i in range(n):
        a=2*math.pi*i/n; q=math.cos(a)*e+math.sin(a)*f; t=np.cross(ax,q); G=[]
        for s,b in((.06,.45),(.25,1.),(.6,1.05),(.85,.9),(1.,.35)): m=o+q*r*s-t*r*saebel*s**2.5; G.append([m-t*breit*b,m+(t+ax*.25)*breit*b])
        for v in(1,-1): S.append(Stueck(G,'blatt',('dir',*(ax*v)),knochen=kn,dichte=.8))
    return S
def rad(m,r,b,**k):
    m=c(m,float); return [dreh(m-(0,b/2,0),(0,1,0),[(0,r*.86),(b*.15,r),(b*.85,r),(b,r*.86)],'reifen',16,dichte=.7,**k)]+[scheibe(m+(0,v*b/2,0),(0,v,0),r*.86,'felge',16,**k) for v in(1,-1)]
def trieb(x,y,z,l,r,ein='stahl',mantel='sand',**k):
    """Strahltriebwerk: Einlauflippe, Schaufeln, Mantel, Duese; x = Vorderkante"""
    return [rumpf([(x-.1,z,r*.84,r*.84,r*.84),(x,z,r*.92,r*.92,r*.92),(x-.35,z,r,r,r)],ein,16,cy=y,ref=(x-l/2,y,z),**k),scheibe((x-.7,y,z),(1,0,0),r*.86,'rippen',16,**k),dreh((x-.9,y,z),(1,0,0),[(0,r*.30),(.5,r*.2),(.9,.02)],'stahl',10,**k),rumpf([(x-.35,z,r,r,r),(x-l*.45,z,r*1.04,r*1.04,r*1.04),(x-l*.8,z,r*.86,r*.86,r*.86)],mantel,16,cy=y,**k),rumpf([(x-l*.8,z,r*.86,r*.86,r*.86),(x-l,z,r*.62,r*.62,r*.62)],'duese',16,cy=y,**k),scheibe((x-l*.97,y,z),(-1,0,0),r*.56,'glut',14,**k)]
def lenkwaffe(o,l,r,kopf='rakete',ax=(1,0,0),**k):
    """Rakete mit vier Heckflossen; o = Heck"""
    o,ax=c(o,float),c(ax,float); ax/=np.linalg.norm(ax); h=c((0,0,1.)) if abs(ax[2])<.9 else c((1.,0,0)); e=np.cross(h,ax); e/=np.linalg.norm(e); f=np.cross(ax,e); S=[dreh(o,ax,[(0,r*.8),(l*.05,r),(l*.80,r),(l*.92,r*.62),(l,.02)],kopf,10,**k),scheibe(o,-ax,r*.8,'schwarz',10,dichte=.4,**k)]
    for a in(45,135,225,315):
        q=math.cos(math.radians(a))*e+math.sin(math.radians(a))*f; n=np.cross(ax,q)
        for v in(1,-1): S.append(viereck(o+ax*l*.20+q*r*.9,o+q*r*.9,o-ax*l*.02+q*r*2.3,o+ax*l*.07+q*r*2.3,'grau',tuple(n*v),dichte=.6,**k))
    return S
def wanne(sek,stil,oben=None,vorn=None,hinten=None,boden='dunkel',cy=0,**k):
    """kantiger Kasten aus Querschnitten (x, unten, oben, halbe Breite unten, halbe Breite oben)"""
    S=[]; P=lambda e,y,z:(e[0],cy+y,z)
    for a,b in zip(sek,sek[1:]):
        S.append(viereck(P(a,-a[4],a[2]),P(b,-b[4],b[2]),P(b,b[4],b[2]),P(a,a[4],a[2]),oben or stil,(a[2]-b[2],0,b[0]-a[0]),glatt=False,**k))
        for v in(1,-1): S.append(viereck(P(a,v*a[3],a[1]),P(b,v*b[3],b[1]),P(b,v*b[4],b[2]),P(a,v*a[4],a[2]),stil,(0,v,0),glatt=False,**k))
        if boden: S.append(viereck(P(a,-a[3],a[1]),P(b,-b[3],b[1]),P(b,b[3],b[1]),P(a,a[3],a[1]),boden,(0,0,-1),glatt=False,**{**k,'dichte':.35}))
    for e,o,st in((sek[0],-1,hinten),(sek[-1],1,vorn)):
        if e[2]-e[1]>.05: S.append(viereck(P(e,-e[3],e[1]),P(e,e[3],e[1]),P(e,e[4],e[2]),P(e,-e[4],e[2]),st or stil,(o,0,0),glatt=False,**k))
    return S
def geschuetz(a,b,r,kn=None,stufe=True,**k):
    """Panzerrohr: Wiege, Waermeschutzhuelle in Ringen, gelochte Muendungsbremse"""
    k=dict(k,**({'knochen':kn} if kn else {})); a,b=c(a,float),c(b,float); d=b-a; L=np.linalg.norm(d); P=[(0,r*1.9),(L*.13,r*1.8),(L*.15,r*1.25)]
    for i in range(3): q=L*(.18+.19*i); P+=[(q,r*1.22),(q+L*.02,r*1.34),(q+L*.15,r*1.30),(q+L*.17,r*1.12)]
    P+=[(L*.86,r),(L*.87,r*1.6),(L*.99,r*1.6),(L,r*1.35)]; m=a+d*.93; o=np.cross(d,(0,0,1.)); o/=np.linalg.norm(o)
    return [dreh(a,d,P,'graugruen' if stufe else 'lauf',14,niet=0,tarn=0,platten=20,**k),scheibe(b,d,r*1.35,'stahl',14,**k),scheibe(b+d/L*.05,d,r*.85,'schwarz',14,dichte=.6,**k)]+[scheibe(m+o*v*r*1.62,o*v,r*.8,'schwarz',8,dichte=.6,**k) for v in(1,-1)]
def turmkranz(x,y,z,r,h=.55,**k): return [dreh((x,y,z),(0,0,1),[(0,r*1.04),(h*.5,r*1.04),(h*.5,r*.96),(h,r*.96)],'stahl',24,**k)]
def luke(x,y,z,r,**k):
    """Kommandantenluke mit Sehschlitzen und aufgeklapptem Deckel"""
    S=[dreh((x,y,z),(0,0,1),[(0,r*1.05),(r*.6,r)],'hell',12,**k),scheibe((x,y,z+r*.6),(0,0,1),r,'dunkel',12,**k),dreh((x-r*1.05,y,z+r*.75),(-1,0,.55),[(0,r*.95),(.14,r*.95)],'grau',12,**k),scheibe((x-r*1.05,y,z+r*.75),(1,0,-.55),r*.95,'dunkel',12,**k)]
    for a in range(0,360,60): q=math.radians(a); S+=kiste((x+r*1.02*math.cos(q),y+r*1.02*math.sin(q),z+r*.34),(.16,r*.5,r*.32),'schwarz',dreh_=a,seiten='X',**k)
    return S
def saecke_(P,z,h=1.2,b=.9,**k):
    """Sandsackwand entlang eines Linienzugs"""
    S=[]
    for (x0,y0),(x1,y1) in zip(P,P[1:]):
        d=c((x1-x0,y1-y0,0.)); L=np.linalg.norm(d); d/=L; q=c((-d[1],d[0],0.)); G=[[c((x0,y0,z))+d*L*s+q*b/2*u+c((0,0,h*w)) for u,w in((-1.1,0),(-1,.5),(-.75,.92),(0,1.04),(.75,.92),(1,.5),(1.1,0))] for s in(0,.5,1)]; S.append(Stueck(G,'sandsack',((x0+x1)/2,(y0+y1)/2,z),**k))
        for g,v in((G[0],-1),(G[2],1)): S.append(Stueck([[g[0],g[6]],[g[1],g[5]],[g[2],g[4]]],'sandsack',('dir',*(d*v)),**k))
    return S
def banner_(m,g,v=1,**k):
    """haengendes Banner an einer Seitenwand (Normale y*v): m = Mitte, g = (Laenge, Hoehe)"""
    x,y,z=m; l,h=g; O=[Stueck([[(x+l*(s-.5),y+v*(.05+.12*math.sin(s*9)*w),z-h*w) for w in(0,.33,.66,1)] for s in np.linspace(0,1,9)],'banner',('dir',0,v,0),**k)]; return O+[scheibe((x,y+v*.24,z-h*.5),(0,v,0),h*.34,'sterngold' if 0 else 'sternrot',16,dichte=1.4,**k)]
