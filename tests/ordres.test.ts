// Le joueur roi (V2) : il décide en allant voir quelqu'un. Au capitaine : la guerre, les raids ; à l'intendant : l'impôt, bâtir.
import { estGarde, estCapitaine } from '../src/sim/capacites';
import { lent } from './lent';
import { expect } from 'vitest';
import { creerMonde, unPas } from '../src/sim/monde';
import { REGLAGES } from '../src/sim/reglages';
import { devenir, ordresPour } from '../src/sim/ordres';
import { poserSonEtal } from '../src/sim/joueur';

lent('roi, le joueur déclare la guerre, lance un raid, fixe l\'impôt, ouvre un chantier', () => {
  const m = creerMonde(), D = REGLAGES.dureeJournee;
  while (m.horloge.t < D * 0.4) unPas(m, 1);
  expect(devenir(m, 'roi', 'plaines')).toContain('roi');
  const cap = m.habitants.find((h) => estCapitaine(h.p) && h.p.royaume === 'plaines')!;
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

lent('capitaine, le joueur donne lui-même les places de la garde (la louée ne le fait plus à sa place) ; marchand, il a son étal', async () => {
  const { annonces, donnerPlaceAuJoueur } = await import('../src/sim/societe');
  const m = creerMonde(), D = REGLAGES.dureeJournee, soc = m.societe;
  while (m.horloge.t < D * 0.3) unPas(m, 1);
  devenir(m, 'capitaine', 'plaines');
  // Une place de garde se libère.
  const pl = soc.places.find((p) => p.royaume === 'plaines' && p.role === 'garde') ?? soc.places.find((p) => p.royaume === 'plaines' && p.role === 'garde')!;
  const ancien = m.habitants.find((h) => h.p.id === pl.titulaire);
  if (ancien) { ancien.fiche.mort = true; }
  while (m.horloge.t < D * 1.5) unPas(m, 1);
  const libre = annonces(soc, 'plaines', 2).find((a) => (a.place && estGarde(a.place)));
  expect(libre).toBeTruthy(); // personne ne l'a prise à la louée
  const { ageDe } = await import('../src/sim/societe');
  const { quitterSaPlace } = await import('../src/sim/societe');
  let j = m.habitants.find((h) => h.p.role === 'journalier' && h.p.royaume === 'plaines' && !h.fiche.mort && ageDe(h, m.horloge) >= 20);
  if (!j) { j = m.habitants.find((h) => h.p.role === 'fermier' && h.p.royaume === 'plaines' && !h.fiche.mort && ageDe(h, m.horloge) >= 20)!; quitterSaPlace(soc, m.habitants, m.economie, m.horloge, j, 'test'); }
  const o = ordresPour(m, j!).find((g) => g.texte.includes('place'));
  expect(o).toBeTruthy();
  const c = o!.choix.find((x) => x.texte.includes('garde') && !x.raison);
  if (c) { console.log(c.faire()); expect(j!.p.role).toBe('garde'); }
  // Capitaine : combien de gardes peuvent escorter les marchands (décidé, déc. 2026).
  const garde = m.habitants.find((h) => h.p.role === 'garde' && h.p.royaume === 'plaines' && !h.fiche.mort)!;
  const esc = ordresPour(m, garde).find((g) => g.texte.includes('escortes'))!;
  console.log(esc.choix[0].faire());
  expect(soc.escortesDuCapitaine?.plaines).toBe(0);
  // Marchand : son étal.
  const marche = soc.places.find((p) => p.role === 'marchand' && p.travail === 'place des plaines')!;
  donnerPlaceAuJoueur(soc, marche);
  { const q = m.economie.placesDeMarche.plaines!; m.joueur.x = q[0] + 0.4; m.joueur.y = q[1] + 1.3; } poserSonEtal(m);
  while (m.horloge.t < D * 1.6) unPas(m, 1);
  expect(m.economie.boutiques.some((b) => b.etalDuJoueur)).toBe(true);
}, 300_000);
