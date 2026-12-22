"""Forschung statt Generalsränge für die GLA: Wissenschaften, Baum, neue Fähigkeiten, Knöpfe und Texte aus gla_forschung_baum.py.

Das Programm (Science.h, Player.cpp, ResearchWindow.cpp) liest den Block ResearchTree und die Research-Felder der Wissenschaften.
In Kampagne und Herausforderung bleiben die Ränge, dort sind die neuen Einheiten von Anfang an frei (FallbackSciences).
Die Bilder JGF... liegen in GlaPanzerZH.big, gebaut von scripts/models/gla_forschung/bilder.py.
"""
import re

from gla_forschung_baum import AB_PUNKTEN, BAUM, GENERAELE, MEILENSTEINE, PUNKT_ALLE, SEITEN, englisch, felder
from gla_infanterie import TRUPPE, ersetze
from gla_luft import SPEZIAL as FLUGZEUG, original
from gla_panzer import PANZER

SIDE = {'': 'GLA', 'Chem_': 'GLAToxinGeneral', 'Slth_': 'GLAStealthGeneral', 'Demo_': 'GLADemolitionGeneral'}
W = 'SCIENCE_FS_GLA_'
FREI = ('Kommando', 'Super', 'Flug')
MEILE_EN = {'Einheiten gebaut': '{} units built', 'Kaserne gebaut': 'Barracks built', 'Flugplatz gebaut': 'Airfield built', 'Scud-Sturm gebaut': 'Scud Storm built',
            'Zwei Nachschublager': 'Two supply stashes', '5 Stellungen': '5 base defenses', '10 Stellungen': '10 base defenses',
            '$ verdient': '${} earned', 'Einheiten zerstört': '{} units destroyed', 'Gebäude zerstört': '{} buildings destroyed',
            'Gebäude eingenommen': '{} buildings captured', 'Erstes Gebäude zerstört': 'First building destroyed',
            'Erstes Gebäude eingenommen': 'First building captured', 'Waffenhändler gebaut': 'Arms dealer built',
            'Palast gebaut': 'Palace built', 'Schwarzmarkt gebaut': 'Black market built'}

#  Neue Fähigkeiten: Enum (für die GLA sonst frei), Nachladen in s, Radius, Zeiger, Bild, (Name de, en), (Text de, en), nur für den General
KRAFT = {
    'Spaeher': ('SPECIAL_FRENZY', 120, 50, 'FRIENDLY_SPECIALPOWER', 'SSCamoflage', ('Hinterhalt-Späher', 'Ambush Scouts'),
                ('Tarnt Infanterie in einem kleinen Gebiet für 40 Sekunden.', 'Hides infantry in a small area for 40 seconds.'), None),
    'Moerser': ('SPECIAL_ARTILLERY_BARRAGE', 180, 100, 'OFFENSIVE_SPECIALPOWER', 'SSBarrage', ('Mörserschlag', 'Mortar Strike'),
                ('Mörsergranaten auf ein Ziel.', 'Mortar shells on a target.'), None),
    'Fallen': ('SPECIAL_CRATE_DROP', 240, 90, 'FRIENDLY_SPECIALPOWER', 'SUBBTrap', ('Fallenfeld', 'Trap Field'),
               ('Verlegt mehrere Sprengfallen auf einmal.', 'Places several demo traps at once.'), None),
    'Scudsalve': ('SPECIAL_CARPET_BOMB', 300, 150, 'SCUDSTORM', 'SSScudStorm', ('Scud-Salve', 'Scud Salvo'),
                  ('Sechs Scud-Raketen auf ein Ziel.', 'Six Scud missiles on one target.'), ''),
    'Geister': ('SPECIAL_TERROR_CELL', 300, 60, 'AMBUSH', 'SSKnifeAttack', ('Geisterangriff', 'Ghost Attack'),
                ('Schattenkämpfer tauchen an einer Stelle auf.', 'Shadow fighters appear at a chosen place.'), 'Slth_'),
    'Teppich': ('SPECIAL_NAPALM_STRIKE', 300, 200, 'OFFENSIVE_SPECIALPOWER', 'SSExplosiveBombTruck', ('Sprengteppich', 'Demolition Carpet'),
                ('Eine riesige Kette von Explosionen.', 'A huge chain of explosions.'), 'Demo_'),
}
STUFEN = {'Moerser': (5, 9, 14), 'Fallen': (3, 5, 8)}
PLATZ = {'Spaeher': 9, 'Moerser': 10, 'Fallen': 11, 'Scudsalve': 3, 'Geister': 3, 'Teppich': 3}    # in der Kommandozentrale


