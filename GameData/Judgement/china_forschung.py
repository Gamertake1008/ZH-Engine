"""Chinas Forschung: Wissenschaften, Baum, neue Fähigkeiten, Knöpfe und Texte aus china_forschung_baum.py.

Neue Fähigkeiten: Satellit und Drohnenschwarm für alle, dazu je General ein großer Schlag. Alle stehen in der Schnellleiste,
der große Schlag auch in der Kommandozentrale, wo Platz ist. In Kampagne und Herausforderung bleiben die Ränge, dort sind die
Sondereinheiten von Anfang an frei (FallbackSciences). Die Bilder JCF... baut scripts/models/china/forschung.py.
Texte neu schreiben: python china_forschung.py
"""
import re

from china import GENERAELE, P, bild, block, ersetze, feld, fehler, leiste, lies, original, waffe
from china_forschung_baum import AB_PUNKTEN, FREI, MEILENSTEINE, PUNKT_ALLE, felder
from china_luft import SPEZIAL

W = 'SCIENCE_FS_CHINA_'
#  (Name, Name en, Bild) der Sondereinheiten
EINHEITEN = {
    '': {'Kommando': ('Rote Tigerin', 'Red Tigress', 'JCISymbolTigerin'), 'Super': ('Ewiger Kaiser', 'Eternal Emperor', 'JCPSymbolKaiser'), 'Flug': ('Drachenluftschiff', 'Dragon Airship', 'JCASymbolLuftschiff')},
    'Tank_': {'Kommando': ('Stahlfaust', 'Steel Fist', 'JCISymbolStahlfaust'), 'Super': ('Titan', 'Titan', 'JCPSymbolTitan'), 'Flug': ('Y-20 Kanonenflugzeug', 'Y-20 Gunship', 'JCASymbolKanonenflugzeug')},
    'Infa_': {'Kommando': ('Roter Drache', 'Red Dragon', 'JCISymbolDrache'), 'Super': ('Eiserner Marsch', 'Iron March', 'JCPSymbolMarsch'), 'Flug': ('Z-18 Sturmkranich', 'Z-18 Assault Crane', 'JCASymbolSturmheli')},
    'Nuke_': {'Kommando': ('Doktor Sonne', 'Doctor Sun', 'JCISymbolSonne'), 'Super': ('Supernova', 'Supernova', 'JCPSymbolSupernova'), 'Flug': ('H-20 Sonnenwagen', 'H-20 Sun Chariot', 'JCASymbolNurfluegler')},
}
#  Enum (nur für die KI und die Schnellleiste), Nachladen in s, Radius, Zeiger, Stufen, (Name, en), (Text, en), nur für
KRAFT = {
    'Satellit': ('SPECIAL_SPY_SATELLITE', 90, 250, 'SPYSATELLITE', 1, ('Satellit Yaogan', 'Yaogan Satellite'),
                 ('Deckt ein Gebiet auf und entdeckt getarnte Einheiten.', 'Reveals an area and detects stealthed units.'), None),
    'Schwarm': ('SPECIAL_CRATE_DROP', 180, 90, 'OFFENSIVE_SPECIALPOWER', 3, ('Drohnenschwarm', 'Drone Swarm'),
                ('Kampfdrohnen stürzen sich auf ein Ziel.', 'Attack drones dive on a target.'), None),
    'Dongfeng': ('SPECIAL_TERROR_CELL', 300, 150, 'NUCLEARMISSILE', 1, ('Dongfeng-Salve', 'Dongfeng Salvo'),
                 ('Acht Dongfeng-Raketen auf ein Ziel.', 'Eight Dongfeng missiles on one target.'), ''),
    'Stahlregen': ('SPECIAL_TERROR_CELL', 300, 200, 'ARTILLERYBARRAGE', 1, ('Stahlregen', 'Steel Rain'),
                   ('Panzerbrechende Granaten auf ein großes Gebiet.', 'Armor-piercing shells on a large area.'), 'Tank_'),
    'Feuerdrachen': ('SPECIAL_TERROR_CELL', 300, 180, 'NAPALMSTRIKE', 1, ('Feuerdrachen', 'Fire Dragons'),
                     ('Vierzig Feuerraketen setzen ein Gebiet in Brand.', 'Forty fire rockets set an area ablaze.'), 'Infa_'),
    'Atomgranate': ('SPECIAL_TERROR_CELL', 300, 130, 'NUCLEARMISSILE', 1, ('Atomgranate', 'Atomic Shell'),
                    ('Eine einzelne Atomgranate aus großer Entfernung.', 'A single atomic shell from far away.'), 'Nuke_'),
}
SCHWARM = (5, 9, 14)
ORT = {'Satellit': 'CREATE_AT_LOCATION', 'Schwarm': 'CREATE_AT_EDGE_NEAR_SOURCE'}
SCHLAG = {'': 'Dongfeng', 'Tank_': 'Stahlregen', 'Infa_': 'Feuerdrachen', 'Nuke_': 'Atomgranate'}
PLATZ = {'': 3, 'Nuke_': 3, 'Infa_': 5}         # freier Platz in der Kommandozentrale für den großen Schlag
DATEI = {'': 'FactionBuilding', 'Tank_': 'TankGeneral', 'Infa_': 'InfantryGeneral', 'Nuke_': 'NukeGeneral'}


