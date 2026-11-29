import { World } from '../src/sim/world';
import { DAY_SECONDS } from '../src/sim/time';
import { attack } from '../src/sim/actions';
import { learn } from '../src/sim/memory';
import { judge } from '../src/sim/justice';
import { isKO, type Character } from '../src/sim/character';

function runUntil(world: World, day: number, hour: number): void {
  const target = (day - 1) * DAY_SECONDS + (hour / 24) * DAY_SECONDS;
  while (world.clock.t < target) world.step(1 / 20);
}

function stepFor(world: World, seconds: number, stop: () => boolean = () => false): void {
  for (let i = 0; i < seconds * 20 && !stop(); i++) world.step(1 / 20);
}

function placePlayer(world: World, x: number, y: number, fx: number, fy: number): Character {
  const p = world.player;
  p.pos = { x: x + 0.5, y: y + 0.5 };
  p.facing = { x: fx, y: fy };
  return p;
}

/** Un vol de poule commis par le joueur (fait sans témoin). */
function theft(world: World) {
  return world.addFact({ actor: 'joueur', verb: 'prend', item: 'poule', itemOwner: 'josse', crime: 'vol', pos: { x: 14.5, y: 22.5 } });
}

describe('assommé à 0 PV', () => {
  it('on tombe assommé, puis on se relève avec 1 PV', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const raoul = world.byId('raoul')!;
    raoul.pos = { x: 10.5, y: 27.5 };
    raoul.facing = { x: 0, y: -1 };
    raoul.hp = 3;
    const p = placePlayer(world, 10, 26, 0, 1);
    world.giveItem(p, world.createItem('epee', 'joueur'));
    attack(world, p);
    expect(raoul.alive).toBe(true);
    expect(isKO(raoul, world.clock.t)).toBe(true);
    stepFor(world, 30);
    expect(isKO(raoul, world.clock.t)).toBe(false);
    expect(raoul.hp).toBe(1);
  });

  it('achever quelqu\'un à terre est un meurtre', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const raoul = world.byId('raoul')!;
    raoul.pos = { x: 10.5, y: 27.5 };
    world.knockOut(raoul);
    const p = placePlayer(world, 10, 26, 0, 1);
    attack(world, p);
    expect(raoul.alive).toBe(false);
    expect(world.events.some((e) => e.crime === 'meurtre' && e.target === 'raoul')).toBe(true);
  });
});

describe('statut légal', () => {
  it('une seule rumeur ne suffit pas ; un témoin et trois personnes qui le racontent : 2 preuves, la garde te recherche', () => {
    const world = new World({ startDay: 4, startHour: 12 });
    const e = theft(world);
    learn(world, world.byId('gautier')!, e, 'entendu', 'raoul');
    expect(world.wanted.joueur).toBeUndefined(); // 0 preuve : une personne qui le raconte
    learn(world, world.byId('josse')!, e, 'vu'); // un témoin (1)
    for (const id of ['aude', 'fulbert']) learn(world, world.byId(id)!, e, 'entendu', 'raoul'); // 3 qui le racontent (1)
    learn(world, world.byId('roland')!, e, 'entendu', 'aude');
    expect(world.wanted.joueur?.sentence).toBe('amende');
  });

  it('un meurtre vu par deux personnes : dès que la garde l\'apprend, recherché pour la mort (avec procès)', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const e = world.addFact({ actor: 'joueur', verb: 'attaque', target: 'raoul', crime: 'meurtre', pos: { x: 10, y: 27 } });
    for (const id of ['josse', 'guillemette']) learn(world, world.byId(id)!, e, 'vu');
    learn(world, world.byId('hugo')!, e, 'entendu', 'josse');
    expect(world.wanted.joueur?.sentence).toBe('execution');
    expect(world.wanted.joueur?.trial).toBe(true);
  });

  it('on n\'est pas jugé deux fois pour le même fait', () => {
    const world = new World({ startDay: 4, startHour: 12 });
    const e = theft(world);
    learn(world, world.byId('gautier')!, e, 'entendu', 'raoul');
    world.judged.push(e.id);
    runUntil(world, 4, 21.2);
    expect(world.wanted.joueur).toBeUndefined();
  });
});

describe('arrestation', () => {
  it('un garde témoin d\'un vol te somme de te rendre ; si tu acceptes, tu paies l\'amende', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const p = placePlayer(world, 50, 18, 0, 1);
    p.gold = 30;
    const poule = world.createItem('poule', 'josse');
    poule.pos = { x: 50.5, y: 19.5 };
    world.byId('gautier')!.facing = { x: 1, y: 0 };
    world.emit({ actor: 'joueur', verb: 'prend', item: 'poule', itemOwner: 'josse', crime: 'vol', pos: p.pos });
    world.giveItem(p, poule);
    expect(world.wanted.joueur?.sentence).toBe('amende');
    stepFor(world, 20, () => !!world.playerPrompt);
    expect(world.playerPrompt?.what).toBe('rendre');
    world.playerPrompt!.answer = true;
    stepFor(world, 3);
    expect(world.wanted.joueur).toBeUndefined();
    expect(p.gold).toBe(20);
    expect(poule.carriedBy).toBe('josse'); // la poule est rendue à Josse
  });

  it('si tu refuses, c\'est le combat, puis le cachot', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const p = placePlayer(world, 50, 18, 0, 1);
    world.byId('gautier')!.facing = { x: 1, y: 0 };
    world.emit({ actor: 'joueur', verb: 'prend', item: 'or', itemOwner: 'josse', crime: 'vol', pos: p.pos });
    stepFor(world, 20, () => !!world.playerPrompt);
    world.playerPrompt!.answer = false;
    stepFor(world, 60, () => p.jailedUntil !== undefined);
    expect(p.alive).toBe(true);
    expect(p.jailedUntil).toBeDefined();
    // Au cachot, le temps file jusqu'au lendemain matin.
    world.skipTo(p.jailedUntil!);
    expect(world.clock.day).toBe(3);
    expect(p.jailedUntil).toBeUndefined();
  });

  it('un meurtrier assommé par la garde est exécuté', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const p = placePlayer(world, 50, 18, 0, 1);
    const e = world.addFact({ actor: 'joueur', verb: 'attaque', target: 'raoul', crime: 'meurtre', pos: p.pos });
    for (const g of ['gautier', 'roland']) learn(world, world.byId(g)!, e, 'vu');
    world.byId('gautier')!.facing = { x: 1, y: 0 };
    judge(world, world.byId('gautier')!, true);
    expect(world.wanted.joueur?.sentence).toBe('execution');
    stepFor(world, 20, () => !!world.playerPrompt);
    world.playerPrompt!.answer = true;
    stepFor(world, 3);
    expect(p.alive).toBe(false);
  });

  it('des gardes qui t\'apprécient ferment les yeux sur un petit vol', () => {
    const world = new World({ startDay: 4, startHour: 12 });
    const gautier = world.byId('gautier')!;
    const e = theft(world);
    for (const id of ['josse', 'guillemette']) learn(world, world.byId(id)!, e, 'vu');
    learn(world, gautier, e, 'entendu', 'josse');
    expect(world.wanted.joueur?.sentence).toBe('amende');
    // Le lendemain matin, tu passes devant la porte… et les gardes t'aiment beaucoup.
    runUntil(world, 5, 9);
    for (const g of world.npcs.filter((c) => c.cls === 'garde')) g.opinions.joueur = 80;
    placePlayer(world, 50, 18, 0, -1);
    stepFor(world, 5);
    expect(world.npcs.filter((c) => c.brain.mode === 'arrestation')).toHaveLength(0);
  });
});
