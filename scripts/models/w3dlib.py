"""Reads and writes W3D model files (Westwood 3D, the model format of Generals / Zero Hour).

Why: new models (for example a glTF from a 3D tool) must become W3D files the engine can load.
There is no exporter for current tools, so this module reads the original files (to learn how
the game's models are built: bones, meshes, materials, animations) and writes new ones.

The layout follows Core/Libraries/Source/WWVegas/WW3D2/w3d_file.h exactly:
  - every chunk is <uint32 type><uint32 size> + data; bit 31 of size marks a chunk whose data
    are sub-chunks;
  - names are fixed 16-byte fields (W3D_NAME_LEN), HLod sub-object names 32 bytes;
  - all numbers little endian.

Usage (dump): python w3dlib.py <file.w3d> [...]
"""

import struct
import sys

SUB = 0x80000000
NAME_LEN = 16

# Chunk types (w3d_file.h).
MESH = 0x000
VERTICES = 0x002
VERTEX_NORMALS = 0x003
MESH_USER_TEXT = 0x00C
VERTEX_INFLUENCES = 0x00E
MESH_HEADER3 = 0x01F
TRIANGLES = 0x020
VERTEX_SHADE_INDICES = 0x022
MATERIAL_INFO = 0x028
SHADERS = 0x029
VERTEX_MATERIALS = 0x02A
VERTEX_MATERIAL = 0x02B
VERTEX_MATERIAL_NAME = 0x02C
VERTEX_MATERIAL_INFO = 0x02D
VERTEX_MAPPER_ARGS0 = 0x02E
VERTEX_MAPPER_ARGS1 = 0x02F
TEXTURES = 0x030
TEXTURE = 0x031
TEXTURE_NAME = 0x032
TEXTURE_INFO = 0x033
MATERIAL_PASS = 0x038
VERTEX_MATERIAL_IDS = 0x039
SHADER_IDS = 0x03A
DCG = 0x03B
DIG = 0x03C
SCG = 0x03E
TEXTURE_STAGE = 0x048
TEXTURE_IDS = 0x049
STAGE_TEXCOORDS = 0x04A
PER_FACE_TEXCOORD_IDS = 0x04B
AABTREE = 0x090
AABTREE_HEADER = 0x091
AABTREE_POLYINDICES = 0x092
AABTREE_NODES = 0x093
HIERARCHY = 0x100
HIERARCHY_HEADER = 0x101
PIVOTS = 0x102
PIVOT_FIXUPS = 0x103
ANIMATION = 0x200
ANIMATION_HEADER = 0x201
ANIMATION_CHANNEL = 0x202
BIT_CHANNEL = 0x203
COMPRESSED_ANIMATION = 0x280
COMPRESSED_ANIMATION_HEADER = 0x281
COMPRESSED_ANIMATION_CHANNEL = 0x282
COMPRESSED_BIT_CHANNEL = 0x283
HMODEL = 0x300
HLOD = 0x700
HLOD_HEADER = 0x701
HLOD_LOD_ARRAY = 0x702
HLOD_SUB_OBJECT_ARRAY_HEADER = 0x703
HLOD_SUB_OBJECT = 0x704
HLOD_AGGREGATE_ARRAY = 0x705
HLOD_PROXY_ARRAY = 0x706
BOX = 0x740
NULL_OBJECT = 0x750

NAMES = {v: k for k, v in globals().items() if isinstance(v, int) and k.isupper() and k not in ("SUB", "NAME_LEN")}

# Channel types of W3dAnimChannelStruct.Flags.
ANIM_CHANNEL_X, ANIM_CHANNEL_Y, ANIM_CHANNEL_Z, ANIM_CHANNEL_XR, ANIM_CHANNEL_YR, ANIM_CHANNEL_ZR, ANIM_CHANNEL_Q = range(7)

# Mesh attribute flags.
MESH_FLAG_HIDDEN = 0x00001000
MESH_FLAG_TWO_SIDED = 0x00002000
MESH_FLAG_CAST_SHADOW = 0x00008000
MESH_FLAG_GEOMETRY_TYPE_SKIN = 0x00020000
MESH_FLAG_GEOMETRY_TYPE_MASK = 0x00FF0000


def cstr(raw):
    return raw.split(b"\0", 1)[0].decode("latin-1")


