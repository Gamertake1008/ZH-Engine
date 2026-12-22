"""GLA-Infanterie: drei neue Einheiten je Fraktion (Truppe, Spezialeinheit, Kommando) und neue, etwas größere Figuren
für die vorhandene Infanterie.

Die neuen Einheiten entstehen beim Bauen aus Einheiten des Originals: der Körper (Panzerung, Tode, Upgrades der Fraktion)
aus Rebell, Jarmen Kell oder Terrorist derselben Fraktion, das Bild (Bewegungen) aus der Einheit, deren Skelett die Figur
benutzt. So bleiben Tarnung, Milzbrand und die Selbstmord-Aufrüstung der Generäle von selbst richtig.
Die Modelle liegen in GlaInfanterieZH.big (scripts/models/gla_inf), das Mündungsfeuer kommt aus den Dateien des Spiels.
"""
import re

from gla_luft import original, waffe

SEITEN = ('', 'Chem_', 'Slth_', 'Demo_')
KURZ = {'': '', 'Chem_': 'T', 'Slth_': 'S', 'Demo_': 'D'}
GROESSE = 1.2     # so viel größer als im Original wird jede Figur gezeichnet; die Spielregeln bleiben gleich
TRUPPE = {'': ('MgSchuetze', 'Moerser', 'Loewe'), 'Chem_': ('Sprueher', 'Giftwerfer', 'Skorpion'),
          'Slth_': ('Scharfschuetze', 'Schatten', 'Phantom'), 'Demo_': ('Grenadier', 'Fasslaeufer', 'Sprengmeister')}
# Reihenfolge der Felder in JGISYMB.tga, wie REIHE in scripts/models/gla_inf/infsymbole.py
ALTE = ('Rebel', 'TunnelDefender', 'Terrorist', 'JarmenKell', 'Hijacker', 'Saboteur', 'Worker', 'StingerSoldier')
SYMBOLE = ([e for v in SEITEN for e in TRUPPE[v]]
           + [a + KURZ[v] for a in ALTE for v in SEITEN if v != 'Chem_' or a not in ('Hijacker', 'Saboteur')])
PLATZ = {'': (9, 10, 12), 'Chem_': (5, 7, 8), 'Slth_': (8, 9, 10), 'Demo_': (5, 7, 9)}   # freie Plätze in der Kaserne
# Original-Modell -> neues Modell; Fraktionen hängen T, S oder D an (nicht beim Mob)
MODELLE = {'uirgrd_skn': 'JGIREB', 'uirgrdtox_skn': 'JGIREB', 'uirgrd_f_skn': 'JGIREBF', 'uirgrdtoxf_skn': 'JGIREBF',
           'uitunf_skn': 'JGIRPG', 'uitunf_skn2': 'JGIRPG', 'uitunftox_skn': 'JGIRPG', 'uitrst_skn': 'JGITERR',
           'uihero_skn': 'JGIKELL', 'uihjck_skn': 'JGIENTF', 'uisabotr_skn': 'JGISABO', 'uiwrkr_skn': 'JGIARB',
           'uismsd_skn': 'JGISTING', **{f'uimob0{i}_skn': f'JGIMOB{i}' for i in range(1, 6)}}
ALLE = 'ALLIES ENEMIES NEUTRALS'

#   Einheit: (Körper, Bild von, Modell, Preis, Bauzeit, Leben, Sicht, zusätzliche Voraussetzung)
WERTE = {
    'MgSchuetze': ('Rebel', 'GLAInfantryRebel', 'JGIMG', 300, 8, 150, 175, None),
    'Moerser': ('Rebel', 'GLAInfantryTunnelDefender', 'JGIMOER', 500, 10, 120, 200, 'GLAArmsDealer'),
    'Loewe': ('JarmenKell', 'AmericaInfantryColonelBurton', 'JGILOEWE', 1500, 20, 300, 200, 'GLAPalace'),
    'Sprueher': ('Rebel', 'GLAInfantryRebel', 'JGISPRUE', 350, 8, 160, 150, None),
    'Giftwerfer': ('Rebel', 'GLAInfantryAngryMobMolotov02', 'JGIWERF', 450, 10, 140, 175, 'GLAArmsDealer'),
    'Skorpion': ('JarmenKell', 'GLAInfantryJarmenKell', 'JGISKORP', 1500, 20, 220, 225, 'GLAPalace'),
    'Scharfschuetze': ('Rebel', 'AmericaInfantryPathfinder', 'JGISCHARF', 600, 12, 100, 250, 'GLAArmsDealer'),
    'Schatten': ('Rebel', 'AmericaInfantryColonelBurton', 'JGISCHATT', 400, 9, 130, 200, None),
    'Phantom': ('JarmenKell', 'AmericaInfantryColonelBurton', 'JGIPHAN', 1500, 20, 200, 225, 'GLAPalace'),
    'Grenadier': ('Rebel', 'GLAInfantryJarmenKell', 'JGIGREN', 350, 8, 140, 175, None),
    'Fasslaeufer': ('Terrorist', 'GLAInfantryTerrorist', 'JGIFASS', 400, 9, 180, 150, 'GLAArmsDealer'),
    'Sprengmeister': ('JarmenKell', 'GLAInfantryTunnelDefender', 'JGISPRENG', 1500, 20, 260, 225, 'GLAPalace'),
}
STIMME = {'Moerser': 'RPGTrooper', 'Giftwerfer': 'ToxinRPGTrooper', 'Scharfschuetze': None, 'Grenadier': 'RPGTrooper'}
RAKETEN = ('Moerser', 'Grenadier', 'Sprengmeister')    # Schaden steigt mit AP-Raketen statt mit AP-Munition
LADUNGEN = ('Phantom', 'Sprengmeister')

