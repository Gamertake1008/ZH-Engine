"""Chinas Gebäude: alle zwölf Bauwerke des Originals, je General als eigenes Bauwerk nach chinesischen Vorbildern, und je General
eine Aufrüstung, die man an jedem Gebäude einzeln kauft und dann auch sieht:

  China        Lautsprecher    heilen eigene Truppen und Fahrzeuge in der Nähe
  Panzer       Panzerplatten   das Gebäude nimmt ein Viertel weniger Schaden
  Infanterie   Dachposten      ein Maschinengewehr auf dem Gebäude schießt auf Feinde (Gatling: mehr Reichweite und Wirkung)
  Atom         Reaktorkern     wer das Gebäude beschießt, wird verstrahlt, wenn er nahe ist

Geändert werden die Zeichen-Module, Symbole und einzelne neue Module der Originale; Leben, Maße, Ausgänge, Docks, Rollbahnen und
Kosten bleiben, die Knochen dafür liegen in den neuen Modellen an denselben Stellen. Die Gerüste beim Bauen sind die des Originals.
Modelle, Texturen und Knopfbilder (JCB...) stehen in ChinaBauten*ZH.big, gebaut von scripts/models/china/bauten_aus.py.
Das Atomsilo des Atom-Generals behält das Modell der MIRV (JGMIRV) und bekommt nur Anbauten.
Läuft nach den anderen China-Teilen, damit deren Knöpfe in den Leisten schon stehen.
"""
import re

from china import GENERAELE, bild, block, ersetze, fehler, leiste, lies, ohne_kommentar, ohne_modul, original, waffe

F = {v: g[1] for v, g in GENERAELE.items()}
#          Name im Spiel -> Kürzel im Modellnamen (Reihenfolge wie NAME in bauten_aus.py)
BAUTEN = {'CommandCenter': 'CC', 'Barracks': 'BA', 'WarFactory': 'WF', 'Airfield': 'AF', 'PropagandaCenter': 'PC', 'SupplyCenter': 'SC',
          'PowerPlant': 'PP', 'Bunker': 'BU', 'GattlingCannon': 'GC', 'SpeakerTower': 'ST', 'InternetCenter': 'IC', 'NuclearMissileLauncher': 'NM'}
DATEI = {'': 'FactionBuilding', 'Tank_': 'TankGeneral', 'Infa_': 'InfantryGeneral', 'Nuke_': 'NukeGeneral'}
NEU = {'': 'Lautsprecher', 'Tank_': 'Panzerplatten', 'Infa_': 'Dachposten', 'Nuke_': 'Reaktorkern'}
KOSTEN, ZEIT = 500, '8.0'
W = 'JudgementChinaBau'
MINEN = 'Upgrade_ChinaMines'
# Platz des Knopfes, sonst 11. Bei vollen Leisten steht er auf Platz 13, bis er gekauft ist (Sammelpunkt oder Halt, beides geht auch
# mit der Maus oder der Taste); danach kommt die unveränderte Leiste des Originals zurück.
PLATZ = {('Tank_', 'WarFactory'): 10, ('Infa_', 'WarFactory'): 5, ('Nuke_', 'NuclearMissileLauncher'): 9}
TAUSCH = {('', 'WarFactory'): 13, ('Nuke_', 'WarFactory'): 13, ('Infa_', 'Bunker'): 13}
BAU = 'PARTIALLY_CONSTRUCTED ACTIVELY_BEING_CONSTRUCTED'
SCHADEN = ('', 'DAMAGED', 'REALLYDAMAGED RUBBLE')


def upgrade(v):
    return f'Upgrade_JudgementChina{NEU[v]}'


def knopf(v):
    return f'Command_JudgementChina{NEU[v]}'


def flagge(name):
    """Zustand, der die Auflage zeigt; das Internetzentrum braucht USER_1 und USER_2 schon für die Satelliten"""
    return 'ARMED' if name == 'InternetCenter' else 'USER_2'


# ---------------------------------------------------------------- Zeichen-Module
def mische(*teile):
    return ' '.join(t for t in teile if t)


def zustaende(f, zusatz=''):
    """f(Zustand, Schaden, Schnee, Nacht) für jede Mischung aus Schaden, Nacht und Schnee"""
    return ''.join(f(mische(zusatz, s, 'NIGHT' * nacht, 'SNOW' * schnee), i, schnee, nacht)
                   for schnee in (0, 1) for nacht in (0, 1) for i, s in enumerate(SCHADEN))


