# Audit du système (déc. 2026) : la conception de la V1 face au jeu d'aujourd'hui

> Demandé par l'utilisateur avant la v1 : « ce qui est bon et ce qu'il reste à faire ». La référence : la synthèse de conception
> (`docs/archive/refonte/systemes.md`, S1 à S22, les sept boucles), relue système par système contre `docs/jeu/` et le code.
> Décidé avec cet audit : **le joueur doit pouvoir devenir n'importe qui** (tous les rôles qui existent), **la route bandit comprise** ;
> **des joueurs automatiques** qui jouent les routes et écrivent leurs « ressentis » ; **pas de souci de sauvegarde entre versions** (jeu perso).
> ✅ fait · 🟡 en partie · ❌ manque · ⛔ abandonné (décidé)

## 1. Les systèmes, un par un
| | Système | État | Ce qui manque |
|---|---|---|---|
| S1 | Le cerveau des PNJ (réaction > mission > journée, Quand · Si · Alors) | ✅ | — (le tronc commun) |
| S2 | Les rôles | ✅ | le constructeur ⛔ (les chantiers embauchent) |
| S3 | Ressources, recettes, un cuisinier par royaume | ✅ | — |
| S4 | Les paliers | 🟡 | outils ✅, maisons ✅, lieux de travail ✅ (un raid les casse) ; **❌ vêtements et armures, ❌ bateaux à paliers** |
| S5 | Fabriquer, bâtir (les chantiers) | ✅ | le budget d'un chantier sous-estime son coût (l'économie) |
| S6 | La faim, la forme, malade, mort | ✅ | — |
| S7 | L'or (la poule, les flux) | 🟡 | les flux existent ; **l'or s'entasse** chez qui tient la poule (l'économie) |
| S8 | L'ardoise | 🟡 | commandes, petites commandes, louée ✅ ; **❌ le joueur ne peut pas y écrire**, **❌ les chefs n'y écrivent pas** (chasse aux bandits, recrues, commandes de guerre) |
| S9 | Places, annonces, chaise musicale, migrations | ✅ | — |
| S10 | Les traits | 🟡 | ✅ pratique, naissance, événements ; **❌ les maîtres qui enseignent** ; « a été ruiné » n'a pas d'effet |
| S11 | Les relations | ✅ | « tout le monde finit ami » sur 400 jours (à surveiller) |
| S12 | Maisons, couples, naissances, héritage | ✅ | — |
| S13 | Population, naufragés | 🟡 | ✅ ; mais **l'île se vide sur 400 jours** (138 → 64) et dérive vers les plaines |
| S14 | Les responsables | 🟡 | roi ✅, capitaine ✅, intendant ✅ (PNJ) ; **❌ les rondes doublées après un crime**, **❌ le roi qui taxe ou interdit les marchands de la guilde** |
| S15 | La loi | 🟡 | ✅ (témoins, étoiles, banni, se rendre, cachot, réserves) ; **❌ la loi de la guilde au comptoir** (interdiction, prix du sang) |
| S16 | Les bandits | 🟡 | ✅ bandes, embuscades, péage, chasse (raid de camp), misère → bande → retour ; **❌ le défi du chef**, **❌ le joueur bandit** |
| S17 | Les marchands et la guilde | 🟡 | marchands ✅ ; **❌ la guilde** (l'échelle, le droit d'entrée, sa loi, son coffre) |
| S18 | La poule | ✅ | **❌ le carnet ne dit pas qui la tient** |
| S19 | La guerre, les alliances, la paix | ✅ | les guerres sont rares (~80 jours, visé 20-30) ; tribut ⛔ (décidé) |
| S19b | Les ambitions, les quatre chemins vers le trône | 🟡 | ✅ favori, mariage, force, capture ; **❌ les PNJ n'accomplissent pas de hauts faits** (seul le joueur en a) ; **❌ l'utilité des nobles** (question ouverte) |
| S20 | Le joueur | 🟡 | voir §2 |
| S20b | Combat, nuit, vue, points de vue, potions | 🟡 | ✅ ; **❌ les armures** |
| S21 | L'information (HUD, carnet, lieux de savoir) | ✅ | le carnet refait (déc. 2026) |
| S22 | La triche (spectateur) | ✅ | — |

