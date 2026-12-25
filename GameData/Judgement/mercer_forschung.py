"""Mercers Forschung: Wissenschaften, Baum, Fähigkeiten, Trugbilder, Abwürfe, Knöpfe und Texte aus mercer_forschung_baum.py.

Läuft nach mercer_general.py und ändert dessen Einheiten dort, wo ein Feld sie verbessert (umbauten). In Kampagne und
Herausforderung bleiben die Ränge (RAENGE in mercer_general.py), dort gibt es den Baum nicht.
Texte neu schreiben: python mercer_forschung.py
"""
import os
import re

from mercer_forschung_baum import AB_PUNKTEN, MEILENSTEINE, PUNKT_ALLE, fehler, felder as baum
from mercer_general import ALLE, HIER, KREIS, N, SEITE, bloecke, dran, ersetze, felder, leiste, ohne_block, original, setze, waffen_neu

F = 'SCIENCE_' + N + 'F'
VORHANDEN = {'SystemScan': 'SCIENCE_JudgementSystemScan', 'OverlordVirus': 'SCIENCE_JudgementOverlordVirus', 'Sonne': 'SCIENCE_JudgementSonne',
             'SuperMech': 'SCIENCE_JudgementSuperMech', 'ExosuitAbwurf1': 'SCIENCE_JudgementExosuitAbwurf'}
KREISGROESSE = {'FRIENDLY': 'FRIENDLY_SPECIALPOWER', 'FEIND': 'OFFENSIVE_SPECIALPOWER'}
#  Enum, Nachladen in s, Radius, Zeiger, Stufen, Ziel (ORT, GEGNER, KEINS), (Name, en), (Text, en)
KRAFT = {
    'Schienenschlag': ('MERCER_RAIL_STRIKE', 240, 40, 'FEIND', 3, 'ORT', ('Schienenschlag', 'Rail Strike'),
                       ('Geschosse aus dem Orbit schlagen auf einer Linie ein. Erster Klick: Anfang, zweiter Klick: Richtung.', 'Slugs from orbit strike along a line. First click: start, second click: direction.')),
    'Orbitalbatterie': ('MERCER_ORBITAL_BATTERY', 360, 90, 'FEIND', 1, 'ORT', ('Orbitalbatterie', 'Orbital Battery'),
                        ('Drei lange Schienenschläge nebeneinander. Erster Klick: Anfang, zweiter Klick: Richtung.', 'Three long rail strikes side by side. First click: start, second click: direction.')),
    'Panzerabwurf': ('MERCER_TANK_DROP', 300, 60, 'FRIENDLY', 2, 'ORT', ('Panzerabwurf', 'Tank Drop'), ('Vanguard-Panzer landen in Kapseln am Ziel.', 'Vanguard tanks land in pods at the target.')),
    'Feuerleitung': ('MERCER_FIRE_CONTROL', 180, 150, 'FRIENDLY', 1, 'ORT', ('Feuerleitung', 'Fire Control'),
                     ('Einheiten und Türme im Gebiet feuern 20 Sekunden lang 25 % schneller.', 'Units and turrets in the area fire 25% faster for 20 seconds.')),
    'Notladung': ('MERCER_SHIELD_CHARGE', 150, 100, 'FRIENDLY', 3, 'ORT', ('Notladung', 'Emergency Charge'), ('Lädt die Energieschilde im Gebiet sofort auf.', 'Charges the energy shields in the area at once.')),
    'Nanitenwolke': ('MERCER_NANITE_CLOUD', 180, 100, 'FRIENDLY', 3, 'ORT', ('Nanitenwolke', 'Nanite Cloud'), ('Repariert die Einheiten im Gebiet.', 'Repairs the units in the area.')),
    'Turmabwurf': ('MERCER_TURRET_DROP', 240, 25, 'FRIENDLY', 1, 'ORT', ('Turmabwurf', 'Turret Drop'), ('Ein Phalanx-Turm landet in einer Kapsel. Braucht Strom.', 'A Phalanx turret lands in a pod. Needs power.')),
    'MiniKuppel': ('MERCER_MINI_DOME', 240, 70, 'FRIENDLY', 1, 'ORT', ('Mini-Kuppel', 'Mini Dome'), ('Eine kleine Kuppel hält 15 Sekunden lang gegnerische Schüsse ab.', 'A small dome stops enemy shots for 15 seconds.')),
    'Festung': ('MERCER_FORTRESS', 300, 0, None, 1, 'KEINS', ('Festungsbefehl', 'Fortress Order'),
                ('Alle eigenen Gebäude nehmen 20 Sekunden lang nur halben Schaden.', 'All own structures take only half damage for 20 seconds.')),
    'Trugbilder': ('MERCER_DECOYS', 150, 50, 'FRIENDLY', 3, 'ORT', ('Trugbilder', 'Decoys'),
                   ('Falsche Panzer täuschen den Gegner 60 Sekunden lang. Sie machen keinen Schaden.', 'Fake tanks deceive the enemy for 60 seconds. They do no damage.')),
    'Systemabsturz': ('MERCER_SHUTDOWN', 240, 60, 'FEIND', 3, 'ORT', ('Systemabsturz', 'System Crash'), ('Legt gegnerische Gebäude im Gebiet lahm.', 'Shuts down enemy structures in the area.')),
    'Rueckruf': ('MERCER_RECALL', 180, 100, 'FRIENDLY', 2, 'ORT', ('Rückruf', 'Recall'), ('Holt eigene Bodeneinheiten aus dem Gebiet sofort zur Kommandozentrale.', 'Brings own ground units from the area to the command center at once.')),
    'Kontoangriff': ('CASH_HACK', 240, 0, None, 2, 'GEGNER', ('Kontoangriff', 'Account Attack'), ('Stiehlt Geld aus einem gegnerischen Nachschublager.', 'Steals money from an enemy supply center.')),
    'Funkstille': ('MERCER_RADIO_SILENCE', 240, 0, None, 1, 'GEGNER', ('Funkstille', 'Radio Silence'),
                   ('Klick auf ein gegnerisches Gebäude: Sein Besitzer hat 30 Sekunden lang kein Radar.', 'Click an enemy structure: its owner has no radar for 30 seconds.')),
    'Tarnfeld': ('MERCER_STEALTH_FIELD', 240, 100, 'FRIENDLY', 1, 'ORT', ('Tarnfeld', 'Stealth Field'), ('Eigene Fahrzeuge im Gebiet sind 20 Sekunden unsichtbar.', 'Own vehicles in the area are invisible for 20 seconds.')),
    'Blackout': ('MERCER_BLACKOUT', 360, 200, 'FEIND', 1, 'ORT', ('Blackout', 'Blackout'), ('Alle gegnerischen Gebäude in einem riesigen Gebiet fallen 10 Sekunden aus.', 'All enemy structures in a huge area fail for 10 seconds.')),
}
#  Zentrale nach der Wahl des Weges: Platz -> Knopf (ungerade oben, gerade unten)
WEGLEISTEN = {
    1: {1: 'Bulldozer', 3: '@SystemScan', 5: '@ExosuitAbwurf', 7: '@Schienenschlag', 9: '@Orbitalbatterie', 2: '@Panzerabwurf', 4: '@Feuerleitung'},
    2: {1: 'Bulldozer', 3: '@SystemScan', 5: '@Notladung', 7: '@Nanitenwolke', 9: '@MiniKuppel', 2: '@Turmabwurf', 4: '@Festung'},
    3: {1: 'Bulldozer', 3: '@SystemScan', 5: '@Trugbilder', 7: '@Systemabsturz', 9: '@OverlordVirus', 11: '@Blackout', 2: '@Rueckruf', 4: '@Kontoangriff', 6: '@Funkstille', 8: '@Tarnfeld'},
}
# Taste je Fähigkeit (deutsch, englisch): ein Buchstabe aus dem Namen, in der Zentrale jedes Weges nur einmal
TASTEN = {'Schienenschlag': 'LL', 'Orbitalbatterie': 'OO', 'Panzerabwurf': 'PT', 'Feuerleitung': 'FF', 'Notladung': 'NE', 'Nanitenwolke': 'AN', 'Turmabwurf': 'TT', 'MiniKuppel': 'MM', 'Festung': 'FF',
          'Trugbilder': 'GY', 'Systemabsturz': 'YS', 'Rueckruf': 'KL', 'Kontoangriff': 'OA', 'Funkstille': 'II', 'Tarnfeld': 'NH', 'Blackout': 'BB'}
