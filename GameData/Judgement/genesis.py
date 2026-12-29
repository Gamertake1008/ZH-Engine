"""Genesis: Fraktion mit Urzeitbestien. Konzept: Plan/Genesis im Vault, Baukasten für den Rest: general_bau.py, Modelle: scripts/models/genesis.

Noch im Bau: Die Einheiten sind im Spiel, aber die Seite ist noch nicht wählbar.
"""
from general_bau import General, fahrwerk, geschoss, modul, saetze, waffe

N = 'JudgementGenesis'
G = General(N, 'Genesis', 'GLADemolitionGeneral', 'JGN', {'Genesis': (('Reisser', 'Tyrann', 'Rammhorn', 'Bollwerk', 'Stachelwerfer', 'Saeurespucker'), 1024, 512)}, 'JGGenesisWappen')

# Modell, Weg je Laufrunde (WEG in der Modelldatei)
BESTIEN = {'Reisser': ('JGNREI', 22.4), 'Tyrann': ('JGNTYR', 31.3), 'Rammhorn': ('JGNRAM', 18.5), 'Bollwerk': ('JGNBOL', 12.3), 'Stachelwerfer': ('JGNSTA', 13.0), 'Saeurespucker': ('JGNSPU', 13.3)}


def bestienbild(modell, weg, biss='A', kopf=()):
    """Zeichenmodul: Bewegungen _H Stehen, _B Brüllen, _L Laufen, _A Biss, _T Sterben"""
    z = lambda bed, *zeilen: f'    {f"ConditionState = {bed}" if bed else "DefaultConditionState"}\n      Model = {modell}\n' + ''.join(f'      {q}\n' for q in zeilen) + '    End\n'
    bew = lambda e, art, *flags, weit='': (f'Animation = {modell}.{modell}_{e}{weit}', f'AnimationMode = {art}', *((f'Flags = {" ".join(flags)}',) if flags else ()))
    aus = '  Draw = W3DModelDraw ModuleTag_01\n    OkToChangeModelColor = Yes\n'
    aus += z('', *kopf, f'IdleAnimation = {modell}.{modell}_H 0 6', f'IdleAnimation = {modell}.{modell}_B 0 1', 'AnimationMode = ONCE', 'TransitionKey = TRANS_Stand')
    aus += z('MOVING', *bew('L', 'LOOP', 'RANDOMSTART', weit=f' {weg}'), 'TransitionKey = TRANS_Lauf')
    biss = [q + biss for q in ('PREATTACK_', 'FIRING_', 'BETWEEN_FIRING_SHOTS_', 'RELOADING_')]
    aus += z(biss[0], *bew('A', 'ONCE', 'START_FRAME_FIRST'))
    aus += ''.join(z(b, *bew('A', 'ONCE', 'MAINTAIN_FRAME_ACROSS_STATES')) for b in biss[1:])
    aus += ''.join(z(b, *bew('T', 'ONCE', 'START_FRAME_FIRST')) for b in ('DYING', 'DYING EXPLODED_FLAILING', 'DYING EXPLODED_BOUNCING', 'DYING SPLATTED'))
    return aus + '  End\n'


