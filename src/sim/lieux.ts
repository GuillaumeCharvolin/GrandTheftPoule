// Où est-on ? Le nom de l'endroit (pour le bandeau en haut de l'écran).
import { ILE, SOUS_CARTES } from './donnees';
import { inPoly, lisser, type Pt } from './geo';

export interface Endroit { nom: string; royaume?: string }

const ZONES_NOMMEES = ILE.zones
  .filter((z) => ['foret', 'foret_colline', 'foret_dense', 'marais'].includes(z.type) || z.id === 'petit_massif')
  .map((z) => ({ nom: z.type === 'foret' ? (z.nom === 'bois' ? 'Le bois' : 'Le bois des plaines') : z.nom, forme: lisser(z.forme, true) }));
const MASSIF = ILE.zones.filter((z) => z.id === 'massif').map((z) => ({ nom: z.nom, forme: lisser(z.forme, true) }));
/** Les camps ne se révèlent que de près (décidé : on les découvre en tombant dessus). */
const CAMPS = SOUS_CARTES.filter((s) => s.id.startsWith('camp-')).map((s) => {
  const feu = s.carte.batiments.find((b) => b.type === 'feu')!;
  return { nom: s.nom, x: feu.x, y: feu.y };
});
const dans = (p: Pt, v: [number, number, number, number]) => p[0] >= v[0] && p[0] <= v[0] + v[2] && p[1] >= v[1] && p[1] <= v[1] + v[3];

export function endroit(x: number, y: number): Endroit {
  const p: Pt = [x, y];
  for (const c of CAMPS) if (Math.hypot(c.x - x, c.y - y) < 3) return { nom: c.nom };
  for (const z of ZONES_NOMMEES) if (inPoly(p, z.forme)) return { nom: z.nom };
  for (const s of SOUS_CARTES) if (s.royaume && dans(p, s.carte.vue)) return { nom: s.nom, royaume: s.royaume };
  const comptoir = SOUS_CARTES.find((s) => s.id === 'comptoir')!;
  if (Math.hypot(x - 49.8, y - 45) < 3.5 && dans(p, comptoir.carte.vue)) return { nom: comptoir.nom };
  for (const z of MASSIF) if (inPoly(p, z.forme)) return { nom: z.nom };
  return { nom: '' };
}
