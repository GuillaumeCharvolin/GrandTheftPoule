// Le « cerveau » d'un PNJ ordinaire : suivre sa routine, réagir à ce qu'il voit, fuir ou se battre.

import { distance, heldItemId, tileOf, type Character } from './character';
import type { Vec } from './map';
import { activityKey, routineFor, type Activity } from './routines';
import { attack, type WorldEvent } from './actions';
import { ITEM_INFO } from './items';
import { lineOfSight } from './perception';
import { PLACES } from '../data/places';
import type { World } from './world';

const EXIT = PLACES.sortie_est.spots[0];
const FLEE_SECONDS = 12;
const COMBAT_GIVE_UP_DISTANCE = 14;

/**
 * Met à jour un PNJ.
 * @param teleport si vrai, le PNJ est placé directement à destination (démarrage de partie).
 */
export function updateNpc(world: World, c: Character, dt: number, teleport = false): void {
  if (!c.alive) return;
  const b = c.brain;
  if (b.say && world.clock.t > b.say.until) b.say = undefined;

  if (b.mode !== 'routine') {
    if (world.clock.t > b.modeUntil) endMode(c);
    else if (b.mode === 'combat') return updateCombat(world, c, dt);
    else return updateFlee(world, c, dt);
  }

  const { clock } = world;
  const activity = routineFor(c, clock.weekday, clock.hour, clock.day);
  const key = activityKey(activity);

  if (key !== b.activityKey) {
    startActivity(world, c, activity, key, teleport);
  }

  if (c.offmap) return;

  // Avancer le long du chemin.
  if (b.path.length > 0) {
    walk(c, dt, c.speed);
    return;
  }

  // Arrivé.
  if (activity.kind === 'route') {
    const route = activity.route;
    if (activity.loop || b.routeIndex < route.length - 1) {
      b.routeIndex = (b.routeIndex + 1) % route.length;
      b.path = pathTo(world, c, route[b.routeIndex]);
    }
  } else if (activity.kind === 'offmap') {
    // Arrivé à la sortie : il quitte la carte.
    c.offmap = true;
  } else if (b.idleFacing) {
    c.facing = b.idleFacing;
  }
}

// ─── Réactions ──────────────────────────────────────────────────────────────

function speak(world: World, c: Character, text: string): void {
  c.brain.say = { text, until: world.clock.t + 3 };
}

function isArmed(world: World, c: Character): boolean {
  const id = heldItemId(c);
  return !!id && !!ITEM_INFO[world.items.get(id)!.kind].weapon;
}

/** Un PNJ vient de voir une action. */
export function reactToEvent(world: World, w: Character, e: WorldEvent): void {
  if (!w.alive || w.isPlayer) return;
  const actor = world.byId(e.actor);
  if (!actor) return;
  const guard = w.cls === 'garde';

  switch (e.crime) {
    case 'vol':
      if (e.itemOwner === w.id || e.target === w.id) speak(world, w, 'Rends-moi ça !');
      else speak(world, w, guard ? 'Halte, voleur !' : 'Au voleur !');
      // Les conséquences (statut légal, rumeurs) arrivent à l'incrément 3.
      break;
    case 'empoisonnement':
      speak(world, w, 'Qu\'est-ce que tu mets là-dedans ?!');
      break;
    case 'bousculade':
      if (e.target === w.id) speak(world, w, 'Hé !');
      break;
    case 'agression':
    case 'meurtre':
      if (e.target === w.id) break; // géré par onAttacked
      if (guard && isArmed(world, w)) startCombat(world, w, actor, 'Au nom du roi !');
      else startFlee(world, w, actor, e.crime === 'meurtre' ? 'Au meurtre !' : 'À l\'aide !');
      break;
    case 'mort':
      if (actor.cls === 'roi' || e.detail?.includes('roi')) speak(world, w, 'Le roi est mort !');
      else if (w.brain.mode === 'routine') {
        const who = actor.cls === 'etranger' ? 'L\'étranger' : actor.name;
        speak(world, w, `${who} est mort !`);
      }
      break;
  }
}

/** Un PNJ vient d'être frappé (il le sent, même sans voir l'agresseur). */
export function onAttacked(world: World, victim: Character, attacker: Character): void {
  if (!victim.alive) return;
  if (isArmed(world, victim)) startCombat(world, victim, attacker, 'Tu vas le regretter !');
  else startFlee(world, victim, attacker, 'À l\'aide !');
}

function startCombat(world: World, c: Character, target: Character, shout: string): void {
  const b = c.brain;
  if (b.mode === 'combat' && b.targetId === target.id) {
    b.modeUntil = world.clock.t + 30;
    return;
  }
  b.mode = 'combat';
  b.targetId = target.id;
  b.modeUntil = world.clock.t + 30;
  b.repathIn = 0;
  b.path = [];
  world.releaseSpots(c.id);
  speak(world, c, shout);
}