GESCHOSSE = (('Moersergranate', 'JGGGRAN', 90, 130), ('Granate', 'JGGGRAN', 18, 18), ('Giftkanister', 'JGGFASST', 25, 25))


def ersetze(text, muster, neu, mindestens=1):
    text, n = re.subn(muster, neu, text, flags=re.M)
    if n < mindestens:
        raise SystemExit(f'gla_infanterie: {muster} nicht gefunden')
    return text


def ohne_modul(text, muster):
    """Nimmt alle Module heraus, deren Text zum Muster passt."""
    return re.sub(r'^[ \t]+(?:Behavior|ClientUpdate)\b.*?^[ \t]+End[ \t]*\n', lambda m: '' if re.search(muster, m.group(0)) else m.group(0),
                  text, flags=re.S | re.M)


def bild(ini, quelle, modell, e):
    s = original(ini, 'Object', quelle)
    d = re.search(r'^  Draw\b.*?^  End[ \t]*\n', s, re.S | re.M).group(0)
    d = re.sub(r'[ \t]*;[^\n]*', '', d)
    # Zustände mit der Flagge gehören nur dem Rebellen (Gebäude besetzen)
    d = re.sub(r'^    (?:ConditionState|TransitionState)\b(?:(?!^    End).)*?_F_SK(?:(?!^    End).)*^    End[ \t]*\n', '', d, flags=re.S | re.M)
    d = re.sub(r'^    AliasConditionState\s*=\s*(?:UNPACKING|RAISING_FLAG|PACKING) REALLYDAMAGED[ \t]*\n', '', d, flags=re.M) \
        if '_F_SK' in s else d
    d = ersetze(d, r'^(\s*Model\s*=\s*)\S+', rf'\g<1>{modell}')
    if e == 'Giftwerfer':            # der Mob wirft mit der zweiten Waffe, diese Einheit mit der ersten
        d = re.sub(r'\b((?:PREATTACK|FIRING|BETWEEN_FIRING_SHOTS|RELOADING))_B\b', r'\1_A', d)
        d = ersetze(d, r'^(\s*)WeaponFireFXBone\s*=\s*SECONDARY (.*)$', r'\1WeaponFireFXBone = PRIMARY \2\n\1WeaponLaunchBone = PRIMARY \2')
    if e == 'Loewe':                 # zweite Waffe: Raketen über der Schulter, nicht das Messer des Originals
        d = re.sub(r'\bAIHERO_(?:ATC2?|IATC[12])\b', 'AIHERO_ATA', d)
        d = ersetze(d, r'^(\s*)WeaponMuzzleFlash\s*=\s*SECONDARY NONE[ \t]*$',
                    r'\1WeaponFireFXBone = SECONDARY Muzzle\n\1WeaponLaunchBone = SECONDARY Muzzle')
    if e == 'Skorpion':
        d = ersetze(d, r'^(\s*)(WeaponMuzzleFlash\s*=\s*PRIMARY MuzzleFX)[ \t]*$', r'\1\2\n\1WeaponLaunchBone = SECONDARY Muzzle')
    if e == 'Grenadier':
        d = ersetze(d, r'^(\s*)(WeaponMuzzleFlash\s*=\s*PRIMARY MuzzleFX)[ \t]*$', r'\1\2\n\1WeaponLaunchBone = PRIMARY Muzzle')
    if e == 'Sprengmeister':         # Ladung anbringen: dieses Skelett hat dafür nur die Ruhebewegung
        d = d[:d.rindex('  End')] + ('    ConditionState = UNPACKING\n      Animation = UITunF_SKL.UITunF_IDA\n      AnimationMode = LOOP\n    End\n'
                                     '    AliasConditionState = MOVING UNPACKING\n  End\n')
    return d


