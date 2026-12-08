// La poule aux œufs d'or (V1, S18). Unique ; elle pond chaque matin ; elle appartient à qui la tient (on peut la porter, la voler,
// la vendre). Elle circule par la convoitise et l'usure : l'usure monte avec le temps, bien plus vite selon qui l'on est (les rois
// la gardent le plus longtemps) ; usé, on la vend au plus offrant (pas à la guilde, qui refuse). Le roi du royaume essaie de la
// racheter, jusqu'à aller négocier lui-même. Le chef de bande la prend aux siens. On l'apprend par les yeux : celui qui la tient
// l'emporte avec lui. Un roi qui l'a perdue écrit « retrouver la poule » sur l'ardoise : un haut fait.
import { nom, type Habitant } from './habitants';
import { estKo, noter } from './loi';
import type { Monde } from './monde';
import { ajouter, compter, retirer } from './objets';
import { REGLAGES } from './reglages';
import type { Pt } from './geo';
import { acte } from './relations';
import { personne } from './societe';
import { lireHeure } from './temps';
import { a } from './traits';

const P = REGLAGES.poule;
export interface EtatPoule {
  usure: number;
  /** Ce que chaque royaume sait de l'endroit où elle est (son roi) : chez qui, et depuis quand. */
  connue: Record<string, string>;
  /** Le royaume qui l'a perdue et la cherche (« retrouver la poule », un haut fait). */
  cherchee: string | null;
  journal: string[];
}
export const nouvellePoule = (): EtatPoule => ({ usure: 0, connue: { plaines: '', port: '', montagnes: '' }, cherchee: null, journal: [] });

/** Qui la tient : le joueur, un habitant, ou le trésor d'un royaume (personne). */
export function detenteur(m: Monde): { joueur: boolean; h: Habitant | null; royaume: string } {
  const id = m.economie.pouleChez;
  if (id === 'joueur') return { joueur: true, h: null, royaume: '' };
  if (id.startsWith('royaume:')) return { joueur: false, h: null, royaume: id.slice(8) };
  const h = m.habitants.find((x) => x.p.id === id) ?? null;
  return { joueur: false, h, royaume: h?.p.royaume ?? 'hors' };
}
/** Où est la poule (le mode triche la montre sur la carte) : chez qui la tient ; au trésor, près du roi. */
export function ouEstLaPoule(m: Monde): Pt | null {
  const d = detenteur(m);
  if (d.joueur) return [m.joueur.x, m.joueur.y];
  if (d.h) return [d.h.x, d.h.y];
  const roi = roiDe(m, d.royaume);
  return roi ? [roi.x, roi.y] : null;
}
const estRoi = (h: Habitant | null) => !!h && h.p.role === 'noblesse' && h.p.grade === 'roi';
const roiDe = (m: Monde, r: string) => m.habitants.find((h) => !h.eco.mort && h.p.role === 'noblesse' && h.p.grade === 'roi' && h.p.royaume === r);

/** La valeur de la poule : … jours de ponte (le prix qu'on en demande). */
export const prixPoule = (): number => P.valeurEnJours * REGLAGES.economie.ponte;

/** Changer de main (une vente, un vol, un don) ; le royaume qui la perd se met à la chercher. */
export function donner(m: Monde, a: string, raison: string): void {
  const avant = detenteur(m);
  if (avant.joueur) retirer(m.joueur.sac, 'poule', 1);
  if (a === 'joueur') ajouter(m.joueur.sac, 'poule', 1);
  m.economie.pouleChez = a;
  m.poule.usure = 0;
  const roiAvant = estRoi(avant.h) ? avant.h!.p.royaume : avant.royaume && !avant.h && !avant.joueur ? avant.royaume : null;
  const apres = detenteur(m);
  if (roiAvant && !(estRoi(apres.h) && apres.h!.p.royaume === roiAvant)) { m.poule.cherchee = roiAvant; m.poule.connue[roiAvant] = ''; }
  if (estRoi(apres.h) && m.poule.cherchee === apres.h!.p.royaume) m.poule.cherchee = null;
  noterPoule(m, `la poule passe ${a === 'joueur' ? 'au naufragé' : `à ${apres.h ? nom(apres.h) : a}`} (${raison})`);
}