def name_field(text, length=NAME_LEN):
    raw = text.encode("latin-1")
    if len(raw) >= length:
        raise ValueError(f"name too long for W3D ({length - 1} characters max): {text!r}")
    return raw + b"\0" * (length - len(raw))


class Chunk:
    """One chunk: type, raw data (leaf) or list of sub-chunks (container)."""

    def __init__(self, ctype, data=b"", children=None):
        self.type = ctype
        self.data = data
        self.children = children

    @property
    def is_container(self):
        return self.children is not None

    def find(self, ctype):
        return [c for c in (self.children or []) if c.type == ctype]

    def first(self, ctype):
        found = self.find(ctype)
        return found[0] if found else None

    def to_bytes(self):
        if self.children is not None:
            body = b"".join(c.to_bytes() for c in self.children)
            return struct.pack("<II", self.type, len(body) | SUB) + body
        return struct.pack("<II", self.type, len(self.data)) + self.data


def parse(data, start=0, end=None):
    """Parses chunks in data[start:end] into a list of Chunk."""
    end = len(data) if end is None else end
    out = []
    pos = start
    while pos + 8 <= end:
        ctype, size = struct.unpack_from("<II", data, pos)
        body = size & ~SUB
        cstart = pos + 8
        if cstart + body > end:
            raise ValueError(f"chunk 0x{ctype:x} at {pos} runs past its parent ({cstart + body} > {end})")
        if size & SUB:
            out.append(Chunk(ctype, children=parse(data, cstart, cstart + body)))
        else:
            out.append(Chunk(ctype, data[cstart:cstart + body]))
        pos = cstart + body
    return out


def write(chunks):
    return b"".join(c.to_bytes() for c in chunks)


# ---------------------------------------------------------------------------------------------
# Decoding helpers for the dump
# ---------------------------------------------------------------------------------------------

def mesh_header(chunk):
    d = chunk.data
    version, attrs = struct.unpack_from("<II", d, 0)
    mesh, container = cstr(d[8:24]), cstr(d[24:40])
    tris, verts, mats, damage, sort, prelit, future, vch, fch = struct.unpack_from("<IIIIiIIII", d, 40)
    bmin = struct.unpack_from("<3f", d, 76)
    bmax = struct.unpack_from("<3f", d, 88)
    sph = struct.unpack_from("<4f", d, 100)
    return dict(version=version, attrs=attrs, mesh=mesh, container=container, tris=tris, verts=verts,
                mats=mats, sort=sort, vch=vch, fch=fch, min=bmin, max=bmax, sphere=sph)


def pivots(chunk):
    d = chunk.data
    out = []
    for o in range(0, len(d), 60):
        name = cstr(d[o:o + 16])
        parent, = struct.unpack_from("<I", d, o + 16)
        t = struct.unpack_from("<3f", d, o + 20)
        e = struct.unpack_from("<3f", d, o + 32)
        q = struct.unpack_from("<4f", d, o + 44)
        out.append(dict(name=name, parent=-1 if parent == 0xFFFFFFFF else parent, t=t, euler=e, q=q))
    return out


