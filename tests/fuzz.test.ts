// Le testeur automatique : un « joueur » fait n'importe quoi pendant des jours entiers
// (voler, frapper, glisser, mentir, offrir, dénoncer, demander un coup d'État…),
// et l'on vérifie que le monde reste cohérent. Reproductible : chaque partie a sa graine.

import { World } from '../src/sim/world';
import { DAY_SECONDS } from '../src/sim/time';
import { attack, characterInFront, put, take } from '../src/sim/actions';
import { makeRng } from '../src/sim/rng';
import { askFate, askOpinion, askRumor, offerGold, speakOf, tellFact, work } from '../src/sim/talk';
import { denounce } from '../src/sim/missions';
import { askCoup } from '../src/sim/throne';
import type { ItemKind } from '../src/sim/items';

function invariants(world: World): string[] {
  const errors: string[] = [];
  for (const c of world.characters) {
    if (!Number.isFinite(c.pos.x) || !Number.isFinite(c.pos.y)) errors.push(`${c.id} : position invalide`);
    const tile = world.map.tile(Math.floor(c.pos.x), Math.floor(c.pos.y));
    if (c.alive && !c.offmap && c.jailedUntil === undefined && (tile === 'mur' || tile === 'arbre')) {
      errors.push(`${c.id} coincé dans un ${tile} en (${c.pos.x.toFixed(1)},${c.pos.y.toFixed(1)})`);
    }
    for (const [id, op] of Object.entries(c.opinions)) {
      if (!Number.isFinite(op) || op < -100.001 || op > 100.001) errors.push(`${c.id} → ${id} : opinion ${op}`);
    }
    if (c.memory.length > 60) errors.push(`${c.id} : mémoire trop grande`);
  }
  for (const id of Object.keys(world.wanted)) if (!world.byId(id)) errors.push(`recherché inconnu ${id}`);
  for (const id of Object.keys(world.trials)) {
    const c = world.byId(id);
    if (!c) errors.push(`procès d'un inconnu ${id}`);
    else if (c.alive && c.jailedUntil === undefined) errors.push(`${id} attend son procès hors du cachot`);
  }
  for (const [ch, id] of Object.entries(world.charges)) if (id && !world.byId(id)) errors.push(`charge ${ch} → inconnu ${id}`);
  // Cohérence des charges : le bon rôle, une seule charge par personne.
  const ch = world.charges;
  const role = (id: string | null) => (id ? world.byId(id)?.cls : undefined);
  const holderAlive = (id: string | null) => !!id && !!world.byId(id)?.alive;
  if (ch.capitaine && holderAlive(ch.capitaine) && role(ch.capitaine) !== 'garde') errors.push(`capitaine ${ch.capitaine} n'est pas garde`);
  if (ch.collecteur && holderAlive(ch.collecteur) && role(ch.collecteur) !== 'courtisan') errors.push(`collecteur ${ch.collecteur} n'est pas noble`);
  if (ch.tavernier && holderAlive(ch.tavernier) && !['fermier', 'bucheron', 'saunier'].includes(role(ch.tavernier) ?? '')) errors.push(`tavernier ${ch.tavernier} n'est pas paysan`);
  const holders = Object.values(ch).filter(Boolean);
  if (new Set(holders).size !== holders.length) errors.push(`une personne a deux charges : ${JSON.stringify(ch)}`);
  if (!ch.roi && world.voteAt === undefined && world.npcs.some((c) => c.alive && c.cls === 'courtisan') && !world.gameOver) {
    errors.push('trône vide sans vote prévu');
  }
  for (const [id] of Object.entries(world.wanted)) if (!world.byId(id)?.alive) errors.push(`recherché mort : ${id}`);
  const t = [...world.items.values()].find((i) => i.kind === 'coffre' && i.owner === 'couronne');
  if (t && (t.gold ?? 0) < 0) errors.push('trésor négatif');
  return errors;
}

function chaos(seed: number, days: number): { errors: string[]; events: number } {
  const world = new World({ startDay: 1, startHour: 6 });
  const rnd = makeRng(seed);
  const pick = <T,>(a: T[]): T => a[Math.floor(rnd() * a.length)];
  const p = () => world.player;
  const npc = () => pick(world.npcs.filter((c) => c.alive));
  world.player.gold = 50;
  const errors: string[] = [];
  let lastHour = -1;
  while (world.clock.t < days * DAY_SECONDS) {
    // Le joueur meurt ? Il revient en nouvel étranger.
    if (!p().alive) world.respawnAsNewcomer();
    // Une demande en attente ? Réponse au hasard.
    if (world.playerPrompt && world.playerPrompt.answer === undefined) world.playerPrompt.answer = rnd() < 0.5;

    // Une action toutes les ~0,5 s.
    const dir = pick([{ x: 1, y: 0 }, { x: -1, y: 0 }, { x: 0, y: 1 }, { x: 0, y: -1 }, { x: 0, y: 0 }]);
    world.intent.move = dir;
    const r = rnd();
    try {
      if (r < 0.03) {
        // Se téléporter près de quelqu'un, dans son dos ou de face.
        const t = npc();
        if (!t.offmap) {
          const side = pick([-1, 1]);
          const dest = { x: t.pos.x - t.facing.x * side, y: t.pos.y - t.facing.y * side };
          if (world.map.walkable(Math.floor(dest.x), Math.floor(dest.y))) {
            p().pos = dest;
            p().facing = { x: t.facing.x * side, y: t.facing.y * side };
          }
        }
      } else if (r < 0.08) take(world, p());
      else if (r < 0.11) put(world, p());
      else if (r < 0.14) attack(world, p());
      else if (r < 0.16) world.giveItem(p(), world.createItem(pick<ItemKind>(['dague', 'epee', 'poule', 'biere', 'pain']), 'joueur'));
      else if (r < 0.17) tellFact(world, npc(), npc().id, pick(['vol', 'agression', 'meurtre']), npc().id);
      else if (r < 0.18) offerGold(world, npc(), 5);
      else if (r < 0.19) speakOf(world, npc(), npc().id, rnd() < 0.5);
      else if (r < 0.20) work(world, npc(), 1 + Math.floor(rnd() * 3));
      else if (r < 0.205) denounce(world, pick(world.npcs.filter((c) => c.alive && c.cls === 'garde').concat([npc()])), npc(), p());
      else if (r < 0.212) {
        const cap = world.charges.capitaine ? world.byId(world.charges.capitaine) : undefined;
        if (cap?.alive) askCoup(world, cap);
      } else if (r < 0.22) {
        const n = npc();
        askRumor(world, n);
        askOpinion(world, n, npc().id);
        askFate(world, n, npc().id);
      } else if (r < 0.225) {
        const c = characterInFront(world, p());
        if (c) world.kill(c, p(), 'meurt', false, 'dague');
      }
    } catch (e) {
      errors.push(`exception : ${(e as Error).stack}`);
      break;
    }
    for (let i = 0; i < 10; i++) world.step(1 / 20);
    const h = Math.floor(world.clock.t / 25);
    if (h !== lastHour) {
      lastHour = h;
      for (const err of invariants(world)) errors.push(`${world.clock.label()} : ${err}`);
      if (errors.length > 5) break;
    }
  }
  return { errors, events: world.events.length };
}

describe('testeur automatique (parties au hasard)', () => {
  for (const seed of [1, 2, 3, 4, 5, 6]) {
    it(`partie n°${seed} : 6 jours de chaos sans incohérence`, () => {
      const { errors, events } = chaos(seed, 6);
      expect(errors).toEqual([]);
      expect(events).toBeGreaterThan(10);
    }, 60000);
  }
});
