"""Die alten GLA-Gebaeude im Stil von Flugplatz und Panzerschmiede, je Fraktion eine eigene Fassung (grund, gift, tarn, bombe).
Vorn ist +x, die Ausgaenge und Ankerpunkte liegen wie bei den Originalen. haus() merkt sich jeden Bau in HAEUSER; daraus
entstehen in zusatz() die sichtbaren Aufruestungen: Panzerung (alle) und Tarnnetz, Giftrohre, Sprengladung, Flickwerk."""
import sys; sys.path[:0]=['D:/ZH-Messung/gla-panzer','D:/ZH-Messung/gla-luft']
from teile import *; from platz import segel,pfosten,sandsaecke,bogenhangar
WAND=dict(grund='putz',gift='putzgruen',tarn='putzdunkel',bombe='putz'); TUCH=dict(grund='tuch',gift='tuchgruen',tarn='tarnnetz',bombe='tuchrot'); BODEN=dict(grund='boden',gift='bodengift',tarn='boden_dunkel',bombe='boden')
FASS=dict(grund=('fass','fassrot','fassblau'),gift=('fassgruen',),tarn=('fassdunkel','fass'),bombe=('fassrot','fass')); KUPPEL=dict(grund='hell',gift='gifttank',tarn='graugruen',bombe='rostplatte')
HAEUSER=[]; A='grund'
_m=form.male
def male(st,H,B,D,pos,nor,maske,rng,schaden=0):
    if st.stil!='erde': return _m(st,H,B,D,pos,nor,maske,rng,schaden)
    # Erdreich: aufgeschuettete Erde mit Steinen und Flecken in der Farbe der Fraktion
    n1=rauschen(rng,H,B,D*5,5)[...,None]; n2=rauschen(rng,H,B,D*.7,3)[...,None]; n3=rauschen(rng,H,B,D*1.6,3)[...,None]; I=np.ones((H,B,3))*np.array(dict(tarn=(104,96,68)).get(A,(150,122,80)))*(.55+.8*n1)*(.72+.55*n2)
    k=np.clip((n3-.60)*12,0,1); I=I*(1-k*.6)+np.array((176,160,126))*(.6+.6*n2)*k*.6; g=np.clip((n1-.53)*9,0,1)*.6; I=I*(1-g)+np.array(dict(gift=(78,138,38),tarn=(74,86,48),bombe=(70,58,44)).get(A,(112,104,58)))*(.55+.7*n2)*g
    if form.SCHNEE: k=np.clip((nor[...,2:3]-.3)*2.6,0,1)*np.clip((n1-.30)*6,.1,1)*.93; I=I*(1-k)+np.array((214,220,230))*(.88+.14*n2)*k
    if schaden: b=np.clip((n1-.5)*5,0,1)*.8*schaden; I=I*(1-b)+np.array((16,13,11))*b
    return np.clip(I*(.8+.2*nor[...,2:3]),0,255)
form.male=male
_b=bombe
def bombe(m,ax,l,r): ax=np.array(ax,float)/np.linalg.norm(ax); return _b(tuple(np.array(m,float)-ax*l/2),tuple(ax),l,r)   # m ist hier die Mitte
def platte_(x0,x1,y0,y1,stil=None,z=.12,**k): return [viereck((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),stil or BODEN[A],(0,0,1),**{'dichte':.6,**k})]
def haus(x,y,b,t,h,z=0,tuer='X',fenster=True,dach=None,brust=True,wand=None,merk=True):
    """Lehmhaus: Mitte x,y, Tiefe b (x), Breite t (y), Hoehe h ab z; Tuer an der Seite tuer"""
    w=wand or WAND[A]; dach=dach or ('boden_dunkel' if A=='tarn' else 'lehm'); S=kiste((x,y,z+h/2),(b,t,h),w,seiten='xXyY'); o=z+h
    if merk: HAEUSER.append((x,y,b,t,z,h))
    S.append(viereck((x-b/2+.6,y-t/2+.6,o-.5),(x+b/2-.6,y-t/2+.6,o-.5),(x+b/2-.6,y+t/2-.6,o-.5),(x-b/2+.6,y+t/2-.6,o-.5),dach,(0,0,1)))
    if brust:
        for v in(1,-1): S+=kiste((x,y+v*(t/2-.5),o+.4),(b+.5,1.5,1.4),'team',seiten='xXyYZ')+kiste((x+v*(b/2-.5),y,o+.4),(1.5,t-2,1.4),'team',seiten='xXZ')
    S+=kiste((x,y,o-1.1),(b+.25,t+.25,1.3),'kacheln' if A!='tarn' else 'bohlen',seiten='xXyY')
    if fenster:
        for z_ in np.arange(z+min(6.2,h*.6),o-3,8.5):
            for v,s in((1,'Y'),(-1,'y')):
                for q in np.linspace(-.5,.5,max(2,int(b/9))+1)[1:-1]: S+=kiste((x+q*b,y+v*(t/2+.06),z_),(1.7,.14,3.0),'schwarz',seiten=s)+kiste((x+q*b,y+v*(t/2+.3),z_-1.8),(2.4,.7,.4),'bohlen',seiten='xXyYZ',dichte=.6)
            for v,s in((1,'X'),(-1,'x')):
                for q in np.linspace(-.5,.5,max(2,int(t/9))+1)[1:-1]:
                    if s==tuer and z_<z+9 and abs(q*t)<4: continue
                    S+=kiste((x+v*(b/2+.06),y+q*t,z_),(.14,1.7,3.0),'schwarz',seiten=s)+kiste((x+v*(b/2+.3),y+q*t,z_-1.8),(.7,2.4,.4),'bohlen',seiten='xXyYZ',dichte=.6)
    if tuer in('X','x'): v=1 if tuer=='X' else -1; S+=kiste((x+v*(b/2+.1),y,z+3.6),(.3,4.6,7.2),'bohlen',seiten=tuer+'yY')+kiste((x+v*(b/2+.3),y,z+7.6),(.9,6,.9),'pfosten',seiten='xXyYZz')
    if tuer in('Y','y'): v=1 if tuer=='Y' else -1; S+=kiste((x,y+v*(t/2+.1),z+3.6),(4.6,.3,7.2),'bohlen',seiten=tuer+'xX')+kiste((x,y+v*(t/2+.3),z+7.6),(6,.9,.9),'pfosten',seiten='xXyYZz')
    return S
def kuppel(x,y,z,r,stil=None,spitze=True):
    P=[(0,r*1.02),(r*.12,r*1.02),(r*.34,r*.97),(r*.62,r*.8),(r*.84,r*.52),(r*.96,r*.24),(r*1.0,.05)]; S=[dreh((x,y,z),(0,0,1),P,stil or KUPPEL[A],18,platten=7.5,flicken=.012),dreh((x,y,z-.6),(0,0,1),[(0,r*1.1),(1.2,r*1.1),(1.3,r)],'team',18)]
    if spitze: S+=rohr((x,y,z+r*.95),(x,y,z+r*1.0+4),.16,'stahl',5)+[dreh((x,y,z+r+1.2),(0,0,1),[(0,.1),(.6,.75),(1.2,.1)],'warn' if A=='bombe' else 'gift' if A=='gift' else 'team',8)]
    return S
