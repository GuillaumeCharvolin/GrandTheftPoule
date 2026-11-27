import { World } from '../src/sim/world';
import { DAY_SECONDS } from '../src/sim/time';
import { COURONNE } from '../src/sim/items';
import { changeOpinion, opinion } from '../src/sim/social';
import type { Character } from '../src/sim/character';

function runUntil(world: World, day: number, hour: number): void {
  const target = (day - 1) * DAY_SECONDS + (hour / 24) * DAY_SECONDS;
  while (world.clock.t < target) world.step(1 / 20);
}

function treasury(world: World): number {
  return [...world.items.values()].find((i) => i.kind === 'coffre' && i.owner === COURONNE)!.gold!;
}

/** Fait comme si `who` avait vu mourir `dead` (en attendant les rumeurs de l'incrément 3b). */
function witnessDeath(world: World, who: Character, dead: Character): void {
  world.kill(dead, undefined, 'meurt');
  const e = world.events.findLast((ev) => ev.verb === 'meurt' && ev.actor === dead.id)!;
  if (!who.memory.some((m) => m.eventId === e.id)) who.memory.push({ eventId: e.id, source: 'vu' });
}

describe('opinions', () => {
  it('partent des liens écrits à la main', () => {
    const world = new World();
    expect(opinion(world.byId('josse')!, 'guillemette')).toBeGreaterThan(50);
    expect(opinion(world.byId('roland')!, 'thibaut')).toBeLessThan(-20);
  });

  it('saturent : à −90, un nouveau −10 ne compte presque plus', () => {
    const world = new World();
    const josse = world.byId('josse')!;
    josse.opinions.raoul = -90;
    changeOpinion(josse, 'raoul', -10);
    expect(josse.opinions.raoul).toBeCloseTo(-91, 5);
    changeOpinion(josse, 'raoul', 20); // dans l'autre sens, l'effet est entier
    expect(josse.opinions.raoul).toBeCloseTo(-71, 5);
  });

  it('voir un vol fait baisser l\'opinion de l\'auteur', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const josse = world.byId('josse')!;
    josse.pos = { x: 13.5, y: 22.5 };
    josse.facing = { x: 1, y: 0 };
    const p = world.player;
    p.pos = { x: 14.5, y: 21.5 };
    p.facing = { x: 0, y: 1 }; // la poule (14,22) juste devant
    const before = opinion(josse, 'joueur');
    world.emit({ actor: 'joueur', verb: 'prend', item: 'poule', itemOwner: 'josse', crime: 'vol', pos: p.pos });
    expect(opinion(josse, 'joueur')).toBeLessThan(before - 30);
  });
});

describe('la collecte de l\'impôt', () => {
  it('le collecteur cherche une escorte, fait sa tournée et remplit le trésor', () => {
    const world = new World({ startDay: 1, startHour: 7.5 });
    const before = treasury(world);
    runUntil(world, 1, 9.5);
    const escorts = world.npcs.filter((c) => c.brain.mission?.kind === 'escorte').map((c) => c.id);
    expect(escorts.length).toBeGreaterThan(0);
    expect(escorts).not.toContain('roland'); // Roland déteste Ermengarde : il refuse
    runUntil(world, 1, 16);
    expect(treasury(world)).toBeGreaterThan(before);
    expect(world.lastTaxDeposit?.day).toBe(1);
    // L'escorte est terminée : les gardes ont repris leur poste.
    expect(world.npcs.filter((c) => c.brain.mission?.kind === 'escorte')).toHaveLength(0);
  });

  it('sans collecteur, personne ne fait la tournée et personne n\'escorte un fantôme', () => {
    const world = new World({ startDay: 1, startHour: 7 });
    const before = treasury(world);
    world.kill(world.byId('ermengarde')!, world.player, 'tombe à l\'eau et se noie');
    runUntil(world, 1, 15);
    expect(treasury(world)).toBe(before);
    expect(world.npcs.some((c) => c.brain.mission?.kind === 'escorte')).toBe(false);
  });

  it('si personne ne veut l\'escorter, il part seul', () => {
    const world = new World({ startDay: 1, startHour: 7.5 });
    for (const g of world.npcs.filter((c) => c.cls === 'garde')) g.opinions.ermengarde = -100;
    runUntil(world, 1, 10);
    const erm = world.byId('ermengarde')!;
    expect(erm.brain.mission?.step).toBe('tournee');
    expect(world.npcs.some((c) => c.brain.mission?.kind === 'escorte')).toBe(false);
  });
});

