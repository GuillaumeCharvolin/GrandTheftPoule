// Les chantiers : une quantité de travail et de matières (décidé). Qui paie : le propriétaire qui agrandit sa
// maison avec son épargne, ou le roi, quand le trésor déborde (décidé : selon ce qui manque ; construire crée des places).
// V2 (décidé après les tests de la V1) : plus de constructeur. Le chantier embauche des journaliers à la louée, les paie à l'heure,
// sur place, avec sa caisse ; on va plus vite avec un meilleur outil. Ses ouvriers vont acheter les matières au marché du
// royaume avec l'argent de la caisse et les rapportent ; ce que personne ne vend dans le royaume s'écrit sur l'ardoise.
import { pronom } from './mots';
import { ROYAUMES_DE_LA_CARTE } from './lieux';
import { effetFatigue } from './fiche';
import type { Boutique, Economie } from './economie';
import { prixVente, venteDans } from './economie';
import type { Pt } from './geo';
import { present } from './presence';
import type { Habitant } from './habitants';
import { compter, OBJETS, retirer, type IdObjet } from './objets';
import { REGLAGES } from './reglages';
import type { Horloge } from './temps';
import { lireHeure } from './temps';
import { a as aLeTrait, facteurTravail } from './traits';

const C = REGLAGES.chantiers;

export interface Chantier {
  id: number; royaume: string; sorte: 'agrandir' | 'place' | 'ouvrage';
  nom: string;
  /** La maison à agrandir, ou la place à créer (son rôle et son lieu de travail). */
  maison?: string; role?: string; travail?: string | null;
  /** Un lieu de travail à réparer (cassé par un raid). */
  lieu?: string;
  /** Ce qu'il reste à fournir et à faire. */
  matieres: Partial<Record<IdObjet, number>>; heures: number;
  /** Le payeur : « roi:plaines » (le trésor), ou l'id d'un habitant. */
  payeur: string;
  point: Pt;
  /** Le chantier tient sa caisse et son stock comme une boutique (on peut y livrer une commande de l'ardoise). */
  boutique: Boutique;
  ouvertLe: number;
}
export interface Chantiers { liste: Chantier[]; prochain: number; finis: number; journal: string[] }
export const nouveauxChantiers = (): Chantiers => ({ liste: [], prochain: 1, finis: 0, journal: [] });

/** Ce que coûte un chantier (matières et heures). */
export function besoinDe(sorte: 'agrandir' | 'place' | 'ouvrage', stade = 1): { matieres: Partial<Record<IdObjet, number>>; heures: number } {
  if (sorte === 'place') return { matieres: { ...C.place.matieres }, heures: C.place.heures };
  if (sorte === 'ouvrage') return { matieres: { ...C.ouvrage.matieres }, heures: C.ouvrage.heures };
  const a = stade >= 2 ? C.agrandir3 : C.agrandir2;
  return { matieres: { ...a.matieres }, heures: a.heures };
}

/** Son budget : les matières au prix du royaume avec une marge, et les heures de travail payées aux ouvriers. */
export function budgetDe(eco: Economie, royaume: string, b: { matieres: Partial<Record<IdObjet, number>>; heures: number }): number {
  const r = (royaume in eco.prix ? royaume : ROYAUMES_DE_LA_CARTE[0]) as Boutique['royaume'];
  const mat = Object.entries(b.matieres).reduce((s, [id, n]) => s + venteDans(eco, r, id as IdObjet) * n!, 0);
  // Les heures : comptées à la main (le plus lent), pour que la caisse suffise même sans outil.
  return Math.ceil(mat * C.marge + (b.heures / REGLAGES.economie.palier[0]) * C.paieHeure);
}

/** Ouvrir un chantier : le payeur met le budget dans sa caisse. */
export function ouvrir(ch: Chantiers, eco: Economie, horloge: Horloge, c: Omit<Chantier, 'id' | 'boutique' | 'ouvertLe' | 'matieres' | 'heures'> & { stade?: number }, budget: number): Chantier {
  const id = ch.prochain++, b = besoinDe(c.sorte, c.stade);
  const boutique: Boutique = { id: `chantier_${id}`, nom: `le chantier (${c.nom})`, royaume: c.royaume as Boutique['royaume'], point: c.point, stock: {}, caisse: budget, achete: Object.keys(b.matieres) as IdObjet[], vend: [], recettes: [], marche: false, tenanciers: [] };
  const x: Chantier = { ...c, id, matieres: b.matieres, heures: b.heures, boutique, ouvertLe: lireHeure(horloge).jour };
  ch.liste.push(x); eco.annexes.push(boutique);
  noter(ch, horloge, `chantier ouvert : ${c.nom} (${c.royaume}), payé par ${c.payeur.startsWith('roi:') ? 'le trésor' : 'son propriétaire'} : ${budget} œufs d'or`);
  return x;
}

