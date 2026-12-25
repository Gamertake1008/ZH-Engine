"""Der Forschungsbaum von General Mercer: drei Wege (Railgun, Aegis, Netzwerk) mit je 32 Feldern, dazu die Grundlagen.
Vom Nutzer am 2026-12-25 bestätigt (Vault, Plan/Mercer-Forschung).

FELDER: Kürzel | Name | Beschreibung | Name (en) | Beschreibung (en) | Bild | Wirkung
Wirkung, mehrere mit ';':
  gibt X      die Fähigkeit (KRAFT in mercer_forschung.py, mit Stufe) oder die vorhandene Wissenschaft SCIENCE_JudgementX
  frei U      Aufrüstung geschenkt
  ART Wert KindOf ...   dauerhafte Wirkung (ResearchEffect in Science.cpp); #Vanguard = nur dieses Objekt von Mercer, +U = nur diese Aufrüstung
"""
N = 'JudgementMercer'
PREIS = (0, 1, 1, 2, 2, 3)
AB_PUNKTEN = 3
PUNKT_ALLE = 180

FELDER = """
SystemScan | System-Scan | Fähigkeit: deckt ein Gebiet auf, zeigt Getarntes und was gegnerische Gebäude bauen. | System Scan | Power: reveals an area, stealthed units and what enemy buildings produce. | JGMScan | gibt SystemScan
Rechenzentrum | Rechenzentrum | Der Punkt von selbst kommt 25 % schneller. | Data Center | The point by itself comes 25% faster. | JGMFPunkte | POINT_SPEED 25%
Flugleitrechner | Flugleitrechner | Flugzeuge werden 10 % schneller gebaut. | Flight Control Computer | Aircraft are built 10% faster. | JGMFlugplatz | BUILD_TIME 10% AIRCRAFT
Zielerfassung | Zielerfassung | Flugzeuge machen 5 % mehr Schaden. | Target Acquisition | Aircraft do 5% more damage. | JGMRaptor | DAMAGE 5% AIRCRAFT
Kondensatoren | Schild-Kondensatoren | Energieschilde laden 25 % schneller. | Shield Capacitors | Energy shields recharge 25% faster. | JGMKondensator | SHIELD_RECHARGE 25%
ErsteHilfe | Erste-Hilfe-Naniten | Infanterie heilt sich langsam selbst. | First Aid Nanites | Infantry slowly heals itself. | JGMFHeilung | HEAL 0.5% INFANTRY
Montagestrasse | Montagestraße | Fahrzeuge werden 10 % schneller gebaut. | Assembly Line | Vehicles are built 10% faster. | JGMWaffenfabrik | BUILD_TIME 10% VEHICLE -AIRCRAFT
Titanlegierung | Titanlegierung | Fahrzeuge kosten 5 % weniger. | Titanium Alloy | Vehicles cost 5% less. | JGMVanguard | COST 5% VEHICLE -AIRCRAFT
Ausbildungslager | Ausbildungslager | Infanterie wird 10 % schneller ausgebildet. | Training Camp | Infantry is trained 10% faster. | JGMKaserne | BUILD_TIME 10% INFANTRY
Zieloptik | Zieloptik | Infanterie macht 5 % mehr Schaden. | Targeting Optics | Infantry does 5% more damage. | JGMGhost | DAMAGE 5% INFANTRY
Kampfsimulator | Kampfsimulator | Cyborgs kommen als Veteranen aus der Kaserne. | Combat Simulator | Cyborgs leave the barracks as veterans. | JGMCyborg | VETERAN 1 #Cyborg
Servernetz | Servernetz | 25 $ alle 10 Sekunden. | Server Network | $25 every 10 seconds. | JGMServerfarm | PASSIVE_INCOME 25
Nachschubvertrag | Nachschubvertrag | +5 % Geld aus jeder Lieferung. | Supply Contract | +5% money from every delivery. | JGMNachschub | INCOME 5%
Geruest | Fusionsgerüste | Gebäude stehen 10 % schneller. | Fusion Scaffolds | Structures are built 10% faster. | JGMBulldozer | BUILD_TIME 10% STRUCTURE
Verbundstahl | Verbundstahl | Gebäude kosten 5 % weniger. | Composite Steel | Structures cost 5% less. | JGMZentrale | COST 5% STRUCTURE

Exosuit1 | Exosuit-Abwurf 1 | Fähigkeit: drei Titans landen in Kapseln am Ziel. | Exosuit Drop 1 | Power: three Titans land in pods at the target. | JGMAbwurf | gibt ExosuitAbwurf1
Exosuit2 | Exosuit-Abwurf 2 | Vier Titans landen. | Exosuit Drop 2 | Four Titans land. | JGMTitan | gibt ExosuitAbwurf2
Exosuit3 | Exosuit-Abwurf 3 | Fünf Titans landen. | Exosuit Drop 3 | Five Titans land. | JGMAbwurf | gibt ExosuitAbwurf3
Hornissenschwarm | Hornissenschwarm | Hornissen kosten 20 % weniger. | Hornet Swarm | Hornets cost 20% less. | JGMHornisse | COST 20% #Hornisse
Panzerabwurf1 | Panzerabwurf 1 | Fähigkeit: zwei Vanguard landen in Kapseln am Ziel. | Tank Drop 1 | Power: two Vanguards land in pods at the target. | JGMFPanzerabwurf | gibt Panzerabwurf1
Panzerabwurf2 | Panzerabwurf 2 | Drei Vanguard landen. | Tank Drop 2 | Three Vanguards land. | JGMFPanzerabwurf | gibt Panzerabwurf2
Elitefabrik | Elitefabrik | Neue Fahrzeuge beginnen einen Rang höher. | Elite Factory | New vehicles start one rank higher. | JGMSchwerfabrik | VETERAN 1 VEHICLE -AIRCRAFT
Schiene1 | Schienenschlag 1 | Fähigkeit: Geschosse aus dem Orbit schlagen auf einer kurzen Linie ein. | Rail Strike 1 | Power: slugs from orbit strike along a short line. | JGMFSchienenschlag | gibt Schienenschlag1
Schiene2 | Schienenschlag 2 | Die Linie ist um die Hälfte länger. | Rail Strike 2 | The line is half again as long. | JGMFSchienenschlag | gibt Schienenschlag2
Schiene3 | Schienenschlag 3 | Jeder Einschlag macht 50 % mehr Schaden. | Rail Strike 3 | Every impact does 50% more damage. | JGMFSchienenschlag | gibt Schienenschlag3
Feuerleitung | Feuerleitung | Fähigkeit: Einheiten und Türme in einem Gebiet feuern 20 Sekunden lang 25 % schneller. | Fire Control | Power: units and turrets in an area fire 25% faster for 20 seconds. | JGMFFeuerleitung | gibt Feuerleitung
Orbitalbatterie | Orbitalbatterie | Fähigkeit: drei lange Schienenschläge nebeneinander, einer nach dem anderen. | Orbital Battery | Power: three long rail strikes side by side, one after the other. | JGMFOrbitalbatterie | gibt Orbitalbatterie
Spulen | Überladene Spulen | Vanguard und Titan machen 10 % mehr Schaden. | Overcharged Coils | Vanguard and Titan do 10% more damage. | JGMFSpulen | DAMAGE 10% #Vanguard #Titan
Durchschlag | Durchschlag | Railguns gehen durch ein Ziel mehr. | Penetration | Railguns pass through one more target. | JGMFDurchschlag | PIERCE 1 #Titan #Artillerie #Goliath #RailgunTurm
Weitschuss | Weitschuss | Die Railgun-Artillerie schießt 10 % weiter. | Long Shot | The railgun artillery fires 10% farther. | JGMArtillerie | RANGE 10% #Artillerie
Gebaeudeknacker | Gebäudeknacker | Railguns machen 25 % mehr Schaden an Gebäuden. | Building Breaker | Railguns do 25% more damage to structures. | JGMFGebaeude | DAMAGE_STRUCTURE 25% #Titan #Artillerie #Goliath #RailgunTurm
Schnelllader | Schnelllader | Der Vanguard feuert 10 % schneller. | Quick Loader | The Vanguard fires 10% faster. | JGMVanguard | RATE_OF_FIRE 10% #Vanguard
Sonne | Projekt Sonne | Schaltet die Sonne in der Titanwerft frei. | Project Sun | Unlocks the Sun at the Titan Works. | JGMSonne | gibt Sonne
Nachladeautomat | Nachladeautomat | Fahrzeuge feuern 15 % schneller. | Autoloader | Vehicles fire 15% faster. | JGMZenit | RATE_OF_FIRE 15% VEHICLE -AIRCRAFT
Totalangriff | Totalangriff | Fahrzeuge machen 15 % mehr Schaden. | All-Out Attack | Vehicles do 15% more damage. | JGMFAngriff | DAMAGE 15% VEHICLE -AIRCRAFT
Zielcomputer | Zielcomputer | Fahrzeuge schießen 5 % weiter. | Targeting Computer | Vehicles fire 5% farther. | JGMLaserfahrzeug | RANGE 5% VEHICLE -AIRCRAFT
Fliessband | Fließband | Fahrzeuge werden weitere 10 % schneller gebaut. | Production Line | Vehicles are built another 10% faster. | JGMWaffenfabrik | BUILD_TIME 10% VEHICLE -AIRCRAFT
Bomben | Schwere Bomben | Raptor und Bomber machen 15 % mehr Schaden. | Heavy Bombs | Raptor and bomber do 15% more damage. | JGMBomber | DAMAGE 15% #Raptor #Bomber
Mechwerkstatt | Mech-Werkstatt | Der Atlas kostet 15 % weniger. | Mech Workshop | The Atlas costs 15% less. | JGMAtlas | COST 15% #Atlas
Plasmabrand | Plasmabrand | Die Treffer des Atlas setzen den Boden in Brand. | Plasma Fire | Hits of the Atlas set the ground on fire. | JGMFPlasmabrand | frei Upgrade_JudgementMercerPlasmabrand
GoliathSerie | Goliath-Serie | Der Goliath kostet 15 % weniger. | Goliath Series | The Goliath costs 15% less. | JGMGoliath | COST 15% #Goliath
SuperMech | Super-Mech | Schaltet den Super-Mech frei. | Super Mech | Unlocks the Super Mech. | JGMSuperMech | gibt SuperMech
Bebenschritt | Bebenschritt | Der Atlas verletzt beim Gehen die Infanterie neben sich. | Quake Step | The Atlas hurts infantry next to it while it walks. | JGMFBeben | STOMP 1 #Atlas
Jagdinstinkt | Jagdinstinkt | Jeder Abschuss heilt ein Fahrzeug um 10 %. | Hunter Instinct | Every kill repairs a vehicle by 10%. | JGMFJagd | KILL_HEAL 10% VEHICLE -AIRCRAFT
Kampfprogramm | Kampfprogramm | Cyborgs machen 10 % mehr Schaden. | Combat Program | Cyborgs do 10% more damage. | JGMCyborg | DAMAGE 10% #Cyborg
Panzerschule | Panzerschule | Der Vanguard beginnt als Veteran. | Tank School | The Vanguard starts as a veteran. | JGMFVeteran | VETERAN 1 #Vanguard
TitanDrill | Titan-Drill | Titans beginnen als Veteranen. | Titan Drill | Titans start as veterans. | JGMTitan | VETERAN 1 #Titan

Notladung1 | Notladung 1 | Fähigkeit: lädt die Schilde in einem Gebiet sofort um 50 %. | Emergency Charge 1 | Power: charges the shields in an area by 50% at once. | JGMFNotladung | gibt Notladung1
Notladung2 | Notladung 2 | Lädt die Schilde ganz auf. | Emergency Charge 2 | Charges the shields completely. | JGMFNotladung | gibt Notladung2
Notladung3 | Notladung 3 | Das Gebiet ist viel größer. | Emergency Charge 3 | The area is much larger. | JGMFNotladung | gibt Notladung3
MiniKuppel | Mini-Kuppel | Fähigkeit: eine kleine Kuppel schützt 15 Sekunden lang ein Gebiet. | Mini Dome | Power: a small dome protects an area for 15 seconds. | JGMFMiniKuppel | gibt MiniKuppel
Dauerkuppel | Dauerkuppel | Die Aegis-Kuppel hält 60 statt 45 Sekunden. | Lasting Dome | The Aegis Dome lasts 60 instead of 45 seconds. | JGMAegis | DOME_TIME 15 #Kuppelgenerator
Schilde1 | Härtere Schilde 1 | Energieschilde halten 10 % mehr aus. | Harder Shields 1 | Energy shields withstand 10% more. | JGMVerstaerkung | SHIELD 10%
Schilde2 | Härtere Schilde 2 | Energieschilde halten zusammen 35 % mehr aus. | Harder Shields 2 | Energy shields withstand 35% more in total. | JGMVerstaerkung | SHIELD 25%
Schildrabatt | Schildrabatt | Ein Schild kostet 75 statt 100 $. | Shield Discount | A shield costs $75 instead of $100. | JGMercerSchild | UPGRADE_COST 25% +Upgrade_JudgementMercerSchild
Soforthuelle | Soforthülle | Neue Fahrzeuge haben ihren Schild schon. | Instant Hull | New vehicles already have their shield. | JGMFSoforthuelle | SHIELD_BUILT_IN 1 VEHICLE
Rueckschlag | Rückschlag | Ein Schild, der zerbricht, schadet den Gegnern daneben. | Backlash | A shield that breaks hurts the enemies next to it. | JGMFRueckschlag | SHIELD_BURST 1
Schnellladung | Schnellladung | Energieschilde laden 15 % schneller. | Fast Charge | Energy shields recharge 15% faster. | JGMKondensator | SHIELD_RECHARGE 15%
Notstrom | Notstrom | Schilde halten 20 Sekunden ohne Strom. | Backup Power | Shields last 20 seconds without power. | JGMFNotstrom | SHIELD_RESERVE 20
Sparkuppel | Sparkuppel | Die Schildkuppel braucht 30 % weniger Strom. | Economy Dome | The Shield Dome needs 30% less power. | JGMKuppel | frei Upgrade_JudgementMercerSparkuppel
EMPHaertung | EMP-Härtung | Ein EMP nimmt Schilden nur die Hälfte. | EMP Hardening | An EMP takes only half of a shield. | JGMFEMP | SHIELD_EMP 50%
Schildreserve | Schildreserve | Schilde laden doppelt so früh wieder auf. | Shield Reserve | Shields begin to recharge twice as soon. | JGMercerSchild | SHIELD_DELAY 50%
Panzerung | Dichte Panzerung | Fahrzeuge nehmen 5 % weniger Schaden. | Dense Armor | Vehicles take 5% less damage. | JGMFPanzerung | ARMOR 5% VEHICLE -AIRCRAFT
ZaeheCyborgs | Zähe Cyborgs | Infanterie nimmt 10 % weniger Schaden. | Tough Cyborgs | Infantry takes 10% less damage. | JGMCyborg | ARMOR 10% INFANTRY
Turmbau | Turmbau | Türme kosten 15 % weniger. | Turret Construction | Turrets cost 15% less. | JGMRailgunTurm | COST 15% FS_BASE_DEFENSE
Phalanx | Phalanx-Augen | Der Phalanx-Turm schießt 15 % weiter. | Phalanx Eyes | The Phalanx turret fires 15% farther. | JGMPhalanxTurm | RANGE 15% #PhalanxTurm
SchwereTuerme | Schwere Türme | Railgun-Türme machen 20 % mehr Schaden. | Heavy Turrets | Railgun turrets do 20% more damage. | JGMRailgunTurm | DAMAGE 20% #RailgunTurm
Schnellfeuer | Schnellfeuer | Türme feuern 20 % schneller. | Rapid Fire | Turrets fire 20% faster. | JGMFSchnellfeuer | RATE_OF_FIRE 20% FS_BASE_DEFENSE
Waende | Verstärkte Wände | Gebäude nehmen 15 % weniger Schaden. | Reinforced Walls | Structures take 15% less damage. | JGMStrategie | ARMOR 15% STRUCTURE
Turmabwurf | Turmabwurf | Fähigkeit: ein Phalanx-Turm landet in einer Kapsel. | Turret Drop | Power: a Phalanx turret lands in a pod. | JGMFTurmabwurf | gibt Turmabwurf
Bollwerk | Bollwerk | Türme nehmen 20 % weniger Schaden. | Bulwark | Turrets take 20% less damage. | JGMFBollwerk | ARMOR 20% FS_BASE_DEFENSE
Festung | Festungsbefehl | Fähigkeit: alle eigenen Gebäude nehmen 20 Sekunden lang nur halben Schaden. | Fortress Order | Power: all own structures take only half damage for 20 seconds. | JGMFFestung | gibt Festung
Reaktorschutz | Reaktorschutz | Fusionsreaktoren nehmen 25 % weniger Schaden. | Reactor Shielding | Fusion reactors take 25% less damage. | JGMReaktor | ARMOR 25% #Reaktor
Naniten | Eigene Naniten | Fahrzeuge reparieren sich langsam selbst. | Own Nanites | Vehicles slowly repair themselves. | JGMNaniten | HEAL 0.5% VEHICLE -AIRCRAFT
Nanitenwolke1 | Nanitenwolke 1 | Fähigkeit: repariert Fahrzeuge in einem Gebiet. | Nanite Cloud 1 | Power: repairs vehicles in an area. | JGMFNanitenwolke | gibt Nanitenwolke1
Nanitenwolke2 | Nanitenwolke 2 | Repariert doppelt so viel. | Nanite Cloud 2 | Repairs twice as much. | JGMFNanitenwolke | gibt Nanitenwolke2
Nanitenwolke3 | Nanitenwolke 3 | Repariert dreimal so viel und heilt auch Infanterie. | Nanite Cloud 3 | Repairs three times as much and heals infantry too. | JGMFNanitenwolke | gibt Nanitenwolke3
Phoenix | Phönix-Protokoll | Von Gegnern zerstörte Gebäude lassen sich zum halben Preis neu bauen. | Phoenix Protocol | Structures destroyed by enemies can be rebuilt at half price. | JGMFPhoenix | REBUILD_COST 50%
Selbstreparatur | Selbstreparatur | Gebäude reparieren sich langsam selbst. | Self-Repair | Structures slowly repair themselves. | JGMFReparatur | HEAL 0.3% STRUCTURE

BreiterScan | Breiter Scan | Der System-Scan deckt ein viel größeres Gebiet auf. | Wide Scan | The System Scan reveals a much larger area. | JGMScan | gibt SystemScan2
Systemabsturz1 | Systemabsturz 1 | Fähigkeit: legt gegnerische Gebäude in einem Gebiet 15 Sekunden lahm. | System Crash 1 | Power: shuts down enemy structures in an area for 15 seconds. | JGMFAbsturz | gibt Systemabsturz1
Systemabsturz2 | Systemabsturz 2 | Der Absturz hält 20 Sekunden. | System Crash 2 | The crash lasts 20 seconds. | JGMFAbsturz | gibt Systemabsturz2
Systemabsturz3 | Systemabsturz 3 | Der Absturz hält 30 Sekunden. | System Crash 3 | The crash lasts 30 seconds. | JGMFAbsturz | gibt Systemabsturz3
Blackout | Blackout | Fähigkeit: alle gegnerischen Gebäude in einem riesigen Gebiet fallen 10 Sekunden aus. | Blackout | Power: all enemy structures in a huge area fail for 10 seconds. | JGMFBlackout | gibt Blackout
Schattenlauf | Schattenlauf | Der Ghost tarnt sich doppelt so schnell. | Shadow Run | The Ghost cloaks twice as fast. | JGMGhost | STEALTH_DELAY 50% #Ghost
Spaehprogramm | Spähprogramm | Der System-Scan bleibt 60 Sekunden länger. | Spyware | The System Scan stays 60 seconds longer. | JGMFSpaeh | gibt SystemScan3
Turmhack | Turmhack | Der Ghost dreht Türme 15 statt 10 Sekunden um. | Turret Hack | The Ghost turns turrets for 15 instead of 10 seconds. | JGMTurm | TAKEOVER_TIME 5 #Ghost
Virus | Overlord-Virus | Fähigkeit: übernimmt bis zu 3 gegnerische Fahrzeuge für 15 Sekunden. | Overlord Virus | Power: takes over up to 3 enemy vehicles for 15 seconds. | JGMVirus | gibt OverlordVirus
Mutation | Virus-Mutation | Der Virus übernimmt bis zu 5 Fahrzeuge für 20 Sekunden. | Virus Mutation | The virus takes over up to 5 vehicles for 20 seconds. | JGMFMutation | TAKEOVER_TARGETS 2 #Zentrale ; TAKEOVER_TIME 5 #Zentrale
Trugbilder1 | Trugbilder 1 | Fähigkeit: drei falsche Panzer täuschen den Gegner. | Decoys 1 | Power: three fake tanks deceive the enemy. | JGMFTrugbilder | gibt Trugbilder1
Trugbilder2 | Trugbilder 2 | Fünf falsche Panzer. | Decoys 2 | Five fake tanks. | JGMFTrugbilder | gibt Trugbilder2
Trugbilder3 | Trugbilder 3 | Sieben falsche Panzer, die dreimal so viel aushalten. | Decoys 3 | Seven fake tanks that withstand three times as much. | JGMFTrugbilder | gibt Trugbilder3
Sprengfalle | Sprengfalle | Trugbilder explodieren, wenn sie zerstört werden oder erlöschen. | Booby Trap | Decoys explode when they are destroyed or fade. | JGMFSprengfalle | frei Upgrade_JudgementMercerSprengfalle
Rueckruf1 | Rückruf 1 | Fähigkeit: holt bis zu 3 eigene Einheiten sofort zur Zentrale. | Recall 1 | Power: brings up to 3 own units to the command center at once. | JGMFRueckruf | gibt Rueckruf1
Rueckruf2 | Rückruf 2 | Bis zu 6 Einheiten. | Recall 2 | Up to 6 units. | JGMFRueckruf | gibt Rueckruf2
Tarnfeld | Tarnfeld | Fähigkeit: eigene Fahrzeuge in einem Gebiet sind 20 Sekunden unsichtbar. | Stealth Field | Power: own vehicles in an area are invisible for 20 seconds. | JGMFTarnfeld | gibt Tarnfeld
Datenhandel | Datenhandel | Serverfarmen bringen 10 % mehr. | Data Trade | Server farms earn 10% more. | JGMServerfarm | POWER_INCOME 10%
Zeckenserie | Zecken-Serie | EMP-Zecken kosten 25 % weniger. | Tick Series | EMP ticks cost 25% less. | JGMZecke | COST 25% #Zecke
ZaeherGriff | Zäher Griff | Eine Zecke lähmt 10 statt 8 Sekunden. | Tight Grip | A tick paralyzes for 10 instead of 8 seconds. | JGMFGriff | LATCH_TIME 2 #Zecke
HungrigeDrohnen | Hungrige Drohnen | Fressdrohnen kosten 20 % weniger. | Hungry Drones | Devourer drones cost 20% less. | JGMFressdrohne | COST 20% #Fressdrohne
Schwebeturbo | Schwebeturbo | Der Phantom fährt 15 % schneller. | Hover Turbo | The Phantom drives 15% faster. | JGMPhantom | frei Upgrade_JudgementMercerSchwebeturbo
Marktdaten | Marktdaten | +5 % Geld aus jeder Lieferung. | Market Data | +5% money from every delivery. | JGMNachschub | INCOME 5%
Schuerfprogramm | Schürfprogramm | 25 $ alle 10 Sekunden. | Mining Program | $25 every 10 seconds. | JGMFSchuerfen | PASSIVE_INCOME 25
Serverkuehlung | Serverkühlung | Serverfarmen bringen weitere 15 % mehr. | Server Cooling | Server farms earn another 15% more. | JGMFKuehlung | POWER_INCOME 15%
GoldeneLeitung | Goldene Leitung | +15 % Geld aus jeder Lieferung. | Golden Line | +15% money from every delivery. | JGMTransporter | INCOME 15%
Prozessoren | Schnelle Prozessoren | Der Punkt von selbst kommt 15 % schneller. | Fast Processors | The point by itself comes 15% faster. | JGMFPunkte | POINT_SPEED 15%
Rabattcode | Rabattcode | Aufrüstungen kosten 10 % weniger. | Discount Code | Upgrades cost 10% less. | JGMFRabatt | UPGRADE_COST 10%
Kontoangriff1 | Kontoangriff 1 | Fähigkeit: stiehlt 500 $ aus einem gegnerischen Nachschublager. | Account Attack 1 | Power: steals $500 from an enemy supply center. | JGMFKonto | gibt Kontoangriff1
Kontoangriff2 | Kontoangriff 2 | Stiehlt 1000 $. | Account Attack 2 | Steals $1000. | JGMFKonto | gibt Kontoangriff2
Datenraub | Datenraub | Jeder zerstörte Gegner bringt 5 % seines Preises. | Data Theft | Every destroyed enemy brings 5% of its price. | JGMFDatenraub | BOUNTY 5%
Funkstille | Funkstille | Fähigkeit: schaltet das Radar eines Gegners 30 Sekunden aus. | Radio Silence | Power: turns off the radar of an enemy for 30 seconds. | JGMFFunkstille | gibt Funkstille
"""

