"""Sounds of General Mercer: energy shields (three hits, break, going out without power), railgun (two shots),
heavy flak (shot, burst, an aircraft comes apart), the Goliath's railgun (charging, shot, hit),
the Sonne (its core swells, the beam strikes, it burns: a loop),
the Hagel (its cells charge, a rocket is thrown, ignites, all of them dive, one hits),
the Fressdrohne (it leaps, bites, breaks into a vehicle, eats: a loop, and breaks out again),
dome (it closes, two hits, it holds a superweapon, it breaks, its time is over), Overlord virus (the field
before it strikes, it strikes, a vehicle goes back) and system scan.

  py -3.14 toene.py <output folder>      (to listen to them)

Synthesised, no recording needed. 16 bit, mono, 44100 Hz (the game has such sounds too).
Seeded noise, so every build gives the same sound. The events are in
GameData/Judgement/SoundEffects/Mercer.ini.
"""

import os
import struct
import sys

import numpy as np

RATE = 44100


def _time(seconds):
    return np.arange(int(seconds * RATE)) / RATE


def _sweep(t, start, end, bend):
    """Phase of a tone that falls from start to end Hz; the bigger bend, the faster at first."""
    f = end + (start - end) * np.exp(-bend * t)
    return 2 * np.pi * np.cumsum(f) / RATE


def _band(noise, low, high):
    """Noise between two frequencies, with soft edges."""
    spectrum = np.fft.rfft(noise)
    f = np.fft.rfftfreq(len(noise), 1 / RATE)
    keep = 1 / (1 + (low / np.maximum(f, 1)) ** 8) / (1 + (f / high) ** 8)
    return np.fft.irfft(spectrum * keep, len(noise))


def _unit(x):
    return x / (np.sqrt(np.mean(x ** 2)) + 1e-9)


def _sparks(t, rnd, rate, length, low, high, density):
    """Electric crackle: short bursts of noise; density(t) = how many there are, 0 to 1."""
    out = np.zeros(len(t))
    for k in np.flatnonzero(rnd.random(len(t)) < rate / RATE * density):
        n = min(int(length * (0.4 + rnd.random()) * RATE), len(t) - k)
        out[k:k + n] += (rnd.random() ** 2 + 0.1) * rnd.standard_normal(n) * np.exp(-np.arange(n) / (0.25 * n + 1))
    return _band(out, low, high)


def _room(x, rnd, seconds, amount):
    """A short diffuse tail behind the sound."""
    end = int(0.08 * RATE)
    x = x.copy()
    x[-end:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, end))     # the dry sound ends without a click
    t = _time(seconds)
    tail = _band(rnd.standard_normal(len(t)), 250, 5200) * np.exp(-t / (seconds * 0.22))
    tail /= np.sqrt(np.sum(tail ** 2))
    n = len(x) + len(tail)
    wet = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(tail, n), n)
    return np.concatenate([x, np.zeros(len(tail))]) + amount * wet


def _wav(x, peak):
    x = x - np.mean(x)
    fade = int(0.0015 * RATE)
    x[:fade] *= np.linspace(0, 1, fade)
    end = int(0.06 * RATE)
    x[-end:] *= np.linspace(1, 0, end) ** 2
    x = np.tanh(1.4 * x / np.max(np.abs(x)))        # a little rounder and denser
    data = np.round(x / np.max(np.abs(x)) * peak * 32767).astype("<i2").tobytes()
    head = struct.pack("<HHIIHH", 1, 1, RATE, RATE * 2, 2, 16)
    return (b"RIFF" + struct.pack("<I", 36 + len(data)) + b"WAVEfmt " + struct.pack("<I", 16) + head
            + b"data" + struct.pack("<I", len(data)) + data)


def hit(pitch, seed):
    """The field rings for a moment: a dull push, a glassy tone that falls, crackle running off."""
    rnd = np.random.default_rng(seed)
    t = _time(0.42)
    push = np.sin(_sweep(t, 230 * pitch, 75, 38)) * np.exp(-t / 0.055)
    wobble = 1.9 * np.exp(-t / 0.05) * np.sin(2 * np.pi * 211 * pitch * t)
    ring = np.sin(_sweep(t, 1750 * pitch, 560 * pitch, 19) + wobble) * np.exp(-t / 0.085)
    ring += 0.45 * np.sin(_sweep(t, 2630 * pitch, 905 * pitch, 17) + 0.6 * wobble) * np.exp(-t / 0.06)
    ring += 0.30 * np.sin(2 * np.pi * 372 * pitch * t) * np.exp(-t / 0.13) * (1 - np.exp(-t / 0.01))
    snap = _band(rnd.standard_normal(len(t)), 1400, 9000) * np.exp(-t / 0.011)
    crackle = _sparks(t, rnd, 260, 0.006, 2200, 11000, np.exp(-t / 0.10))
    x = 0.85 * push + 0.62 * ring + 0.55 * snap / (np.max(np.abs(snap)) + 1e-9)
    x += 0.33 * crackle / (np.max(np.abs(crackle)) + 1e-9)
    return _wav(_room(x, rnd, 0.22, 0.30), 0.80)


def broken(seed):
    """The field bursts: a crack, a boom that falls, splinters that rain down and ring."""
    rnd = np.random.default_rng(seed)
    t = _time(1.15)
    crack = _band(rnd.standard_normal(len(t)), 700, 9500) * np.exp(-t / 0.028)
    boom = np.sin(_sweep(t, 210, 42, 11)) * np.exp(-t / 0.20)
    fall = np.sin(_sweep(t, 2100, 120, 6.5) + 2.4 * np.sin(2 * np.pi * 97 * t)) * np.exp(-t / 0.17)
    splinters = np.zeros(len(t))
    for _ in range(46):
        k = int(min(rnd.exponential(0.16), 0.75) * RATE)
        f = 1500 * 2 ** (rnd.random() * 2.1)
        n = len(t) - k
        s = t[:n]
        tone = np.sin(2 * np.pi * f * s) + 0.5 * np.sin(2 * np.pi * f * 2.76 * s) + 0.25 * np.sin(2 * np.pi * f * 5.4 * s)
        splinters[k:] += (0.25 + rnd.random()) * tone * np.exp(-s / (0.02 + 0.055 * rnd.random())) * np.exp(-k / RATE / 0.4)
    crackle = _sparks(t, rnd, 210, 0.008, 1800, 10000, np.exp(-t / 0.30))
    x = 0.95 * crack / np.max(np.abs(crack)) + 0.95 * boom + 0.50 * fall
    x += 0.60 * splinters / np.max(np.abs(splinters)) + 0.35 * crackle / np.max(np.abs(crackle))
    return _wav(_room(x, rnd, 0.45, 0.35), 0.92)


def out_of_power(seed):
    """The field runs down: a hum that sinks and flickers, a last soft click."""
    rnd = np.random.default_rng(seed)
    t = _time(0.95)
    phase = _sweep(t, 520, 48, 3.6)
    flicker = 0.62 + 0.38 * np.sign(np.sin(_sweep(t, 34, 9, 2.5))) * np.clip(t / 0.12, 0, 1)
    flicker = np.convolve(flicker, np.ones(160) / 160, "same")
    hum = np.sin(phase) + 0.5 * np.sin(2 * phase) + 0.33 * np.sin(3 * phase) + 0.2 * np.sin(5 * phase)
    hum *= flicker * np.clip(t / 0.02, 0, 1) * np.exp(-t / 0.48)
    air = _band(rnd.standard_normal(len(t)), 500, 4200)
    air = 0.10 * _unit(air) * np.exp(-t / 0.25)
    crackle = _sparks(t, rnd, 70, 0.007, 2000, 9000, np.exp(-t / 0.35))
    x = 0.55 * hum + air + 0.25 * crackle / (np.max(np.abs(crackle)) + 1e-9)
    k = int(0.80 * RATE)
    s = t[:len(t) - k]
    x[k:] += 0.35 * np.sin(2 * np.pi * 88 * s) * np.exp(-s / 0.03)
    return _wav(_room(x, rnd, 0.30, 0.25), 0.80)


