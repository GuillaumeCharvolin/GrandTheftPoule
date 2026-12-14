# Les retours sur la V2 (grosse session de test de l'utilisateur, jour du 10/12)

> Même méthode que `retours-v1.md` : l'utilisateur note en vrac ; Claude trie, regroupe par système et propose ; **l'utilisateur tranche** (il a aussi ses propres solutions) ; puis on corrige par lots. **Rien n'est codé tant que ce n'est pas tranché.**
> Repères : **[bug]** une erreur ; **[régr.]** le MVP le faisait ; **[prévu]** déjà sur la liste ; **[nouveau]** à décider.

## A. Bugs à corriger (sans question de design)
| # | Le retour | Cause probable | Proposition |
|---|---|---|---|
| A1 | Relancer : la partie devait se charger, rien ne s'est passé | le chargement de la sauvegarde (IndexedDB) échoue sans rien dire | chercher la cause ; en cas d'échec, le dire et proposer « nouvelle partie » |
| A2 | Un scénario (adresse précise) affiche quand même le message du prologue | le message est écrit sans regarder les paramètres | le retirer quand on part d'une adresse de test |
| A3 | Un carré noir fin autour du champ de vision la nuit | le masque de nuit est dessiné en morceaux qui se touchent mal | à corriger dans le dessin |
| A4 | Un point de vue la nuit : on voit aussi loin qu'en plein jour | la portée « grande » ignore la nuit | la nuit, un point de vue voit plus loin que d'en bas, mais moins que le jour |
| A5 | Le meunier fait des allers-retours rapides à l'étal du marchand ; des PNJ restent bloqués chez le marchand | une course qui s'annule et se relance (même famille que le bug des chantiers corrigé hier) | suivre un meunier pas à pas, corriger la règle |
| A6 | Des villageois achètent à manger alors que personne ne tient l'étal | l'achat des PNJ ne vérifie pas que la boutique est ouverte (le joueur, si) | une seule règle d'ouverture pour tous |
| A7 | Les prisonniers vont eux-mêmes en prison | la capture « téléporte » l'intention, personne ne les emmène | voir E4 (l'escorte) |
| A8 | Le raid contre les bandits de la forêt noire n'a pas marché (bizarre) | à rejouer pas à pas | à reproduire en test |
| A9 | Un panneau dans la forge | une erreur de données de la carte | le déplacer |
| A10 | On peut lire plusieurs fois le même panneau, et ce qu'il révèle s'écrit en petit en bas (comme un log) | | relire, oui ; mais ce qu'on découvre s'annonce en grand, une seule fois (voir B6) |
| A11 | Le roi se fait arrêter | **[régr.]** dans le MVP, le roi est au-dessus des lois | personne n'arrête le roi (sauf un ennemi en guerre) |
| A12 | Des PNJ travaillent tous au même point (les bandits du volcan) | un seul point de travail pour tous | répartir les postes (comme le comptoir et l'établi) |

## B. Lisibilité et interface (**[prévu]** : « la lisibilité, à reprendre »)
| # | Le retour | Proposition |
|---|---|---|
| B1 | Au prologue, au chargement : on ne sait pas si ça a planté | un écran de chargement (une barre, une phrase de ce qui se passe : « l'île vit ses 15 premiers jours… ») |
| B2 | Pas de pause | **Échap / P** : pause (le temps s'arrête, un menu : reprendre, sauver, recommencer la journée, nouvelle partie) |
| B3 | La faim est une phrase ; les PV ne se voient qu'en combat ; affamé, rien ne se voit | **des barres toujours visibles** (PV, faim, et la fatigue si on l'ajoute, D3) ; affamé : la barre clignote, on marche plus lentement |
| B4 | Pas d'emplacement pour l'outil ni l'armure | une ligne « équipé » dans l'inventaire : l'outil en main, l'arme, l'armure ; on équipe depuis le sac |
| B5 | Le carnet est bien, mais dur à utiliser | des onglets (gens, lieux, commandes, ambitions), au clavier ; une recherche simple |
| B6 | Les menus : la souris une fois toutes les 10 minutes ; des boutons qui font la même chose ; le menu « bâtir » pas clair, pas cliquable | **tout au clavier** (flèches + E, ou chiffres 1-9) ; revoir chaque menu (un bouton = une action) ; le menu bâtir refait (ce que ça coûte, ce que ça donne) |
| B7 | On ne peut pas parler aux gens quand ils sont près de quelque chose (un panneau, une boutique) | **E vise ce qu'on regarde** (le PNJ devant soi passe d'abord) ; si deux choses se valent, on change avec une touche |
| B8 | La carte (M) n'existe qu'en triche ; elle est trop petite | **M pour tous** : grande carte plein écran, ce qu'on a découvert, les noms des lieux, où l'on est |
| B9 | On ne sait pas où sont les bâtiments ; ils ne sont pas explicites | une enseigne (icône) sur chaque bâtiment ; les noms sur la carte M ; les panneaux des chemins |
| B10 | Devant une boutique : quand ouvre-t-elle ? | l'enseigne dit « ouvert de 8 h à 18 h » (à peu près), ou « fermé : revient vers 8 h » |
| B11 | Roi, intendant, capitaine : aucune différence avec les autres | **[prévu, graphismes]** couronne, chapeau, plume, étendard ; en attendant : une petite marque de couleur |
| B12 | Le roi ne sait pas où est son capitaine ; on ne comprend pas comment arriver à un rôle ni ce qu'il permet | **[prévu]** « comme des quêtes » : selon son rôle, des repères sur la carte (le roi voit son capitaine, son intendant ; le garde, sa ronde) ; dans le carnet, chaque ambition dit ses étapes (« pour être chevalier : un haut fait, que le roi t'apprécie ») et ce qu'elle donne |
| B13 | Je ne comprends pas comment prendre une commande à la taverne | la louée (7 h-8 h) n'est pas expliquée ; proposition : **prendre à toute heure** (la louée reste le moment où les journaliers viennent), et l'ardoise dit clairement « E : prendre » |