def waffensatz(v, e):
    n = 'JudgementGlaInf' + e
    kommando = e == TRUPPE[v][2]
    selbst = v == 'Demo_' and e != 'Fasslaeufer'
    saetze = ''
    for bedingung, gamma in ((('None', ''), ('PLAYER_UPGRADE', 'Gamma')) if v == 'Chem_' else (('None', ''),)):
        saetze += f'  WeaponSet\n    Conditions = {bedingung}\n    Weapon = PRIMARY {n}{gamma}\n'
        if e in ('Loewe', 'Skorpion'):
            saetze += f'    Weapon = SECONDARY {n}Zwei{gamma}\n    AutoChooseSources = SECONDARY NONE\n'
        elif e == 'Phantom':
            saetze += '    Weapon = SECONDARY GLAJarmenKellVehiclePilotSniperRifle\n    AutoChooseSources = SECONDARY NONE\n'
        if selbst:
            saetze += '    Weapon = TERTIARY TerroristSuicideNotARealWeapon\n    AutoChooseSources = TERTIARY NONE\n'
        saetze += '  End\n'
    return saetze if e != 'Fasslaeufer' else '  WeaponSet\n    Conditions = None\n    Weapon = PRIMARY TerroristSuicideWeapon\n  End\n'


def ladungen(ini):
    """Zeit- und Fernzündladungen, wie sie der Kell des Sprengstoff-Generals hat."""
    s = original(ini, 'Object', 'Demo_GLAInfantryJarmenKell')
    m = [x for x in re.findall(r'^  Behavior\b.*?^  End[ \t]*\n', s, re.S | re.M) if 'Demo_SpecialAbility' in x]
    if len(m) != 4:
        raise SystemExit('gla_infanterie: Ladungen von Demo_GLAInfantryJarmenKell nicht gefunden')
    aus = ''
    for i, x in enumerate(m):
        x = re.sub(r'ModuleTag_\w+', f'ModuleTag_Ladung{i}', x, count=1)
        aus += x.replace('UnpackSound = DemoKellVoiceAttackDemo', 'UnpackSound = ColonelBurtonPlantCharge')
    return aus


