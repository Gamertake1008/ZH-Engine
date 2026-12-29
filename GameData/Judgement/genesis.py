"""Genesis: Fraktion mit Urzeitbestien. Konzept: Plan/Genesis im Vault, Baukasten für den Rest: general_bau.py, Modelle: scripts/models/genesis.

Noch im Bau: Die Einheiten sind im Spiel, aber die Seite ist noch nicht wählbar.
"""
import re

from general_bau import General, fahrwerk, fx, geschoss, modul, saetze, waffe

N = 'JudgementGenesis'
G = General(N, 'Genesis', 'GLADemolitionGeneral', 'JGN', {'Genesis': (('Reisser', 'Tyrann', 'Rammhorn', 'Bollwerk', 'Stachelwerfer', 'Saeurespucker', 'Hochwacht', 'Sturmschwinge', 'Waerter', 'Betaeuber'), 1024, 512)}, 'JGGenesisWappen')

# Modell, Weg je Laufrunde (WEG in der Modelldatei)
BESTIEN = {'Reisser': ('JGNREI', 22.4), 'Tyrann': ('JGNTYR', 31.3), 'Rammhorn': ('JGNRAM', 18.5), 'Bollwerk': ('JGNBOL', 12.3), 'Stachelwerfer': ('JGNSTA', 13.0), 'Saeurespucker': ('JGNSPU', 13.3), 'Hochwacht': ('JGNLAN', 26.4), 'Sturmschwinge': ('JGNFLU', 60)}


def bestienbild(modell, weg, biss='A', kopf=(), fliegt=False):
    """Zeichenmodul: Bewegungen _H Stehen, _B Brüllen, _L Laufen, _A Biss, _T Sterben"""
    z = lambda bed, *zeilen: f'    {f"ConditionState = {bed}" if bed else "DefaultConditionState"}\n      Model = {modell}\n' + ''.join(f'      {q}\n' for q in zeilen) + '    End\n'
    bew = lambda e, art, *flags, weit='': (f'Animation = {modell}.{modell}_{e}{weit}', f'AnimationMode = {art}', *((f'Flags = {" ".join(flags)}',) if flags else ()))
    aus = '  Draw = W3DModelDraw ModuleTag_01\n    OkToChangeModelColor = Yes\n'
    if fliegt:                                                      # schlaegt immer mit den Fluegeln
        aus += z('', *kopf, *bew('H', 'LOOP', 'RANDOMSTART')) + z('MOVING', *bew('L', 'LOOP', 'RANDOMSTART'))
        return aus + ''.join(z(b, *bew('T', 'LOOP')) for b in ('DYING', 'RUBBLE')) + '  End\n'
    aus += z('', *kopf, f'IdleAnimation = {modell}.{modell}_H 0 6', f'IdleAnimation = {modell}.{modell}_B 0 1', 'AnimationMode = ONCE', 'TransitionKey = TRANS_Stand')
    aus += z('MOVING', *bew('L', 'LOOP', 'RANDOMSTART', weit=f' {weg}'), 'TransitionKey = TRANS_Lauf')
    biss = [q + biss for q in ('PREATTACK_', 'FIRING_', 'BETWEEN_FIRING_SHOTS_', 'RELOADING_')]
    aus += z(biss[0], *bew('A', 'ONCE', 'START_FRAME_FIRST'))
    aus += ''.join(z(b, *bew('A', 'ONCE', 'MAINTAIN_FRAME_ACROSS_STATES')) for b in biss[1:])
    aus += ''.join(z(b, *bew('T', 'ONCE', 'START_FRAME_FIRST')) for b in ('DYING', 'DYING EXPLODED_FLAILING', 'DYING EXPLODED_BOUNCING', 'DYING SPLATTED'))
    return aus + '  End\n'


