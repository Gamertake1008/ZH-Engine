"""Chinas Stahlwerke (je General ein eigenes Bauwerk) und darin je General vier Fahrzeuge und ein Superpanzer,
von dem jeder Spieler nur einen zugleich haben kann (MaxSimultaneousOfType).

Vorbilder sind Fahrzeuge der Volksbefreiungsarmee; jedes hat ein eigenes Fahrwerk und eine eigene Rolle. Die Körper kommen aus
dem Battlemaster, Transport und Aufspüren aus Truppentransporter und Horchposten Chinas, das Werk aus Chinas Waffenfabrik.
Modelle, Texturen und Symbole (JCP...) liegen in ChinaPanzerZH.big, gebaut von scripts/models/china/panzer_aus.py.
Texte: Texte/ChinaPanzer.txt, Bauknopf beim Bulldozer: Ableitungen/ChinaPanzer.txt.
"""
import re
from china import GENERAELE, P, ALLE, original, feld, ersetze, modul, ohne_modul, waffe, block, bild, fehler

#  leicht, Kampfpanzer, Artillerie, Radar/Unterstützung, Superpanzer
PANZER = {'': ('Luchs', 'Mammut', 'Himmelsgewitter', 'Lauscher', 'Kaiser'), 'Tank_': ('Dachs', 'Nashorn', 'Belagerer', 'Adlerauge', 'Titan'),
          'Infa_': ('Stier', 'Salamander', 'Hagel', 'Trommler', 'Marsch'), 'Nuke_': ('Funke', 'Isotop', 'Halbwert', 'Geiger', 'Supernova')}
F = {v: g[1] for v, g in GENERAELE.items()}
SYMBOLE = [e for v in PANZER for e in PANZER[v]] + [f'Stahlwerk{f}' for f in 'CPIN'] + ['Abtasten']      # wie SYMBOLE in panzer_aus.py
N, W = 'JudgementChinaPz', 'JudgementChinaStahlwerk'
RAD, KETTE, HALB, LUFT = 'W3DTruckDraw', 'W3DTankDraw', 'W3DTankTruckDraw', 'W3DModelDraw'

#  Modell, Zeichnung, Preis, Bauzeit, Leben, Sicht, (Tempo, Drehung), Panzerung, Überrollen, (halbe Länge, halbe Breite, Höhe), Stimme, Fahrgeräusch, Aufrüstungen
#  U Uran-Granaten, K Kettengeschütze, B Schwarzes Napalm, A Atompanzer (Tempo), H Horde/Nationalismus
WERTE = {
    'Luchs': ('JCPLUCHS', RAD, 650, 8, 240, 225, (75, 150), 'TruckArmor', 1, (11.5, 5.5, 11), 'GattlingTank', 'TroopCrawler', 'K'),
    'Mammut': ('JCPMAMM', KETTE, 1200, 13, 620, 175, (32, 130), 'TankArmor', 2, (16.5, 9, 12), 'BattleMasterTank', 'BattleMasterTank', 'UAH'),
    'Himmelsgewitter': ('JCPGEWIT', RAD, 1500, 18, 260, 200, (32, 80), 'TruckArmor', 2, (18.5, 6.5, 16), 'InfernoCannon', 'InfernoCannon', ''),
    'Lauscher': ('JCPLAUSC', KETTE, 1000, 12, 300, 275, (38, 120), 'TruckArmor', 1, (15.5, 5.5, 20), 'ListeningOutpost', 'TroopCrawler', ''),
    'Kaiser': ('JCPKAIS', KETTE, 5000, 60, 2900, 225, (19, 45), 'TankArmor', 3, (29, 16, 32), 'OverlordTank', 'OverlordTank', 'UA'),
    'Dachs': ('JCPDACHS', KETTE, 500, 7, 210, 175, (58, 200), 'TankArmor', 1, (10.5, 6, 9), 'BattleMasterTank', 'BattleMasterTank', 'UAH'),
    'Nashorn': ('JCPNASH', KETTE, 1500, 16, 980, 175, (25, 90), 'TankArmor', 3, (18.5, 10.5, 14), 'OverlordTank', 'OverlordTank', 'UAH'),
    'Belagerer': ('JCPBELAG', KETTE, 1300, 16, 420, 200, (28, 90), 'TankArmor', 2, (17, 8.5, 14), 'InfernoCannon', 'InfernoCannon', 'UA'),
    'Adlerauge': ('JCPADLER', KETTE, 1100, 13, 440, 275, (36, 140), 'TankArmor', 2, (15, 8, 18), 'GattlingTank', 'GattlingTank', 'K'),
    'Titan': ('JCPTITAN', KETTE, 6000, 70, 3600, 250, (16, 35), 'TankArmor', 3, (30, 16.5, 30), 'OverlordTank', 'OverlordTank', 'UA'),
    'Stier': ('JCPSTIER', RAD, 600, 8, 340, 200, (52, 120), 'TruckArmor', 2, (16, 6, 12), 'TroopCrawler', 'TroopCrawler', 'K'),
    'Salamander': ('JCPSALAM', KETTE, 800, 10, 460, 150, (34, 140), 'DragonTankArmor', 2, (14, 7.5, 11), 'DragonTank', 'DragonTank', 'B'),
    'Hagel': ('JCPHAGEL', HALB, 900, 12, 230, 200, (36, 100), 'TruckArmor', 1, (15.5, 6, 15), 'InfernoCannon', 'InfernoCannon', 'B'),
    'Trommler': ('JCPTROMM', KETTE, 900, 12, 380, 250, (34, 130), 'TankArmor', 2, (13, 6.5, 22), 'ListeningOutpost', 'TroopCrawler', ''),
    'Marsch': ('JCPMARSC', KETTE, 4500, 55, 3200, 225, (18, 40), 'TankArmor', 3, (27, 15, 32), 'TroopCrawler', 'OverlordTank', 'U'),
    'Funke': ('JCPFUNKE', LUFT, 800, 9, 220, 200, (72, 170), 'TruckArmor', 1, (12, 7, 11), 'NukeCannon', 'TroopCrawler', 'U'),
    'Isotop': ('JCPISOT', KETTE, 1400, 14, 600, 175, (34, 130), 'TankArmor', 2, (16.5, 9.5, 13), 'BattleMasterTank', 'BattleMasterTank', 'UAH'),
    'Halbwert': ('JCPHALBW', RAD, 1500, 18, 280, 200, (32, 90), 'TruckArmor', 2, (17.5, 6, 17), 'NukeCannon', 'NukeCannon', ''),
    'Geiger': ('JCPGEIG', RAD, 1100, 13, 320, 275, (34, 80), 'TruckArmor', 1, (21, 5.5, 22), 'ListeningOutpost', 'TroopCrawler', ''),
    'Supernova': ('JCPSUPER', RAD, 6000, 70, 2600, 225, (18, 40), 'TankArmor', 3, (32, 10.5, 27), 'NukeCannon', 'NukeCannon', 'U'),
}
RADAR = {v: p[3] for v, p in PANZER.items()}
SUPER = {v: p[4] for v, p in PANZER.items()}
RADARWAGEN, SUPERPANZER = tuple(RADAR.values()), tuple(SUPER.values())
ARTILLERIE = ('Himmelsgewitter', 'Belagerer', 'Hagel', 'Halbwert', 'Supernova')            # schießen im Bogen und bleiben in der Gruppe hinten
#  Waffe 1 und 2: (Knochen der Mündung, Rohr mit Rückstoß oder None); Turm fehlt bei Marsch und Trommler
ROHR = {'Luchs': (('Muzzle', None), ('Muzzle', None)), 'Himmelsgewitter': (('WeaponA', None),), 'Hagel': (('WeaponA', None),), 'Funke': (('WeaponA', None),), 'Geiger': (('WeaponA', None),),
        'Lauscher': (('Muzzle', None),), 'Dachs': (('Muzzle', None),), 'Salamander': (('Muzzle', None),), 'Kaiser': (('Muzzle', 'Barrel'), ('WeaponB', None)),
        'Adlerauge': (('Muzzle', 'Barrel'), ('Muzzle', 'Barrel')), 'Trommler': ()}
