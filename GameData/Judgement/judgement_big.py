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

- Ableitungen/*.txt     -> Kopien und Änderungen von Original-Definitionen aus INIZH.big:
  "Kopie <Art> <Original> <Neu>" ... "Ende" schreibt eine geänderte Kopie unter neuem Namen nach
  Data\\INI\\<Art>\\JudgementAbleitungen.ini (die Ordner werden nach der Original-Datei geladen).
  "Aendere <Art> <Name>" ... "Ende" ändert die Definition in ihrer Original-Datei; die ganze Datei
  kommt geändert in die .big und ersetzt dort das Original (-mod überschreibt gleichnamige Dateien).
  Befehle im Block: "Setze <Feld> = <Wert>" (Feld genau einmal), "Mal <Feld-Muster> <Faktor>"
  (erste Zahl nach dem =, mindestens ein Treffer), "Ersetze <Wort> <Neu>" (mindestens einmal),
  "Nach <Zeilen-Muster> <neue Zeile>" (neue Zeile mit gleicher Einrückung nach der einen Treffer-Zeile),
  "Entferne <ModuleTag>" (das ganze Modul bis zu seinem End gleicher Einrückung),
  "Anhaengen <Datei>" (Text der Datei aus Ableitungen/ vor das End der Definition, z. B. ein neues Modul).
  Mehrere Aendere-Blöcke derselben Definition (auch aus verschiedenen Dateien) wirken nacheinander, in der
  Reihenfolge der Dateinamen; Kopie liest immer das unveränderte Original.

- Audio/**.wav         -> Data\\Audio\\Sounds\\... (gleicher Unterordner, z. B. German\\ für die deutsche Fassung;
  das Spiel nimmt zuerst Sounds\\<Sprache>\\<Datei>, sonst Sounds\\<Datei>).
- Texte/*.txt          -> Data\\German\\generals.csf und Data\\English\\generals.csf: die Original-Texte aus
  GermanZH.big/EnglishZH.big mit zusätzlichen oder geänderten Labels ("<Label> = <Deutsch> | <Englisch>").
  Ersetzt per -mod die Text-Datei der jeweiligen Sprache.
- Modelle/MIRV_Silo_Complex.glb -> Art\\W3D\\JGMIRV*.w3d und Art\\Textures\\JGMirv*.tga (neues Atomsilo,
  scripts/models/mirv_silo.py; die alte Rakete kommt aus NBNMissle_A2.W3D in ZH_Generals\\W3D.big) und
  Data\\Audio\\Sounds\\jgsilo*.wav (Luken-Ton, scripts/models/mirv_sound.py).
- scripts/models/mercer/toene.py -> Data\\Audio\\Sounds\\jgschild*.wav, jgrail*.wav, jgkuppel*.wav (Töne von General Mercer).

- ui_stile.py          -> Art\\Textures\\JGStil<N>Basis.tga / JGStil<N>Akzent.tga und
  Data\\INI\\MappedImages\\HandCreated\\JudgementStile.ini: die sechs Stile der Steuerleiste (Options.ini UIStil).
- aod_menue.py         -> MainMenu.wnd und WindowTransitions.ini mit dem AOD-Knopf
- ui_menue.py          -> Window\\Menus\\JudgementOberflaeche.wnd (Seite „Oberfläche“), OptionsMenu.wnd mit dem Knopf
  dorthin, Art\\Textures\\JGFarbrad.tga (Farbrad).

- Bilder/*.png         -> Art\\Textures\\<Name>.tga und je ein Eintrag in Data\\INI\\MappedImages\\HandCreated\\JudgementBilder.ini:
  Knopfbilder 256x204 (5:4), unten auf 256x256 aufgefüllt, mit Verkleinerungsstufen (Status MIPMAPPED) (scripts/models/mercer/schild_icon.py).

Die Ausgabe hängt nur von den Eingaben ab (sortiert, CRLF), damit beide PCs dieselbe Datei bauen.
"""
import os
import re
import struct
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, '..', '..', 'scripts', 'renderer', 'terrainhd'))
sys.path.insert(0, HIER)
sys.path.insert(0, os.path.join(HIER, '..', '..', 'scripts', 'models'))
from biglist import entries  # noqa: E402

# Ordner ohne eigene INI-Dateien für Data\INI\<Ordner> (Ableitungen/*.ini sind Anhänge für "Anhaengen").
CHINA = ('china_luft', 'china_infanterie', 'china_panzer', 'china_forschung', 'china_superwaffen', 'china_bauten', 'china_napalm')

# Generäle, deren Modelle noch nicht im Paket sind: ohne Startgebäude bietet das Spiel sie nicht an und lost sie nicht aus
OHNE_MODELLE = ()
NEUE_GENERAELE = ('infanterie_wappen', 'schrottbaron', 'donner', 'genesis', *os.environ.get('JUDGEMENT_DAZU', '').split())         # JUDGEMENT_DAZU=<Modul>: unfertige Seiten nur im Probebau
NICHT_INI_ORDNER = ('Karten', 'FXList', 'Ableitungen', 'Modelle')


def lies_bytes_aus_big(big, name):
    for n, off, size in entries(big):
        if n.lower() == name.lower():
            with open(big, 'rb') as f:
                f.seek(off)
                return f.read(size)
    raise SystemExit(f'{name} nicht in {big}')


def modul_bereich(block, tag, wo):
    """(Anfang, Ende) des Moduls mit diesem ModuleTag: von seiner Zeile bis zum End mit gleicher Einrückung."""
    treffer = list(re.finditer(rf'^([ \t]*)\w+[ \t]*=[ \t]*\w+[ \t]+{re.escape(tag)}[ \t]*(?:;[^\n]*)?$', block, re.M))
    if len(treffer) != 1:
        raise SystemExit(f'{wo}: Modul {tag}: {len(treffer)} Treffer, erwartet einer')
    m = treffer[0]
    ende = re.compile(rf'^{m.group(1)}End[ \t]*(?:;[^\n]*)?$', re.M).search(block, m.end())
    if ende is None or re.search(r'ModuleTag_\w+', block[m.end():ende.start()]):
        raise SystemExit(f'{wo}: Modul {tag}: kein passendes End (Einrückung?)')
    return m.start(), ende.end() + (1 if block[ende.end():ende.end() + 1] == '\n' else 0)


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


ART_ORDNER = {'object': 'Object', 'weapon': 'Weapon', 'objectcreationlist': 'ObjectCreationList',
              'specialpower': 'SpecialPower', 'commandbutton': 'CommandButton', 'commandset': 'CommandSet',
              'fxlist': 'FXList', 'particlesystem': 'ParticleSystem', 'locomotor': 'Locomotor', 'armor': 'Armor'}


def finde_definition(ini_dateien, art, name):
    """(Dateiname, Anfang, Ende) der Definition 'art name' bis zum End in Spalte 0."""
    treffer = []
    for datei, text in ini_dateien.items():
        for m in re.finditer(rf'^{art}[ \t]+{re.escape(name)}[ \t]*(?:;[^\n]*)?\n.*?^End\b[^\n]*', text, re.S | re.M | re.I):
            treffer.append((datei, m.start(), m.end()))
    if len(treffer) != 1:
        raise SystemExit(f'{art} {name}: {len(treffer)} Definitionen im Original, erwartet genau eine')
    return treffer[0]


def wende_an(block, befehle, wo):
    for befehl in befehle:
        teile = befehl.split(None, 1)
        op, rest = teile[0], teile[1] if len(teile) > 1 else ''
        if op == 'Setze':
            feld, wert = [t.strip() for t in rest.split('=', 1)]
            block, anzahl = re.subn(rf'^([ \t]*){re.escape(feld)}([ \t]*)=[^\n]*$',
                                    lambda t: f'{t.group(1)}{feld}{t.group(2)}= {wert}', block, flags=re.M | re.I)
            if anzahl != 1:
                raise SystemExit(f'{wo}: Setze {feld}: {anzahl} Treffer, erwartet einer')
        elif op == 'Mal':
            muster, faktor = rest.split()
            faktor = float(faktor)

            def mal(t):
                wert = float(t.group(3)) * faktor
                text = f'{wert:.2f}'.rstrip('0').rstrip('.') if '.' in t.group(3) else str(int(round(wert)))
                return f'{t.group(1)}{t.group(2)}{text}'
            block, anzahl = re.subn(rf'^([ \t]*(?:{muster})[ \t]*=[ \t]*)()(-?\d+(?:\.\d*)?)', mal, block, flags=re.M | re.I)
            if anzahl == 0:
                raise SystemExit(f'{wo}: Mal {muster}: kein Treffer')
        elif op == 'Ersetze':
            alt, neu = rest.split()
            block, anzahl = re.subn(rf'(?<![A-Za-z0-9_]){re.escape(alt)}(?![A-Za-z0-9_])', neu, block)
            if anzahl == 0:
                raise SystemExit(f'{wo}: Ersetze {alt}: kein Treffer')
        elif op == 'Entferne':
            a, e = modul_bereich(block, rest.strip(), wo)
            block = block[:a] + block[e:]
        elif op == 'Anhaengen':
            zusatz = open(os.path.join(HIER, 'Ableitungen', rest.strip()), encoding='utf-8').read().replace('\r\n', '\n')
            zusatz = '\n'.join(z for z in zusatz.split('\n') if not z.startswith(';;')).strip('\n')
            ende = re.search(r'^End\b[^\n]*\Z', block, re.M)
            if ende is None:
                raise SystemExit(f'{wo}: Anhaengen: Definition endet nicht mit End in Spalte 0')
            block = block[:ende.start()].rstrip('\n') + '\n\n' + zusatz + '\n\n' + block[ende.start():]
        elif op == 'Nach':
            muster, zeile = rest.split(None, 1)
            m = list(re.finditer(rf'(?:{muster})[^\n]*\n', block, re.M | re.I))
            if len(m) != 1:
                raise SystemExit(f'{wo}: Nach {muster}: {len(m)} Treffer, erwartet einer')
            einzug = re.match(r'[ \t]*', block[m[0].start():]).group(0)
            block = block[:m[0].end()] + einzug + zeile.strip() + '\n' + block[m[0].end():]
        else:
            raise SystemExit(f'{wo}: unbekannter Befehl {op}')
    return block


def original_inis(spielordner):
    """Alle INIs aus INIZH.big: Name -> Text."""
    big = os.path.join(spielordner, 'INIZH.big')
    ini = {}
    with open(big, 'rb') as f:
        for n, off, size in entries(big):
            if n.lower().endswith('.ini') and n.lower().startswith('data\\ini\\'):
                f.seek(off)
                ini[n] = f.read(size).decode('latin-1').replace('\r\n', '\n')
    return ini


def ableitungen(spielordner, dateien):
    ordner = os.path.join(HIER, 'Ableitungen')
    if not os.path.isdir(ordner):
        return
    ini = original_inis(spielordner)
    kopien = {}
    geaendert = dict(ini)   # Aendere wirkt hier nacheinander; Kopie liest das Original (ini)
    for quelle in sorted(n for n in os.listdir(ordner) if n.lower().endswith('.txt')):
        auftrag, befehle = None, []
        for nr, zeile in enumerate(open(os.path.join(ordner, quelle), encoding='utf-8'), 1):
            zeile = zeile.split('#', 1)[0].strip()
            if not zeile:
                continue
            wo = f'{quelle}:{nr}'
            teile = zeile.split()
            if teile[0] in ('Kopie', 'Aendere'):
                assert auftrag is None, wo
                auftrag, befehle = (teile, wo), []
            elif teile[0] == 'Ende':
                (kopf, kwo) = auftrag
                art = kopf[1]
                quelle_ini = ini if kopf[0] == 'Kopie' else geaendert
                datei, a, e = finde_definition(quelle_ini, art, kopf[2])
                block = quelle_ini[datei][a:e]
                if kopf[0] == 'Kopie':
                    block = re.sub(rf'^{art}[ \t]+{re.escape(kopf[2])}', f'{art} {kopf[3]}', block, count=1, flags=re.I)
                    block = wende_an(block, befehle, kwo)
                    kopien.setdefault(ART_ORDNER[art.lower()], []).append(block)
                else:
                    geaendert[datei] = geaendert[datei][:a] + wende_an(block, befehle, kwo) + geaendert[datei][e:]
                auftrag = None
            else:
                assert auftrag is not None, wo
                befehle.append(zeile)
        assert auftrag is None, f'{quelle}: Block ohne Ende'
    for art_ordner, bloecke in kopien.items():
        dateien['Data\\INI\\' + art_ordner + '\\JudgementAbleitungen.ini'] = (
            '; Erzeugt von GameData/Judgement/judgement_big.py aus Ableitungen/*.txt und INIZH.big.\n\n'
            + '\n\n'.join(bloecke) + '\n')
    for datei in sorted(geaendert):
        if geaendert[datei] != ini[datei]:
            dateien[datei] = geaendert[datei]


def texte(spielordner, dateien):
    import csf
    ordner = os.path.join(HIER, 'Texte')
    if not os.path.isdir(ordner):
        return
    neu = {}
    for quelle in sorted(n for n in os.listdir(ordner) if n.lower().endswith('.txt')):
        for nr, zeile in enumerate(open(os.path.join(ordner, quelle), encoding='utf-8'), 1):
            if not zeile.strip() or zeile.lstrip().startswith('#'):
                continue
            label, rest = [t.strip() for t in zeile.split('=', 1)]
            de, en = [t.strip().replace('\\n', '\n') for t in rest.split('|')]
            if label in neu:
                raise SystemExit(f'{quelle}:{nr}: {label} doppelt')
            neu[label] = (de, en)
    for sprache, big, i in (('German', 'GermanZH.big', 0), ('English', 'EnglishZH.big', 1)):
        pfad = f'Data\\{sprache}\\generals.csf'
        b = os.path.join(spielordner, big)
        if not os.path.exists(b):
            # Eine englische Installation hat kein GermanZH.big (und umgekehrt): diese Sprache bleibt dann
            # ohne neue Texte. Achtung: die .big unterscheidet sich dann von der eines PCs mit beiden Sprachen.
            print(f'  Hinweis: {big} fehlt im Spielordner, keine {sprache}-Texte')
            continue
        with open(b, 'rb') as f:
            daten = [(off, size) for n, off, size in entries(b) if n.lower() == pfad.lower()]
            if len(daten) != 1:
                raise SystemExit(f'{pfad} nicht in {big}')
            f.seek(daten[0][0])
            kopf, labels = csf.lies(f.read(daten[0][1]))
        index = {name.lower(): k for k, (name, _) in enumerate(labels)}
        for label in sorted(neu):
            text = neu[label][i]
            if label.lower() in index:
                k = index[label.lower()]
                labels[k] = (labels[k][0], [(text, None)])
            else:
                labels.append((label, [(text, None)]))
        dateien[pfad] = csf.schreibe(kopf, labels)


def verstecke(dateien):
    """OHNE_MODELLE: Startgebäude entfernen, dann fehlt der General in jeder Auswahl und beim Losen"""
    for name in OHNE_MODELLE:
        n = 0
        for k, text in dateien.items():
            if isinstance(text, str) and f'PlayerTemplate {name}\n' in text:
                a = text.index(f'PlayerTemplate {name}\n')
                e = text.index('\nEnd', a)
                block, n = re.subn(r'^[ \t]*StartingBuilding[ \t]*=[^\n]*\n', '', text[a:e], flags=re.M)
                dateien[k] = text[:a] + block + text[e:]
                break
        if n != 1:
            raise SystemExit(f'{name}: Startgebäude {n} mal gefunden, erwartet einmal')


def karten(dateien, lies, spielordner):
    """Karten/<Name>/<Name>.map, .tga und .ini (Eintrag für die Kartenliste, vom Kartenskript geschrieben); map.ini nach Bedarf"""
    ordner = os.path.join(HIER, 'Karten')
    liste = lies(os.path.join(spielordner, 'MapsZH.big'), 'Maps\\MapCache.ini').replace('\r\n', '\n')
    for name in sorted(os.listdir(ordner)):
        for art in ('map', 'tga'):
            with open(os.path.join(ordner, name, f'{name}.{art}'), 'rb') as f:
                dateien[f'Maps\\{name}\\{name}.{art}'] = f.read()
        if os.path.isfile(os.path.join(ordner, name, 'map.ini')):
            with open(os.path.join(ordner, name, 'map.ini'), 'rb') as f:
                dateien[f'Maps\\{name}\\map.ini'] = f.read()
        with open(os.path.join(ordner, name, name + '.ini'), encoding='latin-1') as f:
            liste += '\n' + f.read()
    dateien['Maps\\MapCache.ini'] = liste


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

    dateien['Window\\Menus\\LanGameOptionsMenu.wnd'] = lan_menue_mit_geschwindigkeit(spielordner)
    ableitungen(spielordner, dateien)
    texte(spielordner, dateien)
    audio = os.path.join(HIER, 'Audio')
    for wurzel, _, namen in os.walk(audio):
        for n in namen:
            if n.lower().endswith('.wav'):
                rel = os.path.relpath(os.path.join(wurzel, n), audio).replace('/', '\\')
                dateien['Data\\Audio\\Sounds\\' + rel] = open(os.path.join(wurzel, n), 'rb').read()

    import pngtga
    bilder, eintraege = os.path.join(HIER, 'Bilder'), ['; Erzeugt von GameData/Judgement/judgement_big.py aus Bilder/*.png.\n']
    for n in sorted(os.listdir(bilder)):
        if n.lower().endswith('.png'):
            name = n[:-4]
            dateien[f'Art\\Textures\\{name}.tga'] = pngtga.knopfbild(os.path.join(bilder, n))
            eintraege.append(f'\nMappedImage {name}\n  Texture = {name}.tga\n  TextureWidth = 256\n  TextureHeight = 256\n'
                             '  Coords = Left:0 Top:0 Right:256 Bottom:204\n  Status = MIPMAPPED\nEnd\n')
    dateien['Data\\INI\\MappedImages\\HandCreated\\JudgementBilder.ini'] = ''.join(eintraege)

    import mirv_silo
    import mirv_sound
    alte_rakete = lies_bytes_aus_big(os.path.join(spielordner, 'ZH_Generals', 'W3D.big'), 'Art\\W3D\\NBNMissle_A2.W3D')
    dateien.update(mirv_silo.build_files(os.path.join(HIER, 'Modelle', 'MIRV_Silo_Complex.glb'), alte_rakete))
    dateien.update(mirv_sound.build_files())
    from mercer import toene
    dateien.update(toene.build_files())
    import ui_stile
    dateien.update(ui_stile.build_files())
    import ui_menue
    dateien.update(ui_menue.build_files(lies_aus_big, spielordner))
    import gla_luft
    import gla_luft_ki
    ini = original_inis(spielordner)
    import aod_menue
    dateien.update(aod_menue.build_files(lies_aus_big, spielordner, ini))
    dateien.update(gla_luft.build_files(ini))
    import gla_infanterie
    dateien.update(gla_infanterie.build_files(ini, dateien))
    import gla_panzer
    dateien.update(gla_panzer.build_files(ini))
    import gla_forschung
    dateien.update(gla_forschung.build_files(ini, dateien))
    import gla_bauten
    dateien.update(gla_bauten.build_files(ini, dateien))
    # China: Luftwaffe, Infanterie, Panzer, Gebäude und Forschung, alles eigen und unabhängig von der GLA
    import importlib
    for teil in CHINA:
        dateien.update(importlib.import_module(teil).build_files(ini, dateien))
    import china_forschung
    import china_ki
    import mercer_general
    dateien.update(mercer_general.build_files(ini, dateien))
    import mercer_forschung
    dateien.update(mercer_forschung.build_files(ini, dateien))
    import superwaffen_general
    dateien.update(superwaffen_general.build_files(ini, dateien))
    # Schrottbaron (GLA) sowie Donner und Blitz (China): ganz neue Generäle
    for general in NEUE_GENERAELE:
        dateien.update(importlib.import_module(general).build_files(ini, dateien))
    verstecke(dateien)
    import mercer_ki
    karten(dateien, lies_aus_big, spielordner)
    ai = 'Data\\INI\\Default\\AIData.ini'
    ai = next(n for n in ini if n.lower() == ai.lower())
    dateien[ai] = mercer_forschung.ki(mercer_ki.aidata(china_ki.aidata(china_forschung.ki(gla_forschung.ki(gla_luft_ki.aidata(dateien.get(ai, ini[ai])))))))
    with open(os.path.join(spielordner, 'Data', 'Scripts', 'SkirmishScripts.scb'), 'rb') as f:
        skripte = mercer_ki.skripte(china_ki.skripte(gla_luft_ki.skripte(f.read())))
    if 'genesis' in NEUE_GENERAELE:
        import genesis_ki
        dateien[ai] = genesis_ki.aidata(dateien[ai])
        skripte = genesis_ki.skripte(skripte)
    dateien['Data\\Scripts\\JudgementSkirmishScripts.scb'] = skripte
    import bauleiste
    dateien.update(bauleiste.build_files(ini, dateien, lies_aus_big, os.path.join(spielordner, 'WindowZH.big')))

    namen = sorted(dateien, key=str.lower)
    daten = [dateien[k] if isinstance(dateien[k], bytes) else dateien[k].replace('\n', '\r\n').encode('latin-1') for k in namen]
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
