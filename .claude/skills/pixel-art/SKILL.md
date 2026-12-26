---
name: pixel-art
description: Dessiner, corriger ou assembler le pixel art de Grand Theft Poule (bâtiments, objets, décors de la v0.4). À lire avant de toucher à une image du jeu ou de montrer un essai à l'utilisateur.
---

# Le pixel art de Grand Theft Poule

**La référence est le style de l'utilisateur**, celui de son jeu HatHome (dépôt public `GuillaumeCharvolin/HatHome`, `HatHome/Image/`, fait avec Alexis Comsis). Aucun pack extérieur. Les outils : `scripts/dessin/pieces.py` (l'aplat, les couleurs) et `batir.py` (maisons, château, objets), `gens.py` (les personnages) ; les planches : `art/`.

## Le style
- **Contour noir pur**, fermé, autour de chaque pièce.
- **Coins coupés à 45°**, formes géométriques simples ; peu de courbes.
- **Trois tons par matière** : base, une bande claire fine en haut à gauche, une bande sombre plus large en bas à droite. Des bandes nettes, jamais de dégradé ni de trame.
- **Pas de texture** : un mur est un aplat. Le détail vient des pièces posées dessus (fenêtre, poutre, enseigne).
- Couleurs vives et profondes, prises dans HatHome (table `T` de `pieces.py`).
- Ombre au sol : un aplat noir transparent, simple.
- **L'échelle : un personnage fait 15 à 19 px de large et 24 de haut** (28 à 32 avec son ombre), une porte 33. C'est la vraie taille de presque tous ses dessins ; affiché x2, il fait 48 px, la taille d'un adulte du jeu. Contour de 1 px. (HatHome était dessiné 4 fois plus grand : la planche 1 ne sert plus que de modèle de style.)
- **Un bloc** (caisse, étal, puits) = un dessus clair, une face avant sombre, une bande d'ombre droite dessous.
- **La pierre** = des dalles de largeurs variées, un reflet en L en haut à gauche, des joints sombres mais **pas noirs** ; le noir reste pour le contour.
- **Petit reflet blanc** sur ce qui est rond ou en verre. De dos, un personnage est plus sombre.
- Un emblème va sur un mur, jamais sur les tuiles. Une lucarne a son bois autour, sinon elle se noie dans le toit.
- Une rangée de créneaux se centre entre deux tours : aucun n'est coupé.

## La boucle de travail
1. Claude dessine une planche (PNG en taille réelle, fond transparent) ; l'utilisateur la corrige et la renvoie à la même taille.
2. **Le rose vif `#FF00FF` veut dire** : « c'est faux ici, corrige ».
3. Au retour, comparer pixel par pixel avec la planche d'origine, dire ce qui a changé, reporter la correction dans **la pièce** (donc partout où elle sert) et écrire la règle ici. La version corrigée devient la source.
4. Bâtir plus grand avec les pièces corrigées : les lieux uniques naissent de la disposition, pas d'un dessin géant.

## Les bâtiments façon Archibald (`scripts/dessin/archi.py`, planche 4)
Archibald est son deuxième jeu (les petits dessins et la salle de pierre). On y voit **d'en haut** :
- le dessus domine : de grandes plaques vives fendues de traits noirs (en X pour la roche), une bande sombre en bas à droite ;
- la façade est courte et sombre : des briques en rangs inégaux, un filet clair en haut de chacune, plus noires sous le toit ;
- un mur épais montre son dessus : des blocs vert-de-gris bordés de clair ;
- un sol est un quadrillage de 16 où des dalles se groupent ou se coupent, avec un reflet en L ;
- une fenêtre allumée : cœur crème, bord orange, cadre noir.
Une salle se dessine de la même façon : la face du mur du fond se voit, les autres murs ne montrent que leur dessus.

## Les patrons (`scripts/dessin/patrons.py`, `art/patrons/`)
**L'utilisateur dessine, Claude décline.** Ses planches rendues vont dans `art/patrons/rendus/` (`1-gens.png`...) ; le script découpe les cases, garde le brouillon là où c'est vide et remonte la scène. Ne jamais écraser un rendu. Regarder d'abord ses pixels (palette, contour, ombre), en tirer la règle ici, puis décliner. Une nouvelle scène : ajouter ses cases dans `PLANCHES`, sans déplacer celles des planches déjà rendues.

