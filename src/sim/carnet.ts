// Le carnet du joueur (v0.7, S21) : une mémoire, pas un manuel (décidé). Il ne contient que ce que le joueur a vu ou appris,
// avec où et quand ; une information peut être vieille. Les lieux de savoir (la taverne…) le mettent à jour.
import type { Pt } from './geo';

/** Une personne rencontrée : ce qu'on sait d'elle, et quand on l'a appris. */
export interface FicheGens { id: string; rencontre: string; traits: string[]; vueLe: string }
/** Un lien entre deux personnes, tel qu'on l'a appris (« amis, vu à la taverne des plaines, jour 4 »). */
export interface LienConnu { a: string; b: string; palier: string; appris: string }
export interface LigneJournal { quand: string; texte: string }

export interface Carnet {
  gens: Map<string, FicheGens>;
  liens: Map<string, LienConnu>;
  /** Les lieux inscrits en lisant les panneaux (les villes, les hameaux, les forêts) ; et les camps trouvés. */
  lieux: Map<string, { nom: string; appris: string }>;
  /** Ce qu'on a vu soi-même : une grille grossière de l'île (1 = vu). */
  vu: Uint8Array;
  journal: LigneJournal[];
  /** Les commandes terminées, réussies ou ratées, avec la raison. */
  commandes: LigneJournal[];
  /** Ce qu'on a appris aux lieux de savoir (v0.8) : l'intendance (le royaume en chiffres), la caserne (la garde), le comptoir (les prix de l'île). */
  savoirs: Map<string, { titre: string; lignes: string[]; appris: string }>;
}

/** La grille de ce qu'on a vu : des cases de… unités, sur l'île (de -6 à 106). */
export const CASE_VUE = 1, ORIGINE_VUE = -6, COTE_VUE = 112;

export const nouveauCarnet = (): Carnet => ({
  gens: new Map(), liens: new Map(), lieux: new Map(), vu: new Uint8Array(COTE_VUE * COTE_VUE), journal: [], commandes: [], savoirs: new Map(),
});

export function noterJournal(c: Carnet, quand: string, texte: string): void {
  c.journal.push({ quand, texte });
  if (c.journal.length > 200) c.journal.splice(0, c.journal.length - 200);
}

/** Ce qu'on apprend d'un lien entre deux personnes (le plus récent l'emporte). */
export function apprendreLien(c: Carnet, a: string, b: string, palier: string, appris: string): void {
  const [x, y] = a < b ? [a, b] : [b, a];
  c.liens.set(`${x}|${y}`, { a: x, b: y, palier, appris });
}

/** Ce qu'on voit autour de soi s'inscrit sur la carte. */
export function voir(c: Carnet, p: Pt, rayon: number): void {
  const r = Math.ceil(rayon / CASE_VUE);
  const ci = Math.floor((p[0] - ORIGINE_VUE) / CASE_VUE), cj = Math.floor((p[1] - ORIGINE_VUE) / CASE_VUE);
  for (let j = cj - r; j <= cj + r; j++) for (let i = ci - r; i <= ci + r; i++) {
    if (i < 0 || j < 0 || i >= COTE_VUE || j >= COTE_VUE) continue;
    if ((i - ci) ** 2 + (j - cj) ** 2 <= r * r) c.vu[j * COTE_VUE + i] = 1;
  }
}
/** Une zone entière s'inscrit (en lisant un panneau). */
export function voirZone(c: Carnet, x0: number, y0: number, x1: number, y1: number, dedans: (x: number, y: number) => boolean): void {
  for (let y = y0; y <= y1; y += CASE_VUE) for (let x = x0; x <= x1; x += CASE_VUE) {
    if (!dedans(x, y)) continue;
    const i = Math.floor((x - ORIGINE_VUE) / CASE_VUE), j = Math.floor((y - ORIGINE_VUE) / CASE_VUE);
    if (i >= 0 && j >= 0 && i < COTE_VUE && j < COTE_VUE) c.vu[j * COTE_VUE + i] = 1;
  }
}