describe('charges vacantes', () => {
  it('le roi nomme un nouveau collecteur quand il apprend la mort de l\'ancien', () => {
    const world = new World({ startDay: 2, startHour: 9.9 });
    witnessDeath(world, world.byId('aldric')!, world.byId('ermengarde')!);
    runUntil(world, 2, 13);
    // Le roi choisit le courtisan qu'il estime le plus : sa propre fille.
    expect(world.charges.collecteur).toBe('isaure');
  });

  it('tant que le roi ne sait rien, rien ne bouge ; puis la nouvelle finit par lui arriver', () => {
    const world = new World({ startDay: 2, startHour: 9.9 });
    // Ermengarde meurt seule, loin de tout (sur la plage), sans témoin.
    const erm = world.byId('ermengarde')!;
    erm.pos = { x: 3.5, y: 38.5 };
    world.kill(erm, undefined, 'meurt');
    for (const c of world.npcs) c.memory = c.memory.filter((m) => world.eventById(m.eventId)!.actor !== 'ermengarde');
    runUntil(world, 2, 13);
    expect(world.charges.collecteur).toBe('ermengarde');
    // La nuit, son mari Hugo remarque qu'elle n'est pas rentrée ; il le rapporte au roi.
    runUntil(world, 3, 18);
    expect(world.charges.collecteur).not.toBe('ermengarde');
  });

  it('le capitaine remplace un garde mort, en recrutant un paysan s\'il le faut', () => {
    const world = new World({ startDay: 2, startHour: 9.9 });
    witnessDeath(world, world.byId('hugo')!, world.byId('gautier')!);
    runUntil(world, 2, 13);
    const newGuards = world.npcs.filter((c) => c.alive && c.cls === 'garde' && c.attrs.poste === 'porte-jour');
    expect(newGuards.length).toBe(2);
    expect(newGuards.some((g) => g.id !== 'roland')).toBe(true);
  });
});

describe('le messager', () => {
  it('le jour 2, il prend une lettre du roi, part, revient et la lui remet', () => {
    const world = new World({ startDay: 2, startHour: 6.5 });
    const colin = world.byId('colin')!;
    runUntil(world, 2, 12);
    expect(colin.offmap).toBe(true);
    expect(colin.inventory.some((id) => world.items.get(id)!.kind === 'lettre')).toBe(true);
    runUntil(world, 2, 20);
    // Le roi a reçu (et lu) la réponse.
    expect(world.lastMessage).toEqual({ day: 2, returned: true, delivered: true });
    expect([...world.items.values()].some((i) => i.kind === 'lettre')).toBe(false);
    expect(colin.brain.mission).toBeUndefined();
  });

  it('si le messager se noie, la lettre est perdue', () => {
    const world = new World({ startDay: 2, startHour: 6.5 });
    runUntil(world, 2, 8);
    const colin = world.byId('colin')!;
    world.kill(colin, world.player, 'tombe à l\'eau et se noie');
    runUntil(world, 2, 21);
    expect(world.byId('aldric')!.inventory.some((id) => world.items.get(id)!.kind === 'lettre')).toBe(false);
  });
});

describe('habitudes', () => {
  it('les fermiers ne vont pas tous à la taverne le même soir', () => {
    const counts: number[] = [];
    for (let day = 1; day <= 4; day++) {
      const world = new World({ startDay: day, startHour: 20 });
      counts.push(world.npcs.filter((c) => c.cls === 'fermier' && c.brain.activityLabel === 'boit un verre').length);
    }
    expect(new Set(counts).size).toBeGreaterThan(1);
  });
});

