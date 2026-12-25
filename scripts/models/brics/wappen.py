"""Wappen der BRICS-Fraktion als Orden (Wunsch des Nutzers: Schriftzug und Militärabzeichen, edel in Gold) und das Ladebild 800x600 dazu.
python wappen.py -> GameData/Judgement/Wappen/JGBricsWappen.png und JGBricsLaden.png"""
import os, struct, sys, zlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
import wappen_generaele as w
from wappen_generaele import erhaben, misch, wolk, weich, n
X, Y = w.X * 1.02, w.Y * 1.02; R = np.hypot(X, Y); T = np.arctan2(X, Y)     # T: 0 oben, im Uhrzeigersinn
rau = wolk(5); gross = wolk(90)
BRONZE = misch((222, 176, 104), (112, 70, 34), np.clip(rau * 2.2 - .6, 0, 1)); GOLD = misch((255, 222, 140), (178, 120, 46), np.clip(rau * 2. - .5, 0, 1))
STAHL = misch((172, 176, 170), (92, 98, 96), np.clip(gross * 2.2 - .6, 0, 1)); DUNKEL = misch((40, 46, 42), (16, 19, 18), np.clip(gross * 2 - .5, 0, 1)); OLIV = misch((92, 98, 62), (46, 52, 34), np.clip(gross * 2 - .5, 0, 1))
def eck(P, x=X, y=Y):
    d = np.zeros(x.shape, bool); j = len(P) - 1
    for i in range(len(P)):
        (x1, y1), (x2, y2) = P[i], P[j]; d ^= ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / ((y2 - y1) or 1e-9) + x1); j = i
    return d
def flaeche(I, M, f, hell, kante=.35):
    """geschliffene Fläche: gleichmäßig hell, feine helle Kante, etwas Kratzer"""
    q = weich(M, 2); g = np.asarray(f, float) * (hell * (.93 + .14 * rau))[..., None]; g = g * (1 + kante * np.clip(1 - q, 0, 1) * 2)[..., None]
    return np.where(M[..., None], np.clip(g, 0, 255), I)
def schatten(I, M, k=14, s=.7, v=10): return I * (1 - np.roll(weich(M, k), (v, v), (0, 1)) * s)[..., None]
SAMT = misch((30, 40, 62), (9, 12, 22), np.clip(R * .9 + (gross - .5) * .5, 0, 1)); HELL = misch((255, 232, 164), (206, 150, 66), np.clip(rau * 2. - .5, 0, 1)); TIEF = misch((190, 132, 58), (104, 62, 24), np.clip(rau * 2. - .5, 0, 1))
def dreh(a, x0=0., y0=0.):
    """u quer, v längs der Richtung a (0 oben, im Uhrzeigersinn)"""
    x, y = X - x0, Y - y0; return x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a)
def feder(I, A, a, x0, y0, l, b, f, hell):
    u, v = dreh(a, x0, y0); t = np.clip(v / l, 0, 1); s = np.sign(np.sin(a)); m = u + s * .05 * t ** 2      # leicht gebogen
    M = (np.abs(m) < b * np.sqrt(np.clip(1 - t ** 5, 0, 1)) * (.55 + .45 * t)) & (v > 0) & (v < l); I = schatten(I, M, 5, .6, 4) if A.any() else I
    I = flaeche(I, M & (m > 0), f, hell * .80, .5); I = flaeche(I, M & (m <= 0), f, hell * 1.12, .5); I = np.where((M & (np.abs(m) < .0045))[..., None], I * .55, I); return I, A | M
def buchstabe(c, x, y):
    """Feld 0..1 breit, 0..1.35 hoch, Balken .30, abgeschrägte Ecken"""
    H, B, K = 1.35, .30, .20; kasten = (x > 0) & (x < 1) & (y > 0) & (y < H); r = lambda a, b, c_, d: (x > a) & (x < b) & (y > c_) & (y < d)
    oben_r, unten_r = (1 - x) + (H - y) > K, (1 - x) + y > K; oben_l, unten_l = x + (H - y) > K, x + y > K; mitte = H / 2
    if c == 'I': return r(.0, .34, 0, H)
    if c == 'B': return kasten & oben_r & unten_r & ~(r(B, .70, .27, mitte - .125) | r(B, .70, mitte + .125, H - .27)) & ((1 - x) + np.abs(y - mitte) > .13)
    if c == 'R': return (r(0, B, 0, H) | (r(0, 1, mitte - .16, H) & oben_r & ((1 - x) + (y - mitte + .16) > K) & ~r(B, .70, mitte + .11, H - .27))) | eck([(.36, mitte - .10), (.70, mitte - .10), (1.03, 0), (.68, 0)], x, y)
    if c == 'C': return kasten & oben_r & unten_r & oben_l & unten_l & ~(r(B, .70, .27, H - .27) | r(.60, 1.1, .46, H - .46))
    d = kasten & oben_r & unten_r & oben_l & unten_l; return d & ~(r(B, 1.1, mitte + .135, H - .27) & ~r(.70, 1, H - .42, H)) & ~(r(-.1, .70, .27, mitte - .135) & ~r(0, B, 0, .42))