/** Ce qui manque encore (une fois compté ce qui est déjà sur place). */
export const manque = (c: Chantier): [IdObjet, number][] =>
  (Object.entries(c.matieres) as [IdObjet, number][]).map(([k, n]): [IdObjet, number] => [k, n - (c.boutique.stock[k] ?? 0)]).filter(([, n]) => n > 0);
/** Les matières sont là : on peut travailler. */
export const pret = (c: Chantier): boolean => Object.values(c.matieres).every((n) => (n ?? 0) <= 0);
/** Où acheter une matière dans le royaume (le marché, ou une boutique qui en vend). */
const sourceDe = (eco: Economie, c: Chantier, k: IdObjet): Boutique | undefined =>
  eco.boutiques.filter((b) => b.royaume === c.royaume && (b.marche || b.vend.includes(k)) && (b.stock[k] ?? 0) > 0 && (!b.etalDuJoueur || b.joueurAuTravail))
    .sort((a, b) => Math.hypot(a.point[0] - c.point[0], a.point[1] - c.point[1]) - Math.hypot(b.point[0] - c.point[0], b.point[1] - c.point[1]))[0];
/** Ses ouvriers (embauchés à la louée, jusqu'à ce qu'il soit fini). */
export const ouvriersDe = (c: Chantier, habitants: Habitant[]): Habitant[] => habitants.filter((h) => h.vie.chantier?.id === c.id && !h.fiche.mort);
/** Combien d'ouvriers il cherche : tous quand les matières sont là, un seul (pour aller les chercher) quand elles s'achètent dans le royaume. */
export function bras(eco: Economie, c: Chantier): number {
  if (pret(c)) return Math.max(1, Math.min(C.ouvriers, Math.ceil(c.heures / 10)));
  return manque(c).some(([k]) => sourceDe(eco, c, k)) ? 1 : 0;
}
/** La vitesse d'un ouvrier : ses traits, et son outil (à la main, on va moins vite). */
export const vitesse = (traits: string[], palier: number): number => facteurTravail(traits, 'journalier') * REGLAGES.economie.palier[palier];

/** La louée : le chantier embauche parmi les journaliers présents (le plus outillé d'abord). Rend ceux qu'il a pris. */
/** Décidé (comme pour une place) : le chantier, payé à l'heure, rapporte plus qu'une commande à la main ; celui qui en a une la lâche
 *  (`lacher` : elle revient libre sur l'ardoise). */
export function embaucher(ch: Chantiers, eco: Economie, habitants: Habitant[], royaume: string, presents: Habitant[], lacher: (h: Habitant) => void): { h: Habitant; c: Chantier }[] {
  const pris: { h: Habitant; c: Chantier }[] = [];
  for (const c of ch.liste.filter((x) => x.royaume === royaume)) {
    let place = bras(eco, c) - ouvriersDe(c, habitants).length;
    if (place <= 0 || c.boutique.caisse < C.paieHeure) continue;
    const libres = presents.filter((h) => !h.vie.chantier).sort((a, b) => b.eco.outil.palier - a.eco.outil.palier);
    for (const h of libres) {
      if (place-- <= 0) break;
      if (h.vie.commande) lacher(h);
      h.vie.chantier = { id: c.id, point: c.point, nom: c.nom, porte: 0, rapporte: {} };
      pris.push({ h, c });
    }
  }
  return pris;
}

