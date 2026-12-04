# Brainstorm B4 — Les marchands et le village marchand (version 4, la plus récente en tête)

> 📌 **La synthèse `systemes.md` fait foi** : ce fichier garde l'historique des réflexions ; quand il diffère de la synthèse, c'est la synthèse qui a raison.

> **Version 2**, après les réponses de l'utilisateur à la première proposition de Claude.
> Légende : en **gras**, les décisions de l'utilisateur ; en *italique*, les propositions de Claude ; chaque règle nouvelle tient en une phrase.

## 0. Les réponses de l'utilisateur à la v1
- **Le marchand est omniscient sur les prix** : pas besoin de « prix qu'il a vus ».
- **Ce qu'il porte** : rien de spécial pour l'instant ; **il porte sur lui, avec plus de capacité qu'un paysan** (« un gros sac », tant pis pour le réalisme) ; **un sac qui s'améliore en trois paliers, peut-être, à voir**.
- **L'or au coffre du village marchand pose problème** : ça devient le meilleur endroit à attaquer, avec peu de protection, au milieu des trois royaumes.
- **Les bandits qui viennent vendre au village marchand** : **« chaud »**.
- **Qui fait respecter la loi au village marchand ?** Que se passe-t-il si on tue ou vole un marchand ?
- **Les marchands des royaumes et ceux du carrefour fonctionnent à peu près pareil** ; seuls changent **leur maison** et **le royaume à qui ils paient l'impôt**.
- **Idée de l'utilisateur** : **les marchands, une faction à part entière**, dans l'angle de la rivière comme on l'avait dessiné, **lourdement armée** : **peu nombreux mais très puissants**, **pratiquement impossibles à voler ou à attaquer**, **avec leur propre système de loi**. « Je ne sais pas trop comment l'articuler. »

## ★ Version 4 (après la remarque de l'utilisateur) — elle remplace les versions 2 et 3 là où elles diffèrent
> **Remarque de l'utilisateur** : « dans l'idée ça me va, mais je ne suis pas convaincu » ; **tous les marchands doivent pouvoir se faire attaquer** (une faction presque sans risque le dérange) ; **la guilde ne protège que dans le village**, **sur la route les marchands sont à leur charge** ; **la loi de la guilde, c'est quand on agresse un marchand au village** ; **les marchands négocient avec tout le monde : l'argent n'a pas d'odeur**.

