# SPDX-License-Identifier: GPL-3.0-or-later
# ZH-Engine launcher: makes the background pictures. Everything is computed here from noise and
# simple shapes; no picture from the game or from anywhere else goes in.
#
#   python make_backgrounds.py <output-folder>
#
# Writes background-1.png ... background-4.png (1920x1080). Turn them into JPEG with
# to_jpeg.ps1 before they go into the launcher. Needs only numpy. The seeds are fixed, so the
# same pictures come out every time.

import sys
import struct
import zlib

import numpy as np

W, H = 1920, 1080

# Colours (linear 0..1): steel blue-grey, dark ink and the amber accent of the launcher.
INK = np.array([0.035, 0.043, 0.055])
STEEL = np.array([0.20, 0.25, 0.30])
STEEL_LIGHT = np.array([0.46, 0.53, 0.60])
AMBER = np.array([0.96, 0.69, 0.20])


def write_png(path, rgb):
    """rgb: H x W x 3 floats in 0..1."""
    data = (np.clip(rgb, 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8)
    raw = b"".join(b"\x00" + data[y].tobytes() for y in range(data.shape[0]))

    def chunk(kind, payload):
        body = kind + payload
        return struct.pack(">I", len(payload)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    header = struct.pack(">IIBBBBB", data.shape[1], data.shape[0], 8, 2, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def fractal_noise(rng, h, w, beta=1.6, low_cut=1.5, smooth=None):
    """Noise whose amplitude falls with 1/f^beta, scaled to 0..1."""
    white = rng.standard_normal((h, w))
    fy = np.fft.fftfreq(h)[:, None] * h
    fx = np.fft.rfftfreq(w)[None, :] * w
    f = np.sqrt(fx * fx + fy * fy)
    f[0, 0] = 1.0
    spectrum = np.fft.rfft2(white) / np.power(np.maximum(f, low_cut), beta)
    if smooth:
        spectrum *= np.exp(-(f / smooth) ** 2)
    field = np.fft.irfft2(spectrum, s=(h, w))
    field -= field.min()
    return field / field.max()


def noise_1d(rng, n, beta=2.0):
    white = rng.standard_normal(n)
    f = np.fft.rfftfreq(n) * n
    f[0] = 1.0
    line = np.fft.irfft(np.fft.rfft(white) / np.power(f, beta / 2.0), n)
    line -= line.min()
    return line / line.max()


def mix(a, b, t):
    t = np.asarray(t)[..., None] if np.ndim(t) else t
    return a * (1.0 - t) + b * t


def vignette(img, strength=0.55):
    y, x = np.mgrid[0:H, 0:W]
    d = np.sqrt(((x - W * 0.55) / (W * 0.75)) ** 2 + ((y - H * 0.5) / (H * 0.8)) ** 2)
    return img * (1.0 - strength * np.clip(d, 0.0, 1.0) ** 2)[..., None]


def grain(rng, img, amount=0.018):
    return img + rng.standard_normal((H, W, 1)) * amount


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def line_mask(value, spacing, width_px, grad):
    """Anti-aliased iso-lines of `value` every `spacing`; grad = |gradient| per pixel."""
    d = np.abs(((value / spacing) + 0.5) % 1.0 - 0.5) * spacing
    return 1.0 - smoothstep(0.0, width_px * np.maximum(grad, 1e-6), d)


def grid_overlay(img, step=120, colour=STEEL_LIGHT, alpha=0.10):
    y, x = np.mgrid[0:H, 0:W]
    near = (np.minimum(x % step, step - x % step) < 0.8) | (np.minimum(y % step, step - y % step) < 0.8)
    return mix(img, colour[None, None, :], near * alpha)


def background_terrain(seed=11):
    """A topographic map: hill shading, contour lines and a coordinate grid."""
    rng = np.random.default_rng(seed)
    height = fractal_noise(rng, H, W, beta=1.7, smooth=70)
    gy, gx = np.gradient(height)
    grad = np.sqrt(gx * gx + gy * gy)
    shade = np.clip(0.55 + (gx * -0.7 + gy * -0.7) * 140.0, 0.0, 1.0)
    base = mix(INK[None, None, :], STEEL[None, None, :], 0.25 + 0.55 * height)
    img = base * (0.55 + 0.6 * shade)[..., None]
    minor = line_mask(height, 0.02, 1.1, grad)
    major = line_mask(height, 0.10, 1.6, grad)
    img = mix(img, STEEL_LIGHT[None, None, :], minor * 0.22)
    img = mix(img, AMBER[None, None, :], major * 0.35)
    img = grid_overlay(img, 120, STEEL_LIGHT, 0.12)
    return grain(rng, vignette(img, 0.6), 0.015)


def background_radar(seed=23):
    """A tactical screen: faint terrain, range rings, a sweep and contacts."""
    rng = np.random.default_rng(seed)
    terrain = fractal_noise(rng, H, W, beta=1.7, smooth=70)
    gy, gx = np.gradient(terrain)
    grad = np.sqrt(gx * gx + gy * gy)
    img = mix(INK[None, None, :], STEEL[None, None, :], 0.15 + 0.35 * terrain)
    img = mix(img, STEEL_LIGHT[None, None, :], line_mask(terrain, 0.04, 1.0, grad) * 0.12)
    img = grid_overlay(img, 60, STEEL_LIGHT, 0.06)

    cx, cy, r_max = W * 0.68, H * 0.52, H * 0.46
    y, x = np.mgrid[0:H, 0:W]
    dx, dy = x - cx, y - cy
    r = np.sqrt(dx * dx + dy * dy)
    angle = np.arctan2(dy, dx)
    inside = smoothstep(r_max + 2, r_max - 2, r)

    rings = np.zeros((H, W))
    for k in range(1, 5):
        rings = np.maximum(rings, 1.0 - smoothstep(0.0, 1.3, np.abs(r - r_max * k / 4)))
    cross = (1.0 - smoothstep(0.0, 1.0, np.minimum(np.abs(dx), np.abs(dy)))) * inside
    img = mix(img, STEEL_LIGHT[None, None, :], np.maximum(rings * 0.45, cross * 0.25))

    sweep_at = -0.65
    behind = (sweep_at - angle) % (2 * np.pi)
    sweep = np.exp(-behind * 2.2) * inside
    img = mix(img, AMBER[None, None, :], sweep * 0.32)
    edge = (1.0 - smoothstep(0.0, 0.006, np.minimum(behind, 2 * np.pi - behind))) * inside
    img = mix(img, AMBER[None, None, :], edge * 0.8)

    for _ in range(14):
        a = rng.uniform(-np.pi, np.pi)
        d = rng.uniform(0.15, 0.95) * r_max
        bx, by = cx + np.cos(a) * d, cy + np.sin(a) * d
        age = (sweep_at - a) % (2 * np.pi)
        glow = np.exp(-(((x - bx) ** 2 + (y - by) ** 2) / (2 * 5.0 ** 2)))
        img = mix(img, AMBER[None, None, :], glow * (0.25 + 0.75 * np.exp(-age * 1.5)))
    return grain(rng, vignette(img, 0.55), 0.015)


def background_dunes(seed=37):
    """Desert at dusk: hazy sky, low sun and layers of dunes."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:H, 0:W]
    v = y / H
    sky_top = np.array([0.03, 0.05, 0.09])
    sky_mid = np.array([0.16, 0.16, 0.20])
    horizon = np.array([0.80, 0.46, 0.17])
    sky = mix(sky_top[None, None, :], sky_mid[None, None, :], smoothstep(0.0, 0.45, v))
    sky = mix(sky, horizon[None, None, :], smoothstep(0.35, 0.62, v) * 0.85)
    sx, sy = W * 0.70, H * 0.55
    sun_d = np.sqrt((x - sx) ** 2 + (y - sy) ** 2)
    sky = sky + (np.exp(-sun_d / 260.0) * 0.55)[..., None] * AMBER[None, None, :]
    sky = sky + (np.exp(-sun_d / 40.0) * 0.6)[..., None] * np.array([1.0, 0.85, 0.6])[None, None, :]
    clouds = fractal_noise(rng, H, W, beta=1.8)
    sky = mix(sky, sky * 0.7, smoothstep(0.55, 0.8, clouds) * smoothstep(0.55, 0.2, v) * 0.6)
    img = sky

    layers = [(0.58, 60, 0.75), (0.66, 80, 0.55), (0.76, 110, 0.35), (0.88, 140, 0.15)]
    for i, (base_y, amp, haze) in enumerate(layers):
        ridge = base_y * H - noise_1d(rng, W, beta=3.2 + i * 0.2) * amp - 0.5 * amp
        ridge = ridge[None, :]
        cover = smoothstep(ridge - 1.0, ridge + 1.0, y)
        dark = np.array([0.05, 0.05, 0.06]) * (1.0 - haze) + horizon * 0.35 * haze
        shade = 1.0 + 0.25 * np.clip((y - ridge) / 80.0, 0.0, 1.0)
        layer = dark[None, None, :] / shade[..., None]
        rim = np.exp(-np.maximum(y - ridge, 0.0) / 3.0) * cover * (0.35 * (1.0 - i * 0.2))
        img = mix(img, layer, cover)
        img = img + (rim[..., None] * horizon[None, None, :] * 0.6)

    dust = np.zeros((H, W))
    for _ in range(260):
        px, py = rng.uniform(0, W), rng.uniform(H * 0.5, H)
        s = rng.uniform(0.6, 1.8)
        dust += np.exp(-(((x - px) ** 2 + (y - py) ** 2) / (2 * s * s))) * rng.uniform(0.1, 0.5)
    img = img + dust[..., None] * AMBER[None, None, :] * 0.5
    return grain(rng, vignette(img, 0.45), 0.012)


def background_city(seed=53):
    """A city at night with searchlights and smoke."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:H, 0:W]
    v = y / H
    img = mix(np.array([0.02, 0.03, 0.05])[None, None, :], np.array([0.10, 0.12, 0.16])[None, None, :],
              smoothstep(0.0, 0.8, v))
    smoke = fractal_noise(rng, H, W, beta=1.7)
    img = img + (smoothstep(0.45, 0.85, smoke) * 0.10)[..., None] * STEEL_LIGHT[None, None, :]

    for bx, angle, width in [(0.18, -0.35, 0.035), (0.47, 0.22, 0.03), (0.83, -0.12, 0.04)]:
        ox, oy = W * bx, H * 0.82
        dx, dy = x - ox, oy - y
        a = np.arctan2(dx, np.maximum(dy, 1e-3)) - angle
        beam = np.exp(-(a / width) ** 2) * (dy > 0) * np.exp(-dy / 900.0)
        img = img + (beam * 0.20 * (0.6 + 0.8 * smoke))[..., None] * np.array([0.85, 0.88, 0.95])[None, None, :]

    def row(base, low, high, gap, light):
        skyline = np.full(W, float(H))
        lit = np.zeros((H, W))
        pos = -int(rng.uniform(0, 60))
        while pos < W:
            bw = int(rng.uniform(40, 140))
            bh = rng.uniform(low, high) * H * (0.6 + 0.4 * np.sin(np.clip(pos, 0, W) / W * np.pi))
            top = base - bh
            a, b = max(pos, 0), min(pos + bw, W)
            if b > a:
                skyline[a:b] = np.minimum(skyline[a:b], top)
                for wy in np.arange(top + 14, base - 10, 18):
                    for wx in np.arange(pos + 8, pos + bw - 8, 14):
                        if 0 <= wx < W - 5 and rng.random() < light:
                            lit[int(wy):int(wy) + 6, int(wx):int(wx) + 5] = rng.uniform(0.4, 1.0)
            pos += bw + int(rng.uniform(0, gap))
        cover = smoothstep(skyline[None, :] - 0.8, skyline[None, :] + 0.8, y)
        return cover, lit * cover

    far, far_lit = row(H * 0.80, 0.25, 0.55, 30, 0.06)
    img = mix(img, np.array([0.06, 0.075, 0.095])[None, None, :], far)
    img = img + far_lit[..., None] * AMBER[None, None, :] * 0.25
    haze = np.exp(-np.abs(y - H * 0.80) / 120.0) * 0.10
    img = img + haze[..., None] * AMBER[None, None, :]
    near, near_lit = row(H * 0.90, 0.10, 0.36, 6, 0.16)
    img = mix(img, np.array([0.012, 0.015, 0.02])[None, None, :], near)
    img = img + near_lit[..., None] * AMBER[None, None, :] * 0.55
    return grain(rng, vignette(img, 0.5), 0.015)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    makers = [background_terrain, background_radar, background_dunes, background_city]
    for i, make in enumerate(makers, start=1):
        path = f"{out}/background-{i}.png"
        write_png(path, make())
        print(path)


if __name__ == "__main__":
    main()
