"""Die alten GLA-Gebäude im Stil von Flugplatz und Panzerschmiede, je Fraktion eine eigene Fassung, und je Fraktion eine
Aufrüstung, die man an jedem Gebäude einzeln kauft und dann auch sieht:

  GLA         Flickwerk      das Gebäude repariert sich selbst (Stinger-Stellung und Tunnel behalten ihr Tarnnetz)
  Toxin       Giftschutz     wer das Gebäude beschießt, steht im Giftnebel, wenn er nahe ist
  Stealth     Tarnnetz       wie im Original, jetzt auch an Flugplatz und Panzerschmiede und mit sichtbarem Netz
  Demolition  Sprengladung   das Gebäude reißt Feinde mit, wenn es zerstört wird

Geändert werden nur die Zeichen-Module und einzelne neue Module der Originale; Leben, Maße, Ausgänge und Kosten bleiben.
Die Aufrüstung setzt USER_2, die Panzerung aus dem Palast wie im Original GARRISONED (Palast: USER_1); beide sind eigene
Modelle über dem Gebäude. Nur die Raketen und Hebebühnen des Scud-Sturms bleiben die des Originals.
Modelle, Texturen und Knopfbilder (JGB...) stehen in GlaBautenZH.big, gebaut von scripts/models/gla_bauten/aus.py.
"""
import re

from gla_luft import GENERAELE, modell, waffe, zustaende

#        Name im Spiel -> (Kürzel im Modellnamen, Rauch, ist aufrüstbar mit Panzerung)
BAUTEN = {'CommandCenter': 'CC', 'Barracks': 'BA', 'ArmsDealer': 'AD', 'Palace': 'PA', 'SupplyStash': 'SU', 'BlackMarket': 'MA',
          'ScudStorm': 'SC', 'StingerSite': 'ST', 'TunnelNetwork': 'TU'}     # Reihenfolge wie BAU in aus.py
FAELSCHUNG = ('CommandCenter', 'Barracks', 'ArmsDealer', 'SupplyStash', 'BlackMarket')
FASSUNG = {'': 'G', 'Chem_': 'T', 'Slth_': 'S', 'Demo_': 'D'}
DATEI = {'': 'FactionBuilding', 'Chem_': 'ChemicalGeneral', 'Slth_': 'StealthGeneral', 'Demo_': 'DemoGeneral'}
NEU = {'': 'Flickwerk', 'Chem_': 'Giftschutz', 'Demo_': 'Sprengladung'}
NETZ = 'Upgrade_GLACamoNetting'
KOSTEN, ZEIT = 500, '8.0'
W = 'JudgementGlaBau'
# Rauch und Dampf: (heil, angeschlagen, fast zerstört)
RAUCH = {'CC': 1, 'BA': 1, 'AD': 1, 'PA': 0, 'SU': 0, 'MA': 0, 'SC': 0, 'ST': 0, 'TU': 0}
VERSTECKT = 'CYLINDER01 HOUSECOLOR OBJECT02 OBJECT03'
LICHTER = ' '.join(f'LIGHT_PLANE{i:02d}' for i in range(1, 11)) + ' MESH01'
BAU = 'PARTIALLY_CONSTRUCTED ACTIVELY_BEING_CONSTRUCTED'


def fehler(text):
    raise SystemExit('gla_bauten: ' + text)


def upgrade(v, b):
    """Name der Aufrüstung dieses Gebäudes, None wenn es keine hat (Stealth-Stellungen sind von Haus aus getarnt)."""
    if b in ('StingerSite', 'TunnelNetwork') and v in ('', 'Slth_'):
        return NETZ if not v else None
    return NETZ if v == 'Slth_' else f'Upgrade_JudgementGla{NEU[v]}'


def rauch(k, v, schaden):
    if schaden:
        namen = ('SmolderingSmoke',) if schaden == 1 else ('SmolderingSmoke',) * 3
    elif RAUCH[k] and v != 'Slth_':
        namen = ('ToxicSmoke' if v == 'Chem_' else 'ChimneySmokeSmall',)
    else:
        return ''
    s = ''.join(f'      ParticleSysBone = Smoke{i:02d} {n}\n' for i, n in enumerate(namen, 1))
    return s + ('      ParticleSysBone = Fire01 SmolderingFire\n' if schaden == 2 else '')


