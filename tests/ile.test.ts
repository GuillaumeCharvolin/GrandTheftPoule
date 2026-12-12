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
    for (const d of t.decors.filter((d) => d.type === 'feu')) expect(accessible(d.x, d.y, 0.4), d.nom).toBe(true);
    const loin = t.pointsDeVue.filter((p) => !accessible(p.x, p.y, 0.7));
    expect(loin.map((p) => p.nom)).toEqual([]);
  });

  it('les rivières ne se traversent que par les ponts', () => {
    expect(bloque(t, 52.8, 47)).toBe(true); // la grande rivière, au nord du pont central
    expect(solA(t, 52.8, 50)).toBe(Sol.Pont);
  });

  it('personne ne sait nager : le palais flottant ne se rejoint que par la passerelle', () => {
    expect(solA(t, 18, 59.5)).toBe(Sol.Quai);
    expect(bloque(t, 14, 63)).toBe(true);
  });

  it("la douve de la presqu'île va d'une mer à l'autre ; le mur des plaines la rejoint", () => {
    let terre = 0;
    for (let y = 40; y <= 70; y += 0.05) {
      const s = solA(t, 96.35, y);
      if (s !== Sol.Douve && s !== Sol.Mer && s !== Sol.Pont && s !== Sol.Sable) terre++;
    }
    expect(terre).toBe(0);
    expect(solA(t, 93.6, 57.5)).toBe(Sol.Mur);
    expect(solA(t, 93.6, 64.5)).toBe(Sol.Mur);
  });

  it("la montagne est infranchissable hors des passages : la salle du trône ne s'atteint que par devant", () => {
    expect(solA(t, 50, 7.4)).toBe(Sol.Roc); // derrière la salle du trône
    expect(solA(t, 40, 10)).toBe(Sol.Roc); // au cœur du massif
    expect(solA(t, 49.07, 14.2)).toBe(Sol.Pont); // le pont du bras ouest, depuis la ville
  });

  it("la salle du trône est creusée dans la montagne : la roche tout autour, l'entrée entre les deux cascades", () => {
    expect(solA(t, 48.4, 9.4)).toBe(Sol.Roc); // entre la salle et la cascade ouest
    expect(solA(t, 51.6, 9.4)).toBe(Sol.Roc); // entre la salle et la cascade est
    expect(solA(t, 47.6, 9.6)).toBe(Sol.Riviere); // les cascades sortent de la roche, de part et d'autre
    expect(solA(t, 52.4, 9.6)).toBe(Sol.Riviere);
    expect(accessible(50, 10.6, 0.2)).toBe(true); // devant l'entrée
  });

  it("la montagne : falaises au nord-est, les gorges de la route des plaines, les antres (monstres à venir) qu'on atteint", () => {
    expect(solA(t, 75, 15)).toBe(Sol.Roc); // l'ancienne bande d'herbe du nord-est
    expect(solA(t, 85, 28)).toBe(Sol.Roc);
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
    expect(endroit(55.4, 87.6).nom).toBe('Le camp de la forêt');
    expect(endroit(18, 53).nom).toBe('Royaume portuaire');
  });

  it('le temps : on se réveille à 7 h, la nuit tombe le soir', () => {
    const h = nouvelleHorloge();
    expect(lireHeure(h)).toEqual({ jour: 1, heure: 7 });
    expect(noirceurNuit(h)).toBe(0);
    h.t += (16 / 24) * REGLAGES.dureeJournee; // 23 h
    expect(noirceurNuit(h)).toBeGreaterThan(0.5);
  });
});

describe("la côte et les eaux dessinées à l'éditeur", () => {
  it('un contour tiré du cercle irrégulier (et du lac) donne presque la même île', async () => {
    const { ILE } = await import('../src/sim/donnees');
    const { rayonCote } = await import('../src/sim/terrain');
    const data = JSON.parse(JSON.stringify(ILE));
    const o = data.ile;
    o.contour = Array.from({ length: 144 }, (_, k) => { const a = k * 2.5, r = rayonCote(o, a); return [o.cx + r * Math.cos((a * Math.PI) / 180), o.cy + r * Math.sin((a * Math.PI) / 180)]; });
    for (const e of data.eaux) e.forme = Array.from({ length: 28 }, (_, k) => [e.cx + e.rx * Math.cos((k * Math.PI * 2) / 28), e.cy + e.ry * Math.sin((k * Math.PI * 2) / 28)]);
    const u = construireTerrain(data);
    let differentes = 0, terre = 0;
    const mer = (s: number) => s === Sol.Mer || s === Sol.Lac;
    for (let k = 0; k < t.sol.length; k++) { if (!mer(t.sol[k])) terre++; if (mer(t.sol[k]) !== mer(u.sol[k])) differentes++; }
    expect(differentes / terre).toBeLessThan(0.01);
    // Le lac est toujours là.
    const lac = data.eaux.find((e: { type: string }) => e.type === 'lac');
    expect(solA(u, lac.cx, lac.cy)).toBe(Sol.Lac);
  }, 60000);
});
