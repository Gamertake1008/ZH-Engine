"""Chinas Luftwaffe: je General sechs neue Flugzeuge auf dem vorhandenen Flugplatz (Plätze 4 bis 9), nach echten Vorbildern.

Jeder General fliegt eigene Muster (Jäger, Bomber, Drohne, Kampfhubschrauber, Kopter, Sondergerät):
China: J-20, H-6, Wing Loong, Z-10, Lautsprecher-Kopter, Drachenluftschiff. Panzer: J-16, JH-7, GJ-11, Doppelrotor, Schwebekran, Y-20.
Infanterie: J-7, Y-5, Tandemdrohne, Z-9, Gatling-Drohne, Z-18. Atom: J-36, Überschallbomber, WZ-7, Scheibe, Urankugel, H-20.
Grundlage sind MiG und Helix des Originals; Modelle (JCA...) und Symbole stehen in ChinaLuftwaffeZH.big
(scripts/models/china/aus_luft.py), Texte in Texte/ChinaLuft.txt, Knopfleisten in Ableitungen/ChinaLuft.txt.
"""
import re
from china import GENERAELE, P, ALLE, original, feld, ersetze, modul, ohne_modul, waffe, block, bild, fehler

ARTEN = ('Jaeger', 'Bomber', 'Drohne', 'Heli', 'Kopter')
SPEZIAL = {'': 'Luftschiff', 'Tank_': 'Kanonenflugzeug', 'Infa_': 'Sturmheli', 'Nuke_': 'Nurfluegler'}
MODELL = {'Jaeger': 'JAG', 'Bomber': 'BOM', 'Drohne': 'DRO', 'Heli': 'HEL', 'Kopter': 'KOP', 'Luftschiff': 'LUFT',
          'Kanonenflugzeug': 'KANO', 'Sturmheli': 'TRAN', 'Nurfluegler': 'NURF'}
F = {v: g[1] for v, g in GENERAELE.items()}


def modellname(v, e):
    return 'JCA' + MODELL[e] + ('' if e in SPEZIAL.values() else F[v])


def flugzeuge(v):
    return ARTEN + (SPEZIAL[v],)


#            Kosten, Leben, Bauzeit je Fassung C, P, I, N
WERTE = {'Jaeger': {'C': (1400, 170, 14), 'P': (1700, 230, 16), 'I': (1000, 130, 9), 'N': (1700, 180, 16)},
         'Bomber': {'C': (1900, 320, 22), 'P': (2100, 340, 22), 'I': (1100, 240, 14), 'N': (2500, 260, 26)},
         'Drohne': {'C': (700, 90, 9), 'P': (850, 120, 10), 'I': (650, 80, 8), 'N': (800, 90, 10)},
         'Heli': {'C': (1400, 230, 17), 'P': (1700, 300, 19), 'I': (1300, 210, 15), 'N': (1600, 230, 18)},
         'Kopter': {'C': (500, 90, 8), 'P': (500, 100, 8), 'I': (450, 80, 7), 'N': (600, 80, 9)}}


def zeichnung(m, dreh, abgas, waffen, extra=''):
    """W3DModelDraw mit heiler und beschädigter Fassung."""
    def z(b, name, mehr=''):
        lauf = f'      Animation = {name}.{name}\n      AnimationMode = LOOP\n' if dreh else ''
        return f'    {b}\n      Model = {name}\n{lauf}{waffen}{mehr}    End\n'
    streif = '      ParticleSysBone = Wingtip01 JetContrail\n      ParticleSysBone = Wingtip02 JetContrail\n' if abgas else ''
    feuer = ''.join(f'      ParticleSysBone = {k} JetExhaust\n' for k in abgas) + streif
    rauch = '      ParticleSysBone = Smoke01 SmokeSmallContinuous01\n'
    t = z('DefaultConditionState', m) + z('ConditionState = REALLYDAMAGED', m + '_D', rauch) + z('ConditionState = RUBBLE', m + '_D', rauch)
    if abgas:
        t += z('ConditionState = JETEXHAUST', m, streif) + z('ConditionState = JETEXHAUST JETAFTERBURNER', m, feuer)
        t += z('ConditionState = REALLYDAMAGED JETEXHAUST', m + '_D', streif + rauch)
        t += z('ConditionState = REALLYDAMAGED JETEXHAUST JETAFTERBURNER', m + '_D', feuer + rauch)
        t += z('ConditionState = RUBBLE JETEXHAUST JETAFTERBURNER', m + '_D', feuer + rauch)
    return f'  Draw = W3DModelDraw ModuleTag_01\n    OkToChangeModelColor = Yes\n{t}{extra}  End\n'


def ein(w):
    return f'  WeaponSet\n    Conditions = None\n    Weapon = PRIMARY {w}\n  End\n'


