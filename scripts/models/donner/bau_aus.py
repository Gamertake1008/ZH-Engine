"""Schreibt die Bauten ins Spielformat.
python bau_aus.py bau PAL KRAFT ...  |  symbole  |  pack  |  pruefe  |  bilder PAL ...
Namen: JDB<Bau>[_D|_E|_S|_DS|_ES], _N Lichter bei Nacht (zweites Modell darueber), JDBWERK_AUF/_ZU, JDBSAEUL_AUF/_ZU, JDBWOLK_T1/_T3/_T4 Hangartore mit _A"""
import re,pickle,time; from bau_haus import *
ARB='D:/ZH-Messung/general/log/donner/aus'; ZIEL='D:/ZH-Messung/general/big/'; BILD='D:/ZH-Messung/general/bilder/'
KLEIN=('MAST','BLITZ','WTURM'); ZUST=('','D','E','S','DS','ES'); TEIL=20000; TEAM=('team','banner')
def mischen(S,G,seed,schatten,schaden=0,schnee=0): Z.schaden,Z.schnee,Z.schatten=schaden,schnee,schatten; X,D=atlas(S,G,seed); Z.schaden=Z.schnee=0.; Z.schatten=(); return X,D
def zeig(B,G=1024,winkel=-38,neig=38,zoom=1.,b=1100,h=800,mitte=None,zust='',stellung=None,licht_=True,**k):
    """Vorschau in jedem Zustand; stellung = {Knochen: Drehmatrix}"""
    S,bi=stuecke(B,zust); S=S+[s for T in B.teile.values() for s in T['S']]; a=[s for s in S if s.stil not in TEAM]; t=[s for s in S if s.stil in TEAM]; X,D=mischen(a,G,5,B.schatten,(1.2 if 'E' in zust else .85*('D' in zust)),'S' in zust); N=[(*netz(a),X,(1,1,1))]
    if t: Y,_=mischen(t,512,6,()); N.append((*netz(t),Y,(.25,.55,1.)))
    print('Dreiecke',ndreiecke(S),'Urstuecke',len(urstuecke(S)),'P/E %.1f'%D,'von',N[0][0].min(0).round(1),'bis',N[0][0].max(0).round(1),flush=True)
    N=[(bi(n[0]),*n[1:]) for n in N]; return vorschau(N,[g.daten() for g,_ in B.glut if g.V and 'E' not in zust],B=b,H=h,winkel=winkel,neig=neig,zoom=zoom,mitte=mitte,**k)
def verfall(B,seed):
    """fast zerstoert: das Bauwerk sackt ungleich zusammen, Tuerme neigen sich; haengt nur vom Ort ab, Knochen gehen mit"""
    r=np.random.default_rng(seed); W=[(r.uniform(.05,.13),r.uniform(0,2*math.pi),r.uniform(0,6.3)) for _ in range(7)]; ri=r.uniform(0,6.3)
    def f(V):
        V=np.asarray(V,float).copy(); V0=V.copy(); g=sum(np.sin((V[:,0]*math.cos(a)+V[:,1]*math.sin(a))*k+p) for k,a,p in W); g=np.clip(.72-.17*g,.34,1.); h=np.clip(V[:,2]-.9,0,None); m=np.clip(h/9,0,1)
        for x,y,R in B.fest: q=np.clip((np.hypot(V[:,0]-x,V[:,1]-y)-R)/6,0,1); g=1-(1-g)*q; m=m*q
        if B.neigung: g=np.ones_like(g); m=m*.35; l=B.neigung*h*(.5+h/90); V[:,0]+=l*math.cos(ri); V[:,1]+=l*math.sin(ri)
        for x,y,z,R,d in B.beulen: q=np.clip(1-np.linalg.norm(V0-(x,y,z),axis=1)/R,0,1); e=c((-x,-y,-.8*math.hypot(x,y)-.5)); V+=(np.minimum(q*1.7,1)**1.5*d)[:,None]*(e/np.linalg.norm(e))*(.65+.35*np.sin(V0@c((1.3,1.7,1.1))))[:,None]
        V[:,2]-=h*(1-g); V[:,2]=np.maximum(V[:,2],np.minimum(V0[:,2],.3)); V[:,0]+=m*1.8*np.sin(V[:,1]*.19+V[:,2]*.23); V[:,1]+=m*1.8*np.sin(V[:,0]*.16+1.3+V[:,2]*.21); return V
    return f
