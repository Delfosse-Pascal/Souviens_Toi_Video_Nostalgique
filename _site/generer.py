# -*- coding: utf-8 -*-
r"""Diachrome : générateur du site de Souviens_Toi_Video_Nostalgique. Prompt v11, thème Épices.

Relance (depuis n'importe où) :  python _site\generer.py            (tout, inscription comprise)
                                  python _site\generer.py --sans-inscription
                                  python _site\generer.py --final    (chemins du dossier définitif, sur le Bureau)
Lit   : catalogue.py (titres, dates), objets.json (objets cités), souvenirs.py (mesures des images) et medias.py (mesures des sons). Aucun média n'est modifié.
Écrit : index.html, pages/*.html (126 souvenirs, suite, objets, écoute), _site/ambiances.js, donnees.js, spectres/*.js, site.json, musique.html,
        puis contrôle le contraste (échec = code de sortie 1) et inscrit le site.
"""
import bisect
import datetime
import html
import json
import math
import os
import re
import subprocess
import sys
import unicodedata
from urllib.parse import quote

import numpy as np
from PIL import Image

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

SITE = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(SITE)


def trouver_bureau():
    """Dossier qui contient la bibliothèque des sites : le Bureau, un cran au-dessus du site, plus haut pendant un essai."""
    d = os.path.dirname(RACINE)
    while not os.path.isdir(os.path.join(d, "11111111", "_Bibliotheque_Sites")):
        if os.path.dirname(d) == d:
            return os.path.dirname(RACINE)
        d = os.path.dirname(d)
    return d


BUREAU = trouver_bureau()
MONTEE = "../" if "--final" in sys.argv else os.path.relpath(BUREAU, RACINE).replace("\\", "/") + "/"   # de la racine du site au Bureau
BIBLIO = os.path.join(BUREAU, "11111111", "_Bibliotheque_Sites")
PAGES = os.path.join(RACINE, "pages")
ID = "Souviens_Toi_Video_Nostalgique"
AUJOURDHUI = datetime.date.today().isoformat()
PALETTE = "epices"   # réponse de l'utilisateur : thème 26
NUIT, BLANC, FLAMME, SOIR, TAMPON = "#1c0d14", "#fff4d9", "#ffc53d", "#2b1420", "#a82a16"   # couleurs fixes de l'univers : nuit du salon, carton, lampe, carter, date au tampon

sys.path.insert(0, SITE)
import catalogue  # noqa: E402  (titres, dates, résumés)
import medias  # noqa: E402  (mesures des sons et cache)
import themes  # noqa: E402  (les 36 thèmes du catalogue)
from couleurs import chroma, dist, hexa, hls, hx, lum, mix, oklab, oklch_rgb, ratio, vers_hls  # noqa: E402

MODULES = {
    "galaxie": True, "curseur": True, "dock": True, "roue": True, "inondation": True, "lumiere": True, "aurore": True,
    "revelations": True, "camera": True, "decodage": True, "barre": True, "console": True, "allumage": True, "veille": True,
    "mur": True, "carte": True, "spectre": True, "onde": True, "ruban": True, "du_jour": True, "garde_fou": True, "spectacle": True,
    "sons": True, "suite": True, "panier": True, "ages": True, "temps_etire": True, "mots_souvenirs": True, "petite_tele": True,
    "narration": False, "atelier": False, "capteurs": False, "ia_locale": False, "hud": False, "inclinaison": False, "synesthesie": False,
}
NB_GRAINES = 8


# ------------------------------------------------------------------------------------------------ nombres et mots
assert abs(ratio((255, 255, 255), (0, 0, 0)) - 21) < 1e-6 and hexa(hx("#13547a")) == "#13547a"
assert dist(oklch_rgb(0.7, 0.1, 140), oklch_rgb(0.7, 0.1, 140)) == 0 and hexa(oklch_rgb(1, 0, 0)) == "#ffffff"


def nombre(x, d=1):
    x = math.floor(x * 10 + 0.5) / 10 if d == 1 else x   # 6,25 donne 6,3, comme S.cadence
    s = f"{x:,.{d}f}".replace(",", "\u202f").replace(".", ",")
    return s[:-2] if d == 1 and s.endswith(",0") else s

def duree_fr(s):
    """Même règle que S.duree : arrondi avant découpe, jamais « 0,0 s »."""
    if s < 9.95:
        return f"{nombre(max(1, math.floor(s * 10 + 0.5)) / 10)}\u00a0s"
    s = math.floor(s + 0.5)
    if s < 60:
        return f"{s}\u00a0s"
    if s < 3600:
        return f"{s // 60}\u00a0min\u00a0{s % 60:02d}\u00a0s"
    return f"{s // 3600}\u00a0h\u00a0{s % 3600 // 60:02d}\u00a0min"


def mmss(s):
    s = int(round(s))
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


assert duree_fr(4.24) == "4,2\u00a0s" and duree_fr(4.25) == "4,3\u00a0s" and duree_fr(0.01) == "0,1\u00a0s" and duree_fr(59.7) == "1\u00a0min\u00a000\u00a0s"
assert duree_fr(131) == "2\u00a0min\u00a011\u00a0s" and nombre(1771, 0) == "1\u202f771" and mmss(4596) == "1:16:36"


# ------------------------------------------------------------------------------------------------ catalogue
def sans_accent(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.category(c).startswith("M")).lower()


def quand(m):
    """La date telle qu'on la connaît : une année, une décennie, ou rien."""
    return str(m["an"]) if m["an"] else f"Années {m['dec'] % 100 if m['dec'] < 2000 else m['dec']}" if m["dec"] else "Époque non dite"


def mesure(m):
    """Même règle que S.fiche."""
    return duree_fr(m["duree"]) if m["type"] == "video" else pluriel(len(m["vues"]), "image")


def decennie(d):
    return f"années {d % 100 if d < 2000 else d}"


def lire_collection():
    """Les 126 souvenirs : catalogue + mesures + objets cités + place sur la carte (deux axes principaux de l'empreinte)."""
    subprocess.run([sys.executable, os.path.join(SITE, "souvenirs.py")], check=True, capture_output=True)
    mes = medias.lire_json("souvenirs.json", {})
    with open(os.path.join(SITE, "objets.json"), encoding="utf-8") as f:
        objets = {k: v for k, v in json.load(f).items() if len(v) > 1}   # un objet cité une seule fois ne relie rien
    noms = sorted(objets, key=sans_accent)
    assert set(mes) == set(catalogue.S), "dossiers et catalogue ne correspondent pas"
    M = [{**mes[n], "affiche": mes[n].get("t", 0), **catalogue.S[n], "i": i, "id": "s" + n, "page": f"souvenir-{n}.html"} for i, n in enumerate(sorted(mes))]
    for m in M:
        m["objets"] = sorted(([k, objets[o][m["num"]]] for k, o in enumerate(noms) if m["num"] in objets[o]), key=lambda x: x[1])
    X = np.array([[m["L"], m["Lsd"], m["C"], m["a"], m["b"], math.log1p(m["mouv"] * 100), math.log(m["plans"] / max(m["duree"], 20)), ((m["an"] or (m["dec"] or 1983) + 5) - 1990) / 8, 1.5 * (m["type"] == "album")] for m in M])
    X = (X - X.mean(0)) / X.std(0)
    U, s, _ = np.linalg.svd(X, full_matrices=False)
    P = U[:, :2] * s[:2]
    P = P / np.abs(P).max(0)
    D = np.linalg.norm(X[:, None] - X[None], axis=2)
    for m, p, d in zip(M, P, D):
        m["x"], m["y"], m["vois"] = float(p[0]), float(p[1]), [int(k) for k in np.argsort(d, kind="stable") if k != m["i"]][:3]
    return M, noms, objets, float((s[:2] ** 2).sum() / (s ** 2).sum())


