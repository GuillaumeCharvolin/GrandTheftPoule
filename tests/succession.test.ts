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
