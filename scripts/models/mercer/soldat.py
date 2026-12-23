"""Baukasten fuer Mercers Infanterie: Koerperteile auf den Skeletten des Spiels (skelett.py).

Gebaut wird in der Grundhaltung (Arme seitlich, Blick nach +x) und doppelt so gross wie im Spiel (MASS). Jedes Teil haengt starr an einem Knochen;
die Gelenke sind gerippte Kugeln und Schlaeuche darunter, darum braucht es keine weichen Uebergaenge. Der Prozessor biegt jede Ecke in jedem
Bild: Kleinkram (Schrauben, Fugen, Gitter) kommt als Schicht 'fein' nur in die Textur.

Lage eines Glieds (glied): x laengs vom Koerper weg, z nach vorn (Beine) bzw. nach oben (Arme), y quer.
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baukasten as k  # noqa: E402
import fahrwerk as f  # noqa: E402
import skelett  # noqa: E402
from baukasten import Matrix, Vector, quader, zug  # noqa: E402
from detail import Satz, auf, hin  # noqa: E402

MASS = 0.5
ROLLEN = {                                      # Rolle -> Namensenden in den verschiedenen Skeletten, die erste passende gilt
    'BAUCH': (' SPINE', ' SPINE1'), 'BRUST': (' SPINE1',), 'KOPF': (' HEAD',),
    'OARM_L': (' L UPPERA', ' L UPPER'), 'UARM_L': ('L ELLENB', ' L FOREAR', ' L FOREA'), 'HAND_L': (' L HAND',),
    'OARM_R': (' R UPPERA', ' R UPPER'), 'UARM_R': ('R ELLENB', ' R FOREAR', ' R FOREA'), 'HAND_R': (' R HAND',),
    'OBEIN_L': (' L THIGH',), 'UBEIN_L': ('L KNIE', ' L CALF'), 'FUSS_L': (' L FOOT',),
    'OBEIN_R': (' R THIGH',), 'UBEIN_R': ('R KNIE', ' R CALF'), 'FUSS_R': (' R FOOT',),
    'GEWEHR': ('BONE-GUN', 'BONE_GUN'), 'MUENDUNG': ('MUZZLE01',), 'FEUER': ('MUZZLEFX01', 'MUZZLE01'),       # Feuer am eigenen Knochen, sonst leuchtet es dauernd
}


class Figur:
    """Skelett in Modellgroesse; H[Rolle] = Ort des Gelenks."""

    def __init__(self, geruest, becken, G=None):
        self.name, self.G = geruest, G or skelett.geruest(geruest)
        self.nr = {}
        for rolle, enden in ROLLEN.items():
            for e in enden:
                n = [i for i, g in enumerate(self.G) if g[0].upper().endswith(e) and (e != ' SPINE' or not g[0].upper().endswith('SPINE1'))]
                if n:
                    self.nr[rolle] = n[0]
                    break
        self.nr['BECKEN'] = becken
        self.M = skelett.stellung(self.G)
        self.H = {r: Vector(self.M[i][:3, 3]) / MASS for r, i in self.nr.items()}

    def ruhe(self):
        return {r: self.M[i] for r, i in self.nr.items()}

    def stellung(self, vorlage, name, bild):
        """Weltmatrizen aller Knochen in einer Bewegung der Vorlage; angehaengte Knochen (Knie, Ellenbogen) werden mitgerechnet."""
        if not name:
            return self.M
        b = skelett.bewegung(f'{vorlage}_{name}')
        n = len(skelett.geruest(vorlage + '_SKL'))
        P = list(skelett.stellung(self.G[:n], b, bild))
        ziel = {e: skelett.nummer(self.G, u) for o, u, e in skelett.GLIEDER}
        for name_, e, t, _ in self.G[n:]:
            d = (np.linalg.inv(P[e]) @ P[ziel[name_]][:, 3])[:3] - t
            A = np.eye(4)
            A[:3, :3], A[:3, 3] = skelett._auf(d), t
            P.append(P[e] @ A)
        return np.array(P)

    def lage(self, rolle):
        """Matrix des Knochens in Modellgroesse, etwa fuer die Waffe."""
        M = Matrix([list(z) for z in self.M[self.nr[rolle]]])
        M.translation = M.translation / MASS
        return M

    def bein(self, a, b):
        return auf(self.H[a], (1, 0, 0), self.H[b] - self.H[a]), (self.H[b] - self.H[a]).length

    def arm(self, a, b):
        return auf(self.H[a], (0, 0, 1), self.H[b] - self.H[a]), (self.H[b] - self.H[a]).length


# ---- Formen ----------------------------------------------------------------------------------------------------------
def huelle(M, bahn, art, kn, seiten=12, eck=0.75, schicht='rumpf', fase=0.0):
    """Geschlossener Koerper laengs x: bahn = [(x, halbe Breite y, halbe Tiefe z[, Mitte z[, Mitte y]])]."""
    return zug([((p[0], p[4] if len(p) > 4 else 0, p[3] if len(p) > 3 else 0), p[1], p[2]) for p in bahn], art, seiten=seiten, eck=eck, quer=(0, 1, 0), wo=M, knochen=kn, schicht=schicht, fase=fase)


def schale(M, bahn, von, bis, art, kn, dick=0.28, felder=8, eck=0.85, schicht='rumpf', fase=0.0):
    """Gewoelbte Panzerplatte um x: bahn wie huelle; von/bis in Grad, 0 = z, 90 = +y. bahn-Eintraege duerfen als 6. und 7. Wert eigene Winkel haben."""
    bm = bmesh.new()
    n = lambda x: math.copysign(abs(x) ** eck, x)
    A, B = [], []
    for p in bahn:
        x, ry, rz = p[:3]
        mz, my = (p[3] if len(p) > 3 else 0), (p[4] if len(p) > 4 else 0)
        a, b = (p[5], p[6]) if len(p) > 6 else (von, bis)
        W = [math.radians(a + (b - a) * i / felder) for i in range(felder + 1)]
        A.append([bm.verts.new(M @ Vector((x, my + ry * n(math.sin(q)), mz + rz * n(math.cos(q))))) for q in W])
        B.append([bm.verts.new(M @ Vector((x, my + (ry - dick) * n(math.sin(q)), mz + (rz - dick) * n(math.cos(q))))) for q in W])
    for i in range(len(bahn) - 1):
        for j in range(felder):
            bm.faces.new((A[i][j], A[i + 1][j], A[i + 1][j + 1], A[i][j + 1]))
        for j in (0, felder):
            bm.faces.new((A[i][j], B[i][j], B[i + 1][j], A[i + 1][j]))
    for i in (0, -1):
        for j in range(felder):
            bm.faces.new((A[i][j], A[i][j + 1], B[i][j + 1], B[i][j]))
    return k.teil(bm, art, schicht, fase=fase, knochen=kn, winkel=40)


def rippen(M, x0, x1, ry, rz, zahl, kn, art='gummi', seiten=12, mz=0.0):
    """Faltenbalg: dunkle Ringe laengs x."""
    bahn = []
    for i in range(zahl):
        a, b = x0 + (x1 - x0) * i / zahl, x0 + (x1 - x0) * (i + 1) / zahl
        bahn += [(a, ry * 0.86, rz * 0.86, mz), (a + (b - a) * 0.35, ry, rz, mz), (a + (b - a) * 0.72, ry, rz, mz)]
    bahn.append((x1, ry * 0.86, rz * 0.86, mz))
    return huelle(M, bahn, art, kn, seiten, 1.0)


def kugelgelenk(p, r, kn, quer=(0, 1, 0), breit=1.0, art='graphit', seiten=14):
    """Kugel mit Achsdeckeln."""
    M = auf(p, quer)
    b = r * breit
    k.drehteil([(0, -b * 1.12), (r * 0.42, -b * 1.12), (r * 0.46, -b), (r * 0.80, -b * 0.72), (r, -b * 0.26), (r, b * 0.26), (r * 0.80, b * 0.72), (r * 0.46, b), (r * 0.42, b * 1.12), (0, b * 1.12)], art, wo=M, seiten=seiten, zu=False, knochen=kn)


def mal(kn):
    """Satz fuer Einzelheiten, die nur in die Textur gebacken werden."""
    return Satz(kn, 'fein')


def linie(S, M, punkte, r=0.045, art='schwarz'):
    S.rohr([M @ Vector(p) for p in punkte], r, art, 5)


def ueber(M, bahn, t, grad, hoch=0.0, eck=0.85):
    """Lage auf einer Schale: t = Stelle laengs x, grad = Winkel um x; z zeigt nach aussen, x bleibt laengs."""
    for p, q in zip(bahn, bahn[1:]):
        if min(p[0], q[0]) <= t <= max(p[0], q[0]):
            u = (t - p[0]) / (q[0] - p[0])
            w = [a + (b - a) * u for a, b in zip((*p, 0, 0)[:5], (*q, 0, 0)[:5])]
            break
    else:
        raise ValueError(t)
    n = lambda x: math.copysign(abs(x) ** eck, x)
    a = math.radians(grad)
    e = lambda a: Vector((t, w[4] + w[1] * n(math.sin(a)), w[3] + w[2] * n(math.cos(a))))
    quer = (e(a + 0.05) - e(a - 0.05)).normalized()
    aus = Vector((1, 0, 0)).cross(quer) * -1
    if aus.dot(e(a) - Vector((t, w[4], w[3]))) < 0:
        aus = -aus
    R = Matrix((Vector((1, 0, 0)), aus.cross(Vector((1, 0, 0))), aus)).transposed().to_4x4()
    return M @ Matrix.Translation(e(a) + aus * hoch) @ R


def faust(F, seite, kn, M, art='graphit', g=1.0):
    """Gepanzerte, halb geschlossene Hand; M: x aus dem Unterarm heraus, z = Handruecken."""
    v = 1 if seite == 'L' else -1
    quader((0.75 * g, 0, 0.0), (1.35 * g, 1.15 * g, 0.55 * g), art, 0.12, wo=M, knochen=kn)
    quader((0.70 * g, 0, 0.30 * g), (1.0 * g, 0.95 * g, 0.22 * g), 'weiss', 0.08, wo=M, knochen=kn)
    for i in range(4):                                              # Finger in zwei Gliedern, um den Griff gelegt
        y = (i - 1.5) * 0.29 * g
        zug([((1.35 * g, y, 0.05 * g), 0.13 * g, 0.15 * g), ((1.90 * g, y, -0.12 * g), 0.13 * g, 0.14 * g), ((2.05 * g, y, -0.55 * g), 0.12 * g, 0.13 * g), ((1.72 * g, y, -0.92 * g), 0.10 * g, 0.10 * g)], art, seiten=6, eck=0.6, quer=(0, 1, 0), wo=M, knochen=kn)
    d = -v                                                         # Daumen liegt vorn; bei ausgestreckten Armen ist vorn +x der Welt
    zug([((0.45 * g, d * 0.55 * g, -0.05 * g), 0.17 * g, 0.17 * g), ((1.00 * g, d * 0.85 * g, -0.30 * g), 0.15 * g, 0.15 * g), ((1.45 * g, d * 0.62 * g, -0.70 * g), 0.11 * g, 0.11 * g)], art, seiten=6, eck=0.6, quer=(0, 0, 1), wo=M, knochen=kn)


def blitz(F, laenge, hoch, name='MUZZLEFX01'):
    """Muendungsfeuer am Knochen der Muendung, das Spiel zeigt es nur beim Schuss."""
    M = F.lage('MUENDUNG')
    M = Matrix.Translation(M.translation) @ F.lage('GEWEHR').to_3x3().to_4x4()
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UV')
    for q in (Vector((0, 0, 1)), Vector((0, 1, 0)), Vector((0, 0.71, 0.71)), Vector((0, 0.71, -0.71))):
        g = bm.faces.new([bm.verts.new(M @ (Vector((x * laenge, 0, 0)) + q * h * hoch / 2)) for x, h in ((0, -1), (1, -1), (1, 1), (0, 1))])
        for l, u in zip(g.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            l[uv].uv = u
    me = bpy.data.meshes.new('blitz')
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('blitz', me)
    k.sc.collection.objects.link(o)
    me.materials.append(k.leuchtstoff())
    k.TEILE.append((o, 'FEUER', 'blitz'))


# ---- Haltung und Ausgabe -----------------------------------------------------------------------------------------------
def haltung(F, vorlage, name, bild, wo=None):
    """Verdreht die (schon verbundenen) Teile in eine Haltung; Rueckgabe: Liste der Netze."""
    P = F.stellung(vorlage, name, bild)
    aus = []
    for o, kn, _ in k.TEILE:
        try:
            o.name
        except ReferenceError:
            continue
        i = F.nr[kn]
        D = Matrix((P[i] @ np.linalg.inv(F.M[i])).tolist())
        D.translation = D.translation / MASS
        o.matrix_world = (wo or Matrix()) @ D @ o.matrix_world
        aus.append(o)
    return aus


def haupt(kurz, F, baue, vorlage, bewegungen, groesse=1024, teamgroesse=512, proben=24, dazu=(), hoehe=14.5, abstand=74):
    """-- <Ordner> [groesse] [proben] [schaubild.png]: Modell schreiben, dann Bilder in den genannten Haltungen [(Bewegung, Bild)]."""
    arg = sys.argv[sys.argv.index('--') + 1:]
    ordner = arg[0]
    os.makedirs(ordner, exist_ok=True)
    k.neu(0)
    k.ZUSTAND.update(fahrzeug=True, staub=3.0, scharf=52, inseln=74)      # kleiner Koerper: wenig Staub, wenige Ecken durch Naehte
    if not os.path.exists(os.path.join(ordner, 'JGMBlitz.png')):
        f.eigene_bilder(ordner)
    baue(F)
    if os.environ.get('SCHNELL'):                              # Form pruefen ohne Backen: Farben direkt, Zahl der Dreiecke je Knochen
        schnell(arg[3], F, vorlage, bewegungen, hoehe, abstand)
        return
    k.schreibe(kurz, ordner, kurz, kurz + 'g', int(arg[1]) if len(arg) > 1 else groesse, int(arg[2]) if len(arg) > 2 else proben, licht=f.LICHT, mass=MASS, teamgroesse=teamgroesse,
               haut=dict(geruest=F.name, nr=F.nr, ruhe=F.ruhe(), becken=F.nr['BECKEN'], blitz='MUZZLEFX01', dazu=dazu))
    if len(arg) > 3:
        if os.environ.get('HALTUNG'):
            bewegungen = [bewegungen[int(q)] for q in os.environ['HALTUNG'].split(',')]
        bilder(arg[3], F, kurz, ordner, vorlage, bewegungen, hoehe, abstand)


def schnell(ziel, F, vorlage, bewegungen, hoehe, abstand):
    farbe = {'team': (0.05, 0.16, 0.6), 'licht': (0.4, 0.08, 1), 'weiss': (0.40, 0.375, 0.315), 'hell': (0.225, 0.215, 0.19), 'graphit': (0.072, 0.072, 0.073), 'gummi': (0.03, 0.029, 0.028), 'stahl': (0.185, 0.175, 0.16), 'kupfer': (0.25, 0.13, 0.07), 'plane': (0.15, 0.138, 0.088)}
    stoffe, zahl = {}, {}
    for o, kn, schicht in k.TEILE:
        if schicht in ('fein', 'feinteam', 'blitz'):
            o.hide_render = True
            continue
        n = 'licht' if schicht == 'licht' else o.data.materials[0].name.split('.')[0].split('+')[0]
        if n not in stoffe:
            m = stoffe[n] = bpy.data.materials.new('S' + n)
            m.use_nodes = True
            p = m.node_tree.nodes['Principled BSDF']
            p.inputs['Base Color'].default_value, p.inputs['Roughness'].default_value = (*farbe.get(n, (0.2, 0.2, 0.2)), 1), 0.6
            if n == 'licht':
                p.inputs['Emission Color'].default_value, p.inputs['Emission Strength'].default_value = (*farbe[n], 1), 1.5
        o.data.materials.clear()
        o.data.materials.append(stoffe[n])
        o.data.calc_loop_triangles()
        zahl[kn] = zahl.get(kn, 0) + len(o.data.loop_triangles)
    print('Dreiecke', sum(zahl.values()), zahl, flush=True)
    grund = {o: (F.nr[kn], o.matrix_world.copy()) for o, kn, _ in k.TEILE if not o.hide_render}
    k.schau(None, None, None, '.', abstand=abstand, winkel=35, neig=18, hoehe=hoehe, breite=700, proben=16, licht=f.LICHT, faerben=False)
    haltungen(ziel, F, grund, vorlage, bewegungen, hoehe, abstand)


def bilder(ziel, F, kurz, ordner, vorlage, bewegungen, hoehe, abstand):
    """Jede Haltung einmal; die Netze behalten ihre gebackene Textur."""
    import re
    netze = {}
    for o in k.sc.objects:
        m = re.match(r'(rumpf|klein|detail|team|licht)(\d+)$', o.name)
        if m:
            netze[o] = int(m[2])
        elif o.type == 'MESH':
            o.hide_render = True
    grund = {o: (i, o.matrix_world.copy()) for o, i in netze.items()}
    k.schau(None, kurz, kurz + 'g', ordner, abstand=abstand, winkel=35, neig=18, hoehe=hoehe, breite=700, proben=24, licht=f.LICHT)
    haltungen(ziel, F, grund, vorlage, bewegungen, hoehe, abstand)


def haltungen(ziel, F, grund, vorlage, bewegungen, hoehe, abstand):
    k.sc.render.resolution_y = 800
    kam = k.sc.camera
    for nr, eintrag in enumerate(bewegungen):
        name, bild, *mehr = eintrag
        P = F.stellung(vorlage, name, bild)
        for o, (i, W) in grund.items():
            D = Matrix((P[i] @ np.linalg.inv(F.M[i])).tolist())
            D.translation = D.translation / MASS
            o.matrix_world = D @ W
        if mehr:
            w, n = math.radians(mehr[0]), math.radians(mehr[1] if len(mehr) > 1 else 18)
            z = Vector((0, 0, hoehe))
            kam.location = z + abstand * Vector((math.cos(w) * math.cos(n), math.sin(w) * math.cos(n), math.sin(n)))
            kam.rotation_euler = (z - kam.location).to_track_quat('-Z', 'Y').to_euler()
        k.sc.render.filepath = ziel.replace('.png', f'-{nr}.png')
        bpy.ops.render.render(write_still=True)
