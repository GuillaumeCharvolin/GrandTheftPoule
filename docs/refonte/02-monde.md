# Séance 2 — le monde à l'échelle 1

> 📌 **La synthèse `systemes.md` fait foi** : ce fichier garde l'historique des réflexions ; quand il diffère de la synthèse, c'est la synthèse qui a raison.

## Décisions
- **Taille : l'île entière**, conçue et construite d'un bloc (décision de l'utilisateur : pas de nouveau MVP ; voir `00-methode.md`).
- **Les trois royaumes du GDD sont gardés**, à préciser.
- **Distance** : environ **5 minutes** (une demi-journée) pour passer d'un royaume à l'autre ; un monde petit et riche.
- **Un événement particulier chaque jour, dans chaque village.**
- **Les mêmes règles partout** (lois, coutumes) : les royaumes se distinguent par leurs ressources, leurs gens et leurs événements, pas par des règles différentes (sinon on perd le joueur).
- **Une journée = 10 minutes** de temps réel (comme la v0.2).
- **Un événement chaque jour** : chaque jour de la semaine a quelque chose de marquant.

## La carte (version 3, d'après les descriptions de l'utilisateur)
Détail complet : `cartes/ile.md` ; dessin : `cartes/ile.png` (données `cartes/ile.json`, l'utilisateur décrit, Claude dessine).
- **Le royaume des plaines est le premier royaume du joueur** ; la **plage d'arrivée** est au sud des plaines.
- **Les plaines** : moulins et champs de blé le long de la rivière (trois ponts, chacun avec son moulin ; zone des plaines, pas de conflit), puis la petite ville dense, puis le château sur sa presqu'île (pont-levis).
- **Le port** est bâti autour d'une **crique** ; pas de château, le **trône est sur le plus grand navire** au milieu de la crique ; la rivière s'y jette au sud de la ville.
- **Les montagnes** : la ville est à cheval sur la rivière (on traverse par la ville).
- **Hameaux** : deux pour les montagnes (ouest, est), un pour les plaines (moulins, au nord), un pour le port (fer, dans le marécage).
- **Forêt du nord** : collines autour d'un lac de volcan ; **forêt noire** : très dense, très longue ; pas de plage le long des forêts (rochers), on ne les contourne pas par la mer.
- **Trois bandes de bandits, chacune sa personnalité** : du lac (pêcheurs), de la forêt, des montagnes.
- **Le pont du confluent n'appartient à personne.**
- **Six chemins** (deux du port aux plaines, deux du port aux montagnes, un des plaines aux montagnes, la plage).
- **Sous-cartes** : chaque royaume, forêt, hameau aura sa carte détaillée, avec le même procédé.

## La carte : croquis n° 1 (utilisateur)
Image `cartes/ile-croquis-1.webp`, transcrite dans `cartes/ile.md`. En résumé : une île **ronde** ; au nord le **royaume des montagnes** (armée, murailles, salle du trône creusée dans la roche entre deux cascades, pierre et moutons, bâtisseurs) ; à l'ouest le **royaume portuaire** (peu de gardes mais bien armés, poisson et minerai du marécage, forgerons) ; au sud-est le **royaume des plaines** (très grand, fermiers, bois et blé, outilleurs, château sur une presqu'île à pont-levis) ; deux rivières qui se rejoignent au centre-sud et filent vers la mer à l'ouest ; deux grandes forêts et un petit massif, chacun avec un camp de bandits.

### Avis de Claude sur le croquis
- **Ce qui marche** : chaque royaume se reconnaît d'un coup d'œil (la salle du trône entre deux cascades, le château à pont-levis, le port) ; les rivières font des ponts des **passages obligés**, donc des lieux de jeu (péage, embuscade, guet, noyade) ; les ressources sont réparties pour obliger le commerce.
- **Le risque n° 1, l'échelle** : deux grandes forêts, un marécage, un massif, trois royaumes, en « 5 minutes d'un royaume à l'autre ». Une zone vide coûte du temps de marche sans rien apporter. *Proposition* : les zones sauvages petites mais **pleines** (un camp, une ruine, un maître caché, une cueillette), et une échelle dessinée sur la carte.
- **Le risque n° 2, le nombre de gens** : « très grand, beaucoup de fermiers ». Chaque PNJ nommé a une routine, une maison, des liens : c'est du contenu à écrire. *Proposition* : deux sortes d'habitants, les **PNJ nommés** (rôle, routine, envies, quêtes) et des **figurants** (fermiers anonymes qui travaillent et rentrent chez eux, sans fiche).
- **Le risque n° 3, trois camps de bandits pareils** : *proposition* : trois bandes de caractère différent (ex. brigands de montagne qui rançonnent la route, contrebandiers liés au port, braconniers des plaines).

## Repris du GDD (à confirmer)
- Une île en triangle : un royaume à chaque pointe, une zone sauvage au centre (forêt, collines, bandits, marchands), un fleuve qui descend de la Montagne vers la mer, des ponts stratégiques.
- **La Montagne** (moutons, pierre, forge), **les Plaines** (blé, bois, cuisine et herboristerie), **le Marais** (poisson, fer des tourbières, bâtisse). Une arme demande les trois.
- En paix au départ ; si l'un devient trop puissant, les deux autres s'allient contre lui.
- Environ 20 PNJ par royaume, des marchands itinérants, des bandits.

## Questions ouvertes
- **Réglé par la version 3** : plage d'arrivée, routes, hameaux, bandits (questions 3 à 5 et 7 ci-dessous). Restent : les métiers (1), le cycle des ressources (2), à qui sont le pont central, les forêts et le petit massif (6).
- **Croquis n° 1, à trancher** :
  1. Les métiers échangés avec le GDD (Montagne = bâtisseurs, Port = forgerons, Plaines = outilleurs ; le Marais n'est plus un royaume) : voulu ?
  2. **Le cycle des ressources** : qui a besoin de quoi chez qui ? (ex. le forgeron du port a besoin du bois des plaines pour son charbon, les plaines de la pierre de la montagne…) C'est ce qui fait circuler marchands et convois.
  3. **La plage d'arrivée** : où ? (entre deux royaumes, pour que le premier choix soit « vers lequel je marche ? »)
  4. **Les routes** : par où passent-elles, et quels ponts sont obligatoires pour aller d'un royaume à l'autre ? Le port est-il au nord ou au sud de la rivière finale ?
  5. **Les villages** : une ville par royaume seulement, ou une ville + des hameaux (fermes, moulins, mine, bergerie) ?
  6. **À qui sont** le marécage, les forêts, les ponts ? Qui les garde ?
  7. **Les trois camps de bandits** : même bande ou trois bandes différentes ? Sont-ils ennemis de tous, ou commercent-ils en secret avec un royaume ?
- La carte de l'île : croquis n° 1 fait (Excalidraw) ; prochaine couche : routes, plage, villages, échelle.
- La semaine : combien de jours ; la liste des événements, village par village.
- Combien de villages par royaume (une ville avec château + combien de villages ?).
