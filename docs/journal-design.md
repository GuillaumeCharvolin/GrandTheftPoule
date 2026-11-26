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

