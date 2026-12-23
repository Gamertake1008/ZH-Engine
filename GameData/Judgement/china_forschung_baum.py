"""Der Forschungsbaum Chinas: drei Doktrinen (Roter Sturm, Große Mauer, Seidenstraße), eigene Felder und eigener Aufbau.

FELDER: Kürzel | Name | Beschreibung | Name (en) | Beschreibung (en) | Bild | Wirkung
Wirkung: gibt X (Fähigkeit oder Freischaltung) ; frei U (Aufrüstung geschenkt) ; ART Wert KindOf ...   (mehrere mit ';')
Kürzel@General ersetzt das Feld bei diesem General. felder(v) rechnet für jeden General die Plätze aus.
"""
from china import GENERAELE

PREIS = (0, 1, 1, 2, 2, 3)
AB_PUNKTEN = 3
PUNKT_ALLE = 180

FELDER = """
Rotgarde | Rotgardisten-Drill | Rotgardisten kommen als Veteranen aus der Kaserne. | Red Guard Drill | Red Guards leave the barracks as veterans. | SSHordeTraining | gibt RedGuardTraining
Rotgarde@Infa_ | Minigun-Drill | Minigun-Schützen kommen als Veteranen aus der Kaserne. | Minigunner Drill | Minigunners leave the barracks as veterans. | SNMiniGunnerT | gibt RedGuardTraining
Parade | Exerzierplatz | Infanterie wird 10 % schneller ausgebildet. | Drill Square | Infantry is trained 10% faster. | SNBarracks | BUILD_TIME 10% INFANTRY
Fibel | Schießfibel | Infanterie macht 5 % mehr Schaden. | Rifle Manual | Infantry does 5% more damage. | SNRedGuard | DAMAGE 5% INFANTRY
Batterie1 | Artilleriesperrfeuer 1 | Fähigkeit: ein Artillerieschlag auf ein Ziel. | Artillery Barrage 1 | Power: an artillery strike on a target. | SSBarrage | gibt ArtilleryBarrage1
Kanoniere | Kanoniere | Artillerie kommt als Veteran aus der Fabrik. | Cannoneers | Artillery leaves the factory as veterans. | SSArtilleryTraining | gibt ArtilleryTraining
Kanoniere@Tank_ | Panzerfahrer | Battlemaster kommen als Veteranen aus der Fabrik. | Tank Crews | Battlemasters leave the factory as veterans. | SNBattlemaster | gibt BattlemasterTraining
Karten | Geländekarten | Fahrzeuge schießen 5 % weiter. | Terrain Maps | Vehicles fire 5% farther. | SNInferno | RANGE 5% VEHICLE
Satellit | Satellit Yaogan | Fähigkeit: deckt ein Gebiet auf und entdeckt Getarntes. | Yaogan Satellite | Power: reveals an area and detects stealth. | SNIntCntup02 | gibt Satellit
Schwarm1 | Drohnenschwarm 1 | Fähigkeit: fünf Kampfdrohnen stürzen sich auf ein Ziel. | Drone Swarm 1 | Power: five attack drones dive on a target. | JCFSchwarm1 | gibt Schwarm1
Sternwarte | Sternwarte | Der Punkt von selbst kommt 25 % schneller. | Observatory | The point by itself comes 25% faster. | SNIntCntup01 | POINT_SPEED 25%
Reis | Reisernte | +5 % Geld aus jeder Lieferung. | Rice Harvest | +5% money from every delivery. | SNSupplyTruck | INCOME 5%
Speicher | Kornspeicher | 25 $ alle 10 Sekunden. | Granary | $25 every 10 seconds. | SNSupplyCenter | PASSIVE_INCOME 25
Bambus | Bambusgerüste | Gebäude stehen 10 % schneller. | Bamboo Scaffolds | Structures are built 10% faster. | SNDozer | BUILD_TIME 10% STRUCTURE
Ziegelei | Ziegelei | Gebäude kosten 5 % weniger. | Brickworks | Structures cost 5% less. | SNComCentr | COST 5% STRUCTURE
Hochofen | Hochofen | Fahrzeuge werden 10 % schneller gebaut. | Blast Furnace | Vehicles are built 10% faster. | SNWarFact | BUILD_TIME 10% VEHICLE
Erz | Eisenerz | Fahrzeuge kosten 5 % weniger. | Iron Ore | Vehicles cost 5% less. | SNTransport | COST 5% VEHICLE

Batterie2 | Artilleriesperrfeuer 2 | Mehr Granaten beim Sperrfeuer. | Artillery Barrage 2 | More shells in every barrage. | SSBarrage2 | gibt ArtilleryBarrage2
Batterie3 | Artilleriesperrfeuer 3 | Das größte Sperrfeuer. | Artillery Barrage 3 | The biggest barrage. | SSBarrage3 | gibt ArtilleryBarrage3
Ladeautomat | Schnelle Verschlüsse | Fahrzeuge feuern 15 % schneller. | Quick Breeches | Vehicles fire 15% faster. | SSAutoLoader | RATE_OF_FIRE 15% VEHICLE
Schwarzpulver | Schwarzpulver | Fahrzeuge machen 10 % mehr Schaden. | Black Powder | Vehicles do 10% more damage. | SNUrShells | DAMAGE 10% VEHICLE
Langrohr | Lange Rohre | Fahrzeuge schießen 10 % weiter. | Long Barrels | Vehicles fire 10% farther. | SNNukeCannon | RANGE 10% VEHICLE
Rausch1 | Kampfrausch 1 | Fähigkeit: Truppen in einem Gebiet machen kurz mehr Schaden. | Frenzy 1 | Power: troops in an area do more damage for a while. | SNFrenzy01 | gibt Frenzy1
Rausch2 | Kampfrausch 2 | Stärkerer Kampfrausch. | Frenzy 2 | A stronger frenzy. | SNFrenzy02 | gibt Frenzy2
Rausch3 | Kampfrausch 3 | Der stärkste Kampfrausch. | Frenzy 3 | The strongest frenzy. | SNFrenzy03 | gibt Frenzy3
Drachenatem | Drachenatem | Die Aufrüstung Schwarzes Napalm gratis. | Dragon Breath | The Black Napalm upgrade for free. | SSBlackNapalm | frei Upgrade_ChinaBlackNapalm
Eisenflut | Eiserne Flut | Fahrzeuge kosten 10 % weniger. | Iron Flood | Vehicles cost 10% less. | SNBattlemaster | COST 10% VEHICLE
Panzerschule | Panzerschule | Neue Fahrzeuge beginnen als Veteran. | Tank School | New vehicles start as veterans. | SNDragonTank | VETERAN 1 VEHICLE
Menschenmeer | Menschenmeer | Infanterie kostet 15 % weniger. | Human Sea | Infantry costs 15% less. | SNConscript | COST 15% INFANTRY
Bajonett | Bajonettangriff | Infanterie macht 10 % mehr Schaden. | Bayonet Charge | Infantry does 10% more damage. | SSBayonet | DAMAGE 10% INFANTRY
Politoffizier | Politoffiziere | Neue Infanterie beginnt als Veteran. | Commissars | New infantry starts as veterans. | SSAdvancedTraining | VETERAN 1 INFANTRY
Vaterland | Vaterlandsliebe | Die Aufrüstung Nationalismus gratis. | Love of Country | The Nationalism upgrade for free. | SSNationalism | frei Upgrade_Nationalism
Vaterland@Infa_ | Glühender Eifer | Die Aufrüstung Fanatismus gratis. | Burning Zeal | The Fanaticism upgrade for free. | SSNationalism | frei Upgrade_Fanaticism
Ketten | Kettenmunition | Die Aufrüstung Kettengewehre gratis, Infanterie feuert 10 % schneller. | Chain Ammunition | The Chain Guns upgrade for free, infantry fires 10% faster. | SSGattling | frei Upgrade_ChinaChainGuns ; RATE_OF_FIRE 10% INFANTRY
Teppich | Bombenteppich | Fähigkeit: ein Bomber legt einen Bombenteppich. | Carpet Bomb | Power: a bomber lays a carpet of bombs. | SNCBomber | gibt ChinaCarpetBomb
Teppich@Nuke_ | Atomarer Teppich | Fähigkeit: ein Bomber legt einen Teppich aus Atombomben. | Nuclear Carpet | Power: a bomber lays a carpet of nuclear bombs. | SSNkeCrptBmb | gibt ChinaCarpetBomb
Flieger | Fliegerschule | Flugzeuge machen 15 % mehr Schaden. | Flight School | Aircraft do 15% more damage. | SNMig | DAMAGE 15% AIRCRAFT
Schwarm2 | Drohnenschwarm 2 | Neun Kampfdrohnen im Schwarm. | Drone Swarm 2 | Nine attack drones in the swarm. | JCFSchwarm2 | gibt Schwarm2
Schwarm3 | Drohnenschwarm 3 | Vierzehn Kampfdrohnen im Schwarm. | Drone Swarm 3 | Fourteen attack drones in the swarm. | JCFSchwarm3 | gibt Schwarm3
Puls | Elektromagnetischer Puls | Fähigkeit: legt Fahrzeuge und Gebäude in einem Gebiet lahm. | EMP Pulse | Power: shuts down vehicles and structures in an area. | SSEMP | gibt EMPPulse
Landung1 | Panzer am Fallschirm 1 | Fähigkeit: Battlemaster springen über dem Ziel ab. | Tank Drop 1 | Power: Battlemasters parachute onto the target. | SSTankDrop | gibt TankParadrop1
Landung2 | Panzer am Fallschirm 2 | Mehr Panzer springen ab. | Tank Drop 2 | More tanks parachute in. | SSTankDrop2 | gibt TankParadrop2
Landung3 | Panzer am Fallschirm 3 | Die größte Panzerlandung. | Tank Drop 3 | The biggest tank drop. | SSTankDrop3 | gibt TankParadrop3
Sprung1 | Fallschirmjäger 1 | Fähigkeit: Infanterie springt über dem Ziel ab. | Paradrop 1 | Power: infantry parachutes onto the target. | SACParatroopers | gibt InfantryParadrop1
Sprung2 | Fallschirmjäger 2 | Mehr Infanterie springt ab. | Paradrop 2 | More infantry parachutes in. | SACParatroopers2 | gibt InfantryParadrop2
Sprung3 | Fallschirmjäger 3 | Die größte Luftlandung. | Paradrop 3 | The biggest paradrop. | SACParatroopers3 | gibt InfantryParadrop3

Minenfeld | Minenfeld | Fähigkeit: ein Flugzeug verstreut Minen. | Cluster Mines | Power: a plane scatters mines. | SSClusterMines | gibt ClusterMines
Tore | Schwere Tore | Gebäude nehmen 10 % weniger Schaden. | Heavy Gates | Structures take 10% less damage. | SNPropCentr | ARMOR 10% STRUCTURE
Quader | Granitquader | Gebäude nehmen weitere 10 % weniger Schaden. | Granite Blocks | Structures take another 10% less damage. | SNWall | ARMOR 10% STRUCTURE
Maurer | Ewige Baustelle | Gebäude reparieren sich langsam selbst. | Endless Repair | Structures slowly repair themselves. | SSConstructDemo | HEAL 0.3% STRUCTURE
Werft1 | Notreparatur 1 | Fähigkeit: repariert Fahrzeuge in einem Gebiet. | Emergency Repair 1 | Power: repairs vehicles in an area. | SSRepair | gibt EmergencyRepair1
Werft2 | Notreparatur 2 | Repariert mehr. | Emergency Repair 2 | Repairs more. | SSRepair2 | gibt EmergencyRepair2
Werft3 | Notreparatur 3 | Die stärkste Notreparatur. | Emergency Repair 3 | The strongest emergency repair. | SSRepairDrone | gibt EmergencyRepair3
Schweisser | Schweißer an Bord | Fahrzeuge reparieren sich langsam selbst. | Welders on Board | Vehicles slowly repair themselves. | SNWarFact | HEAL 0.5% VEHICLE
Schuppen | Drachenschuppen | Fahrzeuge nehmen 10 % weniger Schaden. | Dragon Scales | Vehicles take 10% less damage. | SNOverlord | ARMOR 10% VEHICLE
Wachturm | Wachtürme | Stellungen machen 15 % mehr Schaden. | Watchtowers | Base defenses do 15% more damage. | SNGatTower | DAMAGE 15% FS_BASE_DEFENSE
Doppelwache | Doppelte Wache | Stellungen feuern 15 % schneller. | Double Watch | Base defenses fire 15% faster. | SSOLGattling | RATE_OF_FIRE 15% FS_BASE_DEFENSE
Signalfeuer | Signalfeuer | Stellungen schießen 10 % weiter. | Signal Fires | Base defenses fire 10% farther. | SNPropSpeaker | RANGE 10% FS_BASE_DEFENSE
Fundament | Tiefe Fundamente | Stellungen nehmen 15 % weniger Schaden. | Deep Foundations | Base defenses take 15% less damage. | SNBunker | ARMOR 15% FS_BASE_DEFENSE
Schnellbeton | Schnellbeton | Stellungen kosten 20 % weniger und stehen 20 % schneller. | Fast Concrete | Base defenses cost 20% less and are built 20% faster. | SSOLBunker | COST 20% FS_BASE_DEFENSE ; BUILD_TIME 20% FS_BASE_DEFENSE
Heilkunst | Alte Heilkunst | Infanterie heilt sich langsam selbst. | Ancient Medicine | Infantry slowly heals itself. | SSTechHospital_L | HEAL 0.5% INFANTRY
Lamellen | Lamellenpanzer | Infanterie nimmt 10 % weniger Schaden. | Lamellar Armor | Infantry takes 10% less damage. | SNTankHunter | ARMOR 10% INFANTRY
Standhaft | Standhaftigkeit | Infanterie nimmt weitere 10 % weniger Schaden. | Steadfast | Infantry takes another 10% less damage. | SSHoldLine | ARMOR 10% INFANTRY
Titan | Titanhaut | Die Aufrüstung Flugzeugpanzerung gratis. | Titanium Skin | The Aircraft Armor upgrade for free. | SSMigArmor | frei Upgrade_ChinaAircraftArmor
Abfang | Abfangjäger | Flugzeuge feuern 20 % schneller. | Interceptors | Aircraft fire 20% faster. | SNMig | RATE_OF_FIRE 20% AIRCRAFT
Stimme | Stimme des Volkes | Die Aufrüstung Unterschwellige Botschaften gratis. | Voice of the People | The Subliminal Messaging upgrade for free. | SSSobMsge | frei Upgrade_ChinaSubliminalMessaging

Karawane | Kamelkarawane | +10 % Geld aus jeder Lieferung. | Camel Caravan | +10% money from every delivery. | SSChinaSupplyTruck | INCOME 10%
Hafen | Seehafen | +15 % Geld aus jeder Lieferung. | Sea Port | +15% money from every delivery. | SNSupplyCenter | INCOME 15%
Weltmarkt | Weltmarkt | Weitere 15 % Geld aus jeder Lieferung. | World Market | Another 15% money from every delivery. | SNSupplyTruck | INCOME 15%
Geldhack1 | Geldraub 1 | Fähigkeit: stiehlt Geld vom Gegner. | Cash Hack 1 | Power: steals money from an enemy. | SSCashHack | gibt CashHack1
Geldhack2 | Geldraub 2 | Stiehlt mehr Geld. | Cash Hack 2 | Steals more money. | SSCashHack2 | gibt CashHack2
Geldhack3 | Geldraub 3 | Der größte Geldraub. | Cash Hack 3 | The biggest cash hack. | SSCashHack3 | gibt CashHack3
Volkskasse1 | Volkskasse 1 | 50 $ alle 10 Sekunden. | People's Bank 1 | $50 every 10 seconds. | SSCashHack | PASSIVE_INCOME 50
Volkskasse2 | Volkskasse 2 | Weitere 75 $ alle 10 Sekunden. | People's Bank 2 | Another $75 every 10 seconds. | SSCashHack2 | PASSIVE_INCOME 75
Volkskasse3 | Volkskasse 3 | Weitere 100 $ alle 10 Sekunden. | People's Bank 3 | Another $100 every 10 seconds. | SSCashHack3 | PASSIVE_INCOME 100
Rechenhalle | Rechenhalle | 100 $ alle 10 Sekunden. | Computing Hall | $100 every 10 seconds. | SNIntCnt | PASSIVE_INCOME 100
Planjahr | Fünfjahresplan | Gebäude stehen 15 % schneller. | Five-Year Plan | Structures are built 15% faster. | SNDozer | BUILD_TIME 15% STRUCTURE
Fliessband | Fließband | Fahrzeuge werden 15 % schneller gebaut. | Assembly Line | Vehicles are built 15% faster. | SNWarFact | BUILD_TIME 15% VEHICLE
Sprungvorn | Sprung nach vorn | Alles wird 15 % schneller gebaut. | Leap Forward | Everything is built 15% faster. | SNGeneral | BUILD_TIME 15%
Werkbank | Billige Werkbank | Infanterie und Fahrzeuge kosten 5 % weniger. | Cheap Workbench | Infantry and vehicles cost 5% less. | SNWorker | COST 5% INFANTRY VEHICLE
Stahlwerke | Volkseigene Stahlwerke | Fahrzeuge und Flugzeuge kosten 10 % weniger. | State Steelworks | Vehicles and aircraft cost 10% less. | SNInferno | COST 10% VEHICLE AIRCRAFT
Weltfabrik | Fabrik der Welt | Alles kostet 10 % weniger. | Factory of the World | Everything costs 10% less. | SNWarFact | COST 10% ; UPGRADE_COST 10%
Pruefung | Beamtenprüfung | Der Punkt von selbst kommt 50 % schneller. | Imperial Exam | The point by itself comes 50% faster. | SNHacker2 | POINT_SPEED 50%
Seidenbau | Papier und Kompass | Aufrüstungen kosten 15 % weniger. | Paper and Compass | Upgrades cost 15% less. | SSNetHack | UPGRADE_COST 15%
Akademie | Kaiserliche Akademie | Der Punkt von selbst kommt weitere 50 % schneller. | Imperial Academy | The point by itself comes another 50% faster. | SNBLKLotus2 | POINT_SPEED 50%
Arbeitsdienst | Arbeitsdienst | Planierraupen kosten 25 % weniger. | Labor Service | Dozers cost 25% less. | SNDozer | COST 25% DOZER
Schnelldrill | Massenaufruf | Infanterie wird 20 % schneller ausgebildet. | Mass Muster | Infantry is trained 20% faster. | SNConscript | BUILD_TIME 20% INFANTRY
Montage | Flugzeugwerke | Flugzeuge werden 20 % schneller gebaut. | Aircraft Works | Aircraft are built 20% faster. | SNAirfield | BUILD_TIME 20% AIRCRAFT
"""

