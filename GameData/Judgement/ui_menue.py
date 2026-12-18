"""Die Seite „Oberfläche“ im Optionsmenü (Ingame-UI, Judgement 2026-12-18).

build_files(spielordner) liefert für judgement_big.py:
- Window\\Menus\\JudgementOberflaeche.wnd : die Seite. Ihre Bausteine (Rahmen, Titel, Linie, Auswahl, Kästchen,
  Regler, Knöpfe) kommen aus OptionsMenu.wnd, die Liste aus ReplayMenu.wnd, damit alles aussieht wie im Spiel.
  Rückrufe: JudgementOberflaeche{Init,Update,Shutdown,System,Input} (UIStyleMenu.cpp).
- Window\\Menus\\OptionsMenu.wnd : das Original mit dem Knopf „Oberfläche“ oben rechts; dafür wird der
  ungenutzte Knopf ButtonKeyboardOptions (lag außerhalb des Bildes, x 747-923) dorthin geschoben und beschriftet.
- Art\\Textures\\JGFarbrad.tga und Data\\INI\\MappedImages\\HandCreated\\JudgementFarbrad.ini : das Farbrad
  (Farbton im Kreis, Sättigung nach außen; die Helligkeit kommt vom Regler).

Die EA-Dateien stehen nicht im Repo; sie werden beim Bauen aus WindowZH.big gelesen.
"""
import os
import re
import struct

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
NAME = 'JudgementOberflaeche.wnd'
FARBRAD = 128            # Pixel; im Menü 160x160 Punkte


# ---------------------------------------------------------------------------------------------
# .wnd lesen und schreiben: WINDOW <Eigenschaften> [CHILD WINDOW ... END]... [ENDALLCHILDREN] END
class Fenster:
    def __init__(self, eigenschaften, kinder):
        self.eigenschaften = eigenschaften    # Liste von Textblöcken "  NAME = ...;"
        self.kinder = kinder

    def name(self):
        for e in self.eigenschaften:
            m = re.match(r'\s*NAME = "([^"]*)";', e)
            if m:
                return m.group(1)
        return ''

    def setze(self, schluessel, wert):
        """Ersetzt die Eigenschaft (ganzer Block bis ';') durch '<schluessel> = <wert>;'."""
        for i, e in enumerate(self.eigenschaften):
            if re.match(r'\s*' + schluessel + r' =', e):
                einzug = re.match(r'(\s*)', e).group(1)
                self.eigenschaften[i] = f'{einzug}{schluessel} = {wert};'
                return
        raise KeyError(schluessel)

    def hole(self, schluessel):
        for e in self.eigenschaften:
            if re.match(r'\s*' + schluessel + r' =', e):
                return e.split('=', 1)[1].strip().rstrip(';')
        raise KeyError(schluessel)

    def rechteck(self, x1, y1, x2, y2):
        self.setze('SCREENRECT', f'UPPERLEFT: {x1} {y1},\n               BOTTOMRIGHT: {x2} {y2},\n'
                                 f'               CREATIONRESOLUTION: 800 600')

    def suche(self, name):
        if self.name() == name:
            return self
        for k in self.kinder:
            f = k.suche(name)
            if f:
                return f
        return None

    def kopie(self, neuer_name=None, mit_kindern=True):
        f = Fenster(list(self.eigenschaften), [k.kopie() for k in self.kinder] if mit_kindern else [])
        if neuer_name is not None:
            f.setze('NAME', f'"{neuer_name}"')
        return f

    def text(self, tiefe=0):
        z = ' ' * (2 * tiefe)
        aus = [z + 'WINDOW']
        for e in self.eigenschaften:
            aus.append(re.sub(r'^\s*', z + '  ', e, count=1).replace('\n' + ' ' * 0, '\n'))
        for k in self.kinder:
            aus.append(z + '  CHILD')
            aus.append(k.text(tiefe + 1))
        if self.kinder:
            aus.append(z + 'ENDALLCHILDREN')
        aus.append(z + 'END')
        return '\n'.join(aus)


