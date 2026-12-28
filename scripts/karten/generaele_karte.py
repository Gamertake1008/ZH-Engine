"""Karte "Sandbox Generaele": jeder spielbare General hat ein eigenes Feld mit allen Gebäuden, dazu freie Felder für spätere Generäle.

  python generaele_karte.py <Spielordner> <JudgementDaten.big> <Vorlage.map> <Ausgabeordner>
  Verteilt wird sie aus GameData/Judgement/Karten (dort als Ausgabeordner "GameData/Judgement/Karten/Sandbox Generaele").

Wer dazugehört und was er bauen kann, liest das Skript aus den Spieldaten (PlayerTemplate, Bauleiste des Bauarbeiters). Kommt ein General dazu,
genügt ein neuer Lauf: er bekommt das nächste freie Feld seines Volks. Aus der Vorlage (Sandbox Lite oder die fertige Karte selbst) kommen nur
Seiten, das Skript „Karte aufgedeckt“ und Licht. Alles gehört dem ersten Spieler (dem Gastgeber). Jeder Spieler hat nach einer Sekunde Rang 5
und PUNKTE Generals- oder Forschungspunkte (map.ini) und bekommt sein Geld jede Sekunde wieder aufgefüllt.
"""
import math
import os
import re
import struct
import sys
from collections import Counter

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HIER, '..', 'renderer', 'terrainhd'), os.path.join(HIER, '..', 'models'), os.path.join(HIER, '..', '..', 'GameData', 'Judgement')]
NAME = 'Sandbox Generaele'
RAND, STRASSE = 20, 8              # Zellen zu 10 Einheiten
FELD_B, FELD_H = 92, 78
SPALTEN, REIHEN_JE_VOLK = 5, 2     # je Volk eine volle und eine freie Reihe
START_H = 84
LUECKE = 34.0
WINKEL = -math.pi / 4
VOELKER = ('America', 'China', 'GLA')
NUR_PLATZ = set()                  # Generäle ohne fertige Modelle: Feld und Name, aber keine Gebäude
GELD, PUNKTE = 9999999, 9999
NAMEN = {'America': 'USA', 'AmericaSuperWeaponGeneral': 'SUPERWAFFEN', 'AmericaLaserGeneral': 'LASER', 'AmericaAirForceGeneral': 'LUFTWAFFE', 'AmericaMercerGeneral': 'MERCER', 'China': 'CHINA', 'ChinaTankGeneral': 'PANZER',
         'ChinaInfantryGeneral': 'INFANTERIE', 'ChinaNukeGeneral': 'NUKLEAR', 'ChinaDonnerGeneral': 'DONNER', 'GLA': 'GLA', 'GLAToxinGeneral': 'GIFT', 'GLADemolitionGeneral': 'SPRENGSTOFF', 'GLAStealthGeneral': 'TARNUNG',
         'GLASchrottbaronGeneral': 'SCHROTTBARON', 'Boss': 'BOSS'}
SCHRIFT = {'A': '01110100011000111111100011000110001', 'B': '11110100011000111110100011000111110', 'C': '01111100001000010000100001000001111', 'D': '11110100011000110001100011000111110',
           'E': '11111100001000011110100001000011111', 'F': '11111100001000011110100001000010000', 'G': '01111100001000010011100011000101111', 'H': '10001100011000111111100011000110001',
           'I': '11111001000010000100001000010011111', 'J': '00111000100001000010000101001001100', 'K': '10001100101010011000101001001010001', 'L': '10000100001000010000100001000011111',
           'M': '10001110111010110101100011000110001', 'N': '10001110011010110011100011000110001', 'O': '01110100011000110001100011000101110', 'P': '11110100011000111110100001000010000',
           'Q': '01110100011000110001101011001001101', 'R': '11110100011000111110101001001010001', 'S': '01111100001000001110000010000111110', 'T': '11111001000010000100001000010000100',
           'U': '10001100011000110001100011000101110', 'V': '10001100011000110001100010101000100', 'W': '10001100011000110101101011101110001', 'X': '10001100010101000100010101000110001',
           'Y': '10001100010101000100001000010000100', 'Z': '11111000010001000100010001000011111', '1': '00100011000010000100001000010001110', '2': '01110100010000100010001000100011111',
           '3': '11110000010000101110000010000111110', '4': '00010001100101010010111110001000010', '5': '11111100001111000001000011000101110', '6': '01110100001000011110100011000101110',
           '7': '11111000010001000100010000100001000', '8': '01110100011000101110100011000101110', '9': '01110100011000101111000010000101110', '0': '01110100011001110101110011000101110', ' ': '0' * 35}