def kraefte(v):
    return ('Satellit', 'Schwarm', SCHLAG[v])


def baum(v):
    return felder(v, EINHEITEN[v])


def wissen(f, v):
    return W + f['k'] + ('_' + (v or 'China_')[:-1] if f['eigen'] else '')


def stufen(k):
    return [f'{W}Kraft{k}{i}' for i in range(1, KRAFT[k][4] + 1)]


def kaufbar(ini, v):
    """Alle Fähigkeiten, die der General im Original kaufen kann (er hat zum Teil eigene Namen dafür)."""
    aus = []
    for rang in (1, 3, 8):
        for b in re.findall(r'=\s*(\S+)', original(ini, 'CommandSet', f'{v}SCIENCE_CHINA_CommandSetRank{rang}')):
            aus += re.findall(r'^\s*Science\s*=\s*(\S+)', original(ini, 'CommandButton', b), re.M)
    return aus


def gibt(tut, v, original_):
    """Wissenschaften, die ein Feld mitbringt; höhere Stufen bringen die niedrigeren mit."""
    aus = []
    for g in tut['gibt']:
        if g in FREI:
            aus.append(W + g)
            continue
        name, n = re.fullmatch(r'(.*?)(\d?)', g).groups()
        if name in KRAFT:
            aus += stufen(name)[:int(n or 1)]
            continue
        for s in [f'{name}{i}' for i in range(1, int(n) + 1)] if n else [name]:
            t = [x for x in original_[v] if x.endswith('SCIENCE_' + s)]
            if len(t) != 1:
                fehler(f'Forschung {v}: {s} hat der General nicht: {t}')
            aus += t
    return aus


def aufzaehlung(original_=None):
    """Alle Felder ohne Doppelte, in der Reihenfolge des Baums."""
    aus = {}
    for v in GENERAELE:
        F = baum(v)
        nach = {f['k']: f for f in F}
        for f in sorted(F, key=lambda f: (f['seite'], f['spalte'])):
            e = aus.setdefault(wissen(f, v), dict(f=f, v=[], gibt=[], vor=wissen(nach[f['vor']], v) if f['vor'] else None))
            e['v'].append(v)
            if original_:
                e['gibt'] += [g for g in gibt(f['tut'], v, original_) if g not in e['gibt']]
    #  Gemeinsame Felder haben in jedem Baum denselben Vorgänger und denselben Platz in der Spalte, die Zeile darf verschieden sein
    return aus


