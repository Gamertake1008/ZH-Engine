"""Baukasten fuer Mercers Modelle (laeuft in Blender): Formen, Materialien, Textur backen, W3D schreiben.

Einheit = Spieleinheit, x = vorn, y = links, z = oben. Jedes Stueck haengt an einem Knochen und gehoert zu einer Schicht:
  'rumpf'  gebackene Textur, die grossen Formen  'klein'  dieselbe Textur, Kleinteile
  'team'   graue Textur, bekommt die Spielerfarbe 'licht'  leuchtet selbst in der Spielerfarbe, ohne Textur
  'plasma' leuchtet selbst mit eigener Textur (helle Adern)
  'kette'  laufende Panzerkette, 'blitz' Muendungsfeuer, 'glut' heisses Rohr: eigene Texturkoordinaten, werden nicht gebacken (fahrwerk.py)
Glatte helle Science-Fiction (Plan/General-Mercer.md), aber mit vielen Einzelheiten und Spuren vom Einsatz.
"""
import math
import os
import random
import struct
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import w3dlib as w  # noqa: E402

LILA = (150, 62, 255)          # nur Platzhalter: Was HOUSEGLOW heisst, faerbt die Engine in der Spielerfarbe (W3DAssetManager.cpp)


def gluehen(licht=LILA):
    """Werkstoff fuer alles, was leuchtet. Mit eigener Farbe (oranges Warnlicht) bleibt sie bei jedem Spieler gleich."""
    return w.vertex_material('HOUSEGLOW' if licht[2] > licht[0] else 'licht', diffuse=(0, 0, 0), ambient=(0, 0, 0), emissive=licht)

EIGENE_UV = ('kette', 'blitz', 'glut')
sc = None
LEUCHTET = ('licht', 'zusatzlicht', 'ladung')
TEILE = []          # (Objekt, Knochen, Schicht)
KNOCHEN = {}        # Name -> (Eltern, Ort)
DREHUNG = {}        # Name -> Quaternion, nur fuer Marken und Knochen ohne eigene Bewegung
ZUSTAND = dict(schaden=0, schnee=0, bild=False)     # bild: ohne Backen direkt fuer ein Knopfbild, Materialien nehmen Licht an


def neu(schaden=0, schnee=0, bild=False):
    """Leere Szene; schaden 0 heil, 1 beschaedigt, 2 fast zerstoert."""
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    TEILE.clear()
    KNOCHEN.clear()
    DREHUNG.clear()
    MATERIAL.clear()
    ZUSTAND.update(schaden=schaden, schnee=schnee, bild=bild)


PLASMA = ((0.0, (0.93, 0.80, 1.0)), (0.035, (0.62, 0.26, 1.0)), (0.13, (0.27, 0.035, 0.98)), (0.28, (0.12, 0.01, 0.60)))          # Adern: hell nach dunkel
# ---- Material: alles landet als fertige Farbe im Leuchtkanal, damit es sich in einem Zug backen laesst ------------
FARBEN = {
    'weiss': (0.70, 0.685, 0.64), 'hell': (0.40, 0.392, 0.37), 'graphit': (0.066, 0.067, 0.070), 'stahl': (0.155, 0.150, 0.143),
    'schwarz': (0.016, 0.016, 0.018), 'beton': (0.30, 0.275, 0.235), 'kupfer': (0.36, 0.150, 0.062), 'gelb': (0.56, 0.345, 0.030),
    'glas': (0.030, 0.042, 0.066), 'team': (0.58, 0.58, 0.58), 'rohr': (0.22, 0.217, 0.21), 'schirm': (0.30, 0.10, 0.75), 'plasma': (0.3, 0.05, 1.0),
}
# Blankes Metall unter dem Lack, sichtbar an abgestossenen Kanten und Kratzern
BLANK = {'weiss': (0.15, 0.135, 0.12), 'hell': (0.12, 0.11, 0.10), 'beton': (0.43, 0.40, 0.35), 'kupfer': (0.62, 0.33, 0.17), 'gelb': (0.14, 0.115, 0.09), 'team': (0.17, 0.17, 0.17)}
MATERIAL = {}


class Baum:
    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.n, self.l = self.m.node_tree.nodes, self.m.node_tree.links

    def k(self, typ, ein=None, **attr):
        q = self.n.new(typ)
        for a, v in attr.items():
            setattr(q, a, v)
        for i, v in (ein or {}).items():
            if isinstance(v, bpy.types.NodeSocket):
                self.l.new(v, q.inputs[i])
            else:
                q.inputs[i].default_value = v
        return q

    def r(self, op, *x):
        return self.k('ShaderNodeMath', dict(enumerate(x)), operation=op).outputs[0]

    def rausch(self, vek, skala, detail=6, rau=0.55):
        return self.k('ShaderNodeTexNoise', {'Vector': vek, 'Scale': skala, 'Detail': detail, 'Roughness': rau}).outputs['Fac']

    def rampe(self, wert, *stufen):
        q = self.k('ShaderNodeValToRGB', {0: wert})
        e = q.color_ramp.elements
        while len(e) < len(stufen):
            e.new(0.5)
        for a, (p, f) in zip(e, stufen):
            a.position, a.color = p, (*(f if isinstance(f, tuple) else (f,) * 3), 1)
        return q.outputs[0]

    def misch(self, f, a, b, art='MIX'):
        q = self.k('ShaderNodeMix', data_type='RGBA', blend_type=art)
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket):
                self.l.new(v, q.inputs[i])
            else:
                q.inputs[i].default_value = v if i == 0 else (*v, 1)
        return q.outputs[2]


# Fahrzeuge: dunkler und kontrastreicher als die Gebaeude. Der Nutzer hat den dunklen Lack ausdruecklich bestaetigt (2026-12-23), nicht aufhellen
FAHRZEUGFARBEN = {
    'weiss': (0.40, 0.375, 0.315), 'hell': (0.225, 0.215, 0.190), 'graphit': (0.072, 0.072, 0.073), 'stahl': (0.185, 0.175, 0.160), 'schwarz': (0.012, 0.012, 0.013),
    'kupfer': (0.115, 0.070, 0.045), 'gelb': (0.50, 0.31, 0.030), 'glas': (0.018, 0.030, 0.050), 'team': (0.62, 0.62, 0.62),
    'holz': (0.190, 0.120, 0.062), 'plane': (0.150, 0.138, 0.088), 'rot': (0.300, 0.030, 0.020), 'gummi': (0.030, 0.029, 0.028),
}
WEICH = {}            # Tuch und Leder: Name -> Staerke der Falten; kein abgestossener Lack, keine Rostfahnen
TON = {'fuge': 0.10, 'rand': 1.62, 'niete': 1.30, 'a': 0.80, 'b': 1.16}       # Feinzeichnung, siehe feinheit.py


