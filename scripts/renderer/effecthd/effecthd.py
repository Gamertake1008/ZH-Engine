"""HD particle textures (Aufgabe 44), same method as the HD terrain (terrainhd.py).

  (set ZH_GENERALS_DIR and ZH_ZEROHOUR_DIR to the game folders first)
  effecthd.py prep <work> <name> [<name> ...]   -> <work>/in/<base>.png (colour), <work>/in/<base>_a.png (alpha
                                                   as grey), <work>/meta.json; names like EXexplo03 (no extension)
  (run realesrgan-ncnn-vulkan -i <work>/in -o <work>/x4 -n realesrgan-x4plus, then x4/*.png -> x4bmp/*.bmp 24 bit)
  effecthd.py finish <work> <out>                -> <out>/Art/EffectsHD/<base>.dds (same DXT format: an HD level on top
                                                   of the original's levels),
                                                   <work>/vergleich/<base>.png (original enlarged | HD)

Colour: the original, enlarged (Catmull-Rom), plus only the fine detail Real-ESRGAN adds above the original's
resolution (detail transfer). Alpha: enlarged on its own, plus its detail only where the edge is already
sharp, so soft edges stay soft. Additive textures: where the original is black, the HD texture is black too.
"""
import json
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "terrainhd"))
from biglist import entries  # noqa: E402
from terrainhd import write_png, read_png, read_bmp, down2  # noqa: E402
from bcenc import encode  # noqa: E402

PAD = 8
# The game folders: ZH_GENERALS_DIR = Generals (Textures.big), ZH_ZEROHOUR_DIR = Zero Hour (TexturesZH.big).
G = os.environ.get('ZH_GENERALS_DIR', '.').rstrip('/\\') + '/'
Z = os.environ.get('ZH_ZEROHOUR_DIR', '.').rstrip('/\\') + '/'
BIGS = [G + 'Textures.big', Z + 'TexturesZH.big']  # later wins, as in the game


def find(base):
    hit = None
    for b in BIGS:
        for n, o, s in entries(b):
            if n.lower() == ('art\\textures\\' + base + '.dds').lower():
                hit = (b, o, s, n)
    return hit


def c565(c):
    r = (c >> 11) & 31; g = (c >> 5) & 63; b = c & 31
    return np.stack([(r << 3) | (r >> 2), (g << 2) | (g >> 4), (b << 3) | (b >> 2)], -1).astype(np.float32)


