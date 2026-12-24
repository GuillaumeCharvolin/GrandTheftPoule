# La société : les âges, la mort et l'héritage, les maisons, les couples, les naissances, les places

**Code** : `societe/index.ts` (la vie sociale heure par heure), `societe/commun.ts` (les données : maisons, places, annonces ; les outils), `societe/places.ts` (annonces, choisir, nominations, louée, migrations, quitter sa place), `societe/familles.ts` (mort et héritage, maisons à vendre, couples, naissances, lits, naufragés).
**Réglages** : `vie` (âges, année, couples, naissances, places, maisons, migrations, naufragés…).

## Les âges et la mort
On naît à 10 ans et on travaille tout de suite (journalier) ; adulte à 20 ; vieux à 40 (le trait « vieux ») ; **mort de vieillesse à 50**. On meurt aussi de faim, ou par violence (un raid).

## L'héritage (« quelqu'un possède ses objets et les organise lui-même »)
- **La tombe** : ce que le mort portait (bourse, sac, outil, l'argent d'un chantier) reste **là où il est tombé**. Elle est à l'héritier : le conjoint, sinon l'aîné des enfants ; un bandit, à son chef ; sinon, au royaume (un intendant vient chercher l'or pour le trésor ; le reste est à qui le trouve). **L'héritier vient la chercher** quand il a le temps et range ce qui ne sert pas dans le coffre de sa maison.
- **Les maisons** : au conjoint ; sinon chaque maison à un enfant qui n'en a pas (celui qui y vit d'abord) ; sans héritier, au royaume, qui la revend.
- **La poule** passe à l'héritier, sinon à qui prend sa place.
- **Sa place se libère** ; il ne tient plus ses boutiques ; son étal est replié.

## Les maisons
- Trois stades (bois, pierre, fer) ; on les agrandit par un chantier (voir `commandes-chantiers.md`). Le coffre grandit avec le stade.
- **Une maison à vendre** : quelqu'un du royaume sans maison à lui, qui en a les moyens (selon ses traits : l'économe se contente d'une petite réserve), l'achète au trésor ; son prix baisse si personne ne l'achète.
- Un enfant devenu adulte prend la maison vide de ses parents.
- *À venir (retours V2)* : les maisons fermées quand personne n'est là ; le coffre visible, qu'on peut crocheter.

## Les couples et les naissances
- Le soir, deux personnes seules **qui s'apprécient assez** (avec un peu de hasard ; celui qui a perdu son conjoint s'y remet difficilement), dont l'une a une maison, se mettent en couple ; ils vivent dans la meilleure des deux maisons. *Décidé (retours V2) : seulement un homme et une femme.*
- **Un enfant** si la maison le permet (bois : un ; pierre : deux ; fer : trois) et si le couple peut le nourrir ; **le cadeau de naissance** : l'épargne gardée pour lui et un repas de chacun des parents.

