# HD fuer eine kleine TGA-Textur mit Hausfarben-Maske (zhca_*): Farbe 4x per Detailuebertragung aus Real-ESRGAN,
# Alpha (Maske) unveraendert, nur Pixel vervierfacht. Schreibt eine unkomprimierte 32-Bit-TGA (keine DDS: die
# Hausfarbe wird auf der CPU in die Pixel gerechnet, das geht mit DXT nicht).
#   hausfarbe_tga.py prep <tga> <work>      -> <work>/in/<name>.png (Rand 8 Pixel)
#   (realesrgan-ncnn-vulkan -i <work>/in -o <work>/x4 -n realesrgan-x4plus -f png)
#   hausfarbe_tga.py finish <tga> <work> <out.tga> <vergleich.png>
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'terrainhd'))
import numpy as np
from terrainhd import write_png, read_png, down2
from effecthd import up2
from bcenc import encode
PAD = 8
def tga(p):
    d = open(p, 'rb').read(); w, h = struct.unpack('<HH', d[12:16]); bpp = d[16] // 8; desc = d[17]
    assert d[2] == 2 and bpp == 4, 'nur unkomprimiert 32 Bit'
    px = np.frombuffer(d, np.uint8, w * h * 4, 18 + d[0]).reshape(h, w, 4)
    if not desc & 0x20: px = px[::-1]
    return np.concatenate([px[:, :, 2::-1], px[:, :, 3:]], 2)
cmd, src, work = sys.argv[1], sys.argv[2], sys.argv[3]
name = os.path.basename(src)[:-4]
rgba = tga(src); h, w = rgba.shape[:2]
if cmd == 'prep':
    write_png(f'{work}/in/{name}.png', np.ascontiguousarray(np.pad(rgba[:, :, :3], ((PAD, PAD), (PAD, PAD), (0, 0)), mode='edge')))
    sys.exit()
out, cmp_png = sys.argv[4], sys.argv[5]
orig = np.pad(rgba[:, :, :3], ((PAD, PAD), (PAD, PAD), (0, 0)), mode='edge').astype(np.float32)
esr = read_png(f'{work}/x4/{name}.png')[:, :, :3].astype(np.float32)
assert esr.shape[:2] == (4 * (h + 2 * PAD), 4 * (w + 2 * PAD))
up4 = lambda a: up2(up2(a))
rgb = up4(orig) + (esr - up4(down2(down2(esr))))
rgb = rgb[4 * PAD:4 * PAD + 4 * h, 4 * PAD:4 * PAD + 4 * w]
a = np.repeat(np.repeat(rgba[:, :, 3:].astype(np.float32), 4, 0), 4, 1)
img = np.concatenate([np.clip(np.rint(rgb), 0, 255), a], 2).astype(np.uint8)
# TGA, 32 Bit unkomprimiert, unten-zuerst wie das Original (Alpha-Tiefe 8): die Hausfarbe kommt auf der CPU in die Pixel.
H, Wd = img.shape[:2]
hdr = struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, Wd, H, 32, 0x08)
open(out, 'wb').write(hdr + np.ascontiguousarray(img[::-1][:, :, [2, 1, 0, 3]]).tobytes())
print(name, f'{Wd}x{H}', 'TGA', len(hdr) + img.size, 'Bytes')
near = np.repeat(np.repeat(rgba[:, :, :3], 4, 0), 4, 1)
write_png(cmp_png, np.ascontiguousarray(np.concatenate([near, np.clip(np.rint(rgb), 0, 255).astype(np.uint8)], 1)))
