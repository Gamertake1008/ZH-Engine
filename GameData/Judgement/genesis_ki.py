"""Computergegner für Genesis. Verfahren und Vorlage wie bei Mercer (mercer_ki.py): die Regeln der USA, aber Genesis' Gebäude, Tiere und Fähigkeiten.

mercer_ki.py wird dafür ein zweites Mal geladen und bekommt andere Tabellen; Mercers eigener Computergegner bleibt, wie er ist.
"""
import copy
import importlib.util
import os
import re

_v = importlib.util.spec_from_file_location('genesis_ki_basis', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mercer_ki.py'))
m = importlib.util.module_from_spec(_v)
_v.loader.exec_module(m)

N = m.N = 'JudgementGenesis'
SEITE = m.SEITE = 'Genesis'
m.SPIELER = 'Skirmish' + SEITE
m.BAUTEN = {
    'AmericaCommandCenter': 'Hauptlabor', 'AmericaPowerPlant': 'Bioreaktor', 'AmericaBarracks': 'Wachhaus', 'AmericaSupplyCenter': 'Futterlager', 'AmericaWarFactory': 'Brutstation',
    'AmericaAirfield': 'Voliere', 'AmericaStrategyCenter': 'Umbauhalle', 'AmericaPatriotBattery': 'Wachturm', 'AmericaFireBase': 'Kettenbestie',
    'AmericaSupplyDropZone': 'Futterlager', 'AmericaParticleCannonUplink': 'Urschacht',
}
m.TRUPPE = {
    'AmericaVehicleDozer': 'Packtier', 'AmericaVehicleChinook': 'Packtier', 'AmericaInfantryRanger': 'Waerter', 'AmericaInfantryMissileDefender': 'Betaeuber',
    'AmericaInfantryPathfinder': 'Waerter', 'AmericaInfantryColonelBurton': 'Reisser', 'AmericaVehicleHumvee': 'Reisser', 'AmericaVehicleSentryDrone': 'Reisser',
    'AmericaTankCrusader': 'Rammhorn', 'AmericaTankPaladin': 'Bollwerk', 'AmericaTankAvenger': 'Stachelwerfer', 'AmericaTankMicrowave': 'Saeurespucker', 'AmericaVehicleMedic': 'Reisser',
    'AmericaVehicleTomahawk': 'Saeurespucker', 'AmericaVehicleComanche': 'Sturmschwinge', 'AmericaJetRaptor': 'Sturmschwinge', 'AmericaJetStealthFighter': 'Sturmschwinge', 'AmericaJetAurora': 'Sturmschwinge',
}
m.KRAEFTE = {'SuperweaponParticleUplinkCannon': N + 'Ausbruch'}
m.GARNISON = (('Betaeuber', 1),)
m.TRUPPS = {
    'USA Alert Invasion Tanks': (('Stachelwerfer', 1), ('Reisser', 2)),
    'USA Alert Invasion Light Vehicles': (('Betaeuber', 1), ('Reisser', 3)),
    'USA Alert Invasion Infantry': (('Reisser', 3),),
    'USA E 1ST Wave': (('Waerter', 3),),
    'USA E 2ND Wave Crusader': (('Stachelwerfer', 1),),
    'USA E 2ND Wave Humvee': (('Reisser', 3),),
    'USA E 3RD Wave Humvee': (('Reisser', 3), ('Betaeuber', 1)),
    'USA E 3RD Wave MissleDef': (('Betaeuber', 2), ('Waerter', 1)),
    'USA E 3RD Wave Crusaders': (('Stachelwerfer', 1), ('Saeurespucker', 1)),
    'USA N Guard Combat Zone': (('Reisser', 3),),
    'USA N 1ST Wave Rangers': (('Waerter', 3), ('Betaeuber', 1)),
    'USA N 1ST Wave Humvees': (('Reisser', 4), ('Betaeuber', 1)),
    'USA N 2ND Wave Fast Attack': (('Stachelwerfer', 1), ('Reisser', 4), ('Betaeuber', 1)),
    'USA N 2ND Wave Tanks': (('Rammhorn', 2), ('Betaeuber', 2)),
    'USA N 3RD Wave Fast Attack': (('Rammhorn', 1), ('Stachelwerfer', 1), ('Reisser', 4)),
    'USA N 3RD Wave Tanks': (('Bollwerk', 2), ('Rammhorn', 1), ('Stachelwerfer', 1)),
    'USA N 3RD Wave Artillery': (('Saeurespucker', 2), ('Bollwerk', 1)),
    'USA N 4TH Wave Fast Attack': (('Rammhorn', 2), ('Stachelwerfer', 1), ('Reisser', 4)),
    'USA N 4TH Wave Tanks': (('Hochwacht', 1), ('Bollwerk', 2), ('Stachelwerfer', 1)),
    'USA N 4TH Wave Artillery': (('Saeurespucker', 2), ('Bollwerk', 1), ('Rammhorn', 1)),
    'USA H 1ST Wave Rush': (('Betaeuber', 2), ('Waerter', 4)),
    'USA H 1ST Wave Supply Hunters': (('Reisser', 4),),
    'USA H 1W Guard Combat Zone': (('Reisser', 3),),
    'USA H 2ND Wave Fast Attack': (('Stachelwerfer', 1), ('Betaeuber', 2), ('Reisser', 4)),
    'USA H 2ND Wave Tanks': (('Rammhorn', 3), ('Betaeuber', 1)),
    'USA H 3RD Wave Tanks F': (('Bollwerk', 2), ('Rammhorn', 1), ('Stachelwerfer', 1)),
    'USA H 3RD Wave Tanks C': (('Rammhorn', 2), ('Saeurespucker', 1), ('Stachelwerfer', 1)),
    'USA H 4TH Wave Tanks F': (('Bollwerk', 2), ('Hochwacht', 1), ('Stachelwerfer', 1), ('Betaeuber', 1)),
    'USA H 4TH Wave Tanks B': (('Rammhorn', 3), ('Stachelwerfer', 1), ('Reisser', 4)),
    'USA H 4TH Wave Artillery F': (('Saeurespucker', 2), ('Bollwerk', 1)),
    'USA H 4TH Wave Artillery B': (('Saeurespucker', 2), ('Rammhorn', 1)),
    'USA H 4TH Wave Burton': (('Reisser', 6),),
    'USA H 5TH Wave Tanks F': (('Hochwacht', 1), ('Bollwerk', 3), ('Stachelwerfer', 1), ('Saeurespucker', 1)),
    'USA H 5TH Wave Tanks B': (('Rammhorn', 4), ('Stachelwerfer', 1), ('Reisser', 4)),
    'USA H 5TH Wave Tanks C': (('Tyrann', 1), ('Stachelwerfer', 1), ('Reisser', 4)),
    'USA H 5TH Wave Artillery C': (('Saeurespucker', 3), ('Bollwerk', 1)),
    'USA H 5TH Wave Burton': (('Reisser', 8),),
    'USA CT - Air 1': (('Stachelwerfer', 1),),
    'USA CT - Air 2': (('Stachelwerfer', 1), ('Betaeuber', 1)),
    'USA CT - Infantry 1': (('Reisser', 4), ('Waerter', 1)),
    'USA CT - Infantry 2': (('Reisser', 4),),
    'USA CT - Tank 1': (('Betaeuber', 3),),
    'USA CT - Tank 2': (('Rammhorn', 1), ('Betaeuber', 2)),
    'USA CT - Tank 3': (('Rammhorn', 2), ('Stachelwerfer', 1)),
    'USA CT - Base Def 1': (('Bollwerk', 2), ('Saeurespucker', 1)),
    'USA CT - Base Def 2': (('Saeurespucker', 2),),
    # Flugtrupps halb so groß wie bei den USA, denn die Sturmschwinge muss zum Nachladen nicht zurück
    'USA N 2W Comanche Guards': (('Sturmschwinge', 1),),
    'USA N 3W Comanche Guards': (('Sturmschwinge', 1),),
    'USA N 4W Comanche Guards': (('Sturmschwinge', 1),),
    'USA H 2W Comanche Guards': (('Sturmschwinge', 1),),
    'USA H 3W Comanche Guards': (('Sturmschwinge', 1),),
    'USA H 4W Comanche Guards': (('Sturmschwinge', 1),),
    'USA H 2W Guard Combat Zone': (('Sturmschwinge', 1),),
    'USA H 3W Guard Combat Zone': (('Sturmschwinge', 1),),
    'USA H 4W Guard Combat Zone': (('Sturmschwinge', 1),),
    'USA H 3RD Wave Air': (('Sturmschwinge', 1),),
    'USA H 4TH Wave Air B': (('Sturmschwinge', 1),),
    'USA H 5TH Wave Auroras': (('Sturmschwinge', 2),),
    'USA Air Defender 1': (('Stachelwerfer', 1), ('Betaeuber', 1)),
    'USA Air Defender 2': (('Stachelwerfer', 2),),
    'USA Stealth Defender 1': (('Reisser', 2),),
}
m.OHNE_TRUPP = 'USA H Fire Base Units', 'USA Hard Base Expander'
# Abwurfplätze, Schlachtpläne und die Fähigkeiten der USA gibt es hier nicht
m.OHNE_SKRIPT = ('USA Spectre ', 'USA A10 ', 'USA Spy Drone ', 'USA Fuel Air Bomb ', 'USA Para ', 'USA Sat Scan', 'USA Build - Fill Fire Base', 'USA Supply Drop', 'USA Use Battle Plans', 'USA Upgrade to TOW', 'USA Upgrade Supply Lines',
                 'USA Upgrade Chemical Suit', 'USA Upgrade Laser Guided Missiles', 'USA Upgrade Bunker Busters', 'USA Upgrade MOAB', 'USA Upgrade Sentry Drone Gun', 'USA Upgrade Advanced Training')
m.OHNE_AKTION = re.compile(r'Upgrade_?America(?!CompositeArmor)|Command_ConstructAmerica|FlagBang|SwitchToMachineGun|LaserGuidedMissiles|TimedDemoCharge|^USA Supply Drop')
m.DAZU = {'Tanks': ('Tyrann', 'Hochwacht'), 'Base Factories': ('Grossgehege',), 'Base Defenses': ('Kettenbestie',), 'Base Buildings': ('Grossgehege',)}
m.FAEHIGKEITEN = {'ANGRIFF': ('Schwarm', 'Rudelruf'), 'IMMER': ('Wachstumsschub',)}
FORSCHUNG = 'Panzerplatten', 'Stahlkrallen', 'Schnellwuchs'
PUNKTE = ('Wachstumsschub', 'Rudelruf', 'Schwarm', 'Tyrann', 'Abrichtung'), ('Abrichtung', 'Schwarm', 'Rudelruf', 'Tyrann', 'Wachstumsschub')


def aidata(text):
    """Seite und Bauliste. Die zweite Waffenfabrik ist das Großgehege, Abwurfplätze entfallen."""
    t = re.search(r'^[ \t]*SkirmishBuildList[ \t]+America[ \t]*\n.*?^[ \t]*END[ \t]*;[ \t]*SkirmishBuildList[^\n]*\n', text, re.S | re.M | re.I)
    if not t:
        m.fehler('Bauliste der USA fehlt')
    liste = re.sub(r';[^\n]*', '', re.sub(r'^([ \t]*SkirmishBuildList[ \t]+)America\b', rf'\g<1>{SEITE}', t.group(0), count=1, flags=re.M))
    zahl = {}

    def haus(b):
        alt = b.group(2)
        zahl[alt] = zahl.get(alt, 0) + 1
        if alt == 'AmericaSupplyDropZone':
            return ''
        return b.group(0).replace(alt, N + ('Grossgehege' if (alt, zahl[alt]) == ('AmericaWarFactory', 2) else m.BAUTEN[alt]), 1)
    liste = re.sub(r'^([ \t]*Structure[ \t]+)(\S+).*?^[ \t]*END[ \t]*\n', haus, liste, flags=re.S | re.M | re.I)
    if zahl.get('AmericaWarFactory') != 2 or zahl.get('AmericaSupplyDropZone') != 4 or 'America' in liste:
        m.fehler(f'Bauliste anders als erwartet: {zahl}')
    info = (f'  SideInfo {SEITE}\n    ResourceGatherersEasy = 2\n    ResourceGatherersNormal = 2\n    ResourceGatherersHard = 2\n    BaseDefenseStructure1 = {N}Kettenbestie\n'
            + ''.join(f'    SkillSet{i}\n' + ''.join(f'      Science = SCIENCE_{N}{p}\n' for p in punkte) + '    End\n' for i, punkte in enumerate(PUNKTE, 1)) + '  End\n\n')
    i = re.search(r'^[ \t]*SideInfo[ \t]+America[ \t]*(?:;[^\n]*)?\n', text, re.M).start()
    return text[:i] + info + text[i:t.end()] + '\n' + liste + text[t.end():]


# Was ein Gebäude voraussetzt, soweit es bei den USA anders ist: Ein Bau ohne Voraussetzung hält die ganze Bauliste auf. Das Wachhaus braucht wie jede Kaserne nichts,
# sonst steht der Computergegner bei einem Frühangriff ohne Soldaten da und baut nie wieder.
BRAUCHT = {'Futterlager': 'Bioreaktor', 'Brutstation': 'Futterlager', 'Voliere': 'Futterlager', 'Grossgehege': 'Brutstation', 'Umbauhalle': 'Brutstation',
           'Wachturm': 'Wachhaus', 'Kettenbestie': 'Wachhaus', 'Urschacht': 'Umbauhalle'}


def voraussetzungen(alle):
    muster = next(k for k in m.aktionen(alle['USA Barracks - N']) if k[2][1] == 'BUILT_BY_PLAYER')
    for name, s in alle.items():
        noetig = set()
        for k in s[3]:
            if k[0] == 'ScriptAction' and 'BUILD' in k[2][1]:
                noetig |= {BRAUCHT[b] for p in k[2][2] if p[0] != m.scb.COORD3D and isinstance(p[3], str) for b in (p[3].removeprefix(N),) if p[3].startswith(N) and b in BRAUCHT}
                if 'BASE_DEFENSE' in k[2][1]:
                    noetig.add('Wachhaus')
        oder = [k for k in s[3] if k[0] == 'OrCondition']
        if noetig and not oder:
            m.fehler(f'{name}: keine Bedingung')
        for o in oder:
            da = {p[3] for k in o[3] if k[2][1] == 'BUILT_BY_PLAYER' for p in k[2][2] if p[0] != m.scb.COORD3D}
            for b in sorted(noetig):
                if N + b not in da:
                    k = copy.deepcopy(muster)
                    k[2][2] = [(*p[:3], N + b) if p[0] != m.scb.COORD3D and p[3] == N + 'Bioreaktor' else p for p in k[2][2]]
                    o[3].append(k)


def gehege(liste, alle):
    """Zweite Waffenfabrik = Großgehege, auf Leicht und Mittel mit eigenem Skript. Dazu die drei Forschungen der Umbauhalle."""
    for name in ('USA War Factory 2 - H', 'USA High Money War Factory 2 - H'):
        m.baut(alle[name], N + 'Brutstation', N + 'Grossgehege')
    gruppen = {g[2][0]: g for g in liste[3] if g[0] == 'ScriptGroup'}
    for kurz, stufe, an in (('N', 'Normal', [0, 1, 0]), ('E', 'Easy', [1, 0, 0])):
        s = copy.deepcopy(alle['USA War Factory 2 - H'])
        s[2][0], s[2][6:9] = f'USA Great Pen - {kurz}', an
        gruppen[f'USA Base Building - {stufe}'][3].append(s)
        alle[s[2][0]] = s
    # Die USA bekommen zu jedem Außenlager 4000 $ geschenkt. Lager und Turm von Genesis kosten zusammen nur 2500 $, der Rest ginge ins Heer.
    for name, warten in (('USA Base Expand Start - N', 600), ('USA Base Expand Start - H', 240)):
        for k in m.aktionen(alle[name]):
            for i, p in enumerate(k[2][2]):
                if k[2][1] == 'PLAYER_GIVE_MONEY' and p[1] == 4000:
                    k[2][2][i] = (p[0], 2000, *p[2:])
                if k[2][1] == 'SET_MILLISECOND_TIMER' and p[2]:
                    k[2][2][i] = (*p[:2], float(warten), *p[3:])
    vorbild = alle.pop('USA Upgrade Composite Armor')
    gruppe = next(g for g in gruppen.values() if vorbild in g[3])
    gruppe[3].remove(vorbild)
    for f in FORSCHUNG:
        s = copy.deepcopy(vorbild)
        s[2][0] = f'USA Genesis {f}'
        n = 0
        for k in m.aktionen(s):
            for i, p in enumerate(k[2][2]):
                if p[0] != m.scb.COORD3D and p[3] == 'Upgrade_AmericaCompositeArmor':
                    k[2][2][i] = (*p[:3], f'Upgrade_{N}{f}')
                    n += 1
        if not n:
            m.fehler('Forschung ohne Vorbild')
        gruppe[3].append(s)
        alle[s[2][0]] = s
    voraussetzungen(alle)


m.werft_und_kuppel = gehege
m.schilde = lambda alle, trupps: None
skripte = m.skripte
