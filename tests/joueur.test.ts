// Le joueur (v0.5) : le naufragé sans rien ramasse du bois à la main, le vend au marché, s'achète du pain et le mange.
import { expect, it } from 'vitest';
import { creerMonde, interrompre } from '../src/sim/monde';
import { acheterJoueur, recolteIci, vendreJoueur } from '../src/sim/joueur';
import { avancerGeste, commencerTravail, secondesDuGeste } from '../src/sim/geste';
import { heuresDeRecolte } from '../src/sim/joueur';
import { compter } from '../src/sim/objets';
import { manger } from '../src/sim/economie';
import { REGLAGES } from '../src/sim/reglages';

it('le naufragé : du bois à la main, vendu au marché, un pain acheté et mangé', () => {
  const m = creerMonde(), j = m.joueur;
  expect(j.fiche.bourse).toBe(0);
  expect(j.fiche.sac.cases.length).toBe(REGLAGES.economie.cases.poches);
  // Dans le bois des plaines, on ramasse du bois à la main.
  const arbre = m.terrain.arbres.filter((a) => a.sorte === 0).sort((a, b) => Math.hypot(a.x - 70, a.y - 60) - Math.hypot(b.x - 70, b.y - 60))[0];
  j.x = arbre.x + arbre.r; j.y = arbre.y;
  expect(recolteIci(m)).toBe('buche');
  expect(commencerTravail(m)).toBe('');
  // À la main : ce que mettrait un PNJ, dix fois plus vite (un seul chiffre).
  expect(secondesDuGeste(m, j.geste!)).toBeCloseTo((heuresDeRecolte(m, 'buche') * REGLAGES.dureeJournee) / 24 / REGLAGES.gestes.joueur, 3);
  for (let k = 0; k < 8000 && compter(j.fiche.sac, 'buche') < 5; k++) avancerGeste(m, 0.1);
  interrompre(m);
  expect(compter(j.fiche.sac, 'buche')).toBe(5);
  // Au marché des plaines, on vend le bois, puis on achète un pain.
  const marche = m.economie.boutiques.find((b) => b.marche && b.royaume === 'plaines')!;
  expect(vendreJoueur(m, marche, 'buche', 5)).toBe(5);
  expect(j.fiche.bourse).toBeGreaterThan(0);
  const moulin = m.economie.boutiques.find((b) => b.id.startsWith('moulin') && (b.stock.pain ?? 0) > 0)!;
  expect(acheterJoueur(m, moulin, 'pain', 1)).toBe(1);
  j.fiche.faim = 20;
  expect(manger(j.fiche)).toBe('pain');
  expect(j.fiche.faim).toBe(60);
}, 30_000);

it("une besace achetée se met sur le dos : 12 cases", () => {
  const m = creerMonde(), j = m.joueur;
  j.fiche.bourse = 5000;
  const marche = m.economie.boutiques.find((b) => b.marche && b.royaume === 'plaines')!;
  expect(acheterJoueur(m, marche, 'besace', 1)).toBe(1);
  expect(j.fiche.sac.taille).toBe('besace');
  expect(j.fiche.sac.cases.length).toBe(12);
}, 30_000);

// ─── v0.6 : l'ardoise, la maison, la place ───
import { avancer } from '../src/sim/monde';
import { couchageIci, dormir, heuresProposees, lireArdoise, livrerJoueur, maisonIci, prendreSurArdoise, recolteIci as recolteAvecPlace } from '../src/sim/joueur';
import { ajouter as ajouterObjet } from '../src/sim/objets';
import { lireHeure } from '../src/sim/temps';
import { maisonA } from '../src/sim/societe';

/** L'intendant des plaines est à la taverne (24/12 : c'est lui qui encaisse à la louée). */
const intendantALaTaverne = (m: ReturnType<typeof creerMonde>) => { const h = m.habitants.find((x) => x.p.role === 'intendant' && x.p.royaume === 'plaines')!, t = m.societe.placeur.taverne('plaines')!; h.x = t.x; h.y = t.y; };