DAMPF = {'JCBNMC': 'JudgementTaifunFunken', 'JCBNMI': 'JudgementDrachenSchale'}


def endung(schaden, schnee, zerfall=True):
    """Modell zum Zustand: im Schnee gibt es ein beschädigtes für beide Stufen, bewegliche Teile zerfallen nicht"""
    e = 'DS' if schnee and schaden else 'S' if schnee else ('', 'D', 'E' if zerfall else 'D')[schaden]
    return '_' + e if e else ''


def ohne_modell(*zusaetze):
    """Zustände ohne Modell, jede Mischung einzeln, damit die Suche nach dem besten Zustand eindeutig bleibt"""
    alle = [b for z in zusaetze for b in zustaende(lambda b, *_: b + '\n', z).split('\n') if b]
    return f'    ConditionState = {alle[0]}\n      Model = NONE\n    End\n' + ''.join(f'    AliasConditionState = {b}\n' for b in alle[1:])


def haupt(text, m, b):
    """Das erste Zeichen-Modul des Originals mit unseren Modellen: Zustände, Teilchen und Schussknochen bleiben"""
    aus, zustand, z = [], '', text.split('\n')
    for l in z:
        t = l.split('=')[0].split()
        t = t[0].lower() if t else ''
        if t in ('conditionstate', 'defaultconditionstate'):
            zustand = l.split('=')[1].split() if '=' in l else []
        elif t == 'model':
            if l.split('=')[1].strip().upper() != 'NONE':
                s = 2 if {'REALLYDAMAGED', 'RUBBLE'} & set(zustand) else 1 if 'DAMAGED' in zustand else 0
                l = f'      Model = {m}{endung(s, "SNOW" in zustand)}'
        elif t in ('animation', 'idleanimation', 'animationmode', 'animationspeedfactorrange', 'transitionkey', 'waitforstatetofinishifpossible'):
            if b != 'GattlingCannon':
                continue
            if t == 'animation':
                l = f'      Animation = {m}_A.{m}_A'
        elif t == 'flags' and 'ADJUST_HEIGHT' not in l:
            continue
        elif b == 'Barracks' and 'SmolderingFire' in l:       # das Feuerbecken im Hof der alten Kaserne
            continue
        elif 'BigMissileSteam' in l and m in DAMPF:            # was aus der bereiten Superwaffe kommt
            l = l.replace('BigMissileSteam', DAMPF[m])
        elif m == 'JCBPPI' and 'SteamVent' in l:               # Wind und Sonne dampfen nicht
            continue
        elif t == 'transitionstate':
            fehler(f'{m}: Übergang im Hauptmodul')
        aus.append(l)
    t = '\n'.join(aus)
    return t if 'OkToChangeModelColor' in t else t.replace('\n', '\n    OkToChangeModelColor = Yes\n', 1)


TURM = '      Turret = TURRET\n      TurretPitch = TURRETEL\n'      # die Schienenkanone; die Winkel kommen aus BarrageCannonUpdate


def teil(m, tag, k, verborgen=False, immer=None, bleibt=False, mehr=''):
    """Bewegliches Teil. k: {Zustand: (Bewegung, Art, Tempo)}; verborgen: nur in diesen Zuständen da; immer: Bewegung, solange nicht fast zerstört;
    bleibt: dann steht es still, statt zu verschwinden; mehr: weitere Zeilen je Zustand"""
    def z(b, s, sn, _, lauf=None):
        n = 'NONE' if immer and s == 2 and not bleibt else m + endung(s, sn, False)      # die Trümmer drehen sich nicht
        a = ''
        lauf = lauf or (immer if s < 2 else None)
        if lauf and lauf[0]:
            a = f'      Animation = {m}_{lauf[0]}.{m}_{lauf[0]}\n      AnimationMode = {lauf[1]}\n'
            a += f'      Flags = {lauf[3]}\n' if len(lauf) > 3 else ''
            a += f'      AnimationSpeedFactorRange = {lauf[2]} {lauf[2]}\n' if lauf[2] != 1 else ''
        return f'    ConditionState = {b or "NONE"}\n      Model = {n}\n{a}{mehr}    End\n'

    def bau(b, s, sn, _):
        return f'    ConditionState = {b}\n      Model = {m}{endung(s, sn, False)}\n      Flags = ADJUST_HEIGHT_BY_CONSTRUCTION_PERCENT\n{mehr}    End\n'
    t = f'  Draw = W3DModelDraw {tag}\n    OkToChangeModelColor = Yes\n'
    if verborgen:
        t += '    DefaultConditionState\n      Model = NONE\n    End\n' + zustaende(lambda b, *_: f'    AliasConditionState = {b}\n' if b else '')
    else:
        t += zustaende(z)
    for zustand, lauf in k.items():
        t += zustaende(lambda *a: z(*a, lauf=lauf), zustand) if lauf else ohne_modell(zustand)
    return t + (zustaende(bau, BAU) + ohne_modell('AWAITING_CONSTRUCTION', 'SOLD') if not verborgen else ohne_modell(BAU, 'AWAITING_CONSTRUCTION', 'SOLD')) + '  End\n'


