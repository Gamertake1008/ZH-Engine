"""Computergegner für Mercer: Bauliste und Generalspunkte in AIData.ini, Skripte und Trupps in den Gefecht-Skripten.

Alles entsteht aus dem Computergegner der USA: dieselben Regeln (wann er baut, angreift, verteidigt), aber Mercers Gebäude, Einheiten und Fähigkeiten.
Die Karten kennen nur die zwölf Generäle des Originals; die fehlende Seite ergänzt das Spiel selbst (SidesList.cpp), sobald es ihre Skripte gibt.
"""
import copy
import re

import scb

N = 'JudgementMercer'
SEITE = 'AmericaMercerGeneral'
SPIELER = 'Skirmish' + SEITE
VORLAGE = 'SkirmishAmerica'

BAUTEN = {
    'AmericaCommandCenter': 'Zentrale', 'AmericaPowerPlant': 'Reaktor', 'AmericaBarracks': 'Kaserne', 'AmericaSupplyCenter': 'Nachschub', 'AmericaWarFactory': 'Waffenfabrik',
    'AmericaAirfield': 'Flugplatz', 'AmericaStrategyCenter': 'Strategiezentrum', 'AmericaPatriotBattery': 'RailgunTurm', 'AmericaFireBase': 'PhalanxTurm',
    'AmericaSupplyDropZone': 'Serverfarm', 'AmericaParticleCannonUplink': 'Kuppelgenerator',
}
TRUPPE = {
    'AmericaVehicleDozer': 'Bulldozer', 'AmericaVehicleChinook': 'Transporter', 'AmericaInfantryRanger': 'Cyborg', 'AmericaInfantryMissileDefender': 'Titan',
    'AmericaInfantryPathfinder': 'Ghost', 'AmericaInfantryColonelBurton': 'Ghost', 'AmericaVehicleHumvee': 'Phantom', 'AmericaVehicleSentryDrone': 'Phantom',
    'AmericaTankCrusader': 'Vanguard', 'AmericaTankPaladin': 'Vanguard', 'AmericaTankAvenger': 'Laserfahrzeug', 'AmericaTankMicrowave': 'Naniten', 'AmericaVehicleMedic': 'Naniten',
    'AmericaVehicleTomahawk': 'Artillerie', 'AmericaVehicleComanche': 'Hornisse', 'AmericaJetRaptor': 'Raptor', 'AmericaJetStealthFighter': 'Raptor', 'AmericaJetAurora': 'Bomber',
}
KRAEFTE = {'SuperweaponParticleUplinkCannon': 'JudgementAegisDome', 'SuperweaponDaisyCutter': 'JudgementOverlordVirus', 'SuperweaponParadropAmerica': 'JudgementExosuitAbwurf',
           'SpecialPowerSpySatellite': 'JudgementSystemScan'}
