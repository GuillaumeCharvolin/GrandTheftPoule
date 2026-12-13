// Le cerveau (le tronc commun, étape 2) : ce qu'un habitant fait, sous une seule forme.
// Chaque chose qu'on fait porte un code (`sorte`) : les règles lisent le code, jamais le texte affiché (`activite`, `bulle`, `raison`).
// Une réaction (fuir, se battre, prévenir) passe avant une mission (un devoir), qui passe avant la journée : c'est `decider`
// (habitants.ts) qui choisit. Les systèmes ne fabriquent pas ces objets à la main : ils appellent `reagir` et `confier`.
import type { Pt } from './geo';
import { REGLAGES } from './reglages';

/** Ce qu'on fait, en un mot (le code). */
export type Sorte =
  // La journée
  | 'dort' | 'leve' | 'louee' | 'mange' | 'comptoir' | 'etabli' | 'travail' | 'tournee' | 'siege' | 'cueille' | 'cherche' | 'soir'
  // Les états
  | 'assomme' | 'prisonnier'
  // Ce qu'on a pris à la louée, ses courses
  | 'course' | 'commande' | 'chantier'
  // Les missions (des devoirs)
  | 'embuscade' | 'rassemblement' | 'raid' | 'cachot' | 'vendPoule' | 'rachetePoule' | 'escorte' | 'attendEscorte'
  | 'impot' | 'prendPaie' | 'portePaie' | 'tresor' | 'recupere'
  // Les réactions
  | 'combat' | 'fuite' | 'prevenir' | 'arrestation';

/** Ce qu'on fait : le code, ce qu'on en affiche, et où aller (un point, ou une tournée de point en point). */
export interface Intention {
  sorte: Sorte;
  activite: string; bulle: string; raison: string;
  vers: Pt[]; tournee: boolean;
}

/** Ce qui arrive quand l'adversaire tombe : le voler (une embuscade), l'arrêter (un recherché), le capturer (un raid). */
export type Issue = 'voler' | 'arreter' | 'capturer' | 'battre' | 'prendre';

/** Une réaction : jusqu'à quand ; contre qui (un habitant, ou « joueur ») ou contre quel monstre ; ce qui arrive s'il tombe. */
export type Reaction = Intention & {
  jusqua: number; cible?: string; dernierCoup?: number; issue?: Issue; raid?: boolean; monstre?: number; prevenir?: boolean;
};
/** Une mission : pendant quelles heures ; loin de chez soi (un raid, un cachot) ; une escorte payée. */
export type Mission = Intention & { heures: [number, number]; loin?: boolean; escorte?: boolean };

type Texte = { activite: string; bulle: string; raison: string };

/** Une réaction qui dure (par défaut) une heure de jeu. */
export function reagir(t: number, sorte: Sorte, vers: Pt, texte: Texte, plus: Partial<Omit<Reaction, 'sorte' | 'vers' | 'activite' | 'bulle' | 'raison'>> = {}): Reaction {
  return { sorte, ...texte, vers: [vers], tournee: false, jusqua: t + REGLAGES.dureeJournee / 24, ...plus };
}

/** Une mission, pendant ses heures. */
export function confier(sorte: Sorte, vers: Pt, heures: [number, number], texte: Texte, plus: { loin?: boolean; escorte?: boolean } = {}): Mission {
  return { sorte, ...texte, vers: [vers], tournee: false, heures, ...plus };
}

/** Les façons d'être à son travail (pour qu'une boutique soit « ouverte », qu'on y compte ses heures). */
export const AU_TRAVAIL: ReadonlySet<Sorte> = new Set<Sorte>(['comptoir', 'etabli', 'travail']);