def wissenschaften(ini):
    leer = '  PrerequisiteSciences = SCIENCE_CHINA\n  SciencePurchasePointCost = 0\n  IsGrantable = Yes\nEnd\n\n'
    aus = ''.join(f'Science {W}{n}\n{leer}' for n in FREI) + ''.join(f'Science {n}\n{leer}' for k in KRAFT for n in stufen(k))
    doktrin = {s: f'{W}{s}Doktrin' for s in (1, 2, 3)}
    for name, e in aufzaehlung({v: kaufbar(ini, v) for v in GENERAELE}).items():
        f = e['f']
        aus += (f"Science {name}\n  PrerequisiteSciences = SCIENCE_CHINA{' ' + e['vor'] if e['vor'] else ''}\n  SciencePurchasePointCost = {f['preis']}\n  IsGrantable = No\n"
                f"  DisplayName = SCIENCE:{name[8:]}\n  Description = SCIENCE:Text{name[8:]}\n  ResearchTree = China\n  ResearchPage = {f['seite']}\n"
                f"  ResearchColumn = {f['spalte']}\n  ResearchRow = {f['zeile']}\n  ResearchImage = {f['bild']}\n")
        if len(e['v']) < 4:
            aus += f"  ResearchSides = {' '.join(GENERAELE[v][0] for v in e['v'])}\n"
        if f['seite'] and f['spalte'] == 0:
            aus += f'  ResearchIsFree = Yes\n  PointsSpentRequired = {AB_PUNKTEN}\n'
        aus += '  ExcludesSciences = ' + ' '.join(d for s, d in doktrin.items() if s != f['seite']) + '\n'
        if e['gibt']:
            aus += f"  GrantsSciences = {' '.join(e['gibt'])}\n"
        if f['tut']['frei']:
            aus += f"  GrantsUpgrades = {' '.join(f['tut']['frei'])}\n"
        aus += ''.join(f'  ResearchEffect = {w}\n' for w in f['tut']['wirkt']) + 'End\n\n'
    aus += (f"ResearchTree China\n  Sides = {' '.join(g[0] for g in GENERAELE.values())}\n  StartPoints = 1\n  PointInterval = {PUNKT_ALLE}\n  GrantedSciences = SCIENCE_NukeLauncher\n"
            f"  FallbackSciences = {' '.join(W + n for n in FREI)}\n  Background = JCFHintergrund\n  IconPrefix = JCF\n  BarColor = R:46 G:9 B:9\n  FrameColor = R:196 G:150 B:62\n")
    for i, (art, n, p, _, _, k) in enumerate(MEILENSTEINE):
        aus += f'  Milestone = {art} {n} {p} RESEARCH:ChinaMilestone{i} {k}'.rstrip() + '\n'
    return aus + 'End\n'


def kraefte_ini():
    aus = ''
    for k, (enum, laden, radius, *_) in KRAFT.items():
        f = dict(Enum=enum, ReloadTime=laden * 1000, RequiredScience=stufen(k)[0], PublicTimer='No', SharedSyncedTimer='Yes', RadiusCursorRadius=radius,
                 ShortcutPower='Yes', AcademyClassify='ACT_SUPERPOWER')
        if k == 'Satellit':
            f['InitiateAtLocationSound'] = 'SpySatellite'
        else:
            f.update(InitiateSound='FireArtilleryCannonSound', ViewObjectDuration=30000, ViewObjectRange=250)
        aus += block('SpecialPower', f'SuperweaponJudgementChina{k}', **f)
    return aus


#   Name: (Anzahl, Streuung, Dauer in ms, Radius des Zeichens am Boden)
FEUER = {'Schwarm1': (SCHWARM[0], 45, 2600, 90), 'Schwarm2': (SCHWARM[1], 55, 3400, 90), 'Schwarm3': (SCHWARM[2], 65, 4200, 90), 'Dongfeng1': (8, 85, 4500, 150),
         'Stahlregen1': (30, 180, 6500, 200), 'Feuerdrachen1': (40, 170, 7000, 180), 'Atomgranate1': (1, 1, 100, 130)}


