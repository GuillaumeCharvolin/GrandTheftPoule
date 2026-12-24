// L'audit (après les tests de la V2 : « vérifie que tout ce qui a été codé fonctionne bien ») : ce qui doit toujours être vrai,
// sur une île qui vit avec une guerre ; et les liens entre les mécaniques autour du joueur.
import { lent } from './lent';
import { expect, it } from 'vitest';
import { creerMonde, interrompre, unPas, avancer, type Monde } from '../src/sim/monde';
import { REGLAGES } from '../src/sim/reglages';
import { ouEstLOr } from '../src/sim/economie';
import { roiDe, declarer, partir, enGuerre } from '../src/sim/guerre';
import { acte } from '../src/sim/relations';
import { personne } from '../src/sim/societe/commun';
import { devenir } from '../src/sim/ordres';
import { crime, frapper } from '../src/sim/loi';
import { engager } from '../src/sim/combat';

const respirer = () => new Promise((r) => setTimeout(r, 0));
const D = REGLAGES.dureeJournee;
const or = (m: Monde) => Object.values(ouEstLOr(m.economie, m.habitants)).reduce((a, b) => a + b, 0) + m.joueur.fiche.bourse;

function verifier(m: Monde, depart: number, jours: number): string[] {
  const pb: string[] = [], t = m.horloge.t, soc = m.societe;
  const fini = (x: number) => Number.isFinite(x);
  for (const h of m.habitants) {
    if (h.fiche.mort) continue;
    if (![h.x, h.y, h.fiche.bourse, h.fiche.faim, h.fiche.pv].every(fini)) pb.push(`nombre cassé : ${h.p.id}`);
    if (h.fiche.bourse < 0) pb.push(`bourse négative : ${h.p.id} ${h.fiche.bourse}`);
    if (h.fiche.prisonnier && h.fiche.prisonnier.jusqua < t - D / 24) pb.push(`prisonnier oublié : ${h.p.id}`);
    if (h.vie.mission?.loin && !soc.guerre.raids.some((r) => r.troupe.includes(h.p.id)) && !m.habitants.some((y) => y.fiche.prisonnier?.escorte === h.p.id)) pb.push(`mission de raid sans raid : ${h.p.id}`);
    const c = h.vie.reaction?.cible;
    if (c && c !== 'joueur') { const y = m.habitants.find((x) => x.p.id === c); if (!y || y.fiche.mort) pb.push(`se bat contre un mort : ${h.p.id} → ${c}`); }
  }
  for (const b of m.economie.boutiques) { if (!fini(b.caisse) || b.caisse < 0) pb.push(`caisse cassée : ${b.id} ${b.caisse}`); for (const [k, n] of Object.entries(b.stock)) if ((n ?? 0) < 0) pb.push(`stock négatif : ${b.id} ${k}`); }
  for (const [r, v] of Object.entries(m.economie.tresors)) if (!fini(v) || v < 0) pb.push(`trésor cassé : ${r} ${v}`);
  // (Les pontes passées depuis l'arrivée : une chaque matin à l'heure de la ponte, celle de l'heure même du départ comprise.)
  void jours;
  const t0 = (REGLAGES.heureDepart / 24) * D, hp = (REGLAGES.agenda.ponte.heure / 24) * D;
  let pontes = 0; for (let k = 0; k * D + hp <= t; k++) if (k * D + hp >= t0) pontes++;
  const total = or(m), attendu = depart + pontes * REGLAGES.economie.ponte;
  if (total !== attendu) pb.push(`l'or : ${total} au lieu de ${attendu}`);
  const p = m.economie.pouleChez;
  if (p !== 'joueur' && !p.startsWith('royaume:')) { const h = m.habitants.find((x) => x.p.id === p); if (!h || h.fiche.mort) pb.push(`la poule chez un mort : ${p}`); }
  for (const pl of soc.places) if (pl.role === 'noblesse' && pl.grade === 'roi' && !pl.titulaire && t - pl.libreDepuis * D > D * 2) pb.push(`trône vide depuis plus d'un jour : ${pl.royaume}`);
  // Les places : un titulaire vivant, du bon rôle ; personne ne tient deux places.
  const tenues = new Map<string, number>();
  for (const pl of soc.places) {
    if (!pl.titulaire || pl.titulaire === 'joueur') continue;
    tenues.set(pl.titulaire, (tenues.get(pl.titulaire) ?? 0) + 1);
    const h = m.habitants.find((x) => x.p.id === pl.titulaire);
    if (!h || (h.fiche.mort && h.vie.enterre)) pb.push(`place tenue par un mort : ${pl.role} ${pl.royaume}`);
    else if (h.p.role !== pl.role) pb.push(`place d'un autre rôle : ${pl.role} tenue par un ${h.p.role}`);
  }
  for (const [id, n] of tenues) if (n > 1) pb.push(`deux places pour une personne : ${id}`);
  // Les boutiques et les étals : des tenanciers vivants ; un étal a son marchand.
  for (const b of m.economie.boutiques) {
    if (b.tenanciers.some((h) => h.fiche.mort && h.vie.enterre)) pb.push(`un mort tient une boutique : ${b.id}`);
    for (const id of Object.keys(b.heures ?? {})) if (!b.tenanciers.some((h) => h.p.id === id)) pb.push(`des heures pour qui n'y travaille plus : ${b.id}`);
    if (b.proprio && ((b.proprio.fiche.mort && b.proprio.vie.enterre) || b.proprio.p.role !== 'marchand')) pb.push(`un étal sans marchand : ${b.id}`);
  }
  // Les maisons : un propriétaire vivant (ou personne, ou le joueur).
  for (const x of soc.maisons) if (x.proprietaire && x.proprietaire !== 'joueur' && !x.fonction) { const h = m.habitants.find((y) => y.p.id === x.proprietaire); if (!h || (h.fiche.mort && h.vie.enterre)) pb.push(`maison d'un mort : ${x.id}`); }
  // Les couples : réciproques.
  for (const h of m.habitants) if (!h.fiche.mort && h.fiche.conjoint) { const c = m.habitants.find((y) => y.p.id === h.fiche.conjoint); if (!c || c.fiche.mort || c.fiche.conjoint !== h.p.id) pb.push(`couple à sens unique : ${h.p.id}`); }
  // Personne ne reste en panne : une intention qui demande d'aller quelque part, sans chemin, loin de son but.
  for (const h of m.habitants) {
    if (h.fiche.mort || !h.intention?.vers.length || h.chemin.length || h.aCalculer) continue;
    const v = h.intention.vers[h.etape] ?? h.intention.vers[0];
    if (Math.hypot(v[0] - h.x, v[1] - h.y) > 3 && !h.intention.tournee) (h as unknown as { _panne?: number })._panne = ((h as unknown as { _panne?: number })._panne ?? 0) + 1;
    else (h as unknown as { _panne?: number })._panne = 0;
    if (((h as unknown as { _panne?: number })._panne ?? 0) >= 2) pb.push(`en panne loin de son but : ${h.p.role} (${h.intention.activite})`);
  }
  return pb;
}

