# MVP : le village des Plaines

> ⚠️ Depuis l'incrément 3a, les comportements ne sont plus écrits par personne : ils viennent des **rôles** (voir `docs/roles.md`). Les tableaux de journée et de semaine ci-dessous restent la référence du résultat attendu.

> Proposition de Claude, à corriger. Sert de base au premier prototype jouable.

## 1. Carte schématique

```
                         NORD
  ┌────────────────────────────────────────────────────┐
  │  🌲🌲🌲 FORÊT 🌲🌲🌲            🏰 CHÂTEAU          │
  │  🌲 (bûcherons)  🌲            (palissade de bois)  │
  │  🌲🌲🌲🌲🌲🌲🌲🌲                  │                  │
  │                    🏠🏠  PLACE  ─┘                  │
  │  🌾🌾🌾🌾🌾        🏠  🍺 TAVERNE  🏠               │
  │  🌾 CHAMPS 🌾      🏠🏠  🌿 Herboristerie            │
  │  🌾🌾🌾🌾🌾                 │                        │
  │                             │          ~~~~~~~~~~~~ │
  │  ~~~~~~~~~~~~~~~~ RIVIÈRE ~~~~🌉 PONT ~~~~  route → │ (sortie : « ailleurs »)
  │                ~~~~         │                       │
  │  🏖️ PLAGE      ~~~~      ⬜⬜ MARAIS SALANTS        │
  │  (arrivée)    ~~~~                                  │
  └──────────────────── MER ───────────────────────────┘
```