def railgun(pitch, seed):
    """The shot of a railgun: the coils charge for a blink, a hard crack, a tone that dives, a boom, a long ring."""
    rnd = np.random.default_rng(seed)
    t = _time(1.35)
    at = 0.045                                        # the shot itself, after the blink of charging
    s = np.maximum(t - at, 0)
    on = (t >= at).astype(float)
    charge = np.sin(2 * np.pi * np.cumsum(700 * pitch + 60000 * pitch * np.minimum(t, at)) / RATE) * np.clip(t / at, 0, 1) ** 2 * (1 - on)
    crack = _band(rnd.standard_normal(len(t)), 900, 12000) * on * np.exp(-s / 0.016)
    burst = _band(rnd.standard_normal(len(t)), 180, 2600) * on * np.exp(-s / 0.075)
    wobble = 3.2 * np.exp(-s / 0.09) * np.sin(2 * np.pi * 143 * pitch * s)
    dive = np.sin(_sweep(s, 3900 * pitch, 165 * pitch, 24) + wobble) * on * np.exp(-s / 0.13)
    boom = np.sin(_sweep(s, 190 * pitch, 41, 13)) * on * np.exp(-s / 0.24)
    ring = sum(a * np.sin(2 * np.pi * f * pitch * s + 0.7 * np.sin(2 * np.pi * 5.3 * s)) * np.exp(-s / d)
               for f, a, d in ((417, 1.0, 0.34), (661, 0.6, 0.27), (1093, 0.4, 0.19), (1787, 0.25, 0.12))) * on
    crackle = _sparks(t, rnd, 240, 0.007, 2300, 11000, on * np.exp(-s / 0.22))
    x = 0.16 * charge + 1.0 * crack / np.max(np.abs(crack)) + 0.75 * burst / np.max(np.abs(burst))
    x += 0.55 * dive + 1.05 * boom + 0.17 * ring + 0.30 * crackle / np.max(np.abs(crackle))
    return _wav(_room(x, rnd, 0.75, 0.42), 0.95)


def flak_shot(pitch, seed):
    """One shot of the Zenit's heavy cannons: a hard crack, a punch in the stomach, the breech, a short tail (up to ten a second)."""
    rnd = np.random.default_rng(seed)
    t = _time(0.62)
    crack = _band(rnd.standard_normal(len(t)), 1100, 10500) * np.exp(-t / 0.009)
    blast = _band(rnd.standard_normal(len(t)), 110, 1500) * np.exp(-t / 0.050) * np.clip(t / 0.001, 0, 1)
    punch = np.sin(_sweep(t, 205 * pitch, 43 * pitch, 27)) * np.exp(-t / 0.115)
    zap = np.sin(_sweep(t, 3200 * pitch, 240 * pitch, 42) + 2 * np.sin(2 * np.pi * 171 * pitch * t)) * np.exp(-t / 0.035)
    s = np.maximum(t - 0.075, 0)
    breech = (t >= 0.075) * sum(np.sin(2 * np.pi * f * pitch * s) * np.exp(-s / d) for f, d in ((1240, 0.016), (2130, 0.011), (3370, 0.008)))
    x = 0.8 * crack / np.max(np.abs(crack)) + 0.95 * blast / np.max(np.abs(blast)) + 1.15 * punch + 0.28 * zap + 0.09 * breech
    return _wav(_room(np.tanh(1.5 * x), rnd, 0.40, 0.34), 0.92)


def flak_burst(pitch, seed):
    """A shell bursts high above: a dull thump, discharge that crackles, splinters whirring away."""
    rnd = np.random.default_rng(seed)
    t = _time(0.95)
    snap = _band(rnd.standard_normal(len(t)), 600, 6000) * np.exp(-t / 0.014)
    cloud = _band(rnd.standard_normal(len(t)), 60, 750) * np.exp(-t / 0.13)
    thump = np.sin(_sweep(t, 150 * pitch, 38 * pitch, 16)) * np.exp(-t / 0.15)
    crackle = _sparks(t, rnd, 330, 0.006, 2100, 11000, np.exp(-t / 0.20))
    whir = sum(np.sin(_sweep(t, f * pitch, 0.45 * f * pitch, 5)) * (0.5 + 0.5 * np.sin(2 * np.pi * g * t)) * np.exp(-t / 0.16) for f, g in ((1450, 33), (1930, 41), (2510, 57)))
    x = 0.6 * snap / np.max(np.abs(snap)) + 0.9 * cloud / np.max(np.abs(cloud)) + 0.9 * thump + 0.42 * crackle / np.max(np.abs(crackle)) + 0.05 * whir
    return _wav(_room(x, rnd, 0.70, 0.55), 0.85)


def flak_kill(seed):
    """An aircraft comes apart: two blasts, a boom that rolls away, metal tearing, long crackle."""
    rnd = np.random.default_rng(seed)
    t = _time(2.4)
    x = np.zeros(len(t))
    for start, a in ((0.0, 1.0), (0.17, 0.7), (0.46, 0.45)):
        s = np.maximum(t - start, 0)
        on = (t >= start) * a
        blast = _band(rnd.standard_normal(len(t)), 70, 2600) * on * np.exp(-s / 0.11)
        x += a * blast / np.max(np.abs(blast)) + on * 1.1 * np.sin(_sweep(s, 135, 31, 9)) * np.exp(-s / 0.34)
    roll = _band(rnd.standard_normal(len(t)), 35, 380) * np.exp(-t / 0.62) * np.clip(t / 0.05, 0, 1)
    tear = np.sin(_sweep(t, 860, 210, 2.6) + 5 * np.sin(2 * np.pi * 63 * t) + 2 * np.sin(2 * np.pi * 157 * t)) * np.exp(-((t - 0.38) / 0.27) ** 2)
    crackle = _sparks(t, rnd, 170, 0.010, 1300, 9000, np.exp(-t / 0.65))
    x += 0.8 * roll / np.max(np.abs(roll)) + 0.16 * tear + 0.36 * crackle / np.max(np.abs(crackle))
    return _wav(_room(np.tanh(1.2 * x), rnd, 1.1, 0.50), 0.95)


def pulse_shot(pitch, seed):
    """One pulse of the Hornet's chin gun: a short bright zap that drops, with a small knock (five a second)."""
    rnd = np.random.default_rng(seed)
    t = _time(0.34)
    zap = np.sin(_sweep(t, 2600 * pitch, 190 * pitch, 30) + 1.6 * np.sin(2 * np.pi * 233 * pitch * t)) * np.exp(-t / 0.045)
    low = np.sin(_sweep(t, 330 * pitch, 70 * pitch, 24)) * np.exp(-t / 0.060)
    snap = _band(rnd.standard_normal(len(t)), 900, 8500) * np.exp(-t / 0.010)
    x = 0.55 * zap + 0.80 * low + 0.55 * snap / np.max(np.abs(snap))
    return _wav(_room(np.tanh(1.3 * x), rnd, 0.25, 0.28), 0.85)


def plasma_launch(pitch, seed):
    """A plasma missile leaves its tube: thump, ignition, a hiss that climbs and moves away."""
    rnd = np.random.default_rng(seed)
    t = _time(1.15)
    thump = np.sin(_sweep(t, 170 * pitch, 46 * pitch, 20)) * np.exp(-t / 0.09)
    jet = _band(rnd.standard_normal(len(t)), 350, 5200) * np.clip(t / 0.03, 0, 1) * np.exp(-t / 0.33)
    whine = np.sin(2 * np.pi * np.cumsum((420 + 900 * (1 - np.exp(-t / 0.25))) * pitch) / RATE + 1.2 * np.sin(2 * np.pi * 61 * t)) * np.clip(t / 0.04, 0, 1) * np.exp(-t / 0.28)
    x = 0.9 * thump + 0.85 * jet / np.max(np.abs(jet)) + 0.22 * whine
    return _wav(_room(np.tanh(1.2 * x), rnd, 0.5, 0.35), 0.88)


