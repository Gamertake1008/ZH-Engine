"""Der Schrottbaron (GLA), ein ganz neuer General. Konzept: Plan/Neue-Generaele im Vault, Baukasten: general_bau.py.

Schrott: Abschlepper bringen Wracks zur Presse, die Werkstatt macht daraus Veteranen (Scrapyard, WreckUpdate).
Anbauteile: Aufrüstungen je Fahrzeug, am Modell zu sehen; eins für den Panzer, eins als zweite Waffe (SideGunUpdate).
Modelle: scripts/models/schrott, Pakete SchrottInfanterie, SchrottFahrzeuge und SchrottBauten.
"""
import re

from general_bau import HALB, KETTE, RAD, General, bloecke, dinge, fahrwerk, fahrzeugbild, felder, fx, geschoss, hausbild, modul, original, saetze, tor, waffe, zweitschuss

N = 'JudgementBaron'
G = General(N, 'GLASchrottbaronGeneral', 'GLADemolitionGeneral', 'JSB', {
    'SchrottInfanterie': (('Schweisser', 'Pluenderer', 'Harpunier', 'Rost', 'Wiederbeleben', 'Nietenschuss'), 256, 256),
    'SchrottFahrzeuge': (('Abschlepper', 'Buggy', 'Flickenpanzer', 'Bus', 'Feuerlaster', 'Flakwagen', 'Orgel', 'Abrissbirne', 'Magnetkran', 'Platten', 'Ramme', 'Kanone', 'Raketen', 'Laser', 'Gattling', 'Gift'), 512, 256),
    'SchrottBauten': (('Zentrale', 'Presse', 'Nachschub', 'Kaserne', 'Werkstatt', 'Basar', 'Flakturm', 'Bunker', 'Wall', 'Schleuder', 'Pluenderfahrt', 'Konvoi', 'Auferstehung', 'Schrottregen',
                       'StufeAus', 'StufeVeteran', 'StufeElite', 'StufeHeld'), 1024, 204)}, 'JGSchrottbaronWappen')

MUNITION, FLICKEN, NIETEN = (f'Upgrade_{N}{x}' for x in ('Munition', 'Selbstflicken', 'Schmiedestahl'))
# Anbauteile: Preis, Unternetz, Waffe an der Seite
PANZER = {'Platten': (300, 'PLATTEN01'), 'Ramme': (250, 'RAMME01')}
WAFFENTEILE = {
    'Kanone': (400, 'KANONE01', dict(Targets='VEHICLE STRUCTURE', ReloadTime=2400)),
    'Raketen': (450, 'RAKETEN01', dict(Targets='VEHICLE STRUCTURE', AtAircraft='Yes', Burst=2, BurstDelay=300, ReloadTime=4000)),
    'Laser': (500, 'LASER01', dict(Targets='INFANTRY SMALL_MISSILE', AtAircraft='Yes', ReloadTime=900)),
    'Gattling': (400, 'GATTLING01', dict(Targets='INFANTRY VEHICLE', AtAircraft='Yes', Burst=12, BurstDelay=100, ReloadTime=1200)),
    'Gift': (350, 'GIFT01', dict(Targets='INFANTRY', Burst=3, BurstDelay=300, ReloadTime=2500))}
TEILE = [*PANZER, *WAFFENTEILE]
BEUTE = {'Laser': 'BeuteUSA', 'Gattling': 'BeuteChina', 'Gift': 'BeuteGLA'}
VERSTECKT = ' '.join([p[1] for p in PANZER.values()] + [w[1] for w in WAFFENTEILE.values()])
STUFEN = {'Aus': (0, 0), 'Veteran': (1, 40), 'Elite': (2, 100), 'Held': (3, 220)}

GEBAEUDE = ('Zentrale', 'Presse', 'Nachschub', 'Kaserne', 'Werkstatt', 'Basar', 'Flakturm', 'Bunker', 'Wall', 'Schleuder')
FAHRZEUGE = {'Abschlepper': 'JSVABSCH', 'Buggy': 'JSVBUGGY', 'Flickenpanzer': 'JSVFLICK', 'Bus': 'JSVBUS', 'Feuerlaster': 'JSVFEUER', 'Flakwagen': 'JSVFLAK', 'Orgel': 'JSVORGEL', 'Abrissbirne': 'JSVBIRNE', 'Magnetkran': 'JSVMAGN'}
SOLDATEN = ('Schweisser', 'Pluenderer', 'Harpunier', 'Rost')


def teil(name):
    return f'Upgrade_{N}{name}'


# ---------------------------------------------------------------- Fahrzeuge
def anbau(leben):
    """Alle Anbauteile eines Fahrzeugs: je Art schließt eins die anderen aus"""
    aus = modul('ProductionUpdate', '20', MaxQueueEntries=2)
    for i, (name, (_, netz)) in enumerate(PANZER.items()):
        nicht = ' '.join(teil(x) for x in PANZER if x != name)
        aus += modul('SubObjectsUpgrade', f'3{i}', ShowSubObjects=netz, TriggeredBy=teil(name), ConflictsWith=nicht)
        aus += (modul('MaxHealthUpgrade', f'4{i}', TriggeredBy=teil(name), ConflictsWith=nicht, AddMaxHealth=f'{round(leben * .35, -1):.1f}', ChangeType='ADD_CURRENT_HEALTH_TOO') if name == 'Platten'
                else modul('AttachmentUpgrade', f'4{i}', TriggeredBy=teil(name), ConflictsWith=nicht, CrusherLevel=2))
    for i, (name, (_, netz, w)) in enumerate(WAFFENTEILE.items()):
        nicht = ' '.join(teil(x) for x in WAFFENTEILE if x != name)
        aus += modul('SubObjectsUpgrade', f'5{i}', ShowSubObjects=netz, TriggeredBy=teil(name), ConflictsWith=nicht)
        aus += modul('SideGunUpdate', f'6{i}', Upgrade=teil(name), Weapon=f'{N}Anbau{name}', **w)
    return aus


def turm(platz='PRIMARY', dreh=120, *mehr):
    return modul('AIUpdateInterface', '03', 'Turret', f'  TurretTurnRate = {dreh}', '  RecenterTime = 5000', f'  ControlledWeaponSlots = {platz}', *('  ' + m for m in mehr), 'End', 'AutoAcquireEnemiesWhenIdle = Yes')


