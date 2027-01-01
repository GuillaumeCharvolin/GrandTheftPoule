// Le combat entre PNJ (comme le MVP) : on s'approche, on frappe, les points de vie baissent ; le garde arrête le bandit.
import { expect, it } from 'vitest';
import { creerMonde, unPas } from '../src/sim/monde';
import { engager } from '../src/sim/combat';
import { REGLAGES } from '../src/sim/reglages';

it('un garde se jette sur un bandit recherché, le bat et l\'emmène au cachot', () => {
  const m = creerMonde(), D = REGLAGES.dureeJournee;
  while (m.horloge.t < D * 0.45) unPas(m, 1);
  const garde = m.habitants.find((h) => h.p.royaume === 'plaines' && h.p.role === 'garde')!;
  const bandit = m.habitants.find((h) => h.p.role === 'bandit')!;
  // Le bandit est amené près du garde.
  bandit.x = garde.x + 1; bandit.y = garde.y; bandit.chemin = [];
  bandit.fiche.pv = 4;
  engager(m, garde, bandit, 'arreter', 'test');
  const pv0 = bandit.fiche.pv;
  let vu = false;
  for (let k = 0; k < 600 && !vu; k++) { unPas(m, 0.25); if (bandit.fiche.pv < pv0) vu = true; }
  expect(vu).toBe(true);
  for (let k = 0; k < 2000 && bandit.fiche.koJusqua === null; k++) unPas(m, 0.25);
  expect(bandit.fiche.koJusqua).not.toBeNull();
  expect(m.societe.loi.journal.some((l) => l.includes('arrête'))).toBe(true);
}, 120_000);

it("l'épée s'use en frappant ; cassée, le garde va en prendre une à l'armurerie du capitaine", async () => {
  const { armurerieDe } = await import('../src/sim/economie');
  const { compter } = await import('../src/sim/objets');
  const m = creerMonde(), D = REGLAGES.dureeJournee;
  m.economie.tresors.plaines = 400; // (pas de quoi ouvrir une place de garde : une recrue prendrait aussi une épée)
  while (m.horloge.t < D * 0.4) unPas(m, 1);
  const garde = m.habitants.find((h) => h.p.royaume === 'plaines' && h.p.role === 'garde')!;
  const victime = m.habitants.find((h) => h.p.role === 'fermier' && h.p.royaume === 'plaines')!;
  const arm = armurerieDe(m.economie, 'plaines')!;
  const stock0 = arm.stock.arme ?? 0;
  garde.fiche.arme = 1; victime.x = garde.x + 0.1; victime.y = garde.y; victime.chemin = [];
  engager(m, garde, victime, 'battre', 'test');
  for (let k = 0; k < 200 && compter(garde.fiche.sac, 'arme') > 0; k++) unPas(m, 0.25);
  expect(compter(garde.fiche.sac, 'arme')).toBe(0);
  for (let k = 0; k < 600 && compter(garde.fiche.sac, 'arme') === 0; k++) unPas(m, 1);
  console.log(`armurerie : ${stock0} → ${arm.stock.arme} ; le garde ${compter(garde.fiche.sac, 'arme') ? 'a' : "n'a pas"} une épée (${garde.intention?.activite})`);
  expect(compter(garde.fiche.sac, 'arme')).toBe(1);
  expect(arm.stock.arme).toBe(stock0 - 1);
}, 120_000);
