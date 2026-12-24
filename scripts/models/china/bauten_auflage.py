"""Sichtbare Teile der kaufbaren Aufruestungen, ein eigenes Modell ueber jedem Gebaeude:
  C  Lautsprecher   rote Masten mit grossen Trichtern an den Ecken, Trichter ueber den Toren
  P  Panzerplatten  dicke genietete Platten vor allen Hauptwaenden, orange Kanten, Eckkloetze
  I  Dachposten     Wachstand mit drehbarem Maschinengewehr (Knochen DPTURM -> DPROHR -> DPFEUER01)
  N  Reaktorkern    leuchtende Kerne unter kleinen Ockerdaechern, Leitungen, Strahlenzeichen
Auch fuer das Stahlwerk ('SW'); dessen Modell macht der Panzer-Teil, darum stehen die Teile dort am Rand der Grundflaeche."""
from bauten_teile import *; import stil
MASS_SW=(57,61)
SW_TOR=(('X',.269,40,19),)      # Ausfahrt des Panzer-Stahlwerks (panzer_werk.werk_P) bei y -26
# Aussenflaechen der Bastionen des Panzer-Generals (bauten.py), davor stehen die Platten
BASTION=dict(CC=[(-14,-18,66,76,.3,13,(('X',.5,20,10),),4)],BA=[(-6,13,56,46,.3,9,(('X',.5,14,8),),1.6)],IC=[(-10,0,62,72,.3,14,(('X',.5,18,9),),5)],NM=[(24,28,32,40,.3,12,(('X',.5,15,9),),3)])
POSTEN={}       # je Gebaeude: Drehpunkt des Gewehrs, von auflage() gesetzt
def ecken(n,B):
    e={'CC':((56,48),(-55,-58),(-55,57),(50,-56)),'BA':((31.5,39.5),(-32,-40),(-32,40)),'WF':((52,8),(-52,-56),(-52,56),(51,-54)),'AF':((78,-70),(-34,29),(78,28),(30,70)),'PC':((28,54),(-29,-53),(-29,54),(28,-52)),'SC':((48,-15),(-48,-42),(-48,42),(48,16.5)),'PP':((23.5,30),(-24,-31),(-24,30),(24,-1)),'BU':((14.6,14.6),(-14.6,-14.6),(-14.6,14.6),(14.6,-14.6)),'GC':((9.6,-9.6),(-9.6,9.6)),'ST':((9.4,9.4),(-9.4,-9.4)),'IC':((45,45),(-46,-46),(-46,46),(45,-45)),'NM':((41,51),(-41,-50),(-41,50),(41,-22)),'SW':((52,56),(-52,-56),(-52,56),(52,-56))}[n]; return e
def mast_(x,y,z,h,r):
    S=[dreh((x,y,z),(0,0,1),[(0,r*1.3),(.7,r*1.2),(1.0,r*.42),(h,r*.34)],'rotwand',10),dreh((x,y,z+h*.42),(0,0,1),[(0,r*.55),(.7,r*.55)],'gold',10)]
    for i,q in enumerate((.58,.86)): S+=[t for a in range(4) for t in lautsprecher((x+r*1.55*math.cos(a*math.pi/2+i*.785),y+r*1.55*math.sin(a*math.pi/2+i*.785),z+h*q),(math.cos(a*math.pi/2+i*.785),math.sin(a*math.pi/2+i*.785),-.10),r*(1.25-.2*i))]
    return S+zelt(x,y,r*2.3,z+h,r*1.3,6,auf=.5)+[dreh((x,y,z+h*.30),(0,0,1),[(0,r*.5),(r*1.6,r*.5)],'team',10)]
