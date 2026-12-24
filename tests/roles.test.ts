// Les rôles (décidé, 24/12 : plus de grades) : qui choisit pour chacun, et parmi qui ; les votes et l'avantage de la famille ; une vieille partie se convertit.
import { expect, it } from 'vitest';
import { creerMonde, type Monde } from '../src/sim/monde';
import { devenir } from '../src/sim/ordres';
import { lancerRaids } from '../src/sim/guerre';
import { acte } from '../src/sim/relations';
import { ordresPour } from '../src/sim/ordres';
import { charger, sauver } from '../src/sim/sauvegarde';
import { annonces, donnerPlaceAuJoueur, nominations, personne } from '../src/sim/societe';
import { leRoiDecideDuNombre } from '../src/sim/societe/pouvoir';
import { REGLAGES } from '../src/sim/reglages';
import { enterrer, naissances } from '../src/sim/societe/familles';
import { CHOIX } from '../src/sim/societe/commun';
import { estDeLaCour, estNoble } from '../src/sim/capacites';

const place = (m: Monde, role: string, r = 'plaines') => m.societe.places.find((p) => p.role === role && p.royaume === r)!;
const qui = (m: Monde, id: string | null) => m.habitants.find((h) => h.p.id === id)!;
const meurt = (m: Monde, id: string | null) => { const h = qui(m, id); h.fiche.mort = true; h.vie.cause = 'violence'; enterrer(m.societe, m.habitants, m.economie, m.horloge, h); };
const matin = (m: Monde) => nominations(m.societe, m.habitants, m.economie, m.horloge);
const J = { id: 'joueur', traits: [] };
const aime = (m: Monde, id: string | null, x: { id: string; traits: string[] }, n: number) => acte(m.societe.relations, personne(qui(m, id)), x, n, 'test');

it('une seule place de roi, de capitaine et d’intendant par royaume, un chef par bande ; personne ne garde un ancien rôle', () => {
  const m = creerMonde();
  for (const r of ['plaines', 'port', 'montagnes']) for (const role of ['roi', 'capitaine', 'intendant']) expect(m.societe.places.filter((p) => p.role === role && p.royaume === r).length).toBe(1);
  for (const camp of ['camp_lac', 'camp_foret', 'camp_montagne']) expect(m.societe.places.filter((p) => p.role === 'chef de bande' && p.camp === camp).length).toBe(1);
  expect(m.habitants.some((h) => h.p.role === 'noblesse' || 'grade' in h.p)).toBe(false);
  for (const c of Object.values(CHOIX)) expect(!!c.par !== !!c.vote).toBe(true);
});

it('le capitaine : le roi le choisit parmi ses gardes ; sans roi, la place attend ; sans capitaine, pas de raid', () => {
  const m = creerMonde(), pl = place(m, 'capitaine'), roi = place(m, 'roi').titulaire;
  meurt(m, pl.titulaire);
  // Pas de raid sans capitaine, même quand il y a de quoi.
  m.societe.guerre.embuscades['camp_lac|plaines'] = 99; lancerRaids(m);
  expect(m.societe.guerre.raids.filter((x) => x.de === 'plaines').length).toBe(0);
  donnerPlaceAuJoueur(m.societe, m.societe.places.find((p) => p.role === 'garde' && p.royaume === 'plaines')!);
  aime(m, roi, J, 100); aime(m, roi, J, 100);
  qui(m, roi).fiche.mort = true; matin(m); // (mort ce matin même : personne pour choisir)
  expect(pl.titulaire).toBeNull();
  qui(m, roi).fiche.mort = false; matin(m);
  expect(pl.titulaire).toBe('joueur');
  expect(m.societe.places.filter((p) => p.titulaire === 'joueur').length).toBe(1);
});

it('le roi remplace son capitaine par un garde qu’il préfère nettement (le joueur aussi peut l’être)', () => {
  const m = creerMonde(), pl = place(m, 'capitaine', 'port'), roi = place(m, 'roi', 'port').titulaire;
  const ancien = pl.titulaire!, g = m.habitants.find((h) => h.p.role === 'garde' && h.p.royaume === 'port')!;
  aime(m, roi, personne(qui(m, ancien)), -100); for (let k = 0; k < 3; k++) aime(m, roi, personne(g), 100);
  matin(m);
  expect(pl.titulaire).not.toBe(ancien); expect(qui(m, ancien).p.role).toBe('journalier');
  expect(qui(m, pl.titulaire).p.role).toBe('capitaine');
});

