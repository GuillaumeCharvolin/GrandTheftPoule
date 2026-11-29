# Architecture du code

> Document court, à garder à jour quand la structure change.

## Principe

**La simulation est séparée de l'affichage.**

- `src/sim/` : toute la logique du jeu, en TypeScript pur. **Aucune dépendance à Phaser.** Elle avance par pas de temps fixes et peut tourner sans écran (tests, simulation accélérée de plusieurs jours).
- `src/game/` : l'affichage et les entrées clavier, avec Phaser. Il lit l'état de la simulation et le dessine ; il envoie les intentions du joueur à la simulation.
- `src/data/` : le contenu (carte du village, habitants et leurs attributs, lieux, objets) et `tuning.ts`, **tous les réglages chiffrés** (probabilités, opinions, seuils). Modifier le village ou l'équilibre = modifier ces fichiers, pas le code.

```
 clavier ─▶ game/ (Phaser) ──intentions──▶ sim/ (logique pure) ◀── data/ (contenu)
                 ▲                              │
                 └────────── état du monde ─────┘
```

## Modules de la simulation

| Module | Rôle |
|---|---|
| `time.ts` | Horloge : 1 journée = 600 s réelles, semaine de 5 jours, phases (aube, journée, soir, nuit). |
| `map.ts` | Grille de tuiles (marchable ou non), lecture de la carte ASCII, calcul de chemin (A*). |
| `character.ts` | Un personnage (joueur, PNJ ou Joker) : position, orientation, classe, rang, maison, PV, inventaire, tenue… |
| `roles.ts` | Le schedule de chaque rôle, avec ses bifurcations (au hasard ou conditionnelles). Il ne cite que des attributs (« sa » maison, « son » travail). |
| `missions.ts` | Les charges actives (collecteur, capitaine, messager, roi) : déclencheurs horaires, missions par étapes, demandes. |
| `memory.ts` | Faits (vus / entendus), rumeurs entre PNJ, silence par affection, rapports aux supérieurs, découverte des corps, attentes (disparitions). |
| `justice.ts` | Statut légal (recherché, sanction), jugement (garde témoin, capitaine, réunion du jour 4), sommation, amende, cachot, exécution. |
| `talk.ts` | Parler : demander (rumeur, avis), dire (vanter, médire, un fait vrai ou faux), proposer (or, objet, aide, achat), actions dédiées aux charges du joueur. |
| `throne.ts` | Le trône : trésor (paie des gardes, dépenses), lettres de paix et menace de guerre, vote des nobles, coup d'État, grève de l'impôt et révolte du peuple, couronnement. |
| `buildings.ts` | Les bâtiments et leurs portes (fermées si personne d'éveillé à l'intérieur, et la nuit). |
| `evidence.ts` | Les preuves : signatures des crimes, vols remarqués, objets glissés, poches vidées, indices, dénonciation et fouille. |
| `facts.ts` | **Le registre des faits** : pour chaque type de fait, auteur, victime, culpabilité, sanction, intérêt, effet sur l'opinion, signature, mort apprise, et la phrase (selon qui parle et à qui). Ajouter un type de fait = ajouter une fiche ici. |
| `intentions.ts` | **La pile d'intentions** des PNJ (priorités) ; seul endroit qui fait entrer ou sortir d'un mode (fuite, combat, arrestation). |
| `calendar.ts` | Ce qui se passe à chaque rendez-vous du calendrier ; le calendrier lui-même est dans `src/data/calendar.ts`. |
| `charges.ts` | Les charges (roi, capitaine, collecteur, messager), leurs insignes, et le calcul du rang (réel et perçu). |
| `social.ts` | Opinions (point de départ, saturation, oubli) et réponse aux demandes. |
| `npc.ts` | Le « cerveau » des PNJ : priorités (fuite/combat > demande > mission > schedule), aller voir et interpeller quelqu'un, réactions à ce qu'ils voient. |
| `world.ts` | L'état complet du monde et la boucle `step(dt)`. La sauvegarde prend automatiquement tous les champs (sauf une courte liste de champs calculés). |
| `rng.ts` | Hasard reproductible (graine), pour rejouer exactement une partie dans les tests. |
| `items.ts` | Les objets : au sol, portés, ou coffres ; propriétaire de chaque objet. |
| `actions.ts` | Les verbes (prendre, poser, attaquer, acheter/vendre) et les événements qu'ils produisent. Le crime (vol, meurtre…) est déduit de l'objet et du contexte. |
| `perception.ts` | Qui voit quoi : champ de vision, nuit, murs, sommeil ; coup dans le dos. |

À venir (incréments suivants) : `joker.ts` (IA par objectif).

## Incréments prévus pour le MVP