const JOURS = Number((globalThis as unknown as { process?: { env: Record<string, string> } }).process?.env.AUDIT_JOURS ?? 10);

lent(`${JOURS} jours avec une guerre : rien ne se casse`, async () => {
  const m = creerMonde(), soc = m.societe;
  const depart = or(m);
  while (m.horloge.t < D * 0.4) unPas(m, 1);
  const P = roiDe(m, 'plaines')!, M = roiDe(m, 'montagnes')!, O = roiDe(m, 'port')!;
  for (const [x, y, d] of [[P, M, -90], [O, M, -90], [P, O, 40], [O, P, 40], [M, P, -90]] as const) acte(soc.relations, personne(x), personne(y), d, 'test');
  const problemes = new Set<string>();
  let coups = 0, loin = 0;
  for (let jour = 1; jour <= JOURS; jour++) {
    await respirer();
    while (m.horloge.t < (jour + 0.4) * D) {
      // La portée des coups : on vérifie la distance quand un coup part.
      const avant = new Map(m.habitants.map((h) => [h.p.id, h.fiche.pv]));
      unPas(m, 1);
      for (const h of m.habitants) {
        if ((avant.get(h.p.id) ?? 0) <= h.fiche.pv) continue;
        const qui = m.habitants.find((x) => x.vie.reaction?.cible === h.p.id && x.vie.reaction.dernierCoup === m.horloge.t);
        if (qui) { coups++; if (Math.hypot(qui.x - h.x, qui.y - h.y) > REGLAGES.loi.allonge + 1e-6) loin++; }
      }
    }
    // La ponte compte depuis le jour 1 (le test de l'or).
    for (const x of verifier(m, depart, jour)) { const k = x.replace(/\d+(\.\d+)?/g, 'N'); if (!problemes.has(k)) console.log(`jour ${jour} : ${x}`); problemes.add(k); }
  }
  console.log(`coups : ${coups} (dont ${loin} de trop loin) · guerre : ${JSON.stringify(soc.guerre.stats)}`);
  console.log([...problemes].join('\n') || 'aucun problème');
  console.log(soc.guerre.journal.slice(-25).join('\n'));
  expect([...problemes]).toEqual([]);
  expect(loin).toBe(0);
  expect(soc.guerre.stats.raids).toBeGreaterThan(0);
}, 900_000);

