# Audit du jeu, côté joueur (déc. 2026)

> Demandé par l'utilisateur : « plein de petits trucs dans tous les sens qui rendent le jeu désagréable (quand on est roi, prendre le trésor est un vol ; on ne peut pas mettre des choses dans un coffre…) : fais l'audit toi-même ». Méthode : relire chaque action du joueur (`joueur.ts`, `ici.ts`, `loi.ts`, `dialogue.ts`, `ordres.ts`, `cour.ts`, les panneaux) et se demander, pour chacune : à qui est-ce, quel rôle a-t-on, ce qui se passe, ce qui devrait se passer.

## Corrigé (avec une règle générale à chaque fois)
| # | Ce qui n'allait pas | La règle |
|---|---|---|
| 1 | Roi, prendre dans son trésor était un vol ; on ne pouvait rien y déposer. Capitaine : pareil pour l'armurerie ; les saisies (même les siennes) aussi. | **À qui c'est** (`propriete.ts`) : à soi, à son conjoint, à personne ; au royaume : à ceux qui en ont la charge (roi : tout ; capitaine : armurerie et saisies ; intendant : trésor) ; une boutique : à ceux qui y travaillent. |
| 2 | Le coffre de sa maison : E rangeait tout sauf la nourriture, ou reprenait tout ; on ne choisissait rien ; pas de nourriture ; pas d'or. L'étal refusait la nourriture (un marchand ne pouvait pas vendre de pain). | **Un seul panneau pour tout ce qui garde des objets** (`contenants.ts`) : coffre, trésor, caisse, armurerie, étal, saisies, tombe. À gauche son sac (poser), à droite le contenant (prendre) ; 1 ou tout ; l'or aussi. Ce qui n'est pas à soi : on ne peut qu'y prendre, un vol (un seul par visite). |
| 3 | Le coffre des saisies (tes affaires après une arrestation) ne s'ouvrait jamais, alors que le jeu disait « on peut les y reprendre ». | Un bug : les coffres hors des maisons étaient sautés. |
| 4 | Marié, la maison de son conjoint restait fermée, son coffre était à voler, on ne pouvait pas y dormir. Roi, on ne pouvait pas dormir au château, et sa porte se fermait la nuit. | **Le foyer** : sa maison, celle de son conjoint, le logement de fonction de sa place. On y dort, la porte est ouverte. |
| 5 | Une place dans une boutique (outilleur, armurier…) ne faisait pas de toi un tenancier : pas de part de la caisse, jamais au comptoir, la caisse « à voler ». | **Collègue des PNJ** (décidé) : à son poste, E : travailler ; ses heures comptent comme les leurs (on t'achète, on fabrique) ; en s'arrêtant, on prend sa part de la caisse. |
| 6 | Achever un recherché ou celui qui vous avait attaqué n'était pas un crime. Le joueur garde qui faisait tomber un recherché ne l'arrêtait pas. | **Achever, c'est un meurtre**, sauf un ennemi en guerre (décidé). **Une seule façon d'arrêter** (`arreter`, loi.ts) : le garde PNJ et le joueur garde. |
| 7 | E parlait à quelqu'un dans son dos plutôt que d'agir sur ce qu'on regardait (le coffre devant soi). | On ne parle qu'à quelqu'un **devant soi**. |
| 8 | Des textes périmés : les traits « (bientôt : le combat) » alors qu'ils agissent déjà ; « a été ruiné : négocie mieux » (ce n'est pas codé) ; la caserne disait « les recherchés : personne (bientôt) » ; le carnet promettait « bientôt » l'adoubement (il existe). | Chaque texte dit ce qui est vrai ; la caserne donne la vraie liste des recherchés. |
| 9 | Le joueur marchand (son étal) et le joueur tavernier existaient dans le code, mais l'ardoise disait « pas encore pour toi » : inaccessibles en jeu. | Ce sont des places pour le joueur (le marchand part avec de quoi acheter sa marchandise : la règle des PNJ ; le tavernier est un collègue, et la taverne est son logement). L'intendant dit pourquoi pas encore. |
| 10 | Marié, ton conjoint ne venait jamais vivre chez toi. | **La famille suit la maison** (la règle des couples PNJ) : on vit dans la meilleure des deux ; un logement de fonction reste celui de son titulaire ; ton foyer est là où vit ton conjoint. |
| 11 | Rien ne se donnait de la main à la main (à manger à qui a faim, de l'or). | **Donner** (dialogue : 🎁) : le même panneau, où l'on ne fait que poser ; il s'en souvient (selon ce que ça vaut). |
| 12 | Dans la taverne, E ouvrait toujours l'ardoise (tout le bâtiment) : un tavernier à son comptoir ne pouvait pas travailler. Le dialogue répétait le lieu. | Un point précis (son poste, un coffre) passe avant ce qui couvre tout un bâtiment ; le lieu n'est plus répété. |

## Restent (notés, pas encore faits : à décider ou plus gros)
- **L'intendant** : pas encore jouable (il lève l'impôt, tient le trésor).
- **On ne peut pas agrandir sa propre maison** (les chantiers sont aux rois).
- **Le carnet ne suit pas la poule** (qui la tient : on ne le sait pas) — avec le grand chantier du carnet.
- **Seul le joueur fouille les réserves et les coffres** (pas les PNJ voleurs).

## Tests
`tests/tronc.test.ts` (à qui c'est ; achever et arrêter ; le collègue) ; scénarios `roi-tresor`, `collegue`, `maison`, `tresor`.
