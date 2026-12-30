"""Neues Wappen für Chinas Infanterie-General (Drache um das Zeichen für Soldat), Bild aus scripts/models/wappen_generaele.py,
dazu die drei Münzen auf der Weltkarte im Herausforderungs-Menü (scripts/models/infanterie_muenzen.py)."""
import os
import re

import pngtga
from general_bau import HIER, General, fehler, felder

# Das Menü macht jede Münze so groß wie ihr Bild (40 Punkte wie im Original), das große Wappen läge über der Karte.
# Die Textur ist vierfach so fein, wie TextureWidth sagt.
MUENZEN = (('MedallionRegular', 'JGInfanterieMuenzeSilber', 1), ('MedallionHilite', 'JGInfanterieMuenzeBlau', 43),
           ('MedallionSelect', 'JGInfanterieMuenzeOrange', 85))


def build_files(ini, dateien):
    tga, eintrag = General('JudgementInfanterie', 'ChinaInfantryGeneral', 'ChinaInfantryGeneral', 'JI', {}, 'JGInfanterieWappen').wappenbild()
    n = next(k for k in ini if k.lower() == 'data\\ini\\playertemplate.ini')
    text = dateien.get(n, ini[n])
    roh = isinstance(text, bytes)
    text = text.decode('latin-1') if roh else text
    m = re.search(r'^PlayerTemplate[ \t]+FactionChinaInfantryGeneral\b.*?^End', text, re.M | re.S)
    block = m[0]
    with open(os.path.join(HIER, 'Wappen', 'JGInfanterieMuenzen.png'), 'rb') as d:
        b, h, zeilen = pngtga.read_png(d.read())
    if (b, h) != (512, 256):
        fehler('JGInfanterieMuenzen.png ist nicht 512x256')
    for _, bild, links in MUENZEN:
        eintrag += '\n' + felder('MappedImage', bild, Texture='JGInfanterieMuenzen.tga', TextureWidth=128, TextureHeight=64,
                                 Coords=f'Left:{links} Top:1 Right:{links + 40} Bottom:41', Status='MIPMAPPED')
    for f, bild in (('GeneralImage', 'JGInfanterieWappen'), *((f, bild) for f, bild, _ in MUENZEN)):
        block, k = re.subn(rf'(?m)^(\s*{f}\s*=\s*)[^\s;]+', rf'\g<1>{bild}', block)
        if k != 1:
            fehler(f'{f}: {k}')
    text = text[:m.start()] + block + text[m.end():]
    return {n: text.encode('latin-1') if roh else text, 'Art\\Textures\\JGInfanterieWappen.tga': tga,
            'Art\\Textures\\JGInfanterieMuenzen.tga': pngtga.tga(b, h, zeilen, alpha=True),
            'Data\\INI\\MappedImages\\HandCreated\\JudgementInfanterieWappen.ini': '; Erzeugt von GameData/Judgement/infanterie_wappen.py. Hier nichts ändern.\n\n' + eintrag}
