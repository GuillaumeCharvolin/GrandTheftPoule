// Où est-on ? Le nom de l'endroit (pour le bandeau en haut de l'écran), et le royaume où l'on est.
// Une seule règle (décidé, déc. 2026) : la plus petite région nommée ou zone nommée qui contient le point (une forêt dans un royaume,
// un hameau dans un royaume, un camp dans la montagne…). Les camps ne se révèlent que de près : leur région est petite.
import { CARTE } from './donnees';
import { inPoly, lisser, type Pt } from './geo';
import { aireDe, regionsDe } from './regions';

export interface Endroit { nom: string; royaume?: string }

// ─── Les lieux d'un royaume, tirés de la carte (le tronc commun, étape 5) ───
// Une règle générale plutôt qu'une table par royaume : le siège d'un royaume est le château, le palais ou la salle du trône de sa région ;
// sa caserne, sa caserne ou sa capitainerie ; sa taverne, sa taverne ou son auberge. Ajouter un royaume, c'est le dessiner sur la carte.
const REGIONS = regionsDe(CARTE);
const SIEGE = new Set(['chateau', 'palais', 'trone']), CASERNE = new Set(['caserne', 'capitainerie']), TAVERNE = new Set(['taverne', 'auberge']);
const aQui = (b: { x: number; y: number }): string | undefined => REGIONS.proprietaire([b.x, b.y])?.appartient;
/** Les royaumes : les régions qui ont un siège, dans l'ordre de la carte. */
export const ROYAUMES_DE_LA_CARTE: readonly string[] = CARTE.regions.map((r) => r.appartient).filter((a): a is string => !!a && CARTE.batiments.some((b) => SIEGE.has(b.type) && aQui(b) === a));
const ROYAUMES = new Set(ROYAUMES_DE_LA_CARTE);
/** Les camps de bandits : ceux qui ont un feu de camp (le feu porte le nom du camp), dans l'ordre de la carte. */
export const CAMPS_DE_LA_CARTE: readonly string[] = [...new Set(CARTE.batiments.filter((b) => b.type === 'feu' && b.ref).map((b) => b.ref!))];
/** Le nom d'un camp (celui de sa région sur la carte). */
export const nomDuCamp = (camp: string): string => CARTE.regions.find((r) => r.appartient === camp)?.nom ?? camp;
/** Le comptoir de la guilde : un lieu neutre, sans roi (ni impôt, ni trésor, ni garde payée) ; les bandits y commercent. Ses gens
 *  ont pour royaume « hors ». */
export const COMPTOIR = 'hors';
/** Ce royaume a-t-il un roi (un siège, un trésor, l'impôt) ? Le comptoir, non. */
export const aUnRoi = (royaume: string): boolean => ROYAUMES.has(royaume);
/** La région d'un royaume, tel que les habitants le nomment (« hors » : le comptoir de la guilde, qui n'a pas de roi). */
export const regionDu = (royaume: string): string => (royaume === 'hors' ? 'comptoir' : royaume);
const batimentDe = (sortes: Set<string>, royaume: string): string | undefined => CARTE.batiments.find((b) => sortes.has(b.type) && aQui(b) === regionDu(royaume))?.ref;
/** Le siège d'un royaume (le roi y siège ; le trésor y est). */
export const siegeDe = (royaume: string): string | undefined => batimentDe(SIEGE, royaume);
/** La caserne d'un royaume (le capitaine, le cachot, l'armurerie). */
export const caserneDe = (royaume: string): string | undefined => batimentDe(CASERNE, royaume);
/** La taverne d'un royaume (la louée, les lits ; l'auberge du comptoir). */
export const taverneDe = (royaume: string): string | undefined => batimentDe(TAVERNE, royaume);

const NOMMES = [
  ...CARTE.regions.filter((r) => r.nom && r.forme.length >= 3).map((r) => ({ nom: r.nom, forme: r.forme })),
  ...CARTE.zones.filter((z) => z.nom).map((z) => ({ nom: z.nom!, forme: lisser(z.forme, true) })),
].sort((a, b) => aireDe(a.forme) - aireDe(b.forme));

export function endroit(x: number, y: number): Endroit {
  const p: Pt = [x, y];
  const a = REGIONS.proprietaire(p)?.appartient;
  return { nom: NOMMES.find((z) => inPoly(p, z.forme))?.nom ?? '', ...(a && ROYAUMES.has(a) ? { royaume: a } : {}) };
}
