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

it('revenir en nouvel étranger : il n\'hérite ni de la recherche, ni du parrainage, ni des rumeurs de l\'ancien', async () => {
  const { tellFact } = await import('../src/sim/talk');
  const { traceToPlayer } = await import('../src/sim/justice');
  const w = new World({ startDay: 2, startHour: 10 });
  w.player.gold = 40;
  w.sponsor = 'baudouin';
  const gervais = w.byId('gervais')!;
  gervais.opinions.joueur = 30;
  tellFact(w, gervais, 'raoul', 'vol', 'josse', 'poule');
  const lie = w.lastRumor!.eventId;
  w.wanted.joueur = { sentence: 'amende', eventId: 0, crimes: [] };
  w.notebook.met.josse = 1;
  w.notebook.secrets.biere = { from: 'gervais', t: 1 };
  w.kill(w.player, undefined, 'meurt');
  w.respawnAsNewcomer();
  expect(w.wanted.joueur).toBeUndefined();
  expect(w.sponsor).toBeUndefined();
  expect(w.lastRumor).toBeUndefined();
  expect(w.notebook.met.josse).toBeUndefined();
  expect(w.notebook.secrets.biere).toBeDefined(); // ce que le joueur a appris reste
  expect(traceToPlayer(w, gervais, lie)).toBe(false); // la rumeur de l'ancien ne mène pas au nouveau
});
