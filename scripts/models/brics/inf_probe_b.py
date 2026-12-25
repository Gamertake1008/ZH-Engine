"""Prueft BricsInfanterie.big so, wie das Spiel sie liest, und zeichnet Bilder daraus: python inf_probe_b.py <Datei.big> <Bildanfang> [zahlen|alle|sicht|bewegung|suche ...]"""
import struct; from inf_zeig import *; from biglist import entries
BIG,AUS=sys.argv[1:3]; WAS=sys.argv[3:] or ['zahlen','alle','sicht','bewegung']
SKL={'JBISCHUE':'AIRNGR','JBISCHUEF':'AIRNGR_F','JBIPANZ':'NITHNT','JBIPION':'NICNSC','JBIPIONF':'NICNSC_F','JBISANI':'AIRPLT','JBIPIOS':'UIWRKR'}
E_={n.lower().split('\\')[-1]:(BIG,o,s) for n,o,s in entries(BIG)}; quelle.index(); ORIG=set(quelle.index()); quelle.index().update(E_)
def bc1(d):
    g=struct.unpack_from('<I',d,12)[0]; n=(g//4)**2; q=np.frombuffer(d,np.dtype([('a','<u2'),('b','<u2'),('i','<u4')]),n,128); f=lambda v:np.stack([(v>>11&31)*255/31,(v>>5&63)*255/63,(v&31)*255/31],-1); A,B_=f(q['a'].astype(int)),f(q['b'].astype(int)); h=(q['a']<=q['b'])[:,None]; P=np.stack([A,B_,np.where(h,(A+B_)/2,(2*A+B_)/3),np.where(h,0,(A+2*B_)/3)],1); i=q['i'][:,None]>>(2*np.arange(16,dtype=np.uint32))&3; return P[np.arange(n)[:,None],i].reshape(g//4,g//4,4,4,3).transpose(0,2,1,3,4).reshape(g,g,3)
C={}
def lade(n):
    if n not in C: N,H=quelle.netze(n); C[n]=skelett(SKL[n]+'_SKL'),N,H,bc1(quelle.lies(n+'.dds')),quelle.bild(n+'g.tga')[...,:3].astype(float)
    return C[n]
def steht(n,anim=None,b=0,farbe=(.12,.40,1.02)):
    P,N,H,A,T_=lade(n); M=welt(P,lokal(animation(anim),b) if anim else None); O=[]
    for m,V,No,U,T,K,t in N:
        v,no=quelle.haut(V,No,K,M,H.get(m.upper(),0)); te=m.startswith('HOUSECOLOR')
        if v[:,2].max()>-50: O.append((v,no,U*(1,-1)+(0,1),T,T_ if te else A,farbe if te else (1,1,1)))
    k=[p['name'].upper() for p in P]; i=next(j for j,x in enumerate(k) if 'SPINE1' in x); return O,M[i][:3,3]
def schau(n,a,b,wi,ne,B,H,ho,mz=None,**k): O,m=steht(n,a,b); return aufnahme_(O,B,H,wi,ne,ho,(m[0],m[1],7.3 if mz is None else mz),**k)
if 'zahlen' in WAS:
    for n,s in SKL.items():
        P,N,H,A,T_=lade(n); O,_=steht(n); a=np.concatenate([o[0] for o in O]); nm=[p['name'] for p in P]; ref=[]
        for q in w.parse(quelle.lies(n+'.w3d')):
            if q.type==w.HLOD:
                for z in q.find(w.HLOD_LOD_ARRAY):
                    for u in z.find(w.HLOD_SUB_OBJECT): b,=struct.unpack_from('<I',u.data); t=w.cstr(u.data[4:36]); assert t.split('.')[0].lower()+'.w3d' in quelle.index(),t; ref.append((t,nm[b]))
        fehl=[t for *_,t in N if t.lower() not in E_ and t[:-4].lower()+'.dds' not in E_]; O2,_=steht(n,*POSE_B[n]); a2=np.concatenate([o[0] for o in O2]); lang=max(np.linalg.norm(o[0][c(o[3])[:,i]]-o[0][c(o[3])[:,(i+1)%3]],axis=1).max() for o in O2 for i in range(3)); assert np.isfinite(a).all()
        print(n,s+'_SKL','Dreiecke',sum(len(x[4]) for x in N),'| fehlende Bilder',fehl or 'keine','| Pose',*POSE_B[n],'halbe Laenge %.1f halbe Breite %.1f Hoehe %.1f Boden %.2f'%(*np.ptp(a2,axis=0)[:2]/2,a2[:,2].max(),a2[:,2].min()),'| laengste Kante %.1f'%lang); print('   ',ref)
V4=[('JBISCHUE','AIRNGR_ATA',3),('JBIPANZ','NITHNT_STA',0),('JBIPION','NICNSC_STA',0),('JBISANI','AIRPLT_STA',0)]
if 'alle' in WAS: write_png(AUS+'_alle.png',reihe([schau(*q,wi,ne,600,800,16.2,z) for wi,ne,z in((32,14,7.4),(-145,18,7.4)) for q in V4],4))
if 'sicht' in WAS:
    R=[schau(n,a,b,wi,50,220,230,21,6.8) for wi in(45,-135) for n,a,b in(('JBISCHUE','AIRNGR_STA',0),('JBISCHUE','AIRNGR_ATA',3),('JBIPANZ','NITHNT_STA',0),('JBIPANZ','NITHNT_RNA',5),('JBIPION','NICNSC_STA',0),('JBIPION','NICNSC_ATA',3),('JBISANI','AIRPLT_STA',0),('JBISANI','AIRPLT_RNA',5))]; write_png(AUS+'_spielsicht.png',reihe(R,8))
if 'bewegung' in WAS:
    Z=[('JBISCHUE','AIRNGR_STA',0),('JBISCHUE','AIRNGR_ATA',3),('JBISCHUE','AIRNGR_ATBB',3),('JBISCHUE','AIRNGR_RNA',15),('JBISCHUE','AIRNGR_CHA',40),('JBISCHUE','AIRNGR_DTA',60),('JBISCHUEF','AIRNGR_F_FDP2',60),
       ('JBIPANZ','NITHNT_ATA',3),('JBIPANZ','NITHNT_RNA',5),('JBIPANZ','NITHNT_RNA',16),('JBIPANZ','NITHNT_IDA',120),('JBIPANZ','NITHNT_IDB',90),('JBIPANZ','NITHNT_DTA',60),('JBIPANZ','NITHNT_PHG',5),
       ('JBIPION','NICNSC_ATA',3),('JBIPION','NICNSC_RNA',5),('JBIPION','NICNSC_RNA',20),('JBIPION','NICNSC_IDA',60),('JBIPION','NICNSC_CHA',60),('JBIPION','NICNSC_DTA',60),('JBIPIONF','NICNSC_F_FDP2',60),
       ('JBISANI','AIRPLT_RNA',3),('JBISANI','AIRPLT_RNA',12),('JBISANI','AIRPLT_IDA',40),('JBISANI','AIRPLT_IDB',60),('JBISANI','AIRPLT_CHA',30),('JBISANI','AIRPLT_DTA',50),('JBISANI','AIRPLT_PHG',5)]
    write_png(AUS+'_bewegung.png',reihe([schau(n,a,min(b,animation(a)[0]-1),40,16,330,360,21 if 'F_FDP' not in a else 30,7.0 if 'F_FDP' not in a else 12) for n,a,b in Z],7))
if 'suche' in WAS:
    R=[schau('JBIPIOS','UIWRKR_'+a,b,wi,ne,460,480,17.5,7.2) for a,b,wi,ne in(('MS',0,35,14),('MS',45,35,14),('MS',91,-50,14),('MS',182,-140,20),('MS',228,35,50),('MSW',0,35,14),('MSW',62,-50,14),('MSW',94,35,14),('MSW',157,-140,20),('MSW',188,35,50),('TRB1',12,35,14),('TRB1',17,-140,14),('TRB1',21,35,14),('TRB1',25,35,14),('TRB2',8,-50,14))]; write_png(AUS+'_minensuche.png',reihe(R,5))
