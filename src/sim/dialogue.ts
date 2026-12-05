// Parler à quelqu'un (v0.7, S21 ; `16-interface.md` §5) : son nom, son rôle, sa place, ses traits (décidé : visibles quand on lui parle),
// ce qu'il pense de toi (en mots), ce qu'il fait et ce qui lui manque ; les actions qui ont un sens ici, grisées avec leur raison sinon.
// En discutant, il parle de ses proches (décidé : le graphe du carnet se remplit aussi en discutant).
import { apprendreLien } from './carnet';
import { ouverte, prixVente, type Boutique } from './economie';
import type { Habitant } from './habitants';
import { annoncer, moi, quand, taverneIci, type Monde } from './monde';
import { OBJETS } from './objets';
import { REGLAGES } from './reglages';
import { acte, avisDe, avisEnMots, lien, palier } from './relations';
import { ageDe, personne, TAVERNES } from './societe';
import { lireHeure } from './temps';
import { nomTrait } from './traits';

/** Le PNJ à qui l'on peut parler (tout près). */
export function pnjProche(m: Monde): Habitant | null {
  let best: Habitant | null = null, d = REGLAGES.porteeAction + 0.1;
  for (const h of m.habitants) {
    if (h.eco.mort) continue;
    const dd = Math.hypot(h.x - m.joueur.x, h.y - m.joueur.y);
    if (dd < d) { d = dd; best = h; }
  }
  return best;
}

export interface ActionDialogue { texte: string; raison: string | null; sorte: 'commercer' | 'ardoise' | 'taverne' }
export interface Dialogue {
  h: Habitant; titre: string; place: string; traits: string[]; avis: string; fait: string; dit: string[]; actions: ActionDialogue[];
  boutique: Boutique | null;
}

const ROLES_F: Record<string, string> = { fermier: 'fermière', 'bûcheron': 'bûcheronne', carrier: 'carrière', berger: 'bergère', 'pêcheur': 'pêcheuse', meunier: 'meunière', herboriste: 'herboriste', tisserand: 'tisserande', outilleur: 'outilleuse', armurier: 'armurière', constructeur: 'constructrice', marchand: 'marchande', tavernier: 'tavernière', journalier: 'journalière', intendant: 'intendante', bandit: 'bandit' };

