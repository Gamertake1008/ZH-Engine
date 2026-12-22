"""Spieldateien lesen: .big-Verzeichnis und W3D-Aufbau. python lesen.py <name.w3d>... zeigt Netze, Texturen, Knochen."""
import struct,glob,os,sys
GAME='C:/Users/leonh/Desktop/game/'
_t=None
def toc():
    global _t
    if _t is None:
        _t={}
        ps=sorted(glob.glob(GAME+'*.big')+glob.glob(GAME+'*/*.big'),key=lambda p:('ZH' in os.path.basename(p)))
        for p in ps:
            f=open(p,'rb')
            if f.read(4)!=b'BIGF': continue
            f.read(4); n,_=struct.unpack('>II',f.read(8))
            for _ in range(n):
                a,s=struct.unpack('>II',f.read(8)); b=b''
                while (c:=f.read(1))!=b'\0': b+=c
                _t[os.path.basename(b.decode('latin1').lower().replace('\\','/'))]=(p,a,s,b.decode('latin1'))
    return _t
def datei(n):
    p,a,s,_=toc()[n.lower()]; f=open(p,'rb'); f.seek(a); return f.read(s)
def chunks(d,o=0,e=None):
    e=len(d) if e is None else e
    while o+8<=e:
        i,s=struct.unpack('<II',d[o:o+8]); sub=s>>31; s&=0x7fffffff; yield i,sub,d[o+8:o+8+s]; o+=8+s
def z(b): return b.split(b'\0')[0].decode('latin1')
def zeig(n):
    d=datei(n); print('=====',n,len(d))
    for i,sub,b in chunks(d):
        if i==0:
            tex=[]; info=''; ids=[]
            for j,_,c in chunks(b):
                ids.append(hex(j))
                if j==0x1f: v,at=struct.unpack('<II',c[:8]); nt,nv,nm=struct.unpack('<III',c[40:52]); mn=struct.unpack('<6f',c[72:96]); info=f'{z(c[24:40])}.{z(c[8:24])} attr={at:x} tri={nt} vert={nv} box={[round(x,1) for x in mn]}'
                if j==0x30: tex=[z(y) for a,_,x in chunks(c) for k,_,y in chunks(x) if k==0x32]
            print(' MESH',info,tex,' '.join(ids))
        elif i==0x100:
            for j,_,c in chunks(b):
                if j==0x101: print(' HIER',z(c[4:20]),struct.unpack('<I',c[20:24]))
                if j==0x102:
                    for k in range(0,len(c),60): q=struct.unpack('<I10f',c[k+16:k+60]); print('   ',k//60,z(c[k:k+16]),'parent',q[0] if q[0]<1e6 else -1,[round(x,2) for x in q[1:4]],[round(x,2) for x in q[7:]])
        elif i==0x700:
            print(' HLOD',[z(x) for x in(b[12+8:36],)],[ (struct.unpack('<I',c[:4])[0],z(c[4:36])) for a,_,x in chunks(b) if a in(0x702,0x705,0x706) for k,_,c in chunks(x) if k==0x704])
        else: print(' chunk',hex(i),len(b))
if __name__=='__main__': [zeig(n) for n in sys.argv[1:]]