def zwei(a, b):
    return f'''  WeaponSet
    Conditions = None
    Weapon = PRIMARY {a}
    PreferredAgainst = PRIMARY INFANTRY
    AutoChooseSources = PRIMARY FROM_PLAYER FROM_SCRIPT FROM_AI
    Weapon = SECONDARY {b}
    PreferredAgainst = SECONDARY VEHICLE STRUCTURE
    AutoChooseSources = SECONDARY FROM_PLAYER FROM_SCRIPT FROM_AI
  End
'''


def grund(ini, v, vorlage, e, bildtext, waffen, werte, masse):
    """Kopie eines chinesischen Flugzeugs mit eigenem Bild, eigenen Waffen und Werten."""
    alt = v + vorlage
    t = original(ini, 'Object', alt)
    t = re.sub(r'^  +Draw\b.*?^  End[ \t]*\n', '', t, count=1, flags=re.S | re.M | re.I)
    if re.search(r'^ +Draw\b', t, re.M):
        fehler(f'{alt}: zweites Draw-Modul')
    t = re.sub(r'^  WeaponSet\b.*?^  End[ \t]*\n', '', t, flags=re.S | re.M)
    t = re.sub(r'^  UpgradeCameo\d[^\n]*\n', '', t, flags=re.M)
    t = ersetze(t, rf'^Object[ \t]+{alt}\b', f'Object {v}JudgementChina{e}')
    s = f'JCASymbol{e}{"" if e in SPEZIAL.values() else F[v]}'
    t = feld(feld(t, 'SelectPortrait', s), 'ButtonImage', s)
    t = ersetze(t, r'^(  DisplayName[^\n]*\n)', lambda m: f'{bildtext}  DisplayName = OBJECT:JudgementChina{e}{"" if e in SPEZIAL.values() else F[v]}\n')
    t = ersetze(t, r'^(  Side\b[^\n]*\n)', lambda m: m[1] + waffen)
    t = ersetze(t, r'^    Object\s*=[^\n]*', f'    Object = {v}ChinaAirfield', hoechstens=1)
    kosten, leben, zeit = werte
    t = feld(feld(feld(feld(t, 'BuildCost', kosten), 'BuildTime', f'{zeit}.0'), 'MaxHealth', f'{leben}.0'), 'InitialHealth', f'{leben}.0')
    t = re.sub(r'^  Geometry\w*\s*=[^\n]*\n', '', t, flags=re.M)
    x, y, h = masse
    return ersetze(t, r'^End\b', f'  Geometry = BOX\n  GeometryIsSmall = Yes\n  GeometryMajorRadius = {x}\n  GeometryMinorRadius = {y}\n'
                                 f'  GeometryHeight = {h}\nEnd')


def jet(ini, v, e, waffen, loco, ton, abgas, dreh=False, masse=('14.0', '7.0', '6.0'), werte=None, wname='WeaponLaunchBone', leiste='ChinaJetMIGCommandSet'):
    m = modellname(v, e)
    w = f'      {wname} = PRIMARY WeaponA\n'
    t = grund(ini, v, 'ChinaJetMIG', e, zeichnung(m, dreh, abgas, w), waffen, werte or WERTE[e][F[v]], masse)
    t = ohne_modul(t, r'WeaponSetUpgrade')
    t = feld(feld(t, 'CommandSet', leiste), 'SoundAmbient', ton)
    t = re.sub(r'^ +(OCL(?:OnGroundDeath|InitialDeath|Secondary|HitGround))\s*=[^\n]*\n', '', t, flags=re.M)
    t = feld(t, 'OCLFinalBlowUp', f'OCL_JudgementChinaWrack{m}')
    t = ersetze(t, r'^(  Locomotor\s*=\s*SET_NORMAL)[^\n]*', rf'\1 {loco}')
    return ersetze(t, r'^(  DisplayName)', r'  UpgradeCameo1 = Upgrade_ChinaAircraftArmor' + '\n' + r'\1')


