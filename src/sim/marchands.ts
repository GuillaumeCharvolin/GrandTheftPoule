// Les marchands (décidé : « tous les marchands choisissent où aller poser leur étal, ceux de place compris ») : une seule règle.
// Quand il arrive sur une place, et chaque matin à son étal, un marchand compare : ce que son étal gagnerait ici (les affaires de la place,
// partagées entre ses étals), et ce qu'il gagnerait en partant (vendre ailleurs ce qu'il a, y trouver de quoi revendre, y tenir son étal), moins le
// danger de la route (tout ce qu'il a est sur lui).
// Mieux ailleurs : il replie son étal (toute sa marchandise dans son sac) et prend la route. Sinon : il pose son étal ici.
import { pointPraticable, praticable, trouverChemin, type Navigation } from './chemins';
import { achatDans, venteDans, acheterA, affairesDe, dist, etalDe, etalsDe, ouvrirEtal, prixAchat, prixVente, replierEtal, ROYAUMES, TOUT, vendreA, type Boutique, type Economie } from './economie';
import { enTrop } from './garder';
import type { Pt } from './geo';
import type { Habitant } from './habitants';
import { ajouter, OBJETS, placeEnGardantUneCase, repasDansLeSac, retirer, type IdObjet, type Sac } from './objets';
import { REGLAGES } from './reglages';
import { vitesseSur } from './terrain';
import { a as aLeTrait } from './traits';

const E = REGLAGES.economie, FIN = REGLAGES.journee.finBoutique;
type Lot = [IdObjet, number][];
const lotDu = (s: Partial<Record<IdObjet, number>>): Lot => (Object.entries(s) as Lot).filter(([, n]) => n > 0);

/** Un marchand sur la route, à chaque place : il vend tout, et achète ce qui vaut plus cher ailleurs (omniscient, décidé). */
export function commercer(eco: Economie, h: Habitant): Set<IdObjet> {
  const e = h.eco, r = (h.travail?.points ?? []).length ? quelMarche(eco, h) : null;
  if (!r) return new Set();
  // Les commandes de l'ardoise d'abord (décidé : les marchands remplissent les commandes et relient les ardoises).
  const garde = eco.surCommerce?.(h, r) ?? new Set<IdObjet>();
  for (const c of [...h.fiche.sac.cases]) {
    if (!c || c.id === 'pain' || garde.has(c.id)) continue;
    const paye = e.prixPaye[c.id] ?? 0;
    // Il ne revend qu'avec un bénéfice… sauf s'il n'a plus de quoi manger (alors il vend à perte).
    const besoin = h.fiche.bourse < E.journee && repasDansLeSac(h.fiche.sac) < E.reserveRepas + (aLeTrait(h.fiche.traits, 'a connu la faim') ? REGLAGES.traits.reserveFaim : 0);
    if (besoin || prixAchat(eco, r, c.id) >= paye * (1 + E.margeMarchand / 2)) vendreA(eco, r, h.fiche.sac, h.fiche, c.id, c.n, e);
  }
  const budget = { bourse: Math.floor(Math.max(0, h.fiche.bourse - E.journee * 3) * 0.5) };
  h.fiche.bourse -= budget.bourse;
  const gains = TOUT.filter((id) => (r.stock[id] ?? 0) > 0).map((id) => {
    const ailleurs = Math.max(...ROYAUMES.filter((x) => x !== r.royaume).map((x) => achatDans(eco, x, id)));
    return { id, gain: ailleurs - prixVente(eco, r, id) };
  }).filter((g) => g.gain > E.margeMarchand * prixVente(eco, r, g.id)).sort((a, b) => b.gain / prixVente(eco, r, b.id) - a.gain / prixVente(eco, r, a.id));
  for (const g of gains.slice(0, 3)) if (acheterA(eco, r, h.fiche.sac, budget, g.id, Math.min(60, placeEnGardantUneCase(h.fiche.sac, g.id)))) e.prixPaye[g.id] = prixVente(eco, r, g.id);
  h.fiche.bourse += budget.bourse;
  // Et de quoi manger pour la route.
  for (const id of ['pain', 'plat_poisson', 'plat_mouton', 'mouton', 'poisson'] as IdObjet[]) if (repasDansLeSac(h.fiche.sac) < E.achatRepas) acheterA(eco, r, h.fiche.sac, h.fiche, id, E.achatRepas);
  return garde;
}
function quelMarche(eco: Economie, h: Habitant): Boutique | null {
  let best: Boutique | null = null, d = 1.2;
  for (const b of eco.boutiques) if (b.marche) { const dd = dist(h, b.point); if (dd < d) { d = dd; best = b; } }
  return best;
}

