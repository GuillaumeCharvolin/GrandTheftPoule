// La bande (le gros lot, 24/12) : le coffre commun, ce qu'on garde, l'appel du chef, le butin, le duel, les traits.
import { estChef } from '../src/sim/capacites';
import { expect, it } from 'vitest';
import { lent } from './lent';
import { avancer, creerMonde, unPas, type Monde } from '../src/sim/monde';
import { REGLAGES } from '../src/sim/reglages';
import { reserves } from '../src/sim/reserves';
import { deReserve, poserDans, prendreDans } from '../src/sim/contenants';
import { ajouter, compter } from '../src/sim/objets';
import { defierLeChef, refusDuChef, rejoindreLaBande, repondreDemande } from '../src/sim/bandes';
import { prendreLeButin } from '../src/sim/embuscades';
import { enTrop, enTropSur } from '../src/sim/garder';
import { frapper } from '../src/sim/loi';
import { avisDe } from '../src/sim/relations';
import { nouvelleFiche } from '../src/sim/fiche';
import { nouveauSac } from '../src/sim/objets';
import { unVolDePlus } from '../src/sim/traits';

const D = REGLAGES.dureeJournee, respirer = () => new Promise((r) => setTimeout(r, 0));
const jusqua = async (m: Monde, jour: number, heure: number) => { while (m.horloge.t < (jour - 1 + heure / 24) * D) { unPas(m, 1); if (Math.floor(m.horloge.t) % 60 === 0) await respirer(); } };
const CAMP = 'camp_lac';
const chefDe = (m: Monde, camp = CAMP) => m.habitants.find((h) => !h.fiche.mort && estChef(h.p) && h.p.maison === camp)!;
const coffre = (m: Monde, camp = CAMP) => m.economie.coffres.find((b) => b.id === camp)!;
/** Le joueur entre dans la bande, et se tient près du coffre. */
function entrer(m: Monde): void {
  m.joueur.fiche.traits.push('sans scrupules');
  expect(refusDuChef(m, CAMP, 'joueur')).toBeNull();
  rejoindreLaBande(m, chefDe(m));
  expect(m.joueur.place?.place.camp).toBe(CAMP);
  [m.joueur.x, m.joueur.y] = coffre(m).point;
}

it("ce qu'on garde : deux repas (les meilleurs), son outil, une épée ; le reste est en trop", () => {
  expect(enTrop([['pain', 2], ['poisson', 3], ['arme', 2], ['ble', 4]], { repas: 2, de: (id) => (id === 'arme' ? 1 : 0) })).toEqual([['poisson', 3], ['arme', 1], ['ble', 4]]);
  const m = creerMonde(1), h = chefDe(m);
  h.fiche.sac.cases.fill(null); ajouter(h.fiche.sac, 'arme', 1); ajouter(h.fiche.sac, 'outil', 1); ajouter(h.fiche.sac, 'laine', 2);
  expect(enTropSur(h)).toEqual([['laine', 2]]);
});

it('le butin : la moitié de la bourse, et ce qui tient dans le sac (le plus cher d’abord), sauf les outils', () => {
  const v = nouvelleFiche(nouveauSac('sac'), 41), b = nouvelleFiche(nouveauSac('poches'), 0);
  ajouter(v.sac, 'outil', 1); ajouter(v.sac, 'arme', 1); ajouter(v.sac, 'pain', 3); ajouter(v.sac, 'ble', 5); v.arme = 7;
  const r = prendreLeButin(v, b);
  expect(r.oeufs).toBe(20); expect(v.bourse).toBe(21);
  expect(compter(v.sac, 'outil')).toBe(1); expect(compter(b.sac, 'outil')).toBe(0);
  expect(compter(b.sac, 'arme')).toBe(1); expect(b.arme).toBe(7);
});

it('voleur : on prévient la fois d’avant, puis le trait vient', () => {
  const f = { traits: [] as string[], vols: 0 }, N = REGLAGES.traits.voleurApres;
  for (let i = 1; i < N - 1; i++) expect(unVolDePlus(f)).toBe('');
  expect(unVolDePlus(f)).toContain('Encore un vol'); expect(f.traits).toEqual([]);
  expect(unVolDePlus(f)).toContain('voleur'); expect(f.traits).toEqual(['voleur']);
});

