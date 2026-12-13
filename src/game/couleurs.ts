// La couleur de chaque royaume (une seule palette : les habits de ses gens, et, assombrie, le bandeau quand on y entre).
export const COULEUR_ROYAUME: Record<string, number> = { plaines: 0xd9a441, port: 0x3c78a8, montagnes: 0xa0522d, hors: 0x6b4f8a };
/** La couleur du bandeau d'un royaume (celle de ses gens, assombrie), en texte CSS ; rien si ce n'est pas un royaume. */
export function couleurBandeau(royaume: string | undefined): string | undefined {
  const c = royaume ? COULEUR_ROYAUME[royaume] : undefined;
  if (c === undefined) return undefined;
  const f = (k: number) => Math.round(((c >> k) & 0xff) * 0.72);
  return `rgb(${f(16)},${f(8)},${f(0)})`;
}
