"""BRICS, die vierte Seite neben USA, China und GLA. Konzept: Plan/BRICS-Fraktion im Vault, Baukasten: general_bau.py.

Etappe 1: Zentrale, Kraftwerk, Nachschub, Kaserne, Pionierpanzer, Laster und vier Soldaten.
Etappe 2: Panzerwerk, Geschützturm, Flugabwehr (Radar nur als Aufrüstung) und vier Kampffahrzeuge.
Etappe 3: Flugplatz, Mehrzweckjäger, Transporthubschrauber. Die gemeinsamen Einheiten sind höchstens Durchschnitt,
nie besser als das Gegenstück zum gleichen Preis; das Besondere kommt mit den Partnerländern.
Modelle: scripts/models/brics, Pakete BricsInfanterie, BricsFahrzeuge und BricsBauten.
"""
import os
import re

from china_bauten import tor
from china_superwaffen import S0, teilchen
from general_bau import KETTE, RAD, General, bloecke, dran, ersetze, fahrwerk, fahrzeugbild, felder, hangartore, hausbild, modul, ohne_block, original, saetze, setze, ton, waffe, zustaende

N = 'JudgementBrics'
HIER = os.path.dirname(os.path.abspath(__file__))
LADEBILD = 'JGBricsLaden'


class Brics(General):
    def steuerleiste(self, ini):
        s = super().steuerleiste(ini)
        for f, w in (('RightHUDImage', self.wappen), ('CommandBarBorderColor', 'R:112 G:84 B:40 A:255'), ('ButtonBorderBuildColor', 'R:190 G:150 B:78 A:255')):
            s = ersetze(s, rf'^([ \t]*{f}[ \t]+)[^\n]*', rf'\g<1>{w}')
        return s


G = Brics(N, 'Brics', 'AmericaSuperWeaponGeneral', 'JBB', {
    'BricsInfanterie': (('Schuetze', 'Panzerjaeger', 'Pionier', 'Sanitaeter', 'Minenfeld'), 256, 256),
    'BricsFahrzeuge': (('Pionierpanzer', 'Laster', 'Kampfpanzer', 'Schuetzenpanzer', 'Flakpanzer', 'Spaehwagen'), 512, 204),
    'BricsBauten': (('Zentrale', 'Kraftwerk', 'Nachschub', 'Kaserne'), 512, 204),
    'BricsBauten2': (('Panzerwerk', 'Geschuetzturm', 'Flugabwehr', 'Radar', 'Flugplatz'), 512, 204),
    'BricsFlieger': (('Jaeger', 'Hubschrauber'), 512, 204)}, 'JGBricsWappen')

GEBAEUDE = ('Kraftwerk', 'Nachschub', 'Kaserne', 'Panzerwerk', 'Geschuetzturm', 'Flugabwehr', 'Flugplatz', 'Zentrale')
KAMPFWAGEN = {'Kampfpanzer': 'JBVPANZ', 'Schuetzenpanzer': 'JBVSPZ', 'Flakpanzer': 'JBVFLAK', 'Spaehwagen': 'JBVSPAEH'}
FAHRZEUGE = {'Pionierpanzer': 'JBVBAU', 'Laster': 'JBVLAST', **KAMPFWAGEN}
FLIEGER = {'Jaeger': 'JBFJAEG', 'Hubschrauber': 'JBFHELI'}
RADAR = f'Upgrade_{N}Radar'
SOLDATEN = ('Schuetze', 'Panzerjaeger', 'Pionier', 'Sanitaeter')
EROBERN = 'Upgrade_InfantryCaptureBuilding'


# ---------------------------------------------------------------- Fahrzeuge
def turm(platz='PRIMARY', dreh=120, *mehr):
    return modul('AIUpdateInterface', '03', 'Turret', f'  TurretTurnRate = {dreh}', '  RecenterTime = 5000', f'  ControlledWeaponSlots = {platz}', *('  ' + m for m in mehr), 'End', 'AutoAcquireEnemiesWhenIdle = Yes')


def blitz(*platz):
    return ''.join(f'      WeaponMuzzleFlash = {p} MUZZLEFX\n' for p in platz)


def beide(boden, luft):
    return saetze(('None', [f'Weapon = PRIMARY {N}{boden}', f'Weapon = SECONDARY {N}{luft}', 'PreferredAgainst = SECONDARY AIRCRAFT']))


