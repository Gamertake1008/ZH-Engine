"""Schreibt die Maschinen des Schrottbarons:  mech_aus.py modelle <Datei.big> | symbole <Ordner> [Name ...] | pruefe <Datei.big> <Bild.png>
Modelle: JSIROBO, JSIHUND (je mit _STA _WAL _ATA _DIE, Roboter auch _ATB), JSBBERG und JSBBERG_S."""
from mech_kit import *
import mech_robo,mech_hund,mech_berg
BI='D:/ZH-Messung/general/bilder/'
def modelle(ziel):
    P={}
    for f,G,feuer in((mech_robo.robo,1024,(('MUZZLEFX',5.,1.6),)),(mech_hund.hund,1024,())): b=f(); b.bemalen(G); P.update(b.dateien(feuer)); print('   ',{k:v[0] for k,v in b.anim.items()},'Weg je Schleife',b.weg)
    P.update(mech_berg.dateien(mech_berg.berg())); big(P,ziel)
# ---------------------------------------------------------------- Knopfbilder
def _bild(L,wi,ne,zoom,mitte,R,seed,ton=0,W=512,H=408):
    """L: Netze; R: halbe Bildhoehe in Einheiten. Himmel und Lichtkante wie bei den Soldaten"""
    import inf_symbol as I_
    m=A_(mitte,float); a,b_=math.radians(wi),math.radians(ne); f=-A_((math.cos(a)*math.cos(b_),math.sin(a)*math.cos(b_),math.sin(b_))); re=np.cross(f,(0,0,1.)); re/=np.linalg.norm(re); u=np.cross(re,f); q=np.concatenate([l[0] for l in L])-m; M=.92*min(W/2/np.abs(q@re).max(),H/2/np.abs(q@u).max()); V=vorschau(L,B=W,H=H,winkel=wi,neig=ne,zoom=zoom*H/2/R/M,mitte=m,grund=(255,0,255)).astype(float); w_=(V==A_((255,0,255))).all(2); V=V*1.18+8; f=np.zeros(w_.shape); f[1:-1,1:-1]=(~w_)[1:-1,1:-1]&(w_[:-2,1:-1]|w_[1:-1,2:]|w_[:-2,2:]); V=np.where(f[...,None]>0,V*.45+A_((255,196,110))*.6,V); V[w_]=I_.himmel(W,H,seed,ton)[w_]; return V
def _netz(S,G=1024,seed=3):
    for s in S:
        s.knochen='CHASSIS'
        if s.stil=='zink': s.stil='stahl'; s.k={**dict(farbe='zink',ab=.16),**s.k}
    at=Atlas(S,G); return [(*netz(S),at.male(seed,0,0,Hoehe(S)),(1.14,1.12,1.08))]
def _ort(b,L,x,y,z,w_): R=dm(w_); return [((v)@R.T+(x,y,z),n@R.T,*r) for v,n,*r in L]
def geld(n=1,seed=1):
    """Buendel Scheine mit Banderole"""
    r=np.random.default_rng(seed); S=[]
    for i in range(n):
        T=kiste((0,0,1.),(9,4.4,1.8),'lack',farbe=(112,150,92),ab=.02,feld=None,stile={'Z':'lack'})+kiste((0,0,1.),(2.2,4.5,1.9),'lack',farbe=(226,214,176),ab=.02,feld=None)+[dreh((v*3.1,0,1.9),(0,0,1),[(0,.95),(.06,.95),(.06,.02)],'lack',10,farbe=(196,214,164),ab=.0,feld=None) for v in(-1,1)]
        S+=leg(T,(r.uniform(-.4,.4),r.uniform(-.3,.3),1.9*i),z=r.uniform(-9,9))
    return S
def muenze(p,z=0,x=0,y=0): return leg([dreh((0,0,-.22),(0,0,1),[(0,.02),(0,1.5),(.1,1.7),(.34,1.7),(.44,1.5),(.44,1.25),(.34,1.2),(.34,.02)],'lack',18,farbe=(232,180,62),ab=.03,feld=None)]+kiste((0,0,.16),(1.5,.24,.2),'lack',farbe=(150,100,30),ab=0,feld=None)+[s for q in(-.42,0,.42) for s in kiste((q,0,.16),(.2,1.,.2),'lack',farbe=(150,100,30),ab=0,feld=None)],p,z,y,x)
def geldhaufen(): return leg(geld(4,1),(0,0,0),z=14)+leg(geld(3,2),(1.5,6.,0),z=-12)+leg(geld(2,3),(-6.5,4.,0),z=70)+[s for i in range(7) for s in muenze((5.6+(i%2)*.3,-3.4+(i%3)*.2,.25+.48*i),z=i*40)]+[s for i in range(4) for s in muenze((8.6,.4,.25+.48*i),z=i*50)]+muenze((8.2,-5.4,.9),x=24,y=20)+muenze((3.,-6.2,1.),x=38,z=30)
def schrott():
    return halde(9.5,8.5,5.5,4,3,9)+leg(mech_berg.waschmaschine('weiss',4,5.4),(4.5,-4.6,.4),z=-28,y=-12)+leg(reifen(2.6,1.6,14),(8.4,2.4,.9))+leg(reifen(2.6,1.6,14),(8.8,1.6,2.4),x=12)+leg(generator(),(-1,1,5.),z=30,y=14,m=.8)+leg(auto('limo','rot',False),(-5,-3.,3.4),z=40,y=-26,m=.7)+leg(mech_berg.ibalken(16),(1,6,5.),z=-50,y=-30)+[s for s in [dreh((1.6,-1,8.),(1,-1.,.3),[(0,.3),(0,1.6),(.5,1.6),(.5,.3)],'stahl',10)]]
