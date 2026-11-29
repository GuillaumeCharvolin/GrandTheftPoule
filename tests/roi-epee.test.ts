// Bug : frapper le roi à l'épée puis l'achever devant la cour → enfermé pour « coups », jamais exécuté.
// À l'arrestation, la peine retenue est celle du crime le plus grave connu de la garde.
import { World } from '../src/sim/world';
import { attack } from '../src/sim/actions';

it('tuer le roi à l\'épée devant la cour mène au procès pour meurtre, et à la mort', { timeout: 60000 }, () => {
  const w = new World({ startDay: 2, startHour: 10 });
  for (let i = 0; i < 20; i++) w.step(1 / 20);
  const k = w.byId('aldric')!, p = w.player;
  const e = w.createItem('epee', p.id); w.giveItem(p, e); p.held = p.inventory.length - 1;
  for (let i = 0; i < 40 && k.alive; i++) {
    p.attackCooldown = 0; p.pos = { x: k.pos.x, y: k.pos.y + 0.9 }; p.facing = { x: 0, y: -1 };
    attack(w, p, k);
    for (let j = 0; j < 4; j++) w.step(1 / 20);
  }
  expect(k.alive).toBe(false);
  while (w.clock.t < 1500 && p.alive) w.step(1 / 20);
  expect(w.messages.some((m) => /Les gardes te jettent au cachot, pour la mort/.test(m.text))).toBe(true);
  expect(w.messages.some((m) => /Ton procès : coupable/.test(m.text))).toBe(true);
  expect(p.alive).toBe(false);
  expect(w.messages.at(-1)!.text).toBe('Tu es mort, exécuté par la garde.');
});
