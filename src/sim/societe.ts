// La société (v0.6) : les âges, la mort et l'héritage, les maisons, les places et la chaise musicale, la louée,
// les couples et les naissances, les lits de la taverne, les migrations, les naufragés (S9, S12, S13).
// Chaque décision s'écrit « Quand · Si · Alors · Sinon » et se lit dans le journal (mode triche).
import { PNJ, type Pnj } from './donnees';
import { acheterA, prixVente, rattacher, vendreA, tauxImpot, type Boutique, type Economie } from './economie';
import { hash, type Pt } from './geo';
import { nouvelHabitant, placer, type Habitant, type Placeur } from './habitants';
import { ajouter, compter, OBJETS, place, type IdObjet } from './objets';
import { REGLAGES } from './reglages';
import { a as aLeTrait, ajouterTrait, nomTrait, traitsDeNaissance } from './traits';
import { acte, avisDe, connaitre, nouvellesRelations, oublier, palier, passerUneHeure, type Personne, type Relations } from './relations';
import { lireHeure, type Horloge } from './temps';
import { nouvelleLoi, type Loi } from './loi';
import type { Embuscade } from './bandes';
import { avancerChantiers, besoinDe, budgetDe, noter as noterChantier, nouveauxChantiers, ouvrir, texteMatieres, veutAgrandir, type Chantier, type Chantiers } from './chantiers';
import { abandonner, echeances, ecrireCommandes, livrer, livraisonsPnj, nouvelleArdoise, prendreCommandePnj, type Ardoise } from './ardoise';
import pnjJson from '../../docs/refonte/contenu/pnj.json';

const V = REGLAGES.vie;

export interface Maison {
  id: string; nom: string; royaume: string; stade: number;
  /** L'id de son propriétaire ; null : au royaume (à vendre, ou logement de fonction). */
  proprietaire: string | null;
  /** Un logement de fonction (caserne, château…) : au rôle, pas à la personne (décidé). */
  fonction: boolean;
  /** Depuis quand elle est à vendre (jour) : une maison que personne n'achète voit son prix baisser (provisoire). */
  aVendreDepuis: number;
}
/** Une place : un rôle, un grade, un lieu de travail, un logement de fonction ; et qui l'occupe. */
export interface Place {
  id: number; royaume: string; role: string; grade: string | null; travail: string | null;
  logement: string | null; camp: string | null;
  titulaire: string | null;
  /** Depuis quand elle est libre (jour) : une place que personne ne prend voit son prix baisser. */
  libreDepuis: number;
  /** Une place de la réserve de la garde (v0.8 : recrutée quand le trésor le permet, renvoyée d'abord). */
  reserve?: boolean;
  /** Son dernier titulaire (V1 : pour la succession, le conjoint du roi mort). */
  ancien?: string;
}
export interface Annonce {
  sorte: 'place' | 'maison'; royaume: string; prix: number;
  place?: Place; maison?: Maison;
  /** Ce qu'il faut pour la prendre (si personne ne peut : elle reste affichée). */
  condition?: string;
  /** Ce qu'il faut avoir (décidé : une arme pour la garde). */
  exige?: string;
  texte: string;
}
export interface Tournee { royaume: string; collecteur: string; escorte: string | null; etapes: { maison: string; nom: string; point: Pt }[]; i: number; leve: number; maisons: number; taux: number; depuis: number }
export interface Interaction { n: number; a: string; b: string; sorte: 'boivent' | 'disputent'; jusqua: number; ou: Pt }
export interface Societe {
  maisons: Maison[];
  places: Place[];
  /** L'ardoise des commandes (une par royaume, toutes ensemble). */
  ardoise: Ardoise;
  /** Les chantiers (v0.8). */
  chantiers: Chantiers;
  /** La loi (v0.9) : les témoins qui courent prévenir un garde, le journal des crimes. */
  loi: Loi;
  /** Les embuscades en cours (v0.9). */
  embuscades: Embuscade[];
  /** Les tournées de l'impôt en cours (v0.8). */
  tournees: Tournee[];
  /** Le joueur, pour la tournée de l'impôt (sa maison, sa bourse) ; branché par le monde. */
  joueur?: { bourse: number; x: number; y: number };
  /** Ce qui arrive au joueur du fait de la société (le monde le lui dit). */
  evenementsJoueur: string[];
  /** Le graphe des relations (v0.7) : qui pense quoi de qui (le joueur aussi, sous l'id « joueur »). */
  relations: Relations;
  /** Ce qui se passe entre les gens et qui se voit (v0.7) : deux amis qui boivent ensemble, deux ennemis qui se disputent. */
  interactions: Interaction[];
  placeur: Placeur;
  /** Là où les barques des naufragés s'échouent. */
  plage: Pt;
  heureVue: number;
  dernierNaufrage: number;
  prochaineInteraction: number;
  hasard: () => number;
  journal: string[];
  stats: { naissances: number; vieillesse: number; faim: number; couples: number; migrations: number; naufrages: number; places: number; maisons: number; parTerre: number; violence: number; bandits: number; retours: number };
}

/** Les échelles de grades (décidé : la chaise musicale, dans la garde, la noblesse, l'intendance et les bandes). */
const ECHELLES: Record<string, string[]> = {
  garde: ['capitaine', 'sergent', 'garde', 'recrue'],
  noblesse: ['roi', 'héritier', 'chevalier'],
  intendant: ['intendant', 'clerc'],
  bandit: ['chef', 'lieutenant', 'bandit'],
};
export const TAVERNES: Record<string, string> = { plaines: 'taverne_plaines', port: 'taverne_port', montagnes: 'taverne_montagnes', hors: 'auberge_relais' };
export const NOMS_ROLES: Record<string, string> = {
  fermier: 'un champ (fermier)', 'bûcheron': 'une coupe (bûcheron)', carrier: 'la carrière (carrier)', mineur: 'une fosse (mineur)',
  berger: 'un troupeau (berger)', 'pêcheur': 'un bateau (pêcheur)', meunier: 'un moulin (meunier)', herboriste: "l'herboristerie",
  tisserand: 'le tissage', tavernier: 'la taverne', outilleur: "l'atelier de l'outilleur", armurier: 'la forge', constructeur: 'le chantier (constructeur)',
  marchand: 'un étal (marchand)', garde: 'la garde (recrue)', intendant: "l'intendance (clerc)", noblesse: 'la noblesse (chevalier)',
};
/** Les noms de famille des naufragés (ils arrivent sans rien, pas même un nom d'ici). */
const NOMS_NAUFRAGES = ['Lépave', 'Radeau', 'Bourrasque', 'Varech', 'Dérive', 'Brisant', 'Sablon', 'Écume', 'Grève', 'Laisse'];