def plasma_burst(pitch, seed):
    """The missile hits: a hard blast, plasma that tears down in pitch, crackling discharge."""
    rnd = np.random.default_rng(seed)
    t = _time(1.45)
    blast = _band(rnd.standard_normal(len(t)), 80, 3200) * np.exp(-t / 0.085)
    boom = np.sin(_sweep(t, 160 * pitch, 34 * pitch, 13)) * np.exp(-t / 0.24)
    tear = np.sin(_sweep(t, 1500 * pitch, 120 * pitch, 7) + 3 * np.sin(2 * np.pi * 88 * pitch * t)) * np.exp(-t / 0.15)
    crackle = _sparks(t, rnd, 280, 0.007, 1800, 10000, np.clip(t / 0.05, 0, 1) * np.exp(-t / 0.33))
    x = blast / np.max(np.abs(blast)) + 1.05 * boom + 0.26 * tear + 0.36 * crackle / np.max(np.abs(crackle))
    return _wav(_room(np.tanh(1.3 * x), rnd, 0.8, 0.45), 0.92)


def plasma_cannon(pitch, seed, size):
    """A plasma gun of the Atlas (size 1) or the Super Mech (size 2): a wet, heavy thud, a tone that is torn downwards, fizzing."""
    rnd = np.random.default_rng(seed)
    t = _time(0.9 + 0.35 * size)
    thud = np.sin(_sweep(t, 210 * pitch, 40 * pitch / size ** 0.3, 16)) * np.exp(-t / (0.10 + 0.05 * size))
    punch = _band(rnd.standard_normal(len(t)), 120, 2600) * np.exp(-t / 0.045)
    f = 1900 * pitch / size ** 0.4
    tone = np.sin(_sweep(t, f, 105 * pitch, 15) + 2.6 * np.sin(2 * np.pi * 141 * pitch * t)) * np.exp(-t / 0.13)
    wobble = np.sin(_sweep(t, 520 * pitch, 150 * pitch, 6) + 1.8 * np.sin(2 * np.pi * 29 * t)) * np.clip(t / 0.02, 0, 1) * np.exp(-t / 0.20)
    fizz = _sparks(t, rnd, 320, 0.006, 2200, 11000, np.clip(t / 0.03, 0, 1) * np.exp(-t / (0.16 + 0.06 * size)))
    x = (0.95 + 0.25 * size) * thud + 0.75 * punch / np.max(np.abs(punch)) + 0.50 * tone + 0.30 * wobble + 0.28 * fizz / np.max(np.abs(fizz))
    return _wav(_room(np.tanh(1.3 * x), rnd, 0.45 + 0.25 * size, 0.38), 0.92)


def pulse_rifle(pitch, seed):
    """One pulse of a cyborg's rifle, ten a second and many rifles at once: very short, dry, quiet in the lows."""
    rnd = np.random.default_rng(seed)
    t = _time(0.20)
    zap = np.sin(_sweep(t, 3300 * pitch, 420 * pitch, 42) + 1.3 * np.sin(2 * np.pi * 311 * pitch * t)) * np.exp(-t / 0.026)
    knock = np.sin(_sweep(t, 420 * pitch, 120 * pitch, 38)) * np.exp(-t / 0.032)
    snap = _band(rnd.standard_normal(len(t)), 1200, 9000) * np.exp(-t / 0.007)
    return _wav(_room(np.tanh(1.2 * (0.5 * zap + 0.75 * knock + 0.6 * snap / np.max(np.abs(snap)))), rnd, 0.16, 0.22), 0.80)


def gauss_shot(pitch, seed):
    """The Vanguard's gauss cannon: a dry crack, a tone that snaps down, a short boom, the coils ring out."""
    rnd = np.random.default_rng(seed)
    t = _time(1.15)
    crack = _band(rnd.standard_normal(len(t)), 700, 10500) * np.exp(-t / 0.012)
    blast = _band(rnd.standard_normal(len(t)), 100, 2100) * np.exp(-t / 0.060)
    snap = np.sin(_sweep(t, 3300 * pitch, 130 * pitch, 27) + 2.2 * np.exp(-t / 0.08) * np.sin(2 * np.pi * 131 * pitch * t)) * np.exp(-t / 0.095)
    boom = np.sin(_sweep(t, 180 * pitch, 42 * pitch, 15)) * np.exp(-t / 0.17)
    ring = sum(a * np.sin(2 * np.pi * f * pitch * t) * np.exp(-t / d) for f, a, d in ((466, 1.0, 0.22), (740, 0.6, 0.16), (1245, 0.3, 0.10)))
    x = 0.85 * crack / np.max(np.abs(crack)) + 0.85 * blast / np.max(np.abs(blast)) + 0.48 * snap + 1.1 * boom + 0.10 * ring
    return _wav(_room(np.tanh(1.35 * x), rnd, 0.6, 0.38), 0.93)


def gauss_hit(pitch, seed):
    """Its slug strikes: clang, blast, sparks."""
    rnd = np.random.default_rng(seed)
    t = _time(1.0)
    clang = sum(a * np.sin(2 * np.pi * f * pitch * t) * np.exp(-t / d) for f, a, d in ((262, 1.0, 0.11), (587, 0.8, 0.08), (1046, 0.5, 0.055), (1865, 0.35, 0.035)))
    blast = _band(rnd.standard_normal(len(t)), 90, 3600) * np.exp(-t / 0.070)
    boom = np.sin(_sweep(t, 165 * pitch, 40 * pitch, 15)) * np.exp(-t / 0.18)
    rain = _sparks(t, rnd, 160, 0.008, 1800, 9000, np.clip((t - 0.05) / 0.05, 0, 1) * np.exp(-t / 0.28))
    x = blast / np.max(np.abs(blast)) + 0.95 * boom + 0.26 * clang + 0.26 * rain / np.max(np.abs(rain))
    return _wav(_room(np.tanh(1.3 * x), rnd, 0.55, 0.38), 0.90)


def tick_burst(pitch, seed):
    """The tick's coil overloads and tears apart: a rising whine cut off by the blast, arcs crackle on."""
    rnd = np.random.default_rng(seed)
    t = _time(1.6)
    at = 0.12
    s = np.clip(t - at, 0, None)
    on = (t >= at)
    whine = np.sin(2 * np.pi * np.cumsum(500 + 26000 * np.clip(t, 0, at)) * (t[1] - t[0])) * np.clip(t / at, 0, 1) ** 2 * ~on
    blast = on * _band(rnd.standard_normal(len(t)), 80, 4200) * np.exp(-s / 0.10)
    boom = on * np.sin(_sweep(s, 170 * pitch, 34 * pitch, 11)) * np.exp(-s / 0.26)
    arcs = on * _sparks(t, rnd, 90, 0.010, 1500, 9000, on * np.exp(-s / 0.40))
    x = 0.35 * whine + blast / np.max(np.abs(blast)) + 1.05 * boom + 0.42 * arcs / np.max(np.abs(arcs))
    return _wav(_room(np.tanh(1.4 * x), rnd, 0.9, 0.42), 0.94)


def coils_charge(pitch, seed):
    """The Goliath's coils charge for a second: a hum that climbs in six steps, crackle that grows, a held breath at the end."""
    rnd = np.random.default_rng(seed)
    t = _time(1.02)
    u = t / 1.0
    step = np.floor(np.clip(u * 6, 0, 5.999))
    f = 95 * pitch * 2 ** (u * 2.6 + step * 0.10)
    phase = 2 * np.pi * np.cumsum(f) / RATE
    hum = np.sin(phase) + 0.6 * np.sin(2 * phase + 0.4) + 0.35 * np.sin(4 * phase) + 0.2 * np.sin(7 * phase)
    whine = np.sin(2 * np.pi * np.cumsum(700 * pitch * 2 ** (2.2 * u ** 1.4)) / RATE + 1.5 * np.sin(2 * np.pi * 47 * t))
    since = u * 6 - step
    clack = _band(rnd.standard_normal(len(t)), 500, 5200) * np.exp(-since / 0.10)
    crackle = _sparks(t, rnd, 420, 0.006, 2000, 11000, np.clip(u, 0, 1) ** 1.6)
    grow = np.clip(t / 0.05, 0, 1) * (0.25 + 0.75 * u ** 1.3) * np.clip((1.02 - t) / 0.05, 0, 1)
    x = grow * (0.62 * hum + 0.26 * whine) + 0.30 * clack / np.max(np.abs(clack)) + 0.42 * crackle / np.max(np.abs(crackle))
    return _wav(_room(np.tanh(1.1 * x), rnd, 0.30, 0.25), 0.85)