# Trupps, die Mercers eigene Einheiten zeigen (sonst gilt TRUPPE). Der Preis bleibt in der Nähe des Vorbilds, weil auch dieser Computergegner sparen muss.
TRUPPS = {
    'USA Alert Invasion Tanks': (('Vanguard', 1),),
    'USA Alert Invasion Light Vehicles': (('Vanguard', 1),),
    'USA E 2ND Wave Crusader': (('Vanguard', 1),),
    'USA E 3RD Wave MissleDef': (('Titan', 1), ('Cyborg', 1)),
    'USA N 1ST Wave Humvees': (('Phantom', 1), ('Vanguard', 1)),
    'USA N Guard Combat Zone': (('Phantom', 1), ('Cyborg', 2)),
    'USA N 2ND Wave Fast Attack': (('Vanguard', 2), ('Cyborg', 2)),
    'USA N 2ND Wave Tanks': (('Vanguard', 2), ('Laserfahrzeug', 1)),
    'USA N 3RD Wave Fast Attack': (('Vanguard', 2), ('Cyborg', 3), ('Traeger', 1)),
    'USA N 3RD Wave Tanks': (('Vanguard', 3), ('Laserfahrzeug', 1), ('Naniten', 1)),
    'USA N 3RD Wave Artillery': (('Artillerie', 1), ('Vanguard', 2)),
    'USA N 4TH Wave Fast Attack': (('Vanguard', 2), ('Fressdrohne', 1), ('Cyborg', 3)),
    'USA N 4TH Wave Tanks': (('Atlas', 1), ('Vanguard', 2), ('Zenit', 1)),
    'USA N 4TH Wave Artillery': (('Artillerie', 1), ('Goliath', 1), ('Vanguard', 1)),
    'USA H 1ST Wave Rush': (('Cyborg', 1), ('Vanguard', 2)),
    'USA H 1ST Wave Supply Hunters': (('Vanguard', 1), ('Phantom', 1)),
    'USA H 2ND Wave Fast Attack': (('Vanguard', 3), ('Cyborg', 2)),
    'USA H 2ND Wave Tanks': (('Vanguard', 3), ('Laserfahrzeug', 1)),
    'USA H 3RD Wave Tanks F': (('Vanguard', 3), ('Laserfahrzeug', 1), ('Naniten', 1)),
    'USA H 3RD Wave Tanks C': (('Vanguard', 3), ('Laserfahrzeug', 1)),
    'USA H 4TH Wave Tanks F': (('Atlas', 2), ('Zenit', 1)),
    'USA H 4TH Wave Tanks B': (('Goliath', 1), ('Vanguard', 1), ('Fressdrohne', 2), ('Naniten', 1)),
    'USA H 4TH Wave Artillery F': (('Artillerie', 1), ('Hagel', 1), ('Vanguard', 1), ('Laserfahrzeug', 1)),
    'USA H 4TH Wave Burton': (('Ghost', 1), ('Cyborg', 3)),
    'USA H 5TH Wave Tanks F': (('Goliath', 2), ('Zenit', 1), ('Naniten', 1)),
    'USA H 5TH Wave Tanks B': (('Atlas', 1), ('Vanguard', 3), ('Laserfahrzeug', 1), ('Zenit', 1)),
    'USA H 5TH Wave Tanks C': (('SuperMech', 1), ('Naniten', 2)),
    'USA H 5TH Wave Artillery C': (('Sonne', 1), ('Vanguard', 1)),
    'USA H 5TH Wave Burton': (('Ghost', 1), ('Zecke', 3)),
    'USA H 5TH Wave Auroras': (('Bomber', 2), ('Abfangjaeger', 2)),
    'USA CT - Air 1': (('Laserfahrzeug', 1),),
    'USA CT - Air 2': (('Zenit', 1),),
    'USA CT - Infantry 1': (('Phantom', 1), ('Cyborg', 3)),
    'USA CT - Tank 1': (('Vanguard', 2),),
    'USA CT - Tank 2': (('Vanguard', 2), ('Titan', 1)),
    'USA CT - Tank 3': (('Vanguard', 2), ('Laserfahrzeug', 1)),
    'USA CT - Base Def 2': (('Artillerie', 1), ('Vanguard', 1)),
    'USA Air Defender 1': (('Laserfahrzeug', 1), ('Zenit', 1)),
    'USA Air Defender 2': (('Zenit', 1), ('Abfangjaeger', 1)),
    'USA Stealth Defender 1': (('Ghost', 1),),
}
GARNISON = (('Titan', 1),)
OHNE_TRUPP = 'USA H Fire Base Units', 'USA Hard Base Expander'        # in Mercers Türme geht keine Infanterie; dem Ausbau-Trupp fehlen schon im Original die Skripte
# Skripte ohne Gegenstück: Mercer hat weder diese Fähigkeiten noch diese Forschungen
OHNE_SKRIPT = ('USA Spectre ', 'USA A10 ', 'USA Spy Drone ', 'USA Build - Fill Fire Base', 'USA Upgrade to TOW', 'USA Upgrade Supply Lines', 'USA Upgrade Chemical Suit',
               'USA Upgrade Laser Guided Missiles', 'USA Upgrade Bunker Busters', 'USA Upgrade MOAB', 'USA Upgrade Composite Armor', 'USA Upgrade Sentry Drone Gun', 'USA Upgrade Advanced Training')
