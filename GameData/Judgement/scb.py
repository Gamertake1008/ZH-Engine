"""Liest und schreibt Script-Dateien (.scb, DataChunk "CkMp"): lies(bytes) -> Datei, schreibe(Datei) -> bytes.

Knoten: [Name, Version, Kopf, Kinder]. Kopf ist je nach Art eine Liste von Werten:
  Script       [name, comment, conditionComment, actionComment, aktiv, einmal, leicht, normal, schwer, unterprogramm, pause]
  ScriptGroup  [name, aktiv, unterprogramm]
  Condition / ScriptAction / ScriptActionFalse  [typ, [Parameter...]] (Condition ab Version 4 mit eigenem Schlüssel)
  ScriptTeams  [Dict...]   ScriptsPlayers  [mitDicts, [(name, Dict)...]]   sonst rohe Bytes
Parameter: (typ, int, real, text) oder (typ, x, y, z) bei COORD3D. Dict: Liste [(Schlüssel, Typ, Wert)].
"""
import struct
COORD3D = 16
KINDER = {'PlayerScriptsList', 'ScriptList', 'ScriptGroup', 'Script', 'OrCondition'}


class Lesen:
    def __init__(s, d, namen, o=0): s.d, s.n, s.o = d, namen, o
    def f(s, z):
        v = struct.unpack_from('<' + z, s.d, s.o)[0]; s.o += struct.calcsize('<' + z); return v
    def text(s):
        n = s.f('H'); v = s.d[s.o:s.o + n]; s.o += n; return v.decode('latin-1')
    def utext(s):
        n = s.f('H'); v = s.d[s.o:s.o + 2 * n]; s.o += 2 * n; return v.decode('utf-16le')
    def dict(s):
        L = []
        for _ in range(s.f('H')):
            k = s.f('I'); t = k & 255; k = s.n[k >> 8]
            L.append((k, t, [lambda: s.f('B'), lambda: s.f('i'), lambda: s.f('f'), s.text, s.utext][t]()))
        return L
    def parameter(s):
        t = s.f('i'); return (t, s.f('f'), s.f('f'), s.f('f')) if t == COORD3D else (t, s.f('i'), s.f('f'), s.text())


def lies(d, coord=COORD3D):
    assert d[:4] == b'CkMp'
    n, o, tab = struct.unpack_from('<I', d, 4)[0], 8, []
    for _ in range(n):
        l = d[o]; tab.append((d[o + 1:o + 1 + l].decode(), struct.unpack_from('<I', d, o + 1 + l)[0])); o += 5 + l
    namen = {i: x for x, i in tab}

    def knoten(r, ende):
        aus = []
        while r.o < ende:
            name = namen[r.f('I')]; ver = r.f('H'); e = r.f('I'); e += r.o
            K, kids = [], []
            if name == 'Script': K = [r.text() for _ in range(4)] + [r.f('B') for _ in range(6)] + ([r.f('i')] if ver >= 2 else [])
            elif name == 'ScriptGroup': K = [r.text(), r.f('B')] + ([r.f('B')] if ver >= 2 else [])
            elif name in ('Condition', 'ScriptAction', 'ScriptActionFalse'):
                t = r.f('i'); key = namen[r.f('I') >> 8] if (name == 'Condition' and ver >= 4) or (name != 'Condition' and ver >= 2) else None
                K = [t, key, [r.parameter() for _ in range(r.f('i'))]]; rest = r.d[r.o:e]; r.o = e; K.append(rest)
            elif name == 'ScriptTeams':
                while r.o < e: K.append(r.dict())
            elif name == 'ScriptsPlayers':
                m = r.f('i') if ver >= 2 else 0; K = [m, [(r.text(), r.dict() if m else None) for _ in range(r.f('i'))]]
            elif name not in KINDER: K = r.d[r.o:e]; r.o = e
            if name in KINDER: kids = knoten(r, e)
            assert r.o == e, (name, r.o, e); aus.append([name, ver, K, kids])
        return aus
    return tab, knoten(Lesen(d, namen, o), len(d))


def schreibe(tab, baum):
    tab = list(tab); idx = dict(tab)
    def nr(k):
        if k not in idx: idx[k] = max(idx.values()) + 1; tab.insert(0, (k, idx[k]))
        return idx[k]
    P = struct.pack
    def text(t): b = t.encode('latin-1'); return P('<H', len(b)) + b
    def dic(D):
        b = P('<H', len(D))
        for k, t, v in D:
            b += P('<I', nr(k) << 8 | t) + (P('<B', v) if t == 0 else P('<i', v) if t == 1 else P('<f', v) if t == 2 else text(v) if t == 3 else P('<H', len(v)) + v.encode('utf-16le'))
        return b
    def par(p): return P('<ifff', *p) if p[0] == COORD3D else P('<iif', *p[:3]) + text(p[3])
    def kn(k):
        name, ver, K, kids = k
        if name == 'Script': b = b''.join(map(text, K[:4])) + bytes(K[4:10]) + (P('<i', K[10]) if ver >= 2 else b'')
        elif name == 'ScriptGroup': b = text(K[0]) + bytes(K[1:])
        elif name in ('Condition', 'ScriptAction', 'ScriptActionFalse'): b = P('<i', K[0]) + (P('<I', nr(K[1]) << 8 | 3) if K[1] else b'') + P('<i', len(K[2])) + b''.join(map(par, K[2])) + K[3]
        elif name == 'ScriptTeams': b = b''.join(map(dic, K))
        elif name == 'ScriptsPlayers': b = (P('<i', K[0]) if ver >= 2 else b'') + P('<i', len(K[1])) + b''.join(text(n) + (dic(D) if K[0] else b'') for n, D in K[1])
        else: b = b'' if name in KINDER else K
        b += b''.join(map(kn, kids)); return P('<IHI', nr(name), ver, len(b)) + b
    leib = b''.join(map(kn, baum))
    return b'CkMp' + P('<I', len(tab)) + b''.join(bytes([len(k)]) + k.encode() + P('<I', i) for k, i in tab) + leib