# Boden: Name in Terrain.ini, Kacheln in der Breite, Farbe im Vorschaubild
BOEDEN = (('GrassMediumType1', 4, (74, 92, 48)), ('AsphaltType1', 2, (58, 58, 60)), ('SnowType1', 2, (235, 235, 235)), ('SandMediumType7', 4, (150, 128, 88)))
GRAS, ASPHALT, WEISS, SAND = range(4)


# ---------------------------------------------------------------- Spieldaten
class Daten:
    def __init__(self, spiel, big):
        import judgement_big
        ini = {k.lower().replace('/', '\\'): v for k, v in judgement_big.original_inis(spiel).items()}
        with open(big, 'rb') as f:
            d = f.read()
        p = 16
        for _ in range(struct.unpack('>I', d[8:12])[0]):
            a, l = struct.unpack('>II', d[p:p + 8])
            e = d.index(0, p + 8)
            k = d[p + 8:e].decode().lower()
            p = e + 1
            if k.endswith('.ini'):
                ini[k] = d[a:a + l].decode('latin-1')
        text = re.sub(r'[ \t]*(;|//)[^\n]*', '', '\n'.join(v.replace('\r', '') for v in ini.values()))
        self.b = {}
        for m in re.finditer(r'^(Object|ObjectReskin|PlayerTemplate|CommandSet|CommandButton)[ \t]+(\S+)([^\n]*)\n(.*?)^End\b', text, re.M | re.S | re.I):
            self.b[m[1].lower().replace('reskin', ''), m[2].lower()] = (m[2], m[3].strip(), m[4])

    @staticmethod
    def wert(text, feld):
        m = re.search(rf'^\s*{feld}\s*=?[ \t]+(\S[^\n]*)', text, re.M | re.I)
        return m[1].strip() if m else None

    def feld(self, objekt, feld):
        _, eltern, text = self.b['object', objekt.lower()]
        w = self.wert(text, feld)
        return w if w or not eltern else self.feld(eltern, feld)

    def generaele(self):
        """{Volk: [(Seite, Bauarbeiter, [Gebäude])]}, die alten zuerst"""
        aus = {v: [] for v in VOELKER}
        for (art, _), (_, _, t) in self.b.items():
            if art != 'playertemplate' or not re.search(r'PlayableSide\s*=\s*Yes', t, re.I):
                continue
            seite, bauer, zentrale = (self.wert(t, f) for f in ('Side', 'StartingUnit0', 'StartingBuilding'))
            leiste = self.b['commandset', self.feld(bauer, 'CommandSet').lower()][2]
            bauten = [zentrale] if zentrale else []      # ohne: noch nicht wählbar (judgement_big.OHNE_MODELLE)
            for k in re.findall(r'^\s*\d+\s*=\s*(\S+)', leiste, re.M):
                knopf = self.b.get(('commandbutton', k.lower()))
                if knopf and 'DOZER_CONSTRUCT' in knopf[2] and self.wert(knopf[2], 'Object') not in bauten:
                    bauten.append(self.wert(knopf[2], 'Object'))
            volk = next((v for v in VOELKER if seite.startswith(v)), 'GLA')
            aus[volk].append((seite, bauer, bauten))
        for v, liste in aus.items():
            liste.sort(key=lambda g: (g[0] == 'Boss', g[0] != v))      # sonst Reihenfolge der Spieldaten
            if len(liste) > SPALTEN * REIHEN_JE_VOLK:
                raise SystemExit(f'{v}: {len(liste)} Generäle, REIHEN_JE_VOLK erhöhen')
        return aus

    def masse(self, objekt):
        """halbe Breite und Tiefe des gedrehten Gebäudes"""
        a = float(self.feld(objekt, 'GeometryMajorRadius') or 10)
        b = float(self.feld(objekt, 'GeometryMinorRadius') or a) if 'BOX' in (self.feld(objekt, 'Geometry') or '').upper() else a
        return (a, a) if 'BOX' not in (self.feld(objekt, 'Geometry') or '').upper() else ((a + b) / math.sqrt(2),) * 2

    def mit_strom(self, bauten):
        """so viele Kraftwerke, dass alles läuft"""
        p = {g: int((self.feld(g, 'EnergyProduction') or '0').split()[0]) for g in bauten}
        werk = max(p, key=p.get)
        return bauten + [werk] * max(math.ceil(-sum(v for v in p.values() if v < 0) / p[werk]) - 1, 0) if p[werk] > 0 else bauten