#  Rotorflugzeuge: Verhalten des schwebenden Kampfhubschraubers, Absturz des Helix mit eigenem Wrack
def schweber(ini, v, e, waffen, loco, ton, masse, werte, slots, bones, zusatz='', absturz=True, sprache='Helix'):
    m = modellname(v, e)
    extra = f'    ConditionState = RUBBLE SPECIAL_DAMAGED\n      Model = {m}_D\n      HideSubObject = Rotor01\n    End\n' if absturz else ''
    t = grund(ini, v, 'ChinaVehicleHelix', e, zeichnung(m, True, (), bones, extra), waffen, werte, masse)
    ab = modul(t, 'HelicopterSlowDeathBehavior')[0]
    t = re.sub(r'^  Behavior\s*=.*?^  End[ \t]*\n', lambda q: q[0] if re.search(r'PhysicsBehavior|TransitionDamageFX|FlammableUpdate', q[0]) else '', t, flags=re.S | re.M)
    if absturz:
        ab = feld(feld(ab, 'BladeBoneName', 'Rotor01'), 'AttachParticleBone', 'Smoke01')
        ab = feld(feld(ab, 'FinalRubbleObject', f'JudgementChinaWrack{m}'), 'BladeObjectName', 'HelixBlades')
        ab = ersetze(ab, r'^ +OCLFinalBlowUp[^\n]*\n', '')
        tod = '  Behavior = FXListDie ModuleTag_05\n    DeathFX = FX_HelicopterStartDeath\n  End\n' + ab
    else:
        tod = '  Behavior = InstantDeathBehavior ModuleTag_05\n    DeathTypes = ALL\n    FX = FX_JetDeathExplosion\n  End\n'
    turm = f'    Turret\n      TurretTurnRate = 0\n      TurretPitchRate = 0\n      ControlledWeaponSlots = {slots}\n    End\n' if slots else ''
    ai = f'''  Behavior = JetAIUpdate ModuleTag_07
    MinHeight = 5
    NeedsRunway = No
    KeepsParkingSpaceWhenAirborne = No
    AutoAcquireEnemiesWhenIdle = {'Yes' if waffen else 'No'}
{turm}  End
'''
    t = ersetze(t, r'^  Locomotor\s*=\s*SET_NORMAL[^\n]*\n', tod + ai + f'  Locomotor = SET_NORMAL {loco}\n')
    kind = 'PRELOAD CAN_CAST_REFLECTIONS SELECTABLE VEHICLE AIRCRAFT SCORE PRODUCED_AT_HELIPAD' + (' CAN_ATTACK' if waffen else '')
    t = feld(feld(feld(t, 'KindOf', kind), 'CommandSet', 'GenericCommandSet'), 'SoundAmbient', ton)
    t = re.sub(r'^  Sound(?:Enter|Exit)\b[^\n]*\n', '', t, flags=re.M)
    t = re.sub(r'^    VoiceUnload\b[^\n]*\n', '', t, flags=re.M)
    t = feld(t, 'Armor', 'ComancheArmor')
    zusatz += '''  Behavior = MaxHealthUpgrade ModuleTag_60
    TriggeredBy = Upgrade_ChinaAircraftArmor
    AddMaxHealth = 40.0
    ChangeType = ADD_CURRENT_HEALTH_TOO
  End
'''
    t = ersetze(t, r'^(  DisplayName)', r'  UpgradeCameo1 = Upgrade_ChinaAircraftArmor' + '\n' + r'\1')
    return ersetze(t, r'^(  Geometry\s*=)', lambda q: zusatz + q[1])


def aura(radius, prozent, besser, nr):
    return f'''  Behavior = PropagandaTowerBehavior ModuleTag_{nr}
    Radius = {radius}
    DelayBetweenUpdates = 2000
    HealPercentEachSecond = {prozent}%
    PulseFX = FX_HelixPropagandaTowerPropagandaPulse
    UpgradeRequired = Upgrade_ChinaSubliminalMessaging
    UpgradedHealPercentEachSecond = {besser}%
    UpgradedPulseFX = FX_HelixPropagandaTowerSubliminalPulse
  End
'''


def sturmheli(ini, v):
    """Z-18: fliegt wie der Helix, acht Mann schießen durch die offenen Türen."""
    m = modellname(v, 'Sturmheli')
    bones = '      WeaponFireFXBone = PRIMARY WeaponA\n'
    t = grund(ini, v, 'ChinaVehicleHelix', 'Sturmheli', zeichnung(m, True, (), bones, f'    ConditionState = RUBBLE SPECIAL_DAMAGED\n      Model = {m}_D\n      HideSubObject = Rotor01\n    End\n'),
              ein('JudgementChinaHeliKanone'), (2000, 420, 22), ('20.0', '7.0', '14.0'))
    t = ohne_modul(t, r'TriggeredBy|SpecialAbility|SpecialPower|ProductionUpdate')
    t = feld(feld(feld(feld(t, 'PassengersAllowedToFire', 'Yes'), 'Slots', 8), 'BladeBoneName', 'Rotor01'), 'AttachParticleBone', 'Smoke01')
    t = ersetze(feld(t, 'FinalRubbleObject', f'JudgementChinaWrack{m}'), r'^ +OCLFinalBlowUp[^\n]*\n', '')
    return feld(t, 'CommandSet', 'JudgementChinaSturmheliCommandSet')


TARNUNG = '''  Behavior = StealthUpdate ModuleTag_61
    StealthDelay = 1500
    StealthForbiddenConditions = FIRING_PRIMARY
    FriendlyOpacityMin = 50.0%
    FriendlyOpacityMax = 100.0%
    InnateStealth = Yes
    OrderIdleEnemiesToAttackMeUponReveal = Yes
  End
'''


