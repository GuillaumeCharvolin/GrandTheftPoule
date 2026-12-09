# Séance de conception : l'économie (à trancher par l'utilisateur)

> Retour de l'utilisateur : « l'économie n'a pas trop de sens ; les récolteurs se gavent de ressources hyper vite, même avec des outils ultra bof ; je comprends mieux pourquoi les œufs d'or valaient trop cher ».
> Ce n'est pas un réglage : c'est la règle de fond qui est à revoir. Claude propose ; l'utilisateur tranche les questions du §4 ; Claude fixe ensuite les chiffres en simulant.

## 1. Le diagnostic (les chiffres de la V1)
- **Les quantités sont énormes.** Par heure de travail, avec un outil en bois : 18 gerbes de blé, 15 bottes d'herbes, 14 moutons, 9 poissons, 4 pierres, 3 bûches (à la main : la moitié). Un fermier fait **environ 160 gerbes par jour**.
- **L'île produit 3 à 4 fois ce qu'elle mange.** Une personne mange 2,5 pains par jour, soit 10 gerbes. Avec 160 gerbes, un fermier nourrit 16 personnes. Or l'île n'a que 29 producteurs de nourriture (13 fermiers, 9 pêcheurs, 7 bergers) pour 153 habitants, dont 34 gardes et 16 nobles : chacun devrait en nourrir **environ 5**.
- **Pour que des montagnes se vendent à prix entiers**, une gerbe vaut 2 œufs. La ponte du jour (1 000 œufs) vaut donc 500 gerbes : c'est pour ça que la poule paraît pondre « trop ».
- **Personne n'a vraiment besoin des matières.** Le bois, la pierre et le fer ne servent qu'aux outils (qui durent 400 heures) et aux chantiers. Pour que les bûcherons et les carriers vivent, le marché **détruit 20 % de ses matières chaque jour** (les « chantiers du roi »).
- **L'économie tient grâce à des béquilles** (`choix-provisoires.md` §A) : le trésor paie la plupart des métiers, le marché est renfloué chaque matin, la nourriture est importée quand elle manque. Sans elles, en v0.8, des métiers entiers mouraient de faim.

**En une phrase** : on produit trop, on n'a besoin de rien, et le roi paie tout le monde. Rien ne pousse les gens à commercer.

