"""Small BC1 (DXT1) / BC3 (DXT5) encoder in numpy, for the top level of the HD effect textures.

Colour: principal axis of the block, endpoints from the extremes, then two rounds of least-squares
refinement of the endpoints for the chosen indices (as stb_dxt's refine step); the better of the
start and the refined endpoints is kept per block. BC1 blocks with transparent texels use the
three-colour mode (index 3 = transparent black), as the original files do.
Alpha (BC3): eight-value mode between the block's min and max, nearest index.
"""
import numpy as np


def to565(c):
    c = np.clip(np.rint(c), 0, 255).astype(np.int32)
    return ((c[..., 0] * 31 + 127) // 255 << 11) | ((c[..., 1] * 63 + 127) // 255 << 5) | ((c[..., 2] * 31 + 127) // 255)


def from565(v):
    r = (v >> 11) & 31; g = (v >> 5) & 63; b = v & 31
    return np.stack([(r << 3) | (r >> 2), (g << 2) | (g >> 4), (b << 3) | (b >> 2)], -1).astype(np.float32)


def blocks(img):
    h, w = img.shape[:2]
    return img.reshape(h // 4, 4, w // 4, 4, -1).transpose(0, 2, 1, 3, 4).reshape(-1, 16, img.shape[2])


def palette(c0, c1, three):
    p0, p1 = from565(c0), from565(c1)
    pal = np.stack([p0, p1, (2 * p0 + p1) / 3, (p0 + 2 * p1) / 3], 1)
    pal3 = np.stack([p0, p1, (p0 + p1) / 2, np.zeros_like(p0)], 1)
    return np.where(three[:, None, None], pal3, pal)


def pick(px, pal, opaque, three):
    d = ((px[:, :, None, :] - pal[:, None, :, :]) ** 2).sum(-1)  # (n,16,4)
    # three-colour blocks: index 3 (transparent) exactly for the transparent texels
    d[:, :, 3] = np.where(three[:, None], np.where(opaque, np.inf, -1.0), d[:, :, 3])
    idx = d.argmin(-1)
    err = np.take_along_axis(d, idx[..., None], -1)[..., 0]
    err = np.where(opaque, err, 0.0)
    return idx, err.sum(1)


def order(c0, c1, three):
    """Four-colour blocks need c0 > c1, three-colour blocks c0 <= c1; swap where needed."""
    swap = np.where(three, c0 > c1, c0 < c1)
    a = np.where(swap, c1, c0); b = np.where(swap, c0, c1)
    # four-colour block with c0 == c1: nudge so it stays four-colour (or all one colour)
    same = (~three) & (a == b)
    b = np.where(same & (b > 0), b - 1, b); a = np.where(same & (a == 0), 1, a)
    return a, b


def encode_color(px, transparent):
    """px (n,16,3) float, transparent (n,16) bool -> (c0, c1, idx)"""
    n = px.shape[0]
    three = transparent.any(1)
    w = (~transparent).astype(np.float32)
    cnt = np.maximum(w.sum(1, keepdims=True), 1)
    mean = (px * w[..., None]).sum(1) / cnt
    x = (px - mean[:, None]) * w[..., None]
    cov = np.einsum('nki,nkj->nij', x, x)
    v = np.ones((n, 3), np.float32)
    for _ in range(8):
        v = np.einsum('nij,nj->ni', cov, v); v /= np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)
    t = np.einsum('nki,ni->nk', px - mean[:, None], v)
    big = np.where(transparent, -np.inf, t).argmax(1); small = np.where(transparent, np.inf, t).argmin(1)
    lo = np.take_along_axis(px, small[:, None, None], 1)[:, 0]; hi = np.take_along_axis(px, big[:, None, None], 1)[:, 0]
    opaque = ~transparent
    c0, c1 = order(to565(hi), to565(lo), three)
    best = (c0, c1) + pick(px, palette(c0, c1, three), opaque, three)
    # second start: the corners of the bounding box along the axis' signs
    mn = np.where(transparent[..., None], np.inf, px).min(1); mx = np.where(transparent[..., None], -np.inf, px).max(1)
    mn = np.where(np.isfinite(mn), mn, 0); mx = np.where(np.isfinite(mx), mx, 0)
    hi2 = np.where(v >= 0, mx, mn); lo2 = np.where(v >= 0, mn, mx)
    b0, b1 = order(to565(hi2), to565(lo2), three)
    cand = (b0, b1) + pick(px, palette(b0, b1, three), opaque, three)
    better = cand[3] < best[3]
    best = tuple(np.where(better[:, None] if c.ndim == 2 else better, c, b_) for c, b_ in zip(cand, best))
    # refinement: least squares endpoints for the chosen indices
    for _ in range(8):
        idx = best[2]
        if True:  # noqa
            wt4 = np.array([1.0, 0.0, 2 / 3, 1 / 3], np.float32)
            wt3 = np.array([1.0, 0.0, 0.5, 0.0], np.float32)
            a = np.where(three[:, None], wt3[idx], wt4[idx]) * w; b = np.where(three[:, None], (1 - wt3[idx]) * (idx != 3), 1 - wt4[idx]) * w
            aa = (a * a).sum(1); bb = (b * b).sum(1); ab = (a * b).sum(1)
            ax = (a[..., None] * px).sum(1); bx = (b[..., None] * px).sum(1)
            det = aa * bb - ab * ab
            ok = np.abs(det) > 1e-6
            det = np.where(ok, det, 1)
            e0 = (ax * bb[:, None] - bx * ab[:, None]) / det[:, None]
            e1 = (bx * aa[:, None] - ax * ab[:, None]) / det[:, None]
            n0, n1 = order(to565(e0), to565(e1), three)
            n0 = np.where(ok, n0, best[0]); n1 = np.where(ok, n1, best[1])
            cand = (n0, n1) + pick(px, palette(n0, n1, three), opaque, three)
            better = cand[3] < best[3]
            best = tuple(np.where(better[:, None] if c.ndim == 2 else better, c, b_) for c, b_ in zip(cand, best))
    return best[0], best[1], best[2]


def pack_color(c0, c1, idx):
    bits = np.zeros(idx.shape[0], np.uint32)
    for i in range(16):
        bits |= idx[:, i].astype(np.uint32) << np.uint32(2 * i)
    out = np.zeros((idx.shape[0], 8), np.uint8)
    out[:, 0] = c0 & 255; out[:, 1] = c0 >> 8; out[:, 2] = c1 & 255; out[:, 3] = c1 >> 8
    out[:, 4:8] = bits.view(np.uint8).reshape(-1, 4)
    return out


def encode_alpha(a):
    """a (n,16) float -> (n,8) uint8, eight-value mode a0 > a1"""
    a0 = np.clip(np.rint(a.max(1)), 0, 255).astype(np.int32); a1 = np.clip(np.rint(a.min(1)), 0, 255).astype(np.int32)
    flat = a0 == a1
    a0 = np.where(flat & (a0 < 255), a0 + 1, a0); a1 = np.where(flat & (a0 == 255) & (a1 == 255), 254, a1)
    pal = np.stack([a0, a1] + [((7 - i) * a0 + i * a1) / 7 for i in range(1, 7)], 1).astype(np.float32)
    idx = np.abs(a[:, :, None] - pal[:, None, :]).argmin(-1).astype(np.uint64)
    bits = np.zeros(a.shape[0], np.uint64)
    for i in range(16):
        bits |= idx[:, i] << np.uint64(3 * i)
    out = np.zeros((a.shape[0], 8), np.uint8)
    out[:, 0] = a0; out[:, 1] = a1
    out[:, 2:8] = bits.view(np.uint8).reshape(-1, 8)[:, :6]
    return out


def encode(rgba, fourcc):
    """rgba (h,w,4) uint8, h and w multiples of 4 -> compressed bytes of one level"""
    b = blocks(rgba.astype(np.float32))
    px, a = b[:, :, :3], b[:, :, 3]
    if fourcc == 'DXT1':
        c0, c1, idx = encode_color(px, a < 128)
        return pack_color(c0, c1, idx).tobytes()
    if fourcc == 'DXT5':
        c0, c1, idx = encode_color(px, np.zeros(a.shape, bool))
        return np.concatenate([encode_alpha(a), pack_color(c0, c1, idx)], 1).tobytes()
    if fourcc == 'DXT3':
        c0, c1, idx = encode_color(px, np.zeros(a.shape, bool))
        q = np.clip(np.rint(a / 17), 0, 15).astype(np.uint8)
        al = (q[:, 0::2] | (q[:, 1::2] << 4))
        return np.concatenate([al, pack_color(c0, c1, idx)], 1).tobytes()
    raise ValueError(fourcc)
