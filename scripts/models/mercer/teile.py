"""Bauteile, die mehrere Gebaeude von General Mercer benutzen: Lampen, Mauern, Rolltor, Kisten, Tanks, Hallen mit beliebigem Querschnitt."""
import math

import baukasten as k
from baukasten import Matrix, Vector, bmesh, drehteil, knochen, kugel, lage, quader, reifen, walze, zug


def an():
    """Strom da? Bei fast zerstoerten Gebaeuden sind die Lichter aus."""
    return k.ZUSTAND['schaden'] < 2


def leuchte(m, g, wo=None, **q):
    """Leuchtflaeche, ohne Strom schwarz."""
    return quader(m, g, 'licht' if an() else 'schwarz', 0, wo=wo, schicht='licht' if an() else 'klein', **q)


def prisma(profil, x0, x1, art, fase=0.2, wo=None, **q):
    """Querschnitt [(y, z), ...] (gegen den Uhrzeigersinn) von x0 bis x1 gezogen."""
    bm = bmesh.new()
    a, b = ([bm.verts.new((x, y, z)) for y, z in profil] for x in (x0, x1))
    n = len(profil)
    for i in range(n):
        bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(a)
    bm.faces.new(b)
    if wo:
        bm.transform(wo)
    return k.teil(bm, art, fase=fase, **q)


def lampe(x, y, z=0.3, h=4.0):
    drehteil([(1.1, 0), (1.1, 1.2), (0.7, 1.6), (0, 1.6)], 'graphit', wo=lage((x, y, z)), seiten=8, schicht='klein')
    walze((x, y, z + 1.5), (x, y, z + h), 0.26, 'stahl', seiten=6, schicht='klein')
    if an():
        kugel((x, y, z + h + 0.3), 0.55, 'licht', 10, 6, schicht='licht')


def mauer(hx, hy, frei=lambda x, y: False, stueck=8.8):
    """Betonwall um die Grundflaeche 2 hx x 2 hy; frei(x, y) laesst Stuecke weg."""
    for laengs, h, quer in ((True, hx, hy), (False, hy, hx)):
        n = max(1, round((2 * h - 4) / stueck))
        d = (2 * h - 4) / n
        for v in (1, -1):
            for i in range(n):
                t = -h + 2 + (i + 0.5) * d
                x, y = (t, v * quer) if laengs else (v * quer, t)
                if frei(x, y):
                    continue
                g = lambda a, b, c: (a, b, c) if laengs else (b, a, c)
                quader((x, y, 1.5), g(d - 0.6, 1.9, 2.6), 'gelb+warn' if i % 5 == 2 else 'beton', 0.45)
                quader((x, y, 3.0), g(d - 2.2, 0.9, 0.7), 'graphit', 0.12, schicht='klein')


def kiste(x, y, g, dreh=0, z=0.3, art=None):
    W = lage((x, y, z), dreh)
    quader((0, 0, g / 2), (g * 1.25, g, g), art or ('graphit' if g < 3.5 else 'hell'), 0.25, wo=W)
    for v in (-0.32, 0.32):
        quader((v * g * 1.25, 0, g / 2), (0.4, g * 1.05, g * 1.05), 'stahl', 0.05, wo=W, schicht='klein')


def rolltor(x, y, breite, hoehe, felder=5, wo=None, fest=False):
    """Tor aus Lamellen TOR01.. (Oeffnung nach +x, wo dreht es); gehoert in ein eigenes Modell, damit das Spiel es allein oeffnen kann.
    fest: geschlossenes Tor als Teil des Gebaeudes."""
    h = hoehe / felder
    for i in range(felder):
        n = f'TOR{i + 1:02d}'
        z, xi = h * (i + 0.5) + 0.3, x - i * 0.42
        q = dict(wo=wo)
        if not fest:
            knochen(n, (wo or Matrix()) @ Vector((xi, y, z)))
            q['knochen'] = n
        quader((xi, y, z), (0.38, breite, h - 0.06), 'stahl' if i % 2 else 'hell', 0.05, **q)
        m = int(breite / 2 / 2.35)
        for t in range(-m, m + 1):
            quader((xi + 0.24, y + t * 2.35, z), (0.2, 0.5, h - 0.5), 'graphit', 0, schicht='klein', **q)
        if i == 0:
            quader((xi + 0.26, y, z - 0.7), (0.24, breite - 0.4, 0.8), 'gelb+warn', 0, schicht='klein', **q)
        if i == 2:
            leuchte((xi + 0.36, y, z), (0.12, breite * 0.54, 0.5), **q)


