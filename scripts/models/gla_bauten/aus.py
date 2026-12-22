"""python aus.py <Ziel.big> [Bau...]: alle GLA-Gebaeude ins Spielformat (Art/W3D, Art/Textures), dazu die Aufruestungen und Bilder.
Namen: JGB + Bau + Fassung (G T S D) + _ + Zustand (D angeschlagen, E fast zerstoert, N Nachtlichter, S Schnee);
Aufruestungen: _P.. Panzerung, _X.. eigene des Generals (Tarnnetz, Giftrohre, Sprengladung, Flickwerk), _T.. Tarnnetz der GLA."""
import sys; from bauten import *; sys.path.append('D:/ZH-Messung/modelle-hd'); from ausgabe import dds,tga,big
w=form.w; KURZ=dict(kommando='CC',kaserne='BA',waffenhaendler='AD',palast='PA',lager='SU',markt='MA',scud='SC',stinger='ST',tunnel='TU',flugplatz='FP',schmiede='PS'); ART=dict(grund='G',gift='T',tarn='S',bombe='D'); EIGEN=dict(grund='F',gift='G',tarn='T',bombe='B')
FEST=dict(scud=(0.6,.8,50),tunnel=(-4.7,-.2,10))   # hier bleibt alles stehen: Raketensockel, Geschuetz
MILD=dict(tunnel=.45,stinger=.5)
def verfall(V,name,seed=5):
    """fast zerstoert: Bauten sacken ungleich zusammen; Modell und Aufruestung sacken gleich, weil nur der Ort zaehlt"""
    if not len(V): return V
    V=np.array(V,float); r=np.random.default_rng(seed); W=[(r.uniform(.045,.14)*np.array([math.cos(q),math.sin(q)]),r.uniform(0,6.3)) for q in r.uniform(0,6.3,9)]; f=sum(np.sin(V[:,:2]@k+p) for k,p in W)/3.2; g=np.clip(.62-.5*f,.18,1.); g=1-(1-g)*MILD.get(name,1.)
    fest=np.zeros(len(V))
    if name in FEST: x,y,R=FEST[name]; fest=np.clip((R+4-np.hypot(V[:,0]-x,V[:,1]-y))/4,0,1)
    g=g+(1-g)*fest; h=np.clip(V[:,2]-.7,0,None); m=np.clip(h/6,0,1)*(1-fest)*MILD.get(name,1.)
    V[:,2]-=h*(1-g); x0,y0=V[:,0].copy(),V[:,1].copy(); V[:,0]+=m*2.2*np.sin(y0*.21+V[:,2]*.3); V[:,1]+=m*2.2*np.sin(x0*.17+1+V[:,2]*.27); return V
def farbe_(x):
    x=x.astype(float); return np.clip(x*255/max(1,np.percentile(x,99.5)),0,255).astype(np.uint8)
hell=lambda A_:np.clip(255*(A_/255.)**.92*1.17,0,255)
DREHT=('TURRET01','BARREL01')
class Schreiber:
    def __init__(s,N,K):
        s.N=N; s.piv=[('ROOTTRANSFORM',-1,(0,0,0),(0,0,0,1)),('CHASSIS',0,(0,0,0),(0,0,0,1))]; s.idx={None:1,'CHASSIS':1}; s.ort={None:c((0,0,0)),'CHASSIS':c((0,0,0))}; s.M=[]; s.H=[]
        for k,v in K.items(): e,o=v if isinstance(v[0],str) else (None,v); s.knochen(k,o,e)
    def knochen(s,k,o,e=None):
        if k in s.idx: return s.idx[k]
        s.piv.append((k,s.idx[e],tuple(float(q) for q in c(o)-s.ort[e]),(0,0,0,1))); s.idx[k]=len(s.piv)-1; s.ort[k]=c(o); return s.idx[k]
    def netz(s,nm,kn,S,mat,tex,schatten,bieg=None,**k):
        V,No,U,F=netz(S); U=U*(1,-1)+(0,1); V=(bieg(V) if bieg and kn not in DREHT else V)-s.ort[kn]; assert len(V)<65536,(s.N,nm,len(V)); assert len(nm)<16 and len(s.N)<16
        s.M.append(w.mesh(s.N,nm,V.tolist(),No.tolist(),U.tolist(),F,w.vertex_material(mat),texture=tex,**(dict(attrs=w.MESH_FLAG_CAST_SHADOW) if schatten else {}),**k)); s.H.append((s.idx[kn],f'{s.N}.{nm}'))
    def roh(s,nm,kn,P,No,U,F,mat,**k): s.M.append(w.mesh(s.N,nm,P,No,U,F,mat,**k)); s.H.append((s.idx[kn],f'{s.N}.{nm}'))
    def datei(s): return {f'Art/W3D/{s.N}.W3D':w.write([w.hierarchy(s.N,s.piv)]+s.M+[w.hlod(s.N,s.N,s.H)])}