def gemeinsam():
    """Aufrüstungen des Basars, die jedes Fahrzeug bekommt"""
    return modul('WeaponBonusUpgrade', '21', TriggeredBy=MUNITION) + modul('AutoHealBehavior', '22', StartsActive='No', TriggeredBy=FLICKEN, HealingAmount=3, HealingDelay=1000, StartHealingDelay=3000)


def fahrzeuge(ini):
    s = lambda *w, bed='None': saetze((bed, w))
    vier = dict(ki='')
    def bild(name, art, waffen, turm_='', achsen=0, bewegung=(), teile=True):
        return fahrzeugbild(FAHRZEUGE[name], art, {**waffen, **({'TERTIARY': ('MUZZLEA', None)} if teile else {})}, turm_, achsen, bewegung, VERSTECKT if teile else '')
    basar = G.braucht(['Basar'])
    aus = G.fahrzeug(ini, 'Abschlepper', fahrzeugbild('JSVABSCH', RAD, achsen=3, versteckt='LADUNG01', bewegung=(('', None), ('CARRYING', None))), 600, 8, 260, (18, 6.6, 15),
                     'GLAVehicleRadarVan', N + 'SchwerLoco', module=modul('WreckHaulerUpdate', '20', Capacity=2, SearchRange=1500, LoadTime=2500, UnloadTime=2000, RestTime=4000) + gemeinsam(), panzer='TruckArmor', sicht=150)
    aus = re.sub(r'(ConditionState = CARRYING[^\n]*\n(?:(?!    End).*\n)*?)      HideSubObject = LADUNG01', r'\1      ShowSubObject = LADUNG01', aus)
    aus += G.fahrzeug(ini, 'Buggy', bild('Buggy', RAD, {'PRIMARY': ('MUZZLE01', None)}, 'TURRET TURRETEL', 2), 450, 6, 170, (13, 7.5, 10), 'GLAVehicleRocketBuggy', N + 'BuggyLoco',
                      s(f'Weapon = PRIMARY {N}BuggyMG'), turm(dreh=240), anbau(170) + gemeinsam(), sicht=220, panzer='TruckArmor', walze=1)
    aus += G.fahrzeug(ini, 'Flickenpanzer', bild('Flickenpanzer', KETTE, {'PRIMARY': ('MUZZLE01', 'BARREL')}, 'TURRET TURRETEL'), 800, 9, 430, (17.5, 9.8, 14), 'GLATankScorpion', N + 'PanzerLoco',
                      s(f'Weapon = PRIMARY {N}Flickenkanone'), turm(dreh=100), anbau(430) + gemeinsam(), walze=2)
    bus = modul('TransportContain', '23', PassengersAllowedToFire='Yes', Slots=8, DamagePercentToUnits='50%', AllowInsideKindOf='INFANTRY', ExitDelay=250, NumberOfExitPaths=1, GoAggressiveOnExit='Yes', WeaponBonusPassedToPassengers='Yes',
                ArmedRidersUpgradeMyWeaponSet='Yes')
    aus += G.fahrzeug(ini, 'Bus', bild('Bus', RAD, {}, '', 3), 900, 12, 520, (22.5, 7.4, 17), 'GLAVehicleBattleBus', N + 'BusLoco',
                      saetze(('None', ['Weapon = PRIMARY None', 'Weapon = SECONDARY BattleBusDummyWeapon']), ('PLAYER_UPGRADE', ['Weapon = PRIMARY BattleBusPassengerDummyWeapon', 'Weapon = SECONDARY BattleBusDummyWeapon'])),
                      modul('AIUpdateInterface', '03', AutoAcquireEnemiesWhenIdle='No ATTACK_BUILDINGS'), bus + anbau(520) + gemeinsam(), arten='TRANSPORT', panzer='BattleBusTruckArmor', walze=2, slots=8)
    aus += G.fahrzeug(ini, 'Feuerlaster', bild('Feuerlaster', RAD, {}, '', 3).replace('      WeaponFireFXBone = TERTIARY', '      WeaponFireFXBone = PRIMARY MUZZLE\n      WeaponLaunchBone = PRIMARY MUZZLE\n      WeaponFireFXBone = TERTIARY'),
                      700, 9, 320, (20, 6.6, 14), 'GLAVehicleToxinTruck', N + 'SchwerLoco', s(f'Weapon = PRIMARY {N}Flamme'), '', modul('FireWeaponWhenDeadBehavior', '23', DeathWeapon=N + 'Tanklaster', StartsActive='Yes')
                      + anbau(320) + gemeinsam(), panzer='DragonTankArmor', walze=2, knall='FX_BombExplosion')
    aus += G.fahrzeug(ini, 'Flakwagen', bild('Flakwagen', HALB, {}, 'TURRET TURRETEL', 1).replace('      WeaponFireFXBone = TERTIARY', ''.join(f'      WeaponFireFXBone = {p} MUZZLE\n      WeaponLaunchBone = {p} MUZZLE\n' for p in ('PRIMARY', 'SECONDARY'))
                      + '      WeaponFireFXBone = TERTIARY'), 850, 10, 320, (19, 8.5, 13), 'GLAVehicleQuadCannon', N + 'FlakLoco',
                      s(f'Weapon = PRIMARY {N}FlakBoden', f'Weapon = SECONDARY {N}FlakLuft', 'PreferredAgainst = SECONDARY AIRCRAFT'),
                      turm('PRIMARY SECONDARY', 200, 'TurretPitchRate = 180', 'AllowsPitch = Yes', 'MinPhysicalPitch = -5'), anbau(320) + gemeinsam(), sicht=300)
    aus += G.fahrzeug(ini, 'Orgel', bild('Orgel', RAD, {}, 'TURRET TURRETEL', 4).replace('      WeaponFireFXBone = TERTIARY', '      WeaponFireFXBone = PRIMARY MUZZLE\n      WeaponLaunchBone = PRIMARY MUZZLE\n      WeaponFireFXBone = TERTIARY'),
                      1200, 14, 220, (20, 8.8, 14), 'GLAVehicleScudLauncher', N + 'OrgelLoco', s(f'Weapon = PRIMARY {N}Orgelrakete'),
                      turm('PRIMARY', 60, 'TurretPitchRate = 60', 'AllowsPitch = Yes', 'NaturalTurretPitch = 0', 'FirePitch = 28'), anbau(220) + gemeinsam(), arten='BOGEN', voraus=basar, panzer='TruckArmor', sicht=200)
    schlag = (('', None), ('PREATTACK_A', 'A', 'ONCE', 'START_FRAME_FIRST'), *((z, 'A', 'ONCE', 'MAINTAIN_FRAME_ACROSS_STATES') for z in ('FIRING_A', 'BETWEEN_FIRING_SHOTS_A', 'RELOADING_A')))
    aus += G.fahrzeug(ini, 'Abrissbirne', bild('Abrissbirne', RAD, {'PRIMARY': ('KUGEL', None)}, 'TURRET', 3, schlag, False), 1000, 13, 600, (17, 8, 18), 'GLATankMarauder', N + 'SchwerLoco', s(f'Weapon = PRIMARY {N}Abrisskugel'),
                      turm(dreh=70), gemeinsam(), voraus=basar, walze=2)
    kran = modul('MagnetCraneUpdate', '20', Range=170, ThrowRange=260, MagnetReach=35, MagnetHeight=14, LiftTime=1500, HoldTime=900, ThrowTime=900, ReloadTime=5000, ImpactWeapon=N + 'Wurfeinschlag', FallDamage='70%', LiftFX=f'FX_{N}Magnet')
    aus += G.fahrzeug(ini, 'Magnetkran', fahrzeugbild('JSVMAGN', KETTE, {'PRIMARY': ('MAGNET', None)}, 'TURRET'), 3500, 35, 2200, (25, 17, 30), 'GLATankMarauder', N + 'KranLoco', s(f'Weapon = PRIMARY {N}Magnetzug'), turm(dreh=50),
                      kran + gemeinsam(), voraus=G.braucht(['Basar'], G.science('Magnetkran')), walze=3, ueber=True, sicht=220)
    return aus.replace('JSVBIRNE_D_A', 'JSVBIRNE_DA')


