"""Kuppelgenerator von General Mercer: ruft die Aegis-Kuppel. In der Mitte eine Knospe aus acht Panzerblaettern; steht eine Kuppel, geht sie auf
und ein Kreisel aus drei Ringen mit Plasmakern steigt heraus. Dahinter Leitstand und Kuehlhalle, vorn rechts vier Speichersaeulen.

  blender -b --factory-startup -P kuppelgenerator.py -- <Ordner> <Zustand 0|1|2> <Schnee 0|1> [groesse] [proben] [schaubild.png]
  blender -b --factory-startup -P kuppelgenerator.py -- <Ordner> <knospe|kreisel> <Zustand> [groesse] [proben] [schaubild.png] [Anteil 0..1]

Modelle JGMAEG mit D, E, S wie immer. Dazu JGMAEK (Knospe geht auf, 91 Bilder) und JGMAER (offen, die Ringe laufen um), nur mit D und E: Die Blaetter sind beheizt, auf ihnen bleibt kein Schnee liegen.
Beide benutzen dieselbe Textur. Grundflaeche 128 x 76, sichtbar sind im Spiel vor allem die Seiten +x und -y.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import teile  # noqa: E402
from baukasten import Matrix, Vector, bmesh, bolzen, drehteil, knochen, kugel, lage, quader, reifen, schlauch, walze, zug  # noqa: E402
from strategiezentrum import q, stelle, verlauf  # noqa: E402
from teile import an, halle, kiste, lampe, leuchte, luefter, prisma  # noqa: E402

MITTE = Vector((8.0, -3.0, 0))      # Mitte der Knospe
SCHARNIER = (17.6, 7.6)             # Abstand und Hoehe der Blattgelenke
AUF = 74.0                          # so weit klappt ein Blatt nach aussen
KERN = 24.0                         # Hoehe des Plasmakerns, wenn er oben ist
SPEICHER = ((49.0, -24.0), (49.0, -8.5), (49.0, 7.0), (49.0, 22.5))
BILDER = 181


def basis():
    quader((0, 0, 0.45), (128, 76, 0.9), 'beton', 0.3)
    weg = lambda x, y: math.hypot(x - MITTE.x, y - MITTE.y) < 23
    k.platten(-61.5, 61.5, -35.5, 35.5, 1.05, 14, 8, lambda i, j: 'graphit' if (i * 3 + j * 5) % 7 else 'stahl+gitter', 0.5, 0.35, frei=weg, schicht='klein')
    for v in (1, -1):
        for i in range(14):
            quader((-59.2 + i * 9.1, v * 37.0, 1.3), (8.4, 1.7, 1.7), 'gelb+warn' if i % 4 == 1 else 'hell', 0.25)
        for i in range(8):
            quader((v * 63.0, -32.4 + i * 9.25, 1.3), (1.7, 8.5, 1.7), 'gelb+warn' if i % 4 == 2 else 'hell', 0.25)
    for x, y in ((62.4, -36.4), (62.4, 36.4), (-62.4, -36.4), (-62.4, 36.4), (30, -36.4), (-20, -36.4), (62.4, 0)):
        lampe(x, y, 0.9, 5.0)


def sockel():
    """Achteckiger Sockel der Knospe: Panzerring, Lichtkranz, acht Stuetzpfeiler, dunkler Schacht."""
    M = lage((MITTE.x, MITTE.y, 0), 22.5)
    drehteil([(27.5, 0.9), (27.5, 1.9), (25.5, 2.9), (22.5, 3.2), (12.0, 3.2)], 'beton', wo=M, seiten=8, zu=False)
    # Ringwand, innen offen
    drehteil([(23.4, 3.0), (21.8, 4.6), (20.4, 6.6), (19.2, 7.2), (16.4, 7.2), (15.6, 5.8), (15.6, 2.0)], 'weiss', wo=M, seiten=32, zu=False)
    drehteil([(15.6, 2.4), (0, 2.4)], 'graphit', wo=M, seiten=32, zu=False)
    drehteil([(21.1, 5.7), (20.5, 6.5)], 'team', wo=M, seiten=32, zu=False)
    if an():
        reifen(18.6, 0.36, 'licht', wo=lage((MITTE.x, MITTE.y, 7.2)), seiten=48, rund=5, schicht='licht')
        reifen(14.8, 0.4, 'licht', wo=lage((MITTE.x, MITTE.y, 2.9)), seiten=40, rund=5, schicht='licht')
    for i in range(8):
        E = M @ lage(dreh=i * 45)
        zug([((26.4, 0, 1.6), 2.3, 1.5), ((24.6, 0, 5.2), 2.0, 1.4), ((21.2, 0, 7.4), 1.8, 1.1), ((18.6, 0, 7.4), 1.7, 0.8)], 'graphit', seiten=8, eck=0.5, quer=(0, 1, 0), wo=E)
        quader((25.9, 0, 5.0), (1.8, 2.4, 2.2), 'weiss', 0.3, wo=E)
        leuchte((26.85, 0, 5.0), (0.2, 1.5, 1.1), wo=E)
        F = M @ lage(dreh=i * 45 + 22.5)
        quader((23.4, 0, 3.7), (3.4, 9.0, 1.6), 'team' if i % 2 else 'stahl+gitter', 0.2, wo=F)
        leuchte((22.1, 0, 5.2), (0.6, 8.0, 0.5), wo=F)
        quader((25.6, 0, 2.6), (1.6, 7.0, 0.7), 'gelb+warn', 0.1, wo=F, schicht='klein')
    bolzen([(MITTE.x + 17.2 * math.cos(a), MITTE.y + 17.2 * math.sin(a), 7.3) for a in (math.tau * (i + 0.5) / 24 for i in range(24))], 0.34)


def speicher():
    """Vier Speichersaeulen an der Vorderkante, mit dicken Kabeln zum Sockel."""
    for i, (x, y) in enumerate(SPEICHER):
        M = lage((x, y, 0))
        drehteil([(6.8, 0.9), (6.8, 2.2), (6.0, 3.0), (0, 3.0)], 'graphit', wo=M, seiten=20, fase=0.12)
        ganz = an() or i != 1
        if ganz:
            if an():
                drehteil([(3.9, 4.4), (3.9, 11.6)], 'plasma', wo=M, seiten=20, zu=False)
            else:
                drehteil([(3.7, 4.4), (3.7, 11.6)], 'schwarz', wo=M, seiten=20, zu=False)
            drehteil([(5.4, 11.4), (5.4, 13.4), (4.2, 15.0), (2.4, 15.4), (2.4, 16.4), (0, 16.4)], 'weiss', wo=M, seiten=20, fase=0.15)
            drehteil([(5.52, 12.0), (5.52, 12.9)], 'team', wo=M, seiten=20, zu=False)
            for z in (5.8, 8.0, 10.2):
                reifen(4.3, 0.42, 'kupfer', wo=M @ Matrix.Translation((0, 0, z)), seiten=22, rund=6, schicht='klein')
            for j in range(4):
                quader((4.9, 0, 8.0), (1.0, 1.5, 8.0), 'hell', 0.2, wo=M @ lage(dreh=j * 90 + 45))
            if an():
                kugel((0, 0, 17.2), 0.95, 'licht', 12, 8, wo=M, schicht='licht')
        else:
            drehteil([(4.4, 3.4), (4.0, 7.0), (4.4, 7.4), (3.4, 6.2), (3.2, 3.4)], 'weiss', wo=M, seiten=11, a0=40, a1=270)
        drehteil([(5.2, 2.8), (5.2, 4.8), (4.4, 5.2), (0, 5.2)], 'weiss', wo=M, seiten=20, fase=0.12)
        z = Vector((MITTE.x, MITTE.y, 0))
        r = (Vector((x, y, 0)) - z).normalized()
        ende = z + r * 26.0
        schlauch([(x - 5.8, y, 2.6), (x - 9.0, y, 2.0), (ende.x + 2.6, ende.y, 2.0), (ende.x - 1.0, ende.y, 3.4)], 0.95, 'schwarz' if i % 2 else 'kupfer', seiten=8, unterteilt=5)


def leitstand():
    """Hinten links: gestuftes Haus mit Fensterband und Antennen."""
    x0, x1, y0, y1 = -61.0, -29.0, 3.0, 34.5
    m, n = (x0 + x1) / 2, (y0 + y1) / 2
    quader((m, n, 6.2), (x1 - x0, y1 - y0, 10.8), 'hell', 0.6)
    quader((m, n, 1.8), (x1 - x0 + 1.4, y1 - y0 + 1.4, 1.9), 'graphit', 0.3)
    for i in range(4):
        y = y0 + 4.0 + i * 7.85
        quader((x1 + 0.3, y, 6.4), (1.2, 5.8, 7.0), 'weiss' if i % 2 else 'graphit', 0.3)
        quader((x1 + 1.0, y, 5.4), (0.4, 4.2, 3.8), 'team' if i % 2 else 'stahl+gitter', 0.1)
        leuchte((x1 + 1.0, y, 9.0), (0.3, 4.4, 0.7))
        x = x0 + 4.0 + i * 8.0
        quader((x, y0 - 0.3, 6.4), (6.0, 1.2, 7.0), 'graphit' if i % 2 else 'weiss', 0.3)
        quader((x, y0 - 1.0, 5.4), (4.4, 0.4, 3.8), 'stahl+gitter' if i % 2 else 'team', 0.1)
        leuchte((x, y0 - 1.0, 9.0), (4.6, 0.3, 0.7))
    for x, y in ((x0, y0), (x0, y1), (x1, y0), (x1, y1)):
        quader((x, y, 6.6), (3.0, 3.0, 11.8), 'graphit', 0.4)
    # Obergeschoss: achteckige Warte mit umlaufendem Fenster
    M = lage((m + 2, n, 0), 22.5)
    drehteil([(14.6, 11.4), (14.6, 12.8), (13.4, 13.4), (0, 13.4)], 'graphit', wo=M, seiten=8, fase=0.2)
    drehteil([(12.4, 13.2), (13.4, 18.4), (0, 18.4)], 'schwarz', wo=M, seiten=8)
    c = math.cos(math.pi / 8)
    for i in range(8):
        F = M @ lage(dreh=i * 45 + 22.5) @ Matrix.Translation((12.95 * c, 0, 15.8)) @ Matrix.Rotation(math.radians(11), 4, 'Y')
        for j in (-1, 0, 1):
            leuchte((0, j * 3.0, 0), (0.3, 2.6, 3.4), wo=F)
        quader((12.9, 0, 15.8), (1.0, 0.9, 5.4), 'weiss', 0.15, wo=M @ lage(dreh=i * 45) @ Matrix.Translation((0.2, 0, 0)))
    drehteil([(14.4, 18.2), (15.0, 19.4), (13.6, 20.8), (8.0, 21.8), (0, 21.8)], 'weiss', wo=M, seiten=8, fase=0.25)
    drehteil([(8.6, 21.5), (8.6, 22.3), (0, 22.3)], 'team', wo=M, seiten=8, fase=0.12)
    if an():
        reifen(11.3, 0.3, 'licht', wo=lage((m + 2, n, 21.3)), seiten=8, rund=5, schicht='licht')
    # Antennenmast und Schuesseln
    walze((m + 2, n, 22.0), (m + 2, n, 33.0), 0.6, 'stahl', 0.18, 8)
    for z in (25, 28, 31):
        quader((m + 2, n, z), (5.2 - (z - 25) * 0.5, 0.4, 0.4), 'stahl', 0, schicht='klein')
    if an():
        kugel((m + 2, n, 33.4), 0.7, 'licht', 10, 6, schicht='licht')
    for x, y, r, d in ((x0 + 4.2, y0 + 4.2, 3.4, -60), (x1 - 3.4, y1 - 4.0, 2.8, 20)):
        S = lage((x, y, 11.6), d)
        drehteil([(1.2, 0), (1.2, 1.6), (0, 1.6)], 'graphit', wo=S, seiten=10, schicht='klein')
        D = S @ Matrix.Translation((0.4, 0, 4.0)) @ Matrix.Rotation(math.radians(48), 4, 'Y')
        drehteil([(0, 0), (r * 0.6, 0.35), (r, 1.2), (r - 0.15, 1.35), (r * 0.6, 0.6), (0, 0.25)], 'weiss', wo=D, seiten=20, zu=False)
        walze(S @ Vector((0, 0, 1.4)), D @ Vector((0, 0, 0)), 0.5, 'stahl', seiten=8, schicht='klein')
        walze(D @ Vector((0, 0, 0.2)), D @ Vector((0, 0, r * 0.8)), 0.14, 'stahl', seiten=6, schicht='klein')
        if an():
            kugel((0, 0, r * 0.85), 0.35, 'licht', 8, 6, wo=D, schicht='licht')


def kuehlhalle():
    """Vorn links: niedrige Halle mit zwei grossen Lueftern und Kuehlleitungen zur Knospe."""
    x0, x1, y0, y1, h = -61.0, -25.0, -33.0, -7.5, 9.0
    m, n = (x0 + x1) / 2, (y0 + y1) / 2
    b = (y1 - y0) / 2
    prisma([(-b, 0.9), (b, 0.9), (b, h - 2.8), (b - 2.6, h), (-b + 2.6, h), (-b, h - 2.8)], x0, x1, 'hell', 0.4, wo=Matrix.Translation((0, n, 0)))
    for i in range(5):
        x = x0 + 3.6 + i * 7.2
        quader((x, y0 - 0.1, 3.8), (5.6, 1.0, 4.8), 'weiss' if i % 2 else 'graphit', 0.25)
        quader((x, y0 - 0.7, 3.4), (4.0, 0.4, 2.6), 'team' if i % 2 else 'stahl+gitter', 0.1)
        leuchte((x, y0 - 0.7, 5.6), (4.4, 0.3, 0.5))
    for i in range(3):
        y = y0 + 4.4 + i * 8.35
        quader((x1 + 0.2, y, 4.2), (1.0, 6.4, 5.6), 'graphit' if i == 1 else 'weiss', 0.25)
        quader((x1 + 0.8, y, 3.8), (0.4, 4.6, 3.0), 'gelb+warn' if i == 1 else 'team', 0.1)
        leuchte((x1 + 0.8, y, 6.2), (0.3, 4.8, 0.5))
    for i, x in enumerate((m - 9.0, m + 7.0)):
        quader((x, n, h + 0.3), (15.0, 17.0, 0.9), 'graphit', 0.25)
        luefter(lage((x, n, h + 0.6)), f'FAN{i + 1:02d}', 6.8)
        for s in (1, -1):
            quader((x + s * 6.2, n - s * 6.8, h + 1.2), (2.0, 2.0, 1.4), 'stahl', 0.15, schicht='klein')
    for i, y in enumerate((-20.5, -15.0, -9.6)):
        schlauch([(x1 - 1.0, y, 7.2), (x1 + 3.0, y, 7.0), (x1 + 6.0, y + 2, 4.0), (-16.4 + i * 0.5, y * 0.8 + 1.0, 4.0)], 1.05, 'kupfer' if i == 1 else 'stahl', seiten=8, unterteilt=5)


def umfeld():
    kiste(-20.6, 28.0, 4.2, 10, 1.2)
    kiste(-14.6, 30.0, 3.2, -14, 1.2, 'team')
    kiste(-20.0, 22.4, 2.8, 30, 1.2)
    for x in (24.0, 30.4, 36.8):                               # liegende Tanks an der Rueckseite
        walze((x, 26.0, 4.0), (x, 34.4, 4.0), 2.6, 'weiss', seiten=16)
        for y in (27.6, 32.8):
            quader((x, y, 2.0), (4.2, 1.2, 2.4), 'graphit', 0.15, schicht='klein')
        leuchte((x, 25.9, 4.0), (1.4, 0.2, 1.4))
    for v in (-1, 1):                                          # Schaltschraenke vor dem Sockel
        quader((8 + v * 12, -33.0, 3.0), (7.4, 2.8, 4.0), 'hell', 0.3)
        quader((8 + v * 12, -34.6, 2.9), (5.4, 0.4, 2.2), 'team', 0.08)
        leuchte((8 + v * 12, -34.5, 4.4), (5.4, 0.3, 0.4))


def baue(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden, schnee)
    basis()
    sockel()
    speicher()
    leitstand()
    kuehlhalle()
    umfeld()
    if schaden == 2:
        k.truemmer((-22, 44, -34, 34), 50, 1.4, gross=2.6)
    for n, p in dict(SMOKE01=(-43, 19, 22), SMOKE02=(49, -8, 9), SMOKE03=(-43, -20, 11), FIRE01=(20, -20, 6), FIRE02=(-34, 24, 13), SPARK01=(49, 7, 15), SPARK02=(8, -26, 6)).items():
        knochen(n, p)


# ---- Knospe und Kreisel ----------------------------------------------------------------------------------------------
UMRISS = [(17.6, 7.6), (18.4, 12.5), (17.2, 18.5), (13.6, 24.6), (8.0, 29.4), (1.2, 32.0)]      # (Abstand, Hoehe) eines geschlossenen Blatts


def blatt(i):
    """Ein Panzerblatt, offen gezeichnet; Knochen BLATTxx im Scharnier."""
    n = f'BLATT{i + 1:02d}'
    W = lage((MITTE.x, MITTE.y, 0), i * 45)
    ort = W @ Vector((SCHARNIER[0], 0, SCHARNIER[1]))
    knochen(n, ort)
    F = Matrix.Translation(ort) @ lage(dreh=i * 45) @ Matrix.Rotation(math.radians(AUF), 4, 'Y') @ Matrix.Translation((-SCHARNIER[0], 0, -SCHARNIER[1]))
    kurz = 4 if not an() and i in (2, 6) else len(UMRISS)      # abgerissene Spitzen
    U = UMRISS[:kurz]
    t = math.tan(math.radians(22.5)) * 0.985

    def schale(rein, dicke, breit, art, a=0, b=None, fase=0.14, **g):
        if len(U[a:b]) < 2:                                    # abgerissen
            return
        bm = bmesh.new()
        L = []
        for r, z in U[a:b]:
            v = Vector((r, 0, z - 9.0)).normalized()
            for d in (rein, rein + dicke):
                rr, zz = r - v.x * d, z - v.z * d
                y = max(0.12, r * t * breit)
                L.append([bm.verts.new(F @ Vector((rr, s * y, zz))) for s in (1, -1)])
        P = [(L[2 * j], L[2 * j + 1]) for j in range(len(L) // 2)]
        for (o0, i0), (o1, i1) in zip(P, P[1:]):
            bm.faces.new((o0[0], o1[0], o1[1], o0[1]))
            bm.faces.new((i0[0], i0[1], i1[1], i1[0]))
            bm.faces.new((o0[0], i0[0], i1[0], o1[0]))
            bm.faces.new((o0[1], o1[1], i1[1], i0[1]))
        for o, e in (P[0], P[-1]):
            bm.faces.new((o[0], o[1], e[1], e[0]))
        k.teil(bm, art, fase=fase, knochen=n, **g)
    schale(0.0, 1.1, 1.0, 'weiss' if i % 2 else 'hell')
    schale(-0.32, 0.5, 0.62, 'team', 1, 3, 0.08)               # Feld in Hausfarbe
    schale(-0.30, 0.5, 0.60, 'graphit', 3, 5, 0.08, schicht='klein')
    schale(1.0, 0.45, 0.80, 'graphit', 0, 5, 0.06, schicht='klein')
    if an():
        schale(-0.42, 0.3, 0.10, 'licht', 1, 5, 0, schicht='licht')         # Lichtnaht aussen
    # Innenseite: kleine Strahler in Reihen; aussen Querrippen an den Knicken
    for (r0, z0), (r1, z1) in zip(U, U[1:]):
        hoch = Vector((r1 - r0, 0, z1 - z0))
        w = math.atan2(hoch.x, hoch.z)
        for f in (0.3, 0.72):
            r, z = r0 + (r1 - r0) * f, z0 + (z1 - z0) * f
            br = r * t * 0.62
            G = F @ Matrix.Translation((r, 0, z)) @ Matrix.Rotation(w, 4, 'Y')
            m = 3 if br > 3.4 else 2 if br > 1.8 else 1
            for j in range(m):
                y = (j - (m - 1) / 2) * 2 * br / m
                g = (0.3, 2 * br / m - 0.7, hoch.length * 0.42 - 0.6)
                if g[1] > 0.4:
                    quader((-1.62, y, 0), g, 'licht' if an() else 'schwarz', 0, wo=G, knochen=n, schicht='licht' if an() else 'klein')
    for (r, z) in U[1:-1]:
        v = Vector((r, 0, z - 9.0)).normalized()
        G = F @ Matrix.Translation((r, 0, z)) @ Matrix.Rotation(-math.asin(v.z), 4, 'Y')
        quader((0.25, 0, 0), (0.9, 2 * r * t * 0.86, 0.9), 'graphit', 0.12, wo=G, knochen=n, schicht='klein')
        for e in (1, -1):
            quader((0.55, e * r * t * 0.72, 0), (0.7, 0.9, 1.5), 'stahl', 0.12, wo=G, knochen=n, schicht='klein')
    walze(F @ Vector((SCHARNIER[0], -5.4, SCHARNIER[1] - 0.2)), F @ Vector((SCHARNIER[0], 5.4, SCHARNIER[1] - 0.2)), 0.95, 'stahl', seiten=10, knochen=n, schicht='klein')
    for s in (1, -1):
        quader((SCHARNIER[0] + 0.5, s * 4.0, SCHARNIER[1] + 1.4), (1.6, 1.4, 3.0), 'graphit', 0.2, wo=F, knochen=n, schicht='klein')


def kern():
    """Hubsaeule mit Kreisel: drei Ringe in drei Achsen um einen Plasmaball."""
    c = MITTE
    M = Matrix.Translation(c)
    knochen('SAEULE', (c.x, c.y, 2.4))
    g = dict(knochen='SAEULE')
    drehteil([(9.0, 2.6), (9.0, 4.2), (7.6, 5.4), (0, 5.4)], 'graphit', wo=M, seiten=24, fase=0.15, **g)
    drehteil([(4.2, 5.2), (3.4, 7.0), (3.0, 11.0), (4.4, 12.4), (4.4, 13.0), (0, 13.0)], 'weiss', wo=M, seiten=20, fase=0.12, **g)
    if an():
        for z in (6.9, 8.4, 9.9):
            reifen(3.35, 0.3, 'licht', wo=M @ Matrix.Translation((0, 0, z)), seiten=24, rund=5, schicht='licht', **g)
    for i in range(4):
        W = M @ lage(dreh=i * 90 + 45)
        walze(W @ Vector((7.0, 0, 5.0)), W @ Vector((3.8, 0, 11.6)), 0.6, 'kupfer', seiten=8, schicht='klein', **g)
    O = Matrix.Translation((c.x, c.y, KERN))
    knochen('BALL', (c.x, c.y, KERN), 'SAEULE')
    kugel((0, 0, 0), 4.6, 'plasma' if an() else 'schwarz', 28, 16, wo=O, knochen='BALL')
    lagen = (Matrix(), Matrix.Rotation(math.radians(90), 4, 'X'), Matrix.Rotation(math.radians(90), 4, 'Y'))
    for i, (r, L) in enumerate(zip((10.6, 8.7, 6.9), lagen)):
        if not an() and i == 0:
            continue
        n = f'RING{i + 1:02d}'
        knochen(n, (c.x, c.y, KERN), 'SAEULE')
        W = O @ L
        h = 0.95 - i * 0.12
        drehteil([(r - 1.0, -h), (r, -h), (r + 0.4, 0), (r, h), (r - 1.0, h), (r - 1.0, -h)], 'weiss' if i != 1 else 'hell', wo=W, seiten=40, knochen=n)
        for j in range(8):
            V = W @ lage(dreh=j * 45)
            quader((r - 0.2, 0, 0), (1.6, 2.2, 2 * h + 0.7), 'graphit' if j % 2 else 'team', 0.15, wo=V, knochen=n, schicht='klein')
            if an():
                quader((r + 0.65, 0, 0), (0.12, 1.4, 0.8), 'licht', 0, wo=V, knochen=n, schicht='licht')
                quader((r - 1.05, 0, 0), (0.12, 1.4, 0.8), 'licht', 0, wo=V, knochen=n, schicht='licht')


def knospe():
    for i in range(8):
        blatt(i)
    kern()


def knospe_auf():
    n = 91
    A = [('SAEULE', k.w.ANIM_CHANNEL_Z, verlauf(n, (0, -37.0), (22, -37.0), (88, 0.0)))]
    for i in range(8):
        w = math.radians(i * 45)
        v = (i % 2) * 5                                         # jedes zweite Blatt etwas spaeter
        A.append((f'BLATT{i + 1:02d}', k.w.ANIM_CHANNEL_Q, [q((-math.sin(w), math.cos(w), 0), -a) for a in verlauf(n, (0, AUF), (3 + v, AUF), (52 + v, 0.0))]))
    return n, A


def kreisel():
    n = BILDER
    Q = k.w.ANIM_CHANNEL_Q
    dreh = lambda achse, runden: [q(achse, 360.0 * runden * b / (n - 1)) for b in range(n)]
    A = [('RING02', Q, dreh((0, 0, 1), 3)), ('RING03', Q, dreh((1, 0, 0), -4)), ('BALL', Q, dreh((0, 0, 1), 1))]
    return n, ([('RING01', Q, dreh((0.6, 0.8, 0), 2))] if an() else []) + A


if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:]
    if arg[1] in ('knospe', 'kreisel'):
        schaden = int(arg[2])
        e = ('', 'D', 'E')[schaden]
        os.makedirs(arg[0], exist_ok=True)
        k.neu(schaden)
        knospe()
        A = knospe_auf() if arg[1] == 'knospe' else kreisel()
        tex = 'JGMAEK' + e
        k.schreibe({'knospe': 'JGMAEK', 'kreisel': 'JGMAER'}[arg[1]] + e, arg[0], tex, tex + 'g', int(arg[3]) if len(arg) > 3 else 1024, int(arg[4]) if len(arg) > 4 else 24, A, plasmatex='JGMAEGp')
        if len(arg) > 5:
            if len(arg) > 6:
                stelle(A, float(arg[6]))
            k.schau(arg[5], tex, tex + 'g', arg[0], abstand=190, winkel=-45, neig=38, hoehe=14)
    else:
        k.haupt('JGMAEG', baue, lambda: (BILDER, teile.dreher(('FAN01', 'FAN02'), BILDER, 3)), dict(abstand=265, winkel=-45, neig=38, hoehe=9))
