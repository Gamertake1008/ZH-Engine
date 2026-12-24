"""Wappen der beiden neuen Generäle für die Auswahl: 256x256 mit durchsichtigem Rand, vierfach gerechnet und verkleinert.
python wappen_generaele.py -> GameData/Judgement/Wappen/JGSchrottbaronWappen, JGInfanterieWappen, JGDonnerWappen"""
import os, struct, sys, zlib
import numpy as np
HIER = os.path.dirname(os.path.abspath(__file__)); ZIEL = os.path.join(HIER, '..', '..', 'GameData', 'Judgement', 'Wappen')
G, S = 256, 4; n = G * S
Y, X = np.mgrid[0:n, 0:n]; X = (X + .5) / n * 2 - 1; Y = 1 - (Y + .5) / n * 2; R = np.hypot(X, Y); W = np.arctan2(Y, X)
def rausch(seed, k):
    r = np.random.default_rng(seed); g = r.random((k + 2, k + 2)); u = (X + 1) / 2 * k; v = (Y + 1) / 2 * k; i, j = u.astype(int), v.astype(int); a, b = u - i, v - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    return (g[j, i] * (1 - a) + g[j, i + 1] * a) * (1 - b) + (g[j + 1, i] * (1 - a) + g[j + 1, i + 1] * a) * b
wolk = lambda s: sum(rausch(s + i, 5 * 2 ** i) / 2 ** i for i in range(5)) / 1.94
def vieleck(P):
    P = np.array(P); d = np.zeros(X.shape, bool); j = len(P) - 1
    for i in range(len(P)):
        (x1, y1), (x2, y2) = P[i], P[j]; q = (y1 > Y) != (y2 > Y); d ^= q & (X < (x2 - x1) * (Y - y1) / ((y2 - y1) or 1e-9) + x1); j = i
    return d
def weich(M, k=7):
    M = M.astype(float)
    for ax in (0, 1):
        for _ in range(3): c = np.cumsum(np.pad(M, [(k, k) if a == ax else (0, 0) for a in (0, 1)], 'edge'), ax); M = (np.take(c, range(2 * k, 2 * k + n), ax) - np.take(c, range(0, n), ax)) / (2 * k)
    return M
def erhaben(I, M, farbe, k=6, kraft=2.6):
    """Teil auf das Bild legen: Schatten, dann Farbe mit Licht von oben links aus der weichen Kante"""
    s = np.roll(weich(M, 10), (10, 10), (0, 1)) * .65 * ~M; I = I * (1 - s[..., None]); h = weich(M, k); gy, gx = np.gradient(h); l = np.clip(1 + (-gx - gy) * -k * kraft * -1, .35, 1.75)
    return np.where(M[..., None], np.clip(np.asarray(farbe, float) * l[..., None], 0, 255), I)
def fertig(I, A, name):
    v = lambda q: q.reshape(G, S, G, S, -1).mean((1, 3)); a = v(A.astype(float)[..., None]); c = v(I * A[..., None]) / np.maximum(a, 1e-6); B = np.clip(np.concatenate([c, a * 255], 2), 0, 255).astype(np.uint8)
    st = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d)); os.makedirs(ZIEL, exist_ok=True)
    open(os.path.join(ZIEL, name), 'wb').write(b'\x89PNG\r\n\x1a\n' + st(b'IHDR', struct.pack('>IIBBBBB', G, G, 8, 6, 0, 0, 0)) + st(b'IDAT', zlib.compress(b''.join(b'\0' + z.tobytes() for z in B), 9)) + st(b'IEND', b''))
