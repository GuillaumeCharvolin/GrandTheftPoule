# L'inventaire des dessins (2/1/2027)

> Rien n'a bougé : c'est un état des lieux. Validé = Guillaume l'a dit, avec sa phrase et sa date (le détail : `docs/journal.md`). « Fait, à juger » ne compte pas. Les phrases viennent du journal, orthographe corrigée. Lu sur `v0.4` au commit 68e718c.

## En bref

| état | images |
|---|---|
| validé | 138 |
| refusé | 29 |
| remplacé | 56 |
| on ne sait pas | 144 |
| déjà aux archives | 56 |
| ses dessins et les modèles à redessiner | 16 |
| planches de la réserve (fabriquées) | 15 |
| **total** (images et animations de `art/`) | 454 |

**La réserve** : 330 pièces, 262 validées, 68 pas validées.

**À ranger** : 47 images refusées ou remplacées peuvent partir aux archives ; 38 attendent (chantier ouvert, ou image lue par un dessin).

## Refusé

| image | ce qu'il en a dit | on attend |
|---|---|---|
| `batiments/facades-camps.png` | les tentes « la texture j'aime pas », la tour de guet « je suis pas fan » (27/12) |  |
| `batiments/tente.png` | « Les graphismes des murs sont à revoir » (27/12) |  |
| `gestes/assomme.gif` | « Les étoiles sont à revoir » (27/12) |  |
| `gestes/gestes-1.gif` | refusés par lui (26/12, feuille de route) |  |
| `gestes/gestes-2.gif` | refusés par lui (26/12, feuille de route) |  |
| `gestes/gestes-3.gif` | refusés par lui (26/12, feuille de route) |  |
| `gestes/loup.gif` | « trop robotique », « il marche à l'envers » (27/12) |  |
| `gestes/loup.png` | « trop robotique », « il marche à l'envers » (27/12) |  |
| `gestes/monstre.gif` | « même commentaire que pour le loup […] sinon c cool » (27/12) |  |
| `gestes/part.gif` | « on a déjà fixé que le partage du butin n'existe pas » (27/12) |  |
| `kit/esquisse-cachot-montagnes-a.png` | « y a rien qui me convainc vraiment » (2/1) | chantier : montagnes |
| `kit/esquisse-cachot-montagnes-b.png` | « y a rien qui me convainc vraiment » (2/1) | chantier : montagnes |
| `kit/esquisse-cachot-montagnes-c.png` | « y a rien qui me convainc vraiment » (2/1) | chantier : montagnes |
| `kit/esquisse-cachot-montagnes-d.png` | « y a rien qui me convainc vraiment » (2/1) | chantier : montagnes |
| `kit/esquisse-cachot-montagnes-e.png` | « y a rien qui me convainc vraiment » (2/1) | chantier : montagnes |
| `kit/esquisse-cachot-montagnes-f.png` | « y a rien qui me convainc vraiment » (2/1) | chantier : montagnes |
| `kit/esquisse-port-ecueils.png` | « oublie les murs dans l'eau » (2/1) | chantier : port |
| `kit/esquisse-port-palais.png` | « J'ai pas envie d'une simple place pour le trésor », « le bateau royal fait trop simple » (2/1) | chantier : port |
| `kit/esquisse-port-reorganise.png` | « J'ai pas envie d'une simple place pour le trésor », « le bateau royal fait trop simple » (2/1) | chantier : port |
| `kit/esquisse-port-rond.png` | « oublie les murs dans l'eau » (2/1) | chantier : port |
| `kit/esquisse-port-royal.png` | « non » au bateau royal (2/1) | chantier : port |
| `kit/esquisse-port-tresor-tours.png` | refusé avec la ville des écueils (2/1) | chantier : port |
| `kit/esquisse-port-tresor.png` | « J'ai pas envie d'une simple place pour le trésor », « le bateau royal fait trop simple » (2/1) | chantier : port |
| `kit/esquisse-tresor-cascade.png` | « pas dingue » (30/12) |  |
| `pieces/guilde-porte-sud.png` | « les murailles font pas assez pixel art » (27/12) ; remplacée par `fort.py` |  |
| `pieces/montagnes-ponts.png` | la roche en biais, « slop complet » (27/12) |  |
| `pieces/parois.png` | « on ne devrait même pas voir la pierre » (27/12) ; remplacée par `kit_falaise.py` |  |
| `pieces/pont-de-corde.png` | « le bois est bizarrement placé » (27/12) |  |
| `pieces/remparts.png` | « retravaille entièrement la muraille » (27/12) ; remplacée par `fort.py` |  |

## Remplacé