def heavy_rail(pitch, seed):
    """One barrel of the Goliath: a crack like a whip, a tone that dives, a boom deep in the stomach that rolls away, crackling rails."""
    rnd = np.random.default_rng(seed)
    t = _time(1.9)
    crack = _band(rnd.standard_normal(len(t)), 800, 12000) * np.exp(-t / 0.014)
    blast = _band(rnd.standard_normal(len(t)), 90, 1900) * np.exp(-t / 0.095) * np.clip(t / 0.001, 0, 1)
    dive = np.sin(_sweep(t, 4300 * pitch, 95 * pitch, 21) + 3.6 * np.exp(-t / 0.10) * np.sin(2 * np.pi * 117 * pitch * t)) * np.exp(-t / 0.15)
    boom = np.sin(_sweep(t, 165 * pitch, 30 * pitch, 11)) * np.exp(-t / 0.36)
    roll = _band(rnd.standard_normal(len(t)), 32, 260) * np.exp(-t / 0.50) * np.clip(t / 0.03, 0, 1)
    ring = sum(a * np.sin(2 * np.pi * f * pitch * t + 0.8 * np.sin(2 * np.pi * 4.7 * t)) * np.exp(-t / d) for f, a, d in ((311, 1.0, 0.42), (523, 0.6, 0.31), (877, 0.35, 0.2)))
    crackle = _sparks(t, rnd, 260, 0.007, 2000, 10500, np.clip(t / 0.04, 0, 1) * np.exp(-t / 0.36))
    x = 0.95 * crack / np.max(np.abs(crack)) + 0.95 * blast / np.max(np.abs(blast)) + 0.50 * dive + 1.35 * boom + 0.55 * roll / np.max(np.abs(roll))
    x += 0.13 * ring + 0.30 * crackle / np.max(np.abs(crackle))
    return _wav(_room(np.tanh(1.4 * x), rnd, 1.0, 0.45), 0.96)


def heavy_rail_hit(pitch, seed):
    """Its slug goes through a tank: a clang, a blast, metal that tears, splinters raining down, discharge."""
    rnd = np.random.default_rng(seed)
    t = _time(1.7)
    clang = sum(a * np.sin(2 * np.pi * f * pitch * t) * np.exp(-t / d) for f, a, d in ((193, 1.0, 0.16), (437, 0.8, 0.12), (811, 0.6, 0.085), (1390, 0.45, 0.06), (2270, 0.3, 0.04)))
    blast = _band(rnd.standard_normal(len(t)), 70, 3400) * np.exp(-t / 0.10)
    boom = np.sin(_sweep(t, 150 * pitch, 31 * pitch, 12)) * np.exp(-t / 0.30)
    tear = np.sin(_sweep(t, 1150 * pitch, 170 * pitch, 5) + 4 * np.sin(2 * np.pi * 71 * pitch * t)) * np.exp(-t / 0.18)
    rain = _sparks(t, rnd, 120, 0.012, 1500, 8000, np.clip((t - 0.15) / 0.1, 0, 1) * np.exp(-t / 0.5))
    crackle = _sparks(t, rnd, 300, 0.006, 2000, 11000, np.exp(-t / 0.28))
    x = blast / np.max(np.abs(blast)) + 1.15 * boom + 0.30 * clang + 0.22 * tear + 0.30 * rain / np.max(np.abs(rain)) + 0.34 * crackle / np.max(np.abs(crackle))
    return _wav(_room(np.tanh(1.3 * x), rnd, 0.9, 0.45), 0.94)


def sun_swells(seed):
    """The core of the Sonne swells for a second and a half: a choir that climbs, air streaming in, a deep breath, then the way up is open."""
    rnd = np.random.default_rng(seed)
    t = _time(2.3)
    u = np.clip(t / 1.5, 0, 1)
    open_ = np.clip((t - 1.5) / 0.02, 0, 1)
    s = np.maximum(t - 1.5, 0)
    choir = sum(a * np.sin(2 * np.pi * np.cumsum(f * 2 ** (1.5 * u ** 1.5)) / RATE + 0.7 * np.sin(2 * np.pi * v * t)) for f, a, v in ((98, 1.0, 5.1), (147, 0.7, 4.3), (196.7, 0.55, 5.9), (294.5, 0.35, 6.7), (441, 0.2, 7.3)))
    air = _unit(_band(rnd.standard_normal(len(t)), 500, 4200)) * u ** 2.4
    crackle = _sparks(t, rnd, 300, 0.006, 2000, 11000, u ** 2)
    rush = _unit(_band(rnd.standard_normal(len(t)), 120, 2600)) * open_ * np.exp(-s / 0.24)
    boom = np.sin(_sweep(s, 190, 42, 9)) * open_ * np.exp(-s / 0.26)
    x = (0.34 * choir * (0.15 + 0.85 * u ** 1.4) + 0.16 * air) * (1 - 0.85 * open_) + 0.22 * crackle / np.max(np.abs(crackle)) + 0.34 * rush + 1.0 * boom
    return _wav(_room(np.tanh(1.1 * x), rnd, 0.7, 0.40), 0.90)


def sun_strikes(seed):
    """The beam reaches the ground: a tear from high up, a blow deep in the stomach that rolls, earth raining down, glassy discharge."""
    rnd = np.random.default_rng(seed)
    t = _time(3.0)
    hit = 0.10
    s = np.maximum(t - hit, 0)
    on = (t >= hit).astype(float)
    tear = np.sin(_sweep(t, 5200, 180, 13) + 3.2 * np.sin(2 * np.pi * 93 * t)) * np.exp(-((t - hit) / 0.07) ** 2)
    blast = _band(rnd.standard_normal(len(t)), 60, 3000) * np.exp(-s / 0.16) * on
    boom = (np.sin(_sweep(s, 135, 27, 7)) * np.exp(-s / 0.55) + 0.5 * np.sin(_sweep(s, 260, 54, 9)) * np.exp(-s / 0.20)) * on
    roll = _band(rnd.standard_normal(len(t)), 28, 220) * np.exp(-s / 0.8) * on
    rain = _sparks(t, rnd, 150, 0.014, 900, 6500, np.clip((t - 0.35) / 0.2, 0, 1) * np.exp(-t / 0.75))
    crackle = _sparks(t, rnd, 280, 0.007, 2000, 11000, on * np.exp(-s / 0.45))
    x = 0.40 * tear + blast / np.max(np.abs(blast)) + 1.45 * boom + 0.6 * roll / np.max(np.abs(roll)) + 0.32 * rain / np.max(np.abs(rain)) + 0.34 * crackle / np.max(np.abs(crackle))
    return _wav(_room(np.tanh(1.35 * x), rnd, 1.1, 0.45), 0.97)


def sun_burns(seed):
    """The beam stands: a deep hum with slow beats, a roaring fire, crackle. Four seconds that end as they begin."""
    rnd = np.random.default_rng(seed)
    seconds, over = 4.0, 0.5
    t = _time(seconds)
    n, m = len(t), int(over * RATE)
    whole = lambda f: round(f * seconds) / seconds              # whole waves only, so the loop has no seam  # noqa: E731
    hum = sum(a * np.sin(2 * np.pi * whole(f) * t + 0.6 * np.sin(2 * np.pi * whole(v) * t)) for f, a, v in ((55, 1.0, 0.75), (82.5, 0.7, 1.25), (110.75, 0.6, 2.0), (165, 0.35, 3.0), (247, 0.22, 5.0), (494, 0.10, 6.25)))
    long_ = _time(seconds + over)
    fire = _unit(_band(rnd.standard_normal(len(long_)), 70, 900)) * (1 + 0.35 * _unit(_band(rnd.standard_normal(len(long_)), 0.5, 9)))
    hiss = _unit(_band(rnd.standard_normal(len(long_)), 1800, 6500))
    crackle = _sparks(long_, rnd, 150, 0.010, 1500, 10000, np.ones(len(long_)))
    rough = 0.30 * fire + 0.07 * hiss + 0.36 * crackle / np.max(np.abs(crackle))
    w = np.linspace(0, 1, m)
    rough[:m] = rough[:m] * np.sqrt(w) + rough[n:n + m] * np.sqrt(1 - w)      # the end runs into the beginning
    x = np.tanh(0.9 * (0.42 * hum + rough[:n]))
    data = np.round(x / np.max(np.abs(x)) * 0.80 * 32767).astype("<i2").tobytes()
    head = struct.pack("<HHIIHH", 1, 1, RATE, RATE * 2, 2, 16)
    return b"RIFF" + struct.pack("<I", 36 + len(data)) + b"WAVEfmt " + struct.pack("<I", 16) + head + b"data" + struct.pack("<I", len(data)) + data