it('le joueur roi capturé dans un raid perd sa couronne ; frapper un ennemi en guerre n\'est pas un crime', async () => {
  const m = creerMonde();
  while (m.horloge.t < D * 0.42) { unPas(m, 1); if (Math.floor(m.horloge.t) % 60 === 0) await respirer(); }
  devenir(m, 'roi', 'plaines');
  declarer(m, 'montagnes', 'plaines', 'test');
  expect(enGuerre(m, 'plaines', 'montagnes')).toBe(true);
  // Un garde des montagnes devant le joueur : le frapper n'est pas un crime.
  const g = m.habitants.find((h) => h.p.role === 'garde' && h.p.royaume === 'montagnes')!;
  const chezLui = [g.x, g.y];
  g.x = m.joueur.x + 0.1; g.y = m.joueur.y; g.chemin = []; m.joueur.regard = [1, 0];
  m.joueur.dernierCoup = -99;
  frapper(m);
  expect(m.joueur.fiche.etoiles.plaines ?? 0).toBe(0);
  // (Il ne rend pas le coup : sinon, assommé par ce garde, le joueur irait au cachot des montagnes avant que le raid le prenne.)
  // (Et il retourne d'où il vient : posé à côté, il restait pris dans un mur, et la troupe attendait son chef.)
  g.vie.reaction = null; [g.x, g.y] = chezLui; g.chemin = [];
  // (La défense peut repousser la troupe — sa chance : ce n'est pas ce qu'on vérifie ici, on l'affaiblit.)
  for (const h of m.habitants) if (['garde', 'noblesse'].includes(h.p.role) && h.p.royaume === 'plaines') h.fiche.pv = 1;
  // Un raid pour capturer le roi (le joueur) : la troupe vient à lui et le prend.
  expect(partir(m, 'montagnes', 'plaines', 'roi')).toBeNull();
  for (let k = 0; k < 2400 && !m.joueur.fiche.prisonnier && !m.joueur.fiche.mort; k++) { avancer(m, 0.25, 0, 0); if (k % 200 === 0) await respirer(); }
  console.log(m.societe.guerre.journal.join('\n'));
  expect(m.joueur.fiche.prisonnier || m.joueur.fiche.mort).toBeTruthy();
  if (m.joueur.fiche.prisonnier) {
    expect(m.joueur.place).toBeNull();
    const pl = m.societe.places.find((p) => p.role === 'noblesse' && p.grade === 'roi' && p.royaume === 'plaines')!;
    expect(pl.titulaire).not.toBe('joueur');
  }
}, 300_000);

