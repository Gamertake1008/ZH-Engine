"""Die elf Bauten des Generals Donner und Blitz. Jede Funktion fuellt einen Bau (Stuecke, Leuchten, Knochen, Bewegungen)."""
from bau_teile import *; from bau_teile import _wulst
NAMEN=('PAL','KRAFT','MAST','KAS','WERK','NACH','WOLK','HALLE','BLITZ','WTURM','SAEUL')
FLACH=.35
def qa(ax,g): h=math.radians(g)/2; return tuple(math.sin(h)*q for q in ax)+(math.cos(h),)
def ab(S,stufe=1):
    """faellt bei Beschaedigung (1) oder erst beim Einsturz (2) weg"""
    for s in S: s.ab=stufe
    return S
def platz(B,P,boden='hof'): B.S+=deckel(P,FLACH,boden,dichte=.62)+zug(P,[(0,-1.5),(0,FLACH)],'stein',dichte=.5)+zug(weiter(P,-1.1),[(0,FLACH),(0,FLACH+.4),(1.1,FLACH+.4),(1.1,0)],'werkstein',dichte=.7)
def anschluss(B,name,x,y,z,h=9,fuss=True):
    """Anschluss ans Netz: Lackmast mit Porzellan, Kupferklemme an der Spitze (Knochen)"""
    B.S+=(rohr((x,y,z),(x,y,z+h),.55,'lack',8,.42)+[dreh((x,y,z),(0,0,1),[(0,1.3),(.8,1.3),(1.1,.7)],'werkstein',8),dreh((x,y,z+h-.3),(0,0,1),[(0,.6),(.3,1.1),(.7,1.1),(.8,.4)],'gold',8)] if h>0 else [])+iso((x,y,z+h+.3),4.2,1.15,5)+kugel((x,y,z+h+5.0),.62,'kupfer',9); B.knochen(name,(x,y,z+h+5.2))
def rauch(B,*P): [B.knochen('SMOKE%02d'%(i+1),p) for i,p in enumerate(P)]
def ausgang(B,a,b): B.knochen('EXITSTART',(*a,.3)); B.knochen('EXITEND',(*b,.3))
def zierfries(P,z0,z1,**k): return zug(P,[(.12,z0),(.12,z1)],'leiwen',**k)
def rundsaal(B,x,y,r,z,h,n=16,gang=2.6,sae=16,tor=(0,)):
    P=neck(n,r,x,y); S=B.S; S+=zug(P,[(0,z),(0,z+h)],'lackwand',feld=99)+zug(neck(n,r+gang+.6,x,y),[(0,z+h-1.7),(0,z+h-.1)],'konsole')+zug(neck(n,r,x,y),[(gang+.6,z+h-1.7),(0,z+h-1.7)],'untersicht',dichte=.4)
    v=saeule((0,0,0),h-1.4,.75)
    for i in range(sae): a=2*math.pi*(i+.5)/sae; S+=kopie(v,(x+(r+gang)*math.cos(a),y+(r+gang)*math.sin(a),z))
    for i in range(n):
        o=aus_(P,i)[:2]; m=(P[i]+P[(i+1)%n])/2; d=(P[(i+1)%n]-P[i])*.38; u,w_=(.0,.82) if i in tor else (.22,.80)
        S.append(viereck((*(m-d+o*.12),z+h*u),(*(m+d+o*.12),z+h*u),(*(m+d+o*.12),z+h*w_),(*(m-d+o*.12),z+h*w_),'tuer' if i in tor else 'fenster',(*o,0),glatt=False,n=1)); B.wandlicht.append((m+o*.5,o,np.linalg.norm(d)*2,z,h)) if i not in tor else None
    B.schatten.append((x,y,r+gang,0,z,1))
def ringdach(x,y,r,ri,z,h,rw,n=28,**k): return dach(neck(n,r,x,y),neck(n,ri,x,y),z,h,neck(n,rw,x,y),rund=True,**k)
def kreis(x,y,r,a,b,n=20): return [(x+r*math.cos(math.radians(q)),y+r*math.sin(math.radians(q))) for q in np.linspace(a,b,n)]
def schlange(x,y,r,z0,z1,g,a0=0,um=1.5,kopf=(3.5,2),dreh_=1,n=52,**k):
    """Drache, der sich um eine Saeule windet; der Kopf loest sich nach aussen"""
    m=int(um*6)+1; P=[(x+r*math.cos(math.radians(a0+dreh_*360*um*t)),y+r*math.sin(math.radians(a0+dreh_*360*um*t)),z0+(z1-z0)*t) for t in np.linspace(0,1,m)]; a=math.radians(a0+dreh_*360*um); e=c((math.cos(a),math.sin(a),0)); f=c((-math.sin(a),math.cos(a),0))*dreh_; p=c(P[-1]); P+=[tuple(p+e*kopf[0]*.35+f*kopf[0]*.9+(0,0,kopf[1]*.7)),tuple(p+e*kopf[0]*1.0+f*kopf[0]*1.4+(0,0,kopf[1])),tuple(p+e*kopf[0]*1.7+f*kopf[0]*1.5+(0,0,kopf[1]*.8))]
    return drache(P,g,achse=(x,y),n=n,**k)
# ================================================================ Palast des Donners
def PAL():
    B=Bau(); S=B.S; platz(B,recht(55,50)); x,y=-17,-13
    B.schatten+=[(x,y,34,0,FLACH,1)]; z=FLACH
    for i,r in enumerate((34,29,24)):
        P=neck(32,r,x,y); terrasse(B,P,z,z+2.7,boden='werkstein',innen=neck(32,r-6.5,x,y)); z+=2.7
        for a,b in((17-i*0,163),(197,343)): S+=gelaender(kreis(x,y,r-.5,a,b,11),z)
    S+=deckel(neck(32,18,x,y),z,'hof',dichte=.8)
    S+=treppe((x+33.6,y),11,FLACH,z,0,tiefe=1.15)+[viereck((x+22,y-5.6,z+.02),(x+33.7,y-5.6,z+.02),(x+33.7,y+5.6,z+.02),(x+22,y+5.6,z+.02),'werkstein',(0,0,1)),viereck((x+15,y-2.4,z+.08),(x+33.7,y-2.4,z+.08),(x+33.7,y+2.4,z+.08),(x+15,y+2.4,z+.08),'team',(0,0,1))]+[t for v in(1,-1) for t in zug(c([(x+33.7,y+v*5.6-.01),(x+33.7,y+v*5.6+.01),(x+22,y+v*5.6+.01),(x+22,y+v*5.6-.01)]),[(0,FLACH),(0,z)],'stein',seiten=(1,3))]
    rundsaal(B,x,y,15,z,8.4)
    z+=8.4; S+=ringdach(x,y,21.5,11.6,z,4.6,18,rippe=1.8); z+=4.4; S+=[dreh((x,y,z-.3),(0,0,1),[(0,12.4),(1.0,12.4),(1.2,11.2),(1.25,9.6)],'team',28)]+spule((x,y,z+.7),10.6,9.0,11,32)+[t for i in range(8) for t in rohr(*[(x+11.2*math.cos(i*math.pi/4),y+11.2*math.sin(i*math.pi/4),z+q) for q in(.8,9.6)],.5,'porzellan',6,enden=False,dichte=.5)]
    z+=9.7; S+=ringdach(x,y,15.4,7.6,z,4.6,11.5,rippe=1.7); z+=4.4; S+=[dreh((x,y,z-.3),(0,0,1),[(0,8.3),(.9,8.3),(1.1,7.2),(1.15,6.2)],'team',24)]+spule((x,y,z+.6),6.9,8.2,10,28)+[t for i in range(6) for t in rohr(*[(x+7.4*math.cos(i*math.pi/3),y+7.4*math.sin(i*math.pi/3),z+q) for q in(.7,8.8)],.42,'porzellan',6,enden=False,dichte=.5)]
    z+=8.9; S+=ringdach(x,y,10.8,.7,z,8.0,7.6,rippe=1.6,bauch=.30); S+=knauf((x,y,z+7.9),2.3); spitze=z+7.9+2.3*5
    # zwei Drachenspulen vor der Treppe, Lichtbogen dazwischen
    M=[]
    for v in(1,-1):
        X,Y=36,y+v*20.5; S+=zug(neck(8,7.4,X,Y),[(0,FLACH),(0,2.4),(-.5,2.9)],'stein')+deckel(neck(8,6.9,X,Y),2.9,'werkstein'); B.schatten.append((X,Y,7,0,FLACH,1)); S+=teslaspule((X,Y,2.9),4.0,19,13,20,kopf='kugel'); d,m=schlange(X,Y,5.4,4,17.5,.95,a0=-90 if v>0 else 90,um=1.25,dreh_=-1 if v>0 else 1,kopf=(2.4,3.4)); S+=d; M.append(c((X,Y,24.6)))
    g=B.leuchte(); g.blitz(M[0]-(0,3.2,0),M[1]+(0,3.2,0),.75,.10,14,4); [g.schein(m,6.5,st=.45) for m in M]; g=B.leuchte(); g.schein((x,y,spitze-6.2),5,st=.5); g.ring((x,y,34.5-7),10.9,1.6,st=.0)
    # Torhaus fuer die Baufahrzeuge
    W=halle(B,-30,35.5,17,10.4,FLACH,12.6,tor=(0,15,11),feld=5.6); S+=walm(22,15,13.0,8.2,-30,35.5,wand=W,first='team',fh=1.3)+tafel((-9.2,35.5,13.6),(1,0),7.4,3.2); ausgang(B,(-20,35.5),(56,35.5))
    S+=[viereck((-13,28,FLACH+.03),(54,28,FLACH+.03),(54,43,FLACH+.03),(-13,43,FLACH+.03),'werkstein',(0,0,1),dichte=.5,farbe=(120,126,138))]
    S+=trafo(-46,-44,FLACH,9,5.5,6,90)+trafo(-34,-45,FLACH,9,5.5,6,90)*0; anschluss(B,'LEITUNG01',-49,6,FLACH,17); S+=[t for q in(-1,0,1) for t in kabel((-49,6,19),(-46+q*.5,-44+q*3.4,9.6),2.5,.13)][:1]+kabel((-49,6,20.5),(-30,35.5,22),1.0,.16)
    for q in((46,-46),(48,24),(10,46.5),(4,24)): leuchtsaeule(B,*q)
    S+=ab(banner(50,-28,FLACH,17,4.4))+banner(50,2,FLACH,17,4.4)+ab(banner(22,-46,FLACH,17,4.4)); rauch(B,(x+9,y+6,30),(x-6,y-9,40),(-28,34,20)); B.fest=[(x,y,9)]; [schutt(B,*q) for q in((14,-34,7,1),(-30,20,6,2),(30,10,5,3))]; ab([s for s in S if 0]); return B
