"""Chinas Infanterie: je General drei neue Soldaten (Truppe, Spezialeinheit, Kommando) und neue Figuren für alle vorhandenen.

China: Flammenwerfer, Fahnenträger, Rote Tigerin. Panzer: Panzerknacker, Feldmechaniker, Stahlfaust.
Infanterie: Sturmgardist, Granatschütze, Roter Drache. Atom: Strahlenschütze, Uranwerfer, Doktor Sonne.
Der Körper (Tode, Horde, Aufrüstungen der Fraktion) kommt aus einer chinesischen Einheit desselben Generals, die Bewegungen
aus der Einheit, deren Skelett die Figur benutzt. Modelle (JCI...) und Symbole stehen in ChinaInfanterieZH.big
(scripts/models/china/inf_*.py), Texte in Texte/ChinaInfanterie.txt. Knöpfe: Kaserne, Plätze 5, 6 und 8.
"""
import re
from china import GENERAELE, P, ALLE, original, feld, ersetze, modul, ohne_modul, waffe, block, bild, fehler, leiste, lies, ohne_kommentar

TRUPPE = {'': ('Flammenwerfer', 'Fahnentraeger', 'Tigerin'), 'Tank_': ('Panzerknacker', 'Mechaniker', 'Stahlfaust'),
          'Infa_': ('Sturmgardist', 'Granatschuetze', 'Drache'), 'Nuke_': ('Strahlenschuetze', 'Uranwerfer', 'Sonne')}
PLATZ = (5, 6, 8)
GROESSE = 1.2      # so viel größer als im Original wird jede Figur gezeichnet; die Spielregeln bleiben gleich
N = 'JudgementChinaInf'
F = {v: g[1] for v, g in GENERAELE.items()}
# Felder in JCISYMB.tga, Reihenfolge wie REIHE in scripts/models/china/inf_symbole.py
ALTE = ('Rot', 'Jaeger', 'Hacker', 'Lotus')
SYMBOLE = [e for v in TRUPPE for e in TRUPPE[v]] + [a + f for a in ALTE for f in 'CPIN'] + ['Offizier', 'Agent']
# Original-Modell -> (neues Modell, eigene Fassung je General)
MODELLE = {'nicnsc_skn': ('JCIROT', 1), 'nicnsci_skn': ('JCIROT', 1), 'nicnsc_f_skn': ('JCIROTF', 1), 'nimsst_skn': ('JCIJAEG', 1),
           'nihckr_skn': ('JCIHACK', 1), 'nihero_skn': ('JCILOTUS', 1), 'niofcr_skn': ('JCIOFFI', 0), 'airngr_skn': ('JCIAGENT', 0)}
ZEICHEN = {'Redguard': 'Rot', 'MiniGunner': 'Rot', 'TankHunter': 'Jaeger', 'Hacker': 'Hacker', 'BlackLotus': 'Lotus'}

