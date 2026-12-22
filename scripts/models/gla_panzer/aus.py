"""python aus.py <Ziel.big> [Name...]: alle Panzer, die Panzerschmiede und die Bilder ins Spielformat"""
import sys,struct; from panzer import *; sys.path.append('D:/ZH-Messung/modelle-hd'); import ausgabe,platz,schmiede; from ausgabe import dds,tga,big
w=form.w; HAUS=dict(grund='JGKSCHM',gift='JGKSCHMT',tarn='JGKSCHMS',bombe='JGKSCHMD'); ausgabe.PLATZ=HAUS; platz.bau=schmiede.bau; platz.lichter=schmiede.lichter
def kettenstoff():
    m=w.vertex_material('kette',attrs=0x00040000); m.children.append(w.Chunk(w.VERTEX_MAPPER_ARGS0,b'UPerSec=0.0\r\n\0')); return m
def modell(n,schaden=0,nummer=0):
    a,te,ke,A,B,K=fertig(n,schaden); N=ALLE[n][2]+('_D' if schaden else ''); T=N; W={}
    piv=[('ROOTTRANSFORM',-1,(0,0,0),(0,0,0,1))]; ort={None:(0,0,0)}; idx={None:0}
    for k,(e,o) in K.items(): assert e in idx,(n,k,e); piv.append((k,idx[e],tuple(float(o[i]-ort[e][i]) for i in range(3)),(0,0,0,1))); idx[k]=len(piv)-1; ort[k]=o
    M,H=[],[]
    def dazu(nm,kn,S,mat,tex,schatten,kipp=True):
        V,No,U,F=netz(S); U=U*(1,-1)+(0,1) if kipp else U; assert kn in idx,(n,kn); V=V-c(ort[kn]); assert len(V)<65536
        M.append(w.mesh(N,nm,V.tolist(),No.tolist(),U.tolist(),F,mat,texture=tex,**(dict(attrs=w.MESH_FLAG_CAST_SHADOW) if schatten else {}))); H.append((idx[kn],f'{N}.{nm}'))
    for kn in dict.fromkeys(s.knochen for s in a): dazu(kn,kn,[s for s in a if s.knochen==kn],w.vertex_material('blech'),T+'.tga',True)
    for i,kn in enumerate(dict.fromkeys(s.knochen for s in te)): dazu(f'HOUSECOLOR0{i+1}',kn,[s for s in te if s.knochen==kn],w.vertex_material('farbe'),T+'g.tga',False)
    for kn in dict.fromkeys(s.knochen for s in ke): dazu(kn,'CHASSIS',[s for s in ke if s.knochen==kn],kettenstoff(),'JGKKETTE.tga',False,False)
    an=[]
    if 'RADAR01' in K: z=60; an=[w.animation(N,N,z,20,[(idx['RADAR01'],w.ANIM_CHANNEL_Q,[(0,0,math.sin(math.pi*i/z),math.cos(math.pi*i/z)) for i in range(z)])])]
    if not te: return {f'Art/W3D/{N}.W3D':w.write([w.hierarchy(N,piv)]+an+M+[w.hlod(N,N,H)]),f'Art/Textures/{T}.dds':dds(np.clip(255*(A/255.)**.92*1.17,0,255))}
    x=B.astype(float); x=np.clip(x*255/max(1,np.percentile(x,99.5)),0,255).astype(np.uint8)
    return {f'Art/W3D/{N}.W3D':w.write([w.hierarchy(N,piv)]+an+M+[w.hlod(N,N,H)]),f'Art/Textures/{T}.dds':dds(np.clip(255*(A/255.)**.92*1.17,0,255)),f'Art/Textures/{T}g.tga':tga(x)}
F=(256,204)
def feld(q):
    n,i=q; from symbole import himmel; s=3; G=(255,0,255)
    if n in HAUS: import zeigeplatz; a,b,A,B,D,K=zeigeplatz.fertig(n,1024); N=[(*netz(a),np.clip(A*1.12,0,255),(1,1,1)),(*netz(b),B,(.80,.66,.22))]; k=dict(winkel=32,neig=30,zoom=1.18)
    else:
        from schau import bild as _b; N=netze(fertig(n,G=1024),(.72,.60,.26)); k=dict(winkel=48,neig=22,zoom=1.12); Q=[]
        for V,No,T,Fl,tex,fa in N:
            if len(V) and np.min(T)<-.01:      # Kette: je Dreieck in ein achtfach gekacheltes Bild schieben
                J=[j for t in Fl for j in t]; V,No,T=V[J],No[J],T[J].copy(); Fl=[(j,j+1,j+2) for j in range(0,len(J),3)]; tex=np.tile(tex,(1,8,1))
                for t in Fl: t=list(t); T[t,0]=(T[t,0]-math.floor(T[t,0].min()))/8
            Q.append((V,No,T,Fl,np.clip(tex*1.12,0,255),fa))
        N=Q
    V=vorschau(N,B=F[0]*s,H=F[1]*s,grund=G,**k).astype(float); m=(V==c(G)).all(2); V[m]=himmel(F[0]*s,F[1]*s,i+3)[m]; V=V.reshape(F[1],s,F[0],s,3).mean((1,3)); y,x=np.mgrid[-1:1:F[1]*1j,-1:1:F[0]*1j]; return np.clip((V*1.06-6)*(1.04-.22*(x*x+y*y))[...,None],0,255)
REIHE=(*[n for n in ALLE if n!='rakete'],*HAUS)
def teil(q):
    import time; t=time.time(); P={}
    if q[0]=='p': P=modell(q[1],q[2])
    elif q[0]=='h': P=ausgabe._teil_((q[1],q[2]))
    elif q[0]=='s': return 's',q,feld((q[1],q[2]))
    print(q,'%.0f s'%(time.time()-t),flush=True); return 'd',q,P
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    nur=sys.argv[2:]; A=[('s',n,i) for i,n in enumerate(REIHE)] if nur==['symbole'] else [('h',a,s) for a in HAUS for s in(0,1) if not nur or a in nur]+[('p',n,d) for n in ALLE for d in(0,1) if not nur or n in nur]+[('s',n,i) for i,n in enumerate(REIHE) if not nur]
    P={'Art/Textures/JGKKETTE.tga':tga(kettenbild(128,256))}; I=np.zeros((1024,2048,3),np.uint8)
    with ProcessPoolExecutor(5) as ex:
        for art,q,L in ex.map(teil,A):
            if art=='s': i=q[2]; y,x=i//8*256,i%8*256; I[y:y+F[1],x:x+F[0]]=L
            else: P.update(L)
    if not nur or sys.argv[2:]==['symbole']: P['Art/Textures/JGKSYMB.tga']=tga(I); from terrainhd import write_png; write_png('symbole.png',np.ascontiguousarray(I))
    big(P,sys.argv[1])
