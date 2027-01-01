// La guerre (V2) : deux rois qui se détestent, la déclaration (avec un allié), les raids, les prisonniers, la paix.
import { estGarde } from '../src/sim/capacites';
import { lent } from './lent';
import { expect } from 'vitest';
import { creerMonde, unPas } from '../src/sim/monde';
import { REGLAGES } from '../src/sim/reglages';
import { roiDe } from '../src/sim/guerre';
import { acte } from '../src/sim/relations';
import { personne } from '../src/sim/societe/commun';

const respirer = () => new Promise((r) => setTimeout(r, 0));

lent('la haine mène à la guerre ; les raids partent, se battent, prennent, rentrent', async () => {
  const m = creerMonde(), D = REGLAGES.dureeJournee, soc = m.societe, g = soc.guerre;
  while (m.horloge.t < D * 0.4) unPas(m, 1);
  const P = roiDe(m, 'plaines')!, M = roiDe(m, 'montagnes')!, O = roiDe(m, 'port')!;
  // Les plaines et le port détestent les montagnes, et s'apprécient.
  for (const [x, y, d] of [[P, M, -90], [O, M, -90], [P, O, 40], [O, P, 40]] as const) acte(soc.relations, personne(x), personne(y), d, 'test');
  const gardes = (r: string) => m.habitants.filter((h) => !h.fiche.mort && estGarde(h.p) && h.p.royaume === r).length;
  console.log(`gardes : plaines ${gardes('plaines')}, port ${gardes('port')}, montagnes ${gardes('montagnes')}`);
  for (let jour = 1; jour <= 12; jour++) {
    await respirer();
    while (m.horloge.t < (jour + 0.4) * D) unPas(m, 1);
  }
  console.log(g.journal.join('\n'));
  console.log(JSON.stringify(g.stats));
  expect(g.stats.guerres).toBeGreaterThanOrEqual(2); // les plaines, et le port allié
  expect(g.stats.raids).toBeGreaterThanOrEqual(1);
  expect(g.journal.some((l) => /pille|casse|prend la poule|capturé|prisonnier|fin du raid/.test(l))).toBe(true);
}, 600_000);
