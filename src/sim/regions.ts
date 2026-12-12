// Les régions de la carte (décidé avec l'utilisateur, déc. 2026) : des contours nommés. Ce qui est dans une région appartient
// à son propriétaire (un royaume, le comptoir, un camp) ; la plus petite région qui contient un point l'emporte.
import type { Carte, Region } from './donnees';
import { inPoly, type Pt } from './geo';

const aire = (P: Pt[]) => Math.abs(P.reduce((s, a, i) => { const b = P[(i + 1) % P.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0)) / 2;

export interface Regions {
  /** La plus petite région qui a un propriétaire et contient ce point (celle de ses toits, de son nom « où »). */
  proprietaire: (p: Pt) => Region | null;
  /** La plus petite région qui contient ce point (avec ou sans propriétaire). */
  ici: (p: Pt) => Region | null;
  /** La couleur des toits ici (la plus petite région qui en donne une). */
  toit: (p: Pt) => string | undefined;
}

export function regionsDe(carte: Carte): Regions {
  const R = [...carte.regions].filter((r) => r.forme?.length >= 3).sort((a, b) => aire(a.forme) - aire(b.forme));
  return {
    proprietaire: (p) => R.find((r) => r.appartient && inPoly(p, r.forme)) ?? null,
    ici: (p) => R.find((r) => inPoly(p, r.forme)) ?? null,
    toit: (p) => R.find((r) => r.toit && inPoly(p, r.forme))?.toit,
  };
}
export const aireDe = aire;
