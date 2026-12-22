import ctypes, os, struct, zlib
import numpy as np
_d = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bcenc_c.dll'))
def encode(rgba, fourcc):
    a = np.ascontiguousarray(rgba, dtype=np.uint8); h, w = a.shape[:2]; out = np.zeros(h // 4 * (w // 4) * (8 if fourcc == 'DXT1' else 16), np.uint8)
    _d.encode_dxt(a.ctypes.data_as(ctypes.c_void_p), w, h, int(fourcc[3]), out.ctypes.data_as(ctypes.c_void_p)); return out.tobytes()
def read_png(p):
    d = open(p, 'rb').read(); pos = 8; idat = []
    while pos < len(d):
        ln, = struct.unpack('>I', d[pos:pos + 4]); t = d[pos + 4:pos + 8]; x = d[pos + 8:pos + 8 + ln]; pos += 12 + ln
        if t == b'IHDR': w, h, bd, ct = struct.unpack('>IIBB', x[:10]); assert bd == 8 and ct in (2, 6)
        elif t == b'IDAT': idat.append(x)
    ch = 3 if ct == 2 else 4; raw = zlib.decompress(b''.join(idat)); a = np.zeros((h, w * ch), np.uint8); assert len(raw) == h * (w * ch + 1)
    assert _d.png_unfilter(raw, a.ctypes.data_as(ctypes.c_void_p), h, w * ch, ch) == 0; return a.reshape(h, w, ch)[:, :, :3]
