"""HD scorch marks (Grafik B8): EXScorch01 at 1024x1024 instead of 256x256.

  (set ZH_GENERALS_DIR and ZH_ZEROHOUR_DIR to the game folders first)
  brandflecken.py prep <work>                  -> <work>/in/alpha.png (the original's alpha as grey)
  realesrgan-ncnn-vulkan -i <work>/in -o <work>/x4 -n realesrgan-x4plus -f png
  brandflecken.py finish <work> <out dir> [preview.png]   -> <out dir>/exscorch01.dds (DXT5, all levels)

The game draws a scorch mark from one atlas (W3DScorch, ScorchTextureClass "EXScorch01.tga"; with
HdEffects the file system takes Art/EffectsHD/exscorch01.dds first): mark k (0..8) lies in the cell
starting at (k % 3, k / 3) * 1.5 of a quarter of the texture, one quarter wide, clamped. Used are marks
0..3 (TerrainScorch RANDOM, SCORCH_1..4, the particle cannon); mark 4 (SHADOW_SCORCH) only by name,
mark 5 (cracks) by no one. The layout stays, every cell four times the size.
Marks 6..8 were empty; they are now three craters (Grafik B12, FXList::doCrater lays them with the scorch
of an explosion): a dark bowl, lit on one side and in shadow on the other, a raised rim of thrown-up earth
and rays of ejecta with clods fading outwards. Drawn here, no original; without the HD file they stay empty.

The original's colour is near black everywhere; its shape is all in the alpha. So: the alpha enlarged
by Real-ESRGAN (crisp splatter, specks, grainy edge instead of a blur), then colour and coverage from it:
soot that lets the ground show through (at most about 88 %, broken up by fine grain), scorched brown
where it thins out, a crust of slightly lighter and darker plates with thin dark cracks in places, and a
faint brown halo of scorched ground around each mark. Everything fades out before a cell's border.

The file replaces Art/EffectsHD/EXScorch01.dds in EffectsHDZH.big (the colleague's earlier one has 512);
another .big with the same name does not win over it, the file inside EffectsHDZH.big must be swapped.
"""
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "terrainhd"))
from effecthd import find, decode_dds  # noqa: E402
from bcenc import encode  # noqa: E402
from terrainhd import read_png, write_png  # noqa: E402

N = 256          # one cell at 1024
SIZE = 1024


def original():
    big, off, size, _ = find('exscorch01')
    with open(big, 'rb') as f:
        f.seek(off); d = f.read(size)
    o, fc = decode_dds(d)
    assert fc == 'DXT5' and o.shape[:2] == (256, 256)
    return o, d


def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def blur(a, s):
    r = int(3 * s) + 1; x = np.arange(-r, r + 1); k = np.exp(-x * x / (2 * s * s)); k /= k.sum()
    p = np.pad(a, r)
    p = np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 0, p)
    return np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 1, p)


def grain(seed):
    """Fine noise 0..1 in two scales, fixed seed."""
    rng = np.random.default_rng(seed)
    g = blur(rng.random((SIZE, SIZE)), 0.8) * 0.6 + blur(rng.random((SIZE, SIZE)), 3.0) * 0.4
    g = (g - g.mean()) / (g.std() * 4) + 0.5
    return np.clip(g, 0, 1)


def voronoi(seed, cell, warp=0.0):
    """Jittered-grid Voronoi over the atlas: distance to the nearest point minus to the second
    (small = on a crack between two plates) and a random shade per plate."""
    rng = np.random.default_rng(seed)
    n = SIZE // cell
    pts = (np.mgrid[0:n, 0:n].transpose(1, 2, 0) + 0.15 + 0.7 * rng.random((n, n, 2))) * cell
    shade = rng.random((n, n))
    yy, xx = np.mgrid[0:SIZE, 0:SIZE] + 0.5
    if warp:
        wy = blur(rng.random((SIZE, SIZE)) - 0.5, cell * 0.25); wx = blur(rng.random((SIZE, SIZE)) - 0.5, cell * 0.25)
        yy = yy + wy / np.abs(wy).max() * warp * cell; xx = xx + wx / np.abs(wx).max() * warp * cell
    cy = np.floor(yy / cell).astype(int); cx = np.floor(xx / cell).astype(int)
    d1 = np.full((SIZE, SIZE), 1e9); d2 = np.full((SIZE, SIZE), 1e9); sh = np.zeros((SIZE, SIZE))
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            gy = np.clip(cy + dy, 0, n - 1); gx = np.clip(cx + dx, 0, n - 1)
            p = pts[gy, gx]
            d = np.hypot(yy - p[..., 0], xx - p[..., 1])
            closer = d < d1
            d2 = np.where(closer, d1, np.minimum(d2, d)); sh = np.where(closer, shade[gy, gx], sh); d1 = np.minimum(d1, d)
    return d2 - d1, sh


