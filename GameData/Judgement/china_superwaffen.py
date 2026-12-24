"""Chinas Superwaffen: jeder General hat statt der Atomrakete eine eigene (der Atom-General das Skyfire Protocol, Ableitungen/Mirv.txt).

  China        Taifun            zwei Klicks: ein Wirbelsturm zieht 20 s von Punkt 1 nach Punkt 2, Blitze schlagen in seiner Nähe ein
  Panzer       Schienenkanone    ein Klick: sechs Geschosse, jedes auf ein eigenes Ziel im Gebiet (die teuersten Gebäude zuerst)
  Infanterie   Drachenfeuer      zwei Klicks: über der Schale braut es sich mit dem Countdown zusammen (ChargeStages); der Feuerdrache kommt aus
                                 dem Maul des Drachen am Gebäude, fliegt zum Ziel und dann die Linie entlang, der Boden brennt 40 s

Die Logik steht in StrikePathUpdate, BarrageCannonUpdate und OCLSpecialPower (StrikeObject). ScriptAlias macht die neuen Kräfte für
die KI-Skripte zur alten Atomrakete; ohne zweiten Klick (KI) sucht OCLSpecialPower das teuerste Gebäude in MirvRadius.
Bauwerke: scripts/models/china/bauten_super.py, Sturm, Drache und Geschoss: superwaffen.py. Läuft vor china_bauten."""
import re

from china import ALLE, P, bild, block, ersetze, fehler, feld, lies, original, waffe

DATEI = {'': 'FactionBuilding', 'Tank_': 'TankGeneral', 'Infa_': 'InfantryGeneral'}
NAME = {'': 'Taifun', 'Tank_': 'Schienenkanone', 'Infa_': 'Drachenfeuer'}
#  Zielkreis, Zeiger, Zeit nach dem Abschuss (Tore offen), Schließen, Töne: bereit werden, Abschuss, bereit
ART = {'': (100, 'EMPPULSE', 20000, 4000, 'JudgementTaifunWind'),
       'Tank_': (260, 'ARTILLERYBARRAGE', 17000, 3000, 'JudgementKanoneSummen'),
       'Infa_': (75, 'NAPALMSTRIKE', 9000, 4000, 'JudgementDrachenGlut')}
MODUL = {'': '    StrikeObject = JudgementTaifunSturm\n    MirvTargets = 1\n    MirvRadius = 600\n    MirvMarkRadius = 100\n',
         'Tank_': '    MirvTargets = 5\n    MirvRadius = 260\n',
         'Infa_': '    StrikeObject = JudgementFeuerdrache\n    MirvTargets = 1\n    MirvRadius = 600\n    MirvMarkRadius = 75\n'}
KANONE = '''  Behavior = BarrageCannonUpdate ModuleTag_JS01
    ShotObject = JudgementKanoneGeschoss
    TurretOffset = X:-18 Y:-6 Z:30
    MuzzleLength = 84
    TurnRate = 40
    PitchRate = 12
    IdleAngle = 0
    IdlePitch = 5
    ReadyPitch = 20
    FirePitch = 26
    RaiseTime = 8000
    FirstShotDelay = 1500
    ShotDelay = 2000
    RecoilTime = 1000
    FireFX = JudgementKanoneFeuer
  End
'''


#  Das Maul des Drachen auf der Festung (drachenmaul in bauten_super.py), vom Gebäude aus gesehen
MAUL = 'X:26 Y:3 Z:54'


def brauen():
    """Was sich über der Feuerschale zusammenbraut, in drei Stufen; Modelle JCSBRAU1..3 (superwaffen.py)"""
    t = '  Draw = W3DModelDraw ModuleTag_JS02\n    DefaultConditionState\n      Model = NONE\n    End\n'
    glut = {1: (('GLUT01', 'JudgementDrachenSog1'),), 2: (('GLUT01', 'JudgementDrachenSog2'), ('GLUT02', 'JudgementDrachenFunken')),
            3: (('GLUT01', 'JudgementDrachenSog3'), ('GLUT02', 'JudgementDrachenFunken'), ('GLUT03', 'JudgementDrachenWolke'))}
    for i, z in ((1, 'DOOR_2_OPENING'), (2, 'DOOR_2_WAITING_OPEN'), (3, 'DOOR_2_WAITING_TO_CLOSE')):
        m = f'JCSBRAU{i}'
        t += f'    ConditionState = {z}\n      Model = {m}\n      Animation = {m}_A.{m}_A\n      AnimationMode = LOOP\n' + ''.join(f'      ParticleSysBone = {b} {p}\n' for b, p in glut[i]) + '    End\n'
        t += f'    ConditionState = {z} SOLD\n      Model = NONE\n    End\n'
    return t + '  End\n'


