// L'île (v0.3) : le terrain se construit depuis les cartes, et l'on peut aller partout à pied depuis la plage.
import { beforeAll, describe, expect, it } from 'vitest';
import { construireTerrain, bloque, solA, Sol, type Terrain } from '../src/sim/terrain';
import { marcher, placeLibre } from '../src/sim/marcher';
import { DEPART } from '../src/sim/monde';
import { endroit } from '../src/sim/lieux';
import { lireHeure, noirceurNuit, nouvelleHorloge } from '../src/sim/temps';
import { REGLAGES } from '../src/sim/reglages';

let t: Terrain;
let atteint: Uint8Array;
beforeAll(() => {
  t = construireTerrain();
  // Tout ce qu'on atteint à pied depuis la plage d'arrivée (parcours en largeur sur les cases libres).
  const n = t.n, start = placeLibre(t, DEPART.x, DEPART.y);
  atteint = new Uint8Array(n * n);
  const file = new Int32Array(n * n);
  let a = 0, b = 0;
  const s0 = Math.floor((start.y - t.y0) / t.tuile) * n + Math.floor((start.x - t.x0) / t.tuile);
  file[b++] = s0; atteint[s0] = 1;
  while (a < b) {
    const k = file[a++], i = k % n, j = (k - i) / n;
    for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const ii = i + di, jj = j + dj;
      if (ii < 0 || jj < 0 || ii >= n || jj >= n) continue;
      const kk = jj * n + ii;
      if (atteint[kk] || bloque(t, t.x0 + (ii + 0.5) * t.tuile, t.y0 + (jj + 0.5) * t.tuile)) continue;
      atteint[kk] = 1; file[b++] = kk;
    }
  }
}, 60_000);

const accessible = (x: number, y: number, r = 0.3) => {
  for (let dy = -r; dy <= r; dy += t.tuile) for (let dx = -r; dx <= r; dx += t.tuile) {
    const i = Math.floor((x + dx - t.x0) / t.tuile), j = Math.floor((y + dy - t.y0) / t.tuile);
    if (atteint[j * t.n + i]) return true;
  }
  return false;
};

