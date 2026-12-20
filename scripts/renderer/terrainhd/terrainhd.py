"""HD terrain textures (Etappe 3b Weg 2): Art/TerrainHD for the HD terrain atlas
(WorldHeightMap::readTilesHd). Each texture at twice the size: the original enlarged
(Catmull-Rom), plus only the detail Real-ESRGAN adds above the original's resolution
(Real-ESRGAN alone smooths the photographic sand and dirt away).

  terrainhd.py prep <Terrain.big> <work>     run for the base game's Terrain.big, then TerrainZH.big
                                             -> <work>/in/*.png (padded by wrapping), <work>/meta.json
  realesrgan-ncnn-vulkan -i <work>/in -o <work>/x4 -n realesrgan-x4plus -f png
      (v0.2.5.0, realesrgan-ncnn-vulkan-20220424-windows.zip,
       SHA256 abc02804e17982a3be33675e4d471e91ea374e65b70167abc09e31acb412802d)
  <work>/x4/*.png -> <work>/x4bmp/*.bmp, 24 bit (e.g. System.Drawing)
  terrainhd.py finish <work> <out>           -> <out>/Art/TerrainHD/<name>.tga
  bigpack.py <out> TerrainHDZH.big           -> the archive to ship next to the game's .big files

The TGA rows stay in the file's own order (the engine reads them raw).
"""
import json
import os
import struct
import sys
import zlib

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from biglist import entries  # noqa: E402

PAD = 16  # source pixels of wrap-around on every side


def decode_tga(d):
    idl, cmt, typ = d[0], d[1], d[2]
    w, h = struct.unpack('<HH', d[12:16])
    bpp = d[16] // 8
    assert cmt == 0 and typ in (2, 10) and bpp in (3, 4), (typ, bpp)
    pos = 18 + idl
    n = w * h
    if typ == 2:
        px = np.frombuffer(d, np.uint8, n * bpp, pos).reshape(h, w, bpp)
    else:
        out = bytearray()
        while len(out) < n * bpp:
            f = d[pos]; pos += 1
            c = (f & 0x7f) + 1
            if f & 0x80:
                out += d[pos:pos + bpp] * c; pos += bpp
            else:
                out += d[pos:pos + c * bpp]; pos += c * bpp
        px = np.frombuffer(bytes(out[:n * bpp]), np.uint8).reshape(h, w, bpp)
    return w, h, d[17], px[:, :, :3]  # BGR


def write_png(p, rgb):
    h, w, _ = rgb.shape
    raw = b''.join(b'\0' + rgb[y].tobytes() for y in range(h))
    ch = lambda t, x: struct.pack('>I', len(x)) + t + x + struct.pack('>I', zlib.crc32(t + x) & 0xffffffff)
    open(p, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
                        + ch(b'IDAT', zlib.compress(raw, 6)) + ch(b'IEND', b''))


def read_png(p):
    d = open(p, 'rb').read()
    assert d[:8] == b'\x89PNG\r\n\x1a\n'
    pos = 8; idat = b''; w = h = 0; ct = 0
    while pos < len(d):
        ln, = struct.unpack('>I', d[pos:pos + 4]); t = d[pos + 4:pos + 8]; x = d[pos + 8:pos + 8 + ln]
        if t == b'IHDR':
            w, h, bd, ct = struct.unpack('>IIBB', x[:10]); assert bd == 8 and ct in (2, 6)
        elif t == b'IDAT':
            idat += x
        pos += 12 + ln
    ch = 3 if ct == 2 else 4
    raw = zlib.decompress(idat); stride = w * ch
    img = np.zeros((h, stride), np.uint8); prev = np.zeros(stride, np.int32)
    p0 = 0
    for y in range(h):
        f = raw[p0]; line = np.frombuffer(raw, np.uint8, stride, p0 + 1).astype(np.int32); p0 += 1 + stride
        if f == 0:
            cur = line
        elif f == 2:
            cur = (line + prev) & 255
        else:  # 1 sub, 3 avg, 4 paeth: per pixel
            cur = np.zeros(stride, np.int32)
            for i in range(stride):
                a = cur[i - ch] if i >= ch else 0; b = prev[i]; c = prev[i - ch] if i >= ch else 0
                if f == 1: pr = a
                elif f == 3: pr = (a + b) >> 1
                else:
                    pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                    pr = a if pa <= pb and pa <= pc else (b if pb <= pc else c)
                cur[i] = (line[i] + pr) & 255
        img[y] = cur; prev = cur
    return img.reshape(h, w, ch)[:, :, :3]