# ================================================================ Donnerkraftwerk
def KRAFT():
    B=Bau(); S=B.S; platz(B,recht(40,40)); H_=[]
    for i,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        X,Y=u*24,v*24; S+=zug(neck(8,11.6,X,Y),[(0,FLACH),(0,2.6)],'stein')+zug(neck(8,11.0,X,Y),[(.6,2.6),(.6,3.4),(0,3.4)],'werkstein')+deckel(neck(8,11.1,X,Y),3.4,'hof',dichte=.8)+zierfries(neck(8,11.6,X,Y),.8,2.2); B.schatten+=[(X,Y,11.4,0,FLACH,1),(X,Y,8,0,3.4,1)]
        q=teslaspule((X,Y,3.4),6.6,27,17,26,ring=1.5); S+=ab(q[-2:],2)+q[:-2]; B.schutt+=deckel(neck(16,6.6,X,Y),27.6,'dunkel'); H_.append(c((X,Y,31.5)))
        S+=[t for a in(45,135,225,315) for t in iso((X+9.3*math.cos(math.radians(a)),Y+9.3*math.sin(math.radians(a)),3.4),3.4,.9,4)]
    # Maschinenhaus in der Mitte: Trommel-Generator unter offenem Dach
    P=recht(12.5,12.5); terrasse(B,P,FLACH,3.6); B.schatten.append((0,0,12.5,12.5,FLACH,0)); v=saeule((0,0,0),12.6,.85)
    for a in(-1,1):
        for b in(-1,1): S+=kopie(v,(a*10,b*10,3.6))
    S+=zug(recht(10.9,10.9),[(0,14.4),(0,16.2)],'konsole')+zug(recht(10,10),[(.9,14.4),(-.9,14.4),(-.9,16.2)],'untersicht',dichte=.4)
    S+=dach(recht(15.5,15.5),recht(4.4,4.4),16.2,4.6,recht(10.9,10.9),auf=2.2,rippe=1.75)+zug(recht(4.2,4.2),[(.5,20.6),(.5,21.4),(0,21.4),(0,23.6)],'lackwand',feld=4)+zug(recht(4.4,4.4),[(0,21.2),(0,21.5)],'gold')+dach(recht(7.4,7.4),recht(.5,.5),23.6,5.6,recht(4.2,4.2),auf=1.7,rippe=1.7)+knauf((0,0,29),1.7)
    T=kopie(trommel(4.8,11.5,30,dreh_=90),(0,0,9.0),R=richte((0,1,0))); S+=T+[t for v in(1,-1) for t in rohr((0,v*5.8,9),(0,v*11.4,9),.7,'eisen',9)+kiste((0,v*9,5.8),(3.4,2,4.4),'eisen',farbe=(58,66,92))+_wulst((0,v*7.4,9),2.1,.45,'kupfer',18,6,(0,1,0))]+kiste((0,0,4.3),(8.6,9,1.4),'eisen',farbe=(58,66,92),seiten='xXyYZ')
    S+=treppe((12.5,0),8,FLACH,3.6)
    for i,h in enumerate(H_):       # Sammelschienen von den Spulen zum Dachkranz
        d=c((*(-h[:2]),0.)); d/=np.linalg.norm(d); a=h+d*7.4; b=c((*(-d[:2]*7.4),25.4)); S+=ab(schlauch(kurve([a,(a+b)/2+(0,0,2.4),b],9),.5,'kupfer',7),1 if i==0 else 2)+iso((*(-d[:2]*8.6),19.8),5.4,.9,5,ax=(*(d[:2]*.12),1))
    # Steuerhaus und Ausleitung
    W=halle(B,31.5,0,4.4,7.4,FLACH,7,tor=(0,4,5.4),feld=4.6,gang=1.0,r=.45); S+=walm(8.0,11.4,7.35,4.6,31.5,0,wand=W,fh=.9)
    X=-35
    for v in(1,-1): S+=rohr((X,v*10,FLACH),(X,v*9,25),1.0,'lack',9,.75)+[dreh((X,v*10,FLACH),(0,0,1),[(0,2.),(1.4,2.),(1.8,1.1)],'werkstein',9)]; anschluss(B,'LEITUNG0%d'%(1 if v>0 else 2),X,v*9,25.4,0)
    S+=kiste((X,0,24.4),(1.5,24,1.6),'lack')+kiste((X,0,19.6),(1.1,20,1.1),'lack')+kiste((X,0,22),(.4,16.6,3.6),'leiwen',seiten='xXyYzZ')+walm(2.6,7.6,25.4,2.4,X,0,wand=recht(.8,5,X,0),kurz=.9,fh=.6,auf=.8,rippe=1.4)
    for q in(-5.4,0,5.4): S+=iso((X,q,19),3.6,.8,4,ax=(0,0,-1))+kabel((X,q,15.4),(X+9,q*2.7+(3 if q>0 else -3 if q<0 else 0),8.6 if q else 9.2),1.2,.14)*(1 if q else 0)
    S+=trafo(-24,0,FLACH,10,6,6.4,90)
    g=B.leuchte(); g.blitz(H_[0]+(0,-10,1),H_[3]+(0,10,1),.75,.13,11,7); g=B.leuchte(); [g.schein(h+(0,0,1),8,st=.34) for h in H_]; g=B.leuchte(); [g.ring((h[0],h[1],8.2),7.3,1.5,st=.55) for h in H_]
    for q in((37,18),(37,-18),(-37,28),(-37,-28)): leuchtsaeule(B,*q)
    S+=banner(37,11.5,FLACH,14,3.6)+ab(banner(37,-15,FLACH,14,3.6)); rauch(B,(22,22,33),(-24,-22,30),(2,-3,22)); schutt(B,8,24,6,4); schutt(B,-10,-26,6,5); B.fest=[(X,9,4),(X,-9,4)]; B.schatten.append((X,0,1,10,FLACH,0)); return B
# ================================================================ Hochspannungsmast
def MAST():
    B=Bau(); S=B.S; S+=zug(recht(4.6,7),[(0,-1.5),(0,1.3)],'stein')+zug(recht(4.2,6.6),[(.4,1.3),(.4,1.7),(0,1.7)],'werkstein')+deckel(recht(4.3,6.7),1.7,'werkstein')+zierfries(recht(4.6,7),.35,1.15); Y=lambda z:4.6-2.0*(z-1.7)/40
    for v in(1,-1):
        S+=rohr((0,v*4.6,1.7),(0,v*Y(41),41),.78,'lack',10,.52)+[dreh((0,v*4.6,1.7),(0,0,1),[(0,1.5),(.9,1.5),(1.2,1.25),(1.8,1.25),(2.2,.8)],'blauweiss',10,g=1.2)]+[dreh((0,v*Y(z),z),(0,0,1),[(0,.7),(0,1.0),(.5,1.0),(.5,.7)],'gold',10) for z in(8,20,31)]
        for u in(1,-1): S+=rohr((u*3.4,v*4.6,1.7),(0,v*Y(11),11),.30,'lack',6)      # Streben laengs
    # unterer Torbalken mit Tafel, Porzellan darunter
    def querdach(z,ay,ax=2.3,h=2.0): return walm(ax,ay,z,h,wand=recht(.7,ay*.62),kurz=.9,fh=.55,auf=.9,rippe=1.15,traufe=.5,grat=.22)
    S+=kiste((0,0,15.6),(1.1,11.6,1.1),'lack')+kiste((0,0,12.6),(.8,9.4,.8),'lack')+tafel((.35,0,14.1),(1,0),4.6,2.2)+tafel((-.35,0,14.1),(-1,0),4.6,2.2)+kiste((0,0,16.4),(1.8,9,.5),'konsole',seiten='xXyYz')+querdach(16.9,6.6)
    # Traverse mit den Leitungen
    S+=kiste((0,0,27.4),(1.2,14,1.1),'lack')+kiste((0,0,28.1),(1.5,14.3,.3),'gold')+kiste((0,0,24.4),(.7,7.8,.7),'lack')+querdach(29.2,3.9,2.0,1.8)+kiste((0,0,28.7),(1.4,5,.8),'konsole',seiten='xXyYz')
    for v in(1,-1): S+=schlauch(kurve([(0,v*Y(24),22.6),(0,v*4.6,24.6),(0,v*6.4,26.9)],7),.28,'gold',6); S+=iso((0,v*6.1,28.2),4.6,1.0,6)+kugel((0,v*6.1,33.2),.6,'kupfer',9); B.knochen('LEITUNG0%d'%(1 if v>0 else 2),(0,v*6.1,33.4)); S+=iso((0,v*6.1,26.9),3.0,.75,4,ax=(0,0,-1))
    for a,b in((17.5,24),(33,39)): S+=[t for v in(1,-1) for t in rohr((0,v*Y(a),a),(0,-v*Y(b),b),.16,'gold',5)]
    S+=kiste((0,0,38.8),(1.0,7,.9),'lack')+kiste((0,0,39.7),(1.3,5.4,.7),'konsole',seiten='xXyYz')+querdach(40.1,4.6,2.2,2.2)+spule((0,0,42.2),.8,2.4,6,12)+knauf((0,0,44.4),.62,9)
    S+=[Stueck([[(.7*u,b,12.0-t*6.5+.25*math.sin(b*2+t*3)*0) for t in(1,.5,0)] for b in(-1.7,0,1.7)],'banner',('dir',u,0,0)) for u in(.6,-.6)]
    g=B.leuchte(); [g.schein((0,v*6.1,32.6),2.6,st=.55) for v in(1,-1)]; g.schein((0,0,46),2.6,st=.45); B.licht=[(0,0,.3,8)]; rauch(B,(0,3,18),(0,-3,30),(0,0,41)); B.neigung=.19; B.beulen=[(2,5,18,5,1.8),(-1,-5,30,4,1.6),(0,2,42,4,1.4)]; B.verlust=[(1.2,4.5,18,3.2),(0,-3,30.5,2.4),(0,-6.1,31,3.4),(-3,-4.6,6,3)]; schutt(B,3,3,3.2,3); return B
