import { World } from '../src/sim/world';
import { attack, buy, put, take } from '../src/sim/actions';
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
    // Le joueur à côté du trésor (55,8), regardant vers lui.
    const p = placePlayer(world, 54, 8, 1, 0);
    // Un garde juste derrière, qui regarde le joueur.
    const hugo = world.byId('hugo')!;
    hugo.pos = { x: 52.5, y: 8.5 };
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

describe('empoisonner le roi', () => {
  it('le jour de fête, le roi dîne seul : il meurt ; le lendemain, les nobles élisent sa fille', () => {
    const world = new World({ startDay: 5, startHour: 17 });
    // Plus de capitaine pour veiller sur le dîner : il est mort loin d'ici, et personne ne le sait encore.
    const hugo = world.byId('hugo')!;
    hugo.pos = { x: 3.5, y: 38.5 };
    world.kill(hugo, undefined, 'meurt');
    for (const c of world.npcs) c.memory = c.memory.filter((m) => world.eventById(m.eventId)!.actor !== 'hugo');
    runUntil(world, 5, 18.2); // le plat est servi à 18 h ; jour de fête : personne pour voir
    const plat = [...world.items.values()].find((i) => i.kind === 'plat')!;
    expect(plat).toBeDefined();
    const p = placePlayer(world, 50, 6, 0, 1); // juste au-dessus de la table (50,7)
    world.giveItem(p, world.createItem('poison', 'joueur'));
    const res = put(world, p);
    expect(res.ok).toBe(true);
    expect(plat.poisoned).toBe(true);
    runUntil(world, 5, 19.5);
    expect(world.byId('aldric')!.alive).toBe(false);
    // Personne ne l'a vu mourir : tant que la cour ne sait rien, le trône n'est pas vacant.
    expect(world.charges.roi).toBe('aldric');
    // Au matin, la cour trouve le corps dans la grande salle (ou remarque l'absence du roi à 9 h) : le vote suit.
    runUntil(world, 6, 9.5);
    expect(world.charges.roi === null || world.charges.roi === 'isaure').toBe(true);
    runUntil(world, 7, 9.2);
    expect(world.charges.roi).toBe('isaure');
  });
});

describe('acheter', () => {
  it('on peut acheter du poison chez l\'herboriste si on a l\'or', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const p = world.player;
    const mahaut = world.byId('mahaut')!;
    expect(buy(world, p, mahaut, 'poison').ok).toBe(false);
    p.gold = 20;
    expect(buy(world, p, mahaut, 'poison').ok).toBe(true);
    expect(p.gold).toBe(5);
    expect(world.items.get(p.inventory[0])!.kind).toBe('poison');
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

describe('empoisonner sous les yeux de quelqu\'un', () => {
  it('le témoin jette le plat : le roi ne le mange pas', () => {
    const world = new World({ startDay: 2, startHour: 17 });
    runUntil(world, 2, 18.5);
    const plat = [...world.items.values()].find((i) => i.kind === 'plat')!;
    const p = placePlayer(world, 50, 6, 0, 1);
    // Isaure dîne juste à côté et regarde la table.
    const isaure = world.byId('isaure')!;
    isaure.pos = { x: 51.5, y: 7.5 };
    isaure.facing = { x: -1, y: 0 };
    world.giveItem(p, world.createItem('poison', 'joueur'));
    put(world, p);
    expect(world.items.has(plat.id)).toBe(false);
    runUntil(world, 2, 19.5);
    expect(world.byId('aldric')!.alive).toBe(true);
  });

  it('le jour de fête, les nobles sont à la taverne : seul le capitaine veille sur le dîner du roi', () => {
    const world = new World({ startDay: 5, startHour: 17 });
    runUntil(world, 5, 18.9);
    const king = world.byId('aldric')!;
    const company = world.npcs.filter((c) => c !== king && Math.hypot(c.pos.x - king.pos.x, c.pos.y - king.pos.y) < 8);
    expect(company.map((c) => c.id)).toEqual(['hugo']);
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
