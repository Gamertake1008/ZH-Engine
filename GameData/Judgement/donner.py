"""Donner und Blitz (China), ein ganz neuer General. Konzept: Plan/Neue-Generaele im Vault, Baukasten: general_bau.py.

Stromnetz: Masten und Kraftwerke (GridNodeUpdate). Wer blitzt, hat in Reichweite volle Kraft und lähmt Fahrzeuge (GridUserUpdate schaltet den
Waffensatz PLAYER_UPGRADE), außerhalb halben Schaden und keine Lähmung.
Modelle: scripts/models/donner, Pakete DonnerInfanterie, DonnerFahrzeuge, DonnerBauten und DonnerBauten2.
"""
import re

from general_bau import KETTE, RAD, General, bloecke, dinge, dran, ersetze, fahrwerk, fahrzeugbild, felder, fx, geschoss, hausbild, lauf, modul, ohne_block, original, saetze, setze, tor, waffe, zustaende, zweitschuss

N = 'JudgementDonner'
G = General(N, 'ChinaDonnerGeneral', 'ChinaTankGeneral', 'JDB', {
    'DonnerInfanterie': (('Funkengardist', 'Blitzspeer', 'Moench', 'Tochter', 'Blitzruf', 'Mastsprung', 'Erdung'), 256, 256),
    'DonnerFahrzeuge': (('Leitungsbauer', 'Lasttraeger', 'Mastwagen', 'Spulenpanzer', 'Gong', 'Kugelblitz', 'Wolkenfaenger', 'Trommel', 'Reiher', 'Drache'), 512, 256),
    'DonnerBauten': (('Palast', 'Kraftwerk', 'Mast', 'Kaserne', 'Spulenwerk', 'Nachschub', 'Wolkenhof', 'Trommelhalle', 'Blitzturm', 'Wolkenturm', 'Saeule', 'Isolatoren', 'Blitzschlag', 'Mastabwurf', 'Ueberspannung',
                      'Himmelssaeule'), 512, 204)}, 'JGDonnerWappen')

SPANNUNG, PORZELLAN, SEGEN = (f'Upgrade_{N}{x}' for x in ('Hochspannung', 'Porzellanpanzer', 'Drachensegen'))
GEBAEUDE = ('Palast', 'Kraftwerk', 'Mast', 'Kaserne', 'Nachschub', 'Spulenwerk', 'Wolkenhof', 'Trommelhalle', 'Blitzturm', 'Wolkenturm', 'Saeule')
FAHRZEUGE = {'Leitungsbauer': 'JDVBAU', 'Lasttraeger': 'JDVLAST', 'Mastwagen': 'JDVMAST', 'Spulenpanzer': 'JDVSPUL', 'Gong': 'JDVGONG', 'Kugelblitz': 'JDVKUGEL', 'Wolkenfaenger': 'JDVWOLK', 'Trommel': 'JDVTROMM'}
FLUGZEUGE = {'Reiher': 'JDFREIH', 'Drache': 'JDFDRACH'}
SOLDATEN = ('Funkengardist', 'Blitzspeer', 'Moench', 'Tochter')
NETZ = dict(PowerRange='260.0', LinkRange='480.0', BetterScience=G.science('Isolatoren'), BetterFactor='130%')


def im_netz(n='25'):
    return modul('GridUserUpdate', n) + modul('WeaponBonusUpgrade', '26', TriggeredBy=SPANNUNG)


def paar(*waffen, mehr=()):
    """Waffensatz außerhalb (halbe Kraft) und innerhalb des Netzes"""
    p = ('PRIMARY', 'SECONDARY')
    return saetze(('None', [*(f'Weapon = {s} {N}{w}Schwach' for s, w in zip(p, waffen)), *mehr]), ('PLAYER_UPGRADE', [*(f'Weapon = {s} {N}{w}' for s, w in zip(p, waffen)), *mehr]))


# ---------------------------------------------------------------- Fahrzeuge und Flugzeuge
def turm(platz='PRIMARY', dreh=120, *mehr):
    return modul('AIUpdateInterface', '03', 'Turret', f'  TurretTurnRate = {dreh}', '  RecenterTime = 5000', f'  ControlledWeaponSlots = {platz}', *('  ' + m for m in mehr), 'End', 'AutoAcquireEnemiesWhenIdle = Yes')


def segen(leben):
    return (modul('MaxHealthUpgrade', '27', TriggeredBy=PORZELLAN, AddMaxHealth=f'{round(leben * .2, -1):.1f}', ChangeType='ADD_CURRENT_HEALTH_TOO')
            + modul('AutoHealBehavior', '28', StartsActive='No', TriggeredBy=SEGEN, HealingAmount=3, HealingDelay=1000, StartHealingDelay=3000))


