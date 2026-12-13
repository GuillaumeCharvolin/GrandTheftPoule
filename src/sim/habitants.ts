// Les habitants (v0.4) : les 153 PNJ de contenu/pnj.json, leur lit, leur travail, leur journée.
// Le cerveau (S1) : une réaction passe avant une mission, qui passe avant la journée ; chaque décision
// s'écrit « Quand · Si · Alors · Sinon » et garde sa raison (on la lit dans le mode triche).
import { commercer, etatDeDepart, intentionDeCourse, prochainMarche, type Economie, type EtatEco } from './economie';
import { trouverChemin, pointPraticable, praticable as estPraticable, type Navigation } from './chemins';
import { PNJ, type Pnj } from './donnees';
export type { Pnj };
import { boite, hash, inPoly, type Pt } from './geo';
import { ajouter, compter, OBJETS, type IdObjet } from './objets';
import { REGLAGES } from './reglages';
import { versOu } from './vue';
import { ajouterTrait, traitsDuDepart } from './traits';
import { pvMaxDe } from './loi';
import { recolteDuSol, vitesseSur, type BatimentPose, type Terrain } from './terrain';
import { lireHeure, type Horloge } from './temps';
import { effetFaim, effetFatigue, fatiguer, reposer, type Fiche, type Lit } from './fiche';
import { AU_TRAVAIL, RECOLTER, type Intention, type Mission, type Reaction, type Sorte, type Suivi } from './cerveau';
import { avancerLeLong, doitRecalculer, suivreDePres } from './marcher';
import { aVue } from './vue';

/** Les quatre façons de travailler (S1). */
type Facon = 'lieu' | 'boutique' | 'tournee' | 'sieger';
export interface Travail {
  nom: string; facon: Facon; points: Pt[];
  /** L'herboriste fait sa tournée en forêt le matin, puis tient boutique (décidé). */
  tourneeDuMatin?: Pt[];
  /** Le lieu partagé avec ses collègues (une boutique) : un comptoir, puis des établis. */
  lieu?: LieuDeTravail;
  /** Le quart de nuit (déc. 2026 : des gardes de nuit, au guet et en ville) : toute sa journée est décalée de douze heures. */
  quart?: 'nuit';
  /** Ce qu'on y récolte à la main (le journalier : ce que le sol offre là). */
  recolte?: IdObjet;
}
/** Un lieu de travail partagé (décidé après les tests de la V1) : un comptoir, puis des établis. Le premier qui vient travailler
 *  tient le comptoir (c'est lui qui vend) ; les autres travaillent à l'établi ; quand le comptoir se libère, un autre le reprend. */
export interface LieuDeTravail { nom: string; postes: Pt[]; tenus: (string | null)[]; porte: Pt }
export interface Habitant {
  p: Pnj;
  x: number; y: number;
  /** Là où il regarde (une direction ; la flèche au sol) : il voit devant lui, rien dans son dos (décidé, comme le MVP). */
  regard: Pt;
  /** Le poste qu'il tient dans un lieu partagé (0 : le comptoir ; sinon un établi). */
  poste: { lieu: LieuDeTravail; i: number } | null;
  couchage: Pt; chezSoi: string;
  /** La sorte de son lit (une maison, la taverne, un abri, par terre au camp) : elle fixe jusqu'où il se repose. */
  litSorte: Lit;
  /** La taverne de son royaume : on y va à la louée (7 h-8 h) quand on cherche une place ou une commande. */
  taverne: Pt;
  travail: Travail | null;
  soiree: { point: Pt; nom: string };
  intention: Intention | null;
  chemin: Pt[]; etape: number; pause: number;
  /** Celui qu'on suit : le point où on l'a vu quand on a calculé le chemin (on recalcule s'il s'en est éloigné). */
  vise?: Pt | null;
  /** Planté sans chemin, loin de son but, depuis… (on recalcule au bout d'un moment). */
  planteDepuis?: number;
  /** Le chemin reste à calculer (on étale les calculs sur plusieurs images). */
  aCalculer: boolean;
  /** Un léger décalage de l'heure, propre à chacun : tout le monde ne part pas à la même minute. */
  decalage: number;
  /** Sa fiche (le tronc commun) : sac, bourse, faim, épée, points de vie, traits, étoiles, prison — comme le joueur. */
  fiche: Fiche;
  /** Sa vie économique : son outil, sa course en cours (v0.5). */
  eco: EtatEco;
  /** Sa vie (v0.6) : sa naissance (en jours), ses naissances, depuis quand il cherche une place, sa commande. */
  vie: Vie;
}
interface Vie {
  /** Le jour de sa naissance (négatif pour ceux qui sont nés avant le début) ; l'âge = (jour - naissance) / années. */
  naissance: number;
  /** Sa mort a été traitée (héritage, place libérée). */
  enterre: boolean;
  /** Le jour où le couple a eu son dernier enfant. */
  derniereNaissance: number;
  /** Le journalier : depuis quand il cherche une place (pour les migrations). */
  sansPlaceDepuis: number;
  /** Le jour où il a pris sa place (on ne la quitte pas avant d'avoir pu en vivre). */
  placeLe?: number;
  /** La dernière nuit où il a eu son lit à la taverne (payé en y arrivant). */
  litLe?: number;
  /** Une réaction (fuir, poursuivre, se battre, prévenir un garde) : elle passe avant tout (réaction > mission > journée). */
  reaction?: Reaction | null;
  /** Une mission (la tournée de l'impôt, une escorte, un raid…) : pendant ses heures, elle passe avant la journée. */
  mission?: Mission | null;
  /** Depuis quand il est dans une bande (v0.9 : au bout d'un moment, il revient s'il le peut). */
  bandeDepuis?: number;
  /** Le dernier jour où il est venu à la louée (v0.8 : on compte tous ceux qui sont passés entre 7 h et 8 h). */
  louee?: number;
  /** De quoi il est mort (la faim, sinon la vieillesse). */
  cause?: 'vieillesse' | 'faim' | 'violence';
  /** La commande de l'ardoise qu'il a prise (v0.6). */
  commande: { id: number; objet: IdObjet; n: number; vers: Pt; ou: Pt; nom: string } | null;
  /** Le chantier où il est embauché (V2 : à la louée, jusqu'à ce qu'il soit fini) ; l'argent de la caisse qu'il porte, et ce qu'il en a acheté pour le chantier. */
  chantier?: { id: number; point: Pt; nom: string; porte: number; rapporte: Partial<Record<IdObjet, number>> } | null;
}

