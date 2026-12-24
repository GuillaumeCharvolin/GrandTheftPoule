// Le tronc commun (déc. 2026) : les règles communes au joueur et aux PNJ, une par une.
import { estGarde, estDeLaCour, estBandit } from '../src/sim/capacites';
import { expect, it } from 'vitest';
import { creerMonde, unPas } from '../src/sim/monde';
import { REGLAGES } from '../src/sim/reglages';
import { pasCache, pnjVoit } from '../src/sim/vue';
import { pnjProche } from '../src/sim/dialogue';
import { oublierFautes } from '../src/sim/loi';
import { travailIci } from '../src/sim/joueur';
import { secondesDuGeste } from '../src/sim/geste';
import { planDeCaserne } from '../src/sim/caserne';
import { ajouter } from '../src/sim/objets';
import { donnerPlaceAuJoueur } from '../src/sim/societe';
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
  const h = m.habitants.find((x) => estGarde(x.p))!;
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
  // Un PNJ qui dort chez lui est reposé le matin : pendant la nuit, il atteint le repos complet (mesuré au plus haut de la nuit ;
  // à 7 h, ceux qui travaillent déjà depuis l'aube ont recommencé à se fatiguer).
  jusqua(m, 1, 22);
  const dormeurs = m.habitants.filter((h) => !h.fiche.mort && h.litSorte === 'maison' && h.travail?.quart !== 'nuit');
  const auPlusHaut = new Map(dormeurs.map((h) => [h, h.fiche.fatigue]));
  for (let heure = 23; heure <= 24 + 7; heure++) { jusqua(m, 1 + Math.floor(heure / 24), heure % 24); for (const h of dormeurs) auPlusHaut.set(h, Math.max(auPlusHaut.get(h)!, h.fiche.fatigue)); }
  expect(dormeurs.filter((h) => auPlusHaut.get(h)! > 85).length).toBeGreaterThan(dormeurs.length * 0.9);
});

it("travailler : la durée d'un geste suit celle d'un PNJ, et un meilleur outil la raccourcit", () => {
  const m = creerMonde();
  jusqua(m, 1, 9);
  // Un endroit où l'on récolte à la main (une forêt) : une estimation d'au moins une bûche d'ici le soir.
  let p: [number, number] | null = null;
  for (let y = 10; y < 90 && !p; y += 0.5) for (let x = 10; x < 90 && !p; x += 0.5) if (solA(m.terrain, x, y) === Sol.Foret && recolteDuSol(m.terrain, x, y) === 'buche') p = [x, y];
  m.joueur.x = p![0]; m.joueur.y = p![1];
  expect(travailIci(m)).toBeTruthy();
  const g = { sorte: 'recolte', id: 'buche' } as const, main = secondesDuGeste(m, g);
  expect(main).toBeGreaterThan(1);
  // (À sa place, les mains vides : comme n'importe qui.) Avec des outils de mieux en mieux : de plus en plus court (la formule des PNJ).
  donnerPlaceAuJoueur(m.societe, m.societe.places.find((x) => x.role === 'bûcheron' && x.royaume === 'plaines')!);
  m.joueur.x = m.joueur.place!.point[0]; m.joueur.y = m.joueur.place!.point[1];
  const s0 = secondesDuGeste(m, g); ajouter(m.joueur.fiche.sac, 'outil_fer', 1);
  const s1 = secondesDuGeste(m, g);
  expect(s0).toBeLessThanOrEqual(main); expect(s1).toBeLessThan(s0);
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
  const { reserves, reserveIci } = await import('../src/sim/reserves');
  const { deReserve, prendreDans } = await import('../src/sim/contenants');
  const { porteFermee } = await import('../src/sim/joueur');
  const m = creerMonde();
  jusqua(m, 1, 11);
  // La caisse de l'outilleur, de jour, quand il est à l'atelier : ouverte, et on te voit.
  const r = reserves(m).find((x) => x.boutique?.id === 'outillerie_plaines')!;
  expect(m.habitants.some((h) => r.boutique!.tenanciers.includes(h) && Math.abs(h.x - r.batiment!.x) <= r.batiment!.w / 2 && Math.abs(h.y - r.batiment!.y) <= r.batiment!.h / 2)).toBe(true);
  expect(porteFermee(m, r.batiment!)).toBe(false);
  m.joueur.x = r.point[0]; m.joueur.y = r.point[1];
  expect(reserveIci(m)?.nom).toBe(r.nom);
  const caisse = r.boutique!.caisse, bourse = m.joueur.fiche.bourse;
  expect(caisse).toBeGreaterThan(0);
  const c = deReserve(m, r);
  expect(c.aMoi).toBe(false);
  const texte = prendreDans(m, c, 'oeufs', caisse);
  expect(m.joueur.fiche.bourse).toBe(bourse + caisse);
  expect(r.boutique!.caisse).toBe(0);
  expect(texte).toContain("On t'a vu");
  // La nuit, le château (le trésor) est fermé ; la taverne (on y loge) ne l'est pas.
  jusqua(m, 1, 23);
  const t = reserves(m).find((x) => x.royaume === 'plaines')!;
  expect(porteFermee(m, t.batiment!)).toBe(true);
  expect(porteFermee(m, m.terrain.batiments.find((b) => b.type === 'taverne')!)).toBe(false);
});

