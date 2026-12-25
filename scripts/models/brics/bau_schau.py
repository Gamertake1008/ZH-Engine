"""Bilder direkt aus der fertigen BricsBauten.big (echte Netze, UV und DXT1-Texturen):  python bau_schau.py alle | nah [NAME ...]"""
from bau_aus import *
def lade(paket=PAKET):
    d=open(f'{ZIEL}/{paket}.big','rb').read(); D={}; o=16
    for _ in range(struct.unpack('>I',d[8:12])[0]): a,s=struct.unpack('>II',d[o:o+8]); e=d.index(b'\0',o+8); D[d[o+8:e].decode().split('\\')[-1].upper()]=d[a:a+s]; o=e+1
    return D
def tex(D,n):
    n=n.rsplit('.',1)[0].upper()
    if n+'.TGA' in D: b=D[n+'.TGA']; W,H=struct.unpack('<HH',b[12:16]); return np.frombuffer(b,np.uint8,W*H*3,18).reshape(H,W,3)[::-1,:,::-1]
    b=D[n+'.DDS']; g=struct.unpack_from('<I',b,12)[0]; q=np.frombuffer(b,np.dtype([('a','<u2'),('b','<u2'),('i','<u4')]),(g//4)**2,128)
    f=lambda c:np.stack([(c>>11)*255/31,(c>>5&63)*255/63,(c&31)*255/31],1); A,B=f(q['a'].astype(int)),f(q['b'].astype(int)); v=(q['a']>q['b'])[:,None]; P=np.stack([A,B,np.where(v,(2*A+B)/3,(A+B)/2),np.where(v,(A+2*B)/3,0)],1)
    i=(q['i'][:,None]>>(2*np.arange(16,dtype='u4')))&3; X=P[np.arange(len(q))[:,None],i].reshape(g//4,g//4,4,4,3); return X.transpose(0,2,1,3,4).reshape(g,g,3).astype(np.uint8)
def modell(D,n,weg=(0,0,0),farbe=BLAU,bild_=None,lauf='A'):
    """bild_: Haltung aus der echten Bewegungsdatei <Name>_A"""
    L=w.parse(D[n+'.W3D']); ab=[]; R=[]; N=[]; K={}
    if bild_ is not None:
        an=next(c for c in w.parse(D[n.split('_')[0]+f'_{lauf}.W3D']) if c.type==w.ANIMATION)
        for c in an.children[1:]: a,e,k,art,p,_=struct.unpack_from('<6H',c.data); K.setdefault(p,{})[art]=np.frombuffer(c.data,'<f4',(e-a+1)*k,12).reshape(-1,k)[bild_].astype(float)
    for i,q in enumerate(w.pivots(next(c for c in L if c.type==w.HIERARCHY).first(w.PIVOTS))):
        k=K.get(i,{}); v=A_(q['t'],float)+[k.get(a,(0,))[0] for a in(w.ANIM_CHANNEL_X,w.ANIM_CHANNEL_Y,w.ANIM_CHANNEL_Z)]; r=RM(k[w.ANIM_CHANNEL_Q]) if w.ANIM_CHANNEL_Q in k else np.eye(3); e=q['parent']; ab.append(v if e<0 else R[e]@v+ab[e]); R.append(r if e<0 else R[e]@r)
    hl=next(c for c in L if c.type==w.HLOD); nr={w.cstr(s.data[4:36]):struct.unpack_from('<I',s.data)[0] for s in hl.first(w.HLOD_LOD_ARRAY).find(w.HLOD_SUB_OBJECT)}
    for c in L:
        if c.type!=w.MESH: continue
        h=w.mesh_header(c.first(w.MESH_HEADER3)); f=lambda i,t,k:np.frombuffer(c.first(i).data,t).reshape(-1,k).astype(float); j=nr[n+'.'+h['mesh']]; V=f(w.VERTICES,'<f4',3)@R[j].T+ab[j]+weg; T=np.frombuffer(c.first(w.TRIANGLES).data,'<u4').reshape(-1,8)[:,:3].astype(int)
        U=np.frombuffer(c.first(w.MATERIAL_PASS).first(w.TEXTURE_STAGE).first(w.STAGE_TEXCOORDS).data,'<f4').reshape(-1,2)*(1,-1)+(0,1); N.append((V,f(w.VERTEX_NORMALS,'<f4',3)@R[j].T,U,T,tex(D,w.cstr(c.first(w.TEXTURES).children[0].first(w.TEXTURE_NAME).data)),farbe if h['mesh'].startswith('HOUSE') else (1,1,1)))
    return N
def sand(N,e=320.):
    """Wuestenboden unter die Szene"""
    r=np.random.default_rng(4); S=np.clip(A_((150,130,96))*(.84+.3*rau(r,1024,1024,40,200,5)[...,None])*(.92+.16*rau(r,1024,1024,3,20,3)[...,None]),0,255).astype(np.uint8); return N+[(A_([(-e,-e,-.05),(e,-e,-.05),(e,e,-.05),(-e,e,-.05)],float),A_([(0,0,1.)]*4),A_([(0,0),(1,0),(1,1),(0,1)],float),A_([(0,1,2),(0,2,3)]),S,(1,1,1))]
def zielen(D,n,weg,dreh,neig,farbe=BLAU):
    """Turm mit gedrehtem TURRET und geneigtem TURRETEL (Grad), so wie das Spiel zielt; ohne die versteckten Muendungsfeuer"""
    L=w.parse(D[n+'.W3D']); pv=w.pivots(next(c for c in L if c.type==w.HIERARCHY).first(w.PIVOTS)); ab=[]
    for q in pv: ab.append(A_(q['t'],float)+(ab[q['parent']] if q['parent']>=0 else 0))
    nm=[q['name'] for q in pv]; a,b=nm.index('TURRET'),nm.index('TURRETEL'); unter=lambda i,k:i==k or (pv[i]['parent']>=0 and unter(pv[i]['parent'],k))
    hl=next(c for c in L if c.type==w.HLOD); O=[]; V=modell(D,n,(0,0,0),farbe); N_=[w.mesh_header(c.first(w.MESH_HEADER3))['mesh'] for c in L if c.type==w.MESH]; nr={w.cstr(s.data[4:36]):struct.unpack_from('<I',s.data)[0] for s in hl.first(w.HLOD_LOD_ARRAY).find(w.HLOD_SUB_OBJECT)}
    for m,q in zip(N_,V):
        if m.startswith('MUZZLEFX'): continue
        P,N=q[0],q[1]; j=nr[n+'.'+m]
        if unter(j,b): R=dm(0,-neig); P=(P-ab[b])@R.T+ab[b]; N=N@R.T
        if unter(j,a): R=dm(dreh); P=(P-ab[a])@R.T+ab[a]; N=N@R.T
        O.append((P+A_(weg,float),N,*q[2:]))
    return O
def zwei(arten):
    """Bilder zum zweiten Paket (BricsBauten2): alle gross tor schaden schnee"""
    D=lade(PAKET2); D['EXTNKMZL01.TGA']=D['JBBTURMG.TGA']; fz=lade('BricsFahrzeuge'); fz['EXTNKMZL01.TGA']=D['JBBTURMG.TGA']; pz=lambda x,y,z:[q for q in modell(fz,'JBVPANZ',(x,y,z)) if len(q[3])!=4]; wk=lambda z='',b=0,t=0,tb=None:modell(D,'JBBWERK'+z,bild_=b)+([] if 'E' in z else modell(D,'JBBWERKT'+z,bild_=t,lauf='AUF')); S=lambda name,*R:write_png(f'{BILD}/{PAKET2}_{name}.png',np.ascontiguousarray(np.concatenate([np.concatenate(r,1) for r in R])))
    if 'alle' in arten: S('alle',[vorschau(sand(wk()+zielen(D,'JBBTURM',(79,-2,0),0,0)+zielen(D,'JBBFLAK',(76,-48,0),0,12)),B=2000,H=1300,winkel=-48,neig=42,zoom=4.75,karte=6000,mitte=(17,-9,10.5))])
    if 'gross' in arten:
        S('JBBWERK',[vorschau(wk(b=0),B=1700,H=1200,winkel=-45,neig=36,zoom=1.0,karte=5000)]); S('JBBTURM',[vorschau(zielen(D,'JBBTURM',(0,0,0),a,e),B=1000,H=900,winkel=w_,neig=30,zoom=1.) for a,e,w_ in((0,0,-50),(25,14,130))]); S('JBBFLAK',[vorschau(zielen(D,'JBBFLAK',(0,0,0),0,15)+z_,B=1000,H=960,winkel=-62,neig=33,zoom=.95 if z_ else .95*q_,mitte=(0,0,8.6)) for q_ in(1.,) for z_ in([],modell(D,'JBBFLAKR',bild_=6))]); S('JBBFLAKR',[vorschau(modell(D,'JBBFLAK'+z)+(modell(D,'JBBFLAKR'+z,bild_=b) if b else []),B=700,H=760,winkel=150,neig=30,zoom=.86,mitte=(0.,0.,8.5)) for z,b in(('',0),('',45),('_D',45),('_E',45))])
    if 'tor' in arten or 'kran' in arten:
        K_=dict(B=900,H=720,winkel=-20,neig=20,karte=5000,zoom=2.2,mitte=(29.,13.,10.)); W=lambda t:wk(t=t); 'tor' in arten and S('JBBWERK_tor',[vorschau(W(t),**K_) for t in(0,20,44)],[vorschau(W(44)+pz(x,13.,.5),**K_) for x in(2.,24.,50.)])
        K_=dict(B=900,H=720,winkel=-62,neig=40,karte=5000,zoom=1.9,mitte=(2.,-24.,8.)); S('JBBWERK_kran',[vorschau(wk(b=b)+(pz(38.,-24.,.7) if b==370 else []),**K_) for b in(0,230,370)])
    if 'schaden' in arten:
        K_=dict(B=1200,H=900,winkel=-45,neig=38,karte=5000,zoom=1.); S('schaden',[vorschau(wk('_D'),**K_),vorschau(wk('_E'),**K_)],[np.concatenate([vorschau(zielen(D,n+z,(0,0,0),0,0),**{**K_,'B':600,'H':520}) for z in('_D','_E')],1) for n in('JBBTURM','JBBFLAK')])
    if 'schnee' in arten:
        K_=dict(B=1200,H=900,winkel=-45,neig=38,karte=5000,zoom=1.); S('schnee',[vorschau(wk('_S'),**K_),vorschau(wk('_ES'),**K_)],[np.concatenate([vorschau(zielen(D,n+z,(0,0,0),0,0),**{**K_,'B':600,'H':520}) for z in('_S','_DS')],1) for n in('JBBTURM','JBBFLAK')])
if __name__=='__main__':
    if sys.argv[1]=='zwei': zwei(sys.argv[2:]); sys.exit()
    D=lade()
    if sys.argv[1]=='alle':
        N=[q for n,x,y in(('JBBHQ',-52,52),('JBBKRAFT',52,48),('JBBNACH',-50,-50),('JBBKAS',46,-46)) for q in modell(D,n,(x,y,0))+(modell(D,'JBBHQT',(x,y,0)) if n=='JBBHQ' else [])]; r=np.random.default_rng(4); S=np.clip(A_((150,130,96))*(.84+.3*rau(r,1024,1024,40,200,5)[...,None])*(.92+.16*rau(r,1024,1024,3,20,3)[...,None]),0,255).astype(np.uint8); e=320.
        Q=[(-e,-e,-.05),(e,-e,-.05),(e,e,-.05),(-e,e,-.05)]; al=np.concatenate([q[0] for q in N]); N.append((A_(Q,float),A_([(0,0,1.)]*4),A_([(0,0),(1,0),(1,1),(0,1)],float),A_([(0,1,2),(0,2,3)]),S,(1,1,1)))
        write_png(f'{BILD}/{PAKET}_alle.png',np.ascontiguousarray(vorschau(N,B=2000,H=1400,winkel=-50,neig=43,zoom=3.3,karte=6000,mitte=(al.min(0)+al.max(0))/2)))
    elif sys.argv[1]=='zerstoert':   # vorn und hinten, dazu nah
        n=sys.argv[2]; q=modell(D,n+'_E'); I=[vorschau(q,B=1300,H=1000,winkel=a,neig=34) for a in(-45,135)]; write_png(f'{BILD}/{PAKET}_{n}_zerstoert.png',np.ascontiguousarray(np.concatenate(I,1))); q=modell(D,n+'_ES'); write_png(f'{ARB}/{n}_ES.png',np.ascontiguousarray(np.concatenate([vorschau(q,B=1000,H=760,winkel=a,neig=38) for a in(-45,15)],1)))
    elif sys.argv[1]=='tor':         # Tor zu, halb, offen, Panzer faehrt heraus
        Q=modell(D,'JBBHQ'); fz=lade('BricsFahrzeuge'); p=(29.,36.5,9.); K_=dict(B=1000,H=780,winkel=-22,neig=20,karte=5000); al=np.concatenate([q[0] for q in Q]); ze=2.1; pz=lambda x:modell(fz,'JBVBAU',(x,36.5,.5)); a=np.concatenate([q[0] for q in pz(0)]); print('Panzer',a.min(0).round(1),a.max(0).round(1))
        I=[vorschau(Q+modell(D,'JBBHQT',bild_=b,lauf='AUF')+z,zoom=ze,mitte=p,**K_) for b,z in((0,[]),(20,[]),(44,[]),(44,pz(3.)),(44,pz(24.)),(44,pz(50.)))]
        write_png(f'{BILD}/{PAKET}_JBBHQ_tor.png',np.ascontiguousarray(np.concatenate([np.concatenate(I[:3],1),np.concatenate(I[3:],1)])))
        write_png(f'{ARB}/tor2.png',np.ascontiguousarray(np.concatenate([vorschau(modell(D,'JBBHQ'+z)+(modell(D,'JBBHQT'+z,bild_=b,lauf='ZU') if z!='_E' else []),B=1000,H=760,zoom=1.) for z,b in(('_DS',0),('_D',44),('_E',0))])))
    elif sys.argv[1]=='lauf':       # lauf NAME Blick Neigung Zoom Bild Bild ...
        n,a,b,z,*F_=sys.argv[2:]; I=[vorschau(modell(D,n,bild_=int(q)),B=700,H=560,winkel=float(a),neig=float(b),zoom=float(z)) for q in F_]; I+=[I[0]*0]*(-len(I)%3); write_png(f'{ARB}/lauf_{n}.png',np.ascontiguousarray(np.concatenate([np.concatenate(I[i:i+3],1) for i in range(0,len(I),3)])))
    else:
        for n in sys.argv[2:] or BAUTEN: write_png(f'{BILD}/{PAKET}_{n}.png',np.ascontiguousarray(vorschau(modell(D,n)+(modell(D,'JBBHQT') if n=='JBBHQ' else []),B=1600,H=1150,winkel=dict(JBBHQ=-38,JBBKRAFT=-60).get(n,-42),neig=30,zoom=1.0)))
