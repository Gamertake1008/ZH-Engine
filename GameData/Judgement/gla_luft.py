"""GLA-Luftwaffe: Flugplatz, Jäger, Bomber, Kamikaze-Drohne und Hubschrauber für die GLA und ihre drei Generäle.

build_files(ini) -> {Pfad in der .big: Text}; ini sind die Original-INIs aus INIZH.big (Name -> Text).
Modelle, Texturen und Knopfbilder (JGG...) stehen in GlaLuftwaffeZH.big, gebaut von scripts/models/gla_luft/ausgabe.py.
Texte: Texte/GlaLuft.txt, Knopf beim Arbeiter: Ableitungen/GlaLuft.txt, Computergegner: gla_luft_ki.py.
"""
import re

#         Vorsilbe, Side, Modell des Flugplatzes, Feld im Symbolbild
GENERAELE = (('', 'GLA', 'JGGFLUG', 0), ('Chem_', 'GLAToxinGeneral', 'JGGFLUGT', 1),
             ('Slth_', 'GLAStealthGeneral', 'JGGFLUGS', 2), ('Demo_', 'GLADemolitionGeneral', 'JGGFLUGD', 3))
EINHEITEN = ('Jaeger', 'Bomber', 'Drohne', 'Heli')


def original(ini, art, name):
    for text in ini.values():
        m = re.search(rf'^{art}[ \t]+{re.escape(name)}[ \t]*(?:;[^\n]*)?\n.*?^End\b', text, re.S | re.M | re.I)
        if m:
            return m.group(0)
    raise SystemExit(f'{art} {name} fehlt im Original')


def zustaende(grund):
    """Alle Mischungen aus Wetter, Tageszeit und Schaden; grund(bedingung, schaden, schnee, nacht) liefert den Text."""
    aus = []
    for schnee in (0, 1):
        for nacht in (0, 1):
            for schaden, name in enumerate(('', 'DAMAGED', 'REALLYDAMAGED')):
                b = ' '.join(x for x in ('NIGHT' if nacht else '', 'SNOW' if schnee else '', name) if x)
                aus.append(grund(b, schaden, schnee, nacht))
    return ''.join(aus)


def modell(name, schaden, schnee=0, nacht=0):
    e = ['', 'D', 'E'][schaden] + 'N' * nacht + 'S' * schnee
    return name + ('_' + e if e else '')


def flugplatz_bild(m):
    knochen = [f'Runway{r}{t}' for r in (1, 2) for t in ('Parking1', 'Parking2', 'Park1Han', 'Park2Han', 'Prep1', 'Prep2')]
    knochen += [f'Runway{t}{r}' for t in ('Start', 'End') for r in (1, 2)] + ['HeliPark01']
    rauch = ('', '      ParticleSysBone = Smoke01 SmolderingSmoke\n',
             '      ParticleSysBone = Smoke01 SmolderingSmoke\n      ParticleSysBone = Smoke02 SmolderingSmoke\n'
             '      ParticleSysBone = Smoke03 SmolderingSmoke\n')

    def fertig(b, schaden, schnee, nacht):
        return (f'    ConditionState = {b or "NONE"}{" RUBBLE" if schaden == 2 else ""}\n'
                f'      Model = {modell(m, schaden, schnee)}\n{rauch[schaden]}    End\n')

    def bau(b, schaden, schnee, nacht):
        return (f'    ConditionState = PARTIALLY_CONSTRUCTED ACTIVELY_BEING_CONSTRUCTED {b}\n'
                f'      Model = {modell(m, schaden, schnee)}\n      Flags = ADJUST_HEIGHT_BY_CONSTRUCTION_PERCENT\n    End\n')

    def weg(b, *_):
        return ''.join(f'    AliasConditionState = {z} {b}\n' for z in ('AWAITING_CONSTRUCTION', 'SOLD')
                       if z != 'AWAITING_CONSTRUCTION' or b)

    def licht(b, schaden, schnee, nacht):
        if not nacht:
            return ''
        return f'    ConditionState = {b}{" RUBBLE" if schaden == 2 else ""}\n      Model = {modell(m, schaden, 0, 1)}\n    End\n'
    ohne_licht = ''.join(zustaende(lambda b, s, sn, n: f'    AliasConditionState = {z} {b}\n' if n else '')
                         for z in ('PARTIALLY_CONSTRUCTED ACTIVELY_BEING_CONSTRUCTED', 'AWAITING_CONSTRUCTION', 'SOLD'))
    return ('  Draw = W3DModelDraw ModuleTag_01\n    OkToChangeModelColor = Yes\n'
            + ''.join(f'    ExtraPublicBone = {k}\n' for k in knochen)
            + zustaende(fertig) + zustaende(bau)
            + '    ConditionState = AWAITING_CONSTRUCTION\n      Model = NONE\n    End\n' + zustaende(weg) + '  End\n'
            # Zweites Modell nur mit den Lichtern: Fenster, Feuertonnen, Scheine am Boden.
            + '  Draw = W3DModelDraw ModuleTag_02\n    DefaultConditionState\n      Model = NONE\n    End\n'
            + zustaende(licht)
            + '    ConditionState = PARTIALLY_CONSTRUCTED ACTIVELY_BEING_CONSTRUCTED\n      Model = NONE\n    End\n'
            + ohne_licht + '  End\n')