def wachturm(x,y,h,g=8):
    """Pfaehle, Plattform, Bretterwand und Stoffdach"""
    S=[]; q=g/2
    for a in(-1,1):
        for b in(-1,1): S+=rohr((x+a*q,y+b*q,0),(x+a*q*.82,y+b*q*.82,h+7.4),.42,'pfosten',6)
    for v in(1,-1): S+=rohr((x-q*.98,y+v*q*.96,1),(x+q*.86,y+v*q*.86,h-1),.22,'pfosten',5,enden=False)+rohr((x+v*q*.96,y+q*.98,1),(x+v*q*.86,y-q*.86,h-1),.22,'pfosten',5,enden=False)
    S+=kiste((x,y,h),(g+1.4,g+1.4,.8),'bohlen')+kiste((x,y,h+1.9),(g+.6,g+.6,3.0),'bohlen',seiten='xXyY')+kiste((x,y,h+3.6),(g+1,g+1,.5),'team',seiten='xXyYZz')
    O=(x,y,h+11); E=[(x+a*(q+1.4),y+b*(q+1.4),h+7) for a,b in((1,-1),(1,1),(-1,1),(-1,-1))]
    for i in range(4): a,b=E[i],E[(i+1)%4]; S+=[Stueck([[a,O],[b,O]],TUCH[A],('dir',0,0,v)) for v in(1,-1)]
    return S
def mast(x,y,z,h,stil='stahl'):
    S=rohr((x,y,z),(x,y,z+h),.24,stil,5)
    for i in range(3): S+=rohr((x-2.4+.5*i,y,z+h-1.4-1.9*i),(x+2.4-.5*i,y,z+h-1.4-1.9*i),.1,'stahl',4)
    return S
def schuessel(x,y,z,r,ax=(.6,-.3,.6)): return rohr((x,y,z-r*.9),(x,y,z),.35,'stahl',6)+[dreh((x,y,z),ax,[(0,.3),(r*.1,r*.62),(r*.36,r)],'gitter',14),dreh((x,y,z),ax,[(.04,.25),(r*.12,r*.6),(r*.36,r*.97)],'grau',14,ref='innen')]+rohr((x,y,z),tuple(np.array((x,y,z))+np.array(ax)/np.linalg.norm(ax)*r*.8),.12,'stahl',4)
def faesser(P): return [q for i,(x,y) in enumerate(P) for q in fass((x,y,1.75),(0,0,1),1.12,3.4,FASS[A][i%len(FASS[A])],10,dichte=.8)]
def kisten(P,z=0): return [q for i,(x,y,g,a) in enumerate(P) for q in kiste((x,y,z+g/2),(g,g,g),'kistenholz' if A!='bombe' or i%2 else 'sprengstoff',dreh_=a,seiten='xXyYZ')]
def tank(x,y,r,h,z=.4): return [dreh((x,y,z),(0,0,1),[(0,r*.92),(.5,r),(h,r),(h+r*.45,r*.55),(h+r*.55,.3)],'gifttank',16),dreh((x,y,z+h*.62),(0,0,1),[(0,r*1.05),(.7,r*1.05)],'stahl',16)]+[q for i in range(4) for q in rohr((x+r*.95*math.cos(.8+1.57*i),y+r*.95*math.sin(.8+1.57*i),0),(x+r*.9*math.cos(.8+1.57*i),y+r*.9*math.sin(.8+1.57*i),3),.3,'stahl',5,enden=False)]
def becken(x,y,b,t): 
    S=kiste((x,y,1.1),(b,t,2.2),'putzgruen',seiten='xXyY')+[viereck((x-b/2+.5,y-t/2+.5,1.9),(x+b/2-.5,y-t/2+.5,1.9),(x+b/2-.5,y+t/2-.5,1.9),(x-b/2+.5,y+t/2-.5,1.9),'gift',(0,0,1))]
    for v in(1,-1): S+=kiste((x,y+v*t/2,2.3),(b+1,1,.5),'warn',seiten='xXyYZ')+kiste((x+v*b/2,y,2.3),(1,t,.5),'warn',seiten='xXyYZ')
    return S
def bombenstapel(x,y,n=4,l=9,r=1.45,z=0): return kiste((x+(n-1)*r*1.05,y-l*.28,z+.4),(n*r*2.2,.7,.7),'bohlen',dichte=.6)+kiste((x+(n-1)*r*1.05,y+l*.28,z+.4),(n*r*2.2,.7,.7),'bohlen',dichte=.6)+[q for i in range(n) for q in bombe((x+2.1*r*i,y,z+.8+r),(0,1,0),l,r)]+[q for i in range(n-1) for q in bombe((x+2.1*r*(i+.5),y,z+.8+r*2.75),(0,1,0),l,r)]
def reifen(x,y,n=3): return [q for i in range(n) for q in(dreh((x,y,.1+1.25*i),(0,0,1),[(0,1.4),(.3,1.8),(.9,1.8),(1.2,1.4)],'reifen',10,dichte=.6),)]+[scheibe((x,y,.1+1.25*n),(0,0,1),1.4,'felge',10,dichte=.6)]
def lampe(x,y,h=13): return rohr((x,y,0),(x,y,h),.26,'stahl',6)+kiste((x,y,h+.3),(1.9,1.9,.8),'stahl')+[scheibe((x,y,h-.15),(0,0,-1),.85,'glut',8)]
def mauer(P,h=6,d=1.6):
    S=[]
    for (x0,y0),(x1,y1) in zip(P,P[1:]):
        g=(abs(x1-x0)+d,abs(y1-y0)+d); m=((x0+x1)/2,(y0+y1)/2); S+=kiste((*m,h/2),(*g,h),WAND[A],seiten='xXyY')+kiste((*m,h+.3),(g[0]+.5,g[1]+.5,.8),'lehm' if A!='tarn' else 'putzdunkel',seiten='xXyYZ',dichte=.7)
    return S
def flagge(x,y,z,h=16): return rohr((x,y,z),(x,y,z+h),.2,'stahl',5)+[Stueck([[(x,y+u*7.5,z+h-.4-4.6*v+.5*math.sin(u*5)) for v in(0,1)] for u in np.linspace(0,1,6)],'team',('dir',s,0,0)) for s in(1,-1)]

