// Les gestes du joueur (décidé, 24/12) : récolter, travailler au chantier ou à sa boutique, fabriquer, crocheter. Éveillé, le temps va
// toujours à la vitesse normale ; une barre va de 0 à 100 %, puis l'on a ce qu'on faisait. **Une seule source pour la durée** : le temps
// qu'il faudrait à un PNJ (la formule commune : le métier, l'outil, les traits, la fatigue), divisé par `REGLAGES.gestes.joueur`. Changer
// le rendement d'un métier, ou un outil, change donc les deux. Crocheter n'est pas un travail
// (aucun PNJ ne le fait) : c'est un mini-jeu, la serrure.
import { estBandit } from './capacites';
import type { IdObjet } from './objets';
import { ajouter, meilleurOutil, OBJETS, place } from './objets';
import { annoncer, type Monde } from './monde';
import { peiner } from './fiche';
import { heuresDeRecolte, metierPour, travailIci } from './joueur';
import { crime, temoins } from './loi';
import { prendreSaPart, transformer } from './economie';
import { pret, travaillerUneHeure } from './chantiers';
import { effetTrait, facteurTravail, nomTrait, pratiquer } from './traits';
import { REGLAGES } from './reglages';

export interface Geste {
  sorte: 'recolte' | 'chantier' | 'boutique' | 'fabrique' | 'crochete';
  /** La barre, de 0 à 1. */ fait: number;
  /** On le tient (E) : lâcher l'arrête. Sinon (fabriquer, depuis le carnet), il va au bout ; bouger l'arrête toujours. */ tenu: boolean;
  /** Ce qu'il a déjà donné (une bûche, une heure payée…), et comment le dire au-dessus de sa tête. */ gain: number; dit: string;
  /** Récolter : quoi ; le chantier, la boutique, la porte ; fabriquer : les matières (rendues si l'on s'arrête), le métier, l'objet. */
  id?: IdObjet; chantier?: number; boutique?: string; porte?: string;
  entrees?: Partial<Record<IdObjet, number>>; heures?: number;
  /** Crocheter : la serrure. */ serrure?: Serrure;
}
/** La serrure (le mini-jeu) : les goupilles déjà poussées, le temps du curseur, où est le bon cran (son début, de 0 à 1) ; quelqu'un l'a-t-il vu faire ? */
export interface Serrure { poussees: number; t: number; cran: number; vu: boolean }

const HEURE = () => REGLAGES.dureeJournee / 24;
type Forme = Pick<Geste, 'sorte' | 'id' | 'heures'>;

/** Combien d'heures de travail d'un PNJ demande une barre. */
function heuresDunPnj(m: Monde, g: Forme): number {
  switch (g.sorte) {
    case 'recolte': return heuresDeRecolte(m, g.id!);
    case 'fabrique': return g.heures!;
    default: return 1; // le chantier, la boutique : une heure de travail
  }
}
/** La durée d'une barre, en secondes (à la vitesse normale). */
export const secondesDuGeste = (m: Monde, g: Forme): number => (heuresDunPnj(m, g) * HEURE()) / REGLAGES.gestes.joueur;

/** Ce qu'une barre coûte de repos : l'effort (celui d'un PNJ qui ferait ce travail), et le temps qui passe. */
export const fatigueDuGeste = (m: Monde, g: Forme): number => { const F = REGLAGES.fatigue; return F.parHeure * ((F.enTravaillant - 1) * heuresDunPnj(m, g) + secondesDuGeste(m, g) / HEURE()); };

/** Ce qui empêche de travailler ici (le sac plein, le chantier qui attend ses matières) : null si rien. */
function empeche(m: Monde, g: Geste): string | null {
  if (g.sorte === 'recolte' && place(m.joueur.fiche.sac, g.id!) <= 0) return 'ton sac est plein';
  if (g.sorte === 'chantier') {
    const c = m.societe.chantiers.liste.find((x) => x.id === g.chantier);
    if (!c) return 'le chantier est fini';
    if (!pret(c)) return 'le chantier attend ses matières';
    if (c.boutique.caisse < REGLAGES.chantiers.paieHeure) return 'la caisse du chantier est vide : personne ne te paierait';
  }
  return null;
}

/** E, tenu, sur un lieu de récolte, un chantier, à son poste : on se met au travail. Rend ce qui l'empêche (rien : ''). */
export function commencerTravail(m: Monde): string {
  const w = travailIci(m), j = m.joueur;
  if (!w) return '';
  const g: Geste = { sorte: w.sorte, fait: w.sorte === 'recolte' ? j.entame?.[w.id] ?? 0 : 0, tenu: true, gain: 0, dit: '', ...(w.sorte === 'recolte' ? { id: w.id } : w.sorte === 'chantier' ? { chantier: w.c.id } : { boutique: w.b.id }) };
  const non = empeche(m, g);
  if (non) return `Impossible : ${non}.`;
  j.geste = g;
  return '';
}

