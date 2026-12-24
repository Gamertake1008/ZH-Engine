"""Cyborg-Stimmen für General Mercer: rechnet die englischen Originalstimmen des Spiels um.

  py -3.14 stimmen.py <JudgementDaten.big> <Ordner mit den .big des Spiels> <Ausgabeordner> [nur diese,Töne]

Welche Töne gebraucht werden, steht in Data\\INI\\Voice\\JudgementMercerGeneral.ini: jgm<Art>_<Original>.
Die Ergebnisse stammen aus EA-Aufnahmen: nie ins Git, nur ins Paket MercerZH.big (paket.py nimmt sie auf).

Aufbau: Tonhöhe verschieben, dann ein Vocoder (die Hüllkurve der Sprache formt einen Ton, der in Halbtonstufen
der Sprachmelodie folgt), gemischt mit der verschobenen Stimme, dazu ein kurzer metallischer Nachhall.
Das Original bleibt immer beigemischt, sonst versteht man die Befehle nicht mehr.
"""
import glob
import io
import os
import re
import struct
import sys
import wave
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy import signal

# Art: Halbtöne, Grundton des Trägers in Hz, Anteil Vocoder, metallischer Kamm (ms, Stärke), Hall (s, Anteil), Funkband (Hz), zweite Stimme (Halbtöne, Anteil)
ARTEN = {
    'c': dict(tiefe=-1.5, ton=108, vocoder=0.62, kamm=(4.3, 0.42), hall=(0.18, 0.10), band=(110, 9500), chor=(-12, 0.16)),    # Cyborg
    't': dict(tiefe=-2.6, ton=82, vocoder=0.58, kamm=(6.1, 0.46), hall=(0.24, 0.13), band=(80, 9000), chor=(-12, 0.28)),      # Titan: schwere Rüstung
    'g': dict(tiefe=0.8, ton=138, vocoder=0.52, kamm=(2.7, 0.40), hall=(0.30, 0.15), band=(170, 10000), chor=(7, 0.10)),      # Ghost: leise, hell
    'p': dict(tiefe=-1.5, ton=96, vocoder=0.58, kamm=(5.2, 0.44), hall=(0.14, 0.09), band=(170, 7500), chor=(-12, 0.14)),     # Panzer und Fahrzeuge
    's': dict(tiefe=-3.5, ton=62, vocoder=0.58, kamm=(8.3, 0.50), hall=(0.50, 0.20), band=(55, 8500), chor=(-12, 0.42)),      # Goliath und Super-Mech
    'f': dict(tiefe=-0.7, ton=118, vocoder=0.54, kamm=(3.4, 0.38), hall=(0.10, 0.07), band=(260, 6500), chor=(-5, 0.08)),     # Flieger: Funk im Helm
}
RATE = 44100


def archiv(pfad):
    with open(pfad, 'rb') as f:
        if f.read(4) not in (b'BIGF', b'BIG4'):
            return {}
        f.seek(8)
        n = struct.unpack('>I', f.read(4))[0]
        f.seek(0)
        kopf = f.read(4 << 20)
    d, o = {}, 16
    for _ in range(n):
        a, l = struct.unpack('>II', kopf[o:o + 8])
        e = kopf.index(b'\0', o + 8)
        d[kopf[o + 8:e].decode('latin-1').lower()] = (pfad, a, l)
        o = e + 1
    return d


def holen(ort):
    pfad, a, l = ort
    with open(pfad, 'rb') as f:
        f.seek(a)
        return f.read(l)