describe('demandes au joueur', () => {
  it('un roi qui t\'estime beaucoup peut te proposer une charge, et tu peux accepter', () => {
    const world = new World({ startDay: 2, startHour: 9.9 });
    const king = world.byId('aldric')!;
    king.opinions.joueur = 90;
    world.player.pos = { x: 50.5, y: 18.5 };
    witnessDeath(world, king, world.byId('ermengarde')!);
    for (let i = 0; i < 20 * 120 && !world.playerPrompt; i++) world.step(1 / 20);
    expect(world.playerPrompt?.what).toBe('charge');
    expect(world.playerPrompt?.detail).toBe('collecteur');
    world.playerPrompt!.answer = true;
    for (let i = 0; i < 20 * 5; i++) world.step(1 / 20);
    expect(world.charges.collecteur).toBe('joueur');
  });
});

describe('classes, charges et rangs', () => {
  it('le rang se calcule à partir du métier et des charges', async () => {
    const { realRank } = await import('../src/sim/charges');
    const world = new World();
    expect(realRank(world.byId('aldric')!, world.charges)).toBe('roi');
    expect(realRank(world.byId('isaure')!, world.charges)).toBe('noble');
    expect(realRank(world.byId('baudouin')!, world.charges)).toBe('noble');
    expect(realRank(world.byId('colin')!, world.charges)).toBe('garde');
    expect(realRank(world.byId('josse')!, world.charges)).toBe('paysan');
    expect(realRank(world.player, world.charges)).toBe('etranger');
  });

  it('à la mort du roi, la couronne passe à sa fille, qui garde son métier', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    world.kill(world.byId('aldric')!, undefined, 'meurt');
    // Isaure, à côté du trône, le voit mourir : la cour le sait aussitôt.
    expect(world.charges.roi).toBeNull(); // trône vacant jusqu'au vote des nobles
    runUntil(world, 3, 9.2);
    expect(world.charges.roi).toBe('isaure');
    expect(world.byId('isaure')!.cls).toBe('courtisan');
    for (let i = 0; i < 20 * 20; i++) world.step(1 / 20);
    expect(world.byId('isaure')!.brain.activityLabel).toBe('règne');
  });

  it('sans sa fille, les nobles élisent un autre roi', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    world.kill(world.byId('isaure')!, undefined, 'meurt');
    world.kill(world.byId('aldric')!, undefined, 'meurt');
    // Le roi meurt sur son trône, dans le dos des nobles : à 19 h, la cour le cherche pour le dîner et trouve son corps.
    expect(world.charges.roi).toBe('aldric');
    runUntil(world, 2, 19.2);
    expect(world.charges.roi).toBeNull();
    runUntil(world, 3, 9.2);
    expect(world.charges.roi).not.toBeNull();
    expect(['ermengarde', 'baudouin']).toContain(world.charges.roi);
  });
});

describe('une seule charge par personne', () => {
  it('nommer quelqu\'un à une charge lui retire celle qu\'il avait', () => {
    const world = new World();
    world.appoint('messager', world.byId('hugo')!);
    expect(world.charges.messager).toBe('hugo');
    expect(world.charges.capitaine).toBeNull();
  });
});

describe('redondance des rôles', () => {
  it('si le capitaine est tué devant ses gardes, ils préviennent directement le roi, qui en nomme un autre', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const hugo = world.byId('hugo')!;
    hugo.pos = { x: 50.5, y: 18.5 }; // devant la porte, sous les yeux des gardes
    world.kill(hugo, world.player, 'meurt');
    world.player.pos = { x: 5.5, y: 38.5 };
    runUntil(world, 2, 12.1);
    expect(world.charges.capitaine).not.toBe('hugo');
    expect(world.byId(world.charges.capitaine!)!.cls).toBe('garde');
  });
});