#   Einheit: (Körper, Bild von, Modell, Preis, Bauzeit, Leben, Sicht, Größe, zusätzliches Gebäude)
WERTE = {
    'Flammenwerfer': ('Redguard', 'ChinaInfantryRedguard', 'JCIFLAM', 400, 9, 160, 150, 1.2, None),
    'Fahnentraeger': ('Redguard', 'ChinaInfantryOfficer', 'JCIFAHN', 600, 12, 160, 175, 1.2, 'ChinaWarFactory'),
    'Tigerin': ('BlackLotus', 'AmericaInfantryColonelBurton', 'JCITIGER', 1500, 20, 280, 225, 1.2, 'ChinaPropagandaCenter'),
    'Panzerknacker': ('TankHunter', 'ChinaInfantryTankHunter', 'JCIKNACK', 550, 10, 140, 200, 1.2, None),
    'Mechaniker': ('Hacker', 'ChinaInfantryHacker', 'JCIMECH', 500, 10, 130, 150, 1.2, 'ChinaWarFactory'),
    'Stahlfaust': ('TankHunter', 'ChinaInfantryAgent', 'JCISTAHL', 1800, 24, 450, 200, 1.45, 'ChinaPropagandaCenter'),
    'Sturmgardist': ('MiniGunner', 'ChinaInfantryOfficer', 'JCISTURM', 350, 8, 200, 150, 1.2, None),
    'Granatschuetze': ('MiniGunner', 'ChinaInfantryAgent', 'JCIGRAN', 450, 9, 130, 200, 1.2, 'ChinaWarFactory'),
    'Drache': ('MiniGunner', 'AmericaInfantryColonelBurton', 'JCIDRACH', 1500, 20, 320, 200, 1.25, 'ChinaPropagandaCenter'),
    'Strahlenschuetze': ('Redguard', 'ChinaInfantryRedguard', 'JCISTRAH', 450, 9, 140, 175, 1.2, None),
    'Uranwerfer': ('TankHunter', 'ChinaInfantryTankHunter', 'JCIURAN', 700, 13, 160, 225, 1.25, 'ChinaWarFactory'),
    'Sonne': ('TankHunter', 'AmericaInfantryColonelBurton', 'JCISONNE', 1800, 24, 220, 250, 1.2, 'ChinaPropagandaCenter'),
}
STRAHL = ('Flammenwerfer', 'Drache', 'Strahlenschuetze')            # ohne Mündungsblitz
WURF = ('Panzerknacker', 'Granatschuetze', 'Uranwerfer')             # im Bogen, brauchen keine freie Sicht
ZWEI = ('Tigerin', 'Stahlfaust', 'Drache', 'Sonne')
AUFRUESTUNG = {'Flammenwerfer': 'Upgrade_ChinaBlackNapalm', 'Drache': 'Upgrade_ChinaBlackNapalm', 'Tigerin': 'Upgrade_ChinaChainGuns',
               'Sturmgardist': 'Upgrade_ChinaChainGuns', 'Panzerknacker': 'Upgrade_ChinaUraniumShells', 'Stahlfaust': 'Upgrade_ChinaUraniumShells',
               'Uranwerfer': 'Nuke_Upgrade_ChinaWGUraniumShells', 'Strahlenschuetze': 'Nuke_Upgrade_ChinaWGUraniumShells',
               'Sonne': 'Nuke_Upgrade_ChinaWGUraniumShells'}


def zeichnung(ini, e):
    """Draw-Modul der Einheit mit demselben Skelett, mit unserem Modell und Mündung für beide Waffen."""
    s = original(ini, 'Object', WERTE[e][1])
    d = re.search(r'^  Draw\b.*?^  End[ \t]*\n', s, re.S | re.M).group(0)
    if '_F_SK' in d:               # die Fahne beim Besetzen gehört nur dem Rotgardisten
        d = re.sub(r'^    (?:ConditionState|TransitionState)\b(?:(?!^    End).)*?_F_SK(?:(?!^    End).)*^    End[ \t]*\n', '', d, flags=re.S | re.M)
        d = re.sub(r'^    AliasConditionState\s*=\s*(?:UNPACKING|RAISING_FLAG|PACKING) REALLYDAMAGED[ \t]*\n', '', d, flags=re.M)
    d = ersetze(d, r'^(\s*Model\s*=\s*)\S+', lambda m: m[1] + WERTE[e][2])
    d = re.sub(r'^\s*(?:Weapon(?:FireFXBone|LaunchBone|MuzzleFlash))\s*=[^\n]*\n', '', d, flags=re.M)
    if e in STRAHL:
        d = re.sub(r'^\s*HideSubObject\s*=\s*MUZZLEFX01[ \t]*\n', '', d, flags=re.M)
    if e == 'Mechaniker':
        return d
    zeilen = ''
    for w in ('PRIMARY', 'SECONDARY') if e in ZWEI else ('PRIMARY',):
        zeilen += f'      WeaponFireFXBone = {w} Muzzle\n      WeaponLaunchBone = {w} Muzzle\n'
        zeilen += '' if e in STRAHL else f'      WeaponMuzzleFlash = {w} MuzzleFX\n'
    d = ersetze(d, r'^(    DefaultConditionState[ \t]*\n\s*Model[^\n]*\n)', lambda m: m[1] + zeilen)
    # zweite Waffe: aus demselben Lauf, nicht das Messer oder der Wurf des Originals
    d = re.sub(r'\bAIHERO_(?:ATC2?|IATC[12])\b', 'AIHERO_ATA', d)
    return re.sub(r'\bAIRngr_ATB\b', 'AIRngr_ATA', d)


