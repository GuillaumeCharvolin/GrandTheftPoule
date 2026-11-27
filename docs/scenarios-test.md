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

## Incrément 3c — la justice

### 7. Voler devant les gardes
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=50&y=18&or=30
- **À faire** : sous les yeux des gardes de la porte, mets-toi face à un passant et vole sa bourse (E).
- **À observer** : « Halte, l'étranger ! », un garde vient te sommer de te rendre. Une fenêtre te dit ce que tu risques (amende de 10 pièces + saisie des objets volés). **Oui** : tu paies, l'objet est rendu à son propriétaire, tu es quitte. Ton statut (libre / recherché) est visible dans le panneau Tab.

### 8. Refuser de se rendre
- **Même adresse**, refais un vol, puis réponds **Non**.
- **À observer** : la sanction s'aggrave (cachot), les gardes attaquent sans te reposer la question. À 0 PV tu tombes **assommé** (pas mort) ; le garde t'embarque : le temps file et fondu au noir, « Une longue nuit au cachot… », tu te réveilles dans la cellule peu avant 6 h, puis la porte s'ouvre et tu te retrouves dans la cour du château, soigné.

### 9. Le vol qui finit par te rattraper (réunion du jour 4)
- **Adresse** : http://localhost:5173/?jour=4&heure=10&x=14&y=23
- **À faire** : vole une poule de Josse **devant des paysans mais loin des gardes**. Puis va à la taverne en fin d'après-midi, ou observe la caserne à 18 h-20 h (réunion des gardes).
- **À observer** : rien ne se passe tout de suite. Si la rumeur atteint un garde avant le soir, à 19 h le capitaine te déclare recherché (visible dans Tab : « RECHERCHÉ (amende) »). Le lendemain, le premier garde qui te voit te somme de te rendre. **Variante** : si personne n'a vu le vol, ou si les témoins t'apprécient et se taisent, il ne se passe rien.

### 10. Le meurtre et l'exécution
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=50&y=18&objet=epee
- **À faire** : frappe un passant à l'épée jusqu'à ce qu'il tombe, puis frappe-le **une fois de plus** (il est assommé : tu l'achèves). Devant les gardes.
- **À observer** : achever quelqu'un à terre = meurtre → recherché, peine de mort (visible dans Tab). Si tu te rends, ou si tu tombes assommé, le garde t'exécute (menu de mort). Si tu t'enfuis loin, ils abandonnent… jusqu'à la prochaine fois qu'ils te voient.

### 11. Le KO sans mort
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=10&y=26&objet=epee
- **À faire** : frappe un fermier à l'épée jusqu'à 0 PV, puis laisse-le.
- **À observer** : il est à terre « (assommé) » ; une heure de jeu plus tard (~25 s) il se relève avec 1 PV et s'enfuit ou reprend sa journée. Sa bourse peut être volée pendant qu'il est à terre (E).

## Correctifs après le 3c

### 12. Tuer le capitaine
- **Adresse** : http://localhost:5173/?jour=2&heure=10&x=50&y=18&objet=dague
- **À faire** : attends qu'Hugo (panache rouge) passe devant la porte pendant sa ronde, et tue-le (dague dans le dos) **devant les gardes**. Fuis loin, puis reviens observer la grande salle du château (T pour accélérer).
- **À observer** : sans capitaine, un garde va prévenir **directement le roi** (« J'ai quelque chose de grave à signaler »). À l'heure suivante, le roi part trouver un garde et le nomme capitaine : le panache change de tête. Le nouveau capitaine pourvoit ensuite son propre poste vacant (il peut recruter un paysan).
- **Variante sans témoin** : la nouvelle met plus longtemps (rumeurs, corps découvert, ou sa femme Ermengarde qui ne le voit pas rentrer la nuit).

### 13. La lettre du roi
- **Adresse** : http://localhost:5173/?jour=2&heure=6.9&x=50&y=12
- **À faire** : suis Colin (besace) quand il va chercher ses ordres auprès du roi, puis tue-le sur la terre ferme.
- **À observer** : une seule lettre (enveloppe au sceau rouge) tombe au sol, et tu peux la ramasser (E). Si Colin tombe à l'eau, la lettre est emportée par le courant.