- **Château** : une palissade et une grande maison en bois (les Plaines n'ont pas de pierre). Le trésor du royaume y est gardé.
- **Place du village** : maisons, taverne, herboristerie. Point de rencontre.
- **Champs de blé** à l'ouest, **forêt** au nord-ouest.
- **Rivière** qui traverse le sud de la carte jusqu'à la mer. Un seul **pont**, sur la route qui sort de la carte.
- **Plage** au sud-ouest : là où arrivent le joueur et le Joker.
- **Marais salants** au sud-est, près de la mer.
- **Sortie de carte** à l'est, après le pont : mène « ailleurs » (les autres royaumes, hors MVP). Seule exception temporaire au pilier « tout est organique ».

## 2. Les 20 habitants (+1 marchand)

| # | Nom | Classe | Rang | Maison | Liens |
|---|---|---|---|---|---|
| 1 | **Aldric** | Roi | Roi | Château | Veuf, père d'Isaure |
| 2 | **Isaure** | Héritière (jeune) | Noble | Château | Fille d'Aldric, célibataire |
| 3 | **Ermengarde** | Noble, collecte l'impôt | Noble | Château | Mariée à Hugo |
| 4 | **Baudouin** | Noble, intendant du grenier | Noble | Grande maison sur la place | Marié à Berthe |
| 5 | **Hugo** | Capitaine des gardes | Garde | Château | Marié à Ermengarde |
| 6 | **Gautier** | Garde | Garde | Caserne du château | Ami d'Enguerrand |
| 7 | **Roland** | Garde | Garde | Caserne du château | Rival de Thibaut |
| 8 | **Thibaut** | Garde | Garde | Caserne du château | Rival de Roland |
| 9 | **Colin** | Messager (jeune) | Garde | Caserne du château | Neveu de Fulbert |
| 10 | **Mahaut** | Maîtresse herboriste | Artisan | Herboristerie | Mariée à Arnaud, mère de Perrin |
| 11 | **Perrin** | Apprenti herboriste (jeune) | Artisan | Herboristerie | Fils de Mahaut et Arnaud |
| 12 | **Gervais** | Aubergiste | Artisan | Taverne | Marié à Aude |
| 13 | **Berthe** | Fermière | Paysan | Grande maison (Baudouin) | Mariée à Baudouin : **canal d'infos noblesse ↔ village** |
| 14 | **Josse** | Fermier | Paysan | Ferme | Marié à Guillemette |
| 15 | **Guillemette** | Fermière | Paysan | Ferme | Mariée à Josse |
| 16 | **Raoul** | Fermier | Paysan | Petite ferme | Célibataire, jaloux de Josse |
| 17 | **Arnaud** | Bûcheron | Paysan | Herboristerie (Mahaut) | Marié à Mahaut |
| 18 | **Enguerrand** | Bûcheron | Paysan | Cabane en lisière | Célibataire, ami de Gautier : **canal d'infos gardes ↔ village** |
| 19 | **Aude** | Saunière | Paysan | Taverne (Gervais) | Mariée à Gervais |
| 20 | **Fulbert** | Saunier | Paysan | Cabane aux marais | Frère d'Aude, oncle de Colin |
| + | **Ysengrin** | Marchand itinérant | Sans titre | Aucune (vient d'« ailleurs ») | Vient chaque jour de marché |

**Pourquoi ces liens :**
- Deux **canaux d'information** entre classes : Berthe (noblesse ↔ fermiers) et Enguerrand (gardes ↔ bûcherons).
- Deux **rivalités** (Roland/Thibaut, Raoul/Josse) : des PNJ qu'on peut monter l'un contre l'autre.
- Une **succession** simple : si Aldric meurt, Isaure devient reine. L'épouser = devenir roi par alliance.
- Un **savoir-faire** fragile : seules Mahaut et Perrin connaissent l'herboristerie (remèdes et poisons).

## 3. Une journée type (~10 min réelles)

| Moment | Durée | Paysans / artisans | Gardes | Couronne |
|---|---|---|---|---|
| 🌅 Aube | ~1 min | Se lèvent, quittent la maison | Relève de la garde | Se lèvent |
| ☀️ Journée | ~5 min | Travaillent (champs, forêt, marais, boutique) | 2 gardes au château (dos au mur), 2 en patrouille ensemble | Affaires au château |
| 🌇 Soir | ~2 min | Taverne (pas tous : certains rentrent) | 1 ou 2 gardes de repos à la taverne | Dîner au château |
| 🌙 Nuit | ~2 min | Dorment | 2 gardes de nuit (dos au mur), les autres dorment | Dorment |

La taverne du soir est le **moment clé des rumeurs** : les PNJ présents s'y échangent des faits.

## 4. La semaine (5 jours)

| Jour | Événement | Opportunité pour le joueur |
|---|---|---|
| **1** | **Collecte de l'impôt** : Ermengarde et un garde font le tour des maisons, puis rapportent l'or au château. | Voler l'or en route ; ou les maisons, ruinées, deviennent mécontentes. |
| **2** | **Départ du messager** : Colin part le matin vers l'est par le pont, revient le soir. | Intercepter le message (l'histoire du pont). |
| **3** | **Jour de marché** : Ysengrin arrive sur la place, les fermiers vendent leur blé. | Acheter, vendre, voler sur les étals, se faire connaître. |
| **4** | **Réunion des gardes** au château le soir : ils partagent tout ce qu'ils savent et Hugo met à jour les statuts légaux. | Faire taire un témoin **avant** le jour 4. |
| **5** | **Fête à la taverne** : presque tout le village y passe la soirée. | Les maisons sont vides ; la rumeur circule très vite. |

## 5. Le Joker du MVP

- **Naissance** : arrive par la plage si le joueur ne fait rien de marquant pendant ~2 jours (pour les tests, on pourra forcer son arrivée).
- **Objectif simple** : **devenir l'homme le plus riche du village**, en volant (le trésor, l'or de l'impôt) et en revendant au marchand.
- **Verbes utilisés** : les mêmes que le joueur (prendre, poser, attaquer, parler, acheter).
- **Traces qu'il laisse** : il est « Étranger » (sans titre) et ne suit **aucune routine de classe** ; on le voit rôder la nuit près du château ; des objets disparaissent ; les PNJ parlent d'« un étranger » à la taverne.
- **Objectif de test** : le joueur peut-il le repérer, le dénoncer aux gardes ou le battre de vitesse ?

## 6. Objets du MVP

- **Or** (pièces), **pain**, **sacs de blé**, **sel**, **bois**.
- **Armes** : dague, épée (gardes), mains nues.
- **Tenues** : vêtements de paysan, uniforme de garde, habit de noble, capuche.
- **Herboristerie** : remède, **poison** (achetable chez Mahaut si elle t'apprécie assez).
- **Poules** : quelques-unes près des fermes, pour les vols de bétail (les moutons sont à la Montagne).