it("à la louée : acheter une maison libre, puis y dormir jusqu'au matin", () => {
  const m = creerMonde(), j = m.joueur;
  m.horloge.t = (7.5 / 24) * REGLAGES.dureeJournee;
  j.fiche.bourse = 20000; intendantALaTaverne(m);
  const a = lireArdoise(m, 'plaines').annonces.find((x) => x.sorte === 'maison')!;
  expect(a).toBeTruthy();
  expect(prendreSurArdoise(m, a)).toContain('Tu achètes');
  const ma = maisonA(m.societe, 'joueur')!;
  expect(ma.id).toBe(a.maison!.id);
  const b = m.terrain.batiments.find((x) => x.ref === ma.id)!;
  j.x = b.porte[0]; j.y = b.porte[1];
  expect(maisonIci(m)).toBe(ma.nom);
  m.horloge.t = (20 / 24) * REGLAGES.dureeJournee;
  // (Décidé, 24/12 : on choisit ses heures ; le panneau propose de quoi être reposé : de 10 à 100, 8 h, donc 4 h du matin.)
  j.fiche.fatigue = 10;
  expect(couchageIci(m).lit).toBe('maison');
  expect(heuresProposees(m, couchageIci(m))).toBe(8);
  expect(dormir(m, couchageIci(m), 8)).toBe('');
  for (let k = 0; k < 2000 && j.dort; k++) avancer(m, 0.1, 0, 0);
  expect(j.dort).toBe(false);
  expect(j.fiche.fatigue).toBeCloseTo(100, 0);
  const { jour, heure } = lireHeure(m.horloge);
  expect(jour).toBe(2);
  expect(heure).toBeCloseTo(4, 0);
  // Se lever avant l'heure (Échap).
  dormir(m, couchageIci(m), 5); avancer(m, 0.1, 1, 0);
  expect(j.dort).toBe(true); // bouger ne réveille pas
  interrompre(m);
  expect(j.dort).toBe(false);
}, 60_000);

it("à la louée : prendre une commande, puis la livrer (payée à la livraison)", () => {
  const m = creerMonde(), j = m.joueur, ar = m.societe.ardoise;
  const moulin = m.economie.boutiques.find((b) => b.id === 'moulin_1')!;
  // (L'or de la commande est mis de côté, comme quand une boutique l'écrit.)
  moulin.caisse -= 15; moulin.reserve = (moulin.reserve ?? 0) + 15;
  ar.commandes.push({ id: 99, royaume: 'plaines', boutique: moulin, objet: 'ble', n: 5, prixUnite: 3, echeance: 3, preneur: null, retours: 0, raison: '', reserve: 15 });
  m.horloge.t = (7.5 / 24) * REGLAGES.dureeJournee;
  const c = lireArdoise(m, 'plaines').commandes.find((x) => x.id === 99)!;
  expect(prendreSurArdoise(m, c)).toContain('Tu prends la commande');
  m.horloge.t = (10 / 24) * REGLAGES.dureeJournee;
  ajouterObjet(j.fiche.sac, 'ble', 5);
  const avant = j.fiche.bourse;
  expect(livrerJoueur(m, c)).toBe(5);
  expect(j.fiche.bourse).toBe(avant + 15);
  expect(ar.commandes.includes(c)).toBe(false);
}, 60_000);

it("à la louée : prendre un champ libre, puis y récolter du blé", () => {
  const m = creerMonde(), j = m.joueur;
  const pl = m.societe.places.find((p) => p.role === 'fermier')!;
  pl.titulaire = null; pl.libreDepuis = 1;
  m.horloge.t = (7.5 / 24) * REGLAGES.dureeJournee;
  j.fiche.bourse = 1000; intendantALaTaverne(m);
  const a = lireArdoise(m, 'plaines').annonces.find((x) => x.place === pl)!;
  expect(prendreSurArdoise(m, a)).toContain('Tu prends');
  expect(j.fiche.bourse).toBe(1000 - REGLAGES.vie.prixPlace);
  j.x = j.place!.point[0]; j.y = j.place!.point[1];
  expect(recolteAvecPlace(m)).toBe('ble');
}, 60_000);