# ---------------------------------------------------------------- Kartendatei
class Datei:
    def __init__(self, vorlage):
        with open(vorlage, 'rb') as f:
            d = f.read()
        if d[:4] != b'CkMp':
            raise SystemExit('Vorlage ist gepackt')
        p, self.namen = 8, {}
        for _ in range(struct.unpack('<i', d[4:8])[0]):
            l = d[p]
            self.namen[d[p + 1:p + 1 + l].decode('latin-1')] = struct.unpack('<I', d[p + 1 + l:p + 5 + l])[0]
            p += 5 + l
        art, self.stuecke = {v: k for k, v in self.namen.items()}, {}
        while p < len(d):
            i, v, l = struct.unpack('<IHi', d[p:p + 10])
            self.stuecke[art[i]] = (v, d[p + 10:p + 10 + l])
            p += 10 + l

    def nr(self, name):
        return self.namen.setdefault(name, max(self.namen.values()) + 1)

    def stueck(self, name, version, inhalt):
        return struct.pack('<IHi', self.nr(name), version, len(inhalt)) + inhalt

    @staticmethod
    def text(s):
        return struct.pack('<H', len(s)) + s.encode('latin-1')

    def objekt(self, name, x, y, winkel, besitzer, nummer, **mehr):
        werte = [('objectInitialHealth', 1, 100), ('objectEnabled', 0, 1), ('objectIndestructible', 0, 0), ('objectUnsellable', 0, 0), ('objectPowered', 0, 1), ('objectRecruitableAI', 0, 1), ('objectTargetable', 0, 0),
                 ('originalOwner', 3, besitzer), ('uniqueID', 3, mehr.get('waypointName', f'{name} {nummer}')), ('objectLayer', 3, '')]
        werte += [(k, 3 if isinstance(w, str) else 1, w) for k, w in mehr.items()]
        b = struct.pack('<4fi', x, y, 0.0, winkel, 0) + self.text(name) + struct.pack('<H', len(werte))
        for k, art, w in werte:
            b += struct.pack('<I', self.nr(k) << 8 | art) + (bytes([w]) if art == 0 else struct.pack('<i', w) if art == 1 else self.text(w))
        return self.stueck('Object', 3, b)

    def skript(self, name, einmal, bedingung, taten, sekunden=0):
        """bedingung und taten: (Nummer aus Scripts.h, Name, Werte); Werte: (Art, Zahl, Kommazahl, Text)"""
        def teil(nr, n, werte):
            return struct.pack('<iIi', nr, self.nr(n) << 8 | 3, len(werte)) + b''.join(struct.pack('<iif', *w[:3]) + self.text(w[3]) for w in werte)
        b = self.text(name) + self.text('') * 3 + bytes([1, einmal, 1, 1, 1, 0]) + struct.pack('<i', sekunden)
        return self.stueck('Script', 2, b + self.stueck('OrCondition', 1, self.stueck('Condition', 4, teil(*bedingung))) + b''.join(self.stueck('ScriptAction', 2, teil(*t)) for t in taten))

    def seiten(self):
        """Seiten der Vorlage; die Skripte stehen beim Zivilisten, denn nur dessen Seite bleibt im Gefecht erhalten. Behalten wird nur „Karte aufgedeckt“."""
        v, alt = self.stuecke['SidesList']
        def lies(b):
            p = 0
            while p < len(b):
                i, w, l = struct.unpack('<IHi', b[p:p + 10])
                yield i, w, b[p + 10:p + 10 + l]
                p += 10 + l
        p = alt.rindex(struct.pack('<I', self.nr('PlayerScriptsList')))
        (_, lv, listen), = lies(alt[p:])
        listen = [x for _, _, x in lies(listen)]
        zivil = max(range(len(listen)), key=lambda i: len(listen[i]))
        behalten = [x for _, _, x in lies(listen[zivil]) if struct.pack('<I', self.nr('MAP_REVEAL_ALL_PERM') << 8 | 3) in x]
        if len(behalten) != 1:
            raise SystemExit('Skript „Karte aufgedeckt“ nicht gefunden')
        spieler = [(11, 0, 0.0, f'player{i}') for i in range(8)]
        immer, uhr = (3, 'CONDITION_TRUE', []), (4, 0, 0.0, 'start')
        listen[zivil] = self.stueck('Script', 2, behalten[0]) + b''.join([
            self.skript('geld', 0, immer, [(154, 'PLAYER_SET_MONEY', [s, (0, GELD, 0.0, '')]) for s in spieler], 1),
            # Erst nach einer Sekunde: Der Beginn der Forschung setzt die Punkte noch einmal zurück
            self.skript('uhr', 1, immer, [(6, 'SET_TIMER', [uhr, (0, 30, 0.0, '')])]),
            self.skript('rang', 1, (4, 'TIMER_EXPIRED', [uhr]), [(274, 'PLAYER_SET_RANKLEVEL', [s, (0, 5, 0.0, '')]) for s in spieler])])
        return v, alt[:p] + self.stueck('PlayerScriptsList', lv, b''.join(self.stueck('ScriptList', 1, x) for x in listen))

    def schreibe(self, pfad, neu):
        koerper = b''.join(self.stueck(n, *neu.get(n, alt)) for n, alt in self.stuecke.items())
        kopf = b'CkMp' + struct.pack('<i', len(self.namen)) + b''.join(bytes([len(n)]) + n.encode('latin-1') + struct.pack('<I', i) for n, i in reversed(self.namen.items()))
        with open(pfad, 'wb') as f:
            f.write(kopf + koerper)


