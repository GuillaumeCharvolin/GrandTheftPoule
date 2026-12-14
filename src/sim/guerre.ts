// La guerre et les alliances (V2, S19 ; 13-roi-poule-conflits.md §E, §F, §3). Pas de bataille simulée : des personnages qui
// appliquent leurs règles habituelles, en plus grand. Les rois s'apprécient ou non (le graphe) ; ce qui les fâche : la poule prise,
// la jalousie envers le plus riche (C1, C5). Un roi qui en déteste un autre et a plus de gardes (avec ses alliés) déclare la guerre (C2).
// L'état de guerre : les gardes attaquent à vue les gens de l'ennemi chez eux ; on ne va plus commercer chez l'ennemi (C3).
// Le raid : une troupe en mission vers un but (la poule, le trésor, un lieu à casser, le roi ; un camp de bandits) ; les gardes qui
// défendent se jettent sur les attaquants, les habitants fuient ; qui tombe dans un raid meurt une fois sur dix (décidé) ; les autres
// sont faits prisonniers. Un roi capturé perd sa couronne (le 4ᵉ chemin vers le trône). La paix (décidé après les tests de la V2 :
// « la paix, c'est quand le roi le veut ») : chaque royaume s'use à la guerre (les jours, les pertes, les pillages), comme on s'use à
// garder la poule ; un roi usé veut la paix, celui qui tient la poule aussi (il n'a plus rien à gagner) ; quand les deux la veulent, c'est
// la paix. Pas de rançon ni de tribut (décidé : « pour l'instant »).
import { accord, pronom as il } from './mots';
import { estCapitaine, porteUneEpee, soldat, estRoi } from './capacites';
import { aUnRoi, CAMPS_DE_LA_CARTE, caserneDe, ROYAUMES_DE_LA_CARTE, siegeDe } from './lieux';
import { confier, reagir, suivre } from './cerveau';
import type { Monde } from './monde';
import type { Pt } from './geo';
import { librePourUneMission, nom, peutAgir, type Habitant } from './habitants';
import { REGLAGES } from './reglages';
import { lireHeure } from './temps';
import { courirPrevenir, forceDe, noter as noterLoi } from './loi';
import { homeDArmes, crochetsGuerre, engager, quandIlTombe } from './combat';
import { detenteur, donner, ouEstLaPoule } from './poule';
import { acte, avisDe, connaitre } from './relations';
import { personne, vivants } from './societe/commun';
import { endroit } from './lieux';
import { voitOuSent } from './vue';

const G = REGLAGES.guerre;
/** Les royaumes qui se font la guerre : ceux de la carte (ceux qui ont un siège). */
export const ROYAUMES_EN_GUERRE = ROYAUMES_DE_LA_CARTE;

export type But = 'poule' | 'tresor' | 'casser' | 'roi' | 'camp';
export interface Guerre {
  a: string; b: string; depuis: number; pourquoi: string;
  /** L'usure de chaque camp (de 0 à ce que son roi supporte) ; ce que veut le joueur roi (il le dit à son capitaine) ; qui a déjà dit vouloir la paix. */
  usure: Record<string, number>; joueurVeutLaPaix: boolean; veulentLaPaix: string[];
}
export interface Raid { n: number; de: string; contre: string; but: But; troupe: string[]; taille: number; point: Pt; cible: string | null; phase: 'rassemblement' | 'aller' | 'retour'; depuis: number; maison: Pt; porte: Record<string, number>; fait: string;
  /** Ceux qui sont rentrés (après les tests de la V2 : rentrés, ils reprenaient leur journée, et le raid les rappelait au château, encore et encore). */
  rentres?: string[] }
export interface EtatGuerre {
  guerres: Guerre[]; raids: Raid[];
  /** Où était la poule hier (un royaume, « camp:… », ou rien). */
  pouleHier: string;
  /** Les embuscades subies par les gens d'un royaume, par camp (« camp_lac|port » → n) : trop, et le roi raide le camp. */
  embuscades: Record<string, number>;
  /** Les trêves : pas de nouvelle guerre entre deux royaumes avant le jour… (« a|b »). */
  treves: Record<string, number>;
  prochain: number; journal: string[];
  stats: { guerres: number; paix: number; raids: number; prisonniers: number; morts: number; roisCaptures: number; casses: number };
}
export const nouvelEtatDeGuerre = (): EtatGuerre => ({ guerres: [], raids: [], pouleHier: '', embuscades: {}, treves: {}, prochain: 1, journal: [], stats: { guerres: 0, paix: 0, raids: 0, prisonniers: 0, morts: 0, roisCaptures: 0, casses: 0 } });

// ─── Qui est qui ───
export const roiDe = (m: Monde, r: string): Habitant | undefined => vivants(m.habitants).find((h) => estRoi(h.p) && h.p.royaume === r && !h.fiche.prisonnier);
/** Le roi d'un royaume, ou « joueur » s'il l'est. */
export function idDuRoi(m: Monde, r: string): string | null {
  const pl = m.joueur.place?.place;
  if (pl && estRoi(pl) && pl.royaume === r) return 'joueur';
  return roiDe(m, r)?.p.id ?? null;
}
const libre = (m: Monde, h: Habitant) => peutAgir(h, m.horloge.t);
/** Un soldat du royaume (décidé : la garde, et les chevaliers, qui ont la défense du royaume pour charge ; ils ne sont pas intouchables). */
/** Les soldats d'un royaume qui peuvent se battre (la garde et les chevaliers). */
export const gardesDe = (m: Monde, r: string): Habitant[] => m.habitants.filter((h) => soldat(h.p) && h.p.royaume === r && libre(m, h));
/** Le royaume du joueur : celui de sa place, sinon de sa maison (le naufragé sans rien n'est de nulle part). */
export function royaumeDuJoueur(m: Monde): string | null {
  const pl = m.joueur.place?.place;
  if (pl && aUnRoi(pl.royaume)) return pl.royaume;
  return m.societe.maisons.find((x) => x.proprietaire === 'joueur')?.royaume ?? null;
}
/** Où est la poule : un royaume (chez un de ses gens, ou au trésor), « camp:… » chez une bande, le royaume du joueur s'il la tient. */
export function royaumeDeLaPoule(m: Monde): string {
  const d = detenteur(m);
  if (d.joueur) return royaumeDuJoueur(m) ?? '';
  if (d.h) return d.h.p.role === 'bandit' ? `camp:${d.h.p.maison}` : d.h.p.royaume;
  return d.royaume;
}
export const enGuerre = (m: Monde, a: string, b: string): boolean => m.societe.guerre.guerres.some((g) => (g.a === a && g.b === b) || (g.a === b && g.b === a));
export const ennemisDe = (m: Monde, r: string): string[] => m.societe.guerre.guerres.flatMap((g) => (g.a === r ? [g.b] : g.b === r ? [g.a] : []));
const avisRoi = (m: Monde, de: string, sur: string): number => { const x = idDuRoi(m, de), y = idDuRoi(m, sur); return x && y ? avisDe(m.societe.relations, x, y) : 0; };