def decode_dds(d):
    """Top mip level as RGBA uint8, top row first."""
    h, w = struct.unpack('<II', d[12:20])
    fc = d[84:88]
    bw, bh = max(1, w // 4), max(1, h // 4)
    nb = bw * bh
    bs = 8 if fc == b'DXT1' else 16
    blk = np.frombuffer(d, np.uint8, nb * bs, 128).reshape(nb, bs)
    col = blk[:, -8:]
    c0 = col[:, 0].astype(np.uint32) | (col[:, 1].astype(np.uint32) << 8)
    c1 = col[:, 2].astype(np.uint32) | (col[:, 3].astype(np.uint32) << 8)
    idx = np.frombuffer(col[:, 4:8].tobytes(), '<u4')
    p0, p1 = c565(c0), c565(c1)
    four = (c0 > c1) | (fc != b'DXT1')
    pal = np.zeros((nb, 4, 4), np.float32)
    pal[:, 0, :3] = p0; pal[:, 1, :3] = p1; pal[:, :, 3] = 255
    pal[:, 2, :3] = np.where(four[:, None], (2 * p0 + p1) / 3, (p0 + p1) / 2)
    pal[:, 3, :3] = np.where(four[:, None], (p0 + 2 * p1) / 3, 0)
    pal[:, 3, 3] = np.where(four, 255, 0)
    sel = np.stack([(idx >> (2 * i)) & 3 for i in range(16)], 1)  # (nb, 16)
    rgba = np.take_along_axis(pal, sel[:, :, None].astype(np.int64), 1)  # (nb,16,4)
    if fc == b'DXT5':
        a0 = blk[:, 0].astype(np.float32); a1 = blk[:, 1].astype(np.float32)
        bits = np.zeros(nb, np.uint64)
        for i in range(6):
            bits |= blk[:, 2 + i].astype(np.uint64) << np.uint64(8 * i)
        apal = np.zeros((nb, 8), np.float32); apal[:, 0] = a0; apal[:, 1] = a1
        big = a0 > a1
        for i in range(1, 7):
            apal[:, 1 + i] = np.where(big, ((7 - i) * a0 + i * a1) / 7, 0)
        for i in range(1, 5):
            apal[:, 1 + i] = np.where(big, apal[:, 1 + i], ((5 - i) * a0 + i * a1) / 5)
        apal[:, 6] = np.where(big, apal[:, 6], 0); apal[:, 7] = np.where(big, apal[:, 7], 255)
        asel = np.stack([(bits >> np.uint64(3 * i)) & np.uint64(7) for i in range(16)], 1).astype(np.int64)
        rgba[:, :, 3] = np.take_along_axis(apal, asel, 1)
    elif fc == b'DXT3':
        nib = np.stack([(blk[:, i // 2] >> (4 * (i % 2))) & 15 for i in range(16)], 1)
        rgba[:, :, 3] = nib * 17
    img = rgba.reshape(bh, bw, 4, 4, 4).transpose(0, 2, 1, 3, 4).reshape(bh * 4, bw * 4, 4)
    return np.clip(np.rint(img[:h, :w]), 0, 255).astype(np.uint8), fc.decode()


def up2(a):
    """Twice the size, Catmull-Rom, edges clamped (particle textures do not tile)."""
    def axis(x, ax):
        n = x.shape[ax]
        def m(k):
            i = np.clip(np.arange(n) + k, 0, n - 1)
            return np.take(x, i, axis=ax)
        def cr(t):
            return ((-0.5 * t**3 + t**2 - 0.5 * t), (1.5 * t**3 - 2.5 * t**2 + 1), (-1.5 * t**3 + 2 * t**2 + 0.5 * t), (0.5 * t**3 - 0.5 * t**2))
        w = cr(0.75); even = w[0] * m(-2) + w[1] * m(-1) + w[2] * m(0) + w[3] * m(1)
        w = cr(0.25); odd = w[0] * m(-1) + w[1] * m(0) + w[2] * m(1) + w[3] * m(2)
        out = np.stack([even, odd], axis=ax + 1)
        shape = list(x.shape); shape[ax] = 2 * n
        return out.reshape(shape)
    return axis(axis(a, 0), 1)


def prep(work, *names):
    os.makedirs(work + '/in', exist_ok=True)
    meta = json.load(open(work + '/meta.json')) if os.path.exists(work + '/meta.json') else {}
    for base in names:
        b, o, s, n = find(base)
        f = open(b, 'rb'); f.seek(o); d = f.read(s)
        rgba, fc = decode_dds(d)
        h, w = rgba.shape[:2]
        padded = np.pad(rgba, ((PAD, PAD), (PAD, PAD), (0, 0)), mode='edge')
        write_png(f'{work}/in/{base}.png', np.ascontiguousarray(padded[:, :, :3]))
        write_png(f'{work}/in/{base}_a.png', np.ascontiguousarray(np.repeat(padded[:, :, 3:], 3, 2)))
        meta[base] = {'w': w, 'h': h, 'format': fc, 'source': b.split('/')[-1]}
    json.dump(meta, open(work + '/meta.json', 'w'), indent=1)
    print(len(names), 'Texturen vorbereitet')


def esr2(work, name, m):
    x4 = read_bmp(f'{work}/x4bmp/{name}.bmp').astype(np.float32)
    H, W = x4.shape[:2]
    assert (H, W) == (4 * (m['h'] + 2 * PAD), 4 * (m['w'] + 2 * PAD)), (name, x4.shape)
    return x4.reshape(H // 2, 2, W // 2, 2, 3).mean(axis=(1, 3))


def finish(work, out):
    meta = json.load(open(work + '/meta.json'))
    dest = out + '/Art/EffectsHD'
    os.makedirs(dest, exist_ok=True); os.makedirs(work + '/vergleich', exist_ok=True)
    for base, m in meta.items():
        orig = read_png(f'{work}/in/{base}.png').astype(np.float32)
        orig_a = read_png(f'{work}/in/{base}_a.png').astype(np.float32)[:, :, :1]
        esr = esr2(work, base, m)
        esr_a = esr2(work, base + '_a', m)[:, :, :1]
        rgb = up2(orig) + (esr - up2(down2(esr)))
        # Additive textures are drawn with black as "nothing": keep black exactly where the original
        # (enlarged) is black, and fade the added detail in over the first few brightness steps.
        base_rgb = up2(orig)
        lum = base_rgb.max(axis=2, keepdims=True)
        rgb = np.where(lum <= 0.5, 0.0, base_rgb + np.clip(lum / 8.0, 0, 1) * (rgb - base_rgb))
        # Alpha: its own detail only where the original edge is already sharp (local contrast),
        # so soft smoke edges stay soft.
        a_up = up2(orig_a)
        a_det = esr_a - up2(down2(esr_a))
        gy, gx = np.gradient(a_up[:, :, 0])
        sharp = np.clip((np.hypot(gx, gy) - 8.0) / 24.0, 0, 1)[:, :, None]
        a = np.where(a_up <= 0.5, 0.0, a_up + sharp * a_det)
        if m['format'] == 'DXT1':
            a = np.where(orig_a.max() >= 255 and orig_a.min() >= 255, 255.0, a)
        sl = (slice(2 * PAD, 2 * PAD + 2 * m['h']), slice(2 * PAD, 2 * PAD + 2 * m['w']))
        rgb = np.clip(np.rint(rgb[sl]), 0, 255).astype(np.uint8)
        a = np.clip(np.rint(a[sl]), 0, 255).astype(np.uint8)
        # DDS: the new HD level on top, then every level of the original file unchanged, so from the usual
        # distance the game shows exactly the original (the original mips stay the shipped ones).
        b_, o_, s_, n_ = find(base)
        f = open(b_, 'rb'); f.seek(o_); d = f.read(s_)
        top = encode(np.concatenate([rgb, a], 2), m['format'])
        hdr = bytearray(d[:128])
        h0, w0, mips = struct.unpack('<II', hdr[12:20]) + struct.unpack('<I', hdr[28:32])
        assert (h0, w0) == (m['h'], m['w'])
        hdr[12:20] = struct.pack('<II', 2 * h0, 2 * w0)
        hdr[20:24] = struct.pack('<I', len(top))
        hdr[28:32] = struct.pack('<I', max(mips, 1) + 1)
        flags, = struct.unpack('<I', hdr[8:12]); hdr[8:12] = struct.pack('<I', flags | 0x20000 | 0x80000)  # MIPMAPCOUNT, LINEARSIZE
        caps, = struct.unpack('<I', hdr[108:112]); hdr[108:112] = struct.pack('<I', caps | 0x400008)  # COMPLEX, MIPMAP
        open(f'{dest}/{base}.dds', 'wb').write(bytes(hdr) + top + d[128:])
        # comparison: original pixel-doubled | original Catmull-Rom | HD, on black (as additive) and alpha below
        o = orig[PAD:PAD + m['h'], PAD:PAD + m['w']]
        near = np.repeat(np.repeat(o, 2, 0), 2, 1)
        cr = np.clip(np.rint(up2(orig)[sl]), 0, 255)
        row1 = np.concatenate([near, cr, rgb.astype(np.float32)], 1)
        oa = orig_a[PAD:PAD + m['h'], PAD:PAD + m['w']]
        row2 = np.concatenate([np.repeat(np.repeat(oa, 2, 0), 2, 1), np.clip(np.rint(a_up[sl]), 0, 255), a.astype(np.float32)], 1)
        cmp_img = np.concatenate([row1, np.repeat(row2, 3, 2)], 0)
        write_png(f'{work}/vergleich/{base}.png', np.ascontiguousarray(cmp_img.astype(np.uint8)))
    print(len(meta), 'HD-Texturen geschrieben nach', dest)


if __name__ == '__main__':
    {'prep': prep, 'finish': finish}[sys.argv[1]](*sys.argv[2:])
