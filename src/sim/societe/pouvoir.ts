// Le pouvoir et le commerce : les chantiers, les marchands et l'ardoise, la tournée de l'impôt, la réserve de la garde.
import { accord, pronom } from '../mots';
import { estCapitaine, gardeDeBase, payeParLeTresor, estRoi } from '../capacites';
import { ROYAUMES_DE_LA_CARTE, siegeDe } from '../lieux';
import { confier, finir, suivre } from '../cerveau';
import { type Pnj } from '../donnees';
import { coffreDe, prendre } from '../depots';
import { acheterA, idDuTresor, impotSur, paieJusquALImpot, porterPour, prixVente, tauxImpot, type Boutique, type Economie } from '../economie';
import { type Pt } from '../geo';
import { arriveA, nom, present, librePourUneMission, type Habitant } from '../habitants';
import { ajouter, compter, retirer, type IdObjet } from '../objets';
import { REGLAGES } from '../reglages';
import { lireHeure, type Horloge } from '../temps';
import { besoinDe, budgetDe, noter as noterChantier, ouvrir, veutAgrandir, type Chantier } from '../chantiers';
import { livrer, retirerCommande } from '../ardoise';
import { V, type Tournee, type Societe, TAVERNES, NOMS_ROLES, ageDe, vivants, il, noter, personne, leJoueur } from './commun';
import { acte, avisDe } from '../relations';
import { annonces, quitterSaPlace } from './places';

/** Le propriétaire qui a de l'épargne agrandit sa maison (décidé : épargner, améliorer sa maison ; bois → pierre → fer). */
export function proprietairesQuiAgrandissent(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  for (const m of soc.maisons) {
    if (m.fonction || !m.proprietaire || m.stade >= 3 || soc.chantiers.liste.some((c) => c.maison === m.id)) continue;
    const h = habitants.find((x) => x.p.id === m.proprietaire && !x.fiche.mort);
    if (!h) continue;
    const budget = budgetDe(eco, m.royaume, besoinDe('agrandir', m.stade));
    if (!veutAgrandir(h, budget)) continue;
    h.fiche.bourse -= budget;
    const b = soc.placeur.t.batiments.find((x) => x.ref === m.id);
    ouvrir(soc.chantiers, eco, horloge, { royaume: m.royaume, sorte: 'agrandir', nom: `agrandir ${m.nom}`, maison: m.id, payeur: h.p.id, point: b ? b.porte : soc.plage, stade: m.stade }, budget);
    noter(soc, horloge, `${nom(h)} fait agrandir ${m.nom} (stade ${m.stade} → ${m.stade + 1}) : ${budget} œufs d'or (Quand ${il(h)} a de l'épargne · Si sa maison peut grandir · Alors ${il(h)} ouvre un chantier)`);
  }
}

type Projet = { c: Parameters<typeof ouvrir>[3]; pourquoi: string; budget: number };
/** Ce que le roi pourrait bâtir, dans l'ordre (décidé : selon ce qui manque) : réparer ce qu'un raid a cassé, une place de plus s'il y a des
 *  bras sans place, agrandir une maison à vendre, sinon un ouvrage. */