DOKTRINEN = {1: ('Roter Sturm', 'Artillerie, Drohnen, Massen und Panzer. Gilt für das ganze Spiel.', 'Red Storm', 'Artillery, drones, masses and tanks. For the whole game.', 'SNFrenzy03'),
             2: ('Große Mauer', 'Feste Bauten, Stellungen, Minen und Reparatur. Gilt für das ganze Spiel.', 'Great Wall', 'Strong structures, defenses, mines and repair. For the whole game.', 'SNWall'),
             3: ('Seidenstraße', 'Handel, Geldraub, billig und schnell bauen. Gilt für das ganze Spiel.', 'Silk Road', 'Trade, cash hacks, cheap and fast production. For the whole game.', 'SSChinaSupplyTruck')}

#  Das Ende jeder Doktrin, je General: Kürzel | Name | Beschreibung | Name (en) | Beschreibung (en) | Bild | Wirkung
MEISTER = {
    1: {'': 'Dongfeng | Dongfeng-Salve | Fähigkeit: acht Dongfeng-Raketen auf ein Ziel. | Dongfeng Salvo | Power: eight Dongfeng missiles on one target. | JCFDongfeng | gibt Dongfeng',
        'Tank_': 'Stahlregen | Stahlregen | Fähigkeit: panzerbrechende Granaten auf ein großes Gebiet. | Steel Rain | Power: armor-piercing shells on a large area. | JCFStahlregen | gibt Stahlregen',
        'Infa_': 'Feuerdrachen | Feuerdrachen | Fähigkeit: vierzig alte Feuerraketen setzen ein Gebiet in Brand. | Fire Dragons | Power: forty ancient fire rockets set an area ablaze. | JCFFeuerdrachen | gibt Feuerdrachen',
        'Nuke_': 'Atomgranate | Atomgranate | Fähigkeit: eine einzelne Atomgranate aus großer Entfernung. | Atomic Shell | Power: a single atomic shell from far away. | JCFAtomgranate | gibt Atomgranate'},
    2: {'': 'Himmelstor | Himmelstor | Stellungen: 20 % weniger Schaden und Selbstreparatur. | Heavenly Gate | Base defenses take 20% less damage and repair themselves. | SNGatTower | ARMOR 20% FS_BASE_DEFENSE ; HEAL 1% FS_BASE_DEFENSE',
        'Tank_': 'Stahlwall | Stahlwall | Fahrzeuge nehmen weitere 15 % weniger Schaden. | Wall of Steel | Vehicles take another 15% less damage. | SNEmpTank | ARMOR 15% VEHICLE',
        'Infa_': 'Tonarmee | Terrakotta-Armee | Infanterie nimmt weitere 15 % weniger Schaden, Stellungen auch. | Terracotta Army | Infantry and base defenses take another 15% less damage. | SNSuperBunk | ARMOR 15% INFANTRY FS_BASE_DEFENSE',
        'Nuke_': 'Bleimantel | Bleimantel | Gebäude nehmen weitere 20 % weniger Schaden. | Lead Jacket | Structures take another 20% less damage. | SNAdvReactor | ARMOR 20% STRUCTURE'},
    3: {'': 'Handelsmacht | Handelsmacht | 250 $ alle 10 Sekunden. | Trade Power | $250 every 10 seconds. | SNGeneral | PASSIVE_INCOME 250',
        'Tank_': 'Kombinat | Stahlkombinat | Fahrzeuge kosten weitere 15 % weniger, 100 $ alle 10 Sekunden. | Steel Combine | Vehicles cost another 15% less, $100 every 10 seconds. | SNOverlord | COST 15% VEHICLE ; PASSIVE_INCOME 100',
        'Infa_': 'Volksheer | Volksheer | Infanterie kostet weitere 20 % weniger, 100 $ alle 10 Sekunden. | People\'s Army | Infantry costs another 20% less, $100 every 10 seconds. | SNMiniGunner | COST 20% INFANTRY ; PASSIVE_INCOME 100',
        'Nuke_': 'Atomstrom | Atomstrom | +15 % Geld aus Lieferungen und 125 $ alle 10 Sekunden. | Atomic Power | +15% money from deliveries and $125 every 10 seconds. | SNAdvReactor | INCOME 15% ; PASSIVE_INCOME 125'},
}

