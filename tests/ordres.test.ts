// Le joueur roi (V2) : il décide en allant voir quelqu'un. Au capitaine : la guerre, les raids ; à l'intendant : l'impôt, bâtir.
import { expect, it } from 'vitest';
import { creerMonde, unPas } from '../src/sim/monde';
import { REGLAGES } from '../src/sim/reglages';
import { devenir, ordresPour } from '../src/sim/ordres';

it('roi, le joueur déclare la guerre, lance un raid, fixe l\'impôt, ouvre un chantier', () => {
  const m = creerMonde(), D = REGLAGES.dureeJournee;
  while (m.horloge.t < D * 0.4) unPas(m, 1);
  expect(devenir(m, 'roi', 'plaines')).toContain('roi');
  const cap = m.habitants.find((h) => h.p.role === 'garde' && h.p.grade === 'capitaine' && h.p.royaume === 'plaines')!;
  const groupes = ordresPour(m, cap);
  const guerre = groupes.find((g) => g.texte.includes('guerre'))!;
  const declarer = guerre.choix.find((o) => o.texte.includes('port'))!;
  expect(declarer.raison).toBeNull();
  console.log(declarer.faire());
  expect(m.societe.guerre.guerres.length).toBe(1);
  const raid = ordresPour(m, cap).find((g) => g.texte.includes('raid'))!.choix.find((o) => o.texte.includes('port : piller'))!;
  expect(raid.raison).toBeNull();
  console.log(raid.faire());
  expect(m.societe.guerre.raids.length).toBe(1);
  const intendant = m.habitants.find((h) => h.p.role === 'intendant' && h.p.royaume === 'plaines')!;
  const o = ordresPour(m, intendant);
  console.log(o.find((g) => g.texte.includes('impôt'))!.choix[1].faire());
  expect(m.societe.impotDuRoi?.plaines).toBe(0.15);
  const batir = o.find((g) => g.texte.includes('Bâtir'))!.choix.find((c) => !c.raison);
  if (batir) { const n = m.societe.chantiers.liste.length; console.log(batir.faire()); expect(m.societe.chantiers.liste.length).toBe(n + 1); }
  // Le raid part vraiment.
  for (let k = 0; k < 400; k++) unPas(m, 1);
  console.log(m.societe.guerre.journal.join('\n'));
}, 120_000);
