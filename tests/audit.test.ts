// Audit logique : un test par bug corrigé.
import { World } from '../src/sim/world';
import { declareWanted, applySentence, weighTrial } from '../src/sim/justice';
import { learn } from '../src/sim/memory';
import { candidatesFor } from '../src/sim/succession';
import { kingsMurderSolved, onKingDeath } from '../src/sim/throne';

const fact = (w: World, e: Parameters<World['addFact']>[0]) => w.addFact(e);

describe('le procès suit le crime le plus grave', () => {
  it('un vol vu par un garde ne dispense pas de procès un meurtre connu par des rumeurs', () => {
    const w = new World({ startDay: 2, startHour: 10 });
    const g = w.byId('gautier')!;
    const vol = fact(w, { actor: 'raoul', verb: 'prend', item: 'poule', itemOwner: 'josse', crime: 'vol', pos: g.pos });
    declareWanted(w, 'raoul', 'amende', [vol.id], g, false); // vu par le garde
    const meurtre = fact(w, { actor: 'raoul', verb: 'attaque', target: 'perrin', crime: 'meurtre', pos: g.pos, lie: true });
    declareWanted(w, 'raoul', 'execution', [meurtre.id], g, true); // sur la foi de rumeurs
    expect(w.wanted.raoul.sentence).toBe('execution');
    expect(w.wanted.raoul.trial).toBe(true);
  });

  it('au procès, on juge l\'affaire la plus grave (pas la première de la liste)', () => {
    const w = new World({ startDay: 2, startHour: 10 });
    const coup = fact(w, { actor: 'raoul', verb: 'attaque', target: 'josse', crime: 'agression', pos: { x: 1, y: 1 } });
    const meurtre = fact(w, { actor: 'raoul', verb: 'attaque', target: 'perrin', crime: 'meurtre', pos: { x: 1, y: 1 } });
    // Deux témoins des coups, aucun du meurtre.
    learn(w, w.byId('aude')!, coup, 'vu');
    learn(w, w.byId('gervais')!, coup, 'vu');
    const v = weighTrial(w, w.byId('raoul')!, [coup.id, meurtre.id], w.byId('aldric')!);
    expect(v.dossier!.facts.some((e) => e.id === meurtre.id)).toBe(true);
    expect(v.proofs).toBe(0);
    expect(v.guilty).toBe(false);
  });

  it('cachot : arrêté avant 6 h, libéré le matin même', () => {
    const w = new World({ startDay: 3, startHour: 2 });
    const g = w.byId('gautier')!;
    const coup = fact(w, { actor: 'raoul', verb: 'attaque', target: 'josse', crime: 'agression', pos: g.pos });
    declareWanted(w, 'raoul', 'cachot', [coup.id], g, false);
    applySentence(w, w.byId('raoul')!, g);
    expect(w.byId('raoul')!.jailedUntil).toBe(2 * 600 + (6 / 24) * 600); // jour 3, 6 h
  });
});

describe('la mort du roi', () => {
  it('un vol chez le roi n\'est pas « la mort du roi »', () => {
    const w = new World({ startDay: 2, startHour: 10 });
    const aldric = w.byId('aldric')!;
    w.kill(aldric, w.player, 'est poignardé dans le dos', false, 'dague');
    onKingDeath(w, aldric, true);
    const vol = fact(w, { actor: 'raoul', verb: 'prend', item: 'or', itemOwner: 'aldric', target: 'aldric', crime: 'vol', pos: { x: 1, y: 1 } });
    kingsMurderSolved(w, w.byId('raoul')!, [vol.id]);
    expect(w.voteSuspicion).toBe(true);
  });
});

describe('les promotions', () => {
  it('on ne promeut pas quelqu\'un que la garde recherche', () => {
    const w = new World({ startDay: 2, startHour: 10 });
    const g = w.byId('gautier')!;
    const coup = fact(w, { actor: 'roland', verb: 'attaque', target: 'josse', crime: 'agression', pos: g.pos });
    declareWanted(w, 'roland', 'cachot', [coup.id], g, false);
    expect(candidatesFor(w, 'noble').map((c) => c.id)).not.toContain('roland');
  });
});