BELEGT = {'Bulldozer': 'DD', '@SystemScan': 'CC', '@OverlordVirus': 'VV', '@ExosuitAbwurf': 'XX'}
AUFRUESTUNGEN = ('Weg1', 'Weg2', 'Weg3', 'Plasmabrand', 'Sparkuppel', 'Sprengfalle', 'Schwebeturbo')
TRUGBILDER = {1: (3, 150, 1), 2: (5, 150, 1), 3: (7, 450, 3)}           # Stufe: Anzahl, Leben, Objekt
#  Solange ein Knopfbild fehlt, steht dieses vorhandene an seiner Stelle
ERSATZ = {'JGMFPunkte': 'JGMServerfarm', 'JGMFHeilung': 'JGMCyborg', 'JGMFPanzerabwurf': 'JGMVanguard', 'JGMFSchienenschlag': 'JGMArtillerie', 'JGMFFeuerleitung': 'JGMRailgunTurm',
          'JGMFOrbitalbatterie': 'JGMSonne', 'JGMFSpulen': 'JGMVanguard', 'JGMFDurchschlag': 'JGMGoliath', 'JGMFGebaeude': 'JGMArtillerie', 'JGMFAngriff': 'JGMAtlas', 'JGMFPlasmabrand': 'JGMAtlas',
          'JGMFBeben': 'JGMAtlas', 'JGMFJagd': 'JGMZenit', 'JGMFVeteran': 'JGMVanguard', 'JGMFNotladung': 'JGMercerSchild', 'JGMFMiniKuppel': 'JGMKuppel', 'JGMFSoforthuelle': 'JGMercerSchild',
          'JGMFRueckschlag': 'JGMVerstaerkung', 'JGMFNotstrom': 'JGMReaktor', 'JGMFEMP': 'JGMZecke', 'JGMFPanzerung': 'JGMGoliath', 'JGMFSchnellfeuer': 'JGMPhalanxTurm', 'JGMFTurmabwurf': 'JGMPhalanxTurm',
          'JGMFBollwerk': 'JGMRailgunTurm', 'JGMFFestung': 'JGMZentrale', 'JGMFNanitenwolke': 'JGMNaniten', 'JGMFPhoenix': 'JGMBulldozer', 'JGMFReparatur': 'JGMNaniten', 'JGMFAbsturz': 'JGMTurm',
          'JGMFBlackout': 'JGMVirus', 'JGMFSpaeh': 'JGMScan', 'JGMFMutation': 'JGMVirus', 'JGMFTrugbilder': 'JGMVanguard', 'JGMFSprengfalle': 'JGMZecke', 'JGMFRueckruf': 'JGMTransporter',
          'JGMFTarnfeld': 'JGMPhantom', 'JGMFGriff': 'JGMZecke', 'JGMFSchuerfen': 'JGMServerfarm', 'JGMFKuehlung': 'JGMServerfarm', 'JGMFRabatt': 'JGMNachschub', 'JGMFKonto': 'JGMNachschub',
          'JGMFDatenraub': 'JGMGhost', 'JGMFFunkstille': 'JGMGhost'}


def stufe(k, i):
    return VORHANDEN.get(k) or VORHANDEN.get(f'{k}{i}') or f'SCIENCE_{N}{k}{i}'


def gibt(g):
    k, i = re.fullmatch(r'(.*?)(\d?)', g).groups()
    if g in VORHANDEN:
        return VORHANDEN[g]
    if k not in KRAFT and k not in ('SystemScan', 'ExosuitAbwurf'):
        fehler(f'{g}: unbekannte Fähigkeit')
    return f'SCIENCE_{N}{k}{i or 1}'


