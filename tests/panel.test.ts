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
    // Colin est en surplus : il faut que DEUX gardes tombent, et la phrase le dit.
    expect(thoughtOf(world, world.byId('gautier')!)).toMatch(/Si deux d'entre nous tombaient/);
    for (const id of ['roland', 'thibaut']) {
      const g = world.byId(id)!;
      world.kill(g, undefined, 'meurt');
      learn(world, world.byId('hugo')!, world.events.find((e) => e.verb === 'meurt' && e.actor === id)!, 'entendu');
    }
    const end = world.clock.t + DAY_SECONDS;
    while (world.clock.t < end && predicted.cls !== 'garde') world.step(1 / 20);
    expect(predicted.cls).toBe('garde');
  });
});

describe('les indices', () => {
  it('chaque habitant a une phrase « qui lui trotte dans la tête », sans jeton oublié', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    for (const c of world.npcs) {
      const t = thoughtOf(world, c);
      expect(t.length).toBeGreaterThan(10);
      expect(t).not.toMatch(/\{/);
    }
  });

  it('buter sur une porte fermée : « C\'est fermé… »', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const p = world.player;
    // Devant la ferme de Raoul (porte en 16,18), vide : Raoul est aux champs.
    p.pos = { x: 16.5, y: 19.5 };
    world.intent.move = { x: 0, y: -1 };
    for (let i = 0; i < 40; i++) world.step(1 / 20);
    expect(world.messages.some((m) => m.text.startsWith('C\'est fermé'))).toBe(true);
  });
});

describe('pas de doublons', () => {
  it('une même phrase n\'apparaît qu\'une fois ; un soutien retrouvé reste la même déclaration', async () => {
    const { declareSupport } = await import('../src/sim/throne');
    const world = new World({ startDay: 2, startHour: 10 });
    const g = world.byId('guillemette')!;
    g.opinions.joueur = 60;
    declareSupport(world);
    g.opinions.joueur = 0;
    declareSupport(world);
    g.opinions.joueur = 60;
    declareSupport(world);
    expect(world.events.filter((e) => e.verb === 'soutient' && e.actor === 'guillemette')).toHaveLength(1);
    for (let i = 0; i < 2; i++) learn(world, g, world.addFact({ actor: 'aldric', verb: 'non-paye', crime: null, pos: { x: 1, y: 1 } }), 'entendu', 'josse');
    const texts = panelFor(world, g).facts.map((f) => f.text);
    expect(new Set(texts).size).toBe(texts.length);
  });
});

describe('portes et potions', () => {
  it('on sort toujours d\'une maison fermée, sans rester coincé sur le seuil', () => {
    const world = new World({ startDay: 2, startHour: 23 });
    const b = world.buildingAt({ x: 17.5, y: 17.5 })!; // la ferme de Raoul (son coffre)
    const door = b.doors[0];
    const inside = [...b.tiles].map((k) => k.split(',').map(Number)).find(([x, y]) => Math.abs(x - door.x) + Math.abs(y - door.y) === 1)!;
    const p = world.player;
    p.pos = { x: inside[0] + 0.5, y: inside[1] + 0.5 };
    const dir = { x: door.x - inside[0], y: door.y - inside[1] };
    world.intent.move = dir;
    for (let i = 0; i < 60; i++) world.step(1 / 20);
    expect(world.buildingAt(p.pos)).toBeUndefined();
    expect(Math.hypot(p.pos.x - (door.x + 0.5), p.pos.y - (door.y + 0.5))).toBeGreaterThan(0.9);
  });

  it('la potion de soin rend toute la santé', async () => {
    const { consume } = await import('../src/sim/actions');
    const world = new World({ startDay: 2, startHour: 10 });
    const p = world.player;
    p.hp = 2;
    world.giveItem(p, world.createItem('remede', p.id));
    expect(consume(world, p).ok).toBe(true);
    expect(p.hp).toBe(p.maxHp);
  });
});
