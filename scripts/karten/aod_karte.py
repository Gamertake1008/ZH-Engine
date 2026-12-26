"""Karte "AOD Eisental" (Wellen-Verteidigung): Gelände, Texturen mit weichen Übergängen, Straßen, Wald, Wegpunkte.

  py -3.14 aod_karte.py <Vorlage.map> <Ausgabeordner>
  Verteilt wird sie aus GameData/Judgement/Karten (Ausgabeordner "GameData/Judgement/Karten/AOD Eisental").

Alles wird berechnet, mit festem Startwert: gleicher Aufruf, gleiche Datei. Aus der Vorlage (Sandbox Generaele) kommen nur Licht und Rahmen.
Koordinaten im Skript: Zellen zu 10 Einheiten, (0,0) links unten. Höhen: Rohwerte 0..255, je 0,625 Einheiten.
Zweck der Wegpunkte: Vault Plan/AOD.md.
"""
import math
import os
import struct
import sys

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from generaele_karte import Datei  # noqa: E402

NAME = 'AOD Eisental'
N, RAND = 500, 30                  # spielbare Zellen je Seite, Rand
G = N + 2 * RAND
SAAT = 20261226
TAL, HOCH, BERG = 40, 88, 236      # Rohhöhen: Talboden, Hochebene, Gipfel
KLIPPE = 9.8 / 0.625               # wie PATHFIND_CLIFF_SLOPE_LIMIT_F
FLAG = 0x7ADA0000

# Boden: Name in Terrain.ini, Kacheln in der Breite, Farbe im Vorschaubild. Spätere liegen über früheren.
BOEDEN = (('GrassMediumType12', 4, (96, 100, 62)), ('GrassMediumType30', 4, (84, 88, 48)), ('GrassMediumType8', 4, (52, 66, 28)), ('GrassMediumType24', 4, (104, 118, 86)), ('DirtMediumType5', 4, (118, 110, 96)), ('DirtMediumType14', 4, (112, 106, 108)),
          ('RocksMediumType1Snow2', 4, (120, 118, 118)), ('CliffMediumType10', 4, (92, 92, 100)), ('CliffMediumType15snow', 4, (170, 174, 172)), ('SnowType4', 2, (236, 238, 242)), ('ConcreteType1', 2, (134, 134, 126)))
GRAS, KRAUT, WALD, STEINGRAS, ERDE, MATSCH, GEROELL, FELS, FELSSCHNEE, SCHNEE, BETON = range(11)

KERN = (250, 66)
WEGE = {'West': [(78, 540), (78, 470), (58, 400), (86, 325), (68, 255), (96, 188), (160, 138), (214, 124), (250, 104)],
        'Mitte': [(250, 540), (250, 455), (220, 400), (278, 340), (248, 285), (226, 235), (252, 175), (250, 104)],
        'Ost': [(422, 540), (422, 470), (442, 400), (414, 325), (432, 255), (404, 188), (340, 138), (286, 124), (250, 104)]}
STARTS = [(158, 212), (342, 212), (152, 372), (348, 372)]
TOR = 474                          # hier erscheinen die Wellen
ANGREIFER = (250, 464)
# Rampen: oben auf der Hochebene -> unten im Tal
RAMPEN = [((122, 232), (88, 234)), ((190, 196), (232, 196)), ((118, 372), (76, 372)), ((186, 372), (228, 376)),
          ((378, 232), (412, 234)), ((310, 196), (268, 196)), ((382, 372), (424, 372)), ((314, 352), (272, 352)),
          ((172, 74), (212, 70)), ((328, 74), (288, 70))]
LICHTUNGEN = [(136, 432), (164, 432), (150, 418), (138, 80), (138, 58), (142, 94), (142, 48), (126, 98), (174, 92)]   # westlich; östlich gespiegelt
SEEN = [((86, 74), 34, 22), ((414, 74), 34, 22)]            # Mitte, Halbmesser


