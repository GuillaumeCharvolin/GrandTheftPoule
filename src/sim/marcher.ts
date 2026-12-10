// Se déplacer sur l'île : la règle du joueur (les PNJ suivent leurs chemins : chemins.ts).
import { REGLAGES } from './reglages';
import { bloque, vitesseSur, type Terrain } from './terrain';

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
