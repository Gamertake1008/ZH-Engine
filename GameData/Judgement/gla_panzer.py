"""GLA-Panzer: die Panzerschmiede (je Fraktion eine eigene) und darin je Fraktion vier Fahrzeuge und eine Supereinheit,
von der jeder Spieler nur eine zugleich haben kann (MaxSimultaneousOfType, zählt auch die Bauschlange).

Die Körper (Panzerung, Reparatur, Tode, Selbstmord-Aufrüstung der Fraktion) kommen beim Bauen aus dem Marauder derselben
Fraktion, die Radar-Module aus ihrem Radarwagen. Modelle, Texturen und Knopfbilder (JGK...) liegen in GlaPanzerZH.big,
gebaut von scripts/models/gla_panzer/aus.py. Texte: Texte/GlaPanzer.txt, Computergegner: gla_luft_ki.py.
"""
import re

import gla_luft
from gla_infanterie import ALLE, RAEUMT, ersetze, ohne_modul
from gla_luft import GENERAELE, original, waffe

SEITEN = ('', 'Chem_', 'Slth_', 'Demo_')
#  je Fraktion: klein, Kampfpanzer, Artillerie, Radar, Supereinheit
PANZER = {'': ('Fuchs', 'Amboss', 'Donner', 'Horcher', 'Koloss'),
          'Chem_': ('Speier', 'Kroete', 'Gaswerfer', 'Schnueffler', 'Seuche'),
          'Slth_': ('Viper', 'Gecko', 'Nachtwerfer', 'Schleier', 'Basilisk'),
          'Demo_': ('Rollbombe', 'Brecher', 'Schleuder', 'Funker', 'Weltende')}
SYMBOLE = [e for v in SEITEN for e in PANZER[v]] + [f'Schmiede{i}' for i in range(4)]    # wie REIHE in aus.py
SCHMIEDE = {'': 'JGKSCHM', 'Chem_': 'JGKSCHMT', 'Slth_': 'JGKSCHMS', 'Demo_': 'JGKSCHMD'}
N = 'JudgementGlaPz'

RAD, KETTE, HALB = 'W3DTruckDraw', 'W3DTankDraw', 'W3DTankTruckDraw'
#  Modell, Fahrwerk, Preis, Bauzeit, Leben, Sicht, (Tempo, Drehung), Panzerung, Überrollen, (halbe Länge, halbe Breite, Höhe),
#  Stimme, Fahrgeräusch, Aufrüstung der Waffe (Munition, Raketen), weitere Voraussetzung
WERTE = {
    'Fuchs': ('JGKFUCHS', RAD, 500, 8, 240, 200, (80, 180), 'TruckArmor', 2, (13, 5.5, 10), 'QuadCannon', 'Technical', 'Bullets', None),
    'Amboss': ('JGKAMBO', KETTE, 1200, 14, 800, 150, (30, 110), 'TankArmor', 3, (16, 11.5, 14), 'MarauderTank', 'OverlordTank', None, None),
    'Donner': ('JGKDONN', HALB, 1100, 14, 260, 180, (30, 90), 'TruckArmor', 2, (17, 7, 13), 'ScudLauncher', 'ScudLauncher', None, 'GLAPalace'),
    'Horcher': ('JGKHORCH', KETTE, 900, 12, 300, 250, (38, 180), 'TankArmor', 2, (12, 6.5, 14), 'RadarVan', 'RadarVan', 'Rockets', None),
    'Koloss': ('JGKKOLO', KETTE, 5000, 60, 2800, 225, (20, 45), 'TankArmor', 3, (28, 18, 22), 'MarauderTank', 'OverlordTank', 'Bullets', 'GLAPalace'),
    'Speier': ('JGKSPEI', KETTE, 600, 9, 280, 150, (45, 180), 'ToxinTruckArmor', 2, (12, 5.5, 12), 'ToxinTractor', 'ToxinTractor', None, None),
    'Kroete': ('JGKKROET', KETTE, 1000, 12, 650, 150, (34, 140), 'TankArmor', 2, (13.5, 9.5, 11), 'MarauderTank', 'MarauderTank', None, None),
    'Gaswerfer': ('JGKGASW', KETTE, 1100, 14, 260, 180, (28, 90), 'TruckArmor', 2, (14.5, 7.5, 12), 'ScudLauncher', 'ScudLauncher', None, 'GLAPalace'),
    'Schnueffler': ('JGKSCHN', RAD, 800, 11, 320, 250, (55, 160), 'TruckArmor', 2, (13.5, 5.5, 13), 'RadarVan', 'RadarVan', 'Bullets', None),
    'Seuche': ('JGKSEUCH', KETTE, 5000, 60, 2400, 225, (20, 45), 'TankArmor', 3, (28, 15, 24), 'ToxinTractor', 'OverlordTank', None, 'GLAPalace'),
    'Viper': ('JGKVIPER', KETTE, 900, 12, 380, 200, (42, 150), 'TankArmor', 2, (14.5, 8, 7), 'MarauderTank', 'MarauderTank', None, None),
    'Gecko': ('JGKGECKO', KETTE, 600, 9, 180, 175, (70, 220), 'TruckArmor', 1, (7.5, 4.5, 9), 'RocketBuggy', 'ScorpionTank', 'Rockets', None),
    'Nachtwerfer': ('JGKNACHT', KETTE, 1300, 15, 240, 200, (30, 90), 'TruckArmor', 2, (15.5, 7, 13), 'RocketBuggy', 'ScudLauncher', 'Rockets', 'GLAPalace'),
    'Schleier': ('JGKSCHL', KETTE, 1000, 12, 350, 250, (36, 160), 'TankArmor', 2, (12, 7, 14), 'RadarVan', 'RadarVan', None, None),
    'Basilisk': ('JGKBASI', KETTE, 4500, 60, 2000, 250, (24, 50), 'TankArmor', 3, (28, 16, 17), 'MarauderTank', 'OverlordTank', 'Rockets', 'GLAPalace'),
    'Rollbombe': ('JGKROLL', KETTE, 400, 7, 160, 150, (60, 220), 'TruckArmor', 1, (7.5, 4, 9), 'BombTruck', 'ScorpionTank', None, None),
    'Brecher': ('JGKBRECH', KETTE, 1300, 15, 900, 150, (26, 100), 'TankArmor', 3, (14.5, 9.5, 15), 'BombTruck', 'OverlordTank', None, None),
    'Schleuder': ('JGKSCHLE', RAD, 700, 11, 220, 180, (40, 110), 'TruckArmor', 2, (17, 5.5, 14), 'BombTruck', 'BombTruck', None, None),
    'Funker': ('JGKFUNK', KETTE, 900, 12, 300, 250, (38, 170), 'TankArmor', 2, (11, 7.5, 14), 'RadarVan', 'RadarVan', 'Rockets', None),
    'Weltende': ('JGKWELT', KETTE, 5000, 60, 2600, 225, (18, 40), 'TankArmor', 3, (30, 16.5, 22), 'BombTruck', 'OverlordTank', 'Rockets', 'GLAPalace'),
}
#  Knochen am Modell: (Turm oder None, Abschuss, Rohr mit Rückstoß oder None); zweite Waffe ebenso
WAFFE1 = {'Speier': ('Turret', 'Muzzle', None), 'Viper': (None, 'Muzzle', 'Barrel'), 'Brecher': (None, 'Muzzle', 'Barrel'), 'Weltende': (None, 'Muzzle', 'Barrel'),
          'Schleuder': ('Turret', 'WeaponA', 'Barrel'), 'Schleier': ('Turret', 'WeaponA', None),
          **{e: ('Turret', 'WeaponA', None) for e in ('Horcher', 'Gaswerfer', 'Gecko', 'Nachtwerfer', 'Funker')}}
