"""GLA-Luftwaffe, neue GLA-Infanterie und GLA-Panzer für den Computergegner: Bauplatz in AIData.ini, Skripte und Trupps in den Gefecht-Skripten.

Die Skripte stehen beim Spieler als lose Datei Data\\Scripts\\SkirmishScripts.scb, und lose Dateien gehen vor. Darum
entsteht aus ihr beim Bauen Data\\Scripts\\JudgementSkirmishScripts.scb; das Spiel nimmt diese Datei, wenn es sie gibt
(SidesList.cpp), und rechnet sie in die Prüfsumme für Mehrspieler ein (GlobalData.cpp).
"""
import copy
import re

import scb
from gla_forschung import KRAFT
from gla_infanterie import TRUPPE
from gla_luft import SPEZIAL, flugzeuge
from gla_panzer import PANZER

#          Vorsilbe, Spieler in den Skripten, Side in AIData.ini
SPIELER = (('', 'SkirmishGLA', 'GLA'), ('Demo_', 'SkirmishGLADemolitionGeneral', 'GLADemolitionGeneral'),
           ('Slth_', 'SkirmishGLAStealthGeneral', 'GLAStealthGeneral'), ('Chem_', 'SkirmishGLAToxinGeneral', 'GLAToxinGeneral'))
PLATZ = 'X:125.00 Y:565.00'   # neben der Basis, frei von allen anderen Einträgen; sonst sucht das Spiel selbst weiter
SCHMIEDE = 'X:170.00 Y:350.00'