export function creerSociete(habitants: Habitant[], placeur: Placeur, plage: Pt, graine = 7): Societe {
  const donnees = (pnjJson as unknown as { maisons: { id: string; royaume: string; stade: number; proprietaire: string; fonction?: boolean }[] }).maisons;
  const maisons: Maison[] = donnees.map((m) => ({
    id: m.id, royaume: m.royaume, stade: m.stade, fonction: !!m.fonction, aVendreDepuis: 0,
    proprietaire: m.proprietaire === 'royaume' ? null : m.proprietaire,
    nom: m.id.startsWith('maison_libre') ? `la maison libre (${m.royaume})` : placeur.t.batiments.find((b) => b.ref === m.id)?.nom ?? m.id,
  }));
  const places: Place[] = [];
  for (const h of habitants) {
    const p = h.p;
    if (p.role === 'journalier') continue;
    const m = maisons.find((x) => x.id === p.maison);
    places.push({ id: places.length, royaume: p.royaume, role: p.role, grade: p.grade, travail: p.travail, logement: m?.fonction ? m.id : null, camp: p.role === 'bandit' ? p.maison : null, titulaire: p.id, libreDepuis: 0 });
  }
  let graineCourante = graine;
  const hasard = () => { graineCourante = (graineCourante + 0x6d2b79f5) | 0; let t = graineCourante; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  return {
    maisons, places, ardoise: nouvelleArdoise(), relations: premieresRelations(habitants), interactions: [], chantiers: nouveauxChantiers(), loi: nouvelleLoi(), embuscades: [], tournees: [], evenementsJoueur: [], placeur, plage, heureVue: -1, dernierNaufrage: -999, prochaineInteraction: 1, hasard, journal: [],
    stats: { naissances: 0, vieillesse: 0, faim: 0, couples: 0, migrations: 0, naufrages: 0, places: 0, maisons: 0, parTerre: 0, violence: 0, bandits: 0, retours: 0 },
  };
}

// ─── Les relations (v0.7) ───
/** Ce qu'il faut pour juger quelqu'un : ses traits, sa famille, son rôle. */
export const personne = (h: Habitant): Personne => ({ id: h.p.id, traits: h.vie.traits, famille: [...(h.p.parents ?? []), ...(h.p.conjoint ? [h.p.conjoint] : [])], role: h.p.role });

/** Au départ, on connaît ceux avec qui l'on vit, travaille ou passe ses soirées, et sa famille. */
function premieresRelations(habitants: Habitant[]): Relations {
  const r = nouvellesRelations();
  const groupes = new Map<string, Habitant[]>();
  const mettre = (k: string, h: Habitant) => { const g = groupes.get(k) ?? []; g.push(h); groupes.set(k, g); };
  for (const h of habitants) {
    mettre(`maison:${h.p.maison}`, h);
    if (h.travail) mettre(`travail:${h.travail.nom}:${h.p.royaume}`, h);
    mettre(`soir:${h.soiree.nom}`, h);
    if (h.p.equipe) mettre(`equipe:${h.p.equipe}`, h);
  }
  for (const g of groupes.values()) {
    if (g.length > 40) continue;
    for (const x of g) for (const y of g) if (x !== y) connaitre(r, personne(x), personne(y), REGLAGES.relations.collegues);
  }
  return r;
}

/** Une heure passée : ceux qui sont ensemble (au même endroit) apprennent à se connaître (décidé : lentement). */
function heureEnsemble(soc: Societe, habitants: Habitant[], horloge: Horloge, h24: number, joueur?: Personne & { x: number; y: number }): void {
  const d = REGLAGES.relations.distance, cases = new Map<string, (Personne & { x: number; y: number })[]>();
  const gens: (Personne & { x: number; y: number })[] = vivants(habitants).map((h) => ({ ...personne(h), x: h.x, y: h.y }));
  if (joueur) gens.push(joueur);
  for (const g of gens) { const k = `${Math.floor(g.x / d)},${Math.floor(g.y / d)}`; const c = cases.get(k) ?? []; c.push(g); cases.set(k, c); }
  for (const g of gens) {
    const cx = Math.floor(g.x / d), cy = Math.floor(g.y / d);
    for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (const o of cases.get(`${cx + i},${cy + j}`) ?? []) {
      if (o.id <= g.id || Math.hypot(o.x - g.x, o.y - g.y) > d) continue;
      passerUneHeure(soc.relations, g, o);
      // Le soir, ça se voit : deux amis boivent ensemble, deux ennemis se disputent (et ça n'arrange rien).
      if (h24 >= 18 && h24 < 23 && g.id !== 'joueur' && o.id !== 'joueur' && soc.hasard() < REGLAGES.relations.chanceDeSeVoir) {
        const P = REGLAGES.relations.paliers, ab = avisDe(soc.relations, g.id, o.id), ba = avisDe(soc.relations, o.id, g.id);
        const sorte = ab >= P.ami && ba >= P.ami ? 'boivent' : ab <= P.hostile || ba <= P.hostile ? 'disputent' : null;
        if (sorte) {
          soc.interactions.push({ n: soc.prochaineInteraction++, a: g.id, b: o.id, sorte, jusqua: horloge.t + REGLAGES.dureeJournee / 24, ou: [(g.x + o.x) / 2, (g.y + o.y) / 2] });
          if (sorte === 'disputent') { acte(soc.relations, g, o, -REGLAGES.relations.dispute, 'une dispute'); acte(soc.relations, o, g, -REGLAGES.relations.dispute, 'une dispute'); }
        }
      }
    }
  }
}

/** Celui qui choisit pour une place : le tavernier (les métiers, décidé : il affiche les places du peuple), le capitaine, l'intendant, le roi, le chef. */
function quiChoisit(habitants: Habitant[], pl: Place): Habitant | undefined {
  const v = vivants(habitants).filter((h) => h.p.royaume === pl.royaume);
  if (pl.role === 'garde') return v.find((h) => h.p.role === 'garde' && h.p.grade === 'capitaine');
  if (pl.role === 'intendant') return v.find((h) => h.p.role === 'intendant' && h.p.grade === 'intendant');
  if (pl.role === 'noblesse') return v.find((h) => h.p.role === 'noblesse' && h.p.grade === 'roi');
  if (pl.role === 'bandit') return vivants(habitants).find((h) => h.p.role === 'bandit' && h.p.grade === 'chef' && h.p.maison === pl.camp);
  return v.find((h) => h.p.role === 'tavernier' && h.p.travail === TAVERNES[pl.royaume]);
}

/** Ce que les traits valent pour une place (décidé : habile compte beaucoup ; élevé chez des… un peu). */
function valeurPourPlace(h: Habitant, role: string): { valeur: number; raisons: string[] } {
  const t = h.vie.traits, raisons: string[] = [];
  let valeur = 0;
  const poids: [string, number][] = [[`habile:${role}`, 3], [`élevé:${role}`, 1.5], ['travailleur', 0.5], ['paresseux', -0.5], ['ambitieux', 0.5]];
  if (role === 'garde') poids.push(['courageux', 1], ['peureux', -1], ['fort', 0.5], ['frêle', -0.5]);
  if (role === 'intendant') poids.push(['honnête', 1], ['sans scrupules', -1], ['économe', 0.5]);
  if (role === 'noblesse') poids.push(['courageux', 0.5], ['honnête', 0.5]);
  for (const [tr, p] of poids) if (aLeTrait(t, tr)) { valeur += p; if (p > 0) raisons.push(nomTrait(tr, h.p.genre)); }
  return { valeur, raisons };
}

/** Le choix entre candidats (décidé) : ce qu'ils savent faire et ce que pense d'eux celui qui choisit, avec un peu de hasard quand ils se valent. */
export function choisir(soc: Societe, habitants: Habitant[], pl: Place, candidats: Habitant[]): { h: Habitant; raison: string } | null {
  if (!candidats.length) return null;
  const chef = quiChoisit(habitants, pl);
  let best: { h: Habitant; score: number; raisons: string[]; avis: number } | null = null;
  for (const c of candidats) {
    const { valeur, raisons } = valeurPourPlace(c, pl.role);
    const avis = chef ? avisDe(soc.relations, chef.p.id, c.p.id) : 0;
    const score = valeur + avis / REGLAGES.relations.paliers.ami + soc.hasard() * 0.6;
    if (!best || score > best.score) best = { h: c, score, raisons, avis };
  }
  const b = best!, qui = chef ? `${chef.p.role === 'tavernier' ? 'le tavernier' : chef.p.grade === 'capitaine' ? 'le capitaine' : chef.p.grade === 'roi' ? 'le roi' : chef.p.grade === 'chef' ? 'le chef' : "l'intendant"} (${chef.p.prenom})` : '';
  const avisTexte = chef ? (b.avis >= REGLAGES.relations.paliers.ami ? `${qui} l'apprécie` : b.avis <= REGLAGES.relations.paliers.mefiant ? `${qui} se méfie de ${b.h.p.genre === 'F' ? 'elle' : 'lui'}, mais personne de mieux` : '') : '';
  const morceaux = [b.raisons.length ? `${il(b.h)} est ${b.raisons.join(', ')}` : '', avisTexte].filter(Boolean);
  return { h: b.h, raison: morceaux.length ? morceaux.join(' et ') : candidats.length > 1 ? 'les candidats se valaient : le hasard a tranché' : 'le seul candidat' };
}

// ─── Les chantiers (v0.8) ───
/** Le propriétaire qui a de l'épargne agrandit sa maison (décidé : épargner, améliorer sa maison ; bois → pierre → fer). */
function proprietairesQuiAgrandissent(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  for (const m of soc.maisons) {
    if (m.fonction || !m.proprietaire || m.stade >= 3 || soc.chantiers.liste.some((c) => c.maison === m.id)) continue;
    const h = habitants.find((x) => x.p.id === m.proprietaire && !x.eco.mort);
    if (!h) continue;
    const budget = budgetDe(eco, m.royaume, besoinDe('agrandir', m.stade));
    if (!veutAgrandir(h, budget)) continue;
    h.eco.bourse -= budget;
    const b = soc.placeur.t.batiments.find((x) => x.ref === m.id);
    ouvrir(soc.chantiers, eco, horloge, { royaume: m.royaume, sorte: 'agrandir', nom: `agrandir ${m.nom}`, maison: m.id, payeur: h.p.id, point: b ? b.porte : soc.plage, stade: m.stade }, budget);
    noter(soc, horloge, `${nom(h)} fait agrandir ${m.nom} (stade ${m.stade} → ${m.stade + 1}) : ${budget} œufs (Quand ${il(h)} a de l'épargne · Si sa maison peut grandir · Alors ${il(h)} fait venir le constructeur)`);
  }
}

/** Le roi construit quand le trésor déborde (décidé : selon ce qui manque ; construire crée des places). */
function leRoiConstruit(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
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
function finirChantier(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge, c: Chantier): void {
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
  void texteMatieres;
}

// ─── Les marchands et l'ardoise (v0.8, décidé : ils remplissent les commandes, ils relient les ardoises) ───
/** À une place de marché : livrer les commandes de ce royaume qu'on peut remplir ; prendre celles d'ailleurs qui rapportent, en achetant ici. */
/** Brancher la société sur l'économie (les marchands et l'ardoise). */
export function brancher(soc: Societe, eco: Economie): void { eco.surCommerce = (h, b) => marchandEtCommandes(soc, eco, h, b); eco.tourneeImpot = REGLAGES.v08.tournee; }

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

/** Une épée pour la recrue, achetée par le trésor là où il y en a (la forge du port, un marché). Rend si c'est possible (et le fait si `acheter`). */
function armeDuTresor(eco: Economie, royaume: string, acheter: boolean, h?: Habitant): boolean {
  const b = eco.boutiques.filter((x) => (x.stock.arme ?? 0) > 0).sort((x, y) => (x.royaume === royaume ? 0 : 1) - (y.royaume === royaume ? 0 : 1))[0];
  if (!b) return false;
  const prix = prixVente(eco, b, 'arme');
  if (eco.tresors[royaume] < prix * 2) return false;
  if (acheter && h) { eco.tresors[royaume] -= prix; b.caisse += prix; b.stock.arme! -= 1; ajouter(h.eco.sac, 'arme', 1); }
  return true;
}

// ─── L'intendant (v0.8, décidé : il va récolter l'impôt chez les gens, en fin de semaine, avec une escorte ; on donne ce qu'on a) ───
function commencerTournees(soc: Societe, habitants: Habitant[], horloge: Horloge): void {
  for (const r of ['plaines', 'port', 'montagnes']) {
    const v = vivants(habitants).filter((h) => h.p.royaume === r);
    const col = v.find((h) => h.p.role === 'intendant' && h.p.grade === 'intendant') ?? v.find((h) => h.p.role === 'intendant');
    if (!col) continue;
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

function avancerTournees(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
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
        const k = Math.floor(h.eco.bourse * t.taux); h.eco.bourse -= k; eco.tresors[t.royaume] += k; t.leve += k;
      }
      noter(soc, horloge, `fin de la tournée de l'impôt (${t.royaume}) : ${t.leve} œufs levés dans ${t.maisons} maisons`);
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
      const k = Math.floor(h.eco.bourse * t.taux); h.eco.bourse -= k; eco.tresors[t.royaume] += k; t.leve += k;
    }
    if (soc.joueur && soc.maisons.find((m) => m.id === e.maison)?.proprietaire === 'joueur') {
      const k = Math.floor(soc.joueur.bourse * t.taux); soc.joueur.bourse -= k; eco.tresors[t.royaume] += k; t.leve += k;
      soc.evenementsJoueur.push(`L'intendant est passé chez toi : tu as payé ${k} œufs d'impôt (${Math.round(t.taux * 100)} %).`);
    }
    t.maisons++; t.i++; t.depuis = horloge.t;
  }
}

// ─── Le capitaine (v0.8, décidé : une garde permanente, plus une réserve recrutée quand le trésor le permet et renvoyée d'abord) ───
function reserveDeLaGarde(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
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
      if (h && !h.eco.mort) {
        h.p.role = 'journalier'; h.p.grade = null; h.p.travail = null;
        if (p.logement && h.p.maison === p.logement) emmenager(soc, habitants, h, TAVERNES[r]); else placer(h, soc.placeur, 0);
        rattacher(eco, h); h.vie.sansPlaceDepuis = lireHeure(horloge).jour;
        noter(soc, horloge, `${nom(h)}, garde de réserve, est renvoyé${h.p.genre === 'F' ? 'e' : ''} (${r} : le trésor est bas)`);
      }
    }
  }
}

