r"""Builds the new nuclear missile silo of the Nuke General (Plan/Atomsilo-Modell.md in the vault).

  python -I mirv_silo.py <MIRV_Silo_Complex.glb> <NBNMissle_A2.W3D> <output folder>   (to look at the files)

build_files() returns {archive path: bytes}: the W3D models JGMIRV (closed), JGMIRV_A2 (opening,
the old missile rises), JGMIRV_A3 (closing) and their damaged (D) and really damaged (E)
variants under Art\W3D, and the textures (TGA, from the glb's PNG images; JGMirv<N>g is the grey
team colour version, JGMirvW plain white) under Art\Textures. Pure Python, the same bytes on
every PC; GameData/Judgement/judgement_big.py packs them into JudgementDaten.big.

Model facts (from the glb, glTF units, Y up):
  - complex 71.6 x 42.5, ground at y = 0, deck at y = 4.3;
  - BlastDoor_North / BlastDoor_South (nodes 92, 99) slide 9 units apart along z in 2.4 s;
  - the shaft (nodes 60..77, radius 6.6) reaches down to y = -26.4.

Game facts:
  - scale 1.8: same floor area as the old silo; turned by 90 degrees so that the long side runs
    along y like the old one: 77 x 129 game units instead of 90 x 110;
  - the terrain hides everything below the ground, so the shaft is drawn from the static sort
    lists after the terrain: shaft wall and floor at sort level 3 with depth test ALWAYS, its
    decorations at level 2, the rest of the silo at level 1 (rendered after, depth tested, covers
    the shaft wherever the open hatch does not show it). Higher levels draw first
    (static_sort_list.cpp). Only inward facing triangles of the shaft are kept.
  - the shaft is shortened to 16 game units so that its far wall never shows beyond the
    building at the game's camera angles;
  - the closed model has no shaft at all (the hatches cover it); the depth test ALWAYS paints over
    whatever stands in front of the opening, so it is only there while the hatches move or are open;
  - team colour: meshes named HOUSECOLOR* get the player colour (W3DAssetManager::Recolor_Mesh),
    used for the red bars on the hatches with a grey version of their texture.
"""

import math
import os
import random
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gltf  # noqa: E402
import pngtga  # noqa: E402
import w3dlib as w  # noqa: E402

SCALE = 1.8
SHAFT_NODES = set(range(60, 78))
SHAFT_DEPTH = 16.0                    # game units below the ground
HATCH_NODES = {92: "HATCH_N", 99: "HATCH_S"}
BEACON_NODES = [105, 112, 119, 126]
TEAM_MATERIALS = {6, 21}              # red bars (only on the hatches)
DECK = 4.3 * SCALE                    # deck height in game units
ROCKET_LOW = -72.0                    # rocket base when hidden (its top stays below the shaft floor)
ROCKET_HIGH = DECK                    # rocket base when standing on the open shaft
SHAFT_COMPRESS = SHAFT_DEPTH / (26.4 * SCALE)


def to_game(p):
    """glTF (x, y up, z) to game (x, y, z up), both right handed: +90 degrees about x (y up becomes
    z up), then +90 degrees about z (long side along y)."""
    return (p[2] * SCALE, p[0] * SCALE, p[1] * SCALE)


def to_game_dir(n):
    return (n[2], n[0], n[1])


class Group:
    def __init__(self, name, bone, material, sort, shader=None):
        self.name, self.bone, self.material, self.sort, self.shader = name, bone, material, sort, shader
        self.pos, self.nor, self.uv, self.tris = [], [], [], []
        self.index = {}

    def add(self, p, n, uv):
        key = (tuple(round(x, 4) for x in p), tuple(round(x, 3) for x in n), (round(uv[0], 4), round(uv[1], 4)))
        k = self.index.get(key)
        if k is None:
            k = self.index[key] = len(self.pos)
            self.pos.append(p)
            self.nor.append(n)
            self.uv.append(uv)
        return k