DOKTRINEN = {1: ('Railgun', 'Schwere Waffen, Abwürfe und Schläge aus dem Orbit. Gilt für das ganze Spiel.', 'Railgun', 'Heavy weapons, drops and strikes from orbit. For the whole game.', 'JGMGoliath'),
             2: ('Aegis', 'Schilde, Kuppeln, Türme und Reparatur. Gilt für das ganze Spiel.', 'Aegis', 'Shields, domes, turrets and repair. For the whole game.', 'JGMAegis'),
             3: ('Netzwerk', 'Hacken, täuschen, Geld verdienen. Gilt für das ganze Spiel.', 'Network', 'Hacking, deception and money. For the whole game.', 'JGMVirus')}

#  Je Seite die Äste: "Feld > Feld > ( Ast ; Ast )". Die Tiefe ist die Stufe und damit der Preis (PREIS).
BAUM = {
    0: ['SystemScan > ( Rechenzentrum ; Flugleitrechner > Zielerfassung )', 'Kondensatoren > ErsteHilfe', 'Montagestrasse > Titanlegierung', 'Ausbildungslager > ( Zieloptik ; Kampfsimulator )',
        'Servernetz > Nachschubvertrag', 'Geruest > Verbundstahl'],
    1: ['Exosuit1 > Exosuit2 > ( Exosuit3 > Hornissenschwarm ; Panzerabwurf1 > Panzerabwurf2 > Elitefabrik )',
        'Schiene1 > Schiene2 > Schiene3 > Feuerleitung > Orbitalbatterie',
        'Spulen > ( Durchschlag > Weitschuss > Gebaeudeknacker ; Schnelllader > Sonne > Nachladeautomat > Totalangriff )',
        'Zielcomputer > ( Fliessband ; Bomben ; Mechwerkstatt > ( Plasmabrand > GoliathSerie > SuperMech ; Bebenschritt > Jagdinstinkt ) )',
        'Kampfprogramm > Panzerschule > TitanDrill'],
    2: ['Notladung1 > Notladung2 > Notladung3 > MiniKuppel > Dauerkuppel',
        'Schilde1 > ( Schildrabatt > Soforthuelle > Rueckschlag ; Schnellladung > ( Notstrom > Sparkuppel ; EMPHaertung > Schildreserve > Schilde2 ) )',
        'Panzerung > ZaeheCyborgs',
        'Turmbau > ( Phalanx > SchwereTuerme > Schnellfeuer ; Waende > Turmabwurf > Bollwerk > Festung ; Reaktorschutz )',
        'Naniten > Nanitenwolke1 > ( Nanitenwolke2 > Nanitenwolke3 > Phoenix ; Selbstreparatur )'],
    3: ['BreiterScan > ( Systemabsturz1 > Systemabsturz2 > Systemabsturz3 > Blackout ; Schattenlauf > Turmhack > Virus > Mutation ; Spaehprogramm )',
        'Trugbilder1 > ( Trugbilder2 > Trugbilder3 > Sprengfalle ; Rueckruf1 > Rueckruf2 > Tarnfeld )',
        'Datenhandel > ( Zeckenserie > ( ZaeherGriff ; HungrigeDrohnen ) ; Schwebeturbo )',
        'Marktdaten > Schuerfprogramm > Serverkuehlung > GoldeneLeitung',
        'Prozessoren > Rabattcode > Kontoangriff1 > ( Kontoangriff2 > Datenraub ; Funkstille )'],
}


