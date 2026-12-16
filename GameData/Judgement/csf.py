"""Lesen und Schreiben von generals.csf (Texte des Spiels), für judgement_big.py.

Aufbau: Kopf 'CSF ' Version Anzahl-Labels Anzahl-Texte frei Sprache; je Label ' LBL' Anzahl Länge Name,
dann je Text ' RTS' (oder 'WRTS' mit zusätzlichem ASCII-Teil) Länge in UTF-16-Zeichen und die Zeichen bitweise
invertiert. Siehe Core/GameEngine/Source/GameClient/GameText.cpp (parseCSF).
"""
import struct


def lies(daten):
    kennung, version, n_lbl, n_str, frei, sprache = struct.unpack_from('<4s5i', daten, 0)
    assert kennung == b' FSC', kennung
    pos, labels = 24, []
    for _ in range(n_lbl):
        k, anzahl, laenge = struct.unpack_from('<4sii', daten, pos)
        assert k == b' LBL', (k, pos)
        pos += 12
        name = daten[pos:pos + laenge].decode('latin-1')
        pos += laenge
        texte = []
        for _ in range(anzahl):
            k, n = struct.unpack_from('<4si', daten, pos)
            pos += 8
            roh = bytes(b ^ 0xFF for b in daten[pos:pos + 2 * n])
            pos += 2 * n
            extra = None
            if k == b'WRTS':
                n2 = struct.unpack_from('<i', daten, pos)[0]
                extra = daten[pos + 4:pos + 4 + n2]
                pos += 4 + n2
            else:
                assert k == b' RTS', k
            texte.append((roh.decode('utf-16le'), extra))
        labels.append((name, texte))
    return (version, frei, sprache), labels


def schreibe(kopf, labels):
    version, frei, sprache = kopf
    teile = [struct.pack('<4s5i', b' FSC', version, len(labels), sum(len(t) for _, t in labels), frei, sprache)]
    for name, texte in labels:
        n = name.encode('latin-1')
        teile.append(struct.pack('<4sii', b' LBL', len(texte), len(n)) + n)
        for text, extra in texte:
            roh = bytes(b ^ 0xFF for b in text.encode('utf-16le'))
            if extra is None:
                teile.append(struct.pack('<4si', b' RTS', len(text)) + roh)
            else:
                teile.append(struct.pack('<4si', b'WRTS', len(text)) + roh + struct.pack('<i', len(extra)) + extra)
    return b''.join(teile)
