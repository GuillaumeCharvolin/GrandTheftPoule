// Étape C : la semaine du village, sans joueur, tient debout ; les fenêtres d'opportunité sont celles qu'on annonce.
import { World } from '../src/sim/world';
import { DAY_SECONDS } from '../src/sim/time';
import { canSee } from '../src/sim/perception';
import { doorOpen } from '../src/sim/buildings';
import { work, canHelp } from '../src/sim/talk';

const runTo = (w: World, d: number, h: number) => { while (w.clock.t < (d - 1) * DAY_SECONDS + (h / 24) * DAY_SECONDS) w.step(1 / 20); };

describe('une semaine sans joueur', () => {
  it('personne ne meurt, personne n\'est recherché, le trésor reste à flot', { timeout: 30000 }, () => {
    const w = new World({ startDay: 1, startHour: 6 });
    w.player.offmap = true;
    runTo(w, 8, 0);
    expect(w.npcs.filter((n) => !n.alive)).toEqual([]);
    expect(Object.keys(w.wanted)).toEqual([]);
    const tresor = [...w.items.values()].find((i) => i.kind === 'coffre' && i.owner === 'couronne')!;
    expect(tresor.gold).toBeGreaterThanOrEqual(40);
    expect(w.charges.roi).toBe('aldric');
  });
});

describe('le roi seul : seulement le soir de la fête', () => {
  /** Le roi est-il seul (personne ne le voit) et la porte de la salle ouverte ? */
  const aloneAt = (d: number, h: number) => {
    const w = new World({ startDay: d, startHour: h - 0.5 });
    w.player.offmap = true;
    runTo(w, d, h);
    const k = w.byId('aldric')!;
    const b = w.buildingAt(k.pos);
    return w.npcs.every((c) => c === k || !canSee(w.map, c, k.pos, w.clock.hour)) && (!b || doorOpen(b, w.characters, w.clock.hour, w.clock.t));
  };
  it('un soir ordinaire, la famille veille avec lui', () => {
    expect(aloneAt(2, 20.5)).toBe(false);
    expect(aloneAt(4, 20.5)).toBe(false);
  });
  it('le soir de la fête (jour 5), il est seul dans la grande salle', () => {
    expect(aloneAt(5, 20.5)).toBe(true);
  });
});

describe('gagner sa vie honnêtement', () => {
  it('travailler ne ruine pas les paysans, et une journée de travail rapporte de quoi avancer', { timeout: 30000 }, () => {
    const w = new World({ startDay: 1, startHour: 8.5 });
    w.player.offmap = true;
    const before = new Map(w.npcs.map((n) => [n.id, n.gold]));
    let hours = 0;
    for (const n of w.npcs) {
      if (w.clock.hour > 18 || !canHelp(n)) continue;
      const r = work(w, n, 3);
      if (r.ok) { hours += 3; w.skipTo(w.clock.t + 75); }
    }
    expect(hours).toBeGreaterThanOrEqual(9);
    expect(w.player.gold).toBe(hours * 2);
    for (const n of w.npcs) expect(n.gold).toBeGreaterThanOrEqual(Math.min(before.get(n.id)!, 3) - 5); // au pire l'impôt
  });
});
