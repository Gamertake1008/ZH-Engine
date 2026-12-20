"""Content pass on effect textures (try-out): fire hotter with more structure, smoke more billowy.
  aufwerten.py <hd dir> <out png>  - previews for the textures below (current HD | reworked), full and small."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from effecthd import decode_dds
from terrainhd import write_png

def blur(a, s):
    r = int(3 * s) + 1; x = np.arange(-r, r + 1); k = np.exp(-x * x / (2 * s * s)); k /= k.sum()
    p = np.pad(a, [(r, r), (r, r)] + [(0, 0)] * (a.ndim - 2), mode='edge')
    p = np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 0, p)
    return np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 1, p)

def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

def fire(rgba):
    """Additive fire/explosion: local contrast (billows), hot core (yellow-white), deep red edges; black stays black."""
    c = rgba[:, :, :3].astype(float) / 255; n = c.shape[0]
    lum = c.max(2)
    c2 = np.clip(c + 0.9 * (c - blur(c, n / 24)), 0, 1)              # structure of the flames
    l2 = c2.max(2)
    ramp = np.stack([np.clip(l2 * 1.6, 0, 1), np.clip(l2 * 1.5 - 0.25, 0, 1) ** 1.2, np.clip(l2 * 2 - 1.15, 0, 1)], 2)
    hue_keep = np.clip(c2 / np.maximum(l2[:, :, None], 1e-4), 0, 1) * l2[:, :, None]
    out = 0.55 * ramp + 0.45 * hue_keep
    out = c + (out - c) * smoothstep(0.06, 0.3, lum)[:, :, None]       # dark parts (near-black ground) untouched
    r = rgba.copy(); r[:, :, :3] = np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8); return r

def fire_neutral(rgba):
    """Additive explosion tinted by its particle systems (also blue, green, purple): structure and a brighter
    core, the colour itself unchanged; black stays black."""
    c = rgba[:, :, :3].astype(float) / 255; n = c.shape[0]
    lum = c.max(2)
    c2 = np.clip(c + 0.9 * (c - blur(c, n / 24)), 0, 1)
    l2 = c2.max(2)[:, :, None]
    core = 0.55 * smoothstep(0.45, 0.95, l2)
    out = c2 + core * (l2 - c2)                     # the brightest parts towards neutral white-ish, hue kept elsewhere
    out = np.clip(out * (1 + 0.35 * smoothstep(0.3, 0.9, l2)), 0, 1)
    out *= smoothstep(0.0, 0.06, lum)[:, :, None]
    r = rgba.copy(); r[:, :, :3] = np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8); return r

def fire_structure(rgba):
    """Already bright fireballs: only the structure of the billows, no brighter core (else they blow out white)."""
    c = rgba[:, :, :3].astype(float) / 255; n = c.shape[0]
    lum = c.max(2)
    c2 = np.clip(c + 0.7 * (c - blur(c, n / 24)), 0, 1)
    out = c + (c2 - c) * smoothstep(0.06, 0.3, lum)[:, :, None]
    r = rgba.copy(); r[:, :, :3] = np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8); return r

DARK = float(__import__('os').environ.get('ZH_FIRE_DARK', '0.45'))  # brightness of the flame stream textures (user: 45 %)

def fire_darker(rgba):
    """Flame stream (many additive particles on top of each other, glow on): structure only, darker (DARK),
    so the stream keeps its orange instead of blowing out white."""
    r = fire_structure(rgba)
    r[:, :, :3] = (r[:, :, :3].astype(float) * DARK + 0.5).astype(np.uint8); return r

def fire_darker_warm(rgba):
    """Warm flame (only tinted warm): the fire colours, darker (DARK)."""
    r = fire(rgba)
    r[:, :, :3] = (r[:, :, :3].astype(float) * DARK + 0.5).astype(np.uint8); return r

def smoke(rgba):
    """Alpha smoke: billows in alpha, light from above (lighter tops, darker bottoms), soft edge kept."""
    c = rgba[:, :, :3].astype(float) / 255; a = rgba[:, :, 3].astype(float) / 255; n = a.shape[0]
    a2 = np.clip(a + 0.8 * (a - blur(a, n / 20)), 0, 1) * smoothstep(0.0, 0.08, a)
    a2 = np.minimum(a2, np.clip(a * 1.6, 0, 1))                          # never grow past the original's edge much
    h = blur(a, n / 30); gy = np.zeros_like(h); gy[1:-1] = h[2:] - h[:-2]  # down = positive
    shade = np.clip(1 - 6 * gy, 0.6, 1.35)[:, :, None]
    c2 = np.clip((c + 0.6 * (c - blur(c, n / 20))) * shade, 0, 1)
    r = rgba.copy(); r[:, :, :3] = (c2 * 255 + 0.5).astype(np.uint8); r[:, :, 3] = (a2 * 255 + 0.5).astype(np.uint8); return r


def beam(rgba):
    """Laser beam noise (particle cannon, EXNoise02, grey, coloured by the beam): sharper energy strands,
    darker gaps, so the overlapping beam cylinders show threads instead of adding up to a flat glow."""
    c = rgba[:, :, :3].astype(float) / 255; n = c.shape[0]
    lum = c.mean(2)
    detail = lum - blur(lum, n / 40)
    v = np.clip(smoothstep(0.12, 0.9, lum) + 1.2 * detail, 0, 1) ** 1.25
    r = rgba.copy(); r[:, :, :3] = (np.repeat(v[:, :, None], 3, 2) * 255 + 0.5).astype(np.uint8); return r


def building(rgba):
    """Building texture (superweapon buildings, HD level): crisper fine detail, more local contrast for metal
    and concrete (clarity), a little more colour (warning stripes, rust); alpha (house colour) unchanged."""
    c = rgba[:, :, :3].astype(float) / 255; n = c.shape[0]
    fine = c - blur(c, max(1.0, n / 256))
    mid = c - blur(c, n / 48)
    c2 = c + 0.5 * fine + 0.35 * mid
    l = c2.mean(2, keepdims=True); c2 = l + 1.15 * (c2 - l)
    r = rgba.copy(); r[:, :, :3] = (np.clip(c2, 0, 1) * 255 + 0.5).astype(np.uint8); return r


def building_strong(rgba):
    """Building texture, stronger: like building(), with more structure on metal and concrete and the
    warning colours (yellow, orange, red: stripes, markings, rust) clearly stronger; greys stay grey."""
    c = rgba[:, :, :3].astype(float) / 255; n = c.shape[0]
    fine = c - blur(c, max(1.0, n / 256))
    mid = c - blur(c, n / 48)
    c2 = c + 0.7 * fine + 0.6 * mid
    l = c2.mean(2, keepdims=True)
    sat = (c.max(2) - c.min(2))[:, :, None]                       # how coloured the original is
    warm = np.clip((c[:, :, :1] - c[:, :, 2:3]) * 3, 0, 1)        # red/yellow over blue
    gain = 1.1 + 0.5 * smoothstep(0.08, 0.3, sat) * warm
    c2 = l + gain * (c2 - l)
    r = rgba.copy(); r[:, :, :3] = (np.clip(c2, 0, 1) * 255 + 0.5).astype(np.uint8); return r

TEX = [('EXexplo03', fire_neutral, 'add'), ('EXFire01', fire, 'add'), ('EXSmokNew1', smoke, 'alpha'), ('EXCloud01', smoke, 'alpha')]

def show(rgba, mode, size):
    k = max(1, rgba.shape[0] // size); img = rgba.reshape(size, k, size, k, 4).mean((1, 3)) if k > 1 else rgba.astype(float)
    if img.shape[0] < size: r = size // img.shape[0]; img = np.repeat(np.repeat(img, r, 0), r, 1)
    if mode == 'add': return img[:, :, :3]
    bg = np.full(img.shape[:2] + (3,), 120.0); bg[: img.shape[0] // 2] = 170           # sky over ground
    a = img[:, :, 3:] / 255; return img[:, :, :3] * a + bg * (1 - a)

if __name__ == '__main__':
    hd, outp = sys.argv[1], sys.argv[2]; rows = []
    for name, fn, mode in TEX:
        cur, _ = decode_dds(open(os.path.join(hd, name + '.dds'), 'rb').read())
        new = fn(cur)
        np.save(os.path.join(os.path.dirname(outp), name + '-neu.npy'), new)
        cells = [show(cur, mode, 256), show(new, mode, 256), show(cur, mode, 64), show(new, mode, 64)]
        cells[2] = np.pad(cells[2], ((0, 192), (0, 0), (0, 0))); cells[3] = np.pad(cells[3], ((0, 192), (0, 0), (0, 0)))
        sep = np.full((256, 6, 3), 90.0)
        rows.append(np.concatenate([cells[0], sep, cells[1], sep, cells[2], sep, cells[3]], 1))
        rows.append(np.full((6, rows[-1].shape[1], 3), 90.0))
    write_png(outp, np.ascontiguousarray(np.clip(np.concatenate(rows, 0), 0, 255).astype(np.uint8)))
