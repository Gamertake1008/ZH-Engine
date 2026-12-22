"""Knopf- und Portraitbilder: Brustbild vor Wuestenhimmel, 8x5 Felder je 256x204 in JGISYMB.tga (2048x2048). REIHE muss zu SYMBOLE in gla_infanterie.py passen."""
from trupp import *; import importlib.util
F=(256,204); REIHE=list(NEU)+[n for n in ALT if not n.startswith(('mob','rebellf'))]
def himmel(b,h,seed):
    r=np.random.default_rng(seed); y=np.linspace(0,1,h)[:,None,None]; I=np.where(y<.62,np.array([92,124,166])*(1-y/.62)+np.array([216,198,162])*(y/.62),np.array([188,158,110])*(1.1-.5*(y-.62)/.38)); I=np.broadcast_to(I,(h,b,3)).copy(); return I*(.84+.32*rauschen(r,h,b,60,4)[...,None])
STAND={'UIRGRD_SKL':('UIRGRD_ATA',3),'UIWRKR_SKL':('UIWRKR_IDA',0),'UITRST_SKL':('UITRST_STA',0),'UIHJCK_SKL':('UIHJCK_STA',0),'UIMOB02_SKL':('UIMOB02_STB',0),'UIHERO_SKL':('UIHERO_STA',0)}
def feld(n,i):
    f=ALLE[n](); X=fertig(f,n,1024); a,b=STAND.get(f.K.name,POSE[f.K.name]); O=pose(f,(X[0],X[1],np.clip(X[2]*1.3+8,0,255),X[3]),a,b,farbe=(.80,.62,.22)); M=welt(f.K.P,lokal(animation(a),b)); k=M[f.K.i['HEAD']][:3,3]; q=np.concatenate([x[0] for x in O]); e=np.abs(q-q.mean(0)).max()
    s=2; G=(255,0,255); V=vorschau(O,B=F[0]*s,H=F[1]*s,grund=G,winkel=32,neig=8,mitte=k-(-.6,0,1.6),zoom=1.0).astype(float); l=1.  # Ausschnitt fest: 9 Einheiten hoch
    al=np.concatenate([x[0] for x in O]); m_=k-(-.6,0,1.6); a_,b_=math.radians(32),math.radians(8); fw=-np.array([math.cos(a_)*math.cos(b_),math.sin(a_)*math.cos(b_),math.sin(b_)]); r=np.cross(fw,(0,0,1.)); r/=np.linalg.norm(r); u=np.cross(r,fw); z=np.c_[(al-m_)@r,(al-m_)@u]; grund=.92*min(F[0]*s/2/np.abs(z[:,0]).max(),F[1]*s/2/np.abs(z[:,1]).max())
    V=vorschau(O,B=F[0]*s,H=F[1]*s,grund=G,winkel=32,neig=8,mitte=m_,zoom=(F[1]*s/9.0)/grund).astype(float); m=(V==np.array(G)).all(2); V[m]=himmel(F[0]*s,F[1]*s,i+3)[m]; V=V.reshape(F[1],s,F[0],s,3).mean((1,3)); y,x=np.mgrid[-1:1:F[1]*1j,-1:1:F[0]*1j]; return np.clip((V*1.05-4)*(1.04-.22*(x*x+y*y))[...,None],0,255)
def bild():
    I=np.zeros((2048,2048,3),np.uint8)
    for i,n in enumerate(REIHE): y,x=i//8*F[1],i%8*256; I[y:y+F[1],x:x+F[0]]=feld(n,i)
    return I
if __name__=='__main__': from terrainhd import write_png; print(len(REIHE),REIHE); write_png('symbole.png',np.ascontiguousarray(bild()[:1230]))
