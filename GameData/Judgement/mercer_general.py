"""General „Cortex“ Mercer als eigener, zusätzlicher USA-General (Plan/General-Mercer im Vault): Eintrag in der Auswahl,
Gebäude, Einheiten, Waffen, Knöpfe, Rangfenster. Seine Fähigkeiten stehen in Ableitungen/Mercer*.txt, die Wissenschaften in
Science/Mercer.ini, der Schildkauf in Upgrade/Mercer.ini, die Texte in Texte/Mercer*.txt.

VORLÄUFIG: Modelle, Stimmen und Knopfbilder kommen beim Bauen aus vorhandenen Einheiten der USA (Spalte „von“), bis es
die eigenen gibt. Hier geändert wird nur, was Mercer anders macht. Alle Zahlen sind erste Werte vor dem Ausbalancieren.
Der Computergegner steht in mercer_ki.py.
"""
import os
import math
import re

import mercer_effekte

HIER = os.path.dirname(os.path.abspath(__file__))
N = 'JudgementMercer'
SEITE = 'AmericaMercerGeneral'
VORBILD = 'AmericaLaserGeneral'     # der General, dessen Einträge (Steuerleiste, Ansagen, Verstärkung) als Vorlage dienen
ALLE = 'ALLIES ENEMIES NEUTRALS'

#  Name: (von, Preis, Bauzeit, Leben, wo gebaut, was sonst noch da sein muss)
EINHEITEN = {
    'Bulldozer': ('AmericaVehicleDozer', 1000, 5, 250, 'Zentrale', ()),
    'Cyborg': ('AmericaInfantryRanger', 400, 8, 280, 'Kaserne', ()),
    'Titan': ('AmericaInfantryMissileDefender', 900, 12, 420, 'Kaserne', ('Waffenfabrik',)),
    'Ghost': ('AmericaInfantryPathfinder', 1500, 20, 200, 'Kaserne', ('Strategiezentrum',)),
    'Zecke': ('GLAInfantryTerrorist', 400, 6, 120, 'Kaserne', ('Waffenfabrik',)),
    'Vanguard': ('AmericaTankCrusader', 1250, 12, 620, 'Waffenfabrik', ()),
    'Phantom': ('Lazr_AmericaTankCrusader', 1100, 11, 420, 'Waffenfabrik', ()),
    'Laserfahrzeug': ('AmericaTankAvenger', 1500, 12, 320, 'Waffenfabrik', ()),
    'Naniten': ('AmericaVehicleMedic', 800, 10, 260, 'Waffenfabrik', ()),
    'Artillerie': ('AmericaVehicleTomahawk', 1600, 18, 240, 'Waffenfabrik', ('Strategiezentrum',)),
    'Atlas': ('AmericaTankPaladin', 2800, 25, 1500, 'Waffenfabrik', ('Strategiezentrum',)),
    'Zenit': ('AmericaTankPaladin', 2200, 20, 900, 'Schwerfabrik', ()),
    'Goliath': ('AmericaTankPaladin', 3500, 30, 2500, 'Schwerfabrik', ('Strategiezentrum',)),
    'Sonne': ('AmericaVehicleTomahawk', 3500, 35, 600, 'Schwerfabrik', ('Strategiezentrum',)),
    'Hagel': ('AmericaVehicleTomahawk', 1700, 20, 300, 'Schwerfabrik', ('Strategiezentrum',)),
    'Fressdrohne': ('AmericaVehicleSentryDrone', 700, 8, 160, 'Schwerfabrik', ()),
    'Traeger': ('AmericaVehicleHumvee', 1200, 12, 600, 'Schwerfabrik', ()),
    'SuperMech': ('AmericaTankPaladin', 7500, 60, 3600, 'Waffenfabrik', ('Strategiezentrum',)),
    'Raptor': ('AmericaJetRaptor', 1400, 18, 180, 'Flugplatz', ()),
    'Abfangjaeger': ('AirF_AmericaJetRaptor', 1200, 16, 200, 'Flugplatz', ()),
    'Bomber': ('AmericaJetAurora', 2500, 28, 140, 'Flugplatz', ('Strategiezentrum',)),
    'Hornisse': ('AmericaVehicleComanche', 1700, 20, 240, 'Flugplatz', ()),
    'Transporter': ('AmericaVehicleChinook', 1200, 10, 320, 'Nachschub', ()),
}
#  Name: (von, Preis, Bauzeit, Strom, Voraussetzungen)
GEBAEUDE = {
    'Zentrale': ('AmericaCommandCenter', 2000, 45, 0, ()),
    'Reaktor': ('AmericaPowerPlant', 800, 10, 5, ()),
    'Kaserne': ('AmericaBarracks', 600, 10, 0, ()),
    'Nachschub': ('AmericaSupplyCenter', 2000, 10, -1, ('Reaktor',)),
    'Waffenfabrik': ('AmericaWarFactory', 2000, 15, -1, ('Nachschub',)),
    'Schwerfabrik': ('AmericaWarFactory', 2500, 25, -2, ('Waffenfabrik',)),      # „Titanwerft“, die zweite Waffenfabrik für schwere Panzer
    'Flugplatz': ('AmericaAirfield', 1000, 30, -1, ('Nachschub',)),
    'Strategiezentrum': ('AmericaStrategyCenter', 2500, 60, -2, ('Waffenfabrik Flugplatz',)),   # eins von beiden
    'RailgunTurm': ('AmericaPatriotBattery', 1200, 25, -4, ('Reaktor',)),
    'PhalanxTurm': ('Lazr_AmericaPatriotBattery', 1000, 25, -4, ('Reaktor',)),
    'Schildkuppel': ('AmericaPowerPlant', 3000, 40, -12, ('Strategiezentrum',)),
    'Serverfarm': ('AmericaSupplyDropZone', 2500, 45, 0, ('Strategiezentrum',)),
    'Kuppelgenerator': ('AmericaParticleCannonUplink', 5000, 60, -10, ('Strategiezentrum',)),
}
#  Knopfleisten: Platz -> eigener Name (Einheit, Gebäude) oder fertiger Knopf aus dem Original
UNTEN = {13: 'Command_SetRallyPoint', 14: 'Command_Sell'}
LEISTEN = {
    'Zentrale': {1: 'Bulldozer', 3: '@SystemScan', 5: '@OverlordVirus', 7: '@ExosuitAbwurf', **UNTEN},
    'Reaktor': {1: 'Command_UpgradeAmericaAdvancedControlRods', 14: 'Command_Sell'},
    'Kaserne': {1: 'Cyborg', 3: 'Titan', 5: 'Ghost', 7: 'Zecke', 2: 'Command_UpgradeAmericaRangerCaptureBuilding', **UNTEN},
    'Nachschub': {1: 'Transporter', **UNTEN},
    'Waffenfabrik': {1: 'Vanguard', 3: 'Phantom', 5: 'Laserfahrzeug', 7: 'Naniten', 2: 'Artillerie', 4: 'Atlas', 6: 'SuperMech', **UNTEN},
    'Schwerfabrik': {1: 'Zenit', 3: 'Goliath', 5: 'Sonne', 7: 'Fressdrohne', 2: 'Traeger', 4: 'Hagel', **UNTEN},
    'Flugplatz': {1: 'Raptor', 3: 'Abfangjaeger', 5: 'Bomber', 7: 'Hornisse', **UNTEN},
    'Strategiezentrum': {1: 'Command_InitiateBattlePlanBombardment', 3: 'Command_InitiateBattlePlanHoldTheLine',
                         5: 'Command_InitiateBattlePlanSearchAndDestroy', 11: 'Command_StrategyCenter_Stop', 14: 'Command_Sell'},
    'RailgunTurm': {13: 'Command_Stop', 14: 'Command_Sell'},
    'PhalanxTurm': {13: 'Command_Stop', 14: 'Command_Sell'},
    'Schildkuppel': {14: 'Command_Sell'},
    'Serverfarm': {14: 'Command_Sell'},
    'Kuppelgenerator': {1: '@AegisKuppel', 14: 'Command_Sell'},
}
SCHILDKNOPF = 'Command_JudgementMercerSchild'
KAMPF = {1: SCHILDKNOPF, 11: 'Command_AttackMove', 13: 'Command_Guard', 14: 'Command_Stop'}
JET = {**KAMPF, 10: 'Command_GuardFlyingUnitsOnly'}
EINHEITSLEISTEN = {
    'Bulldozer': {1: 'Reaktor', 2: 'Strategiezentrum', 3: 'Kaserne', 4: 'Serverfarm', 5: 'Nachschub', 6: 'Kuppelgenerator', 7: 'RailgunTurm',
                  8: 'Zentrale', 9: 'PhalanxTurm', 10: SCHILDKNOPF, 11: 'Waffenfabrik', 12: 'Schildkuppel', 13: 'Flugplatz', 14: 'Command_DisarmMinesAtPosition',
                  20: 'Schwerfabrik'},          # Platz 15 bis 27: bauleiste.py, 20 liegt unter Waffenfabrik und Schildkuppel,
    'Cyborg': {**KAMPF, 3: 'Command_AmericaRangerCaptureBuilding'},
    'Ghost': {**KAMPF, 3: '@TurmUebernehmen'},
    'Raptor': JET, 'Abfangjaeger': JET,
    'Traeger': {**{i: 'Command_TransportExit' for i in range(1, 9)}, 9: 'Command_Evacuate', 10: SCHILDKNOPF, 11: 'Command_AttackMove', 13: 'Command_Guard', 14: 'Command_Stop'},
    'Fressdrohne': {**KAMPF, 3: '@Zerlegen', 5: '@Laehmstrahl'},
    'Naniten': {1: SCHILDKNOPF, 13: 'Command_Guard', 14: 'Command_Stop'},
    'Transporter': {**{i: 'Command_TransportExit' for i in range(1, 9)}, 9: 'Command_ChinookUnload', 10: 'Command_CombatDrop', 11: SCHILDKNOPF, 14: 'Command_Stop'},
}
#  Fähigkeit: (SpecialPower, Bild, Wissenschaft, Mauszeiger, Kreis)
KREIS = 'NEED_TARGET_POS CONTEXTMODE_COMMAND'
FAEHIGKEITEN = {
    'AegisKuppel': ('JudgementAegisDome', 'JGMAegis', None, 'FRIENDLY_SPECIALPOWER'),
    'OverlordVirus': ('JudgementOverlordVirus', 'JGMVirus', 'SCIENCE_JudgementOverlordVirus', 'OFFENSIVE_SPECIALPOWER'),
    'SystemScan': ('JudgementSystemScan', 'JGMScan', 'SCIENCE_JudgementSystemScan', 'SPYSATELLITE'),
    'ExosuitAbwurf': ('JudgementExosuitAbwurf', 'JGMAbwurf', 'SCIENCE_JudgementExosuitAbwurf', 'PARADROP'),
}
#  Rangfenster: Rang -> Platz -> (Wissenschaft, Bild)
RAENGE = {
    'Rank1': {1: ('SchildKondensatoren', 'JGMKondensator'), 2: ('SystemScan', 'JGMScan')},
    'Rank3': {1: ('ExosuitAbwurf', 'JGMAbwurf')},
    'Rank8': {1: ('Schildverstaerkung', 'JGMVerstaerkung'), 2: ('OverlordVirus', 'JGMVirus'), 3: ('SuperMech', 'JGMSuperMech')},
}
FREISCHALTUNG = {'SuperMech': 'SCIENCE_JudgementSuperMech'}      # erst mit einem Generalspunkt zu bauen
SCHILD = '''    ShieldPercent = 50%
    ShieldRechargeDelay = 5000
    ShieldRechargeTime = 4000
    ShieldNeedsUpgrade = Yes
'''


GERADE = ['']        # was gerade gebaut wird, für die Fehlermeldung


def fehler(text):
    raise SystemExit(f'mercer_general: {GERADE[0]}: {text}')


def original(ini, art, name):
    """Eine Definition aus den Original-Daten, ohne Kommentare."""
    for text in ini.values():
        m = re.search(rf'^{art}[ \t]+{re.escape(name)}[ \t]*(?:;[^\n]*)?\n.*?^End\b', text, re.S | re.M | re.I)
        if m:
            t = re.sub(r'[ \t]*;[^\n]*', '', m.group(0)).replace('End Upgrade_AmericaHallfireDrone', 'End')
            return re.sub(r'\n[ \t]*(?=\n)', '', t) + '\n'
    fehler(f'{art} {name} fehlt im Original')


def ersetze(text, muster, neu, anzahl=1):
    text, n = re.subn(muster, neu, text, flags=re.M)
    if n != anzahl:
        fehler(f'{muster}: {n} Treffer, erwartet {anzahl}')
    return text


def setze(text, feld, wert, anzahl=1):
    return ersetze(text, rf'^(\s*{feld}[ \t]*=)[^\n]*$', lambda m: f'{m.group(1)} {wert}', anzahl)


def ohne_block(text, muster, anzahl=None):
    """Nimmt Blöcke der zweiten Ebene heraus (zwei Leerzeichen Einzug), deren erste Zeile zum Muster passt."""
    text, n = re.subn(rf'^  (?:{muster})[^\n]*\n(?:.*\n)*?^  End\b[^\n]*\n', '', text, flags=re.M)
    if anzahl is not None and n != anzahl:
        fehler(f'Block {muster}: {n} Treffer, erwartet {anzahl}')
    return text


def tausche_block(text, muster, neu):
    """Setzt einen Block an die Stelle eines anderen. Das KI-Modul muss vor der Zeile Locomotor stehen, sonst bricht das Spiel ab."""
    alt = bloecke(text, muster)
    if len(alt) != 1:
        fehler(f'Block {muster}: {len(alt)} Treffer, erwartet 1')
    return text.replace(alt[0], neu.strip('\n') + '\n', 1)


def bloecke(text, muster):
    return re.findall(rf'^  (?:{muster})[^\n]*\n(?:.*\n)*?^  End\b[^\n]*\n', text, re.M)


def dran(text, neu):
    """Module oder Felder ans Ende der Definition."""
    i = text.rindex('\nEnd')
    return text[:i] + '\n' + neu.strip('\n') + text[i:]


def felder(art, name, **w):
    return f'{art} {name}\n' + ''.join(f'  {k} = {v}\n' for k, v in w.items()) + 'End\n\n'


def eigen(name):
    return name if name.startswith('Command_') else f'Command_{N}{name.lstrip("@")}'


def leiste(name, plaetze):
    return f'CommandSet {N}{name}Set\n' + ''.join(f'  {p} = {eigen(k)}\n' for p, k in sorted(plaetze.items())) + 'End\n\n'


def braucht(namen, wissenschaft=None):
    zeilen = ''.join('    Object = ' + ' '.join(N + x for x in n.split()) + '\n' for n in namen)
    return '  Prerequisites\n' + zeilen + (f'    Science = {wissenschaft}\n' if wissenschaft else '') + '  End\n'


def grundlage(ini, von, name, preis, zeit, voraus):
    """Kopie des Vorbilds mit eigenem Namen, Preis, Bauzeit und Voraussetzungen und ohne die Aufrüstungen der normalen USA."""
    GERADE[0] = name
    s = original(ini, 'Object', von)
    s = ersetze(s, r'^Object[ \t]+\S+', f'Object {N}{name}')
    s = re.sub(r'^  UpgradeCameo\d[ \t]*=[^\n]*\n', '', s, flags=re.M)
    s = ohne_block(s, r'Prerequisites\b')
    s = setze(setze(setze(s, 'Side', SEITE), 'DisplayName', f'OBJECT:{N}{name}'), 'BuildTime', f'{zeit}.0')
    s = ersetze(s, r'^(  BuildCost[ \t]*=)[^\n]*\n', lambda m: f'{m.group(1)} {preis}\n{voraus}')
    return s


def waffen_neu(s, *saetze):
    """Ersetzt alle Waffen: je Satz (Bedingung, Zeilen)."""
    s = ohne_block(s, r'WeaponSet\b')
    neu = ''.join(f'  WeaponSet\n    Conditions = {b}\n' + ''.join(f'    {z}\n' for z in zeilen) + '  End\n' for b, zeilen in saetze)
    return ersetze(s, r'^  VisionRange\b', lambda m: neu + m.group(0))


EIGENE_BILDER = {'Zentrale': 'JGMZentrale', 'Reaktor': 'JGMReaktor', 'Kaserne': 'JGMKaserne', 'Waffenfabrik': 'JGMWaffenfabrik', 'Schwerfabrik': 'JGMSchwerfabrik',
                 'Nachschub': 'JGMNachschub', 'Flugplatz': 'JGMFlugplatz', 'Schildkuppel': 'JGMKuppel',
                 'Strategiezentrum': 'JGMStrategie', 'RailgunTurm': 'JGMRailgunTurm', 'PhalanxTurm': 'JGMPhalanxTurm',
                 'Serverfarm': 'JGMServerfarm', 'Kuppelgenerator': 'JGMGenerator',      # gilt für das Objekt und seinen Bauknopf
                 **{n: 'JGM' + n for n in ('Vanguard', 'Phantom', 'Laserfahrzeug', 'Naniten', 'Artillerie', 'Atlas', 'SuperMech', 'Bulldozer', 'Cyborg', 'Titan', 'Ghost', 'Zenit', 'Goliath', 'Sonne', 'Hagel', 'Fressdrohne', 'Traeger', 'Zecke', 'Hornisse', 'Raptor', 'Abfangjaeger', 'Bomber', 'Transporter')}}


def eigenes_bild(s, name):
    return setze(setze(s, 'ButtonImage', EIGENE_BILDER[name]), 'SelectPortrait', EIGENE_BILDER[name])


