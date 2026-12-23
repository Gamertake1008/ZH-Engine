"""Prueft die fertige .big wie das Spiel sie liest und zeigt sie: python inf_probe.py <Datei.big> <Bild.png> [Name@Bewegung:Bild=Winkel,Neigung ...]"""
import sys,struct; from inf_leute import *; import quelle; from inf_bild import aufnahme,zusammen; from terrainhd import write_png; from biglist import entries
def bc1(d):
    g=struct.unpack_from('<I',d,12)[0]; n=(g//4)**2; q=np.frombuffer(d,np.dtype([('a','<u2'),('b','<u2'),('i','<u4')]),n,128); f=lambda v:np.stack([(v>>11&31)*255/31,(v>>5&63)*255/63,(v&31)*255/31],-1); A,B_=f(q['a'].astype(int)),f(q['b'].astype(int)); h=(q['a']<=q['b'])[:,None]; P=np.stack([A,B_,np.where(h,(A+B_)/2,(2*A+B_)/3),np.where(h,0,(A+2*B_)/3)],1); i=q['i'][:,None]>>(2*np.arange(16,dtype=np.uint32))&3; return P[np.arange(n)[:,None],i].reshape(g//4,g//4,4,4,3).transpose(0,2,1,3,4).reshape(g,g,3)
SKL={'JSISCHW':'UIWRKR_SKL','JSIPLUEN':'UIRGRD_SKL','JSIPLUENF':'UIRGRD_F_SKL','JSIHARP':'UITUNF_SKL','JSIROST':'UIHERO_SKL'}
if __name__=='__main__':
    D={n.lower().split('\\')[-1]:(sys.argv[1],o,s) for n,o,s in entries(sys.argv[1])}; quelle.index().update(D); B=[]
    for d in sorted(D):
        if not d.endswith('.w3d'): continue
        N=d[:-4].upper(); O,H=quelle.netze(N); S=skelett(SKL.get(N,N)); M=welt(S); fehl=[t for *_,t in O if t and t.lower() not in D and t[:-4].lower()+'.dds' not in D]; roh=quelle.lies(d); zahl=[]
        for c_ in w.parse(roh):
            if c_.type==w.HLOD:
                for a in c_.find(w.HLOD_LOD_ARRAY):
                    for s in a.find(w.HLOD_SUB_OBJECT): b,=struct.unpack_from('<I',s.data); q=w.cstr(s.data[4:36]); zahl.append((q,S[b]['name'])); assert q.split('.')[0].lower()+'.w3d' in quelle.index(),q
        P=[]
        for m,V,No,U,T,K,t in O: assert np.isfinite(V).all() and np.isfinite(No).all() and (K is None or K.max()<len(S)); P+=[quelle.haut(V,No,K,M,H.get(m.upper(),0))[0]] if m not in('MINED_SKIN','BOX') else []
        P=np.concatenate(P); print(N,'fehlende Bilder:',fehl or 'keine','| Ruhe',P.min(0).round(1),P.max(0).round(1)); print('    ',zahl)
    for q in sys.argv[3:]:
        n,_,a=q.partition('@'); a,_,wi=a.partition('='); wi,_,ne=wi.partition(','); an_,b=a.split(':'); S=skelett(SKL[n]); M=welt(S,lokal(animation(an_),int(b))); O=[]
        for m,V,No,U,T,K,t in quelle.netze(n)[0]:
            v,no=quelle.haut(V,No,K,M)
            if v[:,2].max()<-50: continue
            hc=m=='HOUSECOLOR01'; T=[t_ for t_ in T if (v[list(t_)][:,2]>-50).all()]; v=np.where(v[:,2:3]<-50,(0,0,3),v); O.append((v,no,U*(1,-1)+(0,1),T,bc1(quelle.lies(t[:-4]+'.dds')) if not hc else quelle.bild(t.lower())[...,:3].astype(float),(1,1,1) if not hc else (.16,.42,1.)))
        al=np.concatenate([o[0] for o in O]); r=al.max(0)-al.min(0); print(q,'Masse in Pose: halbe Laenge %.1f, halbe Breite %.1f, Hoehe %.1f'%(r[0]/2,r[1]/2,al[:,2].max())); B.append(aufnahme(O,360,400,float(wi or 35),float(ne or 16),16.5))
    if B: write_png(sys.argv[2],zusammen(B,4))
