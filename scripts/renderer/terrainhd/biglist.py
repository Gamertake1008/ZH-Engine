import struct,sys
def entries(p):
    f=open(p,'rb'); h=f.read(16); assert h[:4] in (b'BIGF',b'BIG4'),h[:4]
    n,=struct.unpack('>I',h[8:12]); out=[]
    for _ in range(n):
        off,size=struct.unpack('>II',f.read(8)); name=b''
        while (c:=f.read(1))!=b'\0': name+=c
        out.append((name.decode('latin-1'),off,size))
    return out
if __name__=='__main__':
    for p in sys.argv[1:]:
        e=entries(p); print(p,len(e))
        import collections
        c=collections.Counter(n.rsplit('\\',1)[0].lower() for n,_,_ in e); print(' ',c.most_common(8))
        for n,o,s in e[:5]: print('  ',n,s)
