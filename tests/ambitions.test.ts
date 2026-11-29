// Étape E : les ambitions (débloquées en discutant, exactes ensuite) et les hauts faits.
import { World } from '../src/sim/world';
import { ambitionLines, checkFeats, featLines, noteText } from '../src/sim/carnet';
import { explainRole, payRound } from '../src/sim/talk';
import { DAY_SECONDS } from '../src/sim/time';

describe('les ambitions', () => {
  it('les chemins vers le trône sont grisés, puis exacts une fois appris', () => {
    const w = new World({ startDay: 2, startHour: 10 });
    let lines = ambitionLines(w);
    expect(lines.filter((l) => l.locked).length).toBe(3);
    // Un noble explique son rôle : le vote se débloque.
    noteText(w, w.byId('baudouin')!, explainRole(w, w.byId('baudouin')!).text);
    for (const n of w.npcs.filter((c) => c.cls === 'courtisan')) n.opinions.joueur = 95;
    lines = ambitionLines(w);
    expect(lines.filter((l) => l.locked).length).toBe(2);
    expect(lines.map((l) => l.text).join('\n')).toMatch(/nobles qui voteraient pour toi : 3 sur 3 — tu serais élu/);
  });
});

describe('les hauts faits', () => {
  it('rien au départ ; une tournée et un vol sans témoin se débloquent', () => {
    const w = new World({ startDay: 2, startHour: 19.5 });
    while (w.clock.t < DAY_SECONDS + (20 / 24) * DAY_SECONDS) w.step(1 / 20);
    expect(featLines(w).every((l) => l.locked)).toBe(true);
    w.player.gold = 30;
    expect(payRound(w, w.byId(w.charges.tavernier!)!).ok).toBe(true);
    w.addFact({ actor: 'joueur', verb: 'prend', item: 'poule', itemOwner: 'josse', crime: 'vol', pos: { x: 1, y: 1 } });
    checkFeats(w);
    const got = featLines(w).filter((l) => !l.locked).map((l) => l.text).join('\n');
    expect(got).toMatch(/Tournée générale/);
    expect(got).toMatch(/Main légère/);
    expect(w.messages.some((m) => /Haut fait : Tournée générale/.test(m.text))).toBe(true);
  });
});