/** À chaque pas (à la vitesse du monde) : la barre avance ; pleine, on a ce qu'on faisait, et elle repart (sauf fabriquer). */
export function avancerGeste(m: Monde, pas: number): void {
  const j = m.joueur, g = j.geste;
  if (!g) return;
  if (j.fiche.koJusqua !== null || j.fiche.mort || j.fiche.prisonnier || j.dort) { arreterGeste(m); return; }
  if (g.sorte === 'crochete') { avancerSerrure(m, g, pas); return; }
  const duree = secondesDuGeste(m, g);
  g.fait += pas / duree;
  // L'effort est celui du travail fait, pas du temps passé : la même règle que pour un PNJ, qui y met des heures.
  const heures = (pas / HEURE()) * REGLAGES.gestes.joueur;
  peiner(j.fiche, heures);
  const role = g.sorte === 'recolte' ? metierPour(m, g.id!) : g.sorte === 'boutique' ? j.place?.place.role : undefined;
  const gagne = role && pratiquer(j.fiche.traits, j.fiche.pratique, role, heures);
  if (gagne) annoncer(m, `Tu deviens ${nomTrait(gagne)} : ${effetTrait(gagne)}.`);
  while (j.geste === g && g.fait >= 1) { g.fait -= 1; finirUneBarre(m, g); }
  if (g.sorte === 'recolte') (j.entame ??= {})[g.id!] = g.fait; // on reprendra où l'on s'est arrêté
}

// ─── La serrure (le mini-jeu, 24/12) : un curseur va et vient ; E au bon cran pousse une goupille, à côté elle claque et la dernière retombe.
// Le monde continue autour : c'est au joueur de surveiller (décidé). Qui le voit faire le dénonce, à n'importe quel moment.

const nouveauCran = (m: Monde): number => m.societe.hasard() * (1 - REGLAGES.loi.serrure.cran);

/** Se mettre à crocheter la porte `ref`. */
export function commencerSerrure(m: Monde, ref: string): Geste {
  return m.joueur.geste = { sorte: 'crochete', fait: 0, tenu: false, gain: 0, dit: '', porte: ref, serrure: { poussees: 0, t: 0, cran: nouveauCran(m), vu: false } };
}

/** Où est le curseur, de 0 à 1 (il va, puis il revient). */
export function curseur(s: Serrure): number {
  const G = REGLAGES.loi.serrure.goupilles, u = (s.t / G[Math.min(s.poussees, G.length - 1)]) % 2;
  return u < 1 ? u : 2 - u;
}
export const auCran = (s: Serrure): boolean => { const c = curseur(s); return c >= s.cran && c <= s.cran + REGLAGES.loi.serrure.cran; };

/** Vu (ou, si ça claque, entendu à `bruit` unités) en train de crocheter : un crime, une seule fois par serrure. */
function surpris(m: Monde, s: Serrure, bruit: number): boolean {
  const j = m.joueur;
  if (s.vu || (!bruit && !temoins(m, [j.x, j.y], new Set(['joueur'])).some((h) => !estBandit(h.p)))) return false;
  const c = crime(m, 'joueur', 'vol', [j.x, j.y], undefined, bruit);
  if (c.vu) { s.vu = true; annoncer(m, `👁 ${c.temoin?.p.prenom ?? "Quelqu'un"} t'a ${bruit ? 'entendu' : 'vu'} crocheter la porte !`); }
  return c.vu;
}

function avancerSerrure(m: Monde, g: Geste, pas: number): void {
  const s = g.serrure;
  if (!s) { arreterGeste(m); return; } // (une partie sauvée pendant l'ancien geste)
  const avant = Math.floor(s.t * 2);
  s.t += pas;
  if (Math.floor(s.t * 2) !== avant) surpris(m, s, 0); // (deux regards par seconde)
}

/** E, pendant qu'on crochète : pousser la goupille. */
export function pousserGoupille(m: Monde): string {
  const j = m.joueur, g = j.geste, s = g?.serrure;
  if (!g || !s) return '';
  const n = REGLAGES.loi.serrure.goupilles.length;
  if (!auCran(s)) {
    s.poussees = Math.max(0, s.poussees - 1); s.t = 0; s.cran = nouveauCran(m); g.fait = s.poussees / n;
    surpris(m, s, REGLAGES.loi.crochet.bruit);
    return '🔊 Clac ! Raté : la goupille retombe.';
  }
  s.poussees++; s.t = 0; s.cran = nouveauCran(m); g.fait = s.poussees / n;
  if (s.poussees < n) return '';
  (j.crochetees ??= {})[g.porte!] = m.horloge.t + REGLAGES.loi.crochet.heures * HEURE(); j.geste = null;
  return '🔓 La serrure cède : la porte est ouverte pour un moment.';
}