# ================================================================ Kaserne
def KAS():
    B=Bau(); S=B.S; platz(B,recht(35,30))
    for v in(1,-1):      # zwei lange Mannschaftshaeuser, First nach vorn
        y=v*19.6; W=halle(B,-1,y,28.5,6.2,FLACH,8.4,fenster=(0,1,2,3),feld=6.4,gang=1.3,r=.5); S+=satteldach(32,10,8.75,6.6,-1,y,fh=1.2)
        S+=wandtuch((28.6,y,8),(1,0),3.4,5.6)
    # Wachturm hinten in der Mitte: drei Geschosse, Durchgang nach vorn
    x=-17; W=halle(B,x,0,11.5,9,FLACH,10,tor=(0,7,7.6),feld=5.2,gang=1.3); S+=dach(recht(16.4,13.6,x,0),recht(8.6,6.6,x,0),10.35,4.0,W,auf=2.)+zug(recht(7.8,5.8,x,0),[(0,13.8),(0,19.2)],'lackwand',feld=4)+zug(recht(8.2,6.2,x,0),[(0,17.6),(0,19.1)],'konsole')
    P=recht(7.8,5.8,x,0)
    for i in range(4): o=aus_(P,i)[:2]; m=(P[i]+P[(i+1)%4])/2; L=np.linalg.norm(P[(i+1)%4]-P[i]); d=(P[(i+1)%4]-P[i])/L; S.append(viereck((*(m-d*L*.4+o*.15),14.8),(*(m+d*L*.4+o*.15),14.8),(*(m+d*L*.4+o*.15),17.4),(*(m-d*L*.4+o*.15),17.4),'fenster',(*o,0),glatt=False,n=3)); B.wandlicht.append((m+o*.5,o,L*.8,14.2,3.6))
    S+=walm(12.2,10.2,19.2,6.6,x,0,wand=recht(8.2,6.2,x,0),auf=2.2,fh=1.3)+spule((x,0,25.6),2.1,4.6,9,18)+_wulst((x,0,31),2.6,.8,'elektrode',20,7,(0,0,1))+[dreh((x,0,30.2),(0,0,1),[(0,2.2),(.5,2.2),(1.0,.5),(4.4,.05)],'gold',14)]
    S+=tafel((x+12.4,0,9.6),(1,0),6.2,2.7); B.knochen('DOOR',(x+11.7,0,FLACH)); ausgang(B,(x+8,0),(36,0))
    # Uebungsgasse: Blitzpfaehle, Waffenstaender, Tor
    S+=[viereck((-4,-4,FLACH+.04),(34,-4,FLACH+.04),(34,4,FLACH+.04),(-4,4,FLACH+.04),'werkstein',(0,0,1),dichte=.5,farbe=(118,124,136)),viereck((-4,-1.5,FLACH+.08),(34,-1.5,FLACH+.08),(34,1.5,FLACH+.08),(-4,1.5,FLACH+.08),'team',(0,0,1),dichte=.5)]
    g=B.leuchte()
    for i,(X,v) in enumerate(((2,1),(11,-1),(11,1),(2,-1))):
        Y=v*7.6; S+=[dreh((X,Y,FLACH),(0,0,1),[(0,1.3),(.7,1.3),(.9,.5),(3.2,.42)],'lack',8)]+spule((X,Y,FLACH+2.2),.75,2.6,7,12)+kugel((X,Y,FLACH+5.7),.75,'elektrode',9)
    g.blitz((2,-7.6,6.2),(11,-7.6,6.2),.4,.12,7,3)
    for v in(1,-1):
        S+=kiste((20,v*8.2,3.4),(7,.3,.35),'lack')+[t for u in(-3,3) for t in rohr((20+u,v*8.2,FLACH),(20+u,v*8.2,4.2),.2,'lack',5)]+[t for u in range(6) for t in rohr((17.4+u*1.05,v*7.4,FLACH),(17.4+u*1.05,v*8.4,6.2),.12,'gold',4)+kugel((17.4+u*1.05,v*8.45,6.4),.26,'kupfer',6)]
    x=31
    for v in(1,-1): S+=kopie(saeule((0,0,0),12.4,.95),(x,v*6.4,FLACH))+[dreh((x,v*6.4,FLACH),(0,0,1),[(0,1.9),(1.6,1.9),(2.2,1.0)],'blauweiss',10)]
    S+=kiste((x,0,11.4),(1.2,18,1.3),'lack')+kiste((x,0,8.9),(.9,13.6,.9),'lack')+tafel((x+.4,0,10.2),(1,0),4.8,2.3)+kiste((x,0,12.4),(2,14,.8),'konsole',seiten='xXyYz')+walm(3.4,9.6,12.9,2.8,x,0,wand=recht(1,7,x,0),kurz=.9,fh=.8,auf=1.3,rippe=1.4)
    for v in(1,-1): S+=iso((x,v*8.4,12),2.6,.7,4)*0
    anschluss(B,'LEITUNG01',-32,0,FLACH,19); S+=kabel((-32,0,21),(-19,0,29),.8,.14)
    g=B.leuchte(); g.schein((-17,0,31.6),6,st=.45); rauch(B,(-17,4,20),(10,19,14),(-14,-19,14)); [leuchtsaeule(B,*q) for q in((33,-11),(33,11))]; schutt(B,8,10,4,2); schutt(B,-26,-10,4,6); B.schatten.append((31,0,1.5,8,FLACH,0)); return B
# ================================================================ Spulenwerk
def bogen(x0,x1,R,zm,stil,w=0,wulst_=.0,y=0,a=38,n=30,innen=False,**k):
    """liegende Spule: Mantel um die x-Achse, unten offen ab Winkel a unter der Waagrechten"""
    W=np.radians(np.linspace(-a,180+a,n+1)); pr=[(x0,R),(x1,R)] if not w else [q for i in range(w) for q in((x0+(x1-x0)*(i+.04)/w,R-wulst_),(x0+(x1-x0)*(i+.28)/w,R),(x0+(x1-x0)*(i+.72)/w,R))]+[(x1,R-wulst_)]
    return [Stueck([[(x,y+r*math.cos(q),max(.3,zm+r*math.sin(q))) for q in W] for x,r in pr],stil,('gegen',(x0+x1)/2,y,zm) if innen else ((x0+x1)/2,y,zm),w=w,**k)]
def kranz(x0,x1,R,r,zm,stil,a=38,n=30,**k):
    """Flansch: Ring zwischen r und R"""
    W=np.radians(np.linspace(-a,180+a,n+1)); f=lambda x,q:[(x,q*math.cos(t),max(.3,zm+q*math.sin(t))) for t in W]; return bogen(x0,x1,R,zm,stil,a=a,n=n,**k)+[Stueck([f(x1,r),f(x1,R)],stil,('dir',1,0,0),**k),Stueck([f(x0,r),f(x0,R)],stil,('dir',-1,0,0),**k)]
