// Quelques secondes de la vraie partie, image par image (20 par seconde), pour `vivre.py` : où est chacun, vers où il regarde, ce qu'il fait.
// npx vite-node scripts/dessin/ile-film.ts <dossier> <heure> <secondes>
import { writeFileSync } from 'node:fs';
import { creerMonde, unPas } from '../../src/sim/monde';
import { present } from '../../src/sim/presence';
import { REGLAGES } from '../../src/sim/reglages';

const dossier = process.argv[2]!, heure = Number(process.argv[3] ?? 10), secondes = Number(process.argv[4] ?? 8), m = creerMonde(3);
while (m.horloge.t < REGLAGES.dureeJournee * (heure / 24)) unPas(m, 1);
const images: unknown[] = [], r2 = (v: number) => Math.round(v * 1000) / 1000;
for (let k = 0; k < secondes * 20; k++) {
  unPas(m, 0.05);
  images.push(m.habitants.map((h) => (present(h, m.horloge.t) ? [r2(h.x), r2(h.y), r2(h.regard[0]), r2(h.regard[1]), h.intention?.sorte ?? '', h.intention?.activite ?? ''] : null)));
}
writeFileSync(`${dossier}/film-${heure}.json`, JSON.stringify({ gens: m.habitants.map((h) => h.p.id), metiers: m.habitants.map((h) => h.p.metier), images }));
