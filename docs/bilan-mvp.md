# Bilan du MVP « Un village, un Joker » — avant le Joker

> Point d'étape demandé par l'utilisateur : ce qu'on a construit, ce qui marche, où sont les failles de design, le contexte du petit royaume, et ce que le joueur peut (ou ne peut pas) faire.
> État au moment du bilan : incréments 1 à 5 livrés + deux révisions après tests. 106 tests automatiques. Pas encore de Joker.

---

## 1. Le contexte : le royaume des Plaines

**L'objectif du joueur** : arriver sur la plage sans rien, et **devenir roi**.

**Le lieu** : un seul village (64 × 44 cases). Le château de bois au nord-est (grande salle, trésor, caserne, cachot), la place avec la taverne et l'herboristerie, les maisons, les champs à l'ouest, la forêt au nord-ouest, la rivière au sud avec un seul pont, les marais salants, la plage. La route de l'est mène « ailleurs » (le royaume de l'Est, hors carte).

**Les habitants (21)** :

| Groupe | Personnes | Charges |
|---|---|---|
| Le château | Aldric, Isaure (sa fille), Ermengarde, Baudouin | Aldric **roi**, Ermengarde **collectrice** |
| La garde | Hugo, Gautier, Roland, Thibaut, Colin | Hugo **capitaine**, Colin **messager** |
| Les artisans | Mahaut et Perrin (herboristes), Gervais (aubergiste) | — |
| Les paysans | Berthe, Josse, Guillemette, Raoul (fermiers), Arnaud, Enguerrand (bûcherons), Aude, Fulbert (sauniers) | — |
| De passage | Ysengrin, marchand de l'Est (jour 3) | — |

Liens notables : Ermengarde ♥ Hugo ; Josse ♥ Guillemette ; Mahaut ♥ Arnaud (Perrin est leur fils) ; Gervais ♥ Aude ; Baudouin ♥ Berthe ; rivalités Josse / Raoul, Roland / Thibaut, Roland / Ermengarde.

**La semaine (5 jours de 10 minutes)** :

| Jour | Événement | Ce qui se passe |
|---|---|---|
| 1 | Impôt | La collectrice cherche une escorte, réclame l'impôt à chaque foyer, le dépose au trésor avant 13 h |
| 2 | Lettre de paix | Le messager prend la lettre du roi, part à l'est par le pont, revient le soir |
| 3 | Marché | Ysengrin sur la place ; les fermiers vendent leur blé |
| 4 | Réunion des gardes | Les gardes mettent leurs infos en commun, le capitaine juge les vols et paie les gardes |
| 5 | Fête | Presque tout le village à la taverne ; le roi dîne seul |

**Les trois chemins vers le trône** :
1. **Le vote des nobles** : à la mort du roi, les nobles votent le lendemain à 9 h. Isaure est favorite (sang royal).
2. **Le coup d'État** : le capitaine accepte de mener une insurrection si la garde t'adore et méprise le roi et les nobles.
3. **Le peuple** : les paysans qui t'aiment cessent de payer l'impôt ; quand le trésor est vide et que la majorité des paysans te suit, ils te couronnent.

Amplificateur : si la lettre de paix n'arrive pas, la **menace de guerre** fait perdre confiance dans le roi.

---

## 2. Ce qui est construit (les systèmes)

