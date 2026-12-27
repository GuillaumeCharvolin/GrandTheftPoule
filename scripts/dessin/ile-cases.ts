// Sort la vraie île pour `ile.py` : les cases de sol, les bâtiments, le décor, les arbres, et où est chacun à l'heure dite.
// npx vite-node scripts/dessin/ile-cases.ts <dossier> [heure, 10 par défaut]
import { writeFileSync } from 'node:fs';
import { creerMonde, unPas } from '../../src/sim/monde';
import { present } from '../../src/sim/presence';
import { REGLAGES } from '../../src/sim/reglages';

const dossier = process.argv[2]!, heure = Number(process.argv[3] ?? 10);
const m = creerMonde(3), t = m.terrain, fin = REGLAGES.dureeJournee * (heure / 24);
while (m.horloge.t < fin) unPas(m, 1);
writeFileSync(`${dossier}/sol.bin`, t.sol);
const gens = m.habitants.map((h) => ({ id: h.p.id, x: h.x, y: h.y, regard: h.regard, intention: h.intention?.sorte, ici: present(h, m.horloge.t), ko: h.fiche.koJusqua !== null }));
writeFileSync(`${dossier}/ile.json`, JSON.stringify({ x0: t.x0, y0: t.y0, n: t.n, tuile: t.tuile, batiments: t.batiments, decors: t.decors, arbres: t.arbres, pics: t.pics, bateaux: t.bateaux, reperes: t.reperes, torches: t.torches, panneaux: t.panneaux.map(({ x, y, nom, sorte }) => ({ x, y, nom, sorte })), portes: t.portes, gens }));
console.log(t.n, t.tuile, t.batiments.length, t.decors.length, t.arbres.length, t.pics.length, gens.length);