TURMLOS = ('Marsch', 'Trommler')
#  Reifen je Achse: Feldnamen von vorn nach hinten
ACHSEN = {1: ('Front',), 2: ('Front', 'Rear'), 3: ('Front', 'MidRear', 'Rear'), 4: ('Front', 'MidFront', 'MidRear', 'Rear'), 5: ('Front', 'MidFront', 'MidMid', 'MidRear', 'Rear')}
RAEDER = {'Luchs': 2, 'Himmelsgewitter': 4, 'Stier': 4, 'Hagel': 1, 'Halbwert': 3, 'Geiger': 5, 'Supernova': 5}
DAMPF = {'Titan': ('ChimneySmokeSmall', 2), 'Supernova': ('CoolingTowerSteam', 2)}


def reifen(e):
    s = ''
    for i, a in enumerate(ACHSEN[RAEDER[e]]):
        for j, seite in enumerate(('Left', 'Right')):
            s += f'    {a[:3] + seite + a[3:] if a.startswith("Mid") else seite + a}TireBone = Tire{2 * i + j + 1:02}\n'
    return s + '    TireRotationMultiplier = 0.2\n    PowerslideRotationAddition = 0\n'


def draw(e):
    m, art = WERTE[e][:2]
    z = '' if e in TURMLOS else '      Turret = Turret\n'
    for platz, (schuss, rohr) in zip(('PRIMARY', 'SECONDARY'), ROHR.get(e, (('Muzzle', 'Barrel'),))):
        z += f'      WeaponFireFXBone = {platz} {schuss}\n      WeaponLaunchBone = {platz} {schuss}\n' + (f'      WeaponRecoilBone = {platz} {rohr}\n' if rohr else '')
    if e in DAMPF:
        z += ''.join(f'      ParticleSysBone = Steam{i + 1:02} {DAMPF[e][0]}\n' for i in range(DAMPF[e][1]))

    def zustand(kopf, name, tempo=None):
        lauf = ''
        if e in RADARWAGEN:
            lauf = f'      Animation = {name}.{name}\n      AnimationMode = LOOP\n'
        elif e in ('Luchs', 'Kaiser'):             # Rohrbündel: stehen still und laufen beim Schießen immer schneller
            lauf = f'      Animation = {name}.{name}\n' + (f'      AnimationMode = LOOP\n      AnimationSpeedFactorRange = {tempo} {tempo}\n' if tempo else '      AnimationMode = MANUAL\n')
        return f'    {kopf}\n      Model = {name}\n{lauf}{z}    End\n'
    s = f'  Draw = {art} ModuleTag_01\n    OkToChangeModelColor = Yes\n' + zustand('DefaultConditionState', m)
    for schaden, name in (('REALLYDAMAGED', m + '_D'), ('RUBBLE', m + '_D')):
        s += zustand(f'ConditionState = {schaden}', name)
    if e in ('Luchs', 'Kaiser'):
        for schaden, name in (('', m), ('REALLYDAMAGED ', m + '_D')):
            for lage, tempo in (('', 0.5), ('CONTINUOUS_FIRE_SLOW ', 0.8), ('CONTINUOUS_FIRE_MEAN ', 1.5), ('CONTINUOUS_FIRE_FAST ', 3.0)):
                s += zustand(f'ConditionState = {lage}{schaden}ATTACKING', name, tempo)
    if art in (RAD, HALB):
        s += '    TrackMarks = EXTireTrack.tga\n    Dust = RocketBuggyDust\n    DirtSpray = RocketBuggyDirtSpray\n' + reifen(e)
    if art in (KETTE, HALB):
        s += ('    TrackMarks = EXTnkTrack.tga\n' if art == KETTE else '') + '    TreadAnimationRate = 2.0\n    TreadDriveSpeedFraction = 0.3\n    TreadPivotSpeedFraction = 0.6\n'
    return s + '  End\n'


def waffensatz(e):
    if e == 'Trommler':
        return ''
    s = f'  WeaponSet\n    Conditions = None\n    Weapon = PRIMARY {N}{e}\n'
    if e in ('Luchs', 'Adlerauge'):
        s += f'    PreferredAgainst = PRIMARY INFANTRY VEHICLE STRUCTURE\n    Weapon = SECONDARY {N}{e}Zwei\n    PreferredAgainst = SECONDARY AIRCRAFT\n'
    if e == 'Kaiser':
        s += f'    PreferredAgainst = PRIMARY VEHICLE STRUCTURE\n    Weapon = SECONDARY {N}KaiserZwei\n    PreferredAgainst = SECONDARY INFANTRY AIRCRAFT\n'
    return s + '  End\n'


