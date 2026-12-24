// Parler à quelqu'un : son nom, son rôle, sa place, ses traits (décidé : visibles quand on lui parle),
// ce qu'il pense de toi (en mots), ce qu'il fait et ce qui lui manque ; les actions qui ont un sens ici, grisées avec leur raison sinon.
// En discutant, il parle de ses proches (décidé : le graphe du carnet se remplit aussi en discutant).
import { estRoi, savoirsDe, type Savoir } from './capacites';
import { ROYAUMES_DE_LA_CARTE } from './lieux';
import { apprendreLien } from './carnet';
import { impotSur, ouverte, prixVente, venteDans, type Boutique } from './economie';
import { plan, type Habitant } from './habitants';
import { reagir, suivre } from './cerveau';
import { enTropSur } from './garder';
import { pronom } from './mots';
import { annoncer, quand, type Monde } from './monde';
import { joueurPresent, moi, taverneIci } from './joueur';
import { ajouter, OBJETS, retirer, type IdObjet } from './objets';
import { repasEnTrop } from './courses';
import { REGLAGES } from './reglages';
import { peutVoir, quiEstDevant } from './vue';
import { acte, avisDe, avisEnMots, lien, palier, pourquoiDe } from './relations';
import { ageDe, annonces, personne, tauxDuRoyaume, TAVERNES } from './societe';
import { aborder } from './societe/commun';
import { lireHeure, prochain } from './temps';
import { nomTrait } from './traits';
import { prixPoule } from './poule';
import { adoubementImpossible, mariageImpossible } from './cour';
import { duelImpossible, refusDuChef } from './bandes';
import { campDuJoueur } from './embuscades';
import { ordresPour, type Ordres } from './ordres';

/** Le PNJ à qui l'on peut parler (tout près). */
/** Quelqu'un à qui parler, devant soi : éveillé et conscient (après les tests, déc. 2026 : un assommé discutait ; un endormi ou un
 *  assommé, on peut le voler ou le frapper, pas lui parler). */
/** (L'audit, déc. 2026 : quelqu'un dans son dos passait avant le coffre qu'on regardait ; on ne parle qu'à qui est devant soi.) */
export const pnjProche = (m: Monde): Habitant | null => { const h = quiEstDevant(m, REGLAGES.porteeAction + 0.1, true); return h && peutVoir(m, h) ? h : null; };

interface ActionDialogue { texte: string; raison: string | null; sorte: 'commercer' | 'ardoise' | 'donner' | 'acheter' | 'demanderAManger' | 'taverne' | 'intendance' | 'caserne' | 'comptoir' | 'pardon' | 'vendrePoule' | 'rendrePoule' | 'adouber' | 'marier' | 'bande' | 'duel' }
export interface Dialogue {
  h: Habitant; titre: string; place: string; traits: string[]; avis: string; fait: string; dit: string[]; actions: ActionDialogue[];
  boutique: Boutique | null;
  /** Ce que le joueur, s'il est roi ou capitaine, peut lui ordonner. */
  ordres: Ordres[];
}

const ROLES_F: Record<string, string> = { fermier: 'fermière', 'bûcheron': 'bûcheronne', carrier: 'carrière', berger: 'bergère', 'pêcheur': 'pêcheuse', meunier: 'meunière', herboriste: 'herboriste', tisserand: 'tisserande', outilleur: 'outilleuse', armurier: 'armurière', marchand: 'marchande', tavernier: 'tavernière', journalier: 'journalière', intendant: 'intendante', bandit: 'bandit' };

// ─── Écouter (décidé, 21/12 : le jeu ne se fige pas ; celui à qui l'on parle s'arrête, tant que dure la conversation) ───
const minutes = (n: number) => (n / 1440) * REGLAGES.dureeJournee;
/** On lui parle : il refuse (une phrase), ou il s'arrête et se tourne vers toi (une réaction : toute urgence passe avant). Il refuse s'il
 *  fait déjà autre chose de pressé (une réaction), s'il a un devoir (une mission), ou s'il t'en veut. La même chose pour un habitant à
 *  qui un autre parlerait. */
