"""python bau_zeige.py <Bild.png> <Spalten> NAME[@Blick][:Neigung][*Zoom][!D|!E|!S] ...   Vorschau; TEILE zeigt den Baukasten"""
import sys,time,re; from bau_schrott import *; from terrainhd import write_png
def bild(q):
    n,wi,ne,zo,zu,mi=q; t=time.time(); import bau_modelle,bau_aus
    B=bau_modelle.baue(n); bau_aus.zerstoeren(B,bau_aus.SEED(n)) if zu in('D','E') else 0; B.S=bau_aus.stellung(B,*{'L':('WURF',0),'M':('WURF',9),'O':('AUF',-1),'P':('A',24)}[zu]) if zu in('L','M','O','P') and zu else B.S; T=B.S; at=Atlas(T,bau_modelle.GROSS(n)); X=at.male(7,.9 if zu in('D','E') else 0,zu=='S',Hoehe([s for s in T if s.knochen=='CHASSIS'] or T)); Q=[s for s in T if 'H' in getattr(s,'nur','HDE')] if zu not in('D','E') else [s for s in T if zu in getattr(s,'nur','HDE')]
    if n=='JSBPRESS': Q=[s for s in Q if s.knochen[:6]!='HAUFEN' or s.knochen=='HAUFEN03']
    V,N,U,F=netz(Q)
    if zu=='E': V=bau_aus.sacken(V,B,bau_aus.SEED(n))
    print(n,'Dreiecke',len(F),'Punkte',len(V),'Pkt/E %.1f'%at.D,'x %.0f..%.0f y %.0f..%.0f z..%.0f'%(V[:,0].min(),V[:,0].max(),V[:,1].min(),V[:,1].max(),V[:,2].max()),'Teile',len(T),'%.0fs'%(time.time()-t),flush=True)
    return vorschau([(V,N,U,F,X,(1,1,1))],B=1000,H=760,winkel=wi,neig=ne,zoom=zo,grund=(150,128,92),mitte=mi)
if __name__=='__main__':
    z,s,*L=sys.argv[1:]; s=int(s); I=[]
    for l in L:
        m=re.fullmatch(r'(\w+)(?:@(-?\d+))?(?::(\d+))?(?:\*([\d.]+))?(?:!(\w))?(?:/([-\d.,]+))?',l); I.append(bild((m[1],float(m[2] or 35),float(m[3] or 38),float(m[4] or 1),m[5] or '',tuple(map(float,m[6].split(','))) if m[6] else None)))
    I+=[np.full_like(I[0],90)]*(-len(I)%s); write_png(z,np.ascontiguousarray(np.concatenate([np.concatenate(I[i:i+s],1) for i in range(0,len(I),s)])))