def lies_wnd(text):
    zeilen = text.replace('\r\n', '\n').split('\n')
    pos = 0
    kopf = []
    while zeilen[pos].strip() != 'WINDOW':
        kopf.append(zeilen[pos]); pos += 1

    def fenster():
        nonlocal pos
        assert zeilen[pos].strip() == 'WINDOW', zeilen[pos]
        pos += 1
        eig, kinder, block = [], [], []
        while True:
            t = zeilen[pos].strip()
            if not block and t == 'CHILD':
                pos += 1; kinder.append(fenster()); continue
            if not block and t == 'ENDALLCHILDREN':
                pos += 1; continue
            if not block and t == 'END':
                pos += 1; return Fenster(eig, kinder)
            block.append(zeilen[pos]); pos += 1
            if t.endswith(';'):
                eig.append('\n'.join(block)); block = []
    wurzel = fenster()
    return '\n'.join(kopf), wurzel


def schreibe_wnd(kopf, wurzel):
    return kopf + '\n' + wurzel.text() + '\n'


# ---------------------------------------------------------------------------------------------
def farbrad():
    """RGBA: Farbton im Kreis, Sättigung nach außen, außen durchsichtig (kantenglatt)."""
    n = FARBRAD
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    dx, dy = (x + 0.5) / n * 2 - 1, (y + 0.5) / n * 2 - 1
    r = np.hypot(dx, dy)
    h = (np.degrees(np.arctan2(-dy, dx)) % 360) / 60.0       # 0 = rot rechts, gegen den Uhrzeiger
    s = np.clip(r, 0, 1)
    c = s
    xx = c * (1 - np.abs(h % 2 - 1))
    z = np.zeros_like(h)
    i = h.astype(int) % 6
    rgb = np.select([i[..., None] == k for k in range(6)],
                    [np.stack(t, -1) for t in ((c, xx, z), (xx, c, z), (z, c, xx), (z, xx, c), (xx, z, c), (c, z, xx))])
    rgb = rgb + (1 - s)[..., None]          # Wert 1: Mitte weiß
    a = np.clip((1 - r) * n / 2 + 0.5, 0, 1)
    bild = np.dstack([rgb, a])
    return np.clip(np.rint(bild * 255), 0, 255).astype(np.uint8)


def tga32(rgba):
    h, w, _ = rgba.shape
    kopf = struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 0x28)
    return kopf + rgba[..., [2, 1, 0, 3]].tobytes()


