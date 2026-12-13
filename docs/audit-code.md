# Audit du code (déc. 2026)

> Fait à la demande de l'utilisateur : ce qui est écrit en dur, ce qui est codé plusieurs fois pour la même chose, ce qui pourrait devenir une seule règle. **Rien n'est encore changé** : les propositions attendent son accord (ordre proposé à la fin).
> Le code : ~10 700 lignes (`src/sim` : la logique, `src/game` : l'affichage, `src/editeur` : l'éditeur), 17 fichiers de tests.

## 1. Ce qui est contraire aux règles de conception

| # | Où | Ce qui se passe | Règle touchée | Proposition |
|---|---|---|---|---|
| R1 | `economie.ts` (l'impôt, 20 h, tous les 5 jours) | **la cotisation de la guilde** : 10 % de la bourse des marchands libres part au coffre de la guilde, **à distance**, sans que personne ne vienne la prendre | rien à distance | à reprendre avec la guilde (étape 6) ; d'ici là, la retirer (elle appauvrit les marchands libres) |
| R2 | `societe/pouvoir.ts` (`marchandEtCommandes`) | le marchand **livre une commande d'ardoise depuis la place du marché**, alors que la boutique qui l'a passée est ailleurs (noté « provisoire ») | rien à distance | il va livrer à la boutique, comme le journalier |
| R3 | `familles.ts`, `places.ts`, `joueur.ts` | acheter une maison ou une place à la louée : **l'or va directement au trésor**, alors qu'on est à la taverne ; et **un PNJ achète une maison libre d'où qu'il soit** (pas besoin d'être à la louée) | rien à distance | l'or reste à la taverne (une caisse de la louée), que l'intendant vient chercher (comme l'impôt) — ou on paie au château |
| R4 | `societe/pouvoir.ts` (bâtir) | le budget d'un chantier passe **du trésor à la caisse du chantier** sans être porté | rien à distance | l'intendant le porte (comme la paie du capitaine) |
| R5 | `economie.ts` | **deux façons de payer et d'imposer** : la paie du matin et l'impôt « d'un coup », gardés pour le test de l'économie seule, à côté de la paie portée par le capitaine et de la tournée de l'intendant | une seule règle | garder une seule façon (le test de l'économie branche la société) |

## 2. Écrit en dur (ce qui devrait venir de la carte ou de `pnj.json`)

| # | Quoi | Où (exemples) | Proposition : une règle générale |
|---|---|---|---|
| D1 | **la liste des royaumes** `['plaines','port','montagnes']`, écrite **12 fois**, plus 3 constantes (`ROYAUMES` avec `hors`, `ROYAUMES_EN_GUERRE`, un `Set` dans `lieux.ts`) | bandes, poule, production, pouvoir (×3), familles, monde, dialogue, carnet… | une seule liste, lue dans la carte (les régions qui « appartiennent » à un royaume) |
| D2 | **les tavernes** (`taverne_plaines`…), écrites **3 fois** | `societe/commun.ts` (`TAVERNES`), `habitants.ts`, `HudScene.ts` | « la taverne d'un royaume » = le bâtiment `taverne` (ou `auberge`) de sa région |
| D3 | **le siège du roi** (`SIEGES` dans `habitants.ts`) et **le trésor** (`TRESORS` dans `pouvoir.ts`) : **la même table deux fois** | | « le siège » = le bâtiment château / palais / donjon / navire / trône de la région |
| D4 | **les casernes** (`CASERNES`) + `'capitainerie_port'` réécrit à part 4 fois | economie, habitants, guerre, loi (×2) | « la caserne » = le bâtiment caserne / capitainerie de la région |
| D5 | **les camps** `camp_lac / camp_foret / camp_montagne`, listés **4 fois** (bandes, guerre, production, ordres avec leurs noms), et **deux orthographes** pour la même chose (`camp_lac` dans `pnj.json`, `camp-lac` dans la carte : 6 conversions `replace('_','-')`) | | une seule orthographe ; la liste des camps = les régions de la carte qui appartiennent à un camp ; leur nom = le nom de la région |
| D6 | **les places de marché** (`'place des plaines'`, `'quai'`…) et **le travail des marchands** (`'les chemins'`), comparés comme du texte | economie (`PLACES`), habitants, escortes | « son marché » = la place (le puits) de la région de sa maison ; « marchand libre » = sans étal |
| D7 | **les métiers des gardes** lus dans le texte du travail (`'porte ou rempart'`, `w.includes('ronde')`, `'quai ou ronde'`) | habitants | des postes nommés dans `pnj.json` (porte, ronde, guet, caserne), ou choisis par le capitaine |
| D8 | **les couleurs des royaumes** : **deux palettes différentes** | `HudScene.ts`, `IleScene.ts` | une seule, avec la couleur des toits de la région (déjà dans la carte) |
| D9 | **65 distances en dur** dans `src/sim` (`< 1.2` ×10, `< 1.5` ×9, `< 0.5` ×8…) et **une vingtaine d'heures en dur** (vendre de 17 h à 19 h 30, se ravitailler de 8 h à 11 h, livrer de 15 h à 17 h, la bière à 20 h…) | economie surtout | tout dans `reglages.ts` (la règle du projet), avec un nom : « à portée de main », « à portée de voix »… |
| D10 | `ROYAUME_CARTE` : une table qui associe chaque royaume… à lui-même | `habitants.ts` | la supprimer |
| D11 | `'hors'` (le comptoir) : **16 cas particuliers** dans `economie.ts` | | le comptoir est un « lieu » comme un royaume, sans roi ni impôt : une propriété du lieu, pas des `if` |