def lire_musiques(M):
    """Les mp3, du plus long au plus court ; chacun prend les couleurs d'un souvenir, réparties sur la collection. Rattache aussi à chaque vidéo la mesure de son propre son."""
    src, an = medias.recenser(), medias.lire_json("analyses.json", {})
    if set(src) != set(an):
        subprocess.run([sys.executable, os.path.join(SITE, "medias.py")], check=True)
        an = medias.lire_json("analyses.json", {})
    par = {f"{m['dossier']}/{m['fichiers'][0]}": m for m in M}
    l = []
    for k, s in src.items():
        v = par.get("/".join(s["rel"].split("/")[-2:]))
        if v:
            v["son"] = k
        elif k in an:
            l.append({"id": k, "titre": re.sub(r"\s*\([^)]*kbit[^)]*\)", "", os.path.splitext(os.path.basename(s["rel"]))[0]), "rel": s["rel"], "poids": s["poids"], **an[k]})
    l.sort(key=lambda m: -m["duree"])
    vifs = sorted(M, key=lambda m: -chroma(hx(m["c"][0])))[:26]
    for k, m in enumerate(l):
        m["c"] = vifs[k * 2 % len(vifs)]["c"]
    return l


# ------------------------------------------------------------------------------------------------ ambiances (thèmes)
AURORE = 0.16    # voile du moteur de lumière / de l'aurore au fond de page
VERRE = 0.12     # transparence des panneaux de verre


def lum_np(rgb):
    v = rgb / 255
    v = np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
    return v @ np.array([0.2126, 0.7152, 0.0722])


def lums(fonds, T=None):
    """Luminances triées (dédoublonnées) des fonds fixes + des voiles de lumière et de verre teintés par chaque couleur de T."""
    L = [lum(f) for f in fonds]
    if T is not None:
        f, c = np.array(fonds[0], float), np.array(fonds[1], float)
        L += lum_np(f * (1 - AURORE) + T * AURORE).tolist() + lum_np(c * (1 - VERRE) + T * VERRE).tolist()
    return sorted(set(round(x, 7) for x in L))


def pire(c, L):
    """Ratio minimal de c contre une liste triée de luminances de fond (le pire fond est celui de luminance la plus proche)."""
    lc = lum(c)
    i = bisect.bisect(L, lc)
    return min((max(lc, l) + 0.05) / (min(lc, l) + 0.05) for l in L[max(0, i - 1):i + 1])


def ajuster(c, L, cible, sens):
    h, l, s = vers_hls(c)
    for _ in range(120):
        col = hls(h, l, s)
        if pire(col, L) >= cible:
            return col
        l = min(1.0, max(0.0, l + 0.01 * sens))
    col = (255, 255, 255) if sens > 0 else (0, 0, 0)
    assert pire(col, L) >= cible, (hexa(c), cible)
    return col


def ambiance(cs, T, fond_nuit=None, fond_jour=None):
    """Six couleurs par mode. La teinte des fonds vient de la couleur la plus saturée ; les accents sont celles qui le restent après ajustement."""
    h0, _, s0 = vers_hls(max(cs, key=chroma))
    res = {}
    for mode in ("jour", "nuit"):
        if mode == "nuit":   # la nuit (fond imposé par une palette : son « fond nuit »)
            fond, carte_, sens = hls(h0, 0.065, min(s0, 0.55)), hls(h0, 0.12, min(s0, 0.45)), +1
            if fond_nuit:
                fond = hx(fond_nuit)
                carte_ = mix(mix(fond, (255, 255, 255), 0.06), max(cs, key=chroma), 0.08)
            texte0, bord0 = hls(h0, 0.93, 0.35), hls(h0, 0.5, 0.3)
        else:                # le jour
            fond, carte_, sens = hls(h0, 0.95, min(s0, 0.55)), hls(h0, 0.985, 0.5), -1
            if fond_jour:
                fond = hx(fond_jour)
                carte_ = mix(fond, (255, 255, 255), 0.6)
            texte0, bord0 = hls(h0, 0.13, 0.5), hls(h0, 0.5, 0.3)
        L = lums([fond, carte_], T)
        texte = ajuster(texte0, L, 7.0, sens)
        k = max(range(len(cs)), key=lambda k: chroma(ajuster(cs[k], L, 4.8, sens)))
        a1 = ajuster(cs[k], L, 4.8, sens)
        a2 = max((ajuster(c, L, 3.3, sens) for j, c in enumerate(cs) if j != k), key=chroma)
        Lb = lums([fond, carte_])
        bord = ajuster(bord0, Lb, 3.0, sens)
        res[mode] = [hexa(x) for x in (fond, carte_, texte, a1, a2, bord)]
        res[mode + "_min"] = {"texte": pire(texte, L), "accent1": pire(a1, L), "accent2": pire(a2, L),
                              "bordure": pire(bord, Lb), "fond/accent1": ratio(fond, a1)}
    return res


def graines(M):
    """NB_GRAINES thèmes pris dans les souvenirs : les plus éloignés les uns des autres (OKLab), rangés par teinte. Rend aussi le thème le plus proche de chaque souvenir."""
    L = np.array([[*oklab(hx(m["c"][0])), *(0.5 * np.array(oklab(hx(m["c"][1]))))] for m in M])
    pris = [int(np.argmax([chroma(hx(m["c"][0])) for m in M]))]
    while len(pris) < NB_GRAINES:
        pris.append(int(np.argmax(np.min(np.linalg.norm(L[:, None] - L[pris][None], axis=2), axis=1))))
    pris.sort(key=lambda k: (chroma(hx(M[k]["c"][0])) < 0.03, math.atan2(L[k][2], L[k][1])))
    res = {"souvenir-" + M[k]["num"]: {"n": M[k]["t"], "g": M[k]["c"][:2]} for k in pris}
    return res, {m["num"]: "souvenir-" + M[pris[int(np.argmin(np.linalg.norm(L[pris] - L[m["i"]], axis=1)))]]["num"] for m in M}


def palettes(T):
    return {slug: {"n": nom, "g": cs, "a": ambiance([hx(c) for c in cs], T, fn, fj), "p": 1, "f": themes.famille(n)} for n, slug, nom, cs, fn, fj in themes.roue()}


# ------------------------------------------------------------------------------------------------ HTML commun
E = html.escape
EXT = """<link rel="canonical" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/">
<link rel="icon" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/favicondepascal.png" type="image/png">
<link rel="icon" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/favicondepascal.ico" type="image/x-icon">
<link rel="stylesheet" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/style.css">
<link rel="stylesheet" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/basedusite.css">
<script src="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/script.js" defer></script>
<script src="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/menu.js" defer></script>"""
SOCIAL = """<nav class="social-menu" aria-label="Réseaux sociaux">
  <ul>
    <li><a href="https://fr.pinterest.com/pascal509/mes-tableaux-tous-genre/" target="_blank" rel="noopener">Pinterest</a></li>
    <li><a href="https://www.flickr.com/photos/delfossepascal" target="_blank" rel="noopener">Flickr</a></li>
    <li><a href="https://www.tumblr.com/lestoilesdepascal" target="_blank" rel="noopener">Tumblr</a></li>
    <li><a href="https://x.com/PascalDelfossee" target="_blank" rel="noopener">X</a></li>
    <li><a href="https://www.youtube.com/c/DelfossePascal" target="_blank" rel="noopener">YouTube</a></li>
  </ul>
</nav>"""

def bouton_dock(ident, glyphe, lib, extra=""):
    return (f'<button id="{ident}" class="dock-btn" type="button"{extra}><span class="dock-ico" aria-hidden="true">'
            f'<span class="glyphe">{glyphe}</span></span><span class="dock-lib">{lib}</span></button>')

