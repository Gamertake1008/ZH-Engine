"""Die sechs Stile der Steuerleiste (Ingame-UI, Judgement 2026-12-18).

  python -I ui_stile.py <Ordner>     schreibt Vorschaubilder (PNG) mit einer Beispielfarbe

build_files() liefert für judgement_big.py:
- Art\\Textures\\JGStil<N>Basis.tga  : die Leiste ohne Spielerfarbe (RLE-TGA, 2048x512, Inhalt 1600x384)
- Art\\Textures\\JGStil<N>Akzent.tga : Linien und Flächen in Weiß/Grau, das Spiel zeichnet sie in der
  gewählten Farbe eingefärbt darüber (Display::drawImage mit Farbe = Multiplikation)
- Data\\INI\\MappedImages\\HandCreated\\JudgementStile.ini : MappedImage JGStil<N>Basis / JGStil<N>Akzent und die
  kleinen Knöpfe der Leiste (KNOEPFE) im freien Streifen darunter: JGStil<N>K<Knopf><Zustand> aus der Basis-Textur
  (Körper und Symbol je Zustand), JGStil<N>K<Knopf>Rand aus der Akzent-Textur (das Spiel legt ihn in der gewählten
  Farbe über den Knopf, GadgetButtonSetOverlayColor). ControlBarScheme.cpp setzt sie statt der EA-Bilder ein.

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
# (ControlBarScheme::applyUIStyleLayout). Die Minimap (LeftHUD 7,443-174,595) hat kein festes Feld: sie hat die
# Form der Karte, W3DRadar::draw zeichnet ihren Rahmen um die Karte (keine schwarzen Balken).
FELDER = [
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
    # ganze Textur: unter der Leiste (y 600-664) liegen die kleinen Knöpfe (KNOEPFE)
    y, x = np.mgrid[0:TH, 0:TW].astype(np.float32)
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
    return np.zeros((TH, TW, 4), np.float32)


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
    return knoepfe(n, basis, akz)


# Kleine Knöpfe der Leiste: Name, Größe in Punkten (wie ControlBarScheme America8x6), Zustände, Symbol.
# Zustände: Ein, Hell (Maus darüber), Gedrueckt, Aus (gesperrt); Minimieren hat Auf*/Ab* (ToggleButtonUp/Down
# In/On/Pushed), die Angriffsanzeige WinUAttack nur Ein und Hell (sie blinkt).
KNOEPFE = [
    # name, breite, höhe, zustände, symbol, zeile
    ('Optionen', 36, 24, ('Ein', 'Hell', 'Gedrueckt', 'Aus'), 'menue', 0),
    ('Arbeiter', 36, 24, ('Ein', 'Hell', 'Gedrueckt', 'Aus'), 'arbeiter', 0),
    ('Chat', 36, 24, ('Ein', 'Hell', 'Gedrueckt', 'Aus'), 'chat', 0),
    ('Signal', 36, 21, ('Ein', 'Hell', 'Gedrueckt', 'Aus'), 'signal', 0),
    ('Angriff', 35, 18, ('Ein', 'Hell'), 'warnung', 0),
    ('General', 80, 31, ('Ein', 'Hell', 'Gedrueckt', 'Aus'), 'stern', 1),
    ('Minimieren', 72, 31, ('AufEin', 'AufHell', 'AufGedrueckt', 'AbEin', 'AbHell', 'AbGedrueckt'), 'pfeil', 1),
]
KNOPF_Y = (602, 630)        # Oberkante der beiden Zeilen (Punkte; die Leiste endet bei 600)

# Erfahrungsleiste (ControlBar.wnd ExpBarForeground 766,484-787,591): Rahmen mit Stern, rechts neben der Leiste
# in der Textur (x ab 802 Punkten). Innen (GeneralsExp 769,503-782,590) bleibt frei: dort zeichnet
# W3DCommandBarGenExpDraw die Füllung in der Spielerfarbe und darüber das Rand-Bild.
ERFAHRUNG = (802, 410, 823, 517)
ERFAHRUNG_INNEN = (3, 19, 16, 106)      # relativ zur linken oberen Ecke


def knopf_lagen():
    """{(knopf, zustand): (x1, y1, x2, y2)} in Punkten."""
    lagen, x = {}, [2, 2]
    for name, w, h, zustaende, _, zeile in KNOEPFE:
        for z in zustaende:
            lagen[(name, z)] = (x[zeile], KNOPF_Y[zeile], x[zeile] + w, KNOPF_Y[zeile] + h)
            x[zeile] += w + 2
    assert max(x) * S <= TW and (KNOPF_Y[1] + 31 - OBEN) * S <= TH
    return lagen


def vieleck(punkte):
    """Abstand zu einem konvexen Vieleck (Punkte im Uhrzeigersinn auf dem Bildschirm)."""
    d = None
    n = len(punkte)
    for i in range(n):
        (ax, ay), (bx, by) = punkte[i], punkte[(i + 1) % n]
        nx, ny = by - ay, -(bx - ax)
        l = np.hypot(nx, ny)
        e = ((X - ax) * nx + (Y - ay) * ny) / l
        d = e if d is None else np.maximum(d, e)
    return d


def kreis(cx, cy, r):
    return np.hypot(X - cx, Y - cy) - r


def symbol(art, r, unten=False):
    """Abstand zum Symbol mitten im Rechteck r (Punkte)."""
    x1, y1, x2, y2 = r
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    g = min(x2 - x1, y2 - y1) * 0.36          # halbe Symbolgröße
    if art == 'menue':
        return vereinigung([(cx - g * 1.2, cy + k * g * 0.62 - g * 0.13, cx + g * 1.2, cy + k * g * 0.62 + g * 0.13)
                            for k in (-1, 0, 1)], rund=g * 0.1)
    if art == 'arbeiter':
        kopf = kreis(cx, cy - g * 0.45, g * 0.42)
        helm = np.maximum(kreis(cx, cy - g * 0.55, g * 0.55), Y - (cy - g * 0.55))
        koerper = kasten((cx - g * 0.8, cy + g * 0.15, cx + g * 0.8, cy + g * 1.0), rund=g * 0.35)
        return np.minimum(np.minimum(kopf, helm), koerper)
    if art == 'chat':
        blase = kasten((cx - g * 1.25, cy - g * 0.85, cx + g * 1.25, cy + g * 0.45), rund=g * 0.4)
        spitze = vieleck([(cx - g * 0.7, cy + g * 0.3), (cx - g * 0.1, cy + g * 0.3), (cx - g * 0.85, cy + g * 1.0)])
        return np.minimum(blase, spitze)
    if art == 'signal':
        kopf = kreis(cx, cy - g * 0.35, g * 0.55)
        spitze = vieleck([(cx - g * 0.5, cy - g * 0.15), (cx + g * 0.5, cy - g * 0.15), (cx, cy + g * 1.0)])
        loch = kreis(cx, cy - g * 0.35, g * 0.2)
        return np.maximum(np.minimum(kopf, spitze), -loch)
    if art == 'warnung':
        dreieck = vieleck([(cx, cy - g * 1.0), (cx + g * 1.15, cy + g * 0.95), (cx - g * 1.15, cy + g * 0.95)])
        strich = kasten((cx - g * 0.12, cy - g * 0.45, cx + g * 0.12, cy + g * 0.3), rund=g * 0.1)
        punkt = kreis(cx, cy + g * 0.6, g * 0.14)
        return np.maximum(dreieck, -np.minimum(strich, punkt))
    if art == 'stern':
        # Fünfeck in der Mitte und fünf Zacken (je ein Dreieck), jede Teilform konvex
        aussen, innen = g * 1.2, g * 0.48
        def pkt(k, rad):
            w = -np.pi / 2 + k * np.pi / 5
            return (cx + rad * np.cos(w), cy + rad * np.sin(w))
        mitte = vieleck([pkt(k, innen) for k in range(1, 10, 2)])
        d = mitte
        for k in range(0, 10, 2):
            d = np.minimum(d, vieleck([pkt(k - 1, innen), pkt(k, aussen), pkt(k + 1, innen)]))
        return d
    if art == 'pfeil':
        s_ = 1 if unten else -1
        pk = [(cx, cy + s_ * g * 0.75), (cx - g * 1.1, cy - s_ * g * 0.55), (cx + g * 1.1, cy - s_ * g * 0.55)]
        return vieleck(pk if unten else pk[::-1])
    raise ValueError(art)


def knoepfe(n, basis, akz):
    """Zeichnet die kleinen Knöpfe von Stil n in den Streifen unter der Leiste."""
    weiss = np.ones(3, np.float32)
    # je Stil: Körperform, Körperfarbe, Symbolfarbe (fehlt = Symbol in der Spielerfarbe, im Rand-Bild)
    form = {1: dict(ecke=4), 2: {}, 3: dict(rund=4), 4: dict(rund=2), 5: {}, 6: dict(rund=3)}[n]
    koerper = {1: '#141c27', 2: '#030503', 3: '#e9eef2', 4: '#141414', 5: '#020402', 6: '#000000'}[n]
    zeichen = {1: '#c9d6e3', 3: '#43566a', 4: '#d2d2d2'}.get(n)
    # Stilfarbe wie UIStyle::getDefaultColor: für die Angriffsanzeige WinUAttack, die kein Knopf ist und darum
    # keine eingefärbte Ebene bekommt (Rand und, ohne feste Symbolfarbe, Symbol stehen fest in ihrem Bild)
    stilfarbe = np.array({1: (59, 143, 217), 2: (96, 224, 112), 3: (47, 127, 192), 4: (224, 48, 48),
                          5: (80, 255, 110), 6: (64, 208, 255)}[n], np.float32) / 255
    lagen = knopf_lagen()
    for (name, zustand), r in lagen.items():
        art = next(k[4] for k in KNOEPFE if k[0] == name)
        d = kasten(r, **form)
        innen = deck(d)
        hell, gedrueckt, aus = 'Hell' in zustand, 'Gedrueckt' in zustand, zustand == 'Aus'
        unten = zustand.startswith('Ab')
        rs = r if not gedrueckt else (r[0], r[1] + 1, r[2], r[3] + 1)     # gedrückt: Symbol einen Punkt tiefer
        dz = symbol(art, rs, unten)
        k = hex3(koerper)
        if n == 3:
            k = k * (1.04 if hell else 0.92 if gedrueckt else 1.0)
        else:
            k = k + (0.07 if hell else 0.0) - (0.02 if gedrueckt else 0.0)
        a = (0.55 if hell else 0.30) if n == 6 else 1.0
        basis = ueber(basis, np.clip(k * (0.6 if aus else 1.0), 0, 1), innen * a)
        if n == 4:      # Carbon: Köpermuster auch auf den Knöpfen
            u = ((X + Y) * S).astype(int) % 12
            v = ((X - Y) * S).astype(int) % 12
            koeper = np.where(((u < 6) ^ (v < 6))[..., None], hex3('#1b1b1b'), hex3('#0c0c0c')).astype(np.float32)
            basis = ueber(basis, koeper + (0.06 if hell else 0.0), innen * 0.9)
        if name == 'Angriff':
            basis = ueber(basis, np.clip(stilfarbe * (1.0 if hell else 0.55), 0, 1), deck(d + 0.5, 1.0))
            z = hex3(zeichen) if zeichen is not None else stilfarbe
            basis = ueber(basis, np.clip(z * (1.0 if hell else 0.6) + (0.15 if hell else 0.0), 0, 1), deck(dz) * innen)
            continue
        if zeichen is not None or name == 'Minimieren':
            # Symbol fest in der Basis (Minimieren immer: der Pfeil wechselt mit dem Zustand)
            z = hex3(zeichen) if zeichen is not None else weiss * 0.7
            z = z * (0.45 if aus else 1.0)
            if hell:
                z = np.clip(z + (0.25 if n != 3 else -0.15), 0, 1)
            basis = ueber(basis, z, deck(dz) * innen)
        elif hell:
            # Symbol in der Spielerfarbe liegt im Rand-Bild; beim Darüberfahren glimmt es zusätzlich
            basis = ueber(basis, weiss * 0.25, deck(dz) * innen)
        if zustand in ('Ein', 'AufEin'):       # Rand-Bild (Akzent) an der Stelle des ersten Zustands
            if n == 4:
                akz = ueber(akz, weiss, deck(kasten((r[0] + 1, r[1], r[2] - 1, r[1] + 2.0))) * innen)
            else:
                akz = ueber(akz, weiss * (0.6 if n == 2 else 1.0), deck(d + 0.5, 1.0))
            if n == 6:
                akz = ueber(akz, weiss, np.clip(1 - np.abs(d) / 3.0, 0, 1) ** 2 * 0.3)
            if zeichen is None and name != 'Minimieren':
                akz = ueber(akz, weiss, deck(dz) * innen)
    basis, akz = erfahrung(n, basis, akz, form, koerper, zeichen)
    return basis, akz


def erfahrung(n, basis, akz, form, koerper, zeichen):
    """Rahmen der Erfahrungsleiste: Körper mit Stern oben, das Innere frei; Rand (und bei Stilen ohne feste
    Symbolfarbe der Stern) im Akzent-Bild."""
    weiss = np.ones(3, np.float32)
    x1, y1, x2, y2 = ERFAHRUNG
    ix1, iy1, ix2, iy2 = ERFAHRUNG_INNEN
    # die Fläche liegt in der Textur neben der Leiste, wo der Hintergrund des Stils noch hinreicht: erst leeren
    l, t, r, b = int(round(x1 * S)), int(round((y1 - OBEN) * S)), int(round(x2 * S)), int(round((y2 - OBEN) * S))
    basis[t:b, l:r] = 0
    akz[t:b, l:r] = 0
    d = kasten(ERFAHRUNG, **form)
    innen = kasten((x1 + ix1, y1 + iy1, x1 + ix2, y1 + iy2), rund=1.0)
    koerper_a = deck(d) * (1 - deck(innen + 0.5)) * (0.30 if n == 6 else 1.0)
    basis = ueber(basis, hex3(koerper), koerper_a)
    # Das Innere bleibt durchsichtig: der Rahmen liegt über der Füllung (W3DCommandBarGenExpDraw zeichnet
    # mit Stil Mulde und Füllung selbst).
    stern = symbol('stern', (x1 + 1, y1 + 1, x2 - 1, y1 + iy1 - 1))
    if zeichen is not None:
        basis = ueber(basis, hex3(zeichen), deck(stern))
    else:
        akz = ueber(akz, weiss, deck(stern))
    if n == 4:
        akz = ueber(akz, weiss, deck(kasten((x1 + 1, y1, x2 - 1, y1 + 2.0))) * deck(d))
    else:
        akz = ueber(akz, weiss * (0.6 if n == 2 else 1.0), deck(d + 0.5, 1.0))
        akz = ueber(akz, weiss * 0.6, deck(innen + 0.3, 0.8))
    if n == 6:
        akz = ueber(akz, weiss, np.clip(1 - np.abs(d) / 3.0, 0, 1) ** 2 * 0.3)
    return basis, akz


def tga_rle(rgba):
    """32-Bit-TGA, lauflängenkodiert (Typ 10), oben-links-Ursprung, Größe TW x TH."""
    voll = rgba
    assert voll.shape == (TH, TW, 4)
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
        lagen = dict(knopf_lagen())
        lagen[('Erfahrung', 'Ein')] = ERFAHRUNG
        for (knopf, zustand), r in lagen.items():
            teile = [('Basis', zustand)]
            if zustand in ('Ein', 'AufEin'):
                teile.append(('Akzent', 'Rand'))
            for teil, z in teile:
                name = f'JGStil{n}K{knopf}{z}'
                l, t, rr, b = (int(round(r[0] * S)), int(round((r[1] - OBEN) * S)),
                               int(round(r[2] * S)), int(round((r[3] - OBEN) * S)))
                ini.append(f'\nMappedImage {name}\n  Texture = JGStil{n}{teil}.tga\n  TextureWidth = {TW}\n'
                           f'  TextureHeight = {TH}\n  Coords = Left:{l} Top:{t} Right:{rr} Bottom:{b}\n  Status = NONE\nEnd\n')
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
        basis, akz = basis[:, :B * S], akz[:, :B * S]
        grund = np.concatenate([grund, np.ones(((TH - H * S), B * S, 4), np.float32) * np.array([.35, .45, .3, 1], np.float32)])
        bild = ueber(grund, basis[..., :3], basis[..., 3])
        bild = ueber(bild, akz[..., :3] * f, akz[..., 3])
        reihen.append(bild[..., :3])
        reihen.append(np.ones((8, B * S, 3), np.float32))
    alles = np.concatenate(reihen)
    png(os.path.join(ordner, 'stile.png'), np.clip(np.rint(alles * 255), 0, 255).astype(np.uint8))


if __name__ == '__main__':
    vorschau(sys.argv[1], *(sys.argv[2:3]))
