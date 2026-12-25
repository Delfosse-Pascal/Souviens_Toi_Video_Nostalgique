# -*- coding: utf-8 -*-
"""Images composées à partir des miniatures : affiches d'album, planche du grand panier, ruban du temps étiré.

    python _site/planches.py    → miniatures/s-NNN.jpg (albums), atlas.js (planche en base64 : une image lue dans un fichier ne peut pas servir de texture en file://), miniatures/ruban.jpg
"""
import base64
import io
import json
import os

from PIL import Image, ImageOps

SITE = os.path.dirname(os.path.abspath(__file__))
MINI = os.path.join(SITE, "miniatures")
TW, TH, COLS = 144, 256, 14      # une diapositive de la planche
RW, RH = 64, 60                  # une diapositive du ruban


def ouvrir(nom):
    with Image.open(os.path.join(MINI, nom)) as im:
        return im.convert("RGB")


def affiche_album(num, vues):
    """Un album se montre par deux de ses vues, l'une sous l'autre (une seule si elle est déjà en hauteur)."""
    a = ouvrir(f"a-{num}-01.jpg")
    if a.height > a.width * 1.4:
        im = ImageOps.fit(a, (432, 768), Image.Resampling.LANCZOS)
    else:
        im = Image.new("RGB", (432, 768), "#1c0d14")
        im.paste(ImageOps.fit(a, (432, 382), Image.Resampling.LANCZOS), (0, 0))
        im.paste(ImageOps.fit(ouvrir(f"a-{num}-{1 + len(vues) // 2:02d}.jpg"), (432, 382), Image.Resampling.LANCZOS), (0, 386))
    im.save(os.path.join(MINI, f"s-{num}.jpg"), quality=84)


def main(ordre=None):
    with open(os.path.join(SITE, "cache", "souvenirs.json"), encoding="utf-8") as f:
        S = json.load(f)
    nums = sorted(S)
    for n in nums:
        if S[n]["type"] == "album":
            affiche_album(n, S[n]["vues"])
    rangs = -(-len(nums) // COLS)
    pl = Image.new("RGB", (COLS * TW, rangs * TH), "#1c0d14")
    for k, n in enumerate(nums):
        pl.paste(ouvrir(f"s-{n}.jpg").resize((TW, TH), Image.Resampling.LANCZOS), (k % COLS * TW, k // COLS * TH))
    t = io.BytesIO()
    pl.save(t, "JPEG", quality=80)
    with open(os.path.join(SITE, "atlas.js"), "w", encoding="ascii", newline="\n") as f:
        f.write(f'/* Genere par planches.py : la planche du grand panier, {len(nums)} diapositives de {TW} x {TH}. */\nwindow.ATLAS={{cols:{COLS},rangs:{rangs},src:"data:image/jpeg;base64,{base64.b64encode(t.getvalue()).decode("ascii")}"}};\n')
    ordre = ordre or nums
    ru = Image.new("RGB", (len(ordre) * RW, RH), "#1c0d14")
    for k, n in enumerate(ordre):   # une vidéo : son temps étiré ; un album : ses premières vues côte à côte
        if S[n]["type"] == "video":
            im = ouvrir(f"t-{n}.jpg").resize((RW - 2, RH), Image.Resampling.LANCZOS)
        else:
            im = Image.new("RGB", (RW - 2, RH))
            for j in range(4):
                im.paste(ImageOps.fit(ouvrir(f"a-{n}-{1 + j * (len(S[n]['vues']) - 1) // 3:02d}.jpg"), (16, RH), Image.Resampling.LANCZOS), (j * 16, 0))
        ru.paste(im, (k * RW + 1, 0))
    ru.save(os.path.join(MINI, "ruban.jpg"), quality=80)
    print(f"Planche : {len(t.getvalue()) / 1e3:.0f} ko ; ruban : {ru.width} x {ru.height}")


if __name__ == "__main__":
    main()