def listen():
    aus = 'ObjectCreationList SUPERWEAPON_JudgementChinaSatellit1\n  CreateObject\n    ObjectNames = JudgementChinaSatellitBlick\n    Count = 1\n  End\nEnd\n\n'
    for k, (n, streu, dauer, radius) in FEUER.items():
        g = k[:-1]
        aus += f'''ObjectCreationList SUPERWEAPON_JudgementChina{k}
  DeliverPayload
    Transport = ChinaArtilleryCannon
    FormationSize = {n}
    FormationSpacing = 1.0
    StartAtPreferredHeight = Yes
    StartAtMaxSpeed = Yes
    MaxAttempts = 1
    DeliveryDistance = 250
    WeaponErrorRadius = {streu}
    DelayDeliveryMax = {dauer}
    VisibleItemsDroppedPerInterval = 1
    VisibleDropBoneBaseName = RootTransform
    VisibleSubObjectBaseName = Bomb
    VisibleNumBones = 1
    VisiblePayloadTemplateName = JudgementChinaSchlag{g}
    VisiblePayloadWeaponTemplate = JudgementChinaSchlag{g}Weapon
    InheritTransportVelocity = Yes
    ExitPitchRate = 30
    SelfDestructObject = Yes
    DeliveryDecalRadius = {radius}
    DeliveryDecal
      Texture = SCCArtilleryBarrage_China
      Style = SHADOW_ALPHA_DECAL
      OpacityMin = 25%
      OpacityMax = 50%
      OpacityThrobTime = 500
      Color = R:255 G:60 B:40 A:255
      OnlyVisibleToOwningPlayer = Yes
    End
  End
End

'''
    return aus


def waffen():
    fest = dict(AttackRange=100.0, WeaponSpeed=99999.0, RadiusDamageAffects='ENEMIES NEUTRALS ALLIES', DelayBetweenShots=0, ClipSize=1, ClipReloadTime=0, AutoReloadsClip='No')
    aus = ''
    for k, f in {
        'Schwarm': dict(PrimaryDamage=190.0, PrimaryDamageRadius=28.0, SecondaryDamage=60.0, SecondaryDamageRadius=50.0, DamageType='EXPLOSION', DeathType='EXPLODED',
                        ProjectileDetonationFX='WeaponFX_DragonTankMissileDetonation'),
        'Dongfeng': dict(PrimaryDamage=450.0, PrimaryDamageRadius=55.0, SecondaryDamage=150.0, SecondaryDamageRadius=110.0, DamageType='EXPLOSION', DeathType='EXPLODED',
                         ProjectileDetonationFX='FX_StrategyCenterBarrage', ProjectileDetonationOCL='OCL_FireFieldSmall'),
        'Stahlregen': dict(PrimaryDamage=150.0, PrimaryDamageRadius=36.0, DamageType='ARMOR_PIERCING', DeathType='EXPLODED', ProjectileDetonationFX='FX_ArtilleryBarrage'),
        'Feuerdrachen': dict(PrimaryDamage=55.0, PrimaryDamageRadius=30.0, DamageType='FLAME', DeathType='BURNED', ProjectileDetonationFX='WeaponFX_InfernoTankShellDetonation',
                             ProjectileDetonationOCL='OCL_FireFieldSmall'),
        'Atomgranate': dict(PrimaryDamage=900.0, PrimaryDamageRadius=65.0, SecondaryDamage=350.0, SecondaryDamageRadius=130.0, DamageType='EXPLOSION', DeathType='EXPLODED',
                            ProjectileDetonationFX='WeaponFX_NukeCannon', ProjectileDetonationOCL='OCL_RadiationFieldMedium'),
    }.items():
        aus += waffe(f'JudgementChinaSchlag{k}Weapon', **f, **fest)
    return aus


def objekte(ini):
    s = original(ini, 'Object', 'SpySatellitePing').replace('SpySatellitePing', 'JudgementChinaSatellitBlick', 1)
    s = ersetze(feld(s, 'VisionRange', '250.0'), r'^(\s*Color\s*=\s*)R:32 G:64 B:128', r'\g<1>R:150 G:40 B:20')
    aus = [s]
    g = original(ini, 'Object', 'ChinaArtilleryBarrageShell')
    for k, modell, groesse in (('Schwarm', 'JCADROI', .9), ('Dongfeng', 'JCAMARSC', 1.5), ('Stahlregen', 'AVTankShel', 1.3), ('Feuerdrachen', 'JCAPFEI', 1.2), ('Atomgranate', 'JCABOMBN', 1.4)):
        o = feld(g.replace('ChinaArtilleryBarrageShell', f'JudgementChinaSchlag{k}', 1), 'Model', modell)
        if k == 'Schwarm':
            o = ersetze(o, r'^\s*ParticleSysBone[^\n]*\n', '')
            o = feld(o, 'SoundAmbient', 'JudgementChinaKopterSummen')
        aus.append(re.sub(r'^End\b', f'  Scale = {groesse}\nEnd', o, flags=re.M))
    return '\n'.join(aus)


