// Qui voit quoi : champ de vision, obscurité, murs, sommeil.

import { distance, type Character } from './character';
import type { GridMap, Vec } from './map';

/**
 * La vue (v0.2, retours) : un RECTANGLE qui part du personnage vers là où il regarde.
 * Rien dans son dos ; les murs coupent la vue. Longueur selon l'heure, largeur fixe.
 */
export const VISION_DAY = 6;
export const VISION_NIGHT = 3;
/** Largeur du rectangle de vue (cases) : lui et deux cases de chaque côté. */
export const VISION_WIDTH = 5;

export function isAsleep(c: Character): boolean {
  return !c.isPlayer && c.brain.mode === 'routine' && c.brain.activityLabel.startsWith('dort') && c.brain.path.length === 0 &&
    !c.brain.awake;
}

export function visionRadius(hour: number): number {
  if (hour >= 7 && hour < 19) return VISION_DAY;
  if (hour >= 22 || hour < 5) return VISION_NIGHT;
  return (VISION_DAY + VISION_NIGHT) / 2;
}

/** Le point est-il dans le rectangle de vue de l'observateur (sans tenir compte des murs) ? */
export function inViewRect(observer: Character, point: Vec, hour: number): boolean {
  const dx = point.x - observer.pos.x, dy = point.y - observer.pos.y;
  const f = observer.facing;
  const ahead = f.x * dx + f.y * dy; // devant lui
  const side = f.x * dy - f.y * dx; // sur le côté
  return ahead >= -0.5 && ahead <= visionRadius(hour) + 0.5 && Math.abs(side) <= VISION_WIDTH / 2;
}

/** L'observateur peut-il voir ce point ? (dans son rectangle de vue, sans mur entre eux) */
export function canSee(map: GridMap, observer: Character, point: Vec, hour: number): boolean {
  // (un assommé ne voit rien : koUntil est effacé à son réveil)
  if (!observer.alive || observer.offmap || isAsleep(observer) || observer.koUntil !== undefined) return false;
  if (!inViewRect(observer, point, hour)) return false;
  return lineOfSight(map, observer.pos, point);
}

/** Aucun mur ni arbre entre deux points (lancer de rayon sur la grille). */
export function lineOfSight(map: GridMap, a: Vec, b: Vec): boolean {
  const steps = Math.ceil(distance(a, b) * 3);
  const ax = Math.floor(a.x), ay = Math.floor(a.y), bx = Math.floor(b.x), by = Math.floor(b.y);
  for (let i = 1; i < steps; i++) {
    const x = Math.floor(a.x + ((b.x - a.x) * i) / steps);
    const y = Math.floor(a.y + ((b.y - a.y) * i) / steps);
    if ((x === ax && y === ay) || (x === bx && y === by)) continue;
    const kind = map.tile(x, y);
    if (kind === 'mur' || kind === 'arbre') return false;
  }
  return true;
}

/** L'attaquant est-il dans le dos de la cible ? */
export function isBehind(target: Character, attacker: Character): boolean {
  const dx = attacker.pos.x - target.pos.x, dy = attacker.pos.y - target.pos.y;
  const d = Math.hypot(dx, dy) || 1;
  return (target.facing.x * dx + target.facing.y * dy) / d < -0.3;
}