def wissenschaften():
    FE = baum()
    neu = sorted({gibt(g) for f in FE for g in f['tut']['gibt']} - set(VORHANDEN.values()))
    soll = {f'SCIENCE_{N}{k}{i}' for k, w in KRAFT.items() for i in range(1, w[4] + 1)}
    if soll - set(neu):
        fehler(f'Stufen ohne Feld: {sorted(soll - set(neu))}')
    aus = ''.join(felder('Science', n, PrerequisiteSciences='SCIENCE_AMERICA', SciencePurchasePointCost=0, IsGrantable='Yes') for n in neu)
    for f in sorted(FE, key=lambda f: (f['seite'], f['spalte'])):          # Vorgänger zuerst, sonst kennt sie das Spiel nicht
        w = dict(PrerequisiteSciences='SCIENCE_AMERICA' + (f" {F}_{f['vor']}" if f['vor'] else ''), SciencePurchasePointCost=f['preis'], IsGrantable='No', DisplayName=f"SCIENCE:{N}F_{f['k']}",
                 Description=f"SCIENCE:Text{N}F_{f['k']}", ResearchTree='Mercer', ResearchPage=f['seite'], ResearchColumn=f['spalte'], ResearchRow=f['zeile'], ResearchImage=f['bild'])
        if f['seite'] and f['spalte'] == 0:
            w.update(ResearchIsFree='Yes', PointsSpentRequired=AB_PUNKTEN)
        w['ExcludesSciences'] = ' '.join(f'{F}_Weg{s}' for s in (1, 2, 3) if s != f['seite'])
        if f['tut']['gibt']:
            w['GrantsSciences'] = ' '.join(gibt(g) for g in f['tut']['gibt'])
        if f['tut']['frei']:
            w['GrantsUpgrades'] = ' '.join(f['tut']['frei'])
        aus += felder('Science', f"{F}_{f['k']}", **w)[:-5] + ''.join(f'  ResearchEffect = {x}\n' for x in f['tut']['wirkt']) + 'End\n\n'
    eigene = {os.path.exists(os.path.join(HIER, 'Forschung', n)) for n in ('JMFHINT.png', 'JMFSYMB.png')} == {True}
    aus += (f'ResearchTree Mercer\n  Sides = {SEITE}\n  StartPoints = 1\n  PointInterval = {PUNKT_ALLE}\n  Background = {"JMF" if eigene else "JCF"}Hintergrund\n'
            f'  IconPrefix = {"JMF" if eigene else "JCF"}\n  BarColor = R:20 G:12 B:34\n  FrameColor = R:150 G:96 B:235\n')
    for i, (art, n, p, _, _, k) in enumerate(MEILENSTEINE):
        aus += f'  Milestone = {art} {n} {p} RESEARCH:MercerMilestone{i} {k}'.rstrip() + '\n'
    return aus + 'End\n'


def kraefte():
    aus = ''
    for k, (enum, laden, radius, *_) in KRAFT.items():
        w = dict(Enum='SPECIAL_' + enum, ReloadTime=laden * 1000, RequiredScience=stufe(k, 1), PublicTimer='No', SharedSyncedTimer='Yes', ShortcutPower='Yes', AcademyClassify='ACT_SUPERPOWER')
        if radius:
            w['RadiusCursorRadius'] = radius
        ton = {'Nanitenwolke': 'EmergencyRepairActivate', 'Kontoangriff': 'CashHackActivate', 'Schienenschlag': 'JGSonneLaden', 'Orbitalbatterie': 'JGSonneLaden'}.get(k)
        if ton:
            w['InitiateAtLocationSound'] = ton
        if k in ('Schienenschlag', 'Orbitalbatterie', 'Panzerabwurf'):
            w.update(ViewObjectDuration=30000, ViewObjectRange=200)
        aus += felder('SpecialPower', N + k, **w)
    return aus


def module():
    """Die Fähigkeiten in der Kommandozentrale."""
    aus = ''

    def m(art, k, *zeilen):
        nonlocal aus
        aus += f'  Behavior = {art} ModuleTag_JGF{k}\n    SpecialPowerTemplate = {N}{k}\n' + ''.join(f'    {z}\n' for z in zeilen) + '  End\n'

    def ocl(k, wo, *mehr):
        n = KRAFT[k][4]
        m('OCLSpecialPower', k, *(f'UpgradeOCL = {stufe(k, i)} OCL_{N}{k}{i}' for i in range(n, 1, -1)), f'OCL = OCL_{N}{k}1', f'CreateLocation = {wo}', *mehr)

    def eigen(k, aktion, werte, *mehr):
        m('MercerSpecialPower', k, f'Action = {aktion}', *(f'Level = {stufe(k, i)} {w}' for i, w in enumerate(werte, 1)), *mehr)
    schlag = 'MirvTargets = 1', 'MirvRadius = 600', 'MirvMarkRadius = 35'
    m('OCLSpecialPower', 'Schienenschlag', *(f"UpgradeStrikeObject = {stufe('Schienenschlag', i)} {N}Schiene{i}" for i in (3, 2)), f'StrikeObject = {N}Schiene1', *schlag)
    m('OCLSpecialPower', 'Orbitalbatterie', f'StrikeObject = {N}Schiene3', *schlag, 'StrikeLines = 3', 'StrikeSpacing = 45', 'StrikeDelay = 2500')
    ocl('Panzerabwurf', 'CREATE_AT_EDGE_NEAR_SOURCE', 'OCLAdjustPositionToPassable = Yes')
    ocl('Feuerleitung', 'CREATE_AT_LOCATION')
    ocl('Nanitenwolke', 'CREATE_AT_LOCATION')
    ocl('Trugbilder', 'CREATE_AT_LOCATION', 'OCLAdjustPositionToPassable = Yes')
    ocl('Tarnfeld', 'CREATE_AT_LOCATION')
    m('DomeSpecialPower', 'MiniKuppel', 'DomeRadius = 70', 'DomeDuration = 15000', 'EnemyCommandCenterGap = 100')
    m('CashHackSpecialPower', 'Kontoangriff', f"UpgradeMoneyAmount = {stufe('Kontoangriff', 2)} 1000", 'MoneyAmount = 500')
    eigen('Notladung', 'CHARGE_SHIELDS', ('50% 100', '100% 100', '100% 160'), f'TargetFX = {N}FLaden')
    eigen('Festung', 'FORTRESS', ('50% 0',), 'Duration = 20000', f'TargetFX = {N}FFestung')
    eigen('Systemabsturz', 'SHUTDOWN', ('15 60', '20 60', '30 60'), f'TargetFX = {N}FAbsturz')
    eigen('Blackout', 'SHUTDOWN', ('10 200',), f'TargetFX = {N}FAbsturz')
    eigen('Rueckruf', 'RECALL', ('3 100', '6 100'), f'TargetFX = {N}FSprung')
    eigen('Funkstille', 'RADIO_SILENCE', ('30 0',), f'TargetFX = {N}FAbsturz')
    m('OCLSpecialPower', 'Turmabwurf', f'OCL = OCL_{N}Turmabwurf1', 'CreateLocation = CREATE_AT_EDGE_NEAR_SOURCE', f'ReferenceObject = {N}PhalanxTurm')
    for i in (1, 2, 3):
        aus += f'  Behavior = CommandSetUpgrade ModuleTag_JGFWeg{i}\n    CommandSet = {N}ZentraleWeg{i}Set\n    TriggeredBy = Upgrade_{N}Weg{i}\n  End\n'
    return aus


