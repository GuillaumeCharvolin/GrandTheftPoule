# Les patrons : le château des plaines, avec des gardes devant

![](scene.png)

La scène ci-dessus se monte toute seule avec les cases des quatre planches. **Une case que tu remplis remplace mon brouillon ; une case vide le garde.**

| Planche | Vide | Avec mes brouillons | Le guide (noms et tailles) |
|---|---|---|---|
| 1. Les gens | [vide](1-gens-vide.png) | [brouillon](1-gens-brouillon.png) | [guide](1-gens-guide.png) |
| 2. Le château | [vide](2-chateau-vide.png) | [brouillon](2-chateau-brouillon.png) | [guide](2-chateau-guide.png) |
| 3. Le sol | [vide](3-sol-vide.png) | [brouillon](3-sol-brouillon.png) | [guide](3-sol-guide.png) |
| 4. Le décor et les armes | [vide](4-decor-vide.png) | [brouillon](4-decor-brouillon.png) | [guide](4-decor-guide.png) |

## Comment faire
- Dessine sur la planche vide ou sur le brouillon, **sans changer la taille de l'image**, et enregistre en PNG à fond transparent.
- Tout ce qui est hors des cases est ignoré : tu peux y mettre ta palette ou des essais.
- **Repères bleus** au bord des cases : la ligne du sol (les pieds) et le milieu. **Repère orange** : le cou, là où la tête se sépare du corps.
- Pas d'ombre au sol : elle est posée automatiquement.
- La muraille et le mur de côté se répètent bout à bout ; le bloc du chemin contient ses bords et ses coins.
- Une arme se dessine couchée, pointe à droite, **avec la main qui la tient**.
- Les vues de gauche sont le reflet des vues de droite.

Les planches rendues vont dans `rendus/`, sous le nom `1-gens.png`, `2-chateau.png`, `3-sol.png`, `4-decor.png` ; puis `python3 scripts/dessin/patrons.py` remonte la scène.
