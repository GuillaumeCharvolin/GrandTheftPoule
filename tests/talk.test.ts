import { World } from '../src/sim/world';
import { DAY_SECONDS } from '../src/sim/time';
import { askOpinion, askRumor, canTalk, offerGold, speakOf, tellFact, work } from '../src/sim/talk';
import { converse, knows } from '../src/sim/memory';
import { opinion } from '../src/sim/social';

function runUntil(world: World, day: number, hour: number): void {
  const target = (day - 1) * DAY_SECONDS + (hour / 24) * DAY_SECONDS;
  while (world.clock.t < target) world.step(1 / 20);
}

describe('demander', () => {
  it('« quoi de neuf ? » : le PNJ raconte son fait le plus intéressant', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const josse = world.byId('josse')!;
    const e = world.addFact({ actor: 'raoul', verb: 'prend', item: 'or', itemOwner: 'gervais', crime: 'vol', pos: { x: 1, y: 1 } });
    josse.memory.push({ eventId: e.id, source: 'vu' });
    expect(askRumor(world, josse).text).toBe('Raoul a volé de l\'or à Gervais.');
    // Déjà raconté : il dit alors ce qui se passe d'habitude ce jour-là.
    expect(askRumor(world, josse).text).toMatch(/Demain, c'est jour de marché/);
  });

  it('« que penses-tu de… ? »', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const josse = world.byId('josse')!;
    expect(askOpinion(world, josse, 'guillemette').text).toMatch(/Je donnerais ma vie/);
    expect(askOpinion(world, josse, 'raoul').text).toMatch(/méfie/);
    expect(askOpinion(world, josse, 'joueur').text).toMatch(/Toi \?/);
  });

  it('quelqu\'un qui te déteste refuse de te parler', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const josse = world.byId('josse')!;
    josse.opinions.joueur = -90;
    expect(canTalk(world, josse).ok).toBe(false);
  });
});

describe('se faire aimer', () => {
  it('offrir de l\'or fait monter l\'opinion, de moins en moins à chaque fois', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const josse = world.byId('josse')!;
    world.player.gold = 30;
    const o0 = opinion(josse, 'joueur');
    offerGold(world, josse, 5);
    const o1 = opinion(josse, 'joueur');
    offerGold(world, josse, 5);
    const o2 = opinion(josse, 'joueur');
    expect(o1 - o0).toBeGreaterThan(o2 - o1);
    expect(o2 - o1).toBeGreaterThan(0);
  });

  it('un cadeau vu par d\'autres fait monter aussi leur opinion', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const p = world.player;
    p.gold = 10;
    const josse = world.byId('josse')!, guillemette = world.byId('guillemette')!;
    p.pos = { x: josse.pos.x, y: josse.pos.y - 1 };
    guillemette.pos = { x: josse.pos.x + 1, y: josse.pos.y };
    guillemette.facing = { x: -1, y: 0 };
    const before = opinion(guillemette, 'joueur');
    offerGold(world, josse, 5);
    expect(opinion(guillemette, 'joueur')).toBeGreaterThan(before);
  });

  it('travailler avec un fermier : il te paie un peu et t\'apprécie davantage', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const josse = world.byId('josse')!;
    const before = opinion(josse, 'joueur');
    expect(work(world, josse).ok).toBe(true);
    expect(world.player.gold).toBe(2);
    expect(opinion(josse, 'joueur')).toBeGreaterThan(before + 5);
    expect(work(world, josse, 2).ok).toBe(true);
    expect(work(world, josse).ok).toBe(false); // trois heures par jour au plus
  });

  it('dire du bien d\'un autre fait monter l\'opinion qu\'on a de lui (une fois par jour)', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const josse = world.byId('josse')!;
    josse.opinions.joueur = 30;
    const before = opinion(josse, 'baudouin');
    speakOf(world, josse, 'baudouin', true);
    expect(opinion(josse, 'baudouin')).toBeGreaterThan(before);
    expect(speakOf(world, josse, 'baudouin', true).ok).toBe(false);
  });

  it('dire du mal de quelqu\'un qu\'il aime le vexe', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const josse = world.byId('josse')!;
    const before = opinion(josse, 'joueur');
    const r = speakOf(world, josse, 'guillemette', false);
    expect(r.ok).toBe(false);
    expect(opinion(josse, 'joueur')).toBeLessThan(before);
    expect(opinion(josse, 'guillemette')).toBeGreaterThan(50);
  });
});

