// L'intendant (décidé, 24/12 : un par royaume, choisi par le roi ; le joueur peut l'être) : il lève l'impôt, et tient la caisse de la louée.
// Rien à distance : l'or qu'on lui donne, il le porte sur lui, puis le dépose au trésor (`porterPour`, `deposerAuxCoffres`) ; on peut donc le
// lui voler en chemin. Au joueur, personne ne tient de comptes : il le dépose, ou il le garde.
import { accord, pronom } from '../mots';
import { gardeDeBase } from '../capacites';
import { aUnRoi, ROYAUMES_DE_LA_CARTE } from '../lieux';
import { confier, finir, suivre } from '../cerveau';
import { aSoi, idDuTresor, impotSur, porterPour, tauxImpot, type Economie } from '../economie';
import { type Pt } from '../geo';
import { arriveA, nom, present, librePourUneMission, type Habitant } from '../habitants';
import { REGLAGES } from '../reglages';
import { acte } from '../relations';
import { lireHeure, type Horloge } from '../temps';
import { type JoueurVu, type Societe, type Tournee, TAVERNES, il, leJoueur, noter, personne, vivants } from './commun';

/** Celui qui lève l'impôt ou tient la caisse : un PNJ, ou le joueur. */
type Intendant = Habitant | 'joueur';
const debout = (j: JoueurVu): boolean => !j.fiche.mort && !j.fiche.prisonnier && j.fiche.koJusqua === null;
/** Libre pour la louée ou la tournée (porter de l'or au trésor peut attendre : il ira ensuite). */
const libre = (h: Habitant, t: number): boolean => librePourUneMission(h, t) || (present(h, t) && !h.vie.reaction && h.vie.mission?.sorte === 'tresor');
/** L'intendant d'un royaume, s'il y en a un en état d'agir. */
function intendantDe(soc: Societe, habitants: Habitant[], r: string, t: number): Intendant | null {
  const pl = soc.places.find((p) => p.role === 'intendant' && p.royaume === r && p.titulaire);
  if (pl?.titulaire === 'joueur') return soc.joueur && debout(soc.joueur) ? 'joueur' : null;
  return habitants.find((h) => h.p.id === pl?.titulaire && present(h, t)) ?? null;
}
/** On lui remet de l'or pour le royaume, de la main à la main. */
function encaisser(soc: Societe, qui: Intendant, r: string, k: number): void {
  if (qui === 'joueur') soc.joueur!.fiche.bourse += k;
  else { qui.fiche.bourse += k; porterPour(qui, idDuTresor(r), k); }
}

// ─── La caisse de la louée : les maisons et les places s'y paient (décidé, 24/12 : sans intendant, pas de vente ce jour-là) ───

/** L'intendant est-il à la taverne de son royaume, pour encaisser ? */
export function intendantALaLouee(soc: Societe, habitants: Habitant[], r: string, t: number): Intendant | null {
  const qui = intendantDe(soc, habitants, r, t), tav = soc.placeur.taverne(r), p = qui === 'joueur' ? soc.joueur! : qui;
  return qui && tav && p && Math.hypot(p.x - tav.x, p.y - tav.y) < REGLAGES.vie.aLaTaverne ? qui : null;
}
/** Payer une place ou une maison à la louée : l'or passe à l'intendant. Faux s'il n'est pas là. (Le joueur
 *  intendant ne se vend rien à lui-même : personne ne saurait s'il a payé.) Au comptoir, sans roi, c'est la caisse de la guilde, sur place. */
