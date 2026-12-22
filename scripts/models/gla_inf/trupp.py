"""Die Figuren: Name -> (Skelett, Animationen zum Zeigen, Bauplan)"""
from figur import *
def F_(skl,waffe_=None,breit=1.0,**k): f=Figur(skl,waffe_,breit); f.k=k; return f
UIR,UIH,UIT,AIH,AIP,UIM,TRS='UIRGRD_SKL','UIHERO_SKL','UITUNF_SKL','AIHERO_SKL','AIPFDR_SKL','UIMOB02_SKL','UITRST_SKL'
POSE={UIR:('UIRGRD_ATA',3),UIH:('UIHERO_ATA',8),UIT:('UITUNF_STA',0),AIH:('AIHERO_ATA',5),AIP:('AIPFDR_ATB',8),UIM:('UIMOB02_ATCB_BF',40),TRS:('UITRST_RNA',8)}
def mg():
    f=F_(UIR,breit=1.10); f.rumpf('sand','oliv').beine('oliv','leder',knie='leder').arme('sand',unter='haut',hand='haut'); f.kopf('kufiyamaske'); f.weste('leder',.8,3.0); f.schaerpe('patronen').schaerpe('patronen',False).hueft('erde').binde('L').rucksack('oliv',(.9,1.8,2.0)); f.waffe(waffe('mg')); return f
def moerser():
    f=F_(UIT,breit=1.05); f.rumpf('khaki','erde').beine('erde','leder').arme('khaki',hand='haut'); f.kopf('turban',bart=True); f.weste('tarnsand',.6,3.4); f.taschen('leder').binde('R').binde('L'); f.rucksack('erde',(1.0,1.9,2.2))
    for y in(-.6,0,.6): f.dazu([dreh((f.o['BRUST'][0]-2.55,y,f.o['BECKEN'][2]+1.5),(0,0,1),[(0,.12),(.3,.14),(.5,.27),(1.6,.27),(2.1,.04)],'oliv',8)],'BRUST')
    f.waffe(schieb(waffe('moerser'),3.0,-.35)); return f
def loewe():
    f=F_(AIH,breit=1.18); f.rumpf('weiss','oliv').beine('tarnsand','leder',knie='metall').arme('weiss',unter='haut',hand='haut',schulter='leder'); f.kopf('barett',bart=True); f.k['sonnenbrille']=0; f.weste('leder',.5,3.6); f.schaerpe('patronen').schaerpe('patronen',False).hueft('leder').rock('team',2.4,1.0); f.binde('L')
    f.dazu(rohr((f.o['BRUST'][0]-1.7,-1.6,f.o['BECKEN'][2]-.6),(f.o['BRUST'][0]-1.7,1.2,f.o['LARM'][2]+2.2),.36,'oliv',10),'BRUST'); f.dazu([dreh(c((f.o['BRUST'][0]-1.7,1.2,f.o['LARM'][2]+2.2)),(0,2.8,6.6),[(0,.2),(.5,.62),(1.2,.60),(2.2,.05)],'sprengkopf',10)],'BRUST'); f.waffe(waffe('schwermg')); return f
def sprueher():
    f=F_(UIR,breit=1.12); f.rumpf('giftanzug','giftanzug').beine('giftanzug','gummi',schaft=3.0).arme('giftanzug',hand='gummi'); f.kopf('gasmaske',tuch='giftanzug'); f.weste('gummi',.9,2.6,glanz=1).binde('L').binde('R').tanks('tank').schaerpe('team',breite=.6); f.waffe(waffe('nebel')); return f