def _arme(modell='JGMWAFK', fleissig=2.0):
    def zustand(bed, tempo=None, funken=False):
        t = f'    ConditionState = {bed}\n      Model = {modell if tempo else "NONE"}\n'
        if tempo:
            t += f'      Animation = {modell}.{modell}\n      AnimationMode = LOOP\n      AnimationSpeedFactorRange = {tempo} {tempo}\n      Flags = MAINTAIN_FRAME_ACROSS_STATES\n'
        if funken:
            t += '      ParticleSysBone = SCHWEISS01 LiveWireSparks\n      ParticleSysBone = SCHWEISS02 LiveWireSparks\n'
        return t + '    End\n'
    return ('  Draw = W3DModelDraw ModuleTag_03\n    OkToChangeModelColor = Yes\n' + zustand('NONE', 0.5) + zustand('ACTIVELY_CONSTRUCTING', fleissig, True)
            + ''.join(zustand(b) for b in ('REALLYDAMAGED RUBBLE', 'ACTIVELY_CONSTRUCTING REALLYDAMAGED RUBBLE', 'AWAITING_CONSTRUCTION PARTIALLY_CONSTRUCTED ACTIVELY_BEING_CONSTRUCTED',
                                               'AWAITING_CONSTRUCTION', 'SOLD', 'SOLD REALLYDAMAGED')) + '  End')


# Waffenfabriken: ruhig im Leerlauf, schnell und mit Funken, solange ein Fahrzeug gebaut wird. In der Titanwerft gehört der Portalkran dazu.
ROBOTERARME = {'JGMWAF': _arme(), 'JGMSWF': _arme('JGMSWFK', 1.8)}


def eigenes_modell(s, modell, breite, tiefe, hoehe, rauch, geruest=(2, 3, 4), dampf=(), ausbau=False, turm=''):
    """Eigenes Gebäudemodell (scripts/models/mercer, Paket MercerZH.big) statt des geliehenen; Kräne und Gerüst der Baustelle bleiben.
    Modellnamen: <modell>, D beschädigt, E fast zerstört, mit Schnee ein S dahinter. Nachtfassungen braucht es nicht, die Lichter leuchten selbst.
    dampf: Partikel, die immer laufen (nicht mehr bei fast zerstört). ausbau: Die Netze ZUSATZ01A/ZUSATZLICHT01A erscheinen erst mit den Steuerstäben.
    turm: Zeilen mit den Knochen eines Geschützturms; dann hat das Modell keine eigene Bewegung."""
    aus = '  Draw = W3DModelDraw ModuleTag_01\n    OkToChangeModelColor = Yes\n'
    def zustand(bed, endung, dreht, partikel=()):
        m = modell + endung
        t = f'    ConditionState = {bed}\n      Model = {m}\n' + turm
        if ausbau:
            t += f"      {'Show' if 'UPGRADED' in bed else 'Hide'}SubObject = ZUSATZ01A{' ZUSATZLICHT01A' if dreht else ''}\n"
        if dreht and not turm:
            t += f'      Animation = {m}.{m}\n      AnimationMode = LOOP\n      Flags = MAINTAIN_FRAME_ACROSS_STATES\n'
        nonlocal aus
        aus += t + ''.join(f'      ParticleSysBone = {k} {q}\n' for k, q in partikel) + '    End\n'
        if ausbau and 'POWER_PLANT_UPGRADED' not in bed:       # danach: Der Grundzustand muss im Spiel zuerst stehen
            zustand('POWER_PLANT_UPGRADED' if bed == 'NONE' else bed + ' POWER_PLANT_UPGRADED', endung, dreht, partikel)
    versteckt = [f'      HideSubObject = ZUSATZ01A{q}\n' if ausbau else '' for q in (' ZUSATZLICHT01A', '')]
    for schnee in ('', ' SNOW'):
        e = 'S' if schnee else ''
        zustand('SNOW' if schnee else 'NONE', e, True, dampf)
        zustand('DAMAGED' + schnee, 'D' + e, True, dampf + rauch[0])
        zustand('REALLYDAMAGED RUBBLE' + schnee, 'E' + e, False, rauch[1])
        for stufe, d in (('', ''), (' DAMAGED', 'D'), (' REALLYDAMAGED', 'E')):
            aus += f'    ConditionState = AWAITING_CONSTRUCTION PARTIALLY_CONSTRUCTED ACTIVELY_BEING_CONSTRUCTED{stufe}{schnee}\n      Model = {modell}{d}{e}\n{turm}{versteckt[bool(d == "E")]}      Flags = ADJUST_HEIGHT_BY_CONSTRUCTION_PERCENT\n    End\n'
    for bed in ('AWAITING_CONSTRUCTION', 'SOLD'):
        for schnee in ('', ' SNOW'):
            for stufe in ('', ' DAMAGED', ' REALLYDAMAGED'):
                for plus in ('', ' POWER_PLANT_UPGRADED') if ausbau and bed == 'SOLD' else ('',):
                    aus += f'    ConditionState = {bed}{stufe}{schnee}{plus}\n      Model = NONE\n    End\n'
    s = tausche_block(s, r'Draw\s*=\s*W3DModelDraw ModuleTag_01\b', aus + '  End')
    for tag in re.findall(r'^  Draw\s*=\s*\w+ ModuleTag_(\w+)', s, re.M):
        if tag != '01' and tag not in [f'{q:02d}' for q in geruest]:
            s = ohne_block(s, rf'Draw\s*=\s*\w+ ModuleTag_{tag}\b', 1)
    for feld, wert in (('GeometryMajorRadius', breite), ('GeometryMinorRadius', tiefe), ('GeometryHeight', hoehe)):
        s = setze(s, feld, f'{wert:.1f}')
    return ersetze(s, r'^(  GeometryIsSmall[ \t]*=)[^\n]*', r'\g<1> No')


RAUCH = ((('SMOKE01', 'SmolderingSmoke'), ('SMOKE02', 'SmolderingSmoke'), ('SPARK01', 'LiveWireSparks')),
         (('SMOKE01', 'SmolderingSmoke'), ('SMOKE02', 'SmolderingSmoke'), ('SMOKE03', 'SmolderingSmoke'), ('FIRE01', 'SmolderingFireLarge'), ('FIRE02', 'SmolderingFireLarge'),
          ('SPARK01', 'LiveWireSparks'), ('SPARK02', 'LiveWireSparks')))

RAUCH_KLEIN = ((('SMOKE01', 'SmolderingSmoke'),), (('SMOKE01', 'SmolderingSmoke'), ('SMOKE02', 'SmolderingSmoke'), ('SPARK01', 'LiveWireSparks')))


def turmknochen(*waffen):
    return '      Turret = TURRET01\n      TurretPitch = TURRETEL\n' + ''.join(
        f'      WeaponLaunchBone = {w} WeaponA\n      WeaponFireFXBone = {w} WeaponA\n      WeaponRecoilBone = {w} Barrel\n' for w in waffen)


def knospe():
    """Die Knospe des Kuppelgenerators: offen (DEPLOYED), solange die gerufene Kuppel steht. Das meldet DomeManager dem Gebäude."""
    aus = '  Draw = W3DModelDraw ModuleTag_02\n    OkToChangeModelColor = Yes\n'
    ueber = ''
    def zustand(bed, modell, art, flagge='', schluessel=''):
        t = f'    ConditionState = {bed}\n      Model = {modell}\n'
        if modell != 'NONE':
            t += f'      Animation = {modell}.{modell}\n      AnimationMode = {art}\n' + (f'      Flags = {flagge}\n' if flagge else '')
        return t + (f'      TransitionKey = {schluessel}\n' if schluessel else '') + '    End\n'
    for schnee in ('', ' SNOW'):
        for stufe, d in (('', ''), (' DAMAGED', 'D'), (' REALLYDAMAGED RUBBLE', 'E')):
            e, n = d, (d or 'H') + ('S' if schnee else '')         # beheizt: im Schnee dieselben Modelle
            zu, auf = 'ZU' + n, 'AUF' + n
            aus += zustand((stufe + schnee).strip() or 'NONE', 'JGMAEK' + e, 'MANUAL', 'START_FRAME_FIRST', zu)
            aus += zustand('DEPLOYED' + stufe + schnee, 'JGMAER' + e, 'LOOP', '', auf)
            aus += zustand('AWAITING_CONSTRUCTION PARTIALLY_CONSTRUCTED ACTIVELY_BEING_CONSTRUCTED' + stufe.replace(' RUBBLE', '') + schnee, 'JGMAEK' + e, 'MANUAL',
                           'START_FRAME_FIRST ADJUST_HEIGHT_BY_CONSTRUCTION_PERCENT')
            for bed in ('AWAITING_CONSTRUCTION', 'SOLD', 'SOLD DEPLOYED'):
                aus += zustand(bed + stufe.replace(' RUBBLE', '') + schnee, 'NONE', '')
            for a, b, art, flagge in ((zu, auf, 'ONCE', 'START_FRAME_FIRST'), (auf, zu, 'ONCE_BACKWARDS', 'START_FRAME_LAST')):
                ueber += f'    TransitionState = {a} {b}\n      Model = JGMAEK{e}\n      Animation = JGMAEK{e}.JGMAEK{e}\n      AnimationMode = {art}\n      Flags = {flagge}\n    End\n'
    return aus + ueber + '  End'


# Eigene Fahrzeugmodelle (scripts/models/mercer): <Modell> heil, D fast zerstört, E Wrack
FAHRZEUGE = {'Vanguard': 'JGMVAN', 'Phantom': 'JGMPHT', 'Laserfahrzeug': 'JGMLAS', 'Naniten': 'JGMNAN', 'Artillerie': 'JGMART',
             'Atlas': 'JGMATL', 'SuperMech': 'JGMSUP', 'Bulldozer': 'JGMDOZ', 'Zenit': 'JGMZNI', 'Goliath': 'JGMGOL', 'Sonne': 'JGMSON', 'Hagel': 'JGMHAG', 'Fressdrohne': 'JGMFRE', 'Traeger': 'JGMTRA', 'Hornisse': 'JGMHOR',
             'Raptor': 'JGMRAP', 'Abfangjaeger': 'JGMJAE', 'Bomber': 'JGMBOM', 'Transporter': 'JGMTPT'}
JETS = ('Raptor', 'Abfangjaeger', 'Bomber')
FAHRWERK_NETZE = {'Raptor': 'DETAIL09A', 'Abfangjaeger': 'DETAIL09A', 'Bomber': 'DETAIL07A'}      # Netz am Knochen FAHRWERK (jets.py), in der Luft ausgeblendet
SCHRITT = {'Atlas': 25.2, 'SuperMech': 25.1}      # so weit trägt ein ganzer Schrittzyklus, siehe laeufer.py
# Halbe Länge, halbe Breite, Höhe im Spiel: Klicken, Treffer, Überrollen. Die Läufer sind keine "kleinen" Objekte.
KOERPER = {'Vanguard': (18.5, 11.5, 12.0), 'Phantom': (19.0, 12.0, 12.0), 'Laserfahrzeug': (19.0, 10.5, 13.0), 'Naniten': (19.0, 10.5, 13.0),
           'Artillerie': (19.5, 11.5, 14.0), 'Bulldozer': (20.5, 12.0, 16.0), 'Atlas': (13.0, 13.0, 24.0), 'SuperMech': (24.0, 18.0, 25.0), 'Zenit': (23.5, 13.0, 18.0), 'Goliath': (26.5, 15.8, 23.0), 'Sonne': (26.0, 13.5, 21.0), 'Hagel': (24.5, 13.5, 19.0), 'Fressdrohne': (10.5, 9.0, 12.0), 'Traeger': (26.0, 10.8, 19.0), 'Hornisse': (24.0, 6.0, 21.0)}
GROSS = {*SCHRITT, 'Zenit', 'Goliath', 'Sonne', 'Hagel', 'Traeger', 'Hornisse'}
RAEDER = '''    Dust = RocketBuggyDust
    DirtSpray = RocketBuggyDirtSpray
    PowerslideSpray = RocketBuggyDirtPowerSlide
    LeftFrontTireBone = TIRE01
    RightFrontTireBone = TIRE02
    LeftRearTireBone = TIRE03
    RightRearTireBone = TIRE04
    TireRotationMultiplier = {}
    PowerslideRotationAddition = 0
'''
KETTEN = '''    TrackMarks = EXTnkTrack.tga
    TreadAnimationRate = 3.5
    TreadDriveSpeedFraction = 0.3
    TreadPivotSpeedFraction = 0.6
'''


def rohr(waffe='PRIMARY', knochen='TurretMS', rueckstoss='Barrel', feuer=''):
    return (f'      WeaponFireFXBone = {waffe} {knochen}\n      WeaponLaunchBone = {waffe} {knochen}\n' + (f'      WeaponRecoilBone = {waffe} {rueckstoss}\n' if rueckstoss else '')
            + (f'      WeaponMuzzleFlash = {waffe} {feuer}\n' if feuer else ''))


# Hagel: 24 Waben in fünf Reihen, je Schuss eine. Dieselbe Rechnung und Reihenfolge wie waben() in scripts/models/mercer/hagel.py.
WABEN_TEILUNG = 13.0


def waben(s=WABEN_TEILUNG):
    """Die 24 Einschläge (x, y) um die Mitte des Ziels in der Reihenfolge der Schüsse."""
    p = [((j - (n - 1) / 2) * s * math.sqrt(3), (2 - r) * s * 1.5) for r, n in enumerate((4, 5, 6, 5, 4)) for j in range(n)]
    mitte = sorted(p, key=lambda q: (round(math.hypot(*q) / (s * 2.2)), math.atan2(q[1], q[0])))
    return [mitte[(i * 7) % 24] for i in range(24)]


WABEN = waben()


def wabenbild(einzug, matt, hell):
    return ''.join(f'{einzug}{z}\n' for z in ('CellDecal', '  Texture = JGMWabe', '  Style = SHADOW_ADDITIVE_DECAL', f'  OpacityMin = {matt}%', f'  OpacityMax = {hell}%', '  OpacityThrobTime = 600',
                                              '  OnlyVisibleToOwningPlayer = No', 'End'))