function noter(m: Monde, texte: string, auJoueur = false): void {
  const g = m.societe.guerre;
  g.journal.push(`jour ${lireHeure(m.horloge).jour} : ${texte}`);
  if (g.journal.length > 300) g.journal.splice(0, g.journal.length - 300);
  if (auJoueur) m.evenements.push(`⚔ ${texte[0].toUpperCase()}${texte.slice(1)}.`);
}

/** Le point d'arrivée d'un royaume : son trésor (là où siège le roi). */
function tresorDe(m: Monde, r: string): Pt | null {
  const b = m.terrain.batiments.find((x) => x.ref === siegeDe(r));
  return b ? m.societe.placeur.praticable(b.porte, 2) : null;
}
function cachotDe(m: Monde, chez: string): Pt {
  if (chez.startsWith('camp_')) { const feu = m.terrain.decors.find((d) => d.type === 'feu' && d.carte === chez); if (feu) return m.societe.placeur.praticable([feu.x, feu.y + 0.6], 3); }
  const b = m.terrain.batiments.find((x) => x.ref === caserneDe(chez));
  return b ? m.societe.placeur.praticable([b.x, b.y], 2) : [m.joueur.x, m.joueur.y];
}

// ─── Les rois : ce qui les fâche (C1, C5), chaque jour ───
export function humeurDesRois(m: Monde): void {
  const soc = m.societe, g = soc.guerre, rel = soc.relations;
  const rois = ROYAUMES_EN_GUERRE.map((r) => ({ r, h: roiDe(m, r) })).filter((x): x is { r: string; h: Habitant } => !!x.h);
  // Les rois se connaissent.
  for (const x of rois) for (const y of rois) if (x !== y) connaitre(rel, personne(x.h), personne(y.h));
  // La poule prise par un autre royaume (C1) : le roi qui l'a perdue en veut au roi de celui qui la tient.
  const ici = royaumeDeLaPoule(m);
  if (g.pouleHier && ici !== g.pouleHier && !g.pouleHier.startsWith('camp:') && !ici.startsWith('camp:') && ici) {
    const perdu = roiDe(m, g.pouleHier), gagne = roiDe(m, ici);
    if (perdu && gagne && perdu !== gagne) { acte(rel, personne(perdu), personne(gagne), -G.pouleVolee, `la poule est passée chez ${ici}`); noter(m, `le roi ${perdu.p.prenom} (${g.pouleHier}) en veut au roi ${gagne.p.prenom} (${ici}) : la poule est chez lui`); }
  }
  g.pouleHier = ici;
  // La jalousie (C5) : le royaume bien plus riche que les autres (son trésor, la poule) ; les deux autres se rapprochent.
  const richesse = (r: string) => m.economie.tresors[r] + (ici === r ? G.valeurDeLaPoule : 0);
  for (const x of rois) {
    const autres = rois.filter((y) => y !== x);
    if (!autres.length) continue;
    const moyenne = autres.reduce((s, y) => s + richesse(y.r), 0) / autres.length;
    if (richesse(x.r) < Math.max(G.richeAuMoins, moyenne * G.jalousieSeuil)) continue;
    for (const y of autres) acte(rel, personne(y.h), personne(x.h), -G.jalousie, `la jalousie : ${x.r} est trop riche`);
    for (const y of autres) for (const z of autres) if (y !== z) acte(rel, personne(y.h), personne(z.h), G.entente, `une même jalousie envers ${x.r}`);
  }
}

