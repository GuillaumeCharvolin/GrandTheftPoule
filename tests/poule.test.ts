// La V1 : la poule (elle pond chez qui la tient, s'use, se vend, se vole, se rend), la cour (l'adoubement, la succession).
import { estDeLaCour, estRoi } from '../src/sim/capacites';
import { lent } from './lent';
import { expect, it } from 'vitest';
import { creerMonde, unPas } from '../src/sim/monde';
import { detenteur, donner, rendrePoule, volerPoule } from '../src/sim/poule';
import { adouber } from '../src/sim/cour';
import { nominations } from '../src/sim/societe';
import { acte } from '../src/sim/relations';
import { personne } from '../src/sim/societe';
import { compter } from '../src/sim/objets';
import { REGLAGES } from '../src/sim/reglages';

const D = REGLAGES.dureeJournee;
const jusqua = (m: ReturnType<typeof creerMonde>, jour: number, heure: number) => { const fin = (jour - 1) * D + (heure / 24) * D; while (m.horloge.t < fin) unPas(m, 1); };

lent('la poule : chez le roi, elle pond au trésor ; volée, elle pond pour le joueur ; rendue, un haut fait', () => {
  const m = creerMonde();
  const roi = detenteur(m).h!;
  expect(roi.p.role).toBe('roi');
  const r = roi.p.royaume, avant = m.economie.tresors[r];
  jusqua(m, 2, 6.5);
  expect(m.economie.tresors[r]).toBeGreaterThanOrEqual(avant + REGLAGES.economie.ponte - 5000); // (la paie du matin vient après)
  volerPoule(m, roi);
  expect(m.economie.pouleChez).toBe('joueur');
  expect(compter(m.joueur.fiche.sac, 'poule')).toBe(1);
  expect(m.poule.cherchee).toBe(r);
  const b = m.joueur.fiche.bourse;
  jusqua(m, 3, 6.5);
  expect(m.joueur.fiche.bourse).toBe(b + REGLAGES.economie.ponte);
  expect(rendrePoule(m, roi)).toContain('haut fait');
  expect(m.joueur.fiche.hautsFaits).toContain('a retrouvé la poule');
  expect(m.poule.cherchee).toBeNull();
}, 120_000);

lent("l'usure : un marchand qui tient la poule la revend vite (à un roi) ; un bandit la donne à son chef", () => {
  const m = creerMonde();
  const marchand = m.habitants.find((h) => h.p.role === 'marchand' && h.p.royaume !== 'hors')!;
  donner(m, marchand.p.id, 'test');
  m.poule.usure = 99;
  jusqua(m, 2, 8);
  expect(detenteur(m).h?.p.role).toBe('roi');
  const bandit = m.habitants.find((h) => h.p.role === 'bandit')!;
  donner(m, bandit.p.id, 'test');
  jusqua(m, 2, 21); // (le soir au plus tard, au camp : dans la journée, il peut travailler loin de son chef)
  expect(detenteur(m).h?.p.role).toBe('chef de bande');
}, 120_000);

it("la cour : un haut fait et l'appréciation du roi → chevalier ; à la mort du roi, la cour vote pour celui qu'elle apprécie", () => {
  const m = creerMonde();
  const roi = m.habitants.find((h) => estRoi(h.p) && h.p.royaume === 'plaines')!;
  expect(adouber(m, roi)).toContain('Impossible');
  m.joueur.fiche.hautsFaits.push('a vaincu un chef de bande');
  acte(m.societe.relations, personne(roi), { id: 'joueur', traits: [] }, 60, 'test');
  expect(adouber(m, roi)).toContain('chevalier');
  expect(m.joueur.place?.place.role).toBe('chevalier');
  // La cour aime le joueur ; le roi et sa famille disparaissent (la force, ou le temps).
  const nobles = m.habitants.filter((h) => estDeLaCour(h.p) && h.p.royaume === 'plaines');
  for (const n of nobles) acte(m.societe.relations, personne(n), { id: 'joueur', traits: [] }, 90, 'test');
  for (const n of nobles.filter((h) => h.p.nom === roi.p.nom)) { n.fiche.mort = true; n.vie.cause = 'violence'; }
  jusqua(m, 2, 4);
  const trone = m.societe.places.find((p) => estRoi(p) && p.royaume === 'plaines')!;
  // (Selon l'heure, le vote de 5 h a déjà eu lieu, ou on l'appelle.)
  if (trone.titulaire === null) nominations(m.societe, m.habitants, m.economie, m.horloge);
  expect(trone.titulaire).toBe('joueur');
  expect(m.joueur.fiche.hautsFaits).toContain('est devenu roi');
}, 120_000);