def dock(R):
    """Barre de commandes fixée en haut ; ordre imposé (prompt §8-D) : Accueil, Police, Thèmes, Musique, puis Console, Hasard, Spectacle."""
    b = [f'<a id="btn-accueil" class="dock-btn" href="{R}index.html" aria-label="Accueil"><span class="dock-ico" aria-hidden="true"><span class="glyphe">⌂</span></span><span class="dock-lib">Accueil</span></a>',
         '<button id="btn-police" class="dock-btn" type="button" aria-label="Changer de police"><span class="dock-ico" aria-hidden="true"><span class="glyphe glyphe-police">Aa</span></span><span class="dock-lib">Calligraphie</span></button>',
         bouton_dock("btn-ambiances", "◐", "Thèmes", ' aria-haspopup="dialog" aria-expanded="false" aria-label="Thèmes : ouvrir la roue des thèmes"'),
         '<button id="btn-musique" class="dock-btn" type="button" aria-label="Musique : ouvrir le lecteur en fenêtre"><span class="dock-ico" aria-hidden="true"><i class="eq"><b></b><b></b><b></b></i><span class="glyphe">♫</span></span><span class="dock-lib">Musique</span></button>',
         bouton_dock("btn-console", "⌘", "Console", ' aria-haspopup="dialog" aria-expanded="false" aria-label="Console de bord (Ctrl+K)" aria-keyshortcuts="Control+K /"'),
         bouton_dock("btn-hasard", "⚄", "Hasard", ' aria-label="Un souvenir au hasard"'),
         bouton_dock("btn-spectacle", "✺", "Spectacle", ' aria-haspopup="dialog" aria-label="Spectacle : les souvenirs en plein écran"')]
    return '<div class="dock" role="toolbar" aria-label="Outils du site">\n  ' + "\n  ".join(b) + "\n</div>"


def page(titre, desc, R, corps, attrs="", lecteur=False, classe="", modules=()):
    B = ("../" if R else "") + MONTEE
    corps = re.sub(r" ([:;?!»%])(?=[\s<.,\"])", "\u00a0\\1", corps).replace("« ", "«\u00a0").replace(" · ", " ·\u00a0")   # jamais de signe orphelin en bout de ligne
    css = "" if lecteur else f'\n<link rel="stylesheet" href="{R}_site/pieces.css">'
    css += "".join(f'\n<link rel="stylesheet" href="{R}_site/{m}.css">' for m in modules)
    tete = f"""<!DOCTYPE html>
<html lang="fr" data-racine="{R}" data-bureau="{B}"{attrs}{' data-lecteur' if lecteur else ''}>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(titre)}</title>
<meta name="description" content="{E(desc)}">
{EXT}
<!-- Nos fichiers APRÈS les externes : ils ont le dernier mot. capacites.js et ambiances.js sont synchrones (radar, anti-flash) -->
<script src="{R}_site/capacites.js"></script>
<script src="{R}_site/ambiances.js"></script>
<link rel="stylesheet" href="{R}_site/site.css">{css}
<script src="{B}11111111/_Bibliotheque_Sites/sites.js" defer></script>
<script src="{R}_site/donnees.js" defer></script>
<script src="{R}_site/site.js" defer></script>"""
    if lecteur:
        return tete + f'\n</head>\n<body class="{classe}">\n{corps}\n</body>\n</html>\n'
    js = "".join(f'\n<script src="{R}_site/{m}.js" defer></script>' for m in modules)
    return tete + f"""
<script src="{R}_site/effets.js" defer></script>
<script src="{R}_site/lumiere.js" defer></script>{js}
</head>
<body class="{classe}">
<a class="saut" href="#contenu">Aller au contenu</a>
{dock(R)}
{SOCIAL}
<header class="ancre-menu"></header>
<canvas id="lumiere" aria-hidden="true"></canvas>
<div id="aurore" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
<div id="barre-lecture" aria-hidden="true"></div>
<svg class="filtres" width="0" height="0" aria-hidden="true" focusable="false"><filter id="verre" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".008 .013" numOctaves="2" seed="7"/><feDisplacementMap in="SourceGraphic" scale="22" xChannelSelector="R" yChannelSelector="G"/></filter></svg>
{corps}
<footer class="ruban" aria-label="Tous les souvenirs"></footer>
</body>
</html>
"""


def ecrire(chemin, texte):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8", newline="\n") as f:
        f.write(texte)


def graphemes(texte):
    out = []
    for ch in texte:
        if out and unicodedata.category(ch).startswith("M"):
            out[-1] += ch
        else:
            out.append(ch)
    return out


def titre_cinetique(texte, balise="h1", ident="titre-site"):
    """Lettres groupées par mot (la ligne ne se coupe qu'entre deux mots) ; avant d'apparaître, chaque lettre est un cache de diapositive vide (calque ::before)."""
    i, mots = 0, []
    for mot in texte.split(" "):
        g = graphemes(mot)
        mots.append('<span class="mot">' + "".join(f'<span class="l" style="--i:{i + k}">{E(ch)}</span>' for k, ch in enumerate(g)) + "</span>")
        i += len(g) + 1
    return f'<{balise} id="{ident}" class="titre-cinetique" aria-label="{E(texte)}"><span aria-hidden="true">{" ".join(mots)}</span></{balise}>'


def fil(R, *etapes):
    t = f'<nav class="fil" aria-label="Fil d’Ariane"><a href="{R}index.html">Accueil</a>'
    for nom, lien in etapes:
        t += '<span aria-hidden="true"> › </span>' + (f'<a href="{lien}">{E(nom)}</a>' if lien else f'<span aria-current="page">{E(nom)}</span>')
    return t + "</nav>"

def pluriel(n, mot, mots=None):
    return f"{nombre(n, 0)} {(mots or mot + 's') if n > 1 else mot}"


# ------------------------------------------------------------------------------------------------ cartes et pages
def tampon(m):
    """La date au tampon rouge, en bas du carton."""
    return f'<b class="tampon">{E(quand(m))}</b>'


def carte(m, R, balise="article"):
    """Une diapositive : carton crème, fenêtre 9:16, titre à la main, date au tampon (mêmes balises que carte() dans effets.js)."""
    return (f'<{balise} class="diapo" data-i="{m["i"]}" style="--c1:{m["c"][0]};--c2:{m["c"][1]}"><a class="diapo-lien" href="{R}pages/{m["page"]}"><span class="diapo-vue"><img src="{R}_site/miniatures/s-{m["num"]}.jpg" alt="" width="432" height="768" loading="lazy" decoding="async"></span>'
            f'<span class="diapo-titre">{E(m["t"])}</span><span class="diapo-meta">{tampon(m)}<small>{mesure(m)}</small></span><em class="diapo-age" data-age="{m["i"]}" hidden></em></a></{balise}>')


def projection(m, k):
    return (f'<a class="projection" data-i="{m["i"]}" data-place="{k}" href="pages/{m["page"]}" aria-label="{E(m["t"])}, {E(quand(m).lower())}"><img src="_site/miniatures/s-{m["num"]}.jpg" alt="" width="432" height="768"{" fetchpriority=high" if k == 1 else ""} decoding="async">'
            f'<span class="projection-date" aria-hidden="true">{E(quand(m))}</span></a>')


def frise(M):
    """Les années en lignes, une ligne par décennie ; l'âge se pose sous chaque année."""
    h = ""
    for d in sorted({m["dec"] for m in M if m["dec"]}):
        ans, lib = sorted({m["an"] for m in M if m["an"] and m["dec"] == d}), decennie(d)
        groupes = [(str(a), f'data-an="{a}"', [m for m in M if m["an"] == a]) for a in ans] + [("sans année précise", f'data-dec="{d}"', [m for m in M if m["dec"] == d and not m["an"]])]
        nb = sum(len(g[2]) for g in groupes)
        h += f'<li class="decennie"><h3><span>{lib.split()[1]}</span> <small>{pluriel(nb, "souvenir")}</small></h3><div class="decennie-ans">'
        for nom, attr, l in groupes:
            if l:
                h += f'<div class="annee" {attr}><p><b>{nom}</b><em class="annee-age" hidden></em></p><div class="annee-vues">' + "".join(
                    f'<a href="pages/{m["page"]}" data-i="{m["i"]}" aria-label="{E(m["t"])}, {E(quand(m).lower())}" tabindex="-1"><img src="_site/miniatures/s-{m["num"]}.jpg" alt="" width="432" height="768" loading="lazy" decoding="async"></a>' for m in l) + "</div></div>"
        h += "</div></li>"
    return f'<ol class="frise" id="frise">{h}</ol>'


def liens(l, R):
    return "".join(f'<li><a href="{R}pages/{m["page"]}">{E(m["t"])}</a></li>' for m in l)