it('un combat entre PNJ se fait au contact', async () => {
  const m = creerMonde();
  while (m.horloge.t < D * 0.45) { unPas(m, 1); if (Math.floor(m.horloge.t) % 60 === 0) await respirer(); }
  const a = m.habitants.find((h) => h.p.role === 'garde' && h.p.royaume === 'port')!;
  const b = m.habitants.find((h) => h.p.role === 'pêcheur')!;
  b.x = a.x + 0.8; b.y = a.y; b.chemin = [];
  engager(m, a, b, 'battre', 'test');
  let premier = -1;
  for (let k = 0; k < 400 && premier < 0; k++) { const pv = b.fiche.pv; unPas(m, 0.25); if (b.fiche.pv < pv) premier = Math.hypot(a.x - b.x, a.y - b.y); }
  console.log(`premier coup à ${premier.toFixed(3)} (allonge ${REGLAGES.loi.allonge})`);
  expect(premier).toBeGreaterThan(0);
  expect(premier).toBeLessThanOrEqual(REGLAGES.loi.allonge + 1e-6);
}, 120_000);

lent('en pleine guerre, une sauvegarde rechargée vit exactement comme l\'original', async () => {
  const { sauver, charger } = await import('../src/sim/sauvegarde');
  const m = creerMonde();
  while (m.horloge.t < D * 0.33) unPas(m, 1);
  declarer(m, 'montagnes', 'plaines', 'test');
  expect(partir(m, 'montagnes', 'plaines', 'tresor')).toBeNull();
  while (m.horloge.t < D * 0.45) { unPas(m, 1); if (Math.floor(m.horloge.t) % 60 === 0) await respirer(); }
  const c = charger(sauver(m));
  while (m.horloge.t < D * 0.7) { unPas(m, 1); unPas(c, 1); }
  const a = sauver(m), b = sauver(c);
  let i = 0; while (i < a.length && a[i] === b[i]) i++;
  if (a !== b) console.log(a.slice(i - 200, i + 80), '\n---\n', b.slice(i - 200, i + 80));
  expect(a === b).toBe(true);
}, 300_000);

it('le joueur garde : ses heures à son poste comptent, il prend sa part au trésor (pas plus) ; au-delà, c\'est un vol', async () => {
  const { reserves } = await import('../src/sim/reserves');
  const { deReserve, prendreDans } = await import('../src/sim/contenants');
  const { donnerPlaceAuJoueur } = await import('../src/sim/societe');
  const m = creerMonde(), soc = m.societe;
  while (m.horloge.t < D * 0.3) { unPas(m, 1); if (Math.floor(m.horloge.t) % 60 === 0) await respirer(); }
  const pl = soc.places.find((p) => p.role === 'garde' && p.grade === 'garde' && p.royaume === 'plaines')!;
  const avant = m.habitants.find((h) => h.p.id === pl.titulaire);
  if (avant) { avant.p.role = 'journalier'; avant.p.grade = null; }
  donnerPlaceAuJoueur(soc, pl);
  [m.joueur.x, m.joueur.y] = m.joueur.place!.point;
  while (m.horloge.t < D * 0.8) { avancer(m, 0.5, 0, 0); if (Math.floor(m.horloge.t) % 60 === 0) await respirer(); }
  const c = deReserve(m, reserves(m).find((x) => x.royaume === 'plaines')!), b0 = m.joueur.fiche.bourse, part = c.part!.oeufs();
  console.log(`${c.part!.heures()} h : ${part} œufs d'or ; trésor ${m.economie.tresors.plaines}`);
  expect(c.part!.heures()).toBeGreaterThan(6);
  expect(part).toBeGreaterThan(0); expect(part).toBeLessThanOrEqual(REGLAGES.economie.paie);
  c.part!.prendre();
  expect(m.joueur.fiche.bourse).toBe(b0 + part); expect(c.part!.oeufs()).toBe(0);
  const crimes = soc.loi.stats.crimes;
  prendreDans(m, c, 'oeufs', 10);
  expect(soc.loi.stats.crimes).toBe(crimes + 1);
}, 300_000);