export function ecouter(m: Monde, h: Habitant): string | null {
  const t = m.horloge.t, r = h.vie.reaction, il = pronom(h.p);
  if (r && r.sorte === 'ecoute') return null;
  if (r && t < r.jusqua) return `🚫 ${h.p.prenom} ne t'écoute pas : ${il} ${r.activite}.`;
  const p = plan(h, m.horloge);
  if (p === h.vie.mission) return `🚫 ${h.p.prenom} : « Pas maintenant. » (${il} ${p.activite})`;
  if (avisDe(m.societe.relations, h.p.id, 'joueur') <= REGLAGES.relations.paliers.hostile) return `🚫 ${h.p.prenom} : « Laisse-moi tranquille. » (${pourquoiDe(m.societe.relations, h.p.id, 'joueur')})`;
  // Il te fait face (la marche le tourne vers qui il « suit ») sans te courir après : il ne bougerait qu'au-delà de la distance où la
  // conversation cesse (tu t'éloignes : elle cesse).
  h.vie.reaction = reagir(t, 'ecoute', [h.x, h.y], { activite: "t'écoute", bulle: '👂', raison: `Quand on lui parle · Alors ${il} s'arrête et écoute` },
    { jusqua: t + minutes(REGLAGES.ecoute.minutes), suit: suivre('joueur', REGLAGES.porteeAction + REGLAGES.ecoute.marge), plan: p.sorte });
  return null;
}
/** Pendant la conversation : il écoute encore (rend null), ou elle cesse (rend pourquoi) : une urgence passe avant, on s'éloigne, ou ce
 *  qu'il allait faire change (l'heure de sa boutique, du soir : « il faut que j'y aille »). */
export function garderEcoute(m: Monde, h: Habitant): string | null {
  const r = h.vie.reaction, t = m.horloge.t;
  if (h.fiche.mort) return `${h.p.prenom} est mort${h.p.genre === 'F' ? 'e' : ''}.`;
  if (r?.sorte !== 'ecoute') return `${h.p.prenom} s'en va${h.intention ? ` : ${pronom(h.p)} ${h.intention.activite}` : ''}.`;
  if (Math.hypot(h.x - m.joueur.x, h.y - m.joueur.y) > REGLAGES.porteeAction + REGLAGES.ecoute.marge) { h.vie.reaction = null; return `Tu t'éloignes de ${h.p.prenom}.`; }
  const p = plan(h, m.horloge);
  if (p.sorte !== r.plan) { h.vie.reaction = null; return `${h.p.prenom} : « Il faut que j'y aille. » (${pronom(h.p)} ${p.activite})`; }
  r.jusqua = t + minutes(REGLAGES.ecoute.minutes);
  return null;
}
/** La conversation est finie : il reprend ce qu'il faisait. */
export function finEcoute(h: Habitant): void { if (h.vie.reaction?.sorte === 'ecoute') h.vie.reaction = null; }

