"""Die sechs Stile der Steuerleiste (Ingame-UI, Judgement 2026-12-18).

  python -I ui_stile.py <Ordner>     schreibt Vorschaubilder (PNG) mit einer Beispielfarbe

build_files() liefert für judgement_big.py:
- Art\\Textures\\JGStil<N>Basis.tga  : die Leiste ohne Spielerfarbe (RLE-TGA, 2048x512, Inhalt 1600x384)
- Art\\Textures\\JGStil<N>Akzent.tga : Linien und Flächen in Weiß/Grau, das Spiel zeichnet sie in der
  gewählten Farbe eingefärbt darüber (Display::drawImage mit Farbe = Multiplikation)
- Data\\INI\\MappedImages\\HandCreated\\JudgementStile.ini : MappedImage JGStil<N>Basis / JGStil<N>Akzent

Die Leiste deckt wie das Original den Bereich x 0-800, y 408-600 einer 800x600-Fläche ab
(ControlBarScheme America8x6, ImagePart Position X:0 Y:408 Size X:800 Y:191). Die Felder liegen unter
den Fenstern aus ControlBar.wnd: Minimap (LeftHUD 7,443-174,595), Knopffeld (CommandWindow 189,492-606,592),
Porträt (RightHUD 621,483-762,592), Erfahrung (766,484-787,591), Geld (MoneyDisplay 360,437-439,456),
Strom (PowerBar 260,470-538,476), Minimieren (MinMax 646,432-718,463), General (719,432-799,463),
Schnellangriff (UAttack 140,412-175,430); die letzten Lagen setzt das Schema, mit einem Stil immer die von America8x6. Alles ist eigene Zeichnung, nichts aus den EA-Bildern.

Stile (Nummer = Options.ini UIStil): 1 Kommandozentrale, 2 Nachtsicht, 3 Arktis, 4 Carbon,
5 Röhrenmonitor, 6 Hologramm.
"""
import os
import struct
import sys
import zlib

import numpy as np

S = 2                     # Auflösung: 2 Pixel je Punkt der 800x600-Fläche
B, H = 800, 192           # Leiste in Punkten (y 408-600)
TW, TH = 2048, 512        # Texturgröße
OBEN = 408

NAMEN = {1: 'Kommandozentrale', 2: 'Nachtsicht', 3: 'Arktis', 4: 'Carbon', 5: 'Roehrenmonitor', 6: 'Hologramm'}

# Rahmen der Leiste (x1, y1, x2, y2 in 800x600-Punkten)
TEILE = [
    (0, 408, 182, 600),     # links: Minimap, Schnellangriff
    (180, 462, 800, 600),   # unten: Knöpfe und Porträt
    (322, 428, 478, 466),   # Geld-Reiter oben in der Mitte
    (636, 424, 800, 464),   # rechts oben: Minimieren, General
]
# Vertiefte Felder, auf denen die Fenster liegen. Fenster aus ControlBar.wnd (gleich für alle Fraktionen)
# und die Lagen aus ControlBarScheme America8x6, die das Spiel mit einem Stil für alle Fraktionen nimmt
# (ControlBarScheme::applyUIStyleLayout).
FELDER = [
    (6, 441, 176, 597),     # Minimap (LeftHUD)
    (181, 486, 610, 595),   # Knopffeld (CommandWindow) mit Optionen, Arbeiter, Leuchtfeuer, Chat (x 184-220)
    (617, 481, 764, 595),   # Porträt / Auswahl (RightHUD)
    (766, 481, 790, 595),   # Erfahrungsleiste (GeneralsExp)
    (356, 435, 443, 460),   # Geld (Money 360,438-439,457)
    (257, 467, 541, 479),   # Strom (PowerBar 260,470-538,476)
    (643, 429, 717, 466),   # Minimieren (MinMax 646,432-718,463)
    (720, 429, 797, 466),   # General (General 719,432-799,463)
    (137, 410, 178, 433),   # Schnellangriff (UAttack 140,412-175,430)
]


def _gitter():
    y, x = np.mgrid[0:H * S, 0:B * S].astype(np.float32)
    return (x + 0.5) / S, (y + 0.5) / S + OBEN


X, Y = _gitter()


def kasten(r, ecke=0.0, rund=0.0):
    """Abstand (Punkte, negativ = innen) zu einem Rechteck mit abgeschrägten oder runden Ecken."""
    x1, y1, x2, y2 = r
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    hx, hy = (x2 - x1) / 2, (y2 - y1) / 2
    qx, qy = np.abs(X - cx) - hx, np.abs(Y - cy) - hy
    if rund > 0:
        qx += rund; qy += rund
        d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - rund
    else:
        d = np.maximum(qx, qy)
    if ecke > 0:
        d = np.maximum(d, (qx + qy + ecke) / np.sqrt(2))
    return d


def vereinigung(rs, ecke=0.0, rund=0.0):
    d = None
    for r in rs:
        k = kasten(r, ecke, rund)
        d = k if d is None else np.minimum(d, k)
    return d


