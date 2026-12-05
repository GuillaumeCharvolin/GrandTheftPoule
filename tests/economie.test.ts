// L'économie (v0.5) : le test de la feuille de route. Des centaines de jours sans joueur :
// personne ne meurt de faim sans raison, et l'on voit où va l'or.
import { expect, it } from 'vitest';
import { creerMonde } from '../src/sim/monde';
import { faireVivre } from '../src/sim/habitants';
import { vieEconomique, ouEstLOr, prixDe } from '../src/sim/economie';
import { REGLAGES } from '../src/sim/reglages';

const JOURS = Number((globalThis as unknown as { process?: { env: Record<string, string> } }).process?.env.JOURS ?? 100);

it(`${JOURS} jours sans joueur : personne ne meurt de faim, l'or circule`, () => {
  const m = creerMonde(), D = REGLAGES.dureeJournee, eco = m.economie;
  const total = () => Object.values(ouEstLOr(eco, m.habitants)).reduce((a, b) => a + b, 0) + m.habitants.reduce((a, h) => a + (h.p.role === 'bandit' ? 0 : 0), 0);
  const depart = total();
  const t0 = Date.now();
  for (let jour = 1; jour <= JOURS; jour++) {
    const fin = jour * D + (7 / 24) * D;
    while (m.horloge.t < fin) { m.horloge.t += 1; faireVivre(m.habitants, m.navigation, m.horloge, 1, eco); vieEconomique(eco, m.habitants, m.horloge, 1); }
    if (jour % 10 === 0 || jour === 1) {
      const or = ouEstLOr(eco, m.habitants);
      const faim = m.habitants.filter((h) => !h.eco.mort && h.p.role !== 'bandit');
      const affames = faim.filter((h) => h.eco.faim <= 0).length;
      console.log(`jour ${jour} : ${Object.entries(or).map(([k, v]) => `${k} ${v.toFixed(1)}`).join(' · ')} | affamés ${affames} | pain plaines ${prixDe(eco, 'plaines', 'pain').toFixed(3)} · plat port ${prixDe(eco, 'port', 'plat_poisson').toFixed(3)} · mouton montagnes ${prixDe(eco, 'montagnes', 'mouton').toFixed(3)}`);
    }
  }
  console.log(`(${JOURS} jours en ${((Date.now() - t0) / 1000).toFixed(1)} s)`);
  console.log(eco.journal.slice(0, 20).join('\n'));
  // L'or ne se crée pas (seule la poule pond, un œuf par jour) et ne se perd pas.
  expect(total()).toBeCloseTo(depart + JOURS, 0);
  expect(eco.journal.filter((l) => l.includes('mort de faim'))).toEqual([]);
}, 600_000);