def tor(m, tag, nr, auf=1, zu=1):
    return teil(m, tag, {f'DOOR_{nr}_OPENING': ('A', 'ONCE', auf, 'START_FRAME_FIRST'), f'DOOR_{nr}_WAITING_OPEN': ('A', 'MANUAL', 1, 'START_FRAME_LAST'),
                         f'DOOR_{nr}_WAITING_TO_CLOSE': ('A', 'MANUAL', 1, 'START_FRAME_LAST'), f'DOOR_{nr}_CLOSING': ('A', 'ONCE_BACKWARDS', zu, 'START_FRAME_LAST')})


#  Module des Originals, die wegfallen, und unsere beweglichen Teile dafür
def bewegliches(b, m):
    if b == 'CommandCenter':
        radar = {'RADAR_EXTENDING RADAR_UPGRADED': ('A', 'ONCE', 1, 'START_FRAME_FIRST'), 'RADAR_UPGRADED': ('L', 'LOOP', 1)}
        return ('02', '06'), tor(m + 'T', 'ModuleTag_JC02', 1) + teil(m + 'R', 'ModuleTag_JC03', radar, True)
    if b == 'WarFactory':
        return ('02', '05', '06'), tor(m + 'T', 'ModuleTag_JC02', 1, 0.5, 0.4) + teil(m + 'K', 'ModuleTag_JC03', {'ACTIVELY_CONSTRUCTING': ('A', 'LOOP', 1)})
    if b == 'Airfield':
        return ('02', '03', '04', '05'), ''.join(tor(m + e, f'ModuleTag_JC0{i}', nr, 1.25, 1.25) for i, (e, nr) in enumerate((('A', 4), ('B', 1), ('C', 3)), 2))      # Stellplatz 1 liegt in der mittleren Halle
    if b == 'PowerPlant' and m.endswith('I'):             # drei Windräder
        return (), ''.join(teil(f'{m}W{i}', f'ModuleTag_JC0{i + 6}', {}, immer=('A', 'LOOP', 1)) for i in (1, 2, 3))
    if b == 'PropagandaCenter':
        return ('02', '03'), tor(m + 'T', 'ModuleTag_JC02', 1)
    if b == 'InternetCenter':
        return ('02', '03', '04'), (teil(m + 'H', 'ModuleTag_JC02', {'USER_1': ('A', 'LOOP', 1), 'USER_1 USER_2': ('A', 'LOOP', 1)}, True)
                                    + teil(m + 'J', 'ModuleTag_JC03', {'USER_2': ('A', 'LOOP', 1), 'USER_1 USER_2': ('A', 'LOOP', 1)}, True))
    if b == 'NuclearMissileLauncher':
        bereit = {z: ('A', 'LOOP', 1) for z in ('DOOR_1_OPENING', 'DOOR_1_WAITING_OPEN', 'DOOR_1_WAITING_TO_CLOSE')}      # M: was leuchtet, wenn die Waffe bereit ist
        if m.endswith('C'):         # Wettermaschine: die Reifen drehen sich immer, geladen schneller
            schnell = {'DOOR_1_OPENING': ('A', 'LOOP', 2), 'DOOR_1_WAITING_OPEN': ('A', 'LOOP', 2), 'DOOR_1_WAITING_TO_CLOSE': ('A', 'LOOP', 5)}
            return ('05',), teil(m + 'T', 'ModuleTag_JC02', schnell, immer=('A', 'LOOP', 0.5), bleibt=True) + teil(m + 'M', 'ModuleTag_JC03', bereit, True)
        if m.endswith('P'):         # Schienenkanone: Rückstoß bei jedem Schuss
            return ('05',), teil(m + 'T', 'ModuleTag_JC02', {'FIRING_A': ('A', 'ONCE', 1, 'START_FRAME_FIRST')}, mehr=TURM) + teil(m + 'M', 'ModuleTag_JC03', bereit, True, mehr=TURM)
        return ('05',), teil(m + 'M', 'ModuleTag_JC03', bereit, True)
    return (), ''


