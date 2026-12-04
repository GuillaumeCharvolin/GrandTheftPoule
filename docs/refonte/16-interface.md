# Séance — L'interface : le HUD, l'ardoise, le carnet

> 📌 **La synthèse `systemes.md` fait foi** : ce fichier garde l'historique des réflexions ; quand il diffère de la synthèse, c'est la synthèse qui a raison.
> **Proposition de Claude**, demandée par l'utilisateur (« propose-moi pour le carnet, l'ardoise et le HUD en général »). Maquette : `maquettes/interface.png` (`node scripts/maquette-interface.mjs`).
> Légende : en **gras**, ce qui est décidé ; en *italique*, les propositions de Claude.

## 0. Ce que dit l'utilisateur (décidé, avant la proposition)
- **Personne ne sait nager** : on ne nage pas. **La nuit, les bateaux sont à quai.** *(Conséquences : l'eau arrête tout le monde, sauf en barque ; le butin du lac et le palais flottant ne s'atteignent la nuit que par le quai.)*
- **La vue réduite en forêt** (le crépuscule de la forêt noire, les creux de la forêt du nord) : **validée**.
- **Les points de vue** : puisque tout est simulé en permanence, **on peut monter à certains endroits pour voir plus loin** : **les tours de guet**, **certains points des murailles** ; **la caméra montre plus**.