#  Je Seite die Äste: "Feld > Feld > (Ast ; Ast)". Kommando, Super, Flug = die Sondereinheiten des Generals, Meister = MEISTER,
#  {A|B} = beim ersten passenden General (leer = alle)
BAUM = {
    0: ['Batterie1 > ( Kanoniere > Karten ; Hochofen > Erz )', 'Rotgarde > ( Parade > Fibel )', 'Satellit > ( Sternwarte ; Schwarm1 )', 'Reis > Speicher', 'Bambus > Ziegelei'],
    1: ['Batterie2 > ( Batterie3 > Ladeautomat > Meister ; Schwarzpulver > Langrohr )',
        'Eisenflut > ( Panzerschule > Super ; Drachenatem )',
        'Menschenmeer > ( Bajonett > Politoffizier > Kommando ; Vaterland > Ketten )',
        'Rausch1 > Rausch2 > Rausch3',
        'Schwarm2 > ( Schwarm3 > Puls ; Teppich > Flieger > Flug )',
        'LANDUNG'],
    2: ['Tore > ( Quader > Maurer ; Minenfeld > Stimme )',
        'Wachturm > ( Doppelwache > Signalfeuer > Meister ; Schnellbeton > Fundament )',
        'Werft1 > ( Werft2 > Werft3 ; Schweisser > Schuppen > Super )',
        'Heilkunst > Lamellen > Standhaft > Kommando',
        'Titan > Abfang > Flug'],
    3: ['Karawane > ( Hafen > Weltmarkt > Meister ; HACK )',
        'Werkbank > ( Stahlwerke > Weltfabrik ; Arbeitsdienst )',
        'Planjahr > ( Fliessband > Sprungvorn > Super ; Schnelldrill > Kommando ; Montage > Flug )',
        'Pruefung > ( Seidenbau ; Akademie )', 'Rechenhalle'],
}
JE = {'LANDUNG': {'': None, 'Nuke_': None, 'Tank_': 'Landung1 > Landung2 > Landung3', 'Infa_': 'Sprung1 > Sprung2 > Sprung3'},
      'HACK': {'': 'Geldhack1 > Geldhack2 > Geldhack3', 'Nuke_': 'Geldhack1 > Geldhack2 > Geldhack3', 'Tank_': 'Volkskasse1 > Volkskasse2 > Volkskasse3', 'Infa_': 'Volkskasse1 > Volkskasse2 > Volkskasse3'}}

