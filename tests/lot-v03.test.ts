// La fin de la v0.3 (24/12) : parler à un vendeur ne lui fait pas perdre son comptoir ; agrandir sa maison comme un PNJ ; la saisie, une règle pour tous.
import { expect, it } from 'vitest';
import { avancer, creerMonde, unPas, type Monde } from '../src/sim/monde';
import { REGLAGES } from '../src/sim/reglages';
import { ecouter, finEcoute, garderEcoute, parler } from '../src/sim/dialogue';
import { ouverte, partDe } from '../src/sim/economie';
import { saBoutique } from '../src/sim/propriete';
import { choisitLeJoueur, choisitSeul, donnerPlaceAuJoueur, louee, notePour, perdreSaPlace, quiChoisit, quitterSaPlace } from '../src/sim/societe/places';
import { empechement, lireArdoise, prendreSurArdoise } from '../src/sim/joueur';
import { dePersonne, poserDans } from '../src/sim/contenants';
import { ici } from '../src/sim/ici';
import { ajouter, compter, nouveauSac } from '../src/sim/objets';
import { arreter, saisir } from '../src/sim/loi';
import { estCapitaine, estGarde } from '../src/sim/capacites';
import { SCENARIOS } from '../src/sim/scenarios';
import { acte, avisDe } from '../src/sim/relations';
import { personne } from '../src/sim/societe';
import { moi, ouPoserSonEtal, poserSonEtal, replierSonEtal, sonEtal } from '../src/sim/joueur';
import { peserSonEtal } from '../src/sim/marchands';
import { tombesDuRoyaume } from '../src/sim/societe/pouvoir';

const D = REGLAGES.dureeJournee, jusqua = (m: Monde, jour: number, h: number) => { while (m.horloge.t < (jour - 1 + h / 24) * D) unPas(m, 1); };

it('parler à celui qui tient la boutique : il garde son comptoir, elle reste ouverte, son collègue reste à l’établi', () => {
  const m = creerMonde();
  jusqua(m, 1, 10);
  const b = m.economie.boutiques.find((x) => { const la = x.tenanciers.filter((h) => h.poste && !h.chemin.length); return la.length >= 2 && la.some((h) => h.poste!.i === 0) && !x.armurerie; })!;
  const v = b.tenanciers.find((h) => h.poste?.i === 0)!, autres = b.tenanciers.filter((h) => h !== v && h.poste);
  m.joueur.x = v.x + 0.3; m.joueur.y = v.y;
  for (let fois = 0; fois < 3; fois++) {
    expect(ecouter(m, v)).toBeNull();
    for (let k = 0; k < 20; k++) { avancer(m, 0.25, 0, 0); expect(garderEcoute(m, v)).toBeNull(); expect(ouverte(b)).toBe(true); expect(v.poste?.i).toBe(0); }
    finEcoute(v);
    for (let k = 0; k < 8; k++) avancer(m, 0.25, 0, 0);
    expect(v.intention?.sorte).toBe('comptoir');
    for (const a of autres) expect(a.poste?.i).not.toBe(0);
  }
});

it('le joueur fait agrandir sa maison, chez lui : le même chantier qu’un PNJ ; fini, elle a grandi et le reste est au coffre', () => {
  const m = creerMonde(), s = SCENARIOS.find((x) => x.id === 'agrandir-maison')!, id = s.preparer(m) as string;
  const ma = m.societe.maisons.find((x) => x.id === id)!, stade = ma.stade, e = ici(m).e;
  if (e?.sorte !== 'ouvrir') throw new Error('pas de coffre');
  const a = e.c.agrandir!()!, bourse = m.joueur.fiche.bourse;
  m.joueur.fiche.bourse = a.prix - 1; expect(e.c.agrandir!()!.raison).toContain('manque'); m.joueur.fiche.bourse = bourse;
  a.faire();
  const c = m.societe.chantiers.liste.find((x) => x.maison === id)!;
  expect(c.payeur).toBe('joueur'); expect(m.joueur.fiche.bourse).toBe(bourse - a.prix); expect(c.boutique.caisse).toBe(a.prix);
  expect(e.c.agrandir!()!.raison).toContain('en cours');
  c.matieres = {}; c.heures = 0;
  for (let k = 0; k < D / 12 && m.societe.chantiers.liste.includes(c); k++) unPas(m, 1);
  expect(ma.stade).toBe(stade + 1);
  expect(m.economie.depots.liste.find((d) => d.maison === id)!.bourse).toBe(a.prix);
});

