"""Schreibt die BRICS-Gebaeude ins Spielformat:  python bau_aus.py bau NAME ... | symbole | pack | pruefe; zweites Paket (BricsBauten2): bau NAME ... | tor JBBWERKT | tor JBBFLAKR | symbole2 | pack2 | pruefe2
Namen: <Name>[_D|_E|_S|_DS|_ES] beschaedigt, fast zerstoert, Schnee; <Name>_N Lichter bei Nacht; <Name>_A Bewegung (Dauerschleife).
Texturen: <Name>[_..].dds Koerper, <Name>B[_..].dds Boden, <Name>g.tga Spielerfarbe. Alle Zustaende haben dieselbe Knochenliste, darum passt die Bewegung ueberall."""
import pickle,time,glob
from bau_zeige import *
ARB='D:/ZH-Messung/general/arb_brics_bau'; ZIEL='D:/ZH-Messung/general/big'; BILD='D:/ZH-Messung/general/bilder'; PAKET='BricsBauten'; PAKET2='BricsBauten2'
ZUST=('','D','E','S','DS','ES'); TEIL=20000       # mehr als 65535 Eckverweise je Netz brechen das Spiel ab
STAERKE={'':0.,'D':.8,'E':1.4}
class Modell:
    def __init__(m,N,knochen):
        assert len(N)<16,N; m.N=N; m.rot={}; m.kn={'ROOTTRANSFORM':(np.zeros(3),None),'CHASSIS':(np.zeros(3),'ROOTTRANSFORM')}; m.M=[]; m.H=[]
        for k,(p,e) in knochen.items(): assert len(k)<16; m.kn[k]=(A_(p,float),e or 'CHASSIS')
        m.ix={k:i for i,k in enumerate(m.kn)}
    def netz(m,name,kn,D,mat_,tex,farben=None,**k):
        V,N,U,F=D
        if len(F)>TEIL:
            for j in range(0,len(F),TEIL): i,f=np.unique(F[j:j+TEIL],return_inverse=True); m.netz(name+(str(j//TEIL+1) if j else ''),kn,(V[i],N[i],U[i],f.reshape(-1,3)),mat_,tex,**k)
            return
        V=V-m.kn[kn][0]; U=U*(1,-1)+(0,1); assert len(V)<65536 and np.isfinite(V).all() and np.isfinite(N).all() and np.isfinite(U).all(),(m.N,name)
        m.M.append(w.mesh(m.N,name,V.tolist(),N.tolist(),U.tolist(),[tuple(f) for f in F.tolist()],w.vertex_material(mat_),texture=tex,colors=farben,**k)); m.H.append((m.ix[kn],f'{m.N}.{name}'))
    def pivots(m): return [(k,-1 if e is None else m.ix[e],tuple(float(q) for q in(p-m.kn[e][0] if e else p)),(0,0,math.sin(math.radians(m.rot[k])/2),math.cos(math.radians(m.rot[k])/2)) if k in m.rot else (0,0,0,1)) for k,(p,e) in m.kn.items()]
    def datei(m): return {f'Art/W3D/{m.N}.W3D':w.write([w.hierarchy(m.N,m.pivots())]+m.M+[w.hlod(m.N,m.N,m.H)])}
def mfeuer(m,kn,L,R):
    """verstecktes Muendungsfeuer am Knochen kn (Netzmarke 0x3000 = versteckt, beidseitig): zwei gekreuzte Flaechen nach +x, die WeaponMuzzleFlash kurz einblendet"""
    P=A_([(0,-R,0),(L,-R,0),(L,R,0),(0,R,0),(0,0,-R),(L,0,-R),(L,0,R),(0,0,R)],float)+m.kn[kn][0]; U=A_([(0,1),(0,0),(1,0),(1,1)]*2,float); m.netz(kn,kn,(P,np.tile((0,0,1.),(8,1)),U*(1,-1)+(0,1.),A_([(0,1,2),(0,2,3),(4,5,6),(4,6,7)])),'feuer','EXTnkMzl01.tga',attrs=0x3000,shader=w.SHADER_ADDITIVE)
def bauen(n):
    t0=time.time(); B=baue(n); At=blaetter(B,n); P={}; sd=seed(n); tx=lambda X:np.clip(halb(X) if n not in GROSS else X,0,255).astype(np.uint8)
    if n=='JBBTURM':
        for k in [k for k in B.knochen if k.startswith('MUZZLE')]: B.knochen[k.replace('MUZZLE','MUZZLEFX')]=(B.knochen[k][0],k)
    for z in ZUST:
        e='_'+z if z else ''; st=STAERKE[z.rstrip('S')]; X=At[0].blatt(st,'S' in z,sd); P[f'Art/Textures/{n}{e}.dds']=dds(X if z in('','D','S') else tx(X))
        if 'E' not in z: X=At[1].blatt(st,'S' in z,sd+1,getattr(B,'raeum',None)); P[f'Art/Textures/{n}B{e}.dds']=dds(X if not z else tx(X))
        print(n,z or 'heil','%.0fs'%(time.time()-t0),flush=True)
    P[f'Art/Textures/{n}g.tga']=tga(farbbild(At[2].blatt()))
    if hasattr(B,'wall'):         # Schneewaelle an geraeumten Flaechen: eigenes kleines Bild, oben und unten (v=0 und 1) angeschmutzt
        q=np.random.default_rng(5); h=rau(q,256,256,22,30,4)[...,None]; f=rau(q,256,256,4,5,2)[...,None]; v=np.abs(np.linspace(-1,1,256))[:,None,None]; X=A_((214,220,230))*(.80+.22*h+.10*f); X=misch(X,A_((132,126,116))*(.8+.4*f),stufe(h*.6+v*.62,.72,1.0)*.75); P[f'Art/Textures/{n}W.dds']=dds(np.clip(X,0,255).astype(np.uint8))
    for z in ZUST:
        e='_'+z if z else ''; zu='E' if 'E' in z else 'D' if 'D' in z else 'H'; m=Modell(n+e,B.knochen); m.rot=getattr(B,'rot',{}); h=0; S=B.zustand(zu)
        for kn in dict.fromkeys(s.knochen for s in S):
            a,b,t=teilen([s for s in S if s.knochen==kn])
            if a: m.netz('BAU' if kn=='CHASSIS' else kn,kn,netz(a),'blech',n+e+'.tga',attrs=w.MESH_FLAG_CAST_SHADOW)
            if b: m.netz('BODEN',kn,netz(b),'boden',n+'B'+e.replace('E','D')+'.tga')
            if t: h+=1; m.netz(f'HOUSECOLOR{h:02d}',kn,netz(t),'farbe',n+'g.tga')
        for kn in B.knochen:
            if kn.startswith('MUZZLEFX'): mfeuer(m,kn,9.,2.6)
        if 'S' in z and hasattr(B,'wall'): m.netz('SCHNEEWALL','CHASSIS',B.wall,'boden',n+'W.dds')
        P.update(m.datei())
        if not z: heil=m
    C=dict(Q=w.ANIM_CHANNEL_Q,X=w.ANIM_CHANNEL_X,Y=w.ANIM_CHANNEL_Y,Z=w.ANIM_CHANNEL_Z)
    for k,(bilder,KA) in B.anim.items(): N=f'{n}_{k}'; ma=Modell(N,{**B.knochen,**{k_:(p_,None) for k_,p_ in getattr(B,'altpunkt',{}).items()}}); ma.rot=getattr(B,'rot',{}); P[f'Art/W3D/{N}.W3D']=w.write([w.hierarchy(N,ma.pivots()),w.animation(N,N,bilder,30,[(heil.ix[kn],C[c_],[tuple(map(float,q)) if c_=='Q' else float(q) for q in W]) for kn,L in KA.items() for c_,W in L])])
    V,U,F,C_=glut(B,B.zustand('H')); m=Modell(n+'_N',{}); m.netz('LICHT','CHASSIS',(V,np.tile((0,0,1.),(len(V),1)),U,F),'schein','JBBSCHEIN2.tga' if n in BAUTEN2 else 'JBBSCHEIN.tga',farben=[(*c,255) for c in C_.tolist()],shader=w.SHADER_ADDITIVE,attrs=w.MESH_FLAG_TWO_SIDED); P.update(m.datei())
    if n in ZERST: P.update(zerst_(n))
    pickle.dump(P,open(f'{ARB}/{n}.p','wb')); print(n,'%.1f MB'%(sum(map(len,P.values()))/1e6),len(P),'Dateien','%.0fs'%(time.time()-t0),flush=True)
def zerst_(n):
    """Zustand E aus eigenem Bau (ZERST) mit eigenen Blaettern: <n>_E, <n>B_E, <n>_ES, <n>B_ES (.dds) und <n>Eg.tga; Knochenliste wie heil"""
    B=zerst(n); At=blaetter(B,n); sd=seed(n); P={f'Art/Textures/{n}Eg.tga':tga(farbbild(At[2].blatt()))}; S=B.zustand('E'); assert list(B.knochen)==list(baue(n).knochen)
    for z in('E','ES'):
        N=f'{n}_{z}'; X=At[0].blatt(STAERKE['E'],'S' in z,sd); P[f'Art/Textures/{N}.dds']=dds(X); X=At[1].blatt(STAERKE['E'],'S' in z,sd+1); P[f'Art/Textures/{n}B_{z}.dds']=dds(np.clip(halb(X),0,255).astype(np.uint8)); m=Modell(N,B.knochen); a,b,t=teilen(S); assert all(s.knochen=='CHASSIS' for s in S)
        m.netz('BAU','CHASSIS',netz(a),'blech',N+'.tga',attrs=w.MESH_FLAG_CAST_SHADOW); m.netz('BODEN','CHASSIS',netz(b),'boden',f'{n}B_{z}.tga'); m.netz('HOUSECOLOR01','CHASSIS',netz(t),'farbe',n+'Eg.tga'); P.update(m.datei()); print(N,sum(len(netz(q)[3]) for q in(a,b,t)),flush=True)
    return P
def tor_(n='JBBHQT'):
    """Torblatt des Hauptquartiers: JBBHQT[_D|_S|_DS] und die Bewegungen JBBHQT_AUF, JBBHQT_ZU"""
    mo,fu=dict(JBBHQT=('bau_hqtor','bau'),JBBWERKT=('bau_werktor','bau'),JBBFLAKR=('bau_flak','radar'))[n]; ru=n=='JBBFLAKR'; B=getattr(importlib.import_module(mo),fu)(); a,_,t=teilen(B.S); A1,A2=Atlas(a,512 if ru else 1024).malen(91),Atlas(t,128).malen(92); P={f'Art/Textures/{n}g.tga':tga(farbbild(A2.blatt()))}
    for z in(ZUST if ru else('','D','S','DS')):
        SZ=B.zustand('E' if 'E' in z else 'D' if 'D' in z else 'H'); N=n+('_'+z if z else ''); P[f'Art/Textures/{N}.dds']=dds(A1.blatt(STAERKE[z.rstrip('S')],'S' in z,93)); m=Modell(N,B.knochen); h=0
        for kn in B.knochen:
            q,_,f=teilen([s for s in SZ if s.knochen==kn]); m.netz(kn,kn,netz(q),'blech',N+'.tga',attrs=w.MESH_FLAG_CAST_SHADOW)
            if f: h+=1; m.netz(f'HOUSECOLOR{h:02d}',kn,netz(f),'farbe',n+'g.tga')
        q,_,_=teilen([s for s in SZ if s.knochen=='CHASSIS']); m.netz('BAU','CHASSIS',netz(q),'blech',N+'.tga',**(dict(attrs=w.MESH_FLAG_CAST_SHADOW) if ru else {})); P.update(m.datei())
    C=dict(Q=w.ANIM_CHANNEL_Q,X=w.ANIM_CHANNEL_X,Y=w.ANIM_CHANNEL_Y,Z=w.ANIM_CHANNEL_Z)
    for k,(b_,KA) in B.anim.items(): N=f'{n}_{k}'; P[f'Art/W3D/{N}.W3D']=w.write([w.hierarchy(N,m.pivots()),w.animation(N,N,b_,30,[(m.ix[kn],C[c_],[tuple(map(float,q)) if c_=='Q' else float(q) for q in W]) for kn,L in KA.items() for c_,W in L])])
    pickle.dump(P,open(f'{ARB}/{n}.p','wb')); print(n,'%.1f MB'%(sum(map(len,P.values()))/1e6),flush=True)
def flugtore():
    """JBBFLUGT1..4 [_D|_S|_DS] und _AUF, _ZU; alle vier teilen sich JBBFLUGT[_..].dds und JBBFLUGTg.tga"""
    import bau_flug; a,_,t=teilen(bau_flug.tore(1).S); n='JBBFLUGT'; A1,A2=Atlas(a,1024).malen(95),Atlas(t,256).malen(96); P={f'Art/Textures/{n}g.tga':tga(farbbild(A2.blatt()))}; C=dict(Q=w.ANIM_CHANNEL_Q); T_=[s.T for s in a+t]
    for z in('','D','S','DS'): P[f'Art/Textures/{n}{"_"+z if z else ""}.dds']=dds(A1.blatt(STAERKE[z.rstrip('S')],'S' in z,97))
    for i in range(1,5):
        B=bau_flug.tore(i); a_,_,t_=teilen(B.S)
        for s,u in zip(a_+t_,T_): s.T=u
        for z in('','D','S','DS'):
            e='_'+z if z else ''; m=Modell(f'{n}{i}{e}',B.knochen); h=0
            for kn in B.knochen:
                q,_,f=teilen([s for s in B.S if s.knochen==kn]); m.netz(kn,kn,netz(q),'blech',n+e+'.tga',attrs=w.MESH_FLAG_CAST_SHADOW)
                if f: h+=1; m.netz(f'HOUSECOLOR{h:02d}',kn,netz(f),'farbe',n+'g.tga')
            P.update(m.datei())
        for k,(b_,KA) in B.anim.items(): N=f'{n}{i}_{k}'; P[f'Art/W3D/{N}.W3D']=w.write([w.hierarchy(N,m.pivots()),w.animation(N,N,b_,30,[(m.ix[kn],C[c_],[tuple(map(float,q)) for q in W]) for kn,L in KA.items() for c_,W in L])])
    pickle.dump(P,open(f'{ARB}/JBBFLUGT.p','wb')); print(n,'%.1f MB'%(sum(map(len,P.values()))/1e6),len(P),'Dateien',flush=True)
def packen_(zwei=False):
    y,x=np.mgrid[:64,:64]; r=np.hypot(x-31.5,y-31.5)/31.5; s=(np.clip(1.02-r,0,1)**1.8*255).astype(np.uint8); s[[0,-1]]=0; s[:,[0,-1]]=0; P={f'Art/Textures/JBBSCHEIN{"2" if zwei else ""}.tga':tga(np.dstack([s]*3))}
    for n in (BAUTEN2+TEILE2+['JBBFLUGT','SYMBOLE2'] if zwei else BAUTEN+['JBBHQT','SYMBOLE']): P.update(pickle.load(open(f'{ARB}/{n}.p','rb')))
    big(P,f'{ZIEL}/{PAKET2 if zwei else PAKET}.big')
def pruefe(paket=PAKET):
    """liest die fertige .big zurueck: Texturen, Knochen, Netzgroessen, Bewegung, Masse"""
    d=open(f'{ZIEL}/{paket}.big','rb').read(); n=struct.unpack('>I',d[8:12])[0]; o=16; D={}; f=0
    for _ in range(n): a,s=struct.unpack('>II',d[o:o+8]); e=d.index(b'\0',o+8); D[d[o+8:e].decode().split('\\')[-1]]=d[a:a+s]; o=e+1
    tex={k.rsplit('.',1)[0].upper() for k in D if not k.endswith('.W3D')}; benutzt=set(); PV={}; print(len(D),'Dateien','%.1f MB'%(len(d)/1e6))
    for k,b in D.items():
        if not k.endswith('.W3D'): continue
        N=k[:-4]; tri=0; namen=[]; L=w.parse(b); piv=w.pivots(next(c for c in L if c.type==w.HIERARCHY).first(w.PIVOTS)); PV[N]=piv; ab=[]
        for q in piv: ab.append(A_(q['t'])+(ab[q['parent']] if q['parent']>=0 else 0))
        hl=next((c for c in L if c.type==w.HLOD),None); nr={w.cstr(s.data[4:36]):struct.unpack_from('<I',s.data)[0] for s in hl.first(w.HLOD_LOD_ARRAY).find(w.HLOD_SUB_OBJECT)} if hl else {}; mn,mx=np.full(3,9e9),np.full(3,-9e9)
        for c in L:
            if c.type==w.ANIMATION: print('  Bewegung',N,'Bilder, Bildrate',struct.unpack_from('<II',c.first(w.ANIMATION_HEADER).data,36),'Kanaele',len(c.children)-1)
            if c.type!=w.MESH: continue
            h=w.mesh_header(c.first(w.MESH_HEADER3)); tri+=h['tris']; namen.append(h['mesh']); V=np.frombuffer(c.first(w.VERTICES).data,'<f4').reshape(-1,3); T=np.frombuffer(c.first(w.TRIANGLES).data,'<u4').reshape(-1,8)[:,:3]
            if h['tris']>TEIL or h['verts']>65535 or not np.isfinite(V).all() or T.max()>=h['verts']: print('FEHLER Netz',N,h['mesh']); f+=1
            V=V+ab[nr[f"{N}.{h['mesh']}"]]; mn,mx=np.minimum(mn,V.min(0)),np.maximum(mx,V.max(0))
            for t in c.first(w.TEXTURES).children:
                q=w.cstr(t.first(w.TEXTURE_NAME).data).rsplit('.',1)[0].upper(); benutzt.add(q)
                if q not in tex and q!='EXTNKMZL01': print('TEXTUR FEHLT',N,q); f+=1
        if len(set(namen))!=len(namen): print('DOPPELTER NAME',N); f+=1
        if namen: print(N,'Dreiecke',tri,'Netze',len(namen),'x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f'%tuple(np.stack([mn,mx],1).ravel()))
        if N in BAUTEN+BAUTEN2+['JBBHQT']+TEILE2+['JBBFLUGT%d'%i for i in range(1,5)]: print('   Knochen',' '.join(f"{q['name']}({','.join('%.1f'%v for v in a)})" for q,a in zip(piv[2:],ab[2:])))
    for N,p in PV.items():
        b=N.split('_')[0]
        if N!=b and not N.endswith('_N') and [q['name'] for q in p]!=[q['name'] for q in PV[b]]: print('KNOCHEN ANDERS',N); f+=1
    print('unbenutzt',tex-benutzt,'Fehler',f)
if __name__=='__main__':
    if sys.argv[1]=='bau': [bauen(n) for n in sys.argv[2:]]
    if sys.argv[1]=='flugtore': flugtore()
    if sys.argv[1]=='tor': tor_(*sys.argv[2:])
    if sys.argv[1]=='zerst':       # nur den Zustand E neu, alles andere bleibt Byte fuer Byte
        for n in sys.argv[2:]: P=pickle.load(open(f'{ARB}/{n}.p','rb')); P.update(zerst_(n)); pickle.dump(P,open(f'{ARB}/{n}.p','wb'))
    if sys.argv[1]=='symbole': import bau_symbole; bau_symbole.blatt_(sys.argv[2:])
    if sys.argv[1]=='pack': packen_()
    if sys.argv[1]=='pack2': packen_(True)
    if sys.argv[1]=='pruefe2': pruefe(PAKET2)
    if sys.argv[1]=='symbole2': import bau_symbole; bau_symbole.blatt_(sys.argv[2:],True)
    if sys.argv[1]=='pruefe': pruefe()
