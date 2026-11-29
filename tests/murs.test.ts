// On ne parle pas (et on ne frappe pas) à travers un mur.
import { World } from '../src/sim/world';
import { characterInFront, TALK_REACH } from '../src/sim/actions';

it('pas de dialogue à travers le mur d\'une maison', () => {
  const w = new World({ startDay: 2, startHour: 3 }); // la nuit : chacun dort chez soi
  const p = w.player;
  // Cherche un PNJ chez lui avec un mur juste à côté, et place le joueur de l'autre côté du mur.
  let found = false;
  for (const n of w.npcs) {
    for (const [dx, dy] of [[2, 0], [-2, 0], [0, 2], [0, -2]]) {
      const mx = Math.floor(n.pos.x + dx / 2), my = Math.floor(n.pos.y + dy / 2);
      const px = Math.floor(n.pos.x + dx), py = Math.floor(n.pos.y + dy);
      if (w.map.tile(mx, my) !== 'mur' || !w.map.walkable(px, py)) continue;
      p.pos = { x: px + 0.5, y: py + 0.5 };
      p.facing = { x: -Math.sign(dx), y: -Math.sign(dy) };
      if (Math.hypot(p.pos.x - n.pos.x, p.pos.y - n.pos.y) > TALK_REACH) continue;
      expect(characterInFront(w, p, TALK_REACH)).not.toBe(n);
      found = true;
      break;
    }
    if (found) break;
  }
  expect(found).toBe(true);
});