def fahrzeuge(ini):
    halle = G.braucht(['Trommelhalle'])
    m = lambda p: {p: ('MUZZLE', None)}
    aus = G.fahrzeug(ini, 'Leitungsbauer', fahrzeugbild('JDVBAU', RAD, achsen=3), 1000, 5, 260, (14.7, 6.7, 14), 'ChinaVehicleDozer', N + 'BauLoco', '', modul('DozerAIUpdate', '03', RepairHealthPercentPerSecond='2%', BoredTime=5000,
                     BoredRange=150, AutoAcquireEnemiesWhenIdle='Yes'), modul('StealthDetectorUpdate', '20', DetectionRate=500, CanDetectWhileGarrisoned='No', CanDetectWhileContained='No', ExtraRequiredKindOf='MINE') + segen(260),
                     arten='DOZER', panzer='DozerArmor', walze=2, schwer=True)
    aus += G.fahrzeug(ini, 'Lasttraeger', fahrzeugbild('JDVLAST', RAD, achsen=4, versteckt='LADUNG01', bewegung=(('', None), ('CARRYING', None))), 600, 7, 320, (18, 6.6, 13), 'ChinaVehicleSupplyTruck', 'SupplyTruckLocomotor', '',
                      modul('SupplyTruckAIUpdate', '03', MaxBoxes=4, SupplyCenterActionDelay=400, SupplyWarehouseActionDelay=1000, SupplyWarehouseScanDistance=700), segen(320), arten='HARVESTER', panzer='TruckArmor', walze=2, schwer=True)
    aus = re.sub(r'(ConditionState = CARRYING[^\n]*\n(?:(?!    End).*\n)*?)      HideSubObject = LADUNG01', r'\1      ShowSubObject = LADUNG01', aus)
    mast = (('', 'AUF', 'MANUAL', 'START_FRAME_FIRST'), ('UNPACKING', 'AUF', 'ONCE', 'START_FRAME_FIRST'), ('DEPLOYED', 'AUF', 'MANUAL', 'START_FRAME_LAST'), ('PACKING', 'ZU', 'ONCE', 'START_FRAME_FIRST'))
    aus += G.fahrzeug(ini, 'Mastwagen', fahrzeugbild('JDVMAST', RAD, achsen=3, bewegung=mast), 700, 8, 300, (15.7, 7.7, 11), 'ChinaVehicleListeningOutpost', N + 'WagenLoco', '', '',
                      modul('GridNodeUpdate', '20', IsMobile='Yes', DeployTime=1800, **{**NETZ, 'PowerRange': '210.0'}) + segen(300), panzer='TruckArmor', walze=2, sicht=200)
    aus += G.fahrzeug(ini, 'Spulenpanzer', fahrzeugbild('JDVSPUL', KETTE, {'PRIMARY': ('MUZZLE', 'BARREL')}, 'TURRET TURRETEL'), 900, 10, 440, (18, 11, 12), 'ChinaTankBattleMaster', N + 'PanzerLoco', paar('Spule'), turm(dreh=110),
                      im_netz() + segen(440), walze=2)
    schlag = (('', None), ('PREATTACK_A', 'A', 'ONCE', 'START_FRAME_FIRST'), *((z, 'A', 'ONCE', 'MAINTAIN_FRAME_ACROSS_STATES') for z in ('FIRING_A', 'BETWEEN_FIRING_SHOTS_A', 'RELOADING_A')))
    aus += G.fahrzeug(ini, 'Gong', fahrzeugbild('JDVGONG', RAD, {'PRIMARY': ('GONG', None)}, '', 2, schlag), 800, 9, 420, (15.3, 11, 18), 'ChinaTankDragon', N + 'WagenLoco', paar('Gong'), '', im_netz() + segen(420), walze=2)
    aus += G.fahrzeug(ini, 'Kugelblitz', fahrzeugbild('JDVKUGEL', RAD, m('PRIMARY'), 'TURRET TURRETEL', 4), 1300, 15, 240, (16.5, 7.5, 15), 'ChinaVehicleInfernoCannon', N + 'ArtillerieLoco', paar('Kugelblitz'), turm(dreh=60),
                      im_netz() + segen(240), arten='BOGEN', voraus=halle, panzer='TruckArmor', walze=2, sicht=200)
    aus += G.fahrzeug(ini, 'Wolkenfaenger', fahrzeugbild('JDVWOLK', KETTE, m('PRIMARY') | m('SECONDARY'), 'TURRET TURRETEL'), 850, 10, 330, (13.8, 9.8, 16), 'ChinaTankGattling', N + 'FlakLoco',
                      paar('WolkeBoden', 'WolkeLuft', mehr=['PreferredAgainst = SECONDARY AIRCRAFT']), turm('PRIMARY SECONDARY', 200), im_netz() + segen(330), walze=2, sicht=300)
    trommel = (('', None), ('PREATTACK_A', 'A', 'ONCE', 'START_FRAME_FIRST'), *((z, 'A', 'ONCE', 'MAINTAIN_FRAME_ACROSS_STATES') for z in ('FIRING_A', 'BETWEEN_FIRING_SHOTS_A', 'RELOADING_A')))
    return aus + G.fahrzeug(ini, 'Trommel', fahrzeugbild('JDVTROMM', KETTE, {'PRIMARY': ('MUZZLE', None), 'SECONDARY': ('MUZZLE', None)}, '', 0, trommel), 3800, 38, 2400, (34, 18, 30), 'ChinaTankOverlord', N + 'TrommelLoco',
                            paar('Trommel', 'TrommelSpule'), '', modul('GridNodeUpdate', '20', IsMobile='Yes', DeployTime=0, **{**NETZ, 'PowerRange': '230.0'}) + im_netz() + segen(2400), walze=3, ueber=True, sicht=220,
                            voraus=G.braucht(['Trommelhalle'], G.science('Trommel')))


def jet(ini, name, modell, preis, zeit, leben, masse, waffen, loco, voraus):
    """Nach dem Muster der MIG: Verhalten, Absturz und Landung bleiben, Modell, Waffen und Werte sind eigen"""
    s = ersetze(original(ini, 'Object', 'ChinaJetMIG'), r'^Object[ \t]+[^\n]*', f'Object {N}{name}')
    s = re.sub(r'^  (?:UpgradeCameo\d|MaxSimultaneousOfType)\s*=[^\n]*\n', '', s, flags=re.M)
    s = re.sub(r'^ +OCL(?:OnGroundDeath|InitialDeath|Secondary|HitGround)\s*=[^\n]*\n', '', s, flags=re.M)
    s = ohne_block(ohne_block(ohne_block(s, r'WeaponSet\b'), r'Prerequisites\b'), r'Behavior\s*=\s*(?:WeaponSetUpgrade|MaxHealthUpgrade)\b')
    rohr = '      WeaponLaunchBone = PRIMARY WEAPONA\n      WeaponFireFXBone = PRIMARY WEAPONA\n'
    bild = '  Draw = W3DModelDraw ModuleTag_01\n    OkToChangeModelColor = Yes\n' + ''.join(
        f'    {f"ConditionState = {b}" if b else "DefaultConditionState"}\n      Model = {modell}{e}\n{rohr}    End\n' for b, e in (('', ''), ('REALLYDAMAGED', '_D'), ('RUBBLE', '_D'))) + '  End\n'
    s = s.replace(bloecke(s, r'Draw\b')[0], bild)
    s = ersetze(s, r'^  DisplayName\b', lambda m: waffen + voraus + m[0])
    x, y, h = masse
    for f, w in (('SelectPortrait', G.symbol(name)), ('ButtonImage', G.symbol(name)), ('DisplayName', f'OBJECT:{N}{name}'), ('Side', G.seite), ('BuildCost', preis), ('BuildTime', zeit), ('CommandSet', f'{N}{name}Set'),
                 ('MaxHealth', f'{leben}.0'), ('InitialHealth', f'{leben}.0'), ('OCLFinalBlowUp', f'OCL_{N}{name}Wrack'), ('GeometryMajorRadius', f'{x:.1f}'), ('GeometryMinorRadius', f'{y:.1f}'), ('GeometryHeight', f'{h:.1f}')):
        s = setze(s, f, w)
    s = ersetze(s, r'^(  Locomotor\s*=\s*SET_NORMAL)[^\n]*', rf'\1 {loco}')
    return dran(s, modul('WeaponBonusUpgrade', '26', TriggeredBy=SPANNUNG) + segen(leben)) + '\n\n'