def kraefte(v):
    return [k for k, w in KRAFT.items() if w[7] is None or w[7] == v]


def wissen(f, v):
    return W + f['k'] + ('_' + (v or 'GLA_')[:-1] if f['eigen'] else '')


def gibt(tut, v):
    """Wissenschaften, die ein Feld mitbringt; höhere Stufen bringen die niedrigeren mit."""
    g = tut.get('gibt')
    if not g:
        return []
    if g in FREI:
        return [W + g]
    m = re.fullmatch(r'(\D+)(\d)', g)
    stufen = [m[1] + str(i) for i in range(1, int(m[2]) + 1)] if m else [g]
    aus = []
    for s in stufen:
        if re.sub(r'\d', '', s) in KRAFT:
            aus.append(W + 'Kraft' + s)
        elif s.startswith('Ambush'):
            aus.append('SCIENCE_Rebel' + s)
        elif v == 'Slth_' and s.startswith('EmergencyRepair'):
            aus.append('Early_SCIENCE_' + s)
        elif v == 'Slth_' and s == 'GPSScrambler':
            aus.append('Slth_SCIENCE_' + s)
        else:
            aus.append('SCIENCE_' + s)
    return aus


def aufzaehlung():
    """Alle Felder ohne Doppelte: (Feld, Generäle, Wissenschaft, Vorgänger)."""
    aus, bekannt = [], {}
    for v in GENERAELE:
        F = felder(v)
        nach = {f['k']: f for f in F}
        for f in sorted(F, key=lambda f: (f['seite'], f['spalte'])):
            name = wissen(f, v)
            mit = gibt(f['tut'], v)
            if name in bekannt:
                e = bekannt[name]
                e['gibt'].setdefault(tuple(mit), []).append(v)
                e['v'].append(v)
                continue
            e = bekannt[name] = dict(f=f, v=[v], name=name, vor=wissen(nach[f['vor']], v) if f['vor'] else None, gibt={tuple(mit): [v]})
            aus.append(e)
    return aus


def wissenschaften():
    aus = ''
    alle = aufzaehlung()
    doktrin = {s: f'{W}{s}Doktrin' for s in (1, 2, 3)}
    for n in FREI:
        aus += f'Science {W}{n}\n  PrerequisiteSciences = SCIENCE_GLA\n  SciencePurchasePointCost = 0\n  IsGrantable = Yes\nEnd\n\n'
    for k in KRAFT:
        for i in range(1, len(STUFEN[k]) + 1) if k in STUFEN else ('',):
            aus += f'Science {W}Kraft{k}{i}\n  PrerequisiteSciences = SCIENCE_GLA\n  SciencePurchasePointCost = 0\n  IsGrantable = Yes\nEnd\n\n'
    for e in alle:
        f = e['f']
        wahl = f['seite'] and f['spalte'] == 0
        aus += f"Science {e['name']}\n  PrerequisiteSciences = SCIENCE_GLA{' ' + e['vor'] if e['vor'] else ''}\n  SciencePurchasePointCost = {f['preis']}\n"
        aus += f"  IsGrantable = No\n  DisplayName = SCIENCE:{e['name'][8:]}\n  Description = SCIENCE:Text{e['name'][8:]}\n"
        aus += f"  ResearchTree = GLA\n  ResearchPage = {f['seite']}\n  ResearchColumn = {f['spalte']}\n  ResearchRow = {f['zeile']}\n  ResearchImage = {f['bild']}\n"
        if f['eigen']:
            aus += f"  ResearchSides = {' '.join(SIDE[v] for v in e['v'])}\n"
        if wahl:
            aus += f'  ResearchIsFree = Yes\n  PointsSpentRequired = {AB_PUNKTEN}\n'
        aus += '  ExcludesSciences = ' + ' '.join(d for s, d in doktrin.items() if s != f['seite']) + '\n'
        #  Der Tarn-General hat eigene Namen für einige Fähigkeiten: alle vergeben, jeder kann nur seine nutzen
        g = list(dict.fromkeys(x for mit in e['gibt'] for x in mit))
        if g:
            aus += f"  GrantsSciences = {' '.join(g)}\n"
        if 'frei' in f['tut']:
            aus += f"  GrantsUpgrades = {f['tut']['frei']}\n"
        for w in f['tut'].get('wirkt', ()):
            aus += f"  ResearchEffect = {' '.join(w)}\n"
        aus += 'End\n\n'
    aus += f"ResearchTree GLA\n  Sides = {' '.join(SIDE.values())}\n  StartPoints = 1\n  PointInterval = {PUNKT_ALLE}\n  GrantedSciences = SCIENCE_ScudLauncher SCIENCE_MarauderTank\n"
    aus += '  FallbackSciences = ' + ' '.join(W + n for n in FREI) + '\n  Background = JGFHintergrund\n'
    for i, (art, n, p, _, *k) in enumerate(MEILENSTEINE):
        aus += f"  Milestone = {art} {n} {p} RESEARCH:GlaMilestone{i} {' '.join(k)}".rstrip() + '\n'
    return aus + 'End\n'