def flugplatz(v, side, m, nr):
    tarn = '''  Behavior = StealthUpdate ModuleTag_40
    StealthDelay = 2500
    StealthForbiddenConditions = ATTACKING USING_ABILITY TAKING_DAMAGE
    InnateStealth = No
    OrderIdleEnemiesToAttackMeUponReveal = Yes
  End
  Behavior = StealthUpgrade ModuleTag_41
    TriggeredBy = Upgrade_GLACamoNetting
  End
''' if v == 'Slth_' else ''
    cameo = '  UpgradeCameo2 = Upgrade_GLACamoNetting\n' if v == 'Slth_' else ''
    return f'''Object {v}JudgementGlaFlugplatz
  SelectPortrait = JGGSymbolPlatz{nr}
  ButtonImage = JGGSymbolPlatz{nr}
  UpgradeCameo1 = Upgrade_GLAFortifiedStructure
{cameo}{flugplatz_bild(m)}  PlacementViewAngle = -45
  DisplayName = OBJECT:JudgementGlaFlugplatz
  Side = {side}
  EditorSorting = STRUCTURE
  Prerequisites
    Object = {v}GLAArmsDealer
  End
  BuildCost = 1200
  BuildTime = 30.0
  EnergyProduction = 0
  CommandSet = {v}JudgementGlaFlugplatzCommandSet
  VisionRange = 200.0
  ShroudClearingRange = 200
  ArmorSet
    Conditions = None
    Armor = StructureArmor
    DamageFX = StructureDamageFXNoShake
  End
  ArmorSet
    Conditions = PLAYER_UPGRADE
    Armor = GLAUpgradedStructureArmor
    DamageFX = StructureDamageFXNoShake
  End
  ExperienceValue = 150 150 150 150
  VoiceSelect = WarFactoryGLASelect
  SoundOnDamaged = BuildingDamagedStateLight
  SoundOnReallyDamaged = BuildingDestroy
  UnitSpecificSounds
    UnderConstruction = UnderConstructionLoop
  End
  RadarPriority = STRUCTURE
  KindOf = PRELOAD STRUCTURE SELECTABLE IMMOBILE SCORE CAPTURABLE FS_TECHNOLOGY MP_COUNT_FOR_VICTORY FS_FACTORY FS_AIRFIELD AUTO_RALLYPOINT
  Body = StructureBody ModuleTag_09
    MaxHealth = 1200.0
    InitialHealth = 1200.0
    SubdualDamageCap = 1400
    SubdualDamageHealRate = 500
    SubdualDamageHealAmount = 100
  End
  Behavior = ParkingPlaceBehavior ModuleTag_10
    HealAmountPerSecond = 8
    NumRows = 2
    NumCols = 2
    HasRunways = Yes
    ApproachHeight = 50
    ParkInHangars = No
  End
  Behavior = ProductionUpdate ModuleTag_11
    NumDoorAnimations = 4
    DoorOpeningTime = 1500
    DoorWaitOpenTime = 3000
    DoorCloseTime = 1500
    ConstructionCompleteDuration = 1000
  End
  Behavior = ArmorUpgrade ModuleTag_12
    TriggeredBy = Upgrade_GLAFortifiedStructure
  End
  Behavior = RebuildHoleExposeDie ModuleTag_13
    HoleName = {v}JudgementGlaFlugplatzLoch
    HoleMaxHealth = 500.0
  End
  Behavior = DestroyDie ModuleTag_14
  End
  Behavior = CreateObjectDie ModuleTag_15
    CreationList = OCL_LargeStructureDebris
  End
  Behavior = FXListDie ModuleTag_16
    DeathFX = FX_StructureMediumDeath
  End
  Behavior = FlammableUpdate ModuleTag_17
    AflameDuration = 5000
    AflameDamageAmount = 5
    AflameDamageDelay = 500
  End
  Behavior = TransitionDamageFX ModuleTag_18
    DamagedParticleSystem1 = Bone:None RandomBone:No PSys:StructureTransitionMediumSmoke
    ReallyDamagedParticleSystem1 = Bone:None RandomBone:No PSys:StructureTransitionMediumSmoke
    ReallyDamagedParticleSystem2 = Bone:None RandomBone:No PSys:StructureTransitionMediumExplosion
    ReallyDamagedParticleSystem3 = Bone:None RandomBone:No PSys:StructureTransitionMediumShockwave
  End
{tarn}  Geometry = BOX
  GeometryMajorRadius = 96.0
  GeometryMinorRadius = 78.0
  GeometryHeight = 25.0
  GeometryIsSmall = No
  Shadow = SHADOW_VOLUME
  BuildCompletion = PLACED_BY_PLAYER
End
'''


