// Le temps qui file et le cachot (décidé, 22/12) : assommé par un garde, porté au cachot ; la saisie en arrivant ; le réveil dans la
// cellule, qu'on ne quitte pas avant le matin ; les PNJ arrêtés y sont aussi, et l'on s'y parle ; l'escorte qui tombe libère.
import { estGarde, estBandit } from '../src/sim/capacites';
import { lent } from './lent';
import { expect, it } from 'vitest';
import { avancer, creerMonde, interrompre, unPas } from '../src/sim/monde';
import { REGLAGES } from '../src/sim/reglages';
import { arreter, cachot, temoins } from '../src/sim/loi';
import { celluleDe, enCellule } from '../src/sim/cachot';
import { ici } from '../src/sim/ici';
import { interditAuJoueur, couchageIci, dormir, heuresProposees, prevoirSommeil } from '../src/sim/joueur';
import { joueurPresent } from '../src/sim/joueur';
import { ajouter, compter, retirer } from '../src/sim/objets';
import { auCran, commencerSerrure, pousserGoupille } from '../src/sim/geste';
import { dansRect } from '../src/sim/caserne';
import { jusqua } from '../src/sim/scenarios';
import { lireHeure } from '../src/sim/temps';

const respirer = () => new Promise((r) => setTimeout(r, 0));
const D = REGLAGES.dureeJournee;

lent('arrêté par un garde : emmené à pied, la saisie au cachot, la cellule jusqu’au matin, un PNJ arrêté y est aussi', async () => {
  const m = creerMonde();
  jusqua(m, 1, 12);
  const gardes = m.habitants.filter((h) => !h.fiche.mort && estGarde(h.p) && h.p.royaume === 'plaines');
  const [g, g2] = gardes;
  m.joueur.x = g.x + 0.2; m.joueur.y = g.y;
  m.joueur.fiche.bourse = 40; ajouter(m.joueur.fiche.sac, 'pain', 2);
  // Un PNJ arrêté (un voleur) : porté au cachot par un autre garde.
  const v = m.habitants.find((h) => !h.fiche.mort && h.p.role === 'journalier')!;
  v.x = g2.x + 0.2; v.y = g2.y; v.fiche.etoiles.plaines = 1;
  arreter(m, g2, v, 'plaines');
  expect(v.fiche.prisonnier?.escorte).toBe(g2.p.id);
  cachot(m, 'plaines', g);
  expect(m.joueur.fiche.prisonnier?.escorte).toBe(g.p.id);
  expect(m.joueur.fiche.bourse).toBe(40); // rien de pris en route
  for (let k = 0; k < D / 2 && (!enCellule(m) || v.fiche.prisonnier?.escorte); k++) { unPas(m, 1); if (k % 100 === 0) await respirer(); }
  expect(enCellule(m)).toBe(true);
  expect(v.fiche.prisonnier && !v.fiche.prisonnier.escorte).toBe(true);
  expect(m.joueur.fiche.bourse).toBe(0);
  // Dans la cellule : on n'en sort pas ; on peut parler au voleur (un prisonnier parle).
  const c = celluleDe(m, 'plaines');
  expect(dansRect(c, m.joueur.x, m.joueur.y)).toBe(true);
  expect(interditAuJoueur(m)(c.x0 - 0.2, (c.y0 + c.y1) / 2)).toBe(true);
  expect(joueurPresent(m).parle).toBe(true);
  // (Le voleur, une fois revenu à lui, dans la cellule.)
  for (let k = 0; k < D / 4 && v.fiche.koJusqua !== null && m.horloge.t < v.fiche.koJusqua; k++) unPas(m, 1);
  for (let k = 0; k < 200; k++) unPas(m, 1);
  m.joueur.x = v.x + 0.15; m.joueur.y = v.y; m.joueur.regard = [-1, 0];
  expect(ici(m).e?.sorte).toBe('parler');
  // Dormir jusqu'à sa sortie (ce que le panneau propose) : le matin, libre, réveillé.
  dormir(m, couchageIci(m), heuresProposees(m, couchageIci(m)));
  for (let k = 0; k < 40000 && m.joueur.fiche.prisonnier; k++) { avancer(m, 1, 0, 0); if (k % 500 === 0) await respirer(); }
  expect(m.joueur.fiche.prisonnier).toBeFalsy();
  expect(m.joueur.dort).toBe(false);
  expect(Math.floor(lireHeure(m.horloge).heure)).toBe(REGLAGES.loi.sortieCachot);
}, 120_000);

it('assommé par un garde : porté (inconscient jusqu’au cachot), réveillé dans la cellule ; l’escorte qui tombe libère', async () => {
  const m = creerMonde();
  jusqua(m, 1, 12);
  const g = m.habitants.find((h) => !h.fiche.mort && estGarde(h.p) && h.p.royaume === 'plaines')!;
  m.joueur.x = g.x + 0.2; m.joueur.y = g.y;
  m.joueur.fiche.pv = 0; m.joueur.fiche.koJusqua = m.horloge.t + 1; // il tombe (une seconde : le portage le garde inconscient)
  cachot(m, 'plaines', g);
  for (let k = 0; k < 30; k++) unPas(m, 1);
  expect(m.joueur.fiche.koJusqua).not.toBeNull();
  for (let k = 0; k < D / 2 && !enCellule(m); k++) { avancer(m, 0.05, 0, 0); if (k % 200 === 0) await respirer(); }
  expect(enCellule(m)).toBe(true);
  for (let k = 0; k < 400 && m.joueur.fiche.koJusqua !== null; k++) avancer(m, 0.05, 0, 0);
  expect(m.joueur.fiche.koJusqua).toBeNull();
  expect(enCellule(m)).toBe(true);
  // Une autre fois, l'escorte tombe en route : libre, et l'on garde ce qu'on porte.
  const m2 = creerMonde();
  jusqua(m2, 1, 12);
  const g2 = m2.habitants.find((h) => !h.fiche.mort && estGarde(h.p) && h.p.royaume === 'plaines')!;
  m2.joueur.fiche.bourse = 30;
  cachot(m2, 'plaines', g2);
  g2.fiche.mort = true;
  unPas(m2, 1);
  expect(m2.joueur.fiche.prisonnier).toBeFalsy();
  expect(m2.joueur.fiche.bourse).toBe(30);
}, 120_000);