def kraft(v):
    return 'Judgement' + NAME[v]


def kraefte():
    return ''.join(block('SpecialPower', kraft(v), Enum='SPECIAL_NEUTRON_MISSILE', ReloadTime=360000, InitiateSound='AirRaidSiren', InitiateAtLocationSound='AirRaidSiren',
                         PublicTimer='Yes', ViewObjectDuration=60000 if v == 'Infa_' else 40000, ViewObjectRange=350, RadiusCursorRadius=ART[v][0], ShortcutPower='Yes',
                         AcademyClassify='ACT_SUPERPOWER', ScriptAlias='SuperweaponNeutronMissile', EvaText=f'GUI:{kraft(v)}') for v in NAME)


def knoepfe():
    aus = ''
    for v in NAME:
        for ende, befehl in (('', 'SPECIAL_POWER'), ('FromShortcut', 'SPECIAL_POWER_FROM_SHORTCUT')):
            aus += block('CommandButton', f'Command_{kraft(v)}{ende}', Command=befehl, SpecialPower=kraft(v), Options='NEED_SPECIAL_POWER_SCIENCE NEED_TARGET_POS CONTEXTMODE_COMMAND',
                         TextLabel=f'CONTROLBAR:{kraft(v)}{ende}', ButtonImage=f'JCSSymbol{NAME[v]}', ButtonBorderType='ACTION', DescriptLabel=f'CONTROLBAR:ToolTip{kraft(v)}',
                         RadiusCursorType=ART[v][1], InvalidCursorName='GenericInvalid')
    return aus


def gebaeude(v, t):
    """Das Atomsilo wird zum Bauwerk der neuen Superwaffe"""
    t = ersetze(t, r'\bSuperweaponNeutronMissile\b', kraft(v), 2)
    t = feld(t, 'DisplayName', f'OBJECT:{kraft(v)}Bau')
    t = ersetze(t, r'^(\s*OCL\s*=\s*SUPERWEAPON_NeutronMissile[ \t]*\n)', lambda m: m[1] + MODUL[v], 1)
    _, _, offen, zu, ton = ART[v]
    for f, w in (('DoorWaitOpenTime', offen), ('DoorCloseTime', zu), ('DoorOpeningFX', f'{kraft(v)}Bereit'), ('DoorWaitingToCloseFX', f'{kraft(v)}Start'), ('DoorOpenIdleAudio', ton)):
        t = feld(t, f, w)
    # nichts Atomares mehr, wenn es zerstört wird
    t = ersetze(t, r'\bFX_NukeGLA\b', 'FX_LargeStructureDeath')
    t = ersetze(t, r'\bChinaPowerPlantDeathWeapon\b', 'JudgementChinaSuperTod')
    if v == 'Infa_':
        t = ersetze(t, r'^(\s*DoorCloseTime\s*=[^\n]*\n)', lambda m: m[1] + '    ChargeStages = Yes\n', 1)
        return ersetze(t, r'^(  Geometry\s*=)', lambda m: brauen() + m[1], 1, 1)
    return ersetze(t, r'^(  Geometry\s*=)', lambda m: KANONE + m[1], 1, 1) if v == 'Tank_' else t


# ---------------------------------------------------------------- Objekte
def objekt(name, zeichnen, module, ton='', mehr=''):
    return f'''Object {name}
  Draw = W3DModelDraw ModuleTag_01
{zeichnen}  End
{f"  SoundAmbient = {ton}{chr(10)}" if ton else ""}  EditorSorting = SYSTEM
  KindOf = NO_COLLIDE UNATTACKABLE IMMOBILE
  Body = ImmortalBody ModuleTag_02
    MaxHealth = 100.0
    InitialHealth = 100.0
  End
{module}  Geometry = CYLINDER
  GeometryMajorRadius = 10.0
  GeometryMinorRadius = 10.0
  GeometryHeight = 10.0
  GeometryIsSmall = Yes
{mehr}End

'''


