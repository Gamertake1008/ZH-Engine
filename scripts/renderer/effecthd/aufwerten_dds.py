"""Write reworked textures as DDS with every level rebuilt from the reworked top level (same size, format,
level count as the HD file).  aufwerten_dds.py <hd dir> <out dir> name=fn ...

A job name=fn>new writes the result as new.dds: a texture of our own for particle systems that
JudgementDaten.big points at (ParticleName = new.tga), so the original keeps its look elsewhere.
The original game texture is copied beside it as <out dir>/../Textures/new.dds, which the game
draws when the HD effects are off (-noHdEffects)."""
import os, sys, struct
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from effecthd import decode_dds
from bcenc import encode
import aufwerten

def main(hd, out, *jobs):
    os.makedirs(out, exist_ok=True)
    for j in jobs:
        name, fn = j.split('=')
        fn, _, new = fn.partition('>')
        new = new or name
        d = open(os.path.join(hd, name + '.dds'), 'rb').read()
        top, fc = decode_dds(d); fc = fc.decode() if isinstance(fc, bytes) else fc
        mips, = struct.unpack('<I', d[28:32])
        lvl = getattr(aufwerten, fn)(top).astype(np.float64)
        data = b''
        for m in range(max(mips, 1)):
            img = np.clip(lvl + 0.5, 0, 255).astype(np.uint8)
            h, w = img.shape[:2]
            pad = np.pad(img, ((0, (-h) % 4), (0, (-w) % 4), (0, 0)), mode='edge')
            data += encode(pad, fc)
            if h > 1 or w > 1:
                lvl = lvl[:h - h % 2 or 1, :w - w % 2 or 1]
                lvl = lvl.reshape(max(h // 2, 1), 2 if h > 1 else 1, max(w // 2, 1), 2 if w > 1 else 1, 4).mean((1, 3))
        assert len(data) == len(d) - 128, (name, len(data), len(d) - 128)
        open(os.path.join(out, new + '.dds'), 'wb').write(d[:128] + data)
        print(new, fc, mips, 'Stufen')
        if new != name:
            from effecthd import find
            big, off, size, _ = find(name)
            with open(big, 'rb') as f:
                f.seek(off)
                orig = f.read(size)
            tex = os.path.join(out, '..', 'Textures')
            os.makedirs(tex, exist_ok=True)
            open(os.path.join(tex, new + '.dds'), 'wb').write(orig)
            print(' ', new, 'Original aus', os.path.basename(big))

if __name__ == '__main__':
    main(*sys.argv[1:])