function startFlee(world: World, c: Character, threat: Character, shout: string): void {
  const b = c.brain;
  b.mode = 'fuite';
  b.targetId = threat.id;
  b.modeUntil = world.clock.t + FLEE_SECONDS;
  b.repathIn = 0;
  b.path = [];
  world.releaseSpots(c.id);
  speak(world, c, shout);
}

function endMode(c: Character): void {
  c.brain.mode = 'routine';
  c.brain.targetId = undefined;
  c.brain.path = [];
  c.brain.activityKey = ''; // force le recalcul du chemin vers la routine
}

function updateCombat(world: World, c: Character, dt: number): void {
  const target = c.brain.targetId ? world.byId(c.brain.targetId) : undefined;
  if (!target || !target.alive || target.offmap || distance(c.pos, target.pos) > COMBAT_GIVE_UP_DISTANCE) {
    endMode(c);
    return;
  }
  const d = distance(c.pos, target.pos);
  if (d <= 1.2) {
    // Au contact : se tourner vers la cible et frapper.
    c.brain.path = [];
    const dx = target.pos.x - c.pos.x, dy = target.pos.y - c.pos.y;
    c.facing = Math.abs(dx) > Math.abs(dy) ? { x: Math.sign(dx), y: 0 } : { x: 0, y: Math.sign(dy) };
    if (c.attackCooldown <= 0) attack(world, c, target);
    return;
  }
  if (d <= 2.2 && lineOfSight(world.map, c.pos, target.pos)) {
    // Tout près : on avance droit sur la cible jusqu'au contact.
    c.brain.path = [];
    const dx = target.pos.x - c.pos.x, dy = target.pos.y - c.pos.y;
    const step = Math.min(c.speed * 1.3 * dt, d - 0.9);
    const nx = c.pos.x + (dx / d) * step, ny = c.pos.y + (dy / d) * step;
    if (world.free(nx, ny, 0.25)) c.pos = { x: nx, y: ny };
    c.facing = Math.abs(dx) > Math.abs(dy) ? { x: Math.sign(dx), y: 0 } : { x: 0, y: Math.sign(dy) };
    return;
  }
  c.brain.repathIn -= dt;
  if (c.brain.repathIn <= 0 || c.brain.path.length === 0) {
    c.brain.path = pathTo(world, c, tileOf(target));
    c.brain.repathIn = 0.4;
  }
  walk(c, dt, c.speed * 1.3);
}

function updateFlee(world: World, c: Character, dt: number): void {
  const threat = c.brain.targetId ? world.byId(c.brain.targetId) : undefined;
  if (!threat || !threat.alive) {
    endMode(c);
    return;
  }
  c.brain.repathIn -= dt;
  if (c.brain.repathIn <= 0 || c.brain.path.length === 0) {
    c.brain.path = pathTo(world, c, fleeTarget(world, c, threat));
    c.brain.repathIn = 1;
  }
  walk(c, dt, c.speed * 1.4);
}

/** Un point praticable à l'opposé de la menace. */
function fleeTarget(world: World, c: Character, threat: Character): Vec {
  const dx = c.pos.x - threat.pos.x, dy = c.pos.y - threat.pos.y;
  const d = Math.hypot(dx, dy) || 1;
  for (const dist of [7, 5, 3]) {
    for (const angle of [0, 0.5, -0.5, 1, -1, 1.5, -1.5]) {
      const ax = (dx / d) * Math.cos(angle) - (dy / d) * Math.sin(angle);
      const ay = (dx / d) * Math.sin(angle) + (dy / d) * Math.cos(angle);
      const x = Math.floor(c.pos.x + ax * dist), y = Math.floor(c.pos.y + ay * dist);
      if (world.map.walkable(x, y) && world.map.findPath(tileOf(c), { x, y }).length > 0) return { x, y };
    }
  }
  return tileOf(c);
}

// ─── Routine ────────────────────────────────────────────────────────────────

function startActivity(world: World, c: Character, a: Activity, key: string, teleport: boolean): void {
  const b = c.brain;
  b.activityKey = key;
  b.activityLabel = a.label;
  b.routeIndex = 0;
  b.idleFacing = undefined;
  world.releaseSpots(c.id);

  let target: Vec;
  if (a.kind === 'at') {
    target = world.claimSpot(a.place, c.id);
    b.idleFacing = PLACES[a.place].facing;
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
    b.path = [];
    if (b.idleFacing) c.facing = b.idleFacing;
    return;
  }
  if (!c.offmap) b.path = pathTo(world, c, target);
}

function pathTo(world: World, c: Character, target: Vec): Vec[] {
  const path = world.map.findPath(tileOf(c), target);
  // On retire la case de départ : le PNJ y est déjà.
  return path.slice(1);
}

function walk(c: Character, dt: number, speed: number): void {
  let budget = speed * dt;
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