it('la saisie : l’or et ce qui est en trop, jamais l’essentiel ; la même règle pour un PNJ et pour le joueur', () => {
  const m = creerMonde();
  jusqua(m, 1, 10);
  const v = m.habitants.find((h) => h.p.role === 'fermier' && h.p.royaume === 'plaines')!, g = m.habitants.find((h) => estGarde(h.p) && h.p.royaume === 'plaines')!;
  for (const f of [v.fiche, m.joueur.fiche]) { f.sac.cases.fill(null); f.traits.length = 0; f.bourse = 60; ajouter(f.sac, 'pain', 2); ajouter(f.sac, 'arme', 1); ajouter(f.sac, 'buche', 4); }
  v.vie.commande = null; v.eco.pour = undefined;
  arreter(m, g, v, 'plaines');
  expect(v.fiche.bourse).toBe(60); // (rien en route)
  for (let k = 0; k < D && v.fiche.prisonnier?.escorte; k++) unPas(m, 1);
  expect(v.fiche.prisonnier && !v.fiche.prisonnier.escorte).toBe(true);
  expect(v.fiche.bourse).toBe(0); expect(compter(v.fiche.sac, 'buche')).toBe(0); expect(compter(v.fiche.sac, 'arme')).toBe(1);
  const coffre = m.economie.depots.liste.find((d) => d.maison === 'saisies_plaines')!;
  expect(compter(coffre.sac, 'buche')).toBe(4);
  // Le joueur, sans garde PNJ : l'or va au coffre des saisies (pas au trésor à distance), et l'intendant va le chercher.
  const tresor = m.economie.tresors.plaines;
  saisir(m, 'plaines');
  expect(m.joueur.fiche.bourse).toBe(0); expect(compter(m.joueur.fiche.sac, 'pain')).toBe(2); expect(compter(m.joueur.fiche.sac, 'arme')).toBe(1);
  expect(compter(coffre.sac, 'buche')).toBe(8); expect(coffre.bourse).toBe(60); expect(m.economie.tresors.plaines).toBe(tresor);
  const int = m.habitants.find((h) => h.p.role === 'intendant' && h.p.royaume === 'plaines')!;
  int.vie.mission = null; int.vie.reaction = null; int.x = coffre.point[0]; int.y = coffre.point[1]; coffre.vaChercher = int.p.id;
  tombesDuRoyaume(m.societe, m.habitants, m.economie, m.horloge);
  expect(coffre.bourse).toBe(0); expect(int.eco.pour?.tresor_plaines ?? 0).toBeGreaterThanOrEqual(60); expect(coffre.proprietaire).toBe('royaume:plaines');
});

it('sans une heure travaillée, la part de la caisse est de 0 (pas NaN) ; un garde n’est le collègue d’aucune boutique', () => {
  const m = creerMonde(), b = m.economie.boutiques.find((x) => x.heures && !x.armurerie)!;
  b.heures = { [b.tenanciers[0].p.id]: 3 }; b.caisse = 200;
  expect(partDe(b, 'joueur')).toBe(0);
  for (const pl of m.societe.places.filter((p) => p.role === 'garde')) { donnerPlaceAuJoueur(m.societe, pl); expect(saBoutique(m)).toBeNull(); }
});

