"""Baut JudgementDaten.big: unsere eigenen Spieldaten als Zusatz zu den Originalen.

  python -I judgement_big.py <Spielordner mit INIZH.big> <Ausgabe.big>

Der Launcher legt jede .big im Versionsordner daneben und startet das Spiel mit -mod; das Spiel
lädt sie zusätzlich. Inhalt:

- <Ordner>/*.ini        -> Data\\INI\\<Ordner>\\Judgement<Name>.ini, zum Beispiel ParticleSystem
  (eigene Partikelsysteme) oder Multiplayer (Startgeld-Stufen). INI::loadFileDirectory lädt den
  gleichnamigen Ordner nach der Original-Datei (ParticleSystem.ini, Multiplayer.ini).
- FXList/*.txt          -> Data\\INI\\FXList\\Judgement<Name>.ini
  Jede Zeile "<FXList> <Partikelsystem>": Die Original-Definition aus INIZH.big wird mit einem
  zusätzlichen ParticleSystem-Block neu geschrieben. Eine spätere FXList-Definition ersetzt die
  frühere ganz (FXListStore::parseFXListDefinition ruft clear()), deshalb die volle Kopie.
  Die Original-Daten von EA stehen so nicht im Repo, sie werden beim Bauen aus INIZH.big gelesen.

Die Ausgabe hängt nur von den Eingaben ab (sortiert, CRLF), damit beide PCs dieselbe Datei bauen.
"""
import os
import re
import struct
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, '..', '..', 'scripts', 'renderer', 'terrainhd'))
from biglist import entries  # noqa: E402


def lies_aus_big(big, name):
    for n, off, size in entries(big):
        if n.lower() == name.lower():
            with open(big, 'rb') as f:
                f.seek(off)
                return f.read(size).decode('latin-1')
    raise SystemExit(f'{name} nicht in {big}')


def fxlist_bloecke(text):
    """Name -> Text des Blocks ohne die abschließende End-Zeile (End der obersten Ebene steht in Spalte 0)."""
    text = text.replace('\r\n', '\n')
    bloecke = {}
    for m in re.finditer(r'^FXList[ \t]+(\S+)[^\n]*\n(.*?)^End[ \t]*(?:;[^\n]*)?$', text, re.S | re.M):
        bloecke[m.group(1).lower()] = (m.group(1), m.group(2))
    return bloecke


def fenster_block(text, name):
    """(Anfang, Ende) des CHILD-Blocks mit diesem NAME; Blöcke beginnen mit '    CHILD' und enden mit '    END'."""
    n = text.index(f'NAME = "{name}";')
    anfang = text.rindex('\n    CHILD\n', 0, n) + 1
    ende = text.index('\n    END\n', n) + len('\n    END\n')
    return anfang, ende


def setze_rechteck(block, x1, y1, x2, y2):
    neu, anzahl = re.subn(r'UPPERLEFT: \d+ \d+,(\s*)BOTTOMRIGHT: \d+ \d+,',
                          f'UPPERLEFT: {x1} {y1},\\1BOTTOMRIGHT: {x2} {y2},', block, count=1)
    assert anzahl == 1
    return neu


