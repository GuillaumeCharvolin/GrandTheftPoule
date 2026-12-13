# Le pouvoir : le roi, l'intendant (l'impôt), le capitaine (la paie, l'armurerie, la garde), les marchands

**Code** : `societe/pouvoir.ts` (chantiers du roi, tournées de l'impôt, paie, armurerie, réserve de la garde, dépôts au trésor, tombes du royaume, marchands et ardoise), `ordres.ts` (le joueur chef), `economie.ts` (taux de l'impôt, armurerie).
**Réglages** : `economie` (paie, franchise, taux, armurerie), `agenda.impot` (tous les… jours), `garde` (réserve, `joursSansPaie`), `chantiers` (le roi qui bâtit).

## Le trésor
Dans le bâtiment où siège le roi (le château, le navire, le donjon). Il reçoit la poule (quand le roi la tient), l'impôt, le prix des places et des maisons ; il paie la garde, la noblesse, l'intendance, l'armurerie, les chantiers du roi. **On y dépose ce qu'on porte pour lui en y passant** (`deposerAuTresor`).

## Le roi
- **Bâtit avec ce qui déborde** (après le chantier, il lui reste la paie de tous jusqu'au lendemain de la prochaine tournée de l'impôt) : réparer, une place de plus, agrandir une maison, un ouvrage (voir `commandes-chantiers.md`).
- **Choisit la noblesse** (adoube) ; les nobles et le roi ont une épée (déc. 2026), qu'ils reprennent à l'armurerie quand elle casse, et se battent en dernier recours ; **peut pardonner un banni** ; **ne lève pas l'impôt** quand le trésor déborde.
- La guerre et la paix : voir `guerre.md`. La succession : voir `poule-cour.md`.
- *Retours V2* : les nobles ne bougent pas de la journée ; **leur trouver une vraie utilité** (à concevoir) ; aujourd'hui, les chevaliers sont des soldats (ils défendent et partent en raid).

## L'intendant : la tournée de l'impôt
- Tous les `agenda.impot.tousLes` jours, **le soir (19 h-minuit)**, l'intendant (escorté d'un garde) passe par les maisons du royaume, la taverne, les boutiques, dans l'ordre du chemin. **Il fait payer ceux qu'il trouve là** (une fois par semaine chacun ; le joueur aussi s'il est là) ; **qui n'est pas là ne paie pas** cette semaine. Une boutique paie sur ce qu'elle a en caisse au-delà de sa réserve.
- L'impôt : on donne ce qu'on a au-delà d'une franchise ; le taux suit la richesse du royaume. Le joueur roi le fixe (son intendant).
- **Les tombes sans héritier** : un intendant va en chercher l'or et le rapporte au trésor.

## Le capitaine : la paie, l'armurerie, la garde
- **La paie** (7 h) : le capitaine (sinon le plus gradé) va au trésor, prend la paie de tous ceux qu'il paie, **puis va voir chacun**, le plus proche d'abord ; ceux qu'il n'a pas vus ne sont pas payés aujourd'hui (l'absent en raid ou prisonnier n'est pas compté comme impayé). Ce qu'il porte encore, il le rend au trésor le lendemain.
- **L'armurerie** de sa caserne : il y prend chaque matin, avec la paie, de quoi racheter des épées ; les gardes y prennent une épée quand la leur casse ; une recrue sans épée aussi. **Elle est privée** : on n'y commerce pas (on la pille ou on la vole).
- **La garde** : trésor plein → une réserve est recrutée ; trésor vide → plus de paie → après quelques jours, les gardes partent (`quittentFauteDePaie`).
- Quand le joueur est capitaine (ou roi), **il donne lui-même les places** de sa garde (ou de la noblesse) : personne ne le fait à sa place.
- **Les escortes** (déc. 2026, `societe/escortes.ts`, réglages `escorte`) : les gardes restent en ville ; un marchand libre qui quitte une place chargé engage un garde libre tout près, l'attend, **le paie en main propre**, et le garde le suit jusqu'au marché suivant (ou 23 h). Au plus un garde sur quatre à la fois, ou **ce que décide le joueur capitaine** (« 🛡 Les escortes des marchands », à un de ses gardes).

## Les marchands
- Le marchand de place a **son étal** sur la place du marché (sa caisse est sa bourse) ; le marchand libre (sans tournée écrite : voir `economie.md`) va de place en place, vend tout, achète ce qui vaut plus cher ailleurs, **remplit les commandes** de l'ardoise (il les prend là où l'objet est moins cher). Le marchand ruiné devient journalier.
- Le joueur marchand a son étal : on lui achète quand il est là.
- *À venir : la guilde (Ysengrin Bonmarché).*

## Tests
`tests/audit.test.ts` (le joueur garde payé par le capitaine qui vient le trouver), `tests/ordres.test.ts` (le roi : impôt, chantier ; le capitaine donne les places ; l'étal), `tests/combat.test.ts` (l'armurerie). ⚠️ La tournée de l'impôt et la réserve de la garde n'ont pas de test direct.