def lichter(m, tag):
    """Zweites Modell nur mit den Lichtern; fast zerstörte Gebäude haben keinen Strom mehr"""
    def an(b, s, sn, nacht):
        return f'    ConditionState = {b}\n      Model = {m}_N\n    End\n' if nacht and s < 2 else ''
    aus = [b for b in zustaende(lambda b, s, sn, n: b + '\n' if b and (not n or s == 2) else '').split('\n') if b]
    return (f'  Draw = W3DModelDraw {tag}\n    DefaultConditionState\n      Model = NONE\n    End\n' + zustaende(an)
            + f'    ConditionState = {aus[0]}\n      Model = NONE\n    End\n' + ''.join(f'    AliasConditionState = {b}\n' for b in aus[1:])
            + ohne_modell(BAU, 'AWAITING_CONSTRUCTION', 'SOLD') + '  End\n')


def auflage(v, m, name, tag):
    """Die sichtbare Aufrüstung über dem Gebäude, beim Dachposten mit dem drehenden Gewehr"""
    fl = flagge(name)
    turm = ('      Turret = DPTURM\n      TurretPitch = DPROHR\n      WeaponFireFXBone = PRIMARY DPFEUER\n      WeaponLaunchBone = PRIMARY DPFEUER\n'
            '      WeaponMuzzleFlash = PRIMARY DPBLITZ\n') if v == 'Infa_' and name != 'GattlingCannon' else ''

    def da(b, s, schnee, nacht):
        return f'    ConditionState = {b}\n      Model = {m}U{"_E" if s == 2 and not schnee else ""}\n{turm}    End\n'
    return (f'  Draw = W3DModelDraw {tag}\n    OkToChangeModelColor = Yes\n    DefaultConditionState\n      Model = NONE\n    End\n'
            + zustaende(lambda b, *_: f'    AliasConditionState = {b}\n' if b else '') + zustaende(da, fl)
            + ohne_modell(BAU, 'AWAITING_CONSTRUCTION', 'SOLD', f'{fl} SOLD') + '  End\n')


def zeichenmodule(text):
    """-> [(Kennung, Modultext)] aller Draw-Module des Objekts"""
    return [(re.match(r'\s*Draw\s*=\s*\S+\s+(\S+)', m)[1], m) for m in re.findall(r'^  Draw\b.*?^  End[ \t]*\n', text, re.S | re.M | re.I)]


def zeichnen(v, b, text):
    m = f'JCB{BAUTEN[b]}{F[v]}'
    alt = dict(zeichenmodule(text))
    if v == 'Nuke_' and b == 'NuclearMissileLauncher':     # Modell der MIRV bleibt
        if 'ModuleTag_JG01' not in alt:
            fehler('Atomsilo der MIRV nicht gefunden')
        neu = ('  Draw = W3DModelDraw ModuleTag_JC02\n    OkToChangeModelColor = Yes\n'
               + zustaende(lambda z, s, sn, _: f'    ConditionState = {z or "NONE"}\n      Model = {m}{endung(s, sn)}\n    End\n')
               + zustaende(lambda z, s, sn, _: f'    ConditionState = {z}\n      Model = {m}{endung(s, sn)}\n      Flags = ADJUST_HEIGHT_BY_CONSTRUCTION_PERCENT\n    End\n', BAU)
               + ohne_modell('AWAITING_CONSTRUCTION', 'SOLD') + '  End\n' + lichter(m, 'ModuleTag_JC05'))
        letztes = list(alt.values())[-1]
        return text.replace(letztes, letztes + neu, 1)
    weg, neu = bewegliches(b, m)
    fehlt = {f'ModuleTag_{w}' for w in weg + ('01',)} - set(alt)
    if fehlt:
        fehler(f'{v}{b}: Zeichen-Module {fehlt} fehlen')
    for w in weg:
        text = text.replace(alt[f'ModuleTag_{w}'], '', 1)
    return text.replace(alt['ModuleTag_01'], haupt(alt['ModuleTag_01'], m, b) + neu + lichter(m, 'ModuleTag_JC05'), 1)