WAFFE2 = {'Koloss': ('Turret02', 'WeaponB', None), 'Basilisk': (None, 'WeaponB', None), 'Weltende': (None, 'WeaponA', None)}
RADAR = {v: PANZER[v][3] for v in SEITEN}
SUPER = {v: PANZER[v][4] for v in SEITEN}
#  Räder: vorn links/rechts, hinten links/rechts, dann die mittleren Achsen
REIFEN = {'Fuchs': (1, 2, 5, 6, None, None, 3, 4), 'Schleuder': (1, 2, 5, 6, None, None, 3, 4), 'Schnueffler': (1, 2, 7, 8, 3, 4, 5, 6), 'Donner': (1, 2)}
REIFENFELD = ('LeftFront', 'RightFront', 'LeftRear', 'RightRear', 'MidLeftFront', 'MidRightFront', 'MidLeftRear', 'MidRightRear')
TARN = {'Viper': 'ATTACKING MOVING', 'Gecko': 'ATTACKING', 'Nachtwerfer': 'ATTACKING MOVING', 'Schleier': 'ATTACKING', 'Basilisk': 'ATTACKING MOVING'}
BOGEN = ('Donner', 'Gaswerfer', 'Nachtwerfer', 'Schleuder', 'Brecher', 'Weltende', 'Seuche')    # schießen über Hindernisse
GIFT = ('Speier', 'Kroete', 'Gaswerfer', 'Seuche')              # Waffe wird mit Milzbrand Gamma stärker
#  Geschoss: Modell, Größe, Bogenhöhe, taumelt
GESCHOSSE = (('Haubitze', 'JGGGRAN', 1.1, 110, False), ('Moerser', 'JGGGRAN', 2.2, 70, False), ('Fass', 'JGGFASS', 0.9, 80, True),
             ('Gaskanister', 'JGGFASST', 0.6, 120, True), ('Giftkugel', 'JGGFASST', 0.7, 25, True), ('Rakete', 'UVRockBug_m', 1.3, 100, False))


def bild(e):
    modell, art = WERTE[e][:2]
    turm, schuss, rohr = WAFFE1.get(e, ('Turret', 'Muzzle', 'Barrel'))
    z = f'      Turret = {turm}\n' if turm else ''
    zwei = WAFFE2.get(e)
    if zwei and zwei[0]:
        z += f'      AltTurret = {zwei[0]}\n'
    if e != 'Rollbombe':
        z += f'      WeaponFireFXBone = PRIMARY {schuss}\n      WeaponLaunchBone = PRIMARY {schuss}\n'
        if rohr:
            z += f'      WeaponRecoilBone = PRIMARY {rohr}\n'
    if zwei:
        z += f'      WeaponFireFXBone = SECONDARY {zwei[1]}\n      WeaponLaunchBone = SECONDARY {zwei[1]}\n'
    if e == 'Weltende':                  # die Rakete liegt nur auf dem Rücken, wenn sie geladen ist
        z += '      WeaponHideShowBone = SECONDARY RAKETE01\n'
    dauer = {'Seuche': '      ParticleSysBone = Steam01 ToxicSmoke\n      ParticleSysBone = Steam02 ToxicSmoke\n'}.get(e, '')

    def zustand(kopf, m):
        lauf = f'      Animation = {m}.{m}\n      AnimationMode = LOOP\n' if e in RADAR.values() or e == 'Koloss' else ''
        return f'    {kopf}\n      Model = {m}\n{lauf}{z}{dauer}    End\n'
    s = f'  Draw = {art} ModuleTag_01\n    OkToChangeModelColor = Yes\n'
    if e == 'Schleier':
        s += '    ExtraPublicBone = WEAPONA01\n'
    if e == 'Weltende':
        s += '    ProjectileBoneFeedbackEnabledSlots = SECONDARY\n'
    s += zustand('DefaultConditionState', modell)
    s += zustand('ConditionState = REALLYDAMAGED', modell + '_D') + zustand('ConditionState = RUBBLE', modell + '_D')
    if art != KETTE:
        s += '    TrackMarks = EXTireTrack.tga\n    Dust = RocketBuggyDust\n    DirtSpray = RocketBuggyDirtSpray\n    PowerslideSpray = RocketBuggyDirtPowerSlide\n'
        s += ''.join(f'    {f}TireBone = Tire{n:02}\n' for f, n in zip(REIFENFELD, REIFEN[e]) if n)
        s += '    TireRotationMultiplier = 0.2\n    PowerslideRotationAddition = 0\n'
    if art != RAD:
        s += ('    TrackMarks = EXTnkTrack.tga\n' if art == KETTE else '') + '    TreadAnimationRate = 2.0\n    TreadDriveSpeedFraction = 0.3\n    TreadPivotSpeedFraction = 0.6\n'
    return s + '  End\n'


