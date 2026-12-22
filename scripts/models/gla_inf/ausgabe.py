"""Schreibt die Infanterie ins Spielformat: python ausgabe.py <Datei.big>"""
from quelle import lies
import re,sys,importlib.util,struct,time; from trupp import *
_s=importlib.util.spec_from_file_location('luftausgabe','D:/ZH-Messung/gla-luft/ausgabe.py'); L=importlib.util.module_from_spec(_s); _s.loader.exec_module(L)
NAME=dict(mg='JGIMG',moerser='JGIMOER',loewe='JGILOEWE',sprueher='JGISPRUE',giftwerfer='JGIWERF',skorpion='JGISKORP',scharfschuetze='JGISCHARF',schatten='JGISCHATT',phantom='JGIPHAN',grenadier='JGIGREN',fasslaeufer='JGIFASS',sprengmeister='JGISPRENG',
 rebell='JGIREB',rebellf='JGIREBF',rpg='JGIRPG',terrorist='JGITERR',kell='JGIKELL',entfuehrer='JGIENTF',saboteur='JGISABO',arbeiter='JGIARB',flugabwehr='JGISTING',**{f'mob{i}':f'JGIMOB{i}' for i in range(1,6)})
def dateiname(n): a,_,v=n.partition('+'); return NAME[a]+v
BLITZ={'UIRGRD_SKL':('UIRGRD_SKN',1),'UIRGRD_F_SKL':('UIRGRD_F_SKN',1),'UIHERO_SKL':('UIHERO_SKN',1),'UITUNF_SKL':('UITUNF_SKN',1),'AIHERO_SKL':('AIHERO_SKN',1),'AIPFDR_SKL':('AIPFDR_SKN',1),'UISMSD_SKL':('UISMSD_SKN',2)}
def knochen(q):
    """Knochen, an dem das Teil im Original haengt: ueber ihn blendet die Bewegung es ein und aus."""
    d=lies(q.split(".")[0]+".w3d")
    for m in re.finditer(rb'(....)'+re.escape(q.encode())+rb'\0',d,re.S|re.I): return struct.unpack('<I',m[1])[0]
    raise SystemExit(q+' fehlt im Original')
def modell(n):
    f=ALLE[n](); N=dateiname(n); X=fertig(f,n,1024); T=N if n[:7]!='rebellf' else N.replace('JGIREBF','JGIREB'); M=[]; H=[]
    if T!=N: X=(X[0],X[1],*fertig(rebell_(n),n.replace('rebellf','rebell'),1024)[2:])       # gleiches Bild wie ohne Fahne
    for nm,(V,No,U,Fl,K),mat,tex in(('KOERPER',X[0],'stoff',T+'.tga'),('HOUSECOLOR01',X[1],'farbe',T+'g.tga')):
        M.append(w.mesh(N,nm,V.tolist(),No.tolist(),(U*(1,-1)+(0,1)).tolist(),Fl,w.vertex_material(mat),texture=tex,bones=[int(k) for k in K])); H.append((0,f'{N}.{nm}'))
    P=f.K.N; W=[]                       # Muendungsfeuer und Zubehoer holt sich das Spiel aus seinen eigenen Dateien
    if f.K.name in BLITZ: q,z=BLITZ[f.K.name]; W+=[(f.K.N.index(f'MUZZLEFX0{i}') if f'MUZZLEFX0{i}' in P else {'AIHERO_SKL':26,'AIPFDR_SKL':34,'UISMSD_SKL':28+i}[f.K.name],f'{q}.MUZZLEFX0{i}') for i in range(1,z+1)]
    elif f.K.name.startswith('UIMOB'): W+=[(b,f'{f.K.name[:-1]}N.{m}') for m,b in{'01':(('MUZZLEFX01',30),('MUZZLEAKFX01',26)),'02':(('MUZZLEAKFX01',4),),'03':(('MUZZLEFX01',30),('MUZZLEAKFX01',26)),'04':(('MUZZLEFX01',30),('MUZZLEAKFX01',26)),'05':(('MUZZLEFX01',30),('MUZZLEAKFX01',4))}[f.K.name[5:7]] if n[:3]=='mob']
    W+=[(P.index(b) if isinstance(b,str) else knochen(q),q) for q,b in getattr(f,'verweis',[])]
    k=f.K.i['BECKEN']; H+=W+[(k,f'{N}.PICKBOX')]
    box=w.Chunk(w.BOX,struct.pack('<2I',0x10000,1)+w.name_field(f'{N}.PICKBOX',32)+b'\x08\x08\x88\0'+struct.pack('<6f',0,0,0,5,6.8,9.2))
    x=X[3].astype(float); x=np.clip(x*255/max(1,np.percentile(x,99.5)),0,255).astype(np.uint8)
    D={f'Art/W3D/{N}.W3D':w.write(M+[box,w.hlod(N,f.K.name,H)])}
    if T==N: D.update({f'Art/Textures/{T}.dds':L.dds(np.clip(255*(X[2]/255.)**.95*1.10,0,255)),f'Art/Textures/{T}g.tga':L.tga(x)})
    return D
def rebell_(n): return ALLE[n.replace('rebellf','rebell')]()
def teil(n):
    if n=='symbole': import infsymbole; return {'Art/Textures/JGISYMB.tga':L.tga(infsymbole.bild())}
    return modell(n)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    t=time.time(); P={}
    with ProcessPoolExecutor(6) as ex:
        for D in ex.map(teil,list(ALLE)+['symbole']): P.update(D)
    L.big(P,sys.argv[1]); print('%.0f s'%(time.time()-t))