/** Chaque heure : les matières (rapportées par les ouvriers, sinon demandées sur l'ardoise), le travail, la paie. */
export function avancerChantiers(ch: Chantiers, eco: Economie, habitants: Habitant[], horloge: Horloge, h24: number, finir: (c: Chantier) => void): void {
  for (const c of [...ch.liste]) {
    const b = c.boutique, ouvriers = ouvriersDe(c, habitants);
    const ici = (h: Habitant) => present(h, horloge.t) && Math.hypot(h.x - c.point[0], h.y - c.point[1]) < REGLAGES.portees.surPlace;
    /** Ceux qui travaillent encore ici (un ouvrier qui a trouvé une place entre-temps ne fait que rapporter ce qu'il portait). */
    const aLOuvrage = () => ouvriers.filter((x) => x.vie.chantier?.id === c.id && x.p.role === 'journalier' && ici(x) && !x.eco.course);
    // Arrivé au chantier, l'ouvrier pose ce qu'il a rapporté, et rend ce qui reste de l'argent qu'il a pris.
    for (const h of ouvriers.filter(ici)) {
      const v = h.vie.chantier!;
      for (const [k, n] of Object.entries(v.rapporte) as [IdObjet, number][]) { const m = Math.min(n, compter(h.fiche.sac, k)); if (m > 0) { retirer(h.fiche.sac, k, m); b.stock[k] = (b.stock[k] ?? 0) + m; } delete v.rapporte[k]; }
      if (v.porte > 0 && !h.eco.course) { b.caisse += v.porte; v.porte = 0; }
      // Il a trouvé une place entre-temps : ce qu'il portait est rendu, le chantier le libère.
      if (h.p.role !== 'journalier' && v.porte === 0) h.vie.chantier = null;
    }
    // Ce qui est sur place sert.
    for (const [k, n] of Object.entries(c.matieres) as [IdObjet, number][]) {
      const servi = Math.min(n, b.stock[k] ?? 0);
      if (servi > 0) { b.stock[k] = (b.stock[k] ?? 0) - servi; c.matieres[k] = n - servi; }
    }
    // Ce qui manque : un ouvrier va l'acheter dans le royaume avec l'argent de la caisse ; si personne n'en vend, une commande sur l'ardoise.
    for (const [k, n] of manque(c)) {
      const source = sourceDe(eco, c, k);
      if (!source) { eco.besoins.push({ boutique: b, objet: k }); continue; }
      const h = aLOuvrage().find((x) => x.vie.chantier!.porte === 0);
      if (!h || h24 < 8 || h24 >= REGLAGES.journee.finTravail - 1) continue;
      const v = h.vie.chantier!, il = pronom(h.p);
      v.porte = Math.min(b.caisse, Math.ceil(prixVente(eco, source, k) * n * 1.2)); b.caisse -= v.porte;
      h.eco.course = { but: 'materiaux', boutique: source, quoi: [k], combien: n, activite: `va chercher ${OBJETS[k].nom} pour le chantier (${source.nom})`,
        raison: `Quand le chantier (${c.nom}) manque de ${OBJETS[k].nom} · Si ${source.nom} en vend · Alors ${il} prend l'argent dans la caisse et va en acheter` };
      h.eco.courseDepuis = horloge.t;
    }
    // Le travail : de 8 h à la fin de la journée, sur place, quand les matières sont là ; payé à l'heure par la caisse.
    if (pret(c) && h24 >= 8 && h24 < REGLAGES.journee.finTravail) for (const h of aLOuvrage()) {
      if (b.caisse < C.paieHeure || c.heures <= 0) break;
      c.heures -= vitesse(h.fiche.traits, h.eco.outil.palier) * effetFatigue(h.fiche);
      if (h.eco.outil.palier > 0) { h.eco.outil.usure -= 1; if (h.eco.outil.usure <= 0) h.eco.outil = { palier: 0, usure: 0 }; }
      b.caisse -= C.paieHeure; h.fiche.bourse += C.paieHeure; h.eco.gagne += C.paieHeure;
    }
    if (pret(c) && c.heures <= 0) {
      for (const h of habitants) if (h.vie.chantier?.id === c.id) { b.caisse += h.vie.chantier.porte; h.vie.chantier = null; }
      ch.liste.splice(ch.liste.indexOf(c), 1); ch.finis++;
      eco.annexes.splice(eco.annexes.indexOf(c.boutique), 1);
      finir(c);
    }
  }
}

/** Le joueur travaille au chantier (tant qu'il tient E) : à chaque heure faite, la caisse le paie, sur place. Rend un message, ou null. */
export function travaillerUneHeure(c: Chantier, traits: string[], palier: number, bourse: { bourse: number }): string | null {
  if (!pret(c)) return `le chantier attend ses matières (${manque(c).map(([k, n]) => `${n} ${OBJETS[k].nom}`).join(', ')})`;
  if (c.boutique.caisse < C.paieHeure) return "la caisse du chantier est vide : personne ne te paierait";
  c.heures -= vitesse(traits, palier);
  c.boutique.caisse -= C.paieHeure; bourse.bourse += C.paieHeure;
  return null;
}

/** Faut-il agrandir sa maison ? (le propriétaire, avec son épargne ; décidé : « épargner, améliorer sa maison ») */
export const veutAgrandir = (h: Habitant, budget: number): boolean => {
  if (aLeTrait(h.fiche.traits, 'dépensier')) return h.fiche.bourse >= budget * 2.5;
  return h.fiche.bourse >= budget + REGLAGES.economie.paie * (aLeTrait(h.fiche.traits, 'économe') ? 2 : 5);
};

export function noter(ch: Chantiers, horloge: Horloge, texte: string): void {
  ch.journal.push(`jour ${lireHeure(horloge).jour} : ${texte}`);
  if (ch.journal.length > 300) ch.journal.splice(0, ch.journal.length - 300);
}

