"""Superwaffengeneral (USA): neue Waffenfabrik, Stellungs-Dozer und die Stellungen Atlas, Tomahawk, Longrange-Turm und Bunker.

Vorbilder kommen aus den Original-Daten, Modelle aus scripts/models/superwaffen (Paket SuperwaffenZH.big), Bilder aus Bilder/JGX*.png,
Texte aus Texte/Superwaffen.txt. Der Dozer baut nur Stellungen und kommt aus Kommandozentrale und neuer Fabrik.
Die alte Waffenfabrik bleibt; Fahrzeuge, die sie brauchen, sind auch mit der neuen baubar.
"""
import os
import re

import mercer_general as m
from mercer_general import RAUCH, RAUCH_KLEIN, dran, eigenes_modell, ersetze, felder, ohne_block, original, setze, tausche_block, turmknochen, waffen_neu

N = 'JudgementSupW'
V = 'SupW_America'
BILD = {'Fabrik': 'JGXFabrik', 'StellungsDozer': 'JGXDozer', 'Atlas': 'JGXAtlas', 'Tomahawk': 'JGXTomahawk', 'Longrange': 'JGXLongrange', 'Bunker': 'JGXBunker'}
# Name: Vorbild, Preis, Bauzeit, Strom, Leben, Voraussetzungen, Wissenschaft
BAUTEN = {
    'Fabrik': ('WarFactory', 2500, 20, -2, 3000, ('WarFactory',), None),
    'Atlas': ('PatriotBattery', 3500, 50, -10, 3000, ('StrategyCenter',), 'SCIENCE_Rank3'),
    'Tomahawk': ('PatriotBattery', 2000, 35, -5, 1500, ('WarFactory',), None),
    'Longrange': ('PatriotBattery', 1600, 30, -4, 1200, ('PowerPlant',), None),
    'Bunker': ('FireBase', 800, 20, 0, 2500, ('PowerPlant',), None),
}
DOZER_LEISTE = {1: f'Command_{N}Atlas', 2: f'Command_{N}Tomahawk', 3: f'Command_{N}Longrange', 4: f'Command_{N}Bunker',
                5: f'{"SupW_"}Command_ConstructAmericaPatriotBattery', 6: 'SupW_Command_ConstructAmericaFireBase', 14: 'Command_DisarmMinesAtPosition'}


def kopf(ini, name, von, preis, zeit, voraus, science=None):
    m.GERADE[0] = N + name
    s = original(ini, 'Object', V + von)
    s = ersetze(s, r'^Object[ \t]+\S+', f'Object {N}{name}')
    s = ohne_block(s, r'Prerequisites\b')
    s = setze(setze(s, 'DisplayName', f'OBJECT:{N}{name}'), 'BuildTime', f'{zeit}.0')
    if voraus:
        voraus = '  Prerequisites\n' + ''.join(f'    Object = {V}{v}{" " + N + "Fabrik" if v == "WarFactory" and name != "Fabrik" else ""}\n' for v in voraus) + (f'    Science = {science}\n' if science else '') + '  End\n'
    s = ersetze(s, r'^(  BuildCost[ \t]*=)[^\n]*\n', lambda t: f'{t.group(1)} {preis}\n{voraus or ""}')
    return setze(setze(s, 'ButtonImage', BILD[name]), 'SelectPortrait', BILD[name])