def crater(seed, g):
    """One crater cell (N x N): colour and alpha. Light from the upper left of the cell."""
    rng = np.random.default_rng(seed)
    y, x = (np.mgrid[0:N, 0:N] + 0.5) / N * 2 - 1
    r = np.hypot(x, y); ang = np.arctan2(y, x)
    # an uneven outline: a few low harmonics of the angle
    wob = sum(rng.uniform(0.02, 0.05) / k * np.cos(k * ang + rng.uniform(0, 6.3)) for k in range(2, 7))
    re = r * (1 + wob)
    bowl = rng.uniform(0.34, 0.40); rim = bowl + 0.07
    # height: a bowl, a raised rim, a little lumpy earth around
    h = np.where(re < bowl, -0.20 * (1 - (re / bowl) ** 2), 0.0)
    h = h + 0.10 * np.exp(-((re - rim) / 0.06) ** 2)
    lumps = blur(rng.random((N, N)) - 0.5, 3.0); lumps /= np.abs(lumps).max()
    h = h + 0.012 * lumps * sstep(0.9, 0.2, re)
    gy, gx = np.gradient(h, 2.0 / N)
    nz = 1 / np.sqrt(gx * gx + gy * gy + 1)
    L = np.array([-0.6, -0.5, 0.62]); L /= np.linalg.norm(L)
    lit = (-gx * L[0] - gy * L[1] + L[2]) * nz
    shade = np.clip(1.0 + 1.3 * (lit - L[2]), 0.4, 1.5)
    # rays of ejecta: noise along the angle, wider and narrower
    nray = 40
    rv = rng.random(nray + 1); rv[-1] = rv[0]
    rays = sstep(0.4, 1.0, np.interp((ang + np.pi) / (2 * np.pi) * nray, np.arange(nray + 1), rv))
    # clods: few, of different size, mostly near the rim
    clods = np.zeros((N, N))
    for _ in range(70):
        a0 = rng.uniform(-np.pi, np.pi); d0 = rim + abs(rng.normal(0, 0.14)); s0 = rng.uniform(0.008, 0.022)
        cx0, cy0 = d0 * np.cos(a0), d0 * np.sin(a0)
        clods = np.maximum(clods, sstep(s0, s0 * 0.4, np.hypot(x - cx0, y - cy0)))
    soil = np.array([0.34, 0.27, 0.19]); dark = np.array([0.22, 0.175, 0.13]); dust = np.array([0.56, 0.47, 0.34])
    inside = sstep(bowl * 0.95, bowl * 0.35, re)[..., None]
    col = soil * (1 - inside) + dark * inside
    # the crest of the rim thrown-up light earth, outside it darker soil (the scorch's soot shows through)
    crest = np.exp(-((re - rim) / 0.05) ** 2)[..., None]
    out = sstep(rim - 0.02, rim + 0.08, re)[..., None]
    col = col * (1 - out) + soil * out
    col = col * (1 - crest * 0.8) + dust * crest * 0.8
    col = col * shade[..., None] * (0.82 + 0.36 * g[..., None])
    clodcol = np.array([0.20, 0.16, 0.12]) * (0.8 + 0.5 * np.clip(shade, 0, 1.2))[..., None]
    col = col * (1 - clods[..., None]) + clodcol * clods[..., None]
    a_body = sstep(rim + 0.09, rim - 0.01, re) * 0.96
    a_ej = sstep(0.8, rim, re) * (0.05 + 0.35 * rays) * (0.75 + 0.25 * g)
    alpha = np.maximum(np.maximum(a_body, a_ej), clods * 0.95)
    window = sstep(0.97, 0.88, np.maximum(np.abs(x), np.abs(y)))
    return np.clip(col, 0, 1), alpha * window


def prep(work):
    o, _ = original()
    os.makedirs(work + '/in', exist_ok=True)
    write_png(work + '/in/alpha.png', np.ascontiguousarray(np.repeat(o[:, :, 3:], 3, 2)))


