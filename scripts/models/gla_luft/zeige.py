import sys,importlib,time; from form import *; from terrainhd import write_png
def fertig(name,G=1024,schaden=0):
    if '+' in name: import variante; return variante.fertig(name,G,schaden)
    S,K=importlib.import_module(name).bau(); a=[s for s in S if s.stil!='team']; b=[s for s in S if s.stil=='team']; seed=sum(map(ord,name)); A,D=atlas(a,G,seed,schaden); B,_=atlas(b,G//2,seed+1,schaden); return a,b,A,B,D,K
if __name__=='__main__':
    n=sys.argv[1]; t=time.time(); a,b,A,B,D,K=fertig(n,schaden=float(sys.argv[2]) if len(sys.argv)>2 else 0); N=[(*netz(a),A,(1,1,1)),(*netz(b),B,(.95,.85,.05))]; print(n,'Dreiecke',sum(len(x[3]) for x in N),'Ecken',sum(len(x[0]) for x in N),'Punkte je Einheit %.0f'%D,'%.0f s'%(time.time()-t))
    v=[vorschau(N,winkel=w_,neig=g) for w_,g in((35,35),(215,40),(90,12),(-60,-30))]; write_png(n+'.png',np.ascontiguousarray(np.concatenate([np.concatenate(v[:2],1),np.concatenate(v[2:],1)]))); write_png(n+'_tex.png',np.ascontiguousarray(A)); print('%.0f s'%(time.time()-t))
