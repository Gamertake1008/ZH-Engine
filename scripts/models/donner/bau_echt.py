"""Zeichnet die fertigen Dateien selbst (Modell, Bild, Bewegung aus den gebauten Paketen), nicht die Bauplaene.
python bau_echt.py <Ziel.png> <Spalten> Modell[+Modell][:Bewegung:Bild][/Winkel/Neigung/Zoom][/dunkel] ..."""
import sys; sys.dont_write_bytecode=True
from bau_aus import *
def lager():
    D={}
    for d in sorted(os.listdir(ARB)):
        if d.endswith('.p'): D.update(pickle.load(open(f'{ARB}/{d}','rb')))
    D['Art/Textures/JDBGLUT.tga']=tga(GB); return {k.split('/')[-1].lower():v for k,v in D.items()}
def bild(b,stufe=1):
    if b[:4]!=b'DDS ': W,H=struct.unpack_from('<HH',b,12); return np.frombuffer(b,np.uint8,W*H*3,18).reshape(H,W,3)[::-1,:,::-1]
    g=struct.unpack_from('<I',b,12)[0]; o=128
    for _ in range(stufe): o+=g*g//2; g//=2
    n=g//4; R=np.frombuffer(b,np.dtype([('a','<u2'),('b','<u2'),('i','<u4')]),n*n,o); f=lambda v:np.stack([(v>>11)*255/31,((v>>5)&63)*255/63,(v&31)*255/31],1); A,B_=f(R['a']),f(R['b']); h=(R['a']>R['b'])[:,None]; P=np.stack([A,B_,np.where(h,(2*A+B_)/3,(A+B_)/2),np.where(h,(A+2*B_)/3,0)],1); i=(R['i'][:,None]>>(2*np.arange(16,dtype=np.uint32)))&3; T=P[np.arange(n*n)[:,None],i]; return T.reshape(n,n,4,4,3).transpose(0,2,1,3,4).reshape(g,g,3)
def lage(piv,an=None,bild_=0):
    W=[]
    for i,x in enumerate(piv):
        t,q=c(x['t'],float),tuple(x['q'])
        for k,v in (an or {}).get(i,[]): q=qm(q,tuple(v[min(bild_,len(v)-1)])) if k==w.ANIM_CHANNEL_Q else q; t=t+(rm(x['q'])*0+np.eye(3))[{w.ANIM_CHANNEL_X:0,w.ANIM_CHANNEL_Y:1,w.ANIM_CHANNEL_Z:2}[k]]*v[min(bild_,len(v)-1)] if k!=w.ANIM_CHANNEL_Q else t
        W.append((t,q) if x['parent']<0 else (W[x['parent']][0]+rm(W[x['parent']][1])@t,qm(W[x['parent']][1],q)))
    return W
def lade(L,n,be=None,fr=0,X={}):
    C=w.parse(L[n.lower()+'.w3d']); an={}
    if be:
        for q in w.parse(L[be.lower()+'.w3d']):
            if q.type==w.ANIMATION:
                for k in q.find(w.ANIMATION_CHANNEL): a,z,l,art,p,_=struct.unpack_from('<6H',k.data); v=np.frombuffer(k.data,'<f4',(z-a+1)*l,12).reshape(-1,l); an.setdefault(p,[]).append((art,v if l>1 else v[:,0]))
    piv=[w.pivots(q.first(w.PIVOTS)) for q in C if q.type==w.HIERARCHY][0]; W=lage(piv,an,fr); nr={w.cstr(s.data[4:36]):struct.unpack_from('<I',s.data)[0] for q in C if q.type==w.HLOD for s in q.first(w.HLOD_LOD_ARRAY).find(w.HLOD_SUB_OBJECT)}; N=[]; G=[]
    for q in C:
        if q.type!=w.MESH: continue
        h=w.mesh_header(q.first(w.MESH_HEADER3)); t,R=W[nr[f"{h['container']}.{h['mesh']}"]]; R=rm(R); V=np.frombuffer(q.first(w.VERTICES).data,'<f4').reshape(-1,3)@R.T+t; No=np.frombuffer(q.first(w.VERTEX_NORMALS).data,'<f4').reshape(-1,3)@R.T; F=np.frombuffer(q.first(w.TRIANGLES).data,'<u4').reshape(-1,8)[:,:3]; pa=q.first(w.MATERIAL_PASS); U=np.frombuffer(pa.first(w.TEXTURE_STAGE).first(w.STAGE_TEXCOORDS).data,'<f4').reshape(-1,2)*(1,-1)+(0,1); tx=w.cstr(q.first(w.TEXTURES).find(w.TEXTURE)[0].first(w.TEXTURE_NAME).data).lower()[:-4]
        if tx not in X: X[tx]=bild(L.get(tx+'.dds') or L[tx+'.tga'])
        if h['mesh'][:4]=='GLUT' or h['mesh'][:5]=='LICHT': d=pa.first(w.DCG); G.append((V,U,F,np.frombuffer(d.data,np.uint8).reshape(-1,4)[:,:3].astype(float)))
        else: N.append((V,No,U,F,X[tx],(.25,.55,1.) if 'HOUSE' in h['mesh'] else (1,1,1)))
    return N,G
if __name__=='__main__':
    L=lager(); O=[]; sp=int(sys.argv[2])
    for a in sys.argv[3:]:
        m,*r=a.split('/'); du='dunkel' in r; z=[float(x) for x in r if x!='dunkel']; z+=[-38,36,1.][len(z):]; N=[]; G=[]
        for t in m.split('+'): q=t.split(':'); n,g=lade(L,q[0],q[1] if len(q)>1 else None,int(q[2]) if len(q)>2 else 0); N+=n; G+=g
        if du: N=[(*n[:5],tuple(.26*x*y for x,y in zip(n[5],(.8,.9,1.25)))) for n in N]
        O.append(vorschau(N,G,B=760,H=600,winkel=z[0],neig=z[1],zoom=z[2],**({'grund':(20,24,24)} if du else {}))); print(a,sum(len(n[3]) for n in N),flush=True)
    while len(O)%sp: O.append(O[0]*0+40)
    write_png(sys.argv[1],np.ascontiguousarray(np.concatenate([np.concatenate(O[i:i+sp],1) for i in range(0,len(O),sp)])))
