// Le cerveau (le tronc commun, étape 2) : ce qu'un habitant fait, sous une seule forme.
// Chaque chose qu'on fait porte un code (`sorte`) : les règles lisent le code, jamais le texte affiché (`activite`, `bulle`, `raison`).
// Une réaction (fuir, se battre, prévenir) passe avant une mission (un devoir), qui passe avant la journée : c'est `decider`
// (habitants.ts) qui choisit. Les systèmes ne fabriquent pas ces objets à la main : ils appellent `reagir` et `confier`.
import type { Pt } from './geo';
import { REGLAGES } from './reglages';

/** Ce qu'on fait, en un mot (le code). */
export type Sorte =
  // La journée
  | 'coucher' | 'dort' | 'leve' | 'louee' | 'mange' | 'comptoir' | 'etabli' | 'travail' | 'tournee' | 'siege' | 'cueille' | 'cherche' | 'soir'
  // Les états
  | 'assomme' | 'prisonnier'
  // Ce qu'on a pris à la louée, ses courses
  | 'course' | 'ramasse' | 'livre' | 'chantier'
  // Les missions (des devoirs)
  | 'embuscade' | 'defi' | 'rassemblement' | 'raid' | 'cachot' | 'vendPoule' | 'rachetePoule' | 'escorte' | 'attendEscorte'
  | 'impot' | 'tresor' | 'recupere' | 'encaisse' | 'acheteMaison'
  // Les réactions
  | 'combat' | 'fuite' | 'prevenir' | 'defendre' | 'arrestation' | 'racket' | 'surpris'
  // On lui parle : il s'arrête et écoute (décidé, 21/12)
  | 'ecoute';

/** Quelqu'un qu'on suit : un habitant (son id, ou « joueur ») ou un monstre ; on s'arrête à `pres` de lui. */
export interface Suivi { qui?: string; monstre?: number; pres: number }

/** Ce qu'on fait : le code, ce qu'on en affiche, et où aller (un point, une tournée de point en point, ou quelqu'un qu'on suit :
 *  c'est la marche des habitants qui le suit, personne d'autre ne touche à son chemin). */
export interface Intention {
  sorte: Sorte;
  activite: string; bulle: string; raison: string;
  vers: Pt[]; tournee: boolean;
  suit?: Suivi;
}

/** Suivre quelqu'un, s'arrêter à… de lui (par défaut : à portée de voix). */
export const suivre = (qui: string, pres: number = REGLAGES.suivre.pres): Suivi => ({ qui, pres });
/** La portée d'un coup : on s'arrête un peu en deçà. */
export const AU_CONTACT = REGLAGES.loi.allonge * 0.6;

/** Ce qui arrive quand l'adversaire tombe : le voler (une embuscade), l'arrêter (un recherché), le capturer (un raid), prendre sa place (un duel). */
export type Issue = 'voler' | 'arreter' | 'capturer' | 'battre' | 'prendre' | 'duel';

/** Une réaction : jusqu'à quand ; contre qui (un habitant, ou « joueur ») ou contre quel monstre ; ce qui arrive s'il tombe. */
export type Reaction = Intention & {
  jusqua: number; cible?: string; dernierCoup?: number; issue?: Issue; raid?: boolean; monstre?: number; prevenir?: boolean;
  /** Il court prévenir la garde d'un raid (son numéro). */
  alerte?: number;
  /** Il se bat parce qu'on l'a attaqué (il se défend : on ne lui en veut pas). */
  riposte?: boolean;
  /** Ce qu'il allait faire quand on l'a arrêté pour lui parler (quand ça change, il s'en va). */
  plan?: Sorte;
};
/** Une mission : pendant quelles heures ; loin de chez soi (un raid, un cachot) ; une escorte payée. */
export type Mission = Intention & { heures: [number, number]; loin?: boolean; escorte?: boolean };

type Texte = { activite: string; bulle: string; raison: string };

/** Une réaction qui dure (par défaut) une heure de jeu. Contre quelqu'un (ou un monstre), on le suit jusqu'au contact. */
export function reagir(t: number, sorte: Sorte, vers: Pt, texte: Texte, plus: Partial<Omit<Reaction, 'sorte' | 'vers' | 'activite' | 'bulle' | 'raison'>> = {}): Reaction {
  const suit = plus.cible ? { qui: plus.cible, pres: AU_CONTACT } : plus.monstre !== undefined && !plus.prevenir ? { monstre: plus.monstre, pres: AU_CONTACT } : undefined;
  return { sorte, ...texte, vers: [vers], tournee: false, jusqua: t + REGLAGES.dureeJournee / 24, ...(suit ? { suit } : {}), ...plus };
}

/** Une mission, pendant ses heures. */
export function confier(sorte: Sorte, vers: Pt, heures: [number, number], texte: Texte, plus: { loin?: boolean; escorte?: boolean; suit?: Suivi } = {}): Mission {
  return { sorte, ...texte, vers: [vers], tournee: false, heures, ...plus };
}

/** Ce qui fait récolter (son travail dehors, la cueillette, ramasser pour une commande). */
export const RECOLTER: ReadonlySet<Sorte> = new Set<Sorte>(['travail', 'cueille', 'ramasse']);

/** Les façons d'être à son travail (pour qu'une boutique soit « ouverte », qu'on y compte ses heures). */
export const AU_TRAVAIL: ReadonlySet<Sorte> = new Set<Sorte>(['comptoir', 'etabli', 'travail']);

/** Ce que dit sa bulle : ce qu'on le voit faire (« coupe du bois »), sans le lieu (on y est) ; en chemin, qu'il y va. */
export function ceQuOnVoit(h: { intention: Intention | null; chemin: unknown[] }): { bulle: string; texte: string } {
  const it = h.intention;
  if (!it) return { bulle: '', texte: '…' };
  if (!AU_TRAVAIL.has(it.sorte)) return { bulle: it.bulle, texte: it.activite };
  return h.chemin.length ? { bulle: '🚶', texte: 'va travailler' } : { bulle: it.bulle, texte: it.activite.replace(/ \(.*$/, '') };
}

/** Ce qu'il est en train de faire : écouter quelqu'un n'interrompt rien (décidé, 24/12 : le vendeur à qui l'on parle garde son comptoir, sa boutique
 *  reste ouverte, ses heures comptent) — c'est encore ce qu'il faisait quand on lui a parlé. */
export function enCours(h: { intention: Intention | null; vie: { reaction?: Reaction | null } }): Sorte | undefined {
  return h.intention?.sorte === 'ecoute' && h.vie.reaction?.sorte === 'ecoute' ? h.vie.reaction.plan ?? 'ecoute' : h.intention?.sorte;
}

/** Les missions qui servent son coffre commun (le roi, la bande) : leurs heures comptent (décidé, 24/12). */
export const DEVOIRS: ReadonlySet<Sorte> = new Set<Sorte>(['embuscade', 'rassemblement', 'raid', 'cachot', 'escorte', 'attendEscorte', 'impot', 'tresor', 'recupere', 'encaisse']);

/** Finir une mission : on ne lâche que la sienne (trouvé le 24/12 : la paie finie effaçait « emmener au cachot », et le garde gardait son
 *  prisonnier toute la journée). */
export function finir(h: { vie: { mission?: Mission | null } } | null | undefined, ...sortes: Mission['sorte'][]): void {
  if (h?.vie.mission && sortes.includes(h.vie.mission.sorte)) h.vie.mission = null;
}