FORM_AGE = """<form class="naissance" id="{0}-form" novalidate><label for="{0}">Ton année de naissance</label><span class="naissance-champ"><input id="{0}" type="text" inputmode="numeric" maxlength="4" autocomplete="bday-year" placeholder="1978" aria-describedby="{0}-dit"><button type="submit" class="bouton bouton-plein">Voir mes âges</button></span><small id="{0}-dit" aria-live="polite">Elle reste dans ce navigateur.</small></form>"""


def page_accueil(M, mus, noms):
    n, vid = len(M), [m for m in M if m["type"] == "video"]
    alb = [m for m in M if m["type"] == "album"]
    total = duree_fr(sum(m["duree"] for m in vid))
    heros = [next(m for m in M if m["num"] == x) for x in ("111", "087", "019")]
    corps = f"""<main id="contenu" class="accueil">
<section class="hero soir" id="zone-mur" aria-labelledby="titre-site">
  <div class="hero-texte">
    {titre_cinetique("Diachrome")}
    <p class="sous-titre">Éteins la lumière. <span data-compte="{n}">{n}</span> souvenirs de 1976 à 2010 attendent dans le projecteur\u00a0: <span data-compte="{len(vid)}">{len(vid)}</span> vidéos et <span data-compte="{len(alb)}">{len(alb)}</span> albums d’images.</p>
    {FORM_AGE.format("naissance")}
    <div class="actions"><a class="bouton" href="pages/suite.html">▶ Vidéos à la suite</a><button type="button" class="bouton" data-spectacle>✺ Spectacle</button></div>
  </div>
  <div class="hero-toile" id="zone-toile">{"".join(projection(m, k) for k, m in enumerate(heros))}</div>
  <button type="button" class="mini hero-pause" id="hero-pause">❚❚ Arrêter les images</button>
</section>

<section class="presentation revele" aria-labelledby="t-presentation">
  <h2 id="t-presentation" class="titre-section">La dernière soirée diapos</h2>
  <div class="presentation-corps">
    <p class="intro">Nous sommes en 2077. Il reste un salon, un papier peint à ronds et un projecteur dont la lampe n’a jamais grillé. Chaque diapositive contient un <strong>souvenir</strong>\u00a0: une vidéo entière ou un album. En tout, {total} de vidéo, du premier flipper au dernier slow.</p>
    <p class="intro">Donne ton année de naissance\u00a0: chaque diapositive dira quel âge tu avais. Le mur du salon prend les couleurs de ce que tu regardes, et la lampe suit la voix et la musique.</p>
    <p class="intro">Les diapositives du haut changent la police et les thèmes, ouvrent la musique, tirent un souvenir au hasard. <kbd>Ctrl</kbd> <kbd>K</kbd> cherche partout\u00a0: un titre, une année, un objet comme «\u00a0flipper\u00a0».</p>
  </div>
</section>

<section class="panier-section soir" aria-labelledby="t-panier">
  <div class="panier-tete"><h2 id="t-panier" class="titre-section">Le grand panier</h2>
  <p class="intro">Le panier, c’est le magasin rond d’un projecteur\u00a0: une fente par diapositive. Fais-le tourner, lève celle que tu veux, ouvre-la.</p></div>
  <div id="panier"></div>
  <details class="panier-liste"><summary>Les mêmes {n} souvenirs en liste, voisin après voisin</summary><ol>{liens(chaine(M), "")}</ol></details>
</section>

<section class="frise-section revele" id="ages" aria-labelledby="t-frise">
  <h2 id="t-frise" class="titre-section">L’âge que tu avais</h2>
  <p class="intro">Les années viennent de ce que les vidéos montrent ou disent. Quand elles ne donnent qu’une décennie, rien n’est inventé. {sum(not m["dec"] for m in M)} souvenirs ne disent aucune époque\u00a0: ils sont dans le mur, plus bas.</p>
  {FORM_AGE.format("naissance-2")}
  {frise(M)}
</section>

<section class="du-jour revele" aria-labelledby="t-jour">
  <h2 id="t-jour" class="titre-section">Le souvenir du jour</h2>
  <div id="souvenir-du-jour" class="jour-carte"></div>
</section>

<section class="salles revele" aria-labelledby="t-salles">
  <h2 id="t-salles" class="titre-section">Trois autres pièces</h2>
  <ul class="salles-liste">
    <li><a class="salle" href="pages/suite.html"><b>Vidéos à la suite</b><span>Les {len(vid)} vidéos s’enchaînent toutes seules, {total} au total. Choisis une décennie, ou seulement tes années.</span></a></li>
    <li><a class="salle" href="pages/objets.html"><b>Les mots-souvenirs</b><span>{len(noms)} objets retrouvés dans les voix et les textes affichés. Un clic mène à la bonne seconde, ou à la bonne image.</span></a></li>
    <li><a class="salle" href="pages/ecoute.html"><b>La salle d’écoute</b><span>{pluriel(len(mus), "morceau", "morceaux")}, {duree_fr(sum(m["duree"] for m in mus))} en tout, avec leur onde et leur spectre.</span></a></li>
  </ul>
</section>

<section id="mur" class="mur-section" aria-labelledby="t-mur">
  <h2 id="t-mur" class="titre-section">Toutes les diapositives</h2>
  <div class="mur-outils panneau">
    <label class="champ">Rechercher <input id="mur-recherche" type="search" autocomplete="off" placeholder="flipper, 1987, Noël…"></label>
    <label class="champ">Trier <select id="mur-tri"></select></label>
    <div id="mur-dec" class="filtres" role="group" aria-label="Décennie"></div>
    <div id="mur-type" class="filtres" role="group" aria-label="Sorte de souvenir"></div>
  </div>
  <p class="mur-compte" aria-live="polite">{n} souvenirs</p>
  <div class="mur" id="mur-grille">{"".join(carte(m, "") for m in M)}</div>
</section>
</main>"""
    ecrire(os.path.join(RACINE, "index.html"), page(f"Diachrome · {n} souvenirs de 1976 à 2010", f"{len(vid)} vidéos et {len(alb)} albums, de 1976 à 2010, dans un salon de projection\u00a0: un panier de diapositives, une frise qui dit l’âge que tu avais, hors ligne.",
                                                    "", corps, ' data-page="accueil"', classe="page-accueil", modules=("panier",)))


def chaine(M):
    """Un chemin qui va toujours au plus proche voisin pas encore vu : la carte, en liste."""
    P, reste, ch = np.array([[m["x"], m["y"]] for m in M]), set(range(1, len(M))), [0]
    while reste:
        k = min(reste, key=lambda j: (np.linalg.norm(P[j] - P[ch[-1]]), j))
        ch.append(k)
        reste.remove(k)
    return [M[k] for k in ch]


def projecteur(m, R, suite=False):
    """L'écran, ses commandes et le temps étiré ; projection.js prend la main, sans lui les commandes du navigateur restent."""
    if m["type"] == "album":
        vue = f'{R}{medias_rel(m, 0)}'
        return f"""<div class="ecran ecran-album" data-i="{m["i"]}"><a class="ecran-image" href="{vue}" target="_blank" rel="noopener"><img src="{vue}" alt="{E(m["t"])}, image 1 sur {len(m["vues"])}" width="{m["w"]}" height="{m["h"]}"></a></div>
  <div class="ecran-commandes" hidden><button type="button" class="rond" data-album="-1" aria-label="Image précédente">←</button><button type="button" class="rond grand" data-album="jouer" aria-label="Projeter l’album">▶</button><button type="button" class="rond" data-album="1" aria-label="Image suivante">→</button><span class="ecran-temps" aria-live="polite">1 / {len(m["vues"])}</span></div>
  <ol class="planche" aria-label="Les {len(m["vues"])} images">{"".join(f'<li><a href="{R}{medias_rel(m, k)}" data-vue="{k}" aria-label="Image {k + 1}"{" aria-current=true" if not k else ""}><img src="{R}_site/miniatures/a-{m["num"]}-{k + 1:02d}.jpg" alt="" loading="lazy" decoding="async"></a></li>' for k in range(len(m["vues"])))}</ol>"""
    return f"""<div class="ecran ecran-video" data-i="{m["i"]}"{' data-suite' if suite else ''}><video src="{R}{copie(m) or medias_rel(m, 0)}" poster="{R}_site/miniatures/s-{m["num"]}.jpg" preload="metadata" playsinline controls width="{m["w"]}" height="{m["h"]}"></video></div>
  <div class="ecran-commandes" hidden><button type="button" class="rond grand" data-video="jouer" aria-label="Lire la vidéo">▶</button><button type="button" class="rond" data-video="muet" aria-label="Couper le son">♪</button><button type="button" class="rond" data-video="tele" aria-label="Petite télé : la vidéo dans une fenêtre toujours visible" hidden>▣</button><button type="button" class="rond" data-video="plein" aria-label="Plein écran">⛶</button><span class="ecran-temps">0:00 / {mmss(m["duree"])}</span></div>
  <div class="temps-etire" role="slider" tabindex="0" aria-label="Position dans la vidéo : le temps étiré" aria-valuemin="0" aria-valuemax="{m["duree"]:.0f}" aria-valuenow="0"><img src="{R}_site/miniatures/t-{m["num"]}.jpg" alt="" width="640" height="160"><i aria-hidden="true"></i></div>"""