def bau(ini, name):
    von, preis, zeit, strom, leben, voraus, science = BAUTEN[name]
    s = kopf(ini, name, von, preis, zeit, voraus, science)
    s = setze(setze(setze(s, 'EnergyProduction', strom), 'MaxHealth', f'{leben}.0'), 'InitialHealth', f'{leben}.0')
    if name == 'Fabrik':
        s = setze(s, 'CommandSet', N + 'FabrikCommandSet')
        s = eigenes_modell(s, 'JGXFAB', 53, 60, 38, RAUCH, geruest=(2, 3, 5, 6, 7, 8), dampf=(('DAMPF01', 'SteamVent'), ('DAMPF02', 'SteamVent')))
        s = re.sub(r'\bABWarFact_A8[DE]?\b', 'JGXFABT', s)
        s = re.sub(r'\bABWarFact_A2\b', 'JGXFABW', s)
        return tausche_block(s, r'Draw\s*=\s*W3DModelDraw ModuleTag_03\b', m._arme('JGXFABK'))
    if name == 'Bunker':
        s = ohne_block(s, r'WeaponSet\b', 1)
        s = ohne_block(s, r'Behavior\s*=\s*AIUpdateInterface\b', 1)
        s = s.replace(' CAN_ATTACK ATTACK_NEEDS_LINE_OF_SIGHT', '').replace(' SPAWNS_ARE_THE_WEAPONS', '').replace('HiveStructureBody', 'StructureBody')
        s = ersetze(s, r'^    PropagateDamageTypesToSlavesWhenExisting[^\n]*\n', '')
        s = ersetze(s, r'^    (?:DamagePercentToUnits|IsEnclosingContainer)[^\n]*\n', '', 2)
        s = setze(setze(setze(s, 'ContainMax', 8), 'CommandSet', N + 'BunkerCommandSet'), 'VoiceSelect', 'BunkerSelect')
        return eigenes_modell(s, 'JGXBUN', 21, 21, 15, RAUCH_KLEIN, geruest=(2, 3))
    s = ohne_block(s, r'Behavior\s*=\s*AssistedTargetingUpdate\b', 1)
    if name == 'Longrange':
        s = waffen_neu(s, ('None', [f'Weapon = PRIMARY {N}LongrangeBoden', f'Weapon = SECONDARY {N}LongrangeLuft', 'PreferredAgainst = PRIMARY VEHICLE INFANTRY',
                                    'PreferredAgainst = SECONDARY BALLISTIC_MISSILE AIRCRAFT', 'ShareWeaponReloadTime = Yes']))
        s = setze(setze(setze(s, 'ControlledWeaponSlots', 'PRIMARY SECONDARY'), 'NaturalTurretPitch', 0), 'GroundUnitPitch', 5)
        s = setze(setze(setze(s, 'DetectionRange', 300), 'VisionRange', 450), 'ShroudClearingRange', 450)
        return eigenes_modell(s, 'JGXLRT', 11, 11, 40, RAUCH_KLEIN, geruest=(2, 3), turm=turmknochen('PRIMARY', 'SECONDARY'))
    # Artillerie: Rohre heben sich erst zum Schuss
    atlas = name == 'Atlas'
    s = waffen_neu(s, ('None', [f'Weapon = PRIMARY {N}{name}Waffe']))
    s = setze(setze(setze(s, 'ControlledWeaponSlots', 'PRIMARY'), 'NaturalTurretPitch', 0 if atlas else 20), 'GroundUnitPitch', 0)
    s = ersetze(s, r'^(      AllowsPitch[^\n]*\n)', rf'\1      FirePitch = {38 if atlas else 40}' + '\n')
    s = setze(setze(s, 'TurretTurnRate', 25 if atlas else 50), 'TurretPitchRate', 25 if atlas else 40)
    s = setze(setze(s, 'MinIdleScanInterval', 6000), 'MaxIdleScanInterval', 12000)
    return eigenes_modell(s, *(('JGXATL', 23, 23, 22) if atlas else ('JGXTOM', 18, 18, 22)), RAUCH_KLEIN, geruest=(2, 3), turm=turmknochen('PRIMARY'))


# Neuer Look der vorhandenen Bauten (scripts/models/superwaffen/festung.py): nur Modell und Bild, keine Werte.
def look_feuerbasis(s):
    marken = ''.join(re.findall(r'^    ExtraPublicBone[^\n]*\n', s, re.M))
    if marken.count('STATION') != 4:
        m.fehler('Feuerbasis: vier Kampfstände erwartet')
    s = eigenes_modell(s, 'JGXFBS', 26, 26, 15, RAUCH_KLEIN, geruest=(2, 3), turm=turmknochen('PRIMARY'))
    return ersetze(s, r'^(  Draw = W3DModelDraw ModuleTag_01\n)', lambda t: t.group(1) + marken)


DAMPF = (('DAMPF01', 'SteamVent'), ('DAMPF02', 'SteamVent'))