function finirUneBarre(m: Monde, g: Geste): void {
  const j = m.joueur, fatigue = `  −${Math.max(1, Math.round(fatigueDuGeste(m, g)))} 💤`;
  const cesser = (pourquoi: string) => { const t = arreterGeste(m); annoncer(m, [t, pourquoi].filter(Boolean).join(' ')); };
  if (g.sorte === 'recolte') {
    ajouter(j.fiche.sac, g.id!, 1); g.gain++; g.dit = `+1 ${OBJETS[g.id!].icone}`;
  } else if (g.sorte === 'chantier') {
    const c = m.societe.chantiers.liste.find((x) => x.id === g.chantier);
    const refus = c ? travaillerUneHeure(c, j.fiche.traits, meilleurOutil(j.fiche.sac), j.fiche) : 'le chantier est fini';
    if (refus) { cesser(`Tu t'arrêtes : ${refus}.`); return; }
    g.gain++; g.dit = '+1 h 🔨';
  } else if (g.sorte === 'boutique') {
    // Une heure de travail, comme celle d'un collègue : on transforme, et elle compte dans sa part de la caisse.
    const b = m.economie.boutiques.find((x) => x.id === g.boutique);
    if (!b) { cesser("Tu n'y travailles plus."); return; }
    if (b.heures) b.heures.joueur = (b.heures.joueur ?? 0) + 1;
    transformer(m.economie, b, facteurTravail(j.fiche.traits, j.place?.place.role ?? ''));
    g.gain++; g.dit = '+1 h ⚒';
  } else if (g.sorte === 'fabrique') {
    ajouter(j.fiche.sac, g.id!, 1); g.gain++; g.dit = `+1 ${OBJETS[g.id!].icone}${fatigue}`; j.geste = null;
    annoncer(m, `Tu as fabriqué : ${OBJETS[g.id!].nom}.`);
    return;
  }
  g.dit += fatigue;
  const non = empeche(m, g);
  if (non) cesser(`Tu t'arrêtes : ${non}.`);
}

/** S'arrêter (on lâche E, on bouge, Échap, on tombe) : la récolte entamée reste entamée ; ses matières reviennent ; à la boutique, on prend
 *  sa part de la caisse ; la porte reste fermée. */
export function arreterGeste(m: Monde): string {
  const j = m.joueur, g = j.geste;
  j.geste = null;
  if (!g) return '';
  if (g.sorte === 'fabrique') { for (const [id, n] of Object.entries(g.entrees!)) ajouter(j.fiche.sac, id as IdObjet, n!); return 'Tu t’arrêtes : tu n’as rien fabriqué (tu gardes tes matières).'; }
  if (g.sorte === 'crochete') return 'Tu t’arrêtes de crocheter : la porte reste fermée.';
  if (g.sorte === 'boutique' && g.gain) {
    const b = m.economie.boutiques.find((x) => x.id === g.boutique);
    if (!b) return '';
    const h = b.heures?.joueur ?? 0, k = prendreSaPart(b, 'joueur', j.fiche);
    return `${h} heure${h > 1 ? 's' : ''} de travail à ${b.nom} : ta part de la caisse, +${k} 🥚${k ? '' : ' (la caisse est vide : il faut vendre)'}.`;
  }
  return '';
}

/** Ce que l'écran dit du geste en cours. */
export function texteGeste(g: Geste): string {
  if (g.serrure) return `🔓 goupille ${g.serrure.poussees + 1} sur ${REGLAGES.loi.serrure.goupilles.length} · E quand le curseur est dans le vert  ·  bouge pour t'arrêter`;
  const quoi = g.sorte === 'recolte' ? `⛏ tu récoltes (${OBJETS[g.id!].nom})` : g.sorte === 'chantier' ? '🔨 tu travailles au chantier' : g.sorte === 'boutique' ? '⚒ tu travailles avec tes collègues'
    : g.sorte === 'fabrique' ? `🔨 tu fabriques (${OBJETS[g.id!].nom})` : '🔓 tu crochètes la porte';
  return `${quoi} · ${Math.floor(g.fait * 100)} %  ·  ${g.tenu ? 'lâche E' : 'bouge'} pour t'arrêter`;
}
