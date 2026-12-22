# GLA-Panzer: selbst gebaute Modelle
Zwanzig Fahrzeuge (je Fraktion vier und eine Supereinheit), die Riesenrakete und vier Panzerschmieden, alles aus Code.
- `teile.py` Werkzeugkasten (Wannen, Ketten, Räder, Rohre), `panzer.py` die Fahrzeuge, `schmiede.py` das Gebäude
- `schau.py <name>` / `schauhaus.py`: Vorschau als PNG
- `aus.py GlaPanzerZH.big` baut alles samt Knopfbildern (`JGKSYMB.tga`, Reihenfolge wie `SYMBOLE` in `gla_panzer.py`)
- `flicken.py <big> <name>...` baut nur einzelne Teile neu
Braucht `form.py`, `platz.py` und Verwandte aus `../gla_luft`. Pfade zeigen auf D:/ZH-Messung (Rechner des Kollegen).

Die Spieldaten schreibt `GameData/Judgement/gla_panzer.py`. **`GlaPanzerZH.big` und `JudgementDaten.big` gehören zusammen.**
Die Schmiede nutzt das Nachtleuchten `JGGSCHEIN.tga` und Geschosse aus `GlaLuftwaffeZH.big`.
Knochen: `TREADSL/R` brauchen den verschiebbaren Texturabbilder (`kettenstoff`), `RAKETE01` verschwindet nach dem Abschuss.