# ---------------------------------------------------------------- Soldaten
def soldaten(ini):
    s = lambda *w: saetze(('None', w))
    aus = G.soldat(ini, 'Schweisser', 'GLAInfantryWorker', {'UIWRKR_SKN': 'JSISCHW'}, 200, 5, 150, '', bloecke(original(ini, 'Object', 'GLAInfantryWorker'), r'WeaponSet\b')[0],
                   modul('WreckWelderUpdate', '30', WeldTime=9000, HealthPercent='50%', PricePercent='30%', FasterScience=G.science('Schnellschweissen'), WeldFX=f'FX_{N}Funken', DoneFX=f'FX_{N}Fertig')
                   + modul('ScrapSpecialPower', '31', SpecialPowerTemplate=N + 'Wiederbeleben', Action='WELD', Radius=30))
    aus += G.soldat(ini, 'Pluenderer', 'GLAInfantryRebel', {'UIRGrd_SKN': 'JSIPLUEN', 'UIRGrd_F_SKN': 'JSIPLUENF'}, 175, 5, 130, '', s(f'Weapon = PRIMARY {N}Gewehr'), modul('WeaponBonusUpgrade', '30', TriggeredBy=MUNITION))
    aus += G.soldat(ini, 'Harpunier', 'GLAInfantryTunnelDefender', {'UITunF_SKN': 'JSIHARP'}, 325, 6, 110, '', s(f'Weapon = PRIMARY {N}Harpune'), modul('WeaponBonusUpgrade', '30', TriggeredBy=MUNITION), sicht=200)
    aus += G.soldat(ini, 'Rost', 'GLAInfantryJarmenKell', {'UIHERO_SKN': 'JSIROST'}, 1500, 20, 300, G.braucht(['Basar']),
                    s(f'Weapon = PRIMARY {N}Nietenkanone', f'Weapon = SECONDARY {N}Nietenschuss', 'AutoChooseSources = SECONDARY NONE'),
                    modul('WeaponBonusUpgrade', '30', TriggeredBy=MUNITION) + modul('AutoHealBehavior', '31', StartsActive='Yes', HealingAmount=2, HealingDelay=1000, StartHealingDelay=5000), held=True, sicht=225, bild=zweitschuss)
    return aus


