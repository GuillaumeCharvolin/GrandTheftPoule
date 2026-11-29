import { World } from '../src/sim/world';
import { endingReached } from '../src/sim/endings';

const kill = (w: World, ids: string[], byPlayer = false) => { for (const id of ids) w.kill(w.byId(id)!, byPlayer ? w.player : undefined, 'meurt'); };

describe('les fins du royaume', () => {
  it('au départ, aucune fin', () => {
    expect(endingReached(new World())).toBeUndefined();
  });
  it('cinq morts de ta main : le boucher des Plaines', () => {
    const w = new World();
    kill(w, ['josse', 'raoul', 'aude', 'perrin'], true);
    expect(endingReached(w)).toBeUndefined();
    kill(w, ['fulbert'], true);
    expect(endingReached(w)).toBe('boucher');
  });
  it('plus aucun noble', () => {
    const w = new World();
    kill(w, ['aldric', 'isaure', 'ermengarde', 'baudouin']);
    expect(endingReached(w)).toBe('noblesse');
  });
  it('moins de deux gardes', () => {
    const w = new World();
    kill(w, ['hugo', 'gautier', 'roland', 'thibaut']);
    expect(endingReached(w)).toBe('garde');
  });
  it('trop peu de paysans : la famine', () => {
    const w = new World();
    kill(w, ['josse', 'raoul', 'berthe', 'guillemette', 'arnaud', 'mahaut', 'perrin']);
    expect(endingReached(w)).toBe('bras');
  });
  it('plus d\'artisans : la fièvre', () => {
    const w = new World();
    kill(w, ['mahaut', 'perrin', 'gervais']);
    expect(endingReached(w)).toBe('artisans');
  });
  it('la partie s\'arrête sur la première fin atteinte', () => {
    const w = new World({ startDay: 2, startHour: 10 });
    kill(w, ['mahaut', 'perrin', 'gervais']);
    for (let i = 0; i < 40; i++) w.step(1 / 20);
    expect(w.gameOver?.id).toBe('artisans');
  });
});