# Vorlage (China), neuer Name, Welle, Einheiten, Skript beim Entstehen, Angriff oder None (= bewachen wie die Vorlage)
TRUPPS = (
    ('China N 2W Base Guards', 'N 2W Air Guards', '_GLA_2ND_WAVE_N', (('Jaeger', 2),), 'GLA Guard Base Outer', None),
    ('China H 4TH Wave Air B', 'N 3W Air Heli', '_GLA_3RD_WAVE_N', (('Heli', 2),), 'GLA Guard Base', 'GLA Attack Sequence Center'),
    ('China H 4TH Wave Air B', 'N 4W Air Bomber', '_GLA_4TH_WAVE_N', (('Bomber', 1), ('Jaeger', 1)), 'GLA Guard Base',
     'GLA Attack Sequence Flank'),
    ('China H 2W Guard Combat Zone', 'H 2W Air Combat Zone', '_GLA_2ND_WAVE_H', (('Heli', 2),), 'GLA Guard Combat Zone', None),
    ('China H 4TH Wave Air B', 'H 3W Air Center', '_GLA_3RD_WAVE_H', (('Bomber', 1), ('Jaeger', 2)), 'GLA Guard Base',
     'GLA Attack Sequence Center'),
    ('China H 4TH Wave Air B', 'H 4W Air Drones', '_GLA_4TH_WAVE_H', (('Drohne', 2),), 'GLA Guard Base', 'GLA Attack Sequence Back'),
    ('China H 4TH Wave Air B', 'H 5W Air Bomber', '_GLA_5TH_WAVE_H', (('Bomber', 2),), 'GLA Guard Base', 'GLA Attack Sequence Flank'),
    # 'Spezial' steht für das Flugzeug, das nur dieser General hat
    ('China H 4TH Wave Air B', 'N 4W Air Special', '_GLA_4TH_WAVE_N', (('Spezial', 1),), 'GLA Guard Base', 'GLA Attack Sequence Center'),
    ('China N 2W Base Guards', 'N 3W Air Quads', '_GLA_3RD_WAVE_N', (('Quadro', 2),), 'GLA Guard Base Outer', None),
    ('China N 2W Base Guards', 'H 2W Air Quads', '_GLA_2ND_WAVE_H', (('Quadro', 2),), 'GLA Guard Base Outer', None),
    ('China H 4TH Wave Air B', 'H 3W Air Special', '_GLA_3RD_WAVE_H', (('Spezial', 2),), 'GLA Guard Base', 'GLA Attack Sequence Flank'),
    ('China H 4TH Wave Air B', 'H 5W Air Special', '_GLA_5TH_WAVE_H', (('Spezial', 2),), 'GLA Guard Base', 'GLA Attack Sequence Back'),
    # Infanterie: Inf0 = Truppe, Inf1 = Spezialeinheit, Inf2 = Kommando des Generals (gla_infanterie.py)
    ('China H 4TH Wave Air B', 'N 2W Inf', '_GLA_2ND_WAVE_N', (('Inf0', 3),), 'GLA Guard Base', 'GLA Attack Sequence Center'),
    ('China H 4TH Wave Air B', 'N 3W Inf Special', '_GLA_3RD_WAVE_N', (('Inf0', 2), ('Inf1', 2)), 'GLA Guard Base', 'GLA Attack Sequence Flank'),
    ('China H 4TH Wave Air B', 'N 4W Inf Commando', '_GLA_4TH_WAVE_N', (('Inf2', 1), ('Inf0', 2)), 'GLA Guard Base', 'GLA Attack Sequence Center'),
    ('China H 4TH Wave Air B', 'H 1W Inf', '_GLA_1ST_WAVE_H', (('Inf0', 3),), 'GLA Guard Base', 'GLA Attack Sequence Center'),
    ('China H 4TH Wave Air B', 'H 2W Inf Special', '_GLA_2ND_WAVE_H', (('Inf0', 2), ('Inf1', 2)), 'GLA Guard Base', 'GLA Attack Sequence Flank'),
    ('China H 4TH Wave Air B', 'H 3W Inf Special', '_GLA_3RD_WAVE_H', (('Inf1', 3),), 'GLA Guard Base', 'GLA Attack Sequence Back'),
    ('China H 4TH Wave Air B', 'H 4W Inf Commando', '_GLA_4TH_WAVE_H', (('Inf2', 1), ('Inf0', 3)), 'GLA Guard Base', 'GLA Attack Sequence Center'),
    # Panzer: Pz0 klein, Pz1 Kampfpanzer, Pz2 Artillerie, Pz3 Radar, Pz4 Supereinheit (gla_panzer.py)
    ('China H 4TH Wave Air B', 'N 2W Tank', '_GLA_2ND_WAVE_N', (('Pz1', 1), ('Pz0', 1)), 'GLA Guard Base', 'GLA Attack Sequence Center'),
    ('China H 4TH Wave Air B', 'N 3W Tank', '_GLA_3RD_WAVE_N', (('Pz1', 2), ('Pz2', 1)), 'GLA Guard Base', 'GLA Attack Sequence Flank'),
    ('China H 4TH Wave Air B', 'N 4W Tank Super', '_GLA_4TH_WAVE_N', (('Pz4', 1),), 'GLA Guard Base', 'GLA Attack Sequence Center'),
    ('China H 4TH Wave Air B', 'H 2W Tank', '_GLA_2ND_WAVE_H', (('Pz1', 2), ('Pz0', 1)), 'GLA Guard Base', 'GLA Attack Sequence Center'),
    ('China H 4TH Wave Air B', 'H 3W Tank', '_GLA_3RD_WAVE_H', (('Pz1', 2), ('Pz2', 1), ('Pz3', 1)), 'GLA Guard Base', 'GLA Attack Sequence Flank'),
    ('China H 4TH Wave Air B', 'H 4W Tank Super', '_GLA_4TH_WAVE_H', (('Pz4', 1),), 'GLA Guard Base', 'GLA Attack Sequence Center'),
    ('China H 4TH Wave Air B', 'H 5W Tank', '_GLA_5TH_WAVE_H', (('Pz2', 2), ('Pz1', 1)), 'GLA Guard Base', 'GLA Attack Sequence Back'),
    ('China H 4TH Wave Air B', 'H 5W Inf Commando', '_GLA_5TH_WAVE_H', (('Inf2', 1), ('Inf1', 2)), 'GLA Guard Base', 'GLA Attack Sequence Flank'),
)


