// La fiche d'une personne (le tronc commun, étape 1) : ce que tout le monde a, le joueur comme chaque PNJ, sous les mêmes noms.
// Une règle « pour tous » lit et écrit la fiche : elle ne se demande pas si c'est le joueur.
import type { Pt } from './geo';
import { nouveauSac, type Sac } from './objets';
import { REGLAGES } from './reglages';
import { ajouterTrait, facteurFaim } from './traits';

/** Où l'on dort : un lit (chez soi, à la taverne), un abri (grange, paillasse, tente), par terre. */
export type Lit = 'maison' | 'taverne' | 'abri' | 'terre';

/** Prisonnier (arrêté, ou pris dans un raid) : au cachot de… jusqu'à… (là ; qui l'y emmène, en route ; ce qu'on lui prendra en arrivant). */
export interface Prison { chez: string; jusqua: number; ou: Pt; escorte?: string | null; saisie?: boolean }

export interface Fiche {
  /** Ce qu'il porte, et ses œufs d'or. */
  sac: Sac; bourse: number;
  /** La faim (100 : rassasié) ; la forme (1 : en pleine forme ; elle baisse quand on a faim, et la récolte avec) ; depuis combien de
   *  jours on n'a plus rien dans le ventre. */
  faim: number; forme: number; joursAffame: number;
  /** Son épée : encore… coups avant qu'elle casse. */
  arme: number;
  /** Ses points de vie ; assommé jusqu'à… (secondes de jeu). */
  pv: number; pvMax: number; koJusqua: number | null;
  /** Ses traits (des mots : « travailleur », « habile:pêcheur »…) et ses heures de pratique par métier. */
  traits: string[]; pratique: Record<string, number>;
  /** Combien de fois il a volé (au bout de quelques-unes, on le connaît comme voleur). */
  vols?: number;
  /** Recherché : ses étoiles dans chaque royaume (1 vol, 2 agression, 3 banni). */
  etoiles: Record<string, number>;
  /** Prisonnier de guerre ; relâché, les gardes ennemis le laissent rentrer jusqu'à… */
  prisonnier?: Prison | null; saufConduit?: number;
  /** Le jour de sa dernière faute, par royaume (l'alerte retombe une étoile à la fois, sans nouvelle faute). */
  fauteLe: Record<string, number>;
  /** Son conjoint (un id, ou « joueur ») ; ses hauts faits (retrouver la poule, vaincre un chef de bande…). */
  conjoint: string | null; hautsFaits: string[];
  /** La fatigue (100 : reposé ; décidé pour tout le monde en déc. 2026) ; le lit où l'on dort (il fixe jusqu'où l'on se repose). */
  fatigue: number; lit?: Lit | null;
  mort: boolean;
}

/** Une fiche neuve (les points de vie se fixent ensuite, selon les traits). */
export function nouvelleFiche(sac: Sac = nouveauSac('poches'), bourse = 0, arme = 0, traits: string[] = []): Fiche {
  return { sac, bourse, faim: 100, forme: 1, joursAffame: 0, arme, pv: 0, pvMax: 0, koJusqua: null, traits, pratique: {}, etoiles: {}, fauteLe: {}, conjoint: null, hautsFaits: [], fatigue: 100, mort: false };
}

// ─── La fatigue (la même règle pour tous) ───
const F = REGLAGES.fatigue;
/** Jusqu'où un lit repose : un lit tout ; un abri, beaucoup ; par terre, à moitié. */
export const plafondDuLit = (lit: Lit | null | undefined): number => (lit === 'maison' || lit === 'taverne' ? 100 : lit === 'abri' ? F.abri : F.parTerre);
/** Fatigué : sous le seuil. */
export const estFatigue = (f: Fiche): boolean => f.fatigue < F.seuil;
/** Ce que la fatigue laisse de ses moyens (la récolte, le travail, la marche) : ×1, ou moins quand on est fatigué. */
export const effetFatigue = (f: Fiche): number => (estFatigue(f) ? F.effet : 1);
/** Éveillé, on se fatigue (plus en travaillant). */
export function fatiguer(f: Fiche, heures: number, auTravail: boolean): void { f.fatigue = Math.max(0, f.fatigue - F.parHeure * heures * (auTravail ? F.enTravaillant : 1)); }
/** L'effort de… heures de travail, en plus du temps qui passe (les gestes du joueur : il y met moins de temps qu'un PNJ, mais autant d'effort). */
export function peiner(f: Fiche, heures: number): void { f.fatigue = Math.max(0, f.fatigue - F.parHeure * (F.enTravaillant - 1) * heures); }
/** En dormant, on se repose, jusqu'au plafond de son lit (on ne perd rien en dormant mal). */
export function reposer(f: Fiche, heures: number): void { f.fatigue = Math.max(f.fatigue, Math.min(plafondDuLit(f.lit), f.fatigue + F.repos * heures)); }

// ─── La faim (la même règle pour tous) ───
/** Le temps passe : on a faim (un gourmand plus vite, un sobre moins) ; on ne descend pas sous `plancher` (les bandits, décidé). */
export function avoirFaim(f: Fiche, jours: number, plancher = 0): void {
  f.faim = Math.max(plancher, f.faim - REGLAGES.economie.faimParJour * facteurFaim(f.traits) * jours);
}

/** Affamé (plus rien dans le ventre), on marche moins vite. */
export const effetFaim = (f: Fiche): number => (f.faim <= 0 ? REGLAGES.economie.lenteurAffame : 1);
/** Les suites de la faim (la même règle pour tous, décidé en déc. 2026) : le ventre vide, on perd sa forme ; au bout d'un jour, on garde
 *  le souvenir de la faim ; au bout de… jours, on en meurt. Rassasié, on se remet. Rend vrai si l'on vient d'en mourir. */
export function souffrirDeLaFaim(f: Fiche, jours: number): boolean {
  if (f.faim <= 0) {
    f.joursAffame += jours; f.forme = Math.max(0.2, f.forme - 0.4 * jours);
    if (f.joursAffame >= 1) ajouterTrait(f.traits, 'a connu la faim');
    if (f.joursAffame >= REGLAGES.economie.joursAvantMort && !f.mort) { f.mort = true; return true; }
  } else { f.joursAffame = Math.max(0, f.joursAffame - jours); f.forme = Math.min(1, f.forme + 0.5 * jours); }
  return false;
}
