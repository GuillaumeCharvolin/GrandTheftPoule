# Séance 4 — Les rôles, les grades et les missions

> **Décisions de l'utilisateur** :
> - pas de figurants : tous les PNJ sont des PNJ à part entière ;
> - on oublie les rumeurs, les mensonges et le reste : on revient à des choses beaucoup plus simples ;
> - pas de réputation ni d'opinion à ce stade ;
> - **avant les listes, on redéfinit comment marchent les rôles, les grades et les missions** (parties A à E ci-dessous).
> Ce qui est en *italique* est une invention ou un choix de Claude, à garder ou à retirer.

# Partie A — Le modèle des PNJ

## A1. Ce qu'on avait (v0.2)
- **Rôle** = une catégorie de personnage (garde, fermier, bûcheron, saunier, courtisan, marchand) ; chaque rôle avait **son emploi du temps écrit à la main** dans le code.
- **Grade / charge** = une variante dans la catégorie, donnée par nomination ou par vote (roi, capitaine, collecteur, tavernier) ; une charge pouvait **remplacer** l'emploi du temps (le roi, le tavernier).
- **Mission** = une tâche donnée par un PNJ gradé (collecte, escorte, nomination, pourvoir un poste, rapport, fouille), qui **prenait le dessus** sur l'emploi du temps d'un PNJ ordinaire.

## A2. Les limites que la v0.2 a montrées (dans le code et en partie)
1. **Tout dépendait des chefs.** La collecte demandait un collecteur vivant et des gardes qui acceptent de l'escorter. Un poste de garde vide attendait que le capitaine le remplisse. Une charge vide attendait que le roi ou le capitaine **l'apprenne**. Pour qu'ils l'apprennent, il a fallu ajouter le rapport des témoins, le recensement, l'appel du soir et le « il n'a pas rapporté l'impôt ». Une grosse machine, juste pour que les postes restent tenus. Si le chef mourait, c'était la panne (ta remarque sur le garde sans capitaine).
2. **Une pile de priorités à 7 étages** : hors d'état, réflexe, justice, écoute, demande, mission, routine, avec des « modes » d'entrée et de sortie. Les bugs venaient des passages d'un étage à l'autre :
   - « Hugo vient t'arrêter » répété en boucle ;
   - un garde en escorte ne pouvait pas arrêter ;
   - une mission effacée par une arrestation, et rien ne reprenait ;
   - le roi parti nommer quelqu'un, déclaré « disparu » à 9 h.
3. **Des catégories qui n'en étaient pas.** Fermier, bûcheron et saunier avaient exactement le même emploi du temps, au mot près (« travaille aux champs » / « coupe du bois » / « récolte le sel ») : c'était **le même rôle avec un lieu de travail différent** (ta remarque). À l'inverse, le tavernier était codé comme une *charge* (pour qu'il soit unique et remplaçable) alors que c'est un métier.
4. **Des cas particuliers partout**, cachés dans le code des emplois du temps :
   - le fermier au marché le jour 3 ;
   - la réunion des gardes le jour 4 ;
   - la fête du jour 5, sauf pour les gardes, le roi et le marchand ;
   - la ronde « par le pont une heure sur trois ».
   Chaque nouveau rôle ajoutait des exceptions.