export function projetsDuRoi(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge, r: string): Projet[] {
  const res: Omit<Projet, 'budget'>[] = [];
  const journaliers = vivants(habitants).filter((h) => h.p.role === 'journalier' && h.p.royaume === r && ageDe(h, horloge) >= V.ageCouple).length;
  const libres = annonces(soc, r).filter((a) => a.sorte === 'place' && !a.condition && !a.exige).length;
  // Réparer ce qu'un raid a cassé (un lieu de travail qui a perdu un palier).
  const casse = eco.boutiques.find((b) => b.royaume === r && (b.palier ?? 1) < (b.palierDepart ?? 1) && !soc.chantiers.liste.some((y) => y.lieu === b.id));
  if (casse) res.push({ c: { royaume: r, sorte: 'ouvrage', nom: `réparer ${casse.nom}`, lieu: casse.id, payeur: `roi:${r}`, point: soc.placeur.praticable(casse.point, 2) }, pourquoi: "un raid l'a cassé" });
  // Des bras sans place : une place de plus, là où l'on nourrit le royaume (le métier le plus nombreux qui récolte de quoi manger).
  const metiers = ['fermier', 'pêcheur', 'berger', 'meunier', 'herboriste', 'tisserand'];
  const modele = metiers.map((role) => soc.places.find((p) => p.royaume === r && p.role === role && !p.grade)).find(Boolean);
  if (modele) {
    const tr = soc.placeur.travail({ id: `chantier_${r}`, prenom: '', nom: '', genre: 'H', age: 30, royaume: r as Pnj['royaume'], lieu: '', role: modele.role, grade: null, maison: '', travail: modele.travail, richesse: '', oeufs: 0, outil: 0 }, soc.plage);
    res.push({ c: { royaume: r, sorte: 'place', nom: `${NOMS_ROLES[modele.role] ?? modele.role} de plus`, role: modele.role, travail: modele.travail, payeur: `roi:${r}`, point: tr?.points[0] ?? soc.plage }, pourquoi: journaliers > libres ? `${journaliers} journaliers pour ${libres} places` : 'des bras de plus' });
  }
  // Agrandir une maison du royaume (à vendre), pour les familles.
  const m = soc.maisons.find((x) => x.royaume === r && !x.proprietaire && !x.fonction && x.stade < 3 && !soc.chantiers.liste.some((y) => y.maison === x.id));
  const b = m && soc.placeur.t.batiments.find((x) => x.ref === m.id);
  if (m) res.push({ c: { royaume: r, sorte: 'agrandir', nom: `agrandir ${m.nom}`, maison: m.id, payeur: `roi:${r}`, point: b ? b.porte : soc.plage, stade: m.stade }, pourquoi: 'une maison à vendre, trop petite pour une famille' });
  // Un ouvrage (une muraille, un pont, une route) : il fait travailler le royaume et remet l'or en circulation.
  const OUVRAGES = ['la muraille', 'un pont', 'la route', 'le quai', 'la place'];
  const quoi = OUVRAGES[soc.chantiers.prochain % OUVRAGES.length], tav = soc.placeur.taverne(r);
  res.push({ c: { royaume: r, sorte: 'ouvrage', nom: `${quoi} (${r})`, payeur: `roi:${r}`, point: tav ? soc.placeur.praticable(tav.porte, 3) : soc.plage }, pourquoi: 'le roi embellit son royaume' });
  // (La place de plus ne vient qu'après l'agrandissement si personne n'attend de place.)
  if (journaliers <= libres) { const k = res.findIndex((x) => x.c.sorte === 'place'); if (k >= 0) res.push(...res.splice(k, 1)); }
  return res.map((x) => ({ ...x, budget: budgetDe(eco, r, besoinDe(x.c.sorte, x.c.stade)) }));
}
/** Ouvrir le chantier choisi, payé par le trésor. */
export function batir(soc: Societe, eco: Economie, horloge: Horloge, r: string, p: Projet, qui: string): void {
  eco.tresors[r] -= p.budget;
  ouvrir(soc.chantiers, eco, horloge, p.c, p.budget);
  noter(soc, horloge, `${qui} (${r}) ouvre un chantier : ${p.c.nom} (${p.pourquoi})`);
}

