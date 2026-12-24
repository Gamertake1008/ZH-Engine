"""python bauten_zeige.py <Bild.png> <Spalten> [NM+C ...|NM] : Vorschau; NM@135 anderer Blick, NM! mit Aufruestung, NM+U Umrisse"""
import sys,time; from bauten import *; from terrainhd import write_png
def eins(q):
    n,f,w_,auf=q; t=time.time()
    try:
        with stil.fassung(f):
            B=bau(n,f) if n!='SW' else __import__('bauten_auflage').SW()
            S=B.S+[s for k,T in B.teile.items() for s in T['S']]
            if auf: import bauten_auflage; S+=bauten_auflage.auflage(n,f,B)
            A_,D=atlas(S,2048,5); N=netz(S); mn,mx=N[0].min(0),N[0].max(0)
            print(n,f,'Dreiecke',len(N[3]),'Punkte %d'%len(N[0]),'P/E %.1f'%D,'x %.0f..%.0f y %.0f..%.0f z..%.0f'%(mn[0],mx[0],mn[1],mx[1],mx[2]),'Mass',MASS.get(n),'%.0fs'%(time.time()-t),flush=True)
            return vorschau([(*N,np.clip(255*(A_/255.)**.92*1.17,0,255),(1,1,1))],B=800,H=620,winkel=w_,neig=36)
    except Exception: import traceback; traceback.print_exc(); return np.full((620,800,3),60,np.uint8)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    z,s,*L=sys.argv[1:]; s=int(s); Q=[]
    for l in L:
        auf='!' in l; l=l.replace('!',''); l,_,w_=l.partition('@'); n,_,f=l.partition('+'); Q+=[(n,g,float(w_ or -38),auf) for g in(f or 'CPIN')]
    with ProcessPoolExecutor(3) as x: I=list(x.map(eins,Q))
    I+=[np.full_like(I[0],90)]*(-len(I)%s); write_png(z,np.ascontiguousarray(np.concatenate([np.concatenate(I[i:i+s],1) for i in range(0,len(I),s)])))
