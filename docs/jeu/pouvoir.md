# Le pouvoir : le roi, l'intendant (l'impôt), le capitaine (l'armurerie, la garde), les marchands

**Code** : `societe/pouvoir.ts` (chantiers du roi, armurerie, nombre de gardes et de chevaliers, dépôts au trésor, tombes du royaume, marchands et ardoise), `societe/intendance.ts` (l'intendant : l'impôt, la caisse de la louée), `ordres.ts` (le joueur chef), `economie.ts` (taux de l'impôt, armurerie).
**Réglages** : `economie` (paie et son plafond, franchise, taux, armurerie), `agenda.impot` (tous les… jours), `garde` (`joursPourFermer`, `joursPourOuvrir`, `joursSansPaie`), `chantiers` (le roi qui bâtit).

## Le trésor
Dans le bâtiment où siège le roi (le château, le navire, le donjon). Il reçoit la poule (quand le roi la tient), l'impôt, le prix des places et des maisons ; il paie la garde, la noblesse, l'intendance, l'armurerie, les chantiers du roi. **On y dépose ce qu'on porte pour lui en y passant** (`deposerAuxCoffres`).
**La paie (refaite le 24/12 : le trésor est un coffre commun, comme une boutique ou le camp des bandits)** : les gardes, les nobles et l'intendant y comptent leurs heures de service ; **le soir (18 h-21 h), chacun va prendre sa part**. Un plafond : 14 œufs d'or par jour. Un absent (raid, prisonnier) ne perd rien : ses heures l'attendent. Le joueur aussi : « 💰 ta part » en ouvrant le trésor ; au-delà, c'est un vol. Le roi ne touche plus de triple paie.

## Le roi
- **Bâtit avec ce qui déborde** (après le chantier, il lui reste la paie de tous jusqu'au lendemain de la prochaine tournée de l'impôt) : réparer, une place de plus, agrandir une maison, un ouvrage (voir `commandes-chantiers.md`).
- **Choisit ses chevaliers et son intendant** parmi les nobles, son capitaine parmi les gardes ; les nobles et le roi ont une épée (déc. 2026), qu'ils reprennent à l'armurerie quand elle casse, et se battent en dernier recours ; **peut pardonner un banni** ; **ne lève pas l'impôt** quand le trésor déborde.
- La guerre et la paix : voir `guerre.md`. Le vote de la cour : voir `poule-cour.md`.
- **Les chevaliers** (décidé, 24/12) : à la fois gardes et nobles. Ils se battent, défendent le royaume et partent en raid ; ils peuvent devenir roi ou intendant. Le reste (leur journée : ils ne bougent guère du château), plus tard.

## L'intendant (refait le 24/12)
**Un par royaume, choisi par le roi** (le clerc est supprimé). **Tout l'or qu'on lui remet, il le porte sur lui, puis le dépose au trésor** (l'or porté pour un coffre : `noyau.md`) : on peut le lui voler en chemin.
- **L'impôt** : tous les `agenda.impot.tousLes` jours, **le soir (19 h-minuit)**, escorté d'un garde, il passe par les maisons du royaume, la taverne, les boutiques, dans l'ordre du chemin. **Il fait payer ceux qu'il trouve là** (une fois par semaine chacun ; le joueur aussi) ; **où il n'est pas passé, on ne paie pas**. Une boutique paie sur ce qu'elle a au-delà de sa réserve. On donne ce qu'on a au-delà d'une franchise ; le taux suit la richesse du royaume, ou ce que fixe le joueur roi. Affamé, il mange d'abord.
- **La caisse de la louée** : quand une maison ou une place payante est à vendre, il est à la taverne de 7 h à 9 h ; **sans lui, pas de vente ce jour-là**. L'acheteur vient aussi.
- **Les tombes sans héritier, l'or du coffre des saisies** : il va en chercher l'or.
- **Le joueur intendant** : il prend la place à la louée (libre, ou en étant préféré à celui qui la tient : `societe.md`). Le soir de l'impôt, les portes sont sur sa carte, un garde l'escorte, **E devant une porte fait payer ceux qui sont là** (ou la raye s'il n'y a personne). À la louée, on le paie s'il est à la taverne. **Personne ne tient de comptes** : il dépose l'or au trésor (ceux qui le voient l'apprécient), ou il le garde (un trésor vide fait partir les gardes). Au trésor, il ne prend que sa part, comme les gardes et les nobles : **seul le roi peut tout prendre** (décidé, 24/12). Il ne peut rien se vendre à lui-même.

## Le capitaine : l'armurerie, la garde
- **L'armurerie** de sa caserne : il va chercher au trésor, avec sa part, de quoi racheter des épées ; les gardes y prennent une épée quand la leur casse ; un nouveau garde sans épée aussi. **Elle est privée** : on n'y commerce pas (on la pille ou on la vole).
- **Le roi décide du nombre de gardes et de chevaliers** (décidé, 24/12 ; 8 h, `leRoiDecideDuNombre`). Quelqu'un d'impayé depuis deux jours, ou pas un jour de paie au trésor : il ferme les places vides, sinon une tenue (de ceux dont il a le plus ; le moins bien vu s'en va). Trois jours de paie d'avance : il en ouvre une (de chevalier si un noble attend, sinon de garde). Un garde impayé trois jours s'en va (`quittentFauteDePaie`) : sa place ferme, personne ne reprend une place impayée. **Le joueur roi** le fait lui-même, avec son intendant (« 👥 Les gardes et les chevaliers »).
- Quand le joueur est capitaine (ou roi), **il donne lui-même les places** de sa garde (ou de la noblesse) : personne ne le fait à sa place.
- **Les escortes** (déc. 2026, `societe/escortes.ts`, réglages `escorte`) : les gardes restent en ville ; un marchand libre qui quitte une place chargé engage un garde libre tout près, l'attend, **le paie en main propre**, et le garde le suit jusqu'au marché suivant (ou 23 h). Au plus un garde sur quatre à la fois, ou **ce que décide le joueur capitaine** (« 🛡 Les escortes des marchands », à un de ses gardes).

## Les marchands
- Un marchand a **son étal** sur la place du marché **de son choix** (sa caisse est sa bourse), ou il est sur la route : il vend, achète ce qui vaut plus cher ailleurs, **remplit les commandes** de l'ardoise. La règle : `economie.md`. Ruiné, sur la route, il devient journalier.
- Le joueur marchand **pose son étal où il veut** (E, sur la place d'un marché), le replie dans son panneau ; on lui achète et on lui vend quand il s'y tient (avec sa bourse).
- *À venir : la guilde (Ysengrin Bonmarché) : un chef cupide, qui fixe l'impôt, démonte et vend un palier quand ça lui rapporte (décidé, 28/12 : `docs/feuille-de-route.md`).*

## Tests
`tests/audit.test.ts` (le joueur garde prend sa part au trésor, et pas plus), `tests/ordres.test.ts` (le roi : impôt, chantier ; le capitaine donne les places ; l'étal), `tests/combat.test.ts` (l'armurerie). `tests/intendant.test.ts` (l'or de l'impôt, la louée, être remplacé), scénarios `impot`, `intendant`, `acheter-maison`. `tests/roles.test.ts` (le nombre de gardes), scénario `roi-nombre`.
