# Les commandes de l'ardoise, la louée, les chantiers

**Code** : `ardoise.ts` (les commandes), `chantiers.ts` (les chantiers), `societe/places.ts` (`louee`), `societe/pouvoir.ts` (qui ouvre un chantier, la fin d'un chantier, les marchands et l'ardoise).
**Réglages** : `ardoise` (durée, mieux payée, quantité), `chantiers` (matières et heures de chaque sorte, marge, `paieHeure`, `ouvriers`, le roi qui bâtit).

## L'ardoise (à la taverne de chaque royaume)
- **Une commande est le « Sinon » d'une décision qui existe déjà** : quand une boutique (ou un chantier) veut se ravitailler et que **personne ne vend ce qui lui manque dans le royaume**, elle l'écrit sur l'ardoise (une par boutique et par objet), au prix du jour, si sa caisse peut payer : **elle met cet or de côté** (décidé déc. 2026), il n'est plus dans la caisse ; elle ne peut pas le dépenser ailleurs.
- **Le joueur la prend tant que la taverne est ouverte** (`plages.ardoise`, 7 h-23 h ; décidé, 24/12 : une heure de louée, c'est 25 secondes) ; les places et les maisons restent à la louée. Les PNJ choisissent la leur à la louée. Le journalier prend ce qu'il sait récolter à la main (bois, herbes) ; le marchand prend celles d'ailleurs quand l'objet est moins cher là où il est ; le joueur peut en prendre plusieurs.
- **On est payé à la livraison**, avec l'or mis de côté (une commande prise est donc toujours payée). Échue (`ardoise.duree` jours), elle revient **mieux payée** si la caisse peut mettre le supplément de côté, plafonnée au prix maximal ; sinon au même prix. Retirée (le chantier fini), son or revient dans la caisse.
- *Décidé (retours V2)* : en cliquant sur une commande on lit clairement quand la prendre.
- **Les petites commandes** (décidé, T30, déc. 2026 : « dès le premier jour, il faut pouvoir faire quelque chose ») : une boutique qui a **moins de la moitié de son besoin** d'une chose qui se récolte à la main (bûche, pierre, herbes…) en demande un peu, **même si le marché en vend** : ce qu'on en récolte à la main en une journée de travail (`ardoise.petite` jours ; 2 bûches, 2 pierres, 15 herbes). C'est le premier travail d'un journalier ou du joueur sans le sou.
- **L'ardoise expliquée** (T30) : chaque ligne dit ce qu'on y gagne, ce qu'il faut faire (où récolter, à qui livrer, avant quand), et pourquoi on ne peut pas la prendre maintenant ; on clique pour la prendre.
- **Une commande se lâche pour mieux** (comme une place) : embauché au chantier (payé à l'heure), on lâche sa commande ; elle revient libre sur l'ardoise, et ce qu'on a déjà récolté reste à soi.
- *Provisoire* : le marchand livre depuis la place du marché (à distance).

## La louée (9 h : la décision ; on compte ceux venus à la taverne entre 7 h et 8 h)
Dans l'ordre : **les places** annoncées (les journaliers présents, et ceux d'un métier libre que la place paierait nettement mieux ; choisis par celui qui choisit pour la place), puis **les chantiers** qui embauchent, puis **les commandes**.

## Les chantiers (V2 : plus de constructeur)
- **Qui en ouvre** : le propriétaire qui a de l'épargne agrandit sa maison (bois → pierre → fer ; **le joueur de même, chez lui, à son coffre**) ; **le roi** quand le trésor déborde (il garde la paie jusqu'à l'impôt suivant), dans l'ordre : réparer ce qu'un raid a cassé, une place de plus là où l'on nourrit le royaume, agrandir une maison à vendre, un ouvrage (muraille, pont, route). Le joueur roi décide lui-même (son intendant).
- **Un chantier** = des matières et des heures de travail. Le payeur met le budget dans **sa caisse, posée sur place** (matières × marge + heures payées).
- **Il embauche à la louée** des journaliers (le mieux outillé d'abord) : jusqu'à `chantiers.ouvriers` quand les matières sont là, **un seul** pour aller les chercher sinon. L'embauché le reste jusqu'à la fin du chantier (ou jusqu'à ce qu'il trouve une place).
- **Les matières** : un ouvrier **prend l'argent dans la caisse, va acheter au marché du royaume, rapporte** les matières et le reste de l'argent. Si personne n'en vend dans le royaume : **une commande sur l'ardoise**.
- **Le travail** : de 8 h à la fin de la journée, sur place, quand les matières sont là ; **chaque heure est payée par la caisse** (`paieHeure`) ; **la vitesse dépend de l'outil** (comme récolter ; l'outil s'use) et des traits. *À terme : des outils de bâtisseur.*
- **Le joueur** peut travailler sur n'importe quel chantier : tenir E ; chaque barre pleine vaut une heure de travail, payée sur place (`geste.ts`).
- **Fini** : la maison grandit (le reste de la caisse et des matières va dans son coffre), une place s'ouvre (annoncée à la taverne), un lieu cassé retrouve son palier ; ses commandes s'effacent.
- *Provisoire* : le reste d'un chantier du roi retourne au trésor (à distance) ; **un chantier dont la caisse est vide s'arrête** (pas encore de règle) ; le joueur ne peut pas encore ouvrir un chantier sur sa maison.

## Tests
`tests/chantiers.test.ts` (embauche, matières à pied, paie, fin ; le joueur payé à l'heure), `tests/joueur.test.ts` (prendre et livrer une commande), `tests/ordres.test.ts` (le roi ouvre un chantier).