def rolltor_animation(hoehe, felder=5, bilder=46, ganz=False):
    """Die unterste Lamelle nimmt die naechste mit, bis alle oben im Sturz stehen; ganz: auch die oberste verschwindet hinter dem Giebel."""
    h = hoehe / felder
    weg = lambda b: (felder - (0 if ganz else 1)) * h * (lambda t: t * t * (3 - 2 * t))(b / (bilder - 1))
    return bilder, [(f'TOR{i + 1:02d}', k.w.ANIM_CHANNEL_Z, [max(0.0, weg(b) - i * h) if ganz or i < felder - 1 else 0.0 for b in range(bilder)]) for i in range(felder)]


def halle(wo, hb, l, hw, hd, tor_b, tor_h, n=4, kurz=0.62, loch=None, tor=False, innen=True):
    """Halle mit geknicktem Dach: Tor bei x = 0 nach +x, von da l nach hinten, Breite 2 hb, Wand hw, First hd (flach auf kurz * hb).
    loch: Nummer des Dachfelds, das bei fast zerstoerten Gebaeuden fehlt; tor: geschlossenes Tor fest einbauen."""
    kb, d = hb * kurz, l / n
    dach = [(hb + 0.2, hw - 1), (hb + 0.2, hw + 0.2), (kb + 0.2, hd + 0.2), (-kb - 0.2, hd + 0.2), (-hb - 0.2, hw + 0.2), (-hb - 0.2, hw - 1), (-kb + 0.4, hd - 1.2), (kb - 0.4, hd - 1.2)]
    prisma([(y * 0.975, z - 0.6) for y, z in dach], -l + 1, -1, 'graphit', 0.1, wo=wo)
    schraeg, lang = math.degrees(math.atan2(hd - hw, hb - kb)), math.hypot(hd - hw, hb - kb)
    quader((-l + 1.0, 0, hd / 2 - 0.6), (1.6, 2 * kb, hd - 1.6), 'hell', 0.2, wo=wo)
    for v in (1, -1):
        quader((-l / 2, v * (hb - 1.5), hw / 2), (l - 1, 1.6, hw - 0.4), 'graphit', 0.15, wo=wo)
        quader((-l + 1.0, v * (hb + kb) / 2, hw / 2), (1.6, hb - kb, hw - 0.6), 'hell', 0.2, wo=wo)
    for i in range(n):
        x = -(i + 0.5) * d
        ganz = an() or i != loch
        for v in (1, -1):
            y = v * (hb - 0.5)
            quader((x, y, hw / 2), (d - 0.9, 1.2, hw - 0.8), 'weiss' if i % 2 == 0 else 'hell', 0.25, wo=wo)
            quader((x, y + v * 0.6, hw * 0.40), (d - 3.6, 0.8, hw * 0.40), ('team', 'stahl+gitter')[i % 2], 0.12, wo=wo)
            leuchte((x, y + v * 0.72, hw * 0.76), (d - 4.0, 0.3, 1.2), wo=wo)
            quader((x + d / 2 - 0.1, y + v * 0.5, hw / 2), (1.7, 2.0, hw - 0.2), 'graphit', 0.25, wo=wo)
            quader((x, y + v * 0.5, 1.2), (d, 1.7, 2.1), 'graphit', 0.2, wo=wo)
            if ganz:                                          # schraege Dachflaechen mit Oberlicht
                W = (wo or Matrix()) @ Matrix.Translation((x, v * (hb + kb) / 2, (hw + hd) / 2 + 0.3)) @ Matrix.Rotation(math.radians(-v * schraeg), 4, 'X')
                quader((0, 0, 0), (d - 2.8, lang - 1.4, 0.7), 'graphit', 0.12, wo=W, schicht='klein')
                for t in (-0.26, 0.26):
                    if i % 2:
                        leuchte((0, t * lang, 0.42), (d - 4.4, lang * 0.2, 0.2), wo=W)
                    else:
                        quader((0, t * lang, 0.45), (d - 4.4, lang * 0.24, 0.4), 'team' if t < 0 else 'stahl', 0.06, wo=W, schicht='klein')
        if ganz:
            prisma(dach, x - d / 2 + 0.35, x + d / 2 - 0.35, 'weiss' if i % 2 == 0 else 'hell', 0.25, wo=wo)
            quader((x, 0, hd + 0.55), (d - 2.2, 1.4, 0.9), 'graphit', 0.15, wo=wo, schicht='klein')
            leuchte((x, 0, hd + 1.1), (d * 0.45, 0.6, 0.22), wo=wo)
    # Stirnseite mit Torrahmen
    prisma([(-hb - 0.3, tor_h + 0.6), (hb + 0.3, tor_h + 0.6), (hb + 0.3, hw), (kb + 0.3, hd + 0.5), (-kb - 0.3, hd + 0.5), (-hb - 0.3, hw)], -1.4, 0.7, 'weiss', 0.3, wo=wo)
    s = hb - tor_b / 2
    for v in (1, -1):
        y = v * (tor_b / 2 + s / 2)
        quader((-0.2, y, tor_h / 2 + 0.3), (3.6, s + 0.4, tor_h + 0.2), 'graphit', 0.35, wo=wo)
        leuchte((1.7, y - v * s * 0.18, tor_h * 0.55), (0.3, 0.7, tor_h * 0.72), wo=wo)
        quader((1.2, y, 1.6), (1.8, s + 0.2, 2.8), 'gelb+warn', 0.25, wo=wo)
        quader((1.0, v * hb * 0.5, tor_h + (hd - tor_h) * 0.42), (0.5, hb * 0.42, 1.4), 'team', 0.1, wo=wo)
    quader((0.4, 0, tor_h + 0.9), (2.8, tor_b + 0.8, 1.8), 'graphit', 0.25, wo=wo)
    quader((1.9, 0, tor_h + 0.9), (0.3, tor_b - 1, 1.0), 'gelb+warn', 0, wo=wo, schicht='klein')
    if an():
        W = (wo or Matrix()) @ Matrix.Translation((0.85, 0, (tor_h + hd) / 2 + 1.1)) @ Matrix.Rotation(math.radians(90), 4, 'Y')
        reifen(1.7, 0.24, 'licht', wo=W, seiten=6, rund=5, schicht='licht')
        kugel((0, 0, 0), 0.65, 'licht', 10, 6, wo=W @ Matrix.Diagonal((1, 1, 0.4, 1)), schicht='licht')
        if innen:
            for v in (1, -1):
                quader((-l / 2, v * kb * 0.6, hd - 2.4), (l - 8, 0.8, 0.3), 'licht', 0, wo=wo, schicht='licht')
    if tor:
        rolltor(-0.6, 0, tor_b, tor_h, 5, wo=wo, fest=True)
    elif innen:                                               # Werkbaenke hinten im Hangar
        for v in (1, -1):
            quader((-l + 5, v * (hb - 4.4), 1.8), (5, 3.2, 3.2), 'stahl', 0.2, wo=wo, schicht='klein')