def hail_charge(seed):
    """The Hagel aims for a second and a half: a hum that climbs, a wave that runs through the cells faster and faster."""
    rnd = np.random.default_rng(seed)
    t = _time(1.60)
    u = np.clip(t / 1.5, 0, 1)
    phase = 2 * np.pi * np.cumsum(62 * 2 ** (2.3 * u ** 1.2)) / RATE
    hum = np.sin(phase) + 0.7 * np.sin(2 * phase + 0.3) + 0.4 * np.sin(3 * phase) + 0.25 * np.sin(6 * phase)
    beat = 0.5 + 0.5 * np.cos(2 * np.pi * np.cumsum(4 + 14 * u ** 2) / RATE)
    glass = sum(np.sin(2 * np.pi * np.cumsum(f * 2 ** (1.1 * u)) / RATE) for f in (523, 787, 1174)) * beat ** 3
    crackle = _sparks(t, rnd, 260, 0.006, 2200, 11000, u ** 2)
    grow = np.clip(t / 0.08, 0, 1) * (0.2 + 0.8 * u ** 1.4) * np.clip((1.60 - t) / 0.08, 0, 1)
    x = grow * (0.7 * hum * (0.6 + 0.4 * beat) + 0.16 * glass) + 0.36 * crackle / np.max(np.abs(crackle))
    return _wav(_room(np.tanh(1.1 * x), rnd, 0.4, 0.30), 0.85)


def hail_throw(pitch, seed):
    """Magnets throw one rocket: a dry, deep knock with a short electric twang (seven a second)."""
    rnd = np.random.default_rng(seed)
    t = _time(0.42)
    knock = np.sin(_sweep(t, 240 * pitch, 52 * pitch, 34)) * np.exp(-t / 0.055)
    twang = np.sin(_sweep(t, 380 * pitch, 980 * pitch, 26) + 2.2 * np.sin(2 * np.pi * 141 * pitch * t)) * np.exp(-t / 0.060)
    snap = _band(rnd.standard_normal(len(t)), 700, 6500) * np.exp(-t / 0.007)
    x = 1.0 * knock + 0.34 * twang + 0.6 * snap / np.max(np.abs(snap))
    return _wav(_room(np.tanh(1.4 * x), rnd, 0.30, 0.30), 0.88)


def hail_ignites(pitch, seed):
    """High above the engine lights: a soft crack, then a hiss that draws away."""
    rnd = np.random.default_rng(seed)
    t = _time(1.0)
    crack = _band(rnd.standard_normal(len(t)), 250, 4200) * np.exp(-t / 0.030)
    jet = _band(rnd.standard_normal(len(t)), 600, 7000) * np.clip(t / 0.02, 0, 1) * np.exp(-t / 0.26)
    whine = np.sin(_sweep(t, 1300 * pitch, 520 * pitch, 4) + 1.4 * np.sin(2 * np.pi * 73 * t)) * np.clip(t / 0.03, 0, 1) * np.exp(-t / 0.22)
    x = 0.9 * crack / np.max(np.abs(crack)) + 0.7 * jet / np.max(np.abs(jet)) + 0.25 * whine
    return _wav(_room(np.tanh(1.2 * x), rnd, 0.6, 0.45), 0.80)


def hail_dives(pitch, seed):
    """All of them come down at once: a howl of many voices that falls and swells until they hit."""
    rnd = np.random.default_rng(seed)
    t = _time(0.80)
    u = np.clip(t / 0.62, 0, 1)
    howl = np.zeros(len(t))
    for _ in range(9):
        f = 1750 * pitch * (0.8 + 0.4 * rnd.random()) * 2 ** (-1.5 * u ** 1.3) * (1 + 0.03 * np.sin(2 * np.pi * (9 + 9 * rnd.random()) * t + 6 * rnd.random()))
        phase = 2 * np.pi * np.cumsum(f) / RATE
        howl += np.sin(phase + 1.1 * np.sin(phase * 0.5)) + 0.3 * np.sin(2 * phase)
    air = _band(rnd.standard_normal(len(t)), 500, 5000)
    swell = np.clip(t / 0.04, 0, 1) * (0.25 + 0.75 * u ** 1.5) * np.exp(-np.clip(t - 0.62, 0, 1) / 0.05)
    x = swell * (0.75 * howl / np.max(np.abs(howl)) + 0.55 * air / np.max(np.abs(air)))
    return _wav(_room(np.tanh(1.5 * x), rnd, 0.5, 0.35), 0.88)


def _loop(make, seed, seconds, over=0.4):
    """A sound that ends as it begins: its last piece runs into the first."""
    rnd = np.random.default_rng(seed)
    x = make(_time(seconds + over), rnd)
    n, m = int(seconds * RATE), int(over * RATE)
    w = np.linspace(0, 1, m)
    y = x[:n].copy()
    y[:m] = x[:m] * np.sqrt(w) + x[n:n + m] * np.sqrt(1 - w)
    return y


def _saw(t, rnd, f0, wobble):
    """A saw blade in steel: a howl with ragged teeth, screeching overtones."""
    slow = _unit(_band(rnd.standard_normal(len(t)), 0.8, 7))
    f = f0 * (1 + wobble * slow)
    p = 2 * np.pi * np.cumsum(f) / RATE
    teeth = np.tanh(3.0 * np.sin(p)) + 0.6 * np.tanh(2.0 * np.sin(2.02 * p + 0.4)) + 0.35 * np.sin(5.03 * p)
    screech = np.sin(7.1 * p + 2.0 * np.sin(2 * np.pi * 61 * t)) * np.clip(0.4 + 0.5 * slow, 0, 1.5)
    grit = _unit(_band(rnd.standard_normal(len(t)), 1400, 9000)) * (0.5 + 0.5 * np.sin(p) ** 2)
    return _band(teeth, 120, 5200) + 0.5 * screech + 0.5 * grit


def drone_leaps(pitch, seed):
    """Six legs push off: a servo snaps upwards, claws scrape, the blades spin up."""
    rnd = np.random.default_rng(seed)
    t = _time(0.62)
    servo = np.tanh(2 * np.sin(2 * np.pi * np.cumsum(170 * pitch * 2 ** (2.2 * np.clip(t / 0.30, 0, 1))) / RATE)) * np.exp(-((t - 0.13) / 0.12) ** 2)
    scrape = _band(rnd.standard_normal(len(t)), 1800, 8000) * np.exp(-t / 0.035)
    push = np.sin(_sweep(t, 150 * pitch, 55, 20)) * np.exp(-t / 0.07)
    spin = _saw(t, rnd, 260 * pitch, 0.02) * np.clip(t / 0.45, 0, 1) ** 2
    x = 0.42 * servo + 0.5 * scrape / np.max(np.abs(scrape)) + 0.7 * push + 0.16 * spin
    return _wav(_room(x, rnd, 0.35, 0.30), 0.80)


def drone_enters(seed):
    """It breaks through the armor: a blow on the hull, tearing sheet metal, the saw bites."""
    rnd = np.random.default_rng(seed)
    t = _time(1.35)
    blow = np.sin(_sweep(t, 210, 48, 14)) * np.exp(-t / 0.13)
    hull = sum(a * np.sin(2 * np.pi * f * t + 1.4 * np.exp(-t / 0.05) * np.sin(2 * np.pi * 97 * t)) * np.exp(-t / d) for f, a, d in ((173, 1.0, 0.30), (291, 0.8, 0.24), (467, 0.6, 0.17), (811, 0.45, 0.11), (1373, 0.3, 0.07)))
    tear = _saw(t, rnd, 410, 0.10) * np.clip((t - 0.06) / 0.05, 0, 1) * np.exp(-np.maximum(t - 0.35, 0) / 0.30)
    crackle = _sparks(t, rnd, 320, 0.007, 2000, 10000, np.exp(-t / 0.4))
    x = 1.0 * blow + 0.34 * hull + 0.24 * tear + 0.34 * crackle / np.max(np.abs(crackle))
    return _wav(_room(np.tanh(1.2 * x), rnd, 0.6, 0.38), 0.93)