def einheiten(ini, v):
    f = F[v]
    w = 'JudgementChina'
    aus = [jet(ini, v, 'Jaeger', ein(f'{w}Jagdrakete{f}'), w + 'JaegerLocomotor', 'RaptorAmbientLoop', ('Engine01',), masse=('16.0', '7.0', '6.0')),
           # Der Doppeldecker und zwei der Drohnen haben Luftschrauben, die übrigen Strahltriebwerke
           jet(ini, v, 'Bomber', ein(f'{w}Bomben{f}'), w + {'I': 'DoppeldeckerLocomotor', 'N': 'UeberschallLocomotor'}.get(f, 'BomberLocomotor'),
               {'I': 'CivPropPlaneAmbientLoop', 'C': 'B52AmbientLoop'}.get(f, 'AuroraBomberAmbientLoop'), () if f == 'I' else ('Engine01', 'Engine02'),
               dreh=f == 'I', masse=('15.0', '8.0', '8.0')),
           jet(ini, v, 'Drohne', ein(f'{w}Drohnenrakete{f}'), w + 'DrohneLocomotor', 'CivPropPlaneAmbientLoop' if f in 'CI' else 'StealthFighterAmbientLoop', (),
               dreh=f in 'CI', masse=('9.0', '8.0', '5.0')),
           schweber(ini, v, 'Heli', zwei(w + 'HeliKanone', f'{w}Heliraketen{f}'), w + 'HeliLocomotor', 'ComancheAmbientLoop', ('15.0', '4.0', '10.0'),
                    WERTE['Heli'][f], 'PRIMARY SECONDARY', '      WeaponFireFXBone = PRIMARY WeaponB\n      WeaponLaunchBone = SECONDARY WeaponA\n')]
    geraet = {'C': aura('130.0', 2, 3, 62), 'I': '', 'N': '', 'P': '''  Behavior = AutoHealBehavior ModuleTag_62
    HealingAmount = 8
    HealingDelay = 1000
    Radius = 110.0
    KindOf = VEHICLE
    ForbiddenKindOf = AIRCRAFT
    StartsActive = Yes
    SkipSelfForHealing = Yes
  End
'''}[f]
    bewaffnet = {'I': ein(w + 'KopterGatling'), 'N': ein(w + 'KopterKapsel')}.get(f, '')
    aus.append(schweber(ini, v, 'Kopter', bewaffnet, w + 'KopterLocomotor', 'JudgementChinaKopterSummen', ('6.0', '6.0', '5.0'), WERTE['Kopter'][f],
                        'PRIMARY' if bewaffnet else '', '      WeaponFireFXBone = PRIMARY WeaponA\n      WeaponLaunchBone = PRIMARY WeaponA\n' if bewaffnet else '',
                        geraet, absturz=False))
    if f == 'C':
        aus.append(schweber(ini, v, 'Luftschiff', ein(w + 'LuftschiffGatling').replace('  End\n', f'    Weapon = SECONDARY {w}LuftschiffFlak\n  End\n'),
                            w + 'LuftschiffLocomotor', 'C130AmbientLoop', ('26.0', '8.0', '16.0'), (2200, 800, 28), 'PRIMARY SECONDARY',
                            '      WeaponFireFXBone = PRIMARY WeaponA\n      WeaponFireFXBone = SECONDARY WeaponA\n', aura('220.0', 2, 4, 62), absturz=False)
                   .replace('CAN_ATTACK', 'CAN_ATTACK HUGE_VEHICLE'))
    elif f == 'P':
        aus.append(jet(ini, v, 'Kanonenflugzeug', ein(w + 'Fliegerkanone'), w + 'BomberLocomotor', 'C130AmbientLoop', ('Engine01', 'Engine02'),
                       masse=('16.0', '8.0', '10.0'), werte=(2600, 520, 28), wname='WeaponLaunchBone')
                   .replace('      WeaponLaunchBone = PRIMARY WeaponA\n', '      WeaponLaunchBone = PRIMARY WeaponA\n      WeaponFireFXBone = PRIMARY WeaponA\n'))
    elif f == 'I':
        aus.append(sturmheli(ini, v))
    else:
        t = jet(ini, v, 'Nurfluegler', ein(w + 'Sonnenbombe'), w + 'NurflueglerLocomotor', 'StealthFighterAmbientLoop', ('Engine01',),
                masse=('14.0', '12.0', '6.0'), werte=(3500, 260, 35))
        aus.append(ersetze(t, r'^(  Geometry\s*=)', lambda q: TARNUNG + q[1]))
    return '\n'.join(aus)