def read_bmp(p):
    d = open(p, 'rb').read()
    off, = struct.unpack('<I', d[10:14]); w, h = struct.unpack('<ii', d[18:26]); bpp, = struct.unpack('<H', d[28:30])
    assert bpp == 24, (p, bpp)
    stride = (w * 3 + 3) & ~3
    a = np.frombuffer(d, np.uint8, stride * abs(h), off).reshape(abs(h), stride)[:, :w * 3].reshape(abs(h), w, 3)
    if h > 0:
        a = a[::-1]
    return a[:, :, ::-1]  # RGB, top row first


DETAIL = 1.0


def down2(a):
    h, w = a.shape[:2]
    return a.reshape(h // 2, 2, w // 2, 2, -1).mean(axis=(1, 3))


def up2(a):
    """Twice the size, Catmull-Rom; output pixel centres at (i - 0.5) / 2 + ... as a texture
    sampler places them, the edges wrapping around."""
    def axis(x, ax):
        n = x.shape[ax]
        m = lambda k: np.roll(x, -k, axis=ax)
        # output 2i lies at i - 0.25, 2i+1 at i + 0.25 (source pixel units)
        def cr(t):
            return ((-0.5 * t**3 + t**2 - 0.5 * t), (1.5 * t**3 - 2.5 * t**2 + 1), (-1.5 * t**3 + 2 * t**2 + 0.5 * t), (0.5 * t**3 - 0.5 * t**2))
        w = cr(0.75)  # between i-1 and i, at 0.75
        even = w[0] * m(-2) + w[1] * m(-1) + w[2] * m(0) + w[3] * m(1)
        w = cr(0.25)  # between i and i+1, at 0.25
        odd = w[0] * m(-1) + w[1] * m(0) + w[2] * m(1) + w[3] * m(2)
        out = np.stack([even, odd], axis=ax + 1)
        shape = list(x.shape); shape[ax] = 2 * n
        return out.reshape(shape)
    return axis(axis(a, 0), 1)


def prep(big, work):
    os.makedirs(work + '/in', exist_ok=True)
    meta = json.load(open(work + '/meta.json')) if os.path.exists(work + '/meta.json') else {}
    f = open(big, 'rb')
    for name, off, size in entries(big):
        if not name.lower().endswith('.tga'):
            continue
        f.seek(off); d = f.read(size)
        w, h, flags, bgr = decode_tga(d)
        base = name.split('\\')[-1][:-4]
        padded = np.pad(bgr[:, :, ::-1], ((PAD, PAD), (PAD, PAD), (0, 0)), mode='wrap')
        write_png(f'{work}/in/{base}.png', np.ascontiguousarray(padded))
        meta[base] = {'file': name.split('\\')[-1], 'w': w, 'h': h, 'flags': flags}
    json.dump(meta, open(work + '/meta.json', 'w'), indent=1)
    print(len(meta), 'Texturen vorbereitet')


def finish(work, out):
    meta = json.load(open(work + '/meta.json'))
    dest = out + '/Art/TerrainHD'
    os.makedirs(dest, exist_ok=True)
    for base, m in meta.items():
        x4 = read_bmp(f'{work}/x4bmp/{base}.bmp').astype(np.float32)
        H, W = x4.shape[:2]
        assert (H, W) == (4 * (m['h'] + 2 * PAD), 4 * (m['w'] + 2 * PAD)), (base, x4.shape)
        esr = x4.reshape(H // 2, 2, W // 2, 2, 3).mean(axis=(1, 3))
        orig = read_png(f'{work}/in/{base}.png').astype(np.float32)
        # Detail transfer: the original, enlarged, plus only what Real-ESRGAN adds above the
        # original's resolution. Colours, contrast and grain stay the original's.
        detail = esr - up2(down2(esr))
        x2 = up2(orig) + DETAIL * detail
        x2 = x2[2 * PAD:2 * PAD + 2 * m['h'], 2 * PAD:2 * PAD + 2 * m['w']]
        bgr = np.clip(np.rint(x2), 0, 255).astype(np.uint8)[:, :, ::-1]
        hdr = struct.pack('<BBB5sHHHHBB', 0, 0, 2, b'\0' * 5, 0, 0, 2 * m['w'], 2 * m['h'], 24, m['flags'] & 0x30)
        open(f"{dest}/{m['file']}", 'wb').write(hdr + np.ascontiguousarray(bgr).tobytes())
    print(len(meta), 'HD-Texturen geschrieben nach', dest)


if __name__ == '__main__':
    {'prep': prep, 'finish': finish}[sys.argv[1]](*sys.argv[2:])