def WERK():
    B=Bau(); S=B.S; platz(B,recht(50,45)); R,zm=17.,9.; X0,X1=-43,28
    S+=bogen(X0,X1,15.2,zm,'dunkel',innen=True,dichte=.5)+[viereck((X0,-14,FLACH+.05),(49,-14,FLACH+.05),(49,14,FLACH+.05),(X0,14,FLACH+.05),'piste',(0,0,1),dichte=.7)]
    for a,b in((-40,-20),(-15.5,3.5),(8,26)): S+=bogen(a,b,R,zm,'kupfer',12,.95,dichte=1.1)
    for a,b in((-43,-40),(-20,-15.5),(3.5,8)):
        S+=kranz(a,b,18.6,16,zm,'blauweiss',g=3.4)
        S+=kranz(a+.4,b-.4,19.1,18.4,zm,'gold')
    S+=[Stueck([[(X0,16*math.cos(q),max(.3,zm+16*math.sin(q))) for q in np.radians(np.linspace(-38,218,25))],[(X0,0,zm)]*25],'dunkel',('dir',1,0,0),dichte=.4)]+[Stueck([[(X0-.1,16.5*math.cos(q),max(.3,zm+16.5*math.sin(q))) for q in np.radians(np.linspace(-38,218,25))],[(X0-.1,0,zm)]*25],'lackwand',('dir',-1,0,0),feld=99)]
    # Leiterstaebe ueber dem Ruecken der Spule, mit Porzellanstuetzen
    for q in(68,112): e=c((0,math.cos(math.radians(q)),math.sin(math.radians(q)))); S+=rohr((X0+2,*(e[1:]*21.6+(0,zm))),(26,*(e[1:]*21.6+(0,zm))),.45,'kupfer',7)+[t for x in(-41.5,-17.7,5.7) for t in iso((x,*(e[1:]*18.6+(0,zm))),2.8,.8,3,ax=tuple(e))]
    # Seitenschiffe mit Pultdaechern
    for v in(1,-1):
        y=v*28.5; W=halle(B,-9,y,31,9,FLACH,9.4,fenster=(1,) if v>0 else (3,),feld=6.6,gang=1.4,r=.55); P=recht(35.4,14,-9,y); In=recht(31,.4,-9,v*19.4); S+=dach(P,In,9.75,7.6,W,auf=2.0)+kiste((-9,v*19.4,17.7),(62,1.3,1.2),'team',seiten='xXyYZ')
        S+=wandtuch((22.3,y,8.6),(1,0),4.4,6.4)
    # Torwand vorn
    t=c([(-11.2,.3),(-11.2,15.2),(11.2,15.2),(11.2,.3)]); x=28
    S+=kranz(26,29.4,20.6,15.2,zm,'lack',n=30)+[viereck((29.45,v*11.3,.3),(29.45,v*22,.3),(29.45,v*22,17.4),(29.45,v*11.3,17.4),'lackwand',(1,0,0),glatt=False,feld=5.3) for v in(1,-1)]+[viereck((29.45,-22,15.4),(29.45,22,15.4),(29.45,22,19.2),(29.45,-22,19.2),'leiwen',(1,0,0),glatt=False)]+[t for v in(1,-1) for t in kiste((27.8,v*22,9.8),(3.6,1.0,19.2),'lack',seiten='xXyYZ')]
    S+=[Stueck([[(29.0,20.4*math.cos(q),zm+20.4*math.sin(q)) for q in np.radians(np.linspace(28,152,17))],[(29.0,20*math.cos(q),19) for q in np.radians(np.linspace(28,152,17))]],'lack',('dir',1,0,0))]+scheibe_blitz((29.6,0,23.4),(1,0,0),3.9)
    S+=rahmen((29.3,0,.3),(1,0),22.4,15.0,1.0)+[t for v in(1,-1) for t in kiste((30.9,v*12,16.3),(.6,24,.5),'eisen')]+kiste((31.2,0,17.6),(3.4,46.5,.7),'konsole')*0
    # Schutzdach ueber dem Tor, seitlich Tortuerme
    for v in(1,-1):
        y=v*28.5; S+=zug(recht(5.6,5.6,34,y),[(.8,FLACH),(.8,3),(0,3.6)],'stein')+zug(recht(5.6,5.6,34,y),[(0,3.4),(-.9,14)],'lackwand',feld=4)+zug(recht(4.9,4.9,34,y),[(0,12.6),(0,14)],'konsole')+dach(recht(8.2,8.2,34,y),recht(3.2,3.2,34,y),14,2.8,recht(4.9,4.9,34,y),auf=1.7,rippe=1.6)+spule((34,y,16.6),2.8,7.4,11,20)+dach(recht(5.4,5.4,34,y),recht(.4,.4,34,y),24.2,4.2,recht(3.,3.,34,y),auf=1.4,rippe=1.45)+knauf((34,y,28.2),1.25); B.schatten.append((34,y,6,6,FLACH,0)); S.append(viereck((39.75,y-2,5),(39.75,y+2,5),(39.4,y+2,11.4),(39.4,y-2,11.4),'fenster',(1,0,0),n=1)); B.wandlicht.append((c((40.2,y)),c((1,0)),4,4,8))
    for v in(1,-1):
        T=kiste((30.35,v*5.7,7.7),(.7,11.4,14.8),'tuer',seiten='xX')+kiste((30.35,v*5.7,7.7),(.7,11.4,14.8),'eisen',seiten='yYzZ',dichte=.5)+[dreh((30.7,v*1.6,7.4),(1,0,0),[(0,.9),(.3,.9),(.5,.3)],'gold',12)]; k_='TOR0%d'%(1 if v<0 else 2)
        for s in T: s.knochen=k_
        S+=T; B.knochen(k_,(30.35,v*11.4,.3))
    e=[.5-.5*math.cos(math.pi*min(1,max(0,(i-2)/41))) for i in range(45)]; B.anim={'AUF':(45,{'TOR01':[('Y',[-11.2*q for q in e])],'TOR02':[('Y',[11.2*q for q in e])]}),'ZU':(45,{'TOR01':[('Y',[-11.2*q for q in e[::-1]])],'TOR02':[('Y',[11.2*q for q in e[::-1]])]})}
    ausgang(B,(-6,0),(52,0)); anschluss(B,'LEITUNG01',-46.5,-22,FLACH,20); S+=trafo(-46,-34,FLACH,9,5,6,90)+trafo(-46,34,FLACH,9,5,6,90)+kabel((-46.5,-22,22),(-41.5,-8,29),1,.16)
    g=B.leuchte(); [g.ring((x,0,zm),17.15,3.2,ax=(1,0,0),st=.0) for x in()]; g.blitz((-17.7,-7,30.6),(5.7,-7,30.6),.6,.09,12,5); g=B.leuchte(); [g.schein((34,v*28.5,31),4.5,st=.5) for v in(1,-1)]
    B.schatten+=[(-8,0,35,16,FLACH,0)]; [leuchtsaeule(B,*q) for q in((47,17),(47,-17),(47,41),(47,-41))]; S+=ab(banner(46,-24,FLACH,16,4))+banner(46,24,FLACH,16,4); rauch(B,(-30,6,26),(0,-8,26),(-8,27,17)); schutt(B,40,-36,5,2); schutt(B,-32,40,4,8); B.fest=[(30,0,13)]; return B
# ================================================================ Nachschubhof
_krug=[]
def krug(p,g=1.):
    """riesige Leidener Flasche: bemaltes Porzellan, Kupferbelag, Kugelelektrode"""
    if not _krug: _krug.extend([dreh((0,0,0),(0,0,1),[(0,5.4),(.8,5.4),(1.0,4.6),(2.0,5.0)],'werkstein',24),dreh((0,0,2.0),(0,0,1),[(0,4.8),(3.,5.9),(6.4,6.3)],'kupfer',24,w=9),dreh((0,0,8.4),(0,0,1),[(0,6.4),(1.6,6.5),(4,6.2),(6.2,5.0),(7.6,3.6),(8.2,3.4)],'blauweiss',24,g=4.6),dreh((0,0,8.2),(0,0,1),[(-.3,6.3),(0,6.7),(.5,6.7),(.7,6.4)],'gold',24),dreh((0,0,16.6),(0,0,1),[(0,3.4),(.2,4.0),(1.0,4.0),(1.3,3.0),(1.9,1.4),(1.95,.3)],'lack',20),*rohr((0,0,18.2),(0,0,21),.42,'kupfer',8),*kugel((0,0,22),1.5,'elektrode',14)])
    return kopie(_krug,p,g=g)
def stapel(S,x,y,z,g,muster,a=0):
    if '_k' not in globals(): globals()['_k']=kiste((0,0,1.5),(3,3,3),'kiste',seiten='xXyYZ')
    for i,n in enumerate(muster):
        for j in range(n): S+=kopie(_k,(x+math.cos(math.radians(a))*(j-(n-1)/2+.0)*g*1.08,y+math.sin(math.radians(a))*(j-(n-1)/2)*g*1.08,z+i*g),a+(i*7+j*4)%9-4,g/3)
def NACH():
    B=Bau(); S=B.S; platz(B,recht(45,40))
    # Speicher hinten: Saal auf Steinsockel mit Laderampe
    x=-26; P=recht(15.5,18.5,x,0); terrasse(B,P,FLACH,3.2,gel=()); B.schatten.append((x,0,15.5,18.5,FLACH,0)); W=halle(B,x-1,0,11,14.6,3.2,9.6,tor=(0,13,7.8),feld=5.6); S+=dach(recht(16.6,20.4,x-1,0),recht(8,11.4,x-1,0),12.8,4.2,W,auf=2.1)+zug(recht(7.4,10.8,x-1,0),[(0,16.8),(0,20)],'fenster',n=6)+zug(recht(7.4,10.8,x-1,0),[(.4,20),(.4,20.7)],'konsole')+walm(11.4,14.6,20.6,6.2,x-1,0,wand=recht(7.8,11.2,x-1,0),auf=2.0,fh=1.3)
    for o,m,L in(((1,0),(x+6.6,0),18),((0,1),(x-1,11),12),((0,-1),(x-1,-11),12)): B.wandlicht.append((c(m,float)+c(o)*.4,c(o,float),L,16.6,3.4))
    S+=tafel((x+13.2,0,12.6),(1,0),7,3)+[viereck((x+15.4,-6,3.2),(x+15.4,6,3.2),(x+22.5,6,FLACH+.05),(x+22.5,-6,FLACH+.05),'werkstein',(.4,0,1))]+[Stueck([[(x+15.4,v*6,.3),(x+15.4,v*6,3.2)],[(x+22.5,v*6,.3),(x+22.5,v*6,.4)]],'stein',('dir',0,v,0),glatt=False) for v in(1,-1)]
    # sechs Leidener Flaschen, mit Kupferschiene verbunden
    g=B.leuchte(); K_=[]
    for v in(1,-1):
        for i,X in enumerate((-35,-20,-5)): q=krug((X,v*30,FLACH)); S+=q; K_.append((X,v*30,22.3)); B.schatten.append((X,v*30,5.6,0,FLACH,1))
        for a,b in zip(K_[-3:],K_[-2:]): S+=schlauch(kurve([a,(c(a)+c(b))/2+(0,0,1.6),b],7),.36,'kupfer',7)
        S+=zug(recht(23,8.2,-20,v*30),[(0,FLACH),(0,.9),(-.9,.9),(-.9,FLACH)],'werkstein',dichte=.6)
        g.schein((-5,v*30,22.4),5.5,st=.5)
    g=B.leuchte(); g.blitz((-20,-30,23.9),(-5,-30,23.9),.5,.10,9,8)
    S.append(scheibe((24,0,FLACH+.07),(0,0,1),12,'landekreis',32,uv=('x','y')))
    # Schwenkkran mit Drachenkopf am Ausleger
    X,Y=12,-31; S+=[dreh((X,Y,FLACH),(0,0,1),[(0,4.2),(1.4,4.2),(1.8,2.4)],'werkstein',16)]+rohr((X,Y,1.5),(X,Y,19),1.1,'lack',10,.8)+[dreh((X,Y,18.6),(0,0,1),[(0,1.),(.4,1.7),(1.4,1.7),(1.8,.6)],'gold',10)]; d,m=drache([(X-9,Y-1.5,17.2),(X-5,Y-.7,18.6),(X,Y,20.6),(X+6,Y+3.4,21.4),(X+11,Y+7,20.4)],1.15,beine=((.55,1),(.55,-1)),n=36); S+=d
    S+=ab(kabel(m,(m[0],m[1],8),0,.13,3)+kopie(kiste((0,0,0),(4,3,3),'kiste'),(m[0],m[1],6.4),14)+rohr((m[0],m[1],8),(m[0],m[1],9.2),.3,'gold',6))+rohr((X-9,Y-1.5,17),(X,Y,12),.22,'eisen',5)
    # Waren an den Raendern, vorne bleibt frei
    stapel(S,30,-34,FLACH,3.4,(3,2,1),0); stapel(S,14,34,FLACH,3.2,(4,3,1),0); stapel(S,27,34.5,FLACH,3.0,(2,2),0)
    for i in range(3): S+=kopie(_spulrolle(),(34+i*3.6,34,FLACH+2.4),0)
    S+=[viereck((3,-20,FLACH+.04),(43,-20,FLACH+.04),(43,20,FLACH+.04),(3,20,FLACH+.04),'werkstein',(0,0,1),dichte=.5,farbe=(112,118,130))]+[viereck((3,v*19.2-.7,FLACH+.08),(43,v*19.2-.7,FLACH+.08),(43,v*19.2+.7,FLACH+.08),(3,v*19.2+.7,FLACH+.08),'team',(0,0,1),dichte=.5) for v in(1,-1)]
    ausgang(B,(2,0),(64,0)); anschluss(B,'LEITUNG01',-41.5,0,FLACH,18); [leuchtsaeule(B,*q) for q in((41,-24),(41,24))]; S+=banner(40,-28.5,FLACH,15,4)+ab(banner(4,24,FLACH,15,4)); rauch(B,(-27,5,26),(-27,-8,18),(-6,29,20)); schutt(B,-6,-18,4,2); schutt(B,-36,20,4,8); return B
