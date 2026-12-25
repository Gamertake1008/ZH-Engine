"""Bauteile der BRICS-Kampffahrzeuge: Rohre, MG, Reaktivkacheln, Drehkranz, Optiken, Gepaeck, Gitterpanzer. Ergaenzt fz_kit."""
from fz_kit import *
def rohr(o,P,st='oliv',n=10,**k):
    """Waffenrohr nach +x ab o, P=[(Weg,Halbmesser)...]; Muendung dunkel"""
    o=c(o,float); l,r=P[-1]; return [dreh(o,(1,0,0),P,st,n,**k),scheibe(o+(l,0,0),(1,0,0),r,'stahl',n,bild='mue',**k),scheibe(o+(l+.02,0,0),(1,0,0),r*.62,'schwarz',n,bild='mus',**k)]
def ring_(o,x0,x1,r,st='stahl',n=10,**k): o=c(o,float); return walze(o+(x0,0,0),o+(x1,0,0),r,st,n=n,**k)
def mg(l=4.2,kasten=1,**k):
    """schweres MG nach +x, Achse z=0, Zapfen im Ursprung: Gehaeuse, gelochter Mantel, Rohr, Feuerdaempfer, Gurtkasten (kasten=Seite), Griffe"""
    S=block(-1.5,.75,-.26,.26,-.28,.30,'stahl',.05,unten='stahl',**k)+quader(-1.2,.2,-.18,.18,.30,.40,'dunkel',**k)+pfosten((.75,0,0),(.75+l*.36,0,0),.21,'gitter',8,**k)+pfosten((.75,0,0),(l-.35,0,0),.12,'stahl',8,**k)+rohr((l-.38,0,0),[(0,.12),(.08,.20),(.38,.17)],'stahl',8,**k)
    if kasten: S+=block(-.75,.35,kasten*.30,kasten*1.05,-.65,.28,'oliv',.06,unten='oliv',**k)+leitung([(-.2,kasten*.62,.26),(-.2,kasten*.48,.42),(-.2,kasten*.2,.38)],.13,'bronze',4,**k)
    return S+leitung([(-1.5,-.24,-.05),(-1.95,-.24,-.05),(-1.95,.24,-.05),(-1.5,.24,-.05)],.07,'schwarz',4,**k)
def kachel(Q,m,n,u0=.02,u1=.98,v0=.03,v1=.97,h=.34,st='lack',luecke=.10,ohne=(),**k):
    """Reaktivpanzerung: m x n Kaesten auf der Flaeche Q (Ecken wie bei tafel), Schraube in jeder Mitte"""
    Q=c(Q,float); b=np.linalg.norm(Q[1]-Q[0]); l=np.linalg.norm(Q[3]-Q[0]); S=[]; du,dv=(u1-u0)/m,(v1-v0)/n; g,e=luecke/b/2,luecke/l/2; no=np.cross(Q[1]-Q[0],Q[3]-Q[0]); no/=np.linalg.norm(no)
    for i in range(m):
        for j in range(n):
            if (i,j) in ohne: continue
            a,z,p,q=u0+i*du+g,u0+(i+1)*du-g,v0+j*dv+e,v0+(j+1)*dv-e; R=lambda d,t:[punkt(Q,a+d/b,p+d/l,t),punkt(Q,z-d/b,p+d/l,t),punkt(Q,z-d/b,q-d/l,t),punkt(Q,a+d/b,q-d/l,t)]
            S+=ringe([R(0,-.02),R(0,h-.09),R(.09,h)],st,None,st,kanten=(1,),platten=0,bolzen=1,teilung=9,saum=.24,**k)+schraube(punkt(Q,(a+z)/2,(p+q)/2,h-.02),no,.13,.09,'blank',**k)
    return S
def wabe(Q,r,u,v,h=.32,st='lack',**k):
    """sechseckige Reaktivkachel auf der Flaeche Q bei u,v (Einheiten ab Mitte: quer, hoch)"""
    Q=c(Q,float); m=Q.mean(0); a=e_(Q[1]-Q[0]); n=e_(np.cross(Q[1]-Q[0],Q[3]-Q[0])); b=np.cross(n,a); p=m+a*u+b*v; R=lambda q,t:[p+n*t+(a*math.cos(w_)+b*math.sin(w_))*q for w_ in np.radians(30+60*np.arange(6))]
    return ringe([R(r,-.02),R(r,h-.10),R(r-.10,h)],st,None,st,kanten=(1,),platten=0,**k)+schraube(p+n*(h-.02),n,.14,.09,'blank',**k)
