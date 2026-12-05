// Les chantiers (v0.8, S5, S14) : une quantité de travail et de matières (décidé). Le constructeur des montagnes se déplace ;
// ce qui manque au marché s'écrit sur l'ardoise (les « grandes commandes »). Qui paie : le propriétaire qui agrandit sa maison
// avec son épargne, ou le roi, quand le trésor déborde (décidé : selon ce qui manque ; construire crée des places).
import type { Boutique, Economie } from './economie';
import { prixVente } from './economie';
import type { Pt } from './geo';
import type { Habitant } from './habitants';
import { OBJETS, type IdObjet } from './objets';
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
  /** Ce qu'il reste à fournir et à faire. */
  matieres: Partial<Record<IdObjet, number>>; heures: number;
  /** Le payeur : « roi:plaines » (le trésor), ou l'id d'un habitant. */
  payeur: string;
  point: Pt;
  /** Le chantier tient sa caisse et son stock comme une boutique (on peut y livrer une commande de l'ardoise). */
  boutique: Boutique;
  constructeur: string | null;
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

/** Son budget : les matières au prix du marché, le travail du constructeur, et une marge. */
export function budgetDe(eco: Economie, royaume: string, b: { matieres: Partial<Record<IdObjet, number>>; heures: number }): number {
  const marche = eco.boutiques.find((x) => x.marche && x.royaume === royaume) ?? eco.boutiques.find((x) => x.marche)!;
  const mat = Object.entries(b.matieres).reduce((s, [id, n]) => s + prixVente(eco, marche, id as IdObjet) * n!, 0);
  return Math.ceil((mat + b.heures * C.paieHeure) * C.marge);
}

/** Ouvrir un chantier : le payeur met le budget dans sa caisse. */
export function ouvrir(ch: Chantiers, eco: Economie, horloge: Horloge, c: Omit<Chantier, 'id' | 'boutique' | 'constructeur' | 'ouvertLe' | 'matieres' | 'heures'> & { stade?: number }, budget: number): Chantier {
  const id = ch.prochain++, b = besoinDe(c.sorte, c.stade);
  const boutique: Boutique = { id: `chantier_${id}`, nom: `le chantier (${c.nom})`, royaume: c.royaume as Boutique['royaume'], point: c.point, stock: {}, caisse: budget, achete: Object.keys(b.matieres) as IdObjet[], vend: [], recettes: [], marche: false, tenanciers: [] };
  const x: Chantier = { ...c, id, matieres: b.matieres, heures: b.heures, boutique, constructeur: null, ouvertLe: lireHeure(horloge).jour };
  ch.liste.push(x); eco.annexes.push(boutique);
  noter(ch, horloge, `chantier ouvert : ${c.nom} (${c.royaume}), payé par ${c.payeur.startsWith('roi:') ? 'le trésor' : 'son propriétaire'} : ${budget} œufs`);
  return x;
}

/** Chaque heure : les matières (achetées au marché, sinon demandées sur l'ardoise), le constructeur, le travail. */
export function avancerChantiers(ch: Chantiers, eco: Economie, habitants: Habitant[], _horloge: Horloge, h24: number, finir: (c: Chantier) => void): void {
  for (const c of [...ch.liste]) {
    const b = c.boutique;
    // Les matières : ce qui a été livré sert d'abord ; puis le marché du royaume ; sinon, une commande sur l'ardoise.
    for (const [k, n] of Object.entries(c.matieres) as [IdObjet, number][]) {
      if (n <= 0) continue;
      const servi = Math.min(n, b.stock[k] ?? 0);
      if (servi) { b.stock[k] = (b.stock[k] ?? 0) - servi; c.matieres[k] = n - servi; }
      const reste = c.matieres[k]!;
      if (reste <= 0) continue;
      // Le marché du royaume d'abord ; sinon, celui qui en a le plus (provisoire : le constructeur l'apporte).
      const marches = eco.boutiques.filter((x) => x.marche && x.royaume !== 'hors');
      const marche = (marches.find((x) => x.royaume === c.royaume && (x.stock[k] ?? 0) > 0)) ?? marches.sort((x, y) => (y.stock[k] ?? 0) - (x.stock[k] ?? 0))[0];
      if (marche) {
        const prix = prixVente(eco, marche, k), m = Math.min(reste, marche.stock[k] ?? 0, Math.floor(b.caisse / Math.max(1, prix)));
        if (m > 0) { marche.stock[k]! -= m; b.caisse -= m * prix; marche.caisse += m * prix; c.matieres[k] = reste - m; }
      }
      if ((c.matieres[k] ?? 0) > 0) eco.besoins.push({ boutique: b, objet: k });
    }
    // Le constructeur (décidé : il se déplace) : le premier libre vient ; quand les matières sont là, il travaille.
    const pret = Object.values(c.matieres).every((n) => (n ?? 0) <= 0);
    let cons = habitants.find((h) => h.p.id === c.constructeur && !h.eco.mort && h.p.role === 'constructeur');
    if (!cons && pret) {
      const libres = habitants.filter((h) => !h.eco.mort && h.p.role === 'constructeur' && !ch.liste.some((x) => x.constructeur === h.p.id));
      libres.sort((x, y) => Math.hypot(x.x - c.point[0], x.y - c.point[1]) - Math.hypot(y.x - c.point[0], y.y - c.point[1]));
      cons = libres[0];
      if (cons) c.constructeur = cons.p.id;
    }
    if (cons) {
      cons.vie.mission = {
        activite: `travaille au chantier (${c.nom})`, bulle: '🔨', vers: [c.point], tournee: false, heures: [8, REGLAGES.journee.finTravail],
        raison: `Quand un chantier attend · Si ${cons.p.genre === 'F' ? 'elle' : 'il'} est constructeur et libre · Alors ${cons.p.genre === 'F' ? 'elle' : 'il'} y va (${c.nom})`,
      };
      if (h24 >= 8 && h24 < REGLAGES.journee.finTravail && Math.hypot(cons.x - c.point[0], cons.y - c.point[1]) < 1.5) {
        c.heures -= facteurTravail(cons.vie.traits, 'constructeur');
        const paie = Math.min(C.paieHeure, b.caisse); b.caisse -= paie; cons.eco.bourse += paie;
      }
    }
    if (pret && c.heures <= 0) {
      if (cons) cons.vie.mission = null;
      ch.liste.splice(ch.liste.indexOf(c), 1); ch.finis++;
      eco.annexes.splice(eco.annexes.indexOf(c.boutique), 1);
      finir(c);
    }
  }
}

/** Faut-il agrandir sa maison ? (le propriétaire, avec son épargne ; décidé : « épargner, améliorer sa maison ») */
export const veutAgrandir = (h: Habitant, budget: number): boolean => {
  if (aLeTrait(h.vie.traits, 'dépensier')) return h.eco.bourse >= budget * 2.5;
  return h.eco.bourse >= budget + REGLAGES.economie.paie * (aLeTrait(h.vie.traits, 'économe') ? 2 : 5);
};

export function noter(ch: Chantiers, horloge: Horloge, texte: string): void {
  ch.journal.push(`jour ${lireHeure(horloge).jour} : ${texte}`);
  if (ch.journal.length > 300) ch.journal.splice(0, ch.journal.length - 300);
}

export const texteMatieres = (m: Partial<Record<IdObjet, number>>): string => Object.entries(m).filter(([, n]) => (n ?? 0) > 0).map(([id, n]) => `${n} ${OBJETS[id as IdObjet].nom}`).join(', ');
