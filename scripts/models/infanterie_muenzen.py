"""Münzen des Infanterie-Generals für die Weltkarte im Herausforderungs-Menü.

Drei Zustände wie bei den anderen Generälen: silber (normal), blau (Maus darüber), orange (gewählt). Das Zeichen für
Soldat kommt aus GameData/Judgement/Wappen/JGInfanterieWappen.png, Rand und Prägung sind gerechnet.
Ergebnis: GameData/Judgement/Wappen/JGInfanterieMuenzen.png, 512x256; jede Münze 160 Pixel, im Spiel 40 Punkte.

  python infanterie_muenzen.py
"""
import os

import numpy as np
from PIL import Image, ImageFilter

WAPPEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'GameData', 'Judgement', 'Wappen')
N = 640                 # gerechnet wird vierfach, danach verkleinert
MUENZE = 160
MITTE = (128, 128, 53)  # rote Mitte des Wappens: x, y, Halbmesser
UNTEN = 171             # darunter liegt eine Kralle des Drachen
LINKS = (4, 172, 340)   # linke Kanten im Bild, oben 4
#        Zeichenfläche innen, außen, Zeichen, Rand dunkel, Rand hell
FARBEN = (((226, 224, 204), (150, 148, 130), (244, 243, 232), (38, 38, 36), (238, 238, 232)),
          ((206, 210, 250), (120, 126, 214), (240, 242, 255), (30, 22, 130), (206, 206, 255)),
          ((255, 176, 96), (232, 96, 40), (255, 238, 214), (44, 18, 130), (214, 196, 255)))


def weich(a, r):
    return np.asarray(Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255


def zeichen():
    """Maske 0..1 des goldenen Zeichens auf der roten Mitte des Wappens, auf N x N und mittig."""
    a = np.asarray(Image.open(os.path.join(WAPPEN, 'JGInfanterieWappen.png')).convert('RGB'), np.float32) / 255
    m = np.clip((a[..., 1] - 0.36) / 0.22, 0, 1)
    y, x = np.mgrid[0:256, 0:256]
    m[np.hypot(x - MITTE[0], y - MITTE[1]) > MITTE[2]] = 0      # ohne den Goldring
    m[UNTEN:] = 0
    m[:113, 163:] = 0                                           # Drachenkralle rechts oben
    y, x = np.nonzero(m > 0.5)
    m = Image.fromarray((m * 255).astype(np.uint8)).crop((x.min() - 1, y.min() - 1, x.max() + 2, y.max() + 2))
    f = 0.66 * N / max(m.size)
    m = m.resize((round(m.width * f), round(m.height * f)), Image.LANCZOS)
    b = Image.new('L', (N, N))
    b.paste(m, ((N - m.width) // 2, (N - m.height) // 2))
    b = np.asarray(b, np.float32) / 255
    return np.clip((weich(b, 5) - 0.38) / 0.18, 0, 1)      # glatte Kanten, etwas kräftiger


def muenze(maske, farben):
    innen, aussen, hell, rand_dunkel, rand_hell = (np.array(f, np.float32) / 255 for f in farben)
    y, x = (np.mgrid[0:N, 0:N].astype(np.float32) + 0.5) / N * 2 - 1
    r, w = np.hypot(x, y), np.arctan2(y, x)
    licht = -(x + y) / np.maximum(r, 1e-3) / 1.4142         # Licht von links oben
    t = np.clip(np.hypot(x + 0.15, y + 0.2) / 0.95, 0, 1)[..., None] ** 1.5
    bild = innen * (1 - t) + aussen * t
    # Zeichen: Schatten rechts unten, Lichtkante links oben
    schatten = np.roll(weich(maske, 9), (12, 12), (0, 1))[..., None]
    bild = bild * (1 - 0.85 * schatten)
    gy, gx = np.gradient(weich(maske, 5))
    praegung = np.clip((gx + gy) * 22, -0.45, 0.35)[..., None]
    z = maske[..., None]
    bild = bild * (1 - z) + np.clip(hell * 0.93 + praegung, 0, 1) * z
    # Kordelrand mit dunkler Kehle nach innen
    kehle = np.clip(1 - np.abs(r - 0.80) / 0.05, 0, 1)[..., None]
    bild = bild * (1 - 0.6 * kehle)
    quer = np.clip((r - 0.81) / 0.18, 0, 1)
    rund = np.clip(np.sin(quer * np.pi), 0, 1) ** 0.6
    kordel = 0.5 + 0.5 * np.cos(w * 26 + (quer - 0.5) * 3.2)
    h = np.clip(rund * (0.12 + 0.75 * kordel ** 1.4) + 0.16 * licht * rund, 0, 1)[..., None]
    ring = np.clip((r - 0.805) / 0.012, 0, 1)[..., None]
    bild = bild * (1 - ring) + (rand_dunkel * (1 - h) + rand_hell * h) * ring
    alpha = np.clip((0.99 - r) / 0.012, 0, 1)
    b = Image.fromarray((np.clip(np.dstack([bild, alpha]), 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA')
    return b.resize((MUENZE, MUENZE), Image.BOX)


def main():
    maske = zeichen()
    blatt = np.zeros((256, 512, 4), np.uint8)
    for links, farben in zip(LINKS, FARBEN):
        # die Randfarbe auch unter dem Durchsichtigen, sonst säumt die Verkleinerung im Spiel dunkel
        blatt[:, links - 4:links + MUENZE + 4, :3] = farben[3]
        m = np.asarray(muenze(maske, farben))
        blatt[4:4 + MUENZE, links:links + MUENZE, 3] = m[..., 3]
        sicht = m[..., 3] > 0
        blatt[4:4 + MUENZE, links:links + MUENZE, :3][sicht] = m[..., :3][sicht]
    Image.fromarray(blatt, 'RGBA').save(os.path.join(WAPPEN, 'JGInfanterieMuenzen.png'), optimize=True)


if __name__ == '__main__':
    main()
