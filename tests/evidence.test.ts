import { World } from '../src/sim/world';
import { DAY_SECONDS } from '../src/sim/time';
import { put, take } from '../src/sim/actions';
import { knows } from '../src/sim/memory';
import { denounce } from '../src/sim/missions';
import { tellFact } from '../src/sim/talk';
import { opinion } from '../src/sim/social';
import type { Character } from '../src/sim/character';

function runUntil(world: World, day: number, hour: number): void {
  const target = (day - 1) * DAY_SECONDS + (hour / 24) * DAY_SECONDS;
  while (world.clock.t < target) world.step(1 / 20);
}
function stepFor(world: World, seconds: number): void {
  for (let i = 0; i < seconds * 20; i++) world.step(1 / 20);
}
function placePlayer(world: World, x: number, y: number, fx: number, fy: number): Character {
  const p = world.player;
  p.pos = { x: x + 0.5, y: y + 0.5 };
  p.facing = { x: fx, y: fy };
  return p;
}
/** Le joueur essaie de marcher dans une direction pendant `s` secondes. */
function walk(world: World, dx: number, dy: number, s: number): void {
  world.intent.move = { x: dx, y: dy };
  stepFor(world, s);
  world.intent.move = { x: 0, y: 0 };
}

describe('les portes', () => {
  it('on n\'entre pas dans une maison vide (Raoul est aux champs) ; on entre si quelqu\'un est là', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    // Porte de la ferme de Raoul : (16,18), on arrive par le sud.
    placePlayer(world, 16, 19, 0, -1);
    walk(world, 0, -1, 1);
    expect(Math.floor(world.player.pos.y)).toBe(19);
    // Raoul est rentré (éveillé) : la porte s'ouvre.
    const raoul = world.byId('raoul')!;
    raoul.pos = { x: 15.5, y: 16.5 };
    raoul.brain.activityLabel = 'dîne chez lui';
    walk(world, 0, -1, 1);
    expect(Math.floor(world.player.pos.y)).toBeLessThan(18);
  });

  it('on peut toujours sortir', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    placePlayer(world, 16, 17, 0, 1); // dans la ferme vide de Raoul
    walk(world, 0, 1, 1.2);
    expect(Math.floor(world.player.pos.y)).toBeGreaterThan(18);
  });

  it('la nuit, les portes sont fermées', () => {
    const world = new World({ startDay: 2, startHour: 23 });
    placePlayer(world, 16, 19, 0, -1);
    walk(world, 0, -1, 1);
    expect(Math.floor(world.player.pos.y)).toBe(19);
  });
});

describe('le vol réveille les dormeurs', () => {
  it('vider le coffre de Raoul à côté de lui pendant qu\'il dort le réveille : il te voit', () => {
    const world = new World({ startDay: 2, startHour: 23.5 });
    const raoul = world.byId('raoul')!;
    expect(raoul.brain.activityLabel).toBe('dort');
    const p = placePlayer(world, 16, 17, 1, 0); // coffre de Raoul en (17,17)
    take(world, p);
    const theft = world.events.find((e) => e.crime === 'vol')!;
    expect(theft.witnesses).toContain('raoul');
  });
});

describe('les vols se remarquent', () => {
  it('un coffre vidé en son absence : le propriétaire s\'en aperçoit en rentrant', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    for (const c of world.npcs) c.pos = { x: 5.5, y: 38.5 };
    const raoul = world.byId('raoul')!;
    const p = placePlayer(world, 16, 17, 1, 0);
    take(world, p);
    expect(world.events.find((e) => e.crime === 'vol')!.witnesses).toEqual([]);
    // Raoul rentre chez lui et voit son coffre.
    raoul.pos = { x: 16.5, y: 16.5 };
    raoul.facing = { x: 1, y: 0 };
    stepFor(world, 1.2);
    expect(world.events.some((e) => e.verb === 'constate' && e.actor === 'raoul')).toBe(true);
  });

  it('une poule disparue : Josse s\'en aperçoit', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const poule = [...world.items.values()].find((i) => i.kind === 'poule')!;
    world.removeItem(poule.id);
    const josse = world.byId('josse')!;
    josse.pos = { x: poule.pos!.x + 2, y: poule.pos!.y };
    josse.facing = { x: -1, y: 0 };
    josse.brain.heldUntil = world.clock.t + 10; // il s'arrête et regarde
    josse.brain.heldBy = undefined;
    stepFor(world, 1.2);
    expect(world.events.some((e) => e.verb === 'constate' && e.actor === 'josse' && e.item === 'poule')).toBe(true);
  });
});

