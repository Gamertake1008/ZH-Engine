"""python panzer_werk_schau.py <Bild.png> <Spalten> C[@winkel][!Schaden][*Schnee] ..."""
import sys; from panzer_werk import *; from terrainhd import write_png
def eins(q):
    q,B,H=q; fa=q[0]; w=float(q.split('@')[1]) if '@' in q else 38; s='*' in q; a,te,A_,B_,K,L,aus,D=fertig_werk(fa,2048,.8*('!' in q),s); N=[(*netz(a),np.clip(255*(A_/255.)**.92*1.17,0,255),(1,1,1)),(*netz(te),B_,(.92,.80,.10))]; V=N[0][0]; print(q,'Dreiecke',sum(len(n[3]) for n in N),'Punkte',len(V),'P/E %.1f'%D,V.min(0).round(),V.max(0).round(),flush=True)
    return vorschau(N,B=B,H=H,winkel=w,neig=34)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    z,s,*N=sys.argv[1:]; s=int(s)
    with ProcessPoolExecutor(3) as x: L=list(x.map(eins,[(n.replace('~',''),1000,760) for n in(N or 'CPIN')]))
    L+=[np.full_like(L[0],90)]*(-len(L)%s); write_png(z,np.ascontiguousarray(np.concatenate([np.concatenate(L[i:i+s],1) for i in range(0,len(L),s)])))
