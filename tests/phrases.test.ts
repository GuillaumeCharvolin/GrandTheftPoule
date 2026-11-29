// Les phrases des PNJ : français correct (élisions, accords) et bulles jamais coupées au milieu d'un mot.
import { World } from '../src/sim/world';
import { describeFact } from '../src/sim/memory';
import { polish } from '../src/sim/facts';

describe('le français des phrases', () => {
  it('élisions et contractions', () => {
    expect(polish('comme l\'assassin de Aude !')).toBe('comme l\'assassin d\'Aude !');
    expect(polish('dans la poche de Isaure')).toBe('dans la poche d\'Isaure');
    expect(polish('je dis que Ermengarde ment')).toBe('je dis qu\'Ermengarde ment');
    expect(polish('volé de l\'or à le trésor du roi')).toBe('volé de l\'or au trésor du roi');
    expect(polish('de Hugo')).toBe('de Hugo'); // h aspiré : pas d'élision
  });

  it('les faits : poches, accords au féminin, trésor', () => {
    const w = new World({ startDay: 2, startHour: 10 });
    const glisse = w.addFact({ actor: 'joueur', verb: 'glisse', target: 'josse', item: 'dague', crime: 'faux-temoignage', pos: { x: 1, y: 1 } });
    expect(describeFact(w, glisse, 'josse', 'gervais')).toBe('L\'étranger a glissé une dague dans ma poche !');
    expect(describeFact(w, glisse, 'aude', 'josse')).toBe('L\'étranger a glissé une dague dans ta poche !');
    const corps = w.addFact({ actor: 'gervais', verb: 'decouvre', target: 'ermengarde', item: 'dague', crime: null, pos: { x: 1, y: 1 } });
    expect(describeFact(w, corps, 'aude', 'josse')).toBe('On a retrouvé Ermengarde morte, poignardée !');
    const tresor = w.addFact({ actor: 'joueur', verb: 'prend', itemOwner: 'couronne', item: 'or', crime: 'vol', pos: { x: 1, y: 1 } });
    expect(describeFact(w, tresor, 'aude', 'josse')).toBe('L\'étranger a volé de l\'or au trésor du roi.');
    const indice = w.addFact({ actor: 'isaure', verb: 'preuve', target: 'aude', item: 'dague', crime: 'meurtre', pos: { x: 1, y: 1 } });
    expect(describeFact(w, indice, 'gautier', 'josse')).toBe('Isaure avait une dague sur elle… comme l\'assassin d\'Aude !');
  });
});

describe('les bulles', () => {
  it('sur plusieurs lignes, sans ponctuation seule en début de ligne, sans phrase coupée', async () => {
    const { shortBubble } = await import('../src/game/bubble');
    const a = shortBubble('L\'étranger avait une dague sur lui… comme l\'assassin de Guillemette !');
    expect(a.split('\n').every((l) => !/^[!?:;»]/.test(l))).toBe(true);
    expect(a.split('\n').length).toBeLessThanOrEqual(3);
    expect(a).not.toMatch(/…$/);
    // Trop long : on garde la première phrase entière.
    const b = shortBubble('Colin avait une épée sur lui… comme ce qu\'on a volé à Hugo. Mais ça ne prouve rien tant que personne ne l\'accuse.');
    expect(b.replace(/\n/g, ' ')).toBe('Colin avait une épée sur lui… comme ce qu\'on a volé à Hugo.');
  });

  it('le démenti tient dans une bulle et dit le vrai coupable', async () => {
    const { shortBubble } = await import('../src/game/bubble');
    const { deny } = await import('../src/sim/talk');
    const w = new World({ startDay: 2, startHour: 10 });
    const lie = w.addFact({ actor: 'arnaud', verb: 'prend', item: 'poule', itemOwner: 'josse', target: 'josse', crime: 'vol', pos: { x: 1, y: 1 }, lie: true });
    const d = deny(w, w.byId('berthe')!, lie, 'raoul');
    expect(describeFact(w, d, 'berthe', 'josse')).toBe('L\'étranger a menti : le voleur, c\'est Raoul !');
    const told = describeFact(w, d, 'aude', 'josse');
    expect(told).toBe('Berthe dit que l\'étranger a menti : le voleur, c\'est Raoul.');
    expect(shortBubble(told)).not.toMatch(/…/);
    const me = deny(w, w.byId('aude')!, lie, 'joueur');
    expect(describeFact(w, me, 'gervais', 'joueur')).toBe('Aude dit que tu as menti : le voleur, c\'est toi.');
  });
});