def lan_menue_mit_geschwindigkeit(spielordner):
    """LanGameOptionsMenu.wnd mit dem Regler für die Spielgeschwindigkeit (Judgement 2026-12-16).

    Beschriftung, Regler und Zahl kommen aus SkirmishGameOptionsMenu.wnd (gleiche Optik wie im Gefecht)
    und stehen in einer neuen Zeile unter „Startgeld“; die Chat-Liste darunter wird dafür 28 Punkte
    niedriger. Bereich 15 bis 60 wie GameInfo::GAME_SPEED_MIN/MAX, 30 ist die normale Geschwindigkeit.
    """
    window_big = os.path.join(spielordner, 'WindowZH.big')
    lan = lies_aus_big(window_big, 'Window\\Menus\\LanGameOptionsMenu.wnd').replace('\r\n', '\n')
    gefecht = lies_aus_big(window_big, 'Window\\Menus\\SkirmishGameOptionsMenu.wnd').replace('\r\n', '\n')

    def aus_gefecht(name, neuer_name, rechteck):
        a, e = fenster_block(gefecht, 'SkirmishGameOptionsMenu.wnd:' + name)
        block = gefecht[a:e].replace(f'"SkirmishGameOptionsMenu.wnd:{name}"', f'"LanGameOptionsMenu.wnd:{neuer_name}"')
        return setze_rechteck(block, *rechteck)

    # Zeile wie Startgeld (y 332-356) darunter: y 362-386, Beschriftung und Regler unter Beschriftung und Auswahl.
    beschriftung = aus_gefecht('StaticTextBattleHonors1', 'StaticTextGameSpeedLabel', (144, 362, 240, 386))
    assert 'TEXT = "GUI:GameSpeed";' in beschriftung
    regler = aus_gefecht('SliderGameSpeed', 'SliderGameSpeed', (244, 361, 344, 388))
    regler, anzahl = re.subn(r'MINVALUE: \d+,(\s*)MAXVALUE: \d+;', r'MINVALUE: 15,\1MAXVALUE: 60;', regler)
    assert anzahl == 1
    zahl = aus_gefecht('StaticTextGameSpeed', 'StaticTextGameSpeed', (350, 362, 390, 386))

    a, e = fenster_block(lan, 'LanGameOptionsMenu.wnd:ListboxChatWindowLanGame')
    chat = lan[a:e]
    assert 'UPPERLEFT: 78 364,' in chat
    chat = chat.replace('UPPERLEFT: 78 364,', 'UPPERLEFT: 78 392,')
    return lan[:a] + beschriftung + regler + zahl + chat + lan[e:]


def main(spielordner, ausgabe):
    dateien = {}

    for ordner in sorted(os.listdir(HIER)):
        pfad = os.path.join(HIER, ordner)
        if not os.path.isdir(pfad) or ordner == 'FXList' or ordner.startswith('__'):
            continue
        for n in sorted(os.listdir(pfad)):
            if n.lower().endswith('.ini'):
                text = open(os.path.join(pfad, n), encoding='utf-8').read().replace('\r\n', '\n')
                dateien['Data\\INI\\' + ordner + '\\Judgement' + n] = text

    original = fxlist_bloecke(lies_aus_big(os.path.join(spielordner, 'INIZH.big'), 'Data\\INI\\FXList.ini'))
    fx_ordner = os.path.join(HIER, 'FXList')
    for n in sorted(os.listdir(fx_ordner)):
        if not n.lower().endswith('.txt'):
            continue
        zusatz = {}
        for zeile in open(os.path.join(fx_ordner, n), encoding='utf-8'):
            zeile = zeile.split('#', 1)[0].split()
            if not zeile:
                continue
            assert len(zeile) == 2, zeile
            zusatz.setdefault(zeile[0].lower(), []).append(zeile[1])
        aus = [f'; Erzeugt von GameData/Judgement/judgement_big.py aus {n} und der Original-FXList.ini.\n']
        for key in sorted(zusatz):
            if key not in original:
                raise SystemExit(f'FXList {key} gibt es im Original nicht')
            name, rumpf = original[key]
            aus.append(f'\nFXList {name}\n{rumpf}')
            for ps in zusatz[key]:
                aus.append(f'  ParticleSystem\n    Name = {ps}\n    OrientToObject = Yes\n  End\n')
            aus.append('End\n')
        dateien['Data\\INI\\FXList\\Judgement' + n[:-4] + '.ini'] = ''.join(aus)

    dateien['Window\\Menus\\LanGameOptionsMenu.wnd'] = lan_menue_mit_geschwindigkeit(spielordner)

    namen = sorted(dateien, key=str.lower)
    daten = [dateien[k].replace('\n', '\r\n').encode('latin-1') for k in namen]
    start = 16 + sum(8 + len(k) + 1 for k in namen)
    off = start
    with open(ausgabe, 'wb') as f:
        gesamt = start + sum(len(d) for d in daten)
        f.write(b'BIGF' + struct.pack('<I', gesamt) + struct.pack('>II', len(namen), start))
        for k, d in zip(namen, daten):
            f.write(struct.pack('>II', off, len(d)) + k.encode('ascii') + b'\0')
            off += len(d)
        for d in daten:
            f.write(d)
    for k, d in zip(namen, daten):
        print(f'  {k}  {len(d)} Byte')
    print(f'{ausgabe}: {len(namen)} Dateien')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
