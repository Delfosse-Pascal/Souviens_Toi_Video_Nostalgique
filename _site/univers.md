# Diachrome : l'univers du site

**Idée.** La dernière soirée diapos. Quelqu'un éteint le plafonnier, le projecteur chauffe, et la famille regarde passer 126 souvenirs.

**Projection : 2077.** Plus personne ne possède d'écran. Il reste un salon, son papier peint à ronds, un projecteur à panier et une lampe qui n'a jamais grillé.
Le papier peint a fini par garder la chaleur des images : il ondule quand la lumière passe. Chaque diapositive contient maintenant une vidéo entière ou un album.

**Le nom.** Diachrome : *-chrome*, comme les films diapositives, et *diachronie*, ce qui change avec le temps.

**Ambiance** : chaude, bavarde, un peu mélancolique.

**Palette : Épices** (choix de l'utilisateur) : `#f0a800 · #c8371b · #4a3a9c`, nuit `#1c0d14`, jour `#fff4d9`.
Couleurs fixes : carton de diapositive `#fff4d9`, encre `#1c0d14`, lampe `#ffc53d`, carter `#2b1420`.
La roue propose 12 thèmes du catalogue sur l'anneau extérieur et 8 thèmes tirés des souvenirs sur l'anneau intérieur.

**Matières du futur**
- carton lumineux : les caches de diapositive, crème en jour comme en nuit, portent les titres et les dates ;
- papier peint thermosensible : le motif à ronds des années 70 gonfle sous la chaleur du faisceau et sous chaque bande du son ;
- lumière volumique : un faisceau plein de poussière part de la barre du haut et vise la souris.

**Typographie** : titres en Cooper Black (repli Rockwell, Sitka, Georgia), texte dans la police choisie (Segoe Script au départ), commandes en Segoe UI, mesures en Consolas.

**Shader** (`lumiere.js`) : le papier peint, le faisceau du projecteur, sa poussière et la flamme de la lampe. Dans la zone `#zone-mur`, le mur est à pleine intensité ; ailleurs, 16 % au plus.
Il reçoit les couleurs du thème ou du souvenir regardé, la couleur moyenne de la vidéo à chaque demi-seconde, le pointeur, le dernier clic, le défilement et les 16 bandes du son.

**Signature animée**
- titres : chaque lettre passe par un cache de diapositive vide avant d'apparaître ;
- changement de page : la diapositive tombe, la suivante descend ;
- dock : un carter de projecteur ; ses sept boutons sont des diapositives rangées, celle que l'on vise descend devant la lampe ;
- accueil : trois projections qui changent l'une après l'autre ;
- allumage : la lampe chauffe, le compte des souvenirs défile, une fois par session ;
- veille : le panier tourne seul, en plein écran, et donne l'heure.

**Curseur : le cache vide.** Un cache de diapositive en carton, avec un point de lampe exactement sur la cible. Il penche selon la vitesse.
Sur une carte, il quitte la souris, s'agrandit et vient encadrer la carte. L'étiquette donne l'année, la durée et l'âge que tu avais. Derrière lui, la poussière du faisceau.
Au clic, le cache tombe, un autre descend, et 8 à 14 perforations s'envolent.

**Modules signature**
1. **Le grand panier** (`panier.js`) : les 126 diapositives dans un panier rond en WebGL2. Celle que l'on choisit se lève et se tourne vers toi. Trois rangements : le panier, les décennies, la ressemblance.
   *Pourquoi* : tenir toute la collection dans les mains. *Réagit au son en temps réel.*
2. **L'âge que tu avais** (`effets.js`, frise de l'accueil) : tu donnes ton année de naissance, et chaque carte, chaque fiche, chaque étiquette dit l'âge que tu avais.
   *Pourquoi* : le sujet du dossier, c'est le visiteur. *Le contenu change selon la personne.*
