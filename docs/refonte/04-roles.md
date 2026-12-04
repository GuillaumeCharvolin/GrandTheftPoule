# Séance 4 — Les rôles, les grades et les missions

> 📌 **La synthèse `systemes.md` fait foi** : ce fichier garde l'historique des réflexions ; quand il diffère de la synthèse, c'est la synthèse qui a raison.

> **Décisions de l'utilisateur** :
> - pas de figurants : tous les PNJ sont des PNJ à part entière ;
> - on oublie les rumeurs, les mensonges et le reste : on revient à des choses beaucoup plus simples ;
> - pas de réputation ni d'opinion à ce stade ;
> - **avant les listes, on redéfinit comment marchent les rôles, les grades et les missions** (parties A à E ci-dessous).
> Ce qui est en *italique* est une invention ou un choix de Claude, à garder ou à retirer.

# Partie A — Le modèle des PNJ (version 2, VALIDÉE par l'utilisateur)

> Mise en pratique : `05-personnages-types.md` (le patron de personnage et onze personnages types).

> La version 1 (catégorie × poste × grade) a été jugée **confuse et « designée de nulle part »**. Cette version part des **six critères de l'utilisateur**.

## A1. Ce que le modèle doit permettre (les critères de l'utilisateur)
1. **Du code réutilisable** : une structure de comportement commune, qui épouse les traits personnels du PNJ (il rentre à **sa** maison, il cultive **son** terrain).
2. **Remplacer facilement quelqu'un**, surtout à un poste important.
3. **De la souplesse** : l'intendant accompagné pour sa collecte, le marchand qui part vers une autre ville, sans tout casser.
4. **Des occasions pour le joueur** : modifier des comportements, attaquer ou aider les PNJ, et **incarner ces rôles**.
5. **De la place pour les nouveaux** : enfants qui grandissent, nouveaux venus, le joueur qui veut un rôle.
6. **Clair et évident** : on comprend le système dans les grandes lignes facilement.