def _pfeil(V,a,b,f,d=17):
    """gebogener Pfeil von a nach b (Anteile der Bildgroesse)"""
    H,W=V.shape[:2]; y,x=np.mgrid[:H,:W]; a,b=A_(a)*(W,H),A_(b)*(W,H); m=(a+b)/2+A_((0,-.30*H)); T=np.linspace(0,1,40)[:,None]; P=(1-T)**2*a+2*T*(1-T)*m+T*T*b; D=np.full((H,W),1e9); 
    for i in range(33): p,q=P[i],P[i+1]; v=q-p; t=np.clip(((x-p[0])*v[0]+(y-p[1])*v[1])/(v@v),0,1); D=np.minimum(D,np.hypot(x-p[0]-t*v[0],y-p[1]-t*v[1])-d*(.45+.55*(i+t)/33))
    p=P[31]; v=b-p; L=np.linalg.norm(v); v/=L; u=(x-p[0])*v[0]+(y-p[1])*v[1]; q=np.abs((x-p[0])*-v[1]+(y-p[1])*v[0]); L*=1.15; D=np.minimum(D,np.maximum(-u,(q-(L-u)*.95*2.3*d/L)*.72)); s=np.clip(6-D,0,6)/6*(D>0); V=V*(1-.85*s[...,None]); i=np.clip(.5-D,0,1)[...,None]; g=1.15-.5*np.clip((y-min(a[1],b[1])+40)/(H*.6),0,1); k=np.clip(3.5+D,0,3)/3*(D<0); return V*(1-i)+(A_(f)*g[...,None]+70*k[...,None])*i
def symbol(n):
    import inf_symbol as I_; r=np.random.default_rng(5)
    if n=='Roboter':
        b=mech_robo.robo(); b.bemalen(2048,512); V=_bild(b.bilder(b.anim['ATA'][1][0]),-27,7,1.,(4,-1,46.5),23.,4)
        V=I_.funken(V,0.27*512,.71*408,26,26,3,(-.6,2.6),(255,206,120),5) if 0 else V
    if n=='Hunde':
        b=mech_hund.hund(); b.bemalen(1024,256); L=[]
        for a,i,x,y,w_ in(('ATA',9,12,-10,-6),('WAL',9,-22,-19,2),('WAL',3,3,29,-14)): L+=_ort(b,b.bilder(b.anim[a][1][i]),x,y,0,w_)
        V=_bild(L,-36,13,1.,(1,0,20),33.,9); q=rau(r,408,512,40,70,5)[...,None]; y,x=np.mgrid[:408,:512]; d=np.clip((y/408-.80)*4,0,1)[...,None]*np.clip((q-.2)*2.2,0,1); V=V*(1-d)+A_((196,140,86))*(.6+.6*q)*d
    if n=='Zerlegen':
        k=[(-7.6,5.4),(7.6,5.4)]; S=kiste((0,0,-1.6),(24,15,3.2),'rost',farbe='gelb',ab=.35)+kiste((12.1,0,-1.6),(.3,14.6,2.2),'warn')+kiste((0,-7.6,-1.6),(23.6,.3,2.2),'warn')+kiste((0,0,13.6),(22,14,3.6),'panzer',farbe='stahl',feld=(4,3))+kiste((11.1,0,13.4),(.3,13.6,2.),'warn')+kiste((0,-7.1,13.4),(21.6,.3,2.),'warn')
        for x in(-10,-5,0,5,10): S+=[s for y in(-6,-2,2,6) for v,z in((-1,11.9),(1,-.1)) for s in stachel((x*.96,y,z),(0,0,v),2.6,1.05)]
        for x in(-6,6): S+=rohr((x,0,15),(x,0,21.5),1.5,'stahl',12,farbe='zink',ab=.08)+rohr((x,0,21),(x,0,34),2.7,'lack',12,farbe='rot',ab=.3,feld=None)
        for x in(-11,11): S+=[s for y in(-6.6,6.6) for s in rohr((x,y,0),(x,y,34),1.,'stahl',9,farbe='zink')]
        T=leg(auto('kombi','blau',False,.72),(0,0,0),m=(1.02,1.35,1.)); c_=A_
        for s in T: h=np.clip((s.P[...,2]-3.4)/4,0,1); s.P=s.P+np.stack([.8*np.sin(s.P[...,1]*1.3+s.P[...,2]),.7*h*np.sin(s.P[...,0]*.9),-h*(.9+.8*np.cos(s.P[...,0]*.75))],-1)
        S+=leg(T,(0,0,2.),z=3)+leg(rad(1.7,1.2,12),(13.4,-9.4,-1.6),x=74,z=30); V=_bild(_netz(S,2048),-38,14,1.,(1,-.5,7.6),13.2,3,1)
        for x,y,w_ in((.24,.60,(1.6,3.9)),(.85,.55,(-1.2,1.0)),(.56,.74,(.2,2.6))): V=I_.funken(V,x*512,y*408,46,62,int(x*50),w_,(255,190,96),9)
    if n in('Kaufen','Verkaufen'):
        k=n=='Kaufen'; g,s=geldhaufen(),schrott(); S=leg(g,(-8,-14,0),z=-30,m=.86)+leg(s,(5,10.,0),z=-34,m=1.12) if k else leg(s,(-8,-14,0),z=-34,m=.86)+leg(g,(5,9.5,0),z=-30,m=1.35); S+=[Stueck([[(-60,-60,-.05),(-60,60,-.05)],[(60,-60,-.05),(60,60,-.05)]],'beton',('dir',0,0,1),dichte=.3)][:0]
        V=_bild(_netz(S,2048),0,24,1.,(1.,-.5,8.2),17.6,12 if k else 17); V=_pfeil(V,(.16,.36),(.62,.22),(236,150,50) if k else (120,196,84))
    return np.ascontiguousarray(np.rint(I_.rahmen(V)).astype(np.uint8))