def fahrzeuglack(art):
    """Oberflaeche der Fahrzeuge: klare Farbe, eingemaltes Licht von oben, helle Kanten, tiefe Schatten; Schmutz nur, wo er hingehoert."""
    grund, _, muster = art.partition('+')
    haus, farbe = grund == 'team', FAHRZEUGFARBEN[grund]
    ton = TON.get(muster, 1.0)
    def grau(*c):
        return (sum(c) / 3,) * 3 if haus else c
    b = Baum(art)
    geo = b.k('ShaderNodeNewGeometry')
    pos, norm = geo.outputs['Position'], geo.outputs['Normal']
    x, nz = b.k('ShaderNodeSeparateXYZ', {0: pos}), b.k('ShaderNodeSeparateXYZ', {0: norm}).outputs['Z']
    c = tuple(min(0.92, q * ton) for q in farbe)
    f = b.misch(b.rampe(b.rausch(pos, 0.16, 5), (0.36, 0.0), (0.64, 1.0)), tuple(q * 0.90 for q in c), tuple(min(1, q * 1.08) for q in c))
    if muster in ('warn', 'gitter'):
        if muster == 'warn':
            s = b.r('GREATER_THAN', b.r('FRACT', b.r('MULTIPLY', b.r('ADD', b.r('ADD', x.outputs[0], x.outputs[1]), x.outputs[2]), 0.24)), 0.5)
        else:
            s = b.r('GREATER_THAN', b.r('FRACT', b.r('MULTIPLY', x.outputs[0], 0.62)), 0.45)
        f = b.misch(s, f, FARBEN['schwarz'])
    if grund in WEICH:
        falte = b.rausch(b.k('ShaderNodeMapping', {0: pos, 2: (0.5, 0.3, 0.8), 3: (0.55, 0.55, 1.5)}).outputs[0], 1.0, 4, 0.55)
        f = b.misch(b.rampe(falte, (0.36, WEICH[grund]), (0.50, 0.0)), f, tuple(q * 0.38 for q in c))
        f = b.misch(b.rampe(falte, (0.52, 0.0), (0.66, WEICH[grund])), f, tuple(min(1, q * 1.45) for q in c))
        f = b.misch(b.rampe(b.rausch(pos, 9.0, 3), (0.42, 0.22), (0.58, 0.0)), f, tuple(q * 0.6 for q in c))
    elif muster not in ('fuge',) and grund not in ('schwarz', 'glas'):
        # Rost- und Regenfahnen nur an Seiten, Schmutzflecken sparsam
        seite = b.rampe(b.r('ABSOLUTE', nz), (0.45, 1.0), (0.80, 0.0))
        fahne = b.rausch(b.k('ShaderNodeMapping', {0: pos, 3: (3.4, 3.4, 0.16)}).outputs[0], 1.0, 5, 0.6)
        f = b.misch(b.r('MULTIPLY', b.rampe(fahne, (0.52, 0.0), (0.70, 0.60)), seite), f, grau(*(q * 0.40 + d for q, d in zip(farbe, (0.030, 0.018, 0.006)))))
        f = b.misch(b.rampe(b.rausch(pos, 0.95, 9, 0.68), (0.54, 0.0), (0.72, 0.38)), f, grau(*(q * 0.45 for q in farbe)))
        # Kanten: Lack bis aufs helle Metall abgestossen
        rund = b.k('ShaderNodeBevel', {'Radius': 0.17}, samples=6).outputs[0]
        eck = b.r('SUBTRACT', 1.0, b.k('ShaderNodeVectorMath', {0: rund, 1: norm}, operation='DOT_PRODUCT').outputs['Value'])
        hell = tuple(min(0.86, q * 1.75 + 0.05) for q in farbe)
        f = b.misch(b.rampe(eck, (0.012, 0.0), (0.07, 0.85)), f, hell)
        rauh = b.r('ADD', eck, b.r('MULTIPLY', b.r('SUBTRACT', b.rausch(pos, 3.4, 8, 0.7), 0.5), 0.36))
        f = b.misch(b.rampe(rauh, (0.115, 0.0), (0.14, 0.80)), f, grau(0.150, 0.125, 0.100))
    if grund == 'glas':                                       # Spiegelung des Himmels
        s = b.r('SINE', b.r('ADD', b.r('MULTIPLY', x.outputs[1], 0.55), b.r('MULTIPLY', x.outputs[2], 0.9)))
        f = b.misch(b.rampe(s, (0.55, 0.0), (0.75, 0.8)), f, (0.12, 0.17, 0.25))
    # Schatten in Winkeln und unter Vorspruengen
    fein = b.k('ShaderNodeAmbientOcclusion', {'Distance': 0.9}, samples=16).outputs['AO']
    weit = b.k('ShaderNodeAmbientOcclusion', {'Distance': 13.0}, samples=16).outputs['AO']
    f = b.misch(1.0, f, b.rampe(fein, (0.30, 0.16), (0.90, 1.0)), 'MULTIPLY')
    f = b.misch(1.0, f, b.rampe(weit, (0.12, 0.16), (0.90, 1.0)), 'MULTIPLY')
    # Eingemaltes Licht: oben hell, Seiten dunkler, unten fast schwarz
    f = b.misch(1.0, f, b.rampe(b.r('ADD', b.r('MULTIPLY', nz, 0.5), 0.5), (0.0, 0.30), (0.5, 0.70), (0.80, 0.98), (1.0, 1.0)), 'MULTIPLY')
    # Staub unten herum, duenn auf den Decks
    if muster != 'fuge':
        f = b.misch(b.rampe(b.r('ADD', b.r('MULTIPLY', x.outputs[2], 0.055 * ZUSTAND.get('staub', 1)), b.r('MULTIPLY', b.rausch(pos, 0.7, 8, 0.66), 0.7)), (0.42, 0.62), (0.78, 0.0)), f, grau(0.200, 0.145, 0.090))
        f = b.misch(b.rampe(b.r('MULTIPLY', nz, b.rausch(pos, 1.3, 9, 0.64)), (0.50, 0.0), (0.70, 0.30)), f, grau(0.33, 0.26, 0.165))
    if ZUSTAND['schaden']:
        s = ZUSTAND['schaden']
        f = b.misch(b.rampe(b.rausch(pos, 0.085, 7, 0.62), (0.51 - 0.07 * s, 0.0), (0.64 - 0.07 * s, 0.94)), f, (0.017, 0.015, 0.014))
        loch = b.rausch(b.k('ShaderNodeMapping', {0: pos, 1: (7, 3, 1)}).outputs[0], 0.22, 3, 0.5)
        f = b.misch(b.rampe(loch, (0.70 - 0.05 * s, 0.0), (0.72 - 0.05 * s, 1.0)), f, (0.020, 0.018, 0.017))
        f = b.misch(b.rampe(loch, (0.685 - 0.05 * s, 0.0), (0.70 - 0.05 * s, 0.9), (0.72 - 0.05 * s, 0.0)), f, grau(0.30, 0.13, 0.055))
        if s == 2:                                            # ausgebrannt: Russ, darunter Rost
            f = b.misch(b.rampe(b.rausch(pos, 0.24, 7, 0.66), (0.36, 0.92), (0.64, 0.45)), f, grau(0.030, 0.025, 0.021))
            f = b.misch(b.rampe(b.rausch(pos, 0.45, 8, 0.7), (0.54, 0.0), (0.68, 0.6)), f, grau(0.115, 0.050, 0.022))
    if ZUSTAND['schnee'] and grund in ('weiss', 'hell', 'beton', 'plane', 'holz', 'graphit'):      # Schnee auf Daechern; Tafeln in Hausfarbe und Leuchten bleiben frei
        d = b.r('ADD', nz, b.r('MULTIPLY', b.r('SUBTRACT', b.rausch(pos, 0.30, 7, 0.66), 0.5), 0.8))
        decke = b.rampe(d, (0.66, 0.0), (0.80, 0.95 if grund != 'graphit' else 0.6))
        luecke = b.rausch(b.k('ShaderNodeMapping', {0: pos, 1: (5, 11, 0)}).outputs[0], 0.085, 6, 0.62)      # abgetaute Stellen, bei Schaden mehr
        t = 0.33 + 0.08 * ZUSTAND['schaden']
        f = b.misch(b.r('MULTIPLY', decke, b.rampe(luecke, (t, 0.0), (t + 0.10, 1.0))), f, tuple(q * (1 - 0.13 * ZUSTAND['schaden']) for q in (0.72, 0.77, 0.86)))
    e = b.k('ShaderNodeEmission', {'Color': f, 'Strength': 1.0})
    b.l.new(e.outputs[0], b.n['Material Output'].inputs['Surface'])
    MATERIAL[art] = b.m
    return b.m


