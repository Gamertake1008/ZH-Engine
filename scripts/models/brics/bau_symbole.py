"""Knopfbilder: Blatt BricsBautenSYMB.tga (2048x512), Felder 256x204, acht je Reihe. Hintergrund der ganzen Familie: staubige Weite im warmen Abendlicht"""
from bau_aus import *
FB,FH,SS=256,204,2; W_,H_=FB*SS,FH*SS; REIHE=['JBBHQ','JBBKRAFT','JBBNACH','JBBKAS']; REIHE2=['JBBWERK','JBBTURM','JBBFLAK','JBBFLAKR','JBBFLUG']
def himmel(seed=1,horizont=.46):
    """Abendhimmel mit tiefer Sonne, Tafelberge im Dunst, davor staubige Ebene"""
    r=np.random.default_rng(seed); y=np.linspace(0,1,H_)[:,None]; yy,xx=np.mgrid[:H_,:W_]; t=np.clip(y/horizont,0,1)[...,None]; I=A_((92,84,96))*(1-t)**1.4+A_((244,186,112))*(1-(1-t)**1.4); I=np.broadcast_to(I,(H_,W_,3)).copy()
    n=rau(r,H_,W_,26,190,5)[...,None]; I=I*(.86+.28*n)+A_((60,34,14))*stufe(n,.52,.75)*(1-t); sx,sy=W_*r.uniform(.70,.86),H_*horizont*.80; d=np.hypot(xx-sx,yy-sy); I+=(np.exp(-(d/(W_*.16))**2)*.55)[...,None]*A_((255,190,110)); I=np.where((d<W_*.030)[...,None],A_((255,236,190)),I)
    for q,(h,f) in enumerate(((.10,(196,146,104)),(.06,(164,118,84)))):          # Tafelberge
        k=np.zeros(W_)
        for _ in range(4): m,b=r.uniform(0,W_),r.uniform(.05,.13)*W_; k=np.maximum(k,h*H_*r.uniform(.5,1)*np.clip((b-np.abs(np.arange(W_)-m))/(b*.35),0,1))
        k+=rau(r,1,W_,4,22,3)[0]*5; M=(yy>horizont*H_-k[None]-2)&(yy<=horizont*H_+2); I[M]=(A_(f)*(.9+.2*n))[M]
    b=yy>horizont*H_; p=np.clip((yy/H_-horizont)/(1-horizont),0,1)[...,None]; g=rau(r,H_,W_,16,120,5)[...,None]; G=(A_((206,160,108))*(1-p)+A_((136,108,74))*p)*(.72+.5*g); I=np.where(b[...,None],G,I); du=np.exp(-((yy/H_-horizont)/.05)**2)[...,None]*.55; return I*(1-du)+A_((232,184,126))*du
def tor2_():
    """geschlossenes Tor des Panzerwerks fuer das Symbol"""
    import bau_werktor; a,_,t=teilen(bau_werktor.bau().S); X,Y=Atlas(a,1024).malen(91).blatt(),farbbild(Atlas(t,128).malen(92).blatt()); return [(*netz(a),X,(1.12,1.03,.90)),(*netz(t),Y,(.80,.16,.12))]
def feld(n):
    if n=='JBBFLAKR': import bau_flak; B=bau_flak.radar(); a,_,t=teilen(B.S); At=[Atlas(a,1024).malen(91),None,Atlas(t,256).malen(92)]; S=stellung(B,B.zustand('H'),0)
    else: B,At=(lambda B:(B,blaetter(B,n,2048,1024,256)))(baue(n)); S=stellung(B,B.zustand('H'),0)
    N=[(*netz(T),farbbild(at.blatt()) if i==2 else at.blatt(),(.80,.16,.12) if i==2 else (1.12,1.03,.90)) for i,(at,T) in enumerate(zip(At,teilen(S))) if T]+(tor2_() if n=='JBBWERK' else []); K_=dict(B=W_,H=H_,winkel=-45,neig=27,zoom=1.06,licht=(.55,-.50,.50)); K_.update(dict(zoom=1.9,mitte=(-7.1,10.4,13.6),winkel=-30) if n=='JBBFLAKR' else {}); m=vorschau(N,himmel=np.full((H_,W_,3),(255,0,255.)),ss=1,**{**K_})
    I=vorschau(N,himmel=himmel((REIHE+REIHE2).index(n)+3),**K_).astype(float); y,x=np.mgrid[-1:1:H_*1j,-1:1:W_*1j]; I=np.clip(I*(1.08-.26*(x*x+y*y))[...,None],0,255).reshape(FH,SS,FB,SS,3).mean((1,3)); e=3; I[:e]*=.4; I[-e:]*=.4; I[:,:e]*=.4; I[:,-e:]*=.4; return I
def blatt_(nur_=(),zwei=False):
    I=np.zeros((512,2048,3),np.uint8); p=ARB+('/symb2.npy' if zwei else '/symb.npy'); paket=PAKET2 if zwei else PAKET
    if nur_ and os.path.exists(p): I=np.load(p)
    for i,n in enumerate(REIHE2 if zwei else REIHE):
        if nur_ and n not in nur_: continue
        I[i//8*FH:(i//8+1)*FH,i%8*FB:(i%8+1)*FB]=feld(n); print('Symbol',n,flush=True)
    np.save(p,I); pickle.dump({f'Art/Textures/{paket}SYMB.tga':tga(I)},open(ARB+('/SYMBOLE2.p' if zwei else '/SYMBOLE.p'),'wb')); write_png(f'{BILD}/{paket}_symbole.png',np.ascontiguousarray(I[:FH,:FB*(5 if zwei else 4)]))
