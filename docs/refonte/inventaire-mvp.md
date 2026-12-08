# L'inventaire du MVP : ce que la v0.2 savait faire, et ce que la v0.3 a perdu

> Pourquoi ce fichier : la v0.3 est un code neuf, construit depuis `systemes.md`. Ce document dit « comme le MVP » pour le combat et la nuit, mais il ne décrit pas les détails qui faisaient marcher le MVP. Plusieurs ont disparu sans que personne l'ait décidé (retour n°3 de l'utilisateur : le vol). Ici, chaque fonction du MVP est classée, avec une proposition.
> Sources : `scenarios-test.md` de la branche `v0.2`, `bilan-v0.2.md` (« ce qui marche : **les yeux des témoins et la vue en rectangle** ; **la bière pour assommer et le pain pour voler** »), le code de la v0.2.

## 1. Perdu en route : à reprendre (proposition de Claude)
*Le cœur, c'est le lot « voir et être vu » (1 à 5) : il remplace le cercle de la v0.3 par la vue du MVP, et règle les retours n° 3 et 4.*

| # | Dans le MVP | Dans la v0.3 | Proposition |
|---|---|---|---|
| 1 | **La vue en rectangle devant soi**, coupée par les murs : rien dans le dos | un cercle autour du témoin, sans direction (on voit dans son dos) | reprendre le rectangle ; garder les trois portées (réduite, normale, grande) comme **longueur** du rectangle |
| 2 | **L'œil jaune** au-dessus de ceux qui te verraient, **l'œil rouge** au-dessus de ceux qui t'ont vu | rien : on découvre qu'on a été vu après coup | reprendre |
| 3 | **L'indication avant d'agir** : un cercle jaune désigne la cible, les touches possibles s'affichent (« E voler sa bourse · Espace frapper »), avec le nombre de témoins en rouge (« 1 témoin : Berthe ») | une ligne « E : parler à… » | reprendre |
| 4 | **Voler de dos** : la bourse se vole dans le monde, par derrière ; de face, « il te voit venir » | « Voler sa bourse » est une ligne du menu de discussion, face à la personne : la victime voit toujours | reprendre (voler = un geste dans le monde, pas un choix de menu) |
| 5 | **Les visages** : de face, de profil, de dos (on sait où regarde un PNJ) | des ronds | reprendre, en version simple (un point pour le regard) : sans ça, le rectangle ne se lit pas |
| 6 | **La bière qui assomme** (offerte à un garde, il s'effondre un moment et ne voit plus rien) et **le pain qui fige** (il te suit des yeux) | la bière sert seulement au tavernier (qui s'entend avec qui) | reprendre : ce sont « les outils qu'on préférait » (`bilan-v0.2.md` §7) |
| 7 | **Les maisons et les coffres** : on n'entre pas dans une maison vide ou la nuit ; fouiller un coffre ; le dormeur se réveille si on fouille à côté de lui ; le volé découvre le vol en rentrant (« On m'a volé ! ») | on entre partout ; pas de coffre de maison (pourtant décidé : S4, le coffre grandit avec le stade) | reprendre, avec les coffres de maison |
| 8 | **Les cœurs** au-dessus de la tête quand l'avis sur toi change ; le cœur brisé | rien (l'avis se lit dans le carnet) | reprendre |
| 9 | **Les textes qui montent** (+6 or, −2 PV) ; les messages qui restent ; **les prénoms toujours affichés** | des messages en bas ; le prénom du plus proche seulement | reprendre |
| 10 | **Attendre** (une heure, midi, le soir, demain matin) | on ne peut que dormir chez soi | reprendre |
| 11 | **La triche « V »** : le rectangle de vue de chaque PNJ proche | la triche montre seulement le cercle du joueur | reprendre (avec le n° 1) |