def platten(x,y,lx,ly,z,h,tor,n):
    S=[]; hh=min(h*.66,11.)
    for s,(p,q,o) in seiten_(x,y,lx,ly).items():
        a_,t=rechts_(o); L=ly if s in'xX' else lx; lo,hi=(.02,.98) if n<1.55 else (.17,.83); m=max(1,round(L*(hi-lo)/7)); e=lambda zz:-n*(zz-z)/h
        for i in range(m):
            a,b=lo+(hi-lo)*(i+.05)/m,lo+(hi-lo)*(i+.95)/m
            if any(u[0]==s and a<u[1]+u[2]/L/2+.01 and b>u[1]-u[2]/L/2-.01 for u in tor): continue
            u,v=auf_(p,q,a,b); u,v=c((*u,0.)),c((*v,0.)); z0,z1=z+.3,z+hh*(1 if i%2 else .86); g=lambda w,zz,d:w+a_*(e(zz)+d)+(0,0,zz)
            S+=[viereck(g(u,z0,2.3),g(v,z0,2.3),g(v,z1,1.7),g(u,z1,1.7),'graugruen' if i%2 else 'stahl',(*o,.1),glatt=False,platten=2.2,niet=1),viereck(g(u,z1,1.7),g(v,z1,1.7),g(v,z1,.6),g(u,z1,.6),'orange',(0,0,1),glatt=False)]+[viereck(g(w,z0,2.3),g(w,z0,.6),g(w,z1,.6),g(w,z1,1.7),'orange',tuple(t*k),glatt=False,dichte=.7) for w,k in((u,-1),(v,1))]+[dreh(g(u+(v-u)*f,zz,2.05),a_,[(0,.42),(.3,.36),(.42,.05)],'stahl',6,dichte=.7) for f in(.12,.88) for zz in(z0+hh*.2,z1-hh*.16)]
    return S
def dachposten(n,x,y,z,h,r=3.4,k=dict(farbe=(146,134,110))):
    """gemauerter oder hoelzerner Wachstand; z Fuss, h Hoehe der Plattform"""
    S=[]
    if h>1:
        for a in(1,-1):
            for b in(1,-1): S+=rohr((x+a*r*1.05,y+b*r*1.05,z),(x+a*r*.85,y+b*r*.85,z+h),.34,'holz',6)
        for q in np.arange(.08,.9,.28):
            for s,(p,w_,_) in seiten_(x,y,r*2*(1.05-.2*q),r*2*(1.05-.2*q)).items(): S+=rohr((*p,z+h*q),(*w_,z+h*(q+.22)),.17,'holz',4,enden=False)
        S+=kiste((x,y,z+h),(r*2.3,r*2.3,.5),'holz')+rohr((x-r*1.1,y-.5,z),(x-r*1.1,y-.5,z+h),.1,'holz',4)+rohr((x-r*1.1,y+.5,z),(x-r*1.1,y+.5,z+h),.1,'holz',4)+q_(x,y,z,r*1.5,r*1.5,h*.30,'backstein','xXyYZ',**k)
    z1=z+h+(.25 if h>1 else 0); g=r*1.0; S+=saecke_([(x-g,y-g),(x+g,y-g),(x+g,y+g),(x-g,y+g),(x-g,y-g)],z1,1.7,.9)+[t for a in(1,-1) for b in(1,-1) for t in rohr((x+a*g,y+b*g,z1),(x+a*g,y+b*g,z1+6.2),.2,'holzrot',5)]+dach(x,y,r*2.9,r*2.9,z1+6.0,2.4,auf=1.0,grat=.2,fig=False)+[t for v in(1,) for t in flagge(x-g,y-g,z1+4,6.5,3.6,2.4)]
    m=(x,y,z1+2.5); POSTEN[n]=m; T=[dreh((x,y,z1),(0,0,1),[(0,1.0),(.4,.9),(.5,.36),(2.4,.3)],'stahl',10),*kiste((x-.4,y,z1+2.4),(1.6,1.2,.7),'grau')]+[viereck((x+.7,y+v*.35,z1+1.5),(x+.5,y+v*1.7,z1+1.5),(x+.4,y+v*1.7,z1+4.0),(x+.6,y+v*.35,z1+4.0),st,(d,0,0),glatt=False) for v in(1,-1) for st,d in(('sand',1),('dunkel',-1))]
    R=kiste((x-.2,y,z1+2.9),(2.6,.7,.8),'dunkel')+rohr((x+1,y,z1+2.95),(x+4.4,y,z1+2.95),.2,'lauf',8)+rohr((x+1,y,z1+2.95),(x+3,y,z1+2.95),.34,'siebloch' if 'siebloch' in stil.EXTRA else 'stahl',8)+kiste((x-.2,y+.8,z1+2.7),(1.2,.8,1.0),'munition')
    return S+an(T,'DPTURM')+an(R,'DPROHR')
