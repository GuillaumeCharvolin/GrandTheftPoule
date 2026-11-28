# Les panneaux de discussion — proposition (à relire)

> Statut : **codé** (`src/sim/panel.ts`, phrases dans `src/data/thoughts.ts`). La lettre du roi est en pause.
> Décisions de base (validées) : on ne garde que **des opinions sur des personnes** (un score), et **les faits leur servent de raisons**. **Les faits circulent, pas les états** (trésor, soutien) : on ne connaît un état que par les faits qui en découlent.

---

## 1. Le principe

Quand on parle à quelqu'un, une question ouvre son **panneau** :

> **« Qu'est-ce qui se passe en ce moment ? »**

Le panneau a toujours la même forme, pour tout le monde (et plus tard pour le Joker) :

```
JOSSE · fermier
─ Ce qu'on dit ──────────────────────────────────────────────
  On m'a volé une poule.                        (je l'ai vu)
  Raoul aurait volé de l'or à Gervais.          (Aude me l'a dit)
  Les gardes n'ont pas été payés.               (il paraît)
─ Ce que je pense des gens ──────────────────────────────────
  Le roi Aldric   plutôt bien        il nous protège
  Raoul           je m'en méfie      on dit qu'il a volé Gervais
  Toi             je t'apprécie      tu as travaillé avec moi
─ Ce qui me trotte dans la tête ─────────────────────────────
  « L'impôt est lourd cette année… si on cessait de payer,
    le roi n'aurait bientôt plus de quoi payer ses gardes. »
```

