# Séance — Le joueur et l'information

> 📌 **La synthèse `systemes.md` fait foi** : ce fichier garde l'historique des réflexions ; quand il diffère de la synthèse, c'est la synthèse qui a raison.

> Légende : en **gras**, les décisions et idées de l'utilisateur ; en *italique*, les propositions et avis de Claude.

## 0. Ce que dit l'utilisateur
- **Le joueur doit pouvoir faire tout ce que tous les rôles peuvent faire**, et **pouvoir acquérir tous les rôles du jeu**.
- **Action spéciale : il peut prendre plusieurs commandes à la taverne.**
- **Même s'il a une responsabilité, il peut toujours faire un peu de tout** : **même roi, il doit pouvoir se balader**.
- **Les rumeurs disparaissent** ; *peut-être* garder « **dire du mal de** », **et encore, pas convaincu**.
- **Il reste moins de place pour le joueur dans notre jeu, et ce n'est pas grave** : **le jeu est fait d'abord pour l'utilisateur lui-même, qui veut surtout concevoir les systèmes et voir le jeu tourner** ; **on pourra facilement ajouter des choses à faire ensuite, si le monde est vivant**.
- **L'information n'est plus dans le lore.** Pour informer le joueur : **le HUD**, **les dialogues des personnages** et **les bulles quand les personnages se parlent entre eux** ; **on a accès au graphe des relations**. Pour que ce ne soit pas trop fort : **peut-être seulement à certains endroits** (par exemple, **au comptoir de la guilde, des infos très précises sur toutes les transactions**), **ou simplement dans un carnet, gratuitement**.

## 1. Le joueur : un personnage comme les autres (*avis de Claude : d'accord*)
***La règle*** *: **le joueur suit les mêmes règles que les PNJ** (il mange, il dort, il vieillit, il a des traits, il prend des annonces de places), **avec deux libertés de plus*** :
1. ***il peut prendre plusieurs commandes à la fois*** (décidé) ;
2. ***il n'a pas de journée imposée*** *: un PNJ suit sa journée ; **le joueur fait ce qu'il veut, quand il veut**, quel que soit son rôle (décidé : « même roi, il se balade »).*

### Ce que ça implique quand il tient un rôle (*proposition*)
| Ce que demande le rôle | Si le joueur n'est pas là |
|---|---|
| **Être présent pour produire** (cultiver son champ, tenir sa forge, garder une porte) | ***ça ne se fait pas, et ça se voit*** : le champ ne produit pas, la porte n'est pas gardée. *Pour une place qu'on lui a donnée (garde), son chef le remarque et finit par la donner à un autre.* |
| **Décider** (le capitaine affecte les gardes, le roi nomme, construit, pardonne, vend la poule) | ***il décide d'où il est*** *: les décisions de son rôle sont dans un menu accessible partout* ; *s'il ne décide rien, **les règles du rôle s'appliquent toutes seules** (comme pour un PNJ)* |

*Autrement dit : **ce qui se fait avec les mains demande sa présence ; ce qui se décide se décide de partout ; et ce qu'il ne fait pas, son rôle le fait par défaut.** Le joueur roi peut partir à l'aventure : le royaume tourne, mais sans ses choix.*

## 2. Les rumeurs : retirées
- **Les rumeurs disparaissent.** *Pour « dire du mal de quelqu'un » : **avis de Claude, le retirer aussi pour l'instant***. Les relations se font déjà par **le temps passé ensemble, les actes et les traits** ; un « dire du mal » réintroduirait la propagation d'informations que la v0.2 a montré difficile à rendre lisible. *On pourra l'ajouter plus tard, comme un acte simple (« X a dit du mal de moi devant moi »).*