## C. Le monde, les chemins, l'ennui en route
| # | Le retour | Proposition |
|---|---|---|
| C1 | On va aussi vite hors des chemins : ils ne sont qu'un dessin | **[nouveau]** **on va plus vite sur un chemin** (×1,3 ?), plus lentement dans l'herbe haute, la forêt, le marécage ; **les PNJ prennent les chemins** (le calcul de route les préfère) |
| C2 | Les chemins n'ont pas de sens par rapport aux maisons et aux ponts ; il en manque | reprendre les cartes : chaque porte reliée à un chemin, chaque pont au bout d'un chemin |
| C3 | Presque jamais d'embuscade ; les bandits vont à découvert, près de la guilde ; ceux du nord passent au milieu des fosses du marécage | conséquence de C1 : quand tout le monde passe par les chemins, les embuscades (prévues sur les chemins) arrivent. Les bandits ont **leurs sentiers** (en forêt, à couvert) et ne sortent que pour l'embuscade, le marché du comptoir, leur retour |
| C4 | La carte est vide, on s'ennuie en route | **[nouveau]** des rencontres sur la route : marchands et voyageurs (C1 les y met), bêtes en forêt (**[prévu]** : les gardes les repoussent, les épées s'usent), un PNJ qui demande de l'aide, des objets à ramasser ; la route plus courte en temps (C1) |
| C5 | Des arbres qu'on ne peut pas récolter, sans différence visuelle | on récolte à n'importe quel arbre d'un bois (pas seulement les zones) ; sinon, les arbres récoltables se distinguent |
| C6 | Les zones de récolte sont « fainéantes » (le quai à 200 m de l'eau) ; on ne sait pas où récolter | **récolter au contact de la ressource** : l'eau (au bord, ou en barque), l'arbre, le champ, la roche ; la ressource s'éclaire quand on est assez près (comme la cible du vol) |

## D. Le joueur : le temps, le corps
| # | Le retour | Proposition |
|---|---|---|
| D1 | Fabriquer fait passer le temps ; récolter prend du temps réel (et on s'ennuie) | **une seule règle** : on choisit « travailler 1 h / jusqu'à midi / jusqu'au soir », le temps passe vite pendant qu'on regarde son personnage travailler (on peut s'arrêter) ; ce qu'on récolte s'affiche à la fin |
| D2 | Pas de malus à ne pas dormir | **[nouveau]** une jauge de fatigue : sans sommeil, on récolte moins, on voit moins loin, on frappe moins fort ; dormir dehors repose mal (déjà vrai pour les PNJ) |
| D3 | On ne peut pas boire de bière | **[nouveau]** boire : la fatigue baisse un peu et on a du courage (frapper plus fort ? les gens nous apprécient plus à la taverne ?), mais trop boire : on titube, on voit moins bien |
| D4 | Se marier seulement avec quelqu'un du sexe opposé | **[nouveau, simple]** ; ça colle avec les naissances (et les PNJ font déjà des couples homme-femme ? à vérifier) |

## E. La loi, le vol, les maisons
| # | Le retour | Proposition |
|---|---|---|
| E1 | La justice n'est pas intuitive : un message, mais on bouge encore ; « se rendre » arrête ou fait payer alors que personne n'est à côté | **se rendre au garde qui est là** : le garde vient jusqu'à nous ; le choix (se rendre / fuir / se battre) n'apparaît qu'à son contact, et le jeu attend la réponse ; sans garde, on est « recherché » et rien d'autre |
| E2 | Voler est trop facile et la sanction ridicule | **arrêté = on perd tout ce qu'on porte** (rendu aux volés, le reste au trésor) + le cachot ; **voler devient plus dur** : chaque vol peut échouer (on se fait sentir), plus dur sur quelqu'un qui est réveillé et qui marche ; les gens se souviennent de qui était là quand leur bourse a disparu |
| E3 | Les maisons devraient être fermées quand personne n'est là (comme le MVP), avec un coffre qu'on peut voler | **[régr.]** porte fermée à clé quand la maison est vide ; le coffre (qui existe déjà, invisible) se dessine ; le crocheter prend du temps et fait du bruit |
| E4 | Quand on les bouscule, tous les villageois fuient | selon les traits : le courageux, le fort ripostent ; le peureux fuit ; le garde arrête |
| E5 | (lié) Les prisonniers vont seuls au cachot | **l'escorte** : celui qui capture emmène le prisonnier (il le suit attaché) ; on peut le délivrer en route |

## F. Les PNJ et l'économie
| # | Le retour | Proposition |
|---|---|---|
| F1 | Les nobles ne bougent pas de la journée | **[nouveau]** une journée de noble : la cour le matin (au château), la ronde des terres ou la chasse l'après-midi, la taverne le soir ; en guerre, ils défendent (déjà) |
| F2 | Commercer avec le capitaine (l'armurerie) n'a pas de sens | l'armurerie est privée : on ne l'achète pas ; elle se pille (raid) ou se vole |

## G. La guerre et les rôles du joueur
| # | Le retour | Proposition |
|---|---|---|
| G1 | L'armée n'attend personne pour partir en raid ; on ne sait pas combien partiront avant d'ordonner | **le rassemblement** : la troupe se réunit à la caserne (une heure), puis part ensemble ; l'ordre dit avant « 6 soldats partiraient (4 gardes, 2 chevaliers) » |
| G2 | Les rôles ne marchent pas bien : on ne comprend pas comment y arriver ni ce qu'ils permettent | voir B12 (repères de rôle, étapes des ambitions) ; et pour chaque rôle, une fiche « ce que tu peux faire » |

## H. Les scénarios de test
- **« Je ne sais pas comment ouvrir les scénarios »** : ils sont dans `docs/scenarios-test.md` (des adresses à coller). Proposition : **un menu des scénarios dans le jeu** (en triche, F2 → « scénarios » : on clique, la partie part au bon endroit, à la bonne heure, avec le bon rôle), et chaque fin de lot donne la liste avec des **liens complets** cliquables.

## Ordre proposé (à trancher)
1. **Les bugs** (A) et **le roi au-dessus des lois** : un lot court.
2. **Le confort de base** : pause, barres, chargement, E qui vise, menus au clavier, carte M (B1-B8).
3. **Les chemins qui comptent** (C1-C3) : ça règle à la fois l'ennui, les embuscades, les bandits à découvert.
4. **La loi** (E1-E5) : se rendre, perdre tout, maisons fermées, coffre, escorte.
5. **Le temps du joueur** (D1-D3) : travailler en accéléré, fatigue, bière.
6. **Les rôles lisibles** (B12, G1, G2) et la journée des nobles (F1).
7. Puis la guilde, les ambitions… (la suite prévue).

## Les décisions de l'utilisateur (après le tri)
- **Tout ce qui n'est pas commenté ci-dessous : approuvé.**
- **Le prologue → une graine (seed)** : la partie part d'une graine ; certaines valeurs du départ en dépendent (qui tient la poule…), en plus des décisions aléatoires. Plus de prologue de 15 jours à attendre.
- **Un audit des journées de tout le monde** (les horaires de chaque rôle) : que chacun s'y retrouve.
- **La carte (M)** : sans triche, M ouvre la grande carte (les zones découvertes) ; en triche, M la dévoile toute. À terme, un hybride où l'on peut zoomer sur un endroit.
- **Les commandes** : **on garde la louée (7 h-8 h)** ; mais en cliquant sur une commande, on lit clairement « on la prend entre 7 h et 8 h ».
- **Les cartes à reprendre (chemins, maisons, ponts)** : c'est l'utilisateur qui s'en charge, avec **un outil** (un éditeur avec les éléments du jeu) ; Claude traduit ensuite dans le jeu.
- **L'ennui en route** : oui, plein d'éléments à ajouter.
- **Récolter et fabriquer** : à terme un mini-jeu ; d'ici là, « travailler 1 h / jusqu'à… » (le temps passe vite).
- **Le vol qui peut échouer : non.** Il faudra trouver autre chose pour le rendre plus dur ; **en attendant, on ne touche pas au vol.**
- **Les nobles** : leur trouver une vraie utilité (à concevoir).
- **La vitesse sur les chemins : ×1,25.**
- **Pas de commande à toute heure.**
- **Arrêté, on perd tout ce qu'on porte.**
- **La fatigue** : on fatigue ; pour dormir, on paie la taverne (ou sa maison) ; sinon, on est moins bon dans ses activités.
- **La bière** : on la boit pour être moins fatigué et pour manger un peu.
- **La vue la nuit** : **des torches** à certains endroits, qui éclairent autour d'elles comme autour du personnage ; du haut des remparts, on voit les endroits éclairés, mais pas plus loin autour de soi.
- **Les scénarios et les documents** : les scénarios deviennent du code (un menu dans le jeu, vérifiés par un test) ; **un audit et une simplification des documents de design** (trop gros : on perd le contexte).

## Tests des étapes 1 à 5 (déc. 2026) — retours de l'utilisateur, mis en forme
| # | Scénario | Le retour | Ce qu'on fait (✅ fait, déc. 2026 : `journal.md`) |
|---|---|---|---|
| T1 | marchand | Ysengrin n'a pas pris d'escorte alors qu'il avait la somme | normal s'il part du comptoir (pas de garde au comptoir) ; à vérifier : il n'engage qu'en quittant une place où un garde est libre tout près |
| T2 | marchand | il suit mal les routes (il passe sur les bords, dans l'herbe) | les chemins tracés à la cellule « coupent » les virages ; corriger le tracé |
| T3 | embuscade | bandits et herboristes cueillent au même endroit | les herboristes vont aux coins d'herbes près de la lisière ; jamais au même endroit que les bandits |
| T4 | embuscade | « fuir » : les bandits ne poursuivent pas | ils poursuivent celui qui fuit (un moment) |
| T5 | embuscade | le bandit attend pile sur la route ; on repasse au même endroit sans réaction | une cachette au bord de la route (les bandits y sont cachés, ils te tombent dessus) ; une embuscade retombe sur qui repasse |
| T6 | embuscade | après un combat : le bandit assommé, le garde et le marchand restés plantés, les autres bandits retournés guetter | la bande se bat ensemble ; personne ne reste planté (règle générale : qui est loin de son but sans chemin le recalcule) |
| T7 | embuscade | parfois on est « lent » sans savoir pourquoi | dire pourquoi (fatigue, sol, ivresse…) |
| T8 | embuscade | route > chemin > sentier, au dessin comme à la vitesse ; pont et place du marché = route | à faire |
| T9 | embuscade | une escorte bugge (Gautier suit Ermeline, puis va-et-vient très rapide, puis rentre) | suivre de près sans recalculer le chemin à chaque pas |
| T10 | monstre | ils restent près de l'antre | ils foncent sur leur cible : parmi les trois plus proches de métiers différents, une au hasard |
| T11 | monstre | ils ne réattaquent pas quand on reprend ses esprits | ils réattaquent (on annule « il ne s'acharne pas ») |
| T12 | guet | rien ne montre qu'un garde est en haut | un signe au-dessus de lui |
| T13 | guet | les gardes ne restent pas assez en haut ; personne la nuit | presque toujours un garde à chaque tour, même la nuit ; des gardes de nuit en ville |
| T14 | guet | la vue des points de vue : +1/3 | grande portée ×4/3 |
| T15 | guet | une maison fermée : parfois on entre sans crocheter | bug à trouver |
| T16 | guet | la nuit, un garde ne voit que ce qui est éclairé ; en hauteur, il voit par-dessus les murs, pas dans les maisons | à faire (règle générale de la vue) |
| T17 | butin | les endroits où dormir : une indication, et E propose de dormir | à faire |
| T18 | butin | ne pas attendre la nuit pour dormir | dormir à toute heure, jusqu'à être reposé |
| T19 | carte | « oui ok pas mal » | — |

## Tests après l'étape 2 du tronc commun (13/12/2026) — retours de l'utilisateur
| # | Sujet | Retour | Ce qui est décidé / fait |
|---|---|---|---|
| T20 | embuscade | les bandits sont visibles : rien ne fait « embuscade » | une vraie règle **pour tous** : immobile dans une cachette (un buisson), on n'est vu qu'à courte distance (joueur et PNJ ; le joueur peut s'y cacher) ; plus de bandit invisible partout (la rustine de l'affichage) |
| T21 | embuscade | ils se mettent tous au même endroit sur la route | des buissons **tout autour** du lieu d'embuscade ; chaque bandit le sien ; ils **surgissent au bon moment** (quand la victime est au milieu) |
| T22 | embuscade | le marchand va plus vite qu'eux, même sur la route | mesuré : même vitesse, mais un attaquant ne rattrape jamais quelqu'un qui marche aussi vite que lui, et la victime continuait sa route tant qu'on ne l'avait pas frappée. Règle générale : **celui sur qui on se jette réagit tout de suite** (il s'arrête et se défend, ou il fuit). Pas de course pour l'instant (décidé) |
| T23 | embuscade | arrêter de poursuivre plus vite ; ne jamais entrer dans les villes | la poursuite dure moins longtemps ; **la bande lâche dès que sa proie entre sur le territoire d'un royaume** (décidé) |
| T24 | embuscade | le popup sort de nulle part | il ne vient **qu'au contact** d'un bandit (comme la sommation du garde) |
| T25 | discussion | un personnage assommé discute quand même | on ne parle qu'à quelqu'un d'éveillé et conscient |
| T26 | journaliers | ceux des montagnes vont couper du bois en traversant le camp des bandits ; les montagnes n'ont pas de bois | le journalier récolte **à la main ce que le sol offre, au plus près de chez lui à pied** (la même règle que le joueur) |
| T27 | travail | plein de PNJ travaillent exactement au même point | **personne ne se tient exactement sur quelqu'un** : à l'arrivée, on prend une place libre autour (comme les postes des boutiques, mais partout) |
| T28 | travail | on peut travailler une heure sans rien obtenir | **une estimation** de ce qu'on va récolter ; ne proposer que si l'on récolte au moins une ressource |

## Tests après le tronc commun (déc. 2026) — retours de l'utilisateur
| # | Sujet | Retour | Ce qui est décidé / fait |
|---|---|---|---|
| T29 | économie | je n'arrive pas à vendre mon blé au moulin (« peut-être un problème plus général ») | trouvé : **les moulins n'ont plus d'argent** (les fermiers leur vendent tout le matin ; dès le 2e jour, deux moulins sur trois ont une caisse vide) — de l'équilibrage (plus tard) ; **fait** : l'écran dit pourquoi (« plus d'argent », « en a assez », « en prend n ») |
| T30 | louée | ce qu'on y demande est presque impossible au début ; on ne comprend pas bien comment ça marche (peu d'informations claires, interface austère) | **fait** : de petites commandes faisables à la main (une journée de récolte : 2 bûches, 15 herbes) dès le premier jour ; l'ardoise expliquée (ce qu'on gagne, ce qu'il faut, pourquoi pas maintenant ; on clique) |
| T31 | guerre | les raids ne sont pas lisibles : les soldats trop espacés (ils devraient y aller tous ensemble) ; les habitants devraient fuir (comme devant les monstres) et alerter les gardes ; tous les gardes et les nobles devraient converger pour défendre | **fait** : la troupe marche groupée ; les habitants courent prévenir un garde (la règle commune), qui y court et crie « aux armes » : les gardes et les nobles armés qui l'entendent accourent, de proche en proche |
| T32 | loi | les gardes qui surveillent devraient agir s'ils voient quelque chose (un monstre, un bandit qui attaque, un raid) | **fait** : une règle générale : le garde agit sur ce qu'il voit, à la portée de sa vue (loin du haut d'une tour) : un recherché, un monstre, un ennemi |
| T33 | déplacement | encore des PNJ qui font des allers-retours sur place | trouvé et corrigé : **un tavernier allait « acheter » à manger dans sa propre taverne**, qu'il fermait en quittant le comptoir (140 demi-tours en 3 jours) ; règle générale : on n'achète pas dans la boutique qu'on tient, on y mange sur le stock. Mesuré : plus d'allers-retours rapides (au plus 7 petits écarts en 3 jours) |
| T34 | rôles | avec un poste d'importance, voir sur la carte les endroits et les gens utiles (roi : le capitaine…) | **fait** : sur la carte (M), tes chefs (le capitaine, le roi, l'intendant selon ta place) et les lieux de ton service (ton poste, la caserne, le trésor) |
| T35 | vol | le trésor, la boutique, l'armurerie… ne sont toujours pas des coffres avec lesquels on peut interagir (les voler) | **fait** : le trésor, la caisse de chaque boutique, l'armurerie : un coffre au fond du lieu, qu'on fouille comme celui d'une maison (un vol si on le voit) ; ces lieux ferment la nuit (on crochète) |
| T36 | embuscade | toujours pas : un seul s'embusque, on le voit, les buissons sont trop loin de la route | trouvé : les trois bandits étaient bien cachés, mais on voyait dans un buisson jusqu'à 1 unité, et le plus proche de la route était souvent à moins de 1 unité de celui qui passe (on ne voyait que lui) ; **fait** : les buissons collés à la route (0,15 à 0,3), on ne voit dans un buisson qu'en le touchant presque (0,45) ; et **une bande ne court après un fuyard qu'un quart d'heure** (la règle du joueur, pour tous ; elle le poursuivait une heure). À voir à l'éditeur : l'« Embuscade du piémont » est à plus d'une unité de la route |