describe('mentir', () => {
  it('un faux vol, même raconté à trois personnes, ne fait qu\'une preuve : pas d\'arrestation sans autre preuve', () => {
    const world = new World({ startDay: 4, startHour: 12 });
    for (const id of ['josse', 'aude', 'gautier']) {
      world.byId(id)!.opinions.joueur = 20;
      expect(tellFact(world, world.byId(id)!, 'raoul', 'vol', 'guillemette').ok).toBe(true);
    }
    expect(world.playerLies).toBe(3);
    expect(world.wanted.raoul).toBeUndefined();
  });

  it('on ne fait pas croire au meurtre de quelqu\'un qu\'il vient de voir vivant', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const josse = world.byId('josse')!;
    josse.observed.gervais = { t: world.clock.t - 10, pos: { x: 0, y: 0 } };
    expect(tellFact(world, josse, 'raoul', 'meurtre', 'gervais').ok).toBe(false);
  });

  it('une fausse mort est crue… jusqu\'à ce qu\'on revoie la « victime » vivante', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    for (const c of world.npcs) c.opinions.joueur = 30; // (on ne croit que ses amis)
    const josse = world.byId('josse')!, gervais = world.byId('gervais')!;
    expect(tellFact(world, josse, 'raoul', 'meurtre', 'gervais').ok).toBe(true);
    const lie = world.events.find((e) => e.lie)!;
    expect(knows(josse, lie.id)).toBe(true);
    const trust = opinion(josse, 'joueur');
    // Gervais passe devant lui, bien vivant.
    gervais.pos = { x: josse.pos.x + 1, y: josse.pos.y };
    josse.facing = { x: 1, y: 0 };
    for (let i = 0; i < 2 * 20; i++) world.step(1 / 20);
    expect(knows(josse, lie.id)).toBe(false);
    expect(opinion(josse, 'joueur')).toBeLessThan(trust);
  });

  it('accuser quelqu\'un en face de lui le met en colère', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const raoul = world.byId('raoul')!;
    const before = opinion(raoul, 'joueur');
    expect(tellFact(world, raoul, 'raoul', 'vol', 'josse').ok).toBe(false);
    expect(opinion(raoul, 'joueur')).toBeLessThan(before);
  });

  it('on ne croit pas quelqu\'un dont on se méfie', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const josse = world.byId('josse')!;
    josse.opinions.joueur = -50;
    expect(tellFact(world, josse, 'raoul', 'vol', 'gervais').ok).toBe(false);
  });

  it('le mensonge cru circule comme une vraie rumeur', () => {
    const world = new World({ startDay: 2, startHour: 20 });
    for (const c of world.npcs) c.opinions.joueur = 30; // (on ne croit que ses amis)
    const gervais = world.byId('gervais')!;
    tellFact(world, gervais, 'raoul', 'vol', 'josse');
    const lie = world.events.find((e) => e.lie)!;
    converse(world, gervais, world.byId('aude')!);
    expect(knows(world.byId('aude')!, lie.id)).toBe(true);
  });
});

describe('se renseigner', () => {
  it('« qui compte pour toi ? » et « avec qui ne t\'entends-tu pas ? »', async () => {
    const { askRelations } = await import('../src/sim/talk');
    const world = new World({ startDay: 2, startHour: 10 });
    const josse = world.byId('josse')!;
    expect(askRelations(world, josse, true).text).toMatch(/Guillemette/);
    expect(askRelations(world, josse, false).text).toMatch(/Raoul/);
  });

  it('« quel est ton rôle ? » explique comment marche le monde', async () => {
    const { explainRole, explainTrial, explainJustice } = await import('../src/sim/talk');
    const world = new World({ startDay: 2, startHour: 10 });
    expect(explainRole(world, world.byId('aldric')!).text).toMatch(/je juge les crimes de sang/);
    expect(explainRole(world, world.byId('gautier')!).text.length).toBeLessThan(200); // le rôle reste court
    expect(explainTrial(world, world.byId('hugo')!).text).toMatch(/deux preuves/);
    expect(explainJustice(world, world.byId('josse')!).text).toMatch(/Tuer, c'est la mort/);
  });

  it('« et quoi d\'autre ? » : une fois les nouvelles épuisées, il le dit', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const josse = world.byId('josse')!;
    askRumor(world, josse);
    expect(askRumor(world, josse).text).toBe('C\'est tout ce que je sais.');
  });
});

