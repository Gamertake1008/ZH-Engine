"""Prueft die fertige .big und zeichnet Bilder daraus (liest W3D/DDS/TGA wie das Spiel): python inf_kontrolle.py <Datei.big> <Bildanfang>"""
import sys,re; BIG,AUS=sys.argv[1:3]
from inf_blick import *; import quelle; from biglist import entries
def bc1(d):
    g=struct.unpack_from('<I',d,12)[0]; n=(g//4)**2; q=np.frombuffer(d,np.dtype([('a','<u2'),('b','<u2'),('i','<u4')]),n,128); f=lambda v:np.stack([(v>>11&31)*255/31,(v>>5&63)*255/63,(v&31)*255/31],-1); A,B_=f(q['a'].astype(int)),f(q['b'].astype(int)); h=(q['a']<=q['b'])[:,None]; P=np.stack([A,B_,np.where(h,(A+B_)/2,(2*A+B_)/3),np.where(h,0,(A+2*B_)/3)],1); i=q['i'][:,None]>>(2*np.arange(16,dtype=np.uint32))&3; return P[np.arange(n)[:,None],i].reshape(g//4,g//4,4,4,3).transpose(0,2,1,3,4).reshape(g,g,3)
E_={n.lower().split('\\')[-1]:(BIG,o,s) for n,o,s in entries(BIG)}; quelle.index().update(E_)
def lade(n):
    N=quelle.netze(n)[0]; skl={'JDIGARD':'NICNSC','JDIGARDF':'NICNSC_F','JDISPEER':'NIMSST','JDIMOEN':'NIHERO','JDITOCHT':'NIOFCR'}[n]+'_SKL'; return skl,[(V,No,U*(1,-1)+(0,1),T,bc1(quelle.lies(t[:-4]+'.dds')) if m!='HOUSECOLOR01' else quelle.bild(t)[...,:3].astype(float),(1,1,1) if m!='HOUSECOLOR01' else (.10,.42,1.05),K) for m,V,No,U,T,K,t in N if K is not None]
def posiert(D,anim,b):
    P=skelett(D[0]); M=welt(P,lokal(animation(anim),b)); O=[]
    for V,No,U,T,A,fa,K in D[1]: v,n=quelle.haut(V,No,K,M); O.append((v,n,U,T,A,fa))
    return O
# --- Zahlen
D={n:lade(n) for n in('JDIGARD','JDISPEER','JDIMOEN','JDITOCHT','JDIGARDF')}
for n,(skl,L) in D.items():
    nm=[p['name'] for p in skelett(skl)]; roh=quelle.lies(n+'.w3d'); H=quelle.netze(n)[1]; tex=set(re.findall(rb'[\w]+\.tga',roh)); fehlt=[t for t in tex if t.decode().lower() not in E_ and t.decode().lower().replace('.tga','.dds') not in E_]
    O=posiert((skl,L),*POSED[n]); al=np.concatenate([o[0] for o in O]); R=[np.linalg.norm(np.cross(o[0][c(o[3])[:,1]]-o[0][c(o[3])[:,0]],o[0][c(o[3])[:,2]]-o[0][c(o[3])[:,0]]),axis=1) for o in O]; print(n,skl,'fehlende Texturen:',fehlt or 'keine','| Kaesten in Pose',POSED[n],al.min(0).round(1),al.max(0).round(1),'| NaN',int(np.isnan(al).sum()),'| Dreiecke',sum(len(o[3]) for o in O),'| Knochenbezug',{k:nm[v] for k,v in H.items()})
B=[('JDIGARD','NICNSC_ATA',5),('JDISPEER','NIMSST_STA',3),('JDIMOEN','NIHERO_STA',0),('JDITOCHT','NIOFCR_ATALP',5)]
R=[bild_(posiert(D[n],a,b),560,760,30,14,c((.4,0,8.2)),19.5) for n,a,b in B]; write_png(AUS+'_nah.png',np.ascontiguousarray(np.concatenate(R,1)))
R=[]
for wi in(40,-140): R.append(np.concatenate([bild_(posiert(D[n],a,b),230,230,wi,42,c((0,0,7.5)),24) for n,a,b in(('JDIGARD','NICNSC_STA',3),('JDIGARD','NICNSC_RNA',10),('JDISPEER','NIMSST_STA',3),('JDISPEER','NIMSST_RNA',10),('JDIMOEN','NIHERO_STA',0),('JDIMOEN','NIHERO_RNA',5),('JDITOCHT','NIOFCR_STA',0),('JDITOCHT','NIOFCR_RNA',10))],1))
write_png(AUS+'_spielsicht.png',np.ascontiguousarray(np.concatenate(R)))
Z=[('JDIGARD','NICNSC_CHA',90),('JDIGARD','NICNSC_DTA',80),('JDIGARDF','NICNSC_F_FDP2',150),('JDISPEER','NIMSST_ATA',38),('JDISPEER','NIMSST_DTB',120),('JDIMOEN','NIHERO_ATA1',100),('JDIMOEN','NIHERO_CHA',85),('JDIMOEN','NIHERO_ATA2',5),('JDITOCHT','NIOFCR_CHA',83),('JDITOCHT','NIOFCR_SWKLP',10),('JDITOCHT','NIOFCR_IDA',120),('JDITOCHT','NIOFCR_DTA',70)]
R=[bild_(posiert(D[n],a,b),330,360,35,22,c((0,0,7.5)),23) for n,a,b in Z]; write_png(AUS+'_bewegung.png',np.ascontiguousarray(np.concatenate([np.concatenate(R[i:i+6],1) for i in(0,6)])))