// ─── Déclarer la guerre (C2), avec ses alliés (§F) ; la paix (C4) ───
export function declarerOuFaireLaPaix(m: Monde): void {
  const soc = m.societe, g = soc.guerre, jour = lireHeure(m.horloge).jour;
  // L'usure : chaque jour de guerre use les deux camps ; un roi usé veut la paix ; quand les deux la veulent, c'est la paix.
  for (const w of [...g.guerres]) {
    for (const r of [w.a, w.b]) user(w, r, G.usureParJour);
    const veut = [w.a, w.b].filter((r) => veutLaPaix(m, w, r));
    for (const r of veut) if (!w.veulentLaPaix.includes(r)) { w.veulentLaPaix.push(r); noter(m, `le roi de ${r} veut la paix avec ${r === w.a ? w.b : w.a} (${raisonDeLaPaix(m, r)})${idDuRoi(m, r === w.a ? w.b : w.a) === 'joueur' ? ' : si tu la veux aussi, dis-le à ton capitaine' : ''}`, [w.a, w.b].includes(royaumeDuJoueur(m) ?? '')); }
    if (veut.length === 2) paix(m, w, 'les deux rois la veulent');
  }
  // Déclarer : un roi (pas le joueur : il décide lui-même) qui en déteste un autre, si sa garde et celle de ses alliés sont plus nombreuses.
  for (const a of ROYAUMES_EN_GUERRE) {
    const roi = idDuRoi(m, a);
    if (!roi || roi === 'joueur') continue;
    for (const b of ROYAUMES_EN_GUERRE) {
      if (a === b || enGuerre(m, a, b) || !idDuRoi(m, b) || avisRoi(m, a, b) > G.haine || (g.treves[`${a}|${b}`] ?? 0) > jour) continue;
      const allies = ROYAUMES_EN_GUERRE.filter((c) => c !== a && c !== b && idDuRoi(m, c) !== 'joueur' && !enGuerre(m, c, a) && avisRoi(m, c, b) <= G.haine && avisRoi(m, c, a) >= G.alliance);
      const force = gardesDe(m, a).length + allies.reduce((s, c) => s + gardesDe(m, c).length, 0);
      if (force <= gardesDe(m, b).length) continue;
      declarer(m, a, b, `le roi de ${a} déteste celui de ${b}${allies.length ? `, avec ${allies.join(' et ')} pour alliés` : ''}`);
      for (const c of allies) if (!enGuerre(m, c, b) && (g.treves[`${c}|${b}`] ?? 0) <= jour) declarer(m, c, b, `allié de ${a} contre ${b}`);
    }
  }
}
/** Ce que la guerre coûte à un camp : son usure monte (les jours, ses morts et ses prisonniers, ses trésors pillés, ses lieux cassés, son roi pris). */
export function user(w: Guerre, r: string, k: number): void {
  w.usure[r] = (w.usure[r] ?? 0) + k;
}
const guerreEntre = (m: Monde, a: string, b: string): Guerre | undefined => m.societe.guerre.guerres.find((w) => (w.a === a && w.b === b) || (w.a === b && w.b === a));
/** Ce qu'un roi supporte avant de vouloir la paix (ses traits : le courageux tient plus, le peureux moins). */
export function endurance(m: Monde, r: string): number {
  const roi = roiDe(m, r), t = roi?.fiche.traits ?? [];
  return G.endurance * (t.includes('courageux') ? 1.5 : t.includes('peureux') ? 0.6 : 1) * (t.includes('ambitieux') ? 1.3 : 1);
}
/** Le roi veut-il la paix ? Usé, ou il tient la poule (il n'a plus rien à gagner) ; le joueur roi, s'il l'a dit à son capitaine. */
export function veutLaPaix(m: Monde, w: Guerre, r: string): boolean {
  if (idDuRoi(m, r) === 'joueur') return w.joueurVeutLaPaix;
  return (w.usure[r] ?? 0) >= endurance(m, r) || royaumeDeLaPoule(m) === r;
}
const raisonDeLaPaix = (m: Monde, r: string): string => idDuRoi(m, r) === 'joueur' ? 'tu l\'as dit à ton capitaine' : royaumeDeLaPoule(m) === r ? 'il tient la poule : il n\'a plus rien à gagner' : 'la guerre l\'a usé';
/** L'usure d'un camp, en part de ce que son roi supporte (pour le dire au joueur). */
export const usureDe = (m: Monde, a: string, b: string): number => { const w = guerreEntre(m, a, b); return w ? Math.round((100 * (w.usure[a] ?? 0)) / endurance(m, a)) : 0; };
/** Le joueur roi propose la paix (ou la refuse à nouveau). */
export function proposerLaPaix(m: Monde, r: string, x: string): string {
  const w = guerreEntre(m, r, x);
  if (!w) return `Tu n'es pas en guerre avec ${x}.`;
  w.joueurVeutLaPaix = true;
  if (veutLaPaix(m, w, x)) { paix(m, w, 'les deux rois la veulent'); return `${x} accepte : c'est la paix.`; }
  return `Le roi de ${x} refuse pour l'instant : il veut encore se battre (son usure : ${usureDe(m, x, r)} %). La paix se fera quand il la voudra aussi.`;
}
export const treveJusqua = (m: Monde, a: string, b: string): number => m.societe.guerre.treves[`${a}|${b}`] ?? 0;

export function declarer(m: Monde, a: string, b: string, pourquoi: string): void {
  const g = m.societe.guerre;
  g.guerres.push({ a, b, depuis: lireHeure(m.horloge).jour, pourquoi, usure: { [a]: 0, [b]: 0 }, joueurVeutLaPaix: false, veulentLaPaix: [] });
  g.stats.guerres++;
  noter(m, `la guerre : ${a} contre ${b} (${pourquoi})`, true);
}
export function paix(m: Monde, w: Guerre, pourquoi: string): void {
  const g = m.societe.guerre;
  g.guerres.splice(g.guerres.indexOf(w), 1); g.stats.paix++;
  const fin = lireHeure(m.horloge).jour + G.treve; g.treves[`${w.a}|${w.b}`] = fin; g.treves[`${w.b}|${w.a}`] = fin;
  // Les prisonniers rentrent chez eux ; les troupes en route reviennent ; les rois se calment un peu.
  for (const h of m.habitants) if (h.fiche.prisonnier && ((h.p.royaume === w.a && h.fiche.prisonnier.chez === w.b) || (h.p.royaume === w.b && h.fiche.prisonnier.chez === w.a))) h.fiche.prisonnier = null;
  const jp = m.joueur.fiche.prisonnier, rj = royaumeDuJoueur(m);
  if (jp && ((jp.chez === w.a && rj === w.b) || (jp.chez === w.b && rj === w.a) || !rj)) m.joueur.occupeJusqua = m.horloge.t;
  for (const r of g.raids) if ((r.de === w.a && r.contre === w.b) || (r.de === w.b && r.contre === w.a)) r.phase = 'retour';
  const x = roiDe(m, w.a), y = roiDe(m, w.b);
  if (x && y) { acte(m.societe.relations, personne(x), personne(y), G.apaisement, 'la paix'); acte(m.societe.relations, personne(y), personne(x), G.apaisement, 'la paix'); }
  noter(m, `la paix entre ${w.a} et ${w.b} (${pourquoi})`, true);
}