def name(v, e):
    if e.startswith('Inf'):
        return f'{v}JudgementGlaInf{TRUPPE[v][int(e[3])]}'
    if e.startswith('Pz'):
        return f'{v}JudgementGlaPz{PANZER[v][int(e[2])]}'
    return f'{v}JudgementGla{SPEZIAL[v] if e == "Spezial" else e}'


def aidata(text):
    for v, _, side in SPIELER:
        eintrag = ''.join(f'    Structure {v}JudgementGla{haus}\n      Location = {platz}\n      Rebuilds = 0\n      Angle = -45.00\n'
                   '      InitiallyBuilt = No\n      AutomaticallyBuild = No\n    END\n' for haus, platz in (('Flugplatz', PLATZ), ('Schmiede', SCHMIEDE)))
        text, n = re.subn(rf'(^[ \t]*SkirmishBuildList[ \t]+{side}[ \t]*\n.*?)(^[ \t]*END[ \t]*;[ \t]*SkirmishBuildList)',
                          lambda m: m.group(1) + eintrag + m.group(2), text, count=1, flags=re.S | re.M | re.I)
        if n != 1:
            raise SystemExit(f'AIData.ini: Bauliste {side} nicht gefunden')
    return text


def skripte(daten):
    tab, baum = scb.lies(daten)
    teile = {k[0]: k for k in baum}
    namen = [n for n, _ in teile['ScriptsPlayers'][2][1]]
    listen = dict(zip(namen, teile['PlayerScriptsList'][3]))
    trupps = teile['ScriptTeams'][2]

    def eins(treffer, was):
        treffer = list(treffer)
        if len(treffer) != 1:
            raise SystemExit(f'SkirmishScripts.scb: {was}: {len(treffer)} Treffer, erwartet einer')
        return treffer[0]

    def gruppe(spieler, name):
        return eins((k for k in listen[spieler][3] if k[0] == 'ScriptGroup' and k[2][0] == name), f'{spieler} {name}')

    def text_neu(knoten, tausch):
        """Ersetzt Texte in den Parametern aller Bedingungen und Aktionen."""
        if knoten[0] in ('Condition', 'ScriptAction', 'ScriptActionFalse'):
            knoten[2][2] = [p if p[0] == scb.COORD3D else (*p[:3], tausch.get(p[3], p[3])) for p in knoten[2][2]]
        for k in knoten[3]:
            text_neu(k, tausch)

    for spieler, liste in listen.items():   # jede KI soll die neuen Einheiten und Fabriken als solche erkennen
        for g in liste[3]:
            for s in (g[3] if g[0] == 'ScriptGroup' else [g]):
                if s[0] != 'Script' or not s[2][0].endswith('Define Object Lists'):
                    continue
                for art, dazu in (('Aircraft', [f'{v}JudgementGla{e}' for v, *_ in SPIELER for e in flugzeuge(v)]),
                                  ('Infantry', [f'{v}JudgementGlaInf{e}' for v, *_ in SPIELER for e in TRUPPE[v]]),
                                  ('Base Factories', [f'{v}JudgementGla{h}' for v, *_ in SPIELER for h in ('Flugplatz', 'Schmiede')]),
                                  ('Tanks', [f'{v}JudgementGlaPz{PANZER[v][i]}' for v, *_ in SPIELER for i in (0, 1, 4)]),
                                  ('Artillery', [f'{v}JudgementGlaPz{PANZER[v][2]}' for v, *_ in SPIELER]),
                                  ('Utility', [f'{v}JudgementGlaPz{PANZER[v][3]}' for v, *_ in SPIELER])):
                    i = max(i for i, k in enumerate(s[3]) if k[0] == 'ScriptAction' and k[2][1] == 'OBJECTLIST_ADDOBJECTTYPE'
                            and k[2][2][0][3] == art)
                    neu = []
                    for objekt in dazu:
                        k = copy.deepcopy(s[3][i])
                        k[2][2][1] = (*k[2][2][1][:3], objekt)
                        neu.append(k)
                    s[3][i + 1:i + 1] = neu

    for v, spieler, _ in SPIELER:
        for stufe, kurz in (('Normal', 'N'), ('Hard', 'H')):
            quelle = gruppe('SkirmishChina', f'China Base Building - {stufe}')
            for haus, neu in (('Flugplatz', 'Air Field'), ('Schmiede', 'Tank Forge')):
                s = copy.deepcopy(eins((k for k in quelle[3] if k[2][0] == f'China Air Field - {kurz}'), 'China Air Field'))
                s[2][0] = f'GLA {neu} - {kurz}'
                text_neu(s, {'ChinaSupplyCenter': f'{v}GLAArmsDealer', 'ChinaAirfield': f'{v}JudgementGla{haus}'})
                gruppe(spieler, f'GLA Base Building - {stufe}')[3].append(s)
        #  die neuen Angriffe aus der Forschung: abgeschaut vom Rebellen-Hinterhalt
        kraft = gruppe(spieler, 'GLA Generals Powers')[3]
        for k in ('Moerser', *(k for k, w in KRAFT.items() if w[7] == v)):
            for teil in ('AI', 'Fire'):
                s = copy.deepcopy(eins((x for x in kraft if x[2][0] == f'GLA Ambush {teil}'), 'GLA Ambush'))
                s[2][0] = f'GLA {k} {teil}'
                text_neu(s, {'SuperweaponRebelAmbush': f'SuperweaponJudgement{k}', 'GLA Ambush AI': f'GLA {k} AI', 'GLA Ambush Fire': f'GLA {k} Fire'})
                kraft.append(s)
        for vorlage, trupp, welle, einheiten, start, angriff in TRUPPS:
            d = eins((D for D in trupps if any(k == 'teamName' and w == vorlage for k, _, w in D)), vorlage)
            werte = {k: (t, w) for k, t, w in d}
            werte['teamName'] = (3, f'{spieler[8:]} {trupp}')
            werte['teamOwner'] = (3, spieler)
            werte['teamProductionCondition'] = (3, welle)
            werte['teamOnCreateScript'] = (3, start)
            for i, (e, anzahl) in enumerate(einheiten, 1):
                werte[f'teamUnitType{i}'] = (3, name(v, e))
                werte[f'teamUnitMaxCount{i}'] = (1, anzahl)
                werte[f'teamUnitMinCount{i}'] = (1, anzahl)
            for k, (t, w) in list(werte.items()):
                if k.startswith('teamGenericScriptHook') and w:
                    werte[k] = (t, angriff if angriff else w.replace('China ', 'GLA '))
            trupps.append([(k, t, w) for k, (t, w) in werte.items()])
    pruefe(listen, trupps)
    return scb.schreibe(tab, baum)


def pruefe(listen, trupps):
    """Jeder neue Trupp muss Skripte nennen, die sein Spieler auch hat."""
    for d in trupps:
        w = {k: x for k, _, x in d}
        if 'JudgementGla' not in w.get('teamUnitType1', ''):
            continue
        da = {s[2][0] for g in listen[w['teamOwner']][3] for s in (g[3] if g[0] == 'ScriptGroup' else [g])}
        for k, x in w.items():
            if x and isinstance(x, str) and (k.endswith('Script') or k == 'teamProductionCondition' or 'ScriptHook' in k):
                if x not in da:
                    raise SystemExit(f"{w['teamName']}: Skript {x} fehlt bei {w['teamOwner']}")