def einheit(ini, v, e):
    koerper, quelle, modell, preis, zeit, leben, sicht, gross, dazu = WERTE[e]
    kommando = e == TRUPPE[v][2]
    s = original(ini, 'Object', f'{v}ChinaInfantry{koerper}')
    s = re.sub(r'^  Draw\b.*?^  End[ \t]*\n', '@BILD@', s, count=1, flags=re.S | re.M)
    if re.search(r'^  Draw\b', s, re.M):
        fehler(f'{v}{koerper}: zweites Draw-Modul')
    s = ersetze(s, r'^Object[ \t]+[^\n]*', f'Object {v}{N}{e}\n  Scale = {gross}')
    s = re.sub(r'^  (?:UpgradeCameo\d|SoundStealth\w+)\s*=[^\n]*\n', '', s, flags=re.M)
    s = feld(feld(feld(s, 'SelectPortrait', 'JCISymbol' + e), 'ButtonImage', 'JCISymbol' + e), 'DisplayName', f'OBJECT:{N}{e}')
    s = re.sub(r'^  WeaponSet\b.*?^  End[ \t]*\n', '', s, flags=re.S | re.M)
    horde = not kommando and e != 'Mechaniker'
    cameo = ['Upgrade_Fanaticism' if v == 'Infa_' else 'Upgrade_Nationalism'] if horde else []
    cameo += [AUFRUESTUNG[e]] if e in AUFRUESTUNG else ['Upgrade_ChinaSubliminalMessaging'] if e == 'Fahnentraeger' else []
    satz = ''.join(f'  UpgradeCameo{i} = {c}\n' for i, c in enumerate(cameo, 1))
    if e != 'Mechaniker':
        satz += f'  WeaponSet\n    Conditions = None\n    Weapon = PRIMARY {N}{e}\n'
        satz += f'    Weapon = SECONDARY {N}{e}Zwei\n    AutoChooseSources = SECONDARY NONE\n  End\n' if e in ZWEI else '  End\n'
    s = ersetze(s, r'^(  DisplayName\b)', lambda m: satz + m[1])
    s = ersetze(s, r'^  Prerequisites\b.*?\n  End[ \t]*\n'.replace('.*?', r'(?:.|\n)*?'), f'  Prerequisites\n    Object = {v}ChinaBarracks\n'
                + (f'    Object = {v}{dazu}\n' if dazu else '') + '  End\n')
    for f, w in (('BuildCost', preis), ('BuildTime', f'{zeit}.0'), ('VisionRange', sicht), ('CommandSet', f'{N}{e}CommandSet'),
                 ('MaxHealth', f'{leben}.0'), ('InitialHealth', f'{leben}.0')):
        s = feld(s, f, w)
    s = ohne_modul(s, r'CaptureBuilding|SpecialAbility|HackInternet|StealthUpdate')
    neu = ''
    if not horde:
        s = ohne_modul(s, 'HordeUpdate')
    if e in AUFRUESTUNG:
        neu += f'  Behavior = WeaponBonusUpgrade ModuleTag_Munition\n    TriggeredBy = {AUFRUESTUNG[e]}\n  End\n'
    if kommando:
        s = re.sub(r'^  MaxSimultaneousOfType[^\n]*\n', '', s, flags=re.M)
        s = ersetze(s, r'^(  BuildTime[^\n]*\n)', lambda m: m[1] + '  MaxSimultaneousOfType = 1\n')
        s = feld(s, 'CrushableLevel', 2)
        s = feld(s, 'ExperienceValue', '50 100 150 400')
        s = feld(s, 'ExperienceRequired', '0 150 450 900')
        s = ohne_modul(s, 'VeterancyGainCreate')
        s = s.replace(' CANNOT_RETALIATE', '')
        s = s if re.search(r'^\s*KindOf\s*=.*\bHERO\b', s, re.M) else ersetze(s, r'^(  KindOf\s*=\s*PRELOAD)', r'\1 HERO')
    if e == 'Tigerin':
        s = feld(feld(s, 'AutoAcquireEnemiesWhenIdle', 'Yes'), 'VoiceAttack', 'BlackLotusVoiceMove')
        s = ersetze(s, r'^(  KindOf\s*=\s*PRELOAD)', r'\1 ATTACK_NEEDS_LINE_OF_SIGHT')
    if e in WURF:
        s = s.replace(' ATTACK_NEEDS_LINE_OF_SIGHT', '')
    if e == 'Mechaniker':
        s = re.sub(r' (?:MONEY_HACKER|IGNORES_SELECT_ALL|CAN_ATTACK)\b', '', s)
        s = re.sub(r'^    (?:UnitPack|UnitUnpack|UnitCashPing|VoiceHackInternet)\b[^\n]*\n', '', s, flags=re.M)
        s = re.sub(r'^  VoiceTaskComplete\b[^\n]*\n', '', s, flags=re.M)
        #  das Denkmodul muss vor der Fortbewegung stehen, sonst lehnt das Spiel die Datei ab
        s = ersetze(s, r'^  Locomotor\b', '  Behavior = AIUpdateInterface ModuleTag_Denken\n    AutoAcquireEnemiesWhenIdle = No\n  End\n  Locomotor')
        neu += '''  Behavior = AutoHealBehavior ModuleTag_Werkzeug
    HealingAmount = 12
    HealingDelay = 1000
    Radius = 100.0
    KindOf = VEHICLE
    ForbiddenKindOf = AIRCRAFT
    StartsActive = Yes
    SkipSelfForHealing = Yes
  End
'''
    if e == 'Fahnentraeger':
        neu += '''  Behavior = PropagandaTowerBehavior ModuleTag_Fahne
    Radius = 120.0
    DelayBetweenUpdates = 2000
    HealPercentEachSecond = 1%
    PulseFX = FX_HelixPropagandaTowerPropagandaPulse
    UpgradeRequired = Upgrade_ChinaSubliminalMessaging
    UpgradedHealPercentEachSecond = 2%
    UpgradedPulseFX = FX_HelixPropagandaTowerSubliminalPulse
  End
'''
    if e == 'Stahlfaust':
        s = feld(s, 'Armor', N + 'Exoskelett')
        s = ersetze(s, r'SET_NORMAL MissileDefenderLocomotor', 'SET_NORMAL BasicHumanLocomotor')
    if e == 'Sturmgardist':
        s = ersetze(s, r'^(\s*Armor\s*=\s*)InfGen_HumanArmor\b', rf'\1{N}Schild')
    if v == 'Nuke_':
        s = feld(s, 'Armor', 'HazMatHumanArmor')
    if e == 'Sonne':
        for a, b in (('Select', 'Select'), ('Create', 'Create'), ('Move', 'Move'), ('Attack', 'Hack'), ('Garrison', 'Garrison'), ('Fear', 'Fear')):
            s = re.sub(rf'\bTankHunterVoice{a}\b', 'HackerVoice' + b, s)
    s = ersetze(s, r'^  Geometry\s*=', lambda m: neu + m[0])
    if not re.search(rf'^\s*Side\s*=\s*{GENERAELE[v][0]}\s*$', s, re.M):
        fehler(f'{v}{e}: falsche Seite')
    return s.replace('@BILD@', zeichnung(ini, e), 1) + '\n'


