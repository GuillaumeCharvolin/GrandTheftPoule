// Les mots (le tronc commun, étape 6) : « il » ou « elle », l'accord au féminin ; une seule fois (avant : 57 fois à la main).

/** Quelqu'un dont on connaît le genre (un PNJ par sa fiche de contenu, ou sa fiche de contenu elle-même). */
type AvecGenre = { genre?: string } | { p: { genre?: string } };
const feminin = (q: AvecGenre): boolean => ('p' in q ? q.p.genre : q.genre) === 'F';
/** « il » ou « elle ». */
export const pronom = (q: AvecGenre): string => (feminin(q) ? 'elle' : 'il');
/** L'accord au féminin : « e » ou rien (« embauché·e »). */
export const accord = (q: AvecGenre): string => (feminin(q) ? 'e' : '');
