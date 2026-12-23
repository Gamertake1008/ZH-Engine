"""Computergegner China: Stahlwerk im Bauplan, neue Fähigkeiten und Trupps mit allen neuen Einheiten in den Gefecht-Skripten.

Vorlagen sind Chinas eigene Skripte und Trupps. aidata() und skripte() ruft judgement_big.py nach den Fassungen der anderen Seiten auf.
"""
import copy
import re

import scb
from china import GENERAELE, fehler
from china_forschung import SCHLAG
from china_infanterie import TRUPPE
from china_luft import ARTEN, SPEZIAL
from china_panzer import PANZER

SPIELER = {'': 'SkirmishChina', 'Tank_': 'SkirmishChinaTankGeneral', 'Infa_': 'SkirmishChinaInfantryGeneral', 'Nuke_': 'SkirmishChinaNukeGeneral'}
#  Platz des Stahlwerks: die größte Lücke im Bauplan jedes Generals
PLATZ = {'': 'X:140.00 Y:550.00', 'Infa_': 'X:620.00 Y:770.00', 'Tank_': 'X:640.00 Y:740.00', 'Nuke_': 'X:720.00 Y:180.00'}
MITTE, SEITE, HINTEN = ('China Attack Sequence ' + x for x in ('Center', 'Flank', 'Back'))
WACHE, AUSSEN = 'China Guard Base', 'China Guard Base Outer'
#  Name, Welle, Einheiten, Angriff (None = nur bewachen). Pz0-4 Stahlwerk, Inf0-2 Kaserne, L: Flugplatz (Spezial = Sonderflugzeug)
TRUPPS = (
    ('N 1W Scouts', '1ST_WAVE_N', (('Inf0', 3),), MITTE),
    ('N 2W Works', '2ND_WAVE_N', (('Pz0', 2), ('Inf0', 2)), SEITE),
    ('N 2W Helis', '2ND_WAVE_N', (('Heli', 2),), MITTE),
    ('N 3W Works', '3RD_WAVE_N', (('Pz1', 2), ('Pz2', 1)), MITTE),
    ('N 3W Squad', '3RD_WAVE_N', (('Inf0', 3), ('Inf1', 2)), SEITE),
    ('N 3W Jets', '3RD_WAVE_N', (('Jaeger', 2),), None),
    ('N 4W Bombers', '4TH_WAVE_N', (('Bomber', 2),), HINTEN),
    ('N 4W Hero', '4TH_WAVE_N', (('Inf2', 1), ('Inf0', 2)), MITTE),
    ('N 4W Super', '4TH_WAVE_N', (('Pz4', 1), ('Pz3', 1)), MITTE),
    ('H 1W Scouts', '1ST_WAVE_H', (('Inf0', 4),), MITTE),
    ('H 2W Works', '2ND_WAVE_H', (('Pz0', 2), ('Pz1', 1)), SEITE),
    ('H 2W Squad', '2ND_WAVE_H', (('Inf0', 3), ('Inf1', 2)), MITTE),
    ('H 2W Copters', '2ND_WAVE_H', (('Kopter', 1), ('Jaeger', 1)), None),
    ('H 3W Works', '3RD_WAVE_H', (('Pz1', 2), ('Pz2', 1), ('Pz3', 1)), MITTE),
    ('H 3W Drones', '3RD_WAVE_H', (('Drohne', 2),), HINTEN),
    ('H 3W Helis', '3RD_WAVE_H', (('Heli', 2),), SEITE),
    ('H 4W Hero', '4TH_WAVE_H', (('Inf2', 1), ('Inf1', 2)), SEITE),
    ('H 4W Super', '4TH_WAVE_H', (('Pz4', 1), ('Pz3', 1)), MITTE),
    ('H 4W Bombers', '4TH_WAVE_H', (('Bomber', 2), ('Jaeger', 1)), HINTEN),
    ('H 4W Special', '4TH_WAVE_H', (('Spezial', 1),), SEITE),
    ('H 5W Works', '5TH_WAVE_H', (('Pz2', 3), ('Pz1', 1)), HINTEN),
    ('H 5W Special', '5TH_WAVE_H', (('Spezial', 2),), MITTE),
)


def objekt(v, e):
    if e[:2] == 'Pz':
        return f'{v}JudgementChinaPz{PANZER[v][int(e[2])]}'
    if e[:3] == 'Inf':
        return f'{v}JudgementChinaInf{TRUPPE[v][int(e[3])]}'
    return f'{v}JudgementChina{SPEZIAL[v] if e == "Spezial" else e}'


def aidata(text):
    for v, (side, *_) in GENERAELE.items():
        neu = (f'    Structure {v}JudgementChinaStahlwerk\n      Location = {PLATZ[v]}\n      Rebuilds = 0\n      Angle = -45.00\n'
               '      InitiallyBuilt = No\n      AutomaticallyBuild = No\n    END\n')
        text, n = re.subn(rf'(^[ \t]*SkirmishBuildList[ \t]+{side}[ \t]*\n.*?)(^[ \t]*END[ \t]*;[ \t]*SkirmishBuildList)', lambda m: m[1] + neu + m[2], text,
                          count=1, flags=re.S | re.M | re.I)
        if n != 1:
            fehler(f'AIData.ini: Bauliste {side} nicht gefunden')
    return text


def tausche(knoten, tausch):
    """Namen in allen Bedingungen und Aktionen eines Skripts ersetzen."""
    if knoten[0] in ('Condition', 'ScriptAction', 'ScriptActionFalse'):
        knoten[2][2] = [p if p[0] == scb.COORD3D else (*p[:3], tausch.get(p[3], p[3])) for p in knoten[2][2]]
    for k in knoten[3]:
        tausche(k, tausch)