def waffensatz(v, e):
    aus = ''
    for bedingung, gamma in (('None', ''), ('PLAYER_UPGRADE', 'Gamma')) if e in GIFT else (('None', ''),):
        aus += f'  WeaponSet\n    Conditions = {bedingung}\n    Weapon = PRIMARY {N}{e}{gamma}\n'
        if e in WAFFE2:
            aus += f'    Weapon = SECONDARY {N}{e}Zwei\n' + {
                'Koloss': '    PreferredAgainst = SECONDARY INFANTRY AIRCRAFT\n', 'Basilisk': '    PreferredAgainst = SECONDARY INFANTRY AIRCRAFT\n',
                'Weltende': '    AutoChooseSources = SECONDARY FROM_SCRIPT\n'}[e]
        if v == 'Demo_' and e != 'Rollbombe':
            aus += '    Weapon = TERTIARY TerroristSuicideNotARealWeapon\n    AutoChooseSources = TERTIARY NONE\n'
        aus += '  End\n'
    return aus


def ki_modul(e):
    turm = WAFFE1.get(e, ('Turret',))[0]
    s = '  Behavior = AIUpdateInterface ModuleTag_03\n'
    drehung = 45 if e in SUPER.values() else 60 if e in BOGEN else 120
    if turm and e != 'Rollbombe':
        s += f'    Turret\n      TurretTurnRate = {drehung}\n      RecenterTime = 5000\n      ControlledWeaponSlots = PRIMARY\n    End\n'
    if e == 'Koloss':
        s += '    AltTurret\n      TurretTurnRate = 180\n      RecenterTime = 5000\n      NaturalTurretAngle = 180\n      ControlledWeaponSlots = SECONDARY\n    End\n'
    wach = 'No ATTACK_BUILDINGS' if e == 'Rollbombe' else 'No' if e == 'Schleier' else 'Yes Stealthed' if e in TARN else 'Yes'
    return s + f'    AutoAcquireEnemiesWhenIdle = {wach}\n  End\n'


def tode(e):
    if e in SUPER.values():
        return ('  Behavior = SlowDeathBehavior ModuleTag_06\n    DeathTypes = ALL\n    ProbabilityModifier = 50\n    DestructionDelay = 2500\n'
                '    DestructionDelayVariance = 0\n    FX = INITIAL FX_OverlordExplosionOneInitial\n    OCL = FINAL OCL_GenericTankDeathEffect\n'
                f'    FX = FINAL {"FX_ToxinTruckExplosionOneFinal" if e == "Seuche" else "FX_OverlordExplosionOneFinal"}\n  End\n')
    fx = {'Fuchs': 'FX_BuggyNewDeathExplosion', 'Gecko': 'FX_BuggyNewDeathExplosion', 'Rollbombe': 'FX_BuggyNewDeathExplosion', 'Speier': 'FX_ToxinTruckExplosionOneFinal',
          'Gaswerfer': 'FX_ToxinTruckExplosionOneFinal', 'Donner': 'FX_ScudLauncherExplosionOneFinal', 'Nachtwerfer': 'FX_ScudLauncherExplosionOneFinal'}
    sofort = e == 'Rollbombe'
    return ('  Behavior = SlowDeathBehavior ModuleTag_06\n    DeathTypes = ALL -CRUSHED -SPLATTED\n    ProbabilityModifier = 50\n'
            f'    DestructionDelay = {0 if sofort else 1000}\n    DestructionDelayVariance = {0 if sofort else 300}\n'
            + ('' if sofort else '    FX = INITIAL FX_CrusaderCatchFire\n')
            + f'    OCL = FINAL OCL_GenericTankDeathEffect\n    FX = FINAL {fx.get(e, "FX_BattleMasterExplosionOneFinal")}\n  End\n')


def radar_module(ini, v):
    """Karte aufdecken, Radarscan und Aufspüren: die Module des Radarwagens derselben Fraktion."""
    s = re.sub(r'[ \t]*;[^\n]*', '', original(ini, 'Object', f'{v}GLAVehicleRadarVan'))
    m = [x for x in re.findall(r'^  Behavior\b.*?^  End[ \t]*\n', s, re.S | re.M)
         if re.search(r'GrantUpgradeCreate|RadarUpgrade|OCLSpecialPower|UnpauseSpecialPowerUpgrade|StealthDetectorUpdate', x.split('\n')[0])]
    if len(m) != 5:
        raise SystemExit(f'gla_panzer: {v}Radarwagen: {len(m)} Module gefunden, erwartet 5')
    return ''.join(re.sub(r'ModuleTag_\w+', f'ModuleTag_Radar{i}', x, count=1) for i, x in enumerate(m))


