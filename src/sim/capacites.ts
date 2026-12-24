// Les capacités (le tronc commun, étape 5) : ce que quelqu'un peut faire, selon son métier et son grade, défini à un seul endroit
// (avant : « si c'est un garde et que son grade est capitaine » réécrit partout, chaque fois un peu autrement).
import { REGLAGES } from './reglages';

/** Quelqu'un, par son métier et son grade (un PNJ, ou la place du joueur). */
export interface MetierEtGrade { role: string; grade?: string | null }

/** Porte une épée : en a une au départ, va la reprendre à l'armurerie quand elle casse, la garde dans son sac (décidé : la garde et
 *  la noblesse ; les nobles se battent en dernier recours). */
export const porteUneEpee = (q: MetierEtGrade): boolean => REGLAGES.capacites.epee.includes(q.role);
/** Armé par le roi : la garde et la noblesse (une épée au départ ; elles défendent le royaume). */
export const armeParLeRoi = (q: MetierEtGrade): boolean => REGLAGES.capacites.epeeAuDepart.includes(q.role);
/** Le capitaine de la garde d'un royaume (il paie la garde, la commande, lève les troupes). */
export const estCapitaine = (q: MetierEtGrade): boolean => q.role === 'garde' && q.grade === 'capitaine';
/** Un garde de base (une recrue, un garde ; pas un gradé) : il tient un poste, escorte, monte la garde. */
export const gardeDeBase = (q: MetierEtGrade): boolean => q.role === 'garde' && (q.grade === 'garde' || q.grade === 'recrue');
/** Au service du roi : le trésor le paie (la garde, la noblesse, l'intendant) ; il doit savoir où trouver le roi et le capitaine. */
export const payeParLeTresor = (q: MetierEtGrade): boolean => REGLAGES.capacites.payes.includes(q.role);
/** Un soldat (il part en raid, défend le royaume en guerre) : un garde, ou un chevalier (la même règle pour le joueur). */
export const soldat = (q: MetierEtGrade): boolean => q.role === 'garde' || (q.role === 'noblesse' && q.grade === 'chevalier');
/** Un métier qu'on quitte pour une place qui rapporte plus (pas la garde ni la cour : on y monte par les grades). */
export const metierLibre = (q: MetierEtGrade): boolean => REGLAGES.capacites.metiersLibres.includes(q.role);
/** Le roi (ou la reine) d'un royaume. */
export const estRoi = (q: MetierEtGrade): boolean => q.role === 'noblesse' && q.grade === 'roi';

/** Les lieux de savoir (décidé), et qui en sait ce qu'on y apprend : une seule règle pour les PNJ (on le leur demande) et pour le joueur
 *  (décidé, 24/12 : « devenir ce rôle les débloque automatiquement dans le carnet »). */
export type Savoir = 'taverne' | 'intendance' | 'caserne' | 'comptoir';
export function savoirsDe(p: { role: string; grade?: string | null; royaume: string }): Savoir[] {
  const s: Savoir[] = [];
  if (p.role === 'tavernier') s.push('taverne');
  if (p.role === 'intendant') s.push('intendance');
  if (p.role === 'garde' && (p.grade === 'capitaine' || p.grade === 'sergent')) s.push('caserne');
  if (p.royaume === 'hors' && (p.role === 'tavernier' || p.role === 'marchand')) s.push('comptoir');
  return s;
}
