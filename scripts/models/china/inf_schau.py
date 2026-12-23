"""python inf_schau.py <Bild.png> <Spalten> [Name+Fassung[@Bewegung:Bild][^Winkel] ...]: Vorschau der Infanterie (ohne Namen: alle neuen)"""
import sys,time,inf_trupp as t_; from inf_trupp import *; from terrainhd import write_png
SCHWARZ=os.environ.get('SCHWARZ')
def eins(q,B=340,H=420,G=1024):
    q,_,wi=q.partition('^'); n,_,a=q.partition('@')
    with fassung(n[-1]): f=ALLE[n](); X=fertig(f,G,sum(map(ord,n)))
    an_,b=a.split(':') if a else POSE[f.skl]; O=pose(f,X,an_ if an_!='-' else None,int(b)); al=np.concatenate([o[0] for o in O]); m=c((al[:,0].mean(),al[:,1].mean(),7.6)); w_,z=math.radians(float(wi or 35)),math.radians(16); fw=-c((math.cos(w_)*math.cos(z),math.sin(w_)*math.cos(z),math.sin(z))); r=np.cross(fw,(0,0,1.)); r/=np.linalg.norm(r); u=np.cross(r,fw); p=np.abs(np.c_[(al-m)@r,(al-m)@u]).max(0); M=.92*min(B/2/p[0],H/2/p[1])
    if SCHWARZ: O=[(*o[:4],o[4]*0,o[5]) for o in O]
    return vorschau(O,B=B,H=H,winkel=float(wi or 35),neig=16,mitte=m,zoom=(H/17.)/M*(.7 if n.startswith('fahn') else 1)),(n,len(X[0][3])+len(X[1][3]),len(X[0][0]),round(X[4]))
def bogen(ziel,s,N,**k):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as ex: L=list(ex.map(eins,N))
    print(*[l[1] for l in L]); B=[l[0] for l in L]; B+=[np.full_like(B[0],90)]*(-len(B)%s); write_png(ziel,np.ascontiguousarray(np.concatenate([np.concatenate(B[i:i+s],1) for i in range(0,len(B),s)])))
if __name__=='__main__': t=time.time(); bogen(sys.argv[1],int(sys.argv[2]),sys.argv[3:] or list(NEU)); print('%.0f s'%(time.time()-t))