def ki(e):
    s = f'  Behavior = {"TransportAIUpdate" if e in ("Stier", "Marsch") else "AIUpdateInterface"} ModuleTag_03\n'
    if e not in TURMLOS:
        drehung = 40 if e in SUPERPANZER else 60 if e in ARTILLERIE else 180 if e in ('Luchs', 'Adlerauge', 'Funke', 'Stier') else 120
        plaetze = 'PRIMARY SECONDARY' if e in ('Luchs', 'Adlerauge') else 'PRIMARY'
        s += f'    Turret\n      TurretTurnRate = {drehung}\n      RecenterTime = 5000\n      ControlledWeaponSlots = {plaetze}\n    End\n'
    return s + f'    AutoAcquireEnemiesWhenIdle = {"No" if e in ("Trommler", "Geiger") else "Yes"}\n  End\n'


def aura(radius, heilen, besser, nr):
    return f'''  Behavior = PropagandaTowerBehavior ModuleTag_{nr}
    Radius = {radius}
    DelayBetweenUpdates = 2000
    HealPercentEachSecond = {heilen}%
    PulseFX = FX_PropagandaTowerPropagandaPulse
    UpgradeRequired = Upgrade_ChinaSubliminalMessaging
    UpgradedHealPercentEachSecond = {besser}%
    UpgradedPulseFX = FX_PropagandaTowerSubliminalPulse
  End
'''


def radar(ini):
    """Aufspüren wie der Horchposten, dazu Radar für den Spieler und die Radarabtastung ohne Aufrüstung."""
    spuer = modul(original(ini, 'Object', 'ChinaVehicleListeningOutpost'), r'StealthDetectorUpdate')
    if len(spuer) != 1:
        fehler('Horchposten: StealthDetectorUpdate')
    return (re.sub(r'ModuleTag_\w+', 'ModuleTag_Spueren', spuer[0], count=1)
            + '''  Behavior = GrantUpgradeCreate ModuleTag_RadarHat
    UpgradeToGrant = Upgrade_ChinaRadar
  End
  Behavior = RadarUpgrade ModuleTag_Radar
    TriggeredBy = Upgrade_ChinaRadar
    DisableProof = Yes
  End
  Behavior = OCLSpecialPower ModuleTag_Abtasten
    SpecialPowerTemplate = SpecialPowerJudgementChinaAbtasten
    OCL = OCL_JudgementChinaAbtasten
    CreateLocation = CREATE_AT_LOCATION
  End
''')


def traeger(slots):
    return f'''  Behavior = TransportContain ModuleTag_Mannschaft
    PassengersAllowedToFire = Yes
    Slots = {slots}
    ScatterNearbyOnExit = Yes
    HealthRegen%PerSec = 10
    DamagePercentToUnits = 50%
    AllowInsideKindOf = INFANTRY
    ExitDelay = 250
    NumberOfExitPaths = 1
    GoAggressiveOnExit = Yes
  End
'''


def tod(e):
    if e in SUPERPANZER:
        return '''  Behavior = SlowDeathBehavior ModuleTag_12
    DeathTypes = ALL
    ProbabilityModifier = 50
    DestructionDelay = 2500
    DestructionDelayVariance = 0
    FX = INITIAL FX_OverlordExplosionOneInitial
    OCL = FINAL OCL_GenericTankDeathEffect
    FX = FINAL FX_OverlordExplosionOneFinal
  End
'''
    fx = 'FX_SupplyTruckExplosionOneFinal' if WERTE[e][1] in (RAD, LUFT) else 'FX_BattleMasterExplosionOneFinal'
    return f'''  Behavior = SlowDeathBehavior ModuleTag_12
    DeathTypes = ALL -CRUSHED -SPLATTED
    ProbabilityModifier = 25
    DestructionDelay = 300
    DestructionDelayVariance = 100
    OCL = FINAL OCL_GenericTankDeathEffect
    FX = FINAL {fx}
  End
'''