/** Le roi construit quand le trésor déborde (décidé : selon ce qui manque ; construire crée des places). Le joueur roi décide lui-même. */
export function leRoiConstruit(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  const CH = REGLAGES.chantiers;
  for (const r of ROYAUMES_DE_LA_CARTE) {
    if (soc.places.some((p) => p.titulaire === 'joueur' && estRoi(p) && p.royaume === r)) continue;
    const enCours = soc.chantiers.liste.filter((c) => c.payeur === `roi:${r}`).length;
    const max = CH.chantiersDuRoiMax + Math.floor(Math.max(0, eco.tresors[r] - CH.tresorPourConstruire) / CH.chantierDePlusPar);
    if (eco.tresors[r] < CH.tresorPourConstruire || enCours >= max) continue;
    const roi = vivants(habitants).find((h) => estRoi(h.p) && h.p.royaume === r);
    const p = projetsDuRoi(soc, habitants, eco, horloge, r)[0];
    if (!p) continue;
    // Le roi ne construit qu'avec ce qui déborde (décidé : il garde de quoi payer sa garde) : après le chantier, il lui reste de quoi
    // payer tous ceux qu'il paie jusqu'au lendemain de la prochaine tournée de l'impôt (corrigé après les tests de la V1 : il bâtissait
    // juste après l'impôt, le trésor se vidait avant le suivant, et les gardes partaient faute de paie).
    if (eco.tresors[r] - p.budget < Math.max(CH.tresorPourConstruire / 2, paieJusquALImpot(eco, r, lireHeure(horloge).jour, soc.places.some((p) => p.titulaire === 'joueur' && p.royaume === r && payeParLeTresor(p)) ? 1 : 0))) continue;
    batir(soc, eco, horloge, r, p, roi ? `le roi ${roi.p.prenom}` : 'le royaume');
  }
}

/** Un chantier fini : la maison grandit, ou une place s'ouvre ; ce qui reste de la caisse retourne au payeur. */
export function finirChantier(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge, c: Chantier): void {
  const jour = lireHeure(horloge).jour;
  if (c.sorte === 'agrandir' && c.maison) {
    const m = soc.maisons.find((x) => x.id === c.maison);
    if (m) { m.stade = Math.min(3, m.stade + 1); const b = soc.placeur.t.batiments.find((x) => x.ref === m.id); if (b) b.stade = m.stade; }
  } else if (c.lieu) {
    const b = eco.boutiques.find((x) => x.id === c.lieu);
    if (b) b.palier = Math.min(b.palierDepart ?? 1, (b.palier ?? 1) + 1);
  } else if (c.sorte === 'place' && c.role) {
    soc.places.push({ id: soc.places.length + 1000 + c.id, royaume: c.royaume, role: c.role, grade: null, travail: c.travail ?? null, logement: null, camp: null, titulaire: null, libreDepuis: jour });
  }
  // Ses commandes de l'ardoise s'effacent (l'or mis de côté revient d'abord à la caisse).
  for (const x of soc.ardoise.commandes.filter((y) => y.boutique === c.boutique)) { const h = habitants.find((o) => o.p.id === x.preneur); if (h) h.vie.commande = null; if (x.preneur === 'joueur') soc.ardoise.ratesDuJoueur.push(`annulée : ${c.boutique.nom} est fini`); retirerCommande(soc.ardoise, x); }
  const reste = c.boutique.caisse; c.boutique.caisse = 0;
  const payeur = habitants.find((h) => h.p.id === c.payeur && !h.fiche.mort);
  // Le reste de la caisse : dans le coffre de la maison agrandie (rien ne passe à distance) ; sinon (provisoire) au payeur, au trésor.
  const ma = c.maison ? soc.maisons.find((x) => x.id === c.maison) : undefined;
  if (ma) {
    const coffre = coffreDe(eco.depots, ma.id, ma.stade, payeur?.p.maison === ma.id ? payeur.couchage : c.point, ma.proprietaire);
    coffre.bourse += reste;
    // (Les matières en trop aussi, s'il y a la place.)
    for (const [k, n] of Object.entries(c.boutique.stock) as [IdObjet, number][]) if (n > 0) ajouter(coffre.sac, k, n);
  } else if (payeur) payeur.fiche.bourse += reste; else eco.tresors[c.payeur.startsWith('roi:') ? c.payeur.slice(4) : c.royaume] += reste;
  noterChantier(soc.chantiers, horloge, `chantier fini : ${c.nom} (${c.royaume})`);
  noter(soc, horloge, `chantier fini : ${c.nom} (${c.royaume})${c.sorte === 'place' ? ' : une place de plus, annoncée à la taverne' : ''}`);
}