def loch(ini, v):
    """Das Loch zum Wiederaufbau: Kopie von GLAHole mit dem Arbeiter des Generals und Trümmern."""
    t = original(ini, 'Object', 'GLAHole')
    t = re.sub(r'^Object[ \t]+GLAHole', f'Object {v}JudgementGlaFlugplatzLoch', t)
    t, n = re.subn(r'\bGLAInfantryWorker\b', f'{v}GLAInfantryWorker', t)
    if n != 1:
        raise SystemExit('GLAHole: Arbeiter nicht gefunden')
    return t + '\n'


def flugzeug_bild(m, dreh, abgas, waffe, extra=''):
    """Bild eines Flugzeugs. dreh: Rotoren drehen sich; abgas: Knochen für den Nachbrenner."""
    def z(b, name, mehr=''):
        lauf = f'      Animation = {name}.{name}\n      AnimationMode = LOOP\n' if dreh else ''
        return f'    {b}\n      Model = {name}\n{lauf}{waffe}{mehr}    End\n'
    streif = '      ParticleSysBone = Wingtip01 JetContrail\n      ParticleSysBone = Wingtip02 JetContrail\n' if abgas else ''
    rauch = '      ParticleSysBone = Smoke01 SmokeSmallContinuous01\n' if not dreh else ''
    t = z('DefaultConditionState', m) + z('ConditionState = REALLYDAMAGED', m + '_D')
    t += z('ConditionState = RUBBLE', m + '_D')
    if abgas:
        feuer = f'      ParticleSysBone = {abgas} JetExhaust\n' + streif
        t += z('ConditionState = JETEXHAUST', m, streif) + z('ConditionState = JETEXHAUST JETAFTERBURNER', m, feuer)
        t += z('ConditionState = REALLYDAMAGED JETEXHAUST', m + '_D', streif + rauch)
        t += z('ConditionState = REALLYDAMAGED JETEXHAUST JETAFTERBURNER', m + '_D', feuer + rauch)
        t += z('ConditionState = RUBBLE JETEXHAUST JETAFTERBURNER', m + '_D', feuer)
    return f'  Draw = W3DModelDraw ModuleTag_01\n    OkToChangeModelColor = Yes\n{t}{extra}  End\n'


def kopf(v, side, name, nr, bild, text, sicht, waffen, ruestung, kosten, zeit, ep, stimme, ton, kommandos, kindof, leben, cameo=''):
    return f'''Object {v}JudgementGla{name}
  SelectPortrait = JGGSymbol{nr}
  ButtonImage = JGGSymbol{nr}
{cameo}{bild}  DisplayName = OBJECT:JudgementGla{text}
  EditorSorting = VEHICLE
  Side = {side}
  TransportSlotCount = 0
  VisionRange = {sicht}
  ShroudClearingRange = 300.0
  Prerequisites
    Object = {v}JudgementGlaFlugplatz
  End
{waffen}  ArmorSet
    Conditions = None
    Armor = {ruestung}
    DamageFX = None
  End
  BuildCost = {kosten}
  BuildTime = {zeit}
  ExperienceValue = {ep}
  ExperienceRequired = 0 100 200 400
  IsTrainable = Yes
  CrusherLevel = 1
  CrushableLevel = 2
  CommandSet = {kommandos}
  VoiceSelect = {stimme}VoiceSelect
  VoiceMove = {stimme}VoiceMove
  VoiceAttack = {stimme}VoiceAttack
  VoiceGuard = {stimme}VoiceMove
  SoundAmbient = {ton}
  SoundAmbientRubble = NoSound
  UnitSpecificSounds
    VoiceCreate = {stimme}VoiceCreate
    Afterburner = RaptorAfterburner
    VoiceGarrison = {stimme}VoiceMove
  End
  RadarPriority = UNIT
  KindOf = PRELOAD CAN_CAST_REFLECTIONS CAN_ATTACK SELECTABLE VEHICLE SCORE AIRCRAFT{kindof}
  Body = ActiveBody ModuleTag_02
    MaxHealth = {leben}
    InitialHealth = {leben}
  End
'''