// ─── Les raids ───
/** Le matin : le capitaine envoie une troupe quand il est le plus fort (avec ses alliés) ; un roi raide aussi un camp de bandits. */
export function lancerRaids(m: Monde): void {
  const soc = m.societe, g = soc.guerre, jour = lireHeure(m.horloge).jour;
  for (const x of ROYAUMES_EN_GUERRE) {
    if (g.raids.some((r) => r.de === x)) continue;
    // Le capitaine (s'il est le joueur, c'est à lui de décider).
    const pl = m.joueur.place?.place;
    if (pl && estCapitaine(pl) && pl.royaume === x) continue;
    const ennemis = ennemisDe(m, x);
    let cible: string | null = null, but: But | null = null;
    for (const y of ennemis) {
      const w = g.guerres.find((v) => (v.a === x && v.b === y) || (v.a === y && v.b === x))!;
      if ((jour - w.depuis) % G.raidTousLes !== 0) continue;
      const allies = ennemisDe(m, y).filter((c) => c !== x);
      if (gardesDe(m, x).length + allies.reduce((s, c) => s + gardesDe(m, c).length, 0) <= gardesDe(m, y).length) continue;
      cible = y; but = choisirBut(m, y); break;
    }
    // Un camp de bandits : s'il tient la poule (que ce royaume cherche), ou si ses gens y ont été trop souvent attaqués.
    if (!cible) {
      const ici = royaumeDeLaPoule(m);
      if (ici.startsWith('camp:') && m.poule.cherchee === x) { cible = ici.slice(5); but = 'poule'; }
      else for (const camp of CAMPS_DE_LA_CARTE) if ((g.embuscades[`${camp}|${x}`] ?? 0) >= G.embuscadesAvantRaid) { cible = camp; but = 'camp'; g.embuscades[`${camp}|${x}`] = 0; break; }
    }
    if (cible && but) partir(m, x, cible, but);
  }
}
function choisirBut(m: Monde, y: string): But {
  if (royaumeDeLaPoule(m) === y) return 'poule';
  const k = m.societe.hasard();
  if (k < G.chanceRoi && idDuRoi(m, y)) return 'roi';
  const casser = m.economie.boutiques.some((b) => b.royaume === y && (b.palier ?? 1) > 1);
  return casser && k < G.chanceRoi + G.chanceCasser ? 'casser' : 'tresor';
}
/** Une troupe part en raid (le capitaine l'envoie). Rend ce qui empêche, sinon null. */
/** La troupe qu'un royaume enverrait (combien, et parmi combien de soldats libres) : l'ordre le dit avant qu'on le donne. */
export function troupePossible(m: Monde, x: string): { n: number; libres: number } {
  const libres = gardesDe(m, x).filter((h) => librePourUneMission(h, m.horloge.t)).length;
  return { n: Math.min(libres, Math.max(G.troupeMin, Math.ceil(libres * G.partDeLaGarde))), libres };
}
export function partir(m: Monde, x: string, contre: string, but: But): string | null {
  const g = m.societe.guerre, t = m.horloge.t;
  const gardes = gardesDe(m, x).filter((h) => librePourUneMission(h, m.horloge.t));
  const n = Math.max(G.troupeMin, Math.ceil(gardes.length * G.partDeLaGarde));
  if (m.societe.guerre.raids.some((r) => r.de === x)) return 'une troupe est déjà partie';
  if (gardes.length < G.troupeMin) return `il faut au moins ${G.troupeMin} gardes disponibles`;
  gardes.sort((a, b) => (a.p.grade === 'capitaine' ? -1 : 0) - (b.p.grade === 'capitaine' ? -1 : 0) || forceDe(b) - forceDe(a));
  const troupe = gardes.slice(0, n), maison = tresorDe(m, x);
  if (!maison) return 'pas de trésor où rentrer';
  const point = pointDuBut(m, contre, but, null) ?? (contre.startsWith('camp_') ? cachotDe(m, contre) : tresorDe(m, contre));
  if (!point) return 'le but est introuvable';
  // Le rassemblement (après les tests de la V2 : « l'armée ne s'attend pas ») : la troupe se réunit au château, puis part ensemble.
  const raid: Raid = { n: g.prochain++, de: x, contre, but, troupe: troupe.map((h) => h.p.id), taille: troupe.length, point, cible: null, phase: 'rassemblement', depuis: t, maison, porte: {}, fait: '' };
  if (but === 'casser') { const b = m.economie.boutiques.filter((v) => v.royaume === contre && (v.palier ?? 1) > 1).sort((p, q) => (q.palier ?? 1) - (p.palier ?? 1))[0]; if (b) { raid.cible = b.id; raid.point = m.societe.placeur.praticable(b.point, 2); } }
  g.raids.push(raid); g.stats.raids++;
  const quoi = { poule: 'prendre la poule', tresor: 'piller le trésor', casser: 'casser un lieu de travail', roi: 'capturer le roi', camp: 'chasser la bande' }[but];
  const rj = royaumeDuJoueur(m);
  noter(m, `un raid part de ${x} contre ${contre.startsWith('camp_') ? `le ${contre.replace('_', ' ')}` : contre} : ${troupe.length} soldats (gardes et chevaliers), pour ${quoi}`, rj === x || rj === contre);
  return null;
}
function pointDuBut(m: Monde, contre: string, but: But, ancien: Pt | null): Pt | null {
  if (but === 'poule') { const p = ouEstLaPoule(m); return p ?? ancien; }
  if (but === 'roi') { if (idDuRoi(m, contre) === 'joueur') return [m.joueur.x, m.joueur.y]; const r = roiDe(m, contre); return r ? [r.x, r.y] : ancien; }
  if (but === 'camp') { const chef = vivants(m.habitants).find((h) => h.p.role === 'bandit' && h.p.grade === 'chef' && h.p.maison === contre && !h.fiche.prisonnier); return chef ? [chef.x, chef.y] : ancien; }
  return ancien;
}
const raidDe = (m: Monde, id: string): Raid | undefined => m.societe.guerre.raids.find((r) => r.troupe.includes(id));
/** Qui défend son royaume contre un raid (T31 : « tous les gardes et les nobles ») : qui porte l'épée, sauf le roi (c'est lui qu'on vient prendre). */
const defendLeRoyaume = (h: Habitant): boolean => porteUneEpee(h.p) && !estRoi(h.p);
const estDefenseur = (r: Raid, h: Habitant) => (r.contre.startsWith('camp_') ? h.p.role === 'bandit' && h.p.maison === r.contre : h.p.royaume === r.contre && defendLeRoyaume(h));

/** Aller défendre (T31) : on court là où est le raid ; arrivé, on se bat contre ceux qu'on voit (`gardesEnGuerre`). */
function allerDefendre(m: Monde, d: Habitant, ou: Pt, raison: string): void {
  d.vie.reaction = reagir(m.horloge.t, 'defendre', ou, { activite: 'court défendre (un raid)', bulle: '⚔', raison }, { jusqua: m.horloge.t + REGLAGES.dureeJournee / 12 });
}
/** Crier « aux armes » (T31 : rien à distance, mais un cri s'entend) : ceux qui défendent le royaume et l'entendent y courent ;
 *  arrivés, ils voient l'ennemi et crient à leur tour : la défense se rassemble de proche en proche. */
function crierAuxArmes(m: Monde, qui: Habitant, ou: Pt): void {
  for (const d of m.habitants) {
    if (d === qui || d.p.royaume !== qui.p.royaume || !defendLeRoyaume(d) || !libre(m, d) || d.vie.reaction || d.vie.mission?.loin) continue;
    if (Math.hypot(d.x - qui.x, d.y - qui.y) > REGLAGES.portees.cri || d.intention?.sorte === 'dort') continue;
    allerDefendre(m, d, ou, `Quand ${il(d)} entend crier « aux armes ! » (${qui.p.prenom}) · Alors ${il(d)} court défendre le royaume`);
  }
}

