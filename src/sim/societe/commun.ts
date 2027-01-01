// La société : ses données (les maisons, les places, les annonces, les tournées), sa création, les premières relations
// et les petits outils partagés par les places, les familles et le pouvoir.
import { estBandit } from '../capacites';
import { ROYAUMES_DE_LA_CARTE, taverneDe } from '../lieux';
import type { Fiche } from '../fiche';
import { type Pt } from '../geo';
import { peutAgir, peutParler, placer, type Habitant, type Placeur } from '../habitants';
import { REGLAGES } from '../reglages';
import { acte, avisDe, connaitre, nouvellesRelations, passerUneHeure, pourquoiDe, seSouvenir, type Personne, type Relations } from '../relations';
import { lireHeure, type Horloge } from '../temps';
import { nouvelleLoi, type Loi } from '../loi';
import type { Embuscade } from '../embuscades';
import type { Escorte } from './escortes';
import type { Monstre } from '../monstres';
import { nouvelEtatDeGuerre, type EtatGuerre } from '../guerre';
import { nouveauxChantiers, type Chantiers } from '../chantiers';
import { nouvelleArdoise, type Ardoise } from '../ardoise';
import pnjJson from '../../../docs/donnees/contenu/pnj.json';

export const V = REGLAGES.vie;

export interface Maison {
  id: string; nom: string; royaume: string; stade: number;
  /** L'id de son propriétaire ; null : au royaume (à vendre, ou logement de fonction). */
  proprietaire: string | null;
  /** Un logement de fonction (caserne, château…) : au rôle, pas à la personne (décidé). */
  fonction: boolean;
  /** Depuis quand elle est à vendre (jour) : une maison que personne n'achète voit son prix baisser (provisoire). */
  aVendreDepuis: number;
}

/** Une place : un rôle, un lieu de travail, un logement de fonction ; et qui l'occupe. */
export interface Place {
  id: number; royaume: string; role: string; travail: string | null;
  logement: string | null; camp: string | null;
  titulaire: string | null;
  /** Depuis quand elle est libre (jour) : une place que personne ne prend voit son prix baisser. */
  libreDepuis: number;
  /** Fermée par le roi (il décide du nombre de ses gardes et de ses chevaliers) : elle ne s'annonce pas, personne ne la prend. */
  fermee?: boolean;
  /** Depuis quand on la tient (jour) : on laisse à quelqu'un le temps de faire ses preuves avant de le remplacer. */
  prisLe?: number;
  /** Son dernier titulaire, et son conjoint (le vote : leur famille a un avantage). */ veuf?: string | null;
  ancien?: string;
}

export interface Annonce {
  sorte: 'place' | 'maison'; royaume: string; prix: number;
  place?: Place; maison?: Maison;
  /** Ce qu'il faut pour la prendre (si personne ne peut : elle reste affichée). */
  /** Ce qu'il faut avoir (décidé : une arme pour la garde). */
  exige?: string;
  /** Une place tenue par quelqu'un (son nom) : on peut se proposer pour le remplacer. */
  tenue?: string;
  texte: string;
}

export interface Tournee { royaume: string; collecteur: string; escorte: string | null; etapes: { maison: string; nom: string; point: Pt; boutique?: string }[]; i: number; leve: number; maisons: number; taux: number; depuis: number; payes: string[] }

/** Le joueur, tel que la société le voit (le même objet que celui du monde) : sa bourse, où il est, sa place, ses traits. */
export interface JoueurVu {
  fiche: Fiche; x: number; y: number;
  place: { place: Place; point: Pt; nom: string } | null;
}

/** Deux personnes qui s'abordent (décidé, 21/12 : la même chose pour tous, le joueur compris) : bavarder, boire ensemble, se disputer ;
 *  ça se voit (une bulle au-dessus d'elles, une heure). */
export type SorteInteraction = 'bavardent' | 'boivent' | 'disputent';
export interface Interaction { n: number; a: string; b: string; sorte: SorteInteraction; jusqua: number; ou: Pt; /** Avec le joueur : ce que l'autre pense de lui a changé de… */ effet?: number }
/** Quelqu'un qui est là (un habitant, ou le joueur) : où, et s'il peut parler (ni endormi, ni assommé ; un prisonnier parle). */
export type Present = Personne & { x: number; y: number; parle: boolean };