# ---------------------------------------------------------------------------------------------
def build_files(lies_aus_big, spielordner):
    window_big = os.path.join(spielordner, 'WindowZH.big')
    _, opt = lies_wnd(lies_aus_big(window_big, 'Window\\Menus\\OptionsMenu.wnd'))
    opt_kopf, _ = lies_wnd(lies_aus_big(window_big, 'Window\\Menus\\OptionsMenu.wnd'))
    _, replay = lies_wnd(lies_aus_big(window_big, 'Window\\Menus\\ReplayMenu.wnd'))

    def baustein(quelle, name, neu, rechteck, text=None):
        f = quelle.suche(name)
        assert f is not None, name
        f = f.kopie(NAME + ':' + neu, mit_kindern=f.hole('WINDOWTYPE') in ('COMBOBOX', 'HORZSLIDER', 'SCROLLLISTBOX'))
        f.rechteck(*rechteck)
        if text is not None:
            f.setze('TEXT', f'"{text}"')
        return f

    # Titel-Textfeld ohne Namen: das erste STATICTEXT mit TEXT "GUI:Options"
    titel = next(f for f in _alle(opt) if f.hole('WINDOWTYPE') == 'STATICTEXT' and _text(f) == 'GUI:Options')
    kinder = [
        _umbenannt(titel, 'Titel', (152, 21, 450, 54), 'GUI:JudgementOberflaeche'),
        baustein(opt, 'OptionsMenu.wnd:Line', 'Linie', (135, 55, 650, 56)),
        # links: Stil und Farbe
        baustein(opt, 'OptionsMenu.wnd:DetailLabel', 'LabelStil', (156, 64, 380, 88), 'GUI:JudgementUIStil'),
        baustein(opt, 'OptionsMenu.wnd:ComboBoxDetail', 'ComboBoxStil', (159, 88, 380, 112)),
        baustein(opt, 'OptionsMenu.wnd:CheckAlternateMouse', 'CheckEigeneFarbe', (160, 122, 380, 146), 'GUI:JudgementUIEigeneFarbe'),
        _bildfenster(opt, 'Farbrad', (176, 154, 336, 314), 'JGFarbrad'),
        _bildfenster(opt, 'Farbvorschau', (344, 154, 380, 190), 'NoImage'),
        baustein(opt, 'OptionsMenu.wnd:GammaLabel', 'LabelHelligkeit', (156, 318, 380, 342), 'GUI:JudgementUIHelligkeit'),
        baustein(opt, 'OptionsMenu.wnd:SliderGamma', 'SliderHelligkeit', (164, 342, 372, 366)),
        # rechts: Tasten
        baustein(opt, 'OptionsMenu.wnd:DetailLabel', 'LabelTasten', (398, 64, 632, 88), 'GUI:JudgementUITasten'),
        baustein(opt, 'OptionsMenu.wnd:ComboBoxDetail', 'ComboBoxFraktion', (400, 88, 632, 112)),
        _liste(replay, (398, 118, 634, 446)),
        baustein(opt, 'OptionsMenu.wnd:ButtonDefaults', 'ButtonTasteAendern', (398, 452, 514, 480), 'GUI:JudgementUITasteAendern'),
        baustein(opt, 'OptionsMenu.wnd:ButtonDefaults', 'ButtonTasteZurueck', (518, 452, 634, 480), 'GUI:JudgementUITasteZurueck'),
        # TEXT darf nicht leer sein (parseText in GameWindowManagerScript.cpp stürzt sonst ab); der Code leert ihn.
        baustein(opt, 'OptionsMenu.wnd:GammaLabel', 'Hinweis', (398, 484, 634, 520), 'GUI:JudgementUIDoppelt'),
        # unten wie im Optionsmenü
        baustein(opt, 'OptionsMenu.wnd:ButtonDefaults', 'ButtonStandard', (152, 528, 308, 560), 'GUI:JudgementUIStandard'),
        baustein(opt, 'OptionsMenu.wnd:ButtonAccept', 'ButtonAccept', (312, 528, 471, 560)),
        baustein(opt, 'OptionsMenu.wnd:ButtonBack', 'ButtonBack', (476, 528, 635, 560)),
    ]
    for f in kinder:
        if _hat(f, 'TOOLTIPTEXT'):      # die kopierten Tooltips gehören zu den Original-Knöpfen
            f.eigenschaften = [e for e in f.eigenschaften if not re.match(r'\s*TOOLTIPTEXT =', e)]
    # Aufklappende Auswahllisten zuletzt, damit sie über dem Farbrad und der Liste liegen.
    kinder.sort(key=lambda f: f.hole('WINDOWTYPE') == 'COMBOBOX')
    # Rahmen wie OptionsMenuParent (bekommt die Meldungen aller Knöpfe), darin das dunkle Feld wie
    # OptionsMenuParentOld (reicht seine Meldungen an den Rahmen weiter).
    rahmen = opt.suche('OptionsMenu.wnd:OptionsMenuParent').kopie(NAME + ':Rahmen', mit_kindern=False)
    # Keine Funktionsnamen in der .wnd: UIStyleMenu.cpp setzt die Funktionen beim Öffnen selbst. Namen im
    # FunctionLexicon bekämen beim Start Namensnummern vor den Spieldaten und verschöben deren Nummern, und
    # davon hängt die Spiellogik ab (Prüf-Replays blitze/messung1 liefen auseinander, 2026-12-18).
    rahmen.setze('SYSTEMCALLBACK', '"[None]"')
    innen = opt.suche('OptionsMenu.wnd:OptionsMenuParentOld').kopie(NAME + ':Innen', mit_kindern=False)
    assert innen.hole('SYSTEMCALLBACK') == '"PassMessagesToParentSystem"'
    # Im Optionsmenü decken schwarze Unterfelder das Hauptmenü ab; hier gibt es keine, also das Feld selbst deckend.
    alt = innen.hole('ENABLEDDRAWDATA')
    assert alt.count('COLOR: 2 2 2 175,') == 1, alt[:80]
    innen.setze('ENABLEDDRAWDATA', alt.replace('COLOR: 2 2 2 175,', 'COLOR: 2 2 2 255,'))
    innen.kinder = kinder
    rahmen.kinder = [innen]
    wurzel = opt.kopie(NAME + ':', mit_kindern=False)
    wurzel.setze('SYSTEMCALLBACK', '"[None]"')
    wurzel.setze('INPUTCALLBACK', '"[None]"')
    wurzel.kinder = [rahmen]
    kopf = (opt_kopf.replace('OptionsMenuInit', '[None]')
            .replace('OptionsMenuUpdate', '[None]')
            .replace('OptionsMenuShutdown', '[None]'))
    assert kopf.count('[None]') == 3 and 'Judgement' not in kopf

    # Optionsmenü: der ungenutzte Tastatur-Knopf (versteckt, außerhalb des Bildes) wird „Oberfläche“ oben rechts
    # neben dem Titel: an seiner Stelle eine Kopie von ButtonDefaults (gleiches Aussehen) mit seinem Namen.
    _ersetze_kind(opt, 'OptionsMenu.wnd:ButtonKeyboardOptions',
                  _umbenannt_voll(opt.suche('OptionsMenu.wnd:ButtonDefaults'), 'OptionsMenu.wnd:ButtonKeyboardOptions',
                                  (476, 22, 635, 50), 'GUI:JudgementOberflaeche'))

    ini = (f'; Erzeugt von GameData/Judgement/ui_menue.py: das Farbrad der Seite Oberfläche.\n\n'
           f'MappedImage JGFarbrad\n  Texture = JGFarbrad.tga\n  TextureWidth = {FARBRAD}\n  TextureHeight = {FARBRAD}\n'
           f'  Coords = Left:0 Top:0 Right:{FARBRAD} Bottom:{FARBRAD}\n  Status = NONE\nEnd\n')
    seite = schreibe_wnd(kopf, wurzel)
    assert 'TEXT = "";' not in seite
    return {
        'Window\\Menus\\' + NAME: seite,
        'Window\\Menus\\OptionsMenu.wnd': schreibe_wnd(opt_kopf, opt),
        'Art\\Textures\\JGFarbrad.tga': tga32(farbrad()),
        'Data\\INI\\MappedImages\\HandCreated\\JudgementFarbrad.ini': ini,
    }


