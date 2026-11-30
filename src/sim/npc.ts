// Le « cerveau » d'un PNJ : suivre sa mission ou le schedule de son rôle, faire ses demandes,
// réagir à ce qu'il voit (opinions, fuite, combat).

import { distance, heldItemId, isKO, tileOf, type Character } from './character';
import type { Vec } from './map';
import { activityKey, scheduleFor, type Activity } from './roles';
import { missionActivity } from './missions';
import { chargesOf } from './charges';
import { attack, type WorldEvent } from './actions';
import { ITEM_INFO } from './items';
import { canSee, isAsleep, lineOfSight } from './perception';
import { enterMode, leaveMode } from './intentions';
import { applySentence, canArrest, declareWanted, judge, knowsWanted, looksAway, ARREST_DISTANCE } from './justice';
import { answerRequest, changeOpinion, REQUEST_TEXT } from './social';
import { PLACES } from '../data/places';
import { TUNING } from '../data/tuning';
import { isFem } from '../data/villagers';
import type { World } from './world';

const EXIT = PLACES.sortie_est.spots[0];
const FLEE_SECONDS = 12;
const COMBAT_GIVE_UP_DISTANCE = 14;
const TALK_DISTANCE = 1.6;

/**
 * Met à jour un PNJ.
 * Priorités : survie (fuite) et combat > demande en cours > mission (charge) > schedule du rôle.
 * @param teleport si vrai, le PNJ est placé directement à destination (démarrage de partie).
 */