def drehkranz(x,y,z,r,h=.4,n=20):
    S=walze((x,y,z),(x,y,z+h),r,'stahl',n=n); 
    for i in range(n//2): q=i*4*pi/n; S+=schraube((x+(r-.22)*math.cos(q),y+(r-.22)*math.sin(q),z+h),(0,0,1),.12,.08)
    return S
def optik(b=1.3,h=1.3,l=1.5,**k):
    """Zielgeraet nach +x auf z=0: gepanzerter Kasten, Blendschirm, zwei Glaeser"""
    S=prisma([(-l*.5,0),(l*.5,0),(l*.5,h*.86),(l*.34,h),(-l*.5,h*.9)],'xz',-b/2,b/2,'lack',.07,unten='lack',platten=0,**k)
    Q=[(l*.5,-b/2,0),(l*.5,b/2,0),(l*.5,b/2,h*.86),(l*.5,-b/2,h*.86)]; return S+tafel(Q,.08,.56,.18,.88,'oliv',.12,.10,'glas',rand=.12,**k)+tafel(Q,.62,.92,.18,.88,'oliv',.10,.10,'linse',rand=.10,**k)
def rolle_(o,l,r=.55,st='plane',**k):
    """gerollte Plane quer (y) mit zwei Gurten"""
    o=c(o,float); S=walze(o-(0,l/2,0),o+(0,l/2,0),r,st,n=9,saum=0,**k)
    for t in(-l*.28,l*.28): S+=[dreh(o+(0,t-.09,0),(0,1,0),[(0,r*1.04),(.18,r*1.04)],'gummi',9,**k)]
    return S
def rucksack(st=(112,108,78),**k):
    """Rucksack auf z=0, Rueckseite -y, mit Schlafrolle"""
    return ringe([[(-.62,-.30,0),(.62,-.30,0),(.62,.38,0),(-.62,.38,0)],[(-.68,-.34,.7),(.68,-.34,.7),(.68,.52,.7),(-.68,.52,.7)],[(-.50,-.28,1.5),(.50,-.28,1.5),(.50,.20,1.5),(-.50,.20,1.5)]],'plane','plane','plane',farbe=st,saum=0,bild='ruck',**k)+quader(-.42,.42,.42,.70,.15,.72,'plane',farbe=tuple(q*.86 for q in st),saum=0,bild='rt',**k)+walze((-.78,0,1.66),(.78,0,1.66),.24,'plane',n=7,farbe=(96,84,62),saum=0,**k)
def kaefig(P,z0,z1,n=5,r=.07,abst=0.,aus=None,**k):
    """Gitterpanzer entlang der Punkte P (x,y): waagrechte Staebe, senkrechte Halter; abst nach innen zum Rumpf an jedem Punkt (aus = Richtung)"""
    S=[]
    for i in range(n): z=z0+(z1-z0)*i/(n-1); S+=leitung([(*p,z) for p in P],r,'stahl',4,**k)
    for p in P: S+=pfosten((*p,z0-.1),(*p,z1+.1),r*1.5,'oliv',5,**k)
    if abst:
        for p in P:
            for z in(z0+.3,z1-.3): S+=pfosten((*p,z),(p[0]+aus[0]*abst,p[1]+aus[1]*abst,z),r*1.2,'stahl',4,**k)
    return S
def korb(x0,x1,y0,y1,z0,z1,r=.08,offen=None,**k):
    """Staukorb aus Rundstahl mit Gitterboden"""
    E=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; S=quader(x0,x1,y0,y1,z0,z0+.10,'gitter',**k)
    for z in(z0+.05,(z0+z1)/2,z1): S+=[t for i in range(4) if i!=offen for t in pfosten((*E[i],z),(*E[(i+1)%4],z),r,'stahl',5,**k)]
    for i in range(4):
        a,b=c(E[i],float),c(E[(i+1)%4],float); m=max(1,round(np.linalg.norm(b-a)/1.6))
        if i!=offen: S+=[t for j in range(m) for t in pfosten((*(a+(b-a)*j/m),z0),(*(a+(b-a)*j/m),z1),r,'stahl',5,**k)]
    return S
def schuerze(x0,x1,y,z0,z1,v,f=.6,st='lack',team=False,t=.28,lose=False,**k):
    """eine Kettenschuerze aussen bei y (Seite v), Halter oben; team = Spielerfarbe darauf"""
    P=[(x0,z1),(x0,z0+f),(x0+f,z0),(x1-f,z0),(x1,z0+f),(x1,z1)]; S=prisma(P,'xz',v*y,v*(y+t),st,.07,bolzen=1,platten=0,teilung=1.7,**k); S=zier(S) if lose else S
    if team: S+=teamfeld([(x0+.6,v*(y+t),z1-.45),(x0+.6,v*(y+t),z0+f+.25),(x0+f+.35,v*(y+t),z0+.5),(x1-f-.35,v*(y+t),z0+.5),(x1-.6,v*(y+t),z0+f+.25),(x1-.6,v*(y+t),z1-.45)],(0,v,0),.04)
    for q in(x0+.8,x1-.8): S+=block(q-.2,q+.2,v*(y-.25),v*(y+t+.1),z1-.2,z1+.18,'stahl',.05)
    return S
def rueckleuchte(x,y,z,s=-1): return block(x,x+s*.28,y-.55,y+.55,z-.38,z+.38,'stahl',.05,unten='stahl')+[viereck((x+s*.30,y-.45,z-.28),(x+s*.30,y+.08,z-.28),(x+s*.30,y+.08,z+.28),(x+s*.30,y-.45,z+.28),'rotlicht',(s,0,0)),viereck((x+s*.30,y+.14,z-.28),(x+s*.30,y+.45,z-.28),(x+s*.30,y+.45,z+.28),(x+s*.30,y+.14,z+.28),'orange',(s,0,0))]
def oesen(L,z): return [t for x,y in L for t in leitung([(x-.32,y,z-.05),(x-.28,y,z+.38),(x+.28,y,z+.38),(x+.32,y,z-.05)],.09,'blank',5)]
def grill(x0,x1,y0,y1,z,h=.3,teil=.5,f=.35): return ringe([[(p,q,t) for p,q in eckig(x0,x1,y0,y1,f)] for t in(z-.05,z+h)],'oliv',None,'lamellen',teil=teil)
