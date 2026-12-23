"""Gemeinsames für alle China-Teile: Generäle, Namen und Helfer zum Lesen und Ändern der Original-INIs.

Vorgabe des Nutzers: nichts von der GLA. Einheiten entstehen aus chinesischen Einheiten des Originals oder ganz neu,
Waffen, Knöpfe, Aufrüstungen, Forschung und Texte sind eigene.
"""
import re

#  Vorsilbe -> (Side, Datei der Gebäude und Einheiten, Fassung der Modelle, Spieler in den Skripten)
GENERAELE = {'': ('China', 'C', 'SkirmishChina'), 'Tank_': ('ChinaTankGeneral', 'P', 'SkirmishChinaTankGeneral'),
             'Infa_': ('ChinaInfantryGeneral', 'I', 'SkirmishChinaInfantryGeneral'), 'Nuke_': ('ChinaNukeGeneral', 'N', 'SkirmishChinaNukeGeneral')}
ALLE = 'ALLIES ENEMIES NEUTRALS'
P = 'Data\\INI\\'


def fehler(text):
    raise SystemExit('China: ' + text)


def ohne_kommentar(t):
    return re.sub(r'[ \t]*;[^\n]*', '', t)


def original(ini, art, name):
    """Ein Block (Object, Weapon, CommandSet ...) des Originals, ohne Kommentare."""
    for text in ini.values():
        m = re.search(rf'^{art}[ \t]+{re.escape(name)}[ \t]*(?:;[^\n]*)?\n.*?^End\b', text, re.S | re.M | re.I)
        if m:
            return ohne_kommentar(m.group(0)) + '\n'
    fehler(f'{art} {name} fehlt im Original')


def ersetze(text, muster, neu, mindestens=1, hoechstens=0):
    text, n = re.subn(muster, neu, text, count=hoechstens, flags=re.M)
    return text if n >= mindestens else fehler(f'{muster} nicht gefunden in {text[:60]!r}')


def feld(text, name, wert, mindestens=1):
    """Setzt den Wert eines Feldes (alle Vorkommen)."""
    return ersetze(text, rf'^(\s*{name}\s*=\s*)[^\n]*', lambda m: m[1] + str(wert), mindestens)


def modul(text, muster):
    """Alle Behavior-/ClientUpdate-Module der Ebene des Objekts, deren Text zum Muster passt."""
    return [m for m in re.findall(r'^  (?:Behavior|ClientUpdate)\b.*?^  End[ \t]*\n', text, re.S | re.M) if re.search(muster, m)]


def ohne_modul(text, muster):
    return re.sub(r'^  (?:Behavior|ClientUpdate)\b.*?^  End[ \t]*\n', lambda m: '' if re.search(muster, m[0]) else m[0], text, flags=re.S | re.M)


def block(art, name, **felder):
    return f'{art} {name}\n' + ''.join(f'  {k} = {w}\n' for k, w in felder.items()) + 'End\n\n'


def waffe(name, **felder):
    return block('Weapon', name, **felder)


def lies(name, *quellen):
    """(Pfad, Text) der jüngsten Fassung einer Datei; quellen: zuerst die neueste."""
    for q in quellen:
        for n in q:
            if n.lower() == (P + name).lower():
                return n, q[n]
    fehler(f'{name} fehlt')


def leiste(text, name, knoepfe):
    """Setzt {Platz: Knopf} in einen CommandSet ein; belegte Plätze sind ein Fehler."""
    def neu(m):
        s = m[0]
        belegt = {int(x) for x in re.findall(r'^\s*(\d+)\s*=', s, re.M)}
        if belegt & set(knoepfe):
            fehler(f'{name}: Platz {sorted(belegt & set(knoepfe))} ist belegt')
        return re.sub(r'^(End|END)\b', ''.join(f'  {i} = {b}\n' for i, b in knoepfe.items()) + r'\1', s, flags=re.M)
    text, n = re.subn(rf'^CommandSet[ \t]+{name}[ \t]*(?:;[^\n]*)?\n.*?^(?:End|END)\b', neu, text, count=1, flags=re.S | re.M | re.I)
    return text if n == 1 else fehler(f'CommandSet {name} nicht gefunden')


def bild(name, textur, x, y, b, h, tb, th):
    return (f'MappedImage {name}\n  Texture = {textur}\n  TextureWidth = {tb}\n  TextureHeight = {th}\n  Coords = Left:{x} Top:{y} Right:{x + b} Bottom:{y + h}\n'
            '  Status = NONE\nEnd\n\n')
