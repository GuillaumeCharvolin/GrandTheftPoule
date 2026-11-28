import { World } from '../src/sim/world';
import { DAY_SECONDS } from '../src/sim/time';
import { converse, describeFact, knows, knowsDeath, knowsMissing, learn } from '../src/sim/memory';
import { opinion } from '../src/sim/social';

function runUntil(world: World, day: number, hour: number): void {
  const target = (day - 1) * DAY_SECONDS + (hour / 24) * DAY_SECONDS;
  while (world.clock.t < target) world.step(1 / 20);
}

/** Un vol commis par le joueur, vu par `witness`. */
function theftSeenBy(world: World, witness: string) {
  const e = world.addFact({ actor: 'joueur', verb: 'prend', item: 'poule', itemOwner: 'josse', crime: 'vol', pos: { x: 14.5, y: 22.5 } });
  learn(world, world.byId(witness)!, e, 'vu');
  return e;
}

describe('rumeurs', () => {
  it('un fait se raconte et se décrit en une phrase', () => {
    const world = new World({ startDay: 2, startHour: 20 });
    const e = theftSeenBy(world, 'raoul');
    expect(describeFact(world, e)).toBe('L\'étranger a volé une poule à Josse.');
    converse(world, world.byId('raoul')!, world.byId('gervais')!);
    expect(knows(world.byId('gervais')!, e.id)).toBe(true);
    expect(world.byId('gervais')!.memory.at(-1)!.source).toBe('entendu');
  });

  it('ce qu\'on a entendu pèse moins que ce qu\'on a vu', () => {
    const world = new World({ startDay: 2, startHour: 20 });
    const raoul = world.byId('raoul')!, gervais = world.byId('gervais')!;
    theftSeenBy(world, 'raoul');
    converse(world, raoul, gervais);
    expect(opinion(gervais, 'joueur')).toBeGreaterThan(opinion(raoul, 'joueur'));
    expect(opinion(gervais, 'joueur')).toBeLessThan(0);
  });

  it('on se tait sur quelqu\'un qu\'on aime', () => {
    const world = new World({ startDay: 2, startHour: 20 });
    const raoul = world.byId('raoul')!;
    raoul.opinions.joueur = 80;
    const e = theftSeenBy(world, 'raoul');
    converse(world, raoul, world.byId('gervais')!);
    expect(knows(world.byId('gervais')!, e.id)).toBe(false);
  });

  it('un garde parle même s\'il apprécie le coupable (devoir)', () => {
    const world = new World({ startDay: 2, startHour: 20 });
    const gautier = world.byId('gautier')!;
    gautier.opinions.joueur = 60;
    const e = theftSeenBy(world, 'gautier');
    converse(world, gautier, world.byId('gervais')!);
    expect(knows(world.byId('gervais')!, e.id)).toBe(true);
  });

  it('on ne croit pas quelqu\'un qu\'on déteste', () => {
    const world = new World({ startDay: 2, startHour: 20 });
    world.byId('josse')!.opinions.raoul = -80;
    const e = theftSeenBy(world, 'raoul');
    converse(world, world.byId('raoul')!, world.byId('josse')!);
    expect(knows(world.byId('josse')!, e.id)).toBe(false);
  });

  it('le soir, à la taverne, une rumeur se propage d\'elle-même', () => {
    const world = new World({ startDay: 2, startHour: 18.5 });
    const e = theftSeenBy(world, 'gervais'); // l'aubergiste est au comptoir toute la soirée
    runUntil(world, 2, 21.9);
    const heard = world.npcs.filter((c) => knows(c, e.id)).length;
    expect(heard).toBeGreaterThan(2);
  });
});