/** Chaque matin : l'usure de celui qui la tient (décidé : bien plus vite selon qui l'on est ; les rois la gardent le plus longtemps). */
export function userPoule(m: Monde): void {
  const d = detenteur(m);
  if (d.joueur || !d.h) return;
  const h = d.h, U = P.usure;
  const vitesse = estRoi(h) ? U.roi : h.p.role === 'noblesse' ? U.noble : h.p.role === 'bandit' ? U.bandit : h.p.role === 'marchand' ? U.marchand : h.p.role === 'garde' ? U.garde : U.autre;
  m.poule.usure += vitesse * (a(h.vie.traits, 'courageux') ? 0.7 : a(h.vie.traits, 'peureux') ? 1.5 : 1);
  if (m.poule.usure < 100) return;
  // Usé : il la vend au plus offrant (décidé ; pas à la guilde). Un roi la vend à un autre roi ; les autres d'abord à leur roi.
  const offres = (['plaines', 'port', 'montagnes'] as const).map((r) => ({ r, roi: roiDe(m, r) })).filter((x) => x.roi && x.roi !== h)
    .map((x) => ({ ...x, prix: Math.min(prixPoule(), Math.floor(m.economie.tresors[x.r] * P.partDuTresor)) })).filter((x) => x.prix > 0)
    .sort((x, y) => y.prix - x.prix);
  const marchand = m.habitants.filter((x) => !x.eco.mort && x.p.role === 'marchand' && x.p.royaume !== 'hors').sort((x, y) => y.eco.bourse - x.eco.bourse)[0];
  const o = offres[0];
  if (o && (!marchand || o.prix >= marchand.eco.bourse * 0.8 || h.p.role !== 'bandit')) {
    m.economie.tresors[o.r] -= o.prix; payer(m, h, o.prix);
    donner(m, o.roi!.p.id, `vendue au roi ${o.roi!.p.prenom} (${o.r}) pour ${o.prix} œufs d'or : ${nom(h)} était usé${h.p.genre === 'F' ? 'e' : ''}`);
  } else if (marchand) {
    const prix = Math.floor(marchand.eco.bourse * 0.8); marchand.eco.bourse -= prix; payer(m, h, prix);
    donner(m, marchand.p.id, `vendue au marchand ${nom(marchand)} pour ${prix} œufs d'or : ${nom(h)} était usé${h.p.genre === 'F' ? 'e' : ''}`);
  }
}
/** Le vendeur est payé (un roi : au trésor). */
function payer(m: Monde, h: Habitant, prix: number): void { if (estRoi(h)) m.economie.tresors[h.p.royaume] += prix; else h.eco.bourse += prix; }

/** Chaque jour : le roi rachète la poule à qui la tient dans son royaume (décidé : jusqu'à aller négocier lui-même) ; le chef de bande la prend aux siens. */
export function convoitises(m: Monde): void {
  const d = detenteur(m);
  if (d.joueur || !d.h) return;
  const h = d.h;
  if (h.p.role === 'bandit' && h.p.grade !== 'chef') {
    const chef = m.habitants.find((x) => !x.eco.mort && x.p.role === 'bandit' && x.p.grade === 'chef' && x.p.maison === h.p.maison);
    if (chef) donner(m, chef.p.id, `le chef ne négocie pas avec les siens : il la prend`);
    return;
  }
  if (estRoi(h) || h.p.role === 'bandit') return;
  const roi = roiDe(m, h.p.royaume);
  if (!roi || !m.poule.connue[h.p.royaume]) return;
  const offre = Math.min(prixPoule(), Math.floor(m.economie.tresors[h.p.royaume] * P.partDuTresor));
  // Il va le voir lui-même (on le voit traverser le royaume) ; l'autre accepte si l'offre est belle, ou s'il est déjà un peu usé.
  roi.vie.mission = { activite: `va racheter la poule (chez ${h.p.prenom})`, bulle: '🐔', vers: [[h.x, h.y]], tournee: false, heures: [10, 16], raison: `Quand le roi sait qui tient la poule · Alors il va la racheter lui-même` };
  if (offre >= prixPoule() * P.offreAcceptee || m.poule.usure >= P.usurePourVendre) {
    m.economie.tresors[h.p.royaume] -= offre; h.eco.bourse += offre;
    roi.vie.mission = null;
    donner(m, roi.p.id, `rachetée par le roi ${roi.p.prenom} pour ${offre} œufs d'or`);
  }
}