## A2. Le modèle en cinq phrases
1. **Chaque PNJ a un rôle (ce qu'il fait) et ses affaires (sa maison, son lieu de travail, ses habitudes).**
2. **Le rôle écrit la journée une fois pour toutes** (« il dort chez lui, il travaille à son champ, le soir il va à son lieu du soir ») ; chaque PNJ la vit **avec ses propres affaires**.
3. **Chaque rôle fait partie d'une équipe, avec un chef et une relève connue** (la forge : le maître et son apprentie ; la garde : le capitaine, ses sergents, ses gardes). **Le grade, c'est la place dans l'équipe.**
4. **Quand quelqu'un meurt, sa relève prend son rôle et ses outils de travail le lendemain matin** ; la place qu'elle laisse est **libre**, et un nouveau peut la prendre (un enfant devenu grand, un nouveau venu, le joueur).
5. **Une mission est une parenthèse dans la journée** (aller quelque part, accompagner quelqu'un, apporter quelque chose) ; à la fin, le PNJ **reprend simplement ce que dit sa journée à cette heure-là**.

## A3. Les pièces, une par une

### Le rôle : une journée écrite une fois
Une journée est une suite de **moments**, la même pour tout le monde : **dormir, se lever, travailler, manger, le soir**. Le rôle dit seulement **ce que veut dire « travailler »**, et ses jours particuliers. Il n'y a que quatre façons de travailler, réutilisées par tous les rôles :

| Façon de travailler | Ce que fait le PNJ | Rôles |
|---|---|---|
| **À son lieu de travail** | il y reste et fait son geste | fermier (son champ), bûcheron (sa coupe), meunier (son moulin), forgeron (sa forge), mineur, garde de porte |
| **Tenir boutique** | il reste à son comptoir et vend | boulanger, tavernier, marchand, outilleur, herboriste |
| **Faire une tournée** | il suit un trajet, s'arrête en chemin | garde de ronde, berger, collecteur, marchand itinérant |
| **Siéger** | il reste à sa place et reçoit | roi, intendant, bailli, chef de bande |

- **Les jours particuliers sont écrits dans le rôle**, toujours les mêmes : « le jeudi matin, le fermier vend au marché » ; « le lundi, l'intendant fait la collecte ». *(Mise à jour : un peu de hasard est permis, par-ci par-là, voir `07-decisions.md` §6 ; les jours fixes sont remplacés par des décisions, voir `06-vie-organique.md`.)*

### Les affaires : ce qui rend chaque PNJ unique
| Affaire | Exemple | À qui elle est |
|---|---|---|
| **Sa maison** | la maison bleue près du moulin | **à la personne** (et à sa famille) |
| **Son lieu de travail** | le champ 3, la forge, la porte nord | **au rôle** : il passe à la relève |
| **Son logement de fonction**, s'il en a un | la caserne, la chambre au château | **au rôle** |
| **Ses outils de travail** | la hache, le marteau, les clés de la porte | **au rôle** |
| **Ses habitudes** | « taverne le lundi et le jeudi soir », « se lève à 5 h » | à la personne |
| **Sa famille** | sa femme, son fils (qui est aussi son apprenti) | à la personne |

C'est ce qui rend le code réutilisable. Le code n'écrit jamais « Gervais va au champ 3 » ; il écrit « **le fermier va à son champ** », et Gervais a le champ 3.

### L'équipe : le chef, les grades et la relève
> ⚠️ **Corrigé** (`12-traits.md`) : **l'équipe avec un patron pour les métiers n'avait jamais été validée** (invention de Claude ; l'idée d'équipe venait des groupes d'amitié). **Seules la garde, la noblesse, l'intendance et les bandes ont des grades.** Pas de passage automatique maître → apprenti ni parent → enfant : **une place libre va au meilleur candidat** (traits, puis relations).
Chaque rôle appartient à une **équipe** qui travaille au même endroit. **Le grade, c'est la place dans l'équipe ; la relève, c'est la place juste en dessous.**

| Équipe | Du chef au plus bas (les grades) |
|---|---|
| La cour | Roi → Héritier → Intendant → Chevaliers |
| La garde | Capitaine → Sergents → Gardes → Recrues |
| Un atelier (forge, boulangerie, taverne…) | Maître → Compagnon → Apprenti |
| Une ferme, un moulin, la mine, le quai | Le patron → les ouvriers → l'apprenti |
| Une bande | Chef → bandits |

- **Le chef donne les missions** de son équipe. **Il ne fait pas tourner l'équipe** : chacun suit sa propre journée. Un garde tient sa porte même si le capitaine est mort.
- **La relève est connue**, et le joueur peut la lire dans le carnet (« son second : Hugo »). Tuer le capitaine fait de Hugo le capitaine : c'est prévisible, donc ça se planifie.

### Le remplacement : une seule règle, le lendemain matin
**Une place vide est prise le lendemain à 6 h par sa relève, avec le lieu, le logement et les outils du rôle. Le crieur l'annonce** (« Hugo devient capitaine ! »).
- La relève monte d'un cran ; **c'est la place du bas qui se libère** (un apprenti, une recrue, un ouvrier).
- **Une place du bas libre est prise par**, dans l'ordre :
  1. un **jeune** de la famille qui a grandi ;
  2. le **joueur**, s'il l'a demandée ;
  3. un **journalier** (quelqu'un sans rôle, qui attend une place) ;
  4. un **nouveau venu** débarqué sur la plage.
- **Le journalier** : celui qui n'a pas encore de rôle loue un lit à la taverne et **travaille à la journée** chez qui veut bien. **Le joueur commence journalier.**

### La mission : une parenthèse, puis on reprend
- Une mission dit **où aller, qui suivre, quoi apporter, et quand elle finit**.
- **On ne retient pas « où il en était »** : à la fin de la mission, le PNJ regarde ce que dit sa journée à cette heure-là et y va. Interrompre, ajouter ou annuler une mission ne casse donc rien.
- **Pendant la mission, son lieu de travail est vide, et ça se voit** (la porte sans garde, la forge fermée).
- **Qui donne une mission** : le chef d'équipe à ses membres, et un rôle qui a un besoin écrit dans sa journée (« le lundi, l'intendant part collecter avec deux gardes »). S'il ne trouve personne de libre, il part seul.
- **Le joueur** peut en demander une, la faire à la place de quelqu'un, ou la faire échouer.

### Ce qui passe avant quoi (trois lignes, pour tout le monde)
1. **Une réaction** (quelques secondes) : fuir, se défendre, crier, arrêter si c'est un garde. Ensuite, on reprend.
2. **Une mission** en cours.
3. **Sa journée.**

## A4. Les exemples
**Gaspard, maître forgeron au port.**
- Rôle : forgeron (il travaille à son lieu de travail). Équipe : la forge (Gaspard, maître ; Lou, apprentie).
- Affaires : la maison du quai (à lui), la forge et le marteau (au rôle), la taverne le lundi et le jeudi soir (habitude).
- Si Gaspard meurt : le lendemain, Lou devient maîtresse forgeronne, avec la forge et le marteau. La place d'apprenti est libre : le fils de Lou quand il aura grandi, le joueur s'il la demande, ou un journalier.

**La collecte de l'intendant (souplesse).** Le lundi à 8 h, sa journée dit « collecte, avec deux gardes ». Il donne la mission « accompagner l'intendant jusqu'à midi » aux deux premiers gardes libres. Leurs portes sont vides jusqu'à midi.
- Le joueur peut en profiter pour entrer.
- Il peut aussi se proposer comme escorte.
- Il peut prévenir les bandits, ou les repousser.
À midi, les gardes reprennent leur journée, c'est-à-dire leur porte.

**Le marchand qui part au port (souplesse).** Sa journée dit « mardi : voyage au port, mercredi : marché du port, jeudi : retour ». Le voyage est une tournée comme une autre ; s'il cherche une escorte, c'est une mission qu'il donne, et le joueur peut la prendre.

**Le capitaine meurt.** Les gardes continuent leur journée. Le lendemain à 6 h, Hugo, son second, devient capitaine, un garde devient sergent, une recrue devient garde, et une place de recrue est libre.

## A5. Les critères, vérifiés
| Critère | Comment le modèle y répond |
|---|---|
| 1. Code réutilisable | une journée commune, quatre façons de travailler ; le rôle dit « son champ », les affaires disent lequel |
| 2. Remplacement facile | la relève prend le rôle, le lieu, le logement et les outils le lendemain à 6 h |
| 3. Souplesse | la mission est une parenthèse ; à la fin, on reprend la journée à l'heure qu'il est |
| 4. Occasions pour le joueur | journées prévisibles ; lieux vides pendant les missions ; relève connue ; missions à prendre ou à saboter ; rôles à occuper |
| 5. Place aux nouveaux | la place du bas se libère : jeune, joueur, journalier, nouveau venu |
| 6. Clair | les cinq phrases de A2 |

## A6. Questions
1. Les **quatre façons de travailler** (à son lieu, boutique, tournée, siéger) : il en manque une ?
2. **L'ordre pour la place du bas** (jeune, joueur, journalier, nouveau venu) : d'accord ?
3. **Le joueur commence journalier** : d'accord ?

# Partie B — Les listes (ANCIENNES : remplacées par `05-personnages-types.md` et `contenu/pnj.json`)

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