/** À chaque pas : la troupe va au but ; arrivée, elle l'accomplit ; les défenseurs se jettent sur elle, les habitants fuient ; puis elle rentre. */
export function avancerRaids(m: Monde): void {
  const g = m.societe.guerre, t = m.horloge.t;
  for (const r of [...g.raids]) {
    const membres = r.troupe.map((id) => m.habitants.find((h) => h.p.id === id)).filter((h): h is Habitant => !!h && libre(m, h));
    if (!membres.length) { finir(m, r, r.fait || 'la troupe est tombée'); continue; }
    // Le rassemblement : chacun vient au château ; quand tous y sont (ou au bout d'une heure), la troupe part ensemble.
    if (r.phase === 'rassemblement') {
      for (const h of membres) {
        if (h.vie.reaction?.cible) continue;
        if (h.vie.mission?.sorte !== 'rassemblement')
          h.vie.mission = confier('rassemblement', r.maison, [0, 24], { activite: `se rassemble pour le raid (contre ${r.contre})`, bulle: '⚔', raison: `Quand le capitaine lève une troupe · Alors ${il(h)} la rejoint au château` }, { loin: true });
      }
      if (membres.every((h) => Math.hypot(h.x - r.maison[0], h.y - r.maison[1]) < 2) || t - r.depuis > REGLAGES.dureeJournee / 24) {
        r.phase = 'aller'; r.depuis = t;
        noter(m, `la troupe de ${r.de} est rassemblée (${membres.length}) : elle part contre ${r.contre}`, [r.de, r.contre].includes(royaumeDuJoueur(m) ?? ''));
      }
      continue;
    }
    if (r.phase === 'aller' && (membres.length < r.taille * G.retraite || t - r.depuis > (G.dureeRaid * REGLAGES.dureeJournee) / 24)) { r.phase = 'retour'; r.fait ||= membres.length < r.taille * G.retraite ? 'la troupe bat en retraite' : 'la troupe rentre sans rien'; }
    if (r.phase === 'aller') {
      const p = pointDuBut(m, r.contre, r.but, r.point);
      if (!p || (r.but === 'poule' && (royaumeDeLaPoule(m) === r.de || r.troupe.includes(m.economie.pouleChez)))) { r.phase = 'retour'; r.fait ||= r.troupe.includes(m.economie.pouleChez) ? 'la poule est prise' : 'le but a disparu'; }
      else r.point = p;
    }
    r.rentres ??= [];
    // La troupe marche groupée (T31 : « ils devraient y aller tous ensemble ») : le premier (le capitaine, sinon le plus fort) mène ;
    // les autres le suivent ; il attend ceux qui traînent (sauf ceux qui sont loin : ils se battent ailleurs, ou sont perdus).
    const enMarche = membres.filter((h) => !r.rentres!.includes(h.p.id) && !escorte(m, h) && !h.vie.reaction?.cible);
    const chef = enMarche[0];
    const traine = !!chef && enMarche.some((h) => { const d = Math.hypot(h.x - chef.x, h.y - chef.y); return d > G.groupe && d < 4 * G.groupe; });
    for (const h of enMarche) {
      const vers = r.phase === 'aller' ? r.point : r.maison;
      const texte = { activite: r.phase === 'aller' ? `raid contre ${r.contre}` : `raid : rentre (${r.de})`, bulle: '⚔',
        raison: r.phase === 'aller' ? `Quand le capitaine l'envoie · Alors ${il(h)} part en raid (${r.contre} : ${r.but})` : `Quand le raid est fini · Alors ${il(h)} rentre` };
      const m0 = h.vie.mission;
      if (h === chef) {
        const ou: Pt = traine ? [h.x, h.y] : vers;
        if (!m0?.loin || m0.suit || Math.hypot(m0.vers[0][0] - ou[0], m0.vers[0][1] - ou[1]) > 0.8) h.vie.mission = confier('raid', ou, [0, 24], texte, { loin: true });
      } else if (!m0?.loin || m0.suit?.qui !== chef.p.id) h.vie.mission = confier('raid', vers, [0, 24], { ...texte, raison: `${texte.raison} (avec la troupe, derrière ${chef.p.prenom})` }, { loin: true, suit: suivre(chef.p.id, G.groupe / 3) });
      const la = Math.hypot(h.x - vers[0], h.y - vers[1]) < 1.3 || (h !== chef && Math.hypot(chef.x - vers[0], chef.y - vers[1]) < 1.3 && Math.hypot(h.x - chef.x, h.y - chef.y) < G.groupe);
      // (Après les tests de déc. 2026 : celui qui accomplissait le but passait la troupe en « retour » et comptait aussitôt comme rentré,
      // là-bas : l'or pillé arrivait au trésor de son royaume à distance.)
      if (r.phase === 'aller' && la) accomplir(m, r, h);
      else if (r.phase === 'retour' && la) rentrer(m, r, h);
    }
    if (r.phase === 'retour' && membres.every((h) => r.rentres!.includes(h.p.id) || !h.vie.mission?.loin)) finir(m, r, r.fait);
    // Les habitants qui voient arriver la troupe fuient prévenir la garde (T31, la règle commune : courir prévenir un garde) ;
    // ceux qui défendent le royaume, eux, se battent (gardesEnGuerre). Prévenu, le garde y court et crie « aux armes ».
    if (r.phase !== 'aller' || r.contre.startsWith('camp_')) continue;
    for (const d of m.habitants) {
      if (!libre(m, d) || d.p.royaume !== r.contre || r.troupe.includes(d.p.id) || defendLeRoyaume(d)) continue;
      const alerte = d.vie.reaction?.alerte === r.n;
      if (!alerte) {
        if (d.vie.reaction || homeDArmes(d)) continue;
        const vu = membres.find((a) => Math.hypot(a.x - d.x, a.y - d.y) < REGLAGES.portee.grande && voitOuSent(m, d, a.x, a.y));
        if (!vu) continue;
      }
      const plus = { alerte: r.n, jusqua: alerte ? d.vie.reaction!.jusqua : t + REGLAGES.dureeJournee / 12 };
      const g = courirPrevenir(m, d, `des soldats ennemis (${r.de})`, plus);
      if (g === undefined) continue;
      d.vie.reaction = reagir(t, 'fuite', d.couchage, { activite: 'fuit le raid', bulle: '😱', raison: g ? `Quand ${il(d)} a prévenu la garde (${g.p.prenom}) · Alors ${il(d)} va se mettre à l'abri` : `Quand des soldats ennemis arrivent · Si aucun garde n'est là · Alors ${il(d)} s'enfuit` });
      if (g && !g.vie.reaction?.cible) {
        const ou = membres.reduce((p, a) => (Math.hypot(a.x - g.x, a.y - g.y) < Math.hypot(p.x - g.x, p.y - g.y) ? a : p));
        allerDefendre(m, g, [ou.x, ou.y], `Quand ${d.p.prenom} vient lui dire qu'un raid arrive · Alors ${il(g)} y court`);
        crierAuxArmes(m, g, [ou.x, ou.y]);
        noter(m, `${nom(d)} prévient ${nom(g)} : un raid de ${r.de}`);
      }
    }
  }
}
/** Arrivé au but. */
function accomplir(m: Monde, r: Raid, h: Habitant): void {
  const eco = m.economie, g = m.societe.guerre;
  if (r.but === 'tresor' && !r.fait) {
    const k = Math.min(eco.tresors[r.contre] ?? 0, G.pillage);
    eco.tresors[r.contre] -= k; h.fiche.bourse += k; r.porte[h.p.id] = (r.porte[h.p.id] ?? 0) + k;
    const w = guerreEntre(m, r.de, r.contre); if (w) user(w, r.contre, G.usurePillage);
    r.fait = `${k} œufs d'or pris au trésor de ${r.contre}`; r.phase = 'retour';
    noter(m, `le raid de ${r.de} pille le trésor de ${r.contre} : ${k} œufs d'or`, [r.de, r.contre].includes(royaumeDuJoueur(m) ?? ''));
  } else if (r.but === 'casser' && !r.fait) {
    const b = eco.boutiques.find((x) => x.id === r.cible);
    if (b && (b.palier ?? 1) > 1) { b.palier = (b.palier ?? 1) - 1; g.stats.casses++; const w = guerreEntre(m, r.de, r.contre); if (w) user(w, r.contre, G.usureCasse); }
    r.fait = `un lieu cassé (${b?.nom ?? '?'})`; r.phase = 'retour';
    noter(m, `le raid de ${r.de} casse ${b?.nom ?? 'un lieu de travail'} (${r.contre}) : il perd un palier`, [r.de, r.contre].includes(royaumeDuJoueur(m) ?? ''));
  } else if (r.but === 'poule') {
    const d = detenteur(m);
    if (d.h && !d.h.vie.reaction?.cible) engager(m, h, d.h, 'prendre', `Quand ${il(h)} trouve la poule · Alors ${il(h)} la prend de force`, true);
    else if (d.joueur && !h.vie.reaction) h.vie.reaction = reagir(m.horloge.t, 'combat', [m.joueur.x, m.joueur.y], { activite: 'attaque le naufragé (la poule)', bulle: '⚔', raison: 'Quand le raid trouve la poule · Alors il la prend de force' }, { cible: 'joueur', raid: true, issue: 'prendre' });
    else if (!d.h && !d.joueur && d.royaume === r.contre) { donner(m, h.p.id, `prise au trésor de ${r.contre} par un raid de ${r.de}`); r.fait = 'la poule est prise'; r.phase = 'retour'; noter(m, `le raid de ${r.de} prend la poule au trésor de ${r.contre}`, true); }
  } else if (r.but === 'roi') {
    const roi = roiDe(m, r.contre);
    if (idDuRoi(m, r.contre) === 'joueur') { if (!h.vie.reaction && !m.joueur.fiche.prisonnier) h.vie.reaction = reagir(m.horloge.t, 'combat', [m.joueur.x, m.joueur.y], { activite: 'veut capturer le roi (le naufragé)', bulle: '⚔', raison: `Quand ${il(h)} trouve le roi ennemi · Alors ${il(h)} veut le capturer` }, { cible: 'joueur', issue: 'capturer', raid: true }); }
    else if (roi && !roi.vie.reaction?.cible) engager(m, h, roi, 'capturer', `Quand ${il(h)} trouve le roi ennemi · Alors ${il(h)} veut le capturer`, true);
  } else if (r.but === 'camp') {
    const chef = vivants(m.habitants).find((x) => x.p.role === 'bandit' && x.p.grade === 'chef' && x.p.maison === r.contre && libre(m, x));
    if (chef && !chef.vie.reaction?.cible) engager(m, h, chef, 'capturer', `Quand ${il(h)} trouve le chef de bande · Alors ${il(h)} l'arrête`, true);
    if (!chef) { r.fait ||= 'la bande est chassée'; r.phase = 'retour'; }
  }
}
/** Rentré : il dépose au trésor ce qu'il a pris ; la poule va au roi. */
function rentrer(m: Monde, r: Raid, h: Habitant): void {
  const k = Math.min(r.porte[h.p.id] ?? 0, h.fiche.bourse);
  if (k) { h.fiche.bourse -= k; m.economie.tresors[r.de] += k; r.porte[h.p.id] = 0; }
  if (m.economie.pouleChez === h.p.id) { const roi = roiDe(m, r.de); if (roi) donner(m, roi.p.id, `rapportée par le raid de ${r.de}`); }
  h.vie.mission = null;
  (r.rentres ??= []).push(h.p.id);
}
function finir(m: Monde, r: Raid, comment: string): void {
  const g = m.societe.guerre;
  for (const id of r.troupe) { const h = m.habitants.find((x) => x.p.id === id); if (h?.vie.mission?.loin) h.vie.mission = null; }
  g.raids.splice(g.raids.indexOf(r), 1);
  noter(m, `fin du raid de ${r.de} contre ${r.contre} : ${comment || 'rien'}`);
}

