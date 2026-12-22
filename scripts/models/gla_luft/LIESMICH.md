# GLA-Luftwaffe: selbst gebaute Modelle
Alles entsteht aus Code (Form und Bemalung), keine Teile aus fremden Mods.
- `form.py` Werkzeugkasten, `jaeger/bomber/drohne/heli.py` Fluggeraete, `platz.py` Flugplatz (grund, gift, tarn, bombe)
- `zeige.py <name>` / `zeigeplatz.py <art>`: Vorschau als PNG
- `ausgabe.py` / `ausgabe.py platz`: schreibt eine TEST-Datei, in der die Modelle vorhandene Einheiten/Gebaeude ersetzen. Nie ausliefern.
- `spielbild.sh`, `platzbild.sh`: Aufnahme im Spiel auf eigenem Desktop (braucht die Test-exe mit Bau-Szene)
Pfade zeigen auf D:/ZH-Messung (Rechner des Kollegen).

## Paket fürs Spiel (seit 2026-12-22)

`python ausgabe.py GlaLuftwaffeZH.big` baut alles in rund 40 Sekunden: vier Fluggeräte (heil, beschädigt), zwei Fässer
(Bomber), vier Flugplätze in drei Schadensstufen je mit Schneefassung, die Nachtlichter als eigene kleine Modelle
(`JGGFLUG_N`, `_DN`, `_EN`; das Spiel legt sie als zweites Modell darüber) und `JGGSYMB.tga` mit den Knopfbildern.
Endungen: `D` beschädigt, `E` fast zerstört, `N` Nacht, `S` Schnee.

Die Spieldaten dazu (Objekte, Waffen, Knöpfe, Computergegner) schreibt `GameData/Judgement/gla_luft.py` und
`gla_luft_ki.py` in `JudgementDaten.big`. **Beide `.big` gehören zusammen**, und die exe muss
`JudgementSkirmishScripts.scb` und `AttackLocomotorDistance` kennen.
