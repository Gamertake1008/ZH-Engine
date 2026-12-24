"""prueft die fertigen .big: Texturen, Knochen, Netzgroessen, Bewegungen; schreibt eine Uebersicht"""
import sys,glob,struct,numpy as np
from bau_aus import w,ZIEL,BAUTEN,TEILE
D={}
for p in sorted(glob.glob(ZIEL+'/SchrottBauten*.big')):
    d=open(p,'rb').read(); n,_=struct.unpack('>II',d[8:16]); o=16; print(p,len(d)/1e6,'MB',n)
    for _ in range(n): a,s=struct.unpack('>II',d[o:o+8]); e=d.index(b'\0',o+8); k=d[o+8:e].decode().replace('\\','/'); assert k not in D,k; D[k]=d[a:a+s]; o=e+1
tex={k.split('/')[-1].rsplit('.',1)[0].upper() for k in D if 'Textures' in k}; benutzt=set(); PV={}; f=0
for k,d in D.items():
    if k[-4:].upper()!='.W3D': continue
    n=k.split('/')[-1][:-4]; tri=0; netze=[]; mn,mx=np.full(3,9e9),np.full(3,-9e9)
    for c in w.parse(d):
        if c.type==w.MESH:
            h=w.mesh_header(c.first(w.MESH_HEADER3)); tri+=h['tris']; netze.append(h['mesh']); 
            if h['tris']>21000 or h['verts']>65535: print('ZU GROSS',n,h['mesh']); f+=1
            V=np.frombuffer(c.first(w.VERTICES).data,np.float32); T=np.frombuffer(c.first(w.TRIANGLES).data,np.uint32).reshape(-1,8)[:,:3]
            if not np.isfinite(V).all() or T.max()>=h['verts']: print('KAPUTT',n,h['mesh']); f+=1
            for t in c.first(w.TEXTURES).children:
                q=w.cstr(t.first(w.TEXTURE_NAME).data).rsplit('.',1)[0].upper(); benutzt.add(q)
                if q not in tex and q!='EXTNKMZL01': print('TEXTUR FEHLT',n,q); f+=1
        if c.type==w.HIERARCHY: PV[n]=w.pivots(c.first(w.PIVOTS))
        if c.type==w.ANIMATION: hd=c.first(w.ANIMATION_HEADER).data; print('  Bewegung',n,struct.unpack_from('<II',hd,36),'Kanaele',len(c.children)-1)
    if len(set(netze))!=len(netze): print('DOPPELTER NETZNAME',n); f+=1
    if n in BAUTEN+TEILE: print(n,'Dreiecke',tri,netze)
for n,p in PV.items():
    b=n.split('_')[0]; z=n[len(b)+1:]
    if z=='N' or n==b: continue
    if [q['name'] for q in p]!=[q['name'] for q in PV[b]]: print('KNOCHEN ANDERS',n); f+=1
for n in BAUTEN:
    K=PV[n]; abs_={}
    for i,q in enumerate(K): abs_[i]=np.array(q['t'])+(abs_[q['parent']] if q['parent']>=0 else 0)
    print(n,' '.join(f"{q['name']}({','.join('%.1f'%x for x in abs_[i])})" for i,q in enumerate(K) if i>1 and not q['name'].startswith('HAUFEN0') or q['name']=='HAUFEN01'))
print('unbenutzt',tex-benutzt,'Fehler',f)