def geschosse():
    return ''.join(f'''Object {N}{n}
  Draw = W3DModelDraw ModuleTag_01
    DefaultConditionState
      Model = {m}
    End
  End
  EditorSorting = SYSTEM
  Scale = {g}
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
    Mass = 1.0
  End
  Behavior = DumbProjectileBehavior ModuleTag_05
    DetonateCallsKill = Yes
    FirstHeight = {h1}
    SecondHeight = {h2}
    FirstPercentIndent = 30%
    SecondPercentIndent = 70%
    FlightPathAdjustDistPerSecond = 0
  End
  Geometry = Sphere
  GeometryIsSmall = Yes
  GeometryMajorRadius = 1.0
End

''' for n, m, g, h1, h2 in (('Granate', 'JCIGGRAN', 1.0, 22, 26), ('Urangranate', 'JCIGURAN', 1.0, 80, 120), ('Sonnenkugel', 'JCIGSONN', 1.0, 45, 60)))


def strahl(ini):
    """Bläulicher Strahl des Strahlenschützen."""
    t = ersetze(original(ini, 'Object', 'Lazr_CrusaderLaserBeam'), r'^Object[^\n]*', f'Object {N}Strahl')
    t = feld(feld(feld(t, 'InnerColor', 'R:20 G:90 B:110 A:100'), 'OuterColor', 'R:10 G:60 B:100 A:0'), 'OuterBeamWidth', 7)
    return feld(feld(t, 'MuzzleParticleSystem', 'GenericBlueLaserFlare'), 'TargetParticleSystem', 'GenericBlueLaserFlare')


