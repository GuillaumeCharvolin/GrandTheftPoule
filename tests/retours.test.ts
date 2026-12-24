// Les retours de l'utilisateur sur la v0.3 (24/12) : les murs, l'ardoise, dormir, la ronde, le plancher.
import { expect, it } from 'vitest';
import { creerMonde, unPas, type Monde } from '../src/sim/monde';
import { REGLAGES } from '../src/sim/reglages';
import { pnjProche } from '../src/sim/dialogue';
import { depotIci, empechement, lireArdoise, taverneIci } from '../src/sim/joueur';
import { reserveIci, reserves } from '../src/sim/reserves';
import { TAVERNES } from '../src/sim/societe';
import { aVue } from '../src/sim/vue';
import { vitesseSur } from '../src/sim/terrain';
import { avancerGeste, fatigueDuGeste, secondesDuGeste } from '../src/sim/geste';

const D = REGLAGES.dureeJournee, jusqua = (m: Monde, jour: number, h: number) => { while (m.horloge.t < (jour - 1 + h / 24) * D) unPas(m, 1); };

it('rien ne se touche à travers un mur : les gens, les coffres, les réserves, l’ardoise', () => {
  const m = creerMonde();
  jusqua(m, 1, 14);
  const t = m.terrain, j = m.joueur;
  // Tout autour de chaque bâtiment, collé au mur du dehors : ce qui répond est en vue.
  let essais = 0;
  for (const b of t.batiments) for (const [dx, dy] of [[0, 1], [0, -1], [1, 0], [-1, 0]]) for (const k of [-0.3, 0, 0.3]) {
    j.x = b.x + dx * (b.w / 2 + 0.06) + (dx ? 0 : k * b.w); j.y = b.y + dy * (b.h / 2 + 0.06) + (dy ? 0 : k * b.h); j.regard = [-dx, -dy];
    essais++;
    const h = pnjProche(m), r = reserveIci(m), d = depotIci(m);
    for (const p of [h && [h.x, h.y], r?.point, d?.point]) if (p) expect(aVue(t, j.x, j.y, p[0], p[1]), b.nom).toBe(true);
    if (b.ref === TAVERNES.plaines && Math.hypot(j.x - b.porte[0], j.y - b.porte[1]) > 0.5) expect(taverneIci(m)).toBeNull();
  }
  expect(essais).toBeGreaterThan(300);
  // Et dedans, tout répond encore.
  for (const r of reserves(m)) { [j.x, j.y] = r.point; expect(reserveIci(m)?.nom).toBeTruthy(); }
  const tav = t.batiments.find((b) => b.ref === TAVERNES.plaines)!;
  j.x = tav.x; j.y = tav.y; expect(taverneIci(m)).toBe('plaines');
  expect(vitesseSur(t, tav.x, tav.y)).toBe(REGLAGES.vitesseChemins.route);
});

it('une commande se prend tant que la taverne est ouverte ; une place, à la louée', () => {
  const m = creerMonde();
  jusqua(m, 1, 14);
  const c = { ...m.societe.ardoise.commandes[0], preneur: null }, a = lireArdoise(m, 'plaines').annonces[0];
  expect(c.objet).toBeTruthy();
  expect(empechement(m, c)).toBeNull();
  expect(empechement(m, a)).toContain('louée');
  jusqua(m, 1, 23.5);
  expect(empechement(m, c)).toContain('fermée');
});

it('on ne dort que dans son lit : en chemin, on va se coucher', () => {
  const m = creerMonde(); let vont = 0, dorment = 0;
  jusqua(m, 1, 21.5);
  while (m.horloge.t < D * 1.2) {
    unPas(m, 1);
    for (const h of m.habitants) { if (h.fiche.mort) continue; if (h.intention?.sorte === 'coucher' && h.chemin.length) vont++; if (h.intention?.sorte === 'dort') { dorment++; expect(h.chemin.length, h.p.prenom).toBe(0); } }
  }
  expect(vont).toBeGreaterThan(50); expect(dorment).toBeGreaterThan(1000);
  // La nuit bien avancée, presque tout le monde dort (sauf le quart de nuit).
  expect(m.habitants.filter((h) => !h.fiche.mort && h.intention?.sorte === 'dort').length).toBeGreaterThan(120);
});

it('la fatigue annoncée d’un geste est celle qu’on perd', () => {
  const m = creerMonde(), g = { sorte: 'recolte', id: 'buche' } as const, F = REGLAGES.fatigue;
  m.joueur.fiche.fatigue = 100;
  const s = secondesDuGeste(m, g), n = fatigueDuGeste(m, g);
  m.joueur.geste = { ...g, fait: 0, tenu: true, gain: 0, dit: '' };
  for (let k = 0; k < Math.floor(s); k++) { unPas(m, 1); avancerGeste(m, 1); }
  expect(100 - m.joueur.fiche.fatigue).toBeCloseTo((n * Math.floor(s)) / s, 0);
  expect(n).toBeGreaterThan(F.parHeure * 0.3);
});
