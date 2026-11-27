// La pile d'intentions d'un PNJ : qui l'emporte, et comment on entre et sort proprement d'un état.
//
// Par ordre de priorité (la première qui s'applique gagne) :
//   1. HORS D'ÉTAT   : mort, assommé, au cachot            → il ne fait rien (géré par le monde)
//   2. RÉFLEXE       : fuite, combat                        → survie et défense
//   3. JUSTICE       : arrestation (un garde)               → sommer quelqu'un de se rendre
//   4. ÉCOUTE        : interpellé par quelqu'un             → il s'arrête et se tourne
//   5. DEMANDE       : il va poser une question à quelqu'un
//   6. MISSION       : un devoir de sa charge, ou une mission confiée
//   7. ROUTINE       : le schedule de son métier
//
// Les états 2 et 3 (« modes ») ne s'écrivent QUE par les fonctions de ce fichier : on y entre avec
// `enterMode`, on en sort avec `leaveMode`, et `releaseFrom` libère tous ceux qui visaient quelqu'un.

import type { BrainMode, Character } from './character';
import type { World } from './world';

const PRIORITY: Record<BrainMode, number> = { routine: 0, arrestation: 1, fuite: 2, combat: 2 };

/**
 * Entre dans un mode (fuite, combat, arrestation) contre `target`, pour `seconds` secondes.
 * Refusé si le PNJ est déjà dans un mode plus prioritaire contre quelqu'un d'autre (sauf `force`).
 * Renvoie vrai si le mode a changé (et faux s'il est seulement prolongé ou refusé).
 */
export function enterMode(world: World, c: Character, mode: Exclude<BrainMode, 'routine'>, target: Character,
  seconds: number, force = false): boolean {
  const b = c.brain;
  if (b.mode === mode && b.targetId === target.id) {
    b.modeUntil = Math.max(b.modeUntil, world.clock.t + seconds);
    return false;
  }
  if (!force && b.mode !== 'routine' && PRIORITY[b.mode] > PRIORITY[mode] && world.clock.t < b.modeUntil) return false;
  b.mode = mode;
  b.targetId = target.id;
  b.modeUntil = world.clock.t + seconds;
  b.repathIn = 0;
  b.path = [];
  b.request = undefined;
  b.heldUntil = undefined;
  world.releaseSpots(c.id);
  return true;
}

/** Sort de tout mode : retour à la routine (le chemin vers l'activité du moment sera recalculé). */
export function leaveMode(c: Character): void {
  const b = c.brain;
  b.mode = 'routine';
  b.targetId = undefined;
  b.path = [];
  b.activityKey = '';
}

/** Tous ceux qui poursuivaient, combattaient ou fuyaient `xId` (sauf `except`) retournent à leurs occupations. */
export function releaseFrom(world: World, xId: string, except?: Character): void {
  for (const c of world.npcs) {
    if (c !== except && c.brain.mode !== 'routine' && c.brain.targetId === xId) leaveMode(c);
  }
}

/** Remet un personnage « à plat » (assommé, mis au cachot…) : plus de mode, de chemin ni de demande. */
export function resetBrain(world: World, c: Character): void {
  leaveMode(c);
  c.brain.request = undefined;
  c.brain.heldUntil = undefined;
  c.brain.say = undefined;
  world.releaseSpots(c.id);
}
