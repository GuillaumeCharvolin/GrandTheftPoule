# L'île

> **Comment on travaille la carte** (décision : Excalidraw n'est pas pratique) : l'utilisateur **décrit** en mots ; Claude met à jour les données `ile.json` (lieux, zones, rivières, chemins, en coordonnées de 0 à 100) et **redessine** avec `node scripts/carte-ile.mjs` → `ile.png` (et `ile.svg`). Les mêmes données serviront à construire la carte du jeu.
> **Sous-cartes** (idée de l'utilisateur) : chaque royaume, forêt, hameau pourra avoir sa propre carte détaillée, avec le même procédé (`node scripts/carte-ile.mjs <fichier>.json`).
> Versions : croquis n° 1 de l'utilisateur (`ile-croquis-1.webp`) → version 2 (transcription) → **version 3** (descriptions de l'utilisateur, ci-dessous).

## Forme
Une île **ronde**. Pas de plage le long des deux grandes forêts : des **rochers** (on ne contourne pas une forêt par la mer). Une **crique** à l'ouest (le port), une **presqu'île** à l'est (le château des plaines), la **plage d'arrivée** au sud-est.

## Les trois royaumes
| Royaume | Où | Ce qu'il est |
|---|---|---|
| **Les plaines** — **le premier royaume du joueur** | Est et sud-est | Très grand, beaucoup de fermiers. D'ouest en est : les **moulins et les champs de blé** le long de la rivière des moulins, puis la **petite ville** (plus dense) juste avant le château, puis la **presqu'île** et le **château**, avec un **pont-levis**. Bois, blé ; les meilleurs outilleurs. Toute la rivière des moulins est à lui : **pas une zone de conflit**. |
| **Le port** | Ouest | Bâti **tout autour d'une crique** creusée dans la côte. **Pas de château** : le **trône est sur le plus grand navire**, au milieu de la crique. Peu de gardes mais très bien équipés. Poisson, fer ; les meilleurs forgerons et armuriers. La rivière se jette dans la crique, au sud de la ville. |
| **Les montagnes** | Nord | Beaucoup de gardes, murailles, armée. La ville est **à cheval sur la rivière** : on passe d'une rive à l'autre par la ville. La **salle du trône** est creusée dans la montagne, entrée entre **deux cascades**. Pierre, moutons ; les meilleurs bâtisseurs. |

## Les hameaux
- **Montagnes** : deux hameaux de bergers, **un à l'ouest, un à l'est** de la ville (dans les prairies).
- **Plaines** : le **hameau des moulins** (fermiers et meuniers), au nord de la ville.
- **Port** : le **hameau du fer**, dans le marécage (extraction du fer), tout près de la ville.

## La nature
- **Forêt du nord** (entre le port et les montagnes) : des collines assez plates autour d'un **lac de volcan** ; le camp des bandits est autour du lac.
- **Forêt noire** (au sud) : **très dense et très longue**, du confluent jusqu'aux plaines ; bordée de rochers côté mer.
- **Marécage** : entre le port et le centre ; le port y extrait son fer.
- **Petit massif** (nord-est) : la rivière des moulins y prend sa source.

## L'eau et les ponts
- **Grande rivière** : descend des deux cascades de la salle du trône, traverse la ville des montagnes, descend au centre (**pont central**) jusqu'au confluent.
- **Rivière des moulins** (nom provisoire) : descend du petit massif, passe par **trois ponts, chacun avec son moulin**, puis file vers l'ouest jusqu'au confluent.
- **Après le confluent**, la rivière se jette dans la crique du port. Le **pont du confluent** n'appartient **à personne**.

## Les trois camps de bandits (chacun sa personnalité)
- **Les bandits du lac** : autour du lac du volcan, **pêcheurs**.
- **Les bandits de la forêt** : dans la forêt noire, purement forestiers.
- **Les bandits des montagnes** : dans le petit massif, près de la source.

## Les chemins
1. **Port ↔ plaines par le sud** : le pont du confluent, puis la traversée de la forêt noire.
2. **Port ↔ plaines par le centre** : le marécage, le pont central, puis un pont-moulin.
3. **Port ↔ montagnes par la forêt du nord**, en passant près du lac (et de ses bandits).
4. **Port ↔ montagnes par le marécage**, en remontant la grande rivière.
5. **Plaines ↔ montagnes** : un pont-moulin, puis on remonte en passant près de la source et des bandits des montagnes.
6. **Plage d'arrivée ↔ ville des plaines.**

## Choix de Claude (à corriger si besoin)
- Le nom « rivière des moulins », « forêt du nord », « hameau du fer / des moulins / de l'ouest / de l'est » : provisoires.
- Le pont-moulin du chemin 2 (celui du milieu) et celui du chemin 5 (le plus au nord).
- La ville des plaines est sur la rive est de la rivière des moulins : depuis la plage, on y va sans traverser de rivière.

## Version 4
- **Les forêts, les bois et les ponts n'appartiennent à personne**, sauf un pont dans une ville ou à côté (pont de la ville des montagnes, ponts-moulins et pont-levis des plaines).
- **Deux bois** au centre, à côté des fermes des plaines : le bois des plaines y est coupé (le bois manquait aux plaines).
- **Un micro-village marchand** au carrefour du centre (les chemins 2 et 4 y passent) ; son utilité viendra plus tard.

## Questions ouvertes
- Le rôle du village marchand.
- Les sous-cartes : l'intérieur de chaque ville, hameau et forêt.

## Les sous-cartes (n° 1, générées par Claude, à commenter)
> L'utilisateur a laissé une grande liberté : « je te laisse générer et je ferai des commentaires ».
- **Le procédé** : une sous-carte est **un zoom de l'île dans les mêmes coordonnées** (`plaines.json`, `port.json`, `montagnes.json`, `comptoir.json`) ; chaque bâtiment renvoie à une maison ou un lieu de travail de `contenu/pnj.json`. **Le même script** les dessine (`node scripts/carte-ile.mjs docs/refonte/cartes/plaines.json`), avec un panneau **« qui habite et travaille où »** et des **vérifications** (tout est placé, rien dans l'eau ni sur une rivière, rien ne se chevauche).
- **Les plaines** : le hameau des moulins sur la rive est ; les six champs sur la rive ouest (les fermiers traversent par les ponts des moulins) ; les bûcherons à l'orée du bois ; la petite ville serrée autour de sa place (taverne, caserne, atelier de l'outilleur), juste avant le pont-levis.
- **Le port** : la ville fait le tour de la crique par le nord (rue du quai, herboristerie à l'ouest, capitainerie et taverne au nord) ; le quai, les barques et le grand navire-trône dans la crique ; le quartier de la forge à l'est, de l'autre côté du chemin 1 ; le hameau du fer dans le marécage.
- **Les montagnes** : la ville fortifiée (quatre portes) à cheval sur la rivière ; caserne, constructeurs à l'ouest ; taverne, marché, tissage à l'est ; la salle du trône par la porte nord ; un hameau de bergers et sa bergerie de chaque côté ; la carrière au sud-ouest.
- **Le comptoir** : l'auberge, la halle de la guilde (son coffre), le marché neutre, les maisons des marchands, au croisement des chemins 2 et 4.


## Les sous-cartes (n° 2, après les retours de l'utilisateur)
- **Les plaines** : les bûcherons dans le bois des plaines (au nord de la rivière, plus près du village) ; le château et la ville remontés pour rejoindre le hameau des moulins ; **une vraie presqu'île**, avec la cour du château (la caserne, une maison noble) derrière des douves et le pont-levis ; **la taverne au pied du pont-levis** ; **un petit mur en amont** protège une partie de la ville.
- **Le port** : **un grand quai de bois au nord de la crique**, qui empiète sur l'eau, chaque bateau à sa place entre deux pontons (c'est là qu'on améliore les bateaux) ; **le palais flottant** (la salle du trône sur un ponton), relié au quai par une passerelle ; **deux tours de guet**, chacune au bord d'un chemin pour que les gardes y aillent à pied : au nord de l'entrée de la crique, et à l'entrée de la ville côté marais (corrigé : celle du sud était coupée de la ville par le chenal) ; **les fosses de minerai** du marécage (extraction médiévale, à la pelle, une parcelle par famille ; pas une mine commune) ; l'entrée de la crique est ouverte sur la mer.
- **Les montagnes** : **peu de murailles**, la roche fait le reste ; un mur devant la ville, de part et d'autre de la rivière, et sur les deux flancs ; quatre portes. Le reste ne change pas.
- **Le comptoir** : **adossé à la grande rivière**, ceint d'**une muraille épaisse** ; une seule porte, à l'ouest ; **le marché devant la porte** (la partie la plus accessible) ; la halle et son coffre au fond, contre la rivière.
- **L'identité visuelle** (proposition, en réponse à « le village manque d'identité ») : **les toits ont la couleur du royaume** (chaume dans les plaines, bois goudronné au port, lauze dans les montagnes) ; **les murs montrent le stade** de la maison (bois, pierre, pierre et fer).
- **Les maisons** (remarque de l'utilisateur) : au-delà des toits, **l'extérieur de la maison changera selon son palier** ; ce sera à faire avec le graphisme.

## Les camps de bandits (sous-cartes n° 1)
> Ce que l'utilisateur a demandé : le camp des montagnes dort dans **des grottes** ; le camp du lac dort **sur ses bateaux et sous des tentes**, avec **un petit port** ; le camp de la forêt dort **sous des tentes et, pour certains, dans des cabanes dans les arbres**.
- **Le principe commun** (proposition de Claude) : chaque camp a **un feu** (on y mange, on y décide), **un endroit pour dormir par bandit** (le panneau dit qui dort où), **le butin de la bande** (chez le chef), **un poste de guet** qui voit le chemin le plus proche, et **deux lieux d'embuscade** sur ce chemin. Le camp est **à environ 1 min du chemin** : on ne tombe pas dessus par hasard ; on y va par un sentier.
- **Le camp du lac** (`camp-lac.json`) : un seul camp, sur la rive nord du lac (les trois petits camps de la carte de l'île n'en font plus qu'un) ; des tentes dans une clairière, **un petit port de bois**, trois bateaux où l'on dort ; **le butin est à bord du bateau de la cheffe**, ancré au bout du port (pour le voler : une barque, ou nager) ; un séchoir à poisson ; le guet sur la crête voit le chemin 3.
- **Le camp des montagnes** (`camp-montagne.json`) : **des grottes** au-dessus de la source de la rivière des moulins ; le chef dans la plus profonde, **avec le butin** ; le lieutenant a la sienne ; les autres dorment ensemble dans la grande caverne ; des pâtures pour les moutons ; le guet sur un éperon voit tout le chemin 5.
- **Le camp de la forêt** (`camp-foret.json`) : une clairière cachée au sud du chemin 1 ; **des tentes** pour les jeunes, **des cabanes dans les arbres** pour le chef, le lieutenant et Bertrade ; **le butin dans la cabane du chef** (on remonte l'échelle de corde la nuit) ; deux coins d'herbes ; le guet dans un grand chêne.

## La nature des chemins dans les forêts (proposition)
- **Le chemin 1 dans la forêt noire** : **une piste étroite et sinueuse sous un couvert épais** ; **on y voit mal, comme au crépuscule** (on réutilise la vue réduite de la nuit, déjà dans le MVP) ; **deux clairières** coupent la piste : on y voit loin, et c'est là que la bande s'embusque. *Hors de la piste, la forêt est très dense : on passe, mais lentement.*
- **Le chemin 3 dans la forêt du nord** : **un chemin de collines**, plus large et plus clair ; **on voit loin sur les crêtes, mal dans les creux** (c'est là qu'on s'embusque) ; il longe le lac.