def einheit(ini, v, e):
    m, art, preis, zeit, leben, sicht, _, panzer, walze, masse, stimme, motor, auf = WERTE[e]
    ueber = e in SUPERPANZER
    t = original(ini, 'Object', 'ChinaTankBattleMaster')
    t = re.sub(r'^  Draw\b.*?^  End[ \t]*\n', '', t, flags=re.S | re.M)
    t = re.sub(r'^  WeaponSet\b.*?^  End[ \t]*\n', '', t, flags=re.S | re.M)
    t = re.sub(r'^  UpgradeCameo\d[^\n]*\n', '', t, flags=re.M)
    t = ersetze(t, r'^Object[ \t]+\S+', f'Object {v}{N}{e}')
    for f, w in (('SelectPortrait', f'JCPSymbol{e}'), ('ButtonImage', f'JCPSymbol{e}'), ('DisplayName', f'OBJECT:{N}{e}'), ('Side', GENERAELE[v][0]), ('BuildCost', preis), ('BuildTime', f'{zeit}.0'),
                 ('VisionRange', sicht), ('ShroudClearingRange', max(300, sicht)), ('CrusherLevel', walze), ('CrushableLevel', walze), ('CommandSet', f'{N}{e}CommandSet'),
                 ('MaxHealth', f'{leben}.0'), ('InitialHealth', f'{leben}.0'), ('SubdualDamageCap', leben * 2), ('Armor', panzer), ('Mass', '150.0' if ueber else '50.0'),
                 ('GeometryMajorRadius', f'{masse[0]:.1f}'), ('GeometryMinorRadius', f'{masse[1]:.1f}'), ('GeometryHeight', f'{masse[2]:.1f}'), ('ShadowSizeX', 89 if ueber else 45)):
        t = feld(t, f, w)
    t = ersetze(t, r'^  Prerequisites\b.*?\n(?:.*\n)*?  End[ \t]*\n', f'  Prerequisites\n    Object = {v}{W}\n' + (f'    Object = {v}ChinaPropagandaCenter\n' if ueber else '') + '  End\n')
    # ---- Stimmen
    t = t.replace('BattleMasterTankMoveStart', motor + 'MoveStart')
    t = re.sub(r'\bBattleMasterTank(Voice\w+)', rf'{stimme}\1', t)
    if stimme == 'ListeningOutpost':
        t = ersetze(t, r'^    VoiceCrush\b[^\n]*\n', '')
    if stimme == 'TroopCrawler':
        t = ersetze(t, r'^(    VoiceEnter\b[^\n]*\n)', r'\1    VoiceUnload = TroopCrawlerVoiceUnload' + '\n')
    t = t.replace('ListeningOutpostMoveStart', 'TroopCrawlerMoveStart')
    # ---- Module
    if 'H' not in auf:
        t = ohne_modul(t, r'HordeUpdate|VeterancyGainCreate')
    if 'A' not in auf:
        t = ohne_modul(t, r'Upgrade_ChinaNuclearTanks')
        t = ersetze(t, r'^  Locomotor\s*=\s*SET_NORMAL_UPGRADED[^\n]*\n', '')
    else:
        t = ersetze(t, r'^(  Locomotor\s*=\s*SET_NORMAL_UPGRADED\s+)\S+', rf'\g<1>{N}{e}AtomLocomotor')
    t = ersetze(t, r'^(  Locomotor\s*=\s*SET_NORMAL\s+)\S+', rf'\g<1>{N}{e}Locomotor')
    t = ohne_modul(t, r'CrusaderTank_CrushEffect' + (r'|\+CRUSHED' if ueber else ''))
    t = ersetze(t, r'^  Behavior\s*=\s*AIUpdateInterface\b(?:.|\n)*?^  End[ \t]*\n', ki(e))
    t = ersetze(t, r'^  Behavior\s*=\s*SlowDeathBehavior\b(?:.|\n)*?^  End[ \t]*\n', tod(e))
    dazu = ''
    cameo = {'H': 'Upgrade_Nationalism', 'U': 'Upgrade_ChinaUraniumShells', 'K': 'Upgrade_ChinaChainGuns', 'B': 'Upgrade_ChinaBlackNapalm', 'A': 'Upgrade_ChinaNuclearTanks'}
    zeichen = [cameo[a] for a in 'HUKBA' if a in auf]
    for a in 'UKB':
        if a in auf:
            dazu += f'  Behavior = WeaponBonusUpgrade ModuleTag_Bonus{a}\n    TriggeredBy = {cameo[a]}\n  End\n'
    if e in RADARWAGEN:
        dazu += radar(ini)
    if e == 'Trommler':
        dazu += aura(170, 2, 4, 'Trommel')
    if e == 'Kaiser':
        dazu += aura(200, 2, 4, 'Halle')
    if e in ('Trommler', 'Kaiser'):
        zeichen.append('Upgrade_ChinaSubliminalMessaging')
    if e in ('Stier', 'Marsch'):
        dazu += traeger({'Stier': 5, 'Marsch': 10}[e])
    if e == 'Mammut':                                     # Laserstörer des Type 99: lenkt Raketen in der Nähe ab
        dazu += f'  Behavior = FireWeaponUpdate ModuleTag_Laser\n    Weapon = {N}MammutLaser\n  End\n'
    if e == 'Supernova':
        dazu += (f'  Behavior = FireWeaponUpdate ModuleTag_Strahlung\n    Weapon = {N}SupernovaStrahlung\n  End\n'
                 f'  Behavior = FireWeaponWhenDeadBehavior ModuleTag_Schmelze\n    DeathWeapon = {N}SupernovaTod\n    StartsActive = Yes\n  End\n')
    kopf = draw(e) + ('  MaxSimultaneousOfType = 1\n' if ueber else '') + ''.join(f'  UpgradeCameo{i} = {u}\n' for i, u in enumerate(zeichen, 1))
    t = ersetze(t, r'^(  DisplayName[^\n]*\n)', lambda q: kopf + q[1])
    t = ersetze(t, r'^(  Side\b[^\n]*\n)', lambda q: q[1] + waffensatz(e))
    t = ersetze(t, r'^(  Geometry\s*=)', lambda q: dazu + q[1])
    # ---- Arten
    if e in ('Stier', 'Marsch'):
        t = ersetze(t, r'^(  KindOf\b[^\n]*?) VEHICLE\b', r'\1 TRANSPORT VEHICLE')
    if e in ARTILLERIE:
        t = t.replace(' ATTACK_NEEDS_LINE_OF_SIGHT', '')
    if e == 'Trommler':
        t = t.replace(' CAN_ATTACK ATTACK_NEEDS_LINE_OF_SIGHT', '')
    if e in RADARWAGEN:
        t = ersetze(t, r'^(  KindOf\b[^\n]*)', r'\1 REVEALS_ENEMY_PATHS')
    if ueber:
        t = feld(feld(t, 'ExperienceValue', '400 400 600 800'), 'ExperienceRequired', '0 600 1200 2400')
        t = feld(feld(t, 'TransportSlotCount', 0), 'GeometryIsSmall', 'No')
    return t + '\n'