def kraefte_ini():
    aus = ''
    for k, (enum, laden, radius, *_) in KRAFT.items():
        eins = '1' if k in STUFEN else ''
        aus += (f'SpecialPower SuperweaponJudgement{k}\n  Enum = {enum}\n  ReloadTime = {laden * 1000}\n  RequiredScience = {W}Kraft{k}{eins}\n  PublicTimer = No\n'
                f'  SharedSyncedTimer = Yes\n  RadiusCursorRadius = {radius}\n  ShortcutPower = Yes\n  AcademyClassify = ACT_SUPERPOWER\n')
        if k in ('Moerser', 'Scudsalve', 'Teppich'):
            aus += '  InitiateSound = FireArtilleryCannonSound\n  ViewObjectDuration = 30000\n  ViewObjectRange = 250\n'
        else:
            aus += f"  InitiateAtLocationSound = {'GPSScrambleActivate' if k == 'Spaeher' else 'RebelAmbushActivated'}\n"
        aus += 'End\n\n'
    return aus


def beschuss(name, anzahl, streuung, dauer, geschoss, waffe, radius):
    return f'''ObjectCreationList {name}
  DeliverPayload
    Transport = ChinaArtilleryCannon
    FormationSize = {anzahl}
    FormationSpacing = 1.0
    StartAtPreferredHeight = Yes
    StartAtMaxSpeed = Yes
    MaxAttempts = 1
    DeliveryDistance = 250
    WeaponErrorRadius = {streuung}
    DelayDeliveryMax = {dauer}
    VisibleItemsDroppedPerInterval = 1
    VisibleDropBoneBaseName = RootTransform
    VisibleSubObjectBaseName = Bomb
    VisibleNumBones = 1
    VisiblePayloadTemplateName = {geschoss}
    VisiblePayloadWeaponTemplate = {waffe}
    InheritTransportVelocity = Yes
    ExitPitchRate = 30
    SelfDestructObject = Yes
    DeliveryDecalRadius = {radius}
    DeliveryDecal
      Texture = EXTargeterAlpha
      Style = SHADOW_ALPHA_DECAL
      OpacityMin = 25%
      OpacityMax = 50%
      OpacityThrobTime = 500
      Color = R:255 G:90 B:30 A:255
      OnlyVisibleToOwningPlayer = Yes
    End
  End
End

'''


def auftauchen(name, objekt, anzahl, a, b, weit):
    return f'''ObjectCreationList {name}
  CreateObject
    ObjectNames = {objekt}
    Count = {anzahl}
    SpreadFormation = Yes
    MinDistanceAFormation = {a}.0
    MinDistanceBFormation = {b}.0
    MaxDistanceFormation = {weit}.0
    FadeIn = Yes
    FadeTime = 3000
    DiesOnBadLand = Yes
  End
End

'''