def bestie(name, preis, zeit, leben, masse, loco, waffen, module='', sicht=175, panzer='HumanArmor', walze=0, platz=1, erfahrung=20, sinken=5000, bild={}, ki='', arten='INFANTRY', kopf={}, fliegt=False):
    """masse: (Umkreis, Höhe)"""
    modell, weg = BESTIEN[name]
    s = G.kopf(name, bestienbild(modell, weg, **bild, fliegt=fliegt), preis, zeit, sicht, '', **kopf)
    s += f'  EditorSorting = INFANTRY\n  TransportSlotCount = {platz}\n  ShroudClearingRange = 300\n{waffen}'
    s += f'  ArmorSet\n    Conditions = None\n    Armor = {panzer}\n    DamageFX = InfantryDamageFX\n  End\n  CrushableLevel = {walze}\n' + (f'  CrusherLevel = {walze - 1}\n' if walze > 1 else '')
    s += f'  IsTrainable = Yes\n  ExperienceValue = {erfahrung} {erfahrung} {erfahrung * 2} {erfahrung * 3}\n  ExperienceRequired = 0 {erfahrung * 2} {erfahrung * 4} {erfahrung * 8}\n'
    s += '  RadarPriority = UNIT\n  KindOf = PRELOAD SELECTABLE CAN_ATTACK ATTACK_NEEDS_LINE_OF_SIGHT CAN_CAST_REFLECTIONS SCORE ' + arten + '\n'
    s += f'  Body = ActiveBody ModuleTag_02\n    MaxHealth = {leben}.0\n    InitialHealth = {leben}.0\n  End\n'
    s += (ki or modul('AIUpdateInterface', '03', AutoAcquireEnemiesWhenIdle='Yes')) + f'  Locomotor = SET_NORMAL {loco}\n' + modul('PhysicsBehavior', '04', Mass='10.0')
    if not walze and not fliegt:
        s += modul('SquishCollide', '05')                              # wird ohne Blick auf CrushableLevel ueberfahren, darum nur die Kleinen
    if fliegt:                                                      # stuerzt trudelnd ab, unten liegt dann die Leiche
        s += modul('HelicopterSlowDeathBehavior', '06', DestructionDelay=99999999, SpiralOrbitTurnRate='50.0', SpiralOrbitForwardSpeed='50.0', SpiralOrbitForwardSpeedDamping='.99', MaxBraking=100, MinSelfSpin=60, MaxSelfSpin=120,
                   SelfSpinUpdateDelay=100, SelfSpinUpdateAmount=10, FallHowFast='45.0%', MinBladeFlyOffDelay=99999, MaxBladeFlyOffDelay=99999, FXHitGround=f'FX_{N}Aufprall', DelayFromGroundToFinalDeath=0, FinalRubbleObject=f'{N}{name}Leiche')
    else:
        s += modul('SlowDeathBehavior', '06', DeathTypes='ALL', SinkDelay=sinken, SinkRate=0.6, DestructionDelay=sinken + 6000)
    s += modul('PoisonedBehavior', '07', PoisonDamageInterval=100, PoisonDuration=3000) + module
    r, h = masse
    return s + (f'  Geometry = CYLINDER\n  GeometryMajorRadius = {r:.1f}\n  GeometryMinorRadius = {r:.1f}\n  GeometryHeight = {h:.1f}\n  GeometryIsSmall = {"Yes" if r < 12 else "No"}\n'
                f'  Shadow = SHADOW_DECAL\n  ShadowSizeX = {r * 3:.0f}\n  ShadowSizeY = {r * 2:.0f}\n  ShadowTexture = ShadowI\n  BuildCompletion = APPEARS_AT_RALLY_POINT\nEnd\n\n')


