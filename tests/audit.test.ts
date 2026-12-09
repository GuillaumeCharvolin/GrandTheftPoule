// L'audit (après les tests de la V2 : « vérifie que tout ce qui a été codé fonctionne bien ») : ce qui doit toujours être vrai,
// sur une île qui vit avec une guerre ; et les liens entre les mécaniques autour du joueur.
import { expect, it } from 'vitest';
import { creerMonde, unPas, avancer, type Monde } from '../src/sim/monde';
import { REGLAGES } from '../src/sim/reglages';
import { ouEstLOr } from '../src/sim/economie';
import { roiDe, declarer, partir, enGuerre } from '../src/sim/guerre';
import { acte } from '../src/sim/relations';
import { personne } from '../src/sim/societe/commun';
import { devenir } from '../src/sim/ordres';
import { frapper } from '../src/sim/loi';
import { engager } from '../src/sim/combat';

const respirer = () => new Promise((r) => setTimeout(r, 0));
const D = REGLAGES.dureeJournee;
const or = (m: Monde) => Object.values(ouEstLOr(m.economie, m.habitants)).reduce((a, b) => a + b, 0) + m.joueur.bourse;

function verifier(m: Monde, depart: number, jours: number): string[] {
  const pb: string[] = [], t = m.horloge.t, soc = m.societe;
  const fini = (x: number) => Number.isFinite(x);
  for (const h of m.habitants) {
    if (h.eco.mort) continue;
    if (![h.x, h.y, h.eco.bourse, h.eco.faim, h.vie.pv].every(fini)) pb.push(`nombre cassé : ${h.p.id}`);
    if (h.eco.bourse < 0) pb.push(`bourse négative : ${h.p.id} ${h.eco.bourse}`);
    if (h.vie.prisonnier && h.vie.prisonnier.jusqua < t - D / 24) pb.push(`prisonnier oublié : ${h.p.id}`);
    if (h.vie.mission?.activite.startsWith('raid') && !soc.guerre.raids.some((r) => r.troupe.includes(h.p.id))) pb.push(`mission de raid sans raid : ${h.p.id}`);
    const c = h.vie.reaction?.cible;
    if (c && c !== 'joueur') { const y = m.habitants.find((x) => x.p.id === c); if (!y || y.eco.mort) pb.push(`se bat contre un mort : ${h.p.id} → ${c}`); }
  }
  for (const b of m.economie.boutiques) { if (!fini(b.caisse) || b.caisse < 0) pb.push(`caisse cassée : ${b.id} ${b.caisse}`); for (const [k, n] of Object.entries(b.stock)) if ((n ?? 0) < 0) pb.push(`stock négatif : ${b.id} ${k}`); }
  for (const [r, v] of Object.entries(m.economie.tresors)) if (!fini(v) || v < 0) pb.push(`trésor cassé : ${r} ${v}`);
  const total = or(m), attendu = depart + jours * REGLAGES.economie.ponte;
  if (total !== attendu) pb.push(`l'or : ${total} au lieu de ${attendu}`);
  const p = m.economie.pouleChez;
  if (p !== 'joueur' && !p.startsWith('royaume:')) { const h = m.habitants.find((x) => x.p.id === p); if (!h || h.eco.mort) pb.push(`la poule chez un mort : ${p}`); }
  for (const pl of soc.places) if (pl.role === 'noblesse' && pl.grade === 'roi' && !pl.titulaire && t - pl.libreDepuis * D > D * 2) pb.push(`trône vide depuis plus d'un jour : ${pl.royaume}`);
  return pb;
}

it('25 jours avec une guerre : rien ne se casse', async () => {
  const m = creerMonde(), soc = m.societe;
  const depart = or(m);
  while (m.horloge.t < D * 0.4) unPas(m, 1);
  const P = roiDe(m, 'plaines')!, M = roiDe(m, 'montagnes')!, O = roiDe(m, 'port')!;
  for (const [x, y, d] of [[P, M, -90], [O, M, -90], [P, O, 40], [O, P, 40], [M, P, -90]] as const) acte(soc.relations, personne(x), personne(y), d, 'test');
  const problemes = new Set<string>();
  let coups = 0, loin = 0;
  for (let jour = 1; jour <= 25; jour++) {
    await respirer();
    while (m.horloge.t < (jour + 0.4) * D) {
      // La portée des coups : on vérifie la distance quand un coup part.
      const avant = new Map(m.habitants.map((h) => [h.p.id, h.vie.pv]));
      unPas(m, 1);
      for (const h of m.habitants) {
        if ((avant.get(h.p.id) ?? 0) <= h.vie.pv) continue;
        const qui = m.habitants.find((x) => x.vie.reaction?.cible === h.p.id && x.vie.reaction.dernierCoup === m.horloge.t);
        if (qui) { coups++; if (Math.hypot(qui.x - h.x, qui.y - h.y) > REGLAGES.loi.allonge + 1e-6) loin++; }
      }
    }
    // La ponte compte depuis le jour 1 (le test de l'or).
    for (const x of verifier(m, depart, jour)) problemes.add(x.replace(/\d+(\.\d+)?/g, 'N'));
  }
  console.log(`coups : ${coups} (dont ${loin} de trop loin) · guerre : ${JSON.stringify(soc.guerre.stats)}`);
  console.log([...problemes].join('\n') || 'aucun problème');
  console.log(soc.guerre.journal.slice(-25).join('\n'));
  expect([...problemes]).toEqual([]);
  expect(loin).toBe(0);
  expect(soc.guerre.stats.raids).toBeGreaterThan(0);
}, 900_000);

