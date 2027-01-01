# Les bandes : le camp, l'embuscade, le butin, le chef

**Code** : `bandes.ts` (entrer, revenir, le duel, arrestations), `embuscades.ts` (l'appel du chef, le guet, le péage, le butin), `garder.ts` (ce qu'on garde), `economie.ts` et `courses.ts` (le coffre commun, la part, le porteur), `societe/places.ts` (`noteDuChef`), `ordres.ts` (le joueur chef).
**Réglages** : `bandes`, `agenda.embuscades`, `agenda.defis`, `agenda.misere`, `traits.voleurApres`, `guerre.mortDansUnRaid`.

Trois camps (le lac pêche, la forêt cueille des herbes, le massif garde des moutons), chacun un chef et un coffre.

## Le camp est une boutique de plus (24/12)
- **Un coffre commun** près du feu : la récolte et le butin y vont ; on y mange ; un bandit sans épée y prend une épée ; ce qui est **en trop** est porté au marché par l'un d'eux, et l'argent revient dans le coffre.
- **Chacun prend sa part, le soir, selon ses heures** (récolte et embuscade), comme dans une boutique. Le trésor marche pareil pour les gardes, les nobles et les intendants (`pouvoir.md`).
- **Ce qu'on garde** (une seule règle, les gens et les coffres) : ce dont on a besoin (deux repas, son outil, son épée ; pour le camp : une épée par homme désarmé, deux repas par tête). Le reste est en trop.
- **Le remplir plaît** à ceux qui te voient (reprendre ce qu'on vient de poser ne compte pas). **Y prendre l'or au-delà de sa part**, c'est voler les siens. Un étranger qu'on voit y voler : la bande lui tombe dessus.
- **Un raid le pille**, une fois le chef pris. Les bandits ne descendent pas sous un plancher de faim.
- On dort dans une tente, une cabane ou une grotte du camp (un abri), le joueur aussi.

## Entrer dans la bande
- **Le chef choisit** (`noteDuChef`) : les **traits** (sans scrupules, courageux : +1 ; fort : +0,5 ; honnête, peureux : −1 ; frêle : −0,5), la **force** (à côté d'un homme ordinaire à mains nues) et **son avis**. Sous zéro, il refuse et dit pourquoi. Dix couchages par camp.
- **La misère** : le soir, celui qui a trop connu la faim, sans maison ni place, va à la bande la plus proche qui veut de lui. **Le joueur** le demande au chef, en face.
- **Le retour** : le bandit qui a de quoi s'installer revient dans un royaume qui annonce une place et ne le recherche pas. Il garde « a été bandit ».
- **Les traits qui restent** : « a été garde » (en quittant la garde : les gardes aiment, les bandits se méfient) ; « voleur » (au quatrième vol ; le joueur est prévenu la fois d'avant : les bandits aiment, les gardes et les honnêtes se méfient).

## L'embuscade
- Un jour sur deux, à 8 h, le chef tire un lieu au hasard (quatre par camp ; il renonce si un garde rôde) et **va chercher ceux qu'il veut, un par un** : au plus deux, parmi ceux qui sont près du camp. Un PNJ vient, sauf s'il le déteste. **Le joueur** répond : « Je viens » ou « Pas aujourd'hui » (−3) ; dire oui et disparaître : −12.
- Puis chacun son buisson, **de 9 h à 15 h** (mesuré : on y passe surtout de 9 h à 12 h et de 13 h à 15 h). **Le coup réussi, la bande rentre.**
- **La bande surgit quand sa proie passe au milieu** : bien plus forte → **attaque** ; à égalité → **péage au contact** ; plus faible → elle reste cachée. La force du joueur compte s'il est là. Le joueur victime : payer, se battre, fuir. Un bandit n'est pas une proie.
- Elle se bat ensemble, poursuit un fuyard un quart d'heure et **le lâche en territoire d'un royaume**.
- **Tous ceux qu'on voit attaquer sont recherchés** ; le joueur, s'il frappe. On assomme, on ne tue pas.
- **Le butin** (la même règle pour tous, le joueur victime aussi) : la moitié de la bourse, et ce qui tient dans le sac du voleur, le plus cher d'abord, **sauf les outils**. Le péage : de l'argent seulement. Un PNJ rapporte tout au coffre. **Le joueur garde ce qu'il prend, ou le met au coffre** : pas de punition, mais la bande l'apprécie s'il partage. Ses heures comptent dans les deux cas.
- La poule prise au joueur va au chef (elle ne se partage pas).

## Le chef
- **Le duel** : le combat ordinaire, au plus deux heures ; qui tombe a perdu et **meurt une fois sur dix** (la règle des raids), le joueur aussi. Ce n'est pas un crime ; le perdant en veut au vainqueur, et la famille d'un mort aussi. Le chef mort, **la bande vote** (`societe.md`). Le vainqueur est le chef, le perdant prend sa place. Fuir : personne ne gagne, l'autre t'en veut.
- **Un bandit ambitieux** qui n'aime guère son chef et se croit plus fort le défie. Si le chef est le joueur, il vient le trouver : se battre, ou lui laisser la place.
- **Le joueur chef** parle à ses hommes : « 🗡 L'emmener en embuscade » (le lieu ; n'importe quel jour, de 8 h à 15 h), et à un journalier : « 🗡 Le prendre dans la bande » (refus : honnête et pas affamé, ou de quoi vivre sans être sans scrupules). Personne ne décide à sa place.
- Un roi raide un camp quand ses gens y ont été trop souvent attaqués, ou s'il tient la poule (`guerre.md`).

## Tests
`tests/bandits.test.ts`, `tests/guerre.test.ts`. Scénarios : `coffre-de-bande`, `rejoindre-bande`, `appel-du-chef`, `duel`, `chef-de-bande`, `embuscade`, `raid-bandits`. Joueur automatique : la route `bande`.