it('devenir garde des plaines : le capitaine te préfère nettement (parler, donner, lui tenir compagnie), et la louée te donne la place', () => {
  const m = creerMonde(), j = m.joueur, cap = m.habitants.find((h) => estCapitaine(h.p) && h.p.royaume === 'plaines')!;
  ajouter(j.fiche.sac, 'arme', 1);
  const offre = () => lireArdoise(m, 'plaines').annonces.find((a) => a.place?.role === 'garde')!;
  jusqua(m, 1, 7.1); expect(empechement(m, offre())).toContain('préfère garder');
  for (let jour = 1; jour <= 3; jour++) {
    jusqua(m, jour, 10); parler(m, cap); j.fiche.bourse = 20; poserDans(m, dePersonne(m, cap), 'oeufs', 20);
    for (let k = 0; k < 200; k++) { j.fiche.faim = 90; j.x = cap.x + 0.15; j.y = cap.y; avancer(m, 0.5, 0, 0); }
  }
  jusqua(m, 4, 7.1); expect(empechement(m, offre())).toBeNull();
  prendreSurArdoise(m, offre()); expect(j.place?.place.role).toBe('garde');
});

it('être remplacé, pour tous les métiers : le tavernier choisit ; il ne se remplace pas lui-même ; qui perd sa place d’étal n’a plus d’étal', () => {
  const m = creerMonde();
  jusqua(m, 2, 7.1);
  const roles = lireArdoise(m, 'plaines').annonces.filter((a) => a.tenue).map((a) => a.place!.role);
  expect(roles).toContain('fermier'); expect(roles).toContain('garde');
  for (const pl of m.societe.places.filter((p) => p.titulaire && !p.camp)) expect(quiChoisit(m.societe, m.habitants, pl).some((h) => h.p.id === pl.titulaire)).toBe(false);
  // Une place tenue de marchand : le joueur la prend, puis on le remplace : plus d'étal à lui.
  const pl = m.societe.places.find((p) => p.role === 'marchand' && p.royaume === 'plaines')!, h = m.habitants.find((x) => x.p.id === pl.titulaire);
  if (h) quitterSaPlace(m.societe, m.habitants, m.economie, m.horloge, h, 'test');
  donnerPlaceAuJoueur(m.societe, pl); { const q = m.economie.placesDeMarche.plaines!; m.joueur.x = q[0] + 0.4; m.joueur.y = q[1] + 1.3; } poserSonEtal(m); for (let k = 0; k < 60; k++) unPas(m, 1);
  expect(m.economie.boutiques.some((b) => b.etalDuJoueur)).toBe(true);
  perdreSaPlace(m.societe, m.habitants, m.economie, m.horloge, pl, 'remplacé'); for (let k = 0; k < 60; k++) unPas(m, 1);
  expect(m.joueur.place).toBeNull(); expect(m.economie.boutiques.some((b) => b.etalDuJoueur)).toBe(false);
});

it('deux taverniers choisissent ensemble (l’avis moyen) ; le joueur tavernier aussi ; sans tavernier, le village vote', () => {
  const m = creerMonde(), soc = m.societe, R = soc.relations;
  jusqua(m, 1, 8.5);
  const champ = soc.places.find((p) => p.role === 'fermier' && p.royaume === 'plaines')!, eux = quiChoisit(soc, m.habitants, champ);
  expect(eux.length).toBe(2);
  m.joueur.fiche.traits.length = 0;
  acte(R, personne(eux[0]), moi(m), 30, 'test'); const un = notePour(soc, m.habitants, champ, 'joueur');
  acte(R, personne(eux[1]), moi(m), 30, 'test'); const deux = notePour(soc, m.habitants, champ, 'joueur');
  expect(deux).toBeGreaterThan(un + 0.5);
  expect(deux).toBeCloseTo((avisDe(R, eux[0].p.id, 'joueur') + avisDe(R, eux[1].p.id, 'joueur')) / 2 / REGLAGES.relations.paliers.ami);
  // L'un choisit pour la place de l'autre.
  const saPlace = soc.places.find((p) => p.titulaire === eux[0].p.id)!;
  expect(quiChoisit(soc, m.habitants, saPlace).map((h) => h.p.id)).toEqual([eux[1].p.id]);
  // Le joueur à la place d'un tavernier : il choisit, avec son collègue.
  quitterSaPlace(soc, m.habitants, m.economie, m.horloge, eux[0], 'test'); donnerPlaceAuJoueur(soc, saPlace);
  expect(choisitLeJoueur(soc, champ)).toBe(true); expect(choisitSeul(soc, champ)).toBe(false);
  // Plus aucun tavernier : le village vote, et le plus apprécié prend la taverne à la louée.
  perdreSaPlace(soc, m.habitants, m.economie, m.horloge, saPlace, 'test'); quitterSaPlace(soc, m.habitants, m.economie, m.horloge, eux[1], 'test');
  const j = m.habitants.filter((h) => !h.fiche.mort && h.p.role === 'journalier' && h.p.royaume === 'plaines'), aime = j.find((h) => !eux.includes(h))!;
  for (const h of m.habitants) if (!h.fiche.mort && h.p.royaume === 'plaines' && h !== aime) acte(R, personne(h), personne(aime), 100, 'test');
  const jour = Math.floor(m.horloge.t / D) + 1, int = m.habitants.find((h) => h.p.role === 'intendant' && h.p.royaume === 'plaines')!, tav = soc.placeur.taverne('plaines')!;
  for (const h of j) { h.vie.louee = jour; h.fiche.bourse = 200; } int.x = tav.x; int.y = tav.y; int.vie.mission = null; int.vie.reaction = null;
  for (const p of soc.places) if (!p.titulaire && p.role !== 'tavernier') p.titulaire = 'personne';
  louee(soc, m.habitants, m.economie, m.horloge);
  expect(aime.p.role).toBe('tavernier');
  expect(soc.loi.journal.concat(soc.journal ?? []).some((x) => x.includes('le village'))).toBe(true);
});