def ocl(k, i='', v=''):
    return f'SUPERWEAPON_Judgement{k}{i}' + ('_' + (v or 'GLA').rstrip('_') if k == 'Fallen' else '')


def listen():
    aus = f'ObjectCreationList {ocl("Spaeher")}\n  CreateObject\n    ObjectNames = JudgementFsSpaeherMarke\n    Count = 1\n  End\nEnd\n\n'
    for i, n in enumerate(STUFEN['Moerser'], 1):
        aus += beschuss(ocl('Moerser', i), n, 60 + 12 * i, 2200 + 400 * i, 'JudgementFsMoersergranate', 'JudgementFsMoerserWeapon', 100)
    aus += beschuss(ocl('Scudsalve'), 6, 110, 4500, 'JudgementFsScud', 'JudgementFsScudWeapon', 150)
    aus += beschuss(ocl('Teppich'), 20, 170, 6000, 'JudgementFsMoersergranate', 'JudgementFsTeppichWeapon', 200)
    for v in GENERAELE:
        for i, n in enumerate(STUFEN['Fallen'], 1):
            aus += auftauchen(ocl('Fallen', i, v), v + 'GLADemoTrap', n, 25, 40, 140)
    return aus + auftauchen(ocl('Geister'), f"Slth_JudgementGlaInf{TRUPPE['Slth_'][1]}", 5, 20, 30, 300)


def waffen():
    aus = ''
    for name, schaden, radius, neben, fx, mehr in (
            ('Moerser', 85, 35, None, 'FX_ArtilleryBarrage', ''),
            ('Scud', 300, 45, (120, 100), 'ScudStormMissileDetonation', '  FireOCL = OCL_PoisonFieldSmall\n'),
            ('Teppich', 220, 55, (90, 90), 'WeaponFX_BombTruckHighExplosiveBombDetonation', '')):
        aus += f'Weapon JudgementFs{name}Weapon\n  PrimaryDamage = {schaden}.0\n  PrimaryDamageRadius = {radius}.0\n'
        if neben:
            aus += f'  SecondaryDamage = {neben[0]}.0\n  SecondaryDamageRadius = {neben[1]}.0\n'
        aus += ('  AttackRange = 100.0\n  DamageType = EXPLOSION\n  DeathType = EXPLODED\n  WeaponSpeed = 99999.0\n'
                f'  ProjectileDetonationFX = {fx}\n' + mehr.replace('FireOCL', 'ProjectileDetonationOCL') +
                '  RadiusDamageAffects = ENEMIES NEUTRALS ALLIES\n  DelayBetweenShots = 0\n  ClipSize = 1\n  ClipReloadTime = 0\n  AutoReloadsClip = No\nEnd\n\n')
    return aus


def objekte(ini):
    s = original(ini, 'Object', 'GPSScrambler_InvisibleMarker').replace('GPSScrambler_InvisibleMarker', 'JudgementFsSpaeherMarke', 1)
    s = ersetze(s, r'^(\s*FinalRadius\s*=\s*)\S+', r'\g<1>50.0')
    s = ersetze(s, r'^(\s*KindOf\s*=\s*)VEHICLE INFANTRY[^\n]*', r'\g<1>INFANTRY\n    StealthTime = 40000')
    g = original(ini, 'Object', 'ChinaArtilleryBarrageShell')
    g = ersetze(g, r'^  Side\s*=\s*China', '  Side = GLA')
    a = g.replace('ChinaArtilleryBarrageShell', 'JudgementFsMoersergranate', 1)
    b = ersetze(g.replace('ChinaArtilleryBarrageShell', 'JudgementFsScud', 1), r'^(\s*Model\s*=\s*)\S+', r'\g<1>UBScudStrm_M')
    return '\n'.join((s, a, b))