def fahrzeugbild(name):
    """Das Zeichenmodul eines Fahrzeugs mit eigenem Modell."""
    m = {**FAHRZEUGE, 'Zecke': 'JGMZEC'}[name]
    aus = ''

    def zustand(bed, endung='', zeilen='', bewegung='', art='', flagge='', weg='', art2='ConditionState'):
        nonlocal aus
        aus += f'    {art2} = {bed}\n      Model = {m}{endung}\n{zeilen}'
        if bewegung is not None and art:
            aus += f'      Animation = {m}{endung}.{m}{endung}{bewegung}{weg}\n      AnimationMode = {art}\n' + (f'      Flags = {flagge}\n' if flagge else '')
        aus += '    End\n'
    beide = (('', ''), (' REALLYDAMAGED RUBBLE', 'D'))
    kopf, fuss = '', ''
    if name in ('Vanguard', 'Phantom'):
        kopf = 'W3DTankDraw' if name == 'Vanguard' else 'W3DModelDraw'          # der Phantom schwebt: keine Ketten, keine Spuren
        for bed, d in beide:
            zustand(bed.strip() or 'NONE', d, '      Turret = TURRET\n' + rohr(feuer='TurretFX' if name == 'Vanguard' else ''))
        fuss = KETTEN if name == 'Vanguard' else ''
    elif name == 'Laserfahrzeug':
        kopf = 'W3DOverlordTruckDraw'
        aus = '    ExtraPublicBone = TurretFX03\n    ExtraPublicBone = LazerSpot01\n    ExtraPublicBone = LazerSpot02\n'
        for bed, d in beide:
            zustand(bed.strip() or 'NONE', d)
        fuss = '    TrackMarks = EXTireTrack.tga\n' + RAEDER.format(0.26)
    elif name == 'Naniten':
        kopf = 'W3DTruckDraw'
        for bed, d in beide:
            zustand(bed.strip() or 'NONE', d)
        fuss = '    TrackMarks = EXTireTrack.tga\n' + RAEDER.format(0.26)
    elif name == 'Artillerie':
        kopf = 'W3DTankDraw'
        aus = '    InitialRecoilSpeed = 90\n    MaxRecoilDistance = 5\n    RecoilSettleSpeed = 5\n'
        turm = '      Turret = TURRET\n      TurretPitch = TURRETEL\n' + rohr(knochen='WeaponA')
        for bed, d in beide:                     # Aufbau 2 s = 60 Bilder, Abbau 1,5 s
            zustand(bed.strip() or 'NONE', d, turm, '', 'MANUAL', 'START_FRAME_FIRST')
            zustand('UNPACKING' + bed, d, turm, '', 'ONCE', 'MAINTAIN_FRAME_ACROSS_STATES')
            zustand('DEPLOYED' + bed, d, turm, '', 'ONCE', 'START_FRAME_LAST MAINTAIN_FRAME_ACROSS_STATES')
            zustand('PACKING' + bed, d, turm + '      AnimationSpeedFactorRange = 1.34 1.34\n', '', 'ONCE_BACKWARDS', 'MAINTAIN_FRAME_ACROSS_STATES')
        fuss = KETTEN
    elif name in ('Atlas', 'SuperMech'):
        kopf = 'W3DModelDraw'
        aus = '    ExtraPublicBone = Laser\n    InitialRecoilSpeed = 75\n    MaxRecoilDistance = 3.5\n    RecoilSettleSpeed = 6\n'
        turm = '      Turret = TURRET01\n' + rohr(feuer='TurretFX') + (rohr('SECONDARY', 'WeaponB', '') if name == 'SuperMech' else '')
        for bed, d in beide:                     # Anhalten: Schritt zu Ende gehen, dann die Füße in die Ruhehaltung setzen
            q = d or 'H'
            zustand(bed.strip() or 'NONE', d, turm + f'      TransitionKey = STEHT{q}\n      WaitForStateToFinishIfPossible = GEHT{q}\n', 'H', 'ONCE', 'START_FRAME_LAST')
            zustand('MOVING' + bed, d, turm + f'      TransitionKey = GEHT{q}\n', '', 'ONCE', 'RESTART_ANIM_WHEN_COMPLETE', f' {SCHRITT[name]}')
        for _, d in beide:
            q = d or 'H'
            zustand(f'GEHT{q} STEHT{q}', d, turm, 'H', 'ONCE', 'START_FRAME_FIRST', art2='TransitionState')
            zustand(f'STEHT{q} GEHT{q}', d, turm + '      AnimationSpeedFactorRange = 2.0 2.0\n', 'H', 'ONCE_BACKWARDS', 'START_FRAME_LAST', art2='TransitionState')
    elif name == 'Zenit':
        # Je länger er feuert, desto heißer: Rohre erst warm (GLUTA), dann glühend (GLUTB), dazu Dampf. Bewegung F: Radar und Trommeln drehen schnell.
        kopf = 'W3DTankDraw'
        aus = '    InitialRecoilSpeed = 120\n    MaxRecoilDistance = 4.5\n    RecoilSettleSpeed = 14\n'
        kalt, warm, heiss = ('', ''), ('GLUTA', ''), ('GLUTA', 'GLUTB')

        def rohre(an, dampf=''):
            z = ''.join(f"      {'Show' if g in an else 'Hide'}SubObject = " + ' '.join(f'{g}{i:02d}' for i in range(1, 5)) + '\n' for g in ('GLUTA', 'GLUTB'))
            return z + ''.join(f'      ParticleSysBone = DAMPF{i:02d} {N}Zenit{dampf}\n' for i in range(1, 5) if dampf)
        for bed, d in beide:
            for stufe, an, dampf, tempo in (('', kalt, '', 0), ('ATTACKING', kalt, '', 1.6), ('CONTINUOUS_FIRE_MEAN', warm, 'Dampf', 2.6),
                                            ('CONTINUOUS_FIRE_FAST', heiss, 'Dampf', 4.0), ('CONTINUOUS_FIRE_SLOW', warm, 'DampfStark', 0)):
                zeilen = '      Turret = TURRET\n      TurretPitch = TURRETEL\n' + rohr(knochen='WeaponA', feuer='TurretFX') + rohre(an, dampf)
                zeilen += f'      Animation = {m}{d}{"F" if tempo else ""}.{m}{d}{"F" if tempo else ""}\n      AnimationMode = LOOP\n      Flags = MAINTAIN_FRAME_ACROSS_STATES\n'
                if tempo:
                    zeilen += f'      AnimationSpeedFactorRange = {tempo} {tempo}\n'
                zustand((stufe + bed).strip() or 'NONE', d, zeilen)
                if stufe.startswith('CONT'):
                    aus += f'    AliasConditionState = {stufe} ATTACKING{bed}\n'
        fuss = KETTEN
    elif name == 'Goliath':
        # Vor jedem Doppelschuss lädt er eine Sekunde: Die Bewegung lässt die zwölf Spulen von hinten nach vorn angehen, an den Mündungen wächst eine Kugel aus Licht.
        # Beim Schießen leuchten alle, danach dampfen sie.
        kopf = 'W3DTankDraw'
        aus = '    InitialRecoilSpeed = 130\n    MaxRecoilDistance = 6.5\n    RecoilSettleSpeed = 7\n'
        turm = '      Turret = TURRET\n      TurretPitch = TURRETEL\n' + rohr(knochen='WeaponA', feuer='TurretFX')
        spulen = ' '.join(f'LADUNG{i:02d}' for i in range(1, 13))

        def an(knochen, effekt, nummern=(1, 2)):
            return ''.join(f'      ParticleSysBone = {knochen}{i:02d} {N}Goliath{effekt}\n' for i in nummern)
        dunkel, hell = f'      HideSubObject = {spulen}\n', f'      ShowSubObject = {spulen}\n'
        for bed, d in beide:
            zustand(bed.strip() or 'NONE', d, turm + dunkel + an('FUNKEN', 'Ruhe'))
            zustand('PREATTACK_A' + bed, d, turm + hell + an('FUNKEN', 'Laden') + an('WEAPONA', 'Kugel') + an('WEAPONA', 'Sog') + an('SPEICHER', 'Speicher'), '', 'ONCE', 'START_FRAME_FIRST')
            zustand('FIRING_A' + bed, d, turm + hell + an('FUNKEN', 'Laden'))
            aus += f'    AliasConditionState = BETWEEN_FIRING_SHOTS_A{bed}\n'
            zustand('RELOADING_A' + bed, d, turm + dunkel + an('LADUNG', 'Dampf', range(2, 13, 2)))
        fuss = KETTEN
    elif name == 'Sonne':
        # Aufgestellt schwebt der Kern (LADUNG01) in seinen drehenden Ringen. Solange der Strahl steht (USER_1, SkyBeamUpdate), ist er groß (LADUNG02) und alles dreht schneller.
        kopf = 'W3DTruckDraw'
        turm = '      Turret = TURRET\n' + rohr(knochen='KERN', rueckstoss='')

        def sonne(gross, *effekte):
            z = ''.join(f"      {'Show' if g == gross else 'Hide'}SubObject = LADUNG{g:02d}\n" for g in (1, 2))
            return turm + z + ''.join(f'      ParticleSysBone = KERN {N}Sonne{p}\n' for p in effekte)

        def tempo(t):
            return f'      AnimationSpeedFactorRange = {t} {t}\n'
        for bed, d in beide:
            zustand(bed.strip() or 'NONE', d, sonne(0), '', 'MANUAL', 'START_FRAME_FIRST')
            zustand('UNPACKING' + bed, d, sonne(1, 'Schein'), '', 'ONCE', 'MAINTAIN_FRAME_ACROSS_STATES')
            zustand('DEPLOYED' + bed, d, sonne(1, 'Schein', 'Korona', 'Weiss', 'Bogen'), '_L', 'LOOP', 'MAINTAIN_FRAME_ACROSS_STATES')
            zustand('DEPLOYED PREATTACK_A' + bed, d, sonne(1, 'Schein', 'Korona', 'Wachsen', 'Weiss', 'Sog', 'Bogen') + tempo(2.5), '_L', 'LOOP', 'MAINTAIN_FRAME_ACROSS_STATES')
            zustand('DEPLOYED USER_1' + bed, d, sonne(2, 'Glanz', 'Flammen', 'Glut', 'Bogengross', 'Sog') + tempo(5.0), '_L', 'LOOP', 'MAINTAIN_FRAME_ACROSS_STATES')
            zustand('PACKING' + bed, d, sonne(1, 'Schein'), '', 'ONCE_BACKWARDS', 'MAINTAIN_FRAME_ACROSS_STATES')
        fuss = ('    TrackMarks = EXTireTrack2.tga\n' + RAEDER.format(0.25).replace('TIRE03', 'TIRE07').replace('TIRE04', 'TIRE08')
                + ''.join(f'    {k} = TIRE{i:02d}\n' for k, i in (('MidLeftFrontTireBone', 3), ('MidRightFrontTireBone', 4), ('MidLeftRearTireBone', 5), ('MidRightRearTireBone', 6)))
                + '    ParticlesAttachedToAnimatedBones = Yes\n')
    elif name == 'Hagel':
        # Zusammengeklappt schwebt er. Zum Schießen klappen die Platten auf, und die 24 Zellen schweben auseinander; LADUNG01 sind die Lichtsäulen, auf denen sie stehen.
        # Die leuchtenden Raketenspitzen heißen wie ihre Abschussknochen (WEAPONA01 bis 24): Das Spiel blendet jede mit ihrem Schuss aus und nach dem Nachladen wieder ein.
        kopf = 'W3DModelDraw'
        aus = '    ProjectileBoneFeedbackEnabledSlots = PRIMARY\n'
        turm = '      Turret = TURRET\n      WeaponFireFXBone = PRIMARY WeaponA\n      WeaponLaunchBone = PRIMARY WeaponA\n'
        # Welle: von vorn nach hinten, fünf Schritte
        schritt = [min(4, int((max(x for x, _ in WABEN) - x) / (WABEN_TEILUNG * 3 ** 0.5 * 1.05))) for x, _ in WABEN]

        def hagel(saeulen, *effekte, welle=''):
            z = turm + f"      {'Show' if saeulen else 'Hide'}SubObject = LADUNG01\n"
            z += ''.join(f'      ParticleSysBone = {k} {N}Hagel{p}\n' for k, p in effekte)
            if welle:
                z += ''.join(f'      ParticleSysBone = ZELLE{i + 1:02d} {N}Hagel{welle}{schritt[i] if welle == "Welle" else ""}\n' for i in range(24))
            return z
        kissen = [(f'KISSEN{i:02d}', 'Kissen') for i in range(1, 5)]
        for bed, d in beide:
            zustand(bed.strip() or 'NONE', d, hagel(0, *kissen), '', 'MANUAL', 'START_FRAME_FIRST')
            zustand('UNPACKING' + bed, d, hagel(1, *kissen), '', 'ONCE', 'MAINTAIN_FRAME_ACROSS_STATES')
            zustand('DEPLOYED' + bed, d, hagel(1, ('LADUNG01', 'Ruhe')), '_L', 'LOOP', 'MAINTAIN_FRAME_ACROSS_STATES')
            zustand('DEPLOYED PREATTACK_A' + bed, d, hagel(1, ('LADUNG01', 'Bogen'), ('AUGE', 'Auge'), welle='Welle') + '      AnimationSpeedFactorRange = 2.5 2.5\n', '_L', 'LOOP', 'MAINTAIN_FRAME_ACROSS_STATES')
            zustand('DEPLOYED FIRING_A' + bed, d, hagel(1, ('LADUNG01', 'Bogen')) + '      AnimationSpeedFactorRange = 2.5 2.5\n', '_L', 'LOOP', 'MAINTAIN_FRAME_ACROSS_STATES')
            aus += f'    AliasConditionState = DEPLOYED BETWEEN_FIRING_SHOTS_A{bed}\n'
            zustand('DEPLOYED RELOADING_A' + bed, d, hagel(1, ('LADUNG01', 'Ruhe'), welle='Dampf'), '_L', 'LOOP', 'MAINTAIN_FRAME_ACROSS_STATES')
            zustand('PACKING' + bed, d, hagel(1, *kissen), '', 'ONCE_BACKWARDS', 'MAINTAIN_FRAME_ACROSS_STATES')
        fuss = '    ParticlesAttachedToAnimatedBones = Yes\n'
    elif name == 'Transporter':
        kopf = 'W3DModelDraw'
        aus = '    ExtraPublicBone = RopeStart\n    ExtraPublicBone = RopeEnd\n'
        schub = ''.join(f'      ParticleSysBone = SCHUB{i:02d} {N}JetSchub\n' for i in range(1, 5))
        for bed, d, mehr in (('NONE', '', schub), ('REALLYDAMAGED', 'D', schub), ('RUBBLE', 'D', ''), ('RUBBLE SPECIAL_DAMAGED', 'D', '')):
            zustand(bed, d, mehr, '', 'LOOP', 'MAINTAIN_FRAME_ACROSS_STATES')
        fuss = '    ParticlesAttachedToAnimatedBones = Yes\n'
    elif name in JETS:
        # Am Boden steht das Flugzeug auf seinen Beinen, in der Luft (JETEXHAUST) sind sie eingefahren; beim Angriff brennt der Nachbrenner.
        kopf = 'W3DModelDraw'
        waffe = '      WeaponLaunchBone = PRIMARY WeaponA\n'
        beine = {b: f'      {b}SubObject = {FAHRWERK_NETZE[name]}\n' for b in ('Show', 'Hide')}
        fahnen = ''.join(f'      ParticleSysBone = WINGTIP{i:02d} JetContrail\n' for i in (1, 2))
        duesen = {art: ''.join(f'      ParticleSysBone = ENGINE{i:02d} {N}Jet{teil}\n' for i in ((1,) if name == 'Abfangjaeger' else (1, 2)) for teil in art) for art in (('Abgas', 'Duese'), ('Brenner', 'Brennkern'))}
        for bed, d, rauch in (('', '', ''), ('REALLYDAMAGED ', 'D', '      ParticleSysBone = SMOKE01 JetSmoke\n      ParticleSysBone = ENGINE01 JetEngineDamagedSmoke\n')):
            zustand(bed.strip() or 'NONE', d, waffe + beine['Show'] + rauch)
            zustand(bed + 'JETEXHAUST', d, waffe + beine['Hide'] + rauch + fahnen + duesen['Abgas', 'Duese'])
            zustand(bed + 'JETEXHAUST JETAFTERBURNER', d, waffe + beine['Hide'] + rauch + fahnen + duesen['Brenner', 'Brennkern'])
        for bed in ('RUBBLE', 'RUBBLE JETEXHAUST', 'RUBBLE JETEXHAUST JETAFTERBURNER'):
            zustand(bed, 'D', beine['Hide'] + '      ParticleSysBone = SMOKE01 JetSmoke\n' + fahnen)
        fuss = '    ParticlesAttachedToAnimatedBones = Yes\n'
    elif name == 'Hornisse':
        # Beide Rotoren drehen immer. Reißt der Hauptrotor beim Absturz ab (SPECIAL_DAMAGED), verschwinden seine vier Netze (Knochen 5 in hornisse.py).
        kopf = 'W3DModelDraw'
        aus = '    InitialRecoilSpeed = 60\n    MaxRecoilDistance = 2\n    RecoilSettleSpeed = 14\n'
        turm = '      Turret = TURRET\n      TurretPitch = TURRETEL\n' + rohr(knochen='WeaponA', feuer='TurretFX') + rohr('SECONDARY', 'WeaponB', '')
        abgas = ''.join(f'      ParticleSysBone = ABGAS{i:02d} {N}HornisseAbgas\n' for i in (1, 2))
        for bed, d, mehr in (('NONE', '', abgas), ('REALLYDAMAGED', 'D', abgas), ('RUBBLE', 'D', ''), ('RUBBLE SPECIAL_DAMAGED', 'D', '      HideSubObject = RUMPF05A DETAIL05A LICHT05A HOUSECOLOR02\n')):
            zustand(bed, d, turm + mehr, '', 'LOOP', 'MAINTAIN_FRAME_ACROSS_STATES')
        fuss = '    ParticlesAttachedToAnimatedBones = Yes\n'
    elif name == 'Traeger':
        kopf = 'W3DTruckDraw'
        for bed, d in beide:
            zustand(bed.strip() or 'NONE', d)
        # Acht Räder: Die Reifen heißen von vorn nach hinten TIRE01 bis 08, links ungerade.
        achsen = zip(('LeftRear', 'RightRear', 'MidLeftFront', 'MidRightFront', 'MidLeftRear', 'MidRightRear'), (7, 8, 3, 4, 5, 6))
        fuss = '    TrackMarks = EXTireTrack.tga\n' + re.sub(r'    (?:Left|Right)RearTireBone[^\n]*\n', '', RAEDER.format(0.26))
        fuss += ''.join(f'    {n}TireBone = TIRE{i:02d}\n' for n, i in achsen)
    elif name == 'Fressdrohne':
        # H steht sie, ohne Endung läuft sie (18,5 Einheiten je Zyklus, fressdrohne.py), S ist der Sprung (CLIMBING, DevourUpdate).
        kopf = 'W3DModelDraw'
        funken = ''.join(f'      ParticleSysBone = FUNKEN{i:02d} {N}FressdrohneSchneide\n' for i in (1, 2))
        for bed, d in beide:
            schein = f'      ParticleSysBone = REAKTOR {N}FressdrohneSchein\n'
            zustand(bed.strip() or 'NONE', d, schein, '_H', 'LOOP')
            zustand('MOVING' + bed, d, schein, '', 'LOOP', '', ' 18.48')
            zustand('CLIMBING' + bed, d, schein + funken, '_S', 'ONCE')
            zustand('OVER_WATER' + bed, d, schein + f'      ParticleSysBone = KOERPER {N}FressdrohneRuhewelle\n', '_H', 'LOOP')
            zustand('MOVING OVER_WATER' + bed, d, schein + f'      ParticleSysBone = KOERPER {N}FressdrohneBugwelle\n', '', 'LOOP', '', ' 18.48')
        fuss = '    ParticlesAttachedToAnimatedBones = Yes\n'
    elif name == 'Zecke':                        # H steht sie, ohne Endung läuft sie (7,5 Einheiten je Zyklus, zecke.py)
        kopf = 'W3DModelDraw'
        for bed, d in beide:
            zustand(bed.strip() or 'NONE', d, '', '_H', 'LOOP')
            zustand('MOVING' + bed, d, '', '', 'LOOP', '', ' 7.5')
        fuss = '    ParticlesAttachedToAnimatedBones = Yes\n'
    elif name == 'Bulldozer':
        kopf = 'W3DTruckDraw'
        for bed, d in beide:
            q = f'GRABEN{d}'
            rauch = '      ParticleSysBone = EXHAUSTFX01 DozerSmoke{}\n'
            zustand(bed.strip() or 'NONE', d, rauch.format('Heavy' if d else 'Light') + f'      WaitForStateToFinishIfPossible = {q}\n', '', 'MANUAL', 'START_FRAME_FIRST')
            zustand('MOVING' + bed, d, rauch.format('Heavy') + f'      WaitForStateToFinishIfPossible = {q}\n', '', 'MANUAL', 'START_FRAME_FIRST')
            zustand('PREATTACK_A' + bed, d, rauch.format('Heavy') + f'      ParticleSysBone = DIRTFX01 DozerDirtFall\n      TransitionKey = {q}\n', '', 'ONCE', 'START_FRAME_FIRST')
        fuss = '    TrackMarks = EXTireTrack2.tga\n' + RAEDER.format(0.22) + '    ParticlesAttachedToAnimatedBones = Yes\n'
    return f'  Draw = {kopf} ModuleTag_01\n    OkToChangeModelColor = Yes\n{aus}{fuss}  End'


