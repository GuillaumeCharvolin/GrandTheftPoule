# Les règles de décision des PNJ (le cerveau commun)

> 📌 **La synthèse `systemes.md` fait foi** : ce fichier garde l'historique des réflexions ; quand il diffère de la synthèse, c'est la synthèse qui a raison.

> Relie le modèle des PNJ (`04-roles.md` : rôle, affaires, équipe, relève, mission) et la vie organique (`06-vie-organique.md` : besoins, moyens, économie).
> Version ultime (« v10 »), à écrémer ensuite ; les simplifications possibles sont notées « **V1 ?** ».
> Légende : en **gras**, ce qui vient des décisions de l'utilisateur ; en *italique*, les propositions de Claude. **Pas de chiffres ici** : les seuils (« quelques jours de réserve ») se fixeront plus tard.

## 1. Le format d'une règle (le même pour tout)
> **Quand** (un moment qui revient) · **Si** (ses besoins, ses moyens, ce qu'il voit autour de lui) · **Alors** (ce qu'il fait) · **Sinon** (son repli)

- Une règle ne cite **jamais une personne ni un jour précis** : elle parle de « sa maison », « son outil », « un marchand sur la place ».
- **Le repli existe toujours** : si rien n'est possible, il y a une façon plus lente de faire (**à la main**), ou d'attendre.
- **Le « Sinon » peut renvoyer à une autre règle** (décision de l'utilisateur) : les règles s'enchaînent (« Sinon → règle 2b »). Pour un même besoin, on a donc **une chaîne de règles**, essayées dans l'ordre ; la première possible gagne.

## 2. L'ordre des besoins (qui passe avant quoi)
*Quand deux règles s'appliquent en même temps, celle du besoin le plus urgent gagne* :
1. **Survivre** : fuir, se défendre (les réactions de `04-roles.md`).
2. **Manger.**
3. **Dormir.**
4. **Travailler** (son rôle, ou une mission).
5. **Améliorer sa condition** : son outil, puis sa maison.
6. **Fonder une famille.**

*C'est le seul ordre à retenir ; il vaut pour tout le monde, y compris les chefs.*

## 3. Les décisions de base (tout le monde)

### Le matin
| # | Décision | Si | Alors | Sinon |
|---|---|---|---|---|
| 1 | **Manger** | il a faim et a de quoi manger | il mange **la meilleure nourriture qu'il a** (*mouton + farine avant poisson + farine avant pain avant cru*) | voir la règle 10 (la faim) |
| 2 | **Remplacer son outil** | son outil est cassé, ou il n'en a pas | il **en achète un** (s'il y a un vendeur et qu'il peut payer en gardant de quoi manger) | il **le fabrique lui-même** s'il a les matières ; sinon il **travaille à la main** |
| 3 | **Améliorer son outil** | **il y a un marchand ou un artisan**, il peut payer **le palier au-dessus**, et il lui reste de quoi manger quelques jours | il l'achète | il garde le sien |

### La journée
| # | Décision | Si | Alors | Sinon |
|---|---|---|---|---|
| 4 | **Travailler** | il a un rôle (et pas de mission) | il récolte ou fabrique **à son lieu de travail** ; la quantité suit l'équation (palier de l'outil × forme) | **à la main**, s'il n'a pas d'outil |

### Le soir
| # | Décision | Si | Alors | Sinon |
|---|---|---|---|---|
| 5 | **Vendre** | il a récolté ou fabriqué | il **garde ce qu'il lui faut** (sa nourriture, les matières de son chantier) et **vend le reste** au meilleur acheteur présent | il garde tout (et ça peut se gâter : poisson et viande sans sel) |
| 6 | **Acheter à manger** | il a moins de quelques jours de réserve | il achète **la meilleure recette qu'il peut payer** | une moins bonne ; sinon du cru ; sinon rien (règle 10) |
| 7 | **Dormir** | — | **dans sa maison** ; sans maison, **un lit loué à la taverne** s'il peut payer | **par terre** (la forme baisse) |

