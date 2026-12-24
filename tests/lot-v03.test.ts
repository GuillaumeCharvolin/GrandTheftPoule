// La fin de la v0.3 (24/12) : parler à un vendeur ne lui fait pas perdre son comptoir ; agrandir sa maison comme un PNJ ; la saisie, une règle pour tous.
import { expect, it } from 'vitest';
import { avancer, creerMonde, unPas, type Monde } from '../src/sim/monde';
import { REGLAGES } from '../src/sim/reglages';
import { ecouter, finEcoute, garderEcoute } from '../src/sim/dialogue';
import { ouverte } from '../src/sim/economie';
import { ici } from '../src/sim/ici';
import { ajouter, compter } from '../src/sim/objets';
import { arreter, saisir } from '../src/sim/loi';
import { estGarde } from '../src/sim/capacites';
import { SCENARIOS } from '../src/sim/scenarios';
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
