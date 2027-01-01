// L'intérieur d'une caserne (décidé, 24/12 : « dans un coin, un rectangle ») : la cellule au fond à droite, les couchettes au fond à gauche,
// l'armurerie contre le mur de gauche, le coffre des saisies contre celui de droite, un passage libre depuis la porte. **Un seul plan**,
// vu depuis la porte (quel que soit son côté) : le dessin, la prison, l'armurerie, les saisies et la place des gardes le lisent tous.
import type { Pt } from './geo';
import { REGLAGES } from './reglages';
import type { BatimentPose } from './terrain';

export interface Rect { x0: number; y0: number; x1: number; y1: number }
export const estUneCaserne = (b: { type: string }): boolean => b.type === 'caserne' || b.type === 'capitainerie';

/** Un point du plan : u de gauche (0) à droite (1), v de la porte (0) au fond (1), entre les murs. */
function pointDuPlan(b: BatimentPose, u: number, v: number): Pt {
  const e = REGLAGES.tuile, w = b.w - 2 * e, h = b.h - 2 * e;
  switch (b.cote) {
    case 's': return [b.x + (u - 0.5) * w, b.y + (0.5 - v) * h];
    case 'n': return [b.x - (u - 0.5) * w, b.y + (v - 0.5) * h];
    case 'e': return [b.x + (0.5 - v) * w, b.y - (u - 0.5) * h];
    default: return [b.x + (v - 0.5) * w, b.y + (u - 0.5) * h];
  }
}
function rectDuPlan(b: BatimentPose, u0: number, v0: number, u1: number, v1: number): Rect {
  const [ax, ay] = pointDuPlan(b, u0, v0), [bx, by] = pointDuPlan(b, u1, v1);
  return { x0: Math.min(ax, bx), y0: Math.min(ay, by), x1: Math.max(ax, bx), y1: Math.max(ay, by) };
}
const CELLULE = { u: 0.56, v: 0.54 };

export interface PlanDeCaserne {
  cellule: Rect;
  /** Les deux côtés à barreaux (les autres sont les murs), et la porte de la cellule, sur le côté de l'entrée. */
  barreaux: [Pt, Pt][]; portillon: [Pt, Pt]; banc: Rect;
  lits: Rect[]; table: Rect; armurerie: Pt; saisies: Pt;
}
export function planDeCaserne(b: BatimentPose): PlanDeCaserne {
  const { u, v } = CELLULE, P = (a: number, c: number) => pointDuPlan(b, a, c);
  return {
    cellule: rectDuPlan(b, u, v, 1, 1),
    barreaux: [[P(u, v), P(1, v)], [P(u, v), P(u, 1)]], portillon: [P(0.66, v), P(0.8, v)], banc: rectDuPlan(b, 0.66, 0.93, 0.98, 0.99),
    // Dix couchettes, en deux rangées (jusqu'à seize gardes : ceux de jour et ceux de nuit se relaient dans les mêmes).
    lits: [0.81, 0.6].flatMap((y) => [0, 1, 2, 3, 4].map((k) => rectDuPlan(b, 0.02 + k * 0.104, y, 0.105 + k * 0.104, y + 0.17))),
    table: rectDuPlan(b, 0.18, 0.2, 0.36, 0.33), armurerie: P(0.06, 0.36), saisies: P(0.9, 0.28),
  };
}
export const dansRect = (r: Rect, x: number, y: number, marge = 0): boolean => x > r.x0 - marge && x < r.x1 + marge && y > r.y0 - marge && y < r.y1 + marge;

/** Sa couchette : chacun la sienne, dans l'ordre. */
export function couchette(b: BatimentPose, rang: number): Pt { const l = planDeCaserne(b).lits, r = l[rang % l.length]; return [(r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2]; }

/** Une place pour qui n'est pas prisonnier : jamais dans la cellule (on la prend de l'autre côté, en miroir). */
export function horsDeLaCellule(b: BatimentPose, p: Pt): Pt {
  if (!estUneCaserne(b) || !dansRect(planDeCaserne(b).cellule, p[0], p[1], 0.05)) return p;
  return b.cote === 's' || b.cote === 'n' ? [2 * b.x - p[0], p[1]] : [p[0], 2 * b.y - p[1]];
}
