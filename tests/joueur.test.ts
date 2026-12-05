// Le joueur (v0.5) : le naufragé sans rien ramasse du bois à la main, le vend au marché, s'achète du pain et le mange.
import { expect, it } from 'vitest';
import { acheterJoueur, creerMonde, recolterJoueur, recolteIci, vendreJoueur } from '../src/sim/monde';
import { compter } from '../src/sim/objets';
import { manger } from '../src/sim/economie';
import { REGLAGES } from '../src/sim/reglages';

it('le naufragé : du bois à la main, vendu au marché, un pain acheté et mangé', () => {
  const m = creerMonde(), j = m.joueur;
  expect(j.bourse).toBe(0);
  expect(j.sac.cases.length).toBe(REGLAGES.economie.cases.poches);
  // Dans le bois des plaines, on ramasse du bois à la main.
  const arbre = m.terrain.arbres.filter((a) => a.sorte === 0).sort((a, b) => Math.hypot(a.x - 70, a.y - 60) - Math.hypot(b.x - 70, b.y - 60))[0];
  j.x = arbre.x + arbre.r; j.y = arbre.y;
  expect(recolteIci(m)).toBe('buche');
  for (let k = 0; k < 4000 && compter(j.sac, 'buche') < 10; k++) recolterJoueur(m, 0.1);
  expect(compter(j.sac, 'buche')).toBe(10);
  // Au marché des plaines, on vend le bois, puis on achète un pain.
  const marche = m.economie.boutiques.find((b) => b.id === 'marche_plaines')!;
  expect(vendreJoueur(m, marche, 'buche', 10)).toBe(10);
  expect(j.bourse).toBeGreaterThan(0);
  const moulin = m.economie.boutiques.find((b) => b.id.startsWith('moulin') && (b.stock.pain ?? 0) > 0)!;
  expect(acheterJoueur(m, moulin, 'pain', 1)).toBe(1);
  j.faim = 20;
  expect(manger(j)).toBe('pain');
  expect(j.faim).toBe(60);
}, 30_000);

it("une besace achetée se met sur le dos : 12 cases", () => {
  const m = creerMonde(), j = m.joueur;
  j.bourse = 5000;
  const marche = m.economie.boutiques.find((b) => b.id === 'marche_plaines')!;
  expect(acheterJoueur(m, marche, 'besace', 1)).toBe(1);
  expect(j.sac.taille).toBe('besace');
  expect(j.sac.cases.length).toBe(12);
}, 30_000);