def felder(name, kennung, **f):
    return f'  Behavior = {name} {kennung}\n' + ''.join(f'    {k} = {w}\n' for k, w in f.items()) + '  End\n'


def objekte():
    lauf = lambda m, *teilchen: f'    DefaultConditionState\n      Model = {m}\n      Animation = {m}_A.{m}_A\n      AnimationMode = LOOP\n' + ''.join(f'      ParticleSysBone = {b} {t}\n' for b, t in teilchen) + '    End\n'
    aus = objekt('JudgementTaifunSturm', lauf('JCSSTURM', ('CHASSIS', 'JudgementTaifunStaub'), ('CHASSIS', 'JudgementTaifunRegen')),
                 felder('StrikePathUpdate', 'ModuleTag_03', Duration=20000, MinLength=260, Sway=22, FadeTime=1500, Weapon='JudgementTaifunWeapon', WeaponDelay=500,
                        BoltOCL='JudgementTaifunBlitzOCL', BoltDelay=700, BoltRadius=150), 'JudgementTaifunWind')
    for i in (1, 2, 3):
        aus += objekt(f'JudgementTaifunBlitz{i}', f'    DefaultConditionState\n      Model = JCSBLITZ{i}\n    End\n',
                      felder('FireWeaponUpdate', 'ModuleTag_03', Weapon='JudgementTaifunBlitzWeapon') + felder('DeletionUpdate', 'ModuleTag_04', MinLifetime=230, MaxLifetime=230))
    glieder = [(f'GLIED{i:02d}', 'JudgementDrachenFlammen') for i in (4, 12, 20, 28, 36, 44)] + [('GLIED51', 'JudgementDrachenAtem')]
    aus += objekt('JudgementFeuerdrache', '    ParticlesAttachedToAnimatedBones = Yes\n' + lauf('JCSDRACHE', *glieder),
                  felder('StrikePathUpdate', 'ModuleTag_03', Speed=95, MinLength=260, LeadIn=130, Height=34, ApproachSpeed=150, ApproachMinTime=5000, ApproachHeight=110, LaunchOffset=MAUL, FadeTime=900, Weapon='JudgementDrachenWeapon', WeaponDelay=200,
                         TrailOCL='JudgementDrachenTeppichOCL', TrailSpacing=34), 'JudgementDrachenGlut')
    aus += objekt('JudgementDrachenTeppich', '    DefaultConditionState\n      Model = NONE\n      ParticleSysBone = None JudgementDrachenBrand\n    End\n',
                  felder('FireWeaponUpdate', 'ModuleTag_03', Weapon='JudgementDrachenTeppichWeapon') + felder('DeletionUpdate', 'ModuleTag_04', MinLifetime=40000, MaxLifetime=40000),
                  'JudgementDrachenBrandTon')
    aus += objekt('JudgementKanoneGeschoss', '    DefaultConditionState\n      Model = JCSSCHUSS\n      ParticleSysBone = SPUR01 JudgementKanoneSpur\n    End\n',
                  felder('StrikePathUpdate', 'ModuleTag_03', Speed=950, ArcHeight=330, FaceUpAndDown='Yes', EndWeapon='JudgementKanoneEinschlagWeapon'), 'ArtilleryBarrageIncomingWhistle', '  Scale = 1.9\n')
    return aus


def listen():
    auf = lambda n, was: f'ObjectCreationList {n}\n  CreateObject\n    ObjectNames = {was}\n    Count = 1\n    Disposition = ON_GROUND_ALIGNED\n  End\nEnd\n\n'
    return auf('JudgementTaifunBlitzOCL', 'JudgementTaifunBlitz1 JudgementTaifunBlitz2 JudgementTaifunBlitz3') + auf('JudgementDrachenTeppichOCL', 'JudgementDrachenTeppich')