_sr=[]
def _spulrolle():
    """Kabelrolle"""
    if not _sr: _sr.extend(spule((-1.1,0,0),1.7,2.2,6,16,ax=(1,0,0))+[t for v in(1,-1) for t in [dreh((v*1.1-.15,0,0),(1,0,0),[(0,2.4),(.3,2.4)],'bohlen',16),scheibe((v*1.27,0,0),(v,0,0),2.4,'bohlen',16)]])
    return _sr
# ================================================================ Wolkenhof (Flugplatz): Masse und Knochen vom chinesischen Original NBAirfield
TORE=(('T1',-20.14),('T3',-48.57),('T4',8.89)); TX,TB,TH=-38.9,26.4,18.4       # Tor 1 = mittlere Halle, 3 = unten, 4 = oben; Tor 2 ist der offene vierte Platz
FLUG=dict(HELIPARK01=((46.46,55,0),-90),RUNWAY2PARKING2=((-19.49,9.75,0),0),RUNWAY1PARKING2=((-19.14,-49.56,0),0),RUNWAY2PARKING1=((-13.53,43.33,0),-90),RUNWAY1PARKING1=((-19.14,-19.95,0),0),RUNWAY2PREP2=((-17.64,9.75,0),0),RUNWAY1PREP2=((-17.64,-49.56,0),0),RUNWAY1PREP1=((1.95,-49.56,0),0),RUNWAY2PREP1=((1.95,9.75,0),0),RUNWAYSTART2=((6.95,9.75,0),0),RUNWAYSTART1=((6.95,-49.56,0),0),RUNWAYEND1=((82,-50.31,0),0),RUNWAYEND2=((82,9.75,0),0),RUNWAY2PARK2HAN=((-55.45,9.75,0),0),RUNWAY1PARK1HAN=((-55.45,-19.95,0),0),RUNWAY1PARK2HAN=((-55.45,-49.56,0),0),RUNWAY2PARK1HAN=((-13.53,56.2,0),-90))
def hangar(B,S,x0,x1,y,b,h,tb,th,dachh,giebel=True):
    """Hangar, Tor nach +x; b = Aussenbreite"""
    xm=(x0+x1)/2; L=x1-x0; z=FLACH; S+=[viereck((x0,y+v*b/2,z),(x1,y+v*b/2,z),(x1,y+v*b/2,h),(x0,y+v*b/2,h),'lackwand',(0,v,0),glatt=False) for v in(1,-1)]+[viereck((x0,y-b/2,z),(x0,y+b/2,z),(x0,y+b/2,h),(x0,y-b/2,h),'lackwand',(-1,0,0),glatt=False)]
    for v in(1,-1): S+=[viereck((x1,y+v*tb/2,z),(x1,y+v*b/2,z),(x1,y+v*b/2,h),(x1,y+v*tb/2,h),'lack',(1,0,0),glatt=False),viereck((x0+1,y+v*tb/2,z),(x1,y+v*tb/2,z),(x1,y+v*tb/2,th+z),(x0+1,y+v*tb/2,th+z),'dunkel',(0,-v,0),dichte=.4)]
    S+=[viereck((x1,y-tb/2,th+z),(x1,y+tb/2,th+z),(x1,y+tb/2,h),(x1,y-tb/2,h),'leiwen',(1,0,0),glatt=False),viereck((x0+1,y-tb/2,z),(x0+1,y+tb/2,z),(x0+1,y+tb/2,th+z),(x0+1,y-tb/2,th+z),'dunkel',(1,0,0),dichte=.4),viereck((x0+1,y-tb/2,th+z),(x1,y-tb/2,th+z),(x1,y+tb/2,th+z),(x0+1,y+tb/2,th+z),'dunkel',(0,0,-1),dichte=.4),viereck((x0+1,y-tb/2,z+.06),(x1,y-tb/2,z+.06),(x1,y+tb/2,z+.06),(x0+1,y+tb/2,z+.06),'werkstein',(0,0,1),dichte=.5)]
def WOLK():
    B=Bau(); S=B.S; P=c([(82,-71),(82,76),(-83,76),(-83,-71)],float); S+=deckel(P,FLACH,'hof',dichte=.62)+zug(P,[(0,-1.5),(0,FLACH)],'stein',dichte=.4)
    for y in(-49.56,9.75): S+=[viereck((-37,y-9.8,FLACH+.08),(81.6,y-9.8,FLACH+.08),(81.6,y+9.8,FLACH+.08),(-37,y+9.8,FLACH+.08),'piste',(0,0,1),dichte=.9)]
    S+=[viereck((-37,-29.3,FLACH+.06),(6,-29.3,FLACH+.06),(6,-10.7,FLACH+.06),(-37,-10.7,FLACH+.06),'werkstein',(0,0,1),dichte=.7,farbe=(106,112,126)),viereck((-23,19.5,FLACH+.06),(-4,19.5,FLACH+.06),(-4,49.5,FLACH+.06),(-23,49.5,FLACH+.06),'werkstein',(0,0,1),dichte=.7,farbe=(106,112,126)),scheibe((46.46,55,FLACH+.1),(0,0,1),16.4,'landekreis',32,uv=('x','y'))]
    S+=[viereck((8,y-.8,FLACH+.1),(80,y-.8,FLACH+.1),(80,y+.8,FLACH+.1),(8,y+.8,FLACH+.1),'team',(0,0,1),dichte=.5) for y in(-38.2,-1.6)]
    H_=20.4
    for nm,y in TORE:
        hangar(B,S,-79,-38.6,y,28.2,H_,TB,TH,8); B.schatten.append((-59,y,20,14,FLACH,0))
    # ein Dach je Halle, First nach vorn, dazwischen liegende Kupferspulen
    for nm,y in TORE: S+=satteldach(23,14.2,H_,7.6,-59,y,fh=1.4,auf=1.4,rippe=2.1)
    for y in(-34.35,-5.6): S+=[t for a in(-78,-66,-54) for t in spule((a,y,H_+3.2),2.3,10,12,16,ax=(1,0,0))]+[t for a in(-67,-55,-43.6) for t in [dreh((a,y,H_+3.2),(1,0,0),[(0,2.9),(1,2.9)],'blauweiss',16),scheibe((a+1,y,H_+3.2),(1,0,0),2.9,'gold',16),scheibe((a,y,H_+3.2),(-1,0,0),2.9,'gold',16)]]
    for nm,y in TORE:
        T=[]
        for i,v in enumerate((-1,1)):
            q=kiste((TX,y+v*6.6,TH/2+.4),(.7,13.1,TH),'tuer',seiten='xX')+kiste((TX,y+v*6.6,TH/2+.4),(.7,13.1,TH),'eisen',seiten='yYzZ',dichte=.4)
            for s in q: s.knochen='TOR0%d'%(i+1)
            T+=q
        W=[.5-.5*math.cos(math.pi*i/74) for i in range(75)]; B.teile[nm]=dict(S=T,kn={'TOR01':c((TX,y-13.15,.4)),'TOR02':c((TX,y+13.15,.4))},anim={'A':(75,{'TOR01':[('Q',[qa((0,0,1),88*q) for q in W])],'TOR02':[('Q',[qa((0,0,1),-88*q) for q in W])]})})
    # vierter Platz: offen nach -y
    q=[]; hangar(B,q,-14,13.4,0,29.4,16,26,14.8,6); q+=satteldach(16,15.2,16,6.4,0,0,fh=1.2,rippe=2.1); S+=bewege(q,(-13.53,63,0),-90); B.schatten.append((-13.5,63,14.7,14,FLACH,0))
    # Wolkenwarte: Porzellanturm mit Drache und Glaskanzel
    x,y=-57,52; terrasse(B,neck(8,18,x,y),FLACH,3.4,gel=[neck(8,17.4,x,y)[[1,2,3,4,5,6,7,0]].tolist()]); B.schatten.append((x,y,17,0,FLACH,1)); S+=treppe((x+16.6,y),7,FLACH,3.4)
    S+=[dreh((x,y,3.4),(0,0,1),[(0,8.4),(1.6,8.4),(2.0,7.2)],'werkstein',24),dreh((x,y,5.4),(0,0,1),[(0,7.0),(6,6.2),(16,4.9),(26,4.7),(30,5.6)],'blauweiss',24,g=5),dreh((x,y,14),(0,0,1),[(0,6.0),(.2,6.5),(1.0,6.5),(1.2,5.7)],'gold',24),dreh((x,y,28),(0,0,1),[(0,4.9),(.2,5.4),(1.0,5.4),(1.2,5.0)],'gold',24)]+zug(neck(8,7.6,x,y),[(-2,35.2),(0,36.4),(.8,41.4)],'fenster',n=2)+zug(neck(8,7.6,x,y),[(.1,36.2),(.6,36.2),(.6,36.8),(.2,36.8)],'gold')+deckel(neck(8,8.4,x,y),41.4,'lack',dichte=.4)+dach(neck(8,13,x,y),neck(8,.6,x,y),41.4,7.2,neck(8,8.4,x,y),auf=2.,rippe=1.7)+knauf((x,y,48.4),1.8)
    d,m=schlange(x,y,7.6,8,28,1.15,a0=105,um=1.35,dreh_=-1,kopf=(3,3),n=60); S+=d; g=B.leuchte(); g.schein((x,y,54),6,st=.5); [B.wandlicht.append((c((x,y))+c((math.cos(a),math.sin(a)))*8,c((math.cos(a),math.sin(a))),5.6,36.5,5)) for a in np.arange(8)*math.pi/4]
    S+=[viereck((x+7.2,y-2.2,3.5),(x+7.2,y+2.2,3.5),(x+6.9,y+2.2,9),(x+6.9,y-2.2,9),'tuer',(1,0,0))]+rahmen((x+6.4,y,3.4),(1,0),4.6,5.8,.8)
    anschluss(B,'LEITUNG01',-76,70,FLACH,20); S+=kabel((-76,70,22),(x-6,y+6,38),1.5,.16)+trafo(-76,58,FLACH,9,5,6,90)
    # Werkstatt am Landekreis
    W=halle(B,71,34,7,9,FLACH,7.6,tor=(2,8,6),feld=5,gang=1.,r=.45); S+=walm(10.6,12.8,7.95,5,71,34,wand=W); stapel(S,14,70,FLACH,3,(3,2),0)
    g=B.leuchte(); F_=[(q,v) for q in range(8,80,12) for v in(-60.4,-38.2,-1.6,20.6)]; L_=kopie([dreh((0,0,0),(0,0,1),[(0,.7),(.5,.6),(.6,.3)],'gold',6),*kugel((0,0,.8),.36,'elektrode',6)])
    for q in F_: S+=kopie(L_,(*q,FLACH)); g.schein((*q,FLACH+1),1.9,st=.7)
    for q in((22,68),(68,72),(20,30),(-34,30)): leuchtsaeule(B,*q,h=10)
    S+=banner(-34,40,FLACH,19,4.4)+ab(banner(24,40,FLACH,17,4.4)); [B.knochen(k,p,qa((0,0,1),a)) for k,(p,a) in FLUG.items()]; rauch(B,(-60,-20,26),(-62,-46,26),(-56,50,46)); schutt(B,20,-20,6,2); schutt(B,-30,60,5,8); B.fest=[(x,y,9)]; return B
