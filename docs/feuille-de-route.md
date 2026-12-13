# La feuille de route (ce qui reste à faire)

> Ce qui est fait se lit dans `docs/jeu/` (le jeu tel qu'il est) ; l'histoire, dans `docs/journal.md` et `docs/archive/` (l'ancienne feuille de route, du MVP à la V1).

## Où on en est
- **Branche `v0.3`**, en ligne : https://guillaumecharvolin.github.io/GrandTheftPoule/v0.3/ (après un push, relancer la mise en ligne depuis `v0.2` : `gh workflow run pages.yml --ref v0.2`).
- **La V1 est construite** (l'île, les habitants, l'économie, les familles et les places, les gens, le pouvoir et le commerce, la loi et l'ombre, la poule et la cour).
- **La V2 est en cours** (décidé : les fonctionnalités d'abord, l'équilibrage plus tard). Fait : la sauvegarde, le combat entre PNJ, la guerre (raids, prisonniers, usure, paix), le joueur roi ou capitaine, l'armurerie, les tombes et les coffres, la poule vendue à pied, les rôles du joueur, les chantiers sans constructeur.

## Le tronc commun (déc. 2026) : fait
Les six étapes de `docs/audit-complet.md` (une fiche, un cerveau, des actions communes, l'agenda, les lieux et capacités tirés des données, le ménage) ; les nouveautés se construisent dessus (`docs/jeu/noyau.md` §1). **Prochaine nouveauté décidée** : tous les marchands choisissent où poser leur étal ; puis la guilde.

## Les lots décidés (après la grosse session de test : `docs/retours-v2.md`)
1. ✅ **Lot 0** : les documents courts (`docs/jeu/`), les scénarios dans le jeu.
2. ✅ **L'éditeur de carte** (…/v0.3/editeur.html ; l'utilisateur reprend les cartes) (pour que l'utilisateur reprenne les chemins, les maisons, les ponts, les torches) : une page à part, avec les éléments du jeu ; il exporte les cartes de `docs/donnees/cartes/`.
3. ✅ **Les bugs** (`retours-v2.md` A) : la sauvegarde qui ne se recharge pas, le message du prologue dans les scénarios, la nuit (le carré noir, le point de vue), les courses qui tournent en rond (le meunier, les PNJ bloqués chez le marchand), les achats à un étal sans personne, **le roi au-dessus des lois**, le panneau dans la forge, les bandits tous au même point, le raid contre la forêt noire.
4. ✅ **Le confort** (sauf le carnet, à revoir ensemble) : écran de chargement, pause, barres (PV, faim), « équipé », E vise ce qu'on regarde, les menus au clavier, la carte M pour tous, les enseignes et leurs heures, la commande qui dit quand la prendre, le carnet refait.
5. ✅ **La graine** (à la place du prologue) ; **l'audit des journées** de tout le monde (commencé : les boutiques tenues jusqu'à 20 h).
6. **Les chemins** : ✅ sentier ×1,2, chemin ×1,4, route ×1,6, les PNJ les préfèrent (déc. 2026) ; reste **les torches** (posées à l'éditeur, pas encore éclairées) et les embuscades qui arrivent.
7. ✅ **La loi** : se rendre au contact d'un garde ; arrêté, on perd tout ; les maisons fermées, le coffre qu'on crochète ; l'escorte des prisonniers ; riposter selon ses traits ; l'armurerie privée.
8. ✅ **Le temps du joueur** : travailler / récolter en accéléré (un mini-jeu plus tard) ; la fatigue (payer son lit) ; la bière.
9. **Les rôles lisibles** (fait : les repères du rôle dans le coin, le rassemblement des raids ; reste : les étapes des ambitions, **l'utilité des nobles**, à concevoir ensemble).
10. **L'ennui en route** : rencontres, voyageurs, bêtes en forêt (les gardes les repoussent, les épées s'usent). **Les monstres** (décidé avec l'utilisateur) : ils sortent des antres déjà posés sur la carte (les deux flancs de la montagne, le pied du petit massif) et attaquent les habitants ; la tour de guet de l'alpage les voit venir.
12. **Les objets « à venir »** (posés à l'éditeur, décidé) : grand arbre, belvédère, clocher, phare (points de vue ; le phare éclaire), souche, affleurement, filon, ponton (récolter à la main), grange, abri, paillasse (dormir mieux que par terre), butin enterré et épave (des zones de butin, à qui les trouve), lanterne, brasero (la lumière) ; le puits = la place du marché. ✅ Fait : les herbes au sud, les emplacements pour les graphismes (3/4), les naufragés près des trois royaumes (plages d'échouage). Reste : la caserne-bateau du port, l'antre « énervé » à l'est du port (brainstorm).
11. **Les cartes reprises par l'utilisateur** : la montagne est faite (déc. 2026) ; les autres régions suivront à l'éditeur. *Conséquences notées, à reprendre plus tard (décidé)* : la ville des montagnes, sans route au sud, est plus isolée et perd des habitants dans la simulation (33 au jour 100 au lieu de 47 ; test de garde assoupli à 70 %) ; le plus court de la guilde à la ville passe par le bois et le camp des bandits (l'utilisateur s'en occupera : les sentiers seront plus lents que les routes, les marchands garderont la route).

## Les prochaines étapes (décidées avec les feuilles de questions, déc. 2026 ; le détail : `docs/journal.md`)
1. ✅ **Les routes vivantes** : les marchands libres (prix, aller-retour, rentrer le soir) ; l'escorte payée par un marchand ; le chef de bande qui choisit où s'embusquer.
2. ✅ **Les monstres, en petit** : apparaître aux antres, attaquer ceux qui travaillent dehors, prévenir un garde, le combat ; les nobles et le roi armés.
3. ✅ **Voir et éclairer** : les hauteurs qui allongent la vue des PNJ, l'œil « un garde en hauteur te voit », les lumières qui s'allument seules, le phare.
4. ✅ **Les petits objets** : le butin (or enfoui au départ), les abris (dormir gratuit), les épaves (arrivée des habitants), le puits = la place du marché ; retirer les coins de ressource.
5. ✅ **La carte qui se découvre** (zones et sous-zones, l'information comme ressource, les panneaux revus).
6. **La guilde** : un impôt bien plus bas. **Le carnet** : sa mise à jour à part.

## Ensuite (la V2, dans l'ordre décidé)
| Bloc | Ce qu'il ajoute |
|---|---|
| **La guilde** (Ysengrin Bonmarché) | l'échelle (droit d'entrée, cotisation, exclusion), sa loi au comptoir, son coffre, le roi qui la taxe ou l'interdit |
| **Les ambitions complètes** | le défi du chef de bande, les échelles dans le carnet, la ligne de succession visible |
| **Les paliers partout** | vêtements et armures, bateaux à paliers, lieux de travail améliorés |
| **Les traits complets** | toute la liste, les maîtres qui enseignent, les traits d'histoire |
| **Les options du joueur** | sa mort, son âge, ses traits de départ |
| **Les graphismes** | les vrais dessins (maisons selon le palier, toits des royaumes, métiers, roi et capitaine reconnaissables) |

## Plus tard : l'économie (décidé : après les fonctionnalités)
Connu : **le budget d'un chantier sous-estime son coût** (prix du jour de l'ouverture ; mesuré déc. 2026 : un chantier des plaines vide sa caisse avec 23 h de travail à faire) ; **les chantiers des montagnes attendent le bois** des commandes et des marchands (décidé : pas de bois dans les montagnes) ; la paie dépasse l'impôt ; qui tient la poule entasse l'or ; sur 400 jours, l'île se vide (138 → 64) et dérive vers les plaines ; tout le monde finit ami ; les guerres viennent tous les ~80 jours (visé : 20 à 30) ; un chantier à court d'argent s'arrête.

## Questions ouvertes (à l'utilisateur)
- **Les nobles** : quelle vraie utilité ?
- **Le vol** : comment le rendre plus dur, sans échec au hasard ?
- **La guilde** : que gagne un joueur marchand à y entrer (à part un impôt plus bas) ? *Proposition : les commandes entre royaumes.*