/** À chaque pas : on la voit chez qui la tient (un roi la garde au château ; les autres l'emportent avec eux) ; un garde qui la voit le dit à son roi. */
export function voirLaPoule(m: Monde): void {
  const d = detenteur(m), t = m.horloge.t;
  if (d.joueur || !d.h || estRoi(d.h)) { if (estRoi(d.h)) m.poule.connue[d.h!.p.royaume] = `chez le roi ${d.h!.p.prenom}`; return; }
  const h = d.h;
  for (const g of m.habitants) {
    if (g.eco.mort || g.p.role !== 'garde' || estKo(g, t) || !['plaines', 'port', 'montagnes'].includes(g.p.royaume)) continue;
    if (Math.hypot(g.x - h.x, g.y - h.y) > P.voir) continue;
    if (!m.poule.connue[g.p.royaume]) noterPoule(m, `le garde ${g.p.prenom} (${g.p.royaume}) voit la poule chez ${nom(h)} et le dit à son roi`);
    m.poule.connue[g.p.royaume] = `chez ${nom(h)}, vue le jour ${lireHeure(m.horloge).jour}`;
  }
  if (Math.hypot(m.joueur.x - h.x, m.joueur.y - h.y) < P.voir) {
    const c = m.joueur.carnet;
    const deja = c.savoirs.get('poule')?.lignes[0];
    const ligne = `Tu as vu la poule chez ${nom(h)} (${h.p.role}${h.p.role === 'bandit' ? `, ${h.p.maison.replace('camp_', 'bande du ')}` : `, ${h.p.royaume}`}).`;
    if (deja !== ligne) { c.savoirs.set('poule', { titre: 'la poule', lignes: [ligne], appris: `de tes yeux, jour ${lireHeure(m.horloge).jour}` }); m.evenements.push(`🐔 ${ligne}`); }
  }
}

// ─── Le joueur et la poule ───

/** Voler la poule à qui la tient (dans le dialogue) : un vol (s'il est vu) ; le royaume qui la perd la cherchera. */
export function volerPoule(m: Monde, h: Habitant): string {
  if (m.economie.pouleChez !== h.p.id) return '';
  if (compter(m.joueur.sac, 'poule') === 0 && !m.joueur.sac.cases.some((c) => !c)) return 'Plus de place dans ton sac.';
  donner(m, 'joueur', `volée par le naufragé à ${nom(h)}`);
  acte(m.societe.relations, personne(h), { id: 'joueur', traits: m.joueur.traits }, -60, 'tu lui as volé la poule');
  return 'Tu prends la poule ! Elle pondra pour toi chaque matin… mais on va la chercher.';
}

/** Vendre la poule à un roi (le trésor paie une part de ce qu'il a). */
export function vendrePoule(m: Monde, roi: Habitant): string {
  if (m.economie.pouleChez !== 'joueur') return '';
  const prix = Math.min(prixPoule(), Math.floor(m.economie.tresors[roi.p.royaume] * P.partDuTresor));
  m.economie.tresors[roi.p.royaume] -= prix; m.joueur.bourse += prix;
  donner(m, roi.p.id, `vendue par le naufragé au roi ${roi.p.prenom} pour ${prix} œufs d'or`);
  return `Tu vends la poule au roi ${roi.p.prenom} : ${prix} œufs d'or.`;
}

/** Rendre la poule au roi qui l'a perdue : un haut fait (décidé : « retrouver la poule »), une récompense, et le roi t'en sait gré. */
export function rendrePoule(m: Monde, roi: Habitant): string {
  if (m.economie.pouleChez !== 'joueur' || m.poule.cherchee !== roi.p.royaume) return '';
  const prix = Math.floor(Math.min(prixPoule(), m.economie.tresors[roi.p.royaume] * P.partDuTresor) * P.recompense);
  m.economie.tresors[roi.p.royaume] -= prix; m.joueur.bourse += prix;
  donner(m, roi.p.id, `rendue par le naufragé au roi ${roi.p.prenom}`);
  if (!m.joueur.hautsFaits.includes('a retrouvé la poule')) m.joueur.hautsFaits.push('a retrouvé la poule');
  acte(m.societe.relations, personne(roi), { id: 'joueur', traits: m.joueur.traits }, 60, 'tu lui as rendu la poule');
  return `Tu rends la poule au roi ${roi.p.prenom}. Un haut fait ! Il te récompense : ${prix} œufs d'or, et il t'en sait gré.`;
}

function noterPoule(m: Monde, texte: string): void {
  m.poule.journal.push(`jour ${lireHeure(m.horloge).jour} : ${texte}`);
  if (m.poule.journal.length > 200) m.poule.journal.splice(0, m.poule.journal.length - 200);
  noter(m, texte);
}