# ------------------------------------------------------------------ Gebaeude: liefern Stuecke, Knochen, Lichter
def kommando():
    S=platte_(-64,64,-64,64,dichte=.5)+platte_(8,64,-9,9,'piste',.25)
    S+=haus(-22,0,52,66,19)+haus(-26,0,34,40,13,18.5,tuer='X')
    S+=kiste((5,0,6),(4,20,12),WAND[A])+kiste((7.1,0,5),(.3,12,10),'dunkel',seiten='X')+kiste((5.4,0,12.6),(5.6,22,1.4),'team')+kiste((7.3,0,10.4),(.8,13.4,1.2),'stahl')
    S+=segel((6,-22,14),(18,-23,11),(18,-11,11),(6,-11,14),TUCH[A])+segel((6,11,14),(18,11,11),(18,23,11),(6,22,14),TUCH[A])
    for y in(-23,-11,11,23): S+=pfosten(18,y,0,11.2)
    S+=mauer([(-60,-60),(60,-60)])+mauer([(-60,60),(60,60)])+mauer([(-60,-58),(-60,58)])+mauer([(60,-58),(60,-15)])+mauer([(60,15),(60,58)])
    for v in(1,-1): S+=kiste((60,v*14,6),(5,4,12),WAND[A])+kiste((60,v*14,12.5),(6,5,1.2),'team')
    if A!='tarn': S+=wachturm(50,-49,15)+wachturm(50,49,15)+wachturm(-51,49,15)
    else: S+=haus(48,-46,16,16,9,fenster=False)+haus(48,46,16,16,9,fenster=False)
    S+=dachkram(-3,20,18.6)+dachkram(-3,-24,18.6,1)+flagge(-13,-15,31.5)+schuessel(-34,12,37,5.5)+mast(-38,-14,31.5,20)
    S+=haus(20,-44,20,18,10,tuer='Y')+lampe(54,20)+lampe(54,-20)+faesser([(36,-34),(38.6,-33.4),(37.2,-36.6),(24,40),(26.6,41)])+kisten([(30,30,5,8),(36,31,4,-12),(33,37,4.4,20)])
    S+=sandsaecke([(34,16),(44,16),(44,26)],h=3.4)+sandsaecke([(34,-16),(44,-16),(44,-26)],h=3.4)
    if A=='grund': S+=kuppel(-26,0,31.6,11)+reifen(20,46)+reifen(24,49,2)+turm_(0,46)+kiste((-4,42,1.4),(16,9,2.8),'rostplatte',dreh_=12)
    if A=='gift':
        S+=tank(-22,-48,7,24)+tank(-40,-48,6,18)+tank(-4,-48,5,15)+tank(-26,8,6,9,31.4)+tank(-26,-8,6,9,31.4)+becken(6,46,26,14)
        for a,b in(((-22,-48,20),(-22,-32,16)),((-40,-48,14),(-40,-32,12)),((-4,-48,9),(4,-33,9)),((-22,-48,28),(-26,-8,40)),((6,40,3),(-4,32,8))): S+=rohr(a,b,.7,'gasrohr',8)
    if A=='tarn': S+=kuppel(-26,0,31.6,9,'graugruen',False)+mast(-8,28,18.6,24)+mast(-44,28,18.6,20)+segel((-50,-58,9),(4,-58,8),(4,-33,15),(-50,-33,15),'tarnnetz',1.6,7)+segel((-50,33,15),(4,33,15),(4,58,8),(-50,58,9),'tarnnetz',1.6,7)
    if A=='bombe': S+=bombe((-26,0,37),(1,0,.0),30,5.2)+kiste((-34,0,32.6),(3,9,3),'warn')+kiste((-18,0,32.6),(3,9,3),'warn')+bombenstapel(-18,46,6)+bombenstapel(-42,-48,5)+kisten([(-4,-46,5,4),(2,-46,5,-6),(-1,-46.4,4.6,12)])
    return S,dict(EXITSTART=(14.7,.1,.3),EXITEND=(57.8,.1,.3),SMOKE01=(-34,12,33),FIRE01=(7,43,1),SMOKE02=(-22,-20,20),SMOKE03=(48,-46,12)),[(12,0,.6,20),(54,20,.6,14),(54,-20,.6,14),(20,-32,.6,12)]
def turm_(x,y): return [dreh((x,y,2.8),(0,0,1),[(0,3.6),(.6,3.9),(3.0,3.0),(3.6,.4)],'sand',12,platten=2.4)]+rohr((x+2.6,y,4.4),(x+12,y,4.6),.55,'lauf',8)
def kaserne():
    S=platte_(-41,41,-51,51)+platte_(-6,41,-7,7,'piste',.25)
    S+=haus(-22,0,32,46,14)+haus(-28,-12,18,20,10,13.5,tuer='')+haus(-10,38,46,20,11,tuer='y')+dachkram(-20,39,10.6)+dachkram(0,39,10.6,1)
    S+=kiste((-5,0,5.4),(3,14,10.8),WAND[A])+kiste((-3.4,0,4.4),(.3,8,8.8),'dunkel',seiten='X')+kiste((-4.6,0,11.3),(4.4,15.6,1.2),'team')
    S+=segel((-4,-22,12),(10,-23,9),(10,-9,9),(-4,-8,12),TUCH[A])+pfosten(10,-23,0,9.2)+pfosten(10,-9,0,9.2)
    # Uebungsplatz mit Zielscheiben, Zelten und Hindernissen
    for i,y in enumerate((-46,-40,-34)): S+=rohr((-34,y,0),(-34,y,5),.25,'pfosten',5)+[scheibe((-33.7,y,5.4),(1,0,0),1.9,'landekreis',12)]
    for x in(16,28): 
        S+=[Stueck([[(x-5,-46+14*t,.2),(x,-46+14*t,7.4),(x+5,-46+14*t,.2)] for t in(0,1)],TUCH[A],(x,-39,0))]; S+=[Stueck([[(x-5,y,.2),(x,y,7.4),(x+5,y,.2)],[(x,y,.2)]*3],TUCH[A],('dir',0,v,0)) for y,v in((-46,-1),(-32,1))]+rohr((x,-47,0),(x,-47,8),.25,'pfosten',5)+rohr((x,-31,0),(x,-31,8),.25,'pfosten',5)
    for x in(2,6,10): S+=kiste((x-14,-40,1.0),(1,9,.5),'bohlen')+rohr((x-14,-44,0),(x-14,-44,1.6),.25,'pfosten',5)+rohr((x-14,-36,0),(x-14,-36,1.6),.25,'pfosten',5)
    S+=sandsaecke([(22,11),(38,11),(38,26)],h=3.4)+sandsaecke([(26,-12),(38,-12),(38,-26)],h=3.4)+lampe(36,46)+lampe(20,-10,11)
    S+=kisten([(24,38,4.6,10),(30,38,4,-8),(27,43,3.6,25)])+faesser([(22,28),(24.6,28.8),(23,31)])+mast(-34,18,13.6,16)+flagge(-14,-18,13.6,13)
    if A!='tarn': S+=wachturm(33,-46+92*0+0,13,7) if 0 else wachturm(32,34,13,7)
    if A=='grund': S+=kuppel(-28,-12,23.6,8)+kuppel(-16,14,13.8,6)+reifen(34,18)
    if A=='gift': S+=tank(-28,-12,6,8,23)+tank(-32,-32,4,12)+tank(-22,-32,4,15)+rohr((-22,-32,12),(-22,-22,11),.6,'gasrohr',8)+rohr((-28,-12,30),(-16,12,16),.6,'gasrohr',8)+tank(-14,14,4,6,13)+becken(26,20,14,10)
    if A=='tarn': S+=segel((-34,-22,15),(-6,-22,15),(-6,-34,8),(-34,-34,8),'tarnnetz',1.4,6)+segel((14,14,10),(38,14,8),(38,30,8),(14,30,11),'tarnnetz',1.4,6)+[q for x,y in((38,14),(38,30),(14,14)) for q in pfosten(x,y,0,9)]+mast(-20,20,13.6,22)
    if A=='bombe': S+=bombenstapel(16,20,5,8,1.3)+[q for i in range(3) for q in bombe((-32+9*i,14,16.5),(0,1,0),10,1.7)]+bombe((-28,-12,27),(1,0,0),17,3)+kiste((-28,-12,23.8),(8,7,1.4),'warn')+kiste((-3.2,0,9.6),(.4,13,1.6),'warn')
    return S,dict(EXITSTART=(-5.4,.1,.3),EXITEND=(37.6,.1,.3),SMOKE01=(-28,-12,24),SMOKE02=(-10,38,11),SMOKE03=(-16,14,14),FIRE01=(6,-16,9)),[(2,0,.6,14),(36,46,.6,13),(20,-10,.6,12),(-10,26,.6,10)]
