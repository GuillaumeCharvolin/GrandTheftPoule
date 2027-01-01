// Le test de la feuille de route pour la v0.4 : dix jours sans joueur, chacun suit sa journée, chaque nuit.
import { lent } from './lent';
import { expect } from 'vitest';
import { creerMonde } from '../src/sim/monde';
import { faireVivre } from '../src/sim/habitants';
import { REGLAGES } from '../src/sim/reglages';

/** Rend la main au lanceur de tests une fois par jour simulé (sinon, sur une machine lente, il croit que le test est bloqué). */
const respirer = () => new Promise((r) => setTimeout(r, 0));

lent('dix jours sans joueur : chaque nuit, tout le monde est rentré dormir', async () => {
  const m = creerMonde(), D = REGLAGES.dureeJournee;
  const t0 = Date.now();
  for (let jour = 2; jour <= 11; jour++) {
    await respirer();
    const fin = (jour - 1) * D + (3 / 24) * D; // 3 h du matin
    while (m.horloge.t < fin) { m.horloge.t += 1; faireVivre(m.habitants, m.navigation, m.horloge, 1); }
    // (Sauf le quart de nuit des gardes, déc. 2026 : ils sont à leur poste.)
    const dehors = m.habitants.filter((h) => h.travail?.quart !== 'nuit' && Math.hypot(h.x - h.couchage[0], h.y - h.couchage[1]) > 0.4);
    expect(dehors.map((h) => `jour ${jour} : ${h.p.prenom} ${h.p.nom}`)).toEqual([]);
  }
  console.log(`dix jours simulés en ${((Date.now() - t0) / 1000).toFixed(1)} s`);
}, 300_000);