def fahrzeug(s, name):
    """Eigenes Modell, eigenes Wrack. Die Todeseinträge der Vorbilder zeigen Wracks und Türme der normalen USA."""
    s = tausche_block(s, r'Draw\s*=\s*\w+\s+ModuleTag_01\b', fahrzeugbild(name))
    s = re.sub(r'^    OCL[ \t]*=[ \t]*\w+[ \t]+OCL_CrusaderTurret[^\n]*\n', '', s, flags=re.M)
    s, n = re.subn(r'\bOCL_(?:(?:Generic|Laser|Paladin|Avenger)TankDeathEffect|FinalAmbulanceDebris|AmericaVehicleTomahawkDie|AmericaDozerExplode|AmericaVehicleSentryDroneDie|FinalHumveeDebris|CrusaderTank_CrushEffect)\b',
                   f'OCL_{N}{name}Wrack', s)
    if name in ('Hornisse', 'Transporter'):
        s = setze(setze(s, 'AttachParticleBone', 'SMOKE01'), 'OCLBlade', f'OCL_{N}{name}Rotor\n    BladesLeaveModel = Yes')
        s = ersetze(s, r'^    BladeObjectName[^\n]*\n', '')
        s = setze(s, 'FinalRubbleObject', f'{N}{name}Wrack')
    elif name in JETS:
        s = re.sub(r'^    OCL(?:InitialDeath|Secondary|HitGround)[ \t]*=[^\n]*\n', '', s, flags=re.M)
        s = setze(setze(s, 'OCLFinalBlowUp', f'OCL_{N}{name}Wrack'), 'OCLOnGroundDeath', f'OCL_{N}{name}Wrack')
        s = setze(s, 'FXFinalBlowUp', N + ('JetBomberTod' if name == 'Bomber' else 'JetJetTod'))
    elif not n:
        fehler('kein Todeseintrag gefunden')
    if name in KOERPER:
        for feld, wert in zip(('GeometryMajorRadius', 'GeometryMinorRadius', 'GeometryHeight'), KOERPER[name]):
            s = setze(s, feld, wert)
        s = ersetze(s, r'^(  GeometryIsSmall[ \t]*=)[^\n]*', r'\g<1> ' + ('No' if name in GROSS else 'Yes'))
    return s


def wracks(ini):
    """Je Fahrzeug das liegende Wrack (vom Wrack des Crusaders: gleiche Dauer, versinkt gleich) und der Eintrag, der es mit etwas Schrott hinlegt."""
    GERADE[0] = 'Wracks'
    vorlage = original(ini, 'Object', 'DeadCrusaderHulk')
    objekte, listen = '', ''
    for name, m in FAHRZEUGE.items():
        if name in ('Hornisse', 'Transporter'):          # stürzt ab: eigenes Wrack, das nach dem Aufschlag liegen bleibt; vorher fliegt der Rotor davon (beim Transporter nur Schrott)
            s = original(ini, 'Object', 'ComancheRubbleHull')
            s = ersetze(s, r'^Object[ \t]+\S+', f'Object {N}{name}Wrack')
            s = setze(s, 'Model', f'{m}E\n      ParticleSysBone = SMOKE01 SmolderingSmoke\n      ParticleSysBone = SMOKE03 SmolderingFireLarge')
            s = setze(setze(setze(setze(s, 'MinLifetime', 9000), 'MaxLifetime', 9000), 'SinkRate', 2), 'DisplayName', f'OBJECT:{N}{name}')
            objekte += dran(s, '  Shadow = SHADOW_VOLUME') + '\n'
            listen += f'ObjectCreationList OCL_{N}{name}Rotor\n' + ('''  CreateDebris
    ModelNames = JGMHRTD
    Count = 1
    Mass = 12.0
    Disposition = SEND_IT_FLYING
    DispositionIntensity = 1.4
    ParticleSystem = BuggyDebrisTireTrail
  End
''' if name == 'Hornisse' else '') + '''  CreateDebris
    ModelNames = GXMammoth_D05 GXMammoth_D06 GXMammoth_D07 GXMammoth_D08
    Count = 4
    Mass = 8.0
    Disposition = SEND_IT_FLYING
    DispositionIntensity = 0.6
  End
End

'''
            continue
        s = ersetze(vorlage, r'^Object[ \t]+\S+', f'Object {N}{name}Wrack')
        s = setze(s, 'Model', f'{m}E\n      ParticleSysBone = SMOKE01 SmolderingSmoke')
        s = dran(s, '  Shadow = SHADOW_VOLUME')
        objekte += s + '\n'
        listen += f'''ObjectCreationList OCL_{N}{name}Wrack
  CreateObject
    ObjectNames = {N}{name}Wrack
    Offset = X:0 Y:0 Z:0
    Count = 1
    Disposition = SEND_IT_FLYING
    DispositionIntensity = 0.1
  End
  CreateDebris
    ModelNames = AVScrap2 AVScrap3 AVScrap4 AVScrap5
    Offset = X:0 Y:0 Z:8
    Count = {8 if name == 'SuperMech' else 4}
    Mass = 5.0
    Disposition = SEND_IT_FLYING
    DispositionIntensity = 1.0
    BounceSound = VehicleDebris
  End
End

'''
    return objekte, listen


# Eigene Infanterie (scripts/models/mercer/soldat.py): Modell, Vorbild des Skeletts, eigenes Skelett mit denselben Bewegungen?,
# Größe. Größer gezeichnet macht ein Schritt auch mehr Weg, sonst rutschen die Füße.
INFANTERIE = {'Cyborg': ('JGMCYB', 'AIRngr', True, 1.2), 'Titan': ('JGMTIT', 'NITHNT', False, 1.45), 'Ghost': ('JGMGHO', 'AIPFDR', False, 1.2)}


def fussvolk(s, name):
    modell, vorbild, geruest, faktor = INFANTERIE[name]
    if geruest:                                          # Ranger: eigenes Skelett mit Ellenbogen und Knien
        s = re.sub(rf'\b{vorbild}_F_SKN\b', modell + 'F', s, flags=re.I)
        s = re.sub(rf'\b{vorbild}_F_SKL\.{vorbild}_F_(\w+)', rf'{modell}F_SKL.{modell}F_\1', s, flags=re.I)
        s = re.sub(rf'\b{vorbild}_SKL\.{vorbild}_(\w+)', rf'{modell}_SKL.{modell}_\1', s, flags=re.I)
    s, n = re.subn(rf'\b{vorbild}_SKN\b', modell, s, flags=re.I)
    if not n or (geruest and re.search(rf'\b{vorbild}_', s, re.I)):
        fehler(f'Modell {vorbild} nicht überall ersetzt')
    s = re.sub(r'^(\s*(?:Idle)?Animation[ \t]*=[ \t]*\S+[ \t]+)([1-9][\d.]*)', lambda m: f'{m.group(1)}{float(m.group(2)) * faktor:g}', s, flags=re.M)
    if name == 'Titan':                                  # springt nur in der geschlossenen Landekapsel ab: bis sie aufklappt, sieht man ihn nicht
        s, n = re.subn(r'^    TransitionState[ \t]*=[ \t]*TRANS_(?:Falling TRANS_Chute|Chute TRANS_Stand)\b.*?^    End[^\n]*\n', '', s, flags=re.S | re.M)
        s, m = re.subn(r'^(    ConditionState[ \t]*=[ \t]*(?:FREEFALL|PARACHUTING)[ \t]*\n).*?(^    End)', r'\g<1>      Model = NONE\n\g<2>', s, flags=re.S | re.M)
        if (n, m) != (2, 2):
            fehler(f'Titan: {n} Übergänge und {m} Zustände des Fallschirms gefunden, erwartet je 2')
    return ersetze(s, r'^(Object[^\n]*\n)', rf'\g<1>  Scale = {faktor}\n')


def einheit(ini, name):
    von, preis, zeit, leben, wo, dazu = EINHEITEN[name]
    s = grundlage(ini, von, name, preis, zeit, braucht((wo, *dazu), FREISCHALTUNG.get(name)))
    # Drohnen, bessere Ausbildung, Verbundpanzer, Schutzanzüge, Täuschkörper: Programm der normalen USA
    s = ohne_block(s, r'Behavior\s*=\s*(?:ObjectCreationUpgrade|ExperienceScalarUpgrade|MaxHealthUpgrade|ArmorUpgrade|WeaponSetUpgrade|CountermeasuresBehavior)\b')
    s = re.sub(r'^  ArmorSet[ \t]*\n[ \t]*Conditions[ \t]*=[ \t]*PLAYER_UPGRADE(?:.*\n)*?^  End\b[^\n]*\n', '', s, flags=re.M)
    s = re.sub(r'^  EnergyProduction[^\n]*\n', '', s, flags=re.M).replace(' POWERED', '')
    s = setze(s, 'CommandSet', f'{N}{name}Set')
    s = setze(setze(s, 'MaxHealth', f'{leben}.0'), 'InitialHealth', f'{leben}.0')
    s = re.sub(r'^(    SubdualDamageCap[ \t]*=)[^\n]*', lambda m: f'{m.group(1)} {leben * 2}', s, flags=re.M)

    if name == 'Cyborg':
        s = waffen_neu(s, ('None', [f'Weapon = PRIMARY {N}CyborgGewehr']))
        s = ohne_block(s, r'Behavior\s*=\s*LockWeaponCreate\b', 1)
        s = ersetze(s, r'^(  Behavior\s*=\s*SquishCollide\b[^\n]*)$', r'\1\n    OnlyTracksCrush = Yes')
        s = setze(s, 'Armor', N + 'CyborgArmor')
        s = dran(s, '  Behavior = AutoHealBehavior ModuleTag_JGHeilt\n    HealingAmount = 4\n    HealingDelay = 1000\n'
                    '    StartHealingDelay = 10000\n    StartsActive = Yes\n  End')
    elif name == 'Titan':
        s = waffen_neu(s, ('None', [f'Weapon = PRIMARY {N}TitanRail']))
        s = ohne_block(s, r'Behavior\s*=\s*(?:SpecialAbility|SpecialAbilityUpdate)\b', 2)      # der lasergelenkte Schuss
        s = setze(s, 'Armor', N + 'TitanArmor')
    elif name == 'Ghost':
        s = waffen_neu(s, ('None', [f'Weapon = PRIMARY {N}GhostGewehr']))
        s = setze(s, 'StealthForbiddenConditions', 'ATTACKING')
        s = setze(s, 'StealthDelay', 2500)
        s = setze(s, 'AutoAcquireEnemiesWhenIdle', 'Yes')           # getarnt schießt er nicht von selbst
        s = s.replace(' SCORE', ' SCORE HERO', 1)
        s = ersetze(s, r'^(  Body[ \t]*=[^\n]*\n)', r'\g<1>    ShieldOffWhileStealthed = Yes' + '\n')
        s = dran(s, f'''  MaxSimultaneousOfType = 1
  Behavior = SpecialAbility ModuleTag_JGTurm1
    SpecialPowerTemplate = SpecialAbilityJudgementGhost
    UpdateModuleStartsAttack = Yes
  End
  Behavior = SpecialAbilityUpdate ModuleTag_JGTurm2
    SpecialPowerTemplate = SpecialAbilityJudgementGhost
    StartAbilityRange = 150.0
    UnpackTime = 300
    PackTime = 300
    PreparationTime = 700
    EffectDuration = 10000
    DisableFXParticleSystem = DisabledEffectBinaryShower0
    SpecialObject = JudgementGhostStrahl
    PrepSoundLoop = BlackLotusPrepLoop
    TriggerSound = BlackLotusTrigger
  End''')
    elif name == 'Zecke':
        s = zecke(ini, s)
    elif name == 'Vanguard':
        s = waffen_neu(s, ('None', [f'Weapon = PRIMARY {N}VanguardKanone']))
    elif name == 'Phantom':
        s = waffen_neu(s, ('None', [f'Weapon = PRIMARY {N}PhantomLaser']))
        s = re.sub(r'^    DisabledTypesToProcess[^\n]*\n', '', s, flags=re.M)
        s = setze(s, 'Locomotor', f'SET_NORMAL {N}PhantomLocomotor')
        s = dran(s, '  ImmuneToMines = Yes')
    elif name == 'Laserfahrzeug':
        s = waffen_neu(s, ('None', [f'Weapon = PRIMARY {N}LaserBoden', f'Weapon = SECONDARY {N}LaserZielLuft']))
        s = setze(s, 'PayloadTemplateName', N + 'LaserTurm')
    elif name == 'Naniten':
        s = ohne_block(s, r'WeaponSet\b', 1)
        s = ohne_block(s, r'Behavior\s*=\s*(?:CleanupHazardUpdate|CleanupAreaPower|TransportContain)\b', 3)
        s = ohne_block(s, r'Behavior\s*=\s*AutoHealBehavior\s+ModuleTag_22\b', 1)              # heilt keine Infanterie
        s = tausche_block(s, r'Behavior\s*=\s*TransportAIUpdate\b', '  Behavior = AIUpdateInterface ModuleTag_05\n    AutoAcquireEnemiesWhenIdle = No\n  End')
        s = ersetze(s, r'^(    SkipSelfForHealing = Yes)$', r'\1\n    ShieldCharge = 10%\n    ExpelsParasites = Yes')
        s = s.replace(' TRANSPORT\n', '\n')
    elif name == 'Artillerie':
        s = waffen_neu(s, ('None', [f'Weapon = PRIMARY {N}ArtillerieRail']))
        s = tausche_block(s, r'Behavior\s*=\s*AIUpdateInterface\b', '''  Behavior = DeployStyleAIUpdate ModuleTag_03
    Turret
      TurretTurnRate = 90
      TurretPitchRate = 60
      AllowsPitch = Yes
      ControlledWeaponSlots = PRIMARY
      InitiallyDisabled = Yes
    End
    AutoAcquireEnemiesWhenIdle = Yes
    PackTime = 1500
    UnpackTime = 2000
    TurretsFunctionOnlyWhenDeployed = Yes
    TurretsMustCenterBeforePacking = Yes
  End''')
    elif name == 'Zenit':
        s = waffen_neu(s, ('None', [f'Weapon = PRIMARY {N}ZenitFlak']))
        s = ohne_block(s, r'Behavior\s*=\s*PointDefenseLaserUpdate\b', 1)
        s = tausche_block(s, r'Behavior\s*=\s*AIUpdateInterface\b', '''  Behavior = AIUpdateInterface ModuleTag_03
    Turret
      TurretTurnRate = 150
      TurretPitchRate = 120
      AllowsPitch = Yes
      NaturalTurretPitch = 25
      FiresWhileTurning = Yes
      ControlledWeaponSlots = PRIMARY
    End
    AutoAcquireEnemiesWhenIdle = Yes
    MoodAttackCheckRate = 100
  End''')          # beim Fahren verliert jeder Turm nach dem Schuss sein Ziel; ohne diesen Takt sucht er erst nach 2 s neu
        s = setze(s, 'Locomotor', f'SET_NORMAL {N}ZenitLocomotor')
        s = setze(setze(s, 'VisionRange', 320), 'ShroudClearingRange', 340)
        s = s.replace(' SCORE', ' SCORE HUGE_VEHICLE', 1)
    elif name == 'Goliath':
        # Der Ausgleich für seine Stärke: Der Turm braucht 7 s für eine halbe Drehung, der Schild deckt nur die vordere Hälfte der Wanne, gegen Flugzeuge ist er wehrlos.
        s = waffen_neu(s, ('None', [f'Weapon = PRIMARY {N}GoliathRail']))
        s = ohne_block(s, r'Behavior\s*=\s*PointDefenseLaserUpdate\b', 1)
        s = tausche_block(s, r'Behavior\s*=\s*AIUpdateInterface\b', '''  Behavior = AIUpdateInterface ModuleTag_03
    Turret
      TurretTurnRate = 25
      TurretPitchRate = 30
      AllowsPitch = Yes
      ControlledWeaponSlots = PRIMARY
    End
    AutoAcquireEnemiesWhenIdle = Yes
    MoodAttackCheckRate = 250
  End''')
        s = setze(s, 'Locomotor', f'SET_NORMAL {N}GoliathLocomotor')
        s = setze(setze(s, 'CrusherLevel', 3), 'CrushableLevel', 3)
        s = setze(setze(s, 'VisionRange', 210), 'ShroudClearingRange', 240)
        s = setze(setze(s, 'SoundMoveStart', 'OverlordTankMoveStart'), 'SoundMoveStartDamaged', 'OverlordTankMoveStart')
        s = s.replace(' SCORE', ' SCORE HUGE_VEHICLE', 1)
    elif name == 'Sonne':
        # Der Strahl fällt senkrecht vom Himmel, darum braucht er kein Rohr: Der Turm ist der Kranz mit der Zieloptik.
        s = waffen_neu(s, ('None', [f'Weapon = PRIMARY {N}SonneStrahl']))
        s = tausche_block(s, r'Behavior\s*=\s*AIUpdateInterface\b', '''  Behavior = DeployStyleAIUpdate ModuleTag_03
    Turret
      TurretTurnRate = 70
      ControlledWeaponSlots = PRIMARY
      InitiallyDisabled = Yes
    End
    AutoAcquireEnemiesWhenIdle = Yes
    PackTime = 2500
    UnpackTime = 2500
    TurretsFunctionOnlyWhenDeployed = Yes
    TurretsMustCenterBeforePacking = Yes
  End''')
        s = setze(s, 'Locomotor', f'SET_NORMAL {N}SonneLocomotor')
        s = setze(setze(s, 'VisionRange', 200), 'ShroudClearingRange', 230)
        s = setze(s, 'TransportSlotCount', 0)
        s = s.replace(' SCORE', ' SCORE HUGE_VEHICLE', 1)
    elif name == 'Hagel':
        # Nagelt beim Zielen ein Muster aus 24 Waben auf den Boden (SwarmLauncherUpdate). Wer rechtzeitig wegfährt, wird nicht getroffen.
        s = waffen_neu(s, ('None', [f'Weapon = PRIMARY {N}HagelSalve']))
        s = tausche_block(s, r'Behavior\s*=\s*AIUpdateInterface\b', '''  Behavior = DeployStyleAIUpdate ModuleTag_03
    Turret
      TurretTurnRate = 70
      ControlledWeaponSlots = PRIMARY
      InitiallyDisabled = Yes
    End
    AutoAcquireEnemiesWhenIdle = Yes
    MoodAttackCheckRate = 250
    PackTime = 3000
    UnpackTime = 3000
    TurretsFunctionOnlyWhenDeployed = Yes
    TurretsMustCenterBeforePacking = Yes
  End''')
        s = setze(s, 'Locomotor', f'SET_NORMAL {N}HagelLocomotor')
        s = setze(setze(s, 'VisionRange', 200), 'ShroudClearingRange', 230)
        s = setze(s, 'TransportSlotCount', 0)
        s = s.replace(' SCORE', ' SCORE HUGE_VEHICLE', 1)
        s = dran(s, '  Behavior = SwarmLauncherUpdate ModuleTag_JGWaben\n' + ''.join(f'    Cell = X:{x:.2f} Y:{y:.2f}\n' for x, y in WABEN)
                 + f'    LeadTime = 1900\n    ScanBeam = {N}StrahlDuenn\n    ScanBone = ZIELER\n    CellRadius = {WABEN_TEILUNG}\n' + wabenbild('    ', 35, 70) + '  End')
    elif name == 'Traeger':
        # Er selbst hat keine Waffe: Die Insassen schießen aus den acht Ständen (FIREPOINT01 bis 08). Mit ihnen an Bord nimmt er Angriffsbefehle an.
        s = waffen_neu(s, ('None', []), ('PLAYER_UPGRADE', [f'Weapon = PRIMARY {N}TraegerInsassen']))
        s = tausche_block(s, r'Behavior\s*=\s*TransportAIUpdate\b', '''  Behavior = TransportAIUpdate ModuleTag_03
    AutoAcquireEnemiesWhenIdle = Yes
    MoodAttackCheckRate = 250
  End''')
        s = tausche_block(s, r'Behavior\s*=\s*TransportContain\b', '''  Behavior = TransportContain ModuleTag_05
    PassengersAllowedToFire = Yes
    ArmedRidersUpgradeMyWeaponSet = Yes
    Slots = 8
    DamagePercentToUnits = 50%
    AllowInsideKindOf = INFANTRY
    ExitDelay = 150
    NumberOfExitPaths = 3
    GoAggressiveOnExit = Yes
  End''')
        s = re.sub(r'^    OCL[ \t]*=[ \t]*INITIAL[ \t]+OCL_InitialHumveeDebris[^\n]*\n', '', s, flags=re.M)
        s = re.sub(r'^  UpgradeCameo\d[ \t]*=[^\n]*\n', '', s, flags=re.M)
        s = setze(s, 'Locomotor', f'SET_NORMAL {N}TraegerLocomotor')
        s = setze(setze(s, 'VisionRange', 170), 'ShroudClearingRange', 300)
        s = setze(s, 'TransportSlotCount', 10)
    elif name == 'Fressdrohne':
        # Von der Wachdrohne bleibt der Körper. Sie springt ihr Ziel an, bohrt sich ein und frisst Fahrzeuge von innen auf (DevourUpdate).
        # Umgeschaltet hält ihr Strahl Fahrzeuge fest. Von selbst nimmt sie immer den Sprung.
        s = waffen_neu(s, ('None', [f'Weapon = PRIMARY {N}FressdrohneSprung', f'Weapon = SECONDARY {N}FressdrohneLaehmstrahl', 'AutoChooseSources = SECONDARY NONE']))
        s = ohne_block(s, r'Behavior\s*=\s*(?:StealthUpdate|StealthDetectorUpdate)\b', 2)
        s = re.sub(r'^  UpgradeCameo\d[ \t]*=[^\n]*\n', '', s, flags=re.M)
        s = tausche_block(s, r'Behavior\s*=\s*DeployStyleAIUpdate\b', '''  Behavior = AIUpdateInterface ModuleTag_04
    AutoAcquireEnemiesWhenIdle = Yes
    MoodAttackCheckRate = 500
  End''')
        s = dran(s, f'''  Behavior = DevourUpdate ModuleTag_JGFrisst
    LeapTime = 500
    BoreTime = 700
    DropTime = 300
    LeapHeight = 14
    DamagePerSecond = 45
    PulseTime = 200
    BiteWeapon = {N}FressdrohneBiss
    LeapFX = {N}FressdrohneSprung
    BoreFX = {N}FressdrohneBohrt
    BoreEffectTime = 100
    EnterFX = {N}FressdrohneEintritt
    EatFX = {N}FressdrohneFrisst
    LeaveFX = {N}FressdrohneHeraus
    EffectTime = 330
    EatSound = JGFressen
  End''')
        s = setze(s, 'Locomotor', f'SET_NORMAL {N}FressdrohneLocomotor')
        s = setze(setze(s, 'VisionRange', 170), 'ShroudClearingRange', 200)
        s = setze(s, 'IsTrainable', 'Yes')
    elif name in ('Atlas', 'SuperMech'):
        s = laeufer(s, name)
    elif name == 'Hornisse':
        # Kinnkanone gegen Infanterie dreht frei. Für die Raketen dreht sich der Hubschrauber selbst: Ein Turm, der sich nicht drehen kann, darf auch im Flug schießen.
        s = waffen_neu(s, ('None', [f'Weapon = PRIMARY {N}HornissePuls', 'PreferredAgainst = PRIMARY INFANTRY', 'AutoChooseSources = PRIMARY FROM_PLAYER FROM_SCRIPT FROM_AI',
                                    f'Weapon = SECONDARY {N}HornisseRakete', 'PreferredAgainst = SECONDARY VEHICLE STRUCTURE', 'AutoChooseSources = SECONDARY FROM_PLAYER FROM_SCRIPT FROM_AI']))
        s = tausche_block(s, r'Behavior\s*=\s*JetAIUpdate\b', '''  Behavior = JetAIUpdate ModuleTag_06
    MinHeight = 5
    NeedsRunway = No
    KeepsParkingSpaceWhenAirborne = No
    AutoAcquireEnemiesWhenIdle = Yes
    MoodAttackCheckRate = 250
    Turret
      TurretTurnRate = 220
      TurretPitchRate = 160
      AllowsPitch = Yes
      NaturalTurretPitch = -8
      FirePitch = -25
      MinPhysicalPitch = -75
      FiresWhileTurning = Yes
      SharesTargets = Yes
      ControlledWeaponSlots = PRIMARY
    End
    AltTurret
      TurretTurnRate = 0
      TurretPitchRate = 0
      SharesTargets = Yes
      ControlledWeaponSlots = SECONDARY
    End
  End''')
    elif name == 'Raptor':
        s = waffen_neu(s, ('None', [f'Weapon = PRIMARY {N}RaptorRakete']))
    elif name == 'Abfangjaeger':
        s = waffen_neu(s, ('None', [f'Weapon = PRIMARY {N}JaegerRakete']))
        s = ohne_block(s, r'Behavior\s*=\s*(?:PointDefenseLaserUpdate|StealthDetectorUpdate)\b', 3)
    elif name == 'Bomber':
        s = waffen_neu(s, ('None', [f'Weapon = PRIMARY {N}PlasmaBombe']))

    if name in INFANTERIE:
        s = fussvolk(eigenes_bild(s, name), name)
    if name in FAHRZEUGE:
        s = fahrzeug(eigenes_bild(s, name), name)

    # Der Schild, den jede Einheit einzeln kauft. Ohne ProductionUpdate kann eine Einheit nichts kaufen.
    s = ersetze(s, r'^(  Body[ \t]*=[ \t]*ActiveBody\b[^\n]*\n)', lambda m: m.group(1) + SCHILD + ('    ShieldArc = 180\n' if name == 'Goliath' else ''))
    s = dran(s, '  Behavior = ShieldUpgrade ModuleTag_JGSchild\n    TriggeredBy = Upgrade_JudgementMercerSchild\n  End')
    if not bloecke(s, r'Behavior\s*=\s*ProductionUpdate\b'):
        s = dran(s, '  Behavior = ProductionUpdate ModuleTag_JGKauf\n    MaxQueueEntries = 1\n  End')
    return s + '\n\n'


