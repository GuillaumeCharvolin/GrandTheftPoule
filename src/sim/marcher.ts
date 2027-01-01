// Se déplacer sur l'île (le tronc commun) : le joueur marche librement (`marcher`) ; les habitants et les monstres avancent le long
// d'un chemin (`avancerLeLong`, les chemins : chemins.ts) et suivent quelqu'un de la même façon (`suivreDePres`, `doitRecalculer`).
import type { Pt } from './geo';
import { REGLAGES } from './reglages';
import { bloque, vitesseSur, type Terrain } from './terrain';
import { aVue } from './vue';

/** Le rayon d'une personne (en unités) : sa place sur le terrain. */
const RAYON_PERSONNE = 0.02;

const libre = (t: Terrain, x: number, y: number, r: number): boolean =>
  !bloque(t, x - r, y - r) && !bloque(t, x + r, y - r) && !bloque(t, x - r, y + r) && !bloque(t, x + r, y + r);

export interface Corps { x: number; y: number }

/**
 * Avance dans la direction (dx, dy) pendant dt secondes, en glissant le long des obstacles.
 * `multiplicateur` : 1 normalement (le mode triche peut accélérer, et traverser tout avec `fantome`).
 */
export function marcher(t: Terrain, c: Corps, dx: number, dy: number, dt: number, multiplicateur = 1, fantome = false, interdit?: (x: number, y: number) => boolean): void {
  const l = Math.hypot(dx, dy);
  if (!l) return;
  const v = REGLAGES.vitesseMarche * vitesseSur(t, c.x, c.y) * multiplicateur * dt;
  // Par petits pas, pour ne jamais sauter par-dessus un mur fin.
  const pas = Math.max(1, Math.ceil(v / (t.tuile * 0.5)));
  const sx = ((dx / l) * v) / pas, sy = ((dy / l) * v) / pas;
  for (let k = 0; k < pas; k++) {
    if (fantome || (libre(t, c.x + sx, c.y, RAYON_PERSONNE) && !interdit?.(c.x + sx, c.y))) c.x += sx;
    if (fantome || (libre(t, c.x, c.y + sy, RAYON_PERSONNE) && !interdit?.(c.x, c.y + sy))) c.y += sy;
  }
}

/** La case libre la plus proche d'un point (pour poser quelqu'un sans le mettre dans un mur). */
export function placeLibre(t: Terrain, x: number, y: number): Corps {
  for (let r = 0; r < 3; r += t.tuile) {
    for (let a = 0; a < 16; a++) {
      const px = x + Math.cos((a / 16) * Math.PI * 2) * r, py = y + Math.sin((a / 16) * Math.PI * 2) * r;
      if (libre(t, px, py, RAYON_PERSONNE)) return { x: px, y: py };
    }
  }
  return { x, y };
}

/** Celui qui suit un chemin (un habitant, un monstre). */
export interface Marcheur { x: number; y: number; chemin: Pt[]; regard: Pt }

/** Avancer le long de son chemin, de… (à vitesse normale ; plus vite sur les routes, moins en forêt). */
export function avancerLeLong(c: Marcheur, t: Terrain, distance: number): void {
  let reste = distance;
  while (reste > 0 && c.chemin.length) {
    const [cx, cy] = c.chemin[0], d = Math.hypot(cx - c.x, cy - c.y), v = vitesseSur(t, c.x, c.y);
    const pas = reste * v;
    if (d <= pas) { c.x = cx; c.y = cy; c.chemin.shift(); reste -= d / v; }
    else { c.x += ((cx - c.x) / d) * pas; c.y += ((cy - c.y) / d) * pas; reste = 0; }
  }
}

/** Suivre quelqu'un de près : tout près et sans mur entre eux, droit sur lui jusqu'à `pres` de lui (on repart quand il s'éloigne un peu
 *  plus), en lui faisant face. Rend faux s'il est trop loin (il faut alors un chemin). */
export function suivreDePres(c: Marcheur, t: Terrain, p: { x: number; y: number }, pres: number): boolean {
  const S = REGLAGES.suivre, d = Math.hypot(p.x - c.x, p.y - c.y);
  if (d >= S.proche || !aVue(t, c.x, c.y, p.x, p.y)) return false;
  if (d > pres * S.marge) { const k = pres / d; c.chemin = [[p.x + (c.x - p.x) * k, p.y + (c.y - p.y) * k]]; } else c.chemin = [];
  if (d > 0.01) c.regard = [(p.x - c.x) / d, (p.y - c.y) / d];
  return true;
}

/** Plus loin : recalculer le chemin quand il s'est éloigné du point visé (d'autant moins souvent qu'il est loin). */
export function doitRecalculer(vise: Pt | null | undefined, p: { x: number; y: number }, depuis: { x: number; y: number }): boolean {
  const S = REGLAGES.suivre, d = Math.hypot(p.x - depuis.x, p.y - depuis.y);
  return !vise || Math.hypot(vise[0] - p.x, vise[1] - p.y) > Math.max(S.recalculMin, S.recalcul * d);
}