def giftwerfer():
    f=F_(UIM,breit=1.08); f.rumpf('tarngift','giftdunkel').beine('giftdunkel','gummi',schaft=2.6).arme('tarngift',unter='giftanzug',hand='gummi'); f.kopf('gasmaske',tuch='gummi'); f.binde('L').binde('R').rock('giftanzug',2.6,1.0,oben=.4).schaerpe('team',breite=.5)
    for a in(-70,-40,40,70): f.dazu([dreh(f._huelle(f.o['BECKEN'][2]+.3,math.radians(a),.42)-(0,0,.6),(0,0,1),[(0,.1),(.02,.34),(1.0,.34),(1.15,.15),(1.3,.12),(1.32,.02)],'tank',9)],'BECKEN')
    f.rucksack('gummi',(1.0,1.8,2.1),rolle='team'); h=f.o['RHAND']+(.5,-.8,-.1); f.dazu([dreh(h-(0,0,.9),(0,0,1),[(0,.1),(.02,.48),(1.5,.48),(1.7,.2),(1.95,.18),(1.97,.02)],'tank',11)],'RHAND'); return f
def skorpion():
    f=F_(UIH,breit=1.08); f.k['haube']='giftdunkel'; f.rumpf('schwarz','giftdunkel').beine('giftdunkel','gummi',knie='giftanzug',schaft=3.0).arme('schwarz',unter='giftdunkel',hand='gummi',schulter='giftanzug'); f.kopf('gasmaske',tuch='schwarz'); f.weste('giftanzug',1.5,3.6,glanz=1).rock('team',4.0,1.25).hueft('gummi',(100,-100)).schaerpe('gurt').tanks('tankgelb',r=.46,h=2.3,y=(-.5,.5)); f.waffe(waffe('armbrust')); [f.dazu([dreh(f._huelle(f.o['BECKEN'][2]+.2,math.radians(a_),.40)-(0,0,.5),(0,0,1),[(0,.05),(.02,.13),(.9,.13),(1.0,.05),(1.5,.03)],'tank',7)],'BECKEN') for a_ in(62,74,86)]; return f
def scharfschuetze():
    f=F_(AIP,breit=1.02,haube='tarnnacht',nvg=0); f.rumpf('tarnnacht','nachtdunkel').beine('tarnnacht','schwarz',knie='nachtdunkel').arme('tarnnacht',hand='schwarz'); f.kopf('kapuze',tuch='team'); f.taschen('nachtdunkel').hueft('nachtdunkel',(100,-100)).binde('L').rock('tarnnacht',2.8,1.1); f.waffe(waffe('sniper',schaft='nachtdunkel')); return f
def schatten():
    f=F_(AIH,breit=1.05,haube='nachtdunkel'); f.rumpf('nacht','nachtdunkel').beine('nachtdunkel','schwarz',knie='schwarz').arme('nacht',unter='nachtdunkel',hand='schwarz'); f.kopf('sturmhaube',tuch='nachtdunkel'); m=f.o['HEAD']+(.22,0,.98); f.dazu(rohr(m+(.72,-.26,.30),m+(1.5,-.26,.26),.22,'laufrohr',9,enden=False)+[scheibe(m+(1.52,-.26,.26),(1,0,0),.22,'linse',9,glas=(70,240,120))],'HEAD'); f.dazu(turm([(m+(-.03,0,z),.97,.86) for z in(.30,.56)],'team',14),'HEAD'); f.weste('schwarz',.7,3.5).taschen('nachtdunkel').hueft('schwarz').binde('L').binde('R'); f.waffe(waffe('smg')); return f
def phantom():
    f=F_(AIH,breit=1.08,haube='nachtdunkel',rohre=(-.26,.26)); f.rumpf('schwarz','nachtdunkel').beine('nachtdunkel','schwarz',knie='metall').arme('schwarz',unter='nacht',hand='schwarz',schulter='nachtdunkel'); f.kopf('kapuze',tuch='team'); f.weste('nachtdunkel',.7,3.4).schaerpe('gurt',farbe='erde').rock('nachtdunkel',4.2,1.35).hueft('schwarz',(100,-100))
    b=f.o['BRUST']; zs=f.o['LARM'][2]; G=[]          # Umhang in Spielerfarbe
    for t in np.linspace(0,1,5): G.append([(b[0]-1.25-.9*t,y*(1.1+.5*t),zs+.35-t*5.0) for y in np.linspace(-1.2,1.2,7)])
    for v in(-1,1): f.dazu([Stueck(np.array(G)+(v*.05,0,0),'team',('dir',v,0,0))],['BRUST','BRUST','SPINE','BECKEN','BECKEN'])
    f.waffe(waffe('sniper',schaft='schwarz',daempfer=.34)); return f
