"""Knopfbilder von Genesis: Schliff wie auf einem Foto und das Blatt GenesisSYMB (Felder 256x204, acht je Reihe).

  python symbole.py <Ordner mit den Bildern aus zeige.py> <GenesisSYMB.tga>
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HIER, '..', 'mercer'), os.path.join(HIER, '..', '..', '..', 'GameData', 'Judgement')]
from genesis import SYMBOLE  # noqa: E402
from knopf_fertig import weich  # noqa: E402


def schliff(bild):
    f = np.asarray(bild.convert('RGB')).astype(np.float32) / 255
    w = bild.width / 512
    leucht = np.clip((f[..., 1] - f[..., 2] - .12) / .2, 0, 1) * np.clip((f[..., 1] - .72) / .2, 0, 1)
    f = np.clip((f - .02) / .80, 0, 1)
    grau = f.mean(-1, keepdims=True)
    f = np.clip(grau + 1.12 * (f - grau), 0, 1)
    f = f + .42 * (f * f * (3 - 2 * f) - f)
    f = np.clip(f + .45 * (f - weich(f, 16 * w)), 0, 1) * np.array((1.02, 1.0, .95), np.float32)
    q = f * leucht[..., None]
    for r, kraft in ((3, .28), (12, .32)):
        f = 1 - (1 - f) * (1 - np.clip(weich(q, r * w) * kraft * np.array((.35, 1.0, .25), np.float32), 0, 1))
    y, x = np.mgrid[-1:1:bild.height * 1j, -1:1:bild.width * 1j]
    f *= (1.05 - .18 * (x * x + y * y) ** 1.3)[..., None]
    return Image.fromarray((np.clip(f, 0, 1) * 255 + .5).astype(np.uint8)).resize((256, 204), Image.LANCZOS).filter(ImageFilter.UnsharpMask(.8, 90, 1))


if __name__ == '__main__':
    blatt = Image.new('RGB', (2048, 1024))
    assert len(SYMBOLE) <= 32
    for i, n in enumerate(SYMBOLE):
        blatt.paste(schliff(Image.open(os.path.join(sys.argv[1], n + '.png'))), (i % 8 * 256, i // 8 * 256))
    blatt.save(sys.argv[2])
    blatt.save(os.path.splitext(sys.argv[2])[0] + '.jpg', quality=90)
    print(len(SYMBOLE), 'Knopfbilder')
