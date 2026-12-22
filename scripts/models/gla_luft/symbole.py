"""Knopf- und Portraitbilder: die Modelle vor Wuestenhintergrund, 8x4 Felder je 256x204 in JGGSYMB.tga (2048x1024)"""
import numpy as np; from form import *; import zeige,zeigeplatz
F=(256,204); REIHE=('jaeger','bomber','drohne','heli','grund','gift','tarn','bombe',*(f'{n}+{f}' for f in('gift','tarn','bombe') for n in('jaeger','bomber','drohne','heli')),'gyro','sprueher+gift','segler+tarn','fliegbombe+bombe',*(f'quadro+{f}' for f in('grund','gift','tarn','bombe')))
def himmel(b,h,seed):
    r=np.random.default_rng(seed); y=np.linspace(0,1,h)[:,None,None]; I=np.where(y<.45,np.array([96,128,168])*(1-y/.45)+np.array([214,196,160])*(y/.45),np.array([190,160,112])*(1.15-.5*(y-.45)/.55)); I=np.broadcast_to(I,(h,b,3)).copy()
    d=rauschen(r,h,b,18,4)[...,None]; I*=.82+.36*d; x=np.arange(b); k=(.45+.05*np.sin(x*.021+seed)+.03*np.sin(x*.057+1))*h-h*.06; m=(np.arange(h)[:,None]>k)&(np.arange(h)[:,None]<h*.46); I[m]=I[m]*.55+np.array([128,98,78])*.45; return I
def feld(n,i):
    p=n in('grund','gift','tarn','bombe'); a,b,A,B,D,K=zeigeplatz.fertig(n,2048) if p else zeige.fertig(n,1024); N=[(*netz(a),np.clip(A*1.12,0,255),(1,1,1)),(*netz(b),B,(.80,.66,.22) if p else (.72,.60,.26))]
    s=3; G=(255,0,255); k=dict(winkel=28,neig=30,zoom=1.75,mitte=(-48,0,8)) if p else dict(winkel=52 if n[:4]!='heli' else 58,neig=26 if n[:6] in('quadro','segler') else 20,zoom=1.12); V=vorschau(N,B=F[0]*s,H=F[1]*s,grund=G,**k).astype(float); m=(V==np.array(G)).all(2); V[m]=himmel(F[0]*s,F[1]*s,i+3)[m]; V=V.reshape(F[1],s,F[0],s,3).mean((1,3))
    y,x=np.mgrid[-1:1:F[1]*1j,-1:1:F[0]*1j]; return np.clip((V*1.06-6)*(1.04-.22*(x*x+y*y))[...,None],0,255)
def bild():
    I=np.zeros((1024,2048,3),np.uint8)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: L=list(ex.map(feld,REIHE,range(len(REIHE))))
    for i,b in enumerate(L): y,x=i//8*256,i%8*256; I[y:y+F[1],x:x+F[0]]=b
    return I
def bau():
    from ausgabe import tga; b=bild(); t=tga(b); return {'Art/Textures/JGGSYMB.tga':t}
if __name__=='__main__': from terrainhd import write_png; write_png('symbole.png',np.ascontiguousarray(bild()))