def zecke(ini, s):
    """Der Ablauf (hinlaufen, anklammern) kommt vom Terroristen, alles Sichtbare und Hörbare von der Wachdrohne der USA."""
    d = original(ini, 'Object', 'AmericaVehicleSentryDrone')
    s = waffen_neu(s, ('None', [f'Weapon = PRIMARY {N}ZeckeHaften']))
    s = ohne_block(s, r'Behavior\s*=\s*(?:FireWeaponWhenDeadBehavior|ConvertToCarBombCrateCollide|SlowDeathBehavior|PoisonedBehavior|CommandButtonHuntUpdate)\b')
    s = ohne_block(s, r'Draw\b', 1)
    s = ohne_block(s, r'UnitSpecificSounds\b')
    s = re.sub(r'^[ \t]*(?:Voice|Sound)\w*[ \t]*=[^\n]*\n', '', s, flags=re.M)
    teile = [fahrzeugbild('Zecke').strip('\n') + '\n'] + bloecke(d, r'UnitSpecificSounds\b')
    teile += ['  ' + z.strip() + '\n' for z in re.findall(r'^  (?:Voice|Sound)\w*[ \t]*=[^\n]*', d, re.M)]
    tode = bloecke(d, r'Behavior\s*=\s*(?:SlowDeathBehavior|FXListDie)\b')
    if len(tode) < 2:
        fehler('Wachdrohne: Tode nicht gefunden')
    teile += [re.sub(r'ModuleTag_\w+', f'ModuleTag_JGTod{i}', re.sub(r'^    OCL[ \t]*=[^\n]*\n', '', t, flags=re.M), count=1) for i, t in enumerate(tode)]
    for feld in ('SelectPortrait', 'ButtonImage'):
        s = setze(s, feld, EIGENE_BILDER['Zecke'])
    s = setze(s, 'Armor', 'SentryDroneArmor')
    s = s.replace(' SALVAGER', ' NO_GARRISON', 1)
    return dran(s, ''.join(teile) + '''  Behavior = StealthUpdate ModuleTag_JGTarn
    StealthDelay = 1000
    StealthForbiddenConditions = NONE
    FriendlyOpacityMin = 30.0%
    FriendlyOpacityMax = 80.0%
    PulseFrequency = 500
    InnateStealth = Yes
  End''')


def laeufer(s, name):
    """Atlas und Super-Mech: zertreten auch Fahrzeuge, ein Laser schießt anfliegende Raketen ab (Paladin)."""
    gross = name == 'SuperMech'
    zeilen = [f'Weapon = PRIMARY {N}{name}Plasma']
    if gross:
        zeilen += [f'Weapon = SECONDARY {N}SuperMechRakete', 'PreferredAgainst = SECONDARY AIRCRAFT']
        s = ersetze(s, r'^(      ControlledWeaponSlots[ \t]*=[ \t]*PRIMARY)[ \t]*$', r'\1 SECONDARY')
        s = dran(s, '  MaxSimultaneousOfType = 1')
        s = setze(s, 'TransportSlotCount', 0)
    s = waffen_neu(s, ('None', zeilen))
    s = ersetze(s, r'^    SecondaryTargetTypes[^\n]*\n', '')
    s = setze(setze(s, 'CrusherLevel', 3), 'CrushableLevel', 3)
    s = setze(s, 'TurretTurnRate', 60 if gross else 100)
    s = setze(s, 'Locomotor', f'SET_NORMAL {N}{name}Locomotor')
    s = s.replace(' SCORE', ' SCORE HUGE_VEHICLE', 1)
    return s


def gebaeude(ini, name):
    von, preis, zeit, strom, voraus = GEBAEUDE[name]
    s = grundlage(ini, von, name, preis, zeit, braucht(voraus))
    s = setze(s, 'EnergyProduction', strom)
    if name == 'Reaktor':
        s = ersetze(s, r'^(  ButtonImage[ \t]*=[^\n]*\n)', r'\1  UpgradeCameo1 = Upgrade_AmericaAdvancedControlRods' + '\n')
    if re.search(r'^  CommandSet[ \t]*=', s, re.M):
        s = setze(s, 'CommandSet', f'{N}{name}Set')
    else:
        s = ersetze(s, r'^(  BuildCost[^\n]*\n)', rf'\g<1>  CommandSet = {N}{name}Set' + '\n')
    if name == 'Reaktor':
        s = eigenes_bild(s, 'Reaktor')
        s = eigenes_modell(s, 'JGMREA', 22, 30, 40, RAUCH, dampf=(('DAMPF01', 'SteamVent'), ('DAMPF02', 'SteamVent')), ausbau=True)
    elif name == 'Zentrale':
        s = eigenes_bild(s, 'Zentrale')
        # Modul 4 öffnet und schließt das Tor, 5 bis 7 sind Gerüst und Kran
        s = eigenes_modell(s, 'JGMZEN', 60, 70, 49, RAUCH, geruest=(4, 5, 6, 7))
        s = re.sub(r'\bABBtCmdHQ_A7[DE]?\b', 'JGMZENT', s)
        # Alle Generalsfähigkeiten der normalen USA hinaus, dafür die eigenen
        s = ohne_block(s, r'Behavior\s*=\s*(?:OCLSpecialPower|SpecialAbility|SpectreGunshipDeploymentUpdate|GrantScienceUpgrade)\b')
        s = dran(s, '''  Behavior = TakeoverSpecialPower ModuleTag_JGVirus
    SpecialPowerTemplate = JudgementOverlordVirus
    FieldRadius = 100
    WarningTime = 3000
    TakeoverTime = 15000
    MaxTargets = 3
  End
  Behavior = OCLSpecialPower ModuleTag_JGScan
    SpecialPowerTemplate = JudgementSystemScan
    OCL = OCL_JudgementSystemScan
    CreateLocation = CREATE_AT_LOCATION
  End
  Behavior = OCLSpecialPower ModuleTag_JGAbwurf
    SpecialPowerTemplate = JudgementExosuitAbwurf
    OCL = OCL_JudgementExosuitAbwurf
    CreateLocation = CREATE_AT_EDGE_NEAR_SOURCE
    OCLAdjustPositionToPassable = Yes
  End''')
    elif name == 'Kaserne':
        s = eigenes_modell(eigenes_bild(s, name), 'JGMKAS', 55, 45, 20, RAUCH)
    elif name in ('Waffenfabrik', 'Schwerfabrik'):
        modell = 'JGMWAF' if name == 'Waffenfabrik' else 'JGMSWF'
        # Modul 2 ist das Tor, 3 die Roboterarme (im Original ein Kran), 5 das Warnlicht bei Fertigstellung, 6 bis 8 Gerüst und Kran
        s = eigenes_modell(eigenes_bild(s, name), modell, 53, 60, 40, RAUCH, geruest=(2, 3, 5, 6, 7, 8), dampf=(('DAMPF01', 'SteamVent'), ('DAMPF02', 'SteamVent')))
        s = re.sub(r'\bABWarFact_A8[DE]?\b', modell + 'T', s)
        s = re.sub(r'\bABWarFact_A2\b', modell + 'W', s)
        s = tausche_block(s, r'Draw\s*=\s*W3DModelDraw ModuleTag_03\b', ROBOTERARME[modell])
    elif name == 'Nachschub':
        s = setze(s, 'SpawnTemplateName', N + 'Transporter')
        # Transporter steigen vom Landeplatz auf, nicht aus der Gebäudemitte: Dort läuft das Förderband
        s = ersetze(s, r'^(    UnitCreatePoint[ \t]*=)[^\n]*', r'\g<1> X: 20.2  Y: -16.0  Z:0.0')
        s = eigenes_modell(eigenes_bild(s, name), 'JGMNAS', 46, 48, 24, RAUCH)
    elif name == 'Flugplatz':
        # Modul 2 sind die Warnlichter beim Bauen, 3 bis 6 die vier Hangartore, 7 bis 9 Gerüst und Kran
        marken = re.findall(r'^    ExtraPublicBone[^\n]*\n', s, re.M)
        if len(marken) != 17:
            fehler(f'Flugplatz: {len(marken)} öffentliche Knochen statt 17')
        s = eigenes_modell(eigenes_bild(s, name), 'JGMFLU', 112, 74, 25, RAUCH, geruest=(2, 3, 4, 5, 6, 7, 8, 9))
        s = ersetze(s, r'^(  Draw = W3DModelDraw ModuleTag_01\n)', lambda m: m.group(1) + ''.join(marken))
        for alt, neu in (('A7', '1'), ('A8', '2'), ('A2', '3'), ('A3', '4'), ('A9', 'W')):
            s = re.sub(rf'\bABArFrcCmd_{alt}\b', 'JGMFLU' + neu, s)
    elif name == 'Strategiezentrum':
        # CIA-Aufklärung: dafür hat Mercer den System-Scan. Die drei Schlachtpläne bleiben.
        s = ohne_block(s, r'Behavior\s*=\s*(?:SpyVisionSpecialPower|SpyVisionUpdate)\b', 2)
        # Modul 2 bis 4 sind Gerüst und Kran, 5 bis 9 die Aufbauten der drei Schlachtpläne
        s = eigenes_modell(eigenes_bild(s, name), 'JGMSTR', 62, 44, 24, RAUCH, geruest=range(2, 10))
        for alt, neu in (('A1', '1'), ('A8', 'K'), ('A7', 'W'), ('A2', '2'), ('A3', '3')):
            s = re.sub(rf'\bABStrategy_{alt}\b', 'JGMSTR' + neu, s)
        s = re.sub(r'^(\s*(?:Hide|Show)SubObject\s*=\s*)Chassis[ \t]*$', r'\g<1>RUMPF01A', s, flags=re.M)
        s = ersetze(s, r'^      WeaponMuzzleFlash[^\n]*\n', '      WeaponFireFXBone = PRIMARY Muzzle\n')
        # Wall und Radar stehen im Modell ausgefahren: auf der Baustelle das erste Bild (eingefahren) zeigen
        s, zahl = re.subn(r'^(\s*Model\s*=\s*(JGMSTR[W2])\s*\n)(\s*Flags\s*=\s*)(ADJUST_HEIGHT)', r'\1      Animation = \2.\2\n      AnimationMode = MANUAL\n\3START_FRAME_FIRST \4', s, flags=re.M)
        if zahl != 2:
            fehler(f'Strategiezentrum: {zahl} Baustellenzustände statt 2')
    elif name == 'RailgunTurm':
        s = waffen_neu(s, ('None', [f'Weapon = PRIMARY {N}TurmRail']))
        s = ohne_block(s, r'Behavior\s*=\s*AssistedTargetingUpdate\b', 1)
        s = setze(setze(s, 'ControlledWeaponSlots', 'PRIMARY'), 'GroundUnitPitch', 0)
        s = setze(s, 'NaturalTurretPitch', 0)
        s = eigenes_modell(eigenes_bild(s, name), 'JGMRAG', 12, 1, 14, RAUCH_KLEIN, geruest=(2, 3), turm=turmknochen('PRIMARY'))
    elif name == 'PhalanxTurm':
        s = waffen_neu(s, ('None', [f'Weapon = PRIMARY {N}PhalanxBoden', f'Weapon = SECONDARY {N}PhalanxLuft',
                                    'PreferredAgainst = PRIMARY INFANTRY', 'PreferredAgainst = SECONDARY BALLISTIC_MISSILE AIRCRAFT']))
        s = ohne_block(s, r'Behavior\s*=\s*AssistedTargetingUpdate\b', 1)
        s = setze(s, 'ControlledWeaponSlots', 'PRIMARY SECONDARY')
        s = eigenes_modell(eigenes_bild(s, name), 'JGMPHA', 12, 1, 14, RAUCH_KLEIN, geruest=(2, 3), turm=turmknochen('PRIMARY', 'SECONDARY'))
    elif name == 'Schildkuppel':
        s = ohne_block(s, r'Behavior\s*=\s*(?:PowerPlantUpgrade|PowerPlantUpdate)\b', 2)
        s = ersetze(s, r'^  EnergyBonus[^\n]*\n', '')
        s = s.replace(' FS_POWER', ' POWERED', 1)
        s = setze(setze(s, 'MaxHealth', '1500.0'), 'InitialHealth', '1500.0')
        s = ersetze(s, r'^(  VoiceSelect[ \t]*=)[^\n]*', r'\g<1> StrategyCenterSelect')
        s = eigenes_bild(s, 'Schildkuppel')
        s = eigenes_modell(s, 'JGMKUP', 22, 22, 34, RAUCH)
        s = dran(s, '''  Behavior = ShieldDomeUpdate ModuleTag_JGHuelle
    DomeRadius = 160
    DomeStrength = 5000
    RechargeDelay = 6000
    RechargeTime = 40000
    RestartAt = 30%
  End''')
    elif name == 'Serverfarm':
        s = ohne_block(s, r'Behavior\s*=\s*OCLUpdate\b', 1)
        s = eigenes_modell(eigenes_bild(s, name), 'JGMSRV', 27, 27, 20, RAUCH, geruest=(2, 3))
        s = dran(s, '  Behavior = PowerIncomeUpdate ModuleTag_JGFarm\n    PayInterval = 2000\n    MaxPower = 10\n    MoneyPerPower = 2\n  End')
    elif name == 'Kuppelgenerator':
        s = ohne_block(s, r'Behavior\s*=\s*(?:SpecialAbility|ParticleUplinkCannonUpdate)\b', 2)
        s = eigenes_modell(eigenes_bild(s, name), 'JGMAEG', 64, 38, 38, RAUCH, geruest=(2, 3, 4, 5))
        s = ersetze(s, r'^\s*OCL\s*=\s*INITIAL OCL_SDILinkLasers[^\n]*\n', '')      # die blauen Strahlen der Partikelkanone
        s = tausche_block(s, r'Draw\s*=\s*W3DModelDraw ModuleTag_02\b', knospe())
        s = dran(s, '''  Behavior = DomeSpecialPower ModuleTag_JGKuppel
    SpecialPowerTemplate = JudgementAegisDome
    DomeRadius = 150
    DomeDuration = 45000
    EnemyCommandCenterGap = 100
  End''')
    return s + '\n\n'