def modell(n,art,schnee):
    P={}; T0='JGB'+KURZ[n]+ART[art]
    for d in(0,1):
        a,b,A_,B_,D,K,O=fertig(n,art,1024,d*.8,schnee); T=T0+('_' if d or schnee else '')+'D'*d+'S'*schnee; P[f'Art/Textures/{T}.dds']=dds(hell(A_))
        if not d and not schnee: P[f'Art/Textures/{T0}g.tga']=tga(farbe_(B_))
        for z in((0,) if not d else (1,2)):
            e=['','D','E'][z]+'S'*schnee; N=T0+('_'+e if e else ''); s=Schreiber(N,K); bi=(lambda V:verfall(V,n)) if z==2 else None; flach=lambda q:q.knochen not in DREHT and np.ptp(q.P[...,2])<.05 and q.P[...,2].max()<.7
            dreh_=[k for k in DREHT if any(q.knochen==k for q in a+b)]; fest_=lambda L:[q for q in L if q.knochen not in DREHT]
            s.netz('BODEN','CHASSIS',[q for q in a if flach(q)],'blech',T+'.tga',False); s.netz('CHASSIS','CHASSIS',[q for q in fest_(a) if not flach(q)],'blech',T+'.tga',True,bi); s.netz('HOUSECOLOR01','CHASSIS',fest_(b),'farbe',T0+'g.tga',False,bi)
            for i,k in enumerate(dreh_):
                for L,nm,mat,tx in((a,k,'blech',T+'.tga'),(b,f'HOUSECOLOR0{i+2}','farbe',T0+'g.tga')):
                    q=[q for q in L if q.knochen==k]
                    if q: s.netz(nm,k,q,mat,tx,nm==k)
            if 'BARRELFX01' in K:   # Muendungsfeuer: zwei gekreuzte Flaechen, das Spiel blendet sie nur beim Schuss ein
                Q=[]; 
                for u in((0,1.6,0),(0,0,1.6)): u=c(u); Q.append([c((-3,0,0))-u,c((5,0,0))-u,c((5,0,0))+u,c((-3,0,0))+u])
                V=[tuple(float(x) for x in v) for q in Q for v in q]; F=[t for i in(0,4) for t in((i,i+1,i+2),(i,i+2,i+3),(i+2,i+1,i),(i+3,i+2,i))]; s.roh('BARRELFX01','BARRELFX01',V,[(0,0,1)]*8,[(0,1),(1,1),(1,0),(0,0)]*2,F,w.vertex_material('feuer',diffuse=(255,)*3,emissive=(255,)*3),shader=w.SHADER_ADDITIVE,texture='EXTnkMzl01.tga',attrs=0x3000)   # versteckt und zweiseitig, wie im Original
            P.update(s.datei())
            if schnee: continue
            # Nachtlichter: Fenster und Lampen leuchten, Lichtscheine am Boden
            s=Schreiber(N+('N' if e else '_N'),{}); F_,O_=lichter([q for q in a if q.knochen not in DREHT],O); V,No,U,Fl=netz(F_); V=(bi(V) if bi else V)+No*.07; gr=np.array([q.stil=='gift' for q in F_ for _ in range(q.P.shape[0]*q.P.shape[1])],bool)
            for nm,m,fb in(('LICHT',~gr,(255,190,98)),('LICHTG',gr,(110,255,70))):
                if not m.any(): continue
                nr=np.cumsum(m)-1; s.roh(nm,'CHASSIS',V[m].tolist(),No[m].tolist(),U[m].tolist(),[tuple(int(nr[i]) for i in t) for t in Fl if m[t[0]]],w.vertex_material('licht',diffuse=(0,)*3,ambient=(0,)*3,emissive=fb))
            Q,Nn,Uv,Fs,Cs=[],[],[],[],[]
            for x,y,z_,r_,fb in O_: i=len(Q); Q+=[(x-r_,y-r_,z_),(x+r_,y-r_,z_),(x+r_,y+r_,z_),(x-r_,y+r_,z_)]; Nn+=[(0,0,1)]*4; Uv+=[(0,1),(1,1),(1,0),(0,0)]; Fs+=[(i,i+1,i+2),(i,i+2,i+3)]; Cs+=[(*(q*.62 for q in fb),255)]*4
            s.roh('SCHEIN','CHASSIS',Q,Nn,Uv,Fs,w.vertex_material('schein',diffuse=(255,)*3,emissive=(0,)*3),shader=w.SHADER_ADDITIVE,texture='JGGSCHEIN.tga',colors=Cs); P.update(s.datei())
    return P
