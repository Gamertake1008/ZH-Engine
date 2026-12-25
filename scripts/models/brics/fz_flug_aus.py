"""Schreibt die BRICS-Flieger ins Spielformat (eigenes Paket, die Fahrzeuge bleiben unberuehrt).
python fz_flug_aus.py modell [name...] | symbole [name...] | packen | pruefen"""
import fz_aus as A; from fz_flug_alle import *
from fz_aus import struct,pickle,tga,big,read_png,write_png,ZW,BILDER,F,BLITZ
PAKET='BricsFlieger'; ZIEL=f'D:/ZH-Messung/general/big/{PAKET}.big'
A.fertig_=fertig_; A.FEUER={}; A.ZIEL=ZIEL; _baum=A.baum
GIER={'ROPESTART03':180,'ROPESTART04':180,'ROPEEND01':-90,'ROPEEND02':-90,'ROPEEND03':90,'ROPEEND04':90,'EXITSTART':180,'EXITEND':180,'EXITSTART01':180,'EXITEND01':180,'EXITSTART02':90,'EXITEND02':90,'EXITSTART03':-90,'EXITEND03':-90}      # Blickrichtung wie beim AVChinook
def baum(K): p,i,l=_baum(K); return [(n,e,t,tuple(float(x) for x in quat((0,0,1),GIER[n])) if n in GIER else q) for n,e,t,q in p],i,l
A.baum=baum
def tga32(b): return struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,b.shape[1],b.shape[0],32,8)+b[::-1][:,:,[2,1,0,3]].tobytes()
def modell(n,schaden):
    P=A.modell(n,schaden); N=ALLE[n][2]+['','_D','_W'][schaden]; k=f'Art/W3D/{N}.W3D'; C=w.parse(P[k]); L=[x for x in C if x.type==w.HLOD][0].first(w.HLOD_LOD_ARRAY).find(w.HLOD_SUB_OBJECT); H=[(struct.unpack('<I',x.data[:4])[0],w.cstr(x.data[4:36])) for x in L]; piv=w.pivots([x for x in C if x.type==w.HIERARCHY][0].first(w.PIVOTS)); ix={p['name']:i for i,p in enumerate(piv)}; M=[]
    if schaden<2:
        for b,i in ix.items():
            if b.startswith('BURNERFX'):      # Nachbrenner: gekreuzte leuchtende Flaechen nach hinten, von Haus aus unsichtbar
                l,r=-6.2,1.0; V=[(0.,-r,0.),(l,-r,0.),(l,r,0.),(0.,r,0.),(0.,0.,-r),(l,0.,-r),(l,0.,r),(0.,0.,r)]; M.append((i,w.mesh(N,b,V,[(0.,0.,1.)]*8,[(0.,0.),(0.,1.),(1.,1.),(1.,0.)]*2,[(0,1,2),(0,2,3),(4,5,6),(4,6,7)],w.vertex_material('feuer'),texture=BLITZ,attrs=0x3000,shader=w.SHADER_ADDITIVE),b))
            if b.startswith('PROPS'):         # Rotorscheibe: durchscheinend, zweiseitig, ohne Schatten; unten gespiegelt fuer den Gegenlauf
                u=b[-1]=='2'; V,No,U,Fl=scheibennetz(fz_heli.RR,1.6,o=-pi/3 if u else 0.); U=[(x,y if u else 1-y) for x,y in U]; M.append((i,w.mesh(N,b,[tuple(map(float,q)) for q in V],No,[tuple(map(float,q)) for q in U],Fl,w.vertex_material('scheibe'),texture='JBFROTOR.tga',attrs=0x2000,shader=w.SHADER_ALPHA_BLEND),b))
    if M: h=[x for x in C if x.type==w.HLOD][0]; P[k]=w.write([x for x in C if x is not h]+[m for _,m,_ in M]+[w.hlod(N,N,H+[(i,f'{N}.{b}') for i,_,b in M])])
    return P
def himmel(b,h,seed):
    """heller Hoehenhimmel mit Wolkenbaendern, unten Dunst"""
    y,x=np.mgrid[0:1:h*1j,0:1:b*1j]; t=y[...,None]; I=c((62,96,140.))*(1-t)+c((176,192,196.))*t; p=np.stack([x*3.2+seed*3.7,y*6,x*0+seed],-1); W=r3(p,1.,1,6); D=auf(W,.46,.72)*(.35+.65*y); L=r3(p+(.10,-.22,0),1.,1,6); I=misch(I,(236,232,220),D*.85); I*=(1-.30*D*auf(L,.45,.75))[...,None]; q=np.hypot((x-.78)*b/h,y-.10); I+=c((255,226,170.))*(.42*np.exp(-(q/.30)**2))[...,None]; return misch(I,(214,196,164),.75*auf(y,.72,1.))
A.weite=himmel; A.BLICK=dict(jaeg=(38,24,1.12),heli=(40,17,1.16)); A.netze=lambda X,*a:bild_netze(X); _z=A.zeige
def zeige_(*a,**k): k['boden']=None; return _z(*a,**k)
A.zeige=zeige_
def _arbeit(q):
    if q[0]=='s': write_png(f'{ZW}/sym_{q[1]}.png',np.ascontiguousarray(A.symbol(q[1],q[2])))
    else: pickle.dump(modell(*q[1:]),open(f'{ZW}/{q[1]}_{q[2]}.pkl','wb'))
    print(q,flush=True)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor; a,*N=sys.argv[1:]
    if a in('modell','symbole'):
        with ProcessPoolExecutor(2) as ex: list(ex.map(_arbeit,[('s',n,i) for i,n in enumerate(ALLE) if not N or n in N] if a=='symbole' else [('m',n,d) for n in(N or ALLE) for d in(0,1,2)]))
    elif a=='packen':
        P={'Art/Textures/JBFROTOR.tga':tga32(scheibenbild(256,3,1))}; I=np.zeros((512,2048,3),np.uint8)
        for i,n in enumerate(ALLE):
            for d in(0,1,2): P.update(pickle.load(open(f'{ZW}/{n}_{d}.pkl','rb')))
            I[:F[1],i*F[0]:(i+1)*F[0]]=read_png(f'{ZW}/sym_{n}.png')[...,:3]
        write_png(f'{BILDER}/{PAKET}_symbole.png',np.ascontiguousarray(I[:F[1],:F[0]*len(ALLE)])); P[f'Art/Textures/{PAKET}SYMB.tga']=tga(I); big(P,ZIEL)
    else: A.pruefen()