FREI = ('Kommando', 'Super', 'Flug')
ART = {'Kommando': ('Kommando-Einheit', 'Commando'), 'Super': ('Supereinheit', 'Super unit'), 'Flug': ('Spezialflugzeug', 'Special aircraft')}


def zeile(z):
    k, name, text, en, text_en, bild, wirkung = [t.strip() for t in z.split('|')]
    tut = dict(gibt=[], frei=[], wirkt=[])
    for w in wirkung.split(';'):
        a, *rest = w.split()
        if a in ('gibt', 'frei'):
            tut[a] += rest
        else:
            tut['wirkt'].append(' '.join([a, *rest]))
    return k, dict(name=name, text=text, en=en, text_en=text_en, bild=bild, tut=tut)


KNOTEN = dict(zeile(z) for z in FELDER.strip().split('\n') if z.strip())


def ast(text, v):
    """'A > ( B ; C > D )' -> ('A', [('B', []), ('C', [('D', [])])])"""
    w = text.replace('(', ' ( ').replace(')', ' ) ').split()

    def eins(i):
        k, i, kinder = w[i], i + 1, []
        if i < len(w) and w[i] == '>':
            if w[i + 1] == '(':
                i += 2
                while True:
                    a, i = eins(i)
                    kinder.append(a)
                    if w[i] == ')':
                        i += 1
                        break
                    i += 1      # ;
            else:
                a, i = eins(i + 1)
                kinder.append(a)
        if k in JE:
            return (ast(JE[k][v], v) if JE[k][v] else None), i
        return (k, [a for a in kinder if a]), i
    a, i = eins(0)
    if i != len(w):
        raise SystemExit(f'china_forschung_baum: {text}: Rest {w[i:]}')
    return a


