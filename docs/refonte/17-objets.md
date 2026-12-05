# Séance — Les objets et l'inventaire (et la poule au départ)

> 📌 **La synthèse `systemes.md` fait foi** : ce fichier garde l'historique des réflexions ; quand il diffère de la synthèse, c'est la synthèse qui a raison.
> Légende : en **gras**, ce qui est décidé ; en *italique*, les propositions de Claude. Maquette : `maquettes/interface.png` (écran 5).

## 0. Ce que dit l'utilisateur (décidé)
- **Un inventaire à la *Minecraft*** : des cases, et **des piles d'objets cohérentes** (*« 5 bûches, 5 pierres, mais 20 blé »*).
- **Tous les objets dont on a déjà parlé**, et **le fameux sac des marchands, pour avoir plus de place**.
- **La poule au départ** : l'utilisateur n'a pas d'idée, Claude propose (§6).
- **L'écrémage de la V1 : en dernier.**

## 1. La règle : des cases et des piles
- ***Une case contient un seul type d'objet***, *jusqu'à une **pile** maximale qui dépend de l'objet : **plus c'est lourd ou encombrant, plus la pile est petite***.
- ***Pas de poids, pas de lenteur*** *: la seule limite est le nombre de cases. (C'est simple, et ça se voit d'un coup d'œil.)*
- ***Les objets fabriqués ne s'empilent pas*** *(un outil, une arme, une armure, un vêtement, un sac) : **une case chacun**, avec **son palier** (la couleur du cadre : bois, pierre, fer) et **son usure** (une barre, comme dans Minecraft).*
- ***Les mêmes règles pour les PNJ*** *(le principe de toujours) : **chaque PNJ a un inventaire**. Un marchand au gros sac plein, c'est un vrai butin ; **un assommé se fouille** (repris du MVP) ; un sac plein ramène le PNJ chez lui ou au marché.*

## 2. Les objets et leurs piles
### Les matières (récoltées)
| Objet | Qui le récolte | Pile |
|---|---|---|
| **bûche** (bois) | bûcheron | **5** |
| **pierre** | carrier | **5** |
| **minerai de fer** | mineur (à la pelle, dans les fosses) | **5** |
| **blé** (une gerbe) | fermier | **20** |
| **poisson** | pêcheur | 10 |
| **viande de mouton** | berger | 10 |
| **laine** | berger | 10 |
| **lin** | herboriste | 20 |
| **herbes** | herboriste (et les bandits de la forêt) | 20 |

### Ce qu'on transforme et ce qu'on mange
| Objet | D'où il vient | Pile |
|---|---|---|
| **farine** (un sac) | le meunier moud le blé | 10 |
| **pain** (farine + farine) | les cuisiniers (S3) | 10 |
| **plats** : poisson aux herbes, mouton aux herbes, pain au poisson, pain au mouton | les cuisiniers (S3) ; *chez soi, plus lentement* | 5 |
| **bière** | le tavernier (blé) | 5 |

*Le poisson et la viande crus se mangent, mais nourrissent moins (décidé) ; ils sont dans le sac comme le reste.*

### Les objets fabriqués (une case chacun, un palier, une usure)
| Famille | Objets | Qui les fait |
|---|---|---|
| **Les outils** (décidé : des outils pour chaque métier) | houe, faux (fermier) ; hache (bûcheron) ; pic (carrier) ; **pelle** (mineur : *les fosses se creusent à la pelle*) ; cisailles, houlette (berger) ; filet (pêcheur) ; serpe (herboriste) ; scie, marteau (outilleur, armurier) ; burin, truelle (constructeur) | l'outilleur (plaines) |
| **Les armes** | palier 1 : gourdin, arc ; palier 2 : lance, masse à tête de pierre ; palier 3 : épée | l'armurier (port) |
| **Les armures** | palier 1 : bouclier de bois ; palier 3 : cotte de mailles ; *palier 2 : à trouver (un bouclier cerclé de pierre ?)* | l'armurier (port) ; **elles demandent un vêtement** (le rembourrage, décidé) |
| **Les vêtements** | un vêtement (laine + lin) : *une armure légère* | le tisserand (montagnes) |
| **Les sacs** | §3 | le tisserand (montagnes) |

*Ne sont pas des objets : les maisons, les lieux de travail, les bateaux, la meule, le métier à tisser (ils appartiennent à un lieu, et s'améliorent sur place).*

### L'or et la poule
- ***Les œufs d'or*** *: **dans la bourse**, à part, sans case et sans limite (le HUD montre leur nombre). On se les fait voler comme le reste (un assommé se fouille).* *Autre idée, à choisir : des œufs qui prennent des cases (pile de 20) ; alors transporter un trésor demande un vrai sac, et ça se voit.*
- ***La poule*** *: **une case, pile de 1**. **Quand on la porte, elle caquette** (décidé : on l'entend de près). On peut la poser dans un coffre (alors elle est dans un lieu).*

## 3. Les sacs : plus de place
*L'idée : **sans sac, on n'a que ses poches** ; **chaque sac ajoute une rangée de cases**. Trois sacs, comme trois paliers (*le tissu, puis le tissu renforcé, puis une armature de bois*) :*

| | Ce qu'il faut | Cases en tout |
|---|---|---|
| **Les poches** (sans sac) | — | **6** (la ceinture) |
| **La besace** | lin | **12** |
| **Le sac** | lin + laine | **18** |
| **Le sac de marchand** (la hotte) | lin + laine + bois (l'armature) | **30** |

- ***Le gros sac des marchands*** *(décidé), c'est **le sac de marchand** ; **n'importe qui peut en acheter un*** *(chez le tisserand, ou à un marchand), ou le faire soi-même, lentement.*
- *Le joueur naufragé commence **avec ses poches** : la première besace est **un vrai premier objectif**.*
- *Ce que ça donne avec les piles : sans sac, **30 bûches** au plus ; avec un sac de marchand, **150 bûches, ou 600 gerbes de blé**. **Le blé voyage bien, la pierre et le fer mal** : c'est pour ça que le port et les montagnes ont besoin des marchands (et des grands sacs).*

## 4. Comment on s'en sert
- ***La ceinture*** *(les 6 premières cases, toujours visibles en bas de l'écran : le sac de la maquette du HUD) : on choisit une case avec les touches 1 à 6 ; **ce qu'on a choisi est dans la main** (un outil pour récolter, une arme pour se battre, un plat pour manger, la poule pour la montrer).*
- ***Ce qu'on porte sur soi*** *: **deux emplacements à part**, hors des cases : **le vêtement** et **l'armure** (une armure demande un vêtement dessous : décidé).*
- ***Ouvrir le sac*** *(touche I) : toutes les cases ; on range, on jette, on mange.*
- ***Fabriquer*** *: on ne pose pas les matières sur une grille (pas d'établi à la Minecraft) : **on choisit ce qu'on veut faire dans la liste de ce qu'on sait faire**, et il faut avoir les matières dans le sac. **Chez le spécialiste, c'est plus rapide** ; **chez soi, à la main, c'est plus lent** (décidé).*

## 5. Les autres rangements (la même grille)
- ***Le coffre de la maison*** *: **9 cases au stade 1, 18 au stade 2, 27 au stade 3**. C'est là qu'on garde son or et ses réserves ; **le voler est un vol** (S15).*
- ***Le stock d'un lieu de travail*** *: ce que l'artisan a fabriqué et pas encore vendu, ce que le cuisinier a cuisiné ; c'est ce qu'on lui achète.*
- ***Le butin d'une bande***, ***le trésor d'un royaume***, ***le coffre de la guilde*** *: des coffres comme les autres, avec beaucoup de cases.*

## 6. Où est la poule au départ ? (proposition)
*L'utilisateur n'a pas d'idée. Trois possibilités :*

| Idée | Comment | Pour | Contre |
|---|---|---|---|
| **A. Un prologue simulé** (*recommandé*) | **on place la poule chez un roi (les montagnes, la plus grosse garde), puis on fait tourner le monde, sans le joueur, pendant une à deux années (10 à 20 jours de jeu, en accéléré)** ; quand le naufragé arrive, la poule est **là où la simulation l'a laissée** | **tout est organique** : elle a peut-être déjà été vendue, volée, perdue dans un raid ; **les 500 œufs se sont répartis tout seuls, de manière logique** (décidé : « répartis de manière logique ») ; **chaque partie commence différemment** ; et c'est **le meilleur test de la simulation** (si le monde s'écroule pendant le prologue, on le voit) | il faut que la simulation tourne vite sans affichage (c'est prévu : `src/sim/` sans Phaser) |
| **B. Chez les bandits du lac** | ils viennent de la voler | un début très vivant : **les trois rois la veulent**, les ardoises affichent « ramener la poule » (un haut fait), **il faut chercher** (décidé : on ne sait pas où elle est chez des bandits) | un début écrit à la main (on voulait l'éviter) ; elle risque d'être reprise très vite |
| **C. Chez le roi des montagnes** | le plus fort la garde | simple, stable ; on regarde l'usure la faire bouger | un début calme, et toujours le même |

*Avis de Claude : **A**. Pour les premiers essais de code, on commence par **C** (c'est le point de départ de A) ; le prologue vient dès que la simulation tient debout.*

## 7. Ce qui est nouveau (à valider)
1. *Les piles (5 bûches, 5 pierres, 5 minerais, 20 gerbes…) ; pas de poids ; les objets fabriqués ne s'empilent pas (palier + usure).*
2. *Les PNJ ont le même inventaire (un assommé se fouille).*
3. *Le mineur travaille à **la pelle** (au lieu de la pioche), puisque les fosses se creusent à la pelle.*
4. *Les œufs dans la bourse, sans case ; ou bien des œufs qui prennent des cases (à choisir).*
5. *La poule : une case, elle caquette quand on la porte.*
6. *Les sacs : poches 6, besace 12, sac 18, sac de marchand 30 ; faits par le tisserand ; n'importe qui peut en avoir un.*
7. *La ceinture (1 à 6), le vêtement et l'armure à part, la fabrication par une liste (pas de grille).*
8. *Le coffre de la maison grandit avec le stade (9, 18, 27).*
9. *La poule au départ : le prologue simulé.*

## 8. Questions pour l'utilisateur
1. *Les piles et les sacs (6 / 12 / 18 / 30) : ça te va ?*
2. *Les œufs d'or : dans la bourse (sans case), ou dans des cases (pile de 20) ?*
3. *La fabrication par une liste plutôt qu'une grille à la Minecraft : d'accord ?*
4. *La poule au départ : le prologue simulé (A) ?*

## 9. Réponses de l'utilisateur (décidé)
1. **Les piles et les sacs (6 / 12 / 18 / 30) : validés.**
2. **Les œufs d'or ne sont pas des objets comme les autres** : **on peut en avoir autant qu'on veut dans sa bourse**, et **les coffres ont une case spéciale, sans limite**, pour eux.
3. **La fabrication par une liste : validée.** **Le mineur travaille à la pelle** (le marécage) : validé.
4. **Le prologue simulé : validé**, mais **on répartit d'abord nous-mêmes, de manière cohérente, les 500 œufs dans les bourses**, puis on fait tourner.
   - *Fait* : `pnj.json` (champ `oeufs` de chaque PNJ, liste `coffres`, objet `poule`) ; *330 œufs dans les bourses, selon la richesse (pauvre 1, modeste 1 à 2, aisé 3 à 4, riche 7 à 10, un roi 13 ; rien pour les moins de 14 ans, qui vivent chez leurs parents) ; 130 dans les trésors (plaines 45, montagnes 45, port 40) ; 25 au coffre de la guilde ; 5 dans le butin de chaque bande* ; le tableau est dans `pnj.md`.
5. **La poule** (précisions de l'utilisateur) :
   - **les marchands de la guilde refusent de l'acheter** ;
   - **qui l'obtient la possède**, et **le roi du royaume essaie de la racheter**, *jusqu'à aller négocier lui-même* ;
   - **l'usure touche tout le monde, bien plus vite selon qui l'on est** : **les rois la gardent le plus longtemps** ;
   - **le chef de bande ne négocie pas avec les siens : il la prend directement** ; **les bandits ne la perdent que par un raid** (le même principe qu'entre royaumes : **un royaume peut raider un camp**).
6. **La guerre** : **qui tombe est assommé neuf fois sur dix, et meurt une fois sur dix**, pour que la guerre ait un impact vraiment négatif. *C'est la seule exception à « pas de hasard sur les conséquences ».*

## 10. Après la relecture 2 (décidé)
- **Pas de caquètement** : la poule ne s'entend pas ; **on l'apprend en la voyant** (celui qui la tient l'emmène avec lui).
- **Les outils sont à la personne.**
- **Un objet de plus : la potion de soin**, vendue par l'herboriste (*des herbes ; pile de 5*). **Dormir soigne aussi tout le monde.**