def wrack(m):
    return f'''Object JudgementChinaWrack{m}
  Draw = W3DModelDraw ModuleTag_01
    DefaultConditionState
      Model = {m}_D
    End
  End
  EditorSorting = DEBRIS
  KindOf = NO_COLLIDE HULK
  Behavior = PhysicsBehavior ModuleTag_03
    Mass = 2.0
    AllowBouncing = No
    KillWhenRestingOnGround = Yes
  End
  Behavior = LifetimeUpdate ModuleTag_04
    MinLifetime = 1500
    MaxLifetime = 1600
  End
  Behavior = SlowDeathBehavior ModuleTag_05
    SinkDelay = 1500
    SinkRate = 2
    DestructionDelay = 8000
  End
End
'''


def geschosse(ini):
    aus = ''
    for name, m, loco in (('Rakete', 'JCAPFEI', 'JudgementChinaRaketeLocomotor'), ('MarschflugkoerperC', 'JCAMARSC', 'JudgementChinaMarschLocomotor'),
                          ('MarschflugkoerperP', 'JCAMARSP', 'JudgementChinaMarschLocomotor')):
        t = original(ini, 'Object', 'NapalmMissile')
        t = ersetze(t, r'^Object[^\n]*', f'Object JudgementChina{name}')
        t = feld(feld(t, 'Model', m), 'DisplayName', 'OBJECT:Missile')
        aus += ersetze(t, r'^(  Locomotor\s*=\s*SET_NORMAL)[^\n]*', rf'\1 {loco}') + '\n'
    for name, m in (('Bombe', 'JCABOMBI'), ('Atombombe', 'JCABOMBN'), ('Kapsel', 'JCAKAPS')):
        aus += f'''Object JudgementChina{name}
  Draw = W3DModelDraw ModuleTag_01
    DefaultConditionState
      Model = {m}
    End
  End
  EditorSorting = SYSTEM
  ArmorSet
    Conditions = None
    Armor = ProjectileArmor
    DamageFX = None
  End
  VisionRange = 0.0
  KindOf = PROJECTILE
  Body = ActiveBody ModuleTag_02
    MaxHealth = 100.0
    InitialHealth = 100.0
  End
  Behavior = DestroyDie ModuleTag_03
  End
  Behavior = PhysicsBehavior ModuleTag_04
    Mass = 5.0
  End
  Behavior = DumbProjectileBehavior ModuleTag_05
    DetonateCallsKill = Yes
    FirstHeight = 0
    SecondHeight = -10
    FirstPercentIndent = 45%
    SecondPercentIndent = 85%
  End
  Geometry = Sphere
  GeometryIsSmall = Yes
  GeometryMajorRadius = 1.5
  Shadow = SHADOW_VOLUME
End

'''
    return aus