# ---------------------------------------------------------------- Gebäude
def gebaeude(ini):
    fest = 'CAPTURABLE MP_COUNT_FOR_VICTORY SCORE_CREATE'
    aus = lambda create, rally: dict(UnitCreatePoint=create, NaturalRallyPoint=rally)
    raus = lambda n, x0, x1, y=0: modul('DefaultProductionExitUpdate', n, **aus(f'X:{x0} Y:{y} Z:0', f'X:{x1} Y:{y} Z:0'))
    kraft = lambda n, art, name, **w: modul(art, n, SpecialPowerTemplate=N + name, **w)
    z = G.gebaeude('Zentrale', hausbild('JSBZENT', rauch=3), 2000, 45, 5000, (55, 46, 40), fest + ' COMMANDCENTER FS_FACTORY AUTO_RALLYPOINT',
                   modul('PreorderCreate', '20') + modul('ProductionUpdate', '06') + raus('21', 20, 68)
                   + modul('GrantUpgradeCreate', '22', UpgradeToGrant='Upgrade_GLARadar') + modul('RadarUpgrade', '23', TriggeredBy='Upgrade_GLARadar')
                   + kraft('24', 'OCLSpecialPower', 'Konvoi', OCL=f'OCL_{N}Konvoi', CreateLocation='CREATE_AT_EDGE_NEAR_TARGET', DriveToTarget='Yes')
                   + kraft('25', 'ScrapSpecialPower', 'Auferstehung', Action='REVIVE', Radius=120, HealthPercent='50%', WreckFX=f'FX_{N}Fertig'),
                   sicht=300, panzer='StructureArmorTough', winkel=-135, breite=25)
    z += G.gebaeude('Presse', hausbild('JSBPRESS', (('', None), ('FIRING_A', 'A', 'LOOP')), rauch=3, mehr='      HideSubObject = HAUFEN01 HAUFEN02 HAUFEN03 HAUFEN04\n'), 800, 12, 1500, (45, 41, 30), fest + ' FS_FACTORY AUTO_RALLYPOINT',
                    modul('ProductionUpdate', '06') + raus('21', 20, 58)
                    + modul('SpawnBehavior', '22', SpawnNumber=1, SpawnReplaceDelay=9999, SpawnTemplateName=N + 'Abschlepper', OneShot='Yes', CanReclaimOrphans='No', SlavesHaveFreeWill='Yes')
                    + modul('ScrapYardUpdate', '23', AmericanLoot=G.science('BeuteUSA'), ChineseLoot=G.science('BeuteChina'), GLALoot=G.science('BeuteGLA'), ScrapPerHeap=120, PressTime=4000, DeliverFX=f'FX_{N}Presse')
                    + kraft('24', 'ScrapSpecialPower', 'Pluenderfahrt', Action='COLLECT', Radius=200, WreckFX=f'FX_{N}Funken'), breite=25)
    z += G.gebaeude('Nachschub', hausbild('JSBNACH', rauch=3), 1500, 10, 2000, (40, 36, 30), fest + ' CASH_GENERATOR AUTO_RALLYPOINT FS_SUPPLY_CENTER',
                    modul('SupplyCenterCreate', '20') + modul('ProductionUpdate', '06') + modul('SupplyCenterProductionExitUpdate', '21', **aus('X:0 Y:0 Z:0', 'X:52 Y:0 Z:0'))
                    + modul('SpawnBehavior', '22', SpawnNumber=1, SpawnReplaceDelay=9999, SpawnTemplateName=N + 'Schweisser', OneShot='Yes', CanReclaimOrphans='No', SlavesHaveFreeWill='Yes')
                    + modul('SupplyCenterDockUpdate', '23', AllowsPassthrough='No', NumberApproachPositions=-1), tod='Small').replace('  BuildCost = 1500\n', '  BuildCost = 1500\n  RefundValue = 650\n', 1)
    z += G.gebaeude('Kaserne', hausbild('JSBKAS', tor(), rauch=3), 500, 10, 1000, (36, 31, 22), fest + ' HEAL_PAD FS_FACTORY FS_BARRACKS AUTO_RALLYPOINT',
                    modul('HealContain', '20', ContainMax=10, TimeForFullHeal=2000, AllowInsideKindOf='INFANTRY', AllowAlliesInside='Yes', AllowNeutralInside='No', AllowEnemiesInside='No')
                    + modul('ProductionUpdate', '06', NumDoorAnimations=1, DoorOpeningTime=700, DoorWaitOpenTime=1500, DoorCloseTime=700) + raus('21', 12, 50, -12), tod='Small', winkel=-135, breite=20)
    stufen = ''.join(kraft(f'3{i}', 'ScrapSpecialPower', 'Stufe' + s, Action='LEVEL', Level=stufe, ScrapCost=preis) for i, (s, (stufe, preis)) in enumerate(STUFEN.items()))
    z += G.gebaeude('Werkstatt', hausbild('JSBWERK', tor(), rauch=3, dampf=(('SMOKE01', 'SmolderingSmoke'),)), 2000, 15, 2000, (51, 46, 30), fest + ' REPAIR_PAD FS_FACTORY FS_WARFACTORY AUTO_RALLYPOINT',
                    modul('ProductionUpdate', '06', NumDoorAnimations=1, DoorOpeningTime=1500, DoorWaitOpenTime=3000, DoorCloseTime=1500, ConstructionCompleteDuration=1500) + raus('21', 0, 75)
                    + modul('RepairDockUpdate', '22', TimeForFullHeal=5000, NumberApproachPositions=5) + stufen, voraus=G.braucht(['Nachschub']), winkel=-135, breite=30)
    z += G.gebaeude('Basar', hausbild('JSBBASAR', rauch=3), 2000, 25, 1500, (41, 41, 32), fest + ' FS_TECHNOLOGY FS_BLACK_MARKET', modul('AutoDepositUpdate', '20', DepositTiming=2000, DepositAmount=20, InitialCaptureBonus=0),
                    voraus=G.braucht(['Werkstatt']), tod='Small')
    wehr = 'FS_BASE_DEFENSE IMMUNE_TO_CAPTURE CAN_ATTACK ATTACK_NEEDS_LINE_OF_SIGHT SCORE_CREATE MP_COUNT_FOR_VICTORY'
    munition = modul('WeaponBonusUpgrade', '21', TriggeredBy=MUNITION) + modul('StealthDetectorUpdate', '22', DetectionRate=500, DetectionRange=200)
    z += G.gebaeude('Flakturm', hausbild('JSBFLAK', turm='TURRET TURRETEL', waffen={'PRIMARY': ('MUZZLE', None), 'SECONDARY': ('MUZZLE', None)}, rauch=2), 1000, 15, 1000, (15, 15, 20), wehr,
                    turm('PRIMARY SECONDARY', 200, 'TurretPitchRate = 180', 'AllowsPitch = Yes', 'MinPhysicalPitch = -10') + munition, voraus=G.braucht(['Kaserne']),
                    waffen=saetze(('None', [f'Weapon = PRIMARY {N}TurmflakBoden', f'Weapon = SECONDARY {N}TurmflakLuft', 'PreferredAgainst = SECONDARY AIRCRAFT'])), sicht=400, panzer='BaseDefenseArmor', tod='Small', zylinder=True)
    z += G.gebaeude('Bunker', hausbild('JSBPANZ', turm='TURRET TURRETEL', waffen={'PRIMARY': ('MUZZLE', 'BARREL')}, rauch=2), 900, 14, 1200, (15, 15, 12), wehr, turm('PRIMARY', 90) + munition, voraus=G.braucht(['Kaserne']),
                    waffen=saetze(('None', [f'Weapon = PRIMARY {N}Bunkerkanone'])), sicht=300, panzer='BaseDefenseArmor', tod='Small', zylinder=True)
    z += G.gebaeude('Wall', hausbild('JSBWALL', rauch=1, nacht=False), 75, 2, 1000, (10, 4, 12), 'LINEBUILD DEFENSIVE_WALL IMMUNE_TO_CAPTURE', tod='Tiny', sicht=80)
    schuss = hausbild('JSBSCHL', (('', 'LAD', 'ONCE', 'START_FRAME_FIRST'), ('FIRING_A', 'WURF', 'ONCE', 'START_FRAME_FIRST')), rauch=3)
    schuss = re.sub(r'(ConditionState = FIRING_A[^\n]*\n)', r'\1      HideSubObject = LADUNG01' + '\n', schuss)
    z += G.gebaeude('Schleuder', schuss, 5000, 60, 4000, (55, 55, 60), fest + ' FS_SUPERWEAPON FS_TECHNOLOGY',
                    modul('SpecialPowerCreate', '20') + kraft('21', 'ScrapSpecialPower', 'Schrottregen', Action='SLING')
                    + modul('ScrapSlingUpdate', '22', Pieces=' '.join(f'{N}Wurf{i}' for i in range(1, 6)), Count=15, Radius=120, FirstDelay=600, Delay=66, LaunchOffset='X:32 Y:0 Z:108', LaunchFX=f'FX_{N}Abwurf'),
                    voraus=G.braucht(['Basar']), menge='  MaxSimultaneousOfType = DeterminedBySuperweaponRestriction\n  MaxSimultaneousLinkKey = Superweapon\n', sicht=250, panzer='StructureArmorTough').replace('  EditorSorting', '  ShroudRevealToAllRange = 60\n  EditorSorting', 1)
    return z