def flugzeuge(ini):
    return (jet(ini, 'Reiher', 'JDFREIH', 1300, 12, 190, (14, 8, 5), saetze(('None', [f'Weapon = PRIMARY {N}Reiher'])), N + 'ReiherLoco', G.braucht(['Wolkenhof']))
            + jet(ini, 'Drache', 'JDFDRACH', 2000, 22, 340, (18, 9, 6), saetze(('None', [f'Weapon = PRIMARY {N}Drache'])), N + 'DrachenLoco', G.braucht(['Wolkenhof', 'Trommelhalle'])))


# ---------------------------------------------------------------- Soldaten
def stimme(ini, von, trainiert=False):
    """Stimmen eines anderen Soldaten einsetzen (die Heldin spricht wie Schwarzer Lotus, der Mönch wie ein Mann)"""
    zeilen = ''.join(z + '\n' for z in original(ini, 'Object', von).split('\n') if re.match(r'  Voice\w+\s*=', z))
    def neu(s):
        s = re.sub(r'^  Voice\w+\s*=[^\n]*\n', '', s, flags=re.M)
        if trainiert and not re.search(r'^  IsTrainable', s, re.M):
            s = ersetze(s, r'^  DisplayName\b', lambda m: '  IsTrainable = Yes\n  ExperienceValue = 100 100 200 300\n  ExperienceRequired = 0 150 300 600\n' + m[0])
        return ersetze(s, r'^  KindOf\b', lambda m: zeilen + m[0])
    return neu


def soldaten(ini):
    netz = im_netz('30').replace('ModuleTag_26', 'ModuleTag_31')
    aus = G.soldat(ini, 'Funkengardist', 'ChinaInfantryRedguard', {'NICNSC_SKN': 'JDIGARD', 'NICNSC_F_SKN': 'JDIGARDF'}, 225, 6, 140, '', paar('Blitzstab'), netz)
    aus += G.soldat(ini, 'Blitzspeer', 'ChinaInfantryTankHunter', {'NIMSST_SKN': 'JDISPEER'}, 325, 7, 120, '', paar('Speer'), netz, ohne='SpecialAbility|SpecialAbilityUpdate', sicht=200)
    pflege = (modul('GroundingUpdate', '30', Radius=90, Delay=1000, ProtectTime=2500, GroundFX=f'FX_{N}Erdung')
              + modul('AutoHealBehavior', '31', StartsActive='Yes', HealingAmount=4, HealingDelay=1000, Radius=90, KindOf='INFANTRY'))
    aus += G.soldat(ini, 'Moench', 'ChinaInfantryBlackLotus', {'NIHERO_SKN': 'JDIMOEN'}, 450, 9, 150, '', '', pflege, ohne='SpecialAbility|SpecialAbilityUpdate|StealthDetectorUpdate', arten_weg='HERO CAN_ATTACK STEALTH_GARRISON', mehr=stimme(ini, 'ChinaInfantryOfficer'))
    sprung = netz + modul('GridSpecialPower', '32', SpecialPowerTemplate=N + 'Mastsprung', Action='LEAP', MastRange=120, LeapFX=f'FX_{N}Sprung') + modul('AutoHealBehavior', '33', StartsActive='Yes', HealingAmount=2, HealingDelay=1000, StartHealingDelay=5000)
    return aus + G.soldat(ini, 'Tochter', 'ChinaInfantryOfficer', {'NIOFCR_SKN': 'JDITOCHT'}, 1600, 20, 320, G.braucht(['Trommelhalle']), paar('Tochter', 'Blitzruf', mehr=['AutoChooseSources = SECONDARY NONE']), sprung,
                          held=True, gross=1.3, sicht=225, bild=zweitschuss, mehr=stimme(ini, 'ChinaInfantryBlackLotus', True))


# ---------------------------------------------------------------- Gebäude
def tore():
    """Die drei Hallentore des Flugplatzes sind eigene Modelle; fast zerstört fehlen sie"""
    aus = ''
    for i, (nr, tag) in enumerate(((1, '12'), (3, '13'), (4, '14'))):
        m = f'JDBWOLK_T{nr}'
        aus += f'  Draw = W3DModelDraw ModuleTag_{tag}\n    OkToChangeModelColor = Yes\n'
        for bed, art, flagge in (('', None, None), (f'DOOR_{nr}_OPENING', 'ONCE', 'START_FRAME_FIRST'), (f'DOOR_{nr}_WAITING_OPEN', 'MANUAL', 'START_FRAME_LAST'), (f'DOOR_{nr}_WAITING_TO_CLOSE', 'MANUAL', 'START_FRAME_LAST'),
                                 (f'DOOR_{nr}_CLOSING', 'ONCE_BACKWARDS', 'START_FRAME_LAST')):
            aus += zustaende(lambda b, s, sn, _: f'    ConditionState = {(bed + " " + b).strip() or "NONE"}{" RUBBLE" if s == 2 else ""}\n      Model = {"NONE" if s == 2 else m + ("_" + "D" * (s == 1) + "S" * sn if s or sn else "")}\n'
                             + (lauf(f'{m}_A.{m}_A', art, flagge) if art and s < 2 else '') + '    End\n')
        for z in ('AWAITING_CONSTRUCTION', 'SOLD', 'AWAITING_CONSTRUCTION PARTIALLY_CONSTRUCTED ACTIVELY_BEING_CONSTRUCTED'):
            aus += zustaende(lambda b, *_: f'    ConditionState = {z} {b}'.rstrip() + '\n      Model = NONE\n    End\n')
        aus += '  End\n'
    return aus