def dachkram(x,y,z,i=0):
    """Klimakasten, Wassertank, Luke, Rohre"""
    S=kiste((x,y,z+1.4),(4.4,3.6,2.8),'grau',seiten='xXyYZ',platten=2.6)+[scheibe((x,y,z+2.86),(0,0,1),1.3,'gitter',10)]+kiste((x-6,y+2.4,z+.5),(3,3,1),'bohlen',seiten='xXyYZ')
    return S+rohr((x+2.2,y,z+.7),(x+7,y,z+.7),.3,'stahl',5)+([dreh((x+5,y-3.4,z),(0,0,1),[(0,1.5),(3.2,1.5),(3.7,.3)],'fassblau' if A=='grund' else FASS[A][0],10,zeichen=0)] if i%2==0 else [])
def waffenhaendler():
    S=platte_(-39,39,-61,61)+platte_(-36,39,-26,0,'piste',.25)
    H=22 if A!='tarn' else 18; HAEUSER.append((-13,-13,48,36,0,H)); S+=bogenhangar(-37,11,-13,18,H,'wellblech' if A!='tarn' else 'graugruen',WAND[A])
    for v in(1,-1): S+=kiste((9,-13+v*19.4,5),(5,3,10),WAND[A])+kiste((9,-13+v*19.4,10.4),(5.8,3.8,1.0),'team')
    S+=haus(-16,30,38,40,15)+haus(-22,38,20,20,8,14.5,tuer='')+dachkram(-6,20,14.6)
    S+=segel((3,14,12),(18,13,9),(18,47,9),(3,46,12),TUCH[A],1.4,6)+pfosten(18,13,0,9.2)+pfosten(18,30,0,9)+pfosten(18,47,0,9.2)
    # Werkstatt: Hebebock, Motoren, Reifen, Schrottwagen
    S+=kiste((12,22,1.6),(7,3,3.2),'bohlen')+kiste((12,22,4.4),(4,2.6,2.4),'motor')+kiste((12,38,1.6),(7,3,3.2),'bohlen')+kiste((13,38,3.9),(3,2,1.4),'kistenholz')+reifen(26,10,4)+reifen(30,10,3)+reifen(28,13.4,2)
    S+=kiste((28,30,2.2),(15,7,2.0),'rostplatte')+kiste((25,30,4.2),(6,6.4,2.2),'rostplatte')+[scheibe((28+a*5,30+v*3.6,1.7),(0,v,0),1.6,'felge',10) for a in(-1,1) for v in(1,-1)]
    S+=kisten([(30,48,5,8),(24,51,4,-14),(31,54,4,22)])+faesser([(14,54),(16.6,54.6),(15,57)])+lampe(34,3)+lampe(34,-30)+sandsaecke([(22,-56),(37,-56),(37,-38)],h=3.4)
    S+=haus(-22,-48,28,18,10,tuer='X')+kisten([(2,-50,5,12),(8,-49,4.4,-9),(4,-44,4,30)])+[q for i in range(4) for q in rohr((-4+1.9*i,-57,1),(16+1.9*i,-57,1),.9,'lauf',8)]
    if A!='tarn':   # Schwenkkran
        S+=kiste((20,-34,1),(6,6,2),'warn')+rohr((20,-34,2),(20,-34,24),.9,'stahl',8)+rohr((23,-36,23.4),(4,-23,24.4),.55,'lauf',6)+rohr((20,-34,15),(12,-28.4,23.8),.35,'stahl',5)+rohr((6,-24.4,24),(6,-24.4,14),.12,'stahl',4)+kiste((6,-24.4,12.6),(4,3,2.6),'motor')
    if A=='grund': S+=kuppel(-22,38,23,6)
    if A=='gift': S+=tank(-22,38,6,8,22.5)+tank(-30,8,3.6,14)+tank(26,-46,4.4,14)+becken(30,-14+38,1,1)[:0]+rohr((26,-46,11),(-8,-48,8.6),.6,'gasrohr',8)+[dreh((x,-13,H-.5),(0,0,1),[(0,1.7),(2.6,1.7),(2.6,2.5),(3.6,2.5),(4.3,.3)],'stahl',10) for x in(-28,-14,0)]
    if A=='tarn': S+=segel((-34,-39,13),(-8,-39,13),(-8,-60,7),(-34,-60,7),'tarnnetz',1.2,6)+mast(-30,46,14.6,22)+segel((20,-28,9),(38,-28,8),(38,-52,8),(20,-52,9),'tarnnetz',1.4,6)+[q for x,y in((20,-28),(38,-28),(38,-52),(20,-52)) for q in pfosten(x,y,0,8.6)]
    if A=='bombe': S+=[q for i in range(4) for q in bombe((-31+10*i,-13,H+.9),(0,1,0),12,1.8)]+bombenstapel(22,-46,5,9,1.4)+bombe((-22,38,25.6),(1,.2,0),17,2.8)+kiste((11.3,-13,H-1),(.4,14,1.6),'warn')
    return S,dict(EXITSTART=(-12.7,-13,0),EXITEND=(60.6,-13,0),SMOKE01=(-22,38,23),SMOKE02=(-20,-13,H),SMOKE03=(-22,-48,10),FIRE01=(20,30,3)),[(14,-13,.6,17),(34,3,.6,13),(34,-30,.6,13),(10,30,.6,12)]
def palast():
    S=platte_(-42,42,-57,57)+platte_(14,42,-7,7,'tuchrot',.3)
    S+=haus(-12,0,46,74,15)+haus(-18,0,30,40,14,14.5,tuer='X')
    HAEUSER_=len(HAEUSER)
    for a,b in((10,-38),(10,38),(-34,-38),(-34,38)):
        S+=haus(a,b,14,14,24,fenster=True,tuer=''); S+=kuppel(a,b,24.4,6) if A in('grund','gift') else kiste((a,b,27),(7,7,5),WAND[A])+kiste((a,b,29.8),(8.4,8.4,1),'team')
    # Saeulengang
    S+=kiste((17,0,11),(9,50,1.6),'lehm')+kiste((17,0,12.3),(9.8,51,1.1),'team')
    for y in np.linspace(-23,23,8): S+=[dreh((20,y,.2),(0,0,1),[(0,1.5),(.8,1.5),(1.0,1.0),(8.8,.9),(9.4,1.5),(10.2,1.5)],WAND[A],10)]
    S+=kiste((30,-12,1.6),(16,3,3.2),WAND[A])+kiste((30,12,1.6),(16,3,3.2),WAND[A])+lampe(37,-12,12)+lampe(37,12,12)
    S+=segel((-34,-46,13),(6,-46,13),(6,-56,8),(-34,-56,8),TUCH[A],1.2,6)+[q for x in(-34,-14,6) for q in pfosten(x,-56,0,8.4)]+kisten([(-26,-51,4,8),(-20,-51,3.4,-12)])+faesser([(-8,-52),(-5,-51),(-2,-53)])
    S+=flagge(-30,-12,28.5,18)+flagge(-30,6,28.5,18)+sandsaecke([(26,-30),(39,-30),(39,-48)],h=3.4)+sandsaecke([(26,30),(39,30),(39,48)],h=3.4)
    if A!='gift': S+=[dreh((31,40,.2),(0,0,1),[(0,5),(1.6,5),(1.6,4.2),(1.2,4.2)],'lehm',16),scheibe((31,40,1.5),(0,0,1),4.3,'glas',16,loecher=0),dreh((31,40,1),(0,0,1),[(0,.8),(3.4,.6),(3.6,1.8),(4.2,1.9)],WAND[A],12)] if A=='grund' else []
    S+=kuppel(-18,0,28.6,12) if A in('grund','tarn') else []
    if A=='gift': S+=tank(-18,0,11,7,28)+becken(31,40,14,16)+tank(30,-40,4.6,12)+rohr((30,-40,10),(17,-38,16),.7,'gasrohr',8)+rohr((-18,8,33),(-34,38,28),.7,'gasrohr',8)+rohr((-18,-8,33),(-34,-38,28),.7,'gasrohr',8)
    if A=='tarn': S+=mast(10,-38,29.8,18)+mast(10,38,29.8,18)+schuessel(-34,38,34,4.6)+segel((-34,46,13),(6,46,13),(6,56,8),(-34,56,8),'tarnnetz',1.2,6)+segel((24,-28,11),(40,-28,9),(40,-52,9),(24,-52,11),'tarnnetz',1.2,6)+[q for x,y in((24,-28),(40,-28),(40,-52),(24,-52)) for q in pfosten(x,y,0,10)]
    if A=='bombe': S+=[dreh((-18,0,28.4),(0,0,1),[(0,9),(2,9),(2.4,7)],'warn',16)]+bombe((-18,0,44),(0,0,1),30,5.6)+bombenstapel(26,42,4,9,1.4)+[q for y in(-38,38) for q in bombe((10,y,33),(1,0,0),14,2.2)]
    return S,dict(SMOKE01=(-18,0,30),SMOKE02=(-34,-38,26),SMOKE03=(10,38,26),FIRE01=(-10,-50,2),**{f'FIREPOINT{i+1:02d}':p for i,p in enumerate([(18.5,v*y,z) for y,z in((36,12),(40,12),(34,25.5),(42,25.5)) for v in(1,-1)]+[(x,v*46.5,z) for x,z in((6,12),(14,25.5),(-34,12)) for v in(1,-1)]+[(-42.5,v*38,12) for v in(1,-1)]+[(-36.5,v*12,11) for v in(1,-1)]+[(12.5,v*24,16) for v in(1,-1)])}),[(37,-12,.6,13),(37,12,.6,13),(17,0,.6,16)]
