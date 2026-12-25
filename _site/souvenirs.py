# -*- coding: utf-8 -*-
"""Mesures des 126 souvenirs (99 vidéos, 27 albums), sans jamais modifier un média. Une seule passe groupée, en cache.

    python _site/souvenirs.py    → cache/souvenirs.json, miniatures/s-NNN.jpg (affiche), p-NNN.jpg (dix instants), t-NNN.jpg (temps étiré), a-NNN-KK.jpg (vues d'album)

Chaque vidéo est décodée une fois, en petit : les dix instants, le temps étiré (la colonne du milieu de chaque image, mises côte à côte),
la lueur (une couleur par demi-seconde, pour la lampe) et les mesures de la carte viennent toutes de ce même passage.
"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

SITE = os.path.dirname(os.path.abspath(__file__))
RACINE, CACHE, MINI = os.path.dirname(SITE), os.path.join(SITE, "cache"), os.path.join(SITE, "miniatures")
DOSSIER = "Video_Souviens_Toi"
SANS_FENETRE = 0x08000000 if os.name == "nt" else 0
W, H, NB = 108, 192, 10
AFFICHES = {}   # numéro → instant de l'affiche en secondes, quand le choix automatique ne convient pas
if os.path.isfile(os.path.join(SITE, "affiches.json")):
    with open(os.path.join(SITE, "affiches.json"), encoding="utf-8") as f:
        AFFICHES = json.load(f)

sys.path.insert(0, SITE)
from medias import outil  # noqa: E402

FFMPEG, FFPROBE = outil("ffmpeg"), outil("ffprobe")


def lister():
    """[(numéro, dossier, [fichiers])] dans l'ordre des dossiers."""
    base, res = os.path.join(RACINE, DOSSIER), []
    for d in sorted(os.listdir(base)):
        if os.path.isdir(os.path.join(base, d)):
            res.append((d[-3:], d, sorted(f for f in os.listdir(os.path.join(base, d)) if f.lower().endswith((".mp4", ".jpg")))))
    return res


def lab(rgb):
    v = np.asarray(rgb, float) / 255
    v = np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
    m = np.cbrt(v @ np.array([[0.4122214708, 0.2119034982, 0.0883024619], [0.5363325363, 0.6806995451, 0.2817188376], [0.0514459929, 0.1073969566, 0.6299787005]]))
    return m @ np.array([[0.2104542553, 1.9779984951, 0.0259040371], [0.7936177850, -2.4285922050, 0.7827717662], [-0.0040720468, 0.4505937099, -0.8086757660]])


def hexa(c):
    return "#%02x%02x%02x" % tuple(int(round(float(x))) for x in c)


def couleurs(px):
    """Trois couleurs : la plus présente, puis les plus présentes assez éloignées d'elle."""
    q = Image.fromarray(px.reshape(1, -1, 3).astype(np.uint8)).quantize(12, method=Image.Quantize.MEDIANCUT)
    pal = np.array(q.getpalette()[:36]).reshape(-1, 3)
    n = np.bincount(np.asarray(q).ravel(), minlength=len(pal)).astype(float)
    L = lab(pal)
    poids = n * (0.25 + np.minimum(np.hypot(L[:, 1], L[:, 2]), 0.2) * 8) * (L[:, 0] > 0.22)
    pris = [int(np.argmax(poids))]
    for seuil in (0.14, 0.12):
        loin = np.min(np.linalg.norm(L[:, None] - L[pris][None], axis=2), axis=1) > seuil
        pris.append(int(np.argmax(np.where(loin, poids, -1))) if loin.any() else pris[-1])
    return [hexa(pal[k]) for k in pris]


def lueur(im):
    """La couleur que l'image jette autour d'elle : moyenne pesée par la clarté et la vivacité."""
    p = im.reshape(-1, 3).astype(float)
    haut, bas = p.max(1), p.min(1)
    k = (haut / 255) ** 2 * (0.15 + (haut - bas) / 255) + 1e-6
    return hexa((p * k[:, None]).sum(0) / k.sum())


def mesures(px):
    L = lab(px)
    C = np.hypot(L[:, 1], L[:, 2])
    return {"L": round(float(L[:, 0].mean()), 4), "Lsd": round(float(L[:, 0].std()), 4), "C": round(float(C.mean()), 4), "a": round(float(L[:, 1].mean()), 4), "b": round(float(L[:, 2].mean()), 4)}