def waffen():
    bonus = dict(WeaponBonus='PLAYER_UPGRADE DAMAGE 125%')
    kugel = dict(PrimaryDamageRadius='0.0', DeathType='NORMAL', WeaponSpeed='999999.0', ProjectileObject='NONE', RadiusDamageAffects=ALLE,
                 FireFX='WeaponFX_GenericMachineGunFire', VeterancyFireFX='HEROIC WeaponFX_GenericMachineGunFireWithRedTracers')
    gatling = {**kugel, 'FireFX': 'WeaponFX_GattlingTankMachineGunFire', 'VeterancyFireFX': 'HEROIC WeaponFX_GattlingTankMachineGunFireWithRedTracers'}
    flamme = dict(PrimaryDamageRadius='5.0', SecondaryDamage='1.0', SecondaryDamageRadius='10.0', DamageType='FLAME', DeathType='BURNED', WeaponSpeed='600',
                  ProjectileObject=N + 'Flamme', FireFX='WeaponFX_DragonTankFlameWeapon', ProjectileDetonationFX='WeaponFX_DragonTankMissileDetonation',
                  FireSound='DragonTankWeaponLoop', FireSoundLoopTime='80', RadiusDamageAffects=ALLE, DelayBetweenShots='40', ProjectileStreamName='FlamethrowerProjectileStream',
                  ProjectileCollidesWith='ENEMIES STRUCTURES WALLS SHRUBBERY', AllowAttackGarrisonedBldgs='Yes')
    bogen = dict(RadiusDamageAffects=ALLE, DamageType='EXPLOSION', DeathType='EXPLODED', ProjectileCollidesWith='STRUCTURES WALLS',
                 AllowAttackGarrisonedBldgs='Yes', AutoReloadsClip='Yes')
    kanone = dict(PrimaryDamageRadius='5.0', DamageType='ARMOR_PIERCING', DeathType='NORMAL', WeaponSpeed='400', ProjectileObject='BattleMasterTankShell',
                  FireFX='WeaponFX_GenericTankGunNoTracerSmall', VeterancyFireFX='HEROIC WeaponFX_HeroicGenericTankGunNoTracerSmall',
                  ProjectileDetonationFX='WeaponFX_GenericTankShellDetonation', FireSound='BattlemasterTankWeapon', RadiusDamageAffects=ALLE,
                  ProjectileCollidesWith='STRUCTURES WALLS', ClipSize='0', ClipReloadTime='0')
    rakete = dict(ProjectileObject='TankHunterMissile', ProjectileExhaust='MissileExhaust', VeterancyProjectileExhaust='HEROIC HeroicMissileExhaust',
                  RadiusDamageAffects=ALLE, DeathType='EXPLODED', WeaponSpeed='600', MinimumAttackRange='10.0', AutoReloadsClip='Yes', FireSound='TankHunterWeapon',
                  FireFX='FX_BuggyMissileIgnition', ProjectileDetonationFX='WeaponFX_RocketBuggyMissileDetonation', ProjectileCollidesWith='STRUCTURES',
                  AntiAirborneVehicle='Yes')
    a = waffe(N + 'Flammenwerfer', PrimaryDamage='4.0', AttackRange='75.0', **flamme, ClipSize='25', ClipReloadTime='400', **bonus)
    a += waffe(N + 'Fahnentraeger', **kugel, PrimaryDamage='12.0', AttackRange='100.0', DamageType='SMALL_ARMS', FireSound='RedGuardWeapon',
               DelayBetweenShots='1000', ClipSize='0', ClipReloadTime='0', PreAttackDelay='1538', PreAttackType='PER_ATTACK')
    a += waffe(N + 'Tigerin', **gatling, PrimaryDamage='12.0', AttackRange='175.0', DamageType='GATTLING', FireSound='RedGuardMinigunnerWeapon',
               DelayBetweenShots='100', ClipSize='20', ClipReloadTime='600', **bonus)
    a += waffe(N + 'TigerinZwei', **gatling, PrimaryDamage='24.0', AttackRange='200.0', DamageType='ARMOR_PIERCING', FireSound='GattlingTankWeapon',
               DelayBetweenShots='80', ClipSize='16', ClipReloadTime='15000', AutoReloadsClip='Yes', **bonus)
    a += waffe(N + 'Panzerknacker', **kanone, PrimaryDamage='90.0', ScatterRadiusVsInfantry='12.0', AttackRange='190.0', MinimumAttackRange='10.0',
               DelayBetweenShots='3500', **bonus)
    a += waffe(N + 'Stahlfaust', **kanone, PrimaryDamage='32.0', ScatterRadiusVsInfantry='4.0', AttackRange='150.0', DelayBetweenShots='600', **bonus)
    a += waffe(N + 'StahlfaustZwei', **rakete, PrimaryDamage='70.0', PrimaryDamageRadius='10.0', AttackRange='200.0', DamageType='INFANTRY_MISSILE',
               ScatterRadius='5.0', DelayBetweenShots='250', ClipSize='4', ClipReloadTime='15000', **bonus)
    a += waffe(N + 'Sturmgardist', **kugel, PrimaryDamage='5.0', AttackRange='90.0', DamageType='SMALL_ARMS', FireSound='RedGuardWeapon',
               DelayBetweenShots='120', ClipSize='12', ClipReloadTime='700', PreAttackDelay='700', PreAttackType='PER_ATTACK', **bonus)
    a += waffe(N + 'Granatschuetze', **bogen, PrimaryDamage='32.0', PrimaryDamageRadius='10.0', SecondaryDamage='12.0', SecondaryDamageRadius='22.0',
               AttackRange='170.0', MinimumAttackRange='25.0', WeaponSpeed='200', ProjectileObject=N + 'Granate', ScatterRadius='6.0',
               FireSound='RangerFlashBangWeapon', ProjectileDetonationFX='WeaponFX_RocketBuggyMissileDetonation', DelayBetweenShots='450',
               ClipSize='4', ClipReloadTime='2800')
    a += waffe(N + 'Drache', PrimaryDamage='7.0', AttackRange='95.0', **flamme, ClipSize='30', ClipReloadTime='300', **bonus)
    a += waffe(N + 'DracheZwei', **rakete, PrimaryDamage='40.0', PrimaryDamageRadius='14.0', AttackRange='200.0', DamageType='EXPLOSION',
               ScatterRadius='14.0', DelayBetweenShots='150', ClipSize='8', ClipReloadTime='20000')
    a += waffe(N + 'Strahlenschuetze', PrimaryDamage='14.0', PrimaryDamageRadius='0.0', AttackRange='120.0', DamageType='RADIATION', DeathType='NORMAL',
               WeaponSpeed='999999.0', ProjectileObject='NONE', RadiusDamageAffects=ALLE, FireSound='PaladinPointDefenseLaserPulse',
               LaserName=N + 'Strahl', LaserBoneName='MUZZLE01', DelayBetweenShots='600', ClipSize='0', ClipReloadTime='0', **bonus)
    a += waffe(N + 'Uranwerfer', **bogen, PrimaryDamage='50.0', PrimaryDamageRadius='15.0', SecondaryDamage='15.0', SecondaryDamageRadius='28.0',
               AttackRange='240.0', MinimumAttackRange='70.0', WeaponSpeed='150', ProjectileObject=N + 'Urangranate', ScatterRadius='10.0',
               FireFX='WeaponFX_GenericTankGunNoTracerSmall', FireSound='RangerFlashBangWeapon', ProjectileDetonationFX='WeaponFX_RocketBuggyMissileDetonation',
               ProjectileDetonationOCL='Nuke_OCL_RadiationFieldSmall', DelayBetweenShots='0', ClipSize='1', ClipReloadTime='5500', **bonus)
    a += waffe(N + 'Sonne', **bogen, PrimaryDamage='120.0', PrimaryDamageRadius='22.0', SecondaryDamage='40.0', SecondaryDamageRadius='42.0',
               AttackRange='225.0', MinimumAttackRange='50.0', WeaponSpeed='180', ProjectileObject=N + 'Sonnenkugel', FireSound='TankHunterWeapon',
               ProjectileDetonationFX='Nuke_WeaponFX_NapalmMissileDetonation', ProjectileDetonationOCL='Nuke_OCL_RadiationFieldSmall', DelayBetweenShots='0',
               ClipSize='1', ClipReloadTime='7000', **bonus)
    a += waffe(N + 'SonneZwei', **bogen, PrimaryDamage='350.0', PrimaryDamageRadius='45.0', SecondaryDamage='80.0', SecondaryDamageRadius='70.0',
               AttackRange='260.0', MinimumAttackRange='110.0', WeaponSpeed='150', ProjectileObject=N + 'Sonnenkugel', FireSound='TankHunterWeapon',
               ProjectileDetonationFX='WeaponFX_NukeCannon', ProjectileDetonationOCL='OCL_RadiationFieldMedium', DelayBetweenShots='0', ClipSize='1',
               ClipReloadTime='60000')
    return a