it('l’étal du joueur : posé où il veut, ouvert quand il s’y tient ; il se replie si tout tient dans le sac', () => {
  const m = creerMonde(), s = SCENARIOS.find((x) => x.id === 'etal-joueur')!;
  s.preparer(m);
  expect(ouPoserSonEtal(m)).toBe('plaines');
  poserSonEtal(m);
  const b = sonEtal(m)!;
  avancer(m, 0.5, 0, 0);
  expect(ouverte(b)).toBe(true);
  expect(ici(m).e).toMatchObject({ sorte: 'ouvrir' });
  // Trop de marchandise : il ne se replie pas (rien ne se perd).
  b.stock.pierre = 400;
  replierSonEtal(m);
  expect(sonEtal(m)).toBe(b);
  b.stock.pierre = 0; b.stock.pain = 3;
  const avant = compter(m.joueur.fiche.sac, 'pain');
  replierSonEtal(m);
  expect(sonEtal(m)).toBeUndefined();
  expect(compter(m.joueur.fiche.sac, 'pain')).toBe(avant + 3);
  // Ailleurs : la place d'un autre royaume lui va aussi ; loin d'un marché, non.
  { const q = m.economie.placesDeMarche.montagnes!; m.joueur.x = q[0] + 0.4; m.joueur.y = q[1] + 1.3; }
  poserSonEtal(m);
  expect(sonEtal(m)?.royaume).toBe('montagnes');
  m.joueur.x += 5; avancer(m, 0.5, 0, 0);
  expect(ouverte(sonEtal(m)!)).toBe(false);
});

it('un marchand à son étal part s’il gagnerait plus ailleurs, avec toute sa marchandise ; sinon il reste', () => {
  const m = creerMonde();
  jusqua(m, 1, 10);
  const h = m.habitants.find((x) => x.p.id === 'perrine_troquet')!, eco = m.economie, b = eco.boutiques.find((x) => x.proprio === h)!;
  eco.affaires = { plaines: { jour: 0, heures: 0, parHeure: 1000 } };
  peserSonEtal(eco, m.habitants, h, m.navigation, 50, 9);
  expect(eco.boutiques).toContain(b);
  eco.affaires = { plaines: { jour: 0, heures: 0, parHeure: 0 }, montagnes: { jour: 0, heures: 0, parHeure: 1000 } };
  h.fiche.sac = nouveauSac('sac_marchand');
  b.stock = { buche: 12, farine: 7 };
  peserSonEtal(eco, m.habitants, h, m.navigation, 51, 9);
  expect(eco.boutiques).not.toContain(b);
  expect(h.eco.vers).toBe('montagnes');
  expect([compter(h.fiche.sac, 'buche'), compter(h.fiche.sac, 'farine')]).toEqual([12, 7]);
});