OHNE_AKTION = re.compile(r'Upgrade_America(?!AdvancedControlRods)|Command_ConstructAmerica|FlagBang|SwitchToMachineGun|LaserGuidedMissiles|TimedDemoCharge')
# Listen, an denen alle Computergegner Mercers Einheiten erkennen. Was ein Vorbild hat, kommt von selbst dazu.
DAZU = {'Tanks': ('Atlas', 'Goliath', 'Zenit', 'SuperMech', 'Phantom', 'Fressdrohne', 'Traeger'), 'Artillery': ('Sonne', 'Hagel'), 'Aircraft': ('Abfangjaeger',), 'Infantry': ('Ghost', 'Zecke'),
        'Base Factories': ('Schwerfabrik',), 'Base Defenses': ('PhalanxTurm',), 'Base Buildings': ('Schwerfabrik', 'Schildkuppel')}
PUNKTE = ('SchildKondensatoren', 'SystemScan', 'ExosuitAbwurf', 'OverlordVirus', 'Schildverstaerkung', 'SuperMech'), \
         ('SchildKondensatoren', 'ExosuitAbwurf', 'SystemScan', 'SuperMech', 'OverlordVirus', 'Schildverstaerkung')
SCHILD = 'Command_JudgementMercerSchild'


def fehler(text):
    raise SystemExit(f'mercer_ki: {text}')


def aidata(text):
    """Seite und Bauliste. Die zweite Waffenfabrik ist die Titanwerft, der vierte Abwurfplatz die Schildkuppel."""
    m = re.search(r'^[ \t]*SkirmishBuildList[ \t]+America[ \t]*\n.*?^[ \t]*END[ \t]*;[ \t]*SkirmishBuildList[^\n]*\n', text, re.S | re.M | re.I)
    if not m:
        fehler('Bauliste der USA fehlt')
    liste = re.sub(r'^([ \t]*SkirmishBuildList[ \t]+)America\b', rf'\g<1>{SEITE}', m.group(0), count=1, flags=re.M)
    liste = re.sub(r';[^\n]*', '', liste)
    zahl = {}

    def haus(t):
        alt = t.group(2)
        if alt not in BAUTEN:
            fehler(f'Bauliste: {alt} hat kein Gegenstück')
        zahl[alt] = zahl.get(alt, 0) + 1
        neu = {('AmericaWarFactory', 2): 'Schwerfabrik', ('AmericaSupplyDropZone', 4): 'Schildkuppel'}.get((alt, zahl[alt]), BAUTEN[alt])
        return t.group(1) + N + neu
    liste = re.sub(r'^([ \t]*Structure[ \t]+)(\S+)', haus, liste, flags=re.M)
    if zahl.get('AmericaWarFactory', 0) < 2 or zahl.get('AmericaSupplyDropZone', 0) < 4:
        fehler('Bauliste: Titanwerft oder Schildkuppel ohne Platz')
    info = (f'  SideInfo {SEITE}\n    ResourceGatherersEasy = 2\n    ResourceGatherersNormal = 2\n    ResourceGatherersHard = 2\n    BaseDefenseStructure1 = {N}RailgunTurm\n'
            + ''.join(f'    SkillSet{i}\n' + ''.join(f'      Science = SCIENCE_Judgement{p}\n' for p in punkte) + '    End\n' for i, punkte in enumerate(PUNKTE, 1)) + '  End\n\n')
    i = re.search(r'^[ \t]*SideInfo[ \t]+America[ \t]*(?:;[^\n]*)?\n', text, re.M).start()
    return text[:i] + info + text[i:m.end()] + '\n' + liste + text[m.end():]


def tausch():
    t = {alt: N + neu for alt, neu in {**BAUTEN, **TRUPPE}.items()}
    return {**t, **KRAEFTE, 'team' + VORLAGE: 'team' + SPIELER}


def aktionen(knoten):
    """Alle Bedingungen und Aktionen unter einem Knoten."""
    if knoten[0] in ('Condition', 'ScriptAction', 'ScriptActionFalse'):
        yield knoten
    for k in knoten[3]:
        yield from aktionen(k)