def panzerungen(ini):
    """Schild (hält Kugeln und Splitter ab) und Exoskelett (dazu Feuer und Überfahren, dafür wirken Panzerwaffen)."""
    aus = ''
    for quelle, name, werte in (('InfGen_HumanArmor', 'Schild', dict(SMALL_ARMS=55, GATTLING=55, COMANCHE_VULCAN=60, EXPLOSION=75, FLAME=110, SNIPER=120)),
                                ('HumanArmor', 'Exoskelett', dict(SMALL_ARMS=45, GATTLING=45, COMANCHE_VULCAN=50, EXPLOSION=80, FLAME=60, SNIPER=60, CRUSH=100,
                                                                  ARMOR_PIERCING=45, INFANTRY_MISSILE=50, POISON=40, RADIATION=60))):
        t = original(ini, 'Armor', quelle)
        t = re.sub(rf'^\s*Armor\s*=\s*(?:{"|".join(werte)})\b[^\n]*\n', '', t, flags=re.M)
        aus += ersetze(t, r'^Armor[ \t]+\S+[^\n]*\n', f'Armor {N}{name}\n' + ''.join(f'  Armor = {k} {w}%\n' for k, w in werte.items()), hoechstens=1) + '\n'
    return aus


def knoepfe():
    aus = ''
    for v in GENERAELE:
        for e in TRUPPE[v]:
            aus += block('CommandButton', f'{v}Command_JudgementBaueChinaInf{e}', Command='UNIT_BUILD', Object=f'{v}{N}{e}', TextLabel=f'CONTROLBAR:{N}{e}',
                         ButtonImage='JCISymbol' + e, ButtonBorderType='BUILD', DescriptLabel=f'CONTROLBAR:ToolTip{N}{e}')
    for e, z in (('Tigerin', 'SSBarrage2'), ('Stahlfaust', 'SSBarrage'), ('Drache', 'SSBlackNapalm'), ('Sonne', 'SNNukeLaunch')):
        aus += block('CommandButton', f'Command_{N}{e}Zwei', Command='FIRE_WEAPON', WeaponSlot='SECONDARY',
                     Options='OK_FOR_MULTI_SELECT NEED_TARGET_ENEMY_OBJECT NEED_TARGET_NEUTRAL_OBJECT NEED_TARGET_POS CONTEXTMODE_COMMAND',
                     TextLabel=f'CONTROLBAR:{N}{e}Zwei', ButtonImage=z, CursorName='Target', InvalidCursorName='GenericInvalid', ButtonBorderType='ACTION',
                     DescriptLabel=f'CONTROLBAR:ToolTip{N}{e}Zwei')
    return aus


