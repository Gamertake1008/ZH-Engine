"""Knopf- und Portraitbilder: Brustbild vor den Farben des Generals, 8 Felder je 256x204 nebeneinander in JCISYMB.tga (2048x1024).
REIHE muss zu SYMBOLE in GameData/Judgement/china_infanterie.py passen."""
from inf_trupp import *
F=(256,204); REIHE=list(NEU)+[f'{a}+{v}' for a in('rotgardist','panzerjaeger','hacker','lotus') for v in FASSUNG]+['offizier+C','agent+C']
GRUND=dict(C=((120,14,12),(222,54,30),(255,190,80)),P=((44,54,64),(120,132,142),(240,140,50)),I=((112,60,26),(214,160,84),(226,60,36)),N=((20,44,66),(80,140,168),(250,206,60)))
def grund(b,h,v,seed):
    """Strahlen einer aufgehenden Sonne, unten dunkler"""
    r=np.random.default_rng(seed); A_,B_,C_=[c(q,float) for q in GRUND[v]]; y,x=np.mgrid[:h,:b]; X,Y=(x-b*.62)/h,(y-h*.80)/h; a=np.arctan2(Y,X); d=np.hypot(X,Y); s=(np.sin(a*18)>0)[...,None]; I=A_+(B_-A_)*np.clip(1.15-d,0,1)[...,None]*(.72+.28*s); I=I+(C_-I)*np.clip(1-np.abs(d-.30)/.015,0,1)[...,None]*.7+(C_-I)*np.clip((.29-d)/.04,0,1)[...,None]*.35; return I*(.88+.24*rauschen(r,h,b,60,4)[...,None])*(1.05-.35*(y/h)[...,None])
STAND={'NIHCKR_SKL':('NIHCKR_STA',0),'NIMSST_SKL':('NIMSST_STA',3),'NICNSC_SKL':('NICNSC_STA',3)}
def feld(n,f,X):
    s=2; an_,b=STAND.get(f.skl,POSE[f.skl]); X=(X[0],X[1],np.clip(X[2]*1.18+8,0,255),X[3]); O=pose(f,X,an_,b,farbe=(.92,.68,.20)); k=(welt(f.P,lokal(animation(an_),b)))[f.i['KOPF']][:3,3]; m=k+c((.9,0,-1.5)); wi,ne=(30,8); q=np.concatenate([o[0] for o in O]); a_,b_=math.radians(wi),math.radians(ne); fw=-c((math.cos(a_)*math.cos(b_),math.sin(a_)*math.cos(b_),math.sin(b_))); r=np.cross(fw,(0,0,1.)); r/=np.linalg.norm(r); u=np.cross(r,fw); p=np.abs(np.c_[(q-m)@r,(q-m)@u]).max(0); M=.92*min(F[0]*s/2/p[0],F[1]*s/2/p[1]); G=(255,0,255); hoch_=11.5 if n[:5] in('stahl','drach','sonne','fahne','urani') else 9.6
    V=vorschau(O,B=F[0]*s,H=F[1]*s,grund=G,winkel=wi,neig=ne,mitte=m,zoom=F[1]*s/hoch_/M).astype(float); w_=(V==c(G)).all(2); V=V*1.12+6; V[w_]=grund(F[0]*s,F[1]*s,n[-1],sum(map(ord,n)))[w_]; V=V.reshape(F[1],s,F[0],s,3).mean((1,3)); y,x=np.mgrid[-1:1:F[1]*1j,-1:1:F[0]*1j]; V=V*(1.04-.20*(x*x+y*y))[...,None]; e=3; V[:e]=V[-e:]=c((150,112,44)); V[:,:e]=V[:,-e:]=c((150,112,44)); return np.clip(V,0,255)
def bogen(B):
    I=np.zeros((1024,2048,3),np.uint8)
    for i,n in enumerate(REIHE): y,x=i//8*F[1],i%8*256; I[y:y+F[1],x:x+F[0]]=B[n]
    return I