def objekte(ini):
    s = lambda *w: saetze(('None', w))
    aus = bestie('Reisser', 200, 6, 160, (9, 13), N + 'ReisserLoco', s(f'Weapon = PRIMARY {N}Biss'), sicht=200, module=modul('AutoHealBehavior', '08', StartsActive='Yes', HealingAmount=2, HealingDelay=1000, StartHealingDelay=6000))
    heilt = lambda n: modul('AutoHealBehavior', '08', StartsActive='Yes', HealingAmount=n, HealingDelay=1000, StartHealingDelay=8000)
    aus += bestie('Rammhorn', 1100, 13, 900, (17, 19), N + 'RammhornLoco', s(f'Weapon = PRIMARY {N}Rammstoss'), sicht=200, panzer=N + 'Panzerhaut', walze=2, platz=4, erfahrung=100, sinken=7000, arten='VEHICLE', module=heilt(5))
    aus += bestie('Bollwerk', 1300, 15, 1700, (17, 15), N + 'BollwerkLoco', s(f'Weapon = PRIMARY {N}Keulenschlag'), sicht=180, panzer=N + 'Panzerhaut', walze=2, platz=4, erfahrung=120, sinken=7000, arten='VEHICLE', module=heilt(8))
    gross = dict(panzer=N + 'Panzerhaut', walze=2, erfahrung=100, sinken=7000, arten='VEHICLE')
    flak = modul('AIUpdateInterface', '03', 'Turret', '  TurretTurnRate = 200', '  TurretPitchRate = 160', '  AllowsPitch = Yes', '  MinPhysicalPitch = -8', '  RecenterTime = 4000', '  ControlledWeaponSlots = PRIMARY SECONDARY', 'End', 'AutoAcquireEnemiesWhenIdle = Yes')
    aus += bestie('Stachelwerfer', 900, 11, 520, (15, 20), N + 'StachelLoco', s(f'Weapon = PRIMARY {N}StachelBoden', f'Weapon = SECONDARY {N}StachelLuft', 'PreferredAgainst = SECONDARY AIRCRAFT'), sicht=320, platz=3, module=heilt(4), ki=flak,
                  bild=dict(biss='C', kopf=('Turret = TURM', 'TurretPitch = ROHR', *(f'{w} = {q} MUZZLE' for q in ('PRIMARY', 'SECONDARY') for w in ('WeaponFireFXBone', 'WeaponLaunchBone')))), **gross)
    aus += bestie('Saeurespucker', 1200, 14, 420, (15, 14), N + 'SpuckerLoco', s(f'Weapon = PRIMARY {N}Saeure'), sicht=200, platz=3, module=heilt(4), bild=dict(kopf=('WeaponFireFXBone = PRIMARY MUZZLE', 'WeaponLaunchBone = PRIMARY MUZZLE')), **gross)
    korb = modul('TransportContain', '09', PassengersAllowedToFire='Yes', Slots=6, HealthPercentToRestore=0, DamagePercentToUnits='30%', AllowInsideKindOf='INFANTRY', ForbidInsideKindOf='AIRCRAFT HUGE_VEHICLE', AllowAlliesInside='Yes', AllowNeutralInside='No', AllowEnemiesInside='No',
                 ExitDelay=250, NumberOfExitPaths=1, GoAggressiveOnExit='Yes', EnterSound='GarrisonEnter', ExitSound='GarrisonExit')
    aus += bestie('Hochwacht', 1400, 16, 1500, (25, 52), N + 'HochwachtLoco', s(f'Weapon = PRIMARY {N}Stampfen'), sicht=340, platz=8, module=heilt(6) + korb, **{**gross, 'arten': 'VEHICLE TRANSPORT HUGE_VEHICLE', 'walze': 3})
    aus += bestie('Sturmschwinge', 1000, 12, 260, (20, 12), N + 'SchwingeLoco', s(f'Weapon = PRIMARY {N}Bauchbombe'), sicht=260, platz=0, module=heilt(3), panzer=N + 'Fluegelhaut', erfahrung=80, sinken=2500, arten='VEHICLE AIRCRAFT', fliegt=True,
                  bild=dict(kopf=('WeaponFireFXBone = PRIMARY MUZZLE', 'WeaponLaunchBone = PRIMARY MUZZLE')))
    ki = modul('AIUpdateInterface', '03', 'Turret', '  TurretTurnRate = 80', '  RecenterTime = 4000', '  ControlledWeaponSlots = PRIMARY', 'End', 'AutoAcquireEnemiesWhenIdle = Yes')
    aus += bestie('Tyrann', 4500, 45, 3600, (24, 46), N + 'TyrannLoco', s(f'Weapon = PRIMARY {N}Rueckenkanone', f'Weapon = SECONDARY {N}Tyrannenbiss'), sicht=260, panzer=N + 'Panzerhaut', walze=3, platz=10, erfahrung=400, sinken=9000, arten='HUGE_VEHICLE',
                  bild=dict(biss='B', kopf=('Turret = TURM', 'WeaponFireFXBone = PRIMARY MUZZLE', 'WeaponLaunchBone = PRIMARY MUZZLE')), ki=ki, kopf=dict(nur_eine=True),
                  module=modul('AutoHealBehavior', '08', StartsActive='Yes', HealingAmount=10, HealingDelay=1000, StartHealingDelay=8000))
    return aus


