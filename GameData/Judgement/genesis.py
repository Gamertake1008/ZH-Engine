"""Genesis: Fraktion mit Urzeitbestien. Konzept: Plan/Genesis im Vault, Baukasten für den Rest: general_bau.py, Modelle: scripts/models/genesis.

Noch im Bau: steht nicht in NEUE_GENERAELE (judgement_big.py), wird also nicht verteilt.
"""
import importlib.util
import os
import re

from general_bau import BAU, General, bloecke, dinge, ersetze, fahrwerk, felder, fx, geschoss, hausbild, modul, original, saetze, waffe

N = 'JudgementGenesis'
GEBAEUDE = ('Hauptlabor', 'Bioreaktor', 'Futterlager', 'Wachhaus', 'Brutstation', 'Grossgehege', 'Voliere', 'Umbauhalle', 'Kettenbestie', 'Wachturm', 'Elektrozaun', 'Urschacht')
EINHEITEN = ('Reisser', 'Tyrann', 'Rammhorn', 'Bollwerk', 'Stachelwerfer', 'Saeurespucker', 'Hochwacht', 'Sturmschwinge', 'Waerter', 'Betaeuber', 'Packtier', 'Behemoth')
SYMBOLE = (*EINHEITEN, *GEBAEUDE, 'Rudelruf', 'Abrichtung', 'Wachstumsschub', 'Schwarm', 'Ausbruch', 'Panzerplatten', 'Stahlkrallen', 'Schnellwuchs')       # Reihenfolge im Blatt GenesisSYMB, acht je Reihe
G = General(N, 'Genesis', 'AmericaSuperWeaponGeneral', 'JGN', {'Genesis': (SYMBOLE, 1024, 256)}, 'JGGenesisWappen')
PLATTEN, KRALLEN, WUCHS = (f'Upgrade_{N}{u}' for u in ('Panzerplatten', 'Stahlkrallen', 'Schnellwuchs'))

# Modell, Weg je Laufrunde (WEG in der Modelldatei)
BESTIEN = {'Reisser': ('JGNREI', 22.4), 'Tyrann': ('JGNTYR', 31.3), 'Rammhorn': ('JGNRAM', 18.5), 'Bollwerk': ('JGNBOL', 12.3), 'Stachelwerfer': ('JGNSTA', 13.0), 'Saeurespucker': ('JGNSPU', 13.3), 'Hochwacht': ('JGNLAN', 26.4), 'Sturmschwinge': ('JGNFLU', 60),
           'Packtier': ('JGNPAC', 17.5), 'Behemoth': ('JGNBEH', 44)}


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

# Kürzel der Stimme in scripts/models/genesis/laute.py
STIMMEN = {'Reisser': 'rei', 'Tyrann': 'tyr', 'Rammhorn': 'ram', 'Bollwerk': 'bol', 'Stachelwerfer': 'sta', 'Saeurespucker': 'spu', 'Hochwacht': 'lan', 'Sturmschwinge': 'flu', 'Packtier': 'pac', 'Behemoth': 'beh'}


