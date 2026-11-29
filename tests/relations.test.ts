// Étape C : moins de grind (écho d'équipe, tournée, information payée, bilan de l'impôt).
import { World } from '../src/sim/world';
import { DAY_SECONDS } from '../src/sim/time';
import { offerGold, payForInfo, payRound, roundBlocked, tavernGuests, work } from '../src/sim/talk';
import { panelFor } from '../src/sim/panel';
import { opinion } from '../src/sim/social';

const runTo = (w: World, d: number, h: number) => { while (w.clock.t < (d - 1) * DAY_SECONDS + (h / 24) * DAY_SECONDS) w.step(1 / 20); };

describe('l\'écho dans l\'équipe', () => {
  it('aider Josse plaît aussi un peu à Guillemette et Berthe (pas à Raoul)', () => {
    const w = new World({ startDay: 2, startHour: 10 });
    for (let i = 0; i < 40; i++) w.step(1 / 20);
    const before = (id: string) => opinion(w.byId(id)!, 'joueur');
    const g0 = before('guillemette'), b0 = before('berthe'), r0 = before('raoul');
    expect(work(w, w.byId('josse')!, 2).ok).toBe(true);
    expect(before('guillemette')).toBeGreaterThan(g0 + 5);
    expect(before('berthe')).toBeGreaterThan(b0 + 5);
    expect(before('raoul')).toBe(r0);
  });

  it('un cadeau aussi', () => {
    const w = new World({ startDay: 2, startHour: 10 });
    w.player.gold = 20;
    const g0 = opinion(w.byId('guillemette')!, 'joueur');
    offerGold(w, w.byId('josse')!, 20);
    expect(opinion(w.byId('guillemette')!, 'joueur')).toBeGreaterThan(g0);
  });
});

describe('la tournée', () => {
  it('le soir à la taverne : tous les présents t\'apprécient un peu plus, une fois par jour', () => {
    const w = new World({ startDay: 2, startHour: 19.5 });
    runTo(w, 2, 20);
    const gervais = w.byId(w.charges.tavernier!)!;
    const guests = tavernGuests(w, gervais);
    expect(guests.length).toBeGreaterThan(1);
    expect(roundBlocked(w, gervais)).toMatch(/il te faut/);
    w.player.gold = 40;
    const before = guests.map((c) => opinion(c, 'joueur'));
    expect(payRound(w, gervais).ok).toBe(true);
    guests.forEach((c, i) => expect(opinion(c, 'joueur')).toBeGreaterThan(before[i]));
    expect(roundBlocked(w, gervais)).toBe('une par jour');
  });
});

describe('l\'information se paie', () => {
  it('un inconnu ne dit presque rien ; payé, il dit tout (sans t\'en aimer plus)', () => {
    const w = new World({ startDay: 4, startHour: 10 });
    const josse = w.byId('josse')!;
    josse.opinions.joueur = 0;
    expect(panelFor(w, josse).thought).toBeUndefined();
    expect(panelFor(w, josse).reserved).toBeDefined();
    w.player.gold = 5;
    expect(payForInfo(w, josse, 'or').ok).toBe(true);
    expect(w.player.gold).toBe(0);
    expect(panelFor(w, josse, true).thought).toBeDefined();
    expect(opinion(josse, 'joueur')).toBe(0);
    expect(payForInfo(w, josse, 'pain').ok).toBe(false); // pas de pain sur soi
  });
});

describe('le bilan de l\'impôt', () => {
  it('au dépôt, le village apprend combien de foyers ont payé', () => {
    const w = new World({ startDay: 1, startHour: 6 });
    runTo(w, 1, 14);
    expect(w.messages.some((m) => /L'impôt est rentré au trésor : \d+ pièces\. \d+ foyers? /.test(m.text))).toBe(true);
  });
});
