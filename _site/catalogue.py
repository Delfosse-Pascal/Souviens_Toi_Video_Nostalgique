# -*- coding: utf-8 -*-
"""Catalogue des 126 souvenirs : titre, date évoquée, résumé. Écrit d'après les images, les textes affichés et la voix.

Une ligne : numéro | titre | date | résumé. La date est une année (1987), une décennie (80s) ou « - » quand rien ne la dit.
Les objets sont cherchés dans la voix et dans les textes affichés (objets()), jamais recopiés en phrases.
"""
import re
import unicodedata

LIGNES = """
001|Neuf objets, trois secondes|90s|Un quiz : reconnaître neuf objets des années 90 avant la fin du compte à rebours.
002|Le quiz des années 2000|2000s|Toupies, bracelets et petites figurines : la suite du quiz, côté années 2000.
003|Les jouets de la récré|90s|Neuf jouets à retrouver de mémoire, sans réponse donnée.
004|Une journée de 1992|1992|Douze ans, le réveil, l’école, les copains, la console et le dîner en famille.
005|Samedi d’octobre 1985|1985|Dix-huit ans, une mobylette, un flipper, un dernier bisou, puis la discothèque.
006|Seize ans, un samedi de 1989|1989|La couette, le choix des vêtements, les copines en ville et le premier slow.
007|Treize ans le 5 juin 1993|1993|Un anniversaire au jardin avec toute la famille, juste après une finale de football.
008|Dormir chez son meilleur copain|1995|Un sac, une console, un film qui fait peur et des heures à parler dans le noir.
009|Les sucreries de l’enfance|-|Caramels, coquillages à lécher et céréales disparues.
010|Les objets qui ont disparu|-|Magnétoscope, gaufrier orange, tourne-disque : un inventaire de la maison d’avant.
011|Les néons du Palace|80s|Une file devant la discothèque, la funk, et la nuit qui paraît sans fin.
012|Nos soirées des années 80|80s|Une piste de danse, des lumières et des concerts, avant les téléphones portables.
013|La chanson oubliée|80s|Une soirée retrouvée grâce à un 45 tours de Muriel Dacq.
014|Vendredi soir au Mégamix|90s|L’entrée, les platines, la foule : une nuit en boîte des années 90.
015|Ton premier amour|80s|Un regard au lycée, le cinéma, un slow et une lettre gardée dans une boîte.
016|Dix-sept ans et l’envie de sortir|80s|Le maquillage, les copines, les garçons, et l’heure de rentrer.
017|Retour rue de l’enfance|80s|La maison, l’école, la voiture chargée, les courses avec maman.
018|Le jour où il a neigé|1990|Les volets s’ouvrent sur un monde blanc ; les copains attendent dehors.
019|Nos petites habitudes|80s|Le vidéoclub, la discothèque, la place, le café : une semaine avant Internet.
020|La France des villages|-|Les crêpes de Tata Muriel, la pêche avec Papy Raymond, le boulanger et le comptoir.
021|Un jour d’école en 1985|1985|Douze ans, le portail, la cantine, le chemin du retour et les devoirs.
022|La colonie de vacances|1995|Le car, les valises, les jeux et un certificat de fin de séjour.
023|La boum de 1993|1993|Les verres, la chaîne hi-fi, un regard, puis un slow. La version filmée.
024|Retour en 1993|1993|La boum racontée en dix images, jusqu’au numéro glissé dans la main.
025|Les samedis de juin 1984|1984|Le rituel de la laque, la bande de copines et la boîte le soir.
026|Au village en 1996|1996|Le muret, les scooters, l’hypermarché et la carte de téléphone.
027|Le premier jour de l’an 2000|2000|Le bogue n’a pas eu lieu : le parking, la boîte de nuit et une photo pour finir.
028|Un samedi d’automne 1987|1987|Un village sous la pluie, une cabine, une voiture, le Macumba et une rencontre.
029|Mercredi 5 mai 1993|1993|Douze ans : le petit déjeuner, les vélos et l’après-midi chez Nico.
030|Un samedi de 1995|1995|Quatorze ans : un disque, le village, puis une partie d’Atmosfear chez Kévin.
031|Mon premier amour, 1988|1988|Une rencontre au lycée, une fête à la maison, et le cinéma du lendemain.
032|Une journée ordinaire de 2003|2003|Douze ans : le contrôle de maths, le collège et une partie de Metal Gear Solid.
033|Samedi soir au Refuge|1988|De la chemise repassée au petit matin, une nuit de discothèque.
034|Trois décennies, une bienvenue|-|Un personnage accueille les enfants des années 80, 90 et 2000.
035|La console de Noël 1987|1987|La vitrine d’octobre, l’attente, puis le paquet et Mario à l’écran.
036|Mercredi 14 avril 1993|1993|Onze ans : le petit déjeuner, le vélo, les bonbons et la marelle avec Julie.
037|Vendredi 17 novembre 1995|1995|Treize ans : le vidéoclub avec papa et le cinéma à la maison.
038|Samedi 21 mai 1994|1994|Treize ans : les croissants, la cabane des copains et la Mega Drive.
039|La PlayStation, de septembre à Noël|1995|Du jour de la sortie au 25 décembre, une envie qui dure tout l’automne.
040|Viens voir où j’ai grandi|80s|Un père fait visiter à son fils les rues et les boutiques de son enfance.
041|Samedi soir, la chemise repassée|80s|Deux voitures, dix jeunes et la route de la discothèque.
042|1980 et 2026, côte à côte|1980|Le même endroit à deux époques : l’école, le parking, la chambre.
043|Mardi 18 mai 1993|1993|Douze ans : les vélos, David, et le goûter avant de repartir.
044|2002 et 2026, côte à côte|2002|Le cybercafé, le vidéoclub, le collège : ouverts en 2002, fermés en 2026.
045|L’aventure derrière la colline|-|Un enfant, un monde de falaises et de cascades : la vie imaginée à cet âge.
046|Cent francs et quatre-vingt-dix centimes|1992|Une baguette, un café, un menu, dix litres de gazole : ce que la somme payait.
047|Trois heures de téléchargement|-|Un modem 56K, un film espéré, et surtout personne au téléphone.
048|Une journée de 2007|2007|Un SMS, la messagerie, les cartes à échanger et la série du soir.
049|Se réveiller dans les années 80|80s|Le matin, l’école, le goûter, le téléphone et la télévision en famille.
050|Noël, le catalogue et les guirlandes|80s|La nuit où l’on fait semblant de dormir.
051|La cassette promise|1986|Deux amis enregistrent une cassette ; l’un la retrouve trente-cinq ans après.
052|Une soirée à quatre manettes|90s|Le vidéoclub, la salle d’arcade et la console partagée.
053|Le matin de Noël 2008|2008|Sept ans : une console de poche, les dessins animés et le goûter de seize heures.
054|Un Noël au village|80s|La place enneigée, l’église, la table et les paquets.
055|Le sapin de la montagne|1978|Un 24 décembre : le vrai sapin, la cheminée, le bonhomme de neige.
056|L’été chez les grands-parents|1987|La fontaine, le goûter de seize heures et les soirs dehors, filmés au caméscope.
057|Dix-neuf ans en 1985|1985|Une grasse matinée, la mobylette, le flipper, puis le Macumba.
058|Paris, 1987|1987|Dix-huit ans, un samedi soir aux Bains Douches et une photo de la bande.
059|La rue des héros|80s|Un garçon en jean croise les personnages de ses films, de la cabine au kiosque.
060|Un Noël à revivre|-|Un homme regarde par la fenêtre et retrouve sa mère et l’enfant qu’il était.
061|Octobre 1991, à vélo|1991|Le supermarché, le vidéoclub, le bar : une journée vue du guidon.
062|Ma bande des années 80|80s|Une rue, un garçon, et les héros du cinéma derrière lui.
063|Le monde où j’ai grandi|-|Un père emmène son fils au village, à la ferme, puis revient à Lyon en 2026.
064|Ils marchent devant|80s|Les idoles de l’époque, de dos, dans une rue de Provence.
065|Merci de nous avoir fait rêver|-|Une allée de marbre et de nuages pour les vedettes disparues.
066|Au volant des années 90|1996|Le lac, le tabac, le scooter et le parking, vus par les yeux du conducteur.
067|1992, sans Internet|1992|Le lit, la cantine, le retour sous la pluie, la console et la soupe.
068|Les dessins animés en cortège|80s|Un garçon marche avec tous les héros du petit écran.
069|Un samedi d’octobre|80s|Un café, les motos au bord de l’étang, la chemise blanche, la discothèque.
070|Mon adolescence, années 2000|2003|Le car, le rayon des mangas et les disques gravés.
071|Dernier jour des vacances|1987|Thomas et Julien, la veille de la rentrée.
072|Années 90, ne pars pas|90s|Un dessin animé, une course, l’arrêt de bus et la pluie sur la vitre.
073|Ce n’était qu’un rêve|90s|La cassette louée, les céréales, la console de poche, la piscine et le burger.
074|Le samedi de 1995|1995|Sept heures, un grand bol de céréales et la télévision pour soi tout seul.
075|Génération 2000|2000s|Le disque du moment, la messagerie, le snack et la salle d’arcade.
076|Merci, le Club Dorothée|90s|Des pieds sur la table basse et les génériques qui s’enchaînent.
077|La relève|2000s|Les disques, la discothèque et le vidéoclub, racontés par deux copains.
078|Quinze ans en 2009|2009|Le jeu du moment, le laser game et la fête foraine.
079|La première PlayStation|1995|En rêver tout l’automne et l’ouvrir en famille.
080|La console de 1987|1987|Une démonstration au magasin, des dessins de Mario, puis Noël.
081|2005 et 2026, côte à côte|2005|La cantine, la chambre, la classe : deux fois la même scène.
082|Un après-midi de 2004|2004|Le terrain, le cinéma, le kebab et un rendez-vous dans le parc.
083|Ces sensations disparues|-|Un cadran qui revient, une touche de machine à écrire, le bouton de la télé.
084|Dix-huit ans en 2008|2008|Choisir sa tenue, prendre les copines et filer en boîte.
085|Quatre-vingt-six, équipés pour la fête|1986|La pétanque, les disques, la route de campagne et le Macumba.
086|Génération 90|90s|Le lycée, le disquaire, la voiture et la boum du soir.
087|Au Studio, en 1988|1988|Passer prendre les copains, puis la table habituelle.
088|Street Fighter 2, enfin|90s|L’école, la cantine, et la cartouche qui attend chez Thomas.
089|Le couloir du lycée|80s|Un mot glissé, une soirée au téléphone, un premier rendez-vous.
090|Dix-huit ans en 2006|2006|Le rayon des disques, le cybercafé, le photomaton et la boîte.
091|Qu’est-ce qu’on avait en 1987 ?|1987|Une voiture de sport, un parfum, une console et un film : l’année en revue.
092|Qu’est-ce qu’on avait en 1992 ?|1992|Des baskets à pompe, une Super Nintendo et un parc tout neuf.
093|Retour en 2010|2010|Le centre commercial, la console, le lycée, le cinéma et la route de nuit.
094|1977, l’année qui reste|1977|Un père qui rit, une chaise longue, un bal : des films de famille.
095|Benoît a dix-huit ans|1989|Une voiture à laver, un coup de fil, un peigne, et le Macumba.
096|Aux soirées des années 80|80s|Une lettre aux néons, aux copains et aux chansons connues par cœur.
097|Noël chez mamie|-|La dinde, les huîtres et la porte qui s’ouvre.
098|Un dimanche chez grand-mère|80s|Le marché, la cocotte rouge et la tarte.
099|17 septembre 1986|1986|Des courses à monter, un baby-foot, une moto et un barbecue.
100|27 août 1981|1981|L’école, l’ampoule qui s’allume, la cabine et le goûter partagé.
101|1976, le bal du village|1976|Un repas, un tourne-disque, un mot plié et des tracteurs.
102|Dix-huit ans en 87|1987|La petite voiture turbo, les pulls chauve-souris et l’annuaire.
103|Qu’est-ce qu’on avait en 1988 ?|1988|L’autoradio sous le bras, les baskets neuves et le samedi en boîte.
104|Qu’est-ce qu’on avait en 1989 ?|1989|Une console de poche, un parc, et un mur qui tombe.
105|Dix-huit ans en 2010|2010|La tablée du matin, les matchs et le canapé.
106|1985, une soirée en discothèque|1985|La file, le videur, le vestiaire, la piste : la règle du jeu.
107|1986, un samedi qu’on n’oubliera pas|1986|Une veste empruntée, un flipper et la cabine pour demander une heure de plus.
108|1986, avant Internet|1986|Le sèche-cheveux, le baladeur, le bowling et le Minitel.
109|1998, au feu vert|1998|Du gel, des pinces papillon, un téléphone à touches et un paquebot au cinéma.
110|Les huîtres et la dinde|-|Un réveillon entier, des bougies au dessin offert à mamie.
111|Dix-huit ans en 89|1989|Deux voitures de rêve, la laque et la cabine.
112|1984, Macumba ou Palace|1984|Deux samedis soirs, l’un à Saint-Julien, l’autre à Paris.
113|1988, la culture de la fête|1988|Un circuit, un flacon, et une fête par village.
114|1986, la porte s’ouvre|1986|Un blouson de cuir, vu de dos, de la maison à la piste.
115|1988, un billet de cinq cents francs|1988|Ce qu’il payait : une bouteille, un parfum, un paquet.
116|1989, une journée qui nous appartient|1989|L’armoire, la voiture, la terrasse, la piste, le petit matin.
117|Noël 1981, en super-huit|1981|De vraies images de famille : un sapin, des paquets, une maquette.
118|Les années 80, sans rien d’autre|80s|Une décapotable, une sieste, une rivière, une route.
119|Hors programme|-|Une séquence sans rapport avec les souvenirs : trois logiciels d’ordinateur présentés à l’écran.
120|Noël 1982|1982|Un réveillon filmé, des poupées et des rues blanches.
121|Bienvenue en 1978|1978|Le blue-jean, la moto et le coffre plein d’enfants.
122|1987, deux générations|1987|La fête du samedi, puis les enfants et le circuit de petites voitures.
123|1976, c’était hier|1976|Un pique-nique, des vélos et la plage, cinquante ans après.
124|Première sortie, 1982|1982|Dix-huit ans, un nœud au ventre, une bouteille offerte et Marion.
125|1986 et 2026, côte à côte|1986|La rue, le bureau, l’usine : quarante ans d’écart.
126|Bienvenue en 1995|1995|Une doudoune, un parfum, cent francs l’entrée avec une consommation.
"""

