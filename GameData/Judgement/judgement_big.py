"""Baut JudgementDaten.big: unsere eigenen Spieldaten als Zusatz zu den Originalen.

  python -I judgement_big.py <Spielordner mit INIZH.big> <Ausgabe.big>

Der Launcher legt jede .big im Versionsordner daneben und startet das Spiel mit -mod; das Spiel
lädt sie zusätzlich. Inhalt:

- <Ordner>/*.ini        -> Data\\INI\\<Ordner>\\Judgement<Name>.ini, zum Beispiel ParticleSystem
  (eigene Partikelsysteme) oder Multiplayer (Startgeld-Stufen). INI::loadFileDirectory lädt den
  gleichnamigen Ordner nach der Original-Datei (ParticleSystem.ini, Multiplayer.ini).
- FXList/*.txt          -> Data\\INI\\FXList\\JudgementFXList.ini (alle Dateien zusammen)
  Zeile "<FXList> <Partikelsystem>": Die Original-Definition aus INIZH.big wird mit einem
  zusätzlichen ParticleSystem-Block neu geschrieben.
  Zeile "<FXList> Tracer <Feld>=<Wert> ...": setzt Felder im Tracer-Block des Originals (Leuchtspur).
  Eine spätere FXList-Definition ersetzt die frühere ganz (FXListStore::parseFXListDefinition ruft
  clear()), deshalb die volle Kopie, und alle Zusätze zu einem Effekt aus allen Dateien in einer.
  Die Original-Daten von EA stehen so nicht im Repo, sie werden beim Bauen aus INIZH.big gelesen.
- FXList/*.ini          -> ganz neue FXLists, unverändert hinten an JudgementFXList.ini angehängt.
- Objekte/<Datei>/<Objekt>.ini -> Data\\INI\\Object\\<Datei>.ini: die Original-Datei aus INIZH.big mit
  geändertem Objekt-Block (Befehle #ENTFERNE, #SETZE, #ANHAENGEN, siehe aendere_objekt). Die Datei in
  JudgementDaten.big ersetzt die gleichnamige Original-Datei (BIGFileSystem::loadMods lädt mit overwrite).
- Modelle/MIRV_Silo_Complex.glb -> Art\\W3D\\JGMIRV*.w3d, Art\\Textures\\JGMirv*.tga (neues Atomsilo,
  scripts/models/mirv_silo.py; braucht NBNMissle_A2.W3D aus ZH_Generals\\W3D.big für die alte Rakete)
  und Data\\Audio\\Sounds\\jgsilo*.wav (Luken-Ton, scripts/models/mirv_sound.py).

Die Ausgabe hängt nur von den Eingaben ab (sortiert, CRLF), damit beide PCs dieselbe Datei bauen.
"""
import os
import re
import struct
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, '..', '..', 'scripts', 'renderer', 'terrainhd'))
sys.path.insert(0, os.path.join(HIER, '..', '..', 'scripts', 'models'))
from biglist import entries  # noqa: E402

NICHT_INI_ORDNER = ('FXList', 'Objekte', 'Modelle')


def lies_bytes_aus_big(big, name):
    for n, off, size in entries(big):
        if n.lower() == name.lower():
            with open(big, 'rb') as f:
                f.seek(off)
                return f.read(size)
    raise SystemExit(f'{name} nicht in {big}')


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


def setze_tracer(name, rumpf, felder):
    """Setzt Felder im (einzigen) Tracer-Block eines FXList-Rumpfs; fehlende Felder vor dessen End."""
    m = list(re.finditer(r'^([ \t]*)Tracer[ \t]*\n(.*?)^[ \t]*End[ \t]*$', rumpf, re.S | re.M))
    if len(m) != 1:
        raise SystemExit(f'FXList {name}: {len(m)} Tracer-Blöcke, erwartet genau einer')
    block = m[0].group(2)
    for feld, wert in felder.items():
        block, anzahl = re.subn(rf'^([ \t]*){feld}[ \t]*=[^\n]*$', lambda t: f'{t.group(1)}{feld} = {wert}', block,
                                flags=re.M | re.I)
        if anzahl == 0:
            block += f'    {feld} = {wert}\n'
        elif anzahl > 1:
            raise SystemExit(f'FXList {name}: Tracer-Feld {feld} {anzahl}-mal')
    return rumpf[:m[0].start(2)] + block + rumpf[m[0].end(2):]


