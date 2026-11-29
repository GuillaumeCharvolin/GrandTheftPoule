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

describe('le procès : des preuves contre des défenseurs', () => {
  /** Un faux meurtre (de Hugo) attribué à `accused`, raconté par `heard` et « vu » par `seen`. */
  function caseAgainst(world: World, accused: string, heard: string[], seen: string[] = []) {
    const lie = world.addFact({ actor: accused, verb: 'attaque', target: 'hugo', crime: 'meurtre', pos: { x: 1, y: 1 }, lie: true });
    for (const id of heard) learn(world, world.byId(id)!, lie, 'entendu', 'joueur');
    for (const id of seen) learn(world, world.byId(id)!, lie, 'vu');
    return lie;
  }

  it('Guillemette : 2 preuves (une rumeur, un témoin) contre 2 défenseurs (son équipe) : innocente', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const lie = caseAgainst(world, 'guillemette', ['gervais', 'aude', 'fulbert'], ['raoul']);
    const v = weighTrial(world, world.byId('guillemette')!, [lie.id], world.byId('aldric')!);
    expect(v.proofs).toBe(2);
    expect(v.defenders.sort()).toEqual(['berthe', 'josse']);
    expect(v.guilty).toBe(false);
  });

  it('un proche qui croit l\'accusation ne la défend pas : 2 preuves contre 1 défenseur, coupable', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const lie = caseAgainst(world, 'guillemette', ['gervais', 'aude', 'fulbert', 'josse'], ['raoul']);
    const v = weighTrial(world, world.byId('guillemette')!, [lie.id], world.byId('aldric')!);
    expect(v.defenders).toEqual(['berthe']);
    expect(v.guilty).toBe(true);
  });

  it('quelqu\'un d\'isolé (Thibaut) : 2 preuves, aucun défenseur, coupable', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const lie = caseAgainst(world, 'thibaut', ['gervais', 'aude', 'fulbert'], ['raoul']);
    const v = weighTrial(world, world.byId('thibaut')!, [lie.id], world.byId('aldric')!);
    expect(v.defenders).toEqual([]);
    expect(v.guilty).toBe(true);
  });

  it('chaque témoin compte : trois témoins l\'emportent sur deux défenseurs', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const lie = caseAgainst(world, 'guillemette', [], ['raoul', 'roland', 'enguerrand']);
    const v = weighTrial(world, world.byId('guillemette')!, [lie.id], world.byId('aldric')!);
    expect(v.proofs).toBe(3);
    expect(v.guilty).toBe(true);
  });

  it('au procès, le mensonge démasqué remonte jusqu\'à toi', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    // Tu racontes à trois personnes que Guillemette a tué Hugo (Hugo est vraiment mort, sans témoin).
    const hugo = world.byId('hugo')!;
    hugo.pos = { x: 3.5, y: 38.5 };
    world.kill(hugo, world.player, 'est poignardé dans le dos');
    for (const c of world.npcs) c.memory = c.memory.filter((m) => world.eventById(m.eventId)!.actor !== 'hugo');
    for (const id of ['gervais', 'aude', 'gautier']) {
      world.byId(id)!.opinions.joueur = 30;
      expect(tellFact(world, world.byId(id)!, 'guillemette', 'meurtre', 'hugo').ok).toBe(true);
    }
    // Un seul type de preuve (la rumeur) : pas d'arrestation.
    expect(world.wanted.guillemette).toBeUndefined();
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