def material_info(g, mi):
    m = g.json["materials"][mi]
    pbr = m.get("pbrMetallicRoughness", {})
    col = pbr.get("baseColorFactor", [1, 1, 1, 1])
    tex = pbr.get("baseColorTexture")
    image, scale, offset = None, (1, 1), (0, 0)
    if tex is not None:
        image = g.json["textures"][tex["index"]]["source"]
        tt = tex.get("extensions", {}).get("KHR_texture_transform", {})
        scale = tt.get("scale", (1, 1))
        offset = tt.get("offset", (0, 0))
    return dict(color=col, image=image, scale=scale, offset=offset, emissive=m.get("emissiveFactor", [0, 0, 0]),
                blend=m.get("alphaMode") == "BLEND", two_sided=bool(m.get("doubleSided")))


def collect(g):
    """Sorts every triangle of the glb into mesh groups. Returns (groups, bone origins)."""
    groups = {}
    origins = {name: to_game(gltf.mat_point(g.world[n], (0, 0, 0))) for n, name in HATCH_NODES.items()}
    for node in range(len(g.nodes)):
        anc = g.ancestors(node)
        bone = next((HATCH_NODES[a] for a in anc if a in HATCH_NODES), "ROOTTRANSFORM")
        shaft = node in SHAFT_NODES
        for mi, verts, tris in g.primitives(node):
            info = material_info(g, mi)
            if shaft:
                kind = "SHAFTW" if node in (60, 61, 76) else "SHAFTD"
                key = (kind, mi)
                sort = 3 if kind == "SHAFTW" else 2
            else:
                team = bone != "ROOTTRANSFORM" and mi in TEAM_MATERIALS
                key = (bone, mi, team)
                sort = 1
            grp = groups.get(key)
            if grp is None:
                if shaft:
                    name = f"{key[0]}{mi:02d}"
                elif key[2]:
                    name = f"HOUSECOLOR{len([k for k in groups if len(k) == 3 and k[2]]) + 1:02d}"
                else:
                    name = f"{'N' if bone == 'HATCH_N' else 'S' if bone == 'HATCH_S' else 'M'}{mi:02d}"
                grp = groups[key] = Group(name, bone, mi, sort)
                grp.team = (not shaft) and key[2]
                grp.shaft = kind if shaft else None
            origin = origins.get(bone, (0.0, 0.0, 0.0))
            wm = g.world[node]
            corners = []
            for p, n, uv in verts:
                wp = gltf.mat_point(wm, p)
                if shaft and wp[1] < 0:
                    wp = (wp[0], wp[1] * SHAFT_COMPRESS, wp[2])
                gp = to_game(wp)
                gp = (gp[0] - origin[0], gp[1] - origin[1], gp[2] - origin[2])
                gn = to_game_dir(gltf.mat_normal(wm, n or (0, 1, 0)))
                guv = (uv[0] * info["scale"][0] + info["offset"][0], uv[1] * info["scale"][1] + info["offset"][1])
                corners.append((gp, gn, guv))
            for a, b, c in tris:
                tri = [corners[a], corners[b], corners[c]]
                if shaft:
                    # keep the side that faces the shaft axis (or up for the floor)
                    cx = sum(t[0][0] for t in tri) / 3
                    cy = sum(t[0][1] for t in tri) / 3
                    e1 = [tri[1][0][i] - tri[0][0][i] for i in range(3)]
                    e2 = [tri[2][0][i] - tri[0][0][i] for i in range(3)]
                    fn = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])
                    r = math.hypot(cx, cy)
                    inward = (-(fn[0] * cx + fn[1] * cy) / r) if r > 0.5 else fn[2]
                    if node == 76:
                        inward = fn[2]
                    if inward <= 0:
                        if not info["two_sided"]:
                            continue
                        tri = [tri[0], tri[2], tri[1]]
                        tri = [(t[0], tuple(-x for x in t[1]), t[2]) for t in tri]
                idx = [grp.add(*t) for t in tri]
                grp.tris.append(tuple(idx))
    return groups, origins


def soot_colors(grp, origin, strength, seed):
    """Per-vertex darkening (DCG) for the damage states: smooth blotches of soot."""
    rnd = random.Random(seed)
    blobs = [((rnd.uniform(-38, 38), rnd.uniform(-64, 64)), rnd.uniform(10, 26), rnd.uniform(0.5, 1.0)) for _ in range(9)]
    out = []
    for p in grp.pos:
        x, y = p[0] + origin[0], p[1] + origin[1]
        d = 0.0
        for (bx, by), r, s in blobs:
            q = math.hypot(x - bx, y - by) / r
            if q < 1:
                d = max(d, s * (1 - q * q))
        v = 255 * (1 - strength * d)
        out.append((v, v * 0.97, v * 0.94, 255))
    return out