lent('le joueur monte en grade comme les autres, et ne tient jamais deux places', async () => {
  const { donnerPlaceAuJoueur } = await import('../src/sim/societe');
  const m = creerMonde(), soc = m.societe;
  while (m.horloge.t < D * 0.5) { unPas(m, 1); if (Math.floor(m.horloge.t) % 60 === 0) await respirer(); }
  // Il prend une place de recrue, puis une autre : la première se libère.
  const recrues = soc.places.filter((p) => p.role === 'garde' && p.royaume === 'plaines' && p.grade === 'recrue');
  const p1 = soc.places.find((p) => p.role === 'fermier' && p.royaume === 'plaines')!;
  donnerPlaceAuJoueur(soc, p1);
  const p2 = recrues[0] ?? soc.places.find((p) => p.role === 'garde' && p.royaume === 'plaines' && p.grade === 'garde')!;
  if (p2.titulaire) { const h = m.habitants.find((x) => x.p.id === p2.titulaire); if (h) { h.p.role = 'journalier'; h.p.grade = null; } }
  donnerPlaceAuJoueur(soc, p2);
  expect(soc.places.filter((p) => p.titulaire === 'joueur').length).toBe(1);
  // La place au-dessus se libère : le lendemain à 6 h, la chaise musicale peut le choisir (le seul candidat de son grade).
  const grades = ['capitaine', 'sergent', 'garde', 'recrue'], i = grades.indexOf(p2.grade!);
  const audessus = soc.places.find((p) => p.role === 'garde' && p.royaume === 'plaines' && p.grade === grades[i - 1])!;
  const h = m.habitants.find((x) => x.p.id === audessus.titulaire);
  for (const p of soc.places) if (p !== p2 && p.role === 'garde' && p.royaume === 'plaines' && p.grade === p2.grade && p.titulaire && p.titulaire !== 'joueur') { const o = m.habitants.find((x) => x.p.id === p.titulaire); if (o) { o.p.role = 'journalier'; o.p.grade = null; } p.titulaire = null; }
  if (h) { h.fiche.mort = true; }
  while (m.horloge.t < D * 1.3) { unPas(m, 1); if (Math.floor(m.horloge.t) % 60 === 0) await respirer(); }
  console.log(m.societe.journal.filter((l) => l.includes('naufragé')).join('\n'));
  expect(m.joueur.place?.place.grade).toBe(grades[i - 1]);
  expect(soc.places.filter((p) => p.titulaire === 'joueur').length).toBe(1);
}, 300_000);

it("la tombe : ce qu'un mort portait reste là ; son héritier vient le chercher", async () => {
  const m = creerMonde(), soc = m.societe;
  while (m.horloge.t < D * 0.45) { unPas(m, 1); if (Math.floor(m.horloge.t) % 60 === 0) await respirer(); }
  const h = m.habitants.find((x) => !x.fiche.mort && x.fiche.conjoint && x.fiche.bourse > 20 && x.p.role !== 'noblesse')!;
  const conj = m.habitants.find((x) => x.p.id === h.fiche.conjoint)!;
  const b0 = h.fiche.bourse, c0 = conj.fiche.bourse;
  h.fiche.mort = true; h.vie.cause = 'violence';
  while (m.horloge.t < D * 0.5) unPas(m, 1);
  const t = m.economie.depots.liste.find((d) => d.sorte === 'tombe' && d.proprietaire === conj.p.id);
  expect(t).toBeTruthy();
  expect(t!.bourse).toBe(b0);
  while (m.horloge.t < D * 1.9 && m.economie.depots.liste.includes(t!)) { unPas(m, 1); if (Math.floor(m.horloge.t) % 60 === 0) await respirer(); }
  console.log(`${conj.p.prenom} : ${c0} → ${conj.fiche.bourse} œufs d'or ; tombe ${m.economie.depots.liste.includes(t!) ? 'encore là' : 'vidée'} ; coffres : ${m.economie.depots.liste.filter((d) => d.sorte === 'coffre').length}`);
  expect(m.economie.depots.liste.includes(t!)).toBe(false);
  expect(soc).toBeTruthy();
}, 300_000);