def fuss(masse, x, y, h):
    return f'''  Behavior = PhysicsBehavior ModuleTag_05
    Mass = {masse}
  End
  Behavior = FlammableUpdate ModuleTag_08
    AflameDuration = 5000
    AflameDamageAmount = 3
    AflameDamageDelay = 500
  End
  Behavior = TransitionDamageFX ModuleTag_09
    ReallyDamagedParticleSystem1 = Bone:Smoke RandomBone:Yes PSys:SmokeSmallContinuous01
    ReallyDamagedFXList1 = Loc: X:0 Y:0 Z:0 FXList:FX_MIGDamageTransition
  End
  Geometry = BOX
  GeometryIsSmall = Yes
  GeometryMajorRadius = {x}
  GeometryMinorRadius = {y}
  GeometryHeight = {h}
  Shadow = SHADOW_VOLUME
  ShadowSizeX = 89
End
'''


RAKETEN_UPGRADE = '''  Behavior = WeaponBonusUpgrade ModuleTag_20
    TriggeredBy = Upgrade_GLAAPRockets
  End
'''


def jet_module(ocl, loco):
    return f'''  Behavior = JetSlowDeathBehavior ModuleTag_03
    FXOnGroundDeath = FX_JetOnGroundDeath
    OCLOnGroundDeath = {ocl}
    DestructionDelay = 99999999
    RollRate = 0.2
    RollRateDelta = 100%
    PitchRate = 0.0
    FallHowFast = 110.0%
    FXInitialDeath = FX_JetDeathInitial
    DelaySecondaryFromInitialDeath = 500
    FXSecondary = FX_JetDeathSecondary
    FXHitGround = FX_JetDeathHitGround
    DelayFinalBlowUpFromHitGround = 200
    FXFinalBlowUp = FX_JetDeathFinalBlowUp
    OCLFinalBlowUp = {ocl}
  End
  Behavior = JetAIUpdate ModuleTag_06
    OutOfAmmoDamagePerSecond = 10%
    TakeoffDistForMaxLift = 0%
    TakeoffPause = 500
    MinHeight = 5
    ReturnToBaseIdleTime = 10000
  End
  Locomotor = SET_NORMAL {loco}
  Locomotor = SET_TAXIING BasicJetTaxiLocomotor
'''