def gebaeude(ini):
    fest = 'CAPTURABLE MP_COUNT_FOR_VICTORY SCORE_CREATE'
    raus = lambda n, x0, x1, y=0: modul('DefaultProductionExitUpdate', n, UnitCreatePoint=f'X:{x0} Y:{y} Z:0', NaturalRallyPoint=f'X:{x1} Y:{y} Z:0')
    kraft = lambda n, art, name, **w: modul(art, n, SpecialPowerTemplate=N + name, **w)
    z = G.gebaeude('Palast', hausbild('JDBPAL', rauch=3), 2000, 45, 5000, (54, 49, 45), fest + ' COMMANDCENTER FS_FACTORY AUTO_RALLYPOINT',
                   modul('PreorderCreate', '20') + modul('ProductionUpdate', '06') + raus('21', -20, 66, 35) + modul('RadarUpdate', '22', RadarExtendTime=1000) + modul('RadarUpgrade', '23', TriggeredBy='Upgrade_ChinaRadar')
                   + kraft('24', 'OCLSpecialPower', 'Blitzschlag', OCL=f'OCL_{N}Blitzschlag', CreateLocation='CREATE_AT_LOCATION')
                   + kraft('25', 'OCLSpecialPower', 'Mastabwurf', OCL=f'OCL_{N}Mastabwurf', CreateLocation='CREATE_AT_EDGE_NEAR_SOURCE')
                   + kraft('26', 'GridSpecialPower', 'Ueberspannung', Action='OVERCHARGE', OverchargeTime=30000), sicht=300, panzer='StructureArmorTough', winkel=-135, breite=25)
    z += G.gebaeude('Kraftwerk', hausbild('JDBKRAFT', rauch=3, dampf=(('GLUT01', 'LiveWireSparks'),)), 1000, 10, 1000, (39, 39, 30), fest + ' FS_POWER', modul('GridNodeUpdate', '20', IsPowerPlant='Yes', **NETZ), strom=10)
    z += G.gebaeude('Mast', hausbild('JDBMAST', rauch=1), 200, 4, 600, (6, 8, 45), 'IMMUNE_TO_CAPTURE SCORE_CREATE', modul('GridNodeUpdate', '20', **NETZ), tod='Tiny', sicht=150, winkel=-45)
    z += G.gebaeude('Kaserne', hausbild('JDBKAS', rauch=3), 500, 10, 1200, (34, 30, 25), fest + ' HEAL_PAD FS_FACTORY FS_BARRACKS AUTO_RALLYPOINT',
                    modul('HealContain', '20', ContainMax=10, TimeForFullHeal=2000, AllowInsideKindOf='INFANTRY', AllowAlliesInside='Yes', AllowNeutralInside='No', AllowEnemiesInside='No')
                    + modul('ProductionUpdate', '06') + raus('21', -5, 48), tod='Small', winkel=-135, breite=20)
    z += G.gebaeude('Nachschub', hausbild('JDBNACH', rauch=3), 1500, 10, 2000, (44, 39, 28), fest + ' CASH_GENERATOR AUTO_RALLYPOINT FS_SUPPLY_CENTER',
                    modul('SupplyCenterCreate', '20') + modul('ProductionUpdate', '06') + modul('SupplyCenterProductionExitUpdate', '21', UnitCreatePoint='X:0 Y:0 Z:0', NaturalRallyPoint='X:58 Y:0 Z:0')
                    + modul('SpawnBehavior', '22', SpawnNumber=1, SpawnReplaceDelay=9999, SpawnTemplateName=N + 'Lasttraeger', OneShot='Yes', CanReclaimOrphans='No', SlavesHaveFreeWill='Yes')
                    + modul('SupplyCenterDockUpdate', '23', AllowsPassthrough='No', NumberApproachPositions=-1), voraus=G.braucht(['Kraftwerk']), tod='Small').replace('  BuildCost = 1500\n', '  BuildCost = 1500\n  RefundValue = 650\n', 1)
    z += G.gebaeude('Spulenwerk', hausbild('JDBWERK', tor(), rauch=3), 2000, 15, 2000, (49, 44, 30), fest + ' POWERED REPAIR_PAD FS_FACTORY FS_WARFACTORY AUTO_RALLYPOINT',
                    modul('ProductionUpdate', '06', NumDoorAnimations=1, DoorOpeningTime=1500, DoorWaitOpenTime=3000, DoorCloseTime=1500, ConstructionCompleteDuration=1500) + raus('21', -6, 72)
                    + modul('RepairDockUpdate', '22', TimeForFullHeal=5000, NumberApproachPositions=5), strom=-1, voraus=G.braucht(['Nachschub']), winkel=-135, breite=30)
    bahn = re.findall(r'^\s*ExtraPublicBone\s*=\s*(\S+)', original(ini, 'Object', 'ChinaAirfield'), re.M)
    hof = hausbild('JDBWOLK', rauch=3, knochen=bahn) + tore()
    z += G.gebaeude('Wolkenhof', hof, 1000, 30, 1500, (83, 76, 25), fest + ' POWERED FS_AIRFIELD FS_TECHNOLOGY',
                    modul('ParkingPlaceBehavior', '20', HealAmountPerSecond=10, NumRows=2, NumCols=2, HasRunways='Yes', ApproachHeight=50, ParkInHangars='Yes')
                    + modul('ProductionUpdate', '06', NumDoorAnimations=4, DoorOpeningTime=2000, DoorWaitOpenTime=3000, DoorCloseTime=2000, ConstructionCompleteDuration=1000), strom=-1, voraus=G.braucht(['Nachschub']))
    z += G.gebaeude('Trommelhalle', hausbild('JDBHALLE', rauch=3), 2000, 30, 1800, (45, 40, 32), fest + ' POWERED FS_TECHNOLOGY', '', strom=-1, voraus=G.braucht(['Spulenwerk']))
    wehr = 'POWERED FS_BASE_DEFENSE IMMUNE_TO_CAPTURE CAN_ATTACK ATTACK_NEEDS_LINE_OF_SIGHT SCORE_CREATE MP_COUNT_FOR_VICTORY'
    netz = im_netz() + modul('StealthDetectorUpdate', '22', DetectionRate=500, DetectionRange=200)
    m = {'PRIMARY': ('MUZZLE', None), 'SECONDARY': ('MUZZLE', None)}
    z += G.gebaeude('Blitzturm', hausbild('JDBBLITZ', waffen={'PRIMARY': ('MUZZLE', None)}, rauch=2), 1000, 14, 1100, (12, 12, 38), wehr, modul('AIUpdateInterface', '03', AutoAcquireEnemiesWhenIdle='Yes') + netz, strom=-2,
                    voraus=G.braucht(['Kaserne']), waffen=paar('Blitzturm'), sicht=350, panzer='BaseDefenseArmor', tod='Small', zylinder=True)
    z += G.gebaeude('Wolkenturm', hausbild('JDBWTURM', turm='TURRET TURRETEL', waffen=m, rauch=2), 1000, 14, 1000, (13, 13, 22), wehr, turm('PRIMARY SECONDARY', 200, 'TurretPitchRate = 180', 'AllowsPitch = Yes', 'MinPhysicalPitch = -5') + netz,
                    strom=-2, voraus=G.braucht(['Kaserne']), waffen=paar('TurmBoden', 'TurmLuft', mehr=['PreferredAgainst = SECONDARY AIRCRAFT']), sicht=400, panzer='BaseDefenseArmor', tod='Small', zylinder=True)
    bluete = (('', 'AUF', 'MANUAL', 'START_FRAME_FIRST'), ('UNPACKING', 'AUF', 'ONCE', 'START_FRAME_FIRST'), ('DEPLOYED', 'AUF', 'MANUAL', 'START_FRAME_LAST'), ('PACKING', 'ZU', 'ONCE', 'START_FRAME_FIRST'))
    saeule = modul('ParticleUplinkCannonUpdate', '22', SpecialPowerTemplate=N + 'Himmelssaeule', BeginChargeTime=5000, RaiseAntennaTime=3000, ReadyDelayTime=2000, TotalFiringTime=12000, DamagePerSecond=480, TotalDamagePulses=60,
                   WidthGrowTime=1500, BeamTravelTime=2000, DamageType='PARTICLE_BEAM', DamageRadiusScalar=3.4, RevealRange='50.0', OuterEffectBoneName='BLATT', OuterEffectNumBones=8, ConnectorBoneName='MUZZLE', FireBoneName='MUZZLE',
                   OuterNodesLightFlareParticleSystem=N + 'OuterNodeLightFlare', OuterNodesMediumFlareParticleSystem=N + 'OuterNodeMediumFlare',
                   OuterNodesIntenseFlareParticleSystem=N + 'OuterNodeIntenseFlare', LaserBaseLightFlareParticleSystemName=N + 'LaserBaseReadyToFire', ParticleBeamLaserName=N + 'Saeulenlicht',
                   GroundHitFX=f'FX_{N}SaeuleBoden', BeamLaunchFX=f'FX_{N}SaeuleStart', DelayBetweenLaunchFX=170, LensFlare='0.0', TotalScorchMarks=24, ScorchMarkScalar=2.4, SwathOfDeathDistance='200.0', SwathOfDeathAmplitude='50.0', ManualDrivingSpeed=22,
                   ManualFastDrivingSpeed=44, DoubleClickToFastDriveDelay=500, PoweringUpSoundLoop='ParticleUplinkCannon_PowerupSoundLoop', UnpackToIdleSoundLoop='ParticleUplinkCannon_UnpackToIdleSoundLoop',
                   FiringToPackSoundLoop='ParticleUplinkCannon_FiringToPackSoundLoop', GroundAnnihilationSoundLoop='ParticleUplinkCannon_GroundAnnihilationSoundLoop', DamagePulseRemnantObjectName=N + 'Saeulenblitz')
    return z + G.gebaeude('Saeule', hausbild('JDBSAEUL', bluete, rauch=3, knochen=[*(f'BLATT0{i}' for i in range(1, 9)), 'MUZZLE']), 5000, 60, 4000, (53, 53, 70), fest + ' POWERED FS_SUPERWEAPON FS_TECHNOLOGY',
                          modul('SpecialPowerCreate', '20') + kraft('21', 'SpecialAbility', 'Himmelssaeule', UpdateModuleStartsAttack='Yes') + saeule, strom=-10, voraus=G.braucht(['Trommelhalle']),
                          menge='  MaxSimultaneousOfType = DeterminedBySuperweaponRestriction\n  MaxSimultaneousLinkKey = Superweapon\n', sicht=250, panzer='StructureArmorTough').replace('  EditorSorting', '  ShroudRevealToAllRange = 60\n  EditorSorting', 1)