// ─── Petits outils ───
const jourDe = (horloge: Horloge) => horloge.t / REGLAGES.dureeJournee;
export const ageDe = (h: Habitant, horloge: Horloge): number => (jourDe(horloge) - h.vie.naissance) / V.anneeEnJours;
const vivants = (habitants: Habitant[]) => habitants.filter((h) => !h.eco.mort);
const nom = (h: Habitant) => `${h.p.prenom} ${h.p.nom}`;
const il = (h: Habitant) => (h.p.genre === 'F' ? 'elle' : 'il');
export const maisonA = (soc: Societe, id: string): Maison | undefined => soc.maisons.find((m) => m.proprietaire === id && !m.fonction);
const occupantsDe = (habitants: Habitant[], maison: string) => habitants.filter((h) => !h.eco.mort && h.p.maison === maison);
const estTaverne = (ref: string) => Object.values(TAVERNES).includes(ref);
function noter(soc: Societe, horloge: Horloge, texte: string): void {
  soc.journal.push(`jour ${lireHeure(horloge).jour} : ${texte}`);
  if (soc.journal.length > 400) soc.journal.splice(0, soc.journal.length - 400);
}
/** Emménager quelque part : on y prend un lit (le suivant), et l'on recalcule sa journée. */
function emmenager(soc: Societe, habitants: Habitant[], h: Habitant, maison: string): void {
  h.p.maison = maison;
  const rang = occupantsDe(habitants, maison).filter((o) => o !== h).length;
  placer(h, soc.placeur, rang);
}