| Système | En une phrase |
|---|---|
| Rôles et charges | Le comportement vient du métier (schedule à bifurcations) et des charges (devoirs, insignes) ; jamais d'un script par personne. |
| Demandes | Les PNJ se demandent des choses physiquement (escorte, impôt, nomination…) et peuvent refuser selon l'opinion, le devoir, le rang. |
| Opinions | Chacun pense quelque chose de chacun ; saturation ; oubli lent ; les relations entretenues s'installent. |
| Mémoire et rumeurs | Chacun retient ce qu'il a vu ou entendu (et de qui) ; on bavarde quand on est posé côte à côte ; on se tait sur ceux qu'on aime ; on ne croit pas ceux qu'on déteste. |
| Attentes | Une absence finit par se remarquer (époux pas rentré, impôt pas arrivé, messager absent, coffre vidé). |
| Justice | Flagrant délit = sanction immédiate ; rumeurs = procès le lendemain (accusation contre défense) ; amende, cachot, exécution ; mensonges remontés ; 0 PV = assommé. |
| Preuves | Signature des crimes, objets glissés, poches vidées à 22 h, indices, dénonciation et fouille. |
| Le trône | Trésor (impôt, paie, dépenses), paix et menace de guerre, vote, coup d'État, grève et révolte, victoire. |
| Parler | Demander (rumeurs, avis, proches, rôle, justice), Dire (vanter, médire, un fait vrai ou faux, dénoncer), Proposer (or, objets, travail, commerce). |
| Lisibilité | Bulles (phrase de près, icône de loin), surbrillance des cibles, insignes des charges, objets en main visibles, portes ouvertes ou fermées, introduction, « Quel est ton rôle ? ». |

---

## 3. Ce que le joueur peut faire… et ne pas faire

### Il peut
- **Se déplacer, prendre, poser, frapper, parler** (les 5 verbes de base).
- **Voler** : un objet au sol, un coffre, une bourse (par derrière, la victime ne sent rien).
- **Glisser** un objet dans la poche de quelqu'un, par derrière.
- **Empoisonner** un plat (le plat du roi, servi à 18 h, mangé à 19 h).
- **Tuer** : dague dans le dos (un coup), bousculer dans l'eau (noyade), achever quelqu'un d'assommé.
- **Se faire aimer** : travailler (1 à 3 h par jour et par personne), offrir de l'or ou des objets (2 cadeaux par jour), flatter, vanter quelqu'un.
- **Manipuler** : médire, mentir (composer un faux fait), dénoncer quelqu'un pour le faire fouiller.
- **Se renseigner** : « Quoi de neuf ? » (et « Et quoi d'autre ? »), « Que penses-tu de… ? », « Qui compte pour toi ? », « Avec qui ne t'entends-tu pas ? », « Quel est ton rôle ? », « Qui la garde recherche-t-elle ? ».
- **Commercer** : acheter (pain, bière, remède, poison, dague, épée), vendre au marchand (qui achète tout).
- **Viser le trône** : demander au capitaine une insurrection, aux paysans une grève de l'impôt.
- **Dormir** (la nuit), **accélérer le temps**.

### Il ne peut pas
- Entrer dans une maison **vide** ou **la nuit** (il peut toujours sortir).
- Voler à côté de quelqu'un qui dort **sans le réveiller**.
- Glisser un objet sur quelqu'un **de face**.
- Faire croire au **meurtre d'une personne vivante**, ou accuser quelqu'un **devant un de ses proches**.
- Offrir plus de **2 cadeaux par jour** à la même personne, ou travailler plus de **3 heures** avec elle.
- Parler à quelqu'un qui le **déteste** (en dessous de −70), qui dort, ou qui est occupé.
- Être cru par quelqu'un qui **se méfie** de lui (en dessous de −30).
- Cacher ou déplacer un corps, se déguiser, avoir une maison, un métier, une charge qu'il exerce vraiment (seul le collecteur a des actions dédiées).

---

## 4. Ce qui semble marcher (d'après les tests de l'utilisateur)

- **Les rumeurs et « Quoi de neuf ? »** : on entend parler de ce qui se passe, et ça donne envie d'agir.
- **La distance des bulles** (« tip top »).
- **L'imprévu organique** : un passant qui empêche le meurtre du messager, un ami qui accepte l'or volé.
- **La collecte de l'impôt** avec ses refus (Roland), **la noyade du collecteur** et ses conséquences.
- **L'arborescence des menus** (une fois les listes de noms classées par catégories).
- **Les trois chemins existent**, et le vote a été gagné (poison le jour de fête + or aux nobles).

---

## 5. Les failles de design

Classées de la plus structurante à la moins grave. Pour chacune : le problème, et une piste.

### 5.1 Le joueur ne voit pas sa progression vers le trône 🔴
Tout repose sur des opinions chiffrées et des seuils (40, 60…) que le joueur ne voit pas. Il ne sait pas si les nobles l'estiment plus qu'Isaure, ni combien de gardes il lui manque pour le coup d'État. « Que penses-tu de… ? » donne un palier, mais il faut le demander à chacun, et rien ne dit ce qu'il faudrait atteindre.
**Piste** : des PNJ qui commentent l'état des choses (« La garde parle de toi avec respect », « Les nobles hésitent encore entre toi et Isaure »), ou une réponse de chaque « juge » de chemin (capitaine, nobles, paysans) qui indique où on en est.
✅ **Traité** : trois nouvelles questions dans « Demander » — aux nobles « Voterais-tu pour moi ? » (où l'on en est face à Isaure), au capitaine « La garde me suivrait-elle ? » (combien de gardes manquent), aux paysans « Le village me suivrait-il ? » (grève de l'impôt, trésor). « Quel est ton rôle ? » nomme les trois chemins.

### 5.2 Le meurtre reste le chemin le plus court 🔴
Le vote ne demande que 2 nobles sur 3 et un roi mort. Le jour de fête, le roi dîne seul : poison, et personne ne voit rien. Sans enquête (choix assumé), une mort sans témoin n'a **aucune** conséquence, à part la tristesse des proches. Les chemins « propres » (coup d'État, peuple) demandent de séduire beaucoup plus de monde, beaucoup plus longtemps.
**Pistes** : la mort du roi rend les nobles **méfiants envers les étrangers** (le vote demande plus) ; un roi empoisonné rend le vote **plus exigeant** pour quiconque n'est pas de sang royal ; ou rééquilibrer les seuils des chemins propres à la baisse.
✅ **Traité** : le capitaine veille sur le dîner du roi chaque soir (18 h–20 h, fête comprise) ; si le roi meurt de façon suspecte (meurtre, poison), le vote est plus exigeant : le sang royal compte double et les nobles se méfient d'un étranger sans métier (`bonusSangRoyal`, `mefianceEtranger` dans `tuning.ts`).