/** À une place de marché : livrer les commandes de ce royaume qu'on peut remplir ; prendre celles d'ailleurs qui rapportent, en achetant ici. */
/** Brancher la société sur l'économie (les marchands et l'ardoise). */
export function brancher(soc: Societe, eco: Economie): void { eco.surCommerce = (h, b) => marchandEtCommandes(soc, eco, h, b); eco.tourneeImpot = true;
  // Demander à manger (décidé après les tests de la V1) : on va voir quelqu'un qui nous apprécie ; il s'en souvient, et nous aussi.
  eco.avis = (de, sur) => avisDe(soc.relations, de.p.id, sur.p.id);
  eco.joueurIci = (p) => !!soc.joueur && Math.hypot(soc.joueur.x - p[0], soc.joueur.y - p[1]) < REGLAGES.portees.mainPropre;
  eco.maisonDe = (ref) => { const x = soc.maisons.find((y) => y.id === ref); return x ? { stade: x.stade, proprietaire: x.proprietaire } : null; };
  eco.apresDon = (qui, a) => { acte(soc.relations, personne(a), personne(qui), REGLAGES.relations.donner, `${nom(qui)} lui a donné à manger`, 'donner'); };
}

function marchandEtCommandes(soc: Societe, eco: Economie, h: Habitant, marche: Boutique): Set<IdObjet> {
  const ar = soc.ardoise, jour = Math.floor(soc.heureVue / 24) + 1, garde = new Set<IdObjet>();
  // Livrer ici (provisoire : le marchand livre depuis la place du marché).
  for (const c of ar.commandes.filter((x) => x.royaume === marche.royaume && (x.preneur === h.p.id || !x.preneur))) {
    if (compter(h.fiche.sac, c.objet) <= 0) continue;
    livrer(ar, c, h.fiche.sac, h.fiche, jour, `${nom(h)} (marchand)`);
  }
  // Prendre une commande d'ailleurs, si l'objet se trouve ici moins cher (avec la marge du marchand).
  for (const c of ar.commandes) {
    if (c.preneur || c.royaume === marche.royaume || (marche.stock[c.objet] ?? 0) <= 0) continue;
    const prix = prixVente(eco, marche, c.objet);
    if (prix * (1 + REGLAGES.economie.margeMarchand) > c.prixUnite) continue;
    const budget = { bourse: Math.floor(h.fiche.bourse * 0.5) }; h.fiche.bourse -= budget.bourse;
    const n = acheterA(eco, marche, h.fiche.sac, budget, c.objet, c.n);
    h.fiche.bourse += budget.bourse;
    if (n > 0) { c.preneur = h.p.id; h.eco.prixPaye[c.objet] = prix; }
  }
  for (const c of ar.commandes) if (c.preneur === h.p.id) garde.add(c.objet);
  return garde;
}

export function commencerTournees(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  for (const r of ROYAUMES_DE_LA_CARTE) {
    const v = vivants(habitants).filter((h) => h.p.royaume === r);
    const intendants = v.filter((h) => h.p.role === 'intendant' && librePourUneMission(h, horloge.t));
    const col = intendants.find((h) => h.p.grade === 'intendant') ?? intendants[0];
    if (!col) continue;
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
    const ordre: Tournee['etapes'] = [];
    let p: Pt = [col.x, col.y];
    while (etapes.length) { etapes.sort((a, b) => Math.hypot(a.point[0] - p[0], a.point[1] - p[1]) - Math.hypot(b.point[0] - p[0], b.point[1] - p[1])); const e = etapes.shift()!; ordre.push(e); p = e.point; }
    const escorte = v.filter((h) => gardeDeBase(h.p) && librePourUneMission(h, horloge.t)).sort((a, b) => Math.hypot(a.x - col.x, a.y - col.y) - Math.hypot(b.x - col.x, b.y - col.y))[0];
    const t: Tournee = { royaume: r, collecteur: col.p.id, escorte: escorte?.p.id ?? null, etapes: ordre, i: 0, leve: 0, maisons: 0, payes: [], taux: soc.impotDuRoi?.[r] ?? tauxImpot(habitants, r), depuis: horloge.t };
    soc.tournees.push(t);
    noter(soc, horloge, `${nom(col)} commence la tournée de l'impôt (${r}, ${ordre.length} maisons, ${Math.round(t.taux * 100)} %)${escorte ? `, escorté${accord(col.p)} par ${nom(escorte)}` : ''}`);
  }
}