# ---------------------------------------------------------------- Helfer
def helfer(ini):
    funke = lambda name, w: modul('FireWeaponUpdate', '20', Weapon=w)
    kugel = lambda name, stoss: geschoss(name, 'JDVBALL', modul('MissileAIUpdate', '05', TryToFollowTarget='No', FuelLifetime=9000, InitialVelocity=70, IgnitionDelay=0, DistanceToTravelBeforeTurning=5) + f'  Locomotor = SET_NORMAL {N}KugelLoco\n'
                                         + modul('FireWeaponUpdate', '06', Weapon=stoss), 'LiveWireSparks', arten='PROJECTILE')
    aus = kugel(N + 'Kugel', N + 'Kugelfunken') + kugel(N + 'KugelSchwach', N + 'KugelfunkenSchwach')
    aus += geschoss(N + 'SpeerGeschoss', 'JDVSPEER', modul('MissileAIUpdate', '05', TryToFollowTarget='Yes', FuelLifetime=2500, InitialVelocity=220, IgnitionDelay=0, DistanceToTravelBeforeTurning=5)
                    + '  Locomotor = SET_NORMAL TunnelDefenderMissileLocomotor\n', 'BlueSparks', arten='PROJECTILE')
    aus += dinge(N + 'Saeulenblitz', funke('', N + 'Saeulenblitz') + modul('DeletionUpdate', '21', MinLifetime=400, MaxLifetime=400))
    # Blitzschlag: jeder Punkt wartet eine zufällige Zeit und schlägt dann einmal ein
    aus += (f'Object {N}Einschlagpunkt\n  EditorSorting = SYSTEM\n  KindOf = NO_COLLIDE UNATTACKABLE IMMOBILE\n  Body = ActiveBody ModuleTag_02\n    MaxHealth = 1.0\n    InitialHealth = 1.0\n  End\n' + modul('DestroyDie', '03')
            + modul('LifetimeUpdate', '04', MinLifetime=200, MaxLifetime=2600) + modul('FireWeaponWhenDeadBehavior', '05', DeathWeapon=N + 'Blitzschlag', StartsActive='Yes')
            + '  Geometry = CYLINDER\n  GeometryMajorRadius = 2.0\n  GeometryMinorRadius = 2.0\n  GeometryHeight = 2.0\n  GeometryIsSmall = Yes\nEnd\n\n')
    licht = ersetze(original(ini, 'Object', 'ParticleUplinkCannon_OrbitalLaser'), r'^Object[ \t]+\S+', f'Object {N}Saeulenlicht')
    for f, w in (('NumBeams', 3), ('InnerBeamWidth', 0.4), ('OuterBeamWidth', '5.0'), ('InnerColor', 'R:110 G:150 B:220 A:90'), ('OuterColor', 'R:30 G:60 B:140 A:40')):
        licht = setze(licht, f, w)
    return aus + licht + '\n\n'


# ---------------------------------------------------------------- Waffen, Fahrwerke, Wirkungen
ALLE = 'ALLIES ENEMIES NEUTRALS'      # Geschosse gelten beim Einschlag als Schuss auf eine Stelle: ohne ALLIES tun sie erzwungen angegriffenen eigenen Zielen nichts