describe('corps et disparitions', () => {
  it('celui qui voit un corps découvre la mort, et la nouvelle circule', () => {
    const world = new World({ startDay: 2, startHour: 9 });
    const raoul = world.byId('raoul')!;
    world.kill(raoul, undefined, 'meurt');
    for (const c of world.npcs) c.memory = [];
    runUntil(world, 2, 12);
    const finders = world.npcs.filter((c) => knowsDeath(world, c, 'raoul'));
    expect(finders.length).toBeGreaterThan(0);
  });

  it('un corps tombé à l\'eau n\'est pas retrouvé', () => {
    const world = new World({ startDay: 2, startHour: 9 });
    const colin = world.byId('colin')!;
    colin.pos = { x: 57.5, y: 31.5 };
    world.kill(colin, undefined, 'se noie');
    for (const c of world.npcs) c.memory = [];
    runUntil(world, 2, 10);
    expect(world.events.some((e) => e.verb === 'decouvre' && e.target === 'colin')).toBe(false);
  });

  it('un époux remarque la nuit que sa femme n\'est pas rentrée', () => {
    const world = new World({ startDay: 2, startHour: 20 });
    const guillemette = world.byId('guillemette')!;
    guillemette.pos = { x: 3.5, y: 38.5 };
    world.kill(guillemette, undefined, 'meurt');
    for (const c of world.npcs) c.memory = [];
    runUntil(world, 2, 23.2);
    expect(knowsMissing(world, world.byId('josse')!, 'guillemette')).toBe(true);
  });

  it('le roi remarque que l\'impôt n\'est pas arrivé', () => {
    const world = new World({ startDay: 1, startHour: 7 });
    const erm = world.byId('ermengarde')!;
    erm.pos = { x: 3.5, y: 38.5 };
    world.kill(erm, undefined, 'meurt');
    for (const c of world.npcs) c.memory = [];
    runUntil(world, 1, 13.2);
    expect(knowsMissing(world, world.byId('aldric')!, 'ermengarde')).toBe(true);
  });
});

describe('rapports', () => {
  it('un garde qui voit un meurtre va prévenir le capitaine', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    // (Raoul doit être vraiment mort : sinon, le premier qui le croise vivant dément la nouvelle.)
    world.byId('raoul')!.alive = false;
    const e = world.addFact({ actor: 'joueur', verb: 'attaque', target: 'raoul', crime: 'meurtre', pos: { x: 10, y: 27 } });
    learn(world, world.byId('gautier')!, e, 'vu');
    expect(world.byId('gautier')!.brain.mission?.kind).toBe('rapport');
    runUntil(world, 2, 12);
    expect(knows(world.byId('hugo')!, e.id)).toBe(true);
  });
});

describe('pas de fausse alerte', () => {
  it('une partie qui commence en milieu de journée n\'invente pas de disparition', () => {
    for (const [day, hour] of [[1, 10], [2, 10], [2, 12]]) {
      const world = new World({ startDay: day, startHour: hour });
      runUntil(world, day, 21.5);
      expect(world.events.filter((e) => e.verb === 'disparait').map((e) => e.actor), `jour ${day} ${hour}h`).toEqual([]);
    }
  });
});

describe('confiance et dernier état observé', () => {
  it('une rumeur s\'affaiblit à chaque bouche, et finit par ne plus être répétée', async () => {
    const { learn, confidenceOf } = await import('../src/sim/memory');
    const world = new World({ startDay: 2, startHour: 10 });
    const e = world.addFact({ actor: 'raoul', verb: 'prend', item: 'or', itemOwner: 'gervais', crime: 'vol', pos: { x: 1, y: 1 } });
    const chain = ['josse', 'aude', 'fulbert', 'arnaud', 'enguerrand', 'mahaut'].map((id) => world.byId(id)!);
    learn(world, chain[0], e, 'vu');
    for (let i = 1; i < chain.length; i++) learn(world, chain[i], e, 'entendu', chain[i - 1].id);
    const c = chain.map((x) => confidenceOf(x, e.id));
    expect(c[0]).toBe(1);
    for (let i = 1; i < c.length; i++) expect(c[i]).toBeLessThan(c[i - 1]);
    expect(c[c.length - 1]).toBeLessThan(0.3);
  });

  it('chacun retient où il a vu quelqu\'un pour la dernière fois, et ce qu\'il tenait', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const josse = world.byId('josse')!, raoul = world.byId('raoul')!;
    raoul.pos = { x: josse.pos.x + 1, y: josse.pos.y };
    josse.facing = { x: 1, y: 0 };
    world.giveItem(raoul, world.createItem('dague', 'raoul'));
    for (let i = 0; i < 2 * 20; i++) world.step(1 / 20);
    expect(josse.observed.raoul?.held).toBe('dague');
    expect(Math.abs(josse.observed.raoul!.pos.x - raoul.pos.x)).toBeLessThan(2);
  });
});