def dump(path):
    data = open(path, "rb").read()
    for top in parse(data):
        tname = NAMES.get(top.type, hex(top.type))
        if top.type == MESH:
            h = mesh_header(top.first(MESH_HEADER3))
            flags = []
            if h["attrs"] & MESH_FLAG_HIDDEN: flags.append("hidden")
            if h["attrs"] & MESH_FLAG_TWO_SIDED: flags.append("two-sided")
            if h["attrs"] & MESH_FLAG_CAST_SHADOW: flags.append("shadow")
            if h["attrs"] & MESH_FLAG_GEOMETRY_TYPE_MASK: flags.append(f"geo{(h['attrs'] >> 16) & 0xff}")
            texs = []
            t = top.first(TEXTURES)
            if t:
                texs = [cstr(x.first(TEXTURE_NAME).data) for x in t.find(TEXTURE)]
            vms = []
            v = top.first(VERTEX_MATERIALS)
            if v:
                for vm in v.find(VERTEX_MATERIAL):
                    n = vm.first(VERTEX_MATERIAL_NAME)
                    info = vm.first(VERTEX_MATERIAL_INFO).data
                    attrs, = struct.unpack_from("<I", info, 0)
                    amb, dif, spe, emi = (tuple(info[4 + 4 * i:7 + 4 * i]) for i in range(4))
                    shin, opa, tra = struct.unpack_from("<3f", info, 20)
                    args = [cstr(c.data) for c in vm.children if c.type in (VERTEX_MAPPER_ARGS0, VERTEX_MAPPER_ARGS1)]
                    vms.append(f"{cstr(n.data) if n else '?'} a={attrs:#x} dif={dif} emi={emi} opa={opa:g}{' args=' + repr(args) if args else ''}")
            shaders = []
            s = top.first(SHADERS)
            if s:
                for o in range(0, len(s.data), 16):
                    b = s.data[o:o + 16]
                    shaders.append(f"dc{b[0]} dm{b[1]} src{b[7]} dst{b[3]} pg{b[5]} sg{b[6]} tex{b[8]} dcf{b[9]} at{b[12]}")
            passes = len(top.find(MATERIAL_PASS))
            stages = [len(p.find(TEXTURE_STAGE)) for p in top.find(MATERIAL_PASS)]
            has_aab = top.first(AABTREE) is not None
            extra = [NAMES.get(c.type, hex(c.type)) for c in top.children if c.type not in (MESH_HEADER3, VERTICES, VERTEX_NORMALS, TRIANGLES, VERTEX_SHADE_INDICES, MATERIAL_INFO, SHADERS, VERTEX_MATERIALS, TEXTURES, MATERIAL_PASS, AABTREE)]
            print(f"MESH {h['container']}.{h['mesh']} tris={h['tris']} verts={h['verts']} sort={h['sort']} {','.join(flags)} "
                  f"min={tuple(round(x, 1) for x in h['min'])} max={tuple(round(x, 1) for x in h['max'])} passes={passes} stages={stages} aab={has_aab} extra={extra}")
            print(f"     tex={texs}")
            for x in vms:
                print(f"     vm {x}")
            for x in shaders:
                print(f"     sh {x}")
        elif top.type == HIERARCHY:
            hd = top.first(HIERARCHY_HEADER).data
            print(f"HIERARCHY {cstr(hd[4:20])} pivots={struct.unpack_from('<I', hd, 20)[0]}")
            for i, p in enumerate(pivots(top.first(PIVOTS))):
                print(f"     {i:3} {p['name']:16} parent={p['parent']:3} t={tuple(round(x, 2) for x in p['t'])} q={tuple(round(x, 3) for x in p['q'])}")
        elif top.type == HLOD:
            hd = top.first(HLOD_HEADER).data
            print(f"HLOD {cstr(hd[8:24])} htree={cstr(hd[24:40])} lods={struct.unpack_from('<I', hd, 4)[0]}")
            for arr in top.children:
                if arr.type in (HLOD_LOD_ARRAY, HLOD_AGGREGATE_ARRAY, HLOD_PROXY_ARRAY):
                    ah = arr.first(HLOD_SUB_OBJECT_ARRAY_HEADER).data
                    cnt, maxsz = struct.unpack_from("<If", ah, 0)
                    print(f"   {NAMES[arr.type]} count={cnt} maxscreen={maxsz:g}")
                    for so in arr.find(HLOD_SUB_OBJECT):
                        bone, = struct.unpack_from("<I", so.data, 0)
                        print(f"      bone {bone:3} {cstr(so.data[4:36])}")
        elif top.type in (ANIMATION, COMPRESSED_ANIMATION):
            hdr = top.children[0].data
            name, htree = cstr(hdr[4:20]), cstr(hdr[20:36])
            frames, = struct.unpack_from("<I", hdr, 36)
            rate = struct.unpack_from("<I" if top.type == ANIMATION else "<H", hdr, 40)[0]
            chans = []
            for c in top.children[1:]:
                if c.type == ANIMATION_CHANNEL:
                    first, last, vlen, flags, piv = struct.unpack_from("<5H", c.data, 0)
                    chans.append(f"p{piv}:{'X Y Z XR YR ZR Q'.split()[flags]}[{first}-{last}]")
                elif c.type == BIT_CHANNEL:
                    first, last, flags, piv = struct.unpack_from("<4H", c.data, 0)
                    chans.append(f"p{piv}:vis[{first}-{last}]")
                else:
                    chans.append(NAMES.get(c.type, hex(c.type)))
            print(f"{NAMES[top.type]} {name} htree={htree} frames={frames} rate={rate} channels={len(chans)}")
            print("     " + " ".join(chans))
        elif top.type == BOX:
            d = top.data
            print(f"BOX {cstr(d[8:40])} attrs={struct.unpack_from('<I', d, 4)[0]:#x} center={struct.unpack_from('<3f', d, 44)} extent={struct.unpack_from('<3f', d, 56)}")
        else:
            print(tname, len(top.to_bytes()))


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print("=====", p)
        dump(p)


