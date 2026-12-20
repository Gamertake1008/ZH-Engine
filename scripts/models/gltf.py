"""Minimal glTF 2.0 binary (.glb) reader in pure Python (no numpy needed).

Reads what a model export needs: the node tree with world matrices, triangle primitives
(positions, normals, first texture coordinates), materials (base colour, texture, texture
transform, emissive, alpha mode, double sided), embedded images and translation/rotation
animations. Used by glb2w3d.py.
"""

import json
import math
import struct

COMPONENT = {5120: ("b", 1), 5121: ("B", 1), 5122: ("h", 2), 5123: ("H", 2), 5125: ("I", 4), 5126: ("f", 4)}
COUNT = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def mat_identity():
    return [[1.0 if r == c else 0.0 for c in range(4)] for r in range(4)]


def mat_mul(a, b):
    return [[sum(a[r][k] * b[k][c] for k in range(4)) for c in range(4)] for r in range(4)]


def mat_trs(t=(0, 0, 0), q=(0, 0, 0, 1), s=(1, 1, 1)):
    x, y, z, w = q
    r = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
         [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
         [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    return [[r[0][0] * s[0], r[0][1] * s[1], r[0][2] * s[2], t[0]],
            [r[1][0] * s[0], r[1][1] * s[1], r[1][2] * s[2], t[1]],
            [r[2][0] * s[0], r[2][1] * s[1], r[2][2] * s[2], t[2]],
            [0.0, 0.0, 0.0, 1.0]]


def mat_point(m, p):
    return tuple(m[r][0] * p[0] + m[r][1] * p[1] + m[r][2] * p[2] + m[r][3] for r in range(3))


def mat_normal(m, n):
    """Transforms a normal with the inverse transpose of the upper 3x3 (handles uneven scale)."""
    a = [[m[r][c] for c in range(3)] for r in range(3)]
    det = (a[0][0] * (a[1][1] * a[2][2] - a[1][2] * a[2][1]) - a[0][1] * (a[1][0] * a[2][2] - a[1][2] * a[2][0])
           + a[0][2] * (a[1][0] * a[2][1] - a[1][1] * a[2][0]))
    cof = [[(a[(r + 1) % 3][(c + 1) % 3] * a[(r + 2) % 3][(c + 2) % 3] - a[(r + 1) % 3][(c + 2) % 3] * a[(r + 2) % 3][(c + 1) % 3]) for c in range(3)] for r in range(3)]
    v = tuple(cof[r][0] * n[0] + cof[r][1] * n[1] + cof[r][2] * n[2] for r in range(3))
    if det < 0:
        v = tuple(-x for x in v)
    length = math.sqrt(sum(x * x for x in v)) or 1.0
    return tuple(x / length for x in v)


def mat_inverse_rigid(m):
    """Inverse of a rotation+translation(+uniform scale) matrix."""
    r = [[m[c][r] for c in range(3)] for r in range(3)]
    sx = sum(m[k][0] ** 2 for k in range(3))
    r = [[x / sx for x in row] for row in r]
    t = [-(r[i][0] * m[0][3] + r[i][1] * m[1][3] + r[i][2] * m[2][3]) for i in range(3)]
    return [r[0] + [t[0]], r[1] + [t[1]], r[2] + [t[2]], [0.0, 0.0, 0.0, 1.0]]


class Glb:
    def __init__(self, path):
        data = open(path, "rb").read()
        magic, version, length = struct.unpack_from("<4sII", data, 0)
        if magic != b"glTF" or version != 2:
            raise SystemExit(f"keine glTF-2-Binaerdatei: {path}")
        pos = 12
        self.json = None
        self.bin = b""
        while pos < length:
            clen, ctype = struct.unpack_from("<I4s", data, pos)
            body = data[pos + 8:pos + 8 + clen]
            if ctype == b"JSON":
                self.json = json.loads(body)
            elif ctype == b"BIN\0":
                self.bin = body
            pos += 8 + clen
        j = self.json
        self.nodes = j.get("nodes", [])
        self.parent = {}
        for i, n in enumerate(self.nodes):
            for c in n.get("children", []):
                self.parent[c] = i
        self.local = [self._local(n) for n in self.nodes]
        self.world = [None] * len(self.nodes)
        for i in range(len(self.nodes)):
            self._world(i)

    def _local(self, n):
        if "matrix" in n:
            m = n["matrix"]
            return [[m[c * 4 + r] for c in range(4)] for r in range(4)]
        return mat_trs(n.get("translation", (0, 0, 0)), n.get("rotation", (0, 0, 0, 1)), n.get("scale", (1, 1, 1)))

    def _world(self, i):
        if self.world[i] is None:
            p = self.parent.get(i)
            self.world[i] = self.local[i] if p is None else mat_mul(self._world(p), self.local[i])
        return self.world[i]

    def ancestors(self, i):
        out = [i]
        while i in self.parent:
            i = self.parent[i]
            out.append(i)
        return out

    def accessor(self, index):
        a = self.json["accessors"][index]
        bv = self.json["bufferViews"][a["bufferView"]]
        fmt, size = COMPONENT[a["componentType"]]
        n = COUNT[a["type"]]
        stride = bv.get("byteStride", size * n)
        base = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        out = []
        for k in range(a["count"]):
            vals = struct.unpack_from("<" + fmt * n, self.bin, base + k * stride)
            if a.get("normalized"):
                top = float((1 << (8 * size - (1 if fmt.islower() else 0))) - 1)
                vals = tuple(max(v / top, -1.0) for v in vals)
            out.append(vals if n > 1 else vals[0])
        return out

    def image_bytes(self, index):
        im = self.json["images"][index]
        bv = self.json["bufferViews"][im["bufferView"]]
        o = bv.get("byteOffset", 0)
        return self.bin[o:o + bv["byteLength"]], im.get("mimeType")

    def primitives(self, node_index):
        """Yields (material index, [(pos, normal, uv)] per corner, triangle list) of a mesh node."""
        n = self.nodes[node_index]
        if "mesh" not in n:
            return
        for p in self.json["meshes"][n["mesh"]]["primitives"]:
            if p.get("mode", 4) != 4:
                continue
            at = p["attributes"]
            pos = self.accessor(at["POSITION"])
            nor = self.accessor(at["NORMAL"]) if "NORMAL" in at else None
            uv = self.accessor(at["TEXCOORD_0"]) if "TEXCOORD_0" in at else None
            idx = self.accessor(p["indices"]) if "indices" in p else list(range(len(pos)))
            tris = [tuple(idx[k:k + 3]) for k in range(0, len(idx) - 2, 3)]
            verts = [(pos[k], nor[k] if nor else None, uv[k] if uv else (0.0, 0.0)) for k in range(len(pos))]
            yield p.get("material"), verts, tris

    def animation_tracks(self, anim_index=0):
        """Returns {node: {path: (times, values)}} of one animation."""
        a = self.json["animations"][anim_index]
        out = {}
        for c in a["channels"]:
            s = a["samplers"][c["sampler"]]
            out.setdefault(c["target"]["node"], {})[c["target"]["path"]] = (self.accessor(s["input"]), self.accessor(s["output"]), s.get("interpolation", "LINEAR"))
        return out
