"""Geschosse: Harpune mit Seilrest, geflickte Rakete, Schrottklumpen. Mitte im Ursprung, Flug nach +x."""
from fz_teile import *
def harp():
    S=dreh((-2.6,0,0),(1,0,0),[(0,.16),(3.6,.14)],'stahl',7)+dreh((1.0,0,0),(1,0,0),[(0,.14),(.05,.34),(.5,.34),(.6,.2),(1.6,.02)],'blank',6)
    for q in(0,120,240): w=math.radians(q+90); u=c((0,math.cos(w),math.sin(w))); S+=form.kiste((0,0,0),(.01,.01,.01),'stahl')[:0]+rohr((1.5,0,0)+u*.1,(.55,0,0)+u*.62,.11,'blank',4,.03)
    S+=dreh((-2.7,0,0),(1,0,0),[(0,.26),(.25,.26),(.25,.15)],'rost',7)+ringrohr((-2.85,0,0),(0,1,0),.26,.07,'stahl',8,4)
    S+=leitung(kurve([(-2.95,0,0),(-3.7,.35,.15),(-4.5,-.30,-.1),(-5.2,.40,.2),(-6.0,.05,-.15)],4),.10,'holz',5,.07)
    for q in range(3): S+=leitung([(-5.9,.05,-.15),(-6.5,.05+.2*(q-1),-.2+.12*q)],.05,'holz',3,.02)
    return S,kn(),{}
def rak():
    S=dreh((-3.2,0,0),(1,0,0),[(0,.44),(1.4,.46)],'gelb',10,ab=.5,platten=99)+dreh((-1.8,0,0),(1,0,0),[(0,.52),(1.9,.52)],'tuerkis',10,ab=.6,platten=1.3)+dreh((.1,0,0),(1,0,0),[(0,.46),(1.3,.46),(1.4,.60),(1.9,.56),(2.7,.34),(3.2,.02)],'rot',10,ab=.4,platten=99)
    for x in(-1.8,.1): S+=dreh((x-.1,0,0),(1,0,0),[(0,.5),(0,.60),(.22,.60),(.22,.5)],'stahl',10)
    S+=flick((-.9,.50,.1),(-1,0,0),(0,0,1),.8,.5,'weiss')+scheibe((-3.2,0,0),(-1,0,0),.42,'glut',10)+dreh((-3.2,0,0),(-1,0,0),[(0,.30),(.4,.44),(.4,.36),(.05,.24)],'lauf',10)
    r=np.random.default_rng(8)
    for i,q in enumerate((45,135,225,315)): w=math.radians(q); u=c((0,math.cos(w),math.sin(w))); S+=blech(c((-2.5,0,0))+u*.85,(1,0,0),u,[(-.9,-.45),(.6,-.45),(-.1,.55*r.uniform(.8,1.2)),(-1.0,.45)],.08,['orange','grau','rost','creme'][i])
    return S,kn(SMOKE01=('CHASSIS',(-3.6,0,0))),{}
def muell():
    r=np.random.default_rng(21); G=[]; 
    for e in np.linspace(-1.45,1.45,6): G.append([c((1.9*math.cos(e)*math.cos(a),1.6*math.cos(e)*math.sin(a),1.4*math.sin(e)))*r.uniform(.8,1.12) for a in np.linspace(0,2*math.pi,9)[:-1]]); G[-1].append(G[-1][0])
    S=[Stueck(G,'rost',(0,0,0),glatt=False)]+reifen((.5,1.3,.4),1.15,.7,'gelb',ax=(.3,1,.4))+fass((-1.0,-1.1,.3),(.6,.3,.9),.62,2.3,'tuerkis')
    for i in range(9): u=r.normal(size=3); u/=np.linalg.norm(u); v=np.cross(u,r.normal(size=3)); S+=blech(u*1.6,v,np.cross(u,v),zacken(r.uniform(1.2,2.2),r.uniform(.9,1.6),r),.12,['gelb','rot','blau','creme','oliv','well'][i%6],ab=.6)
    S+=leitung(kurve([(-1.8,.4,-.6),(-2.6,.9,.3),(-1.6,1.4,1.3),(-.3,.6,1.9)]),.15,'stahl',5)+rohr((.2,-.6,.6),(1.5,-1.0,2.3),.16,'rost',5)
    return S,kn(),{}