# ---------------------------------------------------------------------------------------------
# Writing
# ---------------------------------------------------------------------------------------------

def vec3(v):
    return struct.pack("<3f", *v)


# Shader presets (W3dShaderStruct bytes, order: DepthCompare DepthMask ColorMask DestBlend FogFunc
# PriGradient SecGradient SrcBlend Texturing DetailColorFunc DetailAlphaFunc ShaderPreset AlphaTest
# PostDetailColorFunc PostDetailAlphaFunc pad). Values from w3d_file.h; OPAQUE matches the
# original building meshes byte for byte.
SHADER_OPAQUE = bytes([3, 1, 0, 0, 0, 1, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0])
SHADER_ALPHA_TEST = bytes([3, 1, 0, 0, 0, 1, 0, 1, 1, 0, 0, 0, 1, 0, 0, 0])
SHADER_ALPHA_BLEND = bytes([3, 0, 0, 5, 0, 1, 0, 2, 1, 0, 0, 0, 0, 0, 0, 0])
SHADER_ADDITIVE = bytes([3, 0, 0, 1, 0, 1, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0])


def vertex_material(name, diffuse=(255, 255, 255), emissive=(0, 0, 0), ambient=(255, 255, 255),
                    specular=(0, 0, 0), opacity=1.0, attrs=0, shininess=1.0):
    info = struct.pack("<I", attrs)
    for c in (ambient, diffuse, specular, emissive):
        info += bytes(int(max(0, min(255, round(x)))) for x in c) + b"\0"
    info += struct.pack("<3f", shininess, opacity, 0.0)
    return Chunk(VERTEX_MATERIAL, children=[Chunk(VERTEX_MATERIAL_NAME, name.encode("latin-1") + b"\0"),
                                           Chunk(VERTEX_MATERIAL_INFO, info)])