it("à qui c'est (l'audit) : le roi prend et pose dans son trésor sans voler ; le coffre de son conjoint est le sien ; les saisies s'ouvrent", async () => {
  const { reserves } = await import('../src/sim/reserves');
  const { deReserve, deDepot, prendreDans, poserDans } = await import('../src/sim/contenants');
  const { devenir } = await import('../src/sim/ordres');
  const { depotIci, porteFermee } = await import('../src/sim/joueur');
  const { saisir } = await import('../src/sim/loi');
  const { caserneDe } = await import('../src/sim/lieux');
  const m = creerMonde();
  jusqua(m, 1, 11);
  devenir(m, 'roi', 'plaines');
  const t = deReserve(m, reserves(m).find((x) => x.royaume === 'plaines')!);
  expect(t.aMoi).toBe(true);
  const crimes = m.societe.loi.stats.crimes, tresor = m.economie.tresors.plaines;
  prendreDans(m, t, 'oeufs', 50);
  expect(m.economie.tresors.plaines).toBe(tresor - 50);
  poserDans(m, t, 'oeufs', 20);
  expect(m.economie.tresors.plaines).toBe(tresor - 30);
  expect(m.societe.loi.stats.crimes).toBe(crimes);
  // Le château (son logement) lui est ouvert, même la nuit.
  const chateau = reserves(m).find((x) => x.royaume === 'plaines')!.batiment!;
  // Les saisies : on les retrouve à la caserne, et elles sont au roi.
  m.joueur.fiche.sac.cases[0] = { id: 'buche', n: 3 };
  saisir(m, 'plaines');
  const cas = m.terrain.batiments.find((b) => b.ref === caserneDe('plaines'))!;
  [m.joueur.x, m.joueur.y] = planDeCaserne(cas).saisies;
  const d = depotIci(m)!;
  expect(d?.nom).toContain('saisies');
  const c = deDepot(m, d);
  expect(c.aMoi).toBe(true);
  prendreDans(m, c, 'buche', 3);
  expect(m.joueur.fiche.sac.cases.some((x) => x?.id === 'buche' && x.n === 3)).toBe(true);
  jusqua(m, 1, 23);
  expect(porteFermee(m, chateau)).toBe(false);
  // Le coffre de la maison de son conjoint est à son foyer.
  const h = m.habitants.find((x) => !x.fiche.mort && x.p.maison.startsWith('maison_') && m.societe.maisons.some((y) => y.id === x.p.maison && y.proprietaire === x.p.id))!;
  m.joueur.fiche.conjoint = h.p.id;
  const mb = m.societe.maisons.find((y) => y.id === h.p.maison)!, b = m.terrain.batiments.find((x) => x.ref === mb.id)!;
  expect(porteFermee(m, b)).toBe(false);
  m.joueur.x = b.x; m.joueur.y = b.y;
  expect(deDepot(m, depotIci(m)!).aMoi).toBe(true);
});

it("achever quelqu'un d'assommé est un meurtre, même un recherché (sauf en guerre) ; le joueur garde arrête un recherché", async () => {
  const { frapper } = await import('../src/sim/loi');
  const { donnerPlaceAuJoueur } = await import('../src/sim/societe');
  const m = creerMonde();
  jusqua(m, 1, 11);
  const v = m.habitants.find((x) => !x.fiche.mort && x.p.role === 'fermier')!;
  v.fiche.etoiles.plaines = 1;
  // (Seuls, loin de tout le monde, pour que la cible soit bien celle-là.)
  const place = (h: typeof v) => { h.x = 2; h.y = 2; m.joueur.x = 2; m.joueur.y = 1.85; m.joueur.regard = [0, 1]; };
  // Un passant fait tomber le recherché (pas un crime), puis l'achève : un meurtre.
  v.fiche.pv = 1; place(v); m.joueur.dernierCoup = -99;
  frapper(m);
  expect(v.fiche.koJusqua).not.toBeNull();
  const crimes = m.societe.loi.stats.crimes;
  place(v); m.joueur.dernierCoup = -99;
  frapper(m);
  expect(v.fiche.mort).toBe(true);
  expect(m.societe.loi.stats.crimes).toBe(crimes + 1);
  // Le joueur garde : il l'arrête (une nuit au cachot, plus recherché).
  const w = m.habitants.find((x) => !x.fiche.mort && x.p.role === 'fermier' && x !== v)!;
  w.fiche.etoiles.plaines = 1; w.fiche.pv = 1;
  donnerPlaceAuJoueur(m.societe, m.societe.places.find((p) => estGarde(p) && p.royaume === 'plaines')!);
  place(w); m.joueur.dernierCoup = -99;
  expect(frapper(m)).toContain('arrêtes');
  expect(w.fiche.etoiles.plaines).toBe(0);
});