def drone_eats(seed):
    """Inside: the saws work behind armor plate, it rumbles, something breaks off now and then. A loop."""
    def make(t, rnd):
        load = 0.6 + 0.4 * np.clip(_unit(_band(rnd.standard_normal(len(t)), 0.7, 4)), -1.2, 1.2)
        saw = _band(_saw(t, rnd, 300, 0.05), 90, 2600) * load
        second = _band(_saw(t, rnd, 233, 0.07), 90, 1900) * (1.5 - load)
        rumble = _unit(_band(rnd.standard_normal(len(t)), 35, 160))
        knock = np.zeros(len(t))
        for _ in range(int(len(t) / RATE * 4)):
            k = int(rnd.random() * (len(t) - 0.3 * RATE))
            s = t[:int(0.3 * RATE)]
            f = 120 * 2 ** (rnd.random() * 1.8)
            knock[k:k + len(s)] += (0.4 + 0.6 * rnd.random()) * (np.sin(2 * np.pi * f * s) + 0.6 * np.sin(2 * np.pi * f * 2.71 * s)) * np.exp(-s / 0.05)
        crackle = _sparks(t, rnd, 160, 0.008, 1800, 9000, np.ones(len(t)))
        return 0.26 * saw + 0.20 * second + 0.16 * rumble + 0.42 * knock + 0.26 * crackle / np.max(np.abs(crackle))
    x = np.tanh(_loop(make, seed, 3.0))
    data = np.round(x / np.max(np.abs(x)) * 0.72 * 32767).astype("<i2").tobytes()
    head = struct.pack("<HHIIHH", 1, 1, RATE, RATE * 2, 2, 16)
    return b"RIFF" + struct.pack("<I", 36 + len(data)) + b"WAVEfmt " + struct.pack("<I", 16) + head + b"data" + struct.pack("<I", len(data)) + data


def stasis_ray(seed):
    """The ray that holds a vehicle: a deep electric hum that beats against itself, glassy overtones, crackling arcs. A loop."""
    def make(t, rnd):
        slow = _unit(_band(rnd.standard_normal(len(t)), 0.6, 5))
        p = 2 * np.pi * 96 * t
        hum = np.tanh(1.8 * np.sin(p + 0.7 * np.sin(2 * np.pi * 7 * t))) + 0.7 * np.tanh(1.6 * np.sin(1.5 * p + 0.5 * slow)) + 0.5 * np.sin(2.02 * p)
        glass = sum(a * np.sin(2 * np.pi * f * t + 1.6 * np.sin(2 * np.pi * m * t)) for f, a, m in ((1180, 0.5, 11), (1770, 0.35, 17), (2650, 0.2, 23)))
        glass = glass * (0.55 + 0.45 * np.sin(2 * np.pi * 14 * t)) * np.clip(0.8 + 0.3 * slow, 0, 1.4)
        crackle = _sparks(t, rnd, 130, 0.006, 2200, 11000, np.ones(len(t)))
        return 0.42 * _band(hum, 60, 2400) + 0.20 * glass + 0.38 * crackle / np.max(np.abs(crackle))
    x = np.tanh(_loop(make, seed, 2.0))
    data = np.round(x / np.max(np.abs(x)) * 0.72 * 32767).astype("<i2").tobytes()
    head = struct.pack("<HHIIHH", 1, 1, RATE, RATE * 2, 2, 16)
    return b"RIFF" + struct.pack("<I", 36 + len(data)) + b"WAVEfmt " + struct.pack("<I", 16) + head + b"data" + struct.pack("<I", len(data)) + data


def drone_leaves(seed):
    """It bursts out of the wreck: steel gives way, a servo howl of triumph, bits of metal fall."""
    rnd = np.random.default_rng(seed)
    t = _time(1.5)
    crack = _band(rnd.standard_normal(len(t)), 400, 8500) * np.exp(-t / 0.05)
    boom = np.sin(_sweep(t, 180, 42, 11)) * np.exp(-t / 0.22)
    howl = _band(np.tanh(2 * np.sin(2 * np.pi * np.cumsum(240 * 2 ** (1.7 * np.sin(np.pi * np.clip((t - 0.10) / 0.6, 0, 1)))) / RATE)), 150, 4000) * np.clip((t - 0.10) / 0.05, 0, 1) * np.exp(-np.maximum(t - 0.45, 0) / 0.12)
    fall = np.zeros(len(t))
    for _ in range(26):
        k = int((0.15 + rnd.exponential(0.30)) * RATE)
        if k < len(t) - 2000:
            s = t[:len(t) - k]
            f = 700 * 2 ** (rnd.random() * 2)
            fall[k:] += (0.3 + rnd.random()) * (np.sin(2 * np.pi * f * s) + 0.5 * np.sin(2 * np.pi * f * 2.76 * s)) * np.exp(-s / (0.02 + 0.05 * rnd.random()))
    x = 0.8 * crack / np.max(np.abs(crack)) + 0.95 * boom + 0.26 * howl + 0.34 * fall / np.max(np.abs(fall))
    return _wav(_room(np.tanh(1.2 * x), rnd, 0.6, 0.38), 0.92)


def drone_bites(pitch, seed):
    """One bite: a short rip of the saw and a snap."""
    rnd = np.random.default_rng(seed)
    t = _time(0.42)
    rip = _saw(t, rnd, 480 * pitch, 0.06) * np.clip(t / 0.01, 0, 1) * np.exp(-np.maximum(t - 0.09, 0) / 0.05)
    snap = _band(rnd.standard_normal(len(t)), 700, 7000) * np.exp(-np.maximum(t - 0.06, 0) / 0.02) * (t > 0.05)
    thud = np.sin(_sweep(t, 170 * pitch, 60, 18)) * np.exp(-t / 0.06)
    x = 0.28 * rip + 0.55 * snap / np.max(np.abs(snap)) + 0.7 * thud
    return _wav(_room(x, rnd, 0.3, 0.3), 0.82)


def _comb_clicks(t, rnd, count, when, low, high):
    """Glassy ticks, one per comb; when(u) = the moment of the comb u (0 the lowest, 1 the highest one)."""
    out = np.zeros(len(t))
    for _ in range(count):
        u = rnd.random()
        k = int(np.clip(when(u) + 0.02 * rnd.standard_normal(), 0, t[-1] - 0.05) * RATE)
        s = t[:len(t) - k]
        f = low * (high / low) ** u * (1 + 0.02 * rnd.standard_normal())
        tone = np.sin(2 * np.pi * f * s) + 0.4 * np.sin(2 * np.pi * f * 2.76 * s)
        out[k:] += (0.3 + 0.7 * rnd.random()) * tone * np.exp(-s / (0.018 + 0.03 * rnd.random()))
    return out


def dome_up(seed):
    """The dome closes from the ground to the top: a deep swell, ticks that climb, then it locks and rings."""
    rnd = np.random.default_rng(seed)
    t = _time(2.35)
    lock = 1.55                                       # the last comb, as in the picture (W3DDomeFx.cpp)
    s = np.maximum(t - lock, 0)
    on = (t >= lock).astype(float)
    rise = np.clip(t / lock, 0, 1)
    phase = 2 * np.pi * np.cumsum(46 + 92 * rise ** 1.7) / RATE
    swell = (np.sin(phase) + 0.55 * np.sin(2 * phase + 0.6 * np.sin(2 * np.pi * 6.5 * t)) + 0.3 * np.sin(3 * phase)) * rise ** 1.3
    swell *= 1 - on * (1 - np.exp(-s / 0.22))
    air = _unit(_band(rnd.standard_normal(len(t)), 300, 1500)) * rise ** 2 * (1 - on * (1 - np.exp(-s / 0.10)))
    ticks = _comb_clicks(t, rnd, 190, lambda u: 0.04 + 1.45 * u ** 0.85, 620, 3300)
    thump = np.sin(_sweep(s, 150, 47, 16)) * on * np.exp(-s / 0.20)
    ring = sum(a * np.sin(2 * np.pi * f * s) * np.exp(-s / d) for f, a, d in ((294, 1.0, 0.42), (441, 0.7, 0.36), (588, 0.5, 0.27), (882, 0.3, 0.18))) * on
    x = 0.55 * swell + 0.10 * air + 0.42 * ticks / np.max(np.abs(ticks)) + 0.95 * thump + 0.24 * ring
    return _wav(_room(x, rnd, 0.80, 0.40), 0.90)


