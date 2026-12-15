# SPDX-License-Identifier: GPL-3.0-or-later
# ZH-Engine launcher: draws the launcher's icon, launcher.ico, from plain shapes: a dark steel
# badge with an amber rim, the letters ZH and a general's star. Nothing from the game.
# 48 and up show the star and the letters, 32 and 40 only the letters, 16 to 24 only the star,
# which still reads that small.
#   python make_icon.py <out-folder>      (needs numpy only)

import struct
import sys
import zlib

import numpy as np

SIZES = [16, 20, 24, 32, 40, 48, 64, 96, 128, 256]
AMBER_LIGHT = np.array([1.00, 0.84, 0.42])
AMBER = np.array([0.96, 0.69, 0.20])
AMBER_DEEP = np.array([0.78, 0.47, 0.08])
STEEL_TOP = np.array([0.25, 0.28, 0.32])
STEEL_BOTTOM = np.array([0.07, 0.08, 0.10])
INK = np.array([0.03, 0.035, 0.045])


def polygon_mask(points, xs, ys):
    """Even-odd fill of a polygon given in unit coordinates."""
    inside = np.zeros(xs.shape, dtype=bool)
    n = len(points)
    for i in range(n):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % n]
        if y1 == y2:
            continue
        crosses = (ys >= min(y1, y2)) & (ys < max(y1, y2))
        x_at = x1 + (ys - y1) * (x2 - x1) / (y2 - y1)
        inside ^= crosses & (xs < x_at)
    return inside


def hexagon(radius, cx=0.5, cy=0.5):
    angles = np.radians(-90 + 60 * np.arange(6))
    return [(cx + radius * np.cos(a), cy + radius * np.sin(a)) for a in angles]


def star(cx, cy, outer, inner):
    points = []
    for k in range(10):
        r = outer if k % 2 == 0 else inner
        a = np.radians(-90 + 36 * k)
        points.append((cx + r * np.cos(a), cy + r * np.sin(a)))
    return points


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def letters_zh(top, height, stroke, slant):
    """Block letters Z and H, centred: a list of polygons."""
    width = height * 0.72
    gap = height * 0.16
    x0 = 0.5 - (2 * width + gap) / 2
    bottom = top + height
    z = [
        rect(x0, top, x0 + width, top + stroke),
        rect(x0, bottom - stroke, x0 + width, bottom),
        [(x0 + width - slant, top + stroke), (x0 + width, top + stroke), (x0 + slant, bottom - stroke), (x0, bottom - stroke)],
    ]
    hx = x0 + width + gap
    h = [
        rect(hx, top, hx + stroke * 1.05, bottom),
        rect(hx + width - stroke * 1.05, top, hx + width, bottom),
        rect(hx, top + height / 2 - stroke / 2, hx + width, top + height / 2 + stroke / 2),
    ]
    return z + h


def dilate(mask, radius):
    """Grows a mask by a disc of the given radius in pixels."""
    out = mask.copy()
    r = int(round(radius))
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= radius * radius and (dx or dy):
                out |= np.roll(np.roll(mask, dy, axis=0), dx, axis=1)
    return out


def render(size):
    ss = max(4, 1024 // size)
    n = size * ss
    coords = (np.arange(n) + 0.5) / n
    xs, ys = np.meshgrid(coords, coords)
    rgb = np.zeros((n, n, 3))
    alpha = np.zeros((n, n))
    small = size < 32

    def paint(mask, colour):
        rgb[mask] = colour[mask] if colour.ndim == 3 else colour
        alpha[mask] = 1.0

    def vertical(top_colour, bottom_colour, y0, y1):
        t = np.clip((ys - y0) / (y1 - y0), 0.0, 1.0)[..., None]
        return top_colour * (1 - t) + bottom_colour * t

    # Rim: amber, lighter at the top. Small icons get a thicker rim and badge.
    outer = 0.49 if small else 0.475
    rim = 0.075 if small else 0.05
    paint(polygon_mask(hexagon(outer), xs, ys), vertical(AMBER_LIGHT, AMBER_DEEP, 0.03, 0.97))
    paint(polygon_mask(hexagon(outer - rim * 0.45), xs, ys), INK)
    inner = polygon_mask(hexagon(outer - rim), xs, ys)
    steel = vertical(STEEL_TOP, STEEL_BOTTOM, 0.08, 0.92)
    # A faint diagonal sheen across the upper part of the steel.
    sheen = np.clip(1.0 - np.abs((xs + ys * 0.6) - 0.62) / 0.18, 0.0, 1.0) * (ys < 0.55)
    steel = steel + sheen[..., None] * 0.05
    paint(inner, steel)

    def emblem(polygons, outline):
        shape = np.zeros((n, n), dtype=bool)
        for points in polygons:
            shape |= polygon_mask(points, xs, ys)
        paint(dilate(shape, outline * n) & inner, INK)
        paint(shape, vertical(AMBER_LIGHT, AMBER_DEEP, ys[shape].min() if shape.any() else 0, ys[shape].max() if shape.any() else 1))

    if small:
        emblem([star(0.5, 0.53, 0.31, 0.13)], 0.025)
    elif size < 48:
        # Too small for the star above the letters: only bigger letters.
        emblem(letters_zh(0.31, 0.38, 0.09, 0.11), 0.02)
    else:
        emblem([star(0.5, 0.235, 0.085, 0.036)], 0.012)
        emblem(letters_zh(0.38, 0.33, 0.075, 0.095), 0.016)

    # Down to the real size: average colour weighted by coverage.
    a = alpha.reshape(size, ss, size, ss).mean(axis=(1, 3))
    c = (rgb * alpha[..., None]).reshape(size, ss, size, ss, 3).mean(axis=(1, 3))
    c = np.where(a[..., None] > 0, c / np.maximum(a[..., None], 1e-6), 0.0)
    return np.dstack([c, a])


def png_rgba(image):
    data = (np.clip(image, 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8)
    raw = b"".join(b"\x00" + data[y].tobytes() for y in range(data.shape[0]))

    def chunk(kind, payload):
        body = kind + payload
        return struct.pack(">I", len(payload)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    header = struct.pack(">IIBBBBB", data.shape[1], data.shape[0], 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    images = [(size, png_rgba(render(size))) for size in SIZES]
    # An .ico file whose pictures are PNG files, which Windows reads since Vista.
    offset = 6 + 16 * len(images)
    header = struct.pack("<HHH", 0, 1, len(images))
    entries = b""
    for size, data in images:
        entries += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(data), offset)
        offset += len(data)
    with open(out + "/launcher.ico", "wb") as f:
        f.write(header + entries + b"".join(data for _, data in images))
    # Previews to look at.
    for size, data in images:
        if size in (16, 32, 48, 256):
            with open(out + "/launcher-%d.png" % size, "wb") as f:
                f.write(data)


if __name__ == "__main__":
    main()