// ─── Les annonces (S9) : ce que la taverne affiche ───
/** Les places libres et les maisons à vendre, telles que l'ardoise de la taverne les affiche. */
export function annonces(soc: Societe, royaume?: string, jour = 0): Annonce[] {
  const r: Annonce[] = [];
  for (const pl of soc.places) {
    if (pl.titulaire || (royaume && pl.royaume !== royaume)) continue;
    const echelle = ECHELLES[pl.role];
    // Dans une échelle de grades, seule la place du bas s'annonce (décidé : la chaise musicale).
    if (echelle && pl.grade !== echelle[echelle.length - 1]) continue;
    if (pl.role === 'bandit') continue; // un camp n'est sur aucune ardoise (décidé)
    const condition = pl.role === 'noblesse' ? 'un haut fait, et que le roi vous apprécie' : undefined;
    // Le prix d'une place de métier baisse de moitié tous les… jours tant que personne ne la prend (provisoire).
    const prix = pl.role === 'noblesse' || pl.role === 'garde' || pl.role === 'intendant' ? 0 : Math.floor(V.prixPlace * 0.5 ** Math.floor(Math.max(0, jour - pl.libreDepuis) / V.baissePlace));
    r.push({ sorte: 'place', royaume: pl.royaume, prix, place: pl, condition, exige: pl.role === 'garde' ? 'une arme' : undefined, texte: NOMS_ROLES[pl.role] ?? pl.role });
  }
  for (const m of soc.maisons) {
    if (m.proprietaire || m.fonction || (royaume && m.royaume !== royaume)) continue;
    const prix = Math.max(V.prixMaisonMin, Math.floor((V.prixMaison[m.stade] ?? V.prixMaison[1]) * 0.5 ** Math.floor(Math.max(0, jour - m.aVendreDepuis) / V.baisseMaison)));
    r.push({ sorte: 'maison', royaume: m.royaume, prix, maison: m, texte: `${m.nom} (stade ${m.stade})` });
  }
  return r;
}

/** Prendre une place (PNJ ou joueur) : on en prend le rôle, le grade, le lieu de travail et, s'il y en a un, le logement. */
export function prendrePlace(soc: Societe, eco: Economie, habitants: Habitant[], h: Habitant, pl: Place): void {
  pl.titulaire = h.p.id;
  h.p.role = pl.role; h.p.grade = pl.grade; h.p.travail = pl.travail;
  if (pl.logement && !maisonA(soc, h.p.id) && !h.p.conjoint) emmenager(soc, habitants, h, pl.logement);
  else placer(h, soc.placeur, occupantsDe(habitants, h.p.maison).filter((o) => o !== h).length);
  rattacher(eco, h);
}

