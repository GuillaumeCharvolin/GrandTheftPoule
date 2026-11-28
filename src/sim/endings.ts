// Les fins du royaume : vérifiées chaque seconde. La première atteinte arrête la partie (écran de fin).
// (Pour le MVP : empêcher de « gagner » en ayant détruit le royaume.)

import { ENDING_LIMITS, ENDING_TEXT, type EndingId } from '../data/endings';
import { realRank } from './charges';
import type { World } from './world';

const isPlayerId = (id: string | undefined | null) => !!id && (id === 'joueur' || id.startsWith('ancien-joueur'));

/** Quelle fin le royaume a-t-il atteinte (s'il en a atteint une) ? */
export function endingReached(world: World): EndingId | undefined {
  const L = ENDING_LIMITS;
  const kills = world.events.filter((e) => e.verb === 'meurt' && isPlayerId(e.target) && !e.legit).length;
  if (kills >= L.meurtresJoueur) return 'boucher';
  const alive = world.npcs.filter((c) => c.alive && !c.id.startsWith('ancien-') && c.cls !== 'marchand');
  if (!alive.some((c) => c.cls === 'courtisan') && world.charges.roi !== world.player.id) return 'noblesse';
  if (alive.filter((c) => c.cls === 'garde').length < L.gardesMin) return 'garde';
  if (alive.filter((c) => realRank(c, world.charges) === 'paysan' && ['fermier', 'bucheron', 'saunier'].includes(c.cls)).length < L.paysansMin) return 'bras';
  if (!alive.some((c) => c.cls === 'herboriste' || c.cls === 'aubergiste')) return 'artisans';
  if (alive.length < L.habitantsMin) return 'village';
  return undefined;
}

/** Chaque seconde : la partie s'arrête à la première fin atteinte. */
export function checkEndings(world: World): void {
  if (world.gameOver) return;
  const id = endingReached(world);
  if (!id) return;
  world.gameOver = { id, day: world.clock.day, t: world.clock.t };
  world.say(`${ENDING_TEXT[id].title}.`);
}