def knochen_posten(n):
    x,y,z=POSTEN[n]; return {'DPTURM':((x,y,z),None),'DPROHR':((x,y,z+.4),'DPTURM'),'DPFEUER01':((x+4.6,y,z+.45),'DPROHR')}
def kern(x,y,z,r=2.6,h=11.):
    S=zyl(x,y,r*1.5,z,z+1.2,'warn',16,oben='betond')+leucht((x,y,z+1.2),h-2.4,r,n=16)+zyl(x,y,r*1.3,z+h-1.2,z+h-.2,'gold',16)+zelt(x,y,r*2.0,z+h-.3,r*1.1,8,auf=.6)
    for i in range(4): a=math.pi/4+i*math.pi/2; S+=rohr((x+r*1.75*math.cos(a),y+r*1.75*math.sin(a),z),(x+r*1.5*math.cos(a),y+r*1.5*math.sin(a),z+h-.6),.32,'weiss',6)+[dreh((x+r*2.1*math.cos(a),y+r*2.1*math.sin(a),z),(0,0,1),[(0,.6),(1.6,.6),(2.2,.1)],'uran',8)]
    return S+[dreh((x,y,z+h*q),(0,0,1),[(0,r*1.12),(.35,r*1.12)],'stahl',16) for q in(.38,.56,.72)]