export function payerALaLouee(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge, r: string, k: number, acheteur: Intendant, quoi: string): boolean {
  const f = acheteur === 'joueur' ? soc.joueur!.fiche : acheteur.fiche;
  if (k > 0 && aUnRoi(r)) {
    const qui = intendantALaLouee(soc, habitants, r, horloge.t);
    if (!qui || (qui === 'joueur' && acheteur === 'joueur')) return false;
    encaisser(soc, qui, r, k);
    if (qui === 'joueur' && acheteur !== 'joueur') soc.evenementsJoueur.push(`📜 ${acheteur.p.prenom} te paie ${quoi} : +${k} œufs d'or, à porter au trésor.`);
  } else eco.tresors[r] += k;
  f.bourse -= k;
  return true;
}
/** Le matin, s'il y a de quoi vendre dans son royaume (`aVendre`), l'intendant part tenir la caisse à la taverne. */
export function tenirLaCaisse(soc: Societe, habitants: Habitant[], horloge: Horloge, aVendre: (r: string) => boolean): void {
  for (const r of ROYAUMES_DE_LA_CARTE) {
    const qui = intendantDe(soc, habitants, r, horloge.t), tav = soc.placeur.taverne(r);
    if (!qui || !tav || !aVendre(r)) continue;
    if (qui === 'joueur') soc.evenementsJoueur.push(`📜 Il y a de quoi vendre à la louée : sois à la taverne de 7 h à 9 h, on te paiera (sans toi, pas de vente).`);
    else if (libre(qui, horloge.t)) qui.vie.mission = confier('encaisse', soc.placeur.praticable([tav.x, tav.y], 2), [6, 10], { activite: 'tient la caisse de la louée', bulle: '📜', raison: `Quand une maison ou une place est à vendre · Si ${pronom(qui.p)} est intendant · Alors ${pronom(qui.p)} va encaisser à la louée` });
  }
}
/** La louée est finie : chacun retourne à sa journée (l'intendant porte l'or au trésor : `tombesDuRoyaume`). */
export function finDeLaLouee(habitants: Habitant[]): void { for (const h of habitants) finir(h, 'encaisse', 'acheteMaison'); }

// ─── La tournée de l'impôt ───

/** Le taux de l'impôt : celui qu'a fixé le joueur roi, sinon selon la richesse du royaume. */
export const tauxDuRoyaume = (soc: Societe, habitants: Habitant[], r: string): number => soc.impotDuRoi?.[r] ?? tauxImpot(habitants, r);

