"""Mehr Plätze in der Leiste aller Bauarbeiter (Bulldozer, Arbeiter): drei Reihen zu neun statt zwei zu sieben Knöpfen.

ControlBar.wnd bekommt die versteckten Knöpfe 15 bis 27 (die Lage setzt ControlBar::layoutCommandWindows), jede Leiste eines
Bauarbeiters die Zeile ExtraSlots. Die Plätze 1 bis 14 bleiben in den oberen beiden Reihen; 15 bis 21 ist die dritte Reihe,
22 bis 24 die achte und 25 bis 27 die neunte Spalte. Läuft als letztes, damit auch neue Leisten dabei sind."""
import re

import ui_menue

PLAETZE = 27
LEISTEN = r'(?:\w*(?:Dozer|Worker)\w*CommandSet\w*|JudgementMercerBulldozerSet)'


def spalte_reihe(n):
    """Platz des Knopfes n (1..27), wie in ControlBarCommand.cpp"""
    if n <= 14:
        return (n - 1) // 2, (n - 1) % 2
    return (n - 15, 2) if n <= 21 else (7 + (n - 22) // 3, (n - 22) % 3)


def fenster(lies_aus_big, window_big):
    kopf, w = ui_menue.lies_wnd(lies_aus_big(window_big, 'Window\\ControlBar.wnd'))

    def eltern(f):
        for k in f.kinder:
            if k.name() == 'ControlBar.wnd:ButtonCommand01':
                return f
            e = eltern(k)
            if e:
                return e
        return None
    e = eltern(w)
    vorlage = w.suche('ControlBar.wnd:ButtonCommand01')
    for n in range(15, PLAETZE + 1):
        k = vorlage.kopie(f'ControlBar.wnd:ButtonCommand{n:02d}')
        k.setze('STATUS', vorlage.hole('STATUS') + '+HIDDEN')
        e.kinder.insert(0, k)
    return ui_menue.schreibe_wnd(kopf, w)


def build_files(ini, dateien, lies_aus_big, window_big):
    pfad = next(n for n in ini if n.lower() == 'data\\ini\\commandset.ini')
    pfad = next((n for n in dateien if n.lower() == pfad.lower()), pfad)
    aus = {'Window\\ControlBar.wnd': fenster(lies_aus_big, window_big)}
    summe = 0
    for n in {pfad, *(k for k in dateien if k.lower().endswith('.ini') and isinstance(dateien[k], str))}:
        t = dateien.get(n, ini.get(n))
        t, k = re.subn(rf'^(CommandSet[ \t]+{LEISTEN}[ \t]*(?:;[^\n]*)?\r?\n)', r'\1  ExtraSlots = Yes\n', t, flags=re.M | re.I)
        if k:
            aus[n] = t
            summe += k
    if summe < 20:
        raise SystemExit(f'nur {summe} Leisten von Bauarbeitern gefunden')
    print(f'Bauleiste: {summe} Leisten mit {PLAETZE} Plätzen')
    return aus
