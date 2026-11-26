# Journal de design

Questions / réponses dans l'ordre chronologique.

## Q1 — Le nom et l'idée de départ

**Réponse :**
- Nom : référence à South Park (le « joker mexicain ») + « Royal » parce que le jeu est médiéval.
- Vision : bac à sable avec un maximum de possibilités, sur un monde très simple mais qui permet des choses très intéressantes.
- Style : 2D vue du dessus, graphismes simples (Enter the Gungeon / RPG Maker).
- Monde : une île avec 3 royaumes.
- Intérêt : liberté maximale, le monde réagit aux actions du joueur (référence : Kenshi).
- Concept signature : les **Jokers / rivaux**, PNJ spéciaux qui apparaissent selon le comportement du joueur et qui jouent comme lui, avec les mêmes mécaniques.

**Contexte projet :**
- Plateforme : PC.
- Profil : ingé info junior, peu d'expérience en dev de jeu, petit niveau en pixel art.
- Assets : générés automatiquement de préférence, retouches manuelles si besoin.
- Temps : quelques heures par semaine, loisir.
- Objectif : s'amuser, voir ce que Claude Code donne sur du jeu, tester des outils IA.

**Réflexions de Claude :**
- Risque n°1 : le scope. « Kenshi-like » + quelques heures/semaine → il faut viser un design *systémique* : peu de règles, mais qui interagissent entre elles, plutôt que beaucoup de contenu fait main.
- Les Jokers donnent leur nom au jeu → candidats pour être le cœur du design dès le MVP, pas une feature lointaine. Proche du système Nemesis (Shadow of Mordor), mais en plus symétrique : les Jokers utilisent les mêmes règles que le joueur.
- Avantage technique : si joueur et PNJ partagent les mêmes actions, on code les mécaniques une seule fois.

## Q2 — Histoires de gameplay

**Décision :** les Jokers sont au centre du jeu (validé).

**Méthode proposée par l'utilisateur :** générer beaucoup d'histoires de gameplay et garder les features qui reviennent dans le plus d'histoires.

**Histoires :**
1. **Devenir roi** : épouser la princesse et assassiner le roi. Pour devenir noble, il faut accomplir un acte incroyable. On peut manipuler deux royaumes pour qu'ils s'affrontent, puis mettre fin à la guerre ou se distinguer sur le champ de bataille.
2. **Héros du peuple** : travailler dans une ferme, jour et nuit, tout donner aux villageois, qui finissent par ériger une statue à ton nom.
3. **Marchand le plus puissant** : acheter et revendre entre les royaumes ; assassiner, ou faire assassiner, les opposants politiques pour maintenir la paix et le commerce.

**Analyse : features qui apparaissent**

| Feature | Roi | Héros | Marchand |
|---|---|---|---|
| Opinion / réputation des PNJ envers le joueur | ✅ | ✅ | ✅ |
| Rangs sociaux / titres (paysan → noble → roi) | ✅ | ~ | ~ |
| Relations entre royaumes (paix / guerre) | ✅ | | ✅ |
| Assassinat (soi-même ou commandité) | ✅ | | ✅ |
| PNJ importants nommés (roi, princesse, opposants) | ✅ | | ✅ |
| Économie : prix différents selon les royaumes | | ~ | ✅ |
| Travail / métiers | | ✅ | ✅ |
| Le monde se transforme (statue, nouveau roi) | ✅ | ✅ | ~ |
| Mariage / liens personnels | ✅ | | |
| Combat de masse (bataille) | ✅ | | |

**Réflexions de Claude :**
- Les trois histoires sont des **ambitions** : des voies vers un statut. Ça ressemble à une structure de jeu : le joueur choisit (ou découvre) une ambition, et le monde réagit.
- Socle commun aux trois : **opinion des PNJ + statut social + factions**. C'est probablement le cœur systémique.
- Lien avec les Jokers : un Joker pourrait être un PNJ qui poursuit **la même ambition** que le joueur, ou l'ambition opposée (tu vises le trône → un usurpateur rival apparaît ; tu deviens le héros du peuple → un tyran ou un bandit populaire émerge).
- Attention à l'« acte incroyable » : il faut qu'il soit *systémique* (par exemple, l'opinion d'un seigneur dépasse un seuil), pas une quête scriptée.
- Ces histoires couvrent des heures de jeu. Il manque encore la boucle **minute par minute**.