def mit_marken(s, zahl, umbau):
    """Umbauen, die öffentlichen Knochen des ersten Moduls dabei behalten (Rollwege, Strahlknoten)."""
    kopf = re.search(r'^  Draw\s*=\s*W3DModelDraw ModuleTag_01\b.*?^  End\b', s, re.M | re.S).group(0)
    marken = re.findall(r'^    ExtraPublicBone[^\n]*\n', kopf, re.M)
    if len(marken) != zahl:
        m.fehler(f'{len(marken)} öffentliche Knochen statt {zahl}')
    return ersetze(umbau(s), r'^(  Draw = W3DModelDraw ModuleTag_01\n)', lambda t: t.group(1) + ''.join(marken))


def tausche_modelle(s, alt, neu, paare):
    for a, b in paare:
        s, zahl = re.subn(rf'\b{alt}_{a}([DE]?)\b', rf'{neu}{b}\1', s)
        if not zahl:
            m.fehler(f'Modell {alt}_{a} fehlt')
    return s


def look_zentrale(s):
    s = eigenes_modell(s, 'JGXZEN', 60, 70, 49, RAUCH, geruest=(4, 5, 6, 7))      # Modul 4 ist das Tor, 5 bis 7 Gerüst und Kran
    return re.sub(r'\bABBtCmdHQ_A7[DE]?\b', 'JGXZENT', s)


def look_fabrik(s):
    s = eigenes_modell(s, 'JGXWAF', 53, 60, 40, RAUCH, geruest=(2, 3, 5, 6, 7, 8))
    s = re.sub(r'\bABWarFact_A8[DE]?\b', 'JGXFABT', s)
    s = re.sub(r'\bABWarFact_A2\b', 'JGXFABW', s)
    return m.tausche_block(s, r'Draw\s*=\s*W3DModelDraw ModuleTag_03\b', m._arme('JGXFABK'))


def look_flugplatz(s):
    s = mit_marken(s, 17, lambda t: eigenes_modell(t, 'JGXFLU', 112, 74, 25, RAUCH, geruest=range(2, 10)))
    return tausche_modelle(s, 'ABArFrcCmd', 'JGXFLU', (('A7', '1'), ('A8', '2'), ('A2', '3'), ('A3', '4'), ('A9', 'W')))


def look_strategie(s):
    s = eigenes_modell(s, 'JGXSTR', 62, 44, 24, RAUCH, geruest=range(2, 10))
    s = tausche_modelle(s, 'ABStrategy', 'JGXSTR', (('A1', '1'), ('A8', 'K'), ('A7', 'W'), ('A2', '2'), ('A3', '3')))
    s = re.sub(r'^(\s*(?:Hide|Show)SubObject\s*=\s*)Chassis[ \t]*$', r'\g<1>RUMPF01A', s, flags=re.M)
    s = ersetze(s, r'^      WeaponMuzzleFlash[^\n]*\n', '      WeaponFireFXBone = PRIMARY Muzzle\n')
    # Wall und Radar stehen im Modell ausgefahren: auf der Baustelle das erste Bild (eingefahren) zeigen
    s, zahl = re.subn(r'^(\s*Model\s*=\s*(JGXSTR[W2])\s*\n)(\s*Flags\s*=\s*)(ADJUST_HEIGHT)', r'\1      Animation = \2.\2\n      AnimationMode = MANUAL\n\3START_FRAME_FIRST \4', s, flags=re.M)
    if zahl != 2:
        m.fehler(f'Strategiezentrum: {zahl} Baustellenzustände statt 2')
    return s


def look_partikel(s):
    s = mit_marken(s, 5, lambda t: eigenes_modell(t, 'JGXPKA', 64, 38, 38, RAUCH, geruest=(2, 3, 4, 5)))
    s = re.sub(r'\bABSDILink_A1([DE]?)\b', r'JGXPKK\1', s)
    # Die Kanone steht im Modell ausgefahren: auf der Baustelle das erste Bild (versenkt) zeigen
    s, zahl = re.subn(r'^(\s*Model\s*=\s*(JGXPKK[DE]?)\s*\n)(\s*Flags\s*=\s*)(ADJUST_HEIGHT)', r'\1      Animation = \2.\2\n      AnimationMode = MANUAL\n\3START_FRAME_FIRST \4', s, flags=re.M)
    if zahl != 3:
        m.fehler(f'Partikelkanone: {zahl} Baustellenzustände statt 3')
    return s