// ─── La vie, heure par heure ───
export function vieSociale(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge, joueur?: Personne & { x: number; y: number }): void {
  const { jour: jourCourant, heure: heureCourante } = lireHeure(horloge);
  livraisonsPnj(soc.ardoise, habitants, jourCourant);
  // La louée : ceux qui passent à la taverne entre 7 h et 8 h sont candidats (même s'ils arrivent du hameau à la dernière minute).
  if (heureCourante >= 7 && heureCourante < 8.3) for (const h of habitants) {
    if (h.eco.mort || h.p.role !== 'journalier' || h.vie.louee === jourCourant) continue;
    if (Math.hypot(h.x - h.taverne[0], h.y - h.taverne[1]) < 2) h.vie.louee = jourCourant;
  }
  avancerTournees(soc, habitants, eco, horloge);
  const heureAbs = Math.floor(horloge.t / (REGLAGES.dureeJournee / 24));
  if (heureAbs === soc.heureVue) return;
  soc.heureVue = heureAbs;
  const h24 = heureAbs % 24, jour = Math.floor(heureAbs / 24) + 1;

  // Quand on atteint 50 ans · Alors on meurt de vieillesse (décidé).
  for (const h of habitants) if (!h.eco.mort && ageDe(h, horloge) >= V.ageVieux) ajouterTrait(h.vie.traits, 'vieux');
  for (const h of habitants) if (!h.eco.mort && ageDe(h, horloge) >= V.ageMort) { h.eco.mort = true; h.eco.course = null; h.vie.cause = 'vieillesse'; }
  // Les morts (de vieillesse ou de faim) : l'héritage, la place qui se libère.
  for (const h of habitants) if (h.eco.mort && !h.vie.enterre) enterrer(soc, habitants, eco, horloge, h);
  // Une place dont le titulaire a changé de rôle (le marchand ruiné, par exemple) se libère.
  for (const pl of soc.places) if (pl.titulaire && pl.titulaire !== 'joueur') {
    const t = habitants.find((x) => x.p.id === pl.titulaire);
    if (!t || t.eco.mort || t.p.role !== pl.role) { pl.titulaire = null; pl.libreDepuis = jour; }
  }

  soc.interactions = soc.interactions.filter((x) => x.jusqua > horloge.t);
  heureEnsemble(soc, habitants, horloge, h24, joueur);
  if (h24 === 0) oublier(soc.relations);
  ecrireCommandes(soc.ardoise, eco, jour);
  if (h24 === 0) echeances(soc.ardoise, habitants, jour);
  avancerChantiers(soc.chantiers, eco, habitants, horloge, h24, (c) => finirChantier(soc, habitants, eco, horloge, c));
  if (h24 === 10 && REGLAGES.v08.chantiers) { proprietairesQuiAgrandissent(soc, habitants, eco, horloge); if (jour % 5 === 2) leRoiConstruit(soc, habitants, eco, horloge); }
  if (h24 === 9 && jour % 5 === 0 && REGLAGES.v08.tournee) commencerTournees(soc, habitants, horloge);
  if (h24 === 6 && jour % 5 === 1 && REGLAGES.v08.garde) reserveDeLaGarde(soc, habitants, eco, horloge);
  if (h24 === 6) { chaiseMusicale(soc, habitants, eco, horloge); naufrages(soc, habitants, eco, horloge, jour); }
  // Le capitaine recrute : les journaliers le savent (ils iront s'acheter une arme).
  eco.gardeRecrute = new Set(annonces(soc).filter((a) => a.sorte === 'place' && a.place?.role === 'garde').map((a) => a.royaume));
  if (h24 === 9) louee(soc, habitants, eco, horloge);
  if (h24 === 9) { maisonsAVendre(soc, habitants, eco, horloge); enfantsQuiPartent(soc, habitants, horloge); migrations(soc, habitants, horloge, jour); }
  if (h24 === 21) { couples(soc, habitants, horloge); naissances(soc, habitants, eco, horloge, jour); }
  if (h24 === 22) lits(soc, habitants, eco);
}

/** Quand quelqu'un meurt · Alors ses œufs, ses affaires et sa maison vont au conjoint, sinon aux enfants, sinon au roi (décidé) ; sa place se libère. */
function enterrer(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge, h: Habitant): void {
  h.vie.enterre = true;
  const cause = h.vie.cause ?? 'faim';
  if (cause === 'vieillesse') soc.stats.vieillesse++; else if (cause === 'faim') soc.stats.faim++; else soc.stats.violence++;
  const conjoint = habitants.find((o) => !o.eco.mort && o.p.id === h.p.conjoint);
  const enfants = habitants.filter((o) => !o.eco.mort && o.p.parents?.includes(h.p.id)).sort((a, b) => a.vie.naissance - b.vie.naissance);
  const heritiers = conjoint ? [conjoint] : enfants;
  // Les œufs (aucun ne se perd : sans héritier, ils vont au trésor du royaume ; un bandit, à sa bande).
  const bourse = h.eco.bourse; h.eco.bourse = 0;
  if (heritiers.length) {
    const part = Math.floor(bourse / heritiers.length);
    heritiers.forEach((o, i) => { o.eco.bourse += part + (i === 0 ? bourse - part * heritiers.length : 0); });
  } else if (h.p.role === 'bandit') {
    const bande = habitants.find((o) => !o.eco.mort && o.p.role === 'bandit' && o.p.maison === h.p.maison);
    if (bande) bande.eco.bourse += bourse; else eco.tresors.hors += bourse;
  } else eco.tresors[h.p.royaume] += bourse;
  // Les affaires : la nourriture va dans le sac de l'héritier ; le reste est vendu au marché pour lui (v0.8 : sinon les sacs se remplissent
  // d'héritages et l'on ne peut plus acheter à manger).
  if (heritiers[0]) {
    const her = heritiers[0], marche = eco.boutiques.find((b) => b.marche && b.royaume === her.p.royaume) ?? eco.boutiques.find((b) => b.marche);
    for (const c of h.eco.sac.cases) {
      if (!c) continue;
      if (OBJETS[c.id].sorte === 'nourriture') ajouter(her.eco.sac, c.id, Math.min(c.n, place(her.eco.sac, c.id)));
      else if (marche) vendreA(eco, marche, h.eco.sac, her.eco, c.id, c.n);
    }
  }
  // L'outil aussi (décidé : les outils sont à la personne), s'il vaut mieux que le sien.
  if (heritiers[0] && h.eco.outil.palier > heritiers[0].eco.outil.palier) heritiers[0].eco.outil = { ...h.eco.outil };
  h.eco.outil = { palier: 0, usure: 0 };
  // Les maisons.
  for (const m of soc.maisons.filter((x) => x.proprietaire === h.p.id)) {
    if (heritiers[0]) m.proprietaire = heritiers[0].p.id;
    else { m.proprietaire = null; m.aVendreDepuis = lireHeure(horloge).jour; noter(soc, horloge, `${m.nom} revient au royaume, qui la met en vente`); }
  }
  // La poule passe à l'héritier ; sinon, à qui prend la place (le nouveau roi), sinon au roi du royaume.
  if (eco.pouleChez === h.p.id) {
    const roi = habitants.find((o) => !o.eco.mort && o.p.role === 'noblesse' && o.p.grade === 'roi' && o.p.royaume === h.p.royaume && o !== h);
    const qui = heritiers[0] ?? habitants.find((o) => !o.eco.mort && o.p.role === 'noblesse' && o.p.grade === 'héritier' && o.p.royaume === h.p.royaume) ?? roi;
    if (qui) { eco.pouleChez = qui.p.id; noter(soc, horloge, `la poule passe à ${nom(qui)}`); }
    else { eco.pouleChez = `royaume:${h.p.royaume}`; noter(soc, horloge, `la poule reste au trésor (${h.p.royaume}) : personne pour la prendre`); }
  }
  if (conjoint) { conjoint.p.conjoint = undefined; ajouterTrait(conjoint.vie.traits, 'a perdu son conjoint'); }
  // Sa place se libère (le conjoint du roi n'est pas une place qu'on annonce : elle disparaît).
  const pl = soc.places.find((x) => x.titulaire === h.p.id);
  if (pl) { pl.ancien = h.p.id; pl.titulaire = null; pl.libreDepuis = lireHeure(horloge).jour; if (pl.role === 'noblesse' && pl.grade === 'conjoint') soc.places.splice(soc.places.indexOf(pl), 1); }
  noter(soc, horloge, `${nom(h)} est mort${h.p.genre === 'F' ? 'e' : ''} (${cause === 'vieillesse' ? 'de vieillesse' : cause === 'violence' ? 'de mort violente' : 'de faim'}, ${h.p.role}, ${Math.floor(ageDe(h, horloge))} ans)${heritiers.length ? ` ; ${heritiers.map(nom).join(', ')} hérite${heritiers.length > 1 ? 'nt' : ''}` : ''}`);
}

