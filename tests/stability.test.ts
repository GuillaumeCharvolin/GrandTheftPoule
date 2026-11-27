import { World } from '../src/sim/world';
import { DAY_SECONDS } from '../src/sim/time';
import { COURONNE } from '../src/sim/items';

describe('stabilité', () => {
  it('10 jours sans joueur : le village tourne, l\'impôt rentre, personne ne meurt', () => {
    const world = new World({ startDay: 1, startHour: 6 });
    const start = Date.now();
    while (world.clock.t < 10 * DAY_SECONDS) world.step(1 / 20);
    const ms = Date.now() - start;
    expect(world.npcs.every((c) => c.alive)).toBe(true);
    const tresor = [...world.items.values()].find((i) => i.kind === 'coffre' && i.owner === COURONNE)!;
    // Le trésor (60 au départ) : impôt chaque jour 1, paie des gardes jour 4, dépenses de la cour jour 5.
    expect(tresor.gold).toBeGreaterThan(0);
    expect(world.warThreat).toBe(false);
    expect(world.charges.roi).toBe('aldric');
    expect(world.charges.collecteur).toBe('ermengarde');
    expect(world.charges.capitaine).toBe('hugo');
    expect(world.charges.messager).toBe('colin');
    // Pas de fausse alerte : personne n'a « disparu ».
    expect(world.events.filter((e) => e.verb === 'disparait').map((e) => `${e.actor} ${e.detail}`)).toEqual([]);
    for (const c of world.npcs) {
      expect(world.map.walkable(Math.floor(c.pos.x), Math.floor(c.pos.y)), c.id).toBe(true);
      expect(c.memory.length).toBeLessThanOrEqual(60);
    }
    // 10 jours de jeu (100 minutes réelles) doivent se simuler en quelques secondes.
    expect(ms).toBeLessThan(20000);
  }, 60000);
});