describe("l'île", () => {
  it('le naufragé commence sur la plage, la mer est infranchissable', () => {
    expect(solA(t, DEPART.x, DEPART.y)).toBe(Sol.Sable);
    expect(bloque(t, 99, 95)).toBe(true);
  });

  it("on entre à pied dans chaque bâtiment (par sa porte), de la plage jusqu'au palais flottant et à la salle du trône", () => {
    const fermes = t.batiments.filter((b) => !accessible(b.porte[0], b.porte[1], 0.12));
    expect(fermes.map((b) => `${b.nom} (${b.ou})`)).toEqual([]);
  });

  it('on atteint les trois camps de bandits, et chaque point de vue', () => {
    for (const d of t.decors.filter((d) => d.type === 'feu')) expect(accessible(d.x, d.y, 0.8), `${d.nom} (${d.carte})`).toBe(true);
    const loin = t.pointsDeVue.filter((p) => !accessible(p.x, p.y, 0.7));
    expect(loin.map((p) => p.nom)).toEqual([]);
  });

  it('les rivières ne se traversent que par les ponts', async () => {
    const { CARTE } = await import('../src/sim/donnees');
    for (const p of CARTE.ponts) expect(solA(t, p.x, p.y), `pont ${p.x};${p.y}`).toBe(Sol.Pont);
    // Chaque rivière, loin de tout pont, arrête le passage.
    const { lisser } = await import('../src/sim/geo');
    for (const r of CARTE.rivieres) { const P = lisser(r.points); for (let k = 1; k < P.length; k += 3) {
      const [a, b] = [P[k - 1], P[k]], m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
      if (CARTE.ponts.some((p) => Math.hypot(p.x - m[0], p.y - m[1]) < 2.5)) continue;
      expect(bloque(t, m[0], m[1]), `${r.nom} ${m[0].toFixed(1)};${m[1].toFixed(1)}`).toBe(true);
    } }
  });

  it("la presqu'île du château des plaines : on y passe par le pont-levis (un pont comme les autres)", async () => {
    const { CARTE } = await import('../src/sim/donnees');
    const pl = CARTE.ponts.reduce((a, b) => (Math.hypot(b.x - 96.5, b.y - 60) < Math.hypot(a.x - 96.5, a.y - 60) ? b : a));
    expect(solA(t, pl.x, pl.y)).toBe(Sol.Pont);
    const chateau = t.batiments.find((b) => b.ref === 'chateau_plaines')!;
    expect(accessible(chateau.porte[0], chateau.porte[1], 0.12)).toBe(true);
  });

  it("la montagne est infranchissable hors des passages : la salle du trône ne s'atteint que par devant", () => {
    expect(solA(t, 50, 7.4)).toBe(Sol.Roc); // derrière la salle du trône
    expect(solA(t, 45, 7)).toBe(Sol.Roc); // au cœur du massif
    expect(solA(t, 49.07, 14.2)).toBe(Sol.Pont); // le pont du bras ouest, depuis la ville
  });

  it("la salle du trône est creusée dans la montagne : la roche tout autour, l'entrée entre les deux cascades", () => {
    expect(solA(t, 48.4, 9.4)).toBe(Sol.Roc); // entre la salle et la cascade ouest
    expect(solA(t, 51.6, 9.4)).toBe(Sol.Roc); // entre la salle et la cascade est
    expect(solA(t, 47.6, 9.6)).toBe(Sol.Riviere); // les cascades sortent de la roche, de part et d'autre
    expect(solA(t, 52.4, 9.6)).toBe(Sol.Riviere);
    expect(accessible(50, 10.6, 0.2)).toBe(true); // devant l'entrée
  });

  it("la montagne : les gorges de la route des plaines, les antres (monstres à venir) qu'on atteint", () => {
    for (const [x, y] of [[73.4, 36.6], [68.9, 29.2], [66.2, 24.0], [60.3, 16.1]]) expect(accessible(x, y, 0.3), `gorges ${x};${y}`).toBe(true);
    const antres = t.decors.filter((d) => d.type === 'antre');
    expect(antres.length).toBeGreaterThanOrEqual(6);
    expect(antres.filter((d) => !accessible(d.x, d.y, 0.9)).map((d) => `${d.x};${d.y}`)).toEqual([]);
  });

  it('marcher : 40 unités à la minute pour le joueur (×4 après le premier essai)', () => {
    const c = { x: 84, y: 76 };
    const x0 = c.x;
    for (let k = 0; k < 100; k++) marcher(t, c, 0, -1, 0.1);
    expect(Math.hypot(c.x - x0, c.y - 76)).toBeGreaterThan(4);
    expect(REGLAGES.vitesseMarche * 60).toBeCloseTo(40);
    expect(REGLAGES.vitesseMarchePnj * 60).toBeCloseTo(35);
  });

  it("le bandeau dit où l'on est (sans révéler les camps de loin)", () => {
    expect(endroit(92, 61).nom).toBe('Royaume des plaines');
    expect(endroit(55, 80).nom).toBe('Forêt noire');
    const feu = t.decors.find((d) => d.type === 'feu' && d.carte === 'camp_foret')!;
    expect(endroit(feu.x, feu.y).nom).toBe('Le camp de la forêt');
    const tp = t.batiments.find((b) => b.ref === 'taverne_port')!;
    expect(endroit(tp.porte[0], tp.porte[1] + 0.3).nom).toBe('Royaume portuaire');
  });

  it("le temps : on se réveille à l'aube, la nuit tombe le soir", () => {
    const h = nouvelleHorloge();
    expect(lireHeure(h)).toEqual({ jour: 1, heure: REGLAGES.heureDepart });
    h.t += ((12 - REGLAGES.heureDepart) / 24) * REGLAGES.dureeJournee; // midi
    expect(noirceurNuit(h)).toBe(0);
    h.t += (11 / 24) * REGLAGES.dureeJournee; // 23 h
    expect(noirceurNuit(h)).toBeGreaterThan(0.5);
  });
});
