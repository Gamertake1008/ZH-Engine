"""Erzeugt die Ansage "Skyfire Protocol" als Computerstimme mit Funkfilter und Startgeräusch.

  python -I audio_mirv.py            (Windows: Sprachausgabe über PowerShell/System.Speech)

Ergebnis (wird ins Repo gelegt, der Daten-Bauer packt Audio/ nach Data\\Audio\\Sounds\\):
  Audio/jskyfire.wav         englisch (Microsoft Zira), für alle Sprachen ohne eigene Fassung
  Audio/German/jskyfire.wav  deutsch (Microsoft Hedda)
Ablauf jeder Datei: drei kurze Warntöne, tiefes Grollen, dann die Stimme über Funk (Bandpass 300-3400 Hz,
leichte Sättigung, Rauschen). 22050 Hz, 16 Bit, mono.
"""
import math, os, random, struct, subprocess, sys, tempfile, wave

HIER = os.path.dirname(os.path.abspath(__file__))
RATE = 22050
TEXTE = {
    'Audio/jskyfire.wav': ('Microsoft Zira Desktop', 'Warning. Skyfire Protocol initiated. Four warheads inbound.'),
    'Audio/German/jskyfire.wav': ('Microsoft Hedda Desktop', 'Warnung. Skyfire Protokoll ausgelöst. Vier Sprengköpfe im Anflug.'),
}


def sprich(stimme, text, ziel):
    ps = (
        'Add-Type -AssemblyName System.Speech;'
        '$s = New-Object System.Speech.Synthesis.SpeechSynthesizer;'
        f"$s.SelectVoice('{stimme}'); $s.Rate = -1;"
        f"$f = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo({RATE}, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono);"
        f"$s.SetOutputToWaveFile('{ziel}', $f); $s.Speak('{text}'); $s.Dispose()"
    )
    subprocess.run(['powershell', '-NoProfile', '-Command', ps], check=True)
    with wave.open(ziel, 'rb') as w:
        assert w.getframerate() == RATE and w.getsampwidth() == 2 and w.getnchannels() == 1
        roh = w.readframes(w.getnframes())
    return [s / 32768.0 for s in struct.unpack(f'<{len(roh) // 2}h', roh)]


def biquad(x, b0, b1, b2, a1, a2):
    y, x1, x2, y1, y2 = [], 0.0, 0.0, 0.0, 0.0
    for v in x:
        o = b0 * v + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
        x2, x1, y2, y1 = x1, v, y1, o
        y.append(o)
    return y


def hochpass(x, f):
    w = 2 * math.pi * f / RATE; c = math.cos(w); al = math.sin(w) / (2 * 0.707)
    a0 = 1 + al
    return biquad(x, (1 + c) / 2 / a0, -(1 + c) / a0, (1 + c) / 2 / a0, -2 * c / a0, (1 - al) / a0)


def tiefpass(x, f):
    w = 2 * math.pi * f / RATE; c = math.cos(w); al = math.sin(w) / (2 * 0.707)
    a0 = 1 + al
    return biquad(x, (1 - c) / 2 / a0, (1 - c) / a0, (1 - c) / 2 / a0, -2 * c / a0, (1 - al) / a0)


def funk(x):
    zufall = random.Random(7)
    x = tiefpass(hochpass(x, 300), 3400)
    x = [math.tanh(2.5 * v) / math.tanh(2.5) for v in x]
    return [v + 0.015 * (zufall.random() * 2 - 1) for v in x]


def warnung():
    teile = []
    for k in range(3):
        n = int(0.16 * RATE)
        teile += [0.45 * math.sin(2 * math.pi * 1046 * i / RATE) * min(1, i / 200, (n - i) / 200) for i in range(n)]
        teile += [0.0] * int(0.09 * RATE)
    zufall = random.Random(3)
    n = int(1.1 * RATE)
    rausch = tiefpass(tiefpass([zufall.random() * 2 - 1 for _ in range(n)], 90), 90)
    groll = [0.0] * n
    for i in range(n):
        h = min(1.0, i / (0.25 * RATE)) * min(1.0, (n - i) / (0.5 * RATE))
        groll[i] = h * (6.0 * rausch[i] + 0.25 * math.sin(2 * math.pi * (38 + 30 * i / n) * i / RATE))
    return teile + groll


def schreibe(pfad, x):
    spitze = max(abs(v) for v in x) or 1.0
    x = [v / spitze * 0.89 for v in x]
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with wave.open(pfad, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes(struct.pack(f'<{len(x)}h', *[int(round(v * 32767)) for v in x]))


def main():
    for ziel, (stimme, text) in TEXTE.items():
        with tempfile.TemporaryDirectory() as tmp:
            stimme_wav = os.path.join(tmp, 'stimme.wav')
            x = funk(sprich(stimme, text, stimme_wav))
        start = warnung()
        ueberlappung = int(0.6 * RATE)
        gesamt = start + [0.0] * (len(x) - ueberlappung)
        for i, v in enumerate(x):
            gesamt[len(start) - ueberlappung + i] += v
        schreibe(os.path.join(HIER, ziel), gesamt)
        print(ziel, f'{len(gesamt) / RATE:.1f} s')


if __name__ == '__main__':
    main()
