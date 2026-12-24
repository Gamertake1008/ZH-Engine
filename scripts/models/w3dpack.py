"""Packed W3D files: detailed models take an eighth of the space. The game unpacks them when it loads a model
(Core/Libraries/Source/WWVegas/WW3D2/packedw3d.cpp; the format is described in packedw3d.h).

    from w3dpack import pack, unpack      pack(bytes of a W3D file) -> bytes, unpack(...) -> bytes of a W3D file
    py w3dpack.py <in.big> <out.big>      packs every W3D file of a BIG archive (own models only, never EA data)

Lossy, but far below what can be seen: positions and texture coordinates keep 16 bits between the smallest and
the largest value of their mesh (a tank: 0.001 world units), normals 16 bits per octahedral coordinate.
Only an exe that knows the format can load the result: release both together.
"""
import struct
import sys
import zlib

import numpy as np

MAGIC = b'JGW1'
VERTICES, NORMALS, TRIANGLES, SHADE_INDICES, STAGE_TEXCOORDS = 2, 3, 0x20, 0x22, 0x4A
MESH, MATERIAL_PASS, TEXTURE_STAGE = 0, 0x38, 0x48


def _column(a):
    d = np.diff(a.astype(np.int64), prepend=0).astype(np.uint16).astype(np.int16).astype(np.int32)
    code = ((d << 1) ^ (d >> 15)).astype(np.uint16)
    return (code & 255).astype(np.uint8).tobytes() + (code >> 8).astype(np.uint8).tobytes()


def _points(kind, data, n):
    p = np.frombuffer(data, '<f4').reshape(-1, n)
    low, high = p.min(0), p.max(0)
    if not np.isfinite(p).all():
        return None
    span = np.maximum(high.astype(float) - low, 1e-30)
    q = np.clip(np.rint((p.astype(float) - low) / span * 65535), 0, 65535)
    return struct.pack('<BI', kind, len(p)) + low.tobytes() + high.tobytes() + b''.join(_column(q[:, i]) for i in range(n))


def _normals(data):
    n = np.frombuffer(data, '<f4').reshape(-1, 3).astype(float)
    if not np.isfinite(n).all() or (np.abs(n).sum(1) < 1e-6).any():
        return None
    n = n / np.abs(n).sum(1, keepdims=True)
    xy = n[:, :2].copy()
    under = n[:, 2] < 0
    xy[under] = ((1 - np.abs(xy[:, ::-1])) * np.where(xy >= 0, 1, -1))[under]
    q = np.clip(np.rint((xy + 1) * 32767), 0, 65534)
    return struct.pack('<BI', 2, len(n)) + _column(q[:, 0]) + _column(q[:, 1])


def _triangles(data):
    t = np.frombuffer(data, '<u4').reshape(-1, 8)
    if t[:, 3].any() or (t[:, :3] > 65535).any():
        return None
    return struct.pack('<BI', 3, len(t)) + b''.join(_column(t[:, i]) for i in range(3))


def _counting(data):
    v = np.frombuffer(data, '<u4')
    return struct.pack('<BI', 5, len(v)) if (v == np.arange(len(v))).all() else None


def pack(w3d):
    records, raw = [], []

    def flush():
        if raw:
            joined = b''.join(raw)
            records.append(struct.pack('<BI', 0, len(joined)) + joined)
            raw.clear()

    def walk(start, end, inside):
        o = start
        while o < end:
            kind, length = struct.unpack_from('<II', w3d, o)
            a, z = o + 8, o + 8 + (length & 0x7FFFFFFF)
            if z > end:
                raise ValueError('damaged W3D file')
            raw.append(w3d[o:a])
            packed = None
            # Everything but meshes stays as it is (chunk numbers mean other things elsewhere).
            if inside is None and kind == MESH or inside == MESH and kind == MATERIAL_PASS or inside == MATERIAL_PASS and kind == TEXTURE_STAGE:
                walk(a, z, kind)
                o = z
                continue
            if inside == MESH and z > a:
                packed = {VERTICES: lambda d: _points(1, d, 3), NORMALS: _normals, TRIANGLES: _triangles,
                          SHADE_INDICES: _counting}.get(kind, lambda d: None)(w3d[a:z])
            elif inside == TEXTURE_STAGE and kind == STAGE_TEXCOORDS and z > a:
                packed = _points(4, w3d[a:z], 2)
            if packed is None:
                raw.append(w3d[a:z])
            else:
                flush()
                records.append(packed)
            o = z

    walk(0, len(w3d), None)
    flush()
    body = b''.join(records)
    return MAGIC + struct.pack('<II', len(w3d), len(body)) + zlib.compress(body, 9)


