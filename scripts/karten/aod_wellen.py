"""Wellen für den Spielmodus AOD: schreibt die Blöcke AodWaves in die map.ini einer Karte.

  python aod_wellen.py <Kartenordner>          z. B. "GameData/Judgement/Karten/AOD Eisental"

Jede Stufe legt fest, wie viele Fahrzeuge eine Welle hat und wie viele Trefferpunkte sie zusammen haben. Ein Teil der
Trefferpunkte ist der Boss, der Rest verteilt sich gleichmäßig auf die Fahrzeuge, die mit der Zeit schwerer werden.
"""
import os
import sys

# Name, Trefferpunkte, ab welchem Teil des Spiels (0..1)
BODEN = [
    ('GLAVehicleTechnicalChassisOne', 180, .00), ('GLATankScorpion', 370, .00), ('AmericaVehicleHumvee', 240, .04),
    ('ChinaTankBattleMaster', 400, .06), ('AmericaTankCrusader', 480, .12), ('GLAVehicleBattleBus', 400, .16), ('GLATankMarauder', 500, .20),
    ('AmericaTankPaladin', 500, .28), ('JudgementBaronAbrissbirne', 600, .34), ('JudgementChinaPzMammut', 620, .40),
    ('JudgementMercerVanguard', 620, .48), ('JudgementGlaPzAmboss', 800, .56), ('Tank_JudgementChinaPzNashorn', 980, .66),
    ('ChinaTankOverlord', 1100, .78), ('JudgementMercerAtlas', 1500, .88)]
LUFT = [('AmericaVehicleComanche', 220, .0), ('JudgementChinaHeli', 230, .3), ('ChinaVehicleHelix', 300, .5), ('Infa_JudgementChinaSturmheli', 420, .7)]
# Flugabwehr fährt in jeder Welle mit und schießt als Einzige, aber nur auf Flieger: je Welle die beiden neuesten im Wechsel
ABWEHR = [
    ('GLAVehicleQuadCannon', 300, .00), ('ChinaTankGattling', 300, .05), ('JudgementBaronFlakwagen', 320, .20),
    ('JudgementDonnerWolkenfaenger', 330, .35), ('Tank_JudgementChinaPzAdlerauge', 440, .50), ('JudgementMercerZenit', 900, .70)]
BOSS_MAL = 10                                               # so viel zäher als ihr Teil am Budget (Wunsch des Nutzers)
# Bosse in der Reihenfolge ihres ersten Auftritts; danach kommen sie stärker und größer wieder
BOSSE = [
    ('Tank_JudgementChinaPzNashorn', 980), ('ChinaTankOverlord', 1100), ('JudgementMercerAtlas', 1500), ('Tank_ChinaTankEmperor', 1100),
    ('JudgementBaronMagnetkran', 2200), ('JudgementDonnerTrommel', 2400), ('JudgementMercerGoliath', 2500), ('Chem_JudgementGlaPzSeuche', 2400),
    ('Demo_JudgementGlaPzWeltende', 2600), ('Nuke_JudgementChinaPzSupernova', 2600), ('JudgementGlaPzKoloss', 2800), ('JudgementChinaPzKaiser', 2900),
    ('Infa_JudgementChinaPzMarsch', 3200), ('Tank_JudgementChinaPzTitan', 3600), ('JudgementMercerSuperMech', 3600)]
LUFTBOSS = ('JudgementChinaLuftschiff', 800)
# Stufe: Wellen, Budget der ersten und letzten Welle, Krümmung, Fahrzeuge der ersten und letzten Welle (dazu der Boss), Sekunden bis zur ersten Welle, Geld je Welle, Kopfgeld in %
STUFEN = {
    'EASY':   (25, 2500, 110000, 1.5, (84, 280), 150, 1500, 3),
    'MEDIUM': (45, 4500, 600000, 1.5, (126, 420), 120, 1500, 3),
    'HARD':   (100, 6000, 2400000, 1.5, (168, 560), 90, 1500, 2.5)}