def mesh(container, name, positions, normals, uvs, tris, vmat, shader=SHADER_OPAQUE, texture=None,
         attrs=0, colors=None, sort=0, bones=None):
    """One W3D mesh with one vertex material, one shader and at most one texture (all faces).

    positions/normals: (x, y, z) per vertex in the mesh's own (bone) space; uvs: (u, v), Direct3D
    orientation (v down); tris: (a, b, c) counter-clockwise seen from the front (W3D convention);
    bones: optional bone index per vertex, makes the mesh a skin; positions and normals are then in the space
    of that bone (as in the original infantry models);
    colors: optional (r, g, b, a) 0..255 per vertex, written as DCG (diffuse colour, multiplied).
    """
    nv, nt = len(positions), len(tris)
    if nv > 65535:
        raise ValueError(f"{name}: {nv} vertices, more than 16-bit indices allow")
    mn = tuple(min(p[i] for p in positions) for i in range(3))
    mx = tuple(max(p[i] for p in positions) for i in range(3))
    center = tuple((mn[i] + mx[i]) / 2 for i in range(3))
    radius = max(sum((p[i] - center[i]) ** 2 for i in range(3)) for p in positions) ** 0.5
    if bones is not None:
        attrs |= MESH_FLAG_GEOMETRY_TYPE_SKIN
    header = struct.pack("<II", 0x40002, attrs) + name_field(name) + name_field(container)
    header += struct.pack("<IIIIiIIII", nt, nv, 1, 0, sort, 0, 0, 3 if bones is None else 0x13, 1)
    header += vec3(mn) + vec3(mx) + vec3(center) + struct.pack("<f", radius)
    tri_data = b""
    for a, b, c in tris:
        pa, pb, pc = positions[a], positions[b], positions[c]
        e1 = [pb[i] - pa[i] for i in range(3)]
        e2 = [pc[i] - pa[i] for i in range(3)]
        n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]]
        length = sum(x * x for x in n) ** 0.5 or 1.0
        n = [x / length for x in n]
        tri_data += struct.pack("<4I4f", a, b, c, 0, n[0], n[1], n[2], sum(n[i] * pa[i] for i in range(3)))
    children = [
        Chunk(MESH_HEADER3, header),
        Chunk(VERTICES, b"".join(vec3(p) for p in positions)),
        Chunk(VERTEX_NORMALS, b"".join(vec3(n) for n in normals)),
        Chunk(TRIANGLES, tri_data),
    ]
    if bones is not None:
        children.append(Chunk(VERTEX_INFLUENCES, b"".join(struct.pack("<4H", b, 0, 0, 0) for b in bones)))
    children += [
        Chunk(VERTEX_SHADE_INDICES, struct.pack(f"<{nv}I", *range(nv))),
        Chunk(MATERIAL_INFO, struct.pack("<4I", 1, 1, 1, 1 if texture else 0)),
        Chunk(VERTEX_MATERIALS, children=[vmat]),
        Chunk(SHADERS, shader),
    ]
    if texture:
        children.append(Chunk(TEXTURES, children=[Chunk(TEXTURE, children=[Chunk(TEXTURE_NAME, texture.encode("latin-1") + b"\0")])]))
    mpass = [Chunk(VERTEX_MATERIAL_IDS, struct.pack("<I", 0)), Chunk(SHADER_IDS, struct.pack("<I", 0))]
    if colors is not None:
        mpass.append(Chunk(DCG, b"".join(bytes(int(max(0, min(255, round(x)))) for x in c) for c in colors)))
    if texture:
        mpass.append(Chunk(TEXTURE_STAGE, children=[Chunk(TEXTURE_IDS, struct.pack("<I", 0)),
                                                    Chunk(STAGE_TEXCOORDS, b"".join(struct.pack("<2f", *uv) for uv in uvs))]))
    children.append(Chunk(MATERIAL_PASS, children=mpass))
    return Chunk(MESH, children=children)


def hierarchy(name, pivots_list):
    """pivots_list: [(name, parent index or -1, translation, quaternion (x, y, z, w))]."""
    hdr = struct.pack("<I", 0x40001) + name_field(name) + struct.pack("<I", len(pivots_list)) + vec3((0, 0, 0))
    data = b""
    for pname, parent, t, q in pivots_list:
        data += name_field(pname) + struct.pack("<I", 0xFFFFFFFF if parent < 0 else parent) + vec3(t) + vec3((0, 0, 0)) + struct.pack("<4f", *q)
    return Chunk(HIERARCHY, children=[Chunk(HIERARCHY_HEADER, hdr), Chunk(PIVOTS, data)])


def hlod(name, htree, subobjects):
    """subobjects: [(bone index, 'CONTAINER.MESH')]."""
    hdr = struct.pack("<II", 0x10000, 1) + name_field(name) + name_field(htree)
    arr = [Chunk(HLOD_SUB_OBJECT_ARRAY_HEADER, struct.pack("<If", len(subobjects), 3.4028234663852886e38))]
    for bone, full in subobjects:
        arr.append(Chunk(HLOD_SUB_OBJECT, struct.pack("<I", bone) + name_field(full, NAME_LEN * 2)))
    return Chunk(HLOD, children=[Chunk(HLOD_HEADER, hdr), Chunk(HLOD_LOD_ARRAY, children=arr)])


def animation(name, htree, frames, rate, channels):
    """channels: [(pivot, kind, values)] with kind one of ANIM_CHANNEL_X/Y/Z (one float per frame,
    an offset from the pivot's base translation) or ANIM_CHANNEL_Q (x, y, z, w per frame)."""
    out = [Chunk(ANIMATION_HEADER, struct.pack("<I", 0x40001) + name_field(name) + name_field(htree) + struct.pack("<II", frames, rate))]
    for pivot, kind, values in channels:
        vlen = 4 if kind == ANIM_CHANNEL_Q else 1
        flat = [x for v in values for x in (v if vlen > 1 else (v,))]
        data = struct.pack("<6H", 0, len(values) - 1, vlen, kind, pivot, 0) + struct.pack(f"<{len(flat)}f", *flat)
        out.append(Chunk(ANIMATION_CHANNEL, data))
    return Chunk(ANIMATION, children=out)
