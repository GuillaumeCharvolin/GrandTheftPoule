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

describe('la paix avec l\'Est', () => {
  it('si la lettre n\'arrive pas, la menace de guerre fait perdre confiance dans le roi', () => {
    const world = new World({ startDay: 2, startHour: 6.5 });
    runUntil(world, 2, 7.5);
    world.kill(world.byId('colin')!, undefined, 'meurt');
    runUntil(world, 2, 20.2);
    expect(world.warThreat).toBe(true);
    const baudouin = world.byId('baudouin')!;
    const before = opinion(baudouin, 'aldric');
    runUntil(world, 3, 6.2);
    expect(opinion(baudouin, 'aldric')).toBeLessThan(before);
  });

  it('une semaine normale : la lettre arrive, pas de menace', () => {
    const world = new World({ startDay: 2, startHour: 6.5 });
    runUntil(world, 2, 21);
    expect(world.lastMessage?.delivered).toBe(true);
    expect(world.warThreat).toBe(false);
  });
});

describe('chemin 1 : le vote des nobles', () => {
  it('un joueur que les nobles adorent est élu à la mort du roi', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    for (const id of ['isaure', 'ermengarde', 'baudouin']) world.byId(id)!.opinions.joueur = 90;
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

  it('trésor vide et peuple acquis : le peuple te couronne', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    for (const c of world.npcs.filter((x) => ['fermier', 'bucheron', 'saunier'].includes(x.cls))) c.opinions.joueur = 70;
    treasury(world)!.gold = 0;
    runUntil(world, 2, 11.1);
    expect(world.charges.roi).toBe('joueur');
  });

  it('trésor vide, mais le peuple ne te connaît pas : rien ne se passe', () => {
    const world = new World({ startDay: 2, startHour: 10 });
    treasury(world)!.gold = 0;
    runUntil(world, 2, 11.1);
    expect(world.charges.roi).toBe('aldric');
  });
});

describe('mort royale suspecte et progression lisible', () => {
  it('après un empoisonnement, les nobles se méfient des étrangers : une estime moyenne ne suffit plus', async () => {
    const { ballot } = await import('../src/sim/throne');
    const make = (suspicious: boolean) => {
      const world = new World({ startDay: 2, startHour: 10 });
      for (const id of ['isaure', 'ermengarde', 'baudouin']) world.byId(id)!.opinions.joueur = 50;
      world.kill(world.byId('aldric')!, suspicious ? world.byId('raoul') : undefined, 'meurt', false, suspicious ? 'poison' : undefined);
      return ballot(world, world.byId('baudouin')!)!.id;
    };
    expect(make(false)).toBe('joueur');
    expect(make(true)).toBe('isaure');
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
    const aldric = world.byId('aldric')!;
    world.kill(aldric, world.player, 'meurt', false, 'poison');
    if (world.voteAt === undefined) onKingDeath(world, aldric, true);
    expect(askVote(world, baudouin).text).toMatch(/circonstances troubles/);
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