def _ersetze_kind(wurzel, name, neu):
    for f in _alle(wurzel):
        for i, k in enumerate(f.kinder):
            if k.name() == name:
                f.kinder[i] = neu
                return
    raise KeyError(name)


def _umbenannt_voll(f, name, rechteck, text):
    k = f.kopie(name, mit_kindern=False)
    k.rechteck(*rechteck)
    k.setze('TEXT', f'"{text}"')
    return k


def _alle(f):
    yield f
    for k in f.kinder:
        yield from _alle(k)


def _hat(f, schluessel):
    try:
        f.hole(schluessel)
        return True
    except KeyError:
        return False


def _text(f):
    return f.hole('TEXT').strip('"') if _hat(f, 'TEXT') else ''


def _umbenannt(f, neu, rechteck, text):
    k = f.kopie(NAME + ':' + neu, mit_kindern=False)
    k.rechteck(*rechteck)
    k.setze('TEXT', f'"{text}"')
    return k


def _bildfenster(opt, neu, rechteck, bild):
    """Ein USER-Fenster mit einem Bild (Farbrad) oder einer Farbfläche (Vorschau, Farbe setzt der Code)."""
    f = opt.suche('OptionsMenu.wnd:Line').kopie(NAME + ':' + neu, mit_kindern=False)
    f.rechteck(*rechteck)
    zeilen = ',\n'.join(['IMAGE: ' + bild + ', COLOR: 255 255 255 255, BORDERCOLOR: 255 255 255 0'] +
                        ['IMAGE: NoImage, COLOR: 255 255 255 0, BORDERCOLOR: 255 255 255 0'] * 8)
    for art in ('ENABLEDDRAWDATA', 'DISABLEDDRAWDATA', 'HILITEDRAWDATA'):
        f.setze(art, zeilen)
    f.setze('STATUS', 'ENABLED+IMAGE' if bild != 'NoImage' else 'ENABLED')
    return f


def _liste(replay, rechteck):
    f = replay.suche('ReplayMenu.wnd:ListboxReplayFiles').kopie(NAME + ':ListboxTasten')
    f.rechteck(*rechteck)
    daten = f.hole('LISTBOXDATA')
    daten = re.sub(r'LENGTH: \d+', 'LENGTH: 400', daten)
    daten = re.sub(r'COLUMNS: \d+,(\s*COLUMNSWIDTH: \d+,)+', 'COLUMNS: 2,\n                      COLUMNSWIDTH: 78,\n'
                   '                      COLUMNSWIDTH: 22,', daten)
    f.setze('LISTBOXDATA', daten)
    # Kinder (Bildlaufleiste) heißen nach der Liste; ihre Lage rechnet das Spiel aus der Liste.
    for k in _alle(f):
        if k is not f and k.name():
            k.setze('NAME', '"' + k.name().replace('ReplayMenu.wnd:', NAME + ':') + '"')
    return f
