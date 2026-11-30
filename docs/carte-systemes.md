# Carte des systèmes (v0.2) — le jeu en une page

> Chaque système : **la règle en une phrase**, **comment l'information circule**, **les chiffres** (dans `src/data/tuning.ts`).
> Repère : 1 jour = 10 min réelles ; 1 heure de jeu = 25 s ; semaine de 5 jours.

| Système | La règle | Canal d'information | Chiffres |
|---|---|---|---|
| **Le temps** | Une semaine rythmée : impôt (j1), marché (j3), réunion des gardes (j4), fête le soir (j5) ; la nuit, les portes sont fermées. | Coutume (tout le monde la connaît) | nuit 22 h – 6 h |
| **La vue** | On voit un rectangle devant soi, coupé par les murs ; rien dans le dos. | Les yeux | 5 cases de large, 6 de long le jour, 3 la nuit |
| **La mémoire** | On ne sait que ce qu'on a vu ou entendu, avec la source. | — | 60 faits au plus par personne |
| **Le bouche-à-oreille** | Deux PNJ côte à côte se racontent leurs nouvelles les plus intéressantes ; on ne croit pas quelqu'un qu'on déteste, ni du mal d'un proche. | La voix (sur place) | portée 2,6 cases, une conversation par heure |
| **Les avis** | Chacun a un avis (−100 à 100) sur chacun ; il bouge avec ce qu'on apprend et ce qu'on reçoit. | — | équipe +45, passerelle +25, roi +30 au départ |
| **Les paliers** | L'avis sur le joueur se lit en mots, et chaque palier ouvre quelque chose. | Ressenti (le titre du dialogue) | Ennemi < −70 ≤ Hostile < −30 ≤ Méfiant < −15 ≤ Connaissance < 15 ≤ Ami < 40 ≤ Proche |
| **Les cadeaux et le travail** | Aider ou offrir fait monter l'avis, moins à chaque fois ; ceux qui aiment la personne aidée t'en savent gré. | Vu, ou raconté | travail 2 or/h, 3 h/jour/personne ; 2 cadeaux/jour ; écho 30 % (pour les Proches) |
| **Parler et mentir** | On ne croit le joueur qu'au palier Ami ; on n'accuse que d'un crime connu ; un témoin du vrai coupable dément, et le démenti circule. | La voix | croire : avis ≥ 15 |
| **Crimes et peines** | Voler : amende (le trésor : cachot) ; frapper : cachot ; tuer : la mort ; bousculer : rien ; le roi est au-dessus des lois. | — | amende 10 ; cachot = jusqu'au matin + moitié de l'or saisie |
| **L'arrestation** | Vu par un garde : arrêté sur-le-champ ; sinon il faut 2 preuves ; recherché = toute la garde le sait ; la peine est celle du crime le plus grave. | Les yeux du garde ; **l'ordre de la garde (instantané : triche assumée)** | preuves : 1 par témoin, objet du crime 1, rumeur 1 (si 3 bouches) ; refuser de se rendre : l'amende devient cachot |
| **Le procès** | Le lendemain à 8 h : coupable si les preuves dépassent les défenseurs (proches qui ne croient pas l'accusation). | **Annonce publique (triche)** | 2 défenseurs au plus ; défendre = avis > 40 |
| **La fouille et les poches** | Glisser un objet par derrière (ou chez un dormeur) ; à la fouille, l'objet d'un crime connu devient une preuve, un cadeau accuse celui qui l'a donné ; à 22 h on vide ses poches. | Les yeux du garde | — |
| **Les rapports** | Qui trouve un corps ou voit une mort court prévenir le capitaine, qui prévient le roi ; à 21 h, chacun compte les siens. | **Coureur (physique)** | appel à 21 h |
| **La chaise musicale** | Une place libre est pourvue par l'autorité quand elle l'apprend, en prenant celui qu'elle préfère dans le rôle d'en dessous. | Rapports | noble ← garde (roi) ; garde ← paysan (capitaine) ; capitaine, collecteur (roi) ; tavernier (capitaine) ; +20 enfant, +10 conjoint |
| **Le trésor** | L'impôt le remplit, la paie des gardes et la fête le vident ; un matin sans paie, les gardes en veulent au roi. | Les gardes impayés ; **bilan de l'impôt (annonce)** | départ 40 ; impôt 5/foyer (≈ 30) ; paie 1/garde à 7 h ; fête −10 ; sans paie −20 d'estime pour le roi |
| **Le vote** | Le roi mort, les nobles votent le lendemain à 9 h ; le joueur est candidat s'il est présenté (30 or), sauf si le roi a été assassiné et personne condamné. | **Annonce publique (triche)** | report ≤ 2 jours si un suspect attend son procès |
| **Le coup d'État** | Le capitaine suit le joueur si lui et ses gardes l'apprécient, et s'ils ne respectent plus le roi (ni les nobles). | — | capitaine ≥ 60 ; gardes ≥ 40 en moyenne ; gardes→roi ≤ 0 ; gardes→nobles ≤ 10 |
| **Le peuple** | Les paysans se soulèvent si plus de la moitié t'apprécient et savent le trésor vide. | Rumeur (trésor pillé, gardes impayés) | soutien : avis ≥ 40 |
| **Les objets** | Le pain soigne et fige celui qui le reçoit ; la bière assomme un homme ; la dague dans le dos tue ; à 0 PV on est assommé, achevable. | — | pain 7 or, +4 PV, 15 s ; bière 10 or, 40 s ; poule 12 ; épée 18 ; dague 30 |
| **La mort du joueur** | Recommencer à l'aube, ou revenir en nouvel étranger (qui n'hérite de rien, sauf les secrets et hauts faits). | — | — |

**Les canaux** (à garder cohérents) : les yeux · la voix (sur place) · le coureur (rapports) · la coutume · et trois **triches assumées** : l'ordre de la garde, les annonces publiques (mort du roi, vote, procès, impôt, couronnement), les chiffres exacts des ambitions.

---

## Avant d'ajouter une mécanique : la liste des interactions

Chaque mécanique nouvelle passe cette liste. (La plupart des bugs de la v0.2 venaient d'une case oubliée.)

1. **La règle tient-elle en une phrase ?** Ce que voit le joueur ? (Sinon, simplifier.)
2. **Qui le sait, par quel canal ?** (Les yeux, la voix, le coureur, une annonce ?) Et le garde absent ?
3. **La justice** : est-ce un crime ? Quelle peine ? Qui peut le voir, le raconter, le prouver ?
4. **Les avis** : qui en pense quoi, de qui ?
5. **Les places** : si quelqu'un meurt, part, est promu ou enfermé pendant ce temps ?
6. **Le roi** : et si c'est le roi (au-dessus des lois, succession) ?
7. **Le temps** : la nuit, le sommeil, assommé, au cachot, pendant un fondu ou en accéléré ?
8. **Le joueur** : retour en arrière, sauvegarde de l'aube, mort et nouvel étranger ?
9. **L'affichage** : l'indication, le carnet, les textes au féminin, la bulle ?
10. **Les tests** : un scénario automatique, et un scénario à jouer dans `docs/scenarios-test.md`.