SIGNAL = ('FLARE01', 'LandingZoneSmoke')
# Neues Aussehen: Umbau und Knopfbild. Maße, Preise, Waffen und Fähigkeiten bleiben, wie sie sind.
LOOK = {'FireBase': (look_feuerbasis, 'JGXFeuerbasis'),
        'CommandCenter': (look_zentrale, 'JGXZentrale'),
        'PowerPlant': (lambda s: eigenes_modell(s, 'JGXKRW', 22, 30, 46, RAUCH, dampf=DAMPF, ausbau=True), 'JGXKraftwerk'),
        'Barracks': (lambda s: eigenes_modell(s, 'JGXKAS', 55, 45, 20, RAUCH), 'JGXKaserne'),
        'WarFactory': (look_fabrik, 'JGXWaffenfabrik'),
        'Airfield': (look_flugplatz, 'JGXFlugplatz'),
        'StrategyCenter': (look_strategie, 'JGXStrategiezentrum'),
        'ParticleCannonUplink': (look_partikel, 'JGXPartikelkanone'),
        'PatriotBattery': (lambda s: eigenes_modell(s, 'JGXEMP', 12, 1, 14, RAUCH_KLEIN, geruest=(2, 3), turm=turmknochen('PRIMARY', 'SECONDARY', 'TERTIARY')), 'JGXEmpPatriot'),
        'SupplyCenter': (lambda s: eigenes_modell(s, 'JGXNAS', 44, 45, 24, RAUCH), 'JGXNachschub'),
        'SupplyDropZone': (lambda s: eigenes_modell(s, 'JGXABW', 27, 27, 9, (RAUCH[0], RAUCH[1] + (SIGNAL,)), geruest=(2, 3), dampf=(SIGNAL,)), 'JGXAbwurfzone')}


def hat_bild(bild):
    return os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Bilder', bild + '.png'))


def neue_knopfbilder(t):
    """Die Bauknöpfe des Dozers haben ein eigenes Bild, unabhängig vom Objekt."""
    for name, (_, bild) in LOOK.items():
        if hat_bild(bild):
            t, n = re.subn(rf'(^CommandButton[ \t]+SupW_Command_ConstructAmerica{name}\b(?:(?!^End).)*?^\s*ButtonImage[ \t]*=)[^\r\n]*', rf'\1 {bild}', t, flags=re.M | re.S)
            if n != 1:
                m.fehler(f'Bauknopf {name}: {n} Treffer')
    return t


def neuer_look(t):
    for name, (umbau, bild) in LOOK.items():
        m.GERADE[0] = V + name
        muster = rf'^Object[ \t]+{V}{name}\b.*?^End\b'
        block = re.search(muster, t, re.M | re.S)
        if not block:
            m.fehler('Objekt fehlt')
        s = umbau(block.group(0))
        if hat_bild(bild):
            s = setze(setze(s, 'ButtonImage', bild), 'SelectPortrait', bild)
        t = t[:block.start()] + s + t[block.end():]
    return t


