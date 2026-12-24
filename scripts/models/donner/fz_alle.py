"""Alle Fahrzeuge und Flugzeuge: fertig(name, schaden) -> dict; schaden 0 heil, 1 beschaedigt, 2 Wrack. Dazu glut-Bild und Vorschau-Netze"""
from fz_a import *
try: from fz_b import *
except ImportError as e:
    if 'fz_b' not in str(e): raise
def _hol(n): return globals().get(n)
#  Kurzname -> (Bauplan, Modell, Bildgroesse), Reihenfolge = Symbole
ALLE=dict(bau=('leitungsbauer','JDVBAU',1024),last=('lasttraeger','JDVLAST',1024),mast=('mastwagen','JDVMAST',1024),spul=('spulenpanzer','JDVSPUL',1024),gong=('donnergong','JDVGONG',1024),kugel=('kugelblitzwerfer','JDVKUGEL',1024),wolk=('wolkenfaenger','JDVWOLK',1024),tromm=('donnertrommel','JDVTROMM',2048),reih=('blitzreiher','JDFREIH',1024),drach=('gewitterdrache','JDFDRACH',1024))
GESCHOSS=dict(ball=('kugelblitz','JDVBALL',128),speer=('speer','JDVSPEER',128))
FLUG=('reih','drach')
def glutbild(n=64):
    """blauweisses Glimmen mit feinen Entladungen (additiv)"""
    r=np.random.default_rng(5); q=rauschen(r,n,n,n/3,4); I=np.ones((n,n,3))*c((70,128,214.))*(.55+.7*q)[...,None]; z=np.exp(-(np.abs(rauschen(r,n,n,n/3,3)-.5)/.022)**2)[...,None]; return np.clip(I+c((150,170,190.))*z,0,255).astype(np.uint8)
GRUPPEN=('KETTE','GLUT','team')
def bauplan(n): return _hol((ALLE.get(n) or GESCHOSS[n])[0])()
def wrackform(S,K,flug,seed):
    """ausgebrannt: ohne Leuchten und Zierrat; Turm haengt schief, Bleche sind verbogen, alles liegt tiefer"""
    r=np.random.default_rng(seed); O=[]; kp={k:(rx(r.uniform(-9,9))@ry(r.uniform(-13,-5)),c((r.uniform(-1,1),r.uniform(-1.2,1.2),r.uniform(-1.3,-.6)))) for k in K if k!='CHASSIS'}; los=set(k for k in K if k[:4]=='TIRE' and r.random()<.34); wel=[(r.uniform(.12,.5)*c((math.cos(q),math.sin(q),.4)),r.uniform(0,6)) for q in r.uniform(0,6.3,7)]
    for s in S:
        if s.stil=='GLUT' or getattr(s,'zier',0) or s.knochen in los: continue
        P=s.P.copy(); k=s.knochen; e=k
        while e in K and K[e][0] not in(None,'CHASSIS'): e=K[e][0]           # ganze Baugruppe gemeinsam kippen
        if e in kp and k[:4] not in('TIRE','TREA'): R,d=kp[e]; o=c(K[e][1]); P=(P-o)@R.T+o+d
        h=np.clip((P[...,2:3]-2.5)/8,0,1); f=sum(np.sin(P@q+p) for q,p in wel)[...,None]/3; P=P+h*f*c((.5,.7,-.55))-h*c((0,0,.5)); P[...,2]=P[...,2] if flug else np.maximum(P[...,2],.02); t=Stueck(P,{'KETTE':'kettenrand','team':'nacht'}.get(s.stil,s.stil),('dir',0,0,1),glatt=s.glatt,zu=s.zu,dichte=s.dichte*.7,**s.k); t.N=s.N; t.dreh=s.dreh; t.UV=s.UV; O.append(t)
    return O
def fertig(n,schaden=0,G=None,anim=None,bild=0):
    m=(ALLE.get(n) or GESCHOSS[n]); G=G or m[2]; S,K,A=bauplan(n); seed=sum(map(ord,n)); flug=n in FLUG
    if schaden==2: S=wrackform(S,K,flug,seed); K={'CHASSIS':K['CHASSIS']}; G=min(1024,G//2)
    elif schaden==1:
        r=np.random.default_rng(seed); T=[]
        for s in S:
            if getattr(s,'zier',0) and r.random()<.45: continue
            T.append(s)
        S=T
    a=[s for s in S if s.stil not in GRUPPEN]; te=[s for s in S if s.stil=='team']; ke=[s for s in S if s.stil=='KETTE']; gl=[s for s in S if s.stil=='GLUT']; bi,D=atlas(a,G,seed,schaden,2 if G<512 else 3); tb=atlas(te,G//4,seed+1,schaden)[0] if te else None
    for s in gl: s.T=s.UV*(1.,1.)
    if anim: a,te,ke,gl=[pose(q,K,A[anim][1](bild)) for q in(a,te,ke,gl)]
    return dict(a=a,te=te,ke=ke,gl=gl,bild=bi,tbild=tb,K=K,A=A,D=D,name=m[1])
def hell(A): return np.clip(255*(A/255.)**.92*1.17,0,255)
def weiss(B): x=B.astype(float); return np.clip(x*255/max(1,np.percentile(x,99.5)),0,255).astype(np.uint8)
def netze(f,farbe=(.92,.76,.10)):
    O=[(*netz(f['a']),hell(f['bild']),(1,1,1),0)]
    if f['te']: O.append((*netz(f['te']),weiss(f['tbild']),farbe,0))
    if f['ke']: O.append((*netz(f['ke']),kettenbild(128),(1,1,1),0))
    if f['gl']: O.append((*netz(f['gl']),glutbild(),(1,1,1),1))
    return O
