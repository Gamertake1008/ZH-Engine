"""Pruefbilder: python fz_pruef.py schwung <png>  (Abrissbirne in sechs Bildern)  |  waffen <png>  |  big <datei.big> (Inhalt pruefen)"""
import sys,struct
def bilder(z,L,s):
    from terrainhd import write_png
    write_png(z,np.ascontiguousarray(np.concatenate([np.concatenate(L[i:i+s],1) for i in range(0,len(L),s)])))
def zeig(N,B=560,H=420,**k): I=form.vorschau(N,B=B*2,H=H*2,grund=(178,152,108),**k).astype(float); return I.reshape(H,2,B,2,3).mean((1,3)).astype(np.uint8)
if sys.argv[1]!='big':
    from fz_alle import *
if sys.argv[1]=='schwung':
    X=fertig('birne',G=512); K=X['K']; Q=schwung(K); L=[]
    def mat(q): x,y,z,s=q; return c([[1-2*(y*y+z*z),2*(x*y-z*s),2*(x*z+y*s)],[2*(x*y+z*s),1-2*(x*x+z*z),2*(y*z-x*s)],[2*(x*z-y*s),2*(y*z+x*s),1-2*(x*x+y*y)]])
    print('Anfang gleich Ende:',all(np.allclose(v[0],v[-1]) for v in Q.values()))
    for i in range(41):
        P={k:(np.eye(3),c((0,0,0.))) for k in(None,)}; W={}
        for k,(e,o) in K.items(): R,t=W.get(e,(np.eye(3),c((0,0,0.)))); o=c(o,float); eo=c(K[e][1],float) if e else c((0,0,0.)); p=R@(o-eo)+t if e else o; W[k]=(R@mat(Q[k][i]) if k in Q else R,p)
        if i in(0,8,14,18,20,22,24,28,33): 
            N=[]
            for S,B,f in((X['a'],X['A'],(1,1,1)),(X['te'],X['B'],(.9,.2,.13))):
                for kn_ in dict.fromkeys(s.knochen for s in S): V,No,T,F=netz([s for s in S if s.knochen==kn_]); R,p=W[kn_]; N.append(((V-c(K[kn_][1]))@R.T+p,No@R.T,T,F,B,f))
            L.append(zeig(N,winkel=65,neig=22,mitte=(8,0,13),zoom=.8))
        if i%4==2 or i==22: print(i,'Kugel',W['KUGEL'][1].round(1))
    bilder(sys.argv[2],L,3)
elif sys.argv[1]=='waffen':
    B,T=waffen(1024); L=[]
    for n,f in WAFFEN.items():
        S=f(); [setattr(a,'T',t) for a,t in zip(S,T[n+'01'])]; N=[(*netz(S),B,(1,1,1))]; print(n,sum(len(s.dreiecke()) for s in S),N[0][0].min(0).round(1),N[0][0].max(0).round(1)); L+=[zeig(N,winkel=45,neig=30),zeig(N,winkel=220,neig=30)]
    bilder(sys.argv[2],L,2)
else:
    sys.path.insert(0,'..'); import w3dlib as w; import numpy as np
    d=open(sys.argv[2],'rb').read(); n=struct.unpack('>I',d[8:12])[0]; o=16; F={}
    for _ in range(n): a,l=struct.unpack('>II',d[o:o+8]); e=d.index(b'\0',o+8); F[d[o+8:e].decode().lower()]=d[a:a+l]; o=e+1
    print(len(d)/1e6,'MB',n,'Dateien'); fehlt=0; tex={k.rsplit('\\',1)[1].rsplit('.',1)[0] for k in F if 'textures' in k}; ben=set()
    for k,v in sorted(F.items()):
        if 'w3d\\' not in k: continue
        C=w.parse(v); hi=[x for x in C if x.type==w.HIERARCHY]; M=[x for x in C if x.type==w.MESH]
        if not hi: print(k,'Animation',[(w.cstr(x.children[0].data[4:20]),w.cstr(x.children[0].data[20:36]),struct.unpack_from('<II',x.children[0].data,36),len(x.children)-1) for x in C]); continue
        pv=w.pivots(hi[0].first(w.PIVOTS)); lage=[]
        for p in pv: lage.append(np.array(p['t'])+(lage[p['parent']] if p['parent']>=0 else 0))
        hl=[x for x in C if x.type==w.HLOD][0].first(w.HLOD_LOD_ARRAY).find(w.HLOD_SUB_OBJECT); bo={w.cstr(x.data[4:36]):struct.unpack_from('<I',x.data)[0] for x in hl}; mn,mx=np.full(3,9e9),np.full(3,-9e9); tr=0; na=[]
        for m in M:
            h=w.mesh_header(m.first(w.MESH_HEADER3)); t=m.first(w.TEXTURES)
            q=w.cstr(t.children[0].first(w.TEXTURE_NAME).data).lower().rsplit('.',1)[0]; ben.add(q)
            if q not in tex: print('FEHLT Textur',q,'in',k); fehlt+=1
            b=bo.get(f"{h['container']}.{h['mesh']}"); 
            if b is None: print('FEHLT im HLOD',h['mesh']); fehlt+=1; continue
            teil=h['mesh'][:-2] in('PLATTEN','RAMME','KANONE','RAKETEN','LASER','GATTLING','GIFT','LADUNG'); na.append(h['mesh'])
            if not teil: mn=np.minimum(mn,lage[b]+h['min']); mx=np.maximum(mx,lage[b]+h['max']); tr+=h['tris']
            V=np.frombuffer(m.first(w.VERTICES).data,'<f4'); assert np.isfinite(V).all() and h['verts']<65536
        print(k.rsplit('\\',1)[1],'Dreiecke',tr,'min',mn.round(1),'max',mx.round(1))
        if '_d.' not in k and '_w.' not in k: print('   Knochen',' '.join(f"{p['name']}({l[0]:.1f},{l[1]:.1f},{l[2]:.1f})" for p,l in zip(pv[1:],lage[1:]))); print('   Netze',' '.join(na))
    print('fehlend',fehlt,'unbenutzte Texturen',tex-ben)
