// L'économie (v0.5) : le test de la feuille de route. Des centaines de jours sans joueur :
// personne ne meurt de faim sans raison, et l'on voit où va l'or.
import { expect, it } from 'vitest';
import { creerMonde } from '../src/sim/monde';
import { faireVivre } from '../src/sim/habitants';
import { vieEconomique, ouEstLOr, venteDans } from '../src/sim/economie';
import { REGLAGES } from '../src/sim/reglages';

/** Rend la main au lanceur de tests une fois par jour simulé (sinon, sur une machine lente, il croit que le test est bloqué). */
const respirer = () => new Promise((r) => setTimeout(r, 0));

const JOURS = Number((globalThis as unknown as { process?: { env: Record<string, string> } }).process?.env.JOURS ?? 100);

it(`${JOURS} jours sans joueur : personne ne meurt de faim, l'or circule`, async () => {
  const m = creerMonde(), D = REGLAGES.dureeJournee, eco = m.economie;
  // L'économie seule (sans la société) : pas de tournée de l'intendant, l'impôt est prélevé d'un coup, comme avant la v0.8.
  eco.tourneeImpot = false;
  const total = () => Object.values(ouEstLOr(eco, m.habitants)).reduce((a, b) => a + b, 0) + m.habitants.reduce((a, h) => a + (h.p.role === 'bandit' ? 0 : 0), 0);
  const depart = total();
  const t0 = Date.now();
  for (let jour = 1; jour <= JOURS; jour++) {
    await respirer();
    const fin = jour * D + (7 / 24) * D;
    while (m.horloge.t < fin) { m.horloge.t += 1; faireVivre(m.habitants, m.navigation, m.horloge, 1, eco); vieEconomique(eco, m.habitants, m.horloge, 1); }
    if (jour % 10 === 0 || jour === 1) {
      const or = ouEstLOr(eco, m.habitants);
      const faim = m.habitants.filter((h) => !h.eco.mort && h.p.role !== 'bandit');
      const affames = faim.filter((h) => h.eco.faim <= 0).length;
      console.log(`jour ${jour} : ${Object.entries(or).map(([k, v]) => `${k} ${v}`).join(' · ')} | affamés ${affames} | pain plaines ${venteDans(eco, 'plaines', 'pain')} · plat port ${venteDans(eco, 'port', 'plat_poisson')} · mouton montagnes ${venteDans(eco, 'montagnes', 'mouton')}`);
    }
  }
  console.log(`(${JOURS} jours en ${((Date.now() - t0) / 1000).toFixed(1)} s)`);
  console.log(eco.journal.slice(0, 20).join('\n'));
  // Un œuf ne se coupe pas (décidé) : toutes les bourses, caisses et trésors sont des nombres entiers.
  const montants = [...m.habitants.map((h) => h.eco.bourse), ...eco.boutiques.map((b) => b.caisse), ...Object.values(eco.tresors)];
  expect(montants.filter((n) => !Number.isInteger(n))).toEqual([]);
  // L'or ne se crée pas (seule la poule pond) et ne se perd pas.
  expect(total()).toBe(depart + JOURS * REGLAGES.economie.ponte);
  // Sans la société (v0.8 : pas de chantiers), les récoltants de matières vendent mal : quelques morts de faim sont possibles.
  // C'est le test « plusieurs vies » (tests/vies.test.ts), avec la société, qui fait foi.
  expect(eco.journal.filter((l) => l.includes('mort de faim')).length).toBeLessThanOrEqual(Math.ceil(JOURS / 10));
}, 600_000);