| image | ce qu'il en a dit | remplacé par | on attend |
|---|---|---|---|
| `batiments/facades-de-cote.png` | même toit de paille (28/12) ; les maisons et les murs ont été refaits depuis | `kit/toits-plaines.png`, `kit/fenetres.png` |  |
| `batiments/facades-lieux.png` | le château, la salle du trône et la muraille de cette planche ont été refaits | `chateau.py`, `trone.py`, `fort.py` (validés) |  |
| `batiments/facades-plaines.png` | « j'aime pas vraiment le toit en paille » (28/12) | les toits par usage, `kit/toits-plaines.png` |  |
| `batiments/poule-d-or-propositions.png` | « je vais prend celle de paon » (29/12) | la paonne, `poule_anime.py` |  |
| `gens/armures.png` | les armures entières laissent la place aux protections (26/12) | `gens/equipement-2.png` |  |
| `gens/equipement.png` | « remplace les trois armures d'avant » (26/12) | `gens/equipement-2.png` |  |
| `ile/ile-camp-foret.png` | l'ancienne carte : « tu as trop essayé de coller à la carte » (27/12) | le nouveau plan, `plan/` et `kit/ile-*` |  |
| `ile/ile-camp-lac.png` | l'ancienne carte : « tu as trop essayé de coller à la carte » (27/12) | le nouveau plan, `plan/` et `kit/ile-*` |  |
| `ile/ile-comptoir.png` | l'ancienne carte : « tu as trop essayé de coller à la carte » (27/12) | le nouveau plan, `plan/` et `kit/ile-*` |  |
| `ile/ile-entiere.png` | l'ancienne carte : « tu as trop essayé de coller à la carte » (27/12) | le nouveau plan, `plan/` et `kit/ile-*` |  |
| `ile/ile-montagnes.png` | l'ancienne carte : « tu as trop essayé de coller à la carte » (27/12) | le nouveau plan, `plan/` et `kit/ile-*` |  |
| `ile/ile-moulins.png` | l'ancienne carte : « tu as trop essayé de coller à la carte » (27/12) | le nouveau plan, `plan/` et `kit/ile-*` |  |
| `ile/ile-plaines.png` | l'ancienne carte : « tu as trop essayé de coller à la carte » (27/12) | le nouveau plan, `plan/` et `kit/ile-*` |  |
| `ile/ile-port.png` | l'ancienne carte : « tu as trop essayé de coller à la carte » (27/12) | le nouveau plan, `plan/` et `kit/ile-*` |  |
| `ile/petite-carte-11.png` | « c'est censé être une carte ? » (28/12) | `meubles.carte_ile` | lu par `meubles.py` |
| `ile/petite-carte-46.png` | « c'est censé être une carte ? » (28/12) | `meubles.carte_ile` | lu par `meubles.py` |
| `kit/cours.png` | choix fait : la cour de travail (28/12) | `cours.cour('travail', …)`, la réserve |  |
| `kit/emblemes.png` | choix fait : l'abeille, en attendant le vote (28/12) | la réserve, `reserve/emblemes.png` |  |
| `kit/esplanade-trone.png` | refaite en U, « c'est bien mieux » (30/12) | `esplanade.py` |  |
| `kit/esquisse-cachot-montagnes-carte-2.png` | cartes des idées écartées (2/1) | `kit/cachot-montagnes-ville.png` | chantier : montagnes |
| `kit/esquisse-cachot-montagnes-carte.png` | cartes des idées écartées (2/1) | `kit/cachot-montagnes-ville.png` | chantier : montagnes |
| `kit/esquisse-cachot-montagnes-g.png` | il a choisi l'idée 10 (2/1) | `kit/cachot-montagnes-*.png` | chantier : montagnes |
| `kit/esquisse-cachot-montagnes-h.png` | il a choisi l'idée 10 (2/1) | `kit/cachot-montagnes-*.png` | chantier : montagnes |
| `kit/esquisse-cachot-montagnes-i.png` | il a choisi l'idée 10 (2/1) | `kit/cachot-montagnes-*.png` | chantier : montagnes |
| `kit/esquisse-cachot-montagnes-j.png` | « l'idée 10 me plaît » (2/1), reprise et développée | `kit/cachot-montagnes-*.png` | chantier : montagnes |
| `kit/esquisse-cachot-tours-1.png` | il a pris la grimpée (2/1) | `kit/cachot-montagnes-*.png` | chantier : montagnes |
| `kit/esquisse-cachot-tours-2.png` | il a pris la grimpée (2/1) | `kit/cachot-montagnes-*.png` | chantier : montagnes |
| `kit/esquisse-cachot-tours-3.png` | il a pris la grimpée (2/1) | `kit/cachot-montagnes-*.png` | chantier : montagnes |
| `kit/esquisse-cachot-tours-4.png` | il a pris la grimpée (2/1) | `kit/cachot-montagnes-*.png` | chantier : montagnes |
| `kit/esquisse-cachot-tours-5.png` | il a pris la grimpée (2/1) | `kit/cachot-montagnes-*.png` | chantier : montagnes |
| `kit/esquisse-cachot-tours-6.png` | il a pris la grimpée (2/1) | `kit/cachot-montagnes-*.png` | chantier : montagnes |
| `kit/esquisse-cachot-tours-7.png` | il a pris la grimpée (2/1) | `kit/cachot-montagnes-*.png` | chantier : montagnes |
| `kit/esquisse-camp-foret-a.png` | les étapes avant le camp validé (2/1) | `kit/esquisse-camp-foret-h.png` | chantier : camps |
| `kit/esquisse-camp-foret-b.png` | les étapes avant le camp validé (2/1) | `kit/esquisse-camp-foret-h.png` | chantier : camps |
| `kit/esquisse-camp-foret-c.png` | les étapes avant le camp validé (2/1) | `kit/esquisse-camp-foret-h.png` | chantier : camps |
| `kit/esquisse-camp-foret-d.png` | les étapes avant le camp validé (2/1) | `kit/esquisse-camp-foret-h.png` | chantier : camps |
| `kit/esquisse-camp-foret-e.png` | les étapes avant le camp validé (2/1) | `kit/esquisse-camp-foret-h.png` | chantier : camps |
| `kit/esquisse-camp-foret-f.png` | les étapes avant le camp validé (2/1) | `kit/esquisse-camp-foret-h.png` | chantier : camps |
| `kit/esquisse-camp-foret-g.png` | les étapes avant le camp validé (2/1) | `kit/esquisse-camp-foret-h.png` | chantier : camps |
| `kit/esquisse-cathedrale-lac-a.png` | étape avant la cathédrale validée (1/1) | `kit/ile-tresor-corps*.png` |  |
| `kit/esquisse-cathedrale-lac-b.png` | « mon préf c'est le A » (30/12) | la cathédrale validée, `kit/ile-tresor-corps*.png` |  |
| `kit/esquisse-cathedrale-lac-c.png` | « mon préf c'est le A » (30/12) | la cathédrale validée, `kit/ile-tresor-corps*.png` |  |
| `kit/esquisse-cathedrale-pont-large.png` | étape avant la cathédrale validée (1/1) | `kit/ile-tresor-corps*.png` |  |
| `kit/esquisse-port-a.png` | idée retenue puis refaite (1/1) | `kit/port-v5-*.png` | chantier : port |
| `kit/esquisse-port-b.png` | il a pris le galion de côté (1/1) | `kit/port-v5-*.png` | chantier : port |
| `kit/esquisse-port-c.png` | il a pris le galion de côté (1/1) | `kit/port-v5-*.png` | chantier : port |
| `kit/esquisse-tresor-cathedrale-ville.png` | étape avant la cathédrale validée (1/1) | `kit/ile-tresor-corps*.png` |  |
| `kit/esquisse-tresor-cathedrale.png` | étape avant la cathédrale validée (1/1) | `kit/ile-tresor-corps*.png` |  |
| `kit/essai-falaise.png` | essai « ça va » (27/12), posé depuis sur l'île | `kit/ile-*.png` |  |
| `kit/essai-muraille.png` | essai « ça va » (27/12), couleurs changées depuis (28/12) | `kit/murailles.png` |  |
| `kit/essai-porte34-se.png` | « la porte est bien » (28/12), emblèmes et pierre changés depuis | `kit/ile-porte-montagnes-*.png` |  |
| `kit/essai-porte34-so.png` | « la porte est bien » (28/12), emblèmes et pierre changés depuis | `kit/ile-porte-montagnes-*.png` |  |
| `kit/muraille.png` | essai « ça va » (27/12), couleurs changées depuis (28/12) | `kit/murailles.png`, la réserve |  |
| `kit/place-forte-pieces.png` | « Trop de problèmes un peu de partout » (29/12) | `reserve/place-forte.png` |  |
| `nature/carriere.png` | la carrière refaite puis validée (28/12) | `kit/ile-carriere.png` |  |
| `nature/decor-dehors.png` | « le seul qui tient la route c'est le panneau » (28/12), tout le reste refait | `dehors.py`, la réserve |  |

