# Le noyau : les règles communes à tous les systèmes

> À lire avant tout travail sur le code. Presque tous les bugs de la V2 venaient d'une de ces règles oubliée par un système.

## 1. La présence (`src/sim/presence.ts`) : une règle pour tous
- **`peutAgir(h, t)`** : vivant, pas assommé, pas prisonnier. Pour **toute décision de vie** (se mettre en couple, migrer, monter sur le trône, ramasser la poule…). Liste : `quiPeuventAgir` (`societe/commun.ts`).
- **`present(h, t)`** : peut agir **et** n'est pas parti au loin pour une mission (`mission.loin` : un raid). Pour **tout ce qui demande quelqu'un sur place** : être payé, payer l'impôt, escorter, bâtir, prévenir un garde, donner à manger, recevoir sa paie.
- **`librePourUneMission(h, t)`** : présent, sans mission ni réaction en cours. **Une mission à la fois.**
- Le joueur : **`joueurPeutAgir(m)`** (`monde.ts`) : ni mort, ni assommé, ni endormi, ni occupé (fabriquer, attendre), ni prisonnier.

## 2. Le cerveau d'un PNJ (`decider`, `habitants.ts`) : un seul ordre de priorité
**réaction > mission (le devoir) > course > chantier > commande > journée.**
- **Réaction** (`vie.reaction`) : fuir, se battre, poursuivre, prévenir un garde. Passe avant tout.
- **Mission** (`vie.mission`, avec ses heures) : un raid, la tournée de l'impôt, la paie, une escorte. **Le devoir passe avant ses courses, sauf quand la faim presse.**
- **Course** (`eco.course`, toujours vers un stand tenu) : vendre, acheter à manger, se ravitailler, un outil, une épée à l'armurerie, aller chercher un héritage, demander à manger, les matières d'un chantier. **Une course se pose avec son heure de départ** (`eco.courseDepuis`) : sinon elle est abandonnée au pas suivant. Elle s'abandonne la nuit ou au bout de quelques heures (sauf pour manger quand on a faim).
- **Chantier** (`vie.chantier`) puis **commande** (`vie.commande`) : le travail du journalier embauché.
- **La journée** (`journee`) : dormir, manger, la louée, travailler, la soirée.
- Assommé ou prisonnier : il reste où il est (avant tout le reste).

## 3. Les places (`societe/places.ts`) : une seule façon d'entrer et de sortir
- **Prendre une place** : `prendrePlace` (PNJ) ou `donnerPlaceAuJoueur` (le joueur). On en prend le rôle, le grade, le lieu, le logement de fonction ; **on lâche sa commande et son chantier** (sauf ce qu'on porte encore pour un chantier : on le rapporte d'abord) ; on tient la boutique de sa place (`rattacher`).
- **Quitter sa place** : `quitterSaPlace` (redevenir journalier, rendre le logement, la place s'annonce).
- **Le joueur ne tient jamais deux places.** Quand c'est le joueur qui choisit pour une place (capitaine, roi…), personne ne la donne à sa place (`choisitLeJoueur`).

## 4. Rien à distance (décidé)
- **L'argent et les objets passent de main en main, sur place.** Pour payer quelqu'un, on va le voir (la paie) ; pour acheter, on va à la boutique ; ce qu'on porte pour un autre, on le porte vraiment.
- **Ce qu'on porte pour un autre ne se vend ni ne se range** (`pourUnAutre`, `economie.ts`) : une commande à livrer, les matières d'un chantier.
- **Ce qu'on porte pour le trésor** (`eco.pourTresor`) se dépose quand on passe au trésor (`deposerAuTresor`) : les œufs de la poule du roi, l'or d'une tombe sans héritier.
- **Les dépôts** (`depots.ts`) : des objets et des œufs posés en un lieu, à quelqu'un. **La tombe** (ce qu'un mort portait, là où il est tombé ; l'héritier vient le chercher) et **le coffre de la maison** (on y range ce qui ne sert pas ; à court d'argent, on y reprend de quoi vivre).
- *Encore à distance (provisoire)* : le reste de la caisse d'un chantier du roi retourne au trésor ; le marchand livre les commandes depuis la place du marché.