def kampfwagen(ini):
    neigen = ('TurretPitchRate = 120', 'AllowsPitch = Yes', 'MinPhysicalPitch = -5')
    rohr = {'PRIMARY': ('MUZZLE', 'BARREL')}
    s = lambda w: saetze(('None', [f'Weapon = PRIMARY {N}{w}']))
    aus = G.fahrzeug(ini, 'Kampfpanzer', fahrzeugbild('JBVPANZ', KETTE, rohr, 'TURRET TURRETEL', mehr=blitz('PRIMARY')), 900, 10, 440, (16, 9.8, 12.5), 'AmericaTankCrusader', 'CrusaderLocomotor', s('Panzerkanone'), turm(dreh=150), walze=2, sicht=150)
    bus = modul('TransportContain', '20', PassengersAllowedToFire='No', Slots=6, DamagePercentToUnits='50%', AllowInsideKindOf='INFANTRY', ExitDelay=250, NumberOfExitPaths=1, GoAggressiveOnExit='Yes')
    aus += G.fahrzeug(ini, 'Schuetzenpanzer', fahrzeugbild('JBVSPZ', KETTE, rohr, 'TURRET TURRETEL', mehr=blitz('PRIMARY')), 900, 11, 300, (16.7, 9.4, 15), 'AmericaVehicleHumvee', N + 'KettenLoco', s('Bordkanone'), turm('PRIMARY', 180, *neigen), bus,
                      arten='TRANSPORT', walze=2, slots=6)
    vier = {p: ('MUZZLE', 'BARREL') for p in ('PRIMARY', 'SECONDARY')}
    aus += G.fahrzeug(ini, 'Flakpanzer', fahrzeugbild('JBVFLAK', KETTE, vier, 'TURRET TURRETEL', mehr=blitz(*vier)), 800, 10, 280, (14.6, 9.2, 16), 'AmericaTankCrusader', N + 'KettenLoco', beide('FlakBoden', 'FlakLuft'),
                      turm('PRIMARY SECONDARY', 180, *neigen, 'NaturalTurretPitch = 40', 'FiresWhileTurning = Yes'), panzer='AntiAirVehicle', walze=2, sicht=150).replace('DamageFX = TruckDamageFX', 'DamageFX = TankDamageFX')
    spuert = modul('StealthDetectorUpdate', '20', DetectionRate=500, DetectionRange=225, CanDetectWhileGarrisoned='No', CanDetectWhileContained='No')
    return aus + G.fahrzeug(ini, 'Spaehwagen', fahrzeugbild('JBVSPAEH', RAD, {'PRIMARY': ('MUZZLE', None)}, 'TURRET TURRETEL', 2, mehr=blitz('PRIMARY')), 500, 7, 200, (12, 6.4, 13), 'AmericaVehicleHumvee', 'HumveeLocomotor', s('Bordgewehr'),
                            turm('PRIMARY', 180, *neigen), spuert, panzer='HumveeArmor', sicht=225)


def fahrzeuge(ini):
    aus = G.fahrzeug(ini, 'Pionierpanzer', fahrzeugbild('JBVBAU', KETTE, bewegung=(('', 'A', 'MANUAL', 'START_FRAME_FIRST'), ('ACTIVELY_CONSTRUCTING', 'A', 'LOOP'))), 1000, 5, 280, (17, 9, 14), 'AmericaVehicleDozer', N + 'BauLoco', '',
                     modul('DozerAIUpdate', '03', RepairHealthPercentPerSecond='2%', BoredTime=5000, BoredRange=150, AutoAcquireEnemiesWhenIdle='Yes'),
                     modul('StealthDetectorUpdate', '20', DetectionRate=500, CanDetectWhileGarrisoned='No', CanDetectWhileContained='No', ExtraRequiredKindOf='MINE'), arten='DOZER', panzer='DozerArmor', walze=2, schwer=True)
    aus += G.fahrzeug(ini, 'Laster', fahrzeugbild('JBVLAST', RAD, achsen=4, versteckt='LADUNG01', bewegung=(('', None), ('CARRYING', None))), 600, 7, 320, (18, 7, 13), 'AmericaVehicleHumvee', 'SupplyTruckLocomotor', '',
                      modul('SupplyTruckAIUpdate', '03', MaxBoxes=4, SupplyCenterActionDelay=400, SupplyWarehouseActionDelay=1000, SupplyWarehouseScanDistance=700), arten='HARVESTER', panzer='TruckArmor', walze=2, schwer=True)
    return re.sub(r'(ConditionState = CARRYING[^\n]*\n(?:(?!    End).*\n)*?)      HideSubObject = LADUNG01', r'\1      ShowSubObject = LADUNG01', aus) + kampfwagen(ini)


# ---------------------------------------------------------------- Flieger
def bilder(zustaende_):
    return '  Draw = W3DModelDraw ModuleTag_01\n    OkToChangeModelColor = Yes\n    ExtraPublicBone = RopeStart\n    ExtraPublicBone = RopeEnd\n' + ''.join(
        f'    {f"ConditionState = {b}" if b else "DefaultConditionState"}\n{z}    End\n' for b, z in zustaende_) + '  End\n'


def flieger(ini, name, von, bild, preis, zeit, leben, masse, loco, waffen, weg):
    """Verhalten, Absturz und Landung vom Original; Modell, Waffen und Werte sind eigen"""
    s = ersetze(original(ini, 'Object', von), r'^Object[ \t]+[^\n]*', f'Object {N}{name}')
    s = re.sub(r'^  (?:UpgradeCameo\d|MaxSimultaneousOfType)\s*=[^\n]*\n', '', s, flags=re.M)
    for b in ('Prerequisites\\b', *weg):
        s = ohne_block(s, b)
    alt = bloecke(s, r'Draw\b')
    for d in alt[1:]:
        s = s.replace(d, '', 1)
    s = ersetze(s.replace(alt[0], bild, 1), r'^  DisplayName\b', lambda m: waffen + G.braucht(['Flugplatz']) + m[0])
    x, y, h = masse
    for f, w in (('SelectPortrait', G.symbol(name)), ('ButtonImage', G.symbol(name)), ('DisplayName', f'OBJECT:{N}{name}'), ('Side', G.seite), ('BuildCost', preis), ('BuildTime', zeit), ('CommandSet', f'{N}{name}Set'),
                 ('MaxHealth', f'{leben}.0'), ('InitialHealth', f'{leben}.0'), ('GeometryMajorRadius', f'{x:.1f}'), ('GeometryMinorRadius', f'{y:.1f}'), ('GeometryHeight', f'{h:.1f}')):
        s = setze(s, f, w)
    return ersetze(s, r'^(  Locomotor\s*=\s*SET_NORMAL)[^\n]*', rf'\1 {loco}').rstrip() + '\n\n'


