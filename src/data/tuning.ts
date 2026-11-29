// Tous les réglages chiffrés du comportement des PNJ, au même endroit.
// Modifier ces valeurs change l'équilibre du jeu sans toucher au code.

export const TUNING = {
  // ── Habitudes (probabilités par soir) ──
  tavernePaysan: 0.5,
  taverneGardeAuRepos: 0.5,
  feteJour5: 0.9,

  // ── Opinions ──
  /** Demi-vie de l'oubli : en secondes réelles (1200 s = 2 journées). */
  opinionHalfLife: 3000,
  /** Les relations s'installent : la moitié d'un changement devient durable en environ ce temps (secondes). */
  relationHalfLife: 2400,
  /** Variation d'opinion envers l'auteur, selon ce qu'on l'a vu faire. */
  seenTheft: -20,
  seenTheftOnMeOrClose: -35,
  seenShove: -10,
  seenAssault: -40,
  seenMurder: -80,
  refusal: -5,
  /** Ce qu'on a seulement entendu dire pèse moins que ce qu'on a vu. */
  heardFactor: 0.5,
  /** Opinion à partir de laquelle quelqu'un est considéré comme un proche. */
  closeThreshold: 40,
  /** Avis de départ entre membres d'une même équipe (au-dessus du seuil « proche » : ils se défendent). */
  equipe: 45,
  /** Avis de départ entre deux personnes reliées par une passerelle. */
  passerelle: 25,
  /** Ce que chacun ajoute au départ à son avis sur le roi. */
  respectRoi: 30,
  /** Nomination (chaise musicale) : bonus pour l'enfant, puis le conjoint, de l'ancien titulaire. */
  successionEnfant: 20,
  successionConjoint: 10,
  /** Ce que coûte d'être présenté à la cour par un noble (candidat à la succession du roi). */
  parrainage: 30,
  /** Le dossier : preuves pour arrêter quelqu'un ; personnes qui racontent une affaire pour que la rumeur compte ; défenseurs au plus. */
  preuvesArrestation: 2,
  rumeurPreuve: 3,
  defenseursMax: 2,
  /** Dialogues de rue : à quelle distance on t'interpelle, et combien de temps chacun (puis le village) attend avant de reparler (secondes). */
  barkDistance: 2.5,
  barkPersonne: 75,
  barkVillage: 6,
  /** Une nouvelle grave reste « fraîche » (on te la raconte en passant) pendant ce temps (secondes : 600 = une journée). */
  nouvelleFraiche: 600,
  /** Longueur maximale d'une bulle (au-delà, elle est coupée : le détail est dans le panneau). */
  bulleMax: 42,

  // ── Demandes ──
  dutyBonus: 40,
  /** Bonus d'une demande faite au nom d'une charge (collecteur, capitaine…). */
  officialBonus: 20,
  rankWeight: 4,
  /** Délai avant de reposer la même demande à la même personne (secondes réelles). */
  requestCooldown: 120,
  /** Temps maximal pour atteindre la personne à qui on demande (secondes réelles). */
  requestTimeout: 40,

  // ── Parler et se faire aimer ──
  /** En dessous de cette opinion, le PNJ refuse de te parler. */
  refuseToTalk: -70,
  /** Dire du bien / du mal de quelqu'un (multiplié par la confiance qu'on te fait). */
  praise: 12,
  flatter: 5,
  insult: -15,
  /** Cadeau : points d'opinion par pièce d'or de valeur, puis rendements décroissants. */
  giftPerGold: 1.5,
  giftDiminishing: 0.5,
  /** Travailler une heure avec quelqu'un. */
  workOpinion: 15,
  workPay: 2,
  workPerDay: 3,
  /** Cadeaux au plus par personne et par jour ; effet d'un cadeau venant d'un voleur connu. */
  giftsPerDay: 2,
  /** Ce qu'on fait pour quelqu'un plaît aussi à ceux qui l'apprécient beaucoup (part de l'effet, pour un avis de 50). */
  echoEquipe: 0.3,
  /** On ne croit ce que tu racontes qu'à partir de cet avis sur toi (le palier Ami). */
  croireSeuil: 15,
  /** Une tournée à la taverne : son prix, et ce qu'elle rapporte d'estime à chacun des présents (une fois par jour). */
  tournee: 15,
  tourneeAvis: 8,
  /** Payer quelqu'un pour qu'il en dise plus (« Qu'est-ce qui se passe ? ») : en or. */
  prixInfo: 5,
  giftFromThief: 0.3,
  /** Ceux qui voient (ou apprennent) une bonne action t'apprécient un peu plus. */
  goodDeedSeen: 4,

  // ── Mémoire et rumeurs ──
  /** Nombre de faits retenus au maximum par personne (on oublie d'abord les moins intéressants). */
  memoryMax: 60,
  /** Distance maximale pour bavarder, et délai entre deux conversations d'une même paire (secondes). */
  talkDistance: 2.6,
  talkInterval: 25,
  /** Faits racontés au plus par conversation. */
  factsPerTalk: 2,
  /** On se tait sur un coupable qu'on apprécie au-delà de ce seuil… */
  silenceThreshold: 40,
  /** … sauf les gardes, que leur devoir pousse à parler. */
  guardDutySilence: -40,
  /** On ne croit pas quelqu'un dont on pense moins que ça. */
  trustThreshold: -30,

  // ── Vol ──
  /** Un vol réveille ceux qui dorment à moins de cette distance (dans la même pièce). */
  reveilVol: 4,

  // ── Preuves ──
  /** Poids d'un indice (objet du crime vu sur quelqu'un), comparé à un témoin oculaire. */
  indice: 0.7,
  /** … et pour une épée (que beaucoup portent). */
  indiceEpee: 0.3,
  /** Opinion du garde envers celui qui l'a fait fouiller quelqu'un pour rien. */
  denonciationFausse: -15,
  /** On ne croit pas à la mort de quelqu'un qu'on a vu vivant il y a moins de ce temps (secondes : 300 = une demi-journée). */
  vuRecemment: 300,
  /** En dessous de cette confiance, on ne répète plus une rumeur (« je ne sais pas si c'est vrai »). */
  croyanceMin: 0.3,
  /** Celui qui t'a annoncé une fausse mort perd ta confiance quand tu revois la « victime » vivante. */
  fausseNouvelle: -20,

  // ── Combat et justice ──
  /** Durée d'un assommement (secondes réelles ; 25 s ≈ 1 h de jeu). */
  koSeconds: 25,
  /** Quand le joueur est assommé, le temps file ×4 (on ne reste pas devant un écran figé). */
  koAccel: 4,
  amende: 10,
  /** Un garde ferme les yeux sur un petit délit s'il apprécie la personne au-delà de ce seuil. */
  fermerLesYeux: 50,
  /** Procès (sur la foi de rumeurs) : heure du jugement, poids des témoignages. */
  heureProces: 8,
  /** Opinion envers toi de ceux qui apprennent que tu leur as menti. */
  menteurDemasque: -25,
  /** Un garde abandonne une poursuite au-delà de cette distance (cases). */
  poursuiteMax: 14,

  // ── Le trône ──
  paieGarde: 1,
  /** Part des heures où la patrouille passe par le pont (sinon, elle reste côté village). */
  rondePont: 0.3,
  /** Part de son or que la garde saisit quand on va au cachot (versée au trésor). */
  saisieCachot: 0.5,
  /** Un homme qui boit la bière qu'on lui offre s'effondre ce temps-là (secondes ; ~1 h de jeu = 25 s). */
  biereKO: 40,
  /** Celui à qui on offre du pain s'arrête pour le manger, figé, tourné vers nous, ce temps-là (secondes). */
  salutPain: 15,
  /** Manger un pain rend ces points de vie (le pain soigne). */
  painSoin: 4,
  depensesCour: 10,
  /** Un garde non payé en veut au roi. */
  gardeNonPaye: -20, // deux matins sans paie : la garde lâche le roi (respectRoi 30)
  /** Heure du vote des nobles après la mort du roi. */
  heureVote: 9,

  /** Coup d'État : opinion minimale du capitaine et moyenne des gardes envers le joueur ;
   *  opinion moyenne maximale des gardes envers le roi et les nobles. */
  coupCapitaine: 60,
  coupGardesJoueur: 40,
  coupGardesRoi: 0,
  coupGardesNobles: 10,
  /** Opinion envers toi pour qu'un paysan te soutienne quand le trésor est vide. */
  peupleSoutien: 40,

  // ── Charges ──
  impot: 5,
  /** Ce que gagne chaque jour un travailleur (paysan, artisan) : de quoi payer l'impôt. Le royaume tient (30 d'impôt ; paie 5 par jour, fête 10). */
  revenuJournalier: 1,
  /** Heure limite pour trouver une escorte, puis pour finir la tournée. */
  collecteEscorteJusqua: 8.75,
  collecteFinTournee: 14,
  /** Combien de gardes doivent tenir chaque poste. */
  postesRequis: { 'porte-jour': 2, 'porte-nuit': 1, patrouille: 1 } as Record<string, number>,
};