def stoff(art):
    """Farbe eines Teils nach Jahren im Einsatz: Platten mit Fugen, Rostfahnen, abgeplatzter Lack, Kratzer, Staub, Schlamm; je nach Zustand Russ und Schnee.

    Der Nutzer will es realistisch wie die Originale, nicht glatt (Plan/General-Mercer.md, "Eigene Modelle")."""
    if art in MATERIAL:
        return MATERIAL[art]
    if ZUSTAND.get('fahrzeug') and art.split('+')[0] in FAHRZEUGFARBEN:
        return fahrzeuglack(art)
    farbe = FARBEN[art.split('+')[0]]
    b = Baum(art)
    geo = b.k('ShaderNodeNewGeometry')
    pos, norm = geo.outputs['Position'], geo.outputs['Normal']
    f = b.misch(b.rampe(b.rausch(pos, 0.16, 5), (0.35, 0.0), (0.65, 1.0)), tuple(c * 0.76 for c in farbe), tuple(min(1, c * 1.14) for c in farbe))
    if '+warn' in art:           # gelb-schwarze Schraegstreifen
        x = b.k('ShaderNodeSeparateXYZ', {0: pos})
        s = b.r('FRACT', b.r('MULTIPLY', b.r('ADD', b.r('ADD', x.outputs[0], x.outputs[1]), x.outputs[2]), 0.62))
        f = b.misch(b.r('GREATER_THAN', s, 0.5), f, FARBEN['schwarz'])
    if '+gitter' in art:         # Lueftungsgitter
        x = b.k('ShaderNodeSeparateXYZ', {0: pos})
        s = b.r('MINIMUM', b.r('FRACT', b.r('MULTIPLY', x.outputs[0], 1.9)), b.r('FRACT', b.r('MULTIPLY', x.outputs[1], 1.9)))
        f = b.misch(b.r('GREATER_THAN', s, 0.34), f, FARBEN['schwarz'])
    if art == 'plasma':          # helle Adern im Lila, leuchtet selbst
        v = b.r('ABSOLUTE', b.r('SUBTRACT', b.rausch(pos, 0.42, 4, 0.55), 0.5))
        f = b.rampe(v, *PLASMA)
        e = b.k('ShaderNodeEmission', {'Color': f, 'Strength': 1.0})
        b.l.new(e.outputs[0], b.n['Material Output'].inputs['Surface'])
        MATERIAL[art] = b.m
        return b.m
    flach = '+asphalt' in art or '+strich' in art            # gefegter Boden: wenig Staub und Schlamm, damit Belag und Farbe zu sehen sind
    if '+asphalt' in art:        # Reifenspuren laengs (x), Flicken, Oelflecken
        spur = b.rausch(b.k('ShaderNodeMapping', {0: pos, 3: (0.030, 0.95, 1.0)}).outputs[0], 1.0, 5, 0.6)
        f = b.misch(b.rampe(spur, (0.46, 0.0), (0.66, 0.72)), f, tuple(c * 0.36 for c in farbe))
        f = b.misch(b.rampe(b.rausch(b.k('ShaderNodeMapping', {0: pos, 1: (3, 9, 0)}).outputs[0], 0.34, 4, 0.6), (0.60, 0.0), (0.68, 0.70)), f, tuple(c * 0.28 for c in farbe))
        f = b.misch(b.rampe(b.rausch(b.k('ShaderNodeMapping', {0: pos, 1: (13, 2, 0)}).outputs[0], 0.12, 5, 0.6), (0.50, 0.0), (0.70, 0.40)), f, tuple(min(1, c * 1.9 + 0.02) for c in farbe))
    grund = art.split('+')[0]
    lackiert, haus = grund in ('weiss', 'hell', 'team', 'gelb'), grund == 'team'
    def erd(*c):                 # die Hausfarbe wird im Spiel eingefaerbt: dort nur Grautoene
        return (sum(c) / 3,) * 3 if haus else c
    x = b.k('ShaderNodeSeparateXYZ', {0: pos})
    oben = b.k('ShaderNodeSeparateXYZ', {0: norm}).outputs['Z']
    seite = b.rampe(b.r('ABSOLUTE', oben), (0.55, 1.0), (0.80, 0.0))
    fuge = None
    if grund in ('weiss', 'hell', 'beton', 'graphit') and '+' not in art:
        # Platten: waagerechte Fugen ueber die Hoehe, senkrechte rings um die Mitte; jede Platte mit eigenem Ton
        hoch = b.r('DIVIDE', x.outputs[2], 5.2)
        ring = b.r('MULTIPLY', b.r('ARCTAN2', x.outputs[1], x.outputs[0]), 12 / math.tau)
        platte = b.k('ShaderNodeTexWhiteNoise', {0: b.k('ShaderNodeCombineXYZ', {0: b.r('FLOOR', hoch), 1: b.r('FLOOR', ring), 2: 3.0}).outputs[0]}, noise_dimensions='3D').outputs['Value']
        f = b.misch(1.0, f, b.rampe(platte, (0.0, 0.88), (1.0, 1.0)), 'MULTIPLY')
        def linie(wert, breit):
            return b.r('LESS_THAN', b.r('ABSOLUTE', b.r('SUBTRACT', b.r('FRACT', wert), 0.5)), breit)
        fuge = b.r('MULTIPLY', linie(b.r('ADD', hoch, 0.5), 0.010), seite)
        f = b.misch(b.r('MULTIPLY', fuge, 0.82), f, erd(*(c * 0.16 for c in farbe)))
    # feine Sprenkel und fleckiger Schmutz
    f = b.misch(b.rampe(b.rausch(pos, 17, 4), (0.58, 0.0), (0.72, 0.34)), f, tuple(c * 0.45 for c in farbe))
    f = b.misch(b.rampe(b.rausch(pos, 1.15, 8, 0.68), (0.47, 0.0), (0.70, 0.52)), f, erd(*(c * 0.50 + d for c, d in zip(farbe, (0.030, 0.021, 0.011)))))
    # Regen- und Rostfahnen, unter den Fugen staerker
    fahne = b.rausch(b.k('ShaderNodeMapping', {0: pos, 3: (4.2, 4.2, 0.20)}).outputs[0], 1.0, 6, 0.62)
    staerke = b.r('MULTIPLY', b.rampe(fahne, (0.50, 0.0), (0.66, 0.92 if lackiert else 0.60)), b.r('ADD', 0.12, b.r('MULTIPLY', seite, 0.88)))
    if fuge is not None:
        staerke = b.r('MULTIPLY', staerke, b.r('ADD', 0.45, b.r('MULTIPLY', b.r('FRACT', hoch), 0.75)))
    f = b.misch(staerke, f, erd(0.150, 0.062, 0.022) if grund != 'beton' else (0.12, 0.10, 0.08))
    # Schatten in Fugen (fein) und unter Vorspruengen (weit)
    fein = b.k('ShaderNodeAmbientOcclusion', {'Distance': 0.9}, samples=12).outputs['AO']
    weit = b.k('ShaderNodeAmbientOcclusion', {'Distance': 9.0}, samples=12).outputs['AO']
    f = b.misch(1.0, f, b.rampe(fein, (0.30, 0.12), (0.92, 1.0)), 'MULTIPLY')
    f = b.misch(1.0, f, b.rampe(weit, (0.10, 0.28), (0.85, 1.0)), 'MULTIPLY')
    # Kanten und Kratzer: Lack ab bis aufs Metall, am Rand der Abplatzer ein Rostsaum
    rund = b.k('ShaderNodeBevel', {'Radius': 0.20}, samples=6).outputs[0]
    eck = b.r('SUBTRACT', 1.0, b.k('ShaderNodeVectorMath', {0: rund, 1: norm}, operation='DOT_PRODUCT').outputs['Value'])
    rauh = b.r('ADD', eck, b.r('MULTIPLY', b.r('SUBTRACT', b.rausch(pos, 3.4, 8, 0.72), 0.5), 0.42))
    blank = BLANK.get(grund) or tuple(min(0.60, c * 1.9 + 0.09) for c in farbe)
    if lackiert and not flach:
        f = b.misch(b.rampe(eck, (0.02, 0.0), (0.09, 0.45)), f, tuple(min(0.80, c * 1.30) for c in farbe))
        f = b.misch(b.rampe(rauh, (0.085, 0.0), (0.125, 0.75)), f, erd(0.165, 0.075, 0.032))
    kratzer = b.rausch(b.k('ShaderNodeMapping', {0: pos, 2: (0.4, 0.9, 0.5), 3: (1.3, 21, 21)}).outputs[0], 1.0, 2, 0.5)
    schramme = b.r('MULTIPLY', b.rampe(kratzer, (0.715, 0.0), (0.735, 0.9)), b.rampe(b.rausch(pos, 0.7, 2), (0.48, 0.0), (0.58, 1.0)))
    f = b.misch(b.r('MAXIMUM', b.rampe(rauh, (0.125, 0.0), (0.155, 0.95)), schramme), f, blank)
    # Staub liegt auf allem, was nach oben zeigt; unten Schlamm bis in Kniehoehe
    f = b.misch(b.rampe(b.r('MULTIPLY', oben, b.rausch(pos, 1.5, 7, 0.62)), (0.36, 0.0), (0.66, 0.16 if flach else 0.60)), f, erd(0.36, 0.265, 0.165))
    f = b.misch(b.rampe(b.r('ADD', b.r('MULTIPLY', x.outputs[2], 0.13), b.r('MULTIPLY', b.rausch(pos, 1.1, 9, 0.68), 0.75)), (0.44, 0.17 if flach else 0.80), (0.72, 0.0)), f, erd(0.205, 0.140, 0.083))
    if ZUSTAND['schaden']:
        s = ZUSTAND['schaden']
        russ = b.rausch(pos, 0.105, 7, 0.62)
        f = b.misch(b.rampe(russ, (0.50 - 0.06 * s, 0.0), (0.66 - 0.07 * s, 0.93)), f, (0.017, 0.015, 0.014))
        loch = b.rausch(b.k('ShaderNodeMapping', {0: pos, 1: (7, 3, 1)}).outputs[0], 0.30, 3, 0.5)
        f = b.misch(b.rampe(loch, (0.71 - 0.05 * s, 0.0), (0.735 - 0.05 * s, 1.0)), f, (0.03, 0.028, 0.027))
        f = b.misch(b.rampe(loch, (0.695 - 0.05 * s, 0.0), (0.715 - 0.05 * s, 0.75), (0.735 - 0.05 * s, 0.0)), f, (0.24, 0.10, 0.04))
    if ZUSTAND['schnee']:
        d = b.r('ADD', oben, b.r('MULTIPLY', b.r('SUBTRACT', b.rausch(pos, 0.45, 6, 0.65), 0.5), 0.9))
        decke = b.rampe(d, (0.62, 0.0), (0.74, 0.96))
        if flach:                # geraeumte Flaechen: Schneereste in Streifen und Flecken
            rest = b.rausch(b.k('ShaderNodeMapping', {0: pos, 3: (0.045, 0.28, 1.0)}).outputs[0], 1.0, 7, 0.66)
            decke = b.r('MULTIPLY', decke, b.rampe(rest, (0.46, 0.10), (0.60, 0.92)))
        f = b.misch(decke, f, (0.74, 0.79, 0.88))
        f = b.misch(b.rampe(b.r('MULTIPLY', oben, b.rampe(fein, (0.5, 1.0), (0.85, 0.0))), (0.2, 0.0), (0.5, 0.8)), f, (0.60, 0.65, 0.74))
    if ZUSTAND['bild']:
        p = b.n['Principled BSDF']
        b.l.new(f, p.inputs['Base Color'])
        p.inputs['Roughness'].default_value = 0.5
        b.l.new(b.k('ShaderNodeBump', {'Strength': 0.12, 'Distance': 0.1, 'Height': b.rausch(pos, 3.0, 7, 0.65)}).outputs[0], p.inputs['Normal'])
    else:
        e = b.k('ShaderNodeEmission', {'Color': f, 'Strength': 1.0})
        b.l.new(e.outputs[0], b.n['Material Output'].inputs['Surface'])
    MATERIAL[art] = b.m
    return b.m


