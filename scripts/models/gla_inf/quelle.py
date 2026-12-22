"""Originalfiguren lesen: Netz, Skelett, Animation, Bild; Posen rechnen. Nur Nachschlagen, es wird nichts davon gespeichert."""
import sys,struct,glob,re,math; import numpy as np
sys.path[:0]=['D:/ZH-Messung/wt-aa/scripts/models','D:/ZH-Messung/wt-aa/scripts/renderer/terrainhd','D:/ZH-Messung/gla-luft']
import w3dlib as w; from biglist import entries
I={}
def index():
    if not I:
        for p in[p for b in('W3DZH','TexturesZH','W3D','Textures') for p in glob.glob(f'C:/Users/leonh/Desktop/game/**/{b}.big',recursive=True)]:
            for n,o,s in entries(p): I.setdefault(n.lower().split('\\')[-1],(p,o,s))
    return I
def lies(n): p,o,s=index()[n.lower()]; f=open(p,'rb'); f.seek(o); return f.read(s)
def kinder(c): return c.children or []
def q2m(q): x,y,z,s=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*s),2*(x*z+y*s)],[2*(x*y+z*s),1-2*(x*x+z*z),2*(y*z-x*s)],[2*(x*z-y*s),2*(y*z+x*s),1-2*(x*x+y*y)]])
def skelett(n):
    for c in w.parse(lies(n+'.w3d')):
        if c.type==w.HIERARCHY: return w.pivots(c.find(w.PIVOTS)[0])
def welt(P,lok=None):
    M=[]
    for i,p in enumerate(P):
        A=np.eye(4); A[:3,:3]=q2m(p['q']); A[:3,3]=p['t']
        if lok and i in lok: t,q=lok[i]; B=np.eye(4); B[:3,:3]=q2m(q); B[:3,3]=t; A=A@B
        M.append(A if p['parent']<0 else M[p['parent']]@A)
    return np.array(M)
def netze(n):
    """[(Name, Punkte, Normalen, UV, Dreiecke, Knochen je Punkt oder None, Textur)] und {Netz: Knochen}"""
    O=[]; H={}
    for c in w.parse(lies(n+'.w3d')):
        if c.type==w.MESH:
            h=w.mesh_header(c.find(w.MESH_HEADER3)[0]); f=lambda t,d=None:(np.frombuffer(c.find(t)[0].data,d or '<f4') if c.find(t) else None)
            V=f(w.VERTICES).reshape(-1,3).astype(float); N=f(w.VERTEX_NORMALS).reshape(-1,3).astype(float); T=[struct.unpack_from('<3I',c.find(w.TRIANGLES)[0].data,o) for o in range(0,h['tris']*32,32)]; K=f(w.VERTEX_INFLUENCES,'<u2'); K=K.reshape(-1,4)[:,0].astype(int) if K is not None else None
            roh=c.to_bytes(); tx=re.findall(rb'[\w\-]+\.tga',roh,re.I); U=None
            for m in c.find(w.MATERIAL_PASS):
                for s in m.find(w.TEXTURE_STAGE):
                    q=s.find(w.STAGE_TEXCOORDS)
                    if q and U is None: U=np.frombuffer(q[0].data,'<f4').reshape(-1,2).astype(float)
            O.append((h['mesh'],V,N,U,T,K,tx[0].decode() if tx else None))
        if c.type==w.HLOD:
            for a in c.find(w.HLOD_LOD_ARRAY):
                for s in a.find(w.HLOD_SUB_OBJECT): b,=struct.unpack_from('<I',s.data); H[w.cstr(s.data[4:36]).split('.')[-1].upper()]=b
    return O,H
def bild(n):
    """TGA als HxWx4"""
    d=lies(n); o=18+d[0]; b,h,bpp=*struct.unpack_from('<HH',d,12),d[16]; k=bpp//8; art=d[2]
    if art==2: A=np.frombuffer(d,np.uint8,b*h*k,o).reshape(h,b,k)
    elif art==10:
        L=[]; p=o
        while len(L)<b*h:
            c=d[p]; p+=1
            if c&128: L+=[d[p:p+k]]*((c&127)+1); p+=k
            else:
                for _ in range(c+1): L.append(d[p:p+k]); p+=k
        A=np.frombuffer(b''.join(L[:b*h]),np.uint8).reshape(h,b,k)
    else: raise ValueError(art)
    if not d[17]&32: A=A[::-1]
    C=A[...,[2,1,0]]; return np.dstack([C,A[...,3] if k==4 else np.full((h,b),255,np.uint8)])
def animation(n):
    """(Bilder, Bildrate, {Knochen: {'t':[..xyz], 'q':[..]}})"""
    for c in w.parse(lies(n+'.w3d')):
        if c.type==w.ANIMATION:
            h=c.find(w.ANIMATION_HEADER)[0].data; F,R=struct.unpack_from('<2I',h,36); K={}
            for k in c.find(w.ANIMATION_CHANNEL):
                a,e,vl,art,pi,_=struct.unpack_from('<6H',k.data,0); D=np.frombuffer(k.data,'<f4',(e-a+1)*vl,12).reshape(-1,vl); K.setdefault(pi,{})[art]=(a,D)
            return F,R,K
        if c.type==w.COMPRESSED_ANIMATION: raise ValueError(n+' gepackt')
def lokal(A,f):
    F,R,K=A; L={}
    for p,D in K.items():
        t=[0,0,0]; q=(0,0,0,1)
        for art,(a,W) in D.items():
            i=f-a; ok=0<=i<len(W)
            if art<3: t[art]=float(W[i,0]) if ok else 0
            elif art==6 and ok: q=tuple(W[i])
        L[p]=(t,q)
    return L
def haut(V,N,K,M,fest=0):
    k=K if K is not None else np.full(len(V),fest); return np.einsum('nij,nj->ni',M[k][:,:3,:3],V)+M[k][:,:3,3],np.einsum('nij,nj->ni',M[k][:,:3,:3],N)
def figur(n,anim=None,f=0,skl=None,farbe=(210,150,30)):
    """Netze einer Originalfigur in Pose fuer form.vorschau"""
    P=skelett(skl or (n[:-4]+'_SKL' if n.upper().endswith('_SKN') else n)); M=welt(P,lokal(animation(anim),f) if anim else None); O,H=netze(n); X=[]
    for m,V,No,U,T,K,t in O:
        if 'MUZZLE' in m.upper() or t is None or U is None: continue
        v,no=haut(V,No,K,M,H.get(m.upper(),0)); B=bild(t).astype(float); a=B[...,3:]/255; g=B[...,:3].max(2,keepdims=True)/255; C=B[...,:3]*a+(1-a)*g*np.array(farbe); X.append((v,no,U*(1,-1)+(0,1),T,np.repeat(np.repeat(C,8,0),8,1),(1,1,1)))
    return X
if __name__=='__main__':
    for n in sys.argv[1:]:
        s=n.replace('_SKN','_SKL'); P=skelett(s) if s.lower()+'.w3d' in index() else skelett(n); M=welt(P); print('==',n,len(P)); print(' '.join(f"{i}:{p['name']}<{p['parent']}({M[i][0,3]:.1f},{M[i][1,3]:.1f},{M[i][2,3]:.1f})" for i,p in enumerate(P)))
        O,H=netze(n)
        for m,V,N,U,T,K,t in O: print('  ',m,len(V),'E',len(T),'D',V.min(0).round(1),V.max(0).round(1),t,'Haut' if K is not None else 'fest an',H.get(m.upper()),'' if t is None else [k for k in index() if k.startswith(t[:-4].lower())],sorted(set(K)) if K is not None else '')