def soldaten(ini):
    def ranger(draw):                                               # eigenes Skelett mit Knien und Ellenbogen, dieselben Bewegungen
        draw = re.sub(r'\bAIRngr_F_SKL\.AIRngr_F_(\w+)', r'JGNMENF_SKL.JGNMENF_\1', draw, flags=re.I)
        draw = re.sub(r'\bAIRngr_SKL\.AIRngr_(\w+)', r'JGNMEN_SKL.JGNMEN_\1', draw, flags=re.I)
        return re.sub(r'^(\s*(?:Idle)?Animation[ \t]*=[ \t]*\S+[ \t]+)([1-9][\d.]*)[ \t]*$', lambda m: f'{m[1]}{float(m[2]) * 1.2:g}', draw, flags=re.M)
    s = lambda *w: saetze(('None', w))
    modelle = lambda m: {'AIRngr_SKN': m, 'AIRngr_F_SKN': 'JGNWAEF'}
    weg = 'LockWeaponCreate|ArmorUpgrade|ProductionUpdate'
    aus = G.soldat(ini, 'Waerter', 'AmericaInfantryRanger', modelle('JGNWAE'), 200, 5, 150, '', s(f'Weapon = PRIMARY {N}Gewehr'), ohne=weg, bild=ranger)
    return aus + G.soldat(ini, 'Betaeuber', 'AmericaInfantryRanger', modelle('JGNBET'), 350, 7, 110, '', s(f'Weapon = PRIMARY {N}Betaeubung'), ohne=weg + '|SpecialAbility|SpecialAbilityUpdate|UnpauseSpecialPowerUpgrade', sicht=220, bild=ranger)


def helfer():
    modell = BESTIEN['Sturmschwinge'][0]
    aus = (f'Object {N}SturmschwingeLeiche\n  Draw = W3DModelDraw ModuleTag_01\n    OkToChangeModelColor = Yes\n    DefaultConditionState\n      Model = {modell}\n      Animation = {modell}.{modell}_K\n      AnimationMode = ONCE\n    End\n  End\n'
           '  EditorSorting = DEBRIS\n  KindOf = NO_COLLIDE UNATTACKABLE CLEARED_BY_BUILD\n  Body = ActiveBody ModuleTag_02\n    MaxHealth = 1.0\n    InitialHealth = 1.0\n  End\n'
           + modul('LifetimeUpdate', '03', MinLifetime=6000, MaxLifetime=6000) + modul('SlowDeathBehavior', '04', DeathTypes='ALL', SinkDelay=0, SinkRate=0.8, DestructionDelay=6000) + modul('PhysicsBehavior', '05', Mass='10.0')
           + '  Geometry = CYLINDER\n  GeometryMajorRadius = 12.0\n  GeometryMinorRadius = 12.0\n  GeometryHeight = 6.0\n  GeometryIsSmall = Yes\nEnd\n\n')
    aus += geschoss(N + 'Stachel', 'JGNGSTA', modul('MissileAIUpdate', '05', TryToFollowTarget='Yes', FuelLifetime=2500, InitialVelocity=300, IgnitionDelay=0, DistanceToTravelBeforeTurning=5) + '  Locomotor = SET_NORMAL TunnelDefenderMissileLocomotor\n')
    aus += geschoss(N + 'Bombe', 'JGNGBOM', modul('DumbProjectileBehavior', '05', DetonateCallsKill='Yes', FirstHeight=0, SecondHeight=0, FirstPercentIndent='50%', SecondPercentIndent='90%', FlightPathAdjustDistPerSecond=60))
    aus += geschoss(N + 'Pfeil', 'JGNGSTA', modul('MissileAIUpdate', '05', TryToFollowTarget='Yes', FuelLifetime=2500, InitialVelocity=300, IgnitionDelay=0, DistanceToTravelBeforeTurning=5) + '  Locomotor = SET_NORMAL TunnelDefenderMissileLocomotor\n', gross=.4)
    return aus + geschoss(N + 'Saeureball', 'JGNGSAE', modul('DumbProjectileBehavior', '05', DetonateCallsKill='Yes', FirstHeight=70, SecondHeight=70, FirstPercentIndent='30%', SecondPercentIndent='70%', FlightPathAdjustDistPerSecond=0), teilchen='ToxinTrail01 ToxicGooDebrisSmall')