## 2. Le principe proposé : des quantités crédibles, une vraie demande
1. **Peu d'objets, qui valent cher.** Un récoltant fait **une poignée par jour**, pas cent : *un fermier, ~20 gerbes par jour avec un outil de bois* ; *un bûcheron, ~6 bûches* ; *un carrier, ~4 pierres*. Chaque objet vaut **des dizaines d'œufs**. On voit son sac se remplir sur une journée, pas en une minute.
2. **Chaque producteur nourrit quelques personnes**, et l'outil fait la différence : à la main, on se nourrit à peine ; avec un outil de fer, on nourrit sa famille et on vend.
3. **Chaque matière a un besoin réel, tous les jours** (sinon, personne ne l'achète) :
   - la nourriture : manger (déjà là) ;
   - *le bois : le feu de chaque maison et de chaque atelier (un peu chaque jour)* ;
   - la pierre et le fer : les maisons, les ateliers, les outils, les armes (les chantiers, déjà là) ;
   - les outils s'usent pour de vrai (déjà là, mais plus vite).
4. **Le roi ne paie que ceux qui le servent** (la garde, la cour, l'intendance, décidé) ; **les autres vivent de leurs ventes.**
5. **Les marchands font circuler** : ils achètent là où il y a trop, revendent là où il manque (déjà là, mais aujourd'hui les marchés d'État le font à leur place).
6. **La poule pèse lourd**, mais pas plus que tout le reste : *avec ~20 gerbes par jour, un œuf vaut plus, et 1 000 œufs représentent par exemple le travail d'une dizaine de personnes*. Elle fait la richesse d'un royaume, pas celle de l'île entière.

*Le test change aussi* : en plus de « la population tient », il faudra vérifier que **chaque métier vit de son travail sans béquille**, et que les prix restent dans une fourchette sensée.

## 3. Ce que ça coûte
- Revoir les chiffres de tous les métiers, des recettes et des prix (un seul fichier, `reglages.ts`), et les œufs de départ de `pnj.json` si besoin.
- Retirer les béquilles une à une, en simulant à chaque fois.
- Ajouter le seul besoin nouveau proposé (le bois de chauffage), s'il est validé.
- À prévoir : plusieurs essais de simulation. La v0.8 a montré que tout est lié (la nourriture, les places, la population).

## 4. Les questions pour l'utilisateur
| # | Question | Proposition de Claude |
|---|---|---|
| Q1 | **L'échelle des quantités** : une poignée par jour (crédible), une vingtaine (moyen), ou on garde ? | une poignée à une vingtaine selon la ressource (le blé plus que la pierre) |
| Q2 | **La valeur d'un œuf** : on garde 500 000 œufs au départ et 1 000 par jour (et chaque objet vaut plus d'œufs), ou on réduit tout (moins d'œufs, une poule qui pond moins) ? | garder les œufs (ils sont déjà répartis dans `pnj.json`) ; les objets valent plus |
| Q3 | **Le besoin de bois** : un feu dans chaque maison et chaque atelier, chaque jour ? | oui : c'est simple, ça se voit (la fumée), et ça fait vivre les bûcherons |
| Q4 | **Les béquilles** : on les retire toutes (le roi ne paie que la garde, la cour, l'intendance) ? | oui ; garder seulement un « marchand d'État » par royaume, avec sa propre caisse, pas renflouée |
| Q5 | **Ce qui se récolte sans place** (pour le joueur et les journaliers) : le design dit que les forêts, les bois et le petit massif n'appartiennent à personne. | bois et herbes dans les forêts (déjà là), **pierre** au petit massif, **poisson à la ligne** depuis la rive (lentement, sans bateau) ; le blé, les moutons et le minerai restent aux places |
| Q6 | **Plusieurs personnes au même atelier** (4 outilleurs, 3 meuniers par moulin) : | **un seul tient le comptoir** (le propriétaire, le plus habile) ; les autres travaillent derrière, à l'établi ou à la meule, et on les voit travailler |
| Q7 | **Le rythme** (sa maison en 2 h de jeu, soit 12 jours) : un journalier doit-il pouvoir se payer une maison en bois en ~12 jours en travaillant bien ? | oui (c'est le rythme décidé) : les prix des maisons suivent la nouvelle échelle |

## 5. Les réponses de l'utilisateur (décidé)
- **Q1** : pas de chiffre à choisir : « il y a x habitants, ils ont besoin de x nourriture par jour, il y a x fermiers, donc il faut qu'ils produisent x blé pour que ce soit tranquille ; c'est de cette manière que tu dois fixer les valeurs ».
- **Q2** : « fais comme tu le sens », mais **les œufs d'or doivent être une chose qu'il fait sens d'avoir sur soi** (de petits œufs, comme des œufs en chocolat : **deux cents sur un riche, une dizaine sur un pauvre**, pas absolu). Et l'on dit **« œufs d'or »**, pas « œufs ».
- **Q3** : **pas de feu de bois**.
- **Q4** : **retirer les béquilles**, et faire fonctionner l'économie sur ce qui est décidé dans le design.
- **Q5** : (« sans place ? ») : *à redemander* (ce que le joueur et les journaliers peuvent récolter sans avoir de place).
- **Q6** : **oui** (un seul au comptoir, les autres à l'établi), **avec un système logique et réutilisable**, pas un cas écrit à la main.
- **Q7** : **oui** (une maison en bois en une douzaine de jours).

## 6. Ce qui a été fait (lot 1 des retours)
- **Les chiffres sont déduits des besoins** (`src/sim/production.ts`) : au départ, d'après `pnj.json`, on compte ce que l'île mange (chaque royaume se nourrit avec ses seules ressources : les plaines de pain, le port de poisson aux herbes, les montagnes de mouton cru tant que les herbes n'arrivent pas), ce qui s'use (les outils, les épées de la garde), ce qui se boit, ce que demandent les chantiers ; on en déduit **le rendement de chaque récolte** (de quoi couvrir le besoin avec ses récoltants, plus un quart : « tranquille ») et **le prix de base de chaque chose** (une journée de récolte vendue rapporte une journée de travail ; une chose fabriquée vaut ses matières plus le travail de l'artisan). **Les seuls chiffres posés à la main** : la valeur d'une journée (20 œufs d'or), la faim (un pain par jour), l'aisance, les durées d'usure, les heures de travail (`reglages.ts`, `economie.besoins`).
- **Ce que ça donne** (par heure, avec un outil de bois) : blé ~1,9 (un fermier, une quinzaine de gerbes par jour), mouton ~1,8, poisson ~0,8, herbes ~5 (le matin seulement), bûches ~0,9, pierre ~0,5, minerai ~0,1. Les prix : une gerbe ~1,5 œuf d'or, une bûche ~3, un pain ~5, un poisson aux herbes ~7, un outil de bois ~23, une épée ~80, une besace ~45.
- **Les œufs d'or de poche** : tous les œufs du départ divisés par 40 (`pnj.json`) : **12 500 en tout** (une vingtaine sur un garde, deux ou trois cents sur un noble riche, ~1 100 par trésor). **La poule pond 60 œufs d'or par jour** (≈ 4 paies de garde). Une maison : 120 / 240 / 480 ; un lit : 2 ; une place de métier : 40.
- **Les béquilles retirées** : le trésor ne paie plus que **ceux qui servent le roi** (la garde, la cour, l'intendance : 14 œufs d'or par jour, ils sont logés) ; plus d'import automatique de nourriture ; plus de « chantiers du roi » qui détruisaient les matières ; plus de paie plus forte quand le trésor est riche ; la laine attend les vêtements (V2).
- **Des règles nouvelles, toutes « Quand · Si · Alors »** (*choix de Claude, à valider*) :
  - **l'épée du garde s'use** (30 jours de service) : le capitaine lui en fait acheter une par le trésor (c'est ce qui fait vivre la forge) ;
  - **l'impôt ne touche que ce qu'on a au-delà de 30 œufs d'or** (le pauvre ne paie rien), et les boutiques paient sur leur caisse ;
  - **quand le trésor déborde (plus de 2 500), le roi ne lève pas l'impôt** cette semaine ;
  - **le marché du royaume** (l'étal du marchand d'État) : le trésor lui avance de quoi acheter s'il garde trois jours de paie pour les siens ; le marché lui rend ce qu'il gagne au-delà ;
  - **une caisse vide** : les tenanciers y remettent de leur bourse ;
  - **un garde ou un clerc impayé depuis 3 jours quitte sa place** (« trésor vide → moins de garde », décidé) ;
  - **un récoltant ou un artisan qui a faim, sans le sou, quitte sa place** (elle ne le nourrit plus) et redevient journalier ;
  - **les stocks** : chaque boutique garde au plus deux jours de ce qu'on lui demande ; le prix du jour suit le stock du royaume rapporté à deux jours de ce qu'il consomme (entre ×0,6 et ×1,8).
- **Le résultat** (400 jours sans joueur, `VIES_JOURS=400`) : la population passe de 138 à 127 (au plus bas 109) ; 159 naissances, 140 morts de vieillesse ; aucun trésor ne garde plus de 10 % de l'or ; la poule a changé de mains (rachetée, puis vendue par un roi usé).
- **Ce qui reste à surveiller** (le point faible) : **les morts de faim, environ 0,3 par jour** (autant qu'avec les béquilles) : surtout des journaliers (le bois à la main se vend mal), des gens des métiers des matières (bois, pierre, fer, outils, épées : ils vivent des chantiers et des outils qui s'usent), et quelques gardes d'un royaume au trésor vide ; **le port** va et vient (entre 22 et 36 habitants) ; beaucoup dorment par terre (le lit à 2 œufs d'or reste cher pour un journalier). *Pistes pour un prochain lot* : ce qu'on récolte sans place (Q5), un journalier qui va là où l'on paie, des chantiers du roi qui emploient des journaliers.

## 7. Les familles (demande de l'utilisateur pendant le lot 1)
- **Décidé** : « une maison en bois, un enfant ; en pierre, deux ; en fer, trois », et revoir l'héritage.
- **Fait** : `enfantsSelonStade` [0, 1, 2, 3] ; **l'héritage** : la maison va au conjoint, sinon à un enfant qui n'en a pas (celui qui y vit, puis l'aîné), le reste à l'aîné (avant : tout à l'aîné, même s'il avait déjà la sienne) ; *choix de Claude* : **un enfant de plus seulement si le couple a 80 œufs d'or par enfant** (sans cette condition, la simulation faisait un baby-boom, 244 naissances, puis une famine, 259 morts).
- **Résultat** (400 jours) : 138 → 124 habitants (au plus bas 110, au plus haut 147) ; 159 naissances, 141 morts de vieillesse, 137 de faim.

## 8. Après le lot 1 : « pas de règle triche » (décidé)
- **Ce que l'utilisateur a refusé** (essais de Claude, retirés) : *un récoltant qui s'arrête quand sa récolte ne se vend pas* (« pas organique, pas systémique ») ; *une nature qui repousse de ce que l'île consomme* (« je ne vois pas le lien réaliste entre la consommation de l'île et la récolte »).
- **Décidé** :
  - **un rendement par métier, écrit à la main** dans `reglages.ts` avec son calcul en commentaire (on raisonne une fois sur les besoins de l'île au départ) ; **en jeu : récolte = rendement × outil × forme**, rien d'autre ; si une simulation montre trop d'une chose, **on baisse son rendement de base** ; les prix de base aussi, à la main ;
  - **quand une récolte ne se vend pas** : on **va vendre ailleurs** (chez l'acheteur suivant, le même soir), on **garde ou on brade** (c'est normal), et plus tard **on change de métier** (S9, à concevoir : « plus tard ») ;
  - **une marge d'environ 30 % sur la nourriture** (pour qu'un outil cassé ou la faim ne fassent pas tomber un royaume) ;
  - **pas** de cueillette à la main pour l'affamé sans or (la règle 10 de `07-decisions.md` n'est pas faite) ;
  - **Q5** : **on peut récolter partout où quelqu'un récolte, à la main, lentement** (le joueur).
- **Réglé en simulant** (30 jours, ce qui se récolte et ce qui reste invendu dans les sacs ; puis 400 jours) : mouton, herbes, bûches baissés ; nourriture avec sa marge ; **le prix du jour** : le stock « normal » d'un marché est d'un jour de consommation (avant : deux jours, autant que ce qu'une boutique peut garder : le prix restait toujours au-dessus de la base, et au port les gardes ne pouvaient plus se nourrir).
- **Résultat** (400 jours) : 138 → 128 habitants (au plus bas 119) ; le port tient (38 → 32) ; 120 morts de faim (0,3 par jour), 160 naissances, 148 morts de vieillesse.

## 9. Plus rien à distance (décidé après le lot 1 bis)
L'utilisateur a demandé ce qui restait de « triche ». Claude a listé ce qui se faisait **à distance** (sans que personne ne se déplace) ; l'utilisateur a tranché, et l'ordre (de 1 à 6) :
1. **La boutique sans patron** : « personne ne possède la boutique : tous les herboristes possèdent l'herboristerie », celui qui tient le comptoir ou l'établi, c'est pareil. La boutique a **son inventaire (œufs d'or et objets)** ; quand ils travaillent, **c'est pour la boutique** ; **en fin de journée, chacun se paie selon son travail**, et l'on achète les ingrédients avec l'argent de la boutique. Même logique pour l'outillerie, les moulins, les tavernes… *Fait* : la boutique compte **les heures de chacun** (à la boutique, ou à cueillir pour elle) ; en fin de journée, **celui qui est là** prend sa part de ce qui dépasse la réserve (**60** œufs d'or, de quoi racheter), **au prorata de ses heures** ; celui qui n'est pas là sera payé quand il y repassera (ses heures l'attendent). **Plus personne ne remet de sa bourse dans la caisse** le matin. Le cuisinier mange ce qu'il y a dans sa boutique **s'il y est**.
2. **Chaque marchand a son étal** (« c'est plus organique ») : **sa caisse est sa bourse**, son stock ce qu'il a acheté ; il l'emporte s'il change de place, le replie s'il la quitte ou meurt (sa marchandise va dans son sac). **Sur la place pour l'instant**, mais **chaque marchand a son marché**. *Fait* : il achète en gardant de quoi manger (une journée) ; **le trésor n'avance plus rien au marché** (et ne lui reprend rien). Pour démarrer, les trois marchands de place ont **300 œufs d'or de plus** (pris aux trésors : le total reste 12 500).
3. **Le cadeau de naissance** : les parents donnent à l'enfant **l'épargne qu'ils gardaient pour lui** (80 œufs d'or) et **un repas chacun** ; il vit dès le premier jour (il naît dans leur maison, à son lit). **Demander à manger** : quelqu'un qui a faim, sans rien à manger ni de quoi en acheter, **va voir celui qui l'apprécie le plus** (au moins « ami ») et qui a plus d'un repas ; celui-ci lui en donne un (et l'avis de celui qui reçoit monte). **Plus de règle « l'enfant mange dans le sac de ses parents »** : la famille s'apprécie, l'enfant va les voir. *(L'utilisateur : il faudra veiller à ce que tout le royaume ne devienne pas ami ; les relations demanderont leur propre séance de réglage.)*
4. **La paie** : **c'est le capitaine qui la porte** (« c'est son travail ») : le matin, il va au trésor (au château, au donjon, au navire), prend la paie de tous, puis va voir chacun, le plus proche d'abord ; ceux qu'il n'a pas vus à 20 h ne sont pas payés ce jour-là ; ce qu'il porte encore, il le rend au trésor le lendemain. Sans capitaine, c'est le plus gradé des gardes. **Les constructeurs** : « c'est compliqué, on verra plus tard » ; **pour l'instant, le roi les paie comme des gardes** (le budget d'un chantier ne couvre plus que les matières).
5. **L'impôt seulement là où l'intendant passe** : sa tournée passe aussi par les boutiques ; ce qu'il n'a pas visité à 20 h **ne paie pas** cette semaine.
6. *(à faire ensuite)* l'épée achetée à distance par le trésor, les matières des chantiers, l'achat d'une maison, la vente de l'héritage, la poule usée vendue à distance.
- **Résultat** (400 jours, sans joueur) : 138 → 133 habitants (au plus bas 129, contre 119 avant) ; 105 morts de faim (0,26 par jour, contre 0,3) ; 160 naissances ; **aucun garde parti faute de paie** (le capitaine passe voir tout le monde dans la matinée). **À surveiller** : la population glisse vers les plaines (52 → 72 ; le port finit à 28, les montagnes à 33) ; les caisses des boutiques restent basses (elles paient tout ce qui dépasse 60) ; un marchand achète de tout jusqu'à 40 par objet (il peut s'encombrer de farine).

## 10. Les gardes partaient faute de paie (corrigé)
- **Correction de Claude** : le bilan du §9 disait « aucun garde impayé » ; c'était faux (lu dans la fin du journal, qui ne garde que ses dernières lignes). En réalité, ~70 gardes quittaient la garde en 200 jours. Le test `vies.test.ts` compte maintenant sur toute la simulation (gardes partis, jours de paie incomplète, migrations, chantiers du roi).
- **La cause** : le trésor allait de ~1 000 œufs d'or le jour de l'impôt à 0 avant le suivant. Le roi bâtissait juste après l'impôt ; l'impôt rapportait moins que la paie (plaines ≈ 1 000 contre 1 260 par semaine, montagnes ≈ 1 400 contre 2 050) ; le lot 2 avait creusé l'écart (pas d'impôt là où l'intendant ne passe pas, les boutiques versent leur caisse, les constructeurs payés par le roi, 300 œufs d'or pris aux trésors).
- **Fait** (l'utilisateur : « oui, fais-le » ; « on peut régler beaucoup de choses ; pose une question si quelque chose semble impossible ») :
  1. **Le roi garde de quoi payer les siens** (la règle décidée, enfin appliquée) : il ne lance un chantier que s'il lui reste ensuite la paie de tous jusqu'au lendemain de la prochaine tournée de l'impôt.
  2. Le capital des marchands vient du **coffre de la guilde** (625 → 25 ; il ne servait presque à rien) et non plus des trésors.
- **Essayé puis retiré** : l'intendant qui monte le taux selon les besoins (jusqu'à 50 %). Les gardes ne partaient presque plus (2 en 200 jours), mais en 400 jours la misère pousse les gens dans les bandes : effondrement (99 au plus bas ; port 18, montagnes 21).
- **Résultat actuel** (400 jours) : 46 gardes partis faute de paie ; 138 → 115 (au plus bas 114) ; les montagnes tombent à 16. **Pas mis en ligne.**
- **Le fond** : aucun royaume ne peut payer tous ceux que le roi paie (plaines ~200 œufs d'or par jour pour 252 de paie ; port ~160 pour 182 ; montagnes ~200 pour 420, avec 7 nobles, 16 gardes, 2 clercs, 5 constructeurs). **Questions posées à l'utilisateur** : quel levier (payer moins, payer moins de monde, les constructeurs payés à nouveau par le chantier, sur place, ou laisser la garde fondre) ; et la glissade vers les plaines (les naufragés y débarquent tous, et le roi des plaines leur bâtit des champs).