## 3. La même chose codée plusieurs fois

| # | Quoi | Combien | Proposition |
|---|---|---|---|
| M1 | **suivre quelqu'un qui bouge** (recalculer le chemin quand il s'est éloigné ; tout près, marcher droit sur lui) | **7 versions** : le combat (`approcher`), les monstres (×2), l'escorte d'un marchand, l'escorte de l'intendant, la paie du capitaine, le rassemblement d'un raid ; chacune avec son seuil (0,3 ; 0,6 ; 0,8 ; 1,5) | **une fonction `suivre(qui, cible, distance)`** : c'est la source des bugs « va-et-vient » et « planté » vus en jeu |
| M2 | **le plus proche** d'une liste | ~15 fois à la main (tri, ou boucle `if (dd < d)`), 156 `Math.hypot` | `lePlusProche(liste, point, filtre)` |
| M3 | **« il / elle »** : 3 fonctions `il()` identiques + **30 fois** `genre === 'F' ? 'elle' : 'il'` en ligne ; `nom()`, `vivants()` redéfinis 3 fois | partout | une seule, dans un fichier commun |
| M4 | **qui est un garde de base** (`role garde` + grade `garde` ou `recrue`) écrit ~20 fois ; et **deux `gardesDe` différents** (dans `guerre.ts` : les soldats libres, chevaliers compris ; dans `escortes.ts` : les gardes de base) | | des noms clairs : `gardes(r)`, `soldatsLibres(r)` |
| M5 | **les réactions et les missions** construites à la main (16 réactions, 13 missions), chacune avec sa durée, sa bulle, sa raison | | `reagir(h, sorte, cible…)`, `confierMission(h, …)` |
| M6 | **les escortes** : celle de l'intendant (dans la tournée de l'impôt) et celle des marchands (nouvelle) | 2 | une seule « escorte » (qui, qui il protège, jusqu'où), qui servira aussi aux prisonniers et au roi |
| M7 | **deux tables de féminins** des métiers | `dialogue.ts` (`ROLES_F`), `societe/commun.ts` (`NOMS_ROLES`) | une seule |

## 4. Fragile (ça marche, mais un changement de texte casse le jeu)

| # | Quoi | Proposition |
|---|---|---|
| F1 | **des décisions qui lisent le texte affiché** de ce que fait quelqu'un : « la boutique est ouverte » si son activité contient `boutique` ou `travaille` ; la bière « si l'activité commence par `le soir` » ; l'escorte de l'intendant reconnue à `"escorte l'intendant"` ; la paie à `'porte la paie'` ; `=== 'dort'`… | chaque intention porte un **code** (`sorte: 'dort' | 'travail' | 'boutique' | 'escorte' …`) à côté du texte affiché |
| F2 | la sauvegarde liste à la main les champs du monde (`CLES` dans `sauvegarde.ts`) : un nouveau champ du monde oublié n'est pas sauvé (les monstres et les escortes ont été rangés dans la société pour l'éviter) | lister automatiquement, ou un test qui vérifie que tout champ est sauvé |
| F3 | les identifiants des étals (`etal_<id>`), des armureries (`armurerie_<royaume>`), de la poule (`depot:3`, `royaume:port`) sont des **textes à préfixe** reconstruits à plusieurs endroits | des objets, ou des fonctions qui les construisent et les lisent |
| F4 | le **prologue** existe encore (12 usages de `enPrologue`) alors qu'il est remplacé par la graine | le retirer (un test le vérifie encore) |