def deck(d, breite=0.0):
    """Deckung 0..1 einer Fläche d<0 (breite=0) oder einer Linie der Breite breite um d=0, kantenglatt."""
    px = 1.0 / S
    if breite <= 0:
        return np.clip(0.5 - d / px, 0, 1)
    return np.clip(0.5 - (np.abs(d) - breite / 2) / px, 0, 1)


def ueber(unten, farbe, a):
    """Farbe (RGB 0..1 oder Bild) mit Deckung a über ein RGBA-Bild (vormultipliziert intern)."""
    farbe = np.broadcast_to(np.asarray(farbe, np.float32), unten[..., :3].shape)
    a = a[..., None]
    rgb = farbe * a + unten[..., :3] * unten[..., 3:] * (1 - a)
    al = a + unten[..., 3:] * (1 - a)
    out = np.zeros_like(unten)
    out[..., 3:] = al
    out[..., :3] = np.where(al > 0, rgb / np.maximum(al, 1e-6), 0)
    return out


def leer():
    return np.zeros((H * S, B * S, 4), np.float32)


def hex3(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def stil(n):
    """(Basis, Akzent) als RGBA 0..1, Größe (H*S, B*S)."""
    basis, akz = leer(), leer()
    weiss = np.ones(3, np.float32)
    if n == 1:      # Kommandozentrale
        rand = vereinigung(TEILE, ecke=9)
        feld = vereinigung(FELDER, ecke=5)
        punkte = (((X * S).astype(int) % 16 < 2) & ((Y * S).astype(int) % 16 < 2)).astype(np.float32)
        grund = hex3('#10161f') + punkte[..., None] * 0.06
        basis = ueber(basis, grund, deck(rand))
        basis = ueber(basis, hex3('#05080c'), deck(feld))
        basis = ueber(basis, hex3('#2a3646'), deck(feld - 1.2, 1.0) * deck(rand))   # heller Innenrand
        akz = ueber(akz, weiss, deck(rand + 1.0, 1.5))
        akz = ueber(akz, weiss * 0.75, deck(feld + 0.5, 1.0))
    elif n == 2:    # Nachtsicht
        rand = vereinigung(TEILE)
        feld = vereinigung(FELDER)
        basis = ueber(basis, hex3('#030503'), deck(rand))
        basis = ueber(basis, hex3('#000000'), deck(feld))
        akz = ueber(akz, weiss, deck(rand) * 0.10 * (1 - deck(feld)))
        akz = ueber(akz, weiss * 0.55, deck(rand + 0.5, 1.0))
        akz = ueber(akz, weiss * 0.45, deck(feld + 0.5, 1.0))
        for r in FELDER:   # Fadenkreuz-Ecken
            x1, y1, x2, y2 = r
            l = min(8.0, (x2 - x1) / 3, (y2 - y1) / 3)
            for cx, cy, sx, sy in ((x1, y1, 1, 1), (x2, y1, -1, 1), (x1, y2, 1, -1), (x2, y2, -1, -1)):
                h = kasten((min(cx, cx + sx * l), cy - 1.0 if sy > 0 else cy - 1.0, max(cx, cx + sx * l), cy + 1.0))
                v = kasten((cx - 1.0, min(cy, cy + sy * l), cx + 1.0, max(cy, cy + sy * l)))
                akz = ueber(akz, weiss, deck(np.minimum(h, v)))
    elif n == 3:    # Arktis
        rand = vereinigung(TEILE, rund=6)
        feld = vereinigung(FELDER, rund=4)
        verlauf = (1 - (Y - OBEN) / H)[..., None] * 0.04
        basis = ueber(basis, hex3('#e9eef2') + verlauf, deck(rand))
        basis = ueber(basis, hex3('#c9d4dc'), deck(feld))
        basis = ueber(basis, hex3('#ffffff'), deck(rand + 1.5, 1.0) * 0.8)      # Glanzkante innen
        basis = ueber(basis, hex3('#9fb0bd'), deck(feld + 0.5, 1.0))
        akz = ueber(akz, weiss, deck(rand + 0.5, 2.0))
    elif n == 4:    # Carbon
        rand = vereinigung(TEILE, rund=2)
        feld = vereinigung(FELDER, rund=1)
        u = ((X + Y) * S).astype(int) % 12
        v = ((X - Y) * S).astype(int) % 12
        koeper = np.where(((u < 6) ^ (v < 6))[..., None], hex3('#171717'), hex3('#0a0a0a')).astype(np.float32)
        basis = ueber(basis, koeper, deck(rand))
        basis = ueber(basis, hex3('#000000'), deck(feld))
        basis = ueber(basis, hex3('#2c2c2c'), deck(rand + 0.5, 1.0))
        basis = ueber(basis, hex3('#242424'), deck(feld + 0.5, 1.0))
        # Akzentstreifen entlang der Oberkante: Rand-Linie, nur wo darüber nichts mehr ist
        oberkante = np.zeros_like(X)
        for r in TEILE:
            x1, y1, x2, y2 = r
            oberkante = np.maximum(oberkante, deck(kasten((x1 + 2, y1, x2 - 2, y1 + 3.0))))
        akz = ueber(akz, weiss, oberkante * deck(rand))
    elif n == 5:    # Röhrenmonitor
        rand = vereinigung(TEILE)
        feld = vereinigung(FELDER)
        zeilen = (((Y * S).astype(int) % 6) < 2).astype(np.float32)
        basis = ueber(basis, hex3('#020402'), deck(rand))
        basis = ueber(basis, hex3('#000000'), deck(feld))
        akz = ueber(akz, weiss, zeilen * 0.07 * deck(rand))
        akz = ueber(akz, weiss, deck(rand + 0.5, 1.0))
        akz = ueber(akz, weiss, deck(feld + 0.5, 1.0))
    elif n == 6:    # Hologramm: keine feste Leiste, nur die Felder schweben
        feld = vereinigung(FELDER, rund=3)
        basis = ueber(basis, hex3('#000000'), deck(feld) * 0.30)
        akz = ueber(akz, weiss, deck(feld) * 0.10)
        schein = np.clip(1 - np.abs(feld) / 4.0, 0, 1) ** 2 * 0.35
        akz = ueber(akz, weiss, schein)
        akz = ueber(akz, weiss, deck(feld + 0.5, 1.0))
    else:
        raise ValueError(n)
    return basis, akz


def tga_rle(rgba):
    """32-Bit-TGA, lauflängenkodiert (Typ 10), oben-links-Ursprung, Größe TW x TH."""
    h, w, _ = rgba.shape
    voll = np.zeros((TH, TW, 4), np.uint8)
    voll[:h, :w] = rgba
    bgra = voll[..., [2, 1, 0, 3]]
    kopf = struct.pack('<BBBHHBHHHHBB', 0, 0, 10, 0, 0, 0, 0, 0, TW, TH, 32, 0x28)
    aus = bytearray(kopf)
    for zeile in bgra:
        px = [bytes(p) for p in zeile]
        i = 0
        while i < len(px):
            j = i + 1
            while j < len(px) and j - i < 128 and px[j] == px[i]:
                j += 1
            if j - i > 1:
                aus.append(0x80 | (j - i - 1)); aus += px[i]; i = j
                continue
            j = i + 1
            while j < len(px) and j - i < 128 and (j + 1 >= len(px) or px[j] != px[j + 1]):
                j += 1
            aus.append(j - i - 1)
            for p in px[i:j]:
                aus += p
            i = j
    return bytes(aus)


def nach8(bild):
    """RGBA 0..1 -> uint8; vollständig durchsichtige Pixel schwarz (gleichmäßige Ausgabe, gute RLE)."""
    b = np.clip(np.rint(bild * 255), 0, 255).astype(np.uint8)
    b[b[..., 3] == 0] = 0
    return b


def build_files():
    dateien = {}
    ini = ['; Erzeugt von GameData/Judgement/ui_stile.py: die sechs Stile der Steuerleiste.\n']
    for n in sorted(NAMEN):
        basis, akz = stil(n)
        for teil, bild in (('Basis', basis), ('Akzent', akz)):
            name = f'JGStil{n}{teil}'
            dateien[f'Art\\Textures\\{name}.tga'] = tga_rle(nach8(bild))
            ini.append(f'\nMappedImage {name}\n  Texture = {name}.tga\n  TextureWidth = {TW}\n'
                       f'  TextureHeight = {TH}\n  Coords = Left:0 Top:0 Right:{B * S} Bottom:{H * S}\n  Status = NONE\nEnd\n')
    dateien['Data\\INI\\MappedImages\\HandCreated\\JudgementStile.ini'] = ''.join(ini)
    return dateien


def png(pfad, rgb):
    h, w, c = rgb.shape
    roh = b''.join(b'\0' + rgb[y].tobytes() for y in range(h))
    ch = lambda t, x: struct.pack('>I', len(x)) + t + x + struct.pack('>I', zlib.crc32(t + x) & 0xffffffff)
    open(pfad, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2 if c == 3 else 6, 0, 0, 0))
                           + ch(b'IDAT', zlib.compress(roh, 6)) + ch(b'IEND', b''))


def vorschau(ordner, farbe='#e0a030'):
    """Alle sechs Stile übereinander auf einem Gelände-Grün, mit Beispielfarbe eingefärbt."""
    os.makedirs(ordner, exist_ok=True)
    f = hex3(farbe)
    reihen = []
    for n in sorted(NAMEN):
        basis, akz = stil(n)
        grund = np.ones((H * S, B * S, 4), np.float32)
        grund[..., :3] = hex3('#56733f')
        y = (np.arange(H * S) % 40 < 20)[:, None, None]
        grund[..., :3] = np.where(y, grund[..., :3], hex3('#4d6a37'))
        bild = ueber(grund, basis[..., :3], basis[..., 3])
        bild = ueber(bild, akz[..., :3] * f, akz[..., 3])
        reihen.append(bild[..., :3])
        reihen.append(np.ones((8, B * S, 3), np.float32))
    alles = np.concatenate(reihen)
    png(os.path.join(ordner, 'stile.png'), np.clip(np.rint(alles * 255), 0, 255).astype(np.uint8))


if __name__ == '__main__':
    vorschau(sys.argv[1], *(sys.argv[2:3]))