OBJETS = [   # nom affiché, motif cherché dans la voix et dans les textes affichés (sans accent, en minuscules)
    ("discothèque", r"discotheques?|en boite|boites? de nuit|macumba"), ("slow", r"slows?"), ("boum", r"boums?"), ("flipper", r"flippers?"), ("baby-foot", r"baby.?foot"),
    ("mobylette", r"mobylettes?|mobilettes?|\bmob\b|103 peugeot|mbk"), ("scooter", r"scooters?|booster"), ("vélo", r"velos?"), ("voiture turbo", r"gt turbo|turbo|gti"),
    ("cabine téléphonique", r"cabines?"), ("télécarte", r"telecartes?"), ("Minitel", r"minitel"), ("Walkman", r"walkman"), ("cassette", r"cassettes?|vhs"), ("vinyle", r"vinyles?|platines?|disquaire"),
    ("disque compact", r"\bcds?\b|lecteurcd"), ("vidéoclub", r"video.?clubs?"), ("cinéma", r"cinemas?|\bcine\b"), ("radio", r"radios?"), ("chaîne hi-fi", r"hi.?fi"),
    ("Club Dorothée", r"dorothee|club d.oroth\w*"), ("dessins animés", r"dessins? animes?|dragon ?ball|chevaliers du"), ("Super Mario", r"mario"), ("Nintendo", r"nintendo"), ("PlayStation", r"playstation"),
    ("Mega Drive", r"mega ?drive|sonic"), ("Game Boy", r"game ?boy|tetris"), ("Street Fighter", r"street fighter"), ("salle d’arcade", r"arcade"), ("MSN", r"\bmsn\b|messenger"), ("SMS", r"\bsms\b"),
    ("cybercafé", r"cyber.?cafe"), ("modem", r"modem|56k"), ("Nokia", r"nokia|snake"), ("photomaton", r"photomaton"), ("laque", r"\blaque"), ("parfum", r"parfum\w*"), ("jean 501", r"\b501\b|jeans?\b"),
    ("perfecto", r"perfecto"), ("baskets", r"baskets?|reebok|adidas"), ("bonbons", r"bonbons?|tagada|haribo|sucreries"), ("chocolat", r"chocolat|chocapic|nutella"), ("crêpes", r"crepes"),
    ("boulangerie", r"boulanger\w*|baguette|croissants?"), ("village", r"villages?"), ("cartable", r"cartables?"), ("cantine", r"cantine"), ("récré", r"recre\b|recreation"), ("devoirs", r"devoirs"),
    ("colonie", r"colonies?"), ("neige", r"neige"), ("sapin", r"sapins?"), ("Père Noël et cadeaux", r"cadeaux?|noel"), ("huîtres", r"huitres"), ("dinde", r"dinde"), ("mamie", r"mamie|grand.?mere"),
    ("pêche", r"parties? de peche|peche avec"), ("pétanque", r"petanque"), ("franc", r"francs?\b"), ("télévision", r"\btele\b|television"), ("affiches", r"posters?"), ("premier amour", r"premier amour|1er amour"),
]


def plat(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.category(c).startswith("M")).lower().replace("’", "'")


def lire():
    res = {}
    for l in LIGNES.strip().splitlines():
        num, titre, date, resume = l.split("|")
        an = int(date) if date.isdigit() else None
        dec = an // 10 * 10 if an else {"80s": 1980, "90s": 1990, "2000s": 2000}.get(date)
        assert an or dec or date == "-", l
        res[num] = {"num": num, "t": titre, "an": an, "dec": dec, "texte": resume}
    return res


S = lire()
assert len({x["t"] for x in S.values()}) == len(S) == 126, "titres en double ou souvenir manquant"