def einheiten(v, side):
    bombe = {'Chem_': 'Gift', 'Demo_': 'Stark'}.get(v, '')
    zuend = {'Chem_': 'Gift', 'Demo_': 'Stark'}.get(v, '')
    ein = lambda w: f'  WeaponSet\n    Conditions = None\n    Weapon = PRIMARY {w}\n  End\n'
    cameo = '  UpgradeCameo1 = Upgrade_GLAAPRockets\n'
    aus = kopf(v, side, 'Jaeger', 0, flugzeug_bild('JGGJET', False, 'Engine01', '      WeaponLaunchBone = PRIMARY WeaponA\n'),
               'Jaeger', '200.0', ein('JudgementGlaJaegerRakete'), 'AirplaneArmor', 1000, '12.0', '50 50 100 150',
               'RocketBuggy', 'MigAmbientLoop', 'JudgementGlaJaegerCommandSet', '', '130.0', cameo)
    aus += jet_module('OCL_JudgementGlaJaegerWrack', 'JudgementGlaJaegerLocomotor') + RAKETEN_UPGRADE + fuss('500.0', '14.0', '7.0', '6.0')
    aus += kopf(v, side, 'Bomber', 1, flugzeug_bild('JGGBOMB', True, '', '      WeaponLaunchBone = PRIMARY WeaponA\n'),
                'Bomber', '180.0', ein('JudgementGlaFassbomben' + bombe), 'AirplaneArmor', 1600, '20.0', '80 80 150 250',
                'BombTruck', 'C130AmbientLoop', 'JudgementGlaBomberCommandSet', '', '280.0')
    aus += jet_module('OCL_JudgementGlaBomberWrack', 'JudgementGlaBomberLocomotor') + fuss('500.0', '14.0', '8.0', '8.0')
    # Die Drohne stirbt durch ihre eigene Waffe (SUICIDED) und zündet dann die Sprengladung; abgeschossen verpufft sie.
    tarn = '''  Behavior = StealthUpdate ModuleTag_15
    StealthDelay = 2000
    StealthForbiddenConditions = ATTACKING
    FriendlyOpacityMin = 50.0%
    FriendlyOpacityMax = 100.0%
    InnateStealth = Yes
    OrderIdleEnemiesToAttackMeUponReveal = Yes
  End
''' if v == 'Slth_' else ''
    aus += kopf(v, side, 'Drohne', 2, flugzeug_bild('JGGDRONE', True, '', ''), 'Drohne', '150.0', ein('JudgementGlaDrohneZuenden'),
                'AirplaneArmor', 450, '7.0', '20 20 20 20', 'CombatCycle', 'JudgementGlaDrohneSummen', 'GenericCommandSet',
                ' PRODUCED_AT_HELIPAD', '60.0')
    aus += f'''  Behavior = InstantDeathBehavior ModuleTag_03
    DeathTypes = ALL -SUICIDED
    FX = FX_JetDeathExplosion
  End
  Behavior = InstantDeathBehavior ModuleTag_04
    DeathTypes = NONE +SUICIDED
  End
  Behavior = FireWeaponWhenDeadBehavior ModuleTag_10
    DeathWeapon = JudgementGlaDrohneSprengung{zuend}
    StartsActive = Yes
    DeathTypes = NONE +SUICIDED
  End
  Behavior = JetAIUpdate ModuleTag_06
    MinHeight = 5
    NeedsRunway = No
    KeepsParkingSpaceWhenAirborne = No
    AutoAcquireEnemiesWhenIdle = No
    AttackLocomotorType = SET_SUPERSONIC
    AttackLocomotorPersistTime = 500
    AttackLocomotorDistance = 190
  End
  Locomotor = SET_NORMAL JudgementGlaDrohneLocomotor
  Locomotor = SET_SUPERSONIC JudgementGlaDrohneSturzLocomotor
  Locomotor = SET_TAXIING BasicHelicopterTaxiLocomotor
{tarn}''' + fuss('20.0', '7.0', '6.0', '5.0')
    waffen = '''  WeaponSet
    Conditions = None
    Weapon = PRIMARY JudgementGlaHeliGewehr
    PreferredAgainst = PRIMARY INFANTRY
    AutoChooseSources = PRIMARY FROM_PLAYER FROM_SCRIPT FROM_AI
    Weapon = SECONDARY JudgementGlaHeliRaketen
    PreferredAgainst = SECONDARY VEHICLE STRUCTURE
    AutoChooseSources = SECONDARY FROM_PLAYER FROM_SCRIPT FROM_AI
  End
'''
    bild = flugzeug_bild('JGGHELI', True, '', '      WeaponFireFXBone = PRIMARY WeaponB\n      WeaponLaunchBone = SECONDARY WeaponA\n',
                         '    ConditionState = RUBBLE SPECIAL_DAMAGED\n      Model = JGGHELI_D\n      HideSubObject = Rotor01\n    End\n')
    aus += kopf(v, side, 'Heli', 3, bild, 'Heli', '200.0', waffen, 'ComancheArmor', 1300, '16.0', '50 50 100 200', 'Technical',
                'HelixAmbientLoop', 'GenericCommandSet', ' PRODUCED_AT_HELIPAD', '200.0', cameo)
    aus += '''  Behavior = FXListDie ModuleTag_03
    DeathFX = FX_ComancheStartDeath
  End
  Behavior = JetAIUpdate ModuleTag_06
    MinHeight = 5
    NeedsRunway = No
    KeepsParkingSpaceWhenAirborne = No
    AutoAcquireEnemiesWhenIdle = Yes
    Turret
      TurretTurnRate = 0
      TurretPitchRate = 0
      ControlledWeaponSlots = PRIMARY SECONDARY
    End
  End
  Locomotor = SET_NORMAL JudgementGlaHeliLocomotor
  Locomotor = SET_TAXIING BasicHelicopterTaxiLocomotor
  Behavior = HelicopterSlowDeathBehavior ModuleTag_07
    DestructionDelay = 99999999
    SpiralOrbitTurnRate = 140.0
    SpiralOrbitForwardSpeed = 350.0
    SpiralOrbitForwardSpeedDamping = .9999
    MaxBraking = 190
    SoundDeathLoop = HelixDamagedLoop
    MinSelfSpin = 100
    MaxSelfSpin = 300
    SelfSpinUpdateDelay = 100
    SelfSpinUpdateAmount = 10
    FallHowFast = 12.0%
    MinBladeFlyOffDelay = 1500
    MaxBladeFlyOffDelay = 1500
    AttachParticle = SootySmokeTrail
    AttachParticleBone = Rotor02
    BladeObjectName = ComancheBlades
    BladeBoneName = Rotor01
    FXBlade = FX_HelicopterBladeExplosion
    OCLBlade = OCL_HelicopterBladeExplosion
    FXHitGround = FX_HelicopterHitGround
    OCLHitGround = OCL_HelicopterHitGround
    FXFinalBlowUp = FX_GroundedHelicopterBlowUp
    OCLFinalBlowUp = OCL_GroundedHelicopterBlowUp
    DelayFromGroundToFinalDeath = 1500
    FinalRubbleObject = JudgementGlaHeliWrack
  End
''' + RAKETEN_UPGRADE + fuss('50.0', '17.0', '5.0', '12.0')
    return aus


