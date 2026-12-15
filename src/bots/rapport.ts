// Faire jouer une route, puis en tirer les « ressentis » (à la première personne, comme un joueur qui raconte sa partie) et les bugs.
import { Bot } from './bot';
import { ROUTES } from './routes';
import { REGLAGES } from '../sim/reglages';

const J = REGLAGES.dureeJournee, H = J / 24;
/** Le rythme visé (vision.md) : sa maison en 2 h de jeu, chevalier en 6 h, roi en 10 h (en minutes réelles). */
const VISE: Record<string, number> = { 'une maison': 120, chevalier: 360, roi: 600 };

/** Jouer une route sur une île, au plus `jours` jours de jeu. `respirer` : rendre la main de temps en temps (les tests). */
export async function jouer(route: string, graine: number, jours: number, respirer: () => Promise<unknown> = async () => undefined, maxMinutes = 6): Promise<{ bot: Bot; erreur: string | null }> {
  const debutReel = Date.now();
  const r = ROUTES[route](), b = new Bot(route, graine);
  let erreur: string | null = null, jourVu = 0, sansEffet = 0;
  try {
    while (!b.fini && b.m.horloge.t < jours * J && !b.m.joueur.fiche.mort) {
      // (Une partie qui n'avance plus, côté machine : on l'arrête, en le notant — c'est souvent une boucle du joueur automatique.)
      if (Date.now() - debutReel > maxMinutes * 60_000) { b.noter('bug', `partie arrêtée : plus de ${maxMinutes} min de calcul (au ${b.jour}e jour ; dernière chose : ${b.notes.at(-1)?.texte ?? '—'})`); break; }
      const t = b.m.horloge.t;
      r.verifier(b);
      if (b.fini) break;
      r.jouer(b);
      r.verifier(b);
      // (Une décision qui ne fait rien passer : on laisse filer un peu, sinon la boucle tournerait sur place.)
      // (Une décision instantanée — manger — va bien ; plusieurs d'affilée, c'est que la boucle tourne sur place.)
      sansEffet = b.m.horloge.t === t ? sansEffet + 1 : 0;
      if (sansEffet >= 5) { sansEffet = 0; b.noter('bug', `une décision qui ne fait rien (le joueur automatique tourne sur place, à ${Math.floor(b.heure)} h ; avant : ${b.notes.filter((n) => n.sorte !== 'bug').at(-1)?.texte ?? '—'})`); b.attendreUnPeu(1); }
      if (b.jour !== jourVu) {
        jourVu = b.jour;
        const f = b.m.joueur.fiche;
        b.noter('geste', `— matin du jour ${b.jour} : ${f.bourse} œufs d'or, faim ${Math.round(f.faim)}, fatigue ${Math.round(f.fatigue)}, sac : ${f.sac.cases.filter((c) => c).map((c) => `${c!.n} ${c!.id}`).join(', ') || 'vide'}`);
        await respirer();
      }
    }
  } catch (e) {
    erreur = e instanceof Error ? `${e.message}\n${(e.stack ?? '').split('\n').slice(1, 4).join('\n')}` : String(e);
    b.noter('bug', `le jeu a planté : ${erreur.split('\n')[0]}`);
  }
  return { bot: b, erreur };
}

const minutes = (s: number) => Math.round(s / 60);
const jourEtHeure = (t: number) => `jour ${Math.floor(t / J) + 1}, ${Math.floor((t % J) / H)} h`;

