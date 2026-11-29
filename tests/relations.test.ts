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

describe('des mensonges crédibles', () => {
  it('on n\'accuse que d\'un crime connu : le sien, ou ceux qu\'on t\'a racontés', async () => {
    const { knownCrimes, notePanel } = await import('../src/sim/carnet');
    const { attack } = await import('../src/sim/actions');
    const w = new World({ startDay: 5, startHour: 20.3 });
    expect(knownCrimes(w)).toEqual([]);
    // Le joueur tue le roi : il connaît ce crime.
    const k = w.byId('aldric')!, p = w.player;
    p.pos = { x: k.pos.x - k.facing.x * 0.9, y: k.pos.y - k.facing.y * 0.9 }; p.facing = { ...k.facing };
    w.giveItem(p, w.createItem('dague', p.id)); p.held = p.inventory.length - 1;
    attack(w, p, k);
    expect(knownCrimes(w).map((c) => c.label)).toEqual(['La mort du roi Aldric']);
    // Un vol raconté dans un panneau.
    const e = w.addFact({ actor: 'raoul', verb: 'prend', item: 'poule', itemOwner: 'josse', crime: 'vol', pos: { x: 1, y: 1 } });
    const josse = w.byId('josse')!;
    josse.memory.push({ eventId: e.id, source: 'vu', confidence: 1 } as never);
    josse.opinions.joueur = 50;
    notePanel(w, josse, panelFor(w, josse));
    expect(knownCrimes(w).map((c) => c.label)).toContain('Le vol d\'une poule chez Josse');
  });

  it('un inconnu n\'est pas cru ; un ami, si ; un témoin du vrai coupable dément', async () => {
    const { tellFact } = await import('../src/sim/talk');
    const w = new World({ startDay: 2, startHour: 10 });
    const e = w.addFact({ actor: 'raoul', verb: 'prend', item: 'poule', itemOwner: 'josse', crime: 'vol', pos: { x: 1, y: 1 } });
    const aude = w.byId('aude')!;
    aude.opinions.joueur = 0;
    expect(tellFact(w, aude, 'arnaud', 'vol', 'josse', 'poule').text).toMatch(/Qui es-tu pour dire ça/);
    aude.opinions.joueur = 30;
    expect(tellFact(w, aude, 'arnaud', 'vol', 'josse', 'poule').ok).toBe(true);
    // Berthe a vu Raoul voler la poule : elle dément.
    const berthe = w.byId('berthe')!;
    berthe.opinions.joueur = 30;
    berthe.memory.push({ eventId: e.id, source: 'vu', confidence: 1 } as never);
    expect(tellFact(w, berthe, 'arnaud', 'vol', 'josse', 'poule').text).toMatch(/c'est Raoul qui l'a fait/);
  });
});

describe('les démentis circulent', () => {
  it('un témoin dément ; ceux qui le croient plus que toi oublient le mensonge', async () => {
    const { tellFact } = await import('../src/sim/talk');
    const { learn } = await import('../src/sim/memory');
    const w = new World({ startDay: 2, startHour: 10 });
    const theft = w.addFact({ actor: 'raoul', verb: 'prend', item: 'poule', itemOwner: 'josse', crime: 'vol', pos: { x: 1, y: 1 } });
    const aude = w.byId('aude')!, gervais = w.byId('gervais')!, berthe = w.byId('berthe')!;
    for (const c of [aude, gervais, berthe]) c.opinions.joueur = 30;
    // Aude et Gervais croient le mensonge « Arnaud a volé une poule à Josse ».
    expect(tellFact(w, aude, 'arnaud', 'vol', 'josse', 'poule').ok).toBe(true);
    expect(tellFact(w, gervais, 'arnaud', 'vol', 'josse', 'poule').ok).toBe(true);
    const lie = w.events.find((e) => e.lie)!;
    // Berthe a vu Raoul : quand elle entend le mensonge, elle le dément.
    learn(w, berthe, theft, 'vu');
    learn(w, berthe, lie, 'entendu', 'aude');
    const dem = w.events.find((e) => e.verb === 'dement')!;
    expect(dem).toBeDefined();
    expect(berthe.memory.some((m) => m.eventId === lie.id)).toBe(false);
    // Le démenti arrive à Gervais, qui croit plus Berthe que toi : il oublie le mensonge et t'en veut.
    gervais.opinions.berthe = 60;
    const before = gervais.opinions.joueur!;
    learn(w, gervais, dem, 'entendu', 'berthe');
    expect(gervais.memory.some((m) => m.eventId === lie.id)).toBe(false);
    expect(gervais.opinions.joueur!).toBeLessThan(before);
    // Aude te croit plus que Berthe : elle garde le mensonge.
    aude.opinions.joueur = 80; aude.opinions.berthe = 0;
    learn(w, aude, dem, 'entendu', 'berthe');
    expect(aude.memory.some((m) => m.eventId === lie.id)).toBe(true);
  });
});