def grenadier():
    f=F_(UIH,breit=1.10,helm='rostdunkel'); f.rumpf('rost','rostdunkel').beine('rostdunkel','leder',knie='leder').arme('rost',hand='leder'); f.kopf('helmbrille',bart=True); f.weste('leder',.6,3.4).binde('L').binde('R').hueft('erde')
    for a in(-55,-28,0,28,55): p=f._huelle(f.o['BECKEN'][2]+1.9,math.radians(a),.30); f.dazu([dreh(p-(0,0,.45),(0,0,1),[(0,.1),(.02,.24),(.7,.24),(.95,.05)],'fassrot2',8)],'SPINE')
    f.rucksack('leder',(1.0,1.9,2.1)); f.waffe(waffe('werfer')); return f
def fasslaeufer():
    f=F_(TRS,breit=1.05); f.rumpf('lehm','erde').beine('erde','leder').arme('lehm',unter='haut',hand='haut'); f.kopf('sturmhaube',tuch='team'); f.weste('dynamit',.6,2.6).binde('L').binde('R').schaerpe('gurt').schaerpe('gurt',False)
    x=f.o['BRUST'][0]-2.35; z=f.o['BECKEN'][2]+.1; f.dazu(fass((x,0,z+2.1),(0,0,1),1.22,3.9,'fassrot2',14),'BRUST'); f.dazu(kiste((x+.0,0,z+4.35),(.7,.6,.4),'schwarz')+rohr((x,.2,z+4.5),(x-.2,.25,z+6.2),.05,'metall',5),'BRUST'); f.dazu([dreh((x-.2,.25,z+6.2),(0,0,1),[(0,.02),(.12,.17),(.28,.17),(.4,.02)],'rot',7)],'BRUST'); return f
def sprengmeister():
    f=F_(UIT,breit=1.24,helm='metall'); f.rumpf('rostdunkel','erde').beine('erde','leder',knie='metall').arme('rost',hand='leder',schulter='metall'); f.kopf('helmbrille',bart=True); f.weste('metall',1.2,3.6).taschen('dynamit',.95,(-55,-20,20,55),(.4,.7,1.1)).schaerpe('patronen').hueft('dynamit',(100,-100,150,-150)).rock('team',2.5,1.05,oben=.2).binde('L'); f.waffe(schieb(waffe('vierling'),3.2,-.3)); return f
NEU=dict(mg=mg,moerser=moerser,loewe=loewe,sprueher=sprueher,giftwerfer=giftwerfer,skorpion=skorpion,scharfschuetze=scharfschuetze,schatten=schatten,phantom=phantom,grenadier=grenadier,fasslaeufer=fasslaeufer,sprengmeister=sprengmeister)

# ------------------------------------------------------------------ vorhandene Infanterie, neu gebaut; v = Fraktion: '' GLA, T Toxin, S Stealth, D Demolition
UIW,UIJ,UIS='UIWRKR_SKL','UIHJCK_SKL','UISMSD_SKL'
POSE.update({UIW:('UIWRKR_RNA',5),UIJ:('UIHJCK_RUN',5),UIS:('UISMSD_STA',0),'UIRGRD_F_SKL':('UIRGRD_F_FDP2',30),**{f'UIMOB0{i}_SKL':(f'UIMOB0{i}_{"STA" if i in(1,3,5) else "STB"}',0) for i in(1,2,3,4,5)}})
KLEID={'':dict(jacke='sand',jacke2='khaki',hose='oliv',schuh='leder',hand='haut',weste='leder',gurt='erde',knie='leder'),'T':dict(jacke='giftanzug',jacke2='tarngift',hose='giftdunkel',schuh='gummi',hand='gummi',weste='gummi',gurt='gummi',knie='gummi'),
 'S':dict(jacke='tarnnacht',jacke2='nacht',hose='nachtdunkel',schuh='schwarz',hand='schwarz',weste='schwarz',gurt='nachtdunkel',knie='schwarz'),'D':dict(jacke='rost',jacke2='tarnrost',hose='rostdunkel',schuh='leder',hand='leder',weste='leder',gurt='erde',knie='metall')}