# ---------------------------------------------------------------- Helfer: Wracks, Haufen, Wurfstücke, Geschosse
def helfer():
    koerper = '  Body = ActiveBody ModuleTag_02\n    MaxHealth = %d.0\n    InitialHealth = %d.0\n  End\n'
    ruest = '  ArmorSet\n    Conditions = None\n    Armor = StructureArmor\n    DamageFX = StructureDamageFXNoShake\n  End\n'
    def liegend(name, zeichnung, arten, leben, masse, module):
        x, y, h = masse
        return (f'Object {name}\n{zeichnung}  DisplayName = OBJECT:{N}Schrott\n  Side = Civilian\n  EditorSorting = DEBRIS\n{ruest}  VisionRange = 0.0\n  RadarPriority = NOT_ON_RADAR\n  KindOf = {arten}\n' + koerper % (leben, leben)
                + modul('DestroyDie', '03') + modul('FXListDie', '04', DeathFX='FX_CarCrush') + module + f'  Geometry = BOX\n  GeometryMajorRadius = {x:.1f}\n  GeometryMinorRadius = {y:.1f}\n  GeometryHeight = {h:.1f}\n'
                f'  GeometryIsSmall = {"No" if "STRUCTURE" in arten else "Yes"}\n  Shadow = SHADOW_VOLUME\nEnd\n\n')
    bild = lambda m: f'  Draw = W3DModelDraw ModuleTag_01\n    DefaultConditionState\n      Model = {m}\n    End\n    ConditionState = SNOW\n      Model = {m}_S\n    End\n  End\n'
    wrack = lambda **w: modul('WreckUpdate', '05', FadeTime=3000, **w)
    liegt = 'IMMOBILE FORCEATTACKABLE CLEARED_BY_BUILD'
    aus = liegend('JudgementSchrottWrack', '  Draw = W3DDebrisDraw ModuleTag_01\n  End\n', liegt, 250, (13, 7, 8), wrack(Lifetime=180000))
    aus += liegend('JudgementSchrottHaufen', bild('JSBTEIL1'), liegt, 200, (9, 7, 8), wrack(Lifetime=180000, Scrap=20))
    for i, (x, y, h) in enumerate(((9, 7, 11), (15, 9, 13), (14, 9, 15), (12, 7, 12), (12, 7, 11)), 1):
        # was der Schrottregen liegen lässt: versperrt den Weg und ist Schrott
        aus += liegend(f'{N}Brocken{i}', bild(f'JSBTEIL{i}'), 'STRUCTURE IMMOBILE FORCEATTACKABLE CLEARED_BY_BUILD', 2200, (x, y, h), wrack(Lifetime=150000, Scrap=25))
        aus += dinge(f'{N}Wurf{i}', modul('StrikePathUpdate', '03', Speed=225 + 18 * i, ArcHeight=260 + 25 * i, FaceUpAndDown='Yes', EndWeapon=f'{N}Einschlag{i}'), f'      Model = JSBTEIL{i}\n', 'ArtilleryBarrageIncomingWhistle')
    flug = lambda tempo, folgt, sprit: modul('MissileAIUpdate', '05', TryToFollowTarget=folgt, FuelLifetime=sprit, InitialVelocity=tempo, IgnitionDelay=0, DistanceToTravelBeforeTurning=5)
    aus += geschoss(N + 'HarpuneGeschoss', 'JSGHARP', flug(250, 'Yes', 2500) + '  Locomotor = SET_NORMAL TunnelDefenderMissileLocomotor\n', arten='PROJECTILE')
    aus += geschoss(N + 'RaketeKlein', 'JSVRAK', flug(150, 'Yes', 2500) + '  Locomotor = SET_NORMAL RocketBuggyMissileLocomotor\n', arten='PROJECTILE SMALL_MISSILE', gross=.6)
    bogen = lambda h: modul('DumbProjectileBehavior', '05', DetonateCallsKill='Yes', FirstHeight=h, SecondHeight=h, FirstPercentIndent='30%', SecondPercentIndent='70%', FlightPathAdjustDistPerSecond=0)
    aus += geschoss(N + 'OrgelGeschoss', 'JSVRAK', bogen(90))
    return aus + geschoss(N + 'Panzergranate', 'JSGNIET', modul('DumbProjectileBehavior', '05', DetonateCallsKill='Yes', FirstHeight=6, SecondHeight=6, FirstPercentIndent='50%', SecondPercentIndent='90%', FlightPathAdjustDistPerSecond=100), gross=1.6)