it('le joueur roi capturé dans un raid perd sa couronne ; frapper un ennemi en guerre n\'est pas un crime', () => {
  const m = creerMonde();
  while (m.horloge.t < D * 0.42) unPas(m, 1);
  devenir(m, 'roi', 'plaines');
  declarer(m, 'montagnes', 'plaines', 'test');
  expect(enGuerre(m, 'plaines', 'montagnes')).toBe(true);
  // Un garde des montagnes devant le joueur : le frapper n'est pas un crime.
  const g = m.habitants.find((h) => h.p.role === 'garde' && h.p.royaume === 'montagnes')!;
  g.x = m.joueur.x + 0.1; g.y = m.joueur.y; g.chemin = []; m.joueur.regard = [1, 0];
  m.joueur.dernierCoup = -99;
  frapper(m);
  expect(m.joueur.etoiles.plaines ?? 0).toBe(0);
  // Un raid pour capturer le roi (le joueur) : la troupe vient à lui et le prend.
  expect(partir(m, 'montagnes', 'plaines', 'roi')).toBeNull();
  for (let k = 0; k < 2400 && !m.joueur.prisonnier && !m.joueur.mort; k++) avancer(m, 0.25, 0, 0);
  console.log(m.societe.guerre.journal.join('\n'));
  expect(m.joueur.prisonnier || m.joueur.mort).toBeTruthy();
  if (m.joueur.prisonnier) {
    expect(m.joueur.place).toBeNull();
    const pl = m.societe.places.find((p) => p.role === 'noblesse' && p.grade === 'roi' && p.royaume === 'plaines')!;
    expect(pl.titulaire).not.toBe('joueur');
  }
}, 300_000);

it('un combat entre PNJ se fait au contact', () => {
  const m = creerMonde();
  while (m.horloge.t < D * 0.45) unPas(m, 1);
  const a = m.habitants.find((h) => h.p.role === 'garde' && h.p.royaume === 'port')!;
  const b = m.habitants.find((h) => h.p.role === 'pêcheur')!;
  b.x = a.x + 0.8; b.y = a.y; b.chemin = [];
  engager(m, a, b, 'battre', 'test');
  let premier = -1;
  for (let k = 0; k < 400 && premier < 0; k++) { const pv = b.vie.pv; unPas(m, 0.25); if (b.vie.pv < pv) premier = Math.hypot(a.x - b.x, a.y - b.y); }
  console.log(`premier coup à ${premier.toFixed(3)} (allonge ${REGLAGES.loi.allonge})`);
  expect(premier).toBeGreaterThan(0);
  expect(premier).toBeLessThanOrEqual(REGLAGES.loi.allonge + 1e-6);
}, 120_000);

it('en pleine guerre, une sauvegarde rechargée vit exactement comme l\'original', async () => {
  const { sauver, charger } = await import('../src/sim/sauvegarde');
  const m = creerMonde();
  while (m.horloge.t < D * 0.33) unPas(m, 1);
  declarer(m, 'montagnes', 'plaines', 'test');
  expect(partir(m, 'montagnes', 'plaines', 'tresor')).toBeNull();
  while (m.horloge.t < D * 0.45) unPas(m, 1);
  const c = charger(sauver(m));
  while (m.horloge.t < D * 0.7) { unPas(m, 1); unPas(c, 1); }
  const a = sauver(m), b = sauver(c);
  let i = 0; while (i < a.length && a[i] === b[i]) i++;
  if (a !== b) console.log(a.slice(i - 200, i + 80), '\n---\n', b.slice(i - 200, i + 80));
  expect(a === b).toBe(true);
}, 300_000);

it('le joueur garde est payé par le capitaine, qui vient le trouver', () => {
  const m = creerMonde(), soc = m.societe;
  while (m.horloge.t < D * 0.5) unPas(m, 1);
  const pl = soc.places.find((p) => p.role === 'garde' && p.grade === 'garde' && p.royaume === 'plaines')!;
  const avant = m.habitants.find((h) => h.p.id === pl.titulaire);
  if (avant) { avant.p.role = 'journalier'; avant.p.grade = null; }
  pl.titulaire = 'joueur'; m.joueur.place = { place: pl, point: [m.joueur.x, m.joueur.y], nom: 'la garde' };
  m.joueur.aSonPoste = 2;
  const b0 = m.joueur.bourse;
  while (m.horloge.t < D * 1.6) { avancer(m, 0.5, 0, 0); m.joueur.aSonPoste = Math.max(m.joueur.aSonPoste, 1); }
  console.log(m.evenements.filter((e) => /paie|capitaine/.test(e)).join('\n'));
  expect(m.joueur.bourse).toBeGreaterThan(b0);
}, 300_000);