def einheit(ini, v, e):
    koerper, quelle, modell, preis, zeit, leben, sicht, dazu = WERTE[e]
    side = original(ini, 'Object', f'{v}GLAInfantryRebel')
    side = re.search(r'^\s*Side\s*=\s*(\S+)', side, re.M).group(1)
    kommando = e == TRUPPE[v][2]
    s = re.sub(r'[ \t]*;[^\n]*', '', original(ini, 'Object', f'{v}GLAInfantry{koerper}'))
    s = re.sub(r'^  Draw\b.*?^  End[ \t]*\n', '@BILD@', s, count=1, flags=re.S | re.M)
    s = re.sub(r'^  Draw\b.*?^  End[ \t]*\n', '', s, flags=re.S | re.M)
    s = ersetze(s, r'^Object\s+\S+.*$', f'Object {v}JudgementGlaInf{e}\n  Scale = {GROESSE}')
    s = re.sub(r'^  UpgradeCameo\d\s*=\s*(?:Upgrade_InfantryCaptureBuilding|Upgrade_GLAInfantryRebelBoobyTrapAttack)[ \t]*\n', '', s, flags=re.M)
    s = ersetze(s, r'^(  SelectPortrait\s*=\s*)\S+', rf'\g<1>JGISymbol{e}')
    s = ersetze(s, r'^(  ButtonImage\s*=\s*)\S+', rf'\g<1>JGISymbol{e}')
    s = ersetze(s, r'^(  DisplayName\s*=\s*)\S+', rf'\g<1>OBJECT:JudgementGlaInf{e}')
    s = ersetze(s, r'^[ \t]+WeaponSet\b(?:.|\n)*?^[ \t]+End[ \t]*\n', '@WAFFEN@')
    s = s.replace('@WAFFEN@', waffensatz(v, e), 1).replace('@WAFFEN@', '')
    s = ersetze(s, r'^  Prerequisites\b(?:.|\n)*?^  End[ \t]*\n', f'  Prerequisites\n    Object = {v}GLABarracks\n'
                + (f'    Object = {v}{dazu}\n' if dazu else '') + '  End\n')
    for feld, wert in (('BuildCost', preis), ('BuildTime', f'{zeit}.0'), ('VisionRange', sicht), ('CommandSet', f'{v}JudgementGlaInf{e}CommandSet')):
        s = ersetze(s, rf'^(  {feld}\s*=\s*)\S+', rf'\g<1>{wert}')
    s = ersetze(s, r'^(    (?:MaxHealth|InitialHealth)\s*=\s*)\S+', rf'\g<1>{leben}.0', 2)
    s = ohne_modul(s, 'CaptureBuilding|BoobyTrap|ConvertToCarBomb|AnimatedParticleSysBone|SpecialAbility')
    s = re.sub(r'^(    CommandSet\s*=\s*)Demo_GLAInfantry\w+CommandSetUpgrade', rf'\g<1>{v}JudgementGlaInf{e}CommandSetUpgrade', s, flags=re.M)
    if e in RAKETEN:
        s = s.replace('Upgrade_GLAAPBullets', 'Upgrade_GLAAPRockets')
    if e in STIMME and STIMME[e]:
        s = re.sub(r'\b(?:Toxin)?Rebel(Voice(?:Select|Create|Attack|Move))\b', lambda m: (STIMME[e] if m.group(1) != 'VoiceMove' else 'RPGTrooper') + m.group(1), s)
    if e in ('Moerser', 'Giftwerfer', 'Grenadier'):    # schießen im Bogen über Hindernisse
        s = s.replace(' ATTACK_NEEDS_LINE_OF_SIGHT', '')
    neu = ''
    if kommando:
        s = re.sub(r'^    (?:Enemy|Own)DetectionEvaEvent\b.*\n', '', s, flags=re.M)
        s = s.replace(' CANNOT_RETALIATE', '')
        if v != 'Slth_':
            s = ohne_modul(s, 'StealthUpdate').replace(' STEALTH_GARRISON', '')
    if v == 'Chem_' and 'WeaponSetUpgrade' not in s:
        neu += '  Behavior = WeaponSetUpgrade ModuleTag_Gamma\n    TriggeredBy = Chem_Upgrade_GLAAnthraxGamma\n  End\n'
        s = s.replace('UpgradeCameo1 = Upgrade_GLAAPBullets', 'UpgradeCameo1 = Chem_Upgrade_GLAAnthraxGamma')
    if e == 'Skorpion':              # steht oft im eigenen Gas: Schutzanzug wie der Rebell dieses Generals
        s = ersetze(s, r'^(\s*Armor\s*=\s*)HumanArmor\b', r'\1ChemReb_HumanArmor')
    if e == 'Schatten':
        neu += ('  Behavior = StealthDetectorUpdate ModuleTag_Spuerer\n    DetectionRate = 500\n    DetectionRange = 200\n'
                '    CanDetectWhileGarrisoned = Yes\n    CanDetectWhileContained = No\n  End\n')
    if e == 'Fasslaeufer':
        s = ersetze(s, r'\bDemo_SuicideDynamitePack\b', 'JudgementGlaInfFasslaeufer')
        s = ersetze(s, r'SET_NORMAL FastHumanLocomotor', 'SET_NORMAL BasicHumanLocomotor')
    if e in LADUNGEN:
        s = ohne_modul(s, 'Demo_SpecialAbility')
        neu += ladungen(ini)
    s = ersetze(s, r'^  Geometry\s*=', neu.replace('\\', '\\\\') + '  Geometry =')
    if f'Side                = {side}' not in s and not re.search(rf'^\s*Side\s*=\s*{side}\s*$', s, re.M):
        raise SystemExit(f'{v}{e}: falsche Seite')
    return s.replace('@BILD@', bild(ini, quelle, modell, e), 1) + '\n'


# Kanister töten wie der Giftstrahl des Originals zwei Mann der Besatzung
RAEUMT = '''    GarrisonHitKillRequiredKindOf = INFANTRY
    GarrisonHitKillForbiddenKindOf = NONE
    GarrisonHitKillCount = 2
    GarrisonHitKillFX = FX_ToxinStreamUpgradedGarrisonBuildingHit
'''


def geschosse():
    return '\n'.join(f'''Object JudgementGlaInf{n}
  Draw = W3DModelDraw ModuleTag_01
    DefaultConditionState
      Model = {m}
    End
  End
  EditorSorting = SYSTEM
  Scale = {'0.45' if n == 'Giftkanister' else '0.8'}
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
    TumbleRandomly = {'Yes' if n == 'Giftkanister' else 'No'}
{RAEUMT if n == 'Giftkanister' else ''}    FirstHeight = {h1}
    SecondHeight = {h2}
    FirstPercentIndent = 30%
    SecondPercentIndent = 70%
    FlightPathAdjustDistPerSecond = 0
  End
  Geometry = Sphere
  GeometryIsSmall = Yes
  GeometryMajorRadius = 1.0
End
''' for n, m, h1, h2 in GESCHOSSE)


