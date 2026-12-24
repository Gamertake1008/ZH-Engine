"""Neues Wappen für Chinas Infanterie-General (Drache um das Zeichen für Soldat), Bild aus scripts/models/wappen_generaele.py."""
import re

from general_bau import General, fehler

FELDER = ('GeneralImage', 'MedallionRegular', 'MedallionHilite', 'MedallionSelect')


def build_files(ini, dateien):
    tga, eintrag = General('JudgementInfanterie', 'ChinaInfantryGeneral', 'ChinaInfantryGeneral', 'JI', {}, 'JGInfanterieWappen').wappenbild()
    n = next(k for k in ini if k.lower() == 'data\\ini\\playertemplate.ini')
    text = dateien.get(n, ini[n])
    roh = isinstance(text, bytes)
    text = text.decode('latin-1') if roh else text
    m = re.search(r'^PlayerTemplate[ \t]+FactionChinaInfantryGeneral\b.*?^End', text, re.M | re.S)
    block = m[0]
    for f in FELDER:
        block, k = re.subn(rf'(?m)^(\s*{f}\s*=\s*)[^\s;]+', r'\g<1>JGInfanterieWappen', block)
        if k != 1:
            fehler(f'{f}: {k}')
    text = text[:m.start()] + block + text[m.end():]
    return {n: text.encode('latin-1') if roh else text, 'Art\\Textures\\JGInfanterieWappen.tga': tga,
            'Data\\INI\\MappedImages\\HandCreated\\JudgementInfanterieWappen.ini': '; Erzeugt von GameData/Judgement/infanterie_wappen.py. Hier nichts ändern.\n\n' + eintrag}
