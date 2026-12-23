"""python inf_bild.py <Bild.png> <Spalten> Name[@Bewegung:Bild][=Winkel[,Neigung]] ...: Vorschau der Schrottbaron-Infanterie"""
import sys,time; from inf_leute import *; from terrainhd import write_png
def eins(L,B=int(os.environ.get('B',360)),H=int(os.environ.get('H',440)),G=1024,hoehe=float(os.environ.get('Z',17.5))):
    """L: Aufnahmen derselben Figur"""
    n=L[0].partition('=')[0].partition('@')[0]; f=ALLE[n](); X=fertig(f,G,sum(map(ord,n))); O_=[]
    print(n,'Dreiecke',len(X[0][3])+len(X[1][3]),{n:len(z[3]) for n,z in f.zusatz.items()},'Punkte',len(X[0][0])+len(X[1][0]),'Dichte %.0f'%X[4])
    for q in L:
        q,_,wi=q.partition('='); wi,_,ne=wi.partition(','); _,_,a=q.partition('@'); an_,b=a.split(':') if a else POSE[n]; O=pose(f,X,an_ if an_!='-' else None,int(b)); O=[(np.where(o[0][:,2:3]<-50,o[0][:,:3]*0+(0,0,1),o[0]),*o[1:]) for o in O]
        for i,o in enumerate(O): O[i]=(*o[:3],[t for t in o[3] if (np.abs(o[0][list(t)]-(0,0,1)).sum(1)>0).all()],*o[4:])
        O_.append(aufnahme(O,B,H,float(wi or 35),float(ne or 16),hoehe))
    return O_,X
def aufnahme(O,B,H,wi,ne,hoehe,mitte=None,grund=(104,104,92)):
    al=np.concatenate([o[0] for o in O]); m=c((al[:,0].mean(),al[:,1].mean(),7.4)) if mitte is None else c(mitte); w_,z=rad_(wi),rad_(ne); fw=-c((math.cos(w_)*math.cos(z),math.sin(w_)*math.cos(z),math.sin(z))); r=np.cross(fw,(0,0,1.)); r/=np.linalg.norm(r); u=np.cross(r,fw); p=np.abs(np.c_[(al-m)@r,(al-m)@u]).max(0); M=.92*min(B/2/p[0],H/2/p[1]); return vorschau(O,B=B,H=H,winkel=wi,neig=ne,mitte=m,zoom=(H/hoehe)/M,grund=grund)
def zusammen(B,s): B=B+[np.full_like(B[0],90)]*(-len(B)%s); return np.ascontiguousarray(np.concatenate([np.concatenate(B[i:i+s],1) for i in range(0,len(B),s)]).astype(np.uint8))
if __name__=='__main__':
    t=time.time(); D={}
    for q in sys.argv[3:]: D.setdefault(q.partition('=')[0].partition('@')[0],[]).append(q)
    write_png(sys.argv[1],zusammen([b for L in D.values() for b in eins(L)[0]],int(sys.argv[2]))); print('%.0f s'%(time.time()-t))