def kopf_(f,v,art=None,**k):
    f.k.update(helm='rostdunkel',haube='nacht',nvg=0)
    a=art or {'':'kufiyamaske','T':'gasmaske','S':'kapuze','D':'helmbrille'}[v]; return f.kopf(a,tuch='giftanzug' if a=='gasmaske' else 'team',**k)
def grund(skl,v,breit=1.05,jacke=None,unter=None,knie=True,schulter=None,**k):
    K=KLEID[v]; f=F_(skl,k.pop('waffe_',None),breit); j=jacke or K['jacke']; f.rumpf(j,K['hose']).beine(K['hose'],K['schuh'],knie=K['knie'] if knie else None,schaft=2.8 if v=='T' else 2.1).arme(j,unter=unter,hand=K['hand'],schulter=schulter); f.v=v; f.K_=K; return f
def rebell(v,skl=UIR):
    f=grund(skl,v,unter='haut' if not v else None); kopf_(f,v); f.weste(f.K_['weste'],.7,3.2).binde('L').binde('R').taschen(f.K_['gurt'],1.3,(-40,0,40)).hueft(f.K_['gurt'],(100,-100))
    if v=='T': f.tanks('tank',r=.5,h=2.3,y=(-.55,.55)).schaerpe('team',breite=.5)
    elif v=='D': f.schaerpe('dynamit',breite=.7).rucksack('erde',(.8,1.7,1.8))
    elif v=='S': f.schaerpe('team',breite=.45)
    else: f.schaerpe('team',breite=.6).rucksack('erde',(.8,1.7,1.8))
    f.waffe(waffe('giftgewehr' if v=='T' else 'ak'))
    if skl=='UIRGRD_F_SKL': f.verweis=[('UIRGRD_F_SKN.'+n,n) for n in('FLAG01CN','FLAG01BN','FLAG01AN','BIGPOLE01','BIGPOLE03','BIGPOLE02','BOX01')]
    return f
def rpg(v):
    f=grund(UIT,v,1.06,jacke=KLEID[v]['jacke2']); kopf_(f,v,None if v in 'T S'.split() else 'turbanmaske' if not v else 'helmbrille'); f.weste(f.K_['weste'],.6,3.0).binde('L').binde('R').hueft(f.K_['gurt'],(100,-100)).schaerpe('team',breite=.5); f.rucksack(f.K_['gurt'],(1.0,1.9,2.3),rolle='team')
    kopf={'':'sprengkopf','T':'giftkopf','S':'nachtkopf','D':'sprengkopf'}[v]; b=f.o['BRUST'][0]; z=f.o['BECKEN'][2]
    for y in(-.6,0,.6): f.dazu([dreh((b-1.75,y,z+2.9),(0,0,1),[(0,.14),(1.5,.14),(1.6,.34),(2.1,.36),(3.0,.04)],kopf,7)],'BRUST')
    f.waffe(schieb(waffe('rpg',rohr={'':'oliv','T':'giftanzug','S':'nacht','D':'rostdunkel'}[v]),3.2,-.3)); W='BONE_WARHEAD'; q=f.K.o[W]; f.dazu([dreh(q-(1.4,0,.05),(1,0,0),[(0,.20),(.5,.24),(.8,.62),(1.5,.64),(2.9,.06)],kopf,10)],W); return f
