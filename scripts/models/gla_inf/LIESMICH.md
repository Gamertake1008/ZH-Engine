# Infanterie der GLA

Eigene Figuren auf den Skeletten und Bewegungen des Originals (aus der Spieldatei gelesen, nicht im Repo).

- `figur.py` Baukasten, `trupp.py` alle Figuren (`NEU` 12 neue, `ALT` ersetzte), `schau.py` Vorschau
- `python ausgabe.py <Ziel>/GlaInfanterieZH.big` baut das Bildpaket (etwa 3 min, 95 MB)
- `malen.py` Bemalung: Falten, Nähte, Taschen, Tuchmuster, Verschattung; `nah.py` Nahansicht, `vgl.py` Bilder nebeneinander
- `infsymbole.py` Knopfbilder; der Name darf nicht `symbole.py` sein, sonst wird das Modul der Flugzeuge geladen
- Werte, Waffen, Knöpfe: `GameData/Judgement/gla_infanterie.py`; Truppen der KI: `gla_luft_ki.py`
- Braucht auch `GlaLuftwaffeZH.big` (Granaten- und Fassmodell)
- `ki.py` Gleichlauf und KI, `kopflos.py` + `kampf.py` Waffen, `bilder.sh` Bilder, `rate.sh` Bildrate; der Prüfcode dazu ist `gla-inf-apply.py` im Vault (nie einchecken)

Pfade zeigen auf D:/ZH-Messung (Rechner des Kollegen).
