// Le texte des bulles (sans Phaser : testable).

import { polish } from '../sim/facts';

/**
 * Le texte d'une bulle : sur plusieurs lignes (jusqu'à 3), sans couper une phrase au milieu.
 * Trop long ? On garde les premières phrases entières qui tiennent ; en dernier recours seulement, « … ».
 */
export function shortBubble(raw: string): string {
  // (la ponctuation française reste collée au mot d'avant : jamais un « ! » seul en début de ligne)
  const text = polish(raw).replace(/ ([!?:;»])/g, '\u00a0$1').replace(/« /g, '«\u00a0');
  const wrap = (s: string): string[] => {
    const lines: string[] = [];
    let line = '';
    for (const word of s.split(' ')) {
      if (line && (line + ' ' + word).length > BUBBLE_LINE) { lines.push(line); line = word; }
      else line = line ? `${line} ${word}` : word;
    }
    if (line) lines.push(line);
    return lines;
  };
  let lines = wrap(text);
  if (lines.length <= BUBBLE_LINES) return lines.join('\n');
  // Les phrases entières qui tiennent.
  const sentences = text.match(/[^.!?…]+[.!?…]+[»"]?|[^.!?…]+$/g) ?? [text];
  let kept = '';
  for (const s of sentences) {
    const next = (kept + ' ' + s.trim()).trim();
    if (wrap(next).length > BUBBLE_LINES) break;
    kept = next;
  }
  if (kept) return wrap(kept).join('\n');
  lines = lines.slice(0, BUBBLE_LINES);
  lines[BUBBLE_LINES - 1] = lines[BUBBLE_LINES - 1].replace(/[,;:.]?$/, '…');
  return lines.join('\n');
}

/** Une bulle : 3 lignes de 30 caractères au plus. */
const BUBBLE_LINE = 30;
const BUBBLE_LINES = 3;
