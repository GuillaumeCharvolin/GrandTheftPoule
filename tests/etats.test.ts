// Les faits qui disent l'état du royaume : on ne connaît le trésor ou le soutien que par eux.
import { World } from '../src/sim/world';
import { DAY_SECONDS } from '../src/sim/time';
import { treasury, declareSupport } from '../src/sim/throne';
import { collectTax } from '../src/sim/talk';

const step = (w: World, s: number) => { for (let i = 0; i < s * 20; i++) w.step(1 / 20); };
const knowsVerb = (w: World, id: string, verb: string) =>
  w.byId(id)!.memory.some((m) => w.eventById(m.eventId)?.verb === verb);

describe('les faits « états »', () => {
  it('le roi voit le trésor pillé depuis son trône : « Le trésor du roi a été pillé ! » circulera', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    step(world, 2);
    treasury(world)!.gold = 5;
    step(world, 2);
    expect(knowsVerb(world, 'aldric', 'tresor-vole')).toBe(true);
  });

  it('une dépense légitime (la fête) n\'est pas prise pour un vol', () => {
    const world = new World({ startDay: 5, startHour: 17.5 });
    step(world, 2);
    const run = (h: number) => { while (world.clock.t < 4 * DAY_SECONDS + (h / 24) * DAY_SECONDS) world.step(1 / 20); };
    run(18.5);
    expect(world.events.some((e) => e.verb === 'tresor-vole')).toBe(false);
  });

  it('trésor vide au jour 4 : les gardes ne sont pas payés, et ils le savent', () => {
    const world = new World({ startDay: 4, startHour: 19.5 });
    treasury(world)!.gold = 0;
    while (world.clock.t < 3 * DAY_SECONDS + (21.2 / 24) * DAY_SECONDS) world.step(1 / 20);
    expect(knowsVerb(world, 'gautier', 'non-paye')).toBe(true);
  });

  it('un paysan en grève qui refuse l\'impôt : le fait se sait', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const josse = world.byId('josse')!;
    josse.onStrike = true;
    collectTax(world, josse);
    expect(knowsVerb(world, 'josse', 'refuse-impot') || world.events.some((e) => e.verb === 'refuse-impot')).toBe(true);
  });

  it('un paysan qui te suivrait le dit ; s\'il change d\'avis, il cesse de le dire', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const josse = world.byId('josse')!;
    josse.opinions.joueur = 60;
    declareSupport(world);
    expect(knowsVerb(world, 'josse', 'soutient')).toBe(true);
    josse.opinions.joueur = 0;
    declareSupport(world);
    expect(knowsVerb(world, 'josse', 'soutient')).toBe(false);
  });
});