def copie(m):
    """Copie H.264 d'une vidéo HEVC (videos.py) : Edge et Firefox ne montrent pas les images d'une HEVC."""
    return f"_site/videos/{m['fichiers'][0]}" if m["type"] == "video" and os.path.isfile(os.path.join(SITE, "videos", m["fichiers"][0])) else ""


def medias_rel(m, k):
    return quote(f"Video_Souviens_Toi/{m['dossier']}/{m['fichiers'][k]}")


def instant(m, t):
    """L'ancre d'un instant : #t32 pour une vidéo, #v3 pour une image d'album."""
    return (f"#t{t:g}", mmss(t)) if m["type"] == "video" else (f"#v{t}", f"image {t}")


def pages_souvenirs(M, noms, proche):
    R = "../"
    for k, m in enumerate(M):
        av, ap, video = M[k - 1], M[(k + 1) % len(M)], m["type"] == "video"
        cous = [M[j] for j in m["vois"]] + [x for x in sorted((x for x in M if x is not m and x["i"] not in m["vois"]), key=lambda x: ((x["x"] - m["x"]) ** 2 + (x["y"] - m["y"]) ** 2, x["i"]))][:3]
        mots = "".join(f'<li><a class="mini" href="{instant(m, t)[0]}">{E(noms[o])} <small>{instant(m, t)[1]}</small></a></li>' for o, t in m["objets"])
        etire = '<p class="ecran-note">La bande sous la vidéo, c’est le <strong>temps étiré</strong>\u00a0: une colonne de pixels prise au milieu de chaque image, toutes posées côte à côte. Clique dedans pour changer d’instant.</p>' if video else ""
        fait = [("Époque", quand(m)), ("Durée", duree_fr(m["duree"])) if video else ("Album", mesure(m)), ("Plans", f"environ {m['plans']}") if video else None, ("Taille", f"{m['w']}\u00a0×\u00a0{m['h']}\u00a0pixels"), ("Poids", f"{nombre(m['poids'] / 1e6)}\u00a0Mo")]
        corps = f"""<main id="contenu" class="fiche">
{fil(R, ("Toutes les diapositives", "../index.html#mur"), (m["t"], None))}
<div class="fiche-corps soir" id="zone-mur">
<section class="projecteur{"" if video else " de-album"}" id="zone-toile" aria-label="{"Vidéo" if video else "Album"}">
  {projecteur(m, R)}
</section>
<section class="fiche-texte" aria-labelledby="titre-souvenir">
  {titre_cinetique(m["t"], "h1", "titre-souvenir")}
  <p class="fiche-date">{tampon(m)}<em data-age="{m["i"]}" hidden></em></p>
  <p class="intro">{E(m["texte"])}</p>
  <dl class="fiche-faits">{"".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in (f for f in fait if f))}</dl>
  <ul class="couleurs" aria-label="Couleurs dominantes">{"".join(f'<li><button type="button" class="nuance" data-copier="{c}" style="--n:{c}"><i aria-hidden="true"></i>{c}</button></li>' for c in dict.fromkeys(m["c"]))}</ul>
  <div class="actions">{f'<a class="bouton" href="suite.html#s{m["num"]}">▶ Enchaîner à partir d’ici</a>' if video else ""}<button type="button" class="bouton" data-adopter="{proche[m["num"]]}">◐ En faire mon thème</button><a class="bouton" data-origine href="{R}{medias_rel(m, 0)}" target="_blank" rel="noopener">Fichier d’origine</a></div>
  {etire}
</section>
</div>
{f'<section class="fiche-mots" aria-labelledby="t-mots"><h2 id="t-mots" class="titre-section">Ce qu’on y retrouve</h2><ul class="mots">{mots}</ul></section>' if mots else ""}
<section class="cousins" aria-labelledby="t-cousins"><h2 id="t-cousins" class="titre-section">Dans les mêmes tons</h2><div class="mur">{"".join(carte(x, R) for x in cous)}</div></section>
<nav class="voisins" aria-label="Souvenirs voisins"><a class="bouton" href="{av["page"]}" rel="prev">← {E(av["t"])}</a><a class="bouton" href="{ap["page"]}" rel="next">{E(ap["t"])} →</a></nav>
</main>"""
        ecrire(os.path.join(PAGES, m["page"]), page(f"{m['t']} · Diachrome", m["texte"], R, corps, f' data-page="souvenir" data-souvenir="{m["num"]}"', classe="page-souvenir", modules=("projection",)))


def page_suite(M):
    R, vid = "../", [m for m in M if m["type"] == "video"]
    liste = "".join(f'<li><button type="button" class="suite-choix" data-i="{m["i"]}"><img src="{R}_site/miniatures/s-{m["num"]}.jpg" alt="" width="432" height="768" loading="lazy" decoding="async"><span><b>{E(m["t"])}</b><small>{quand(m)} · {mmss(m["duree"])}</small></span></button></li>' for m in vid)
    corps = f"""<main id="contenu" class="suite">
{fil(R, ("Vidéos à la suite", None))}
<div class="fiche-corps soir" id="zone-mur">
<section class="projecteur" id="zone-toile" aria-label="Vidéo en cours">
  {projecteur(vid[0], R, True)}
</section>
<section class="fiche-texte" aria-labelledby="titre-suite">
  {titre_cinetique("Vidéos à la suite", "h1", "titre-suite")}
  <p class="intro">Lance la première\u00a0: les suivantes s’enchaînent. {len(vid)} vidéos, {duree_fr(sum(m["duree"] for m in vid))} en tout.</p>
  <p class="suite-titre" aria-live="polite"><b id="suite-nom">{E(vid[0]["t"])}</b> <small id="suite-place">1 sur {len(vid)}</small></p>
  <div id="suite-dec" class="filtres" role="group" aria-label="Choisir une époque"></div>
  <div class="actions"><button type="button" class="bouton" id="suite-prec">← Précédente</button><button type="button" class="bouton" id="suite-suiv">Suivante →</button><button type="button" class="bouton" id="suite-alea">⤮ Dans le désordre</button><a class="bouton" id="suite-fiche" href="{vid[0]["page"]}">Ouvrir sa fiche</a></div>
</section>
</div>
<section aria-labelledby="t-programme"><h2 id="t-programme" class="titre-section">Le programme</h2><ol class="suite-liste" id="suite-liste">{liste}</ol></section>
</main>"""
    ecrire(os.path.join(PAGES, "suite.html"), page("Vidéos à la suite · Diachrome", f"Les {len(vid)} vidéos de la collection enchaînées, par décennie ou dans le désordre.", R, corps, ' data-page="suite"', classe="page-suite", modules=("projection",)))