def orden():
    A = np.zeros((n, n), bool); I = np.zeros((n, n, 3))
    for v in (-1, 1):                                                          # Schwerter, Spitzen oben
        a = v * .60; u, l = dreh(a, -v * .10, -.12); kl = (np.abs(u) < .040 * np.clip((.98 - l) / .13, 0, 1)) & (l > -.48) & (l < .98); I = schatten(I, kl, 5, .6, 5)
        I = flaeche(I, kl & (u > 0), STAHL * 1.15, .78, .5); I = flaeche(I, kl & (u <= 0), STAHL * 1.15, 1.25, .5); A |= kl
        par = (np.abs(l + .50 - .25 * np.abs(u)) < .034) & (np.abs(u) < .165); griff = (np.abs(u) < .028) & (l > -.76) & (l < -.48); knauf = np.hypot(u, l + .78) < .050
        for M, f in ((griff, TIEF * .7), (par, HELL), (knauf, HELL)): I = erhaben(I, M, f, 4, 3.); A |= M
    for v in (-1, 1):                                                          # Flügel in drei Lagen, die langen Schwingen hinten
        for z, l0, l1, b, f, h in ((9, .84, .50, .066, TIEF, 1.0), (8, .60, .36, .062, GOLD, .95), (6, .38, .25, .060, HELL, 1.0)):
            for i in range(z):
                t = i / (z - 1); I, A = feder(I, A, v * (1.02 + .98 * t), v * .13, .20 - .20 * t, l0 + (l1 - l0) * t ** 1.2, b, f, h * (1.05 - .25 * t))
    for v in (-1, 1):                                                          # Lorbeer unten
        for i in range(8):
            a = np.pi + v * (.13 + i * .185); px, py = .70 * np.sin(a), .70 * np.cos(a) + .02
            for w_, l in ((a + v * 1.95, .165), (a + v * 1.20, .165)):
                u, q = dreh(w_, px, py); t = np.clip(q / l, 0, 1); M = (np.abs(u) < .036 * np.sin(np.pi * t ** .75)) & (q > 0) & (q < l); I = schatten(I, M, 4, .5, 4); I = flaeche(I, M & (u > 0), GOLD, .72, .5); I = flaeche(I, M & (u <= 0), HELL, 1.05, .5); A |= M
    I = erhaben(I, np.hypot(X, Y + .69) < .055, HELL, 4, 3.); A |= np.hypot(X, Y + .69) < .055
    s = lambda r: np.max([np.abs(X * np.cos(k * np.pi / 3) + (Y + .02) * np.sin(k * np.pi / 3)) for k in range(3)], 0) < r      # Mittelschild
    I = schatten(I, s(.46), 12, .8, 10); I = erhaben(I, s(.46), HELL, 7, 3.4); I = erhaben(I, s(.415), TIEF, 4, 3.); A |= s(.46); I = np.where(s(.395)[..., None], SAMT, I)
    x, y = X / .33, (Y - .02) / .33; r = np.hypot(x, y); z = np.sqrt(np.clip(1 - r ** 2, 0, 1)); lat = np.arcsin(np.clip(y, -1, 1)); lon = np.arctan2(x, z); g = r < 1
    netz = (np.abs((lat / (np.pi / 6) + .5) % 1 - .5) < .05) | (np.abs((lon / (np.pi / 6) + .5) % 1 - .5) * np.cos(lat) < .05) | (r > .965); I = np.where((g & netz)[..., None], GOLD * (.50 + .45 * np.clip(z + .4 * (y - x), 0, 1))[..., None], I)
    def stern(I, x0, y0, r_):
        M = np.zeros((n, n), bool)
        for i in range(10):
            a0, a1 = i * np.pi / 5, (i + 1) * np.pi / 5; p, q = (r_, r_ * .40) if i % 2 == 0 else (r_ * .40, r_); T_ = eck([(x0, y0), (x0 + p * np.sin(a0), y0 + p * np.cos(a0)), (x0 + q * np.sin(a1), y0 + q * np.cos(a1))])
            if i == 0: I = schatten(I, eck([(x0 + (r_ if j % 2 == 0 else r_ * .4) * np.sin(j * np.pi / 5), y0 + (r_ if j % 2 == 0 else r_ * .4) * np.cos(j * np.pi / 5)) for j in range(10)]), max(3, int(r_ * 40)), .8, max(2, int(r_ * 36)))
            I = flaeche(I, T_, HELL, 1.18 if i % 2 else .70, .3); M |= T_
        return I, M
    I, M = stern(I, 0, .60, .235); A |= M
    pl = lambda d: (np.abs(Y + .13) < .215 - d) & (np.abs(X) + np.abs(Y + .13) * .42 < .955 - d * 1.25)                          # Namensplatte
    I = schatten(I, pl(0), 12, .85, 11); I = erhaben(I, pl(0), HELL, 6, 3.4); A |= pl(0); I = erhaben(I, pl(.030), TIEF, 3, 3.); I = np.where(pl(.042)[..., None], SAMT * .75, I)
    h = .238; breit = {'B': 1, 'R': 1.02, 'I': .34, 'C': 1, 'S': 1}; luft = .19; ganz = sum(breit.values()) + 4 * luft; x0 = -ganz * h / 2; M = np.zeros((n, n), bool)
    for c in 'BRICS': M |= buchstabe(c, (X - x0) / h, (Y + .13 + h * 1.35 / 2) / h); x0 += (breit[c] + luft) * h
    I = schatten(I, M, 7, .9, 7); lauf = np.clip(.5 + (Y + .13) / (h * 1.35), 0, 1); I = erhaben(I, M, misch((214, 146, 58), (255, 240, 190), lauf), 4, 3.)
    for v in (-1, 1):
        for dx, dy in ((.695, .085), (.775, 0), (.695, -.085)): I, M = stern(I, v * dx, -.13 + dy, .050)                                                        # sechs Länder
    return I, A