def waffen():
    w = 'JudgementChina'
    flieger = dict(DeathType='EXPLODED', RadiusDamageAffects=ALLE + ' NOT_SIMILAR', ProjectileCollidesWith='STRUCTURES',
                   AutoReloadsClip='RETURN_TO_BASE', ShowsAmmoPips='Yes')
    rauch = dict(ProjectileExhaust='MissileExhaust', VeterancyProjectileExhaust='HEROIC HeroicMissileExhaust', FireFX='None')
    boden = dict(AntiAirborneVehicle='No', AntiAirborneInfantry='No')
    aus = ''
    # Jäger: Luftkampf und Boden; P härter, I viele kleine, N mit Strahlung
    for f, d, r2, n, z, extra in (('C', 50, 15, 4, 220, {}), ('P', 70, 12, 4, 260, {}), ('I', 28, 25, 8, 130, {}),
                                  ('N', 50, 20, 4, 220, {'ProjectileDetonationOCL': 'OCL_RadiationFieldSmall'})):
        aus += waffe(f'{w}Jagdrakete{f}', PrimaryDamage=f'{d}.0', PrimaryDamageRadius='5.0', SecondaryDamage=f'{d // 4}.0', SecondaryDamageRadius=f'{r2}.0',
                     AttackRange='320.0', MinimumAttackRange='80.0', AcceptableAimDelta='30', DamageType='JET_MISSILES', WeaponSpeed='900',
                     ProjectileObject=w + 'Rakete', FireSound='StealthJetMissileWeapon', ProjectileDetonationFX='WeaponFX_JetMissileDetonation',
                     DelayBetweenShots=z, ClipSize=n, ClipReloadTime=8000, AntiAirborneVehicle='Yes', AntiAirborneInfantry='No', **flieger, **rauch, **extra)
    # Bomber: C und P Marschflugkörper aus der Ferne, I Napalmteppich, N eine Atombombe
    for f, d, r, d2, r2 in (('C', 170, 15, 60, 40), ('P', 280, 8, 40, 20)):
        aus += waffe(f'{w}Bomben{f}', PrimaryDamage=f'{d}.0', PrimaryDamageRadius=f'{r}.0', SecondaryDamage=f'{d2}.0', SecondaryDamageRadius=f'{r2}.0',
                     AttackRange='380.0', MinimumAttackRange='120.0', AcceptableAimDelta='30', DamageType='EXPLOSION', WeaponSpeed='600',
                     ProjectileObject=f'{w}Marschflugkoerper{f}', FireSound='TomahawkWeapon', ProjectileDetonationFX='WeaponFX_TomahawkMissileDetonation',
                     DelayBetweenShots=450, ClipSize=4, ClipReloadTime=11000, **boden, **flieger, **rauch)
    bomben = dict(AcceptableAimDelta='40', WeaponSpeed='130', FireFX='None', **boden, **flieger)
    aus += waffe(w + 'BombenI', PrimaryDamage='90.0', PrimaryDamageRadius='22.0', SecondaryDamage='40.0', SecondaryDamageRadius='42.0', ScatterRadius='18.0',
                 AttackRange='130.0', DamageType='EXPLOSION', ProjectileObject=w + 'Bombe', ProjectileDetonationFX='WeaponFX_NapalmMissileDetonation',
                 ProjectileDetonationOCL='OCL_FireFieldSmall', DelayBetweenShots=160, ClipSize=8, ClipReloadTime=10000, **bomben)
    aus += waffe(w + 'BombenN', PrimaryDamage='450.0', PrimaryDamageRadius='45.0', SecondaryDamage='120.0', SecondaryDamageRadius='75.0', AttackRange='110.0',
                 DamageType='EXPLOSION', ProjectileObject=w + 'Atombombe', ProjectileDetonationFX='WeaponFX_NukeCannon',
                 ProjectileDetonationOCL='OCL_RadiationFieldMedium', DelayBetweenShots=300, ClipSize=1, ClipReloadTime=12000, **bomben)
    aus += waffe(w + 'Sonnenbombe', PrimaryDamage='900.0', PrimaryDamageRadius='60.0', SecondaryDamage='250.0', SecondaryDamageRadius='110.0', AttackRange='110.0',
                 DamageType='EXPLOSION', ProjectileObject=w + 'Atombombe', ProjectileDetonationFX='WeaponFX_NukeCannon',
                 ProjectileDetonationOCL='OCL_RadiationFieldLarge', DelayBetweenShots=300, ClipSize=1, ClipReloadTime=20000, **bomben)
    # Drohne: billig, langsam, wenige Lenkraketen gegen Fahrzeuge
    for f, d, r2, n, z, extra in (('C', 55, 12, 4, 500, {}), ('P', 85, 10, 4, 600, {}), ('I', 26, 25, 10, 160, {}),
                                  ('N', 45, 20, 4, 500, {'ProjectileDetonationOCL': 'OCL_RadiationFieldSmall'})):
        aus += waffe(f'{w}Drohnenrakete{f}', PrimaryDamage=f'{d}.0', PrimaryDamageRadius='5.0', SecondaryDamage=f'{d // 4}.0', SecondaryDamageRadius=f'{r2}.0',
                     ScatterRadiusVsInfantry='8.0', AttackRange='240.0', MinimumAttackRange='40.0', AcceptableAimDelta='45', DamageType='JET_MISSILES',
                     WeaponSpeed='700', ProjectileObject=w + 'Rakete', FireSound='ComancheMissileWeapon', ProjectileDetonationFX='WeaponFX_ComancheAntiTankMissileDetonation',
                     DelayBetweenShots=z, ClipSize=n, ClipReloadTime=7000, **boden, **flieger, **rauch, **extra)
    # Z-10
    mg = dict(PrimaryDamageRadius='0.0', DeathType='NORMAL', WeaponSpeed='999999.0', ProjectileObject='NONE', RadiusDamageAffects=ALLE, ClipSize='0', ClipReloadTime='0')
    aus += waffe(w + 'HeliKanone', PrimaryDamage='7.0', AttackRange='190.0', DamageType='COMANCHE_VULCAN', FireFX='WeaponFX_Comanche20mmCannonFire',
                 VeterancyFireFX='HEROIC WeaponFX_HeroicComanche20mmCannonFire', FireSound='HelixWeaponMachineGun', DelayBetweenShots=110,
                 AntiAirborneVehicle='No', AntiAirborneInfantry='Yes', **mg)
    luft = dict(DeathType='EXPLODED', RadiusDamageAffects=ALLE, ProjectileCollidesWith='STRUCTURES', AutoReloadsClip='Yes', ShowsAmmoPips='Yes')
    for f, d, r2, n, z, art, extra in (('C', 50, 20, 4, 450, 'JET_MISSILES', {}), ('P', 80, 12, 4, 500, 'JET_MISSILES', {}),
                                       ('I', 26, 30, 12, 150, 'EXPLOSION', {'ScatterRadius': '14.0'}),
                                       ('N', 45, 25, 4, 450, 'JET_MISSILES', {'ProjectileDetonationOCL': 'OCL_RadiationFieldSmall'})):
        aus += waffe(f'{w}Heliraketen{f}', PrimaryDamage=f'{d}.0', PrimaryDamageRadius='5.0', SecondaryDamage=f'{d // 3}.0', SecondaryDamageRadius=f'{r2}.0',
                     AttackRange='200.0', DamageType=art, WeaponSpeed='800', ProjectileObject=w + 'Rakete', FireSound='ComancheMissileWeapon',
                     ProjectileDetonationFX='WeaponFX_ComancheAntiTankMissileDetonation', DelayBetweenShots=z, ClipSize=n, ClipReloadTime=11000,
                     AutoReloadWhenIdle=11100, **boden, **luft, **rauch, **extra)
    # Kopter
    gatling = dict(PrimaryDamageRadius='0.0', DamageType='Gattling', DeathType='NORMAL', WeaponSpeed='999999.0', ProjectileObject='NONE', RadiusDamageAffects=ALLE,
                   ClipSize='0', ClipReloadTime='0', FireFX='WeaponFX_GattlingTankMachineGunFire', VeterancyFireFX='HEROIC WeaponFX_GattlingTankMachineGunFireWithRedTracers',
                   FireSound='GattlingTankWeapon')
    aus += waffe(w + 'KopterGatling', PrimaryDamage='6.0', AttackRange='140.0', DelayBetweenShots=180, AntiAirborneVehicle='No', AntiAirborneInfantry='Yes', **gatling)
    aus += waffe(w + 'KopterKapsel', PrimaryDamage='30.0', PrimaryDamageRadius='10.0', SecondaryDamage='10.0', SecondaryDamageRadius='25.0', AttackRange='70.0',
                 AcceptableAimDelta='180', DamageType='RADIATION', DeathType='EXPLODED', WeaponSpeed='120', ProjectileObject=w + 'Kapsel', FireFX='None',
                 ProjectileDetonationFX='Neutron_WeaponFX_Mine', ProjectileDetonationOCL='OCL_RadiationFieldSmall', RadiusDamageAffects=ALLE + ' NOT_SIMILAR',
                 DelayBetweenShots=4000, ClipSize='0', ClipReloadTime='0', ProjectileCollidesWith='STRUCTURES', **boden)
    # Luftschiff: Gatling gegen Boden, Flak gegen Flugzeuge
    aus += waffe(w + 'LuftschiffGatling', PrimaryDamage='14.0', AttackRange='200.0', DelayBetweenShots=130, AntiAirborneVehicle='No', AntiAirborneInfantry='No', **gatling)
    aus += waffe(w + 'LuftschiffFlak', PrimaryDamage='10.0', AttackRange='300.0', DelayBetweenShots=130, AntiGround='No', AntiAirborneVehicle='Yes', AntiAirborneInfantry='Yes', **gatling)
    # Kanonenflugzeug: acht schwere Panzergranaten im Anflug
    aus += waffe(w + 'Fliegerkanone', PrimaryDamage='130.0', PrimaryDamageRadius='8.0', SecondaryDamage='40.0', SecondaryDamageRadius='22.0', AttackRange='330.0',
                 MinimumAttackRange='60.0', AcceptableAimDelta='15', DamageType='ARMOR_PIERCING', DeathType='EXPLODED', WeaponSpeed='600',
                 ProjectileObject='OverlordTankShell', FireFX='WeaponFX_GenericTankGunNoTracer', VeterancyFireFX='HEROIC WeaponFX_HeroicGenericTankGunNoTracer',
                 ProjectileDetonationFX='WeaponFX_GenericTankShellDetonation', FireSound='OverlordTankWeapon', RadiusDamageAffects=ALLE + ' NOT_SIMILAR',
                 DelayBetweenShots=280, ClipSize=8, ClipReloadTime=11000, AutoReloadsClip='RETURN_TO_BASE', ShowsAmmoPips='Yes', ProjectileCollidesWith='STRUCTURES', **boden)
    return aus


