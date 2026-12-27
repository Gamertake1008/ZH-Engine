"""Zweiter Teil der Gebaeude des Superwaffengenerals: Flugplatz, Strategiezentrum mit Schlachtplaenen, Partikelkanone, EMP-Patriot, Nachschub, Abwurfzone.

Aufgerufen ueber festung.py. Masse in Bauweite: G mal so gross wie im Spiel. Orte und Wege (Rollbahnen, Docks, Schaechte) stehen genau wie im Original.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mercer'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flugplatz as fp  # noqa: E402
import strategiezentrum as sz  # noqa: E402
import teile  # noqa: E402
from lager import *  # noqa: E402,F401,F403
from lager import QUER, Matrix, Satz, Vector, abspann, aggregat, an, bmesh, boden, block, bogen, container, dach, drehluefter, dreher, drehteil, f, faesser, fassade, flutlicht, gittermast, haus, hin, k, klima, knochen, kugel, lage, leuchte, luefter, math, quader, random, rohrleitung, sandhaufen, schrift, seite, sperre, tarnnetz, walze, wall, wand, zelt, ende, schuettkorb  # noqa: E402

G = 2.5


def weit(bewegung):
    """Bewegung aus ../mercer (Spielmass) in Bauweite: Beim Schreiben werden alle Wege mit verkleinert."""
    def neu():
        n, K = bewegung()
        return n, [(kn, art, w if art == k.w.ANIM_CHANNEL_Q else [x * G for x in w]) for kn, art, w in K]
    return neu


# ---------------------------------------------------------------- Flugplatz
def shelter(W, b, l, h, tb, th, nr):
    """Gepanzerter Flugzeugbunker: Tor bei x = 0 nach +x, l nach hinten; b halbe Breite, tb/th Torbreite und -hoehe."""
    n = 5
    r = h / b
    for i in range(n):
        if not an() and (i + nr) % 4 == 1:
            continue
        bogen(W @ lage((-(i + 0.5) * l / n, 0, 0.8)), l / n - 1, b, r, 5, 'weiss' if (i + nr) % 2 else 'hell', 16, fase=0.3)
        bogen(W @ lage((-(i + 1) * l / n + 1, 0, 0.8)), 3.4, b + 1.4, r, 3, 'graphit', 16, fase=0.2, schicht='klein')
    for v in (1, -1):                                           # angeschuettete Seiten
        sandhaufen(W @ lage((-l / 2, v * (b + 2), 0.4)), l * 0.96, 15, 7, nr * 3 + v, 8, 0.8)
    R = Matrix.Diagonal((1, 1, r, 1)) @ Matrix.Rotation(math.radians(90), 4, 'Y')
    drehteil([(0, -l + 1), (b - 3, -l + 1), (b - 3, -l + 4), (0, -l + 4), (0, -l + 1)], 'hell', wo=W @ lage((0, 0, 0.8)) @ R, seiten=16, a0=90, a1=270)
    # Stirn: Pfeiler, Sturz, Feld in Hausfarbe
    s = b - tb / 2
    for v in (1, -1):
        quader((-1.5, v * (tb / 2 + s / 2 + 1), th / 2 + 1), (8, s + 3, th + 1.4), 'weiss', 0.6, wo=W)
        quader((2.8, v * (tb / 2 + s / 2 + 1), 3.4), (1.6, s + 3, 6), 'gelb+warn', 0.3, wo=W)
        leuchte((2.9, v * (tb / 2 + 1.0), th * 0.55), (0.5, 0.8, th * 0.6), wo=W)
    quader((-1.0, 0, th + 4.4), (8, 2 * b - 4, 7.6), 'graphit', 0.5, wo=W)
    quader((3.2, 0, th + 4.0), (0.5, tb, 3.2), 'gelb+warn', 0, wo=W, schicht='klein')
    block_h = max(4.0, h - th - 9)
    quader((-1.6, 0, th + 8 + block_h / 2), (5, b * 1.1, block_h), 'hell', 0.4, wo=W)
    quader((1.2, 0, th + 8.4 + block_h / 2), (0.8, b * 0.66, block_h * 0.6), 'team', 0.15, wo=W)
    klima(W @ lage((-l * 0.5, 0, h + 0.6)), (14, 11, 6))


def flugplatz(schaden=0, schnee=0):
    k.neu(schaden, schnee)
    for n, (x, y, a) in fp.WEGE.items():
        knochen(n, (x * G, y * G, 0), dreh=a)
    S, R = Satz(schicht='klein'), random.Random(9)
    quader((0, 0, 0.1), (562, 370, 0.2), 'sack', 0)
    # Rollfeld aus grossen Platten, darauf die zwei Startbahnen
    for i in range(10):
        for j in range(5):
            x, y = -258 + i * 57 + 1.5, -166 + j * 37.4
            if not an() and R.random() < 0.08:
                continue
            quader((x, y, 0.5 + R.uniform(-0.08, 0.08)), (56, 36.6, 0.8), 'beton', 0.15)
    for i in range(7):
        for j in range(4):
            quader((-232 + i * 48, 38 + j * 37.4, 0.5 + R.uniform(-0.08, 0.08)), (47, 36.6, 0.8), 'beton', 0.15) if an() or R.random() > 0.1 else None
    for y in fp.BAHN:
        for i in range(8):
            quader((-160 + i * 60.4, y * G, 1.0), (59.8, 68, 0.4), 'graphit', 0.05)
        for i in range(15):
            quader((-150 + i * 29, y * G, 1.26), (15, 1.8, 0.2), 'weiss', 0, schicht='klein')
        for v in (1, -1):
            quader((52, y * G + v * 30, 1.26), (428, 1.2, 0.2), 'weiss', 0, schicht='klein')
            for i in range(8):                                  # Schwellenmarken
                quader((248, y * G + v * (4 + i * 3.2), 1.26), (24, 1.6, 0.2), 'weiss', 0, schicht='klein') if i < 8 else None
            if an():
                for i in range(9):
                    quader((-150 + i * 51, y * G + v * 33, 1.5), (2.4, 1.2, 0.7), 'licht', 0, schicht='licht')
    for x in (-21.06, 9.51):                                    # Rollwege zu den oberen Hangars
        quader((x * G, 53, 1.0), (68, 98, 0.4), 'graphit', 0.05)
        quader((x * G, 53, 1.26), (1.4, 90, 0.2), 'gelb', 0, schicht='klein')
    # Hangars
    for i, (W, hb, l, hw, hd, tb, th) in enumerate(fp.HANGARS):
        O = Matrix.Translation(W.translation * G) @ W.to_3x3().to_4x4()
        shelter(O, hb * G - 1, l * G, hd * G, tb * G, th * G, i)
        schrift(f'0{i + 1}', O @ wand((3.6, 0, th * G + 12), 0), 9, 'schwarz')
    # Kontrollturm: Panzersockel, Schaft, verglaste Kanzel, drehendes Radar
    tx, ty = fp.TURM.x * G, fp.TURM.y * G
    haus(tx - 58, tx + 26, ty - 46, ty + 40, 0.8, 30, 4, ein=3)
    dach(tx - 52, tx + 18, ty - 42, ty + 34, 31, 6, 0.8, 24, lambda x, y: math.hypot(x - tx, y - ty) < 26)
    M = lage((tx, ty, 0)) if an() else lage((tx, ty, 0)) @ Matrix.Rotation(math.radians(7), 4, 'X')
    drehteil([(19, 30), (15, 38), (13, 84), (17, 90), (0, 90)], 'weiss', wo=M @ lage(dreh=22.5), seiten=8, fase=0.4)
    for i in range(4):
        quader((12.8, 0, 62), (2.4, 5, 42), 'hell' if i % 2 else 'graphit', 0.3, wo=M @ lage(dreh=i * 90 + 45))
    drehteil([(17, 90), (22, 93), (22, 96), (0, 96)], 'graphit', wo=M @ lage(dreh=22.5), seiten=8, fase=0.25)
    drehteil([(19, 96), (23.5, 109), (0, 109)], 'glas', wo=M @ lage(dreh=22.5), seiten=8, schicht='klein')
    for i in range(8):
        E = M @ lage(dreh=i * 45 + 22.5)
        walze(E @ Vector((19.4, 0, 96)), E @ Vector((23.9, 0, 109)), 0.9, 'hell', seiten=6, schicht='klein')
        F = M @ lage(dreh=i * 45)
        quader((22.6, 0, 111.4), (1.2, 12, 2.6), 'team' if i % 2 else 'hell', 0.15, wo=F)
        S.rohr([F @ Vector((22.4, -9, 99.6)), F @ Vector((22.4, 9, 99.6))], 0.3, 'gelb', 5)
    drehteil([(25.5, 109), (25.5, 113), (22, 115), (0, 115)], 'weiss', wo=M @ lage(dreh=22.5), seiten=8, fase=0.35)
    q = dict(knochen='RADAR') if an() else {}
    if an():
        knochen('RADAR', (tx, ty, 122))
    drehteil([(5, 115), (4, 121), (0, 121)], 'graphit', wo=M, seiten=14, schicht='klein')
    D = M @ lage((0, 0, 126))
    walze(D @ Vector((0, 0, -5)), D @ Vector((0, 0, 0)), 1.6, 'graphit', seiten=10, schicht='klein', **q)
    for i in range(-3, 4):
        quader((-1.6 + 0.36 * i * i, i * 5.4, 1), (1.4, 5.6, 10), 'hell', 0.2, wo=D, schicht='klein', **q)
    walze(D @ Vector((0, 0, -2)), D @ Vector((9, 0, 2)), 0.7, 'stahl', seiten=6, schicht='klein', **q)
    S.antenne(M @ hin(-14, 10, 115), 34)
    S.antenne(M @ hin(-14, -12, 115), 26)
    # Hubschrauberplatz
    H = lage((66.68 * G, 41.58 * G, 0.6))
    drehteil([(60, 0), (60, 0.8), (0, 0.8)], 'graphit', wo=H @ lage(dreh=22.5), seiten=8)
    drehteil([(44, 0.95), (48, 0.95)], 'weiss', wo=H, seiten=40, zu=False, schicht='klein')
    for p, g in (((0, 16), (42, 7)), ((0, -16), (42, 7)), ((0, 0), (7, 26))):
        quader((*p, 0.9), (*g, 0.3), 'weiss', 0, wo=H, schicht='klein')
    for i in range(8):
        a = math.radians(i * 45)
        quader((55 * math.cos(a), 55 * math.sin(a), 1.4), (2, 2, 1.2), 'licht' if an() else 'schwarz', 0, wo=H, schicht='licht' if an() else 'klein')
    # Tanklager, Bombenpaletten, Netz
    for i in range(3):
        y = 34 + i * 17
        M = lage((254, y, 0.8)) if False else lage((92, 150 - i * 16, 0.8))
        walze(M @ Vector((-22, 0, 8)), M @ Vector((22, 0, 8)), 6.6, 'weiss' if i % 2 else 'hell', seiten=18)
        for x in (-14, 0, 14):
            walze(M @ Vector((x - 0.6, 0, 8)), M @ Vector((x + 0.6, 0, 8)), 6.9, 'team' if x == 0 else 'graphit', seiten=18, schicht='klein')
            quader((x, 0, 1.8), (2.4, 12, 3.6), 'graphit', 0.15, wo=M, schicht='klein')
        S.rohr([M @ Vector(p) for p in ((0, 0, 14.6), (0, 0, 17), (-26, 0, 17), (-26, 0, 1))], 0.6, 'stahl', 7, 2)
    for i in range(3):
        W = lage((-62 + i * 26, 170, 0.8), 90) if False else lage((252, 60 + i * 26, 0.8), 4 * i)
        quader((0, 0, 1), (26, 13, 1.6), 'holz', 0.1, wo=W, schicht='klein')
        for j in range(3):
            T = W @ lage((0, (j - 1) * 4.2, 3.8)) @ QUER
            drehteil([(0, -11), (1.0, -10), (1.9, -5), (1.9, 6), (1.2, 10), (0, 11.4)], 'plane', wo=T, seiten=10, schicht='klein')
            for w in (0, 90):
                quader((0, 0, -9.4), (4.4, 0.3, 3.0), 'graphit', 0, wo=T @ lage(dreh=w + 45), schicht='klein')
    tarnnetz([(236, 128), (272, 128), (272, 48), (236, 48)], 30, 7)
    aggregat(lage((236, 154, 0.8)))
    faesser(lage((258, 150, 0.9)), 9, 6)
    wall([(278, 182), (278, 20)], saat=6)
    wall([(210, 182), (60, 182)][::-1], saat=7)
    wall([(-278, 180), (-278, 20)][::-1], saat=8)
    wall([(-278, 182), (-100, 182)], saat=9)
    for x, y, a in ((270, 6, 180), (-268, 14, 0), (56, 176, -90), (-262, -178, 60)):
        flutlicht(x, y, a, 48)
    S.fertig()
    abspann((-250, 250, -170, 40), 50, dict(SMOKE01=(-235, -122, 54), SMOKE02=(tx, ty, 100 if schaden < 2 else 60), SMOKE03=(24, 140, 46), FIRE01=(-225, -36, 46), FIRE02=(-52, 145, 38),
                                            SPARK01=(tx + 20, ty - 10, 60), SPARK02=(-185, -78, 34)))


def flug_tor(n):
    W, hb, l, hw, hd, tb, th = fp.HANGARS[n]
    teile.rolltor(-0.7 * G, 0, (tb + 0.3) * G, th * G, fp.FELDER, wo=Matrix.Translation(W.translation * G) @ W.to_3x3().to_4x4())


def flug_warnlicht():
    for n, (W, hb, l, hw, hd, tb, th) in enumerate(fp.HANGARS):
        p = Matrix.Translation(W.translation * G) @ W.to_3x3().to_4x4() @ Vector((3.4, 0, hd * G + 2))
        knochen(f'WARN{n + 1:02d}', p)
        drehteil([(0, -3), (3.6, -3), (3.6, 1), (2.6, 3.2), (0, 4), (0, -3)], 'licht', wo=lage(p), seiten=8, a0=-65, a1=65, schicht='licht', knochen=f'WARN{n + 1:02d}')


# ---------------------------------------------------------------- Strategiezentrum
def strategie(schaden=0, schnee=0):
    k.neu(schaden, schnee)
    S = Satz(schicht='klein')
    c, r_ = sz.SCHACHT * G, sz.RADAR * G
    lx, ly = sz.LX * G, sz.LY * G
    boden(310, 220, 44, lambda x, y: False)
    for v in (1, -1):                                           # Schlitz, aus dem der Panzerwall kommt
        quader((0, v * sz.WY * G, 1.1), (2 * sz.WX * G + 6, 6.4, 0.4), 'schwarz', 0, schicht='klein')
        quader((v * sz.WX * G, 0, 1.1), (6.4, 2 * sz.WY * G - 6, 0.4), 'schwarz', 0, schicht='klein')
        for w in (-5.4, 5.4):
            for i in range(10):
                quader((-sz.WX * G + (i + 0.5) * sz.WX * G / 5, v * (sz.WY * G + w), 1.4), (sz.WX * G / 5 - 0.8, 3.6, 1.8), 'gelb+warn' if i % 5 == 2 else 'stahl', 0.2, schicht='klein')
            for i in range(6):
                quader((v * (sz.WX * G + w), -sz.WY * G + 6 + (i + 0.5) * (2 * sz.WY * G - 12) / 6, 1.4), (3.6, (2 * sz.WY * G - 12) / 6 - 0.8, 1.8), 'gelb+warn' if i % 4 == 1 else 'stahl', 0.2, schicht='klein')
    # Lagezentrum: Bunker in zwei Stufen, darauf die Radarkuppel
    haus(-6, 96, -8, 88, 0.8, 34, 3, ein=6)
    haus(6, 84, 4, 78, 34, 18, 5, 'hell', 4, arten='luft tafel team kasten', bruestung=True)
    dach(10, 80, 8, 74, 52, 7, 0.9, 20, lambda x, y: math.hypot(x - 45, y - 41) < 28)
    M = lage((45, 41, 0)) if an() else lage((45, 41, -7)) @ lage((0, 0, 60)) @ Matrix.Rotation(math.radians(14), 4, 'Y') @ lage((0, 0, -60))
    drehteil([(22, 52), (21, 58), (19, 60), (0, 60)], 'graphit', wo=M, seiten=16, fase=0.25)
    KU = [(24 * math.cos(math.radians(a)), 74 + 24 * math.sin(math.radians(a))) for a in range(-36, 91, 14)]
    KU[-1] = (0.5, KU[-1][1])
    for i in range(10):                                         # Radom aus Segmenten
        if not an() and i in (2, 3, 7):
            continue
        drehteil(KU + [(max(0, r - 1.4), z - 0.4) for r, z in reversed(KU)] + [KU[0]], 'weiss' if i % 2 else 'hell', wo=M, seiten=2, a0=i * 36 + 0.7, a1=i * 36 + 35.3, fase=0.12)
    drehteil([(24.4, 72), (24.4, 75.5)], 'team', wo=M, seiten=20, zu=False)
    walze(M @ Vector((0, 0, 97)), M @ Vector((0, 0, 112)), 0.5, 'stahl', 0.2, 6, schicht='klein')
    # Panzertor nach +x
    E = wand((96, sz.DOM.y * G, 0.8), 0)
    quader((0, 11, 5), (46, 22, 14), 'hell', 0.6, wo=E)
    quader((0, 23, 7), (50, 3, 20), 'graphit', 0.4, wo=E)
    for v in (1, -1):
        S.tuer(E @ hin(v * 6.6, 10, 12.6), 12.6, 18, 'hell', glas=False)
        quader((v * 18.4, 10.6, 12.4), (6, 14, 0.9), 'team', 0.15, wo=E)
    leuchte((0, 20.6, 12.6), (20, 0.6, 0.6), wo=E)
    # Rechnerfluegel nach -x mit Kuehltechnik und Antennenfeld
    haus(-138, -12, 10, 88, 0.8, 30, 9, 'hell', 4, seiten=(90, 180, 270))
    dach(-132, -44, 16, 82, 31, 13, 0.85, 24, lambda x, y: x > -96 and y > 44)
    drehluefter('FAN01', (-84, 64, 31), 12)
    drehluefter('FAN02', (-56, 64, 31), 12)
    for x, y, g, a in ((-30, 30, 1.0, -60), (-28, 66, 1.3, -40)):
        T = lage((x, y, 31), a)
        drehteil([(7, 0), (6, 3), (0, 3)], 'graphit', wo=T, seiten=12, fase=0.15)
        walze(T @ Vector((0, 0, 0)), T @ Vector((0, 0, 11 * g)), 1.7, 'stahl', 1.3, 10, schicht='klein')
        B = T @ lage((0, 0, 12 * g)) @ Matrix.Rotation(math.radians(50 if an() else 108), 4, 'Y')
        P = [(q * g, 1 + q * q / 26 * g) for q in (0.4, 4, 8, 11, 13)]
        drehteil(P + [(q, h - 0.8) for q, h in reversed(P)] + [P[0]], 'weiss', wo=B, seiten=22)
        for i in range(3):
            w = math.tau * i / 3
            S.rohr([B @ Vector((10 * g * math.cos(w), 10 * g * math.sin(w), P[3][1])), B @ Vector((0, 0, 14 * g))], 0.35, 'stahl', 5)
        S.dreh(B, [(1.4, 13 * g), (1.4, 15 * g), (0, 15.6 * g)], 'graphit', 10)
    for x, y, h in ((-132, 82, 46), (-108, 82, 34), (-132, 16, 38)):
        S.antenne(hin(x, y, 31), h)
    # Geschuetzschacht; die Luken gehoeren zu den Schlachtplan-Modellen
    for v in (1, -1):
        block(*sorted((c.x + v * (lx + 0.8), c.x + v * (lx + 24))), c.y - ly - 6, c.y + ly + 6, 0.8, 13, 'weiss', 2)
        fassade(wand((c.x + v * (lx + 24), c.y, 0.8), 0 if v > 0 else 180, 8), 2 * ly + 6, 12, 5 + v, 'team luft', S=S)
        quader((c.x, c.y + v * (ly + 3), 6.9), (2 * lx + 3, 4.4, 12.6), 'hell', 0.4)
        quader((c.x, c.y + v * (ly + 2.4), 13.4), (2 * lx, 2.2, 0.5), 'gelb+warn', 0, schicht='klein')
        for i in range(4):
            S.gitter(wand((c.x + (i - 1.5) * 15, c.y + v * (ly + 5.3), 6.6), 90 * v), 9, 6, 7, 'stahl')
    quader((c.x, c.y, 1.1), (2 * lx, 2 * ly, 0.4), 'schwarz', 0)
    # Radarturm, oben offen: der Mast faehrt als eigenes Modell aus
    M = lage((r_.x, r_.y, 0), 22.5)
    rt = sz.RT * G
    drehteil([(35, 0.8), (33, 7), (0, 7)], 'beton', wo=M, seiten=8, fase=0.3)
    drehteil([(29.5, 7), (26, rt - 5), (28, rt - 3), (28, rt), (18.5, rt), (18.5, 7)], 'weiss', wo=M, seiten=8, fase=0.35, zu=False)
    drehteil([(18.4, 7.6), (0, 7.6)], 'schwarz', wo=M, seiten=8)
    for i in range(8):
        a = math.radians(i * 45)
        fassade(wand((r_.x + 27.2 * math.cos(a), r_.y + 27.2 * math.sin(a), 7), i * 45, 6), 19, rt - 13, i, ('team', 'luft', 'tafel', 'rohr', 'kasten', 'tafel', 'team', 'luft')[i], sockel=False, S=S)
        quader((28.4, 0, rt / 2 + 2), (3.6, 4, rt - 10), 'hell', 0.4, wo=lage((r_.x, r_.y, 0), i * 45 + 22.5) @ Matrix.Rotation(math.radians(-5), 4, 'Y') @ lage((1.2, 0, 0)))
    # Umfeld
    container(lage((-112, -40, 0.8), 90), 'plane')
    container(lage((-130, -40, 0.8), 88), 'hell')
    tarnnetz([(-138, -14), (-102, -14), (-102, -88), (-138, -88)], 30, 9)
    aggregat(lage((-24, -84, 0.8), 3))
    faesser(lage((-52, -88, 0.9)), 5, 2)
    for x, y, d in ((120, 74, 10), (126, 62, -14), (118, -2, 80)):
        S.kiste(hin(x, y, 0.9, dreh=d), (10, 7, 6), 'plane')
    sperre(134, 62, 90)
    flutlicht(130, 88, -140, 40)
    flutlicht(-136, -92, 45, 40)
    S.fertig()
    abspann((-130, 130, -90, 0), 40, dict(SMOKE01=(-72, 50, 34), SMOKE02=(50, 40, 70), SMOKE03=(r_.x, r_.y, 40), FIRE01=(-70, 34, 32), FIRE02=(86, -16, 6), SPARK01=(-84, -26, 32), SPARK02=(76, 10, 48)))


def luken():
    c, lx, ly = sz.SCHACHT * G, sz.LX * G, sz.LY * G
    for n, v in (('LUKE01', 1), ('LUKE02', -1)):
        ort = (c.x - v * lx, c.y, sz.LZ * G + 0.5)
        knochen(n, ort, 'CHASSIS' if 'CHASSIS' in k.KNOCHEN else 'ROOTTRANSFORM')
        q = dict(wo=Matrix.Translation(ort) @ Matrix.Rotation(math.radians(-v * sz.LUKE), 4, 'Y'), knochen=n)
        quader((v * 16, 0, 0), (31.6, 2 * ly - 0.6, 2.2), 'hell', 0.4, **q)
        quader((v * 15, 0, 1.5), (23, 32, 1.2), 'weiss', 0.3, **q)
        quader((v * 30, 0, 1.2), (2.4, 2 * ly - 2, 0.7), 'gelb+warn', 0, schicht='klein', **q)
        quader((v * 15, 0, 2.3), (7, 21, 0.6), 'team', 0.15, **q)
        for w in (1, -1):
            quader((v * 15.6, w * 13.5, -1.6), (26, 2.6, 1.6), 'stahl', 0.2, schicht='klein', **q)
            quader((0, w * 17.5, 0), (3.6, 6, 3.6), 'graphit', 0.5, schicht='klein', **q)
        quader((v * 15.6, 0, -1.4), (22, 17, 1.2), 'stahl+gitter', 0.1, schicht='klein', **q)


def geschuetz():
    """Schwere Haubitze der Bombardierung. CHASSIS muss der erste Knochen sein: Das Spiel blendet ueber sein Netz RUMPF01A alles aus."""
    c = sz.SCHACHT * G
    A = 11.1 * G
    knochen('CHASSIS', (c.x, c.y, 3.12 * G))
    knochen('TURRET01', (c.x, c.y, 3.98 * G), 'CHASSIS')
    knochen('TURRETEL', (c.x, c.y, 10.54 * G), 'TURRET01')
    knochen('BARREL01', (c.x + 13.1 * G, c.y, A), 'TURRETEL')
    knochen('MUZZLE01', (c.x + 27 * G, c.y, A), 'BARREL01')
    C, T, E, B = (dict(knochen=n) for n in ('CHASSIS', 'TURRET01', 'TURRETEL', 'BARREL01'))
    W = lage((c.x, c.y, 0))
    quader((0, 0, 5.6), (2 * sz.LX * G - 1.6, 2 * sz.LY * G - 1.6, 3.6), 'hell', 0.5, wo=W, **C)
    for v in (1, -1):
        for w in (1, -1):
            quader((v * 25, w * 15, 7.6), (12, 13, 0.6), 'stahl+gitter', 0.1, wo=W, schicht='klein', **C)
        quader((0, v * 21, 7.6), (34, 2.2, 0.6), 'gelb+warn', 0, wo=W, schicht='klein', **C)
    drehteil([(20, 7.4), (20, 9), (18.6, 10), (0, 10)], 'graphit', wo=W, seiten=30, fase=0.15, **C)
    drehteil([(17.6, 9.8), (17, 13), (0, 13)], 'hell', wo=W, seiten=16, fase=0.3, **T)
    P = Satz('TURRET01', 'klein')
    for v in (1, -1):
        seite([(-15, 12), (13, 12), (15, 18), (8, 32), (-4, 34), (-13, 27)], *sorted((c.y + v * 11, c.y + v * 15.6)), 'weiss', 0.4, wo=lage((c.x, 0, 0)), **T)
        P.panzerplatte(W @ wand((-2, v * 15.7, 20), 90 * v), [(-8, -5), (8, -5), (6, 5), (-8, 5)], 0.8, 'team', 4.0)
        walze(W @ Vector((0, v * 15, 10.54 * G)), W @ Vector((0, v * 17.4, 10.54 * G)), 3.2, 'graphit', seiten=14, schicht='klein', **T)
        P.rohr([W @ Vector((-11, v * 8, 14)), W @ Vector((-6, v * 8, 25))], 1.2, 'stahl', 9)
    P.fertig()
    f.rumpf([(-16, 20, 8.6), (14, 20, 8.6), (19, 24, 7.6), (19, 31, 7.4), (12, 35, 7.8), (-12, 35, 8.4), (-17, 30, 8.6)], 'hell', 0.35, wo=W, **E)
    quader((-18.4, 0, A), (4, 13, 11), 'graphit', 0.5, wo=W, **E)
    quader((0, 0, 35.6), (15, 9, 1.4), 'team', 0.25, wo=W, **E)
    for w in (1, -1):
        walze(W @ Vector((6, w * 4.4, 37)), W @ Vector((28, w * 4.4, 37)), 1.8, 'graphit', seiten=12, schicht='klein', **E)
        walze(W @ Vector((28, w * 4.4, 37)), W @ Vector((40, w * 4.4, 37)), 0.9, 'stahl', seiten=10, schicht='klein', **B)
    R = W @ lage((18, 0, A)) @ QUER
    drehteil([(5, 0), (5, 12), (4.2, 13), (4.0, 28), (5.2, 29), (5.2, 35), (3.6, 36), (3.2, 43), (4.8, 43.4), (4.8, 50), (2.2, 50), (2.2, 42)], 'graphit', wo=R, seiten=22, fase=0.08, **B)
    for x in (15, 19, 23):
        drehteil([(4.7, x), (4.7, x + 1)], 'stahl', wo=R, seiten=18, zu=False, schicht='klein', **B)
    drehteil([(3.7, 37.5), (3.6, 41)], 'team', wo=R, seiten=18, zu=False, schicht='klein', **B)
    drehteil([(5.3, 32.4), (5.3, 33.2)], 'licht', wo=R, seiten=20, zu=False, schicht='licht', **B)
    quader((0, 0, 7.4), (0.1, 0.1, 0.1), 'licht', 0, wo=W, schicht='licht', **C)


def haubitze():
    luken()                                                     # haengen hier am Gebaeude, nicht an der Hebebuehne
    geschuetz()


def geschuetz_offen():
    geschuetz()
    luken()


def panzerwall():
    """Betonsegmente mit Stahlplatten, die rings aus dem Boden fahren."""
    H = sz.WALLHOCH * G
    for i, (n, (x, y), l, laengs, v) in enumerate(sz.wallstuecke()):
        knochen(n, (x * G, y * G, 0))
        l *= G
        q = dict(wo=lage((x * G, y * G, 0), (0 if v < 0 else 180) if laengs else (90 if v > 0 else -90)), knochen=n)          # -y zeigt nach aussen
        m = max(1, round(l / 17))
        d = l / m
        for j in range(m):
            a = -l / 2 + (j + 0.5) * d
            quader((a, 0, H / 2), (d - 0.7, 4.4, H), 'beton', 0.6, **q)
            quader((a, -2.8, H * 0.52), (d - 3.4, 1.4, H * 0.62), 'weiss' if (i + j) % 3 else 'hell', 0.35, **q)
            quader((a, -3.7, H * 0.52), (d - 8, 0.8, H * 0.28), 'team' if (i + j) % 2 else 'graphit', 0.2, **q)
            quader((a, -2.7, H * 0.10), (d - 2.4, 1.2, H * 0.12), 'gelb+warn', 0.1, schicht='klein', **q)
            quader((a, 2.8, H * 0.5), (d - 6, 1.4, H * 0.6), 'hell', 0.3, **q)
            quader((a, 3.9, H * 0.4), (2.4, 2.4, H * 0.72), 'graphit', 0.3, schicht='klein', **q)
        for e in (-1, 1):
            quader((e * (l / 2 - 1.8), -0.4, H / 2 + 1), (3.8, 7.4, H + 2), 'graphit', 0.5, **q)
        quader((0, 0, H + 0.9), (l * 0.8, 2.0, 1.6), 'stahl', 0.3, schicht='klein', **q)
        quader((0, -3.0, H * 0.90), (l * 0.4, 0.4, 0.7), 'licht', 0, schicht='licht', **q)


def radarkopf():
    c = sz.RADAR * G
    rt, rk = sz.RT * G, sz.RK * G
    knochen('MAST', (c.x, c.y, 8 * G))
    knochen('KOPF', (c.x, c.y, rk), 'MAST')
    M, m, q = lage((c.x, c.y, 0)), dict(knochen='MAST'), dict(knochen='KOPF')
    drehteil([(8.6, 9), (8.6, rt + 4), (7.4, rt + 5.4), (0, rt + 5.4)], 'hell', wo=M, seiten=16, fase=0.2, **m)
    drehteil([(6, rt + 5), (6, rk - 7), (7.6, rk - 6), (7.6, rk - 4.4), (0, rk - 4.4)], 'graphit', wo=M, seiten=16, fase=0.2, **m)
    drehteil([(6.2, rt + 9), (6.2, rt + 9.8)], 'licht', wo=M, seiten=16, zu=False, schicht='licht', **m)
    K = lage((c.x, c.y, rk))
    drehteil([(7, -4.4), (9, -1.6), (9, 1.6), (5.4, 4), (4, 11), (2.4, 13.6), (0, 14)], 'weiss', wo=K, seiten=12, fase=0.3, **q)
    drehteil([(9.2, -1), (9.2, 1)], 'team', wo=K, seiten=16, zu=False, **q)
    walze(K @ Vector((0, 0, 13)), K @ Vector((0, 0, 27)), 0.5, 'stahl', 0.2, 6, schicht='klein', **q)
    for i in range(4):
        n, W = f'BLATT{i + 1:02d}', K @ lage(dreh=i * 90)
        ort = W @ Vector((8, 0, 1.5))
        knochen(n, ort, 'KOPF')
        F = Matrix.Translation(ort) @ lage(dreh=i * 90) @ Matrix.Rotation(math.radians(-28), 4, 'Y')
        quader((15, 0, 0), (27, 19, 1.8), 'weiss', 0.5, wo=F, knochen=n)
        D = Satz(n, 'klein')
        D.maschen(F @ hin(15.4, 0, 0.9), 22, 15, 2.6, 'hell', 0.14)
        D.fertig()
        quader((15, 0, -1.6), (24, 3, 1.6), 'graphit', 0.3, wo=F, knochen=n, schicht='klein')
        quader((18, 0, -1.1), (9, 13, 0.8), 'team', 0.15, wo=F, knochen=n)
        walze(F @ Vector((0.4, -4, 0)), F @ Vector((0.4, 4, 0)), 1.5, 'stahl', seiten=9, knochen=n, schicht='klein')
    for i in range(4):                                          # Turmdeckel, nach aussen geklappt
        n = f'DECKEL{i + 1:02d}'
        ort = M @ lage(dreh=i * 90) @ Vector((7 * G, 0, rt + 0.8))
        knochen(n, ort)
        F = Matrix.Translation(ort) @ lage(dreh=i * 90) @ Matrix.Rotation(math.radians(sz.DECKEL), 4, 'Y')
        bm = bmesh.new()
        a, b = ([bm.verts.new(F @ Vector((x * G, y * G, z))) for x, y in ((0, 6.6), (0, -6.6), (-6.7, 0))] for z in (-0.8, 0.8))
        bm.faces.new(a)
        bm.faces.new(b)
        for j in range(3):
            bm.faces.new((a[j], a[(j + 1) % 3], b[(j + 1) % 3], b[j]))
        k.teil(bm, 'hell', fase=0.25, knochen=n)
        quader((-5, 0, 1.1), (5, 13, 0.8), 'team', 0.1, wo=F, knochen=n)
        quader((-1.6, 0, 1), (2, 24, 0.5), 'gelb+warn', 0, wo=F, knochen=n, schicht='klein')


# ---------------------------------------------------------------- Partikelkanone
KAN = Vector((24.6 * G, 0, 0))                                  # Schacht; die fuenf Knoten FX01..05 stehen wie im Original
KNOTEN = ((21.0, -10.6), (13.3, 0.2), (21.1, 11.0), (33.9, 6.6), (33.7, -6.5))
KLAPPEN, KAN_HOCH = 5, 92.0


def partikelkanone(schaden=0, schnee=0):
    k.neu(schaden, schnee)
    S = Satz(schicht='klein')
    boden(318, 188, 42)
    for i, (x, y) in enumerate(KNOTEN):
        knochen(f'FX{i + 1:02d}', (x * G, y * G, 6.2 * G))
    # Schacht: Panzerkranz mit Spulenbloecken; darueber schliessen die Klappen der Kanone
    M = lage(tuple(KAN))
    drehteil([(46, 0.8), (44, 5), (38, 8), (22, 8), (22, 1.0)], 'beton', wo=M, seiten=10, fase=0.35, zu=False)
    drehteil([(34, 8), (33, 12.4), (22, 12.4), (22, 1.0)], 'hell', wo=M, seiten=30, fase=0.2, zu=False)
    drehteil([(22, 1.1), (0, 1.1)], 'schwarz', wo=M, seiten=20)
    if an():
        drehteil([(33.6, 9.6), (33.3, 10.8)], 'licht', wo=M, seiten=40, zu=False, schicht='licht')
    for i in range(20):
        S.bolzen(M @ lage(dreh=i * 18) @ hin(30.6, 0, 12.4), 0.7)
    for i, (x, y) in enumerate(KNOTEN):                         # Knotenpunkte: Isolatorsaeulen mit Spulenkopf
        P = lage((x * G, y * G, 0))
        kaputt = not an() and i in (1, 3)
        S.dreh(P, [(4.6, 8), (4.6, 10.6), (3.0, 11), (3.0, 12), (4.0, 12.2), (4.0, 13), (3.0, 13.2)] + ([(0, 13.2)] if kaputt else [(3.0, 14.2), (4.2, 14.4), (4.2, 17.4), (2.4, 18.6), (0, 18.6)]), 'graphit', 14)
        if an():
            drehteil([(4.3, 15.4), (4.3, 16.2)], 'licht', wo=P, seiten=14, zu=False, schicht='licht')
        d = (Vector((x * G, y * G, 0)) - KAN).normalized()
        quader((44, 0, 9), (16, 8, 9), 'weiss', 0.5, wo=M @ lage(dreh=math.degrees(math.atan2(d.y, d.x))))
        a = M @ lage(dreh=math.degrees(math.atan2(d.y, d.x)))
        S.rohr([a @ Vector(p) for p in ((40, 2, 13), (36, 2, 16), (32, 1, 15))], 0.9, 'kupfer', 8, 3)
        S.rohr([a @ Vector(p) for p in ((40, -2, 13), (36, -2, 16), (32, -1, 15))], 0.9, 'kupfer', 8, 3)
        quader((52.4, 0, 8.6), (0.8, 5, 4.6), 'team', 0.15, wo=a)
    # Linearbeschleuniger: langes Strahlrohr mit Magnetspulen von hinten in den Schacht
    A = lage((0, 0, 22))
    L0, L1 = -150.0, 26.0
    walze(A @ Vector((L0, 0, 0)), A @ Vector((L1, 0, 0)), 7.4, 'graphit', seiten=20)
    n = 11
    for i in range(n):
        x = L0 + 14 + i * (L1 - L0 - 22) / (n - 1)
        if not an() and i in (3, 7):
            continue
        Q = A @ lage((x, 0, 0)) @ QUER
        drehteil([(14, -4.6), (14, 4.6), (8, 4.6), (8, -4.6), (14, -4.6)], 'weiss' if i % 2 else 'hell', wo=Q, seiten=8, fase=0.5)
        drehteil([(11.4, -6.4), (11.4, 6.4), (8, 6.4), (8, -6.4), (11.4, -6.4)], 'kupfer', wo=Q, seiten=22, schicht='klein')
        quader((x, 0, 6), (11, 22, 11), 'hell', 0.5)
        quader((x, 0, 1.6), (15, 30, 2.4), 'graphit', 0.3)
        for v in (1, -1):
            quader((x, v * 13.4, 22), (5, 1.0, 7), 'team' if i % 2 else 'graphit', 0.2)
            S.rohr([(x, v * 12, 27), (x, v * 18, 24), (x, v * 19, 10), (x, v * 26, 3)], 0.8, 'gummi', 7, 3)
        if an() and i % 2 == 0:
            quader((x, 0, 36.4), (4.4, 7, 0.5), 'licht', 0, schicht='licht')
    f.rumpf([(L0 - 6, 2, 17), (L0 + 10, 2, 17), (L0 + 10, 34, 15), (L0 + 4, 40, 13), (L0 - 6, 36, 14)], 'weiss', 0.5)
    drehteil([(28, 14), (26, 32), (20, 38), (0, 40)], 'weiss', wo=lage((16, 0, 0)) @ Matrix.Diagonal((0.62, 0.8, 1, 1)), seiten=8, fase=0.4)
    # Umspannwerk auf +y, Kuehlhalle auf -y
    haus(-146, -40, 40, 88, 0.8, 34, 4, ein=4, seiten=(0, 90, 180, 270))
    dach(-140, -48, 44, 84, 35, 3, 0.85, 22)
    haus(-146, -62, -88, -40, 0.8, 26, 8, 'hell', 3)
    drehluefter('FAN01', (-126, -64, 27), 13)
    drehluefter('FAN02', (-94, -64, 27), 13)
    for i in range(3):
        for j in range(2):                                      # Kondensatorbaenke
            P = lage((-40 + i * 15, -76 + j * 17, 0.8))
            S.dreh(P, [(6, 0), (6, 3), (5.2, 4), (5.2, 26), (4, 28), (2, 28.6), (2, 32), (0, 32)], 'hell' if (i + j) % 2 else 'graphit', 16)
            for z in (9, 17):
                S.dreh(P, [(5.8, z), (5.8, z + 1.6), (5.2, z + 1.6), (5.2, z), (5.8, z)], 'stahl', 16)
        S.rohr([(-40 + i * 15, -76, 33), (-40 + i * 15, -76, 36), (-40 + i * 15, -59, 36), (-40 + i * 15, -59, 33)], 0.7, 'kupfer', 7, 3)
    for v in (-1, 1):
        rohrleitung([(-50, v * 38, 9), (-10, v * 38, 9), (18, v * 34, 9), (30, v * 28, 8)], 3.4, 'hell')
    for i in range(3):                                          # Trafos
        W = lage((-22 + i * 21, 74, 0.8))
        quader((0, 0, 7), (13, 11, 12), 'hell', 0.4, wo=W)
        for j in range(5):
            for v in (1, -1):
                S.kasten(W @ hin((j - 2) * 2.4, v * 6.2, 7), (0.7, 1.8, 10), 'graphit')
        for j in (-1, 1):
            S.dreh(W @ hin(j * 3.6, 0, 13), [(0.8, 0), (1.6, 1), (0.8, 2), (1.6, 3), (0.8, 4), (0.6, 7), (0, 7)], 'kupfer', 10)
    h = gittermast(-22, 52, 70, 8)
    # Leitstand, Netz, Wall
    haus(112, 150, 50, 88, 0.8, 26, 2, ein=3, seiten=(0, 270, 180), arten='tuer glas team kasten')
    dach(116, 146, 54, 84, 27, 9, 1.0, 20)
    container(lage((134, -78, 0.8), 0), 'hell')
    aggregat(lage((92, -80, 0.8)))
    faesser(lage((60, -84, 0.9)), 6, 8)
    wall([(154, -88), (154, 40)], saat=2)
    wall([(154, -90), (-60, -90)][::-1][::-1], saat=3)
    flutlicht(148, 46, 180, 40)
    flutlicht(56, 86, -90, 40)
    S.fertig()
    abspann((-140, 140, -84, 84), 40, dict(SMOKE01=(-90, 62, 38), SMOKE02=(-60, 0, 34), SMOKE03=(-110, -64, 32), FIRE01=(-20, 0, 26), FIRE02=(-70, 60, 36), SPARK01=(61, 28, 18), SPARK02=(20, -60, 34)))


def _klappe(i):
    return f'KLAPPE{i + 1:02d}'


def kanone(schaden=0, schnee=0):
    """Ausfahrende Strahlkanone mit Klappen, gebaut im ausgefahrenen Zustand bei geschlossenen Klappen."""
    k.neu(schaden, schnee)
    q = dict(knochen='SAEULE')
    knochen('SAEULE', tuple(KAN))
    knochen('FXMAIN', (KAN.x, 0, KAN_HOCH), 'SAEULE')
    knochen('FXCONNECTOR', (KAN.x, 0, 47), 'SAEULE')
    M = lage(tuple(KAN))
    P = Satz('SAEULE', 'klein')
    drehteil([(15, 0), (15, 16), (12, 20), (12, 26), (0, 26)], 'hell', wo=M, seiten=12, fase=0.4, **q)
    drehteil([(8, 24), (8, 70), (0, 70)], 'graphit', wo=M, seiten=18, **q)
    for i in range(4):                                          # Spulenstapel, nach oben enger
        z, r = 30 + i * 9.5, 13.5 - i * 1.2
        drehteil([(r, z), (r, z + 5.4), (8, z + 5.4), (8, z), (r, z)], 'weiss' if i % 2 else 'hell', wo=M, seiten=8, fase=0.4, **q)
        drehteil([(r - 2, z + 5.4), (r - 2, z + 9.2)], 'kupfer', wo=M, seiten=20, zu=False, schicht='klein', **q)
    if an():
        drehteil([(9.6, 45.4), (9.6, 46.4)], 'licht', wo=M, seiten=22, zu=False, schicht='licht', **q)
    for i in range(3):                                          # Streben mit Kabeln
        W = M @ lage(dreh=i * 120 + 30)
        k.zug([((15, 0, 16), 1.8, 1.2), ((17, 0, 34), 1.6, 1.1), ((15, 0, 56), 1.4, 1.0), ((11, 0, 71), 1.2, 0.9)], 'graphit', seiten=8, eck=0.5, quer=(0, 1, 0), wo=W, **q)
        quader((17.6, 0, 36), (1.2, 4.2, 14), 'team', 0.3, wo=W, **q)
        P.rohr([W @ Vector(p) for p in ((12, 4, 14), (15, 6, 30), (12, 5, 50), (8, 3, 68))], 0.8, 'gummi', 7, 3)
    drehteil([(11, 70), (15, 74), (17, 81), (18, 90), (15.6, 90), (13, 80), (8, 76), (0, 75)], 'weiss', wo=M, seiten=16, fase=0.3, **q)
    drehteil([(18.2, 83), (18.4, 87)], 'team', wo=M, seiten=16, zu=False, **q)
    drehteil([(4, 75), (3, 84), (1.4, 90), (0, 91)], 'graphit', wo=M, seiten=14, schicht='klein', **q)
    if an():
        drehteil([(12.6, 80), (14.6, 88.5)], 'licht', wo=M, seiten=22, zu=False, schicht='licht', **q)
    P.fertig()
    for i in range(KLAPPEN):
        n, g = _klappe(i), i * 360 / KLAPPEN
        W = M @ lage(dreh=g)
        hb = 23 * math.tan(math.pi / KLAPPEN) - 0.4
        ort = W @ Vector((23, 0, 13.6))
        knochen(n, ort)
        F = Matrix.Translation(ort) @ lage(dreh=g)
        bm = bmesh.new()
        a, b = ([bm.verts.new(F @ Vector(p)) for p in ((0, hb, z), (0, -hb, z), (-22.6, 0, z + 1.6))] for z in (-1.4, 1.4))
        bm.faces.new(a)
        bm.faces.new(b)
        for j in range(3):
            bm.faces.new((a[j], a[(j + 1) % 3], b[(j + 1) % 3], b[j]))
        k.teil(bm, 'weiss' if i % 2 else 'hell', fase=0.35, knochen=n)
        quader((-6, 0, 2.2), (7, 13, 1.0), 'team' if i % 2 == 0 else 'graphit', 0.2, wo=F, knochen=n)
        quader((-1.2, 0, 1.8), (2.0, 2 * hb - 4, 0.5), 'gelb+warn', 0, wo=F, knochen=n, schicht='klein')
        walze(F @ Vector((0.6, -6, 0)), F @ Vector((0.6, 6, 0)), 1.7, 'stahl', seiten=9, knochen=n, schicht='klein')


def kanone_animation():
    n, Q = 140, k.w.ANIM_CHANNEL_Q
    hoch = sz.verlauf(n, (0, -(KAN_HOCH + 6)), (38, -(KAN_HOCH + 6)), (n - 6, 0.0))
    K = [('SAEULE', k.w.ANIM_CHANNEL_Z, hoch)]
    for i in range(KLAPPEN):
        w = math.tau * i / KLAPPEN
        K.append((_klappe(i), Q, [sz.q((-math.sin(w), math.cos(w), 0), a) for a in sz.verlauf(n, (0, 0), (1 + i * 3, 0), (44 + i * 3, 122.0))]))
    return n, K


# ---------------------------------------------------------------- EMP-Patriot
def emp(schaden=0, schnee=0):
    """Kleine Werferstellung: Vierfachwerfer mit EMP-Spule; Drehpunkt und Muendungen wie im Original (G = 3)."""
    g = 3.0
    k.neu(schaden, schnee)
    S, R = Satz(schicht='klein'), random.Random(3)
    drehteil([(41, 0), (40, 0.9), (0, 0.9)], 'sack', seiten=20)
    drehteil([(33, 0.8), (32, 2.4), (0, 2.4)], 'beton', wo=lage(dreh=22.5), seiten=8, fase=0.3)
    for i in range(8):                                          # Schuettkoerbe ringsum, hinten offen
        if i == 4 or (not an() and i in (2, 7)):
            continue
        W = lage(dreh=i * 45)
        p = W @ Vector((34, 0, 0))
        schuettkorb(p.x, p.y, i * 45 + 90, 2, 10, 8.4, i, 0.9)
        for j in range(3):
            quader((0, 0, 0), (5.6, 3, 1.5), 'sack', 0.62, wo=W @ lage((34, (j - 1) * 6.2, 11.8), 90 + R.uniform(-10, 10)), schicht='klein')
    drehteil([(18, 2.4), (17, 8), (13, 13), (11, 15), (11, 23), (13, 25.4), (0, 25.4)], 'hell', seiten=12, fase=0.35)
    for i in range(6):
        F = lage(dreh=i * 60 + 30)
        S.gitter(F @ wand((16.9, 0, 5.6), 0, 8), 8, 4, 7, 'stahl') if i % 2 else S.deckel(F @ wand((17.2, 0, 5.4), 0, 8), 8, 4.4, 'hell')
        S.rohr([F @ Vector(p) for p in ((20, 6, 2.6), (15, 5, 8), (11, 4, 16), (10.6, 3, 22))], 0.7, 'gummi', 7, 3)
    if an():
        drehteil([(11.2, 18.6), (11.2, 19.4)], 'licht', seiten=20, zu=False, schicht='licht')
    aggregat(lage((-26, 14, 2.4), 62))
    S.kiste(hin(-24, -14, 2.4, dreh=-30), (9, 6, 5), 'plane')
    knochen('TURRET01', (0, 0, 8.6 * g))
    knochen('TURRETEL', (-5.9 * g, 0, 11.9 * g), 'TURRET01')
    for i, (x, y, z) in enumerate(((0.2, 1.7, 16.2), (0.2, -1.7, 16.2), (0.2, 1.7, 13.2), (0.2, -1.6, 13.2))):
        knochen(f'WEAPONA{i + 1:02d}', (x * g + 24, y * g, z * g), 'TURRETEL')
    T, E = dict(knochen='TURRET01'), dict(knochen='TURRETEL')
    drehteil([(12.6, 25.6), (12.6, 28), (0, 28)], 'graphit', seiten=26, fase=0.2, **T)
    P = Satz('TURRET01', 'klein')
    for v in (1, -1):
        seite([(-23, 28), (8, 28), (6, 33), (-13, 43), (-21, 43), (-25, 34)], *sorted((v * 12.4, v * 16)), 'weiss', 0.4, **T)
        P.panzerplatte(wand((-11, v * 16.1, 33.4), 90 * v), [(-7, -4), (7, -4), (3, 4), (-6, 4)] if v < 0 else [(-7, -4), (7, -4), (6, 4), (-3, 4)], 0.7, 'team', 4)
        walze((-5.9 * g, v * 11, 11.9 * g), (-5.9 * g, v * 17.4, 11.9 * g), 2.8, 'graphit', seiten=14, schicht='klein', **T)
    P.antenne(hin(-22, 14, 43), 26)
    P.fertig()
    Q = Satz('TURRETEL', 'klein')
    quader((-2, 0, 44.1), (43, 21, 19), 'weiss', 0.6, **E)
    quader((20, 0, 44.1), (3, 22.6, 20.6), 'graphit', 0.5, **E)
    quader((-24, 0, 44.1), (4, 19, 17), 'graphit', 0.5, **E)
    for y in (5.1, -5.0):
        for z in (48.6, 39.6):
            W = lage((21.4, y, z)) @ QUER
            drehteil([(4.0, 0), (4.0, 1.0), (3.4, 1.0), (3.4, -6), (0, -6)], 'schwarz' if not an() else 'stahl', wo=W, seiten=18, zu=False, schicht='klein', **E)
            drehteil([(3.4, -2), (2.6, -0.4), (1.0, 1.0), (0, 1.2)], 'hell', wo=W, seiten=16, schicht='klein', **E)
            if an():
                drehteil([(2.9, -0.8), (2.4, 0.0)], 'licht', wo=W, seiten=16, zu=False, schicht='licht', **E)
    for x in (-15, -4, 7):                                      # Spulenringe um den Werferkasten
        quader((x, 0, 44.1), (3, 23.4, 21.4), 'hell', 0.5, **E)
    for v in (1, -1):
        quader((-9.6, v * 10.8, 44), (6, 0.8, 12), 'team', 0.15, **E)
        for h in (0, 1.7):                                      # Kabelpaare an der Seite zu den Spulen
            Q.rohr([(-24, v * 9.6, 38 + h), (-17, v * 12.6, 37 + h), (6, v * 12.6, 37 + h), (13, v * 11, 39 + h)], 0.55, 'gummi', 7, 3)
        for x in (-10, 1.5):
            Q.kasten(lage((x, v * 11.4, 37.8)), (2.4, 2.8, 4), 'graphit')
    # Obenauf: kleine Suchantenne und zwei Kondensatoren zwischen den Spulenringen
    W = lage((-9.5, 0, 53.6))
    Q.dreh(W, [(4.4, 0), (4.4, 1.2), (2.0, 1.8), (2.0, 5), (0, 5)], 'graphit', 16)
    D = W @ lage((0.6, 0, 8.4)) @ Matrix.Rotation(math.radians(76), 4, 'Y')
    P = [(0.4, 0), (2.6, 0.4), (4.4, 1.2), (5.8, 2.4)]
    Q.dreh(D, P + [(r, z - 0.6) for r, z in reversed(P)] + [P[0]], 'hell', 20)
    Q.dreh(D, [(0.7, 0), (0.7, 3.4), (0, 3.8)], 'graphit', 8)
    for i in range(3):
        w = math.tau * i / 3
        Q.rohr([D @ Vector((4.6 * math.cos(w), 4.6 * math.sin(w), 1.4)), D @ Vector((0, 0, 3.4))], 0.16, 'stahl', 5)
    for v in (1, -1):
        M = lage((1.6, v * 5.2, 54.8))
        walze(M @ Vector((-3.4, 0, 0)), M @ Vector((3.4, 0, 0)), 2.0, 'graphit', seiten=14, schicht='klein', **E)
        for x in (-2.4, 0, 2.4):
            walze(M @ Vector((x - 0.35, 0, 0)), M @ Vector((x + 0.35, 0, 0)), 2.3, 'kupfer', seiten=14, schicht='klein', **E)
    for x in (-19, 12):
        Q.luke(lage((x, 0, 53.7)), 2.6, 'graphit')
    Q.fertig()
    S.fertig()
    ende(24, (-24, 24), 34)


# ---------------------------------------------------------------- Nachschublager
KRAN = dict(x0=-104.0, x1=-30.0, h=46.0)


def nachschub(schaden=0, schnee=0):
    import nachschub as na
    k.neu(schaden, schnee)
    for n, (x, y) in na.DOCK.items():
        knochen(n, (x * G, y * G, 0.61 * G))
    S = Satz(schicht='klein')
    boden(230, 240, 39)
    wall([(-111, 114), (-111, -114)], saat=1)
    wall([(-111, -115), (40, -115)], saat=2)
    wall([(111, 116), (-111, 116)], saat=3)
    # Lagerhalle mit drei Ladetoren und Rampe
    haus(-104, 106, 32, 108, 0.8, 42, 6, ein=2.5, seiten=(0, 180, 90))
    dach(-96, 98, 44, 104, 43, 12, 0.7, 26, lambda x, y: min(math.hypot(x - q, y - 76) for q in (-60, 0, 60)) < 24)
    for i, x in enumerate((-60, 0, 60)):
        drehluefter(f'FAN{i + 1:02d}', (x, 76, 43), 12)
    F = wand((1, 32.4, 0.8), 270, 3)
    for i in range(3):
        X = (i - 1) * 64
        quader((X, 15, 0.8), (38, 30, 2.4), 'graphit', 0.4, wo=F)
        for j in range(8):
            quader((X, 5.4 + j * 3.0, 2.2), (31, 2.5, 0.7), 'hell' if j % 2 else 'stahl', 0.1, wo=F, schicht='klein')
        for v in (1, -1):
            quader((X + v * 17.4, 9, 3), (2.4, 17, 2), 'gelb+warn', 0.2, wo=F, schicht='klein')
        quader((X, 31.6, 4), (42, 1.6, 9), 'graphit', 0.3, wo=F)
        leuchte((X, 30.2, 2.6), (18, 0.6, 0.6), wo=F)
        quader((X + 32, 20, 0.8), (14, 14, 1.2), 'team' if i != 1 else 'hell', 0.25, wo=F) if i < 2 else None
    # Hubschrauberplatz
    M = lage((20.2 * G, -16 * G, 0.6))
    drehteil([(53, 0), (53, 0.7), (0, 0.7)], 'graphit', wo=M @ lage(dreh=22.5), seiten=8)
    drehteil([(40, 0.85), (44, 0.85)], 'weiss', wo=M, seiten=40, zu=False, schicht='klein')
    for p, g in (((0, 14), (36, 6)), ((0, -14), (36, 6)), ((0, 0), (6, 24))):
        quader((*p, 0.8), (*g, 0.3), 'weiss', 0, wo=M, schicht='klein')
    for i in range(8):
        a = math.radians(i * 45)
        quader((49 * math.cos(a), 49 * math.sin(a), 1.2), (2, 2, 1.0), 'licht' if an() else 'schwarz', 0, wo=M, schicht='licht' if an() else 'klein')
    # Portalkran ueber dem Containerhof, faehrt und hebt einen Container
    x0, x1, h = KRAN['x0'], KRAN['x1'], KRAN['h']
    for x in (x0, x1):
        quader((x, -44, 1.3), (3, 132, 1.0), 'stahl', 0.1, schicht='klein')
    q = dict(knochen='KRAN') if an() else {}
    if an():
        knochen('KRAN', (0, -44, 0))
        knochen('KATZE', ((x0 + x1) / 2, -44, h), 'KRAN')
    W = Matrix() if an() else lage((0, -44, 0)) @ Matrix.Rotation(math.radians(16), 4, 'X') @ lage((0, 44, -4))
    for x in (x0, x1):
        for v in (1, -1):
            walze(W @ Vector((x, -44 + v * 13, 3)), W @ Vector((x, -44 + v * 5, h)), 1.6, 'gelb', seiten=8, schicht='klein', **q)
        quader((x, -44, 3.6), (4.4, 31, 3.6), 'graphit', 0.3, wo=W, schicht='klein', **q)
        quader((x, -44, 22), (1.6, 20, 1.6), 'gelb', 0.1, wo=W, schicht='klein', **q)
    for v in (1, -1):
        quader(((x0 + x1) / 2, -44 + v * 5, h + 1.6), (x1 - x0 + 12, 3, 5), 'gelb', 0.3, wo=W, schicht='klein', **q)
    quader((x1 + 6, -44, h - 5), (8, 9, 8), 'weiss', 0.4, wo=W, **q)
    quader((x1 + 10.1, -44, h - 4.4), (0.4, 7, 4), 'glas', 0, wo=W, schicht='klein', **q)
    q = dict(knochen='KATZE') if an() else {}
    quader(((x0 + x1) / 2, -44, h + 5.4), (13, 15, 4), 'graphit', 0.3, wo=W, schicht='klein', **q)
    if an():
        for v in (1, -1):
            walze(((x0 + x1) / 2 + v * 4, -44, h + 4), ((x0 + x1) / 2 + v * 4, -44, 34), 0.3, 'stahl', seiten=5, schicht='klein', **q)
        quader(((x0 + x1) / 2, -44, 34), (15, 24, 1.6), 'graphit', 0.2, schicht='klein', **q)
    for x, y, z, a in ((-92, -92, 0, 'hell'), (-73, -92, 0, 'plane'), (-54, -92, 0, 'hell'), (-92, -92, 17.6, 'plane'), (-54, -40, 0, 'plane'), (-92, -14, 0, 'hell'), (-73, -14, 0, 'hell'), (-92, 6, 0, 'plane')):
        if z and not an():
            continue
        container(lage((x, y, 0.8 + z), 90 + (x + y) % 3 - 1), a) if y < -10 or y > 0 else None
    # Paletten unterm Netz, Tankblase, Stapler
    for i in range(3):
        for j in range(2):
            W = lage((-14 + j * 15, -106 + i * 13, 0.8), i * 5 - 4)
            quader((0, 0, 1), (12, 10, 1.4), 'holz', 0.08, wo=W, schicht='klein')
            S.kiste(W @ hin(0, 0, 1.8), (10.4, 8.6, 6 + 2 * ((i + j) % 2)), ('plane', 'hell')[(i + j) % 2])
    tarnnetz([(-24, -112), (12, -112), (12, -72), (-24, -72)], 26, 4)
    aggregat(lage((90, -106, 0.8)))
    faesser(lage((62, -110, 0.9)), 6, 3)
    flutlicht(106, 24, 180)
    flutlicht(24, -110, 60)
    S.fertig()
    abspann((-100, 100, -110, 30), 40, dict(SMOKE01=(16, 70, 46), SMOKE02=(-66, -20, 24), SMOKE03=(-64, 70, 46), FIRE01=(-20, 74, 44), FIRE02=(-54, -50, 8), SPARK01=(84, 32, 30), SPARK02=(-32, -58, 40)))


def nachschub_bewegung(bilder=361):
    K = dreher([f'FAN{i:02d}' for i in range(1, 4)], bilder, 7)
    K.append(('KRAN', k.w.ANIM_CHANNEL_Y, sz.verlauf(bilder, (0, 0), (30, 0), (120, 16), (200, 16), (300, -8), (330, -8), (360, 0))))
    K.append(('KATZE', k.w.ANIM_CHANNEL_X, sz.verlauf(bilder, (0, 0), (125, 0), (190, 7), (305, 7), (360, 0))))
    return bilder, K


# ---------------------------------------------------------------- Abwurfzone
def abwurf(schaden=0, schnee=0):
    """Kleiner Lagerplatz mit Landekreuz, Funkfeuer und abgeworfenen Paletten (G = 3)."""
    k.neu(schaden, schnee)
    S = Satz(schicht='klein')
    boden(160, 160, 38)
    knochen('FLARE01', (0, 0, 9.3))
    M = lage((0, 0, 0.6))
    drehteil([(44, 0), (44, 0.9), (0, 0.9)], 'graphit', wo=M @ lage(dreh=22.5), seiten=8)
    drehteil([(33, 1.05), (37, 1.05)], 'weiss', wo=M, seiten=36, zu=False, schicht='klein')
    for g in (45, 135):                                         # Landekreuz
        quader((0, 0, 1.0), (54, 7, 0.3), 'gelb', 0, wo=M @ lage(dreh=g), schicht='klein')
    drehteil([(9, 0.9), (8, 3.4), (4, 4.6), (0, 4.6)], 'hell', wo=M, seiten=8, fase=0.3)
    if an():
        drehteil([(4.2, 4.4), (3, 6.4), (0, 7)], 'licht', wo=M, seiten=14, schicht='licht')
    for i in range(4):                                          # Lampen in den Ecken des Kreuzes
        a = math.radians(45 + i * 90)
        P = lage((40 * math.cos(a), 40 * math.sin(a), 1.4))
        S.dreh(P, [(2.4, 0), (2.4, 1.6), (1.4, 2.6), (0, 2.6)], 'graphit', 12)
        if an():
            kugel((0, 0, 3.0), 1.1, 'licht', 10, 6, wo=P, schicht='licht')
    wall([(-76, 77), (-76, -77)], saat=1)
    wall([(77, 76), (-70, 76)], saat=2)
    # Funkfeuer: Mast mit drehender Antenne, Schaltschrank
    h = gittermast(-60, 58, 56, 8)
    q = dict(knochen='RADAR') if an() else {}
    if an():
        knochen('RADAR', (-60, 58, h + 3))
    P = lage((-60, 58, h))
    walze(P @ Vector((0, 0, 0)), P @ Vector((0, 0, 5)), 1.4, 'graphit', seiten=9, schicht='klein')
    for i in range(-2, 3):
        quader((0.5 * i * i - 1, i * 4.4, 6), (1.2, 4.6, 8), 'weiss' if i % 2 else 'team', 0.2, wo=P, **({**q} if i % 2 == 0 else {**q}))
    haus(-68, -34, 24, 46, 0.8, 18, 5, ein=1.5, seiten=(0, 270), arten='tuer kasten')
    dach(-64, -38, 26, 44, 19, 6, 1.0, 20)
    # Paletten, eine noch am Fallschirm
    for i, (x, y, d, a) in enumerate(((56, -56, 8, 'plane'), (56, -38, -5, 'hell'), (38, -60, 14, 'plane'), (-58, -52, 4, 'hell'), (-58, -34, -9, 'plane'), (20, -66, 0, 'hell'))):
        W = lage((x, y, 0.9), d)
        quader((0, 0, 1), (15, 13, 1.6), 'holz', 0.1, wo=W, schicht='klein')
        S.kiste(W @ hin(0, 0, 1.8), (13, 11, 7 + 2 * (i % 2)), a)
        for v in (-3.4, 3.4):
            S.kasten(W @ hin(v, 0, 5.8 + (i % 2)), (0.9, 11.8, 8.4 + 2 * (i % 2)), 'graphit')
        if i in (0, 3) and an():
            S.kiste(W @ hin(1, 0, 10, dreh=9), (10, 8, 6), 'hell')
    sandhaufen(lage((60, 44, 2)), 30, 26, 5.4, 4, 10, 1.0)      # zusammengefallener Schirm
    for i in range(7):
        w = math.tau * i / 7
        S.seil([(60 + 11 * math.cos(w), 44 + 9 * math.sin(w), 3.2), (57 + 4 * math.cos(w), 20 + 4 * math.sin(w), 6), (56, 4, 9)], 0.16, 'sack')
    W = lage((56, 0, 0.9), 6)
    quader((0, 0, 1), (15, 13, 1.6), 'holz', 0.1, wo=W, schicht='klein')
    S.kiste(W @ hin(0, 0, 1.8), (13, 11, 8), 'plane')
    faesser(lage((-62, -72, 0.9)), 5, 2)
    aggregat(lage((-8, 64, 0.8), 3))
    flutlicht(70, 68, -140, 40)
    S.fertig()
    abspann((-60, 60, -60, 60), 16, dict(SMOKE01=(-50, 36, 20), SMOKE02=(50, -46, 14), SMOKE03=(-54, -40, 12), FIRE01=(-56, 40, 18), FIRE02=(50, -50, 10), SPARK01=(-60, 58, 30), SPARK02=(0, 0, 8)))