def texture_name(info, team):
    if info["image"] is None:
        return "JGMirvW.tga"
    return f"JGMirv{info['image']}{'g' if team else ''}.tga"


def mesh_chunk(container, grp, g, origin, damage, sorted_draw):
    info = material_info(g, grp.material)
    col = info["color"]
    # With a texture the glb colour is only a tint: EA's own models keep diffuse at 255 and take the
    # brightness from the texture, the game's light is dimmer than a glTF viewer's. So keep the hue
    # but scale the brightest channel to 255 (first test 2026-12-17: the concrete looked far too dark).
    if info["image"] is not None:
        top = max(col[:3]) or 1.0
        diffuse = tuple(c / top * 255 for c in col[:3])
    else:
        diffuse = tuple(c * 255 for c in col[:3])
    emissive = tuple(min(1.0, e) * 255 for e in info["emissive"])
    shader = w.SHADER_OPAQUE
    if info["blend"]:
        shader = w.SHADER_ALPHA_BLEND
    if grp.shaft == "SHAFTW":
        shader = bytes([7]) + shader[1:]              # depth compare ALWAYS
    attrs = 0
    if info["two_sided"] and not grp.shaft:
        attrs |= w.MESH_FLAG_TWO_SIDED
    if not grp.shaft and not info["blend"] and len(grp.tris) > 20:
        attrs |= w.MESH_FLAG_CAST_SHADOW
    if grp.team:
        diffuse = (255, 255, 255)
    vm = w.vertex_material(f"mat{grp.material}", diffuse=diffuse, emissive=emissive, opacity=col[3])
    colors = None
    if damage and not info["emissive"][1] > 0.5:
        colors = soot_colors(grp, origin, 0.55 if damage == "D" else 0.85, 7 if damage == "D" else 11)
    return w.mesh(container, grp.name, grp.pos, grp.nor, grp.uv, grp.tris, vm, shader,
                  texture_name(info, grp.team), attrs, colors, grp.sort if sorted_draw else 0)


def old_rocket_meshes(old_a2, container):
    """ROCKET and HOUSECOLOR05 of the old silo (NBNMissle_A2 bytes), renamed into our container."""
    out = []
    for c in w.parse(old_a2):
        if c.type != w.MESH:
            continue
        h = c.first(w.MESH_HEADER3)
        if w.cstr(h.data[8:24]) in ("ROCKET", "HOUSECOLOR05"):
            h.data = h.data[:24] + w.name_field(container) + h.data[40:]
            # sort level 1 like the rest of the silo (offset 56 in W3dMeshHeader3Struct)
            h.data = h.data[:56] + struct.pack("<i", 1) + h.data[60:]
            out.append((w.cstr(h.data[8:24]), c))
    return out


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def texture_bytes(g, image, team):
    if image is None:
        return pngtga.tga(8, 8, [[(255, 255, 255, 255)] * 8 for _ in range(8)])
    width, height, rows = pngtga.read_png(g.image_bytes(image)[0])
    if team:
        grey = [[(r + gg + b) / 3 for r, gg, b, _ in row] for row in rows]
        top = max(max(row) for row in grey) or 1.0
        rows = [[(round(v * 255 / top),) * 3 + (255,) for v in row] for row in grey]
    return pngtga.tga(width, height, rows)