def haupt(m, k, v, tag):
    """Das Gebäude selbst; beim Bauen und Verkaufen hebt und senkt es sich aus dem Boden."""
    kopf = ''
    if k == 'TU':
        kopf = ('    DefaultConditionState\n      Model = {0}\n      Turret = Turret01\n      WeaponFireFXBone = PRIMARY BarrelMS\n'
                '{1}      WeaponMuzzleFlash = PRIMARY BarrelFX\n    End\n').format(m, '      WeaponLaunchBone = PRIMARY BarrelMS\n' if v == 'Chem_' else '')

    def fertig(b, schaden, schnee, nacht):
        if not b and k == 'TU':
            return kopf
        return (f'    ConditionState = {b or "NONE"}{" RUBBLE" if schaden == 2 else ""}\n'
                f'      Model = {modell(m, schaden, schnee)}\n{rauch(k, v, schaden)}    End\n')

    def bau(b, schaden, schnee, nacht):
        return (f'    ConditionState = {BAU} {b}\n      Model = {modell(m, schaden, schnee)}\n'
                '      Flags = ADJUST_HEIGHT_BY_CONSTRUCTION_PERCENT\n    End\n')
    return (f'  Draw = W3DModelDraw {tag}\n    OkToChangeModelColor = Yes\n'
            + (''.join(f'    ExtraPublicBone = {b}\n' for b in ('SpawnPoint01', 'SpawnPoint02', 'SpawnPoint03')) if k == 'ST' else '')
            + zustaende(fertig) + zustaende(bau) + unsichtbar(('AWAITING_CONSTRUCTION', 'SOLD')) + '  End\n')


def unsichtbar(zustand, flagge=''):
    """Zustände ohne Modell; jede Mischung steht da, damit die Suche nach dem besten Zustand immer eindeutig ist."""
    aus, erster = '', True
    for z in zustand:
        for f in ('', flagge) if flagge else ('',):
            for b in zustaende(lambda b, *_: b + '\n').split('\n')[:-1]:
                s = ' '.join(x for x in (z, b, f) if x)
                if erster:
                    aus, erster = f'    ConditionState = {s}\n      Model = NONE\n    End\n', False
                else:
                    aus += f'    AliasConditionState = {s}\n'
    return aus


def lichter(m, tag):
    def licht(b, schaden, schnee, nacht):
        return f'    ConditionState = {b}{" RUBBLE" if schaden == 2 else ""}\n      Model = {modell(m, schaden, 0, 1)}\n    End\n' if nacht else ''
    ohne = [b for b in zustaende(lambda b, s, sn, n: b + '\n' if not n and b else '').split('\n') if b]
    return (f'  Draw = W3DModelDraw {tag}\n    DefaultConditionState\n      Model = NONE\n    End\n' + zustaende(licht)
            + f'    ConditionState = {ohne[0]}\n      Model = NONE\n    End\n' + ''.join(f'    AliasConditionState = {b}\n' for b in ohne[1:])
            + unsichtbar((BAU, 'AWAITING_CONSTRUCTION', 'SOLD')) + '  End\n')


def auflage(m, end, flagge, tag):
    """Ein Modell über dem Gebäude, sichtbar nur mit der Flagge."""
    def da(b, schaden, schnee, nacht):
        e = ('E' if schaden == 2 else '') + 'S' * schnee
        return f'    ConditionState = {" ".join(x for x in (b, flagge) if x)}{" RUBBLE" if schaden == 2 else ""}\n      Model = {m}_{end}{e}\n    End\n'

    def weg(b, schaden, schnee, nacht):
        return f'    AliasConditionState = {b}{" RUBBLE" if schaden == 2 else ""}\n' if b else ''
    return (f'  Draw = W3DModelDraw {tag}\n    ConditionState = NONE\n      Model = NONE\n    End\n' + zustaende(weg) + zustaende(da)
            + unsichtbar((BAU, 'AWAITING_CONSTRUCTION', 'SOLD'), flagge) + '  End\n')