def knoepfe():
    aus = ''
    for k, (_, _, _, zeiger, bild, _, _, _) in KRAFT.items():
        w = ' '.join(f'{W}Kraft{k}{i}' for i in (range(1, len(STUFEN[k]) + 1) if k in STUFEN else ('',)))
        for name, befehl, rand in (('', 'SPECIAL_POWER', '  ButtonBorderType = ACTION\n'), ('FromShortcut', 'SPECIAL_POWER_FROM_SHORTCUT', '')):
            aus += (f'CommandButton Command_Judgement{k}{name}\n  Command = {befehl}\n  SpecialPower = SuperweaponJudgement{k}\n'
                    f'  Options = NEED_SPECIAL_POWER_SCIENCE NEED_TARGET_POS CONTEXTMODE_COMMAND\n  Science = {w}\n  TextLabel = CONTROLBAR:Judgement{k}\n'
                    f'  ButtonImage = {bild}\n{rand}  DescriptLabel = CONTROLBAR:ToolTipJudgement{k}\n  RadiusCursorType = {zeiger}\n'
                    f'  InvalidCursorName = GenericInvalid\nEnd\n\n')
    return aus


def zentrale(v):
    aus = ''
    for nr, k in enumerate(kraefte(v), 61):
        aus += f'  Behavior = OCLSpecialPower ModuleTag_Judgement{nr}\n    SpecialPowerTemplate = SuperweaponJudgement{k}\n'
        n = len(STUFEN.get(k, ()))
        for i in range(n, 1, -1):
            aus += f'    UpgradeOCL = {W}Kraft{k}{i} {ocl(k, i, v)}\n'
        aus += f"    OCL = {ocl(k, 1 if n else '', v)}\n"
        aus += f"    CreateLocation = {'CREATE_AT_EDGE_NEAR_SOURCE' if k in ('Moerser', 'Scudsalve', 'Teppich') else 'CREATE_AT_LOCATION'}\n"
        if k in ('Fallen', 'Geister'):
            aus += '    OCLAdjustPositionToPassable = Yes\n'
        aus += '  End\n'
    return aus


def texte():
    z = ['# Label = Deutsch | Englisch   (GLA-Forschung, erzeugt von: python gla_forschung.py)']
    for l, de, en in (
            ('PageAll', 'Alle', 'All'), *((f'Page{i}', n, e) for i, (n, e) in enumerate(zip(SEITEN, ('Basics', 'Offensive', 'Defensive', 'Passive')))),
            ('Points', 'Forschungspunkte', 'Research points'), ('Tier', '%s – Stufe %d', '%s – Tier %d'), ('Doctrine', 'Doktrin', 'Doctrine'),
            ('CostLabel', 'Kosten:', 'Cost:'), ('Owned', 'Erforscht', 'Researched'), ('Excluded', 'Nicht mehr möglich', 'No longer available'),
            ('ClickToBuy', 'Anklicken zum Erforschen', 'Click to research'), ('Needs', 'Braucht: %s', 'Requires: %s'),
            ('NoPoints', 'Zu wenig Forschungspunkte', 'Not enough research points'), ('Choose', 'Wählen – kostenlos', 'Choose – free'),
            ('ChooseConfirm', 'Nochmal klicken: gilt für das ganze Spiel, die Grundlagen schließen!', 'Click again: for the whole game, the basics close!'),
            ('NextPoint', 'Nächster Punkt von selbst in %d:%02d', 'Next point by itself in %d:%02d'),
            ('ChooseLater', 'Erst noch %d Punkte ausgeben', 'Spend %d more points first'),
            ('Hint', 'Punkte gibt es für die Meilensteine unten, und langsam auch von selbst. Mit der Maus auf ein Feld zeigen: hier steht, was es bringt.',
             'The milestones below give points, and some come slowly by themselves. Point at a card to see here what it does.'),
            ('MilestoneReached', 'Meilenstein: %s (Forschung +%d)', 'Milestone: %s (research +%d)')):
        z.append(f'RESEARCH:{l} = {de} | {en}')
    for i, (_, n, _, t, *_) in enumerate(MEILENSTEINE):
        en = next(e for d, e in MEILE_EN.items() if t == d) if t in MEILE_EN else next(e for d, e in MEILE_EN.items() if t.endswith(d)).format(f'{n:,}')
        z.append(f'RESEARCH:GlaMilestone{i} = {t} | {en}')
    for e in aufzaehlung():
        n, t = englisch(e['f'])
        z += [f"SCIENCE:{e['name'][8:]} = {e['f']['name']} | {n}", f"SCIENCE:Text{e['name'][8:]} = {e['f']['text']} | {t}"]
    for k, w in KRAFT.items():
        z += [f'CONTROLBAR:Judgement{k} = {w[5][0]} | {w[5][1]}', f'CONTROLBAR:ToolTipJudgement{k} = {w[6][0]} | {w[6][1]}']
    return '\n'.join(z) + '\n'