def knopfleisten():
    return ''.join(f'CommandSet {N}{e}CommandSet\n' + (f'  1 = Command_{N}{e}Zwei\n' if e in ZWEI else '')
                   + ('' if e == 'Mechaniker' else '  11 = Command_AttackMove\n') + '  13 = Command_Guard\n  14 = Command_Stop\nEnd\n\n'
                   for v in GENERAELE for e in TRUPPE[v])


def vorhandene(text):
    """Setzt in einer Objektdatei des Originals die neuen Figuren ein; Filmszenen und Endgegner tragen die Fassung Chinas."""
    def tausch(m):
        s = m[0]
        t = re.fullmatch(r'(?:CINE_)?(Tank_|Infa_|Nuke_)?China(Infantry\w+)|Boss_(Infantry\w+)', m[2])
        if not t:
            return s
        f = F[t[1] or '']
        art = (t[2] or t[3])[len('Infantry'):]
        if art not in ZEICHEN and art not in ('Officer', 'Agent', 'ParadeRedGuard'):   # der Endgegner hat auch amerikanische Soldaten
            return s

        def modell(k):
            neu = MODELLE.get(k[2].lower())
            return k[1] + neu[0] + (f if neu[1] else '') if neu else k[0]
        s, _ = re.subn(r'^(\s*Model\s*=\s*)(\S+)', modell, s, flags=re.M)
        if not re.search(r'^\s*Model\s*=\s*JCI', s, re.M):
            return m[0]
        s = re.sub(r'^(Object(?:Reskin)?[ \t]+[^\n]*\n)', rf'\1  Scale = {GROESSE}\n', s, count=1)
        z = ZEICHEN.get(art)
        if z:
            s = re.sub(r'^(  (?:SelectPortrait|ButtonImage)\s*=\s*)\S+', rf'\g<1>JCISymbol{z}{f}', s, flags=re.M)
        elif art in ('Officer', 'Agent') and not re.search(r'^\s*SelectPortrait', s, re.M):
            z = {'Officer': 'Offizier', 'Agent': 'Agent'}[art]
            s = s.replace(f'  Scale = {GROESSE}\n', f'  Scale = {GROESSE}\n  SelectPortrait = JCISymbol{z}\n  ButtonImage = JCISymbol{z}\n', 1)
        return s
    return re.sub(r'^(Object|ObjectReskin)[ \t]+(\S+)[^\n]*\n.*?^End\b', tausch, text, flags=re.S | re.M)


