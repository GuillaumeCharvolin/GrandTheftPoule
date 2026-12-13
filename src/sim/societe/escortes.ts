// L'escorte payée (décidé, déc. 2026) : les gardes restent en ville ; un marchand qui part chargé peut en payer un pour l'accompagner
// jusqu'au marché suivant. Le capitaine décide combien de ses gardes peuvent escorter à la fois. Le paiement se fait en main propre :
// le marchand l'engage au marché, attend qu'il le rejoigne, le paie, puis part, le garde sur ses talons. Une escorte fait renoncer
// le chef de bande (un garde proche de l'embuscade).
import { confier } from '../cerveau';
import { type Economie } from '../economie';
import { type Pt } from '../geo';
import { nom, present, librePourUneMission, type Habitant } from '../habitants';
import { OBJETS } from '../objets';
import { PRIX_BASE } from '../production';
import { REGLAGES } from '../reglages';
import { aVue } from '../vue';
import { lireHeure, type Horloge } from '../temps';
import { vivants, noter, type Societe } from './commun';

export interface Escorte { royaume: string; marchand: string; garde: string; vers: Pt; paye: boolean; depuis: number }

const gardesDe = (habitants: Habitant[], r: string) => vivants(habitants).filter((h) => h.p.role === 'garde' && (h.p.grade === 'garde' || h.p.grade === 'recrue') && h.p.royaume === r);
/** Combien de gardes peuvent escorter à la fois : ce que le capitaine a décidé (le joueur capitaine), sinon une part de la garde. */
export function escortesMax(soc: Societe, habitants: Habitant[], r: string): number {
  return soc.escortesDuCapitaine?.[r] ?? Math.floor(gardesDe(habitants, r).length * REGLAGES.escorte.partDeLaGarde);
}
/** Ce que porte le marchand : sa bourse et sa marchandise (au prix de base). */
function charge(h: Habitant): number {
  let v = h.fiche.bourse;
  for (const c of h.fiche.sac.cases) if (c && OBJETS[c.id].sorte !== 'nourriture') v += (PRIX_BASE[c.id] ?? 0) * c.n;
  return v;
}

