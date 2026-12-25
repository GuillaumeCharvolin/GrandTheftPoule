# La feuille de route : ce qui reste, et les questions ouvertes

> **Le seul document « à faire »** (ménage du 15/12/2026 : il remplace la reprise, les audits, les retours de test et les feuilles de questions, tous traités ; ils restent dans l'historique git). Ce qui est fait se lit dans `docs/jeu/` ; pourquoi et quand, dans `docs/journal.md`. **Quand une chose est faite, l'enlever d'ici** (et l'écrire dans le journal et la fiche).

## Où on en est
- Branche **`v0.3`**, en ligne : https://guillaumecharvolin.github.io/GrandTheftPoule/v0.3/ (après un push : `gh workflow run pages.yml --repo GuillaumeCharvolin/GrandTheftPoule --ref v0.2`).
- Fait : la V1 entière, la V2 (sauvegarde, guerre, monstres, vue et lumière, carte qui se découvre, loi, temps du joueur…), **le tronc commun** (`docs/jeu/noyau.md` §1), le carnet refait, **les joueurs automatiques** (`docs/bots/`).
- **La v0.3 est close** (24/12 ; l'utilisateur : « la boucle de base, récolter, dormir et vendre, fonctionne » ; pas réussi à prendre une place) : le joueur peut **prendre n'importe quel poste et devenir n'importe qui** ; « à voir en jouant » (②, ③) reste ouvert. **La suite, la v0.4** : la grande refonte de **la carte et des graphismes** (« passer d'un jeu bizarre à un vrai jeu pixel art »), **avant l'équilibrage** ; puis l'économie ; alors la **v1**.