def video(num, src):
    j = json.loads(subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,avg_frame_rate", "-of", "json", src], capture_output=True, creationflags=SANS_FENETRE).stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    d = float(j["format"]["duration"])
    f = min(25, max(4, 480 / d))
    brut = subprocess.run([FFMPEG, "-v", "error", "-threads", "2", "-i", src, "-an", "-vf", f"fps={f:.4f},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, creationflags=SANS_FENETRE).stdout
    n = len(brut) // (W * H * 3)
    assert n > 10, "vidéo illisible"
    I = np.frombuffer(brut, np.uint8, n * W * H * 3).reshape(n, H, W, 3)
    ks = [min(n - 1, int((k + 0.5) * n / NB)) for k in range(NB)]
    Image.fromarray(np.concatenate([I[k] for k in ks], axis=1)).save(os.path.join(MINI, f"p-{num}.jpg"), quality=78)
    Image.fromarray(np.transpose(I[:, :, W // 2 - 1:W // 2 + 1].mean(axis=2), (1, 0, 2)).astype(np.uint8)).resize((640, 160), Image.Resampling.LANCZOS).save(os.path.join(MINI, f"t-{num}.jpg"), quality=80)
    note = [float(lab(I[k, ::3, ::3].reshape(-1, 3))[:, 0].std() + 1.5 * np.hypot(*lab(I[k, ::3, ::3].reshape(-1, 3))[:, 1:].T).mean() + 0.3 * lab(I[k, ::3, ::3].reshape(-1, 3))[:, 0].mean()) for k in ks]
    t = AFFICHES.get(num, (ks[int(np.argmax(note))] + 0.5) / f)
    subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", src, "-frames:v", "1", "-vf", "scale=432:768:force_original_aspect_ratio=increase,crop=432:768", "-q:v", "3", os.path.join(MINI, f"s-{num}.jpg")], capture_output=True, creationflags=SANS_FENETRE)
    pas = max(1, n // 60)
    px = I[::pas, ::4, ::4].reshape(-1, 3)
    petit = I[:, ::8, ::8].astype(np.int16)
    coupes = np.abs(np.diff(petit, axis=0)).mean(axis=(1, 2, 3))
    return {"type": "video", "duree": round(d, 3), "w": v["width"], "h": v["height"], "t": round(t, 2), "c": couleurs(px), "lueur": [lueur(I[min(n - 1, int(k * 0.5 * f)), ::4, ::4]) for k in range(int(d * 2) + 1)],
            "mouv": round(float(coupes.mean() * f / 255), 4), "plans": int((coupes > 38).sum()) + 1, **mesures(px)}


def album(num, d, fichiers):
    vues, px = [], []
    for k, f in enumerate(fichiers, 1):
        with Image.open(os.path.join(d, f)) as im:
            im = im.convert("RGB")
            w, h = im.size
            im.thumbnail((512, 512), Image.Resampling.LANCZOS)
            im.save(os.path.join(MINI, f"a-{num}-{k:02d}.jpg"), quality=82)
            p = np.asarray(im.resize((48, 48))).reshape(-1, 3)
        vues.append({"f": f, "w": w, "h": h, "c": couleurs(p), "l": lueur(p)})
        px.append(p)
    px = np.concatenate(px)
    return {"type": "album", "duree": 0, "w": vues[0]["w"], "h": vues[0]["h"], "c": couleurs(px), "vues": vues, "mouv": 0, "plans": len(vues), **mesures(px)}


def main():
    os.makedirs(MINI, exist_ok=True)
    os.makedirs(CACHE, exist_ok=True)
    chemin = os.path.join(CACHE, "souvenirs.json")
    cache = {}
    if os.path.isfile(chemin):
        with open(chemin, encoding="utf-8") as f:
            cache = json.load(f)

    def un(x):
        num, d, fichiers = x
        plein = os.path.join(RACINE, DOSSIER, d)
        cle = f"{AFFICHES.get(num, '')}|" + "|".join(f"{f}:{os.path.getsize(os.path.join(plein, f))}" for f in fichiers)
        if cache.get(num, {}).get("cle") == cle and os.path.isfile(os.path.join(MINI, f"p-{num}.jpg" if fichiers[0].endswith(".mp4") else f"a-{num}-01.jpg")):
            return num, cache[num]
        r = video(num, os.path.join(plein, fichiers[0])) if fichiers[0].lower().endswith(".mp4") else album(num, plein, fichiers)
        return num, {**r, "dossier": d, "fichiers": fichiers, "poids": sum(os.path.getsize(os.path.join(plein, f)) for f in fichiers), "cle": cle}

    res = {}
    with ThreadPoolExecutor(6) as ex:
        for k, (num, r) in enumerate(ex.map(un, lister()), 1):
            res[num] = r
            if k % 20 == 0:
                print(f"  {k} souvenirs mesurés", flush=True)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, separators=(",", ":"))
    print(f"Souvenirs : {len(res)} ({sum(r['type'] == 'video' for r in res.values())} vidéos)", flush=True)


if __name__ == "__main__":
    main()