describe('relations durables', () => {
  it('une amitié entretenue ne retombe pas à zéro', () => {
    const world = new World({ startDay: 2, startHour: 7.5 });
    const josse = world.byId('josse')!;
    work(world, josse, 3);
    const after = opinion(josse, 'joueur');
    runUntil(world, 4, 7.5); // deux jours plus tard, sans rien faire
    expect(opinion(josse, 'joueur')).toBeGreaterThan(after * 0.5);
  });
});

describe('« que va-t-il arriver à… ? »', () => {
  it('un garde dit si quelqu\'un est recherché, et ce qu\'il risque', async () => {
    const { askFate } = await import('../src/sim/talk');
    const { learn } = await import('../src/sim/memory');
    const world = new World({ startDay: 2, startHour: 10 });
    const hugo = world.byId('hugo')!;
    expect(askFate(world, hugo, 'joueur').text).toMatch(/rien contre toi/);
    const e = world.addFact({ actor: 'joueur', verb: 'attaque', target: 'raoul', crime: 'meurtre', pos: { x: 10, y: 27 } });
    for (const id of ['josse', 'guillemette']) learn(world, world.byId(id)!, e, 'vu');
    learn(world, hugo, e, 'entendu', 'raoul');
    expect(askFate(world, hugo, 'joueur').text).toMatch(/La garde te recherche.*la mort/);
  });

  it('pour un procès à venir, il prédit le verdict', async () => {
    const { askFate } = await import('../src/sim/talk');
    const world = new World({ startDay: 2, startHour: 10 });
    const raoul = world.byId('raoul')!;
    const e = world.addFact({ actor: 'raoul', verb: 'prend', item: 'or', itemOwner: 'gervais', crime: 'vol', pos: { x: 1, y: 1 } });
    raoul.jailedUntil = world.clock.t + 1000;
    world.trials.raoul = { sentence: 'cachot', eventId: e.id, crimes: [e.id], at: world.clock.t };
    expect(askFate(world, world.byId('hugo')!, 'raoul').text).toMatch(/Raoul sera jugé demain à 8 h par/);
  });
});

describe('une rumeur = un seul fait', () => {
  it('le même mensonge raconté à deux personnes est une seule rumeur, crue par deux', async () => {
    const { rumorStatus } = await import('../src/sim/talk');
    const world = new World({ startDay: 2, startHour: 10 });
    for (const c of world.npcs) c.opinions.joueur = 30; // (on ne croit que ses amis)
    expect(tellFact(world, world.byId('josse')!, 'raoul', 'vol', 'gervais').ok).toBe(true);
    expect(tellFact(world, world.byId('aude')!, 'raoul', 'vol', 'gervais').ok).toBe(true);
    expect(world.events.filter((e) => e.lie)).toHaveLength(1);
    const r = rumorStatus(world)!;
    expect(r.text).toBe('Raoul a volé de l\'or à Gervais.');
    expect(r.believers).toBe(2);
  });
});

describe('rumeur de vol : on dit quoi', () => {
  it('« Raoul a volé une poule à Josse » (et pas de l\'or)', async () => {
    const { tellFact, rumorStatus } = await import('../src/sim/talk');
    const world = new World({ startDay: 2, startHour: 10 });
    for (const c of world.npcs) c.opinions.joueur = 30; // (on ne croit que ses amis)
    expect(tellFact(world, world.byId('gervais')!, 'raoul', 'vol', 'josse', 'poule').ok).toBe(true);
    expect(rumorStatus(world)!.text).toMatch(/une poule/);
    // Répéter la même rumeur : c'est le même fait.
    const id = world.lastRumor!.eventId;
    tellFact(world, world.byId('aude')!, 'raoul', 'vol', 'josse', 'poule');
    expect(world.lastRumor!.eventId).toBe(id);
  });
});
