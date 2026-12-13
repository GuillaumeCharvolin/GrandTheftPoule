// La V1 : la poule (elle pond chez qui la tient, s'use, se vend, se vole, se rend), la cour (l'adoubement, la succession), le prologue.
import { expect, it } from 'vitest';
import { creerMonde, prologue, unPas } from '../src/sim/monde';
import { detenteur, donner, rendrePoule, volerPoule } from '../src/sim/poule';
import { adouber, succession } from '../src/sim/cour';
import { acte } from '../src/sim/relations';
import { personne } from '../src/sim/societe';
import { compter } from '../src/sim/objets';
import { REGLAGES } from '../src/sim/reglages';

const D = REGLAGES.dureeJournee;
const jusqua = (m: ReturnType<typeof creerMonde>, jour: number, heure: number) => { const fin = (jour - 1) * D + (heure / 24) * D; while (m.horloge.t < fin) unPas(m, 1); };

it('la poule : chez le roi, elle pond au trésor ; volée, elle pond pour le joueur ; rendue, un haut fait', () => {
  const m = creerMonde();
  const roi = detenteur(m).h!;
  expect(roi.p.grade).toBe('roi');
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

it("l'usure : un marchand qui tient la poule la revend vite (à un roi) ; un bandit la donne à son chef", () => {
  const m = creerMonde();
  const marchand = m.habitants.find((h) => h.p.role === 'marchand' && h.p.royaume !== 'hors')!;
  donner(m, marchand.p.id, 'test');
  m.poule.usure = 99;
  jusqua(m, 2, 8);
  expect(detenteur(m).h?.p.grade).toBe('roi');
  const bandit = m.habitants.find((h) => h.p.role === 'bandit' && h.p.grade === 'bandit')!;
  donner(m, bandit.p.id, 'test');
  jusqua(m, 2, 11);
  expect(detenteur(m).h?.p.grade).toBe('chef');
}, 120_000);

it("la cour : un haut fait et l'appréciation du roi → chevalier ; sans héritier ni conjoint, le favori de la cour devient roi", () => {
  const m = creerMonde();
  const roi = m.habitants.find((h) => h.p.role === 'noblesse' && h.p.grade === 'roi' && h.p.royaume === 'plaines')!;
  expect(adouber(m, roi)).toContain('Impossible');
  m.joueur.fiche.hautsFaits.push('a vaincu un chef de bande');
  acte(m.societe.relations, personne(roi), { id: 'joueur', traits: [] }, 60, 'test');
  expect(adouber(m, roi)).toContain('chevalier');
  expect(m.joueur.place?.place.grade).toBe('chevalier');
  // La cour aime le joueur ; le roi, l'héritier et le conjoint disparaissent (la force, ou le temps).
  const nobles = m.habitants.filter((h) => h.p.role === 'noblesse' && h.p.royaume === 'plaines');
  for (const n of nobles) acte(m.societe.relations, personne(n), { id: 'joueur', traits: [] }, 90, 'test');
  for (const n of nobles.filter((h) => ['roi', 'héritier', 'conjoint'].includes(h.p.grade ?? ''))) { n.fiche.mort = true; n.vie.cause = 'violence'; }
  jusqua(m, 2, 4);
  const trone = m.societe.places.find((p) => p.role === 'noblesse' && p.grade === 'roi' && p.royaume === 'plaines')!;
  expect(trone.titulaire).toBeNull();
  expect(succession(m, trone, trone.ancien ?? null)).toBe(true);
  expect(trone.titulaire).toBe('joueur');
  expect(m.joueur.fiche.hautsFaits).toContain('est devenu roi');
}, 120_000);

it('le prologue : l’île vit sans le joueur, puis il débarque à 7 h', () => {
  const m = creerMonde();
  prologue(m, 3);
  expect(Math.floor(m.horloge.t / D) + 1).toBe(4);
  expect(m.joueur.fiche.faim).toBe(80);
  expect(m.societe.journal.length).toBeGreaterThan(0);
}, 120_000);