def waffen(ini):
    fest = dict(AttackRange=1000.0, WeaponSpeed=99999.0, RadiusDamageAffects=ALLE)
    einmal = dict(fest, DelayBetweenShots=0, ClipSize=1, ClipReloadTime=0, AutoReloadsClip='No')
    tod = ohne = original(ini, 'Weapon', 'ChinaPowerPlantDeathWeapon').replace('ChinaPowerPlantDeathWeapon', 'JudgementChinaSuperTod', 1)
    tod = re.sub(r'^\s*Fire(?:OCL|FX)\s*=[^\n]*\n', '', ohne, flags=re.M)
    return (waffe('JudgementTaifunWeapon', PrimaryDamage=170.0, PrimaryDamageRadius=55.0, SecondaryDamage=85.0, SecondaryDamageRadius=100.0, DamageType='EXPLOSION', DeathType='EXPLODED',
                  ShockWaveAmount=26.0, ShockWaveRadius=95.0, ShockWaveTaperOff=0.4, **einmal)
            + waffe('JudgementTaifunBlitzWeapon', PrimaryDamage=320.0, PrimaryDamageRadius=14.0, SecondaryDamage=80.0, SecondaryDamageRadius=35.0, DamageType='EXPLOSION', DeathType='BURNED',
                    FireFX='JudgementTaifunBlitzFX', **einmal)
            + waffe('JudgementDrachenWeapon', PrimaryDamage=170.0, PrimaryDamageRadius=50.0, SecondaryDamage=80.0, SecondaryDamageRadius=80.0, DamageType='FLAME', DeathType='BURNED', **einmal)
            + waffe('JudgementDrachenTeppichWeapon', PrimaryDamage=11.0, PrimaryDamageRadius=44.0, DamageType='FLAME', DeathType='BURNED', DelayBetweenShots=250,
                    **{**fest, 'RadiusDamageAffects': ALLE + ' NOT_AIRBORNE'})
            + waffe('JudgementKanoneEinschlagWeapon', PrimaryDamage=2200.0, PrimaryDamageRadius=40.0, SecondaryDamage=700.0, SecondaryDamageRadius=95.0, DamageType='EXPLOSION', DeathType='EXPLODED',
                    ShockWaveAmount=40.0, ShockWaveRadius=95.0, ShockWaveTaperOff=0.5, FireFX='JudgementKanoneEinschlag', **einmal) + tod + '\n')


# ---------------------------------------------------------------- Teilchen und Wirkungen
def teilchen(name, bild_, art, leben, groesse, wachsen, farben, je, ort, tempo, deck=None, dauer=0, schwere=0.0, prioritaet='CRITICAL', takt=(1, 1), dreh=(-.05, .05), brems=(.97, .99), boden='No', drift=(0, 0, 0)):
    """ort: ('KUGEL', r) ('RING', r, h) ('SCHEIBE', r, h) ('PUNKT',); tempo: ('AUSSEN', a, b, c, d) oder ('ORTHO', x0, x1, y0, y1, z0, z1)"""
    z = [f'Priority = {prioritaet}', 'IsOneShot = No', f'Shader = {art}', 'Type = PARTICLE', f'ParticleName = {bild_}', 'AngleZ = 0.00 6.28', f'AngularRateZ = {dreh[0]} {dreh[1]}', 'AngularDamping = 1.00 1.00',
         f'VelocityDamping = {brems[0]} {brems[1]}', f'Gravity = {schwere}', f'Lifetime = {leben[0]} {leben[1]}', f'SystemLifetime = {dauer}', f'Size = {groesse[0]} {groesse[1]}', 'StartSizeRate = 0.00 0.00',
         f'SizeRate = {wachsen[0]} {wachsen[1]}', 'SizeRateDamping = 0.98 0.99']
    d = (deck or [(0, 0)]) + [(0, 0)] * 8
    z += [f'Alpha{i + 1} = {d[i][0]} {d[i][0]} {d[i][1]}' for i in range(8)]
    f = farben + [((0, 0, 0), 0)] * 8
    z += [f'Color{i + 1} = R:{f[i][0][0]} G:{f[i][0][1]} B:{f[i][0][2]} {f[i][1]}' for i in range(8)]
    z += ['ColorScale = 0.00 0.00', f'BurstDelay = {takt[0]} {takt[1]}', f'BurstCount = {je[0]} {je[1]}', 'InitialDelay = 0.00 0.00', f'DriftVelocity = X:{drift[0]} Y:{drift[1]} Z:{drift[2]}']
    z += ['VelocityType = OUTWARD', f'VelOutward = {tempo[1]} {tempo[2]}', f'VelOutwardOther = {tempo[3]} {tempo[4]}'] if tempo[0] == 'AUSSEN' else \
        ['VelocityType = ORTHO', f'VelOrthoX = {tempo[1]} {tempo[2]}', f'VelOrthoY = {tempo[3]} {tempo[4]}', f'VelOrthoZ = {tempo[5]} {tempo[6]}']
    z += {'KUGEL': lambda: ['VolumeType = SPHERE', f'VolSphereRadius = {ort[1]}'], 'PUNKT': lambda: ['VolumeType = POINT'],
          'RING': lambda: ['VolumeType = CYLINDER', f'VolCylinderRadius = {ort[1]}', f'VolCylinderLength = {ort[2]}'],
          'SCHEIBE': lambda: ['VolumeType = CYLINDER', f'VolCylinderRadius = {ort[1]}', f'VolCylinderLength = {ort[2]}']}[ort[0]]()
    z += [f'IsHollow = {"Yes" if ort[0] == "RING" else "No"}', f'IsGroundAligned = {boden}', 'IsEmitAboveGroundOnly = No', 'IsParticleUpTowardsEmitter = No', 'WindMotion = Unused']
    return f'ParticleSystem {name}\n' + ''.join(f'  {x}\n' for x in z) + 'End\n\n'