lent("la poule : le détenteur usé va la vendre à pied ; à bout, il l'abandonne et le premier venu la ramasse", async () => {
  const { donner, depotDeLaPoule, userPoule } = await import('../src/sim/poule');
  const m = creerMonde();
  while (m.horloge.t < D * 0.3) { unPas(m, 1); if (Math.floor(m.horloge.t) % 60 === 0) await respirer(); }
  const h = m.habitants.find((x) => !x.fiche.mort && x.p.role === 'fermier' && x.p.royaume === 'plaines')!;
  donner(m, h.p.id, 'test');
  m.poule.usure = 99;
  // Le lendemain matin : usé, il part la vendre (une affaire, à pied) — à moins qu'un garde l'ait vue et que son roi soit venu la racheter avant.
  while (m.horloge.t < D * 1.32) { unPas(m, 1); if (Math.floor(m.horloge.t) % 60 === 0) await respirer(); }
  console.log(m.poule.journal.slice(-4).join('\n'));
  expect(m.poule.journal.some((l) => l.includes('part vendre la poule') || l.includes('vendue') || l.includes('rachetée'))).toBe(true);
  // À bout : il l'abandonne.
  const g = m.habitants.find((x) => !x.fiche.mort && x.p.role === 'pêcheur' && x.p.royaume === 'port')!;
  donner(m, g.p.id, 'test'); m.poule.usure = REGLAGES.poule.usureAbandon - 0.5; m.poule.affaire = null;
  userPoule(m); // (l'usure du matin, tout de suite : sinon un garde la voit, et son roi vient la racheter avant)
  while (m.horloge.t < D * 2.32) { unPas(m, 1); if (Math.floor(m.horloge.t) % 60 === 0) await respirer(); if (depotDeLaPoule(m)) break; }
  expect(m.poule.journal.some((l) => l.includes('abandonne la poule'))).toBe(true);
  for (let k = 0; k < 3000 && depotDeLaPoule(m); k++) unPas(m, 1);
  console.log(m.poule.journal.slice(-2).join('\n'));
}, 300_000);

it('le roi est au-dessus des lois dans son royaume (pas ailleurs)', async () => {
  const m = creerMonde();
  while (m.horloge.t < D * 0.42) { unPas(m, 1); if (Math.floor(m.horloge.t) % 60 === 0) await respirer(); }
  const roi = roiDe(m, 'plaines')!;
  m.joueur.x = roi.x + 0.2; m.joueur.y = roi.y;
  devenir(m, 'roi', 'plaines');
  // Un garde des plaines, juste à côté, qui regarde le joueur : il voit l'agression.
  const g = m.habitants.find((h) => !h.fiche.mort && h.p.role === 'garde' && h.p.royaume === 'plaines' && h.p.grade === 'garde' && h.intention?.sorte !== 'dort')!;
  g.x = m.joueur.x + 0.3; g.y = m.joueur.y; g.chemin = []; g.regard = [-1, 0];
  crime(m, 'joueur', 'agression', [m.joueur.x, m.joueur.y]);
  for (let k = 0; k < 30; k++) unPas(m, 0.5);
  expect(m.joueur.fiche.etoiles.plaines ?? 0).toBe(0);
  // Dans le port, il n'est pas roi : recherché comme tout le monde.
  // (Un garde éveillé : depuis déc. 2026, certains font le quart de nuit et dorment le jour.)
  const gp = m.habitants.find((h) => !h.fiche.mort && h.p.role === 'garde' && h.p.royaume === 'port' && h.p.grade === 'garde' && h.intention?.sorte !== 'dort')!;
  m.joueur.x = gp.x - 0.3; m.joueur.y = gp.y; gp.chemin = []; gp.regard = [-1, 0];
  crime(m, 'joueur', 'agression', [m.joueur.x, m.joueur.y]);
  for (let k = 0; k < 30; k++) unPas(m, 0.5);
  console.log(m.societe.loi.journal.slice(-3).join('\n'));
  expect(m.joueur.fiche.etoiles.port ?? 0).toBeGreaterThan(0);
}, 120_000);