## On ne sait pas

| image | ce qu'il en a dit |
|---|---|
| `batiments/auberge.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/caserne-2.gif` | l'écu « moche » (27/12), refait depuis ; la salle jamais revue |
| `batiments/caserne-3.gif` | l'écu « moche » (27/12), refait depuis ; la salle jamais revue |
| `batiments/caserne-montagnes.gif` | l'écu « moche » (27/12), refait depuis ; la salle jamais revue |
| `batiments/caserne-nuit.gif` | l'écu « moche » (27/12), refait depuis ; la salle jamais revue |
| `batiments/caserne-port.gif` | l'écu « moche » (27/12), refait depuis ; la salle jamais revue |
| `batiments/caserne.gif` | l'écu « moche » (27/12), refait depuis ; la salle jamais revue |
| `batiments/chantier.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/chateau.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/donjon.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/facades-montagnes.png` | seul le linge est « à revoir » (27/12) |
| `batiments/facades-navires.png` | « les bateaux sont cool mais ils font trop bateau + maison » (27/12) |
| `batiments/facades-port.png` | pas de mot sur cette planche ; la tour de guet qu'on y voit, « pas fan » (27/12) |
| `batiments/guilde.png` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/herboriste-2.gif` | « devrait changer un peu plus entre les tiers » (27/12) |
| `batiments/herboriste-3.gif` | « devrait changer un peu plus entre les tiers » (27/12) |
| `batiments/herboriste.gif` | « devrait changer un peu plus entre les tiers » (27/12) |
| `batiments/herboriste.png` | « devrait changer un peu plus entre les tiers » (27/12) |
| `batiments/maison-2.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/maison-3.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/maison-longue-2.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/maison-longue-3.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/maison-longue.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/maison-montagnes.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/maison-nuit-port.png` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/maison-nuit.png` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/maison-port.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/maison.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/meubles.png` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/meunier-2.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/meunier-3.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/outilleur-2.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/outilleur-3.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/palais.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/parcelles.png` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/repaire-lac.png` | « C'est propre » dit du repaire (28/12), mais seul celui de la forêt a eu son « ça va » |
| `batiments/repaire-massif.png` | « C'est propre » dit du repaire (28/12), mais seul celui de la forêt a eu son « ça va » |
| `batiments/taverne-chene-plaines-1.png` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/taverne-chene-plaines-2.png` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/taverne-chene-plaines-3.png` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/taverne-etage.png` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/tavernier-2.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/tavernier-3.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/tavernier-de-cote.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/tavernier-montagnes.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/tavernier-nuit-montagnes.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/tavernier-nuit-port.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/tavernier-nuit.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/tavernier-port.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/tavernier.gif` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/tavernier.png` | vu le 27/12 (ou jamais), pas de phrase sur cette image |
| `batiments/tisserand-2.gif` | « sinon le reste est bon » (27/12), trois points corrigés, jamais revus |
| `batiments/tisserand-3.gif` | « sinon le reste est bon » (27/12), trois points corrigés, jamais revus |
| `batiments/tisserand-de-cote.gif` | « sinon le reste est bon » (27/12), trois points corrigés, jamais revus |
| `batiments/tisserand.gif` | « sinon le reste est bon » (27/12), trois points corrigés, jamais revus |
| `batiments/tisserand.png` | « sinon le reste est bon » (27/12), trois points corrigés, jamais revus |
| `ecrans/ecran-ardoise.png` | vu, pas de phrase |
| `ecrans/ecran-boutique.png` | vu, pas de phrase |
| `ecrans/ecran-carnet-carte.png` | vu, pas de phrase |
| `ecrans/ecran-carnet-commandes.png` | vu, pas de phrase |
| `ecrans/ecran-carnet-fabriquer.png` | vu, pas de phrase |
| `ecrans/ecran-carnet-le-savoir.png` | vu, pas de phrase |
| `ecrans/ecran-carnet-les-gens.png` | vu, pas de phrase |
| `ecrans/ecran-carnet-moi.png` | vu, pas de phrase |
| `ecrans/ecran-carnet-sac.png` | vu, pas de phrase |
| `ecrans/ecran-coffre-autre.png` | vu, pas de phrase |
| `ecrans/ecran-coffre.png` | vu, pas de phrase |
| `ecrans/ecran-dormir.png` | vu, pas de phrase |
| `ecrans/ecran-parler.png` | vu, pas de phrase |
| `ecrans/ecran-pause.png` | vu, pas de phrase |
| `ecrans/ecran-pieces.png` | vu, pas de phrase |
| `ecrans/ecran-serrure.png` | vu, pas de phrase |
| `ecrans/ecran-sommation.png` | vu, pas de phrase |
| `ecrans/ecran-titre.png` | vu, pas de phrase |
| `ecrans/jeu.gif` | vu, pas de phrase |
| `ecrans/objets.png` | vu, pas de phrase |
| `ecrans/titre.gif` | vu, pas de phrase |
| `gestes/adoubement.gif` | « les animations sont cool par contre on garde » (27/12), dit en bloc, pas sur celle-ci |
| `gestes/barque.gif` | « les animations sont cool par contre on garde » (27/12), dit en bloc, pas sur celle-ci |
| `gestes/combat.gif` | « les animations sont cool par contre on garde » (27/12), dit en bloc, pas sur celle-ci |
| `gestes/echanges.gif` | « les animations sont cool par contre on garde » (27/12), dit en bloc, pas sur celle-ci |
| `gestes/embuscade.gif` | « les animations sont cool par contre on garde » (27/12), dit en bloc, pas sur celle-ci |
| `gestes/entrer.gif` | « les animations sont cool par contre on garde » (27/12), dit en bloc, pas sur celle-ci |
| `gestes/mariage.gif` | « les animations sont cool par contre on garde » (27/12), dit en bloc, pas sur celle-ci |
| `gestes/monter.gif` | « les animations sont cool par contre on garde » (27/12), dit en bloc, pas sur celle-ci |
| `gestes/poule-rendue.gif` | « les animations sont cool par contre on garde » (27/12), dit en bloc, pas sur celle-ci |
| `gestes/raid.gif` | « les animations sont cool par contre on garde » (27/12), dit en bloc, pas sur celle-ci |
| `gestes/veillee.gif` | « les animations sont cool par contre on garde » (27/12), dit en bloc, pas sur celle-ci |
| `gestes/voleur.gif` | « les animations sont cool par contre on garde » (27/12), dit en bloc, pas sur celle-ci |
| `ile/ile-vit-bois.gif` | animée sur l'ancienne carte ; « les animations sont cool par contre on garde » (27/12), dit en bloc |
| `ile/ile-vit-carriere.gif` | animée sur l'ancienne carte ; « les animations sont cool par contre on garde » (27/12), dit en bloc |
| `ile/ile-vit-champs.gif` | animée sur l'ancienne carte ; « les animations sont cool par contre on garde » (27/12), dit en bloc |
| `ile/ile-vit-herbes.gif` | animée sur l'ancienne carte ; « les animations sont cool par contre on garde » (27/12), dit en bloc |
| `ile/ile-vit-lac.gif` | animée sur l'ancienne carte ; « les animations sont cool par contre on garde » (27/12), dit en bloc |
| `ile/ile-vit-montagnes.gif` | animée sur l'ancienne carte ; « les animations sont cool par contre on garde » (27/12), dit en bloc |
| `ile/ile-vit-moutons.gif` | animée sur l'ancienne carte ; « les animations sont cool par contre on garde » (27/12), dit en bloc |
| `ile/ile-vit-nuit-montagnes.gif` | animée sur l'ancienne carte ; « les animations sont cool par contre on garde » (27/12), dit en bloc |
| `ile/ile-vit-nuit.gif` | animée sur l'ancienne carte ; « les animations sont cool par contre on garde » (27/12), dit en bloc |
| `ile/ile-vit-plaines.gif` | animée sur l'ancienne carte ; « les animations sont cool par contre on garde » (27/12), dit en bloc |
| `ile/ile-vit-port.gif` | animée sur l'ancienne carte ; « les animations sont cool par contre on garde » (27/12), dit en bloc |
| `ile/paysage-foret.png` | pas de phrase |
| `ile/paysage-montagnes.png` | pas de phrase |
| `ile/paysage-plaines.png` | pas de phrase |
| `ile/paysage-port.png` | pas de phrase |
| `kit/cachot-montagnes-1-tour.png` | à juger |
| `kit/cachot-montagnes-2-porte.png` | à juger |
| `kit/cachot-montagnes-3-pont-du-bas.png` | à juger |
| `kit/cachot-montagnes-4-milieu.png` | à juger |
| `kit/cachot-montagnes-5-haute-tour.png` | à juger |
| `kit/cachot-montagnes-ensemble.png` | à juger |
| `kit/cachot-montagnes-ville.png` | à juger |
| `kit/denrees.png` | deux points corrigés (28/12), jamais revu |
| `kit/esquisse-camp-lac-a.png` | trois idées, à choisir |
| `kit/esquisse-camp-lac-b.png` | trois idées, à choisir |
| `kit/esquisse-camp-lac-c.png` | trois idées, à choisir |
| `kit/esquisse-flottant-pecheurs.png` | pas de phrase |
| `kit/esquisse-port-tresor-phare.png` | « pourquoi pas » (2/1) |
| `kit/esquisse-tresor-grotte.png` | pas eu de réponse (30/12) |
| `kit/esquisse-tresor-pont-ville.png` | « on la garde en tête mais c'est pas une idée de dingue » (30/12) |
| `kit/esquisse-tresor-pont.png` | « on la garde en tête mais c'est pas une idée de dingue » (30/12) |
| `kit/fontaines-jets.png` | mis de côté à sa demande pour les animations (28/12) |
| `kit/fontaines.png` | le renard est validé ; les autres retouchées, jamais revues seules |
| `kit/ile-porte-guilde-nord.png` | pas de phrase |
| `kit/ile-quai-port.png` | retouché après ses remarques (28/12), pas de « ça va » |
| `kit/ile-taverne-chene.png` | à juger, jamais revu (29/12) |
| `kit/marche-plaines-palier1.png` | un détail corrigé (28/12), pas de « ça va » après |
| `kit/marche-plaines-palier2.png` | un détail corrigé (28/12), pas de « ça va » après |
| `kit/marche-port-palier1.png` | un détail corrigé (28/12), pas de « ça va » après |
| `kit/marche-port-palier2.png` | un détail corrigé (28/12), pas de « ça va » après |
| `kit/marche-port.png` | un détail corrigé (28/12), pas de « ça va » après |
| `kit/port-v4-cachot.png` | à juger |
| `kit/port-v4-dortoir.png` | à juger |
| `kit/port-v4-herboristerie.png` | à juger |
| `kit/port-v5-palais.png` | à juger |
| `kit/port-v5-plan.png` | à juger |
| `kit/port-v5-taverne.png` | à juger |
| `nature/rochers.png` | il aime les rochers de la carrière (26/12), sans avoir trié la planche |
| `nature/sols.png` | vu, pas de phrase |
| `pieces/foret-noire.png` | « plutôt jolie si on enlève les aberrations » (27/12), à revoir ensuite |
| `plan/interieurs-plaines.png` | à juger, jamais revu (29/12) |
| `poule-d-or/bande-annonce.gif` | demandé par lui « pour le plaisir » (29/12) |
| `poule-d-or/feu.gif` | demandé par lui « pour le plaisir » (29/12) |
| `poule-d-or/promenade.gif` | demandé par lui « pour le plaisir » (29/12) |
| `poule-d-or/sac.png` | à juger, pas de phrase |

