# Souviens_Toi_Video_Nostalgique : « Diachrome »

Une dernière soirée diapos, avec 126 souvenirs de 1976 à 2010 : 99 vidéos courtes et 27 albums (276 images). On les fait tourner dans le panier d'un projecteur, on les range par époque, et une année de naissance suffit pour lire l'âge que l'on avait devant chacun.

Le site est statique : du HTML, du CSS et du JavaScript, sans serveur ni installation. Il s'ouvre d'un double-clic sur `index.html`.

## Les médias ne sont pas dans ce dépôt

Le dépôt ne contient que les fichiers texte du site. Le site complet s'ouvre depuis le dossier local, qui contient en plus :

| Dossier local | Contenu |
|---|---|
| `Video_Souviens_Toi/` | les 99 vidéos et les 276 images des albums |
| `musique/` | 13 fichiers mp3, 2 h 06 min |
| `_site/videos/` | 77 copies H.264 des vidéos en HEVC, un format dont Edge et Firefox ne montrent pas les images (refaites par `videos.py`) |
| `_site/miniatures/` | les affiches des cartes et les bandes d'images du temps étiré (refaites par `souvenirs.py`, puis `planches.py`) |
| `_site/spectres/` | le spectre des sons (refait par `generer.py`) |
| `_site/tests/` | le banc de test et le contrôle des liens |
| `_site/cache/` | les mesures déjà faites |

Un clone affiche donc les pages, les textes et le grand panier (ses images sont écrites dans `_site/atlas.js`), mais ni les vidéos ni les affiches des cartes. Quand une vidéo manque, sa fiche le dit.

## Ce qu'on peut y faire

- **Le grand panier** : les 126 diapositives dans une scène en trois dimensions. On tourne à la souris, au doigt ou aux flèches ; trois rangements : dans l'ordre, par décennies, par ressemblance.
- **L'âge que tu avais** : une année de naissance place chaque souvenir dans une vie (« l'année de tes 12 ans »). Elle reste dans le navigateur.
- **Le temps étiré** : sous chaque vidéo, une bande montre toute sa durée d'un coup d'œil, avec son onde ; on clique où l'on veut aller.
- **Les mots-souvenirs** (`pages/objets.html`) : 51 objets et lieux cités, du baby-foot au Walkman, chacun avec un lien vers la seconde où l'on en parle. Un logiciel les a cherchés dans les voix et les textes affichés ; il a pu en manquer ou en confondre.
- **La petite télé** : la vidéo continue dans une petite fenêtre toujours visible.
- **Les vidéos à la suite** (`pages/suite.html`), par décennie ou seulement les siennes.
- **La salle d'écoute** (`pages/ecoute.html`) : 13 musiques, leur onde et leur spectre réels.
- Le mur de toutes les diapositives : recherche, tris, époques, vidéos ou albums.

## La barre du haut et la console

Sept boutons toujours visibles : **Accueil**, **Calligraphie** (police du texte), **Thèmes**, **Musique**, **Console**, **Hasard** et **Spectacle**. Le thème de départ est *Épices*. Le thème, la clarté et la police sont retenus d'une page à l'autre.

La console s'ouvre avec `Ctrl` + `K` ou `/`. Elle trouve un souvenir par son titre, son numéro, une année ou un mot, même mal tapé, et comprend des commandes : `nuit`, `jour`, `auto`, `thème glacial`, `hasard`, `spectacle`, `panier`, `âges`, `mur`, `suite`, `mots-souvenirs`, `écoute`, `veille`, `son`, `caméléon`, `mes sites`.

La musique s'ouvre dans une petite fenêtre, pour continuer quand on change de page. Si le navigateur bloque cette fenêtre, il faut l'autoriser pour ce dossier.

## Navigateur

Le site est fait pour Chrome ou Edge récents ; les 99 vidéos ont été essayées dans les deux (version 159). Une capacité absente a un repli : sans WebGL2, le papier peint devient un motif fixe et le panier une rangée d'affiches ; sans fenêtre toujours visible, la vidéo passe en image dans l'image. Avec « réduire les animations », rien ne démarre seul. Les menus et l'icône viennent de fichiers distants ; hors ligne, une version écrite dans la page les remplace.

## Les fichiers

| Fichier | Rôle |
|---|---|
| `index.html`, `pages/` | l'accueil, 126 fiches, la suite, les mots-souvenirs, la salle d'écoute |
| `_site/generer.py` | fabrique toutes les pages et calcule les contrastes |
| `_site/catalogue.py` | titre, date et résumé de chaque souvenir |
| `_site/souvenirs.py`, `medias.py`, `planches.py` | mesurent les médias, sans jamais les modifier |
| `_site/videos.py` | fait une copie H.264 des vidéos en HEVC |
| `_site/themes.py`, `couleurs.py` | les thèmes et le calcul des couleurs |
| `_site/site.js`, `site.css`, `effets.js`, `pieces.css` | le socle : menus, curseur, console, thèmes, accueil |
| `_site/lumiere.js` | le papier peint et la lumière (WebGL2) |
| `_site/panier.js`, `projection.js` | le grand panier ; les vidéos et les albums |
| `_site/univers.md` | l'univers graphique du site |

## Refaire les pages

Depuis le dossier local complet, avec Python 3.12, Pillow et numpy :

```
python -X utf8 _site/generer.py --sans-inscription
```

`souvenirs.py`, `medias.py`, `planches.py` et `videos.py` ne servent qu'après un changement dans les médias ; ils demandent ffmpeg, et `videos.py` une carte NVIDIA.

## Tests

Le banc reste dans le dossier local (`_site/tests/`). Il pilote Chrome sans fenêtre, avec Node 22 ou plus :

```
node _site/tests/garde.mjs --neuf socle modules liens
```

Autres contrôles : `retouches`, `contraste`, `"optique 1/2"`, `"optique 2/2"`, `a11y`, `reduit`, `horsligne`, `capacites`, `perf`, `videos.mjs` (chaque vidéo montre-t-elle ses images ? `BANC_NAV=edge` pour Edge).