# ---------------------------------------------------------------- Aufrüstung
def wirkung(v, name, text):
    u = upgrade(v)
    if v == '':
        return text, f'''  Behavior = AutoHealBehavior ModuleTag_JC11
    StartsActive = No
    TriggeredBy = {u}
    HealingPercent = 4%
    HealingDelay = 1000
    Radius = 260.0
    KindOf = INFANTRY VEHICLE
    ForbiddenKindOf = AIRCRAFT
    RadiusParticleSystemName = JudgementChinaSchallwelle
    UnitHealPulseParticleSystemName = JudgementChinaHeilung
    SkipSelfForHealing = Yes
  End
'''
    if v == 'Tank_':
        # ArmorUpgrade der EMP-Minen hat im Original keine Wirkung (keine zweite Panzerung) und würde unsere sonst mit einschalten
        text = ohne_modul(text, r'= ArmorUpgrade\b')
        s = re.findall(r'^  ArmorSet\b.*?^  End[ \t]*\n', text, re.S | re.M)
        if len(s) != 1 or 'PLAYER_UPGRADE' in s[0]:
            fehler(f'{name}: Panzerung unerwartet')
        art = re.search(r'Armor\s*=\s*(\S+)', s[0])[1]
        grund = s[0] if 'Conditions' in s[0] else s[0].replace('\n', '\n    Conditions = None\n', 1)
        neu = re.sub(r'(Armor\s*=\s*)\S+', rf'\g<1>JudgementChinaPlatten{art}', re.sub(r'(Conditions\s*=)[^\n]*', r'\1 PLAYER_UPGRADE', grund), count=1)
        return text.replace(s[0], grund + neu), f'  Behavior = ArmorUpgrade ModuleTag_JC11\n    TriggeredBy = {u}\n  End\n'
    if v == 'Infa_':
        mod = f'  Behavior = WeaponSetUpgrade ModuleTag_JC11\n    TriggeredBy = {u}\n  End\n'
        s = re.findall(r'^  WeaponSet\b.*?^  End[ \t]*\n', text, re.S | re.M)
        if name == 'GattlingCannon':
            if len(s) != 1:
                fehler('Gatling: Waffen unerwartet')
            grund = s[0] if 'Conditions' in s[0] else s[0].replace('\n', '\n    Conditions = None\n', 1)
            neu = re.sub(r'(Conditions\s*=)[^\n]*', r'\1 PLAYER_UPGRADE', grund).replace('GattlingBuildingGunAir', W + 'GatlingLuft').replace('GattlingBuildingGun', W + 'Gatling')
            return text.replace(s[0], grund + neu), mod
        if s or re.search(r'AIUpdateInterface', text):
            fehler(f'{name}: hat schon eine Waffe')
        text = ersetze(text, r'^(  KindOf\s*=[^\n]*)', r'\1 CAN_ATTACK', 1, 1)
        waffen = f'''  WeaponSet
    Conditions = None
    Weapon = PRIMARY NONE
  End
  WeaponSet
    Conditions = PLAYER_UPGRADE
    Weapon = PRIMARY {W}Dachgewehr
  End
'''
        return ersetze(text, r'^(  ArmorSet\b)', lambda q: waffen + q[1], 1, 1), mod + '''  Behavior = AIUpdateInterface ModuleTag_JC12
    Turret
      ControlledWeaponSlots = PRIMARY
      TurretTurnRate = 180
      TurretPitchRate = 120
      AllowsPitch = Yes
      MinPhysicalPitch = -45
      FirePitch = 0
      NaturalTurretPitch = 0
      MinIdleScanInterval = 2000
      MaxIdleScanInterval = 6000
      MinIdleScanAngle = 0
      MaxIdleScanAngle = 90
    End
    AutoAcquireEnemiesWhenIdle = Yes
    MoodAttackCheckRate = 500
  End
'''
    return text, f'''  Behavior = FireWeaponWhenDamagedBehavior ModuleTag_JC11
    StartsActive = No
    TriggeredBy = {u}
    ReactionWeaponPristine = {W}Strahlung
    ReactionWeaponDamaged = {W}Strahlung
    ReactionWeaponReallyDamaged = {W}StrahlungStark
    DamageTypes = ALL
    DamageAmount = 1
  End
'''