def skripte(daten):
    tab, baum = scb.lies(daten)
    teile = {k[0]: k for k in baum}
    spieler = teile['ScriptsPlayers'][2]
    namen = [n for n, _ in spieler[1]]
    listen = teile['PlayerScriptsList'][3]
    trupps = teile['ScriptTeams'][2]
    t = tausch()
    objekte(listen, t)

    liste = copy.deepcopy(listen[namen.index(VORLAGE)])
    for g in [liste, *(g for g in liste[3] if g[0] == 'ScriptGroup')]:
        g[3] = [s for s in g[3] if s[0] != 'Script' or not s[2][0].startswith(OHNE_SKRIPT)]
        for s in g[3]:
            if s[0] == 'Script':
                s[3] = [k for k in s[3] if k[0] == 'OrCondition' or not any(isinstance(p[3], str) and OHNE_AKTION.search(p[3]) for p in k[2][2] if p[0] != scb.COORD3D)]
                if not s[2][0].endswith('Define Object Lists'):
                    for k in aktionen(s):
                        k[2][2] = [p if p[0] == scb.COORD3D else (*p[:3], t.get(p[3], p[3])) for p in k[2][2]]
    alle = {s[2][0]: s for g in liste[3] for s in (g[3] if g[0] == 'ScriptGroup' else [g])}

    werft_und_kuppel(liste, alle)
    faehigkeiten(liste, alle, {s[2][0]: s for g in listen[namen.index(VORLAGE)][3] for s in (g[3] if g[0] == 'ScriptGroup' else [g])})
    neue = neue_trupps(trupps)
    schilde(alle, neue)
    pruefe(alle, neue)
    trupps += neue
    # vor den Zivilisten, die im Original ganz hinten stehen
    i = namen.index('PlyrCivilian')
    spieler[1].insert(i, (SPIELER, copy.deepcopy(spieler[1][namen.index(VORLAGE)][1])))
    listen.insert(i, liste)
    if len(listen) != len(spieler[1]) or len(listen) > 32:
        fehler(f'{len(listen)} Spieler in den Skripten, das Spiel liest höchstens 32 (MAX_SKIRMISH_SIDES)')
    return scb.schreibe(tab, baum)


def objekte(listen, t):
    """Jeder Computergegner ordnet Mercers Einheiten richtig ein (Panzer, Flugzeuge, Fabriken ...)."""
    for liste in listen:
        for g in liste[3]:
            for s in (g[3] if g[0] == 'ScriptGroup' else [g]):
                if s[0] != 'Script' or not s[2][0].endswith('Define Object Lists'):
                    continue
                arten = {}
                for i, k in enumerate(s[3]):
                    if k[0] == 'ScriptAction' and k[2][1] == 'OBJECTLIST_ADDOBJECTTYPE':
                        art, objekt = k[2][2][0][3], k[2][2][1][3]
                        arten.setdefault(art, [i, []])[0] = i
                        if objekt in t and t[objekt] not in arten[art][1]:
                            arten[art][1].append(t[objekt])
                for art, (i, dazu) in sorted(arten.items(), key=lambda x: -x[1][0]):
                    dazu += [N + e for e in DAZU.get(art, ()) if N + e not in dazu]
                    neu = []
                    for objekt in dazu:
                        k = copy.deepcopy(s[3][i])
                        k[2][2][1] = (*k[2][2][1][:3], objekt)
                        neu.append(k)
                    s[3][i + 1:i + 1] = neu


def baut(skript, alt, neu):
    n = 0
    for k in skript[3]:
        if k[0] == 'ScriptAction' and k[2][1].startswith('SKIRMISH_BUILD_') and k[2][2] and k[2][2][0][3] == alt:
            k[2][2][0] = (*k[2][2][0][:3], neu)
            n += 1
    if n != 1:
        fehler(f'{skript[2][0]}: {alt} wird {n}-mal gebaut, erwartet einmal')


