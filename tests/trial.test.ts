import { World } from '../src/sim/world';
import { DAY_SECONDS } from '../src/sim/time';
import { learn, knowsDeath } from '../src/sim/memory';
import { tellFact, offerGold } from '../src/sim/talk';
import { weighTrial } from '../src/sim/justice';
import { opinion } from '../src/sim/social';

function runUntil(world: World, day: number, hour: number): void {
  const target = (day - 1) * DAY_SECONDS + (hour / 24) * DAY_SECONDS;
  while (world.clock.t < target) world.step(1 / 20);
}

/** Le joueur tue Hugo sans témoin, puis accuse quelqu'un devant un garde. */
function frame(world: World, accusedId: string) {
  const hugo = world.byId('hugo')!;
  hugo.pos = { x: 3.5, y: 38.5 };
  world.kill(hugo, world.player, 'est poignardé dans le dos');
  for (const c of world.npcs) c.memory = c.memory.filter((m) => world.eventById(m.eventId)!.actor !== 'hugo');
  const gautier = world.byId('gautier')!;
  gautier.opinions.joueur = 30;
  return tellFact(world, gautier, accusedId, 'meurtre', 'hugo');
}

describe('le procès', () => {
  it('ton scénario : Guillemette, accusée par une rumeur, est arrêtée puis jugée… et acquittée grâce à son mari', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    expect(frame(world, 'guillemette').ok).toBe(true);
    runUntil(world, 2, 13);
    const g = world.byId('guillemette')!;
    // Arrêtée (pas exécutée sur-le-champ), elle attend son procès au cachot.
    expect(world.trials.guillemette ?? world.wanted.guillemette).toBeDefined();
    runUntil(world, 3, 8.2);
    expect(g.alive).toBe(true);
    expect(world.events.some((e) => e.verb === 'acquitte' && e.actor === 'guillemette')).toBe(true);
    // Le mensonge est démasqué, et remonte jusqu'à toi.
    expect(opinion(g, 'joueur')).toBeLessThan(-30);
    expect(world.events.some((e) => e.crime === 'faux-temoignage' && e.actor === 'joueur')).toBe(true);
  });

  it('quelqu\'un sans proches, accusé par tout le village, est condamné', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    // Thibaut est isolé : pas d'équipe, un rival (Roland), une simple passerelle avec le capitaine.
    const lie = world.addFact({ actor: 'thibaut', verb: 'attaque', target: 'josse', crime: 'agression', pos: { x: 1, y: 1 }, lie: true });
    for (const id of ['gervais', 'aude', 'fulbert', 'arnaud', 'mahaut', 'perrin']) learn(world, world.byId(id)!, lie, 'entendu', 'joueur');
    const v = weighTrial(world, world.byId('thibaut')!, [lie.id], world.byId('aldric')!, 'cachot');
    expect(v.allies).toEqual([]);
    expect(v.guilty).toBe(true);
  });

  it('un témoin oculaire pèse plus lourd que des rumeurs', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const e = world.addFact({ actor: 'raoul', verb: 'attaque', target: 'josse', crime: 'agression', pos: { x: 1, y: 1 } });
    learn(world, world.byId('gervais')!, e, 'vu');
    learn(world, world.byId('aude')!, e, 'vu');
    const v = weighTrial(world, world.byId('raoul')!, [e.id], world.byId('hugo')!, 'cachot');
    expect(v.accusation).toBe(60);
    expect(v.guilty).toBe(true);
  });
});

describe('les morts', () => {
  it('une exécution est publique : son corps n\'effraie personne', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const raoul = world.byId('raoul')!;
    raoul.pos = { x: 50.5, y: 19.5 };
    const e = world.addFact({ actor: 'raoul', verb: 'attaque', target: 'josse', crime: 'meurtre', pos: raoul.pos });
    learn(world, world.byId('gautier')!, e, 'vu'); // un garde l'a vu : flagrant délit
    for (let i = 0; i < 20 * 60 && raoul.alive; i++) world.step(1 / 20);
    expect(raoul.alive).toBe(false);
    expect(raoul.executed).toBe(true);
    runUntil(world, 2, 13);
    expect(world.events.some((x) => x.verb === 'decouvre' && x.target === 'raoul')).toBe(false);
  });

  it('les morts connus sont enterrés à l\'aube', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const raoul = world.byId('raoul')!;
    world.kill(raoul, undefined, 'meurt');
    runUntil(world, 3, 6.2);
    expect(world.npcs.some((c) => knowsDeath(world, c, 'raoul'))).toBe(true);
    expect(raoul.buried).toBe(true);
    expect(raoul.offmap).toBe(true);
  });
});

describe('l\'or', () => {
  it('un cadeau d\'un voleur connu compte beaucoup moins, et pas plus de deux cadeaux par jour', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const josse = world.byId('josse')!, gervais = world.byId('gervais')!;
    world.player.gold = 100;
    const theft = world.addFact({ actor: 'joueur', verb: 'prend', item: 'or', itemOwner: 'baudouin', crime: 'vol', pos: { x: 1, y: 1 } });
    learn(world, gervais, theft, 'vu');
    const g0 = opinion(gervais, 'joueur');
    offerGold(world, gervais, 20);
    const j0 = opinion(josse, 'joueur');
    offerGold(world, josse, 20);
    expect(opinion(gervais, 'joueur') - g0).toBeLessThan((opinion(josse, 'joueur') - j0) / 2);
    offerGold(world, josse, 5);
    expect(offerGold(world, josse, 5).ok).toBe(false);
  });
});