def einheit(ini, v, e):
    modell, art, preis, zeit, leben, sicht, _, panzer, walze, masse, stimme, motor, bonus, dazu = WERTE[e]
    ueber = e in SUPER.values()
    s = re.sub(r'[ \t]*;[^\n]*', '', original(ini, 'Object', f'{v}GLATankMarauder'))
    s = re.sub(r'^  Draw\b.*?^  End[ \t]*\n', '@BILD@', s, count=1, flags=re.S | re.M)
    s = ersetze(s, r'^Object\s+\S+.*$', f'Object {v}{N}{e}' + ('\n  MaxSimultaneousOfType = 1' if ueber else ''))
    s = re.sub(r'^  UpgradeCameo\d\s*=\s*Upgrade_GLAToxinShells[ \t]*\n', '', s, flags=re.M)
    s = ersetze(s, r'^(  (?:SelectPortrait|ButtonImage)\s*=\s*)\S+', rf'\g<1>JGKSymbol{e}', 2)
    s = ersetze(s, r'^(  DisplayName\s*=\s*)\S+', rf'\g<1>OBJECT:{N}{e}')
    s = ersetze(s, r'^[ \t]+WeaponSet\b(?:.|\n)*?^[ \t]+End[ \t]*\n', '@WAFFEN@')
    s = s.replace('@WAFFEN@', waffensatz(v, e), 1).replace('@WAFFEN@', '')
    s = ersetze(s, r'^  Prerequisites\b(?:.|\n)*?^  End[ \t]*\n', f'  Prerequisites\n    Object = {v}JudgementGlaSchmiede\n'
                + (f'    Object = {v}{dazu}\n' if dazu else '') + '  End\n')
    for feld, wert in (('BuildCost', preis), ('BuildTime', f'{zeit}.0'), ('VisionRange', sicht), ('CommandSet', f'{v}{N}{e}CommandSet'),
                       ('CrusherLevel', walze), ('CrushableLevel', 3 if walze == 3 else walze), ('GeometryMajorRadius', f'{masse[0]:.1f}'),
                       ('GeometryMinorRadius', f'{masse[1]:.1f}'), ('GeometryHeight', f'{masse[2]:.1f}'), ('ShadowSizeX', 89 if ueber else 45),
                       ('Locomotor', f'SET_NORMAL {N}{e}Locomotor')):
        s = ersetze(s, rf'^(  {feld}\s*=\s*)[^\n]*', rf'\g<1>{wert}')
    s = ersetze(s, r'^(\s*Armor\s*=\s*)TankArmor\b', rf'\g<1>{panzer}')
    s = ersetze(s, r'^(    (?:MaxHealth|InitialHealth)\s*=\s*)\S+', rf'\g<1>{leben}.0', 2)
    s = ersetze(s, r'^(    SubdualDamageCap\s*=\s*)\S+', rf'\g<1>{int(leben * 1.8)}')
    s = ersetze(s, r'^(    Mass\s*=\s*)\S+', rf'\g<1>{150 if ueber else 50}.0')
    s = re.sub(r'^    VoiceSalvage\b[^\n]*\n', '', s, flags=re.M)
    if stimme == 'BombTruck':
        s = re.sub(r'^    VoiceCrush\b[^\n]*\n', '', s, flags=re.M)
    s = re.sub(r'\bMarauderTank(Voice\w+)\b', rf'{stimme}\1', s)
    s = s.replace('RadarVanVoiceAttack', 'RadarVanVoiceMove')       # der Radarwagen hat keine Angriffsstimme
    s = re.sub(r'\bMarauderTank(MoveStart)\b', rf'{motor}\1', s)
    s = s.replace(' WEAPON_SALVAGER', '')
    if e in BOGEN or e == 'Rollbombe':
        s = s.replace(' ATTACK_NEEDS_LINE_OF_SIGHT', '')
    if e == 'Rollbombe':
        s = s.replace(' SCORE', ' SCORE CANNOT_RETALIATE')
    if ueber:
        s = ersetze(s, r'^(  ExperienceValue\s*=\s*)[^\n]*', r'\g<1>400 400 600 800')
        s = ersetze(s, r'^(  ExperienceRequired\s*=\s*)[^\n]*', r'\g<1>0 600 1200 2400')
        s = ersetze(s, r'^(  TransportSlotCount\s*=\s*)[^\n]*', r'\g<1>0')    # passt in kein Transportmittel
        s = ersetze(s, r'^(    HealingAmount\s*=\s*)\S+', r'\g<1>8')
        s = ersetze(s, r'^(  GeometryIsSmall\s*=\s*)\S+', r'\g<1>No')
    s = ersetze(s, r'^  Behavior\s*=\s*AIUpdateInterface\b(?:.|\n)*?^  End[ \t]*\n', ki_modul(e))
    s = ersetze(s, r'^  Behavior\s*=\s*SlowDeathBehavior\s+ModuleTag_06\b(?:.|\n)*?^  End[ \t]*\n', tode(e))
    s = re.sub(r'^(    CommandSet\s*=\s*)Demo_GLATankMarauderCommandSetUpgrade', rf'\g<1>{v}{N}{e}CommandSetUpgrade', s, flags=re.M)
    neu = ''
    if ueber:                                    # eine Supereinheit wird nicht überrollt und fliegt nicht weg: nur ein Tod
        s = ohne_modul(s, r'\+CRUSHED|ModuleTag_Death_22')
    if bonus:
        neu += f'  Behavior = WeaponBonusUpgrade ModuleTag_Bonus\n    TriggeredBy = Upgrade_GLAAP{bonus}\n  End\n'
        s = ersetze(s, r'^(  ButtonImage\s*=[^\n]*\n)', rf'\1  UpgradeCameo4 = Upgrade_GLAAP{bonus}\n')
    if e in GIFT:
        neu += '  Behavior = WeaponSetUpgrade ModuleTag_Gamma\n    TriggeredBy = Chem_Upgrade_GLAAnthraxGamma\n  End\n'
        s = ersetze(s, r'^(  ButtonImage\s*=[^\n]*\n)', r'\1  UpgradeCameo4 = Chem_Upgrade_GLAAnthraxGamma\n')
    if e in RADAR.values():
        neu += radar_module(ini, v)
        s = ersetze(s, r'^(  ButtonImage\s*=[^\n]*\n)', r'\1  UpgradeCameo5 = Upgrade_GLARadarVanScan\n')
    if e in TARN:
        neu += (f'  Behavior = StealthUpdate ModuleTag_Tarnung\n    StealthDelay = 2500\n    StealthForbiddenConditions = {TARN[e]}\n'
                '    FriendlyOpacityMin = 50.0%\n    FriendlyOpacityMax = 100.0%\n    InnateStealth = Yes\n    OrderIdleEnemiesToAttackMeUponReveal = Yes\n  End\n')
    if e == 'Schleier':                          # stört wie der Störpanzer Chinas auch anfliegende Raketen
        neu += '  Behavior = FireWeaponUpdate ModuleTag_Stoerung\n    Weapon = ECMTankMissileJammer\n    ExclusiveWeaponDelay = 1000\n  End\n'
    if e == 'Seuche':
        neu += f'  Behavior = FireWeaponUpdate ModuleTag_Wolke\n    Weapon = {N}SeucheWolke\n  End\n'
    if e in ('Seuche', 'Weltende'):
        neu += f'  Behavior = FireWeaponWhenDeadBehavior ModuleTag_Untergang\n    DeathWeapon = {N}{e}Tod\n    StartsActive = Yes\n  End\n'
    if e == 'Rollbombe':                         # sprengt sich selbst: ohne die Selbstmord-Aufrüstung der anderen
        s = ohne_modul(s, r'Demo_Upgrade_SuicideBomb|ModuleTag_Death_22')
        s = re.sub(r'^  UpgradeCameo\d\s*=\s*Demo_Upgrade_SuicideBomb[ \t]*\n', '', s, flags=re.M)
        neu += f'  Behavior = FireWeaponWhenDeadBehavior ModuleTag_Bombe\n    DeathWeapon = {N}RollbombeTod\n    StartsActive = Yes\n  End\n'
    s = ersetze(s, r'^  Geometry\s*=', neu.replace('\\', '\\\\') + '  Geometry =')
    return s.replace('@BILD@', bild(e), 1) + '\n\n'