def bilder():
    aus = ('MappedImage JGFHintergrund\n  Texture = JGFHINT.tga\n  TextureWidth = 1024\n  TextureHeight = 512\n  Coords = Left:0 Top:0 Right:1024 Bottom:512\n'
           '  Status = NONE\nEnd\n\n')
    for i, n in enumerate(('Punkt', 'Haken', 'Doktrin-1', 'Doktrin0', 'Doktrin1', 'Doktrin2', 'Doktrin3')):
        aus += (f'MappedImage JGF{n}\n  Texture = JGFSYMB.tga\n  TextureWidth = 1024\n  TextureHeight = 128\n'
                f'  Coords = Left:{i * 128 + 2} Top:2 Right:{i * 128 + 126} Bottom:126\n  Status = NONE\nEnd\n\n')
    return aus


def ki(text):
    """Computergegner: je Doktrin eine Liste. Die alten Listen bleiben dahinter, denn in der Herausforderung gelten die Ränge."""
    for v, side in SIDE.items():
        F = felder(v)
        nach = {f['k']: f for f in F}

        def weg(k):
            f = nach[k]
            return (weg(f['vor']) if f['vor'] else []) + [k]
        m = re.search(rf'^[ \t]*SideInfo[ \t]+{side}[ \t]*\n.*?(?=^[ \t]*SideInfo\b|^[ \t]*SkirmishBuildList\b|^[ \t]*AttackPriority|\Z)', text, re.S | re.M)
        block = m.group(0)
        alt = [re.findall(r'^\s*Science\s*=\s*(\S+)', s, re.M) for s in re.findall(r'^[ \t]*SkillSet\d.*?^[ \t]*End', block, re.S | re.M)]
        neu = ''
        for seite, start, ziele in ((1, ('0Moerser1', '0Hinterhalt1', '0Werkstatt'), ('Kommando', 'Super', 'Moerser3')),
                                    (2, ('0Bautrupp', '0Fleiss', '0Hinterhalt1'), ('Super', 'Flug', 'Reparatur2')),
                                    (3, ('0Fleiss', '0Bautrupp', '0Werkstatt'), ('Spenden2', 'Super', 'PKopfgeld2'))):
            folge = [k for s in start for k in weg(s)]
            folge += [k for z in ziele for k in weg(f'{seite}{z}')]
            folge += [f['k'] for f in sorted(F, key=lambda f: f['spalte']) if f['seite'] == seite]
            liste = [wissen(nach[k], v) for k in dict.fromkeys(folge)] + alt[(seite - 1) % len(alt)]
            if len(liste) > 64:
                raise SystemExit(f'gla_forschung: {len(liste)} Einträge für die KI, Platz ist für 64 (AI.h)')
            neu += f'    SkillSet{seite}\n' + ''.join(f'      Science = {w}\n' for w in liste) + '    End\n\n'
        erst = re.search(r'^[ \t]*SkillSet1', block, re.M).start()
        rest = re.sub(r'^[ \t]*SkillSet\d.*?^[ \t]*End[ \t]*\n', '', block[erst:], flags=re.S | re.M)
        text = text[:m.start()] + block[:erst] + neu + rest + text[m.end():]
    return text


