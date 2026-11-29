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

describe('poches et corps', () => {
  it('on glisse un objet dans la poche d\'un assommé, même de face', async () => {
    const { put } = await import('../src/sim/actions');
    const w = new World({ startDay: 2, startHour: 10 });
    const josse = w.byId('josse')!;
    w.knockOut(josse);
    const p = w.player;
    p.pos = { x: josse.pos.x + josse.facing.x * 0.9, y: josse.pos.y + josse.facing.y * 0.9 }; // devant lui
    p.facing = { x: -josse.facing.x, y: -josse.facing.y };
    const d = w.createItem('dague', p.id); w.giveItem(p, d); p.held = p.inventory.length - 1;
    expect(put(w, p).ok).toBe(true);
    expect(josse.inventory).toContain(d.id);
  });

  it('un corps tombé à l\'eau ne se fouille pas', async () => {
    const { take } = await import('../src/sim/actions');
    const w = new World({ startDay: 2, startHour: 10 });
    const g = w.byId('gautier')!;
    g.pos = { x: 40.5, y: 31.5 }; // dans la rivière
    expect(w.map.tile(40, 31)).toBe('eau');
    w.kill(g, w.player, 'tombe à l\'eau et se noie');
    const p = w.player;
    p.pos = { x: 39.6, y: 31.5 }; p.facing = { x: 1, y: 0 };
    const r = take(w, p);
    expect(r.ok).toBe(false);
    expect(r.message).toMatch(/emporté/);
  });
});

describe('les témoins, avant d\'agir', () => {
  it('wouldSee : ceux qui regardent te voient ; la victime prise par derrière, non', async () => {
    const { wouldSee } = await import('../src/sim/actions');
    const w = new World({ startDay: 2, startHour: 10 });
    const b = w.byId('berthe')!;
    const p = w.player;
    b.facing = { x: 0, y: 1 };
    p.pos = { x: b.pos.x, y: b.pos.y + 0.9 }; // devant elle
    expect(wouldSee(w, p).map((c) => c.id)).toContain('berthe');
    p.pos = { x: b.pos.x, y: b.pos.y - 0.9 }; // dans son dos
    expect(wouldSee(w, p).map((c) => c.id)).not.toContain('berthe');
  });
});