def page_objets(M, noms, objets):
    R, par = "../", {m["num"]: m for m in M}
    nuage = "".join(f'<li><a href="#o{k}" style="--p:{min(1, math.log2(len(objets[o])) / 4.8):.2f}">{E(o)}</a></li>' for k, o in enumerate(noms))
    fiches = ""
    for k, o in enumerate(noms):
        l = "".join(f'<li><a class="citation" data-i="{par[n]["i"]}" href="{par[n]["page"]}{instant(par[n], t)[0]}"><img src="{R}_site/miniatures/s-{n}.jpg" alt="" width="432" height="768" loading="lazy" decoding="async"><span><b>{E(par[n]["t"])}</b><small>{quand(par[n])} · {instant(par[n], t)[1]}</small></span></a></li>' for n, t in sorted(objets[o].items(), key=lambda x: (par[x[0]]["an"] or par[x[0]]["dec"] or 3000, x[0])))
        fiches += f'<section class="objet" id="o{k}" aria-labelledby="ot{k}"><h2 id="ot{k}">{E(o[0].upper() + o[1:])} <small>{pluriel(len(objets[o]), "souvenir")}</small></h2><ul class="citations">{l}</ul></section>'
    corps = f"""<main id="contenu" class="objets">
{fil(R, ("Les mots-souvenirs", None))}
<section class="objets-tete" aria-labelledby="titre-objets">
  {titre_cinetique("Les mots-souvenirs", "h1", "titre-objets")}
  <p class="intro">Ces {len(noms)} mots reviennent dans plusieurs souvenirs. Un logiciel les a cherchés dans les voix et dans les textes affichés\u00a0; il a pu en manquer ou en confondre. Chaque lien ouvre la vidéo juste avant le mot, ou l’album à la bonne image.</p>
  <ul class="nuage">{nuage}</ul>
</section>
{fiches}
</main>"""
    ecrire(os.path.join(PAGES, "objets.html"), page("Les mots-souvenirs · Diachrome", f"{len(noms)} objets et lieux cités dans les vidéos et les albums, avec l’instant ou l’image.", R, corps, ' data-page="objets"', classe="page-objets"))


# ------------------------------------------------------------------------------------------------ salle d'écoute, lecteur
def piste(m, R, k):
    pics = "".join("0123456789abcdefghijklmnopqrstuvwxyz"[min(35, round(x * 35))] for x in m["pics"])
    t = E(m["titre"])
    return f"""<article class="piste revele" id="{m['id']}" data-son="{m['id']}" style="--i:{k % 10};--c1:{m['c'][0]};--c2:{m['c'][1]};--c3:{m['c'][2]}">
  <span class="disque"><canvas width="320" height="320" aria-hidden="true"></canvas></span>
  <div class="piste-corps">
    <h2 class="piste-titre">{t}</h2>
    <p class="piste-meta"><span class="duree">{mmss(m["duree"])}</span> · {nombre(m["poids"] / 1e6)} Mo</p>
    <div class="onde onde-cliquable" data-pics="{pics}" role="slider" tabindex="0" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" aria-label="Position dans « {t} » : cliquez sur l’onde ou utilisez les flèches ← →"></div>
    <div class="piste-commandes"><button type="button" class="piste-jouer" aria-label="Écouter « {t} »"><span aria-hidden="true">▶</span></button><span class="piste-temps">0:00 / {mmss(m["duree"])}</span></div>
  </div>
  <audio data-son="{m['id']}" src="{R}{quote(m['rel'])}" preload="none"></audio>
</article>""".replace("cliquez sur l’onde ou utilisez", "clique sur l’onde ou utilise")


def page_ecoute(mus):
    R = "../"
    corps = f"""<main id="contenu" class="ecoute">
{fil(R, ("La salle d’écoute", None))}
<section class="objets-tete" aria-labelledby="titre-ecoute">
  {titre_cinetique("La salle d’écoute", "h1", "titre-ecoute")}
  <p class="intro">{pluriel(len(mus), "morceau", "morceaux")}, {duree_fr(sum(m["duree"] for m in mus))} en tout, du plus long au plus court. Chaque rond du papier peint a seize anneaux, un par bande de fréquences\u00a0: les graves au centre, les aigus au bord. Ils gonflent avec le son. L’onde est mesurée sur la vraie musique\u00a0; clique dedans pour changer d’endroit.</p>
  <p class="actions"><button type="button" class="bouton bouton-plein" id="btn-musique-page">♫ Écouter en se promenant (lecteur en fenêtre)</button></p>
</section>
<section class="pistes" aria-label="Morceaux">{"".join(piste(m, R, i) for i, m in enumerate(mus))}</section>
</main>"""
    ecrire(os.path.join(PAGES, "ecoute.html"), page("La salle d’écoute · Diachrome", f"{pluriel(len(mus), 'morceau', 'morceaux')} avec leur onde et leur spectre réels.", R, corps, ' data-page="ecoute"', classe="page-ecoute"))


def secteurs(m):
    """Les 16 bandes du morceau ramenées entre 0 et 1 (racine : les bandes faibles restent visibles)."""
    b = np.array(m["bandes"], float)
    return [round(float(x), 3) for x in np.sqrt(b / (b.max() + 1e-9))]


def lecteur(mus):
    pl = [{"t": m["titre"], "s": "../" + quote(m["rel"]), "o": round(m["duree"], 2), "z": mmss(m["duree"]), "pics": [round(v, 2) for v in m["pics"][::2]],
           "g": m["c"], "sp": m["id"]} for m in mus]
    corps = f"""<main class="lecteur platine" aria-label="Lecteur de musique">
  <h1 class="platine-titre">♫ La salle d’écoute</h1>
  <div class="platine-scene" aria-hidden="true">
    <svg class="platine-onde" viewBox="-160 -160 320 320"><g id="onde-anneau"></g><circle class="platine-progres" r="152" pathLength="1000"></circle></svg>
    <div class="platine-disque"><canvas id="platine-figure" width="220" height="220" aria-hidden="true"></canvas></div>
  </div>
  <p id="titre-piste" class="titre-piste" aria-live="polite">…</p>
  <div class="temps"><span id="temps-ecoule">0:00</span><input id="progression" type="range" min="0" max="1000" value="0" aria-label="Position dans le morceau"><span id="temps-total">0:00</span></div>
  <div class="commandes">
    <button type="button" id="btn-alea" aria-pressed="false" aria-label="Aléatoire">⤮</button>
    <button type="button" id="btn-prec" aria-label="Précédent">⏮&#xFE0E;</button>
    <button type="button" id="btn-lecture" class="btn-lecture" aria-label="Lecture">▶</button>
    <button type="button" id="btn-suiv" aria-label="Suivant">⏭&#xFE0E;</button>
    <button type="button" id="btn-repet" aria-pressed="false" aria-label="Répéter la liste">↻</button>
  </div>
  <label class="volume">Volume <input id="volume" type="range" min="0" max="1" step="0.01" value="1"><span id="volume-val">100 %</span></label>
  <p id="vide" class="vide" hidden>Aucune musique dans ce dossier.</p>
  <ol id="liste" class="liste-pistes"></ol>
  <audio id="audio" preload="metadata"></audio>
</main>
<script>window.PLAYLIST = {json.dumps(pl, ensure_ascii=False).replace("</", "<\\/")};</script>
<script src="lecteur.js" defer></script>
<script src="platine.js" defer></script>"""
    ecrire(os.path.join(SITE, "musique.html"), page("♫ La salle d’écoute · Diachrome", "Lecteur de musique en fenêtre.", "../", corps, lecteur=True, classe="page-lecteur"))


# ------------------------------------------------------------------------------------------------ données JS


POLICES = [["Calligraphie", "'Segoe Script','Brush Script MT',cursive"], ["Segoe UI", "'Segoe UI',system-ui,sans-serif"], ["Georgia", "Georgia,'Times New Roman',serif"],
           ["Palatino", "'Palatino Linotype','Book Antiqua',Palatino,serif"], ["Cambria", "Cambria,Georgia,serif"], ["Trebuchet", "'Trebuchet MS',sans-serif"],
           ["Verdana", "Verdana,Geneva,sans-serif"], ["Garamond", "Garamond,'EB Garamond',Georgia,serif"], ["Consolas", "Consolas,'Courier New',monospace"]]