/** Parler à quelqu'un : ce qu'on voit et ce qu'on apprend (et ça s'écrit dans le carnet). */
export function parler(m: Monde, h: Habitant): Dialogue {
  const c = m.joueur.carnet, jour = lireHeure(m.horloge).jour, f = h.p.genre === 'F';
  const role = h.p.grade && h.p.grade !== h.p.role ? `${h.p.grade} (${h.p.role})` : f ? ROLES_F[h.p.role] ?? h.p.role : h.p.role;
  const titre = `${h.p.prenom} ${h.p.nom} — ${role}, ${Math.floor(ageDe(h, m.horloge))} ans (${h.p.royaume === 'hors' ? 'le comptoir' : h.p.royaume})`;
  // Ce qu'on apprend : ses traits (décidé : visibles quand on lui parle).
  const fiche = c.gens.get(h.p.id);
  c.gens.set(h.p.id, { id: h.p.id, rencontre: fiche?.rencontre ?? quand(m), traits: [...h.fiche.traits], vueLe: quand(m) });
  // Une fois par jour, parler rapproche un peu.
  if (m.parleLe.get(h.p.id) !== jour) {
    m.parleLe.set(h.p.id, jour);
    // Parler, c'est bavarder (décidé, 21/12 : `aborder`, comme deux habitants entre eux ; ça se voit au-dessus de vous deux).
    aborder(m.societe, m.horloge, joueurPresent(m), { ...personne(h), x: h.x, y: h.y, parle: true }, 'bavardent', false);
    if (!fiche) annoncer(m, `Tu fais la connaissance de ${h.p.prenom} ${h.p.nom}.`);
  }
  // En discutant, il parle de ses proches (et de ceux qu'il ne supporte pas).
  const dit: string[] = [];
  const liens = [...(m.societe.relations.liens.get(h.p.id) ?? new Map()).entries()]
    .map(([id, l]) => ({ o: m.habitants.find((x) => x.p.id === id), l })).filter((x) => x.o && !x.o.fiche.mort && x.o !== h);
  const ami = liens.filter((x) => x.l.avis >= REGLAGES.relations.paliers.ami).sort((a, b) => b.l.avis - a.l.avis)[0];
  const ennemi = liens.filter((x) => x.l.avis <= REGLAGES.relations.paliers.hostile).sort((a, b) => a.l.avis - b.l.avis)[0];
  if (ami?.o) { dit.push(`« ${ami.o.p.prenom} ${ami.o.p.nom} ? ${palier(ami.l.avis) === 'proche' ? 'C’est quelqu’un de très cher.' : 'Un ami.'} »`); apprendreLien(c, h.p.id, ami.o.p.id, palier(ami.l.avis) === 'proche' ? 'proches' : 'amis', `${h.p.prenom} te l'a dit, ${quand(m)}`); }
  if (ennemi?.o) { dit.push(`« Ne me parle pas de ${ennemi.o.p.prenom} ${ennemi.o.p.nom}. »`); apprendreLien(c, h.p.id, ennemi.o.p.id, 'ennemis', `${h.p.prenom} te l'a dit, ${quand(m)}`); }
  // Ce qui lui manque.
  if (h.fiche.faim < 30) dit.push('« J’ai faim. »');
  if (h.p.role === 'journalier' && ageDe(h, m.horloge) >= 10) dit.push(h.vie.commande ? `« J’ai une commande : ${h.vie.commande.n} ${OBJETS[h.vie.commande.objet].nom} pour ${h.vie.commande.nom}. »` : '« Je cherche une place. »');
  const sienne = m.economie.boutiques.find((b) => b.tenanciers.includes(h) && !b.marche) ?? m.economie.boutiques.find((b) => b.tenanciers.includes(h));
  const manque = m.societe.ardoise.commandes.filter((x) => x.boutique === sienne);
  if (manque.length) dit.push(`« Il nous manque ${manque.map((x) => OBJETS[x.objet].nom).join(', ')} : c’est sur l’ardoise. »`);
  if (h.fiche.conjoint) { const cj = m.habitants.find((x) => x.p.id === h.fiche.conjoint); if (cj) { dit.push(`« Je vis avec ${cj.p.prenom}. »`); apprendreLien(c, h.p.id, cj.p.id, 'en couple', `${h.p.prenom} te l'a dit, ${quand(m)}`); } }
  // Les actions qui ont un sens ici.
  const actions: ActionDialogue[] = [];
  const b = sienne && Math.hypot(sienne.point[0] - m.joueur.x, sienne.point[1] - m.joueur.y) < 2 ? sienne : null;
  if (sienne) actions.push({ texte: `Commercer (${sienne.nom})`, raison: !b ? 'pas ici : à sa boutique' : !ouverte(sienne) ? "la boutique n'est pas ouverte" : null, sorte: 'commercer' });
  if (taverneIci(m)) actions.push({ texte: "Lire l'ardoise", raison: null, sorte: 'ardoise' });
  // Demander à manger (trouvé par les joueurs automatiques, déc. 2026 : un joueur sans le sou mourait de faim, les PNJ, eux, demandent) :
  // la règle des PNJ — à quelqu'un qui t'apprécie, qui a un repas en plus du sien.
  if (!m.joueur.fiche.sac.cases.some((c) => c && OBJETS[c.id].nourrit))
    actions.push({ texte: `🙏 Demander à manger à ${h.p.prenom}`, raison: refusDeNourrir(m, h), sorte: 'demanderAManger' });
  // Donner de la main à la main (l'audit, déc. 2026) : à manger, de l'or, un objet.
  // Acheter ce qu'il porte (décidé, 21/12 : la même règle pour tous ; le marchand sur la route, le fermier avec son blé).
  const vend = enTropSur(h);
  actions.push({ texte: `🛒 Acheter ce qu'${pronom(h.p)} porte${vend.length ? ` (${vend.slice(0, 3).map(([id]) => OBJETS[id].icone).join(' ')})` : ''}`, raison: vend.length ? null : `${pronom(h.p)} ne porte rien à vendre`, sorte: 'acheter' });
  actions.push({ texte: `🎁 Donner quelque chose à ${h.p.prenom}`, raison: m.joueur.fiche.bourse <= 0 && !m.joueur.fiche.sac.cases.some((c) => c && c.id !== 'poule') ? "tu n'as rien à donner" : null, sorte: 'donner' });
  const sait = savoirsDe(h.p);
  if (sait.includes('taverne')) {
    const tav = m.economie.boutiques.find((x) => x.id === TAVERNES[h.p.royaume]);
    const prix = tav ? prixVente(m.economie, tav, 'biere') : 10;
    actions.push({ texte: `Qui s'entend avec qui ? (offrir une bière : ${prix} œufs d'or)`, raison: m.joueur.fiche.bourse < prix ? `il faut ${prix} œufs d'or` : null, sorte: 'taverne' });
  }
  // Les lieux de savoir (décidé) : l'intendance, la caserne, le comptoir.
  if (sait.includes('intendance')) actions.push({ texte: 'Le royaume en chiffres (l’intendance)', raison: null, sorte: 'intendance' });
  if (sait.includes('caserne')) actions.push({ texte: 'La garde (la caserne)', raison: null, sorte: 'caserne' });
  if (sait.includes('comptoir')) actions.push({ texte: "Les prix de l'île (le comptoir)", raison: null, sorte: 'comptoir' });
  // Demander pardon au roi (décidé : le roi peut pardonner un banni). (Voler se fait dans le monde, de dos : touche V.)
  if (estRoi(h.p) && (m.joueur.fiche.etoiles[h.p.royaume] ?? 0) >= 3) {
    const l = lien(m.societe.relations, h.p.id, 'joueur');
    actions.push({ texte: 'Demander pardon', raison: (l?.avis ?? 0) >= REGLAGES.relations.paliers.ami ? null : 'le roi ne t’apprécie pas assez', sorte: 'pardon' });
  }
  // La poule : la vendre à un roi, ou la rendre à celui qui l'a perdue (un haut fait). (La voler : de dos, touche V.)
  const roi = estRoi(h.p);
  if (roi && m.economie.pouleChez === 'joueur') {
    actions.push({ texte: `🐔 Vendre la poule (${Math.min(prixPoule(), Math.floor(m.economie.tresors[h.p.royaume] * REGLAGES.poule.partDuTresor))} œufs d'or)`, raison: null, sorte: 'vendrePoule' });
    if (m.poule.cherchee === h.p.royaume) actions.push({ texte: '🐔 Rendre la poule à son roi (un haut fait)', raison: null, sorte: 'rendrePoule' });
  }
  // La bande (décidé, 24/12) : demander au chef d'y entrer ; une fois dedans, le défier pour prendre sa place.
  if (h.p.role === 'bandit' && h.p.grade === 'chef') {
    const camp = campDuJoueur(m);
    if (!camp) actions.push({ texte: '🗡 Demander à rejoindre la bande', raison: refusDuChef(m, h.p.maison, 'joueur'), sorte: 'bande' });
    else if (camp === h.p.maison) actions.push({ texte: `⚔ Défier ${h.p.prenom} en duel, pour être le chef (qui tombe peut y rester)`, raison: duelImpossible(m, h), sorte: 'duel' });
  }
  // La cour : l'adoubement (un haut fait et l'appréciation du roi), le mariage.
  if (roi) actions.push({ texte: '⚔ Demander à être adoubé', raison: adoubementImpossible(m, h), sorte: 'adouber' });
  if (h.p.role !== 'bandit' && ageDe(h, m.horloge) >= REGLAGES.vie.ageCouple) actions.push({ texte: '💍 Demander en mariage', raison: mariageImpossible(m, h), sorte: 'marier' });
  const avis = lien(m.societe.relations, h.p.id, 'joueur');
  const pq = pourquoiDe(m.societe.relations, h.p.id, 'joueur');
  const avisTexte = `${f ? 'Elle' : 'Il'} ${avisEnMots(avis?.avis)}${avis && pq && pq !== 'ils se côtoient' ? ` (${pq})` : ''}.`;
  return {
    h, titre, place: h.travail ? h.travail.nom : 'pas de place', traits: h.fiche.traits.map((t) => nomTrait(t, h.p.genre)), avis: avisTexte,
    fait: h.intention?.activite ?? '…', dit, actions, boutique: b, ordres: ordresPour(m, h),
  };
}