## Validé

| image | ce qu'il en a dit |
|---|---|
| `batiments/cachot-plaines-1.png` | « Cachot validé, dortoir » (30/12) |
| `batiments/cachot-plaines-2.png` | « Cachot validé, dortoir » (30/12) |
| `batiments/cachot-plaines-3.png` | « Cachot validé, dortoir » (30/12) |
| `batiments/chateau-montagnes.png` | « le château est cool, on valide dès que tu fais la correction des tours » (30/12) |
| `batiments/dortoir-plaines-1.png` | palier 3 « ça va » (29/12) ; paliers 1 et 2 « Dortoir validé, château » (30/12) |
| `batiments/dortoir-plaines-2.png` | palier 3 « ça va » (29/12) ; paliers 1 et 2 « Dortoir validé, château » (30/12) |
| `batiments/dortoir-plaines-3.png` | palier 3 « ça va » (29/12) ; paliers 1 et 2 « Dortoir validé, château » (30/12) |
| `batiments/meunier.gif` | validé par lui (27/12) |
| `batiments/meunier.png` | validé par lui (27/12) |
| `batiments/outilleur.gif` | validé par lui (27/12) |
| `batiments/outilleur.png` | validé par lui (27/12) |
| `batiments/repaire-foret.png` | « ça va » (28/12) |
| `batiments/tresor-plaines-1.png` | « Trésor validé, cachot » (29/12) ; paliers 1 et 2 « tu peux valider après » (30/12) |
| `batiments/tresor-plaines-2.png` | « Trésor validé, cachot » (29/12) ; paliers 1 et 2 « tu peux valider après » (30/12) |
| `batiments/tresor-plaines-3.png` | « Trésor validé, cachot » (29/12) ; paliers 1 et 2 « tu peux valider après » (30/12) |
| `ecrans/outil.png` | la tête unique, choisie par lui (27/12) |
| `gens/bandes-marche.gif` | « super » (26/12) |
| `gens/bandes.png` | « super » (26/12) |
| `gens/combattants-marche.gif` | validés (26/12, feuille de route) |
| `gens/combattants.png` | validés (26/12, feuille de route) |
| `gens/equipement-2-marche.gif` | protections « complètement validées » (26/12) |
| `gens/equipement-2.png` | protections « complètement validées » (26/12) |
| `gens/lambda-final.png` | le corps de base, choisi (25/12, feuille de route) |
| `gens/peinture-tempe.png` | « la peinture » validée (26/12) ; depuis, pas de bleu : « ça fait comme des pleurs » (28/12) |
| `gens/sacs-marche.gif` | sac et coffre validés (26/12) |
| `gens/tenues-1-marche.gif` | les vêtements validés (26/12, feuille de route) |
| `gens/tenues-1-rotations.png` | les vêtements validés (26/12, feuille de route) |
| `gens/tenues-2-marche.gif` | les vêtements validés (26/12, feuille de route) |
| `gens/tenues-2-rotations.png` | les vêtements validés (26/12, feuille de route) |
| `gens/tenues-3-marche.gif` | les vêtements validés (26/12, feuille de route) |
| `gens/tenues-3-rotations.png` | les vêtements validés (26/12, feuille de route) |
| `gens/tenues-4-marche.gif` | les vêtements validés (26/12, feuille de route) |
| `gens/tenues-4-rotations.png` | les vêtements validés (26/12, feuille de route) |
| `gens/tetes/1-hommes.png` | « tout est bien sur la planche », têtes validées (26/12) |
| `gens/tetes/2-hommes.png` | « tout est bien sur la planche », têtes validées (26/12) |
| `gens/tetes/3-femmes.png` | « tout est bien sur la planche », têtes validées (26/12) |
| `gens/tetes/4-femmes.png` | « tout est bien sur la planche », têtes validées (26/12) |
| `gens/tetes/5-barbes.png` | « tout est bien sur la planche », têtes validées (26/12) |
| `gens/tetes/6-accessoires.png` | « tout est bien sur la planche », têtes validées (26/12) |
| `gens/tetes/7-accessoires.png` | « tout est bien sur la planche », têtes validées (26/12) |
| `gestes/berger.gif` | « vraiment cool » (27/12) |
| `gestes/berger.png` | « vraiment cool » (27/12) |
| `gestes/chute-lente.gif` | « excellente » (26/12) |
| `gestes/chute.gif` | « excellente » (26/12) |
| `gestes/coup-de-hache.gif` | « je valide, c'est très très propre » (26/12) |
| `gestes/coup-de-pioche-lent.gif` | « l'animation est bonne » (26/12) |
| `gestes/coup-de-pioche.gif` | « l'animation est bonne » (26/12) |
| `gestes/cueillette.gif` | validé (27/12) |
| `gestes/cueillette.png` | validé (27/12) |
| `gestes/fer-du-marais.gif` | « je valide complètement l'animation » (26/12) |
| `gestes/fer-du-marais.png` | « je valide complètement l'animation » (26/12) |
| `gestes/lin.gif` | validé (27/12) |
| `gestes/lin.png` | validé (27/12) |
| `gestes/moisson.gif` | validé (27/12) |
| `gestes/moisson.png` | validé (27/12) |
| `gestes/outils-marche-lente.gif` | il valide la marche (feuille de route) |
| `gestes/outils-marche.gif` | il valide la marche (feuille de route) |
| `gestes/peche.gif` | validé (27/12) |
| `gestes/peche.png` | validé (27/12) |
| `gestes/vieil-outil.gif` | dessin validé (27/12) |
| `gestes/vieil-outil.png` | dessin validé (27/12) |
| `kit/escaliers.png` | petites marches, taillé dans la roche, avec palier (27/12) |
| `kit/esquisse-camp-foret-h.png` | « Ce camp est validé, on passe au suivant » (2/1) |
| `kit/etals-camps.png` | « les étales sont niquel » (28/12) |
| `kit/etals-guilde.png` | les comptoirs de la guilde « ça va » (28/12) |
| `kit/etals-trois-quarts.png` | « les étales sont niquel » (28/12) |
| `kit/etals.png` | « les étales sont niquel » (28/12) |
| `kit/falaise.png` | « ça va » (27/12) |
| `kit/fenetres.png` | « oui super » (28/12) |
| `kit/ile-antre.png` | « ça va » (28/12) |
| `kit/ile-carriere.png` | « ça va » à une revue de l'île (28/12) |
| `kit/ile-cascade-village.png` | « ça va » à une revue de l'île (28/12) |
| `kit/ile-champs.png` | « ça va » à une revue de l'île (28/12) |
| `kit/ile-chateau-montagnes.png` | château validé (30/12) |
| `kit/ile-chene-geant.png` | « ça va » à une revue de l'île (28/12) |
| `kit/ile-cote-plage.png` | « ça va » à une revue de l'île (28/12) |
| `kit/ile-falaise-guilde.png` | « ça va » à une revue de l'île (28/12) |
| `kit/ile-marecage.png` | « ça va » à une revue de l'île (28/12) |
| `kit/ile-moulins.png` | « ça va » à une revue de l'île (28/12) |
| `kit/ile-phare-sud.png` | « ça va » à une revue de l'île (28/12) |
| `kit/ile-phare.png` | « ça va » à une revue de l'île (28/12) |
| `kit/ile-place-forte.png` | château et terrain validés (30/12) |
| `kit/ile-porte-eau-montagnes.png` | « ça va » à une revue de l'île (28/12) |
| `kit/ile-porte-guilde-est.png` | « ça va » à une revue de l'île (28/12) |
| `kit/ile-porte-montagnes-est.png` | « ça va » à une revue de l'île (28/12) |
| `kit/ile-porte-montagnes-ouest.png` | « ça va » à une revue de l'île (28/12) |
| `kit/ile-porte-plaines.png` | « ça va » à une revue de l'île (28/12) |
| `kit/ile-porte-port.png` | « ça va » à une revue de l'île (28/12) |
| `kit/ile-riviere-guilde.png` | « ça va » à une revue de l'île (28/12) |
| `kit/ile-tresor-corps-1.png` | la cathédrale, trois paliers, « ça va » partout (1/1) |
| `kit/ile-tresor-corps-2.png` | la cathédrale, trois paliers, « ça va » partout (1/1) |
| `kit/ile-tresor-corps.png` | la cathédrale, trois paliers, « ça va » partout (1/1) |
| `kit/ile-tresor-sol-1.png` | la cathédrale, trois paliers, « ça va » partout (1/1) |
| `kit/ile-tresor-sol-2.png` | la cathédrale, trois paliers, « ça va » partout (1/1) |
| `kit/ile-tresor-sol.png` | la cathédrale, trois paliers, « ça va » partout (1/1) |
| `kit/ile-village-plaines.png` | « ça va » à une revue de l'île (28/12) |
| `kit/marche-guilde-palier1.png` | la place des marchands aux trois paliers « ça va » (28/12) |
| `kit/marche-guilde-palier2.png` | la place des marchands aux trois paliers « ça va » (28/12) |
| `kit/marche-guilde.png` | « la place c'est valid » (28/12) |
| `kit/marche-montagnes-palier1.png` | « ça va », aux trois paliers (28/12) |
| `kit/marche-montagnes-palier2.png` | « ça va », aux trois paliers (28/12) |
| `kit/marche-montagnes-pres.png` | « ça va », aux trois paliers (28/12) |
| `kit/marche-montagnes.png` | « ça va », aux trois paliers (28/12) |
| `kit/marche-plaines.png` | « c'est vraiment pas mal, passe à la suite » (28/12) |
| `kit/marques-bandes.png` | « A, B, A », puis le gourdin à sa demande (28/12) |
| `kit/matieres/pierre-route.png` | matières lues par les dessins validés |
| `kit/matieres/rochers.png` | matières lues par les dessins validés |
| `kit/matieres/terre.png` | matières lues par les dessins validés |
| `kit/murailles.png` | les quatre murailles « ça va » (28/12) |
| `kit/places-pieces.png` | les puits, les lampadaires, l'ourse, la barque « ça va » (28/12) |
| `kit/toits-plaines.png` | « génial » (28/12) |
| `kit/tresors.png` | « niquel » (28/12), puis validés |
| `kit/ville-montagnes-cathedrale.png` | la ville avec la cathédrale « ça va » (30/12) |
| `nature/arbres-1.png` | les 50 arbres validés (26 et 27/12) |
| `nature/arbres-2.png` | les 50 arbres validés (26 et 27/12) |
| `nature/arbres-3.png` | les 50 arbres validés (26 et 27/12) |
| `nature/arbres-4.png` | les 50 arbres validés (26 et 27/12) |
| `nature/arbres-5.png` | les 50 arbres validés (26 et 27/12) |
| `nature/arbres-chenes.png` | les 50 arbres validés (26 et 27/12) |
| `nature/arbres-zones.png` | les 50 arbres validés (26 et 27/12) |
| `nature/rochers-morceaux.png` | « les veines blanches c'est vraiment cool » (26/12) |
| `pieces/lac-pontons.png` | les barques du lac « ça va » (27/12) |
| `pieces/montagne.png` | « ça va » (27/12) |
| `pieces/pont-du-port.png` | « ça va » (27/12) |
| `pieces/port-barques.png` | les barques du port « ça va » (27/12) |
| `pieces/routes.png` | « ça va » (27/12) |
| `plan/bois.png` | le plan « ça va » (28/12) |
| `plan/cachettes.png` | le plan « ça va » (28/12) |
| `plan/camps.png` | le plan « ça va » (28/12) |
| `plan/comptoir.png` | le plan « ça va » (28/12) |
| `plan/embuscades.png` | le plan « ça va » (28/12) |
| `plan/foret.png` | le plan « ça va » (28/12) |
| `plan/ile.png` | le plan « ça va » (28/12) |
| `plan/montagnes.png` | le plan « ça va » (28/12) |
| `plan/plaines.png` | le plan « ça va » (28/12) |
| `plan/port.png` | le plan « ça va » (28/12) |
| `poule-d-or/paonne-petit.gif` | « je vais prend celle de paon » (29/12) |
| `poule-d-or/paonne.gif` | « je vais prend celle de paon » (29/12) |