def fahrwerke(ini):
    aus = ''
    for e, w in WERTE.items():
        vorbild = 'TechnicalLocomotor' if e == 'Fuchs' else 'RadarVanLocomotor' if w[1] == RAD else 'OverlordLocomotor' if w[8] == 3 else 'MarauderLocomotor'
        s = re.sub(r'[ \t]*;[^\n]*', '', original(ini, 'Locomotor', vorbild))
        tempo, dreh = w[6]
        s = ersetze(s, r'^Locomotor\s+\S+', f'Locomotor {N}{e}Locomotor')
        for feld, wert in (('Speed', tempo), ('SpeedDamaged', int(tempo * .75)), ('TurnRate', dreh), ('TurnRateDamaged', dreh)):
            s = ersetze(s, rf'^(\s*{feld}\s*=\s*)\S+', rf'\g<1>{wert}')
        if e in SUPER.values():
            s = ersetze(s, r'^(\s*(?:Acceleration|AccelerationDamaged)\s*=\s*)\S+', r'\g<1>20')
        if e in BOGEN and e != 'Brecher':        # Artillerie hält sich in der Gruppe hinten
            s = ersetze(s, r'^End\b', '  GroupMovementPriority = MOVES_BACK\nEnd')
        aus += s + '\n\n'
    return aus


def geschosse(ini):
    aus = '\n'.join(f'''Object {N}{n}
  Draw = W3DModelDraw ModuleTag_01
    DefaultConditionState
      Model = {m}
    End
  End
  EditorSorting = SYSTEM
  Scale = {gr}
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
    TumbleRandomly = {'Yes' if taumelt else 'No'}
{RAEUMT if n in ('Gaskanister', 'Giftkugel') else ''}    FirstHeight = {h}
    SecondHeight = {h}
    FirstPercentIndent = 30%
    SecondPercentIndent = 70%
    FlightPathAdjustDistPerSecond = 0
  End
  Geometry = Sphere
  GeometryIsSmall = Yes
  GeometryMajorRadius = 1.0
End
''' for n, m, gr, h, taumelt in GESCHOSSE)
    s = re.sub(r'[ \t]*;[^\n]*', '', original(ini, 'Object', 'SCUDMissile'))      # Riesenrakete des Weltuntergangs
    s = ersetze(s, r'^Object\s+\S+', f'Object {N}Riesenrakete')
    s = ersetze(s, r'^(\s*Model\s*=\s*)\S+', r'\g<1>JGKRAKET', 3)
    return aus + '\n' + s + '\n\n'