def waffen():
    plus = dict(WeaponBonus='PLAYER_UPGRADE DAMAGE 125%')
    luft = dict(AntiAirborneVehicle='Yes', AntiAirborneInfantry='Yes', AntiGround='No')
    aus = ''
    def beide(name, schaden, weite, art, tod='NORMAL', lad=0, zeit=3000, ohne=(), **w):
        """im Netz und außerhalb: dort halber Schaden, keine Lähmung"""
        nonlocal aus
        w = {**plus, **w}
        aus += waffe(N + name, schaden, weite, art, tod, **w, **(dict(ShockCharge=lad, ShockTime=zeit) if lad else {}))
        schwach = {k: (f'{float(v) / 2:.1f}' if k == 'SecondaryDamage' else v + 'Schwach' if k in ohne else v) for k, v in w.items()}
        aus += waffe(N + name + 'Schwach', schaden / 2, weite, art, tod, **schwach)
    blitz = lambda art='', ton='PaladinPointDefenseLaserPulse': dict(FireFX=f'FX_{N}Blitz{art}', FireSound=ton)
    beide('Blitzstab', 22, 120, 'SMALL_ARMS', takt=600, lad=8, **blitz('Klein'))
    beide('Speer', 80, 185, 'INFANTRY_MISSILE', 'EXPLODED', radius=5, takt=2200, lad=30, AntiAirborneVehicle='Yes', AntiAirborneInfantry='Yes', WeaponSpeed=600, ProjectileObject=N + 'SpeerGeschoss', ProjectileDetonationFX=f'FX_{N}Einschlag',
          ProjectileCollidesWith='STRUCTURES', RadiusDamageAffects=ALLE, FireSound='TankHunterWeapon')
    beide('Tochter', 52, 170, 'SMALL_ARMS', takt=450, lad=13, **blitz('Klein'))
    beide('Blitzruf', 600, 260, 'EXPLOSION', radius=22, takt=14000, lad=100, zeit=5000, FireFX=f'FX_{N}VomHimmel', RadiusDamageAffects='ENEMIES NEUTRALS')
    beide('Spule', 100, 160, 'ARMOR_PIERCING', takt=1700, lad=40, WeaponRecoil=3, **blitz('', 'LaserCrusaderWeapon'))
    beide('Gong', 115, 95, 'SMALL_ARMS', 'SPLATTED', radius=42, takt=2300, lad=22, PreAttackDelay=467, PreAttackType='PER_SHOT', FireFX=f'FX_{N}Gong', RadiusDamageAffects='ENEMIES NEUTRALS', ShockWaveAmount='22.0', ShockWaveRadius='45.0',
          ShockWaveTaperOff='0.5')
    beide('Kugelblitz', 280, 320, 'EXPLOSION', 'BURNED', radius=35, takt=6000, lad=60, zeit=4000, ohne=('ProjectileObject',), MinimumAttackRange='70.0', WeaponSpeed=70, ProjectileObject=N + 'Kugel', ProjectileDetonationFX=f'FX_{N}Kugelknall',
          SecondaryDamage='120.0', SecondaryDamageRadius='60.0', FireSound='EMPPulseWhoosh', RadiusDamageAffects=ALLE, ProjectileCollidesWith='STRUCTURES')
    beide('Kugelfunken', 32, 1000, 'EXPLOSION', radius=45, takt=400, lad=8, FireFX=f'FX_{N}Funken', RadiusDamageAffects='ENEMIES NEUTRALS')
    beide('WolkeBoden', 19, 150, 'SMALL_ARMS', takt=250, lad=4, **blitz('Klein'))
    beide('WolkeLuft', 38, 400, 'SMALL_ARMS', takt=350, **luft, **blitz('Klein', 'AvengerAirLaserWeapon'))
    beide('Trommel', 210, 130, 'EXPLOSION', radius=150, takt=3400, lad=60, zeit=3000, PreAttackDelay=533, PreAttackType='PER_SHOT', DamageDealtAtSelfPosition='Yes', FireFX=f'FX_{N}Trommel', RadiusDamageAffects='ENEMIES NEUTRALS')
    beide('TrommelSpule', 140, 220, 'ARMOR_PIERCING', takt=1300, lad=32, **blitz('', 'LaserCrusaderWeapon'))
    beide('Blitzturm', 155, 210, 'ARMOR_PIERCING', takt=1700, lad=45, **blitz('', 'LaserCrusaderWeapon'))
    beide('TurmBoden', 27, 170, 'SMALL_ARMS', takt=250, lad=5, **blitz('Klein'))
    beide('TurmLuft', 56, 450, 'SMALL_ARMS', takt=350, **luft, **blitz('Klein', 'AvengerAirLaserWeapon'))
    # Flugzeuge laden im Wolkenhof und tragen ihren Strom bei sich
    aus += waffe(N + 'Reiher', 80, 280, 'JET_MISSILES', takt=250, magazin=6, laden=7000, AutoReloadsClip='RETURN_TO_BASE', AntiAirborneVehicle='Yes', AntiAirborneInfantry='Yes', ShockCharge=22, ShockTime=3000, ShowsAmmoPips='Yes',
                 AcceptableAimDelta=30, **blitz(), **plus)
    aus += waffe(N + 'Drache', 135, 120, 'EXPLOSION', 'BURNED', 32, 120, 10, 12000, AutoReloadsClip='RETURN_TO_BASE', SecondaryDamage='60.0', SecondaryDamageRadius='55.0', RadiusDamageAffects=ALLE, ScatterRadius='38.0', ShockCharge=20, ShockTime=4000, ShowsAmmoPips='Yes',
                 AcceptableAimDelta=40, FireFX=f'FX_{N}Drachenspur', **plus)
    aus += waffe(N + 'Blitzschlag', 360, 1000, 'EXPLOSION', 'BURNED', 22, SecondaryDamage='120.0', SecondaryDamageRadius='45.0', ShockCharge=70, ShockTime=6000, FireFX=f'FX_{N}VomHimmel')
    return aus + waffe(N + 'Saeulenblitz', 25, 1000, 'PARTICLE_BEAM', 'BURNED', 70, 1000, ShockCharge=25, ShockTime=5000, FireFX=f'FX_{N}Saeule')