export function avancerEscortes(soc: Societe, habitants: Habitant[], eco: Economie, horloge: Horloge): void {
  soc.escortes ??= [];
  const E = REGLAGES.escorte, heure = lireHeure(horloge).heure, t = horloge.t, uneHeure = REGLAGES.dureeJournee / 24;
  // 1. Les escortes en cours.
  for (const x of [...soc.escortes]) {
    const m = habitants.find((h) => h.p.id === x.marchand), g = habitants.find((h) => h.p.id === x.garde);
    const arrive = !!m && Math.hypot(m.x - x.vers[0], m.y - x.vers[1]) < 2;
    // (Un autre devoir l'a pris — l'escorte de l'intendant, un raid : l'escorte s'arrête.)
    const pris = !!g?.vie.mission && !g.vie.mission.escorte;
    const fin = !m || !g || pris || !present(m, t) || !present(g, t) || arrive || heure >= E.finDuJour || (!x.paye && t - x.depuis > uneHeure * E.heuresPourRejoindre);
    if (fin) {
      if (g && g.vie.mission?.escorte) g.vie.mission = null;
      if (m && m.vie.mission?.escorte) m.vie.mission = null;
      soc.escortes.splice(soc.escortes.indexOf(x), 1);
      if (m && g) noter(soc, horloge, x.paye ? `${nom(g)} a escorté ${nom(m)}${arrive ? " jusqu'au marché" : ''}` : `${nom(g)} n'a pas rejoint ${nom(m)} : pas d'escorte`);
      continue;
    }
    // Le garde rejoint, puis suit : tout près, il marche droit derrière lui, sans recalculer de chemin (après les tests, déc. 2026 :
    // un garde faisait des allers-retours très rapides) ; plus loin, il recalcule seulement si le marchand s'est éloigné.
    const dg = Math.hypot(g!.x - m!.x, g!.y - m!.y);
    if (g!.vie.mission?.escorte && !g!.vie.reaction && dg < 1.5 && aVue(soc.placeur.t, g!.x, g!.y, m!.x, m!.y)) {
      if (dg > 0.45) { const k = (dg - 0.35) / dg; g!.chemin = [[g!.x + (m!.x - g!.x) * k, g!.y + (m!.y - g!.y) * k]]; g!.aCalculer = false; } else g!.chemin = [];
    } else if (!g!.vie.mission || Math.hypot(g!.vie.mission.vers[0][0] - m!.x, g!.vie.mission.vers[0][1] - m!.y) > 1.5)
      g!.vie.mission = confier('escorte', [m!.x, m!.y], [0, 24], { activite: `escorte ${m!.p.prenom} (marchand)`, bulle: '🛡',
        raison: `Quand un marchand part chargé · Si ${m!.p.prenom} l'a payé · Alors ${g!.p.genre === 'F' ? 'elle' : 'il'} l'escorte jusqu'au marché` }, { escorte: true });
    // En main propre : le marchand paie quand le garde est à côté de lui.
    if (!x.paye && Math.hypot(g!.x - m!.x, g!.y - m!.y) < 1.5) {
      const k = Math.min(E.prix, m!.fiche.bourse); m!.fiche.bourse -= k; g!.fiche.bourse += k; x.paye = true;
      if (m!.vie.mission?.escorte) m!.vie.mission = null; // il reprend la route
    }
  }
  // 2. Au marché, avant de repartir chargé, le marchand libre cherche un garde (avant le soir).
  if (heure >= E.finDuJour - 2) return;
  for (const m of vivants(habitants)) {
    if (m.p.role !== 'marchand' || m.p.travail !== 'les chemins' || !m.intention?.tournee || !librePourUneMission(m, t) || soc.escortes.some((x) => x.marchand === m.p.id)) continue;
    // Il vient de choisir son prochain marché et s'en va : il est encore sur la place.
    if (!eco.boutiques.some((b) => b.marche && Math.hypot(b.point[0] - m.x, b.point[1] - m.y) < E.auMarche)) continue;
    const vers = m.intention.vers[m.etape];
    if (!vers || Math.hypot(m.x - vers[0], m.y - vers[1]) < E.trajetMin || m.fiche.bourse < E.prix + REGLAGES.economie.journee || charge(m) < E.chargeMin) continue;
    // Un garde libre à portée de voix, d'un royaume où il reste des escortes possibles (le capitaine l'a décidé).
    const g = vivants(habitants).filter((h) => h.p.role === 'garde' && (h.p.grade === 'garde' || h.p.grade === 'recrue') && librePourUneMission(h, t)
      && Math.hypot(h.x - m.x, h.y - m.y) < E.portee && soc.escortes!.filter((x) => x.royaume === h.p.royaume).length < escortesMax(soc, habitants, h.p.royaume))
      .sort((a, b) => Math.hypot(a.x - m.x, a.y - m.y) - Math.hypot(b.x - m.x, b.y - m.y))[0];
    if (!g) continue;
    soc.escortes.push({ royaume: g.p.royaume, marchand: m.p.id, garde: g.p.id, vers: [vers[0], vers[1]], paye: false, depuis: t });
    m.vie.mission = confier('attendEscorte', [m.x, m.y], [0, 24], { activite: 'attend son escorte', bulle: '⏳',
      raison: `Quand ${m.p.genre === 'F' ? 'elle' : 'il'} repart chargé${m.p.genre === 'F' ? 'e' : ''} · Si un garde peut l'escorter · Alors ${m.p.genre === 'F' ? 'elle' : 'il'} l'engage et l'attend` }, { escorte: true });
    noter(soc, horloge, `${nom(m)} engage ${nom(g)} pour l'escorter (${E.prix} œufs d'or)`);
  }
}
