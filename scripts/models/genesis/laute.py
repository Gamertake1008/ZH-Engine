"""Stimmen der Urzeitbestien und ihre Waffengeräusche: Brüllen, Schnauben, Kreischen, Biss, Stampfen, Rammstoß, Säure, Stacheln.

  py -3.14 laute.py <Zielordner>      (zum Anhören)

Alles berechnet, keine Aufnahmen. Eine Stimme entsteht wie beim Tier: Kehlkopf (rauer, unruhiger Grundton mit
Untertönen), Rachen (Resonanzen, die sich mit dem Maul öffnen) und Atem. 16 Bit, mono, 44100 Hz, feste Zufallszahlen,
also bei jedem Bau dieselben Klänge. Die Ereignisse stehen in GameData/Judgement/genesis.py (toene).
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from mercer.toene import RATE, _band, _room, _sweep, _time, _unit, _wav


def _langsam(n, hz, rnd):
    """Zufallskurve, die sich etwa hz-mal je Sekunde ändert, Streuung 1"""
    k = max(4, int(n / RATE * hz) + 3)
    return np.interp(np.linspace(0, k - 1, n), np.arange(k), rnd.standard_normal(k))


def _kurve(t, punkte):
    """punkte: Werte gleichmäßig über die Dauer verteilt, weich verbunden"""
    x = np.linspace(0, 1, len(punkte))
    p = t / t[-1]
    i = np.clip(np.searchsorted(x, p, 'right') - 1, 0, len(punkte) - 2)
    f = (p - x[i]) / (x[i + 1] - x[i])
    f = f * f * (3 - 2 * f)
    w = np.array(punkte, float)
    return w[i] * (1 - f) + w[i + 1] * f


def _rachen(x, resonanzen):
    """Resonanzen des Rachens: (Hz, Güte, Stärke)"""
    f = np.fft.rfftfreq(len(x), 1 / RATE)
    g = 0.03 / (1 + (f / 4000) ** 2)
    for mitte, guete, laut in resonanzen:
        g = g + laut / np.sqrt(1 + (guete * (f / mitte - mitte / np.maximum(f, 1))) ** 2)
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))


def stimme(dauer, ton, rachen, rau, atem, seed, auf=(0, 1, .9, 0), huelle=(0, 1, .9, .6, 0), flattern=0.0, raum=0.3):
    """ton: Grundtonkurve in Hz; rachen: Resonanzen bei offenem Maul; rau 0..1; atem 0..1; auf: Maulöffnung; flattern: (Hz, Tiefe)"""
    rnd = np.random.default_rng(seed)
    t = _time(dauer)
    n = len(t)
    f0 = _kurve(t, ton) * (1 + 0.012 * _langsam(n, 9, rnd) + rau * 0.045 * _langsam(n, 38, rnd))
    if flattern:
        f0 = f0 * (1 + flattern[1] * np.sin(2 * np.pi * flattern[0] * t + rnd.random() * 6))
    p = np.cumsum(f0) / RATE
    kehle = np.zeros(n)
    for h in range(1, 40):                                              # Stimmlippen: Obertöne, die zur Höhe hin schwächer werden
        kehle += np.where(f0 * h < 9000, np.sin(2 * np.pi * h * p + 0.35 * h * rau * _langsam(n, 14, rnd)) / h ** (1.0 + 0.25 * (1 - rau)), 0)
    # Rauheit: Untertöne auf halber und drittel Höhe und unregelmäßiges Schnarren
    schnarr = 0.5 + 0.5 * np.sin(np.pi * p + 1.5 * _langsam(n, 7, rnd))
    drittel = 0.5 + 0.5 * np.sin(2 * np.pi * p / 3)
    kehle *= 1 - rau * (0.55 * schnarr + 0.25 * drittel)
    hauch = _unit(_band(rnd.standard_normal(n), 180, 7000)) * (1 - 0.7 * rau * schnarr) * (0.8 + 0.25 * _langsam(n, 25, rnd))
    quelle = _unit(kehle) * (1 - 0.6 * atem) + atem * hauch
    offen = _rachen(quelle, rachen)
    zu = _rachen(quelle, [(m * 0.62, g * 1.3, s * (1 if i == 0 else 0.25)) for i, (m, g, s) in enumerate(rachen)])
    maul = np.clip(_kurve(t, auf), 0, 1)
    x = _unit(offen) * maul + 0.7 * _unit(zu) * (1 - maul)
    brust = np.sin(2 * np.pi * p) + 0.6 * np.sin(np.pi * p)
    x = _unit(x) + 0.2 * _unit(brust) * (1 if np.mean(f0) < 200 else 0.2)
    x = np.tanh(1.5 * _unit(x) * _kurve(t, huelle) * (1 + 0.12 * _langsam(n, 11, rnd)))
    return _wav(_room(x, rnd, 0.35 + raum, raum * 0.6), 0.86)


# Grundton, Rachen, Rauheit, Atem, Dauer und Flattern je Art
ARTEN = {
    'rei': dict(ton=(430, 820, 640, 380), rachen=((950, 3, 1), (2300, 5, .8), (3700, 6, .5)), rau=.55, atem=.25, dauer=.55),
    'tyr': dict(ton=(70, 128, 112, 58), rachen=((330, 2.5, 1), (820, 4, .8), (1900, 5, .4)), rau=.95, atem=.35, dauer=1.7),
    'ram': dict(ton=(92, 138, 120, 78), rachen=((400, 3, 1), (950, 4, .6), (2200, 5, .25)), rau=.6, atem=.3, dauer=1.05),
    'bol': dict(ton=(58, 80, 66, 48), rachen=((270, 2.5, 1), (640, 4, .6), (1500, 5, .2)), rau=.75, atem=.3, dauer=1.1),
    'sta': dict(ton=(125, 205, 165, 105), rachen=((470, 3, 1), (1150, 5, .6), (2500, 6, .3)), rau=.45, atem=.25, dauer=.95),
    'spu': dict(ton=(105, 150, 95, 70), rachen=((520, 2.5, .8), (1700, 3, 1), (3900, 3, .8)), rau=.8, atem=.75, dauer=.85, flattern=(19, .14)),
    'lan': dict(ton=(120, 215, 185, 105), rachen=((330, 4, 1), (700, 6, .5), (1700, 7, .15)), rau=.12, atem=.12, dauer=1.9, flattern=(4.5, .025)),
    'flu': dict(ton=(950, 1550, 1250, 700), rachen=((1500, 3, 1), (3100, 4, .9), (5200, 5, .5)), rau=.5, atem=.3, dauer=.75, flattern=(23, .05)),
    'pac': dict(ton=(165, 262, 246, 170), rachen=((250, 6, 1), (520, 7, .7), (1050, 7, .3)), rau=.06, atem=.1, dauer=1.0, flattern=(5.5, .015)),
    'beh': dict(ton=(38, 74, 62, 30), rachen=((210, 2, 1), (520, 3, .9), (1300, 4, .45)), rau=1.0, atem=.45, dauer=3.0),
}


def art(name):
    """Auswahl (a), Befehl (b, kurz), Angriff (c, laut und offen), Tod (t)"""
    a = ARTEN[name]
    start = 1000 + 100 * list(ARTEN).index(name)
    aus = {}

    def laut(kurz, nr, dauer, hoch, rau, auf, huelle, ton=None):
        f = 1 + (0, -.07, .06)[nr % 3]
        w = [x * hoch * f for x in (ton or a['ton'])]
        aus[f'jgn{name}{kurz}{nr + 1}'] = stimme(a['dauer'] * dauer * (1, 1.12, .92)[nr % 3], w, a['rachen'], min(1, a['rau'] * rau), a['atem'], start + ord(kurz[0]) + 7 * nr, auf, huelle, a.get('flattern', 0),
                                              .55 if name in ('tyr', 'beh') else .3)
    t0, t1, t2, t3 = a['ton']
    for i in range(3):
        laut('a', i, .85, .9, .8, (0, .55, .5, .1), (0, .9, 1, .5, 0))
    for i in range(2):
        laut('b', i, .45, .85, .7, (0, .3, .1), (0, 1, .5, 0), (t0, t2, t3))
    for i in range(3):
        laut('c', i, 1.0, 1.12, 1.15, (.2, 1, 1, .7, .1), (0, 1, .95, .75, 0))
    laut('t', 0, 1.35, 1.0, 1.1, (.6, 1, .6, .2, 0), (0, 1, .8, .45, .2, 0), (t1, t1 * 1.05, t2 * .8, t3 * .7, t3 * .5))
    return aus


def biss(hoch, seed):
    """Zuschnappen: Luftzug, Zähne aufeinander, Reißen"""
    rnd = np.random.default_rng(seed)
    t = _time(.34)
    zug = _band(rnd.standard_normal(len(t)), 300, 2600) * np.exp(-((t - .035) / .025) ** 2)
    klack = np.zeros(len(t))
    for k, w in ((.075, 1), (.083, .6), (.094, .4)):
        s = np.maximum(t - k, 0)
        klack += w * (t >= k) * (np.sin(2 * np.pi * 980 * hoch * s) * np.exp(-s / .008) + .6 * np.sin(2 * np.pi * 2350 * hoch * s) * np.exp(-s / .004))
    s = np.maximum(t - .08, 0)
    dumpf = (t >= .08) * np.sin(_sweep(s, 210 * hoch, 85, 30)) * np.exp(-s / .035)
    reisst = (t >= .1) * _band(rnd.standard_normal(len(t)) * (rnd.random(len(t)) < .06), 500, 5200)
    x = .35 * zug / np.max(np.abs(zug)) + .8 * klack + .8 * dumpf + .5 * reisst / np.max(np.abs(reisst)) * np.exp(-s / .06)
    return _wav(_room(x, rnd, .2, .2), .8)


def stampfen(hoch, seed, wucht=1.0):
    """Ein schweres Bein trifft den Boden"""
    rnd = np.random.default_rng(seed)
    t = _time(.7)
    x = np.sin(_sweep(t, 125 * hoch, 34 * hoch, 22)) * np.exp(-t / (.13 * wucht))
    erde = _band(rnd.standard_normal(len(t)), 90, 900) * np.exp(-t / .07)
    kies = _band(rnd.standard_normal(len(t)) * (rnd.random(len(t)) < .015), 900, 6000) * np.exp(-t / .16)
    return _wav(_room(x + .55 * erde / np.max(np.abs(erde)) + .28 * kies / np.max(np.abs(kies)), rnd, .3, .25), .88)


def rammt(hoch, seed):
    """Hörner treffen Blech: dumpfer Schlag, das Blech beult sich und klingt nach"""
    rnd = np.random.default_rng(seed)
    t = _time(.8)
    x = np.sin(_sweep(t, 165 * hoch, 42, 24)) * np.exp(-t / .1)
    blech = sum(w * np.sin(2 * np.pi * f * hoch * t + rnd.random() * 6) * np.exp(-t / d) for f, w, d in ((318, .5, .11), (547, .45, .09), (871, .35, .07), (1423, .25, .05), (2210, .18, .035)))
    knirsch = _band(rnd.standard_normal(len(t)) * (rnd.random(len(t)) < .05), 400, 4200) * np.exp(-t / .12)
    return _wav(_room(x + .75 * blech + .5 * knirsch / np.max(np.abs(knirsch)), rnd, .35, .3), .88)


def spuckt(hoch, seed):
    """Würgen im Hals, dann schießt der Strahl heraus"""
    rnd = np.random.default_rng(seed)
    t = _time(.55)
    gurgel = _band(rnd.standard_normal(len(t)), 160, 900) * (.5 + .5 * np.sin(_sweep(t, 34, 70, 3))) * np.exp(-((t - .1) / .07) ** 2)
    s = np.maximum(t - .16, 0)
    strahl = (t >= .16) * _band(rnd.standard_normal(len(t)), 700, 6500) * (1 - np.exp(-s / .008)) * np.exp(-s / .09)
    ploep = (t >= .15) * np.sin(_sweep(np.maximum(t - .15, 0), 240 * hoch, 620 * hoch, 18)) * np.exp(-np.maximum(t - .15, 0) / .03)
    return _wav(_room(.8 * gurgel / np.max(np.abs(gurgel)) + .8 * strahl / np.max(np.abs(strahl)) + .5 * ploep, rnd, .2, .2), .8)


def saeure(hoch, seed):
    """Klatscher, dann zischt und brodelt es"""
    rnd = np.random.default_rng(seed)
    t = _time(1.5)
    klatsch = _band(rnd.standard_normal(len(t)), 250, 3800) * np.exp(-t / .035) + .6 * np.sin(_sweep(t, 190 * hoch, 70, 25)) * np.exp(-t / .05)
    zisch = _band(rnd.standard_normal(len(t)), 3000, 11000) * (1 - np.exp(-t / .05)) * np.exp(-t / .42) * (1 + .35 * _langsam(len(t), 30, rnd))
    blasen = np.zeros(len(t))
    for _ in range(38):                                                 # platzende Blasen: kurze Töne, die nach oben ziehen
        k = int(rnd.random() ** 1.4 * 1.15 * RATE) + 1500
        s = _time(.02 + .03 * rnd.random())
        f = (260 + 900 * rnd.random()) * hoch
        blasen[k:k + len(s)] += rnd.random() * np.sin(2 * np.pi * (f * s + f * 9 * s ** 2)) * np.exp(-s / .009)
    return _wav(_room(klatsch / np.max(np.abs(klatsch)) + .34 * zisch / np.max(np.abs(zisch)) + .4 * blasen * np.exp(-t / .7), rnd, .25, .2), .82)


def stachel(hoch, seed):
    """Schnalzen der Sehne und ein pfeifender Stachel"""
    rnd = np.random.default_rng(seed)
    t = _time(.3)
    schnalz = np.sin(_sweep(t, 620 * hoch, 150 * hoch, 40)) * np.exp(-t / .022) + .5 * _band(rnd.standard_normal(len(t)), 1500, 8000) * np.exp(-t / .006)
    pfeift = _band(rnd.standard_normal(len(t)), 1800 * hoch, 4200 * hoch) * np.sin(np.pi * np.clip(t / .22, 0, 1)) * np.exp(-t / .09)
    return _wav(_room(schnalz + .45 * pfeift / np.max(np.abs(pfeift)), rnd, .15, .15), .72)


def frisst(hoch, seed):
    """Schmatzen und Knacken"""
    rnd = np.random.default_rng(seed)
    t = _time(.95)
    x = np.zeros(len(t))
    for k in (.02, .27, .55):
        s = np.maximum(t - k - .02 * rnd.random(), 0)
        x += (s > 0) * _unit(_band(rnd.standard_normal(len(t)), 220 * hoch, 1500)) * (1 - np.exp(-s / .012)) * np.exp(-s / .05) * .5
        for _ in range(4):
            j = np.maximum(s - .015 - .07 * rnd.random(), 0)
            x += (j > 0) * (.3 + .5 * rnd.random()) * np.sin(2 * np.pi * (900 + 1500 * rnd.random()) * hoch * j) * np.exp(-j / .004)
    return _wav(_room(x, rnd, .2, .2), .75)


def build_files():
    k = {}
    for name in ARTEN:
        k.update(art(name))
    for name, was, hoehen in (('biss', biss, (1.0, .88, 1.13)), ('gbiss', biss, (.52, .46)), ('stampf', stampfen, (1.0, .9, 1.12)), ('ramm', rammt, (1.0, .9, 1.1)), ('spuck', spuckt, (1.0, .87)),
                              ('saeure', saeure, (1.0, .88, 1.14)), ('stachel', stachel, (1.0, .9, 1.12, 1.22)), ('friss', frisst, (1.0, .8))):
        k.update({f'jgn{name}{i + 1}': was(h, 5000 + 50 * len(k) + i) for i, h in enumerate(hoehen)})
    return {f'Data\\Audio\\Sounds\\{n}.wav': d for n, d in k.items()}


if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    gesamt = 0
    for name, data in build_files().items():
        open(os.path.join(sys.argv[1], name.split('\\')[-1]), 'wb').write(data)
        gesamt += len(data)
    print(len(os.listdir(sys.argv[1])), 'Klänge', gesamt // 1024, 'KB')
