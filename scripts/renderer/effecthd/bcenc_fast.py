import ctypes, os
import numpy as np
_d = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bcenc_c.dll'))
def encode(rgba, fourcc):
    a = np.ascontiguousarray(rgba, dtype=np.uint8); h, w = a.shape[:2]; out = np.zeros(h // 4 * (w // 4) * (8 if fourcc == 'DXT1' else 16), np.uint8)
    _d.encode_dxt(a.ctypes.data_as(ctypes.c_void_p), w, h, int(fourcc[3]), out.ctypes.data_as(ctypes.c_void_p)); return out.tobytes()