## Son garde : sa façon de dessiner (`art/patrons/rendus/1-gens.png`, `scripts/dessin/siens.py`)
Dessiné par l'utilisateur le 25/12 (trois vues : face, face-droite, profil). **Depuis, la référence est le PNJ de base** (le personnage lambda, ci-dessous) ; on garde d'ici les tons, le contour et les yeux, plus le casque. Ce qu'il a changé par rapport à mon brouillon :
- Le casque est plus carré et plus plat (17 px de large sur 13 de haut), sans plumet, l'insigne tout en haut.
- **De vrais yeux** : iris de couleur, un trait noir au-dessus, **un pixel blanc**. Le visage descend jusqu'au col, sans menton.
- Des épaulettes dorées, un petit insigne sur la poitrine à droite ; une tunique large et droite, sans éclats blancs, trois tons de rouge.
- Des jambes d'acier avec un genou et un pied plus clair, qui se terminent à plat ; plus de pointes.
- Le profil est un vrai profil : étroit, un nez, un seul œil, une seule main, une jambe devant l'autre.
- Pour décliner : les couleurs de l'habit, la peau, les yeux ; tête nue = **son visage** (`rendus/visage.png`, 13 × 11, plus petit que le casque : frange, yeux en blocs noirs 3 × 2, ni bouche ni menton, posé sur le col), cheveux et peau recolorés ; `dore=False` pour les civils. Les vues de dos sont de Claude, à valider.