def locomotoren(ini):
    def kopie(alt, neu, **werte):
        t = ersetze(original(ini, 'Locomotor', alt), rf'^Locomotor[ \t]+{alt}', f'Locomotor {neu}')
        for k, w in werte.items():
            t = feld(t, k, w)
        return t + '\n'
    w = 'JudgementChina'
    return (kopie('MIGLocomotor', w + 'JaegerLocomotor', Speed=170, SpeedDamaged=150, TurnRate=140)
            + kopie('MIGLocomotor', w + 'BomberLocomotor', Speed=105, SpeedDamaged=85, TurnRate=65, TurnRateDamaged=50, Acceleration=70, MinTurnSpeed=90, CirclingRadius=130)
            + kopie('MIGLocomotor', w + 'DoppeldeckerLocomotor', Speed=70, SpeedDamaged=60, TurnRate=110, TurnRateDamaged=90, Acceleration=60, MinSpeed=40, MinTurnSpeed=50, CirclingRadius=70, PreferredHeight=70)
            + kopie('MIGLocomotor', w + 'UeberschallLocomotor', Speed=200, SpeedDamaged=160, TurnRate=60, TurnRateDamaged=50, Acceleration=120, MinTurnSpeed=120, CirclingRadius=150)
            + kopie('MIGLocomotor', w + 'NurflueglerLocomotor', Speed=125, SpeedDamaged=100, TurnRate=80, TurnRateDamaged=60, Acceleration=80, MinTurnSpeed=100, CirclingRadius=120)
            + kopie('MIGLocomotor', w + 'DrohneLocomotor', Speed=85, SpeedDamaged=70, TurnRate=90, TurnRateDamaged=70, Acceleration=60, MinSpeed=45, MinTurnSpeed=60, CirclingRadius=80)
            + kopie('HelixLocomotor', w + 'HeliLocomotor', Speed=110, SpeedDamaged=90, TurnRate=170, TurnRateDamaged=140, Braking=200)
            + kopie('HelixLocomotor', w + 'KopterLocomotor', Speed=85, SpeedDamaged=70, TurnRate=220, TurnRateDamaged=180, Braking=150, PreferredHeight=50)
            + kopie('HelixLocomotor', w + 'LuftschiffLocomotor', Speed=38, SpeedDamaged=30, TurnRate=45, TurnRateDamaged=35, Acceleration=20, AccelerationDamaged=15, Braking=30,
                    ForwardVelocityPitchFactor=0, LateralVelocityRollFactor='0.02')
            + kopie('NapalmMissileLocomotor', w + 'RaketeLocomotor', Speed=420, Acceleration=1100)
            + kopie('NapalmMissileLocomotor', w + 'MarschLocomotor', Speed=260, Acceleration=500))


