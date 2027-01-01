// Voir et être vu (après les tests de la V1, comme le MVP) : un PNJ voit un cercle devant lui, rien dans son dos ;
// on vole de dos ; ceux qui regardent sont témoins.
import { expect, it } from 'vitest';
import { creerMonde } from '../src/sim/monde';
import { pnjVoit } from '../src/sim/vue';
import { voler } from '../src/sim/loi';
import { surLaCible } from '../src/sim/joueur';
import { REGLAGES } from '../src/sim/reglages';

it('un PNJ voit devant lui, pas dans son dos ; on vole de dos, pas de face ; les autres sont témoins', () => {
  const m = creerMonde();
  m.horloge.t = REGLAGES.dureeJournee * (12 / 24); // midi : la portée normale
  // Sur la plage du départ, personne autour.
  const [a, b, ...autres] = m.habitants;
  for (const o of autres) { o.x = 0; o.y = 0; }
  a.x = 81.4; a.y = 83; a.regard = [1, 0]; a.intention = null; b.x = 0; b.y = 0;
  const d = REGLAGES.portee.normale;
  expect(pnjVoit(m, a, a.x + d * 0.8, a.y)).toBe(true); // devant
  expect(pnjVoit(m, a, a.x - 0.3, a.y)).toBe(false); // dans le dos
  expect(pnjVoit(m, a, a.x + d * 1.2, a.y)).toBe(false); // trop loin
  // Le joueur de face : pas de vol.
  a.fiche.bourse = 100;
  m.joueur.x = a.x + 0.2; m.joueur.y = a.y; m.joueur.regard = [-1, 0];
  expect(voler(m)).toContain('te voit venir');
  expect(a.fiche.bourse).toBe(100);
  // De dos : le vol passe, et personne ne le voit.
  m.joueur.x = a.x - 0.2; m.joueur.regard = [1, 0];
  expect(surLaCible(m)?.touches.join(' ')).toContain('V voler sa bourse');
  expect(voler(m)).toContain('Personne');
  expect(a.fiche.bourse).toBeLessThan(100);
  // Avec un témoin qui regarde le joueur : il est vu.
  b.x = m.joueur.x - 1; b.y = m.joueur.y; b.regard = [1, 0]; b.intention = null;
  expect(surLaCible(m)?.temoins.map((x) => x.p.id)).toContain(b.p.id);
  voler(m);
  expect(m.societe.loi.temoinsDuJoueur).toContain(b.p.id);
}, 30_000);
