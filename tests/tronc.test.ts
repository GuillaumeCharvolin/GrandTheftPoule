// Le tronc commun (déc. 2026) : les règles communes au joueur et aux PNJ, une par une.
import { expect, it } from 'vitest';
import { creerMonde, unPas } from '../src/sim/monde';
import { REGLAGES } from '../src/sim/reglages';
import { pasCache, pnjVoit } from '../src/sim/vue';
import { pnjProche } from '../src/sim/dialogue';
import { oublierFautes } from '../src/sim/loi';
import { estimerTravail, travailIci } from '../src/sim/joueur';
import { effetFaim, reposer, fatiguer, plafondDuLit, souffrirDeLaFaim } from '../src/sim/fiche';
import { recolteDuSol, solA, Sol } from '../src/sim/terrain';
import { jusqua } from '../src/sim/scenarios';

const D = REGLAGES.dureeJournee;

it("dans un buisson épais, on n'est vu que de tout près (le joueur comme un PNJ)", () => {
  const m = creerMonde();
  const b = m.terrain.decors.find((d) => d.type === 'cachette')!;
  expect(b).toBeTruthy();
  m.joueur.x = b.x; m.joueur.y = b.y;
  // De loin : caché ; de tout près : vu.
  expect(pasCache(m.terrain, { x: b.x + 3, y: b.y }, b.x, b.y)).toBe(false);
  expect(pasCache(m.terrain, { x: b.x + 0.3, y: b.y }, b.x, b.y)).toBe(true);
  // Un PNJ qui regarde droit sur le buisson, à deux unités, ne voit pas le joueur caché dedans.
  const h = m.habitants.find((x) => x.p.role === 'garde')!;
  h.x = b.x + 2; h.y = b.y; h.regard = [-1, 0];
  expect(pnjVoit(m, h, m.joueur.x, m.joueur.y)).toBe(false);
});

it("on ne parle qu'à quelqu'un d'éveillé et conscient", () => {
  const m = creerMonde();
  jusqua(m, 1, 10);
  const h = m.habitants.find((x) => x.p.role === 'fermier' && !x.fiche.mort)!;
  m.joueur.x = h.x - 0.2; m.joueur.y = h.y; m.joueur.regard = [1, 0];
  expect(pnjProche(m)).toBe(h);
  h.fiche.koJusqua = m.horloge.t + 100;
  expect(pnjProche(m)).toBe(null);
});

it("l'alerte retombe de la même façon pour un PNJ que pour le joueur : une étoile N jours après sa dernière faute", () => {
  const m = creerMonde();
  const h = m.habitants.find((x) => x.p.role === 'fermier')!;
  const N = REGLAGES.loi.joursPourOublier;
  for (const f of [m.joueur.fiche, h.fiche]) { f.etoiles.plaines = 2; f.fauteLe.plaines = 1; }
  m.horloge.t = (N - 1) * D; oublierFautes(m); // pas encore N jours
  expect([m.joueur.fiche.etoiles.plaines, h.fiche.etoiles.plaines]).toEqual([2, 2]);
  m.horloge.t = N * D; oublierFautes(m);
  expect([m.joueur.fiche.etoiles.plaines, h.fiche.etoiles.plaines]).toEqual([1, 1]);
});

it('la fatigue, pour tous : éveillé on se fatigue, endormi on se repose jusqu\'au plafond de son lit', () => {
  const m = creerMonde();
  const f = m.habitants[0].fiche;
  fatiguer(f, 10, true);
  expect(f.fatigue).toBeLessThan(50);
  f.lit = 'terre'; reposer(f, 24);
  expect(f.fatigue).toBe(plafondDuLit('terre'));
  // Un PNJ qui dort chez lui est reposé le matin.
  jusqua(m, 2, 7);
  const dormeurs = m.habitants.filter((h) => !h.fiche.mort && h.litSorte === 'maison' && h.travail?.quart !== 'nuit');
  expect(dormeurs.filter((h) => h.fiche.fatigue > 90).length).toBeGreaterThan(dormeurs.length * 0.9);
});

it("travailler : on voit ce qu'on va gagner, et rien n'est proposé qui ne rapporte rien", () => {
  const m = creerMonde();
  jusqua(m, 1, 9);
  // Un endroit où l'on récolte à la main (une forêt) : une estimation d'au moins une bûche d'ici le soir.
  let p: [number, number] | null = null;
  for (let y = 10; y < 90 && !p; y += 0.5) for (let x = 10; x < 90 && !p; x += 0.5) if (solA(m.terrain, x, y) === Sol.Foret && recolteDuSol(m.terrain, x, y) === 'buche') p = [x, y];
  m.joueur.x = p![0]; m.joueur.y = p![1];
  expect(travailIci(m)).toBeTruthy();
  const e = estimerTravail(m, 18)!;
  expect(e.n).toBeGreaterThanOrEqual(1);
  expect(estimerTravail(m, 9.01)!.n).toBe(0);
  void unPas;
});

it('la famine, pour tous : le ventre vide, on marche moins vite, on perd sa forme, et au bout de quelques jours on en meurt', () => {
  const m = creerMonde();
  for (const f of [m.joueur.fiche, m.habitants[0].fiche]) {
    f.faim = 0;
    expect(effetFaim(f)).toBeLessThan(1);
    expect(souffrirDeLaFaim(f, 1)).toBe(false);
    expect(f.forme).toBeLessThan(1);
    expect(f.traits).toContain('a connu la faim');
    expect(souffrirDeLaFaim(f, REGLAGES.economie.joursAvantMort)).toBe(true);
    expect(f.mort).toBe(true);
  }
});

it("les réserves (le trésor, la caisse d'une boutique, l'armurerie) se fouillent comme un coffre : un vol, vu si quelqu'un est là ; fermées la nuit", async () => {
  const { reserves, reserveIci, fouillerReserve } = await import('../src/sim/reserves');
  const { porteFermee } = await import('../src/sim/joueur');
  const m = creerMonde();
  jusqua(m, 1, 11);
  // La caisse de l'outilleur, de jour, quand il est à l'atelier : ouverte, et on te voit.
  const r = reserves(m).find((x) => x.boutique?.id === 'outillerie_plaines')!;
  expect(m.habitants.some((h) => r.boutique!.tenanciers.includes(h) && Math.abs(h.x - r.batiment.x) <= r.batiment.w / 2 && Math.abs(h.y - r.batiment.y) <= r.batiment.h / 2)).toBe(true);
  expect(porteFermee(m, r.batiment)).toBe(false);
  m.joueur.x = r.point[0]; m.joueur.y = r.point[1];
  expect(reserveIci(m)?.nom).toBe(r.nom);
  const caisse = r.boutique!.caisse, bourse = m.joueur.fiche.bourse;
  expect(caisse).toBeGreaterThan(0);
  const texte = fouillerReserve(m, r);
  expect(m.joueur.fiche.bourse).toBe(bourse + caisse);
  expect(r.boutique!.caisse).toBe(0);
  expect(texte).toContain("On t'a vu");
  // La nuit, le château (le trésor) est fermé ; la taverne (on y loge) ne l'est pas.
  jusqua(m, 1, 23);
  const t = reserves(m).find((x) => x.royaume === 'plaines')!;
  expect(porteFermee(m, t.batiment)).toBe(true);
  expect(porteFermee(m, m.terrain.batiments.find((b) => b.type === 'taverne')!)).toBe(false);
});