it('éveillé, le temps est normal ; un geste avance, lâcher ou bouger l’arrête : crocheter raté, fabriquer rendu', () => {
  const m = creerMonde(), j = m.joueur;
  jusqua(m, 1, 10);
  const t0 = m.horloge.t;
  avancer(m, 1, 0, 0);
  expect(m.horloge.t - t0).toBeCloseTo(1, 3);
  // La serrure : trois goupilles, et la porte s'ouvre ; à côté, la dernière retombe ; interrompue, elle reste fermée.
  const auBonMoment = (vrai: boolean) => { for (let k = 0; k < 200 && auCran(j.geste!.serrure!) !== vrai; k++) avancer(m, 0.05, 0, 0); };
  commencerSerrure(m, 'maison_x');
  auBonMoment(true); pousserGoupille(m);
  expect(j.geste!.serrure!.poussees).toBe(1);
  auBonMoment(false);
  expect(pousserGoupille(m)).toContain('Clac');
  expect(j.geste!.serrure!.poussees).toBe(0);
  expect(interrompre(m)).toContain('la porte reste fermée');
  expect(j.crochetees?.maison_x).toBeUndefined();
  commencerSerrure(m, 'maison_x');
  for (let k = 0; k < 3; k++) { auBonMoment(true); pousserGoupille(m); }
  expect(j.geste).toBeNull();
  expect(j.crochetees!.maison_x).toBeGreaterThan(m.horloge.t);
  // Quelqu'un qui arrive pendant ce temps le voit, et le dénonce.
  commencerSerrure(m, 'maison_x');
  const h = m.habitants.find((x) => { j.x = x.x + 0.3; j.y = x.y; return !estBandit(x.p) && temoins(m, [j.x, j.y], new Set(['joueur'])).includes(x); });
  expect(h).toBeDefined();
  const crimes = m.societe.loi.stats.vus;
  avancer(m, 1, 0, 0);
  expect(j.geste!.serrure!.vu).toBe(true);
  expect(m.societe.loi.stats.vus).toBeGreaterThan(crimes);
  j.geste = null;
  // Fabriquer : bouger rend les matières.
  ajouter(j.fiche.sac, 'buche', 1); const avant = compter(j.fiche.sac, 'buche'); retirer(j.fiche.sac, 'buche', 1);
  j.geste = { sorte: 'fabrique', fait: 0.5, tenu: false, gain: 0, dit: '', id: 'pain', entrees: { buche: 1 }, heures: 4 };
  avancer(m, 0.1, 1, 0);
  expect(j.geste).toBeNull();
  expect(compter(j.fiche.sac, 'buche')).toBe(avant);
});

it('dormir : les heures choisies, le repos annoncé est celui qu’on a, jamais plus que l’endroit ne permet', () => {
  const m = creerMonde(), j = m.joueur;
  jusqua(m, 1, 12);
  j.fiche.fatigue = 20;
  const c = couchageIci(m), n = heuresProposees(m, c);
  expect(c.lit).toBe('terre');
  const p = prevoirSommeil(m, c, n), long = prevoirSommeil(m, c, n + 5);
  expect(p.apres).toBe(REGLAGES.fatigue.parTerre);
  expect(long.apres).toBe(p.apres);
  expect(prevoirSommeil(m, c, n - 1).apres).toBeLessThan(p.apres);
  // On dort plus longtemps qu'il ne faut : le temps passe, on se réveille à l'heure dite.
  expect(dormir(m, c, n + 5)).toBe('');
  for (let k = 0; k < 5000 && j.dort; k++) avancer(m, 0.05, 0, 0);
  expect(j.dort).toBe(false);
  expect(Math.abs(m.horloge.t - long.reveil)).toBeLessThan(2);
  expect(j.fiche.fatigue).toBeCloseTo(p.apres, 0);
}, 60_000);

it('fuir une sommation : le garde poursuit, il ne somme plus en boucle (bug du 22/12)', async () => {
  const { fuir } = await import('../src/sim/loi');
  const m = creerMonde();
  jusqua(m, 1, 10);
  const g = m.habitants.find((h) => !h.fiche.mort && h.p.royaume === 'plaines' && h.p.role === 'garde')!;
  m.joueur.fiche.etoiles.plaines = 1; m.joueur.fiche.fauteLe.plaines = 1;
  m.joueur.x = g.x + 1.2; m.joueur.y = g.y; g.regard = [1, 0]; g.chemin = [];
  for (let k = 0; k < 2000 && !m.sommation; k++) unPas(m, 1);
  expect(m.sommation).toBeTruthy();
  fuir(m);
  expect(g.vie.reaction?.sorte).toBe('combat'); // il le poursuit
  let encore = 0;
  for (let k = 0; k < 300; k++) { unPas(m, 1); if (m.sommation) { encore++; break; } }
  expect(encore).toBe(0); // (ensuite, il le rattrape et l'assomme, ou le perd de vue)
});