/** Ce qu'on sait à la taverne : qui s'entend avec qui dans le royaume (noté dans le carnet ; rend le nombre de liens). */
function quiSentend(m: Monde, royaume: string, appris: string): number {
  const P = REGLAGES.relations.paliers, r = m.societe.relations, gens = m.habitants.filter((x) => !x.fiche.mort && x.p.royaume === royaume);
  let n = 0;
  for (const x of gens) for (const y of gens) {
    if (x.p.id >= y.p.id) continue;
    const ab = avisDe(r, x.p.id, y.p.id), ba = avisDe(r, y.p.id, x.p.id);
    if (!lien(r, x.p.id, y.p.id)) continue;
    const p = ab >= P.proche && ba >= P.proche ? 'proches' : ab >= P.ami && ba >= P.ami ? 'amis' : ab <= P.hostile && ba <= P.hostile ? 'ennemis' : null;
    if (p) { apprendreLien(m.joueur.carnet, x.p.id, y.p.id, x.fiche.conjoint === y.p.id ? 'en couple' : p, appris); n++; }
  }
  return n;
}

/** La taverne, lieu de savoir (décidé) : contre une bière, le tavernier dit qui s'entend avec qui dans le royaume (et c'est daté). */
export function demanderAuTavernier(m: Monde, h: Habitant): string {
  const tav = m.economie.boutiques.find((x) => x.id === TAVERNES[h.p.royaume]);
  const prix = tav ? prixVente(m.economie, tav, 'biere') : 10;
  if (m.joueur.fiche.bourse < prix) return `Il faut ${prix} œufs d'or.`;
  m.joueur.fiche.bourse -= prix; if (tav) tav.caisse += prix;
  const n = quiSentend(m, h.p.royaume, `le tavernier (${h.p.prenom}), ${quand(m)}`);
  acte(m.societe.relations, personne(h), moi(m), REGLAGES.relations.commercer, 'tu lui as payé une bière', 'commercer');
  annoncer(m, `${h.p.prenom} te raconte qui s'entend avec qui (${n} liens, dans ton carnet).`);
  return `Tu offres une bière (${prix} œufs d'or). ${h.p.prenom} parle : ${n} liens notés dans ton carnet (onglet « Les gens »).`;
}