def luftwaffe(ini):
    spur = '      ParticleSysBone = WINGTIP01 JetContrail\n      ParticleSysBone = WINGTIP02 JetContrail\n'
    feuer = '      ShowSubObject = BurnerFX01 BurnerFX02\n      ParticleSysBone = EXHAUST01 JetExhaust\n      ParticleSysBone = EXHAUST02 JetExhaust\n'
    zu = '      HideSubObject = BurnerFX01 BurnerFX02\n'
    m = lambda e: f'      Model = JBFJAEG{e}\n      WeaponLaunchBone = PRIMARY WeaponA\n      WeaponFireFXBone = PRIMARY WeaponA\n'
    z = [(' '.join(x for x in (s, f) if x), m('_D' if s else '') + w) for s in ('', 'REALLYDAMAGED', 'RUBBLE') for f, w in (('', zu), ('JETEXHAUST', zu + spur), ('JETEXHAUST JETAFTERBURNER', feuer + spur))]
    jaeger = flieger(ini, 'Jaeger', 'ChinaJetMIG', bilder(z), 1300, 15, 160, (14, 7, 5), N + 'JaegerLoco', saetze(('None', [f'Weapon = PRIMARY {N}Jaegerrakete'])),
                     (r'WeaponSet\b', r'WeaponSet\b', r'Behavior\s*=\s*WeaponSetUpgrade\b', r'Behavior\s*=\s*MaxHealthUpgrade\b'))
    jaeger = setze(re.sub(r'^ +OCL(?:OnGroundDeath|InitialDeath|Secondary|HitGround)\s*=[^\n]*\n', '', jaeger, flags=re.M), 'OCLFinalBlowUp', f'OCL_{N}JaegerWrack')
    dreht = lambda e: f'      Model = JBFHELI{e}\n      Animation = JBFHELI{e}.JBFHELI{e}_A\n      AnimationMode = LOOP\n'
    ab = '      Model = JBFHELI_D\n      HideSubObject = Props01 Props02 Propeller01 Propeller02\n'
    heli = flieger(ini, 'Hubschrauber', 'AmericaVehicleChinook', bilder([('', dreht('')), ('REALLYDAMAGED', dreht('_D')), ('RUBBLE', dreht('_D')), ('RUBBLE SPECIAL_DAMAGED', ab)]), 1000, 12, 260, (16, 6, 13), N + 'HeliLoco', '', ())
    heli = heli.replace(' HARVESTER ', ' ')  # holt keinen Nachschub, das machen die Laster
    heli = ersetze(heli, r'^    (?:MaxBoxes|SupplyCenterActionDelay|SupplyWarehouseActionDelay|SupplyWarehouseScanDistance|SuppliesDepletedVoice|UpgradedSupplyBoost)\s*=[^\n]*\n', '', 6)
    for f, w in (('AllowInsideKindOf', 'INFANTRY'), ('FinalRubbleObject', N + 'HeliRumpf')):
        heli = setze(heli, f, w)
    rumpf = ersetze(original(ini, 'Object', 'ChinookRubbleHull'), r'^Object[ \t]+\S+', f'Object {N}HeliRumpf')
    for f, w in (('Model', 'JBFHELI_W'), ('Side', G.seite), ('DisplayName', f'OBJECT:{N}Hubschrauber')):
        rumpf = setze(rumpf, f, w)
    return jaeger + heli + rumpf + '\n\n'


# ---------------------------------------------------------------- Soldaten: {Name: (Einheit mit demselben Skelett, {Modell des Originals: unseres})}
SKELETT = {
    'Schuetze': ('AmericaInfantryRanger', {'AIRngr_SKN': 'JBISCHUE', 'AIRngr_F_SKN': 'JBISCHUEF'}),
    'Panzerjaeger': ('AmericaInfantryMissileDefender', {'NITHNT_SKN': 'JBIPANZ'}),
    'Pionier': ('ChinaInfantryRedguard', {'NICNSC_SKN': 'JBIPION', 'NICNSC_F_SKN': 'JBIPIONF'}),
    'Sanitaeter': ('AmericaInfantryPilot', {'AIRPlt_SKN': 'JBISANI'}),
}


def spricht(ini, von):
    """alle Stimmen von einem anderen Soldaten: das Skelett des Pioniers stammt aus China, die Stimme nicht"""
    def neu(s):
        s = ohne_block(re.sub(r'^  Voice\w+\s*=[^\n]*\n', '', s, flags=re.M), r'UnitSpecificSounds\b')
        return ersetze(setze(s, 'InitiateSound', 'RangerVoiceCapture'), r'^  KindOf\b', lambda m: ton(ini, von) + m[0])
    return neu


def zeichen(aendern):
    """Änderungen am Zeichenmodul: neue Zustände stehen am Ende, bei Gleichstand gewinnt der frühere (Sterben, Fahne hissen)"""
    def neu(d):
        for a, b in aendern[1:]:
            d = ersetze(d, a, b)
        return ersetze(d, r'^  End[ \t]*\n?\Z', lambda m: aendern[0] + '  End\n')
    return neu


def zustand(wann, anim, art, flags='', key='', modell='', mehr=''):
    return (f'    ConditionState = {wann}\n' + (f'      Model = {modell}\n' if modell else '') + f'      Animation = {anim}\n      AnimationMode = {art}\n' + (f'      Flags = {flags}\n' if flags else '')
            + (f'      TransitionKey = {key}\n' if key else '') + mehr + '    End\n')


def anlegen(skelett, nah, fern, key, key2):
    """Erst anlegen (so lang wie PreAttackDelay), dann schießen: sonst geht der erste Schuss in die Luft"""
    return (zustand('USING_WEAPON_A PREATTACK_A', f'{skelett}.{nah}', 'MANUAL', 'START_FRAME_FIRST', key)
            + zustand('USING_WEAPON_A PREATTACK_A REALLYDAMAGED', f'{skelett}.{fern}', 'MANUAL', 'START_FRAME_FIRST', key2))