def stuecke(B,z):
    st=2 if 'E' in z else 1 if 'D' in z else 0; S=[s for s in B.S if not 0<getattr(s,'ab',0)<=st]; S=[s for s in S if not(st==2 and s.stil not in TEAM+('elektrode','blauweiss','lackwand','haut') and any(np.linalg.norm((s.P.reshape(-1,3).min(0)+s.P.reshape(-1,3).max(0))/2-(x,y,z_))<R and np.ptp(s.P.reshape(-1,3),axis=0).max()<R*2.2 for x,y,z_,R in B.verlust))]; return (S+(B.schutt if st==2 else []),verfall(B,len(B.S)) if st==2 else (lambda V:np.asarray(V,float)))
class Modell:
    def __init__(s,N): s.N=N; s.piv=[('ROOTTRANSFORM',np.zeros(3),(0,0,0,1),None)]; s.M=[]; s.H=[]; s.nr={'ROOTTRANSFORM':0}; assert len(N)<=15,N
    def kn(s,k,p,q=(0,0,0,1),e='ROOTTRANSFORM'): assert len(k)<=15 and k not in s.nr,k; s.nr[k]=len(s.piv); s.piv.append((k,c(p,float),tuple(q),e))
    def netz(s,name,kn,D,mat,tex,bi=None,**k):
        V,No,U,F=D
        if len(F)>TEIL:      # ueber 65535 Eckverweise bricht das Spiel ab
            for j in range(0,len(F),TEIL): q,f=np.unique(F[j:j+TEIL],return_inverse=True); kk=dict(k); kk.update({'colors':c(k['colors'])[q]} if k.get('colors') is not None else {}); s.netz(name+(str(j//TEIL+1) if j else ''),kn,(V[q],No[q],U[q],f.reshape(-1,3)),mat,tex,bi,**kk)
            return
        i=s.nr[kn]; _,p,q,_e=s.piv[i]; R=rm(q); V=bi(V) if bi else c(V,float); p=bi(p[None])[0] if bi and i>1 else p; V=(V-p)@R; No=No@R; U=U*(1,-1)+(0,1); assert len(V)<65536 and np.isfinite(V).all() and np.isfinite(No).all() and np.isfinite(U).all(),(s.N,name)
        k['colors']=[tuple(x) for x in k['colors'].tolist()] if k.get('colors') is not None else None; s.M.append(w.mesh(s.N,name,V.tolist(),No.tolist(),U.tolist(),[tuple(t) for t in F.tolist()],w.vertex_material(mat),texture=tex,**k)); s.H.append((i,f'{s.N}.{name}'))
    def pivots(s,bi=None):
        L=[]; o=lambda j:bi(s.piv[j][1][None])[0] if bi and j>1 else s.piv[j][1]
        for j,(k,p,q,e) in enumerate(s.piv):
            if e is None: L.append((k,-1,(0,0,0),(0,0,0,1))); continue
            i=s.nr[e]; Q=s.piv[i][2]; L.append((k,i,tuple(float(x) for x in rm(Q).T@(o(j)-o(i))),tuple(float(x) for x in qm((-Q[0],-Q[1],-Q[2],Q[3]),q))))
        return L
    def datei(s,bi=None): return {f'Art/W3D/{s.N}.W3D':w.write([w.hierarchy(s.N,s.pivots(bi))]+s.M+[w.hlod(s.N,s.N,s.H)])}
    def bewegung(s,N,bilder,k):
        C={'Q':w.ANIM_CHANNEL_Q,'X':w.ANIM_CHANNEL_X,'Y':w.ANIM_CHANNEL_Y,'Z':w.ANIM_CHANNEL_Z}; assert len(N)<=15; return {f'Art/W3D/{N}.W3D':w.write([w.hierarchy(N,s.pivots()),w.animation(N,N,bilder,30,[(s.nr[a],C[c_],[tuple(float(y) for y in x) if c_=='Q' else float(x) for x in W]) for a,v in k.items() for c_,W in v])])}
def rm(q): x,y,z,s=q; return c([[1-2*(y*y+z*z),2*(x*y-z*s),2*(x*z+y*s)],[2*(x*y+z*s),1-2*(x*x+z*z),2*(y*z-x*s)],[2*(x*z-y*s),2*(y*z+x*s),1-2*(x*x+y*y)]])
def qm(a,b): x,y,z,s=a; X,Y,Z_,S=b; return (s*X+x*S+y*Z_-z*Y,s*Y-x*Z_+y*S+z*X,s*Z_+x*Y-y*X+z*S,s*S-x*X-y*Y-z*Z_)
def fuelle(m,S,tex,ftex,bi=None):
    flach=lambda q:q.knochen=='CHASSIS' and np.ptp(q.P[...,2])<.05 and q.P[...,2].max()<.8
    for kn in dict.fromkeys(s.knochen for s in S):
        A=[s for s in S if s.knochen==kn]; b=[s for s in A if flach(s) and s.stil not in TEAM]; a=[s for s in A if not flach(s) and s.stil not in TEAM]; t=[s for s in A if s.stil in TEAM]
        if a: m.netz('BAU' if kn=='CHASSIS' else kn,kn,netz(a),'blech',tex,bi,attrs=w.MESH_FLAG_CAST_SHADOW)
        if b: m.netz('BODEN',kn,netz(b),'boden',tex,bi)
        if t: m.netz('HOUSECOLOR%02d'%(1+sum('HOUSECOLOR' in h[1] for h in m.H)),kn,netz(t),'farbe',ftex,bi)
def additiv(m,name,kn,g,tex='JDBGLUT.tga',bi=None): V,U,F,C=g.daten(); m.netz(name,kn,(V,np.tile((0,0,1.),(len(V),1)),U,F),'glut',tex,bi,shader=w.SHADER_ADDITIVE,attrs=w.MESH_FLAG_TWO_SIDED,colors=np.c_[np.clip(C,0,255),np.full(len(C),255)])
def nacht(N,B):
    """Lichthoefe am Boden, helle Gitterfenster"""
    m=Modell(N); m.kn('CHASSIS',(0,0,0)); g=Glut()
    for x,y,z,R in B.licht: g.schein((x,y,z+.18+.3*(z<1)),R*1.3,(130,185,255),.62,flach=True)
    for p,o,b,z,h in B.wandlicht:
        o=c((*o,0.)); t=c((-o[1],o[0],0)); p=c((p[0],p[1],0.)); q=[p-t*b/2+(0,0,z+h*.26),p+t*b/2+(0,0,z+h*.26),p+t*b/2+(0,0,z+h*.80),p-t*b/2+(0,0,z+h*.80)]; g.flaeche(q,(255,190,110),.42); f=p+o*3.0+(0,0,z+.25)
        if z<4: g.feld([f-t*b*.9-o*2.6,f+t*b*.9-o*2.6,f+t*b*.9+o*2.6,f-t*b*.9+o*2.6],[(.51,.01),(.99,.01),(.99,.99),(.51,.99)],(120,86,48))
    if g.V: additiv(m,'LICHT','CHASSIS',g)
    return m.datei()
def bau(n):
    t0=time.time(); P={}; N0='JDB'+n; B=BAU[n](); G=1024 if n in KLEIN else 2048; TS=[s for T in B.teile.values() for s in T['S']]; Bt={}; alle=B.S+B.schutt+TS; koerper=[s for s in alle if s.stil not in TEAM]; farbe=[s for s in alle if s.stil in TEAM]; seed=NAMEN.index(n)+21
    for s,(sd,sn) in {'':(0,0),'D':(.85,0),'S':(0,1),'DS':(.85,1),'E':(1.2,0),'ES':(1.2,1)}.items(): X,D=mischen(koerper,G,seed,B.schatten,sd,sn); P[f'Art/Textures/{N0}{"_"+s if s else ""}.dds']=dds(X if s in('','D') else halb(X))
    P[f'Art/Textures/{N0}g.tga']=tga(mischen(farbe,256,seed+50,())[0]); print(n,'%.1f Punkte je Einheit'%D,'%.0f s'%(time.time()-t0),flush=True)
    for z in ZUST:
        e='_'+z if z else ''; tex=N0+e+'.tga'; S,bi=stuecke(B,z); bi=bi if 'E' in z else None; m=Modell(N0+e); m.kn('CHASSIS',(0,0,0))
        for k,(p,q,el) in B.kn.items(): m.kn(k,p,q,el)
        for i,(g,kn) in enumerate(B.glut): m.kn('GLUT%02d'%(i+1),c(g.V).mean(0),e=kn)
        fuelle(m,S,tex,N0+'g.tga',bi)
        if 'E' not in z: [additiv(m,'GLUT%02d'%(i+1),'GLUT%02d'%(i+1),g) for i,(g,_) in enumerate(B.glut)]
        P.update(m.datei(bi))
        if not z: [P.update(m.bewegung(f'{N0}_{a}',b,k)) for a,(b,k) in B.anim.items()]
        for t,T in B.teile.items():
            if 'E' in z: continue
            m=Modell(f'{N0}_{t}{e}'); m.kn('CHASSIS',(0,0,0)); [m.kn(k,p,e='CHASSIS') for k,p in T['kn'].items()]; fuelle(m,T['S'],tex,N0+'g.tga'); P.update(m.datei())
            if not z: [P.update(m.bewegung(f'{N0}_{t}_{a}',b,k)) for a,(b,k) in T['anim'].items()]
    P.update(nacht(N0+'_N',B)); os.makedirs(ARB,exist_ok=True); pickle.dump(P,open(f'{ARB}/{N0}.p','wb')); print(N0,'%.1f MB'%(sum(map(len,P.values()))/1e6),len(P),'%.0f s'%(time.time()-t0),flush=True)
# ---------------------------------------------------------------- Symbole
FB,FH=256,204
def nachthimmel(b,h,seed=3,hell=1.):
    """Gewitterhimmel ueber Bergen"""
    r=np.random.default_rng(seed); y=np.linspace(0,1,h)[:,None]; q=rauschen(r,h,b,b/3,5); I=c((16,22,48.))*(1-y[...,None])+c((64,92,150.))*y[...,None]; I=np.broadcast_to(I,(h,b,3)).copy(); I+=(np.clip((q-.45)*3,0,1)*(1-y*.8))[...,None]*c((66,84,128)); x=np.arange(b)/b; yy=np.mgrid[:h,:b][0]
    for t,s in((.62,.55),(.74,.34),(.86,.18)): k=sum(r.uniform(.03,.10)*np.maximum(0,1-np.abs(x-r.uniform(0,1))/r.uniform(.10,.25)) for _ in range(7)); m=yy>h*(t-k[None]); I[m]=c((44,60,104))*s*1.3
    return I*hell
def strahl(I,P,b,f=(150,205,255),st=1.):
    """leuchtender Linienzug in ein Bild"""
    H,B=I.shape[:2]; yy,xx=np.mgrid[:H,:B]; d=np.full((H,B),1e9)
    for (x0,y0),(x1,y1) in zip(P,P[1:]): L=max(1e-6,(x1-x0)**2+(y1-y0)**2); t=np.clip(((xx-x0)*(x1-x0)+(yy-y0)*(y1-y0))/L,0,1); d=np.minimum(d,np.hypot(xx-x0-t*(x1-x0),yy-y0-t*(y1-y0)))
    I+=st*(np.exp(-(d/b)**2)[...,None]*c((255,255,255.))+(.75*np.exp(-d/(b*3.4)))[...,None]*c(f,float)); return I
def zacken(p,q,n,breit,seed): r=np.random.default_rng(seed); p,q=c(p,float),c(q,float); e=c((-(q-p)[1],(q-p)[0]))/np.linalg.norm(q-p); return [p]+[p+(q-p)*i/n+e*r.normal(0,breit) for i in range(1,n)]+[q]
def fleck(I,x,y,r,f,st=1.,quer=1.): yy,xx=np.mgrid[:I.shape[0],:I.shape[1]]; I+=(st*np.clip(1-np.hypot((xx-x)/quer,yy-y)/r,0,1)**2)[...,None]*c(f,float); return I
def bild3(S,glut=(),seed=5,G=1024,hell=1.,**k):
    a=[s for s in S if s.stil not in TEAM]; t=[s for s in S if s.stil in TEAM]; X,_=mischen(a,G,5,k.pop('schatten',())); N=[(*netz(a),X,(1.12,1.12,1.16))]
    if t: Y,_=mischen(t,256,6,()); N.append((*netz(t),Y,(.95,.22,.16)))
    return vorschau(N,[g.daten() for g in glut if g.V],B=FB*2,H=FH*2,s=1,himmel=nachthimmel(FB*2,FH*2,seed,hell),**k).astype(float)
def bericht(I): I=I.reshape(FH,2,FB,2,3).mean((1,3)); y,x=np.mgrid[-1:1:FH*1j,-1:1:FB*1j]; return np.clip(I*(1.08-.26*(x*x+y*y))[...,None],0,255)
def symbol(n):
    if n in NAMEN: B=BAU[n](); I=bild3(B.S+[s for T in B.teile.values() for s in T['S']],[g for g,_ in B.glut],seed=NAMEN.index(n)+2,G=2048 if n not in KLEIN else 1024,schatten=B.schatten,winkel=-36,neig=27 if n!='WOLK' else 38,zoom=1.0 if n in('MAST','SAEUL','BLITZ') else 1.10)
    elif n=='ISOLATOR':
        S=[dreh((0,0,0),(0,0,1),[(-.4,3.2),(.6,3.2),(1.,2.2)],'gold',32)]; pr=[(0,1.5)]
        for i in range(5): z=.6+i*2.; pr+=[(z,1.5),(z+.3,4.4-.32*i),(z+.75,4.5-.32*i),(z+1.3,1.9)]
        S+=[dreh((0,0,.6),(0,0,1),pr+[(11,1.4)],'blauweiss',36,g=2.6),dreh((0,0,11.6),(0,0,1),[(0,1.9),(1.2,1.9),(1.6,1.0)],'kupfer',24)]+kugel((0,0,14),1.3,'elektrode',20); g=Glut(); g.blitz((2.6,-2.6,1),(.9,-.9,14),.5,.14,10,6); g.blitz((2.7,2.2,1.2),(.6,.9,14),.4,.16,10,9); g.schein((0,0,14),5,st=.9); I=bild3(S,[g],11,winkel=-30,neig=14,zoom=.94)
    elif n=='BLITZSCHLAG':
        I=nachthimmel(FB*2,FH*2,7,1.15); I[330:]=I[330:]*.4+c((30,34,46))*.6; fleck(I,270,345,170,(150,200,255),1.1,1.7); P=zacken((210,30),(270,345),9,17,4); strahl(I,P,4.2); strahl(I,zacken(P[4],(120,250),5,9,5),1.8,st=.8); strahl(I,zacken(P[5],(400,230),5,10,8),1.8,st=.8); fleck(I,210,20,150,(170,190,230),.7,2.); fleck(I,270,345,50,(255,255,255),1.2,1.6)
        r=np.random.default_rng(3); yy,xx=np.mgrid[:FH*2,:FB*2]
        for _ in range(26): a=r.uniform(-2.9,-.2); L=r.uniform(30,95); x,y=270+math.cos(a)*L*1.2,345+math.sin(a)*L*.8; I[np.hypot(xx-x,yy-y)<r.uniform(2,6)]=c((24,24,32))
    elif n=='MASTABWURF':
        B=MAST(); S=[s for s in B.S if s.stil!='stein'or 1]; f=neck(16,16); G_=[]
        for i in range(16): S+=[Stueck([[(16*math.sin(t)*math.cos(a)*(1+.05*(q==.5)),16*math.sin(t)*math.sin(a)*(1+.05*(q==.5)),78+13*math.cos(t)-(0 if t<1.5 else 1.2*(q==.5))) for q,a in((0,2*math.pi*i/16),(.5,2*math.pi*(i+.5)/16),(1,2*math.pi*(i+1)/16))] for t in(.05,.4,.8,1.2,1.57)],'team' if i%2 else 'werkstein',(0,0,76))]
        for i in range(0,16,2): a=2*math.pi*i/16; S+=rohr((0,0,47),(16*math.cos(a),16*math.sin(a),78),.14,'werkstein',4,enden=False)
        g=Glut(); g.schein((0,0,46),6,st=.5); I=bild3(S,[g],13,winkel=-28,neig=8,zoom=1.0); strahl(I,zacken((470,0),(430,230),7,10,2),1.6,st=.6)
    elif n=='UEBERSPANNUNG':
        B=MAST(); S=[]; g=Glut(); O=((-26,-14,0),(0,0,0),(26,14,0)); K_=[]
        for i,o in enumerate(O): S+=kopie(B.S,o,0); g.schein(c(o)+(0,0,33),13,st=.8); g.schein(c(o)+(0,0,46),8,st=.8); K_.append([c(o)+(0,v*6.1,33.4) for v in(1,-1)])
        for a,b in zip(K_,K_[1:]):
            for i in(0,1): S+=kabel(a[i],b[i],3,.3); p=[a[i]+(b[i]-a[i])*t-(0,0,12*t*(1-t)) for t in np.linspace(0,1,7)]; [g.blitz(u,v,1.9,.22,4,i*9+j) for j,(u,v) in enumerate(zip(p,p[1:]))]
        I=bild3(S,[g],17,hell=.8,winkel=-60,neig=12,zoom=1.0)
    elif n=='HIMMELSSAEULE':
        I=nachthimmel(FB*2,FH*2,21,.9); yy,xx=np.mgrid[:FH*2,:FB*2]; u,v=(xx-256)/250,(yy-78)/74; r=np.hypot(u,v); a=np.arctan2(v,u); q=rauschen(np.random.default_rng(2),FH*2,FB*2,60,4); sp=.5+.5*np.sin(a*3+np.log(r+.12)*6.5+q*3); m=np.clip(1.25-r,0,1)**.7; C=(c((34,44,82))*(1-sp[...,None])+c((150,170,214))*sp[...,None])*(.55+.7*q[...,None]); I=I*(1-m[...,None])+C*m[...,None]; fleck(I,256,80,60,(170,205,255),.7,1.8); I[352:]=I[352:]*.4+c((26,30,42))*.6; fleck(I,256,358,170,(110,165,255),.7,1.9)
        for i,(b,st) in enumerate(((6,1.),(2.2,.55),(1.8,.5),(1.4,.45))): strahl(I,zacken((256+(i-1.5)*8*(i>0),84),(256+(i-1.5)*20*(i>0),358),11,(17,30,36,42)[i],i+31),b,st=st)
        fleck(I,256,358,46,(255,255,255),.9,2.2)
    print('Symbol',n,flush=True); return bericht(I)
SYM=NAMEN+('ISOLATOR','BLITZSCHLAG','MASTABWURF','UEBERSPANNUNG','HIMMELSSAEULE')
# ---------------------------------------------------------------- Pruefung der fertigen .big
def pruefe(L):
    D={}
    for p in L:
        d=open(p,'rb').read(); n=struct.unpack('>I',d[8:12])[0]; o=16
        for _ in range(n): a,g=struct.unpack('>II',d[o:o+8]); e=d.index(b'\0',o+8); D[d[o+8:e].decode()]=d[a:a+g]; o=e+1
    tex={k.split('\\')[-1].rsplit('.',1)[0].lower() for k in D if 'Textures' in k}; print(len(D),'Dateien'); schlecht=0
    for k,b in sorted(D.items()):
        if not k.endswith('.W3D'): continue
        n=k.split('\\')[-1][:-4]; T=0; mn,mx=np.full(3,1e9),np.full(3,-1e9); piv=[]; an=''; M=0; ge=[]; hl=None
        for q in w.parse(b):
            if q.type==w.HIERARCHY: piv=w.pivots(q.first(w.PIVOTS)); W=[]; [W.append((c(x['t']),x['q']) if x['parent']<0 else (W[x['parent']][0]+rm(W[x['parent']][1])@c(x['t']),qm(W[x['parent']][1],x['q']))) for x in piv]
            if q.type==w.HLOD: hl=q
            if q.type==w.ANIMATION: h=q.children[0].data; an=f'Animation {struct.unpack_from("<II",h,36)}'
        nr={}
        if hl:
            for s in hl.first(w.HLOD_LOD_ARRAY).find(w.HLOD_SUB_OBJECT): nr[w.cstr(s.data[4:36])]=struct.unpack_from('<I',s.data)[0]
        for q in w.parse(b):
            if q.type==w.MESH:
                h=w.mesh_header(q.first(w.MESH_HEADER3)); M+=1; T+=h['tris']; V=np.frombuffer(q.first(w.VERTICES).data,'<f4').reshape(-1,3); i=nr[f"{h['container']}.{h['mesh']}"]; V=V@rm(W[i][1]).T+W[i][0]
                if h['mesh'][:4]!='GLUT' and h['mesh']!='LICHT': mn,mx=np.minimum(mn,V.min(0)),np.maximum(mx,V.max(0))
                ok=np.isfinite(V).all() and h['tris']<=TEIL and h['verts']<65536; t=[w.cstr(x.first(w.TEXTURE_NAME).data).rsplit('.',1)[0].lower() for x in q.first(w.TEXTURES).find(w.TEXTURE)]
                if not ok or any(x not in tex for x in t): schlecht+=1; print('FEHLER',n,h['mesh'],t,ok)
        K_=[(x['name'],tuple(float(v) for v in W[i][0].round(1))) for i,x in enumerate(piv) if x['name'] not in('ROOTTRANSFORM','CHASSIS')]
        print(n,f'{M} Netze {T} Dreiecke',('x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f'%(mn[0],mx[0],mn[1],mx[1],mn[2],mx[2]) if mx[0]>-1e8 else ''),an,K_ if re.fullmatch(r'JDB[A-Z]+(_T\d)?',n) else len(K_))
    print('fehlerhaft:',schlecht)
if __name__=='__main__':
    sys.dont_write_bytecode=True; a,*L=sys.argv[1:]; os.makedirs(ARB,exist_ok=True)
    if a=='bau': [bau(n) for n in L]
    if a=='symbole':
        for n in L or SYM: np.save(f'{ARB}/sym_{n}.npy',symbol(n).astype(np.uint8))
        if all(os.path.exists(f'{ARB}/sym_{n}.npy') for n in SYM):
            I=np.zeros((512,2048,3),np.uint8)
            for i,n in enumerate(SYM): y,x=i//8*FH,i%8*FB; I[y:y+FH,x:x+FB]=np.load(f'{ARB}/sym_{n}.npy')
            pickle.dump({'Art/Textures/DonnerBautenSYMB.tga':tga(I),'Art/Textures/JDBGLUT.tga':tga(GB)},open(ARB+'/SYMBOLE.p','wb')); write_png(BILD+'DonnerBauten_symbole.png',np.ascontiguousarray(I[:FH*2]))
    if a=='pack':
        Q=[(sum(map(len,P.values())),d,P) for d in sorted(os.listdir(ARB)) if d.endswith('.p') for P in [pickle.load(open(f'{ARB}/{d}','rb'))]]; ges=sum(q[0] for q in Q); n=math.ceil(ges/118e6); T=[{} for _ in range(n)]; g=[0]*n
        for s,d,P in sorted(Q,key=lambda q:-q[0]): i=g.index(min(g)); T[i].update(P); g[i]+=s
        for i,P in enumerate(T): big(P,f'{ZIEL}DonnerBauten{i+1 if i else ""}.big')
    if a=='pruefe': pruefe([ZIEL+d for d in sorted(os.listdir(ZIEL)) if d.startswith('DonnerBauten')])
    if a=='bilder':
        for n in L:
            B=BAU[n](); G=1024 if n in KLEIN else 2048; I=[]
            for (w_,ne,zo) in((-38,42,1.),(35,24,1.)): I.append(zeig(BAU[n](),G,w_,ne,zo,b=900,h=680))
            J=[zeig(BAU[n](),1024,-38,42,1.,b=600,h=453,zust=z) for z in('D','E','DS')]; write_png(BILD+f'DonnerBauten_{n}.png',np.ascontiguousarray(np.concatenate([np.concatenate(I,1),np.concatenate(J,1)])))