def auflage(n,f,B):
    """-> Stuecke; nur innerhalb von stil.fassung(f)"""
    m={'GC':(1.0,12.),'ST':(1.15,17.),'BU':(1.05,12.),'PP':(1.5,20.),'PC':(1.6,22.),'BA':(1.6,20.)}.get(n,(1.9,24.))
    if f=='C':
        S=[t for x,y in ecken(n,B) for t in mast_(x,y,.3 if n not in('GC','ST','BU') else .1,m[1],m[0])]
        if n=='ST': S+=[t for z,q,r in((24,5.4,1.7),(60.5,2.6,1.3)) for a in range(4) for t in lautsprecher((q*math.cos(a*1.571+.785),q*math.sin(a*1.571+.785),z),(math.cos(a*1.571+.785),math.sin(a*1.571+.785),-.1),r)]
        for x,y,lx,ly,z,h,tor,k in B.wand[:2]:
            if h>9 and n not in('ST','GC','BU'): S+=[t for v in(-.30,.30) for t in lautsprecher((x+lx/2+2.2-k*.7,y+v*ly,z+h*.66),(1,0,-.12),1.5)+kiste((x+lx/2+.6-k*.7,y+v*ly,z+h*.66),(1.6,.7,.7),'gold')]
        return S
    if f=='P':
        S=[t for w_ in BASTION.get(n,B.wand) for t in platten(*w_)]
        if n in('ST','SW') or not S: S+=platten(0,0,12,12,.8,9,(),0) if n=='ST' else []
        if n=='SW': S+=platten(-33,0,46.6,112.6,.35,20,SW_TOR,0)
        for x,y in ecken(n,B):
            r=min(4.2,m[0]*2.2) if n not in('GC','ST','BU') else m[0]*1.5; x,y=(x*.77,y*.77) if n=='BU' else (x,y); S+=[t for a,z in((0,0),(45,r*1.1)) for t in kiste((x,y,.2+z+r*.55),(r*1.5-a*.012*r,r*1.5-a*.012*r,r*1.1),'graugruen' if a==0 else 'sand',a,platten=1.8)]+[dreh((x,y,.2+r*2.2),(0,0,1),[(0,r*.5),(r*.8,.05)],'orange',4)]
        return S
    if f=='I':
        x,y,z=B.platz[0]
        if n in('ST','GC'): x,y,z=9.4,9.4,.1
        h={'GC':10.,'ST':22.,'BU':.0,'PP':18.,'BA':17.}.get(n,21.) if z<5 else 0.; r={'GC':2.2,'ST':2.4,'BU':2.6}.get(n,3.3); S=dachposten(n,x,y,z,h,r)
        for x,y in ecken(n,B)[1:3] if n not in('GC','ST') else (): S+=saecke_([(x-np.sign(x)*4,y),(x,y),(x,y-np.sign(y)*4)],.2,2.4,1.6)+flagge(x-np.sign(x)*1.8,y-np.sign(y)*1.8,.3,m[1]*.7,5,3)
        return S
    P=[(p,(2.7,12.)) for p in B.platz[:2]]
    if n=='GC': P=[((9.2,9.2,.1),(1.2,7.)),((9.2,-9.2,.1),(1.2,7.))]
    if n=='ST': P=[((9.2,9.2,.1),(1.4,12.)),((-9.2,-9.2,.1),(1.4,12.))]
    if n=='BU': P=[(p,(1.5,9.)) for p in B.platz[:2]]
    if n=='NM': P=[((-20,-41,5.2),(2.6,14.)),((22,-28,7.4),(2.2,11.))]
    if n=='SW': P=[((x,y,.3),(2.6,14.)) for x,y in ecken(n,B)[:3]]
    S=[t for p,(r,h) in P for t in kern(*p,r,h)]
    for (p,_),(q,_) in zip(P,P[1:]):      # Zuleitungen am Boden zu Verteilern
        for o in(p,): S+=[]
    for x,y,lx,ly,z,h,tor,k in B.wand[:2]:
        if h>6: S+=[scheibe((x+lx/2+1.3-k*.55,y+v*ly,z+h*.52),(1,0,0),min(2.4,h*.18),'strahlen',18) for v in(-.36,.36)]+[t for v in(-.36,.36) for t in rohr((x+lx/2-.4-k*.55,y+v*ly,z+h*.52),(x+lx/2+1.25-k*.55,y+v*ly,z+h*.52),min(2.4,h*.18)*1.08,'gold',18,enden=False)]
    return S
def silo_n(B):
    """Anbauten auf dem Atomsilo der MIRV (JGMIRV): vier Ockerdach-Pagoden, Schriftbaender, Fahnen"""
    for x,y in((-20,41),(-20,57),(20,41),(20,57)): B.S+=zyl(x,y,4.4,5,6.2,'warn',16,oben='betond'); pagode(B,x,y,4.0,19,2,6.2,sockel=False); B.licht.append((x+np.sign(x)*5,y,5.4,8,(200,225,255)))
    B.S+=spruch(16.0,50,10,14,2.6,'东风')+[t for y in(-48,-56) for t in flagge(-28,y,4,20)]+[t for v in(-1,1) for t in loewe(27,v*27,(1,0),1.4,z=8.4)]; B.licht.append((22,50,5.5,9,(255,120,60)))
class SW:
    """Stand-in fuer das Stahlwerk: nur die Grundflaeche"""
    def __init__(s): s.S=[]; s.licht=[]; s.teile={}; s.wand=[]; s.rauch=[]; s.fest=[]; x,y=MASS_SW; s.platz=[(x-6,-y+6,.3),(-x+6,-y+6,.3)]
