# -*- coding: utf-8 -*-
"""Les 36 thèmes du catalogue (prompt v11, Annexe A) et le choix des 20 de la roue."""
import numpy as np

from couleurs import chroma, hx, oklab

CHOISI, PROPOSES = 26, (14, 11, 29)   # réponse de l'utilisateur : Épices ; les trois autres thèmes proposés restent dans la roue
FAMILLES = [("Primordiaux", 1, 8), ("Contemporains", 9, 11), ("Futuristes", 12, 16), ("Innovants", 17, 36)]
# numéro, slug, nom, couleurs de départ, fond nuit, fond jour
PALETTES = [
    (1, "inferno", "Inferno", ["#e3261c", "#ff7a1a", "#ffd23f"], "#1a0604", "#fdeee6"),
    (2, "volcan", "Volcan", ["#c8141e", "#ff6a13", "#0e0a09"], "#0e0a09", "#f3ebe8"),
    (3, "ocean", "Océan", ["#19d3c5", "#00b4f0", "#0b3a7a"], "#03121c", "#e8f7fa"),
    (4, "nature", "Nature", ["#12b886", "#1f5c3a", "#d9a930"], "#07130c", "#ebf6ee"),
    (5, "royal", "Royal", ["#4a1782", "#d4af37", "#0b0710"], "#0b0710", "#f4eefb"),
    (6, "glacial", "Glacial", ["#f4f9ff", "#b9c3cf", "#7cc6ee"], "#0a141c", "#f4f9ff"),
    (7, "sunset", "Sunset", ["#ff7b1c", "#ff5e62", "#ff8fb8", "#7a3fa3"], "#1a0a14", "#fff0ea"),
    (8, "elegance", "Élégance", ["#c8783a", "#2f3137", "#0c0c0e"], "#0c0c0e", "#f3f1ef"),
    (9, "loft", "Loft", ["#d9a514", "#b08a62", "#8d8f90"], "#1b1c1c", "#ecebe8"),
    (10, "galerie", "Galerie", ["#e10600", "#8a8a8a", "#ffffff"], "#111111", "#ffffff"),
    (11, "terracotta", "Terracotta", ["#c4623f", "#8ea37e", "#f3e6d3"], "#1d120d", "#f8efe2"),
    (12, "neon-futuriste", "Néon futuriste", ["#8b2cf5", "#ff1fc4", "#ff7ad1"], "#12061f", "#f8ecff"),
    (13, "galaxie", "Galaxie", ["#2e1d7a", "#7c3aed", "#ff5fd2"], "#07051a", "#eeebfc"),
    (14, "hologramme", "Hologramme", ["#3ff0e6", "#c9a0ff", "#ff9be8"], "#0d0f1a", "#f1f4ff"),
    (15, "terminal-2084", "Terminal 2084", ["#39ff6a", "#0f9d3f", "#b6ffc9"], "#020a04", "#eafbee"),
    (16, "reacteur", "Réacteur", ["#ff5a00", "#9aa3a8", "#2b2f31"], "#15181a", "#eef0f0"),
    (17, "encre-et-riz", "Encre et riz", ["#d8391f", "#6f665a", "#f4ecd8"], "#14110d", "#f7f0de"),
    (18, "vitrail", "Vitrail", ["#d3123f", "#1f55d6", "#0fa36b"], "#0c0d12", "#f1f0f4"),
    (19, "cabinet-de-curiosites", "Cabinet de curiosités", ["#c9a04a", "#2f6b4f", "#7a3b22"], "#0b1a14", "#f1ecd9"),
    (20, "bioluminescence", "Bioluminescence", ["#2bffc0", "#0fb5a0", "#c8ff5a"], "#020d0a", "#e6faf4"),
    (21, "cyanotype", "Cyanotype", ["#2f6fb5", "#dfeaf4", "#8fb4d9"], "#06264a", "#eaf1f8"),
    (22, "sakura", "Sakura", ["#f48fb1", "#ffd9e4", "#7b5548"], "#1f1216", "#fff3f6"),
    (23, "aurore-boreale", "Aurore boréale", ["#5cf2a4", "#a56bff", "#2fd0c8"], "#0e0d1f", "#edf8f3"),
    (24, "dune", "Dune", ["#d79a4a", "#b9a3dc", "#e9d2a6"], "#20160c", "#faf1de"),
    (25, "oxyde", "Oxyde", ["#b5481c", "#4fa08b", "#5c5a57"], "#161311", "#efe9e4"),
    (26, "epices", "Épices", ["#f0a800", "#c8371b", "#4a3a9c"], "#1c0d14", "#fff4d9"),
    (27, "nacre", "Nacre", ["#e7b8c0", "#a8d5c2", "#d9d4dc"], "#1a181b", "#faf5f4"),
    (28, "absinthe", "Absinthe", ["#b7d433", "#7f9a2a", "#e2cf8a"], "#0d1004", "#f5f8e0"),
    (29, "theatre", "Théâtre", ["#9c1430", "#e0b04c"], "#1c0409", "#f9ece6"),
    (30, "radiographie", "Radiographie", ["#a9c4cf", "#e9e6da", "#6d7f88"], "#05090d", "#eef1f1"),
    (31, "orage", "Orage", ["#ffe14a", "#9a86b8", "#625f72"], "#1a1922", "#eceaf1"),
    (32, "geode", "Géode", ["#a04fe0", "#8a8790", "#5b5560"], "#17151a", "#efedf0"),
    (33, "matcha", "Matcha", ["#8fb04f", "#c9b37a", "#f1ead2"], "#12170b", "#f4f3e1"),
    (34, "kintsugi", "Kintsugi", ["#e3b23c", "#8fbfae", "#3f5f57"], "#10201d", "#e6f0ea"),
    (35, "bonbon", "Bonbon", ["#ff4f7b", "#ffd93b", "#4fe0b0"], "#260a18", "#fff2f5"),
    (36, "eclipse", "Éclipse", ["#ffc861", "#fff3d6", "#8a5a1c"], "#000000", "#fbf6ea"),
]


def famille(n):
    return next(f for f, a, b in FAMILLES if a <= n <= b)


def roue():
    """12 thèmes du catalogue : le choisi, les trois proposés, puis les teintes les plus éloignées ; chaque famille est représentée. Rangés par famille."""
    ref = {p[0]: np.array(oklab(max(map(hx, p[3]), key=chroma))) for p in PALETTES}
    pris = [CHOISI, *PROPOSES]
    while len(pris) < 12:
        manque = {f for f, _, _ in FAMILLES} - {famille(n) for n in pris}
        libres = [n for n in ref if n not in pris and (not manque or famille(n) in manque)]
        pris.append(max(libres, key=lambda n: min(np.linalg.norm(ref[n] - ref[q]) for q in pris)))
    return [p for p in PALETTES if p[0] in pris]


if __name__ == "__main__":
    assert len(PALETTES) == 36 and [p[0] for p in PALETTES] == list(range(1, 37)) and len({p[1] for p in PALETTES}) == 36
    r = roue()
    assert len(r) == 12 and {famille(p[0]) for p in r} == {f for f, _, _ in FAMILLES} and {CHOISI, *PROPOSES} <= {p[0] for p in r}
    print("roue :", ", ".join(p[2] for p in r))
