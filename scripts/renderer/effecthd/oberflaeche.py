"""The pictures of the interface (menus, control bar, buttons, portraits) in higher resolution (Grafik A6).

  (set ZH_GENERALS_DIR and ZH_ZEROHOUR_DIR to the game folders first; bcenc_c.dll beside this file, see bcenc_c.cpp)
  oberflaeche.py prep <work>             -> <work>/in/*.png, <work>/meta.json
  realesrgan-ncnn-vulkan -i <work>/in -o <work>/x4 -n realesrgan-x4plus -f png
  oberflaeche.py finish <work> <out> [n/m]  -> <out>/Art/InterfaceHD/<base>.dds (n/m: only part n of m)

Most of these files are sheets with many pictures side by side (MappedImages ini files). Every picture is enlarged on
its own, with its own edge continued outwards, and put back at its place: enlarged as one, neighbours would run into
each other. What belongs to no picture comes from the sheet enlarged as a whole.
512 sheets get four times the size, 1024 sheets twice. DXT1 or, with alpha, DXT5, and levels down to the original size
only: below that the pictures of a sheet would mix, and the game never had smaller levels here.
Taken are only the pictures of the game itself, not those of the mod.
"""
import io, json, os, re, struct, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'terrainhd'))
import modell4 as M
from terrainhd import write_png, down2
from bcenc_fast import encode

ZH, G = os.environ['ZH_ZEROHOUR_DIR'], os.environ['ZH_GENERALS_DIR']
SMALL = 6   # pictures below this size are left to the sheet


def big(path):
    with open(path, 'rb') as f:
        head = f.read(16); n, = struct.unpack('>I', head[8:12]); d = f.read(struct.unpack('>I', head[12:16])[0]); o = 0
        for _ in range(n):
            a, l = struct.unpack('>II', d[o:o + 8]); e = d.index(b'\0', o + 8)
            yield d[o + 8:e].decode('latin-1').lower().replace('\\', '/'), a, l
            o = e + 1


def archives():
    """The first one wins, as in the game: Zero Hour before Generals, the names in order."""
    for d in (ZH, G):
        for n in sorted(os.listdir(d), key=str.lower):
            if n.lower().endswith('.big'): yield os.path.join(d, n)


def collect():
    files, inis = {}, {}
    for p in archives():
        for n, a, l in big(p):
            if n.endswith(('.tga', '.dds')) and ('/art/textures/' in '/' + n): files.setdefault(n, (p, a, l))
            elif '/mappedimages/' in n and n.endswith('.ini'): inis.setdefault(n, (p, a, l))
    return files, inis


def read(e):
    with open(e[0], 'rb') as f: f.seek(e[1]); return f.read(e[2])


def prep(work):
    os.makedirs(work + '/in', exist_ok=True); files, inis = collect(); rects = {}
    for n in inis:
        text = re.sub(r';[^\n]*', '', read(inis[n]).decode('latin-1'))
        for block in re.findall(r'MappedImage\s+\S+(.*?)\n\s*End\b', text, re.S | re.I):
            t = re.search(r'Texture\s*=\s*(\S+)', block, re.I); c = re.search(r'Coords\s*=\s*Left:(-?\d+)\s+Top:(-?\d+)\s+Right:(-?\d+)\s+Bottom:(-?\d+)', block, re.I)
            w = re.search(r'TextureWidth\s*=\s*(\d+)', block, re.I); h = re.search(r'TextureHeight\s*=\s*(\d+)', block, re.I)
            if t and c and w and h: rects.setdefault(t[1].lower()[:-4], set()).add((int(w[1]), int(h[1])) + tuple(map(int, c.groups())))
    meta, missing = {}, []
    for base, rs in sorted(rects.items()):
        e = next((files[k] for k in (d + base + x for x in ('.dds', '.tga') for d in ('data/english/art/textures/', 'art/textures/')) if k in files), None)
        if not e: missing.append(base); continue
        a = np.asarray(Image.open(io.BytesIO(read(e))).convert('RGBA')); h, w = a.shape[:2]
        if w & (w - 1) or h & (h - 1): print('left out', base, w, h); continue
        alpha = bool(a[:, :, 3].min() < 255); parts = []
        def put(name, p):
            p = M.pad(p, False, False); write_png(f'{work}/in/{name}.png', np.ascontiguousarray(p[:, :, :3]))
            if alpha: write_png(f'{work}/in/{name}_a.png', np.ascontiguousarray(np.repeat(p[:, :, 3:], 3, 2)))
        put(base, a); done = set()
        for tw, th, l, t, r, b in sorted(rs, key=lambda q: -(q[4] - q[2]) * (q[5] - q[3])):
            x0, x1 = (min(max(round(v * w / tw), 0), w) for v in (l, r)); y0, y1 = (min(max(round(v * h / th), 0), h) for v in (t, b))
            q = (x0, y0, x1, y1)
            if q in done or q == (0, 0, w, h) or x1 - x0 < SMALL or y1 - y0 < SMALL: continue
            done.add(q); put(f'{base}-{len(parts)}', a[y0:y1, x0:x1]); parts.append(q)
        meta[base] = dict(w=w, h=h, alpha=alpha, parts=parts, factor=4 if max(w, h) <= 512 else 2)
    json.dump(meta, open(work + '/meta.json', 'w'), indent=1)
    print(len(meta), 'sheets', sum(len(m['parts']) for m in meta.values()), 'pictures, missing:', len(missing), missing)


def header(w, h, fourcc, levels):
    flags = 0x1 | 0x2 | 0x4 | 0x1000 | 0x20000 | 0x80000; size = w * h // (2 if fourcc == 'DXT1' else 1)
    d = b'DDS ' + struct.pack('<7I', 124, flags, h, w, size, 0, levels) + bytes(44)
    return d + struct.pack('<2I4s5I', 32, 4, fourcc.encode(), 0, 0, 0, 0, 0) + struct.pack('<5I', 0x401008, 0, 0, 0, 0)


def finish(work, out, part='0/1'):
    meta = json.load(open(work + '/meta.json')); n, k = map(int, part.split('/')); dest = out + '/Art/InterfaceHD'
    os.makedirs(dest, exist_ok=True)
    for base in sorted(meta, key=lambda b: -meta[b]['w'] * meta[b]['h'])[n::k]:
        m = meta[base]; img = M.make(work, base, m)[0].copy()
        for i, (x0, y0, x1, y1) in enumerate(m['parts']): img[4 * y0:4 * y1, 4 * x0:4 * x1] = M.make(work, f'{base}-{i}', m)[0]
        f = 4; levels = []; four = 'DXT5' if m['alpha'] else 'DXT1'; cur = img.astype(np.float32)
        while f >= 1:
            if f <= m['factor']: levels.append(encode(np.clip(np.rint(cur), 0, 255).astype(np.uint8), four))
            if f > 1: cur = down2(cur)
            f //= 2
        W, H = m['w'] * m['factor'], m['h'] * m['factor']
        open(f'{dest}/{base}.dds', 'wb').write(header(W, H, four, len(levels)) + b''.join(levels))
    print('part', part, 'done')


if __name__ == '__main__':
    {'prep': prep, 'finish': finish}[sys.argv[1]](*sys.argv[2:])
