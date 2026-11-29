import { World } from '../src/sim/world';
import { DAY_SECONDS } from '../src/sim/time';
import { askCoup, askTaxStrike, ballot, treasury } from '../src/sim/throne';
import { opinion } from '../src/sim/social';

function runUntil(world: World, day: number, hour: number): void {
  const target = (day - 1) * DAY_SECONDS + (hour / 24) * DAY_SECONDS;
  while (world.clock.t < target) world.step(1 / 20);
}

describe('le trésor', () => {
  it('le jour 4, le capitaine paie les gardes avec l\'or du trésor', () => {
    const world = new World({ startDay: 4, startHour: 12 });
    const before = treasury(world)!.gold!;
    runUntil(world, 4, 21.2);
    expect(treasury(world)!.gold!).toBeLessThan(before);
  });

  it('des gardes non payés en veulent au roi', () => {
    const world = new World({ startDay: 4, startHour: 12 });
    treasury(world)!.gold = 0;
    const g = world.byId('gautier')!;
    const before = opinion(g, 'aldric');
    runUntil(world, 4, 21.2);
    expect(opinion(g, 'aldric')).toBeLessThan(before - 10);
  });
});

describe('chemin 1 : le vote des nobles', () => {
  it('un joueur que les nobles adorent est élu à la mort du roi', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    for (const id of ['isaure', 'ermengarde', 'baudouin']) world.byId(id)!.opinions.joueur = 90;
    world.sponsor = 'baudouin'; // présenté à la cour (30 pièces)
    world.kill(world.byId('aldric')!, undefined, 'meurt');
    runUntil(world, 3, 9.2);
    expect(world.charges.roi).toBe('joueur');
    expect(world.victory).toBeDefined();
  });

  it('sinon, la fille du roi est la favorite', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    expect(ballot(world, world.byId('baudouin')!)!.id).toBe('isaure');
  });
});

describe('chemin 2 : le coup d\'État', () => {
  it('le capitaine refuse si la garde ne te suit pas', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    const r = askCoup(world, world.byId('hugo')!);
    expect(r.ok).toBe(false);
    expect(world.charges.roi).toBe('aldric');
  });

  it('si la garde t\'adore et méprise le roi et les nobles, elle te porte au pouvoir', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    for (const g of world.npcs.filter((c) => c.cls === 'garde')) {
      g.opinions.joueur = 80;
      g.opinions.aldric = -40;
      for (const n of ['isaure', 'ermengarde', 'baudouin']) g.opinions[n] = -20;
    }
    const r = askCoup(world, world.byId('hugo')!);
    expect(r.ok).toBe(true);
    expect(world.charges.roi).toBe('joueur');
    expect(world.byId('aldric')!.jailedUntil).toBeDefined();
  });
});

describe('chemin 3 : le peuple', () => {
  it('un paysan qui t\'aime cesse de payer l\'impôt', () => {
    const world = new World({ startDay: 1, startHour: 7.5 });
    const josse = world.byId('josse')!;
    expect(askTaxStrike(world, josse).ok).toBe(false);
    josse.opinions.joueur = 60;
    expect(askTaxStrike(world, josse).ok).toBe(true);
    const goldBefore = josse.gold;
    runUntil(world, 1, 14);
    expect(josse.gold).toBe(goldBefore);
  });

  it('le peuple ne se soulève que si tu le lui demandes, qu\'il t\'apprécie et qu\'il sait le roi ruiné', async () => {
    const { askUprising } = await import('../src/sim/throne');
    const { learn } = await import('../src/sim/memory');
    const world = new World({ startDay: 2, startHour: 10 });
    const peasants = world.npcs.filter((x) => ['fermier', 'bucheron', 'saunier'].includes(x.cls));
    for (const c of peasants) c.opinions.joueur = 70;
    // Ils t'aiment, mais rien ne dit que le roi est ruiné : non.
    expect(askUprising(world, peasants[0]).text).toMatch(/de quoi payer ses gardes/);
    // La nouvelle du trésor pillé circule…
    const broke = world.addFact({ actor: 'aldric', verb: 'tresor-vole', crime: null, pos: { x: 55, y: 8 } });
    for (const c of peasants) learn(world, c, broke, 'entendu', 'aldric');
    // … personne ne bouge tant que tu ne le demandes pas.
    runUntil(world, 2, 12);
    expect(world.charges.roi).toBe('aldric');
    for (const c of peasants) {
      askUprising(world, c);
      if (world.charges.roi === 'joueur') break;
    }
    expect(world.charges.roi).toBe('joueur');
  });

  it('un paysan qui ne te connaît pas refuse de se soulever', async () => {
    const { askUprising } = await import('../src/sim/throne');
    const world = new World({ startDay: 2, startHour: 10 });
    expect(askUprising(world, world.byId('josse')!).ok).toBe(false);
  });
});

describe('le vol du trésor est un crime grave', () => {
  it('le roi qui l\'apprend juge aussitôt : cachot', async () => {
    const { learn } = await import('../src/sim/memory');
    const world = new World({ startDay: 2, startHour: 10 });
    const e = world.addFact({ actor: 'joueur', verb: 'prend', item: 'or', itemOwner: 'couronne', crime: 'vol', pos: { x: 55, y: 8 } });
    learn(world, world.byId('aldric')!, e, 'vu');
    expect(world.wanted.joueur?.sentence).toBe('cachot');
  });
});

