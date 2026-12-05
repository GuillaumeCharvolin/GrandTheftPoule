// Tous les chiffres du jeu, au même endroit (décision : jamais de chiffre dans le code).
// Unités : l'unité de l'île (0 à 100). Après le premier essai (v0.3), la marche a été accélérée : 40 unités à la minute
// pour le joueur (×4), 35 pour les PNJ (×3,5) ; un royaume est à environ 1 min 30 du suivant.

export const REGLAGES = {
  /** Taille d'une case du terrain, en unités de l'île (≈ 55 cm : la largeur d'une personne). */
  tuile: 0.05,
  /** Vitesse de marche du joueur, en unités par seconde (décidé après l'essai de la v0.3 : ×4, soit 40 unités à la minute). */
  vitesseMarche: 4 / 6,
  /** Vitesse de marche des PNJ (décidé : ×3,5 ; un peu moins vite que le joueur). */
  vitesseMarchePnj: 3.5 / 6,
  /** Ralentissements selon le sol (décidé : hors de la piste, la forêt noire est lente). */
  ralentissement: { foretDense: 0.5, marais: 0.7, fosse: 0.8, sable: 0.9 } as const,
  /** Une journée de jeu, en secondes réelles (10 minutes). */
  dureeJournee: 600,
  /** L'heure du réveil du naufragé, au premier jour. */
  heureDepart: 7,
  /** La nuit : du soir au matin (heures), et sa noirceur. */
  nuit: { debutSoir: 20, nuitNoire: 22, finNuit: 5, aube: 7, noirceur: 0.82 },
  /** Les portées de vue (rayon autour de soi, en unités) : réduite, normale, grande (décidé). */
  portee: { reduite: 1.3, normale: 6, grande: 10.5 },
  /** Le crépuscule permanent de la forêt noire. */
  foretNoire: { noirceur: 0.55 },
  /** Une part de la noirceur couvre tout l'écran (même tout près de soi, la nuit est sombre). */
  noirceurDePres: 0.5,
  /** La caméra : zoom habituel, et sur un point de vue (on voit plus loin). */
  zoom: { normal: 1.25, pointDeVue: 0.4, min: 0.3, max: 3 },
  /** En montagne, la largeur des passages autour des chemins, des villes et des vallées (en cellules de 5 cases ≈ 0,25 unité). */
  margeMontagne: 2,
  /** La journée commune des PNJ (S1). */
  journee: {
    /** À midi, on rentre manger si sa maison est à moins de… (unités). */
    maisonProche: 3,
    /** La fin de la journée de travail (heure). */
    finTravail: 18,
    /** Le temps d'arrêt à chaque point d'une tournée (secondes de jeu). */
    pauseTournee: 12,
    /** Chacun a son heure, à quelques minutes près (en heures : ±0,2 h). */
    decalage: 0.4,
    /** Combien de chemins on calcule au plus à chaque pas de simulation (pour ne pas saccader). */
    cheminsParPas: 12,
  },
  /** La bulle d'un habitant : on lit ce qu'il fait quand on est à moins de… (unités). */
  bulle: { distance: 1.2 },
  /** Distance pour agir sur quelque chose (monter sur une tour…), en unités. */
  porteeAction: 0.35,
} as const;