| Sujet | Règle (v4) |
|---|---|
| **Tous les marchands** | **même fonctionnement** ; seuls changent **leur maison** (un royaume ou le comptoir) et **à qui ils paient l'impôt** (le royaume ou la guilde) |
| **À qui ils achètent et vendent** | **à tout le monde** : bandits, bannis, recherchés compris (**l'argent n'a pas d'odeur**) |
| **Sur la route** | **ils sont à leur charge** : **tous peuvent se faire attaquer**. *Leur protection : leur propre équipement (plus ils sont riches, mieux ils sont armés) et, s'ils le veulent, **une escorte prise sur l'ardoise** (la commande d'escorte revient)* |
| **La loi de la guilde** | **seulement au comptoir** (le village et ses abords) : *un vol, une agression, un meurtre commis là → **l'interdiction de commerce** avec tous les marchands de l'île, et **le prix du sang** pour se racheter* (**la sanction, qui plaît à l'utilisateur, est gardée**) |
| **Au comptoir** | **la guilde protège** : *les marchands présents défendent le village ; le coffre de la guilde y est à l'abri* |
| **Une attaque sur la route** | **la loi d'un royaume, pas celle de la guilde** : *comme pour tout crime (`10`), si quelqu'un l'a vu et le raconte à un garde, le coupable devient recherché dans ce royaume* |

*Ce que ça donne* :
- **Les bandits attaquent les marchands sur les chemins** quand ils sont plus forts (la règle des embuscades), **puis leur revendent le butin au comptoir** : l'argent n'a pas d'odeur, et le comptoir reste sûr parce que personne n'y attaque.
- **Un marchand riche et bien armé est rarement attaqué** ; **un petit marchand qui débute est une proie** : il prend une escorte, ou il prend le risque.
- **La seule zone vraiment sûre de l'île, c'est le comptoir.**

*Ce qui est retiré des versions 2 et 3* : la loi de la guilde partout sur l'île, les marchands « presque inattaquables », la séparation marchands d'État / marchands libres (sauf la maison et l'impôt), « ils n'achètent qu'aux gens en règle ».

### ★ Comment on entre et on sort de la guilde (idée de l'utilisateur : **les marchands d'État essaient de devenir marchands de la guilde s'ils s'enrichissent, et ceux de la guilde redeviennent marchands d'État s'ils s'appauvrissent : une tension, qui peut même être liée aux bandits**)

*L'échelle des marchands, de bas en haut* :

| Échelon | Comment on y entre | Comment on en sort |
|---|---|---|
| **Journalier** | sans place (`09`) | prendre une annonce de place |
| **Marchand d'État** | *une annonce de place de marchand dans un royaume (le tavernier l'affiche ; leur nombre dépend des maisons et des étals, géré par le roi)* ; ou la relève d'un marchand | *monter dans la guilde (en s'enrichissant), ou tomber journalier (ruiné)* |
| **Marchand de la guilde** | ***acheter sa place*** *: payer **le droit d'entrée** quand une maison du comptoir est libre (l'aubergiste l'affiche)* | ***ne plus pouvoir payer la cotisation*** *de la guilde → exclu : il quitte le comptoir et redevient marchand d'État (s'il trouve une place) ou journalier* |

| # | Règle (*proposition*) |
|---|---|
| E1 | *Quand une place de la guilde est annoncée · si un marchand a assez d'or pour **le droit d'entrée** en gardant de quoi commercer · alors il l'achète et s'installe au comptoir · sinon il continue d'épargner.* |
| E2 | *Chaque semaine, la guilde réclame **une cotisation** à ses membres · celui qui ne peut pas la payer est exclu, et **sa maison du comptoir revient à la guilde, qui l'annonce** (la chaise musicale, mais par l'or).* |
| E3 | ***Le seuil pour entrer est plus haut que le seuil pour sortir*** *: on ne fait pas l'aller-retour chaque semaine.* |
| E4 | **Validé : le droit d'entrée est cher, mais l'impôt est plus bas au comptoir** : **c'est pour ça que les marchands veulent devenir indépendants.** |

*Pourquoi on veut entrer, et pourquoi on peut préférer rester* :

| | Marchand d'État | Marchand de la guilde |
|---|---|---|
| Ce qu'il paie | l'impôt du royaume | le droit d'entrée, puis la cotisation |
| Ce qui le protège | *la garde de son royaume (la règle du capitaine : escorte s'il a assez de gardes)* | le comptoir, la seule zone sûre de l'île (son or y est à l'abri) |
| Ses avantages | *les commandes de son royaume (l'intendant, le roi)* | *le prestige ; commercer sans dépendre d'aucun roi* |

### La tension, et le lien avec les bandits
- ***Les royaumes perdent leurs marchands qui réussissent*** *: chaque marchand qui monte dans la guilde ne paie plus l'impôt au roi. **De quoi fâcher un roi** (pour plus tard : taxer les marchands de la guilde à l'entrée de ses villes, ou les interdire).*
- ***Les bandits font tomber les marchands*** *: un marchand d'État volé plusieurs fois s'appauvrit ; un marchand de la guilde qui perd ses chargements ne paie plus sa cotisation et redescend. **Les embuscades font bouger l'échelle.***
- ***Et l'argent n'a pas d'odeur*** *: **un bandit qui a amassé assez de butin peut acheter sa place dans la guilde** (sauf s'il est interdit de commerce pour un crime au comptoir). Il est à l'abri au comptoir… mais toujours recherché dans les royaumes où on l'a vu attaquer. **Un bandit devenu marchand**, sans une ligne de script.*
- *Dans l'autre sens : **un marchand ruiné, devenu journalier, qui souffre trop, peut finir bandit**, et tendre des embuscades à ses anciens collègues.*

### Le remplacement des marchands
- *Un marchand **d'État** qui meurt : **sa relève** (son apprenti) prend sa place ; sinon, **une annonce** dans son royaume.*
- *Un marchand **de la guilde** qui meurt : **sa maison du comptoir revient à la guilde, qui l'annonce** ; elle va au marchand d'État le plus riche qui veut monter (E1).*

---

## 1. (v2) L'articulation proposée : la guilde des marchands
***Tous les marchands de l'île forment une guilde. Le village marchand est son comptoir.*** *Elle répond aux trois problèmes d'un coup* :

| Le problème | La réponse de la guilde |
|---|---|
| Où garder l'or sans que ce soit le meilleur endroit à attaquer ? | **Au comptoir, que les marchands défendent eux-mêmes** : ils sont peu, mais **lourdement armés** |
| Qui fait la loi au village marchand ? | **La guilde, avec sa propre loi** (§3) |
| Que se passe-t-il si on vole ou tue un marchand ? | **La guilde ne poursuit personne : elle cesse de commercer avec vous** (§3) |

## 2. Pourquoi ils sont si puissants (sans règle spéciale)
- ***Parce qu'ils sont riches*** *: comme tout le monde, ils améliorent leur condition, et ils en ont les moyens ; **ils ont les meilleures armes et armures de l'île** (palier 3). Leur puissance **découle de la règle commune**.*
- *Conséquence, avec la règle des embuscades déjà décidée (`10`, H10 : une bande n'attaque que si elle est nettement plus forte)* : **une bande qui tombe sur un marchand le laisse presque toujours passer**. *Ils n'ont plus besoin d'escorte.*
- *Et un marchand qui s'appauvrit (qui perd son équipement) redevient vulnérable : la puissance n'est pas un privilège, c'est un état.*

## 3. La loi de la guilde : le commerce, pas la prison
| # | Règle | |
|---|---|---|
| G1 | ***Mêmes trois crimes*** *(vol, agression, meurtre), **contre un marchand, où que ce soit sur l'île**, ou **contre n'importe qui au comptoir**.* | *proposition* |
| G2 | ***Comment la guilde le sait*** *: **comme la garde, par des yeux** ; la victime ou un témoin le raconte **au premier marchand qu'il croise**, et **toute la guilde le sait** (triche assumée : la guilde tient un registre).* | *proposition* (reprend `10`, S1-S4) |
| G3 | ***La peine : l'interdiction de commerce*** *: **plus aucun marchand de l'île ne vous achète ni ne vous vend rien** (quelques jours pour un vol, plus longtemps pour une agression, **pour toujours pour un meurtre**).* | *proposition* |
| G4 | ***Le prix du sang*** *: **on peut se racheter** en payant la guilde (*pour un marchand, tout a un prix* ; c'est l'équivalent du pardon du roi).* | *proposition* |
| G5 | ***Au comptoir, les marchands se défendent eux-mêmes*** *: qui attaque au comptoir les a tous sur le dos.* | *proposition* |
| G6 | ***Ça se voit*** *: comme les étoiles d'un royaume, **une marque de la guilde** (*une balance barrée*) apparaît quand on approche d'un marchand ou du comptoir.* | *proposition* (reprend les étoiles, `10`) |

*Ce que ça donne* : **les bandits n'attaquent jamais les marchands**, parce qu'ils leur vendent leur butin (et qu'ils perdraient le seul endroit où le vendre). **Le comptoir est sûr parce que tout le monde en a besoin**, et parce qu'il est défendu.

## 4. Les marchands, tous pareils
- **Ils fonctionnent tous de la même façon** : **omniscients sur les prix**, ils achètent là où c'est bon marché et revendent là où c'est cher, et ils remplissent les commandes de l'ardoise. *Un peu de hasard dans la destination.*
- **Ce qui change** :
  - **leur maison** : dans un royaume (Perrine aux plaines, Mahiet aux montagnes, Alan au port), ou au comptoir (les itinérants) ;
  - **à qui ils paient l'impôt** : à leur royaume ; *ceux du comptoir paient la guilde* ;
  - **où est leur or** : *chez eux pour ceux des royaumes, au coffre du comptoir pour les autres*.
- **Ce qu'ils portent** : **un gros sac**, plus que tout le monde. *V10 : trois paliers de sac.*

## 5. Le comptoir (l'ancien « village marchand »)
- **Le siège de la guilde**, *dans l'angle de la rivière (là où il est sur la carte)* : les maisons des itinérants, **le coffre de la guilde**, l'auberge et son ardoise.
- **Le marché neutre** : **les bandits y vendent** (« chaud »), les bannis des royaumes aussi.
- *Pas de garde d'un royaume, pas d'étoiles : la loi, c'est celle de la guilde.*

## 6. Ce qu'on retire de la v1
- Les prix « vus lors de ses passages » (**omniscient**), la hotte, la mule et la charrette (**un gros sac**), le souvenir du chemin, l'escorte des marchands (**ils n'en ont plus besoin**), le marchand volé qui repart de chez lui (**on ne les vole presque jamais**).

## 7. Version 3 : marchands d'État et marchands libres
> Remarques de l'utilisateur sur la v2 : **« un peu bizarre : maintenant, qui attaque les marchands ? »** ; **la sanction de la guilde lui plaît** ; **quel rapport entre les marchands d'État et les marchands libres (du comptoir) ?**

*Proposition : deux sortes de marchands, avec la même routine mais pas la même loi ni la même protection. **C'est cette différence qui redonne des cibles aux bandits.***

| | **Marchand d'État** (Perrine, Mahiet, Alan) | **Marchand libre** (la guilde, le comptoir) |
|---|---|---|
| Sa maison | dans un royaume | au comptoir |
| Son impôt | **au royaume** | **à la guilde** |
| Sa loi | **celle du royaume** (la garde, les étoiles) | **celle de la guilde** (l'interdiction de commerce, le prix du sang) |
| Sa protection | **l'escorte de la garde** : *la règle du capitaine, déjà décidée : « beaucoup de gardes → il escorte les marchands »* | **sa propre force** (riche, donc bien équipé) |
| À qui il achète | **aux gens en règle** : *pas aux recherchés de son royaume* | **à tout le monde**, bandits et bannis compris |
| Son avantage | *les commandes de son royaume (l'intendant, le roi passent par lui)* | *il achète le butin à bas prix* |
| Son risque | **les embuscades** | presque aucun |

### Qui attaque les marchands, alors ?
- ***Les bandits attaquent les marchands d'État*** *: ils sont moins bien armés, et ne sont protégés que si la garde a assez d'hommes pour les escorter. **Ils revendent le butin aux marchands libres, au comptoir.***
- ***Les marchands libres ne sont presque jamais attaqués*** *: ils sont forts, et la guilde ferait cesser tout commerce. **Seuls ceux qui n'ont plus rien à perdre s'y risquent** : une bande déjà interdite de commerce, un désespéré… ou le joueur.*
- *Ce que ça donne, sans script : **la guilde profite des bandits** (elle rachète ce qu'ils volent aux royaumes). Les marchands libres ne sont pas des saints : **une zone grise**, entre les royaumes et les hors-la-loi.*

### Pour plus tard
- *Ce que peut faire un roi face aux marchands libres : les taxer à l'entrée de ses villes, ou les interdire (une décision du roi, avec les conflits et les poules).*
- *Ce que la guilde fait de son or (sinon il s'y entasse).*
- *Devenir marchand d'État (une annonce du tavernier) ou libre (une annonce de l'aubergiste du comptoir).*

## 8. Questions (v2)
1. **Tous les marchands membres de la guilde**, le village marchand devenu **son comptoir** : c'est l'articulation que tu cherchais ?
2. **Leur puissance vient de leur richesse** (le meilleur équipement), sans règle spéciale : d'accord ?
3. **La loi de la guilde = l'interdiction de commerce** (quelques jours, longtemps, pour toujours) **et le prix du sang** pour se racheter : d'accord ?
4. **La marque de la guilde** visible, comme les étoiles : d'accord ?
5. **Ceux du comptoir paient l'impôt à la guilde** : d'accord ? (*Que fait la guilde de son or ? À voir : sinon il s'y entasse, et l'économie se bloque.*)

## La guilde et la poule
- **La guilde refuse la poule, toujours** (décision de l'utilisateur) : **elle sait que ça attire la convoitise.**
