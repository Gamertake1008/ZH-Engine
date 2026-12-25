"""Vorschau: python inf_zeig.py <Bild.png> <Breite> <Hoehe> <Hoehe im Bild> <Spalten> Name[@Bewegung:Bild][=Winkel,Neigung[,Mitte z]] ...   (ATLAS=512 fuer schnelle Bilder)"""
import time; from inf_vier_b import *; from terrainhd import write_png
def reihe(B,s): B=B+[np.full_like(B[0],90)]*(-len(B)%s); return np.ascontiguousarray(np.concatenate([np.concatenate(B[i:i+s],1) for i in range(0,len(B),s)]).astype(np.uint8))
def bild_von(f,X,a,b,wi,ne,B,H,ho,mz=None,**k): W=welt(f.P,lokal(animation(a),b)) if a else f.M; m=(W[f.i['BECKEN']][:3,3]+W[f.i['BRUST']][:3,3])/2; return aufnahme_(pose_(f,X,a,b),B,H,wi,ne,ho,(m[0],m[1],7.3 if mz is None else mz),**k)
if __name__=='__main__':
    z,B,H,ho,sp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]); C={}; L=[]
    for q in sys.argv[6:]:
        t=time.time(); q,_,w_=q.partition('='); n,_,a=q.partition('@'); w_=[float(x) for x in (w_ or '35,16').split(',')]
        if n not in C: f=TRUPP[n](); C[n]=f,fertig_(f,int(os.environ.get('ATLAS',1024)),7); print(n,C[n][1]['dreiecke'],'Dreiecke, Dichte %.0f'%C[n][1]['dichte'],{o[0]:len(o[2][3]) for o in C[n][1]['netze']},'%.0f s'%(time.time()-t),flush=True)
        f,X=C[n]; an_,b=a.split(':') if a else POSE_B[n]; L.append(bild_von(f,X,None if an_=='-' else an_,int(b),w_[0],w_[1],B,H,ho,*(w_[2:] or [None])))
    write_png(z,reihe(L,sp))
