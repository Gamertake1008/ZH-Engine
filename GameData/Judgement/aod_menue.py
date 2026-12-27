"""AOD-Knopf im Einzelspieler-Menü: MainMenu.wnd und WindowTransitions.ini, abgeleitet aus dem Original.

Der Knopf sitzt zwischen „Gefecht“ und „Zurück“ und sieht aus wie „Gefecht“. MainMenu.cpp kennt ihn als ButtonAod und
öffnet die Gefechtsseite im AOD-Modus (SkirmishPreferences::setAodMode).
"""
import os
import re

import ui_menue

ZEILE = 40                         # Abstand der Knöpfe im Menü
WND = 'Window\\Menus\\MainMenu.wnd'
INI = 'Data\\INI\\WindowTransitions.ini'


def menue(text):
    kopf, w = ui_menue.lies_wnd(text)
    gefecht, zurueck = (w.suche('MainMenu.wnd:' + n) for n in ('ButtonSkirmish', 'ButtonSingleBack'))
    zurueck.rechteck(540, 316 + ZEILE, 748, 351 + ZEILE)
    w.suche('MainMenu.wnd:MapBorder').rechteck(532, 108, 756, 360 + ZEILE)
    karte = w.suche('MainMenu.wnd:EarthMap')
    karte.rechteck(532, 108, 756, 352 + ZEILE)
    aod = gefecht.kopie('MainMenu.wnd:ButtonAod')
    aod.rechteck(540, 276 + ZEILE, 748, 312 + ZEILE)
    aod.setze('TEXT', '"GUI:AodMode"')
    aod.setze('TOOLTIPTEXT', '"GUI:AodModeTip"')
    karte.kinder.insert(karte.kinder.index(gefecht) + 1, aod)
    return ui_menue.schreibe_wnd(kopf, w)


def uebergaenge(text):
    """Überall, wo „Gefecht“ aufblitzt, blitzt der neue Knopf mit. Beim Öffnen einen Takt später, „Zurück“ rückt nach."""
    text = text.replace('\r\n', '\n')
    fenster = re.compile(r'^[ \t]*Window[ \t]*\n(?:(?![ \t]*END\b).*\n)*?[ \t]*WinName\s*=\s*MainMenu\.wnd:(ButtonSkirmish|ButtonSingleBack)\b(?:.*\n)(?:(?![ \t]*END\b).*\n)*[ \t]*END[^\n]*\n', re.M | re.I)
    zahl = [0, 0]

    def spaeter(b):
        return re.sub(r'(FrameDelay\s*=\s*)(\d+)', lambda m: m[1] + str(int(m[2]) + 1), b) if 'BUTTONFLASH' in b else b

    def neu(m):
        if m[1] == 'ButtonSkirmish':
            zahl[0] += 1
            return m[0] + spaeter(m[0].replace('ButtonSkirmish', 'ButtonAod'))
        zahl[1] += 1
        return spaeter(m[0])
    aus = fenster.sub(neu, text)
    if zahl[0] < 8 or zahl[0] != zahl[1]:
        raise SystemExit(f'aod_menue: Übergänge {zahl}, erwartet gleich viele und mindestens 8')
    return aus


def build_files(lies_aus_big, spielordner, ini):
    return {WND: menue(lies_aus_big(os.path.join(spielordner, 'WindowZH.big'), WND)),
            INI: uebergaenge(next(t for n, t in ini.items() if n.lower() == INI.lower()))}