def hilfsobjekte(ini):
    """Der Aufbau des Laserfahrzeugs, die angeklammerte Zecke und die Laserstrahlen in der Farbe des Spielers."""
    GERADE[0] = 'Hilfsobjekte'
    s = original(ini, 'Object', 'AmericaTankAvengerLaserTurret')
    s = ersetze(s, r'^Object[ \t]+\S+', f'Object {N}LaserTurm')
    s = re.sub(r'^  UpgradeCameo\d[ \t]*=[^\n]*\n', '', s, flags=re.M)
    s = waffen_neu(s, ('None', [f'Weapon = PRIMARY {N}LaserLuft', f'Weapon = SECONDARY {N}LaserLuft2']))
    s = setze(s, 'Model', 'JGMLAT', 2)
    s = ersetze(s, r'^(    ConditionState = REALLYDAMAGED[^\n]*\n\s*Model[ \t]*=)[^\n]*', r'\g<1> JGMLATD')
    aus = s + '\n\n'
    s = original(ini, 'Object', 'AmericaParachute')         # Landekapsel des Exosuit-Abwurfs: verhält sich wie ein Fallschirm, fällt schneller, bleibt aufgeklappt liegen
    s = ersetze(s, r'^Object[ \t]+\S+', f'Object {N}Kapsel')
    s = tausche_block(s, r'Draw\s*=\s*W3DModelDraw ModuleTag_01\b', '  Draw = W3DModelDraw ModuleTag_01\n    OkToChangeModelColor = Yes\n    ParticlesAttachedToAnimatedBones = Yes\n    ConditionState = NONE\n      Model = JGMKAP\n'
                      + ''.join(f'      ParticleSysBone = SCHUB{i:02d} {N}Kapsel{t}\n' for i in range(1, 5) for t in ('Schub', 'Duese')) + f'      ParticleSysBone = BODEN {N}KapselGlut\n      ParticleSysBone = BODEN {N}KapselFahne\n    End\n  End')
    s = ersetze(s, r'^(  Locomotor = SET_NORMAL)[^\n]*', rf'\g<1> {N}KapselLocomotor')
    for feld, wert in (('PitchRateMax', 8), ('RollRateMax', 8), ('ParachuteOpenDist', '2.0'), ('ParachuteOpenSound', 'JGSonneLaden'), ('SinkDelay', 0), ('SinkRate', 0), ('DestructionDelay', f'0\n    FX = INITIAL {N}KapselAufschlag\n    OCL = INITIAL OCL_{N}Kapsel')):
        s = setze(s, feld, wert)
    aus += s + '\n\n'
    s = original(ini, 'Object', 'DeadCrusaderHulk')         # die gelandete Kapsel klappt auf, bleibt 15 s liegen und versinkt; niemand stößt an ihr an
    s = ersetze(s, r'^Object[ \t]+\S+', f'Object {N}KapselOffen')
    s = setze(s, 'Model', 'JGMKAP\n      Animation = JGMKAP.JGMKAP\n      AnimationMode = ONCE')
    for feld, wert in (('MinLifetime', 15000), ('MaxLifetime', 15000), ('KillWhenRestingOnGround', 'No'), ('SinkRate', 3)):
        s = setze(s, feld, wert)
    s = ersetze(s, r'^(  Draw = W3DModelDraw ModuleTag_01[^\n]*)', r'\g<1>\n    OkToChangeModelColor = Yes')
    aus += dran(s, '  Shadow = SHADOW_VOLUME') + '\n\n'
    teile = {'Vanguard': ('Pfeil', 'Hof', 'Spur')}
    for wer in ('Atlas', 'SuperMech', 'Vanguard'):                      # Plasmakugeln: fliegen wie eine Panzergranate, bestehen aber nur aus Licht (von der Zenit-Granate bleibt nur der Knochen)
        s = original(ini, 'Object', 'GenericTankShell')
        s = ersetze(s, r'^Object[ \t]+\S+', f'Object {N}{wer}Kugel')
        s = setze(s, 'Model', 'JGMZNG\n      HideSubObject = LICHT00A SCHWEIF\n' + ''.join(f'      ParticleSysBone = SCHWEIF {N}{wer}{t}\n' for t in teile.get(wer, ('Kugel', 'Herz', 'Hof', 'Bogen', 'Schweif', 'Funkeln'))).rstrip())
        aus += ersetze(s, r'^(  Draw = W3DModelDraw ModuleTag_01[^\n]*)', r'\g<1>\n    OkToChangeModelColor = Yes') + '\n\n'
    s = original(ini, 'Object', 'PatriotMissile')           # Granate des Zenit: keine Rakete, darum lenken Täuschkörper und Raketenabwehr sie nicht ab
    s = ersetze(s, r'^Object[ \t]+\S+', f'Object {N}ZenitGranate')
    s = ersetze(s, r'^(  KindOf[ \t]*=)[^\n]*', r'\g<1> PROJECTILE')
    s = tausche_block(s, r'Draw\s*=\s*W3DModelDraw ModuleTag_01\b', f'''  Draw = W3DModelDraw ModuleTag_01
    OkToChangeModelColor = Yes
    ConditionState = NONE
      Model = JGMZNG
      ParticleSysBone = SCHWEIF {N}ZenitSpurrauch
    End
  End''')
    s = tausche_block(s, r'Behavior\s*=\s*MissileAIUpdate\b', '''  Behavior = MissileAIUpdate ModuleTag_05
    TryToFollowTarget = Yes
    FuelLifetime = 1500
    DetonateOnNoFuel = Yes
    DetonateOnTargetGone = Yes
    UseWeaponSpeed = Yes
    IgnitionDelay = 0
    DistanceToTravelBeforeTurning = 5
    DistanceToTargetForLock = 100
  End''')
    aus += setze(s, 'Locomotor', f'SET_NORMAL {N}ZenitGranateLocomotor') + '\n\n'
    s = original(ini, 'Object', 'ComancheAntiTankMissile')  # Plasmarakete der Hornisse: startet schräg nach außen und zieht im Bogen aufs Ziel
    s = ersetze(s, r'^Object[ \t]+\S+', f'Object {N}HornisseGeschoss')
    s = ersetze(s, r'^      Model = UVRockBug_m[^\n]*\n', f'      Model = JGMHRM\n      ParticleSysBone = SCHWEIF {N}HornisseGlut\n')
    s = tausche_block(s, r'Behavior\s*=\s*MissileAIUpdate\b', '''  Behavior = MissileAIUpdate ModuleTag_07
    TryToFollowTarget = Yes
    FuelLifetime = 3500
    DetonateOnNoFuel = Yes
    InitialVelocity = 110
    IgnitionDelay = 0
    DistanceToTravelBeforeTurning = 22
    DistanceToTargetForLock = 40
  End''')
    aus += setze(s, 'Locomotor', f'SET_NORMAL {N}HornisseGeschossLocomotor') + '\n\n'
    # Plasmarakete des Hagels: Magnete werfen sie hoch, oben zündet sie, wartet über ihrer Wabe und stürzt mit allen anderen zugleich
    s = original(ini, 'Object', 'ComancheAntiTankMissile')
    s = ersetze(s, r'^Object[ \t]+\S+', f'Object {N}HagelRakete')
    s = ersetze(s, r'^      Model = UVRockBug_m[^\n]*\n', f'      Model = JGMHRM\n      ParticleSysBone = SCHWEIF {N}HagelGlut\n')
    s = ohne_block(s, r'Behavior\s*=\s*PhysicsBehavior\b', 1)
    s = ersetze(s, r'^  Locomotor[ \t]*=[^\n]*\n', '')
    aus += tausche_block(s, r'Behavior\s*=\s*MissileAIUpdate\b', f'''  Behavior = SwarmRocketUpdate ModuleTag_07
    RiseTime = 500
    FlyTime = 1200
    TurnTime = 350
    DiveTime = 400
    RiseHeight = 42
    Curve = 150
    HoverHeight = 105
    HoverBack = 45
    WaveSpeed = 600
    IgniteFX = {N}HagelZuendung
    DiveFX = {N}HagelSturz
    CellRadius = {WABEN_TEILUNG}
{wabenbild('    ', 60, 100)}  End''') + '\n\n'
    for name, modell, teile in (('Raptor', 'JGMHRM', ('IonGlut',)), ('Jaeger', 'AVRaptor_M', ('LuftRauch',))):
        s = ersetze(original(ini, 'Object', 'RaptorJetMissile'), r'^Object[ \t]+\S+', f'Object {N}{name}Geschoss')
        aus += setze(s, 'Model', modell + ''.join(f'\n      ParticleSysBone = None {N}Jet{t}' for t in teile)) + '\n\n'
    s = ersetze(original(ini, 'Object', 'AuroraBomb'), r'^Object[ \t]+\S+', f'Object {N}BomberGeschoss')
    aus += setze(s, 'Model', 'JGMHRM' + ''.join(f'\n      ParticleSysBone = None {N}Jet{t}' for t in ('BombeKern', 'BombeWeiss', 'BombeBogen', 'BombeSchweif'))) + '\n\n'
    s = original(ini, 'Object', 'TNTStickyBomb')
    s = ersetze(s, r'^Object[ \t]+\S+', f'Object {N}ZeckeHaftet')
    s = tausche_block(s, r'Behavior\s*=\s*StickyBombUpdate\b', '''  Behavior = StickyBombUpdate ModuleTag_03
    OffsetZ = -1.5
    HullHeight = 1.0
  End''')
    s = dran(s, f'''  Draw = W3DModelDraw ModuleTag_JGBild
    OkToChangeModelColor = Yes
    ParticlesAttachedToAnimatedBones = Yes
    ConditionState = NONE
      Model = JGMZEC
      Animation = JGMZEC_K.JGMZEC_K
      AnimationMode = LOOP
      ParticleSysBone = REAKTOR {N}ZeckeEntladung
      ParticleSysBone = REAKTOR {N}ZeckeSchein
    End
  End''')
    s = ersetze(s, r'\bWeaponFX_TNTStickyBombDetonation\b', N + 'ZeckeKnallFeuer')
    aus += ersetze(s, r'\bTNTDetonationWeapon\b', N + 'ZeckeKnall') + '\n\n'
    for name, von, innen, aussen in (('Strahl', 'Lazr_CrusaderLaserBeam', 1.6, 13), ('StrahlDuenn', 'AvengerLaserBeam', 0.8, 8), ('StrahlLaehm', 'AvengerLaserBeam', 1.1, 15)):
        s = original(ini, 'Object', von)
        s = ersetze(s, r'^Object[ \t]+\S+', f'Object {N}{name}')
        s = setze(setze(s, 'InnerColor', 'R:255 G:255 B:255 A:120'), 'OuterColor', 'R:255 G:255 B:255 A:0')
        s = setze(setze(s, 'InnerBeamWidth', innen), 'OuterBeamWidth', f'{aussen}\n    CoreWhiteness = 100%')
        s = setze(setze(s, 'MuzzleParticleSystem', N + 'Funke'), 'TargetParticleSystem', N + 'Funke\n    PlayerColored = Yes')
        aus += s + '\n\n'
    # Die Sonne: ein Strahl hinauf, einer herab (die Strahlen der Partikelkanone in der Farbe des Spielers), dazwischen SkyBeamUpdate
    for name, aussen, balken in (('SonneHinauf', 12, 8), ('SonneHerab', 40, 12)):
        s = original(ini, 'Object', 'ParticleUplinkCannon_OrbitalLaser')
        s = ersetze(s, r'^Object[ \t]+\S+', f'Object {N}{name}')
        s = setze(setze(setze(s, 'NumBeams', balken), 'InnerBeamWidth', aussen / 7), 'OuterBeamWidth', aussen)
        s = ersetze(s, r'^(    OuterBeamWidth[^\n]*\n)', r'\g<1>    CoreWhiteness = 100%\n')
        aus += ersetze(s, r'^(  ClientUpdate[^\n]*\n)', r'\g<1>    PlayerColored = Yes\n') + '\n\n'
    return aus + f'''Object {N}SonneStrahl
  EditorSorting = SYSTEM
  KindOf = NO_COLLIDE IMMOBILE UNATTACKABLE INERT
  Body = ImmortalBody ModuleTag_01
    MaxHealth = 1
    InitialHealth = 1
  End
  Behavior = SkyBeamUpdate ModuleTag_02
    WarnTime = 2000
    BurnTime = 10000
    FadeTime = 800
    HeatTime = 6000
    PulseTime = 200
    MinDamagePerSecond = 40
    MaxDamagePerSecond = 260
    MinRadius = 12
    MaxRadius = 22
    CreepSpeed = 14
    RevealRange = 60
    DamageType = PARTICLE_BEAM
    DeathType = LASERED
    LaunchOffset = X:-6.8 Y:0.0 Z:21.2
    LaunchBeam = {N}SonneHinauf
    TargetBeam = {N}SonneHerab
    LaunchFX = {N}SonneHimmel
    ImpactFX = {N}SonneEinschlag
    BurnFX = {N}SonneBrand
    HotFX = {N}SonneGlut
    DomeFX = {N}SonneKuppel
    EffectTime = 200
    BurnSound = JGSonneStrahl
    WarnDecal
      Texture = JGMWarnung
      Style = SHADOW_ADDITIVE_DECAL
      OpacityMin = 45%
      OpacityMax = 100%
      OpacityThrobTime = 500
      OnlyVisibleToOwningPlayer = No
    End
  End
End

'''


def partikel(ini):
    """Der Schein an beiden Enden der Laserstrahlen, weiß: LaserUpdate gibt ihm die Farbe des Spielers."""
    # Wellen der schwimmenden Fressdrohne: die des Schwimmtransporters, kleiner und kürzer
    wellen = ''
    for name, von, w in (('Bugwelle', 'AmphibWave', dict(Lifetime='45.00 45.00', Size='1.20 1.80', SizeRate='0.55 0.85', Alpha1='0.70 0.70 0', Alpha2='0.00 0.00 45')),
                         ('Ruhewelle', 'AmphibWaveRest', dict(Lifetime='90.00 90.00', Size='2.50 5.00', SizeRate='0.22 0.36', Color2='R:170 G:170 B:170 2', Color3='R:0 G:0 B:0 90', BurstDelay='14.00 14.00'))):
        s = ersetze(original(ini, 'ParticleSystem', von), r'^ParticleSystem[ \t]+\S+', f'ParticleSystem {N}Fressdrohne{name}')
        for feld, wert in w.items():
            s = setze(s, feld, wert)
        wellen += s + '\n\n'
    s = original(ini, 'ParticleSystem', 'GenericBlueLaserFlare')
    s = ersetze(s, r'^ParticleSystem[ \t]+\S+', f'ParticleSystem {N}Funke')
    return wellen + ersetze(s, r'^([ \t]*Color1[ \t]*=)[^\n]*', r'\g<1> R:255 G:255 B:255 0')


def ruestungen(ini):
    human = original(ini, 'Armor', 'HumanArmor')

    def r(name, **werte):
        s = ersetze(human, r'^Armor[ \t]+HumanArmor', f'Armor {N}{name}')
        for art, wert in werte.items():                  # ein fehlender Eintrag bedeutet 100 %
            zeile = f'  Armor = {art} {wert}%\n'
            s, n = re.subn(rf'^  Armor[ \t]*=[ \t]*{art}\b[^\n]*\n', zeile, s, flags=re.M)
            if not n:
                s = s.rstrip('\n')[:-3] + zeile + 'End\n'
        return s + '\n'
    # Gift und Strahlung wirken auf beide nicht; der Titan überlebt einen Scharfschützen (180 Schaden, sonst 200 %)
    return r('CyborgArmor', POISON=0, RADIATION=0) + r('TitanArmor', POISON=0, RADIATION=0, SNIPER=60, SMALL_ARMS=60, GATTLING=60, CRUSH=100)