AMBIANCE_JS = r"""(function () {
  "use strict";
  var H = document.documentElement, A = window.AMBIANCES;
  function lire(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  var NOMS = ["--fond", "--fond-carte", "--texte", "--accent1", "--accent2", "--bordure"];
  var auto = window.matchMedia ? matchMedia("(prefers-color-scheme: dark)") : null;
  /* Applique une ambiance : 6 couleurs de thème + 2 couleurs de la graine (moteur de lumière, titres) sur <html>. */
  window.appliquerAmbiance = function (slug, mode) {
    if (!A.l[slug]) slug = A.defaut;
    var a = A.l[slug], choisi = mode === "jour" || mode === "nuit" || mode === "auto" ? mode : "auto";
    var reel = choisi === "auto" ? (auto && auto.matches ? "nuit" : "jour") : choisi;
    var v = reel === "jour" ? a.j : a.s, g = a.g;
    for (var i = 0; i < 6; i++) H.style.setProperty(NOMS[i], v[i]);
    H.style.setProperty("--g1", g[0]); H.style.setProperty("--g2", g[1]); H.style.setProperty("--g3", v[3]);
    H.style.setProperty("--ambiance", "linear-gradient(135deg," + g[0] + "," + g[1] + ")");
    H.setAttribute("data-ambiance", slug); H.setAttribute("data-mode", reel); H.setAttribute("data-mode-choisi", choisi);
  };
  window.ambianceVoulue = function () {
    var mode = lire("mode");
    if (mode !== "jour" && mode !== "nuit" && mode !== "auto") mode = "auto"; // première visite : le réglage du système
    var slug = lire("ambiance") || A.defaut, num = H.getAttribute("data-souvenir");
    if (num && A.proches[num] && lire("cameleon") === "1") slug = A.proches[num];
    return [slug, mode];
  };
  var v = window.ambianceVoulue();
  window.appliquerAmbiance(v[0], v[1]);
  if (auto && auto.addEventListener) auto.addEventListener("change", function () { var w = [H.getAttribute("data-ambiance"), H.getAttribute("data-mode-choisi")]; if (w[1] === "auto") { window.appliquerAmbiance(w[0], w[1]); document.dispatchEvent(new CustomEvent("ambiance")); } });
  var p = lire("police"), P = window.POLICES, k = 0;
  for (var j = 0; j < P.length; j++) if (P[j][0] === p) k = j;
  H.style.setProperty("--police", P[k][1]);
})();
"""


def donnees(M, mus, noms, grs, proche, pals, ambs):
    j = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
    themes_ = {k: {"n": v["n"], "g": v["g"], "p": v["f"], "j": v["a"]["jour"], "s": v["a"]["nuit"]} for k, v in pals.items()}
    themes_.update({k: {**g, "j": ambs[k]["jour"], "s": ambs[k]["nuit"]} for k, g in grs.items()})
    amb = {"defaut": PALETTE, "ordre": list(themes_), "l": themes_, "proches": proche}
    assert len(themes_) <= 20 and PALETTE in themes_
    ecrire(os.path.join(SITE, "ambiances.js"), f"""/* Généré par generer.py : {len(pals)} thèmes du catalogue (défaut : {PALETTE}) + {len(grs)} tirés des souvenirs, × jour/nuit (contraste vérifié), et polices.
   SYNCHRONE : anti-flash. */
window.AMBIANCES = {j(amb)};
window.POLICES = {j(POLICES)};
""" + AMBIANCE_JS)
    musiques = [{"id": m["id"], "nom": m["titre"], "d": round(m["duree"], 2), "g": m["c"], "f": secteurs(m), "ips": m["ips"], "rel": m["rel"]} for m in mus]
    js = f"""/* Généré par generer.py : toute la collection. Une ligne = numéro, titre, année, décennie, résumé, album ?, durée, trois couleurs, place sur la carte, trois voisins, son, largeur, hauteur, instant de l'affiche, objets [n°, instant], fichiers d'un album. */
window.SOUVENIRS = {j([[m["num"], m["t"], m["an"] or 0, m["dec"] or 0, m["texte"], int(m["type"] == "album"), round(m["duree"], 2), *m["c"], round(m["x"], 3), round(m["y"], 3), m["vois"], m.get("son", ""), m["w"], m["h"], m["affiche"], m["objets"], m["fichiers"] if m["type"] == "album" else [copie(m)] if copie(m) else []] for m in M])};
window.OBJETS = {j(noms)};
window.MUSIQUES = {j(musiques)};
window.MODULES = {j(MODULES)};
"""
    ecrire(os.path.join(SITE, "donnees.js"), js)
    os.makedirs(os.path.join(SITE, "spectres"), exist_ok=True)
    attendus = set()
    for ident, ips, lueur in [(m["id"], m["ips"], None) for m in mus] + [(m["son"], 10, m["lueur"]) for m in M if m["type"] == "video"]:   # un paquet par son, chargé au premier ▶ ; « l » : la couleur de l'image, deux fois par seconde
        with open(os.path.join(SITE, "cache", "spectres", ident + ".b64"), encoding="ascii") as f:
            ecrire(os.path.join(SITE, "spectres", ident + ".js"), f'(window.SPECTRES=window.SPECTRES||{{}})["{ident}"]={{i:{ips},d:"{f.read()}"{",l:" + chr(34) + "".join(c[1:] for c in lueur) + chr(34) if lueur else ""}}};\n')
        attendus.add(ident + ".js")
    for f in set(os.listdir(os.path.join(SITE, "spectres"))) - attendus:
        os.remove(os.path.join(SITE, "spectres", f))
    ecrire(os.path.join(SITE, "site.json"), json.dumps({"id": ID, "titre": f"Diachrome · {len(M)} souvenirs de 1976 à 2010", "date": AUJOURDHUI, "palette": PALETTE,
                                                        "medias": sum(len(m["fichiers"]) for m in M) + len(mus), "types": ["video", "image", "musique"], "apercu": "_site/apercu.jpg", "curseur": CURSEUR}, ensure_ascii=False, indent=1))
    return len(js.encode("utf-8"))


# ------------------------------------------------------------------------------------------------ contrôle du contraste
SEUILS = {"texte": 7.0, "accent1": 4.8, "accent2": 3.3, "bordure": 3.0, "fond/accent1": 4.5}


def controle(ambs):
    echecs, lignes = [], []
    for gid, a in ambs.items():
        for mode in ("jour", "nuit"):
            m = a[mode + "_min"]
            for k, s in SEUILS.items():
                if m[k] < s:
                    echecs.append(f"{gid}/{mode} {k} {m[k]:.2f} < {s}")
            lignes.append((gid, mode, m))
    voile = hexa(mix((255, 255, 255), hx(NUIT), 0.88))   # nuit semi-opaque posée sur le blanc le plus fort
    fixes = [("Accueil pastels / encre #1f1020", ["#fbc2eb", "#a6c1ee", "#d4fc79", "#ffecd2", "#89f7fe", "#e0c3fc", "#ffd56b"], "#1f1020", 4.5),
             ("Musique miel / brun #2a1410", ["#f6c3cf", "#f3d9a0", "#e0965a"], "#2a1410", 4.5),
             (f"Dock, messages, allumage : crème {BLANC} sur nuit {NUIT} et carter {SOIR}", [NUIT, SOIR], BLANC, 4.5),
             (f"Diapositive et étiquette du curseur : encre {NUIT} sur carton {BLANC}", [BLANC], NUIT, 4.5),
             (f"Lampe {FLAMME} sur nuit {NUIT} et carter {SOIR}, et l'inverse", [NUIT, SOIR], FLAMME, 4.5),
             (f"Date au tampon {TAMPON} sur carton {BLANC}", [BLANC], TAMPON, 4.5),
             (f"Texte sur image : {BLANC} sur voile de nuit 88 % au-dessus du blanc", [voile], BLANC, 4.5),
             (f"Texte sur image : lampe {FLAMME} sur le même voile", [voile], FLAMME, 4.5)]
    with open(os.path.join(SITE, "site.css"), encoding="utf-8") as f:   # objets du soir : les valeurs réelles de la feuille de style
        css = f.read()
    bas = dict(re.findall(r"--([\w-]+):\s*(#[0-9a-f]{6})", re.search(r"^\.soir[^{]*\{([^}]*)\}", css, re.M)[1]))
    fixes += [(f"Objets du soir : {k} {bas[k]} sur fond et carte", [bas["fond"], bas["fond-carte"]], bas[k], s) for k, s in (("texte", 4.5), ("accent1", 4.5), ("accent2", 3.0))]
    fixes.append((f"Objets du soir : bordure {bas['bordure']} sur fond et carte", [bas["fond"], bas["fond-carte"]], bas["bordure"], 3.0))
    for nom, fonds, txt, s in fixes:
        r = min(ratio(hx(txt), hx(f)) for f in fonds)
        lignes.append((nom, "fixe", {"ratio": r}))
        if r < s:
            echecs.append(f"{nom} {r:.2f} < {s}")
    d = {f"{mode} {k}": ambs[PALETTE][mode][i] for mode in ("jour", "nuit") for i, k in enumerate(("fond", "carte", "texte", "accent1", "accent2", "bordure"))}
    d.update({f"couleur fixe {c}": c for c in (NUIT, BLANC, FLAMME, SOIR, *bas.values(), *next(p[3] for p in themes.PALETTES if p[1] == PALETTE), *re.findall(r"initial-value:\s*(#[0-9a-f]{6})", css))})
    for k, c in d.items():   # §6.0 : jamais de bleu par défaut
        _, a, b = oklab(hx(c))
        h = math.degrees(math.atan2(b, a)) % 360
        if math.hypot(a, b) > 0.02 and 200 <= h <= 265:
            echecs.append(f"palette par défaut, {k} : teinte bleue {h:.0f}°")
    for k in SEUILS:
        p = min((l for l in lignes if l[1] != "fixe"), key=lambda l: l[2][k])
        print(f"  {k:<13} pire {p[2][k]:5.2f}:1  ({p[0]} / {p[1]})")
    for l in lignes:
        if l[1] == "fixe":
            print(f"  {l[0]:<86} {l[2]['ratio']:5.2f}:1")
    return echecs


