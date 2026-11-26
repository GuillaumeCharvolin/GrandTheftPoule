// Le « cerveau » d'un PNJ ordinaire : suivre sa routine et se déplacer.

import { tileOf, type Character } from './character';
import type { Vec } from './map';
import { activityKey, routineFor, type Activity } from './routines';
import { PLACES } from '../data/places';
import type { World } from './world';

const EXIT = PLACES.sortie_est.spots[0];

/**
 * Met à jour un PNJ.
 * @param teleport si vrai, le PNJ est placé directement à destination (démarrage de partie).
 */
export function updateNpc(world: World, c: Character, dt: number, teleport = false): void {
  const { clock } = world;
  const activity = routineFor(c, clock.weekday, clock.hour, clock.day);
  const key = activityKey(activity);

  if (key !== c.brain.activityKey) {
    startActivity(world, c, activity, key, teleport);
  }

  if (c.offmap) return;

  // Avancer le long du chemin.
  if (c.brain.path.length > 0) {
    walk(c, dt);
    return;
  }

  // Arrivé.
  if (activity.kind === 'route') {
    const route = activity.route;
    if (activity.loop || c.brain.routeIndex < route.length - 1) {
      c.brain.routeIndex = (c.brain.routeIndex + 1) % route.length;
      c.brain.path = pathTo(world, c, route[c.brain.routeIndex]);
    }
  } else if (activity.kind === 'offmap') {
    // Arrivé à la sortie : il quitte la carte.
    c.offmap = true;
  } else if (c.brain.idleFacing) {
    c.facing = c.brain.idleFacing;
  }
}

function startActivity(world: World, c: Character, a: Activity, key: string, teleport: boolean): void {
  c.brain.activityKey = key;
  c.brain.activityLabel = a.label;
  c.brain.routeIndex = 0;
  c.brain.idleFacing = undefined;
  world.releaseSpots(c.id);

  let target: Vec;
  if (a.kind === 'at') {
    target = world.claimSpot(a.place, c.id);
    c.brain.idleFacing = PLACES[a.place].facing;
  } else if (a.kind === 'route') {
    target = a.route[0];
  } else {
    target = EXIT;
  }

  // Revenir d'ailleurs : il réapparaît à l'entrée de la carte.
  if (c.offmap && a.kind !== 'offmap') {
    c.offmap = false;
    c.pos = { x: EXIT.x + 0.5, y: EXIT.y + 0.5 };
  }

  if (teleport) {
    if (a.kind === 'offmap') {
      c.offmap = true;
      c.pos = { x: EXIT.x + 0.5, y: EXIT.y + 0.5 };
    } else {
      c.pos = { x: target.x + 0.5, y: target.y + 0.5 };
    }
    c.brain.path = [];
    if (c.brain.idleFacing) c.facing = c.brain.idleFacing;
    return;
  }
  if (!c.offmap) c.brain.path = pathTo(world, c, target);
}

function pathTo(world: World, c: Character, target: Vec): Vec[] {
  const path = world.map.findPath(tileOf(c), target);
  // On retire la case de départ : le PNJ y est déjà.
  return path.slice(1);
}

function walk(c: Character, dt: number): void {
  let budget = c.speed * dt;
  while (budget > 0 && c.brain.path.length > 0) {
    const next = c.brain.path[0];
    const tx = next.x + 0.5, ty = next.y + 0.5;
    const dx = tx - c.pos.x, dy = ty - c.pos.y;
    const dist = Math.hypot(dx, dy);
    if (dist > 1e-6) {
      c.facing = Math.abs(dx) > Math.abs(dy) ? { x: Math.sign(dx), y: 0 } : { x: 0, y: Math.sign(dy) };
    }
    if (dist <= budget) {
      c.pos = { x: tx, y: ty };
      c.brain.path.shift();
      budget -= dist;
    } else {
      c.pos = { x: c.pos.x + (dx / dist) * budget, y: c.pos.y + (dy / dist) * budget };
      budget = 0;
    }
  }
}
