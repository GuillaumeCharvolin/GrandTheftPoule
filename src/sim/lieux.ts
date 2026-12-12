// Où est-on ? Le nom de l'endroit (pour le bandeau en haut de l'écran), et le royaume où l'on est.
// Une seule règle (décidé, déc. 2026) : la plus petite région nommée ou zone nommée qui contient le point (une forêt dans un royaume,
// un hameau dans un royaume, un camp dans la montagne…). Les camps ne se révèlent que de près : leur région est petite.
import { CARTE } from './donnees';
import { inPoly, lisser, type Pt } from './geo';
import { aireDe, regionsDe } from './regions';

export interface Endroit { nom: string; royaume?: string }

const ROYAUMES = new Set(['plaines', 'port', 'montagnes']);
const NOMMES = [
  ...CARTE.regions.filter((r) => r.nom && r.forme.length >= 3).map((r) => ({ nom: r.nom, forme: r.forme })),
  ...CARTE.zones.filter((z) => z.nom).map((z) => ({ nom: z.nom!, forme: lisser(z.forme, true) })),
].sort((a, b) => aireDe(a.forme) - aireDe(b.forme));
const REGIONS = regionsDe(CARTE);

export function endroit(x: number, y: number): Endroit {
  const p: Pt = [x, y];
  const a = REGIONS.proprietaire(p)?.appartient;
  return { nom: NOMMES.find((z) => inPoly(p, z.forme))?.nom ?? '', ...(a && ROYAUMES.has(a) ? { royaume: a } : {}) };
}