# ================================================================ Trommelhalle
def HALLE():
    B=Bau(); S=B.S; platz(B,recht(45,40)); terrasse(B,recht(28,26,-6,0),FLACH,3.2,gel=[[(21.4,5.4),(21.4,25.4),(-33.4,25.4)],[(-33.4,-25.4),(21.4,-25.4),(21.4,-5.4)]]); terrasse(B,neck(8,18.5,-2,0),3.2,6.0,gel=[neck(8,17.9,-2,0)[1:].tolist()+[neck(8,17.9,-2,0)[0].tolist()]]); B.schatten+=[(-6,0,28,26,FLACH,0),(-2,0,18,0,3.2,1)]
    S+=treppe((22,0),10,FLACH,3.2)+treppe((15.0,0),8,3.2,6.0)
    # grosse Trommel, zur Front geneigt
    ax=c((1,0,.85)); M=richte(ax); ax=ax/np.linalg.norm(ax); m=c((-3,0,23.)); R=13.6; T=kopie(trommel(R,13.5,40,dreh_=90),m,R=M)
    for s in T: s.knochen='TROMMEL'
    S+=T; q=_quat(M); B.knochen('TROMMEL',m,q)
    # Gestell: zwei Lacktuerme halten die Achse
    e=c((0,1.,0))
    for v in(1,-1):
        p=m+e*v*(R*1.13+1.2); S+=rohr(m+e*v*(R*1.10),m+e*v*(R*1.13+3.4),1.5,'gold',12)+[t for u in(1,-1) for t in rohr((p[0]+u*8,p[1]+.6*v,6.0),(p[0]+u*.9,p[1]+.6*v,p[2]+1),1.05,'lack',9,.8)]+kiste((p[0],p[1]+.6*v,13.5),(9.6,1.3,1.3),'lack')+kiste((p[0],p[1]+.6*v,8.8),(13.6,1.2,1.2),'lack')+_wulst(p+(0,.6*v,0),2.5,.6,'kupfer',18,7,(0,1,0))+[dreh((p[0]+u*8,p[1]+.6*v,6),(0,0,1),[(0,1.9),(1.2,1.9),(1.7,1.2)],'blauweiss',10) for u in(1,-1)]
    # Kranz der acht Donnertrommeln hinter der grossen
    C=m-ax*8.5; up=np.cross(ax,e); W=np.radians(np.linspace(-20,200,9)); K_=[C+(e*math.cos(a)+up*math.sin(a)*np.sign(up[2]))*22 for a in np.radians(np.linspace(-32,212,33))]; S+=schlauch(K_,.75,'gold',8); kl=trommel(3.0,3.6,18,kette=False,dreh_=90,z='dian'); g=B.leuchte(); L_=[]
    for i,a in enumerate(W): p=C+(e*math.cos(a)+up*np.sign(up[2])*math.sin(a))*22; S+=kopie(kl,p,R=M); L_.append(p)
    g.blitz(L_[3]+ax*2.4,L_[4]+ax*2.4,.6,.14,7,2); g.blitz(L_[4]+ax*2.4,L_[5]+ax*2.4,.6,.14,7,5); g=B.leuchte(); [g.schein(p+ax*2,4.4,st=.32) for p in L_]
    for a in(-32,212): p=C+(e*math.cos(math.radians(a))+up*np.sign(up[2])*math.sin(math.radians(a)))*22; S+=rohr((p[0],p[1],FLACH),p,1.0,'lack',9)
    # zwei Spulenpagoden vorn, Seitengalerien hinten
    for v in(1,-1):
        X,Y=31,v*29; S+=zug(recht(7,7,X,Y),[(0,FLACH),(0,2.6),(-.5,3)],'stein')+deckel(recht(6.5,6.5,X,Y),3,'werkstein'); B.schatten.append((X,Y,7,7,FLACH,0)); W_=halle(B,X,Y,4.4,4.4,3,6,feld=4.4,gang=.9,r=.42); S+=dach(recht(8.4,8.4,X,Y),recht(3,3,X,Y),9,2.6,W_,auf=1.6,rippe=1.5)+spule((X,Y,11.4),2.8,6.6,9,16,grob=True)+dach(recht(5.8,5.8,X,Y),recht(2.2,2.2,X,Y),18,2.2,recht(2.9,2.9,X,Y),auf=1.4,rippe=1.4)+spule((X,Y,20),2.1,5.8,9,14,grob=True)+dach(recht(4.4,4.4,X,Y),recht(.4,.4,X,Y),25.8,4.0,recht(2.2,2.2,X,Y),auf=1.2,rippe=1.3)+knauf((X,Y,29.6),1.1); ZG=(X,Y,33.5); B.leuchte().schein(ZG,4,st=.5)
        W_=halle(B,-14,v*33.6,27,3.6,FLACH,7,feld=6.4,gang=1.,r=.45,fenster=(1,3)); S+=walm(30.4,6.4,7.35,4,-14,v*33.6,wand=W_,fh=1.0,rippe=1.8)
    W_=halle(B,-39,0,3.6,22,FLACH,8.6,feld=6.4,gang=1.,r=.45,fenster=(2,)); S+=walm(6.6,25,8.95,4.4,-39,0,wand=W_,fh=1.1)
    anschluss(B,'LEITUNG01',-42,34,FLACH,16); [leuchtsaeule(B,*q) for q in((42,-10),(42,10))]; S+=ab(banner(41,17,FLACH,16,3.8))+banner(41,-21,FLACH,16,3.8); rauch(B,(-3,6,30),(-30,30,12),(-38,-6,14)); schutt(B,24,16,4,2); schutt(B,-26,-20,5,8); B.fest=[(-3,0,16),(-10,14,9),(-10,-14,9)]; return B
def _quat(M):
    q=np.empty(4); t=np.trace(M); i=int(np.argmax([M[0,0],M[1,1],M[2,2],t]))
    if i==3: q[3]=1+t; q[0],q[1],q[2]=M[2,1]-M[1,2],M[0,2]-M[2,0],M[1,0]-M[0,1]
    else: j,k=(i+1)%3,(i+2)%3; q[i]=1-t+2*M[i,i]; q[j]=M[j,i]+M[i,j]; q[k]=M[k,i]+M[i,k]; q[3]=M[k,j]-M[j,k]
    return tuple(q/np.linalg.norm(q))