def fehler(text):
    raise SystemExit(f'mercer_forschung_baum: {text}')


def zeile(z):
    k, name, text, en, text_en, bild, wirkung = [t.strip() for t in z.split('|')]
    tut = dict(gibt=[], frei=[], wirkt=[])
    for w in wirkung.split(';'):
        a, *rest = w.split()
        if a in ('gibt', 'frei'):
            tut[a] += rest
        else:
            tut['wirkt'].append(' '.join([a, *('Only:' + (N + r[1:] if r[0] == '#' else r[1:]) if r[0] in '#+' else r for r in rest)]))
    return k, dict(name=name, text=text, en=en, text_en=text_en, bild=bild, tut=tut)


KNOTEN = dict(zeile(z) for z in FELDER.strip().split('\n') if z.strip())


def ast(text):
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
                    i += 1
                    if w[i - 1] == ')':
                        break
            else:
                a, i = eins(i + 1)
                kinder.append(a)
        return (k, kinder), i
    a, i = eins(0)
    if i != len(w):
        fehler(f'{text}: Rest {w[i:]}')
    return a


def felder():
    """Alle Felder mit Seite, Spalte, Zeile, Vorgänger und Preis."""
    aus = []
    for seite, aeste in BAUM.items():
        frei = [0]

        def lege(a, spalte, vor):
            k, kinder = a
            if spalte >= len(PREIS):
                fehler(f'{k} liegt zu tief')
            f = dict(KNOTEN[k], k=k, seite=seite, spalte=spalte, vor=vor, preis=PREIS[spalte])
            aus.append(f)
            z = [lege(b, spalte + 1, k) for b in kinder]
            if not z:
                z = [frei[0]]
                frei[0] += 100
            f['zeile'] = (z[0] + z[-1]) // 2
            return f['zeile']
        z = [lege(ast(t), 1, f'Weg{seite}' if seite else None) for t in aeste]
        if seite:
            name, text, en, text_en, bild = DOKTRINEN[seite]
            aus.append(dict(k=f'Weg{seite}', seite=seite, spalte=0, zeile=(z[0] + z[-1]) // 2, vor=None, name=name, text=text, en=en, text_en=text_en, bild=bild, preis=0,
                            tut=dict(gibt=[], frei=[f'Upgrade_{N}Weg{seite}'], wirkt=[])))
    namen = [f['k'] for f in aus]
    if len(set(namen)) != len(namen) or set(KNOTEN) - set(namen):
        fehler(f'doppelt oder ohne Platz: {sorted(n for n in set(namen) if namen.count(n) > 1)} {sorted(set(KNOTEN) - set(namen))}')
    for seite in (1, 2, 3):
        n = sum(f['seite'] == seite and f['spalte'] > 0 for f in aus)
        if n != 32:
            fehler(f'Weg {seite} hat {n} Felder statt 32')
    return aus