## 5. Les tests : ce qu'ils vérifient, ce qu'ils ne vérifient pas

- **79 tests, 17 fichiers**, lancés avant chaque mise en ligne. Ce sont surtout des **tests de non-régression** : chaque règle décidée a son test, pour qu'un changement ne la casse pas sans qu'on le voie. Cinq familles :
  1. **la carte** (`ile`) : on entre dans chaque bâtiment par sa porte, on atteint les camps et les points de vue, les rivières ne se passent qu'aux ponts, la vitesse de marche… ;
  2. **les journées** (`habitants`, `dix-jours`) : chacun a un lit et un travail atteignables, est au travail à 10 h, dort la nuit (sauf le quart de nuit), garde la raison de ses choix ;
  3. **une règle précise** (`joueur`, `combat`, `vue`, `poule`, `ordres`, `guerre`, `chantiers`, `gens`, `decouverte`, `sauvegarde`) : on met le monde dans une situation et on vérifie le résultat (« le roi est au-dessus des lois chez lui, pas ailleurs », « une sauvegarde rechargée vit exactement comme l'original »…) ;
  4. **l'audit** (`audit`, 25 jours avec une guerre) : des **invariants** vérifiés chaque jour (personne n'est planté loin de son but, l'or ne disparaît pas, les couples sont réciproques, pas de maison à un mort, les coups se donnent au contact…) ;
  5. **la santé sur la durée** (`vies` 120 jours, `economie`) : la population tient, l'or ne se perd pas, peu de morts de faim ; et **les 25 scénarios** du jeu (chacun promet un résultat).
- **Ce qu'ils ne vérifient pas** :
  - l'affichage (Phaser) : seulement des captures d'écran faites à la main ;
  - le ressenti : le rythme, la difficulté, la lisibilité, c'est toi qui le juges en jouant ;
  - les touches du joueur : les tests appellent directement les fonctions ;
  - 8 liens entre systèmes sans test direct (`liens.md`, marqués ⚠️ : l'impôt, la naissance, le banni…).
- **Une limite à connaître** : le monde est tiré au hasard, mais toujours avec la même graine dans les tests. Changer une règle change toute la suite des tirages, et fait parfois apparaître **un bug qui existait déjà**. Ça s'est produit deux fois cette semaine : le bandit sur une poche isolée du lac, le journalier envoyé de l'autre côté de l'eau. C'est utile (on les trouve), mais ça veut dire qu'un test peut « casser » sans que le changement en soit la cause.

## Ordre proposé (à valider)
1. **Les règles** (R1 à R5) : à décider avec toi, surtout R1 et R3.
2. **`suivre()`** (M1) et **le code des intentions** (F1) : ce sont eux qui causent les bugs qu'on voit en jeu (va-et-vient, planté, boutique « ouverte » au mauvais moment).
3. **Tirer de la carte** ce qui est en dur (D1 à D7) : une taverne, une caserne, un siège, un camp, un marché = « celui de la région ». Ça permettra d'ajouter un royaume ou un camp **en dessinant la carte seulement**.
4. Le ménage (M2 à M7, D8 à D11, F2 à F4).