/** Quand une place à grade est vide · Alors, le lendemain à 6 h, celui du grade en dessous la prend ; c'est la place du bas qui s'annonce (décidé). */
function chaiseMusicale(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  for (let tour = 0; tour < 50; tour++) {
    let bouge = false;
    for (const pl of soc.places) {
      const echelle = ECHELLES[pl.role];
      if (pl.titulaire || !echelle || !pl.grade) continue;
      const i = echelle.indexOf(pl.grade);
      if (i < 0 || i === echelle.length - 1) continue;
      // Celui du grade juste en dessous, dans le même royaume (ou la même bande), que choisit le chef (traits et appréciation).
      const dessous = soc.places.filter((x) => x.titulaire && x.role === pl.role && x.royaume === pl.royaume && x.camp === pl.camp && x.grade === echelle[i + 1]);
      const candidats = dessous.map((x) => habitants.find((h) => h.p.id === x.titulaire)!).filter((h) => h && !h.eco.mort);
      const choix = choisir(soc, habitants, pl, candidats);
      if (!choix) continue;
      const h = choix.h;
      const ancienne = soc.places.find((x) => x.titulaire === h.p.id)!;
      ancienne.titulaire = null; ancienne.libreDepuis = lireHeure(horloge).jour;
      prendrePlace(soc, eco, habitants, h, pl);
      noter(soc, horloge, `${nom(h)} monte : ${pl.grade} (${pl.role}, ${pl.royaume}) : ${choix.raison}`);
      bouge = true;
    }
    if (!bouge) break;
  }
  // En attendant les hauts faits et l'adoubement (V1, provisoire) : l'enfant adulte d'un noble reprend une place de chevalier vacante.
  for (const pl of soc.places.filter((x) => x.role === 'noblesse' && x.grade === 'chevalier' && !x.titulaire)) {
    const nobles = new Set(habitants.filter((o) => o.p.role === 'noblesse' && o.p.royaume === pl.royaume).map((o) => o.p.id));
    const h = vivants(habitants).filter((o) => o.p.role !== 'noblesse' && o.p.royaume === pl.royaume && ageDe(o, horloge) >= V.ageAdulte && o.p.parents?.some((x) => nobles.has(x)))
      .sort((a, b) => a.vie.naissance - b.vie.naissance)[0];
    if (!h) continue;
    const ancienne = soc.places.find((x) => x.titulaire === h.p.id);
    if (ancienne) { ancienne.titulaire = null; ancienne.libreDepuis = lireHeure(horloge).jour; }
    abandonner(soc.ardoise, h);
    prendrePlace(soc, eco, habitants, h, pl);
    noter(soc, horloge, `${nom(h)}, enfant de la noblesse, devient chevalier (${pl.royaume}) (provisoire, en attendant les hauts faits)`);
  }
}

/** La louée (7 h-8 h, décidé) : les journaliers venus à la taverne prennent les places annoncées. */
function louee(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  for (const [royaume, ref] of Object.entries(TAVERNES)) {
    const tav = soc.placeur.taverne(royaume);
    if (!tav) continue;
    // Les journaliers présents (à la taverne, ou en chemin pour la louée).
    const jour = lireHeure(horloge).jour;
    const presents = vivants(habitants).filter((h) => h.p.role === 'journalier' && h.p.royaume === royaume
      && (h.vie.louee === jour || Math.hypot(h.x - tav.x, h.y - tav.y) < 4));
    presents.sort((a, b) => a.vie.sansPlaceDepuis - b.vie.sansPlaceDepuis || a.vie.naissance - b.vie.naissance);
    for (const a of annonces(soc, royaume, lireHeure(horloge).jour).filter((x) => x.sorte === 'place' && !x.condition)) {
      // Le choix entre candidats (décidé) : traits et appréciation de celui qui choisit, un peu de hasard quand ils se valent.
      const choix = choisir(soc, habitants, a.place!, presents.filter((c) => c.eco.bourse >= a.prix + (a.place!.role === 'marchand' ? V.capitalMarchand : 0) && (a.place!.role !== 'garde' || (ageDe(c, horloge) >= V.ageGarde && (!REGLAGES.v08.garde || compter(c.eco.sac, 'arme') > 0 || armeDuTresor(eco, royaume, false))))));
      if (!choix) continue;
      const h = choix.h;
      // Le capitaine équipe sa recrue (provisoire) : le trésor lui achète une épée.
      if (REGLAGES.v08.garde && a.place!.role === 'garde' && compter(h.eco.sac, 'arme') === 0) armeDuTresor(eco, royaume, true, h);
      presents.splice(presents.indexOf(h), 1);
      h.eco.bourse -= a.prix; eco.tresors[royaume] += a.prix;
      prendrePlace(soc, eco, habitants, h, a.place!);
      soc.stats.places++;
      abandonner(soc.ardoise, h);
      noter(soc, horloge, `à la louée (${ref}), ${nom(h)} a eu ${a.texte}${a.prix ? ` pour ${a.prix} œufs` : ''} : ${choix.raison}`);
    }
    // Les autres prennent une commande qu'ils savent remplir à la main (décidé : n'importe qui peut prendre une commande).
    for (const h of presents) {
      if (h.vie.commande) continue;
      const c = prendreCommandePnj(soc.ardoise, soc.placeur.t, h);
      if (!c) break;
      noter(soc, horloge, `à la louée (${ref}), ${nom(h)} prend la commande de ${c.boutique.nom} (${c.n} ${c.objet}, ${c.prixUnite} œufs pièce)`);
    }
  }
}