def wrack(name, m):
    return f'''Object JudgementGla{name}Wrack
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


def fassbombe(name, m):
    """Fass: fällt im Bogen aus dem Bomber und überschlägt sich dabei."""
    return f'''Object JudgementGlaFass{name}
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
    TumbleRandomly = Yes
    FirstHeight = 0
    SecondHeight = -12
    FirstPercentIndent = 45%
    SecondPercentIndent = 85%
  End
  Geometry = Sphere
  GeometryIsSmall = Yes
  GeometryMajorRadius = 1.5
  Shadow = SHADOW_VOLUME
End
'''


def waffe(name, **felder):
    return f'Weapon {name}\n' + ''.join(f'  {k} = {w}\n' for k, w in felder.items()) + 'End\n\n'


def waffen():
    alle = 'ALLIES ENEMIES NEUTRALS'
    aus = waffe('JudgementGlaJaegerRakete', PrimaryDamage='32.0', PrimaryDamageRadius='5.0', ScatterRadiusVsInfantry='10.0',
                AttackRange='300.0', MinimumAttackRange='90.0', AcceptableAimDelta='30', DamageType='INFANTRY_MISSILE',
                DeathType='EXPLODED', WeaponSpeed='900', ProjectileObject='RaptorJetMissile', ProjectileExhaust='MissileExhaust',
                VeterancyProjectileExhaust='HEROIC HeroicMissileExhaust', FireFX='None', FireSound='RocketBuggyWeapon',
                ProjectileDetonationFX='WeaponFX_JetMissileDetonation', RadiusDamageAffects=alle + ' NOT_SIMILAR',
                DelayBetweenShots='220', ClipSize='4', ClipReloadTime='8000', AutoReloadsClip='RETURN_TO_BASE',
                ProjectileCollidesWith='STRUCTURES', AntiAirborneVehicle='Yes', AntiAirborneInfantry='No', ShowsAmmoPips='Yes',
                WeaponBonus='PLAYER_UPGRADE DAMAGE 125%')
    for name, d, r, d2, r2, art, fx, extra in (
            ('', '130.0', '22.0', '60.0', '42.0', 'JudgementGlaFass', 'FX_BarrelDeathExplosion', {}),
            ('Gift', '80.0', '20.0', '30.0', '40.0', 'JudgementGlaFassGift', 'WeaponFX_ToxinShellWeapon',
             {'ProjectileDetonationOCL': 'OCL_PoisonFieldSmall'}),
            ('Stark', '170.0', '26.0', '80.0', '50.0', 'JudgementGlaFass', 'WeaponFX_SuicideDynamitePackDetonation', {})):
        aus += waffe('JudgementGlaFassbomben' + name, PrimaryDamage=d, PrimaryDamageRadius=r, SecondaryDamage=d2,
                     SecondaryDamageRadius=r2, ScatterRadius='16.0', AttackRange='130.0', AcceptableAimDelta='40',
                     DamageType='EXPLOSION', DeathType='EXPLODED', WeaponSpeed='130', ProjectileObject=art, FireFX='None',
                     ProjectileDetonationFX=fx, RadiusDamageAffects=alle + ' NOT_SIMILAR', DelayBetweenShots='170', ClipSize='6',
                     ClipReloadTime='9000', AutoReloadsClip='RETURN_TO_BASE', ProjectileCollidesWith='STRUCTURES',
                     AntiAirborneVehicle='No', AntiAirborneInfantry='No', ShowsAmmoPips='Yes', **extra)
    aus += waffe('JudgementGlaDrohneZuenden', LeechRangeWeapon='Yes', AttackRange='14.0', PrimaryDamage='999999.0',
                 PrimaryDamageRadius='1.0', DamageDealtAtSelfPosition='Yes', RadiusDamageAffects='SELF SUICIDE', DamageType='EXPLOSION',
                 DeathType='SUICIDED', WeaponSpeed='99999.0', DelayBetweenShots='0', ClipSize='1', ClipReloadTime='0',
                 AutoReloadsClip='No')
    for name, d, r, d2, r2, fx, extra in (
            ('', '400.0', '22.0', '160.0', '48.0', 'WeaponFX_SuicideDynamitePackDetonation', {}),
            ('Gift', '250.0', '22.0', '100.0', '45.0', 'WeaponFX_ToxinShellWeapon', {'FireOCL': 'OCL_PoisonFieldMedium'}),
            ('Stark', '600.0', '24.0', '260.0', '55.0', 'WeaponFX_DemoSuicideDynamitePackDetonation', {})):
        aus += waffe('JudgementGlaDrohneSprengung' + name, PrimaryDamage=d, PrimaryDamageRadius=r, SecondaryDamage=d2,
                     SecondaryDamageRadius=r2, AttackRange='5.0', DamageType='EXPLOSION', DeathType='EXPLODED', WeaponSpeed='99999.0',
                     ProjectileObject='NONE', DamageDealtAtSelfPosition='Yes', RadiusDamageAffects=alle + ' NOT_SIMILAR',
                     DelayBetweenShots='0', ClipSize='1', ClipReloadTime='0', AutoReloadsClip='No', FireFX=fx,
                     FireSound='CarBomberDie', **extra)
    aus += waffe('JudgementGlaHeliGewehr', PrimaryDamage='7.0', PrimaryDamageRadius='0.0', AttackRange='180.0',
                 DamageType='COMANCHE_VULCAN', DeathType='NORMAL', WeaponSpeed='999999.0', ProjectileObject='NONE',
                 FireFX='WeaponFX_TechnicalGunFire', VeterancyFireFX='HEROIC WeaponFX_HeroicQuadCannonGunFire',
                 FireSound='TechnicalWeapon', RadiusDamageAffects=alle, DelayBetweenShots='150', ClipSize='0', ClipReloadTime='0',
                 AntiAirborneVehicle='No', AntiAirborneInfantry='Yes')
    aus += waffe('JudgementGlaHeliRaketen', PrimaryDamage='32.0', PrimaryDamageRadius='6.0', SecondaryDamage='10.0',
                 SecondaryDamageRadius='25.0', ScatterRadius='9.0', AttackRange='190.0', DamageType='EXPLOSION', DeathType='EXPLODED',
                 WeaponSpeed='600', ProjectileObject='ComancheRocketPodRocket', ProjectileExhaust='MissileExhaust',
                 VeterancyProjectileExhaust='HEROIC HeroicMissileExhaust', RadiusDamageAffects=alle, DelayBetweenShots='220',
                 ClipSize='8', ClipReloadTime='9000', AutoReloadsClip='Yes', FireSound='RocketBuggyWeapon', FireFX='None',
                 ProjectileDetonationFX='WeaponFX_ComancheRocketPodRocketDetonation', ProjectileCollidesWith='STRUCTURES',
                 AntiAirborneVehicle='No', AntiAirborneInfantry='No', WeaponBonus='PLAYER_UPGRADE DAMAGE 125%')
    return aus


def locomotoren(ini):
    """Kopien der Original-Fahrwerke mit eigenen Geschwindigkeiten."""
    def kopie(alt, neu, **werte):
        t = re.sub(rf'^Locomotor[ \t]+{alt}', f'Locomotor {neu}', original(ini, 'Locomotor', alt))
        for feld, wert in werte.items():
            t, n = re.subn(rf'^([ \t]*{feld}[ \t]*=)[^\n]*', rf'\g<1> {wert}', t, flags=re.M)
            if n != 1:
                raise SystemExit(f'Locomotor {alt}: {feld} {n}-mal')
        return t + '\n\n'
    return (kopie('MIGLocomotor', 'JudgementGlaJaegerLocomotor', Speed=150, SpeedDamaged=130)
            + kopie('MIGLocomotor', 'JudgementGlaBomberLocomotor', Speed=100, SpeedDamaged=80, TurnRate=70, TurnRateDamaged=50,
                    Acceleration=70, MinTurnSpeed=90, CirclingRadius=120)
            + kopie('BattleDroneLocomotor', 'JudgementGlaDrohneLocomotor', Speed=90, SpeedDamaged=70, TurnRate=180, TurnRateDamaged=150,
                    Acceleration=60, AccelerationDamaged=50, PreferredHeight=55)
            + kopie('BattleDroneLocomotor', 'JudgementGlaDrohneSturzLocomotor', Speed=150, SpeedDamaged=130, TurnRate=240,
                    TurnRateDamaged=200, Acceleration=150, AccelerationDamaged=120, PreferredHeight=8, LiftDamaged=120)
            + kopie('ComancheLocomotor', 'JudgementGlaHeliLocomotor', Speed=95, SpeedDamaged=80, TurnRate=140, TurnRateDamaged=120))


def knoepfe():
    aus = ''
    for v, side, m, nr in GENERAELE:
        aus += f'''CommandButton {v}Command_JudgementBaueGlaFlugplatz
  Command = DOZER_CONSTRUCT
  Object = {v}JudgementGlaFlugplatz
  TextLabel = CONTROLBAR:JudgementGlaFlugplatz
  ButtonImage = JGGSymbolPlatz{nr}
  ButtonBorderType = BUILD
  DescriptLabel = CONTROLBAR:ToolTipJudgementGlaFlugplatz
