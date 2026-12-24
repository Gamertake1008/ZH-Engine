"""Verzeichnis der Bauwerke: baue(Name) -> Bau"""
from bau_schrott import *
KLEIN=('JSBFLAK','JSBPANZ','JSBWALL')
GROSS=lambda n:1024 if n in KLEIN else 512 if n[:7]=='JSBTEIL' else 2048
def TEILE():
    B=Bau(1); r=B.rng; x=0
    for i,T in enumerate([auto('limo','rot'),auto('pickup','blau'),auto('kombi','weiss'),auto('van','gelb'),flach('gruen'),bus(),container(24,'blau',text='73'),container(24,'orange','X')]): B.dazu(leg(T,(-45+(i%4)*32,-40+(i//4)*20,0)))
    for i,T in enumerate([generator(),leg(triebwerk(),(0,0,4)),leg(propeller(),(0,0,6)),leg(schirm(),(0,0,6)),panzerturm()+leg(kanone(),(6,0,2)),leg(wanne()),leg(fass(),(0,0,0))+leg(fass('blau'),(4,0,0))+leg(feuerfass(),(8,0,0)),reifenstapel(4),traeger((0,0,0),(0,0,20),3)]): B.dazu(leg(T,(-50+(i%5)*26,10+(i//5)*22,0)))
    B.dazu(leg(halde(20,17,13,3),(0,62,0)),boden(150,150)); B.kette((-50,50,15),(-20,60,15)); return B
def baue(n):
    if n=='TEILE': return TEILE()
    import bau_a,bau_b,bau_c
    for m in(bau_a,bau_b,bau_c):
        if hasattr(m,n): return getattr(m,n)()
    raise KeyError(n)