## 2. À trancher (ça dépendait d'une mécanique retirée)
| Dans le MVP | Question |
|---|---|
| **Glisser un objet dans la poche** de quelqu'un (par derrière) | il servait à faire accuser un innocent (le procès est retiré). Le garder comme geste (rendre un objet volé, se débarrasser d'une preuve) ? *Proposition : non, pas en V1.* |
| **Bousculer** (pousser quelqu'un dans la rivière, il se noie) | « personne ne sait nager » est décidé (S2). Un geste « pousser » ? *Proposition : oui, mais après le lot « voir et être vu ».* |
| **Les objets au sol** (poser, ramasser ; un assommé lâche ses affaires) | utile pour le vol et les embuscades. *Proposition : oui, simple (on ne pose pas, mais ce qui tombe se ramasse).* |
| **Les phrases lancées au joueur dans la rue** (« Encore toi… ») | la v0.3 a les bulles entre PNJ. *Proposition : oui, une phrase selon l'avis.* |

## 3. Retiré par décision : on ne reprend pas
Les rumeurs, les mensonges, les démentis, les procès, les dossiers de la garde, le vote des nobles, le coup d'État, le soulèvement (`systemes.md`, « ce qu'on ne fait pas ») ; les Jokers ; le poison et le dîner du roi ; le messager et la lettre ; les petites poules de la ferme ; les équipes dans les métiers.

## 4. Repris dans la v0.3 (rien à faire)
Le combat (PV, assommé, achever = tuer), la sommation du garde, le cachot, le témoin qui crie et court prévenir un garde, la nuit qui réduit la vue, les points de vue, le carnet (plus riche), les bulles entre PNJ, les hauts faits.

## 5. Ce que ça donnerait : un lot « voir et être vu »
Les n° 1 à 5 et 11 vont ensemble (une seule règle de vue, pour les témoins, les gardes, les bandits, la poule) ; puis 6 et 7 (les outils et les maisons) ; puis 8 à 10 (le confort). La portée de vue du joueur (retour n° 4) se règle avec : *proposition : « ce qui est à l'écran, je le vois » (la caméra fait la portée), et les points de vue dézooment nettement plus.*

## 6. Les décisions de l'utilisateur, et ce qui est fait (lot 1)
| # | Décision | Fait |
|---|---|---|
| 1 | **La vue : un cercle dont le personnage est le bord**, son diamètre est **la moitié de la vue du joueur**, et **on agrandit un peu la vue du joueur** | ✅ `src/sim/vue.ts` : la vue du joueur (2,2 unités de rayon ; l'écran en montre autant) ; un PNJ voit un disque devant lui de ce diamètre ; les murs et la roche coupent la vue ; la nuit, la forêt noire (réduite) et les points de vue (grande). La molette ne recule plus au-delà de la vue (sauf en triche). |
| 2 | **L'œil : on le reprend** | ✅ jaune au-dessus de ceux qui te verraient faire (près d'une cible) ; rouge quelques secondes au-dessus de ceux qui t'ont vu commettre un crime |
| 3 | **Le cercle jaune : oui** | ✅ sous la cible, avec les touches et les témoins (en rouge s'il y en a) |
| 4 | **Voler de dos : oui** | ✅ **V** : la bourse (ou la poule) de celui qui ne te voit pas ; de face, « il te voit venir » ; ce n'est plus dans le menu de discussion |
| 5 | **La flèche au sol** (le regard) : on la reprend | ✅ pour chacun, joueur compris |
| 6 | La bière et le pain : **non, pas besoin** | — |
| 7 | Les maisons fermées et les coffres : **pour l'instant on oublie** | — |
| 8 | Les cœurs : **on reprend** | ✅ ❤ (1 à 3) quand l'avis sur toi monte, 💔 quand il baisse |
| 9 | Les textes qui montent, les messages qui restent, les prénoms : **on reprend** | ✅ « +12 🥚 », « −2 ❤ » ; les messages restent 10 s ; les prénoms toujours affichés |
| 10 | Attendre : **on reprend** | ✅ **N** : une heure, midi, le soir, demain matin |
| 11 | La vue des PNJ en triche : **dans les options du F2** | ✅ **B** (et la poule sur la carte, **M**) ; « traverser les murs » passe sur **G** |