def lager():
    S=platte_(-35,35,-34,34)+platte_(-8,35,-10,10,'piste',.25)
    S+=haus(-20,0,26,58,17,tuer='')+kiste((-6.8,0,6.4),(.3,16,12.8),'dunkel',seiten='X')+kiste((-6.4,0,13.4),(1.6,18,1.4),'stahl')+dachkram(-22,-16,16.6)+haus(-23,16,16,18,8,16.5,tuer='')
    S+=segel((-7,-29,14),(13,-30,11),(13,-10,11),(-7,-10,14),TUCH[A],1.4,6)+segel((-7,10,14),(13,10,11),(13,30,11),(-7,29,14),TUCH[A],1.4,6)
    for y in(-30,-10,10,30): S+=pfosten(13,y,0,11.2)
    for i in range(2):
        for j in range(3-i):
            for y0,v in((-26,1),(26,-1)): S+=kiste((-2+3*i*.0,y0+v*(4.4*j+2.2*i),2.1+4.1*i),(4.2,4.2,4.0),'kistenholz' if (i+j)%3 or A!='bombe' else 'sprengstoff',dreh_=(j*7-i*5)%9-4,seiten='xXyYZ')
    S+=kisten([(24,-22,6,8),(24,-29,4.6,-10),(30,-24,4.6,18)])+(kiste((25,-22,8),(4,4,4),'kistenholz',dreh_=20) if A!='tarn' else [])+faesser([(20,24),(22.6,24.6),(21,27),(26,29)])+lampe(31,13)+lampe(31,-13)
    S+=kiste((24,21,1.7),(10,5,.8),'bohlen')+[scheibe((24+a*3,21+v*2.7,1.3),(0,v,0),1.2,'felge',10) for a in(-1,1) for v in(1,-1)]+kiste((24,21,3.6),(4,4,3),'sandsack',dreh_=8)
    S+=rohr((-30,-26,17),(-30,-26,24),.5,'stahl',6)+flagge(-10,26,16.6,12)
    if A=='grund': S+=kuppel(-23,16,25,6)
    if A=='gift': S+=tank(-23,16,5.6,7,24)+tank(27,28,4,10)+rohr((-23,11,30),(-30,-26,22),.6,'gasrohr',8)+tank(-14,-22,3.6,6,16.4)
    if A=='tarn': S+=mast(-23,16,24.6,14)+segel((16,-14,9),(34,-14,8),(34,-33,8),(16,-33,9),'tarnnetz',1.4,6)+[q for x,y in((16,-14),(34,-14),(34,-33),(16,-33)) for q in pfosten(x,y,0,8.6)]
    if A=='bombe': S+=bombe((-23,16,27),(1,0,0),15,2.6)+[q for i in range(3) for q in bombe((-14,-24+4.6*i,18.6),(1,0,0),11,1.6)]
    return S,dict(SMOKE01=(-22,-16,18),SMOKE02=(-23,16,25),SMOKE03=(0,-20,12),FIRE01=(24,-22,6)),[(2,0,.6,14),(31,13,.6,12),(31,-13,.6,12)]
def markt():
    S=platte_(-34,34,-34,34)
    S+=haus(-20,-10,24,34,14)+haus(-22,-14,16,18,12,13.5,tuer='X')+haus(-18,22,28,20,10)+dachkram(-14,24,9.6)
    F=dict(grund=('tuch','tuchrot','tuchgruen'),gift=('tuchgruen','tuch','tuchgruen'),tarn=('tarnnetz','tuchgrau','tarnnetz'),bombe=('tuchrot','tuch','tuchrot'))[A]
    for i,(x,y) in enumerate(((6,-25),(24,-25),(24,-4),(24,17),(6,25))):    # Marktstaende
        S+=segel((x-7,y-6,9),(x+7,y-6,7),(x+7,y+6,7),(x-7,y+6,9),F[i%3],.8,5)+[q for a in(-1,1) for b in(-1,1) for q in pfosten(x+a*6.8,y+b*5.8,0,9 if a<0 else 7)]
        S+=kiste((x+2,y,1.5),(4,9,3),'bohlen',seiten='xXyYZ')+[q for k in range(3) for q in kiste((x+2,y-3+3*k,3.7),(2,2,1.4),('kistenholz','sprengstoff' if A=='bombe' else 'sandsack','kistenholz')[k],dreh_=k*13)]
        S+=(fass((x-3,y+3,1.75),(0,0,1),1.12,3.4,FASS[A][i%len(FASS[A])],10,dichte=.8) if i%2 else kisten([(x-3,y-3,3,15)]))
    S+=schuessel(-8,-18,18,4)+schuessel(-30,24,14,3.4,(.4,.5,.6))+schuessel(-26,30,14,2.6,(.6,.2,.6))+mast(-29,-7,25.5,12)+lampe(9,4,14)+flagge(-15,-20,25.5,12)
    S+=kiste((4,4,1.2),(8,6,.4),'tuchrot' if A!='tarn' else 'tuchgrau',dreh_=14)+rohr((-6,-2,13),(12,-4,9),.08,'schwarz',4)
    if A=='grund': S+=kuppel(-23,-15,25.8,6)
    if A=='gift': S+=tank(-23,-15,5.4,6,25)+tank(-3,12,3.4,11)+rohr((-3,12,9),(-9,20,8),.5,'gasrohr',8)
    if A=='tarn': S+=segel((-8,-26,13),(-8,8,13),(8,8,10),(8,-14,10),'tarnnetz',1.4,6)+pfosten(8,8,0,10)+pfosten(8,-14,0,10)+mast(-14,-22,25.5,16)
    if A=='bombe': S+=bombe((-23,-15,28.4),(1,0,0),14,2.6)+bombenstapel(-28,22,3,8,1.3,9.6)
    return S,dict(SMOKE01=(-22,-14,26),SMOKE02=(-18,22,10),SMOKE03=(6,-25,8),FIRE01=(6,25,3)),[(9,4,.6,17),(24,-25,.6,10),(24,17,.6,10)]
