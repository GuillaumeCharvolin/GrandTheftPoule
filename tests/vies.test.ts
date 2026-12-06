// La société (v0.6) : le test de la feuille de route, « plusieurs vies de PNJ : la population tient ».
// Une vie dure 40 ans, soit 400 jours ; VIES_JOURS=1000 npx vitest run tests/vies.test.ts pour deux vies et demie.
import { expect, it } from 'vitest';
import { creerMonde, unPas } from '../src/sim/monde';
import { ouEstLOr } from '../src/sim/economie';
import { population } from '../src/sim/societe';
import { REGLAGES } from '../src/sim/reglages';

/** Rend la main au lanceur de tests une fois par jour simulé (sinon, sur une machine lente, il croit que le test est bloqué). */
const respirer = () => new Promise((r) => setTimeout(r, 0));

const JOURS = Number((globalThis as unknown as { process?: { env: Record<string, string> } }).process?.env.VIES_JOURS ?? 120);

it(`${JOURS} jours : la population tient, l'or ne se perd pas`, async () => {
  // Pour chercher ce qui déstabilise : SANS=chantiers,outils,… coupe des nouveautés de la v0.8.
  const sans = ((globalThis as unknown as { process?: { env: Record<string, string> } }).process?.env.SANS ?? '').split(',').filter(Boolean);
  for (const k of sans) (REGLAGES.v08 as Record<string, boolean>)[k] = false;
  const m = creerMonde(), D = REGLAGES.dureeJournee, eco = m.economie, soc = m.societe;
  const or = () => Object.values(ouEstLOr(eco, m.habitants)).reduce((a, b) => a + b, 0);
  const depart = or();
  const gens = () => m.habitants.filter((h) => !h.eco.mort && h.p.role !== 'bandit').length;
  const avant = gens();
  let min = avant, max = avant;
  for (let jour = 1; jour <= JOURS; jour++) {
    await respirer();
    const fin = jour * D + (7 / 24) * D;
    while (m.horloge.t < fin) unPas(m, 1);
    const n = gens(); min = Math.min(min, n); max = Math.max(max, n);
    const PAS = Number((globalThis as unknown as { process?: { env: Record<string, string> } }).process?.env.PAS ?? 25), DES = Number((globalThis as unknown as { process?: { env: Record<string, string> } }).process?.env.DES ?? 0);
    if (jour % PAS === 0 || jour === 1 || (DES && jour >= DES && jour % 5 === 0)) {
      const pop = population(soc, m.habitants, m.horloge);
      const roles = (r: string) => ['fermier', 'meunier', 'pêcheur', 'herboriste', 'berger', 'tisserand'].map((x) => `${x} ${m.habitants.filter((h) => !h.eco.mort && h.p.royaume === r && h.p.role === x).length}`).join(' ');
      const nourriture = (r: string) => eco.boutiques.filter((b) => b.royaume === r).reduce((a, b) => a + (b.stock.pain ?? 0) + (b.stock.plat_poisson ?? 0) + (b.stock.plat_mouton ?? 0), 0);
      const bourses = (r: string) => { const g = m.habitants.filter((h) => !h.eco.mort && h.p.royaume === r); return `${Math.round(g.reduce((a, h) => a + h.eco.bourse, 0) / Math.max(1, g.length))} moy., ${g.filter((h) => h.eco.faim <= 0).length} affamés, ${g.filter((h) => h.eco.bourse < 30).length} sans le sou`; };
      console.log(`   bourses plaines ${bourses('plaines')} · port ${bourses('port')} · montagnes ${bourses('montagnes')} · boutiques plaines ${eco.boutiques.filter((b) => b.royaume === 'plaines').map((b) => `${b.id}:${b.caisse}`).join(' ')}`);
      const recoltants = m.habitants.filter((h) => !h.eco.mort && ['fermier', 'pêcheur', 'berger', 'bûcheron', 'carrier', 'mineur'].includes(h.p.role));
      const poule = m.habitants.find((h) => h.p.id === eco.pouleChez);
      console.log(`   poule : ${poule ? `${poule.p.prenom} ${poule.p.nom} (${poule.p.role}, ${poule.p.grade ?? ''}, ${poule.p.royaume})${poule.eco.mort ? ' MORT' : ''}` : eco.pouleChez} · or ${or() - depart - (jour - 0) * REGLAGES.economie.ponte}`);
      console.log(`   chantiers : ${soc.chantiers.liste.length} en cours (${soc.chantiers.liste.map((c) => `${c.nom} [${Object.entries(c.matieres).filter(([, n]) => n! > 0).map(([k, n]) => `${k} ${n}`).join(' ')}${c.heures > 0 ? ` ${Math.round(c.heures)} h` : ''}]`).join(' ; ')}) · ${soc.chantiers.finis} finis · maisons par stade ${[1, 2, 3].map((st) => soc.maisons.filter((m) => !m.fonction && m.stade === st).length).join('/')}`);
      console.log(`   places libres : ${['plaines', 'port', 'montagnes'].map((r) => `${r} ${soc.places.filter((p) => !p.titulaire && p.royaume === r).map((p) => `${p.role}${p.grade ? `/${p.grade}` : ''}`).join(',')}`).join(' · ')}`);
      console.log(`   bandits : ${['camp_lac', 'camp_foret', 'camp_montagne'].map((c) => `${c.slice(5)} ${m.habitants.filter((h) => !h.eco.mort && h.p.role === 'bandit' && h.p.maison === c).length}`).join(' · ')}`);
      console.log(`   à la main : ${recoltants.filter((h) => h.eco.outil.palier === 0).length} récoltants sur ${recoltants.length}`);
      console.log(`   trésors ${Math.round(eco.tresors.plaines)}/${Math.round(eco.tresors.port)}/${Math.round(eco.tresors.montagnes)} · plats ${nourriture('plaines')}/${nourriture('port')}/${nourriture('montagnes')} · plaines : ${roles('plaines')} · port : ${roles('port')} · montagnes : ${roles('montagnes')}`);
      console.log(`jour ${jour} : ${Object.entries(pop).map(([k, v]) => `${k} ${v.gens} (${v.enfants} jeunes, ${v.journaliers} journ., ${v.places} places, ${v.maisons} maisons)`).join(' · ')}`);
    }
  }
  console.log(JSON.stringify(soc.stats), JSON.stringify(soc.ardoise.stats), JSON.stringify(soc.loi.stats));
  console.log(soc.loi.journal.slice(-25).join('\n'));
  console.log('LA POULE :\n' + m.poule.journal.join('\n'));
  console.log(soc.ardoise.journal.slice(-15).join('\n'));
  console.log(soc.journal.slice(-60).join('\n'));
  console.log(eco.journal.slice(-10).join('\n'));
  console.log(`population hors bandits : départ ${avant}, min ${min}, max ${max}, fin ${gens()}`);
  expect(or()).toBe(depart + JOURS * REGLAGES.economie.ponte);
  // Les commandes ne s'envolent pas (une commande échue revient mieux payée, mais plafonnée).
  for (const c of soc.ardoise.commandes) expect(c.prixUnite).toBeLessThanOrEqual(Math.ceil((REGLAGES.economie.prixBase[c.objet as keyof typeof REGLAGES.economie.prixBase] ?? 1) * REGLAGES.economie.prixMax));
  expect(min).toBeGreaterThan(avant * 0.75);
  // L'or ne s'entasse pas (v0.8) : aucun trésor ne garde plus de la moitié de l'or de l'île.
  const o = ouEstLOr(eco, m.habitants), tout = or();
  console.log(`trésors : ${['plaines', 'port', 'montagnes', 'hors'].map((r) => `${r} ${Math.round((100 * o[`trésor ${r}`]) / tout)} %`).join(' · ')}`);
  for (const r of ['plaines', 'port', 'montagnes', 'hors']) expect(o[`trésor ${r}`] / tout).toBeLessThan(0.5);
  expect(max).toBeLessThan(avant * 1.4);
}, 1_800_000);