def aufruesten(v, name, text, m=None):
    """Gibt einem Gebäude (Text des Objekts) Wirkung, Modell und Anzeige der Aufrüstung; die Knopfleiste macht knopfleiste().
    v: Vorsilbe des Generals, name: Name ohne Vorsilbe und 'China', m: Modellname ohne U (Stahlwerk: JCBSW<Fassung>)"""
    m = m or f'JCB{BAUTEN[name]}{F[v]}'
    text, neu = wirkung(v, name, text)
    neu += f'  Behavior = ModelConditionUpgrade ModuleTag_JC13\n    ConditionFlag = {flagge(name)}\n    TriggeredBy = {upgrade(v)}\n  End\n'
    letztes = zeichenmodule(text)[-1][1]
    text = text.replace(letztes, letztes + auflage(v, m, name, 'ModuleTag_JC06'), 1)
    n = len(re.findall(r'^  UpgradeCameo\d', text, re.M))
    if n < 5:
        text = ersetze(text, r'^(  Draw\b)', lambda q: f'  UpgradeCameo{n + 1} = {upgrade(v)}\n{q[1]}', 1, 1)
    return ersetze(text, r'^(  Geometry\s*=)', lambda q: neu + q[1], 1, 1)


def satz(sets, name):
    m = re.search(rf'^CommandSet[ \t]+{re.escape(name)}[ \t]*(?:;[^\n]*)?\n(.*?)^(?:End|END)\b', sets, re.S | re.M)
    if not m:
        fehler(f'CommandSet {name} nicht gefunden')
    return {int(i): b for i, b in re.findall(r'^\s*(\d+)\s*=\s*(\S+)', m[1], re.M)}


def setze_satz(name, k):
    return f'CommandSet {name}\n' + ''.join(f'  {i} = {b}\n' for i, b in sorted(k.items())) + 'End\n\n'


def knopfleiste(v, name, text, sets, geteilt):
    """-> (Objekt, CommandSet.ini, neue Leisten). Leisten, die nur dieses Gebäude benutzt, bekommen den Knopf direkt; geteilte werden kopiert."""
    neu = ''
    if (v, name) in TAUSCH:
        platz = TAUSCH[v, name]
        a, b = re.findall(r'^\s*CommandSet\s*=\s*(\S+)', text, re.M)
        ka, kb = satz(sets, a), satz(sets, b)
        na, nb = (f'{v}{W}{name}CommandSet{e}' for e in ('', 'Upgrade'))
        if not (platz in ka and platz in kb and 11 in ka):
            fehler(f'{v}{name}: Leiste ist gar nicht voll')
        neu = setze_satz(na, {**ka, platz: knopf(v)}) + setze_satz(nb, {**kb, platz: knopf(v)})
        text = ersetze(text, r'^(  CommandSet\s*=\s*)\S+', rf'\g<1>{na}', 1, 1)
        text = ersetze(text, rf'^(    CommandSet\s*=\s*){b}\b[^\n]*\n', rf'\g<1>{nb}\n    CommandSetAlt = {b}\n    TriggerAlt = {upgrade(v)}\n', 1, 1)
        zurueck = (f'  Behavior = CommandSetUpgrade ModuleTag_JC14\n    CommandSet = {a}\n    CommandSetAlt = {b}\n    TriggerAlt = {MINEN}\n    TriggeredBy = {upgrade(v)}\n  End\n')
        return ersetze(text, r'^(  Geometry\s*=)', lambda q: zurueck + q[1], 1, 1), sets, neu
    platz = PLATZ.get((v, name), 11)
    for s in dict.fromkeys(re.findall(r'^\s*(?:CommandSet|CommandSetAlt)\s*=\s*(\S+)', text, re.M)):
        if s in geteilt:
            k = satz(sets, s)
            if platz in k:
                fehler(f'{s}: Platz {platz} ist belegt')
            n = f'{v}{W}{s.replace(v, "", 1) if v else s}'.replace('BauChina', 'Bau')
            neu += setze_satz(n, {**k, platz: knopf(v)})
            text = ersetze(text, rf'^(\s*(?:CommandSet|CommandSetAlt)\s*=\s*){re.escape(s)}[ \t]*$', rf'\g<1>{n}')
        else:
            sets = leiste(sets, s, {platz: knopf(v)})
    return text, sets, neu