# ---------------------------------------------------------------- Aufbau
def packe(daten, bauten, breite, hoehe):
    """Reihen von oben nach unten, große Gebäude hinten; Mitte je Gebäude"""
    m = [(daten.masse(g)[0], i, g) for i, g in enumerate(bauten)]
    m.sort(key=lambda t: (-t[0], t[1]))
    reihen = []
    for r, _, g in m:
        for reihe in reihen:
            if sum(2 * q + LUECKE for q, _ in reihe) + 2 * r <= breite:
                reihe.append((r, g))
                break
        else:
            reihen.append([(r, g)])
    tief = [2 * max(r for r, _ in reihe) for reihe in reihen]
    rest = hoehe - sum(tief) - LUECKE * (len(reihen) - 1)
    if rest < 0:
        raise SystemExit(f'Feld zu klein für {bauten[0]}: {-rest:.0f} fehlen')
    y, aus = hoehe, []
    for reihe, t in zip(reihen, tief):
        frei = (breite - sum(2 * r for r, _ in reihe)) / (len(reihe) + 1)
        x = 0
        for r, g in reihe:
            x += frei + r
            aus.append((g, x, y - t / 2))
            x += r
        y -= t + LUECKE + rest / len(reihen)
    return aus


def main(spiel, big, vorlage, ziel):
    daten, datei = Daten(spiel, big), Datei(vorlage)
    b = SPALTEN * (FELD_B + STRASSE) + STRASSE
    h = len(VOELKER) * REIHEN_JE_VOLK * (FELD_H + STRASSE) + STRASSE + START_H
    boden = [[GRAS] * b for _ in range(h)]
    objekte, nr = [], [0]

    def setze(name, x, y, winkel=WINKEL, besitzer='teamplayer0', **mehr):
        nr[0] += 1
        objekte.append(datei.objekt(name, x, y, winkel, besitzer, nr[0], **mehr))

    def flaeche(x0, y0, x1, y1, art):
        for y in range(y0, y1):
            boden[y][x0:x1] = [art] * (x1 - x0)

    def schreibe(text, x, y, gross):
        for i, z in enumerate(text):
            for k, an in enumerate(SCHRIFT[z]):
                if an == '1':
                    x0, y0 = x + (i * 6 + k % 5) * gross, y + (6 - k // 5) * gross
                    flaeche(x0, y0, x0 + gross, y0 + gross, WEISS)

    flaeche(0, START_H, b, h, ASPHALT)
    frei, uebersicht = 0, []
    for v, volk in enumerate(VOELKER):
        liste = daten.generaele()[volk]
        for platz in range(SPALTEN * REIHEN_JE_VOLK):
            reihe = len(VOELKER) * REIHEN_JE_VOLK - 1 - (v * REIHEN_JE_VOLK + platz // SPALTEN)       # USA oben
            x0, y0 = STRASSE + platz % SPALTEN * (FELD_B + STRASSE), START_H + STRASSE + reihe * (FELD_H + STRASSE)
            belegt = platz < len(liste)
            flaeche(x0, y0, x0 + FELD_B, y0 + FELD_H, GRAS if belegt else SAND)
            if not belegt:
                frei += 1
                text = f'FREI {frei}'
                schreibe(text, x0 + (FELD_B - (len(text) * 6 - 1) * 2) // 2, y0 + FELD_H // 2 - 7, 2)
                continue
            seite, bauer, bauten = liste[platz]
            text = NAMEN.get(seite) or re.sub('^(America|China|GLA)|General$', '', seite).upper()[:15]
            schreibe(text, x0 + (FELD_B - len(text) * 6 + 1) // 2, y0 + 2, 1)
            if seite in NUR_PLATZ:
                uebersicht.append(f'{text}: nur Platz')
                continue
            for g, x, y in packe(daten, daten.mit_strom(bauten), FELD_B * 10 - 40, FELD_H * 10 - 130):
                setze(g, x0 * 10 + 20 + x, y0 * 10 + 110 + y)
            setze(bauer, x0 * 10 + 60, y0 * 10 + 60)
            uebersicht.append(f'{text}: {len(bauten)} Gebäude')
    # Vier Startplätze unten, je mit zwei Nachschublagern
    stellen = []
    for i in range(4):
        x, y = (i + .5) * b * 10 / 4, START_H * 5.0
        setze('*Waypoints/Waypoint', x, y, 0.0, 'team', waypointID=i + 1, waypointName=f'Player_{i + 1}_Start')
        stellen.insert(i, f'  Player_{i + 1}_Start = X:{x:.2f} Y:{y:.2f} Z:0.00')
        for s in (-1, 1):
            stellen.append(f'  supplyPosition = X:{x + s * 330:.2f} Y:{y - 250:.2f} Z:0.00')
            setze('SupplyDock', x + s * 330, y - 250, 0.0, 'teamCivilian')

    w, t = b + 2 * RAND, h + 2 * RAND
    ganz = [[GRAS] * w for _ in range(t)]
    for y in range(h):
        ganz[y + RAND][RAND:RAND + b] = boden[y]
    erste, n = [], 0
    for _, breit, _ in BOEDEN:
        erste.append(n)
        n += breit * breit
    kacheln = [(erste[a] + x // 2 % BOEDEN[a][1] + BOEDEN[a][1] * (y // 2 % BOEDEN[a][1]) << 2) + 2 * (y & 1) + (x & 1) for y, zeile in enumerate(ganz) for x, a in enumerate(zeile)]
    zellen = w * t
    klassen = b''.join(struct.pack('<4i', e, breit * breit, breit, 0) + datei.text(name) for e, (name, breit, _) in zip(erste, BOEDEN))
    neu = {'HeightMapData': (4, struct.pack('<4i', w, t, RAND, 1) + struct.pack('<3i', b, h, zellen) + bytes([16]) * zellen),
           'BlendTileData': (8, struct.pack('<i', zellen) + struct.pack(f'<{zellen}h', *kacheln) + bytes(6 * zellen + t * ((w + 7) // 8)) + struct.pack('<4i', n, 1, 1, len(BOEDEN)) + klassen + bytes(8)),
           'SidesList': datei.seiten(), 'ObjectsList': (3, b''.join(objekte))}
    os.makedirs(ziel, exist_ok=True)
    datei.schreibe(os.path.join(ziel, NAME + '.map'), neu)
    with open(os.path.join(ziel, 'map.ini'), 'w', encoding='latin-1', newline='\n') as f:
        f.write(f'; Erzeugt von scripts/karten/generaele_karte.py: Punkte im Ueberfluss\n\nRank 5\n  SciencePurchasePointsGranted = {PUNKTE}\nEnd\n')
    # Eintrag für die Kartenliste, wie MapCache::writeCacheINI ihn schreibt; Prüfsumme wie Common/CRC.h
    with open(os.path.join(ziel, NAME + '.map'), 'rb') as f:
        inhalt = f.read()
    crc = 0
    for x in inhalt:
        crc = (crc << 1) + x + (crc >> 31) & 0xFFFFFFFF
    pfad = ''.join(z if z.isalnum() else f'_{ord(z):02X}' for z in f'maps\\{NAME}\\{NAME}.map'.lower())
    with open(os.path.join(ziel, NAME + '.ini'), 'w', encoding='latin-1', newline='\n') as f:
        f.write('\n'.join([f'MapCache {pfad}', f'  fileSize = {len(inhalt)}', f'  fileCRC = {crc}', '  timestampLo = 0', '  timestampHi = 0', '  isOfficial = yes', '  isMultiplayer = yes', '  numPlayers = 4',
                           '  extentMin = X:0.00 Y:0.00 Z:0.00', f'  extentMax = X:{b * 10:.2f} Y:{h * 10:.2f} Z:0.00', '  nameLookupTag = MAP:JudgementSandbox', *stellen, 'END', '']))
    # Vorschau 128x128, unten beginnend
    bild = bytearray(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, 128, 128, 32, 8))
    seite = max(b, h)
    for y in range(128):
        for x in range(128):
            i, j = int((x + .5) / 128 * seite - (seite - b) / 2), int((y + .5) / 128 * seite - (seite - h) / 2)
            r, g, bl = BOEDEN[boden[j][i]][2] if 0 <= i < b and 0 <= j < h else (0, 0, 0)
            bild += bytes((bl, g, r, 255))
    with open(os.path.join(ziel, NAME + '.tga'), 'wb') as f:
        f.write(bild)
    print(f'{b}x{h} Zellen, {len(objekte)} Objekte, {frei} freie Felder'); print('; '.join(uebersicht))


if __name__ == '__main__':
    main(*sys.argv[1:])