def bestie(name, preis, zeit, leben, masse, loco, waffen, module='', sicht=175, panzer='HumanArmor', walze=0, platz=1, erfahrung=20, sinken=5000, bild={}, ki='', arten='INFANTRY', kopf={}):
    """masse: (Umkreis, Höhe)"""
    modell, weg = BESTIEN[name]
    s = G.kopf(name, bestienbild(modell, weg, **bild), preis, zeit, sicht, '', **kopf)
    s += f'  EditorSorting = INFANTRY\n  TransportSlotCount = {platz}\n  ShroudClearingRange = 300\n{waffen}'
    s += f'  ArmorSet\n    Conditions = None\n    Armor = {panzer}\n    DamageFX = InfantryDamageFX\n  End\n  CrushableLevel = {walze}\n' + (f'  CrusherLevel = {walze - 1}\n' if walze > 1 else '')
    s += f'  IsTrainable = Yes\n  ExperienceValue = {erfahrung} {erfahrung} {erfahrung * 2} {erfahrung * 3}\n  ExperienceRequired = 0 {erfahrung * 2} {erfahrung * 4} {erfahrung * 8}\n'
    s += '  RadarPriority = UNIT\n  KindOf = PRELOAD SELECTABLE CAN_ATTACK ATTACK_NEEDS_LINE_OF_SIGHT CAN_CAST_REFLECTIONS SCORE ' + arten + '\n'
    s += f'  Body = ActiveBody ModuleTag_02\n    MaxHealth = {leben}.0\n    InitialHealth = {leben}.0\n  End\n'
    s += (ki or modul('AIUpdateInterface', '03', AutoAcquireEnemiesWhenIdle='Yes')) + f'  Locomotor = SET_NORMAL {loco}\n' + modul('PhysicsBehavior', '04', Mass='10.0')
    if not walze:
        s += modul('SquishCollide', '05')                              # wird ohne Blick auf CrushableLevel ueberfahren, darum nur die Kleinen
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
    ki = modul('AIUpdateInterface', '03', 'Turret', '  TurretTurnRate = 80', '  RecenterTime = 4000', '  ControlledWeaponSlots = PRIMARY', 'End', 'AutoAcquireEnemiesWhenIdle = Yes')
    aus += bestie('Tyrann', 4500, 45, 3600, (24, 46), N + 'TyrannLoco', s(f'Weapon = PRIMARY {N}Rueckenkanone', f'Weapon = SECONDARY {N}Tyrannenbiss'), sicht=260, panzer=N + 'Panzerhaut', walze=3, platz=10, erfahrung=400, sinken=9000, arten='HUGE_VEHICLE',
                  bild=dict(biss='B', kopf=('Turret = TURM', 'WeaponFireFXBone = PRIMARY MUZZLE', 'WeaponLaunchBone = PRIMARY MUZZLE')), ki=ki, kopf=dict(nur_eine=True),
                  module=modul('AutoHealBehavior', '08', StartsActive='Yes', HealingAmount=10, HealingDelay=1000, StartHealingDelay=8000))
    return aus


def helfer():
    aus = geschoss(N + 'Stachel', 'JSGHARP', modul('MissileAIUpdate', '05', TryToFollowTarget='Yes', FuelLifetime=2500, InitialVelocity=300, IgnitionDelay=0, DistanceToTravelBeforeTurning=5) + '  Locomotor = SET_NORMAL TunnelDefenderMissileLocomotor\n', gross=.8)
    return aus + geschoss(N + 'Saeureball', 'AVTankShel', modul('DumbProjectileBehavior', '05', DetonateCallsKill='Yes', FirstHeight=70, SecondHeight=70, FirstPercentIndent='30%', SecondPercentIndent='70%', FlightPathAdjustDistPerSecond=0), teilchen='ToxinTrail01 ToxicGooDebrisSmall', gross=.04)


def panzerung():
    """Schwere Tiere: Kugeln prallen ab, Feuer und Gift tun weh, Raketen aus der Luft auch"""
    w = dict(DEFAULT=100, SMALL_ARMS=35, GATTLING=35, COMANCHE_VULCAN=45, SNIPER=60, FLAME=160, POISON=170, RADIATION=130, INFANTRY_MISSILE=90, JET_MISSILES=125, EXPLOSION=90, CRUSH=50, SURRENDER=0, KILL_PILOT=0, HAZARD_CLEANUP=0)
    return f'Armor {N}Panzerhaut\n' + ''.join(f'  Armor = {k} {v}%\n' for k, v in w.items()) + 'End\n\n'


