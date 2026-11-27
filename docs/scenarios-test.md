# Scénarios de test

> À chaque incrément, Claude ajoute ici des scénarios précis à jouer, avec l'adresse de départ et ce qu'il faut observer.
> Lancer le jeu : `npm run dev`, puis ouvrir les adresses ci-dessous. **T** accélère le temps, **Tab** ouvre le panneau de debug.
> Paramètres utiles dans l'adresse : `jour`, `heure`, `x` et `y` (position de départ), `or`, `objet=epee,dague,poison`, `vitesse=10`, `debug`.

## Incréments 3a + 3b — rôles, demandes, mémoire, rumeurs

### 1. La collecte de l'impôt
- **Adresse** : http://localhost:5173/?jour=1&heure=7.9&x=50&y=17
- **À faire** : suis Ermengarde (sacoche à la hanche) à 2-3 cases. Accélère avec T (×10) si c'est long.
- **À observer** : elle interpelle des gardes (« Hugo ! »), leur demande une escorte ; Roland refuse (il la déteste). Puis elle va voir chaque chef de foyer là où il est (champs, boutique, taverne) pour l'impôt. Vers midi, elle dépose l'or au trésor (dans la grande salle) et l'escorte reprend son poste.
- **Variante** : ouvre Tab : le compteur « avis » et les charges entre crochets.

### 2. Le collecteur disparu
- **Adresse** : http://localhost:5173/?jour=1&heure=7.9&x=50&y=17
- **À faire** : noie Ermengarde (bouscule-la depuis le pont à mains nues, Espace) ou attire-la loin… le plus simple : attends qu'elle passe près de la rivière pendant sa tournée. Fais-le sans témoin (regarde où regardent les gens : petits triangles blancs).
- **À observer** : personne ne fait la tournée, Hugo n'escorte personne. À 13 h, le roi constate que l'impôt n'est pas arrivé (« Où est passée Ermengarde ? » dans la salle du trône). La nuit, Hugo remarque qu'elle n'est pas rentrée. Le lendemain, le roi nomme un nouveau collecteur : la sacoche change de personne (Tab → ligne des charges).

### 3. La rumeur à la taverne
- **Adresse** : http://localhost:5173/?jour=2&heure=18.5&x=31&y=15
- **À faire** : vole dans le coffre de l'aubergiste (coffre dans le coin en bas à droite de la taverne, touche E) pendant que la salle est pleine. Puis reste dans la taverne ou à la porte.
- **À observer** : bulles « … » de loin, phrases complètes de près (« L'étranger a volé de l'or à Gervais. »). Dans Tab, le compteur « faits » augmente chez des gens qui n'étaient pas là, et « avis » sur toi baisse (moins chez ceux qui l'ont seulement entendu dire).

### 4. Le témoin qui se tait
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=14&y=23
- **À faire** : vole une poule de Josse (E) en étant vu d'un seul fermier, puis observe le soir à la taverne s'il le raconte. Ensuite recommence le même vol devant un garde.
- **À observer** : un paysan peut se taire s'il t'apprécie (difficile pour l'instant : personne ne t'apprécie au départ), mais un garde raconte toujours.

### 5. Le corps retrouvé (ou pas)
- **Adresse** : http://localhost:5173/?jour=3&heure=12&x=31&y=22&or=20 (jour de marché, avec 20 pièces)
- **À faire** : face à Ysengrin (le marchand, sur la place), F → achète une dague. Va dans les champs, approche un fermier **par derrière** et frappe (Espace) : mort en un coup. Éloigne-toi sans être vu. Puis, pour comparer, pousse quelqu'un dans la rivière depuis le pont (à mains nues).
- **À observer** : le premier qui passe près du corps crie « Au secours ! … est mort ! », et la nouvelle circule (Tab → « faits »). Le noyé, lui, n'est jamais retrouvé.

### 6. Le rapport au capitaine
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=50&y=18&objet=epee (tu démarres avec une épée)
- **À faire** : frappe un passant à l'épée (Espace) devant les gardes de la porte, puis fuis loin (vers la plage) pour qu'ils abandonnent la poursuite. Reviens ensuite discrètement observer.
- **Attention** : une simple bousculade à mains nues n'est **pas** un fait grave : elle ne déclenche pas de rapport. Il faut une agression avec une arme (ou pire).
- **À observer** : un garde témoin va trouver Hugo (panache rouge), où qu'il soit sur sa ronde : « J'ai quelque chose de grave à signaler. » Puis Hugo va voir le roi dans la grande salle. C'est rapide si Hugo était lui-même témoin. Dans Tab, le nombre de faits du roi augmente.