#  Art, Anzahl, Punkte, Text, Text (en), KindOf
MEILENSTEINE = [('MONEY_EARNED', n, p, f'{n:,} $ verdient'.replace(',', '.'), f'${n:,} earned', '') for n, p in
                ((4000, 1), (9000, 1), (18000, 1), (30000, 1), (45000, 1), (70000, 1), (100000, 1), (140000, 2), (200000, 2))] + \
               [('UNITS_BUILT', n, 1, f'{n} Einheiten gebaut', f'{n} units built', '') for n in (15, 40, 70, 110, 170)] + \
               [('UNITS_DESTROYED', n, p, f'{n} Einheiten zerstört', f'{n} units destroyed', '') for n, p in ((8, 1), (20, 1), (40, 1), (70, 1), (100, 1), (150, 1), (220, 2))] + \
               [('BUILDINGS_DESTROYED', n, p, f'{n} Gebäude zerstört', f'{n} buildings destroyed', '') for n, p in ((2, 1), (5, 1), (9, 1), (14, 1), (22, 2))] + \
               [('BUILDINGS_CAPTURED', n, 1, f'{n}. Gebäude eingenommen', f'{n} captured', '') for n in (1, 2, 4)] + \
               [('OWNS', n, 1, t, e, k) for t, e, n, k in (
                   ('Kaserne gebaut', 'Barracks built', 1, 'FS_BARRACKS'), ('Waffenfabrik gebaut', 'War factory built', 1, 'FS_WARFACTORY'),
                   ('Flugplatz gebaut', 'Airfield built', 1, 'FS_AIRFIELD'), ('Strategiezentrum', 'Strategy center', 1, 'FS_ADVANCED_TECH'),
                   ('Drei Fusionsreaktoren', 'Three fusion reactors', 3, 'FS_POWER'), ('Aegis-Generator', 'Aegis generator', 1, 'FS_SUPERWEAPON'),
                   ('Zwei Nachschublager', 'Two supply centers', 2, 'FS_SUPPLY_CENTER'), ('6 Türme', '6 turrets', 6, 'FS_BASE_DEFENSE'))]

if __name__ == '__main__':
    F = felder()
    for seite in BAUM:
        print(seite, sum(f['seite'] == seite and f['spalte'] > 0 for f in F), 'Felder', sum(f['preis'] for f in F if f['seite'] == seite), 'Punkte')
