"""Bauteile, die mehrere Gebaeude von General Mercer benutzen: Lampen, Mauern, Rolltor, Kisten, Tanks, Hallen mit beliebigem Querschnitt."""
import baukasten as k
from baukasten import Matrix, Vector, bmesh, drehteil, knochen, kugel, lage, quader, reifen, schlauch, walze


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


def rolltor(x, y, breite, hoehe, felder=5):
    """Tor aus Lamellen TOR01.. (Oeffnung nach +x); gehoert in ein eigenes Modell, damit das Spiel es allein oeffnen kann."""
    h = hoehe / felder
    for i in range(felder):
        n = f'TOR{i + 1:02d}'
        z, xi = h * (i + 0.5) + 0.3, x - i * 0.42
        knochen(n, (xi, y, z))
        quader((xi, y, z), (0.38, breite, h - 0.06), 'stahl' if i % 2 else 'hell', 0.05, knochen=n)
        m = int(breite / 2 / 2.35)
        for q in range(-m, m + 1):
            quader((xi + 0.24, y + q * 2.35, z), (0.2, 0.5, h - 0.5), 'graphit', 0, knochen=n, schicht='klein')
        if i == 0:
            quader((xi + 0.26, y, z - 0.7), (0.24, breite - 0.4, 0.8), 'gelb+warn', 0, knochen=n, schicht='klein')
        if i == 2:
            quader((xi + 0.36, y, z), (0.12, breite * 0.54, 0.5), 'licht', 0, knochen=n, schicht='licht')


def rolltor_animation(hoehe, felder=5, bilder=46):
    """Die unterste Lamelle nimmt die naechste mit, bis alle oben im Sturz stehen."""
    h = hoehe / felder
    weg = lambda b: (felder - 1) * h * (lambda t: t * t * (3 - 2 * t))(b / (bilder - 1))
    return bilder, [(f'TOR{i + 1:02d}', k.w.ANIM_CHANNEL_Z, [max(0.0, weg(b) - i * h) if i < felder - 1 else 0.0 for b in range(bilder)]) for i in range(felder)]