def misch(a, b, t): return np.asarray(a, float) * (1 - t[..., None]) + np.asarray(b, float) * t[..., None]
def schrott():
    r1, r2 = wolk(3), wolk(40); rost = misch(misch((92, 44, 20), (188, 96, 38), np.clip(r1 * 2.6 - .8, 0, 1)), (64, 34, 20), np.clip(r2 * 4 - 2.3, 0, 1)); stahl = misch((150, 148, 140), rost, np.clip(r2 * 5 - 2.1, 0, 1))
    zahn = (np.cos(W * 12) > -.05); A = R < np.where(zahn, .97, .84); I = np.zeros((n, n, 3)); I = erhaben(I, A, rost, 9, 3.2); I = erhaben(I, (R < .80) & (R > .70), stahl, 5); I = np.where((R <= .70)[..., None], misch((30, 26, 24), (66, 52, 42), wolk(9)), I)
    for i in range(12):
        w = (i + .5) * np.pi / 6; I = erhaben(I, np.hypot(X - .75 * np.cos(w), Y - .75 * np.sin(w)) < .032, (196, 182, 160), 3)
    # gekreuzte Schraubenschluessel
    for v in (1, -1):
        w = v * np.pi / 4; a, b = X * np.cos(w) + Y * np.sin(w), -X * np.sin(w) + Y * np.cos(w); g = (np.abs(b) < .062) & (np.abs(a) < .56)
        for e in (1, -1): g = (g | (np.hypot(a - e * .57, b) < .135)) & ~((np.abs(b) < .05) & (e * a > .55))
        I = erhaben(I, g & (R < .70), stahl, 5)
    # Totenkopf mit Schutzbrille
    kopf = ((X / .37) ** 2 + ((Y - .12) / .36) ** 2 < 1) | ((np.abs(X) < .215 - .03 * (Y < -.3)) & (Y > -.40) & (Y < 0)); kn = misch((226, 214, 188), (150, 120, 84), np.clip(wolk(77) * 2.4 - .9, 0, 1)); I = erhaben(I, kopf, kn, 12, 5.)
    for q in (-.105, -.035, .035, .105): I = np.where(((np.abs(X - q) < .010) & (Y < -.20) & (Y > -.40))[..., None], (40, 30, 24), I)
    I = np.where(((np.abs(X) < .055 * (.02 - Y) / .10 * .6 + .012) & (Y < -.01) & (Y > -.12))[..., None], (36, 26, 22), I); I = erhaben(I, (np.abs(Y - .13) < .055) & (np.abs(X) < .372), (70, 46, 28), 3)
    for v in (-1, 1): q = np.hypot(X - v * .155, Y - .12); I = erhaben(I, q < .148, (176, 122, 48), 5); I = np.where((q < .108)[..., None], misch((255, 176, 52), (120, 34, 12), np.clip(q / .108 + (X - v * .155 - Y + .12) * 2.2, 0, 1)), I)
    fertig(I, A, 'JGSchrottbaronWappen.png')
def strich(P, B):
    """Pinselstrich: Punkte und Halbbreiten, dazwischen glatt"""
    d = np.zeros(X.shape, bool)
    for (x1, y1), (x2, y2), a, b in zip(P, P[1:], B, B[1:]):
        l = (x2 - x1) ** 2 + (y2 - y1) ** 2 or 1e-9; q = np.clip(((X - x1) * (x2 - x1) + (Y - y1) * (y2 - y1)) / l, 0, 1); d |= np.hypot(X - x1 - q * (x2 - x1), Y - y1 - q * (y2 - y1)) < a + (b - a) * q
    return d