def boss(nr, anzahl):
    """Erst der Reihe nach alle, dann nur noch die schweren im Wechsel; der Super-Mech beendet das Spiel"""
    if nr == anzahl:
        return BOSSE[-1]
    erste = min(anzahl - 4, 24)
    if nr <= erste:
        return BOSSE[(nr - 1) * (len(BOSSE) - 1) // erste]
    schwere = BOSSE[4:]
    return schwere[(nr - erste) * 3 % len(schwere)]


def welle(nr, anzahl, budget, voll):
    """Zeilen einer Welle"""
    t = (nr - 1) / (anzahl - 1)
    t_art = t ** {25: 1, 45: .75, 100: .6}[anzahl]          # in langen Partien kommen die schweren Fahrzeuge früher
    fern = anzahl >= 45 and nr == anzahl or nr % 25 == 0
    boss_teil = .45 if fern else .35
    zeilen = []
    if nr % 10 == 7:                                        # Luftwelle mit Luftschiff
        name, tp = LUFTBOSS
        arten = [a for a in LUFT if a[2] <= t_art][-2:]
        budget *= .80                                       # die Flieger sind viermal so schnell am Ziel
    else:
        name, tp = boss(nr, anzahl)
        arten = [a for a in BODEN if a[2] <= t_art]
        arten = [arten[(nr * 2 - k * 3) % len(arten[-5:]) - len(arten[-5:])] for k in range(3)]
    faktor = max(.6, budget * boss_teil / tp) * BOSS_MAL
    groesse = min(1.7, 1.1 + .6 * t + (.1 if fern else 0))
    rest = budget * (1 - boss_teil)
    arten = list(dict.fromkeys(arten))
    menge = voll[0] + (voll[1] - voll[0]) * t ** .5
    if nr % 10 == 7:
        menge /= 3
    neueste = [a for a in ABWEHR if a[2] <= t_art][-2:]
    abwehr = neueste[nr % len(neueste)]
    je = max(1, round(menge * .12 / len(arten) / 7)) * 7    # vor jeder Fahrzeugart
    teil_abwehr = rest * .12 / (je * len(arten))
    rest *= .88
    for n, p, _ in arten:
        teil = rest / len(arten)
        zahl = max(1, round(menge / len(arten) / 7)) * 7    # volle Reihen, wie Columns in AodWaves.cpp
        zeilen.append(f'    AntiAir = {abwehr[0]} {je} {round(100 * max(.5, teil_abwehr / abwehr[1]))}%')
        zeilen.append(f'    Unit = {n} {zahl} {round(100 * max(.3, teil / (zahl * p)))}%')
    zeilen.append(f'    Boss = {name} {round(100 * faktor)}% {round(100 * groesse)}%')
    return zeilen


def main(ordner):
    aus = ['; geschrieben von scripts/karten/aod_wellen.py, nicht von Hand ändern', '']
    for stufe, (anzahl, erste, letzte, krumm, voll, start, geld, kopf) in STUFEN.items():
        aus += [f'AodWaves {stufe}', f'  FirstDelay = {start * 1000}', '  ClearDelay = 12000', f'  Reward = {geld}', f'  Bounty = {kopf}%']
        for nr in range(1, anzahl + 1):
            budget = erste + (letzte - erste) * ((nr - 1) / (anzahl - 1)) ** krumm
            aus += [f'  Wave ; {nr}'] + welle(nr, anzahl, budget, voll) + ['  End']
        aus += ['End', '']
    # der EMP-Turm des Superwaffengenerals haelt ganze Wellen an: auf dieser Karte nicht baubar (Wunsch des Nutzers)
    aus += ['Object SupW_AmericaPatriotBattery', '  Buildable = No', 'End', '']
    with open(os.path.join(ordner, 'map.ini'), 'w', encoding='ascii', errors='replace', newline='\n') as f:
        f.write('\n'.join(aus))


if __name__ == '__main__':
    main(sys.argv[1])