it('le roi est voté par la cour : la famille a un avantage, mais un enfant détesté perd', () => {
  const vote = (deteste: boolean) => {
    const m = creerMonde(), pl = place(m, 'roi'), cour = m.habitants.filter((h) => ['chevalier', 'intendant'].includes(h.p.role) && h.p.royaume === 'plaines');
    const isaure = cour.find((h) => h.p.parents?.includes(pl.titulaire!))!;
    // À avis égaux (et sans leurs traits), c'est le lien qui compte.
    for (const x of cour) { x.fiche.traits.splice(0, 99, 'noble'); for (const y of cour) if (x !== y) { const l = m.societe.relations.liens.get(x.p.id)?.get(y.p.id); if (l) { l.avis = 0; l.base = 0; l.souvenirs = []; } } }
    if (deteste) for (const x of cour) if (x !== isaure) for (let k = 0; k < 3; k++) aime(m, x.p.id, personne(isaure), -100);
    m.societe.hasard = () => 0;
    meurt(m, pl.titulaire); matin(m);
    expect(qui(m, pl.titulaire).p.role).toBe('roi'); expect(cour.length).toBe(5);
    return pl.titulaire === isaure.p.id;
  };
  expect(vote(false)).toBe(true);
  expect(vote(true)).toBe(false);
});

it('épouser le roi n’anoblit pas : pas de trône sans être noble ; noble, un avantage au vote', () => {
  for (const noble of [false, true]) {
    const m = creerMonde(), pl = place(m, 'roi', 'port'), cour = m.habitants.filter((h) => estDeLaCour(h.p) && h.p.royaume === 'port');
    m.joueur.fiche.conjoint = pl.titulaire; if (noble) m.joueur.fiche.traits.push('noble');
    meurt(m, pl.titulaire);
    for (const x of cour) if (!x.fiche.mort) for (let k = 0; k < 3; k++) aime(m, x.p.id, J, 100);
    matin(m);
    expect(pl.titulaire === 'joueur').toBe(noble); expect(m.joueur.fiche.hautsFaits.includes('est devenu roi')).toBe(noble);
  }
});

const nobles = (m: Monde, r = 'plaines') => m.habitants.filter((h) => !h.fiche.mort && h.p.royaume === r && estNoble(h.fiche));
it('la cour s’éteint : le village élit un roi, il est anobli ; puis il se choisit un intendant et un capitaine', () => {
  const m = creerMonde();
  for (const h of [...nobles(m), qui(m, place(m, 'capitaine').titulaire)]) meurt(m, h.p.id);
  expect(nobles(m).length).toBe(0);
  matin(m);
  const roi = qui(m, place(m, 'roi').titulaire);
  expect(roi.p.role).toBe('roi'); expect(estNoble(roi.fiche)).toBe(true); expect(m.societe.journal.join()).toContain('village');
  expect(place(m, 'intendant').titulaire).toBeTruthy(); expect(place(m, 'capitaine').titulaire).toBeTruthy();
  // (Pas de chevalier sans noble.)
  expect(m.societe.places.filter((p) => p.role === 'chevalier' && p.royaume === 'plaines' && p.titulaire).length).toBe(0);
});

it('l’intendant et les chevaliers : le roi les prend parmi les nobles', () => {
  const m = creerMonde(), it = place(m, 'intendant'), chev = place(m, 'chevalier');
  meurt(m, it.titulaire); matin(m);
  expect(estNoble(qui(m, it.titulaire).fiche)).toBe(true);
  const j = m.habitants.find((h) => h.p.role === 'fermier' && h.p.royaume === 'plaines' && !h.fiche.mort)!;
  if (chev.titulaire) meurt(m, chev.titulaire);
  j.fiche.traits.push('noble'); matin(m);
  expect(j.p.role).toBe('chevalier');
});

it('le roi décide du nombre : trésor vide, il ferme les places (et on ne reprend pas une place impayée) ; trésor plein, il en ouvre', () => {
  const m = creerMonde(), soc = m.societe, ouvertes = (role: string) => soc.places.filter((p) => p.role === role && p.royaume === 'plaines' && !p.fermee).length;
  const decide = () => leRoiDecideDuNombre(soc, m.habitants, m.economie, m.horloge), g0 = ouvertes('garde');
  meurt(m, m.habitants.find((h) => h.p.role === 'garde' && h.p.royaume === 'plaines')!.p.id);
  expect(annonces(soc, 'plaines').some((a) => a.place?.role === 'garde')).toBe(true);
  const impaye = (n: number) => { for (const h of m.habitants) if (h.p.role === 'garde' && h.p.royaume === 'plaines') h.eco.impaye = n; };
  m.economie.tresors.plaines = 100; impaye(2); decide();
  expect(ouvertes('garde')).toBe(g0 - 1); expect(annonces(soc, 'plaines').some((a) => a.place?.role === 'garde')).toBe(false);
  soc.heureVue = 24 * 10; for (const p of soc.places) p.prisLe = -99;
  decide(); expect(ouvertes('garde')).toBe(g0 - 2);
  m.economie.tresors.plaines = 9000; impaye(0); decide(); decide();
  expect(ouvertes('garde')).toBe(g0 - 1); // (une à la fois, tant que personne ne l'a prise)
  const f = m.habitants.find((h) => h.p.role === 'fermier' && h.p.royaume === 'plaines')!; f.fiche.traits.push('noble');
  const c0 = ouvertes('chevalier'); decide(); expect(ouvertes('chevalier')).toBe(c0 + 1);
  matin(m); expect(f.p.role).toBe('chevalier');
  // Le joueur roi : personne ne le fait à sa place, il le dit à son intendant.
  devenir(m, 'roi', 'plaines'); const n = ouvertes('garde'); m.economie.tresors.plaines = 0; decide(); expect(ouvertes('garde')).toBe(n);
  const o = ordresPour(m, qui(m, place(m, 'intendant').titulaire)).find((x) => x.texte.includes('Les gardes et les chevaliers'))!;
  o.choix[0].faire(); expect(ouvertes('garde')).toBe(n + 1); o.choix[1].faire(); expect(ouvertes('garde')).toBe(n);
});

