# La poule aux œufs d'or, la cour

**Code** : `poule.ts` (la poule : ponte, usure, vente, rachat, abandon, vol, la voir), `cour.ts` (hauts faits, adoubement, mariage ; le vote : `nominations`, `societe/places.ts`) ; la ponte : `economie.ts`.
**Réglages** : `economie.ponte`, `poule` (valeur, offre d'un roi, acceptation, récompense, usure, abandon), `cour.pourMariage`, `relations.paliers`.

## La poule
- **Unique**, elle **pond chaque matin chez qui la tient** (la seule source d'or de l'île) : un roi la garde au château et met les œufs de côté pour le trésor (il les y dépose dès qu'il peut) ; le joueur, dans sa bourse ; les autres, dans leur bourse. Abandonnée, elle pond dans le tas.
- **Elle appartient à qui la tient** : on peut la porter (elle prend une case), la voler (de dos, V), la vendre, la donner. Celui qui la tient l'emporte avec lui (sauf un roi : au château) ; **on l'apprend par les yeux** : un garde qui la voit le dit à son roi.
- **L'usure** (décidé : « un concept de jeu, une stat qui monte tant que ça dure ») : celle de **celui qui la tient**, bien plus vite selon qui l'on est (un roi la garde longtemps, un marchand très peu). **Usé, il va la vendre à pied** au plus offrant (un roi, qui paie de son trésor, chez lui ; sinon un marchand, de sa bourse ; jamais la guilde). **À bout, il l'abandonne** là où il est : un tas que le premier qui passe ramasse (pas celui qui l'a laissée).
- **La convoitise** : le roi du royaume où elle est essaie de la racheter, **jusqu'à aller négocier lui-même** (il prend l'argent au trésor) ; on accepte une belle offre, ou si l'on est un peu usé. Le chef de bande la prend aux siens (il ne négocie pas).
- **Un roi qui l'a perdue** la cherche : « retrouver la poule » sur l'ardoise ; **la lui rendre est un haut fait** (et une récompense).
- Dans la guerre : voir `guerre.md` (ce qui fâche les rois, le raid qui la vise, qui la tient veut la paix, celui qui la portait la perd en tombant).
- **Au départ, la poule est chez l'un des trois rois, selon la graine de la partie** (décidé, à la place du prologue).

## La cour
- **Les hauts faits** : retrouver la poule, vaincre un chef de bande.
- **L'adoubement** : **un haut fait et l'appréciation du roi** (au moins « ami ») → **anobli**, et chevalier (une place libre, sinon une nouvelle). Un noble n'a plus besoin de haut fait. Les PNJ nobles : le roi les nomme chevaliers quand il y a une place (`pouvoir.md`). Le joueur roi adoube lui-même. **Devenir roi, par n'importe quel chemin** (le vote, la triche), est un haut fait.
- **Le mariage** : deux personnes seules qui s'aiment beaucoup (`pourMariage`), et une maison (la famille suit la maison). *Décidé : seulement un homme et une femme.*
- **Le vote** (5 h, quand le trône est vide ; décidé, 24/12) : **les nobles, les chevaliers et l'intendant choisissent un noble** (traits, avis moyen de ceux qui votent, un peu de hasard) ; son enfant et son conjoint ont un avantage, pas un droit : un enfant détesté perd. Seul peut l'être qui peut agir (pas un prisonnier, ni le joueur banni). Être l'enfant ou le conjoint du roi n'est pas un rôle. Les chemins vers le trône : se faire anoblir puis apprécier de la cour, le mariage (un avantage, si l'on est noble), être l'élu du village **quand il n'y a plus de cour** (les gens de métier votent, l'élu est anobli), la force (un meurtre vu, c'est le bannissement), **la capture du roi dans un raid** (il perd sa couronne).

## Tests
`tests/poule.test.ts` (chez le roi, elle pond au trésor ; volée, pour le joueur ; rendue, un haut fait ; l'usure du marchand et du bandit ; l'adoubement et le favori), `tests/audit.test.ts` (vendue à pied, abandonnée, ramassée ; le roi capturé perd sa couronne).
