import { World } from '../src/sim/world';
import { culprit, describe, deathOf, sentenceFor, victimOf, authorOf } from '../src/sim/facts';

describe('le registre des faits', () => {
  it('une mort : l\'auteur est le tueur, la victime le mort (malgré le format interne)', () => {
    const world = new World();
    const e = world.addFact({ actor: 'raoul', verb: 'meurt', target: 'joueur', crime: 'mort', pos: { x: 0, y: 0 } });
    expect(authorOf(e)).toBe('joueur');
    expect(victimOf(e)).toBe('raoul');
    expect(culprit(e)).toBe('joueur');
    expect(deathOf(e)).toBe('raoul');
    expect(sentenceFor(e)).toBe('execution');
  });

  it('on raconte selon qui parle et à qui', () => {
    const world = new World();
    const e = world.addFact({ actor: 'joueur', verb: 'prend', item: 'poule', itemOwner: 'josse', crime: 'vol', pos: { x: 0, y: 0 } });
    expect(describe(world, e)).toBe('L\'étranger a volé une poule à Josse.');
    expect(describe(world, e, { speaker: 'josse' })).toBe('L\'étranger m\'a volé une poule !');
    expect(describe(world, e, { speaker: 'raoul', listener: 'joueur' })).toBe('Tu as volé une poule à Josse.');
    const f = world.addFact({ actor: 'ysengrin', verb: 'prend', item: 'or', itemOwner: 'gervais', crime: 'vol', pos: { x: 0, y: 0 } });
    expect(describe(world, f, { speaker: 'ysengrin' })).toBe('J\'ai volé de l\'or à Gervais.');
  });

  it('un acte légitime n\'accuse personne', () => {
    const world = new World();
    const e = world.addFact({ actor: 'gautier', verb: 'attaque', target: 'joueur', crime: null, pos: { x: 0, y: 0 } });
    expect(culprit(e)).toBeUndefined();
  });
});