def build_files(ini, dateien=None):
    objekte = [geschosse(ini)]
    knoepfe = bilder = ocl = ''
    modelle = []
    for v in GENERAELE:
        objekte.append(einheiten(ini, v))
        for e in flugzeuge(v):
            modelle += [] if e == 'Kopter' else [modellname(v, e)]
            sym = e + ('' if e in SPEZIAL.values() else F[v])
            txt = e + (F[v] if e in ARTEN else '')
            tip = txt
            knoepfe += block('CommandButton', f'{v}Command_JudgementBaueChina{e}', Command='UNIT_BUILD', Object=f'{v}JudgementChina{e}',
                             TextLabel=f'CONTROLBAR:JudgementChina{txt}', ButtonImage=f'JCASymbol{sym}', ButtonBorderType='BUILD',
                             DescriptLabel=f'CONTROLBAR:ToolTipJudgementChina{tip}')
    # Reihenfolge der Felder wie SYMBOLE in scripts/models/china/aus_luft.py
    for i, s in enumerate([e + f for f in 'CPIN' for e in ARTEN] + [SPEZIAL[v] for v in GENERAELE]):
        bilder += bild(f'JCASymbol{s}', 'JCASYMB.tga', i % 8 * 256, i // 8 * 256, 256, 204, 2048, 1024)
    for m in modelle:
        objekte.append(wrack(m))
        ocl += (f'ObjectCreationList OCL_JudgementChinaWrack{m}\n  CreateObject\n    ObjectNames = JudgementChinaWrack{m}\n    Offset = X:0.0 Y:0.0 Z:0.0\n'
                '    Count = 1\n    Disposition = SEND_IT_FLYING INHERIT_VELOCITY RANDOM_FORCE\n    DispositionIntensity = 0.4\n    MinForcePitch = 0.0\n'
                '    MaxForcePitch = 10.0\n  End\nEnd\n\n')
    summen = re.sub(r'^AudioEvent[ \t]+\S+', 'AudioEvent JudgementChinaKopterSummen', original(ini, 'AudioEvent', 'CivPropPlaneAmbientLoop')) + '\n'
    leisten = ('CommandSet JudgementChinaSturmheliCommandSet\n' + ''.join(f'  {i} = Command_TransportExit\n' for i in range(1, 9))
               + '  11 = Command_AttackMove\n  12 = Command_Evacuate\n  13 = Command_Guard\n  14 = Command_Stop\nEnd\n')
    k = '; Chinas Luftwaffe, erzeugt von GameData/Judgement/china_luft.py\n\n'
    n = '\\JudgementChinaLuft.ini'
    return {P + a + n: k + t for a, t in (('Object', '\n'.join(objekte)), ('Weapon', waffen()), ('Locomotor', locomotoren(ini)), ('CommandButton', knoepfe),
                                          ('CommandSet', leisten), ('ObjectCreationList', ocl), ('SoundEffects', summen), ('MappedImages\\HandCreated', bilder))}