export function commencerTournees(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  for (const r of ROYAUMES_DE_LA_CARTE) {
    const v = vivants(habitants).filter((h) => h.p.royaume === r);
    const col = intendantDe(soc, habitants, r, horloge.t);
    if (!col || (col !== 'joueur' && !libre(col, horloge.t))) continue;
    // Quand le trésor déborde · Alors le roi ne lève pas l'impôt cette semaine (l'or reste chez les gens).
    if (eco.tresors[r] >= REGLAGES.economie.tresorSansImpot) { noter(soc, horloge, `pas d'impôt cette semaine (${r}) : le trésor déborde (${eco.tresors[r]} œufs d'or)`); continue; }
    // Les maisons où vivent des gens du royaume (et la taverne, pour les journaliers ; et la maison du joueur).
    const refs = new Set([...v.map((h) => h.p.maison), TAVERNES[r]]);
    const joueur = soc.maisons.find((m) => m.proprietaire === 'joueur' && m.royaume === r);
    if (joueur) refs.add(joueur.id);
    const etapes = [...refs].map((ref) => { const b = soc.placeur.t.batiments.find((x) => x.ref === ref); return b ? { maison: ref, nom: b.nom, point: soc.placeur.praticable(b.porte, 2) } : null; }).filter((x): x is Tournee['etapes'][number] => !!x);
    // Les boutiques du royaume aussi (décidé après les tests de la V1 : l'impôt n'est levé que là où l'intendant passe).
    for (const b of eco.boutiques.filter((x) => x.royaume === r && x.heures && !x.marche)) {
      const e = etapes.find((x) => x.maison === b.id);
      if (e) e.boutique = b.id; else etapes.push({ maison: b.id, nom: b.nom, point: soc.placeur.praticable(b.point, 2), boutique: b.id });
    }
    // Dans l'ordre du chemin : toujours la plus proche.
    const lui = col === 'joueur' ? soc.joueur! : col, ordre: Tournee['etapes'] = [];
    let p: Pt = [lui.x, lui.y];
    while (etapes.length) { etapes.sort((a, b) => Math.hypot(a.point[0] - p[0], a.point[1] - p[1]) - Math.hypot(b.point[0] - p[0], b.point[1] - p[1])); const e = etapes.shift()!; ordre.push(e); p = e.point; }
    const escorte = v.filter((h) => gardeDeBase(h.p) && librePourUneMission(h, horloge.t)).sort((a, b) => Math.hypot(a.x - lui.x, a.y - lui.y) - Math.hypot(b.x - lui.x, b.y - lui.y))[0];
    const t: Tournee = { royaume: r, collecteur: col === 'joueur' ? col : col.p.id, escorte: escorte?.p.id ?? null, etapes: ordre, i: 0, leve: 0, maisons: 0, payes: [], taux: tauxDuRoyaume(soc, habitants, r), depuis: horloge.t };
    soc.tournees.push(t);
    noter(soc, horloge, `${col === 'joueur' ? 'le naufragé' : nom(col)} commence la tournée de l'impôt (${r}, ${ordre.length} maisons, ${Math.round(t.taux * 100)} %)${escorte ? `, escorté${col === 'joueur' ? '' : accord(col.p)} par ${nom(escorte)}` : ''}`);
    if (col === 'joueur') soc.evenementsJoueur.push(`📜 C'est le soir de l'impôt (${Math.round(t.taux * 100)} %) : ${ordre.length} portes où passer avant minuit, marquées sur ta carte (E devant la porte).${escorte ? ` ${escorte.p.prenom} t'escorte.` : ''}`);
  }
}

/** L'intendant fait payer ceux qu'il trouve à moins de… d'une étape (dans la maison, la taverne, la boutique). */
const ICI = 2.5;
type Etape = Tournee['etapes'][number];
/** Ceux qui sont là et n'ont pas encore payé cette semaine. */
const aFairePayer = (habitants: Habitant[], t: Tournee, e: Etape, temps: number): Habitant[] =>
  vivants(habitants).filter((x) => x.p.royaume === t.royaume && !t.payes.includes(x.p.id) && present(x, temps) && Math.hypot(x.x - e.point[0], x.y - e.point[1]) < ICI);

/** Lever l'impôt à une étape (la même chose pour un PNJ et pour le joueur). On donne ce qu'on a (décidé), en main propre (après les tests de
 *  la V2 : rien à distance) : il fait payer ceux du royaume qu'il trouve là, une fois par semaine chacun ; qui n'est pas là ne paie pas. */
function lever(soc: Societe, habitants: Habitant[], eco: Economie, t: Tournee, e: Etape, col: Intendant, temps: number): { k: number; n: number } {
  const gens = aFairePayer(habitants, t, e, temps);
  let total = 0;
  for (const h of gens) {
    const k = impotSur(aSoi(h), t.taux); h.fiche.bourse -= k; total += k; t.payes.push(h.p.id);
    encaisser(soc, col, t.royaume, k);
    if (k > 0 && col !== 'joueur') acte(soc.relations, personne(col), personne(h), REGLAGES.relations.service, `${il(h.p)} paie l'impôt`, 'service');
  }
  // Une boutique paie sur ce qu'elle a en caisse au-delà de sa réserve (décidé : on donne ce qu'on a).
  const bt = e.boutique ? eco.boutiques.find((x) => x.id === e.boutique) : undefined;
  if (bt) { const k = Math.floor(Math.max(0, bt.caisse - REGLAGES.economie.reserveBoutique) * t.taux); bt.caisse -= k; total += k; encaisser(soc, col, t.royaume, k); }
  const j = soc.joueur;
  if (j && col !== 'joueur' && !t.payes.includes('joueur') && Math.hypot(j.x - e.point[0], j.y - e.point[1]) < ICI && (soc.maisons.some((m) => m.proprietaire === 'joueur' && m.royaume === t.royaume) || soc.places.some((p) => p.titulaire === 'joueur' && p.royaume === t.royaume))) {
    const k = impotSur(j.fiche.bourse, t.taux); j.fiche.bourse -= k; total += k; t.payes.push('joueur');
    encaisser(soc, col, t.royaume, k);
    soc.evenementsJoueur.push(`L'intendant passe (${e.nom}) : tu paies ${k} œufs d'or d'impôt (${Math.round(t.taux * 100)} %).`);
    if (k > 0) acte(soc.relations, personne(col), leJoueur(j), REGLAGES.relations.service, "tu paies l'impôt", 'service');
  }
  t.leve += total; t.maisons++; t.depuis = temps;
  return { k: total, n: gens.length };
}

export function avancerTournees(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  const heure = lireHeure(horloge).heure;
  for (const t of [...soc.tournees]) {
    const moi = t.collecteur === 'joueur', col = habitants.find((h) => h.p.id === t.collecteur), esc = habitants.find((h) => h.p.id === t.escorte);
    const la = moi ? !!soc.joueur && debout(soc.joueur) && soc.places.some((p) => p.titulaire === 'joueur' && p.role === 'intendant' && p.royaume === t.royaume) : !!col && present(col, horloge.t);
    if (!la || t.i >= t.etapes.length || heure >= 23.9 || heure < 12) {
      finir(col, 'impot'); finir(esc, 'escorte');
      soc.tournees.splice(soc.tournees.indexOf(t), 1);
      // Là où l'intendant n'est pas passé, on ne paie pas cette semaine (décidé après les tests de la V1 : pas d'impôt à distance).
      noter(soc, horloge, `fin de la tournée de l'impôt (${t.royaume}) : ${t.leve} œufs d'or levés dans ${t.maisons} maisons et boutiques${t.i < t.etapes.length ? ` (${t.etapes.length - t.i} pas visitées : elles ne paient pas)` : ''}`);
      if (moi) soc.evenementsJoueur.push(`📜 Ta tournée est finie : ${t.leve} œufs d'or levés. Porte-les au trésor.`);
      continue;
    }
    // (Seulement s'il n'a pas un autre devoir : sinon deux devoirs se disputaient le garde, qui faisait des allers-retours.)
    const lui = moi ? soc.joueur! : col!;
    if (esc && !esc.fiche.mort && (!esc.vie.mission || (esc.vie.mission.sorte === 'escorte' && !esc.vie.mission.escorte && esc.vie.mission.suit?.qui !== t.collecteur)))
      esc.vie.mission = confier('escorte', [lui.x, lui.y], [19, 24], { activite: `escorte l'intendant (${moi ? 'toi' : col!.p.prenom})`, bulle: '🛡', raison: `Quand l'intendant fait sa tournée · Alors un garde l'escorte` }, { suit: suivre(t.collecteur) });
    if (moi) continue; // (le joueur fait sa tournée lui-même : `leverIci`)
    const e = t.etapes[t.i];
    col!.vie.mission = confier('impot', e.point, [19, 24], { activite: `lève l'impôt (${e.nom})`, bulle: '📜', raison: `Quand c'est le soir, en fin de semaine · Si ${pronom(col!.p)} est intendant · Alors ${pronom(col!.p)} lève l'impôt, maison par maison` });
    if (!arriveA(col!, e.point, 0.9)) continue;
    lever(soc, habitants, eco, t, e, col!, horloge.t);
    t.i++;
  }
}

// ─── Le joueur intendant ───

/** Les portes où il lui reste à passer ce soir, la plus proche d'abord. */
export function portesDuJoueur(soc: Societe): Etape[] {
  const t = soc.tournees.find((x) => x.collecteur === 'joueur'), j = soc.joueur;
  return t && j ? [...t.etapes].sort((a, b) => Math.hypot(a.point[0] - j.x, a.point[1] - j.y) - Math.hypot(b.point[0] - j.x, b.point[1] - j.y)) : [];
}
/** La porte devant lui : d'abord une où il y a quelqu'un (ou une caisse) à faire payer (`payer`), sinon une maison vide, à rayer. */
export function porteAFairePayer(soc: Societe, habitants: Habitant[], temps: number): { e: Etape; n: number; payer: boolean } | null {
  const t = soc.tournees.find((x) => x.collecteur === 'joueur'), j = soc.joueur;
  let vide: Etape | null = null;
  for (const e of t && j ? portesDuJoueur(soc) : []) {
    if (Math.hypot(e.point[0] - j!.x, e.point[1] - j!.y) > REGLAGES.portees.surPlace) break;
    const n = aFairePayer(habitants, t!, e, temps).length;
    if (n || e.boutique) return { e, n, payer: true };
    vide ??= e;
  }
  return vide && { e: vide, n: 0, payer: false };
}
/** E devant une porte : ceux qui sont là paient ; s'il n'y a personne, on passe à la suite (comme l'intendant PNJ). */
export function leverIci(soc: Societe, habitants: Habitant[], eco: Economie, temps: number): string {
  const t = soc.tournees.find((x) => x.collecteur === 'joueur'), p = porteAFairePayer(soc, habitants, temps);
  if (!t || !p) return '';
  const { k, n } = lever(soc, habitants, eco, t, p.e, 'joueur', temps);
  t.etapes.splice(t.etapes.indexOf(p.e), 1);
  if (!p.payer) return `📜 ${p.e.nom} : personne, on n'y paiera pas cette semaine. ${t.etapes.length ? `Encore ${t.etapes.length} porte${t.etapes.length > 1 ? 's' : ''}.` : ''}`.trim();
  return `📜 ${p.e.nom} : ${n ? `${n} personne${n > 1 ? 's' : ''}` : 'la caisse'}, +${k} œufs d'or d'impôt${k ? '' : ' (trop pauvres pour payer)'}. ${t.etapes.length ? `Encore ${t.etapes.length} porte${t.etapes.length > 1 ? 's' : ''}.` : ''}`.trim();
}
