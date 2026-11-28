import { World } from '../src/sim/world';
import { DAY_SECONDS } from '../src/sim/time';
import { panelFor, thoughtOf } from '../src/sim/panel';
import { learn } from '../src/sim/memory';
import { nextRecruit } from '../src/sim/missions';

describe('le panneau « Qu\'est-ce qui se passe en ce moment ? »', () => {
  it('s\'ouvre par paliers : méfiant, il ne dit presque rien (mais au moins 2 choses)', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const josse = world.byId('josse')!;
    josse.opinions.joueur = -30;
    const hostile = panelFor(world, josse);
    expect(hostile.facts.length + hostile.people.length).toBeGreaterThanOrEqual(2);
    expect(hostile.thought).toBeUndefined();
    expect(hostile.reserved).toBeDefined();
    josse.opinions.joueur = 0;
    expect(panelFor(world, josse).thought).toBeUndefined();
    josse.opinions.joueur = 50;
    const friend = panelFor(world, josse);
    expect(friend.thought).toMatch(/impôt/);
    expect(friend.people.length).toBeGreaterThan(2);
  });

  it('les faits ont leur certitude et leur source ; les avis, leur raison', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const josse = world.byId('josse')!;
    josse.opinions.joueur = 50;
    const e = world.addFact({ actor: 'raoul', verb: 'prend', item: 'or', itemOwner: 'gervais', crime: 'vol', pos: { x: 1, y: 1 } });
    learn(world, world.byId('aude')!, e, 'vu');
    learn(world, josse, e, 'entendu', 'aude');
    const pn = panelFor(world, josse);
    expect(pn.facts[0].text).toBe('Raoul a volé de l\'or à Gervais.');
    expect(pn.facts[0].note).toBe('Aude me l\'a dit');
    const raoul = pn.people.find((l) => l.text.startsWith('Raoul'))!;
    expect(raoul.text).toMatch(/méfie|supporte/);
    expect(raoul.note).toBeDefined();
    expect(pn.people.find((l) => l.text.startsWith('Guillemette'))!.note).toBe('c\'est mon épouse');
  });

  it('les gardes disent quel paysan le capitaine recruterait… et c\'est bien lui qui est recruté', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const predicted = nextRecruit(world)!;
    expect(thoughtOf(world, world.byId('gautier')!)).toContain(predicted.name);
    // On retire des gardes jusqu'à ce que le capitaine doive recruter un paysan.
    for (const id of ['roland', 'gautier', 'thibaut']) {
      const g = world.byId(id)!;
      world.kill(g, undefined, 'meurt');
      learn(world, world.byId('hugo')!, world.events.find((e) => e.verb === 'meurt' && e.actor === id)!, 'entendu');
    }
    const end = world.clock.t + DAY_SECONDS;
    while (world.clock.t < end && predicted.cls !== 'garde') world.step(1 / 20);
    expect(predicted.cls).toBe('garde');
  });
});