/** Les ressentis d'un joueur automatique : ce qu'il a vécu, ce qui l'a aidé ou gêné. */
export function ressentis(b: Bot): string[] {
  const r = ROUTES[b.route](), L: string[] = [], M = b.mesures, jours = Math.max(1, b.m.horloge.t / J);
  for (const e of b.etapes) {
    const v = VISE[e.nom];
    L.push(`« ${e.nom} » au ${jourEtHeure(e.t)}, après ~${minutes(e.reel)} min de jeu${v ? (minutes(e.reel) > v * 1.5 ? ` — bien plus que les ~${v} min visées` : minutes(e.reel) < v * 0.5 ? ` — bien moins que les ~${v} min visées` : ` (visé : ~${v} min)`) : ''}.`);
  }
  const manque = r.etapes.filter((n) => !b.etapes.some((e) => e.nom === n));
  if (manque.length) L.push(`Je n'ai pas atteint : ${manque.map((n) => `« ${n} »`).join(', ')} (en ${Math.round(jours)} jours, ~${minutes(b.reel)} min de jeu).`);
  // Les longs moments où rien n'avance.
  const pts = [0, ...b.etapes.map((e) => e.t), b.m.horloge.t].sort((x, y) => x - y);
  const plusLong = Math.max(...pts.slice(1).map((t, i) => t - pts[i]));
  if (plusLong > 3 * J) L.push(`Pendant ${Math.round(plusLong / J)} jours d'affilée, rien n'a avancé.`);
  if (M.faim > jours / 2) L.push(`J'ai souvent eu faim (${M.faim} fois en ${Math.round(jours)} jours).`);
  const nuits = M.nuitsChezSoi + M.nuitsTaverne + M.nuitsParTerre;
  if (nuits && M.nuitsParTerre / nuits > 0.5) L.push(`J'ai dormi par terre ${M.nuitsParTerre} nuits sur ${nuits}.`);
  if (M.blocages) L.push(`Je suis resté coincé ${M.blocages} fois en marchant.`);
  if (M.arrestations) L.push(`Un garde m'a arrêté ${M.arrestations} fois.`);
  if (M.assomme) L.push(`J'ai été assommé ${M.assomme} fois.`);
  if (b.reel > 0 && M.marche / b.reel > 0.5) L.push(`J'ai passé ${Math.round((100 * M.marche) / b.reel)} % de mon temps à marcher.`);
  const agace = [...M.refus.entries()].sort((x, y) => y[1] - x[1]).slice(0, 4);
  if (agace.length) L.push(`Ce qui m'a le plus agacé : ${agace.map(([t, n]) => `« ${t} » (${n} fois)`).join(' ; ')}.`);
  if (b.m.joueur.fiche.mort) L.push('Je suis mort.');
  return L;
}

/** Le rapport d'une série de parties (en Markdown). */
export function rapport(parties: { bot: Bot; erreur: string | null }[], jours: number): string {
  const L: string[] = ['# Les joueurs automatiques : le rapport', '', `> Chaque route jouée sur plusieurs îles (au plus ${jours} jours de jeu), avec les mêmes gestes qu'un joueur. Les « ressentis » sont tirés de ce qui leur est arrivé ; les bugs, de ce qui ne devrait pas arriver.`, ''];
  L.push('## En bref', '', '| Route | Île | Étapes atteintes | Temps de jeu | Bugs |', '|---|---|---|---|---|');
  for (const { bot } of parties) {
    const r = ROUTES[bot.route]();
    L.push(`| ${r.nom} | ${bot.graine} | ${bot.etapes.length}/${r.etapes.length}${bot.fini ? ' ✅' : ''} | ~${minutes(bot.reel)} min (${Math.round(bot.m.horloge.t / J)} j) | ${bot.notes.filter((n) => n.sorte === 'bug').length} |`);
  }
  for (const { bot, erreur } of parties) {
    const r = ROUTES[bot.route]();
    L.push('', `## ${r.nom} (île ${bot.graine})`, '', '**Ressentis**', '', ...ressentis(bot).map((x) => `- ${x}`));
    const bugs = bot.notes.filter((n) => n.sorte === 'bug');
    if (bugs.length || erreur) {
      L.push('', '**Bugs**', '');
      const vus = new Map<string, number>();
      for (const n of bugs) { const k = n.texte.replace(/\(\d+\.\d ; \d+\.\d\)/g, '(x ; y)'); vus.set(k, (vus.get(k) ?? 0) + 1); }
      for (const [t, n] of vus) L.push(`- ${t}${n > 1 ? ` (${n} fois)` : ''}`);
      if (erreur) L.push('', '```', erreur, '```');
    }
    L.push('', '<details><summary>Le journal (les 60 dernières lignes)</summary>', '', ...bot.notes.slice(-60).map((n) => `- ${n.quand} · ${n.sorte === 'etape' ? '⭐ ' : n.sorte === 'bug' ? '🐞 ' : n.sorte === 'gene' ? '😕 ' : ''}${n.texte}`), '', '</details>');
  }
  return L.join('\n');
}