def schuetze_bild():
    """Der Rückstoß läuft nur während des Feuerstoßes, beim Nachladen hält er still auf das Ziel"""
    s = 'AIRngr_SKL'
    neu = anlegen(s, 'AIRngr_ATA', 'AIRngr_ATA2', 'TRANS_FiringA', 'TRANS_FiringAInjured') + zustand('USING_WEAPON_A RELOADING_A', f'{s}.AIRngr_ATA', 'ONCE', '', 'TRANS_FiringA')
    return zeichen((neu + zustand('USING_WEAPON_A RELOADING_A REALLYDAMAGED', f'{s}.AIRngr_ATA2', 'MANUAL', 'START_FRAME_FIRST', 'TRANS_FiringAInjured'),
                    (r'^(    IgnoreConditionStates\s*=)[^\n]*', r'\1 FIRING_A BETWEEN_FIRING_SHOTS_A')))


def pionier_bild():
    """Beim Minenräumen (MINE_CLEARING) trägt er statt des Gewehrs das Suchgerät und bewegt sich wie der Arbeiter der GLA"""
    a = lambda n: f'UIWRKR_SKL.UIWRKR_{n}'
    such = dict(modell='JBIPIOS')
    beide = lambda wann: f'    AliasConditionState = {wann} REALLYDAMAGED\n'
    neu = zustand('MINE_CLEARING', a('MS'), 'MANUAL', 'START_FRAME_FIRST', 'TRANS_Suchen', **such) + beide('MINE_CLEARING')
    # ohne ATTACKING: gesucht wird der Zustand mit den meisten Treffern, sonst gewänne er auch beim Schießen gegen USING_WEAPON_A allein
    neu += zustand('MINE_CLEARING USING_WEAPON_A', a('MS'), 'LOOP', '', 'TRANS_Suchen', **such) + beide('MINE_CLEARING USING_WEAPON_A')
    neu += '    AliasConditionState = MINE_CLEARING USING_WEAPON_A PREATTACK_A\n' + beide('MINE_CLEARING USING_WEAPON_A PREATTACK_A')
    neu += zustand('MINE_CLEARING MOVING', a('MSW') + ' 50', 'LOOP', 'RANDOMSTART', 'None', **such, mehr='      ParticleSysBone = None InfantryDustTrails\n') + beide('MINE_CLEARING MOVING')
    neu += '    AliasConditionState = MINE_CLEARING MOVING ATTACKING\n' + beide('MINE_CLEARING MOVING ATTACKING')
    neu += f'    TransitionState = TRANS_Stand TRANS_Suchen\n      Model = JBIPIOS\n      Animation = {a("TRB1")}\n      AnimationMode = ONCE\n    End\n'
    neu += f'    TransitionState = TRANS_Suchen TRANS_Stand\n      Model = JBIPIOS\n      Animation = {a("TRB2")}\n      AnimationMode = ONCE\n    End\n'
    return zeichen((anlegen('NICNSC_SKL', 'NICNSC_ATA', 'NICNSC_ATC', 'TRANS_Firing', 'TRANS_FiringDamaged') + neu,
                    (r'^(    IgnoreConditionStates\s*=)[^\n]*', r'\1 FIRING_A BETWEEN_FIRING_SHOTS_A RELOADING_A')))


def soldaten(ini):
    raeumt = ('MINE_CLEARING_DETAIL', ['Weapon = PRIMARY WorkerMineDisarmingWeapon'])
    faehig = 'SpecialAbility|SpecialAbilityUpdate|UnpauseSpecialPowerUpgrade|ArmorUpgrade|LockWeaponCreate'
    s = lambda name, *a, **w: G.soldat(ini, name, SKELETT[name][0], SKELETT[name][1], *a, **w)
    aus = s('Schuetze', 200, 5, 140, '', saetze(('None', [f'Weapon = PRIMARY {N}Gewehr'])), ohne=faehig, bild=schuetze_bild())
    aus += s('Panzerjaeger', 300, 6, 105, '', saetze(('None', [f'Weapon = PRIMARY {N}Startrohr'])), ohne=faehig, sicht=200)
    minen = modul('OCLSpecialPower', '40', SpecialPowerTemplate=N + 'Minenfeld', OCL=f'OCL_{N}Minenfeld', CreateLocation='USE_OWNER_OBJECT')
    aus += s('Pionier', 350, 8, 130, '', saetze(('None', [f'Weapon = PRIMARY {N}Kurzgewehr']), raeumt), minen + modul('StealthDetectorUpdate', '41', DetectionRate=500, DetectionRange=100, ExtraRequiredKindOf='MINE'),
             ohne='ArmorUpgrade|LockWeaponCreate', mehr=spricht(ini, 'AmericaInfantryRanger'), bild=pionier_bild())
    pflege = modul('AutoHealBehavior', '40', StartsActive='Yes', HealingAmount=3, HealingDelay=1000, Radius=90, KindOf='INFANTRY', ShowRadius='Yes', UnitHealPulseParticleSystemName=N + 'Heilung')
    zu_fuss = lambda t: ersetze(re.sub(r'^  Locomotor\s*=\s*SET_NORMAL_UPGRADED[^\n]*\n', '', t, flags=re.M), r'^(  Locomotor\s*=\s*SET_NORMAL)[^\n]*', r'\1 BasicHumanLocomotor')
    return aus + s('Sanitaeter', 350, 8, 110, '', '', pflege, ohne=faehig + '|VeterancyCrateCollide|PilotFindVehicleUpdate|LocomotorSetUpgrade', arten_weg='CAN_ATTACK STEALTH_GARRISON IGNORES_SELECT_ALL NO_GARRISON', mehr=zu_fuss)