def fahrwerke(ini):
    aus = (fahrwerk(ini, 'ChinaVehicleDozerLocomotor', N + 'BauLoco', 32, 90) + fahrwerk(ini, 'BattleMasterLocomotor', N + 'PanzerLoco', 28, 150) + fahrwerk(ini, 'SupplyTruckLocomotor', N + 'WagenLoco', 38, 90)
           + fahrwerk(ini, 'SupplyTruckLocomotor', N + 'ArtillerieLoco', 26, 60) + fahrwerk(ini, 'GattlingTankLocomotor', N + 'FlakLoco', 40, 150) + fahrwerk(ini, 'OverlordLocomotor', N + 'TrommelLoco', 20, 45)
           + fahrwerk(ini, 'MIGLocomotor', N + 'ReiherLoco', 170, 130) + fahrwerk(ini, 'MIGLocomotor', N + 'DrachenLoco', 120, 80))
    kugel = ersetze(original(ini, 'Locomotor', 'RocketBuggyMissileLocomotor'), r'^Locomotor[ \t]+\S+', f'Locomotor {N}KugelLoco')
    for f, w in (('Speed', 70), ('MinSpeed', 60), ('Acceleration', 200)):
        kugel = setze(kugel, f, w)
    return aus + kugel + '\n\n'


GLIMMER = {'OuterNodeLightFlare': .3, 'OuterNodeMediumFlare': .3, 'OuterNodeIntenseFlare': .3, 'LaserBaseReadyToFire': .3}


def teilchen(ini):
    """Die Lichter des Partikelstrahls, aber blau und so dunkel, dass sie nicht blenden"""
    aus = ''
    for name, hell in GLIMMER.items():
        s = ersetze(original(ini, 'ParticleSystem', 'ParticleUplinkCannon_' + name), r'^ParticleSystem[ \t]+\S+', f'ParticleSystem {N}{name}')
        aus += setze(s, 'Color1', f'R:{round(130 * hell)} G:{round(180 * hell)} B:{round(255 * hell)} 0') + '\n\n'
    return aus


def wirkungen():
    p = lambda name, z=0, **w: ('ParticleSystem', dict(Name=name, Offset=f'X:0 Y:0 Z:{z}', **w))
    ton = lambda name: ('Sound', dict(Name=name))
    b = lambda breite, zweige, dauer, **w: ('Lightning', dict(Color='R:80 G:135 B:240', Width=breite, Branches=zweige, Lifetime=dauer, **w))
    ring = p('EMPRing', 3)
    return (fx(f'FX_{N}Blitz', b(2.2, 2, 230)) + fx(f'FX_{N}BlitzKlein', b(1.1, 1, 150)) + fx(f'FX_{N}Einschlag', p('BlueSparks', 4), p('EMPSparks', 4), ton('LiveWireSparks'))
            + fx(f'FX_{N}VomHimmel', b(5.0, 5, 450, SkyHeight=420), p('EMPSparks', 3), p('MortarDust', 1), ton('ThunderStrikesStereo'), ('ViewShake', dict(Type='SUBTLE')))
            + fx(f'FX_{N}Gong', p('MortarDust', 1), ring, ton('Amb_UrbanCemetaryBell')) + fx(f'FX_{N}Kugelknall', b(2.4, 3, 350, SkyHeight=60, Spread=35, Count=5), p('EMPSparks', 5), ton('EMPPulseWhoosh'))
            + fx(f'FX_{N}Funken', b(1.0, 2, 200, SkyHeight=25, Spread=28, Count=2)) + fx(f'FX_{N}Trommel', b(4.0, 4, 420, SkyHeight=420, Spread=130, Count=7), ton('ThunderStrikesStereo'), ('ViewShake', dict(Type='SUBTLE')))
            + fx(f'FX_{N}Drachenspur', b(3.4, 4, 350, SkyHeight=110, Spread=12, Count=2), p('EMPSparks', 3), p('MortarDust', 1), ton('LiveWireSparks')) + fx(f'FX_{N}Erdung', p('BlueSparks', 6))
            + fx(f'FX_{N}Sprung', b(3.0, 3, 400), p('EMPSparks', 6), ton('EMPPulseWhoosh')) + fx(f'FX_{N}SaeuleStart', b(4.0, 3, 220, SkyHeight=420, Spread=14, Count=2))
            + fx(f'FX_{N}Saeule', b(6.0, 5, 260, SkyHeight=440, Spread=16, Count=3), b(2.0, 3, 220, SkyHeight=120, Spread=60, Count=3)) + fx(f'FX_{N}SaeuleBoden', p('MortarDust', 1)))


def listen(ini):
    aus = f'ObjectCreationList OCL_{N}Blitzschlag\n' + ''.join(f'  CreateObject\n    ObjectNames = {N}Einschlagpunkt\n    Offset = X:{x} Y:{y} Z:0\n    Count = 1\n    Disposition = ON_GROUND_ALIGNED\n  End\n'
                                                             for x, y in ((0, 0), (32, 14), (-28, 22), (12, -36), (-34, -20), (48, -26), (-8, 50), (-56, 6))) + 'End\n\n'
    pad = original(ini, 'ObjectCreationList', 'OCL_TnkGen_ReinforcementPadCHIVehicle')
    for name, last in (('Verstaerkung', 'Spulenpanzer 1'), ('Mastabwurf', 'Mastwagen 2')):
        s = ersetze(pad, r'^ObjectCreationList[ \t]+\S+', f'ObjectCreationList OCL_{N}{name}')
        aus += ersetze(s, r'^(\s*Payload\s*=\s*)[^\n]*', rf'\g<1>{N}{last}') + '\n\n'
    return aus


# ---------------------------------------------------------------- Fähigkeiten, Knöpfe
def kraefte():
    teilt = dict(SharedSyncedTimer='Yes', ShortcutPower='Yes', AcademyClassify='ACT_SUPERPOWER')
    w = lambda n: {'RequiredScience': G.science(n)}
    aus = G.kraft('Mastsprung', 'SPECIAL_GRID_LEAP', 20000, RadiusCursorRadius=60) + G.kraft('Blitzschlag', 'SPECIAL_THUNDERBOLT', 180000, RadiusCursorRadius=75, **w('Blitzschlag'), **teilt)
    aus += G.kraft('Mastabwurf', 'SPECIAL_MAST_DROP', 240000, RadiusCursorRadius=60, **w('Mastabwurf'), **teilt) + G.kraft('Ueberspannung', 'SPECIAL_GRID_OVERCHARGE', 300000, **w('Ueberspannung'), **teilt)
    return aus + G.kraft('Himmelssaeule', 'SPECIAL_SKY_PILLAR', 270000, PublicTimer='Yes', RadiusCursorRadius=70, ViewObjectDuration=30000, ViewObjectRange=250, ShortcutPower='Yes', AcademyClassify='ACT_SUPERPOWER')


