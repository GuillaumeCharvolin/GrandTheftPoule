import { World } from '../src/sim/world';
import { attack, buy, take } from '../src/sim/actions';
import { DAY_SECONDS } from '../src/sim/time';
import type { Character } from '../src/sim/character';

function runUntil(world: World, day: number, hour: number): void {
  const target = (day - 1) * DAY_SECONDS + (hour / 24) * DAY_SECONDS;
  while (world.clock.t < target) world.step(1 / 20);
}

/** Place le joueur sur une case, en regardant dans une direction. */
function placePlayer(world: World, x: number, y: number, fx: number, fy: number): Character {
  const p = world.player;
  p.pos = { x: x + 0.5, y: y + 0.5 };
  p.facing = { x: fx, y: fy };
  return p;
}

describe('prendre', () => {
  it('vider le coffre du trésor devant un garde est un vol vu par le garde', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    // Le joueur à côté du trésor (51,7), regardant vers lui.
    const p = placePlayer(world, 50, 7, 1, 0);
    // Un garde juste derrière, qui regarde le joueur.
    const hugo = world.byId('hugo')!;
    hugo.pos = { x: 48.5, y: 7.5 };
    hugo.facing = { x: 1, y: 0 };
    const res = take(world, p);
    expect(res.ok).toBe(true);
    expect(p.gold).toBe(40);
    const e = world.events.find((ev) => ev.crime === 'vol')!;
    expect(e.crime).toBe('vol');
    expect(e.witnesses).toContain('hugo');
    expect(hugo.memory.some((m) => m.eventId === e.id)).toBe(true);
  });

  it('personne ne voit un vol derrière un mur', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    for (const c of world.npcs) c.pos = { x: 5.5, y: 38.5 }; // tout le monde sur la plage
    const josse = world.byId('josse')!;
    josse.pos = { x: 14.5, y: 22.5 }; // dehors, à côté de la ferme
    josse.facing = { x: -1, y: 0 };
    const p = placePlayer(world, 11, 21, 1, 0); // dans la ferme, devant le coffre (12,21)
    take(world, p);
    expect(world.events.at(-1)!.witnesses).toEqual([]);
  });

  it('la nuit, on voit moins loin', () => {
    const world = new World({ startDay: 2, startHour: 23 });
    for (const c of world.npcs) c.pos = { x: 5.5, y: 38.5 };
    const gautier = world.byId('gautier')!;
    gautier.brain.mode = 'combat'; // éveillé, pour le test
    gautier.brain.modeUntil = Infinity;
    gautier.brain.targetId = 'personne';
    gautier.pos = { x: 30.5, y: 21.5 };
    gautier.facing = { x: 1, y: 0 };
    const poule = world.createItem('poule', 'josse');
    poule.pos = { x: 36.5, y: 21.5 };
    const p = placePlayer(world, 35, 21, 1, 0); // à 5 cases du garde
    take(world, p);
    expect(world.events.at(-1)!.witnesses).not.toContain('gautier');
  });
});

describe('attaquer', () => {
  it('une dague dans le dos tue d\'un coup', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const raoul = world.byId('raoul')!;
    raoul.pos = { x: 10.5, y: 27.5 };
    raoul.facing = { x: 0, y: 1 }; // regarde vers le sud
    const p = placePlayer(world, 10, 26, 0, 1); // juste derrière lui
    world.giveItem(p, world.createItem('dague', 'joueur'));
    attack(world, p);
    expect(raoul.alive).toBe(false);
    expect(world.events.some((e) => e.crime === 'meurtre' && e.target === 'raoul')).toBe(true);
  });

  it('de face, une dague ne fait que blesser', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const raoul = world.byId('raoul')!;
    raoul.pos = { x: 10.5, y: 27.5 };
    raoul.facing = { x: 0, y: -1 }; // regarde le joueur
    const p = placePlayer(world, 10, 26, 0, 1);
    world.giveItem(p, world.createItem('dague', 'joueur'));
    attack(world, p);
    expect(raoul.alive).toBe(true);
    expect(raoul.hp).toBe(8);
    expect(raoul.brain.mode).toBe('fuite');
  });

  it('bousculer le messager depuis le pont le fait tomber à l\'eau', () => {
    const world = new World({ startDay: 2, startHour: 6 });
    const colin = world.byId('colin')!;
    colin.pos = { x: 58.5, y: 31.5 }; // sur le pont (x 58-59)
    const p = placePlayer(world, 59, 31, -1, 0); // pousse vers l'ouest : eau en x 57
    attack(world, p);
    expect(colin.alive).toBe(false);
  });

  it('un garde qui voit une agression attaque le coupable, l\'assomme et le met au cachot', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const gautier = world.byId('gautier')!; // en poste à la porte du château
    const victim = world.byId('isaure')!;
    victim.pos = { x: 50.5, y: 19.5 };
    const p = placePlayer(world, 50, 18, 0, 1);
    world.giveItem(p, world.createItem('epee', 'joueur'));
    attack(world, p);
    expect(gautier.brain.mode).toBe('combat');
    expect(gautier.brain.targetId).toBe('joueur');
    expect(world.wanted.joueur?.sentence).toBe('cachot');
    // Le joueur ne bouge plus : le garde l'assomme, puis l'embarque.
    for (let i = 0; i < 20 * 40 && p.jailedUntil === undefined; i++) world.step(1 / 20);
    expect(p.alive).toBe(true);
    expect(p.jailedUntil).toBeDefined();
    expect(world.wanted.joueur).toBeUndefined();
  });
});

describe('acheter', () => {
  it('on achète du pain chez Gervais s\'il sert à boire et qu\'on a l\'or', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const p = world.player;
    const gervais = world.byId('gervais')!;
    expect(buy(world, p, gervais, 'pain').ok).toBe(false); // pas d'or
    p.gold = 10;
    expect(buy(world, p, gervais, 'pain').ok).toBe(true);
  });
});

describe('sauvegarde', () => {
  it('on peut revenir au début de la journée', () => {
    const world = new World({ startDay: 2, startHour: 5.9 });
    runUntil(world, 2, 6.1);
    const save = world.dawnSave!;
    world.player.gold = 99;
    world.kill(world.byId('raoul')!, world.player, 'meurt');
    world.restore(save);
    expect(world.player.gold).toBe(0);
    expect(world.byId('raoul')!.alive).toBe(true);
  });
});

describe('sauvegarde complète', () => {
  it('tout l\'état revient à l\'identique (y compris les ensembles et dictionnaires)', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    runUntil(world, 2, 12);
    world.due.add('test:1');
    world.talkCooldowns.set('a|b', 42);
    world.wanted.raoul = { sentence: 'amende', eventId: 1, crimes: [1] };
    const save = world.snapshot();
    const copy = new World({ startDay: 1, startHour: 6 });
    copy.restore(save);
    // (seule différence voulue : chaque PNJ recalcule son chemin vers son activité)
    const strip = (j: string) => j.replace(/"activityKey":"[^"]*"/g, '');
    expect(strip(copy.snapshot())).toBe(strip(save));
    expect(copy.due.has('test:1')).toBe(true);
    expect(copy.talkCooldowns.get('a|b')).toBe(42);
    expect(copy.player.isPlayer).toBe(true);
  });
});