## Le personnage lambda (`scripts/dessin/lambda_.py`, `art/patrons/lambda.png`)
- **Jamais de simple miroir** (utilisateur, 25/12) : la lumière vient toujours d'en haut à droite. On retourne la forme, puis on calcule la lumière (et l'éclat des yeux reste à droite). `siens.py` retourne encore l'image entière : à ne pas reprendre.
- Peu d'éléments : une tête, un haut, un pantalon, des chaussures. Six versions (A à F), 8 directions, 3 poses ; il choisit **par orientation** sur la grille (`lambda-grille.png` : lettre = version, chiffre = orientation, de 1 face à 8 face gauche).
- **Ses choix** : C1 B2 E3 B4 C5 B6 E7 B8, harmonisés dans `FINAL` (`lambda-final.png`) : 28 px de haut dans toutes les vues, tête 13 × 12 contour compris, yeux 2 × 2. Version 1 = ses choix tels quels ; version 2 = bras et jambes de 3 px aussi de face et de dos : **c'est elle qu'il a choisie**, la base de tous les corps. 
- **La marche** : il a refusé « un pas, debout, l'autre pas » avec des jambes qui glissent d'un bloc. Le pied part de la hanche (la jambe s'incline), se pose devant, recule au sol, revient levé ; le corps est haut quand les jambes se croisent. Il préfère la « naturelle » (8 poses) sans en être content ; corrigé depuis : en diagonale les jambes ne se croisent plus au même endroit (le pied avance surtout vers le bas), de face et de dos le pied monte et descend vraiment, talon puis pointe, bras de profil au contour bleu nuit plutôt que noir. 
- **Les rendus** (`RENDUS`, A à H, `art/patrons/lambda-rendus.png`) : même corps, dessin différent ; traits intérieurs colorés, contour coloré, aplats, cinq tons aux ombres violettes, tenue détaillée (col, ceinture, poignets, revers), visage et mèches. `rendu('F')` choisit le rendu courant. Il choisit. Un point de trop sur le visage le barbouille (joues retirées).
- **La marche de référence : `VALIDEE['1']`** : la « naturelle » d'origine sur le corps 2, et une seule retouche demandée : de profil, la jambe du fond a la même taille que l'autre (seulement plus sombre). Quand il dit ce qui le gêne, ne changer que ça : les variantes « corrigées » ne l'ont pas convaincu.
- **Marche validée (25/12)**, corps compris : c'est **le PNJ de base**. Contours toujours noirs, la manche de profil aussi.
- **LA référence du garde : `art/patrons/rendus/2-gardes.png`** (26/12, dessiné par l'utilisateur ; lu par `scripts/dessin/armures.py`). Son armure : un plastron arrondi en bas, les bras tout en acier jusqu'aux mains, l'accent du royaume en croix sur la poitrine, en bande sur l'épaule et en pointe au genou. **Couleurs** (tissu + accent) : plaines vert + or, port violet + cyan, montagnes rouge + bleu (`ROYAUME`, `ACCENT` dans `habiller.py`).
- **Habiller un corps dans toutes les vues : `scripts/dessin/equipement.py`.** Le corps dit de quelle pièce est chaque pixel (`lambda_.DERNIER`) ; de face on recopie la référence, ailleurs `matiere()` donne la matière de chaque pièce, et la lumière est celle du corps. Une nouvelle tenue = une face dessinée + sa règle dans `matiere()`. Il vérifie que la face est identique aux références. Vérifier aussi **en marche** (un bras qui bouge découvre le corps : aucun pixel de la tunique de base ne doit rester) et **de biais** (la même tenue que de face, resserrée ; une bande claire d'un pixel sur un seul bord se lit comme un défaut).
- **Les têtes : `scripts/dessin/tetes.py`.** Le visage validé dessous, puis la coupe, la barbe, l'accessoire, dessinés à la main en rangées de lettres. Ce qu'il refuse : des cheveux plus larges que la tête, droits et fermés autour du visage (« casque ») ; des cheveux longs devant le torse et les bras (« cache trop le corps ») ; un crâne ou une barbe d'un seul ton. Pas d'âge, pas d'accessoire qui dit un rôle ou un état (diadème, bandage).
- **Protections et sacs** : `protections.py`, posés sur n'importe quelle tenue par `tenues8.habille(…, sur=…)` ; les protections ne touchent jamais le torse (il dit le rôle).
- **Un rocher se calcule en volume : `scripts/dessin/rochers.py`.** Des blocs taillés par des plans ; une face = un ton donné par la lumière, puis des petites cassures aux bords droits (`cellules`, jamais des taches floues, qui font camouflage), des arêtes claires interrompues, quelques éclats groupés, un trait noir entre deux blocs. **Ce qu'on mine est une bosse qui dépasse sur un côté** (droite ou gauche, jamais la face avant), **de la même roche grise, traversée de veines blanches** (choisi par l'utilisateur), avec une entaille au bout de la grande veine. Refusés : une couleur vive (« minerai »), un motif serré de vraie roche, une bosse d'une autre teinte. Elle casse le long de ses veines (`carrier.py`). **Casser un objet : ce qui tombe est ce qu'on voyait.** L'utilisateur refuse un nuage de fumée qui cache un échange, et des pierres d'une autre forme qui en sortent. Donc l'objet se construit **dès le départ avec les morceaux qui en tomberont** (`rochers.py`, `taillee` : une coque, le milieu de chaque pierre, un plan entre deux voisines, du blanc le long des joints) ; chaque morceau est un volume qui glisse, bascule, tombe et s'arrête à plat, redessiné à chaque image, tous dessinés ensemble pour que celui de devant cache les autres. **Chacun tombe à son tour** (`CASCADE`, 8 images d'écart), celui du dessus d'abord : tous à la fois, ils « fusionnent » (l'utilisateur). `carrier.py verifie` mesure qu'aucun n'entre dans un autre (1 pixel au pire) ; à relancer pour toute nouvelle forme. **Ce qui tourne n'a pas de texture au pixel** (l'utilisateur : « slop quand les pierres roulent ») : une face = un aplat, une veine ou une arête = un trait d'un pixel accroché à l'objet (un pixel par pas), les faces minuscules fondues dans leur voisine, pas de liseré sur le bord ; et l'objet entier est peint pareil avant de se casser, sinon ça saute. Regarder chaque morceau seul, image par image, agrandi. La poussière est un petit effet au pied du choc, derrière les morceaux. Ni flash blanc, ni éclats en l'air partout, ni morceau à demi transparent ; les miettes passent derrière les pierres. **Une ressource = son geste à elle** (l'utilisateur, 26/12) : regarder d'abord où elle est sur la carte et comment on la récoltait vraiment ; ne pas recolorier l'animation d'une autre. **Le rythme** : des petits mouvements simples, tous pareils, qui ne font presque rien, puis tout d'un coup. Une gerbe d'eau en pointes orange se lit comme du feu : des gouttes rondes, brunes. **Faire disparaître un objet se voit toujours** : mieux vaut qu'il change de place ou d'état (la motte et sa mare). Ce qui bouge sans raison visible passe pour un bug. **La main est toujours entre le corps et le manche**, même quand la tête de l'outil est en bas. Le fer est argenté. **La repousse : 2 ou 3 images nettes**, jamais un processus complet ; ne pas inventer de ramassage. **Le blé (`moisson.py`)** : une masse pleine derrière les tiges (sinon du noir entre elles : un code-barres), des grains en quinconce pour l'épi. Aucun pixel clair tout seul.
- **Un geste ne dessine jamais le corps** (l'utilisateur, 26/12 : « on ne va pas refaire pour chaque sprite du jeu l'animation »). Le corps est une image qui existe (debout, une image de la marche), déplacée de quelques pixels ; seuls la main et l'outil bougent par-dessus. Ni penché, ni genoux pliés, ni moitiés recollées. Le modèle : `scripts/dessin/bucheron.py` (l'élan = image 0 de la marche reculée de 3 px, la frappe = image 4 avancée de 3 px, un pied reste planté ; la main passe au-dessus de la tête, jamais devant le visage). Un geste devant un décor à un seul côté ne se dessine que de profil. Le montrer sur quatre personnages très différents.
- **Tenir un objet : `scripts/dessin/outils.py`**. **La main lévite** (l'utilisateur, 26/12) : le corps n'a jamais de mains (`lambda_.COUPE`), elles sont deux pièces à part, comme l'objet ; La main est à moitié sur le manche, à moitié dehors, à 1 px de la manche (validé). En marche, l'objet suit la manche dessinée (`DERNIER['mains']`), jamais un mouvement calculé à part. Un geste par outil (`GESTES`), à une main, décrit une fois en volume et projeté dans les 8 directions (`projete`) ; le corps pivote avec ses vues tournées. Jamais de position réglée par direction. Un bon geste : l'outil rigide (16 angles, jamais raccourci), la main près du corps, un grand arc au-dessus de la tête et jamais devant le visage, une pause en haut, le coup en deux images, la cible au contact, le corps qui avance. Regarder chaque geste image par image, de face, de profil, de dos et en diagonale, avant de le montrer. Un geste = une liste de chiffres pour l'objet (`GESTES`, `PORTEE`), la même pour toutes les tenues : ne jamais animer un bras pour un geste. Un bout de manche vide et arrondi fait « amputé » : le finir d'un trait droit.
- **Rien de noué dans le dos** (l'utilisateur, 26/12).
- **Pas de robe ni de long tablier** (l'utilisateur, 26/12) : les jambes restent libres, pour la marche.
- **Tourner une tenue de métier : `scripts/dessin/tenues8.py`.** La face est la grille de `tenues.py` ; on n'écrit que le torse de dos (`N`) et de profil (`E`), en lettres, les biais s'en déduisent ; `plus` : ce qui pend, par vue. Ce qui est d'un seul côté du corps (le pan d'une ceinture) reste du même côté du personnage : une clé NO, O ou SO. Montrer le dos sur des cheveux courts. Après chaque tenue : `python3 scripts/dessin/verif_tenues.py` (0 défaut), avant de montrer la marche.
- **Tourner une tête : `scripts/dessin/rotations.py`.** On dessine la face dans `tetes.py` ; les autres vues s'en déduisent, et `COUCHES` ajoute ce qui ne se voit pas de face (queue, chignon, tresse, crête). Pour une vue en reflet, la face est retournée d'abord : ce qui est d'un seul côté y reste. Le corps se demande sans tête (`nu=True`, `peau=`), puis `peindre()` pose la tête à la place donnée par `lambda_.DERNIER['tete']`. À vérifier : une nuque nue sous une coupe courte fait dégarni ; un dos de cheveux longs lisse et droit fait casque. Une vue déduite qui ne va pas se redessine à la main (`RETOUCHE` pour les cheveux, `JOUES` pour les barbes). Une matière n'est jamais d'un seul ton (cuir, métal, tissu : un éclat, un ton, une ombre). Une barbe ne descend pas sur le plastron. Contrôler qu'aucun pixel de couleur ne touche le vide sans trait noir. **La « texture » (mot de l'utilisateur) = les nuances qui donnent la forme** : pas de gros pavé clair, un ton moyen partout, un petit éclat au sommet, du sombre entre les mèches, aux pointes et du côté à l'ombre (`douce()`). Quand un dessin est refusé deux fois : proposer trois versions vraiment différentes plutôt que retoucher. Ce que l'utilisateur a validé ne se retravaille pas, même pour l'accorder à une nouveauté. Une coiffure attachée se dessine d'abord **de dos** : la raie, les mèches tirées vers l'attache, la nuque dégagée. Les couleurs se choisissent par élimination.
- **L'habillage, décidé** : la tête reste toujours visible (pas de casque, rien de métier dessus) ; une seule armure, la même pour tous. D'un royaume à l'autre, seule la couleur des objets change (`A B C` dans `scripts/dessin/armure.py`). **L'armure : quelques pièces posées par-dessus la tenue** (`scripts/dessin/garde.py`), jamais une silhouette énorme (`armure.py`, 1 à 5 : « too much »), jamais un torse recolorié en gris. Acier à trois tons, un bord d'or, un éclat blanc à droite. De face, **les bras touchent le corps**. La tenue doit rester visible dessous. La planche `art/patrons/habillage.png` (`scripts/dessin/habiller.py`) est refusée : elle mélangeait tout (royaume, métier, « rang »). Ce que l'utilisateur veut : reconnaître la personne ; en main, seulement l'objet équipé ; le sac et l'armure visibles.
- Démarches (écartées) : variantes 1 à 6 dans `MARCHES`, les anciennes dans `AUTRES` ; **variantes du corps qui marche** A à H dans `DEMARCHES` (`corps` : longueur, sorte et écart des jambes ; bras courts, écartés, pliés ; second bras de profil). Des jambes plus longues (7 ou 8 px) rendent le pas de profil bien plus lisible ; en diagonale un bras plié ne dépasse pas de plus d'1 px. **Toujours regarder une marche image par image, agrandie, avant de l'envoyer.**
- **Les deux yeux sont identiques** sur un même sprite (taille et motif), de face comme de trois quarts. **Les mains font 4 × 4** avec leur contour (2 × 2 de peau), toujours détachées de la manche.
- **Les jambes de trois quarts** (il a refusé deux blocs côte à côte sur la même ligne) : la jambe proche passe devant et descend 1 px plus bas, celle du fond est 1 px plus haut et à l'ombre ; la pointe du pied va dans le sens de la marche ; de dos on voit le talon ; l'ourlet descend du côté proche. Pantalon clair et bottes foncées, sinon les jambes disparaissent dans le trait.

## Les arbres (`scripts/dessin/arbres.py`, `art/patrons/arbres-1.png` à `-5`, `arbres-zones.png` ; 50 validés, à ne plus toucher ; une case vide = refusé)
- Deux à trois fois la hauteur d'un personnage, le tronc dégagé en bas (on doit pouvoir y taper), des racines, une fourche.
- Le feuillage : des touffes posées du fond vers l'avant, chacune fait de l'ombre sur celle de derrière ; **c'est la feuille entière qui change de ton**, donc le bord d'une ombre suit les feuilles. Pas de pixel isolé (`propre`). Quatre tons, le noir seulement autour.
- **Le feuillage ne descend jamais près du sol** (l'utilisateur, 26/12 ; exception : le sapin, `PREMIER`, garde 13 pixels de tronc, il a refusé plus haut comme jusqu'au sol) : au moins 20 à 24 pixels de tronc nu, presque la hauteur d'un personnage.
- Un arbre est une donnée (`ESPECES`) : le tronc et les branches en lignes, les touffes en ovales, tout compté depuis le pied. Une nouvelle variante change la **forme**, pas seulement la couleur. **Partir des zones de la carte** (`ZONES`) : chaque zone a ses arbres et son sol.
- **Ce qu'il a refusé (26/12)**, à vérifier sur chaque arbre avant de le montrer :
  - un tronc ou une branche qui s'arrête sous le feuillage : il monte jusque **dedans** ;
  - un contour lisse autour de feuilles pointues : **le contour noir a la même forme que les feuilles** (`pointes`) ;
  - des racines qui partent toutes d'un point ou posées comme des pièces : elles descendent le long du tronc puis s'écartent en courbe, celles du fond plus sombres, sans trait noir sur le tronc (`courbe`, `racine`, `bois(…, sur=)`) ;
  - un arbre plat : un feuillage sombre derrière, l'arbre entier plus sombre à gauche et en bas (`volume`), des creux entre les paquets ;
  - la neige coupée net : elle couvre le dessus de chaque branche d'un bout à l'autre, bord irrégulier ;
  - des pixels noirs qui s'accumulent (`allege`) ; de la mousse en boules ou en saucisses : la peindre sur l'écorce (`moussu`).
- **Un arbre qui pleure est d'une seule matière**, du sommet aux pointes (`coule` : toutes les feuilles suivent le même courant). Un dôme puis un rideau : le raccord se voit (refusé quatre fois).
- **Le feuillage du fond n'est jamais un aplat** : quatre tons sombres et de vraies feuilles (`interne`, `garnit`), et **un trait noir** le sépare du feuillage de devant (il y tient).
- **Faire bouger un arbre** (`chute.py`) : tourner ses points, puis le redessiner ; jamais tourner une image. La lumière reste juste, à gauche comme à droite. Un coup le secoue, il craque lentement, accélère, rebondit ; les feuilles traînent derrière le tronc.
- **Une feuille qui tombe a une forme** (cernée de noir, quatre dessins selon son inclinaison), elle se balance, se pose, s'efface ; des points verts font « bof ». Un feuillage disparaît touffe par touffe, de la cime au tronc, jamais d'un coup.
- **Ce que le joueur peut faire se voit sur le dessin** (demandé, 26/12) : le bas du tronc écorcé, bois clair, sur les trois arbres qui se coupent (`ecorce_nue`), et sur aucun autre. L'endroit où frapper : une fente fine, jamais une morsure dans la silhouette (« trop grosse »). Un reflet au bord d'une pièce se calcule sur ses derniers pixels, collé au trait noir, jamais à partir d'une position.
- Une espèce = une silhouette et une couleur d'écorce ; ne pas décliner la même boule. Le bois sous les feuilles est à l'ombre.

## Les humains (`scripts/dessin/humains.py`, planche 6 : des essais, dépassés par le PNJ de base ; plus de casque ni de coiffe de métier)
Décidé : **les graphismes d'Archibald, pour tout le jeu, mais en médiéval** (Archibald et HatHome sont plutôt futuristes ; les deux sont à l'utilisateur, on peut les reprendre).
- **Dépassé par le PNJ de base** ; gardé pour mémoire (`scripts/dessin/capitaines.py`, `art/archives/essai-capitaine-choix.png`) : le corps du marchand rouge d'Archibald (épaules rondes à éclats blancs, un pli noir de travers, petites jambes en pointe), en habit d'une seule couleur avec un accent d'or. La tête se change : le visage large du héros de HatHome avec des cheveux, ou le casque du garde. L'arme est une pièce à part, grosse, avec **une seule main collée sur la poignée** ; l'autre main reste au corps. **À éviter** (« quelque chose me dérange ») : la jupe évasée en poire, cinq ou six couleurs ternes sur un même personnage.
- **Tourner et tenir une arme, comme dans HatHome** (`gun.py`, `player.py` ; ici `scripts/dessin/heros8.py`, `art/archives/planche-7-capitaine.png`) : l'arme est un seul dessin **qui contient déjà la main** ; elle part du corps dans la direction visée, tourne avec elle et se retourne vers la gauche ; le corps perd cette main. Huit orientations × deux pas (plus l'arrêt). HatHome visait à la souris ; ici **la direction vient du clavier** : bas, bas-droite, droite, haut-droite, haut, et le reflet. Vers le haut, l'arme passe derrière le corps. Une diagonale se redessine à la main (une rotation d'image bave). Pour essayer : `art/archives/essai-marche.html`.
- On garde sa façon de dessiner : contour noir, 19 px de large sur 26 à 30 de haut, trois tons par matière, yeux noirs, mains en boules, pas de bouche. On change **ce qu'ils portent** : chapel de fer, heaume, cotte de mailles, tabard, tunique ceinturée, tablier, béguin, chaperon, tonsure, hennin. Jamais de casque de moto, de visière, de lunettes, de couleur fluo.
- **Huit directions**, comme son soldat au béret : quatre dessinées, quatre en reflet. De face, puis plus tourné : les yeux et les détails glissent d'un pixel, l'œil du fond rétrécit, l'ombre gagne du côté opposé au regard. De dos : un ton plus sombre, la coiffe ou les cheveux à la place du visage, une nuque droite (la barbe ne se voit pas).
- **Les mains sont des pièces à part** (règle de l'utilisateur) : sans objet, au bout des manches ; avec, on les **enlève du corps et on les colle à l'objet**, une ou les deux. À deux mains et de dos, l'objet passe derrière le corps. Tout le monde est droitier.
- **La ville** (`scripts/dessin/ville.py`) : herbe sombre, pavé bordé de noir, torchis et pans de bois sous de grandes plaques de toit, enseignes en bois aux lettres dorées, lanternes pendues à une potence, arbres ombrés comme un casque. Tout se pose du fond vers l'avant ; personne d'important derrière un toit ou un arbre.

## Les personnages, premiers essais (`scripts/dessin/gens.py`, remplacés par la planche 6)
- **Un mélange de ses deux styles** (demandé) :
  - de **HatHome**, la silhouette : torse long et étroit (7 px sur 10), bras détachés qui pendent, chapeau au bord très large, ombre franche sous la coiffe, pas de bouche ;
  - de **ses petits dessins**, la taille (28 px sans la coiffe), les gros yeux noirs, un détail net sur le torse, le reflet blanc.
- Modèles : ses persos au bandana, au béret, au casque, ses robots, le héros et le marchand de HatHome. **Pas son perso torse nu** : c'est un de ceux qu'il aime le moins.
- Une tête, un corps, des jambes, un outil : des pièces séparées, dessinées pixel par pixel, que l'on mélange et recolore.
- Le métier se lit à **la coiffe** (elle dépasse de la tête) puis à **l'outil**. Le torse a un ou deux détails nets.
- **La main est collée à l'objet** (sa règle, comme les armes de HatHome) : le dessin de l'objet contient le poing et un bout de manche, et le corps perd le bras de ce côté. Pas de bras tendu : la main flotte près du corps. Pour un geste, seul l'objet bouge.
- L'outil ne cache jamais les yeux. Jamais un habit de la couleur de la peau, ni une barbe sombre sur une peau sombre.

## Les personnages sculptés (`scripts/dessin/heros.py`, planche 5)
Ses deux préférés d'Archibald sont **le garde** et **le marchand rouge**. Ce qui les rend réussis :
- une grosse tête sculptée comme un masque, 19 à 21 px de large, plus large que le torse ;
- des yeux en grandes lentilles brillantes, chacun avec son éclat ;
- des épaules rondes détachées du torse, la taille fine, de petites jambes pointues ;
- le noir sépare aussi les pièces à l'intérieur ; quatre tons par matière ;
- une silhouette reconnaissable de loin (oreilles, sac, lance).

## Réduire un dessin agrandi
Chercher la taille dont l'agrandissement au plus proche voisin redonne le mieux l'image (le facteur n'est pas toujours entier), puis lire la couleur au centre de chaque gros pixel. Jamais de réduction lissée.

## La perspective : elle se calcule
- Chaque pièce a un **pied au sol (Y)** et une **hauteur (Z)** ; à l'écran, `y = Y - Z`. Au même endroit de l'écran, le point le plus haut cache l'autre.
- Donc un mur latéral passe **devant** le bas de la tour du fond, et **derrière** la tour de devant ; une cheminée du pan avant passe devant le faîte.
- Les murs qui se rejoignent ont la même hauteur. L'ombre part du pied, à droite, sur le sol seulement.

## Avant de montrer un essai
Regarder l'image agrandie, zone par zone, à côté d'un personnage de HatHome :
1. À chaque croisement, laquelle des deux pièces est devant, et pourquoi ?
2. Un contour ouvert, un pixel perdu, une fente ?
3. Un objet coupé, collé au voisin ou décentré ?
4. La lumière va-t-elle partout dans le même sens ?
5. Y a-t-il un détail qui ne sert à rien ? L'enlever.

Dire ce qui reste faible. Un nouveau refus = une nouvelle règle ici.
