// Les chemins vers le trône, joués de bout en bout (voir docs/scenarios-victoire.md).
import { World } from '../src/sim/world';
import { DAY_SECONDS } from '../src/sim/time';
import { tellFact } from '../src/sim/talk';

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

  it('N2 le bouc émissaire : la cour attend le procès, Raoul est condamné, le vote sans méfiance t\'élit', () => {
    const w = murderAtFete();
    w.byId('thibaut')!.opinions.joueur = 10;
    for (const id of ['thibaut', 'gervais', 'aude']) expect(tellFact(w, w.byId(id)!, 'raoul', 'meurtre', 'aldric').ok).toBe(true);
    runTo(w, 6, 9.5);
    expect(w.messages.some((m) => m.text.startsWith('La cour reporte le vote'))).toBe(true);
    runTo(w, 7, 9.5);
    expect(w.messages.some((m) => m.text.startsWith('La cour est rassurée'))).toBe(true);
    expect(w.charges.roi).toBe('joueur');
  });
});