def werft_und_kuppel(liste, alle):
    """Zweite Waffenfabrik = Titanwerft, vierte Serverfarm = Schildkuppel. Auf Mittel kennt das Vorbild beides nicht, dort kommen zwei Skripte dazu."""
    for name in ('USA War Factory 2 - H', 'USA High Money War Factory 2 - H'):
        baut(alle[name], N + 'Waffenfabrik', N + 'Schwerfabrik')
    baut(alle['USA Supply Drop 4 - H'], N + 'Serverfarm', N + 'Schildkuppel')
    alle['USA Supply Drop 4 - H'][3][0] = copy.deepcopy(alle['USA Supply Drop 2 - H'][3][0])       # nach der ersten Serverfarm, nicht nach der dritten
    gruppe = next(g for g in liste[3] if g[0] == 'ScriptGroup' and g[2][0] == 'USA Base Building - Normal')
    for quelle, name in (('USA War Factory 2 - H', 'USA Titan Works - N'), ('USA Supply Drop 4 - H', 'USA Shield Dome - N')):
        s = copy.deepcopy(alle[quelle])
        s[2][0] = name
        s[2][6:9] = [0, 1, 0]
        gruppe[3].append(s)
        alle[name] = s
    # Die Aegis-Kuppel ist zum Schutz da: gezündet wird sie, wenn der Gegner in der Basis steht, auf jeder Stufe (den Alarm _INVASION_ALERT gibt es auf Leicht nicht)
    angriff = next(k for k in aktionen(alle['USA Invasion Alert - Try']) if k[2][1] == 'SKIRMISH_VALUE_IN_AREA')
    for name in ('USA Fire Particle Cannon', 'USA Particle Cannon AI'):
        alle.pop(name)
        for g in liste[3]:
            g[3] = [s for s in g[3] if not (s[0] == 'Script' and s[2][0] == name)]
        s = alle[name + ' H']
        s[2][6:9] = [1, 1, 1]
        n = 0
        for oder in s[3]:
            for i, k in enumerate(oder[3] if oder[0] == 'OrCondition' else ()):
                if k[2][1] == 'FLAG' and k[2][2][0][3] == '_LAUNCH_ATTACK':
                    oder[3][i] = copy.deepcopy(angriff)
                    n += 1
        if n != 1:
            fehler(f'{name}: Bedingung nicht gefunden')


# Neue Fähigkeiten des Forschungsbaums: ANGRIFF beim Angriffsbefehl (auf Mittel, sobald bereit), WEHR wenn der Gegner in der Basis steht, IMMER sobald bereit.
# Der Rückruf fehlt mit Absicht: Er würde dem Computergegner den eigenen Angriff abbrechen.
FAEHIGKEITEN = {'ANGRIFF': ('Trugbilder', 'Schienenschlag', 'Orbitalbatterie', 'Panzerabwurf', 'Systemabsturz', 'Blackout', 'Funkstille', 'Feuerleitung', 'Tarnfeld'),
                'WEHR': ('MiniKuppel', 'Festung'), 'IMMER': ('Notladung', 'Nanitenwolke', 'Turmabwurf', 'Kontoangriff')}


def faehigkeiten(liste, alle, vorbild):
    """vorbild: das unveränderte Skript 'USA A10 AI - H' (bereit und Angriffsbefehl); es wird zu je einem Skript, das selbst auslöst und alle 5 s nachsieht
    (beim Angriffsbefehl jedes Bild, denn das Signal ist nur ganz kurz an)."""
    bereit, flagge = vorbild['USA A10 Fire - H'][3][0][3]
    feuer = next(k for k in vorbild['USA A10 Fire - H'][3] if k[0] == 'ScriptAction' and k[2][1] == 'SKIRMISH_FIRE_SPECIAL_POWER_AT_MOST_COST')
    alarm = next(k for k in aktionen(alle['USA Invasion Alert - Try']) if k[2][1] == 'SKIRMISH_VALUE_IN_AREA')
    gruppe = next(g for g in liste[3] if g[0] == 'ScriptGroup' and g[2][0] == 'USA Generals Powers')

    def mit(k, kraft):
        k = copy.deepcopy(k)
        k[2][2] = [(*p[:3], N + kraft) if p[0] != scb.COORD3D and p[3] == 'SuperweaponA10ThunderboltMissileStrike' else p for p in k[2][2]]
        return k
    for wann, namen in FAEHIGKEITEN.items():
        for kraft in namen:
            for stufe, an in (('N', [0, 1, 0]), ('H', [0, 0, 1])):
                s = copy.deepcopy(vorbild['USA A10 Fire - H'])
                s[2][0], s[2][1], s[2][4], s[2][5], s[2][6:9], s[2][10] = f'USA Mercer {kraft} - {stufe}', '', 1, 0, an, 0 if wann == 'ANGRIFF' and stufe == 'H' else 5
                oder = copy.deepcopy(vorbild['USA A10 Fire - H'][3][0])
                oder[3] = [mit(bereit, kraft)] + ([copy.deepcopy(flagge)] if wann == 'ANGRIFF' and stufe == 'H' else [copy.deepcopy(alarm)] if wann == 'WEHR' else [])
                s[3] = [oder, mit(feuer, kraft)]
                gruppe[3].append(s)
                alle[s[2][0]] = s


