# -*- coding: utf-8 -*-
"""Copies H.264 des vidéos HEVC, dans _site/videos/, sans jamais modifier un original.

Edge et Firefox ne montrent pas les images d'une vidéo HEVC sans extension Windows : on n'entend que le son.
Usage : python -X utf8 _site/videos.py (ne refait que ce qui manque ; demande ffmpeg et une carte NVIDIA)"""
import glob
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from medias import outil

SITE = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(SITE, "videos")


def sonder(f):
    r = subprocess.run([outil("ffprobe"), "-v", "error", "-show_entries", "stream=codec_type,codec_name:format=duration", "-of", "default=nw=1:nk=1", f], capture_output=True, text=True, check=True).stdout.split()
    return r[:-1], float(r[-1])


def copier(f):
    sortie = os.path.join(SORTIE, os.path.basename(f))
    codecs, duree = sonder(f)
    if "hevc" not in codecs:
        return None
    if not os.path.isfile(sortie):
        tmp = sortie + ".part.mp4"
        # -cq 31 : fidélité SSIM 0,99 sur un essai, pour environ deux fois le poids de l’original
        subprocess.run([outil("ffmpeg"), "-v", "error", "-y", "-hwaccel", "d3d11va", "-i", f, "-map", "0:v:0", "-map", "0:a:0?", "-c:v", "h264_nvenc", "-preset", "slow", "-profile:v", "high", "-rc", "vbr", "-cq", "31", "-b:v", "0",
                        "-pix_fmt", "yuv420p", "-g", "60", "-c:a", "copy" if "aac" in codecs else "aac", "-movflags", "+faststart", tmp], check=True)
        os.replace(tmp, sortie)
    c, d = sonder(sortie)
    assert "h264" in c and "hevc" not in c and len(c) == len(codecs) and abs(d - duree) < 0.5, f"{f} : copie {c} de {d:.1f} s pour {codecs} de {duree:.1f} s"
    return os.path.getsize(sortie)


if __name__ == "__main__":
    os.makedirs(SORTIE, exist_ok=True)
    fichiers = sorted(glob.glob(os.path.join(SITE, "..", "Video_Souviens_Toi", "*", "*.mp4")))
    with ThreadPoolExecutor(5) as ex:
        poids = [p for p in ex.map(copier, fichiers) if p]
    print(f"{len(poids)} copies H.264 sur {len(fichiers)} vidéos, {sum(poids) / 1e6:.0f} Mo dans _site/videos/")
    sys.exit(0 if poids else 1)