def waffen():
    # MELEE wirkt nur gegen Soldaten (jede Fahrzeug- und Gebaeudepanzerung nimmt 0 %), darum EXPLOSION bei den Grossen
    stoss = lambda weit, kraft: dict(ShockWaveAmount=kraft, ShockWaveRadius=weit, ShockWaveTaperOff=0.6)
    stachel = dict(WeaponSpeed=600, ProjectileObject=N + 'Stachel', FireSound='JarmenKellWeapon', ProjectileCollidesWith='STRUCTURES')
    aus = waffe(N + 'StachelBoden', 22, 170, 'SMALL_ARMS', takt=180, magazin=8, laden=2200, AntiAirborneVehicle='No', **stachel)
    aus += waffe(N + 'StachelLuft', 34, 380, 'EXPLOSION', radius=12, takt=150, magazin=8, laden=1600, AntiAirborneVehicle='Yes', AntiAirborneInfantry='Yes', AntiGround='No', **stachel)
    # wirkt nicht ueber eine Giftpfuetze: Die wuerde die eigenen Tiere treffen, und Gift ist ihre Schwaeche
    aus += waffe(N + 'Saeure', 130, 300, 'EXPLOSION', 'POISONED', 18, 4200, MinimumAttackRange='70.0', SecondaryDamage='45.0', SecondaryDamageRadius='38.0', PreAttackDelay=500, PreAttackType='PER_SHOT', WeaponSpeed=170, ProjectileObject=N + 'Saeureball',
                 ProjectileDetonationFX='WeaponFX_ToxinTruckMissileDetonation', FireSound='ToxinTractorWeaponLoop', ProjectileCollidesWith='STRUCTURES')
    return aus + waffe(N + 'Rammstoss', 230, 26, 'EXPLOSION', takt=1500, radius=8, PreAttackDelay=460, PreAttackType='PER_SHOT', **stoss(20, 42)) + \
        waffe(N + 'Keulenschlag', 130, 22, 'EXPLOSION', takt=1500, radius=32, PreAttackDelay=560, PreAttackType='PER_SHOT', **stoss(32, 26)) + \
        waffe(N + 'Biss', 42, 9, 'MELEE', takt=700, PreAttackDelay=360, PreAttackType='PER_SHOT') + waffe(N + 'Tyrannenbiss', 420, 34, 'EXPLOSION', takt=1100, radius=10, PreAttackDelay=460, PreAttackType='PER_SHOT') + \
        waffe(N + 'Rueckenkanone', 110, 230, 'ARMOR_PIERCING', takt=700, magazin=2, laden=1800, radius=10, FireFX='WeaponFX_GenericTankGunNoTracer', ProjectileObject='GenericTankShell', WeaponSpeed=400)


def fahrwerke(ini):
    return fahrwerk(ini, 'RedguardLocomotor', N + 'RammhornLoco', 38, 110, Acceleration=70, AccelerationDamaged=50, Braking=120) + \
        fahrwerk(ini, 'RedguardLocomotor', N + 'BollwerkLoco', 20, 80, Acceleration=40, AccelerationDamaged=30, Braking=80) + \
        fahrwerk(ini, 'RedguardLocomotor', N + 'StachelLoco', 26, 100, Acceleration=50, AccelerationDamaged=40, Braking=100) + \
        fahrwerk(ini, 'RedguardLocomotor', N + 'SpuckerLoco', 27, 110, Acceleration=50, AccelerationDamaged=40, Braking=100) + \
        fahrwerk(ini, 'RedguardLocomotor', N + 'ReisserLoco', 58, 420, Acceleration=180, AccelerationDamaged=120, Braking=260) + fahrwerk(ini, 'RedguardLocomotor', N + 'TyrannLoco', 27, 70, Acceleration=40, AccelerationDamaged=30, Braking=80)


def leisten():
    return ''.join(G.leiste(b, {11: 'Command_AttackMove', 13: 'Command_Guard', 14: 'Command_Stop'}) for b in BESTIEN)


def teile(ini):
    return {'Armor': panzerung(), 'Object': objekte(ini) + helfer(), 'Weapon': waffen(), 'Locomotor': fahrwerke(ini), 'CommandSet': leisten()}
