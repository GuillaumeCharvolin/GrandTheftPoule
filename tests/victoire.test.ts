// Les chemins vers le trône, joués de bout en bout (voir docs/scenarios-victoire.md).
import { World } from '../src/sim/world';
import { DAY_SECONDS } from '../src/sim/time';
import { tellFact } from '../src/sim/talk';
import { search } from '../src/sim/evidence';
import { askSponsor } from '../src/sim/throne';

const runTo = (w: World, d: number, h: number) => { while (w.clock.t < (d - 1) * DAY_SECONDS + (h / 24) * DAY_SECONDS) w.step(1 / 20); };

/** Le roi tué seul à la fête ; des nobles qui t'apprécient, sans plus. */
function murderAtFete(): World {
  const w = new World({ startDay: 5, startHour: 20.4 });
  for (const id of ['baudouin', 'ermengarde']) w.byId(id)!.opinions.joueur = 35;
  w.kill(w.byId('aldric')!, w.player, 'est poignardé dans le dos', false, 'dague');
  runTo(w, 5, 23);
  return w;
}

describe('N1 / N2 : le vote des nobles', () => {
  it('N1 sans bouc émissaire : la cour se méfie, Isaure (sang royal) l\'emporte', () => {
    const w = murderAtFete();
    runTo(w, 7, 9.5);
    expect(w.charges.roi).toBe('isaure');
  });

  // N2 (v0.2) : le dossier. Trois personnes racontent que Thibaut a tué le roi (la rumeur : 1 preuve),
  // la dague glissée dans sa poche est trouvée à la fouille (l'objet : 1 preuve) → 2 preuves : arrêté.
  // Thibaut n'a pas de proche qui doute de l'accusation → coupable. Le vote s'ouvre, et ton parrain te présente.
  it('N2 le bouc émissaire : rumeur + objet = 2 preuves, procès gagné, le vote ouvert t\'élit', { timeout: 30000 }, () => {
    const w = murderAtFete();
    w.player.gold = 40;
    expect(askSponsor(w, w.byId('baudouin')!).ok).toBe(true);
    for (const n of w.npcs.filter((c) => c.cls === 'courtisan')) n.opinions.joueur = 80; // il a gagné leur estime (cadeaux, travail)
    for (const id of ['gautier', 'gervais', 'aude']) w.byId(id)!.opinions.joueur = 30; // des amis : ils te croient
    for (const id of ['gautier', 'gervais', 'aude']) expect(tellFact(w, w.byId(id)!, 'thibaut', 'meurtre', 'aldric').ok).toBe(true);
    const thibaut = w.byId('thibaut')!;
    w.giveItem(thibaut, w.createItem('dague', 'joueur')); // glissée dans sa poche (R)
    const guard = w.npcs.find((n) => n.cls === 'garde' && n.alive)!;
    expect(search(w, guard, thibaut).found).toBe(true);
    // Toute la garde le recherche : il est vite arrêté, et jugé le lendemain à 8 h, avant le vote de 9 h.
    runTo(w, 6, 9.5);
    expect(w.messages.some((m) => m.text.startsWith('Procès de Thibaut : coupable, 2 preuves'))).toBe(true);
    expect(w.messages.some((m) => m.text.startsWith('La cour est rassurée'))).toBe(true);
    expect(w.charges.roi).toBe('joueur');
  });
});