/** L'intendant fait payer ceux qu'il trouve à moins de… d'une étape (dans la maison, la taverne, la boutique). */
const ICI = 2.5;
export function avancerTournees(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  const heure = lireHeure(horloge).heure;
  for (const t of [...soc.tournees]) {
    const col = habitants.find((h) => h.p.id === t.collecteur), esc = habitants.find((h) => h.p.id === t.escorte);
    const fin = !col || !present(col, horloge.t) || t.i >= t.etapes.length || heure >= 23.9 || heure < 12;
    if (fin) {
      finir(col, 'impot'); finir(esc, 'escorte');
      soc.tournees.splice(soc.tournees.indexOf(t), 1);
      // Là où l'intendant n'est pas passé, on ne paie pas cette semaine (décidé après les tests de la V1 : pas d'impôt à distance).
      noter(soc, horloge, `fin de la tournée de l'impôt (${t.royaume}) : ${t.leve} œufs d'or levés dans ${t.maisons} maisons et boutiques${t.i < t.etapes.length ? ` (${t.etapes.length - t.i} pas visitées : elles ne paient pas)` : ''}`);
      continue;
    }
    const e = t.etapes[t.i];
    col!.vie.mission = confier('impot', e.point, [19, 24], { activite: `lève l'impôt (${e.nom})`, bulle: '📜', raison: `Quand c'est le soir, en fin de semaine · Si ${pronom(col!.p)} est intendant · Alors ${pronom(col!.p)} lève l'impôt, maison par maison` });
    // (Seulement s'il n'a pas un autre devoir : sinon deux devoirs se disputaient le garde, qui faisait des allers-retours.)
    if (esc && !esc.fiche.mort && (!esc.vie.mission || (esc.vie.mission.sorte === 'escorte' && !esc.vie.mission.escorte && esc.vie.mission.suit?.qui !== col!.p.id)))
      esc.vie.mission = confier('escorte', [col!.x, col!.y], [19, 24], { activite: `escorte l'intendant (${col!.p.prenom})`, bulle: '🛡', raison: `Quand l'intendant fait sa tournée · Alors un garde l'escorte` }, { suit: suivre(col!.p.id) });
    const arrive = arriveA(col!, e.point, 0.9);
    if (!arrive) continue;
    // On donne ce qu'on a (décidé), en main propre (après les tests de la V2 : rien à distance) : il fait payer ceux du royaume qu'il
    // trouve là (chez eux, à la taverne, à la boutique), une fois par semaine chacun ; qui n'est pas là ne paie pas cette semaine.
    for (const h of vivants(habitants).filter((x) => x.p.royaume === t.royaume && !t.payes.includes(x.p.id) && present(x, horloge.t) && Math.hypot(x.x - e.point[0], x.y - e.point[1]) < ICI)) {
      const k = impotSur(h.fiche.bourse, t.taux); h.fiche.bourse -= k; eco.tresors[t.royaume] += k; t.leve += k; t.payes.push(h.p.id);
      if (k > 0) acte(soc.relations, personne(col!), personne(h), REGLAGES.relations.service, `${il(h.p)} paie l'impôt`, 'service');
    }
    // Une boutique paie sur ce qu'elle a en caisse au-delà de sa réserve (décidé : on donne ce qu'on a).
    const bt = e.boutique ? eco.boutiques.find((x) => x.id === e.boutique) : undefined;
    if (bt) { const k = Math.floor(Math.max(0, bt.caisse - REGLAGES.economie.reserveBoutique) * t.taux); bt.caisse -= k; eco.tresors[t.royaume] += k; t.leve += k; }
    const j = soc.joueur;
    if (j && !t.payes.includes('joueur') && Math.hypot(j.x - e.point[0], j.y - e.point[1]) < ICI && (soc.maisons.some((m) => m.proprietaire === 'joueur' && m.royaume === t.royaume) || soc.places.some((p) => p.titulaire === 'joueur' && p.royaume === t.royaume))) {
      const k = impotSur(j.fiche.bourse, t.taux); j.fiche.bourse -= k; eco.tresors[t.royaume] += k; t.leve += k; t.payes.push('joueur');
      soc.evenementsJoueur.push(`L'intendant passe (${e.nom}) : tu paies ${k} œufs d'or d'impôt (${Math.round(t.taux * 100)} %).`);
      if (k > 0) acte(soc.relations, personne(col!), leJoueur(j), REGLAGES.relations.service, "tu paies l'impôt", 'service');
    }
    t.maisons++; t.i++; t.depuis = horloge.t;
  }
}