def teil(text, name):
    m = re.search(rf'^Object {name}[ \t]*\n.*?^End\b[^\n]*\n', text, re.S | re.M)
    if not m:
        fehler(f'{name} fehlt')
    return m.group(0)


def umbauten(ini, t):
    """Mercers Einheiten und Gebäude: was die Felder dort brauchen."""
    def baue_um(name, wie):
        nonlocal t
        alt = teil(t, N + name)
        t = t.replace(alt, wie(alt).rstrip('\n') + '\n', 1)

    def zentrale(s):
        s = dran(s, module())
        s = ersetze(s, r'^(    OCL = OCL_JudgementSystemScan)$', f'    UpgradeOCL = SCIENCE_{N}SystemScan3 OCL_{N}SystemScan3\n    UpgradeOCL = SCIENCE_{N}SystemScan2 OCL_{N}SystemScan2' + r'\n\1')
        return ersetze(s, r'^(    OCL = OCL_JudgementExosuitAbwurf)$', f'    UpgradeOCL = SCIENCE_{N}ExosuitAbwurf3 OCL_{N}ExosuitAbwurf3\n    UpgradeOCL = SCIENCE_{N}ExosuitAbwurf2 OCL_{N}ExosuitAbwurf2' + r'\n\1')

    def kuppel(s):
        s = ersetze(s, r'^(  EnergyProduction[^\n]*\n)', r'\1  EnergyBonus = 4\n')
        return dran(s, f'  Behavior = PowerPlantUpgrade ModuleTag_JGFSpar\n    TriggeredBy = Upgrade_{N}Sparkuppel\n  End')

    def phantom(s):
        s = ersetze(s, r'^(  Locomotor[ \t]*=[ \t]*SET_NORMAL[ \t][^\n]*\n)', rf'\1  Locomotor = SET_NORMAL_UPGRADED {N}PhantomSchnellLocomotor' + '\n')
        return dran(s, f'  Behavior = LocomotorSetUpgrade ModuleTag_JGFTurbo\n    TriggeredBy = Upgrade_{N}Schwebeturbo\n  End')

    def atlas(s):
        s = waffen_neu(s, ('None', [f'Weapon = PRIMARY {N}AtlasPlasma']), ('PLAYER_UPGRADE', [f'Weapon = PRIMARY {N}AtlasPlasmaBrand']))
        return dran(s, f'''  Behavior = WeaponSetUpgrade ModuleTag_JGFBrand
    TriggeredBy = Upgrade_{N}Plasmabrand
  End
  Behavior = StompUpdate ModuleTag_JGFBeben
    Weapon = {N}Bebenschritt
    Delay = 700
  End''')
    for name, wie in (('Zentrale', zentrale), ('Schildkuppel', kuppel), ('Phantom', phantom), ('Atlas', atlas)):
        baue_um(name, wie)
    #  In der geschlossenen Panzerkapsel ist der Vanguard nicht zu sehen
    baue_um('Vanguard', lambda s: ersetze(s, r'^(    ConditionState = REALLYDAMAGED RUBBLE\n)', '    ConditionState = FREEFALL\n      Model = NONE\n    End\n    ConditionState = PARACHUTING\n      Model = NONE\n    End\n' + r'\1'))
    t, n = re.subn(r'^(    ShieldNeedsUpgrade = Yes\n)', rf'\1    ShieldBurstWeapon = {N}Rueckschlag' + '\n', t, flags=re.M)
    if n < 20:
        fehler(f'nur {n} Schilde')
    return t


