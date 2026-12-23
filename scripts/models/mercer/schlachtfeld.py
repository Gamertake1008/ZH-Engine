"""Gemeinsame Buehne der Knopfbilder: Material, Panzer, Boden, Truemmer, Rauch und Himmel aus schild_icon.py (vom Nutzer als Vorlage bestaetigt).

schild_icon.py bleibt die eine Quelle; hier werden seine Abschnitte ("# ---- Name") einzeln ausgefuehrt. Einheit dort: Meter.
Teile aus baukasten.py (Spieleinheiten) kommen ueber anschluss() mit denselben gealterten Lacken dazu.
"""
import os
import re
import sys

import baukasten as k

HIER = os.path.dirname(os.path.abspath(__file__))
RAUM = {}
ABSCHNITT = {}


def _lies(tausch):
    s = open(os.path.join(HIER, 'schild_icon.py'), encoding='utf-8').read()
    for a, b in tausch:
        if s.count(a) != 1:
            raise SystemExit(f'schild_icon.py: "{a[:50]}" {s.count(a)}-mal gefunden')
        s = s.replace(a, b)
    t = re.split(r'^# ---- (.+?) -+\n', s, flags=re.M)
    ABSCHNITT.clear()
    ABSCHNITT['Kopf'] = t[0]
    ABSCHNITT.update(zip((n.split(' (')[0].strip() for n in t[1::2]), t[2::2]))
    ABSCHNITT['Schlachtfeld'], ABSCHNITT['Einschlag'] = ABSCHNITT['Schlachtfeld'].split('# Einschlag: ')
    ABSCHNITT['Einschlag'] = '# ' + ABSCHNITT['Einschlag']
    a, b = ABSCHNITT['Kamera, Himmel, Licht'].split("sc.render.engine = 'CYCLES'")
    ABSCHNITT['Kamera, Himmel, Licht'], ABSCHNITT['Rendern'] = a, "sc.render.engine = 'CYCLES'" + b


def ohne(abschnitt, *anfaenge):
    """Zeilen eines Abschnitts weglassen, die so beginnen (z. B. Staubwolken, die ohne Panzer im Weg waeren)."""
    zeilen = ABSCHNITT[abschnitt].split('\n')
    for a in anfaenge:
        if not any(z.startswith(a) for z in zeilen):
            raise SystemExit(f'schild_icon.py: keine Zeile beginnt mit "{a}"')
    ABSCHNITT[abschnitt] = '\n'.join(z for z in zeilen if not z.startswith(anfaenge))


def spiele(*namen):
    for n in namen:
        exec(compile(ABSCHNITT[n], f'schild_icon.py [{n}]', 'exec'), RAUM)


def anfang(datei, breite, proben, kamera=None, ziel=None, brennweite=None, farben=()):
    """kamera/ziel in Metern; farben: Ersetzungen im Quelltext, z. B. andere Lackfarben fuer den Panzer."""
    tausch = list(farben)
    if kamera:
        tausch.append(('KAMERA = Vector((12.3, 7.9, 2.05))', f'KAMERA = Vector({tuple(kamera)})'))
    if ziel:
        tausch += [('BLICK = (Vector((2.75, 0.35, 1.72)) - KAMERA)', f'BLICK = (Vector({tuple(ziel)}) - KAMERA)'), ('ziel = Vector((2.75, 0.35, 1.72))', f'ziel = Vector({tuple(ziel)})')]
    if brennweite:
        tausch.append(('kam.lens, kam.sensor_width = 66, 36', f'kam.lens, kam.sensor_width = {brennweite}, 36'))
    _lies(tausch)
    RAUM.clear()
    RAUM['__name__'] = 'buehne'
    alt, sys.argv = sys.argv, ['x', '--', datei, str(breite), str(proben)]
    spiele('Kopf', 'Material', 'Bausteine')
    sys.argv = alt
    return RAUM


PANZER = ('Wanne', 'Laufwerk', 'Kleinteile an der Wanne', 'Turm', 'Kleinteile am Turm')
LACKE = {   # Baukasten-Art -> (Farbe, Abrieb, Rauheit, Metall, Staub)
    'weiss': ((0.50, 0.49, 0.46), (0.17, 0.165, 0.16), 0.50, 0.0, 0.75), 'hell': ((0.30, 0.30, 0.29), (0.13, 0.13, 0.13), 0.50, 0.0, 0.75),
    'graphit': ((0.052, 0.054, 0.058), (0.30, 0.29, 0.28), 0.46, 0.35, 0.65), 'stahl': ((0.125, 0.122, 0.118), (0.42, 0.40, 0.38), 0.40, 0.7, 0.65),
    'schwarz': ((0.014, 0.014, 0.016), (0.06, 0.06, 0.06), 0.45, 0.0, 0.2), 'beton': ((0.36, 0.335, 0.295), (0.47, 0.44, 0.40), 0.92, 0.0, 0.9),
    'kupfer': ((0.33, 0.135, 0.055), (0.62, 0.34, 0.18), 0.38, 0.75, 0.35), 'gelb': ((0.50, 0.31, 0.030), (0.20, 0.17, 0.12), 0.6, 0.0, 0.6),
    'glas': ((0.02, 0.028, 0.042), (0.05, 0.05, 0.06), 0.12, 0.0, 0.25), 'team': ((0.030, 0.085, 0.30), (0.25, 0.25, 0.25), 0.5, 0.0, 0.6),
    'rohr': ((0.17, 0.17, 0.17), (0.40, 0.39, 0.37), 0.42, 0.6, 0.6), 'oliv': ((0.105, 0.112, 0.054), (0.26, 0.24, 0.20), 0.62, 0.0, 1.0),
    'rot': ((0.20, 0.030, 0.018), (0.30, 0.25, 0.20), 0.6, 0.0, 0.8), 'sand': ((0.40, 0.30, 0.175), (0.44, 0.34, 0.21), 0.95, 0.0, 0.7),
    'blech': ((0.17, 0.155, 0.13), (0.36, 0.32, 0.27), 0.68, 0.2, 0.9), 'schirm': ((0.05, 0.02, 0.16), (0.1, 0.05, 0.3), 0.2, 0.0, 0.0),
    'holz': ((0.19, 0.12, 0.062), (0.30, 0.22, 0.14), 0.7, 0.0, 0.8), 'plane': ((0.150, 0.138, 0.088), (0.24, 0.22, 0.16), 0.85, 0.0, 0.9),
    'gummi': ((0.030, 0.029, 0.028), (0.09, 0.085, 0.08), 0.75, 0.0, 0.9),
}