# ================================================================ Blitzturm
def BLITZ():
    B=Bau(); S=B.S; P=neck(8,12.6); S+=zug(P,[(0,-1.5),(0,2.4)],'stein')+zug(neck(8,12.1),[(.5,2.4),(.5,3),(0,3)],'werkstein')+deckel(neck(8,12.2),3,'hof',band=0)+zierfries(P,.7,2.1)+gelaender(neck(8,11.6).tolist()+[neck(8,11.6)[0].tolist()],3,1.5,3.2)
    S+=zug(neck(8,7.4),[(0,3),(-1.4,11)],'lackwand',feld=99)+zug(neck(8,7.6),[(0,3),(0,4),(-.3,4.2)],'werkstein')+zug(neck(8,6.6),[(0,9.6),(0,11)],'konsole'); B.schatten.append((0,0,7.4,0,3,1))
    for i in range(8): a=i*math.pi/4; o=c((math.cos(a),math.sin(a))); t=c((-o[1],o[0])); S.append(viereck((*(o*6.95-t*1.5),4.8),(*(o*6.95+t*1.5),4.8),(*(o*6.05+t*1.5),9.4),(*(o*6.05-t*1.5),9.4),'tuer' if i==0 else 'fenster',(*o,.1),n=1)); B.wandlicht.append((o*7.2,o,3,4,6)) if i else None
    S+=dach(neck(8,11.2),neck(8,5.0),11,3.2,neck(8,6.6),auf=1.9,rippe=1.5)+[dreh((0,0,13.6),(0,0,1),[(0,5.4),(1.0,5.4),(1.2,4.4)],'team',20)]
    S+=[dreh((0,0,14.6),(0,0,1),[(0,4.9),(.5,5.0),(1.2,4.2),(1.8,4.8),(2.4,4.0),(2.45,3.2)],'blauweiss',20)]+spule((0,0,17),3.7,9.6,13,24)+dach(neck(8,7.2),neck(8,2.4),27,2.4,neck(8,3.9),auf=1.5,rippe=1.35)+[dreh((0,0,26.4),(0,0,1),[(0,4.0),(.5,4.0),(.6,3.4)],'gold',18)]
    S+=[dreh((0,0,29),(0,0,1),[(0,2.9),(.6,2.9),(.9,2.2),(.9,.3)],'gold',16)]+iso((0,0,29.4),4.6,2.0,5,n=16)+[dreh((0,0,33.4),(0,0,1),[(0,1.),(.4,2.4),(1.,2.4),(1.4,1.2)],'gold',16)]+kugel((0,0,37.4),3.5,'elektrode',22)+_wulst((0,0,37.4),3.7,.42,'kupfer',26,7,(0,0,1))
    for i in range(4): a=math.pi/4+i*math.pi/2; o=c((math.cos(a),math.sin(a),0)); S+=schlauch(kurve([o*2+(0,0,34),o*5+(0,0,34.6),o*6.4+(0,0,37.4),o*5.4+(0,0,40.4)],9),c(np.linspace(.42,.10,9)),'gold',6)+kugel(o*5.3+(0,0,40.7),.42,'kupfer',7); [setattr(s,'ab',(2,1,2,0)[i]) for s in S[-2:] if (2,1,2,0)[i]]
    d,m=schlange(0,0,5.0,16.6,24.6,.62,a0=150,um=1.4,kopf=(2.6,1.6),n=46); S+=d
    B.knochen('MUZZLE',(0,0,37.4)); g=B.leuchte(); g.schein((0,0,37.4),7.5,st=.5); [g.blitz(c((math.cos(a),math.sin(a),0))*3.5+(0,0,38.4),c((math.cos(a),math.sin(a),0))*5.3+(0,0,40.7),.34,.15,5,i) for i,a in((3,math.pi/4),(8,math.pi*1.25))]
    S+=iso((-9.4,0,3),4.4,1.0,5)+kugel((-9.4,0,7.8),.55,'kupfer',8); B.knochen('LEITUNG01',(-9.4,0,8)); S+=kabel((-9.4,0,7.8),(-4.6,0,15),.3,.14); S+=treppe((12.0,0),4.4,0,3,0,tiefe=.8)*0; B.licht=[(9.6,0,3.1,6),(0,-9.6,3.1,6),(0,9.6,3.1,6)]; rauch(B,(2,2,14),(-2,2,27),(0,-4,6)); schutt(B,7,-7,2.2,2,3); B.neigung=.17; B.beulen=[(9,-8,12,8,3.2),(-7,8,29,6,2.4),(4,-3,24,4,1.6)]; B.verlust=[(8,-7.5,12.5,4.6),(-5,5,28.5,3.4)]; B.schutt+=deckel(neck(8,7),11.2,'dunkel')+deckel(neck(8,4.2),27.3,'dunkel'); schutt(B,-6.6,-6.6,2.0,4,3); schutt(B,9.2,-2,1.8,9,3); return B
# ================================================================ Wolkenturm
def WTURM():
    B=Bau(); S=B.S; P=c([(13,-8),(13,8),(8,13),(-8,13),(-13,8),(-13,-8),(-8,-13),(8,-13)],float); S+=zug(P,[(0,-1.5),(0,3.2),(-.8,4.4)],'stein')+zug(weiter(P,-.9),[(.6,4.3),(.6,5),(0,5)],'werkstein')+deckel(weiter(P,-.8),5,'hof',band=0)
    S+=zug(P,[(.18,.5),(-.02,2.9)],'wolken',dichte=1.2)+zug(P,[(.5,-1),(.5,.4),(0,.6)],'werkstein',dichte=.8)+gelaender([tuple(P[1]*.92),tuple(P[2]*.92)],5,1.5,3)+gelaender([tuple(P[3]*.92),tuple(P[4]*.92)],5,1.5,3)+gelaender([tuple(P[5]*.92),tuple(P[6]*.92)],5,1.5,3)+gelaender([tuple(P[7]*.92),tuple(P[0]*.92)],5,1.5,3)
    for i in range(1,8,2): m=(P[i]+P[(i+1)%8])/2*.76; S+=teslaspule((*m,5),1.05,5.6,6,12,kopf='kugel',staebe=0); 
    S+=[dreh((0,0,5),(0,0,1),[(0,8.2),(.9,8.2),(1.1,7.4),(1.9,7.4)],'gold',28),dreh((0,0,5.8),(0,0,1),[(0,7.5),(.9,7.5)],'leiwen',28)]; B.schatten.append((0,0,8,0,5,1))
    tz=6.9; ez=14.2; T=[]        # Drehteil
    T+=[scheibe((0,0,tz+.05),(0,0,1),7.4,'werkstein',28),dreh((0,0,tz),(0,0,1),[(0,6.6),(1.0,6.6),(1.4,5.4)],'lack',24)]+zug(neck(8,4.6),[(0,tz+1),(-.6,tz+7.4)],'lackwand',feld=99)+zug(neck(8,4.3),[(0,tz+6.2),(.2,tz+7.6)],'konsole')
    T+=dach(neck(8,6.6),neck(8,.5),tz+7.6,4.6,neck(8,4.4),auf=1.5,rippe=1.35)+knauf((0,0,tz+12),1.0)
    for v in(1,-1): T+=kiste((-.6,v*4.6,tz+4.4),(4.4,1.4,7.6),'lack')+_wulst((0,v*5.4,ez),1.9,.45,'gold',16,6,(0,1,0))+kiste((-6.0,v*2.4,tz+3.2),(2.6,3,4.4),'eisen',farbe=(58,66,92))+[t for q in(-.8,.8) for t in iso((-6.2+q,v*2.4,tz+5.4),2.6,.7,4)]
    T+=[viereck((4.5,-1.7,tz+1.4),(4.5,1.7,tz+1.4),(4.1,1.7,tz+6),(4.1,-1.7,tz+6),'team',(1,0,.1))]+[t for v in(1,-1) for t in kiste((-.6,v*5.35,tz+2.6),(4.6,.2,3.6),'team',seiten='yY')]
    for s in T: s.knochen='TURRET'
    E_=[]
    for i,v in enumerate((1,-1)):       # zwei Spulenrohre
        y=v*7.6; E_+=rohr((0,v*4.6,ez),(0,v*6.4,ez),1.3,'eisen',12)+kiste((-1.6,y,ez),(4.4,2.6,3.0),'eisen',farbe=(58,66,92))+[dreh((-3.8,y,ez),(-1,0,0),[(0,1.3),(1.2,1.3),(1.6,.7)],'kupfer',14)]+[dreh((.6,y,ez),(1,0,0),[(0,1.9),(.6,1.9),(.8,1.2)],'gold',16)]+spule((1.4,y,ez),1.35,6.4,10,18,ax=(1,0,0))+[dreh((7.8,y,ez),(1,0,0),[(0,1.7),(.5,1.7),(.6,1.)],'gold',16)]+iso((8.2,y,ez),3.6,1.15,5,ax=(1,0,0),n=12)+_wulst((11.6,y,ez),1.25,.32,'kupfer',16,6,(1,0,0))+kugel((12.4,y,ez),.95,'elektrode',12)+[t for a in(90,210,330) for t in rohr((.9,y+1.7*math.cos(math.radians(a)),ez+1.7*math.sin(math.radians(a))),(8,y+1.6*math.cos(math.radians(a)),ez+1.6*math.sin(math.radians(a))),.13,'porzellan',5,enden=False)]
        B.knochen('MUZZLE0%d'%(i+1),(13.4,y,ez),e='TURRETEL')
    for s in E_: s.knochen='TURRETEL'
    S+=T+E_; B.knochen('TURRET',(0,0,tz)); B.kn={'TURRET':B.kn.pop('TURRET'),'TURRETEL':(c((0,0,ez)),(0,0,0,1),'TURRET'),**B.kn}
    g=B.leuchte('TURRETEL'); [g.schein((12.6,v*7.6,ez),3.0,st=.6) for v in(1,-1)]; g=B.leuchte(); [g.schein((*((P[i]+P[(i+1)%8])/2*.76),11.4),2.2,st=.5) for i in range(1,8,2)]
    S+=iso((-10.8,0,5),4.2,1.0,5)+kugel((-10.8,0,9.7),.55,'kupfer',8); B.knochen('LEITUNG01',(-10.8,0,9.9)); B.licht=[(10,0,5.1,7),(0,10,5.1,7),(0,-10,5.1,7)]; rauch(B,(3,3,17),(-6,-2,10),(8,-8,6)); schutt(B,8,8,3,3); B.fest=[(0,0,16)]; B.beulen=[(5,-5,16,6,2.6),(-5,3,18,5,2.2),(13,0,3,5,1.6),(-3,-13,4,5,1.8)]; B.verlust=[(4,-3.2,17,2.6),(-9.5,0,8,3.4),(9.8,9.8,6,3)]; B.schutt+=[t for t in deckel(neck(8,4.5),14.3,'dunkel')]; schutt(B,-8,-7,2.8,5,5); schutt(B,9,-6,2.4,8,5); return B