export function reserveDeLaGarde(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  const G = REGLAGES.garde;
  for (const r of ROYAUMES_DE_LA_CARTE) {
    const reserve = soc.places.filter((p) => p.reserve && p.royaume === r);
    const cap = vivants(habitants).find((h) => estCapitaine(h.p) && h.p.royaume === r);
    if (eco.tresors[r] >= G.tresorPourRecruter && reserve.length < G.reserveMax) {
      const caserne = soc.places.find((p) => p.role === 'garde' && p.royaume === r && p.logement)?.logement ?? null;
      soc.places.push({ id: soc.places.length + 5000, royaume: r, role: 'garde', grade: 'recrue', travail: 'caserne', logement: caserne, camp: null, titulaire: null, libreDepuis: lireHeure(horloge).jour, reserve: true });
      noter(soc, horloge, `${cap ? `le capitaine ${cap.p.prenom}` : 'le royaume'} (${r}) recrute un garde de réserve (le trésor le permet)`);
    } else if (eco.tresors[r] < G.tresorPourRenvoyer && reserve.length) {
      const p = reserve[reserve.length - 1];
      const h = habitants.find((x) => x.p.id === p.titulaire);
      if (h && !h.fiche.mort) quitterSaPlace(soc, habitants, eco, horloge, h, `${nom(h)}, garde de réserve, est renvoyé${accord(h.p)} (${r} : le trésor est bas)`);
      soc.places.splice(soc.places.indexOf(p), 1);
    }
  }
}

/** Quand le trésor ne paie plus (décidé : « trésor vide → plus de paie → moins de garde ») : un garde ou un clerc impayé depuis…
 *  jours quitte sa place (et redevient journalier) ; sa place reste, on la reprendra quand le trésor le permettra. */
export function quittentFauteDePaie(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  for (const h of vivants(habitants)) {
    if (h.eco.impaye < REGLAGES.garde.joursSansPaie || !((h.p.role === 'garde' && h.p.grade !== 'capitaine') || (h.p.role === 'intendant' && h.p.grade !== 'intendant'))) continue;
    const p = soc.places.find((x) => x.titulaire === h.p.id);
    if (!p) continue;
    quitterSaPlace(soc, habitants, eco, horloge, h, `${nom(h)} quitte ${h.p.role === 'garde' ? 'la garde' : "l'intendance"} (${h.p.royaume}) : le trésor ne ${il(h) === 'elle' ? "l'" : 'le '}paie plus depuis ${h.eco.impaye} jours`);
    h.eco.impaye = 0;
  }
}

/** Là où est le trésor de chaque royaume : son siège (tiré de la carte). */
const TRESORS: Record<string, string> = Object.fromEntries(ROYAUMES_DE_LA_CARTE.map((r) => [r, siegeDe(r) ?? '']));
// ─── Ce qu'on porte pour un coffre ───
/** Est-il au trésor de son royaume (dans le bâtiment où siège le roi) ? */
export function auTresor(soc: Societe, h: { x: number; y: number }, r: string): boolean {
  const b = soc.placeur.t.batiments.find((x) => x.ref === TRESORS[r]);
  return !!b && Math.abs(h.x - b.x) <= b.w / 2 + 0.5 && Math.abs(h.y - b.y) <= b.h / 2 + 0.5;
}
/** Chaque pas : l'or qu'on porte pour un coffre, on le dépose quand on y est (une règle pour tous : le roi et les œufs, l'intendant et une
 *  tombe, le capitaine et l'armurerie, le tenancier et ses ventes, le bandit et son butin) ; ce qu'on n'a pas vendu au marché, aussi. */