def dome_hit(pitch, seed):
    """A hit on a big hull: a dull push, then a deep bell of glass."""
    rnd = np.random.default_rng(seed)
    t = _time(0.80)
    push = np.sin(_sweep(t, 165 * pitch, 52, 24)) * np.exp(-t / 0.085)
    bell = sum(a * np.sin(2 * np.pi * f * pitch * t + 1.2 * np.exp(-t / 0.07) * np.sin(2 * np.pi * 131 * t)) * np.exp(-t / d)
               for f, a, d in ((311, 1.0, 0.23), (517, 0.75, 0.18), (873, 0.55, 0.12), (1429, 0.40, 0.075), (2210, 0.25, 0.045)))
    snap = _band(rnd.standard_normal(len(t)), 1100, 8000) * np.exp(-t / 0.013)
    crackle = _sparks(t, rnd, 170, 0.007, 1900, 9000, np.exp(-t / 0.16))
    x = 0.90 * push + 0.33 * bell + 0.45 * snap / np.max(np.abs(snap)) + 0.25 * crackle / (np.max(np.abs(crackle)) + 1e-9)
    return _wav(_room(x, rnd, 0.50, 0.42), 0.80)


def dome_holds(seed):
    """It catches a superweapon: a huge blow, then the hull groans under the strain, higher and higher."""
    rnd = np.random.default_rng(seed)
    t = _time(2.25)
    crack = _band(rnd.standard_normal(len(t)), 500, 8500) * np.exp(-t / 0.05)
    boom = np.sin(_sweep(t, 170, 31, 7)) * np.exp(-t / 0.42)
    rumble = _unit(_band(rnd.standard_normal(len(t)), 35, 190)) * np.exp(-t / 0.55)
    strain = np.clip((t - 0.15) / 0.5, 0, 1) * np.clip((2.25 - t) / 0.12, 0, 1)
    shake = 0.60 + 0.40 * np.sin(2 * np.pi * np.cumsum(9 + 7 * t) / RATE)
    phase = 2 * np.pi * np.cumsum(118 + 74 * (t / 2.25) ** 1.6 + 3 * np.sin(2 * np.pi * 5.1 * t)) / RATE
    groan = (np.sin(phase) + 0.6 * np.sin(1.503 * phase) + 0.45 * np.sin(2.01 * phase) + 0.25 * np.sin(4.03 * phase)) * strain * shake
    crackle = _sparks(t, rnd, 300, 0.008, 1700, 10000, 0.25 + 0.75 * t / 2.25)
    x = 0.95 * crack / np.max(np.abs(crack)) + 1.10 * boom + 0.20 * rumble + 0.30 * groan + 0.34 * crackle / np.max(np.abs(crackle))
    return _wav(_room(x, rnd, 0.70, 0.40), 0.95)


def dome_breaks(seed):
    """All combs burst: a crack, a deep boom, and for two seconds splinters of glass rain down."""
    rnd = np.random.default_rng(seed)
    t = _time(2.70)
    crack = _band(rnd.standard_normal(len(t)), 600, 10000) * np.exp(-t / 0.045)
    boom = np.sin(_sweep(t, 190, 34, 8)) * np.exp(-t / 0.38)
    fall = np.sin(_sweep(t, 1500, 70, 4.2) + 2.8 * np.sin(2 * np.pi * 83 * t)) * np.exp(-t / 0.26)
    splinters = np.zeros(len(t))
    for _ in range(170):
        k = int(min(0.03 + rnd.exponential(0.48), 2.2) * RATE)
        f = 1150 * 2 ** (rnd.random() * 2.5)
        s = t[:len(t) - k]
        tone = np.sin(2 * np.pi * f * s) + 0.5 * np.sin(2 * np.pi * f * 2.76 * s) + 0.25 * np.sin(2 * np.pi * f * 5.4 * s)
        splinters[k:] += (0.2 + rnd.random()) * tone * np.exp(-s / (0.02 + 0.075 * rnd.random())) * np.exp(-k / RATE / 0.85)
    crackle = _sparks(t, rnd, 190, 0.008, 1800, 10000, np.exp(-t / 0.6))
    x = 1.0 * crack / np.max(np.abs(crack)) + 1.15 * boom + 0.45 * fall + 0.62 * splinters / np.max(np.abs(splinters))
    x += 0.30 * crackle / np.max(np.abs(crackle))
    return _wav(_room(x, rnd, 0.85, 0.42), 0.95)


def dome_ends(seed):
    """Its time is over: the hum sinks, the combs go out from the top to the ground."""
    rnd = np.random.default_rng(seed)
    t = _time(1.75)
    phase = 2 * np.pi * np.cumsum(40 + 108 * np.exp(-1.9 * t)) / RATE
    hum = (np.sin(phase) + 0.55 * np.sin(2 * phase) + 0.3 * np.sin(3 * phase)) * np.clip(t / 0.05, 0, 1) * np.exp(-t / 0.75)
    ticks = _comb_clicks(t, rnd, 130, lambda u: 0.05 + 1.25 * (1 - u) ** 0.9, 480, 2700) * np.exp(-t / 1.1)
    air = _unit(_band(rnd.standard_normal(len(t)), 300, 2400)) * np.exp(-t / 0.55)
    x = 0.60 * hum + 0.40 * ticks / np.max(np.abs(ticks)) + 0.07 * air
    return _wav(_room(x, rnd, 0.70, 0.40), 0.80)


def _glitch(t, rnd, step, low, high):
    """A square-ish tone that jumps to another pitch every step seconds, like data on a line."""
    f = np.repeat(low * (high / low) ** rnd.random(int(t[-1] / step) + 2), int(step * RATE))[:len(t)]
    phase = 2 * np.pi * np.cumsum(f) / RATE
    return _band(np.tanh(3 * np.sin(phase)), low * 0.5, 7000)


def virus_scan(seed):
    """The field before it strikes, 3 s: data runs over a deep pulse that beats faster and faster."""
    rnd = np.random.default_rng(seed)
    t = _time(3.0)
    age = t / 3.0
    beat = (0.5 + 0.5 * np.cos(2 * np.pi * (1.2 * t + 2.2 * t * age))) ** 3      # as in Ground.hlsl
    phase = 2 * np.pi * np.cumsum(62 + 46 * age ** 1.5) / RATE
    pulse = (np.sin(phase) + 0.5 * np.sin(2.01 * phase) + 0.25 * np.sin(3 * phase)) * (0.25 + 0.75 * beat)
    gate = np.repeat(rnd.random(int(3.0 / 0.045) + 2), int(0.045 * RATE))[:len(t)] < 0.25 + 0.45 * age
    gate = np.convolve(gate.astype(float), np.ones(60) / 60, "same")
    data = _unit(_glitch(t, rnd, 0.045, 520, 2900)) * gate * (0.35 + 0.65 * age)
    whine = np.sin(2 * np.pi * np.cumsum(330 * 2 ** (1.6 * age)) / RATE + 0.8 * np.sin(2 * np.pi * 17 * t)) * age ** 2
    x = (0.62 * pulse + 0.13 * data + 0.16 * whine) * np.clip(t / 0.12, 0, 1)
    return _wav(_room(x, rnd, 0.45, 0.35), 0.75)


def virus_strike(seed):
    """It takes them: a blow, a torn chord that falls, and the lines go silent one by one."""
    rnd = np.random.default_rng(seed)
    t = _time(1.35)
    snap = _band(rnd.standard_normal(len(t)), 700, 9500) * np.exp(-t / 0.022)
    boom = np.sin(_sweep(t, 185, 40, 11)) * np.exp(-t / 0.24)
    tear = sum(a * np.tanh(2.2 * np.sin(_sweep(t, f, f * 0.22, 5.5))) for f, a in ((880, 1.0), (1108, 0.7), (1661, 0.5))) * np.exp(-t / 0.20)
    tear = _band(tear, 150, 6500) * (0.65 + 0.35 * np.sign(np.sin(2 * np.pi * (34 * t + 9 * t ** 2))))
    data = _unit(_glitch(t, rnd, 0.032, 420, 3400)) * (rnd.random(int(1.35 / 0.032) + 2).repeat(int(0.032 * RATE))[:len(t)] < np.exp(-t / 0.45)) * np.exp(-t / 0.5)
    crackle = _sparks(t, rnd, 260, 0.007, 1800, 9500, np.exp(-t / 0.25))
    x = 0.70 * snap / np.max(np.abs(snap)) + 1.00 * boom + 0.36 * tear / np.max(np.abs(tear)) + 0.09 * data + 0.32 * crackle / np.max(np.abs(crackle))
    return _wav(_room(x, rnd, 0.65, 0.42), 0.90)


