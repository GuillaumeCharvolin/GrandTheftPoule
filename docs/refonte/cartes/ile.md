# L'île

> **Comment on travaille la carte** (décision : Excalidraw n'est pas pratique) : l'utilisateur **décrit** en mots ; Claude met à jour les données `ile.json` (lieux, zones, rivières, routes, en coordonnées de 0 à 100) et **redessine** avec `node scripts/carte-ile.mjs` → `ile.png` (et `ile.svg`). Les mêmes données serviront à construire la carte du jeu.
> Versions : croquis n° 1 de l'utilisateur (`ile-croquis-1.webp`, Excalidraw) → version 2 dessinée par Claude (`ile.png`).

Transcription du croquis n° 1 (à corriger) :

## Forme
Une île **ronde**, entourée par la mer.

## Les lieux
| Où | Quoi | Ce que dit le croquis |
|---|---|---|
| Nord | **Royaume des montagnes** (massif montagneux) | Beaucoup de gardes, axé sur l'armée, bâtiments défensifs, murailles. Une grande rivière **coupe la ville en deux**. La **salle du trône est creusée dans la montagne**, son entrée entre **deux cascades**. Ressources : **pierre, moutons** (prairies à droite et à gauche dans la montagne). Les **meilleurs constructeurs**. |
| Ouest / sud-ouest (côte) | **Royaume portuaire** | Identité portuaire. Peu de gardes, mais très bien équipés. Ressources : **poisson, minerai**. Les **meilleurs armuriers / forgerons**. |
| Sud-est | **Royaume des plaines** | Très grand, beaucoup de fermiers. Ressources : **bois, blé**. Les **meilleurs outilleurs** de l'île. Le **château est sur une presqu'île**, avec un **pont-levis** pour y accéder. Les fermiers vivent le long de la deuxième rivière, très nombreux. |
| Centre-ouest | **Marécage** | Le royaume portuaire y extrait son minerai. |
| Nord-est | **Petit massif montagneux** | La deuxième rivière y prend sa source. Un **camp de brigands**. |
| Ouest | **Grande forêt** | Un **camp de bandits**. |
| Sud | **Grande forêt** | Un **camp de bandits**. |

## L'eau et les passages
- **La grande rivière** descend des montagnes (nord), traverse la ville des montagnes, file vers le sud jusqu'au centre, puis vers l'ouest jusqu'à la mer, près du royaume portuaire.
- **La deuxième rivière** descend du petit massif (nord-est), longe les fermes des plaines (**aménagements, pont, moulins**), puis rejoint la grande rivière au centre-sud.
- **Les ponts** : un **pont au centre** (sur la grande rivière, au-dessus du confluent), un **pont près du royaume portuaire** (vers l'embouchure), le **pont-levis** du château des plaines, et le pont des moulins sur la deuxième rivière.

## Différences avec le GDD (à confirmer)
- Le GDD donnait la **forge** à la Montagne et la **bâtisse** au Marais ; le croquis donne la **construction à la Montagne** et la **forge au royaume portuaire**. Le Marais devient un lieu d'extraction du port, pas un royaume.
- Les Plaines gagnent les **outilleurs** (le GDD leur donnait cuisine et herboristerie).
- **Trois camps de bandits** (les deux forêts, le petit massif) au lieu de deux bandes.

## Questions ouvertes
Voir `../02-monde.md`.
