from form import *
def bau():
    """Nachtsegler: flacher Nurfluegler mit Tarnnetz, Triebwerk oben versteckt, zwei schwere Raketen dicht am Bauch"""
    Z=3.0; S=[]; A=((-7,0,Z+1),(3,3,2),.6)
    S.append(rumpf([(12.6,Z,.05,.05,.05,1.5),(11.6,Z,.8,.3,.25,1.6),(8,Z+.05,2.2,1.0,.7,1.7),(3,Z+.1,3.1,1.5,.95,1.8),(-3,Z+.1,3.2,1.45,.9,1.8),(-7,Z,2.7,.9,.6,1.7),(-9.4,Z,1.9,.35,.3,1.6)],'sand',20,platten=3.0,flicken=.06,russ=[A]))
    S.append(rumpf([(8.6,Z+.75,.4,.1,.2,2),(7.2,Z+.9,.95,.75,.2,2.2),(5.2,Z+1.2,1.05,.85,.2,2.2),(3.6,Z+1.4,.8,.35,.2,2)],'glas',14,rahmen=(.05,.5,.95),laengs=(.33,.67),loecher=1,dichte=1.2,ref=(6,0,Z)))
    # Lufteinlass und Duese auf dem Ruecken
    S.append(rumpf([(1.8,Z+1.6,1.3,.75,.3,3),(1.0,Z+1.6,1.4,.95,.3,3),(-4.6,Z+1.2,1.3,.9,.3,3),(-7.2,Z+.8,1.1,.55,.3,3)],'graugruen',14,platten=2.2,flicken=.1,russ=[A])); S.append(viereck((1.85,-1.05,Z+1.5),(1.85,1.05,Z+1.5),(1.85,.95,Z+2.2),(1.85,-.95,Z+2.2),'schwarz',(1,0,.1),dichte=.5)); S.append(viereck((-7.25,-.9,Z+.65),(-7.25,.9,Z+.65),(-7.25,.8,Z+1.2),(-7.25,-.8,Z+1.2),'dunkel',(-1,0,0),dichte=.6))
    for v in(1,-1):
        l=(links if v>0 else rechts)(Z,.03)
        S+=fluegel(8.6,16.4,-1.4,6.6,1.4,12.2,l,'sand' if v>0 else 'oliv',.95,.42,ns=5,platten=4.0,flicken=.05,russ=[A]); S+=fluegel(-1.4,6.6,-4.4,4.4,12.2,15.6,l,'team',.42,.3,ns=1,stile=(None,'sand')); S+=fluegel(-4.4,4.4,-7.0,2.2,15.6,18.2,l,'graugruen',.3,.12,ns=1,platten=2.4)
        S+=fluegel(-5.4,3.2,-7.8,1.7,Z+.5,Z+3.0,hoch(v*3.4,v*.0),'oliv',.22,.12,ns=1,platten=2)     # kleine Seitenflossen
        # Tarnnetz ueber der Flaeche, vorn festgebunden
        G=[[(5.6-1.0*b*5-a*4.6,v*(2.6+b*7.6),Z+.95+.03*(2.6+b*7.6)-b*.30+.16*math.sin(a*7+b*9)) for b in np.linspace(0,1,6)] for a in np.linspace(0,1,5)]; S.append(Stueck(G,'tarnnetz',('dir',0,0,1)))
        # schwere Rakete
        S.append(dreh((-3.6,v*2.1,Z-1.35),(1,0,0),[(0,.36),(.2,.56),(6.2,.56),(7.2,.4),(8.0,.03)],'rakete',12)); S.append(scheibe((-3.6,v*2.1,Z-1.35),(-1,0,0),.38,'schwarz',10,dichte=.5)); S+=kiste((.4,v*2.1,Z-.75),(3.0,.24,.5),'dunkel',seiten='xXyY')
        for w_ in(45,135,225,315):
            c,s=math.cos(math.radians(w_)),math.sin(math.radians(w_)); o=np.array((-2.8,v*2.1,Z-1.35)); n=np.array((0,-s,c))
            for q in(1,-1): S.append(viereck(o+(.9,.5*c,.5*s),o+(-.6,.5*c,.5*s),o+(-.6,1.15*c,1.15*s),o+(.1,1.15*c,1.15*s),'oliv',n*q,dichte=.6,flicken=0))
        S+=rohr((-2.6,v*3.6,Z-.4),(-2.6,v*3.8,.55),.13,'stahl',5,enden=False); from bomber import rad; S+=rad((-2.6,v*3.95,.55),.55,.35)
    S+=rohr((7.4,0,Z-.5),(7.6,0,.5),.11,'stahl',5,enden=False); S+=rad((7.6,0,.5),.5,.32)
    return S,dict(ENGINE01=(-7.2,0,Z+.9),SMOKE01=(-5,0,Z+2),SMOKE02=(0,2,Z+1.2),WINGTIP01=(-6,18.2,Z+.5),WINGTIP02=(-6,-18.2,Z+.5),WEAPONA01=(4,2.1,Z-1.35),WEAPONA02=(4,-2.1,Z-1.35))