def knoepfe():
    aus = ''
    for k, w in KRAFT.items():
        b = 'JCF' + ('Schwarm1' if k == 'Schwarm' else k)
        for name, befehl in (('', 'SPECIAL_POWER'), ('FromShortcut', 'SPECIAL_POWER_FROM_SHORTCUT')):
            aus += block('CommandButton', f'Command_JudgementChina{k}{name}', Command=befehl, SpecialPower=f'SuperweaponJudgementChina{k}',
                         Options='NEED_SPECIAL_POWER_SCIENCE NEED_TARGET_POS CONTEXTMODE_COMMAND', Science=' '.join(stufen(k)), TextLabel=f'CONTROLBAR:JudgementChina{k}',
                         ButtonImage=b, **({} if name else dict(ButtonBorderType='ACTION')), DescriptLabel=f'CONTROLBAR:ToolTipJudgementChina{k}', RadiusCursorType=w[3],
                         InvalidCursorName='GenericInvalid')
    return aus


def zentrale(v):
    aus = ''
    for nr, k in enumerate(kraefte(v), 81):
        s = stufen(k)
        aus += f'  Behavior = OCLSpecialPower ModuleTag_Judgement{nr}\n    SpecialPowerTemplate = SuperweaponJudgementChina{k}\n'
        aus += ''.join(f'    UpgradeOCL = {s[i - 1]} SUPERWEAPON_JudgementChina{k}{i}\n' for i in range(len(s), 1, -1))
        aus += f"    OCL = SUPERWEAPON_JudgementChina{k}1\n    CreateLocation = {ORT.get(k, 'CREATE_AT_EDGE_FARTHEST_FROM_TARGET')}\n  End\n"
    return aus