/** Sur la place de quel royaume est-on ? */
export const placeIci = (eco: Economie, x: number, y: number): string | null => ROYAUMES.find((r) => { const p = eco.placesDeMarche[r]; return !!p && Math.hypot(p[0] - x, p[1] - y) < REGLAGES.portees.marche; }) ?? null;
/** Les autres marchands en route vers cette place (les marchands se parlent : ils ne se suivent pas tous au même endroit). */
const enRoute = (tous: Habitant[], h: Habitant, r: string): number => tous.filter((x) => x !== h && !x.fiche.mort && x.p.role === 'marchand' && x.travail?.facon === 'tournee' && x.eco.vers === r).length;
/** Ce qu'un étal de plus (le sien) gagnerait par heure sur cette place : ce qu'elle rapporte d'ordinaire, partagé entre ses étals (et ceux
 *  qui arrivent) ; loin de chez soi, la journée est plus courte (`retour` : le trajet du soir, en heures, refait le matin). */
const parHeure = (eco: Economie, tous: Habitant[], h: Habitant, r: string, retour: number): number =>
  ((affairesDe(eco, r).parHeure ?? 0) / (etalsDe(eco, r).filter((b) => b.proprio !== h).length + enRoute(tous, h, r) + 1)) * Math.max(0, 1 - retour / (FIN - 8));
/** Tout tient-il dans ce sac ? (On ne replie pas un étal pour en perdre la moitié.) */
export function toutTient(sac: Sac, lot: Lot): boolean {
  const essai: Sac = { ...sac, cases: sac.cases.map((c) => c && { ...c }) };
  return lot.every(([id, n]) => ajouter(essai, id, n) === n);
}

/** Où aller (null : rester ici) : la place où il gagnerait le plus, rapporté au temps de trajet (`duree` : en heures de jeu) ; il doit pouvoir
 *  rentrer chez lui le soir, et l'on ne va pas chez l'ennemi. */
export function meilleurePlace(eco: Economie, tous: Habitant[], h: Habitant, ici: string, duree: (a: Pt, b: Pt) => number, heure: number): { royaume: string; point: Pt } | null {
  const depuis: Pt = eco.placesDeMarche[ici] ?? [h.x, h.y], chezLui = eco.placesDeMarche[h.p.royaume] ?? depuis;
  const porte: Partial<Record<IdObjet, number>> = { ...(etalDe(eco, h)?.stock ?? {}) };
  for (const c of h.fiche.sac.cases) if (c && OBJETS[c.id].sorte !== 'nourriture') porte[c.id] = (porte[c.id] ?? 0) + c.n;
  const jusqua = (t2: number) => Math.min(FIN, E.marchandRentre - t2);
  const t0 = duree(depuis, chezLui), rester = parHeure(eco, tous, h, ici, t0) * Math.max(0, jusqua(t0) - heure);
  // Le danger de la route : tout ce qu'il a sera sur lui.
  const risque = E.risqueDeLaRoute * (h.fiche.bourse + lotDu(porte).reduce((s, [id, n]) => s + n * achatDans(eco, ici, id), 0));
  let best: { royaume: string; point: Pt } | null = null, bs = 0;
  for (const r of ROYAUMES) {
    const p = eco.placesDeMarche[r];
    if (!p || r === ici || eco.ennemis?.has(`${h.p.royaume}|${r}`) || eco.ennemis?.has(`${r}|${h.p.royaume}`)) continue;
    const etals = etalsDe(eco, r).filter((b) => !b.etalDuJoueur), point = etals[0]?.point ?? p;
    const t1 = duree(depuis, point), t2 = duree(point, chezLui);
    if (heure + t1 + 1 + t2 > E.marchandRentre) continue;
    // Vendre là-bas ce qu'il a : ce qu'on l'y paie de plus que ce qu'il en tirerait ici, à son étal, tant qu'on a de l'or là-bas.
    // (Sans étal là-bas, il vendra au sien, à son prix de vente, aux boutiques du royaume.)
    const paye = (id: IdObjet) => (etals.length ? achatDans(eco, r, id) : venteDans(eco, r, id));
    const clients = etals.length ? etals : eco.boutiques.filter((b) => b.royaume === r && !b.marche && !b.armurerie);
    let or = clients.reduce((s, b) => s + Math.max(0, b.caisse - E.journee), 0), vente = 0;
    for (const [id, n] of lotDu(porte).map(([id, n]) => [id, n, paye(id)] as const).sort((x, y) => y[2] - x[2]).map(([id, n]) => [id, n] as const)) {
      const la = paye(id), k = Math.min(n, E.stockMaxMarche, Math.floor(or / la)); or -= k * la;
      vente += k * Math.max(0, la - venteDans(eco, ici, id));
    }
    // Y trouver de quoi revendre ailleurs (avec la moitié de sa bourse ; il faudra encore le trajet).
    let achat = 0;
    for (const id of TOUT) for (const b of etals) {
      const prix = prixVente(eco, b, id), n = Math.min(b.stock[id] ?? 0, 20, Math.floor(h.fiche.bourse / 2 / prix));
      if (n > 0) for (const x of ROYAUMES) if (x !== r && eco.placesDeMarche[x]) achat = Math.max(achat, (n * (achatDans(eco, x, id) - prix) * t1) / (t1 + duree(point, eco.placesDeMarche[x]!)));
    }
    const gain = (vente + achat) / (enRoute(tous, h, r) + 1) + parHeure(eco, tous, h, r, t2) * Math.max(0, jusqua(t2) - heure - t1) - rester - risque;
    if (gain / (t1 + 0.5) > bs) { bs = gain / (t1 + 0.5); best = { royaume: r, point }; }
  }
  h.eco.vers = best?.royaume;
  return best;
}