### La fin de la semaine
| # | Décision | Si | Alors | Sinon |
|---|---|---|---|---|
| 8 | **Entamer un chantier** (améliorer sa maison) | **il a les matières du stade suivant, ou l'or pour les acheter**, sa nourriture est assurée pour quelques jours, et son outil est en état | il ouvre le chantier | il épargne encore |
| 9 | **Avancer son chantier** | un chantier est ouvert | **s'il peut payer un bâtisseur** en gardant sa réserve, il le fait venir (*le plus rapide qu'il peut payer*) | **il y travaille lui-même**, le soir et en fin de semaine (plus lentement) |

### À tout moment
| # | Décision | Si | Alors | Sinon |
|---|---|---|---|---|
| 10 | **La faim** | il a faim, sans nourriture ni or | il **récolte à manger à la main** (pêcher, cueillir) | → règle 10b |
| 10b | **La faim qui dure** | il a faim depuis longtemps | *il mendie* ; **la faim peut lui donner envie de devenir bandit** : il quitte son rôle et rejoint une bande | il s'affaiblit, tombe malade, **meurt de faim** |
| 11 | *Fonder une famille* | *maison stade 2 et seul* | *il cherche un conjoint* (comment : dépend des relations, §6) | — |
| 12 | *Avoir un enfant* | *maison stade 3, en couple, nourriture assurée* | *un enfant naît* | — |

**Les citoyens restent honnêtes** (décision de l'utilisateur) : le vol est l'affaire des bandits. Mais **la faim fait des bandits** : un village affamé (moulin cassé, farine volée) **grossit les bandes**, sans script. Ça s'arrête là.

## 4. Ce qu'il faut ajouter, au cas par cas (*la suite*)
- **Les règles des métiers** qui ne suivent pas exactement ce moule : le meunier (il achète du blé, il vend de la farine), le boulanger (il cuisine), **le marchand** (il achète à bas prix et va revendre où c'est cher), le pêcheur (son bateau).
- **Les règles des chefs** : l'intendant (l'impôt selon la richesse du peuple), le capitaine (escorte ou trésor selon le nombre de gardes), le roi (plus tard : les guerres, la poule).
- **Les règles des hors-la-loi** : quand le bandit attaque (un convoi qui passe, la faim au camp).
- **Les missions** : comment une décision devient une mission donnée à quelqu'un (le capitaine décide d'escorter, puis désigne des gardes).

## 5. Validé
- **L'ordre des besoins** : validé.
- **Le format** : validé, facile à transcrire ; **le « Sinon » peut être une autre règle**.
- **La faim** : les citoyens ne volent pas ; elle peut pousser à **devenir bandit**, et c'est tout.

## 6. Les relations (question de l'utilisateur : « un graphe de tout le monde, qui s'aime ou non : est-ce gourmand ? comment fait RimWorld ? »)

### Est-ce gourmand ?
- **Pour l'ordinateur, non.** 135 PNJ, c'est environ 18 000 paires ; un nombre par paire, c'est rien.
- **Le vrai coût est ailleurs** : la conception et la **lisibilité**. La leçon de la v0.2, c'est que des avis invisibles ne servent à rien. Une relation doit **se voir** et **changer des décisions**.

