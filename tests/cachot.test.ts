// Le temps qui file et le cachot (décidé, 22/12) : assommé par un garde, porté au cachot ; la saisie en arrivant ; le réveil dans la
// cellule, qu'on ne quitte pas avant le matin ; les PNJ arrêtés y sont aussi, et l'on s'y parle ; l'escorte qui tombe libère.
import { expect, it } from 'vitest';
import { avancer, creerMonde, interrompre, unPas } from '../src/sim/monde';
import { REGLAGES } from '../src/sim/reglages';
import { arreter, cachot } from '../src/sim/loi';
import { cachotDe, enCellule } from '../src/sim/cachot';
import { ici } from '../src/sim/ici';
import { interditAuJoueur, attendre } from '../src/sim/joueur';
import { joueurPresent } from '../src/sim/joueur';
import { ajouter } from '../src/sim/objets';
import { jusqua } from '../src/sim/scenarios';
import { lireHeure } from '../src/sim/temps';

const respirer = () => new Promise((r) => setTimeout(r, 0));
const D = REGLAGES.dureeJournee;

it('arrêté par un garde : emmené à pied, la saisie au cachot, la cellule jusqu’au matin, un PNJ arrêté y est aussi', async () => {
  const m = creerMonde();
  jusqua(m, 1, 12);
  const gardes = m.habitants.filter((h) => !h.fiche.mort && h.p.role === 'garde' && h.p.royaume === 'plaines');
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
  const c = cachotDe(m, 'plaines');
  expect(interditAuJoueur(m)(c[0] + REGLAGES.loi.cellule + 0.3, c[1])).toBe(true);
  expect(joueurPresent(m).parle).toBe(true);
  // (Le voleur, une fois revenu à lui, dans la cellule.)
  for (let k = 0; k < D / 4 && v.fiche.koJusqua !== null && m.horloge.t < v.fiche.koJusqua; k++) unPas(m, 1);
  for (let k = 0; k < 200; k++) unPas(m, 1);
  m.joueur.x = v.x + 0.15; m.joueur.y = v.y; m.joueur.regard = [-1, 0];
  expect(ici(m).e?.sorte).toBe('parler');
  // Attendre sa sortie : le matin, libre.
  attendre(m, 'sortie');
  for (let k = 0; k < 40000 && m.joueur.fiche.prisonnier; k++) { avancer(m, 1, 0, 0); if (k % 500 === 0) await respirer(); }
  expect(m.joueur.fiche.prisonnier).toBeFalsy();
  expect(Math.floor(lireHeure(m.horloge).heure)).toBe(REGLAGES.loi.sortieCachot);
}, 120_000);

it('assommé par un garde : porté (inconscient jusqu’au cachot), réveillé dans la cellule ; l’escorte qui tombe libère', async () => {
  const m = creerMonde();
  jusqua(m, 1, 12);
  const g = m.habitants.find((h) => !h.fiche.mort && h.p.role === 'garde' && h.p.royaume === 'plaines')!;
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
  const g2 = m2.habitants.find((h) => !h.fiche.mort && h.p.role === 'garde' && h.p.royaume === 'plaines')!;
  m2.joueur.fiche.bourse = 30;
  cachot(m2, 'plaines', g2);
  g2.fiche.mort = true;
  unPas(m2, 1);
  expect(m2.joueur.fiche.prisonnier).toBeFalsy();
  expect(m2.joueur.fiche.bourse).toBe(30);
}, 120_000);

it('éveillé, le temps file à ×3 et bouger arrête : crocheter raté, fabriquer rendu', () => {
  const m = creerMonde();
  jusqua(m, 1, 10);
  attendre(m, 19);
  expect(m.joueur.occupeJusqua).not.toBeNull();
  const t0 = m.horloge.t;
  avancer(m, 1, 0, 0);
  expect(m.horloge.t - t0).toBeCloseTo(REGLAGES.vie.vitesseEveille, 0);
  avancer(m, 0.1, 1, 0);
  expect(m.joueur.occupeJusqua).toBeNull();
  // Crocheter, interrompu : la porte reste fermée.
  m.joueur.occupeJusqua = m.horloge.t + 50; m.joueur.crochete = 'maison_x'; (m.joueur.crochetees ??= {}).maison_x = m.horloge.t + 999;
  expect(interrompre(m)).toContain('la porte reste fermée');
  expect(m.joueur.crochetees.maison_x).toBeUndefined();
});

it('fuir une sommation : le garde poursuit, il ne somme plus en boucle (bug du 22/12)', async () => {
  const { fuir } = await import('../src/sim/loi');
  const m = creerMonde();
  jusqua(m, 1, 10);
  const g = m.habitants.find((h) => !h.fiche.mort && h.p.role === 'garde' && h.p.royaume === 'plaines' && h.p.grade === 'garde')!;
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