def panzerung():
    """Schwere Tiere: Kugeln prallen ab, Feuer und Gift tun weh, Raketen aus der Luft auch"""
    w = dict(DEFAULT=100, SMALL_ARMS=35, GATTLING=35, COMANCHE_VULCAN=45, SNIPER=60, FLAME=160, POISON=170, RADIATION=130, INFANTRY_MISSILE=90, JET_MISSILES=125, EXPLOSION=90, CRUSH=50, SURRENDER=0, KILL_PILOT=0, HAZARD_CLEANUP=0)
    luft = dict(DEFAULT=100, MELEE=0, SMALL_ARMS=80, GATTLING=80, FLAME=130, POISON=130, INFANTRY_MISSILE=100, JET_MISSILES=100, SURRENDER=0, KILL_PILOT=0, HAZARD_CLEANUP=0)
    return ''.join(f'Armor {N}{n}\n' + ''.join(f'  Armor = {k} {v}%\n' for k, v in q.items()) + 'End\n\n' for n, q in (('Panzerhaut', w), ('Fluegelhaut', luft)))


def waffen():
    # MELEE wirkt nur gegen Soldaten (jede Fahrzeug- und Gebaeudepanzerung nimmt 0 %), darum EXPLOSION bei den Grossen
    stoss = lambda weit, kraft: dict(ShockWaveAmount=kraft, ShockWaveRadius=weit, ShockWaveTaperOff=0.6)
    stachel = dict(WeaponSpeed=600, ProjectileObject=N + 'Stachel', FireSound='JarmenKellWeapon', ProjectileCollidesWith='STRUCTURES')
    aus = waffe(N + 'StachelBoden', 22, 170, 'SMALL_ARMS', takt=180, magazin=8, laden=2200, AntiAirborneVehicle='No', **stachel)
    aus += waffe(N + 'StachelLuft', 34, 380, 'EXPLOSION', radius=12, takt=150, magazin=8, laden=1600, AntiAirborneVehicle='Yes', AntiAirborneInfantry='Yes', AntiGround='No', **stachel)
    # wirkt nicht ueber eine Giftpfuetze: Die wuerde die eigenen Tiere treffen, und Gift ist ihre Schwaeche
    aus += waffe(N + 'Saeure', 130, 300, 'EXPLOSION', 'POISONED', 18, 4200, MinimumAttackRange='70.0', SecondaryDamage='45.0', SecondaryDamageRadius='38.0', PreAttackDelay=500, PreAttackType='PER_SHOT', WeaponSpeed=170, ProjectileObject=N + 'Saeureball',
                 ProjectileDetonationFX='WeaponFX_ToxinTruckMissileDetonation', FireSound='ToxinTractorWeaponLoop', ProjectileCollidesWith='STRUCTURES')
    aus += waffe(N + 'Gewehr', 7, 120, 'SMALL_ARMS', takt=110, magazin=4, laden=600, FireFX='WeaponFX_GenericMachineGunFire', FireSound='RangerWeapon')
    aus += waffe(N + 'Betaeubung', 34, 190, 'INFANTRY_MISSILE', 'EXPLODED', 5, 2600, SlowFactor='40%', SlowTime=5000, AntiAirborneVehicle='Yes', AntiAirborneInfantry='Yes', FireSound='JarmenKellWeapon', WeaponSpeed=600, ProjectileObject=N + 'Pfeil',
                 ProjectileCollidesWith='STRUCTURES')
    aus += waffe(N + 'Stampfen', 90, 14, 'EXPLOSION', takt=2200, radius=34, PreAttackDelay=720, PreAttackType='PER_SHOT', **stoss(34, 22))
    aus += waffe(N + 'Bauchbombe', 85, 60, 'EXPLOSION', 'EXPLODED', 20, 500, 4, 4500, WeaponSpeed=140, ProjectileObject=N + 'Bombe', ProjectileDetonationFX='WeaponFX_GenericTankShellDetonation', ProjectileCollidesWith='STRUCTURES', SecondaryDamage='30.0', SecondaryDamageRadius='34.0')
    return aus + waffe(N + 'Rammstoss', 230, 26, 'EXPLOSION', takt=1500, radius=8, PreAttackDelay=460, PreAttackType='PER_SHOT', **stoss(20, 42)) + \
        waffe(N + 'Keulenschlag', 130, 22, 'EXPLOSION', takt=1500, radius=32, PreAttackDelay=560, PreAttackType='PER_SHOT', **stoss(32, 26)) + \
        waffe(N + 'Biss', 42, 9, 'MELEE', takt=700, PreAttackDelay=360, PreAttackType='PER_SHOT') + waffe(N + 'Tyrannenbiss', 420, 34, 'EXPLOSION', takt=1100, radius=10, PreAttackDelay=460, PreAttackType='PER_SHOT') + \
        waffe(N + 'Rueckenkanone', 110, 230, 'ARMOR_PIERCING', takt=700, magazin=2, laden=1800, radius=10, FireFX='WeaponFX_GenericTankGunNoTracer', ProjectileObject='GenericTankShell', WeaponSpeed=400)


