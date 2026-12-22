from form import *
from bomber import propeller
def bau(art='grund'):
    """Quadrokopter aus Rohren und Mopedteilen; darunter je nach Fraktion Panzerfaust, Giftduese, Spaehkamera oder Granaten"""
    Z=2.5; S=[]; st=lambda a,b,r=.12,q='stahl':rohr(a,b,r,q,6,enden=False); K={}
    S.append(rumpf([(3.0,Z,.35,.25,.25,2.4),(2.6,Z,.95,.5,.5,2.8),(0,Z,1.25,.65,.55,3),(-2.4,Z,1.0,.55,.5,2.8),(-2.9,Z,.4,.3,.3,2.4)],'sand',14,platten=2,flicken=.15)); S.append(scheibe((3.0,0,Z),(1,0,0),.3,'glas',10,rahmen=(),loecher=0))
    S+=kiste((-.4,0,Z+.85),(2.4,1.5,.6),'motor'); S+=kiste((1.4,.1,Z+.75),(.9,1.0,.4),'oliv',platten=1.6); S+=rohr((-1.7,.5,Z+.9),(-2.3,.7,Z+2.9),.045,'lauf',4)
    for i,(x,y) in enumerate(((3.6,3.6),(3.6,-3.6),(-3.6,3.6),(-3.6,-3.6)),3):
        k=f'ROTOR0{i}'; o=np.array((x,y,Z+.35)); S+=st((x*.2,y*.25,Z+.1),o,.2,'lauf'); S+=st((x*.25,y*.05,Z-.2),o-(0,0,.1),.08); S+=rohr(o-(0,0,.35),o+(0,0,.55),.42,'motor',9)
        S.append(dreh(o+(0,0,.55),(0,0,1),[(0,.3),(.25,.2),(.35,.03)],'stahl',7,knochen=k)); S+=propeller(o+(0,0,.7),2.5,2,k,(0,0,1),.3); K[k]=tuple(o+(0,0,.55))
        for v in(1,-1): S+=fluegel(x-.0+.85,1.7,x+.85,1.7,Z+.15,Z+.6,hoch(y+v*.0+(.46 if y>0 else -.46)),'team',.12,.12,ns=1,kappe='team') if (v>0) else []
    for v in(1,-1): S+=st((2.2,v*1.7,.15),(-2.2,v*1.7,.15),.11)+st((1.3,v*.8,Z-.4),(1.4,v*1.7,.15),.09)+st((-1.3,v*.8,Z-.4),(-1.4,v*1.7,.15),.09)
    if art=='grund':        # Panzerfaust mit Ersatzgeschoss
        S+=rohr((-3.4,0,Z-1.0),(2.6,0,Z-1.0),.3,'lauf',9); S.append(dreh((2.5,0,Z-1.0),(1,0,0),[(0,.26),(.4,.62),(1.5,.62),(2.6,.1),(2.8,.02)],'sprengkopf',10)); S.append(dreh((-3.4,0,Z-1.0),(-1,0,0),[(0,.3),(.8,.55)],'dunkel',9)); S+=kiste((-.4,0,Z-1.45),(1.0,.3,.6),'holz' if 0 else 'pfosten')
        S.append(dreh((-1.6,.85,Z-.75),(1,0,0),[(0,.14),(1.6,.14),(1.9,.4),(2.6,.4),(3.3,.03)],'rakete',8))
    if art=='gift':         # Tank mit Schlauch und Duesen
        S.append(dreh((-1.9,0,Z-1.25),(1,0,0),[(0,.25),(.3,.85),(3.4,.85),(3.7,.25)],'gifttank',14)); S+=rohr((1.7,0,Z-1.3),(3.6,0,Z-1.7),.14,'fassgruen',6,zeichen=0); S+=rohr((3.5,-1.5,Z-1.7),(3.5,1.5,Z-1.7),.12,'stahl',6)
        for y in(-1.4,-.5,.5,1.4): S+=rohr((3.5,y,Z-1.7),(3.8,y,Z-2.15),.13,'gift',6)
    if art=='tarn':         # Kamerakugel, Richtantenne, Tarnnetz
        S.append(dreh((1.6,0,Z-1.75),(0,0,1),[(0,.05),(.15,.5),(.6,.75),(1.05,.5),(1.2,.3)],'dunkel',12)); S+=rohr((2.1,0,Z-1.15),(2.5,0,Z-1.2),.34,'glas',10,rahmen=(),loecher=0); S.append(dreh((-1.0,0,Z+1.2),(.5,0,1),[(.0,.1),(.15,.7),(.4,1.15)],'grau',12)); S+=rohr((-1.0,0,Z+1.2),(-.5,0,Z+2.3),.06,'stahl',5)
        G=[[(2.0-a*4.4,b*1.75,Z+1.22-abs(b)*.75-.12*math.sin(a*9+b*5)) for b in np.linspace(-1,1,6)] for a in np.linspace(.12,.98,4)]; S.append(Stueck(G,'tarnnetz',('dir',0,0,1)))
    if art=='bombe':        # Granaten im Rost, eine Sprengladung oben
        for i,x in enumerate((1.7,0,-1.7)):
            for y in(.6,-.6): S.append(dreh((x,y,Z-.5),(0,0,-1),[(0,.12),(.25,.28),(.8,.44),(1.4,.40),(1.85,.05)],'bombe' if i%2 else 'sprengkopf',9))
        S+=kiste((0,0,Z-.6),(5.0,2.1,.18),'warn',dichte=.8); S+=kiste((-.3,0,Z+1.45),(1.9,1.2,.6),'sprengstoff',dreh_=4)
    return S,{**K,'SMOKE01':(-1,0,Z+1),'WEAPONA01':(3.2,0,Z-1.2)}