## 5. L'or ne se crée ni ne se perd
Tout l'or est quelque part : trésors, caisses, bourses, chantiers (et ce que portent leurs ouvriers), paie en route, dépôts (`ouEstLOr`). **Seule la poule en crée** (`economie.ponte` par jour). Les tests longs (`audit`, `vies`) vérifient le total : une fuite d'or est toujours un bug (souvent un objet `{ bourse: 0 }` jetable passé à une fonction qui y met de l'or).

## 6. Le temps et l'horloge de la journée
- Une journée = 10 minutes (`dureeJournee`) ; une semaine = 5 jours ; une année = `vie.anneeEnJours` jours. On naît à 10 ans, adulte à 20, vieux à 40, mort à 50.
- **Un pas** (`unPas`, `monde.ts`) : les habitants (`faireVivre`), l'économie (`vieEconomique`), la société (`vieSociale`), la loi, les embuscades, les arrestations, les combats entre PNJ, les raids, les soldats en guerre, les affaires de la poule, le combat du joueur.
- **Ce qui se passe à heure fixe** (une ligne par heure ; c'est ici qu'on fait « l'audit des journées ») :

| Heure | Quoi |
|---|---|
| 0 h | les fautes s'oublient (étoiles), les relations s'oublient un peu, les commandes échues reviennent, le revenu habituel se calcule |
| 5 h | la succession (un trône vide) |
| 6 h | le sommeil soigne ; la chaise musicale ; les naufragés ; la poule pond ; la réserve de la garde (tous les 5 jours) |
| 7 h | la paie part (le capitaine va au trésor) ; l'usure de la poule ; la louée commence (7 h-8 h) |
| 8 h | les embuscades décidées ; les raids lancés ; ceux qui partent faute de paie ; ceux que leur place ne nourrit plus |
| 9 h | la louée se règle (places, chantiers, commandes) ; maisons à vendre, enfants qui partent, migrations ; les bandits qui reviennent |
| 10 h | les propriétaires qui agrandissent ; le roi qui bâtit (tous les 5 jours) ; les rois qui rachètent la poule |
| 11 h / 12 h | l'humeur des rois ; la guerre ou la paix |
| 18 h | fin de la journée de travail (`journee.finTravail`) ; celui qui tient le comptoir d'une boutique reste jusqu'à 20 h (`journee.finBoutique`) |
| 19 h | la tournée de l'impôt part (tous les `economie.joursEntreImpots` jours), jusqu'à minuit |
| 20 h | la bière du soir à la taverne |
| 21 h | couples et naissances ; la misère (rejoindre une bande) |
| 22 h-2 h | les lits de la taverne (payés en arrivant) |

## 7. Le hasard et la sauvegarde
- Le hasard de la société est **déterministe** (`faireHasard`, son état est une donnée) : la même partie rejoue pareil. *À venir : une graine (seed) dont dépend le départ (qui tient la poule…).*
- **La sauvegarde** (`sauvegarde.ts`) écrit le monde tel quel (ses liens, Map, Set). Conséquence pour tout nouveau code : **l'état vit dans `Monde` en données simples** ; les fonctions (branchements entre modules) se refont au chargement (`brancher`, `brancherEtalDuJoueur`). Le test `sauvegarde` vérifie qu'un monde rechargé vit exactement comme l'original.

## 8. Les tests qui gardent le noyau
`npm test` (la non-régression, ~1 min 30 ; avant de pousser, avec `npm run typecheck`). **`tests/audit.test.ts`** vérifie les invariants sur 10 jours de guerre (`AUDIT_JOURS` pour plus) : nombres finis, or conservé, prisonniers, missions lointaines, réactions des morts, places et boutiques, trône, PNJ en panne. **`npm run test:longs`** (`tests/longs/`, à part) : l'économie sur 100 jours, la population sur 120 (`JOURS`, `VIES_JOURS=1000` pour plus). Les autres tests par système (voir les fiches).