def leuchtstoff(name='licht', farbe=(0.31, 0.045, 1.0), staerke=1.15):
    if name not in MATERIAL:
        b = Baum(name)
        e = b.k('ShaderNodeEmission', {'Color': (*farbe, 1), 'Strength': staerke})
        b.l.new(e.outputs[0], b.n['Material Output'].inputs['Surface'])
        MATERIAL[name] = b.m
    return MATERIAL[name]


# ---- Formen ------------------------------------------------------------------------------------------------------
def teil(bm, art, schicht='rumpf', fase=0.0, knochen='ROOTTRANSFORM', winkel=32, segmente=1):
    """Fertiges Netz in die Szene; fase bricht die harten Kanten."""
    if art in ('team', 'plasma'):
        schicht = art
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if fase:
        k = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(winkel)]
        if k:
            bmesh.ops.bevel(bm, geom=k, offset=fase, segments=segmente, profile=0.6, affect='EDGES', clamp_overlap=True)
    me = bpy.data.meshes.new(art)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(art, me)
    sc.collection.objects.link(o)
    me.materials.append(leuchtstoff() if schicht in LEUCHTET else stoff(art))
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(ZUSTAND.get('scharf', 38)))
    TEILE.append((o, knochen, schicht))
    return o


def lage(ort=(0, 0, 0), dreh=0.0, neig=0.0):
    """Verschieben, um die Hochachse drehen, vorher um y neigen (Grad)."""
    return Matrix.Translation(ort) @ Matrix.Rotation(math.radians(dreh), 4, 'Z') @ Matrix.Rotation(math.radians(neig), 4, 'Y')


