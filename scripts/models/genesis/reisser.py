"""Reisser von Genesis: Raptor mit angeschraubten Panzerplatten.

  blender -b --factory-startup -P reisser.py -- <Ordner> [bild.png] [groesse] [proben]     JGNREI und Bewegungen _H _L _A _B _T

_H Stehen, _L Rennen (WEG Einheiten je Runde), _A Biss, _B Bruellen, _T Sterben.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bestie as b  # noqa: E402
from bestie import Vector, dreh, kurve, weich, zwei_glieder  # noqa: E402

MASS = 0.85
# Ort, halbe Breite, halbe Hoehe
RUMPF = [((-21, 0, 12.6), .10, .12), ((-17, 0, 12.0), .30, .36), ((-13, 0, 11.5), .55, .68), ((-9, 0, 11.1), .90, 1.12), ((-5.6, 0, 10.9), 1.35, 1.75), ((-2.6, 0, 10.9), 1.85, 2.45),
         ((0.4, 0, 11.0), 2.05, 2.75), ((3.4, 0, 10.9), 2.10, 2.85), ((6.2, 0, 11.3), 1.90, 2.60), ((8.0, 0, 12.3), 1.40, 2.05), ((9.5, 0, 14.0), 1.05, 1.55), ((10.7, 0, 15.8), .90, 1.28), ((11.8, 0, 17.2), .92, 1.12)]
RUMPFKNOCHEN = ['SCHWANZ5', 'SCHWANZ4', 'SCHWANZ3', 'SCHWANZ2', 'SCHWANZ1', 'BECKEN', 'BECKEN', 'BRUST', 'BRUST', 'HALS1', 'HALS2', 'HALS3']
HUEFTE, KNIE, FERSE, BALLEN = (0.3, 2.0, 10.4), (3.2, 2.5, 6.7), (-1.7, 2.3, 4.0), (0.5, 2.3, 0.75)
SCHULTER, ELLE, HAND = (6.7, 1.7, 9.8), (5.6, 2.3, 7.7), (7.9, 2.1, 6.9)
SCHWANZ = ['SCHWANZ1', 'SCHWANZ2', 'SCHWANZ3', 'SCHWANZ4', 'SCHWANZ5']
RUNDE, STAND = 15, 0.36
SCHRITT = 9.5                                       # so weit wandert der Fuss am Boden nach hinten
WEG = SCHRITT / STAND * MASS                        # Spieleinheiten je Runde


def baue():
    t = b.Bestie('JGNREI')
    q = t.knochen
    q('BECKEN', None, (0, 0, 11.0))
    for i, x in enumerate((-2.6, -5.6, -9.0, -13.0, -17.0)):
        q(f'SCHWANZ{i + 1}', f'SCHWANZ{i}' if i else 'BECKEN', (x, 0, (10.9, 10.9, 11.1, 11.5, 12.0)[i]))
    q('BRUST', 'BECKEN', (3.0, 0, 11.0))
    q('HALS1', 'BRUST', (8.0, 0, 12.3)), q('HALS2', 'HALS1', (9.5, 0, 14.0)), q('HALS3', 'HALS2', (10.7, 0, 15.8))
    q('KOPF', 'HALS3', (11.9, 0, 17.2)), q('KIEFER', 'KOPF', (12.5, 0, 16.9))
    for s, v in (('L', 1), ('R', -1)):
        m = lambda p: (p[0], v * p[1], p[2])
        q('OBEIN_' + s, 'BECKEN', m(HUEFTE)), q('UBEIN_' + s, 'OBEIN_' + s, m(KNIE)), q('FUSS_' + s, 'UBEIN_' + s, m(FERSE)), q('ZEHEN_' + s, 'FUSS_' + s, m(BALLEN))
        q('OARM_' + s, 'BRUST', m(SCHULTER)), q('UARM_' + s, 'OARM_' + s, m(ELLE)), q('HAND_' + s, 'UARM_' + s, m(HAND))

    c = t.kette
    c(RUMPF, RUMPFKNOCHEN, 0.6)
    # Schaedel: hinten breit, schmale Schnauze, Wulst ueber den Augen
    c([((11.9, 0, 17.4), 1.02, 1.08), ((13.2, 0, 17.75), 1.05, 1.00), ((14.6, 0, 17.65), .74, .80), ((16.2, 0, 17.35), .52, .60), ((17.7, 0, 17.05), .36, .42)], 'KOPF', 0.7)
    for v in (1, -1):
        c([((12.7, .74 * v, 18.55), .24, .17), ((14.0, .66 * v, 18.42), .22, .16), ((15.0, .42 * v, 18.05), .14, .10)], 'KOPF', 0.3)
        c([((12.2, .78 * v, 16.9), .40, .62), ((13.2, .74 * v, 16.8), .30, .50)], 'KOPF', 0.4)               # Kaumuskel
        c([((13.62, .98 * v, 17.95), .26, .24), ((13.72, .98 * v, 17.93), .26, .24)], 'KOPF', 0.2, ab=True)        # Augenhoehle
        c([((17.45, .32 * v, 17.32), .10, .07), ((17.65, .30 * v, 17.30), .10, .07)], 'KOPF', 0.08, ab=True)       # Nuestern
    # Unterkiefer steht in der Grundhaltung offen, sonst waechst er mit dem Oberkiefer zusammen
    c([((12.5, 0, 16.55), .78, .42), ((14.0, 0, 15.85), .58, .32), ((15.6, 0, 15.25), .40, .26), ((16.9, 0, 14.85), .28, .20)], 'KIEFER', 0.12)
    for v in (1, -1):
        m = lambda p: (p[0], v * p[1], p[2])
        c([(m((0.2, 1.35, 11.0)), 1.25, 2.15), (m((1.6, 2.1, 9.0)), 1.20, 1.75), (m(KNIE), .72, .92)], 'OBEIN_' + ('L' if v > 0 else 'R'), 1.7)
        S = 'L' if v > 0 else 'R'
        c([(m(KNIE), .72, .86), (m((1.6, 2.45, 5.95)), .80, 1.06), (m((-0.4, 2.35, 4.75)), .46, .58), (m(FERSE), .40, .50)], 'UBEIN_' + S, 0.5)
        c([(m(FERSE), .40, .50), (m((-0.6, 2.3, 2.3)), .36, .40), (m(BALLEN), .50, .46)], 'FUSS_' + S, 0.35)
        c([(m(BALLEN), .46, .42), (m((1.9, 2.35, .55)), .34, .32), (m((3.1, 2.38, .34)), .27, .24)], 'ZEHEN_' + S, 0.22)
        c([(m(BALLEN), .40, .40), (m((1.6, 3.05, .50)), .30, .30), (m((2.6, 3.50, .32)), .25, .23)], 'ZEHEN_' + S, 0.22)
        c([(m((0.35, 2.1, .95)), .30, .34), (m((1.05, 1.62, 1.30)), .28, .30), (m((1.55, 1.45, 1.75)), .24, .26)], 'ZEHEN_' + S, 0.22)
        c([(m((6.3, 1.35, 10.6)), .75, 1.05), (m(SCHULTER), .62, .80), (m(ELLE), .42, .48)], 'OARM_' + S, 0.7)
        c([(m(ELLE), .42, .46), (m((6.6, 2.25, 7.3)), .42, .44), (m(HAND), .26, .28)], 'UARM_' + S, 0.3)
        for i, (y, z) in enumerate(((.38, .10), (0, 0), (-.36, .06))):
            c([(m(HAND), .24, .22), (m((8.5, 2.1 + y, 6.45 + z)), .17, .16), (m((8.95, 2.1 + y * 1.3, 5.95 + z)), .13, .13)], 'HAND_' + S, 0.12)
    t.forme(0.12, 3900)
    np = b.np
    # Huefte: Der Oberschenkel gleitet unter der Flanke, oben dreht sich nichts mit
    for S, v in (('L', 1), ('R', -1)):
        t.gelenk('OBEIN_' + S, 1, 4, (0, 0, -1), lambda V, _: (V[:, 1] * v > 0) * np.clip((12.3 - V[:, 2]) / 4.2, 0, 1) * np.clip((V[:, 1] * v - .5) / 1.3, 0, 1) * np.clip(1.35 - abs(V[:, 0] - .8) / 3.0 + np.clip((9.0 - V[:, 2]) / 1.5, 0, 2), 0, 1))
        for kn, r in (('UBEIN_', .75), ('FUSS_', .45), ('ZEHEN_', .40)):
            e, J = t.K[kn + S]
            weiter = {'UBEIN_': FERSE, 'FUSS_': BALLEN, 'ZEHEN_': (3.1, 2.38, .34)}[kn]
            z = Vector((weiter[0], v * weiter[1], weiter[2]))
            t.gelenk(kn + S, r, 2, (z - J).normalized() + (J - t.K[e][1]).normalized())
        t.gelenk('OARM_' + S, .8, 2, (-.3, .6 * v, -1)), t.gelenk('UARM_' + S, .45, 2, (.4, 0, -1))
    for kn, r in (('BRUST', 1.6), ('HALS1', .9), ('HALS2', .7), ('HALS3', .7), ('KOPF', .55)):
        t.gelenk(kn, r, 2 if r > 1 else 1, (1, 0, .0 if kn == 'BRUST' else 1.2))
    for i in range(1, 6):
        t.gelenk(f'SCHWANZ{i}', 1.3, 1, (-1, 0, 0))

    def bauch(V, N):
        z = V[:, 2]
        im_rumpf = (V[:, 0] > -21) * (abs(V[:, 1]) < 1.9)
        return np.maximum(im_rumpf * np.clip((-N[:, 2] + 0.15) * 1.3, 0, 1) * (z > 7.8), (V[:, 0] > 7.5) * np.clip((-N[:, 2] + N[:, 0] * .5 - .1) * 1.6, 0, 1) * (z > 10.5) * (V[:, 0] < 15))
    t.farbe('flanke', lambda V, N: np.clip((12.4 + np.clip((V[:, 0] - 7) * 1.1, 0, 5) - V[:, 2]) / 3.4, 0, 1) * np.clip((V[:, 2] - 3) / 3, 0, 1))
    t.farbe('streifen', lambda V, N: np.clip((N[:, 2] + .75) * 1.3, 0, 1) * np.clip((V[:, 2] - 4) / 3, 0, 1) * np.clip((15.5 - V[:, 0]) / 2.5, 0, 1))
    t.farbe('bauch', bauch)
    t.farbe('dunkel', lambda V, N: b.np.maximum(b.np.clip((2.6 - V[:, 2]) / 2.0, 0, 1), b.np.maximum(b.np.clip((V[:, 0] - 15.8) / 2.0, 0, 1) * (V[:, 2] > 14), b.np.clip((-14 - V[:, 0]) / 5, 0, 1))))
    wunden = b.narben(RUMPF, (4.4, 88, 2.6, 60, 3), (-4.6, 70, 2.2, 50, 3), (-1.0, -92, 2.8, 65, 3), (9.6, -85, 1.6, 40, 2), (-10.5, -75, 1.5, 55, 2))
    t.haut.data.materials.append(b.haut((0.150, 0.150, 0.055), (0.330, 0.165, 0.050), (0.016, 0.015, 0.012), (0.56, 0.45, 0.27), streifen=0.30, narben=wunden))

    H, Z = b.horn(), b.zahn()
    metall, blech = b.metall(), b.metall('team', (0.60, 0.60, 0.60), (0.30, 0.30, 0.30), (0.30, 0.28, 0.26))
    auge, licht = b.einfach('auge', (0.95, 0.52, 0.04), schatten=0.1, oben=(0.9, 1.1)), b.einfach('licht', (1, 1, 1))
    schwarz = b.einfach('schwarz', (0.012, 0.011, 0.010), schatten=0.2)
    fleisch = b.einfach('maul', (0.30, 0.06, 0.05), schatten=0.8)
    for v, S in ((1, 'L'), (-1, 'R')):
        m = lambda *p: (p[0], v * p[1], p[2])
        t.kugel(m(13.66, .80, 17.93), .235, auge, 'KOPF')
        t.kugel(m(13.74, 1.005, 17.94), (.055, .04, .16), schwarz, 'KOPF', u=6, v=5)
        for i in range(8):                                           # Zaehne oben und unten
            u = i / 7
            x, y = 13.6 + 3.7 * u, (.66 - .36 * u)
            l = (.52, .40, .60, .42, .56, .38, .46, .34)[i]
            zo = 17.02 - .24 * u
            t.horn([m(x, y, zo + .12), m(x - .05, y + .03, zo - l * .5), m(x - .16, y, zo - l)], .115, Z, 'KOPF', seiten=4)
        for i in range(6):
            u = i / 5
            x, y = 13.9 + 2.8 * u, .50 - .26 * u
            zu = 16.18 - 1.13 * u
            t.horn([m(x, y, zu - .12), m(x + .02, y, zu + .2), m(x - .04, y - .02, zu + .42)], .095, Z, 'KIEFER', seiten=4)
        # Krallen, die grosse Sichel steht hoch
        t.horn([m(3.0, 2.38, .38), m(3.5, 2.38, .42), m(3.95, 2.38, .12)], .22, H, 'ZEHEN_' + S)
        t.horn([m(2.5, 3.46, .36), m(2.95, 3.66, .40), m(3.35, 3.84, .10)], .20, H, 'ZEHEN_' + S)
        t.horn([m(1.50, 1.45, 1.75), m(2.05, 1.42, 2.28), m(2.65, 1.40, 2.20), m(3.05, 1.38, 1.62), m(3.10, 1.36, 1.15)], .29, H, 'ZEHEN_' + S)
        for y, z in ((.38, .10), (0, 0), (-.36, .06)):
            t.horn([m(8.9, 2.1 + y * 1.3, 6.0 + z), m(9.25, 2.1 + y * 1.4, 5.75 + z), m(9.40, 2.1 + y * 1.4, 5.25 + z), m(9.28, 2.1 + y * 1.4, 4.85 + z)], .135, H, 'HAND_' + S)
    t.kugel((14.2, 0, 16.35), (1.9, .46, .16), fleisch, 'KIEFER')          # Zunge
    # Rueckenstacheln vom Nacken bis in den Schwanz
    def oben(x):
        for (p, _, h), (q_, _, g) in zip(RUMPF, RUMPF[1:]):
            if p[0] <= x <= q_[0]:
                u = (x - p[0]) / (q_[0] - p[0])
                return p[2] + (q_[2] - p[2]) * u + h + (g - h) * u
    for x, kn, l in ((-18, 'SCHWANZ5', .4), (-16, 'SCHWANZ4', .5), (-14.2, 'SCHWANZ4', .6), (-12.3, 'SCHWANZ3', .7), (-10.4, 'SCHWANZ3', .8), (-8.4, 'SCHWANZ2', .9), (-6.6, 'SCHWANZ2', 1.0), (-4.9, 'SCHWANZ1', 1.0), (-3.3, 'SCHWANZ1', 1.05)):
        z = oben(x)
        t.horn([(x + .30, 0, z - .15), (x + .05, 0, z + l * .55), (x - .55, 0, z + l)], .24, H, kn, seiten=5)
    for x, z, kn in ((9.3, 17.0, 'HALS3'), (8.6, 15.8, 'HALS2'), (10.3, 18.2, 'HALS3')):
        t.horn([(x + .35, 0, z - .35), (x, 0, z + .15), (x - .65, 0, z + .5)], .22, H, kn, seiten=5)
    # Panzer: sich ueberlappende Rueckenplatten in Spielerfarbe, Halsband mit Leuchten, Stirnplatte
    for x0, x1, breit, kn, ab in ((-2.4, .4, 54, 'BECKEN', .14), (.1, 3.0, 64, 'BECKEN', .28), (2.7, 5.5, 68, 'BRUST', .14), (5.2, 7.7, 60, 'BRUST', .28)):
        t.platte(RUMPF, x0, x1, breit, metall, kn, ab=ab, spitz=.10, gruppe='haut', laengs=4, quer=8)              # Stahl aussen
        for v in (1, -1):                                                                                 # darauf lackierte Felder, in der Mitte bleibt der Stahl frei
            t.platte(RUMPF, x0 + .34, x1 - .30, breit * .36, blech, kn, dick=.09, ab=ab + .20, laengs=3, quer=4, mitte=v * breit * .52)
            for x in (x0 + .20, x1 - .16):
                for g in (.10, .92):
                    t.niete(RUMPF, x, v * breit * g, ab + .24, .10, metall, kn)
    for x, kn in ((1.4, 'BECKEN'), (4.2, 'BRUST')):                       # Gurte halten sie
        t.platte(RUMPF, x - .28, x + .28, 180, metall, kn, dick=.14, ab=.06, laengs=1, quer=24, gruppe='haut')
    kopf = [((11.9, 0, 17.4), 1.02, 1.08), ((13.2, 0, 17.75), 1.05, 1.00), ((14.6, 0, 17.65), .74, .80), ((16.2, 0, 17.35), .52, .60)]
    t.platte(kopf, 12.1, 15.4, 34, blech, 'KOPF', dick=.14, ab=.12, laengs=5, quer=6)
    hals = [((8.4, 0, 12.75), 1.30, 1.92), ((9.5, 0, 14.0), 1.05, 1.55)]
    t.platte(hals, 8.7, 9.3, 180, metall, 'HALS1', dick=.24, ab=.12, laengs=1, quer=24, gruppe='haut')
    for g in (-125, -90, -55, 55, 90, 125):
        t.platte(hals, 8.84, 9.16, 11, licht, 'HALS1', dick=.12, ab=.34, laengs=1, quer=2, gruppe='licht', mitte=g)
    for x, kn, h in ((-1.0, 'BECKEN', 2.62), (1.5, 'BECKEN', 2.8), (4.1, 'BRUST', 2.8), (6.4, 'BRUST', 2.5)):
        z = oben(x)
        t.kugel((x, 0, z + .42), (.42, .20, .12), licht, kn, 'licht', u=8, v=4)
    return t


# ---- Bewegungen ------------------------------------------------------------------------------------------------------------
def masse():
    """Nach geaenderten Gelenken neu rechnen (tyrann.py)"""
    global L1, L2, L3, RUHE
    L1, L2, L3 = (math.hypot(a[0] - c[0], a[2] - c[2]) for a, c in ((HUEFTE, KNIE), (KNIE, FERSE), (FERSE, BALLEN)))
    RUHE = [math.degrees(math.atan2(c[0] - a[0], a[2] - c[2])) for a, c in ((HUEFTE, KNIE), (KNIE, FERSE), (FERSE, BALLEN))]


masse()


def stellung(weg=(0, 0, 0), nick=0, roll=0, gier=0, brust=(0, 0), hals=(0, 0), kopf=(0, 0, 0), maul=0, schwanz=(0, 0), welle=0, fuesse=None, fersen=None, zehen=None, arme=(0, 0), schwung=(None, None)):
    """Winkel in Grad. nick > 0 = nach unten; (nick, gier) bei brust, hals, schwanz je Glied. maul: 0 = zu, 30 = weit offen.
    fuesse: Ort der Ballen in der Welt (None = Grundhaltung), fersen: Drehung des Mittelfusses, zehen: Neigung."""
    Q = lambda n, g, r=0: dreh('z', g) @ dreh('y', n) @ dreh('x', r)
    R = {'BECKEN': Q(nick, gier, roll)}
    B = R['BECKEN']
    R['BRUST'] = B @ Q(*brust)
    vor = R['BRUST']
    for i in (1, 2, 3):
        vor = R[f'HALS{i}'] = vor @ Q(*hals)
    R['KOPF'] = vor @ Q(*kopf)
    R['KIEFER'] = R['KOPF'] @ dreh('y', maul - 20)
    vor = B
    for i, n in enumerate(SCHWANZ):
        vor = R[n] = vor @ Q(schwanz[0], schwanz[1] + welle * math.sin(i * 0.9))
    X0 = Vector((0, 0, 11.0)) + Vector(weg)
    for j, (S, v) in enumerate((('L', 1), ('R', -1))):
        h = X0 + B @ (Vector((HUEFTE[0], v * HUEFTE[1], HUEFTE[2])) - Vector((0, 0, 11.0)))
        z = Vector(fuesse[j]) if fuesse else Vector((BALLEN[0] + .85 * v, v * BALLEN[1], BALLEN[2]))          # im Stand ein Fuss vor dem anderen
        w3 = RUHE[2] + (fersen[j] if fersen else 0)
        a3 = math.radians(w3)
        f = (z.x - L3 * math.sin(a3), 0, z.z + L3 * math.cos(a3))
        o, u = zwei_glieder(h, f, L1, L2)
        if schwung[j]:                                      # Bein in der Luft: Winkel direkt
            o, u, w3 = schwung[j]
        R['OBEIN_' + S], R['UBEIN_' + S], R['FUSS_' + S] = dreh('y', RUHE[0] - o), dreh('y', RUHE[1] - u), dreh('y', RUHE[2] - w3)
        R['ZEHEN_' + S] = dreh('y', zehen[j] if zehen else 0)
        R['OARM_' + S] = R['BRUST'] @ dreh('y', arme[0]) @ dreh('x', 0)
        R['UARM_' + S] = R['OARM_' + S] @ dreh('y', arme[1])
        R['HAND_' + S] = R['UARM_' + S] @ dreh('y', arme[1] * 0.5)
    return R, weg


def rennen(i):
    t = i / RUNDE
    w = math.tau * t
    hoehe = lambda t: -1.3 + 0.55 * math.cos(2 * (math.tau * t - math.tau * (STAND / 2 + .25)))
    boden = lambda u: (BALLEN[0] + 1.2 + SCHRITT * (0.5 - u), BALLEN[2] + 0.5 * weich((u - .75) / .25))
    ferse = lambda u: kurve(u, (0, 8), (.45, 4), (1, -46))

    def winkel(u):
        """Beinwinkel am Anfang (u = 0) und Ende (1) der Zeit am Boden"""
        x, z = boden(u)
        a = RUHE[2] + ferse(u)
        f = (x - L3 * math.sin(math.radians(a)), 0, z + L3 * math.cos(math.radians(a)))
        return (*zwei_glieder((HUEFTE[0], 0, HUEFTE[2] + hoehe(u * STAND)), f, L1, L2), a)
    F, W, Z, G = [], [], [], []
    for v, versatz in ((1, 0.0), (-1, 0.5)):
        q = (t + versatz) % 1
        if q < STAND:                                       # am Boden: Fuss wandert gleichmaessig nach hinten, die Ferse hebt sich
            u = q / STAND
            x, z = boden(u)
            F.append((x, v * 1.6, z)), W.append(ferse(u)), Z.append(kurve(u, (0, -6), (.2, 0), (.65, 0), (1, 32))), G.append(None)
        else:                                               # in der Luft: Unterschenkel klappt nach hinten, dann greift das Bein nach vorn
            u = (q - STAND) / (1 - STAND)
            e, a = winkel(1), winkel(0)
            m = math.sin(math.pi * u ** .85)
            G.append((e[0] + (a[0] - e[0]) * weich(u * 1.15) + 8 * m, e[1] + (a[1] - e[1]) * weich(u) - 34 * m, e[2] + (a[2] - e[2]) * weich(u) + 10 * m))
            F.append((0, 0, 0)), W.append(0), Z.append(kurve(u, (0, 32), (.35, 50), (.8, -10), (1, -6)))
    return stellung((0, 0, hoehe(t)), 5 + 2.2 * math.sin(2 * w), 3.0 * math.sin(w), 3.5 * math.cos(w), (-2 - 2 * math.sin(2 * w), -3.5 * math.cos(w)), (11 - 1.5 * math.sin(2 * w), -.8 * math.cos(w)),
                    (-34 + 2 * math.sin(2 * w), 0, -2 * math.sin(w)), 5 + 3 * math.sin(2 * w), (-1.5 + 1.8 * math.sin(2 * w + 1), 5.0 * math.cos(w + .8)), 3, F, W, Z, (26 + 9 * math.sin(2 * w), -28), G)


def stehen(i, n=90):
    w = math.tau * i / n
    a = math.sin(w)
    schau = 13 * (weich((math.sin(w) + .2) * 1.6) - weich((-math.sin(w) + .2) * 1.6))
    return stellung((0, .12 * a, -.55 + .14 * math.sin(3 * w)), 1 + .6 * math.sin(3 * w), .8 * a, 0, (-1 - .9 * math.sin(3 * w), schau * .15), (1 + 1.0 * math.sin(3 * w + .6), schau * .8),
                    (-1 + 3 * math.sin(2 * w), schau * .9, 7 * math.sin(2 * w + .5)), 2 + 2 * math.sin(3 * w), (-.8 + .5 * math.sin(3 * w), 4.5 * math.sin(2 * w)), 3 * math.cos(2 * w), arme=(6 + 5 * math.sin(3 * w), -8 + 6 * math.sin(2 * w)))


def beissen(i, n=24):
    t = i / (n - 1)
    vor = kurve(t, (0, 0), (.22, -1.8), (.45, 4.6), (.62, 4.2), (1, 0))
    tief = kurve(t, (0, -.55), (.22, -2.2), (.45, -1.0), (.62, -1.9), (1, -.55))
    reiss = 16 * math.sin(math.tau * 2 * max(0, t - .5) / .3) * (0.5 < t < .8)              # schuettelt die Beute
    hals = kurve(t, (0, 1), (.22, -11), (.45, 17), (.62, 14), (1, 1))
    return stellung((vor, 0, tief), kurve(t, (0, 1), (.22, -7), (.45, 9), (.62, 7), (1, 1)), 0, 0, (kurve(t, (0, -1), (.22, -5), (.45, 4), (1, -1)), reiss * .2), (hals, reiss * .5),
                    (kurve(t, (0, -1), (.22, 24), (.42, -40), (.62, -30), (1, -1)), reiss * .6, reiss * .8), kurve(t, (0, 2), (.18, 22), (.38, 40), (.47, 3), (.8, 4), (1, 2)),
                    (kurve(t, (0, -.8), (.22, 5), (.45, -5), (1, -.8)), -reiss * .3), 0, arme=(kurve(t, (0, 6), (.22, 38), (.45, -55), (.62, 10), (1, 6)), kurve(t, (0, -8), (.22, -40), (.45, 25), (1, -8))),
                    fersen=(0, 0))


def bruellen(i, n=54):
    t = i / (n - 1)
    h = kurve(t, (0, 0), (.22, 1), (.72, 1), (1, 0))
    z = h * math.sin(t * 55) * 1.6
    return stellung((-.6 * h, 0, -.55 - .5 * h), 1 - 9 * h, 0, 0, (-1 - 5 * h, z * .5), (1 - 1 * h + z * .3, z * .4), (-1 - 6 * h, z, z), 2 + 36 * h, (-.8 + 4 * h, 8 * h * math.sin(t * 11)), 0, arme=(6 - 28 * h, -8 + 12 * h))


def sterben(i, n=42, liegt=-8.75):
    """Knickt ein, stuerzt nach vorn auf die linke Seite und rutscht aus."""
    t = i / (n - 1)
    f = kurve(t, (0, 0), (.18, .12), (.52, 1), (1, 1))
    roll = -84 * f
    z = kurve(t, (0, -.55), (.2, -2.4), (.52, liegt + .15), (.60, liegt + .55), (.70, liegt), (1, liegt))
    x = kurve(t, (0, 0), (.2, 1.0), (.55, 5.0), (1, 6.2))
    zuck = 5 * math.sin(t * 40) * max(0, 1 - abs(t - .75) / .2)
    A = stellung((x, -1.0 * f, z), kurve(t, (0, 1), (.2, 9), (.5, 2), (1, 0)), roll, 8 * f, (3 * f, 0), (kurve(t, (0, 1), (.25, -12), (.6, 5), (1, 3)), 0), (kurve(t, (0, -1), (.25, 12), (.6, 4), (1, 6)), 0, 0),
                 kurve(t, (0, 2), (.2, 32), (.6, 20), (1, 14)), (kurve(t, (0, 0), (.3, -5), (.65, 1), (1, 0)), kurve(t, (0, 0), (.4, 6), (1, 3))), 0, arme=(20 * f, 14 * f + zuck))
    R, weg = A
    B = R['BECKEN']
    for S, d in (('L', 0), ('R', 1)):                             # Beine loesen sich vom Boden und haengen am liegenden Koerper
        O, U, K, Zz = (B @ dreh('y', g) for g in ((26 - 30 * d + zuck, 40 - 26 * d + zuck, 22 - 10 * d, 40)))
        for q, ziel in (('OBEIN_', O), ('UBEIN_', U), ('FUSS_', K), ('ZEHEN_', Zz)):
            R[q + S] = R[q + S].slerp(ziel, weich((t - .10) / .34))
    return R, weg


def bewegungen():
    return [('_H', [stehen(i) for i in range(91)], 30), ('_L', [rennen(i) for i in range(RUNDE + 1)], 30), ('_A', [beissen(i) for i in range(24)], 30), ('_B', [bruellen(i) for i in range(54)], 30),
            ('_T', [sterben(i) for i in range(42)], 30)]


if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:]
    t = baue()
    t.schreibe(arg[0], bewegungen(), int(arg[2]) if len(arg) > 2 else 2048, 512, int(arg[3]) if len(arg) > 3 else 48, MASS, kasten=(8, 3, 7.5))
    if len(arg) > 1 and arg[1]:
        S = stehen(0)
        for i in range(0, RUNDE, 2):
            R = rennen(i)[0]
            print('Schenkel', i, [round(2 * math.degrees(math.asin(max(-1, min(1, R[q].y)))) ) for q in ('OBEIN_L', 'UBEIN_L', 'FUSS_L', 'OBEIN_R')])
        if os.environ.get('NAH'):
            t.bilder(arg[0], arg[1], [(S, 40, 22), (rennen(2), 60, 30), (beissen(8), 30, 12), (bruellen(25), -40, 15)], breite=960, hoehe=720, spalten=2, blick=(2, 0, 9), abstand=58)
            sys.exit()
        t.bilder(arg[0], arg[1], [(S, 35, 18), (S, 90, 6), (S, 150, 30), (S, 8, 10)] + [(rennen(i), 90, 6) for i in (0, 2, 4, 6, 8, 10, 12, 14)] + [(beissen(i), 65, 12) for i in (0, 5, 9, 12)] + [(bruellen(25), 50, 8), (sterben(12), 60, 20), (sterben(20), 60, 25), (sterben(41), 60, 35)],
                 blick=(-1.5, 0, 9), abstand=82)
