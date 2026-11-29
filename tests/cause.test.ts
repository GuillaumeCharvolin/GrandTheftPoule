// v0.2 B6 : la justice dit sa cause (pourquoi la garde te recherche, qui l'a raconté).
import { World } from '../src/sim/world';
import { learn } from '../src/sim/memory';
import { judge } from '../src/sim/justice';
import { askJustice } from '../src/sim/talk';

const theft = (w: World) => w.addFact({ actor: 'joueur', verb: 'prend', item: 'poule', itemOwner: 'josse', crime: 'vol', pos: { x: 14.5, y: 22.5 } });

describe('la justice dit sa cause', () => {
  it('vu par un garde : « pour le vol chez Josse (aujourd\'hui) : Thibaut l\'a vu »', () => {
    const w = new World({ startDay: 2, startHour: 10 });
    const g = w.byId('thibaut')!;
    learn(w, g, theft(w), 'vu');
    judge(w, g);
    expect(w.wanted.joueur?.reason).toBe('le vol chez Josse (aujourd\'hui) : Thibaut l\'a vu');
    expect(w.messages.at(-1)!.text).toMatch(/^La garde te recherche pour le vol chez Josse/);
    expect(askJustice(w, g).text).toContain('toi (le vol chez Josse)');
  });

  it('raconté : « Josse l\'a raconté à Thibaut », et on sait de quand ça date', () => {
    const w = new World({ startDay: 2, startHour: 10 });
    const e = theft(w);
    learn(w, w.byId('josse')!, e, 'vu');
    w.clock.t += 600; // le lendemain
    learn(w, w.byId('thibaut')!, e, 'entendu', 'josse');
    // (un vol connu par un seul témoin qui l'a raconté : il y a un témoin, Josse, mais il faut 2 preuves)
    learn(w, w.byId('aude')!, e, 'vu');
    judge(w, w.byId('thibaut')!);
    expect(w.wanted.joueur?.reason).toBe('le vol chez Josse (hier) : Josse l\'a raconté à Thibaut');
  });
});