it('noble par son père, jamais par sa mère ni par le mariage', () => {
  const m = creerMonde(), soc = m.societe, ne = (pere: boolean) => {
    const c = m.habitants.find((h) => h.p.genre === 'H' && h.fiche.conjoint && !estNoble(h.fiche) && soc.maisons.some((x) => x.id === h.p.maison) && (() => { const f = qui(m, h.fiche.conjoint); return f?.p.genre === 'F' && f.p.maison === h.p.maison && Math.min(...[h, f].map((x) => -x.vie.naissance)) < 38 * REGLAGES.vie.anneeEnJours; })())!, f = qui(m, c.fiche.conjoint);
    (pere ? c : f).fiche.traits.push('noble');
    for (const h of m.habitants) if (h.p.parents?.includes(c.p.id) || h.p.parents?.includes(f.p.id)) h.p.parents = []; // (leurs grands enfants ne comptent plus)
    for (const x of [c, f]) { x.fiche.bourse = 5000; x.vie.derniereNaissance = -99; }
    soc.maisons.find((x) => x.id === c.p.maison)!.stade = 3;
    const n = m.habitants.length;
    for (let k = 0; k < 400 && !m.habitants.slice(n).some((h) => h.p.parents?.includes(c.p.id)); k++) naissances(soc, m.habitants, m.horloge, 1);
    const e = m.habitants.slice(n).find((h) => h.p.parents?.includes(c.p.id))!;
    expect(estNoble((pere ? f : c).fiche)).toBe(false);
    return estNoble(e.fiche);
  };
  expect(ne(true)).toBe(true); expect(ne(false)).toBe(false);
});

it('la bande vote pour son chef, parmi les bandits', () => {
  const m = creerMonde(), pl = m.societe.places.find((p) => p.role === 'chef de bande' && p.camp === 'camp_lac')!;
  meurt(m, pl.titulaire); matin(m);
  expect(qui(m, pl.titulaire).p.role).toBe('chef de bande'); expect(qui(m, pl.titulaire).p.maison).toBe('camp_lac');
});

it('le joueur roi nomme lui-même son capitaine, en face d’un de ses gardes', () => {
  const m = creerMonde(), pl = place(m, 'capitaine');
  devenir(m, 'roi', 'plaines'); meurt(m, pl.titulaire); matin(m);
  expect(pl.titulaire).toBeNull(); expect(m.societe.evenementsJoueur.join()).toContain("Tu n'as plus de capitaine");
  const g = m.habitants.find((h) => h.p.role === 'garde' && h.p.royaume === 'plaines')!;
  const o = ordresPour(m, g).find((x) => x.texte.includes('Lui donner une place'))!;
  expect(o.choix.map((c) => c.texte)).toEqual(['la place de capitaine']);
  o.choix[0].faire();
  expect(pl.titulaire).toBe(g.p.id); expect(g.p.role).toBe('capitaine');
});

it('une partie de la version 11 (avec des grades) se charge : chacun a son rôle', () => {
  const m = creerMonde(), d = JSON.parse(sauver(m)) as { version: number; objets: { t: string; v: Record<string, unknown> }[] };
  const avant: Record<string, [string, string]> = { roi: ['noblesse', 'roi'], chevalier: ['noblesse', 'héritier'], capitaine: ['garde', 'capitaine'], garde: ['garde', 'sergent'], 'chef de bande': ['bandit', 'chef'], bandit: ['bandit', 'lieutenant'] };
  for (const o of d.objets) if (o.t === 'O' && typeof o.v.role === 'string' && avant[o.v.role] && ('travail' in o.v)) { const [role, grade] = avant[o.v.role as string]; o.v.role = role; o.v.grade = grade; }
  d.version = 11;
  const c = charger(JSON.stringify(d));
  expect(c.habitants.map((h) => h.p.role)).toEqual(m.habitants.map((h) => h.p.role));
  expect(c.societe.places.map((p) => p.role)).toEqual(m.societe.places.map((p) => p.role));
});