# ------------------------------------------------------------------------------------------------ inscription
CURSEUR = {
    "forme": "cache de diapositive en carton crème de 36 px, fenêtre 9:16 vide au centre, qui penche et pivote selon la vitesse comme une photo tenue du bout des doigts",
    "centre": "point de lampe crème de 6 px à double liseré nuit et crème, au milieu de la fenêtre, sur le point visé exact",
    "couleur": "la fenêtre se teinte des deux couleurs dominantes du souvenir survolé ; au repos, ambre et piment du thème Épices",
    "trainee": "poussière dans le faisceau : grains chauds qui dérivent vers le haut et s'éteignent (canvas, 90 grains au plus)",
    "survol": "le cache quitte la souris, s'agrandit et vient encadrer la carte visée + étiquette « année, durée, âge que tu avais »",
    "clic": "clac du projecteur : le cache tombe hors de l'écran, un neuf descend à sa place, 8 à 14 perforations de film s'envolent",
}


def inscrire():
    reg = os.path.join(BIBLIO, "curseurs.json")
    if not os.path.isfile(reg):
        return print("curseurs.json introuvable : curseur non inscrit")
    with open(reg, encoding="utf-8") as f:
        r = json.load(f)
    mini = len(CURSEUR)
    for c in r["curseurs"]:
        if c["site"] != ID:
            diff = [k for k in CURSEUR if c.get(k) != CURSEUR[k]]
            assert len(diff) >= 3, f"curseur trop proche de {c['site']}"
            mini = min(mini, len(diff))
    r["curseurs"] = [c for c in r["curseurs"] if c["site"] != ID] + [dict(site=ID, date=AUJOURDHUI, univers="Diachrome : la dernière soirée diapos (2077), un souvenir par diapositive", reference="_site/univers.md du site", **CURSEUR)]
    ecrire(reg, json.dumps(r, ensure_ascii=False, indent=2))
    print(f"Curseur inscrit dans curseurs.json ({len(r['curseurs'])} curseurs, au moins {mini} champs sur 6 différents de chaque autre).")


def apercu():
    """Photo de l'accueil prise par le pilote du banc, qui attend l'allumage de la lampe."""
    png, pilote = os.path.join(SITE, "apercu.png"), os.path.join(SITE, "tests", "pleine.mjs")
    try:
        subprocess.run(["node", pilote, png, "apercu"], check=True, capture_output=True, timeout=120)
    except (OSError, subprocess.SubprocessError) as e:
        return print(f"Aperçu non refait ({type(e).__name__}) : apercu.jpg précédent gardé")
    im = Image.open(png).convert("RGB")
    im.thumbnail((640, 640))
    im.save(os.path.join(SITE, "apercu.jpg"), quality=86)
    os.remove(png)
    print("Aperçu : _site/apercu.jpg")


# ------------------------------------------------------------------------------------------------ principal
def main():
    inconnues = set(sys.argv[1:]) - {"--final", "--sans-inscription"}
    if inconnues:
        sys.exit(f"Option inconnue : {', '.join(sorted(inconnues))} (options : --final, --sans-inscription)")
    M, noms, objets, var = lire_collection()
    mus = lire_musiques(M)
    grs, proche = graines(M)
    # toutes les couleurs que la lumière ou le verre peuvent poser derrière un texte : dominantes, lueur des vidéos, thèmes
    T = np.array([hx(c) for c in sorted({c for m in M for c in m["c"] + m.get("lueur", [])} | {c for t in themes.roue() for c in t[3]})], dtype=float)
    ambs = {k: ambiance([hx(c) for c in g["g"]], T) for k, g in grs.items()}
    pals = palettes(T)
    vid = [m for m in M if m["type"] == "video"]
    d = sorted(m["duree"] for m in vid)
    print(f"Profil : {len(M)} souvenirs, {len(vid)} vidéos ({duree_fr(sum(d))}, médiane {duree_fr(d[len(d) // 2])}), {len(M) - len(vid)} albums ({sum(len(m['fichiers']) for m in M if m['type'] == 'album')} images), {len(mus)} mp3 ({duree_fr(sum(m['duree'] for m in mus))}), {len(noms)} mots-souvenirs")
    poids = donnees(M, mus, noms, grs, proche, pals, ambs)
    print(f"Données : donnees.js {poids / 1e3:.0f} ko ; carte : {var:.0%} de l'information mesurée sur deux axes")
    page_accueil(M, mus, noms)
    pages_souvenirs(M, noms, proche)
    page_suite(M)
    page_objets(M, noms, objets)
    page_ecoute(mus)
    lecteur(mus)
    attendues = {m["page"] for m in M} | {"suite.html", "objets.html", "ecoute.html"}
    for f in os.listdir(PAGES):   # une page d'une génération précédente devenue inutile
        if f.endswith(".html") and f not in attendues:
            os.remove(os.path.join(PAGES, f))
    print(f"Pages : index.html · pages/ ({len(M)} souvenirs, suite, objets, écoute) · _site/musique.html · Bureau à {MONTEE}")
    print("Modules : " + ", ".join(k for k, v in MODULES.items() if v))
    print("Écartés : " + ", ".join(k for k, v in MODULES.items() if not v))
    print(f"Palette choisie : {PALETTE} ; thèmes : {len(pals)} du catalogue + {len(grs)} souvenirs × jour/nuit")
    print(f"Contraste (pire cas lumière {AURORE:.0%} / verre {VERRE:.0%} sur les {len(T)} couleurs distinctes de la collection) :")
    tous = {**ambs, **{k: v["a"] for k, v in pals.items()}}
    echecs = controle(tous)
    bas = sorted((k for k in tous if k != PALETTE), key=lambda k: min(tous[k][m + "_min"][x] / s for m in ("jour", "nuit") for x, s in SEUILS.items()))[:5]
    ecrire(os.path.join(SITE, "cache", "themes_a_mesurer.json"), json.dumps([PALETTE, *bas], ensure_ascii=False))
    if echecs:
        print("ÉCHECS :\n  " + "\n  ".join(echecs))
        sys.exit(1)
    print("Contraste : 0 échec")
    if "--sans-inscription" not in sys.argv:
        inscrire()
        apercu()
        a = os.path.join(BIBLIO, "actualiser_sites.py")
        if os.path.isfile(a):
            subprocess.run([sys.executable, a])


if __name__ == "__main__":
    main()
