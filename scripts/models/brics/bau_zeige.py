"""Vorschau:  python bau_zeige.py <Bild.png> <Spalten> NAME[@Blick][:Neigung][*Zoom][!D|E|S|DS|ES|N][#Bild der Bewegung][/x,y,z] ...
Dieselben Blaetter und Formen wie im Spiel, dazu Sonnenschatten wie in der Engine."""
import re,time,importlib
from bau_teile import *
MODUL=dict(JBBHQ='bau_hq',JBBKRAFT='bau_kraft',JBBNACH='bau_nach',JBBKAS='bau_kas'); BAUTEN=list(MODUL); MODUL.update(JBBWERK='bau_werk',JBBTURM='bau_turm',JBBFLAK='bau_flak',JBBFLUG='bau_flug'); BAUTEN2=list(MODUL)[4:]; TEILE2=['JBBWERKT','JBBFLAKR']; GROSS=dict(JBBTURM=(1024,1024,256),JBBFLAK=(1024,1024,256)); TEAM=('team','fahne'); BLAU=(.22,.46,.92)
def baue(n): return importlib.import_module(MODUL[n]).bau()
ZERST=dict(JBBKAS='bau_kas_e')          # eigener Bau fuer den Zustand E, mit eigenen Blaettern
def zerst(n): return importlib.import_module(ZERST[n]).bau()
def seed(n): return list(MODUL).index(n)*7+31
RM=lambda q:A_([[1-2*(q[1]**2+q[2]**2),2*(q[0]*q[1]-q[2]*q[3]),2*(q[0]*q[2]+q[1]*q[3])],[2*(q[0]*q[1]+q[2]*q[3]),1-2*(q[0]**2+q[2]**2),2*(q[1]*q[2]-q[0]*q[3])],[2*(q[0]*q[2]-q[1]*q[3]),2*(q[1]*q[2]+q[0]*q[3]),1-2*(q[0]**2+q[1]**2)]])
def stellung(B,S,bild,name='A'):
    """bewegliche Teile in der Haltung eines Bildes der Bewegung"""
    if name not in B.anim: return S
    KA=B.anim[name][1]; M={}
    def lage(k):
        if k not in M:
            p,e=B.knochen[k]; R0,t0=lage(e) if e else (np.eye(3),np.zeros(3)); d=A_(p,float)-(A_(B.knochen[e][0],float) if e else 0); R=np.eye(3)
            for art,W in KA.get(k,()):
                if art=='Q': R=RM(W[bild])
                else: d=d+W[bild]*np.eye(3)['XYZ'.index(art)]
            M[k]=(R0@R,R0@d+t0)
        return M[k]
    O=[]
    for s in S:
        if s.knochen in B.knochen: R,t=lage(s.knochen); s=copy.copy(s); s.P=(s.P-A_(B.knochen[s.knochen][0]))@R.T+t; s.N=s.N@R.T
        O.append(s)
    return O
def teilen(S): return [s for s in S if s.stil not in TEAM and s.stil not in BODEN],[s for s in S if s.stil in BODEN],[s for s in S if s.stil in TEAM]
def farbbild(X): x=X.astype(float).mean(2,keepdims=True); return np.repeat(np.clip(x*244/max(1,np.percentile(x[x>0],97)),0,255),3,2).astype(np.uint8)
def blaetter(B,n,G=2048,GB=2048,GT=512):
    """malt die drei Blaetter eines Bauwerks: Koerper, Boden, Spielerfarbe"""
    G,GB,GT=GROSS.get(n,(G,GB,GT)); a,b,t=teilen(B.S); ho=Hoehe([s for s in B.S if s.nur=='HDE' and s.knochen=='CHASSIS']); s=seed(n); return [Atlas(a,G).malen(s,ho),Atlas(b,GB).malen(s+1,ho),Atlas(t,GT).malen(s+2,ho)]
