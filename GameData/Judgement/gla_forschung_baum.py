"""Der Forschungsbaum der GLA: das lesen gla_forschung.py (Spieldaten) und die Vorschau.

Seiten: 0 Grundlagen, 1 Offensiv, 2 Defensiv, 3 Passiv. Der Baum wächst von links nach rechts: Spalte 0 ist die Wahl der
Doktrin, danach die Stufen 1 bis 5 mit steigendem Preis. felder(v) rechnet die Plätze aus.
"""
PREIS = {1: 1, 2: 1, 3: 2, 4: 2, 5: 3}
SEITEN = ('Grundlagen', 'Offensiv', 'Defensiv', 'Passiv')
AB_PUNKTEN = 3
GENERAELE = ('', 'Chem_', 'Slth_', 'Demo_')

#  Kürzel: (Name, Beschreibung, Bild, gibt = Fähigkeit oder Freischaltung | frei = Aufrüstung | wirkt = [(Art, Wert, KindOf ...)])
KNOTEN = {
    'Spaeher': ('Hinterhalt-Späher', 'Fähigkeit: tarnt eine kleine Gruppe Infanterie für 40 Sekunden.', 'SSCamoflage', {'gibt': 'Spaeher'}),
    'Ortung': ('Schrott-Ortung', 'Zeigt Wrackteile auf der Minikarte.', 'SSRadarVanScan', {'wirkt': [('SALVAGE_RADAR', '1')]}),
    'Moerser1': ('Mörserschlag 1', 'Fähigkeit: ein kleiner Mörserschlag auf ein Ziel.', 'SSBarrage', {'gibt': 'Moerser1'}),
    'Hinterhalt1': ('Rebellen-Hinterhalt 1', 'Fähigkeit: Rebellen tauchen an einer Stelle auf.', 'SSGLAAmbush', {'gibt': 'Ambush1'}),
    'Fleiss': ('Fleißige Arbeiter', '+5 % Geld aus jeder Lieferung.', 'SUWorker', {'wirkt': [('INCOME', '5%')]}),
    'Bautrupp': ('Bautrupp', 'Gebäude stehen 10 % schneller.', 'SSConstructDemo', {'wirkt': [('BUILD_TIME', '10%', 'STRUCTURE')]}),
    'Guenstig': ('Günstige Bauten', 'Gebäude kosten 5 % weniger.', 'SUHeadquarters', {'wirkt': [('COST', '5%', 'STRUCTURE')]}),
    'Ausbildung': ('Infanterieausbildung', 'Infanterie kostet 10 % weniger.', 'SURebel', {'wirkt': [('COST', '10%', 'INFANTRY')]}),
    'Werkstatt': ('Werkstatt', 'Fahrzeuge werden 10 % schneller gebaut.', 'SUArmsDealer', {'wirkt': [('BUILD_TIME', '10%', 'VEHICLE')]}),
    'Technical': ('Technical-Training', 'Technicals kommen als Veteranen aus der Fabrik.', 'SSTechTraining', {'gibt': 'TechnicalTraining'}),
    'Hinterhalt2': ('Rebellen-Hinterhalt 2', 'Mehr Rebellen beim Hinterhalt.', 'SSGLAAmbush2', {'gibt': 'Ambush2'}),
    'Zulauf': ('Zulauf', 'Infanterie wird 20 % schneller ausgebildet.', 'SURPG', {'wirkt': [('BUILD_TIME', '20%', 'INFANTRY')]}),
    'Hinterhalt3': ('Rebellen-Hinterhalt 3', 'Die größte Gruppe beim Hinterhalt.', 'SSGLAAmbush3', {'gibt': 'Ambush3'}),
    'Tunnel': ('Tunnelangriff', 'Fähigkeit: ein Tunnel bricht an beliebiger Stelle auf.', 'SUSneakAttack', {'gibt': 'SneakAttack'}),
    'Blitz': ('Blitzüberfall', 'Infanterie feuert 20 % schneller.', 'SUTerrorist', {'wirkt': [('RATE_OF_FIRE', '20%', 'INFANTRY')]}),
    'Moerser2': ('Mörserschlag 2', 'Mehr Granaten beim Mörserschlag.', 'SSBarrage2', {'gibt': 'Moerser2'}),
    'Richtschuetzen': ('Richtschützen', 'Fahrzeuge schießen 10 % weiter.', 'SUScudLauncher', {'wirkt': [('RANGE', '10%', 'VEHICLE')]}),
    'Moerser3': ('Mörserschlag 3', 'Der größte Mörserschlag.', 'SSBarrage3', {'gibt': 'Moerser3'}),
    'Lader': ('Schnelle Lader', 'Fahrzeuge feuern 15 % schneller.', 'SSGattling', {'wirkt': [('RATE_OF_FIRE', '15%', 'VEHICLE')]}),
    'Scharf': ('Scharfe Munition', 'Infanterie macht 10 % mehr Schaden.', 'SSMachineGun', {'wirkt': [('DAMAGE', '10%', 'INFANTRY')]}),
    'Freiwillige': ('Freiwillige', 'Infanterie kostet 10 % weniger.', 'SUAngryMob', {'wirkt': [('COST', '10%', 'INFANTRY')]}),
    'VetInf': ('Kampferprobt', 'Neue Infanterie beginnt als Veteran.', 'SSAdvancedTraining', {'wirkt': [('VETERAN', '1', 'INFANTRY')]}),
    'Todesmut': ('Todesmut', 'Infanterie: +15 % Schaden und 15 % weniger Treffer-Schaden.', 'SSArmMob', {'wirkt': [('DAMAGE', '15%', 'INFANTRY'), ('ARMOR', '15%', 'INFANTRY')]}),
    'Kaliber': ('Größeres Kaliber', 'Fahrzeuge machen 10 % mehr Schaden.', 'SSToxinShells', {'wirkt': [('DAMAGE', '10%', 'VEHICLE')]}),
    'Schrott': ('Schrottpanzer', 'Fahrzeuge kosten 10 % weniger.', 'SUTechnical', {'wirkt': [('COST', '10%', 'VEHICLE')]}),
    'Schicht': ('Nachtschicht', 'Fahrzeuge werden 15 % schneller gebaut.', 'SURocketBuggy', {'wirkt': [('BUILD_TIME', '15%', 'VEHICLE')]}),
    'VetFahr': ('Erfahrene Fahrer', 'Neue Fahrzeuge beginnen als Veteran.', 'SUMarauder', {'wirkt': [('VETERAN', '1', 'VEHICLE')]}),
    'Kopfgeld1': ('Kopfgeld 1', 'Geld für jeden zerstörten Gegner.', 'SSCashBounty', {'gibt': 'CashBounty1'}),
    'Geschosse': ('AP-Geschosse', 'Die Aufrüstung AP-Geschosse gratis.', 'SSAPShells', {'frei': 'Upgrade_GLAAPBullets'}),
    'Kopfgeld2': ('Kopfgeld 2', 'Mehr Geld für jeden zerstörten Gegner.', 'SSCashBounty2', {'gibt': 'CashBounty2'}),
    'Raketen': ('AP-Raketen', 'Die Aufrüstung AP-Raketen gratis, Flugzeuge +15 % Schaden.', 'SSAPRockets', {'frei': 'Upgrade_GLAAPRockets', 'wirkt': [('DAMAGE', '15%', 'AIRCRAFT')]}),
    'Reparatur1': ('Notreparatur 1', 'Fähigkeit: repariert Fahrzeuge in einem Gebiet.', 'SSRepair', {'gibt': 'EmergencyRepair1'}),
    'Pflege': ('Selbstreparatur Bauten', 'Gebäude reparieren sich langsam selbst.', 'SUPalace', {'wirkt': [('HEAL', '0.3%', 'STRUCTURE')]}),
    'Reparatur2': ('Notreparatur 2', 'Repariert mehr.', 'SSRepair2', {'gibt': 'EmergencyRepair2'}),
    'Schrauber': ('Bordschrauber', 'Fahrzeuge reparieren sich langsam selbst.', 'SSJunkRepair', {'wirkt': [('HEAL', '0.5%', 'VEHICLE')]}),
    'Reparatur3': ('Notreparatur 3', 'Die stärkste Notreparatur.', 'SSRepairDrone', {'gibt': 'EmergencyRepair3'}),
    'Sandsaecke': ('Sandsäcke', 'Stellungen nehmen 15 % weniger Schaden.', 'SUBarricade', {'wirkt': [('ARMOR', '15%', 'FS_BASE_DEFENSE')]}),
    'Munition': ('Volle Lager', 'Stellungen machen 15 % mehr Schaden.', 'SUStinger', {'wirkt': [('DAMAGE', '15%', 'FS_BASE_DEFENSE')]}),
    'Ausguck': ('Ausguck', 'Stellungen schießen 10 % weiter.', 'SUTunnel', {'wirkt': [('RANGE', '10%', 'FS_BASE_DEFENSE')]}),
    'Befestigt': ('Befestigte Bauten', 'Die Aufrüstung Befestigte Struktur gratis.', 'SUEliteGrd', {'frei': 'Upgrade_GLAFortifiedStructure'}),
    'Bastler': ('Bastler', 'Sprengfallen kosten 25 % weniger.', 'SSHideBomb', {'wirkt': [('COST', '25%', 'DEMOTRAP')]}),
    'Fallen1': ('Fallenfeld 1', 'Fähigkeit: verlegt mehrere Sprengfallen auf einmal.', 'SUBBTrap', {'gibt': 'Fallen1'}),
    'Ladung': ('Stärkere Ladung', 'Sprengfallen machen 25 % mehr Schaden.', 'SUAdvDeTrap', {'wirkt': [('DAMAGE', '25%', 'DEMOTRAP')]}),
    'Fallen2': ('Fallenfeld 2', 'Mehr Sprengfallen auf einmal.', 'SSProximity', {'gibt': 'Fallen2'}),
    'Fallen3': ('Fallenfeld 3', 'Das größte Fallenfeld.', 'SSDetonateDemo', {'gibt': 'Fallen3'}),
    'Tarnkleidung': ('Tarnkleidung', 'Die Aufrüstung Tarnung für Rebellen gratis.', 'SUcamo', {'frei': 'Upgrade_GLACamouflage'}),
    'Deckung': ('Deckung', 'Infanterie nimmt 10 % weniger Schaden.', 'SUJermanKell1', {'wirkt': [('ARMOR', '10%', 'INFANTRY')]}),
    'Tarnfeld': ('Tarnfeld', 'Fähigkeit: macht Einheiten in einem Gebiet unsichtbar.', 'SUGPS01', {'gibt': 'GPSScrambler'}),
    'Lehm': ('Lehmziegel', 'Gebäude kosten 10 % weniger.', 'SUBarracks', {'wirkt': [('COST', '10%', 'STRUCTURE')]}),
    'Schanzen': ('Schanzen', 'Stellungen stehen 20 % schneller.', 'SUBarricade', {'wirkt': [('BUILD_TIME', '20%', 'FS_BASE_DEFENSE')]}),
    'Mauern': ('Dicke Mauern', 'Gebäude nehmen 15 % weniger Schaden.', 'SUPrison', {'wirkt': [('ARMOR', '15%', 'STRUCTURE')]}),
    'Entfuehrer': ('Entführer', 'Schaltet den Entführer frei.', 'SUHijacker', {'gibt': 'Hijacker'}),
    'Handel1': ('Handelswege', '+10 % Geld aus jeder Lieferung.', 'SUSupplyCenter', {'wirkt': [('INCOME', '10%')]}),
    'Spenden1': ('Spenden', '50 $ alle 10 Sekunden.', 'SSCashHack', {'wirkt': [('PASSIVE_INCOME', '50')]}),
    'Handel2': ('Karawanen', '+15 % Geld aus jeder Lieferung.', 'SUBlackMarket', {'wirkt': [('INCOME', '15%')]}),
    'Spenden2': ('Schwarze Kassen', 'Weitere 100 $ alle 10 Sekunden.', 'SSCashHack2', {'wirkt': [('PASSIVE_INCOME', '100')]}),
    'PKopfgeld1': ('Kopfgeld 1', 'Geld für jeden zerstörten Gegner.', 'SSCashBounty', {'gibt': 'CashBounty1'}),
    'Schuhe': ('Arbeiterschuhe', 'Die Aufrüstung Schuhe für Arbeiter gratis.', 'SUShoes', {'frei': 'Upgrade_GLAWorkerShoes'}),
    'PKopfgeld2': ('Kopfgeld 2', 'Mehr Geld für jeden zerstörten Gegner.', 'SSCashBounty2', {'gibt': 'CashBounty2'}),
    'Pluenderer': ('Schrottverwerter', 'Die Aufrüstung Schrottreparatur gratis.', 'SSJunkRepair', {'frei': 'Upgrade_GLAJunkRepair'}),
    'PKopfgeld3': ('Kopfgeld 3', 'Das höchste Kopfgeld.', 'SSCashBounty3', {'gibt': 'CashBounty3'}),
    'Rabatt1': ('Mengenrabatt', 'Infanterie und Fahrzeuge kosten 5 % weniger.', 'SUFakeUpgrade', {'wirkt': [('COST', '5%', 'INFANTRY', 'VEHICLE')]}),
    'Rabatt2': ('Gebrauchte Pläne', 'Aufrüstungen kosten 15 % weniger.', 'SSScorpionRocketBuild', {'wirkt': [('UPGRADE_COST', '15%')]}),
    'Rabatt3': ('Altes Baumaterial', 'Gebäude kosten 15 % weniger.', 'SUFakeToggle', {'wirkt': [('COST', '15%', 'STRUCTURE')]}),
    'Rabatt4': ('Ersatzteillager', 'Fahrzeuge und Flugzeuge kosten 10 % weniger.', 'SUScorpion', {'wirkt': [('COST', '10%', 'VEHICLE', 'AIRCRAFT')]}),
    'Rabatt5': ('Großeinkauf', 'Alles kostet weitere 10 % weniger.', 'SUBlackMarket', {'wirkt': [('COST', '10%'), ('UPGRADE_COST', '10%')]}),
    'Tempo1': ('Baukolonne', 'Gebäude stehen 15 % schneller.', 'SSConstructDemo', {'wirkt': [('BUILD_TIME', '15%', 'STRUCTURE')]}),
    'Tempo2': ('Schnellausbildung', 'Infanterie wird 15 % schneller ausgebildet.', 'SURebel', {'wirkt': [('BUILD_TIME', '15%', 'INFANTRY')]}),
    'Tempo3': ('Fließband', 'Fahrzeuge werden 15 % schneller gebaut.', 'SUArmsDealer', {'wirkt': [('BUILD_TIME', '15%', 'VEHICLE')]}),
    'Tempo4': ('Flugzeugbauer', 'Flugzeuge werden 20 % schneller gebaut.', 'JGGSymbolPlatz0', {'wirkt': [('BUILD_TIME', '20%', 'AIRCRAFT')]}),
    'Tempo5': ('Rund um die Uhr', 'Alles wird weitere 15 % schneller gebaut.', 'SUPalace', {'wirkt': [('BUILD_TIME', '15%')]}),
    'Tageloehner': ('Tagelöhner', 'Arbeiter kosten 25 % weniger.', 'SUWorker', {'wirkt': [('COST', '25%', 'DOZER')]}),
    'Funknetz': ('Funknetz', 'Die Aufrüstung Radarscan gratis.', 'SURadarVan', {'frei': 'Upgrade_GLARadarVanScan'}),
    'Platten': ('Panzerplatten', 'Fahrzeuge nehmen 10 % weniger Schaden.', 'SSCompositeArmor', {'wirkt': [('ARMOR', '10%', 'VEHICLE')]}),
    'Nachtmarsch': ('Nachtmarsch', 'Infanterie nimmt 5 % weniger Schaden.', 'JGISymbolSchatten', {'wirkt': [('ARMOR', '5%', 'INFANTRY')]}),
    'Drill': ('Schießübungen', 'Infanterie macht 5 % mehr Schaden.', 'JGISymbolMgSchuetze', {'wirkt': [('DAMAGE', '5%', 'INFANTRY')]}),
    'Mechaniker': ('Mechaniker', 'Fahrzeuge reparieren sich ganz langsam selbst.', 'JGISymbolWorker', {'wirkt': [('HEAL', '0.2%', 'VEHICLE')]}),
    'Bauplaene': ('Baupläne', 'Aufrüstungen kosten 5 % weniger.', 'SSControlRods', {'wirkt': [('UPGRADE_COST', '5%')]}),
    'Altmetall': ('Altmetall', 'Fahrzeuge kosten 5 % weniger.', 'SSScoutArmor', {'wirkt': [('COST', '5%', 'VEHICLE')]}),
    'Gelehrte': ('Gelehrte', 'Der Forschungspunkt von selbst kommt 25 % schneller.', 'SUGLA_General', {'wirkt': [('POINT_SPEED', '25%')]}),
    'Wachen': ('Wachposten', 'Stellungen stehen 10 % schneller.', 'JGISymbolStingerSoldier', {'wirkt': [('BUILD_TIME', '10%', 'FS_BASE_DEFENSE')]}),
    'Kasse': ('Gemeinsame Kasse', '25 $ alle 10 Sekunden.', 'SSCashHack', {'wirkt': [('PASSIVE_INCOME', '25')]}),
    'Granaten': ('Handgranaten', 'Infanterie macht 10 % mehr Schaden.', 'JGISymbolGrenadier', {'wirkt': [('DAMAGE', '10%', 'INFANTRY')]}),
    'Weitschuss': ('Weitschuss', 'Infanterie schießt 10 % weiter.', 'JGISymbolScharfschuetze', {'wirkt': [('RANGE', '10%', 'INFANTRY')]}),
    'Jagdflug': ('Jagdflieger', 'Flugzeuge feuern 20 % schneller.', 'SSPlaneLaserMissiles', {'wirkt': [('RATE_OF_FIRE', '20%', 'AIRCRAFT')]}),
    'Staffel': ('Bomberstaffel', 'Flugzeuge machen 20 % mehr Schaden.', 'SSCarpetBomb', {'wirkt': [('DAMAGE', '20%', 'AIRCRAFT')]}),
    'Beutezug': ('Beutezug', '+10 % Geld aus jeder Lieferung.', 'SSTerroristCarBomb', {'wirkt': [('INCOME', '10%')]}),
    'Sturmtrupp': ('Sturmtrupp', 'Infanterie nimmt 10 % weniger Schaden.', 'SSHordeTraining', {'wirkt': [('ARMOR', '10%', 'INFANTRY')]}),
    'Elite': ('Elitetruppe', 'Neue Infanterie beginnt einen Rang höher.', 'SSChevron2L', {'wirkt': [('VETERAN', '1', 'INFANTRY')]}),
    'Lazarett': ('Feldlazarett', 'Infanterie heilt sich langsam selbst.', 'SSTechHospital_L', {'wirkt': [('HEAL', '0.5%', 'INFANTRY')]}),
    'Zaeh': ('Zähigkeit', 'Infanterie nimmt 10 % weniger Schaden.', 'JGISymbolTunnelDefender', {'wirkt': [('ARMOR', '10%', 'INFANTRY')]}),
    'Feldbau': ('Feldbauweise', 'Stellungen kosten 20 % weniger.', 'SUStinger_F', {'wirkt': [('COST', '20%', 'FS_BASE_DEFENSE')]}),
    'Dauerfeuer': ('Dauerfeuer', 'Stellungen feuern 15 % schneller.', 'SSOLGattling', {'wirkt': [('RATE_OF_FIRE', '15%', 'FS_BASE_DEFENSE')]}),
    'Kette': ('Kettenzündung', 'Sprengfallen machen weitere 25 % mehr Schaden.', 'SSRemoteDemo', {'wirkt': [('DAMAGE', '25%', 'DEMOTRAP')]}),
    'Baustellen': ('Baustellen', 'Gebäude stehen 15 % schneller.', 'SUWorker', {'wirkt': [('BUILD_TIME', '15%', 'STRUCTURE')]}),
    'Wiederaufbau': ('Wiederaufbau', 'Gebäude reparieren sich langsam selbst.', 'SUHeadquarters_F', {'wirkt': [('HEAL', '0.3%', 'STRUCTURE')]}),
    'Bunker': ('Bunkerbau', 'Gebäude nehmen 10 % weniger Schaden.', 'SSOLBunker', {'wirkt': [('ARMOR', '10%', 'STRUCTURE')]}),
    'Basar': ('Großer Basar', '+10 % Geld aus jeder Lieferung.', 'SUSpplyCtr_F', {'wirkt': [('INCOME', '10%')]}),
    'Monopol': ('Monopol', '+15 % Geld aus jeder Lieferung.', 'SUBlckMarket_F', {'wirkt': [('INCOME', '15%')]}),
    'Schule': ('Geheime Schule', 'Der Forschungspunkt von selbst kommt 50 % schneller.', 'SSCIA', {'wirkt': [('POINT_SPEED', '50%')]}),
    'Akademie': ('Akademie', 'Der Forschungspunkt von selbst kommt weitere 50 % schneller.', 'SSNetHack', {'wirkt': [('POINT_SPEED', '50%')]}),
    'Hangar': ('Gebrauchte Flugzeuge', 'Flugzeuge kosten 10 % weniger.', 'JGGSymbolPlatz0', {'wirkt': [('COST', '10%', 'AIRCRAFT')]}),
    'Schieber': ('Waffenschieber', 'Aufrüstungen kosten 15 % weniger.', 'SSBuggyRockets', {'wirkt': [('UPGRADE_COST', '15%')]}),
    'Grossbau': ('Großbaustelle', 'Gebäude stehen 15 % schneller.', 'SUPalace', {'wirkt': [('BUILD_TIME', '15%', 'STRUCTURE')]}),
    'Masse': ('Massenproduktion', 'Infanterie und Fahrzeuge werden 10 % schneller gebaut.', 'JGKSymbolSchmiede0', {'wirkt': [('BUILD_TIME', '10%', 'INFANTRY', 'VEHICLE')]}),
    'Kopfgeld3': ('Kopfgeld 3', 'Das höchste Kopfgeld.', 'SSCashBounty3', {'gibt': 'CashBounty3'}),
    'Zinsen': ('Zinsgeschäfte', '+10 % Geld aus jeder Lieferung.', 'SSCashHack3', {'wirkt': [('INCOME', '10%')]}),
}
DOKTRINEN = {1: ('Offensiv', 'Hinterhalte, Artillerie, starke Truppen und Fahrzeuge. Gilt für das ganze Spiel.', 'SUScudStorm'),
             2: ('Defensiv', 'Reparatur, Festungen, Sprengfallen und Tarnung. Gilt für das ganze Spiel.', 'SUStinger'),
             3: ('Passiv', 'Mehr Geld, billiger und schneller bauen. Gilt für das ganze Spiel.', 'SUBlackMarket')}