# ---------------------------------------------------------------- Waffen, Fahrwerke, Wirkungen
def waffen():
    plus = dict(WeaponBonus='PLAYER_UPGRADE DAMAGE 125%')
    luft = dict(AntiAirborneVehicle='Yes', AntiAirborneInfantry='Yes', AntiGround='No')
    mg = lambda klang, fxname='WeaponFX_GenericMachineGunFire': dict(FireFX=fxname, FireSound=klang, **plus)
    granate = lambda klang, **w: dict(WeaponSpeed=400, ProjectileObject=N + 'Panzergranate', FireFX='WeaponFX_GenericTankGunNoTracerSmall', ProjectileDetonationFX='WeaponFX_GenericTankShellDetonation', FireSound=klang, ScatterRadiusVsInfantry='10.0',
                                      ProjectileCollidesWith='STRUCTURES WALLS', RadiusDamageAffects='ALLIES ENEMIES NEUTRALS', **plus, **w)
    rakete = lambda was, tempo, **w: dict(WeaponSpeed=tempo, ProjectileObject=N + was, ProjectileDetonationFX='WeaponFX_RocketBuggyMissileDetonation', ProjectileExhaust='MissileExhaust', RadiusDamageAffects='ALLIES ENEMIES NEUTRALS',
                                          ProjectileCollidesWith='STRUCTURES', **plus, **w)
    quad = 'WeaponFX_QuadCannonGunFire'
    aus = waffe(N + 'Gewehr', 6, 110, 'SMALL_ARMS', takt=100, magazin=3, laden=700, **mg('RebelWeapon'))
    aus += waffe(N + 'Harpune', 45, 180, 'INFANTRY_MISSILE', 'EXPLODED', 5, 2400, SlowFactor='50%', SlowTime=4000, AntiAirborneVehicle='Yes', AntiAirborneInfantry='Yes', FireSound='RPGTrooperWeapon', **rakete('HarpuneGeschoss', 600))
    aus += waffe(N + 'Nietenkanone', 38, 170, 'ARMOR_PIERCING', takt=350, magazin=4, laden=1200, **mg('JarmenKellWeapon'))
    aus += waffe(N + 'Nietenschuss', 60, 190, 'ARMOR_PIERCING', takt=12000, FinishBelowHealth='50%', **mg('JarmenKellWeapon'))
    aus += waffe(N + 'BuggyMG', 9, 130, 'GATTLING', takt=130, **mg('TechnicalWeapon', 'WeaponFX_TechnicalGunFire'))
    aus += waffe(N + 'Flickenkanone', 45, 150, 'ARMOR_PIERCING', radius=5, takt=1700, WeaponRecoil=5, **granate('ScorpionTankWeapon'))
    aus += waffe(N + 'Bunkerkanone', 65, 185, 'ARMOR_PIERCING', radius=5, takt=1900, WeaponRecoil=5, **granate('MarauderTankWeapon'))
    aus += waffe(N + 'FlakBoden', 9, 150, 'SMALL_ARMS', takt=100, AntiAirborneVehicle='No', **mg('QuadCannonWeapon', quad)) + waffe(N + 'FlakLuft', 8, 400, 'SMALL_ARMS', takt=100, **luft, **mg('QuadCannonWeapon', quad))
    aus += waffe(N + 'TurmflakBoden', 13, 170, 'SMALL_ARMS', takt=120, AntiAirborneVehicle='No', **mg('QuadCannonWeapon', quad)) + waffe(N + 'TurmflakLuft', 14, 450, 'SMALL_ARMS', takt=100, **luft, **mg('QuadCannonWeapon', quad))
    aus += waffe(N + 'Flamme', 11, 80, 'FLAME', 'BURNED', 6, 40, 30, 40, WeaponSpeed=600, ProjectileObject='DragonTankFlameProjectile', FireFX='WeaponFX_DragonTankFlameWeapon', ProjectileDetonationFX='WeaponFX_DragonTankMissileDetonation',
                 FireSound='DragonTankWeaponLoop', FireSoundLoopTime=80, RadiusDamageAffects='ALLIES ENEMIES NEUTRALS', ProjectileCollidesWith='ENEMIES STRUCTURES WALLS SHRUBBERY', AllowAttackGarrisonedBldgs='Yes', **plus)
    aus += waffe(N + 'Tanklaster', 260, 1000, 'EXPLOSION', 'BURNED', 45, SecondaryDamage='90.0', SecondaryDamageRadius='80.0', RadiusDamageAffects='ALLIES ENEMIES NEUTRALS', DamageDealtAtSelfPosition='Yes', FireOCL='OCL_FireFieldSmall')
    aus += waffe(N + 'Orgelrakete', 42, 320, 'EXPLOSION', 'EXPLODED', 22, 220, 8, 9000, MinimumAttackRange='90.0', ScatterRadius='26.0', FireSound='ComancheRocketPodWeaponSound', AutoReloadsClip='Yes', **rakete('OrgelGeschoss', 260))
    aus += waffe(N + 'Abrisskugel', 260, 22, 'EXPLOSION', 'CRUSHED', 14, 2600, PreAttackDelay=700, PreAttackType='PER_SHOT', FireFX=f'FX_{N}Kugel', RadiusDamageAffects='ENEMIES NEUTRALS', ShockWaveAmount='20.0', ShockWaveRadius='20.0', ShockWaveTaperOff='0.5')
    aus += waffe(N + 'Magnetzug', 55, 170, 'ARMOR_PIERCING', takt=1500, FireFX=f'FX_{N}Magnet', FireSound='MicrowaveWeaponLoop')
    aus += waffe(N + 'Wurfeinschlag', 450, 1000, 'EXPLOSION', 'CRUSHED', 22, SecondaryDamage='150.0', SecondaryDamageRadius='45.0', RadiusDamageAffects='ALLIES ENEMIES NEUTRALS', FireFX=f'FX_{N}Brocken')
    aus += waffe(N + 'AnbauKanone', 28, 150, 'ARMOR_PIERCING', radius=5, takt=100, **granate('ScorpionTankWeapon')) + waffe(N + 'AnbauRaketen', 34, 200, 'INFANTRY_MISSILE', 'EXPLODED', 5, 100, AntiAirborneVehicle='Yes', FireSound='RocketBuggyWeapon', **rakete('RaketeKlein', 600))
    aus += waffe(N + 'AnbauLaser', 100, 130, 'LASER', 'LASERED', takt=100, LaserName='PointDefenseLaserBeam', LaserBoneName='MUZZLEA', FireFX='WeaponFX_PaladinPointDefenseLaser', AntiSmallMissile='Yes', AntiAirborneInfantry='Yes', **plus)
    aus += waffe(N + 'AnbauGattling', 9, 150, 'GATTLING', takt=100, AntiAirborneVehicle='Yes', AntiAirborneInfantry='Yes', **mg('GattlingTankWeapon', 'WeaponFX_GattlingTankMachineGunFire'))
    aus += waffe(N + 'AnbauGift', 24, 95, 'POISON', 'POISONED', 14, 100, WeaponSpeed=600, ProjectileObject='ToxinTruckStreamProjectile', FireFX='WeaponFX_ToxinTruckFlameWeapon', ProjectileDetonationFX='WeaponFX_ToxinTruckMissileDetonation',
                 FireSound='ToxinTractorWeaponLoop', FireSoundLoopTime=300, **plus)
    for i in range(1, 6):
        aus += waffe(f'{N}Einschlag{i}', 480, 1000, 'EXPLOSION', 'CRUSHED', 30, SecondaryDamage='170.0', SecondaryDamageRadius='60.0', RadiusDamageAffects='ALLIES ENEMIES NEUTRALS', ShockWaveAmount='30.0', ShockWaveRadius='60.0', ShockWaveTaperOff='0.5',
                     FireFX=f'FX_{N}Brocken', FireOCL=f'OCL_{N}Brocken{i}')
    return aus


