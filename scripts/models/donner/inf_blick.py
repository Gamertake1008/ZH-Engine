"""python inf_blick.py <Bild.png> <Breite> <Hoehe> <Hoehe im Bild> Name[@Bewegung:Bild][+Winkel,Neigung[,Mitte z]] ...  : Vorschau (Atlas 1024)"""
import time; from inf_vier import *; from terrainhd import write_png
def bild_(O,B,H,wi,ne,m,hoch_,grund=(104,104,62)):
    """fester Massstab: hoch_ Spieleinheiten auf die Bildhoehe"""
    al=np.concatenate([o[0] for o in O]); a,b=math.radians(wi),math.radians(ne); fw=-c((math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b))); r=np.cross(fw,(0,0,1.)); r/=np.linalg.norm(r); u=np.cross(r,fw); p=np.abs(np.c_[(al-m)@r,(al-m)@u]).max(0); M=.92*min(B/2/p[0],H/2/p[1]); return vorschau(O,B=B,H=H,winkel=wi,neig=ne,mitte=m,zoom=(H/hoch_)/M,grund=grund)
if __name__=='__main__':
    z,B,H,hoch_=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]); C={}; L=[]
    for q in sys.argv[5:]:
        t=time.time(); q,_,w_=q.partition('+'); n,_,a=q.partition('@'); w_=[float(x) for x in (w_ or '35,16').split(',')]
        if n not in C:
            with stil.fassung('D'): f=ALLED[n](); C[n]=f,fertigd(f,int(os.environ.get('ATLAS',1024)),7)
        f,X=C[n]; an_,b=a.split(':') if a else POSED[n]; O=pose(f,X,an_ if an_!='-' else None,int(b)); al=np.concatenate([o[0] for o in O]); L.append(bild_(O,B,H,w_[0],w_[1],c((al[:,0].mean(),al[:,1].mean(),w_[2] if len(w_)>2 else 7.6)),hoch_)); print(q,len(X[0][3])+len(X[1][3]),'Dreiecke',len(X[0][0]),'Punkte, Dichte %.0f'%X[4],'%.1f s'%(time.time()-t))
    write_png(z,np.ascontiguousarray(np.concatenate(L,1)))