/** Quand une maison est à vendre · Si quelqu'un du royaume n'a pas de maison à soi et en a les moyens · Alors il l'achète (au trésor). */
function maisonsAVendre(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  for (const a of annonces(soc, undefined, lireHeure(horloge).jour).filter((x) => x.sorte === 'maison')) {
    // L'économe se contente d'une petite réserve, le dépensier en veut une grosse (v0.7).
    const reserve = (h: Habitant) => REGLAGES.economie.paie * 5 * (aLeTrait(h.vie.traits, 'économe') ? 0.5 : aLeTrait(h.vie.traits, 'dépensier') ? 2 : 1);
    const acheteurs = vivants(habitants).filter((h) => h.p.royaume === a.royaume && h.p.role !== 'bandit' && !h.p.conjoint && !maisonA(soc, h.p.id)
      && ageDe(h, horloge) >= V.ageCouple && h.eco.bourse >= a.prix + reserve(h));
    acheteurs.sort((x, y) => y.eco.bourse - x.eco.bourse);
    const h = acheteurs[0];
    if (!h) continue;
    h.eco.bourse -= a.prix; eco.tresors[a.royaume] += a.prix;
    a.maison!.proprietaire = h.p.id;
    emmenager(soc, habitants, h, a.maison!.id);
    soc.stats.maisons++;
    noter(soc, horloge, `${nom(h)} achète ${a.maison!.nom} pour ${a.prix} œufs (Quand une maison est à vendre · Si ${il(h)} n'a pas de maison à soi et en a les moyens · Alors ${il(h)} l'achète)`);
  }
}

/** Quand un enfant devient adulte · Si ses parents ont une maison vide · Alors elle est à lui (décidé : « gardée pour un enfant devenu adulte »). */
function enfantsQuiPartent(soc: Societe, habitants: Habitant[], horloge: Horloge): void {
  for (const h of vivants(habitants)) {
    if (!h.p.parents?.length || maisonA(soc, h.p.id) || ageDe(h, horloge) < V.ageAdulte) continue;
    if (!h.p.parents.some((id) => habitants.find((o) => o.p.id === id && o.p.maison === h.p.maison))) continue;
    const vide = soc.maisons.find((m) => m.proprietaire && h.p.parents!.includes(m.proprietaire) && !m.fonction && occupantsDe(habitants, m.id).length === 0);
    if (!vide) continue;
    vide.proprietaire = h.p.id;
    emmenager(soc, habitants, h, vide.id);
    noter(soc, horloge, `${nom(h)}, devenu${h.p.genre === 'F' ? 'e' : ''} adulte, s'installe dans ${vide.nom} (la maison vide de ses parents)`);
  }
}

/** Le soir : deux personnes seules qui se côtoient, dont l'une a une maison, se mettent en couple (un peu de hasard ; décidé : la famille suit la maison). */
function couples(soc: Societe, habitants: Habitant[], horloge: Horloge): void {
  const seuls = vivants(habitants).filter((h) => !h.p.conjoint && h.p.role !== 'bandit' && ageDe(h, horloge) >= V.ageCouple && ageDe(h, horloge) < V.ageMort - 5);
  const pris = new Set<Habitant>();
  for (const a of seuls) {
    const ma = maisonA(soc, a.p.id);
    if (!ma || pris.has(a)) continue; // journalier = pas de maison = pas de conjoint (c'est celui qui a la maison qui accueille)
    for (const b of seuls) {
      if (b === a || pris.has(b) || b.p.royaume !== a.p.royaume) continue;
      if (Math.abs(ageDe(a, horloge) - ageDe(b, horloge)) > 15) continue;
      if (a.p.parents?.some((x) => b.p.parents?.includes(x)) || a.p.parents?.includes(b.p.id) || b.p.parents?.includes(a.p.id)) continue;
      // Deux personnes qui s'apprécient assez (décidé), avec une part de hasard ; celui qui a perdu son conjoint s'y remet difficilement.
      const S = REGLAGES.relations.pourCouple, ab = avisDe(soc.relations, a.p.id, b.p.id), ba = avisDe(soc.relations, b.p.id, a.p.id);
      if (ab < S || ba < S) continue;
      const veuf = aLeTrait(a.vie.traits, 'a perdu son conjoint') || aLeTrait(b.vie.traits, 'a perdu son conjoint') ? REGLAGES.traits.veuf : 1;
      if (soc.hasard() >= V.coupleParJour * veuf) continue;
      // Ils vivent dans la meilleure des deux maisons ; l'autre reste vide (gardée, décidé : les couples ne vendent pas).
      const mb = maisonA(soc, b.p.id);
      const [hote, vient] = mb && mb.stade > ma.stade ? [b, a] : [a, b];
      const maison = maisonA(soc, hote.p.id)!;
      a.p.conjoint = b.p.id; b.p.conjoint = a.p.id;
      pris.add(a); pris.add(b);
      emmenager(soc, habitants, vient, maison.id);
      soc.stats.couples++;
      noter(soc, horloge, `${nom(a)} et ${nom(b)} se mettent en couple (${palier(Math.min(ab, ba))}s) ; ils vivent dans ${maison.nom}`);
      break;
    }
  }
}

/** Un couple dont la maison le permet a un enfant (décidé : stade 2, un enfant ; stade 3, plusieurs ; il naît à 10 ans, journalier). */
function naissances(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge, jour: number): void {
  const fait = new Set<Habitant>();
  void eco;
  for (const a of vivants(habitants)) {
    const b = a.p.conjoint ? habitants.find((o) => o.p.id === a.p.conjoint && !o.eco.mort) : undefined;
    if (!b || fait.has(a) || fait.has(b) || a.p.maison !== b.p.maison) continue;
    fait.add(a); fait.add(b);
    const m = soc.maisons.find((x) => x.id === a.p.maison);
    if (!m) continue;
    const max = V.enfantsSelonStade[m.stade] ?? 0;
    // Les enfants « à la maison » : les jeunes (un grand qui n'a pas encore de maison à lui n'empêche pas d'en avoir un autre).
    const enfants = occupantsDe(habitants, m.id).filter((o) => (o.p.parents?.includes(a.p.id) || o.p.parents?.includes(b.p.id)) && ageDe(o, horloge) < V.ageAdulte).length;
    // Un enfant, si l'on a de quoi le nourrir (v0.8 : les œufs du couple ; en temps de disette, ils fondent).
    if (enfants >= max || Math.min(ageDe(a, horloge), ageDe(b, horloge)) >= V.ageVieux || (REGLAGES.v08.bourseEnfant && a.eco.bourse + b.eco.bourse < V.boursepourEnfant)) continue;
    if (jour - Math.max(a.vie.derniereNaissance, b.vie.derniereNaissance) < V.entreDeuxEnfants) continue;
    if (soc.hasard() >= V.naissanceParJour) continue;
    a.vie.derniereNaissance = b.vie.derniereNaissance = jour;
    const genre: 'H' | 'F' = soc.hasard() < 0.5 ? 'H' : 'F';
    const prenoms = PNJ.filter((p) => p.genre === genre).map((p) => p.prenom);
    const p: Pnj = {
      id: `ne_${jour}_${a.p.id}`, prenom: prenoms[Math.floor(soc.hasard() * prenoms.length)], nom: a.p.nom, genre, age: V.ageNaissance,
      royaume: a.p.royaume, lieu: a.p.lieu, role: 'journalier', grade: null, maison: m.id, travail: null, parents: [a.p.id, b.p.id],
      richesse: a.p.richesse, oeufs: 0, outil: 0,
    };
    const rang = occupantsDe(habitants, m.id).length;
    const h = nouvelHabitant(p, soc.placeur, rang, jourDe(horloge) - V.ageNaissance * V.anneeEnJours, undefined, true, traitsDeNaissance(soc.hasard, [a, b].map((x) => ({ traits: x.vie.traits, role: x.p.role }))));
    h.vie.sansPlaceDepuis = jourDe(horloge);
    habitants.push(h);
    soc.stats.naissances++;
    noter(soc, horloge, `naissance : ${nom(h)}, enfant de ${nom(a)} et ${nom(b)} (${m.nom}, stade ${m.stade})`);
  }
}

