// La sauvegarde : un monde rechargé est le même monde, et il continue de vivre exactement comme l'original.
import { expect, it } from 'vitest';
import { creerMonde, unPas } from '../src/sim/monde';
import { charger, CLES, NON_SAUVES, sauver } from '../src/sim/sauvegarde';
import { REGLAGES } from '../src/sim/reglages';

it('sauver puis charger : le même monde, qui vit de la même façon', () => {
  const D = REGLAGES.dureeJournee;
  const m = creerMonde();
  while (m.horloge.t < D * 1.4) unPas(m, 1);
  const t0 = Date.now();
  const texte = sauver(m);
  console.log(`sauvegarde : ${(texte.length / 1e6).toFixed(2)} Mo en ${Date.now() - t0} ms`);
  const t1 = Date.now();
  const c = charger(texte);
  console.log(`chargement : ${Date.now() - t1} ms`);
  const ecart = (a: string, b: string) => { let i = 0; while (i < a.length && a[i] === b[i]) i++; return i >= a.length && a.length === b.length ? '' : `${a.slice(Math.max(0, i - 300), i + 80)}\n---\n${b.slice(Math.max(0, i - 300), i + 80)}`; };
  expect(ecart(sauver(c), texte)).toBe('');
  // Une demi-journée de plus, des deux côtés.
  while (m.horloge.t < D * 1.9) { unPas(m, 1); unPas(c, 1); }
  const a = sauver(m), b = sauver(c);
  expect(ecart(b, a)).toBe('');
}, 300_000);

it("chaque champ du monde est sauvé, ou laissé de côté exprès (un champ nouveau qu'on oublierait ferait échouer ce test)", () => {
  const m = creerMonde(42);
  const oublies = Object.keys(m).filter((k) => !CLES.includes(k as never) && !NON_SAUVES.includes(k as never));
  expect(oublies).toEqual([]);
  // La graine de la partie se garde.
  expect(charger(sauver(m)).graine).toBe(42);
});