it("arrêté, on perd tout ce qu'on porte ; une maison d'un autre est fermée la nuit, et le joueur n'y entre pas", async () => {
  const { cachot } = await import('../src/sim/loi');
  const { ajouter, compter } = await import('../src/sim/objets');
  const { porteFermee, interditAuJoueur } = await import('../src/sim/joueur');
  const m = creerMonde();
  while (m.horloge.t < D * 0.42) { unPas(m, 1); if (Math.floor(m.horloge.t) % 60 === 0) await respirer(); }
  const g = m.habitants.find((h) => !h.fiche.mort && h.p.role === 'garde' && h.p.royaume === 'plaines')!;
  m.joueur.fiche.bourse = 50; ajouter(m.joueur.fiche.sac, 'buche', 3);
  const avant = g.eco.pour?.tresor_plaines ?? 0;
  console.log(cachot(m, 'plaines', g));
  // (Décidé, 22/12 : le garde t'emmène à pied ; la saisie se fait en arrivant au cachot.)
  expect(m.joueur.fiche.bourse).toBe(50);
  const { enCellule } = await import('../src/sim/cachot');
  for (let k = 0; k < D / 2 && !enCellule(m); k++) { unPas(m, 1); if (k % 60 === 0) await respirer(); }
  expect(enCellule(m)).toBe(true);
  expect(m.joueur.fiche.bourse).toBe(0);
  expect(m.joueur.fiche.sac.cases.every((c) => !c)).toBe(true);
  expect((g.eco.pour?.tresor_plaines ?? 0) - avant).toBe(50);
  const saisies = m.economie.depots.liste.find((d) => d.maison === 'saisies_plaines')!;
  expect(compter(saisies.sac, 'buche')).toBe(3);
  // La nuit, la maison d'un autre est fermée : le joueur ne peut pas y entrer.
  while (m.horloge.t < D * 1 + D * (23 / 24)) { unPas(m, 1); if (Math.floor(m.horloge.t) % 60 === 0) await respirer(); }
  const b = m.terrain.batiments.find((x) => x.type === 'maison' && x.ref && m.societe.maisons.some((y) => y.id === x.ref && y.proprietaire && y.proprietaire !== 'joueur'))!;
  expect(porteFermee(m, b)).toBe(true);
  m.joueur.x = b.porte[0]; m.joueur.y = b.porte[1] + (b.cote === 's' ? 0.3 : -0.3);
  expect(interditAuJoueur(m)(b.x, b.y)).toBe(true);
  // Même depuis le seuil de la porte (après les tests de déc. 2026 : on entrait quand même).
  m.joueur.x = b.porte[0]; m.joueur.y = b.porte[1];
  expect(interditAuJoueur(m)(b.x, b.y)).toBe(true);
}, 120_000);

