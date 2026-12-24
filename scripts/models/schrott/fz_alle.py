"""Verzeichnis der Fahrzeuge des Schrottbarons und ihr Zusammenbau.
Bauplan() -> (Stuecke, Knochen, Teile): Teile = eigene Meshes, die das Spiel ein- und ausblendet.
fertig(name) -> Verzeichnis mit Stuecken, Bildern, Knochen; netze(...) -> Eingabe fuer die Vorschau"""
from fz_a import *; from fz_b import *; from fz_c import *; from fz_geschoss import *
import fz_anbau
#  Name -> (Bauplan, Modell, Bildgroesse, Haltung in der Vorschau)
ALLE=dict(absch=(absch,'JSVABSCH',1024,{}),buggy=(buggy,'JSVBUGGY',1024,{}),flick=(flickenpanzer,'JSVFLICK',1024,{}),bus=(bus,'JSVBUS',1024,{}),feuer=(feuer,'JSVFEUER',1024,{}),
 flak=(flak,'JSVFLAK',1024,dict(TURRETEL=38)),orgel=(orgel,'JSVORGEL',1024,dict(TURRETEL=22)),birne=(birne,'JSVBIRNE',1024,{}),magn=(magn,'JSVMAGN',2048,{}))
GESCHOSS=dict(harp=(harp,'JSVHARP',256,{}),rak=(rak,'JSVRAK',256,{}),muell=(muell,'JSVMUELL',256,{}))
_w={}
def waffen(G=1024,schaden=0):
    """gemeinsames Bild aller Waffenteile"""
    if (G,schaden) not in _w:
        L={n+'01':f() for n,f in WAFFEN.items()}; W=np.concatenate([wolke(schieb(kopie(S),(60*i,0,0))) for i,S in enumerate(L.values())]); A=[]
        for i,S in enumerate(L.values()): A+=schieb(S,(60*i,0,0))
        B,D=atlas(A,G,77,schaden,W=W); _w[G,schaden]=(B,{n:[s.T for s in S] for n,S in L.items()})
    return _w[G,schaden]
def kinder(K,n):
    O={n}; neu=1
    while neu:
        neu=0
        for k,(e,_) in K.items():
            if e in O and k not in O: O.add(k); neu=1
    return O
def fertig(n,schaden=0,brand=0,G=None):
    f,N,g,pose=ALLE.get(n) or GESCHOSS[n]; seed=sum(map(ord,n)); S,K,T=f(); S=[s for s in S if s is not None]
    if brand:
        import fz_wrack; S=fz_wrack.wrack(n,S,K); K=kn(); T={}; pose={}
    ke=[s for s in S if s.stil=='KETTE']; te=[s for s in S if s.stil=='team']; a=[s for s in S if s.stil not in('team','KETTE')]; W=wolke(S,9 if len(S)<2500 else 6); X=dict(name=n,modell=N,a=a,te=te,ke=ke,K=K,teile=T,pose=pose)
    X['A'],X['D']=atlas(a,G or g,seed,schaden,brand,W=W,rand=3 if (G or g)>256 else 2); X['B']=atlas(te,(G or g)//4,seed+1,schaden,W=W,rand=2)[0] if te else None
    ei=[s for m,q in T.items() if m[:-2] not in WAFFEN for s in q]; X['P']=atlas(ei,min(1024,(G or g)//2),seed+2,schaden,W=np.concatenate([W,wolke(ei)]))[0] if ei else None; q=[m for m in T if m[:-2] in WAFFEN]
    if q:
        X['W'],L=waffen(1024 if (G or g)>=1024 else 512,schaden)
        for m in q:
            for s,t in zip(T[m],L[m]): s.T=t
    return X
def netze(X,teile=(),pose=0,farbe=(.90,.20,.13)):
    """teile: Namen ohne 01; TEIL 'ohne' laesst alles weg"""
    O=[]; K=X['K']; dr=[]
    if pose:
        for b,g in X['pose'].items(): dr.append((kinder(K,b),c(K[b][1],float),g))
    def dazu(S,B,fa=(1,1,1)):
        for kn_ in dict.fromkeys(s.knochen for s in S):
            V,N,T,F=netz([s for s in S if s.knochen==kn_])
            for M,o,g in dr:
                if kn_ in M: q=math.radians(g); R=c([[math.cos(q),0,-math.sin(q)],[0,1,0],[math.sin(q),0,math.cos(q)]]); V=(V-o)@R.T+o; N=N@R.T
            O.append((V,N,T,F,B,fa))
    dazu(X['a'],X['A']); 
    if X['te']: dazu(X['te'],np.clip(X['B']*1.12,0,255),farbe)
    for t in teile: m=t+'01'; dazu(X['teile'][m],X['W'] if t in WAFFEN else X['P'])
    if X['ke']:
        V,N,T,F=netz(X['ke']); J=[j for t in F for j in t]; V,N,T=V[J],N[J],T[J].copy(); F=[(j,j+1,j+2) for j in range(0,len(J),3)]
        for t in F: t=list(t); T[t,0]=(T[t,0]-math.floor(T[t,0].min()))/8; T[t,1]/=8
        O.append((V,N,T,F,np.tile(kettenbild(128),(8,8,1)),(1,1,1)))
    return O