describe('glisser un objet et les indices', () => {
  it('par derrière, l\'objet passe dans sa poche ; de face, impossible', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const raoul = world.byId('raoul')!;
    raoul.pos = { x: 10.5, y: 27.5 };
    raoul.facing = { x: 0, y: -1 }; // regarde le joueur
    const p = placePlayer(world, 10, 26, 0, 1);
    world.giveItem(p, world.createItem('dague', 'joueur'));
    expect(put(world, p).ok).toBe(false);
    raoul.facing = { x: 0, y: 1 };
    expect(put(world, p).ok).toBe(true);
    expect(world.items.get(raoul.inventory[0])!.kind).toBe('dague');
  });

  it('une dague glissée sur Raoul après un meurtre à la dague : un garde qui le voit tient un indice, et Raoul passe en procès', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    // Un meurtre à la dague, dont personne ne connaît le coupable.
    const victim = world.byId('enguerrand')!;
    world.kill(victim, world.player, 'est poignardé dans le dos', false, 'dague');
    const gautier = world.byId('gautier')!;
    const death = world.events.find((e) => e.verb === 'meurt' && e.actor === 'enguerrand')!;
    gautier.memory = [{ eventId: world.addFact({ actor: 'gautier', verb: 'decouvre', target: 'enguerrand', crime: null, pos: victim.pos, item: death.item }).id, source: 'vu' }];
    // Raoul passe devant Gautier avec une dague en main.
    const raoul = world.byId('raoul')!;
    world.giveItem(raoul, world.createItem('dague', 'joueur'));
    raoul.pos = { x: 50.5, y: 19.5 };
    raoul.brain.heldUntil = world.clock.t + 10;
    stepFor(world, 1.5);
    const proof = world.events.find((e) => e.verb === 'preuve' && e.actor === 'raoul');
    expect(proof).toBeDefined();
    expect(knows(gautier, proof!.id)).toBe(true);
    // Un indice seul ne fait arrêter personne.
    stepFor(world, 30);
    expect(world.wanted.raoul).toBeUndefined();
    // Mais si quelqu'un accuse Raoul (« Dire que… »), l'indice corrobore : procès (pas d'exécution sur-le-champ).
    expect(tellFact(world, gautier, 'raoul', 'meurtre', 'enguerrand').ok).toBe(true);
    expect(world.wanted.raoul?.trial ?? !!world.trials.raoul).toBe(true);
    expect(raoul.alive).toBe(true);
  });

  it('le soir, chacun vide ses poches : l\'objet glissé disparaît', () => {
    const world = new World({ startDay: 2, startHour: 21.5 });
    const raoul = world.byId('raoul')!;
    world.giveItem(raoul, world.createItem('dague', 'joueur'));
    runUntil(world, 2, 22.1);
    expect(raoul.inventory).toEqual([]);
    expect(world.byId('gautier')!.inventory.length).toBe(1); // il garde son épée
  });
});

describe('dénoncer', () => {
  it('un garde va fouiller la personne dénoncée ; s\'il ne trouve rien, il te fait moins confiance', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const gautier = world.byId('gautier')!;
    gautier.opinions.joueur = 20;
    const raoul = world.byId('raoul')!;
    expect(denounce(world, gautier, raoul, world.player).ok).toBe(true);
    stepFor(world, 60);
    expect(gautier.brain.mission).toBeUndefined();
    expect(opinion(gautier, 'joueur')).toBeLessThan(10);
  });
});

describe('retours de test : glisser et dénoncer', () => {
  it('la cible d\'un objet glissé par derrière ne s\'aperçoit de rien : personne ne le sait', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    for (const c of world.npcs) c.pos = { x: 5.5, y: 38.5 };
    const eng = world.byId('enguerrand')!;
    eng.pos = { x: 10.5, y: 27.5 };
    eng.facing = { x: 0, y: 1 };
    const p = placePlayer(world, 10, 26, 0, 1);
    world.giveItem(p, world.createItem('poule', 'josse'));
    put(world, p);
    const slip = world.events.find((e) => e.verb === 'glisse')!;
    expect(slip.witnesses).toEqual([]);
  });

  it('voler une poule, la glisser sur Enguerrand, le dénoncer : le garde la trouve', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    for (const c of world.npcs) if (c.id !== 'gautier') c.pos = { x: 5.5, y: 38.5 };
    const p = world.player;
    // Le vol (sans témoin).
    const poule = [...world.items.values()].find((i) => i.kind === 'poule')!;
    p.pos = { x: poule.pos!.x - 0.5, y: poule.pos!.y };
    p.facing = { x: 1, y: 0 };
    world.byId('gautier')!.pos = { x: 50.5, y: 16.5 };
    take(world, p);
    expect(poule.carriedBy).toBe('joueur');
    // Glissée dans la poche d'Enguerrand, par derrière.
    const eng = world.byId('enguerrand')!;
    eng.pos = { x: 48.5, y: 20.5 };
    eng.facing = { x: 0, y: 1 };
    eng.brain.heldUntil = world.clock.t + 30;
    placePlayer(world, 48, 19, 0, 1);
    world.byId('gautier')!.facing = { x: 0, y: -1 }; // il ne regarde pas
    expect(put(world, p).ok).toBe(true);
    // Dénoncé à Gautier.
    const gautier = world.byId('gautier')!;
    gautier.opinions.joueur = 20;
    expect(denounce(world, gautier, eng, p).ok).toBe(true);
    for (let i = 0; i < 20 * 60 && gautier.brain.mission; i++) world.step(1 / 20);
    expect(world.events.some((e) => e.verb === 'preuve' && e.actor === 'enguerrand')).toBe(true);
    expect(opinion(gautier, 'joueur')).toBeGreaterThanOrEqual(10);
  });

  it('après avoir payé une amende, on n\'est pas arrêté une deuxième fois pour le même vol', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const p = placePlayer(world, 50, 18, 0, 1);
    p.gold = 30;
    world.byId('gautier')!.facing = { x: 1, y: 0 };
    world.emit({ actor: 'joueur', verb: 'prend', item: 'or', itemOwner: 'josse', crime: 'vol', pos: p.pos });
    for (let i = 0; i < 20 * 30 && !world.playerPrompt; i++) world.step(1 / 20);
    world.playerPrompt!.answer = true;
    stepFor(world, 2);
    expect(world.wanted.joueur).toBeUndefined();
    // Le soir, la réunion des gardes : le même vol n'est pas rejugé.
    runUntil(world, 4, 21.5);
    expect(world.wanted.joueur).toBeUndefined();
  });
});