def luefter(M, name, r=3.4):
    """Lueftertrommel; dreht sich als Knochen name, solange Strom da ist."""
    drehteil([(r, 0), (r, r * 0.55), (r * 0.86, r * 0.7), (r * 0.8, r * 0.46), (0, r * 0.46)], 'weiss', wo=M, seiten=18, fase=0.1)
    drehteil([(r * 1.02, r * 0.16), (r * 1.02, r * 0.34)], 'team', wo=M, seiten=18, zu=False)
    if an():
        knochen(name, M @ Vector((0, 0, r * 0.55)))
    for q in range(5):
        zug([((0.1 * r, 0, r * 0.52), 0.10 * r, 0.1), ((0.44 * r, 0, r * 0.56), 0.18 * r, 0.1), ((0.77 * r, 0, r * 0.6), 0.2 * r, 0.08)], 'stahl', seiten=6, quer=(0, 1, 0.45), wo=M @ lage(dreh=q * 72), knochen=name if an() else 'ROOTTRANSFORM', schicht='klein')
    drehteil([(0.17 * r, r * 0.44), (0.17 * r, r * 0.66), (0, r * 0.74)], 'graphit', wo=M, seiten=8, schicht='klein')


def landeplatz(x, y, r, name):
    """Achteckiger Landeplatz, hoechstens 0,6 hoch; der Lichterkranz laeuft als Knochen name um."""
    M = lage((x, y, 0), 22.5)
    drehteil([(r, 0.2), (r, 0.42), (r - 0.5, 0.5), (0, 0.5)], 'graphit+asphalt', wo=M, seiten=8)
    drehteil([(r - 0.9, 0.5), (r - 0.9, 0.56), (r - 3.0, 0.56), (r - 3.0, 0.5)], 'gelb+warn+strich', wo=M, seiten=8, zu=False, schicht='klein')
    k.platten(x - r * 0.6, x + r * 0.6, y - r * 0.6, y + r * 0.6, 0.38, 4, 4, 'stahl+asphalt', 0.3, 0.4, frei=lambda a, b: math.hypot(a - x, b - y) > r * 0.72, schicht='klein')
    if an():
        reifen(r * 0.74, 0.22, 'licht', wo=lage((x, y, 0.46)), seiten=48, rund=5, schicht='licht')
    leuchte((x, y, 0.56), (r * 0.62, r * 0.14, 0.08))
    for v in (1, -1):
        leuchte((x, y + v * r * 0.19, 0.56), (r * 0.14, r * 0.24, 0.08))
    if an():
        knochen(name, (x, y, 0.5))
        for i in range(8):
            W = lage((x, y, 0.5), i * 45)
            quader((r * 0.86, 0, 0.12), (0.9, 2.6, 0.18), 'licht', 0, wo=W, schicht='licht', knochen=name)
    for i in range(8):                                        # Randlampen
        a = math.radians(i * 45 + 22.5)
        drehteil([(0.9, 0.3), (0.9, 1.0), (0.5, 1.4), (0, 1.4)], 'licht' if an() else 'schwarz', wo=lage((x + r * 1.0 * math.cos(a), y + r * 1.0 * math.sin(a), 0)), seiten=8, schicht='licht' if an() else 'klein')


