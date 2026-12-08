// Le pouvoir et le commerce (v0.8) : les chantiers, les marchands et l'ardoise, la tournée de l'impôt, la réserve de la garde.
import { type Pnj } from '../donnees';
import { acheterA, impotSur, prixVente, rattacher, tauxImpot, type Boutique, type Economie } from '../economie';
import { type Pt } from '../geo';
import { placer, nom, type Habitant } from '../habitants';
import { compter, type IdObjet } from '../objets';
import { REGLAGES } from '../reglages';
import { lireHeure, type Horloge } from '../temps';
import { besoinDe, budgetDe, noter as noterChantier, ouvrir, veutAgrandir, type Chantier } from '../chantiers';
import { livrer } from '../ardoise';
import { V, type Place, type Tournee, type Societe, TAVERNES, NOMS_ROLES, ageDe, vivants, il, noter, emmenager } from './commun';
import { annonces } from './places';

/** Le propriétaire qui a de l'épargne agrandit sa maison (décidé : épargner, améliorer sa maison ; bois → pierre → fer). */
export function proprietairesQuiAgrandissent(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  for (const m of soc.maisons) {
    if (m.fonction || !m.proprietaire || m.stade >= 3 || soc.chantiers.liste.some((c) => c.maison === m.id)) continue;
    const h = habitants.find((x) => x.p.id === m.proprietaire && !x.eco.mort);
    if (!h) continue;
    const budget = budgetDe(eco, m.royaume, besoinDe('agrandir', m.stade));
    if (!veutAgrandir(h, budget)) continue;
    h.eco.bourse -= budget;
    const b = soc.placeur.t.batiments.find((x) => x.ref === m.id);
    ouvrir(soc.chantiers, eco, horloge, { royaume: m.royaume, sorte: 'agrandir', nom: `agrandir ${m.nom}`, maison: m.id, payeur: h.p.id, point: b ? b.porte : soc.plage, stade: m.stade }, budget);
    noter(soc, horloge, `${nom(h)} fait agrandir ${m.nom} (stade ${m.stade} → ${m.stade + 1}) : ${budget} œufs d'or (Quand ${il(h)} a de l'épargne · Si sa maison peut grandir · Alors ${il(h)} fait venir le constructeur)`);
  }
}

/** Le roi construit quand le trésor déborde (décidé : selon ce qui manque ; construire crée des places). */
export function leRoiConstruit(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  const CH = REGLAGES.chantiers;
  for (const r of ['plaines', 'port', 'montagnes']) {
    const enCours = soc.chantiers.liste.filter((c) => c.payeur === `roi:${r}`).length;
    const max = CH.chantiersDuRoiMax + Math.floor(Math.max(0, eco.tresors[r] - CH.tresorPourConstruire) / CH.chantierDePlusPar);
    if (eco.tresors[r] < CH.tresorPourConstruire || enCours >= max) continue;
    const roi = vivants(habitants).find((h) => h.p.role === 'noblesse' && h.p.grade === 'roi' && h.p.royaume === r);
    const journaliers = vivants(habitants).filter((h) => h.p.role === 'journalier' && h.p.royaume === r && ageDe(h, horloge) >= V.ageCouple).length;
    const libres = annonces(soc, r).filter((a) => a.sorte === 'place' && !a.condition && !a.exige).length;
    let c: Parameters<typeof ouvrir>[3] | null = null, pourquoi = '';
    if (journaliers > libres) {
      // Des bras sans place : une place de plus, là où l'on nourrit le royaume (le métier le plus nombreux qui récolte de quoi manger).
      const metiers = ['fermier', 'pêcheur', 'berger', 'meunier', 'herboriste', 'tisserand'];
      const modele = metiers.map((role) => soc.places.find((p) => p.royaume === r && p.role === role && !p.grade)).find(Boolean);
      if (modele) {
        const tr = soc.placeur.travail({ id: `chantier_${r}`, prenom: '', nom: '', genre: 'H', age: 30, royaume: r as Pnj['royaume'], lieu: '', role: modele.role, grade: null, maison: '', travail: modele.travail, richesse: '', oeufs: 0, outil: 0 }, soc.plage);
        c = { royaume: r, sorte: 'place', nom: `${NOMS_ROLES[modele.role] ?? modele.role} de plus`, role: modele.role, travail: modele.travail, payeur: `roi:${r}`, point: tr?.points[0] ?? soc.plage };
        pourquoi = `${journaliers} journaliers pour ${libres} places`;
      }
    }
    if (!c) {
      // Sinon : agrandir une maison du royaume (à vendre), pour les familles.
      const m = soc.maisons.find((x) => x.royaume === r && !x.proprietaire && !x.fonction && x.stade < 3 && !soc.chantiers.liste.some((y) => y.maison === x.id));
      const b = m && soc.placeur.t.batiments.find((x) => x.ref === m.id);
      if (m) { c = { royaume: r, sorte: 'agrandir', nom: `agrandir ${m.nom}`, maison: m.id, payeur: `roi:${r}`, point: b ? b.porte : soc.plage, stade: m.stade }; pourquoi = 'une maison à vendre, trop petite pour une famille'; }
    }
    if (!c) {
      // Sinon : un ouvrage (une muraille, un pont, une route) : il fait travailler le royaume et remet l'or en circulation.
      const OUVRAGES = ['la muraille', 'un pont', 'la route', 'le quai', 'la place'];
      const quoi = OUVRAGES[soc.chantiers.prochain % OUVRAGES.length], tav = soc.placeur.taverne(r);
      c = { royaume: r, sorte: 'ouvrage', nom: `${quoi} (${r})`, payeur: `roi:${r}`, point: tav ? soc.placeur.praticable(tav.porte, 3) : soc.plage };
      pourquoi = 'rien ne manque : le roi embellit son royaume';
    }
    const budget = budgetDe(eco, r, besoinDe(c.sorte, c.stade));
    // Le roi ne construit qu'avec ce qui déborde (il garde de quoi payer sa garde).
    if (eco.tresors[r] - budget < CH.tresorPourConstruire / 2) continue;
    eco.tresors[r] -= budget;
    ouvrir(soc.chantiers, eco, horloge, c, budget);
    noter(soc, horloge, `${roi ? `le roi ${roi.p.prenom}` : 'le royaume'} (${r}) ouvre un chantier : ${c.nom} (${pourquoi} ; le trésor déborde)`);
  }
}