3. **Le temps étiré** (`projection.js`) : une colonne de pixels prise au milieu de chaque image, toutes posées côte à côte. La vidéo devient un paysage, et ce paysage sert de barre de lecture. La lampe prend la couleur de l'instant.
   *Pourquoi* : voir une vidéo d'un seul regard. *Réagit au contenu en temps réel.*
4. **Les mots-souvenirs** (`pages/objets.html`) : 51 objets (cabine téléphonique, flipper, cartable…) retrouvés dans les voix et dans les textes affichés. Un clic mène à l'instant exact.
   *Pourquoi* : chercher par la mémoire, pas par le numéro.
5. **La petite télé** (`projection.js`) : la vidéo en cours dans une fenêtre qui reste au-dessus des autres, avec sa date et l'âge que tu avais. *Emploie une capacité récente : Document Picture-in-Picture.*

**Vocabulaire** (chaque mot est expliqué à l'écran)

| Mot | Sens | Où il est expliqué |
|---|---|---|
| Diachrome | le nom du lieu | accueil, présentation |
| souvenir | une vidéo ou un album d'images | accueil, sous le titre |
| panier | le magasin rond d'un projecteur de diapositives | accueil, section du panier |
| temps étiré | la vidéo devenue paysage | sous la barre, dans chaque fiche vidéo |
| mots-souvenirs | les objets cités | page des objets |

**D'où viennent les dates.** Des textes affichés à l'image et de la voix. Une année précise pour certains souvenirs, une décennie pour d'autres, rien pour les derniers : le site l'écrit tel quel.
Les paroles et les textes ne sont pas recopiés, plusieurs vidéos contiennent des chansons. Seuls les noms d'objets et leur instant sont gardés.

**Capacités du navigateur et repli** (radar : `tests/capacites.json`)

| Capacité | Usage | Repli |
|---|---|---|
| WebGL2 | grand panier, moteur de lumière | grille de diapositives, aurore CSS |
| Document Picture-in-Picture | la petite télé | image dans l'image de la vidéo, sinon bouton absent |
| `requestVideoFrameCallback` | la lampe suit l'image affichée | événement `timeupdate` |
| `animation-timeline` | apparition des blocs, barre de lecture | IntersectionObserver |
| View Transitions | ouverture en iris des thèmes | changement immédiat |
| popover | curseur et messages au-dessus des fenêtres | curseur du système dans les fenêtres |
| CSS Custom Highlight | lettres trouvées dans la console | balise `<mark>` |
| `corner-shape` | panneaux | coins arrondis |
| Screen Wake Lock | écran allumé pendant le spectacle et les vidéos à la suite | rien ne manque |

**Ce qui est retiré du socle Phosphorama, et pourquoi**

| Retiré | Raison |
|---|---|
| régie, vectorscope, bande perforée, vitrine | modules signature de Phosphorama |
| spot, figure de Lissajous, balayage | le curseur ne se répète pas d'un site à l'autre |
| écrans du dock, extinction en un trait, trace d'oscilloscope | décor de Phosphorama |
| visionneuse d'images | chaque souvenir a sa page |
| copie fixe des GIF | aucun GIF ici |
| page outil de mélange | ces images ne se combinent pas ; la frise et les mots-souvenirs servent mieux |
| narration, capteurs, IA locale | aucun apport : les vidéos parlent déjà |

**Comparaison avec les univers proches**

| Univers | Ce qui le distingue de Diachrome |
|---|---|
| Phosphorama | salle froide, un vert, du verre ; ici un salon, trois épices, du carton |
| Kinédrome | rue de néons ; ici une pièce fermée, une seule lampe |
| cabinet des merveilles | scène de théâtre ; ici personne sur scène, la lumière va vers le mur |
| Vitralium | la lumière traverse un vitrail fixe ; ici elle porte des images qui changent |
| Sélénophone | l'écoute, le vide, la Lune ; ici la parole, la chaleur, la maison |
| Chromatorium | la couleur comme matière d'atelier ; ici elle vient des images et des années |
| Cryothèque | conserver par le froid ; ici la chaleur de la lampe |

Vue spectaculaire de l'accueil : le grand panier.