def objekte(ini, t):
    aus = ''
    scan = open(os.path.join(HIER, 'Object', 'MercerScan.ini'), encoding='utf-8').read()
    scan = re.sub(r'[ \t]*;[^\n]*', '', scan[scan.index('Object JudgementSystemScan'):])
    for i, radius, zeit in ((2, 450, 20000), (3, 450, 80000)):
        s = scan.replace('Object JudgementSystemScan', f'Object {N}SystemScan{i}', 1)
        aus += setze(setze(setze(s, 'VisionRange', radius), 'ShrinkDelay', zeit - 2000), 'ScanTime', zeit).strip() + '\n\n'

    def marke(von, name, **w):
        s = ersetze(original(ini, 'Object', von), r'^Object[ \t]+\S+', f'Object {N}{name}')
        for k, x in w.items():
            s = setze(s, k, x)
        return s + '\n'
    for i, menge in ((1, 100), (2, 200), (3, 300)):
        s = marke('RepairVehiclesInArea_InvisibleMarker_Level1', f'Nanitenwolke{i}', HealingAmount=menge)
        aus += ersetze(s, r'^(    KindOf[ \t]*=)[^\n]*', r'\1 VEHICLE' + (' INFANTRY' if i == 3 else ''))
    s = marke('Frenzy_InvisibleMarker_Level1', 'Feuerleitung', BonusDuration=20000, BonusRange=150, BonusConditionType='FIRE_CONTROL')
    aus += ersetze(s, r'^    ForbiddenAffectKindOf[^\n]*\n', '')
    s = marke('GPSScrambler_InvisibleMarker', 'Tarnfeld')
    aus += ersetze(s, r'^(    KindOf[ \t]*=)[^\n]*', r'\1 VEHICLE\n    StealthTime = 20000')
    for i, laenge in ((1, 160), (2, 240), (3, 240)):
        aus += f'''Object {N}Schiene{i}
  Draw = W3DModelDraw ModuleTag_01
    DefaultConditionState
      Model = NONE
    End
  End
  EditorSorting = SYSTEM
  KindOf = NO_COLLIDE UNATTACKABLE IMMOBILE
  Body = ImmortalBody ModuleTag_02
    MaxHealth = 100.0
    InitialHealth = 100.0
  End
  Behavior = StrikePathUpdate ModuleTag_03
    Speed = 55
    MinLength = {laenge}
    MaxLength = {laenge}
    Height = 420
    Weapon = {N}Orbitalschuss{3 if i == 3 else 1}
    WeaponDelay = 200
    WeaponFX = {N}SchieneArtillerieTreffer
  End
  Geometry = CYLINDER
  GeometryMajorRadius = 1.0
  GeometryMinorRadius = 1.0
  GeometryHeight = 1.0
  GeometryIsSmall = Yes
End

'''
    #  Panzerkapsel: die Landekapsel in groß
    kapsel, offen = teil(t, N + 'Kapsel'), teil(t, N + 'KapselOffen')
    s = kapsel.replace(f'Object {N}Kapsel\n', f'Object {N}Panzerkapsel\n  Scale = 1.9\n', 1).replace(f'OCL_{N}Kapsel', f'OCL_{N}Panzerkapsel')
    aus += ersetze(s, r'^(    AllowInsideKindOf[ \t]*=)[^\n]*', r'\1 INFANTRY VEHICLE PARACHUTABLE') + '\n'
    aus += offen.replace(f'Object {N}KapselOffen\n', f'Object {N}PanzerkapselOffen\n  Scale = 1.9\n', 1) + '\n'
    #  Das Paket in der Kapsel wird nach der Landung zum Turm
    aus += f'''Object {N}Turmpaket
  Draw = W3DModelDraw ModuleTag_01
    DefaultConditionState
      Model = NONE
    End
  End
  Side = {SEITE}
  EditorSorting = SYSTEM
  TransportSlotCount = 1
  KindOf = PARACHUTABLE NO_COLLIDE UNATTACKABLE
  Body = ActiveBody ModuleTag_02
    MaxHealth = 100.0
    InitialHealth = 100.0
  End
  Behavior = PhysicsBehavior ModuleTag_03
    Mass = 50.0
  End
  Behavior = HeightDieUpdate ModuleTag_04
    TargetHeight = 12.0
    TargetHeightIncludesStructures = No
    OnlyWhenMovingDown = No
    SnapToGroundOnDeath = Yes
    InitialDelay = 1000
  End
  Behavior = DestroyDie ModuleTag_05
  End
  Behavior = CreateObjectDie ModuleTag_06
    CreationList = OCL_{N}TurmAusKapsel
  End
  Geometry = CYLINDER
  GeometryMajorRadius = 5.0
  GeometryMinorRadius = 5.0
  GeometryHeight = 5.0
  GeometryIsSmall = Yes
End

'''
    #  Trugbild: sieht aus und klingt wie der Vanguard, macht keinen Schaden, zählt nirgends mit und löst sich nach 60 s auf
    s = teil(t, N + 'Vanguard')
    s = ohne_block(s, r'Behavior\s*=\s*(?:SlowDeathBehavior|DestroyDie|FXListDie|CreateObjectDie|CreateCrateDie|EjectPilotDie|ShieldUpgrade|ProductionUpdate|TransitionDamageFX|FlammableUpdate)\b')
    s = ohne_block(s, r'Prerequisites\b', 1)
    s = waffen_neu(s, ('None', [f'Weapon = PRIMARY {N}TrugbildKanone']))
    s = re.sub(r'^    Shield\w+[^\n]*\n', '', s, flags=re.M).replace(' SCORE', '', 1)
    s = setze(setze(s, 'BuildCost', 0), 'CommandSet', f'{N}TrugbildSet')
    s = re.sub(r'^(  (?:ExperienceValue|ExperienceRequired)[ \t]*=)[^\n]*', r'\1 0 0 0 0', s, flags=re.M)
    s = re.sub(r'^  IsTrainable[^\n]*\n', '', s, flags=re.M)
    s = dran(s, f'''  IsTrainable = No
  Behavior = LifetimeUpdate ModuleTag_JGTDauer
    MinLifetime = 60000
    MaxLifetime = 60000
  End
  Behavior = DestroyDie ModuleTag_JGTWeg
  End
  Behavior = FXListDie ModuleTag_JGTBild
    DeathFX = {N}FTrugbildTod
  End
  Behavior = FireWeaponWhenDeadBehavior ModuleTag_JGTFalle
    DeathWeapon = {N}Sprengfalle
    StartsActive = No
    TriggeredBy = Upgrade_{N}Sprengfalle
  End''')
    for i, leben in ((1, TRUGBILDER[1][1]), (3, TRUGBILDER[3][1])):
        u = s.replace(f'Object {N}Vanguard\n', f'Object {N}Trugbild{i}\n', 1)
        aus += setze(setze(u, 'MaxHealth', f'{leben}.0'), 'InitialHealth', f'{leben}.0') + '\n'
    return aus


def listen(ini, t):
    m = re.search(r'^ObjectCreationList OCL_JudgementExosuitAbwurf\n.*?^End\b', t, re.S | re.M)
    if not m:
        fehler('Exosuit-Abwurf fehlt')

    def abwurf(name, was, **w):
        s = ersetze(m.group(0), r'^ObjectCreationList[ \t]+\S+', f'ObjectCreationList OCL_{N}{name}')
        s = setze(s, 'Payload', f'{N}{was}')
        for k, x in w.items():
            s = setze(s, k, x)
        return s + '\n\n'
    aus = abwurf('ExosuitAbwurf2', 'Titan 4', DeliveryDistance=155) + abwurf('ExosuitAbwurf3', 'Titan 5', DeliveryDistance=180)
    for i, n in ((1, 2), (2, 3)):
        aus += abwurf(f'Panzerabwurf{i}', f'Vanguard {n}', PutInContainer=N + 'Panzerkapsel', DropDelay=600, DeliveryDistance=60 + 50 * i)
    aus += abwurf('Turmabwurf1', 'Turmpaket 1', DeliveryDistance=60, DeliveryDecalRadius=25)
    da = lambda name, was, *mehr: f'ObjectCreationList OCL_{N}{name}\n  CreateObject\n    ObjectNames = {N}{was}\n    ' + '\n    '.join(('Count = 1', *mehr)) + '\n  End\nEnd\n\n'
    aus += da('Panzerkapsel', 'PanzerkapselOffen', 'Disposition = LIKE_EXISTING') + da('TurmAusKapsel', 'PhalanxTurm', 'Disposition = LIKE_EXISTING')
    aus += ''.join(da(f'{k}', k) for k in ('SystemScan2', 'SystemScan3', 'Nanitenwolke1', 'Nanitenwolke2', 'Nanitenwolke3')) + da('Feuerleitung1', 'Feuerleitung') + da('Tarnfeld1', 'Tarnfeld')
    for i, (n, _, o) in TRUGBILDER.items():
        aus += da(f'Trugbilder{i}', f'Trugbild{o}', 'SpreadFormation = Yes', 'MinDistanceAFormation = 36.0', 'MinDistanceBFormation = 44.0', 'MaxDistanceFormation = 200.0', 'FadeIn = Yes', 'FadeTime = 1200',
                  'DiesOnBadLand = Yes').replace('Count = 1', f'Count = {n}')
    return aus


