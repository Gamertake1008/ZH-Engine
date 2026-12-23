"""Bauteile fuer Mercers Fahrzeuge: Ketten, Raeder, Schwebekissen, Wannen, Rohre, Muendungsfeuer.

Fahrzeuge werden dreimal so gross gebaut wie im Spiel (MASS), vorn = +x. Zustaende: 0 heil, 1 beschaedigt (D), 2 Wrack (E).
Feste Knochen, nach denen das Spiel sucht: TURRET (dreht), BARREL01 (stoesst zurueck), TURRETMS01 (Muendung),
TURRETFX01 (Muendungsfeuer), TREADSL01/TREADSR01 (Ketten, laufen ueber die Textur), TIRE01-04 (Raeder: vorn links, vorn rechts,
hinten links, hinten rechts), TREADFX01/02 (Spur im Boden), SMOKE01.. (Rauch bei Schaden).
"""
import math
import os
import sys

import numpy as np

import baukasten as k
from baukasten import Matrix, Vector, bmesh, bpy, drehteil, knochen, lage, quader, walze
from teile import an, leuchte

MASS = 0.45             # 90 Bauweiten = 40 im Spiel: sichtbar groesser als Crusader (29) und Paladin
LICHT = (138, 46, 232)       # Lila der kleinen Leuchten, gedeckter als an den Gebaeuden
GLIED = 2.15            # Laenge eines Kettenglieds in Bauweite; die Textur zeigt vier
Y_ACHSE = Matrix.Rotation(math.radians(-90), 4, 'X')          # Drehteile um die Querachse: z -> y


def schaden():
    return k.ZUSTAND['schaden']


def bild_speichern(rgb, datei):
    h, b = rgb.shape[:2]
    i = bpy.data.images.new('Eigen', b, h)
    a = np.ones((h, b, 4), np.float32)
    a[..., :3] = np.clip(rgb, 0, 1)[::-1]
    i.pixels.foreach_set(a.ravel())
    i.filepath_raw, i.file_format = datei, 'PNG'
    i.save()


