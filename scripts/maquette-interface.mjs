// Prend en photo la maquette de l'interface : docs/archive/refonte/maquettes/interface.html → interface.png
// Usage : node scripts/maquette-interface.mjs
import { createRequire } from 'node:module';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const html = join(here, '..', 'docs', 'archive', 'refonte', 'maquettes', 'interface.html');
const { chromium } = createRequire(import.meta.url)('playwright');
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1960, height: 1800 }, deviceScaleFactor: 1 });
await page.goto(pathToFileURL(html).href);
const png = html.replace(/\.html$/, '.png');
await page.locator('.planche').screenshot({ path: png });
await browser.close();
console.log('Maquette :', png);
