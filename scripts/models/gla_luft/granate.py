from form import *
def bau():
    """Granate aus einem Rohrstueck, faellt vom Quadrokopter"""
    S=[dreh((-1.3,0,0),(1,0,0),[(0,.12),(.35,.3),(.9,.5),(1.7,.46),(2.5,.05)],'sprengkopf',9)]
    for w_ in(0,90,180,270):
        c,s=math.cos(math.radians(w_)),math.sin(math.radians(w_))
        for q in(1,-1): S.append(viereck((-.6,.2*c,.2*s),(-1.6,.2*c,.2*s),(-1.6,.6*c,.6*s),(-1.1,.6*c,.6*s),'stahl',(0,-s*q,c*q)))
    S+=kiste((.2,0,.44),(.4,.3,.12),'team')
    return S,dict()
