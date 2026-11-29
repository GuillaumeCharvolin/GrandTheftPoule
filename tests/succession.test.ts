// La chaise musicale (v0.2) : quand une place se libère, on prend quelqu'un un cran en dessous.
import { World } from '../src/sim/world';
import { DAY_SECONDS } from '../src/sim/time';
import { learn } from '../src/sim/memory';
import { nominationScore, bestCandidate } from '../src/sim/succession';

function runUntil(world: World, day: number, hour: number): void {
  const target = (day - 1) * DAY_SECONDS + (hour / 24) * DAY_SECONDS;
  while (world.clock.t < target) world.step(1 / 20);
}

/** `victim` meurt ; `who` l'apprend aussitôt (comme s'il avait vu le corps). */
function deathKnownBy(world: World, victimId: string, whoIds: string[]): void {
  const v = world.byId(victimId)!;
  world.kill(v, undefined, 'meurt');
  const e = world.events.find((x) => x.verb === 'meurt' && x.actor === victimId)!;
  for (const id of whoIds) learn(world, world.byId(id)!, e, 'entendu');
}

describe('la chaise musicale', () => {
  it('un noble meurt : le roi fait noble un garde, puis le capitaine fait entrer un paysan dans la garde', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const guardsBefore = world.npcs.filter((c) => c.cls === 'garde').length;
    deathKnownBy(world, 'baudouin', ['aldric', 'hugo']);
    runUntil(world, 2, 16);
    const nobles = world.npcs.filter((c) => c.alive && c.cls === 'courtisan' && c.id !== 'aldric');
    expect(nobles.length).toBe(3); // Isaure, Ermengarde… et un ancien garde
    expect(world.npcs.filter((c) => c.alive && c.cls === 'garde').length).toBe(guardsBefore);
    expect(world.vacancies).toEqual([]);
  });

  it('le tavernier meurt : le capitaine confie la taverne à un paysan', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    deathKnownBy(world, 'gervais', ['hugo']);
    runUntil(world, 2, 14);
    const t = world.charges.tavernier;
    expect(t).not.toBe('gervais');
    expect(t && world.byId(t)!.alive).toBe(true);
  });

  it('tant que celui qui nomme ne sait rien, la place attend', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    world.kill(world.byId('gervais')!, undefined, 'meurt');
    for (const c of world.npcs) c.memory = [];
    runUntil(world, 2, 11);
    expect(world.charges.tavernier).toBe('gervais');
    expect(world.vacancies.some((v) => v.slot === 'tavernier')).toBe(true);
  });

  it('la formule : son avis, +20 pour l\'enfant de l\'ancien titulaire, +10 pour son conjoint', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const hugo = world.byId('hugo')!;
    const isaure = world.byId('isaure')!;
    expect(nominationScore(hugo, isaure, 'aldric') - nominationScore(hugo, isaure)).toBe(20);
    const ermengarde = world.byId('ermengarde')!;
    const aldric = world.byId('aldric')!;
    expect(nominationScore(aldric, ermengarde, 'hugo') - nominationScore(aldric, ermengarde)).toBe(10);
  });

  it('le roi dit qui il ferait noble, et c\'est bien celui-là', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const predicted = bestCandidate(world, 'noble')!;
    deathKnownBy(world, 'baudouin', ['aldric', 'hugo']);
    runUntil(world, 2, 14);
    expect(predicted.cls).toBe('courtisan');
  });
});

describe('le recensement', () => {
  it('un villageois qui trouve un corps court prévenir le capitaine, qui prévient le roi', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const guillemette = world.byId('guillemette')!;
    const raoul = world.byId('raoul')!;
    // Raoul meurt juste devant Guillemette (aux champs) : elle le voit.
    raoul.pos = { x: guillemette.pos.x + guillemette.facing.x * 2, y: guillemette.pos.y + guillemette.facing.y * 2 };
    world.kill(raoul, undefined, 'meurt');
    const knows = (id: string) => world.byId(id)!.memory.some((m) => {
      const e = world.eventById(m.eventId)!;
      return (e.verb === 'meurt' || e.verb === 'decouvre') && (e.actor === 'raoul' || e.target === 'raoul');
    });
    expect(knows('guillemette')).toBe(true);
    runUntil(world, 2, 16);
    expect(knows('hugo')).toBe(true);
    expect(knows('aldric')).toBe(true);
  });

  it('l\'appel du soir : un garde mort en cachette manque à l\'appel du capitaine, qui le remplace', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const gautier = world.byId('gautier')!;
    gautier.pos = { x: 40.5, y: 31.5 }; // dans la rivière : personne ne trouvera le corps
    world.kill(gautier, world.player, 'tombe à l\'eau et se noie');
    for (const c of world.npcs) c.memory = [];
    runUntil(world, 2, 20.9);
    expect(world.byId('hugo')!.memory.some((m) => world.eventById(m.eventId)!.actor === 'gautier')).toBe(false);
    runUntil(world, 3, 12);
    expect(world.byId('hugo')!.memory.some((m) => world.eventById(m.eventId)!.verb === 'disparait')).toBe(true);
    expect(world.npcs.filter((c) => c.alive && c.cls === 'garde').length).toBe(5); // un paysan a pris sa place
  });

  it('le tavernier remarque le soir qu\'un villageois manque', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const fulbert = world.byId('fulbert')!;
    fulbert.pos = { x: 40.5, y: 31.5 };
    world.kill(fulbert, world.player, 'tombe à l\'eau et se noie');
    for (const c of world.npcs) c.memory = [];
    runUntil(world, 2, 21.2);
    expect(world.byId('gervais')!.memory.some((m) => {
      const e = world.eventById(m.eventId)!;
      return e.verb === 'disparait' && e.actor === 'fulbert';
    })).toBe(true);
  });
});

describe('témoins et favori', () => {
  it('une villageoise qui voit un meurtre (même une noyade) va prévenir le capitaine', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const aude = world.byId('aude')!, roland = world.byId('roland')!;
    // Roland, poussé dans l'eau devant Aude.
    roland.pos = { x: aude.pos.x + aude.facing.x * 2, y: aude.pos.y + aude.facing.y * 2 };
    world.kill(roland, world.player, 'tombe à l\'eau et se noie');
    const death = world.events.find((e) => e.verb === 'meurt' && e.actor === 'roland')!;
    expect(aude.memory.some((m) => m.eventId === death.id && m.source === 'vu')).toBe(true);
    expect(aude.brain.mission?.kind).toBe('rapport');
    runUntil(world, 2, 15);
    expect(world.byId('hugo')!.memory.some((m) => m.eventId === death.id)).toBe(true);
  });

  it('le roi a un favori : Colin, qu\'il ferait noble ou capitaine si personne ne change son avis', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    expect(bestCandidate(world, 'noble')!.id).toBe('colin');
    expect(bestCandidate(world, 'capitaine')!.id).toBe('colin');
  });
});