def waffen(ini):
    panzerrohr = dict(DamageType='ARMOR_PIERCING', DeathType='NORMAL', WeaponSpeed='300', WeaponRecoil='10', MinTargetPitch='-15', MaxTargetPitch='15',
                      ScatterRadiusVsInfantry='10.0', ProjectileObject='OverlordTankShell', FireFX='WeaponFX_GenericTankGunNoTracer',
                      VeterancyFireFX='HEROIC WeaponFX_HeroicGenericTankGunNoTracer', ProjectileDetonationFX='WeaponFX_GenericTankShellDetonation',
                      RadiusDamageAffects=ALLE, ProjectileCollidesWith='STRUCTURES WALLS')
    bogen = dict(RadiusDamageAffects=ALLE + ' NOT_SIMILAR', DamageType='EXPLOSION', DeathType='EXPLODED', ProjectileCollidesWith='STRUCTURES',
                 WeaponSpeed='180', FireFX='WeaponFX_GenericTankGunNoTracer')
    bonus = {'WeaponBonus': 'PLAYER_UPGRADE DAMAGE 125%'}
    kugel = dict(PrimaryDamageRadius='0.0', DeathType='NORMAL', WeaponSpeed='999999.0', ProjectileObject='NONE', DamageType='SMALL_ARMS',
                 RadiusDamageAffects=ALLE, FireFX='WeaponFX_QuadCannonGunFire', VeterancyFireFX='HEROIC WeaponFX_HeroicQuadCannonGunFire', **bonus)
    rakete = dict(ProjectileObject='StingerMissile', ProjectileExhaust='MissileExhaust', VeterancyProjectileExhaust='HEROIC HeroicMissileExhaust',
                  RadiusDamageAffects=ALLE, DamageType='EXPLOSION', DeathType='EXPLODED', WeaponSpeed='750', FireSound='StingerMissileWeapon',
                  FireFX='FX_StingerMissileIgnition', ProjectileDetonationFX='WeaponFX_StingerMissileDetonation', ProjectileCollidesWith='STRUCTURES',
                  AutoReloadsClip='Yes', **bonus)
    luft = dict(AntiAirborneVehicle='Yes', AntiAirborneInfantry='Yes')

    def w(e, **k):
        return waffe(N + e, **k)
    # ---- GLA
    aus = w('Fuchs', **kugel, PrimaryDamage='9.0', AttackRange='150.0', FireSound='QuadCannonWeapon', DelayBetweenShots='100', ClipSize='24', ClipReloadTime='800', AutoReloadsClip='Yes')
    aus += w('Amboss', **panzerrohr, PrimaryDamage='75.0', PrimaryDamageRadius='5.0', AttackRange='165.0', FireSound='OverlordTankWeapon',
             DelayBetweenShots='300', ShotsPerBarrel='1', ClipSize='2', ClipReloadTime='2300')
    aus += w('Donner', **bogen, PrimaryDamage='140.0', PrimaryDamageRadius='16.0', SecondaryDamage='55.0', SecondaryDamageRadius='38.0', AttackRange='320.0',
             MinimumAttackRange='100.0', ScatterRadius='12.0', WeaponRecoil='14', ProjectileObject=N + 'Haubitze', FireSound='NukeCannonWeapon',
             ProjectileDetonationFX='FX_FireBaseHowitzerExplosion', DelayBetweenShots='6000', ClipSize='0', ClipReloadTime='0')
    aus += w('Horcher', **rakete, **luft, PrimaryDamage='45.0', PrimaryDamageRadius='6.0', AttackRange='275.0', DelayBetweenShots='300', ClipSize='4', ClipReloadTime='4000')
    aus += w('Koloss', **{**panzerrohr, 'FireFX': 'WeaponFX_NukeCannonMuzzleFlash'}, PrimaryDamage='170.0', PrimaryDamageRadius='12.0', SecondaryDamage='60.0',
             SecondaryDamageRadius='28.0', AttackRange='210.0', FireSound='NukeCannonWeapon', DelayBetweenShots='450', ShotsPerBarrel='1', ClipSize='2', ClipReloadTime='2800')
    aus += w('KolossZwei', **kugel, **luft, PrimaryDamage='12.0', AttackRange='260.0', FireSound='QuadCannonWeapon', DelayBetweenShots='100', ClipSize='0', ClipReloadTime='0')
    # ---- Toxin: Gift wirkt nach jedem Treffer 3 s lang weiter, darum kleine Werte
    strahl = {'': 'ToxinTruckGunUpgraded', 'Gamma': 'Chem_ToxinTruckGunGamma'}
    for gamma, tod, pfuetze in (('', 'BETA', 'Upgraded'), ('Gamma', 'GAMMA', 'Gamma')):
        mal = 1.25 if gamma else 1.0
        s = ersetze(re.sub(r'[ \t]*;[^\n]*', '', original(ini, 'Weapon', strahl[gamma])), r'^Weapon\s+\S+', f'Weapon {N}Speier{gamma}')
        aus += ersetze(s, r'^(\s*AttackRange\s*=\s*)\S+', r'\g<1>140.0') + '\n\n'
        aus += w('Kroete' + gamma, **{**panzerrohr, 'DamageType': 'EXPLOSION', 'ProjectileObject': N + 'Giftkugel', 'ProjectileDetonationFX': 'WeaponFX_ToxinShellWeapon', 'WeaponSpeed': '220'},
                 PrimaryDamage=f'{70 * mal:.1f}', PrimaryDamageRadius='10.0', AttackRange='165.0', ProjectileDetonationOCL=f'OCL_PoisonField{pfuetze}Small',
                 FireSound='MarauderTankWeapon', DelayBetweenShots='2600', ClipSize='0', ClipReloadTime='0')
        aus += w('Gaswerfer' + gamma, **{**bogen, 'DeathType': 'POISONED_' + tod, 'WeaponSpeed': '150'}, PrimaryDamage=f'{28 * mal:.1f}',
                 PrimaryDamageRadius='14.0', SecondaryDamage='8.0', SecondaryDamageRadius='26.0', AttackRange='310.0', MinimumAttackRange='90.0', ScatterRadius='28.0', ProjectileObject=N + 'Gaskanister',
                 FireSound='RangerFlashBangWeapon', ProjectileDetonationFX='WeaponFX_ToxinShellWeapon', ProjectileDetonationOCL=f'OCL_PoisonField{pfuetze}Small',
                 AllowAttackGarrisonedBldgs='Yes', DelayBetweenShots='350', ShotsPerBarrel='1', ClipSize='6', ClipReloadTime='12000', AutoReloadsClip='Yes')
        aus += w('Seuche' + gamma, **{**bogen, 'DeathType': 'POISONED_' + tod, 'WeaponSpeed': '200', 'FireFX': 'WeaponFX_NukeCannonMuzzleFlash'}, PrimaryDamage=f'{130 * mal:.1f}',
                 PrimaryDamageRadius='22.0', SecondaryDamage=f'{50 * mal:.1f}', SecondaryDamageRadius='40.0', AttackRange='230.0', WeaponRecoil='8',
                 ProjectileObject=N + 'Giftkugel', FireSound='NukeCannonWeapon', ProjectileDetonationFX='WeaponFX_ToxinShellWeapon',
                 ProjectileDetonationOCL=f'OCL_PoisonField{pfuetze}Medium', AllowAttackGarrisonedBldgs='Yes', DelayBetweenShots='600', ShotsPerBarrel='1', ClipSize='2', ClipReloadTime='4000')
    aus += w('Schnueffler', **{**kugel, 'DeathType': 'POISONED_BETA', 'FireFX': 'FX_JudgementGlaGiftpfeil', 'VeterancyFireFX': 'HEROIC FX_JudgementGlaGiftpfeil'},
             PrimaryDamage='9.0', AttackRange='150.0', FireSound='TechnicalWeapon', DelayBetweenShots='150', ClipSize='0', ClipReloadTime='0')
    aus += w('SeucheWolke', PrimaryDamage='3.0', PrimaryDamageRadius='55.0', AttackRange='5.0', DamageType='POISON', DeathType='POISONED_BETA', WeaponSpeed='999999.0',
             ProjectileObject='NONE', RadiusDamageAffects='ENEMIES NEUTRALS', DelayBetweenShots='1000', ClipSize='0', ClipReloadTime='0', AllowAttackGarrisonedBldgs='No')
    aus += w('SeucheTod', PrimaryDamage='200.0', PrimaryDamageRadius='50.0', AttackRange='5.0', DamageType='EXPLOSION', DeathType='POISONED_BETA', WeaponSpeed='999999.0',
             ProjectileObject='NONE', RadiusDamageAffects=ALLE, DelayBetweenShots='0', ClipSize='0', ClipReloadTime='0', FireFX='WeaponFX_BombTruckHighExplosiveBioBombDetonation',
             FireOCL='OCL_PoisonFieldUpgradedLarge')
    # ---- Stealth
    aus += w('Viper', **panzerrohr, PrimaryDamage='130.0', PrimaryDamageRadius='5.0', AttackRange='235.0', FireSound='MarauderTankWeapon', DelayBetweenShots='3200', ClipSize='0', ClipReloadTime='0')
    aus += w('Gecko', **{**rakete, 'DamageType': 'INFANTRY_MISSILE'}, AntiAirborneVehicle='Yes', PrimaryDamage='70.0', PrimaryDamageRadius='6.0', AttackRange='190.0', DelayBetweenShots='400', ClipSize='2', ClipReloadTime='4500')
    aus += w('Nachtwerfer', **{**bogen, **bonus, 'WeaponSpeed': '260', 'FireFX': 'FX_StingerMissileIgnition'}, PrimaryDamage='45.0', PrimaryDamageRadius='14.0', SecondaryDamage='18.0', SecondaryDamageRadius='28.0',
             AttackRange='330.0', MinimumAttackRange='110.0', ScatterRadius='34.0', ProjectileObject=N + 'Rakete', ProjectileExhaust='MissileExhaust', FireSound='RocketBuggyWeapon',
             ProjectileDetonationFX='WeaponFX_RocketBuggyMissileDetonation', DelayBetweenShots='180', ShotsPerBarrel='1', ClipSize='12', ClipReloadTime='12000', AutoReloadsClip='Yes')
    s = ersetze(re.sub(r'[ \t]*;[^\n]*', '', original(ini, 'Weapon', 'ECMTankVehicleDisabler')), r'^Weapon\s+\S+', f'Weapon {N}Schleier')
    aus += ersetze(s, r'^(\s*AttackRange\s*=\s*)\S+', r'\g<1>215.0') + '\n\n'
    aus += w('Basilisk', **{**panzerrohr, 'FireFX': 'WeaponFX_NukeCannonMuzzleFlash', 'WeaponSpeed': '600'}, PrimaryDamage='320.0', PrimaryDamageRadius='8.0', SecondaryDamage='60.0', SecondaryDamageRadius='22.0',
             AttackRange='285.0', FireSound='NukeCannonWeapon', DelayBetweenShots='3400', ClipSize='0', ClipReloadTime='0')
    aus += w('BasiliskZwei', **rakete, **luft, PrimaryDamage='45.0', PrimaryDamageRadius='8.0', AttackRange='285.0', DelayBetweenShots='200', ClipSize='6', ClipReloadTime='6000')
    # ---- Demolition
    aus += w('Rollbombe', PrimaryDamage='1.0', PrimaryDamageRadius='1.0', AttackRange='3.0', DamageType='EXPLOSION', DeathType='SUICIDED', WeaponSpeed='99999.0', ProjectileObject='NONE',
             DamageDealtAtSelfPosition='Yes', RadiusDamageAffects='SELF SUICIDE', DelayBetweenShots='0', ClipSize='1', ClipReloadTime='0', AutoReloadsClip='No')
    knall = dict(AttackRange='5.0', DamageType='EXPLOSION', DeathType='EXPLODED', WeaponSpeed='99999.0', ProjectileObject='NONE', DamageDealtAtSelfPosition='Yes',
                 DelayBetweenShots='0', ClipSize='1', ClipReloadTime='0', AutoReloadsClip='No')
    aus += w('RollbombeTod', **knall, PrimaryDamage='550.0', PrimaryDamageRadius='28.0', SecondaryDamage='180.0', SecondaryDamageRadius='60.0', RadiusDamageAffects='ENEMIES NEUTRALS NOT_SIMILAR',
             FireFX='WeaponFX_BombTruckDefaultBombDetonation', FireOCL='OCL_FireFieldSmall', FireSound='CarBomberDie')
    aus += w('Brecher', **bogen, PrimaryDamage='220.0', PrimaryDamageRadius='20.0', SecondaryDamage='80.0', SecondaryDamageRadius='42.0', AttackRange='165.0', MinimumAttackRange='15.0',
             WeaponRecoil='16', ProjectileObject=N + 'Moerser', FireSound='NukeCannonWeapon', ProjectileDetonationFX='WeaponFX_BombTruckDefaultBombDetonation', DelayBetweenShots='5500', ClipSize='0', ClipReloadTime='0')
    aus += w('Schleuder', **{**bogen, 'FireFX': 'NONE', 'WeaponSpeed': '120'}, PrimaryDamage='110.0', PrimaryDamageRadius='22.0', SecondaryDamage='40.0', SecondaryDamageRadius='45.0', AttackRange='290.0',
             MinimumAttackRange='80.0', ScatterRadius='12.0', ProjectileObject=N + 'Fass', FireSound='RangerFlashBangWeapon', ProjectileDetonationFX='WeaponFX_RocketBuggyMissileDetonation',
             ProjectileDetonationOCL='OCL_FireFieldSmall', DelayBetweenShots='5000', ClipSize='0', ClipReloadTime='0')
    aus += w('Funker', **{**rakete, 'FireSound': 'RocketBuggyWeapon', 'ProjectileObject': 'RocketBuggyMissile'}, PrimaryDamage='28.0', PrimaryDamageRadius='9.0', ScatterRadius='9.0', AttackRange='225.0',
             DelayBetweenShots='130', ShotsPerBarrel='1', ClipSize='12', ClipReloadTime='7500')
    aus += w('Weltende', **bogen, PrimaryDamage='160.0', PrimaryDamageRadius='24.0', SecondaryDamage='60.0', SecondaryDamageRadius='48.0', AttackRange='270.0', MinimumAttackRange='40.0', WeaponRecoil='8',
             ProjectileObject=N + 'Moerser', FireSound='NukeCannonWeapon', ProjectileDetonationFX='WeaponFX_BombTruckDefaultBombDetonation', DelayBetweenShots='900', ShotsPerBarrel='1', ClipSize='2', ClipReloadTime='4500')
    aus += w('WeltendeZwei', PrimaryDamage='900.0', PrimaryDamageRadius='60.0', SecondaryDamage='250.0', SecondaryDamageRadius='130.0', AttackRange='450.0', MinimumAttackRange='200.0', DamageType='EXPLOSION',
             DeathType='EXPLODED', ProjectileObject=N + 'Riesenrakete', ProjectileExhaust='ScudMissileExhaust', FireFX='FX_ScudLauncherIgnition', FireSound='ScudLauncherWeapon', PreAttackDelay='500',
             PreAttackType='PER_SHOT', ProjectileDetonationFX='WeaponFX_BombTruckHighExplosiveBombDetonation', ProjectileDetonationOCL='OCL_FireFieldUpgradedSmall', RadiusDamageAffects=ALLE + ' NOT_SIMILAR',
             DelayBetweenShots='1', ClipSize='1', ClipReloadTime='45000', AutoReloadsClip='Yes', ProjectileCollidesWith='STRUCTURES', **bonus)
    aus += w('WeltendeTod', **knall, PrimaryDamage='1200.0', PrimaryDamageRadius='80.0', SecondaryDamage='400.0', SecondaryDamageRadius='160.0', RadiusDamageAffects=ALLE,
             FireFX='WeaponFX_BombTruckHighExplosiveBombDetonation', FireOCL='OCL_FireFieldUpgradedSmall', FireSound='CarBomberDie')
    return aus