def zeichenmodule(text):
    """-> (Text ohne Draw-Module, Stelle des ersten, {Kennung: Modultext})"""
    aus, module, stelle, z = [], {}, None, text.split('\n')
    i = 0
    while i < len(z):
        t = z[i].split(';')[0].split()
        if t[:1] == ['Draw']:
            j, tiefe = i + 1, 1
            while tiefe:
                s = z[j].split(';')[0].split('=')[0].split()
                tiefe += 1 if s[:1] and s[0].lower() in ('conditionstate', 'defaultconditionstate', 'transitionstate') else -1 if s[:1] and s[0].lower() == 'end' else 0
                j += 1
            module[t[-1]] = '\n'.join(z[i:j]) + '\n'
            stelle = len(aus) if stelle is None else stelle
            i = j
        else:
            aus.append(z[i])
            i += 1
    return aus, stelle, module


def zeichnen(v, b, text):
    m, k = f'JGB{BAUTEN[b]}{FASSUNG[v]}', BAUTEN[b]
    zeilen, stelle, alt = zeichenmodule(text)
    if stelle is None or 'ModuleTag_01' not in alt:
        fehler(f'{v}{b}: Zeichen-Module nicht gefunden')
    if b == 'ScudStorm':    # Tore, Schienen, Hebebühnen und Raketen bleiben, der Bau darum herum ist neu
        def verstecke(x):
            return x[0] if x[2].upper() == 'NONE' else f'{x[0]}\n      HideSubObject = {VERSTECKT}{" " + LICHTER if "N" in x[2][10:].upper() else ""}'
        neu = re.sub(r'^(\s*Model\s*=\s*)([^\s;]+)[^\n]*', verstecke, alt['ModuleTag_01'], flags=re.M)
        neu += haupt(m, k, v, 'ModuleTag_02') + lichter(m, 'ModuleTag_03')
    else:
        neu = haupt(m, k, v, 'ModuleTag_01') + lichter(m, 'ModuleTag_02')
    if b not in ('ScudStorm', 'StingerSite', 'TunnelNetwork'):
        neu += auflage(m, 'P', 'USER_1' if b == 'Palace' else 'GARRISONED', 'ModuleTag_JudgePanzer')
    if upgrade(v, b):
        neu += auflage(m, 'X' if upgrade(v, b) != NETZ or v else 'T', 'USER_2', 'ModuleTag_JudgeAufruestung')
    neu += ''.join(t for n, t in alt.items() if 'OfficersClub' in n)
    zeilen[stelle:stelle] = neu.rstrip('\n').split('\n')
    return '\n'.join(zeilen)


def wirkung(v, b, u, text):
    """Die neuen Module der Aufrüstung."""
    s = f'  Behavior = ModelConditionUpgrade ModuleTag_JudgeBild\n    ConditionFlag = USER_2\n    TriggeredBy = {u}\n  End\n'
    klein = 'Klein' if b in ('StingerSite', 'TunnelNetwork') else ''
    if u.endswith('Flickwerk'):
        s += (f'  Behavior = AutoHealBehavior ModuleTag_JudgeWirkung\n    StartsActive = No\n    TriggeredBy = {u}\n    HealingAmount = 8\n'
              '    HealingDelay = 1000\n    StartHealingDelay = 4000\n  End\n')
    elif u.endswith('Giftschutz'):
        s += (f'  Behavior = FireWeaponWhenDamagedBehavior ModuleTag_JudgeWirkung\n    StartsActive = No\n    TriggeredBy = {u}\n'
              + ''.join(f'    ReactionWeapon{z} = {W}Gift{klein}\n' for z in ('Pristine', 'Damaged', 'ReallyDamaged'))
              + '    DamageTypes = ALL\n    DamageAmount = 1\n  End\n')
    elif u.endswith('Sprengladung'):
        s += (f'  Behavior = FireWeaponWhenDeadBehavior ModuleTag_JudgeWirkung\n    StartsActive = No\n    TriggeredBy = {u}\n'
              f'    DeathWeapon = {W}Sprengung{klein}\n    ExemptStatus = UNDER_CONSTRUCTION\n  End\n')
    if not re.search(r'^\s*Behavior\s*=\s*ProductionUpdate\b', text, re.M):
        s += '  Behavior = ProductionUpdate ModuleTag_JudgeKauf\n  End\n'
    return s