# ---------------------------------------------------------------- Gebäude
WERKWEG = (0, 78, 13)  # Erzeugungspunkt, Sammelpunkt, Mitte der Durchfahrt


def torblatt(modell):
    """Das Torblatt ist ein eigenes Modell, damit Fahnen und Radar weiterlaufen; in Trümmern ist es weg"""
    t = tor(modell, 'ModuleTag_03', 1).replace(f'{modell}_A.{modell}_A', f'{modell}_AUF.{modell}_AUF')
    return re.sub(r'(ConditionState = [^\n]*(?:REALLYDAMAGED|RUBBLE)[^\n]*\n      Model = )[^\n]*\n(?:      [^\n]*\n)*', r'\1NONE\n', t)


def radarmast():
    """Der Mast steht erst nach dem Kauf: er ist ein eigenes Modell über der Stellung"""
    aus = '  Draw = W3DModelDraw ModuleTag_04\n    OkToChangeModelColor = Yes\n'
    for kauf in ('', 'WEAPONSET_PLAYER_UPGRADE'):
        for z in ('', 'SOLD'):
            def f(b, s, sn, _):
                e = ('', 'D', 'E')[s] + 'S' * sn
                da = kauf and not z
                bed = ' '.join(x for x in (kauf, z, b) if x) or 'NONE'
                return (f'    ConditionState = {bed}{" RUBBLE" if s == 2 else ""}\n      Model = {"JBBFLAKR" + ("_" + e if e else "") if da else "NONE"}\n'
                        + ('      Animation = JBBFLAKR_A.JBBFLAKR_A\n      AnimationMode = LOOP\n' if da and s < 2 else '') + '    End\n')
            aus += zustaende(f)
    return aus + '  End\n'


def verteidigung():
    """Zwei Stellungen für zwei Aufgaben: der Turm trifft nur am Boden, die Raketen nur in der Luft"""
    art = 'POWERED FS_BASE_DEFENSE IMMUNE_TO_CAPTURE CAN_ATTACK ATTACK_NEEDS_LINE_OF_SIGHT SCORE_CREATE MP_COUNT_FOR_VICTORY'
    fest = dict(strom=-3, voraus=G.braucht(['Kaserne']), sicht=360, panzer='BaseDefenseArmor', tod='Small', zylinder=True)
    neigen = ('TurretPitchRate = 120', 'AllowsPitch = Yes', 'MinPhysicalPitch = -10')
    sieht = lambda **w: modul('StealthDetectorUpdate', '22', DetectionRate=500, DetectionRange=200, CanDetectWhileGarrisoned='No', CanDetectWhileContained='No', **w)
    ruhe = ('MinIdleScanInterval = 2000', 'MaxIdleScanInterval = 6000', 'MinIdleScanAngle = 0', 'MaxIdleScanAngle = 90')
    z = G.gebaeude('Geschuetzturm', hausbild('JBBTURM', turm='TURRET TURRETEL', waffen={'PRIMARY': ('MUZZLE', 'BARREL')}, rauch=2, mehr=blitz('PRIMARY')), 1000, 22, 1000, (12, 12, 20), art, turm('PRIMARY', 90, *neigen, *ruhe) + sieht(),
                   waffen=saetze(('None', [f'Weapon = PRIMARY {N}Turmkanone'])), **fest)
    return z + G.gebaeude('Flugabwehr', hausbild('JBBFLAK', turm='TURRET TURRETEL', waffen={'PRIMARY': ('MUZZLE', None)}, rauch=2) + radarmast(), 1000, 20, 1000, (13, 13, 16), art,
                          turm('PRIMARY', 150, *neigen, 'NaturalTurretPitch = 25', *ruhe) + sieht(RequiresPlayerUpgrade='Yes') + modul('ProductionUpdate', '06') + modul('WeaponSetUpgrade', '23', TriggeredBy=RADAR),
                          waffen=saetze(('None', [f'Weapon = PRIMARY {N}Luftrakete']), ('PLAYER_UPGRADE', [f'Weapon = PRIMARY {N}LuftraketeRadar'])), **fest)