def _stoff(art):
    if art in k.MATERIAL:
        return k.MATERIAL[art]
    name, _, muster = art.partition('+')
    if name == 'plasma':
        m = k.STOFF_BACKEN(art)
        for q in m.node_tree.nodes:                      # weniger grell, sonst wird das Violett im Bild rosa
            for e in q.inputs:
                if e.name in ('Strength', 'Emission Strength') and q.type in ('EMISSION', 'BSDF_PRINCIPLED') and not e.is_linked:
                    e.default_value *= 0.55
        return m
    farbe, abrieb, rau, metall, staub = LACKE[name]
    if muster in k.TON:                                  # Feinzeichnung der Fahrzeuge (feinheit.py): Fuge, Rand, Schraube, Feldton
        farbe, muster = tuple(min(0.9, q * k.TON[muster]) for q in farbe), ''
    if 'asphalt' in muster or 'strich' in muster:        # Fahrbahn und Markierung: rauer Belag, wenig Staub
        metall, rau, staub = 0.0, 0.85, staub * 0.35
        if name == 'graphit':
            farbe = (0.085, 0.085, 0.088)
        muster = 'warn' if 'warn' in muster else ''
    m = RAUM['lack'](art, farbe, abrieb, rau, metall, staub)
    if muster:            # Warnstreifen und Gitter ueber den fertigen Lack legen, der Schmutz scheint durch
        n, l = m.node_tree.nodes, m.node_tree.links
        ein = n['Principled BSDF'].inputs['Base Color']
        alt = ein.links[0].from_socket
        x, geo = n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeTexCoord')
        l.new(geo.outputs['Object'], x.inputs[0])
        def r(op, a, b):
            q = n.new('ShaderNodeMath')
            q.operation = op
            for i, v in enumerate((a, b)):
                if isinstance(v, (int, float)):
                    q.inputs[i].default_value = v
                else:
                    l.new(v, q.inputs[i])
            return q.outputs[0]
        if muster == 'warn':
            maske = r('GREATER_THAN', r('FRACT', r('MULTIPLY', r('ADD', r('ADD', x.outputs[0], x.outputs[1]), x.outputs[2]), 0.62), 0), 0.5)
        else:
            maske = r('GREATER_THAN', r('MINIMUM', r('FRACT', r('MULTIPLY', x.outputs[0], 1.9), 0), r('FRACT', r('MULTIPLY', x.outputs[1], 1.9), 0)), 0.34)
        mi = n.new('ShaderNodeMix')
        mi.data_type, mi.blend_type = 'RGBA', 'MULTIPLY'
        l.new(maske, mi.inputs[0])
        l.new(alt, mi.inputs[6])
        mi.inputs[7].default_value = (0.07, 0.07, 0.07, 1)
        l.new(mi.outputs[2], ein)
    k.MATERIAL[art] = m
    return m


def anschluss():
    """Baukasten auf diese Buehne umstellen (gleiche Szene, gealterte Lacke)."""
    k.sc = RAUM['sc']
    k.TEILE.clear()
    k.KNOCHEN.clear()
    k.MATERIAL.clear()
    k.ZUSTAND.update(schaden=0, schnee=0, bild=False)
    k.leuchtstoff('licht', (0.19, 0.030, 1.0), 1.25)
    if not hasattr(k, 'STOFF_BACKEN'):
        k.STOFF_BACKEN = k.stoff
        k.stoff = _stoff


def stelle(teile, ort=(0, 0, 0), groesse=0.42, dreh=0.0):
    """Baukasten-Objekte in Meter umrechnen und aufstellen."""
    import bpy
    import math
    e = bpy.data.objects.new('Aufstellung', None)
    RAUM['sc'].collection.objects.link(e)
    for o in teile:
        o.parent = e
    e.location, e.scale, e.rotation_euler = ort, (groesse,) * 3, (0, 0, math.radians(dreh))
    bpy.context.view_layer.update()
    return e