def kurve(punkte, schritt=1.0):
    """Catmull-Rom durch die Punkte, gleichmäßig abgetastet"""
    p = np.array([punkte[0]] + list(punkte) + [punkte[-1]], float)
    aus = []
    for i in range(1, len(p) - 2):
        n = max(int(np.hypot(*(p[i + 1] - p[i])) / schritt), 1)
        t = np.arange(n)[:, None] / n
        aus.append(.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t ** 2 + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    return np.vstack(aus + [p[-2:-1]])


def rauschen(rng, form, weite):
    """weiches Zufallsfeld -1..1, Gittergröße in Zellen"""
    h, b = form
    g = rng.uniform(-1, 1, (h // weite + 3, b // weite + 3))
    y, x = np.mgrid[0:h, 0:b] / weite
    j, i = y.astype(int), x.astype(int)
    fy, fx = y - j, x - i
    fy, fx = fy ** 3 * (fy * (6 * fy - 15) + 10), fx ** 3 * (fx * (6 * fx - 15) + 10)
    return (g[j, i] * (1 - fx) + g[j, i + 1] * fx) * (1 - fy) + (g[j + 1, i] * (1 - fx) + g[j + 1, i + 1] * fx) * fy


def fbm(rng, form, weite, stufen):
    return sum(rauschen(rng, form, max(weite >> k, 2)) / 2 ** k for k in range(stufen)) / (2 - 2 ** (1 - stufen))


def sanft(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def abstand(linie, X, Y):
    """Abstand jeder Zelle zur Linie"""
    d = np.full(X.shape, 1e9)
    for x, y in linie[::3]:
        np.minimum(d, (X - x) ** 2 + (Y - y) ** 2, out=d)
    return np.sqrt(d)


# ---------------------------------------------------------------- Gelände
def gelaende(rng):
    Y, X = np.mgrid[0:G, 0:G].astype(float) - RAND
    form = (G, G)
    linien = {n: kurve(p) for n, p in WEGE.items()}
    d = np.minimum.reduce([abstand(l, X, Y) for l in linien.values()])
    # Talkessel um den Kern
    d = np.minimum(d, np.maximum(np.hypot((X - KERN[0]) / 1.25, Y - KERN[1]) - 24, 0))
    halb = 17.5 + 6 * fbm(rng, form, 34, 3) + 2.5 * fbm(rng, form, 11, 2)
    fein = fbm(rng, form, 9, 2)
    oben = HOCH + 3 * fbm(rng, form, 60, 3)
    for sx, sy in STARTS:                                  # Baufläche eben
        w = 1 - sanft((np.hypot(X - sx, Y - sy) - 30) / 18)
        oben = oben * (1 - w) + HOCH * w
    # Bergrand: außen hoch, an den drei Toren vom Tal durchschnitten
    seite = np.stack([X, N - 1 - X, Y, N - 1 - Y])
    innen = seite.min(0) - 9 * sanft((60 - np.sort(seite, 0)[1]) / 60)      # Ecken runder
    grat = 1 - np.abs(fbm(rng, form, 34, 4)) * 1.6
    berg = sanft((25 + 19 * fbm(rng, form, 58, 2) + 7 * fbm(rng, form, 17, 2) - innen) / 30)
    h = oben + berg * (BERG - HOCH) * np.clip(.45 + .55 * grat, .25, 1)
    # Felsrippe zwischen vorderer und hinterer Hochebene, mit Durchlass
    for x0, x1 in ((118, 194), (306, 382)):
        mitte = (x0 + x1) / 2
        rippe = sanft(1 - np.abs(Y - 292 - 7 * np.sin(X / 13)) / 13) * sanft((np.abs(X - mitte) - 9) / 9) * sanft((44 - np.abs(X - mitte)) / 8)
        h += rippe * (46 + 26 * fein)
    # Seen
    nass = np.zeros(form, bool)
    for (x, y), a, b in SEEN:
        r = np.hypot((X - x) / a, (Y - y) / b) + .22 * fbm(rng, form, 18, 2)
        t = sanft((1.35 - r) / .75)
        h = h * (1 - t) + (HOCH - 26) * t
        nass |= r < 1.35
    # Täler mit steilen Wänden, Fuß mit Schutt
    boden = TAL + 1.6 * fbm(rng, form, 22, 2) + 7 * sanft((d - halb + 5) / 5)
    wand = np.clip((d - halb) / 2.4, 0, 1)
    h = boden * (1 - wand) + np.maximum(h, boden) * wand
    # Talschluss hinter den Toren: Felswand statt Kartenende (gezeichnet wird nur bis zum Spielrand)
    h = np.maximum(h, TAL + (BERG - 30 - TAL) * sanft((Y - N + 15 - 4 * fein) / 12) * (.8 + .2 * grat))
    # Rampen
    rampe = np.zeros(form)
    for (ax, ay), (bx, by) in RAMPEN:
        l = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / l, (by - ay) / l
        t, q = (X - ax) * ux + (Y - ay) * uy, np.abs(-(X - ax) * uy + (Y - ay) * ux)
        soll = HOCH + (TAL - HOCH) * np.clip(t / (l - 8), 0, 1)
        w = sanft((10.5 - q) / 2.5) * sanft((t + 5) / 5) * sanft((l + 3 - t) / 4)
        h = h * (1 - w) + soll * w
        rampe = np.maximum(rampe, w)
    return np.clip(np.rint(h), 0, 255).astype(np.uint8), d, halb, rampe, nass, berg, linien, X, Y


def glaette(k, klassen):
    """Mehrheit der Nachbarn: nimmt einzelne Zellen und Zacken heraus, die schlechte Übergänge ergäben"""
    for _ in range(2):
        st = np.stack([sum(np.roll(np.roll(k == c, a, 0), b, 1).astype(np.int8) for a in (-1, 0, 1) for b in (-1, 0, 1)) + (k == c) for c in range(klassen)])
        k = st.argmax(0)
    return k


def walddichte(rng, h, d, halb, rampe, nass, steil, X, Y):
    """0..1; nie auf Bauflächen, Wegen, Fels"""
    frei = (steil < 7) & (rampe < .05) & (d > halb + 5) & (h > HOCH - 8) & (h < 176) & ~nass
    for x, y in STARTS:
        frei &= np.hypot(X - x, (Y - y) * .92) > 43
    for x, y in LICHTUNGEN + [(500 - x, y) for x, y in LICHTUNGEN]:
        frei &= np.hypot(X - x, Y - y) > 14
    for (ax, ay), _ in RAMPEN:
        frei &= np.hypot(X - ax, Y - ay) > 13
    return np.clip(fbm(rng, h.shape, 30, 3) * 3.4 + .5, .04, 1) * frei, frei


def bemale(rng, h, d, halb, nass, rampe, berg, X, Y):
    form = h.shape
    f = h.astype(float)
    ecken = np.stack([f, np.roll(f, -1, 1), np.roll(f, -1, 0), np.roll(np.roll(f, -1, 0), -1, 1)])
    steil = ecken.max(0) - ecken.min(0)
    n1, n2 = fbm(rng, form, 24, 3), fbm(rng, form, 12, 2)
    k = np.full(form, GRAS)
    k[n1 > .22] = KRAUT
    dichte, frei = walddichte(rng, h, d, halb, rampe, nass, steil, X, Y)
    k[dichte > .45] = WALD
    k[(n2 > .5) | (berg > .14) & (n2 > -.1)] = STEINGRAS
    tal = (d < halb + 1) & (Y < N - 11)
    k[tal] = ERDE
    k[tal & (d < 8 + 5 * n2)] = MATSCH
    k[tal & (d > halb - 5.5 + 2 * n2)] = GEROELL
    k[rampe > .45] = ERDE
    k[nass & (f < HOCH - 12)] = GEROELL
    fels = steil > 9
    fels |= np.roll(fels, 1, 0) & np.roll(fels, -1, 0) | np.roll(fels, 1, 1) & np.roll(fels, -1, 1)
    k[fels] = FELS
    k[(berg > .3) & (f > 118)] = FELS
    k[(f + 16 * n1 > 150)] = FELSSCHNEE
    k[(f + 16 * n1 > 178) & (steil < 15)] = SCHNEE
    kern = (np.abs(X - KERN[0]) < 25) & (np.abs(Y - KERN[1]) < 19)
    k[kern & ~fels] = BETON
    return glaette(k, len(BOEDEN)), steil, dichte, frei


# ---------------------------------------------------------------- Texturen: gleiche Regeln wie WorldBuilder (WHeightMapEdit.cpp, autoBlendOut)
def uebergaenge(k):
    erste, n = [], 0
    for _, b, _ in BOEDEN:
        erste.append(n)
        n += b * b
    erste, breit = np.array(erste), np.array([b for _, b, _ in BOEDEN])
    h, w = k.shape

    # Zellen, die auf drei Seiten oder zwei gegenüberliegenden vom selben höheren Boden umgeben sind, gehören dazu
    for _ in range(12):
        neu = k.copy()
        l, r, u, o = np.roll(k, 1, 1), np.roll(k, -1, 1), np.roll(k, 1, 0), np.roll(k, -1, 0)
        for c in range(1, len(BOEDEN)):
            L, R, U, O = l == c, r == c, u == c, o == c
            neu[(k < c) & ((L & R) | (U & O))] = c
        if (neu == k).all():
            break
        k = neu
    y, x = np.mgrid[0:h, 0:w]
    kachel = lambda c: ((erste[c] + x // 2 % breit[c] + breit[c] * (y // 2 % breit[c])) << 2) + 2 * (y & 1) + (x & 1)
    grund, tabelle, ueber, extra = kachel(k), {}, np.zeros(k.shape, np.int16), np.zeros(k.shape, np.int16)

    def eintrag(art):
        return tabelle.setdefault(art, len(tabelle) + 1)

    p = np.pad(k, 1, mode='edge')
    for j, i in zip(*np.nonzero(np.max([np.roll(np.roll(p, a, 0), b, 1) for a in (-1, 0, 1) for b in (-1, 0, 1)], 0)[1:-1, 1:-1] > k)):
        um = p[j:j + 3, i:i + 3]
        for stufe, c in enumerate(sorted({int(v) for v in um.flat if v > k[j, i]}, reverse=False)[-2:]):
            li, re, un, ob = um[1, 0] == c, um[1, 2] == c, um[0, 1] == c, um[2, 1] == c
            horiz = vert = rechts = links = umgekehrt = lang = 0
            if li + re + un + ob == 2:
                sx, sy, lang = int(li) - int(re), int(un) - int(ob), 1        # Quelle liegt gegenüber
            elif li + re + un + ob == 1:
                sx, sy = int(re) - int(li), int(ob) - int(un)
            else:
                e = [(a - 1, b - 1) for b in (0, 2) for a in (0, 2) if um[b, a] == c]
                if not e:
                    continue
                sx, sy = e[0]
            if sy == 0:
                horiz, umgekehrt = 1, int(sx < 0)
            elif sx == 0:
                vert, umgekehrt = 1, int(sy < 0)
            else:
                rechts, links, umgekehrt = int(sx > 0), int(sx < 0), int(sy < 0)
                if lang:
                    rechts, links, umgekehrt = links, rechts, 1 - umgekehrt
            dreh = bool(rechts and not umgekehrt or links and umgekehrt)
            t = int(((erste[c] + i // 2 % breit[c] + breit[c] * (j // 2 % breit[c])) << 2) + 2 * (j & 1) + (i & 1))
            art = (t, horiz, vert, rechts, links, umgekehrt, lang)
            if not ueber[j, i]:
                ueber[j, i], alt, alt_dreh, alt_schraeg = eintrag(art), art, dreh, rechts or links
            else:                                                           # dritte Lage: beide müssen gleich geteilt sein (FLIPPED_MASK 2)
                if rechts or links:
                    if alt_schraeg and alt_dreh != dreh:
                        continue
                    if dreh and not alt_schraeg:
                        ueber[j, i] = eintrag(alt[:5] + (alt[5] | 2, alt[6]))
                elif alt_dreh:
                    art = art[:5] + (art[5] | 2, art[6])
                extra[j, i] = eintrag(art)
    if len(tabelle) > 16000:
        raise SystemExit(f'zu viele Übergänge: {len(tabelle)}')
    return k, n, erste, grund, ueber, extra, tabelle


# ---------------------------------------------------------------- Objekte
class Setzer:
    def __init__(self, datei, hoehe):
        self.datei, self.hoehe, self.liste, self.nr, self.wege, self.stellen = datei, hoehe, [], 0, [], {}

    def __call__(self, name, x, y, winkel=0.0, besitzer='team', flags=0, **mehr):
        self.nr += 1
        b = self.datei.objekt(name, x * 10, y * 10, winkel, besitzer, self.nr, **mehr)
        self.liste.append(b[:26] + struct.pack('<i', flags) + b[30:] if flags else b)      # Kopf 10, dann x y z Winkel
        return self.nr

    def wegpunkt(self, name, x, y, pfad=''):
        nr = len(self.stellen) + 1
        self.stellen[name] = (nr, x, y)
        self('*Waypoints/Waypoint', x, y, 0.0, 'team', waypointID=nr, waypointName=name, waypointPathLabel1=pfad, waypointPathLabel2='', waypointPathLabel3='')
        return nr

    def strasse(self, art, punkte):
        for a, b in zip(punkte, punkte[1:]):
            self(art, *a, 0.0, 'team', 2)
            self(art, *b, 0.0, 'team', 4)


def bestuecke(rng, s, h, d, halb, rampe, dichte, frei, steil, linien, X, Y):
    for i, (x, y) in enumerate(STARTS + [ANGREIFER]):
        s.wegpunkt(f'Player_{i + 1}_Start', x, y)
    s.wegpunkt('InitialCameraPosition', *STARTS[0])
    for name, l in linien.items():
        pfad, letzter = f'AOD_{name}', 0
        strecke = l[l[:, 1] < TOR][::26]
        for i, (x, y) in enumerate(strecke if np.hypot(*(strecke[-1] - (250, 104))) > 12 else strecke[:-1]):
            nr = s.wegpunkt(f'{pfad}_{i + 1:02d}', x, y, pfad)
            if letzter:
                s.wege.append((letzter, nr))
            letzter = nr
        s.wege.append((letzter, s.stellen['AOD_Kern'][0] if 'AOD_Kern' in s.stellen else s.wegpunkt('AOD_Kern', KERN[0], KERN[1] + 24)))
    for name, x in (('West', 78), ('Mitte', 250), ('Ost', 422)):
        s.wegpunkt(f'AOD_Luft_{name}', x, N - 6)

    # Nachschub: je Startplatz zwei Lager, gut zu verteidigen
    for x, y in STARTS:
        a = -1 if x < 250 else 1
        s('SupplyDock', x + a * 6, y + 34, math.pi / 2, 'teamPlyrCivilian')
        s('SupplyDock', x - a * 4, y - 36 if y < 300 else y - 40, -math.pi / 2, 'teamPlyrCivilian')
        s('TechOilDerrick', x + a * 30, y + 20, 0.0, 'teamPlyrCivilian')
    for a in (-1, 1):                                     # Vorposten im Norden und Rückzugsraum im Süden
        m = lambda x: 250 + a * x
        s('TechOilDerrick', m(112), 432, 0.0, 'teamPlyrCivilian')
        s('TechOilDerrick', m(84), 436, 0.0, 'teamPlyrCivilian')
        s('TechArtilleryPlatform', m(100), 418, 0.0, 'teamPlyrCivilian')
        s('SupplyDock', m(76), 92, math.pi / 2, 'teamPlyrCivilian')
        s('TechOilDerrick', m(108), 52, 0.0, 'teamPlyrCivilian')
    s('TechHospital', 142, 66, 0.0, 'teamPlyrCivilian')
    s('TechRepairPad', 358, 66, 0.0, 'teamPlyrCivilian')

    # Straßen: Asphalt in der Mitte, Schotter außen
    for name, art in (('West', 'GravelRoad'), ('Mitte', 'TwoLaneOld2'), ('Ost', 'GravelRoad')):
        l = linien[name]
        l = l[l[:, 1] < N - 14]
        s.strasse(art, [tuple(p) for p in l[:-6 if name == 'Mitte' else -38][::16]])
    for (ax, ay), (bx, by) in RAMPEN:
        s.strasse('GravelRoad', [(ax, ay), ((ax + bx) / 2, (ay + by) / 2), (bx, by)])

    # Kern: Anlage im Süden (Platzhalter, bis er ein eigenes Modell bekommt)
    s('ChemicalFactory', *KERN, 0.0, 'teamPlyrCivilian')
    for a in (-1, 1):
        for y in (50, 82):
            s('SoccerStadiumLight', KERN[0] + a * 23, y, 0.0)
        for i in range(5):
            s('SandBagWall01', KERN[0] + a * (9 + i * 3.2), 87, 0.0)
        s('ShippingContainer01', KERN[0] + a * 20, 60, .1 * a)
        s('ShippingContainer02', KERN[0] + a * 20, 64, 0.0)
        s('WaterTower02', KERN[0] + a * 17, 52, 0.0)

    # Dorf am Westsee, Verladeplatz am Ostsee
    for name, x, y, w in (('RiverHouse01', 120, 104, .3), ('RiverHouse02', 129, 98, -.4), ('FarmHouse', 138, 106, 1.2), ('GermanTownHouse1', 148, 98, .1), ('PicketFence01', 126, 92, 0), ('PicketFence01', 129, 92, 0), ('Crate01', 142, 100, .4),
                          ('ShippingContainer01', 372, 98, .2), ('ShippingContainer02', 372, 103, .15), ('ShippingContainer03', 366, 96, 1.5), ('ShippingContainer01', 360, 102, 1.2), ('CargoCrane', 380, 90, 0), ('SupplyWarehouse', 350, 104, 0)):
        s(name, x, y, w)
    # überrannte Torposten im Norden
    for x in (78, 250, 422):
        for a in (-1, 1):
            s('GuardTower', x + a * 13, 448, 0.0)
            for i in range(3):
                s('SandBagWall01', x + a * (12 - i * 3.1), 444 + i * .3, 0.0)
        s('BurningTrashPile', x - 7, 440, 0.0)
        s('BurntTruckHulk', x + 5, 441, 1.1)

    # Wald
    baeume, belegt = 0, np.zeros(h.shape, bool)
    nadel, laub, schnee = ('TreeSpruce', 'TreeSpruce03', 'TreeSpruce04', 'TreeSpruce05', 'TreePine3', 'TreePine4', 'TreePine5', 'TreeFir01'), ('TreeBirch03', 'TreeBirch05', 'TreeMaple05', 'TreeOak05'), ('TreeSpruce03Snow', 'TreeSpruce04Snow', 'TreeSpruce05Snow', 'TreePine4snow')
    drin = (X > -14) & (X < N + 14) & (Y > -14) & (Y < N + 14)
    for i in rng.permutation(G * G):
        j, i = divmod(int(i), G)
        if baeume >= 3400 or not drin[j, i] or dichte[j, i] < rng.random() * 1.25 or belegt[max(j - 1, 0):j + 2, max(i - 1, 0):i + 2].any():
            continue
        belegt[j, i] = True
        art = schnee if h[j, i] > 138 else laub if rng.random() < .13 else nadel
        s(art[rng.integers(len(art))], X[j, i] + rng.random(), Y[j, i] + rng.random(), rng.uniform(0, 6.28))
        baeume += 1
    # Felsbrocken am Fuß der Wände, Büsche oben
    fuss = (d > halb - 4) & (d < halb - 1) & (steil < 8) & (rampe < .02) & drin
    stellen = np.argwhere(fuss)
    for j, i in stellen[rng.choice(len(stellen), 230, replace=False)]:
        s(('RockClusterSmall01', 'RockClusterMedium01', 'Rocks4', 'Rocks7', 'Boulders')[rng.integers(5)], X[j, i], Y[j, i], rng.uniform(0, 6.28))
    stellen = np.argwhere(frei & drin & (h < 120))
    for j, i in stellen[rng.choice(len(stellen), 500, replace=False)]:
        s(f'Bush0{rng.integers(1, 10)}', X[j, i], Y[j, i], rng.uniform(0, 6.28))
    # Spuren früherer Angriffe in den Tälern
    for name, l in linien.items():
        for t in rng.choice(np.arange(60, len(l) - 70), 9, replace=False):
            x, y = l[t]
            seite = rng.choice((-1, 1)) * rng.uniform(8, 12)
            s(('BurntTruckHulk', 'BurntCarHulk', 'BurntRubble01', 'BurntRubble02')[rng.integers(4)], x + seite, y + rng.uniform(-4, 4), rng.uniform(0, 6.28))
    return baeume


# ---------------------------------------------------------------- Ausgabe
def seiten(datei):
    """neutral und Zivilisten, keine Skripte"""
    def d(*werte):
        b = struct.pack('<H', len(werte))
        for k, art, w in werte:
            b += struct.pack('<I', datei.nr(k) << 8 | art) + (bytes([w]) if art == 0 else struct.pack('<i', w) if art == 1 else datei.text(w) if art == 3 else struct.pack('<H', len(w)) + w.encode('utf-16le'))
        return b
    b = struct.pack('<i', 2)
    for name, volk, anzeige in (('', '', 'Neutral'), ('PlyrCivilian', 'FactionCivilian', 'Civilian')):
        b += d(('playerName', 3, name), ('playerIsHuman', 0, 0), ('playerDisplayName', 4, anzeige), ('playerFaction', 3, volk), ('playerAllies', 3, ''), ('playerEnemies', 3, '')) + struct.pack('<i', 0)
    b += struct.pack('<i', 2)
    for name in ('', 'PlyrCivilian'):
        b += d(('teamName', 3, 'team' + name), ('teamOwner', 3, name), ('teamIsSingleton', 0, 1))
    return b + datei.stueck('PlayerScriptsList', 1, datei.stueck('ScriptList', 1, b'') * 2)


def wasser(datei):
    b = struct.pack('<i', len(SEEN))
    for nr, ((x, y), a, c) in enumerate(SEEN):
        n = 24
        b += datei.text(f'See {nr + 1}') + datei.text('') + struct.pack('<i', nr + 1) + b'\1\0' + struct.pack('<ii', 0, n)
        for t in range(n):
            w = 2 * math.pi * t / n
            b += struct.pack('<3i', int((x + 1.55 * a * math.cos(w)) * 10), int((y + 1.55 * c * math.sin(w)) * 10), int((HOCH - 9) * .625))
    return b


def beleuchtung(alt):
    """Nachmittag der Vorlage, etwas heller und wärmer"""
    f = np.frombuffer(alt[4:868], '<f4').copy()
    nachmittag = f[54:108]                                  # vier Tageszeiten zu 54 Werten: erstes Licht Boden, erstes Licht Objekte, weitere
    for a in (0, 9):
        nachmittag[a:a + 3] = .33, .31, .29
        nachmittag[a + 3:a + 6] = 1.0, .96, .86
    return alt[:4] + f.tobytes() + alt[868:]


def pruefe(steil, h, X, Y):
    """jeder Weg befahrbar, jede Hochebene erreichbar, Bauflächen eben"""
    frei = steil <= KLIPPE
    frei &= ~np.roll(~frei, 1, 0) & ~np.roll(~frei, 1, 1) & ~np.roll(~frei, -1, 0) & ~np.roll(~frei, -1, 1)      # Platz für Panzer
    z = lambda p: (int(p[1]) + RAND, int(p[0]) + RAND)
    da = np.zeros(frei.shape, bool)
    da[z((KERN[0], KERN[1] + 24))] = True
    while True:
        neu = (da | np.roll(da, 1, 0) | np.roll(da, -1, 0) | np.roll(da, 1, 1) | np.roll(da, -1, 1)) & frei
        neu[[0, -1]] = neu[:, [0, -1]] = False
        if (neu == da).all():
            break
        da = neu
    for name, p in [(f'Tor {x}', (x, TOR)) for x in (78, 250, 422)] + [(f'Start {i + 1}', p) for i, p in enumerate(STARTS)] + [('Lichtung', (138, 80)), ('Lichtung', (362, 80)), ('Vorposten', (150, 425)), ('Vorposten', (350, 425))]:
        if not da[z(p)]:
            raise SystemExit(f'{name} {p} ist vom Kern aus nicht erreichbar')
    for x, y in STARTS:
        f = h[np.hypot(X - x, Y - y) < 32]
        if int(f.max()) - int(f.min()) > 6:
            raise SystemExit(f'Baufläche {x},{y} uneben: {f.min()}..{f.max()}')


def main(vorlage, ziel):
    rng = np.random.default_rng(SAAT)
    datei = Datei(vorlage)
    h, d, halb, rampe, nass, berg, linien, X, Y = gelaende(rng)
    k, steil, dichte, frei = bemale(rng, h, d, halb, nass, rampe, berg, X, Y)
    k, kacheln, erste, grund, ueber, extra, tabelle = uebergaenge(k)
    pruefe(steil, h, X, Y)
    s = Setzer(datei, h)
    baeume = bestuecke(rng, s, h, d, halb, rampe, dichte, frei, steil, linien, X, Y)

    klippe = np.packbits(steil > KLIPPE, axis=1, bitorder='little')
    klassen = b''.join(struct.pack('<4i', e, b * b, b, 0) + datei.text(n) for e, (n, b, _) in zip(erste, BOEDEN))
    misch = b''.join(struct.pack('<i6BiI', *art, -1, FLAG) for art in tabelle)
    zellen = G * G
    neu = {'HeightMapData': (4, struct.pack('<7i', G, G, RAND, 1, N, N, zellen) + h.tobytes()),
           'BlendTileData': (8, struct.pack('<i', zellen) + grund.astype('<i2').tobytes() + ueber.astype('<i2').tobytes() + extra.astype('<i2').tobytes() + bytes(2 * zellen) + klippe.tobytes()
                             + struct.pack('<4i', kacheln, len(tabelle) + 1, 1, len(BOEDEN)) + klassen + bytes(8) + misch),
           'GlobalLighting': (3, beleuchtung(datei.stuecke['GlobalLighting'][1])), 'SidesList': (3, seiten(datei)), 'ObjectsList': (3, b''.join(s.liste)), 'PolygonTriggers': (4, wasser(datei)),
           'WaypointsList': (1, struct.pack('<i', len(s.wege)) + b''.join(struct.pack('<ii', *w) for w in s.wege))}
    os.makedirs(ziel, exist_ok=True)
    pfad = os.path.join(ziel, NAME)
    datei.schreibe(pfad + '.map', neu)

    # Eintrag für die Kartenliste, wie MapCache::writeCacheINI; Prüfsumme wie Common/CRC.h
    with open(pfad + '.map', 'rb') as f:
        inhalt = f.read()
    crc = 0
    for x in inhalt:
        crc = (crc << 1) + x + (crc >> 31) & 0xFFFFFFFF
    schluessel = ''.join(z if z.isalnum() else f'_{ord(z):02X}' for z in f'maps\\{NAME}\\{NAME}.map'.lower())
    stellen = [f'  Player_{i + 1}_Start = X:{x * 10:.2f} Y:{y * 10:.2f} Z:0.00' for i, (x, y) in enumerate(STARTS + [ANGREIFER])]
    with open(pfad + '.ini', 'w', encoding='latin-1', newline='\n') as f:
        f.write('\n'.join([f'MapCache {schluessel}', f'  fileSize = {len(inhalt)}', f'  fileCRC = {crc}', '  timestampLo = 0', '  timestampHi = 0', '  isOfficial = yes', '  isMultiplayer = yes', '  numPlayers = 5',
                           '  extentMin = X:0.00 Y:0.00 Z:0.00', f'  extentMax = X:{N * 10:.2f} Y:{N * 10:.2f} Z:0.00', '  nameLookupTag = MAP:AODEisental', *stellen, 'END', '']))
    # Vorschau: Bodenfarbe mit Schattierung, unten beginnend
    f = h.astype(float)
    licht = np.clip(1 + (np.roll(f, 1, 1) - np.roll(f, -1, 1) + np.roll(f, -1, 0) - np.roll(f, 1, 0)) / -46, .45, 1.6) * (.8 + f / 500)
    farbe = np.array([b[2] for b in BOEDEN], float)[k] * licht[..., None]
    for (x, y), a, b in SEEN:
        farbe[(np.hypot((X - x) / a, (Y - y) / b) < 1.5) & (f < HOCH - 9)] = (52, 78, 92)
    voll = np.clip(farbe, 0, 255)[RAND:RAND + N, RAND:RAND + N]
    if '--bild' in sys.argv:
        from PIL import Image
        Image.fromarray(voll[::-1].astype(np.uint8)).resize((1000, 1000)).save(sys.argv[sys.argv.index('--bild') + 1])
    g = np.linspace(0, N, 129).astype(int)
    klein = np.array([[voll[g[j]:g[j + 1], g[i]:g[i + 1]].mean((0, 1)) for i in range(128)] for j in range(128)]).astype(np.uint8)
    with open(pfad + '.tga', 'wb') as f:
        f.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, 128, 128, 32, 8) + np.dstack([klein[..., ::-1], np.full((128, 128), 255, np.uint8)]).tobytes())
    print(f'{N}x{N} Zellen, {len(s.liste)} Objekte davon {baeume} Bäume, {len(tabelle)} Übergänge, Datei {len(inhalt) // 1024} KB')


if __name__ == '__main__':
    main(*sys.argv[1:3])