def gebaeude(ini):
    fest = 'CAPTURABLE MP_COUNT_FOR_VICTORY SCORE_CREATE'
    laeuft = (('', 'A', 'LOOP'),)
    raus = lambda n, x0, x1, y=0: modul('DefaultProductionExitUpdate', n, UnitCreatePoint=f'X:{x0} Y:{y} Z:0', NaturalRallyPoint=f'X:{x1} Y:{y} Z:0')
    z = G.gebaeude('Zentrale', hausbild('JBBHQ', laeuft, rauch=3) + torblatt('JBBHQT'), 2000, 45, 5000, (55, 50, 40), fest + ' COMMANDCENTER FS_FACTORY AUTO_RALLYPOINT',
                   modul('PreorderCreate', '20') + modul('ProductionUpdate', '06', NumDoorAnimations=1, DoorOpeningTime=1500, DoorWaitOpenTime=3000, DoorCloseTime=1500, ConstructionCompleteDuration=1500) + raus('21', 3, 78, 36.5) + modul('RadarUpdate', '22', RadarExtendTime=1000) + modul('RadarUpgrade', '23', TriggeredBy='Upgrade_ChinaRadar'),
                   sicht=300, panzer='StructureArmorTough', winkel=-135, breite=25)
    z += G.gebaeude('Kraftwerk', hausbild('JBBKRAFT', laeuft, rauch=3), 900, 10, 900, (39, 39, 30), fest + ' FS_POWER', strom=7)
    z += G.gebaeude('Nachschub', hausbild('JBBNACH', laeuft, rauch=3), 1500, 10, 2000, (46, 40, 28), fest + ' CASH_GENERATOR AUTO_RALLYPOINT FS_SUPPLY_CENTER',
                    modul('SupplyCenterCreate', '20') + modul('ProductionUpdate', '06') + modul('SupplyCenterProductionExitUpdate', '21', UnitCreatePoint='X:0 Y:0 Z:0', NaturalRallyPoint='X:60 Y:0 Z:0')
                    + modul('SpawnBehavior', '22', SpawnNumber=1, SpawnReplaceDelay=9999, SpawnTemplateName=N + 'Laster', OneShot='Yes', CanReclaimOrphans='No', SlavesHaveFreeWill='Yes')
                    + modul('SupplyCenterDockUpdate', '23', AllowsPassthrough='No', NumberApproachPositions=-1), voraus=G.braucht(['Kraftwerk']), tod='Small').replace('  BuildCost = 1500\n', '  BuildCost = 1500\n  RefundValue = 650\n', 1)
    z += G.gebaeude('Panzerwerk', hausbild('JBBWERK', laeuft, rauch=3) + torblatt('JBBWERKT'), 2000, 15, 2000, (52, 46, 32), fest + ' POWERED REPAIR_PAD FS_FACTORY FS_WARFACTORY AUTO_RALLYPOINT',
                    modul('ProductionUpdate', '06', NumDoorAnimations=1, DoorOpeningTime=1500, DoorWaitOpenTime=3000, DoorCloseTime=1500, ConstructionCompleteDuration=1500) + raus('21', *WERKWEG)
                    + modul('RepairDockUpdate', '22', TimeForFullHeal=5000, NumberApproachPositions=5), strom=-1, voraus=G.braucht(['Nachschub']), winkel=-135, breite=30)
    z += verteidigung()
    bahn = re.findall(r'^\s*ExtraPublicBone\s*=\s*(\S+)', original(ini, 'Object', 'ChinaAirfield'), re.M)
    halle = hangartore([(i, f'1{i}', f'JBBFLUGT{i}', f'JBBFLUGT{i}_AUF') for i in range(1, 5)])
    z += G.gebaeude('Flugplatz', hausbild('JBBFLUG', laeuft, rauch=3, knochen=bahn) + halle, 1000, 30, 1500, (83, 76, 25), fest + ' POWERED FS_AIRFIELD FS_TECHNOLOGY',
                    modul('ParkingPlaceBehavior', '20', HealAmountPerSecond=10, NumRows=2, NumCols=2, HasRunways='Yes', ApproachHeight=50, ParkInHangars='Yes')
                    + modul('ProductionUpdate', '06', NumDoorAnimations=4, DoorOpeningTime=1500, DoorWaitOpenTime=3000, DoorCloseTime=1500, ConstructionCompleteDuration=1000), strom=-1, voraus=G.braucht(['Nachschub']))
    return z + G.gebaeude('Kaserne', hausbild('JBBKAS', laeuft, rauch=3), 500, 10, 1100, (36, 32, 22), fest + ' HEAL_PAD FS_FACTORY FS_BARRACKS AUTO_RALLYPOINT',
                          modul('HealContain', '20', ContainMax=10, TimeForFullHeal=2000, AllowInsideKindOf='INFANTRY', AllowAlliesInside='Yes', AllowNeutralInside='No', AllowEnemiesInside='No')
                          + modul('ProductionUpdate', '06') + raus('21', 0, 50), tod='Small', winkel=-135, breite=20)


def mine(ini):
    """Wie die Streumine Chinas, aber kleiner, und nach zwei Minuten wieder weg: kostenlos nachlegen darf keine Karte zudecken"""
    s = ersetze(original(ini, 'Object', 'ChinaClusterMine'), r'^Object[ \t]+\S+', f'Object {N}Mine')
    for f, w in (('DisplayName', f'OBJECT:{N}Mine'), ('NumVirtualMines', 5)):
        s = setze(s, f, w)
    return dran(s, modul('LifetimeUpdate', '20', MinLifetime=120000, MaxLifetime=120000)) + '\n\n'