def takeover_ends(seed):
    """A vehicle goes back: two soft tones down, the ring lets go."""
    rnd = np.random.default_rng(seed)
    t = _time(0.60)
    x = np.zeros(len(t))
    for start, f in ((0.0, 740), (0.13, 494)):
        s = np.maximum(t - start, 0)
        x += (t >= start) * (np.sin(2 * np.pi * f * s) + 0.35 * np.sin(4.02 * np.pi * f * s)) * np.exp(-s / 0.11) * np.clip(s / 0.004, 0, 1)
    hum = np.sin(_sweep(t, 210, 58, 9)) * np.exp(-t / 0.16)
    x = 0.45 * x + 0.60 * hum + 0.05 * _unit(_band(rnd.standard_normal(len(t)), 900, 5000)) * np.exp(-t / 0.05)
    return _wav(_room(x, rnd, 0.40, 0.38), 0.70)


def system_scan(seed):
    """The scan opens: a sweep upwards, then two sonar pings with their echo, data runs quietly under them."""
    rnd = np.random.default_rng(seed)
    t = _time(1.9)
    sweep = np.sin(2 * np.pi * np.cumsum(140 * 2 ** (2.6 * np.clip(t / 0.55, 0, 1))) / RATE)
    sweep = (sweep + 0.4 * np.tanh(2 * sweep)) * np.clip(t / 0.05, 0, 1) * np.exp(-np.maximum(t - 0.40, 0) / 0.07)
    ping = np.zeros(len(t))
    for start, f, a in ((0.52, 1318, 1.0), (0.74, 1318, 0.30), (1.10, 1760, 0.75), (1.32, 1760, 0.22)):
        s = np.maximum(t - start, 0)
        ping += a * (t >= start) * (np.sin(2 * np.pi * f * s) + 0.30 * np.sin(4.01 * np.pi * f * s)) * np.exp(-s / 0.13) * np.clip(s / 0.003, 0, 1)
    gate = np.repeat(rnd.random(int(1.9 / 0.038) + 2), int(0.038 * RATE))[:len(t)] < 0.35
    gate = np.convolve(gate.astype(float), np.ones(60) / 60, "same")
    data = _unit(_glitch(t, rnd, 0.038, 700, 3600)) * gate * np.exp(-((t - 0.75) / 0.55) ** 2)
    hum = np.sin(2 * np.pi * 70 * t) * np.clip(t / 0.2, 0, 1) * np.exp(-t / 0.9)
    x = 0.42 * sweep + 0.50 * ping + 0.055 * data + 0.35 * hum
    return _wav(_room(x, rnd, 0.80, 0.45), 0.72)


def build_files():
    """{archive path: bytes} for JudgementDaten.big."""
    sounds = {
        "jgschild1": hit(1.00, 11), "jgschild2": hit(1.13, 12), "jgschild3": hit(0.88, 13),
        "jgschildbr": broken(21), "jgschildaus": out_of_power(31),
        "jgrail1": railgun(1.0, 41), "jgrail2": railgun(0.92, 42),
        "jgkuppelauf": dome_up(51), "jgkuppel1": dome_hit(1.0, 61), "jgkuppel2": dome_hit(0.89, 62),
        "jgkuppelhaelt": dome_holds(71), "jgkuppelbr": dome_breaks(81), "jgkuppelaus": dome_ends(91),
        "jgvirusfeld": virus_scan(101), "jgvirus": virus_strike(111), "jgrueckgabe": takeover_ends(121),
        "jgscan": system_scan(131),
        "jgzenit1": flak_shot(1.0, 141), "jgzenit2": flak_shot(0.93, 142), "jgzenit3": flak_shot(1.06, 143), "jgzenit4": flak_shot(0.88, 144),
        "jgflak1": flak_burst(1.0, 151), "jgflak2": flak_burst(0.9, 152), "jgflak3": flak_burst(1.12, 153), "jgflaktot": flak_kill(161),
        **{f"jghpuls{i + 1}": pulse_shot(p, 171 + i) for i, p in enumerate((1.0, 0.94, 1.07, 0.89))},
        **{f"jghstart{i + 1}": plasma_launch(p, 181 + i) for i, p in enumerate((1.0, 0.92, 1.08))},
        **{f"jghplasma{i + 1}": plasma_burst(p, 191 + i) for i, p in enumerate((1.0, 0.9, 1.1))},
        **{f"jgaschuss{i + 1}": plasma_cannon(p, 311 + i, 1) for i, p in enumerate((1.0, 0.93, 1.07, 0.88))},
        **{f"jgmschuss{i + 1}": plasma_cannon(p, 321 + i, 2) for i, p in enumerate((0.86, 0.80, 0.92))},
        **{f"jgmtreffer{i + 1}": plasma_burst(p, 331 + i) for i, p in enumerate((0.72, 0.66, 0.78))},
        **{f"jgcpuls{i + 1}": pulse_rifle(p, 341 + i) for i, p in enumerate((1.0, 0.94, 1.06, 0.89, 1.11))},
        **{f"jgvschuss{i + 1}": gauss_shot(p, 351 + i) for i, p in enumerate((1.0, 0.94, 1.06, 0.90))},
        **{f"jgvtreffer{i + 1}": gauss_hit(p, 361 + i) for i, p in enumerate((1.0, 0.91, 1.09))},
        **{f"jgztreffer{i + 1}": gauss_hit(p, 371 + i) for i, p in enumerate((0.72, 0.66, 0.78))},
        **{f"jgeknall{i + 1}": tick_burst(p, 381 + i) for i, p in enumerate((1.0, 0.92))},
        "jgsladen": sun_swells(231), "jgseinschlag": sun_strikes(241), "jgsstrahl": sun_burns(251),
        "jgrladen": hail_charge(391),
        **{f"jgrwurf{i + 1}": hail_throw(p, 401 + i) for i, p in enumerate((1.0, 0.94, 1.06, 0.89, 1.12))},
        **{f"jgrzuend{i + 1}": hail_ignites(p, 411 + i) for i, p in enumerate((1.0, 0.9, 1.1))},
        **{f"jgrsturz{i + 1}": hail_dives(p, 421 + i) for i, p in enumerate((1.0, 0.92))},
        **{f"jgrplasma{i + 1}": plasma_burst(p, 431 + i) for i, p in enumerate((0.92, 0.82, 1.03, 0.75))},
        **{f"jgfsprung{i + 1}": drone_leaps(p, 261 + i) for i, p in enumerate((1.0, 0.92, 1.1))},
        "jglaehm": stasis_ray(311),
        "jgfeintritt": drone_enters(271), "jgffrisst": drone_eats(281), "jgfheraus": drone_leaves(291),
        **{f"jgfbiss{i + 1}": drone_bites(p, 301 + i) for i, p in enumerate((1.0, 0.9, 1.12))},
        "jggladen1": coils_charge(1.0, 201), "jggladen2": coils_charge(0.94, 202),
        **{f"jggschuss{i + 1}": heavy_rail(p, 211 + i) for i, p in enumerate((1.0, 0.93, 1.06))},
        **{f"jggtreffer{i + 1}": heavy_rail_hit(p, 221 + i) for i, p in enumerate((1.0, 0.91, 1.08))},
    }
    return {"Data\\Audio\\Sounds\\" + n + ".wav": d for n, d in sounds.items()}


if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    for name, data in build_files().items():
        open(os.path.join(sys.argv[1], name.split("\\")[-1]), "wb").write(data)
        print(name, len(data), "Byte", round((len(data) - 44) / 2 / RATE, 2), "s")
