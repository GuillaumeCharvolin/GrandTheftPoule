// Qui voit quoi : champ de vision, obscurité, murs, sommeil.

import { distance, type Character } from './character';
import type { GridMap, Vec } from './map';

export const VISION_DAY = 8;
export const VISION_NIGHT = 3.5;
/** En dessous de cette distance, on remarque quelqu'un même dans son dos. */
export const NOTICE_RADIUS = 1.4;

export function isAsleep(c: Character): boolean {
  return !c.isPlayer && c.brain.mode === 'routine' && c.brain.activityLabel.startsWith('dort') && c.brain.path.length === 0 &&
    !c.brain.awake;
}

export function visionRadius(hour: number): number {
  if (hour >= 7 && hour < 19) return VISION_DAY;
  if (hour >= 22 || hour < 5) return VISION_NIGHT;
  return (VISION_DAY + VISION_NIGHT) / 2;
}

/** L'observateur peut-il voir ce point ? */
export function canSee(map: GridMap, observer: Character, point: Vec, hour: number): boolean {
  if (!observer.alive || observer.offmap || isAsleep(observer)) return false;
  const d = distance(observer.pos, point);
  if (d > visionRadius(hour)) return false;
  if (d > NOTICE_RADIUS) {
    // Champ de vision : tout ce qui est devant lui (un peu plus qu'un demi-cercle).
    const dot = (observer.facing.x * (point.x - observer.pos.x) + observer.facing.y * (point.y - observer.pos.y)) / d;
    if (dot < -0.2) return false;
  }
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