def symbole(o,nur_=None):
    L=nur_ or ['Roboter','Hunde','Zerlegen','Kaufen','Verkaufen']; B=[]
    for n in L: V=symbol(n); assert V.shape==(204,256,3); write_png(f'{o}/sym_{n}.png',V); B.append(V); print(n,flush=True)
    write_png(BI+'mech_symbole.png',np.ascontiguousarray(np.concatenate(B,1)))
# ---------------------------------------------------------------- Pruefung aus der fertigen Datei
def pruefe(q,bild):
    d=open(q,'rb').read(); n,_=struct.unpack('>II',d[8:16]); o=16; D={}; f=0
    for _ in range(n): a,s=struct.unpack('>II',d[o:o+8]); e=d.index(b'\0',o+8); D[d[o+8:e].decode().replace('\\','/')]=d[a:a+s]; o=e+1
    tex={k.split('/')[-1].rsplit('.',1)[0].upper() for k in D if 'Textures' in k}; PV={}
    for k in sorted(D):
        if k[-4:]!='.W3D': continue
        c_=w.parse(D[k]); N=k.split('/')[-1][:-4]; assert len(N)<16; pv=[w.pivots(c.first(w.PIVOTS)) for c in c_ if c.type==w.HIERARCHY][0]; PV[N]=pv; assert all(len(p['name'])<16 for p in pv); tri=0; netze=[]; tief=[]
        for c in c_:
            if c.type==w.MESH:
                h=w.mesh_header(c.first(w.MESH_HEADER3)); tri+=h['tris']; netze.append(h['mesh']); V=np.frombuffer(c.first(w.VERTICES).data,np.float32); T=np.frombuffer(c.first(w.TRIANGLES).data,np.uint32).reshape(-1,8)[:,:3]; assert np.isfinite(V).all() and T.max()<h['verts']<65536 and h['tris']<21000
                i=c.first(w.VERTEX_INFLUENCES); 
                if i: b=np.frombuffer(i.data,np.uint16).reshape(-1,4)[:,0]; assert b.max()<len(pv) and len(b)==h['verts']
                for t in c.first(w.TEXTURES).children:
                    t=w.cstr(t.first(w.TEXTURE_NAME).data).rsplit('.',1)[0].upper()
                    if t not in tex and t!='EXTNKMZL01': print('TEXTUR FEHLT',N,t); f+=1
            if c.type==w.ANIMATION: print('  Bewegung',N,'Bilder,Rate',struct.unpack_from('<II',c.first(w.ANIMATION_HEADER).data,36),'Kanaele',len(c.children)-1); assert [p['name'] for p in pv]==[p['name'] for p in PV[N.rsplit('_',1)[0]]]
        if netze: print(N,'Dreiecke',tri,netze,'Knochen',[p['name'] for p in pv])
    print('Texturen',{k.split('/')[-1]:len(v) for k,v in D.items() if 'Textures' in k},'Fehler',f)
if __name__=='__main__':
    A=sys.argv[1:]
    if A[0]=='modelle': modelle(A[1])
    if A[0]=='symbole': symbole(A[1],A[2:])
    if A[0]=='pruefe': pruefe(A[1],A[2] if len(A)>2 else None)