# ---------------------------------------------------------------- Waffen, Panzerungen, Knöpfe, Symbole
def waffen(ini):
    aus = waffe(W + 'Dachgewehr', PrimaryDamage='12.0', PrimaryDamageRadius='0.0', AttackRange='190.0', DamageType='SMALL_ARMS', DeathType='NORMAL', WeaponSpeed='999999.0',
                ProjectileObject='NONE', FireFX='WeaponFX_GenericMachineGunFire', FireSound='RedGuardWeapon', RadiusDamageAffects='ALLIES ENEMIES NEUTRALS',
                DelayBetweenShots=300, ClipSize=0, ClipReloadTime=0, AntiAirborneInfantry='Yes')
    for alt, neu in (('GattlingBuildingGun', 'Gatling'), ('GattlingBuildingGunAir', 'GatlingLuft')):
        t = ersetze(original(ini, 'Weapon', alt), r'^Weapon[ \t]+\S+', f'Weapon {W}{neu}')
        for f, k in (('PrimaryDamage', 1.2), ('AttackRange', 1.15)):
            t = ersetze(t, rf'^(\s*{f}\s*=\s*)([\d.]+)', lambda q: f'{q[1]}{round(float(q[2]) * k, 1)}')
        aus += t + '\n'
    for n, schaden, radius in (('Strahlung', '14.0', '110.0'), ('StrahlungStark', '22.0', '130.0')):
        aus += waffe(W + n, PrimaryDamage=schaden, PrimaryDamageRadius=radius, AttackRange=radius, DamageType='RADIATION', DeathType='NORMAL', WeaponSpeed='99999.0', ProjectileObject='NONE',
                     FireFX='WeaponFX_SmallRadiationFieldWeapon', RadiusDamageAffects='ENEMIES NOT_AIRBORNE', DamageDealtAtSelfPosition='Yes', DelayBetweenShots=1500, ClipSize=0, ClipReloadTime=0)
    return aus


def panzerungen(ini, arten):
    """Kopien der Gebäude-Panzerungen mit einem Viertel weniger Schaden"""
    aus = ''
    for a in arten:
        t = original(ini, 'Armor', a)
        t = ersetze(t, r'^Armor[ \t]+\S+', f'Armor JudgementChinaPlatten{a}', 1, 1)
        if not re.search(r'=\s*DEFAULT\s', t, re.I):
            t = t.replace('\n', '\n  Armor = DEFAULT 100%\n', 1)
        aus += ersetze(t, r'(\d+(?:\.\d+)?)%', lambda q: f'{round(float(q[1]) * .75, 2):g}%') + '\n'
    return aus


def knoepfe():
    aus = up = ''
    for v, n in NEU.items():
        up += block('Upgrade', upgrade(v), DisplayName=f'UPGRADE:JudgementChina{n}', Type='OBJECT', BuildTime=ZEIT, BuildCost=KOSTEN, ButtonImage=f'JCBSymbolUP{F[v]}')
        aus += block('CommandButton', knopf(v), Command='OBJECT_UPGRADE', Upgrade=upgrade(v), Options='OK_FOR_MULTI_SELECT', TextLabel=f'CONTROLBAR:JudgementChina{n}',
                     ButtonImage=f'JCBSymbolUP{F[v]}', ButtonBorderType='UPGRADE', DescriptLabel=f'CONTROLBAR:ToolTipJudgementChina{n}')
    return aus, up


SYMBOLE = [k + f for f in 'CPIN' for k in [*BAUTEN.values(), 'UP']]      # wie SYMBOLE in bauten_aus.py


def objekt_ersetzen(text, name, f):
    """wendet f auf den Block 'Object name' einer Datei an"""
    m = re.search(rf'^Object[ \t]+{re.escape(name)}[ \t]*(?:;[^\n]*)?\n.*?^End\b[^\n]*', text, re.S | re.M)
    if not m:
        fehler(f'Object {name} nicht gefunden')
    alt = ohne_kommentar(m[0]).replace('\t', '    ') + '\n'
    alt = re.sub(r'\n\s*\n+', '\n', re.sub(r'[ \t]*//[^\n]*', '', alt))
    return text[:m.start()] + f(alt).rstrip('\n') + text[m.end():]


def lautsprecher_teilchen():
    """Schallwelle, die die Reichweite der Lautsprecher zeigt, und Funken an jedem, der gerade geheilt wird"""
    from china_superwaffen import S0, teilchen
    return (teilchen('JudgementChinaSchallwelle', 'EXSonic2.tga', 'ADDITIVE', (46, 46), (30, 30), (16.5, 16.5), [((150, 120, 30), 0), ((90, 60, 12), 26), (S0, 46)], (1, 1), ('PUNKT',),
                     ('AUSSEN', 0, 0, 0, 0), takt=(60, 60), boden='Yes', dreh=(0, 0), drift=(0, 0, .12))
            + teilchen('JudgementChinaHeilung', 'EXSpark02.tga', 'ADDITIVE', (22, 30), (3.4, 5.2), (-.04, 0), [((90, 255, 120), 0), ((60, 190, 80), 16), (S0, 30)], (5, 7), ('RING', 7, 6),
                       ('ORTHO', -.05, .05, -.05, .05, .3, .6), dauer=1))