def scud():
    """Rundsockel und Umbauung; Raketen, Schienen und Hebebuehnen bleiben die des Originals"""
    S=platte_(-70,70,-66,66,dichte=.4)+[dreh((.6,.8,0),(0,0,1),[(0,49),(1.7,48),(2.0,47)],'lehm',40,dichte=.6),scheibe((.6,.8,2.0),(0,0,1),47,'piste',40,dichte=.5),dreh((.6,.8,2.0),(0,0,1),[(0,48.2),(1.2,48.2),(1.2,46.8),(0,46.8)],'team',40,dichte=.7)]
    # Kessel in der Mitte, aus dem beim Start das Gift quillt
    S+=[dreh((.6,.8,1.6),(0,0,1),[(0,11),(1,10.4),(7,8.8),(11,9.6),(11.6,9.6),(11.6,8.2)],'gifttank' if A=='gift' else 'rostplatte',20),scheibe((.6,.8,12.4),(0,0,1),8.6,'gift',20)]+[dreh((.6,.8,z),(0,0,1),[(0,r),(.9,r)],'warn' if A!='tarn' else 'stahl',20) for z,r in((5,9.9),(10.4,10))]
    for a,b in((-56,-52),(-56,52),(56,52)): S+=haus(a,b,22,22,12,tuer='X' if a<0 else 'x')
    S+=dachkram(-54,-52,11.6)+dachkram(58,52,11.6,1)+(wachturm(58,-54,15) if A!='tarn' else haus(58,-54,16,16,9,fenster=False))
    for a in range(0,360,45): q=math.radians(a+22); S+=lampe(.6+53*math.cos(q),.8+53*math.sin(q),11) if a%90==0 else []
    for v in(1,-1): S+=mauer([(-42,v*63),(40,v*63)],h=6)
    S+=mauer([(-67,-38),(-67,38)],h=6)+faesser([(62,-34),(64.4,-33),(63,-30.6)])+kisten([(62,30,5,8),(63,24,4,-12)])+flagge(-62,-60,11.6,16)+schuessel(-50,56,16,4)
    if A=='grund': S+=kuppel(-58,-54,12,7)
    if A=='gift': S+=tank(-58,46,6,9,11.4)+tank(63,-8,5,18)+tank(63,6,5,14)+rohr((63,-8,15),(48,-4,3),.8,'gasrohr',8)+rohr((-52,46,17),(-38,30,3),.8,'gasrohr',8)+[]
    if A=='tarn': S+=mast(-60,-46,11.6,24)+segel((-67,-40,13),(-45,-40,13),(-45,-18,7),(-67,-18,7),'tarnnetz',1.4,6)+segel((-67,40,13),(-45,40,13),(-45,20,7),(-67,20,7),'tarnnetz',1.4,6)+segel((52,-26,9),(69,-26,8),(69,26,8),(52,26,9),'tarnnetz',1.6,7)+[q for y in(-26,0,26) for q in pfosten(69,y,0,8.6)+pfosten(53,y,0,9)]
    if A=='bombe': S+=bombenstapel(52,-10,5,12,1.7)+bombe((-57,-53,15),(1,0,0),18,3)+bombe((-57,51,15),(1,0,0),18,3)+kisten([(63,12,5,4),(63,18,5,-6)])
    return S,dict(SMOKE01=(-56,-52,14),SMOKE02=(-56,52,14),SMOKE03=(56,52,14),FIRE01=(60,-20,2)),[(.6+53*math.cos(math.radians(a+22)),.8+53*math.sin(math.radians(a+22)),2.4 if 0 else .7,12) for a in(0,90,180,270)]
def stinger():
    S=[scheibe((0,0,.12),(0,0,1),35,BODEN[A],28,dichte=.8)]; R=23
    P=lambda a,r=R:(r*math.cos(math.radians(a)),r*math.sin(math.radians(a)))
    for a in range(24,336,24): S+=sandsaecke([P(a),P(a+24)],h=5.0,b=3.2)
    for a in range(24,336,48): S+=sandsaecke([P(a+3,R-.4),P(a+21,R-.4)],h=7.4,b=2.2)
    for a in(24,120,240,336): q=P(a); S+=kiste((*q,4.4),(3.6,3.6,8.8),'team' if a in(24,336) else 'bohlen',dreh_=a)
    for a in range(0,360,60): q=P(a+30,31); S+=kiste((*q,1.6),(5.5,1.4,3.2),'warn' if A=='bombe' else 'bohlen',dreh_=a+120)
    S+=[scheibe((0,0,.6),(0,0,1),20,'bohlen',20,dichte=.8)]+[dreh((0,0,.1),(0,0,1),[(0,20.6),(.5,20)],'bohlen',20,dichte=.4)]
    S+=[scheibe((x,y,1.8),(0,0,1),4.2,'sandsack',10,dichte=.8) for x,y in((14.25,6.7),(6.6,-15),(-15.1,.45))]+[dreh((x,y,.5),(0,0,1),[(0,4.9),(1.3,4.2)],'sandsack',10,dichte=.8) for x,y in((14.25,6.7),(6.6,-15),(-15.1,.45))]
    S+=[q for i in range(3) for q in kiste((-4+4.4*i,14.6,1.9),(3.8,8,2.6),'kistenholz' if A!='bombe' else 'sprengstoff',dreh_=4*i-4)]+[q for i in range(3) for q in rohr((-6,12+2*i,4),(6,11.4+2*i,4),.75,'rakete',8)]
    S+=rohr((0,-2,0),(0,-2,17),.4,'pfosten',6)+rohr((-10,16,0),(-10,16,13),.3,'pfosten',6)+rohr((-13,-14,0),(-13,-14,13),.3,'pfosten',6)
    S+=segel((-1,17,12),(1,-2,16),(-14,-15,12),(-21,3,11),TUCH[A] if A!='grund' else 'tuch',1.6,7)+flagge(-10,16,9,9)
    if A=='gift': S+=tank(-4,-10,3,7)+tank(3,4,2.4,5)+rohr((-4,-10,8),(6,-12,2),.4,'gasrohr',7)
    if A=='tarn': S+=mast(0,-2,8,18)
    if A=='bombe': S+=[q for i in range(2) for q in bombe((-3+3.4*i,4,2.4),(0,1,0),9,1.4)]
    if A=='grund': S+=faesser([(0,6),(-3,5)])
    HAEUSER.append((0,0,38,38,0,10)); return S,dict(SPAWNPOINT01=(14.25,6.71,1.84),SPAWNPOINT02=(-15.12,.45,1.84),SPAWNPOINT03=(6.58,-14.96,1.85),SMOKE01=(-4,8,4),SMOKE02=(8,0,2),SMOKE03=(-10,-8,3),FIRE01=(-2,14,4)),[(4,0,.9,15)]
