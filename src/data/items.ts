// Objets présents au début de la partie.

import type { ItemKind } from '../sim/items';
import type { Vec } from '../sim/map';

export interface ItemDef {
  kind: ItemKind;
  owner: string | null;
  /** Posé au sol à cette case… */
  at?: Vec;
  /** … ou porté (et tenu en main) par ce personnage. */
  carriedBy?: string;
  gold?: number;
}

export const START_ITEMS: ItemDef[] = [
  // Le trésor du royaume, dans la grande salle du château.
  { kind: 'coffre', owner: 'couronne', at: { x: 55, y: 8 }, gold: 40 },

  // Les coffres des maisons.
  { kind: 'coffre', owner: 'baudouin', at: { x: 24, y: 21 }, gold: 25 },
  { kind: 'coffre', owner: 'josse', at: { x: 12, y: 21 }, gold: 8 },
  { kind: 'coffre', owner: 'gervais', at: { x: 34, y: 16 }, gold: 15 },
  { kind: 'coffre', owner: 'mahaut', at: { x: 38, y: 22 }, gold: 10 },
  { kind: 'coffre', owner: 'raoul', at: { x: 17, y: 17 }, gold: 4 },
  { kind: 'coffre', owner: 'enguerrand', at: { x: 22, y: 11 }, gold: 3 },
  { kind: 'coffre', owner: 'fulbert', at: { x: 54, y: 37 }, gold: 3 },

  // Un vieux coffre oublié tout au nord-est, derrière le château (à personne : le prendre n'est pas un vol).
  { kind: 'coffre', owner: null, at: { x: 62, y: 1 }, gold: 10 },

  // Les poules de Josse.
  { kind: 'poule', owner: 'josse', at: { x: 14, y: 22 } },
  { kind: 'poule', owner: 'josse', at: { x: 15, y: 24 } },
  { kind: 'poule', owner: 'josse', at: { x: 6, y: 24 } },

  // Les épées des gardes.
  { kind: 'epee', owner: 'hugo', carriedBy: 'hugo' },
  { kind: 'epee', owner: 'gautier', carriedBy: 'gautier' },
  { kind: 'epee', owner: 'roland', carriedBy: 'roland' },
  { kind: 'epee', owner: 'thibaut', carriedBy: 'thibaut' },
];

/** Table du dîner du roi : un plat y est servi chaque soir à 18 h. */
export const TABLE_DU_ROI: Vec = { x: 50, y: 7 };
