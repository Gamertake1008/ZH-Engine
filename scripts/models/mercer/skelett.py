"""Skelette und Bewegungen fuer Mercers Infanterie, gelesen aus der Spieldatei des Nutzers (nichts davon liegt im Repo).

Das Skelett des Rangers kennt weder Ellenbogen noch Knie: Oberarm und Hand haengen beide am Koerper. Fuer Panzerteile reicht das nicht.
Beides laesst sich zurueckrechnen, denn die x-Achse von Oberarm und Oberschenkel zeigt immer laengs des Glieds; gesucht ist nur die eine
Laenge, bei der der Abstand vom Gelenk zur Hand bzw. zum Fuss in allen Bildern gleich bleibt. vervollstaendigt() haengt vier Knochen an und
schreibt Skelett und alle Bewegungen unter eigenem Namen neu. Titan und Ghost benutzen die Originale unveraendert.
"""
import glob
import math
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import w3dlib as w  # noqa: E402

SPIEL = os.environ.get('ZH_SPIEL', 'C:/Users/tanki/Desktop/Judgement/game')
_ORT = {}


def verzeichnis():
    """Dateiname klein -> (big, Anfang, Laenge); Zero Hour vor Generals."""
    if not _ORT:
        for b in ('W3DZH', 'W3D'):
            for p in glob.glob(f'{SPIEL}/**/{b}.big', recursive=True):
                with open(p, 'rb') as f:
                    kopf = f.read(16)
                    zahl, ende = struct.unpack('>II', kopf[8:16])
                    t, o = f.read(ende), 0
                    for _ in range(zahl):
                        a, l = struct.unpack_from('>II', t, o)
                        e = t.index(b'\0', o + 8)
                        _ORT.setdefault(t[o + 8:e].decode('latin-1').lower().split('\\')[-1], (p, a, l))
                        o = e + 1
    return _ORT


def lies(name):
    p, a, l = verzeichnis()[name.lower() + '.w3d']
    with open(p, 'rb') as f:
        f.seek(a)
        return w.parse(f.read(l))


def drehmatrix(q):
    x, y, z, s = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * s), 2 * (x * z + y * s)],
                     [2 * (x * y + z * s), 1 - 2 * (x * x + z * z), 2 * (y * z - x * s)],
                     [2 * (x * z - y * s), 2 * (y * z + x * s), 1 - 2 * (x * x + y * y)]])


