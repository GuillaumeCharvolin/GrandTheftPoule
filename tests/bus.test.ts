import { World } from '../src/sim/world';
import { learnSubscribers } from '../src/sim/bus';

describe('les abonnements', () => {
  it('chaque système s\'abonne à « quelqu\'un apprend un fait », dans un ordre fixe', () => {
    new World();
    expect(learnSubscribers()).toEqual(['rapport', 'indice-corrobore', 'succession', 'jugement-grave', 'nomination-urgente']);
  });
});
