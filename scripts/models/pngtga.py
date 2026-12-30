"""PNG reading and TGA writing in pure Python (zlib only), so a model build needs no Blender
or Pillow and gives the same bytes on every PC.

read_png(bytes) -> (width, height, rows) with rows top to bottom, each a list of (r, g, b, a).
tga(width, height, rows) -> bytes of an uncompressed 24-bit TGA (stored bottom up, the TGA default).
"""

import struct
import zlib


def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def read_png(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("kein PNG")
    pos = 8
    idat = b""
    width = height = depth = ctype = interlace = None
    palette = None
    trns = None
    while pos < len(data):
        length, kind = struct.unpack_from(">I4s", data, pos)
        body = data[pos + 8:pos + 8 + length]
        if kind == b"IHDR":
            width, height, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", body)
        elif kind == b"PLTE":
            palette = [tuple(body[i:i + 3]) for i in range(0, len(body), 3)]
        elif kind == b"tRNS":
            trns = body
        elif kind == b"IDAT":
            idat += body
        elif kind == b"IEND":
            break
        pos += 12 + length
    if depth != 8 or interlace:
        raise ValueError(f"PNG-Art nicht unterstuetzt (Tiefe {depth}, Interlace {interlace})")
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    raw = zlib.decompress(idat)
    stride = width * channels
    rows = []
    prev = bytearray(stride)
    o = 0
    for _ in range(height):
        f = raw[o]
        line = bytearray(raw[o + 1:o + 1 + stride])
        o += 1 + stride
        if f == 1:
            for i in range(channels, stride):
                line[i] = (line[i] + line[i - channels]) & 255
        elif f == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 255
        elif f == 3:
            for i in range(stride):
                left = line[i - channels] if i >= channels else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 255
        elif f == 4:
            for i in range(stride):
                left = line[i - channels] if i >= channels else 0
                up_left = prev[i - channels] if i >= channels else 0
                line[i] = (line[i] + _paeth(left, prev[i], up_left)) & 255
        prev = line
        if ctype == 2:
            px = [(line[i], line[i + 1], line[i + 2], 255) for i in range(0, stride, 3)]
        elif ctype == 6:
            px = [tuple(line[i:i + 4]) for i in range(0, stride, 4)]
        elif ctype == 0:
            px = [(v, v, v, 255) for v in line]
        elif ctype == 4:
            px = [(line[i], line[i], line[i], line[i + 1]) for i in range(0, stride, 2)]
        else:
            px = [palette[v] + ((trns[v] if trns and v < len(trns) else 255),) for v in line]
        rows.append(px)
    return width, height, rows


def tga(width, height, rows, alpha=False):
    """alpha=True: 32 bit with transparency (emblems that are not square); otherwise the transparent parts turn opaque."""
    header = struct.pack("<BBBHHBHHHHBB", 0, 0, 2, 0, 0, 0, 0, 0, width, height, 32 if alpha else 24, 8 if alpha else 0)
    body = bytearray()
    for row in reversed(rows):
        for r, g, b, a in row:
            body += bytes((b, g, r, a) if alpha else (b, g, r))
    return header + bytes(body)


def knopfbild(path, size=256):
    """Button picture for a MappedImage: the PNG (at most size x size) as a square TGA, its last row repeated below."""
    with open(path, "rb") as f:
        width, height, rows = read_png(f.read())
    if width != size or height > size:
        raise ValueError(f"{path}: {width}x{height}, erwartet {size} breit und hoechstens {size} hoch")
    return tga(size, size, rows + [rows[-1]] * (size - height))