def fahrwerke(ini):
    return fahrwerk(ini, 'RedguardLocomotor', N + 'HochwachtLoco', 22, 55, Acceleration=30, AccelerationDamaged=25, Braking=60) + \
        fahrwerk(ini, 'ComancheLocomotor', N + 'SchwingeLoco', 95, 150, PreferredHeight=70) + \
        fahrwerk(ini, 'RedguardLocomotor', N + 'RammhornLoco', 38, 110, Acceleration=70, AccelerationDamaged=50, Braking=120) + \
        fahrwerk(ini, 'RedguardLocomotor', N + 'BollwerkLoco', 20, 80, Acceleration=40, AccelerationDamaged=30, Braking=80) + \
        fahrwerk(ini, 'RedguardLocomotor', N + 'StachelLoco', 26, 100, Acceleration=50, AccelerationDamaged=40, Braking=100) + \
        fahrwerk(ini, 'RedguardLocomotor', N + 'SpuckerLoco', 27, 110, Acceleration=50, AccelerationDamaged=40, Braking=100) + \
        fahrwerk(ini, 'RedguardLocomotor', N + 'ReisserLoco', 58, 420, Acceleration=180, AccelerationDamaged=120, Braking=260) + fahrwerk(ini, 'RedguardLocomotor', N + 'TyrannLoco', 27, 70, Acceleration=40, AccelerationDamaged=30, Braking=80)


def wirkungen():
    p = lambda name, z=0, **w: ('ParticleSystem', dict(Name=name, Offset=f'X:0 Y:0 Z:{z}', **w))
    return fx(f'FX_{N}Aufprall', p('MortarDust', 1), p('ArtilleryBarrageDust', 1), ('Sound', dict(Name='BuildingFallingMetal')), ('ViewShake', dict(Type='SUBTLE')))


def leisten():
    kampf = {11: 'Command_AttackMove', 13: 'Command_Guard', 14: 'Command_Stop'}
    aus = G.leiste('Waerter', {1: 'Command_AmericaRangerCaptureBuilding', **kampf}) + G.leiste('Betaeuber', kampf)
    return aus + ''.join(G.leiste(b, {11: 'Command_AttackMove', 13: 'Command_Guard', 14: 'Command_Stop'}) for b in BESTIEN)


def teile(ini):
    return {'Armor': panzerung(), 'Object': objekte(ini) + soldaten(ini) + helfer(), 'Weapon': waffen(), 'Locomotor': fahrwerke(ini), 'CommandSet': leisten(), 'FXList': wirkungen()}