def schmiede(v, side, nr):
    """Das Gebäude: wie der Flugplatz, aber mit einer Ausfahrt statt Rollbahnen."""
    m = SCHMIEDE[v]
    s = gla_luft.flugplatz(v, side, m, nr)
    s = s.replace('JudgementGlaFlugplatz', 'JudgementGlaSchmiede').replace('JGGSymbolPlatz', 'JGKSymbolSchmiede')
    rauch = ('' if v == 'Slth_' else '      ParticleSysBone = Smoke01 {0}\n      ParticleSysBone = Smoke02 {0}\n').format('ToxicSmoke' if v == 'Chem_' else 'ChimneySmoke')
    s = re.sub(r'^    ExtraPublicBone[^\n]*\n', '', s, flags=re.M)
    s = re.sub(r'^      ParticleSysBone = Smoke0[12] SmolderingSmoke\n', '', s, flags=re.M)
    s, n = re.subn(rf'(ConditionState = (?!PARTIALLY)[^\n]*\n      Model = {m}(?:_\w+)?\n)(?=      Particle|    End)', lambda k: k.group(1) + ('' if 'N\n' in k.group(1)[-4:] else rauch), s)
    if n < 12:
        raise SystemExit(f'gla_panzer: Zustände der Schmiede: {n}')
    s = ersetze(s, r'^  Behavior = ParkingPlaceBehavior\b(?:.|\n)*?^  End\n', '''  Behavior = DefaultProductionExitUpdate ModuleTag_10
    UnitCreatePoint = X: -16.0 Y: 0.0 Z: 0.0
    NaturalRallyPoint = X: 62.0 Y: 0.0 Z: 0.0
  End
''')
    s = s.replace(' FS_AIRFIELD', '')
    for feld, wert in (('PlacementViewAngle', -45), ('BuildCost', 2000), ('BuildTime', '30.0'), ('GeometryMajorRadius', '52.0'), ('GeometryMinorRadius', '49.0'), ('GeometryHeight', '30.0')):
        s = ersetze(s, rf'^(  {feld}\s*=\s*)\S+', rf'\g<1>{wert}')
    s = ersetze(s, r'^(    (?:MaxHealth|InitialHealth)\s*=\s*)\S+', r'\g<1>2000.0', 2)
    s = ersetze(s, r'^(    SubdualDamageCap\s*=\s*)\S+', r'\g<1>2200')
    s = ersetze(s, r'^(    NumDoorAnimations\s*=\s*)\S+', r'\g<1>1')
    return ersetze(s, r'^  GeometryIsSmall = No\n', '  GeometryIsSmall = No\n  FactoryExitWidth = 40\n')