# ---------------------------------------------------------------- Waffen, Fahrwerke, Listen
def waffen():
    knall = dict(FireFX='WeaponFX_GenericMachineGunFire', VeterancyFireFX='HEROIC WeaponFX_GenericMachineGunFireWithRedTracers')
    aus = waffe(N + 'Gewehr', 6, 105, 'SMALL_ARMS', takt=140, magazin=3, laden=1000, PreAttackDelay=250, PreAttackType='PER_ATTACK', FireSound='RangerWeapon', **knall)
    aus += waffe(N + 'Kurzgewehr', 5, 90, 'SMALL_ARMS', takt=120, magazin=2, laden=930, PreAttackDelay=500, PreAttackType='PER_ATTACK', FireSound='RebelWeapon', **knall)
    granate = dict(WeaponSpeed=400, ProjectileObject='GenericTankShell', FireFX='WeaponFX_GenericTankGunNoTracer', VeterancyFireFX='HEROIC WeaponFX_HeroicGenericTankGunNoTracer', ProjectileDetonationFX='WeaponFX_GenericTankShellDetonation',
                   RadiusDamageAffects='ALLIES ENEMIES NEUTRALS', ScatterRadiusVsInfantry='10.0', WeaponRecoil=5, ProjectileCollidesWith='STRUCTURES WALLS')
    aus += waffe(N + 'Panzerkanone', 60, 150, 'ARMOR_PIERCING', radius=5.0, takt=2000, FireSound='CrusaderTankWeapon', **granate)
    aus += waffe(N + 'Turmkanone', 55, 225, 'ARMOR_PIERCING', radius=8.0, takt=350, magazin=2, laden=2500, FireSound='CrusaderTankWeapon', **{**granate, 'WeaponRecoil': 0})
    mg = dict(FireFX='WeaponFX_TechnicalGunFire', VeterancyFireFX='HEROIC WeaponFX_GenericMachineGunFireWithRedTracers')
    aus += waffe(N + 'Bordkanone', 9, 150, 'COMANCHE_VULCAN', takt=200, FireSound='HumveeWeapon', **mg) + waffe(N + 'Bordgewehr', 6, 140, 'COMANCHE_VULCAN', takt=220, FireSound='HumveeWeapon', **mg)
    flak = dict(FireFX='WeaponFX_QuadCannonGunFire', VeterancyFireFX='HEROIC WeaponFX_HeroicQuadCannonGunFire', FireSound='QuadCannonWeapon')
    aus += waffe(N + 'FlakBoden', 7, 150, 'SMALL_ARMS', takt=130, **flak) + waffe(N + 'FlakLuft', 6, 325, 'SMALL_ARMS', takt=130, AntiAirborneVehicle='Yes', AntiAirborneInfantry='Yes', AntiGround='No', **flak)
    for name, weite in (('Luftrakete', 275), ('LuftraketeRadar', 350)):
        aus += waffe(N + name, 25, weite, 'EXPLOSION', 'EXPLODED', radius=5.0, takt=250, magazin=6, laden=3000, WeaponSpeed=600, ProjectileObject='PatriotMissile', ProjectileExhaust='MissileExhaust', FireFX='FX_BuggyMissileIgnition',
                     FireSound='PatriotBatteryWeapon', RadiusDamageAffects='ALLIES ENEMIES NEUTRALS', AutoReloadsClip='Yes', AntiAirborneVehicle='Yes', AntiAirborneInfantry='Yes', AntiGround='No', AntiBallisticMissile='Yes',
                     ProjectileDetonationFX='WeaponFX_RocketBuggyMissileDetonation', ProjectileCollidesWith='STRUCTURES')
    aus += waffe(N + 'Jaegerrakete', 75, 300, 'JET_MISSILES', 'EXPLODED', radius=5.0, takt=200, magazin=4, laden=8000, MinimumAttackRange='100.0', AcceptableAimDelta=30, WeaponSpeed=1000, ScatterRadiusVsInfantry='10.0',
                 ProjectileObject='RaptorJetMissile', ProjectileExhaust='MissileExhaust', VeterancyProjectileExhaust='HEROIC HeroicMissileExhaust', FireSound='RaptorJetMissileWeapon', ProjectileDetonationFX='WeaponFX_JetMissileDetonation',
                 RadiusDamageAffects='ALLIES ENEMIES NEUTRALS NOT_SIMILAR', AutoReloadsClip='RETURN_TO_BASE', ProjectileCollidesWith='STRUCTURES', AntiAirborneVehicle='Yes', AntiAirborneInfantry='No', ShowsAmmoPips='Yes')
    return aus + waffe(N + 'Startrohr', 66, 175, 'INFANTRY_MISSILE', radius=5.0, takt=2000, WeaponSpeed=500, RadiusDamageAffects='ALLIES ENEMIES NEUTRALS', ScatterRadiusVsInfantry='10.0', ProjectileObject='MissileDefenderMissile',
                       ProjectileExhaust='MissileDefenderMissileExhaust', VeterancyProjectileExhaust='HEROIC HeroicMissileDefenderMissileExhaust', ProjectileDetonationFX='WeaponFX_RocketBuggyMissileDetonation',
                       FireFX='FX_BuggyMissileIgnition', FireSound='MissileDefenderWeapon', AntiAirborneVehicle='Yes', AntiAirborneInfantry='Yes', ProjectileCollidesWith='STRUCTURES')


def heilung():
    """Grüne Funken an jedem, den der Sanitäter gerade heilt"""
    return teilchen(N + 'Heilung', 'EXSpark02.tga', 'ADDITIVE', (24, 32), (3.6, 5.4), (-.04, 0), [((90, 255, 120), 0), ((60, 190, 80), 16), (S0, 30)], (5, 7), ('RING', 6, 6), ('ORTHO', -.05, .05, -.05, .05, .3, .6), dauer=1)


def listen(ini):
    pad = original(ini, 'ObjectCreationList', 'OCL_TnkGen_ReinforcementPadCHIVehicle')
    s = ersetze(pad, r'^ObjectCreationList[ \t]+\S+', f'ObjectCreationList OCL_{N}Verstaerkung')
    aus = ersetze(s, r'^(\s*Payload\s*=\s*)[^\n]*', rf'\g<1>{N}Laster 1') + '\n\n'
    return aus + f'ObjectCreationList OCL_{N}Minenfeld\n  CreateObject\n    ObjectNames = {N}Mine\n    Count = 1\n    Disposition = ON_GROUND_ALIGNED\n  End\nEnd\n\n'


# ---------------------------------------------------------------- Knöpfe
KAMPF = {11: 'Command_AttackMove', 13: 'Command_Guard', 14: 'Command_Stop'}
SAMMEL, WEG = 'Command_SetRallyPoint', 'Command_Sell'


def knoepfe():
    return G.bauknoepfe([*SOLDATEN, *FAHRZEUGE, *FLIEGER], GEBAEUDE) + G.knopf('Radar', 'OBJECT_UPGRADE', 'Radar', 'UPGRADE', Upgrade=RADAR, Options='OK_FOR_MULTI_SELECT') + G.kraftknopf('Minenfeld', N + 'Minenfeld', 'Minenfeld', optionen='OK_FOR_MULTI_SELECT')