def waffen(ini):
    def kopie(von, name, **w):
        s = original(ini, 'Weapon', von)
        s = ersetze(s, r'^Weapon[ \t]+\S+[ \t]*$', f'Weapon {N}{name}')
        for feld, wert in w.items():
            if wert is None:
                s = re.sub(rf'^\s*{feld}[ \t]*=[^\n]*\n', '', s, flags=re.M)
            elif re.search(rf'^\s*{feld}[ \t]*=', s, re.M):
                s = re.sub(rf'^(\s*{feld}[ \t]*=)[^\n]*', lambda m: f'{m.group(1)} {wert}', s, flags=re.M)
            else:
                s = dran(s, f'  {feld} = {wert}')
        return s + '\n\n'

    def rail(name, **w):
        fest = dict(PrimaryDamageRadius='0.0', MinTargetPitch=-30, MaxTargetPitch=80, DamageType='ARMOR_PIERCING', DeathType='NORMAL', WeaponSpeed=999999,
                    FireSound='JGRailgunShot', RadiusDamageAffects=ALLE, ClipSize=0, ClipReloadTime=0, PierceTargets=4, PierceDamage='60%', PierceWidth='4.0')
        return felder('Weapon', N + name, **{**fest, **w})

    haften = dict(PrimaryDamageRadius=0, DamageType='EXPLOSION', DeathType='EXPLODED', WeaponSpeed=99999, DelayBetweenShots=0)
    laser = dict(LaserName=N + 'StrahlDuenn', WeaponBonus=None, PierceFX=N + 'LaserKleintreffer')
    schuss = lambda wer, ton: dict(ProjectileObject=f'{N}{wer}Kugel', FireFX=f'{N}{wer}Feuer', VeterancyFireFX=None, ProjectileDetonationFX=f'{N}{wer}Treffer',
                                   VeterancyProjectileDetonationFX=None, VeterancyProjectileExhaust=None, FireSound=f'JG{ton}Schuss')
    # ---- Infanterie
    aus = kopie('RangerAdvancedCombatRifle', 'CyborgGewehr', PrimaryDamage='8.0', AttackRange='110.0', WeaponBonus=None, FireFX=N + 'CyborgFeuer', VeterancyFireFX=None,
                 PierceFX=N + 'CyborgTreffer', FireSound='JGCyborgPuls')
    aus += rail('TitanRail', PrimaryDamage='70.0', AttackRange='190.0', WeaponRecoil=2, DelayBetweenShots=2500, PierceDistance='80.0', RailBeamWidth='0.7', FireFX=N + 'SchieneTitanFeuer', PierceFX=N + 'SchieneTitanTreffer')
    aus += kopie('USAPathfinderSniperRifle', 'GhostGewehr', FireSound=None, WeaponBonus=None, FireFX=N + 'CyborgFeuer', PierceFX=N + 'CyborgTreffer')
    aus += felder('Weapon', N + 'ZeckeHaften', PrimaryDamage=1, AttackRange=2, **haften, ClipSize=0, RadiusDamageAffects='ENEMIES', LatchObject=N + 'ZeckeHaftet', LatchTime=8000)
    aus += felder('Weapon', N + 'ZeckeKnall', PrimaryDamage=150, AttackRange=5, **{**haften, 'PrimaryDamageRadius': 10}, SecondaryDamage=40, SecondaryDamageRadius=35,
                  RadiusDamageAffects='SELF ' + ALLE, ClipSize=1, ClipReloadTime=0, AutoReloadsClip='No')
    # ---- Fahrzeuge
    aus += kopie('CrusaderTankGun', 'VanguardKanone', PrimaryDamage='85.0', AttackRange='160.0', WeaponSpeed=600, **schuss('Vanguard', 'Vanguard'))
    aus += kopie('Lazr_CrusaderTankGun', 'PhantomLaser', PrimaryDamage='60.0', DelayBetweenShots=1800, LaserName=N + 'Strahl', FireFX=N + 'LaserFeuer', PierceFX=N + 'LaserTreffer')
    aus += rail('ArtillerieRail', PrimaryDamage='170.0', AttackRange='360.0', MinimumAttackRange='80.0', WeaponRecoil=10, DelayBetweenShots=6000, PierceDistance='150.0', RailBeamWidth='1.4', FireFX=N + 'SchieneArtillerieFeuer', PierceFX=N + 'SchieneArtillerieTreffer')
    # Gegen Infanterie schießt das Laserfahrzeug selbst, gegen Flugzeuge der Aufbau (wie beim Avenger; LaserZielLuft führt ihn nur ans Ziel)
    aus += kopie('AvengerAirLaserDummy', 'LaserZielLuft', AntiAirborneInfantry='Yes', AttackRange='280.0')
    aus += kopie('AvengerAirLaserOne', 'LaserLuft', **laser, PrimaryDamage='13.0', AntiAirborneInfantry='Yes')
    aus += kopie('AvengerAirLaserTwo', 'LaserLuft2', **laser, PrimaryDamage='13.0', AntiAirborneInfantry='Yes')
    aus += kopie('AvengerAirLaserTwo', 'LaserBoden', **laser, LaserBoneName='TurretFX03', PrimaryDamage='14.0', AttackRange='180.0', AntiAirborneVehicle='No', AntiGround='Yes')
    aus += kopie('CrusaderTankGun', 'AtlasPlasma', PrimaryDamage='110.0', PrimaryDamageRadius='10.0', AttackRange='175.0', DelayBetweenShots=300, ClipSize=2, ClipReloadTime=2300,
                 AutoReloadsClip='Yes', **schuss('Atlas', 'Atlas'))
    aus += kopie('CrusaderTankGun', 'SuperMechPlasma', PrimaryDamage='190.0', PrimaryDamageRadius='16.0', AttackRange='210.0', DelayBetweenShots=350, ClipSize=2, ClipReloadTime=2300,
                 AutoReloadsClip='Yes', **schuss('SuperMech', 'Mech'))
    aus += kopie('PatriotMissileWeaponAir', 'SuperMechRakete', PrimaryDamage='45.0', AttackRange='300.0', RequestAssistRange=None, ProjectileExhaust=N + 'HornisseSpur', VeterancyProjectileExhaust=None,
                 ProjectileDetonationFX=N + 'JetJaegerTreffer', VeterancyProjectileDetonationFX=None)
    # Zenit: vier Kanonen im Wechsel. Dauerfeuer wird schneller (300, 150, 100 ms); das Nachladen teilt sich genauso (7,5 s / 3 = 2,5 s). Wer aufhört, ist nach 2,5 s wieder voll.
    aus += felder('Weapon', N + 'ZenitFlak', PrimaryDamage='55.0', PrimaryDamageRadius='10.0', SecondaryDamage='32.0', SecondaryDamageRadius='40.0', AttackRange='320.0',
                  MinTargetPitch=-10, MaxTargetPitch=88, DamageType='EXPLOSION', DeathType='EXPLODED', WeaponSpeed=750, WeaponRecoil=3, ProjectileObject=N + 'ZenitGranate',
                  ProjectileExhaust=N + 'ZenitSpur', FireFX=N + 'ZenitFeuer', ProjectileDetonationFX=N + 'ZenitLuft', AirKillFX=N + 'ZenitAbschuss', FireSound='JGZenitShot',
                  RadiusDamageAffects='ENEMIES', AlwaysHitsVictim='Yes', ProjectileCollidesWith='STRUCTURES', DelayBetweenShots=300, ShotsPerBarrel=1, ClipSize=20, ClipReloadTime=7500, AutoReloadsClip='Yes',
                  AutoReloadWhenIdle=2500, ContinuousFireOne=4, ContinuousFireTwo=9, ContinuousFireCoast=3500,
                  WeaponBonus='CONTINUOUS_FIRE_MEAN RATE_OF_FIRE 200%\n  WeaponBonus = CONTINUOUS_FIRE_FAST RATE_OF_FIRE 300%',
                  AntiAirborneVehicle='Yes', AntiAirborneInfantry='Yes', AntiBallisticMissile='Yes', AntiGround='No')
    # Goliath: eine Sekunde laden, dann beide Rohre kurz nacheinander; jeder Schuss geht durch bis zu fünf Ziele
    aus += rail('GoliathRail', PrimaryDamage='200.0', AttackRange='200.0', WeaponRecoil=7, PreAttackDelay=1000, PreAttackType='PER_CLIP', PreAttackFX=N + 'GoliathLaden', DelayBetweenShots=300, ShotsPerBarrel=1,
                **{'ClipSize': 2, 'ClipReloadTime': 3500}, AutoReloadsClip='Yes', PierceTargets=5, PierceDistance='90.0', PierceWidth='6.0', RailBeamWidth='2.2', FireSound='JGGoliathSchuss',
                FireFX=N + 'GoliathFeuer', PierceFX=N + 'GoliathTreffer')
    # Sonne: Der Schaden steht in SkyBeamUpdate, hier zählt er nur für die Wahl des Ziels. Ein Strahl alle 24 s: 2 s Warnung, 10 s Feuer, 12 s Abkühlen, dazu 1,5 s Laden.
    aus += felder('Weapon', N + 'SonneStrahl', PrimaryDamage='260.0', PrimaryDamageRadius='22.0', AttackRange='500.0', MinimumAttackRange='150.0', DamageType='PARTICLE_BEAM', DeathType='LASERED',
                  WeaponSpeed=99999, ProjectileObject=N + 'SonneStrahl', RadiusDamageAffects='SELF ' + ALLE, PreAttackDelay=1500, PreAttackType='PER_SHOT', PreAttackFX=N + 'SonneLaden',
                  DelayBetweenShots=0, ClipSize=1, ClipReloadTime=24000, AutoReloadsClip='Yes')
    # Hagel: 24 Raketen in drei Sekunden; wohin jede fällt, steht in SwarmLauncherUpdate. Vom Zielen bis zum Einschlag vergehen sieben Sekunden.
    aus += felder('Weapon', N + 'HagelSalve', PrimaryDamage='35.0', PrimaryDamageRadius='12.0', SecondaryDamage='15.0', SecondaryDamageRadius='22.0', AttackRange='320.0', MinimumAttackRange='110.0',
                  DamageType='EXPLOSION', DeathType='EXPLODED', WeaponSpeed=99999, ProjectileObject=N + 'HagelRakete', ProjectileExhaust=N + 'HagelSpur', RadiusDamageAffects='SELF ' + ALLE,
                  PreAttackDelay=1500, PreAttackType='PER_CLIP', PreAttackFX=N + 'HagelLaden', FireFX=N + 'HagelStart', FireSound='JGHagelStart', ProjectileDetonationFX=N + 'HagelEinschlag',
                  DelayBetweenShots=133, ShotsPerBarrel=1, ClipSize=24, ClipReloadTime=14000, AutoReloadsClip='Yes', AutoReloadWhenIdle=14100)
    # Fressdrohne: Der Sprung ist ihre Waffe. Der Biss trifft, was sie nicht von innen fressen kann: Infanterie und Fahrzeuge, deren Schild steht.
    aus += felder('Weapon', N + 'FressdrohneSprung', PrimaryDamage='110.0', PrimaryDamageRadius='0.0', AttackRange='45.0', DamageType='EXPLOSION', DeathType='EXPLODED', WeaponSpeed=99999,
                  LeapsAtTarget='Yes', RadiusDamageAffects='ENEMIES', DelayBetweenShots=1500, ClipSize=0)
    aus += felder('Weapon', N + 'FressdrohneBiss', PrimaryDamage='110.0', PrimaryDamageRadius='0.0', AttackRange='60.0', DamageType='EXPLOSION', DeathType='EXPLODED', WeaponSpeed=99999,
                  RadiusDamageAffects='ENEMIES NEUTRALS ALLIES', PierceFX=N + 'FressdrohneBiss', DelayBetweenShots=0, ClipSize=0)
    # Umgeschaltet: Der Strahl hält Fahrzeuge fest, solange er steht. Sie schießen weiter und behalten ihren Befehl.
    aus += felder('Weapon', N + 'FressdrohneLaehmstrahl', PrimaryDamage='0.0', PrimaryDamageRadius='0.0', AttackRange='130.0', DamageType='SMALL_ARMS', DeathType='NORMAL', WeaponSpeed=999999,
                  HoldsVehicle='Yes', SlowFactor='0%', SlowTime=400, LaserName=N + 'StrahlLaehm', LaserBoneName='BOHRER', FireSound='JGLaehmstrahl', FireSoundLoopTime=400,
                  RadiusDamageAffects='ENEMIES NEUTRALS ALLIES', PierceFX=N + 'FressdrohneGelaehmt', DelayBetweenShots=200, ClipSize=0)
    aus += kopie('ListeningOutpostUpgradedDummyWeapon', 'TraegerInsassen', AttackRange='110.0', AntiAirborneInfantry='No')
    # ---- Flugzeuge
    jet = lambda geschoss, spur, treffer: dict(ProjectileObject=N + geschoss, ProjectileExhaust=N + 'Jet' + spur, VeterancyProjectileExhaust=None, ProjectileDetonationFX=N + 'Jet' + treffer)
    aus += kopie('RaptorJetMissileWeapon', 'RaptorRakete', **jet('RaptorGeschoss', 'IonSpur', 'RaptorTreffer'), PrimaryDamage='110.0', AntiAirborneVehicle='No', WeaponBonus=None, JamTime=8000, JamMinRange=290)
    aus += kopie('RaptorJetMissileWeapon', 'JaegerRakete', **jet('JaegerGeschoss', 'LuftSpur', 'JaegerTreffer'), PrimaryDamage='140.0', AntiGround='No', WeaponBonus=None)
    aus += kopie('AuroraBombWeapon', 'PlasmaBombe', PrimaryDamage='500.0', PrimaryDamageRadius='25.0', ProjectileObject=N + 'BomberGeschoss', ProjectileDetonationFX=N + 'JetBomberEinschlag')
    # Hornisse: Pulskanone (60 Schaden je Sekunde wie der Comanche), dazu sechs Plasmaraketen in anderthalb Sekunden, danach 14 s Pause
    aus += kopie('Comanche20mmCannonWeapon', 'HornissePuls', PrimaryDamage='12.0', PrimaryDamageRadius='4.0', DelayBetweenShots=200, FireSound='JGHornissePuls', FireFX=N + 'HornisseFeuer', VeterancyFireFX=None,
                 PierceFX=N + 'HornisseTreffer', WeaponRecoil=1)
    aus += kopie('ComancheAntiTankMissileWeapon', 'HornisseRakete', PrimaryDamage='50.0', PrimaryDamageRadius='6.0', SecondaryDamage='25.0', SecondaryDamageRadius='22.0', DelayBetweenShots=250, ClipSize=6,
                 ClipReloadTime=14000, AutoReloadWhenIdle=14100, ShotsPerBarrel=1, ProjectileObject=N + 'HornisseGeschoss', ProjectileExhaust=N + 'HornisseSpur', VeterancyProjectileExhaust=None,
                 FireFX=N + 'HornisseStart', ProjectileDetonationFX=N + 'HornissePlasma', VeterancyProjectileDetonationFX=None, FireSound='JGHornisseRakete')
    # ---- Türme
    aus += rail('TurmRail', PrimaryDamage='120.0', AttackRange='260.0', DelayBetweenShots=3200, PierceDistance='120.0', RailBeamWidth='1.1', FireFX=N + 'SchieneTurmFeuer', PierceFX=N + 'SchieneTurmTreffer')
    aus += kopie('Lazr_PatriotMissileWeapon', 'PhalanxBoden', PrimaryDamage='30.0', AttackRange='210.0', DamageType='SMALL_ARMS', DeathType='LASERED', LaserName=N + 'Strahl', RequestAssistRange=None,
                 FireFX=N + 'LaserFeuer', PierceFX=N + 'LaserTreffer')
    aus += kopie('Lazr_PatriotMissileWeaponAir', 'PhalanxLuft', PrimaryDamage='55.0', LaserName=N + 'Strahl', RequestAssistRange=None, FireFX=N + 'LaserLuftfeuer', PierceFX=N + 'LaserTreffer')
    return aus


def fahrwerke(ini):
    def f(von, name, tempo, dreh, **w):
        s = original(ini, 'Locomotor', von)
        s = ersetze(s, r'^Locomotor[ \t]+\S+', f'Locomotor {N}{name}Locomotor')
        for feld, wert in (('Speed', tempo), ('SpeedDamaged', int(tempo * .8)), ('TurnRate', dreh), ('TurnRateDamaged', dreh), *w.items()):
            s = setze(s, feld, wert) if re.search(rf'^\s*{feld}[ \t]*=', s, re.M) else dran(s, f'  {feld} = {wert}')
        return s + '\n\n'
    return (f('BasicAmphibiousLocomotor', 'Phantom', 45, 180) + f('CrusaderLocomotor', 'Atlas', 22, 80, Acceleration=40, AccelerationDamaged=40, Braking=60)
            + f('CrusaderLocomotor', 'SuperMech', 18, 55, Acceleration=25, AccelerationDamaged=25, Braking=40)
            + f('OverlordLocomotor', 'Goliath', 20, 45, Acceleration=12, AccelerationDamaged=12)
            + f('ScudLauncherLocomotor', 'Sonne', 24, 45, Acceleration=20, AccelerationDamaged=20, Braking=30, MinTurnSpeed=8)
            + f('BasicAmphibiousLocomotor', 'Hagel', 28, 60, Surfaces='GROUND', Acceleration=18, AccelerationDamaged=14, Braking=28)
            + f('HumveeLocomotor', 'Traeger', 42, 100, Acceleration=60, AccelerationDamaged=60)
            + f('SentryLocomotor', 'Fressdrohne', 50, 300, Surfaces='GROUND WATER', ZAxisBehavior='SEA_LEVEL', PreferredHeight=-4, AllowAirborneMotiveForce='Yes', Apply2DFrictionWhenAirborne='Yes')
            + f('ParachuteLocomotor', 'Kapsel', 110, 60, Acceleration=220, AccelerationDamaged=220, LiftDamaged=100, SpeedLimitZ=48, PitchStiffness=0.06, RollStiffness=0.06, PitchDamping=0.05, RollDamping=0.05)
            + f('OverlordLocomotor', 'Zenit', 26, 70, Acceleration=20, AccelerationDamaged=20)
            + felder('Locomotor', N + 'ZenitGranateLocomotor', Surfaces='AIR', Speed=750, MinSpeed=400, Acceleration=3000, Braking=0, TurnRate=900, MaxThrustAngle=60,
                     AllowAirborneMotiveForce='Yes', Appearance='THRUST', CloseEnoughDist=1)
            + felder('Locomotor', N + 'HornisseGeschossLocomotor', Surfaces='AIR', Speed=230, MinSpeed=90, Acceleration=420, Braking=0, TurnRate=300, MaxThrustAngle=70,
                     AllowAirborneMotiveForce='Yes', Appearance='THRUST', CloseEnoughDist=1))


