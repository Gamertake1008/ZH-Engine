"""prueft: gibt es jeden genannten Namen (FX, OCL, Ton, Partikel, Modell, Bild, Text, Fahrwerk, Waffe) wirklich?"""
import re,sys; sys.path.insert(0,'D:/ZH-Messung/wt-aa/GameData/Judgement'); sys.path.insert(0,'D:/ZH-Messung/wt-aa/scripts/renderer/terrainhd')
from ini import alle; from biglist import entries; import csf
def big(p):
    with open(p,'rb') as f: D={}
    f=open(p,'rb'); return {n.lower().replace('/','\\'):(o,s) for n,o,s in entries(p)},f
B,f=big('../gla-inf/test/JudgementDaten.big'); L=lambda k:(f.seek(B[k][0]),f.read(B[k][1]))[1]
neu={k:L(k).decode('latin-1').replace('\r\n','\n') for k in B if k.endswith('.ini')}; mein='\n'.join(t for k,t in neu.items() if "glainfanterie" in k)
T='\n'.join(alle().values())+'\n'.join(neu.values()); M,_=big('../gla-inf/test/GlaInfanterieZH.big')
def da(art,n): return re.search(rf'^[ \t]*{art}[ \t]+{re.escape(n)}\b',T,re.M|re.I)
Z=[('FXList',r'(?:FX\w*|DeathFX|\w*FX)\s*=\s*(\S+)'),('FXList',r'FXList:(\S+)'),('ObjectCreationList',r'(?:OCL\w*|\w*OCL|CreationList)\s*=\s*(\S+)'),('AudioEvent',r'(?:Voice\w*|Sound\w*|FireSound|Afterburner|UnderConstruction)\s*=\s*(\S+)'),('ParticleSystem',r'(?:PSys:|ParticleSysBone\s*=\s*\S+\s+|AttachParticle\s*=\s*|ProjectileExhaust\s*=\s*(?:HEROIC )?)(\S+)'),('Locomotor',r'Locomotor\s*=\s*SET_\S+\s+(\S+)'),('Weapon',r'(?:Weapon\s*=\s*(?:PRIMARY|SECONDARY)|DeathWeapon\s*=)\s+(\S+)'),('Armor',r'^\s*Armor\s*=\s*(\S+)$'),('CommandSet',r'^  CommandSet\s*=\s*(\S+)'),('CommandButton',r'^\s*\d+ = (\S+)'),('Upgrade',r'(?:TriggeredBy|UpgradeCameo\d)\s*=\s*(\S+)'),('(?:Object|ObjectReskin)',r'^\s*(?:Object|ProjectileObject|HoleName|BladeObjectName|FinalRubbleObject|WorkerObjectName|ObjectNames)\s*=\s*(\S+)'),('DamageFX',r'DamageFX\s*=\s*(\S+)$')]
for art,m in Z:
    for n in sorted(set(re.findall(m,mein,re.M))):
        if n.lower() in('none','nosound') : continue
        if not da(art,n): print('FEHLT',art,n)
for n in sorted(set(re.findall(r'^\s*Model\s*=\s*(\S+)',mein,re.M))):
    if n!='NONE' and f'art\\w3d\\{n}.w3d'.lower() not in M and not n.lower().startswith('ub'): print('Modell fehlt',n)
for n in set(re.findall(r'=\s*(JGISym\w+)',mein)):
    if not da('MappedImage',n): print('Bild fehlt',n)
for s in('German','English'):
    lab={a.lower() for a,_ in csf.lies(L(f'data\\{s}\\generals.csf'.lower()))[1]}
    for n in set(re.findall(r'(?:DisplayName|TextLabel|DescriptLabel)\s*=\s*(\S+)',mein)):
        if n.lower() not in lab: print('Text fehlt',s,n)
print(len(M),'Dateien im Modellpaket, fertig')