def waffen(t):
    def kopie(von, neu, *paare):
        m = re.search(rf'^Weapon {N}{von}[ \t]*\n.*?^End\b', t, re.S | re.M)
        s = m.group(0).replace(f'Weapon {N}{von}', f'Weapon {N}{neu}', 1)
        for k, w in paare:
            s = setze(s, k, w) if re.search(rf'^\s*{k}[ \t]*=', s, re.M) else dran(s, f'  {k} = {w}')
        return s + '\n\n'
    einmal = dict(AttackRange='1000.0', DamageType='EXPLOSION', DeathType='EXPLODED', WeaponSpeed=999999, DelayBetweenShots=0, ClipSize=1, ClipReloadTime=0, AutoReloadsClip='No')
    aus = kopie('VanguardKanone', 'TrugbildKanone', ('PrimaryDamage', '0.0')) + kopie('AtlasPlasma', 'AtlasPlasmaBrand', ('ProjectileDetonationOCL', 'OCL_FireFieldSmall'))
    for i, a, b in ((1, 120, 50), (3, 180, 75)):
        aus += felder('Weapon', f'{N}Orbitalschuss{i}', PrimaryDamage=f'{a}.0', PrimaryDamageRadius='18.0', SecondaryDamage=f'{b}.0', SecondaryDamageRadius='35.0', RadiusDamageAffects=ALLE,
                      FireSound='JGRailgunShot', PierceTargets=1, PierceDistance='0.0', RailBeamWidth='1.8', MinTargetPitch=-90, MaxTargetPitch=90, **einmal)
    aus += felder('Weapon', N + 'Sprengfalle', PrimaryDamage='150.0', PrimaryDamageRadius='15.0', SecondaryDamage='60.0', SecondaryDamageRadius='40.0', RadiusDamageAffects='ENEMIES', FireFX=N + 'ZeckeKnallFeuer', **einmal)
    aus += felder('Weapon', N + 'Rueckschlag', PrimaryDamage='60.0', PrimaryDamageRadius='45.0', RadiusDamageAffects='ENEMIES NOT_AIRBORNE', FireFX=N + 'FRueckschlag', **einmal)
    return aus + felder('Weapon', N + 'Bebenschritt', PrimaryDamage='30.0', PrimaryDamageRadius='28.0', RadiusDamageAffects='ENEMIES NOT_AIRBORNE', FireFX=N + 'FBeben',
                        **{**einmal, 'DamageType': 'SMALL_ARMS', 'DeathType': 'NORMAL'})


def effekte():
    """Teilchen und Wirkungen der Fähigkeiten, alles Leuchtende in der Farbe des Spielers."""
    from mercer_effekte import _licht, _liste, _ton
    from mercer_effekte import partikel as roh
    import functools
    p, liste = functools.partial(roh, wer='F'), functools.partial(_liste, wer='F')
    staub = (((196, 178, 148), 0), ((170, 156, 134), 30))
    teile = (
        p('Ring', 'JGMRing', True, leben=(12, 14), groesse=(8, 11), wuchs=3.6, wuchsdaempfung=0.93, alpha=((0.9, 0), (0.5, 6), (0, 14)))
        + p('Schein', 'JGMBlende', True, leben=(16, 20), groesse=(40, 48), wuchs=1.2, alpha=((0.7, 0), (0.4, 8), (0, 20)))
        + p('Bogen', 'JGMBlitze', True, leben=(3, 5), system=24, groesse=(16, 30), wuchs=1, alpha=((1, 0), (0.2, 2), (0.8, 3), (0, 5)), pause=(2, 4), kugel=12)
        + p('Funken', 'EXFuzzyDot', True, leben=(18, 32), groesse=(1.3, 2.4), alpha=((1, 0), (1, 16), (0, 32)), anzahl=(14, 20), tempo=((-1.4, 1.4), (-1.4, 1.4), (0.8, 3.0)), kugel=8, bremse=0.96, schwer=0.05)
        + p('Aufstieg', 'EXFuzzyDot', True, leben=(26, 40), system=20, groesse=(1.4, 2.6), alpha=((0, 0), (1, 6), (0, 40)), anzahl=3, tempo=((-0.1, 0.1), (-0.1, 0.1), (0.5, 1.3)), zylinder=(14, 4))
        + p('Dunkel', 'JGMBlitze', True, leben=(3, 6), system=150, groesse=(20, 46), wuchs=1, alpha=((1, 0), (0.1, 2), (0.7, 3), (0, 6)), pause=(5, 16), kugel=26)
        + p('Rauch', 'EXSmokePuf07', shader='ALPHA', leben=(40, 70), system=120, groesse=(6, 10), wuchs=0.5, alpha=((0, 0), (0.4, 8), (0, 70)), farben=(((70, 68, 72), 0),), pause=(6, 10), kugel=12, tempo=((-0.1, 0.1), (-0.1, 0.1), (0.4, 0.9)), dreh=0.02)
        + p('Staub', 'EXSmokePuff', shader='ALPHA', leben=(24, 42), groesse=(5, 8), wuchs=0.7, wuchsdaempfung=0.95, alpha=((0, 0), (0.42, 4), (0, 42)), farben=staub, anzahl=(7, 9), tempo=((-1.9, 1.9), (-1.9, 1.9), (0.1, 0.5)), kugel=4, bremse=0.91, dreh=0.04)
        + p('Boden', 'JGMRing', True, leben=(9, 11), groesse=(8, 10), wuchs=3.4, wuchsdaempfung=0.92, alpha=((0.55, 0), (0.25, 5), (0, 11)))
        + p('Aufloesen', 'JGMFunken', True, leben=(8, 14), system=8, groesse=(12, 26), wuchs=0.8, alpha=((1, 0), (0.5, 7), (0, 14)), anzahl=2, pause=(1, 2), kugel=13))
    ruck = 'ViewShake', dict(Type='SUBTLE')
    return teile, (
        liste('Laden', _ton('JGSonneLaden'), _licht(70, 420, 190), 'Schein', 'Ring', 'Aufstieg', 'Bogen')
        + liste('Festung', _licht(90, 700, 170), 'Schein', 'Ring', 'Aufstieg')
        + liste('Absturz', _ton('JGZeckeKnall'), _licht(120, 380, 210), 'Schein', 'Ring', 'Dunkel', 'Funken', 'Rauch')
        + liste('Sprung', _ton('JGFressHeraus'), _licht(110, 420, 220), 'Schein', 'Ring', 'Bogen', 'Funken')
        + liste('TrugbildTod', _ton('JGFressBiss'), _licht(60, 240, 160), 'Aufloesen', 'Funken')
        + liste('Rueckschlag', _ton('JGZeckeKnall'), _licht(130, 340, 220), ruck, 'Schein', 'Ring', 'Bogen', 'Funken')
        + liste('Beben', ruck, 'Staub', 'Boden'))