MAEANDER = ['11111110', '10000010', '10111010', '10101010', '10001010', '11111010', '00000010', '11111110']
def infanterie():
    """Chinas Infanterie-General: Rotlack mit Mäander, Drache um das Zeichen für Soldat (Wunsch des Nutzers)"""
    gold = misch((255, 214, 112), (176, 112, 30), np.clip(wolk(5) * 2.2 - .6, 0, 1)); lack = misch((176, 22, 16), (104, 10, 10), np.clip(wolk(8) * 2 - .5, 0, 1)); A = R < .985
    I = erhaben(np.zeros((n, n, 3)), A, gold, 8, 3.); I = np.where((R < .955)[..., None], lack, I)
    k = 30; u = (W / (2 * np.pi) % 1) * k; z = np.array([[c == '1' for c in q] for q in MAEANDER]); ij = np.clip(((.945 - R) / .125 * 8).astype(int), 0, 7); m = z[ij, ((u % 1) * 8).astype(int)] & (R < .945) & (R > .82); I = erhaben(I, m, gold, 3)
    I = erhaben(I, R < .805, gold, 4); I = np.where((R < .785)[..., None], misch((10, 26, 74), (30, 74, 150), np.clip(wolk(21) * 1.6 - .3, 0, 1)), I)
    # Wolkenlocken im Ring
    for a, r, g, v in ((20, .70, .055, 1), (62, .52, .05, -1), (118, .53, .055, 1), (158, .70, .05, -1), (205, .52, .055, 1), (250, .71, .05, 1), (292, .52, .055, -1), (335, .70, .05, 1)):
        a = np.radians(a)
        for dx, f in ((-1.5, .75), (0, 1), (1.5, .75)):
            cx, cy = r * np.cos(a) - dx * g * np.sin(a), r * np.sin(a) + dx * g * np.cos(a); q = np.hypot(X - cx, Y - cy) / (g * f); s = (np.arctan2(Y - cy, X - cx) * v / (2 * np.pi)) % 1
            I = np.where((q < 1)[..., None], misch((236, 244, 255), (60, 116, 196), ((q * 2.2 - s) % 1 > .62).astype(float)), I)
    # Mitte: rote Scheibe mit goldenem Zeichen
    I = erhaben(I, R < .455, gold, 5); I = np.where((R < .43)[..., None], lack * (1.25 - R[..., None]), I)
    # Drache: Leib gegen den Uhrzeigersinn von oben links bis zum Kopf oben
    t0, weite = np.radians(128), np.radians(312); t = ((W - t0) % (2 * np.pi)) / weite; rc = .625 + .05 * np.sin(t * 26); d = R - rc; dick = .092 * np.clip(t * 2.6, 0, 1) ** .7 * np.clip(1.25 - t * .35, 0, 1) + .012; s = t * weite * .625
    gruen = misch((255, 206, 84), (206, 112, 24), np.clip(.5 - d / .16, 0, 1)); schuppe = np.hypot((s / .036 + .5 * (np.floor(d / .026) % 2)) % 1 - .5, (d / .026) % 1) > .82; gruen = np.where(schuppe[..., None], (122, 48, 12), gruen); gruen = np.where((d < -dick * .45)[..., None], np.where(((s / .03) % 1 < .25)[..., None], (150, 70, 24), (255, 240, 190)), gruen)
    kamm = (t < 1) & (d > 0) & (d < dick + .055 * (1 - (s / .06) % 1) * np.clip(t * 4, 0, 1)); I = erhaben(I, kamm, (214, 40, 22), 4)
    P = lambda a, r: (r * np.cos(np.radians(a)), r * np.sin(np.radians(a)))
    for a, aussen in ((215, 1), (262, 0), (338, 1), (24, 0)):
        r = (.68, .83, .87) if aussen else (.58, .46, .41); w = 1 if aussen else -1; b = strich([P(a, r[0]), P(a + 8 * w, (r[0] + r[1]) / 2), P(a + 3, r[1])], [.045, .034, .026])
        for q in (-9, -3, 4, 11): b |= strich([P(a + 3, r[1]), P(a + 3 + q * .8, r[2]), P(a + 3 + q * 1.15, r[2] + (.03 if aussen else -.03))], [.018, .015, .003])
        I = erhaben(I, b, (240, 170, 54), 4)
    I = erhaben(I, (t < 1) & (np.abs(d) < dick), gruen, 8, 3.)
    for q in (-.10, -.03, .05, .12): I = erhaben(I, strich([P(131, .60), P(124 - abs(q) * 40, .60 + q * .8), P(113, .60 + q * 1.5)], [.022, .026, .003]), (214, 40, 22), 4)
    # Kopf: f vorwärts (nach links), h nach oben
    kx, ky, g = .20, .655, 1.12; H = lambda *p: [(kx - f * g, ky + h * g) for f, h in p]
    for p, b in (([(-.02, .02), (-.16, .10), (-.27, .07)], [.05, .035, .004]), ([(-.02, -.03), (-.17, .0), (-.29, -.06)], [.05, .035, .004]), ([(0, -.07), (-.12, -.10), (-.22, -.18)], [.05, .032, .004]), ([(.02, .06), (-.10, .17), (-.20, .19)], [.045, .03, .004])): I = erhaben(I, strich(H(*p), b), (214, 40, 22), 4)
    for p in ([(.03, .08), (-.06, .16), (-.17, .20), (-.22, .27)], [(-.07, .165), (-.08, .23), (-.05, .27)]): I = erhaben(I, strich(H(*p), [.026, .022, .015, .003][-len(p):]), (255, 246, 214), 4)
    I = erhaben(I, vieleck(H((-.02, -.04), (.08, -.07), (.20, -.085), (.27, -.13), (.24, -.155), (.10, -.15), (-.03, -.11))), (232, 150, 40), 4)
    I = np.where(vieleck(H((.05, -.03), (.26, -.035), (.24, -.115), (.08, -.085)))[..., None], (112, 8, 12), I); I = erhaben(I, strich(H((.09, -.07), (.20, -.075), (.31, -.055)), [.014, .012, .003]), (226, 60, 50), 3)
    I = erhaben(I, vieleck(H((-.08, -.07), (-.09, .05), (-.02, .11), (.06, .10), (.12, .045), (.20, .035), (.24, .075), (.30, .06), (.32, .01), (.29, -.03), (.10, -.025), (.05, -.06))), misch((255, 216, 98), (222, 130, 30), np.clip((ky + .06 - Y) / .16, 0, 1)), 7, 3.)
    for f in (.13, .18, .23, .28): I = np.where(vieleck(H((f - .017, -.022), (f + .017, -.022), (f, -.064)))[..., None], (255, 252, 236), I)
    for f in (.15, .21): I = np.where(vieleck(H((f - .015, -.10), (f + .015, -.10), (f, -.062)))[..., None], (255, 252, 236), I)
    I = np.where((np.hypot(X - kx + .075 * g, (Y - ky - .045 * g) * 1.2) < .036)[..., None], (255, 255, 246), I); I = np.where((np.hypot(X - kx + .085 * g, Y - ky - .042 * g) < .018)[..., None], (20, 10, 10), I); I = erhaben(I, strich(H((.01, .075), (.07, .09), (.125, .055)), [.016, .018, .006]), (214, 40, 22), 3)
    I = np.where((np.hypot(X - kx + .285 * g, Y - ky - .035 * g) < .012)[..., None], (110, 30, 10), I); I = erhaben(I, strich(H((.29, .0), (.37, .05), (.40, .13), (.36, .18)), [.012, .010, .008, .002]), (255, 232, 150), 3)
    # Donnerperle
    px, py = -.30, .585; q = np.hypot(X - px, Y - py); I = np.clip(I + (np.exp(-(q / .10) ** 2)[..., None] * np.array((90, 170, 255)) * 1.2) * A[..., None], 0, 255); I = np.where((q < .058)[..., None], misch((255, 255, 255), (110, 190, 255), np.clip(q / .058, 0, 1) ** 2), I)
    # Zeichen Soldat (bing): Berg oben, Querstrich, zwei Beine, in Pinselstrichen
    b = .029; T = [([(.13, .32), (-.02, .275), (-.13, .255)], [b * .5, b * 1.1, b]), ([(-.13, .27), (-.135, .0)], [b * 1.1, b]), ([(-.12, .135), (.20, .15)], [b * .9, b * 1.1]), ([(.065, .14), (.065, -.02)], [b, b]),
        ([(-.30, -.03), (.30, -.01)], [b * 1.1, b * 1.3]), ([(-.09, -.08), (-.15, -.20), (-.25, -.30)], [b * 1.2, b, b * .3]), ([(.08, -.08), (.17, -.18), (.26, -.29)], [b * .5, b, b * 1.4])]
    m = np.zeros((n, n), bool)
    for p, w in T: m |= strich(p, w)
    I = erhaben(I, m, misch((255, 240, 176), (240, 170, 44), np.clip(.5 - Y * 1.4, 0, 1)), 5, 3.)
    fertig(I, A, 'JGInfanterieWappen.png')