#  Was ein General schon hat oder nicht bekommt, ersetzt er durch ein eigenes Feld.
ANDERS = {
    ('Chem_', 'Entfuehrer'): ('Giftkugeln', 'Infanterie macht 10 % mehr Schaden.', 'SUToxinRebel', {'wirkt': [('DAMAGE', '10%', 'INFANTRY')]}),
    ('Slth_', 'Entfuehrer'): ('Meisterdiebe', 'Infanterie kostet 10 % weniger.', 'SUHijacker', {'wirkt': [('COST', '10%', 'INFANTRY')]}),
    ('Demo_', 'Entfuehrer'): ('Sprenggürtel', 'Infanterie macht 10 % mehr Schaden.', 'SUSuicideAttk', {'wirkt': [('DAMAGE', '10%', 'INFANTRY')]}),
    ('Slth_', 'Tarnkleidung'): ('Nachtsicht', 'Infanterie schießt 10 % weiter.', 'SUSnipBull', {'wirkt': [('RANGE', '10%', 'INFANTRY')]}),
}

#  Je General verschieden: Kommando, Supereinheit und Spezialflugzeug (gla_infanterie.py, gla_panzer.py, gla_luft.py) ...
EINHEITEN = {
    'Kommando': ('Kommando-Einheit', {'': ('Wüstenlöwe', 'JGISymbolLoewe'), 'Chem_': ('Skorpion', 'JGISymbolSkorpion'),
                                      'Slth_': ('Phantom', 'JGISymbolPhantom'), 'Demo_': ('Sprengmeister', 'JGISymbolSprengmeister')}),
    'Super': ('Supereinheit', {'': ('Koloss', 'JGKSymbolKoloss'), 'Chem_': ('Seuchenbringer', 'JGKSymbolSeuche'),
                               'Slth_': ('Basilisk', 'JGKSymbolBasilisk'), 'Demo_': ('Weltuntergang', 'JGKSymbolWeltende')}),
    'Flug': ('Spezialflugzeug', {'': ('Gyrokopter', 'JGGSymbolGyro'), 'Chem_': ('Giftsprüher', 'JGGSymbolSprueher'),
                                 'Slth_': ('Nachtsegler', 'JGGSymbolSegler'), 'Demo_': ('Fliegende Bombe', 'JGGSymbolFliegbombe')}),
}
#  ... und das Spezialfeld am Ende jeder Doktrin
SPEZIAL = {
    1: {
        '': ('Scudsalve', 'Scud-Salve', 'Fähigkeit: mehrere Scud-Raketen auf ein Ziel.', 'SSScudStorm', {'gibt': 'Scudsalve'}),
        'Chem_': ('Anthrax', 'Anthraxbombe', 'Fähigkeit: ein Flugzeug wirft eine Anthraxbombe ab.', 'SSAnthraxBomb', {'gibt': 'AnthraxBomb'}),
        'Slth_': ('Geister', 'Geisterangriff', 'Fähigkeit: Schattenkämpfer tauchen hinter dem Gegner auf.', 'SSKnifeAttack', {'gibt': 'Geister'}),
        'Demo_': ('Teppich', 'Sprengteppich', 'Fähigkeit: eine riesige Kette von Explosionen.', 'SSExplosiveBombTruck', {'gibt': 'Teppich'}),
    },
    2: {
        '': ('Stamm', 'Stammesfestung', 'Stellungen: 20 % weniger Schaden und Selbstreparatur.', 'SULeadGLA01', {'wirkt': [('ARMOR', '20%', 'FS_BASE_DEFENSE'), ('HEAL', '1%', 'FS_BASE_DEFENSE')]}),
        'Chem_': ('Giftwall', 'Giftwall', 'Stellungen: +30 % Schaden, +10 % Reichweite.', 'SUToxicTunnel', {'wirkt': [('DAMAGE', '30%', 'FS_BASE_DEFENSE'), ('RANGE', '10%', 'FS_BASE_DEFENSE')]}),
        'Slth_': ('Tarnnetze', 'Tarnnetze', 'Gebäude und Stellungen: 20 % weniger Schaden.', 'SUcamo', {'wirkt': [('ARMOR', '20%', 'STRUCTURE')]}),
        'Demo_': ('Fallenmeister', 'Fallenmeister', 'Sprengfallen: +50 % Schaden, 25 % billiger.', 'SUAdvDeTrap', {'wirkt': [('DAMAGE', '50%', 'DEMOTRAP'), ('COST', '25%', 'DEMOTRAP')]}),
    },
    3: {
        '': ('Oelbarone', 'Ölbarone', '250 $ alle 10 Sekunden.', 'SUSupplyCenter', {'wirkt': [('PASSIVE_INCOME', '250')]}),
        'Chem_': ('Giftmuell', 'Giftmüllhandel', '+15 % Geld aus Lieferungen und 100 $ alle 10 Sekunden.', 'SUToxinTractor', {'wirkt': [('INCOME', '15%'), ('PASSIVE_INCOME', '100')]}),
        'Slth_': ('Schmuggler', 'Schmugglernetz', '+25 % Geld aus jeder Lieferung.', 'SUVan', {'wirkt': [('INCOME', '25%')]}),
        'Demo_': ('Lager', 'Sprengstofflager', 'Fahrzeuge kosten 15 % weniger, 100 $ alle 10 Sekunden.', 'SUBombTruck', {'wirkt': [('COST', '15%', 'VEHICLE'), ('PASSIVE_INCOME', '100')]}),
    },
}