def modul_bereich(text, tag):
    """(Anfang, Ende) des Moduls mit diesem ModuleTag: von seiner Zeile bis zum End mit gleicher Einrückung."""
    treffer = list(re.finditer(rf'^([ \t]*)\w+[ \t]*=[ \t]*\w+[ \t]+{tag}[ \t]*(?:;[^\n]*)?$', text, re.M))
    if len(treffer) != 1:
        raise SystemExit(f'{tag}: {len(treffer)}-mal gefunden, erwartet genau einmal')
    m = treffer[0]
    ende = re.compile(rf'^{m.group(1)}End[ \t]*(?:;[^\n]*)?$', re.M).search(text, m.end())
    if ende is None:
        raise SystemExit(f'{tag}: kein End')
    if re.search(r'ModuleTag_\w+', text[m.end():ende.start()]):
        raise SystemExit(f'{tag}: ein anderes Modul liegt dazwischen, Einrückung passt nicht')
    return m.start(), ende.end()


def aendere_objekt(text, objekt, befehle_datei):
    """Ändert den Block "Object <objekt>" (Ende: End in Spalte 0) nach den Befehlen der Datei."""
    text = text.replace('\r\n', '\n')
    m = re.search(rf'^Object[ \t]+{objekt}[ \t]*(?:;[^\n]*)?\n(.*?)^End[ \t]*(?:;[^\n]*)?$', text, re.S | re.M)
    if m is None:
        raise SystemExit(f'Object {objekt} nicht gefunden')
    rumpf = m.group(1)
    zeilen = open(befehle_datei, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
    anhang = None
    for zeile in zeilen:
        if anhang is not None:
            anhang.append(zeile)
            continue
        if not zeile.startswith('#'):
            continue
        teile = zeile[1:].split(None, 2)
        if teile[0] == 'ENTFERNE':
            a, e = modul_bereich(rumpf, teile[1])
            rumpf = rumpf[:a] + rumpf[e:].lstrip('\n')
        elif teile[0] == 'SETZE':
            feld, wert = (t.strip() for t in teile[2].split('=', 1))
            if teile[1] == '-':
                rumpf, anzahl = re.subn(rf'^([ \t]*){feld}[ \t]*=[^\n]*$', lambda t: f'{t.group(1)}{feld} = {wert}', rumpf, flags=re.M)
                if anzahl != 1:
                    raise SystemExit(f'{objekt}: Feld {feld} {anzahl}-mal')
            else:
                a, e = modul_bereich(rumpf, teile[1])
                modul = rumpf[a:e]
                modul, anzahl = re.subn(rf'^([ \t]*){feld}[ \t]*=[^\n]*$', lambda t: f'{t.group(1)}{feld} = {wert}', modul, flags=re.M)
                if anzahl == 0:
                    ende = modul.rindex('\n') + 1
                    modul = modul[:ende] + f'    {feld} = {wert}\n' + modul[ende:]
                elif anzahl > 1:
                    raise SystemExit(f'{objekt} {teile[1]}: Feld {feld} {anzahl}-mal')
                rumpf = rumpf[:a] + modul + rumpf[e:]
        elif teile[0] == 'ANHAENGEN':
            anhang = []
        else:
            raise SystemExit(f'{befehle_datei}: unbekannter Befehl {zeile}')
    if anhang:
        rumpf = rumpf.rstrip('\n') + '\n\n' + '\n'.join(anhang).strip('\n') + '\n\n'
    kopf = f'; Geändert von GameData/Judgement/judgement_big.py nach {os.path.relpath(befehle_datei, HIER)}\n'
    return text[:m.start(1)] + kopf + rumpf + text[m.end(1):]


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
        if not os.path.isdir(pfad) or ordner in NICHT_INI_ORDNER or ordner.startswith('__'):
            continue
        for n in sorted(os.listdir(pfad)):
            if n.lower().endswith('.ini'):
                text = open(os.path.join(pfad, n), encoding='utf-8').read().replace('\r\n', '\n')
                dateien['Data\\INI\\' + ordner + '\\Judgement' + n] = text

    original = fxlist_bloecke(lies_aus_big(os.path.join(spielordner, 'INIZH.big'), 'Data\\INI\\FXList.ini'))
    fx_ordner = os.path.join(HIER, 'FXList')
    quellen = sorted(n for n in os.listdir(fx_ordner) if n.lower().endswith('.txt'))
    partikel, tracer = {}, {}
    for n in quellen:
        for zeile in open(os.path.join(fx_ordner, n), encoding='utf-8'):
            zeile = zeile.split('#', 1)[0].split()
            if not zeile:
                continue
            key = zeile[0].lower()
            if key not in original:
                raise SystemExit(f'{n}: FXList {zeile[0]} gibt es im Original nicht')
            if len(zeile) >= 3 and zeile[1] == 'Tracer':
                for paar in zeile[2:]:
                    feld, wert = paar.split('=', 1)
                    tracer.setdefault(key, {})[feld] = wert.replace('_', ' ')  # Farbe: R:255_G:214_B:140
            else:
                assert len(zeile) == 2, zeile
                partikel.setdefault(key, []).append(zeile[1])
    aus = [f'; Erzeugt von GameData/Judgement/judgement_big.py aus {", ".join(quellen)} und der Original-FXList.ini.\n']
    for key in sorted(set(partikel) | set(tracer)):
        name, rumpf = original[key]
        if key in tracer:
            rumpf = setze_tracer(name, rumpf, tracer[key])
        aus.append(f'\nFXList {name}\n{rumpf}')
        for ps in partikel.get(key, []):
            aus.append(f'  ParticleSystem\n    Name = {ps}\n    OrientToObject = Yes\n  End\n')
        aus.append('End\n')
    for n in sorted(os.listdir(fx_ordner)):
        if n.lower().endswith('.ini'):
            aus.append(f'\n; ---- {n} ----\n')
            aus.append(open(os.path.join(fx_ordner, n), encoding='utf-8').read().replace('\r\n', '\n'))
    dateien['Data\\INI\\FXList\\JudgementFXList.ini'] = ''.join(aus)

    objekte = os.path.join(HIER, 'Objekte')
    for datei in sorted(os.listdir(objekte)):
        name = 'Data\\INI\\Object\\' + datei + '.ini'
        text = lies_aus_big(os.path.join(spielordner, 'INIZH.big'), name)
        for n in sorted(os.listdir(os.path.join(objekte, datei))):
            text = aendere_objekt(text, n[:-4], os.path.join(objekte, datei, n))
        dateien[name] = text

    import mirv_silo
    import mirv_sound
    glb = os.path.join(HIER, 'Modelle', 'MIRV_Silo_Complex.glb')
    alte_rakete = lies_bytes_aus_big(os.path.join(spielordner, 'ZH_Generals', 'W3D.big'), 'Art\\W3D\\NBNMissle_A2.W3D')
    dateien.update(mirv_silo.build_files(glb, alte_rakete))
    dateien.update(mirv_sound.build_files())

    dateien['Window\\Menus\\LanGameOptionsMenu.wnd'] = lan_menue_mit_geschwindigkeit(spielordner)

    namen = sorted(dateien, key=str.lower)
    daten = [d if isinstance(d, bytes) else d.replace('\n', '\r\n').encode('latin-1') for d in (dateien[k] for k in namen)]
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
