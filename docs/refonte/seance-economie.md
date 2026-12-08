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