it('le joueur est un collègue dans sa boutique : ses heures comptent, il se paie sa part de la caisse', async () => {
  const { donnerPlaceAuJoueur } = await import('../src/sim/societe');
  const { commencerTravail } = await import('../src/sim/geste');
  const { saBoutique } = await import('../src/sim/propriete');
  const m = creerMonde();
  jusqua(m, 1, 9);
  donnerPlaceAuJoueur(m.societe, m.societe.places.find((p) => p.role === 'outilleur' && p.royaume === 'plaines')!);
  const b = saBoutique(m)!;
  expect(b?.id).toBe('outillerie_plaines');
  m.joueur.x = m.joueur.place!.point[0]; m.joueur.y = m.joueur.place!.point[1];
  expect(travailIci(m)?.sorte).toBe('boutique');
  b.caisse += 500;
  const bourse = m.joueur.fiche.bourse;
  expect(commencerTravail(m)).toBe('');
  const { avancer, interrompre } = await import('../src/sim/monde');
  for (let i = 0; i < 20; i++) avancer(m, 1, 0, 0);
  expect(b.heures?.joueur ?? 0).toBeGreaterThan(2);
  interrompre(m);
  m.joueur.x += 4; avancer(m, 1, 0, 0);
  expect(m.joueur.fiche.bourse).toBeGreaterThan(bourse);
  expect(b.heures?.joueur ?? 0).toBe(0);
  expect(b.joueurAuTravail).toBeFalsy();
});

it("l'audit, suite : donner de la main à la main ; le conjoint vient vivre chez soi ; le marchand et le tavernier sont des places pour le joueur", async () => {
  const { dePersonne, poserDans, prendreDans } = await import('../src/sim/contenants');
  const { marier } = await import('../src/sim/cour');
  const { maisonA, ageDe } = await import('../src/sim/societe');
  const { lireArdoise, empechement } = await import('../src/sim/joueur');
  const { avisDe } = await import('../src/sim/relations');
  const m = creerMonde();
  jusqua(m, 1, 11);
  // Donner : l'objet passe dans son sac, il s'en souvient ; on ne prend rien ainsi.
  const h = m.habitants.find((x) => !x.fiche.mort && !estDeLaCour(x.p) && !estBandit(x.p) && !x.fiche.conjoint && ageDe(x, m.horloge) >= REGLAGES.vie.ageCouple + 1 && m.societe.maisons.every((y) => y.proprietaire !== x.p.id) && !m.societe.maisons.find((y) => y.id === x.p.maison)?.fonction)!;
  m.joueur.fiche.sac.cases[0] = { id: 'pain', n: 2 };
  m.joueur.fiche.bourse = 100;
  const avant = avisDe(m.societe.relations, h.p.id, 'joueur'), pains = h.fiche.sac.cases.reduce((a, c) => a + (c?.id === 'pain' ? c.n : 0), 0);
  const c = dePersonne(m, h);
  expect(poserDans(m, c, 'pain', 1)).toContain('Tu donnes');
  poserDans(m, c, 'oeufs', 30);
  expect(h.fiche.sac.cases.reduce((a, x) => a + (x?.id === 'pain' ? x.n : 0), 0)).toBe(pains + 1);
  expect(m.joueur.fiche.bourse).toBe(70);
  expect(avisDe(m.societe.relations, h.p.id, 'joueur')).toBeGreaterThan(avant);
  expect(prendreDans(m, c, 'oeufs', 10)).toContain('pas d’or'); expect(m.joueur.fiche.bourse).toBe(70); // (on ne lui prend pas son or : on lui achète, décidé 21/12)
  // Le mariage : il vient vivre dans la maison du joueur.
  const libre = m.societe.maisons.find((x) => !x.proprietaire && !x.fonction && x.royaume === h.p.royaume)!;
  libre.proprietaire = 'joueur';
  m.societe.relations.liens.get(h.p.id)!.set('joueur', { avis: 100, base: 100, raisonDeBase: 'test', souvenirs: [] });
  expect(marier(m, h)).toContain('vient vivre chez toi');
  expect(h.p.maison).toBe(maisonA(m.societe, 'joueur')!.id);
  // Le marchand : une place pour le joueur, avec de quoi acheter sa première marchandise.
  m.horloge.t = REGLAGES.dureeJournee + (7.5 / 24) * REGLAGES.dureeJournee;
  const marchand = ['plaines', 'port', 'montagnes'].flatMap((r) => lireArdoise(m, r).annonces).find((a) => a.place?.role === 'marchand');
  if (marchand) { m.joueur.fiche.bourse = marchand.prix; expect(empechement(m, marchand)).toContain('première marchandise'); }
});

