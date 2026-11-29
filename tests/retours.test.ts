// Retours de la partie complète (trois routes) : vol, roi intouchable, cachot, bière, pain, trésor.
import { World } from '../src/sim/world';
import { take } from '../src/sim/actions';
import { offerItem } from '../src/sim/talk';
import { learn } from '../src/sim/memory';
import { applySentence, declareWanted } from '../src/sim/justice';
import { isKO } from '../src/sim/character';
import { treasury } from '../src/sim/throne';

describe('voler', () => {
  it('on ne fait les poches de quelqu\'un que dans son dos', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const josse = world.byId('josse')!, p = world.player;
    josse.facing = { x: 0, y: -1 };
    p.pos = { x: josse.pos.x, y: josse.pos.y - 1 };
    p.facing = { x: 0, y: 1 };
    expect(take(world, p).ok).toBe(false); // de face
    p.pos = { x: josse.pos.x, y: josse.pos.y + 1 };
    p.facing = { x: 0, y: -1 };
    expect(take(world, p).ok).toBe(true); // de dos
  });

  it('un vol dehors ne réveille pas ceux qui dorment dans une maison', () => {
    const world = new World({ startDay: 2, startHour: 23.5 });
    const sleepers = world.npcs.filter((c) => c.brain.activityLabel === 'dort');
    const outside = { x: 14.5, y: 19.5 }; // devant la ferme de Josse
    world.wakeSleepersNear(outside);
    expect(sleepers.filter((c) => c.brain.awake && world.buildingAt(c.pos))).toEqual([]);
  });
});

describe('justice', () => {
  it('le roi est au-dessus des lois : on ne le recherche pas', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const e = world.addFact({ actor: 'aldric', verb: 'attaque', target: 'josse', crime: 'meurtre', pos: { x: 10, y: 10 } });
    learn(world, world.byId('hugo')!, e, 'entendu', 'raoul');
    declareWanted(world, 'aldric', 'execution', [e.id], world.byId('hugo')!);
    expect(world.wanted.aldric).toBeUndefined();
  });

  it('le cachot coûte la moitié de son or, versée au trésor', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const p = world.player;
    p.gold = 40;
    const before = treasury(world)!.gold!;
    const e = world.addFact({ actor: 'joueur', verb: 'attaque', target: 'josse', crime: 'agression', pos: p.pos });
    world.wanted.joueur = { sentence: 'cachot', eventId: e.id, crimes: [e.id], trial: false };
    applySentence(world, p, world.byId('gautier')!);
    expect(p.gold).toBe(20);
    expect(treasury(world)!.gold).toBe(before + 20);
  });
});

describe('la bière et le pain', () => {
  it('un homme boit la bière et s\'effondre un moment ; une femme la refuse', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const p = world.player;
    const b1 = world.createItem('biere', p.id); world.giveItem(p, b1);
    expect(offerItem(world, world.byId('guillemette')!, b1.id).ok).toBe(false);
    expect(offerItem(world, world.byId('josse')!, b1.id).ok).toBe(true);
    expect(isKO(world.byId('josse')!, world.clock.t)).toBe(true);
    expect(world.byId('josse')!.hp).toBeGreaterThan(0);
  });

  it('celui qui reçoit du pain se tourne vers toi et se fige : on peut passer dans son dos', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const p = world.player;
    const josse = world.byId('josse')!;
    p.pos = { x: josse.pos.x + 1, y: josse.pos.y };
    const pain = world.createItem('pain', p.id); world.giveItem(p, pain);
    offerItem(world, josse, pain.id);
    expect(josse.facing).toEqual({ x: 1, y: 0 });
    p.pos = { x: josse.pos.x - 1.5, y: josse.pos.y }; // dans son dos
    for (let i = 0; i < 10; i++) world.step(1 / 20);
    expect(josse.facing).toEqual({ x: 1, y: 0 }); // il ne te suit pas des yeux
  });
});

describe('le pain fige', () => {
  it('un PNJ en marche à qui on offre du pain s\'arrête pour le manger', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    for (let i = 0; i < 20; i++) world.step(1 / 20);
    const hugo = world.byId('hugo')!; // en ronde
    const p = world.player;
    const pain = world.createItem('pain', p.id); world.giveItem(p, pain);
    offerItem(world, hugo, pain.id);
    const before = { ...hugo.pos };
    for (let i = 0; i < 3 * 20; i++) world.step(1 / 20);
    expect(Math.hypot(hugo.pos.x - before.x, hugo.pos.y - before.y)).toBeLessThan(0.01);
  });
});

describe('le trésor', () => {
  it('un noble qui voit le trésor pillé le crie, et ceux qui sont là l\'apprennent', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    for (let i = 0; i < 40; i++) world.step(1 / 20);
    treasury(world)!.gold = 0;
    for (let i = 0; i < 40; i++) world.step(1 / 20);
    const knowers = world.npcs.filter((c) => c.memory.some((m) => world.eventById(m.eventId)?.verb === 'tresor-vole'));
    expect(knowers.length).toBeGreaterThan(1);
  });
});

describe('les cœurs', () => {
  it('un cadeau fait monter l\'estime : le PNJ garde de quoi afficher des cœurs', async () => {
    const { offerGold } = await import('../src/sim/talk');
    const world = new World({ startDay: 2, startHour: 10 });
    world.player.gold = 10;
    offerGold(world, world.byId('josse')!, 5);
    expect(world.byId('josse')!.heartDelta!).toBeGreaterThan(1);
  });
});

describe('les objets en poche', () => {
  it('un cadeau va dans la poche (pas dans la main) ; à la fouille, il dit qui le lui a offert', async () => {
    const { search } = await import('../src/sim/evidence');
    const world = new World({ startDay: 2, startHour: 10 });
    const p = world.player;
    // Un meurtre à la dague que Gautier connaît, sans coupable.
    const victim = world.byId('enguerrand')!;
    world.kill(victim, p, 'est poignardé dans le dos', false, 'dague');
    const gautier = world.byId('gautier')!;
    gautier.memory = [{ eventId: world.addFact({ actor: 'gautier', verb: 'decouvre', target: 'enguerrand', crime: null, pos: victim.pos, item: 'dague' }).id, source: 'vu' }];
    // Tu offres la dague à Raoul.
    const raoul = world.byId('raoul')!;
    const dague = world.createItem('dague', p.id); world.giveItem(p, dague);
    expect(offerItem(world, raoul, dague.id).ok).toBe(true);
    expect(raoul.held).toBe(-1); // dans sa poche
    const r = search(world, gautier, raoul);
    expect(r.text).toMatch(/qui lui en a fait cadeau/);
    expect(world.events.some((e) => e.verb === 'preuve' && e.actor === 'joueur')).toBe(true);
    expect(world.events.some((e) => e.verb === 'preuve' && e.actor === 'raoul')).toBe(false);
  });
});
