// La carte qui se découvre (déc. 2026) : un panneau révèle sa grande zone, mais pas les sous-zones cachées (les camps) ;
// on découvre une sous-zone cachée en y entrant.
import { expect, it } from 'vitest';
import { creerMonde } from '../src/sim/monde';
import { decouvrirCachees, lirePanneau } from '../src/sim/joueur';
import { COTE_VUE, ORIGINE_VUE, CASE_VUE } from '../src/sim/carnet';

it("un panneau ne révèle pas les camps ; on les découvre en y entrant", () => {
  const m = creerMonde(), t = m.terrain, c = m.joueur.carnet;
  const vu = (x: number, y: number) => c.vu[Math.floor((y - ORIGINE_VUE) / CASE_VUE) * COTE_VUE + Math.floor((x - ORIGINE_VUE) / CASE_VUE)] === 1;
  expect(t.cachees.length).toBeGreaterThanOrEqual(3);
  // Un panneau dont la zone contient un camp caché.
  let essai = 0;
  for (const p of t.panneaux) {
    const q = t.cachees.find((k) => k.cible !== p.cible && p.dedans((k.boite.x0 + k.boite.x1) / 2, (k.boite.y0 + k.boite.y1) / 2) && k.dedans((k.boite.x0 + k.boite.x1) / 2, (k.boite.y0 + k.boite.y1) / 2));
    if (!q) continue;
    const cx = (q.boite.x0 + q.boite.x1) / 2, cy = (q.boite.y0 + q.boite.y1) / 2;
    if (vu(cx, cy)) continue;
    lirePanneau(m, p);
    expect(vu(cx, cy), `${p.nom} révèle ${q.nom}`).toBe(false);
    essai++;
  }
  console.log(`${essai} panneau(x) autour d'un lieu caché`);
  // Entrer dans un camp le révèle.
  const q = t.cachees[0];
  const cx = (q.boite.x0 + q.boite.x1) / 2, cy = (q.boite.y0 + q.boite.y1) / 2;
  let p: [number, number] = [cx, cy];
  if (!q.dedans(cx, cy)) for (let y = q.boite.y0; y <= q.boite.y1; y += 0.2) for (let x = q.boite.x0; x <= q.boite.x1; x += 0.2) if (q.dedans(x, y)) p = [x, y];
  m.joueur.x = p[0]; m.joueur.y = p[1];
  decouvrirCachees(m);
  expect(c.lieux.has(q.cible)).toBe(true);
  expect(m.evenements.some((e) => e.includes('Tu découvres'))).toBe(true);
});