def waffen(ini):
    n = 'JudgementGlaInf'
    bonus = {'WeaponBonus': 'PLAYER_UPGRADE DAMAGE 125%'}
    kugel = dict(PrimaryDamageRadius='0.0', DeathType='NORMAL', WeaponSpeed='999999.0', ProjectileObject='NONE',
                 RadiusDamageAffects=ALLE, FireFX='WeaponFX_GenericMachineGunFire',
                 VeterancyFireFX='HEROIC WeaponFX_GenericMachineGunFireWithRedTracers')
    bogen = dict(RadiusDamageAffects=ALLE, DamageType='EXPLOSION', DeathType='EXPLODED', ProjectileCollidesWith='STRUCTURES WALLS',
                 AllowAttackGarrisonedBldgs='Yes', AutoReloadsClip='Yes')
    rakete = dict(ProjectileObject='TunnelDefenderMissile', ProjectileExhaust='MissileExhaust',
                  VeterancyProjectileExhaust='HEROIC HeroicMissileExhaust', RadiusDamageAffects=ALLE, DeathType='EXPLODED',
                  WeaponSpeed='600', MinimumAttackRange='10.0', AutoReloadsClip='Yes', FireSound='RPGTrooperWeapon',
                  ProjectileDetonationFX='WeaponFX_RocketBuggyMissileDetonation', ProjectileCollidesWith='STRUCTURES')
    aus = waffe(n + 'MgSchuetze', **{**kugel, 'FireFX': 'WeaponFX_TechnicalGunFire'}, PrimaryDamage='6.0', AttackRange='130.0',
                DamageType='SMALL_ARMS', FireSound='TechnicalWeapon', DelayBetweenShots='100', ClipSize='12', ClipReloadTime='900', **bonus)
    aus += waffe(n + 'Moerser', **bogen, PrimaryDamage='70.0', PrimaryDamageRadius='12.0', SecondaryDamage='25.0', SecondaryDamageRadius='28.0',
                 AttackRange='260.0', MinimumAttackRange='70.0', WeaponSpeed='150', ProjectileObject=n + 'Moersergranate', ScatterRadius='12.0',
                 FireFX='WeaponFX_GenericTankGunNoTracerSmall', FireSound='RangerFlashBangWeapon',
                 ProjectileDetonationFX='WeaponFX_RocketBuggyMissileDetonation', DelayBetweenShots='0', ClipSize='1', ClipReloadTime='4000', **bonus)
    aus += waffe(n + 'Loewe', **{**kugel, 'FireFX': 'WeaponFX_TechnicalGunFire'}, PrimaryDamage='13.0', AttackRange='175.0', DamageType='GATTLING',
                 FireSound='QuadCannonWeapon', DelayBetweenShots='100', ClipSize='16', ClipReloadTime='700', **bonus)
    aus += waffe(n + 'LoeweZwei', **rakete, PrimaryDamage='65.0', PrimaryDamageRadius='8.0', AttackRange='200.0', DamageType='INFANTRY_MISSILE',
                 ScatterRadius='6.0', DelayBetweenShots='250', ClipSize='4', ClipReloadTime='15000', AntiAirborneVehicle='Yes', **bonus)
    for gamma, tod, pfuetze in (('', 'BETA', 'Upgraded'), ('Gamma', 'GAMMA', 'Gamma')):
        mal = 1.25 if gamma else 1.0
        # Giftschaden wirkt nicht einmal, sondern danach 3 s lang alle 0,1 s weiter (PoisonedBehavior): kleine Werte nehmen.
        # Nebelwerfer: Stöße einer breiten Wolke statt des Strahls, den schon der Rebell dieses Generals hat
        aus += waffe(n + 'Sprueher' + gamma, PrimaryDamage=f'{5 * mal:.1f}', PrimaryDamageRadius='30.0', AttackRange='95.0', DamageType='POISON',
                     DeathType='POISONED_' + tod, WeaponSpeed='999999.0', ProjectileObject='NONE', RadiusDamageAffects='ENEMIES NEUTRALS',
                     FireFX='FX_JudgementGlaNebel' + gamma, FireSound='ToxinTractorWeaponLoop', FireSoundLoopTime='900',
                     DelayBetweenShots='800', ClipSize='0', ClipReloadTime='0', AllowAttackGarrisonedBldgs='Yes')
        gas = {**bogen, 'DamageType': 'POISON', 'DeathType': 'POISONED_' + tod}
        aus += waffe(n + 'Giftwerfer' + gamma, **gas, PrimaryDamage=f'{6 * mal:.1f}', PrimaryDamageRadius='16.0', AttackRange='165.0',
                     MinimumAttackRange='20.0', WeaponSpeed='90', ProjectileObject=n + 'Giftkanister', FireFX='NONE',
                     PreAttackDelay='500', PreAttackType='PER_SHOT', ProjectileDetonationFX='WeaponFX_ToxinShellWeapon',
                     ProjectileDetonationOCL=f'OCL_PoisonField{pfuetze}Small', DelayBetweenShots='3500', ClipSize='0', ClipReloadTime='0')
        aus += waffe(n + 'Skorpion' + gamma, **{**kugel, 'DeathType': 'POISONED_' + tod, 'FireFX': 'FX_JudgementGlaGiftpfeil', 'VeterancyFireFX': 'HEROIC FX_JudgementGlaGiftpfeil'},
                     PrimaryDamage=f'{130 * mal:.1f}', AttackRange='225.0',
                     DamageType='SNIPER', FireSound='RebelWeaponTranquilizer', DelayBetweenShots='1000', ClipSize='0', ClipReloadTime='0')
        aus += waffe(n + 'SkorpionZwei' + gamma, **gas, PrimaryDamage=f'{8 * mal:.1f}', PrimaryDamageRadius='25.0', AttackRange='200.0',
                     MinimumAttackRange='60.0', WeaponSpeed='150', ProjectileObject=n + 'Giftkanister', FireSound='RangerFlashBangWeapon',
                     ProjectileDetonationFX='WeaponFX_ToxinShellWeapon', ProjectileDetonationOCL=f'OCL_PoisonField{pfuetze}Medium',
                     DelayBetweenShots='0', ClipSize='1', ClipReloadTime='15000')
    aus += waffe(n + 'Scharfschuetze', **kugel, PrimaryDamage='100.0', AttackRange='275.0', DamageType='SNIPER', FireSound='PathfinderWeapon',
                 DelayBetweenShots='2500', ClipSize='0', ClipReloadTime='0', **bonus)
    aus += waffe(n + 'Schatten', **kugel, PrimaryDamage='7.0', AttackRange='115.0', DamageType='SMALL_ARMS', FireSound='RebelWeaponTranquilizer',
                 DelayBetweenShots='100', ClipSize='5', ClipReloadTime='600', **bonus)
    aus += waffe(n + 'Phantom', **kugel, PrimaryDamage='160.0', AttackRange='225.0', DamageType='SNIPER', FireSound='RebelWeaponTranquilizer',
                 DelayBetweenShots='1200', ClipSize='0', ClipReloadTime='0', **bonus)
    aus += waffe(n + 'Grenadier', **bogen, PrimaryDamage='40.0', PrimaryDamageRadius='12.0', SecondaryDamage='15.0', SecondaryDamageRadius='25.0',
                 AttackRange='150.0', MinimumAttackRange='20.0', WeaponSpeed='200', ProjectileObject=n + 'Granate', ScatterRadius='5.0',
                 FireSound='RangerFlashBangWeapon', ProjectileDetonationFX='WeaponFX_RocketBuggyMissileDetonation', DelayBetweenShots='500',
                 ClipSize='3', ClipReloadTime='2500', **bonus)
    aus += waffe(n + 'Sprengmeister', **rakete, PrimaryDamage='55.0', PrimaryDamageRadius='10.0', AttackRange='200.0', DamageType='INFANTRY_MISSILE',
                 ScatterRadiusVsInfantry='8.0', DelayBetweenShots='250', ClipSize='4', ClipReloadTime='2500', AntiAirborneVehicle='Yes', **bonus)
    aus += waffe(n + 'Fasslaeufer', PrimaryDamage='1000.0', PrimaryDamageRadius='25.0', SecondaryDamage='400.0', SecondaryDamageRadius='65.0',
                 AttackRange='5.0', DamageType='EXPLOSION', DeathType='SUICIDED', WeaponSpeed='99999.0', ProjectileObject='NONE',
                 DamageDealtAtSelfPosition='Yes', RadiusDamageAffects='SELF SUICIDE ENEMIES NEUTRALS NOT_SIMILAR', DelayBetweenShots='0', ClipSize='1',
                 ClipReloadTime='0', AutoReloadsClip='No', FireFX='WeaponFX_DemoSuicideDynamitePackDetonationPlusFire', FireOCL='OCL_FireFieldUpgradedSmall',
                 FireSound='CarBomberDie')
    return aus