## Les places
- **Une place** = un rôle, un lieu de travail, parfois un logement de fonction, et qui la tient. Les règles d'entrée et de sortie sont dans `noyau.md` §3.
- **Les annonces** (l'ardoise de la taverne) : les places libres et les maisons à vendre. **Les maisons et les places se paient à l'intendant, sur place** (24/12 : `pouvoir.md`) ; qui veut une maison va à la louée. Le prix d'une place de métier baisse tant que personne ne la prend (provisoire).
- **Qui choisit, et parmi qui** (décidé, 24/12 : plus de grades, seulement des rôles ; `CHOIX`, `societe/commun.ts`) :

  | Rôle | Qui choisit | Parmi qui |
  |---|---|---|
  | les métiers | les taverniers, ensemble (sans tavernier : un vote du village, les gens de métier du royaume) | tous |
  | garde | le capitaine | tous |
  | capitaine | le roi | les gardes |
  | intendant | le roi | les nobles |
  | chevalier | le roi | les nobles (le joueur : en allant lui demander, avec un haut fait) |
  | roi | la cour, par un vote : les nobles, les chevaliers, l'intendant (plus personne : le village, les gens de métier) | les nobles |
  | bandit | le chef | qui se présente |
  | chef de bande | la bande, par un vote (ou un duel) | les bandits et la famille du chef mort |

  **Le pouvoir va avec le rôle : tous ceux qui l'ont choisissent** (décidé, 24/12 ; `ceuxQuiChoisissent`), leur avis moyen compte. Un rôle « unique » (roi, capitaine, intendant, chef), c'est seulement un rôle à une place. On ne choisit pas pour sa propre place : un tavernier est choisi par son collègue. Le joueur tavernier donne une place en face ; avec un collègue, la louée la donne s'il ne l'a pas fait, et il ne renvoie personne que son collègue apprécie.

  **Noble** (décidé, 24/12) : un **trait**, pas un rôle (`estNoble` ; la cour, le rôle : `estDeLaCour`). Par son **père**, à la naissance, ou en entrant à la cour (l'adoubement, l'élection) ; jamais par le mariage. On n'est nommé qu'à plus haut que ce qu'on a (`rangDe`). S'il n'y a pas un noble pour le trône ou l'intendance (une seule place), tous les adultes du royaume.

  Un capitaine reste un garde, un roi un chevalier, un chef un bandit (`metierDe`, `capacites.ts`). Ce qu'on choisit parmi les siens ne s'annonce pas : **les nominations** (5 h, `nominations`) : le roi d'abord, puis ses chevaliers, son intendant, son capitaine, puis les chefs. Sans roi, elles attendent.
- **Choisir** = les traits qui comptent pour la place + l'avis de celui qui choisit (**pour un vote, l'avis moyen de ceux qui votent, et un avantage à la famille** : l'enfant 0,5 point, le conjoint 0,25 (autant qu'un petit trait) ; un atout, pas un droit) + un peu de hasard quand ils se valent. Quand c'est le joueur qui choisit, c'est à lui d'aller trouver quelqu'un (voir `joueur.md`).
- **Être remplacé** (décidé, 24/12 ; `vie.remplacer`) : pour la garde **et tous les métiers (les taverniers choisissent ; décidé, 24/12)**, celui qui choisit remplace, à la louée, celui qui tient la place par un candidat venu ce matin **qu'il préfère nettement** (traits + son avis : deux points d'écart, un trait en vaut un). Le moins bien vu, jamais avant cinq jours à sa place. **Le roi remplace de même son capitaine** (par un de ses gardes) **et son intendant** (par un noble), à 5 h. Il redevient journalier et en veut à celui qui l'a décidé. **Le joueur aussi** : il voit sur l'ardoise les places tenues qu'il peut prendre, et qui choisit pour les autres ; personne ne se remplace soi-même (un tavernier seul garde la sienne) ; on peut le remplacer ; roi ou capitaine, il « 🚪 reprend sa place » à quelqu'un, en face.
- **Changer de métier** (décidé, 21/12) : dans un métier libre (`capacites.metiersLibres` : pas la garde ni la cour), celui dont la place rapporte moins d'une journée de journalier (`vie.chercherMieuxSous`) passe le matin à la louée lire l'ardoise ; il prend une annonce qui rapporte nettement plus (`vie.mieuxPaye`), et sa place s'annonce à son tour. On quitte aussi une place qui ne nourrit pas.
- **Les migrations** : le journalier sans place depuis plusieurs jours (pas casanier) part vers un royaume qui manque de bras.
- **Les naufragés** (rares) : quand l'île a bien plus de places libres que de journaliers, une barque s'échoue **près du royaume qui manque le plus de bras** : sur la plage d'échouage la plus proche de sa taverne (une par royaume, posées à l'éditeur, décidé déc. 2026) ; ils deviennent journaliers de ce royaume, avec deux pains (comme le joueur, `vie.naufrages.vivres`).
- **Les lits de la taverne** : le journalier sans maison y dort ; il paie son lit en arrivant (22 h-2 h) ; sinon il dort par terre (et se repose mal).

## Tests
`tests/intendant.test.ts` (payer à la louée, être remplacé), `tests/gens.test.ts` (les couples, les places aux bons candidats), `tests/audit.test.ts` (la tombe et l'héritier ; places et maisons cohérentes), `tests/longs/vies.test.ts` (la population sur plusieurs vies, `npm run test:longs`), `tests/joueur.test.ts` (acheter une maison à la louée).
