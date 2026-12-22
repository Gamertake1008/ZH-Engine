"""python flicken.py <big> <Name>...: baut nur diese Teile neu und ersetzt sie in der vorhandenen .big"""
import sys,struct; from aus import *
def lies(p):
    d=open(p,'rb').read(); n=struct.unpack('>I',d[8:12])[0]; o=16; P={}
    for _ in range(n): a,l=struct.unpack('>II',d[o:o+8]); e=d.index(b'\0',o+8); P[d[o+8:e].decode().replace('\\','/')]=d[a:a+l]; o=e+1
    return P
if __name__=='__main__':
    P=lies(sys.argv[1])
    if 'symbole' in sys.argv: P.update(lies('test/symbole.big')); sys.argv.remove('symbole')      # vorher: python aus.py test/symbole.big symbole
    for n in sys.argv[2:]:
        for d in((0,) if n=='rakete' else (0,1)): P.update(modell(n,d) if n in ALLE else {})
        if n in HAUS: [P.update(ausgabe._teil_((n,s))) for s in(0,1)]
    big(P,sys.argv[1])