export interface Societe {
  maisons: Maison[];
  places: Place[];
  /** L'ardoise des commandes (une par royaume, toutes ensemble). */
  ardoise: Ardoise;
  /** Les chantiers. */
  chantiers: Chantiers;
  /** La loi : les témoins qui courent prévenir un garde, le journal des crimes. */
  loi: Loi;
  /** Les embuscades en cours. */
  embuscades: Embuscade[];
  /** Les tournées de l'impôt en cours. */
  tournees: Tournee[];
  /** Les escortes payées par les marchands (déc. 2026 ; `??=` : les anciennes sauvegardes n'en ont pas). */
  escortes?: Escorte[];
  /** Les monstres dehors (déc. 2026 ; `??=`), et le numéro du prochain. */
  monstres?: Monstre[]; prochainMonstre?: number;
  /** Combien de gardes peuvent escorter à la fois, décidé par le joueur capitaine (sinon une part de la garde). */
  escortesDuCapitaine?: Record<string, number>;
  /** La guerre : les guerres, les raids, les tributs en route. */
  guerre: EtatGuerre;
  /** L'impôt fixé par le joueur roi, par royaume ; sinon, celui que donne la richesse du royaume. */
  impotDuRoi?: Record<string, number>;
  /** Le joueur, pour la tournée de l'impôt (sa maison, sa bourse) ; branché par le monde. */
  joueur?: JoueurVu;
  /** Ce qui arrive au joueur du fait de la société (le monde le lui dit). */
  evenementsJoueur: string[];
  /** Le graphe des relations : qui pense quoi de qui (le joueur aussi, sous l'id « joueur »). */
  relations: Relations;
  /** Ce qui se passe entre les gens et qui se voit : deux amis qui boivent ensemble, deux ennemis qui se disputent. */
  interactions: Interaction[];
  placeur: Placeur;
  /** Là où les barques des naufragés s'échouent. */
  plage: Pt;
  heureVue: number;
  dernierNaufrage: number;
  prochaineInteraction: number;
  hasard: () => number; etatHasard: { graine: number };
  journal: string[];
  stats: { naissances: number; vieillesse: number; faim: number; couples: number; migrations: number; naufrages: number; places: number; maisons: number; parTerre: number; violence: number; bandits: number; retours: number; remplaces?: number };
}

/** Qui choisit pour un rôle, et parmi qui (décidé, 24/12 : plus de grades, une seule règle pour tous les rôles). `par` : celui qui choisit ;
 *  sinon, un `vote` de ceux `parmi` qui l'on choisit (la cour, la bande). Un rôle absent d'ici est un métier : les taverniers choisissent, parmi tous (sans tavernier, le village vote).
 *  `parmi` : un rôle, ou « noble » (le trait).
 *  (Dans l'ordre où l'on nomme : le roi d'abord, il choisit son capitaine.) */
export const CHOIX: Record<string, { par?: string; vote?: string; parmi?: string }> = {
  roi: { vote: 'la cour', parmi: 'noble' }, chevalier: { par: 'roi', parmi: 'noble' }, intendant: { par: 'roi', parmi: 'noble' }, capitaine: { par: 'roi', parmi: 'garde' }, garde: { par: 'capitaine' },
  'chef de bande': { vote: 'la bande', parmi: 'bandit' }, bandit: { par: 'chef de bande' },
};

export const TAVERNES: Record<string, string> = Object.fromEntries([...ROYAUMES_DE_LA_CARTE, 'hors'].map((r) => [r, taverneDe(r) ?? '']));

export const NOMS_ROLES: Record<string, string> = {
  fermier: 'un champ (fermier)', 'bûcheron': 'une coupe (bûcheron)', carrier: 'la carrière (carrier)', mineur: 'une fosse (mineur)',
  berger: 'un troupeau (berger)', 'pêcheur': 'un bateau (pêcheur)', meunier: 'un moulin (meunier)', herboriste: "l'herboristerie",
  tisserand: 'le tissage', tavernier: 'la taverne', outilleur: "l'atelier de l'outilleur", armurier: 'la forge',
  marchand: 'un étal (marchand)', garde: 'la garde', capitaine: 'la place de capitaine', intendant: "l'intendance", chevalier: 'la noblesse (chevalier)',
};