export function updateNpc(world: World, c: Character, dt: number, teleport = false): void {
  if (!c.alive) return;
  const b = c.brain;
  // (une longue phrase reste le temps d'être lue : voir aussi l'affichage)
  if (b.say && world.clock.t > Math.max(b.say.until, b.say.from + 1.5 + b.say.text.length / 14)) b.say = undefined;

  if (b.mode !== 'routine') {
    if (world.clock.t > b.modeUntil) endMode(c);
    else if (b.mode === 'combat') return updateCombat(world, c, dt);
    else if (b.mode === 'arrestation') return updateArrest(world, c, dt);
    else return updateFlee(world, c, dt);
  }

  // Un garde qui reconnaît une personne recherchée part l'arrêter.
  if (canArrest(c, world.clock.t)) lookForWanted(world, c);
  if (b.mode === 'arrestation') return;

  // Il mange le pain qu'on vient de lui offrir : il s'arrête, figé, sans tourner la tête (on peut passer dans son dos).
  if (b.watchUntil !== undefined && world.clock.t < b.watchUntil && b.watchFacing) {
    c.facing = b.watchFacing;
    return;
  }

  // Une demande qui traîne trop est abandonnée.
  if (b.request && b.request.answer === undefined && world.clock.t > b.request.until) b.request.answer = false;

  const { clock } = world;
  const activity = (teleport ? undefined : missionActivity(world, c))
    ?? scheduleFor(c, { weekday: clock.weekday, hour: clock.hour, day: clock.day, charges: chargesOf(world.charges, c.id) });
  const key = activityKey(activity);

  if (key !== b.activityKey) {
    startActivity(world, c, activity, key, teleport);
  }

  if (c.offmap) return;

  // Interpellé : il s'arrête et se tourne vers celui qui veut lui parler.
  if (b.heldUntil !== undefined && world.clock.t < b.heldUntil) {
    const caller = b.heldBy ? world.byId(b.heldBy) : undefined;
    if (caller) faceTowards(c, caller.pos);
    return;
  }

  if (activity.kind === 'follow' || activity.kind === 'goto-char') {
    updateApproach(world, c, activity, dt);
    return;
  }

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

// ─── Aller voir quelqu'un, le suivre, lui demander quelque chose ─────────────

function faceTowards(c: Character, p: Vec): void {
  const dx = p.x - c.pos.x, dy = p.y - c.pos.y;
  if (dx === 0 && dy === 0) return;
  c.facing = Math.abs(dx) > Math.abs(dy) ? { x: Math.sign(dx), y: 0 } : { x: 0, y: Math.sign(dy) };
}

function updateApproach(world: World, c: Character, a: Extract<Activity, { kind: 'follow' | 'goto-char' }>, dt: number): void {
  const target = world.byId(a.targetId);
  const b = c.brain;
  if (!target || !target.alive || target.offmap) {
    if (b.request && b.request.answer === undefined) b.request.answer = false;
    return;
  }
  const d = distance(c.pos, target.pos);
  const stop = a.kind === 'follow' ? 1.8 : TALK_DISTANCE;
  // À portée de voix, on interpelle la personne : elle s'arrête pour écouter.
  if (a.kind === 'goto-char' && d <= 6 && !target.isPlayer && target.brain.mode === 'routine' &&
      lineOfSight(world.map, c.pos, target.pos)) {
    if (!(target.brain.heldUntil && target.brain.heldUntil > world.clock.t)) speak(world, c, `${target.name} !`, 'alerte', 0, 1.5);
    target.brain.heldUntil = world.clock.t + 1.5;
    target.brain.heldBy = c.id;
  }
  if (d <= stop && lineOfSight(world.map, c.pos, target.pos)) {
    b.path = [];
    faceTowards(c, target.pos);
    if (a.kind === 'goto-char' && b.request && b.request.answer === undefined && b.request.to === target.id) {
      resolveRequest(world, c, target);
    }
    return;
  }
  b.repathIn -= dt;
  if (b.repathIn <= 0 || b.path.length === 0) {
    b.path = pathTo(world, c, tileOf(target));
    if (b.path.length > 0) b.path.pop(); // s'arrêter à côté, pas sur la personne
    b.repathIn = 0.5;
  }
  walk(c, dt, c.speed);
}

/** Pose la demande en cours à la personne, et note sa réponse. */
function resolveRequest(world: World, from: Character, to: Character): void {
  const r = from.brain.request!;
  const text = REQUEST_TEXT[r.what];

  // Une demande au joueur : le jeu lui pose la question, on attend sa réponse.
  if (to.isPlayer) {
    const p = world.playerPrompt;
    if (!p) {
      world.playerPrompt = { fromId: from.id, what: r.what, detail: r.detail, until: world.clock.t + 25 };
      speak(world, from, text.ask, text.icon, 0, 25);
    } else if (p.fromId === from.id && p.answer !== undefined) {
      r.answer = p.answer;
      world.playerPrompt = undefined;
      from.brain.say = undefined;
      if (!r.answer) changeOpinion(from, to.id, TUNING.refusal);
    }
    return;
  }

  const busy = isAsleep(to) || to.brain.mode !== 'routine' || to.brain.mission?.kind === 'escorte' ||
    (!!to.brain.request && to.brain.request.answer === undefined);
  const ans = answerRequest(from, to, r.what, {
    busy,
    charges: world.charges,
    canPay: r.what === 'impot' ? to.gold >= TUNING.impot : undefined,
    official: r.official,
  });
  faceTowards(to, from.pos);
  speak(world, from, text.ask, text.icon);
  speak(world, to, ans.text, ans.ok ? 'oui' : 'non', 1.2);
  r.answer = ans.ok;
  from.brain.cooldowns[`${to.id}:${r.what}`] = world.clock.t + TUNING.requestCooldown;
  if (!ans.ok) changeOpinion(from, to.id, TUNING.refusal);
}

// ─── Réactions ──────────────────────────────────────────────────────────────

/** Affiche une bulle : phrase (vue de près) et icône (vue de loin). */
export function speak(world: World, c: Character, text: string, icon = 'alerte', delay = 0, duration = 4.5): void {
  c.brain.say = { text, icon, from: world.clock.t + delay, until: world.clock.t + delay + duration };
}

function isArmed(world: World, c: Character): boolean {
  const id = heldItemId(c);
  return !!id && !!ITEM_INFO[world.items.get(id)!.kind].weapon;
}

/** Un PNJ vient de voir une action : il réagit (son opinion a déjà changé, voir memory.learn). */
export function reactToEvent(world: World, w: Character, e: WorldEvent): void {
  if (!w.alive || w.isPlayer) return;
  const actor = world.byId(e.actor);
  if (!actor) return;
  const guard = w.cls === 'garde';

  // Un garde témoin d'un crime le juge sur-le-champ (la personne devient recherchée).
  if (guard && e.crime && e.crime !== 'bousculade') judge(world, w, true);

  switch (e.crime) {
    case 'vol': {
      const victim = e.target ?? e.itemOwner;
      if (victim === w.id) speak(world, w, 'Rends-moi ça !');
      else speak(world, w, guard ? 'Halte, voleur !' : 'Au voleur !');
      if (guard && actor.alive && canArrest(w, world.clock.t)) startArrest(world, w, actor);
      break;
    }
    case 'bousculade':
      if (e.target === w.id) speak(world, w, 'Hé !');
      break;
    case 'agression':
    case 'meurtre':
      if (e.target === w.id) break; // géré par onAttacked
      if (guard && isArmed(world, w)) startCombat(world, w, actor, 'Au nom du roi !');
      else startFlee(world, w, actor, e.crime === 'meurtre' ? 'Au meurtre !' : 'À l\'aide !');
      break;
    case 'mort': {
      // Une mort causée par quelqu'un (noyade après une bousculade…) compte comme un meurtre pour qui l'a vue.
      const killer = e.target ? world.byId(e.target) : undefined;
      if (killer && !e.legit && killer.id !== w.id) {
        if (guard && isArmed(world, w) && killer.alive) startCombat(world, w, killer, 'Assassin !');
      }
      // (la succession n'a pas encore eu lieu : le mort tient encore la charge de roi)
      if (world.charges.roi === actor.id) speak(world, w, 'Le roi est mort !');
      else if (w.brain.mode === 'routine') {
        const who = actor.cls === 'sans-metier' ? 'L\'étranger' : actor.name;
        speak(world, w, `${who} est mort${isFem(actor.id) ? 'e' : ''} !`);
      }
      break;
    }
  }
}

/** Un PNJ vient d'être frappé (il le sent, même sans voir l'agresseur). */
export function onAttacked(world: World, victim: Character, attacker: Character): void {
  if (!victim.alive) return;
  if (isArmed(world, victim)) startCombat(world, victim, attacker, 'Tu vas le regretter !');
  else startFlee(world, victim, attacker, 'À l\'aide !');
}

function startCombat(world: World, c: Character, target: Character, shout: string, force = false): void {
  if (enterMode(world, c, 'combat', target, 30, force)) speak(world, c, shout);
}

function startFlee(world: World, c: Character, threat: Character, shout: string): void {
  if (enterMode(world, c, 'fuite', threat, FLEE_SECONDS)) speak(world, c, shout);
}

const endMode = leaveMode;

function updateCombat(world: World, c: Character, dt: number): void {
  const target = c.brain.targetId ? world.byId(c.brain.targetId) : undefined;
  if (!target || !target.alive || target.offmap || distance(c.pos, target.pos) > COMBAT_GIVE_UP_DISTANCE) {
    endMode(c);
    return;
  }
  // L'adversaire est à terre : un garde l'arrête (s'il est recherché) ; les autres en restent là.
  if (isKO(target, world.clock.t)) {
    if (c.cls === 'garde' && world.wanted[target.id]) startArrest(world, c, target, true);
    else endMode(c);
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
  b.awake = false;
  b.routeIndex = 0;
  b.idleFacing = undefined;
  world.releaseSpots(c.id);

  let target: Vec | undefined;
  if (a.kind === 'at') {
    target = world.claimSpot(a.place, c.id);
    b.idleFacing = PLACES[a.place].facing;
  } else if (a.kind === 'route') {
    target = a.route[0];
  } else if (a.kind === 'offmap') {
    target = EXIT;
  }

  // Revenir d'ailleurs : il réapparaît à l'entrée de la carte.
  if (c.offmap && a.kind !== 'offmap') {
    c.offmap = false;
    c.pos = { x: EXIT.x + 0.5, y: EXIT.y + 0.5 };
  }

  b.repathIn = 0;
  if (!target) {
    b.path = [];
    return;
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

// ─── Arrestations ───────────────────────────────────────────────────────────

/** Le garde cherche du regard une personne recherchée qu'il sait devoir arrêter. */
function lookForWanted(world: World, g: Character): void {
  for (const id of Object.keys(world.wanted)) {
    const x = world.byId(id);
    if (!x || !x.alive || x.offmap || x.jailedUntil !== undefined || x.id === g.id) continue;
    const w = knowsWanted(world, g, id);
    if (!w) continue;
    if (!canSee(world.map, g, x.pos, world.clock.hour)) continue; // (rien dans son dos)
    if ((g.brain.cooldowns[`ferme:${id}`] ?? -Infinity) > world.clock.t) continue;
    if (looksAway(g, x, w)) {
      g.brain.cooldowns[`ferme:${id}`] = world.clock.t + 300;
      speak(world, g, 'Je n\'ai rien vu… pour cette fois.', 'oui');
      continue;
    }
    startArrest(world, g, x);
    return;
  }
}

/** `force` : passer du combat à l'arrestation (l'adversaire est à terre). */
export function startArrest(world: World, g: Character, x: Character, force = false): void {
  if (enterMode(world, g, 'arrestation', x, 60, force)) {
    speak(world, g, `Halte, ${x.isPlayer ? 'l\'étranger' : x.name} !`, 'alerte', 0, 2);
    // Au joueur, la garde dit pourquoi (dans le bandeau : la bulle reste courte).
    const why = world.wanted[x.id]?.reason;
    // (une seule fois par avis de recherche, même si le garde reprend la poursuite)
    const w = world.wanted[x.id];
    const k = `arreteDit:${w?.eventId}`;
    if (x.isPlayer && why && !g.brain.cooldowns[k]) {
      g.brain.cooldowns[k] = world.clock.t;
      world.say(`${g.name} vient t'arrêter, pour ${why}.`);
    }
  }
}

function updateArrest(world: World, g: Character, dt: number): void {
  const x = g.brain.targetId ? world.byId(g.brain.targetId) : undefined;
  if (!x || !x.alive || x.offmap || x.jailedUntil !== undefined || !world.wanted[x.id] ||
      distance(g.pos, x.pos) > TUNING.poursuiteMax) {
    endMode(g);
    return;
  }
  const d = distance(g.pos, x.pos);
  if (d <= ARREST_DISTANCE && lineOfSight(world.map, g.pos, x.pos)) {
    g.brain.path = [];
    faceTowards(g, x.pos);
    // À terre : on l'embarque (ou on l'exécute), sans lui demander son avis.
    if (isKO(x, world.clock.t)) {
      applySentence(world, x, g);
      endMode(g);
      return;
    }
    // Il vient de refuser de se rendre à un autre garde : pas de nouvelle sommation.
    if ((world.resisting[x.id] ?? -Infinity) > world.clock.t) {
      startCombat(world, g, x, 'Rends-toi !', true);
      return;
    }
    // Sinon : la sommation (le verbe Demander).
    if (!g.brain.request) g.brain.request = { to: x.id, what: 'rendre', until: world.clock.t + 30 };
    if (g.brain.request.answer === undefined) {
      resolveRequest(world, g, x);
      return;
    }
    const ok = g.brain.request.answer;
    g.brain.request = undefined;
    if (ok) {
      applySentence(world, x, g);
      endMode(g);
    } else {
      // Refus d'obtempérer : la sanction s'aggrave, et c'est le combat.
      const w = world.wanted[x.id];
      if (w && w.sentence === 'amende') declareWanted(world, x.id, 'cachot', [], g, false, `${x.isPlayer ? 'tu as' : 'a'} refusé de te rendre`.replace('a refusé de te rendre', 'a refusé de se rendre'));
      world.resisting[x.id] = world.clock.t + 60;
      startCombat(world, g, x, 'Tu l\'auras voulu !', true);
    }
    return;
  }
  g.brain.repathIn -= dt;
  if (g.brain.repathIn <= 0 || g.brain.path.length === 0) {
    g.brain.path = pathTo(world, g, tileOf(x));
    if (g.brain.path.length > 0) g.brain.path.pop();
    g.brain.repathIn = 0.4;
  }
  walk(g, dt, g.speed * 1.3);
}
