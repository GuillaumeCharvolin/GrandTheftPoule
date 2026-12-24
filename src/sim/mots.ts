// Les mots (le tronc commun, étape 6) : « il » ou « elle », l'accord au féminin ; une seule fois (avant : 57 fois à la main).

/** Quelqu'un dont on connaît le genre (un PNJ par sa fiche de contenu, ou sa fiche de contenu elle-même). */
type AvecGenre = { genre?: string } | { p: { genre?: string } };
const feminin = (q: AvecGenre): boolean => ('p' in q ? q.p.genre : q.genre) === 'F';
/** « il » ou « elle ». */
export const pronom = (q: AvecGenre): string => (feminin(q) ? 'elle' : 'il');
/** L'accord au féminin : « e » ou rien (« embauché·e »). */
export const accord = (q: AvecGenre): string => (feminin(q) ? 'e' : '');
/** Un nom au pluriel s'il le faut : le premier mot prend un « s » (« 5 bûches », « 3 sacs de farine », « des bergers »),
 *  sauf s'il finit déjà par s, x ou z (« 5 herbes »). */
export const pluriel = (nom: string, n = 2): string => {
  if (n <= 1) return nom;
  const i = nom.indexOf(' '), tete = i < 0 ? nom : nom.slice(0, i);
  return (/[sxz]$/.test(tete) ? tete : `${tete}s`) + (i < 0 ? '' : nom.slice(i));
};

/** Un rôle au féminin (les autres ne changent pas : garde, capitaine, herboriste). */
const ROLES_F: Record<string, string> = { fermier: 'fermière', 'bûcheron': 'bûcheronne', carrier: 'carrière', berger: 'bergère', 'pêcheur': 'pêcheuse', meunier: 'meunière', tisserand: 'tisserande', outilleur: 'outilleuse', armurier: 'armurière', marchand: 'marchande', tavernier: 'tavernière', journalier: 'journalière', intendant: 'intendante', roi: 'reine', chevalier: 'chevalière', bandit: 'bandite', 'chef de bande': 'cheffe de bande' };
/** Le rôle de quelqu'un, en mots (« reine », « fermière »). */
export const roleEnMots = (p: { role: string; genre?: string }): string => (feminin(p) ? ROLES_F[p.role] ?? p.role : p.role);