def flammen(ini):
    """Flammen aus der Hand: die Mündung liegt höher als ein Panzer, deshalb zielen sie nach unten auf das Ziel, statt darüber hinwegzufliegen."""
    aus = ''
    for art in ('', 'Upgraded'):
        t = original(ini, 'Object', 'DragonTankFlameProjectile' + art)
        t = ersetze(t, r'^Object[ \t]+[^\n]*', f'Object {N}Flamme{"Napalm" if art else ""}')
        aus += ersetze(t, r'^(\s*TryToFollowTarget\s*=[^\n]*\n)', lambda m: m[1] + '    AimDownAtTarget = Yes\n') + '\n'
    return aus


def build_files(ini, dateien=None):
    """dateien: was schon für die .big bereitliegt; geänderte Originale werden dort weiter geändert."""
    dateien = dateien or {}
    aus, zahl = {}, 0
    for n, t in ini.items():
        if not n.lower().startswith(P.lower() + 'object\\'):
            continue
        n = next((d for d in dateien if d.lower() == n.lower()), n)
        alt = dateien.get(n, t)
        neu = vorhandene(alt)
        if neu != alt:
            aus[n] = neu
            zahl += len(re.findall(rf'^  Scale = {GROESSE}$', neu, re.M)) - len(re.findall(rf'^  Scale = {GROESSE}$', alt, re.M))
    if zahl < 24:
        fehler(f'nur {zahl} vorhandene Figuren gefunden')

    n, t = lies('CommandButton.ini', dateien, ini)

    def knopf(m):
        o = re.search(r'^\s*Object\s*=\s*(?:(Tank_|Infa_|Nuke_)?China|Boss_)Infantry(\w+)', m[0], re.M)
        z = o and ZEICHEN.get(o[2])
        return re.sub(r'^(\s*ButtonImage\s*=\s*)\S+', rf'\g<1>JCISymbol{z}{F[o[1] or ""]}', m[0], flags=re.M) if z else m[0]
    aus[n] = re.sub(r'^CommandButton\b.*?^End\b', knopf, t, flags=re.S | re.M)
    n, t = lies('CommandSet.ini', dateien, ini)
    for v in GENERAELE:
        for name in ('', 'Upgrade'):
            t = leiste(t, f'{v}ChinaBarracksCommandSet{name}', {p: f'{v}Command_JudgementBaueChinaInf{e}' for p, e in zip(PLATZ, TRUPPE[v])})
    aus[n] = t
    k = '; Chinas Infanterie, erzeugt von GameData/Judgement/china_infanterie.py\n\n'
    d = '\\JudgementChinaInfanterie.ini'
    objekte = geschosse() + flammen(ini) + strahl(ini) + '\n' + '\n'.join(einheit(ini, v, e) for v in GENERAELE for e in TRUPPE[v])
    bilder = ''.join(bild('JCISymbol' + s, 'JCISYMB.tga', i % 8 * 256, i // 8 * 204, 256, 204, 2048, 1024) for i, s in enumerate(SYMBOLE))
    aus.update({P + a + d: k + x for a, x in (('Object', objekte), ('Weapon', waffen()), ('Armor', panzerungen(ini)), ('CommandButton', knoepfe()),
                                              ('CommandSet', knopfleisten()), ('MappedImages\\HandCreated', bilder))})
    return aus