### Comment fait *RimWorld* (en gros)
- Chaque colon a **un avis sur chaque autre colon, de −100 à +100**. Cet avis est **la somme de souvenirs** (« on a bavardé », « il m'a insulté », « il m'a sauvé ») qui **s'effacent avec le temps**, plus des **éléments fixes** : la parenté (frère, mère…), les traits de caractère, l'apparence.
- **Les interactions** (bavarder, discuter en profondeur, insulter, tenter une approche) arrivent **quand deux colons sont proches**, plus souvent selon leurs traits et leur entente.
- **Le couple** : un colon tente une approche selon l'avis et l'attirance ; amants, puis fiancés, puis mariés. **Un avis très bas mène aux bagarres.**
- **Tout se voit** dans l'onglet « Social » : la liste des avis, et le détail de chaque avis (« +15 bavardé », « −20 m'a insulté »).
- *RimWorld* met **du hasard** dans les chances d'interaction et de réussite, et ça marche bien. **Le hasard n'est pas interdit chez nous** (correction de l'utilisateur) : un peu, par-ci par-là.

### Proposition pour nous (*Claude*)
1. **On ne connaît que ceux qu'on côtoie** : la même équipe, la même taverne, les voisins, ceux à qui on vend. **Le graphe se construit tout seul**, et il reste petit pour chacun.
2. **L'avis vient de peu de causes, toutes visibles** : **le temps passé ensemble** (travailler, boire à la même table) le fait monter lentement ; **les actes** (m'a vendu à manger quand j'avais faim, m'a aidé sur mon chantier, m'a frappé, m'a volé) le font bouger d'un coup. Les souvenirs s'effacent avec le temps.
3. **Le couple** : quand deux PNJ seuls **s'apprécient assez**, et que l'un a une **maison de stade 2**, ils peuvent se mettre en couple (*avec une part de hasard, comme une approche qui réussit ou non*). Ils s'installent dans la meilleure des deux maisons (§7). Ça règle la règle 11.
4. **Ce que ça change dans les décisions** : à qui je vends d'abord, qui j'aide quand il a faim, qui je suis chez les bandits (*on rejoint la bande d'un ami*), qui je fais venir sur mon chantier, avec qui je me mets en couple.
5. **Ça se voit** : dans le carnet (l'avis en mots, et pourquoi), et dans le monde (ils boivent ensemble, ils se saluent, ils s'évitent).
6. **Le joueur est dans le même graphe** que les PNJ.

### Validé
- **Le graphe des relations, tel que proposé, est validé.** (*Les paliers en mots de la v0.2 : ennemi, hostile, méfiant, connaissance, ami, proche, sauf avis contraire.*)
- **Le hasard : la règle (précisée par l'utilisateur)** :
  - **permis dans les choix des PNJ** : un marchand qui choisit un royaume plutôt qu'un autre, une interaction plutôt qu'une autre, une approche amoureuse qui réussit ou non ;
  - **interdit sur les conséquences d'une action** : pas de « j'essaie de voler, 70 % de chances que ça passe ». **Une action réussit ou échoue pour une raison qu'on peut voir** (on m'a vu ou non, j'ai l'outil ou non, il dort ou non).

## 7. Les maisons : à qui elles sont, et à qui elles passent
Question de l'utilisateur : en couple, une des deux maisons se vide. Revient-elle à l'enfant devenu adulte ? Si son propriétaire meurt, revient-elle au roi, qui la revend ?

*Proposition (elle reprend les deux idées de l'utilisateur)* :

| Quand | Ce qui arrive à la maison |
|---|---|
| **Deux PNJ se mettent en couple** | ils vivent dans **la meilleure des deux maisons** (le stade le plus haut) ; **l'autre reste à son propriétaire, vide** |
| **Une maison vide appartient à un couple** | **elle est gardée pour un enfant**, qui s'y installe **quand il devient adulte** (idée de l'utilisateur) ; *s'il n'y a pas d'enfant, le couple peut la vendre au royaume (de l'or pour lui)* |
| **Le propriétaire meurt** | la maison passe **à son conjoint**, sinon **à ses enfants** ; **sinon, elle revient au roi**, qui **la revend** (idée de l'utilisateur) |
| **Le royaume a des maisons à vendre** | elles vont à ceux qui n'en ont pas : **un nouveau venu, un journalier, un enfant devenu adulte, le joueur** ; *le prix suit l'offre et la demande, comme le reste* |
| *Le royaume a des terrains libres* | *le roi les vend pour qu'on y bâtisse une maison neuve* (une autre façon de faire entrer de l'or au trésor) |

- *Ce que ça crée* : des **maisons vides** qui se voient (à acheter, ou à cambrioler), une **raison pour le trésor** de gagner de l'or (revendre les maisons des morts), et **de la place pour les nouveaux** sans script : un village où l'on meurt beaucoup se remplit de maisons à vendre.

### Validé
- Le tableau est validé.

### Question
- Une maison vendue au roi : il la **rachète** (de l'or sort du trésor), ou il la **récupère seulement** à la mort sans héritier ?