def tunnel():
    """Erdhuegel mit Stollen nach +x und Geschuetz obenauf (Knochen wie im Original)"""
    rng=np.random.default_rng(3); a=np.linspace(0,2*math.pi,25); G=[]
    for r,z in((26,.05),(23.5,3.2),(19.5,8.0),(14,11.8),(8,13.6),(0,14.0)):
        ring_=[]
        for i,q in enumerate(a[:-1]):
            k=1+rng.uniform(-.05,.05); off=max(0,math.cos(q))**6; x,y=r*k*math.cos(q)-2,r*k*math.sin(q); ring_.append((min(x,9+0*off) if abs(y)<9 and x>0 else x,y,z*(1 if not(abs(y)<9 and x>9) else 1)))
        G.append(ring_+[ring_[0]])
    S=[scheibe((0,0,.08),(0,0,1),30,'erde',24,dichte=.6)]+[Stueck(G,'erde',(0,0,-10),zu=True,dichte=.9)]+[viereck((-2,-10,.2),(34,-10,.2),(34,10,.2),(-2,10,.2),BODEN[A],(0,0,1))]
    # Stollenmund aus Balken
    S+=kiste((13,0,4.6),(.3,12,9.2),'schwarz',seiten='X')+[q for v in(1,-1) for q in kiste((14.6,v*7,5.2),(4,2,10.4),'bohlen')+kiste((20,v*7.4,3),(8,1.4,6),'bohlen')+sandsaecke([(17,v*9.6),(29,v*12)],h=4.4,b=3)+sandsaecke([(8,v*11),(17,v*9.6)],h=8.5,b=3.2)]
    S+=kiste((14.8,0,11.2),(4.6,17.4,2.2),'bohlen')+kiste((14.8,0,12.8),(5.2,18.4,1.1),'team')+kiste((17.4,0,10.2),(.5,12,1),'warn' if A in('bombe','gift') else 'stahl')
    S+=[Stueck([[(9,v*8,12.6),(13,v*8,12.6)],[(9,-v*8,12.6),(13,-v*8,12.6)]],'bohlen',('dir',0,0,1)) for v in(1,)]
    S+=[dreh((-4.7,-.2,12.8),(0,0,1),[(0,8.4),(2.6,7.8),(3.0,6.6)],'sandsack',16),scheibe((-4.7,-.2,15.6),(0,0,1),7,'bohlen',16)]
    T=[dreh((-4.7,-.2,15.9),(0,0,1),[(0,4.8),(1.2,5.0),(3.6,4.4),(5.0,3.0),(5.3,.3)],'graugruen' if A=='tarn' else 'gifttank' if A=='gift' else 'rostplatte' if A=='bombe' else 'sand',14),dreh((-4.7,-.2,16.3),(0,0,1),[(0,5.15),(.9,5.15)],'team',14)]+kiste((-9,-.2,18),(3.4,5,2.6),'kistenholz')
    for s in T: s.knochen='TURRET01'
    B=[q for v in(-1,1) for q in rohr((-3.8,v*1.0-.2,18.9),(4.6,v*1.0-.2,18.9),.5,'lauf',8)]+kiste((-1.2,-.2,18.9),(3.4,3.8,2.6),'stahl') if A!='gift' else rohr((-3.8,-.2,18.9),(4.6,-.2,18.9),1.0,'gasrohr',10,r2=.7)
    for s in B: s.knochen='BARREL01'
    S+=T+B+lampe(24,13,9)+faesser([(-24,-14),(-21.6,-17),(-23,17)])+kisten([(-12,-25,4,14),(-17,-22.6,3.4,-8),(5,25,3.8,20)])+[q for a in(100,140,220,260) for q in sandsaecke([(24*math.cos(math.radians(a-14))-2,24*math.sin(math.radians(a-14))),(24*math.cos(math.radians(a+14))-2,24*math.sin(math.radians(a+14)))],h=5,b=3)]+rohr((-16,-8,8),(-16,-8,17),.8,'stahl',8)+flagge(4,10,10,12)
    if A=='gift': S+=tank(-25,6,4,12)+rohr((-25,6,12),(-10,3,14),.55,'gasrohr',8)
    if A=='tarn': S+=[q for v in(1,-1) for q in segel((-26,v*22,8),(5,v*26,9),(1,v*11,15.5),(-20,v*9,14.5),'tarnnetz',-1.2,7)+pfosten(-26,v*22,0,8)+pfosten(5,v*26,0,9)]
    if A=='bombe': S+=[q for i in range(2) for q in bombe((-7+3.6*i,25.5,1.8),(0,1,0),9,1.5)]
    if A=='grund': S+=segel((14,-10,13.5),(24,-10,11),(24,10,11),(14,10,13.5),'tuch',.8,5)+pfosten(24,-10,0,11)+pfosten(24,10,0,11)
    HAEUSER.append((-3,0,30,34,0,11)); K=dict(EXITSTART=(3.5,0,-.5),EXITEND=(34.5,0,0),SMOKE01=(-10,8,12),SMOKE02=(6,-10,8),SMOKE03=(-4,0,18),STEAM01=(6,8,6),FIRE01=(-20,-10,2),TURRET01=(-4.71,-.21,16.32),BARREL01=('TURRET01',(-3.83,-.21,18.92)),BARRELMS01=('BARREL01',(4.7,-.2,18.97)),BARRELFX01=('BARREL01',(8.0,-.2,18.98)))
    if A=='gift': K.update(BARRELM01=('BARREL01',(4.7,-.2,18.97)))
    return S,K,[(24,0,.6,14)]
BAU=dict(kommando=kommando,kaserne=kaserne,waffenhaendler=waffenhaendler,palast=palast,lager=lager,markt=markt,scud=scud,stinger=stinger,tunnel=tunnel)
def bau(name,art):
    global A; A=art; HAEUSER.clear(); return BAU[name]()
def lichter(S,O): return [s for s in S if s.stil in('schwarz','glut','glas') or s.stil=='gift' and np.ptp(s.P[...,2])<.05],[(*o,(255,176,84)) for o in O]

# ------------------------------------------------------------------ Aufruestungen als zweites Modell
def netz_ueber(x,y,b,t,z,h,rng,rand_=5,offen=0):
    X=np.linspace(-1,1,9); o=z+h+1.7
    def p(u,v):
        px,py=u*(b/2+rand_),v*(t/2+rand_); d=max(abs(px)-b/2,abs(py)-t/2,0)/rand_; zz=o-min(h*.62,9)*d**1.3-(.7*math.sin(u*5+v*3)+.6*math.sin(v*7))*(.3+.7*d); return (x+px+rng.uniform(-.7,.7),y+py+rng.uniform(-.7,.7),max(.4,zz))
    G=[[p(u,v) for v in X] for u in X]; return [Stueck(G,'tarnnetz',('dir',0,0,1)),Stueck(c(G)-(0,0,.2),'tarnnetz',('dir',0,0,-1),dichte=.4)]
def fremd(name,art):
    """Haeuser von Flugplatz und Panzerschmiede (platz.py, schmiede.py), damit auch sie ihre Aufruestung zeigen"""
    if name=='flugplatz': return [(-75,v*59.2,40,32,0,16.5) for v in(1,-1)]+[(-75.5,v*25.6,39,32,0,15) for v in(1,-1)]+([(-72,0,26,21,0,9)] if art=='tarn' else [(-70,0,17,17,0,19),(-72,0,10,10,19,20)])
    return [(-17,0,58,61,0,26 if art=='tarn' else 34),(-26,-42,30,12,0,9) if art=='tarn' else (-28,-40,32,17,0,17)]