/** Les noms de famille des naufragés (ils arrivent sans rien, pas même un nom d'ici). */
export const NOMS_NAUFRAGES = ['Lépave', 'Radeau', 'Bourrasque', 'Varech', 'Dérive', 'Brisant', 'Sablon', 'Écume', 'Grève', 'Laisse'];

/** Le hasard de la société (déterministe) ; son état est une donnée, pour qu'une sauvegarde le reprenne là où il en était. */
export function faireHasard(etat: { graine: number }): () => number {
  return () => { etat.graine = (etat.graine + 0x6d2b79f5) | 0; let t = etat.graine; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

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
    places.push({ id: places.length, royaume: p.royaume, role: p.role, travail: p.travail, logement: m?.fonction ? m.id : null, camp: estBandit(p) ? p.maison : null, titulaire: p.id, libreDepuis: 0 });
  }
  const etatHasard = { graine };
  const hasard = faireHasard(etatHasard);
  return {
    maisons, places, ardoise: nouvelleArdoise(), relations: premieresRelations(habitants), interactions: [], chantiers: nouveauxChantiers(), loi: nouvelleLoi(), embuscades: [], tournees: [], escortes: [], guerre: nouvelEtatDeGuerre(), evenementsJoueur: [], placeur, plage, heureVue: -1, dernierNaufrage: -999, prochaineInteraction: 1, hasard, etatHasard, journal: [],
    stats: { naissances: 0, vieillesse: 0, faim: 0, couples: 0, migrations: 0, naufrages: 0, places: 0, maisons: 0, parTerre: 0, violence: 0, bandits: 0, retours: 0 },
  };
}

/** Ce qu'il faut pour juger quelqu'un : ses traits, sa famille, son rôle. */
/** Le joueur, tel que les relations le voient (comme un habitant : `personne`). */
export const leJoueur = (j: { fiche: Fiche; place?: { place: { role: string } } | null }): Personne => ({ id: 'joueur', traits: j.fiche.traits, role: j.place?.place.role ?? 'journalier', conjoint: j.fiche.conjoint, nom: 'le naufragé' });
export const personne = (h: Habitant): Personne => ({ id: h.p.id, traits: h.fiche.traits, famille: [...(h.p.parents ?? []), ...(h.fiche.conjoint ? [h.fiche.conjoint] : [])], role: h.p.role, conjoint: h.fiche.conjoint, nom: h.p.prenom, f: h.p.genre === 'F' });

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

/** Ceux qui sont là : les habitants vivants (et le joueur). */
export function lesGens(habitants: Habitant[], t: number, joueur?: Present): Present[] {
  const gens: Present[] = vivants(habitants).map((h) => ({ ...personne(h), x: h.x, y: h.y, parle: peutParler(h, t) }));
  if (joueur) gens.push(joueur);
  return gens;
}

/** Deux personnes s'abordent (décidé, 21/12 : `aborder`, le même pour tous) : bavarder ou boire ensemble rapproche (un peu, jusqu'à un
 *  plafond), se disputer éloigne ; ça se voit une heure. Quand un habitant aborde le joueur de lui-même, le joueur le lit en bas de l'écran. */
export function aborder(soc: Societe, horloge: Horloge, a: Present, b: Present, sorte: SorteInteraction, deLuiMeme = true): void {
  const R = REGLAGES.relations;
  const autre = a.id === 'joueur' ? b : b.id === 'joueur' ? a : null, avant = autre ? avisDe(soc.relations, autre.id, 'joueur') : 0;
  soc.interactions = soc.interactions.filter((x) => x.a !== a.id && x.b !== a.id && x.a !== b.id && x.b !== b.id);
  soc.interactions.push({ n: soc.prochaineInteraction++, a: a.id, b: b.id, sorte, jusqua: horloge.t + REGLAGES.dureeJournee / 24, ou: [(a.x + b.x) / 2, (a.y + b.y) / 2] });
  for (const [x, y] of [[a, b], [b, a]] as const) {
    if (sorte === 'disputent') acte(soc.relations, x, y, -R.dispute, 'vous vous êtes disputés', 'dispute');
    else seSouvenir(soc.relations, x, y, 'parler', R.parler, sorte === 'boivent' ? 'vous avez trinqué' : 'vous avez bavardé');
  }
  if (autre) soc.interactions.at(-1)!.effet = avisDe(soc.relations, autre.id, 'joueur') - avant;
  if (autre && deLuiMeme) soc.evenementsJoueur.push(sorte === 'disputent'
    ? `💢 ${autre.nom} se dispute avec toi (${pourquoiDe(soc.relations, autre.id, 'joueur')}).`
    : sorte === 'boivent' ? `🍻 ${autre.nom} trinque avec toi.` : `💬 ${autre.nom} bavarde avec toi.`);
}