End

'''
        for i, e in enumerate(EINHEITEN):
            tip = e + {('Chem_', 'Bomber'): 'Gift', ('Slth_', 'Drohne'): 'Tarn'}.get((v, e), '')
            aus += f'''CommandButton {v}Command_JudgementBaueGla{e}
  Command = UNIT_BUILD
  Object = {v}JudgementGla{e}
  TextLabel = CONTROLBAR:JudgementGla{e}
  ButtonImage = JGGSymbol{i}
  ButtonBorderType = BUILD
  DescriptLabel = CONTROLBAR:ToolTipJudgementGla{tip}
End

'''
    return aus


def knopfleisten():
    aus = ''
    for v, *_ in GENERAELE:
        aus += (f'CommandSet {v}JudgementGlaFlugplatzCommandSet\n'
                + ''.join(f'  {i + 1} = {v}Command_JudgementBaueGla{e}\n' for i, e in enumerate(EINHEITEN))
                + '  13 = Command_SetRallyPoint\n  14 = Command_Sell\nEnd\n\n')
    aus += '''CommandSet JudgementGlaJaegerCommandSet
  11 = Command_AttackMove
  12 = Command_GuardFlyingUnitsOnly
  13 = Command_Guard
  14 = Command_Stop
End

CommandSet JudgementGlaBomberCommandSet
  11 = Command_AttackMove
  13 = Command_Guard
  14 = Command_Stop
