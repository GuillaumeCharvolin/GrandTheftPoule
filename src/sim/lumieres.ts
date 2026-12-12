// Les lumières (déc. 2026, décidé) : elles s'allument seules à la tombée de la nuit (personne ne passe les allumer). Les torches, les
// lanternes (aux portes des tavernes, des casernes, des sièges, des murailles), les braseros (sur les places), les feux de camp, et le
// phare, qui éclaire loin. Dans la lumière, on voit (et l'on est vu) comme de jour, à portée normale.
import type { Pt } from './geo';
import { REGLAGES } from './reglages';
import type { Terrain } from './terrain';

export interface Lumiere { x: number; y: number; rayon: number }

/** Les lumières de l'île (calculées une fois). */
const MEMO = new WeakMap<Terrain, Lumiere[]>();
export function lumieresDe(t: Terrain): Lumiere[] {
  let l = MEMO.get(t);
  if (l) return l;
  const R = REGLAGES.lumieres;
  l = [];
  for (const d of t.decors) {
    const rayon = d.type === 'phare' ? R.phare : d.type === 'brasero' ? R.brasero : d.type === 'lanterne' || d.type === 'torche' ? R.lanterne : d.type === 'feu' ? R.feu : 0;
    if (rayon) l.push({ x: d.x, y: d.y, rayon });
  }
  for (const p of t.torches) l.push({ x: p[0], y: p[1], rayon: R.lanterne });
  MEMO.set(t, l);
  return l;
}

/** Ce point est-il éclairé (la nuit) ? */
export const eclaire = (t: Terrain, x: number, y: number): boolean => lumieresDe(t).some((q) => Math.hypot(q.x - x, q.y - y) <= q.rayon);
export type { Pt };