def welche(n,art):
    """-> [(Endung, Art der Aufruestung)]"""
    P=[('P','P')] if n not in('scud','stinger','tunnel','flugplatz','schmiede') else []
    if n in('stinger','tunnel') and art=='grund': return [('T','T')]   # Tarnnetz gibt es dort schon im Original
    if n in('stinger','tunnel') and art=='tarn': return []             # von Haus aus getarnt
    return P+[('X',EIGEN[art])]
def aufruestung(n,art):
    P={}; T0='JGB'+KURZ[n]+ART[art]
    for end,was in welche(n,art):
        for sch in(0,1):
            form.SCHNEE=sch; S=zusatz(n,art,was); X,_=atlas(S,512,5,rand=2); form.SCHNEE=0.; T=T0+end+'S'*sch; P[f'Art/Textures/{T}.dds']=dds(hell(X)); b=n if n in BAU else 'platz'
            for z in(0,2):
                if z==2 and n=='flugplatz': import ausgabe; f=ausgabe.verfall
                elif z==2 and n=='schmiede': import ausgabe; f=ausgabe.verfall
                else: f=(lambda V:verfall(V,n)) if z else None
                s=Schreiber(T0+'_'+end+'E'*(z==2)+'S'*sch,{}); s.netz('CHASSIS','CHASSIS',S,'blech',T+'.tga',True,f); P.update(s.datei())
    return P
F=(256,204)
def feld(q):
    from symbole import himmel; art,i,n=q[1],q[2],q[3]; g=3; G=(255,0,255)
    if n in KURZ:
        a,b,A_,B_,D,K,O=fertig(n,art); N=[(*netz(a),np.clip(A_*1.12,0,255),(1,1,1)),(*netz(b),B_,(.80,.66,.22))]; k=dict(winkel=35,neig=28,zoom=1.22)
    else:   # Bild einer Aufruestung: die Kaserne mit der Aufruestung
        a,b,A_,B_,D,K,O=fertig('markt',art); N=[(*netz(a),np.clip(A_*1.12,0,255),(1,1,1)),(*netz(b),B_,(.80,.66,.22))]; z=zusatz('markt',art,EIGEN[art]); X,_=atlas(z,1024,5,rand=2); N.append((*netz(z),np.clip(X*1.12,0,255),(1,1,1))); k=dict(winkel=35,neig=26,zoom=1.55)
    V=vorschau(N,B=F[0]*g,H=F[1]*g,grund=G,**k).astype(float); m=(V==c(G)).all(2); V[m]=himmel(F[0]*g,F[1]*g,i%7+3)[m]; V=V.reshape(F[1],g,F[0],g,3).mean((1,3)); y,x=np.mgrid[-1:1:F[1]*1j,-1:1:F[0]*1j]; return np.clip((V*1.06-6)*(1.04-.22*(x*x+y*y))[...,None],0,255)
REIHE=[(n,a) for n in BAU for a in ART]+[('auf',a) for a in ART]
def teil(q):
    import time; t=time.time(); r=dict(m=lambda:modell(*q[1:]),a=lambda:aufruestung(*q[1:]),s=lambda:feld(q))[q[0]](); print(q,'%.0f s'%(time.time()-t),flush=True); return r
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    nur=sys.argv[2:]; A_=[('m',n,a,s) for n in BAU for a in ART for s in(0,1) if not nur or n in nur]+[('a',n,a) for n in KURZ for a in ART if not nur or n in nur]+([('s',a,i,n) for i,(n,a) in enumerate(REIHE)] if not nur or nur==['symbole'] else [])
    P={}; I=np.zeros((2048,2048,3),np.uint8)
    with ProcessPoolExecutor(5) as ex:
        for q,r in zip(A_,ex.map(teil,A_)):
            if q[0]=='s': y,x=q[2]//8*256,q[2]%8*256; I[y:y+F[1],x:x+F[0]]=r
            else: P.update(r)
    if any(q[0]=='s' for q in A_):   # Attrappen: dasselbe Bild, blasser und mit Warnstreifen, damit man sie beim Bauen unterscheidet
        for i,n in enumerate(('kommando','kaserne','waffenhaendler','lager','markt')):
            for k in range(4):
                j=REIHE.index((n,list(ART)[k])); y,x=j//8*256,j%8*256; B=I[y:y+F[1],x:x+F[0]].astype(float); g=B.mean(2,keepdims=True); B=(B*.45+g*.55)*.9; v,u=np.mgrid[:F[1],:F[0]]; r=v>F[1]-34; m=((u+v)//16%2==0); B[r&m]=(214,172,30); B[r&~m]=(26,24,22); j=40+i*4+k; y,x=j//8*256,j%8*256; I[y:y+F[1],x:x+F[0]]=np.clip(B,0,255)
    if any(q[0]=='s' for q in A_): P['Art/Textures/JGBSYMB.tga']=tga(I); from terrainhd import write_png; write_png('D:/ZH-Messung/gla-bauten/symbole.png',np.ascontiguousarray(I))
    big(P,sys.argv[1])