/** Une heure passée : ceux qui sont ensemble (au même endroit) apprennent à se connaître (décidé : lentement), le joueur comme les autres. */
export function heureEnsemble(soc: Societe, habitants: Habitant[], horloge: Horloge, h24: number, joueur?: Present): void {
  const d = REGLAGES.relations.distance, cases = new Map<string, Present[]>();
  const gens = lesGens(habitants, horloge.t, joueur);
  for (const g of gens) { const k = `${Math.floor(g.x / d)},${Math.floor(g.y / d)}`; const c = cases.get(k) ?? []; c.push(g); cases.set(k, c); }
  for (const g of gens) {
    const cx = Math.floor(g.x / d), cy = Math.floor(g.y / d);
    for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (const o of cases.get(`${cx + i},${cy + j}`) ?? []) {
      if (o.id <= g.id || Math.hypot(o.x - g.x, o.y - g.y) > d) continue;
      passerUneHeure(soc.relations, g, o);
      // Le soir, ça se voit : deux amis boivent ensemble, deux ennemis se disputent (et ça n'arrange rien). Le joueur aussi (décidé, 21/12).
      if (h24 >= 18 && h24 < 23 && g.parle && o.parle && soc.hasard() < REGLAGES.relations.chanceDeSeVoir) {
        const P = REGLAGES.relations.paliers, ab = avisDe(soc.relations, g.id, o.id), ba = avisDe(soc.relations, o.id, g.id);
        const sorte = ab >= P.ami && ba >= P.ami ? 'boivent' : ab <= P.hostile || ba <= P.hostile ? 'disputent' : null;
        if (sorte) aborder(soc, horloge, g, o, sorte);
      }
    }
  }
}

export const jourDe = (horloge: Horloge) => horloge.t / REGLAGES.dureeJournee;

export const ageDe = (h: Habitant, horloge: Horloge): number => (jourDe(horloge) - h.vie.naissance) / V.anneeEnJours;

export const vivants = (habitants: Habitant[]) => habitants.filter((h) => !h.fiche.mort);
/** Ceux qui peuvent décider et agir maintenant (une règle pour tous : ni mort, ni assommé, ni prisonnier) : se mettre en couple, migrer,
 *  rejoindre une bande, revenir, déménager… ne se décident pas depuis un cachot. */
export const quiPeuventAgir = (habitants: Habitant[], t: number): Habitant[] => habitants.filter((h) => peutAgir(h, t));


export { pronom as il } from '../mots';

export const maisonA = (soc: Societe, id: string): Maison | undefined => soc.maisons.find((m) => m.proprietaire === id && !m.fonction);

export const occupantsDe = (habitants: Habitant[], maison: string) => habitants.filter((h) => !h.fiche.mort && h.p.maison === maison);

export const estTaverne = (ref: string) => Object.values(TAVERNES).includes(ref);

export function noter(soc: Societe, horloge: Horloge, texte: string): void {
  soc.journal.push(`jour ${lireHeure(horloge).jour} : ${texte}`);
  if (soc.journal.length > 400) soc.journal.splice(0, soc.journal.length - 400);
}

/** Emménager quelque part : on y prend un lit (le suivant), et l'on recalcule sa journée. */
export function emmenager(soc: Societe, habitants: Habitant[], h: Habitant, maison: string): void {
  h.p.maison = maison;
  const rang = occupantsDe(habitants, maison).filter((o) => o !== h).length;
  placer(h, soc.placeur, rang);
}