def quader(m, g, art, fase=0.15, wo=None, **k):
    """m = Mitte, g = Kantenlaengen; wo = zusaetzliche Lage."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=(wo or Matrix()) @ Matrix.Translation(m) @ Matrix.Diagonal((*g, 1)))
    return teil(bm, art, fase=fase, **k)


def drehteil(kurve, art, wo=None, seiten=32, a0=0.0, a1=360.0, fase=0.0, zu=True, **k):
    """Drehkoerper um z: kurve = [(Radius, Hoehe)]; a0/a1 schneiden ein Stueck heraus (geschlossen, wenn die Kurve es ist)."""
    voll = a1 - a0 >= 359.9
    n = seiten if voll else seiten + 1
    bm = bmesh.new()
    r = [[bm.verts.new((max(rr, 1e-3) * math.cos(q), max(rr, 1e-3) * math.sin(q), z)) for rr, z in kurve] for q in (math.radians(a0 + (a1 - a0) * i / seiten) for i in range(n))]
    for i in range(seiten):
        a, b = r[i], r[(i + 1) % n]
        for j in range(len(kurve) - 1):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    if not voll:
        bm.faces.new(r[0])
        bm.faces.new(r[-1])
    elif zu and kurve[0] != kurve[-1]:
        for j in (0, -1):
            if kurve[j][0] > 0.01:
                bm.faces.new([q[j] for q in r])
    if wo:
        bm.transform(wo)
    return teil(bm, art, fase=fase, **k)


def keil(r0, r1, z0, z1, a0, a1, art, seiten=6, **k):
    """Stueck eines Rings mit rechteckigem Querschnitt."""
    return drehteil([(r0, z0), (r1, z0), (r1, z1), (r0, z1), (r0, z0)], art, seiten=seiten, a0=a0, a1=a1, **k)


def reifen(r, d, art, wo=None, seiten=36, rund=8, **k):
    bm = bmesh.new()
    n = [[bm.verts.new(((r + d * math.cos(p)) * math.cos(q), (r + d * math.cos(p)) * math.sin(q), d * math.sin(p))) for p in (math.tau * j / rund for j in range(rund))] for q in (math.tau * i / seiten for i in range(seiten))]
    for i in range(seiten):
        for j in range(rund):
            a, b = n[i], n[(i + 1) % seiten]
            bm.faces.new((a[j], b[j], b[(j + 1) % rund], a[(j + 1) % rund]))
    if wo:
        bm.transform(wo)
    return teil(bm, art, **k)


def walze(a, b, r, art, r2=None, seiten=12, **k):
    a, b = Vector(a), Vector(b)
    bm = bmesh.new()
    m = Matrix.Translation((a + b) / 2) @ (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seiten, radius1=r, radius2=r if r2 is None else r2, depth=(b - a).length, matrix=m)
    return teil(bm, art, **k)


def schlauch(punkte, r, art, seiten=8, unterteilt=5, **k):
    """Rohr oder Kabel weich durch die Punkte."""
    P = [Vector(p) for p in punkte]
    Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    bahn = []
    for i in range(1, len(Q) - 2):
        for t in (j / unterteilt for j in range(unterteilt)):
            a, b, c, d = Q[i - 1:i + 3]
            bahn.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    bahn.append(P[-1])
    return zug([(p, r, r) for p in bahn], art, seiten=seiten, **k)


def zug(bahn, art, seiten=12, eck=1.0, quer=None, fase=0.0, wo=None, **k):
    """Querschnitt entlang einer Bahn: [(Ort, halbe Breite, halbe Dicke)]; eck < 1 macht ihn kastig; quer = feste Breitenrichtung."""
    bm = bmesh.new()
    ringe = []
    alt = None
    for i, (p, br, di) in enumerate(bahn):
        t = (Vector(bahn[min(i + 1, len(bahn) - 1)][0]) - Vector(bahn[max(i - 1, 0)][0])).normalized()
        u = Vector(quer) if quer else (alt - t * alt.dot(t) if alt else t.orthogonal())
        u.normalize()
        alt = u
        v = t.cross(u)
        f = lambda x: math.copysign(abs(x) ** eck, x)
        ringe.append([bm.verts.new(Vector(p) + u * br * f(math.cos(q)) + v * di * f(math.sin(q))) for q in (math.tau * (j + 0.5) / seiten for j in range(seiten))])
    for a, b in zip(ringe, ringe[1:]):
        for j in range(seiten):
            bm.faces.new((a[j], a[(j + 1) % seiten], b[(j + 1) % seiten], b[j]))
    bm.faces.new(ringe[0])
    bm.faces.new(ringe[-1])
    if wo:
        bm.transform(wo)
    return teil(bm, art, fase=fase, **k)


def kugel(m, r, art, u=24, v=14, wo=None, **k):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r, matrix=(wo or Matrix()) @ Matrix.Translation(m))
    return teil(bm, art, **k)


def bolzen(orte, r, art='stahl', h=0.25, wo=None):
    """Schraubenkoepfe, alle in einem Netz."""
    bm = bmesh.new()
    for p in orte:
        bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=r, radius2=r * 0.8, depth=h, matrix=(wo or Matrix()) @ Matrix.Translation(p))
    return teil(bm, art, 'klein')


def platten(x0, x1, y0, y1, z, nx, ny, art, dicke=0.3, luecke=0.35, frei=lambda x, y: False, **k):
    """Boden aus einzelnen Platten mit echten Fugen; frei(x, y) laesst Platten weg. art darf eine Funktion (i, j) sein."""
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + (i + 0.5) * dx, y0 + (j + 0.5) * dy
            if not frei(x, y):
                quader((x, y, z), (dx - luecke, dy - luecke, dicke), art(i, j) if callable(art) else art, 0.08, **k)


def truemmer(gebiet, zahl, z, seed=3, gross=1.9, wo=None):
    """Brocken in gebiet = (x0, x1, y0, y1)."""
    r = random.Random(seed)
    for _ in range(zahl):
        s = r.uniform(0.5, gross)
        m = (wo or Matrix()) @ Matrix.Translation((r.uniform(*gebiet[:2]), r.uniform(*gebiet[2:]), z + s * 0.2)) @ Matrix.Rotation(r.uniform(0, 6), 4, 'Z') @ Matrix.Rotation(r.uniform(-0.6, 0.6), 4, 'X')
        quader((0, 0, 0), (s * 1.5, s, s * 0.35), r.choice(('weiss', 'graphit', 'hell', 'stahl', 'beton')), 0.05, wo=m, schicht='klein')


def knochen(name, ort, eltern='ROOTTRANSFORM', dreh=0):
    """dreh (Grad um z) nur fuer Marken ohne Teile und ohne Kinder, etwa Parkplaetze: Die Netze werden nicht mitgedreht."""
    KNOCHEN[name] = (eltern, Vector(ort))
    if dreh:
        assert not any(kn == name for _, kn, _ in TEILE)
        DREHUNG[name] = (0, 0, math.sin(math.radians(dreh) / 2), math.cos(math.radians(dreh) / 2))


# ---- Backen und Schreiben ----------------------------------------------------------------------------------------
def _verbinde(teile, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in teile:
        o.select_set(True)
    bpy.context.view_layer.objects.active = teile[0]
    if len(teile) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = name
    return o


def _cycles(proben):
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = proben
    sc.cycles.use_denoising = False
    p = bpy.context.preferences.addons['cycles'].preferences
    try:
        p.compute_device_type = 'HIP'
        p.get_devices()
        for d in p.devices:
            d.use = d.type == 'HIP'
        sc.cycles.device = 'GPU'
    except Exception:
        sc.cycles.device = 'CPU'
    if os.environ.get('ZH_NUR_CPU'):                          # Grafikkarte frei lassen, solange gespielt wird
        sc.cycles.device = 'CPU'
    sc.view_settings.view_transform = 'Standard'


def _pixel(bild):
    import numpy as np
    a = np.empty(bild.size[0] * bild.size[1] * 4, np.float32)
    bild.pixels.foreach_get(a)
    return a.reshape(bild.size[1], bild.size[0], 4)


def _unten_klein(o, faktor=0.22):
    """UV-Inseln, die nach unten zeigen, sieht im Spiel niemand: Sie bekommen kaum Platz in der Textur."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    uv = bm.loops.layers.uv.active
    offen = set(bm.faces)
    N = o.matrix_world.to_3x3()
    while offen:
        f = offen.pop()
        insel, rand = [f], [f]
        while rand:
            f = rand.pop()
            for l in f.loops:
                for m in l.edge.link_loops:
                    if m.face in offen and (m[uv].uv - l.link_loop_next[uv].uv).length < 1e-6 and (m.link_loop_next[uv].uv - l[uv].uv).length < 1e-6:
                        offen.discard(m.face)
                        insel.append(m.face)
                        rand.append(m.face)
        flaeche = sum(q.calc_area() for q in insel) or 1
        if sum((N @ q.normal).z * q.calc_area() for q in insel) / flaeche < -0.6:
            L = [l for q in insel for l in q.loops]
            c = sum((l[uv].uv for l in L), Vector((0, 0))) / len(L)
            for l in L:
                l[uv].uv = c + (l[uv].uv - c) * faktor
    bm.to_mesh(o.data)
    bm.free()


def backe(gruppen, groesse, datei, proben=24, rand=6, feines=()):
    """gruppen: Liste von Objekten, die sich eine Textur teilen. Legt die UVs an und schreibt das Bild als PNG.
    feines: Feinzeichnung (feinheit.py), die auf die grossen Flaechen (Netze rumpf*, team*) gebacken wird."""
    bpy.ops.object.select_all(action='DESELECT')
    for o in gruppen:
        o.select_set(True)
        while o.data.uv_layers:
            o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name='UV')
    bpy.context.view_layer.objects.active = gruppen[0]
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(ZUSTAND.get('inseln', 58)), island_margin=0.0, area_weight=0.0)
    bpy.ops.uv.average_islands_scale()
    if feines:                                                # sehr viele Inseln: der schnelle Packer mit festem Abstand
        bpy.ops.object.mode_set(mode='OBJECT')
        for o in gruppen:
            _unten_klein(o)
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.uv.pack_islands(rotate=True, margin_method='ADD', margin=0.6 / groesse, shape_method='AABB')
    else:
        bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=1.5 / groesse)
    bpy.ops.object.mode_set(mode='OBJECT')
    bild = bpy.data.images.new('Ziel', groesse, groesse, alpha=True)
    bild.generated_color = (0, 0, 0, 0)
    for o in gruppen:
        for s in o.material_slots:
            n = s.material.node_tree.nodes
            z = n.get('Ziel') or n.new('ShaderNodeTexImage')
            z.name, z.image = 'Ziel', bild
            n.active = z
    _cycles(proben)
    if not feines:
        bpy.ops.object.bake(type='EMIT', margin=rand, margin_type='EXTEND')
        bild.filepath_raw, bild.file_format = datei, 'PNG'
        bild.save()
        return
    import numpy as np
    # Erst alles fuer sich, dann die grossen Flaechen mit der Feinzeichnung. Zu einem Netz verbunden, denn ohne Rand ueberschreibt
    # Blender beim Backen mehrerer Objekte jedes mit dem naechsten.
    for o in gruppen:
        o.select_set(True)
    bpy.context.view_layer.objects.active = gruppen[0]
    bpy.ops.object.duplicate()
    if len(gruppen) > 1:
        bpy.ops.object.join()
    eins = bpy.context.view_layer.objects.active
    for o in gruppen:
        o.hide_render = True
    bpy.ops.object.bake(type='EMIT', margin=0, use_clear=False)
    bpy.data.objects.remove(eins)
    for o in gruppen:
        o.hide_render = False
    alles = _pixel(bild)
    gross = [o for o in gruppen if o.name.startswith(('rumpf', 'team'))]
    if gross:
        if ZUSTAND.get('fein_eins') and len(feines) > 1:       # Blender prueft sonst jeden Bildpunkt gegen jedes Feinteil einzeln (Minuten statt Sekunden)
            feines = [_verbinde(list(feines), 'fein_eins')]
        bpy.ops.object.select_all(action='DESELECT')
        for o in gross:
            o.select_set(True)
        bpy.context.view_layer.objects.active = gross[0]
        bpy.ops.object.duplicate()
        if len(gross) > 1:
            bpy.ops.object.join()
        ziel = bpy.context.view_layer.objects.active
        ziel.data.materials.clear()                           # eigenes Material, sonst waere das Ziel zugleich Quelle
        m = bpy.data.materials.new('Empfang')
        m.use_nodes = True
        zweit = bpy.data.images.new('Zweit', groesse, groesse, alpha=True)
        zweit.generated_color = (0, 0, 0, 0)
        z = m.node_tree.nodes.new('ShaderNodeTexImage')
        z.image = zweit
        m.node_tree.nodes.active = z
        ziel.data.materials.append(m)
        for a in ('camera', 'diffuse', 'glossy', 'transmission', 'volume_scatter', 'shadow'):
            setattr(ziel, 'visible_' + a, False)
        for o in (*gross, *feines):
            o.select_set(True)
        bpy.context.view_layer.objects.active = ziel
        bpy.ops.object.bake(type='EMIT', margin=0, use_clear=False, use_selected_to_active=True, cage_extrusion=0.55, max_ray_distance=1.3)
        q = _pixel(zweit)
        treffer = q[..., 3] > 0.5
        alles[treffer] = q[treffer]
        bpy.data.objects.remove(ziel)
    voll = alles[..., 3] > 0.5                                # Raender auffuellen, damit die Verkleinerungen nicht ausbluten
    for _ in range(rand):
        for achse, weg in ((0, 1), (0, -1), (1, 1), (1, -1)):
            v, n = np.roll(voll, weg, achse), np.roll(alles, weg, achse)
            neu_ = v & ~voll
            alles[neu_] = n[neu_]
            voll |= neu_
    alles[..., 3] = 1
    bild.pixels.foreach_set(alles.ravel())
    bild.filepath_raw, bild.file_format = datei, 'PNG'
    bild.save()


