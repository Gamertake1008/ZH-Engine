"""Bauteile der BRICS-Flieger: Fluegel, kantige Ruempfe, Schubduesen, Flugzeugfahrwerk, Raketen, Zusatztanks, Rotoren. Ergaenzt fz_kit."""
from fz_waffen import *
def fluegel(P,n,oben='lack',unten='hell',vk='oliv',hk=None,kappe='oliv',team=(),**k):
    """Flaeche aus Schnitten P=[(Vorderkante, Hinterkante, halbe Dicke)...], n = Richtung nach 'oben'. team = [(Abschnitt,u0,u1,v0,v1)] Farbfelder oben auf dem flachen Mittelteil"""
    n=e_(n); R=[]
    for v,h,d in P: v,h=c(v,float),c(h,float); q=lambda t,s:v+(h-v)*t+n*d*s; R.append([v,q(.22,1),q(.68,.85),h,q(.68,-.6),q(.22,-.7)])
    S=ringe(R,oben,None,kappe,{0:vk,2:hk or oben,3:unten if hk is None else hk,4:unten,5:vk},**k)
    for i,u0,u1,v0,v1 in team:
        a,b,d,e=R[i][1],R[i][2],R[i+1][2],R[i+1][1]; f=lambda u,v:(a*(1-u)+b*u)*(1-v)+(e*(1-u)+d*u)*v; m=np.cross(b-a,e-a); S+=teamfeld([f(u0,v0),f(u1,v0),f(u1,v1),f(u0,v1)],tuple(m*np.sign(m@n)),.07)
    return S
def felder(P,n,i,u0,u1,v0,v1,seite=1,**k):
    """Farbfeld auf Abschnitt i einer Flaeche, seite=-1 fuer die Unterseite"""
    n=e_(n); q=lambda j,t:c(P[j][0],float)*(1-t)+c(P[j][1],float)*t+n*P[j][2]*((1-(t-.22)/.46*.15) if seite>0 else -(.7-(t-.22)/.46*.1)); f=lambda u,v:q(i,.22+.46*u)*(1-v)+q(i+1,.22+.46*u)*v
    return teamfeld([f(u0,v0),f(u1,v0),f(u1,v1),f(u0,v1)],tuple(n*seite),.07,**k)
def schnitt(x,b,zb,w_,zm,t,zt): return [(x,-b,zb),(x,b,zb),(x,w_,zm),(x,t,zt),(x,-t,zt),(x,-w_,zm)]
def flaeche(R,b,i): j=(i+1)%len(R[b]); return [R[b][i],R[b][j],R[b+1][j],R[b+1][i]]
def duese(o,r,l=2.4,n=12):
    """Schubduese nach -x: Lamellenkranz, innen dunkel mit Flammhalter"""
    o=c(o,float); a=(-1,0,0); S=[dreh(o,a,[(0,r*1.06),(.18,r*1.10),(l*.42,r*1.04)],'stahl',n,glatt=False),dreh(o,a,[(l*.42,r*1.0),(l*.70,r*.92),(l,r*.74)],'russ',n,glatt=False),dreh(o,a,[(l,r*.74),(l*.98,r*.66),(l*.35,r*.70)],'schwarz',n,ref='innen'),scheibe(o-(l*.4,0,0),a,r*.70,'zahnkranz',n,dichte=.8)]
    for i in range(n): q=2*pi*(i+.5)/n; d=c((0,math.cos(q),math.sin(q))); S+=pfosten(o+d*r*1.07-(l*.40,0,0),o+d*r*.78-(l*.97,0,0),.07,'stahl',4)
    return S
def flugrad(m,r,b,v=1):
    m=c(m,float); return [dreh(m-(0,b/2,0),(0,1,0),[(0,r*.80),(b*.18,r),(b*.82,r),(b,r*.80)],'gummi',14,bild='fr',dichte=.7)]+[scheibe(m+(0,s*b*.5,0),(0,s,0),r*.80,'rolle',14,bild='fs') for s in(1,-1)]+walze(m-(0,b*.62,0),m+(0,b*.62,0),r*.22,'stahl',n=8)
def federbein(a,b,r=.16,schere=True):
    """Bein von a nach b: dickes Rohr oben, blanker Kolben unten, Schere"""
    a,b=c(a,float),c(b,float); m=a+(b-a)*.58; S=pfosten(a,m,r*1.25,'hell',8)+pfosten(a+(b-a)*.5,b,r*.80,'blank',8)
    if schere: q=(m+b)/2+c((.42,0,0)); S+=pfosten(m,q,.06,'stahl',4)+pfosten(q,b,.06,'stahl',4)
    return S
def rakete(o,l,r,kopf='hell',ring='bronze',flossen=1.):
    """Lenkwaffe nach +x, o = Mitte"""
    o=c(o,float); x0=-l/2; S=[dreh(o,(1,0,0),[(x0,r*.8),(x0+.12,r),(l*.30,r)],'hell',8,farbe=(168,164,140)),dreh(o,(1,0,0),[(l*.30,r),(l*.40,r*.86),(l*.47,r*.45),(l*.5,.02)],'oliv',8),scheibe(o+(x0,0,0),(-1,0,0),r*.8,'schwarz',8,bild='schw')]+[dreh(o,(1,0,0),[(l*.24,r*1.05),(l*.29,r*1.05)],ring,8)]
    for i in range(4):
        q=pi/4+i*pi/2; d=c((0,math.cos(q),math.sin(q))); n=c((0,-math.sin(q),math.cos(q)))
        for u,v,h in((x0+.08,x0+.95,r*2.1*flossen),(l*.06,l*.20,r*1.5*flossen)):
            P=[o+d*r*.9+(u,0,0),o+d*r*.9+(v,0,0),o+d*(r+h)+(u+(v-u)*.35,0,0),o+d*(r+h)+(u,0,0)]; S+=[viereck(*P,'stahl',tuple(n*s),bild='flo') for s in(1,-1)]
    return S
