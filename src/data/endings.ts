// Les fins du royaume (MVP) : si le joueur fait n'importe quoi, la partie s'arrête sur un écran de fin.
// Les conditions sont dans src/sim/endings.ts ; ici, les seuils et les textes.

export type EndingId = 'boucher' | 'noblesse' | 'garde' | 'bras' | 'artisans' | 'village';

export const ENDING_TEXT: Record<EndingId, { title: string; text: string }> = {
  boucher: {
    title: 'Le boucher des Plaines',
    text: 'Cinq morts en si peu de jours. La peur s\'abat sur les Plaines : les familles chargent leurs charrettes et prennent la route de l\'Est. Le royaume que tu convoitais n\'est plus qu\'un village fantôme.',
  },
  noblesse: {
    title: 'Un royaume sans maître',
    text: 'Sans roi ni noble pour gouverner, les Plaines n\'ont plus de maître. Le royaume de l\'Est n\'a eu qu\'à franchir le pont pour les annexer.',
  },
  garde: {
    title: 'La porte ouverte',
    text: 'Sans garde pour tenir la porte, les brigands des collines sont descendus une nuit. Au matin, il ne restait du château que des poutres fumantes.',
  },
  bras: {
    title: 'La famine',
    text: 'Les champs sont restés en friche, le bois n\'a pas été coupé, le sel n\'a pas été récolté. L\'hiver venu, la famine a vidé les Plaines plus sûrement qu\'une armée.',
  },
  artisans: {
    title: 'La fièvre',
    text: 'Plus de taverne, plus de pain chaud : la première fièvre de l\'hiver a emporté la moitié du village.',
  },
  village: {
    title: 'Un village vide',
    text: 'Les Plaines se sont vidées. Une couronne ne vaut rien sans personne pour s\'incliner.',
  },
};

export const ENDING_LIMITS = {
  /** Morts de la main du joueur (toutes vies confondues). */
  meurtresJoueur: 5,
  /** Il faut au moins ce nombre de gardes en vie. */
  gardesMin: 2,
  /** … de paysans (fermiers, bûcherons, sauniers). */
  paysansMin: 4,
  /** … d'habitants en tout (sans le marchand). */
  habitantsMin: 12,
};