def effekte(ini):
    """Giftwolke des Sprühers (zwei Farben) und das leise Mündungsfeuer der Armbrust: (Partikel, FXList)."""
    werte = {'Shader': 'ALPHA', 'ParticleName': 'EXCloud01.tga', 'Lifetime': '28.00 38.00', 'Size': '2.00 4.00', 'SizeRate': '1.00 1.60',
             'SizeRateDamping': '0.94 0.96', 'VelocityDamping': '0.93 0.95', 'Gravity': '0.00', 'BurstCount': '4.00 5.00',
             'BurstDelay': '1.00 1.00', 'SystemLifetime': '16', 'VelOrthoX': '3.60 5.20', 'VelOrthoY': '-1.05 0.35', 'VelOrthoZ': '0.40 0.95',
             'Alpha1': '0.00 0.00 1', 'Alpha2': '0.55 0.75 5', 'Alpha3': '0.00 0.00 38'}
    teile, listen = '', ''
    for gamma, farbe in (('', 'R:175 G:255 B:60'), ('Gamma', 'R:205 G:130 B:255')):
        s = original(ini, 'ParticleSystem', 'AnthraxSpray')
        for feld, wert in {**werte, 'Color1': farbe + ' 0', 'Color2': farbe + ' 38'}.items():
            s = ersetze(s, rf'^(\s*{feld}\s*=\s*)[^\n;]*', rf'\g<1>{wert}')
        teile += ersetze(s, r'^ParticleSystem\s+\S+', 'ParticleSystem JudgementGlaNebel' + gamma) + '\n\n'
        listen += f'FXList FX_JudgementGlaNebel{gamma}\n  ParticleSystem\n    Name = JudgementGlaNebel{gamma}\n    OrientToObject = Yes\n  End\nEnd\n\n'
    listen += ('FXList FX_JudgementGlaGiftpfeil\n  Tracer\n    DecayAt = 1\n    Length = 14\n    Width = 0.5\n    Color = R:120 G:255 B:60\n'
               '    Speed = 450\n    Probability = 1.0\n  End\nEnd\n')
    return teile, listen