/** En route vers une place. (Deux fois le même point : arrivé, il commerce et choisit de nouveau ; le matin, il repart de là où il voulait aller.) */
function partirVers(h: Habitant, nv: Navigation, p: Pt): void {
  const q = pointPraticable(nv, p[0], p[1], 1) ?? p, vers: Pt = [q[0], q[1]]; // (une copie : la recherche garde les siens en mémoire)
  h.travail = { nom: 'le commerce', facon: 'tournee', points: [vers, vers] };
}
/** La durée d'un trajet à pied, en heures de jeu (le chemin le plus court, gardé en mémoire). */
const DUREES = new WeakMap<Navigation, Map<string, number>>();
function dureeEntre(nv: Navigation, a: Pt, b: Pt): number {
  let memo = DUREES.get(nv); if (!memo) { memo = new Map(); DUREES.set(nv, memo); }
  const cle = `${a[0].toFixed(1)},${a[1].toFixed(1)}|${b[0].toFixed(1)},${b[1].toFixed(1)}`;
  const deja = memo.get(cle); if (deja !== undefined) return deja;
  const ch = trouverChemin(nv, a, b);
  let s = Infinity;
  if (ch) { s = 0; for (let i = 1; i < ch.length; i++) s += Math.hypot(ch[i][0] - ch[i - 1][0], ch[i][1] - ch[i - 1][1]) / vitesseSur(nv.t, ch[i][0], ch[i][1]); }
  const h = s / REGLAGES.vitesseMarchePnj / (REGLAGES.dureeJournee / 24);
  memo.set(cle, h);
  return h;
}

/** Arrivé sur une place, sur la route : il commerce avec les étals, puis repart ou pose le sien. */
export function arriverSurUnePlace(eco: Economie, tous: Habitant[], h: Habitant, nv: Navigation, jour: number, heure: number): void {
  const garde = commercer(eco, h), ici = placeIci(eco, h.x, h.y);
  if (!ici) { partirVers(h, nv, eco.placesDeMarche[h.p.royaume] ?? [h.x, h.y]); return; }
  const v = meilleurePlace(eco, tous, h, ici, (a, b) => dureeEntre(nv, a, b), heure);
  if (v) { partirVers(h, nv, v.point); return; }
  // Trop tard pour s'installer : il rentre.
  if (heure > FIN - 1) { partirVers(h, nv, ici !== h.p.royaume ? eco.placesDeMarche[h.p.royaume]! : [h.x, h.y]); return; }
  const b = ouvrirEtal(eco, h, ici, (q) => praticable(nv, q[0], q[1]));
  for (const [id, n] of marchandise(h, garde)) b.stock[id] = (b.stock[id] ?? 0) + retirer(h.fiche.sac, id, n);
  h.travail = { nom: 'son étal', facon: 'boutique', points: [[...(pointPraticable(nv, b.point[0], b.point[1], 1) ?? b.point)] as Pt] };
  h.eco.peseLe = jour;
}
/** Ce qu'un marchand met à son étal : tout, sauf ses repas et ce qu'il porte pour une commande. */
const marchandise = (h: Habitant, garde: Set<IdObjet>): Lot => enTrop(h.fiche.sac.cases.flatMap((c) => (c ? [[c.id, c.n] as [IdObjet, number]] : [])), { repas: REGLAGES.deLaMain.repasGardes, de: (id) => (id === 'poule' || garde.has(id) ? Infinity : 0) });

/** Chaque matin, à son étal : rester, ou le replier pour aller là où l'on gagne plus. */
export function peserSonEtal(eco: Economie, tous: Habitant[], h: Habitant, nv: Navigation, jour: number, heure: number): void {
  if (h.eco.peseLe === jour) return;
  h.eco.peseLe = jour;
  const b = etalDe(eco, h);
  if (!b || affairesDe(eco, b.royaume).parHeure === undefined || !toutTient(h.fiche.sac, lotDu(b.stock))) return;
  const v = meilleurePlace(eco, tous, h, b.royaume, (a, b) => dureeEntre(nv, a, b), heure);
  if (!v) return;
  for (const [id] of lotDu(b.stock)) h.eco.prixPaye[id] = prixAchat(eco, b, id);
  replierEtal(eco, b);
  partirVers(h, nv, v.point);
}