it('travailler : la barre avance, la récolte arrive ; la fatigue baisse, un lit la rend, la bière aide', async () => {
  const { recolteIci, boire, dormir, litDeTaverne, couchageIci, heuresProposees } = await import('../src/sim/joueur');
  const { commencerTravail } = await import('../src/sim/geste');
  const { ajouter, compter } = await import('../src/sim/objets');
  const { lireHeure } = await import('../src/sim/temps');
  const m = creerMonde();
  while (m.horloge.t < D * 0.375) { unPas(m, 1); if (Math.floor(m.horloge.t) % 60 === 0) await respirer(); }
  // Un bois où l'on récolte à la main.
  const a = m.terrain.arbres.find((x) => x.sorte === 0 && (() => { m.joueur.x = x.x + x.r + 0.12; m.joueur.y = x.y; return recolteIci(m) === 'buche'; })())!;
  expect(a).toBeTruthy();
  const f0 = m.joueur.fiche.fatigue;
  expect(commencerTravail(m)).toBe('');
  for (let k = 0; k < 60 && m.joueur.geste; k++) { avancer(m, 1, 0, 0); if (k % 100 === 0) await respirer(); }
  if (m.joueur.geste) interrompre(m);
  expect(compter(m.joueur.fiche.sac, 'buche')).toBeGreaterThan(0);
  expect(m.joueur.fiche.fatigue).toBeLessThan(f0);
  console.log(`bûches : ${compter(m.joueur.fiche.sac, 'buche')} · fatigue ${f0} → ${Math.round(m.joueur.fiche.fatigue)}`);
  // La bière.
  const f1 = m.joueur.fiche.fatigue; ajouter(m.joueur.fiche.sac, 'biere', 1); boire(m);
  expect(m.joueur.fiche.fatigue).toBeGreaterThan(f1);
  // Le soir, un lit à la taverne : au réveil, reposé.
  while (lireHeure(m.horloge).heure < 21) { unPas(m, 1); if (Math.floor(m.horloge.t) % 60 === 0) await respirer(); }
  m.joueur.fiche.bourse = 10; m.joueur.fiche.fatigue = 20;
  console.log(dormir(m, litDeTaverne('plaines'), 8));
  for (let k = 0; k < 4000 && m.joueur.dort; k++) { avancer(m, 0.05, 0, 0); if (k % 200 === 0) await respirer(); }
  expect(m.joueur.dort).toBe(false);
  expect(m.joueur.fiche.fatigue).toBe(100);
  // Le jour, on peut dormir aussi (déc. 2026) : par terre, on se réveille reposé à moitié.
  while (lireHeure(m.horloge).heure < 10) { unPas(m, 1); if (Math.floor(m.horloge.t) % 60 === 0) await respirer(); }
  m.joueur.fiche.fatigue = 30;
  console.log(dormir(m, couchageIci(m), heuresProposees(m, couchageIci(m))));
  expect(m.joueur.dort).toBe(true);
  for (let k = 0; k < 4000 && m.joueur.dort; k++) { avancer(m, 0.05, 0, 0); if (k % 200 === 0) await respirer(); }
  expect(m.joueur.dort).toBe(false);
  expect(Math.round(m.joueur.fiche.fatigue)).toBeGreaterThanOrEqual(REGLAGES.fatigue.parTerre - 1);
  expect(lireHeure(m.horloge).heure).toBeLessThan(16);
}, 180_000);

// Les mêmes invariants sur d'autres îles (d'autres graines : un autre hasard, d'autres fortunes, la poule chez un autre roi), quelques
// jours : un bug qui n'apparaît qu'avec un autre tirage se voit ici, sans attendre qu'un changement de règle le fasse ressortir.
// Avec `npm test` : deux jours d'une seule île ; les autres avec `npm run test:tout`.
for (const [graine, jours] of [[3, 2], [3, 4], [11, 4]]) {
  (jours === 2 ? it : lent)(`la graine ${graine} : ${jours} jours, rien ne se casse`, async () => {
    const m = creerMonde(graine);
    const depart = or(m);
    while (m.horloge.t < D * 0.4) unPas(m, 1);
    const problemes = new Set<string>();
    for (let jour = 1; jour <= jours; jour++) {
      await respirer();
      while (m.horloge.t < (jour + 0.4) * D) unPas(m, 1);
      for (const x of verifier(m, depart, jour)) problemes.add(x.replace(/\d+(\.\d+)?/g, 'N'));
    }
    expect([...problemes]).toEqual([]);
  }, 300_000);
}