TRIGRAMME = ('100', '011', '101', '000', '110', '111', '010', '001')     # im Uhrzeigersinn, Donner oben; je von innen nach außen, 1 = durchgehend
def donner():
    """Achteckiger Spiegel mit den acht Zeichen, das für Donner leuchtet; innen der Tempel, in den der Blitz schlägt"""
    O = np.maximum(np.maximum(np.abs(X), np.abs(Y)), (np.abs(X) + np.abs(Y)) / 2 ** .5 * 1.0); gold = misch((255, 216, 118), (170, 106, 28), np.clip(wolk(5) * 2.2 - .6, 0, 1)); A = O < .97
    porz = misch((240, 244, 250), (214, 224, 238), wolk(12)); I = erhaben(np.zeros((n, n, 3)), A, gold, 9, 3.4); I = erhaben(I, O < .905, (120, 16, 12), 3); I = erhaben(I, O < .89, porz, 3)
    # blaue Ranken auf dem Porzellan
    for i in range(8):
        w = (i + .5) * np.pi / 4 
        for r, g, v in ((.86, .085, 1), (.70, .06, -1)):
            for v2 in (-1, 1):
                a = w + v2 * .105; cx, cy = r * np.cos(a), r * np.sin(a); q = np.hypot(X - cx, Y - cy) / g; s = (np.arctan2(Y - cy, X - cx) * v * v2 / (2 * np.pi)) % 1; I = np.where(((q < 1) & ((q * 2 - s) % 1 > .5) & (O < .885))[..., None], (30, 74, 168), I)
    for i, z in enumerate(TRIGRAMME):
        w = np.pi / 2 - i * np.pi / 4; a, b = X * np.cos(w) + Y * np.sin(w), -X * np.sin(w) + Y * np.cos(w); hell = i == 0
        feld = (np.abs(b) < .205) & (np.abs(a - .775) < .105); I = erhaben(I, feld, gold, 3); I = erhaben(I, (np.abs(b) < .19) & (np.abs(a - .775) < .09), (18, 40, 104) if not hell else (150, 18, 14), 3)
        m = np.zeros((n, n), bool)
        for j, c in enumerate(z): m |= (np.abs(a - .775 - (j - 1) * .055) < .0165) & (np.abs(b) < .155) & ((c == '1') | (np.abs(b) > .032))
        if hell: I = np.clip(I + (weich(m, 14) * feld)[..., None] * np.array((150, 190, 255)), 0, 255)
        I = erhaben(I, m, (250, 252, 255) if hell else gold, 3)
    I = erhaben(I, R < .655, gold, 6, 3.); C = R < .615; Himmel = misch((8, 16, 52), (54, 92, 170), np.clip(wolk(21) * 1.7 - .55 + (Y + .1) * .35, 0, 1)); I = np.where(C[..., None], Himmel, I); vor = I.copy()
    zack = lambda P: vieleck([(x - w, y) for x, y, w in P] + [(x + w, y) for x, y, w in reversed(P)])
    haupt = zack([(-.13, .62, .062), (-.015, .495, .048), (-.105, .475, .050), (.0, .33, .010)]); aeste = strich([(-.07, .49), (-.21, .42), (-.17, .38), (-.33, .27)], [.024, .020, .015, .003]) | strich([(-.02, .52), (.12, .45), (.09, .41), (.27, .30), (.25, .26), (.36, .18)], [.024, .021, .017, .014, .010, .003])
    b = haupt | aeste; I = np.clip(I + (weich(b, 40) * 2.2 + weich(b, 14) * .8)[..., None] * np.array((90, 150, 255)), 0, 255)
    # Wolkenkragen oben
    for cx, cy, g, v in ((-.40, .40, .13, 1), (-.25, .52, .12, 1), (.42, .38, .13, -1), (.27, .51, .12, -1), (-.52, .26, .10, 1), (.53, .25, .10, -1)):
        q = np.hypot(X - cx, Y - cy) / g; s = (np.arctan2(Y - cy, X - cx) * v / (2 * np.pi)) % 1; I = erhaben(I, (q < 1) & C, misch((232, 240, 252), (86, 122, 186), np.clip(((q * 1.9 - s) % 1 - .55) * 9, 0, 1)), 5)
    I = np.where(b[..., None], (246, 250, 255), I)
    # Tempel: Stufen, rote Säulen, zwei geschwungene blaue Dächer
    for y, w in ((-.52, .50), (-.46, .44), (-.40, .38)): I = erhaben(I, (np.abs(X) < w) & (np.abs(Y - y) < .032) & C, (226, 228, 232), 4)
    I = erhaben(I, (np.abs(X) < .085) & (Y > -.56) & (Y < -.365) & C, np.where(((Y / .026) % 1 < .3)[..., None], (110, 12, 10), (198, 34, 24)), 3)
    def halle(y0, y1, w, k):
        nonlocal I
        I = erhaben(I, (np.abs(X) < w) & (Y > y0) & (Y < y1), (74, 14, 12), 4)
        for i in range(k): x = -w + .02 + i * (2 * w - .04) / (k - 1); I = erhaben(I, (np.abs(X - x) < .021) & (Y > y0) & (Y < y1), (206, 36, 26), 4)
        I = erhaben(I, (np.abs(X) < w + .01) & (Y > y1 - .045) & (Y < y1 - .012), gold, 3)
    def dach(y0, y1, w0, w1):
        nonlocal I
        s = np.clip((Y - y0) / (y1 - y0), 0, 1); w = w1 + (w0 - w1) * (1 - s) ** 2.1; u = np.abs(X) / w0; traufe = y0 + .10 * u ** 4; m = (np.abs(X) < w) & (Y > traufe) & (Y < y1)
        spitz = np.zeros((n, n), bool)
        for v in (-1, 1): spitz |= strich([(v * w0 * .62, y0 + .030), (v * w0 * .84, y0 + .045), (v * w0 * 1.02, y0 + .085), (v * w0 * 1.12, y0 + .155)], [.028, .028, .021, .004])
        I = erhaben(I, spitz, gold, 4); q = X / np.maximum(w, 1e-3); I = erhaben(I, m, np.where((np.abs((q * 7) % 1 - .5) > .30)[..., None], (18, 46, 130), (50, 104, 206)), 8, 3.)
        I = erhaben(I, m & ((Y < traufe + .026) | (np.abs(X) > w - .022)), gold, 3); I = erhaben(I, (np.abs(X) < w1 + .03) & (np.abs(Y - y1) < .020), gold, 3)
    halle(-.37, -.13, .30, 6); dach(-.17, .06, .46, .16); halle(.04, .13, .15, 4); dach(.09, .27, .29, .035)
    tuer = (np.abs(X) < .062) & (Y > -.37) & (Y < -.19); I = np.where(tuer[..., None], misch((255, 236, 160), (250, 150, 40), np.clip((-.19 - Y) / .18, 0, 1)), I)
    kugel = np.hypot(X, Y - .315); I = np.clip(I + (np.exp(-(kugel / .13) ** 2) * C)[..., None] * np.array((110, 170, 255)), 0, 255); I = erhaben(I, kugel < .046, (255, 236, 170), 6)
    I = np.where((C | (R > .655))[..., None], I, erhaben(vor, R < .655, gold, 6, 3.)); fertig(I, A, 'JGDonnerWappen.png')


if __name__ == '__main__': schrott(); infanterie(); donner()
