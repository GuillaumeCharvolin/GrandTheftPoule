// Les dialogues de rue : en croisant quelqu'un, il lance parfois une courte phrase.
import { World } from '../src/sim/world';
import { barkFor, streetTalk } from '../src/sim/barks';

describe('les dialogues de rue', () => {
  it('quelqu\'un qui te déteste te lance une pique ; un ami te salue', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const josse = world.byId('josse')!;
    josse.opinions.joueur = -60;
    expect(barkFor(world, josse)).toMatch(/toi|œil|chemin|approche/i);
    josse.opinions.joueur = 60;
    expect(barkFor(world, josse)).toMatch(/ami|Content|bonjour/);
  });

  it('un ami qui sait que la garde te recherche te prévient', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const josse = world.byId('josse')!;
    josse.opinions.joueur = 60;
    const e = world.addFact({ actor: 'joueur', verb: 'recherche', crime: null, pos: { x: 1, y: 1 }, detail: 'amende' });
    world.wanted.joueur = { sentence: 'amende', eventId: e.id, crimes: [], trial: false };
    josse.memory.push({ eventId: e.id, source: 'entendu' });
    expect(barkFor(world, josse)).toMatch(/garde te cherche/);
  });

  it('en passant près de quelqu\'un, il parle… mais pas sans arrêt', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const josse = world.byId('josse')!;
    josse.opinions.joueur = 60;
    world.player.pos = { x: josse.pos.x + 1, y: josse.pos.y };
    streetTalk(world);
    expect(josse.brain.say?.text).toBeDefined();
    const first = josse.brain.say!.text;
    josse.brain.say = undefined;
    streetTalk(world);
    expect(josse.brain.say).toBeUndefined(); // il vient de parler : il attend
    expect(first.length).toBeLessThan(60);
  });
});