def bestie(name, preis, zeit, leben, masse, loco, waffen, module='', sicht=175, panzer='HumanArmor', walze=0, platz=1, erfahrung=20, sinken=5000, bild={}, ki='', arten='INFANTRY', kopf={}, fliegt=False, voraus='', umbau=True):
    """masse: (Umkreis, Höhe)"""
    modell, weg = BESTIEN[name]
    s = G.kopf(name, bild if isinstance(bild, str) else bestienbild(modell, weg, **bild, fliegt=fliegt), preis, zeit, sicht, voraus, **kopf)
    s += f'  EditorSorting = INFANTRY\n  TransportSlotCount = {platz}\n  ShroudClearingRange = 300\n{waffen}'
    s += f'  ArmorSet\n    Conditions = None\n    Armor = {panzer}\n    DamageFX = InfantryDamageFX\n  End\n  CrushableLevel = {walze}\n' + (f'  CrusherLevel = {walze - 1}\n' if walze > 1 else '')
    s += f'  IsTrainable = Yes\n  ExperienceValue = {erfahrung} {erfahrung} {erfahrung * 2} {erfahrung * 3}\n  ExperienceRequired = 0 {erfahrung * 2} {erfahrung * 4} {erfahrung * 8}\n'
    s += ''.join(f'  Voice{f} = {N}{name}{w}\n' for f, w in (('Select', 'Auswahl'), ('Move', 'Befehl'), ('Guard', 'Befehl'), ('Attack', 'Angriff'), ('Created', 'Auswahl')))
    s += '  RadarPriority = UNIT\n  KindOf = PRELOAD SELECTABLE CAN_ATTACK ATTACK_NEEDS_LINE_OF_SIGHT CAN_CAST_REFLECTIONS SCORE ' + arten + '\n'
    s += f'  Body = ActiveBody ModuleTag_02\n    MaxHealth = {leben}.0\n    InitialHealth = {leben}.0\n  End\n'
    s += (ki or modul('AIUpdateInterface', '03', AutoAcquireEnemiesWhenIdle='Yes')) + f'  Locomotor = SET_NORMAL {loco}\n' + modul('PhysicsBehavior', '04', Mass='10.0')
    if not walze and not fliegt:
        s += modul('SquishCollide', '05')                              # wird ohne Blick auf CrushableLevel ueberfahren, darum nur die Kleinen
    if fliegt:                                                      # stuerzt trudelnd ab, unten liegt dann die Leiche
        s += modul('HelicopterSlowDeathBehavior', '06', DestructionDelay=99999999, SpiralOrbitTurnRate='50.0', SpiralOrbitForwardSpeed='50.0', SpiralOrbitForwardSpeedDamping='.99', MaxBraking=100, MinSelfSpin=60, MaxSelfSpin=120,
                   SelfSpinUpdateDelay=100, SelfSpinUpdateAmount=10, FallHowFast='45.0%', MinBladeFlyOffDelay=99999, MaxBladeFlyOffDelay=99999, FXHitGround=f'FX_{N}Aufprall', DelayFromGroundToFinalDeath=0, FinalRubbleObject=f'{N}{name}Leiche', FX=f'INITIAL FX_{N}{name}Tod')
    else:
        s += modul('SlowDeathBehavior', '06', DeathTypes='ALL', SinkDelay=sinken, SinkRate=0.6, DestructionDelay=sinken + 6000, FX=f'INITIAL FX_{N}{name}Tod')
    s += modul('PoisonedBehavior', '07', PoisonDamageInterval=100, PoisonDuration=3000) + module
    if umbau:
        s += (modul('MaxHealthUpgrade', '20', TriggeredBy=PLATTEN, AddMaxHealth=f'{round(leben * .25, -1):.1f}', ChangeType='ADD_CURRENT_HEALTH_TOO') + modul('WeaponBonusUpgrade', '21', TriggeredBy=KRALLEN)
              + modul('AutoHealBehavior', '22', StartsActive='No', TriggeredBy=WUCHS, HealingAmount=max(3, leben // 60), HealingDelay=1000, StartHealingDelay=2500)
              # frisst besiegte Soldaten, wird mit jedem Rang groesser; das Alphatier bruellt (eigenes Modul der Engine)
              + modul('BeastGrowthUpdate', '25', GrowthPerLevel='9%', HealPerSoldier=f'{40 if leben < 300 else 20 if leben < 1000 else 10}%', EatFX=f'FX_{N}Fressen',
                      **({} if fliegt or not waffen else dict(RoarRadius=220, RoarDelay=16000, RoarDuration=7000, FleeDistance=110, RoarFX=f'FX_{N}{name}Bruellen'))))
    r, h = masse
    return s + (f'  Geometry = CYLINDER\n  GeometryMajorRadius = {r:.1f}\n  GeometryMinorRadius = {r:.1f}\n  GeometryHeight = {h:.1f}\n  GeometryIsSmall = {"Yes" if r < 12 else "No"}\n'
                f'  Shadow = SHADOW_DECAL\n  ShadowSizeX = {r * 3:.0f}\n  ShadowSizeY = {r * 2:.0f}\n  ShadowTexture = ShadowI\n  BuildCompletion = APPEARS_AT_RALLY_POINT\nEnd\n\n')


def objekte(ini):
    s = lambda *w: saetze(('None', w))
    aus = bestie('Reisser', 200, 6, 160, (9, 13), N + 'ReisserLoco', s(f'Weapon = PRIMARY {N}Biss'), sicht=200, module=modul('AutoHealBehavior', '08', StartsActive='Yes', HealingAmount=2, HealingDelay=1000, StartHealingDelay=6000))
    heilt = lambda n: modul('AutoHealBehavior', '08', StartsActive='Yes', HealingAmount=n, HealingDelay=1000, StartHealingDelay=8000)
    abgerichtet = modul('VeterancyGainCreate', '23', StartingLevel='VETERAN', ScienceRequired=G.science('Abrichtung'))
    aus += bestie('Rammhorn', 1100, 13, 840, (17, 19), N + 'RammhornLoco', s(f'Weapon = PRIMARY {N}Rammstoss'), sicht=200, panzer=N + 'Panzerhaut', walze=2, platz=4, erfahrung=100, sinken=7000, arten='VEHICLE', module=heilt(5) + abgerichtet)
    aus += bestie('Bollwerk', 1400, 16, 1400, (17, 15), N + 'BollwerkLoco', s(f'Weapon = PRIMARY {N}Keulenschlag'), sicht=180, panzer=N + 'Panzerhaut', walze=2, platz=4, erfahrung=120, sinken=7000, arten='VEHICLE', module=heilt(8) + abgerichtet)
    umbauhalle = G.braucht(['Umbauhalle'])
    gross = dict(panzer=N + 'Panzerhaut', walze=2, erfahrung=100, sinken=7000, arten='VEHICLE')
    flak = modul('AIUpdateInterface', '03', 'Turret', '  TurretTurnRate = 200', '  TurretPitchRate = 160', '  AllowsPitch = Yes', '  MinPhysicalPitch = -8', '  RecenterTime = 4000', '  ControlledWeaponSlots = PRIMARY SECONDARY', 'End', 'AutoAcquireEnemiesWhenIdle = Yes')
    aus += bestie('Stachelwerfer', 900, 11, 520, (15, 20), N + 'StachelLoco', s(f'Weapon = PRIMARY {N}StachelBoden', f'Weapon = SECONDARY {N}StachelLuft', 'PreferredAgainst = SECONDARY AIRCRAFT'), sicht=320, platz=3, module=heilt(4), ki=flak,
                  bild=dict(biss='C', kopf=('Turret = TURM', 'TurretPitch = ROHR', *(f'{w} = {q} MUZZLE' for q in ('PRIMARY', 'SECONDARY') for w in ('WeaponFireFXBone', 'WeaponLaunchBone')))), **gross)
    aus += bestie('Saeurespucker', 1200, 14, 420, (15, 14), N + 'SpuckerLoco', s(f'Weapon = PRIMARY {N}Saeure'), sicht=200, platz=3, module=heilt(4), bild=dict(kopf=('WeaponFireFXBone = PRIMARY MUZZLE', 'WeaponLaunchBone = PRIMARY MUZZLE')), **gross)
    korb = modul('TransportContain', '09', PassengersAllowedToFire='Yes', Slots=6, HealthPercentToRestore=0, DamagePercentToUnits='30%', AllowInsideKindOf='INFANTRY', ForbidInsideKindOf='AIRCRAFT HUGE_VEHICLE', AllowAlliesInside='Yes', AllowNeutralInside='No', AllowEnemiesInside='No',
                 ExitDelay=250, NumberOfExitPaths=1, GoAggressiveOnExit='Yes', EnterSound='GarrisonEnter', ExitSound='GarrisonExit')
    aus += bestie('Hochwacht', 1400, 16, 1400, (25, 52), N + 'HochwachtLoco', s(f'Weapon = PRIMARY {N}Stampfen'), sicht=340, platz=8, module=heilt(6) + korb, voraus=umbauhalle, **{**gross, 'arten': 'VEHICLE TRANSPORT HUGE_VEHICLE', 'walze': 3})
    aus += bestie('Sturmschwinge', 1000, 12, 260, (20, 12), N + 'SchwingeLoco', s(f'Weapon = PRIMARY {N}Bauchbombe'), sicht=260, platz=0, module=heilt(3), panzer=N + 'Fluegelhaut', erfahrung=80, sinken=2500, arten='VEHICLE AIRCRAFT', fliegt=True,
                  bild=dict(kopf=('WeaponFireFXBone = PRIMARY MUZZLE', 'WeaponLaunchBone = PRIMARY MUZZLE')))
    ki = modul('AIUpdateInterface', '03', 'Turret', '  TurretTurnRate = 80', '  RecenterTime = 4000', '  ControlledWeaponSlots = PRIMARY', 'End', 'AutoAcquireEnemiesWhenIdle = Yes')
    aus += bestie('Tyrann', 4500, 45, 3600, (24, 46), N + 'TyrannLoco', s(f'Weapon = PRIMARY {N}Rueckenkanone', f'Weapon = SECONDARY {N}Tyrannenbiss'), sicht=260, panzer=N + 'Panzerhaut', walze=3, platz=10, erfahrung=400, sinken=9000, arten='HUGE_VEHICLE',
                  bild=dict(biss='B', kopf=('Turret = TURM', 'WeaponFireFXBone = PRIMARY MUZZLE', 'WeaponLaunchBone = PRIMARY MUZZLE')), ki=ki, kopf=dict(nur_eine=True), voraus=G.braucht(['Umbauhalle'], G.science('Tyrann')),
                  module=modul('AutoHealBehavior', '08', StartsActive='Yes', HealingAmount=10, HealingDelay=1000, StartHealingDelay=8000))
    traegt = 'INFANTRY DOZER HARVESTER'                             # Bautier: baut und holt Nachschub wie der Arbeiter der GLA
    arbeit = modul('WorkerAIUpdate', '03', RepairHealthPercentPerSecond='2%', BoredTime=5000, BoredRange=150, MaxBoxes=4, SupplyCenterActionDelay=900, SupplyWarehouseActionDelay=400, SupplyWarehouseScanDistance=900,
                   SuppliesDepletedVoice='NoSound', AutoAcquireEnemiesWhenIdle='No')
    aus += bestie('Packtier', 700, 8, 380, (12, 20), N + 'PackLoco', '', sicht=150, walze=2, platz=3, erfahrung=40, arten=traegt, ki=arbeit, bild=packbild(), module=heilt(3) + modul('ProductionUpdate', '24', MaxQueueEntries=1)
                  ).replace(' CAN_ATTACK ATTACK_NEEDS_LINE_OF_SIGHT', '', 1)
    # kommt nur aus dem Boden und gehorcht niemandem: greift eine Minute lang an, was am naechsten ist, dann graebt er sich ein
    graben = ''.join(f'    ConditionState = {z}\n      Model = JGNBEH\n      Animation = JGNBEH.JGNBEH_E\n      AnimationMode = {art}\n      Flags = START_FRAME_{ab}\n    End\n' for z, art, ab in (('UNPACKING', 'ONCE', 'FIRST'), ('PACKING', 'ONCE_BACKWARDS', 'LAST')))
    aus += bestie('Behemoth', 5000, 60, 9000, (34, 60), N + 'BehemothLoco', s(f'Weapon = PRIMARY {N}Weltbeben', f'Weapon = SECONDARY {N}Urgalle', 'AutoChooseSources = SECONDARY FROM_PLAYER FROM_AI FROM_SCRIPT'), sicht=300, panzer=N + 'Panzerhaut', walze=3, platz=0, erfahrung=600,
                  sinken=1500, arten='HUGE_VEHICLE', bild=dict(kopf=('WeaponFireFXBone = SECONDARY MUZZLE', 'WeaponLaunchBone = SECONDARY MUZZLE')), umbau=False, voraus='',
                  module=modul('RampageUpdate', '08', EmergeTime=5000, RampageTime=60000, BurrowTime=5000, Range=700, DigFX=f'FX_{N}Graben', DigFXDelay=260, EmergeFX=f'FX_{N}Ausbruch')
                  ).replace('PRELOAD SELECTABLE', 'PRELOAD', 1).replace('    ConditionState = MOVING\n', graben + '    ConditionState = MOVING\n', 1)
    return aus


def packbild():
    z = lambda bed, bew, *flags, kiste=False, takt='LOOP': (f'    {f"ConditionState = {bed}" if bed else "DefaultConditionState"}\n      Model = JGNPAC\n      {"Show" if kiste else "Hide"}SubObject = BOX\n      Animation = JGNPAC.JGNPAC_{bew}\n'
                                                            f'      AnimationMode = {takt}\n' + ''.join(f'      Flags = {f}\n' for f in flags) + '    End\n')
    weg = f'L {BESTIEN["Packtier"][1]}'
    aus = '  Draw = W3DModelDraw ModuleTag_01\n    OkToChangeModelColor = Yes\n' + z('', 'H', 'RANDOMSTART').replace('      Animation = JGNPAC.JGNPAC_H\n      AnimationMode = LOOP\n      Flags = RANDOMSTART\n', '      IdleAnimation = JGNPAC.JGNPAC_H 0 5\n      IdleAnimation = JGNPAC.JGNPAC_B 0 1\n      AnimationMode = ONCE\n')
    aus += z('MOVING', weg, 'RANDOMSTART') + '    AliasConditionState = ACTIVELY_CONSTRUCTING MOVING\n' + z('MOVING CARRYING', weg, 'RANDOMSTART', kiste=True) + '    AliasConditionState = ACTIVELY_CONSTRUCTING MOVING CARRYING\n'
    aus += z('CARRYING', 'H', 'RANDOMSTART', kiste=True) + z('ACTIVELY_CONSTRUCTING', 'A', 'RANDOMSTART') + '    AliasConditionState = ACTIVELY_CONSTRUCTING CARRYING\n'
    return aus + ''.join(z(b, 'T', 'START_FRAME_FIRST', takt='ONCE') for b in ('DYING', 'DYING CARRYING', 'DYING EXPLODED_FLAILING', 'DYING EXPLODED_BOUNCING', 'DYING SPLATTED')) + '  End\n'


# ---------------------------------------------------------------- Gebäude
def gebaeude(ini):
    fest = 'CAPTURABLE MP_COUNT_FOR_VICTORY SCORE_CREATE'
    raus = lambda n, x0, x1, y=0, z=0: modul('DefaultProductionExitUpdate', n, UnitCreatePoint=f'X:{x0} Y:{y} Z:{z}', NaturalRallyPoint=f'X:{x1} Y:{y} Z:0')
    kraft = lambda n, name, ocl, **w: modul('OCLSpecialPower', n, SpecialPowerTemplate=N + name, OCL=f'OCL_{N}{ocl}', **{'CreateLocation': 'CREATE_AT_LOCATION', **w})
    haus = lambda m, **w: hausbild('JGNB' + m, rauch=3, nacht=False, **w).replace(f'JGNB{m}_A\n', f'JGNB{m}\n')          # die Bewegung heisst wie das Modell
    voll = lambda name: (('', name, 'LOOP'),)
    z = G.gebaeude('Hauptlabor', haus('ZEN', bewegung=voll('A')), 2000, 45, 5000, (54, 45, 42), fest + ' COMMANDCENTER FS_FACTORY AUTO_RALLYPOINT',
                   modul('PreorderCreate', '20') + modul('ProductionUpdate', '06') + raus('21', 36, 78) + modul('GrantUpgradeCreate', '22', UpgradeToGrant='Upgrade_GLARadar') + modul('RadarUpgrade', '23', TriggeredBy='Upgrade_GLARadar')
                   + kraft('24', 'Rudelruf', 'Rudelruf') + kraft('25', 'Wachstumsschub', 'Wachstumsschub') + kraft('26', 'Schwarm', 'Schwarm', CreateLocation='CREATE_AT_EDGE_NEAR_SOURCE'), sicht=300, panzer='StructureArmorTough', winkel=-135, breite=25)
    z += G.gebaeude('Bioreaktor', haus('KRW', bewegung=voll('A')), 800, 10, 900, (30, 30, 22), fest + ' FS_POWER', strom=7, tod='Small')
    z += G.gebaeude('Futterlager', haus('FUT'), 1500, 10, 2000, (44, 38, 24), fest + ' CASH_GENERATOR AUTO_RALLYPOINT FS_SUPPLY_CENTER',
                    modul('SupplyCenterCreate', '20') + modul('ProductionUpdate', '06') + modul('SupplyCenterProductionExitUpdate', '21', UnitCreatePoint='X:20 Y:-18 Z:0', NaturalRallyPoint='X:66 Y:-18 Z:0')
                    + modul('SpawnBehavior', '22', SpawnNumber=1, SpawnReplaceDelay=9999, SpawnTemplateName=N + 'Packtier', OneShot='Yes', CanReclaimOrphans='No', SlavesHaveFreeWill='Yes')
                    + modul('SupplyCenterDockUpdate', '23', AllowsPassthrough='No', NumberApproachPositions=-1), voraus=G.braucht(['Bioreaktor']), tod='Small').replace('  BuildCost = 1500\n', '  BuildCost = 1500\n  RefundValue = 650\n', 1)
    z += G.gebaeude('Wachhaus', haus('KAS'), 600, 10, 1200, (36, 30, 22), fest + ' HEAL_PAD FS_FACTORY FS_BARRACKS AUTO_RALLYPOINT',
                    modul('HealContain', '20', ContainMax=10, TimeForFullHeal=2000, AllowInsideKindOf='INFANTRY', AllowAlliesInside='Yes', AllowNeutralInside='No', AllowEnemiesInside='No')
                    + modul('ProductionUpdate', '06') + raus('21', 20, 50, 12), voraus=G.braucht(['Bioreaktor']), tod='Small', winkel=-135, breite=20)
    z += G.gebaeude('Brutstation', haus('BRU', bewegung=voll('A')), 1200, 12, 1500, (41, 38, 20), fest + ' FS_FACTORY FS_WARFACTORY AUTO_RALLYPOINT', modul('ProductionUpdate', '06') + raus('21', 22, 60, 18), strom=-1,
                    voraus=G.braucht(['Futterlager']), winkel=-135, breite=25)
    z += G.gebaeude('Grossgehege', haus('GEH'), 2000, 18, 2600, (56, 50, 24), fest + ' FS_FACTORY FS_WARFACTORY AUTO_RALLYPOINT', modul('ProductionUpdate', '06') + raus('21', -4, 88), strom=-2,
                    voraus=G.braucht(['Brutstation']), winkel=-135, breite=40)
    z += G.gebaeude('Voliere', haus('VOL'), 1000, 14, 1300, (40, 40, 40), fest + ' FS_FACTORY FS_AIRFIELD AUTO_RALLYPOINT', modul('ProductionUpdate', '06') + raus('21', 8, 66, z=20), strom=-1, voraus=G.braucht(['Futterlager']), winkel=-135, breite=30)
    z += G.gebaeude('Umbauhalle', haus('UMB'), 2000, 25, 1800, (40, 36, 24), fest + ' POWERED FS_TECHNOLOGY', strom=-2, voraus=G.braucht(['Brutstation']), winkel=-135)
    wehr = 'FS_BASE_DEFENSE IMMUNE_TO_CAPTURE CAN_ATTACK ATTACK_NEEDS_LINE_OF_SIGHT SCORE_CREATE MP_COUNT_FOR_VICTORY'
    turm = lambda platz, dreh, *mehr: modul('AIUpdateInterface', '03', 'Turret', f'  TurretTurnRate = {dreh}', '  RecenterTime = 5000', f'  ControlledWeaponSlots = {platz}', *('  ' + m for m in mehr), 'End', 'AutoAcquireEnemiesWhenIdle = Yes')
    sieht = modul('StealthDetectorUpdate', '22', DetectionRate=500, DetectionRange=200)
    # braucht keinen Strom: Das Tier hat immer Hunger
    z += G.gebaeude('Kettenbestie', haus('GRU', turm='TURRET TURRETEL', waffen={'PRIMARY': ('MUZZLE', None)}), 900, 14, 1100, (16, 16, 18), wehr, turm('PRIMARY', 110) + sieht + modul('WeaponBonusUpgrade', '21', TriggeredBy=KRALLEN), voraus=G.braucht(['Wachhaus']),
                    waffen=saetze(('None', [f'Weapon = PRIMARY {N}Kettengalle'])), sicht=300, panzer='BaseDefenseArmor', tod='Small', zylinder=True)
    z += G.gebaeude('Wachturm', haus('TUR', turm='TURRET TURRETEL', waffen={'PRIMARY': ('MUZZLE', None), 'SECONDARY': ('MUZZLE', None)}), 1000, 14, 1000, (9, 9, 28), 'POWERED ' + wehr, turm('PRIMARY SECONDARY', 200, 'TurretPitchRate = 180', 'AllowsPitch = Yes', 'MinPhysicalPitch = -20') + sieht,
                    strom=-2, voraus=G.braucht(['Wachhaus']), waffen=saetze(('None', [f'Weapon = PRIMARY {N}TurmBoden', f'Weapon = SECONDARY {N}TurmLuft', 'PreferredAgainst = SECONDARY AIRCRAFT'])), sicht=400, panzer='BaseDefenseArmor', tod='Small', zylinder=True)
    z += G.gebaeude('Elektrozaun', haus('ZAU'), 75, 2, 800, (12.5, 2, 15), 'LINEBUILD DEFENSIVE_WALL IMMUNE_TO_CAPTURE', tod='Tiny', sicht=80)
    return z + G.gebaeude('Urschacht', haus('URS'), 5000, 60, 4000, (52, 52, 30), fest + ' POWERED FS_SUPERWEAPON FS_TECHNOLOGY', modul('SpecialPowerCreate', '20') + kraft('21', 'Ausbruch', 'Ausbruch'), strom=-8, voraus=G.braucht(['Umbauhalle']),
                          menge='  MaxSimultaneousOfType = DeterminedBySuperweaponRestriction\n  MaxSimultaneousLinkKey = Superweapon\n', sicht=250, panzer='StructureArmorTough').replace('  EditorSorting', '  ShroudRevealToAllRange = 60\n  EditorSorting', 1)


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


def schwarm(ini):
    """Schwarm: Flugsaurier, die im Vorbeiflug Bomben werfen; Flugverhalten vom B52"""
    s = ersetze(original(ini, 'Object', 'AmericaJetB52'), r'^Object[ \t]+\S+', f'Object {N}Schwarmtier')
    z = bloecke(s, r'Draw\b')
    s = s.replace(z[0], '  Draw = W3DModelDraw ModuleTag_01\n    OkToChangeModelColor = Yes\n    DefaultConditionState\n      Model = JGNFLU\n      Animation = JGNFLU.JGNFLU_L\n      AnimationMode = LOOP\n      Flags = RANDOMSTART\n    End\n  End\n').replace(z[1], '')
    for b in bloecke(s, r'Behavior\s*=\s*(?:OCLSpecialPower|ArmorUpgrade|CountermeasuresBehavior|TransitionDamageFX|JetSlowDeathBehavior)\b'):
        s = s.replace(b, '')
    s = ersetze(s, r'^  End\s*\n  ArmorSet\n(?:.*\n)*?  End\n', '  End\n')
    s = re.sub(r'^  (?:SoundAmbient\w*|CommandSet)\s*=[^\n]*\n', '', s, flags=re.M)
    s = ersetze(s, r'^(  Side\s*=\s*)\S+', r'\g<1>Genesis')
    s = ersetze(s, r'^  Geometry\s*=', modul('HelicopterSlowDeathBehavior', '10', DestructionDelay=99999999, SpiralOrbitTurnRate='50.0', SpiralOrbitForwardSpeed='90.0', SpiralOrbitForwardSpeedDamping='.99', MaxBraking=100, MinSelfSpin=60, MaxSelfSpin=120, SelfSpinUpdateDelay=100,
                                              SelfSpinUpdateAmount=10, FallHowFast='45.0%', MinBladeFlyOffDelay=99999, MaxBladeFlyOffDelay=99999, FXHitGround=f'FX_{N}Aufprall', DelayFromGroundToFinalDeath=0, FinalRubbleObject=f'{N}SturmschwingeLeiche') + '  Geometry =')
    b = ersetze(original(ini, 'Object', 'CarpetBomb'), r'^Object[ \t]+\S+', f'Object {N}Schwarmbombe\n  Scale = 1.5')
    b = ersetze(b, r'EXCarptBmb', 'JGNGBOM')
    b = b.replace(bloecke(b, r'Behavior\s*=\s*SpecialPowerCompletionDie\b')[0], '')
    return s + '\n\n' + b + '\n\n'


def helfer():
    modell = BESTIEN['Sturmschwinge'][0]
    aus = (f'Object {N}SturmschwingeLeiche\n  Draw = W3DModelDraw ModuleTag_01\n    OkToChangeModelColor = Yes\n    DefaultConditionState\n      Model = {modell}\n      Animation = {modell}.{modell}_K\n      AnimationMode = ONCE\n    End\n  End\n'
           '  EditorSorting = DEBRIS\n  KindOf = NO_COLLIDE UNATTACKABLE CLEARED_BY_BUILD\n  Body = ActiveBody ModuleTag_02\n    MaxHealth = 1.0\n    InitialHealth = 1.0\n  End\n'
           + modul('LifetimeUpdate', '03', MinLifetime=6000, MaxLifetime=6000) + modul('SlowDeathBehavior', '04', DeathTypes='ALL', SinkDelay=0, SinkRate=0.8, DestructionDelay=6000) + modul('PhysicsBehavior', '05', Mass='10.0')
           + '  Geometry = CYLINDER\n  GeometryMajorRadius = 12.0\n  GeometryMinorRadius = 12.0\n  GeometryHeight = 6.0\n  GeometryIsSmall = Yes\nEnd\n\n')
    aus += geschoss(N + 'Stachel', 'JGNGSTA', modul('MissileAIUpdate', '05', TryToFollowTarget='Yes', FuelLifetime=2500, InitialVelocity=300, IgnitionDelay=0, DistanceToTravelBeforeTurning=5) + '  Locomotor = SET_NORMAL TunnelDefenderMissileLocomotor\n')
    aus += geschoss(N + 'Bombe', 'JGNGBOM', modul('DumbProjectileBehavior', '05', DetonateCallsKill='Yes', FirstHeight=0, SecondHeight=0, FirstPercentIndent='50%', SecondPercentIndent='90%', FlightPathAdjustDistPerSecond=60))
    aus += geschoss(N + 'Pfeil', 'JGNGSTA', modul('MissileAIUpdate', '05', TryToFollowTarget='Yes', FuelLifetime=2500, InitialVelocity=300, IgnitionDelay=0, DistanceToTravelBeforeTurning=5) + '  Locomotor = SET_NORMAL TunnelDefenderMissileLocomotor\n', gross=.4)
    aus += dinge(N + 'Riss', modul('FireWeaponUpdate', '03', Weapon=N + 'Riss', ExclusiveWeaponDelay=0) + modul('DeletionUpdate', '04', MinLifetime=4500, MaxLifetime=4500))
    aus += dinge(N + 'Schub', ''.join(modul('AutoHealBehavior', f'0{i}', HealingAmount=60, HealingDelay=1000, Radius='110.0f', StartsActive='Yes', KindOf=k) for i, k in ((3, 'VEHICLE'), (4, 'INFANTRY'))) + modul('DeletionUpdate', '05', MinLifetime=8000, MaxLifetime=8000),
                 '      Model = None\n      ParticleSysBone = None GPSRotisserie\n      ParticleSysBone = None RepairCloud\n')
    return aus + geschoss(N + 'Saeureball', 'JGNGSAE', modul('DumbProjectileBehavior', '05', DetonateCallsKill='Yes', FirstHeight=70, SecondHeight=70, FirstPercentIndent='30%', SecondPercentIndent='70%', FlightPathAdjustDistPerSecond=0), teilchen=f'{N}SaeureSpur {N}SaeureTropfen')


def panzerung():
    """Schwere Tiere: Kugeln prallen ab, Feuer und Gift tun weh, Raketen aus der Luft auch"""
    w = dict(DEFAULT=100, SMALL_ARMS=35, GATTLING=35, COMANCHE_VULCAN=45, SNIPER=60, FLAME=160, POISON=170, RADIATION=130, INFANTRY_MISSILE=110, JET_MISSILES=125, EXPLOSION=90, CRUSH=50, SURRENDER=0, KILL_PILOT=0, HAZARD_CLEANUP=0)
    luft = dict(DEFAULT=100, MELEE=0, SMALL_ARMS=95, GATTLING=125, FLAME=130, POISON=130, INFANTRY_MISSILE=120, JET_MISSILES=110, SURRENDER=0, KILL_PILOT=0, HAZARD_CLEANUP=0)
    return ''.join(f'Armor {N}{n}\n' + ''.join(f'  Armor = {k} {v}%\n' for k, v in q.items()) + 'End\n\n' for n, q in (('Panzerhaut', w), ('Fluegelhaut', luft)))


def waffen():
    # MELEE wirkt nur gegen Soldaten (jede Fahrzeug- und Gebaeudepanzerung nimmt 0 %), darum EXPLOSION bei den Grossen
    stoss = lambda weit, kraft: dict(ShockWaveAmount=kraft, ShockWaveRadius=weit, ShockWaveTaperOff=0.6)
    stachel = dict(WeaponSpeed=600, ProjectileObject=N + 'Stachel', FireSound=N + 'Stachelschuss', ProjectileCollidesWith='STRUCTURES')
    galle = dict(WeaponSpeed=190, ProjectileObject=N + 'Saeureball', ProjectileDetonationFX=f'FX_{N}Saeure', FireSound=N + 'Spucken', ProjectileCollidesWith='STRUCTURES')
    turm = dict(FireFX='WeaponFX_QuadCannonGunFire', FireSound='QuadCannonWeapon')
    aus = waffe(N + 'Kettengalle', 85, 235, 'EXPLOSION', 'POISONED', 14, 2000, SecondaryDamage='30.0', SecondaryDamageRadius='28.0', **galle)
    aus += waffe(N + 'TurmBoden', 14, 190, 'SMALL_ARMS', takt=120, AntiAirborneVehicle='No', **turm) + waffe(N + 'TurmLuft', 15, 450, 'SMALL_ARMS', takt=100, AntiAirborneVehicle='Yes', AntiAirborneInfantry='Yes', AntiGround='No', **turm)
    aus += waffe(N + 'Riss', 90, 1000, 'EXPLOSION', 'EXPLODED', 90, 500, 9, 60000, DamageDealtAtSelfPosition='Yes', RadiusDamageAffects='ALLIES ENEMIES NEUTRALS', FireFX=f'FX_{N}Beben', **stoss(90, 12))
    aus += waffe(N + 'Weltbeben', 520, 40, 'EXPLOSION', takt=2000, radius=70, PreAttackDelay=700, PreAttackType='PER_SHOT', FireSound=N + 'BehemothAuswahl', FireFX=f'FX_{N}Aufprall', **stoss(75, 60))
    aus += waffe(N + 'Urgalle', 380, 300, 'EXPLOSION', 'POISONED', 45, 3500, SecondaryDamage='140.0', SecondaryDamageRadius='80.0', PreAttackDelay=500, PreAttackType='PER_SHOT', **{**galle, 'ProjectileDetonationFX': f'FX_{N}SaeureGross'})
    aus += waffe(N + 'StachelBoden', 22, 170, 'SMALL_ARMS', takt=180, magazin=8, laden=2200, AntiAirborneVehicle='No', **stachel)
    aus += waffe(N + 'StachelLuft', 34, 380, 'EXPLOSION', radius=12, takt=150, magazin=8, laden=1600, AntiAirborneVehicle='Yes', AntiAirborneInfantry='Yes', AntiGround='No', **stachel)
    # wirkt nicht ueber eine Giftpfuetze: Die wuerde die eigenen Tiere treffen, und Gift ist ihre Schwaeche
    aus += waffe(N + 'Saeure', 120, 300, 'EXPLOSION', 'POISONED', 18, 4200, MinimumAttackRange='70.0', SecondaryDamage='45.0', SecondaryDamageRadius='38.0', PreAttackDelay=500, PreAttackType='PER_SHOT', WeaponSpeed=170, ProjectileObject=N + 'Saeureball',
                 ProjectileDetonationFX=f'FX_{N}Saeure', FireSound=N + 'Spucken', ProjectileCollidesWith='STRUCTURES')
    aus += waffe(N + 'Gewehr', 7, 120, 'SMALL_ARMS', takt=110, magazin=4, laden=600, FireFX='WeaponFX_GenericMachineGunFire', FireSound='RangerWeapon')
    aus += waffe(N + 'Betaeubung', 34, 190, 'INFANTRY_MISSILE', 'EXPLODED', 5, 2600, SlowFactor='40%', SlowTime=5000, AntiAirborneVehicle='Yes', AntiAirborneInfantry='Yes', FireSound=N + 'Stachelschuss', WeaponSpeed=600, ProjectileObject=N + 'Pfeil',
                 ProjectileCollidesWith='STRUCTURES')
    aus += waffe(N + 'Stampfen', 90, 14, 'EXPLOSION', takt=2200, radius=34, PreAttackDelay=720, PreAttackType='PER_SHOT', FireSound=N + 'Stampfen', **stoss(34, 22))
    aus += waffe(N + 'Bauchbombe', 75, 60, 'EXPLOSION', 'EXPLODED', 20, 500, 4, 4500, WeaponSpeed=140, ProjectileObject=N + 'Bombe', ProjectileDetonationFX='WeaponFX_GenericTankShellDetonation', ProjectileCollidesWith='STRUCTURES', SecondaryDamage='30.0', SecondaryDamageRadius='34.0')
    return kralle(aus + waffe(N + 'Rammstoss', 205, 26, 'EXPLOSION', takt=1500, radius=8, PreAttackDelay=460, PreAttackType='PER_SHOT', FireSound=N + 'Rammen', **stoss(20, 42)) + \
        waffe(N + 'Keulenschlag', 110, 22, 'EXPLOSION', takt=1500, radius=32, PreAttackDelay=560, PreAttackType='PER_SHOT', FireSound=N + 'Rammen', **stoss(32, 26)) + \
        waffe(N + 'Biss', 42, 9, 'MELEE', takt=700, PreAttackDelay=360, PreAttackType='PER_SHOT', FireSound=N + 'Zubeissen') + waffe(N + 'Tyrannenbiss', 420, 34, 'EXPLOSION', takt=1100, radius=10, PreAttackDelay=460, PreAttackType='PER_SHOT', FireSound=N + 'Zermalmen') + \
        waffe(N + 'Rueckenkanone', 110, 230, 'ARMOR_PIERCING', takt=700, magazin=2, laden=1800, radius=10, FireFX='WeaponFX_GenericTankGunNoTracer', ProjectileObject='GenericTankShell', WeaponSpeed=400))


def kralle(text):
    """Stahlkrallen: jede Waffe der Tiere trifft haerter"""
    return re.sub(rf'^(Weapon {N}(?!Riss|Turm|Gewehr|Betaeubung)\w+\n)', r'\1  WeaponBonus = PLAYER_UPGRADE DAMAGE 125%\n  WeaponBonus = FRENZY_ONE RATE_OF_FIRE 125%\n', text, flags=re.M)


def fahrwerke(ini):
    return fahrwerk(ini, 'RedguardLocomotor', N + 'PackLoco', 34, 120, Acceleration=60, AccelerationDamaged=45, Braking=120) + \
        fahrwerk(ini, 'RedguardLocomotor', N + 'BehemothLoco', 24, 60, Acceleration=40, AccelerationDamaged=40, Braking=80) + \
        fahrwerk(ini, 'RedguardLocomotor', N + 'HochwachtLoco', 22, 55, Acceleration=30, AccelerationDamaged=25, Braking=60) + \
        fahrwerk(ini, 'ComancheLocomotor', N + 'SchwingeLoco', 95, 150, PreferredHeight=70) + \
        fahrwerk(ini, 'RedguardLocomotor', N + 'RammhornLoco', 38, 110, Acceleration=70, AccelerationDamaged=50, Braking=120) + \
        fahrwerk(ini, 'RedguardLocomotor', N + 'BollwerkLoco', 20, 80, Acceleration=40, AccelerationDamaged=30, Braking=80) + \
        fahrwerk(ini, 'RedguardLocomotor', N + 'StachelLoco', 26, 100, Acceleration=50, AccelerationDamaged=40, Braking=100) + \
        fahrwerk(ini, 'RedguardLocomotor', N + 'SpuckerLoco', 27, 110, Acceleration=50, AccelerationDamaged=40, Braking=100) + \
        fahrwerk(ini, 'RedguardLocomotor', N + 'ReisserLoco', 58, 420, Acceleration=180, AccelerationDamaged=120, Braking=260) + fahrwerk(ini, 'RedguardLocomotor', N + 'TyrannLoco', 27, 70, Acceleration=40, AccelerationDamaged=30, Braking=80)


def wirkungen():
    p = lambda name, z=0, **w: ('ParticleSystem', dict(Name=name, Offset=f'X:0 Y:0 Z:{z}', **w))
    ton = lambda name: ('Sound', dict(Name=name))
    wackeln = lambda art: ('ViewShake', dict(Type=art))
    return (fx(f'FX_{N}Aufprall', p('MortarDust', 1), p('ArtilleryBarrageDust', 1), ton(N + 'Stampfen'), wackeln('SUBTLE')) + fx(f'FX_{N}Beben', p('ArtilleryBarrageDust', 1), p('ArtilleryBarrageDebris', 2), ton('DebrisBigMetal'), wackeln('STRONG'))
            + fx(f'FX_{N}Ausbruch', p('ArtilleryBarrageDust', 1), p('ArtilleryBarrageDebris', 2), p('MortarDust', 4), p('SneakAttackDebris1', 1), p('SeismicShockwave', 1), ton('BuildingDestroy'), ton(N + 'BehemothBruellen'), wackeln('SEVERE'))
            + fx(f'FX_{N}Graben', p('SneakAttackDirt', 1), p('SneakAttackDebris0', 1), p('SneakAttackCrackDust0', 1), p('MortarDust', 1), ton('ExplosionDirt'), wackeln('NORMAL'))
            + fx(f'FX_{N}Fressen', p('MortarDebris', 1), ton(N + 'Fressen'))
            + ''.join(fx(f'FX_{N}{b}Bruellen', p('SmallShockwave01', 6), ton(f'{N}{b}Bruellen'), wackeln('SUBTLE')) + fx(f'FX_{N}{b}Tod', ton(f'{N}{b}Sterben')) for b in STIMMEN)
            + ''.join(fx(f'FX_{N}Saeure{g}', *(p(f'{N}Saeure{t}{g}', z) for t, z in (('Spritzer', 2), ('Dampf', 3), ('Lache', 1))), ('TerrainScorch', dict(Type='RANDOM', Radius=r)), ton(N + 'Saeuretreffer')) for g, r in (('', 9), ('Gross', 24))))


def teilchen(ini):
    """Die Säure: leuchtende Spur mit Tropfen im Flug, beim Aufschlag Spritzer, ätzender Dampf und eine schimmernde Lache"""
    vorlage = original(ini, 'ParticleSystem', 'ToxicGooDebrisSmall')

    def system(name, bild, art, leben, dauer, groesse, wachsen, zahl, pause, kraft, hoch, fallen, alpha, farben, radius=1.0, flach=False, vorrang='WEAPON_EXPLOSION'):
        w = dict(Priority=vorrang, Shader=art, ParticleName=bild + '.tga', AngleZ='-3.14 3.14', AngularRateZ='-0.03 0.03' if not flach else '0.00 0.00', VelocityDamping='0.94 0.97', Gravity=f'{fallen:.2f}', Lifetime='{:.2f} {:.2f}'.format(*leben), SystemLifetime=dauer,
                 Size='{:.2f} {:.2f}'.format(*groesse), SizeRate='{:.2f} {:.2f}'.format(*wachsen), SizeRateDamping='0.96 0.97', ColorScale='0.00 0.00', BurstCount='{:.2f} {:.2f}'.format(*zahl), BurstDelay='{:.2f} {:.2f}'.format(*pause),
                 VelCylindricalRadial='{:.2f} {:.2f}'.format(*kraft), VelCylindricalNormal='{:.2f} {:.2f}'.format(*hoch), VolCylinderRadius=f'{radius:.2f}', VolCylinderLength='0.50', IsGroundAligned='Yes' if flach else 'No')
        w.update({f'Alpha{i}': f'{a:.2f} {b:.2f} {z}' for i, (a, b, z) in enumerate(alpha, 1)})
        w.update({f'Color{i}': f'R:{r} G:{g} B:{b} {z}' for i, (r, g, b, z) in enumerate(farben, 1)})
        s = ersetze(vorlage, r'^ParticleSystem[ \t]+\S+', f'ParticleSystem {N}Saeure{name}')
        for feld, wert in w.items():
            s = ersetze(s, rf'^([ \t]*{feld}[ \t]*=)[^\n]*', lambda m, wert=wert: f'{m[1]} {wert}')
        return s + '\n\n'
    gelb, gruen, dunkel = (215, 255, 70), (130, 215, 30), (45, 80, 10)
    aus = system('Spur', 'EXFuzzyDot', 'ADDITIVE', (10, 16), 0, (6, 8), (-.35, -.25), (3, 4), (0, 0), (0, .25), (-.2, .2), 0, ((.3, .42, 0), (.18, .26, 8), (0, 0, 16)), ((*gelb, 0), (*gruen, 6), (*dunkel, 14)), 2.6, vorrang='CRITICAL')
    aus += system('Tropfen', 'EXDrtExp01', 'ALPHA', (14, 22), 0, (.9, 1.6), (0, .05), (1, 2), (0, 1), (.05, .4), (-.1, .3), -.12, ((1, 1, 0), (1, 1, 12), (0, 0, 22)), ((*gelb, 0), (*gruen, 14)), .8)
    for g, k in (('', 1.0), ('Gross', 2.4)):
        v = k ** .6
        aus += system('Spritzer' + g, 'EXDrtExp01', 'ALPHA', (20, 32), 2, (1.2 * k, 2.4 * k), (.05, .2 * k), (7 * v, 10 * v), (0, 0), (.5 * v, 1.7 * v), (1.2 * v, 3.2 * v), -.18, ((1, 1, 0), (1, 1, 16), (0, 0, 32)), ((*gelb, 0), (*gruen, 18)), 2 * k)
        aus += system('Dampf' + g, 'EXSmokNew1', 'ALPHA', (38, 55), 70, (5 * k, 7 * k), (.35 * k, .55 * k), (1, 1), (4, 7), (0, .12 * k), (.25, .5 * v), .004, ((0, 0, 0), (.28, .4, 9), (.15, .2, 30), (0, 0, 52)), ((190, 225, 95, 0), (120, 150, 75, 40)), 5 * k)
        aus += system('Lache' + g, 'EXFuzzyDot', 'ADDITIVE', (95, 110), 2, (13 * k, 16 * k), (.35 * k, .45 * k), (1, 1), (0, 0), (0, 0), (0, 0), 0, ((0, 0, 0), (.4, .48, 5), (.26, .34, 60), (0, 0, 105)), ((*gruen, 0), (100, 175, 20, 50), (*dunkel, 105)), 1, flach=True)
    return aus


def toene():
    """Klangereignisse zu den Dateien aus laute.py"""
    def ereignis(name, dateien, laut, art, **w):
        return felder('AudioEvent', N + name, Sounds=' '.join(dateien), Control='random interrupt', PitchShift='-6 6', VolumeShift=-10, Volume=laut, Priority='normal', **w, Type=art)
    welt = 'world shrouded everyone'
    aus = ''
    for tier, k in STIMMEN.items():
        gross = tier in ('Tyrann', 'Behemoth')
        da = lambda b, zahl: [f'jgn{k}{b}{i}' for i in range(1, zahl + 1)]
        nah = 420 if gross else 220
        for was, b, zahl, laut in (('Auswahl', 'a', 3, 80), ('Befehl', 'b', 2, 75), ('Angriff', 'c', 3, 85)):
            aus += ereignis(tier + was, da(b, zahl), laut, welt if tier == 'Behemoth' else 'ui voice player', **(dict(Limit=1, MinRange=nah) if tier == 'Behemoth' else {}))
        aus += ereignis(tier + 'Bruellen', da('c', 3), 120 if gross else 95, welt, Limit=2, MinRange=nah) + ereignis(tier + 'Sterben', da('t', 1), 110 if gross else 80, welt, Limit=2, MinRange=nah)
    for name, datei, zahl, laut in (('Zubeissen', 'biss', 3, 65), ('Zermalmen', 'gbiss', 2, 95), ('Stampfen', 'stampf', 3, 85), ('Rammen', 'ramm', 3, 90), ('Spucken', 'spuck', 2, 80), ('Saeuretreffer', 'saeure', 3, 75), ('Stachelschuss', 'stachel', 4, 55),
                                    ('Fressen', 'friss', 2, 80)):
        aus += ereignis(name, [f'jgn{datei}{i}' for i in range(1, zahl + 1)], laut, welt, Limit=4, MinRange=175)
    return aus


# ---------------------------------------------------------------- Fähigkeiten, Knöpfe, Auswahl
def listen(ini):
    aus = (f'ObjectCreationList OCL_{N}Rudelruf\n  CreateObject\n    ObjectNames = {N}Reisser\n    Count = 6\n    SpreadFormation = Yes\n    MinDistanceAFormation = 20.0\n    MinDistanceBFormation = 30.0\n    MaxDistanceFormation = 300.0\n    FadeIn = Yes\n    FadeTime = 2000\n'
           '    DiesOnBadLand = Yes\n  End\nEnd\n\n')
    for name, *sachen in (('Wachstumsschub', 'Schub'), ('Ausbruch', 'Behemoth', 'Riss')):
        aus += f'ObjectCreationList OCL_{N}{name}\n' + ''.join(f'  CreateObject\n    ObjectNames = {N}{ding}\n    Count = 1\n    Disposition = ON_GROUND_ALIGNED\n  End\n' for ding in sachen) + 'End\n\n'
    s = ersetze(original(ini, 'ObjectCreationList', 'SUPERWEAPON_CarpetBomb'), r'^ObjectCreationList[ \t]+\S+', f'ObjectCreationList OCL_{N}Schwarm')
    s = ersetze(ersetze(s, r'^(\s*Transport\s*=\s*)\S+', rf'\g<1>{N}Schwarmtier\n    FormationSize = 5\n    FormationSpacing = 38.0'), r'^(\s*Payload\s*=\s*)[^\n]*', rf'\g<1>{N}Schwarmbombe 5')
    pad = ersetze(original(ini, 'ObjectCreationList', 'OCL_SWGen_ReinforcementPadUSAVehicle'), r'^ObjectCreationList[ \t]+\S+', f'ObjectCreationList OCL_{N}Verstaerkung')
    return aus + s + '\n\n' + ersetze(pad, r'^(\s*Payload\s*=\s*)[^\n]*', rf'\g<1>{N}Rammhorn 1') + '\n\n'


KRAEFTE = {'Rudelruf': ('SPECIAL_AMBUSH', 210000, 60, 'AMBUSH', 3), 'Wachstumsschub': ('SPECIAL_MERCER_NANITE_CLOUD', 180000, 110, 'EMERGENCY_REPAIR', 1), 'Schwarm': ('SPECIAL_CARPET_BOMB', 240000, 100, 'CARPETBOMB', 3)}
RAENGE = {'Rank1': {1: ('Wachstumsschub', 'Wachstumsschub'), 2: ('Abrichtung', 'Abrichtung')}, 'Rank3': {1: ('Rudelruf', 'Rudelruf'), 2: ('Schwarm', 'Schwarm')}, 'Rank8': {1: ('Tyrann', 'Tyrann')}}
UMBAU = {'Panzerplatten': (2000, 40), 'Stahlkrallen': (2500, 45), 'Schnellwuchs': (1500, 35)}


def kraefte():
    teilt = dict(SharedSyncedTimer='Yes', ShortcutPower='Yes', AcademyClassify='ACT_SUPERPOWER')
    aus = ''.join(G.kraft(n, art, laden, RadiusCursorRadius=r, RequiredScience=G.science(n), **teilt) for n, (art, laden, r, _, _) in KRAEFTE.items())
    return aus + G.kraft('Ausbruch', 'SPECIAL_SCUD_STORM', 360000, PublicTimer='Yes', RadiusCursorRadius=90, ViewObjectDuration=30000, ViewObjectRange=250, ShortcutPower='Yes', AcademyClassify='ACT_SUPERPOWER')


def knoepfe():
    aus = G.bauknoepfe([e for e in EINHEITEN if e != 'Behemoth'], GEBAEUDE)
    aus += ''.join(G.knopf(n, 'PLAYER_UPGRADE', n, 'UPGRADE', Upgrade=f'Upgrade_{N}{n}') for n in UMBAU)
    aus += ''.join(G.kraftknopf(n, N + n, n, kreis, G.science(n), True) for n, (_, _, _, kreis, _) in KRAEFTE.items())
    return aus + G.kraftknopf('Ausbruch', N + 'Ausbruch', 'Ausbruch', 'SCUDSTORM', leiste=True)


def leisten():
    kampf = {11: 'Command_AttackMove', 13: 'Command_Guard', 14: 'Command_Stop'}
    sammel, weg = 'Command_SetRallyPoint', 'Command_Sell'
    aus = G.leiste('Waerter', {1: 'Command_AmericaRangerCaptureBuilding', **kampf}) + G.leiste('Betaeuber', kampf)
    aus += ''.join(G.leiste(b, {**({**{i: 'Command_TransportExit' for i in range(1, 7)}, 10: 'Command_Evacuate'} if b == 'Hochwacht' else {}), **kampf}) for b in BESTIEN if b != 'Packtier')
    aus += G.leiste('Packtier', {**{i: '@' + g for i, g in enumerate(GEBAEUDE, 1)}, 14: 'Command_Stop'})
    aus += G.leiste('Hauptlabor', {1: '@Packtier', 3: '@Rudelruf', 4: '@Wachstumsschub', 5: '@Schwarm', 13: sammel, 14: weg}) + G.leiste('Futterlager', {1: '@Packtier', 13: sammel, 14: weg})
    aus += G.leiste('Wachhaus', {1: '@Waerter', 2: '@Betaeuber', 11: 'Command_UpgradeAmericaRangerCaptureBuilding', 13: sammel, 14: weg}) + G.leiste('Voliere', {1: '@Sturmschwinge', 13: sammel, 14: weg})
    aus += G.leiste('Brutstation', {1: '@Reisser', 2: '@Stachelwerfer', 3: '@Saeurespucker', 13: sammel, 14: weg}) + G.leiste('Grossgehege', {1: '@Rammhorn', 2: '@Bollwerk', 3: '@Hochwacht', 4: '@Tyrann', 13: sammel, 14: weg})
    aus += G.leiste('Umbauhalle', {**{i: '@' + n for i, n in enumerate(UMBAU, 1)}, 14: weg}) + G.leiste('Urschacht', {1: '@Ausbruch', 14: weg})
    aus += ''.join(G.leiste(n, {14: weg}) for n in ('Bioreaktor', 'Elektrozaun')) + ''.join(G.leiste(n, {13: 'Command_Stop', 14: weg}) for n in ('Kettenbestie', 'Wachturm'))
    return aus + G.leiste('Kurzwahl', {i: f'@{n}Leiste' for i, n in enumerate(('Ausbruch', *KRAEFTE), 1)})


def teile(ini):
    rangknoepfe, rangleisten = G.raenge(RAENGE)
    wissen = {**{n: k[4] for n, k in KRAEFTE.items()}, 'Abrichtung': 1, 'Tyrann': 5}
    return {'Armor': panzerung(), 'Object': objekte(ini) + soldaten(ini) + gebaeude(ini) + schwarm(ini) + helfer(), 'Weapon': waffen(), 'Locomotor': fahrwerke(ini), 'FXList': wirkungen(), 'ParticleSystem': teilchen(ini), 'SoundEffects': toene(), 'ObjectCreationList': listen(ini),
            'Upgrade': ''.join(felder('Upgrade', f'Upgrade_{N}{n}', DisplayName=f'UPGRADE:{N}{n}', Type='PLAYER', BuildTime=f'{zeit}.0', BuildCost=preis, ButtonImage=G.symbol(n)) for n, (preis, zeit) in UMBAU.items()),
            'Science': ''.join(G.wissenschaft(n, r, 'AMERICA') for n, r in wissen.items()), 'SpecialPower': kraefte(), 'CommandButton': knoepfe() + rangknoepfe, 'CommandSet': leisten() + rangleisten,
            'PlayerTemplate': G.spieler(ini, 'R:120 G:200 B:60', 'Hauptlabor', 'Packtier', 4, computer=True)}


def build_files(ini, dateien):
    v = importlib.util.spec_from_file_location('genesis_laute', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scripts', 'models', 'genesis', 'laute.py'))
    laute = importlib.util.module_from_spec(v)
    v.loader.exec_module(laute)
    return {**G.abgeben(teile(ini), dateien, ini, 'Genesis'), **laute.build_files()}