def eckdaten(o, ort, dreh=None):
    """Ecken nach (Ort, Normale, UV) zusammengefasst -> Listen fuer w3dlib.mesh. v zaehlt wie in Blender von unten; das Spiel dreht selbst um.
    dreh: Quaternion (x, y, z, w) des Knochens; die Ecken werden zurueckgedreht, damit das Teil im Spiel so steht wie hier."""
    me = o.data
    me.calc_loop_triangles()
    uv = me.uv_layers[0].data if me.uv_layers else None
    Z = Quaternion((dreh[3], *dreh[:3])).to_matrix().transposed() if dreh else Matrix.Identity(3)
    M, N = o.matrix_world, Z @ o.matrix_world.to_3x3()
    norm = me.corner_normals
    idx, P, No, U, T = {}, [], [], [], []
    for t in me.loop_triangles:
        d = []
        for l in t.loops:
            p = Z @ (M @ me.vertices[me.loops[l].vertex_index].co - ort)
            n = (N @ norm[l].vector).normalized()
            q = (uv[l].uv[0], uv[l].uv[1]) if uv else (0.0, 0.0)
            s = (tuple(round(c, 3) for c in p), tuple(round(c, 2) for c in n), tuple(round(c, 5) for c in q))
            if s not in idx:
                idx[s] = len(P)
                P.append(tuple(p)), No.append(tuple(n)), U.append(q)
            d.append(idx[s])
        if len(set(d)) == 3:
            T.append(tuple(d))
    return P, No, U, T


def aufgeteilt(P, No, U, T, grenze=8000):
    """Zerlegt grosse Netze. Hat ein Netz mehr als 16384 Ecken, wirft im Spiel das ganze Modell keinen Schatten
    (W3DVolumetricShadow). Mehr als 21845 Dreiecke lassen das Spiel abstuerzen: Der Indexpuffer zaehlt mit 16 Bit (meshrenderer.cpp)."""
    # Dreiecke nach ihrer Lage ordnen, damit benachbarte zusammen bleiben und kaum Ecken doppelt sind
    T = sorted(T, key=lambda t: (round(math.atan2(sum(P[i][1] for i in t), sum(P[i][0] for i in t)), 1), t))
    stueck, neu_ = ([], [], [], []), {}
    for t in T:
        if len(neu_) > grenze - 3 or len(stueck[3]) >= 20000:
            yield stueck
            stueck, neu_ = ([], [], [], []), {}
        d = []
        for i in t:
            if i not in neu_:
                neu_[i] = len(stueck[0])
                stueck[0].append(P[i]), stueck[1].append(No[i]), stueck[2].append(U[i])
            d.append(neu_[i])
        stueck[3].append(tuple(d))
    yield stueck


def schreibe(name, ordner, tex, texteam, groesse=2048, proben=24, animation=None, licht=LILA, plasmatex='JGMPlasma', mass=1.0, teamgroesse=512, haut=None, backhaltung=None):
    """Alles zusammen: verbinden, backen, W3D nach ordner. Rueckgabe: Zahl der Dreiecke.

    Die Schichten zusatz/zusatzlicht werden eigene Netze (ZUSATZ01A, ZUSATZLICHT01A), die das Spiel erst nach
    einem Ausbau zeigt. Sie brauchen einen eigenen Knochen: Das Spiel blendet alles mit aus, was am selben Knochen haengt.
    mass verkleinert beim Schreiben: Fahrzeuge sind dreimal so gross gebaut, damit Kanten, Rost und Fugen dieselbe Feinheit haben.
    backhaltung: so steht das Modell, waehrend die Textur gebacken wird. Zusammengeklapptes waere sonst nach dem Aufklappen schwarz.
    haut (Infanterie, soldat.py): dict(geruest=Name, nr={Knochen: Nummer}, ruhe={Knochen: Matrix in Spieleinheiten}, dazu=[(Knochen, Netzname)]).
    Dann wird jede Schicht ein einziges biegsames Netz auf einem fremden Skelett; nur 'blitz' bleibt starr an seinem Knochen."""
    ort = {'ROOTTRANSFORM': Vector((0, 0, 0))}
    piv, nr = [('ROOTTRANSFORM', -1, (0, 0, 0), (0, 0, 0, 1))], {'ROOTTRANSFORM': 0}
    for k, (e, o) in KNOCHEN.items():
        nr[k] = len(piv)
        ort[k] = o
        piv.append((k, nr[e], tuple((o - ort[e]) * mass), DREHUNG.get(k, (0, 0, 0, 1))))
    if haut:
        nr = haut['nr']
        ort = {q: Vector((0, 0, 0)) for q in nr}
    if ZUSTAND.get('fahrzeug'):
        import feinheit
        feinheit.zeichne()
    fein, feinteam = ([o for o, _, s in TEILE if s == n] for n in ('fein', 'feinteam'))
    netze = []
    for schicht in ('rumpf', 'klein', 'detail', 'zusatz', 'team', 'plasma', 'licht', 'zusatzlicht', 'ladung', *EIGENE_UV):
        for k in nr:
            l = [o for o, kn, s in TEILE if kn == k and s == schicht]
            if l:
                netze.append((_verbinde(l, f'{schicht}{nr[k]}'), k, schicht))
    if backhaltung:                              # Schatten fuer eine andere Haltung malen: {Knochen: Matrix}
        ruhe = [(o, o.matrix_world.copy(), kn) for o, kn, _ in (*netze, *((o, kn, s) for o, kn, s in TEILE if s in ('fein', 'feinteam'))) if kn in backhaltung]
        for o, m, kn in ruhe:
            o.matrix_world = backhaltung[kn] @ m
        bpy.context.view_layer.update()
    haupt = [o for o, _, s in netze if s in ('rumpf', 'klein', 'detail', 'zusatz')]
    if haupt:
        backe(haupt, groesse, os.path.join(ordner, tex + '.png'), proben, feines=fein)
    team = [o for o, _, s in netze if s == 'team']
    if team:
        backe(team, teamgroesse, os.path.join(ordner, texteam + '.png'), proben, feines=feinteam)
    plasma = [o for o, _, s in netze if s == 'plasma']
    if plasma:
        backe(plasma, 512, os.path.join(ordner, plasmatex + '.png'), 4)
    if backhaltung:
        for o, m, _ in ruhe:
            o.matrix_world = m
        bpy.context.view_layer.update()
    if haut:
        return _schreibe_haut(name, ordner, tex, texteam, netze, licht, mass, haut)
    M, H, summe, zahl = [], [], 0, dict(team=0)
    for o, k, schicht in netze:
        for nummer, (P, No, U, T) in enumerate(aufgeteilt(*eckdaten(o, ort[k], DREHUNG.get(k)), 60000 if schicht == 'detail' else 8000)):
            summe += len(T)
            P = [tuple(c * mass for c in p) for p in P] if mass != 1 else P
            if schicht in (*EIGENE_UV, 'ladung'):   # heissen wie ihr Knochen: TREADSL01, TURRETFX01, LADUNG01 (Licht, das das Spiel ein- und ausblendet)
                nm = k
            elif schicht == 'team':
                zahl['team'] += 1
                nm = f'HOUSECOLOR{zahl["team"]:02d}'
            else:
                nm = f'{schicht.upper()}{nr[k]:02d}{"ABCDEFGHIJKLMNOPQRSTUVWXYZ"[nummer]}'
            if schicht in LEUCHTET:
                v = gluehen(licht)
                M.append(w.mesh(name, nm, P, No, U, T, v, shader=w.SHADER_ADDITIVE if o.get('durchscheinend') else w.SHADER_OPAQUE))
            elif schicht == 'kette':
                v = w.vertex_material('kette', attrs=0x00040000)          # verschiebbare Textur, W3DTankDraw laesst sie laufen
                v.children.append(w.Chunk(w.VERTEX_MAPPER_ARGS0, b'UPerSec=0.0\r\n\0'))
                M.append(w.mesh(name, nm, P, No, U, T, v, texture='JGMKette.tga'))
            elif schicht == 'blitz':
                v = gluehen()
                M.append(w.mesh(name, nm, P, No, U, T, v, shader=w.SHADER_ADDITIVE, texture='JGMBlitz.tga', attrs=w.MESH_FLAG_TWO_SIDED))
            elif schicht == 'glut':                      # bleibt bei jedem Spieler gluehend orange
                v = w.vertex_material('glut', diffuse=(0, 0, 0), ambient=(0, 0, 0), emissive=(255, 255, 255))
                M.append(w.mesh(name, nm, P, No, U, T, v, shader=w.SHADER_ADDITIVE, texture='JGMGlut.tga'))
            elif schicht == 'plasma':
                v = gluehen()
                M.append(w.mesh(name, nm, P, No, U, T, v, texture=plasmatex + '.tga'))
            else:
                v = w.vertex_material('lack')
                M.append(w.mesh(name, nm, P, No, U, T, v, texture=(texteam if schicht == 'team' else tex) + '.tga'))
            H.append((nr[k], f'{name}.{nm}'))
    st = [w.hierarchy(name, piv)] + M + [w.hlod(name, name, H)]
    if animation:
        bilder, kanaele, *mehr = animation
        def bewegung(n, b, kan):
            return w.animation(n, name, b, 30, [(nr[k], art, werte if art == w.ANIM_CHANNEL_Q else [x * mass for x in werte]) for k, art, werte in kan])
        st.append(bewegung(name, bilder, kanaele))
        for endung, b, kan in mehr:              # weitere Bewegungen desselben Geruests, je eine eigene Datei
            open(os.path.join(ordner, name + endung + '.W3D'), 'wb').write(w.write([bewegung(name + endung, b, kan)]))
    open(os.path.join(ordner, name + '.W3D'), 'wb').write(w.write(st))
    print(f'{name}: {summe} Dreiecke, {len(M)} Netze, {len(piv)} Knochen', flush=True)
    return summe


