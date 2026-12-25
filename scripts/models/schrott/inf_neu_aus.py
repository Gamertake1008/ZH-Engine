"""Werfer und Sprengmeister packen, Symbole Werfer, Sprengmeister, Falle: python inf_neu_aus.py <Datei.big> <Symbolordner> [alles|big|sym]
Pfade wie inf_packen.py: Art/W3D/JSI*.W3D auf dem Originalskelett, Art/Textures/JSI*.dds und JSI*g.tga, Geschosse JSG*."""
import os; from inf_neu import *; import inf_symbol as Y, inf_packen as K_
from inf_bild import aufnahme; from terrainhd import write_png
def geschosse():
    P={}
    for i,(N,S) in enumerate(geschoss_teile().items()):
        malen.AKT=None
        for q in S: q.stil='blech' if q.stil=='team' else q.stil; q.K=[0]*q.P.shape[0]; q.frei=False
        A,_=atlas(S,256,i+11); V,No,U,F,_=netzk(S); p=[('ROOTTRANSFORM',-1,(0,0,0),(0,0,0,1)),('KOERPER',0,(0,0,0),(0,0,0,1))]; w=K_.w
        P[f'Art/W3D/{N}.W3D']=w.write([w.hierarchy(N,p),w.mesh(N,'KOERPER',V.tolist(),No.tolist(),(U*(1,-1)+(0,1)).tolist(),F,w.vertex_material('stoff'),texture=N+'.tga'),w.hlod(N,N,[(1,f'{N}.KOERPER')])]); P[f'Art/Textures/{N}.dds']=K_.dds(ton(A)); print(N,len(F),'Dreiecke',V.min(0).round(1),V.max(0).round(1),flush=True)
    return P
def figur_(n): f=NEU[n](); return f,fertig(f,1024,sum(map(ord,n[:8])))
# Name: Figur, Bewegung, Bild, Winkel, Neigung, Hoehe, Mitte ab Kopf, Himmel
BILD=dict(Werfer=('JSIWERF','UISMSD_STA',0,38,4,12.6,(.9,.4,-.7),4),Sprengmeister=('JSIBOMB','UIMOB02_ATCB_AF',2,34,8,12.8,(1.7,.3,-1.0),5))
def symbol(n,fX=None):
    if n in BILD:
        m,a,b,wi,ne,ho,dm,seed=BILD[n]; f,X=fX or figur_(m); O=pose(f,X,a,b,farbe=Y.GOLD_); k=welt(f.P,lokal(animation(a),b))[f.i['KOPF']][:3,3]; O=[(np.where(o[0][:,2:3]<-50,0*o[0]+k-(30,0,9),o[0]),*o[1:]) for o in O]; mi=k+c(dm); V=Y.bild_(O,wi,ne,ho,mi,seed)
        if n=='Sprengmeister':                                  # brennende Lunte
            j=f.i['WAFFE']; p=(welt(f.P,lokal(animation(a),b))[j]@c((-.36,.02,1.25+2.3*.84,1)))[:3]; x,y=Y.punkt(p,wi,ne,ho,mi); V=Y.funken(V,x,y,46,40,3,farbe=(255,200,96),kern=11)
        return Y.rahmen(V)
    # Falle: Wrack, Ladung mit Klebeband und Wecker im offenen Motorraum, rotes Licht
    S=Y.wagenwrack(); o=c((3.4,.2,4.55)); L=bewege(buendel(3.0,.36,False),neig=90,dreh_=68); L+=bewege([dreh((0,0,.2),(0,0,1),[(0,.62),(.05,.74),(.45,.74),(.5,.62)],'stahl',14,farbe=(176,166,150)),scheibe((0,0,.71),(0,0,1),.62,'tacho',14,dichte=2)],(-.2,-.1,.95),neig=28)
    L+=[dreh((.5,1.0,.55),(0,0,1),[(0,.30),(.5,.30),(.55,.22)],'blech',9,farbe=(70,80,60)),kugel((.5,1.0,1.10),(.26,.26,.34),'glut',10,5,farbe=(255,60,36)),seil([(.5,.75,.8),(.2,.2,1.5),(-.4,-.6,1.5),(-.3,-.4,1.0)],.07,'seilstrick',6,schlauch=1,farbe=(40,90,170)),seil([(.6,1.25,.8),(1.6,1.6,.6),(2.2,.9,-.4),(2.3,-.6,-.6)],.08,'seilstrick',6,schlauch=1,farbe=KABEL)]; S+=bewege(L,o)
    W=Y.koerper(S,1024,7); wi,ne,ho=38,20,8.8; mi=c((2.5,.2,3.9)); V=Y.bild_(W,wi,ne,ho,mi,8,ton=1); x,y=Y.punkt(o+(.5,1.0,1.2),wi,ne,ho,mi); h,b=V.shape[:2]; yy,xx=np.mgrid[:h,:b]; d=np.hypot(xx-x,yy-y)
    for r,s,f in((60,.55,(255,44,20)),(20,.9,(255,70,40)),(7,1.3,(255,220,200))): V=V+c(f)*(np.exp(-(d/r)**2)*s)[...,None]
    q=np.exp(-((yy-y)/2.4)**2)*np.exp(-np.abs(xx-x)/46); return Y.rahmen(V+c((255,90,60))*q[...,None])
if __name__=='__main__':
    ziel,ordner=sys.argv[1:3]; was=sys.argv[3] if len(sys.argv)>3 else 'alles'; P={}; G={}
    for n in NEU:
        f,X=G[n]=figur_(n)
        if was!='sym': P.update(K_.modell(n,f,X))
        print(n,f.skl,'Dreiecke',len(X[0][3]),'+',len(X[1][3]),{q:len(z[3]) for q,z in f.zusatz.items()},flush=True)
    if was!='sym': P.update(geschosse()); K_.big(P,ziel)
    if was!='big':
        for n in('Werfer','Sprengmeister','Falle'): write_png(os.path.join(ordner,f'sym_{n}.png'),np.ascontiguousarray(symbol(n,G[BILD[n][0]] if n in BILD else None).astype(np.uint8)))