it('le coffre de la bande : le remplir plaît à qui le voit ; sa part suit ses heures ; au-delà, c’est voler les siens', async () => {
  const m = creerMonde(1); await jusqua(m, 1, 9); entrer(m);
  const b = coffre(m), h = chefDe(m), r = reserves(m).find((x) => x.boutique === b)!;
  h.x = m.joueur.x + 0.3; h.y = m.joueur.y; h.regard = [-1, 0]; h.chemin = [];
  const avis = avisDe(m.societe.relations, h.p.id, 'joueur');
  ajouter(m.joueur.fiche.sac, 'laine', 5); m.joueur.fiche.bourse = 40;
  poserDans(m, deReserve(m, r), 'laine', 5);
  expect(b.stock.laine).toBe(5); expect(avisDe(m.societe.relations, h.p.id, 'joueur')).toBeGreaterThan(avis);
  // Reprendre puis rendre n'est pas un don.
  const apres = avisDe(m.societe.relations, h.p.id, 'joueur');
  prendreDans(m, deReserve(m, r), 'laine', 5); poserDans(m, deReserve(m, r), 'laine', 5);
  expect(avisDe(m.societe.relations, h.p.id, 'joueur')).toBe(apres);
  // Sa part.
  b.caisse = 60; b.heures = { joueur: 6, [h.p.id]: 6 };
  const c = deReserve(m, r); expect(c.part!.oeufs()).toBe(30); c.part!.prendre();
  expect(m.joueur.fiche.bourse).toBe(70); expect(b.caisse).toBe(30);
  prendreDans(m, deReserve(m, r), 'oeufs', 10);
  expect(avisDe(m.societe.relations, h.p.id, 'joueur')).toBeLessThan(apres);
}, 60_000);

lent('la bande vit de son coffre : la récolte y va, un porteur vend ce qui est en trop, l’argent revient', async () => {
  const m = creerMonde(2); let vendu = 0;
  await jusqua(m, 1, 22);
  expect(m.economie.coffres.filter((b) => b.camp).every((b) => Object.values(b.stock).some((n) => n! > 0))).toBe(true);
  while (m.horloge.t < 3.9 * D) { unPas(m, 1); for (const b of m.economie.coffres) if (b.camp) vendu = Math.max(vendu, b.caisse); if (Math.floor(m.horloge.t) % 60 === 0) await respirer(); }
  expect(vendu).toBeGreaterThan(0);
}, 120_000);

lent('le chef vient chercher le joueur ; il le suit, la bande guette, le butin est à lui ou au coffre', async () => {
  const m = creerMonde(1); await jusqua(m, 2, 7.8); entrer(m);
  const h0 = chefDe(m);
  // (Le chef l'apprécie : il est parmi les premiers qu'il va voir.)
  m.societe.relations.liens.get(h0.p.id)?.delete('joueur');
  const { acte } = await import('../src/sim/relations'), { personne } = await import('../src/sim/societe'), { moi } = await import('../src/sim/joueur');
  acte(m.societe.relations, personne(h0), moi(m), 90, 'le test');
  for (let k = 0; k < 400 && !m.demande; k++) { avancer(m, 0.25, 0, 0); if (k % 60 === 0) await respirer(); }
  expect(m.demande?.sorte).toBe('embuscade');
  expect(repondreDemande(m, true)).toContain('suis');
  const e = m.societe.embuscades.find((x) => x.camp === CAMP)!;
  for (let k = 0; k < 400 && e.phase === 'appel'; k++) { m.joueur.x = h0.x + 0.2; m.joueur.y = h0.y; avancer(m, 0.25, 0, 0); if (k % 60 === 0) await respirer(); }
  expect(e.phase).toBe('guet'); expect(e.membres).toContain('joueur');
  [m.joueur.x, m.joueur.y] = e.buissons.joueur;
  const h = m.economie.coffres.find((b) => b.id === CAMP)!.heures!.joueur ?? 0;
  for (let k = 0; k < 160; k++) avancer(m, 0.25, 0, 0);
  if (m.societe.embuscades.includes(e)) expect(coffre(m).heures!.joueur!).toBeGreaterThan(h);
}, 120_000);

it('le duel : qui tombe perd sa place (ou la vie, une fois sur dix) ; ce n’est pas un crime', async () => {
  const m = creerMonde(1); await jusqua(m, 1, 10); entrer(m);
  const h = chefDe(m); m.joueur.fiche.pv = m.joueur.fiche.pvMax;
  h.x = m.joueur.x + 0.12; h.y = m.joueur.y; h.chemin = []; m.joueur.regard = [1, 0];
  const crimes = m.societe.loi.stats.crimes;
  expect(defierLeChef(m, h)).toContain('relève'); expect(m.duel).toBeTruthy();
  h.fiche.pv = 1; m.joueur.dernierCoup = -99;
  expect(frapper(m)).toContain('Tu es le chef');
  expect(m.duel).toBeNull(); expect(m.joueur.place?.place.role).toBe('chef de bande'); expect(m.societe.loi.stats.crimes).toBe(crimes);
  expect(m.societe.places.filter((p) => p.titulaire === 'joueur').length).toBe(1);
  if (!h.fiche.mort) { expect(h.p.role).toBe('bandit'); expect(avisDe(m.societe.relations, h.p.id, 'joueur')).toBeLessThan(0); }
}, 60_000);