/** La nuit, le journalier dort à la taverne : il paie son lit ; sinon il dort par terre (et se repose mal). */
function lits(soc: Societe, habitants: Habitant[], eco: Economie): void {
  for (const h of vivants(habitants)) {
    if (!estTaverne(h.p.maison) || h.p.role === 'tavernier') continue;
    const tav = eco.boutiques.find((b) => b.id === h.p.maison);
    if (tav && h.eco.bourse >= V.prixLit) { h.eco.bourse -= V.prixLit; tav.caisse += V.prixLit; }
    else { h.eco.forme = Math.max(0.3, h.eco.forme - 0.1); soc.stats.parTerre++; }
  }
}

/** Le journalier sans place depuis plusieurs jours part vers un royaume qui en annonce (décidé). */
function migrations(soc: Societe, habitants: Habitant[], horloge: Horloge, jour: number): void {
  // Le manque de bras d'un royaume : ses places libres, moins ses journaliers adultes qui en cherchent.
  const libres = (r: string) => annonces(soc, r).filter((a) => a.sorte === 'place' && !a.condition && !a.exige).length;
  const cherchent = (r: string) => vivants(habitants).filter((h) => h.p.role === 'journalier' && h.p.royaume === r && ageDe(h, horloge) >= V.ageMigration).length;
  const manque: Record<string, number> = {};
  for (const r of Object.keys(TAVERNES)) manque[r] = libres(r) - cherchent(r);
  for (const h of vivants(habitants)) {
    // Un journalier adulte sans maison à lui (à la taverne, ou encore chez ses parents), qui n'est pas casanier.
    if (h.p.role !== 'journalier' || h.vie.commande || aLeTrait(h.vie.traits, 'casanier') || maisonA(soc, h.p.id) || h.p.conjoint || ageDe(h, horloge) < V.ageMigration) continue;
    if (jour - h.vie.sansPlaceDepuis < V.joursAvantMigration || manque[h.p.royaume] >= 0) continue;
    const ailleurs = Object.keys(TAVERNES).filter((r) => r !== h.p.royaume && manque[r] > 0).sort((x, y) => manque[y] - manque[x])[0];
    if (!ailleurs) continue;
    const de = h.p.royaume;
    h.p.royaume = ailleurs as Pnj['royaume'];
    emmenager(soc, habitants, h, TAVERNES[ailleurs]);
    h.vie.sansPlaceDepuis = jour;
    manque[de]++; manque[ailleurs]--;
    soc.stats.migrations++;
    noter(soc, horloge, `${nom(h)} quitte ${de} pour ${ailleurs} (Quand ${il(h)} cherche une place depuis plusieurs jours · Si ${ailleurs} manque de bras et pas ${de} · Alors ${il(h)} y part)`);
  }
}

/** Les naufragés (décidé : rares) : quand l'île a bien plus de places libres que de journaliers, une barque s'échoue sur la plage. */
function naufrages(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge, jour: number): void {
  const libres = annonces(soc).filter((a) => a.sorte === 'place' && !a.condition && !a.exige).length;
  const journaliers = vivants(habitants).filter((h) => h.p.role === 'journalier' && ageDe(h, horloge) >= V.ageCouple).length;
  if (libres - journaliers < V.naufrages.ecart || jour - soc.dernierNaufrage < V.naufrages.joursEntre) return;
  soc.dernierNaufrage = jour;
  const n = soc.hasard() < 0.5 ? 1 : 2, venus: string[] = [];
  for (let k = 0; k < n; k++) {
    const genre: 'H' | 'F' = soc.hasard() < 0.5 ? 'H' : 'F';
    const prenoms = PNJ.filter((p) => p.genre === genre).map((p) => p.prenom);
    const age = 18 + Math.floor(soc.hasard() * 12);
    const p: Pnj = {
      id: `naufrage_${jour}_${k}`, prenom: prenoms[Math.floor(soc.hasard() * prenoms.length)], nom: NOMS_NAUFRAGES[Math.floor(soc.hasard() * NOMS_NAUFRAGES.length)],
      genre, age, royaume: 'plaines', lieu: 'ville', role: 'journalier', grade: null, maison: TAVERNES.plaines, travail: null, richesse: 'pauvre', oeufs: 0, outil: 0,
    };
    const ou: Pt = [soc.plage[0] + (hash(jour, k) - 0.5) * 0.6, soc.plage[1]];
    const h = nouvelHabitant(p, soc.placeur, occupantsDe(habitants, p.maison).length, jourDe(horloge) - age * V.anneeEnJours, soc.placeur.praticable(ou, 3), true, traitsDeNaissance(soc.hasard));
    h.vie.sansPlaceDepuis = jour;
    habitants.push(h);
    venus.push(nom(h));
  }
  soc.stats.naufrages += n;
  void eco;
  noter(soc, horloge, `une barque s'échoue sur la plage : ${venus.join(' et ')} (Quand l'île a ${libres} places libres pour ${journaliers} journaliers · Alors des naufragés arrivent)`);
}

/** Le tableau de bord (mode triche) : la population, par royaume. */
export function population(soc: Societe, habitants: Habitant[], horloge: Horloge): Record<string, { gens: number; enfants: number; journaliers: number; places: number; maisons: number }> {
  const r: Record<string, { gens: number; enfants: number; journaliers: number; places: number; maisons: number }> = {};
  for (const k of ['plaines', 'port', 'montagnes', 'hors', 'bandits']) r[k] = { gens: 0, enfants: 0, journaliers: 0, places: 0, maisons: 0 };
  for (const h of vivants(habitants)) {
    const k = h.p.role === 'bandit' ? 'bandits' : h.p.royaume;
    r[k].gens++;
    if (ageDe(h, horloge) < V.ageAdulte) r[k].enfants++;
    if (h.p.role === 'journalier') r[k].journaliers++;
  }
  for (const a of annonces(soc)) { if (a.sorte === 'place' && !a.condition) r[a.royaume].places++; if (a.sorte === 'maison') r[a.royaume].maisons++; }
  return r;
}