5. **Des habitudes au hasard** (50 % de chances d'aller à la taverne…) : le joueur ne pouvait pas prévoir où serait quelqu'un, alors qu'un plan à la *Hitman* demande des journées **prévisibles**.
6. **Chaque mission avait sa propre petite machine** (étapes, demandes, refus, attente, plan B) : près de 300 lignes pour 6 missions.

## A3. La proposition : catégorie × poste × grade, et des missions qui remplacent le poste

### La catégorie : ce que des personnages ont en commun
Il y a **quatre catégories**. Chacune fixe **une journée type**, **des réactions** et **une échelle de grades**, les mêmes pour tous ses membres.

| Catégorie | Journée type (*horaires : choix de Claude*) | Réaction quand il voit un crime | Échelle de grades |
|---|---|---|---|
| **Le peuple** (tous les métiers) | 6 h lever · 7 h–18 h **à son poste** · 18 h–22 h **son lieu du soir** (fixe selon le jour : taverne le lundi et le jeudi, sinon chez lui…) · 22 h dormir | crie et s'enfuit | Apprenti · Compagnon · Maître · Bailli |
| **La garde** | **à son poste** pendant sa relève (jour 7 h–19 h ou nuit 19 h–7 h) · hors relève : caserne, ou son lieu du soir | poursuit et arrête | Recrue · Garde · Sergent · Capitaine |
| **La cour** | 8 h–18 h **à son poste** (trône, conseil, intendance, escorte du roi) · le soir : la grande salle | appelle la garde | Chevalier · Seigneur · Héritier · Roi |
| **Les hors-la-loi** | le jour au camp (dort, pêche) · **la nuit à son poste** (guet, embuscade, coup) | fuit, ou frappe si on le menace | Bandit · Lieutenant · Chef de bande ; Voleur · Maître voleur |

- Le joueur commence **sans catégorie** : il est **étranger**. Être **banni** est un statut, pas un grade.
- On change de catégorie par une **nomination** : un maître artisan peut être fait chevalier, un garde peut déserter chez les bandits.

### Le poste : ce qui différencie les gens
Un **poste**, c'est **un lieu + des horaires + une activité** (+ ce qu'il produit). Les postes font partie de la carte : le champ 3, la coupe du bois des plaines, le moulin 2, la forge, le comptoir de la taverne, la porte nord (jour), la porte nord (nuit), la ronde du pont, le trône, l'intendance, le guet du camp des bandits…
- **Le métier n'est que le nom du poste** : on est fermier parce qu'on tient un champ, bûcheron parce qu'on tient une coupe. Changer de métier, c'est changer de poste. Le fermier et le bûcheron ont **tout** en commun : même journée, mêmes réactions, mêmes grades.
- **Chaque poste a un titulaire, et le garde quoi qu'il arrive** : un garde tient sa porte pendant sa relève que le capitaine soit vivant ou mort.

