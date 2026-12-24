"""Sammelbild aus der fertigen .big (liest die geschriebenen W3D/DDS wie das Spiel): python inf_pruef.py <Datei.big> <Bild.png>"""
import sys,struct; from inf_trupp import *; import quelle; from inf_schau import vorschau,POSE,write_png; from inf_aus import dateiname; from biglist import entries
BIG=sys.argv[1] if len(sys.argv)>1 else 'D:/ZH-Messung/china/big/ChinaInfanterieZH.big'
def laden():
    for n,o,s in entries(BIG): quelle.index()[n.lower().split('\\')[-1]]=(BIG,o,s)
def bc1(d):
    g=struct.unpack_from('<I',d,12)[0]; n=(g//4)**2; q=np.frombuffer(d,np.dtype([('a','<u2'),('b','<u2'),('i','<u4')]),n,128); f=lambda v:np.stack([(v>>11&31)*255/31,(v>>5&63)*255/63,(v&31)*255/31],-1)
    A,B_=f(q['a'].astype(int)),f(q['b'].astype(int)); h=(q['a']<=q['b'])[:,None]; P=np.stack([A,B_,np.where(h,(A+B_)/2,(2*A+B_)/3),np.where(h,0,(A+2*B_)/3)],1); i=q['i'][:,None]>>(2*np.arange(16,dtype=np.uint32))&3
    return P[np.arange(n)[:,None],i].reshape(g//4,g//4,4,4,3).transpose(0,2,1,3,4).reshape(g,g,3)
def eins(q,B=340,H=420):
    laden(); n,_,a=q.partition('@'); N=dateiname(n)
    with fassung(n[-1]): skl=ALLE[n]().skl
    an_,b=a.split(':') if a else POSE[skl]; P_=skelett(skl); M=welt(P_,lokal(animation(an_),int(b))); O=[]
    for m,V,No,U,T,K,t in quelle.netze(N)[0]:
        v,no=quelle.haut(V,No,K,M); k=t[:-4].lower(); C=bc1(quelle.lies(k+'.dds')) if m!='HOUSECOLOR01' else quelle.bild(k+'.tga')[...,:3].astype(float); O.append((v,no,U*(1,-1)+(0,1),T,C,(1,1,1) if m!='HOUSECOLOR01' else (.12,.40,1.)))
    al=np.concatenate([o[0] for o in O]); m=c((al[:,0].mean(),al[:,1].mean(),7.6)); w_,z=math.radians(35),math.radians(16); fw=-c((math.cos(w_)*math.cos(z),math.sin(w_)*math.cos(z),math.sin(z))); r=np.cross(fw,(0,0,1.)); r/=np.linalg.norm(r); u=np.cross(r,fw); p=np.abs(np.c_[(al-m)@r,(al-m)@u]).max(0); Z=.92*min(B/2/p[0],H/2/p[1])
    return vorschau(O,B=B,H=H,winkel=35,neig=16,mitte=m,zoom=(H/17.)/Z*(.72 if n.startswith('fahn') else 1))
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    R='@NIHCKR_RNA:5'; N=list(NEU)[:4]+['mechaniker+P'+R]+list(NEU)[5:]+['offizier+C','agent+C','rotgardistf+C','rotgardistf+I']+[f'{a}+{v}'+(R if a=='hacker' else '') for a in('rotgardist','panzerjaeger','hacker','lotus') for v in 'CPIN']
    with ProcessPoolExecutor(3) as ex: L=list(ex.map(eins,N))
    write_png(sys.argv[2],np.ascontiguousarray(np.concatenate([np.concatenate(L[i:i+8],1) for i in range(0,len(L),8)])))