def felder(v, einheiten):
    """Alle Felder des Generals v; einheiten[art] = (Name, Name en, Bild) der Sondereinheiten.
    eigen = das Feld (oder eines davor) unterscheidet sich von General zu General und bekommt eine eigene Wissenschaft."""
    aus = []
    for seite, aeste in BAUM.items():
        frei = [0]

        def lege(a, spalte, vor, eigen):
            k, kinder = a
            eigen = eigen or k in FREI or k == 'Meister' or any(f'{k}@{g}' in KNOTEN for g in GENERAELE) or k[:7] in ('Landung', 'Geldhac', 'Volkska') or k[:6] == 'Sprung' and k[-1] in '123'
            if k in FREI:
                name, en, bild = einheiten[k]
                d = dict(name=name, en=en, bild=bild, text=f'{ART[k][0]}: schaltet {name} zum Bauen frei.', text_en=f'{ART[k][1]}: unlocks {en}.', tut=dict(gibt=[k], frei=[], wirkt=[]))
            elif k == 'Meister':
                k, d = zeile(MEISTER[seite][v])
            else:
                d = KNOTEN.get(f'{k}@{v}') or KNOTEN[k]
            f = dict(d, k=f'{seite}{k}', seite=seite, spalte=spalte, vor=vor, preis=PREIS[spalte], eigen=eigen)
            aus.append(f)
            z = [lege(b, spalte + 1, f['k'], eigen) for b in kinder]
            if not z:
                z = [frei[0]]
                frei[0] += 100
            f['zeile'] = (z[0] + z[-1]) // 2
            return f['zeile']
        z = [lege(b, 1, f'{seite}Doktrin' if seite else None, False) for b in (ast(t, v) for t in aeste) if b]
        if seite:
            name, text, en, text_en, bild = DOKTRINEN[seite]
            aus.append(dict(k=f'{seite}Doktrin', seite=seite, spalte=0, zeile=(z[0] + z[-1]) // 2, vor=None, name=name, text=text, en=en, text_en=text_en, bild=bild, preis=0,
                            tut=dict(gibt=[], frei=[], wirkt=[]), eigen=False))
    return aus