1. ✅ **Le village vivant** : carte, horloge, 20 PNJ qui suivent leurs routines et la semaine ; le joueur se promène.
2. ✅ **Les verbes et les témoins** : prendre, poser, attaquer, acheter ; qui voit quoi ; réactions (fuite, combat) ; dîner du roi et succession ; mort du joueur.
3a. ✅ **Rôles et demandes** : attributs, schedules de rôle à bifurcations, opinions, demandes entre PNJ (et au joueur), collecte de l'impôt avec escorte, messager et lettre, capitaine qui pourvoit les postes, roi qui nomme aux charges vacantes, bulles proches/icônes.
3b. ✅ **Mémoire, rumeurs et attentes** : faits partagés quand on bavarde, silence par affection (sauf devoir des gardes), confiance, rapports au capitaine puis au roi, disparitions remarquées (époux, impôt, messager), découverte des corps.
3c. ✅ **Justice** : assommé à 0 PV (achever = meurtre), jugement (garde témoin sur-le-champ, capitaine pour les crimes graves, réunion du jour 4 pour les vols), sommation, amende, cachot, exécution, gardes qui ferment les yeux, refus d'obtempérer.
4. ✅ **Parler et se faire aimer** : menu en arborescence (demander, dire, proposer) ; offrir, travailler, vanter / médire, mentir (un faux fait circule comme un vrai, jusqu'à la justice) ; les bonnes actions vues ou racontées font monter l'opinion.
5. ✅ **Le trône** : paie des gardes (jour 4) et dépenses de la cour (jour 5), lettres de paix et menace de guerre, vote des nobles le lendemain de la mort du roi, coup d'État demandé au capitaine, grève de l'impôt et couronnement par le peuple quand le trésor est vide, écran de victoire.
6. **Le Joker** : arrivée par la plage, rival dans la course au trône, traces.
7. **Prêt pour les testeurs** : introduction, annonces claires des événements, mise en ligne (lien à ouvrir sans rien installer).

## Commandes

```bash
npm install        # une seule fois
npm run dev        # lance le jeu, puis ouvrir l'adresse affichée dans le navigateur
npm test           # tests automatiques de la simulation
npm run build      # version distribuable dans dist/
```

## Les abonnements (`src/sim/bus.ts`)
Quand quelqu'un apprend un fait, `learn()` ne fait que l'enregistrer (et l'effet direct sur l'opinion), puis l'**annonce**. Chaque système s'y abonne depuis son propre fichier, avec un ordre fixe :
1. `rapport` (memory.ts) : un garde va rapporter un fait grave à son supérieur ;
2. `indice-corrobore` (justice.ts) : indice + accusation = arrestation ;
3. `succession` (throne.ts) : un noble ou le capitaine apprend la mort du roi ;
4. `jugement-grave` (justice.ts) : le capitaine ou le roi juge un crime grave.

Ajouter un système (le Joker…) = s'abonner, sans toucher au cœur. Le même mécanisme pourra servir à « quelqu'un meurt », « l'heure change », etc.

## Le panneau de discussion (`src/sim/panel.ts`)
« Qu'est-ce qui se passe en ce moment ? » : pour n'importe quel personnage, `panelFor(world, npc)` calcule
- **ce qu'on dit** : ses faits les plus intéressants (intérêt × confiance), avec la certitude (« je l'ai vu », « Aude me l'a dit », « il paraît ») ; s'il reste de la place, la coutume du jour et du lendemain ;
- **ce qu'il pense des gens** : le roi, toi, ceux de son rôle (candidats, capitaine, collectrice), ceux qu'il aime ou déteste le plus, ceux des faits racontés ; l'avis en mots (`opinionWord`) et la raison (`reasonFor`, qui s'appuie sur `reasons.ts` et sur les faits) ;
- **ce qui lui trotte dans la tête** : `src/data/thoughts.ts` (par personnage, puis par charge, puis par métier), avec des jetons ({recrue}, {heritiere}…).
Par paliers selon son avis sur le joueur (au moins 2 informations). L'affichage (WorldScene.showPanel) n'est qu'une mise en forme.

## Les faits « états »
Personne ne connaît un état (trésor, soutien) ; on le devine par des faits : `tresor-vole` (le roi ou le capitaine voit le coffre pillé ; dépenses et dépôts légitimes exclus grâce à `knownGold`), `non-paye` (jour 4), `refuse-impot`, `soutient` (déclaré chaque heure par ceux qui suivraient le joueur). Ils informent ; les décisions ne dépendent que des opinions (option A).

## v0.2 — la chaise musicale (`src/sim/succession.ts`)
- **Rôles** : nobles > gardes > paysans (le roi au-dessus, choisi par le vote). **Grades** : capitaine (gardes, nommé par le roi), collecteur (nobles, par le roi), tavernier (paysans, par le capitaine).
- **Places vacantes** (`world.vacancies`) : créées à la mort (`vacate`, appelé par `kill`) ou à la promotion ; le grade reste au nom du mort tant qu'il n'est pas remplacé.
- **Qui nomme** (`nominatorFor`, avec repli : pas de capitaine → le roi), **qui est choisi** (`bestCandidate` : avis + 20 enfant + 10 conjoint de l'ancien titulaire), **quand** (`knowsVacancy` : il faut le savoir).
- Le roi et le capitaine pourvoient leurs places toutes les heures, et **tout de suite** quand ils apprennent une mort (abonnement `nomination-urgente`) : ils vont voir la personne (mission `nomination`), qui est promue (`promote`), et la chaise continue plus bas.
- **Le vote** (`throne.ts`) : candidats = les nobles, et le joueur s'il a été présenté à la cour (`world.sponsor`, 30 pièces) et que le roi n'a pas été assassiné sans coupable ; même formule que les nominations.
- **Recensement** (`memory.ts`) : qui trouve un corps va prévenir le capitaine (ou le roi) ; à 21 h, `eveningRollCall` (le roi ses nobles, le capitaine ses gardes, le tavernier les villageois).