def terrorist(v):
    f=grund(TRS,v,1.03,jacke='weiss' if not v else None,knie=False); kopf_(f,v,{'':'kufiyamaske','T':'gasmaske','S':'sturmhaube','D':'turbanmaske'}[v]); f.weste('tankgelb' if v=='T' else 'dynamit',.5,2.9,ab=.36).binde('L').binde('R').schaerpe(f.K_['gurt'],breite=.4).schaerpe(f.K_['gurt'],False,.4)
    h=f._huelle(f.o['BECKEN'][2]+2.2,0,.66); f.dazu(kiste(h,(.35,.9,.7),'schwarz')+kiste(h+(.2,0,.05),(.06,.5,.3),'warn'),'SPINE')
    if v=='T': f.tanks('tank',r=.62,h=2.6)
    elif v=='D': f.rucksack('dynamit',(1.3,2.0,2.7),rolle='dynamit')
    else: f.rucksack('erde' if not v else 'nachtdunkel',(1.0,1.9,2.4),rolle='dynamit')
    return f
def kell(v):
    f=grund(UIH,v,1.08,jacke={'':'khaki','T':'giftdunkel','S':'nacht','D':'rost'}[v],unter='haut' if not v else None,schulter='leder' if v in('','D') else KLEID[v]['weste']); f.kopf('haar' if v!='S' else 'sturmhaube',bart=v!='S',tuch='team'); f.weste(KLEID[v]['weste'],.6,3.5).schaerpe('patronen').hueft(f.K_['gurt']).binde('L').rock({'':'lehm','T':'giftanzug','S':'nachtdunkel','D':'rostdunkel'}[v],4.0,1.2)
    P=[f.o[n] for n in('BONE_CLOTH_07','BONE_CLOTH_08','BONE_CLOTH_09')]; G=np.array([[p+(0,y,0) for y in(-.55,0,.55)] for p in P])                  # wehendes Halstuch des Originals
    for q in(-1,1): f.dazu([Stueck(G+(0,0,q*.05),'team',('dir',0,0,q))],['BONE_CLOTH_07','BONE_CLOTH_08','BONE_CLOTH_09'])
    if v=='D': f.hueft('dynamit',(60,-60),(.5,.9,.9))
    if v=='T': f.tanks('tank',r=.36,h=1.7,y=(-.4,.4))
    f.waffe(waffe('sniper',schaft={'':'holz','T':'giftdunkel','S':'nachtdunkel','D':'holz'}[v],daempfer=.18)); return f
def entfuehrer(v):
    f=grund(UIJ,v,1.03,jacke='weiss' if not v else None,knie=False); kopf_(f,v,'turban' if not v else 'sturmhaube' if v=='S' else 'barett',bart=not v); f.weste(f.K_['weste'],.7,3.0).rock('weiss' if not v else KLEID[v]['hose'],3.6,1.1).binde('L').binde('R').hueft('leder',(110,-110)).rucksack('oliv',(.9,1.6,1.9),rolle=None); a,b=f.o['BONE_ANTENABOT'],f.o['BONE_ANTENATOP']; f.dazu([dreh(a,b-a,[(0,.09),(3.2,.05),(3.4,.02)],'schwarz',5)],'BONE_ANTENABOT'); f.dazu(rohr(f.o['RHAND']+(-.5,-.75,-.2),f.o['RHAND']+(1.9,-.75,-.2),.13,'metall',6),'RHAND'); f.schaerpe('team',breite=.6); return f
