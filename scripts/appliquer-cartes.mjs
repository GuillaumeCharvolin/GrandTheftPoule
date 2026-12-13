// Met dans le jeu les cartes retouchées avec l'éditeur (editeur.html) : node scripts/appliquer-cartes.mjs <cartes-retouchees-….json>
// La carte du fichier remplace docs/donnees/cartes/carte.json (même format : JSON indenté d'un espace).
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const dir = join(dirname(fileURLToPath(import.meta.url)), '..', 'docs', 'donnees', 'cartes');
const fichier = process.argv[2];
if (!fichier) { console.error('Usage : node scripts/appliquer-cartes.mjs <cartes-retouchees-….json>'); process.exit(1); }
const paquet = JSON.parse(readFileSync(fichier, 'utf8'));
const cartes = paquet.cartes ?? paquet;
for (const [nom, carte] of Object.entries(cartes)) {
  const cible = join(dir, `${nom}.json`);
  if (!existsSync(cible)) { console.error(`carte inconnue : ${nom} (ignorée)`); continue; }
  // (Une seule orthographe pour les camps depuis déc. 2026 : « camp_lac », comme dans pnj.json ; une carte exportée avant est corrigée.)
  for (const r of carte.regions ?? []) if (typeof r.appartient === 'string') r.appartient = r.appartient.replace(/^camp-/, 'camp_');
  writeFileSync(cible, JSON.stringify(carte, null, 1) + '\n');
  console.log(`✔ ${nom}.json`);
}
console.log('Ensuite : npm test (le test de l\'île vérifie qu\'on entre partout à pied), ');