## 1. Les principes (tirés du bilan de la v0.2)
La v0.2 a appris une chose : **chaque confusion a ajouté une couche d'explication, et le jeu est devenu une liste de conditions à remplir** (`bilan-v0.2.md`). Pour la V1, *Claude propose cinq principes* :
1. ***Le monde d'abord*** *: ce qui peut se voir dans le monde (un PNJ qui mange, deux amis qui boivent ensemble, un champ en friche, un marchand avec son gros sac) ne passe pas par l'interface.*
2. ***Des mots, pas des chiffres*** *: « affamé », « t'apprécie beaucoup », « houe en pierre, à moitié usée ». Les chiffres sont pour le mode triche.*
3. ***Une raison en une phrase*** *: chaque décision qui touche le joueur dit pourquoi, en une ligne (« Erwan a eu la place : il est courageux et le capitaine l'apprécie »). Jamais de liste de conditions à l'avance.*
4. ***Le carnet est une mémoire, pas un manuel*** *: il rassemble ce que le joueur a vu ou appris, **avec où et quand il l'a appris**. Il n'explique pas les règles.*
5. ***L'ardoise est un objet du monde*** *: on la lit devant la taverne, pas dans un menu.*

## 2. Le HUD (ce qui reste à l'écran en jouant)
*Le moins possible, rangé dans les coins, pour laisser voir le monde.*

| Où | Quoi | Quand |
|---|---|---|
| **En haut à gauche** | ***l'heure et le jour*** *: un arc soleil / lune, « jour 3, 7 h 40 » ; un repère quand c'est **la louée** (7 h-8 h)* | toujours |
| | ***la bourse*** *: le nombre d'œufs d'or* | toujours |
| | ***la faim et la forme*** *: une jauge et un mot (rassasié, a faim, affamé ; en forme, fatigué)* | toujours |
| | ***les points de vie*** *: une barre* | **seulement blessé ou au combat** |
| **En haut au centre** | ***le bandeau du lieu*** *: en entrant dans un royaume, son nom, sa couleur et **tes étoiles** (à la GTA : décidé) ; puis il s'efface* ; *dans une forêt ou sur un chemin, son nom* | en changeant de zone |
| **En haut à droite** | ***les commandes en cours*** *: trois lignes au plus (« Houe en pierre → Yannick Marée, port, avant demain 18 h ») ; la plus proche a **une flèche au bord de l'écran** vers où livrer* | si on en a |
| | ***la marque de la guilde***, *les places tenues (une icône par rôle : garde, meunier, roi…)* | si on en a |
| **En bas au centre** | ***le sac*** *: ce qu'on porte (l'outil et son palier, l'arme, la nourriture, les marchandises) ; une case par objet ; le sac a une taille (le sac du marchand est plus grand)* | toujours |
| **En bas à gauche** | ***les messages*** *: les événements qui touchent le joueur, une ligne chacun, qui restent un moment (repris du MVP) : « Tu as été vu volant une miche ★ », « Le roi des plaines est mort ».* | quand il se passe quelque chose |
| **Dans le monde** | ***les bulles des PNJ*** *(courtes : une icône et quelques mots) ; **la touche d'action** près de ce qu'on peut faire (« E : parler », « E : lire l'ardoise », « E : monter ») ; le point d'exclamation du témoin (décidé)* | près des choses |

- ***Pas de mini-carte*** *: la carte est dans le carnet ; l'île est petite (5 à 6 min d'un royaume à l'autre) et les chemins se suivent.*
- ***Les points de vue (l'idée de l'utilisateur)*** *: sur une tour de guet, un chemin de ronde, une crête, le grand chêne du camp de la forêt, l'éperon des montagnes… **la caméra s'éloigne** et on voit loin (les marchands sur les chemins, une embuscade qui se prépare, un raid qui arrive). Un petit œil dans le HUD dit qu'on est sur un point de vue.*
  - ***La même règle pour les PNJ*** *: un garde sur une tour **voit aussi plus loin**, donc il est **témoin** de plus loin (S15) ; le guetteur d'une bande voit le chemin de loin, et c'est de là que le chef décide une embuscade (S16). **Un point de vue, c'est une portée de vue plus grande, pour tout le monde.***
  - *Avec la nuit et la forêt, ça donne trois portées : **réduite** (la nuit, le couvert de la forêt noire, les creux), **normale**, **grande** (les points de vue).*

## 3. L'ardoise (la taverne, et l'auberge du comptoir)
*Un grand tableau noir, devant la taverne. On s'approche, **« E : lire l'ardoise »**, et l'écran montre l'ardoise, écrite à la craie.*

### Ce qu'il y a dessus : trois colonnes
| Colonne | Ce qu'on y lit | Qui l'écrit |
|---|---|---|
| **Les commandes** | *un bien ou un service* : **qui, quoi, où livrer, combien, jusqu'à quand** (décidé, S8) ; *et **pourquoi**, en une ligne : « Yannick veut une houe en pierre (la sienne est en bois) »* | tout le monde |
| **Les places** | **les annonces** (S9) : *la place, sa condition (« avoir une arme »), qui choisit (le capitaine, le tavernier, le roi), **quand on choisit** (demain, 6 h), **les candidats déjà inscrits*** | le capitaine, le tavernier, le roi |
| **Les grandes commandes** | *ce que les chefs écrivent : escortes, chasse aux bandits, chantiers du roi, commandes de guerre ; **elles font les hauts faits*** (S19b) | les chefs, le roi |

- *En haut de l'ardoise, une ligne à la craie : **« Il manque : herbes, fer »*** *: ce qu'on demande et qu'on ne trouve pas dans le royaume. C'est la façon la plus simple de voir l'économie d'un coup d'œil.*
- ***Prendre*** *: **de 7 h à 8 h seulement** (la louée, décidé) ; le reste du temps, **on peut lire, pas prendre**. À 7 h, **on voit les PNJ arriver et barrer des lignes avec leur nom** : la concurrence se voit. Le joueur peut en prendre plusieurs (décidé).*
- ***Écrire*** *: le joueur aussi peut **écrire une commande** (il a les mêmes besoins que les PNJ : un outil, une escorte, des bras pour un chantier). Il choisit quoi, où, combien et jusqu'à quand ; il paie à la livraison.*
- ***Chaque royaume a son ardoise*** *; on n'y lit que ce qui s'est écrit là, et ce que **les marchands** y ont recopié des autres (décidé : les marchands relient les ardoises).*
- ***Après*** *: une commande réussie ou ratée s'efface, avec sa raison dans le carnet du joueur (« ratée : tu as été volé sur le chemin 3 »).*

## 4. Le carnet (la touche Tab)
*Un carnet de cuir, ouvert sur deux pages. **Il ne contient que ce que le joueur a vu ou appris, avec où et quand*** *(« vu à la taverne des plaines, jour 4 ») : une information **peut être vieille**. C'est ce qui donne un sens aux lieux de savoir : on y va pour **mettre son carnet à jour**.*

| Onglet | Ce qu'il contient |
|---|---|
| **Moi** | *son portrait, son âge, **ses traits** (et ce que chacun change, en une ligne), ses places, sa maison, sa bourse, sa faim et sa forme ; **ses étoiles dans chaque royaume** ; **les échelles*** *(décidé, S19b : où il en est sur chacune, la marche suivante, ce qu'elle demande)* |
| **Commandes** | *en cours, réussies, ratées, **avec la raison** ; et ses propres commandes écrites sur l'ardoise* |
| **Les gens** | *chaque personne rencontrée : nom, rôle, place, maison, famille ; **les traits qu'on lui connaît** (découverts en lui parlant, décidé) ; **ce qu'elle pense de toi, en mots, et pourquoi** (« t'apprécie : tu lui as livré sa houe ») ; **ses amis et ses ennemis, seulement si tu l'as appris à la taverne** (daté)* |
| **Les royaumes** | *pour chacun : le roi, le capitaine, l'intendant ; **les prix** (vus au comptoir, datés) ; **la population, le trésor, l'impôt** (vus à l'intendance) ; **les recherchés et les bannis** (vus à la caserne) ; **qui tient la poule** (si c'est un royaume : décidé)* |
| **La carte** | *la carte de l'île, **qui se remplit avec ce qu'on a vu** ; les lieux de savoir ; les camps qu'on a trouvés ; les points de vue ; l'endroit où on a vu la poule la dernière fois* |
| **Le journal** | *ce qui est arrivé au joueur et ce qu'il a vu de marquant, une ligne par événement, daté* |

- ***Les lieux de savoir remplissent le carnet*** *(décidé : comptoir, intendance, caserne, taverne) : on y parle au bon PNJ (le tavernier, le clerc, le sergent, le marchand de la guilde) et **l'onglet correspondant se met à jour**, avec la date.*
- ***Ce que le carnet ne fait jamais*** *: dire « pour devenir capitaine, il faut 3 conditions ». Il montre **la marche suivante de l'échelle telle que l'annonce la donne** (« place de sergent : choisie par le capitaine, parmi les gardes ») et **pourquoi le dernier choix s'est fait** (« Soazig : courageuse, appréciée du capitaine »).*

## 5. Le dialogue (parler à quelqu'un)
*Une fenêtre en bas de l'écran, le PNJ toujours visible dans le monde :*
- *son nom, son rôle, sa place ; **ses traits** (décidé) ; **ce qu'il pense de toi** (en mots) ; **ce qu'il fait et ce qui lui manque** (« je cherche une houe en pierre », « j'ai faim »).*
- ***Les actions qui ont un sens ici*** *: acheter, vendre, livrer une commande, proposer une escorte ; pour un chef, **nommer** (« tu deviens capitaine » : décidé, dans le monde) ; pour un bandit, **payer le péage** ou **défier le chef**. **Une action impossible est grisée avec sa raison** (repris du MVP).*

## 6. Le mode triche (rappel, S22)
*Une autre couche d'interface, à part : **tous les chiffres** ; suivre un PNJ avec **la règle qui s'applique** (« Quand · Si · Alors ») ; **la carte de l'or** (où il s'entasse), des bandits, de la poule ; le graphe des relations en entier ; accélérer le temps. C'est l'outil de réglage.*

## 7. Ce qui est nouveau (à valider)
1. *Les cinq principes (le monde d'abord, des mots, une raison en une phrase, le carnet mémoire, l'ardoise objet du monde).*
2. *Le HUD rangé dans les coins, **sans mini-carte** ; les points de vue font reculer la caméra.*
3. ***Les points de vue sont une règle pour tous*** *(portée réduite / normale / grande) : un garde sur une tour est témoin de plus loin.*
4. *L'ardoise en trois colonnes, avec **« il manque »** en haut ; **on lit toute la journée, on prend à la louée** ; on voit les PNJ barrer les lignes ; **le joueur peut écrire ses propres commandes**.*
5. ***Le carnet daté*** *: chaque information dit où et quand on l'a apprise ; les lieux de savoir la mettent à jour.*
6. *Les six onglets du carnet.*
7. *Le sac en bas de l'écran (une case par objet, une taille de sac) : **à reprendre avec les objets du joueur**.*

## 8. Questions pour l'utilisateur
1. *Les cinq principes : d'accord ?*
2. *Pas de mini-carte (la carte est dans le carnet) : d'accord ?*
3. *Les points de vue comme règle pour tous (un garde sur une tour voit et témoigne de plus loin) : d'accord ?*
4. *L'ardoise : lire toute la journée, prendre seulement à la louée ; le joueur peut écrire ses commandes : d'accord ?*
5. *Le carnet daté (une info peut être vieille, on va la rafraîchir aux lieux de savoir) : d'accord ?*

## 9. Réponses de l'utilisateur (décidé)
1. **Les cinq principes : validés** (« très bien »).
2. **Pas de mini-carte. La carte du carnet se découvre par étapes, en lisant les panneaux à l'entrée des villes** : lire un panneau inscrit la ville dans le carnet.
   - **Un camp de bandits n'est sur aucun panneau** : tant qu'on n'est pas tombé dessus (on a seulement pris le chemin de la forêt et lu son panneau), **on ne sait pas qu'il existe**.
   - *Précisions de Claude (à corriger si besoin)* :
     - *un panneau à chaque entrée de ville, de hameau et du comptoir (un par chemin qui y entre), et un à chaque bout des chemins qui traversent une forêt ;*
     - *le panneau d'une ville inscrit son plan (la taverne, les lieux de savoir, les maisons) et les chemins qui en partent, avec leur destination (« chemin 3 : vers les montagnes, par la forêt du nord ») ;*
     - *le panneau d'une forêt inscrit la forêt et son chemin, rien de plus ;*
     - *ce qu'on voit soi-même s'inscrit aussi* : un camp sur lequel on tombe, un lieu vu depuis un point de vue.
3. **Les points de vue, une règle pour tous** (le garde sur une tour voit et témoigne de plus loin) : **validé** (« une super idée »).
4. **L'ardoise** (lue toute la journée, prise à la louée, le joueur peut y écrire) : **validée**.
5. **Le carnet daté : validé** ; ça donne **un vrai intérêt à aller à la taverne**.
   - **Le graphe des relations est dans le carnet, mais il n'est pas forcément à jour.**
   - **Il se remplit de trois façons** : **à la taverne** (d'un coup, daté) ; **en voyant deux personnes interagir** (boire ensemble, se disputer : on apprend leur lien) ; **en discutant** avec quelqu'un (il parle de ses proches).