End
'''
    return aus


def symbole():
    aus = ''
    for i in range(8):
        x, y = i % 4 * 256, i // 4 * 256
        aus += f'''MappedImage JGGSymbol{'Platz' if i > 3 else ''}{i % 4}
  Texture = JGGSYMB.tga
  TextureWidth = 1024
  TextureHeight = 512
  Coords = Left:{x} Top:{y} Right:{x + 256} Bottom:{y + 204}
  Status = NONE
End

'''
    return aus


def build_files(ini):
    objekte = [fassbombe('', 'JGGFASS'), fassbombe('Gift', 'JGGFASST'), wrack('Jaeger', 'JGGJET'), wrack('Bomber', 'JGGBOMB'),
               wrack('Heli', 'JGGHELI')]
    for v, side, m, nr in GENERAELE:
        objekte += [loch(ini, v), flugplatz(v, side, m, nr), einheiten(v, side)]
    ocl = ''.join(f'''ObjectCreationList OCL_JudgementGla{n}Wrack
  CreateObject
    ObjectNames = JudgementGla{n}Wrack
    Offset = X:0.0 Y:0.0 Z:0.0
    Count = 1
    Disposition = SEND_IT_FLYING INHERIT_VELOCITY RANDOM_FORCE
    DispositionIntensity = 0.4
    MinForcePitch = 0.0
    MaxForcePitch = 10.0
  End
End

''' for n in ('Jaeger', 'Bomber'))
    summen = re.sub(r'^AudioEvent[ \t]+\S+', 'AudioEvent JudgementGlaDrohneSummen', original(ini, 'AudioEvent', 'C130AmbientLoop')) + '\n'
    k = '; GLA-Luftwaffe, erzeugt von GameData/Judgement/gla_luft.py\n\n'
    p = 'Data\\INI\\'
    return {p + 'Object\\JudgementGlaLuft.ini': k + '\n'.join(objekte), p + 'Weapon\\JudgementGlaLuft.ini': k + waffen(),
            p + 'Locomotor\\JudgementGlaLuft.ini': k + locomotoren(ini), p + 'CommandButton\\JudgementGlaLuft.ini': k + knoepfe(),
            p + 'CommandSet\\JudgementGlaLuft.ini': k + knopfleisten(), p + 'ObjectCreationList\\JudgementGlaLuft.ini': k + ocl,
            p + 'SoundEffects\\JudgementGlaLuft.ini': k + summen,
            p + 'MappedImages\\HandCreated\\JudgementGlaLuft.ini': k + symbole()}