/** Parler à quelqu'un : ce qu'on voit et ce qu'on apprend (et ça s'écrit dans le carnet). */
export function parler(m: Monde, h: Habitant): Dialogue {
  const c = m.joueur.carnet, jour = lireHeure(m.horloge).jour, f = h.p.genre === 'F';
  const role = h.p.grade && h.p.grade !== h.p.role ? `${h.p.grade} (${h.p.role})` : f ? ROLES_F[h.p.role] ?? h.p.role : h.p.role;
  const titre = `${h.p.prenom} ${h.p.nom} — ${role}, ${Math.floor(ageDe(h, m.horloge))} ans (${h.p.royaume === 'hors' ? 'le comptoir' : h.p.royaume})`;
  // Ce qu'on apprend : ses traits (décidé : visibles quand on lui parle).
  const fiche = c.gens.get(h.p.id);
  c.gens.set(h.p.id, { id: h.p.id, rencontre: fiche?.rencontre ?? quand(m), traits: [...h.vie.traits], vueLe: quand(m) });
  // Une fois par jour, parler rapproche un peu.
  if (m.parleLe.get(h.p.id) !== jour) {
    m.parleLe.set(h.p.id, jour);
    acte(m.societe.relations, personne(h), moi(m), REGLAGES.relations.parler, 'vous avez parlé');
    acte(m.societe.relations, moi(m), personne(h), REGLAGES.relations.parler, 'vous avez parlé');
    if (!fiche) annoncer(m, `Tu fais la connaissance de ${h.p.prenom} ${h.p.nom}.`);
  }
  // En discutant, il parle de ses proches (et de ceux qu'il ne supporte pas).
  const dit: string[] = [];
  const liens = [...(m.societe.relations.liens.get(h.p.id) ?? new Map()).entries()]
    .map(([id, l]) => ({ o: m.habitants.find((x) => x.p.id === id), l })).filter((x) => x.o && !x.o.eco.mort && x.o !== h);
  const ami = liens.filter((x) => x.l.avis >= REGLAGES.relations.paliers.ami).sort((a, b) => b.l.avis - a.l.avis)[0];
  const ennemi = liens.filter((x) => x.l.avis <= REGLAGES.relations.paliers.hostile).sort((a, b) => a.l.avis - b.l.avis)[0];
  if (ami?.o) { dit.push(`« ${ami.o.p.prenom} ${ami.o.p.nom} ? ${palier(ami.l.avis) === 'proche' ? 'C’est quelqu’un de très cher.' : 'Un ami.'} »`); apprendreLien(c, h.p.id, ami.o.p.id, palier(ami.l.avis) === 'proche' ? 'proches' : 'amis', `${h.p.prenom} te l'a dit, ${quand(m)}`); }
  if (ennemi?.o) { dit.push(`« Ne me parle pas de ${ennemi.o.p.prenom} ${ennemi.o.p.nom}. »`); apprendreLien(c, h.p.id, ennemi.o.p.id, 'ennemis', `${h.p.prenom} te l'a dit, ${quand(m)}`); }
  // Ce qui lui manque.
  if (h.eco.faim < 30) dit.push('« J’ai faim. »');
  if (h.p.role === 'journalier' && ageDe(h, m.horloge) >= 10) dit.push(h.vie.commande ? `« J’ai une commande : ${h.vie.commande.n} ${OBJETS[h.vie.commande.objet].nom} pour ${h.vie.commande.nom}. »` : '« Je cherche une place. »');
  const sienne = m.economie.boutiques.find((b) => b.tenanciers.includes(h) && !b.marche) ?? m.economie.boutiques.find((b) => b.tenanciers.includes(h));
  const manque = m.societe.ardoise.commandes.filter((x) => x.boutique === sienne);
  if (manque.length) dit.push(`« Il nous manque ${manque.map((x) => OBJETS[x.objet].nom).join(', ')} : c’est sur l’ardoise. »`);
  if (h.p.conjoint) { const cj = m.habitants.find((x) => x.p.id === h.p.conjoint); if (cj) { dit.push(`« Je vis avec ${cj.p.prenom}. »`); apprendreLien(c, h.p.id, cj.p.id, 'en couple', `${h.p.prenom} te l'a dit, ${quand(m)}`); } }
  // Les actions qui ont un sens ici.
  const actions: ActionDialogue[] = [];
  const b = sienne && Math.hypot(sienne.point[0] - m.joueur.x, sienne.point[1] - m.joueur.y) < 2 ? sienne : null;
  if (sienne) actions.push({ texte: `Commercer (${sienne.nom})`, raison: !b ? 'pas ici : à sa boutique' : !ouverte(sienne) ? "la boutique n'est pas ouverte" : null, sorte: 'commercer' });
  if (taverneIci(m)) actions.push({ texte: "Lire l'ardoise", raison: null, sorte: 'ardoise' });
  if (h.p.role === 'tavernier') {
    const tav = m.economie.boutiques.find((x) => x.id === TAVERNES[h.p.royaume]);
    const prix = tav ? prixVente(m.economie, tav, 'biere') : 10;
    actions.push({ texte: `Qui s'entend avec qui ? (offrir une bière : ${prix} œufs)`, raison: m.joueur.bourse < prix ? `il faut ${prix} œufs` : null, sorte: 'taverne' });
  }
  const avis = lien(m.societe.relations, h.p.id, 'joueur');
  const avisTexte = `${f ? 'Elle' : 'Il'} ${avisEnMots(avis?.avis)}${avis && avis.pourquoi && avis.pourquoi !== 'ils se côtoient' ? ` (${avis.pourquoi})` : ''}.`;
  return {
    h, titre, place: h.travail ? h.travail.nom : 'pas de place', traits: h.vie.traits.map((t) => nomTrait(t, h.p.genre)), avis: avisTexte,
    fait: h.intention?.activite ?? '…', dit, actions, boutique: b,
  };
}

/** La taverne, lieu de savoir (décidé) : contre une bière, le tavernier dit qui s'entend avec qui dans le royaume (et c'est daté). */
export function demanderAuTavernier(m: Monde, h: Habitant): string {
  const tav = m.economie.boutiques.find((x) => x.id === TAVERNES[h.p.royaume]);
  const prix = tav ? prixVente(m.economie, tav, 'biere') : 10;
  if (m.joueur.bourse < prix) return `Il faut ${prix} œufs.`;
  m.joueur.bourse -= prix; if (tav) tav.caisse += prix;
  const P = REGLAGES.relations.paliers, r = m.societe.relations, gens = m.habitants.filter((x) => !x.eco.mort && x.p.royaume === h.p.royaume);
  let n = 0;
  const appris = `le tavernier (${h.p.prenom}), ${quand(m)}`;
  for (const x of gens) for (const y of gens) {
    if (x.p.id >= y.p.id) continue;
    const ab = avisDe(r, x.p.id, y.p.id), ba = avisDe(r, y.p.id, x.p.id);
    if (!lien(r, x.p.id, y.p.id)) continue;
    const p = ab >= P.proche && ba >= P.proche ? 'proches' : ab >= P.ami && ba >= P.ami ? 'amis' : ab <= P.hostile && ba <= P.hostile ? 'ennemis' : null;
    if (p) { apprendreLien(m.joueur.carnet, x.p.id, y.p.id, x.p.conjoint === y.p.id ? 'en couple' : p, appris); n++; }
  }
  acte(r, personne(h), moi(m), REGLAGES.relations.commercer, 'tu lui as payé une bière');
  annoncer(m, `${h.p.prenom} te raconte qui s'entend avec qui (${n} liens, dans ton carnet).`);
  return `Tu offres une bière (${prix} œufs). ${h.p.prenom} parle : ${n} liens notés dans ton carnet (onglet « Les gens »).`;
}