### 5.3 L'économie : l'or vient presque uniquement du vol 🟠
Le seul revenu honnête est le travail (1 pièce par heure). Or l'or est le levier principal pour se faire aimer. Résultat : le crime finance la générosité.
**Pistes** : un vrai revenu honnête (vendre son travail au marché, une récompense pour un service rendu au roi) ; des cadeaux qui comptent moins en or qu'en temps (le travail ou l'aide valent plus que l'or).
🟡 **En partie** : le travail paie 2 pièces de l'heure (3 h par jour), et c'est le travail qui fait le plus monter l'opinion. Un vrai revenu (vendre au marché) reste à faire.

### 5.4 Le monde réagit, mais n'agit pas 🟠
Les PNJ ne commettent jamais de crimes, ne complotent pas, ne s'enrichissent pas, ne cherchent pas le trône (sauf au moment du vote). Le monde attend le joueur. Il n'y a ni menace ni rival, donc pas de gameplay « bien » (protéger, défendre, réparer) au-delà du travail et des cadeaux.
**Piste** : c'est exactement le rôle du **Joker**. Et, plus tard, des menaces (bandits, disette) qui donnent des raisons de faire le bien.

### 5.5 Le temps est une ressource fragile 🟠
Beaucoup d'actions demandent d'attendre (entrer dans une maison, attendre que l'habitant parte, attendre 22 h…). Avec la touche T, attendre ne coûte rien ; sans T, c'est long. La sauvegarde automatique du matin permet aussi de **recommencer la journée** après un échec, ce qui retire du poids aux crimes ratés.
**Pistes** : ne garder que l'option « revenir en nouvel étranger » (ou un mode où la journée ne se recommence pas) ; des activités pendant l'attente.

### 5.6 La justice est juste, mais opaque 🟡
Le procès pèse des choses invisibles (combien de gens ont entendu la rumeur, qui sont les proches de l'accusé). « Quel est ton rôle ? » l'explique en partie, mais le joueur ne sait pas ce qui va se passer pour un accusé précis.
**Piste** : pouvoir demander au juge « Que va-t-il arriver à X ? » ; un procès public où l'on voit les témoins défiler.
✅ **Traité** : « Que va-t-il arriver à… ? » (gardes, roi) prédit le procès (juge, témoins en sa faveur, verdict probable) ou dit si la garde recherche la personne ; les verdicts des procès sont annoncés à tout le village dans un bandeau.

### 5.7 La nuit est vide 🟡
Avec les portes fermées la nuit, il n'y a plus grand-chose à faire : dormir ou se promener. (Les vols de nuit sont désormais à peu près impossibles.)
**Pistes** (déjà notées) : la taverne du soir, des rencontres secrètes, des bandits.

### 5.8 Les règles fixes créent des failles qu'on apprend par cœur 🟡
Le roi dîne seul le jour 5, Roland dort l'après-midi, la porte d'une maison est ouverte tant que l'habitant est éveillé… C'est voulu (on apprend le monde comme dans Hitman), mais une fois connue, une faille marche à chaque fois.
**Piste** : la redondance des rôles (quelqu'un remarque le roi seul et reste avec lui), et le Joker qui exploite les mêmes failles que toi.
🟡 **En partie** : le roi ne dîne plus jamais sans garde. Le reste est le terrain du Joker.

### 5.9 Le joueur n'a pas de place dans le monde 🟡
Pas de maison, pas de métier, pas de charge vraiment jouable (sauf collecteur). Une fois roi, rien ne change vraiment.
**Piste** : hors MVP. Mais une charge jouable (capitaine, messager) serait un beau chemin intermédiaire.

### 5.10 La complexité produit des bugs émergents 🟡
Chaque nouveau système croise les autres (justice × preuves × rumeurs). Les tests automatiques couvrent beaucoup, mais les dernières sessions de jeu ont trouvé de vrais bugs (arrestations répétées, cible-témoin).
**Piste** : un **testeur automatique** qui joue des parties entières en simulation accélérée (par exemple 30 parties de 15 jours avec des actions au hasard) et signale les situations anormales.
✅ **Traité** : `tests/fuzz.test.ts` joue 6 parties de 6 jours avec des actions au hasard (vol, coups, meurtre, glisser, mentir, offrir, dénoncer, coup d'État, grève…) et vérifie à chaque heure : pas d'erreur, personne dans un mur, opinions dans [−100, 100], mémoire bornée, recherchés/procès/charges valides, trésor positif.

---

## 6. Ce qu'il reste avant le Joker (proposition)

1. ~~Rendre la progression vers le trône lisible (5.1).~~ Fait.
2. ~~Rééquilibrer les chemins (5.2).~~ Fait (à vérifier en jeu).
3. Un **revenu honnête** digne de ce nom (5.3) : en partie.
4. Trancher sur la **sauvegarde du matin** (5.5) : **décision de l'utilisateur**.
4 bis. Du contenu pour **la nuit** (5.7) : **décision de l'utilisateur**.
5. Une **session de test complète** par chemin, puis ajuster `src/data/tuning.ts`.

Les points 5.4 (monde passif) et 5.8 (failles fixes) sont en grande partie la raison d'être du Joker.

---

## 7. Le design interne (le code)

Mesures : 4 300 lignes de simulation ; 15 jours simulés en ~1,7 s ; aucun hasard non reproductible (`Math.random` absent de la simulation) ; 121 tests, dont le testeur automatique.

| # | Risque | Gravité | Pourquoi | Piste |
|---|---|---|---|---|
| 1 | **Un seul type « événement » pour tout** | 🔴 | Actions, morts, rumeurs inventées, décisions de justice, indices, vols constatés… sont tous des `WorldEvent` avec les mêmes champs, dont le sens change selon le verbe (`target` = la victime pour « attaque », mais le **tueur** pour « meurt »). D'où des cas particuliers éparpillés : ~40 tests `e.verb === …` dans 7 fichiers. Chaque nouveau type de fait oblige à toucher l'intérêt, la description, le coupable, la sanction, l'opinion… à des endroits différents. | Un **registre des faits** : un type de fait = une fiche unique (rôles explicites : auteur, victime, objet ; intérêt ; phrase ; coupable ; sanction ; effet sur l'opinion). |
| 2 | **La phrase dans la logique** | 🟠 | Les textes français sont fabriqués au milieu de la simulation. D'où le « le marchand » au lieu de « je ». | Une couche « dialogue » qui raconte un fait **selon qui parle et à qui**. |
| 3 | **Le cerveau des PNJ est un empilement de drapeaux** | 🟠 | Mode (routine / fuite / combat / arrestation) + mission + demande + interpellé + réveillé + assommé + au cachot : la priorité dépend de l'ordre des `if`, et chaque sortie de mode doit penser à tout remettre à zéro (le garde qui te suivait encore). | Une **pile d'intentions** explicite (survie > justice > mission > routine), avec une entrée et une sortie propres pour chacune. Indispensable pour le Joker, qui devra planifier avec les mêmes briques. |
| 4 | **L'état du monde est éparpillé** | 🟠 | `World` contient une vingtaine de champs (recherchés, procès, indices, biens, attentes…), et la sauvegarde les liste un par un : en oublier un = un bug de « recommencer la journée ». | Tout l'état mutable dans **un seul objet** sauvegardé d'un bloc. |
| 5 | **Le calendrier est dispersé** | 🟡 | Les heures et jours clés (impôt, lettre, réunion, paie, fête, procès, vote, poches…) sont codés en dur dans 5 fichiers. | Un **calendrier** unique, dans les données. |
| 6 | **Les dépendances circulaires** | 🟡 | mémoire ↔ justice ↔ preuves ↔ missions ↔ monde s'appellent mutuellement. Ça marche, mais c'est fragile et dur à tester isolément. | Des événements internes (« un fait a été appris ») auxquels les systèmes s'abonnent. |
| 7 | **La mémoire des faits grandit sans fin** | 🟡 | Le journal des événements n'est jamais purgé, et il est recopié dans chaque sauvegarde. Sans importance sur une partie de 2 h ; gênant sur une longue partie ou une île entière. | Oublier les faits que plus personne ne connaît. |
| 8 | **Le coût en O(n²)** | 🟡 | Rumeurs et indices comparent chaque PNJ à chaque autre, chaque seconde, avec des lancers de rayon. Très bien pour 21 PNJ ; à mesurer pour 75. | Un découpage de la carte par zones. |

**Ce qui est sain** : la séparation simulation / affichage, la simulation déterministe et testable en accéléré, les réglages centralisés (`tuning.ts`), les données séparées du code (carte, habitants, lieux), les rôles qui ne citent que des attributs.

**État** : 1 ✅ (`src/sim/facts.ts` : une fiche par type de fait), 2 ✅ (`describe()` raconte un fait selon qui parle et à qui : « j'ai volé », « tu as volé »), 3 ✅ (`src/sim/intentions.ts` : priorités routine < arrestation < fuite/combat, entrée et sortie uniques), 4 ✅ (sauvegarde générique de tout l'état, sauf une liste explicite de champs transitoires), 5 ✅ (`src/data/calendar.ts`). Restent 6, 7 et 8 : sans effet sur le MVP, à reprendre pour l'île entière.

**Recommandation (d'origine)** : avant le Joker, traiter **1 (registre des faits)** et **3 (pile d'intentions)**. Le Joker devra raisonner sur les faits (qui sait quoi) et enchaîner des actions avec les mêmes briques que les PNJ et le joueur : ce sont précisément les deux endroits qui ne tiendraient pas la charge en l'état. 2, 4 et 5 peuvent se faire dans la foulée, à petit coût.