describe('mort royale suspecte et progression lisible', () => {
  it('sans parrainage, pas de candidature ; un roi assassiné sans coupable : le vote reste entre nobles', async () => {
    const { ballot, onKingDeath } = await import('../src/sim/throne');
    const noSponsor = new World({ startDay: 2, startHour: 10 });
    for (const id of ['isaure', 'ermengarde', 'baudouin']) noSponsor.byId(id)!.opinions.joueur = 90;
    expect(ballot(noSponsor, noSponsor.byId('baudouin')!)!.id).not.toBe('joueur');
    const make = (suspicious: boolean) => {
      const world = new World({ startDay: 2, startHour: 10 });
      world.sponsor = 'baudouin';
      for (const id of ['isaure', 'ermengarde', 'baudouin']) world.byId(id)!.opinions.joueur = 90;
      world.byId('aldric')!.alive = false;
      onKingDeath(world, world.byId('aldric')!, suspicious);
      return ballot(world, world.byId('baudouin')!)!.id;
    };
    expect(make(false)).toBe('joueur');
    expect(make(true)).not.toBe('joueur');
  });

  it('les PNJ disent où tu en es', async () => {
    const { askVote, askGuardSupport, askPeople } = await import('../src/sim/throne');
    const world = new World({ startDay: 2, startHour: 10 });
    // Les nobles donnent leur raison : on comprend qu'on peut les faire changer d'avis.
    expect(askVote(world, world.byId('baudouin')!).text).toMatch(/Isaure : elle a le sang royal/);
    expect(askGuardSupport(world, world.byId('hugo')!).text).toMatch(/Trahir le roi/);
    // Les paysans expliquent le mécanisme : l'or du roi paie ses gardes, l'impôt le remplit.
    expect(askPeople(world, world.byId('josse')!).text).toMatch(/payer ses gardes.*impôts/);
    expect(askPeople(world, world.byId('josse')!).text).toMatch(/personne ici n'est prêt/);
  });
});

describe('vote après une mort suspecte', () => {
  it('les nobles le disent quand on leur demande leur vote', async () => {
    const { askVote, onKingDeath } = await import('../src/sim/throne');
    const world = new World({ startDay: 2, startHour: 10 });
    const baudouin = world.byId('baudouin')!;
    baudouin.opinions.joueur = 40;
    world.sponsor = 'baudouin';
    const aldric = world.byId('aldric')!;
    world.kill(aldric, world.player, 'meurt', false, 'dague');
    if (world.voteAt === undefined) onKingDeath(world, aldric, true);
    expect(askVote(world, baudouin).text).toMatch(/ton nom ne sera pas prononcé/);
  });
});

describe('les raisons', () => {
  it('chacun dit pourquoi il préfère quelqu\'un, avec ses mots', async () => {
    const { reasonsToLike } = await import('../src/sim/reasons');
    const world = new World({ startDay: 2, startHour: 10 });
    const josse = world.byId('josse')!;
    expect(reasonsToLike(world, josse, world.byId('guillemette')!)).toContain('c\'est mon épouse');
    expect(reasonsToLike(world, world.byId('aldric')!, world.byId('isaure')!)).toContain('c\'est ma fille');
    world.player.gold = 10;
    const { offerGold } = await import('../src/sim/talk');
    offerGold(world, josse, 5);
    expect(reasonsToLike(world, josse, world.player)).toContain('tu as été généreux avec moi');
  });
});

describe('ce que la cour sait de la mort du roi', () => {
  it('un roi noyé en secret : rien ne bouge jusqu\'à ce que la cour remarque son absence, à 9 h', () => {
    const world = new World({ startDay: 2, startHour: 23 });
    const aldric = world.byId('aldric')!;
    aldric.pos = { x: 40.5, y: 31.5 }; // dans la rivière
    world.kill(aldric, world.player, 'tombe à l\'eau et se noie');
    runUntil(world, 3, 8.9);
    expect(world.charges.roi).toBe('aldric');
    expect(world.voteAt).toBeUndefined();
    runUntil(world, 3, 9.1);
    expect(world.charges.roi).toBeNull();
    expect(world.voteSuspicion).toBe(true);
  });
});

describe('les ordres de la garde', () => {
  it('un avis de recherche passe de garde en garde, il ne se téléporte pas', async () => {
    const { declareWanted } = await import('../src/sim/justice');
    const { knows } = await import('../src/sim/memory');
    const world = new World({ startDay: 2, startHour: 10 });
    const hugo = world.byId('hugo')!;
    hugo.pos = { x: 3.5, y: 26.5 }; // loin de tout le monde
    const e = world.addFact({ actor: 'joueur', verb: 'prend', item: 'or', itemOwner: 'josse', crime: 'vol', pos: hugo.pos });
    declareWanted(world, 'joueur', 'amende', [e.id], hugo);
    const order = world.wanted.joueur!.eventId;
    expect(knows(world.byId('gautier')!, order)).toBe(false);
    // Hugo rejoint la porte du château : Gautier l'apprend en le voyant.
    hugo.pos = { x: 50.5, y: 17.5 };
    world.byId('gautier')!.facing = { x: 1, y: 0 };
    for (let i = 0; i < 2 * 20; i++) world.step(1 / 20);
    expect(knows(world.byId('gautier')!, order)).toBe(true);
  });
});

describe('le parrainage', () => {
  it('30 pièces à un noble : ton nom sera prononcé devant la cour (et il prévient pour l\'assassinat)', async () => {
    const { askSponsor } = await import('../src/sim/throne');
    const world = new World({ startDay: 2, startHour: 10 });
    const b = world.byId('baudouin')!;
    expect(askSponsor(world, b).ok).toBe(false); // pas assez d'or
    world.player.gold = 40;
    const r = askSponsor(world, b);
    expect(r.ok).toBe(true);
    expect(r.text).toMatch(/assassiné/);
    expect(world.player.gold).toBe(10);
    expect(world.sponsor).toBe('baudouin');
  });
});