# ================================================================ Himmelssaeule
def SAEUL():
    B=Bau(); S=B.S; P=neck(8,59.0); P=np.clip(P,-55,55); platz(B,P); z=FLACH; B.schatten.append((0,0,45,0,FLACH,1))
    for i,r in enumerate((45,37,28)):
        Q=neck(40,r); terrasse(B,Q,z,z+3.2,boden='hof' if i==0 else 'werkstein',innen=neck(40,(36,27,14)[i])); z+=3.2
        for k in range(4): S+=gelaender(kreis(0,0,r-.5,90*k+(11,14,18)[i],90*k+90-(11,14,18)[i],(8,7,5)[i]),z,ab=8)
        for k in range(4): a=90*k; q=[]; q+=treppe((r-.5,0),(11,10,9)[i],0,3.2,0,tiefe=1.25); S+=bewege(q,(0,0,z-3.2),a)
        if i==0: S+=[Stueck([[((r+.12)*math.cos(q),(r+.12)*math.sin(q),zz) for zz in(1,2.8)] for q in np.linspace(math.radians(90*k+12),math.radians(90*k+78),14)],'leiwen',(0,0,2)) for k in range(4)]
    # acht Nebenspulen auf der unteren Terrasse, Kabel zum Turm
    z1w=z+12.4+16; ur=teslaspule((0,0,0),2.7,14.5,8,13,kopf='kugel',staebe=4,grob=True); g=B.leuchte(); N_=[]
    for k in range(8):
        a=math.radians(45*k+22.5); p=(40.8*math.cos(a),40.8*math.sin(a),3.55); S+=ab(kopie(ur,p),2) if k in(1,4,6) else kopie(ur,p); B.schutt+=kopie(ur,(p[0]*1.03,p[1]*1.03,6.5),R=rz(45*k+80)@richte((1,.1,.16)))if k in(1,4,6) else []; B.schutt+=kopie(ur[:1],p) if k in(1,4,6) else []; N_.append(c((p[0],p[1],20.4))); B.schatten.append((p[0],p[1],3.6,0,3.55,1)); e=c((math.cos(a),math.sin(a),0)); S+=iso(e*13.0+(0,0,z1w-1.6),3.6,.95,4,ax=tuple(e)); S+=ab(kabel(N_[-1]-(0,0,1.2),e*16.4+(0,0,z1w-1.6),2.6,.26,10),2) if k in(1,4,6) else kabel(N_[-1]-(0,0,1.2),e*16.4+(0,0,z1w-1.6),2.6,.26,10); g.schein(N_[-1]-(0,0,.6),4.2,st=.5)
    for r,zz in((23.5,z),(32.5,z-3.2)): S+=[Stueck([[((r+q)*math.cos(a),(r+q)*math.sin(a),zz+.05) for q in(-1.5,1.5)] for a in np.linspace(math.radians(90*k+20),math.radians(90*k+70),12)],'leiwen',('dir',0,0,1)) for k in range(4)]
    # Turm: drei Spulen, zwei Dachkraenze, Lotussitz
    S+=[dreh((0,0,z),(0,0,1),[(0,19),(1.6,19),(2,17.6)],'werkstein',36),dreh((0,0,z+2),(0,0,1),[(0,17.4),(2.2,17.8),(4.6,15.2),(6.8,16.4),(9,14.2),(10.6,14.6),(10.7,11)],'blauweiss',36,g=4)]; z0=z+12.4
    def schaft(z,r,h,w,n,st): return spule((0,0,z),r,h,w,n,grob=True)+[t for i in range(st) for t in rohr(*[(r*1.07*math.cos(2*math.pi*(i+.5)/st),r*1.07*math.sin(2*math.pi*(i+.5)/st),q) for q in(z,z+h)],r*.055,'porzellan',7,enden=False,dichte=.5)]+[dreh((0,0,z-.4),(0,0,1),[(0,r*1.14),(1.2,r*1.14),(1.5,r)],'gold',n)]
    S+=schaft(z0,12,16,13,30,8); z1=z0+16; S+=[dreh((0,0,z1-.2),(0,0,1),[(0,13),(1.6,13.6)],'konsole',32)]+ringdach(0,0,20.5,10.2,z1+1.4,5.2,13.6,n=32,rippe=1.9,auf=0)+[dreh((0,0,z1+6.2),(0,0,1),[(0,11.2),(1.4,11.2),(1.7,9.8),(1.75,8)],'team',30)]
    S+=[t for i in range(8) for t in _horn(20.6,z1+1.6,45*i,1.3)]
    z2=z1+8; S+=schaft(z2,9,15,13,26,8); z3=z2+15; S+=[dreh((0,0,z3-.2),(0,0,1),[(0,9.8),(1.4,10.2)],'konsole',28)]+ringdach(0,0,15.6,7.4,z3+1.2,4.4,10.2,n=28,rippe=1.75)+[dreh((0,0,z3+5.2),(0,0,1),[(0,8.4),(1.3,8.4),(1.6,7.2),(1.65,5.6)],'team',26)]+[t for i in range(8) for t in _horn(15.7,z3+1.4,45*i+22.5,1.1)]
    z4=z3+7; S+=schaft(z4,6.4,12.5,12,22,6); z5=z4+12.5
    S+=[dreh((0,0,z5-.2),(0,0,1),[(0,7.2),(1.2,8.8),(2.4,9.2),(3.0,8.4),(3.2,3.2)],'gold',28)]
    for i in range(16):     # fester Kelch aus Kupferblaettern
        a=2*math.pi*i/16; e=c((math.cos(a),math.sin(a),0)); t=c((-e[1],e[0],0)); G=[[e*(8.6+x)+t*b*w_+(0,0,z5+zz) for b in(-1,0,1)] for x,zz,w_ in((0,2.4,1.3),(1.6,2.0,1.5),(3.0,.8,1.2),(3.8,-1.2,.1))]; S+=[Stueck(G,'kupfer',('dir',*(e+(0,0,.8)))),Stueck([[q-(e*.1+c((0,0,.1))) for q in r] for r in G],'kupfer',('dir',*(-e-c((0,0,.8)))),dichte=.5)]
    zb=z5+3.0; S+=iso((0,0,zb),9,2.6,7,n=18)+spule((0,0,zb+8.8),1.5,5,9,16)+kugel((0,0,zb+15.4),1.75,'elektrode',16)+[dreh((0,0,zb+16.8),(0,0,1),[(0,.9),(3,.5),(5.5,1.0),(6.0,1.0),(6.6,.45),(11.5,.04)],'elektrode',12)]; B.knochen('MUZZLE',(0,0,zb+28.2))
    # Lotusblaetter an Scharnieren
    X=[(0,0,2.2),(1.6,2.4,3.0),(3.2,6.2,3.9),(3.6,10,4.05),(2.5,14,3.4),(.2,17.6,2.2),(-2.6,20.4,1.0),(-4.0,21.6,.12)]; r0=6.6; BL=[]
    def blatt(d,st,ref,**k): return Stueck([[(x-d+(b*b)*-.10*w_*w_*.5+0,b*w_*(r0+3)/9.6,zz) for b in(-1,-.6,0,.6,1)] for x,zz,w_ in X],st,ref,**k)
    ur=[blatt(0,'blattaussen',('dir',1,0,.1)),blatt(.42,'blattinnen',('dir',-1,0,-.1))]+[schlauch([(x-.2-.05*w_*w_,b*w_*(r0+3)/9.6,zz) for x,zz,w_ in X],[.3]*7+[.2],'kupfer',4)[0] for b in(-1,1)]+kugel((-4.0,0,21.9),.55,'elektrode',9)+rohr((0,-2.2,0),(0,2.2,0),.55,'eisen',9)
    for k in range(8):
        a=45*k; q=kopie(ur,(r0*math.cos(math.radians(a)),r0*math.sin(math.radians(a)),zb+.6),a,knochen='BLATT0%d'%(k+1)); S+=q; B.knochen('BLATT0%d'%(k+1),(r0*math.cos(math.radians(a)),r0*math.sin(math.radians(a)),zb+.6),qa((0,0,1),a))
    e=[.5-.5*math.cos(math.pi*i/89) for i in range(90)]; B.anim={n:(90,{'BLATT0%d'%(k+1):[('Q',[qa((0,1,0),68*max(0,min(1,(q if n=='AUF' else 1-q)*1.0))) for q in e])] for k in range(8)}) for n in('AUF','ZU')}
    d,m=schlange(0,0,14.6,z0+1,z1+-3.5,1.9,a0=200,um=1.15,kopf=(5,2.0),n=40); S+=d
    d,m=schlange(0,0,11.0,z2+1,z3-2.5,1.45,a0=20,um=1.2,dreh_=-1,kopf=(4,2.0),n=36); S+=d
    g=B.leuchte(); [g.blitz(N_[k]-(0,0,.6),N_[(k+1)%8]-(0,0,.6),.65,.10,12,k+2) for k in(0,3,5)]; g=B.leuchte(); g.schein((0,0,zb+22.6),7,st=.55); g.ring((0,0,z1+7.1),11.35,1.8,st=0); g=B.leuchte(); g.ring((0,0,z0+8),13.0,2.0,st=0)
    B.glut=[q for q in B.glut if any(max(f)>0 for f in q[0].C)]
    anschluss(B,'LEITUNG01',-51,0,FLACH,17); S+=[t for v in(1,-1) for t in trafo(-46,v*30,FLACH,9,5,6,60*v+90)]*0
    for q in((50,18),(50,-18),(-18,50),(18,50),(18,-50),(-18,-50)): leuchtsaeule(B,*q)
    S+=[t for i,(u,v) in enumerate(((1,1),(1,-1),(-1,1),(-1,-1))) for t in ab(banner(u*35.5,v*35.5,FLACH,20,5),1 if i%2 else 2)]; rauch(B,(8,8,z1+4),(-6,6,z3+3),(30,-20,8)); schutt(B,34,34,7,2); schutt(B,-20,-46,6,5); B.neigung=.085; B.beulen=[(17,-12,z1+4,13,5),(-14,10,z1+2,11,4.5),(9,-9,z3+3,9,3.6),(12,-6,z0+7,8,3),(16,-10,8,9,3)]; B.verlust=[(15,-11,z1+3,8.5),(-14,9,z1+3,6.5),(9,-8,z3+3,6)]; B.schutt+=deckel(neck(24,13.4),z1+1.8,'dunkel')+deckel(neck(24,10),z3+1.6,'dunkel'); schutt(B,24,-16,6,8,9.6); schutt(B,-24,14,5,9,9.6); schutt(B,40,-8,5,11,3.5); return B
def _horn(r,z,a,g): e=c((math.cos(math.radians(a)),math.sin(math.radians(a)),0)); return schlauch(kurve([e*(r-3*g)+(0,0,z+1.0*g),e*(r-.6*g)+(0,0,z+.1*g),e*(r+1.4*g)+(0,0,z+1.*g),e*(r+2.2*g)+(0,0,z+3*g)],7),[.3*g,.42*g,.42*g,.36*g,.28*g,.18*g,.05*g],'gold',6)+kugel(e*(r-.2*g)+(0,0,z+1.2*g),.55*g,'porzellan',8)
@mat
def _blattaussen(k): I=k.f(GOLD)*(.75+.35*k.n(2)); a=np.abs(k.v-.5)*2; m=np.abs(np.sin(k.u*24+a*5))<.16; I[m]*=.55; I=np.where((a<.05)[...,None],k.f(KUPFER)*1.2,I); q=np.clip((k.u-.72)*4,0,1)[...,None]; return I*(1-q)+k.f((230,196,140))*q
@mat
def _blattinnen(k): I=k.f((30,56,128))*(.8+.3*k.n(2)); a=np.abs(k.v-.5)*2; m=np.abs(np.sin(k.u*24+a*5))<.2; return np.where(m[...,None],k.f((196,214,236)),I)
BAU={n:globals()[n] for n in NAMEN}