def aufruesten(v, b, u, text):
    s = wirkung(v, b, u, text)
    text, n = re.subn(r'^(  Geometry\s*=)', lambda m: s + m[1], text, count=1, flags=re.M)
    if n != 1:
        fehler(f'{v}{b}: Geometry nicht gefunden')
    if u not in re.findall(r'^\s*UpgradeCameo\d\s*=\s*([^\s;]+)', text, re.M):
        frei = next(i for i in range(1, 6) if not re.search(rf'^\s*UpgradeCameo{i}\s*=', text, re.M))
        text = re.sub(r'^(  ButtonImage\s*=[^\n]*\n)', lambda m: f'{m[1]}  UpgradeCameo{frei} = {u}\n', text, count=1, flags=re.M)
    return text


def symbol(v, b, falsch=False):
    f = list(FASSUNG).index(v)
    return f'JGBSymbol{40 + FAELSCHUNG.index(b) * 4 + f if falsch else list(BAUTEN).index(b) * 4 + f}'


def leisten(text, name, knopf, objekt, tausch=True):
    """Knopf der Aufrüstung in die Leiste; -> (Text, Name einer Zusatzleiste nach dem Kauf oder None)"""
    m = re.search(rf'^CommandSet[ \t]+{name}[ \t]*(?:;[^\n]*)?\n.*?^(?:End|END)\b', text, re.S | re.M)
    if not m:
        fehler(f'Leiste {name} nicht gefunden')
    s = m[0]
    belegt = {int(a): b for a, b in re.findall(r'^\s*(\d+)\s*=\s*([^\s;]+)', s, re.M)}
    if knopf in belegt.values():
        return text, None
    if belegt.get(12) in (None, 'Command_Stop'):
        s = re.sub(r'^\s*12\s*=[^\n]*\n', '', s, flags=re.M)
        s = re.sub(r'^(End|END)\b', rf'  12 = {knopf}\n\1', s, flags=re.M)
        return text[:m.start()] + s + text[m.end():], None
    # Alles belegt: der Knopf nimmt bis zum Kauf den Platz des Sammelpunkts (geht auch mit Rechtsklick auf den Boden).
    if belegt.get(13) != 'Command_SetRallyPoint':
        fehler(f'Leiste {name} ist voll')
    danach = f'{objekt}JudgementAusgebautCommandSet' if tausch else None    # wechselt die Leiste schon aus anderem Grund, bleibt der Knopf
    voll = '\n\n' + s.replace(name, danach, 1) if danach else ''
    s = re.sub(r'^(\s*13\s*=\s*)\S+', rf'\g<1>{knopf}', s, flags=re.M)
    return text[:m.start()] + s + voll + text[m.end():], danach


def waffen():
    aus = ''
    for klein, r in (('', 115), ('Klein', 65)):
        aus += waffe(f'{W}Gift{klein}', PrimaryDamage='14.0', PrimaryDamageRadius=f'{r}.0', AttackRange='15.0', DamageType='POISON', DeathType='POISONED_BETA',
                     WeaponSpeed='600', FireFX='WeaponFX_' + ('Medium' if klein else 'Large') + 'PoisonFieldWeapon',
                     RadiusDamageAffects='ENEMIES NOT_AIRBORNE', DelayBetweenShots='1500', ClipSize='0', DamageDealtAtSelfPosition='Yes')
        aus += waffe(f'{W}Sprengung{klein}', PrimaryDamage='300.0' if klein else '600.0', PrimaryDamageRadius=f'{r * .6:.1f}', SecondaryDamage='120.0' if klein else '250.0',
                     SecondaryDamageRadius=f'{r * 1.1:.1f}', AttackRange='100.0', DamageType='EXPLOSION', DeathType='EXPLODED', WeaponSpeed='99999.0', ProjectileObject='NONE',
                     RadiusDamageAffects='ENEMIES NEUTRALS', DelayBetweenShots='0', ClipSize='1', ClipReloadTime='0', AutoReloadsClip='No', DamageDealtAtSelfPosition='Yes',
                     FireFX='WeaponFX_BombTruckHighExplosiveBombDetonation')
    return aus