def fahrwerke(ini):
    return (fahrwerk(ini, 'RocketBuggyLocomotor', N + 'BuggyLoco', 115, 180) + fahrwerk(ini, 'BattleMasterLocomotor', N + 'PanzerLoco', 30, 160) + fahrwerk(ini, 'BattleBusLocomotor', N + 'BusLoco', 60, 90)
            + fahrwerk(ini, 'SupplyTruckLocomotor', N + 'SchwerLoco', 40, 90) + fahrwerk(ini, 'QuadCannonLocomotor', N + 'FlakLoco', 42, 150) + fahrwerk(ini, 'ScudLauncherLocomotor', N + 'OrgelLoco', 28, 60)
            + fahrwerk(ini, 'OverlordLocomotor', N + 'KranLoco', 20, 50))


def wirkungen():
    p = lambda name, z=0, **w: ('ParticleSystem', dict(Name=name, Offset=f'X:0 Y:0 Z:{z}', **w))
    ton = lambda name: ('Sound', dict(Name=name))
    return (fx(f'FX_{N}Funken', p('SparksMedium', 5), ton('RepairSparks')) + fx(f'FX_{N}Fertig', p('SparksLarge', 8), p('MortarDust', 1), ton('CraneAmbience')) + fx(f'FX_{N}Presse', p('SparksMedium', 14), ton('DebrisBigMetal'))
            + fx(f'FX_{N}Kugel', p('MortarDust', 1), p('SparksMedium', 6), ton('BuildingFallingMetal')) + fx(f'FX_{N}Magnet', p('BlueSparks', 4), p('EMPSparks', 4))
            + fx(f'FX_{N}Abwurf', ton('WallMetalDie')) + fx(f'FX_{N}Brocken', p('ArtilleryBarrageDust', 1), p('ArtilleryBarrageDebris', 2), p('SparksLarge', 6), ton('DebrisBigMetal'), ('ViewShake', dict(Type='NORMAL'))))


def listen(ini):
    aus = (f'ObjectCreationList OCL_{N}Konvoi\n  CreateObject\n    ObjectNames = {N}Buggy\n    Count = 6\n    SpreadFormation = Yes\n    MinDistanceAFormation = 25.0\n    MinDistanceBFormation = 30.0\n    MaxDistanceFormation = 200.0\n'
           '    DiesOnBadLand = No\n  End\nEnd\n\n')
    for i in range(1, 6):
        aus += f'ObjectCreationList OCL_{N}Brocken{i}\n  CreateObject\n    ObjectNames = {N}Brocken{i}\n    Count = 1\n    Disposition = ON_GROUND_ALIGNED\n  End\nEnd\n\n'
    pad = original(ini, 'ObjectCreationList', 'OCL_DemoGen_ReinforcementPadGLAVehicle')
    pad = re.sub(r'^ObjectCreationList[ \t]+\S+', f'ObjectCreationList OCL_{N}Verstaerkung', pad, count=1, flags=re.M)
    return aus + re.sub(r'^(\s*Payload\s*=\s*)[^\n]*', rf'\g<1>{N}Flickenpanzer 1', pad, count=1, flags=re.M) + '\n\n'


# ---------------------------------------------------------------- Fähigkeiten, Knöpfe
def kraefte():
    teilt = dict(SharedSyncedTimer='Yes', ShortcutPower='Yes', AcademyClassify='ACT_SUPERPOWER')
    w = lambda n: {'RequiredScience': G.science(n)}
    aus = ''.join(G.kraft('Stufe' + s, 'SPECIAL_SCRAP_LEVEL', 0) for s in STUFEN)
    aus += G.kraft('Wiederbeleben', 'SPECIAL_SCRAP_WELD', 1000, RadiusCursorRadius=30)
    aus += G.kraft('Pluenderfahrt', 'SPECIAL_SCRAP_COLLECT', 120000, RadiusCursorRadius=200, **w('Pluenderfahrt'), **teilt)
    aus += G.kraft('Konvoi', 'SPECIAL_SCRAP_CONVOY', 240000, RadiusCursorRadius=60, **w('Konvoi'), **teilt)
    aus += G.kraft('Auferstehung', 'SPECIAL_SCRAP_REVIVE', 300000, RadiusCursorRadius=120, **w('Auferstehung'), **teilt)
    return aus + G.kraft('Schrottregen', 'SPECIAL_SCRAP_SLING', 300000, PublicTimer='Yes', RadiusCursorRadius=130, ViewObjectDuration=30000, ViewObjectRange=250, ShortcutPower='Yes', AcademyClassify='ACT_SUPERPOWER')


def aufruestungen():
    u = lambda name, preis, zeit, art, bild: felder('Upgrade', name, DisplayName=f'UPGRADE:{name[8:]}', Type=art, BuildTime=f'{zeit}.0', BuildCost=preis, ButtonImage=G.symbol(bild))
    aus = ''.join(u(teil(n), p[0], 8, 'OBJECT', n) for n, p in {**PANZER, **WAFFENTEILE}.items())
    return aus + u(MUNITION, 2000, 45, 'PLAYER', 'Kanone') + u(FLICKEN, 1500, 40, 'PLAYER', 'Schweisser') + u(NIETEN, 1500, 40, 'PLAYER', 'Platten')


RAENGE = {'Rank1': {1: ('Schnellschweissen', 'Schweisser'), 2: ('Pluenderfahrt', 'Pluenderfahrt')}, 'Rank3': {1: ('Konvoi', 'Konvoi')}, 'Rank8': {1: ('Auferstehung', 'Auferstehung'), 2: ('Magnetkran', 'Magnetkran')}}
KAMPF = {11: 'Command_AttackMove', 13: 'Command_Guard', 14: 'Command_Stop'}
SAMMEL, WEG = 'Command_SetRallyPoint', 'Command_Sell'