def unpack(data):
    """The same as the game does (for tools and tests). Files that are not packed come back as they are."""
    if data[:4] != MAGIC:
        return data
    size, length = struct.unpack_from('<II', data, 4)
    b = zlib.decompress(data[12:])
    assert len(b) == length
    out, o, points = [], 0, None

    def column(n):
        nonlocal o
        code = np.frombuffer(b, np.uint8, n, o).astype(np.uint32) | np.frombuffer(b, np.uint8, n, o + n).astype(np.uint32) << 8
        o += 2 * n
        d = (code >> 1).astype(np.int64) ^ -(code & 1).astype(np.int64)
        return (np.cumsum(d) & 0xFFFF).astype(np.uint16)

    while o < length:
        kind, n = struct.unpack_from('<BI', b, o)
        o += 5
        if kind == 0:
            out.append(b[o:o + n])
            o += n
        elif kind in (1, 4):
            k = 3 if kind == 1 else 2
            low, high = np.frombuffer(b, '<f4', k, o), np.frombuffer(b, '<f4', k, o + 4 * k)
            o += 8 * k
            p = np.stack([low[i] + (high[i] - low[i]) / np.float32(65535) * column(n).astype(np.float32) for i in range(k)], 1).astype('<f4')
            points = p if kind == 1 else points
            out.append(p.tobytes())
        elif kind == 2:
            xy = np.stack([column(n), column(n)], 1) / 32767.0 - 1
            z = 1 - np.abs(xy).sum(1)
            f = np.where((z < 0)[:, None], (1 - np.abs(xy[:, ::-1])) * np.where(xy >= 0, 1, -1), xy)
            v = np.concatenate([f, z[:, None]], 1)
            out.append((v / np.linalg.norm(v, axis=1, keepdims=True)).astype('<f4').tobytes())
        elif kind == 3:
            t = np.stack([column(n) for _ in range(3)], 1).astype('<u4')
            a, e, f = (points[t[:, i]].astype(float) for i in range(3))
            v = np.cross(e - a, f - a)
            v = v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-30)
            row = np.zeros((n, 8), '<u4')
            row[:, :3] = t
            row[:, 4:7] = v.astype('<f4').view('<u4')
            row[:, 7] = (v * a).sum(1).astype('<f4').view('<u4')
            out.append(row.tobytes())
        elif kind == 5:
            out.append(np.arange(n, dtype='<u4').tobytes())
        else:
            raise ValueError(f'unknown record {kind}')
    out = b''.join(out)
    assert len(out) == size
    return out


def _pack_file(item):
    name, data = item
    return name, pack(data) if name.lower().endswith('.w3d') and data[:4] != MAGIC else data


def read_big(path):
    b = open(path, 'rb').read()
    n = struct.unpack_from('>I', b, 8)[0]
    out, o = [], 16
    for _ in range(n):
        off, size = struct.unpack_from('>II', b, o)
        e = b.index(b'\0', o + 8)
        out.append((b[o + 8:e].decode('latin-1'), b[off:off + size]))
        o = e + 1
    return out


def write_big(path, files):
    start = 16 + sum(9 + len(n) for n, _ in files)
    with open(path, 'wb') as f:
        f.write(b'BIGF' + struct.pack('<I', start + sum(len(d) for _, d in files)) + struct.pack('>II', len(files), start))
        off = start
        for n, d in files:
            f.write(struct.pack('>II', off, len(d)) + n.encode('latin-1') + b'\0')
            off += len(d)
        for _, d in files:
            f.write(d)


def pack_all(files, workers=8):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(workers) as pool:
        return list(pool.map(_pack_file, files, chunksize=4))


if __name__ == '__main__':
    source = read_big(sys.argv[1])
    packed = pack_all(source)
    write_big(sys.argv[2], packed)
    print(f'{sys.argv[2]}: {len(packed)} files, {sum(len(d) for _, d in source) / 1e6:.1f} -> {sum(len(d) for _, d in packed) / 1e6:.1f} MB')
