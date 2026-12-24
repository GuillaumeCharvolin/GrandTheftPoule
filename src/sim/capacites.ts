// Les capacités (le tronc commun, étape 5) : ce que quelqu'un peut faire, selon son rôle, défini à un seul endroit
// (avant : « si c'est un garde et que son grade est capitaine » réécrit partout, chaque fois un peu autrement).
// Décidé (24/12) : il n'y a plus de grades, seulement des rôles. Un capitaine reste un garde, un roi un noble, un chef un bandit (`metierDe`) ;
// qui choisit pour chaque rôle, et parmi qui : `CHOIX` (societe/commun.ts).
import { REGLAGES } from './reglages';

/** Quelqu'un, par son rôle (un PNJ, une place, la place du joueur). */
export interface AvecUnRole { role: string }

/** Le rôle dont un autre fait partie : le capitaine est un garde, le roi un noble (comme les chevaliers), le chef de bande un bandit. */
const FAIT_PARTIE: Record<string, string> = { capitaine: 'garde', roi: 'chevalier', 'chef de bande': 'bandit' };
export const metierDe = (role: string): string => FAIT_PARTIE[role] ?? role;

/** De la garde (un garde, ou le capitaine). */
export const estGarde = (q: AvecUnRole): boolean => metierDe(q.role) === 'garde';
/** De la cour : un chevalier, ou le roi (un rôle ; être noble, c'est autre chose : un trait, `estNoble`). */
export const estDeLaCour = (q: AvecUnRole): boolean => metierDe(q.role) === 'chevalier';
/** Noble (décidé, 24/12 : un trait, pas un rôle) : par son père, à la naissance, ou anobli par le roi ; jamais par le mariage. */
export const estNoble = (q: { traits: string[] }): boolean => q.traits.includes('noble');
/** Le rang, au service du roi : on ne vous nomme qu'à plus haut que ce que vous avez. */
export const rangDe = (q: AvecUnRole): number => ({ chevalier: 1, capitaine: 2, intendant: 2, roi: 3 })[q.role] ?? 0;
/** D'une bande (un bandit, ou son chef). */
export const estBandit = (q: AvecUnRole): boolean => metierDe(q.role) === 'bandit';
/** Le capitaine de la garde d'un royaume (il choisit ses gardes, tient l'armurerie, envoie les troupes). */
export const estCapitaine = (q: AvecUnRole): boolean => q.role === 'capitaine';
/** Le roi (ou la reine) d'un royaume. */
export const estRoi = (q: AvecUnRole): boolean => q.role === 'roi';
/** Le chef d'une bande. */
export const estChef = (q: AvecUnRole): boolean => q.role === 'chef de bande';

/** Porte une épée : en a une au départ, va la reprendre à l'armurerie quand elle casse, la garde dans son sac (décidé : la garde et
 *  la noblesse ; les nobles se battent en dernier recours). */
export const porteUneEpee = (q: AvecUnRole): boolean => REGLAGES.capacites.epee.includes(metierDe(q.role));
/** Armé par le roi : la garde et la noblesse (une épée au départ ; elles défendent le royaume). */
export const armeParLeRoi = (q: AvecUnRole): boolean => REGLAGES.capacites.epeeAuDepart.includes(metierDe(q.role));
/** Au service du roi : le trésor le paie (la garde, la noblesse, l'intendant) ; il doit savoir où trouver le roi et le capitaine. */
export const payeParLeTresor = (q: AvecUnRole): boolean => REGLAGES.capacites.payes.includes(metierDe(q.role));
/** Un soldat (il part en raid, défend le royaume en guerre) : la garde et les chevaliers, pas le roi (la même règle pour le joueur). */
export const soldat = (q: AvecUnRole): boolean => armeParLeRoi(q) && !estRoi(q);
/** Un métier qu'on quitte pour une place qui rapporte plus (pas la garde ni la cour). */
export const metierLibre = (q: AvecUnRole): boolean => REGLAGES.capacites.metiersLibres.includes(q.role);

/** Les lieux de savoir (décidé), et qui en sait ce qu'on y apprend : une seule règle pour les PNJ (on le leur demande) et pour le joueur
 *  (décidé, 24/12 : « devenir ce rôle les débloque automatiquement dans le carnet »). */
export type Savoir = 'taverne' | 'intendance' | 'caserne' | 'comptoir';
export function savoirsDe(p: { role: string; royaume: string }): Savoir[] {
  const s: Savoir[] = [];
  if (p.role === 'tavernier') s.push('taverne');
  if (p.role === 'intendant') s.push('intendance');
  if (estCapitaine(p)) s.push('caserne');
  if (p.royaume === 'hors' && (p.role === 'tavernier' || p.role === 'marchand')) s.push('comptoir');
  return s;
}