def build_files(ini, dateien):
    aus = {}
    pfad_sets, sets = lies('CommandSet.ini', dateien, ini)
    pfad_kn, kn = lies('CommandButton.ini', dateien, ini)
    alle = '\n'.join({**{k.lower(): t for k, t in ini.items()}, **{k.lower(): t for k, t in dateien.items() if isinstance(t, str) and k.lower().endswith('.ini')}}.values())
    # Wer benutzt welche Leiste? Nur was genau ein Objekt benutzt, wird an Ort und Stelle geändert.
    nutzer = {}
    for o, rumpf in re.findall(r'^(?:Object|ChildObject|ObjectReskin)[ \t]+(\S+)[^\n]*\n(.*?)^End\b', alle, re.S | re.M):
        for s in re.findall(r'^\s*(?:CommandSet|CommandSetAlt)\s*=\s*(\S+)', rumpf, re.M):
            nutzer.setdefault(s, set()).add(o)
    geteilt = {s for s, o in nutzer.items() if len(o) > 1}
    neue_sets, arten = '', []
    for v, d in DATEI.items():
        pfad, text = lies(f'Object\\{d}.ini', dateien, ini)
        for b, k in BAUTEN.items():
            def tu(t):
                nonlocal sets, neue_sets
                t = zeichnen(v, b, t)
                if not (v == 'Nuke_' and k == 'NM'):
                    t = ersetze(t, r'^(  (?:SelectPortrait|ButtonImage)\s*=\s*)\S+', rf'\g<1>JCBSymbol{k}{F[v]}')
                t = aufruesten(v, b, t)
                t, sets, n = knopfleiste(v, b, t, sets, geteilt)
                neue_sets += n
                return t
            text = objekt_ersetzen(text, f'{v}China{b}', tu)
            if not (v == 'Nuke_' and k == 'NM'):
                kn = knopfbild(kn, f'{v}Command_ConstructChina{b}', f'JCBSymbol{k}{F[v]}')
        aus[pfad] = text
    # Das Stahlwerk (china_panzer.py) bekommt dieselbe Aufrüstung
    for pfad, t in list(dateien.items()):
        if isinstance(t, str) and re.search(r'^Object[ \t]+\w*JudgementChinaStahlwerk\b', t, re.M):
            sw = lambda v: f'{v}JudgementChinaStahlwerk'
            for v in GENERAELE:
                def tu(o):
                    return aufruesten(v, 'Stahlwerk', o, 'JCBSW' + F[v])
                t = objekt_ersetzen(aus.get(pfad, t), sw(v), tu)
                aus[pfad] = t
                for e in ('CommandSet', 'CommandSetUpgrade'):
                    for q, s in {**dateien, **aus}.items():
                        if isinstance(s, str) and re.search(rf'^CommandSet[ \t]+{sw(v)}{e}[ \t]*$', s, re.M):
                            aus[q] = leiste(s, sw(v) + e, {11: knopf(v)})
                            break
                    else:
                        fehler(f'Leiste {sw(v)}{e} fehlt')
            break
    for t in aus.values():
        arten += re.findall(r'JudgementChinaPlatten(\w+)', t)
    buttons, ups = knoepfe()
    aus[pfad_sets], aus[pfad_kn] = sets, kn
    kopf, d, P = '; Chinas Gebäude, erzeugt von GameData/Judgement/china_bauten.py\n\n', 'JudgementChinaBauten.ini', 'Data\\INI\\'
    bilder = ''.join(bild(f'JCBSymbol{n}', 'JCBSYMB.tga', i % 8 * 256, i // 8 * 204, 256, 204, 2048, 2048) for i, n in enumerate(SYMBOLE))
    for o, t in (('ParticleSystem', lautsprecher_teilchen()), ('Weapon', waffen(ini)), ('Armor', panzerungen(ini, sorted(set(arten)))), ('Upgrade', ups), ('CommandButton', buttons), ('CommandSet', neue_sets), ('MappedImages\\HandCreated', bilder)):
        aus[f'{P}{o}\\{d}'] = kopf + t
    return aus


def knopfbild(text, name, b):
    text, n = re.subn(rf'(^CommandButton[ \t]+{re.escape(name)}[ \t]*(?:;[^\n]*)?\n(?:(?!^End).)*?^\s*ButtonImage\s*=\s*)\S+', rf'\g<1>{b}', text, count=1, flags=re.S | re.M)
    return text if n == 1 else fehler(f'Knopf {name} nicht gefunden')