S0 = (0, 0, 0)


def alle_teilchen():
    feuer = lambda n: [(S0, 0), ((255, 176, 92), max(2, n // 6)), ((190, 70, 20), n // 2), (S0, n)]
    return ''.join((
        # Taifun: Staub am Fuß, Regenfetzen, Funken der Maschine
        teilchen('JudgementTaifunStaub', 'EXCloud01.tga', 'ALPHA', (24, 34), (12, 22), (.4, .8), [((176, 158, 126), 0)], (2, 2), ('RING', 26, 5), ('AUSSEN', .9, 2.0, .3, 1.2), [(0, 0), (.34, 6), (0, 34)], brems=(.96, .98)),
        teilchen('JudgementTaifunRegen', 'EXCloud02.tga', 'ALPHA', (20, 28), (20, 34), (.3, .7), [((120, 128, 142), 0)], (1, 1), ('RING', 62, 80), ('AUSSEN', -1.6, -.6, 1.0, 2.4), [(0, 0), (.2, 6), (0, 28)]),
        teilchen('JudgementTaifunFunken', 'EXLnzFlar5.tga', 'ADDITIVE', (5, 9), (6, 14), (.5, 1.4), [((90, 170, 255), 0), ((160, 210, 255), 3), (S0, 9)], (1, 1), ('KUGEL', 14), ('AUSSEN', .0, .6, 0, .3), takt=(1, 3)),
        teilchen('JudgementTaifunBlitzFunken', 'EXSpark02.tga', 'ADDITIVE', (12, 22), (2, 5), (-.05, .02), [((210, 230, 255), 0), ((80, 150, 255), 12), (S0, 22)], (26, 34), ('KUGEL', 3), ('AUSSEN', 1.5, 4.0, 1.5, 4.5), dauer=1, schwere=-.22),
        teilchen('JudgementTaifunBlitzSchein', 'EXLnzFlar1.tga', 'ADDITIVE', (7, 9), (60, 80), (2, 4), [((190, 215, 255), 0), (S0, 9)], (2, 2), ('PUNKT',), ('AUSSEN', 0, 0, 0, 0), dauer=1),
        # Drache: Flammen am Leib, Atem, Brand am Boden, Feuerschale
        teilchen('JudgementDrachenFlammen', 'EXexplo03.tga', 'ADDITIVE', (14, 22), (13, 21), (-.35, .1), feuer(22), (1, 1), ('KUGEL', 6), ('AUSSEN', -.4, .6, .2, .9), schwere=.06),
        teilchen('JudgementDrachenAtem', 'EXexplo03.tga', 'ADDITIVE', (17, 22), (6, 11), (.9, 1.6), feuer(22), (3, 4), ('KUGEL', 2.5), ('ORTHO', 3.4, 5.6, -.5, .5, -2.6, -1.7)),
        teilchen('JudgementDrachenBrand', 'EXexplo03.tga', 'ADDITIVE', (30, 42), (17, 30), (-.45, -.1), feuer(42), (1, 1), ('SCHEIBE', 27, 2), ('AUSSEN', -.15, .15, .05, .3), schwere=.045, prioritaet='AREA_EFFECT', takt=(1, 2)),
        teilchen('JudgementDrachenSchale', 'EXexplo03.tga', 'ADDITIVE', (26, 38), (10, 19), (-.35, 0), feuer(38), (1, 2), ('SCHEIBE', 8, 1), ('AUSSEN', -.15, .1, .2, .7), schwere=.05),
        # was sich über der Schale zusammenbraut: Glut wird aus der Umgebung angesogen, Funken steigen, dunkle Wolke
        teilchen('JudgementDrachenSog1', 'EXSpark02.tga', 'ADDITIVE', (26, 34), (1.6, 3.2), (-.03, 0), [((255, 190, 90), 0), ((255, 110, 30), 22), (S0, 34)], (1, 1), ('RING', 20, 4), ('AUSSEN', -.7, -.5, .0, .35), takt=(1, 3), brems=(.99, 1)),
        teilchen('JudgementDrachenSog2', 'EXSpark02.tga', 'ADDITIVE', (28, 38), (2, 4.4), (-.03, 0), [((255, 200, 100), 0), ((255, 110, 30), 26), (S0, 38)], (1, 2), ('RING', 27, 8), ('AUSSEN', -.9, -.6, .1, .5), brems=(.99, 1)),
        teilchen('JudgementDrachenSog3', 'EXSpark02.tga', 'ADDITIVE', (30, 40), (2.4, 5.4), (-.03, 0), [((255, 220, 130), 0), ((255, 120, 30), 28), (S0, 40)], (3, 4), ('RING', 34, 14), ('AUSSEN', -1.1, -.7, .2, .8), brems=(.99, 1)),
        teilchen('JudgementDrachenFunken', 'EXSpark02.tga', 'ADDITIVE', (40, 60), (1.2, 2.6), (-.01, 0), [((255, 210, 120), 0), ((255, 90, 20), 36), (S0, 60)], (1, 2), ('SCHEIBE', 9, 2), ('AUSSEN', .05, .35, .5, 1.1), schwere=.008),
        teilchen('JudgementDrachenWolke', 'EXCloud02.tga', 'ALPHA', (50, 70), (12, 20), (.05, .2), [((120, 52, 26), 0), ((46, 30, 28), 60)], (1, 1), ('RING', 20, 6), ('AUSSEN', -.25, -.05, .05, .2), [(0, 0), (.42, 18), (0, 70)], takt=(2, 4)),
        # Kanone: Mündung, Spur, Einschlag
        teilchen('JudgementKanoneBlitz', 'EXLnzFlar1.tga', 'ADDITIVE', (9, 12), (55, 85), (3, 6), [((170, 215, 255), 0), ((70, 130, 255), 5), (S0, 12)], (3, 3), ('PUNKT',), ('AUSSEN', 0, 0, 0, 0), dauer=1),
        teilchen('JudgementKanoneQualm', 'EXSmokNew1.tga', 'ALPHA', (40, 60), (14, 26), (1.0, 1.9), [((206, 208, 214), 0), ((120, 122, 128), 60)], (16, 20), ('KUGEL', 6), ('ORTHO', 1.5, 9.5, -1.6, 1.6, -1.2, 1.4), [(0, 0), (.7, 5), (0, 60)], dauer=2, brems=(.88, .93)),
        teilchen('JudgementKanoneSpur', 'EXSmokNew1.tga', 'ALPHA', (34, 46), (7, 10), (.25, .5), [((222, 230, 244), 0)], (3, 4), ('KUGEL', 3), ('AUSSEN', -.1, .1, -.1, .1), [(.6, 0), (0, 46)]),
        teilchen('JudgementKanoneFeuerball', 'EXexplo03.tga', 'ADDITIVE', (24, 38), (30, 52), (.6, 1.8), [((255, 226, 170), 0), ((230, 110, 40), 14), (S0, 38)], (22, 26), ('KUGEL', 14), ('AUSSEN', 1.0, 4.2, .8, 4.0), dauer=2, brems=(.88, .93)),
        teilchen('JudgementKanoneRauch', 'EXSmokNew1.tga', 'ALPHA', (80, 120), (28, 46), (.8, 1.4), [((70, 64, 58), 0), ((120, 114, 106), 120)], (14, 18), ('KUGEL', 16), ('AUSSEN', .6, 2.2, .8, 2.6), [(0, 0), (.8, 10), (0, 120)], dauer=2, brems=(.93, .96), schwere=.02),
        teilchen('JudgementKanoneErde', 'EXDirtDebrisBig.tga', 'ALPHA', (40, 60), (9, 18), (.1, .3), [((118, 98, 72), 0)], (22, 28), ('KUGEL', 8), ('AUSSEN', 2.0, 5.0, 3.0, 7.0), [(1, 0), (1, 36), (0, 60)], dauer=1, schwere=-.26),
        teilchen('JudgementKanoneRing', 'EXShockWav.tga', 'ADDITIVE', (16, 16), (20, 20), (14, 14), [((255, 214, 170), 0), (S0, 16)], (1, 1), ('PUNKT',), ('AUSSEN', 0, 0, 0, 0), dauer=1, boden='Yes', dreh=(0, 0), drift=(0, 0, .3)),
    ))


def wirkungen():
    def fx(name, *teile):
        return f'FXList {name}\n' + ''.join(teile) + 'End\n\n'

    def st(typ, **f):
        return f'  {typ}\n' + ''.join(f'    {k} = {w}\n' for k, w in f.items()) + '  End\n'
    ps = lambda n, **k: st('ParticleSystem', Name=n, **k)
    ton = lambda n: st('Sound', Name=n)
    licht = lambda r, g, b, rad, zeit: st('LightPulse', Color=f'R:{r} G:{g} B:{b}', Radius=rad, IncreaseTime=0, DecreaseTime=zeit)
    return (fx('JudgementTaifunBereit', ton('JudgementTaifunDonner')) + fx('JudgementTaifunStart', ton('JudgementTaifunDonner'), st('ViewShake', Type='SUBTLE'))
            + fx('JudgementTaifunBlitzFX', ton('JudgementTaifunDonner'), licht(170, 205, 255, 130, 260), ps('JudgementTaifunBlitzFunken'), ps('JudgementTaifunBlitzSchein', Offset='X:0 Y:0 Z:6'), st('TerrainScorch', Type='RANDOM', Radius=12))
            + fx('JudgementSchienenkanoneBereit', ton('NukeCannonDeploy')) + fx('JudgementSchienenkanoneStart', ton('NukeCannonDeploy'))
            + fx('JudgementKanoneFeuer', st('ViewShake', Type='STRONG'), licht(150, 200, 255, 160, 500), ps('JudgementKanoneBlitz'), ps('JudgementKanoneQualm', OrientToObject='Yes'), ton('NukeCannonWeapon'))
            + fx('JudgementKanoneEinschlag', st('ViewShake', Type='STRONG'), licht(255, 190, 110, 190, 900), st('TerrainScorch', Type='RANDOM', Radius=46), ps('JudgementKanoneFeuerball', Offset='X:0 Y:0 Z:12'),
                 ps('JudgementKanoneRauch', Offset='X:0 Y:0 Z:16'), ps('JudgementKanoneErde', Offset='X:0 Y:0 Z:4'), ps('JudgementKanoneRing', Offset='X:0 Y:0 Z:4'), ton('ExplosionArtilleryBarrage'))
            + fx('JudgementDrachenfeuerBereit', ton('JudgementDrachenFauchen')) + fx('JudgementDrachenfeuerStart', ton('JudgementDrachenFauchen'), st('ViewShake', Type='SUBTLE')))


def toene():
    welt = dict(Type='world shrouded everyone')
    return (block('AudioEvent', 'JudgementTaifunWind', Sounds='addnwi3a addnwi3b addnwi3c addnwi3d addnwi3e', Control='loop all random', Priority='high', Volume=130, Limit=2, PitchShift='-35 -20', MinRange=200, MaxRange=1000, **welt)
            + block('AudioEvent', 'JudgementTaifunDonner', Sounds='gthustra gthustrb gthustrc gthustrd gthustre', Control='interrupt random', Priority='high', Volume=95, VolumeShift=-20, PitchShift='-12 8', Limit=4, MinRange=250, MaxRange=1100, **welt)
            + block('AudioEvent', 'JudgementKanoneSummen', Sounds='sparlo1b sparlo1c', Attack='sparlo1a', Control='loop all random', Priority='low', Volume=60, PitchShift='-30 -26', Limit=2, MinRange=100, MaxRange=500, **welt)
            + block('AudioEvent', 'JudgementDrachenGlut', Sounds='gstolo1a gstolo1b gstolo1c', Attack='gstolo1a', Decay='gstolo3a', Control='random loop all', Priority='high', Volume=85, PitchShift='-14 -8', Limit=2, MinRange=150, MaxRange=800, **welt)
            + block('AudioEvent', 'JudgementDrachenBrandTon', Sounds='gstolo1a gstolo1b gstolo1c', Control='random loop all', Priority='low', Volume=50, Limit=2, MinRange=100, MaxRange=500, **welt)
            + block('AudioEvent', 'JudgementDrachenFauchen', Sounds='vdralo1a', Control='interrupt', Priority='high', Volume=130, PitchShift='-42 -38', Limit=2, MinRange=200, MaxRange=900, **welt))


def satz(t, name, alt, neu):
    t, n = re.subn(rf'(^CommandSet[ \t]+{name}[ \t]*(?:;[^\n]*)?\n(?:(?!^End\b).)*?=[ \t]*){alt}[ \t]*$', rf'\g<1>{neu}', t, count=1, flags=re.S | re.M | re.I)
    return t if n == 1 else fehler(f'{alt} in {name} nicht gefunden')


def knopf_bauen(t, name, v):
    def neu(m):
        return feld(feld(m[0], 'TextLabel', f'CONTROLBAR:Bau{kraft(v)}'), 'DescriptLabel', f'CONTROLBAR:ToolTipBau{kraft(v)}')
    t, n = re.subn(rf'^CommandButton[ \t]+{name}[ \t]*(?:;[^\n]*)?\n.*?^End\b', neu, t, count=1, flags=re.S | re.M)
    return t if n == 1 else fehler(f'Knopf {name} nicht gefunden')


def build_files(ini, dateien):
    aus = {}
    for v, d in DATEI.items():
        n, t = lies(f'Object\\{d}.ini', dateien, ini)
        t, k = re.subn(rf'^Object[ \t]+{v}ChinaNuclearMissileLauncher[ \t]*(?:;[^\n]*)?\n.*?^End\b', lambda m: gebaeude(v, m[0]), t, count=1, flags=re.S | re.M)
        if k != 1:
            fehler(f'{v}ChinaNuclearMissileLauncher nicht gefunden')
        aus[n] = t
    n, t = lies('CommandSet.ini', dateien, ini)
    for v in NAME:
        for e in ('', 'Upgrade'):
            t = satz(t, f'{v}ChinaNuclearMissileCommandSet{e}', 'Command_NeutronMissile', f'Command_{kraft(v)}')
        t = satz(t, f'{v}SpecialPowerShortcutChina', 'Command_NeutronMissileFromShortcut', f'Command_{kraft(v)}FromShortcut')
    # Fehler des Originals: die Schnellleiste des Atom-Generals zeigte den Knopf einer Kraft, die er nicht hat
    t = satz(t, 'Nuke_SpecialPowerShortcutChina', 'Command_NeutronMissileFromShortcut', 'Nuke_Command_NeutronMissileFromShortcut')
    aus[n] = t
    n, t = lies('CommandButton.ini', dateien, ini)
    for v in NAME:
        t = knopf_bauen(t, f'{v}Command_ConstructChinaNuclearMissileLauncher', v)
    aus[n] = t
    kopf = '; Chinas Superwaffen, erzeugt von GameData/Judgement/china_superwaffen.py\n\n'
    bilder = ''.join(bild(f'JCSSymbol{NAME[v]}', 'JCSSYMB.tga', i * 256, 0, 256, 204, 1024, 256) for i, v in enumerate(NAME))
    for ordner, inhalt in (('SpecialPower', kraefte()), ('CommandButton', knoepfe()), ('Object', objekte()), ('ObjectCreationList', listen()), ('Weapon', waffen(ini)), ('ParticleSystem', alle_teilchen()),
                           ('FXList', wirkungen()), ('SoundEffects', toene()), ('MappedImages\\HandCreated', bilder)):
        aus[f'{P}{ordner}\\JudgementChinaSuperwaffen.ini'] = kopf + inhalt
    return aus