def knoepfe(ini):
    aus = ''
    for v in SEITEN:
        for e in TRUPPE[v]:
            aus += f'''CommandButton {v}Command_JudgementBaueGlaInf{e}
  Command = UNIT_BUILD
  Object = {v}JudgementGlaInf{e}
  TextLabel = CONTROLBAR:JudgementGlaInf{e}
  ButtonImage = JGISymbol{e}
  ButtonBorderType = BUILD
  DescriptLabel = CONTROLBAR:ToolTipJudgementGlaInf{e}
End

'''
    for e, was, zeichen in (('Loewe', 'NEED_TARGET_ENEMY_OBJECT NEED_TARGET_NEUTRAL_OBJECT NEED_TARGET_POS', 'SSRocketAttack'),
                            ('Skorpion', 'NEED_TARGET_ENEMY_OBJECT NEED_TARGET_NEUTRAL_OBJECT NEED_TARGET_POS', 'SUAnthraxGamma')):
        aus += f'''CommandButton Command_JudgementGlaInf{e}Zwei
  Command = FIRE_WEAPON
  WeaponSlot = SECONDARY
  Options = OK_FOR_MULTI_SELECT {was} CONTEXTMODE_COMMAND
  TextLabel = CONTROLBAR:JudgementGlaInf{e}Zwei
  ButtonImage = {zeichen}
  CursorName = Target
  InvalidCursorName = GenericInvalid
  ButtonBorderType = ACTION
  DescriptLabel = CONTROLBAR:ToolTipJudgementGlaInf{e}Zwei
End

'''
    return aus


def knopfleisten():
    aus = ''
    for v in SEITEN:
        for e in TRUPPE[v]:
            k = []
            if e in ('Loewe', 'Skorpion'):
                k = [f'Command_JudgementGlaInf{e}Zwei']
            elif e == 'Phantom':
                k = ['Command_GLAInfantryJarmenKellSnipeVehicleAttack']
            if e in LADUNGEN:
                k += [f'Demo_Command_Kell{x}' for x in ('TimedDemoCharge', 'RemoteDemoCharge', 'DetonateCharges')]
            for name, mehr in (('', []), ('Upgrade', ['Demo_Command_TertiarySuicide'])) if v == 'Demo_' and e != 'Fasslaeufer' else (('', []),):
                aus += (f'CommandSet {v}JudgementGlaInf{e}CommandSet{name}\n' + ''.join(f'  {i} = {b}\n' for i, b in enumerate(k + mehr, 1))
                        + '  11 = Command_AttackMove\n  13 = Command_Guard\n  14 = Command_Stop\nEnd\n\n')
    return aus


def symbole():
    aus = ''
    for i, name in enumerate(SYMBOLE):
        x, y = i % 8 * 256, i // 8 * 204
        aus += (f'MappedImage JGISymbol{name}\n  Texture = JGISYMB.tga\n  TextureWidth = 2048\n  TextureHeight = 2048\n'
                f'  Coords = Left:{x} Top:{y} Right:{x + 256} Bottom:{y + 204}\n  Status = NONE\nEnd\n\n')
    return aus