## 2. Le joueur peut-il devenir n'importe qui ? (S20)
| Rôle | Peut-il le devenir ? | Le fait-il lui-même ? |
|---|---|---|
| journalier, récoltants (6 métiers) | ✅ | ✅ récolter à sa place |
| herboriste, meunier, tisserand, outilleur, armurier | ✅ | ✅ collègue des PNJ (heures, part de la caisse) |
| tavernier | ✅ (déc. 2026) | ✅ collègue ; 🟡 choisir pour les places du peuple (à vérifier) |
| marchand (de place) | ✅ (déc. 2026) | ✅ son étal |
| garde → sergent → capitaine | ✅ | ✅ son poste, arrêter, les raids, les escortes, donner les places |
| chevalier | ✅ (adoubement) | 🟡 rien de propre à faire (l'utilité des nobles) |
| conjoint du roi | ✅ (mariage) | 🟡 idem |
| héritier | ❌ (on ne naît pas) | — (normal) |
| roi | ✅ (succession, capture, force) | ✅ ses ordres (guerre, paix, raids, impôt, bâtir, pardon, places) |
| **intendant, clerc** | ❌ | ❌ lever l'impôt (la tournée), vendre les maisons |
| **bandit** | ❌ | ❌ la vie de bande, les embuscades |
| **chef de bande** | ❌ | ❌ décider l'embuscade, le butin, le défi |
| **marchand de la guilde** | ❌ (la guilde n'existe pas) | ❌ |

**À faire pour « devenir n'importe qui » : bandit et chef de bande (le défi), intendant, la guilde ; et une utilité aux nobles.**

## 3. Ce que font les PNJ et pas le joueur, et l'inverse
| Le PNJ le fait, pas le joueur | Le joueur le fait, pas le PNJ |
|---|---|
| agrandir sa maison (un chantier) | fouiller un coffre, une réserve ; crocheter une porte |
| rejoindre une bande, en revenir | voler une bourse (de dos) |
| lever l'impôt (intendant) | accomplir un haut fait |
| prendre une seule commande (le joueur, plusieurs : voulu) | donner de la main à la main (les PNJ donnent à manger à qui leur demande : ✅) |
| | écrire… rien (personne n'écrit sur l'ardoise à la main) |

## 4. Les forces de rappel (pour que le monde ne parte pas dans une seule direction)
| Boucle | Ce qui la freine aujourd'hui | Ce qui manque |
|---|---|---|
| L'or chez qui tient la poule | l'usure de la poule, la jalousie des rois, la guerre, le vol | **une sortie pour l'or** (rien ne le détruit ni ne l'immobilise vraiment) |
| Les maisons qui montent | — | **l'entretien des maisons**, **les raids qui abîment les maisons** (proposés, à décider) |
| Les lieux de travail | un raid les casse (un palier), le roi les répare | — |
| La misère | elle fait des bandits ; ils reviennent quand ils peuvent s'installer | — |
| Les bandits trop forts | la chasse (raid de camp), les gardes qui arrêtent ce qu'ils voient | les chefs qui écrivent « chasser la bande » sur l'ardoise |
| La guerre | l'usure, la paix, la trêve | — (trop rare : l'économie) |
| La population | naissances, naufragés | **elle baisse sur 400 jours** et dérive vers les plaines |
| Les relations | l'oubli | « tout le monde finit ami » |

## 5. Ce qui reste, dans l'ordre que je propose
1. ✅ **Les joueurs automatiques** (fait, déc. 2026 : `docs/bots/`) : un joueur qui joue une route (journalier → maison, garde → capitaine, marchand, la cour → roi, voleur de poule, bientôt bandit) sur plusieurs îles, à travers les mêmes actions que le joueur (E, les menus, l'ardoise), et qui écrit un **journal de ressentis** (« je ne sais pas quoi faire », « bloqué depuis 2 jours : la boutique n'achète pas », « 40 minutes pour une maison ») et les bugs rencontrés. Ils trouvent les blocages avant toi ; tu juges le ressenti sur deux ou trois routes.
2. **Devenir n'importe qui** : bandit (rejoindre une bande, la vie de camp, les embuscades), chef de bande (le défi), intendant (la tournée de l'impôt) ; la guilde (marchand de la guilde, sa loi) ; une utilité aux nobles (à concevoir ensemble).
3. **Les trous du tableau §3** : agrandir sa maison (le joueur), les PNJ qui volent et fouillent, les PNJ qui accomplissent des hauts faits, l'ardoise où l'on écrit.
4. **Les forces de rappel** (§4), avec un **test de « santé du monde »** sur 500 à 1 000 jours et plusieurs îles (écart riches-pauvres, trésors, population, prix, bandits, guerres) qui signale tout emballement.
5. Puis **la carte** (le contenu, puis le dessin) et **l'économie** (l'inventaire des contraintes : fixe, bornée, libre, émergente).
6. Plus tard (V2, non bloquant pour la v1 ?) : vêtements et armures, bateaux à paliers, les maîtres, les options du joueur.
