// La société (v0.6) : le test de la feuille de route, « plusieurs vies de PNJ : la population tient ».
// Une vie dure 40 ans, soit 400 jours ; VIES_JOURS=1000 npx vitest run tests/vies.test.ts pour deux vies et demie.
import { expect, it } from 'vitest';
import { creerMonde, unPas } from '../../src/sim/monde';
import { ouEstLOr } from '../../src/sim/economie';
import { population } from '../../src/sim/societe';
import { REGLAGES } from '../../src/sim/reglages';
import { PRIX_BASE } from '../../src/sim/production';

/** Rend la main au lanceur de tests une fois par jour simulé (sinon, sur une machine lente, il croit que le test est bloqué). */
const respirer = () => new Promise((r) => setTimeout(r, 0));

const JOURS = Number((globalThis as unknown as { process?: { env: Record<string, string> } }).process?.env.VIES_JOURS ?? 120);

it(`${JOURS} jours : la population tient, l'or ne se perd pas`, async () => {
  const m = creerMonde(), D = REGLAGES.dureeJournee, eco = m.economie, soc = m.societe;
  const or = () => Object.values(ouEstLOr(eco, m.habitants)).reduce((a, b) => a + b, 0);
  const depart = or();
  // Tout le journal de la société (il ne garde que ses dernières lignes) : pour compter ce qui arrive sur toute la simulation.
  const lignes: string[] = [];
  const push = soc.journal.push.bind(soc.journal);
  soc.journal.push = (...l: string[]) => { lignes.push(...l); return push(...l); };
  const gens = () => m.habitants.filter((h) => !h.fiche.mort && h.p.role !== 'bandit').length;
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
      const roles = (r: string) => ['fermier', 'meunier', 'pêcheur', 'herboriste', 'berger', 'tisserand'].map((x) => `${x} ${m.habitants.filter((h) => !h.fiche.mort && h.p.royaume === r && h.p.role === x).length}`).join(' ');
      const nourriture = (r: string) => eco.boutiques.filter((b) => b.royaume === r).reduce((a, b) => a + (b.stock.pain ?? 0) + (b.stock.plat_poisson ?? 0) + (b.stock.plat_mouton ?? 0), 0);
      const bourses = (r: string) => { const g = m.habitants.filter((h) => !h.fiche.mort && h.p.royaume === r); return `${Math.round(g.reduce((a, h) => a + h.fiche.bourse, 0) / Math.max(1, g.length))} moy., ${g.filter((h) => h.fiche.faim <= 0).length} affamés, ${g.filter((h) => h.fiche.bourse < 30).length} sans le sou`; };
      console.log(`   bourses plaines ${bourses('plaines')} · port ${bourses('port')} · montagnes ${bourses('montagnes')} · boutiques plaines ${eco.boutiques.filter((b) => b.royaume === 'plaines').map((b) => `${b.id}:${b.caisse}`).join(' ')}`);
      const recoltants = m.habitants.filter((h) => !h.fiche.mort && ['fermier', 'pêcheur', 'berger', 'bûcheron', 'carrier', 'mineur'].includes(h.p.role));
      const poule = m.habitants.find((h) => h.p.id === eco.pouleChez);
      console.log(`   poule : ${poule ? `${poule.p.prenom} ${poule.p.nom} (${poule.p.role}, ${poule.p.grade ?? ''}, ${poule.p.royaume})${poule.fiche.mort ? ' MORT' : ''}` : eco.pouleChez} · or ${or() - depart - (jour - 0) * REGLAGES.economie.ponte}`);
      console.log(`   chantiers : ${soc.chantiers.liste.length} en cours (${soc.chantiers.liste.map((c) => `${c.nom} [${Object.entries(c.matieres).filter(([, n]) => n! > 0).map(([k, n]) => `${k} ${n}`).join(' ')}${c.heures > 0 ? ` ${Math.round(c.heures)} h` : ''}]`).join(' ; ')}) · ${soc.chantiers.finis} finis · maisons par stade ${[1, 2, 3].map((st) => soc.maisons.filter((m) => !m.fonction && m.stade === st).length).join('/')}`);
      console.log(`   places libres : ${['plaines', 'port', 'montagnes'].map((r) => `${r} ${soc.places.filter((p) => !p.titulaire && p.royaume === r).map((p) => `${p.role}${p.grade ? `/${p.grade}` : ''}`).join(',')}`).join(' · ')}`);
      console.log(`   bandits : ${['camp_lac', 'camp_foret', 'camp_montagne'].map((c) => `${c.slice(5)} ${m.habitants.filter((h) => !h.fiche.mort && h.p.role === 'bandit' && h.p.maison === c).length}`).join(' · ')}`);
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
  const n = (re: RegExp) => lignes.filter((l) => re.test(l)).length;
  console.log(`sur toute la simulation : ${n(/quitte la garde/)} gardes partis faute de paie, ${n(/sans paie aujourd'hui/)} jours de paie incomplète, ${n(/quitte \w+ pour/)} migrations, ${n(/ouvre un chantier/)} chantiers du roi`);
  console.log(`la guerre : ${JSON.stringify(soc.guerre.stats)}\n${soc.guerre.journal.filter((l) => /guerre :|paix|capturé|prend la poule/.test(l)).slice(-20).join('\n')}`);
  // (Les pontes : une par matin, plus celle du premier matin si on arrive avant ou à l'heure de la ponte.)
  const pontes = JOURS + (REGLAGES.heureDepart <= REGLAGES.agenda.ponte.heure ? 1 : 0);
  expect(or()).toBe(depart + pontes * REGLAGES.economie.ponte);
  // Les commandes ne s'envolent pas (une commande échue revient mieux payée, mais plafonnée).
  for (const c of soc.ardoise.commandes) expect(c.prixUnite).toBeLessThanOrEqual(Math.ceil((PRIX_BASE[c.objet] ?? 1) * REGLAGES.economie.prixMax));
  // 0,7 (et non plus 0,75) depuis la montagne retravaillée avec l'utilisateur (déc. 2026) : la ville des montagnes, sans route au sud,
  // est plus isolée et perd des habitants ; décidé : on équilibrera plus tard (feuille de route).
  expect(min).toBeGreaterThan(avant * 0.7);
  // L'or ne s'entasse pas (v0.8) : aucun trésor ne garde plus de la moitié de l'or de l'île.
  const o = ouEstLOr(eco, m.habitants), tout = or();
  console.log(`trésors : ${['plaines', 'port', 'montagnes', 'hors'].map((r) => `${r} ${Math.round((100 * o[`trésor ${r}`]) / tout)} %`).join(' · ')}`);
  for (const r of ['plaines', 'port', 'montagnes', 'hors']) expect(o[`trésor ${r}`] / tout).toBeLessThan(0.5);
  expect(max).toBeLessThan(avant * 1.4);
}, 1_800_000);