// ─── Les soldats attaquent à vue (C3 ; après les tests de la V2 : « que les unités attaquent à vue, même avec un objectif ») ───
/** À chaque pas : un garde en guerre, un membre d'un raid, un bandit dont le camp est attaqué se jette sur l'ennemi le plus proche qu'il
 *  voit (devant lui), ou qu'il sent tout près (même dans son dos). L'adversaire tombé, il cherche le suivant, puis reprend sa mission. */
export function gardesEnGuerre(m: Monde): void {
  const g = m.societe.guerre;
  if (!g.guerres.length && !g.raids.length) return;
  const t = m.horloge.t, j = m.joueur, rj = royaumeDuJoueur(m);
  // (T32 : on réagit à ce qu'on voit, à la portée de sa vue — loin du haut d'une tour — ou à ce qu'on sent tout près.)
  const PERCEVOIR: number = REGLAGES.portee.grande, ENTENDRE = REGLAGES.portees.cri;
  const voit = (s: Habitant, x: number, y: number) => voitOuSent(m, s, x, y);
  // Les attaquants des raids en cours ; les gens des royaumes en guerre (et où ils sont : la zone d'un royaume).
  const raidDeQui = new Map<string, Raid>();
  for (const r of g.raids) for (const id of r.troupe) raidDeQui.set(id, r);
  const zone = new Map<Habitant, string | undefined>();
  const zoneDe = (e: Habitant) => { if (!zone.has(e)) zone.set(e, endroit(e.x, e.y).royaume); return zone.get(e); };
  const enGuerreAvec = new Map<string, string[]>(ROYAUMES_EN_GUERRE.map((r) => [r, ennemisDe(m, r)]));
  const vivantsLibres = m.habitants.filter((h) => libre(m, h));
  // Le joueur est un soldat ennemi pour un raid s'il sert le royaume attaqué (garde ou noble).
  const pl = j.place?.place, joueurSoldat = !!pl && soldat(pl);
  for (const s of vivantsLibres) {
    if (s.vie.reaction?.cible) continue;
    const monRaid = raidDeQui.get(s.p.id);
    const campAttaque = s.p.role === 'bandit' ? g.raids.find((r) => r.contre === s.p.maison) : undefined;
    const ennemis = soldat(s.p) || defendLeRoyaume(s) ? enGuerreAvec.get(s.p.royaume) ?? [] : [];
    const attaque = g.raids.some((r) => r.contre === s.p.royaume);
    if (!monRaid && !campAttaque && !(soldat(s.p) && ennemis.length) && !(attaque && defendLeRoyaume(s))) continue;
    let best: Habitant | null = null, bd = PERCEVOIR, raid = false;
    for (const e of vivantsLibres) {
      if (e === s) continue;
      const d = Math.hypot(e.x - s.x, e.y - s.y);
      if (d >= bd) continue;
      const rE = raidDeQui.get(e.p.id);
      let ennemi = false, enRaid = false;
      if (monRaid) { ennemi = estDefenseur(monRaid, e) || (!!rE && rE.contre === monRaid.de); enRaid = true; }
      else if (campAttaque) { ennemi = rE === campAttaque; enRaid = true; }
      else if (rE && (rE.contre === s.p.royaume || ennemis.includes(rE.de))) { ennemi = true; enRaid = rE.contre === s.p.royaume; }
      else if (e.p.role !== 'bandit' && ennemis.includes(e.p.royaume) && (e.fiche.saufConduit ?? 0) < t && zoneDe(e) === s.p.royaume) ennemi = true;
      if (!ennemi || !voit(s, e.x, e.y)) continue;
      best = e; bd = d; raid = enRaid;
    }
    // Le joueur : un ennemi chez nous (en guerre), ou un soldat du royaume que ce raid attaque.
    const dj = Math.hypot(j.x - s.x, j.y - s.y);
    const joueurEnnemi = j.fiche.koJusqua === null && !j.fiche.mort && !j.fiche.prisonnier && (j.fiche.saufConduit ?? 0) < t && dj < bd && voit(s, j.x, j.y)
      && ((soldat(s.p) && !monRaid && !!rj && ennemis.includes(rj) && endroit(j.x, j.y).royaume === s.p.royaume) || (!!monRaid && joueurSoldat && rj === monRaid.contre));
    if (joueurEnnemi) {
      s.vie.reaction = reagir(t, 'combat', [j.x, j.y], { activite: 'attaque un ennemi (le naufragé)', bulle: '⚔',
        raison: `Quand c'est la guerre · Si ${il(s)} voit un ennemi · Alors ${il(s)} l'attaque` }, { cible: 'joueur', issue: 'capturer', raid: !!monRaid });
      continue;
    }
    // Personne en vue : il entend un des siens se battre tout près, et vient l'aider (les gardes se jettent sur leurs adversaires).
    if (!best) {
      const camarade = vivantsLibres.find((x) => x !== s && x.vie.reaction?.cible && x.vie.reaction.cible !== 'joueur' && Math.hypot(x.x - s.x, x.y - s.y) < ENTENDRE
        && (monRaid ? raidDeQui.get(x.p.id) === monRaid : campAttaque ? x.p.role === 'bandit' && x.p.maison === s.p.maison : defendLeRoyaume(x) && x.p.royaume === s.p.royaume && !raidDeQui.has(x.p.id)));
      const adversaire = camarade && vivantsLibres.find((y) => y.p.id === camarade.vie.reaction!.cible);
      if (adversaire && (raidDeQui.has(adversaire.p.id) || monRaid || campAttaque)) {
        engager(m, s, adversaire, 'capturer', `Quand ${il(s)} entend un des siens se battre · Alors ${il(s)} vient l'aider`, !!camarade.vie.reaction!.raid);
        continue;
      }
    }
    // Qui défend son royaume et voit le raid crie « aux armes » (T31).
    if (best && raid && !monRaid && !campAttaque) crierAuxArmes(m, s, [best.x, best.y]);
    if (best) engager(m, s, best, 'capturer', monRaid ? `Quand ${il(s)} voit un défenseur · Alors ${il(s)} se bat (même en route vers son but)` : campAttaque ? `Quand la bande est attaquée · Alors ${il(s)} se défend` : `Quand c'est la guerre · Si ${il(s)} voit un ennemi · Alors ${il(s)} l'attaque`, raid);
  }
}

