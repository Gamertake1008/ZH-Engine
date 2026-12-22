import sys,time; from form import *; import platz; from terrainhd import write_png
def fertig(art,G=2048,schaden=0,schnee=0):
    import form; form.SCHNEE=schnee
    S,K=platz.bau(art); a=[s for s in S if s.stil!='team']; b=[s for s in S if s.stil=='team']; A,D=atlas(a,G,77,schaden,rand=2); B,_=atlas(b,512,78,schaden); form.SCHNEE=0.; return a,b,A,B,D,K
if __name__=='__main__':
    n=sys.argv[1]; t=time.time(); a,b,A,B,D,K=fertig(n,schnee=float(sys.argv[2]) if len(sys.argv)>2 else 0); N=[(*netz(a),A,(1,1,1)),(*netz(b),B,(.95,.85,.05))]; print(n,'Dreiecke',sum(len(x[3]) for x in N),'Punkte je Einheit %.1f'%D,'%.0f s'%(time.time()-t))
    v=[vorschau(N,B=1500,H=900,winkel=35,neig=42),vorschau(N,B=1500,H=900,winkel=15,neig=26,zoom=2.2,mitte=(-60,0,12))]; write_png('platz_'+n+'.png',np.ascontiguousarray(np.concatenate(v))); print('%.0f s'%(time.time()-t))
