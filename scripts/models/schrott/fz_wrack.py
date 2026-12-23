"""Ausgebrannte Wracks: Reifen und Glas weg, Aufbauten verdreht und abgesackt, Blech verbogen; ein einziges starres Netz"""
from fz_teile import *
import fz_alle
WEG=('gummi','leuchte')
def _teil(S,K,n): M=fz_alle.kinder(K,n); return [s for s in S if s.knochen in M]
def wrack(n,S,K):
    S=[s for s in S if s.stil not in WEG and not s.k.get('tuch')]; R=max([K[k][1][2] for k in K if k[:4]=='TIRE'] or [0]); r=np.random.default_rng(len(n)*7+3)
    if n=='absch': kippe(_teil(S,K,'KRANARM'),K['KRANARM'][1],21); wende(_teil(S,K,'KRAN'),K['KRAN'][1],-9)
    if n=='buggy': kippe(_teil(S,K,'TURRET'),K['TURRET'][1],-9); wende(_teil(S,K,'TURRET'),K['TURRET'][1],55); schieb(_teil(S,K,'TURRET'),(0,.4,-.7))
    if n=='flick': kippe(_teil(S,K,'TURRETEL'),K['TURRETEL'][1],-5); T=_teil(S,K,'TURRET'); wende(T,K['TURRET'][1],34); rolle(T,K['TURRET'][1],-7); schieb(T,(-.6,-1.0,.1))
    if n=='flak': kippe(_teil(S,K,'TURRETEL'),K['TURRETEL'][1],17); S=[s for s in S if s.knochen!='BARREL02']; T=_teil(S,K,'TURRET'); wende(T,K['TURRET'][1],-48); rolle(T,K['TURRET'][1],5); schieb(T,(0,-.4,-.2))
    if n=='orgel': kippe(_teil(S,K,'TURRETEL'),K['TURRETEL'][1],-7); T=_teil(S,K,'TURRET'); wende(T,K['TURRET'][1],27); rolle(T,K['TURRET'][1],8); schieb(T,(0,0,-.5))
    if n=='birne':
        S=[s for s in S if s.knochen not in('KETTE01','SEIL01','SEIL02')]; M=[s for s in S if s.knochen=='MAST']; kippe(M,K['MAST'][1],-41); D=_teil(S,K,'DREHEN'); D=[s for s in D if s.knochen!='KUGEL']; wende(D,K['DREHEN'][1],-21); G=[s for s in S if s.knochen=='KUGEL']; schieb(G,c((21.5,-9.6,2.4+R*.32))-c(K['KUGEL'][1]))
    if n=='magn':
        S=[s for s in S if s.k.get('bild')!='glied' or s.knochen!='MAGNET']; M=[s for s in S if s.knochen=='MAGNET' and s.P[...,2].mean()<K['MAGNET'][1][2]-4.4]; S=[s for s in S if s.knochen!='MAGNET']+M; kippe(_teil([s for s in S if s.knochen!='MAGNET'],K,'TURRETEL'),K['TURRETEL'][1],-25); D=_teil([s for s in S if s.knochen!='MAGNET'],K,'TURRET'); wende(D,K['TURRET'][1],13); rolle(D,K['TURRET'][1],-3)
        u=c(K['MAGNETU'][1]); rolle(M,u,9); schieb(M,c((34.0,9.0,1.0))-u)
    for s in S:
        if s.stil=='KETTE': s.stil='kettenseite'; s.dichte=.8; del s.T
        elif s.stil in('glas','kanzel'): s.stil='russ'
        elif s.stil=='team': s.stil='rost'
        s.k={k:v for k,v in s.k.items() if k!='bild' or v in('stachel','schraube','glied')}; s.knochen='CHASSIS'
    # Beulen und Durchsacken, stetig im Raum, damit Nachbarbleche zusammenbleiben
    zt=max(s.P[...,2].max() for s in S); ab=R*.34
    for s in S:
        p=s.P; d=np.stack([r3(p,7.,k,2) for k in(1,3,5)],-1)-.5; h=np.clip(p[...,2:3]/12,0,1); s.P=p+d*c((1.0,1.0,.7))*(.35+1.1*h)-np.concatenate([p[...,:2]*0,np.clip(p[...,2:3]-5,0,None)*.10*(1+2.2*d[...,:1])],-1); s.P[...,2]-=ab-.02*s.P[...,1]*(1 if n!='magn' else .3); s.P[...,2]=np.maximum(s.P[...,2],.02)
    return S
