"""House colour textures (zhca_*, 32 bit TGA: infantry, badges) at four times the size: the colours as in modell4.py,
the mask (alpha) unchanged, its pixels only made larger.   tga4.py prep <work> | finish <work> <out>   (names: tga4.json)"""
import sys,json,struct,os,numpy as np, modell4 as M
def lade(b):
    from biglist import entries
    for a in (os.environ['ZH_ZEROHOUR_DIR']+'/TexturesZH.big',os.environ['ZH_GENERALS_DIR']+'/Textures.big'):
        for n,o,s in entries(a):
            if n.lower()=='art\\textures\\'+b+'.tga': f=open(a,'rb'); f.seek(o); return f.read(s)
def px(d):
    w,h=struct.unpack('<HH',d[12:16]); k=d[16]//8
    if d[2]!=2 or k!=4: return None
    a=np.frombuffer(d,np.uint8,w*h*4,18+d[0]).reshape(h,w,4); a=a if d[17]&0x20 else a[::-1]; return np.concatenate([a[:,:,2::-1],a[:,:,3:]],2)
work=sys.argv[2]
if sys.argv[1]=='prep':
    meta={}
    for b in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tga4.json'))):
        a=px(lade(b))
        if a is None: print('left out',b); continue
        meta[b]=dict(w=a.shape[1],h=a.shape[0],format='TGA32',wx=False,wy=False,alpha=False,fn=''); M.write_png(f'{work}/in/{b}.png',np.ascontiguousarray(M.pad(a[:,:,:3],False,False)))
    json.dump(meta,open(work+'/tga-meta.json','w')); print(len(meta),'TGA')
else:
    out=sys.argv[3]+'/Art/EffectsHD'; os.makedirs(out,exist_ok=True)
    for b,m in json.load(open(work+'/tga-meta.json')).items():
        a=px(lade(b)); rgb=M.make(work,b,m)[0][:,:,:3]; al=a[:,:,3:].repeat(4,0).repeat(4,1); i=np.concatenate([rgb,al],2); H,W=i.shape[:2]
        open(f'{out}/{b}.tga','wb').write(struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,W,H,32,8)+np.ascontiguousarray(i[::-1][:,:,[2,1,0,3]]).tobytes())