## ② En cours
- ✅ **Changer de métier pour mieux** (fait 21/12 ; les places : 144 pour 153 habitants, il ne s'en libérait presque pas de métier). **Conséquence connue, acceptée** (« l'économie plus tard ») : sur 120 jours, la population passe juste sous le seuil du test long (96 au lieu de 96,6).
- ✅ **Les relations, façon RimWorld** (fait 21/12 : `docs/jeu/gens.md`, le détail dans `journal.md`). **À voir en jouant** : les bulles 💬 💢 🍻, le PNJ qui s'arrête pour t'écouter (👂) et ses refus (🚫), « 🛒 acheter ce qu'il porte », le carnet (« tes amis, tes ennemis », le pourquoi sur la fiche). **Pas fait (rien ne les y pousse encore)** : un PNJ qui achète ce qu'un autre porte, qui en provoque un autre ; voler dans un coffre ne laisse pas encore de souvenir (seulement la bourse).
- ✅ **Le gros lot : la paie, ce qu'on garde, le bandit et le chef** (fait 24/12 : `docs/jeu/bandes.md`). **À voir en jouant** : l'appel du chef le matin, le butin, le duel, la part au coffre. **Reste** : **un bandit gagne très peu** (le comptoir n'a pas l'or pour acheter la récolte des camps ; leurs herbes s'entassent : avec l'équilibrage) ; acheter dans le coffre de son groupe ; trois bandits du lac ont un bateau et dorment pourtant près du feu.
- ✅ **Le temps et les gestes** (refait 24/12 : `docs/jeu/joueur.md` ; une barre par objet à la vitesse normale, dormir pour passer le temps, la cellule dans un coin). **À voir en jouant** : le rythme des barres (un seul chiffre, `gestes.joueur`), le panneau du sommeil. **Le crochetage est un mini-jeu** (24/12 : la vitesse du curseur, la largeur du vert, à juger en jouant). **Reste** : peut-être un mini-jeu pour le travail aussi.
- ✅ **L'intendant** (fait 24/12 : `docs/jeu/pouvoir.md`). **À voir en jouant** : le nombre de portes en un soir (24 dans les plaines : l'intendant PNJ en fait 15 à 20 avant minuit), les places tenues sur l'ardoise, la difficulté de se faire préférer.
- ✅ **Plus de grades, seulement des rôles** (fait 24/12 : `docs/jeu/societe.md`). **À voir en jouant** : le vote de la cour, être nommé puis remplacé comme capitaine. **Mesuré** : une place de garde libre se reprend le jour même (avant, elle attendait qu'on monte) : au premier creux des trésors (jours 9 à 11), environ deux fois plus de places changent de mains ; à régler avec l'équilibrage.

## ③ Devenir n'importe qui (avec une route de joueur automatique pour chacun)
- **Les postes vérifiés un par un** (24/12) : le travail de chacun marche pour le joueur. **Garde, intendant, capitaine, mariage à la cour** : 3 à 4 jours pour qui parle, offre 20 œufs d'or et tient compagnie 4 h par jour à celui qui choisit (plaines, 2 îles). Les métiers tenus se prennent aussi : les taverniers choisissent, ensemble. **Bandit → chef, et le trône, rejoués de bout en bout** (24/12). **Reste** : la place d'un tavernier seul (montagnes, comptoir : attendre qu'elle se libère). **À voir en jouant** : combien de temps pour plaire à un tavernier, et si l'on te prend ta place trop souvent.
- **La guilde** : rien à ajouter pour l'instant (décidé, 24/12) : y payer moins d'impôt suffit (aujourd'hui, au comptoir, on n'en paie aucun).
- ✅ **Tous les marchands choisissent où poser leur étal** (fait 24/12). **À voir en jouant** : ta bourse qui se vide quand on te vend des bûches, les villes certains jours sans étal (les montagnes surtout : 29 à 62 % des heures sur trois îles). **Avec l'équilibrage** : tenir un étal rapporte très peu au joueur automatique (il revend du pain et de la farine que personne ne lui demande) ; un seul marchand gagne vraiment sa vie par ville.
- ✅ **Le trône** : la famille du roi a un avantage plus petit (24/12). **À voir en jouant** : neuf jours de gentillesse ne suffisent pas encore tout à fait contre une fille du roi aimée de la cour.
- **Les trous entre PNJ et joueur** : les PNJ n'accomplissent pas de hauts faits ; personne n'écrit sur l'ardoise (les chefs : chasser une bande, recruter) ; le carnet ne dit pas qui tient la poule. (Les PNJ ne volent pas : très bien pour l'instant, décidé 24/12.)

## ⓪ La v0.4 : la proposition (24/12, rien n'est décidé)
**Le but** (l'utilisateur) : un pixel art joli et animé, des chemins logiques, tout plus visuel, des royaumes modulaires avec des zones à bâtir au lieu de maisons fixées.

**Mesuré sur la v0.3** :
- **0 maison sur 50** a un chemin à sa porte (à moins de 6 cases) ; 32 sont à plus de 20 cases. 10 bouts de chemin sur 84 finissent dans le vide.
- **62 maisons, 4 libres** ; 141 places. Rien ne peut se bâtir de neuf : un chantier agrandit une maison, ajoute une place **sans bâtiment**, ou fait un « ouvrage » qui ne change rien à l'écran (`finirChantier`).
- Une maison fait 24 × 18 cases (environ 13 m sur 10) ; un adulte fait 3 cases, soit **48 px, l'échelle des personnages LPC**. Donc 1 tuile de 32 px = 2 cases, la maille de la navigation : la simulation garde son échelle.
- Bien partis : les royaumes se lisent déjà sur la carte (une région qui a un siège, `lieux.ts`), et la simulation ne connaît pas l'affichage.

**Le dessin (abandonné le 25/12, voir « Le style : celui de l'utilisateur » plus bas) : le Zelda-like** (décidé, 24/12, après un aperçu LPC et une planche de cinq styles : « le plus joli est le zelda like »). « Zelda-like tilesets and sprites » (OpenGameArt, CC0), 16 px affiché ×2 : une tuile = 2 cases.
- **Dans le pack** : herbe, terre, sable, pavé, eau et cascade, falaises, ponts ; une maison de bois, des morceaux de toit et de mur, des tours, un étal, une fontaine, un portail, des drapeaux animés ; un arbre **qui repousse de sa souche** (17 images) ; lits, tables, buffets, cheminée ; coffres, feu, pièces, bulles « ! ? … » ; un monstre (marche, dort) ; un héros et un corps nu qui marchent (4 directions).
- **À dessiner, l'indispensable** : les tenues par métier (une vingtaine de rôles), les enfants, les gestes de travail et leurs outils, dormir, assommé ; les 25 objets en icônes ; la poule, le mouton ; blé et lin à leurs stades ; sapin, marais, roche à minerai.
- **À dessiner, les lieux** : trois maisons (bois, pierre, fer), moulin, forge, métier à tisser, tente, grange, enclos, barque et grand bateau, phare, lanterne, brasero, trône ; les chantiers par étapes ; les couleurs de chaque royaume.
- **L'aperçu du 24/12** (pack + dessins de Claude : habits, moulin, blé, poule, moutons, barque) montre que c'est faisable.

**Choisi le 24/12, abandonné le 25/12 : le Zelda-like** (l'inventaire des besoins reste utile) (« le plus joli »), avec « plein de détail partout, de la neige au nord, des cailloux, de jolis chemins ». **L'inventaire** (planches lues une par une) :
- **Dans le pack** : herbe, sable, terre, trois pavages, falaises, cascades, eau et vagues, ponts, rochers, fleurs, haies, buissons, souche qui repousse (animée) ; une maison de bois, toit de tuiles en morceaux, tours, porte de château, étal, fontaine, bannières, clôtures, tonneaux, caisses, tombes ; lits, tables, étagères, cheminée ; grotte ; bulles, cœurs, pièces ; le héros (marcher, ramasser, porter, frapper).
- **Tiré du pack par recoloration** (essayé) : neige, automne, marécage ; bannières et chemises par royaume ; cheveux.
- **À dessiner, dans l'ordre** : les tenues et chapeaux (une vingtaine de rôles, 4 directions), les outils en main, les femmes et les enfants, couché et assis ; mouton, poule, monstres ; sapin et grand arbre ; blé (pousse, mûr, coupé), minerai, herbes ; moulin, forge, métier à tisser, puits, tente, barque, grand bateau, phare, barreaux ; les icônes des objets ; des murs de maison en morceaux.
- **À compléter ailleurs, si besoin** : des packs 16 px libres existent (neige, animaux, outils) ; chacun à raccorder aux couleurs du pack.

**Le style : celui de l'utilisateur** (décidé le 25/12) : on repart de son jeu **HatHome**, sans aucun pack (le Zelda-like, Tiny Farm et les images générées sont abandonnés). Contour noir, coins à 45°, aplats vifs, pas de texture : les règles sont dans le skill `.claude/skills/pixel-art/SKILL.md`, les pièces dans `scripts/dessin/pieces.py`, les planches dans `art/`. **La boucle** : Claude dessine une planche, l'utilisateur la corrige, Claude bâtit plus grand avec les pièces corrigées. **La planche 1 est validée** (« presque rien à corriger »). **En cours : la planche 2** (`art/planche-2-*.png`) : la maison en trois étapes pour les plaines, la montagne et le port ; un château ; des objets ; **et la planche 3** (`art/planche-3-gens.png`) : quatorze personnages de face, et leurs objets avec la main collée dessus. **La planche 5** (`art/planche-5-heros.png`) : un lapin, un garde, un marchand et un lapin garde, sur le modèle de ses deux préférés d'Archibald (le garde, le marchand rouge) ; l'utilisateur parlait en fait du garde **humain** : voir la planche 6. **Le lapin** : son rôle dans le jeu n'est pas décidé. **La planche 4** (`art/planche-4-*.png`) essaie les bâtiments façon Archibald, son deuxième jeu ; **choisie le 25/12** (« je préfère les graphismes Archibald, ils sont meilleurs ») ; la planche 2 est écartée pour les bâtiments. **Le prototype d'un bout de ville** (`art/essai-ville.png`) : **les maisons plaisent** (« vraiment bien ») ; les personnages pas encore. **Sept capitaines** (`art/essai-capitaines.png`, de 1 à 7) mélangent ses styles : **choisi** : le corps du 2, la tête du 6 en cheveux ou le casque du 1, l'épée tenue à une main (`art/essai-capitaine-choix.png`). Une fois animé, ce capitaine **n'a pas plu**. **Trois habits posés sur ses propres sprites** (`art/planche-7-skins.png` : soldat au bonnet, soldat au casque, héros de HatHome au chapeau de fer), à essayer dans `art/essai-marche.html` (touches 1, 2, 3) ; l'arme est une seule image que le jeu tourne. L'utilisateur choisit la base, puis on refait tous les habitants ainsi. **Les dessins modèles attendus de l'utilisateur** (un seul de chaque ; Claude décline le reste) : d'abord une marche (les corps en tissu et les 8 directions sont faits), une maison vue de dehors, l'herbe et le chemin avec leur bord, un arbre ; ensuite deux coiffures et une barbe, un outil tenu, trois meubles, une poule, l'eau et sa rive ; enfin un toit enneigé et un ponton. **La planche 6** (`art/planche-6-humains.png`) : quinze habitants en habits médiévaux, chacun dans 8 directions, les mains collées à l'objet ; à valider, puis faire les autres métiers. Ensuite : les personnages de côté, de dos et en marche, les enfants, le sol et les chemins, les falaises, les bateaux.

**Les grands lieux** (proposé) naissent de la disposition des mêmes pièces : le palais flottant = des maisons sur des pontons et des barges ; le château = un quartier entouré de murs ; la salle du trône = une porte dans la falaise et un intérieur.

**L'échelle** (proposée, planche 2) : celle de ses petits dessins, un personnage de 24 px de haut affiché x2, soit les 48 px d'un adulte du jeu.

**Les identités proposées** (pas décidées) :
| | Murs | Toits | Signe | À dessiner |
|---|---|---|---|---|
| **Plaines** | plâtre et colombages | chaume | blé, meules, moulins | ailes du moulin, château (60 × 102 cases) |
| **Port** | planches sur pilotis | tuiles bleues et rouges | pontons, bateaux, phare | palais flottant (149 × 51 cases), grands bateaux, barques, filets |
| **Montagnes** | pierre | ardoise enneigée | falaises, mine, sapins | salle du trône dans la roche, tissage, enclos |
| **Comptoir** | mélange des trois | tuiles vertes | halle, étals | la halle, l'auberge |
| **Camps** | toile, rondins | — | feu, palissade | tentes, cabanes, grotte |

**Les royaumes, trois pièces** :
1. **La parcelle à bâtir** (nouvelle mécanique) : une zone dessinée dans l'éditeur (ville, champs, quai), découpée en terrains le long de la rue. Un bâtiment y naît par un chantier (j'utilise la mécanique des chantiers) : piquets, charpente, toit.
2. **Le catalogue de bâtiments** (nouvelle mécanique, qui unifie `batiments`, `lieux_de_travail` et les places) : un type = sa taille, son dessin, ses places, ses recettes, ses matières. Bâtir une forge crée les places du forgeron.
3. **La rue** (j'utilise la recherche de chemin) : toute porte est reliée à la route la plus proche. En option, l'herbe foulée devient sentier (nouvelle mécanique).

**Attention** : la navigation se calcule une fois au départ, il faudra la refaire autour d'un nouveau bâtiment ; les bâtiments nés en jeu entrent dans la sauvegarde ; plus de places sans plus de gens ne sert à rien (audit des métiers, ci-dessous).

**L'ordre proposé**, chaque étape jouable :
1. **Un coin de l'île** (la taverne des plaines et sa place) en pixel art, pour juger le style avant de s'engager.
2. Toute l'île : sols, bâtiments, toits qui s'effacent quand on entre, arbres, eau.
3. Les gens : une tenue par métier, une animation par geste, la fatigue, la nuit.
4. Les royaumes : catalogue, parcelles, rues ; la carte refaite avec l'éditeur.
5. Les métiers : assez de places, et une raison d'en changer.
6. Les menus et le carnet habillés.

## Ce qui n'est pas terrible dans le code (audit du 24/12)
**15 900 lignes** : les règles 10 700, les scénarios de test 1 200, l'affichage 2 300, l'éditeur 850, les robots 850. **Le volume se justifie** : aucun bloc recopié, 7 restes inutilisés (enlevés). Pour l'alléger vraiment, il faudrait retirer des fonctionnalités. Ce qui pèse, dans l'ordre :
1. **Tout se connaît** : 99 boucles d'imports. À défaire système par système, quand on y touche.
2. **Des métiers écrits en dur** : 133 comparaisons à un rôle (`role === 'marchand'`). Le catalogue de la v0.4 en retire une bonne part : c'est la même chose que rendre les royaumes modulaires.
3. **Du code tassé** : 460 lignes de plus de 200 caractères. Le nombre de lignes flatte.
4. **Des fonctions géantes** : `construireTerrain` (340 lignes), `prevoirCourses`, `creerPlaceur`, l'`update` de l'écran. La première et la troisième se découpent avec la carte (étape 4).
5. **L'affichage au pinceau** (`rendu.ts`, une partie d'`IleScene.ts`) : remplacé par la v0.4, ne pas le nettoyer avant.

## ④ La v0.4 (la carte, les graphismes), puis l'économie
- **Avec la carte : les métiers** (décidé, 24/12 : « il y a un nombre de places très grand pour tout, et un mécanisme logique qui fait que les gens ne changent pas trop »), avec « une plus grande modularité du royaume ». **D'abord un audit** : que les lois (qui gagne quoi, l'effet du nombre au même endroit, le savoir-faire) soient cohérentes et **visibles**, même pas équilibrées. Mesuré le 24/12 (3 îles, 20 jours) : 106 départs « pour une place qui rapporte plus », jusqu'à 3 métiers le même matin ; un métier que personne n'exerce promet 20 œufs d'or ; un tavernier vote pour lui-même quand il change de métier ; joueur seul tavernier, les métiers ne se reprennent que s'il les donne ; un marchand du comptoir perd sa place le premier jour. Idées : comparer avec ce qu'on gagnerait soi-même (débutant ailleurs, habile chez soi), l'essai de 5 jours avant de partir. Les places étant ouvertes, être remplacé et le choix des taverniers n'auraient plus lieu d'être pour les métiers.
- **Les graphismes** : un vrai jeu en pixel art (3/4, 32 px, assets gratuits ou générés) ; avec la carte, le gros chantier de la v0.4.
- **Les retours du 24/12, pour la v0.4** : qui est qui et quelle fonction se voient au dessin ; une animation pour chaque travail et pour le ralentissement (sable, fatigue) ; reconnaître à l'œil où sont les ressources ; de vraies portes ouvertes et fermées ; des menus moins austères ; plus de places dans les métiers (presque aucune ne se libère avant le jour 7).
- **La carte, plus organique** (dit par l'utilisateur, 21/12) : beaucoup plus d'**emplacements** où construire de nouvelles places, peut-être **changer la nature d'un bâtiment** (ça va avec le volet économie). À l'éditeur, par l'utilisateur : des abris près de la plage et de la taverne des plaines ; l'embuscade du piémont, trop loin de la route ; les torches posées mais pas encore éclairées ; la ruelle de 0,2 entre la taverne et le château des plaines (on s'y coince) ; la montagne sans route au sud perd des habitants (33 au jour 100 au lieu de 47 ; test assoupli à 70 %).
- **L'économie** (décidé : après les fonctionnalités) : **le joueur produit dix fois plus vite qu'un PNJ** (`gestes.joueur` ; il ne s'arrête que fatigué ou le sac plein : à régler avec la fatigue du travail et le sommeil) ; les caisses des moulins vides dès le 2ᵉ jour, celles des tavernes presque (1 à 45 œufs d'or) ; dormir ne coûte rien (une seconde réelle : travailler deux minutes, dormir, recommencer) ; le budget d'un chantier sous-estime son coût (et un chantier sans argent s'arrête, sans règle) ; **sur trois graines, une seule finit le chantier du roi des plaines en six jours** (les autres manquent de pierre ; mesuré le 21/12, avant et après les relations ; le 24/12, sur six graines, quatre à cinq le finissent ; le test `chantiers` tient une graine qui va au bout) ; les chantiers des montagnes attendent le bois ; la paie dépasse l'impôt ; qui tient la poule entasse l'or ; sur 400 jours l'île se vide (138 → 64) et dérive vers les plaines ; tout le monde finit ami ; une guerre tous les ~80 jours (visé : 20 à 30).
- **Les forces de rappel qui manquent** : une sortie pour l'or ; l'entretien des maisons, les raids qui les abîment (proposés, à décider) ; puis **un test de « santé du monde »** sur 500 à 1 000 jours et plusieurs îles (écart riches-pauvres, trésors, population, prix, bandits, guerres).

## Plus tard (V2, après la v1 ?)
Vêtements et armures ; bateaux à paliers ; les maîtres qui enseignent (« a été ruiné » sans effet) ; les options du joueur (sa mort, son âge, ses traits) ; les zones vides de la carte (lieux de monstres ou de butin).

## Questions ouvertes à l'utilisateur
- **La v0.4** : les maisons : aussi grandes qu'aujourd'hui, ou plus petites ? Qui bâtit : le roi seul, ou aussi un particulier sur un terrain acheté ?
- **Le vol** (redit le 24/12 : « ultra cheaté ») : de dos il réussit toujours, 30 % de la bourse, à volonté. Proposé : un mini-jeu comme la serrure (la préférence de Claude), ou la victime s'en aperçoit après coup et se méfie.
- **« Les chemins n'ont aucun sens »** (24/12) : c'est bien leur tracé (aucune porte n'est reliée) ; traité dans la v0.4.