def bilder():
    aus = bild('JCFHintergrund', 'JCFHINT.tga', 0, 0, 1024, 512, 1024, 512)
    for i, n in enumerate(('Punkt', 'Haken', 'Doktrin-1', 'Doktrin0', 'Doktrin1', 'Doktrin2', 'Doktrin3')):
        aus += bild('JCF' + n, 'JCFSYMB.tga', i * 128 + 2, 2, 124, 124, 1024, 128)
    for i, n in enumerate(BILDER):
        aus += bild('JCF' + n, 'JCFBILD.tga', i % 4 * 256, i // 4 * 256, 256, 204, 1024, 512)
    return aus


BILDER = ('Schwarm1', 'Schwarm2', 'Schwarm3', 'Satellit', 'Dongfeng', 'Stahlregen', 'Feuerdrachen', 'Atomgranate')     # auch scripts/models/china/forschung.py


def texte():
    z = ['# Label = Deutsch | Englisch   (Chinas Forschung, erzeugt von: python china_forschung.py)', 'RESEARCH:ChinaPage0 = Grundlagen | Basics',
         'RESEARCH:ChinaPage1 = Roter Sturm | Red Storm', 'RESEARCH:ChinaPage2 = Große Mauer | Great Wall', 'RESEARCH:ChinaPage3 = Seidenstraße | Silk Road']
    z += [f'RESEARCH:ChinaMilestone{i} = {t} | {e}' for i, (_, _, _, t, e, _) in enumerate(MEILENSTEINE)]
    for n, e in aufzaehlung().items():
        f = e['f']
        z += [f"SCIENCE:{n[8:]} = {f['name']} | {f['en']}", f"SCIENCE:Text{n[8:]} = {f['text']} | {f['text_en']}"]
    for k, w in KRAFT.items():
        z += [f'CONTROLBAR:JudgementChina{k} = {w[5][0]} | {w[5][1]}', f'CONTROLBAR:ToolTipJudgementChina{k} = {w[6][0]} | {w[6][1]}']
    return '\n'.join(z) + '\n'


def ki(text):
    """Computergegner: je Doktrin eine Liste. Die alten Listen bleiben dahinter, denn in der Herausforderung gelten die Ränge."""
    for v, (side, *_) in GENERAELE.items():
        F = baum(v)
        nach = {f['k']: f for f in F}

        def weg(k):
            return (weg(nach[k]['vor']) if nach[k]['vor'] else []) + [k]
        m = re.search(rf'^[ \t]*SideInfo[ \t]+{side}[ \t]*\n.*?(?=^[ \t]*SideInfo\b|^[ \t]*SkirmishBuildList\b|^[ \t]*AttackPriority|\Z)', text, re.S | re.M)
        b = m.group(0)
        alt = [re.findall(r'^\s*Science\s*=\s*(\S+)', s, re.M) for s in re.findall(r'^[ \t]*SkillSet\d.*?^[ \t]*End', b, re.S | re.M)]
        neu = ''
        for seite, start, ziele in ((1, ('0Batterie1', '0Schwarm1', '0Hochofen'), ('Batterie3', 'Super', 'Schwarm3', 'Kommando')),
                                    (2, ('0Bambus', '0Reis', '0Batterie1'), ('Super', 'Werft2', 'Flug', 'Signalfeuer')),
                                    (3, ('0Reis', '0Speicher', '0Hochofen'), ('Weltmarkt', 'Super', 'Kommando', 'Weltfabrik'))):
            folge = [k for s in start for k in weg(s)] + [k for z in ziele for k in weg(f'{seite}{z}')]
            folge += [f['k'] for f in sorted(F, key=lambda f: f['spalte']) if f['seite'] == seite]
            liste = [wissen(nach[k], v) for k in dict.fromkeys(folge)] + alt[(seite - 1) % len(alt)]
            if len(liste) > 64:
                fehler(f'{len(liste)} Einträge für die KI, Platz ist für 64 (AI.h)')
            neu += f'    SkillSet{seite}\n' + ''.join(f'      Science = {w}\n' for w in liste) + '    End\n\n'
        erst = re.search(r'^[ \t]*SkillSet1', b, re.M).start()
        text = text[:m.start()] + b[:erst] + neu + re.sub(r'^[ \t]*SkillSet\d.*?^[ \t]*End[ \t]*\n', '', b[erst:], flags=re.S | re.M) + text[m.end():]
    return text


def sondereinheiten(da):
    """(Datei, Objekt, Wissenschaft) der Einheiten, die erst erforscht werden müssen; Teile, die es noch nicht gibt, fehlen."""
    aus = [('JudgementChinaLuft', f'{v}JudgementChina{e}', 'Flug') for v, e in SPEZIAL.items()]
    if any('judgementchinainfanterie' in d for d in da):
        from china_infanterie import TRUPPE
        aus += [('JudgementChinaInfanterie', f'{v}JudgementChinaInf{TRUPPE[v][2]}', 'Kommando') for v in GENERAELE]
    if any('judgementchinapanzer' in d for d in da):
        from china_panzer import PANZER
        aus += [('JudgementChinaPanzer', f'{v}JudgementChinaPz{PANZER[v][4]}', 'Super') for v in GENERAELE]
    return aus


def build_files(ini, dateien):
    aus = {}
    for v in GENERAELE:
        n, t = lies(f'Object\\{DATEI[v]}.ini', aus, dateien, ini)
        t, k = re.subn(rf'(^Object[ \t]+{v}ChinaCommandCenter[ \t]*(?:;[^\n]*)?\n.*?)(^  Behavior[ \t]*=[ \t]*CashHackSpecialPower)', lambda m: m[1] + zentrale(v) + m[2], t,
                       count=1, flags=re.S | re.M)
        if k != 1:
            fehler(f'{v}ChinaCommandCenter nicht gefunden')
        aus[n] = t
    n, t = lies('CommandSet.ini', aus, dateien, ini)
    for v in GENERAELE:
        if v in PLATZ:
            for name, platz in ((f'{v}ChinaCommandCenterCommandSet', PLATZ[v]), (f'{v}ChinaCommandCenterCommandSetUpgrade', 3)):
                #  Napalmangriff: im Original auf diesem Platz, aber nie zu bekommen
                t = re.sub(rf'(^CommandSet[ \t]+{name}[ \t]*(?:;[^\n]*)?\n(?:(?!^End).)*?)^[ \t]*{platz}[ \t]*=[ \t]*Command_NapalmStrike[^\n]*\n', r'\1', t, count=1, flags=re.S | re.M | re.I)
                t = leiste(t, name, {platz: f'Command_JudgementChina{SCHLAG[v]}'})
        #  Fehler des Originals: nach dem Kauf der Minen fehlte bei Infanterie und Atom der Kampfrausch, bei der Infanterie war der Bombenteppich ein fremder
        if v in ('Infa_', 'Nuke_'):
            t = leiste(t, f'{v}ChinaCommandCenterCommandSetUpgrade', {10: ('Early_' if v == 'Infa_' else '') + 'Command_Frenzy'})
        if v == 'Infa_':
            t, k = re.subn(r'(^CommandSet[ \t]+Infa_ChinaCommandCenterCommandSetUpgrade\b(?:(?!^End).)*?=[ \t]*)Command_ChinaCarpetBomb', r'\1Early_Command_ChinaCarpetBomb', t, count=1, flags=re.S | re.M)
            if k != 1:
                fehler('Bombenteppich der Infanterie nicht gefunden')
        name = f'{v}SpecialPowerShortcutChina'
        belegt = {int(x) for x in re.findall(r'^\s*(\d+)\s*=', original({'': t}, 'CommandSet', name), re.M)}
        frei = [i for i in range(1, 12) if i not in belegt]
        t = leiste(t, name, dict(zip(frei, (f'Command_JudgementChina{k}FromShortcut' for k in kraefte(v)))))
        if len(frei) < 3:
            fehler(f'{name}: nur {len(frei)} Plätze frei')
    aus[n] = t
    #  Die Schnellleiste hat elf Felder im Fenster, China nutzte zehn
    n, t = lies('PlayerTemplate.ini', aus, dateien, ini)
    for fraktion in ('FactionChina', 'FactionChinaTankGeneral', 'FactionChinaInfantryGeneral', 'FactionChinaNukeGeneral'):
        t, k = re.subn(rf'(^PlayerTemplate[ \t]+{fraktion}[ \t]*(?:;[^\n]*)?\n(?:(?!^End\b).)*?^\s*SpecialPowerShortcutButtonCount\s*=\s*)\d+', r'\g<1>11', t, count=1, flags=re.S | re.M)
        if k != 1:
            fehler(f'{fraktion}: SpecialPowerShortcutButtonCount nicht gefunden')
    aus[n] = t
    for datei, o, frei in sondereinheiten([d.lower() for d in dateien]):
        n, t = lies(f'Object\\{datei}.ini', aus, dateien, ini)
        t, k = re.subn(rf'(^Object[ \t]+{o}[ \t]*\n(?:(?!^Object\b).)*?^  Prerequisites[ \t]*\n(?:    Object = [^\n]*\n)+)', rf'\1    Science = {W}{frei}\n', t, count=1, flags=re.S | re.M)
        if k != 1:
            fehler(f'Voraussetzungen von {o} nicht gefunden')
        aus[n] = t
    k = '; Chinas Forschung, erzeugt von GameData/Judgement/china_forschung.py\n\n'
    for ordner, inhalt in (('Science', wissenschaften(ini)), ('SpecialPower', kraefte_ini()), ('ObjectCreationList', listen()), ('Weapon', waffen()), ('Object', objekte(ini)),
                           ('CommandButton', knoepfe()), ('MappedImages\\HandCreated', bilder())):
        aus[f'{P}{ordner}\\JudgementChinaForschung.ini'] = k + inhalt
    return aus


if __name__ == '__main__':
    import os
    ziel = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Texte', 'ChinaForschung.txt')
    with open(ziel, 'w', encoding='utf-8', newline='\n') as f:
        f.write(texte())
    print(ziel, len(texte().splitlines()), 'Zeilen')