def _schreibe_haut(name, ordner, tex, texteam, netze, licht, mass, haut):
    M, H, summe, ecken = [], [], 0, 0
    nr = haut['nr']
    fest = {q: np.linalg.inv(m) for q, m in haut['ruhe'].items()}
    gruppen = (('KOERPER', ('rumpf', 'klein', 'detail'), w.vertex_material('stoff'), tex + '.tga'), ('HOUSECOLOR01', ('team',), w.vertex_material('farbe'), texteam + '.tga'),
               ('LICHT01', ('licht',), gluehen(licht), None))
    def im_knochen(o, k):
        P, No, U, T = eckdaten(o, Vector((0, 0, 0)))
        I = fest[k]
        return (np.array(P) * mass) @ I[:3, :3].T + I[:3, 3], np.array(No) @ I[:3, :3].T, U, T
    for nm, schichten, v, bild in gruppen:
        P, No, U, T, B = [], [], [], [], []
        for o, k, schicht in netze:
            if schicht in schichten:
                p, n, u, t = im_knochen(o, k)
                T += [tuple(i + len(P) for i in q) for q in t]
                P += [tuple(q) for q in p]
                No += [tuple(q) for q in n]
                U += u
                B += [nr[k]] * len(p)
        if P:
            assert len(P) < 16000 and len(T) < 20000, (nm, len(P), len(T))
            M.append(w.mesh(name, nm, P, No, U, T, v, texture=bild, bones=B))
            H.append((0, f'{name}.{nm}'))
            summe, ecken = summe + len(T), ecken + len(P)
    for o, k, schicht in netze:
        if schicht == 'blitz':
            p, n, u, t = im_knochen(o, k)
            v = gluehen()
            M.append(w.mesh(name, haut['blitz'], [tuple(q) for q in p], [tuple(q) for q in n], u, t, v, shader=w.SHADER_ADDITIVE, texture='JGMBlitz.tga', attrs=w.MESH_FLAG_TWO_SIDED))
            H.append((nr[k], f'{name}.{haut["blitz"]}'))
    H += list(haut.get('dazu', []))                              # (Knochennummer, Netz aus einer Spieldatei)
    # Kasten zum Anklicken, wie ihn die Originale haben
    H.append((haut['becken'], f'{name}.PICKBOX'))
    kasten = w.Chunk(w.BOX, struct.pack('<2I', 0x10000, 1) + w.name_field(f'{name}.PICKBOX', 32) + b'\x08\x08\x88\0' + struct.pack('<6f', 0, 0, 0, 5, 6.8, 9.2))
    with open(os.path.join(ordner, name + '.W3D'), 'wb') as f:
        f.write(w.write(M + [kasten, w.hlod(name, haut['geruest'], H)]))
    print(f'{name}: {summe} Dreiecke, {ecken} Ecken, {len(M)} Netze auf {haut["geruest"]}', flush=True)
    return summe


def schau(datei, tex, texteam, ordner, abstand=120, winkel=38, neig=42, hoehe=12, breite=1200, proben=48, teamfarbe=(0.05, 0.22, 0.75), licht=LILA, boden=(0.17, 0.145, 0.085), faerben=True):
    """Probebild nach dem Backen, mit der gebackenen Textur im Sonnenlicht wie im Spiel."""
    def mat(name, png=None, farbe=None, leucht=None):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        p = m.node_tree.nodes['Principled BSDF']
        p.inputs['Roughness'].default_value = 0.7
        if png:
            t = m.node_tree.nodes.new('ShaderNodeTexImage')
            t.image = bpy.data.images.load(os.path.join(ordner, png + '.png'))
            aus = t.outputs[0]
            if farbe:
                q = m.node_tree.nodes.new('ShaderNodeMix')
                q.data_type, q.blend_type = 'RGBA', 'MULTIPLY'
                q.inputs[0].default_value, q.inputs[7].default_value = 1, (*(c * 1.6 for c in farbe), 1)
                m.node_tree.links.new(aus, q.inputs[6])
                aus = q.outputs[2]
            m.node_tree.links.new(aus, p.inputs['Base Color'])
        if leucht:
            p.inputs['Base Color'].default_value = (0, 0, 0, 1)
            p.inputs['Emission Color'].default_value = (*((c / 255) ** 2.2 for c in leucht), 1)
            p.inputs['Emission Strength'].default_value = 1.6
        if name == 'boden':
            p.inputs['Base Color'].default_value = (*boden, 1)
        return m
    A, B, C, D = mat('a', tex) if faerben else None, mat('b', texteam, teamfarbe) if texteam else None, mat('c', leucht=licht), mat('boden')
    for o in sc.objects:
        if o.type == 'MESH' and faerben:
            if o.name.startswith('plasma'):
                continue
            if o.name.startswith(('blitz', 'glut', 'fein', 'schrift', 'ladung')):
                o.hide_render = True
                continue
            if o.name.startswith('kette'):
                o.material_slots[0].material = mat('kette', 'JGMKette')
                continue
            x = B if o.name.startswith('team') else C if o.name.startswith(LEUCHTET) else A
            for s in o.material_slots:
                s.material = x
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=400)
    me = bpy.data.meshes.new('boden')
    bm.to_mesh(me)
    o = bpy.data.objects.new('boden', me)
    me.materials.append(D)
    sc.collection.objects.link(o)
    s = bpy.data.objects.new('Sonne', bpy.data.lights.new('Sonne', 'SUN'))
    s.data.energy, s.data.angle = 3.6, 0.02
    s.rotation_euler = (math.radians(42), 0, math.radians(200))
    sc.collection.objects.link(s)
    sc.world = bpy.data.worlds.new('W')
    sc.world.use_nodes = True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.62, 0.75, 1)
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.65
    k = bpy.data.objects.new('K', bpy.data.cameras.new('K'))
    q, e = math.radians(winkel), math.radians(neig)
    ziel = Vector((0, 0, hoehe))
    k.location = ziel + abstand * Vector((math.cos(q) * math.cos(e), math.sin(q) * math.cos(e), math.sin(e)))
    k.rotation_euler = (ziel - k.location).to_track_quat('-Z', 'Y').to_euler()
    k.data.lens, k.data.clip_end = 60, 3000
    sc.collection.objects.link(k)
    sc.camera = k
    _cycles(proben)
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = breite, breite * 3 // 4
    if datei:
        sc.render.filepath = datei
        bpy.ops.render.render(write_still=True)