def laden(roh):
    """Die Aufnahme als Zahlen in RATE. Einige Originale sind mit IMA-ADPCM gepackt."""
    def stueck(k):
        i = roh.index(k, 12)
        l = struct.unpack('<I', roh[i + 4:i + 8])[0]
        return roh[i + 8:i + 8 + l]
    fmt, daten = stueck(b'fmt '), stueck(b'data')
    art, kanaele, rate, _, block, bits = struct.unpack('<HHIIHH', fmt[:16])
    if art == 1:
        x = np.frombuffer(daten[:len(daten) // 2 * 2], '<i2').astype(float) if bits == 16 else (np.frombuffer(daten, 'u1').astype(float) - 128) * 256
        x = x[:len(x) // kanaele * kanaele].reshape(-1, kanaele).mean(axis=1)
    elif art == 17:
        x = adpcm(daten, block, kanaele)
    else:
        raise ValueError(f'unbekanntes Format {art}')
    g = np.gcd(rate, RATE)
    return signal.resample_poly(x / 32768, RATE // g, rate // g)


def adpcm(daten, block, kanaele):
    tab = [7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45, 50, 55, 60, 66, 73, 80, 88, 97, 107, 118, 130, 143, 157, 173, 190, 209, 230, 253, 279, 307, 337, 371, 408, 449, 494, 544, 598, 658, 724, 796, 876, 963, 1060, 1166, 1282, 1411, 1552, 1707, 1878, 2066, 2272, 2499, 2749, 3024, 3327, 3660, 4026, 4428, 4871, 5358, 5894, 6484, 7132, 7845, 8630, 9493, 10442, 11487, 12635, 13899, 15289, 16818, 18500, 20350, 22385, 24623, 27086, 29794, 32767]
    sprung = [-1, -1, -1, -1, 2, 4, 6, 8]
    aus = [[] for _ in range(kanaele)]
    for b in range(0, len(daten) - 4 * kanaele + 1, block):
        teil = daten[b:b + block]
        stand = [list(struct.unpack('<hBx', teil[4 * k:4 * k + 4])) for k in range(kanaele)]
        for k in range(kanaele):
            aus[k].append(stand[k][0])
        o = 4 * kanaele
        while o + 4 * kanaele <= len(teil):
            for k in range(kanaele):
                w, i = stand[k]
                for by in teil[o:o + 4]:
                    for q in (by & 15, by >> 4):
                        s = tab[i]
                        d = (s >> 3) + (s if q & 4 else 0) + (s >> 1 if q & 2 else 0) + (s >> 2 if q & 1 else 0)
                        w = max(-32768, min(32767, w - d if q & 8 else w + d))
                        i = max(0, min(88, i + sprung[q & 7]))
                        aus[k].append(w)
                stand[k] = [w, i]
                o += 4
    return np.mean([a[:min(map(len, aus))] for a in aus], axis=0)


def verschieben(x, halbtoene):
    """Tonhöhe ändern, Dauer behalten: strecken (WSOLA) und neu abtasten."""
    if abs(halbtoene) < 0.05:
        return x
    f = 2 ** (halbtoene / 12)                           # < 1: tiefer
    n, hop, such = 1764, 882, 420                       # 40 ms Fenster
    fenster = np.hanning(n + 1)[:n]
    ziel = int(len(x) * f)
    q = np.concatenate([np.zeros(n), x, np.zeros(2 * n)])
    aus, summe = np.zeros(ziel + 3 * n), np.zeros(ziel + 3 * n)
    vor = None
    for i in range(0, ziel + n, hop):
        mitte = int(i / f) + n // 2
        if mitte + such + n >= len(q):
            break
        best = mitte
        if vor is not None and np.any(vor):
            gebiet = q[max(0, mitte - such):mitte + such + n]
            c = signal.fftconvolve(gebiet, vor[::-1], 'valid')
            e = np.sqrt(np.maximum(signal.fftconvolve(gebiet ** 2, np.ones(n), 'valid'), 1e-9))
            best = max(0, mitte - such) + int(np.argmax(c / e))
        aus[i:i + n] += q[best:best + n] * fenster
        summe[i:i + n] += fenster
        vor = q[best + hop:best + hop + n]
        if len(vor) < n:
            break
    aus = (aus / np.maximum(summe, 0.2))[n // 2:n // 2 + ziel]
    y = signal.resample(aus, len(x))
    return y


def grundton(x):
    """Stimmhafte Grundfrequenz je 10 ms (0 = stimmlos) und wie stimmhaft es ist."""
    hop, n = 441, 1764
    y = signal.sosfiltfilt(signal.butter(4, [70, 900], 'bandpass', fs=RATE, output='sos'), x)
    y = np.concatenate([np.zeros(n // 2), y, np.zeros(n)])
    f0, wie = [], []
    laut = np.sqrt(np.mean(x ** 2)) + 1e-9
    for i in range(0, len(x), hop):
        r = y[i:i + n]
        a = signal.fftconvolve(r, r[::-1])[n - 1:]
        lo, hi = RATE // 330, RATE // 70
        k = lo + int(np.argmax(a[lo:hi]))
        g = a[k] / (a[0] + 1e-9)
        an = np.sqrt(a[0] / n) > 0.12 * laut
        f0.append(RATE / k if an and g > 0.35 else 0)
        wie.append(np.clip((g - 0.25) / 0.35, 0, 1) if an else 0)
    f0 = signal.medfilt(np.array(f0), 7)
    return f0, signal.savgol_filter(np.array(wie), 7, 1) if len(wie) > 7 else np.array(wie)


def traeger(f0, wie, laenge, ton, wuerfel):
    """Zwei Sägezähne, die der Melodie in Halbtonstufen folgen, und Rauschen für die stimmlosen Laute."""
    da = f0[f0 > 0]
    mitte = np.median(da) if len(da) else 120
    stufe = np.zeros(len(f0))
    letzte = 0.0
    for i, f in enumerate(f0):
        if f > 0:
            letzte = np.round(np.clip(0.75 * 12 * np.log2(f / mitte), -5, 7))
        stufe[i] = letzte
    t = np.arange(laenge) / RATE
    hz = ton * 2 ** (np.interp(t * 100, np.arange(len(stufe)), signal.medfilt(stufe, 9)) / 12)
    s = np.zeros(laenge)
    for verstimmt, g in ((1.0, 1.0), (1.006, 0.7), (0.5, 0.35)):
        ph = np.cumsum(hz * verstimmt / RATE)
        oben = np.zeros(laenge)
        for k in range(1, 90):                          # nur Obertöne unter der halben Abtastrate: kein Klirren
            an = hz * verstimmt * k < 10500
            if not an.any():
                break
            oben += an * np.sin(2 * np.pi * k * ph) / k ** 0.75
        s += g * oben
    v = np.clip(np.interp(t * 100, np.arange(len(wie)), wie), 0, 1)
    r = wuerfel.standard_normal(laenge)
    return s / np.std(s) * (0.25 + 0.75 * v) + r / np.std(r) * (0.12 + 0.88 * (1 - v))


def vocoder(x, tr, baender=30):
    ecken = np.geomspace(90, 10500, baender + 1)
    glatt = signal.butter(2, 42, fs=RATE, output='sos')
    aus = np.zeros(len(x))
    for a, b in zip(ecken, ecken[1:]):
        f = signal.butter(3, [a, b], 'bandpass', fs=RATE, output='sos')
        h = np.maximum(signal.sosfiltfilt(glatt, np.abs(signal.sosfiltfilt(f, x))), 0)
        c = signal.sosfiltfilt(f, tr)
        ch = np.maximum(signal.sosfiltfilt(glatt, np.abs(c)), 0)
        aus += c * h / (ch + 0.02 * np.max(ch) + 1e-9)
    return aus


def pegel(x):
    """Lautstärke der lauten Stellen (so laut wirkt die Stimme), ohne die Pausen."""
    e = np.sqrt(signal.fftconvolve(x ** 2, np.ones(882) / 882, 'same').clip(0))
    laut = e > 0.2 * e.max()
    return np.sqrt(np.mean(x[laut] ** 2)) + 1e-9


def umrechnen(x, art, saat=0):
    p = ARTEN[art]
    wuerfel = np.random.default_rng(saat)
    vorher = pegel(x)
    nach = int((0.05 + p['hall'][0]) * RATE)
    x = np.concatenate([x, np.zeros(nach)])
    tief = verschieben(x, p['tiefe'])
    f0, wie = grundton(tief)
    v = vocoder(tief, traeger(f0, wie, len(tief), p['ton'], wuerfel))
    y = (1 - p['vocoder']) * tief / pegel(tief) + p['vocoder'] * v / pegel(v)
    halb, anteil = p['chor']
    c = verschieben(x, p['tiefe'] + halb)
    y += anteil * c / pegel(c)
    # Metall: Kammfilter mit Rückkopplung, dazu ein sehr leiser Ringmodulator
    ms, g = p['kamm']
    d = int(ms / 1000 * RATE)
    a = np.zeros(d + 1)
    a[0], a[d] = 1, -g
    y = 0.55 * y + 0.45 * signal.lfilter([1 - g * 0.5], a, y)
    t = np.arange(len(y)) / RATE
    y += 0.10 * y * np.sin(2 * np.pi * p['ton'] * 0.5 * t)
    # kleiner Raum: abklingendes Rauschen
    s, anteil = p['hall']
    n = int(s * RATE)
    raum = wuerfel.standard_normal(n) * np.exp(-5 * np.arange(n) / n)
    raum = signal.sosfilt(signal.butter(2, [250, 5500], 'bandpass', fs=RATE, output='sos'), raum)
    y += anteil * signal.fftconvolve(y, raum / np.sqrt(np.sum(raum ** 2)))[:len(y)]
    y = signal.sosfilt(signal.butter(2, p['band'], 'bandpass', fs=RATE, output='sos'), y)
    y += 0.7 * signal.sosfilt(signal.butter(1, 2800, 'highpass', fs=RATE, output='sos'), y)      # Mitlaute klarer
    y = y / pegel(y) * vorher
    # weiche Grenze statt Übersteuern
    y = np.where(np.abs(y) > 0.7, np.sign(y) * (0.7 + 0.28 * np.tanh((np.abs(y) - 0.7) / 0.28)), y)
    aus = min(len(y), 1500)
    y[-aus:] *= np.linspace(1, 0, aus)
    return y


def verstaendlich(x, y):
    """Verständlichkeit 0..1 nach dem Muster von STOI (verglichen mit der nur verschobenen Stimme): Wie gut folgen die Hüllkurven von 15 Terzbändern dem Original?"""
    n, hop = 1764, 882
    def baender(s):
        _, _, z = signal.stft(s, RATE, nperseg=n, noverlap=n - hop)
        f = np.fft.rfftfreq(n, 1 / RATE)
        m = np.abs(z) ** 2
        return np.array([np.sqrt(m[(f >= c * 2 ** (-1 / 6)) & (f < c * 2 ** (1 / 6))].sum(axis=0)) for c in 150 * 2 ** (np.arange(15) / 3)])
    k = min(len(x), len(y))
    a, b = baender(x[:k]), baender(y[:k])
    an = a.sum(axis=0) > 0.05 * a.sum(axis=0).max()
    a, b = a[:, an], b[:, an]
    l = min(20, a.shape[1])
    w = []
    for i in range(0, a.shape[1] - l + 1, 4):
        u, v = a[:, i:i + l], b[:, i:i + l]
        u, v = u - u.mean(axis=1, keepdims=True), v - v.mean(axis=1, keepdims=True)
        w.append(np.mean((u * v).sum(axis=1) / (np.sqrt((u ** 2).sum(axis=1) * (v ** 2).sum(axis=1)) + 1e-9)))
    return float(np.mean(w)) if w else 1.0


def wav(y):
    f = io.BytesIO()
    with wave.open(f, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes())
    return f.getvalue()


def einer(auftrag):
    name, art, ort, ziel = auftrag
    x = laden(holen(ort))
    y = umrechnen(x, art, sum(name.encode()))
    with open(os.path.join(ziel, name + '.wav'), 'wb') as f:
        f.write(wav(y))
    return name, verstaendlich(verschieben(x, ARTEN[art]['tiefe']), y), pegel(y) / pegel(x), float(np.max(np.abs(y)))


def main(daten, spiel, ziel, nur=None):
    os.makedirs(ziel, exist_ok=True)
    ini = archiv(daten)
    text = holen(ini['data\\ini\\voice\\judgementmercergeneral.ini']).decode('latin-1')
    brauche = sorted(set(re.findall(r'\bjgm[a-z]_\w+', text)))
    toene = {}
    for p in sorted(glob.glob(os.path.join(spiel, '**', '*.big'), recursive=True), key=lambda p: ('zh' not in os.path.basename(p).lower(), p)):
        for k, ort in archiv(p).items():
            if k.endswith('.wav'):
                toene.setdefault(k.rsplit('\\', 1)[-1][:-4], ort)
    if nur:
        brauche = [b for b in brauche if b in nur.split(',')]
    fehlt = [b for b in brauche if b[5:].lower() not in toene]
    if fehlt:
        sys.exit(f'nicht im Spiel gefunden, in STUMM (mercer_general.py) eintragen: {fehlt}')
    auftraege = [(b, b[3], toene[b[5:].lower()], ziel) for b in brauche]
    with ProcessPoolExecutor(8) as pool:
        werte = list(pool.map(einer, auftraege, chunksize=4))
    for art in ARTEN:
        w = [v for v in werte if v[0][3] == art]
        if w:
            schlecht = min(w, key=lambda v: v[1])
            print(f'{art}: {len(w)} Töne, verständlich {np.mean([v[1] for v in w]):.2f} (schlechtester {schlecht[0]} {schlecht[1]:.2f}), '
                  f'Lautstärke {np.mean([v[2] for v in w]):.2f}, Spitze {max(v[3] for v in w):.2f}')


if __name__ == '__main__':
    main(*sys.argv[1:])