#  Je Seite die Äste: (Feld, Abzweige ...)
BAUM = {
    0: [('Hinterhalt1', ('Spaeher', ('Nachtmarsch',)), ('Ausbildung', ('Drill',))), ('Moerser1', ('Technical', ('Mechaniker',))),
        ('Bautrupp', ('Guenstig', ('Bauplaene',)), ('Werkstatt', ('Altmetall',))), ('Fleiss', ('Ortung', ('Gelehrte',))), ('Wachen', ('Kasse',))],
    1: [('Hinterhalt2', ('Zulauf', ('Hinterhalt3', ('Tunnel',))), ('Granaten', ('Weitschuss',))),
        ('Scharf', ('Freiwillige', ('VetInf', ('Kommando', ('Todesmut',)))), ('Geschosse', ('Blitz', ('Sturmtrupp', ('Elite',))))),
        ('Moerser2', ('Richtschuetzen', ('Moerser3', ('Lader', ('SPEZIAL',))))),
        ('Kaliber', ('Schrott', ('Schicht', ('VetFahr', ('Super',)))), ('Raketen', ('Jagdflug', ('Staffel',)))),
        ('Kopfgeld1', ('Kopfgeld2', ('Flug',), ('Kopfgeld3', ('Beutezug',))))],
    2: [('Reparatur1', ('Reparatur2', ('Reparatur3',), ('Schrauber', ('Platten', ('Super',)))), ('Pflege', ('Lazarett', ('Zaeh',)))),
        ('Sandsaecke', ('Munition', ('Ausguck', ('Befestigt', ('SPEZIAL',)))), ('Schanzen', ('Feldbau', ('Dauerfeuer',)))),
        ('Bastler', ('Fallen1', ('Ladung', ('Kette',)), ('Fallen2', ('Fallen3',)))),
        ('Tarnkleidung', ('Deckung', ('Tarnfeld', ('Flug',)), ('Entfuehrer', ('Kommando',)))),
        ('Lehm', ('Mauern', ('Wiederaufbau', ('Bunker',))), ('Baustellen',))],
    3: [('Handel1', ('Spenden1', ('Spenden2', ('Zinsen', ('SPEZIAL',)))), ('Handel2', ('Basar', ('Monopol',)))),
        ('PKopfgeld1', ('PKopfgeld2', ('PKopfgeld3', ('Pluenderer',))), ('Schuhe', ('Schule', ('Akademie',)))),
        ('Rabatt1', ('Rabatt2', ('Rabatt4', ('Rabatt5',))), ('Rabatt3', ('Hangar', ('Schieber',)))),
        ('Tempo1', ('Tempo3', ('Tempo4', ('Tempo5',))), ('Tempo2', ('Grossbau', ('Masse',)))),
        ('Tageloehner', ('Funknetz', ('Kommando', ('Flug', ('Super',)))))],
}