def neue_trupps(trupps):
    aus = []
    for d in trupps:
        w = {k: (t, x) for k, t, x in d}
        if w['teamOwner'][1] != VORLAGE:
            continue
        name = w['teamName'][1]
        if name.startswith(OHNE_TRUPP):
            continue
        w['teamOwner'] = (3, SPIELER)
        w['teamName'] = (3, 'team' + SPIELER if name == 'team' + VORLAGE else name)
        for k, (t, x) in list(w.items()):
            if x == 'USA Alert Tank':              # gibt es schon im Original nicht
                w[k] = (t, '')
        eigene = GARNISON if name.startswith('USA Garrison P') else TRUPPS.get(name)
        if eigene:
            for i in range(1, 8):
                e, n = eigene[i - 1] if i <= len(eigene) else ('', 0)
                if e or f'teamUnitType{i}' in w:
                    w[f'teamUnitType{i}'] = (3, N + e if e else '')
                    w[f'teamUnitMaxCount{i}'] = w[f'teamUnitMinCount{i}'] = (1, n)
        else:
            for i in range(1, 8):
                e = w.get(f'teamUnitType{i}', (3, ''))[1]
                if e and e != '<none>':
                    if e not in TRUPPE:
                        fehler(f'{name}: {e} hat kein Gegenstück')
                    w[f'teamUnitType{i}'] = (3, N + TRUPPE[e])
        aus.append([(k, t, x) for k, (t, x) in w.items()])
    da = {x for d in aus for k, _, x in d if k == 'teamName'}
    fehlt = [n for n, e in TRUPPS.items() if e and n not in da]
    if fehlt:
        fehler(f'Trupps fehlen im Vorbild: {fehlt}')
    return aus


def schilde(alle, trupps):
    """Jeder fertige Trupp kauft zuerst seine Schilde."""
    muster = next(k for s in alle.values() for k in s[3] if k[0] == 'ScriptAction' and k[2][1] == 'TEAM_USE_COMMANDBUTTON_ABILITY')
    team = next(p for s in alle.values() for k in s[3] if k[0] == 'ScriptAction' for p in k[2][2] if p[0] != scb.COORD3D and p[3] == '<This Team>' and p[0] == muster[2][2][0][0])
    kauf = copy.deepcopy(muster)
    kauf[2][2] = [team, (*muster[2][2][1][:3], SCHILD)]
    for name in sorted({x for d in trupps for k, _, x in d if k == 'teamOnCreateScript' and x and x != '<none>'}):
        s = alle.get(name) or alle.get(name.strip())
        if not s:
            fehler(f'Skript {name} fehlt')
        i = next((i for i, k in enumerate(s[3]) if k[0] == 'ScriptAction'), len(s[3]))
        s[3].insert(i, copy.deepcopy(kauf))


def pruefe(alle, trupps):
    """Kein Name aus dem Original mehr, und jedes genannte Skript gibt es."""
    for name, s in alle.items():
        if name.endswith('Define Object Lists'):
            continue
        for k in aktionen(s):
            for p in k[2][2]:
                if p[0] == scb.COORD3D or not p[3]:
                    continue
                if re.match(r'(?:America|Superweapon|SpecialPower)(?!$)', p[3]) and not p[3].startswith('AmericaMercer'):
                    fehler(f'{name}: {p[3]} hat kein Gegenstück')
                if k[2][1] in ('ENABLE_SCRIPT', 'DISABLE_SCRIPT', 'CALL_SUBROUTINE') and p[3].startswith('USA') and p[3] not in alle:
                    fehler(f'{name}: Skript {p[3]} fehlt')
    for d in trupps:
        w = {k: x for k, _, x in d}
        for k, x in w.items():
            if x and isinstance(x, str) and x != '<none>' and (k.endswith('Script') or k == 'teamProductionCondition' or 'ScriptHook' in k) and x not in alle and x.strip() not in alle:
                fehler(f"{w['teamName']}: Skript {x} fehlt ({k})")