def loch(ini, v):
    return gla_luft.loch(ini, v).replace('JudgementGlaFlugplatzLoch', 'JudgementGlaSchmiedeLoch')


def knoepfe():
    aus = ''
    for v, _, _, nr in GENERAELE:
        aus += (f'CommandButton {v}Command_JudgementBaueGlaSchmiede\n  Command = DOZER_CONSTRUCT\n  Object = {v}JudgementGlaSchmiede\n'
                f'  TextLabel = CONTROLBAR:JudgementGlaSchmiede\n  ButtonImage = JGKSymbolSchmiede{nr}\n  ButtonBorderType = BUILD\n'
                '  DescriptLabel = CONTROLBAR:ToolTipJudgementGlaSchmiede\nEnd\n\n')
        for e in PANZER[v]:
            aus += (f'CommandButton {v}Command_JudgementBaueGlaPz{e}\n  Command = UNIT_BUILD\n  Object = {v}{N}{e}\n  TextLabel = CONTROLBAR:{N}{e}\n'
                    f'  ButtonImage = JGKSymbol{e}\n  ButtonBorderType = BUILD\n  DescriptLabel = CONTROLBAR:ToolTip{N}{e}\nEnd\n\n')
    return aus + f'''CommandButton Command_{N}Riesenrakete
  Command = FIRE_WEAPON
  WeaponSlot = SECONDARY
  Options = OK_FOR_MULTI_SELECT NEED_TARGET_ENEMY_OBJECT NEED_TARGET_NEUTRAL_OBJECT NEED_TARGET_POS CONTEXTMODE_COMMAND
  TextLabel = CONTROLBAR:{N}Riesenrakete
  ButtonImage = JGKSymbolWeltende
  CursorName = Target
  InvalidCursorName = GenericInvalid
  ButtonBorderType = ACTION
  DescriptLabel = CONTROLBAR:ToolTip{N}Riesenrakete
End
'''


def knopfleisten():
    aus = ''
    for v in SEITEN:
        aus += f'CommandSet {v}JudgementGlaSchmiedeCommandSet\n' + ''.join(f'  {i} = {v}Command_JudgementBaueGlaPz{e}\n' for i, e in enumerate(PANZER[v], 1))
        aus += '  13 = Command_SetRallyPoint\n  14 = Command_Sell\nEnd\n\n'
        for e in PANZER[v]:
            k = '  1 = Command_RadarVanScan\n' if e == RADAR[v] else f'  1 = Command_{N}Riesenrakete\n' if e == 'Weltende' else ''
            for name, mehr in (('', ''), ('Upgrade', '  9 = Demo_Command_TertiarySuicide\n')) if v == 'Demo_' and e != 'Rollbombe' else (('', ''),):
                aus += f'CommandSet {v}{N}{e}CommandSet{name}\n{k}{mehr}  11 = Command_AttackMove\n  13 = Command_Guard\n  14 = Command_Stop\nEnd\n\n'
    return aus


def symbole():
    aus = ''
    for i, name in enumerate(SYMBOLE):
        x, y = i % 8 * 256, i // 8 * 256
        aus += (f'MappedImage JGKSymbol{name}\n  Texture = JGKSYMB.tga\n  TextureWidth = 2048\n  TextureHeight = 1024\n'
                f'  Coords = Left:{x} Top:{y} Right:{x + 256} Bottom:{y + 204}\n  Status = NONE\nEnd\n\n')
    return aus


def build_files(ini):
    k, p = '; GLA-Panzer, erzeugt von GameData/Judgement/gla_panzer.py\n\n', 'Data\\INI\\'
    objekte = geschosse(ini) + ''.join(schmiede(v, side, nr) + '\n' + loch(ini, v) + '\n' for v, side, _, nr in GENERAELE)
    objekte += ''.join(einheit(ini, v, e) for v in SEITEN for e in PANZER[v])
    return {p + 'Object\\JudgementGlaPanzer.ini': k + objekte, p + 'Weapon\\JudgementGlaPanzer.ini': k + waffen(ini), p + 'Locomotor\\JudgementGlaPanzer.ini': k + fahrwerke(ini),
            p + 'CommandButton\\JudgementGlaPanzer.ini': k + knoepfe(), p + 'CommandSet\\JudgementGlaPanzer.ini': k + knopfleisten(),
            p + 'MappedImages\\HandCreated\\JudgementGlaPanzer.ini': k + symbole()}