## 3. Un jeu pour voir le monde tourner
*Puisque **l'utilisateur veut d'abord concevoir les systèmes et voir le jeu tourner**, Claude propose d'en faire une fonction à part entière* :
- ***Le mode spectateur*** *: **suivre n'importe quel PNJ** ; **voir pourquoi il fait ce qu'il fait** (la règle « Quand · Si · Alors » qui s'applique, ses besoins, ses traits) ; **accélérer le temps** ; **voir où est l'or**, combien d'habitants, de bandits, qui tient la poule.*
- *C'est **le meilleur outil pour régler l'économie** (les risques d'effondrement et d'emballement), et **le plus satisfaisant** pour qui veut regarder le monde vivre. La v0.2 avait déjà une vue de triche (F2) : on la généralise.*

## 4. L'information du joueur
***Hors du lore*** (décidé) : *le jeu informe directement le joueur, sans prétendre que son personnage l'a appris.*

| Canal | Ce qu'il montre |
|---|---|
| **Le HUD** | son or, sa faim, ses étoiles en entrant dans un royaume, la marque de la guilde, ses commandes en cours |
| **Les dialogues** | ce qu'un PNJ dit quand on lui parle ; **ses traits** (décidé) |
| **Les bulles** | **les PNJ qui se parlent entre eux** : ce qu'ils font, ce qui leur manque, ce qui leur arrive |
| **L'ardoise** | les commandes, les annonces de places, les chantiers du roi |
| **Le carnet** | *ce que le joueur sait : les gens qu'il a rencontrés, leurs traits, ce qu'ils pensent de lui, ses propres traits, qui tient la poule (si c'est un royaume)* |
| **Le graphe des relations** | *voir ci-dessous* |

### Le graphe des relations et les informations précises : deux options
| Option | L'idée | Pour | Contre |
|---|---|---|---|
| **A. Dans le carnet, gratuitement** | tout le graphe, tout le temps | simple | un peu trop fort |
| **B. Des lieux de savoir** (l'idée de l'utilisateur) | *chaque information précise s'obtient à un endroit* : **le comptoir de la guilde** (toutes les transactions, les prix de tous les royaumes) ; *l'intendance* (la population, le trésor, l'impôt) ; *la caserne* (les recherchés, les bannis) ; *la taverne* (qui s'entend avec qui, le graphe des relations du village) | une raison de voyager ; organique | plus long à concevoir |

*Avis de Claude* : **B pour le joueur** (ça donne une raison d'aller au comptoir, à la taverne, à la caserne) **et tout en clair dans le mode spectateur** (pour regarder le monde tourner).

## 5. Réponses de l'utilisateur (décidé)
1. **Le joueur fait lui-même ce que fait son rôle ; s'il ne le fait pas, rien ne le fait à sa place.** **Les rôles ont déjà été conçus autour de ce que le joueur peut faire.** *(Cela remplace la proposition « ce qu'il ne fait pas, son rôle le fait par défaut ».)*
   - **Roi** : c'est au joueur de faire ce que faisait le roi ; **s'il ne le fait pas, son royaume se casse la figure, mécaniquement** : **on a besoin de lui**. **Les décisions se prennent dans le monde** : *on va voir quelqu'un et on lui dit « tu deviens capitaine »* (pas un menu à distance).
   - **Meunier (et boulanger)** : **les PNJ viennent devant chez nous, on leur achète ce qu'ils apportent, on cuisine, on revend.**
   - *Le joueur reste libre de se balader : c'est son choix, et son rôle en paie le prix.*
2. **« Dire du mal de » : retiré**, comme les rumeurs.
3. **Le mode spectateur : oui, comme un vrai mode « triche »** (tout un mode, à part du jeu normal).
4. **Les lieux de savoir : validés**, ceux proposés (le comptoir, l'intendance, la caserne, la taverne).

## 6. Les questions d'origine
1. **Le joueur roi** : ce qui se fait avec les mains demande sa présence, ce qui se décide se décide de partout, et ce qu'il ne fait pas, son rôle le fait par défaut. D'accord ?
2. **« Dire du mal de »** : on le retire aussi, pour l'instant ?
3. **Le mode spectateur** (suivre un PNJ, voir ses raisons, accélérer, voir l'or) : oui ?
4. **Le graphe et les infos précises** : dans le carnet (A), ou dans des lieux de savoir (B), avec tout en clair dans le mode spectateur ?