def glut(B,S):
    """Nachtlichter: Scheine und erleuchtete Fenster als additive Flaechen: Punkte, UV, Dreiecke, Farbe"""
    V,U,F,C=[],[],[],[]
    def feld(P,uv,f): o=len(V); V.extend(P); U.extend(uv); F.extend([(o,o+1,o+2),(o,o+2,o+3)]); C.extend([tuple(f)]*4)
    voll=[(.5,.5)]*4; rund=[(0,0),(1,0),(1,1),(0,1)]; r=np.random.default_rng(3)
    for i,(x,y,z,R,f,st) in enumerate(B.licht):
        c=tuple(st*q for q in f); z=z+.14+.008*i; feld([(x-R,y-R,z),(x+R,y-R,z),(x+R,y+R,z),(x-R,y+R,z)],rund,c)
        if R<3.2: a=R*.707; [feld([(x-a,y-a*v,z-R),(x+a,y+a*v,z-R),(x+a,y+a*v,z+R),(x-a,y-a*v,z+R)],rund,tuple(q*.6 for q in c)) for v in(-1,1)]
    for s in S:
        if s.stil in('fenster','schlitz','glas') and s.P.shape[:2]==(2,2):
            f=dict(fenster=(255,196,112),schlitz=(255,186,96),glas=(150,196,214))[s.stil]; st=dict(fenster=.32*(r.random()<.72),schlitz=.30,glas=.17)[s.stil]
            if st: P=s.P+s.N*.09; feld([P[0,0],P[1,0],P[1,1],P[0,1]],voll,tuple(st*q for q in f))
    return A_(V,float),A_(U,float),A_(F),A_(C,float)
def runden(C): return C
_c={}
def bild(q,b=1100,h=800,**kw):
    n,wi,ne,zo,z,fr,mi=q; t=time.time()
    e=n in ZERST and 'E' in z; c_=(n,e)
    if c_ not in _c: B=zerst(n) if e else baue(n); _c[c_]=(B,blaetter(B,n))
    B,At=_c[c_]; zu='E' if 'E' in z else 'D' if 'D' in z else 'H'; S=B.zustand(zu); S=stellung(B,S,fr) if zu!='E' else S; sch=dict(H=0,D=.8,E=1.4)[zu]; N=[]
    for i,(at,T) in enumerate(zip(At,teilen(S))):
        if T: X=at.blatt(sch,'S' in z,seed(n)+i); N.append((*netz(T),farbbild(at.blatt(sch*.6,False,5)) if i==2 else X,BLAU if i==2 else (1,1,1)))
    al=np.concatenate([x[0] for x in N]); print(n,z,'Dreiecke',sum(len(x[3]) for x in N),[len(x[3]) for x in N],'Ecken',sum(len(x[0]) for x in N),'Pkt/E',['%.1f'%a.D for a in At],'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f'%tuple(np.stack([al.min(0),al.max(0)],1).ravel()),'%.0fs'%(time.time()-t),flush=True); g=None
    if 'N' in z:
        V,U,F,C=glut(B,S); W=[]; K_=[]; L=[]      # Schein als feines Gitter, damit der runde Verlauf stimmt
        for i in range(0,len(F),2):
            a,b_,c_,d=V[F[i][0]],V[F[i][1]],V[F[i][2]],V[F[i+1][2]]; m=1 if U[F[i][0]][0]==.5 else 14; o=len(W); u=np.linspace(0,1,m+1)
            for y in u:
                for x in u: W.append((a*(1-x)+b_*x)*(1-y)+(d*(1-x)+c_*x)*y); K_.append(C[F[i][0]]*(1 if m==1 else np.clip(1-np.hypot(x-.5,y-.5)*2,0,1)**1.8))
            L+=[t_ for y in range(m) for x in range(m) for t_ in((o+y*(m+1)+x,o+y*(m+1)+x+1,o+(y+1)*(m+1)+x+1),(o+y*(m+1)+x,o+(y+1)*(m+1)+x+1,o+(y+1)*(m+1)+x))]
        g=(A_(W),A_(L),A_(K_)); kw=dict(kw,dunkel=.34,farbe=(.72,.84,1.25),grund=(26,30,40))
    return vorschau(N,B=b,H=h,winkel=wi,neig=ne,zoom=zo,mitte=mi,glut=g,**kw)
def lies(l):
    m=re.fullmatch(r'(\w+)(?:@(-?\d+))?(?::(\d+))?(?:\*([\d.]+))?(?:!(\w+))?(?:#(\d+))?(?:/([-\d.,]+))?',l); return m[1],float(m[2] or -45),float(m[3] or 38),float(m[4] or 1),m[5] or '',int(m[6] or 0),tuple(map(float,m[7].split(','))) if m[7] else None
if __name__=='__main__':
    z,s,*L=sys.argv[1:]; s=int(s); I=[bild(lies(l)) for l in L]; I+=[np.full_like(I[0],90)]*(-len(I)%s); write_png(z,np.ascontiguousarray(np.concatenate([np.concatenate(I[i:i+s],1) for i in range(0,len(I),s)])))
