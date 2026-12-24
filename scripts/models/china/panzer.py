"""Die 20 Fahrzeuge der chinesischen Stahlwerke (Bauplaene in panzer_a.py und panzer_b.py) und ihre Geschosse.
fertig(name) -> Stuecke, Spielerfarbe, Ketten, Bilder, Knochen, Punktdichte"""
from panzer_b import *
def granate(): return [dreh((-1.3,0,0),(1,0,0),[(0,.36),(.2,.46),(1.5,.46),(2.1,.30),(2.8,.02)],'bombe',10),scheibe((-1.3,0,0),(-1,0,0),.36,'glut',8)],kn()
def gewitterrakete(): return lenkwaffe((-3.4,0,0),6.8,.55,'rakete')+[scheibe((-3.45,0,0),(-1,0,0),.44,'glut',8)],kn()
def hagelrakete(): return lenkwaffe((-1.9,0,0),3.8,.26,'gefechtskopf')+[scheibe((-1.95,0,0),(-1,0,0),.22,'glut',8)],kn()
def atomgranate(): return leucht((-1.3,0,0),2.6,.75,(1,0,0),10)+[dreh((1.3,0,0),(1,0,0),[(0,.84),(.8,.6),(1.5,.03)],'rot',10),scheibe((-1.35,0,0),(-1,0,0),.7,'warn',10)],kn()
#  Name -> (Bauplan, Fassung, Modell, Bildgroesse)
ALLE=dict(luchs=(luchs,'C','JCPLUCHS',1024),mammut=(mammut,'C','JCPMAMM',1024),himmelsgewitter=(himmelsgewitter,'C','JCPGEWIT',1024),lauscher=(lauscher,'C','JCPLAUSC',1024),kaiser=(kaiser,'C','JCPKAIS',2048),
 dachs=(dachs,'P','JCPDACHS',1024),nashorn=(nashorn,'P','JCPNASH',1024),belagerer=(belagerer,'P','JCPBELAG',1024),adlerauge=(adlerauge,'P','JCPADLER',1024),titan=(titan,'P','JCPTITAN',2048),
 stier=(stier,'I','JCPSTIER',1024),salamander=(salamander,'I','JCPSALAM',1024),hagel=(hagel,'I','JCPHAGEL',1024),trommler=(trommler,'I','JCPTROMM',1024),marsch=(marsch,'I','JCPMARSC',2048),
 funke=(funke,'N','JCPFUNKE',1024),isotop=(isotop,'N','JCPISOT',1024),halbwert=(halbwert,'N','JCPHALBW',1024),geiger=(geiger,'N','JCPGEIG',1024),supernova=(supernova,'N','JCPSUPER',2048))
GESCHOSS=dict(granate=(granate,'P','JCPGRAN',128),gewitterrakete=(gewitterrakete,'C','JCPRAKET',256),hagelrakete=(hagelrakete,'I','JCPHRAK',128),atomgranate=(atomgranate,'N','JCPATOM',256))
def fertig(n,schaden=0,G=None):
    f,fa,m,g=(ALLE.get(n) or GESCHOSS[n]); G=G or g
    with heer(fa):
        S,K=f(); a=[s for s in S if s.stil not in('team','KETTE')]; te=[s for s in S if s.stil=='team']; ke=[s for s in S if s.stil=='KETTE']; seed=sum(map(ord,n)); A_,D=atlas(a,G,seed,schaden,2 if G<512 else 3); B=atlas(te,G//4,seed+1,schaden)[0] if te else None
    return a,te,ke,A_,B,K,D
def netze(q,farbe=(.92,.80,.10)):
    """fuer die Vorschau: Karosserie, Spielerfarbe, Kette (Kettenbild achtfach gekachelt)"""
    a,te,ke,A_,B,K,D=q; O=[(*netz(a),np.clip(255*(A_/255.)**.92*1.17,0,255),(1,1,1))]
    if te: O.append((*netz(te),np.clip(B*1.12,0,255),farbe))
    if ke:
        V,N,T,F=netz(ke); J=[j for t in F for j in t]; V,N,T=V[J],N[J],T[J].copy(); F=[(j,j+1,j+2) for j in range(0,len(J),3)]
        for t in F: t=list(t); T[t,0]=(T[t,0]-math.floor(T[t,0].min()))/8; T[t,1]/=8
        O.append((V,N,T,F,np.tile(kettenbild(128),(8,8,1)),(1,1,1)))
    return O