## La réserve, pièce par pièce

La preuve des pièces validées est donnée par famille : je n'ai pas retrouvé une phrase pour chacune.

| planche | validées | la preuve | pas validées (numéro sur la planche) |
|---|---|---|---|
| `portes` | 21 sur 26 | les fenêtres « oui super » (28/12), les portes de la muraille « ça va » (27/12) | 1 la porte de bois (vu, pas validé), 2 la porte de bois et de pierre (vu, pas validé), 4 la porte double (vu, pas validé), 25 la porte du bateau (vu, pas validé), 26 la cheminée de pierre (vu, pas validé) |
| `muraille` | 14 sur 14 | « ça va » (27/12), les quatre couleurs « ça va » (28/12) | aucune |
| `escaliers` | 11 sur 12 | « j'aime bien petite marche, taillé dans la roche et celui avec un palier » (27/12) | 12 l'escalier d'intérieur (vu, pas validé) |
| `roche` | 1 sur 12 | la roche 2, choisie (27/12) | 2 le rocher 1A (vu, pas validé), 3 le rocher 1C (vu, pas validé), 4 le rocher 1E (vu, pas validé), 5 le rocher 2A (vu, pas validé), 6 le rocher 2C (vu, pas validé), 7 le rocher 2E (vu, pas validé), 8 le rocher 3A (vu, pas validé), 9 le rocher 3C (vu, pas validé), 10 le rocher 4A (vu, pas validé), 11 le rocher 4C (vu, pas validé), 12 le rocher 4E (vu, pas validé) |
| `arbres` | 44 sur 44 | le tri des arbres (26/12) | aucune |
| `sols` | 5 sur 16 | les trois routes « ça va » (27/12), la borne « très réussie » (27/12) | 1 herbe (vu, pas validé), 2 prairie (vu, pas validé), 3 bois (vu, pas validé), 4 noire (vu, pas validé), 5 marais (vu, pas validé), 6 alpage (vu, pas validé), 7 mont (vu, pas validé), 8 champ (vu, pas validé), 9 chemin (vu, pas validé), 10 sable (vu, pas validé), 11 poussiere (vu, pas validé) |
| `eau` | 15 sur 16 | barques et pont du port « ça va » (27/12), écueils « super » (28/12), pont suspendu « un très joli asset » (2/1) | 9 le voilier (lui va, en veut plus) |
| `dehors` | 70 sur 85 | revues du 28/12 : cour de travail, poteaux « niquel », étals « niquel », tombe « la D », trésors « niquel », puits « ça va » | 10 les blocs taillés (textures à revoir), 16 le brasero (vu, pas validé), 17 l'abri (son toit : validé) (vu, pas validé), 23 la couchette (vu, pas validé), 49 la fontaine au vison (vu, pas validé), 50 la fontaine à l'ours (vu, pas validé), 51 la fontaine à la balance (vu, pas validé), 53 le sapin en bac (vu, pas validé), 54 le pin en bac (vu, pas validé), 60 des marchandises : le bois (vu, pas validé), 70 des marchandises : la ferraille (vu, pas validé), 72 l'arbre d'une place au premier niveau (vu, pas validé), 77 le mât et sa bannière (vu, pas validé), 78 les caisses (vu, pas validé), 85 le lampadaire, dans l'autre sens (vu, pas validé) |
| `place-forte` | 30 sur 30 | validée bâtiment par bâtiment (29 et 30/12) | aucune |
| `ville-montagnes` | 4 sur 4 | château (30/12), cathédrale (1/1) | aucune |
| `batiments` | 5 sur 19 | les quatre toits « super beaux » (28/12), le phare « très très bien » (28/12) | 1 la maison des plaines, stade 1 (vu, pas validé), 2 la maison des plaines, stade 2 (vu, pas validé), 3 la maison des plaines, stade 3 (vu, pas validé), 4 la maison du port, stade 1 (vu, pas validé), 5 la maison du port, stade 2 (vu, pas validé), 6 la maison du port, stade 3 (vu, pas validé), 7 la maison des montagnes, stade 1 (vu, pas validé), 8 la maison des montagnes, stade 2 (vu, pas validé), 9 la maison des montagnes, stade 3 (vu, pas validé), 14 la taverne (lui va, en veut plus), 15 l'outilleur (lui va, en veut plus), 16 le moulin (lui va, en veut plus), 17 la grange (vu, pas validé), 18 la cabane (vu, pas validé) |
| `meubles` | 19 sur 29 | l'atelier et le moulin validés (27/12), « les lits sont jolis » (28/12), l'alambic « ça va » (28/12) | 5 l'enclume (lui va, en veut plus), 18 la table (vu, pas validé), 19 le banc (vu, pas validé), 21 le métier à tisser (vu, pas validé), 22 le rouet (vu, pas validé), 23 la cheminée (vu, pas validé), 24 le foudre (vu, pas validé), 25 le vaisselier (vu, pas validé), 26 le poêle (vu, pas validé), 29 l'étagère (vu, pas validé) |
| `emblemes` | 4 sur 4 | le renard ; l'ours « A pour les montagnes » ; l'abeille en attendant le vote (28/12) | aucune |
| `poule` | 4 sur 4 | « je vais prend celle de paon » (29/12) | aucune |
| `gens` | 15 sur 15 | têtes, tenues, protections validées (26/12) ; le mouton « vraiment cool » (27/12) | aucune |

