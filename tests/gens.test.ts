// Les gens (v0.7) : les traits, les relations, et les choix qui mélangent les deux (le test de la feuille de route :
// « les couples se forment, les places vont aux bons candidats »).
import { expect, it } from 'vitest';
import { creerMonde, lirePanneau } from '../src/sim/monde';
import { faireVivre } from '../src/sim/habitants';
import { vieEconomique } from '../src/sim/economie';
import { choisir, vieSociale } from '../src/sim/societe';
import { affinite, avisDe, nouvellesRelations, passerUneHeure, palier } from '../src/sim/relations';
import { pratiquer, traitsDeNaissance } from '../src/sim/traits';
import { parler } from '../src/sim/dialogue';
import { REGLAGES } from '../src/sim/reglages';

/** Rend la main au lanceur de tests une fois par jour simulé (sinon, sur une machine lente, il croit que le test est bloqué). */
const respirer = () => new Promise((r) => setTimeout(r, 0));

it('les traits : ce qui se ressemble s’assemble, les contraires se repoussent', () => {
  const a = { id: 'a', traits: ['travailleur', 'sociable'] }, b = { id: 'b', traits: ['travailleur'] }, c = { id: 'c', traits: ['paresseux'] };
  expect(affinite(a, b).base).toBeGreaterThan(0);
  expect(affinite(b, c).base).toBeLessThan(0);
  const r = nouvellesRelations();
  for (let k = 0; k < 40; k++) { passerUneHeure(r, a, b); passerUneHeure(r, b, c); }
  expect(palier(avisDe(r, b.id, a.id))).toMatch(/ami|proche/);
  expect(avisDe(r, b.id, c.id)).toBeLessThan(0);
});

it('les traits : à force de pratiquer, on devient habile (plus vite si l’on y a été élevé)', () => {
  const t: string[] = [], p: Record<string, number> = {};
  expect(pratiquer(t, p, 'pêcheur', REGLAGES.traits.habileApres - 1)).toBeNull();
  expect(pratiquer(t, p, 'pêcheur', 2)).toBe('habile:pêcheur');
  const t2 = ['élevé:pêcheur'], p2: Record<string, number> = {};
  expect(pratiquer(t2, p2, 'pêcheur', REGLAGES.traits.habileApres * REGLAGES.traits.eleveRaccourcit + 1)).toBe('habile:pêcheur');
  let k = 0;
  const enfant = traitsDeNaissance(() => (k++ * 0.37) % 1, [{ traits: ['travailleur'], role: 'berger' }]);
  expect(enfant).toContain('élevé:berger');
});

it('les places vont aux bons candidats : l’habile l’emporte, et la raison se dit', () => {
  const m = creerMonde(), soc = m.societe;
  const pl = soc.places.find((p) => p.role === 'pêcheur')!;
  const [x, y] = m.habitants.filter((h) => h.p.role === 'journalier').slice(0, 2);
  x.vie.traits = ['paresseux']; y.vie.traits = ['habile:pêcheur'];
  let habile = 0;
  for (let k = 0; k < 20; k++) { const c = choisir(soc, m.habitants, pl, [x, y])!; if (c.h === y) habile++; if (k === 0) expect(c.raison).toContain('habile pêcheur'); }
  expect(habile).toBe(20);
}, 60_000);

it('60 jours : les couples se forment entre gens qui s’apprécient ; parler et lire un panneau remplissent le carnet', async () => {
  const m = creerMonde(), D = REGLAGES.dureeJournee, eco = m.economie, soc = m.societe;
  for (let jour = 1; jour <= 60; jour++) {
    await respirer();
    const fin = jour * D + (7 / 24) * D;
    while (m.horloge.t < fin) { m.horloge.t += 1; faireVivre(m.habitants, m.navigation, m.horloge, 1, eco); vieEconomique(eco, m.habitants, m.horloge, 1); vieSociale(soc, m.habitants, eco, m.horloge); }
  }
  const couples = soc.journal.filter((l) => l.includes('se mettent en couple'));
  console.log(`${couples.length} couples ; ${soc.journal.filter((l) => l.includes(' a eu ')).length} places données ; exemples :\n${[...couples.slice(0, 3), ...soc.journal.filter((l) => l.includes(' a eu ')).slice(0, 4)].join('\n')}`);
  expect(couples.length).toBeGreaterThan(3);
  for (const l of couples) expect(l).toMatch(/\((amis|proches)\)/);
  // Des habiles sont apparus par la pratique.
  const habiles = m.habitants.filter((h) => !h.eco.mort && h.vie.traits.some((t) => t.startsWith('habile:'))).length;
  expect(habiles).toBeGreaterThan(20);
  // Parler à quelqu'un : ses traits dans le carnet ; lire un panneau : le lieu.
  const h = m.habitants.find((x) => !x.eco.mort && x.p.role === 'tavernier')!;
  const d = parler(m, h);
  expect(d.titre).toContain(h.p.prenom);
  expect(m.joueur.carnet.gens.get(h.p.id)?.traits).toEqual(h.vie.traits);
  const pn = m.terrain.panneaux.find((p) => p.nom === 'Royaume des plaines')!;
  lirePanneau(m, pn);
  expect(m.joueur.carnet.lieux.has(pn.cible)).toBe(true);
}, 300_000);