def bilder():
    aus = ''
    for i in range(60):
        x, y = i % 8 * 256, i // 8 * 256
        aus += (f'MappedImage JGBSymbol{i}\n  Texture = JGBSYMB.tga\n  TextureWidth = 2048\n  TextureHeight = 2048\n'
                f'  Coords = Left:{x} Top:{y} Right:{x + 256} Bottom:{y + 204}\n  Status = NONE\nEnd\n\n')
    return aus


def build_files(ini, dateien):
    p, aus = 'Data\\INI\\', {}

    def lies(name):
        n = next((d for q in (aus, dateien, ini) for d in q if d.lower() == (p + name).lower()), None)
        return (n, next(q[n] for q in (aus, dateien, ini) if n in q)) if n else fehler(name)

    def objekt(datei, name, tausch):
        n, t = lies(f'Object\\{datei}.ini')
        t, k = re.subn(rf'^Object[ \t]+{name}[ \t]*(?:;[^\n]*)?\n.*?^End\b', lambda m: tausch(m[0]), t, count=1, flags=re.S | re.M | re.I)
        if k != 1:
            fehler(f'{name} nicht gefunden')
        aus[n] = t

    n_leiste, sets = lies('CommandSet.ini')
    for v, *_ in GENERAELE:
        for b in BAUTEN:
            name, u = f'{v}GLA{b}', upgrade(v, b)
            bild = f'  SelectPortrait = {symbol(v, b)}\n  ButtonImage = {symbol(v, b)}\n'

            def neu(t, echt=True):
                nonlocal sets
                t = zeichnen(v, b, t)
                if b != 'ScudStorm':    # der behält sein Bild, ohne Raketen wäre er nicht zu erkennen
                    t = re.sub(r'^\s*(?:SelectPortrait|ButtonImage)\s*=[^\n]*\n', '', t, flags=re.M)
                    t = re.sub(r'\n', '\n' + bild, t, count=1)
                if echt and u:
                    t = aufruesten(v, b, u, t)
                    knopf = 'Command_UpgradeGLACamoNetting' if u == NETZ else f'Command_JudgementGla{NEU[v]}'
                    for s in dict.fromkeys(re.findall(r'^\s*CommandSet\s*=\s*([^\s;]+)', t, re.M)):
                        if 'Worker' in s:      # die Kaserne der Demolition trägt im Original Leisten des Arbeiters, die nie an die Reihe kommen
                            continue
                        sets, danach = leisten(sets, s, knopf, name, 'CommandSetUpgrade' not in t)
                        if danach:
                            t = re.sub(r'^(  Geometry\s*=)', rf'  Behavior = CommandSetUpgrade ModuleTag_JudgeLeiste\n    CommandSet = {danach}\n    TriggeredBy = {u}\n  End\n\1',
                                       t, count=1, flags=re.M)
                return t
            objekt(DATEI[v], name, neu)
            if b in FAELSCHUNG:
                objekt(DATEI[v], f'{v}FakeGLA{b}', lambda t: neu(t, False))
        # Flugplatz und Panzerschmiede: haben ihr Modell schon, bekommen die Aufrüstung
        for datei, name, m in (('JudgementGlaLuft', 'JudgementGlaFlugplatz', 'JGBFP'), ('JudgementGlaPanzer', 'JudgementGlaSchmiede', 'JGBPS')):
            u = upgrade(v, name)

            def dazu(t):
                t, k = re.subn(r'^(  PlacementViewAngle\s*=)', lambda x: auflage(m + FASSUNG[v], 'X', 'USER_2', 'ModuleTag_JudgeAufruestung') + x[1], t, count=1, flags=re.M)
                return aufruesten(v, name, u, t) if k == 1 else fehler(name)
            objekt(datei, v + name, dazu)
            n, t = lies(f'CommandSet\\{datei}.ini')
            aus[n], danach = leisten(t, f'{v}{name}CommandSet', 'Command_UpgradeGLACamoNetting' if u == NETZ else f'Command_JudgementGla{NEU[v]}', name)
            if danach:
                fehler(f'{name}: Leiste voll')
    # Karten und Kampagne benutzen diese ohne eigene Aufrüstung
    for name, b in (('GLATunnelNetworkNoSpawn', 'TunnelNetwork'), ('GLAStingerSiteNoHole', 'StingerSite'), ('GLAArmsDealerNoHole', 'ArmsDealer')):
        objekt('FactionBuilding', name, lambda t: zeichnen('', b, t))
    aus[n_leiste] = sets

    # Knöpfe: neue Bilder zum Bauen, das Tarnnetz bekommt ein passendes Bild
    n, t = lies('CommandButton.ini')
    for v in FASSUNG:
        for b in BAUTEN:
            for falsch in (False, True) if b in FAELSCHUNG else (False,) if b != 'ScudStorm' else ():
                k = f'{v}Command_Construct{"Fake" if falsch else ""}GLA{b}'
                t, x = re.subn(rf'(^CommandButton[ \t]+{k}[ \t]*(?:;[^\n]*)?\n(?:(?!^End\b).)*?^\s*ButtonImage\s*=\s*)\S+', rf'\g<1>{symbol(v, b, falsch)}', t, count=1, flags=re.S | re.M)
                if x != 1:
                    fehler(f'Knopf {k} nicht gefunden')
    t, x = re.subn(r'(^CommandButton[ \t]+Command_UpgradeGLACamoNetting[ \t]*\n(?:(?!^End\b).)*?^\s*ButtonImage\s*=\s*)\S+', r'\g<1>JGBSymbol38', t, count=1, flags=re.S | re.M)
    if x != 1:
        fehler('Knopf des Tarnnetzes nicht gefunden')
    aus[n] = t
    n, t = lies('Upgrade.ini')
    aus[n], x = re.subn(rf'(^Upgrade[ \t]+{NETZ}[ \t]*\n(?:(?!^End\b).)*?^\s*ButtonImage\s*=\s*)\S+', r'\g<1>JGBSymbol38', t, count=1, flags=re.S | re.M)
    if x != 1:
        fehler('Upgrade des Tarnnetzes nicht gefunden')
    kopf, auf, knopf = '; GLA-Gebäude, erzeugt von GameData/Judgement/gla_bauten.py\n\n', '', ''
    for v, e in NEU.items():
        i = 36 + list(FASSUNG).index(v)
        auf += (f'Upgrade Upgrade_JudgementGla{e}\n  DisplayName = UPGRADE:JudgementGla{e}\n  Type = OBJECT\n  BuildTime = {ZEIT}\n  BuildCost = {KOSTEN}\n'
                f'  ButtonImage = JGBSymbol{i}\nEnd\n\n')
        knopf += (f'CommandButton Command_JudgementGla{e}\n  Command = OBJECT_UPGRADE\n  Upgrade = Upgrade_JudgementGla{e}\n  Options = OK_FOR_MULTI_SELECT\n'
                  f'  TextLabel = CONTROLBAR:JudgementGla{e}\n  ButtonImage = JGBSymbol{i}\n  ButtonBorderType = UPGRADE\n  DescriptLabel = CONTROLBAR:ToolTipJudgementGla{e}\nEnd\n\n')
    for ordner, inhalt in (('Upgrade', auf), ('CommandButton', knopf), ('Weapon', waffen()), ('MappedImages\\HandCreated', bilder())):
        aus[f'{p}{ordner}\\JudgementGlaBauten.ini'] = kopf + inhalt
    return aus