RAENGE = {'Rank1': {1: ('Isolatoren', 'Isolatoren'), 2: ('Blitzschlag', 'Blitzschlag')}, 'Rank3': {1: ('Mastabwurf', 'Mastabwurf')}, 'Rank8': {1: ('Ueberspannung', 'Ueberspannung'), 2: ('Trommel', 'Trommel')}}
AUFRUESTUNGEN = (('Hochspannung', SPANNUNG, 2000, 45, 'Spulenpanzer'), ('Porzellanpanzer', PORZELLAN, 2000, 45, 'Isolatoren'), ('Drachensegen', SEGEN, 1500, 40, 'Drache'))
KAMPF = {11: 'Command_AttackMove', 13: 'Command_Guard', 14: 'Command_Stop'}
SAMMEL, WEG = 'Command_SetRallyPoint', 'Command_Sell'


def knoepfe():
    aus = G.bauknoepfe([*SOLDATEN, *FAHRZEUGE, *FLUGZEUGE], GEBAEUDE)
    aus += ''.join(G.knopf(n, 'PLAYER_UPGRADE', b, 'UPGRADE', Upgrade=u) for n, u, _, _, b in AUFRUESTUNGEN)
    aus += G.kraftknopf('Mastsprung', N + 'Mastsprung', 'Mastsprung', 'FRIENDLY_SPECIALPOWER') + G.kraftknopf('Blitzschlag', N + 'Blitzschlag', 'Blitzschlag', 'OFFENSIVE_SPECIALPOWER', G.science('Blitzschlag'), True)
    aus += G.kraftknopf('Mastabwurf', N + 'Mastabwurf', 'Mastabwurf', 'PARADROP', G.science('Mastabwurf'), True) + G.kraftknopf('Ueberspannung', N + 'Ueberspannung', 'Ueberspannung', None, G.science('Ueberspannung'), True)
    aus += G.kraftknopf('Himmelssaeule', N + 'Himmelssaeule', 'Himmelssaeule', 'OFFENSIVE_SPECIALPOWER', leiste=True, optionen='CAN_USE_WAYPOINTS')
    return aus + G.knopf('Blitzruf', 'FIRE_WEAPON', 'Blitzruf', WeaponSlot='SECONDARY', Options='NEED_TARGET_ENEMY_OBJECT CONTEXTMODE_COMMAND', CursorName='AttackObj', InvalidCursorName='GenericInvalid')


def leisten():
    aus = G.leiste('Leitungsbauer', {**{i: '@' + g for i, g in enumerate(GEBAEUDE, 1)}, 13: 'Command_DisarmMinesAtPosition', 14: 'Command_Stop'})
    aus += G.leiste('Funkengardist', {1: 'Command_ChinaInfantryRedGuardCaptureBuilding', **KAMPF}) + G.leiste('Blitzspeer', KAMPF) + G.leiste('Moench', {13: 'Command_Guard', 14: 'Command_Stop'})
    aus += G.leiste('Tochter', {1: '@Blitzruf', 2: '@Mastsprung', **KAMPF}) + ''.join(G.leiste(n, KAMPF) for n in ('Spulenpanzer', 'Gong', 'Kugelblitz', 'Wolkenfaenger', 'Trommel', 'Reiher', 'Drache'))
    aus += ''.join(G.leiste(n, {14: 'Command_Stop'}) for n in ('Lasttraeger', 'Mastwagen'))
    aus += G.leiste('Palast', {1: '@Leitungsbauer', 3: 'Command_UpgradeChinaRadar', 4: '@Blitzschlag', 5: '@Mastabwurf', 6: '@Ueberspannung', 13: SAMMEL, 14: WEG}) + G.leiste('Nachschub', {1: '@Lasttraeger', 13: SAMMEL, 14: WEG})
    aus += G.leiste('Kaserne', {**{i: '@' + n for i, n in enumerate(SOLDATEN, 1)}, 11: 'Command_UpgradeChinaRedguardCaptureBuilding', 13: SAMMEL, 14: WEG})
    aus += G.leiste('Spulenwerk', {**{i: '@' + n for i, n in enumerate([n for n in FAHRZEUGE if n not in ('Leitungsbauer', 'Lasttraeger')], 1)}, 7: '@Leitungsbauer', 13: SAMMEL, 14: WEG})
    aus += G.leiste('Wolkenhof', {1: '@Reiher', 2: '@Drache', 13: SAMMEL, 14: WEG}) + G.leiste('Trommelhalle', {**{i: '@' + a[0] for i, a in enumerate(AUFRUESTUNGEN, 1)}, 14: WEG}) + G.leiste('Saeule', {1: '@Himmelssaeule', 14: WEG})
    aus += ''.join(G.leiste(n, {14: WEG}) for n in ('Kraftwerk', 'Mast')) + ''.join(G.leiste(n, {13: 'Command_Stop', 14: WEG}) for n in ('Blitzturm', 'Wolkenturm'))
    return aus + G.leiste('Kurzwahl', {i: f'@{n}Leiste' for i, n in enumerate(('Himmelssaeule', 'Blitzschlag', 'Mastabwurf', 'Ueberspannung'), 1)})


def build_files(ini, dateien):
    wrackteile, wracklisten = G.wracks({**FAHRZEUGE, **FLUGZEUGE})
    wissen = {'Isolatoren': 1, 'Blitzschlag': 1, 'Mastabwurf': 3, 'Ueberspannung': 5, 'Trommel': 5}
    rangknoepfe, rangleisten = G.raenge(RAENGE)
    neu = {
        'Object': gebaeude(ini) + soldaten(ini) + fahrzeuge(ini) + flugzeuge(ini) + helfer(ini) + wrackteile, 'Weapon': waffen(), 'Locomotor': fahrwerke(ini), 'FXList': wirkungen(), 'ParticleSystem': teilchen(ini), 'ObjectCreationList': listen(ini) + wracklisten,
        'Upgrade': ''.join(felder('Upgrade', u, DisplayName=f'UPGRADE:{N}{n}', Type='PLAYER', BuildTime=f'{z}.0', BuildCost=p, ButtonImage=G.symbol(b)) for n, u, p, z, b in AUFRUESTUNGEN),
        'Science': ''.join(G.wissenschaft(n, r, 'CHINA') for n, r in wissen.items()), 'SpecialPower': kraefte(), 'CommandButton': knoepfe() + rangknoepfe, 'CommandSet': leisten() + rangleisten,
        'PlayerTemplate': G.spieler(ini, 'R:70 G:130 B:235', 'Palast', 'Leitungsbauer', 4),
    }
    return G.abgeben(neu, dateien, ini, 'Donner')
