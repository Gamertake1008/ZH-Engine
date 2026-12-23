"""Die vier Stahlwerke Chinas, jedes ein eigenes Bauwerk (vorn = +x, dort fahren die Fahrzeuge heraus):
  C  Huettenwerk: Hochofen mit Schraegaufzug, drei Winderhitzer, Giesshalle, Ringelschornsteine, Torhaus mit Pagodendach
  P  Walzwerk: Halle mit Saegezahndach, davor der offene Hof unter einem Portalkran, gluehende Brammen auf dem Rollgang
  I  Ziegelhof: ummauerter Hof mit Ehrentor, Montagehalle mit doppeltem Ziegeldach, zwei Volks-Hochoefen aus Backstein, Holzderrick
  N  Reaktorhalle: Reaktorkuppel, Kuehlturm, Tonnenhalle mit blauen Rippen, offenes Abklingbecken
werk(fassung) -> Stuecke, Lichter, Knochen, (Ausfahrt y, Entstehung x, Hoehe)"""
from panzer_b import *
import form
def _backstein(st,H,B,D,pos,nor,maske,rng):
    yy,xx=np.mgrid[:H,:B]; h=max(4,int(D*.95)); b=max(8,int(D*2.4)); r=yy//h; q=(xx+(r%2)*b//2); n=rauschen(rng,H,B,D*3,4)[...,None]; I=np.ones((H,B,3))*c(st.k.get('farbe',(150,72,50)),float)*(.74+.42*n)*(.86+.26*((r*7+(q//b)*13)%6/5))[...,None]; I[(yy%h<max(1,h//6))|(q%b<max(1,b//12))]=c((116,106,92))*.72; return I
def _trapez(st,H,B,D,pos,nor,maske,rng):          # Trapezblech, senkrecht gesickt
    yy,xx=np.mgrid[:H,:B]; g=max(4,int(D*1.1)); n=rauschen(rng,H,B,D*4,4)[...,None]; q=((yy if st.k.get('quer') else xx)%g)/g; I=np.ones((H,B,3))*c(st.k.get('farbe',(120,130,134)),float)*(.62+.55*np.clip(np.sin(q*2*math.pi)*1.6,-.5,1))[...,None]*(.82+.34*n); k=np.clip((n-.60)*6,0,1)*.45; return I*(1-k)+c((112,62,36))*k
