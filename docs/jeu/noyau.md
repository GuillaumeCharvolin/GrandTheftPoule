# Le noyau : les règles communes à tous les systèmes

> À lire avant tout travail sur le code. Presque tous les bugs venaient d'une règle commune oubliée par un système, ou écrite à part.
> **Le tronc commun** (déc. 2026) : une nouveauté se construit sur ces pièces ; si une rustine semble
> nécessaire (un cas particulier, un code à part), **on s'arrête et on demande à l'utilisateur**.

## 1. Le tronc commun : une pièce par idée
| L'idée | Où | La règle |
|---|---|---|
| **Une seule fiche** | `fiche.ts` | Le joueur et chaque PNJ ont la même fiche : sac, bourse, faim, forme, épée, points de vie, traits, étoiles, prison, fatigue, conjoint, hauts faits. Une règle « pour tous » lit la fiche, sans se demander si c'est le joueur. La faim (`avoirFaim`, `souffrirDeLaFaim`, `effetFaim`), la fatigue (`fatiguer`, `reposer`, `effetFatigue`) : les mêmes pour tous. |
| **Un seul cerveau** | `cerveau.ts` | Chaque chose qu'on fait a un **code** (`sorte` : dort, comptoir, combat, escorte…) ; **les règles lisent le code, jamais le texte affiché**. Une réaction se crée par `reagir`, une mission par `confier`. |
| **Une seule marche** | `marcher.ts`, `faireVivre` | Seule la marche des habitants déplace un PNJ. Une intention peut **suivre quelqu'un** (`suit` : un PNJ, le joueur, un monstre) : tout près, droit sur lui ; plus loin, un chemin recalculé seulement s'il s'est éloigné. **`arriveA`** dit qu'on est arrivé (au but, ou aussi près qu'on peut aller). Arrivé, **personne ne se tient exactement sur quelqu'un** (une place libre autour). Les monstres marchent avec les mêmes fonctions. |
| **Des actions communes** | `production.ts`, `combat.ts`… | Une formule de récolte (`recolteParHeure`) ; ce que le sol offre à la main (`RECOLTE_DU_SOL`, terrain.ts) ; une réaction aux coups (`reagirALAttaque` : surpris une fois, puis se défendre tant qu'on peut, puis fuir), qu'on soit frappé par un PNJ ou par le joueur ; acheter, vendre, livrer, manger : les mêmes fonctions. |
| **La touche E** | `ici.ts` | Une seule liste de ce qu'on peut faire ici ; la première action est celle de E, le texte en bas de l'écran l'annonce. |
| **L'agenda** | `REGLAGES.agenda`, `cEst` | Tous les rendez-vous de la journée (heure, tous les… jours) ; les plages d'une journée ordinaire (`REGLAGES.plages`, `dans`) ; les distances communes (`REGLAGES.portees` : en main propre, sur place, sur un point de vue). |
| **Les lieux** | `lieux.ts` | Tirés de la carte : les royaumes (les régions qui ont un siège), le siège (château, palais, salle du trône), la caserne (caserne, capitainerie), la taverne (taverne, auberge), les camps (les feux de camp) ; le comptoir n'a pas de roi (`aUnRoi`, `COMPTOIR`). |
| **Les capacités** | `capacites.ts` | Porter une épée, être payé par le trésor, être soldat, capitaine, roi, garde de base : définis une fois. |
| **Les mots** | `mots.ts` | « il » ou « elle » (`pronom`), l'accord (`accord`). |

## 2. La présence (`presence.ts`)
- **`peutAgir(h, t)`** : vivant, pas assommé, pas prisonnier. Pour **toute décision de vie** (se mettre en couple, migrer, monter sur le trône…). Liste : `quiPeuventAgir`.
- **`present(h, t)`** : peut agir **et** n'est pas parti au loin (`mission.loin` : un raid). Pour **tout ce qui demande quelqu'un sur place** : être payé, payer l'impôt, escorter, bâtir, prévenir un garde, donner à manger.
- **`librePourUneMission(h, t)`** : présent, sans mission ni réaction. **Une mission à la fois.**
- Le joueur : **`joueurPeutAgir(m)`** : ni mort, ni assommé, ni endormi, ni occupé, ni prisonnier. On ne parle qu'à quelqu'un d'éveillé et conscient.

## 3. L'ordre du cerveau (`decider`, `habitants.ts`)
**réaction > mission (le devoir) > course > chantier > commande > journée.** Assommé ou prisonnier : il reste où il est (avant tout).
- **Réaction** : fuir, se battre, poursuivre, prévenir un garde, surpris, barrer la route (une bande). **Un témoin pris dans une bagarre prévient après.**
- **Mission** (avec ses heures) : un raid, l'impôt, une escorte, une embuscade. **Le devoir passe avant ses courses, sauf quand la faim presse.**
- **Course** (`courses.ts`, toujours vers un stand tenu) : vendre, acheter à manger, se ravitailler, un outil, une épée, un héritage, demander à manger, les matières d'un chantier. Posée avec son heure (`eco.courseDepuis`), abandonnée la nuit ou au bout de quelques heures.
- **Chantier** puis **commande** : le travail du journalier embauché. **La journée** (`journee`) : dormir, manger, la louée, travailler, la soirée.

## 4. Les places (`societe/places.ts`) : une seule façon d'entrer et de sortir
- **Prendre une place** : `prendrePlace` (PNJ) ou `donnerPlaceAuJoueur`. On en prend le rôle, le grade, le logement ; on lâche sa commande et son chantier ; on tient la boutique de sa place (`rattacher`).
- **Quitter sa place** : `quitterSaPlace`. **Le joueur ne tient jamais deux places** ; quand c'est lui qui choisit (capitaine, roi…), personne ne choisit à sa place (`choisitLeJoueur`).

## 5. Rien à distance (décidé)
- **L'argent et les objets passent de main en main, sur place** (`REGLAGES.portees.mainPropre`) : le péage d'une bande, une escorte payée, prévenir un garde.
- **Ce qu'on porte pour un autre ne se vend ni ne se range** (`pourUnAutre`) ; **ce qu'on porte pour le trésor** (`eco.pourTresor`) se dépose en passant au trésor.
- **Les dépôts** (`depots.ts`) : la tombe (l'héritier vient la chercher) et le coffre de la maison.
- *Encore à distance (provisoire)* : le reste de la caisse d'un chantier du roi retourne au trésor ; le marchand livre les commandes depuis la place du marché ; acheter une maison ou une place (l'or va au trésor).

## 6. L'or ne se crée ni ne se perd
Tout l'or est quelque part : trésors, caisses, bourses, chantiers, coffres des camps, ce qu'on porte pour un coffre, dépôts (`ouEstLOr`). **Seule la poule en crée.** Les tests vérifient le total : une fuite d'or est toujours un bug.

## 7. Le temps
- Une journée = 10 minutes (`dureeJournee`) ; une année = `vie.anneeEnJours` jours. On naît à 10 ans, adulte à 20, vieux à 40, mort à 50.
- **Un pas** (`unPas`, `monde.ts`) : les habitants, l'économie, la société, la loi, les embuscades, les combats, les monstres, les raids, la poule, le joueur.
- **Les rendez-vous de la journée** : `REGLAGES.agenda` (la louée à 9 h, l'impôt à 19 h tous les cinq jours, les embuscades tous les deux jours…) ; les plages d'une journée ordinaire : `REGLAGES.plages`.

## 8. Le hasard et la sauvegarde
- **La graine** (`creerMonde(graine)`) : le départ change d'une partie à l'autre (la poule chez l'un des rois, les fortunes, le hasard). Sans graine, l'île des tests.
- Le hasard de la société est **déterministe** (`faireHasard`) : la même partie rejoue pareil.
- **La sauvegarde** écrit le monde tel quel ; **l'état vit dans `Monde` en données simples** ; les branchements se refont au chargement. Un test vérifie que **chaque champ du monde est sauvé** (`CLES`) ou exclu exprès (`NON_SAUVES`), et qu'un monde rechargé vit exactement comme l'original. **Les chemins gardés en mémoire se rendent toujours en copie** (sinon, celui qui marche dessus les vide).

## 9. Les tests qui gardent le noyau
`npm test` (la non-régression, ~1 min 40 ; avec `npm run typecheck` ; `npm run test:tout` ajoute les tests lents, dont ces dix jours de guerre). **`tests/audit.test.ts`** : les invariants sur 10 jours de guerre (`AUDIT_JOURS` pour plus), **et sur deux autres graines** (quatre jours) ; **`tests/tronc.test.ts`** : les règles communes (caché dans un buisson, parler, l'alerte, la fatigue, la famine, l'estimation du travail). **`npm run test:longs`** : l'économie sur 100 jours, la population sur 120. **Vérifier qu'un ménage ne change rien** : comparer l'île simulée dix jours avant et après (l'empreinte des positions, bourses, activités et journaux).
