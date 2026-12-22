"""Model textures in four times the size (256 -> 1024), for ModelleHDZH.big.

  (set ZH_GENERALS_DIR and ZH_ZEROHOUR_DIR to the game folders first)
  modell4.py prep <work> <list.txt>      -> <work>/in/<base>.png, <base>_a.png (only with alpha), <work>/meta.json
  realesrgan-ncnn-vulkan -i <work>/in -o <work>/x4 -n realesrgan-x4plus -f png
  modell4.py finish <work> <out> [n/m]   -> <out>/Art/EffectsHD/<base>.dds, <work>/vergleich/<base>.png
                                            (n/m: only part n of m, to run several at once)

Colour: a mix of two pictures with the same brightness and colour as the original: the original enlarged plus
the fine detail of Real-ESRGAN (keeps the grain), and Real-ESRGAN itself (clean lines, no DXT blocks).
Alpha (cut-outs, house colour): enlarged, with the detail only at sharp edges; fully opaque and fully clear
texels of the original stay so inside.
Textures that repeat are found by their edges (left matches right, top matches bottom) and enlarged across the
edge, so no seam shows. Levels: 4x and 2x new, below them the original levels, so from far away nothing changes.
list.txt: one name per line, name=fn runs a function of aufwerten.py over the new picture.
"""
import json, os, struct, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'terrainhd'))
from effecthd import find, decode_dds, up2
from terrainhd import write_png, down2
from bcenc_fast import encode, read_png
PAD = 16
INVENTED = (1.15, 1.7)   # local contrast against the original's: from here on the original is used, only made larger
MIX = 0.6   # part of Real-ESRGAN's own picture; the rest is the original plus its fine detail


def read_list(p):
    out = {}
    for l in open(p, encoding='utf-8'):
        l = l.split('#')[0].strip()
        if l:
            n, _, fn = l.partition('='); out[n.strip().lower()] = fn.strip()
    return out


def wraps(a, axis):
    """Does the picture go on over its edge? The step across the edge is like the steps inside."""
    a = np.moveaxis(a.astype(np.float32), axis, 0)
    inside = np.abs(np.diff(a, axis=0)).mean()
    return bool(np.abs(a[0] - a[-1]).mean() <= 1.5 * inside + 1.0)


def pad(a, wx, wy):
    a = np.pad(a, ((PAD, PAD), (0, 0), (0, 0)), mode='wrap' if wy else 'edge')
    return np.pad(a, ((0, 0), (PAD, PAD), (0, 0)), mode='wrap' if wx else 'edge')


def prep(work, lst):
    os.makedirs(work + '/in', exist_ok=True); meta = {}
    for base, fn in read_list(lst).items():
        hit = find(base)
        if not hit: print('fehlt:', base); continue
        b, o, s, _ = hit
        f = open(b, 'rb'); f.seek(o); rgba, fc = decode_dds(f.read(s)); f.close()
        wx, wy = wraps(rgba, 1), wraps(rgba, 0)
        p = pad(rgba, wx, wy); alpha = bool(rgba[:, :, 3].min() < 255)
        write_png(f'{work}/in/{base}.png', np.ascontiguousarray(p[:, :, :3]))
        if alpha: write_png(f'{work}/in/{base}_a.png', np.ascontiguousarray(np.repeat(p[:, :, 3:], 3, 2)))
        meta[base] = dict(w=rgba.shape[1], h=rgba.shape[0], format=fc, wx=wx, wy=wy, alpha=alpha, fn=fn)
    json.dump(meta, open(work + '/meta.json', 'w'), indent=1); print(len(meta), 'Texturen')


up4 = lambda a: up2(up2(a))
down4 = lambda a: down2(down2(a))


def soft(a):
    for ax in (0, 1):
        i = np.arange(a.shape[ax]); t = 0
        for k, w in ((-2, 1), (-1, 4), (0, 6), (1, 4), (2, 1)): t = t + w / 16 * np.take(a, np.clip(i + k, 0, len(i) - 1), axis=ax)
        a = t
    return a


def invented(o, low):
    """0 where the upscaled picture, made small again, is as calm as the original, 1 where it shows
    patterns (stripes, scribbles) on a surface that is smooth in the original."""
    g = lambda a: (a @ np.array([0.3, 0.59, 0.11], np.float32))[:, :, None]
    O, L = g(o), g(low); O = O - soft(soft(O)); L = L - soft(soft(L)); b = lambda a: np.sqrt(soft(soft(a * a)))
    return soft(np.clip((b(L) / (b(O) + 2) - INVENTED[0]) / (INVENTED[1] - INVENTED[0]), 0, 1))


def make(work, base, m, mix=MIX):
    o = read_png(f'{work}/in/{base}.png')[:, :, :3].astype(np.float32); e = read_png(f'{work}/x4/{base}.png')[:, :, :3].astype(np.float32)
    assert e.shape[:2] == (4 * o.shape[0], 4 * o.shape[1]), base
    lowe = down4(e)
    detail = up4(o) + (e - up4(lowe)); clean = e + up4(soft(o - lowe))
    rgb = (1 - mix) * detail + mix * clean
    w = np.clip(up4(invented(o, lowe)), 0, 1); rgb = (1 - w) * rgb + w * up4(o)
    if m['alpha']:
        oa = read_png(f'{work}/in/{base}_a.png')[:, :, :1].astype(np.float32); ea = read_png(f'{work}/x4/{base}_a.png')[:, :, :1].astype(np.float32)
        a = up4(oa); gy, gx = np.gradient(a[:, :, 0])
        sharp = np.clip((np.hypot(gx, gy) - 4) / 12, 0, 1)[:, :, None]
        a = a + sharp * (ea - a)
    else: a = np.full(rgb.shape[:2] + (1,), 255.0, np.float32)
    c = slice(4 * PAD, -4 * PAD)
    return np.clip(np.rint(np.concatenate([rgb, a], 2)[c, c]), 0, 255).astype(np.uint8), o[PAD:-PAD, PAD:-PAD]


def finish(work, out, part='0/1'):
    meta = json.load(open(work + '/meta.json')); n, k = map(int, part.split('/'))
    dest = out + '/Art/EffectsHD'; os.makedirs(dest, exist_ok=True)
    for base in sorted(meta, key=lambda b: -meta[b]['w'] * meta[b]['h'])[n::k]:
        m = meta[base]; img, o = make(work, base, m)
        if m['fn']:
            import aufwerten
            img = getattr(aufwerten, m['fn'])(img)
        b_, o_, s_, _ = find(base); f = open(b_, 'rb'); f.seek(o_); d = f.read(s_); f.close()
        half = np.clip(np.rint(down2(img.astype(np.float32))), 0, 255).astype(np.uint8)
        top = encode(img, m['format']); mid = encode(half, m['format'])
        hdr = bytearray(d[:128]); mips, = struct.unpack('<I', hdr[28:32])
        hdr[12:20] = struct.pack('<II', 4 * m['h'], 4 * m['w']); hdr[20:24] = struct.pack('<I', len(top)); hdr[28:32] = struct.pack('<I', max(mips, 1) + 2)
        fl, = struct.unpack('<I', hdr[8:12]); hdr[8:12] = struct.pack('<I', fl | 0xA0000)
        cp, = struct.unpack('<I', hdr[108:112]); hdr[108:112] = struct.pack('<I', cp | 0x400008)
        open(f'{dest}/{base}.dds', 'wb').write(bytes(hdr) + top + mid + d[128:])
    print('Teil', part, 'fertig')


if __name__ == '__main__':
    {'prep': prep, 'finish': finish}[sys.argv[1]](*sys.argv[2:])