/** Un chantier fini : la maison grandit, ou une place s'ouvre ; ce qui reste de la caisse retourne au payeur. */
export function finirChantier(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge, c: Chantier): void {
  const jour = lireHeure(horloge).jour;
  if (c.sorte === 'agrandir' && c.maison) {
    const m = soc.maisons.find((x) => x.id === c.maison);
    if (m) { m.stade = Math.min(3, m.stade + 1); const b = soc.placeur.t.batiments.find((x) => x.ref === m.id); if (b) b.stade = m.stade; }
  } else if (c.sorte === 'place' && c.role) {
    soc.places.push({ id: soc.places.length + 1000 + c.id, royaume: c.royaume, role: c.role, grade: null, travail: c.travail ?? null, logement: null, camp: null, titulaire: null, libreDepuis: jour });
  }
  const reste = c.boutique.caisse; c.boutique.caisse = 0;
  const payeur = habitants.find((h) => h.p.id === c.payeur && !h.eco.mort);
  if (payeur) payeur.eco.bourse += reste; else eco.tresors[c.payeur.startsWith('roi:') ? c.payeur.slice(4) : c.royaume] += reste;
  noterChantier(soc.chantiers, horloge, `chantier fini : ${c.nom} (${c.royaume})`);
  noter(soc, horloge, `chantier fini : ${c.nom} (${c.royaume})${c.sorte === 'place' ? ' : une place de plus, annoncée à la taverne' : ''}`);
}

/** À une place de marché : livrer les commandes de ce royaume qu'on peut remplir ; prendre celles d'ailleurs qui rapportent, en achetant ici. */
/** Brancher la société sur l'économie (les marchands et l'ardoise). */
export function brancher(soc: Societe, eco: Economie): void { eco.surCommerce = (h, b) => marchandEtCommandes(soc, eco, h, b); eco.tourneeImpot = true; }

function marchandEtCommandes(soc: Societe, eco: Economie, h: Habitant, marche: Boutique): Set<IdObjet> {
  const ar = soc.ardoise, jour = Math.floor(soc.heureVue / 24) + 1, garde = new Set<IdObjet>();
  // Livrer ici (provisoire : le marchand livre depuis la place du marché).
  for (const c of ar.commandes.filter((x) => x.royaume === marche.royaume && (x.preneur === h.p.id || !x.preneur))) {
    if (compter(h.eco.sac, c.objet) <= 0) continue;
    livrer(ar, c, h.eco.sac, h.eco, jour, `${nom(h)} (marchand)`);
  }
  // Prendre une commande d'ailleurs, si l'objet se trouve ici moins cher (avec la marge du marchand).
  for (const c of ar.commandes) {
    if (c.preneur || c.royaume === marche.royaume || (marche.stock[c.objet] ?? 0) <= 0) continue;
    const prix = prixVente(eco, marche, c.objet);
    if (prix * (1 + REGLAGES.economie.margeMarchand) > c.prixUnite) continue;
    const budget = { bourse: Math.floor(h.eco.bourse * 0.5) }; h.eco.bourse -= budget.bourse;
    const n = acheterA(eco, marche, h.eco.sac, budget, c.objet, c.n);
    h.eco.bourse += budget.bourse;
    if (n > 0) { c.preneur = h.p.id; h.eco.prixPaye[c.objet] = prix; }
  }
  for (const c of ar.commandes) if (c.preneur === h.p.id) garde.add(c.objet);
  return garde;
}