def fahrwerke(ini):
    aus = ''
    for e, w in WERTE.items():
        art, (tempo, dreh) = w[1], w[6]
        vorbild = 'BasicAmphibiousLocomotor' if art == LUFT else 'TroopCrawlerLocomotor' if art == RAD else 'OverlordLocomotor' if e in SUPERPANZER else 'BattleMasterLocomotor'
        for name, mal in (('', 1.0),) + ((('Atom', 1.25),) if 'A' in w[12] else ()):
            t = ersetze(original(ini, 'Locomotor', vorbild), r'^Locomotor\s+\S+', f'Locomotor {N}{e}{name}Locomotor')
            for f, wert in (('Speed', round(tempo * mal)), ('SpeedDamaged', round(tempo * mal * .8)), ('TurnRate', dreh), ('TurnRateDamaged', dreh)):
                t = feld(t, f, wert)
            if art == LUFT:
                t = feld(feld(feld(t, 'Acceleration', 60), 'AccelerationDamaged', 45), 'Braking', 60)
            if art == RAD:
                t = feld(t, 'MinTurnSpeed', min(25, tempo // 2))
            if e in SUPERPANZER and art == RAD:
                t = feld(feld(feld(t, 'Acceleration', 20), 'AccelerationDamaged', 20), 'Braking', 50)
            if e in ARTILLERIE:
                t = ersetze(t, r'^End\b', '  GroupMovementPriority = MOVES_BACK\nEnd')
            aus += t + '\n'
    return aus


#  Geschoss: Modell, Größe, Bogenhöhe, Rauchspur kommt aus der Waffe
GESCHOSSE = (('Haubitze', 'JCPGRAN', 1.1, 110), ('Gewitter', 'JCPRAKET', 1.0, 120), ('Hagelkorn', 'JCPHRAK', 1.2, 100), ('Atomgranate', 'JCPATOM', 1.3, 110), ('Atomfunke', 'JCPATOM', 0.55, 14), ('Sonne', 'JCPATOM', 2.2, 80))


def geschosse():
    return ''.join(f'''Object {N}{n}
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
    DetonateCallsKill = No
    FirstHeight = {h}
    SecondHeight = {h}
    FirstPercentIndent = 30%
    SecondPercentIndent = 70%
    FlightPathAdjustDistPerSecond = 0
  End
  Geometry = Sphere
  GeometryIsSmall = Yes
  GeometryMajorRadius = 1.0
End

''' for n, m, gr, h in GESCHOSSE)


def waffen(ini):
    bonus = {'WeaponBonus': 'PLAYER_UPGRADE DAMAGE 125%'}
    einzel = dict(ClipSize='0', ClipReloadTime='0')
    kanone = dict(DamageType='ARMOR_PIERCING', DeathType='NORMAL', WeaponSpeed='400', WeaponRecoil='8', MinTargetPitch='-15', MaxTargetPitch='15', ScatterRadiusVsInfantry='10.0', ProjectileObject='OverlordTankShell',
                  FireFX='WeaponFX_GenericTankGunNoTracer', VeterancyFireFX='HEROIC WeaponFX_HeroicGenericTankGunNoTracer', ProjectileDetonationFX='WeaponFX_GenericTankShellDetonation', RadiusDamageAffects=ALLE,
                  ProjectileCollidesWith='STRUCTURES WALLS', **bonus)
    bogen = dict(DamageType='EXPLOSION', DeathType='EXPLODED', WeaponSpeed='200', MinTargetPitch='-90', MaxTargetPitch='89', RadiusDamageAffects=ALLE + ' NOT_SIMILAR', ProjectileCollidesWith='STRUCTURES', **bonus)
    kugel = dict(PrimaryDamageRadius='0.0', DeathType='NORMAL', WeaponSpeed='999999.0', ProjectileObject='NONE', RadiusDamageAffects=ALLE, FireFX='WeaponFX_GattlingTankMachineGunFire',
                 VeterancyFireFX='HEROIC WeaponFX_GattlingTankMachineGunFireWithRedTracers', FireSound='GattlingTankWeapon', **bonus)
    luft = dict(AntiAirborneVehicle='Yes', AntiAirborneInfantry='Yes')

    def w(e, **k):
        return waffe(N + e, **k)

    def abgeleitet(alt, neu, **felder):
        t = ersetze(original(ini, 'Weapon', alt), r'^Weapon\s+\S+', f'Weapon {N}{neu}')
        for f, wert in felder.items():
            t = feld(t, f, wert)
        return t + '\n'
    # ---- China
    aus = abgeleitet('GattlingTankGun', 'Luchs', PrimaryDamage='10.0', AttackRange='160.0') + abgeleitet('GattlingTankGunAir', 'LuchsZwei', PrimaryDamage='8.0', AttackRange='300.0')
    aus += w('Mammut', **kanone, PrimaryDamage='80.0', PrimaryDamageRadius='5.0', AttackRange='175.0', FireSound='OverlordTankWeapon', DelayBetweenShots='2200', **einzel)
    aus += w('MammutLaser', PrimaryDamage='100.0', PrimaryDamageRadius='60.0', AttackRange='15.0', DamageType='SUBDUAL_MISSILE', DeathType='NORMAL', WeaponSpeed='600', RadiusDamageAffects='ENEMIES NEUTRALS', DelayBetweenShots='2500', **einzel)
    aus += w('Himmelsgewitter', **bogen, PrimaryDamage='75.0', PrimaryDamageRadius='20.0', SecondaryDamage='30.0', SecondaryDamageRadius='40.0', AttackRange='375.0', MinimumAttackRange='130.0', ScatterRadius='26.0',
             ProjectileObject=N + 'Gewitter', ProjectileExhaust='MissileExhaust', FireFX='WeaponFX_GenericTankGunNoTracer', FireSound='InfernoCannonWeapon',
             ProjectileDetonationFX='FX_ArtilleryBarrage', DelayBetweenShots='450', ShotsPerBarrel='1', ClipSize='8', ClipReloadTime='16000', AutoReloadsClip='Yes')
    aus += w('Lauscher', **kugel, PrimaryDamage='7.0', DamageType='SMALL_ARMS', AttackRange='140.0', DelayBetweenShots='200', **einzel)
    aus += w('Kaiser', **{**kanone, 'FireFX': 'WeaponFX_NukeCannonMuzzleFlash', 'WeaponRecoil': '6'}, PrimaryDamage='125.0', PrimaryDamageRadius='10.0', SecondaryDamage='45.0', SecondaryDamageRadius='24.0', AttackRange='215.0',
             FireSound='OverlordTankWeapon', DelayBetweenShots='300', ShotsPerBarrel='1', ClipSize='3', ClipReloadTime='3000')
    aus += w('KaiserZwei', **{**kugel, 'WeaponBonus': 'CONTINUOUS_FIRE_MEAN RATE_OF_FIRE 200%\n  WeaponBonus = CONTINUOUS_FIRE_FAST RATE_OF_FIRE 300%\n  WeaponBonus = PLAYER_UPGRADE DAMAGE 125%'}, **luft, PrimaryDamage='14.0', DamageType='SMALL_ARMS',
             AttackRange='275.0', DelayBetweenShots='300', ContinuousFireOne='2', ContinuousFireTwo='6', ContinuousFireCoast='1500', **einzel)
    # ---- Panzer
    aus += w('Dachs', **{**kanone, 'WeaponRecoil': '3'}, PrimaryDamage='48.0', PrimaryDamageRadius='5.0', AttackRange='165.0', FireSound='OverlordTankWeapon', DelayBetweenShots='350', ShotsPerBarrel='1', ClipSize='2', ClipReloadTime='3400')
    aus += w('Nashorn', **kanone, PrimaryDamage='85.0', PrimaryDamageRadius='6.0', AttackRange='175.0', FireSound='OverlordTankWeapon', DelayBetweenShots='350', ShotsPerBarrel='1', ClipSize='2', ClipReloadTime='2500')
    aus += w('Belagerer', **bogen, PrimaryDamage='150.0', PrimaryDamageRadius='18.0', SecondaryDamage='60.0', SecondaryDamageRadius='40.0', AttackRange='335.0', MinimumAttackRange='90.0', ScatterRadius='10.0', WeaponRecoil='14',
             ProjectileObject=N + 'Haubitze', FireFX='WeaponFX_NukeCannonMuzzleFlash', FireSound='NukeCannonWeapon', ProjectileDetonationFX='FX_ArtilleryBarrage', DelayBetweenShots='5200', **einzel)
    aus += w('Adlerauge', **kugel, PrimaryDamage='13.0', DamageType='SMALL_ARMS', AttackRange='175.0', DelayBetweenShots='160', ShotsPerBarrel='1', **einzel)
    aus += w('AdleraugeZwei', **kugel, AntiGround='No', **luft, PrimaryDamage='17.0', DamageType='SMALL_ARMS', AttackRange='375.0', DelayBetweenShots='130', ShotsPerBarrel='1', **einzel)
    aus += w('Titan', **{**kanone, 'FireFX': 'WeaponFX_NukeCannonMuzzleFlash', 'WeaponSpeed': '500'}, PrimaryDamage='260.0', PrimaryDamageRadius='14.0', SecondaryDamage='90.0', SecondaryDamageRadius='34.0', AttackRange='245.0',
             FireSound='NukeCannonWeapon', DelayBetweenShots='600', ShotsPerBarrel='1', ClipSize='2', ClipReloadTime='4000')
    # ---- Infanterie
    aus += w('Stier', **kugel, PrimaryDamage='12.0', DamageType='SMALL_ARMS', AttackRange='160.0', DelayBetweenShots='220', **einzel)
    aus += abgeleitet('DragonTankFlameWeapon', 'Salamander', PrimaryDamage='12.0', AttackRange='95.0').replace('End\n', '  WeaponBonus = PLAYER_UPGRADE DAMAGE 125%\nEnd\n', 1)
    aus += w('Hagel', **{**bogen, 'DamageType': 'FLAME', 'DeathType': 'BURNED', 'WeaponSpeed': '230'}, PrimaryDamage='24.0', PrimaryDamageRadius='16.0', SecondaryDamage='8.0', SecondaryDamageRadius='26.0', AttackRange='320.0', MinimumAttackRange='110.0',
             ScatterRadius='45.0', ProjectileObject=N + 'Hagelkorn', ProjectileExhaust='MissileExhaust', FireSound='InfernoCannonWeapon', ProjectileDetonationFX='WeaponFX_InfernoTankShellDetonation',
             DelayBetweenShots='130', ShotsPerBarrel='1', ClipSize='20', ClipReloadTime='15000', AutoReloadsClip='Yes', HistoricBonusTime='3000', HistoricBonusCount='6', HistoricBonusRadius='25', HistoricBonusWeapon='FirestormSmallCreationWeapon')
    aus += w('Marsch', **kanone, PrimaryDamage='95.0', PrimaryDamageRadius='8.0', AttackRange='200.0', FireSound='OverlordTankWeapon', AcceptableAimDelta='12', DelayBetweenShots='500', ShotsPerBarrel='1', ClipSize='2', ClipReloadTime='2600')
    # ---- Atom
    aus += w('Funke', **{**bogen, 'WeaponSpeed': '260', 'RadiusDamageAffects': 'ENEMIES NEUTRALS'}, PrimaryDamage='38.0', PrimaryDamageRadius='12.0', AttackRange='150.0', ProjectileObject=N + 'Atomfunke', FireSound='InfernoCannonWeapon',
             FireFX='WeaponFX_GenericTankGunNoTracer', ProjectileDetonationFX='WeaponFX_GenericTankShellDetonation', ProjectileDetonationOCL='OCL_RadiationFieldSmall', DelayBetweenShots='3200', **einzel)
    aus += w('Isotop', **{**kanone, 'WeaponSpeed': '900'}, PrimaryDamage='115.0', PrimaryDamageRadius='6.0', SecondaryDamage='25.0', SecondaryDamageRadius='18.0', AttackRange='200.0', FireSound='OverlordTankWeapon', DelayBetweenShots='3000', **einzel)
    aus += w('Halbwert', **{**bogen, 'WeaponSpeed': '170'}, PrimaryDamage='210.0', PrimaryDamageRadius='30.0', SecondaryDamage='50.0', SecondaryDamageRadius='50.0', AttackRange='315.0', MinimumAttackRange='110.0', WeaponRecoil='16', ScatterRadius='14.0',
             ProjectileObject=N + 'Atomgranate', FireFX='WeaponFX_NukeCannonMuzzleFlash', FireSound='NukeCannonWeapon', ProjectileDetonationFX='WeaponFX_NukeCannon', ProjectileDetonationOCL='OCL_RadiationFieldSmall', DelayBetweenShots='8500', **einzel)
    aus += abgeleitet('ECMTankVehicleDisabler', 'Geiger', AttackRange='215.0')
    aus += w('Supernova', **{**bogen, 'WeaponSpeed': '240'}, PrimaryDamage='520.0', PrimaryDamageRadius='48.0', SecondaryDamage='140.0', SecondaryDamageRadius='85.0', AttackRange='330.0', MinimumAttackRange='90.0', WeaponRecoil='10',
             ProjectileObject=N + 'Sonne', FireFX='WeaponFX_NukeCannonMuzzleFlash', FireSound='NukeCannonWeapon', ProjectileDetonationFX='WeaponFX_NukeCannon', ProjectileDetonationOCL='OCL_RadiationFieldMedium', DelayBetweenShots='9000', **einzel)
    strahl = dict(AttackRange='5.0', WeaponSpeed='999999.0', ProjectileObject='NONE', DamageDealtAtSelfPosition='Yes')
    aus += w('SupernovaStrahlung', **strahl, PrimaryDamage='5.0', PrimaryDamageRadius='60.0', DamageType='RADIATION', DeathType='NORMAL', RadiusDamageAffects='ENEMIES NEUTRALS', DelayBetweenShots='750', **einzel)
    aus += w('SupernovaTod', **strahl, PrimaryDamage='900.0', PrimaryDamageRadius='60.0', SecondaryDamage='250.0', SecondaryDamageRadius='130.0', DamageType='EXPLOSION', DeathType='EXPLODED', RadiusDamageAffects=ALLE, FireFX='WeaponFX_NukeCannon',
             FireOCL='OCL_RadiationFieldLarge', DelayBetweenShots='0', ClipSize='1', ClipReloadTime='0', AutoReloadsClip='No')
    return aus


# ---------------------------------------------------------------- Stahlwerk
#  Ausfahrt: y und Ort der Entstehung (aus panzer_werk.py), Rauch der Schlote (Teilchen, Anzahl der Knochen STEAM..)
AUSFAHRT = {'C': (-28.5, 18.0), 'P': (-26.0, -22.0), 'I': (0.0, -28.0), 'N': (-29.0, 10.0)}
QUALM = {'C': ('ChimneySmokeSmall', 3), 'P': ('ChimneySmokeSmall', 4), 'I': ('ChimneySmokeSmall', 2), 'N': ('CoolingTowerSteam', 1)}


def zustaende(f):
    aus = ''
    for schnee in (0, 1):
        for nacht in (0, 1):
            for schaden, name in enumerate(('', 'DAMAGED', 'REALLYDAMAGED')):
                aus += f(' '.join(x for x in ('NIGHT' if nacht else '', 'SNOW' if schnee else '', name) if x), schaden, schnee, nacht)
    return aus


def werk_modell(m, schaden, schnee=0, nacht=0):
    e = ['', 'D', 'E'][schaden] + 'N' * nacht + 'S' * schnee
    return m + ('_' + e if e else '')


def werk_draw(f):
    m, bau = 'JCPWERK' + f, 'PARTIALLY_CONSTRUCTED ACTIVELY_BEING_CONSTRUCTED'
    art, n = QUALM[f]
    qualm = ''.join(f'      ParticleSysBone = Steam{i + 1:02} {art}\n' for i in range(n))
    brand = ('', '      ParticleSysBone = Smoke01 SmolderingSmoke\n', ''.join(f'      ParticleSysBone = Smoke0{i} {p}\n' for i, p in ((1, 'SmolderingSmoke'), (2, 'SmolderingFire'), (3, 'SmolderingSmoke'))))
    t = ('  Draw = W3DModelDraw ModuleTag_01\n    OkToChangeModelColor = Yes\n'
         + zustaende(lambda b, s, sn, na: f'    ConditionState = {b or "NONE"}{" RUBBLE" if s == 2 else ""}\n      Model = {werk_modell(m, s, sn)}\n{qualm if s < 2 else ""}{brand[s]}    End\n')
         + zustaende(lambda b, s, sn, na: f'    ConditionState = {bau} {b}'.rstrip() + f'\n      Model = {werk_modell(m, s, sn)}\n      Flags = ADJUST_HEIGHT_BY_CONSTRUCTION_PERCENT\n    End\n')
         + '    ConditionState = AWAITING_CONSTRUCTION\n      Model = NONE\n    End\n'
         + zustaende(lambda b, *_: ''.join(f'    AliasConditionState = {z} {b}'.rstrip() + '\n' for z in ('AWAITING_CONSTRUCTION', 'SOLD') if b or z == 'SOLD')) + '  End\n')
    # Zweites Modell nur mit den Lichtern. Alle Zustände bei Tag sind aufgezählt, sonst nimmt das Spiel den ähnlichsten und die Lampen brennen am Tag.
    return (t + '  Draw = W3DModelDraw ModuleTag_02\n    DefaultConditionState\n      Model = NONE\n    End\n'
            + zustaende(lambda b, s, sn, na: f'    ConditionState = {b}{" RUBBLE" if s == 2 else ""}\n      Model = {werk_modell(m, s, 0, 1)}\n    End\n' if na else '')
            + '    ConditionState = SNOW\n      Model = NONE\n    End\n'
            + zustaende(lambda b, s, sn, na: f'    AliasConditionState = {b}{" RUBBLE" if s == 2 else ""}\n' if b and not na and b != 'SNOW' else '')
            + f'    ConditionState = {bau}\n      Model = NONE\n    End\n'
            + ''.join(zustaende(lambda b, s, sn, na: f'    AliasConditionState = {z} {b}\n' if na else '') for z in (bau, 'AWAITING_CONSTRUCTION', 'SOLD')) + '  End\n')


def stahlwerk(ini, v):
    f = F[v]
    y, x = AUSFAHRT[f]
    t = original(ini, 'Object', v + 'ChinaWarFactory')
    t = re.sub(r'^  Draw\b.*?^  End[ \t]*\n', '', t, flags=re.S | re.M)
    t = re.sub(r'^  UpgradeCameo\d[^\n]*\n', '', t, flags=re.M)
    t = ersetze(t, r'^Object[ \t]+\S+', f'Object {v}{W}')
    s = f'JCPSymbolStahlwerk{f}'
    t = feld(feld(feld(t, 'SelectPortrait', s), 'ButtonImage', s), 'DisplayName', f'OBJECT:{W}{f}')
    t = ersetze(t, r'^(  DisplayName[^\n]*\n)', lambda q: werk_draw(f) + q[1])
    t = ersetze(t, r'^  Prerequisites\b.*?\n(?:.*\n)*?  End[ \t]*\n', f'  Prerequisites\n    Object = {v}ChinaWarFactory\n  End\n')
    t = ersetze(t, r'^(  CommandSet\s*=\s*)\S+', rf'\g<1>{v}{W}CommandSet')
    t = ersetze(t, r'^(    CommandSet\s*=\s*)\S+', rf'\g<1>{v}{W}CommandSetUpgrade')
    for feldname, wert in (('BuildCost', 2500), ('BuildTime', '25.0'), ('EnergyProduction', -2), ('MaxHealth', '2500.0'), ('InitialHealth', '2500.0'), ('SubdualDamageCap', 2700), ('GeometryMinorRadius', '60.0'), ('FactoryExitWidth', 30)):
        t = feld(t, feldname, wert)
    t = ersetze(ersetze(t, r' REPAIR_PAD\b', ''), r' FS_WARFACTORY\b', '')
    t = ohne_modul(t, r'RepairDockUpdate')
    t = re.sub(r'^    (?:NumDoorAnimations|DoorOpeningTime|DoorWaitOpenTime|DoorCloseTime)\b[^\n]*\n', '', t, flags=re.M)       # das Tor steht immer offen
    t = ersetze(t, r'^(    UnitCreatePoint\s*=)[^\n]*', rf'\1 X: {x} Y: {y} Z: 0.0')
    return ersetze(t, r'^(    NaturalRallyPoint\s*=)[^\n]*', rf'\1 X: 57.0 Y: {y} Z: 0.0') + '\n'


# ---------------------------------------------------------------- Knöpfe, Leisten, Symbole, Radarabtastung
def knopf(name, **k):
    return block('CommandButton', name, **k)


def knoepfe():
    aus = ''
    for v in PANZER:
        aus += knopf(f'{v}Command_JudgementBaueChinaStahlwerk', Command='DOZER_CONSTRUCT', Object=v + W, TextLabel=f'CONTROLBAR:{W}{F[v]}', ButtonImage=f'JCPSymbolStahlwerk{F[v]}', ButtonBorderType='BUILD', DescriptLabel=f'CONTROLBAR:ToolTip{W}{F[v]}')
        for e in PANZER[v]:
            aus += knopf(f'{v}Command_JudgementBaueChinaPz{e}', Command='UNIT_BUILD', Object=v + N + e, TextLabel=f'CONTROLBAR:{N}{e}', ButtonImage=f'JCPSymbol{e}', ButtonBorderType='BUILD', DescriptLabel=f'CONTROLBAR:ToolTip{N}{e}')
    return aus + knopf('Command_JudgementChinaAbtasten', Command='SPECIAL_POWER', SpecialPower='SpecialPowerJudgementChinaAbtasten', Options='NEED_TARGET_POS CONTEXTMODE_COMMAND OK_FOR_MULTI_SELECT',
                       TextLabel='CONTROLBAR:JudgementChinaAbtasten', ButtonImage='JCPSymbolAbtasten', ButtonBorderType='ACTION', DescriptLabel='CONTROLBAR:ToolTipJudgementChinaAbtasten', RadiusCursorType='RADAR', InvalidCursorName='GenericInvalid')


def leiste(name, k):
    return f'CommandSet {name}\n' + ''.join(f'  {i} = {b}\n' for i, b in sorted(k.items())) + 'End\n\n'


def knopfleisten():
    aus = ''
    for v in PANZER:
        for name, minen in (('', 'Command_UpgradeChinaMines'), ('Upgrade', 'Command_UpgradeEMPMines')):
            aus += leiste(f'{v}{W}CommandSet{name}', {**{i: f'{v}Command_JudgementBaueChinaPz{e}' for i, e in enumerate(PANZER[v], 1)}, 12: minen, 13: 'Command_SetRallyPoint', 14: 'Command_Sell'})
        for e in PANZER[v]:
            k = {13: 'Command_Guard', 14: 'Command_Stop'}
            if e != 'Trommler':
                k[11] = 'Command_AttackMove'
            if e in RADARWAGEN:
                k[1] = 'Command_JudgementChinaAbtasten'
            if e in ('Stier', 'Marsch'):
                k.update({i: 'Command_TransportExit' for i in range(1, {'Stier': 5, 'Marsch': 10}[e] + 1)})
                k[12] = 'Command_Evacuate'
            aus += leiste(f'{N}{e}CommandSet', k)
    return aus


ABTASTEN = '''Object JudgementChinaAbtastung
  VisionRange = 160.0
  EditorSorting = SYSTEM
  KindOf = NO_COLLIDE IMMOBILE UNATTACKABLE INERT
  Body = ImmortalBody ModuleTag_01
    MaxHealth = 1
    InitialHealth = 1
  End
  Behavior = DynamicShroudClearingRangeUpdate ModuleTag_02
    FinalVision = 0.0
    ShrinkDelay = 7500
    ShrinkTime = 2500
    ChangeInterval = 50
  End
  Behavior = DeletionUpdate ModuleTag_03
    MinLifetime = 10000
    MaxLifetime = 10000
  End
  Behavior = StealthDetectorUpdate ModuleTag_04
    DetectionRate = 500
  End
End

'''


def build_files(ini, dateien=None):
    k, d = '; Chinas Panzer, erzeugt von GameData/Judgement/china_panzer.py\n\n', 'JudgementChinaPanzer.ini'
    teile = {'Object': geschosse() + ABTASTEN + ''.join(stahlwerk(ini, v) for v in PANZER) + ''.join(einheit(ini, v, e) for v in PANZER for e in PANZER[v]),
             'Weapon': waffen(ini), 'Locomotor': fahrwerke(ini), 'CommandButton': knoepfe(), 'CommandSet': knopfleisten(),
             'SpecialPower': block('SpecialPower', 'SpecialPowerJudgementChinaAbtasten', Enum='SPECIAL_RADAR_VAN_SCAN', ReloadTime=30000, PublicTimer='No', InitiateAtLocationSound='IRPingLoud', RadiusCursorRadius=160, ShortcutPower='No', AcademyClassify='ACT_SUPERPOWER'),
             'ObjectCreationList': 'ObjectCreationList OCL_JudgementChinaAbtasten\n  CreateObject\n    ObjectNames = JudgementChinaAbtastung\n    Count = 1\n  End\nEnd\n\n',
             'MappedImages\\HandCreated': ''.join(bild('JCPSymbol' + n, 'JCPSYMB.tga', i % 8 * 256, i // 8 * 256, 256, 204, 2048, 1024) for i, n in enumerate(SYMBOLE))}
    return {f'{P}{o}\\{d}': k + t for o, t in teile.items()}