## Les programmes de dessin

175 programmes dans `scripts/dessin/`, 118 servent à une pièce validée de la réserve (calculé d'après qui appelle qui). Les 57 autres ne sont pas forcément refusés (outils, gestes, chantiers ouverts) : à regarder un par un avant de déplacer quoi que ce soit.

`atelier`, `bande_annonce`, `batailles`, `cachot_decor`, `cachot_montagnes`, `cachot_places`, `cachot_tours`, `camp_lac`, `carnet`, `carrier`, `caserne`, `cathedrale`, `cathedrale_paliers`, `chantier`, `communes`, `controle`, `doubles`, `ecran`, `emblemes`, `esplanade`, `essai_kit`, `flottants`, `galion`, `guilde`, `herboristerie`, `ile_tresor`, `interieurs`, `loupe`, `maison`, `moments`, `moulin`, `murailles`, `navires_port`, `page_revue`, `panneaux`, `partie`, `passages`, `port_cachot`, `port_directions`, `port_dortoir`, `port_galion`, `port_herbo`, `port_idees`, `port_pieces`, `port_plan`, `port_taverne`, `porte_cote`, `repaire`, `scene_garde`, `slop`, `tissage`, `titre`, `tresor_pont`, `verif_tenues`, `vieil_outil`, `vivre`, `vues`

## Première revue : « on garde ou on jette ? » (2/1/2027, en attente de ses réponses)

La page : https://claude.ai/artifact/5fLxWjSmbx3ZwfgFDAPvNR (ses réponses : collection `avis`). Un point posé = il n'en veut plus ; une planche « ça va », ou un dessin qu'il n'a pas touché une fois la planche jugée = validé. Les numéros, et leur cadre en pixels sur la planche (gauche, haut, droite, bas) :

| n° | planche | la pièce | cadre |
|---|---|---|---|
| 1 | maisons | la maison des plaines, stade 1 | 129, 24, 441, 534 |
| 2 | maisons | la maison des plaines, stade 2 | 477, 24, 837, 534 |
| 3 | maisons | la maison des plaines, stade 3 | 873, 24, 1281, 534 |
| 4 | maisons | la maison du port, stade 1 | 126, 534, 438, 1044 |
| 5 | maisons | la maison du port, stade 2 | 474, 534, 834, 1044 |
| 6 | maisons | la maison du port, stade 3 | 870, 534, 1284, 1044 |
| 7 | maisons | la maison des montagnes, stade 1 | 168, 1044, 669, 1581 |
| 8 | maisons | la maison des montagnes, stade 2 | 705, 1050, 1242, 1581 |
| 9 | maisons | la maison des montagnes, stade 3 | 57, 1710, 642, 2226 |
| 10 | maisons | la taverne | 678, 1581, 1353, 2226 |
| 11 | maisons | l'outilleur | 159, 2247, 675, 2829 |
| 12 | maisons | le moulin | 711, 2226, 1248, 2829 |
| 13 | maisons | la grange | 357, 2829, 702, 3432 |
| 14 | maisons | la cabane | 738, 3054, 1053, 3432 |
| 15 | dehors | les blocs taillés | 255, 252, 435, 483 |
| 16 | dehors | le brasero | 471, 264, 579, 483 |
| 17 | dehors | l'abri (son toit : validé) | 615, 174, 813, 483 |
| 18 | dehors | la couchette | 849, 252, 951, 483 |
| 19 | dehors | la fontaine au vison | 987, 24, 1422, 483 |
| 20 | dehors | la fontaine à l'ours | 132, 543, 555, 1116 |
| 21 | dehors | la fontaine à la balance | 591, 483, 1086, 1116 |
| 22 | dehors | le sapin en bac | 1122, 684, 1308, 1116 |
| 23 | dehors | le pin en bac | 1344, 681, 1548, 1116 |
| 24 | dehors | des marchandises : le bois | 129, 1212, 459, 1518 |
| 25 | dehors | des marchandises : la ferraille | 495, 1302, 708, 1518 |
| 26 | dehors | l'arbre d'une place au premier niveau | 744, 1125, 984, 1518 |
| 27 | dehors | le mât et sa bannière | 1020, 1116, 1122, 1518 |
| 28 | dehors | les caisses | 1158, 1299, 1383, 1518 |
| 29 | dehors | le lampadaire, dans l'autre sens | 1419, 1227, 1551, 1518 |
| 30 | dehors | le voilier | 489, 1518, 1191, 2178 |
| 31 | dedans | l'enclume | 78, 87, 180, 258 |
| 32 | dedans | la table | 216, 78, 402, 258 |
| 33 | dedans | le banc | 438, 135, 564, 258 |
| 34 | dedans | le métier à tisser | 600, 24, 720, 258 |
| 35 | dedans | le rouet | 756, 27, 912, 258 |
| 36 | dedans | la cheminée | 51, 303, 267, 675 |
| 37 | dedans | le foudre | 303, 426, 405, 675 |
| 38 | dedans | le vaisselier | 441, 384, 591, 675 |
| 39 | dedans | le poêle | 627, 258, 789, 675 |
| 40 | dedans | l'étagère | 825, 531, 939, 675 |
| 41 | dedans | la porte de bois | 30, 801, 147, 1026 |
| 42 | dedans | la porte de bois et de pierre | 183, 795, 309, 1026 |
| 43 | dedans | la porte double | 345, 795, 507, 1026 |
| 44 | dedans | la porte du bateau | 543, 816, 651, 1026 |
| 45 | dedans | la cheminée de pierre | 687, 792, 789, 1026 |
| 46 | dedans | l'escalier d'intérieur | 825, 675, 957, 1026 |
| 47 | nature | le rocher 1A | 36, 57, 348, 417 |
| 48 | nature | le rocher 1C | 384, 24, 726, 417 |
| 49 | nature | le rocher 1E | 762, 48, 1095, 417 |
| 50 | nature | le rocher 2A | 1131, 69, 1404, 417 |
| 51 | nature | le rocher 2C | 45, 495, 228, 885 |
| 52 | nature | le rocher 2E | 264, 609, 549, 885 |
| 53 | nature | le rocher 3A | 585, 618, 816, 885 |
| 54 | nature | le rocher 3C | 852, 579, 1074, 885 |
| 55 | nature | le rocher 4A | 1110, 417, 1392, 885 |
| 56 | nature | le rocher 4C | 102, 960, 258, 1314 |
| 57 | nature | le rocher 4E | 294, 885, 603, 1314 |
| 58 | nature | herbe | 639, 966, 969, 1314 |
| 59 | nature | prairie | 1005, 966, 1335, 1314 |
| 60 | nature | bois | 189, 1314, 519, 1662 |
| 61 | nature | noire | 555, 1314, 885, 1662 |
| 62 | nature | marais | 921, 1314, 1251, 1662 |
| 63 | nature | alpage | 189, 1662, 519, 2010 |
| 64 | nature | mont | 555, 1662, 885, 2010 |
| 65 | nature | champ | 921, 1662, 1251, 2010 |
| 66 | nature | chemin | 189, 2010, 519, 2358 |
| 67 | nature | sable | 555, 2010, 885, 2358 |
| 68 | nature | poussiere | 921, 2010, 1251, 2358 |