// ─── L'escorte des prisonniers ───
/** Le prisonnier que celui-ci emmène (ou rien). */
const escorte = (m: Monde, h: Habitant): Habitant | undefined => m.habitants.find((y) => y.fiche.prisonnier?.escorte === h.p.id && !y.fiche.mort);
/** À chaque pas : le prisonnier suit celui qui l'emmène ; arrivés au cachot, il y reste ; si l'escorte tombe en route, il est libre (on peut le délivrer). */
export function escortes(m: Monde): void {
  for (const y of m.habitants) {
    const pr = y.fiche.prisonnier;
    if (!pr?.escorte || y.fiche.mort) continue;
    const x = m.habitants.find((h) => h.p.id === pr.escorte);
    if (!x || !peutAgir(x, m.horloge.t)) {
      y.fiche.prisonnier = null; y.fiche.saufConduit = m.horloge.t + REGLAGES.dureeJournee / 4;
      noter(m, `${nom(y)} est délivré${accord(y.p)} en route (son escorte est tombée)`, false);
      continue;
    }
    const cachot = cachotDe(m, pr.chez);
    if (Math.hypot(x.x - cachot[0], x.y - cachot[1]) < 1.2) { pr.ou = cachot; pr.escorte = null; if (x.vie.mission?.sorte === 'cachot') x.vie.mission = null; continue; }
    pr.ou = [x.x, x.y];
  }
  // Plus personne à emmener (le prisonnier est mort, libéré par la paix, ou sa peine est finie) : l'escorte lâche sa mission.
  for (const x of m.habitants) if (x.vie.mission?.sorte === 'cachot' && !escorte(m, x)) x.vie.mission = null;
}