def zusatz(name,art,was):
    """was: P Panzerung, T Tarnnetz, G Giftrohre, B Sprengladung, F Flickwerk"""
    global A
    if name in BAU: bau(name,art); H=list(HAEUSER)
    else: A=art; H=fremd(name,art)
    S=[]; rng=np.random.default_rng(len(name)*7+ord(was))
    if name in('stinger','tunnel') and (was!='T' or name=='stinger'):   # rund: ringsum, vorn bleibt der Eingang frei
        cx,R,z=(0,26.6,6.2) if name=='stinger' else (-2,25,5.5); W=np.arange(48,313,24.); P=lambda a,r=R,z=z:(cx+r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),z)
        if was=='G':
            for k,(a,b) in enumerate(zip(W,W[1:])): S+=rohr(P(a),P(b),.6,'gasrohr' if k%3==1 else 'stahl',7)+rohr(P(a,z=0),P(a),.35,'stahl',5,enden=False)
            for a in W[::2]: x,y,_=P(a); S+=[dreh((x,y,z),(0,0,1),[(-1,.9),(0,1.3),(2.6,1.3),(3.2,.5)],'gifttank',10)]+rohr((x,y,z),P(a,R+3,z-2),.4,'stahl',6,r2=.8)
            for a in(150,210) if name=='stinger' else (120,): x,y,_=P(a,R+3); S+=tank(x,y,2.4,6)
        if was=='B':
            for a in W: S+=kiste(P(a,z=1.7),(1.8,4.4,3.4),'sprengstoff',dreh_=a,seiten='xXyYZ')+kiste(P(a,R+1,2),(.3,1,1),'glut',dreh_=a,seiten='X')
            for a,b in zip(W,W[1:]): S+=rohr(P(a,z=3.6),P(b,z=3.6),.16,'schwarz',4)
            for a in(96,264): m=P(a,R+3.6,1.9); S+=bombe(m,(-math.sin(math.radians(a)),math.cos(math.radians(a)),0),12,1.8)
        if was=='T':
            U=np.arange(40,321,20.); G=[[P(a,r,q+rng.uniform(-.5,.5)) for r,q in((18.5,12.6),(23,11.2),(28,7),(32,2.2))] for a in U]; S+=[Stueck(G,'tarnnetz',('dir',0,0,1)),Stueck(c(G)-(0,0,.2),'tarnnetz',('dir',0,0,-1),dichte=.4)]+[q for a in U[::2] for q in pfosten(*P(a,19)[:2],0,12.4)]
        return S
    for i,(x,y,b,t,z,h) in enumerate(H):
        n=max(1,int(b/11)); m=max(1,int(t/11)); hoch=z>0
        if was=='T': S+=netz_ueber(x,y,b,t,z,h,rng,5 if not hoch else 3)
        if was=='T' and not hoch: S+=[q for a in(-1,1) for e in(-1,1) for q in pfosten(x+a*(b/2+4.6),y+e*(t/2+4.6),0,max(3,h-7))]
        if was=='P':
            for v in(1,-1):
                for k in range(n): S+=kiste((x-b/2+(k+.5)*b/n,y+v*(t/2+.7),z+h*.36),(b/n*.86,.7,h*.58),('rostplatte','lochblech','graugruen')[(k+i)%3],seiten='xXyYZ')
                for k in range(m):
                    q=y-t/2+(k+.5)*t/m
                    if v>0 and abs(q-y)<5 and not hoch: continue
                    S+=kiste((x+v*(b/2+.7),q,z+h*.36),(.7,t/m*.86,h*.58),('lochblech','rostplatte','graugruen')[(k+i)%3],seiten='xXyYZ')
            if not hoch: S+=[q for v in(1,-1) for q in sandsaecke([(x-b/2,y+v*(t/2+2.6)),(x+b/2,y+v*(t/2+2.6))],h=2.8)]
            for a in(1,-1):
                for e in(1,-1): S+=rohr((x+a*(b/2+.6),y+e*(t/2+.6),z),(x+a*(b/2+.6),y+e*(t/2+.6),z+h+2.4),.55,'stahl',6)
        if was=='G':
            for v in(1,-1): S+=rohr((x-b/2-1,y+v*(t/2+1.1),z+h*.8),(x+b/2+1,y+v*(t/2+1.1),z+h*.8),.6,'gasrohr',7)+rohr((x+v*(b/2+1.1),y-t/2-1,z+h*.8),(x+v*(b/2+1.1),y+t/2+1,z+h*.8),.6,'gasrohr',7)
            for a in(1,-1):
                for e in(1,-1): px,py=x+a*(b/2+1.4),y+e*(t/2+1.4); S+=[dreh((px,py,z+h*.8),(0,0,1),[(-1,.9),(0,1.2),(2.4,1.2),(3,.5)],'gifttank',10)]+rohr((px,py,z+h*.8),(px+a*2.4,py+e*2.4,z+h*.8-1.6),.4,'stahl',6,r2=.8)
            S+=tank(x-b*.28,y+t*.28,2.4,4,z+h)
        if was=='B':
            for v in(1,-1):
                for k in range(n): S+=kiste((x-b/2+(k+.5)*b/n,y+v*(t/2+.9),z+1.9+h*.2*(k%2)),(3.4,1.6,3.2),'sprengstoff',seiten='xXyYZz')+kiste((x-b/2+(k+.5)*b/n,y+v*(t/2+1.8),z+2+h*.2*(k%2)),(1,.3,1),'glut',seiten='yY')
                S+=rohr((x-b/2,y+v*(t/2+.5),z+h*.62),(x+b/2,y+v*(t/2+.5),z+h*.62),.16,'schwarz',4)+kiste((x,y+v*(t/2+.3),z+h*.8),(b*.96,.4,1.1),'warn',seiten='xXyYZz')
            if t>14: S+=bombe((x-b*.25,y,z+h+2),(0,1,0),min(12,t*.6),1.8)+bombe((x+b*.2,y,z+h+2),(0,1,0),min(12,t*.6),1.8)
        if was=='F':
            for v in(1,-1):
                for k in range(n):
                    if (k+i)%2==0: S+=kiste((x-b/2+(k+.5)*b/n,y+v*(t/2+.4),z+h*(.35+.1*k%.4)),(b/n*.6,.5,h*.42),'rostplatte',neig=6*(-1)**k,seiten='xXyYZz')
            q=y+(t/2+3); S+=[r for a in(-.4,.4) for e in(1.2,4.4) for r in rohr((x+a*b,y+t/2+e,z),(x+a*b,y+t/2+e,z+h+3),.22,'stahl',5)]+kiste((x,y+t/2+2.8,z+h*.55),(b*.86,3.4,.4),'bohlen')+kiste((x,y+t/2+2.8,z+h*.98),(b*.86,3.4,.4),'bohlen')
            if not hoch: S+=kiste((x+b*.2,y-t*.2,z+h+1),(5,4,3),'motor',seiten='xXyYZ')
    return S
def fertig(name,art,G=1024,schaden=0,schnee=0):
    form.SCHNEE=schnee; S,K,O=bau(name,art); a=[s for s in S if s.stil!='team']; b=[s for s in S if s.stil=='team']; X,D=atlas(a,G,77,schaden,rand=2); Y,_=atlas(b,512,78,schaden,rand=2); form.SCHNEE=0.; return a,b,X,Y,D,K,O