def saboteur(v):
    f=grund(UIW,v,1.04,jacke='schwarz' if not v else 'nacht' if v=='S' else 'rostdunkel'); f.kopf('sturmhaube',tuch='schwarz' if v!='D' else 'rostdunkel'); m=f.o['HEAD']+(.22,0,.98); f.dazu(turm([(m+(-.02,0,z),.98,.88) for z in(.34,.62)],'team',14),'HEAD'); [f.dazu(rohr(m+(.70,y,.44),m+(1.15,y,.44),.25,'gummi',9,enden=False)+[scheibe(m+(1.16,y,.44),(1,0,0),.25,'linse',9,glas=(230,60,40))],'HEAD') for y in(-.3,.3)]
    f.weste('leder' if v!='S' else 'nachtdunkel',.7,3.3).taschen('erde' if v!='S' else 'schwarz').hueft('leder',(75,-75,120,-120)).binde('L').binde('R').schaerpe('team',breite=.5).rucksack('oliv' if v!='S' else 'nachtdunkel',(1.2,2.0,2.3),rolle=None); b=f.o['BRUST'][0]; z=f.o['BECKEN'][2]; f.dazu([dreh((b-1.6,.7,z+3.2),(0,.1,1),[(0,.06),(3.0,.03),(3.1,.01)],'schwarz',5)]+kiste((b-2.35,0,z+2.5),(.12,1.2,.8),'warn'),'BRUST'); return f
def arbeiter(v):
    f=grund(UIW,v,1.03,jacke={'':'weiss','T':'giftanzug','S':'nacht','D':'rost'}[v],unter='haut' if v in('','D') else None,knie=False); kopf_(f,v,'turban' if v in('','S') else 'gasmaske' if v=='T' else 'helm',bart=v!='T'); f.weste('team',.7,3.1,ab=.13).hueft('leder',(60,-60,120)).binde('L')
    d=f.o['BECKEN'][2]; f.dazu(rohr((-.9,1.45,d-1.5),(-.7,1.5,d+.7),.10,'holz',6)+kiste((-.7,1.5,d+.75),(.9,.36,.36),'metall'),'BECKEN'); f.verweis=[('UIWRKR_SKN.BOX',0),('UIWRKR_SKN.MINED_SKIN',0)]; return f
def flugabwehr(v):
    f=grund(UIS,v,1.06,jacke=KLEID[v]['jacke2']); kopf_(f,v,{'':'helm','T':'gasmaske','S':'kapuze','D':'helmbrille'}[v],**({} if v in('T','S') else dict(bart=True))); f.weste(f.K_['weste'],.6,3.2).binde('L').binde('R').schaerpe('team',breite=.5).hueft(f.K_['gurt'],(100,-100)); f.waffe(schieb(stinger(),-.4,.1)); return f
def mob(i):
    j=['sand','rost','weiss','lehm','nacht'][i-1]; h=['oliv','erde','braun','nachtdunkel','khaki'][i-1]; f=F_(f'UIMOB0{i}_SKL',breit=1.0); f.rumpf(j,h).beine(h,'leder').arme(j,unter='haut',hand='haut'); f.kopf(['turban','kufiya','haar','sturmhaube','kufiyamaske'][i-1],bart=i<4); f.binde('L').binde('R')
    if i%2: f.schaerpe('team',breite=.6)
    else: f.weste('team',.7,2.9,ab=.12)
    if i in(1,3): f.rock(j,2.6,1.0)
    f.verweis=[(f'UIMOB0{i}_SKN.{n}',0) for n in(['ROCK_01'] if i in(2,4) else [])+(['PISTOL_01'] if i!=2 else [])+['AK47','FIREBOMB_01']]; return f
ART=dict(rebell=rebell,rpg=rpg,terrorist=terrorist,kell=kell,entfuehrer=entfuehrer,saboteur=saboteur,arbeiter=arbeiter,flugabwehr=flugabwehr)
OHNE={('entfuehrer','T'),('saboteur','T')}      # gibt es dort nicht
from functools import partial
ALT={a+('+'+v if v else ''):partial(fn,v) for a,fn in ART.items() for v in('','T','S','D') if (a,v) not in OHNE}
ALT.update({'rebellf'+('+'+v if v else ''):partial(rebell,v,'UIRGRD_F_SKL') for v in('','T','S','D')}); ALT.update({f'mob{i}':partial(mob,i) for i in range(1,6)})
ALLE=dict(NEU,**ALT)