export function commencerTournees(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  for (const r of ['plaines', 'port', 'montagnes']) {
    const v = vivants(habitants).filter((h) => h.p.royaume === r);
    const col = v.find((h) => h.p.role === 'intendant' && h.p.grade === 'intendant') ?? v.find((h) => h.p.role === 'intendant');
    if (!col) continue;
    // Quand le trésor déborde · Alors le roi ne lève pas l'impôt cette semaine (l'or reste chez les gens).
    if (eco.tresors[r] >= REGLAGES.economie.tresorSansImpot) { noter(soc, horloge, `pas d'impôt cette semaine (${r}) : le trésor déborde (${eco.tresors[r]} œufs d'or)`); continue; }
    // Les maisons où vivent des gens du royaume (et la taverne, pour les journaliers ; et la maison du joueur).
    const refs = new Set(v.map((h) => h.p.maison));
    const joueur = soc.maisons.find((m) => m.proprietaire === 'joueur' && m.royaume === r);
    if (joueur) refs.add(joueur.id);
    const etapes = [...refs].map((ref) => { const b = soc.placeur.t.batiments.find((x) => x.ref === ref); return b ? { maison: ref, nom: b.nom, point: soc.placeur.praticable(b.porte, 2) } : null; }).filter((x): x is Tournee['etapes'][number] => !!x);
    // Dans l'ordre du chemin : toujours la plus proche.
    const ordre: Tournee['etapes'] = [];
    let p: Pt = [col.x, col.y];
    while (etapes.length) { etapes.sort((a, b) => Math.hypot(a.point[0] - p[0], a.point[1] - p[1]) - Math.hypot(b.point[0] - p[0], b.point[1] - p[1])); const e = etapes.shift()!; ordre.push(e); p = e.point; }
    const escorte = v.filter((h) => h.p.role === 'garde' && (h.p.grade === 'garde' || h.p.grade === 'recrue')).sort((a, b) => Math.hypot(a.x - col.x, a.y - col.y) - Math.hypot(b.x - col.x, b.y - col.y))[0];
    const t: Tournee = { royaume: r, collecteur: col.p.id, escorte: escorte?.p.id ?? null, etapes: ordre, i: 0, leve: 0, maisons: 0, taux: tauxImpot(habitants, r), depuis: horloge.t };
    soc.tournees.push(t);
    noter(soc, horloge, `${nom(col)} commence la tournée de l'impôt (${r}, ${ordre.length} maisons, ${Math.round(t.taux * 100)} %)${escorte ? `, escorté${col.p.genre === 'F' ? 'e' : ''} par ${nom(escorte)}` : ''}`);
  }
}

