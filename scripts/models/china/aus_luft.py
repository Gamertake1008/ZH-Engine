"""Schreibt Chinas Flugzeuge ins Spielformat: python aus_luft.py <Ziel.big>  (Modelle JCA..., Symbolbild JCASYMB.tga)"""
import sys,os,struct
from stil import *; from luft import fertig
import form; w=form.w
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','renderer','effecthd')); from ausgabe import dds,tga,big      # nur das Schreiben der Dateiformate
KURZ=dict(drache='JAG',donner='BOM',hornisse='DRO',wolf='HEL',libelle='KOP',himmelsstimme='LUFT',kunpeng='KANO',kranich='TRAN',sonne='NURF',pfeil='PFEI',marsch='MARS',bombe='BOMB',kapsel='KAPS')
MASS=dict(drache=.80,donner=.66,hornisse=.85,wolf=.88,libelle=1.15,himmelsstimme=1.15,kunpeng=.74,kranich=.95,sonne=.76,pfeil=.9,marsch=.8,bombe=.9)
MASS.update({'drache+P':.74,'drache+I':.85,'drache+N':.80,'donner+P':.66,'donner+I':.82,'donner+N':.60,'hornisse+P':1.1,'hornisse+I':.95,'hornisse+N':.95,'wolf+P':.90,'wolf+I':.95,'wolf+N':.95,'libelle+P':1.1,'libelle+I':1.05,'libelle+N':1.05})
GROSS=dict(donner=2048,himmelsstimme=2048,kunpeng=2048,hornisse=1024,libelle=512,pfeil=128,marsch=256,bombe=128,kapsel=128)
JE=('drache','donner','hornisse','wolf','libelle'); EIN=dict(himmelsstimme='C',kunpeng='P',kranich='I',sonne='N')
FLIEGER=[f'{n}+{f}' for f in 'CPIN' for n in JE]+[f'{n}+{f}' for n,f in EIN.items()]
SYMBOLE=FLIEGER                                     # Reihenfolge der Felder im Symbolbild
GESCHOSSE=['pfeil+C','marsch+C','marsch+P','bombe+I','bombe+N','kapsel+N']
def name(n): a,f=n.split('+'); return 'JCA'+KURZ[a]+('' if a in EIN or a in('pfeil','kapsel') else f)
def achse(n,k):
    """(Drehachse, Umdrehungen je Durchlauf)"""
    if n in('libelle+C','libelle+P'): return (0,0,1 if int(k[-1])%2 else -1),3
    return {'PROP01':((1,0,0),2),'ROTOR01':((0,0,1),2 if n[:7]=='libelle' else 1),'ROTOR02':((0,1,0),2),'ROTOR03':((0,0,-1),1)}[k]
def modell(n):
    a_,_=n.split('+'); N0=name(n); mg=MASS.get(n,MASS.get(a_,1.)); P={}
    for sch in (0,1) if n in FLIEGER else (0,):
        a,b,A,B,D,K=fertig(n,GROSS.get(a_,1024),sch); K={k:tuple(float(q)*mg for q in v) for k,v in K.items()}; N=N0+'_D'*sch
        piv=[('ROOTTRANSFORM',-1,(0,0,0),(0,0,0,1)),('CHASSIS',0,(0,0,0),(0,0,0,1)),('HOUSECOLOR01',1,(0,0,0),(0,0,0,1))]+[(k,1,v,(0,0,0,1)) for k,v in K.items()]; ix={p[0]:i for i,p in enumerate(piv)}; M=[]; H=[]
        def dazu(kn,S,mat,tex,schatten):
            z=kn if kn in ix else 'CHASSIS'; V,No,U,F=netz(S); U=U*(1,-1)+(0,1); V=V*mg-np.array(piv[ix[z]][2]); assert len(V)<65536 and np.isfinite(V).all() and np.isfinite(No).all(),n
            M.append(w.mesh(N,kn,V.tolist(),No.tolist(),U.tolist(),F,w.vertex_material(mat),texture=tex,**(dict(attrs=w.MESH_FLAG_CAST_SHADOW) if schatten else {}))); H.append((ix[z],f'{N}.{kn}'))
        for kn in dict.fromkeys(s.knochen for s in a): dazu(kn,[s for s in a if s.knochen==kn],'blech',N+'.tga',True)
        if b: dazu('HOUSECOLOR01',b,'farbe',N0+'g.tga',False)
        dr=[k for k in K if k[:4]=='PROP' or k[:5]=='ROTOR']; an=[]
        if dr:
            m=24; an=[w.animation(N,N,m,30,[(ix[k],w.ANIM_CHANNEL_Q,[tuple(math.sin(math.pi*i*achse(n,k)[1]/m)*q for q in achse(n,k)[0])+(math.cos(math.pi*i*achse(n,k)[1]/m),) for i in range(m)]) for k in dr])]
        P[f'Art/W3D/{N}.W3D']=w.write([w.hierarchy(N,piv)]+an+M+[w.hlod(N,N,H)]); P[f'Art/Textures/{N}.dds']=dds(np.clip(255*(A/255.)**.92*1.17,0,255))
        if b and not sch: x=B.astype(float); P[f'Art/Textures/{N0}g.tga']=tga(np.clip(x*255/max(1,np.percentile(x,99.5)),0,255).astype(np.uint8))
    print(n,flush=True); return P