def build_files(ini, dateien):
    p, aus = 'Data\\INI\\', {}

    def lies(name):
        n = next(d for d in list(aus) + list(dateien) + list(ini) if d.lower() == (p + name).lower())
        return n, aus.get(n, dateien.get(n, ini.get(n)))
    #  Kommandozentralen: neue Fähigkeiten
    for v, datei in (('', 'FactionBuilding'), ('Chem_', 'ChemicalGeneral'), ('Slth_', 'StealthGeneral'), ('Demo_', 'DemoGeneral')):
        n, t = lies(f'Object\\{datei}.ini')
        t, k = re.subn(rf'(^Object[ \t]+{v}GLACommandCenter[ \t]*(?:;[^\n]*)?\n.*?)(^  Behavior[ \t]*=[ \t]*CashBountyPower)', lambda m: m[1] + zentrale(v) + m[2], t,
                       count=1, flags=re.S | re.M)
        if k != 1:
            raise SystemExit(f'gla_forschung: {v}GLACommandCenter nicht gefunden')
        aus[n] = t
    #  Knopfleisten: Kommandozentrale und Schnellleiste
    n, t = lies('CommandSet.ini')
    for v in GENERAELE:
        zeilen = [(PLATZ[k], f'Command_Judgement{k}') for k in kraefte(v)] + ([(4, 'Command_GPSScrambler')] if v == 'Chem_' else [])
        kurz = [f'Command_Judgement{k}FromShortcut' for k in kraefte(v)] + (['Command_GPSScramblerFromShortcut'] if v == 'Chem_' else [])
        for name in (f'{v}GLACommandCenterCommandSet', f'{v}SpecialPowerShortcutGLA'):
            def leiste(m):
                s, z = m[0], zeilen
                belegt = {int(x) for x in re.findall(r'^\s*(\d+)\s*=', s, re.M)}
                if 'Shortcut' in name:
                    z = [(max(belegt) + i, b) for i, b in enumerate(kurz, 1)]
                for platz, _ in z:
                    if platz in belegt:
                        raise SystemExit(f'{name}: Platz {platz} ist belegt')
                return re.sub(r'^(END|End)\b', ''.join(f'  {i} = {b}\n' for i, b in z) + r'\1', s, flags=re.M)
            t, k = re.subn(rf'^CommandSet[ \t]+{name}[ \t]*(?:;[^\n]*)?\n.*?^(?:End|END)\b', leiste, t, count=1, flags=re.S | re.M)
            if k != 1:
                raise SystemExit(f'gla_forschung: {name} nicht gefunden')
    aus[n] = t
    #  Kommando, Supereinheit und Spezialflugzeug brauchen ihre Forschung
    for datei, namen, frei in (('JudgementGlaInfanterie', [f'{v}JudgementGlaInf{TRUPPE[v][2]}' for v in GENERAELE], 'Kommando'),
                               ('JudgementGlaPanzer', [f'{v}JudgementGlaPz{PANZER[v][4]}' for v in GENERAELE], 'Super'),
                               ('JudgementGlaLuft', [f'{v}JudgementGla{FLUGZEUG[v]}' for v in GENERAELE], 'Flug')):
        n, t = lies(f'Object\\{datei}.ini')
        for o in namen:
            t, k = re.subn(rf'(^Object[ \t]+{o}[ \t]*\n(?:(?!^Object\b).)*?^  Prerequisites[ \t]*\n(?:    Object = [^\n]*\n)+)', rf'\1    Science = {W}{frei}\n', t,
                           count=1, flags=re.S | re.M)
            if k != 1:
                raise SystemExit(f'gla_forschung: Voraussetzungen von {o} nicht gefunden')
        aus[n] = t
    k = '; GLA-Forschung, erzeugt von GameData/Judgement/gla_forschung.py\n\n'
    for ordner, inhalt in (('Science', wissenschaften()), ('SpecialPower', kraefte_ini()), ('ObjectCreationList', listen()), ('Weapon', waffen()), ('Object', objekte(ini)),
                           ('CommandButton', knoepfe()), ('MappedImages\\HandCreated', bilder())):
        aus[f'{p}{ordner}\\JudgementGlaForschung.ini'] = k + inhalt
    return aus


if __name__ == '__main__':
    import os
    ziel = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Texte', 'GlaForschung.txt')
    with open(ziel, 'w', encoding='utf-8', newline='\n') as f:
        f.write(texte())
    print(ziel, len(texte().splitlines()), 'Zeilen')