### Le grade : un titre, pas un comportement
Un grade **ne change pas la journée**, c'est le poste qui la fait. Un grade donne :
1. **un insigne** (ce qu'on voit) ;
2. **des accès** (où l'on entre) ;
3. **des droits** sur sa catégorie : le haut de chaque échelle **affecte les postes**, **donne des missions** et **nomme** au grade du dessous. Par exemple, le capitaine affecte les gardes aux portes, et le maître prend un apprenti.

### La règle d'or : le monde tourne sans chefs
Les chefs **changent** les choses (affecter, nommer, envoyer en mission). Ils ne les **font pas tourner** : sans chef, chacun garde son poste. On remarque l'absence du chef parce que plus rien ne change, pas parce que tout s'arrête.

### Les places vides : une seule règle automatique (*choix de Claude*)
**Chaque matin à 6 h, un poste ou un grade vide passe automatiquement au suivant dans l'échelle** : le plus ancien du grade du dessous, ou l'apprenti du poste. **Le crieur l'annonce** sur la place (« Le sergent Hugo devient capitaine ! »). S'il n'y a personne en dessous, la place reste vide, et ça se voit (une porte sans garde).
- C'est la chaise musicale de la v0.2, sans la machine qui servait à l'apprendre (rapports, recensement, appel du soir).

### Les missions : elles remplacent le poste, pas la journée
1. **Une mission prend la place du poste** pendant les heures de poste ; la journée reste la même (on dort, on mange, on a son soir).
2. **Une seule à la fois, toujours avec une échéance.** Échéance passée, ou mission devenue impossible : retour au poste, sans rien de plus.
3. **Pendant la mission, le poste est vide, et ça se voit** : « la porte n'est plus gardée : le garde escorte le collecteur ». C'est une occasion pour le joueur, née d'une règle simple.
4. **Qui en donne** : ceux dont le grade a ce droit, aux membres de leur catégorie. Le joueur peut en demander.
5. **Une mission est un modèle commun** (aller à, suivre, apporter, rester à) : pas une machine par mission.

### Une seule liste de priorités, quatre lignes, la même pour tous
1. **Réaction** (quelques secondes ou minutes) : fuir, se défendre, arrêter, appeler la garde ; ensuite on reprend où on en était.
2. **Mission** en cours.
3. **Événement du jour** (le calendrier, écrit en données) : le marché du jour 3 remplace le poste du matin pour les fermiers ; la fête du jour 5 remplace le soir du peuple.
4. **Journée type** de sa catégorie, à son poste.

## A4. Tes trois cas, avec ce modèle
- **Le capitaine meurt.** Les gardes restent à leurs portes et à leurs rondes. Le lendemain à 6 h, le plus ancien sergent devient capitaine, le plus ancien garde devient sergent, et le crieur l'annonce. S'il n'y a plus de gardes, les portes restent vides.
- **Fermier, bûcheron, meunier, pêcheur, mineur…** C'est la même catégorie (le peuple), avec la même journée, les mêmes réactions et les mêmes grades. Seul le poste change.
- **Rôle, mission ou grade : qui l'emporte ?** Le grade ne décide jamais du comportement. La mission remplace le poste. La réaction passe avant tout, puis on reprend. Il n'y a rien d'autre à arbitrer.

## A5. Ce qu'on perd (à accepter ou non)
- **Le roi n'a plus à « apprendre »** une mort pour remplacer quelqu'un : la place est reprise le lendemain matin, quoi qu'il sache.
- **Les demandes refusables entre PNJ** (« je ne t'escorte pas, je ne t'aime pas ») disparaissent ; une mission donnée par un chef est faite.
- **Le vote** disparaît (déjà décidé).

## A6. Questions
1. Les **quatre catégories** (peuple, garde, cour, hors-la-loi) : est-ce qu'il en manque une ? Les marchands itinérants pourraient être un poste du peuple (« la route du port aux plaines »).
2. La **reprise automatique à 6 h**, annoncée par le crieur : d'accord ?
3. **Une mission vide le poste**, et ça se voit : d'accord ?

# Partie B — Les listes (à regrouper par catégorie une fois le modèle validé)

## 1. Les rôles

### Dans chaque royaume
| Rôle | Ce qu'il fait | Plaines | Montagnes | Port |
|---|---|---|---|---|
| Roi / Reine | gouverne, nomme, adoube | 1 | 1 | 1 (sur le grand navire) |
| Héritier(e) | l'enfant du roi, attend son tour | 1 | 1 | 1 |
| Intendant | tient le trésor, fait collecter l'impôt, commande les ressources | 1 | 1 | 1 |
| Capitaine de la garde | commande les gardes, arrête | 1 | 1 | 1 |
| Sergent | mène une ronde, entraîne les recrues | 2 | 3 | 1 |
| Garde | tient les portes, fait les rondes | 6 | 10 | 4 |
| Chevalier | escorte le roi, part en mission | 2 | 4 | 1 |
| Bailli | dirige un hameau | 1 (moulins) | 2 (ouest, est) | 1 (fer) |
| *Crieur* | annonce les nouvelles sur la place chaque matin | 1 | 1 | 1 |
| Tavernier, serveuse | la taverne : bière, repas, lits | 2 | 1 | 1 |
| Marchand | tient l'étal du marché, achète et vend | 1 | 1 | 1 |
| *Mendiant* | sur la place, voit tout | 1 | 1 | 1 |

### Propres à un royaume
| Royaume | Rôle | Ce qu'il fait | Combien |
|---|---|---|---|
| **Plaines** | Fermier | cultive le blé | 8 |
| | Meunier | fait la farine (un par moulin) | 3 |
| | Boulanger | fait le pain | 1 |
| | *Éleveuse de poules* | le poulailler : poules, œufs | 1 |
| | Bûcheron | coupe le bois des plaines | 2 |
| | Outilleur, *son apprenti* | fabrique les outils (*corde, crochet, pelle, filet, lanterne, hache*) | 2 |
| | Herboriste | remèdes | 1 |
| **Montagnes** | Berger | les moutons, la laine (les deux hameaux) | 4 |
| | Carrier | taille la pierre à la carrière | 3 |
| | Maître bâtisseur, maçons | construisent (murs, maisons, ponts) | 3 |
| | *Tisserand* | vêtements, déguisements, insignes | 1 |
| **Port** | Pêcheur | le poisson | 5 |
| | Mineur | le minerai (hameau du fer) | 4 |
| | Forgeron-armurier, *son apprenti* | armes, armures, clés, serrures | 2 |
| | *Charpentier de marine* | les barques, l'entretien des navires | 1 |
| | *Contrebandier* | rachète sans poser de questions | 1 |
| | *Maître voleur, voleurs* | la guilde des voleurs, sous les quais | 3 |

### Hors des royaumes
| Rôle | Où | Combien |
|---|---|---|
| Bandits du lac (pêcheurs) : un chef et sa bande | autour du lac du volcan | 5 |
| Bandits de la forêt (embuscades) : un chef et sa bande | la forêt noire | 5 |
| Bandits des montagnes (péage, rançon) : un chef et sa bande | le petit massif | 5 |
| *Aubergiste et gens du village marchand* | le carrefour du centre | 3 |
| *Marchands itinérants* | sur les chemins | 4 |
| Nouveaux venus | arrivent par la plage | 0 au départ |

**Total : environ 135 personnes.**

## 2. Les grades

| Échelle | Du plus bas au plus haut | Qui le donne |
|---|---|---|
| **Le rang dans un royaume** | Banni · Étranger · Habitant · Notable · Chevalier · Seigneur · Roi | le roi (et l'intendant pour habitant et notable) |
| **La garde** | Recrue · Garde · Sergent · Capitaine | le capitaine (le roi pour le capitaine) |
| **Les métiers** | Apprenti · Compagnon · Maître | le maître du métier |
| **L'ombre** | Voleur · Maître voleur ; Bandit · Chef de bande | le maître voleur ; le chef de bande |

*Insignes possibles* : un ruban pour notable, une épée et une cape pour chevalier, une chaîne d'or pour seigneur, la couronne ; un panache pour le sergent et le capitaine ; un tablier de maître pour les métiers.

## 3. Les missions

### Honnêtes
| Mission | Qui la donne | Exemple |
|---|---|---|
| Travail à la journée | tout artisan | aider aux champs, à la mine, au quai, au chantier |
| Livrer | artisans, intendant | porter la farine du moulin au boulanger ; le fer du port aux montagnes |
| Ramener | artisans, bailli | du bois, du minerai, du poisson, des herbes, un objet précis |
| Escorter | intendant, marchand, capitaine | le collecteur d'impôt, un marchand, un convoi |
| Garder un poste | capitaine | la porte, un pont, l'entrepôt, quelques heures |
| Patrouiller | capitaine, sergent | faire la ronde d'un chemin |
| Collecter | intendant, marchand | l'impôt, une dette |
| Porter un message | roi, intendant | une lettre à un autre roi, à un bailli |
| Retrouver | une victime, le capitaine | un objet volé, une poule échappée, une personne disparue |
| Arrêter | capitaine | un recherché |
| Chasser des bandits | roi, capitaine | une des trois bandes |
| Défendre un hameau | bailli | quand une bande attaque |
| Ravitailler | tavernier, intendant | la taverne en bière, la caserne en pain |

### De l'ombre
| Mission | Qui la donne | Exemple |
|---|---|---|
| Voler | guilde, bandits | un objet précis chez quelqu'un |
| Glisser | guilde | un objet dans la poche de quelqu'un |
| Détrousser | chefs de bande | un convoi, une escorte |
| Racketter | bandits des montagnes | le péage du chemin 5 |
| Faire évader | bandits, une famille | un prisonnier du cachot |

## 4. À compléter par l'utilisateur
*(ce qui manque, à ajouter ici)*