export function deposerAuxCoffres(soc: Societe, habitants: Habitant[], eco: Economie): void {
  for (const h of habitants) {
    const { pour, livre } = h.eco;
    if (h.fiche.mort || (!pour && !livre)) continue;
    const ici = (id: string) => { const b = [...eco.boutiques, ...eco.coffres].find((x) => x.id === id); return b && ((!b.camp && b.id === idDuTresor(b.royaume) && auTresor(soc, h, b.royaume)) || Math.hypot(h.x - b.point[0], h.y - b.point[1]) < REGLAGES.portees.surPlace) ? b : null; };
    for (const id of Object.keys(pour ?? {})) {
      const b = ici(id);
      if (!b) continue;
      const k = Math.min(pour![id], h.fiche.bourse);
      h.fiche.bourse -= k; b.caisse += k; delete pour![id];
    }
    if (pour && !Object.keys(pour).length) h.eco.pour = undefined;
    const b = livre && h.eco.course?.but !== 'livrer' ? ici(livre.pour) : null;
    if (b) { for (const id of Object.keys(livre!.objets) as IdObjet[]) { const n = retirer(h.fiche.sac, id, livre!.objets[id]!); if (n) b.stock[id] = (b.stock[id] ?? 0) + n; } h.eco.livre = undefined; }
  }
}
/** Une tombe sans héritier revient au royaume : un intendant va en chercher l'or et le rapporte au trésor ; ce qui reste est à qui le trouve. */
export function tombesDuRoyaume(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  const t = horloge.t;
  for (const d of [...eco.depots.liste]) {
    if (d.sorte !== 'tombe' || !d.proprietaire?.startsWith('royaume:')) continue;
    const r = d.proprietaire.slice(8);
    let col = habitants.find((h) => h.p.id === d.vaChercher);
    if (!col || !present(col, t)) { col = vivants(habitants).find((h) => h.p.role === 'intendant' && h.p.royaume === r && librePourUneMission(h, t)); d.vaChercher = col?.p.id; }
    if (!col) continue;
    if (Math.hypot(col.x - d.point[0], col.y - d.point[1]) < 1) {
      const { oeufs } = prendre(eco.depots, d, col.fiche.sac, col.fiche, true, () => false);
      porterPour(col, idDuTresor(r), oeufs);
      d.proprietaire = null; d.vaChercher = undefined; finir(col, 'recupere');
      if (eco.depots.liste.includes(d) && d.bourse <= 0 && !d.sac.cases.some(Boolean)) eco.depots.liste.splice(eco.depots.liste.indexOf(d), 1);
      noter(soc, horloge, `${nom(col)} rapporte au trésor (${r}) ce que laisse ${d.nom} : ${oeufs} œufs d'or`);
      continue;
    }
    col.vie.mission = confier('recupere', d.point, [8, 20], { activite: `va chercher ce qui revient au royaume (${d.nom})`, bulle: '📜', raison: `Quand quelqu'un meurt sans héritier · Alors ce qu'il laisse revient au royaume : ${pronom(col.p)} va le chercher` });
  }
  // Puis il le porte au trésor.
  const porte = (h: Habitant) => h.eco.pour?.[idDuTresor(h.p.royaume)] ?? 0;
  for (const h of habitants) {
    if (h.p.role !== 'intendant' || !porte(h) || h.vie.mission) continue;
    const b = soc.placeur.t.batiments.find((x) => x.ref === TRESORS[h.p.royaume]);
    if (b) h.vie.mission = confier('tresor', soc.placeur.praticable(b.porte, 2), [8, 22], { activite: 'porte de l\'or au trésor', bulle: '💰', raison: `Quand ${pronom(h.p)} porte de l'or pour le royaume · Alors ${pronom(h.p)} va le déposer au trésor` });
  }
  for (const h of habitants) if (h.vie.mission?.sorte === 'tresor' && !porte(h)) h.vie.mission = null;
}