/** Un lieu de savoir (décidé) : on y apprend, d'un coup et daté, ce que le lieu sait. */
export function apprendreAuLieu(m: Monde, h: Habitant, sorte: Exclude<Savoir, 'taverne'>): string {
  noterSavoir(m, sorte, h.p.royaume, `${h.p.prenom} ${h.p.nom}, ${quand(m)}`);
  const quoi = { intendance: "t'ouvre les registres de l'intendance", caserne: 'te parle de la garde', comptoir: "te donne les prix de toute l'île" }[sorte];
  return `${h.p.prenom} ${quoi} : c'est dans ton carnet (K, « Le savoir »).`;
}

/** Ce que sait ton rôle (décidé, 24/12) : noté dans le carnet dès que tu prends la place, puis tenu à jour chaque heure où tu es à ton poste.
 *  Quand tu la quittes, il te reste ce que tu savais, daté. */
export function savoirDuRole(m: Monde, aSonPoste: boolean, heureSonne: boolean): void {
  const j = m.joueur, pl = j.place?.place, qui = pl ? `${pl.id}:${pl.role}:${pl.grade ?? ''}` : undefined, nouveau = qui !== j.savoirDe;
  j.savoirDe = qui;
  if (!pl || !(nouveau || (aSonPoste && heureSonne))) return;
  const sait = savoirsDe(pl);
  for (const x of sait) noterSavoir(m, x, pl.royaume, `ton rôle, ${quand(m)}`);
  if (nouveau && sait.length) annoncer(m, `📖 Ton rôle t'apprend : ${sait.map((x) => ({ taverne: "qui s'entend avec qui (G, « Les gens »)", intendance: "le royaume en chiffres et l'impôt (K, « Le savoir »)", caserne: 'la garde et les recherchés (K, « Le savoir »)', comptoir: "les prix de l'île (K, « Le savoir »)" })[x]).join(', ')}.`);
}