def knoepfe():
    FE = baum()
    bild = {k: next(f['bild'] for f in FE if (k + '1') in f['tut']['gibt'] or k in f['tut']['gibt']) for k in KRAFT}
    aus = ''
    for k, (_, _, _, kreis, n, ziel, *_) in KRAFT.items():
        for endung, befehl in (('', 'SPECIAL_POWER'), ('Leiste', 'SPECIAL_POWER_FROM_SHORTCUT')):
            w = dict(Command=befehl, SpecialPower=N + k, Options='NEED_SPECIAL_POWER_SCIENCE' + {'ORT': ' ' + KREIS, 'GEGNER': ' NEED_TARGET_ENEMY_OBJECT CONTEXTMODE_COMMAND', 'KEINS': ''}[ziel],
                     Science=' '.join(stufe(k, i) for i in range(1, n + 1)), TextLabel=f'CONTROLBAR:{N}{k}', ButtonImage=bild[k], ButtonBorderType='ACTION', DescriptLabel=f'CONTROLBAR:ToolTip{N}{k}')
            if kreis:
                w['RadiusCursorType'] = KREISGROESSE[kreis]
            if ziel == 'GEGNER':
                w['CursorName'] = 'Hack'
            if ziel != 'KEINS':
                w['InvalidCursorName'] = 'GenericInvalid'
            aus += felder('CommandButton', f'Command_{N}{k}{endung}', **w)
    return aus


def leisten():
    aus = ''.join(leiste(f'ZentraleWeg{i}', {**p, 13: 'Command_SetRallyPoint', 14: 'Command_Sell'}) for i, p in WEGLEISTEN.items())
    return aus + leiste('Trugbild', {11: 'Command_AttackMove', 13: 'Command_Guard', 14: 'Command_Stop'})


def bilder():
    da = {n[:-4] for n in os.listdir(os.path.join(HIER, 'Bilder'))}
    aus = ''
    for b in sorted({f['bild'] for f in baum()} - da):
        if ERSATZ.get(b) not in da:
            fehler(f'Bild {b} fehlt und hat keinen Ersatz')
        aus += f'MappedImage {b}\n  Texture = {ERSATZ[b]}.tga\n  TextureWidth = 256\n  TextureHeight = 256\n  Coords = Left:0 Top:0 Right:256 Bottom:204\n  Status = MIPMAPPED\nEnd\n\n'
    return aus


def texte():
    z = ['# Label = Deutsch | Englisch   (Mercers Forschung, erzeugt von: python mercer_forschung.py)', 'RESEARCH:MercerPage0 = Grundlagen | Basics', 'RESEARCH:MercerPage1 = Railgun | Railgun',
         'RESEARCH:MercerPage2 = Aegis | Aegis', 'RESEARCH:MercerPage3 = Netzwerk | Network', 'MESSAGE:JudgementRadioSilence = Funkstille! Das Radar fällt %d Sekunden lang aus. | Radio silence! The radar is out for %d seconds.']
    z += [f'RESEARCH:MercerMilestone{i} = {t} | {e}' for i, (_, _, _, t, e, _) in enumerate(MEILENSTEINE)]
    for f in baum():
        z += [f"SCIENCE:{N}F_{f['k']} = {f['name']} | {f['en']}", f"SCIENCE:Text{N}F_{f['k']} = {f['text']} | {f['text_en']}"]
    for weg, plaetze in WEGLEISTEN.items():
        for s in (0, 1):
            tasten = [(BELEGT.get(p) or TASTEN[p[1:]])[s] for p in plaetze.values()]
            if len(set(tasten)) != len(tasten):
                fehler(f'Weg {weg}: Taste doppelt {tasten}')

    def mit_taste(name, taste):
        i = name.upper().find(taste)
        return name[:i] + '&' + name[i:] if i >= 0 else fehler(f'{name}: kein {taste}')
    for k, w in KRAFT.items():
        z += [f'CONTROLBAR:{N}{k} = {mit_taste(w[6][0], TASTEN[k][0])} | {mit_taste(w[6][1], TASTEN[k][1])}', f'CONTROLBAR:ToolTip{N}{k} = {w[7][0]} | {w[7][1]}']
    return '\n'.join(z) + '\n'


