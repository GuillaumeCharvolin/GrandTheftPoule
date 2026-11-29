// Les dialogues de rue : quand on croise quelqu'un, il lance parfois une courte phrase.
// C'est un canal d'information de plus, nourri par les mêmes sources que le panneau :
// ce qu'il pense de toi, ce qu'il sait (recherché ? une nouvelle grave ?), son rôle.
// Règles : une phrase courte, rarement (chacun a son délai, et le village aussi), sans hasard (tirage stable).

import type { Character } from './character';
import type { World } from './world';
import { distance } from './character';
import { opinion } from './social';
import { describeFact } from './memory';
import { interest } from './facts';
import { isAsleep } from './perception';
import { hash01 } from './rng';
import { TUNING } from '../data/tuning';

/** Quelques phrases par situation (une est tirée, de façon stable). */
const LINES = {
  recherche_ami: ['La garde te cherche, file !', 'Fais attention, la garde te cherche…'],
  recherche_ennemi: ['À la garde !', 'Le voilà, celui qu\'on recherche !'],
  recherche: ['On dit que la garde te cherche…'],
  deteste: ['Encore toi…', 'Je t\'ai à l\'œil.', 'Passe ton chemin.', 'Toi, ne t\'approche pas.'],
  apprecie: ['Salut l\'ami !', 'Content de te voir !', 'Le bonjour, l\'étranger !'],
  garde: ['Pas d\'histoires ici.', 'Circule.'],
  tavernier: ['Ma bière assomme un homme !', 'Du pain frais, l\'ami ?', 'Le pain, ça remet d\'aplomb.'],
  roi: ['Tu es devant ton roi.'],
  noble: ['Hm.', 'Encore un vagabond.'],
  paysan_veille_impot: ['Demain, la collectrice passe…', 'Encore l\'impôt demain…'],
  paysan: ['Belle journée pour travailler.', 'La terre est dure, cette année.'],
};

function pick(lines: string[], key: string): string {
  return lines[Math.floor(hash01(key) * lines.length)];
}

/** La phrase qu'il te lancerait, s'il en a une. */
export function barkFor(world: World, c: Character): string | undefined {
  const p = world.player;
  const op = opinion(c, p.id);
  const key = `${c.id}:${Math.floor(world.clock.t / 60)}`;
  // 1. Il sait que la garde te recherche.
  const w = world.wanted[p.id];
  if (w && c.memory.some((m) => m.eventId === w.eventId)) {
    if (op >= TUNING.closeThreshold) return pick(LINES.recherche_ami, key);
    if (op <= -TUNING.closeThreshold) return pick(LINES.recherche_ennemi, key);
    return pick(LINES.recherche, key);
  }
  // 2. Une nouvelle grave du jour, qu'il te raconte (s'il ne te déteste pas).
  if (op > -15) {
    const fresh = c.memory.map((m) => world.eventById(m.eventId)!)
      .filter((e) => e && interest(e) >= 60 && world.clock.t - e.t < TUNING.nouvelleFraiche && e.actor !== p.id && e.target !== p.id)
      .sort((a, b) => b.t - a.t)[0];
    if (fresh && !c.brain.cooldowns[`raconte:${fresh.id}`]) {
      c.brain.cooldowns[`raconte:${fresh.id}`] = world.clock.t;
      return describeFact(world, fresh, c.id, p.id);
    }
  }
  // 3. Ce qu'il pense de toi.
  if (op <= -TUNING.closeThreshold) return pick(LINES.deteste, key);
  if (op >= TUNING.closeThreshold) return pick(LINES.apprecie, key);
  // 4. Son rôle, de temps en temps.
  if (hash01(`role:${key}`) > 0.4) return undefined;
  if (world.charges.roi === c.id) return pick(LINES.roi, key);
  if (world.charges.tavernier === c.id) return pick(LINES.tavernier, key);
  if (c.cls === 'garde') return pick(LINES.garde, key);
  if (c.cls === 'courtisan') return pick(LINES.noble, key);
  if (['fermier', 'bucheron', 'saunier'].includes(c.cls)) {
    return world.clock.weekday === 5 ? pick(LINES.paysan_veille_impot, key) : pick(LINES.paysan, key);
  }
  return undefined;
}

/**
 * Chaque seconde : un PNJ qui croise le joueur (à quelques pas, éveillé, pas occupé) lui lance parfois
 * une phrase. Chacun attend un moment avant de reparler, et le village aussi (jamais deux à la fois).
 */
export function streetTalk(world: World): void {
  const p = world.player;
  if (!p.alive || p.offmap || p.jailedUntil !== undefined) return;
  if (world.clock.t - world.lastBark < TUNING.barkVillage) return;
  for (const c of world.npcs) {
    if (!c.alive || c.offmap || isAsleep(c) || c.brain.mode !== 'routine' || c.jailedUntil !== undefined) continue;
    if (distance(c.pos, p.pos) > TUNING.barkDistance) continue;
    if (c.brain.say && world.clock.t < c.brain.say.until) continue;
    if ((c.brain.cooldowns.bark ?? -Infinity) > world.clock.t) continue;
    const text = barkFor(world, c);
    c.brain.cooldowns.bark = world.clock.t + TUNING.barkPersonne;
    if (!text) continue;
    c.brain.say = { text, icon: 'rumeur', from: world.clock.t, until: world.clock.t + 4 };
    world.lastBark = world.clock.t;
    return;
  }
}