Trois blocs :
1. **Ce qu'on dit** : les faits les plus importants qu'il croit (jusqu'à ~5), avec **sa certitude** et **de qui il le tient**.
2. **Ce que je pense des gens** : son avis sur les personnes qui comptent (jusqu'à ~5), **en mots**, avec **la raison principale**.
3. **Ce qui me trotte dans la tête** : une phrase propre à son rôle. C'est là que se découvrent les **chemins vers le trône** (voir §4, c'est à toi de trancher).

**Le panneau s'ouvre par paliers** (décision) : plus il t'apprécie, plus il en dit. Même s'il ne t'aime pas, il donne toujours **2 informations**.
| Son avis sur toi | Ce qu'il montre |
|---|---|
| il se méfie de toi, ou pire | 2 lignes en tout (le fait le plus public, son avis sur le roi) |
| neutre | 2 faits, 2 personnes |
| plutôt bien | 4 faits, 4 personnes, « Ce qui me trotte » |
| il t'apprécie beaucoup | tout (5 faits, 5 personnes, « Ce qui me trotte »), et les raisons en entier |

---

## 2. Les mots

### La certitude d'un fait
| Confiance | Ce qu'on lit |
|---|---|
| vu (1) | *(je l'ai vu)* |
| ≥ 0,6 | *(Aude me l'a dit)* : on nomme la source |
| < 0,6 | *(il paraît)* : la source est perdue |
| il n'y croit pas (il aime le coupable) | *(on le dit, mais je n'en crois rien)* |

### L'avis sur quelqu'un (le score d'opinion)
| Score | Mot |
|---|---|
| ≥ 70 | je donnerais ma vie pour lui |
| 40 à 70 | je l'apprécie beaucoup |
| 15 à 40 | plutôt bien |
| −15 à 15 | je n'en pense rien |
| −40 à −15 | je m'en méfie |
| −70 à −40 | je ne le supporte pas |
| < −70 | je le hais |

### La raison (déjà en partie codée, `reasons.ts`)
Un lien (« c'est ma femme »), un fait cru (« on dit qu'il a volé Gervais »), un geste (« tu as travaillé avec moi »), le sang royal, le rang (« c'est le roi »), un a priori (« un étranger… »). On affiche **la plus forte**.

---

## 3. Qui apparaît dans « Ce que je pense des gens »

Toujours, pour tout le monde :
- **le roi** ;
- **toi**.

Puis, selon le rôle :
| Rôle | Personnes ajoutées |
|---|---|
| Noble | les autres **candidats au trône** (Isaure en premier) |
| Garde | **le capitaine** |
| Paysan, artisan | **la collectrice** (celle qui prend l'impôt) |
| Tous | les 1 ou 2 personnes qu'il **aime** ou **déteste** le plus, et celles **concernées par les faits** qu'il raconte |

Au total, 5 lignes au plus.

---

## 4. Rôle par rôle : ce que chacun dit (exemples au début de la partie)

> La ligne « **Ce qui me trotte dans la tête** » est la proposition de découverte des chemins. **C'est la partie à relire de près.**

### Le roi — Aldric
- **Gens** : Isaure (« ma fille, le sang royal »), Hugo (« mon capitaine, fidèle »), Ermengarde (« elle rapporte l'impôt »), toi (« un étranger… je ne te connais pas »).
- **Trotte** : « Mes gardes me sont fidèles tant que je les paie. Et je les paie avec l'impôt des paysans. »
- *Rôle dans la découverte* : il énonce la **chaîne impôt → trésor → gardes**, la colonne vertébrale du jeu.

### Les nobles — Isaure (héritière), Ermengarde (collectrice), Baudouin
- **Gens** : le roi, Isaure (« le sang royal »), les autres nobles, toi.
- **Trotte (Baudouin)** : « Si le roi mourait, c'est nous qui choisirions son successeur. Isaure a le sang royal… mais une voix se gagne. »
- **Trotte (Ermengarde)** : « Les paysans grognent. S'ils cessaient de payer, je reviendrais les mains vides. »
- **Trotte (Isaure)** : « Père règne. Un jour, ce sera moi… si la cour le veut bien. »
- *Rôle* : **le chemin du vote** (tuer le roi + gagner les nobles).

### Le capitaine — Hugo
- **Gens** : le roi (« il nous paie »), ses gardes, Ermengarde (« ma femme »), toi (« un vagabond »).
- **Trotte** : « La garde suit le roi tant qu'il la paie et qu'elle le respecte. Si un jour mes hommes respectaient quelqu'un d'autre davantage… »
- *Rôle* : **le chemin du coup d'État**.

### Les gardes — Gautier, Roland, Thibaut
- **Gens** : le capitaine, le roi, un ami ou un rival (Gautier : « Enguerrand, mon ami » ; Roland : « Thibaut, je ne le supporte pas »), toi (« un étranger : je m'en méfie »).
- **Trotte (Gautier)** : « On manque toujours de bras à la garde. Quand l'un de nous tombe, le capitaine prend un paysan qu'il apprécie. »
- **Trotte (Roland)** : « Moi, je me méfie des étrangers. Mais je respecte ceux qui aident le village. »
- *Rôle* : l'**a priori négatif** des gardes, et le **chemin détourné** (un ami qui devient garde).

### Le messager — Colin
- ⏸️ **La lettre du roi est en pause** (décision : pas assez explicite pour le joueur, on y reviendra). Colin parle comme un garde.

### Les paysans — Josse, Guillemette, Raoul, Berthe
- **Gens** : le roi, la collectrice, leur conjoint ou leur rival, toi.
- **Trotte (Josse)** : « L'impôt est lourd. Si on cessait tous de payer, le roi n'aurait bientôt plus de quoi payer ses gardes. »
- **Trotte (Raoul)** : « Josse et moi, c'est la guerre depuis toujours. »
- **Trotte (Berthe, femme d'un noble)** : « Mon mari dit que la cour choisirait le prochain roi. »
- *Rôle* : **le chemin du peuple** (appauvrir le roi + gagner les paysans).

### Bûcherons, sauniers — Arnaud, Enguerrand, Aude, Fulbert
- **Trotte (Enguerrand)** : « Gautier, à la garde, c'est mon ami. Il me ferait entrer s'il manquait quelqu'un. »
- **Trotte (Aude)** : « À la taverne, on entend tout. »

### Les artisans — Mahaut (herboriste), Perrin, Gervais (aubergiste)
- **Trotte (Mahaut)** : « Je vends des remèdes… et d'autres choses, pour qui sait demander. » *(le poison)*
- **Trotte (Gervais)** : « Le soir, tout le village passe ici. Si tu veux qu'une nouvelle circule, c'est l'endroit. » *(lieu des rumeurs)*

### Le marchand — Ysengrin
- **Trotte** : « Je rachète tout, sans poser de questions. »

---

## 5. Les faits « états » à ajouter (pour que le trésor et le soutien se sachent)

**L'idée** : un état (le contenu du trésor, le nombre de paysans qui te suivent) n'est connu de personne. Ce qui circule, ce sont les **faits** qui en découlent. C'est par eux qu'un PNJ « a des infos » sur un état, et c'est sur eux qu'on peut mentir.

**Question ouverte (voir §7)** : ces faits servent-ils seulement à **informer** (panneau, dialogues), ou changent-ils aussi les **décisions** (un paysan qui croit que les gardes ne sont plus payés accepte plus facilement la grève) ?

| Fait | Qui le constate | Effet |
|---|---|---|
| « Le trésor a été volé » | le roi ou le capitaine qui voit le coffre vide | circule comme un vol |
| « Les gardes n'ont pas été payés » | chaque garde au jour 4 | circule ; les gardes en veulent au roi |
| « Untel refuse l'impôt » | la collectrice qui se fait refuser | circule ; le roi en veut au paysan |
| « Untel dit qu'il suivrait l'étranger » | celui à qui le paysan le dit | c'est ainsi qu'on « sait » qui te soutient |

---

## 6. Ce que ça remplace

**« Quoi de neuf ? » reste tel quel** (décision : il est important et marche bien).

Les questions actuelles « Que penses-tu de… ? », « Qui compte pour toi ? », « Voterais-tu pour moi ? », « La garde me suivrait-elle ? », « Le village me suivrait-il ? » sont **contenues dans le panneau**. On garderait seulement :
- « Que penses-tu de… ? » pour une personne précise qui n'est pas dans le panneau ;
- « Que va-t-il arriver à… ? » (gardes, roi) ;
- les **actions** (Dire que, Offrir, Aider, demander de cesser l'impôt, demander le coup d'État…).

---

## 7. À trancher par toi
1. **La découverte des 3 chemins** (§4, lignes « Trotte ») : qui doit dire quoi, et à quel moment (dès le début, ou seulement quand on est apprécié) ?
2. **Le nombre de lignes** : 5 faits et 5 personnes, ça te va ?
3. ~~Les étrangers~~ : tranché (paliers, 2 informations au minimum).
4. **Les faits « états »** (§5) : informer seulement, ou aussi peser sur les décisions ?
5. **L'audit** des mécaniques sans indice : voir `audit-indices.md`.