def knopfbild(datei, tex, texteam, ordner, abstand=108, winkel=32, neig=8.5, hoehe=16.5, breite=1280, proben=160, brennweite=60, teamfarbe=(0.05, 0.22, 0.75), saat=3):
    """Bild fuer den Bauknopf im Stil der Originale: das Ding gross im Wuestensand, niedrige Kamera, blasser Himmel. 5:4 wie im Spiel."""
    schau(None, tex, texteam, ordner, abstand, winkel, neig, hoehe, breite, proben, teamfarbe)
    for n in ('boden', 'Sonne', 'K'):
        bpy.data.objects.remove(bpy.data.objects[n])
    wueste(datei, abstand, winkel, neig, hoehe, breite, proben, brennweite, saat)


def wueste(datei, abstand=60, winkel=32, neig=9, hoehe=5, breite=1280, proben=160, brennweite=60, saat=3, ziel=(0, 0), frei=30, sonne_seit=38, himmel=((0.86, 0.80, 0.68), (0.30, 0.46, 0.72)), schaerfe=None):
    """Wueste, Himmel, Sonne und Kamera um die fertigen Teile herum, dann rendern. frei = Umkreis ohne Steine."""
    r = random.Random(saat)
    # Sandboden mit Wellen und Steinen
    b = Baum('sand')
    pos = b.k('ShaderNodeNewGeometry').outputs['Position']
    f = b.misch(b.rampe(b.rausch(pos, 0.035, 8, 0.6), (0.36, 0.0), (0.64, 1.0)), (0.36, 0.245, 0.135), (0.58, 0.43, 0.26))
    f = b.misch(b.rampe(b.rausch(pos, 0.9, 8, 0.7), (0.50, 0.0), (0.72, 0.55)), f, (0.22, 0.145, 0.08))
    p = b.n['Principled BSDF']
    b.l.new(f, p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.95
    b.l.new(b.k('ShaderNodeBump', {'Strength': 0.75, 'Distance': 1.0, 'Height': b.r('ADD', b.rausch(pos, 0.12, 8, 0.6), b.r('MULTIPLY', b.rausch(pos, 1.3, 8, 0.7), 0.35))}).outputs[0], p.inputs['Normal'])
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=2400)
    me = bpy.data.meshes.new('boden')
    bm.to_mesh(me)
    boden = bpy.data.objects.new('boden', me)
    me.materials.append(b.m)
    sc.collection.objects.link(boden)
    bm = bmesh.new()
    for i in range(150):
        a, d = r.uniform(0, math.tau), r.uniform(frei, frei * 4)
        s = r.uniform(0.25, 1.1) * (2.2 if i % 17 == 0 else 1)
        q = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=s, matrix=Matrix.Translation((d * math.cos(a), d * math.sin(a), s * 0.15)) @ Matrix.Rotation(r.uniform(0, 6), 4, 'Z') @ Matrix.Diagonal((r.uniform(0.7, 1.5), r.uniform(0.7, 1.3), r.uniform(0.5, 0.9), 1)))
        for v in q['verts']:
            v.co += Vector([r.uniform(-0.13, 0.13) * s for _ in range(3)])
    # ferne Duenen: ein Streifen Gelaende mit sanften Huegeln
    wellen = [(r.uniform(0.002, 0.012), r.uniform(0, math.tau), r.uniform(0.4, 1)) for _ in range(9)]
    reihen = []
    for d in range(420, 1500, 40):
        zeile = []
        for w_ in range(-40, 41):
            a = math.radians(winkel + 180 + w_)
            x, y = d * math.cos(a), d * math.sin(a)
            h = sum(g * math.sin(x * f * math.cos(q) + y * f * math.sin(q) + q) for f, q, g in wellen) / 3
            zeile.append(bm.verts.new((x, y, -1 + (d - 420) / 1080 * 95 * max(0, 0.75 + h))))
        reihen.append(zeile)
    for a, b_ in zip(reihen, reihen[1:]):
        for q in range(len(a) - 1):
            bm.faces.new((a[q], a[q + 1], b_[q + 1], b_[q])).smooth = True
    me = bpy.data.meshes.new('steine')
    bm.to_mesh(me)
    o = bpy.data.objects.new('steine', me)
    me.materials.append(b.m)
    sc.collection.objects.link(o)
    # Dunst: Himmel unten hell, oben blau
    sc.world = bpy.data.worlds.new('Himmel')
    sc.world.use_nodes = True
    n, l = sc.world.node_tree.nodes, sc.world.node_tree.links
    t, x, q = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeValToRGB')
    l.new(t.outputs['Generated'], x.inputs[0])
    l.new(x.outputs['Z'], q.inputs[0])
    q.color_ramp.elements[0].position, q.color_ramp.elements[0].color = 0.0, (*himmel[0], 1)
    q.color_ramp.elements[1].position, q.color_ramp.elements[1].color = 0.42, (*himmel[1], 1)
    l.new(q.outputs[0], n['Background'].inputs[0])
    n['Background'].inputs[1].default_value = 0.85
    sonne = bpy.data.objects.new('Sonne', bpy.data.lights.new('Sonne', 'SUN'))
    sc.collection.objects.link(sonne)
    sonne.data.energy, sonne.data.color, sonne.data.angle = 4.4, (1.0, 0.91, 0.78), 0.02
    sonne.rotation_euler = (math.radians(52), 0, math.radians(winkel + sonne_seit))
    kam = bpy.data.objects.new('K', bpy.data.cameras.new('K'))
    q, e = math.radians(winkel), math.radians(neig)
    z = Vector((*ziel, hoehe))
    kam.location = z + abstand * Vector((math.cos(q) * math.cos(e), math.sin(q) * math.cos(e), math.sin(e)))
    kam.rotation_euler = (z - kam.location).to_track_quat('-Z', 'Y').to_euler()
    kam.data.lens, kam.data.clip_end = brennweite, 6000
    if schaerfe:
        kam.data.dof.use_dof, kam.data.dof.focus_distance, kam.data.dof.aperture_fstop = True, abstand, schaerfe
    sc.collection.objects.link(kam)
    sc.camera = kam
    _cycles(proben)
    sc.cycles.use_denoising = True
    sc.cycles.transparent_max_bounces = 32
    sc.view_settings.look = 'None'
    sc.render.resolution_x, sc.render.resolution_y = breite, breite * 4 // 5
    sc.render.filepath = datei
    bpy.ops.render.render(write_still=True)


def haupt(kurz, baue, animation=None, sicht=None, **mehr):
    """Gemeinsamer Aufruf der Modelldateien: -- <Ordner> <Zustand> <Schnee> [groesse] [proben] [schaubild.png]"""
    arg = sys.argv[sys.argv.index('--') + 1:]
    ordner, schaden, schnee = arg[0], int(arg[1]), int(arg[2])
    os.makedirs(ordner, exist_ok=True)
    baue(schaden, schnee)
    if 'backhaltung' in mehr:
        mehr['backhaltung'] = mehr['backhaltung']()
    n = kurz + ('', 'D', 'E')[schaden] + 'S' * schnee
    schreibe(n, ordner, n, n + 'g', int(arg[3]) if len(arg) > 3 else 2048, int(arg[4]) if len(arg) > 4 else 24, animation() if animation and schaden < 2 else None, plasmatex=kurz + 'p', **mehr)
    if len(arg) > 5:
        schau(arg[5], n, n + 'g' if os.path.exists(os.path.join(ordner, n + 'g.png')) else None, ordner, **(sicht or {}))