def ki(text):
    """Computergegner: je Weg eine Liste (KI-Persönlichkeit). Die alten Listen bleiben dahinter, denn in der Herausforderung gelten die Ränge."""
    FE = baum()
    nach = {f['k']: f for f in FE}

    def weg(k):
        return (weg(nach[k]['vor']) if nach[k]['vor'] else []) + [k]
    m = re.search(rf'^  SideInfo {SEITE}\n.*?^  End\n', text, re.S | re.M)
    b = m.group(0)
    alt = [re.findall(r'^\s*Science\s*=\s*(\S+)', s, re.M) for s in re.findall(r'^    SkillSet\d.*?^    End', b, re.S | re.M)]
    neu = ''
    for seite, start, ziele in ((1, ('Montagestrasse', 'Servernetz', 'Kondensatoren'), ('Exosuit1', 'Schiene1', 'Spulen', 'Schiene2', 'Panzerabwurf1', 'Schnelllader', 'Sonne', 'SuperMech', 'Schiene3', 'Totalangriff', 'Orbitalbatterie')),
                                (2, ('Kondensatoren', 'Servernetz', 'Geruest'), ('Schilde1', 'Notladung1', 'MiniKuppel', 'Turmbau', 'Nanitenwolke1', 'Festung', 'Soforthuelle', 'SchwereTuerme', 'Schilde2', 'Nanitenwolke3', 'Dauerkuppel')),
                                (3, ('Servernetz', 'SystemScan', 'Montagestrasse'), ('Marktdaten', 'Trugbilder1', 'Systemabsturz1', 'Schuerfprogramm', 'Kontoangriff1', 'Serverkuehlung', 'Virus', 'Trugbilder3', 'Kontoangriff2', 'Systemabsturz3', 'Blackout'))):
        folge = [k for z in start + ziele for k in weg(z)] + [f['k'] for f in sorted(FE, key=lambda f: f['spalte']) if f['seite'] == seite]
        liste = [f'{F}_{k}' for k in dict.fromkeys(folge)] + alt[(seite - 1) % len(alt)]
        if len(liste) > 64:
            fehler(f'{len(liste)} Einträge für die KI, Platz ist für 64 (AI.h)')
        neu += f'    SkillSet{seite}\n' + ''.join(f'      Science = {w}\n' for w in liste) + '    End\n'
    b2 = re.sub(r'^    SkillSet\d.*?^    End\n', '', b, flags=re.S | re.M)
    return text.replace(b, b2[:b2.rindex('  End')] + neu + '  End\n', 1)


def build_files(ini, dateien):
    kopf = '; Erzeugt von GameData/Judgement/mercer_forschung.py. Hier nichts ändern.\n\n'
    general = lambda ordner: f'Data\\INI\\{ordner}\\JudgementMercerGeneral.ini'
    aus = {general('Object'): umbauten(ini, dateien[general('Object')])}
    t = aus[general('Object')]
    #  Auch der Panzer vom eroberten Verstärkungsfeld kommt in der Kapsel
    o = dateien[general('ObjectCreationList')]
    pad = re.search(rf'^ObjectCreationList OCL_{N}Verstaerkung\n.*?^End\b', o, re.S | re.M).group(0)
    aus[general('ObjectCreationList')] = o.replace(pad, setze(setze(pad, 'PutInContainer', N + 'Panzerkapsel'), 'ParachuteDirectly', 'No'), 1)
    #  Kurzwahl: alles, was es gibt; angezeigt wird nur, was der Spieler hat
    c = dateien[general('CommandSet')]
    kurz = re.search(rf'^CommandSet {N}KurzwahlSet\n.*?^End\n', c, re.S | re.M).group(0)
    aus[general('CommandSet')] = c.replace(kurz, kurz[:-4] + ''.join(f'  {i} = Command_{N}{k}Leiste\n' for i, k in enumerate(KRAFT, 5)) + 'End\n', 1)
    l = dateien[general('Locomotor')]
    schnell = re.search(rf'^Locomotor {N}PhantomLocomotor[ \t]*\n.*?^End\b', l, re.S | re.M).group(0).replace('PhantomLocomotor', 'PhantomSchnellLocomotor', 1)
    tempo = {k: float(re.search(rf'^\s*{k}\s*=\s*([\d.]+)', schnell, re.M).group(1)) for k in ('Speed', 'SpeedDamaged')}
    for k, w in tempo.items():
        schnell = setze(schnell, k, f'{w * 1.15:.1f}')
    teile, wirkungen = effekte()
    neu = {'Science': wissenschaften(), 'SpecialPower': kraefte(), 'Object': objekte(ini, t), 'ObjectCreationList': listen(ini, aus[general('ObjectCreationList')]), 'Weapon': waffen(dateien[general('Weapon')]),
           'Locomotor': schnell + '\n', 'ParticleSystem': teile, 'FXList': wirkungen, 'CommandButton': knoepfe(), 'CommandSet': leisten(), 'MappedImages\\HandCreated': bilder(),
           'Upgrade': ''.join(felder('Upgrade', f'Upgrade_{N}{u}', Type='PLAYER', BuildTime='1.0', BuildCost=0) for u in AUFRUESTUNGEN)}
    from mercer_general import pruefe, texte_pruefen
    pruefe({**{k: w for k, w in neu.items() if k != 'MappedImages\\HandCreated'}, 'umgebaut': t}, {**dateien, 'neu': '\n'.join(neu.values())}, ini)
    texte_pruefen(neu)
    aus.update({f'Data\\INI\\{ordner}\\JudgementMercerForschung.ini': kopf + inhalt for ordner, inhalt in neu.items()})
    if 'JMFHintergrund' in neu['Science']:
        import pngtga
        eintraege = ''
        eintrag = lambda n, d, x, y, b, h, tb, th: f'MappedImage {n}\n  Texture = {d}\n  TextureWidth = {tb}\n  TextureHeight = {th}\n  Coords = Left:{x} Top:{y} Right:{x + b} Bottom:{y + h}\n  Status = NONE\nEnd\n\n'
        for d in ('JMFHINT', 'JMFSYMB'):
            with open(os.path.join(HIER, 'Forschung', d + '.png'), 'rb') as f:
                aus[f'Art\\Textures\\{d}.tga'] = pngtga.tga(*pngtga.read_png(f.read()))
        eintraege += eintrag('JMFHintergrund', 'JMFHINT.tga', 0, 0, 2048, 1024, 2048, 1024)
        for i, n in enumerate(('Punkt', 'Haken', 'Doktrin-1', 'Doktrin0', 'Doktrin1', 'Doktrin2', 'Doktrin3')):
            eintraege += eintrag('JMF' + n, 'JMFSYMB.tga', i * 128 + 2, 2, 124, 124, 1024, 128)
        aus['Data\\INI\\MappedImages\\HandCreated\\JudgementMercerForschung.ini'] += eintraege
    return aus


if __name__ == '__main__':
    ziel = os.path.join(HIER, 'Texte', 'MercerForschung.txt')
    with open(ziel, 'w', encoding='utf-8', newline='\n') as f:
        f.write(texte())
    print(ziel, len(texte().splitlines()), 'Zeilen')