def dreher(namen, bilder, runden=1):
    """Kanaele fuer volle Drehungen um z."""
    def q(i):
        h = runden * math.tau * i / (bilder - 1) / 2
        return (0, 0, math.sin(h), math.cos(h))
    return [(n, k.w.ANIM_CHANNEL_Q, [q(i) for i in range(bilder)]) for n in namen]


def laeufer(name, bilder, t0, weg, achse, tief, zurueck=8, hoch=0.0):
    """Etwas wandert die Strecke weg entlang, taucht am Ende ab und kommt unter dem Boden zurueck (t0 = Versatz 0..1).
    hoch: So tief liegt es in Ruhe unter seinem Platz, damit beim Backen kein Schatten davon im Boden bleibt."""
    hin = bilder - 1 - zurueck
    S, Z = [], []
    for b in range(bilder):
        i = (b + round(t0 * (bilder - 1))) % (bilder - 1)
        if i <= hin:
            S.append(weg * i / hin)
            Z.append(hoch)
        else:
            f = (i - hin) / zurueck
            S.append(weg * (1 - min(1, max(0, (f - 0.25) / 0.5))))
            Z.append(hoch - tief * min(1, f / 0.25, (1 - f) / 0.25))
    return [(name, achse, S), (name, k.w.ANIM_CHANNEL_Z, Z)]