def knoepfe(ini):
    aus = ''
    for name, befehl in [(n, 'UNIT_BUILD') for n in EINHEITEN] + [(n, 'DOZER_CONSTRUCT') for n in GEBAEUDE]:
        von = {**EINHEITEN, **GEBAEUDE}[name][0]
        bild = EIGENE_BILDER.get(name) or re.search(r'^\s*ButtonImage[ \t]*=[ \t]*(\S+)', original(ini, 'Object', von), re.M).group(1)
        aus += felder('CommandButton', f'Command_{N}{name}', Command=befehl, Object=N + name, TextLabel=f'CONTROLBAR:{N}{name}', ButtonImage=bild,
                      ButtonBorderType='BUILD', DescriptLabel=f'CONTROLBAR:ToolTip{N}{name}')
    for name, (kraft, bild, science, kreis) in FAEHIGKEITEN.items():
        for endung, befehl in (('', 'SPECIAL_POWER'), ('Leiste', 'SPECIAL_POWER_FROM_SHORTCUT')):
            w = dict(Command=befehl, SpecialPower=kraft, Options=('NEED_SPECIAL_POWER_SCIENCE ' if science else '') + KREIS)
            if science:
                w['Science'] = science
            aus += felder('CommandButton', f'Command_{N}{name}{endung}', **w, TextLabel=f'CONTROLBAR:{N}{name}', ButtonImage=bild, ButtonBorderType='ACTION',
                          DescriptLabel=f'CONTROLBAR:ToolTip{N}{name}', RadiusCursorType=kreis, InvalidCursorName='GenericInvalid')
    aus += felder('CommandButton', f'Command_{N}TurmUebernehmen', Command='SPECIAL_POWER', SpecialPower='SpecialAbilityJudgementGhost', Options='OK_FOR_MULTI_SELECT NEED_TARGET_ENEMY_OBJECT',
                  TextLabel=f'CONTROLBAR:{N}TurmUebernehmen', ButtonImage='JGMTurm', ButtonBorderType='ACTION', DescriptLabel=f'CONTROLBAR:ToolTip{N}TurmUebernehmen',
                  CursorName='Hack', InvalidCursorName='GenericInvalid')
    for name, platz, bild in (('Zerlegen', 'PRIMARY', 'JGMFressdrohne'), ('Laehmstrahl', 'SECONDARY', 'JGMLaehmstrahl')):
        aus += felder('CommandButton', f'Command_{N}{name}', Command='SWITCH_WEAPON', WeaponSlot=platz, Options='CHECK_LIKE OK_FOR_MULTI_SELECT', TextLabel=f'CONTROLBAR:{N}{name}',
                      ButtonImage=bild, ButtonBorderType='ACTION', DescriptLabel=f'CONTROLBAR:ToolTip{N}{name}')
    for plaetze in RAENGE.values():
        for science, bild in plaetze.values():
            aus += felder('CommandButton', f'Command_{N}Kauf{science}', Command='PURCHASE_SCIENCE', Science=f'SCIENCE_Judgement{science}', ButtonImage=bild, ButtonBorderType='UPGRADE')
    return aus


def knopfleisten():
    einheiten = {n: EINHEITSLEISTEN.get(n, KAMPF) for n in EINHEITEN}
    aus = ''.join(leiste(n, p) for n, p in {**LEISTEN, **einheiten}.items())
    for rang, plaetze in RAENGE.items():
        aus += leiste(rang, {p: f'@Kauf{s}' for p, (s, _) in plaetze.items()})
    return aus + leiste('Kurzwahl', {1: '@AegisKuppelLeiste', 2: '@OverlordVirusLeiste', 3: '@SystemScanLeiste', 4: '@ExosuitAbwurfLeiste'})


def spieler(ini):
    GERADE[0] = 'Auswahl'
    s = original(ini, 'PlayerTemplate', 'Faction' + VORBILD)
    s = ersetze(s, r'^PlayerTemplate[ \t]+\S+', f'PlayerTemplate Faction{SEITE}')
    for feld, wert in (('Side', SEITE), ('PreferredColor', 'R:150 G:60 B:255'), ('PurchaseScienceCommandSetRank1', f'{N}Rank1Set'), ('PurchaseScienceCommandSetRank3', f'{N}Rank3Set'),
                       ('PurchaseScienceCommandSetRank8', f'{N}Rank8Set'), ('SpecialPowerShortcutCommandSet', f'{N}KurzwahlSet'), ('DisplayName', f'INI:Faction{SEITE}'),
                       ('StartingBuilding', f'{N}Zentrale'), ('StartingUnit0', f'{N}Bulldozer'), ('GeneralImage', 'JGMercerWappen'), ('SideIconImage', 'JGMercerWappen'),
                       ('EnabledImage', 'JGMercerWappen'), ('ArmyTooltip', f'TOOLTIP:{N}'), ('Features', f'GUI:{N}Merkmale'), ('MedallionRegular', 'JGMercerWappen'),
                       ('MedallionHilite', 'JGMercerWappen'), ('MedallionSelect', 'JGMercerWappen')):
        s = setze(s, feld, wert)
    return s


def steuerleiste(ini):
    s = original(ini, 'ControlBarScheme', VORBILD + '8x6')
    s = ersetze(s, r'^ControlBarScheme[ \t]+\S+', f'ControlBarScheme {SEITE}8x6')
    return ersetze(s, r'^([ \t]*Side[ \t]+)\S+[ \t]*$', rf'\g<1>{SEITE}')


def ansagen(text):
    """Die Ansagen der USA (Eva.ini) auch für Mercer: hinter jedem Eintrag des Vorbilds derselbe mit seiner Seite."""
    aus, n = re.subn(rf'^([ \t]*)SideSounds[^\n]*\n[ \t]*Side[ \t]*=[ \t]*{VORBILD}\b[^\n]*\n(?:.*\n)*?\1End[^\n]*\n',
                     lambda m: m.group(0) + '\n' + m.group(0).replace(VORBILD, SEITE), text, flags=re.M)
    if n != text.count(VORBILD):
        fehler(f'Eva.ini: {n} von {text.count(VORBILD)} Ansagen übernommen')
    return aus


def verstaerkung(text):
    """Das eroberte Verstärkungsfeld wirft für Mercer einen seiner Panzer ab."""
    return ersetze(text, rf'^([ \t]*FactionOCL[ \t]*=[ \t]*Faction:){VORBILD}\b[^\n]*\n',
                   lambda m: m.group(0) + f'{m.group(1)}{SEITE} OCL:OCL_{N}Verstaerkung\n')


def wappen():
    """Das Wappen (scripts/models/mercer/wappen.py, 256x256) für Ladebildschirm, Auswahl und Auswertung."""
    import pngtga
    with open(os.path.join(HIER, 'Wappen', 'JGMercerWappen.png'), 'rb') as f:
        breite, hoehe, zeilen = pngtga.read_png(f.read())
    if (breite, hoehe) != (256, 256):
        fehler('JGMercerWappen.png ist nicht 256x256')
    return pngtga.tga(breite, hoehe, zeilen), ('MappedImage JGMercerWappen\n  Texture = JGMercerWappen.tga\n  TextureWidth = 256\n  TextureHeight = 256\n'
                                               '  Coords = Left:0 Top:0 Right:256 Bottom:256\n  Status = MIPMAPPED\nEnd\n')


def pruefe(neu, dateien, ini):
    """Das Spiel übergeht unbekannte Namen stumm (Einheit ohne Waffe, leerer Knopf). Darum hier: jeder eigene Name muss
    irgendwo definiert sein, und nichts darf auf Einheiten oder Gebäude der normalen USA zurückführen."""
    alles = '\n'.join(neu.values())
    da = set(re.findall(r'^(?:Object|Weapon|Armor|Locomotor|CommandButton|CommandSet|ObjectCreationList|Science|SpecialPower|Upgrade|ParticleSystem|FXList|AudioEvent)[ \t]+(\S+)',
                        '\n'.join([alles, *(t for t in dateien.values() if isinstance(t, str)), *ini.values()]), re.M))
    for zeile in re.findall(r'^[^=\n]*=[^\n]*', alles, re.M):
        feld, wert = (t.strip() for t in zeile.split('=', 1))
        for wort in re.findall(r'[\w:]*Judgement\w+', wert):
            if ':' in wort and not wort.startswith('OCL:'):
                continue                                  # ein Text, geprüft in texte_pruefen
            wort = wort.replace('OCL:', '')
            if wort not in da:
                fehler(f'{zeile.strip()}: {wort} ist nirgends definiert')
        if feld in ('Object', 'SpawnTemplateName', 'PayloadTemplateName', 'StartingBuilding', 'StartingUnit0', 'Payload') and not wert.startswith(N):
            fehler(f'{zeile.strip()}: führt zur normalen USA zurück')
        if feld in ('Weapon', 'DeathWeapon') and wert.split()[-1].upper() != 'NONE' and wert.split()[-1] not in da:
            fehler(f'{zeile.strip()}: Waffe fehlt')
        if re.match(r'^\d+$', feld) and wert not in da:
            fehler(f'{zeile.strip()}: Knopf fehlt')


def texte_pruefen(neu):
    """Jeder benutzte eigene Text steht in Texte/Mercer*.txt."""
    da = set()
    for n in os.listdir(os.path.join(HIER, 'Texte')):
        if n.startswith('Mercer'):
            with open(os.path.join(HIER, 'Texte', n), encoding='utf-8') as f:
                da |= {z.split('=', 1)[0].strip() for z in f if '=' in z and not z.startswith('#')}
    fehlt = sorted(set(re.findall(rf'\b(?:OBJECT|CONTROLBAR|TOOLTIP|GUI|INI):\w*(?:{N}|{SEITE})\w*', '\n'.join(neu.values()))) - da)
    if f'SIDE:{SEITE}' not in da:
        fehlt.append(f'SIDE:{SEITE}')
    if fehlt:
        fehler('Texte fehlen: ' + ', '.join(fehlt))


# Cyborg-Stimmen: Welche Art jede Einheit spricht (scripts/models/mercer/stimmen.py rechnet die Originale dafür um).
# Die Käfer-Drohnen (Zecke, Fressdrohne) piepen schon elektronisch, Gebäude sprechen nicht.
STIMMEN = {'Cyborg': 'c', 'Titan': 't', 'Ghost': 'g', 'Goliath': 's', 'SuperMech': 's', 'Raptor': 'f', 'Abfangjaeger': 'f', 'Bomber': 'f', 'Transporter': 'f', 'Hornisse': 'f',
           'Bulldozer': 'p', 'Vanguard': 'p', 'Phantom': 'p', 'Atlas': 'p', 'Artillerie': 'p', 'Laserfahrzeug': 'p', 'Naniten': 'p', 'Zenit': 'p', 'Sonne': 'p', 'Hagel': 'p', 'Traeger': 'p'}


STUMM = 'irancl', 'vhumhunc'                          # nennt das Original, es gibt sie dort aber gar nicht


def stimmen(ini, objekte):
    """Jede Stimme dieser Einheiten wird ein eigenes Ereignis mit den umgerechneten Tönen jgm<Art>_<Original>. Das Funkknacken davor und danach bleibt."""
    ereignisse = {}
    for name, art in STIMMEN.items():
        alt = next(iter(re.findall(rf'^Object[ \t]+{N}{name}\n.*?^End\b', objekte, re.M | re.S)), None)
        if alt is None:
            fehler(f'Stimmen: {name} gibt es nicht')

        def neu(m):
            if m.group(2) in ('NoSound', 'PilotVoiceEject'):              # der Pilot am Schleudersitz ist ein Mensch
                return m.group(0)
            ereignisse[f'{N}{art.upper()}{m.group(2)}'] = art, m.group(2)
            return f'{m.group(1)}{N}{art.upper()}{m.group(2)}'
        s, n = re.subn(r'^(\s*Voice\w*[ \t]*=[ \t]*)(\w+)', neu, alt, flags=re.M)
        if n < 4:
            fehler(f'Stimmen: {name} hat nur {n}')
        objekte = objekte.replace(alt, s, 1)
    text = ''
    for neuer_name, (art, von) in sorted(ereignisse.items()):
        s = original(ini, 'AudioEvent', von)
        s = ersetze(s, r'^AudioEvent[ \t]+\S+', f'AudioEvent {neuer_name}')
        s, n = re.subn(r'^(\s*Sounds[ \t]*=)([^\n;]*)', lambda m: m.group(1) + ''.join(f' jgm{art}_{w}' for w in m.group(2).split() if w.lower() not in STUMM), s, flags=re.M)
        if not n:
            fehler(f'Stimmen: {von} hat keine Töne')
        text += s + '\n\n'
    return objekte, text


def build_files(ini, dateien):
    kopf = '; Erzeugt von GameData/Judgement/mercer_general.py. Hier nichts ändern.\n\n'
    abwurf = original(ini, 'ObjectCreationList', 'SUPERWEAPON_Paradrop1')
    abwurf = ersetze(abwurf, r'^ObjectCreationList[ \t]+\S+', 'ObjectCreationList OCL_JudgementExosuitAbwurf')
    abwurf = setze(abwurf, 'Payload', f'{N}Titan 3')
    abwurf = setze(abwurf, 'PutInContainer', N + 'Kapsel')
    abwurf = setze(setze(abwurf, 'DeliveryDistance', 130), 'PreOpenDistance', 0)          # die mittlere Kapsel trifft den Zielkreis
    abwurf = setze(setze(abwurf, 'ParachuteDirectly', 'No'), 'DropDelay', 420)          # jede fällt gerade herunter, so liegen sie nebeneinander
    abwurf += f'\n\nObjectCreationList OCL_{N}Kapsel\n  CreateObject\n    ObjectNames = {N}KapselOffen\n    Count = 1\n    Disposition = LIKE_EXISTING\n  End\nEnd\n'
    pad = original(ini, 'ObjectCreationList', 'OCL_LGen_ReinforcementPadUSAVehicle')
    pad = ersetze(pad, r'^ObjectCreationList[ \t]+\S+', f'ObjectCreationList OCL_{N}Verstaerkung')
    pad = setze(pad, 'Payload', f'{N}Vanguard 1')
    wrackteile, wracklisten = wracks(ini)
    neu = {
        'Object': ''.join(gebaeude(ini, n) for n in GEBAEUDE) + ''.join(einheit(ini, n) for n in EINHEITEN) + hilfsobjekte(ini) + wrackteile,
        'ParticleSystem': partikel(ini) + '\n' + mercer_effekte.partikelsysteme() + mercer_effekte.hornisse_partikel() + mercer_effekte.goliath_partikel() + mercer_effekte.sonne_partikel() + mercer_effekte.hagel_partikel() + mercer_effekte.fressdrohne_partikel() + mercer_effekte.zecke_partikel() + mercer_effekte.jet_partikel() + mercer_effekte.kapsel_partikel() + mercer_effekte.gauss_partikel() + mercer_effekte.laser_partikel() + ''.join(mercer_effekte.schienen_partikel(*w) for w in mercer_effekte.SCHIENEN) + mercer_effekte.plasma_partikel('Atlas', 1.0) + mercer_effekte.plasma_partikel('SuperMech', 1.6),
        'FXList': mercer_effekte.effektlisten() + mercer_effekte.hornisse_listen() + mercer_effekte.goliath_listen() + mercer_effekte.sonne_listen() + mercer_effekte.hagel_listen() + mercer_effekte.fressdrohne_listen() + mercer_effekte.jet_listen() + mercer_effekte.kapsel_listen() + mercer_effekte.gauss_listen() + mercer_effekte.laser_listen() + ''.join(mercer_effekte.schienen_listen(*w) for w in mercer_effekte.SCHIENEN) + mercer_effekte.plasma_listen('Atlas', 1.0) + mercer_effekte.plasma_listen('SuperMech', 1.6), 'Weapon': waffen(ini), 'Armor': ruestungen(ini), 'Locomotor': fahrwerke(ini), 'CommandButton': knoepfe(ini), 'CommandSet': knopfleisten(),
        'ObjectCreationList': abwurf + '\n' + pad + '\n' + wracklisten, 'PlayerTemplate': spieler(ini), 'ControlBarScheme': steuerleiste(ini),
    }
    GERADE[0] = 'Stimmen'
    neu['Object'], neu['Voice'] = stimmen(ini, neu['Object'])
    GERADE[0] = 'Prüfung'
    pruefe(neu, dateien, ini)
    texte_pruefen(neu)
    aus = {f'Data\\INI\\{ordner}\\JudgementMercerGeneral.ini': kopf + text for ordner, text in neu.items()}
    tga, eintrag = wappen()
    aus['Art\\Textures\\JGMercerWappen.tga'] = tga
    aus['Data\\INI\\MappedImages\\HandCreated\\JudgementMercerWappen.ini'] = kopf + eintrag
    for datei, wie in (('Data\\INI\\Eva.ini', ansagen), ('Data\\INI\\Object\\TechBuildings.ini', verstaerkung)):
        name = next(n for n in ini if n.lower() == datei.lower())
        aus[name] = wie(dateien.get(name, ini[name]))
    return aus