it('le carnet : où aller ensuite (ce qui presse d’abord) ; le graphe des gens (rencontrés, importants en gris, les vrais liens)', async () => {
  const { prochainesEtapes } = await import('../src/sim/etapes');
  const { grapheDesGens, lienEntre } = await import('../src/sim/graphe');
  const m = creerMonde();
  jusqua(m, 1, 10);
  // Un journalier sans le sou : gagner ses premiers œufs, une maison ; recherché et affamé, ça passe devant.
  let e = prochainesEtapes(m);
  expect(e.length).toBeGreaterThan(0);
  expect(e.some((x) => /premiers œufs|place/.test(x.titre))).toBe(true);
  m.joueur.fiche.etoiles.plaines = 1; m.joueur.fiche.faim = 10;
  e = prochainesEtapes(m);
  expect(e[0].titre).toContain('recherché');
  expect(e[1].titre).toContain('faim');
  // Le graphe : personne de rencontré, seulement les importants (en gris), aucun lien.
  let g = grapheDesGens(m);
  expect(g.noeuds.length).toBeGreaterThan(0);
  expect(g.noeuds.every((n) => n.important && !n.rencontre)).toBe(true);
  expect(g.aretes.length).toBe(0);
  // On rencontre un couple : le lien est là (la vérité).
  const a = m.habitants.find((h) => !h.fiche.mort && h.fiche.conjoint && !estDeLaCour(h.p))!, b = m.habitants.find((h) => h.p.id === a.fiche.conjoint)!;
  for (const h of [a, b]) m.joueur.carnet.gens.set(h.p.id, { id: h.p.id, rencontre: 'test', traits: [], vueLe: 'test' });
  g = grapheDesGens(m);
  expect(g.noeuds.filter((n) => n.rencontre).length).toBe(2);
  expect(g.aretes).toContainEqual(expect.objectContaining({ sorte: 'couple' }));
  expect(lienEntre(m, a, b)).toBe('couple');
});

it("une commande a toujours de quoi être payée : son or est mis de côté (la caisse vide ne l'empêche pas)", async () => {
  const { ecrireCommandes, livrer, retirerCommande } = await import('../src/sim/ardoise');
  const m = creerMonde();
  jusqua(m, 1, 9);
  const ar = m.societe.ardoise, b = m.economie.boutiques.find((x) => !x.marche && !x.proprio && x.achete.includes('buche'))!;
  const siennes = () => ar.commandes.filter((c) => c.boutique === b);
  for (const c of siennes()) retirerCommande(ar, c);
  b.caisse = 200; b.stock.buche = 0;
  m.economie.besoins.push({ boutique: b, objet: 'buche' });
  ecrireCommandes(ar, m.economie, 1);
  const c = siennes().find((x) => x.objet === 'buche')!;
  expect(c.reserve).toBe(c.n * c.prixUnite);
  // L'or de ses commandes a quitté la caisse pour la réserve : rien ne s'est perdu.
  expect(b.caisse + (b.reserve ?? 0)).toBe(200);
  expect(b.reserve).toBe(siennes().reduce((a, x) => a + x.reserve, 0));
  // La caisse se vide (l'impôt, les paies…) : la commande se paie quand même.
  b.caisse = 0;
  const sac = { taille: 'sac' as const, cases: Array(18).fill(null) }; sac.cases[0] = { id: 'buche' as const, n: c.n };
  const bourse = { bourse: 0 }, du = c.n * c.prixUnite;
  expect(livrer(ar, c, sac, bourse, 1, 'test')).toBe(du / c.prixUnite);
  expect(bourse.bourse).toBe(du);
  // Retirées sans être livrées : leur or revient à la caisse.
  const reste = b.reserve ?? 0;
  for (const d of siennes()) retirerCommande(ar, d);
  expect(b.caisse).toBe(reste);
  expect(b.reserve ?? 0).toBe(0);
});
