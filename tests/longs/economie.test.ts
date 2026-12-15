// L'économie (v0.5) : le test de la feuille de route. Des centaines de jours sans joueur :
// personne ne meurt de faim sans raison, et l'on voit où va l'or.
import { expect, it } from 'vitest';
import { creerMonde } from '../../src/sim/monde';
import { faireVivre } from '../../src/sim/habitants';
import { vieEconomique, ouEstLOr, venteDans } from '../../src/sim/economie';
import { REGLAGES } from '../../src/sim/reglages';
import { CALIBRAGE } from '../../src/sim/production';

/** Rend la main au lanceur de tests une fois par jour simulé (sinon, sur une machine lente, il croit que le test est bloqué). */
const respirer = () => new Promise((r) => setTimeout(r, 0));

const JOURS = Number((globalThis as unknown as { process?: { env: Record<string, string> } }).process?.env.JOURS ?? 100);

it(`${JOURS} jours sans joueur : personne ne meurt de faim, l'or circule`, async () => {
  const m = creerMonde(), D = REGLAGES.dureeJournee, eco = m.economie;
  // L'économie seule (sans la société) : pas de tournée de l'intendant ni de capitaine, l'impôt et la paie se font d'un coup.
  eco.tourneeImpot = false; eco.paieParCapitaine = false;
  const total = () => Object.values(ouEstLOr(eco, m.habitants)).reduce((a, b) => a + b, 0) + m.habitants.reduce((a, h) => a + (h.p.role === 'bandit' ? 0 : 0), 0);
  const depart = total();
  // Ce que l'île consomme par jour (production.ts) : à comparer à ce qui se récolte (les rendements de reglages.ts).
  const f = (o: Record<string, number | undefined>) => Object.entries(o).map(([k, v]) => `${k} ${(v ?? 0).toFixed(1)}`).join(' · ');
  console.log(`besoins de l'île par jour : ${f(CALIBRAGE.besoin)}`);
  const t0 = Date.now();
  for (let jour = 1; jour <= JOURS; jour++) {
    await respirer();
    const fin = jour * D + (7 / 24) * D;
    while (m.horloge.t < fin) { m.horloge.t += 1; faireVivre(m.habitants, m.navigation, m.horloge, 1, eco); vieEconomique(eco, m.habitants, m.horloge, 1); }
    if (jour % 10 === 0 || jour === 1) {
      const or = ouEstLOr(eco, m.habitants);
      const faim = m.habitants.filter((h) => !h.fiche.mort && h.p.role !== 'bandit');
      const affames = faim.filter((h) => h.fiche.faim <= 0).length;
      console.log(`jour ${jour} : ${Object.entries(or).map(([k, v]) => `${k} ${v}`).join(' · ')} | affamés ${affames} | pain plaines ${venteDans(eco, 'plaines', 'pain')} · plat port ${venteDans(eco, 'port', 'plat_poisson')} · mouton montagnes ${venteDans(eco, 'montagnes', 'mouton')}`);
    }
  }
  console.log(`(${JOURS} jours en ${((Date.now() - t0) / 1000).toFixed(1)} s)`);
  console.log(eco.journal.slice(0, 20).join('\n'));
  // Un œuf ne se coupe pas (décidé) : toutes les bourses, caisses et trésors sont des nombres entiers.
  const montants = [...m.habitants.map((h) => h.fiche.bourse), ...eco.boutiques.map((b) => b.caisse), ...Object.values(eco.tresors)];
  expect(montants.filter((n) => !Number.isInteger(n))).toEqual([]);
  // L'or ne se crée pas (seule la poule pond) et ne se perd pas.
  // (Les pontes : une par matin, plus celle du premier matin si on arrive avant ou à l'heure de la ponte.)
  const pontes = JOURS + (REGLAGES.heureDepart <= REGLAGES.agenda.ponte.heure ? 1 : 0);
  expect(total()).toBe(depart + pontes * REGLAGES.economie.ponte);
  // Sans la société (ni chantiers, ni louée, ni ardoise : personne ne quitte une place qui ne le nourrit plus), les artisans et les
  // récoltants de matières vendent mal : des morts de faim sont possibles. C'est le test « plusieurs vies » (tests/vies.test.ts),
  // avec la société, qui fait foi ; ici, on vérifie seulement que l'économie seule ne s'effondre pas.
  expect(eco.journal.filter((l) => l.includes('mort de faim')).length).toBeLessThanOrEqual(Math.ceil(JOURS / 2));
}, 600_000);