def finish(work, out, preview=None):
    o, d = original()
    a = read_png(work + '/x4/alpha.png')[:, :, 0].astype(np.float64) / 255
    assert a.shape == (SIZE, SIZE)
    a = np.clip((a - 0.02) / 0.98, 0, 1)
    # cells: everything fades out before the border of each 256 cell
    y, x = (np.mgrid[0:N, 0:N] + 0.5) / N * 2 - 1
    window = sstep(0.97, 0.88, np.maximum(np.abs(x), np.abs(y)))
    cellmask = np.zeros((SIZE, SIZE))
    for k in range(6):
        c, r = k % 3, k // 3
        cellmask[384 * r:384 * r + N, 384 * c:384 * c + N] = window
    g = grain(7)
    # warp the plates a little with the grain, so the cracks are not straight lines
    edge, plate = voronoi(5, 26, 0.35)
    edge2, _ = voronoi(6, 11, 0.35)
    rng = np.random.default_rng(8)
    patches = blur(rng.random((SIZE, SIZE)), 10); patches = (patches - patches.mean()) / patches.std()
    dense = sstep(0.12, 0.7, a)
    # cracks only in the charred part and only in some places, thin and not black
    crack = (1 - sstep(0.3, 1.3, edge)) * sstep(0.45, 0.85, a) * sstep(-0.2, 0.6, patches)
    fine = (1 - sstep(0.2, 0.9, edge2)) * sstep(0.6, 0.95, a) * sstep(0.3, 1.0, patches) * 0.6
    # halo of scorched ground: the mark spread wide, faint
    halo = np.clip(blur(a, 14) * 1.8, 0, 1) * 0.3
    marks = np.zeros((SIZE, SIZE), bool)
    for k in range(4):
        c, r = k % 3, k // 3
        marks[384 * r:384 * r + N, 384 * c:384 * c + N] = True
    halo = np.where(marks, halo, 0)
    body = np.clip(np.clip(a * 1.08, 0, 1) * (0.62 + 0.5 * g), 0, 1) * 0.88
    alpha = np.maximum(body, halo) * cellmask
    # colour: scorched brown at the thin edge, char in the body, each plate of crust a little
    # lighter or darker, dark thin cracks in places
    char = np.array([0.095, 0.08, 0.065]); brown = np.array([0.25, 0.17, 0.095])
    t = sstep(0.1, 0.65, a)[..., None]
    col = brown * (1 - t) + char * t
    col = col * (1 + 0.28 * (plate[..., None] - 0.5) * dense[..., None]) * (0.78 + 0.44 * g[..., None])
    cr = np.maximum(crack, fine)[..., None] * 0.55
    col = col * (1 - cr)
    alpha = np.maximum(alpha, np.where(marks, np.maximum(crack, fine) * 0.9 * cellmask, 0) * (alpha > 0.3))
    # craters (marks 6..8, Grafik B12)
    for k in (6, 7, 8):
        c, r = k % 3, k // 3
        cc, ca = crater(20 + k, g[384 * r:384 * r + N, 384 * c:384 * c + N])
        col[384 * r:384 * r + N, 384 * c:384 * c + N] = cc
        alpha[384 * r:384 * r + N, 384 * c:384 * c + N] = ca
    # cracks (mark 5) and the soft blob (mark 4) keep the original's black
    for k in (4, 5):
        c, r = k % 3, k // 3
        col[384 * r:384 * r + N, 384 * c:384 * c + N] = 0
        alpha[384 * r:384 * r + N, 384 * c:384 * c + N] = (a * cellmask)[384 * r:384 * r + N, 384 * c:384 * c + N]
    top = np.concatenate([col, np.clip(alpha, 0, 1)[..., None]], 2)
    top = np.clip(np.rint(top * 255), 0, 255).astype(np.uint8)
    top[top[:, :, 3] == 0, :3] = 0
    lvl = top.astype(np.float64); data = b''; levels = 0; first = 0
    while True:
        img = np.clip(lvl + 0.5, 0, 255).astype(np.uint8); hh, ww = img.shape[:2]
        padded = np.pad(img, ((0, (-hh) % 4), (0, (-ww) % 4), (0, 0)), mode='edge')
        enc = encode(padded, 'DXT5'); data += enc; levels += 1; first = first or len(enc)
        if hh == 1:
            break
        # colour weighted by alpha when halving, so the transparent black does not darken the edges
        aa = lvl[:, :, 3:]
        rgbw = (lvl[:, :, :3] * aa).reshape(hh // 2, 2, ww // 2, 2, 3).sum((1, 3))
        aw = aa.reshape(hh // 2, 2, ww // 2, 2, 1).sum((1, 3))
        rgb = np.where(aw > 0, rgbw / np.maximum(aw, 1e-9), 0)
        lvl = np.concatenate([rgb, aw / 4], 2)
    hdr = bytearray(d[:128])
    hdr[12:20] = struct.pack('<II', SIZE, SIZE)
    hdr[20:24] = struct.pack('<I', first)
    hdr[28:32] = struct.pack('<I', levels)
    flags, = struct.unpack('<I', hdr[8:12]); hdr[8:12] = struct.pack('<I', flags | 0x20000 | 0x80000)
    caps, = struct.unpack('<I', hdr[108:112]); hdr[108:112] = struct.pack('<I', caps | 0x400008)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'exscorch01.dds'), 'wb') as f:
        f.write(bytes(hdr) + data)
    print('exscorch01 DXT5', f'{SIZE}x{SIZE}', levels, 'Stufen')
    if preview:
        # first row of marks on sand and on grey ground: original (enlarged) left, new right
        o4 = np.repeat(np.repeat(o.astype(np.float64) / 255, 4, 0), 4, 1)
        new = top.astype(np.float64) / 255
        rows = []
        for bg in ([0.62, 0.52, 0.36], [0.55, 0.55, 0.52]):
            ov = lambda im: im[:, :, :3] * im[:, :, 3:] + np.array(bg) * (1 - im[:, :, 3:])
            rows.append(np.concatenate([ov(o4), ov(new)], 1))
        write_png(preview, np.ascontiguousarray(np.clip(np.concatenate(rows, 0) * 255, 0, 255).astype(np.uint8)))


if __name__ == '__main__':
    if sys.argv[1] == 'prep':
        prep(sys.argv[2])
    else:
        finish(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