def vorhandene(text):
    """Setzt in einer Objektdatei des Originals die neuen Figuren ein."""
    def tausch(m):
        s, name = m.group(0), m.group(2)
        t = re.fullmatch(r'(?:GC_)?(Chem_|Slth_|Demo_)?GLA(Infantry\w+|VehicleCombatBike\w*)|Boss_(Infantry\w+|VehicleCombatBike\w*)', name)
        if not t:
            return s
        v = t.group(1) or ''
        art = t.group(2) or t.group(3)

        def modell(k):
            neu = MODELLE.get(k.group(2).lower())
            if not neu:
                return k.group(0)
            zusatz = '' if neu.startswith('JGIMOB') or v == 'Chem_' and neu in ('JGIENTF', 'JGISABO') else KURZ[v]
            return k.group(1) + neu + zusatz
        s, n = re.subn(r'^(\s*Model\s*=\s*)(\S+)', modell, s, flags=re.M)
        if art.startswith('Infantry') and re.search(r'^\s*Model\s*=\s*JGI', s, re.M):
            s = re.sub(r'^(Object(?:Reskin)?[ \t]+\S+[^\n]*\n)', rf'\1  Scale = {GROESSE}\n', s, count=1)
            zeichen = art[len('Infantry'):] + KURZ[v]
            if zeichen in SYMBOLE:
                s = re.sub(r'^(  (?:SelectPortrait|ButtonImage)\s*=\s*)\S+', rf'\g<1>JGISymbol{zeichen}', s, flags=re.M)
        return s
    return re.sub(r'^(Object|ObjectReskin)[ \t]+(\S+)[^\n]*\n.*?^End\b', tausch, text, flags=re.S | re.M)


def build_files(ini, dateien):
    """dateien: was schon für die .big bereitliegt; geänderte Originale werden dort weiter geändert."""
    aus, p = {}, 'Data\\INI\\'
    gezaehlt = 0
    for n, t in ini.items():
        if not n.lower().startswith(p.lower() + 'object\\'):
            continue
        n = next((d for d in dateien if d.lower() == n.lower()), n)
        alt = dateien.get(n, t)
        neu = vorhandene(alt)
        if neu != alt:
            aus[n] = neu
            gezaehlt += len(re.findall(rf'^  Scale = {GROESSE}$', neu, re.M))
    if gezaehlt < 45:
        raise SystemExit(f'gla_infanterie: nur {gezaehlt} vorhandene Figuren gefunden')

    def lies(name):
        n = next(d for d in list(dateien) + list(ini) if d.lower() == (p + name).lower())
        return n, dateien.get(n, ini.get(n))
    n, t = lies('CommandButton.ini')

    def knopf(m):
        o = re.search(r'^\s*Object\s*=\s*(Chem_|Slth_|Demo_)?GLAInfantry(\w+)', m.group(0), re.M)
        zeichen = o and o.group(2) + KURZ[o.group(1) or '']
        return re.sub(r'^(\s*ButtonImage\s*=\s*)\S+', rf'\g<1>JGISymbol{zeichen}', m.group(0), flags=re.M) if zeichen in SYMBOLE else m.group(0)
    aus[n] = re.sub(r'^CommandButton\b.*?^End\b', knopf, t, flags=re.S | re.M)
    n, t = lies('CommandSet.ini')
    for v in SEITEN:
        for name in [f'{v}GLABarracksCommandSet'] + (['Demo_GLABarracksCommandSetUpgrade'] if v == 'Demo_' else []):
            def leiste(m):
                s = m.group(0)
                for i, e in zip(PLATZ[v], TRUPPE[v]):
                    if re.search(rf'^\s*{i}\s*=', s, re.M):
                        raise SystemExit(f'{name}: Platz {i} ist belegt')
                    s = re.sub(r'^(\s*13\s*=)', rf'  {i} = {v}Command_JudgementBaueGlaInf{e}\n\1', s, count=1, flags=re.M)
                return s
            t, k = re.subn(rf'^CommandSet[ \t]+{name}[ \t]*(?:;[^\n]*)?\n.*?^End\b', leiste, t, count=1, flags=re.S | re.M)
            if k != 1:
                raise SystemExit(f'{name} fehlt')
    aus[n] = t
    k = '; GLA-Infanterie, erzeugt von GameData/Judgement/gla_infanterie.py\n\n'
    objekte = geschosse() + '\n' + '\n'.join(einheit(ini, v, e) for v in SEITEN for e in TRUPPE[v])
    teile, listen = effekte(ini)
    aus.update({p + 'ParticleSystem\\JudgementGlaInfanterie.ini': k + teile, p + 'FXList\\JudgementGlaInfanterie.ini': k + listen})
    aus.update({p + 'Object\\JudgementGlaInfanterie.ini': k + objekte, p + 'Weapon\\JudgementGlaInfanterie.ini': k + waffen(ini),
                p + 'CommandButton\\JudgementGlaInfanterie.ini': k + knoepfe(ini), p + 'CommandSet\\JudgementGlaInfanterie.ini': k + knopfleisten(),
                p + 'MappedImages\\HandCreated\\JudgementGlaInfanterie.ini': k + symbole()})
    return aus
