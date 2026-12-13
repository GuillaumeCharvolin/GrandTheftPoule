// La fiche d'une personne (le tronc commun, étape 1) : ce que tout le monde a, le joueur comme chaque PNJ, sous les mêmes noms.
// Une règle « pour tous » lit et écrit la fiche : elle ne se demande pas si c'est le joueur.
import type { Pt } from './geo';
import { nouveauSac, type Sac } from './objets';

/** Prisonnier de guerre : au cachot de… jusqu'à… (là ; et qui l'y emmène, pour un PNJ). */
export interface Prison { chez: string; jusqua: number; ou: Pt; escorte?: string | null }

export interface Fiche {
  /** Ce qu'il porte, et ses œufs d'or. */
  sac: Sac; bourse: number;
  /** La faim (100 : rassasié). */
  faim: number;
  /** Son épée : encore… coups avant qu'elle casse. */
  arme: number;
  /** Ses points de vie ; assommé jusqu'à… (secondes de jeu). */
  pv: number; pvMax: number; koJusqua: number | null;
  /** Ses traits (des mots : « travailleur », « habile:pêcheur »…) et ses heures de pratique par métier. */
  traits: string[]; pratique: Record<string, number>;
  /** Recherché : ses étoiles dans chaque royaume (1 vol, 2 agression, 3 banni). */
  etoiles: Record<string, number>;
  /** Prisonnier de guerre ; relâché, les gardes ennemis le laissent rentrer jusqu'à… */
  prisonnier?: Prison | null; saufConduit?: number;
  /** Le jour de sa dernière faute, par royaume (l'alerte retombe une étoile à la fois, sans nouvelle faute). */
  fauteLe: Record<string, number>;
  /** Son conjoint (un id, ou « joueur ») ; ses hauts faits (retrouver la poule, vaincre un chef de bande…). */
  conjoint: string | null; hautsFaits: string[];
  mort: boolean;
}

/** Une fiche neuve (les points de vie se fixent ensuite, selon les traits). */
export function nouvelleFiche(sac: Sac = nouveauSac('poches'), bourse = 0, arme = 0, traits: string[] = []): Fiche {
  return { sac, bourse, faim: 100, arme, pv: 0, pvMax: 0, koJusqua: null, traits, pratique: {}, etoiles: {}, fauteLe: {}, conjoint: null, hautsFaits: [], mort: false };
}