export function avancerTournees(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  const heure = lireHeure(horloge).heure;
  for (const t of [...soc.tournees]) {
    const col = habitants.find((h) => h.p.id === t.collecteur), esc = habitants.find((h) => h.p.id === t.escorte);
    const fin = !col || col.eco.mort || t.i >= t.etapes.length || heure >= 20;
    if (fin) {
      if (col) col.vie.mission = null;
      if (esc) esc.vie.mission = null;
      soc.tournees.splice(soc.tournees.indexOf(t), 1);
      // Les maisons où l'intendant n'est pas passé paient à l'intendance (provisoire : personne n'y échappe).
      for (const e of t.etapes.slice(t.i)) for (const h of vivants(habitants).filter((x) => x.p.maison === e.maison && x.p.royaume === t.royaume)) {
        const k = impotSur(h.eco.bourse, t.taux); h.eco.bourse -= k; eco.tresors[t.royaume] += k; t.leve += k;
      }
      // Les boutiques du royaume paient aussi, sur ce qu'elles ont en caisse au-delà de leur réserve (décidé : on donne ce qu'on a).
      for (const b of eco.boutiques.filter((x) => x.royaume === t.royaume)) {
        const k = Math.floor(Math.max(0, b.caisse - REGLAGES.economie.reserveBoutique) * t.taux); b.caisse -= k; eco.tresors[t.royaume] += k; t.leve += k;
      }
      noter(soc, horloge, `fin de la tournée de l'impôt (${t.royaume}) : ${t.leve} œufs d'or levés dans ${t.maisons} maisons et les boutiques`);
      continue;
    }
    const e = t.etapes[t.i];
    col!.vie.mission = { activite: `lève l'impôt (${e.nom})`, bulle: '📜', vers: [e.point], tournee: false, heures: [9, 20], raison: `Quand c'est la fin de la semaine · Si ${col!.p.genre === 'F' ? 'elle' : 'il'} est intendant · Alors ${col!.p.genre === 'F' ? 'elle' : 'il'} lève l'impôt, maison par maison` };
    if (esc && !esc.eco.mort && (!esc.vie.mission || Math.hypot(esc.vie.mission.vers[0][0] - col!.x, esc.vie.mission.vers[0][1] - col!.y) > 1.5))
      esc.vie.mission = { activite: `escorte l'intendant (${col!.p.prenom})`, bulle: '🛡', vers: [[col!.x, col!.y]], tournee: false, heures: [9, 20], raison: `Quand l'intendant fait sa tournée · Alors un garde l'escorte` };
    const arrive = Math.hypot(col!.x - e.point[0], col!.y - e.point[1]) < 0.9 || (!col!.chemin.length && !col!.aCalculer && horloge.t - t.depuis > REGLAGES.dureeJournee / 24 * 1.5);
    if (!arrive) continue;
    // On donne ce qu'on a (décidé) : chacun de la maison, selon le taux de la semaine.
    for (const h of vivants(habitants).filter((x) => x.p.maison === e.maison && x.p.royaume === t.royaume)) {
      const k = impotSur(h.eco.bourse, t.taux); h.eco.bourse -= k; eco.tresors[t.royaume] += k; t.leve += k;
    }
    if (soc.joueur && soc.maisons.find((m) => m.id === e.maison)?.proprietaire === 'joueur') {
      const k = impotSur(soc.joueur.bourse, t.taux); soc.joueur.bourse -= k; eco.tresors[t.royaume] += k; t.leve += k;
      soc.evenementsJoueur.push(`L'intendant est passé chez toi : tu as payé ${k} œufs d'or d'impôt (${Math.round(t.taux * 100)} %).`);
    }
    t.maisons++; t.i++; t.depuis = horloge.t;
  }
}

export function reserveDeLaGarde(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  const G = REGLAGES.garde;
  for (const r of ['plaines', 'port', 'montagnes']) {
    const reserve = soc.places.filter((p) => p.reserve && p.royaume === r);
    const cap = vivants(habitants).find((h) => h.p.role === 'garde' && h.p.grade === 'capitaine' && h.p.royaume === r);
    if (eco.tresors[r] >= G.tresorPourRecruter && reserve.length < G.reserveMax) {
      const caserne = soc.places.find((p) => p.role === 'garde' && p.royaume === r && p.logement)?.logement ?? null;
      soc.places.push({ id: soc.places.length + 5000, royaume: r, role: 'garde', grade: 'recrue', travail: 'caserne', logement: caserne, camp: null, titulaire: null, libreDepuis: lireHeure(horloge).jour, reserve: true });
      noter(soc, horloge, `${cap ? `le capitaine ${cap.p.prenom}` : 'le royaume'} (${r}) recrute un garde de réserve (le trésor le permet)`);
    } else if (eco.tresors[r] < G.tresorPourRenvoyer && reserve.length) {
      const p = reserve[reserve.length - 1];
      const h = habitants.find((x) => x.p.id === p.titulaire);
      soc.places.splice(soc.places.indexOf(p), 1);
      if (h && !h.eco.mort) quitter(soc, habitants, eco, horloge, h, p, `${nom(h)}, garde de réserve, est renvoyé${h.p.genre === 'F' ? 'e' : ''} (${r} : le trésor est bas)`);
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
    p.titulaire = null; p.libreDepuis = lireHeure(horloge).jour;
    quitter(soc, habitants, eco, horloge, h, p, `${nom(h)} quitte ${h.p.role === 'garde' ? 'la garde' : "l'intendance"} (${h.p.royaume}) : le trésor ne ${il(h) === 'elle' ? "l'" : 'le '}paie plus depuis ${h.eco.impaye} jours`);
    h.eco.impaye = 0;
  }
}

/** Quitter une place du roi : on redevient journalier (et l'on quitte le logement de fonction). */
function quitter(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge, h: Habitant, p: Place, texte: string): void {
  const r = h.p.royaume;
  h.p.role = 'journalier'; h.p.grade = null; h.p.travail = null;
  if (p.logement && h.p.maison === p.logement) emmenager(soc, habitants, h, TAVERNES[r]); else placer(h, soc.placeur, 0);
  rattacher(eco, h); h.vie.sansPlaceDepuis = lireHeure(horloge).jour;
  noter(soc, horloge, texte);
}
