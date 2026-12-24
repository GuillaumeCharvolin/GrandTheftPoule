// Les rôles (décidé, 24/12 : plus de grades) : qui choisit pour chacun, et parmi qui ; les votes et l'avantage de la famille ; une vieille partie se convertit.
import { expect, it } from 'vitest';
import { creerMonde, type Monde } from '../src/sim/monde';
import { devenir } from '../src/sim/ordres';
import { lancerRaids } from '../src/sim/guerre';
import { acte } from '../src/sim/relations';
import { ordresPour } from '../src/sim/ordres';
import { charger, sauver } from '../src/sim/sauvegarde';
import { donnerPlaceAuJoueur, nominations, personne } from '../src/sim/societe';
import { enterrer } from '../src/sim/societe/familles';
import { CHOIX } from '../src/sim/societe/commun';
import { estNoble } from '../src/sim/capacites';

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
    const m = creerMonde(), pl = place(m, 'roi'), cour = m.habitants.filter((h) => h.p.role === 'chevalier' && h.p.royaume === 'plaines');
    const isaure = cour.find((h) => h.p.parents?.includes(pl.titulaire!))!;
    // À avis égaux (et sans leurs traits), c'est le lien qui compte.
    for (const x of cour) { x.fiche.traits.length = 0; for (const y of cour) if (x !== y) { const l = m.societe.relations.liens.get(x.p.id)?.get(y.p.id); if (l) { l.avis = 0; l.base = 0; l.souvenirs = []; } } }
    if (deteste) for (const x of cour) if (x !== isaure) for (let k = 0; k < 3; k++) aime(m, x.p.id, personne(isaure), -100);
    meurt(m, pl.titulaire); matin(m);
    expect(qui(m, pl.titulaire).p.role).toBe('roi'); expect(cour.length).toBe(4);
    return pl.titulaire === isaure.p.id;
  };
  expect(vote(false)).toBe(true);
  expect(vote(true)).toBe(false);
});

it('épouser le roi : candidat au trône sans être chevalier, avec un avantage, pas un droit', () => {
  const m = creerMonde(), pl = place(m, 'roi', 'port'), cour = m.habitants.filter((h) => estNoble(h.p) && h.p.royaume === 'port');
  m.joueur.fiche.conjoint = pl.titulaire;
  meurt(m, pl.titulaire);
  for (const x of cour) if (!x.fiche.mort) for (let k = 0; k < 3; k++) aime(m, x.p.id, J, 100);
  matin(m);
  expect(pl.titulaire).toBe('joueur'); expect(m.joueur.fiche.hautsFaits).toContain('est devenu roi');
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
