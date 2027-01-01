# La guerre et les alliances

**Code** : `guerre.ts` (l'humeur des rois, la déclaration, l'usure, la paix, les raids, les soldats qui attaquent à vue, les prisonniers, le roi capturé), `combat.ts` (les coups), `ordres.ts` (le joueur roi ou capitaine).
**Réglages** : `guerre` (mort dans un raid, ce qui fâche les rois, haine, alliance, trêve, raids, buts, prisons, usure, endurance, embuscades avant un raid de camp).
**Principe** : pas de bataille simulée ; des personnages qui appliquent leurs règles habituelles, en plus grand.

## Ce qui fâche les rois (11 h, chaque jour)
Les rois s'apprécient ou non (le graphe des relations). **La poule prise** par un autre royaume : le roi qui l'a perdue en veut à celui qui la tient. **La jalousie** : le royaume bien plus riche que les autres (son trésor, la poule) ; les deux autres se rapprochent (une alliance).

## Déclarer la guerre, faire la paix (12 h)
- **Déclarer** : un roi (pas le joueur : il décide lui-même) qui en déteste un autre (`haine`), si ses soldats et ceux de ses alliés sont plus nombreux. Ses alliés (ceux qu'il apprécie, `alliance`) entrent en guerre avec lui.
- **L'état de guerre** : les soldats attaquent à vue les gens de l'ennemi chez eux ; **on ne va plus commercer chez l'ennemi** ; frapper un ennemi n'est pas un crime.
- **L'usure de guerre** (décidé, comme l'usure de la poule) : chaque jour, chaque mort ou prisonnier de son camp, son trésor pillé, un lieu cassé, et surtout son roi pris. **Un roi veut la paix** quand l'usure atteint son endurance (selon ses traits : courageux, peureux, ambitieux), **ou quand il tient la poule** (il n'a plus rien à gagner) ; le joueur roi le dit à son capitaine. **Quand les deux la veulent, c'est la paix** : les prisonniers rentrent, les troupes reviennent, une **trêve**. **Pas de rançon ni de tribut** (décidé, pour l'instant).

## Les raids (8 h)
- **Le rassemblement** : la troupe se réunit d'abord au château (au plus une heure), puis part ensemble. **L'ordre dit avant combien partiraient** (`troupePossible`).
- **Le capitaine envoie une troupe** (tous les `raidTousLes` jours de guerre, s'il est le plus fort avec ses alliés) : une part de ses **soldats** (la garde et les chevaliers, qui ont la défense du royaume pour charge), libres pour une mission. Le joueur capitaine ou roi décide lui-même.
- **Sans capitaine** (mort, prisonnier), un royaume n'envoie personne tant que le roi n'en a pas nommé un (décidé, 24/12).
- **Les buts** : la poule, piller le trésor (`pillage` au plus), **casser un lieu** (il perd un palier ; le roi le répare par un chantier), capturer le roi ; ou **un camp de bandits** (s'il tient la poule, ou si les gens du royaume y ont été trop souvent attaqués).
- La troupe va au but **groupée** (T31 : le premier — le capitaine, sinon le plus fort — mène ; les autres le suivent ; il attend ceux qui sont à plus de `guerre.groupe`) (ceux qui sont rentrés reprennent leur journée : le raid ne les rappelle plus) (`mission.loin` : elle n'est plus « présente » chez elle) ; **les défenseurs se jettent sur elle** ; **les habitants qui la voient courent prévenir un garde** (la règle commune, comme pour un crime ou un monstre), puis se mettent à l'abri ; **le garde prévenu y court et crie « aux armes ! »** : ceux qui défendent le royaume (**qui porte l'épée : la garde et les nobles, sauf le roi**) et l'entendent (`portees.cri`) accourent ; arrivés, ils voient l'ennemi, se battent et crient à leur tour (la défense se rassemble de proche en proche, rien à distance) ; elle bat en retraite si elle fond, ou au bout de `dureeRaid` heures ; **rentrée, elle dépose au trésor ce qu'elle a pris** (la poule va au roi).
- **Les soldats attaquent à vue** (« même avec un objectif ») : un garde en guerre, un membre d'un raid, un bandit dont le camp est attaqué, et (T31) qui défend son royaume d'un raid se jette sur l'ennemi le plus proche qu'il voit (à la portée de sa vue : loin du haut d'une tour, T32), sent tout près, ou entend se battre.
- *Corrigé (déc. 2026)* : celui qui accomplissait le but comptait aussitôt comme rentré, sur place : l'or pillé arrivait au trésor de son royaume à distance.

## Qui tombe
- Dans un raid : **mort une fois sur dix** ; sinon **prisonnier** : **celui qui l'a pris l'emmène au cachot** (le prisonnier le suit ; si l'escorte tombe en route, il est délivré : `escortes`), au cachot de ceux qui l'ont pris (au plus `joursPrison` jours ; la paix le libère ; relâché, un sauf-conduit pour rentrer). Celui qui portait la poule la perd. **Un roi capturé perd sa couronne** (il redevient chevalier ; la cour vote) ; le joueur aussi.
- Le joueur pris : il tombe, son preneur le porte jusqu'à son cachot (`cachot.ts`), il se réveille dans la cellule et y dort jusqu'à sa sortie (N) ; mort dans un raid : « recommencer la journée ».

## Retours V2 (décidé, à faire)
- *Connu* : les guerres viennent tous les ~80 jours (visé : 20 à 30) ; qui tient la poule entasse l'or (à reprendre avec l'économie).

## Tests
`tests/guerre.test.ts` (la haine mène à la guerre ; les raids partent, se battent, prennent, rentrent), `tests/audit.test.ts` (10 jours de guerre sans rien casser ; le joueur roi capturé ; une sauvegarde en pleine guerre), `tests/ordres.test.ts`.