F=(256,204)
def hinter(b,h,seed):
    """Morgenrot ueber Karstbergen im Dunst"""
    r=np.random.default_rng(seed); y=np.linspace(0,1,h)[:,None,None]; I=np.broadcast_to(c((92,30,32))*(1-y)+c((226,150,92))*y,(h,b,3)).copy(); yy,xx=np.mgrid[:h,:b]; q=np.hypot(xx-b*.76,yy-h*.34)/h; I+=(np.clip(1-q*1.5,0,1)[...,None]**2)*c((120,96,40)); I[q<.13]=c((246,206,120))
    for e,(t,f) in enumerate(((.62,(150,84,76)),(.74,(104,58,62)),(.88,(58,40,48)))):
        k=np.zeros(b)
        for _ in range(9): m=r.uniform(0,b); s=r.uniform(.03,.075)*b; k=np.maximum(k,r.uniform(.10,.30)*np.exp(-np.abs((np.arange(b)-m)/s)**2.6))
        M=yy>h*(t-k[None,:]); I[M]=I[M]*.25+c(f)*.75
    return I*(.92+.16*rauschen(r,h,b,16,3)[...,None])
def symbol(q):
    n,i=q; a,b,A,B,D,K=fertig(n,1024); a_=n.split('+')[0]; N=[(*netz(a),np.clip(255*(A/255.)**.88*1.28,0,255),(1,1,1)),(*netz(b),B,(.80,.12,.08))]; s=3; G=(255,0,255)
    V=vorschau(N,B=F[0]*s,H=F[1]*s,grund=G,winkel=dict(wolf=62,kranich=58,himmelsstimme=30,hornisse=48).get(a_,46),neig=dict(sonne=34,hornisse=30,drache=26).get(a_,21),zoom=1.12).astype(float); m=(V==np.array(G)).all(2); V[m]=hinter(F[0]*s,F[1]*s,'CPIN'.index(n[-1])+3)[m]; V=V.reshape(F[1],s,F[0],s,3).mean((1,3)); y,x=np.mgrid[-1:1:F[1]*1j,-1:1:F[0]*1j]; return np.clip(V*1.04*(1.04-.22*(x*x+y*y))[...,None],0,255)
def symbolbild(ex):
    I=np.zeros((1024,2048,3),np.uint8)
    for i,b in enumerate(ex.map(symbol,[(n,i) for i,n in enumerate(SYMBOLE)])): y,x=i//8*256,i%8*256; I[y:y+F[1],x:x+F[0]]=b
    return I
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor; from terrainhd import write_png; P={}
    with ProcessPoolExecutor(4) as ex:
        for q in ex.map(modell,FLIEGER+GESCHOSSE): P.update(q)
        I=symbolbild(ex)
    P['Art/Textures/JCASYMB.tga']=tga(I)
    import forschung; tga32=lambda b: struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,b.shape[1],b.shape[0],32,8)+b[::-1,:,[2,1,0,3]].tobytes()
    for n,b in zip(('HINT','SYMB','BILD'),forschung.bilder()): P[f'Art/Textures/JCF{n}.tga']=tga32(b)
    write_png('D:/ZH-Messung/china/luft_symbole.png',np.ascontiguousarray(I)); big(P,sys.argv[1])