def leisten():
    aus = G.leiste('Pionierpanzer', {**{i: '@' + g for i, g in enumerate(GEBAEUDE, 1)}, 13: 'Command_DisarmMinesAtPosition', 14: 'Command_Stop'}) + G.leiste('Laster', {14: 'Command_Stop'})
    aus += G.leiste('Schuetze', KAMPF) + G.leiste('Panzerjaeger', KAMPF) + G.leiste('Sanitaeter', {13: 'Command_Guard', 14: 'Command_Stop'})
    aus += G.leiste('Pionier', {1: EROBERKNOPF, 2: '@Minenfeld', 3: 'Command_DisarmMinesAtPosition', **KAMPF})
    aus += G.leiste('Zentrale', {1: '@Pionierpanzer', 3: 'Command_UpgradeChinaRadar', 13: SAMMEL, 14: WEG}) + G.leiste('Nachschub', {1: '@Laster', 13: SAMMEL, 14: WEG}) + G.leiste('Kraftwerk', {14: WEG})
    aus += G.leiste('Panzerwerk', {**{i: '@' + n for i, n in enumerate(KAMPFWAGEN, 1)}, 13: SAMMEL, 14: WEG}) + G.leiste('Geschuetzturm', {13: 'Command_Stop', 14: WEG}) + G.leiste('Flugabwehr', {1: '@Radar', 13: 'Command_Stop', 14: WEG})
    aus += G.leiste('Flugplatz', {**{i: '@' + n for i, n in enumerate(FLIEGER, 1)}, 13: SAMMEL, 14: WEG}) + G.leiste('Jaeger', {11: 'Command_AttackMove', 12: 'Command_GuardFlyingUnitsOnly', 13: 'Command_Guard', 14: 'Command_Stop'})
    aus += G.leiste('Hubschrauber', {**{i: 'Command_TransportExit' for i in range(1, 9)}, 9: 'Command_ChinookUnload', 10: 'Command_CombatDrop', 14: 'Command_Stop'})
    aus += G.leiste('Schuetzenpanzer', {**{i: 'Command_TransportExit' for i in range(1, 7)}, 10: 'Command_Evacuate', **KAMPF}) + ''.join(G.leiste(n, KAMPF) for n in ('Kampfpanzer', 'Flakpanzer', 'Spaehwagen'))
    return aus + G.leiste('Kaserne', {**{i: '@' + n for i, n in enumerate(SOLDATEN, 1)}, 11: EROBERFORSCHUNG, 13: SAMMEL, 14: WEG}) + ''.join(G.leiste(n, {}) for n in ('Rank1', 'Rank3', 'Rank8', 'Kurzwahl'))


EROBERKNOPF, EROBERFORSCHUNG = 'Command_ChinaInfantryRedGuardCaptureBuilding', 'Command_UpgradeAmericaRangerCaptureBuilding'


def spieler(ini):
    s = G.spieler(ini, 'R:206 G:158 B:72', 'Zentrale', 'Pionierpanzer', 0)
    for f, w in (('BaseSide', 'Brics'), ('IntrinsicSciences', 'SCIENCE_BRICS'), ('LoadScreenImage', LADEBILD), ('FlagWaterMark', G.wappen)):
        s = setze(s, f, w)
    return s


def build_files(ini, dateien):
    wrackteile, wracklisten = G.wracks({**FAHRZEUGE, 'Jaeger': FLIEGER['Jaeger']})
    neu = {
        'ParticleSystem': heilung(),
        'Object': gebaeude(ini) + soldaten(ini) + fahrzeuge(ini) + luftwaffe(ini) + mine(ini) + wrackteile, 'Weapon': waffen(), 'Locomotor': fahrwerk(ini, 'BattleMasterLocomotor', N + 'BauLoco', 30, 120) + fahrwerk(ini, 'GattlingTankLocomotor', N + 'KettenLoco', 38, 150) + fahrwerk(ini, 'MIGLocomotor', N + 'JaegerLoco', 160, 120) + fahrwerk(ini, 'ChinookLocomotor', N + 'HeliLoco', 130, 160), 'ObjectCreationList': listen(ini) + wracklisten,
        'Upgrade': felder('Upgrade', RADAR, DisplayName=f'UPGRADE:{N}Radar', Type='OBJECT', BuildTime='15.0', BuildCost=500, ButtonImage=G.symbol('Radar')),
        'Science': felder('Science', 'SCIENCE_BRICS', PrerequisiteSciences='None', SciencePurchasePointCost=0, IsGrantable='No'),
        'SpecialPower': G.kraft('Minenfeld', 'SPECIAL_SCRAP_LEVEL', 60000), 'CommandButton': knoepfe(), 'CommandSet': leisten(), 'PlayerTemplate': spieler(ini),
    }
    aus = G.abgeben(neu, dateien, ini, 'Brics')
    import pngtga
    with open(os.path.join(HIER, 'Wappen', LADEBILD + '.png'), 'rb') as f:
        b, h, zeilen = pngtga.read_png(f.read())
    schwarz = [(0, 0, 0, 255)] * (1024 - b)
    aus[f'Art\\Textures\\{LADEBILD}.tga'] = pngtga.tga(1024, 1024, [list(z) + schwarz for z in zeilen] + [[(0, 0, 0, 255)] * 1024] * (1024 - h))
    aus['Data\\INI\\MappedImages\\HandCreated\\JudgementBrics.ini'] += felder('MappedImage', LADEBILD, Texture=LADEBILD + '.tga', TextureWidth=1024, TextureHeight=1024, Coords='Left:0 Top:0 Right:800 Bottom:600', Status='NONE')
    return aus
