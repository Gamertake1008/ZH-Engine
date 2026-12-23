"""Traeger: Achtrad-Mannschaftswagen aus der Titanwerft, acht Cyborgs schiessen aus seinen Staenden.

Modell JGMTRA: vier Schiessstaende je Seite (FIREPOINT01-08), Kampframpe hinten, Kondensatorruecken auf dem Dach.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import fahrwerk as f  # noqa: E402
from baukasten import Matrix, Vector, drehteil, knochen, quader  # noqa: E402
from detail import Satz, auf, hin  # noqa: E402
from feinheit import schrift  # noqa: E402
from laserfahrzeug import VORN, fahrgestell  # noqa: E402
from teile import an, leuchte  # noqa: E402

ACHSEN = (41, 17, -15, -39)
STAND = (25.0, 9.0, -7.0, -23.0)          # Mitten der Schiessstaende
R = 8.4
OBEN = 38.0
WAND = Vector((0, 0.906, 0.423))          # Neigung der oberen Seitenwand


def wand(x, v, t):
    """Lage auf der oberen Seitenwand; t = Hoehe entlang der Schraege ab ihrer Mitte."""
    n = Vector((0, WAND.y * v, WAND.z))
    p = Vector((x, v * 16.4, 30.6)) + Vector((0, -v * WAND.z, WAND.y)) * t
    M = auf(tuple(p), tuple(n))
    return M if M.to_3x3().col[1].z > 0 else M @ hin(dreh=180)


def stand(S, i, x, v):
    """Schiessstand: Erker mit Schild, Sehschlitz und Lafette, darueber die Klappe."""
    nr = i * 2 + (1 if v > 0 else 2)
    kaputt = f.schaden() and nr in (3, 6)
    ab = f.schaden() == 2 and nr in (2, 3, 7)
    M = wand(x, v, 0)
    S.panzerplatte(M, [(-6.9, -6.6), (6.9, -6.6), (6.9, 4.4), (4.8, 6.6), (-4.8, 6.6), (-6.9, 4.4)], 0.6, 'weiss', 2.3, r=0.18)
    # Kragen und Kugelblende
    S.kasten(M @ hin(0, -0.6, 1.0), (9.6, 7.6, 1.2), 'graphit', 0.35)
    S.dreh(M @ hin(0, -0.6, 1.4), [(3.5, 0), (3.5, 0.8), (2.9, 1.3), (2.6, 1.3)], 'stahl', 26, False)
    for j in range(8):
        S.bolzen(M @ hin(0, -0.6, 2.2, dreh=j * 45 + 22) @ hin(3.2, 0, 0), 0.17)
    knochen(f'FIREPOINT{nr:02d}', tuple(M @ Vector((0, -0.6, 7.5))))
    if ab:                                                     # aufgerissen: nur noch das schwarze Loch
        S.kasten(M @ hin(0, -0.6, 1.6), (5.4, 4.6, 0.3), 'schwarz', 0.1)
        return
    S.dreh(M @ hin(0, -0.6, 1.0), [(2.7, 0), (2.5, 1.0), (1.9, 1.9), (1.0, 2.5), (0, 2.7)], 'graphit', 24)
    # Zwillingslauf in der Blende
    for a in (-0.75, 0.75):
        S.dreh(M @ hin(a, -0.6, 3.0), [(0.52, 0), (0.52, 2.6), (0.66, 2.7), (0.66, 3.9), (0.42, 4.1), (0.30, 3.6)], 'stahl', 12, False)
        for q in range(4):
            S.dreh(M @ hin(a, -0.6, 3.9 + q * 0.42), [(0.52, 0), (0.70, 0.04), (0.70, 0.2), (0.52, 0.24)], 'graphit', 12, False)
    # Schildplatten: seitlich und oben, leicht nach aussen gestellt
    for u in (1, -1):
        S.panzerplatte(M @ hin(u * 4.7, -0.6, 2.6, dreh=0) @ Matrix.Rotation(math.radians(64 * u), 4, 'Y'), [(-1.9, -3.4), (1.9, -2.7), (1.9, 2.9), (-1.9, 3.7)], 0.45, 'weiss', 1.7, r=0.13)
        S.rohr([M @ Vector((u * 4.0, -3.4, 1.4)), M @ Vector((u * 5.4, -3.2, 3.6))], 0.22, 'stahl', 7)
    S.kasten(M @ hin(0, 3.9, 2.7), (9.0, 0.6, 3.2), 'team' if i in (1, 2) else 'weiss', 0.15)
    for u in (-3.6, 3.6):
        S.bolzen(M @ hin(u, 4.3, 3.0), 0.2)
    # Sehschlitz
    S.kasten(M @ hin(0, 2.65, 1.45), (6.4, 1.3, 0.5), 'schwarz', 0.1)
    if an() and not kaputt:
        quader((0, 0, 0), (5.6, 0.7, 0.25), 'licht', 0, wo=M @ hin(0, 2.65, 1.75), schicht='licht')
    for u in (-1.9, 0, 1.9):
        S.kasten(M @ hin(u, 2.65, 1.9), (0.25, 1.4, 0.35), 'graphit')
    # Nummernfeld und Griff darunter
    S.griff(M @ hin(-4.4, -5.5, 0.5), 2.2, 0.55)
    S.kasten(M @ hin(4.2, -5.4, 0.6), (2.6, 1.0, 0.3), 'gelb' if i == 0 else 'graphit', 0.08)


def baue(schaden=0, schnee=0, neu=True):
    if neu:
        k.neu(schaden)
    S = Satz()
    fahrgestell(S, ACHSEN, R, 18.6, (55, -53))
    # Wanne mit V-Boden, darueber der Kampfraum mit schraegen Waenden
    f.rumpf([(54, 12.0, 9.0), (50, 7.2, 9.0), (-50, 7.2, 10.0), (-53, 11.0, 11.0), (-54, 22.0, 15.6), (36, 22.0, 15.6), (55, 18.5, 12.0)], 'weiss', 0.3)
    f.rumpf([(36, 21.8, 16.6), (-52, 21.8, 16.6), (-54, 24.0, 18.0), (-52, 27.0, 18.4), (33, 27.0, 18.4), (37, 24.0, 17.4)], 'weiss', 0.3)
    f.rumpf([(33, 26.8, 18.0), (-52, 26.8, 18.0), (-50, OBEN - 1.4, 13.2), (-47, OBEN, 12.4), (26, OBEN, 12.4), (30, OBEN - 1.4, 13.2)], 'weiss', 0.3)
    # Kanzel: keilfoermig, zwei Scheiben, Kuehler, Ramme
    f.rumpf([(33, 21.8, 14.0), (55.5, 18.3, 12.2), (56, 20.4, 11.8), (45, 25.6, 12.2), (36.5, 35.2, 10.6), (28, 36.2, 11.0), (28, 24, 14.6)], 'weiss', 0.28)
    F = auf((40.9, 0, 30.6), (0.75, 0, 0.66))
    for v in (1, -1):
        S.panzerplatte(F @ hin(0, v * 5.4, 0), [(-5.2, -4.7), (5.0, -4.9), (5.0, 4.9), (-5.2, 4.7)], 0.6, 'graphit', 2.0, r=0.18)
        S.kasten(F @ hin(0.4, v * 5.4, 0.72), (6.0, 7.0, 0.18), 'glas', 0.05)
        S.rohr([F @ Vector(p) for p in ((4.4, v * 3.0, 0.95), (1.4, v * 5.4, 1.1), (-2.2, v * 6.2, 0.95))], 0.13, 'graphit', 5)
        S.lampe(hin(55.6, v * 8.0, 16.4), 1.7)
        S.lampe(hin(55.4, v * 4.2, 16.0), 1.1)
        S.panzerplatte(auf((50.4, v * 5.6, 23.3), (0.43, 0, 0.90)), [(-4.8, -4.4), (4.8, -4.4), (4.8, 4.4), (-4.8, 4.4)], 0.5, 'team', 2.2, r=0.17)
        S.gitter(auf((50.4, v * 5.6, 23.3), (0.43, 0, 0.90)) @ hin(z=0.5), 6.2, 5.4, 9, 'graphit', tief=0.4)
        T = auf((37.6, v * 13.4, 26.6), (0.12, v, 0.22))
        S.tuer(T if T.to_3x3().col[1].z > 0 else T @ hin(dreh=180), 8.6, 9.6, 'weiss')
        S.rohr([(43.5, v * 11.4, 29.0), (45.5, v * 16.6, 30.0), (45.5, v * 16.6, 26.0)], 0.24, 'graphit', 6)
        S.kasten(hin(45.1, v * 16.8, 27.8), (0.8, 2.8, 4.4), 'graphit', 0.2)
        S.kasten(hin(44.6, v * 16.8, 27.8), (0.12, 2.3, 3.8), 'glas')
        S.kasten(hin(57.0, v * 9.6, 11.4), (2.8, 1.5, 2.8), 'graphit', 0.2)
        S.rohr([(58.7 + 1.5 * math.cos(q), v * 9.6, 11.0 + 1.3 * math.sin(q)) for q in (math.tau * j / 14 for j in range(15))], 0.38, 'stahl', 7)
        S.oese(hin(54.0, v * 9.4, 20.6))
    S.kasten(hin(57.4, 0, 14.6, kipp=-14), (2.4, 31, 5.6), 'graphit', 0.5)                      # Rammbalken mit Warnstreifen
    for i in range(9):
        S.kasten(hin(58.75, -13.0 + i * 3.25, 14.4, kipp=-14) @ hin(roll=38), (0.18, 0.95, 4.6), 'gelb')
    S.maschen(auf((56.2, 0, 19.0), (1, 0, 0.2), (0, 1, 0)), 8.0, 3.4, 0.7)
    # Seiten: untere Panzerschuerze, Schiessstaende, Trittleiter in der Mitte
    for v in (1, -1):
        for i, x in enumerate(STAND):
            stand(S, i, x, v)
        for i, x in enumerate((27.5, 1.0, -26.5, -45.5)):
            if f.schaden() == 2 and (i, v) == (2, 1):
                continue
            b = (15.0, 11.0, 15.0, 10.0)[i]
            A = auf((x, v * 18.45, 24.4), (0, v, 0))
            A = A if A.to_3x3().col[1].z > 0 else A @ hin(dreh=180)
            S.panzerplatte(A, [(-b / 2, -2.2), (b / 2, -2.2), (b / 2, 2.2), (-b / 2, 2.2)], 0.7, 'team' if i == 1 else 'weiss', 2.0, r=0.18)
        T = auf((1.0, v * 16.0, 16.6), (0, v, 0))
        S.tuer(T if T.to_3x3().col[1].z > 0 else T @ hin(dreh=180), 9.0, 8.6, 'weiss')
        for z in (4.6, 8.2, 11.4):
            S.riffel(hin(1.0, v * (18.6 - (z - 4.6) * 0.12), z), 7.6, 2.4)
        for x in (-3.4, 5.4):
            S.rohr([(x, v * 16.0, 12.6), (x, v * 18.4, 4.4)], 0.32, 'stahl', 7)
        S.leitung([(30, v * 13.6, 36.6), (-10, v * 13.6, 36.6), (-48, v * 13.6, 36.6)], 0.28, 'stahl', 4.2)
        # Auspuff und Kasten am Heck
        S.kiste(hin(-47.6, v * 20.4, 11.6), (8.6, 4.6, 8.6), 'weiss', 1)
        S.rohr([(-44, v * 12.0, 33.0), (-48.6, v * 15.6, 33.6), (-49.4, v * 15.8, 40.2)], 1.0, 'graphit', 12, 5)
        S.dreh(hin(-49.4, v * 15.8, 40.0), [(1.0, 0), (1.3, 0.2), (1.3, 2.4), (0.95, 2.4), (0.8, 0.6)], 'kupfer', 14, False)
        for i in range(3):                                     # Nebelwerfer
            S.dreh(auf((31.0 - i * 1.9, v * 12.6, 37.4), (0.45, v * 0.6, 0.62)), [(0.85, -0.6), (0.85, 2.4), (0.66, 2.5), (0.66, 1.6), (0, 1.5)], 'graphit', 12, False)
    # Dach: Kondensatorruecken in der Mitte, Luken, Lafette mit Fernglas
    S.kasten(hin(-10.5, 0, OBEN + 0.9), (58, 9.4, 1.8), 'graphit', 0.4)
    for i in range(6):
        x = 13.2 - i * 9.4
        X = hin(x, 0, OBEN + 3.4) @ VORN
        if f.schaden() == 2 and i in (1, 4):
            S.dreh(X, [(2.5, -3.4), (2.5, -1.0), (1.2, 0.6), (0, 0.4)], 'schwarz', 18)
            continue
        S.dreh(X, [(0, -3.9), (2.0, -3.8), (2.6, -3.2), (2.6, 3.2), (2.0, 3.8), (0, 3.9)], 'hell', 24)
        for a in range(6):
            S.dreh(X @ hin(z=-2.7 + a * 0.95), [(2.6, 0), (3.15, 0.05), (3.15, 0.3), (2.6, 0.35)], 'graphit', 24, False)
        if an():
            for z in (-3.1, 3.1):
                drehteil([(2.68, z - 0.22), (2.68, z + 0.22)], 'licht', wo=X, seiten=18, zu=False, schicht='licht')
        for v in (1, -1):
            S.kasten(hin(x, v * 3.7, OBEN + 2.6), (2.6, 1.0, 2.8), 'graphit', 0.2)
            S.rohr([(x + 2.8, v * 2.6, OBEN + 3.6), (x + 4.7, v * 3.4, OBEN + 3.0), (x + 6.6, v * 2.6, OBEN + 3.6)], 0.34, 'gummi', 7, 4)
    for i, (x, y) in enumerate(((19.5, 8.6), (3.0, -8.6), (-13.5, 8.6), (-30.0, -8.6))):
        S.luke(hin(x, y, OBEN), 2.7, 'team' if i == 0 else 'weiss')
    for x, y, art in ((3.0, 8.6, 'weiss'), (-13.5, -8.6, 'team'), (-30.0, 8.6, 'weiss'), (19.5, -8.6, 'weiss')):
        S.panzerplatte(hin(x, y, OBEN), [(-5.6, -2.9), (5.6, -2.9), (5.6, 2.9), (-5.6, 2.9)], 0.45, art, 2.1, r=0.16)
    for i in range(6):                                         # Lichtbalken ueber der Kanzel
        S.lampe(hin(32.2, -7.5 + i * 3.0, OBEN - 0.4), 0.95, korb=False)
    S.rohr([(31.4, -9.2, OBEN - 1.6), (31.4, 9.2, OBEN - 1.6)], 0.3, 'graphit', 6)
    S.kanister(hin(-43.0, 7.6, OBEN, dreh=90), 'plane')
    S.kanister(hin(-43.0, 10.2, OBEN, dreh=90), 'plane')
    S.plane(hin(-43.4, -7.6, OBEN, dreh=90), 8.0, 1.5, 'plane', 2)
    S.antenne(hin(-47.0, -11.0, OBEN), 20)
    S.antenne(hin(27.0, 10.6, OBEN), 13)
    # Kampframpe hinten mit Zylindern, Rueckleuchten
    H = auf((-54.0, 0, 21.0), (-1, 0, 0.04), (0, -1, 0))
    H = H if H.to_3x3().col[1].z > 0 else H @ hin(dreh=180)
    S.panzerplatte(H, [(-9.6, -8.6), (9.6, -8.6), (9.6, 7.0), (7.4, 9.6), (-7.4, 9.6), (-9.6, 7.0)], 0.9, 'weiss', 2.4, r=0.22)
    for u in (-5.4, 0, 5.4):
        S.kasten(H @ hin(u, 0.4, 1.2), (1.3, 14.6, 0.8), 'graphit', 0.2)
    S.griff(H @ hin(0, 7.4, 1.0), 3.0, 0.8)
    for v in (1, -1):
        S.rohr([(-53.0, v * 12.2, 30.5), (-55.6, v * 12.2, 22.0)], 0.75, 'graphit', 12)
        S.rohr([(-55.6, v * 12.2, 22.0), (-56.2, v * 11.0, 14.6)], 0.45, 'stahl', 10)
        S.dreh(auf((-54.3, v * 15.2, 18.6), (-1, 0, 0)), [(1.1, 0), (1.1, 0.7), (0.8, 0.9), (0, 0.95)], 'rot', 14)
        S.kasten(hin(-55.0, v * 7.0, 9.8), (2.4, 1.4, 2.8), 'graphit', 0.2)
    leuchte((-52.2, 0, 34.6), (0.3, 12.0, 0.7))
    # Streifen aus Licht entlang der Kante, unterbrochen
    if an():
        for v in (1, -1):
            for x in (17.0, 1.0, -15.0):
                quader((x, v * 18.55, 27.4), (5.0, 0.3, 0.45), 'licht', 0, schicht='licht')
    S.fertig()
    f.rauch((-20, 4, 38), (10, -6, 38), (-44, 6, 38), (46, 5, 26))
    if schaden < 2:
        for v in (1, -1):
            schrift('M-08', auf((-45.5, v * 18.95, 30.6), (0, v * WAND.y, WAND.z), (-v, 0, 0)), 3.4)


if __name__ == '__main__':
    f.haupt('JGMTRA', baue, sicht=dict(abstand=215, hoehe=16))