const ROYAUME_CARTE: Record<string, string> = { plaines: 'plaines', port: 'port', montagnes: 'montagnes' };
export const SIEGES: Record<string, string> = { plaines: 'chateau_plaines', port: 'navire_port', montagnes: 'donjon_montagnes' };
const BOUTIQUES = new Set(['taverne', 'auberge', 'atelier', 'forge', 'herboristerie', 'tissage', 'moulin', 'halle', 'capitainerie', 'caserne']);
/** La forêt du nord, près du port : la tournée de l'herboriste (le long du chemin 3). */


const centre = (f: Pt[]): Pt => { const b = boite(f); return [(b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2]; };

/** Ce qui manque dans les données pour placer quelqu'un (le test exige que ce soit vide). */
export const introuvables: string[] = [];
/** Le prénom et le nom. */
export const nom = (h: Habitant): string => `${h.p.prenom} ${h.p.nom}`;
export { peutAgir, present, librePourUneMission, decalageDe } from './presence';
import { decalageDe } from './presence';

/** Ce qui sait placer quelqu'un dans le monde : son lit, son travail, sa soirée (v0.6 : on peut changer de maison, de place). */
export interface Placeur {
  t: Terrain; nv: Navigation;
  lit(maisonRef: string, cle: string, rang: number): { couchage: Pt; chezSoi: string; sorte: Lit } | null;
  travail(p: Pnj, couchage: Pt): Travail | null;
  soiree(p: Pnj, couchage: Pt, chezSoi: string): { point: Pt; nom: string };
  taverne(royaume: string): BatimentPose | undefined;
  praticable(p: Pt, r?: number): Pt;
  /** Les lieux de travail partagés (qui tient quel poste) : c'est un état, que la sauvegarde garde. */
  lieux: Map<string, LieuDeTravail>;
}

export function creerPlaceur(t: Terrain, nv: Navigation): Placeur {
  const praticable = (p: Pt, r = 2): Pt => pointPraticable(nv, p[0], p[1], r) ?? p;
  const bat = (ref: string | null | undefined): BatimentPose | undefined => (ref ? t.batiments.find((b) => b.ref === ref) : undefined);
  /** Un endroit dans un bâtiment (différent pour chacun, mais toujours le même pour une personne). */
  const dedans = (b: BatimentPose, cle: string): Pt => {
    const h1 = hash(cle.length * 7.3, cle.charCodeAt(0) + cle.charCodeAt(cle.length - 1) * 3.1), h2 = hash(h1 * 91.7, cle.length);
    return praticable([b.x + (h1 - 0.5) * (b.w - 0.25), b.y + (h2 - 0.5) * (b.h - 0.25)]);
  };
  const dansForme = (f: Pt[], cle: string): Pt => {
    const b = boite(f);
    for (let k = 0; k < 30; k++) {
      const p: Pt = [b.x0 + hash(k * 3.7, cle.length + k) * (b.x1 - b.x0), b.y0 + hash(cle.charCodeAt(0) + k, k * 1.3) * (b.y1 - b.y0)];
      if (inPoly(p, f) && estPraticable(nv, p[0], p[1])) return p;
    }
    return praticable(centre(f));
  };
  const litDans = (b: BatimentPose, rang: number): Pt => {
    const e = t.tuile * 1.5;
    return praticable([b.x - b.w / 2 + e + (0.19 + 0.18 * (rang % 4)) * (b.w - 2 * e), b.y - b.h / 2 + e + (rang >= 4 ? 0.7 : 0.4) * (b.h - 2 * e)]);
  };
  const tavernes: Record<string, BatimentPose | undefined> = {
    plaines: bat('taverne_plaines'), port: bat('taverne_port'), montagnes: bat('taverne_montagnes'), hors: bat('auberge_relais'),
  };
  /** La tournée des herboristes : les coins d'herbes de la carte, hors des camps (avant : quatre points écrits dans le code). */
  // (Un coin d'herbes qui a son travail — celui des bandits de la forêt — est à eux ; les herboristes vont aux autres : après les tests, déc. 2026.)
  const tourneeHerboriste = (): Pt[] => t.decors.filter((d) => d.type === 'herbes' && !d.carte.startsWith('camp-') && !d.travail).map((d) => praticable([d.x, d.y]));
  const places: Record<string, Pt | undefined> = {};
  for (const pa of t.parcelles.filter((p) => p.sorte === 'place')) places[pa.carte] ??= praticable(centre(pa.forme));
  const etal = (carte: string): Pt | undefined => {
    const d = t.decors.find((d) => d.type === 'etal' && d.carte === carte);
    return d ? praticable([d.x, d.y + 0.35]) : undefined;
  };
  const portesDe = (carte: string): Pt[] => {
    const ps = t.portes.filter((p) => p.carte === carte).map((p) => praticable([p.x, p.y]));
    const tours = t.batiments.filter((b) => b.type === 'tour' && b.carte === carte).map((b) => praticable(b.porte, 1));
    return [...ps, ...tours];
  };
  /** Les lieux partagés : un comptoir juste derrière la porte, des établis au fond (un de plus que de collègues au départ). */
  const lieux = new Map<string, LieuDeTravail>();
  const lieuDe = (b: BatimentPose): LieuDeTravail => {
    const deja = lieux.get(b.nom);
    if (deja) return deja;
    const dx = b.x - b.porte[0], dy = b.y - b.porte[1], d = Math.hypot(dx, dy) || 1, ux = dx / d, uy = dy / d;
    const profond = b.cote === 'n' || b.cote === 's' ? b.h / 2 : b.w / 2, large = b.cote === 'n' || b.cote === 's' ? b.w / 2 : b.h / 2;
    const marge = REGLAGES.journee.comptoir;
    const postes: Pt[] = [praticable([b.porte[0] + ux * marge, b.porte[1] + uy * marge])];
    for (const k of [-0.5, 0.5, -0.15, 0.15, -0.8, 0.8]) postes.push(praticable([b.x + ux * profond * 0.45 - uy * large * k, b.y + uy * profond * 0.45 + ux * large * k]));
    const l = { nom: b.nom, postes, tenus: postes.map(() => null), porte: b.porte };
    lieux.set(b.nom, l);
    return l;
  };
  /** Le rang de chacun parmi ceux qui ont le même travail (pour se répartir les postes) : toujours le même pour une personne. */
  const rangDe = (cle: string, id: string) => Math.floor(hash(id.length * 1.7 + cle.length, id.charCodeAt(1) * 2.3 + id.charCodeAt(id.length - 1)) * 1000);

  /** Autour d'un point de travail partagé, chacun sa place (toujours la même pour une personne) : après les tests de la V2, les bandits
   *  du lac travaillaient tous exactement au même point. */
  //  Une place qu'on peut atteindre depuis son lit (après l'audit de déc. 2026 : un nouveau bandit du lac tombait sur une poche
  //  isolée au milieu du lac, sans chemin) : sinon, on tourne autour du point jusqu'à en trouver une.
  const autour = (q: Pt, id: string, r: number, depuis?: Pt): Pt => {
    let k = 7; for (let i = 0; i < id.length; i++) k = (k * 31 + id.charCodeAt(i)) % 100003;
    const d = r * (0.35 + ((k >> 3) % 100) / 154);
    let premier: Pt | null = null;
    for (let i = 0; i < 12; i++) {
      const a = ((k % 360) + i * 30) * (Math.PI / 180), p = praticable([q[0] + Math.cos(a) * d, q[1] + Math.sin(a) * d], 3);
      premier ??= p;
      if (!depuis || trouverChemin(nv, depuis, p)) return p;
    }
    return premier!;
  };

  return {
    t, nv, praticable, lieux,
    taverne: (r) => tavernes[r],
    lit(maisonRef, cle, rang) {
      const maison = bat(maisonRef);
      if (maison) return { couchage: maison.type === 'maison' ? litDans(maison, rang) : dedans(maison, cle), chezSoi: maison.nom, sorte: maison.type === 'taverne' || maison.type === 'auberge' ? 'taverne' : 'maison' };
      // Un camp de bandits (v0.9 : les nouveaux venus dorment près du feu).
      if (maisonRef.startsWith('camp_')) {
        const d0 = t.decors.find((d) => d.dort?.includes(cle));
        const feu = t.decors.find((d) => d.type === 'feu' && d.carte === maisonRef.replace('_', '-'));
        if (!d0 && feu) return { couchage: praticable([feu.x + (hash(cle.length, rang) - 0.5) * 1.6, feu.y + 0.6 + hash(rang, cle.length) * 0.8], 3), chezSoi: 'le camp', sorte: 'terre' };
      }
      const d = t.decors.find((d) => d.dort?.includes(cle));
      const bt = t.bateaux.find((b) => b.dort?.includes(cle));
      if (d) return { couchage: praticable([d.x, d.y + d.h / 2 + 0.1]), chezSoi: d.nom, sorte: 'abri' };
      if (bt) return { couchage: praticable([bt.x, bt.y], 3), chezSoi: bt.nom, sorte: 'abri' };
      return null;
    },
    travail(p, couchage) {
      const carte = ROYAUME_CARTE[p.royaume];
      let travail: Travail | null = null;
      const w = p.travail ?? '';
      const siege = bat(SIEGES[p.royaume]);
      if (p.role === 'noblesse' || w === 'intendance') {
        if (siege) travail = { nom: siege.nom, facon: 'sieger', points: [p.grade === 'roi' ? praticable([siege.x, siege.y - siege.h * 0.2]) : dedans(siege, p.id + 'cour')] };
      } else if (p.role === 'garde') {
        const portes = portesDe(carte), r = rangDe(`${p.royaume}:${w}`, p.id);
        const caserne = bat(w === 'capitainerie' ? 'capitainerie_port' : `caserne_${p.royaume}`) ?? bat('capitainerie_port');
        const ronde = [places[carte], ...portes, tavernes[p.royaume]?.porte, siege?.porte].filter((q): q is Pt => !!q);
        // Le guet (décidé, déc. 2026 : des gardes en hauteur, presque toujours un à chaque tour, même la nuit) : les tours de son royaume
        // prennent deux gardes chacune (un de jour, un de nuit), tirés parmi les gardes de ronde et de porte ; une part des autres
        // fait le quart de nuit en ville.
        const tours: Pt[] = [...t.batiments.filter((b) => b.type === 'tour' && b.carte === carte).map((b): Pt => [b.x, b.y]),
          ...t.decors.filter((d) => d.type === 'guet' && d.carte === carte).map((d): Pt => [d.x, d.y])];
        const estDeGarde = (q: Pnj) => q.role === 'garde' && q.grade !== 'capitaine' && !(q.travail ?? '').includes('caserne') && q.travail !== 'capitainerie' && q.travail !== 'quai';
        const deGarde = estDeGarde(p);
        // Les gardes du départ, dans l'ordre : tour 1 de jour, tour 2 de jour…, puis tour 1 de nuit… ; un nouveau venu, au hasard.
        const rang = (q: Pnj) => rangDe(`${q.royaume}:${q.travail}`, q.id);
        const ordre = PNJ.filter((q) => q.royaume === p.royaume && estDeGarde(q)).sort((a, b) => rang(a) - rang(b) || (a.id < b.id ? -1 : 1));
        const i = ordre.findIndex((q) => q.id === p.id), nGardes = Math.max(1, ordre.length);
        const u = (r % 1000) / 1000, part = Math.min(0.9, (2 * tours.length) / nGardes);
        const k = i >= 0 ? i : Math.floor((u / part) * tours.length * 2);
        const tour = tours.length && deGarde && (i >= 0 ? i < Math.min(2 * tours.length, Math.ceil(nGardes * 0.9)) : u < part) ? tours[k % tours.length] : null;
        const nomTour = tour && ([...t.batiments, ...t.decors].find((b) => b.x === tour[0] && b.y === tour[1])?.nom ?? 'la tour');
        if (tour) travail = { nom: `le guet (${nomTour})`, facon: 'lieu', points: [praticable(tour, 0.5)], ...(k >= tours.length ? { quart: 'nuit' as const } : {}) };
        else if ((w === 'caserne' || w === 'capitainerie') && caserne) travail = { nom: caserne.nom, facon: 'lieu', points: [dedans(caserne, p.id)] };
        else if (w === 'quai') travail = { nom: 'le quai', facon: 'lieu', points: [etal('port') ?? ronde[0]] };
        else if (w.includes('ronde') && (r % 2 === 1 || !portes.length || w === 'ronde')) travail = { nom: 'la ronde', facon: 'tournee', points: rotation(ronde, r) };
        else if (portes.length) travail = { nom: 'une porte', facon: 'lieu', points: [portes[r % portes.length]] };
        else if (ronde.length) travail = { nom: 'la ronde', facon: 'tournee', points: rotation(ronde, r) };
        // Le quart de nuit en ville : un garde de ronde ou de porte sur trois.
        if (travail && !travail.quart && deGarde && (w.includes('ronde') || w.includes('porte')) && Math.floor(r / 7) % 3 === 0) travail.quart = 'nuit';
      } else if (p.role === 'marchand') {
        if (w === 'les chemins') {
          // La tournée (v0.9) : par les chemins des montagnes et des forêts, là où guettent les bandes (le danger de la route, décidé).
          const tour = [places.plaines, places.montagnes, places.port, places.comptoir].filter((q): q is Pt => !!q);
          travail = { nom: 'le commerce', facon: 'tournee', points: rotation(tour, rangDe('marchand', p.id)) };
        } else {
          const c = w === 'place des plaines' ? 'plaines' : w === 'place des montagnes' ? 'montagnes' : 'port';
          const e = etal(c);
          if (e) travail = { nom: w, facon: 'boutique', points: [e] };
        }
      } else if (w) {
        const b = bat(w);
        const d = t.decors.find((d) => d.ref === w || d.travail === w || false);
        const bt = t.bateaux.find((x) => x.ref === w);
        const rp = t.reperes.find((x) => x.travail === w);
        const pa = t.parcelles.find((x) => (x.nom === w || (w === 'carrière' && x.sorte === 'carriere')) && (x.carte === carte || w === 'carrière'));
        if (b && p.role === 'herboriste') travail = { nom: b.nom, facon: 'boutique', points: [dedans(b, p.id)], lieu: lieuDe(b), tourneeDuMatin: tourneeHerboriste() };
        else if (b && BOUTIQUES.has(b.type)) travail = { nom: b.nom, facon: 'boutique', points: [dedans(b, p.id)], lieu: lieuDe(b) };
        else if (b) travail = { nom: b.nom, facon: 'lieu', points: [dedans(b, p.id)] };
        else if (d?.forme) travail = { nom: d.nom, facon: 'lieu', points: [dansForme(d.forme, p.id)] };
        else if (d) travail = { nom: d.nom, facon: 'lieu', points: [autour([d.x, d.y + 0.4], p.id, 0.7, couchage)] };
        else if (bt) travail = { nom: bt.nom, facon: 'lieu', points: [autour([bt.x, bt.y], p.id, 0.5, couchage)] };
        else if (rp) travail = { nom: rp.nom, facon: 'lieu', points: [autour([rp.x, rp.y], p.id, 1.6, couchage)] };
        else if (pa) travail = { nom: pa.nom, facon: 'lieu', points: [dansForme(pa.forme, p.id)] };
      }
      // Le journalier sans place récolte à la main (décidé) : du bois, dans le bois le plus proche de chez lui.
      if (p.role === 'journalier' && !travail) travail = travailDeJournalier(t, nv, couchage);
      return travail;
    },
    soiree(p, couchage, chezSoi) {
      // Une préférence fixe, la même chaque soir (provisoire).
      const tav = tavernes[p.royaume];
      if (p.role === 'bandit') {
        const feu = t.decors.find((d) => d.type === 'feu' && d.carte === p.maison.replace('_', '-'));
        if (feu) return { point: praticable([feu.x, feu.y + 0.3]), nom: 'le feu du camp' };
      } else if (tav && (p.role === 'tavernier' || (p.role === 'journalier' && p.maison === tav.ref) || (p.role !== 'noblesse' && hash(p.id.length * 1.7, p.prenom.length * 3.3 + p.id.charCodeAt(2)) < 0.45))) {
        return { point: dedans(tav, p.id + 'soir'), nom: tav.nom };
      }
      return { point: couchage, nom: chezSoi };
    },
  };
}

/** (Re)place quelqu'un : son lit (selon sa maison et son rang parmi ceux qui y dorment), son travail, sa soirée. */
export function placer(h: Habitant, pl: Placeur, rang: number): void {
  const l = pl.lit(h.p.maison, h.p.id, rang);
  if (l) { h.couchage = l.couchage; h.chezSoi = l.chezSoi; h.litSorte = l.sorte; }
  else if (!h.couchage) { introuvables.push(`${h.p.prenom} ${h.p.nom} : pas de lit (${h.p.maison})`); h.couchage = pl.praticable([50, 50], 5); h.chezSoi = 'dehors'; h.litSorte = 'terre'; }
  h.travail = pl.travail(h.p, h.couchage);
  h.soiree = pl.soiree(h.p, h.couchage, h.chezSoi);
  const tav = pl.taverne(h.p.royaume);
  h.taverne = tav ? pl.praticable([tav.x + (hash(h.p.id.length * 2.1, h.p.id.charCodeAt(0)) - 0.5) * (tav.w - 0.4), tav.y + (hash(h.p.id.charCodeAt(1), 3.7) - 0.5) * (tav.h - 0.4)]) : h.soiree.point;
  h.intention = null; h.chemin = []; h.aCalculer = false;
}

/** Une nouvelle personne (au départ, une naissance, un naufragé). */
export function nouvelHabitant(p: Pnj, pl: Placeur, rang: number, naissance: number, ou?: Pt, sansRien = false, traits: string[] = []): Habitant {
  const decalage = (hash(p.id.length * 3.3 + p.nom.length, p.prenom.charCodeAt(0) + p.id.charCodeAt(1)) - 0.5) * REGLAGES.journee.decalage;
  const h = {
    p, x: 0, y: 0, regard: [0, 1] as Pt, poste: null, couchage: null as unknown as Pt, chezSoi: '', litSorte: 'maison' as Lit, taverne: [0, 0] as Pt, travail: null, soiree: { point: [0, 0] as Pt, nom: '' }, intention: null,
    chemin: [], etape: 0, pause: 0, aCalculer: false, decalage, ...etatDeDepart(p.role, p.oeufs, p.outil, sansRien, traits),
    vie: { naissance, enterre: false, derniereNaissance: -999, sansPlaceDepuis: 0, commande: null },
  } as Habitant;
  placer(h, pl, rang);
  h.fiche.pvMax = h.fiche.pv = pvMaxDe(traits);
  h.fiche.conjoint = p.conjoint ?? null;
  // Au départ, les outils et les épées ne sont pas neufs (sinon, tous cassent le même jour) ; les gardes ont leur épée.
  if (!sansRien) {
    const usage = 0.15 + 0.85 * hash(p.id.length * 5.1 + p.prenom.length, p.id.charCodeAt(0) * 1.9 + p.nom.length);
    h.eco.outil.usure = Math.ceil(h.eco.outil.usure * usage);
    // Les gardes, et les nobles (décidé, déc. 2026 : ils se battent en dernier recours), ont une épée.
    if (p.role === 'garde' || p.role === 'noblesse') { ajouter(h.fiche.sac, 'arme', 1); h.fiche.arme = Math.ceil(REGLAGES.economie.dureeArme * usage); }
  }
  [h.x, h.y] = ou ?? h.couchage;
  return h;
}

export function creerHabitants(t: Terrain, nv: Navigation, pl = creerPlaceur(t, nv)): Habitant[] {
  introuvables.length = 0;
  const occupants = new Map<string, number>();
  const habitants: Habitant[] = [];
  for (const p0 of PNJ) {
    const p = { ...p0 };
    const r = occupants.get(p.maison) ?? 0; occupants.set(p.maison, r + 1);
    // Les anniversaires sont étalés dans l'année (personne ne meurt à la même minute).
    const naissance = -(p.age + hash(p.id.length * 5.1, p.id.charCodeAt(0) * 1.9 + p.id.charCodeAt(3)) * 0.99) * REGLAGES.vie.anneeEnJours;
    const parents = (p.parents ?? []).map((id) => PNJ.find((x) => x.id === id)?.role ?? '');
    const h = nouvelHabitant(p, pl, r, naissance, undefined, false, traitsDuDepart(p.id, p.age, p.role, parents));
    if (p.travail && !h.travail) introuvables.push(`${p.prenom} ${p.nom} : travail introuvable (${p.travail})`);
    if (p.role === 'noblesse' && !h.travail) introuvables.push(`${p.prenom} ${p.nom} : pas de siège`);
    habitants.push(h);
  }
  return habitants;
}

/** Le journalier sans place récolte à la main ce que le sol offre (la même table que le joueur : `RECOLTE_DU_SOL`, ce qui est à qui veut),
 *  **au plus près de chez lui, à pied** (décidé après les tests, déc. 2026 : les montagnes n'ont pas de bois ; la montagne peut cacher
 *  un endroit tout proche à vol d'oiseau) : parmi les endroits les plus proches, en des lieux différents, celui où l'on marche le moins. */
function travailDeJournalier(t: Terrain, nv: Navigation, pres: Pt): Travail | null {
  const ici = endroitsALaMain(t, nv).map((e) => ({ ...e, d: Math.hypot(e.p[0] - pres[0], e.p[1] - pres[1]) })).sort((u, v) => u.d - v.d);
  const candidats: typeof ici = [];
  for (const e of ici) {
    if (candidats.some((q) => Math.hypot(q.p[0] - e.p[0], q.p[1] - e.p[1]) < 4)) continue;
    candidats.push(e);
    if (candidats.length >= 6) break;
  }
  let best: (typeof ici)[number] | null = null, d = Infinity;
  for (const c of candidats) {
    const ch = trouverChemin(nv, pres, c.p);
    const l = ch ? ch.reduce((s, q, i) => s + (i ? Math.hypot(q[0] - ch[i - 1][0], q[1] - ch[i - 1][1]) : 0), 0) : Infinity;
    if (l < d) { d = l; best = c; }
  }
  best ??= candidats[0] ?? null;
  // (Une copie du point : la liste des endroits est partagée par toute l'île ; la sauvegarde ne doit pas y voir un lien entre deux journaliers.)
  return best ? { nom: `${OBJETS[best.quoi].nom}, à la main`, facon: 'lieu', points: [[best.p[0], best.p[1]]], recolte: best.quoi } : null;
}

/** Les endroits où l'on récolte à la main ce qui est à qui veut (où l'on peut se tenir), une fois pour toutes. */
const A_LA_MAIN = new WeakMap<Navigation, { p: Pt; quoi: IdObjet }[]>();
function endroitsALaMain(t: Terrain, nv: Navigation): { p: Pt; quoi: IdObjet }[] {
  let l = A_LA_MAIN.get(nv);
  if (l) return l;
  l = [];
  for (let j = 0; j < t.n; j += 2) for (let i = 0; i < t.n; i += 2) {
    const x = t.x0 + (i + 0.5) * t.tuile, y = t.y0 + (j + 0.5) * t.tuile, quoi = recolteDuSol(t, x, y, true);
    if (quoi && estPraticable(nv, x, y)) l.push({ p: [x, y], quoi });
  }
  A_LA_MAIN.set(nv, l);
  return l;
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

function rotation<T>(l: T[], r: number): T[] { if (!l.length) return l; const k = r % l.length; return [...l.slice(k), ...l.slice(0, k)]; }

const H = (h: number) => `${Math.floor(h)} h`;
const VERBES: Record<Facon, [string, string, Sorte]> = {
  lieu: ['travaille', '⚒', 'travail'], boutique: ['tient boutique', '⚒', 'comptoir'], tournee: ['fait sa tournée', '🚶', 'tournee'], sieger: ['siège', '👑', 'siege'],
};

/** La journée commune (S1), règle par règle. */
function journee(h: Habitant, heure: number): Intention {
  const p = h.p, tr = h.travail, il = p.genre === 'F' ? 'elle' : 'il';
  const ici = (sorte: Sorte, activite: string, bulle: string, raison: string, vers: Pt): Intention => ({ sorte, activite, bulle, raison, vers: [vers], tournee: false });
  const finTravail = p.role === 'tavernier' ? 23 : 22;
  // Quand il fait nuit · Alors dormir chez soi.
  if (heure >= finTravail || heure < 6) return ici('dort', 'dort', '💤', `Quand il est ${H(heure)} (la nuit) · Alors ${il} dort (${h.chezSoi})`, h.couchage);
  // Quand c'est le matin · Alors se lever et manger.
  if (heure < 7) return ici('leve', 'se lève', '🍞', `Quand il est ${H(heure)} (le réveil) · Alors ${il} se lève et mange chez soi`, h.couchage);
  // Quand c'est la louée · Si journalier · Alors aller à la taverne (décidé : 7 h-8 h).
  if (heure < 8 && (!tr || p.role === 'journalier')) return ici('louee', 'à la louée', '📋', `Quand il est 7 h (la louée) · Si ${il} n'a pas de place · Alors ${il} va à la taverne`, h.taverne);
  // Quand c'est midi · Si sa maison est proche · Alors manger chez soi · Sinon manger sur place.
  if (heure >= 12 && heure < 13 && tr) {
    const loin = Math.hypot(h.couchage[0] - tr.points[0][0], h.couchage[1] - tr.points[0][1]);
    if (loin < REGLAGES.journee.maisonProche) return ici('mange', 'mange', '🍲', `Quand il est midi · Si sa maison est proche · Alors ${il} rentre manger`, h.couchage);
    return { sorte: 'mange', activite: 'mange sur place', bulle: '🍲', raison: `Quand il est midi · Si sa maison est loin · Alors ${il} mange sur place (${tr.nom})`, vers: [], tournee: false };
  }
  // Quand c'est l'heure du travail · Si une place · Alors travailler, selon sa façon · Sinon chercher du travail.
  // (Celui qui tient le comptoir d'une boutique, ou son étal, reste jusqu'au soir : c'est là qu'on fait ses courses ; décidé après
  // les tests de la V2, avec la règle « on ne commerce qu'avec un stand tenu ».)
  const tientLeStand = !!tr && ((tr.lieu && h.poste?.lieu === tr.lieu && h.poste.i === 0) || (tr.facon === 'boutique' && !tr.lieu));
  if (heure < REGLAGES.journee.finTravail || (p.role === 'tavernier' && heure < finTravail) || (tientLeStand && heure < REGLAGES.journee.finBoutique)) {
    if (tr) {
      if (tr.tourneeDuMatin && heure < 12) return { sorte: 'cueille', activite: 'cueille en forêt', bulle: '🌿', raison: `Quand c'est le matin · Si ${il} est herboriste · Alors ${il} fait sa tournée en forêt`, vers: tr.tourneeDuMatin, tournee: true };
      if (tr.lieu) {
        const i = prendrePoste(h, tr.lieu);
        return i === 0
          ? { sorte: 'comptoir', activite: `tient boutique (${tr.nom})`, bulle: '⚒', raison: `Quand il est ${H(heure)} (le travail) · Si le comptoir est libre (${tr.nom}) · Alors ${il} tient boutique (${il} vend)`, vers: [tr.lieu.postes[0]], tournee: false }
          : { sorte: 'etabli', activite: `travaille à l'établi (${tr.nom})`, bulle: '🔨', raison: `Quand il est ${H(heure)} (le travail) · Si quelqu'un tient déjà le comptoir · Alors ${il} travaille à l'établi`, vers: [tr.lieu.postes[i]], tournee: false };
      }
      const [verbe, icone, sorte] = VERBES[tr.facon];
      return { sorte, activite: `${verbe} (${tr.nom})`, bulle: icone, raison: `Quand il est ${H(heure)} (le travail) · Si ${il} a une place (${tr.nom}) · Alors ${il} ${verbe}`, vers: tr.points, tournee: tr.facon === 'tournee' };
    }
    return ici('cherche', 'cherche du travail', '❔', `Quand il est ${H(heure)} (le travail) · Si ${il} n'a pas de place · Alors ${il} attend à la taverne`, h.taverne);
  }
  // Quand c'est le soir · Alors la taverne, le feu du camp, ou chez soi.
  return ici('soir', `le soir (${h.soiree.nom})`, h.soiree.point === h.couchage ? '🏠' : '🍺', `Quand il est ${H(heure)} (le soir) · Alors ${il} passe la soirée : ${h.soiree.nom}`, h.soiree.point);
}

/** Prendre un poste dans un lieu partagé : le comptoir s'il est libre (on y monte depuis l'établi), sinon le premier établi libre. */
function prendrePoste(h: Habitant, l: LieuDeTravail): number {
  if (h.poste && h.poste.lieu !== l) libererPoste(h);
  if (h.poste && (h.poste.i === 0 || l.tenus[0] !== null)) return h.poste.i;
  if (h.poste) libererPoste(h);
  let i = l.tenus.findIndex((x) => x === null);
  if (i < 0) i = l.postes.length - 1; // plus d'établi libre : on se serre au dernier
  else l.tenus[i] = h.p.id;
  h.poste = { lieu: l, i };
  return i;
}
/** Quitter son poste (on s'en va, on mange, on meurt). */
function libererPoste(h: Habitant): void {
  if (h.poste && h.poste.lieu.tenus[h.poste.i] === h.p.id) h.poste.lieu.tenus[h.poste.i] = null;
  h.poste = null;
}

/** Une commande de l'ardoise (une mission, v0.6) : pendant les heures de travail, récolter à la main, puis livrer. */
function intentionDeCommande(h: Habitant, heure: number): Intention | null {
  const c = h.vie.commande;
  if (!c || heure < 8 || heure >= REGLAGES.journee.finTravail) return null;
  const il = h.p.genre === 'F' ? 'elle' : 'il', nom = OBJETS[c.objet].nom;
  if (compter(h.fiche.sac, c.objet) >= c.n || compter(h.fiche.sac, c.objet) >= OBJETS[c.objet].pile * 2)
    return { sorte: 'livre', activite: `livre une commande (${c.nom})`, bulle: '📦', raison: `Quand ${il} a de quoi remplir sa commande · Alors ${il} va la livrer (${c.nom})`, vers: [c.vers], tournee: false };
  return { sorte: 'ramasse', activite: `ramasse ${nom} (commande)`, bulle: '🪓', raison: `Quand ${il} a pris une commande à la louée (${c.n} ${nom} pour ${c.nom}) · Alors ${il} va les récolter à la main`, vers: [c.ou], tournee: false };
}

/** Un chantier (V2) : pendant les heures de travail, on y va (on y travaille, on y rapporte les matières). */
function intentionDeChantier(h: Habitant, heure: number): Intention | null {
  const c = h.vie.chantier;
  if (!c || heure < 8 || heure >= REGLAGES.journee.finTravail) return null;
  const il = h.p.genre === 'F' ? 'elle' : 'il';
  return { sorte: 'chantier', activite: `travaille au chantier (${c.nom})`, bulle: '🔨', raison: `Quand ${il} a été embauché${h.p.genre === 'F' ? 'e' : ''} à la louée · Alors ${il} travaille au chantier (${c.nom}), payé${h.p.genre === 'F' ? 'e' : ''} à l'heure`, vers: [c.point], tournee: false };
}

/** Le cerveau : une réaction > une mission > la journée. (Réactions et missions arrivent avec la loi et l'ardoise.) */
function decider(h: Habitant, horloge: Horloge): Intention {
  const heure = (lireHeure(horloge).heure + decalageDe(h) + 24) % 24;
  // Assommé (v0.9) : il ne bouge plus jusqu'à ce qu'il revienne à lui.
  if (h.fiche.koJusqua !== null && horloge.t < h.fiche.koJusqua) return { sorte: 'assomme', activite: 'assommé', bulle: '💫', raison: `Quand on l'a assommé · Alors ${h.p.genre === 'F' ? 'elle' : 'il'} reste à terre`, vers: [], tournee: false };
  if (h.fiche.koJusqua !== null) { h.fiche.koJusqua = null; h.fiche.pv = Math.max(h.fiche.pv, Math.ceil(h.fiche.pvMax / 2)); }
  // Prisonnier de guerre : il reste au cachot de ceux qui l'ont pris (il n'en sort qu'à la paix, ou au bout de quelques jours).
  const pr = h.fiche.prisonnier;
  if (pr && horloge.t < pr.jusqua) return { sorte: 'prisonnier', activite: `est prisonnier (${pr.chez})`, bulle: '⛓', raison: `Quand on l'a pris dans un raid · Alors ${h.p.genre === 'F' ? 'elle' : 'il'} reste au cachot (${pr.chez})`, vers: [pr.ou], tournee: false };
  if (pr) { h.fiche.prisonnier = null; h.fiche.saufConduit = horloge.t + REGLAGES.dureeJournee / 4; }
  // Une réaction passe avant tout (décidé : réaction > mission > journée).
  const r = h.vie.reaction;
  if (r && horloge.t < r.jusqua) return r;
  if (r) h.vie.reaction = null;
  const m = h.vie.mission, mission = m && heure >= m.heures[0] && heure < m.heures[1] ? m : null;
  // Le devoir (une mission) passe avant ses courses, sauf quand la faim presse (après les tests de la V2 : un soldat ne quittait plus son raid pour vendre sa récolte).
  const course = intentionDeCourse(h), faim = h.fiche.faim < REGLAGES.economie.urgence;
  return (mission && !faim ? mission : course) ?? mission ?? intentionDeChantier(h, heure) ?? intentionDeCommande(h, heure) ?? journee(h, heure);
}

/** Où est celui qu'on suit (un habitant, le joueur, un monstre) ; null s'il n'est plus là. */
export type OuEst = (s: Suivi) => { x: number; y: number } | null;

/** Suivre quelqu'un (la seule façon de le faire) : tout près et sans mur entre eux, droit sur lui jusqu'à la distance voulue, en lui
 *  faisant face ; plus loin, un chemin, recalculé seulement s'il s'est éloigné du point visé (d'autant moins souvent qu'il est loin). */
function suivreQuelquun(h: Habitant, nv: Navigation, s: Suivi, p: { x: number; y: number }): void {
  if (suivreDePres(h, nv.t, p, s.pres)) { h.aCalculer = false; h.vise = [p.x, p.y]; return; }
  if (doitRecalculer(h.vise, p, h) || (!h.chemin.length && !h.aCalculer)) { h.vise = [p.x, p.y]; h.intention!.vers = [[p.x, p.y]]; h.etape = 0; h.aCalculer = true; }
}

/** Arrivé à un point : à moins de… ; ou au bout de son chemin vers ce point (aussi près qu'on peut y aller : le point est dans un mur,
 *  ou hors d'atteinte). C'est la marche qui le sait : pas besoin d'attendre « un moment » pour deviner qu'on n'ira pas plus loin. */
export function arriveA(h: Habitant, point: Pt, portee: number): boolean {
  if (Math.hypot(h.x - point[0], h.y - point[1]) < portee) return true;
  const but = h.intention?.vers.at(-1);
  return !h.chemin.length && !h.aCalculer && !!but && but[0] === point[0] && but[1] === point[1];
}

/** Personne ne se tient exactement sur quelqu'un (après les tests, déc. 2026 : plein de PNJ travaillaient au même point, on les
 *  confondait ; comme les postes des boutiques, mais partout) : arrivé, si quelqu'un se tient déjà là, on prend la première place libre
 *  autour (en commençant d'un côté propre à chacun). */
function placeLibre(h: Habitant, habitants: Habitant[], nv: Navigation): void {
  const J = REGLAGES.journee;
  const pris = (x: number, y: number) => habitants.some((o) => o !== h && !o.fiche.mort && !o.chemin.length && Math.hypot(o.x - x, o.y - y) < J.ecartPersonnes);
  if (!pris(h.x, h.y)) return;
  let k0 = 0; for (let i = 0; i < h.p.id.length; i++) k0 += h.p.id.charCodeAt(i);
  for (const r of J.placesAutour) for (let k = 0; k < 8; k++) {
    const a = ((k0 % 8) + k) * (Math.PI / 4), x = h.x + Math.cos(a) * r, y = h.y + Math.sin(a) * r;
    if (estPraticable(nv, x, y) && aVue(nv.t, h.x, h.y, x, y) && !pris(x, y)) { h.chemin = [[x, y]]; return; }
  }
}

/** La même chose à faire (on garde son chemin) : même code, même texte, et le même but (le même point, ou la même personne suivie). */
function memeIntention(a: Intention, b: Intention): boolean {
  if (a.sorte !== b.sorte || a.activite !== b.activite) return false;
  if (a.suit || b.suit) return !!a.suit && !!b.suit && a.suit.qui === b.suit.qui && a.suit.monstre === b.suit.monstre;
  return memesPoints(a.vers, b.vers);
}

/** Fait vivre les habitants pendant dt secondes de jeu. */
export function faireVivre(habitants: Habitant[], nv: Navigation, horloge: Horloge, dt: number, eco?: Economie, ouEst?: OuEst): void {
  let budget = REGLAGES.journee.cheminsParPas;
  for (const h of habitants) {
    if (h.fiche.mort) { if (h.poste) libererPoste(h); continue; }
    // Le marchand ruiné (plus un œuf, plus rien à vendre) devient journalier (décidé) : il récolte à la main.
    if (h.p.role === 'marchand' && h.travail?.facon === 'tournee' && h.fiche.bourse < REGLAGES.economie.marchandRuine && !h.fiche.sac.cases.some((c) => c && OBJETS[c.id].sorte !== 'nourriture')) {
      h.p = { ...h.p, role: 'journalier', travail: null };
      ajouterTrait(h.fiche.traits, 'a été ruiné');
      h.travail = travailDeJournalier(nv.t, nv, [h.x, h.y]);
      eco?.journal.push(`${h.p.prenom} ${h.p.nom}, ruiné, devient journalier`);
    }
    const it = decider(h, horloge);
    if (!h.intention || !memeIntention(h.intention, it)) {
      h.intention = it; h.etape = 0; h.pause = 0; h.chemin = []; h.aCalculer = it.vers.length > 0; h.vise = it.suit ? it.vers[0] ?? null : null;
    }
    h.intention.raison = it.raison;
    // Quelqu'un qu'on suit : la marche le suit (personne d'autre ne touche au chemin).
    const suivi = h.intention.suit, ou = suivi && ouEst ? ouEst(suivi) : null;
    if (suivi && ou) suivreQuelquun(h, nv, suivi, ou);
    if (h.poste && it.sorte !== 'comptoir' && it.sorte !== 'etabli') libererPoste(h);
    if (h.aCalculer && budget > 0) {
      budget--; h.aCalculer = false;
      h.chemin = trouverChemin(nv, [h.x, h.y], h.intention.vers[h.etape]) ?? [];
    }
    // La fatigue (la même règle que le joueur) : on se repose dans son lit, on se fatigue éveillé (plus au travail).
    const heures = dt / (REGLAGES.dureeJournee / 24), so = h.intention.sorte;
    if (so === 'dort' && !h.chemin.length && Math.hypot(h.x - h.couchage[0], h.y - h.couchage[1]) < REGLAGES.journee.loinDuBut) { h.fiche.lit = h.litSorte; reposer(h.fiche, heures); }
    else if (so !== 'assomme' && so !== 'prisonnier') fatiguer(h.fiche, heures, RECOLTER.has(so) || AU_TRAVAIL.has(so) || so === 'chantier');
    // Avancer le long du chemin (fatigué, moins vite) ; arrivé, une place à soi (personne ne se tient exactement sur quelqu'un).
    const x0 = h.x, y0 = h.y, enRoute = h.chemin.length > 0;
    avancerLeLong(h, nv.t, REGLAGES.vitesseMarchePnj * dt * effetFatigue(h.fiche) * effetFaim(h.fiche));
    if (enRoute && !h.chemin.length && !h.intention.suit) placeLibre(h, habitants, nv);
    h.regard = versOu(h.regard, h.x - x0, h.y - y0);
    // À son poste : au comptoir, on fait face à la porte (aux clients) ; à l'établi, à son ouvrage (dos à la porte).
    if (h.poste && !h.chemin.length) { const p = h.poste.lieu.porte, s = h.poste.i === 0 ? 1 : -1; h.regard = versOu(h.regard, s * (p[0] - h.x), s * (p[1] - h.y)); }
    // Personne ne reste planté loin de son but (après les tests, déc. 2026 : après un combat, un garde et un marchand restaient là) :
    // sans chemin, loin de là où l'on va, on le recalcule au bout d'un moment.
    const but = h.intention.vers[h.etape] ?? h.intention.vers[0];
    const plante = !h.chemin.length && !h.aCalculer && !!but && !h.intention.suit && Math.hypot(but[0] - h.x, but[1] - h.y) > REGLAGES.journee.loinDuBut;
    if (plante) { h.planteDepuis ??= horloge.t; if (horloge.t - h.planteDepuis > REGLAGES.journee.relance) { h.planteDepuis = undefined; h.aCalculer = true; } }
    else h.planteDepuis = undefined;
    // Une tournée : arrivé à un point, on s'y arrête un moment, puis on va au suivant.
    if (!plante && !h.chemin.length && !h.aCalculer && h.intention.tournee && h.intention.vers.length > 1) {
      // Le marchand itinérant, arrivé sur une place, commerce avec le marché.
      if (h.pause === 0 && eco && h.p.role === 'marchand') {
        commercer(eco, h);
        // Le marchand libre (décidé, déc. 2026) : il choisit son prochain marché par les prix (et rentre chez lui le soir).
        if (h.p.travail === 'les chemins' && h.travail) {
          const prochain = prochainMarche(eco, h, (a, b) => dureeEntre(nv, a, b), lireHeure(horloge).heure);
          // (Deux fois le même point : arrivé, il commerce et choisit de nouveau ; le matin, il repart de là où il voulait aller.)
          const vers: Pt = prochain ? pointPraticable(nv, prochain.point[0], prochain.point[1], 1) ?? prochain.point : [h.x, h.y];
          h.travail.points = [vers, vers];
        }
      }
      h.pause += dt;
      if (h.pause >= REGLAGES.journee.pauseTournee) {
        h.pause = 0; h.etape = (h.etape + 1) % h.intention.vers.length; h.aCalculer = true;
      }
    }
  }
}

function memesPoints(a: Pt[], b: Pt[]): boolean {
  return a.length === b.length && a.every((p, i) => p[0] === b[i][0] && p[1] === b[i][1]);
}