def eigene_bilder(ordner):
    """JGMKette (Laufrichtung waagerecht, vier Glieder, kachelt) und JGMBlitz (lila Feuer auf Schwarz)."""
    r = np.random.default_rng(5)
    h, b = 512, 1024
    y, x = np.mgrid[:h, :b]
    u, v = (x % 256) / 256, (y / (h - 1) - 0.5) * 2           # u laengs eines Glieds, v quer: -1 innen bis 1 aussen
    w = np.abs(v)
    f = np.full((h, b, 3), (0.020, 0.019, 0.018))
    def lege(maske, farbe):
        f[maske] = farbe
    platte = (u > 0.07) & (u < 0.80) & (w < 0.93)
    lege(platte, (0.150, 0.140, 0.125))
    lege(platte & (u < 0.10), (0.30, 0.28, 0.25))
    lege(platte & (u > 0.76), (0.060, 0.056, 0.050))
    for m in (-0.46, 0.46):                                   # zwei Gummipolster je Glied, mit heller Ober- und dunkler Unterkante
        d = np.abs(v - m)
        lege((u > 0.17) & (u < 0.68) & (d < 0.37), (0.030, 0.028, 0.026))
        lege((u > 0.20) & (u < 0.65) & (d < 0.34), (0.082, 0.077, 0.070))
        lege((u > 0.20) & (u < 0.235) & (d < 0.34), (0.20, 0.185, 0.165))
        lege((np.abs(u - 0.43) < 0.012) & (d < 0.30), (0.032, 0.030, 0.028))
        for a in (0.12, -0.12):
            lege(((u - 0.43) * 1.15) ** 2 + (v - m - a) ** 2 < 0.0010, (0.24, 0.225, 0.20))
    lege((u > 0.80) | (u < 0.07), (0.026, 0.024, 0.022))      # Gelenk mit Bolzen und Verbindern
    lege(((u > 0.86) & (u < 0.97)) & (w < 0.80), (0.115, 0.107, 0.095))
    lege(((u > 0.88) & (u < 0.905)) & (w < 0.80), (0.26, 0.245, 0.22))
    for m in (-0.90, 0.0, 0.90):
        lege((np.abs(v - m) < 0.075) & ((u > 0.70) | (u < 0.14)), (0.20, 0.187, 0.165))
        lege((np.abs(v - m) < 0.075) & (u > 0.70) & (u < 0.725), (0.42, 0.395, 0.35))
        lege((np.abs(np.abs(v - m) - 0.080) < 0.008) & ((u > 0.70) | (u < 0.14)), (0.02, 0.019, 0.018))
    def rausch(t):
        q = r.random((h // t + 1, b // t)).repeat(t, 0).repeat(t, 1)[:h, :b]
        for _ in range(2):
            q = (q + np.roll(q, t // 2, 0) + np.roll(q, t // 2, 1) + np.roll(q, (t // 2, t // 2), (0, 1))) / 4
        return q
    n = rausch(32) * 0.45 + rausch(8) * 0.35 + rausch(2) * 0.2
    f *= (0.62 + 0.76 * n)[..., None]
    erde = np.clip((n - 0.47) * 5, 0, 1) * 0.55
    f = f * (1 - erde)[..., None] + np.array((0.19, 0.138, 0.085)) * erde[..., None]
    bild_speichern(np.clip(f, 0, 1) ** (1 / 1.0), os.path.join(ordner, 'JGMKette.png'))
    n = 128
    y, x = np.mgrid[:n, :n] / (n - 1)
    q = np.abs(y - 0.5) * 2                                   # x = Schussrichtung
    breit = 0.10 + 0.62 * np.exp(-((x - 0.16) / 0.20) ** 2) + 0.16 * (1 - x)
    a = np.exp(-(q / breit) ** 2 * 2.4) * np.clip(1.05 - x, 0, 1) ** 0.7 * np.clip(x * 14, 0, 1)
    a *= 0.72 + 0.28 * np.sin(x * 26 + 5 * np.sin(y * 21)) ** 2
    a *= np.clip((1 - q) * 6, 0, 1) * np.clip((1 - x) * 8, 0, 1)
    kern = np.clip(a * 1.7 - 0.75, 0, 1)
    bild_speichern(np.stack([a * 0.52 + kern * 0.48, a * 0.13 + kern * 0.80, a * 1.0], 2), os.path.join(ordner, 'JGMBlitz.png'))
    n = 128                                                   # JGMGlut: heisses Rohr, x = hinten (kalt) nach vorn (weissgluehend), y rundum
    y, x = np.mgrid[:n, :n] / (n - 1)
    a = np.clip(x + 0.05 * np.sin(y * math.tau * 3 + 5 * x) + 0.03 * np.sin(y * math.tau * 7 - 9 * x), 0, 1) ** 1.7
    a *= np.clip(x * 9, 0, 1)
    bild_speichern(np.stack([np.clip(a * 1.25, 0, 1), np.clip(a * 1.15 - 0.22, 0, 1) ** 1.25, np.clip(a * 1.2 - 0.72, 0, 1)], 2), os.path.join(ordner, 'JGMGlut.png'))


# ---- Laufwerk ------------------------------------------------------------------------------------------------------
def _huelle(P):
    """Konvexe Huelle in der x-z-Ebene, gegen den Uhrzeigersinn."""
    P = sorted(set((round(a, 4), round(b, 4)) for a, b in P))
    def halb(Q):
        H = []
        for p in Q:
            while len(H) > 1 and (H[-1][0] - H[-2][0]) * (p[1] - H[-2][1]) - (H[-1][1] - H[-2][1]) * (p[0] - H[-2][0]) <= 1e-6:
                H.pop()
            H.append(p)
        return H[:-1]
    return halb(P) + halb(P[::-1])


def _gleichmaessig(P, schritt):
    aus = []
    for a, b in zip(P, P[1:] + P[:1]):
        l = math.dist(a, b)
        n = max(1, round(l / schritt))
        aus += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    return aus


def kettennetz(name, eltern, P, y0, y1, dick):
    """Geschlossenes Band; u laeuft oben nach vorn, damit das Spiel die Kette in Fahrtrichtung zieht."""
    knochen(name, (0, (y0 + y1) / 2, 0), eltern)
    P = P + P[:1]
    weg = [0.0]
    for a, b in zip(P, P[1:]):
        weg.append(weg[-1] + math.dist(a, b))
    glieder = max(1, round(weg[-1] / (4 * GLIED)))
    m = Vector((sum(p[0] for p in P[1:]), 0, sum(p[1] for p in P[1:]))) / (len(P) - 1)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UV')
    def innen(i):
        a, b = P[i - 1] if i else P[-2], P[i + 1] if i < len(P) - 1 else P[1]
        t = Vector((b[0] - a[0], 0, b[1] - a[1])).normalized()
        return P[i][0] - t.z * dick, P[i][1] + t.x * dick
    for i in range(len(P) - 1):
        a, b, c, d = P[i], P[i + 1], innen(i), innen(i + 1)
        ua, ub = -weg[i] / weg[-1] * glieder, -weg[i + 1] / weg[-1] * glieder
        for ecken in ([(a, y0, 0), (b, y0, 0), (b, y1, 1), (a, y1, 1)], [(c, y1, 1), (d, y1, 1), (d, y0, 0), (c, y0, 0)],
                      [(a, y1, 0.96), (b, y1, 0.96), (d, y1, 1), (c, y1, 1)], [(c, y0, 0), (d, y0, 0), (b, y0, 0.04), (a, y0, 0.04)]):
            f = bm.faces.new([bm.verts.new((p[0], y, p[1])) for p, y, _ in ecken])
            for l, (p, _, w) in zip(f.loops, ecken):
                l[uv].uv = (ub if p in (b, d) else ua, w)
    # Aussenseite pruefen: die erste Flaeche muss von der Mitte weg zeigen
    bm.normal_update()
    bm.faces.ensure_lookup_table()
    f = bm.faces[0]
    if (f.calc_center_median() - m).dot(f.normal) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    me = bpy.data.meshes.new('kette')
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('kette', me)
    k.sc.collection.objects.link(o)
    me.materials.append(k.stoff('graphit'))
    k.TEILE.append((o, name, 'kette'))
    return o


def rolle(x, y, z, r, b, v, art='graphit', eltern='ROOTTRANSFORM', seiten=14):
    """Laufrolle; v = Seite, nach der sie zeigt."""
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(-90 * v), 4, 'X')
    drehteil([(r, -b / 2), (r, b / 2), (r * 0.80, b / 2), (r * 0.72, b * 0.22), (r * 0.34, b * 0.26), (r * 0.30, b * 0.62), (0, b * 0.62)], art, wo=M, seiten=seiten, knochen=eltern)


def kette(v, vorn, hinten, rollen, y0, y1, dick=1.7, eltern='ROOTTRANSFORM', spur=True):
    """Kettenlaufwerk einer Seite: v = 1 links, -1 rechts; vorn/hinten = (x, z, r); rollen = (x0, x1, Anzahl, r); y0..y1 Abstand von der Mitte."""
    a, b, n, r = rollen
    X = [a + (b - a) * i / (n - 1) for i in range(n)]
    def kreis(x, z, q):
        return [(x + q * math.cos(math.tau * i / 14), z + q * math.sin(math.tau * i / 14)) for i in range(14)]
    P = kreis(vorn[0], vorn[1], vorn[2] + dick) + kreis(hinten[0], hinten[1], hinten[2] + dick) + [(a, 0), (b, 0)]
    P = _gleichmaessig(_huelle([(x, max(0, z)) for x, z in P]), 9)
    seite = 'L' if v > 0 else 'R'
    gerissen = schaden() == 2 and v < 0
    if not gerissen:
        kettennetz(f'TREADS{seite}01', eltern, P, min(v * y0, v * y1), max(v * y0, v * y1), dick)
    m, b_ = v * (y0 + y1) / 2, (y1 - y0) * 0.8
    for i, (x, z, q) in enumerate([(x, r + dick, r) for x in X] + [vorn, hinten]):
        rolle(x, m + v * b_ * 0.12, z, q * 0.97, b_, v, 'hell' if i >= n else 'graphit', eltern)
    if spur:
        for i, x in ((1, hinten[0] + 6), (3, vorn[0] - 6)):
            knochen(f'TREADFX{i if v > 0 else i + 1:02d}', (x, v * (y0 + y1) / 2, 0))
    return P


def kette_fein(S, v, vorn, hinten, rollen, y0, y1, dick=1.15, spur=True, wanne=14.4, stuetz=3, nr=1):
    """Laufwerk mit ausmodellierten Raedern: vorn/hinten = (x, z, r), rollen = (x0, x1, Anzahl, r); S sammelt die Teile. Antrieb hinten.
    nr: laufende Nummer der Kette auf dieser Seite; das Spiel bewegt hoechstens vier Ketten je Fahrzeug."""
    a, b, n, r = rollen
    X = [a + (b - a) * i / (n - 1) for i in range(n)]
    def kreis(x, z, q):
        return [(x + q * math.cos(math.tau * i / 24), z + q * math.sin(math.tau * i / 24)) for i in range(24)]
    P = kreis(vorn[0], vorn[1], vorn[2] + dick) + kreis(hinten[0], hinten[1], hinten[2] + dick) + [(a, 0), (b, 0)]
    P = _gleichmaessig(_huelle([(x, max(0, z)) for x, z in P]), 9)
    m, breit = v * (y0 + y1) / 2, y1 - y0
    if not (schaden() == 2 and v < 0):
        kettennetz(f'TREADS{"L" if v > 0 else "R"}{nr:02d}', 'ROOTTRANSFORM', P, min(v * y0, v * y1), max(v * y0, v * y1), dick)
    for i, x in enumerate(X):
        if schaden() == 2 and (i * 3 + (v > 0)) % 5 == 0:
            continue
        S.laufrad(x, m, r + dick, r, breit * 0.86, v)
        S.schwinge(x + 4.2, v * (wanne + 0.2), r + dick + 3.4, (x, v * (wanne + 1.0), r + dick), v)
    S.laufrad(vorn[0], m, vorn[1], vorn[2], breit * 0.80, v)
    S.triebrad(hinten[0], m, hinten[1], hinten[2], breit * 0.86, v)
    for i in range(stuetz):                                    # Stuetzrollen unter dem oberen Trum
        x = b + (a - b) * (i + 0.7) / (stuetz + 0.4)
        S.dreh(Matrix.Translation((x, m, vorn[1] + vorn[2] - 2.0)) @ Matrix.Rotation(math.radians(-90 * v), 4, 'X'), [(1.3, -breit * 0.4), (1.7, -breit * 0.36), (1.7, breit * 0.36), (1.3, breit * 0.4), (0.6, breit * 0.42), (0, breit * 0.42)], 'graphit', 14)
    if spur:
        for i, x in ((1, hinten[0] + 6), (3, vorn[0] - 6)):
            knochen(f'TREADFX{i if v > 0 else i + 1:02d}', (x, m, 0))
    return P


def zug_grob(a, b, r, eltern='ROOTTRANSFORM', art='graphit'):
    """Schlichter Balken im Inneren eines feinen Arms, damit der Arm einen Schatten wirft."""
    walze(a, b, r, art, seiten=6, knochen=eltern)


def rad_fein(name, x, y, r, b, S=None):
    """Einzelnes Rad am eigenen Knochen, den das Spiel dreht und lenkt; das grosse Netz (wirft Schatten) ist nur eine Walze im Reifen."""
    from detail import Satz
    v = 1 if y > 0 else -1
    knochen(name, (x, y, r))
    if schaden() == 2 and name in ('TIRE02', 'TIRE03'):
        return
    M = Matrix.Translation((x, y, r)) @ Matrix.Rotation(math.radians(-90 * v), 4, 'X')
    drehteil([(r * 0.88, -b * 0.4), (r * 0.88, b * 0.4)], 'schwarz', wo=M, seiten=16, knochen=name)
    R = Satz(name, wo=Matrix.Translation((x, y, r)))
    R.strassenrad(v, r, b)
    R.fertig()


def koerper(plan, lagen, art, fase=0.3, wo=None, **q):
    """Aufbau aus einem Grundriss: plan = halber Umriss [(x, y)] von vorn nach hinten (y >= 0), lagen = [(z, Schrumpfung nach innen, Vorschub x)]."""
    voll = [(x, y) for x, y in plan] + [(x, -y) for x, y in reversed(plan) if y > 1e-3]
    mx = (max(p[0] for p in plan) + min(p[0] for p in plan)) / 2
    lx, ly = max(p[0] for p in plan) - mx, max(p[1] for p in plan)
    bm = bmesh.new()
    ringe = [[bm.verts.new((mx + (x - mx) * (1 - e / lx) + vor, y * (1 - e / ly), z)) for x, y in voll] for z, e, vor in lagen]
    n = len(voll)
    for a, b in zip(ringe, ringe[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(ringe[0])
    bm.faces.new(ringe[-1])
    if wo:
        bm.transform(wo)
    return k.teil(bm, art, fase=fase, **q)


def rad(name, x, y, r, b, eltern='ROOTTRANSFORM', seiten=20):
    """Einzelnes Rad mit Profil am eigenen Knochen, den das Spiel dreht und lenkt."""
    v = 1 if y > 0 else -1
    knochen(name, (x, y, r), eltern)
    if schaden() == 2 and name in ('TIRE02', 'TIRE03'):
        return
    M = Matrix.Translation((x, y, r)) @ Matrix.Rotation(math.radians(-90 * v), 4, 'X')
    drehteil([(r * 0.62, -b / 2), (r * 0.93, -b / 2), (r, -b * 0.32), (r, b * 0.32), (r * 0.93, b / 2), (r * 0.62, b / 2)], 'schwarz', wo=M, seiten=seiten, zu=False, knochen=name)
    for i in range(seiten // 2):                              # Stollen
        quader((r * 0.985, 0, 0), (r * 0.09, r * 0.17, b * 0.92), 'graphit', 0, wo=M @ lage(dreh=i * 720 / seiten + 9), schicht='klein', knochen=name)
    drehteil([(r * 0.64, -b * 0.4), (r * 0.64, b * 0.42), (r * 0.54, b * 0.42), (r * 0.46, b * 0.18), (r * 0.2, b * 0.22), (r * 0.17, b * 0.46), (0, b * 0.46)], 'hell', wo=M, seiten=seiten // 2 * 2, knochen=name)
    for i in range(5):
        quader((r * 0.33, 0, b * 0.27), (r * 0.36, r * 0.13, b * 0.14), 'graphit', 0, wo=M @ lage(dreh=i * 72), schicht='klein', knochen=name)


# ---- Wanne und Turm --------------------------------------------------------------------------------------------------
def rumpf(profil, art, fase=0.5, wo=None, **q):
    """Seitenriss [(x, z, halbe Breite)] rundum, beidseitig: Wannen, Tuerme, Verkleidungen mit schraegen Waenden."""
    bm = bmesh.new()
    L, R = ([bm.verts.new((x, v * h, z)) for x, z, h in profil] for v in (1, -1))
    n = len(profil)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((L[i], L[j], R[j], R[i]))
    for S in (L, R):
        bm.faces.new(S)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.join_triangles(bm, faces=bm.faces, angle_face_threshold=math.radians(2), angle_shape_threshold=math.radians(180))
    if wo:
        bm.transform(wo)
    return k.teil(bm, art, fase=fase, **q)


def wange(profil, y0, y1, art, fase=0.4, schmal=0.0, wo=None, **q):
    """Platte mit Seitenriss [(x, z)] zwischen y0 und y1; schmal zieht die Aussenseite (y1) zusammen."""
    mx, mz = sum(p[0] for p in profil) / len(profil), sum(p[1] for p in profil) / len(profil)
    bm = bmesh.new()
    A = [bm.verts.new((x, y0, z)) for x, z in profil]
    B = [bm.verts.new((x + (mx - x) * schmal, y1, z + (mz - z) * schmal)) for x, z in profil]
    n = len(profil)
    for i in range(n):
        bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    bm.faces.new(A)
    bm.faces.new(B)
    if wo:
        bm.transform(wo)
    return k.teil(bm, art, fase=fase, **q)


def muendungsfeuer(ort, laenge, hoch, eltern, nr=1):
    """Zwei gekreuzte Flaechen am eigenen Knochen; das Spiel zeigt sie nur beim Schuss."""
    name = f'TURRETFX{nr:02d}'
    knochen(name, ort, eltern)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UV')
    o = Vector(ort)
    for q in (Vector((0, 0, 1)), Vector((0, 1, 0)), Vector((0, 0.71, 0.71)), Vector((0, 0.71, -0.71))):
        f = bm.faces.new([bm.verts.new(o + Vector((x * laenge, 0, 0)) + q * h * hoch / 2) for x, h in ((0, -1), (1, -1), (1, 1), (0, 1))])
        for l, w in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            l[uv].uv = w
    me = bpy.data.meshes.new('blitz')
    bm.to_mesh(me)
    bm.free()
    b = bpy.data.objects.new('blitz', me)
    k.sc.collection.objects.link(b)
    me.materials.append(k.leuchtstoff())
    k.TEILE.append((b, name, 'blitz'))


def glut(name, eltern, M, kurve, seiten=20):
    """Haut aus Licht ueber einem heissen Rohr am eigenen Knochen: kurve = [(r, z)] von hinten nach vorn entlang +z von M. Das Spiel blendet sie ein und aus."""
    knochen(name, M.translation, eltern)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UV')
    z0, z1 = kurve[0][1], kurve[-1][1]
    R = [[bm.verts.new(M @ Vector((r * math.cos(math.tau * i / seiten), r * math.sin(math.tau * i / seiten), z))) for i in range(seiten)] for r, z in kurve]
    for a, b, p, q in zip(R, R[1:], kurve, kurve[1:]):
        for i in range(seiten):
            g = bm.faces.new((a[i], a[(i + 1) % seiten], b[(i + 1) % seiten], b[i]))
            for l, w in zip(g.loops, ((p[1], i), (p[1], i + 1), (q[1], i + 1), (q[1], i))):
                l[uv].uv = ((w[0] - z0) / (z1 - z0) * 0.98 + 0.01, w[1] / seiten)
    me = bpy.data.meshes.new('glut')
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('glut', me)
    k.sc.collection.objects.link(o)
    me.materials.append(k.leuchtstoff('glut', (1.0, 0.25, 0.03), 2.0))
    k.TEILE.append((o, name, 'glut'))


def antenne(x, y, z, h, **q):
    walze((x, y, z), (x, y, z + 1.6), 0.55, 'graphit', seiten=6, schicht='klein', **q)
    if schaden() < 2:
        walze((x, y, z + 1.5), (x - 0.06 * h, y, z + h), 0.22, 'graphit', seiten=5, schicht='klein', **q)


def scheinwerfer(x, y, z, b=3.0, h=1.8, **q):
    quader((x, y, z), (2.4, b + 1.0, h + 1.0), 'graphit', 0.2, schicht='klein', **q)
    leuchte((x + 1.25, y, z), (0.2, b, h), **q)


def rauch(*orte):
    for i, p in enumerate(orte):
        knochen(f'SMOKE{i + 1:02d}', p)


def haupt(kurz, baue, animation=None, sicht=None, groesse=None, mass=MASS, **mehr):
    ordner = sys.argv[sys.argv.index('--') + 1]
    os.makedirs(ordner, exist_ok=True)
    k.sc = bpy.context.scene
    k.ZUSTAND['fahrzeug'] = True
    eigene_bilder(ordner)
    k.haupt(kurz, baue, animation, {**dict(abstand=190, winkel=38, neig=32, hoehe=12), **(sicht or {})}, mass=mass, teamgroesse=512, licht=LICHT, **mehr)