def build_files(glb, old_a2):
    g = gltf.Glb(glb)
    groups, origins = collect(g)
    beacons = [to_game(gltf.mat_point(g.world[n], (0, 0, 0))) for n in BEACON_NODES]
    files = {}
    textures = set()
    # each hatch slides along game x (glTF z) the way the glb animates it (North to -9, South to +9)
    tracks = g.animation_tracks()
    side = {}
    for node, name in HATCH_NODES.items():
        values = tracks[node]["translation"][1]
        side[name] = math.copysign(1.0, values[-1][2] - values[0][2])

    for variant, damage in (("", None), ("D", "D"), ("E", "E")):
        for stage in ("", "_A2", "_A3"):
            container = f"JGMIRV{stage}{variant}"
            pivots = [("ROOTTRANSFORM", -1, (0, 0, 0), (0, 0, 0, 1))]
            bone_index = {"ROOTTRANSFORM": 0}
            for name in ("HATCH_N", "HATCH_S"):
                bone_index[name] = len(pivots)
                pivots.append((name, 0, origins[name], (0, 0, 0, 1)))
            bone_index["ROCKET"] = len(pivots)
            pivots.append(("ROCKET", 0, (0.0, 0.0, ROCKET_LOW), (0, 0, 0, 1)))
            pivots.append(("HC05", bone_index["ROCKET"], (0.03, -0.03, 31.0), (0, 0, 0, 1)))
            # launch bone: local x axis up, like ROCKPOS01 of the old silo
            pivots.append(("ROCKPOS01", 0, (0.0, 0.0, DECK + 2.0), (0.0, -0.7071068, 0.0, 0.7071068)))
            pivots.append(("GLOW01", 0, (0.0, 0.0, DECK - 2.0), (0, 0, 0, 1)))     # green shaft glow
            pivots.append(("STEAM01", 0, (13.5, 0.0, DECK + 1.0), (0, 0, 0, 1)))
            pivots.append(("STEAM02", 0, (-13.5, 0.0, DECK + 1.0), (0, 0, 0, 1)))
            smoke = [(-18, -50, 10), (15, -48, 12), (-30, -12, 9), (30, 14, 9), (-10, 48, 14), (18, 52, 9)]
            for i, p in enumerate(smoke):
                pivots.append((f"SMOKE{i + 1:02d}", 0, p, (0, 0, 0, 1)))
            for i, p in enumerate(beacons):
                pivots.append((f"LIGHT{i + 1:02d}", 0, (p[0], p[1], p[2] + 1.0), (0, 0, 0, 1)))

            chunks = [w.hierarchy(container, pivots)]
            subs = []
            for key in sorted(groups, key=lambda k: (groups[k].sort * -1, groups[k].name)):
                grp = groups[key]
                if not grp.tris or (grp.shaft and stage == ""):
                    continue
                info = material_info(g, grp.material)
                textures.add((texture_name(info, grp.team), info["image"], grp.team))
                # without the shaft (closed model) nothing needs the sort lists: normal drawing
                chunks.append(mesh_chunk(container, grp, g, origins.get(grp.bone, (0, 0, 0)), damage, stage != ""))
                subs.append((bone_index[grp.bone], f"{container}.{grp.name}"))
            if stage == "_A2":
                for name, c in old_rocket_meshes(old_a2, container):
                    chunks.append(c)
                    subs.append((bone_index["ROCKET"] if name == "ROCKET" else bone_index["ROCKET"] + 1, f"{container}.{name}"))
            chunks.append(w.hlod(container, container, subs))

            if stage == "_A2":
                frames = 120
                slide = [9.0 * SCALE * ease(f / 50.0) for f in range(frames)]
                rise = [(ROCKET_HIGH - ROCKET_LOW) * ease((f - 40) / 80.0) for f in range(frames)]
                chunks.append(w.animation(container, container, frames, 30, [
                    (bone_index["HATCH_N"], w.ANIM_CHANNEL_X, [v * side["HATCH_N"] for v in slide]),
                    (bone_index["HATCH_S"], w.ANIM_CHANNEL_X, [v * side["HATCH_S"] for v in slide]),
                    (bone_index["ROCKET"], w.ANIM_CHANNEL_Z, rise)]))
            elif stage == "_A3":
                frames = 60
                slide = [9.0 * SCALE * (1 - ease(f / 59.0)) for f in range(frames)]
                chunks.append(w.animation(container, container, frames, 30, [
                    (bone_index["HATCH_N"], w.ANIM_CHANNEL_X, [v * side["HATCH_N"] for v in slide]),
                    (bone_index["HATCH_S"], w.ANIM_CHANNEL_X, [v * side["HATCH_S"] for v in slide])]))
            files["Art\\W3D\\" + container + ".w3d"] = w.write(chunks)
    for name, image, team in sorted(textures, key=lambda t: t[0]):
        files["Art\\Textures\\" + name] = texture_bytes(g, image, team)
    return files


if __name__ == "__main__":
    out = build_files(sys.argv[1], open(sys.argv[2], "rb").read())
    os.makedirs(sys.argv[3], exist_ok=True)
    for name, data in sorted(out.items()):
        open(os.path.join(sys.argv[3], name.split("\\")[-1]), "wb").write(data)
        print(f"{name}  {len(data)} Byte")
