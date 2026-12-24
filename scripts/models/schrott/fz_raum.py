"""Prueft, ob Anbauteile und drehende Tuerme in das Fahrzeug schneiden: Punktwolken im Raster 0,5"""
from fz_alle import *
Z=.5; vox=lambda W:set(map(tuple,np.floor(W/Z).astype(int)))
def dreh_(W,o,g): q=math.radians(g); R=c([[math.cos(q),-math.sin(q),0],[math.sin(q),math.cos(q),0],[0,0,1]]); return (W-o)@R.T+o
for n,(f,*_) in ALLE.items():
    S,K,T=f(); W=lambda s:wolke(s,14)
    if T and 'ANBAU' in K:
        o=c(K['ANBAU'][1]); B=W(S); B=B[~((np.hypot(B[:,0]-o[0],B[:,1]-o[1])<2.6)&(np.abs(B[:,2]-o[2])<.8))]; V=vox(B)
        for m,s in T.items():
            p=W(s)
            if m[:-2] in WAFFEN:
                p=p[p[:,2]>o[2]+.7]; r=[(g,len(vox(dreh_(p,o,g))&V)) for g in range(0,360,20)]; print(n,m,'geradeaus',r[0][1],'rundum',[x for x in r if x[1]>0])
            else: v=vox(p); print(n,m,'gemeinsame Zellen',len(v&V),'von',len(v))
    if 'TURRET' in K:
        M=kinder(K,'TURRET'); o=c(K['TURRET'][1]); a=W([s for s in S if s.knochen in M]); a=a[a[:,2]>o[2]+.9]; V=vox(W([s for s in S if s.knochen not in M])); print(n,'Turm rundum',[(g,k) for g in range(0,360,20) for k in [len(vox(dreh_(a,o,g))&V)] if k])
