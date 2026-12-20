"""Hatch sounds of the new Nuke General silo (user 2026-12-16: "Neuer Luken-Ton").

  python -I mirv_sound.py <output folder>      (to listen to them)

Synthesised, no recording needed: lock release (two metallic clanks), hydraulic motor hum with
a hissing, grinding slide, and a heavy thud when the hatches reach their end. Mono, 16 bit, 22050 Hz
like the game's own PCM sounds (Data\\Audio\\Sounds). Seeded noise, so every build gives the same
sound.

Timing follows the silo's MissileLauncherBuildingUpdate and models (mirv_silo.py): the opening
animation lasts DoorOpenTime (8 s) and the hatches move in its first 50 of 120 frames (3.33 s); the
closing animation moves them over the whole DoorCloseTime (8 s).
"""

import math
import os
import random
import struct
import sys

RATE = 22050


def _clank(out, start, rnd, strength, pitch=1.0):
    """Metallic hit: inharmonic partials with fast decay plus a short noise burst."""
    partials = [(173 * pitch, 1.0, 0.30), (409 * pitch, 0.7, 0.22), (838 * pitch, 0.45, 0.14),
                (1367 * pitch, 0.30, 0.09), (2213 * pitch, 0.18, 0.05)]
    n = int(0.6 * RATE)
    for i in range(n):
        t = i / RATE
        v = sum(a * math.exp(-t / d) * math.sin(2 * math.pi * f * t) for f, a, d in partials)
        v += (rnd.random() * 2 - 1) * math.exp(-t / 0.012) * 1.4
        k = start + i
        if 0 <= k < len(out):
            out[k] += strength * v


def _thud(out, start, rnd, strength):
    """Heavy stop: a low decaying boom under a dull clank."""
    n = int(1.2 * RATE)
    low = 0.0
    for i in range(n):
        t = i / RATE
        low += 0.08 * ((rnd.random() * 2 - 1) - low)
        v = math.exp(-t / 0.35) * (math.sin(2 * math.pi * 46 * t) + 0.5 * math.sin(2 * math.pi * 71 * t))
        v += low * math.exp(-t / 0.15) * 3.0
        k = start + i
        if 0 <= k < len(out):
            out[k] += strength * v
    _clank(out, start, rnd, strength * 0.35, pitch=0.62)


def _slide(out, start, length, rnd):
    """Hydraulic slide: motor hum, hiss and grinding, faded in and out."""
    low = band = band_low = 0.0
    phase = 0.0
    for i in range(length):
        t = i / RATE
        fade = min(1.0, t / 0.35, (length - i) / RATE / 0.25)
        # motor: 52 Hz with harmonics, slowly drifting pitch
        f = 52 + 3 * math.sin(2 * math.pi * 0.7 * t)
        phase += 2 * math.pi * f / RATE
        hum = 0.55 * math.sin(phase) + 0.30 * math.sin(2 * phase) + 0.18 * math.sin(3 * phase)
        noise = rnd.random() * 2 - 1
        low += 0.05 * (noise - low)                          # rumble
        band_low += 0.30 * (noise - band_low)
        band = noise - band_low                              # hiss (high part of the noise)
        grind = (0.6 + 0.4 * math.sin(2 * math.pi * 17 * t + 2 * math.sin(2 * math.pi * 3.1 * t))) * low
        v = 0.55 * hum + 2.2 * low + 0.20 * band + 1.6 * grind
        k = start + i
        if 0 <= k < len(out):
            out[k] += fade * v


def _wav(samples):
    peak = max(abs(v) for v in samples) or 1.0
    data = b"".join(struct.pack("<h", int(round(v / peak * 0.85 * 32767))) for v in samples)
    fmt = struct.pack("<HHIIHH", 1, 1, RATE, RATE * 2, 2, 16)
    return (b"RIFF" + struct.pack("<I", 36 + len(data)) + b"WAVEfmt " + struct.pack("<I", 16) + fmt
            + b"data" + struct.pack("<I", len(data)) + data)


def hatch_sound(move_seconds, seed):
    rnd = random.Random(seed)
    total = int((0.25 + move_seconds + 1.3) * RATE)
    out = [0.0] * total
    _clank(out, 0, rnd, 0.55)
    _clank(out, int(0.11 * RATE), rnd, 0.45, pitch=1.17)
    _slide(out, int(0.2 * RATE), int(move_seconds * RATE), rnd)
    _thud(out, int((0.2 + move_seconds) * RATE), rnd, 1.0)
    for i in range(int(0.02 * RATE)):                       # no click at the start
        out[i] *= i / (0.02 * RATE)
    return _wav(out)


def build_files():
    """{archive path: bytes} for JudgementDaten.big."""
    return {
        "Data\\Audio\\Sounds\\jgsiloopn.wav": hatch_sound(8.0 * 50 / 120, 1),
        "Data\\Audio\\Sounds\\jgsilocls.wav": hatch_sound(7.6, 2),
    }


if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    for name, data in build_files().items():
        open(os.path.join(sys.argv[1], name.split("\\")[-1]), "wb").write(data)
        print(name, len(data), "Byte")