def _ofen(st,H,B,D,pos,nor,maske,rng):            # genieteter Ofenmantel mit Rost und Kuehlwasserringen
    yy,xx=np.mgrid[:H,:B]; n=rauschen(rng,H,B,D*3.4,5)[...,None]; I=np.ones((H,B,3))*c(st.k.get('farbe',(122,82,62)),float)*(.62+.7*n); g=max(6,int(D*3)); h=max(6,int(D*4.4)); I[(xx%g<max(1,int(D*.14)))|((yy+(xx//g%2)*h//2)%h<max(1,int(D*.14)))]*=.45; I[(np.hypot(xx%g-g*.16,yy%max(4,g//3)-g//6)<D*.16)]*=1.6; return I
stil_=__import__('stil'); stil_.EXTRA.update(backstein=_backstein,trapez=_trapez,ofen=_ofen)
def saeule(x,y,z,P,st,n=16,**k): return [dreh((x,y,z),(0,0,1),P,st,n,**k)]
def schlot(x,y,h,r,st='backstein',ring=(176,40,30),**k):
    """gemauerter Schornstein mit rot-weissen Ringen"""
    S=saeule(x,y,.3,[(0,r*1.7),(3,r*1.6),(3.2,r*1.25),(h-14,r),],st,16,**k)
    for i in range(4): a=h-14+3.5*i; S+=saeule(x,y,.3,[(a,r*1.02),(a+3.5,r*.99)],'lack' if i%2==0 else 'keramik',16)
    return S+saeule(x,y,.3,[(h,r),(h+.1,r*1.25),(h+1.2,r*1.25),(h+1.2,r*.75)],'graugruen',16)+[scheibe((x,y,h+1.3),(0,0,1),r*.8,'schwarz',14)]
def fach(a,b,q,n,r=.28,st='rot',b_=None):
    """Fachwerktraeger von a nach b mit Querschnitt q (hoch)"""
    a,b=c(a,float),c(b,float); d=b-a; e=c((-d[1],d[0],0.)); e/=max(1e-6,np.linalg.norm(e)); w=(b_ or q)/2; S=[]; P=lambda t,s,z:a+d*t+e*s*w+c((0,0,z*q))
    for s in(1,-1):
        for z in(0,1): S+=rohr(P(0,s,z),P(1,s,z),r,st,4,enden=False)
        for i in range(n): S+=rohr(P(i/n,s,i%2),P((i+1)/n,s,1-i%2),r*.6,st,4,enden=False)
    return S+[t for i in range(n+1) for t in rohr(P(i/n,1,0),P(i/n,-1,0),r*.6,st,4,enden=False)]
def giebel(x0,x1,y0,y1,z,h,st,wand,ueber=1.6,farbe=None):
    """Satteldach, First laeuft in x"""
    m=(y0+y1)/2; k={'farbe':farbe} if farbe else {}; S=[]
    for v,y in((1,y1+ueber),(-1,y0-ueber)): d=ueber*h/((y1-y0)/2); S+=[viereck((x0-ueber,y,z-d),(x1+ueber,y,z-d),(x1+ueber,m,z+h),(x0-ueber,m,z+h),st,(0,v,1),glatt=False,**k),viereck((x0-ueber,y,z-d-.3),(x1+ueber,y,z-d-.3),(x1+ueber,m,z+h-.3),(x0-ueber,m,z+h-.3),'dunkel',(0,-v,-1),glatt=False,dichte=.3)]
    for x,s in((x1,1),(x0,-1)): S.append(Stueck([[(x,y0,z),(x,y0,z)],[(x,m,z),(x,m,z+h)],[(x,y1,z),(x,y1,z)]],wand,('dir',s,0,0),glatt=False))
    return S+rohr((x0-ueber,m,z+h),(x1+ueber,m,z+h),.5,'graugruen',6)
def halle(x0,x1,y0,y1,h,wand,tor,torh,fens=6,innen='dunkel',**k):
    """Hallenwaende mit offenem Tor (y-Bereich tor) in der Stirn +x"""
    a,b=tor; S=[]; W=lambda *p,aus,st=wand,**q:S.extend(V4(*p,st=st,aus=aus,**{**k,**q}))
    for v,y in((1,y1),(-1,y0)):
        W((x0,y,.3),(x1,y,.3),(x1,y,h),(x0,y,h),aus=(0,v,0)); W((x0,y-v*.6,.3),(x1,y-v*.6,.3),(x1,y-v*.6,h),(x0,y-v*.6,h),aus=(0,-v,0),st=innen,dichte=.35)
        if fens: S+=V4((x0+4,y+v*.12,h*.52),(x1-4,y+v*.12,h*.52),(x1-4,y+v*.12,h*.82),(x0+4,y+v*.12,h*.82),st='fenster',aus=(0,v,0),n=fens)
        for i in range(7): x=x0+(x1-x0)*i/6; S+=quader(x-.5,x+.5,min(y,y+v*1.0),max(y,y+v*1.0),.3,h,'graugruen')
    W((x0,y0,.3),(x0,y1,.3),(x0,y1,h),(x0,y0,h),aus=(-1,0,0)); W((x0+.6,y0,.3),(x0+.6,y1,.3),(x0+.6,y1,h),(x0+.6,y0,h),aus=(1,0,0),st=innen,dichte=.35)
    for p,q in((y0,a),(b,y1)):
        if q-p>.2: S+=quader(x1-1.2,x1,p,q,.3,torh,wand,**k)
    S+=quader(x1-1.2,x1,y0,y1,torh,h,wand,**k)
    for y in(a,b): S+=quader(x1-1.4,x1+.8,y-.8,y+.8,.3,torh+.8,'warn')
    return S+quader(x1-1.4,x1+.8,a-.8,b+.8,torh,torh+1.4,'graugruen')
def stern_(m,ax,oben,h): return bayi(m,ax,oben,h)
def grundplatte(x0,x1,y0,y1): return [viereck((x0,y0,.35),(x1,y0,.35),(x1,y1,.35),(x0,y1,.35),'hof',(0,0,1),glatt=False)]+[viereck(p,q,(q[0],q[1],-2.),(p[0],p[1],-2.),'beton',a,glatt=False,dichte=.6) for p,q,a in(((x0,y0,.35),(x1,y0,.35),(0,-1,0)),((x0,y1,.35),(x1,y1,.35),(0,1,0)),((x0,y0,.35),(x0,y1,.35),(-1,0,0)),((x1,y0,.35),(x1,y1,.35),(1,0,0)))]
def fahrbahn(x0,x1,y0,y1): return [viereck((x0,y0,.42),(x1,y0,.42),(x1,y1,.42),(x0,y1,.42),'strasse',(0,0,1),glatt=False)]
def lampe(L,x,y,h,v=1,f=(255,200,120)): L.append((x+v*2,y,.6,9,f)); return rohr((x,y,.3),(x,y,h),.25,'stahl',5,enden=False)+rohr((x,y,h),(x+v*2,y,h+.4),.2,'stahl',4,enden=False)+quader(x+v*2-.8,x+v*2+.8,y-.5,y+.5,h-.1,h+.5,'nachtlicht')
def werk_C():
    L=[]; K={}; S=grundplatte(-57,57,-58,58)+fahrbahn(-20,57,-46,-10)
    # Giesshalle mit Tor nach vorn
    S+=halle(-24,42,-52,-5,24,'trapez',(-46,-11),21,farbe=(128,58,44))+giebel(-24,42,-52,-5,24,11,'trapez','trapez',farbe=(86,96,94))+giebel(-14,32,-34,-23,33.4,4,'trapez','fenster',ueber=.8,farbe=(86,96,94))
    for v,y in((1,-23),(-1,-34)): S+=V4((-14,y,31),(32,y,31),(32,y,33.4),(-14,y,33.4),st='fenster',aus=(0,v,0),n=14)
    S+=losung((42.1,-28.5,23.2),(1,0,0),(0,0,1),30,3.4,'guete')[:0]+losung((42.95,-28.5,24.4),(1,0,0),(0,0,1),24,3.6,'guete')+stern_((42.2,-28.5,30.2),(1,0,0),(0,0,1),6.4)
    # Hochofen
    x,y=-8,27; S+=quader(x-15,x+15,y-15,y+15,.3,5,'beton')+saeule(x,y,5,[(0,11.5),(8,11.5),(14,13.4),(20,13.2),(44,8.2),(47,8.0)],'ofen',28)
    for z,r in((9,12.0),(17,14.0),(25,13.0),(33,11.4),(41,9.6)): S+=saeule(x,y,5+z-5,[(0,r-.6),(.02,r+.5),(1.0,r+.5),(1.02,r-.6)],'graugruen',28)
    for z,r in((22,16.4),(38,13.0),(52,12.0)): S+=saeule(x,y,z,[(0,8),(.01,r),(.6,r),(.61,8)],'graugruen',20)+reling([(x+r*math.cos(q),y+r*math.sin(q)) for q in np.linspace(0,2*math.pi,13)],z+.6,2.0)
    S+=bogenrohr([(x+15*math.cos(q),y+15*math.sin(q),15) for q in np.linspace(0,2*math.pi,25)],1.5,'ofen',farbe=(96,100,98))
    for q in np.linspace(0,2*math.pi,12,endpoint=False): S+=bogenrohr([(x+15*math.cos(q),y+15*math.sin(q),14),(x+13.6*math.cos(q),y+13.6*math.sin(q),9.6),(x+11.4*math.cos(q),y+11.4*math.sin(q),9)],.55,'stahl')
    S+=saeule(x,y,52,[(0,5.2),(4,5.0),(5,3.4),(9,3.4),(10,5.4),(15,5.4),(17,2)],'ofen',18)
    for i in range(4): q=math.pi/4+i*math.pi/2; S+=bogenrohr([(x+6*math.cos(q),y+6*math.sin(q),50),(x+7.4*math.cos(q),y+7.4*math.sin(q),62),(x+5*math.cos(q),y+5*math.sin(q),70),(x,y,73)],1.1,'ofen',farbe=(104,96,88))
    S+=bogenrohr([(x,y,73),(x+9,y+8,71),(x+22,y+14,52),(x+30,y+18,40)],1.8,'ofen',farbe=(104,96,88))+saeule(x+30,y+18,.3,[(0,3.4),(10,3.4),(16,7.4),(32,7.4),(38,2.4),(41,2)],'ofen',20,farbe=(98,104,102))
    for q in range(4): a=math.pi/4+q*math.pi/2; S+=rohr((x+30+7*math.cos(a),y+18+7*math.sin(a),.3),(x+30+7*math.cos(a),y+18+7*math.sin(a),20),.5,'stahl',5)
    S+=V4((x-3,y-15.1,6),(x+3,y-15.1,6),(x+3,y-15.1,9),(x-3,y-15.1,9),st='leuchte',aus=(0,-1,0),farbe=(255,150,50))[:0]+[viereck((x+15.1,y-4,1.2),(x+15.1,y+4,1.2),(x+15.1,y+3,5),(x+15.1,y-3,5),'leuchte',(1,0,0),farbe=(255,140,40))]+[viereck((x+15,y-2,.6),(x+34,y-2,.6),(x+34,y+2,.6),(x+15,y+2,.6),'leuchte',(0,0,1),farbe=(255,130,36))]+quader(x+15,x+34,y-3,y-2,.3,1.4,'backstein')+quader(x+15,x+34,y+2,y+3,.3,1.4,'backstein'); L+=[(x+24,y,1.6,14,(255,120,40)),(x+16,y,1.7,9,(255,140,50))]
    # Schraegaufzug mit Kuebel
    a,b=(50,y-7,1),(x+5,y-3,64); S+=fach(a,b,3.4,14,.4,'rot',5)+quader(44,56,y-12,y-2,.3,5,'beton'); 
    for t in(.35,.68): p=c(a)+(c(b)-c(a))*t; S+=rohr((p[0],p[1]-2,.3),(p[0],p[1]-2,p[2]),.5,'stahl',5)+rohr((p[0],p[1]+2,.3),(p[0],p[1]+2,p[2]),.5,'stahl',5)
    p=c(a)+(c(b)-c(a))*.5; S+=kipp(quader(p[0]-2.6,p[0]+2.6,p[1]-1.8,p[1]+1.8,p[2]+3,p[2]+6,'warn'),p,-48)
    # Winderhitzer
    for i,yy in enumerate((10,27,44)): S+=saeule(-43,yy,.3,[(0,7.4),(2,7.4),(2.01,6.6),(40,6.6),(40.01,7.4),(43,7.2),(46.4,5.4),(48.4,2.6),(49,.05)],'ofen',22,farbe=(112,116,112))+[t for z in(10,20,30) for t in saeule(-43,yy,z,[(0,6.5),(.02,7.0),(.8,7.0),(.82,6.5)],'graugruen',22)]
    S+=bogenrohr([(-36,2,20),(-34,10,20),(-34,27,20),(-26,27,17),(-22,27,15)],1.7,'ofen',farbe=(96,100,98))+bogenrohr([(-34,27,20),(-34,44,20),(-37,48,20)],1.7,'ofen',farbe=(96,100,98))
    S+=schlot(-45,-14,70,3.0)+schlot(-45,-36,62,3.0); K['STEAM01']=('CHASSIS',(-45,-14,72)); K['STEAM02']=('CHASSIS',(-45,-36,64)); K['STEAM03']=('CHASSIS',(x,y,75))
    # Torhaus mit Pagodendach, Losung, Fahnen
    S+=quader(40,54,2,12,.3,9,'holzrot')+pagode(47,7,9,18,14,6)+V4((54.1,3.6,3),(54.1,10.4,3),(54.1,10.4,7),(54.1,3.6,7),st='fenster',aus=(1,0,0),n=3)+fahne(54,-3,.3,22,8,5)+fahne(54,-54,.3,22,8,5)+laterne(55.6,3,8,1)+laterne(55.6,11,8,1)
    S+=quader(36,37,42,57,.3,9,'putzc')[:0]+quader(38,54,46,56,.3,3,'graugruen')+[t for i in range(5) for t in rohr((38.5+3.4*i,46.4,4.4),(38.5+3.4*i,55.6,4.4),1.4,'stahl',10)]+tm(-20,38,-52.14,2,8,-1)+td(-20,38,-49,-44,0)[:0]+V4((-57.05,-50,3),(-57.05,50,3),(-57.05,50,4),(-57.05,-50,4),st='team',aus=(-1,0,0))[:0]
    S+=tm(-22,40,-5+.14,2.5,8,1)+V4((42.12,-10,3),(42.12,-5.4,3),(42.12,-5.4,19),(42.12,-10,19),st='team',aus=(1,0,0))+V4((42.12,-51.6,3),(42.12,-47,3),(42.12,-47,19),(42.12,-51.6,19),st='team',aus=(1,0,0)); L+=[(50,-28,.7,20,(255,190,110)),(36,-28,.8,16,(255,150,70))]; S+=lampe(L,52,-7,12,1)+lampe(L,52,-50,12,1)+lampe(L,30,14,12,-1)
    return S,L,K,(-28.5,18)
def werk_P():
    L=[]; K={}; S=grundplatte(-57,57,-60,60)+fahrbahn(-10,57,-44,-8); st=dict(farbe=(92,104,114))
    # Halle mit Saegezahndach, Glasseiten nach vorn
    S+=halle(-56,-10,-56,56,20,'trapez',(-44,-8),19,fens=5,**st)
    for i in range(5):
        x0=-56+9.2*i; x1=x0+9.2; S+=V4((x0,-57,20.2),(x0,57,20.2),(x1-.6,57,28),(x1-.6,-57,28),st='trapez',aus=(-1,0,1),farbe=(70,80,88))+V4((x1,-57,20.2),(x1,57,20.2),(x1-.6,57,28),(x1-.6,-57,28),st='fenster',aus=(1,0,.1),n=20)
        for v in(1,-1): S.append(Stueck([[(x0,v*56.6,20),(x0,v*56.6,20.2)],[(x1-.6,v*56.6,20),(x1-.6,v*56.6,28)],[(x1,v*56.6,20),(x1,v*56.6,20.2)]],'trapez',('dir',0,v,0),glatt=False,**st))
    S+=losung((-9.0,-26,21.8),(1,0,0),(0,0,1),30,3.6,'mauer')+[scheibe((-8.8,28,13.4),(1,0,0),5.2,'sternrot',28)]+V4((-9.9,8,3),(-9.9,20,3),(-9.9,20,12),(-9.9,8,12),st='tor',aus=(1,0,0))+V4((-9.9,36,3),(-9.9,50,3),(-9.9,50,12),(-9.9,36,12),st='fenster',aus=(1,0,0),n=5)
    for v in(1,-1): S+=tm(-54,-12,v*56.15,2.5,8.5,v)
    S+=V4((-9.86,-56,2.5),(-9.86,-46,2.5),(-9.86,-46,17),(-9.86,-56,17),st='team',aus=(1,0,0))+V4((-9.86,-6,2.5),(-9.86,2,2.5),(-9.86,2,17),(-9.86,-6,17),st='team',aus=(1,0,0))
    # vier Schornsteine in einer Reihe
    for i,y in enumerate((14,26,38,50)): S+=saeule(-44,y,18,[(0,2.8),(36,2.2),(36.01,2.7),(37.4,2.7),(37.4,1.6)],'ofen',14,farbe=(92,96,98))+saeule(-44,y,47,[(0,2.32),(.02,2.6),(2.2,2.56),(2.22,2.3)],'warnring',14,m=10)+[scheibe((-44,y,55.3),(0,0,1),1.8,'schwarz',12)]; K[f'STEAM{i+1:02}']=('CHASSIS',(-44,y,56))
    # Portalkran ueber der Ausfahrt: Schienen, Beine, Fachwerkbruecke, Laufkatze mit Bramme
    for y in(-50,-2): S+=quader(-8,56,y-.6,y+.6,.4,1.0,'stahl')+[t for x in(16,30) for t in quader(x-2,x+2,y-1.4,y+1.4,1.0,3,'graugruen')+rohr((x,y,3),(23+(x-23)*.4,y,40),1.0,'warn',8)]+rohr((17.6,y,12),(28.4,y,12),.6,'warn',6)+rohr((19,y,26),(27,y,26),.6,'warn',6)
    for x in(20.4,25.6): S+=fach((x,-56,39),(x,4,39),4.6,14,.5,'gold',1.6)
    S+=quader(19,27,-32,-24,44,48,'hell')+V4((27.05,-31,45),(27.05,-25,45),(27.05,-25,47.4),(27.05,-31,47.4),st='fenster',aus=(1,0,0),n=3)+quader(18.6,27.4,-2,3,34,39,'hell')+V4((18.6,-2.1,35),(27.4,-2.1,35),(27.4,-2.1,38),(18.6,-2.1,38),st='fenster',aus=(0,-1,0),n=4)+turmnr((23,3.1,36.6),(0,1,0),(0,0,1),2.6,'100')
    for v in(1,-1): S+=rohr((23+v*2.4,-28,44),(23+v*2.4,-28,33),.14,'schwarz',4,enden=False)
    S+=quader(19.4,26.6,-29,-27,32,33.4,'warn')+quader(17,29,-31,-25,29.6,31.4,'stahl')+[t for x in(18.5,27.5) for t in rohr((x,-28,32),(x,-28,31),.4,'dunkel',6)]
    # Rollgang mit gluehenden Brammen, Coils, Blechstapel
    S+=quader(-9,48,14,24,.4,2.2,'graugruen')+[t for x in np.arange(-7,48,2.6) for t in rohr((x,14.4,2.6),(x,23.6,2.6),.8,'stahl',8)]
    for x in(-4,14,33): S+=quader(x,x+12,15.6,22.4,3.4,5.0,'leuchte',farbe=(255,128,40)); L.append((x+6,19,5.3,11,(255,110,30)))
    for x,y in((6,34),(15,34),(24,34),(33,34),(10.5,34),(19.5,34),(28.5,34)): z=4.4 if x in(6,15,24,33) else 11.4; S+=[dreh((x,y-4,z),(0,1,0),[(0,1.7),(.01,4.2),(8,4.2),(8.01,1.7)],'stahl',18,niet=0),dreh((x,y-4.0,z),(0,1,0),[(0,1.72),(8,1.72)],'dunkel',14,ref='innen')]
    for i in range(3): S+=quader(6+14*i,18+14*i,46,56,.4,3+1.6*i,'stahl')
    # Drehkran hinten rechts
    S+=[t for v in(1,-1) for t in fach((46+v*0,42,.4),(46,42.01,.4),1,1)][:0]+quader(43,51,40,48,.4,3,'beton')+saeule(47,44,3,[(0,2),(34,1.5)],'warn',8)[:0]
    for q in((-2,-2),(2,-2),(2,2),(-2,2)): S+=rohr((47+q[0],44+q[1],3),(47+q[0]*.7,44+q[1]*.7,44),.4,'gold',5)
    for i in range(8): z=3+5.1*i; f=1-.3*i/8; S+=rohr((47-2*f,44-2*f,z),(47+2*f,44-2*f,z+5),.2,'gold',4)+rohr((47+2*f,44-2*f,z),(47+2*f,44+2*f,z+5),.2,'gold',4)+rohr((47+2*f,44+2*f,z),(47-2*f,44+2*f,z+5),.2,'gold',4)+rohr((47-2*f,44+2*f,z),(47-2*f,44-2*f,z+5),.2,'gold',4)
    S+=quader(44.4,49.6,41.4,46.6,44,48,'hell')+fach((47,46,47),(12,36,49),2.6,12,.34,'gold',1.8)+fach((47,44,47),(56,47,47),2.4,3,.34,'gold',1.8)+quader(52.6,56.6,44,49,42.6,47,'beton')+rohr((47,44,48),(47,44,56),.4,'gold',4)+rohr((47,44,56),(24,39.4,50.6),.14,'schwarz',4)+rohr((47,44,56),(55,46.6,49),.14,'schwarz',4)+rohr((18,37.7,48),(18,37.7,20),.14,'schwarz',4)+rohr((18,37.7,20),(18,37.7,18.6),.5,'rot',6)
    S+=pagode(50,8,10,12,12,5)+quader(45.4,54.6,3.4,12.6,.4,10,'putzc')+V4((54.7,4.6,4),(54.7,11.4,4),(54.7,11.4,8),(54.7,4.6,8),st='fenster',aus=(1,0,0),n=3)+fahne(54,-55,.4,24,8,5)+fahne(54,57,.4,24,8,5)+lampe(L,50,-54,14)+lampe(L,40,28,12)+lampe(L,4,8,12); L+=[(2,-26,.8,18,(255,170,80)),(36,-26,.8,18,(255,200,130))]; return S,L,K,(-26,-22)
def werk_I():
    L=[]; K={}; S=grundplatte(-57,57,-58,58)+fahrbahn(-20,57,-17,17); zg=dict(farbe=(150,72,50))
    # Hofmauer mit Ziegelkappe
    def mauer(a,b,h=8):
        a,b=c(a,float),c(b,float); x0,x1=sorted((a[0],b[0])); y0,y1=sorted((a[1],b[1])); return quader(x0-.9,x1+.9,y0-.9,y1+.9,.3,h,'backstein',**zg)+(prisma([(x0-1.9,h),(x1+1.9,h),((x0+x1)/2,h+2.0)],y0-1,y1+1,'dachziegel') if x1-x0<y1-y0 else wende(prisma([(-1.9,h),(1.9,h),(0,h+2.0)],-(x1-x0)/2-1,(x1-x0)/2+1,'dachziegel'),(0,0,0),90))
    def mauer_x(x0,x1,y,h=8):
        T=wende(prisma([(-1.9,h),(1.9,h),(0,h+2.0)],-(x1-x0)/2-1,(x1-x0)/2+1,'dachziegel'),(0,0,0),90)
        for s in T: s.P=s.P+c(((x0+x1)/2,y,0))
        return quader(x0,x1,y-.9,y+.9,.3,h,'backstein',**zg)+T
    S+=mauer_x(-54,54,55)+mauer_x(-54,54,-55)+mauer((-54,-55),(-54,55))+mauer((54,20),(54,55))+mauer((54,-55),(54,-20))
    # Ehrentor (Paifang)
    for y in(-19.5,19.5,-28,28): h=27 if abs(y)<20 else 19; S+=rohr((54,y,.3),(54,y,h),1.3,'lack',12)+quader(51.6,56.4,y-2.2,y+2.2,.3,3.2,'beton')
    S+=quader(53,55,-21,21,25,29,'lack')+losung((55.1,0,27),(1,0,0),(0,0,1),26,3.6,'werk')+losung((52.9,0,27),(-1,0,0),(0,0,1),26,3.6,'sieg')+pagode(54,0,30,9,46,5.4)
    for v in(1,-1): S+=quader(53.2,54.8,v*20,v*28.6,17.4,20,'lack')+pagode(54,v*24.4,20.6,8,13,4)+laterne(56.4,v*24,14.6,1.5)+[scheibe((55.4,v*17.4,27),(1,0,0),1.7,'sternrot',16)]
    # Montagehalle: Tor zum Hof, doppeltes Dach
    S+=halle(-50,-16,-36,36,21,'backstein',(-17.5,17.5),19.6,fens=5,**zg)+pagode(-33,0,21.6,44,84,8)
    S+=quader(-43,-23,-20,20,27,34,'holzrot')+[t for v in(1,-1) for t in V4((-41,v*20.1,29),(-25,v*20.1,29),(-25,v*20.1,33),(-41,v*20.1,33),st='fenster',aus=(0,v,0),n=6)]+V4((-22.9,-18,29),(-22.9,18,29),(-22.9,18,33),(-22.9,-18,33),st='fenster',aus=(1,0,0),n=12)+pagode(-33,0,34,30,52,10)+losung((-14.9,-26.6,12),(1,0,0),(0,0,1),13,4,'guete')+losung((-14.9,26.6,12),(1,0,0),(0,0,1),13,4,'sicher')
    for v in(1,-1):
        S+=V4((-15.0+.1-.0,v*19,2),(-14.9,v*34,2),(-14.9,v*34,8),(-14.9,v*19,8),st='team',aus=(1,0,0))+tm(-48,-18,v*36.15,2,8,v)
        for y in(18.6,): S+=laterne(-13.6,v*19.4,16,1.4)
        # Volks-Hochofen: Kegel aus Backstein mit Feuerloch
        x,y=6,v*38; S+=saeule(x,y,.3,[(0,10),(6,9.4),(20,6.2),(30,4.4),(31,5.2),(33,5.2),(33,3.4)],'backstein',20,**zg)+[scheibe((x,y,32.6),(0,0,1),3.6,'leuchte',14,farbe=(255,120,36))]+[t for z,r in((5,9.9),(14,8.2),(23,6.2)) for t in saeule(x,y,z,[(0,r-.4),(.02,r+.25),(.9,r+.2),(.92,r-.5)],'stahl',20)]
        S+=quader(x+7,x+11,y-3.4,y+3.4,.3,6.6,'backstein',**zg)+V4((x+11.1,y-2,.8),(x+11.1,y+2,.8),(x+11.1,y+1.6,5),(x+11.1,y-1.6,5),st='leuchte',aus=(1,0,0),farbe=(255,140,46))+V4((x+11,y-1,.6),(x+22,y-1,.6),(x+22,y+1,.6),(x+11,y+1,.6),st='leuchte',aus=(0,0,1),farbe=(255,120,34)); L+=[(x+15,y,1,12,(255,120,40))]; K[f'STEAM0{1 if v>0 else 2}']=('CHASSIS',(x,y,34))
        # Holzgeruest am Ofen mit Rampe
        for a in(-9,9): S+=rohr((x-11,y+a,.3),(x-11,y+a*.8,27),.6,'holzrot',5)+rohr((x+1,y+a,.3),(x+1,y+a*.8,27),.6,'holzrot',5)
        S+=quader(x-12,x+2,y-8,y-5.6,26,26.8,'holzrot')+quader(x-12,x+2,y+5.6,y+8,26,26.8,'holzrot')+quader(x-12.4,x-9.6,y-8,y+8,26,26.8,'holzrot')
        S+=[t for i in range(3) for t in quader(28+7*i,33+7*i,v*42,v*52,.3,3.4,'munition')]+saecke_([(28,v*30),(48,v*30)],.35,2.4,1.8)
    # Holzderrick mit Panzerturm am Haken
    S+=rohr((26,20.5,.3),(24,20.5,46),1.0,'holzrot',8)+rohr((26,20.5,5),(2,6,38),.7,'holzrot',8)+[t for p in((40,34),(40,8+13),(14,34)) for t in rohr((24,20.5,45),(*p,.4),.14,'schwarz',4,enden=False)]+rohr((24,20.5,45),(2,6,38),.16,'schwarz',4,enden=False)+rohr((2,6,38),(2,6,29),.14,'schwarz',4,enden=False)+haube((2,6,25.4),4.4,4.0,3.0,'sand',.7,16)+rohr((5,6,26.6),(15,6,26.6),.45,'graugruen',8)
    S+=fahne(-50,-50,.3,30,9,6)+fahne(50,49,.3,24,8,5)+fahne(50,-49,.3,24,8,5)+quader(20,40,-30,-20,.3,1,'holzrot')[:0]+lampe(L,44,-22,11)+lampe(L,44,22,11)+lampe(L,-8,22,11); L+=[(54,0,.8,18,(255,120,70)),(-10,0,.8,18,(255,170,90)),(56,24,1,8,(255,60,40)),(56,-24,1,8,(255,60,40))]; return S,L,K,(0,-28)
def werk_N():
    L=[]; K={}; S=grundplatte(-57,57,-58,58)+fahrbahn(-10,57,-46,-12)
    # Tonnenhalle: halbrundes Dach mit blauen Rippen
    x0,x1,m,r=-14,42,-29,22; W=np.linspace(0,math.pi,17); P=lambda x,k=1.,dz=0:[(x,m+r*k*math.cos(q),7+dz+r*.98*k*math.sin(q)) for q in W]
    S+=[Stueck([P(x) for x in np.linspace(x0,x1,8)],'keramik',(14,m,5)),Stueck([P(x,.97) for x in(x0,x1)],'dunkel','innen',dichte=.35)]+[quader(x0,x1,m+v*r-.6,m+v*r+.6,.3,7.2,'beton') for v in(1,-1)][0]+quader(x0,x1,m-r-.6,m-r+.6,.3,7.2,'beton')
    for x in np.linspace(x0,x1,6): S+=[Stueck([P(x-1.0,1.035),P(x+1.0,1.035)],'graugruen',(x,m,5)),Stueck([P(x-.45,1.05),P(x+.45,1.05)],'uran',(x,m,5)),Stueck([P(x+1.0,1.035),P(x+1.0,.98)],'graugruen',('dir',1,0,0)),Stueck([P(x-1.0,1.035),P(x-1.0,.98)],'graugruen',('dir',-1,0,0))]
    # Stirnwand mit Tor, Rueckwand
    def stirn(x,s,tor):
        O=[]
        for a,b in zip(W,W[1:]):
            for u in(0,): 
                p,q=(m+r*math.cos(a),7+r*.98*math.sin(a)),(m+r*math.cos(b),7+r*.98*math.sin(b)); zu=21.5 if tor and max(abs(p[0]-m),abs(q[0]-m))<17.6 else 7.2
                if p[1]>zu or q[1]>zu: O+=V4((x,p[0],min(zu,p[1])),(x,q[0],min(zu,q[1])),(x,q[0],q[1]),(x,p[0],p[1]),st='keramik',aus=(s,0,0))
        return O
    S+=stirn(x1,1,True)+stirn(x0,-1,False)+quader(x0,x0+.6,m-r,m+r,.3,7.2,'beton')
    for v in(1,-1): S+=quader(x1-1,x1+.4,m+v*17,m+v*22.4,.3,7.4 if 0 else 15,'beton')+quader(x1-1,x1+1.2,m+v*16.6-.8,m+v*16.6+.8,.3,21.5,'warn')+V4((x1+.5,m+v*18,2),(x1+.5,m+v*22,2),(x1+.5,m+v*22,13),(x1+.5,m+v*18,13),st='team',aus=(1,0,0))+tm(x0+2,x1-2,m+v*(r+.75),2,6.6,v)
    S+=quader(x1-1,x1+1.2,m-17,m+17,21,22.4,'graugruen')+losung((x1+1.3,m,24.2),(1,0,0),(0,0,1),17,2.8,'sicher')[:0]+losung((x1+.3,m,24.0),(1,0,0),(0,0,1),16,2.8,'sicher')+warnzeichen((x1+.3,m-11.4,23.6),(1,0,0),1.5)[:0]+bayi((x1+.3,m,26.9),(1,0,0),(0,0,1),2.6)
    # Reaktorkuppel
    x,y=-30,28; S+=saeule(x,y,.3,[(0,23),(3,23),(3.01,20.4),(20,20.4)],'keramik',32)+haube((x,y,20.3),20.4,20.4,20,'keramik',1,32)+saeule(x,y,18,[(0,20.4),(.02,21.6),(2.4,21.6),(2.42,20.4)],'graugruen',32)+saeule(x,y,6,[(0,20.4),(.02,20.9),(1.6,20.9),(1.62,20.4)],'warnring',32,m=60)
    for i in range(10): q=2*math.pi*i/10; S+=[Stueck([[(x+20.7*math.cos(e)*math.cos(q+d),y+20.7*math.cos(e)*math.sin(q+d),20.3+20.3*math.sin(e)) for d in(-.03,.03)] for e in np.radians(np.linspace(6,76,7))],'uran',('dir',math.cos(q),math.sin(q),.8))]+rohr((x+21*math.cos(q),y+21*math.sin(q),.3),(x+21*math.cos(q),y+21*math.sin(q),18),.7,'graugruen',6)
    S+=warnzeichen((x+20.75,y,13),(1,0,0),3.6)+saeule(x,y,39.6,[(0,3),(1.6,3),(2.4,1),(3,.05)],'graugruen',14)+antenne(x,y,42,12)
    # Kuehlturm
    x,y=-37,-32; S+=saeule(x,y,.3,[(3,17),(14,14.2),(28,11.9),(40,11.0),(50,11.2),(58,12.2)],'keramik',32)+saeule(x,y,.3,[(40,10.2),(58,11.7)],'dunkel',32,ref='innen')+[scheibe((x,y,42),(0,0,1),10.6,'keramik',24)]+saeule(x,y,.3,[(58,11.6),(58.02,12.5),(59.4,12.6),(59.42,11.6)],'rot',32)+saeule(x,y,.3,[(48,11.1),(48.02,11.5),(50.4,11.6),(50.42,11.1)],'rot',32)+warnzeichen((x+12.5,y,26),(1,0,.17),4.4)
    for i in range(20): q=2*math.pi*i/20; S+=rohr((x+18*math.cos(q),y+18*math.sin(q),.3),(x+17*math.cos(q+.1),y+17*math.sin(q+.1),3.6),.5,'beton',5)
    K['STEAM01']=('CHASSIS',(x,y,58)); K['STEAM02']=('CHASSIS',(-30,28,43))
    # Abklingbecken mit Kran, Uranbehaelter, Rohre
    S+=[viereck((8,14,3.0),(40,14,3.0),(40,38,3.0),(8,38,3.0),'uran',(0,0,1),glatt=False)]+quader(6,42,12,14,.3,4.4,'beton')+quader(6,42,38,40,.3,4.4,'beton')+quader(6,8,14,38,.3,4.4,'beton')+quader(40,42,14,38,.3,4.4,'beton')+quader(6,42,11.8,12,2.4,3.8,'warn')+quader(42,42.2,12,40,2.4,3.8,'warn'); L+=[(24,26,4.6,22,(60,150,255)),(24,20,4.7,12,(80,170,255))]
    for xx in(14,20,26,32):
        for yy in(20,26,32): S+=saeule(xx,yy,2.4,[(0,1.5),(1.6,1.5),(1.6,.1)],'stahl',10)
    for yy in(13,39): S+=rohr((20,yy,4.4),(20,yy,20),.8,'warn',6)+rohr((28,yy,4.4),(28,yy,20),.8,'warn',6)+rohr((20,yy,20),(28,yy,20),.8,'warn',6)
    S+=fach((24,11,19),(24,41,19),3,9,.4,'gold',3)+quader(21.6,26.4,22,27,22,25,'hell')+rohr((24,24.5,19),(24,24.5,10),.16,'schwarz',4)+leucht((24,24.5,4.6),5.4,1.5)
    for i in range(4): S+=leucht((14+7*i,49,.4),9,2.6)
    S+=bogenrohr([(-10,30,8),(-2,30,8),(2,28,8),(6.4,28,3.6)],1.5,'stahl')+bogenrohr([(-12,16,12),(-6,8,12),(-6,-4,12),(-6,-8,12)],1.7,'stahl')+bogenrohr([(-37,-14,6),(-37,-2,6),(-34,6,6)],2.0,'stahl')
    # Leitwarte mit geschweiftem Dach
    S+=quader(44,55,-2,9,.3,14,'hell')+[V4((55.1,-1,z),(55.1,8,z),(55.1,8,z+3),(55.1,-1,z+3),st='fenster',aus=(1,0,0),n=4)[0] for z in(3,8.6)]+pagode(49.5,3.5,14,15,15,5.4)+fahne(54,-54,.3,24,8,5)+fahne(54,54,.3,24,8,5)+lampe(L,52,-8,12,1,(190,225,255))+lampe(L,52,-50,12,1,(190,225,255))+lampe(L,48,44,12,1,(190,225,255)); L+=[(48,-29,.8,19,(190,220,255)),(-8,28,.8,12,(80,170,255))]; return S,L,K,(-29,10)
WERK=dict(C=werk_C,P=werk_P,I=werk_I,N=werk_N); LICHT=('fenster','nachtlicht','leuchte','uran')
#  Werkslack statt Tarnung
def werkstatt(fa): return stil_.fassung(fa)
def werk(fa):
    S,L,K,aus=WERK[fa](); return S,L,{'CHASSIS':(None,(0,0,0)),**K},aus
def fertig_werk(fa,G=2048,schaden=0,schnee=0):
    with werkstatt(fa):
        alt=form.SCHNEE; form.SCHNEE=float(schnee)
        try:
            S,L,K,aus=werk(fa); a=[s for s in S if s.stil!='team']; te=[s for s in S if s.stil=='team']; A_,D=atlas(a,G,sum(map(ord,fa))+77,schaden,2 if G<2048 else 3); B=atlas(te,G//8,5,schaden)[0]
        finally: form.SCHNEE=alt
    return a,te,A_,B,K,L,aus,D