/** L'impôt expliqué : quand, combien et pourquoi, qui paie, un exemple. */
function lignesDeLImpot(m: Monde, r: string): string[] {
  const E = REGLAGES.economie, A = REGLAGES.agenda.impot, taux = tauxDuRoyaume(m.societe, m.habitants, r), pc = `${Math.round(taux * 100)} %`;
  const gens = m.habitants.filter((x) => !x.fiche.mort && x.p.royaume === r), moyenne = Math.round(gens.reduce((a, x) => a + x.fiche.bourse, 0) / Math.max(1, gens.length));
  return [
    `l'impôt : ${pc} (${m.societe.impotDuRoi?.[r] !== undefined ? 'fixé par le roi' : `les gens ont ${moyenne} œufs d'or en moyenne : plus ils sont riches, plus il monte`}) · prochaine tournée : jour ${prochain(A, m.horloge)}, de ${A.heure} h à minuit, puis tous les ${A.tousLes} jours${m.economie.tresors[r] >= E.tresorSansImpot ? ' (le trésor déborde : pas d\'impôt tant que ça dure)' : ''}`,
    `qui paie : ceux que l'intendant trouve là où il passe, une fois chacun (qui n'est pas là ne paie pas)`,
    `combien : chacun garde ${E.franchise} œufs d'or, l'impôt se prend sur le reste (avec 100, on paie ${impotSur(100, taux)}) ; une boutique en garde ${E.reserveBoutique} dans sa caisse`,
  ];
}

/** Écrire dans le carnet ce que sait un lieu (daté, et de qui on le tient). */
function noterSavoir(m: Monde, sorte: Savoir, r: string, appris: string): void {
  if (sorte === 'taverne') { quiSentend(m, r, appris); return; }
  const c = m.joueur.carnet;
  const gens = m.habitants.filter((x) => !x.fiche.mort && x.p.royaume === r);
  if (sorte === 'intendance') {
    const places = annonces(m.societe, r, lireHeure(m.horloge).jour).filter((a) => a.sorte === 'place').length;
    const chantiers = m.societe.chantiers.liste.filter((x) => x.royaume === r);
    const roi = gens.find((x) => estRoi(x.p)), cap = gens.find((x) => x.p.grade === 'capitaine'), int = gens.find((x) => x.p.role === 'intendant'), moiAussi = (role: string, grade: string) => { const p = m.joueur.place?.place; return p?.royaume === r && p.role === role && p.grade === grade; };
    c.savoirs.set(`intendance:${r}`, { titre: `${r} : l'intendance`, appris, lignes: [
      `${gens.length} habitants (${gens.filter((x) => ageDe(x, m.horloge) < 20).length} jeunes, ${gens.filter((x) => x.p.role === 'journalier').length} journaliers)`,
      `le trésor : ${m.economie.tresors[r].toLocaleString('fr-FR')} œufs d'or`,
      ...lignesDeLImpot(m, r),
      `${places} places à prendre · ${chantiers.length} chantier${chantiers.length > 1 ? 's' : ''} en cours${chantiers.length ? ` (${chantiers.map((x) => x.nom).join(', ')})` : ''}`,
      `le roi : ${roi ? `${roi.p.prenom} ${roi.p.nom}` : moiAussi('noblesse', 'roi') ? 'toi' : 'personne'} · le capitaine : ${cap ? `${cap.p.prenom} ${cap.p.nom}` : moiAussi('garde', 'capitaine') ? 'toi' : 'personne'} · l'intendant : ${int ? `${int.p.prenom} ${int.p.nom}` : moiAussi('intendant', 'intendant') ? 'toi' : 'personne'}`,
    ] });
    return;
  }
  if (sorte === 'caserne') {
    const gardes = gens.filter((x) => x.p.role === 'garde');
    const pl = m.joueur.place?.place, sien = pl?.role === 'garde' && pl.royaume === r ? pl.grade : null;
    const par = (g: string) => [...gardes.filter((x) => x.p.grade === g).map((x) => x.p.prenom), ...(sien === g ? ['toi'] : [])].join(', ') || 'personne';
    c.savoirs.set(`caserne:${r}`, { titre: `${r} : la caserne`, appris, lignes: [
      `${gardes.length + (sien ? 1 : 0)} gardes : capitaine ${par('capitaine')} · sergents ${par('sergent')} · recrues ${par('recrue')}`,
      `${m.societe.places.filter((p) => p.reserve && p.royaume === r).length} places de réserve · pour entrer : une arme, et que le capitaine t'apprécie`,
      `les recherchés : ${gens.concat(m.habitants.filter((x) => !x.fiche.mort && x.p.royaume !== r)).filter((x) => (x.fiche.etoiles[r] ?? 0) > 0).map((x) => `${x.p.prenom} ${x.p.nom} (${'★'.repeat(x.fiche.etoiles[r])})`).join(', ') || 'personne'}${(m.joueur.fiche.etoiles[r] ?? 0) > 0 ? ` ; et toi (${'★'.repeat(m.joueur.fiche.etoiles[r])})` : ''}`,
    ] });
    return;
  }
  const lignes: string[] = [];
  const objets: IdObjet[] = ['pain', 'plat_poisson', 'plat_mouton', 'ble', 'poisson', 'mouton', 'buche', 'pierre', 'minerai', 'herbes', 'outil', 'outil_pierre', 'outil_fer', 'arme', 'besace'];
  for (const id of objets) lignes.push(`${OBJETS[id].icone} ${OBJETS[id].nom} : ${ROYAUMES_DE_LA_CARTE.map((x) => `${x} ${venteDans(m.economie, x as 'plaines', id)}`).join(' · ')}`);
  c.savoirs.set('comptoir', { titre: "le comptoir : les prix de l'île (à la vente)", appris, lignes });
}

/** Pourquoi il ne te donnerait pas à manger (ou rien) : la règle des PNJ (il t'apprécie, il a un repas en plus du sien). */
export function refusDeNourrir(m: Monde, h: Habitant): string | null {
  if ((lien(m.societe.relations, h.p.id, 'joueur')?.avis ?? 0) < REGLAGES.relations.paliers.ami) return `${h.p.prenom} ne t'apprécie pas assez`;
  if (!repasEnTrop(h)) return `${h.p.prenom} n'a rien en plus de son repas`;
  return null;
}
/** Demander à manger : il te donne un repas (et s'en souvient). */
export function demanderAManger(m: Monde, h: Habitant): string {
  const non = refusDeNourrir(m, h);
  if (non) return `Impossible : ${non}.`;
  const id = repasEnTrop(h)!;
  retirer(h.fiche.sac, id, 1); ajouter(m.joueur.fiche.sac, id, 1);
  acte(m.societe.relations, moi(m), personne(h), REGLAGES.relations.donner, `${h.p.prenom} t'a donné à manger`, 'donner');
  return `${h.p.prenom} te donne : ${OBJETS[id].nom}.`;
}