// ─── Qui tombe : prisonnier, roi détrôné, poule prise ───
quandIlTombe.push((m, x, y, issue, raid) => {
  const g = m.societe.guerre;
  // Une perte, dans une guerre entre leurs deux royaumes : le camp qui la subit s'use (bien plus si c'est son roi).
  const w = guerreEntre(m, x.p.royaume, y.p.royaume);
  if (w && (issue === 'capturer' || y.fiche.mort)) user(w, y.p.royaume, estRoi(y.p) ? G.usureRoi : G.usurePerte);
  if (y.fiche.mort) { if (raid) { g.stats.morts++; noter(m, `${nom(y)} meurt dans le raid`, false); } return; }
  if (issue === 'prendre') {
    if (m.economie.pouleChez === y.p.id) { donner(m, x.p.id, `prise de force par ${nom(x)}, dans un raid`); const r = raidDe(m, x.p.id); if (r) { r.fait = 'la poule est prise'; r.phase = 'retour'; } noter(m, `${nom(x)} (${x.p.royaume}) prend la poule à ${nom(y)}`, true); }
    return;
  }
  if (issue !== 'capturer') return;
  const chez = x.p.role === 'bandit' ? x.p.maison : x.p.royaume;
  // Celui qui portait la poule la perd : elle va à qui le capture.
  if (m.economie.pouleChez === y.p.id) { donner(m, x.p.id, `reprise à ${nom(y)}, fait prisonnier`); noter(m, `${nom(x)} (${x.p.royaume}) reprend la poule à ${nom(y)}`, true); }
  // L'escorte (après les tests de la V2 : le prisonnier allait seul au cachot) : celui qui l'a pris l'emmène ; le prisonnier le suit.
  y.fiche.prisonnier = { chez, jusqua: m.horloge.t + G.joursPrison * REGLAGES.dureeJournee, ou: [x.x, x.y], escorte: x.p.id };
  x.vie.mission = confier('cachot', cachotDe(m, chez), [0, 24], { activite: `emmène ${y.p.prenom} au cachot (${chez})`, bulle: '⛓',
    raison: `Quand ${il(x)} a fait un prisonnier · Alors ${il(x)} l'emmène au cachot (${chez})` }, { loin: true });
  y.vie.mission = null; y.eco.course = null; g.stats.prisonniers++;
  for (const h of m.habitants) if (h.vie.reaction?.cible === y.p.id) h.vie.reaction = null;
  // Un roi capturé perd sa couronne (décidé : le 4ᵉ chemin vers le trône) ; la succession la donnera au suivant.
  if (estRoi(y.p)) {
    const pl = m.societe.places.find((p) => p.titulaire === y.p.id);
    if (pl) { pl.titulaire = null; pl.ancien = y.p.id; pl.libreDepuis = lireHeure(m.horloge).jour; }
    y.p.grade = 'chevalier'; g.stats.roisCaptures++;
    const r = raidDe(m, x.p.id); if (r) { r.fait = `le roi ${y.p.prenom} est capturé`; r.phase = 'retour'; }
    noter(m, `le roi ${nom(y)} (${y.p.royaume}) est capturé par ${nom(x)} (${x.p.royaume}) : il perd sa couronne`, true);
  } else if (y.p.role === 'bandit' && y.p.grade === 'chef') {
    const r = raidDe(m, x.p.id); if (r) { r.fait = `le chef ${y.p.prenom} est pris`; r.phase = 'retour'; }
    noter(m, `${nom(x)} (${x.p.royaume}) prend le chef de bande ${nom(y)}`, true);
  } else noterLoi(m, `${nom(y)} (${y.p.royaume}) est fait prisonnier par ${nom(x)} (${chez})`);
});

// ─── Le joueur dans la guerre ───
/** Frapper un ennemi (un soldat d'un royaume en guerre avec le sien, ou un attaquant de son royaume) n'est pas un crime. */
crochetsGuerre.ennemiDuJoueur = (m, h) => {
  const rj = royaumeDuJoueur(m);
  if (!rj) return false;
  const r = m.societe.guerre.raids.find((x) => x.troupe.includes(h.p.id));
  return (!!r && r.contre === rj) || (enGuerre(m, rj, h.p.royaume) && soldat(h.p));
};
/** Le joueur tombe aux mains de l'ennemi : prisonnier (le temps file) ; roi, il perd sa couronne ; la poule, on la lui prend. */
crochetsGuerre.joueurPris = (m, par, issue) => {
  if (issue !== 'capturer') return false;
  const j = m.joueur, g = m.societe.guerre, t = m.horloge.t, jour = lireHeure(m.horloge).jour;
  const chez = par.p.role === 'bandit' ? par.p.maison : par.p.royaume;
  if (m.economie.pouleChez === 'joueur') donner(m, par.p.id, `prise au naufragé, fait prisonnier par ${nom(par)}`);
  const pl = j.place?.place;
  const wj = guerreEntre(m, par.p.royaume, royaumeDuJoueur(m) ?? '');
  if (wj) user(wj, royaumeDuJoueur(m)!, pl && estRoi(pl) ? G.usureRoi : G.usurePerte);
  if (pl && estRoi(pl)) {
    pl.titulaire = null; pl.ancien = 'joueur'; pl.libreDepuis = jour; j.place = null; g.stats.roisCaptures++;
    noter(m, `le roi (le naufragé, ${pl.royaume}) est capturé par ${nom(par)} (${par.p.royaume}) : il perd sa couronne`, true);
  }
  const ou = cachotDe(m, chez);
  j.x = ou[0]; j.y = ou[1]; j.fiche.pv = Math.ceil(j.fiche.pvMax / 2); j.recolte = null;
  const jusqua = t + G.joursPrison * REGLAGES.dureeJournee;
  j.fiche.prisonnier = { chez, jusqua, ou }; j.occupeJusqua = jusqua; j.attend = true;
  g.stats.prisonniers++;
  m.evenements.push(`⛓ Tu es fait prisonnier par ${par.p.prenom} (${chez}) : au cachot ${G.joursPrison} jours au plus (la paix te libérera).`);
  return true;
};