def knoepfe():
    aus = G.bauknoepfe([*SOLDATEN, *FAHRZEUGE], GEBAEUDE)
    for n in TEILE:
        aus += G.knopf(n, 'OBJECT_UPGRADE', n, 'UPGRADE', Upgrade=teil(n), **({'Science': G.science(BEUTE[n])} if n in BEUTE else {}), Options='OK_FOR_MULTI_SELECT')
    for n, u, b in (('Munition', MUNITION, 'Kanone'), ('Selbstflicken', FLICKEN, 'Schweisser'), ('Schmiedestahl', NIETEN, 'Platten')):
        aus += G.knopf(n, 'PLAYER_UPGRADE', b, 'UPGRADE', Upgrade=u)
    for s in STUFEN:
        aus += G.kraftknopf('Stufe' + s, f'{N}Stufe{s}', 'Stufe' + s)
    aus += G.kraftknopf('Wiederbeleben', N + 'Wiederbeleben', 'Wiederbeleben', 'FRIENDLY_SPECIALPOWER')
    for n, kreis in (('Pluenderfahrt', 'FRIENDLY_SPECIALPOWER'), ('Konvoi', 'AMBUSH'), ('Auferstehung', 'FRIENDLY_SPECIALPOWER')):
        aus += G.kraftknopf(n, N + n, n, kreis, G.science(n), True)
    aus += G.kraftknopf('Schrottregen', N + 'Schrottregen', 'Schrottregen', 'SCUDSTORM', leiste=True)
    return aus + G.knopf('Nietenschuss', 'FIRE_WEAPON', 'Nietenschuss', WeaponSlot='SECONDARY', Options='NEED_TARGET_ENEMY_OBJECT CONTEXTMODE_COMMAND', CursorName='AttackObj', InvalidCursorName='GenericInvalid')


def leisten():
    teile = {i: '@' + n for i, n in enumerate(TEILE, 1)}
    aus = G.leiste('Schweisser', {**{i: '@' + g for i, g in enumerate(GEBAEUDE, 1)}, 12: '@Wiederbeleben', 13: 'Command_DisarmMinesAtPosition', 14: 'Command_Stop'})
    aus += G.leiste('Pluenderer', {1: 'Command_GLAInfantryRebelCaptureBuilding', **KAMPF}) + G.leiste('Harpunier', KAMPF) + G.leiste('Rost', {1: '@Nietenschuss', **KAMPF})
    aus += ''.join(G.leiste(n, {**teile, **KAMPF}) for n in ('Buggy', 'Flickenpanzer', 'Feuerlaster', 'Flakwagen', 'Orgel')) + ''.join(G.leiste(n, KAMPF) for n in ('Abrissbirne', 'Magnetkran'))
    aus += G.leiste('Abschlepper', {14: 'Command_Stop'})
    aus += G.leiste('Bus', {**{i: 'Command_TransportExit' for i in range(1, 9)}, 10: 'Command_Evacuate', **KAMPF, **{i: '@' + n for i, n in enumerate(TEILE, 15)}}, True)
    aus += G.leiste('Zentrale', {1: '@Schweisser', 4: '@Konvoi', 5: '@Auferstehung', 13: SAMMEL, 14: WEG}) + G.leiste('Presse', {1: '@Abschlepper', 4: '@Pluenderfahrt', 13: SAMMEL, 14: WEG})
    aus += G.leiste('Nachschub', {1: '@Schweisser', 13: SAMMEL, 14: WEG})
    aus += G.leiste('Kaserne', {1: '@Pluenderer', 2: '@Harpunier', 3: '@Rost', 11: 'Command_UpgradeGLARebelCaptureBuilding', 13: SAMMEL, 14: WEG})
    aus += G.leiste('Werkstatt', {**{i: '@' + n for i, n in enumerate([n for n in FAHRZEUGE if n != 'Abschlepper'], 1)}, **{i: '@Stufe' + s for i, s in enumerate(STUFEN, 9)}, 13: SAMMEL, 14: WEG})
    aus += G.leiste('Basar', {1: '@Munition', 2: '@Selbstflicken', 3: '@Schmiedestahl', 14: WEG}) + G.leiste('Schleuder', {1: '@Schrottregen', 14: WEG})
    aus += ''.join(G.leiste(n, {14: WEG}) for n in ('Wall',)) + ''.join(G.leiste(n, {13: 'Command_Stop', 14: WEG}) for n in ('Flakturm', 'Bunker'))
    return aus + G.leiste('Kurzwahl', {i: f'@{n}Leiste' for i, n in enumerate(('Schrottregen', 'Pluenderfahrt', 'Konvoi', 'Auferstehung'), 1)})


def build_files(ini, dateien):
    wrackteile, wracklisten = G.wracks(FAHRZEUGE)
    wissen = {'Schnellschweissen': 1, 'Pluenderfahrt': 1, 'Konvoi': 3, 'Auferstehung': 5, 'Magnetkran': 5, **{b: 0 for b in BEUTE.values()}}
    rangknoepfe, rangleisten = G.raenge(RAENGE)
    stahl = lambda s: re.sub(r'(?m)^(  Geometry = )', modul('MaxHealthUpgrade', '24', TriggeredBy=NIETEN, AddMaxHealth='60.0', ChangeType='ADD_CURRENT_HEALTH_TOO').replace('\\', r'\\') + r'\1', s)
    neu = {
        'Object': gebaeude(ini) + soldaten(ini) + stahl(fahrzeuge(ini)) + helfer() + wrackteile, 'Weapon': waffen(), 'Locomotor': fahrwerke(ini), 'FXList': wirkungen(),
        'ObjectCreationList': listen(ini) + wracklisten, 'Upgrade': aufruestungen(), 'Science': ''.join(G.wissenschaft(n, r, 'GLA') for n, r in wissen.items()), 'SpecialPower': kraefte(),
        'CommandButton': knoepfe() + rangknoepfe, 'CommandSet': leisten() + rangleisten,
        'PlayerTemplate': G.spieler(ini, 'R:205 G:110 B:40', 'Zentrale', 'Schweisser', 4, '  CollectsWrecks = Yes\n'),
    }
    return G.abgeben(neu, dateien, ini, 'Schrottbaron')