def felder(v):
    """Alle Felder für den General v als dict(k, seite, spalte, zeile in Hundertsteln, vor, name, text, bild, preis, tut)."""
    aus = []
    for seite, aeste in BAUM.items():
        frei = [0]

        def lege(ast, spalte, vor, eigen):
            #  eigen: das Feld gibt es je General einmal, damit auch alles dahinter
            k = ast[0]
            eigen = eigen or k == 'SPEZIAL' or k in EINHEITEN or any(a[1] == k for a in ANDERS)
            if k == 'SPEZIAL':
                k, name, text, bild, tut = SPEZIAL[seite][v]
            elif k in EINHEITEN:
                art, je = EINHEITEN[k]
                name, bild = je[v]
                text, tut = f'{art}: schaltet {name} zum Bauen frei.', dict(gibt=k)
            else:
                name, text, bild, tut = ANDERS.get((v, k)) or KNOTEN[k]
            f = dict(k=f'{seite}{k}', seite=seite, spalte=spalte, vor=vor, name=name, text=text, bild=bild, preis=PREIS[spalte], tut=tut, eigen=eigen)
            aus.append(f)
            zeilen = [lege(z, spalte + 1, f['k'], eigen) for z in ast[1:]]
            if not zeilen:
                zeilen = [frei[0]]
                frei[0] += 100
            f['zeile'] = (zeilen[0] + zeilen[-1]) // 2
            return f['zeile']
        zeilen = [lege(a, 1, f'{seite}Doktrin' if seite else None, False) for a in aeste]
        if seite:
            name, text, bild = DOKTRINEN[seite]
            aus.append(dict(k=f'{seite}Doktrin', seite=seite, spalte=0, zeile=(zeilen[0] + zeilen[-1]) // 2, vor=None, name=name, text=text, bild=bild, preis=0, tut={}, eigen=False))
    return aus


PUNKT_ALLE = 120    # Sekunden, bis ein Punkt von selbst kommt (Felder mit POINT_SPEED beschleunigen das)
MEILENSTEINE = ([('MONEY_EARNED', n, p, f'{n:,} $ verdient'.replace(',', '.')) for n, p in
                 ((5000, 1), (10000, 1), (20000, 1), (35000, 1), (50000, 1), (75000, 1), (100000, 1), (150000, 2), (200000, 2))]
                + [('UNITS_DESTROYED', n, p, f'{n} Einheiten zerstört') for n, p in ((10, 1), (25, 1), (50, 1), (75, 1), (100, 1), (150, 1), (200, 1), (300, 2))]
                + [('BUILDINGS_DESTROYED', n, p, 'Erstes Gebäude zerstört' if n == 1 else f'{n} Gebäude zerstört') for n, p in ((1, 1), (3, 1), (6, 1), (10, 1), (15, 1), (25, 2))]
                + [('BUILDINGS_CAPTURED', n, 1, 'Erstes Gebäude eingenommen' if n == 1 else f'{n} Gebäude eingenommen') for n in (1, 2, 4)]
                + [('UNITS_BUILT', n, 1, f'{n} Einheiten gebaut') for n in (20, 50, 100, 150, 250)]
                + [('OWNS', n, 1, t, k) for t, n, k in (
                    ('Kaserne gebaut', 1, 'FS_BARRACKS'), ('Waffenhändler gebaut', 1, 'FS_WARFACTORY'), ('Flugplatz gebaut', 1, 'FS_AIRFIELD'), ('Palast gebaut', 1, 'FS_ADVANCED_TECH'),
                    ('Schwarzmarkt gebaut', 1, 'FS_BLACK_MARKET'), ('Scud-Sturm gebaut', 1, 'FS_SUPERWEAPON'), ('Zwei Nachschublager', 2, 'FS_SUPPLY_CENTER'),
                    ('5 Stellungen', 5, 'FS_BASE_DEFENSE'), ('10 Stellungen', 10, 'FS_BASE_DEFENSE'))])

#  Englisch: Kürzel (oder Name, wo es je General verschiedene gibt) = Name | Beschreibung
ENGLISCH = {z.split('=', 1)[0].strip(): tuple(t.strip() for t in z.split('=', 1)[1].split('|')) for z in """
Spaeher = Ambush Scouts | Power: hides a small group of infantry for 40 seconds.
Ortung = Salvage Finder | Shows salvage crates on the radar.
Moerser1 = Mortar Strike 1 | Power: a small mortar strike on a target.
Moerser2 = Mortar Strike 2 | More shells in every mortar strike.
Moerser3 = Mortar Strike 3 | The biggest mortar strike.
Hinterhalt1 = Rebel Ambush 1 | Power: rebels appear at a chosen place.
Hinterhalt2 = Rebel Ambush 2 | More rebels in every ambush.
Hinterhalt3 = Rebel Ambush 3 | The biggest group of rebels.
Fleiss = Hard Workers | +5% money from every delivery.
Bautrupp = Building Crew | Structures are built 10% faster.
Guenstig = Cheap Buildings | Structures cost 5% less.
Ausbildung = Infantry Drill | Infantry costs 10% less.
Werkstatt = Workshop | Vehicles are built 10% faster.
Technical = Technical Training | Technicals leave the factory as veterans.
Zulauf = New Recruits | Infantry is trained 20% faster.
Tunnel = Sneak Attack | Power: a tunnel breaks open anywhere on the map.
Blitz = Lightning Raid | Infantry fires 20% faster.
Richtschuetzen = Gunners | Vehicles fire 10% farther.
Lader = Fast Loaders | Vehicles fire 15% faster.
Scharf = Live Ammunition | Infantry does 10% more damage.
Freiwillige = Volunteers | Infantry costs 10% less.
VetInf = Battle Tested | New infantry starts as veterans.
Todesmut = Fearless | Infantry: +15% damage and 15% less damage taken.
Kaliber = Bigger Guns | Vehicles do 10% more damage.
Schrott = Scrap Armor | Vehicles cost 10% less.
Schicht = Night Shift | Vehicles are built 15% faster.
VetFahr = Skilled Drivers | New vehicles start as veterans.
Kopfgeld1 = Cash Bounty 1 | Money for every enemy destroyed.
Kopfgeld2 = Cash Bounty 2 | More money for every enemy destroyed.
Geschosse = AP Bullets | The AP Bullets upgrade for free.
Raketen = AP Rockets | The AP Rockets upgrade for free, aircraft do 15% more damage.
Reparatur1 = Emergency Repair 1 | Power: repairs vehicles in an area.
Reparatur2 = Emergency Repair 2 | Repairs more.
Reparatur3 = Emergency Repair 3 | The strongest emergency repair.
Pflege = Self Repair | Structures slowly repair themselves.
Schrauber = Field Mechanics | Vehicles slowly repair themselves.
Platten = Armor Plates | Vehicles take 10% less damage.
Sandsaecke = Sandbags | Base defenses take 15% less damage.
Munition = Full Magazines | Base defenses do 15% more damage.
Ausguck = Lookouts | Base defenses fire 10% farther.
Befestigt = Fortified Structures | The Fortified Structure upgrade for free.
Bastler = Tinkerers | Demo traps cost 25% less.
Fallen1 = Trap Field 1 | Power: places several demo traps at once.
Fallen2 = Trap Field 2 | More demo traps at once.
Fallen3 = Trap Field 3 | The biggest trap field.
Ladung = Bigger Charges | Demo traps do 25% more damage.
Tarnkleidung = Camouflage | The Camouflage upgrade for rebels for free.
Deckung = Cover | Infantry takes 10% less damage.
Tarnfeld = GPS Scrambler | Power: makes units in an area invisible.
Lehm = Mud Bricks | Structures cost 10% less.
Schanzen = Entrenchments | Base defenses are built 20% faster.
Mauern = Thick Walls | Structures take 15% less damage.
Entfuehrer = Hijacker | Unlocks the hijacker.
Handel1 = Trade Routes | +10% money from every delivery.
Handel2 = Caravans | +15% money from every delivery.
Spenden1 = Donations | $50 every 10 seconds.
Spenden2 = Slush Funds | Another $100 every 10 seconds.
Nachtmarsch = Night March | Infantry takes 5% less damage.
Drill = Target Practice | Infantry does 5% more damage.
Mechaniker = Mechanics | Vehicles repair themselves very slowly.
Bauplaene = Blueprints | Upgrades cost 5% less.
Altmetall = Scrap Metal | Vehicles cost 5% less.
Gelehrte = Scholars | The point that comes by itself comes 25% faster.
Wachen = Guard Posts | Base defenses are built 10% faster.
Kasse = Common Fund | $25 every 10 seconds.
Granaten = Hand Grenades | Infantry does 10% more damage.
Weitschuss = Long Shot | Infantry fires 10% farther.
Jagdflug = Fighter Pilots | Aircraft fire 20% faster.
Staffel = Bomber Squadron | Aircraft do 20% more damage.
Beutezug = Raiding Party | +10% money from every delivery.
Sturmtrupp = Storm Troops | Infantry takes 10% less damage.
Elite = Elite Troops | New infantry starts one rank higher.
Lazarett = Field Hospital | Infantry slowly heals itself.
Zaeh = Toughness | Infantry takes 10% less damage.
Feldbau = Field Construction | Base defenses cost 20% less.
Dauerfeuer = Sustained Fire | Base defenses fire 15% faster.
Kette = Chain Ignition | Demo traps do another 25% more damage.
Baustellen = Building Sites | Structures are built 15% faster.
Wiederaufbau = Reconstruction | Structures slowly repair themselves.
Bunker = Bunkers | Structures take 10% less damage.
Basar = Grand Bazaar | +10% money from every delivery.
Monopol = Monopoly | +15% money from every delivery.
Schule = Secret School | The point that comes by itself comes 50% faster.
Akademie = Academy | The point that comes by itself comes another 50% faster.
Hangar = Used Aircraft | Aircraft cost 10% less.
Schieber = Gunrunners | Upgrades cost 15% less.
Grossbau = Major Site | Structures are built 15% faster.
Masse = Mass Production | Infantry and vehicles are built 10% faster.
Kopfgeld3 = Cash Bounty 3 | The highest bounty.
Zinsen = Money Lending | +10% money from every delivery.
PKopfgeld1 = Cash Bounty 1 | Money for every enemy destroyed.
PKopfgeld2 = Cash Bounty 2 | More money for every enemy destroyed.
PKopfgeld3 = Cash Bounty 3 | The highest bounty.
Schuhe = Worker Shoes | The Worker Shoes upgrade for free.
Pluenderer = Scrap Dealers | The Junk Repair upgrade for free.
Rabatt1 = Bulk Discount | Infantry and vehicles cost 5% less.
Rabatt2 = Used Blueprints | Upgrades cost 15% less.
Rabatt3 = Old Materials | Structures cost 15% less.
Rabatt4 = Spare Parts | Vehicles and aircraft cost 10% less.
Rabatt5 = Wholesale | Everything costs another 10% less.
Tempo1 = Construction Gang | Structures are built 15% faster.
Tempo2 = Quick Training | Infantry is trained 15% faster.
Tempo3 = Assembly Line | Vehicles are built 15% faster.
Tempo4 = Aircraft Builders | Aircraft are built 20% faster.
Tempo5 = Around the Clock | Everything is built another 15% faster.
Tageloehner = Day Laborers | Workers cost 25% less.
Funknetz = Radio Network | The Radar Scan upgrade for free.
Giftkugeln = Toxin Bullets | Infantry does 10% more damage.
Meisterdiebe = Master Thieves | Infantry costs 10% less.
Sprenggürtel = Bomb Belts | Infantry does 10% more damage.
Nachtsicht = Night Vision | Infantry fires 10% farther.
Scudsalve = Scud Salvo | Power: several Scud missiles on one target.
Anthrax = Anthrax Bomb | Power: a plane drops an anthrax bomb.
Geister = Ghost Attack | Power: shadow fighters appear behind the enemy.
Teppich = Demolition Carpet | Power: a huge chain of explosions.
Stamm = Tribal Fortress | Base defenses: 20% less damage taken and self repair.
Giftwall = Toxin Wall | Base defenses: +30% damage, +10% range.
Tarnnetze = Camo Nets | Structures and defenses take 20% less damage.
Fallenmeister = Trap Master | Demo traps: +50% damage, 25% cheaper.
Oelbarone = Oil Barons | $250 every 10 seconds.
Giftmuell = Toxic Waste Trade | +15% money from deliveries and $100 every 10 seconds.
Schmuggler = Smuggler Network | +25% money from every delivery.
Lager = Explosives Depot | Vehicles cost 15% less, $100 every 10 seconds.
Offensiv = Offensive | Ambushes, artillery, strong troops and vehicles. For the whole game.
Defensiv = Defensive | Repair, fortresses, demo traps and stealth. For the whole game.
Passiv = Passive | More money, cheaper and faster building. For the whole game.
Wüstenlöwe = Desert Lion | Commando unit: unlocks the Desert Lion.
Skorpion = Scorpion | Commando unit: unlocks the Scorpion.
Phantom = Phantom | Commando unit: unlocks the Phantom.
Sprengmeister = Demolition Master | Commando unit: unlocks the Demolition Master.
Koloss = Colossus | Super unit: unlocks the Colossus.
Seuchenbringer = Plaguebringer | Super unit: unlocks the Plaguebringer.
Basilisk = Basilisk | Super unit: unlocks the Basilisk.
Weltuntergang = Doomsday | Super unit: unlocks Doomsday.
Gyrokopter = Gyrocopter | Special aircraft: unlocks the Gyrocopter.
Giftsprüher = Toxin Duster | Special aircraft: unlocks the Toxin Duster.
Nachtsegler = Night Glider | Special aircraft: unlocks the Night Glider.
Fliegende Bombe = Flying Bomb | Special aircraft: unlocks the Flying Bomb.
""".strip().splitlines()}


def englisch(f):
    return ENGLISCH.get(f['name']) or ENGLISCH[f['k'][1:]]
