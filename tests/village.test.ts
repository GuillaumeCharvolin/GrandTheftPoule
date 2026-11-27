import { World } from '../src/sim/world';
import { PLACES, RONDE, TOURNEE_IMPOT } from '../src/data/places';
import { DAY_SECONDS } from '../src/sim/time';

function runUntil(world: World, day: number, hour: number): void {
  const target = (day - 1) * DAY_SECONDS + (hour / 24) * DAY_SECONDS;
  while (world.clock.t < target) world.step(1 / 20);
}

describe('carte et lieux', () => {
  const world = new World();

  it('tous les emplacements sont sur des cases praticables', () => {
    for (const [id, place] of Object.entries(PLACES)) {
      for (const s of place.spots) {
        expect(world.map.walkable(s.x, s.y), `${id} (${s.x},${s.y})`).toBe(true);
      }
    }
  });

  it('tous les lieux sont accessibles depuis la plage', () => {
    const plage = PLACES.plage.spots[0];
    // (le cachot est une cellule fermée : on y est conduit, on n'y va pas à pied)
    const targets = [...Object.entries(PLACES).filter(([id]) => id !== 'cachot').flatMap(([, p]) => p.spots), ...RONDE, ...TOURNEE_IMPOT];
    for (const s of targets) {
      expect(world.map.findPath(plage, s).length, `(${s.x},${s.y})`).toBeGreaterThan(0);
    }
  });
});

describe('routines', () => {
  it('le matin, les paysans sont au travail', () => {
    const world = new World({ startDay: 2, startHour: 6 });
    runUntil(world, 2, 10);
    const josse = world.byId('josse')!;
    expect(josse.brain.activityLabel).toBe('travaille aux champs');
    expect(world.map.tile(Math.floor(josse.pos.x), Math.floor(josse.pos.y))).toBe('champ');
  });

  it('la nuit, les paysans dorment chez eux', () => {
    const world = new World({ startDay: 1, startHour: 6 });
    runUntil(world, 1, 23.5);
    const raoul = world.byId('raoul')!;
    expect(raoul.brain.activityLabel).toBe('dort');
    expect(raoul.brain.path.length).toBe(0);
    const spot = PLACES.ferme_raoul.spots[0];
    expect(Math.floor(raoul.pos.x)).toBe(spot.x);
    expect(Math.floor(raoul.pos.y)).toBe(spot.y);
  });

  it('le jour 2, le messager quitte la carte puis revient le soir', () => {
    const world = new World({ startDay: 2, startHour: 6 });
    const colin = world.byId('colin')!;
    runUntil(world, 2, 12);
    expect(colin.offmap).toBe(true);
    runUntil(world, 2, 19);
    expect(colin.offmap).toBe(false);
  });

  it('le marchand n\'est là que le jour du marché', () => {
    const world = new World({ startDay: 2, startHour: 12 });
    expect(world.byId('ysengrin')!.offmap).toBe(true);
    runUntil(world, 3, 12);
    const y = world.byId('ysengrin')!;
    expect(y.offmap).toBe(false);
    expect(Math.floor(y.pos.x)).toBe(PLACES.marche.spots[0].x);
  });

  it('une semaine entière tourne sans bloquer personne', () => {
    const world = new World({ startDay: 1, startHour: 6 });
    runUntil(world, 6, 6);
    for (const c of world.npcs) {
      expect(world.map.walkable(Math.floor(c.pos.x), Math.floor(c.pos.y)), c.id).toBe(true);
    }
  });
});