#  Art, Anzahl, Punkte, Text, Text (en), KindOf
MEILENSTEINE = [('MONEY_EARNED', n, p, f'{n:,} $ verdient'.replace(',', '.'), f'${n:,} earned', '') for n, p in
                ((4000, 1), (9000, 1), (18000, 1), (30000, 1), (45000, 1), (70000, 1), (100000, 1), (140000, 2), (200000, 2))] + \
               [('UNITS_BUILT', n, 1, f'{n} Einheiten gebaut', f'{n} units built', '') for n in (25, 60, 100, 160, 240)] + \
               [('UNITS_DESTROYED', n, p, f'{n} Einheiten zerstört', f'{n} units destroyed', '') for n, p in ((8, 1), (20, 1), (40, 1), (70, 1), (100, 1), (150, 1), (220, 2))] + \
               [('BUILDINGS_DESTROYED', n, p, f'{n} Gebäude zerstört', f'{n} buildings destroyed', '') for n, p in ((2, 1), (5, 1), (9, 1), (14, 1), (22, 2))] + \
               [('BUILDINGS_CAPTURED', n, 1, f'{n}. Gebäude eingenommen', f'{n} captured', '') for n in (1, 2, 4)] + \
               [('OWNS', n, 1, t, e, k) for t, e, n, k in (
                   ('Kaserne gebaut', 'Barracks built', 1, 'FS_BARRACKS'), ('Kriegsfabrik gebaut', 'War factory built', 1, 'FS_WARFACTORY'),
                   ('Flugplatz gebaut', 'Airfield built', 1, 'FS_AIRFIELD'), ('Propagandazentrum', 'Propaganda center', 1, 'FS_ADVANCED_TECH'),
                   ('Drei Reaktoren', 'Three reactors', 3, 'FS_POWER'), ('Atomrakete gebaut', 'Nuclear missile built', 1, 'FS_SUPERWEAPON'),
                   ('Zwei Nachschubzentren', 'Two supply centers', 2, 'FS_SUPPLY_CENTER'), ('6 Stellungen', '6 base defenses', 6, 'FS_BASE_DEFENSE'))]