def quaternion(R):
    t = np.trace(R)
    if t > 0:
        s = math.sqrt(t + 1) * 2
        q = ((R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s, s / 4)
    else:
        i = int(np.argmax(np.diag(R)))
        j, k = (i + 1) % 3, (i + 2) % 3
        s = math.sqrt(max(1e-12, 1 + R[i, i] - R[j, j] - R[k, k])) * 2
        q = [0, 0, 0, (R[k, j] - R[j, k]) / s]
        q[i], q[j], q[k] = s / 4, (R[j, i] + R[i, j]) / s, (R[k, i] + R[i, k]) / s
    q = np.array(q)
    return tuple(q / np.linalg.norm(q))


def matrix(t, q):
    A = np.eye(4)
    A[:3, :3], A[:3, 3] = drehmatrix(q), t
    return A


def geruest(name):
    """[(Name, Eltern, t, q)]"""
    for c in lies(name):
        if c.type == w.HIERARCHY:
            return [(p['name'], p['parent'], tuple(p['t']), tuple(p['q'])) for p in w.pivots(c.find(w.PIVOTS)[0])]


def bewegung(name):
    """(Bilder, Bildrate, {Knochen: {Kanal: (erstes Bild, Werte)}})"""
    for c in lies(name):
        if c.type == w.ANIMATION:
            bilder, rate = struct.unpack_from('<2I', c.find(w.ANIMATION_HEADER)[0].data, 36)
            K = {}
            for k in c.find(w.ANIMATION_CHANNEL):
                a, e, breite, art, p, _ = struct.unpack_from('<6H', k.data)
                K.setdefault(p, {})[art] = (a, np.frombuffer(k.data, '<f4', (e - a + 1) * breite, 12).reshape(-1, breite))
            return bilder, rate, K
        if c.type == w.COMPRESSED_ANIMATION:
            raise ValueError(name + ' ist gepackt')


def lokal(K, p, bild):
    t, q = [0.0, 0.0, 0.0], (0, 0, 0, 1)
    for art, (a, W) in K.get(p, {}).items():
        i = bild - a
        if 0 <= i < len(W):
            if art < 3:
                t[art] = float(W[i, 0])
            elif art == w.ANIM_CHANNEL_Q:
                q = tuple(W[i])
    return t, q


def stellung(G, bew=None, bild=0):
    """Weltmatrix je Knochen; ohne Bewegung die Grundhaltung mit seitlich ausgestreckten Armen."""
    M = []
    for i, (_, e, t, q) in enumerate(G):
        A = matrix(t, q)
        if bew:
            A = A @ matrix(*lokal(bew[2], i, bild))
        M.append(M[e] @ A if e >= 0 else A)
    return np.array(M)


# ---- Ranger: Ellenbogen und Knie -----------------------------------------------------------------------------------------
GLIEDER = (('L UPPERA', 'L HAND', 'L ELLENB'), ('R UPPERA', 'R HAND', 'R ELLENB'), ('L THIGH', 'L FOOT', 'L KNIE'), ('R THIGH', 'R FOOT', 'R KNIE'))


def nummer(G, ende):
    return next(i for i, g in enumerate(G) if g[0].upper().endswith(ende))


def _auf(ziel):
    """Kleinste Drehung, die die x-Achse auf ziel legt."""
    z = ziel / np.linalg.norm(ziel)
    v, c = np.cross((1, 0, 0), z), z[0]
    s = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + s + s @ s / max(1e-6, 1 + c)


def laengen(vorlage, G, namen):
    """Je Glied die Laengen (oben, unten) aus allen Bildern mehrerer Bewegungen."""
    aus = {}
    B = [b for b in (bewegung(n) for n in namen)]
    for o, u, _ in GLIEDER:
        i, j = nummer(G, o), nummer(G, u)
        D = []
        for b in B:
            for f in range(0, b[0], 4):
                M = stellung(G, b, f)
                D.append(np.linalg.inv(M[i]) @ M[j][:, 3])
        D = np.array(D)[:, :3]
        beste = min((np.std(np.linalg.norm(D - (l, 0, 0), axis=1)), l) for l in np.arange(1.2, 5.0, 0.01))
        aus[o] = beste[1], float(np.median(np.linalg.norm(D - (beste[1], 0, 0), axis=1))), beste[0]
    return aus


def vervollstaendigt(vorlage, namen, neu, ordner, messen):
    """Schreibt <neu>_SKL und alle Bewegungen <vorlage>_<x> als <neu>_<x>. Rueckgabe: das neue Geruest."""
    G = geruest(vorlage + '_SKL')
    L = laengen(vorlage, G, [f'{vorlage}_{n}' for n in messen])
    H = list(G)
    ruhe = stellung(G)
    neue = []
    for o, u, n in GLIEDER:
        i, j = nummer(G, o), nummer(G, u)
        d = (np.linalg.inv(ruhe[i]) @ ruhe[j][:, 3])[:3] - (L[o][0], 0, 0)
        R0 = _auf(d)
        neue.append((i, j, L[o][0], R0))
        H.append((n, i, (L[o][0], 0.0, 0.0), quaternion(R0)))
    os.makedirs(ordner, exist_ok=True)
    def schreibe(name, stuecke):
        with open(os.path.join(ordner, name + '.W3D'), 'wb') as f:
            f.write(w.write(stuecke))
    schreibe(neu + '_SKL', [w.hierarchy(neu + '_SKL', H)])
    for n in namen:
        b = bewegung(f'{vorlage}_{n}')
        kan = []
        for p, D in b[2].items():
            for art, (a, W) in D.items():
                voll = np.zeros((b[0], W.shape[1]), '<f4')
                if art == w.ANIM_CHANNEL_Q:
                    voll[:, 3] = 1
                voll[a:a + len(W)] = W[:b[0] - a]
                kan.append((p, art, [tuple(map(float, x)) for x in voll] if art == w.ANIM_CHANNEL_Q else [float(x[0]) for x in voll]))
        for nr, (i, j, l, R0) in enumerate(neue):
            Q, alt = [], None
            for f in range(b[0]):
                M = stellung(G, b, f)
                d = (np.linalg.inv(M[i]) @ M[j][:, 3])[:3] - (l, 0, 0)
                q = np.array(quaternion(R0.T @ _auf(d)))
                if alt is not None and q @ alt < 0:
                    q = -q
                alt = q
                Q.append(tuple(map(float, q)))
            kan.append((len(G) + nr, w.ANIM_CHANNEL_Q, Q))
        schreibe(f'{neu}_{n}', [w.animation(f'{neu}_{n}', neu + '_SKL', b[0], b[1], kan)])
    return H, L


def bewegungen(vorlage):
    """Alle Bewegungen, die es zu einer Vorlage gibt (ohne Skelett, Haut und fremde Untergruppen)."""
    v = vorlage.lower() + '_'
    aus = []
    for n in sorted(verzeichnis()):
        r = n[len(v):-4]
        if n.startswith(v) and '_' not in r and r not in ('skl', 'skn'):
            aus.append(r.upper())
    return aus


if __name__ == '__main__':
    for v, n, m in (('AIRngr', 'JGMCYB', ('STA', 'RNA', 'ATA', 'ATBA', 'DTA', 'IDA')), ('AIRngr_F', 'JGMCYBF', ('FDP1', 'FDP2'))):
        H, L = vervollstaendigt(v, bewegungen(v), n, sys.argv[1], m)
        print(n, len(H), 'Knochen', bewegungen(v))
        print({k: tuple(round(float(x), 3) for x in q) for k, q in L.items()})
        print([(i, h[0], h[1]) for i, h in enumerate(H)])