def dozer(ini):
    s = kopf(ini, 'StellungsDozer', 'VehicleDozer', 1200, 8, ())
    s = setze(s, 'CommandSet', N + 'StellungsDozerCommandSet')
    s = setze(setze(s, 'MaxHealth', '400.0'), 'InitialHealth', '400.0')
    bild = ''
    for bed, d in (('', ''), (' REALLYDAMAGED RUBBLE', 'D')):
        q, rauch = 'GRABEN' + d, '      ParticleSysBone = EXHAUSTFX01 DozerSmoke{}\n'
        def zustand(b, zeilen, art):
            return f'    ConditionState = {b}\n      Model = JGXDOZ{d}\n{zeilen}      Animation = JGXDOZ{d}.JGXDOZ{d}\n      AnimationMode = {art}\n      Flags = START_FRAME_FIRST\n    End\n'
        warte = f'      WaitForStateToFinishIfPossible = {q}\n'
        bild += zustand(bed.strip() or 'NONE', rauch.format('Heavy' if d else 'Light') + warte, 'MANUAL')
        bild += zustand('MOVING' + bed, rauch.format('Heavy') + warte, 'MANUAL')
        bild += zustand('PREATTACK_A' + bed, rauch.format('Heavy') + f'      ParticleSysBone = DIRTFX01 DozerDirtFall\n      TransitionKey = {q}\n', 'ONCE')
    s = tausche_block(s, r'Draw\s*=\s*\w+\s+ModuleTag_01\b', '  Draw = W3DTankDraw ModuleTag_01\n    OkToChangeModelColor = Yes\n' + bild + m.KETTEN + '    ParticlesAttachedToAnimatedBones = Yes\n  End')
    for feld, wert in (('GeometryMajorRadius', 20.0), ('GeometryMinorRadius', 12.0), ('GeometryHeight', 20.0)):
        s = setze(s, feld, wert)
    return s


def geschosse(ini):
    m.GERADE[0] = N + 'Geschosse'
    g = ersetze(original(ini, 'Object', 'NukeCannonShell'), r'^Object[ \t]+\S+', f'Object {N}AtlasGranate')
    for feld, wert in (('FirstHeight', 150), ('SecondHeight', 230), ('FirstPercentIndent', '28%'), ('SecondPercentIndent', '72%')):
        g = setze(g, feld, wert)
    t = ersetze(original(ini, 'Object', 'TomahawkMissile'), r'^Object[ \t]+\S+', f'Object {N}TomahawkRakete')
    return g + '\n' + setze(t, 'FuelLifetime', 9000) + '\n'


def waffen():
    alle = dict(RadiusDamageAffects='ALLIES ENEMIES NEUTRALS', DamageType='EXPLOSION', DeathType='EXPLODED', ProjectileCollidesWith='STRUCTURES', AutoReloadsClip='Yes')
    rakete = dict(alle, PrimaryDamage='45.0', PrimaryDamageRadius='8.0', ScatterRadiusVsInfantry='10.0', WeaponSpeed='600', ProjectileObject='PatriotMissile', ProjectileExhaust='MissileExhaust',
                  FireSound='PatriotBatteryWeapon', FireFX='FX_BuggyMissileIgnition', ProjectileDetonationFX='WeaponFX_RocketBuggyMissileDetonation', DelayBetweenShots='200', ClipSize='8', ClipReloadTime='4000')
    boden = dict(AntiGround='Yes', AntiAirborneVehicle='No', AntiAirborneInfantry='No', AntiBallisticMissile='No')
    luft = dict(AntiGround='No', AntiAirborneVehicle='Yes', AntiAirborneInfantry='Yes', AntiBallisticMissile='Yes')
    return (felder('Weapon', N + 'AtlasWaffe', **alle, PrimaryDamage='350.0', PrimaryDamageRadius='30.0', SecondaryDamage='120.0', SecondaryDamageRadius='70.0', ScatterRadiusVsInfantry='15.0',
                   AttackRange='650.0', MinimumAttackRange='150.0', WeaponSpeed='320', WeaponRecoil='5', ProjectileObject=N + 'AtlasGranate', FireFX='WeaponFX_NukeCannonMuzzleFlash',
                   FireSound='NukeCannonWeapon', ProjectileDetonationFX='WeaponFX_BombTruckDefaultBombDetonation', DelayBetweenShots='500', ClipSize='2', ClipReloadTime='9000')
            + felder('Weapon', N + 'TomahawkWaffe', **alle, PrimaryDamage='180.0', PrimaryDamageRadius='15.0', SecondaryDamage='60.0', SecondaryDamageRadius='35.0', ScatterRadiusVsInfantry='20.0',
                     AttackRange='550.0', MinimumAttackRange='120.0', ProjectileObject=N + 'TomahawkRakete', ProjectileExhaust='TomahawkMissileExhaust', FireFX='FX_TomahawkIgnition',
                     ProjectileDetonationFX='WeaponFX_BombTruckDefaultBombDetonation', FireSound='TomahawkWeapon', DelayBetweenShots='900', ClipSize='4', ClipReloadTime='14000')
            + felder('Weapon', N + 'LongrangeBoden', **rakete, **boden, AttackRange='425.0') + felder('Weapon', N + 'LongrangeLuft', **rakete, **luft, AttackRange='600.0'))


