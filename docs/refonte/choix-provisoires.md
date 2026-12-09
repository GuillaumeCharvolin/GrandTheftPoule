# Les choix provisoires de la V1, en une page

> Les simplifications que Claude a faites en construisant la v0.4 à la V1. Elles sont notées une à une dans `feuille-de-route.md` §8, mais dispersées. Ici, elles sont toutes rassemblées, pour que l'utilisateur décide : **garder**, **retirer** (faire la vraie règle), ou **V2**.

## Pourquoi tant de choses sont simplifiées (la question de l'utilisateur)
Trois causes, de la plus excusable à la moins :
1. **Voulu et validé** : la guerre, la guilde, les maîtres, les vêtements et armures, les bateaux à paliers sont en V2 (`feuille-de-route.md` §3). L'intérêt de la poule (convoitise, raids) en dépend.
2. **Des choix de Claude pour faire tenir la simulation.** À chaque étape, le test de 1 000 jours devait tenir (la population, l'or). Quand ça cassait, Claude a ajouté une béquille (le trésor paie, le marché est renfloué, la nourriture est importée, les récoltes sont gonflées) au lieu de revoir la règle. **On a optimisé « ça tient » au lieu de « ça a l'air vrai »** (le pilier n° 1). C'est la cause principale de « l'économie n'a pas de sens ».
3. **Du contexte perdu** : les détails du MVP qui n'étaient pas écrits dans `systemes.md` (la vue, l'œil, le vol de dos…) : voir `inventaire-mvp.md`.

Et un rythme rapide (v0.6 → V1 d'une traite, « la règle la plus simple » à chaque fois) : tout est là, en surface.

> **État après le lot 1** (décisions de l'utilisateur) : A (les béquilles) **retirées**, et l'économie refaite (`seance-economie.md` §6, avec les règles nouvelles que Claude a choisies, à valider) ; B : la récolte sans place reste à trancher (Q5) ; C : **le comptoir et l'établi faits** ; D : **la vue du MVP reprise, le vol de dos fait** ; E : **la poule sur la carte du mode triche** ; la poule pendant le prologue, « on laisse comme ça » ; F : la vue du joueur décidée (un peu agrandie), les portes « plus tard ».

## A. Les béquilles de l'économie *(les plus importantes : voir `seance-economie.md`)*
| Choix provisoire | Ce qu'il cache | Proposition |
|---|---|---|
| Les récoltes gonflées (le fermier fait ~160 gerbes par jour avec un outil en bois) | l'île produit 3 à 4 fois ce qu'elle mange | **retirer** (des quantités crédibles) |
| Le trésor paie chaque matin les artisans, les taverniers, l'intendance et les journaliers adultes | leurs métiers ne les font pas vivre | **retirer** (seule la garde et la cour sont payées par le roi, décidé) |
| Le marché du royaume est renfloué par le trésor chaque matin | les ventes ne suffisent pas | **retiré** (lot 2) : chaque marchand a son étal, avec sa bourse (`seance-economie.md` §9) |
| Le marchand d'État importe de la nourriture quand son marché en manque | des famines | **retirer** (ce sont les marchands itinérants qui doivent le faire) |
| Les « chantiers du roi » détruisent chaque jour 20 % du bois, de la pierre, du fer, de la laine et du lin du marché | personne n'a vraiment besoin de ces matières | **retirer** (une vraie demande : chantiers, outils, chauffage ?) |
| Le trésor qui déborde est versé au marché ; un royaume riche paie jusqu'à ×4 | l'or de la poule s'entasse | **à revoir** avec la séance |
| On garde toujours une case libre dans son sac ; la nourriture de l'héritage va à l'héritier | des sacs pleins bloquaient tout | garder |
| Les bandits ne descendent jamais sous un plancher de faim (décidé) | — | garder |

## B. Le joueur
| Choix provisoire | Proposition |
|---|---|
| Il ne récolte sans place que le bois et les herbes (forêts) | **à décider** (`seance-economie.md`, Q5) |
| Il ne peut pas écrire sur l'ardoise (pourtant décidé, S8) | **faire** |
| Il prend une place sans concourir (premier arrivé) | garder pour la V1 |
| Roi ou capitaine, il n'a aucune décision à prendre (nommer, construire, pardonner) ; le roi est payé triple | **faire** (sinon « de naufragé à roi » s'arrête au trône) |
| Il n'a pas d'usure de la poule (il la garde tant qu'il veut) | garder |
| Il commence sans trait | garder (décidé) |
| Pas de coffre dans sa maison (décidé, S4) | **faire** (`inventaire-mvp.md` n° 7) |

## C. Les gens et les places
| Choix provisoire | Proposition |
|---|---|
| Plusieurs personnes tiennent le même comptoir (4 outilleurs, 3 meuniers par moulin) | **à décider** (`seance-economie.md`, Q6) |
| L'enfant adulte d'un noble prend une place de chevalier vacante (en plus de l'adoubement) | garder |
| La soirée de chacun est fixée (la même taverne chaque soir) | garder |
| La forme ne baisse qu'en dormant par terre ; pas d'état « malade » | **faire** (S6 : la faim fait baisser la forme) |
| Les traits du commerce et de la misère sont écrits mais certains agissent peu | à vérifier en jouant |

## D. La loi et les bandits
| Choix provisoire | Proposition |
|---|---|
| Le témoin voit dans un cercle, sans direction ; pas d'œil | **reprendre le MVP** (`inventaire-mvp.md`) |
| Voler une bourse est un choix du menu de discussion | **reprendre le MVP** (de dos, dans le monde) |
| Les rencontres entre PNJ (embuscades, arrestations) se règlent d'un coup en comparant les forces | garder pour la V1 (le joueur, lui, se bat vraiment) |
| Pas de guetteur : le chef décide l'embuscade tous les deux jours s'il n'y a pas de garde | à faire après la vue (le guetteur, c'est la vue) |
| Les embuscades sont rares (peu de gens passent au bon moment) | **réglage** |
| Le chef de bande ne va pas au marché (donc ne promène pas la poule) | **faire** (décidé, S18) |
| Pas de vol de boutique | plus tard |

## E. La poule
| Choix provisoire | Proposition |
|---|---|
| Elle vaut 40 jours de ponte ; le roi en offre au plus la moitié de son trésor ; on accepte à 80 % | garder (réglages) |
| Elle reste chez le roi pendant tout le prologue (15 jours) | **à décider** : un prologue plus long, un départ ailleurs, ou on accepte (sa vraie vie est en V2) |
| Le mode triche ne la montre pas sur la carte | **faire** |
| Elle pond 1 000 œufs par jour, soit ~100 à la minute (« un peu trop », l'utilisateur) | à revoir avec la séance d'économie |

## F. Le monde
| Choix provisoire | Proposition |
|---|---|
| Les ouvrages du roi (muraille, pont, route) n'ont pas d'effet visible | plus tard (graphismes) |
| Les portes ne ferment pas ; on entre partout | **reprendre le MVP** |
| La vue du joueur : un rayon de 6 unités | **à décider** avec la vue (`inventaire-mvp.md` §5) |