def tank(o,l,r,st='lack'):
    o=c(o,float); S=[dreh(o,(1,0,0),[(-l*.5,.03),(-l*.36,r*.55),(-l*.20,r*.95),(l*.18,r),(l*.36,r*.72),(l*.47,r*.25),(l*.5,.02)],st,10,glatt=False,platten=2.5,bolzen=0)]+[dreh(o,(1,0,0),[(x,r*1.03),(x+.10,r*1.03)],'stahl',10) for x in(-l*.14,l*.14)]
    for i in(1,-1,0): d=e_((0,i*.9,-.5 if i else -1)); S+=ringe([[o+c((-l*.46,0,0))+d*r*.25,o+c((-l*.28,0,0))+d*r*.6,o+c((-l*.36,0,0))+d*r*1.7,o+c((-l*.46,0,0))+d*r*1.7],[o+c((-l*.46,.06,0))+d*r*.25,o+c((-l*.28,.06,0))+d*r*.6,o+c((-l*.36,.06,0))+d*r*1.7,o+c((-l*.46,.06,0))+d*r*1.7]],'oliv','oliv','oliv')
    return S
def traeger(x0,x1,y,z0,z1,b=.16): return prisma([(x0+.5,z0),(x1-.7,z0),(x1,z1),(x0,z1)],'xz',y-b,y+b,'lack',.05,platten=0)
def blatt(o,r,q,drall,kn,b=.62,r0=.9,st='dunkelgruen'):
    """ein Rotorblatt von der Nabe o nach aussen im Winkel q; drall = Drehsinn (Vorderkante)"""
    o=c(o,float); d=c((math.cos(q),math.sin(q),0)); t=c((-math.sin(q),math.cos(q),0))*drall; z=c((0,0,1.)); R=[]
    for s,br,h,ho in((r0+1.0,b*.7,.12,.0),(r*.30,b,.12,.05),(r*.88,b,.08,-.12),(r,b*.62,.05,-.26)): m=o+d*s+z*ho; R.append([m+t*br*.62,m+t*br*.15+z*h,m-t*br*.75+z*h*.2,m-t*br*.75-z*h*.2,m+t*br*.15-z*h])
    S=ringe(R[:3],st,st,None,bild='blatt',platten=0)+ringe(R[2:],'bronze',None,'bronze',bild='blsp'); return an(S+pfosten(o+d*.3,o+d*(r0+1.2),.17,'stahl',7),kn)
def scheibennetz(r,innen,z=0.,n=28,o=0.):
    """Rotorscheibe um den Ursprung, von oben und unten sichtbar -> (Punkte, Normalen, UV, Dreiecke)"""
    V=[];U=[];F=[]
    for i in range(n):
        q=2*pi*i/n
        for s in(innen,r): V.append((s*math.cos(q),s*math.sin(q),z)); U.append((.5+.5*s/r*math.cos(q-o),.5-.5*s/r*math.sin(q-o)))
    for i in range(n): a,b=2*i,2*((i+1)%n); F+=[(a,a+1,b+1),(a,b+1,b)]
    return V,[(0.,0.,1.)]*len(V),U,F
def scheibenbild(g=256,n=3,sinn=1):
    """verwischte Blaetter: je Blatt ein auslaufender Schweif, heller Spitzenring; vierter Kanal = Deckung"""
    y,x=(np.mgrid[:g,:g]+.5)/g*2-1; r=np.hypot(x,y); a=np.arctan2(-y,x)*sinn; u=((-a)*n/2/pi)%1; s=np.exp(-u/.30)*auf(u,0,.05); A=(.07+.30*s)*auf(r,.10,.22)*auf(1.-r,.0,.03); I=np.ones((g,g,3))*c((46,50,38.)); ring=np.exp(-((r-.955)/.022)**2); I=misch(I,(196,158,92),ring*.6); A=A*(.96+.04*np.cos(r*45))+ring*.06*auf(1-r,0,.02); return np.clip(np.dstack([I,A*255]),0,255).astype(np.uint8)
def haut(S,abrieb=.16,staub=.45):
    """Flugzeughaut: feine Stoesse und Niete, wenig Abrieb"""
    for s in S:
        s.k={'fein':1,'abrieb':abrieb,'staub':staub,**s.k}
        if s.k.get('bolzen'): s.k.setdefault('saum',.16)
        if 'teilung' in s.k: s.k['teilung']=min(s.k['teilung'],.55)
        elif s.k.get('bolzen'): s.k['teilung']=.55
    return S
def marke(S,m):
    """merkt sich die Baugruppe fuer das Wrack (weg = faellt weg, fluegel = bricht ab)"""
    for s in S: s.k={**s.k,'gruppe':m}
    return S