def png(name, B):
    st = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d)); h, b, k = B.shape
    with open(os.path.join(w.ZIEL, name), 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + st(b'IHDR', struct.pack('>IIBBBBB', b, h, 8, 2 if k == 3 else 6, 0, 0, 0)) + st(b'IDAT', zlib.compress(b''.join(b'\0' + z.tobytes() for z in B), 9)) + st(b'IEND', b''))


def ladebild(I, A):
    """800x600: Abendhimmel über staubiger Weite, Bergketten, das Wappen rechts der Mitte (links stehen Karte und Namen)"""
    y, x = np.mgrid[0:600, 0:800] / 600.; B = misch((44, 46, 58), (214, 134, 70), np.clip(y / .66, 0, 1) ** 1.6)
    rng = np.random.default_rng(7); sonne = np.hypot(x - .92, (y - .60) * 1.1); B += (np.exp(-(sonne / .30) ** 2) * 60)[..., None] * np.array((1., .72, .40))
    for i, (h0, a, f) in enumerate(((.60, .055, (150, 98, 66)), (.655, .045, (104, 76, 56)), (.72, .03, (66, 56, 44)))):
        k = sum(np.sin(x * 2 * np.pi * q + rng.random() * 7) / q ** 1.1 for q in (1.3, 2.7, 5.1, 9.7, 19., 37.)) * a * .5; B = np.where((y > h0 + k)[..., None], np.array(f, float) * (1.05 - .5 * np.clip(y - h0, 0, 1))[..., None], B)
    B += (rng.random((600, 800)) - .5)[..., None] * 5
    v = lambda q: q.reshape(256, 4, 256, 4, -1).mean((1, 3)); a = v(A.astype(float)[..., None]); c = v(I * A[..., None])
    s = np.zeros((600, 800)); s[178:434, 278:534] = a[..., 0]
    for ax in (0, 1):
        for _ in range(3): s = sum(np.roll(s, q, ax) for q in range(-8, 9)) / 17
    B *= (1 - .6 * s)[..., None]; B[168:424, 272:528] = B[168:424, 272:528] * (1 - a) + c
    return np.clip(B, 0, 255).astype(np.uint8)


if __name__ == '__main__':
    I, A = orden(); w.fertig(I, A, 'JGBricsWappen.png'); png('JGBricsLaden.png', ladebild(I, A))