def knoepfe():
    aus = ''
    for name, bild in BILD.items():
        aus += felder('CommandButton', f'Command_{N}{name}', Command='UNIT_BUILD' if name == 'StellungsDozer' else 'DOZER_CONSTRUCT', Object=N + name, TextLabel=f'CONTROLBAR:{N}{name}',
                      ButtonImage=bild, ButtonBorderType='BUILD', DescriptLabel=f'CONTROLBAR:ToolTip{N}{name}')
    return aus


def leiste(name, plaetze):
    return f'CommandSet {N}{name}CommandSet\n' + ''.join(f'  {p} = {k}\n' for p, k in sorted(plaetze.items())) + 'End\n\n'


def build_files(ini, dateien):
    def stand(datei):
        n = next(k for k in ini if k.lower() == datei.lower())
        n = next((k for k in dateien if k.lower() == n.lower()), n)
        return n, dateien.get(n, ini.get(n))
    aus = {}
    # Fahrzeuge brauchen eine der beiden Fabriken
    n, t = stand('Data\\INI\\Object\\SuperWeaponGeneral.ini')
    t, zahl = re.subn(r'^(\s*Object\s*=\s*SupW_AmericaWarFactory)\b(?![^\n;]*Fabrik)', rf'\1 {N}Fabrik', t, flags=re.M)
    if zahl < 8:
        m.fehler(f'Voraussetzung Waffenfabrik: nur {zahl} Treffer')
    aus[n] = neuer_look(t.replace('\r\n', '\n'))
    # Neue Knöpfe auf freien Plätzen
    n, t = stand('Data\\INI\\CommandSet.ini')
    fabrik = {}
    for satz, platz, knopf in (('SupW_AmericaDozerCommandSet', 10, 'Fabrik'), ('SupW_AmericaCommandCenterCommandSet', 3, 'StellungsDozer'), ('SupW_AmericaWarFactoryCommandSet', None, None)):
        block = re.search(rf'^CommandSet[ \t]+{satz}\b.*?^End', t, re.M | re.S).group(0)
        belegt = {int(a): b for a, b in re.findall(r'^\s*(\d+)\s*=\s*(\S+)', block, re.M)}
        if platz is None:
            fabrik = belegt
            continue
        if platz in belegt:
            m.fehler(f'{satz}: Platz {platz} ist belegt')
        t = t.replace(block, block[:-3] + f'  {platz} = Command_{N}{knopf}\nEnd', 1)
    if 1 in fabrik:
        m.fehler('Platz 1 der Waffenfabrik ist belegt')
    aus[n] = t
    n, knopf = stand('Data\\INI\\CommandButton.ini')
    aus[n] = neue_knopfbilder(knopf)
    for k in DOZER_LEISTE.values():
        if N not in k and not re.search(rf'^CommandButton[ \t]+{k}\b', knopf, re.M):
            m.fehler(f'Knopf {k} fehlt')
    kopfzeile = '; Erzeugt von GameData/Judgement/superwaffen_general.py. Hier nichts ändern.\n\n'
    bunker = {**{i: 'Command_BunkerExit' for i in range(1, 9)}, 9: 'Command_Evacuate', 13: 'Command_Stop', 14: 'Command_Sell'}
    neu = {'Object': '\n\n'.join([bau(ini, b) for b in BAUTEN] + [dozer(ini), geschosse(ini)]), 'Weapon': waffen(), 'CommandButton': knoepfe(),
           'CommandSet': leiste('Fabrik', {**fabrik, 1: f'Command_{N}StellungsDozer'}) + leiste('StellungsDozer', DOZER_LEISTE) + leiste('Bunker', bunker)}
    aus.update({f'Data\\INI\\{o}\\JudgementSuperwaffen.ini': kopfzeile + x for o, x in neu.items()})
    return aus