def skripte(daten):
    tab, baum = scb.lies(daten)
    teile = {k[0]: k for k in baum}
    listen = dict(zip([n for n, _ in teile['ScriptsPlayers'][2][1]], teile['PlayerScriptsList'][3]))
    trupps = teile['ScriptTeams'][2]

    def alle(spieler):
        return [s for g in listen[spieler][3] for s in (g[3] if g[0] == 'ScriptGroup' else [g])]

    def gruppe(spieler, name):
        t = [g for g in listen[spieler][3] if g[0] == 'ScriptGroup' and g[2][0] == name]
        return t[0][3] if len(t) == 1 else fehler(f'Skripte: {spieler} {name}: {len(t)} Treffer')

    def kopie(ort, alt, neu, tausch):
        t = [s for s in ort if s[2][0] == alt]
        if len(t) != 1:
            fehler(f'Skripte: {alt}: {len(t)} Treffer')
        s = copy.deepcopy(t[0])
        s[2][0] = neu
        tausche(s, tausch)
        return s

    je = {'Aircraft': [f'{v}JudgementChina{e}' for v in GENERAELE for e in (*ARTEN, SPEZIAL[v])],
          'Infantry': [f'{v}JudgementChinaInf{e}' for v in GENERAELE for e in TRUPPE[v]],
          'Tanks': [f'{v}JudgementChinaPz{PANZER[v][i]}' for v in GENERAELE for i in (0, 1, 4)],
          'Artillery': [f'{v}JudgementChinaPz{PANZER[v][2]}' for v in GENERAELE],
          'Utility': [f'{v}JudgementChinaPz{PANZER[v][3]}' for v in GENERAELE],
          'Base Factories': [f'{v}JudgementChinaStahlwerk' for v in GENERAELE]}
    for spieler in listen:      # jede KI soll die neuen Einheiten erkennen
        for s in alle(spieler):
            if s[0] != 'Script' or not s[2][0].endswith('Define Object Lists'):
                continue
            for art, dazu in je.items():
                i = max(i for i, k in enumerate(s[3]) if k[0] == 'ScriptAction' and k[2][1] == 'OBJECTLIST_ADDOBJECTTYPE' and k[2][2][0][3] == art)
                neu = [copy.deepcopy(s[3][i]) for _ in dazu]
                for k, o in zip(neu, dazu):
                    k[2][2][1] = (*k[2][2][1][:3], o)
                s[3][i + 1:i + 1] = neu

    vorlage = {w: d for d in trupps for k, _, w in d if k == 'teamName' and w in ('China H 4TH Wave Air B', 'China N 2W Base Guards')}
    for v, spieler in SPIELER.items():
        for stufe, kurz in (('Normal', 'N'), ('Hard', 'H')):
            von = gruppe('SkirmishChina', f'China Base Building - {stufe}')
            nach = gruppe(spieler, f'China Base Building - {stufe}')
            nach.append(kopie(von, f'China Air Field - {kurz}', f'China Steelworks - {kurz}', {'ChinaSupplyCenter': f'{v}ChinaWarFactory', 'ChinaAirfield': f'{v}JudgementChinaStahlwerk'}))
            if not any(s[2][0] == f'China Air Field - {kurz}' for s in nach):       # der Panzergeneral baute nie einen Flugplatz
                nach.append(kopie(von, f'China Air Field - {kurz}', f'China Air Field - {kurz}', {'ChinaSupplyCenter': f'{v}ChinaSupplyCenter', 'ChinaAirfield': f'{v}ChinaAirfield'}))
        kraft = gruppe(spieler, 'China Generals Powers')
        for k in ('Schwarm', SCHLAG[v]):
            for ende in ('', ' - H'):
                for teil in ('AI', 'Fire'):
                    kraft.append(kopie(kraft, f'China EMP {teil}{ende}', f'China {k} {teil}{ende}', {
                        'SuperweaponEMPPulse': f'SuperweaponJudgementChina{k}', **{f'China EMP {t}{ende}': f'China {k} {t}{ende}' for t in ('AI', 'Fire')}}))
        da = {s[2][0] for s in alle(spieler)}
        for name, welle, einheiten, angriff in TRUPPS:
            w = {k: (t, x) for k, t, x in vorlage['China H 4TH Wave Air B' if angriff else 'China N 2W Base Guards']}
            w.update(teamName=(3, f'{spieler[8:]} {name}'), teamOwner=(3, spieler), teamProductionCondition=(3, f'_CHINA_{welle}'), teamOnCreateScript=(3, WACHE if angriff else AUSSEN))
            for i in range(1, 8):
                e, n = einheiten[i - 1] if i <= len(einheiten) else (None, 0)
                if e:
                    w[f'teamUnitType{i}'] = (3, objekt(v, e))
                elif f'teamUnitType{i}' in w:
                    w[f'teamUnitType{i}'] = (3, '<none>')
                if e or f'teamUnitMaxCount{i}' in w:
                    w[f'teamUnitMaxCount{i}'] = w[f'teamUnitMinCount{i}'] = (1, n)
            for k, (t, x) in list(w.items()):
                if k.startswith('teamGenericScriptHook') and isinstance(x, str) and x.startswith('China Attack Sequence') and angriff:
                    w[k] = (t, angriff)
                if isinstance(w[k][1], str) and w[k][1] and (k.endswith('Script') or k == 'teamProductionCondition' or 'ScriptHook' in k) and w[k][1] not in da:
                    fehler(f'{spieler} {name}: Skript {w[k][1]} fehlt')
            trupps.append([(k, t, x) for k, (t, x) in w.items()])
    return scb.schreibe(tab, baum)
